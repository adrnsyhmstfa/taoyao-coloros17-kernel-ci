"""Round 10 Wave 3A deep semantic audit fixes: techpack/camera/drivers/cam_isp core, IFE, CSID, SFE, TPG.

Covers 22 modified files out of 26 audited compiled sources (~32.3k LOC):
  4 clean:
    - techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/ife_csid_hw/cam_ife_csid17x.c
    - techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/ife_csid_hw/cam_ife_csid_lite17x.c
    - techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/sfe_bus/cam_sfe_bus.c
    - techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg.c
  22 fixed:
    1. cam_isp_dev.c (preserves COS17_CAM_ISP_DEV_ERR_RC_FIX)
    2. cam_isp_hw_mgr.c
    3. cam_tasklet_util.c
    4. cam_irq_controller.c
    5. cam_ife_csid_dev.c
    6. cam_ife_csid_soc.c
    7. cam_sfe_core.c
    8. cam_sfe_dev.c
    9. cam_sfe_soc.c
   10. cam_top_tpg_core.c
   11. cam_top_tpg_dev.c
   12. cam_top_tpg_soc.c
   13. cam_top_tpg_ver1.c (preserves COS17_CAM_TPG_MUTEX_FIX)
   14. cam_top_tpg_ver2.c
   15. cam_top_tpg_ver3.c
   16. cam_sfe_top.c (preserves COS17_CAM_SFE_TOP_ENOMEM_FIX)
   17. cam_isp_packet_parser.c
   18. cam_sfe_bus_rd.c (preserves COS17_CAM_SFE_BUS_RM_IDX_TYPE_FIX)
   19. cam_sfe_bus_wr.c
   20. cam_ife_csid_core.c (preserves COS17_CAM_CSID_VC_DT_OVERLAP_FIX)
   21. cam_isp_context.c
   22. cam_ife_hw_mgr.c (preserves COS17_CAM_IFE_BUS_RD_DEINIT_FIX & COS17_R2_CAM_IFE_LEAK_FIX)
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 10 Wave 3A ISP core / CSID / SFE / TPG audit fixes."""
    # =========================================================================
    # 1. techpack/camera/drivers/cam_isp/cam_isp_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/cam_isp_dev.c",
        "/* COS17_R10_W3A_CAM_ISP_DEV_FIX */",
        "cam_isp_dev.c NULL/rc checks, mutex_init ordering, and bind error unwind",
        [
            (
                "\tstruct cam_node  *node = v4l2_get_subdevdata(sd);\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"node name %s\", node->name, data);\n",
                "\tstruct cam_node  *node; /* COS17_R10_W3A_CAM_ISP_DEV_FIX */\n"
                "\n"
                "\tif (!sd)\n"
                "\t\treturn;\n"
                "\tnode = v4l2_get_subdevdata(sd);\n"
                "\tif (!node)\n"
                "\t\treturn;\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"node name %s data %u\", node->name, data);\n",
            ),
            (
                "\trc = of_property_read_string_index(pdev->dev.of_node, \"arch-compat\", 0,\n"
                "\t\t(const char **)&compat_str);\n"
                "\n"
                "\tg_isp_dev.sd.internal_ops = &cam_isp_subdev_internal_ops;\n"
                "\tg_isp_dev.sd.close_seq_prior = CAM_SD_CLOSE_HIGH_PRIORITY;\n",
                "\trc = of_property_read_string_index(pdev->dev.of_node, \"arch-compat\", 0,\n"
                "\t\t(const char **)&compat_str);\n"
                "\tif (rc || !compat_str) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Failed to read arch-compat rc=%d\", rc);\n"
                "\t\treturn rc ? rc : -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&g_isp_dev.isp_mutex);\n"
                "\tg_isp_dev.sd.internal_ops = &cam_isp_subdev_internal_ops;\n"
                "\tg_isp_dev.sd.close_seq_prior = CAM_SD_CLOSE_HIGH_PRIORITY;\n",
            ),
            (
                "\tfor (i = 0; i < g_isp_dev.max_context; i++) {\n"
                "\t\trc = cam_isp_context_init(&g_isp_dev.ctx_isp[i],\n"
                "\t\t\t&g_isp_dev.ctx[i],\n"
                "\t\t\t&node->crm_node_intf,\n"
                "\t\t\t&node->hw_mgr_intf,\n"
                "\t\t\ti,\n"
                "\t\t\tg_isp_dev.isp_device_type);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"ISP context init failed!\");\n"
                "\t\t\tgoto kfree;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\trc = cam_node_init(node, &hw_mgr_intf, g_isp_dev.ctx,\n"
                "\t\t\tg_isp_dev.max_context, CAM_ISP_DEV_NAME);\n"
                "\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"ISP node init failed!\");\n"
                "\t\tgoto kfree;\n"
                "\t}\n"
                "\n"
                "\tcam_smmu_set_client_page_fault_handler(iommu_hdl,\n"
                "\t\tcam_isp_dev_iommu_fault_handler, node);\n"
                "\n"
                "\tmutex_init(&g_isp_dev.isp_mutex);\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"Component bound successfully\");\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "kfree:\n",
                "\tfor (i = 0; i < g_isp_dev.max_context; i++) {\n"
                "\t\trc = cam_isp_context_init(&g_isp_dev.ctx_isp[i],\n"
                "\t\t\t&g_isp_dev.ctx[i],\n"
                "\t\t\t&node->crm_node_intf,\n"
                "\t\t\t&node->hw_mgr_intf,\n"
                "\t\t\ti,\n"
                "\t\t\tg_isp_dev.isp_device_type);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"ISP context init failed!\");\n"
                "\t\t\tgoto deinit_ctx;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\trc = cam_node_init(node, &hw_mgr_intf, g_isp_dev.ctx,\n"
                "\t\t\tg_isp_dev.max_context, CAM_ISP_DEV_NAME);\n"
                "\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"ISP node init failed!\");\n"
                "\t\tgoto deinit_ctx;\n"
                "\t}\n"
                "\n"
                "\tcam_smmu_set_client_page_fault_handler(iommu_hdl,\n"
                "\t\tcam_isp_dev_iommu_fault_handler, node);\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"Component bound successfully\");\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "deinit_ctx:\n"
                "\tfor (--i; i >= 0; i--)\n"
                "\t\tcam_isp_context_deinit(&g_isp_dev.ctx_isp[i]);\n"
                "\tcam_isp_hw_mgr_deinit(compat_str);\n"
                "kfree:\n",
            ),
            (
                "\tcam_isp_hw_mgr_deinit(compat_str);\n"
                "\t/* clean up resources */\n"
                "\tfor (i = 0; i < g_isp_dev.max_context; i++) {\n"
                "\t\trc = cam_isp_context_deinit(&g_isp_dev.ctx_isp[i]);\n"
                "\t\tif (rc)\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"ISP context %d deinit failed\",\n"
                "\t\t\t\t i);\n"
                "\t}\n",
                "\tif (!rc && compat_str)\n"
                "\t\tcam_isp_hw_mgr_deinit(compat_str);\n"
                "\t/* clean up resources */\n"
                "\tif (g_isp_dev.ctx_isp) {\n"
                "\t\tfor (i = 0; i < g_isp_dev.max_context; i++) {\n"
                "\t\t\trc = cam_isp_context_deinit(&g_isp_dev.ctx_isp[i]);\n"
                "\t\t\tif (rc)\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"ISP context %d deinit failed\",\n"
                "\t\t\t\t\ti);\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. techpack/camera/drivers/cam_isp/isp_hw_mgr/cam_isp_hw_mgr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/cam_isp_hw_mgr.c",
        "/* COS17_R10_W3A_CAM_ISP_HW_MGR_FIX */",
        "cam_isp_hw_mgr.c NULL checks before strnstr/strlen",
        [
            (
                "\tint rc = 0;\n"
                "\n"
                "\tif (strnstr(device_name_str, \"ife\", strlen(device_name_str)))\n",
                "\tint rc = 0; /* COS17_R10_W3A_CAM_ISP_HW_MGR_FIX */\n"
                "\n"
                "\tif (!device_name_str || !hw_mgr || !iommu_hdl)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (strnstr(device_name_str, \"ife\", strlen(device_name_str)))\n",
            ),
            (
                "void cam_isp_hw_mgr_deinit(const char *device_name_str)\n"
                "{\n"
                "\tif (strnstr(device_name_str, \"ife\", strlen(device_name_str)))\n",
                "void cam_isp_hw_mgr_deinit(const char *device_name_str)\n"
                "{\n"
                "\tif (!device_name_str)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (strnstr(device_name_str, \"ife\", strlen(device_name_str)))\n",
            ),
        ],
    )

    # =========================================================================
    # 3. techpack/camera/drivers/cam_isp/isp_hw_mgr/hw_utils/cam_tasklet_util.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/hw_utils/cam_tasklet_util.c",
        "/* COS17_R10_W3A_CAM_TASKLET_UTIL_FIX */",
        "cam_tasklet_util.c NULL checks and start/stop/enqueue lock ordering fixes",
        [
            (
                "\t*bh_cmd = NULL;\n"
                "\n"
                "\tif (tasklet == NULL) {\n",
                "\tif (!bh_cmd) /* COS17_R10_W3A_CAM_TASKLET_UTIL_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t*bh_cmd = NULL;\n"
                "\n"
                "\tif (tasklet == NULL) {\n",
            ),
            (
                "\tstruct cam_tasklet_info        *tasklet = bottom_half;\n"
                "\tstruct cam_tasklet_queue_cmd   *tasklet_cmd = *bh_cmd;\n",
                "\tstruct cam_tasklet_info        *tasklet = bottom_half;\n"
                "\tstruct cam_tasklet_queue_cmd   *tasklet_cmd;\n"
                "\n"
                "\tif (!bh_cmd)\n"
                "\t\treturn;\n"
                "\ttasklet_cmd = *bh_cmd;\n",
            ),
            (
                "\tif (!atomic_read(&tasklet->tasklet_active)) {\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_ISP, \"Tasklet is not active idx:%d\",\n"
                "\t\t\ttasklet->index);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"Enqueue tasklet cmd idx:%d\", tasklet->index);\n"
                "\ttasklet_cmd->bottom_half_handler = bottom_half_handler;\n"
                "\ttasklet_cmd->payload = evt_payload_priv;\n"
                "\ttasklet_cmd->handler_priv = handler_priv;\n"
                "\ttasklet_cmd->tasklet_enqueue_ts = ktime_get();\n"
                "\tspin_lock_irqsave(&tasklet->tasklet_lock, flags);\n"
                "\tlist_add_tail(&tasklet_cmd->list,\n"
                "\t\t&tasklet->used_cmd_list);\n"
                "\tspin_unlock_irqrestore(&tasklet->tasklet_lock, flags);\n"
                "\ttasklet_hi_schedule(&tasklet->tasklet);\n",
                "\tif (!bottom_half_handler) {\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_ISP, \"NULL bh handler idx:%d\",\n"
                "\t\t\ttasklet->index);\n"
                "\t\tspin_lock_irqsave(&tasklet->tasklet_lock, flags);\n"
                "\t\tlist_add_tail(&tasklet_cmd->list, &tasklet->free_cmd_list);\n"
                "\t\tspin_unlock_irqrestore(&tasklet->tasklet_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"Enqueue tasklet cmd idx:%d\", tasklet->index);\n"
                "\ttasklet_cmd->bottom_half_handler = bottom_half_handler;\n"
                "\ttasklet_cmd->payload = evt_payload_priv;\n"
                "\ttasklet_cmd->handler_priv = handler_priv;\n"
                "\ttasklet_cmd->tasklet_enqueue_ts = ktime_get();\n"
                "\tspin_lock_irqsave(&tasklet->tasklet_lock, flags);\n"
                "\tif (!atomic_read(&tasklet->tasklet_active)) {\n"
                "\t\tlist_add_tail(&tasklet_cmd->list, &tasklet->free_cmd_list);\n"
                "\t\tspin_unlock_irqrestore(&tasklet->tasklet_lock, flags);\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_ISP, \"Tasklet is not active idx:%d\",\n"
                "\t\t\ttasklet->index);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tlist_add_tail(&tasklet_cmd->list,\n"
                "\t\t&tasklet->used_cmd_list);\n"
                "\ttasklet_hi_schedule(&tasklet->tasklet);\n"
                "\tspin_unlock_irqrestore(&tasklet->tasklet_lock, flags);\n",
            ),
            (
                "\ttasklet = kzalloc(sizeof(struct cam_tasklet_info), GFP_KERNEL);\n",
                "\tif (!tasklet_info)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttasklet = kzalloc(sizeof(struct cam_tasklet_info), GFP_KERNEL);\n",
            ),
            (
                "void cam_tasklet_deinit(void    **tasklet_info)\n"
                "{\n"
                "\tstruct cam_tasklet_info *tasklet = *tasklet_info;\n"
                "\n"
                "\tif (atomic_read(&tasklet->tasklet_active)) {\n"
                "\t\tatomic_set(&tasklet->tasklet_active, 0);\n"
                "\t\ttasklet_kill(&tasklet->tasklet);\n"
                "\t\ttasklet_disable(&tasklet->tasklet);\n"
                "\t}\n"
                "\tkfree(tasklet);\n"
                "\t*tasklet_info = NULL;\n"
                "}\n",
                "void cam_tasklet_deinit(void    **tasklet_info)\n"
                "{\n"
                "\tstruct cam_tasklet_info *tasklet;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (!tasklet_info || !*tasklet_info)\n"
                "\t\treturn;\n"
                "\n"
                "\ttasklet = *tasklet_info;\n"
                "\tif (atomic_cmpxchg(&tasklet->tasklet_active, 1, 0)) {\n"
                "\t\tspin_lock_irqsave(&tasklet->tasklet_lock, flags);\n"
                "\t\tspin_unlock_irqrestore(&tasklet->tasklet_lock, flags);\n"
                "\t\ttasklet_kill(&tasklet->tasklet);\n"
                "\t\ttasklet_disable(&tasklet->tasklet);\n"
                "\t}\n"
                "\tkfree(tasklet);\n"
                "\t*tasklet_info = NULL;\n"
                "}\n",
            ),
            (
                "int cam_tasklet_start(void  *tasklet_info)\n"
                "{\n"
                "\tstruct cam_tasklet_info       *tasklet = tasklet_info;\n"
                "\tint i = 0;\n"
                "\n"
                "\tif (atomic_cmpxchg(&tasklet->tasklet_active, 0, 1)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Tasklet already active idx:%d\",\n"
                "\t\t\ttasklet->index);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\t/* clean up the command queue first */\n"
                "\tfor (i = 0; i < CAM_TASKLETQ_SIZE; i++) {\n"
                "\t\tlist_del_init(&tasklet->cmd_queue[i].list);\n"
                "\t\tlist_add_tail(&tasklet->cmd_queue[i].list,\n"
                "\t\t\t&tasklet->free_cmd_list);\n"
                "\t}\n"
                "\n"
                "\ttasklet_enable(&tasklet->tasklet);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "void cam_tasklet_stop(void  *tasklet_info)\n"
                "{\n"
                "\tstruct cam_tasklet_info  *tasklet = tasklet_info;\n"
                "\n"
                "\tif (!atomic_cmpxchg(&tasklet->tasklet_active, 1, 0))\n"
                "\t\treturn;\n"
                "\n"
                "\ttasklet_kill(&tasklet->tasklet);\n"
                "\ttasklet_disable(&tasklet->tasklet);\n"
                "\tcam_tasklet_flush(tasklet);\n"
                "}\n",
                "int cam_tasklet_start(void  *tasklet_info)\n"
                "{\n"
                "\tstruct cam_tasklet_info       *tasklet = tasklet_info;\n"
                "\tunsigned long flags;\n"
                "\tint i = 0;\n"
                "\n"
                "\tif (!tasklet)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_irqsave(&tasklet->tasklet_lock, flags);\n"
                "\tif (atomic_read(&tasklet->tasklet_active)) {\n"
                "\t\tspin_unlock_irqrestore(&tasklet->tasklet_lock, flags);\n"
                "\t\tCAM_ERR(CAM_ISP, \"Tasklet already active idx:%d\",\n"
                "\t\t\ttasklet->index);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\t/* clean up the command queue before activating */\n"
                "\tINIT_LIST_HEAD(&tasklet->used_cmd_list);\n"
                "\tINIT_LIST_HEAD(&tasklet->free_cmd_list);\n"
                "\tfor (i = 0; i < CAM_TASKLETQ_SIZE; i++) {\n"
                "\t\tINIT_LIST_HEAD(&tasklet->cmd_queue[i].list);\n"
                "\t\tlist_add_tail(&tasklet->cmd_queue[i].list,\n"
                "\t\t\t&tasklet->free_cmd_list);\n"
                "\t}\n"
                "\tatomic_set(&tasklet->tasklet_active, 1);\n"
                "\tspin_unlock_irqrestore(&tasklet->tasklet_lock, flags);\n"
                "\n"
                "\ttasklet_enable(&tasklet->tasklet);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "void cam_tasklet_stop(void  *tasklet_info)\n"
                "{\n"
                "\tstruct cam_tasklet_info  *tasklet = tasklet_info;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (!tasklet)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!atomic_cmpxchg(&tasklet->tasklet_active, 1, 0))\n"
                "\t\treturn;\n"
                "\n"
                "\tspin_lock_irqsave(&tasklet->tasklet_lock, flags);\n"
                "\tspin_unlock_irqrestore(&tasklet->tasklet_lock, flags);\n"
                "\n"
                "\ttasklet_kill(&tasklet->tasklet);\n"
                "\ttasklet_disable(&tasklet->tasklet);\n"
                "\tcam_tasklet_flush(tasklet);\n"
                "}\n",
            ),
            (
                "\t\ttasklet_cmd->bottom_half_handler(tasklet_cmd->handler_priv,\n"
                "\t\t\ttasklet_cmd->payload);\n",
                "\t\tif (tasklet_cmd->bottom_half_handler)\n"
                "\t\t\ttasklet_cmd->bottom_half_handler(tasklet_cmd->handler_priv,\n"
                "\t\t\t\ttasklet_cmd->payload);\n",
            ),
        ],
    )

    # =========================================================================
    # 4. techpack/camera/drivers/cam_isp/isp_hw_mgr/hw_utils/irq_controller/cam_irq_controller.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/hw_utils/irq_controller/cam_irq_controller.c",
        "/* COS17_R10_W3A_CAM_IRQ_CTRL_FIX */",
        "cam_irq_controller.c NULL guards, kcalloc, handle_idx locking, and list_for_each_entry_safe",
        [
            (
                "int cam_irq_controller_deinit(void **irq_controller)\n"
                "{\n"
                "\tstruct cam_irq_controller *controller = *irq_controller;\n"
                "\tstruct cam_irq_evt_handler *evt_handler = NULL;\n",
                "int cam_irq_controller_deinit(void **irq_controller)\n"
                "{\n"
                "\tstruct cam_irq_controller *controller; /* COS17_R10_W3A_CAM_IRQ_CTRL_FIX */\n"
                "\tstruct cam_irq_evt_handler *evt_handler = NULL;\n"
                "\n"
                "\tif (!irq_controller || !*irq_controller)\n"
                "\t\treturn -EINVAL;\n"
                "\tcontroller = *irq_controller;\n",
            ),
            (
                "\t*irq_controller = NULL;\n"
                "\n"
                "\tif (!register_info->num_registers || !register_info->irq_reg_set ||\n"
                "\t\t!name || !mem_base) {\n",
                "\tif (!irq_controller)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t*irq_controller = NULL;\n"
                "\n"
                "\tif (!register_info || !register_info->num_registers ||\n"
                "\t\t!register_info->irq_reg_set || !name || !mem_base) {\n",
            ),
            (
                "\tcontroller->irq_register_arr = kzalloc(register_info->num_registers *\n"
                "\t\tsizeof(struct cam_irq_register_obj), GFP_KERNEL);\n",
                "\tcontroller->irq_register_arr = kcalloc(register_info->num_registers,\n"
                "\t\tsizeof(struct cam_irq_register_obj), GFP_KERNEL);\n",
            ),
            (
                "\tcontroller->irq_status_arr = kzalloc(register_info->num_registers *\n"
                "\t\tsizeof(uint32_t), GFP_KERNEL);\n",
                "\tcontroller->irq_status_arr = kcalloc(register_info->num_registers,\n"
                "\t\tsizeof(uint32_t), GFP_KERNEL);\n",
            ),
            (
                "\tcontroller->th_payload.evt_status_arr =\n"
                "\t\tkzalloc(register_info->num_registers * sizeof(uint32_t),\n"
                "\t\tGFP_KERNEL);\n",
                "\tcontroller->th_payload.evt_status_arr =\n"
                "\t\tkcalloc(register_info->num_registers, sizeof(uint32_t),\n"
                "\t\tGFP_KERNEL);\n",
            ),
            (
                "\tevt_handler->evt_bit_mask_arr = kzalloc(sizeof(uint32_t) *\n"
                "\t\tcontroller->num_registers, GFP_KERNEL);\n",
                "\tevt_handler->evt_bit_mask_arr = kcalloc(controller->num_registers,\n"
                "\t\tsizeof(uint32_t), GFP_KERNEL);\n",
            ),
            (
                "\tevt_handler->index                    = controller->hdl_idx++;\n"
                "\n"
                "\tif (irq_bh_api)\n"
                "\t\tevt_handler->irq_bh_api       = *irq_bh_api;\n"
                "\n"
                "\t/* Avoid rollover to negative values */\n"
                "\tif (controller->hdl_idx > 0x3FFFFFFF)\n"
                "\t\tcontroller->hdl_idx = 1;\n"
                "\n"
                "\tneed_lock = !in_irq();\n"
                "\tif (need_lock)\n"
                "\t\tspin_lock_irqsave(&controller->lock, flags);\n"
                "\tfor (i = 0; i < controller->num_registers; i++) {\n",
                "\tif (irq_bh_api)\n"
                "\t\tevt_handler->irq_bh_api       = *irq_bh_api;\n"
                "\n"
                "\tneed_lock = !in_irq();\n"
                "\tif (need_lock)\n"
                "\t\tspin_lock_irqsave(&controller->lock, flags);\n"
                "\trc = controller->hdl_idx++;\n"
                "\tevt_handler->index = rc;\n"
                "\t/* Avoid rollover to negative values */\n"
                "\tif (controller->hdl_idx > 0x3FFFFFFF)\n"
                "\t\tcontroller->hdl_idx = 1;\n"
                "\tfor (i = 0; i < controller->num_registers; i++) {\n",
            ),
            (
                "\tif (need_lock)\n"
                "\t\tspin_unlock_irqrestore(&controller->lock, flags);\n"
                "\n"
                "\treturn evt_handler->index;\n",
                "\tif (need_lock)\n"
                "\t\tspin_unlock_irqrestore(&controller->lock, flags);\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\tbool                        need_lock;\n"
                "\n"
                "\tneed_lock = !in_irq();\n"
                "\tif (need_lock)\n"
                "\t\tspin_lock_irqsave(&controller->lock, flags);\n",
                "\tbool                        need_lock;\n"
                "\n"
                "\tif (!controller)\n"
                "\t\treturn rc;\n"
                "\n"
                "\tneed_lock = !in_irq();\n"
                "\tif (need_lock)\n"
                "\t\tspin_lock_irqsave(&controller->lock, flags);\n",
            ),
            (
                "\tvoid                           *bh_cmd = NULL;\n"
                "\tstruct cam_irq_bh_api          *irq_bh_api = NULL;\n"
                "\n"
                "\tCAM_DBG(CAM_IRQ_CTRL, \"Enter\");\n"
                "\n"
                "\tif (list_empty(th_list_head))\n"
                "\t\treturn;\n"
                "\n"
                "\tlist_for_each_entry(evt_handler, th_list_head, th_list_node) {\n"
                "\t\tis_irq_match = cam_irq_controller_match_bit_mask(controller,\n"
                "\t\t\tevt_handler);\n",
                "\tstruct cam_irq_evt_handler     *evt_handler_temp = NULL;\n"
                "\tvoid                           *bh_cmd = NULL;\n"
                "\tstruct cam_irq_bh_api          *irq_bh_api = NULL;\n"
                "\n"
                "\tCAM_DBG(CAM_IRQ_CTRL, \"Enter\");\n"
                "\n"
                "\tif (list_empty(th_list_head))\n"
                "\t\treturn;\n"
                "\n"
                "\tlist_for_each_entry_safe(evt_handler, evt_handler_temp,\n"
                "\t\tth_list_head, th_list_node) {\n"
                "\t\trc = 0;\n"
                "\t\tis_irq_match = cam_irq_controller_match_bit_mask(controller,\n"
                "\t\t\tevt_handler);\n",
            ),
        ],
    )

    # =========================================================================
    # 5. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/ife_csid_hw/cam_ife_csid_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/ife_csid_hw/cam_ife_csid_dev.c",
        "/* COS17_R10_W3A_CAM_IFE_CSID_DEV_FIX */",
        "cam_ife_csid_dev.c per-device name, cell-index/hw_idx bounds, unbind NULL guard",
        [
            (
                "static char csid_dev_name[8];\n",
                "/* COS17_R10_W3A_CAM_IFE_CSID_DEV_FIX */\n",
            ),
            (
                "\t/* get ife csid hw index */\n"
                "\tof_property_read_u32(pdev->dev.of_node, \"cell-index\", &csid_dev_idx);\n"
                "\t/* get ife csid hw information */\n"
                "\tmatch_dev = of_match_device(pdev->dev.driver->of_match_table,\n"
                "\t\t&pdev->dev);\n"
                "\tif (!match_dev) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"No matching table for the IFE CSID HW!\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_dev;\n"
                "\t}\n"
                "\n"
                "\tmemset(csid_dev_name, 0, sizeof(csid_dev_name));\n"
                "\tsnprintf(csid_dev_name, sizeof(csid_dev_name),\n"
                "\t\t\"csid%1u\", csid_dev_idx);\n"
                "\n"
                "\tcsid_hw_intf->hw_idx = csid_dev_idx;\n"
                "\tcsid_hw_intf->hw_type = CAM_ISP_HW_TYPE_IFE_CSID;\n"
                "\tcsid_hw_intf->hw_priv = csid_hw_info;\n"
                "\n"
                "\tcsid_hw_info->core_info = csid_dev;\n"
                "\tcsid_hw_info->soc_info.pdev = pdev;\n"
                "\tcsid_hw_info->soc_info.dev = &pdev->dev;\n"
                "\tcsid_hw_info->soc_info.dev_name = csid_dev_name;\n",
                "\t/* get ife csid hw index */\n"
                "\trc = of_property_read_u32(pdev->dev.of_node, \"cell-index\",\n"
                "\t\t&csid_dev_idx);\n"
                "\tif (rc || csid_dev_idx >= CAM_IFE_CSID_HW_NUM_MAX) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Invalid CSID cell-index rc=%d idx=%u\",\n"
                "\t\t\trc, csid_dev_idx);\n"
                "\t\trc = rc ? rc : -EINVAL;\n"
                "\t\tgoto free_dev;\n"
                "\t}\n"
                "\t/* get ife csid hw information */\n"
                "\tmatch_dev = of_match_device(pdev->dev.driver->of_match_table,\n"
                "\t\t&pdev->dev);\n"
                "\tif (!match_dev) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"No matching table for the IFE CSID HW!\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_dev;\n"
                "\t}\n"
                "\n"
                "\tcsid_hw_info->soc_info.dev_name = devm_kasprintf(&pdev->dev,\n"
                "\t\tGFP_KERNEL, \"csid%u\", csid_dev_idx);\n"
                "\tif (!csid_hw_info->soc_info.dev_name) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_dev;\n"
                "\t}\n"
                "\n"
                "\tcsid_hw_intf->hw_idx = csid_dev_idx;\n"
                "\tcsid_hw_intf->hw_type = CAM_ISP_HW_TYPE_IFE_CSID;\n"
                "\tcsid_hw_intf->hw_priv = csid_hw_info;\n"
                "\n"
                "\tcsid_hw_info->core_info = csid_dev;\n"
                "\tcsid_hw_info->soc_info.pdev = pdev;\n"
                "\tcsid_hw_info->soc_info.dev = &pdev->dev;\n",
            ),
            (
                "\tif (csid_hw_intf->hw_idx < CAM_IFE_CSID_HW_NUM_MAX)\n"
                "\t\tcam_ife_csid_hw_list[csid_hw_intf->hw_idx] = csid_hw_intf;\n"
                "\telse\n"
                "\t\tgoto free_dev;\n",
                "\tif (csid_hw_intf->hw_idx < CAM_IFE_CSID_HW_NUM_MAX) {\n"
                "\t\tcam_ife_csid_hw_list[csid_hw_intf->hw_idx] = csid_hw_intf;\n"
                "\t} else {\n"
                "\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t\tcam_ife_csid_hw_deinit(csid_dev);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_dev;\n"
                "\t}\n",
            ),
            (
                "\tcsid_dev = (struct cam_ife_csid_hw *)platform_get_drvdata(pdev);\n"
                "\tcsid_hw_intf = csid_dev->hw_intf;\n"
                "\tcsid_hw_info = csid_dev->hw_info;\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"CSID:%d component unbind\",\n"
                "\t\tcsid_dev->hw_intf->hw_idx);\n",
                "\tcsid_dev = (struct cam_ife_csid_hw *)platform_get_drvdata(pdev);\n"
                "\tif (!csid_dev)\n"
                "\t\treturn;\n"
                "\tcsid_hw_intf = csid_dev->hw_intf;\n"
                "\tcsid_hw_info = csid_dev->hw_info;\n"
                "\tif (csid_hw_intf && csid_hw_intf->hw_idx < CAM_IFE_CSID_HW_NUM_MAX)\n"
                "\t\tcam_ife_csid_hw_list[csid_hw_intf->hw_idx] = NULL;\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"CSID:%d component unbind\",\n"
                "\t\tcsid_hw_intf ? csid_hw_intf->hw_idx : -1);\n",
            ),
            (
                "\tint rc = 0;\n"
                "\n"
                "\tif (cam_ife_csid_hw_list[hw_idx]) {\n",
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ife_csid_hw || hw_idx >= CAM_IFE_CSID_HW_NUM_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (cam_ife_csid_hw_list[hw_idx]) {\n",
            ),
        ],
    )

    # =========================================================================
    # 6. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/ife_csid_hw/cam_ife_csid_soc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/ife_csid_hw/cam_ife_csid_soc.c",
        "/* COS17_R10_W3A_CAM_IFE_CSID_SOC_FIX */",
        "cam_ife_csid_soc.c soc_private NULL/leak guards and compatible check",
        [
            (
                "\tif (strnstr(soc_info->compatible, \"lite\",\n"
                "\t\tstrlen(soc_info->compatible)) != NULL) {\n",
                "\tif (soc_info->compatible && /* COS17_R10_W3A_CAM_IFE_CSID_SOC_FIX */\n"
                "\t\tstrnstr(soc_info->compatible, \"lite\",\n"
                "\t\t\tstrlen(soc_info->compatible)) != NULL) {\n",
            ),
            (
                "\trc = cam_ife_csid_get_dt_properties(soc_info);\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;\n",
                "\trc = cam_ife_csid_get_dt_properties(soc_info);\n"
                "\tif (rc < 0)\n"
                "\t\tgoto free_soc_private;\n",
            ),
            (
                "free_soc_private:\n"
                "\tkfree(soc_private);\n",
                "free_soc_private:\n"
                "\tkfree(soc_private);\n"
                "\tsoc_info->soc_private = NULL;\n",
            ),
            (
                "\tsoc_private = soc_info->soc_private;\n"
                "\tif (!soc_private) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Error soc_private NULL\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\trc = cam_cpas_unregister_client(soc_private->cpas_handle);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_ISP, \"CPAS unregistration failed rc=%d\", rc);\n"
                "\n"
                "\trc = cam_soc_util_release_platform_resource(soc_info);\n"
                "\tif (rc)\n"
                "\t\tCAM_WARN(CAM_ISP,\n"
                "\t\t\t\"soc release platform resource fail rc: %d\", rc);\n"
                "\n"
                "\treturn rc;\n",
                "\tif (!soc_info)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsoc_private = soc_info->soc_private;\n"
                "\tif (!soc_private) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Error soc_private NULL\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\trc = cam_cpas_unregister_client(soc_private->cpas_handle);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_ISP, \"CPAS unregistration failed rc=%d\", rc);\n"
                "\n"
                "\trc = cam_soc_util_release_platform_resource(soc_info);\n"
                "\tif (rc)\n"
                "\t\tCAM_WARN(CAM_ISP,\n"
                "\t\t\t\"soc release platform resource fail rc: %d\", rc);\n"
                "\n"
                "\tkfree(soc_private);\n"
                "\tsoc_info->soc_private = NULL;\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\tstruct cam_axi_vote axi_vote = {0};\n"
                "\n"
                "\tsoc_private = soc_info->soc_private;\n",
                "\tstruct cam_axi_vote axi_vote = {0};\n"
                "\n"
                "\tif (!soc_info || !soc_info->soc_private)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsoc_private = soc_info->soc_private;\n",
            ),
            (
                "\tsoc_private = soc_info->soc_private;\n"
                "\n"
                "\trc = cam_soc_util_disable_platform_resource(soc_info, true, true);\n",
                "\tsoc_private = soc_info->soc_private;\n"
                "\tif (!soc_private)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = cam_soc_util_disable_platform_resource(soc_info, true, true);\n",
            ),
            (
                "\tsoc_private = soc_info->soc_private;\n"
                "\tcpass_ife_force_clk_offset =\n"
                "\t\tcpas_ife_base_offset + (0x4 * soc_info->index);\n"
                "\trc = cam_cpas_reg_write(soc_private->cpas_handle, CAM_CPAS_REG_CPASTOP,\n"
                "\t\tcpass_ife_force_clk_offset, 1, 1);\n",
                "\tsoc_private = soc_info->soc_private;\n"
                "\tif (!soc_private)\n"
                "\t\treturn -EINVAL;\n"
                "\tcpass_ife_force_clk_offset =\n"
                "\t\tcpas_ife_base_offset + (0x4 * soc_info->index);\n"
                "\trc = cam_cpas_reg_write(soc_private->cpas_handle, CAM_CPAS_REG_CPASTOP,\n"
                "\t\tcpass_ife_force_clk_offset, 1, 1);\n",
            ),
            (
                "\tsoc_private = soc_info->soc_private;\n"
                "\tcpass_ife_force_clk_offset =\n"
                "\t\tcpas_ife_base_offset + (0x4 * soc_info->index);\n"
                "\trc = cam_cpas_reg_write(soc_private->cpas_handle, CAM_CPAS_REG_CPASTOP,\n"
                "\t\tcpass_ife_force_clk_offset,  1, 0);\n",
                "\tsoc_private = soc_info->soc_private;\n"
                "\tif (!soc_private)\n"
                "\t\treturn -EINVAL;\n"
                "\tcpass_ife_force_clk_offset =\n"
                "\t\tcpas_ife_base_offset + (0x4 * soc_info->index);\n"
                "\trc = cam_cpas_reg_write(soc_private->cpas_handle, CAM_CPAS_REG_CPASTOP,\n"
                "\t\tcpass_ife_force_clk_offset,  1, 0);\n",
            ),
        ],
    )

    # =========================================================================
    # 7. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/cam_sfe_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/cam_sfe_core.c",
        "/* COS17_R10_W3A_CAM_SFE_CORE_FIX */",
        "cam_sfe_core.c open_count/NULL guards, tasklet lock scope, and deinit sleeping-in-spinlock fix",
        [
            (
                "\tmutex_lock(&sfe_hw->hw_mutex);\n"
                "\tsfe_hw->open_count++;\n",
                "\tmutex_lock(&sfe_hw->hw_mutex); /* COS17_R10_W3A_CAM_SFE_CORE_FIX */\n"
                "\tif (sfe_hw->open_count == UINT_MAX) {\n"
                "\t\tmutex_unlock(&sfe_hw->hw_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tsfe_hw->open_count++;\n",
            ),
            (
                "\tcore_info = (struct cam_sfe_hw_core_info *)sfe_hw->core_info;\n"
                "\n"
                "\t/* Turn ON Regulators, Clocks and other SOC resources */\n",
                "\tcore_info = (struct cam_sfe_hw_core_info *)sfe_hw->core_info;\n"
                "\tif (!core_info || !core_info->sfe_bus_wr ||\n"
                "\t\t!core_info->sfe_bus_rd) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto decrement_open_cnt;\n"
                "\t}\n"
                "\n"
                "\t/* Turn ON Regulators, Clocks and other SOC resources */\n",
            ),
            (
                "\tcore_info->tasklet_info = sfe_res->tasklet_info;\n"
                "\n"
                "\tmutex_lock(&sfe_hw->hw_mutex);\n",
                "\tmutex_lock(&sfe_hw->hw_mutex);\n"
                "\tcore_info->tasklet_info = sfe_res->tasklet_info;\n",
            ),
            (
                "\tint rc = -EINVAL;\n"
                "\n"
                "\trc = cam_irq_controller_init(drv_name,\n",
                "\tint rc = -EINVAL;\n"
                "\n"
                "\tif (!core_info || !soc_info || !hw_intf || !sfe_hw_info)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = cam_irq_controller_init(drv_name,\n",
            ),
            (
                "\tint                rc = -EINVAL;\n"
                "\tunsigned long      flags;\n"
                "\n"
                "\tspin_lock_irqsave(&core_info->spin_lock, flags);\n"
                "\n"
                "\trc = cam_sfe_bus_deinit(BUS_TYPE_SFE_RD,\n"
                "\t\tsfe_hw_info->bus_rd_version,\n"
                "\t\t&core_info->sfe_bus_rd);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"SFE bus rd deinit failed rc: %d\", rc);\n"
                "\n"
                "\trc = cam_sfe_bus_deinit(BUS_TYPE_SFE_WR,\n"
                "\t\t\tsfe_hw_info->bus_wr_version,\n"
                "\t\t\t&core_info->sfe_bus_wr);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"SFE bus wr deinit failed rc: %d\", rc);\n"
                "\n"
                "\trc = cam_sfe_top_deinit(sfe_hw_info->top_version,\n"
                "\t\t&core_info->sfe_top);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"SFE top deinit failed rc: %d\", rc);\n"
                "\n"
                "\trc = cam_irq_controller_deinit(&core_info->sfe_irq_controller);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"Error cam_irq_controller_deinit failed rc=%d\", rc);\n"
                "\n"
                "\tspin_unlock_irqrestore(&core_info->spin_lock, flags);\n"
                "\treturn rc;\n",
                "\tint                rc = -EINVAL;\n"
                "\n"
                "\tif (!core_info || !sfe_hw_info)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = cam_sfe_bus_deinit(BUS_TYPE_SFE_RD,\n"
                "\t\tsfe_hw_info->bus_rd_version,\n"
                "\t\t&core_info->sfe_bus_rd);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"SFE bus rd deinit failed rc: %d\", rc);\n"
                "\n"
                "\trc = cam_sfe_bus_deinit(BUS_TYPE_SFE_WR,\n"
                "\t\t\tsfe_hw_info->bus_wr_version,\n"
                "\t\t\t&core_info->sfe_bus_wr);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"SFE bus wr deinit failed rc: %d\", rc);\n"
                "\n"
                "\trc = cam_sfe_top_deinit(sfe_hw_info->top_version,\n"
                "\t\t&core_info->sfe_top);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"SFE top deinit failed rc: %d\", rc);\n"
                "\n"
                "\trc = cam_irq_controller_deinit(&core_info->sfe_irq_controller);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"Error cam_irq_controller_deinit failed rc=%d\", rc);\n"
                "\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 8. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/cam_sfe_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/cam_sfe_dev.c",
        "/* COS17_R10_W3A_CAM_SFE_DEV_FIX */",
        "cam_sfe_dev.c per-device name, cell-index/hw_idx bounds, and drvdata clear",
        [
            (
                "static char sfe_dev_name[8];\n",
                "/* COS17_R10_W3A_CAM_SFE_DEV_FIX */\n",
            ),
            (
                "\tof_property_read_u32(pdev->dev.of_node,\n"
                "\t\t\"cell-index\", &sfe_hw_intf->hw_idx);\n"
                "\n"
                "\tsfe_info = kzalloc(sizeof(struct cam_hw_info), GFP_KERNEL);\n"
                "\tif (!sfe_info) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_sfe_hw_intf;\n"
                "\t}\n"
                "\n"
                "\tmemset(sfe_dev_name, 0, sizeof(sfe_dev_name));\n"
                "\tsnprintf(sfe_dev_name, sizeof(sfe_dev_name),\n"
                "\t\t\"sfe%1u\", sfe_hw_intf->hw_idx);\n"
                "\n"
                "\tsfe_info->soc_info.pdev = pdev;\n"
                "\tsfe_info->soc_info.dev = &pdev->dev;\n"
                "\tsfe_info->soc_info.dev_name = sfe_dev_name;\n",
                "\trc = of_property_read_u32(pdev->dev.of_node,\n"
                "\t\t\"cell-index\", &sfe_hw_intf->hw_idx);\n"
                "\tif (rc || sfe_hw_intf->hw_idx >= CAM_SFE_HW_NUM_MAX) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Invalid SFE cell-index rc=%d idx=%u\",\n"
                "\t\t\trc, sfe_hw_intf->hw_idx);\n"
                "\t\trc = rc ? rc : -EINVAL;\n"
                "\t\tgoto free_sfe_hw_intf;\n"
                "\t}\n"
                "\n"
                "\tsfe_info = kzalloc(sizeof(struct cam_hw_info), GFP_KERNEL);\n"
                "\tif (!sfe_info) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_sfe_hw_intf;\n"
                "\t}\n"
                "\n"
                "\tsfe_info->soc_info.dev_name = devm_kasprintf(&pdev->dev,\n"
                "\t\tGFP_KERNEL, \"sfe%u\", sfe_hw_intf->hw_idx);\n"
                "\tif (!sfe_info->soc_info.dev_name) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_sfe_hw;\n"
                "\t}\n"
                "\n"
                "\tsfe_info->soc_info.pdev = pdev;\n"
                "\tsfe_info->soc_info.dev = &pdev->dev;\n",
            ),
            (
                "free_sfe_hw_intf:\n"
                "\tkfree(sfe_hw_intf);\n"
                "end:\n"
                "\treturn rc;\n",
                "free_sfe_hw_intf:\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tkfree(sfe_hw_intf);\n"
                "end:\n"
                "\treturn rc;\n",
            ),
            (
                "int cam_sfe_hw_init(struct cam_hw_intf **sfe_hw, uint32_t hw_idx)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (cam_sfe_hw_list[hw_idx]) {\n",
                "int cam_sfe_hw_init(struct cam_hw_intf **sfe_hw, uint32_t hw_idx)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!sfe_hw || hw_idx >= CAM_SFE_HW_NUM_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (cam_sfe_hw_list[hw_idx]) {\n",
            ),
        ],
    )

    # =========================================================================
    # 9. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/cam_sfe_soc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/cam_sfe_soc.c",
        "/* COS17_R10_W3A_CAM_SFE_SOC_FIX */",
        "cam_sfe_soc.c NULL soc_private clear and checks",
        [
            (
                "free_soc_private:\n"
                "\tkfree(soc_private);\n",
                "free_soc_private: /* COS17_R10_W3A_CAM_SFE_SOC_FIX */\n"
                "\tkfree(soc_private);\n"
                "\tsoc_info->soc_private = NULL;\n",
            ),
            (
                "\tkfree(soc_private);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "int cam_sfe_enable_soc_resources(struct cam_hw_soc_info *soc_info)\n",
                "\tkfree(soc_private);\n"
                "\tsoc_info->soc_private = NULL;\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "int cam_sfe_enable_soc_resources(struct cam_hw_soc_info *soc_info)\n",
            ),
            (
                "\tsoc_private = soc_info->soc_private;\n"
                "\n"
                "\tahb_vote.type       = CAM_VOTE_ABSOLUTE;\n",
                "\tsoc_private = soc_info->soc_private;\n"
                "\tif (!soc_private) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tahb_vote.type       = CAM_VOTE_ABSOLUTE;\n",
            ),
            (
                "\tsoc_private = soc_info->soc_private;\n"
                "\n"
                "\trc = cam_soc_util_disable_platform_resource(soc_info, true, true);\n",
                "\tsoc_private = soc_info->soc_private;\n"
                "\tif (!soc_private)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = cam_soc_util_disable_platform_resource(soc_info, true, true);\n",
            ),
        ],
    )

    # =========================================================================
    # 10. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_core.c",
        "/* COS17_R10_W3A_CAM_TOP_TPG_CORE_FIX */",
        "cam_top_tpg_core.c rc/arg_size/NULL checks and probe/deinit leak fixes",
        [
            (
                "\ttpg_data = (struct cam_top_tpg_cfg *)tpg_res->res_priv;\n"
                "\tmemset(tpg_data, 0, sizeof(struct cam_top_tpg_cfg));\n",
                "\ttpg_data = (struct cam_top_tpg_cfg *)tpg_res->res_priv;\n"
                "\tif (tpg_data) /* COS17_R10_W3A_CAM_TOP_TPG_CORE_FIX */\n"
                "\t\tmemset(tpg_data, 0, sizeof(struct cam_top_tpg_cfg));\n",
            ),
            (
                "\trc = cam_soc_util_get_clk_level(soc_info, tpg_hw->clk_rate,\n"
                "\t\tsoc_info->src_clk_idx, &clk_lvl);\n"
                "\tCAM_DBG(CAM_ISP, \"TPG phy clock level %u\", clk_lvl);\n",
                "\trc = cam_soc_util_get_clk_level(soc_info, tpg_hw->clk_rate,\n"
                "\t\tsoc_info->src_clk_idx, &clk_lvl);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"TPG:%d get clk level failed rc=%d\",\n"
                "\t\t\ttpg_hw->hw_intf->hw_idx, rc);\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tCAM_DBG(CAM_ISP, \"TPG phy clock level %u\", clk_lvl);\n",
            ),
            (
                "\ttpg_hw = (struct cam_top_tpg_hw *) data;\n"
                "\tCAM_DBG(CAM_ISP, \"CPHY TPG %d IRQ Handling\", tpg_hw->hw_intf->hw_idx);\n"
                "\n"
                "\tsoc_info = &tpg_hw->hw_info->soc_info;\n"
                "\ttpg_reg = tpg_hw->tpg_info->tpg_reg;\n",
                "\ttpg_hw = (struct cam_top_tpg_hw *) data;\n"
                "\tif (!tpg_hw->hw_info || !tpg_hw->tpg_info ||\n"
                "\t\t!tpg_hw->tpg_info->tpg_reg)\n"
                "\t\treturn IRQ_HANDLED;\n"
                "\tCAM_DBG(CAM_ISP, \"CPHY TPG %d IRQ Handling\", tpg_hw->hw_intf->hw_idx);\n"
                "\n"
                "\tsoc_info = &tpg_hw->hw_info->soc_info;\n"
                "\ttpg_reg = tpg_hw->tpg_info->tpg_reg;\n",
            ),
            (
                "\tcase CAM_ISP_HW_CMD_TPG_PHY_CLOCK_UPDATE:\n"
                "\t\trc = cam_top_tpg_set_phy_clock(tpg_hw, cmd_args);\n"
                "\t\tbreak;\n"
                "\tcase CAM_ISP_HW_CMD_TPG_SET_PATTERN:\n"
                "\t\trc = cam_top_tpg_set_top_tpg_pattern(tpg_hw, cmd_args);\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tCAM_ERR(CAM_ISP, \"TPG:%d unsupported cmd:%d\",\n"
                "\t\t\ttpg_hw->hw_intf->hw_idx, cmd_type);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
                "\tcase CAM_ISP_HW_CMD_TPG_PHY_CLOCK_UPDATE:\n"
                "\t\tif (arg_size != sizeof(struct cam_top_tpg_clock_update_args))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\trc = cam_top_tpg_set_phy_clock(tpg_hw, cmd_args);\n"
                "\t\tbreak;\n"
                "\tcase CAM_ISP_HW_CMD_TPG_SET_PATTERN:\n"
                "\t\tif (arg_size != sizeof(uint32_t))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\trc = cam_top_tpg_set_top_tpg_pattern(tpg_hw, cmd_args);\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tCAM_ERR(CAM_ISP, \"TPG:%d unsupported cmd:%d\",\n"
                "\t\t\ttpg_hw->hw_intf->hw_idx, cmd_type);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\ttpg_data = kzalloc(sizeof(*tpg_data), GFP_KERNEL);\n"
                "\tif (!tpg_data) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\ttpg_hw->tpg_res.res_priv = tpg_data;\n"
                "\n"
                "\tcam_top_tpg_enable_soc_resources(&tpg_hw->hw_info->soc_info,\n"
                "\t\tCAM_SVS_VOTE);\n"
                "\n"
                "\tcam_top_tpg_disable_soc_resources(&tpg_hw->hw_info->soc_info);\n",
                "\ttpg_data = kzalloc(sizeof(*tpg_data), GFP_KERNEL);\n"
                "\tif (!tpg_data) {\n"
                "\t\tcam_top_tpg_deinit_soc_resources(&tpg_hw->hw_info->soc_info);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\ttpg_hw->tpg_res.res_priv = tpg_data;\n"
                "\n"
                "\tif (!cam_top_tpg_enable_soc_resources(&tpg_hw->hw_info->soc_info,\n"
                "\t\tCAM_SVS_VOTE))\n"
                "\t\tcam_top_tpg_disable_soc_resources(&tpg_hw->hw_info->soc_info);\n",
            ),
            (
                "\tkfree(top_tpg_hw->tpg_res.res_priv);\n"
                "\tcam_top_tpg_deinit_soc_resources(&top_tpg_hw->hw_info->soc_info);\n",
                "\tkfree(top_tpg_hw->tpg_res.res_priv);\n"
                "\ttop_tpg_hw->tpg_res.res_priv = NULL;\n"
                "\tif (top_tpg_hw->hw_info)\n"
                "\t\tcam_top_tpg_deinit_soc_resources(&top_tpg_hw->hw_info->soc_info);\n",
            ),
        ],
    )

    # =========================================================================
    # 11. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_dev.c",
        "/* COS17_R10_W3A_CAM_TOP_TPG_DEV_FIX */",
        "cam_top_tpg_dev.c per-device name, cell-index/hw_idx bounds, unbind NULL guard",
        [
            (
                "static char tpg_dev_name[8];\n",
                "/* COS17_R10_W3A_CAM_TOP_TPG_DEV_FIX */\n",
            ),
            (
                "\t/* get top tpg hw index */\n"
                "\tof_property_read_u32(pdev->dev.of_node, \"cell-index\", &tpg_dev_idx);\n"
                "\t/* get top tpg hw information */\n"
                "\tmatch_dev = of_match_device(pdev->dev.driver->of_match_table,\n"
                "\t\t&pdev->dev);\n"
                "\tif (!match_dev) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"No matching table for the top tpg hw\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_dev;\n"
                "\t}\n"
                "\n"
                "\tmemset(tpg_dev_name, 0, sizeof(tpg_dev_name));\n"
                "\tsnprintf(tpg_dev_name, sizeof(tpg_dev_name),\n"
                "\t\t\"tpg%1u\", tpg_dev_idx);\n"
                "\n"
                "\ttpg_hw_intf->hw_idx = tpg_dev_idx;\n"
                "\ttpg_hw_intf->hw_type = CAM_ISP_HW_TYPE_TPG;\n"
                "\ttpg_hw_intf->hw_priv = hw_info;\n"
                "\n"
                "\thw_info->core_info = tpg_hw;\n"
                "\thw_info->soc_info.pdev = pdev;\n"
                "\thw_info->soc_info.dev = &pdev->dev;\n"
                "\thw_info->soc_info.dev_name = tpg_dev_name;\n",
                "\t/* get top tpg hw index */\n"
                "\trc = of_property_read_u32(pdev->dev.of_node, \"cell-index\",\n"
                "\t\t&tpg_dev_idx);\n"
                "\tif (rc || tpg_dev_idx >= CAM_TOP_TPG_HW_NUM_MAX) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Invalid TPG cell-index rc=%d idx=%u\",\n"
                "\t\t\trc, tpg_dev_idx);\n"
                "\t\trc = rc ? rc : -EINVAL;\n"
                "\t\tgoto free_dev;\n"
                "\t}\n"
                "\t/* get top tpg hw information */\n"
                "\tmatch_dev = of_match_device(pdev->dev.driver->of_match_table,\n"
                "\t\t&pdev->dev);\n"
                "\tif (!match_dev) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"No matching table for the top tpg hw\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_dev;\n"
                "\t}\n"
                "\n"
                "\thw_info->soc_info.dev_name = devm_kasprintf(&pdev->dev,\n"
                "\t\tGFP_KERNEL, \"tpg%u\", tpg_dev_idx);\n"
                "\tif (!hw_info->soc_info.dev_name) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_dev;\n"
                "\t}\n"
                "\n"
                "\ttpg_hw_intf->hw_idx = tpg_dev_idx;\n"
                "\ttpg_hw_intf->hw_type = CAM_ISP_HW_TYPE_TPG;\n"
                "\ttpg_hw_intf->hw_priv = hw_info;\n"
                "\n"
                "\thw_info->core_info = tpg_hw;\n"
                "\thw_info->soc_info.pdev = pdev;\n"
                "\thw_info->soc_info.dev = &pdev->dev;\n",
            ),
            (
                "\tif (tpg_hw_intf->hw_idx < CAM_TOP_TPG_HW_NUM_MAX)\n"
                "\t\tcam_top_tpg_hw_list[tpg_hw_intf->hw_idx] = tpg_hw_intf;\n"
                "\telse\n"
                "\t\tgoto free_dev;\n",
                "\tif (tpg_hw_intf->hw_idx < CAM_TOP_TPG_HW_NUM_MAX) {\n"
                "\t\tcam_top_tpg_hw_list[tpg_hw_intf->hw_idx] = tpg_hw_intf;\n"
                "\t} else {\n"
                "\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t\tcam_top_tpg_deinit(tpg_hw);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_dev;\n"
                "\t}\n",
            ),
            (
                "\ttpg_dev = (struct cam_top_tpg_hw *)platform_get_drvdata(pdev);\n"
                "\ttpg_hw_intf = tpg_dev->hw_intf;\n"
                "\thw_info = tpg_dev->hw_info;\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"TPG:%d component unbound\", tpg_dev->hw_intf->hw_idx);\n",
                "\ttpg_dev = (struct cam_top_tpg_hw *)platform_get_drvdata(pdev);\n"
                "\tif (!tpg_dev)\n"
                "\t\treturn;\n"
                "\ttpg_hw_intf = tpg_dev->hw_intf;\n"
                "\thw_info = tpg_dev->hw_info;\n"
                "\tif (tpg_hw_intf && tpg_hw_intf->hw_idx < CAM_TOP_TPG_HW_NUM_MAX)\n"
                "\t\tcam_top_tpg_hw_list[tpg_hw_intf->hw_idx] = NULL;\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"TPG:%d component unbound\",\n"
                "\t\ttpg_hw_intf ? tpg_hw_intf->hw_idx : -1);\n",
            ),
            (
                "\tint rc = 0;\n"
                "\n"
                "\tif (cam_top_tpg_hw_list[hw_idx]) {\n",
                "\tint rc = 0;\n"
                "\n"
                "\tif (!top_tpg_hw || hw_idx >= CAM_TOP_TPG_HW_NUM_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (cam_top_tpg_hw_list[hw_idx]) {\n",
            ),
        ],
    )

    # =========================================================================
    # 12. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_soc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_soc.c",
        "/* COS17_R10_W3A_CAM_TOP_TPG_SOC_FIX */",
        "cam_top_tpg_soc.c soc_private leak and NULL guards",
        [
            (
                "\trc = cam_soc_util_get_dt_properties(soc_info);\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;\n",
                "\trc = cam_soc_util_get_dt_properties(soc_info); /* COS17_R10_W3A_CAM_TOP_TPG_SOC_FIX */\n"
                "\tif (rc < 0)\n"
                "\t\tgoto free_soc_private;\n",
            ),
            (
                "free_soc_private:\n"
                "\tkfree(soc_private);\n",
                "free_soc_private:\n"
                "\tkfree(soc_private);\n"
                "\tsoc_info->soc_private = NULL;\n",
            ),
            (
                "\tsoc_private = soc_info->soc_private;\n"
                "\tif (!soc_private) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Error soc_private NULL\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\trc = cam_cpas_unregister_client(soc_private->cpas_handle);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_ISP, \"CPAS unregistration failed rc=%d\", rc);\n"
                "\n"
                "\trc = cam_soc_util_release_platform_resource(soc_info);\n"
                "\n"
                "\treturn rc;\n",
                "\tif (!soc_info)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsoc_private = soc_info->soc_private;\n"
                "\tif (!soc_private) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Error soc_private NULL\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\trc = cam_cpas_unregister_client(soc_private->cpas_handle);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_ISP, \"CPAS unregistration failed rc=%d\", rc);\n"
                "\n"
                "\trc = cam_soc_util_release_platform_resource(soc_info);\n"
                "\n"
                "\tkfree(soc_private);\n"
                "\tsoc_info->soc_private = NULL;\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\tstruct cam_axi_vote axi_vote = {0};\n"
                "\n"
                "\tsoc_private = soc_info->soc_private;\n",
                "\tstruct cam_axi_vote axi_vote = {0};\n"
                "\n"
                "\tif (!soc_info || !soc_info->soc_private)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsoc_private = soc_info->soc_private;\n",
            ),
            (
                "\tsoc_private = soc_info->soc_private;\n"
                "\n"
                "\trc = cam_soc_util_disable_platform_resource(soc_info, true, false);\n",
                "\tsoc_private = soc_info->soc_private;\n"
                "\tif (!soc_private)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = cam_soc_util_disable_platform_resource(soc_info, true, false);\n",
            ),
        ],
    )

    # =========================================================================
    # 13. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_ver1.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_ver1.c",
        "/* COS17_R10_W3A_CAM_TOP_TPG_VER1_FIX */",
        "cam_top_tpg_ver1.c in_port NULL checks, width underflow, and num_active_dts bounds",
        [
            (
                "\tif ((reserv->in_port[0]->vc > 0xF) ||\n",
                "\tif (!reserv->in_port[0]) { /* COS17_R10_W3A_CAM_TOP_TPG_VER1_FIX */\n"
                "\t\tmutex_unlock(&tpg_hw->hw_info->hw_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif ((reserv->in_port[0]->vc > 0xF) ||\n",
            ),
            (
                "\tif (reserv->in_port[0]->usage_type)\n"
                "\t\ttpg_data->dt_cfg[0].frame_width =\n"
                "\t\t\t((reserv->in_port[0]->right_end -\n"
                "\t\t\t\treserv->in_port[0]->left_start) + 1);\n",
                "\tif (reserv->in_port[0]->usage_type) {\n"
                "\t\tif (reserv->in_port[0]->right_end <\n"
                "\t\t\treserv->in_port[0]->left_start) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\ttpg_data->dt_cfg[0].frame_width =\n"
                "\t\t\t((reserv->in_port[0]->right_end -\n"
                "\t\t\t\treserv->in_port[0]->left_start) + 1);\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 1; i < reserv->num_inport; i++) {\n"
                "\t\tif ((tpg_data->vc_num[0] != reserv->in_port[i]->vc) ||\n",
                "\tfor (i = 1; i < reserv->num_inport; i++) {\n"
                "\t\tif (!reserv->in_port[i]) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tif ((tpg_data->vc_num[0] != reserv->in_port[i]->vc) ||\n",
            ),
            (
                "\tfor (i = 0; i < tpg_data->num_active_dts; i++) {\n",
                "\tif (!tpg_data || !tpg_data->num_active_dts ||\n"
                "\t\ttpg_data->num_active_dts > CAM_TOP_TPG_MAX_SUPPORTED_DT) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < tpg_data->num_active_dts; i++) {\n",
            ),
        ],
    )

    # =========================================================================
    # 14. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_ver2.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_ver2.c",
        "/* COS17_R10_W3A_CAM_TOP_TPG_VER2_FIX */",
        "cam_top_tpg_ver2.c NULL checks and frame_width underflow guard",
        [
            (
                "\ttpg_data = (struct cam_top_tpg_cfg *)tpg_hw->tpg_res.res_priv;\n"
                "\ttpg_data->h_blank_count = reserv->in_port->hbi_cnt;\n"
                "\ttpg_data->v_blank_count = 600;\n"
                "\ttpg_data->dt_cfg[0].data_type = reserv->in_port->dt[0];\n"
                "\ttpg_data->dt_cfg[0].frame_height = reserv->in_port->height;\n"
                "\tif (reserv->in_port->usage_type)\n"
                "\t\ttpg_data->dt_cfg[0].frame_width =\n"
                "\t\t\t((reserv->in_port->right_stop -\n"
                "\t\t\t\treserv->in_port->left_start) + 1);\n",
                "\tif (!reserv->in_port) { /* COS17_R10_W3A_CAM_TOP_TPG_VER2_FIX */\n"
                "\t\tmutex_unlock(&tpg_hw->hw_info->hw_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\ttpg_data = (struct cam_top_tpg_cfg *)tpg_hw->tpg_res.res_priv;\n"
                "\tif (!tpg_data) {\n"
                "\t\tmutex_unlock(&tpg_hw->hw_info->hw_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\ttpg_data->h_blank_count = reserv->in_port->hbi_cnt;\n"
                "\ttpg_data->v_blank_count = 600;\n"
                "\ttpg_data->dt_cfg[0].data_type = reserv->in_port->dt[0];\n"
                "\ttpg_data->dt_cfg[0].frame_height = reserv->in_port->height;\n"
                "\tif (reserv->in_port->usage_type) {\n"
                "\t\tif (reserv->in_port->right_stop < reserv->in_port->left_start) {\n"
                "\t\t\tmutex_unlock(&tpg_hw->hw_info->hw_mutex);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\ttpg_data->dt_cfg[0].frame_width =\n"
                "\t\t\t((reserv->in_port->right_stop -\n"
                "\t\t\t\treserv->in_port->left_start) + 1);\n"
                "\t}\n",
            ),
            (
                "\ttpg_data = (struct cam_top_tpg_cfg  *)tpg_res->res_priv;\n"
                "\tsoc_info = &tpg_hw->hw_info->soc_info;\n"
                "\n"
                "\tif ((tpg_res->res_type != CAM_ISP_RESOURCE_TPG) ||\n",
                "\ttpg_data = (struct cam_top_tpg_cfg  *)tpg_res->res_priv;\n"
                "\tsoc_info = &tpg_hw->hw_info->soc_info;\n"
                "\n"
                "\tif (!tpg_data || (tpg_res->res_type != CAM_ISP_RESOURCE_TPG) ||\n",
            ),
        ],
    )

    # =========================================================================
    # 15. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_ver3.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_ver3.c",
        "/* COS17_R10_W3A_CAM_TOP_TPG_VER3_FIX */",
        "cam_top_tpg_ver3.c vc/dt bounds overflow fix, NULL/underflow guards, and vc_num[0] log",
        [
            (
                "\ttpg_data = (struct cam_top_tpg_cfg *)tpg_hw->tpg_res.res_priv;\n"
                "\n"
                "\tswitch (cmd_type) {\n",
                "\ttpg_data = (struct cam_top_tpg_cfg *)tpg_hw->tpg_res.res_priv;\n"
                "\tif (!tpg_data) /* COS17_R10_W3A_CAM_TOP_TPG_VER3_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tswitch (cmd_type) {\n",
            ),
            (
                "\tif ((reserv->in_port->lane_num <= 0 ||\n",
                "\tif (!reserv->in_port || !reserv->in_port->num_valid_vc_dt ||\n"
                "\t\treserv->in_port->num_valid_vc_dt > CAM_TOP_TPG_MAX_SUPPORTED_DT) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tif ((reserv->in_port->lane_num <= 0 ||\n",
            ),
            (
                "\ttpg_data = (struct cam_top_tpg_cfg *)tpg_hw->tpg_res.res_priv;\n"
                "\tmemset(tpg_data, 0, sizeof(*tpg_data));\n"
                "\tfor (i = 0; i < reserv->in_port->num_valid_vc_dt; i++) {\n",
                "\ttpg_data = (struct cam_top_tpg_cfg *)tpg_hw->tpg_res.res_priv;\n"
                "\tif (!tpg_data) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\tmemset(tpg_data, 0, sizeof(*tpg_data));\n"
                "\tfor (i = 0; i < reserv->in_port->num_valid_vc_dt; i++) {\n",
            ),
            (
                "\t\tif (reserv->in_port->usage_type)\n"
                "\t\t\ttpg_data->dt_cfg[i].frame_width =\n"
                "\t\t\t\t((reserv->in_port->right_stop -\n"
                "\t\t\t\t\treserv->in_port->left_start) + 1);\n",
                "\t\tif (reserv->in_port->usage_type) {\n"
                "\t\t\tif (reserv->in_port->right_stop <\n"
                "\t\t\t\treserv->in_port->left_start) {\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\t\t\ttpg_data->dt_cfg[i].frame_width =\n"
                "\t\t\t\t((reserv->in_port->right_stop -\n"
                "\t\t\t\t\treserv->in_port->left_start) + 1);\n"
                "\t\t}\n",
            ),
            (
                "\t\ttpg_data->vc_num, tpg_data->dt_cfg[0].data_type,\n",
                "\t\ttpg_data->vc_num[0], tpg_data->dt_cfg[0].data_type,\n",
            ),
            (
                "\tfor (i = 0; i < tpg_data->num_active_dts; i++) {\n",
                "\tif (!tpg_data || !tpg_data->num_active_dts ||\n"
                "\t\ttpg_data->num_active_dts > CAM_TOP_TPG_MAX_SUPPORTED_DT) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < tpg_data->num_active_dts; i++) {\n",
            ),
        ],
    )

    # =========================================================================
    # 16. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/sfe_top/cam_sfe_top.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/sfe_top/cam_sfe_top.c",
        "/* COS17_R10_W3A_CAM_SFE_TOP_FIX */",
        "cam_sfe_top.c top_priv type-confusion fix, IRQ bounds/leaks, BW overflow, and arg_size checks",
        [
            (
                "\t\tcurr_l_vote = &top_priv->last_vote[i];\n"
                "\t\tfor (j = 0; j < curr_l_vote->num_paths; j++) {\n",
                "\t\tcurr_l_vote = &top_priv->last_vote[i];\n"
                "\t\tif (curr_l_vote->num_paths > CAM_CPAS_MAX_PATHS_PER_CLIENT)\n"
                "\t\t\treturn NULL; /* COS17_R10_W3A_CAM_SFE_TOP_FIX */\n"
                "\t\tfor (j = 0; j < curr_l_vote->num_paths; j++) {\n",
            ),
            (
                "\t\t\tif (num_paths +\n"
                "\t\t\t\ttop_priv->req_axi_vote[i].num_paths >\n"
                "\t\t\t\tCAM_CPAS_MAX_PATHS_PER_CLIENT) {\n",
                "\t\t\tif (top_priv->req_axi_vote[i].num_paths >\n"
                "\t\t\t\tCAM_CPAS_MAX_PATHS_PER_CLIENT ||\n"
                "\t\t\t\tnum_paths > (CAM_CPAS_MAX_PATHS_PER_CLIENT -\n"
                "\t\t\t\ttop_priv->req_axi_vote[i].num_paths)) {\n",
            ),
            (
                "\tbw_update = (struct cam_sfe_bw_update_args *)cmd_args;\n"
                "\tres = bw_update->node_res;\n",
                "\tif (!cmd_args || arg_size != sizeof(struct cam_sfe_bw_update_args))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbw_update = (struct cam_sfe_bw_update_args *)cmd_args;\n"
                "\tif (bw_update->sfe_vote.num_paths > CAM_CPAS_MAX_PATHS_PER_CLIENT)\n"
                "\t\treturn -EINVAL;\n"
                "\tres = bw_update->node_res;\n",
            ),
            (
                "\tbw_ctrl = (struct cam_sfe_bw_control_args *)cmd_args;\n"
                "\tres = bw_ctrl->node_res;\n"
                "\n"
                "\tif (!res || !res->hw_intf->hw_priv)\n",
                "\tif (!cmd_args || arg_size != sizeof(struct cam_sfe_bw_control_args))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbw_ctrl = (struct cam_sfe_bw_control_args *)cmd_args;\n"
                "\tres = bw_ctrl->node_res;\n"
                "\n"
                "\tif (!res || !res->hw_intf || !res->hw_intf->hw_priv)\n",
            ),
            (
                "\tsize = cdm_util_ops->cdm_required_size_changebase();\n"
                "\tif ((size * 4) > cdm_args->cmd.size) {\n",
                "\tif (!cdm_util_ops->cdm_required_size_changebase ||\n"
                "\t\t!cdm_util_ops->cdm_write_changebase ||\n"
                "\t\t!cdm_args->cmd.cmd_buf_addr)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsize = cdm_util_ops->cdm_required_size_changebase();\n"
                "\tif (size > (cdm_args->cmd.size / 4)) {\n",
            ),
            (
                "\tres = clk_update->node_res;\n"
                "\n"
                "\tif (!res || !res->hw_intf->hw_priv) {\n",
                "\tres = clk_update->node_res;\n"
                "\n"
                "\tif (!res || !res->hw_intf || !res->hw_intf->hw_priv) {\n",
            ),
            (
                "static int cam_sfe_set_top_debug(\n"
                "\tstruct cam_sfe_top_priv *top_priv,\n"
                "\tvoid *cmd_args)\n"
                "{\n"
                "\tuint32_t *sfe_debug;\n"
                "\n"
                "\tsfe_debug = (uint32_t *)cmd_args;\n",
                "static int cam_sfe_set_top_debug(\n"
                "\tstruct cam_sfe_top_priv *top_priv,\n"
                "\tvoid *cmd_args, uint32_t arg_size)\n"
                "{\n"
                "\tuint32_t *sfe_debug;\n"
                "\n"
                "\tif (!cmd_args || arg_size != sizeof(uint32_t))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsfe_debug = (uint32_t *)cmd_args;\n",
            ),
            (
                "\tsoc_info = top_priv->common_data.soc_info;\n"
                "\tsoc_private = soc_info->soc_private;\n",
                "\tsoc_info = top_priv->common_data.soc_info;\n"
                "\tif (!soc_info)\n"
                "\t\treturn -EINVAL;\n"
                "\tsoc_private = soc_info->soc_private;\n",
            ),
            (
                "\tcase CAM_ISP_HW_CMD_SET_SFE_DEBUG_CFG:\n"
                "\t\trc = cam_sfe_set_top_debug(top_priv, cmd_args);\n",
                "\tcase CAM_ISP_HW_CMD_SET_SFE_DEBUG_CFG:\n"
                "\t\trc = cam_sfe_set_top_debug(top_priv, cmd_args, arg_size);\n",
            ),
            (
                "\tif (!device_priv || !reserve_args) {\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"Error invalid input arguments\");\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tif (!device_priv || !reserve_args ||\n"
                "\t\targ_size != sizeof(struct cam_sfe_acquire_args)) {\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"Error invalid input arguments\");\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\tif (!device_priv || !release_args) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Invalid input arguments\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\ttop_priv = (struct cam_sfe_top_priv   *)device_priv;\n"
                "\tin_res = (struct cam_isp_resource_node *)release_args;\n",
                "\tif (!device_priv || !release_args ||\n"
                "\t\targ_size != sizeof(struct cam_isp_resource_node)) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Invalid input arguments\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\ttop_priv = (struct cam_sfe_top_priv   *)device_priv;\n"
                "\tin_res = (struct cam_isp_resource_node *)release_args;\n"
                "\tif (!in_res->hw_intf)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tres = th_payload->handler_priv;\n"
                "\tpath_data = res->res_priv;\n"
                "\ttop_priv = path_data->priv;\n"
                "\n"
                "\tCAM_DBG(CAM_SFE, \"Top error IRQ Received\");\n",
                "\tif (!th_payload || !th_payload->handler_priv ||\n"
                "\t\tth_payload->num_registers > CAM_SFE_IRQ_REGISTERS_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tres = th_payload->handler_priv;\n"
                "\tpath_data = res->res_priv;\n"
                "\tif (!path_data || !path_data->top_priv || !path_data->path_reg_data)\n"
                "\t\treturn -EINVAL;\n"
                "\ttop_priv = path_data->top_priv;\n"
                "\n"
                "\tCAM_DBG(CAM_SFE, \"Top error IRQ Received\");\n",
            ),
            (
                "\tres = th_payload->handler_priv;\n"
                "\tpath_data = res->res_priv;\n"
                "\ttop_priv = path_data->top_priv;\n"
                "\n"
                "\trc  = cam_sfe_top_get_evt_payload(top_priv, &evt_payload);\n",
                "\tif (!th_payload || !th_payload->handler_priv ||\n"
                "\t\tth_payload->num_registers > CAM_SFE_IRQ_REGISTERS_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tres = th_payload->handler_priv;\n"
                "\tpath_data = res->res_priv;\n"
                "\tif (!path_data || !path_data->top_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\ttop_priv = path_data->top_priv;\n"
                "\n"
                "\trc  = cam_sfe_top_get_evt_payload(top_priv, &evt_payload);\n",
            ),
            (
                "\t\tif (path_data->sof_eof_handle < 1) {\n"
                "\t\t\tCAM_ERR(CAM_SFE, \"Failed to subscribe SOF/EOF IRQ\");\n"
                "\t\t\tpath_data->sof_eof_handle = 0;\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
                "\t\tif (path_data->sof_eof_handle < 1) {\n"
                "\t\t\tCAM_ERR(CAM_SFE, \"Failed to subscribe SOF/EOF IRQ\");\n"
                "\t\t\tpath_data->sof_eof_handle = 0;\n"
                "\t\t\tif (path_data->error_irq_handle > 0) {\n"
                "\t\t\t\tcam_irq_controller_unsubscribe_irq(\n"
                "\t\t\t\t\ttop_priv->common_data.sfe_irq_controller,\n"
                "\t\t\t\t\tpath_data->error_irq_handle);\n"
                "\t\t\t\tpath_data->error_irq_handle = 0;\n"
                "\t\t\t}\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
            ),
            (
                "\tif (path_data->error_irq_handle > 0) {\n"
                "\t\tcam_irq_controller_unsubscribe_irq(\n"
                "\t\t\ttop_priv->common_data.sfe_irq_controller,\n"
                "\t\t\tpath_data->error_irq_handle);\n"
                "\t}\n"
                "\n"
                "\tif (path_data->sof_eof_handle > 0) {\n"
                "\t\tcam_irq_controller_unsubscribe_irq(\n"
                "\t\t\ttop_priv->common_data.sfe_irq_controller,\n"
                "\t\t\tpath_data->sof_eof_handle);\n"
                "\t}\n",
                "\tif (path_data->error_irq_handle > 0) {\n"
                "\t\tcam_irq_controller_unsubscribe_irq(\n"
                "\t\t\ttop_priv->common_data.sfe_irq_controller,\n"
                "\t\t\tpath_data->error_irq_handle);\n"
                "\t\tpath_data->error_irq_handle = 0;\n"
                "\t}\n"
                "\n"
                "\tif (path_data->sof_eof_handle > 0) {\n"
                "\t\tcam_irq_controller_unsubscribe_irq(\n"
                "\t\t\ttop_priv->common_data.sfe_irq_controller,\n"
                "\t\t\tpath_data->sof_eof_handle);\n"
                "\t\tpath_data->sof_eof_handle = 0;\n"
                "\t}\n",
            ),
            (
                "\tstruct cam_sfe_top                *sfe_top;\n"
                "\tstruct cam_sfe_top_hw_info        *sfe_top_hw_info =\n"
                "\t\t(struct cam_sfe_top_hw_info *)top_hw_info;\n"
                "\n"
                "\tsfe_top = kzalloc(sizeof(struct cam_sfe_top), GFP_KERNEL);\n",
                "\tstruct cam_sfe_top                *sfe_top;\n"
                "\tstruct cam_sfe_top_hw_info        *sfe_top_hw_info =\n"
                "\t\t(struct cam_sfe_top_hw_info *)top_hw_info;\n"
                "\n"
                "\tif (!sfe_top_ptr)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!soc_info || !hw_intf || !top_hw_info) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tsfe_top = kzalloc(sizeof(struct cam_sfe_top), GFP_KERNEL);\n",
            ),
            (
                "\tCAM_DBG(CAM_SFE,\n"
                "\t\t\"Deinit SFE [%u] top with hw_version 0x%x\",\n"
                "\t\ttop_priv->common_data.hw_intf->hw_idx,\n"
                "\t\thw_version);\n",
                "\tCAM_DBG(CAM_SFE,\n"
                "\t\t\"Deinit SFE [%u] top with hw_version 0x%x\",\n"
                "\t\ttop_priv->common_data.hw_intf ?\n"
                "\t\t\ttop_priv->common_data.hw_intf->hw_idx : 0,\n"
                "\t\thw_version);\n",
            ),
        ],
    )

    # =========================================================================
    # 17. techpack/camera/drivers/cam_isp/isp_hw_mgr/hw_utils/cam_isp_packet_parser.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/hw_utils/cam_isp_packet_parser.c",
        "/* COS17_R10_W3A_CAM_ISP_PKT_PARSER_FIX */",
        "cam_isp_packet_parser.c dual_config OOB, IO offset bounds, hw_entry/kmd overflow guards",
        [
            (
                "\tif (num_ent + 1 >= prepare->max_hw_update_entries) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Insufficient  HW entries :%d %d\",\n"
                "\t\t\tnum_ent, prepare->max_hw_update_entries);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tlist_for_each_entry(hw_mgr_res, res_list_isp_src, list) {\n",
                "\tif (prepare->max_hw_update_entries < 2 || /* COS17_R10_W3A_CAM_ISP_PKT_PARSER_FIX */\n"
                "\t\tnum_ent >= prepare->max_hw_update_entries - 1) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Insufficient  HW entries :%d %d\",\n"
                "\t\t\tnum_ent, prepare->max_hw_update_entries);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tlist_for_each_entry(hw_mgr_res, res_list_isp_src, list) {\n",
            ),
            (
                "\t\t\tget_base.cmd.size  = kmd_buf_info->size -\n"
                "\t\t\t\t\tkmd_buf_info->used_bytes;\n",
                "\t\t\tif (kmd_buf_info->used_bytes >= kmd_buf_info->size)\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\tget_base.cmd.size  = kmd_buf_info->size -\n"
                "\t\t\t\t\tkmd_buf_info->used_bytes;\n",
            ),
            (
                "\t\t\tif (dual_config->stripes[ports_plane_idx].port_id == 0)\n"
                "\t\t\t\tcontinue;\n",
                "\t\t\tif ((size_t)ports_plane_idx + CAM_PACKET_MAX_PLANES >\n"
                "\t\t\t\t(remain_len - offsetof(struct cam_isp_dual_config, stripes)) /\n"
                "\t\t\t\tsizeof(struct cam_isp_dual_stripe_config)) {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"dual stripe idx %u OOB\", ports_plane_idx);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t}\n"
                "\t\t\tif (dual_config->stripes[ports_plane_idx].port_id == 0)\n"
                "\t\t\t\tcontinue;\n",
            ),
            (
                "\t\t/* One hw entry space required for left or right or common */\n"
                "\t\tif (num_ent + 1 >= prepare->max_hw_update_entries) {\n",
                "\t\t/* One hw entry space required for left or right or common */\n"
                "\t\tif (prepare->max_hw_update_entries < 2 ||\n"
                "\t\t\tnum_ent >= prepare->max_hw_update_entries - 1) {\n",
            ),
            (
                "\t\t\t\thw_entry[num_ent].flags = CAM_ISP_IQ_BL;\n"
                "\t\t\t\tnum_ent = prepare->num_hw_update_entries;\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tcase CAM_ISP_PACKET_META_GENERIC_BLOB_RIGHT:\n",
                "\t\t\t\tif (num_ent < prepare->num_hw_update_entries)\n"
                "\t\t\t\t\thw_entry[num_ent].flags = CAM_ISP_IQ_BL;\n"
                "\t\t\t\tnum_ent = prepare->num_hw_update_entries;\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tcase CAM_ISP_PACKET_META_GENERIC_BLOB_RIGHT:\n",
            ),
            (
                "\t\t\t\thw_entry[num_ent].flags = CAM_ISP_IQ_BL;\n"
                "\t\t\t\tnum_ent = prepare->num_hw_update_entries;\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tcase CAM_ISP_PACKET_META_GENERIC_BLOB_COMMON: {\n",
                "\t\t\t\tif (num_ent < prepare->num_hw_update_entries)\n"
                "\t\t\t\t\thw_entry[num_ent].flags = CAM_ISP_IQ_BL;\n"
                "\t\t\t\tnum_ent = prepare->num_hw_update_entries;\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tcase CAM_ISP_PACKET_META_GENERIC_BLOB_COMMON: {\n",
            ),
            (
                "\t\t\thw_entry[num_ent].flags = CAM_ISP_IQ_BL;\n"
                "\t\t\tnum_ent = prepare->num_hw_update_entries;\n"
                "\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tcase CAM_ISP_PACKET_META_REG_DUMP_ON_FLUSH:\n",
                "\t\t\tif (num_ent < prepare->num_hw_update_entries)\n"
                "\t\t\t\thw_entry[num_ent].flags = CAM_ISP_IQ_BL;\n"
                "\t\t\tnum_ent = prepare->num_hw_update_entries;\n"
                "\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tcase CAM_ISP_PACKET_META_REG_DUMP_ON_FLUSH:\n",
            ),
            (
                "\tif (prepare->num_hw_update_entries + 1 >=\n"
                "\t\t\tprepare->max_hw_update_entries) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Insufficient  HW entries :%d %d\",\n"
                "\t\t\tprepare->num_hw_update_entries,\n"
                "\t\t\tprepare->max_hw_update_entries);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < prepare->packet->num_io_configs; i++) {\n",
                "\tif (prepare->max_hw_update_entries < 2 ||\n"
                "\t\tprepare->num_hw_update_entries >=\n"
                "\t\tprepare->max_hw_update_entries - 1) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Insufficient  HW entries :%d %d\",\n"
                "\t\t\tprepare->num_hw_update_entries,\n"
                "\t\t\tprepare->max_hw_update_entries);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < prepare->packet->num_io_configs; i++) {\n",
            ),
            (
                "\t\t\t\t/* need to update with offset */\n"
                "\t\t\t\tio_addr[plane_id] +=\n"
                "\t\t\t\t\t\tio_cfg[i].offsets[plane_id];\n"
                "\t\t\t\tCAM_DBG(CAM_ISP,\n"
                "\t\t\t\t\t\"get io_addr for plane %d: 0x%llx, mem_hdl=0x%x\",\n"
                "\t\t\t\t\tplane_id, io_addr[plane_id],\n"
                "\t\t\t\t\tio_cfg[i].mem_handle[plane_id]);\n"
                "\n"
                "\t\t\t\tCAM_DBG(CAM_ISP,\n"
                "\t\t\t\t\t\"mmu_hdl=0x%x, size=%d, end=0x%x\",\n"
                "\t\t\t\t\tmmu_hdl, (int)size,\n"
                "\t\t\t\t\tio_addr[plane_id]+size);\n"
                "\n"
                "\t\t\t}\n"
                "\t\t\tif (!plane_id) {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"No valid planes for res%d\",\n"
                "\t\t\t\t\tres->res_id);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif ((kmd_buf_info->used_bytes + io_cfg_used_bytes) <\n"
                "\t\t\t\tkmd_buf_info->size) {\n"
                "\t\t\t\tkmd_buf_remain_size = kmd_buf_info->size -\n"
                "\t\t\t\t\t(kmd_buf_info->used_bytes +\n"
                "\t\t\t\t\tio_cfg_used_bytes);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\t\t\"no free kmd memory for base %d\",\n"
                "\t\t\t\t\tbase_idx);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\t\t\tupdate_buf.res = res;\n"
                "\t\t\tupdate_buf.cmd_type = CAM_ISP_HW_CMD_GET_BUF_UPDATE;\n",
                "\t\t\t\tif ((size_t)io_cfg[i].offsets[plane_id] >= size) {\n"
                "\t\t\t\t\tCAM_ERR(CAM_ISP, \"io offset %u >= size %zu\",\n"
                "\t\t\t\t\t\tio_cfg[i].offsets[plane_id], size);\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\t}\n"
                "\t\t\t\t/* need to update with offset */\n"
                "\t\t\t\tio_addr[plane_id] +=\n"
                "\t\t\t\t\t\tio_cfg[i].offsets[plane_id];\n"
                "\t\t\t\tCAM_DBG(CAM_ISP,\n"
                "\t\t\t\t\t\"get io_addr for plane %d: 0x%llx, mem_hdl=0x%x\",\n"
                "\t\t\t\t\tplane_id, io_addr[plane_id],\n"
                "\t\t\t\t\tio_cfg[i].mem_handle[plane_id]);\n"
                "\n"
                "\t\t\t\tCAM_DBG(CAM_ISP,\n"
                "\t\t\t\t\t\"mmu_hdl=0x%x, size=%d, end=0x%x\",\n"
                "\t\t\t\t\tmmu_hdl, (int)size,\n"
                "\t\t\t\t\tio_addr[plane_id]+size);\n"
                "\n"
                "\t\t\t}\n"
                "\t\t\tif (!plane_id) {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"No valid planes for res%d\",\n"
                "\t\t\t\t\tres->res_id);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (kmd_buf_info->used_bytes < kmd_buf_info->size &&\n"
                "\t\t\t\tio_cfg_used_bytes < (kmd_buf_info->size -\n"
                "\t\t\t\tkmd_buf_info->used_bytes)) {\n"
                "\t\t\t\tkmd_buf_remain_size = kmd_buf_info->size -\n"
                "\t\t\t\t\tkmd_buf_info->used_bytes -\n"
                "\t\t\t\t\tio_cfg_used_bytes;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\t\t\"no free kmd memory for base %d\",\n"
                "\t\t\t\t\tbase_idx);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\t\t\tupdate_buf.res = res;\n"
                "\t\t\tupdate_buf.cmd_type = CAM_ISP_HW_CMD_GET_BUF_UPDATE;\n",
            ),
            (
                "\t\t\tiova_addr = frame_header_info->frame_header_iova_addr;\n"
                "\t\t\tif ((frame_header_info->frame_header_enable) &&\n",
                "\t\t\tiova_addr = frame_header_info ?\n"
                "\t\t\t\tframe_header_info->frame_header_iova_addr : 0;\n"
                "\t\t\tif (frame_header_info &&\n"
                "\t\t\t\t(frame_header_info->frame_header_enable) &&\n",
            ),
            (
                "\t\t\tif (wm_update.fh_enabled) {\n",
                "\t\t\tif (wm_update.fh_enabled && frame_header_info) {\n",
            ),
            (
                "\t\t\t\t/* need to update with offset */\n"
                "\t\t\t\tio_addr[plane_id] +=\n"
                "\t\t\t\t\t\tio_cfg[i].offsets[plane_id];\n"
                "\t\t\t\tCAM_DBG(CAM_ISP,\n"
                "\t\t\t\t\t\"get io_addr for plane %d: 0x%llx, mem_hdl=0x%x\",\n"
                "\t\t\t\t\tplane_id, io_addr[plane_id],\n"
                "\t\t\t\t\tio_cfg[i].mem_handle[plane_id]);\n"
                "\n"
                "\t\t\t\tCAM_DBG(CAM_ISP,\n"
                "\t\t\t\t\t\"mmu_hdl=0x%x, size=%d, end=0x%x\",\n"
                "\t\t\t\t\tmmu_hdl, (int)size,\n"
                "\t\t\t\t\tio_addr[plane_id]+size);\n"
                "\n"
                "\t\t\t}\n"
                "\t\t\tif (!plane_id) {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"No valid planes for res%d\",\n"
                "\t\t\t\t\tres->res_id);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif ((kmd_buf_info->used_bytes + io_cfg_used_bytes) <\n"
                "\t\t\t\tkmd_buf_info->size) {\n"
                "\t\t\t\tkmd_buf_remain_size = kmd_buf_info->size -\n"
                "\t\t\t\t\t(kmd_buf_info->used_bytes +\n"
                "\t\t\t\t\tio_cfg_used_bytes);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\t\t\"no free kmd memory for base %d\",\n"
                "\t\t\t\t\tbase_idx);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\t\t\tupdate_buf.res = res;\n"
                "\t\t\tupdate_buf.cmd_type = CAM_ISP_HW_CMD_GET_BUF_UPDATE_RM;\n",
                "\t\t\t\tif ((size_t)io_cfg[i].offsets[plane_id] >= size) {\n"
                "\t\t\t\t\tCAM_ERR(CAM_ISP, \"io offset %u >= size %zu\",\n"
                "\t\t\t\t\t\tio_cfg[i].offsets[plane_id], size);\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\t}\n"
                "\t\t\t\t/* need to update with offset */\n"
                "\t\t\t\tio_addr[plane_id] +=\n"
                "\t\t\t\t\t\tio_cfg[i].offsets[plane_id];\n"
                "\t\t\t\tCAM_DBG(CAM_ISP,\n"
                "\t\t\t\t\t\"get io_addr for plane %d: 0x%llx, mem_hdl=0x%x\",\n"
                "\t\t\t\t\tplane_id, io_addr[plane_id],\n"
                "\t\t\t\t\tio_cfg[i].mem_handle[plane_id]);\n"
                "\n"
                "\t\t\t\tCAM_DBG(CAM_ISP,\n"
                "\t\t\t\t\t\"mmu_hdl=0x%x, size=%d, end=0x%x\",\n"
                "\t\t\t\t\tmmu_hdl, (int)size,\n"
                "\t\t\t\t\tio_addr[plane_id]+size);\n"
                "\n"
                "\t\t\t}\n"
                "\t\t\tif (!plane_id) {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"No valid planes for res%d\",\n"
                "\t\t\t\t\tres->res_id);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (kmd_buf_info->used_bytes < kmd_buf_info->size &&\n"
                "\t\t\t\tio_cfg_used_bytes < (kmd_buf_info->size -\n"
                "\t\t\t\tkmd_buf_info->used_bytes)) {\n"
                "\t\t\t\tkmd_buf_remain_size = kmd_buf_info->size -\n"
                "\t\t\t\t\tkmd_buf_info->used_bytes -\n"
                "\t\t\t\t\tio_cfg_used_bytes;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\t\t\"no free kmd memory for base %d\",\n"
                "\t\t\t\t\tbase_idx);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\t\t\tupdate_buf.res = res;\n"
                "\t\t\tupdate_buf.cmd_type = CAM_ISP_HW_CMD_GET_BUF_UPDATE_RM;\n",
            ),
            (
                "\tif (prepare->num_hw_update_entries + 1 >=\n"
                "\t\tprepare->max_hw_update_entries) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Insufficient  HW entries :%d %d\",\n"
                "\t\t\tprepare->num_hw_update_entries,\n"
                "\t\t\tprepare->max_hw_update_entries);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treg_update_size = 0;\n"
                "\tlist_for_each_entry(hw_mgr_res, res_list_isp_src, list) {\n",
                "\tif (prepare->max_hw_update_entries < 2 ||\n"
                "\t\tprepare->num_hw_update_entries >=\n"
                "\t\tprepare->max_hw_update_entries - 1) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Insufficient  HW entries :%d %d\",\n"
                "\t\t\tprepare->num_hw_update_entries,\n"
                "\t\t\tprepare->max_hw_update_entries);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treg_update_size = 0;\n"
                "\tlist_for_each_entry(hw_mgr_res, res_list_isp_src, list) {\n",
            ),
            (
                "\t\t\tif (kmd_buf_info->size > (kmd_buf_info->used_bytes +\n"
                "\t\t\t\treg_update_size)) {\n"
                "\t\t\t\tkmd_buf_remain_size =  kmd_buf_info->size -\n"
                "\t\t\t\t\t(kmd_buf_info->used_bytes +\n"
                "\t\t\t\t\treg_update_size);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"no free mem %d %d %d\",\n"
                "\t\t\t\t\tbase_idx, kmd_buf_info->size,\n"
                "\t\t\t\t\tkmd_buf_info->used_bytes +\n"
                "\t\t\t\t\treg_update_size);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tget_regup.cmd.cmd_buf_addr = kmd_buf_info->cpu_addr +\n"
                "\t\t\t\tkmd_buf_info->used_bytes/4 +\n"
                "\t\t\t\treg_update_size/4;\n"
                "\t\t\tget_regup.cmd.size = kmd_buf_remain_size;\n"
                "\t\t\tget_regup.cmd_type = CAM_ISP_HW_CMD_GET_REG_UPDATE;\n",
                "\t\t\tif (kmd_buf_info->used_bytes < kmd_buf_info->size &&\n"
                "\t\t\t\treg_update_size < (kmd_buf_info->size -\n"
                "\t\t\t\tkmd_buf_info->used_bytes)) {\n"
                "\t\t\t\tkmd_buf_remain_size =  kmd_buf_info->size -\n"
                "\t\t\t\t\tkmd_buf_info->used_bytes -\n"
                "\t\t\t\t\treg_update_size;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"no free mem %d %d %d\",\n"
                "\t\t\t\t\tbase_idx, kmd_buf_info->size,\n"
                "\t\t\t\t\treg_update_size);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tget_regup.cmd.cmd_buf_addr = kmd_buf_info->cpu_addr +\n"
                "\t\t\t\tkmd_buf_info->used_bytes/4 +\n"
                "\t\t\t\treg_update_size/4;\n"
                "\t\t\tget_regup.cmd.size = kmd_buf_remain_size;\n"
                "\t\t\tget_regup.cmd_type = CAM_ISP_HW_CMD_GET_REG_UPDATE;\n",
            ),
            (
                "\tif (prepare->num_hw_update_entries + 1 >=\n"
                "\t\tprepare->max_hw_update_entries) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Insufficient  HW entries :%d %d\",\n"
                "\t\t\tprepare->num_hw_update_entries,\n"
                "\t\t\tprepare->max_hw_update_entries);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treg_update_size = 0;\n"
                "\tlist_for_each_entry(hw_mgr_res, res_list_isp_rd, list) {\n",
                "\tif (prepare->max_hw_update_entries < 2 ||\n"
                "\t\tprepare->num_hw_update_entries >=\n"
                "\t\tprepare->max_hw_update_entries - 1) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Insufficient  HW entries :%d %d\",\n"
                "\t\t\tprepare->num_hw_update_entries,\n"
                "\t\t\tprepare->max_hw_update_entries);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treg_update_size = 0;\n"
                "\tlist_for_each_entry(hw_mgr_res, res_list_isp_rd, list) {\n",
            ),
            (
                "\t\t\tif (kmd_buf_info->size > (kmd_buf_info->used_bytes +\n"
                "\t\t\t\treg_update_size)) {\n"
                "\t\t\t\tkmd_buf_remain_size =  kmd_buf_info->size -\n"
                "\t\t\t\t\t(kmd_buf_info->used_bytes +\n"
                "\t\t\t\t\treg_update_size);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"no free mem %d %d %d\",\n"
                "\t\t\t\t\tbase_idx, kmd_buf_info->size,\n"
                "\t\t\t\t\tkmd_buf_info->used_bytes +\n"
                "\t\t\t\t\treg_update_size);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tget_regup.cmd.cmd_buf_addr = kmd_buf_info->cpu_addr +\n"
                "\t\t\t\tkmd_buf_info->used_bytes/4 +\n"
                "\t\t\t\treg_update_size/4;\n"
                "\t\t\tget_regup.cmd.size = kmd_buf_remain_size;\n"
                "\t\t\tget_regup.cmd_type = CAM_ISP_HW_CMD_FE_TRIGGER_CMD;\n",
                "\t\t\tif (kmd_buf_info->used_bytes < kmd_buf_info->size &&\n"
                "\t\t\t\treg_update_size < (kmd_buf_info->size -\n"
                "\t\t\t\tkmd_buf_info->used_bytes)) {\n"
                "\t\t\t\tkmd_buf_remain_size =  kmd_buf_info->size -\n"
                "\t\t\t\t\tkmd_buf_info->used_bytes -\n"
                "\t\t\t\t\treg_update_size;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"no free mem %d %d %d\",\n"
                "\t\t\t\t\tbase_idx, kmd_buf_info->size,\n"
                "\t\t\t\t\treg_update_size);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tget_regup.cmd.cmd_buf_addr = kmd_buf_info->cpu_addr +\n"
                "\t\t\t\tkmd_buf_info->used_bytes/4 +\n"
                "\t\t\t\treg_update_size/4;\n"
                "\t\t\tget_regup.cmd.size = kmd_buf_remain_size;\n"
                "\t\t\tget_regup.cmd_type = CAM_ISP_HW_CMD_FE_TRIGGER_CMD;\n",
            ),
            (
                "\tif (kmd_buf_info->size > (kmd_buf_info->used_bytes +\n"
                "\t\t\tadd_wait_size)) {\n"
                "\t\tkmd_buf_remain_size =  kmd_buf_info->size -\n"
                "\t\t\t(kmd_buf_info->used_bytes + add_wait_size);\n"
                "\t} else {\n",
                "\tif (kmd_buf_info->used_bytes < kmd_buf_info->size &&\n"
                "\t\tadd_wait_size < (kmd_buf_info->size -\n"
                "\t\tkmd_buf_info->used_bytes)) {\n"
                "\t\tkmd_buf_remain_size =  kmd_buf_info->size -\n"
                "\t\t\tkmd_buf_info->used_bytes - add_wait_size;\n"
                "\t} else {\n",
            ),
            (
                "\tif (prepare->num_hw_update_entries + 1 >=\n"
                "\t\t\t\tprepare->max_hw_update_entries) {\n",
                "\tif (prepare->max_hw_update_entries < 2 ||\n"
                "\t\tprepare->num_hw_update_entries >=\n"
                "\t\tprepare->max_hw_update_entries - 1) {\n",
            ),
            (
                "\tif (kmd_buf_info->size > (kmd_buf_info->used_bytes +\n"
                "\t\t\tadd_trigger_size)) {\n"
                "\t\tkmd_buf_remain_size =  kmd_buf_info->size -\n"
                "\t\t\t(kmd_buf_info->used_bytes + add_trigger_size);\n"
                "\t} else {\n",
                "\tif (kmd_buf_info->used_bytes < kmd_buf_info->size &&\n"
                "\t\tadd_trigger_size < (kmd_buf_info->size -\n"
                "\t\tkmd_buf_info->used_bytes)) {\n"
                "\t\tkmd_buf_remain_size =  kmd_buf_info->size -\n"
                "\t\t\tkmd_buf_info->used_bytes - add_trigger_size;\n"
                "\t} else {\n",
            ),
        ],
    )

    # =========================================================================
    # 18. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/sfe_bus/cam_sfe_bus_rd.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/sfe_bus/cam_sfe_bus_rd.c",
        "/* COS17_R10_W3A_CAM_SFE_BUS_RD_FIX */",
        "cam_sfe_bus_rd.c IRQ bounds/leaks, arg_size/NULL checks, and init unwind fixes",
        [
            (
                "\tif (*evt_payload == NULL) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"No payload to put\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!evt_payload || *evt_payload == NULL) { /* COS17_R10_W3A_CAM_SFE_BUS_RD_FIX */\n"
                "\t\tCAM_ERR(CAM_SFE, \"No payload to put\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tbus_priv = th_payload->handler_priv;\n"
                "\tCAM_DBG(CAM_SFE, \"Top Bus RD IRQ Received\");\n",
                "\tif (!th_payload || !th_payload->handler_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbus_priv = th_payload->handler_priv;\n"
                "\tCAM_DBG(CAM_SFE, \"Top Bus RD IRQ Received\");\n",
            ),
            (
                "\tbus_priv = th_payload->handler_priv;\n"
                "\trc  = cam_sfe_bus_rd_get_evt_payload(\n"
                "\t\t&bus_priv->common_data, &evt_payload);\n",
                "\tif (!th_payload || !th_payload->handler_priv ||\n"
                "\t\tth_payload->num_registers > CAM_SFE_BUS_RD_IRQ_REGISTERS_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbus_priv = th_payload->handler_priv;\n"
                "\trc  = cam_sfe_bus_rd_get_evt_payload(\n"
                "\t\t&bus_priv->common_data, &evt_payload);\n",
            ),
            (
                "\trsrc_data = (struct cam_sfe_bus_rd_data *)\n"
                "\t\tsecure_mode->res->res_priv;\n"
                "\tmode = (uint32_t *)secure_mode->data;\n"
                "\t*mode = (rsrc_data->secure_mode == CAM_SECURE_MODE_SECURE) ?\n",
                "\tif (!cmd_args || arg_size != sizeof(struct cam_isp_hw_get_cmd_update) ||\n"
                "\t\t!secure_mode->res || !secure_mode->data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trsrc_data = (struct cam_sfe_bus_rd_data *)\n"
                "\t\tsecure_mode->res->res_priv;\n"
                "\tif (!rsrc_data)\n"
                "\t\treturn -EINVAL;\n"
                "\tmode = (uint32_t *)secure_mode->data;\n"
                "\t*mode = (rsrc_data->secure_mode == CAM_SECURE_MODE_SECURE) ?\n",
            ),
            (
                "\tif (!bus_priv || !acquire_args) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Invalid Param\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!bus_priv || !acquire_args ||\n"
                "\t\targs_size != sizeof(struct cam_sfe_acquire_args)) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Invalid Param\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (num_rm < 1)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (num_rm < 1 || num_rm > CAM_PACKET_MAX_PLANES)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (!bus_priv || !release_args) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Invalid input bus_priv %pK release_args %pK\",\n"
                "\t\t\tbus_priv, release_args);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsfe_bus_rd = release_args;\n"
                "\trsrc_data = sfe_bus_rd->res_priv;\n",
                "\tif (!bus_priv || !release_args ||\n"
                "\t\targs_size != sizeof(struct cam_isp_resource_node)) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Invalid input bus_priv %pK release_args %pK\",\n"
                "\t\t\tbus_priv, release_args);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsfe_bus_rd = release_args;\n"
                "\trsrc_data = sfe_bus_rd->res_priv;\n"
                "\tif (!rsrc_data)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tfor (i = 0; i < rsrc_data->num_rm; i++)\n"
                "\t\tcam_sfe_bus_release_rm(bus_priv, rsrc_data->rm_res[i]);\n"
                "\trsrc_data->num_rm = 0;\n",
                "\tfor (i = 0; i < rsrc_data->num_rm; i++) {\n"
                "\t\tif (rsrc_data->rm_res[i]) {\n"
                "\t\t\tcam_sfe_bus_release_rm(bus_priv, rsrc_data->rm_res[i]);\n"
                "\t\t\trsrc_data->rm_res[i] = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\trsrc_data->num_rm = 0;\n",
            ),
            (
                "\tbus_priv = (struct cam_sfe_bus_rd_priv  *) priv;\n"
                "\tupdate_buf =  (struct cam_isp_hw_get_cmd_update *) cmd_args;\n"
                "\n"
                "\tsfe_bus_rd_data = (struct cam_sfe_bus_rd_data *)\n"
                "\t\tupdate_buf->res->res_priv;\n"
                "\n"
                "\tif (!sfe_bus_rd_data || !sfe_bus_rd_data->cdm_util_ops) {\n",
                "\tif (!priv || !cmd_args ||\n"
                "\t\targ_size != sizeof(struct cam_isp_hw_get_cmd_update))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbus_priv = (struct cam_sfe_bus_rd_priv  *) priv;\n"
                "\tupdate_buf =  (struct cam_isp_hw_get_cmd_update *) cmd_args;\n"
                "\tif (!update_buf->res || !update_buf->rm_update ||\n"
                "\t\t!update_buf->cmd.cmd_buf_addr ||\n"
                "\t\t(!update_buf->use_scratch_cfg && !update_buf->rm_update->io_cfg))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsfe_bus_rd_data = (struct cam_sfe_bus_rd_data *)\n"
                "\t\tupdate_buf->res->res_priv;\n"
                "\n"
                "\tif (!sfe_bus_rd_data || !sfe_bus_rd_data->cdm_util_ops) {\n",
            ),
            (
                "\t/* cdm util returns dwords, need to convert to bytes */\n"
                "\tif ((size * 4) > update_buf->cmd.size) {\n",
                "\t/* cdm util returns dwords, need to convert to bytes */\n"
                "\tif (size > (update_buf->cmd.size / 4)) {\n",
            ),
            (
                "\tbus_priv = (struct cam_sfe_bus_rd_priv  *) priv;\n"
                "\tfe_upd_args = (struct cam_sfe_fe_update_args *)cmd_args;\n"
                "\n"
                "\tsfe_bus_rd_data = (struct cam_sfe_bus_rd_data *)\n"
                "\t\tfe_upd_args->node_res->res_priv;\n",
                "\tif (!priv || !cmd_args ||\n"
                "\t\targ_size != sizeof(struct cam_sfe_fe_update_args))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbus_priv = (struct cam_sfe_bus_rd_priv  *) priv;\n"
                "\tfe_upd_args = (struct cam_sfe_fe_update_args *)cmd_args;\n"
                "\tif (!fe_upd_args->node_res)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsfe_bus_rd_data = (struct cam_sfe_bus_rd_data *)\n"
                "\t\tfe_upd_args->node_res->res_priv;\n",
            ),
            (
                "\t\tif (bus_priv->error_irq_handle < 1) {\n"
                "\t\t\tCAM_ERR(CAM_SFE, \"Failed to subscribe error IRQ\");\n"
                "\t\t\tbus_priv->error_irq_handle = 0;\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
                "\t\tif (bus_priv->error_irq_handle < 1) {\n"
                "\t\t\tCAM_ERR(CAM_SFE, \"Failed to subscribe error IRQ\");\n"
                "\t\t\tbus_priv->error_irq_handle = 0;\n"
                "\t\t\tif (bus_priv->irq_handle > 0) {\n"
                "\t\t\t\tcam_irq_controller_unsubscribe_irq(\n"
                "\t\t\t\t\tbus_priv->common_data.sfe_irq_controller,\n"
                "\t\t\t\t\tbus_priv->irq_handle);\n"
                "\t\t\t\tbus_priv->irq_handle = 0;\n"
                "\t\t\t}\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!soc_info || !hw_intf || !bus_hw_info) {\n",
                "\tif (!soc_info || !hw_intf || !bus_hw_info || !sfe_bus ||\n"
                "\t\tbus_rd_hw_info->num_client > CAM_SFE_BUS_RD_MAX_CLIENTS ||\n"
                "\t\tbus_rd_hw_info->num_bus_rd_resc > CAM_SFE_BUS_RD_MAX) {\n",
            ),
            (
                "deinit_sfe_bus_rd:\n"
                "\tif (i < 0)\n"
                "\t\ti = CAM_SFE_BUS_RD_MAX;\n"
                "\tfor (--i; i >= 0; i--)\n"
                "\t\tcam_sfe_bus_deinit_sfe_bus_rd_resource(\n"
                "\t\t\t&bus_priv->sfe_bus_rd[i]);\n"
                "deinit_rm:\n"
                "\tif (i < 0)\n"
                "\t\ti = bus_priv->num_client;\n"
                "\tfor (--i; i >= 0; i--)\n"
                "\t\tcam_sfe_bus_deinit_rm_resource(&bus_priv->bus_client[i]);\n"
                "\n"
                "free_bus_priv:\n",
                "deinit_sfe_bus_rd:\n"
                "\tfor (i = CAM_SFE_BUS_RD_MAX - 1; i >= 0; i--)\n"
                "\t\tcam_sfe_bus_deinit_sfe_bus_rd_resource(\n"
                "\t\t\t&bus_priv->sfe_bus_rd[i]);\n"
                "\ti = bus_priv->num_client;\n"
                "deinit_rm:\n"
                "\tfor (--i; i >= 0; i--)\n"
                "\t\tcam_sfe_bus_deinit_rm_resource(&bus_priv->bus_client[i]);\n"
                "\tcam_irq_controller_deinit(\n"
                "\t\t&bus_priv->common_data.bus_irq_controller);\n"
                "\n"
                "free_bus_priv:\n",
            ),
        ],
    )

    # =========================================================================
    # 19. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/sfe_bus/cam_sfe_bus_wr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/sfe_bus/cam_sfe_bus_wr.c",
        "/* COS17_R10_W3A_CAM_SFE_BUS_WR_FIX */",
        "cam_sfe_bus_wr.c num_wm reset, comp_grp deinit OOB, print_dimensions type confusion, leaks, and bounds",
        [
            (
                "\t\tdefault:\n"
                "\t\t\tCAM_ERR(CAM_SFE, \"Unsupported RDI format %d\",\n"
                "\t\t\t\trsrc_data->format);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\t\tdefault: /* COS17_R10_W3A_CAM_SFE_BUS_WR_FIX */\n"
                "\t\t\tCAM_ERR(CAM_SFE, \"Unsupported RDI format %d\",\n"
                "\t\t\t\trsrc_data->format);\n"
                "\t\t\twm_res->res_state = CAM_ISP_RESOURCE_STATE_AVAILABLE;\n"
                "\t\t\twm_res->tasklet_info = NULL;\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
            ),
            (
                "\t\tdefault:\n"
                "\t\t\tCAM_ERR(CAM_SFE, \"Invalid format %d out_type:%d\",\n"
                "\t\t\t\trsrc_data->format, sfe_out_res_id);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t} else {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Invalid out_type:%d requested\",\n"
                "\t\t\tsfe_out_res_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\t\tdefault:\n"
                "\t\t\tCAM_ERR(CAM_SFE, \"Invalid format %d out_type:%d\",\n"
                "\t\t\t\trsrc_data->format, sfe_out_res_id);\n"
                "\t\t\twm_res->res_state = CAM_ISP_RESOURCE_STATE_AVAILABLE;\n"
                "\t\t\twm_res->tasklet_info = NULL;\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t} else {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Invalid out_type:%d requested\",\n"
                "\t\t\tsfe_out_res_id);\n"
                "\t\twm_res->res_state = CAM_ISP_RESOURCE_STATE_AVAILABLE;\n"
                "\t\twm_res->tasklet_info = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (!bus_priv || !acquire_args) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Invalid Param\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcomp_grp_id = CAM_SFE_BUS_WR_COMP_GRP_MAX;\n"
                "\tout_acquire_args = &acq_args->sfe_out;\n"
                "\tformat = out_acquire_args->out_port_info->format;\n",
                "\tif (!bus_priv || !acquire_args ||\n"
                "\t\targs_size != sizeof(struct cam_sfe_acquire_args)) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Invalid Param\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcomp_grp_id = CAM_SFE_BUS_WR_COMP_GRP_MAX;\n"
                "\tout_acquire_args = &acq_args->sfe_out;\n"
                "\tif (!out_acquire_args->out_port_info)\n"
                "\t\treturn -EINVAL;\n"
                "\tformat = out_acquire_args->out_port_info->format;\n",
            ),
            (
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"Failed to acquire comp_grp SFE:%d out_type:%d rc:%d\",\n"
                "\t\t\trsrc_data->common_data->core_index,\n"
                "\t\t\tsfe_out_res_id, rc);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\"Failed to acquire comp_grp SFE:%d out_type:%d rc:%d\",\n"
                "\t\t\trsrc_data->common_data->core_index,\n"
                "\t\t\tsfe_out_res_id, rc);\n"
                "\t\tgoto release_wm;\n"
                "\t}\n",
            ),
            (
                "\tcam_sfe_bus_release_comp_grp(bus_priv, rsrc_data->comp_grp);\n"
                "\n"
                "\treturn rc;\n",
                "\tif (rsrc_data->comp_grp) {\n"
                "\t\tcam_sfe_bus_release_comp_grp(bus_priv, rsrc_data->comp_grp);\n"
                "\t\trsrc_data->comp_grp = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\tfor (i = 0; i < rsrc_data->num_wm; i++)\n"
                "\t\tcam_sfe_bus_release_wm(bus_priv, &rsrc_data->wm_res[i]);\n"
                "\trsrc_data->num_wm = 0;\n",
                "\tfor (i = 0; i < rsrc_data->num_wm; i++)\n"
                "\t\tcam_sfe_bus_release_wm(bus_priv, &rsrc_data->wm_res[i]);\n",
            ),
            (
                "\tsfe_out = th_payload->handler_priv;\n"
                "\tif (!sfe_out) {\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_SFE, \"No resource\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\trsrc_data = sfe_out->res_priv;\n"
                "\tresource_data = rsrc_data->comp_grp->res_priv;\n",
                "\tif (!th_payload || th_payload->num_registers > CAM_SFE_BUS_IRQ_REGISTERS_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsfe_out = th_payload->handler_priv;\n"
                "\tif (!sfe_out) {\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_SFE, \"No resource\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\trsrc_data = sfe_out->res_priv;\n"
                "\tif (!rsrc_data || !rsrc_data->comp_grp)\n"
                "\t\treturn -EINVAL;\n"
                "\tresource_data = rsrc_data->comp_grp->res_priv;\n",
            ),
            (
                "\tstruct cam_isp_resource_node          *sfe_out = handler_priv;\n"
                "\tstruct cam_sfe_bus_wr_out_data        *rsrc_data = sfe_out->res_priv;\n"
                "\tstruct cam_sfe_bus_wr_irq_evt_payload *evt_payload = evt_payload_priv;\n"
                "\tstruct cam_isp_hw_event_info           evt_info;\n"
                "\tvoid                                  *ctx = NULL;\n"
                "\tuint32_t                               evt_id = 0, comp_mask = 0;\n"
                "\tuint32_t                       out_list[CAM_SFE_BUS_SFE_OUT_MAX];\n"
                "\n"
                "\trc = cam_sfe_bus_handle_comp_done_bottom_half(\n"
                "\t\trsrc_data->comp_grp, evt_payload_priv, &comp_mask);\n",
                "\tstruct cam_isp_resource_node          *sfe_out = handler_priv;\n"
                "\tstruct cam_sfe_bus_wr_out_data        *rsrc_data;\n"
                "\tstruct cam_sfe_bus_wr_irq_evt_payload *evt_payload = evt_payload_priv;\n"
                "\tstruct cam_isp_hw_event_info           evt_info;\n"
                "\tvoid                                  *ctx = NULL;\n"
                "\tuint32_t                               evt_id = 0, comp_mask = 0;\n"
                "\tuint32_t                       out_list[CAM_SFE_BUS_SFE_OUT_MAX];\n"
                "\n"
                "\tif (!handler_priv || !evt_payload_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\trsrc_data = sfe_out->res_priv;\n"
                "\tif (!rsrc_data || !rsrc_data->comp_grp) {\n"
                "\t\tif (rsrc_data && rsrc_data->common_data)\n"
                "\t\t\tcam_sfe_bus_wr_put_evt_payload(\n"
                "\t\t\t\trsrc_data->common_data, &evt_payload);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc = cam_sfe_bus_handle_comp_done_bottom_half(\n"
                "\t\trsrc_data->comp_grp, evt_payload_priv, &comp_mask);\n",
            ),
            (
                "\trsrc_data->wm_res = kzalloc((sizeof(struct cam_isp_resource_node) *\n"
                "\t\trsrc_data->num_wm), GFP_KERNEL);\n"
                "\tif (!rsrc_data->wm_res) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Failed to alloc for wm_res\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\trc = cam_sfe_bus_init_wm_resource(\n"
                "\t\t\thw_info->sfe_out_hw_info[index].wm_idx,\n"
                "\t\t\tbus_priv, hw_info,\n"
                "\t\t\t&rsrc_data->wm_res[i]);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"SFE:%d init WM:%d failed rc:%d\",\n"
                "\t\t\tbus_priv->common_data.core_index, i, rc);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tif (!rsrc_data->num_wm) {\n"
                "\t\tkfree(rsrc_data);\n"
                "\t\tsfe_out->res_priv = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trsrc_data->wm_res = kcalloc(rsrc_data->num_wm,\n"
                "\t\tsizeof(struct cam_isp_resource_node), GFP_KERNEL);\n"
                "\tif (!rsrc_data->wm_res) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Failed to alloc for wm_res\");\n"
                "\t\tkfree(rsrc_data);\n"
                "\t\tsfe_out->res_priv = NULL;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\trc = cam_sfe_bus_init_wm_resource(\n"
                "\t\t\thw_info->sfe_out_hw_info[index].wm_idx,\n"
                "\t\t\tbus_priv, hw_info,\n"
                "\t\t\t&rsrc_data->wm_res[i]);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"SFE:%d init WM:%d failed rc:%d\",\n"
                "\t\t\tbus_priv->common_data.core_index, i, rc);\n"
                "\t\tkfree(rsrc_data->wm_res);\n"
                "\t\tkfree(rsrc_data);\n"
                "\t\tsfe_out->res_priv = NULL;\n"
                "\t\tsfe_out->res_state = CAM_ISP_RESOURCE_STATE_UNAVAILABLE;\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\t\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\t\"SFE:%d deinit WM:%d failed rc:%d\",\n"
                "\t\t\t\trsrc_data->common_data->core_index, i, rc);\n"
                "\t}\n"
                "\n"
                "\tkfree(rsrc_data);\n",
                "\t\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\t\"SFE:%d deinit WM:%d failed rc:%d\",\n"
                "\t\t\t\trsrc_data->common_data->core_index, i, rc);\n"
                "\t}\n"
                "\n"
                "\tkfree(rsrc_data->wm_res);\n"
                "\tkfree(rsrc_data);\n",
            ),
            (
                "\trsrc_node = &bus_priv->sfe_out[sfe_out_res_id];\n"
                "\trsrc_data = rsrc_node->res_priv;\n"
                "\tfor (i = 0; i < rsrc_data->num_wm; i++) {\n"
                "\t\twm_data = (struct cam_sfe_bus_wr_wm_resource_data  *)\n"
                "\t\t\t&rsrc_data->wm_res[i].res_priv;\n"
                "\t\twm_idx = wm_data->index;\n",
                "\tif (!bus_priv || !bus_priv->sfe_out ||\n"
                "\t\tsfe_out_res_id >= CAM_SFE_BUS_SFE_OUT_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trsrc_node = &bus_priv->sfe_out[sfe_out_res_id];\n"
                "\trsrc_data = rsrc_node->res_priv;\n"
                "\tif (!rsrc_data || !rsrc_data->wm_res)\n"
                "\t\treturn -EINVAL;\n"
                "\tfor (i = 0; i < rsrc_data->num_wm; i++) {\n"
                "\t\twm_data = (struct cam_sfe_bus_wr_wm_resource_data  *)\n"
                "\t\t\trsrc_data->wm_res[i].res_priv;\n"
                "\t\tif (!wm_data || !wm_data->common_data)\n"
                "\t\t\tcontinue;\n"
                "\t\twm_idx = wm_data->index;\n",
            ),
            (
                "\tbus_priv = th_payload->handler_priv;\n"
                "\trc = cam_irq_controller_handle_irq(evt_id,\n"
                "\t\tbus_priv->common_data.bus_irq_controller);\n",
                "\tif (!th_payload || !th_payload->handler_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbus_priv = th_payload->handler_priv;\n"
                "\trc = cam_irq_controller_handle_irq(evt_id,\n"
                "\t\tbus_priv->common_data.bus_irq_controller);\n",
            ),
            (
                "\tstruct cam_sfe_bus_wr_priv *bus_priv =\n"
                "\t\tth_payload->handler_priv;\n"
                "\tstruct cam_sfe_bus_wr_irq_evt_payload *evt_payload;\n"
                "\n"
                "\tCAM_ERR_RATE_LIMIT(CAM_ISP, \"SFE:%d BUS Err IRQ\",\n",
                "\tstruct cam_sfe_bus_wr_priv *bus_priv;\n"
                "\tstruct cam_sfe_bus_wr_irq_evt_payload *evt_payload;\n"
                "\n"
                "\tif (!th_payload || !th_payload->handler_priv ||\n"
                "\t\tth_payload->num_registers > CAM_SFE_BUS_IRQ_REGISTERS_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbus_priv = th_payload->handler_priv;\n"
                "\n"
                "\tCAM_ERR_RATE_LIMIT(CAM_ISP, \"SFE:%d BUS Err IRQ\",\n",
            ),
            (
                "\t\t/* WM Image address */\n"
                "\t\tfor (k = 0; k < loop_size; k++) {\n",
                "\t\t/* WM Image address */\n"
                "\t\tfor (k = 0; k < loop_size; k++) {\n"
                "\t\t\tif (j + 6 >= MAX_REG_VAL_PAIR_SIZE)\n"
                "\t\t\t\treturn -ENOMEM;\n",
            ),
            (
                "\tbus_priv = (struct cam_sfe_bus_wr_priv  *) priv;\n"
                "\tstripe_args = (struct cam_isp_hw_dual_isp_update_args *)cmd_args;\n"
                "\n"
                "\tsfe_out_data = (struct cam_sfe_bus_wr_out_data *)\n"
                "\t\tstripe_args->res->res_priv;\n",
                "\tif (!priv || !cmd_args)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbus_priv = (struct cam_sfe_bus_wr_priv  *) priv;\n"
                "\tstripe_args = (struct cam_isp_hw_dual_isp_update_args *)cmd_args;\n"
                "\tif (!stripe_args->res || !stripe_args->dual_cfg)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsfe_out_data = (struct cam_sfe_bus_wr_out_data *)\n"
                "\t\tstripe_args->res->res_priv;\n",
            ),
            (
                "\tfor (i = 0; i < sfe_out_data->num_wm; i++) {\n"
                "\t\twm_data = sfe_out_data->wm_res[i].res_priv;\n"
                "\t\tstripe_config = (struct cam_isp_dual_stripe_config  *)\n",
                "\tfor (i = 0; i < sfe_out_data->num_wm && i < CAM_PACKET_MAX_PLANES; i++) {\n"
                "\t\twm_data = sfe_out_data->wm_res[i].res_priv;\n"
                "\t\tstripe_config = (struct cam_isp_dual_stripe_config  *)\n",
            ),
            (
                "\twm_config_update = cmd_args;\n"
                "\tsfe_out_data = wm_config_update->res->res_priv;\n",
                "\twm_config_update = cmd_args;\n"
                "\tif (!wm_config_update->res)\n"
                "\t\treturn -EINVAL;\n"
                "\tsfe_out_data = wm_config_update->res->res_priv;\n",
            ),
            (
                "\t\tif (bus_priv->error_irq_handle < 1) {\n"
                "\t\t\tCAM_ERR(CAM_SFE, \"Failed to subscribe BUS Error IRQ\");\n"
                "\t\t\tbus_priv->error_irq_handle = 0;\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
                "\t\tif (bus_priv->error_irq_handle < 1) {\n"
                "\t\t\tCAM_ERR(CAM_SFE, \"Failed to subscribe BUS Error IRQ\");\n"
                "\t\t\tbus_priv->error_irq_handle = 0;\n"
                "\t\t\tif (bus_priv->bus_irq_handle > 0) {\n"
                "\t\t\t\tcam_irq_controller_unsubscribe_irq(\n"
                "\t\t\t\t\tbus_priv->common_data.sfe_irq_controller,\n"
                "\t\t\t\t\tbus_priv->bus_irq_handle);\n"
                "\t\t\t\tbus_priv->bus_irq_handle = 0;\n"
                "\t\t\t}\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
            ),
            (
                "\t/* To Do Unsubscribe IRQs */\n"
                "\n"
                "\treturn rc;\n",
                "\tif (bus_priv->bus_irq_handle > 0) {\n"
                "\t\tcam_irq_controller_unsubscribe_irq(\n"
                "\t\t\tbus_priv->common_data.sfe_irq_controller,\n"
                "\t\t\tbus_priv->bus_irq_handle);\n"
                "\t\tbus_priv->bus_irq_handle = 0;\n"
                "\t}\n"
                "\tif (bus_priv->error_irq_handle > 0) {\n"
                "\t\tcam_irq_controller_unsubscribe_irq(\n"
                "\t\t\tbus_priv->common_data.bus_irq_controller,\n"
                "\t\t\tbus_priv->error_irq_handle);\n"
                "\t\tbus_priv->error_irq_handle = 0;\n"
                "\t}\n"
                "\tbus_priv->common_data.hw_init = false;\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\t\tevent_info =\n"
                "\t\t\t(struct cam_isp_hw_event_info *)cmd_args;\n"
                "\t\tbus_priv = (struct cam_sfe_bus_wr_priv  *) priv;\n"
                "\t\tsfe_out_res_id =\n"
                "\t\t\tcam_sfe_bus_wr_get_out_res_id(event_info->res_id);\n"
                "\t\trc = cam_sfe_bus_wr_print_dimensions(\n"
                "\t\t\tsfe_out_res_id, bus_priv);\n",
                "\t\tif (!cmd_args || arg_size != sizeof(struct cam_isp_hw_event_info))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tevent_info =\n"
                "\t\t\t(struct cam_isp_hw_event_info *)cmd_args;\n"
                "\t\tbus_priv = (struct cam_sfe_bus_wr_priv  *) priv;\n"
                "\t\tsfe_out_res_id =\n"
                "\t\t\tcam_sfe_bus_wr_get_out_res_id(event_info->res_id);\n"
                "\t\tif (sfe_out_res_id >= CAM_SFE_BUS_SFE_OUT_MAX)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\trc = cam_sfe_bus_wr_print_dimensions(\n"
                "\t\t\tsfe_out_res_id, bus_priv);\n",
            ),
            (
                "\tbus_priv->comp_grp = kzalloc((sizeof(struct cam_isp_resource_node) *\n"
                "\t\tbus_priv->num_comp_grp), GFP_KERNEL);\n"
                "\tif (!bus_priv->comp_grp) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Failed to alloc for bus comp groups\");\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_bus_priv;\n"
                "\t}\n"
                "\n"
                "\tbus_priv->sfe_out = kzalloc((sizeof(struct cam_isp_resource_node) *\n"
                "\t\tCAM_SFE_BUS_SFE_OUT_MAX), GFP_KERNEL);\n"
                "\tif (!bus_priv->sfe_out) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Failed to alloc for bus out res\");\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_comp_grp;\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&bus_priv->common_data.bus_mutex);\n"
                "\trc = cam_irq_controller_init(drv_name,\n"
                "\t\tbus_priv->common_data.mem_base,\n"
                "\t\t&hw_info->common_reg.irq_reg_info,\n"
                "\t\t&bus_priv->common_data.bus_irq_controller,\n"
                "\t\tfalse);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Init bus_irq_controller failed\");\n"
                "\t\tgoto free_bus_priv;\n"
                "\t}\n",
                "\tif (bus_priv->num_comp_grp > CAM_SFE_BUS_WR_COMP_GRP_MAX ||\n"
                "\t\tbus_priv->num_out > CAM_SFE_BUS_SFE_OUT_MAX) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_bus_priv;\n"
                "\t}\n"
                "\n"
                "\tbus_priv->comp_grp = kcalloc(bus_priv->num_comp_grp,\n"
                "\t\tsizeof(struct cam_isp_resource_node), GFP_KERNEL);\n"
                "\tif (!bus_priv->comp_grp) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Failed to alloc for bus comp groups\");\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_bus_priv;\n"
                "\t}\n"
                "\n"
                "\tbus_priv->sfe_out = kcalloc(CAM_SFE_BUS_SFE_OUT_MAX,\n"
                "\t\tsizeof(struct cam_isp_resource_node), GFP_KERNEL);\n"
                "\tif (!bus_priv->sfe_out) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Failed to alloc for bus out res\");\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_comp_grp;\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&bus_priv->common_data.bus_mutex);\n"
                "\trc = cam_irq_controller_init(drv_name,\n"
                "\t\tbus_priv->common_data.mem_base,\n"
                "\t\t&hw_info->common_reg.irq_reg_info,\n"
                "\t\t&bus_priv->common_data.bus_irq_controller,\n"
                "\t\tfalse);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_SFE, \"Init bus_irq_controller failed\");\n"
                "\t\tmutex_destroy(&bus_priv->common_data.bus_mutex);\n"
                "\t\tkfree(bus_priv->sfe_out);\n"
                "\t\tgoto free_comp_grp;\n"
                "\t}\n",
            ),
            (
                "deinit_sfe_out:\n"
                "\tif (i < 0)\n"
                "\t\ti = CAM_SFE_BUS_SFE_OUT_MAX;\n"
                "\tfor (--i; i >= 0; i--)\n"
                "\t\tcam_sfe_bus_deinit_sfe_out_resource(&bus_priv->sfe_out[i]);\n"
                "\n"
                "deinit_comp_grp:\n"
                "\tif (i < 0)\n"
                "\t\ti = bus_priv->num_comp_grp;\n"
                "\tfor (--i; i >= 0; i--)\n"
                "\t\tcam_sfe_bus_deinit_comp_grp(&bus_priv->comp_grp[i]);\n"
                "\tkfree(bus_priv->sfe_out);\n",
                "deinit_sfe_out:\n"
                "\tfor (i = CAM_SFE_BUS_SFE_OUT_MAX - 1; i >= 0; i--)\n"
                "\t\tcam_sfe_bus_deinit_sfe_out_resource(&bus_priv->sfe_out[i]);\n"
                "\ti = bus_priv->num_comp_grp;\n"
                "\n"
                "deinit_comp_grp:\n"
                "\tfor (--i; i >= 0; i--)\n"
                "\t\tcam_sfe_bus_deinit_comp_grp(&bus_priv->comp_grp[i]);\n"
                "\tcam_irq_controller_deinit(\n"
                "\t\t&bus_priv->common_data.bus_irq_controller);\n"
                "\tmutex_destroy(&bus_priv->common_data.bus_mutex);\n"
                "\tkfree(bus_priv->sfe_out);\n",
            ),
            (
                "\tfor (i = 0; i < CAM_SFE_BUS_WR_COMP_GRP_MAX; i++) {\n"
                "\t\trc = cam_sfe_bus_deinit_comp_grp(&bus_priv->comp_grp[i]);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\t\"SFE:%d deinit comp_grp:%d failed rc:%d\",\n"
                "\t\t\t\tbus_priv->common_data.core_index, i, rc);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < CAM_SFE_BUS_SFE_OUT_MAX; i++) {\n"
                "\t\trc = cam_sfe_bus_deinit_sfe_out_resource(\n"
                "\t\t\t&bus_priv->sfe_out[i]);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\t\"SFE:%d deinit out_type:0x%X failed rc:%d\",\n"
                "\t\t\t\tbus_priv->common_data.core_index, i, rc);\n"
                "\t}\n"
                "\n"
                "\tINIT_LIST_HEAD(&bus_priv->free_comp_grp);\n"
                "\tINIT_LIST_HEAD(&bus_priv->used_comp_grp);\n"
                "\n"
                "\tmutex_destroy(&bus_priv->common_data.bus_mutex);\n"
                "\tkfree(sfe_bus_local->bus_priv);\n",
                "\tfor (i = 0; i < bus_priv->num_comp_grp; i++) {\n"
                "\t\trc = cam_sfe_bus_deinit_comp_grp(&bus_priv->comp_grp[i]);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\t\"SFE:%d deinit comp_grp:%d failed rc:%d\",\n"
                "\t\t\t\tbus_priv->common_data.core_index, i, rc);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < CAM_SFE_BUS_SFE_OUT_MAX; i++) {\n"
                "\t\trc = cam_sfe_bus_deinit_sfe_out_resource(\n"
                "\t\t\t&bus_priv->sfe_out[i]);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\tCAM_ERR(CAM_SFE,\n"
                "\t\t\t\t\"SFE:%d deinit out_type:0x%X failed rc:%d\",\n"
                "\t\t\t\tbus_priv->common_data.core_index, i, rc);\n"
                "\t}\n"
                "\n"
                "\tINIT_LIST_HEAD(&bus_priv->free_comp_grp);\n"
                "\tINIT_LIST_HEAD(&bus_priv->used_comp_grp);\n"
                "\n"
                "\tcam_irq_controller_deinit(\n"
                "\t\t&bus_priv->common_data.bus_irq_controller);\n"
                "\tkfree(bus_priv->comp_grp);\n"
                "\tkfree(bus_priv->sfe_out);\n"
                "\tmutex_destroy(&bus_priv->common_data.bus_mutex);\n"
                "\tkfree(sfe_bus_local->bus_priv);\n",
            ),
        ],
    )

    # =========================================================================
    # 20. techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/ife_csid_hw/cam_ife_csid_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/ife_csid_hw/cam_ife_csid_core.c",
        "/* COS17_R10_W3A_CAM_IFE_CSID_CORE_FIX */",
        "cam_ife_csid_core.c dump_hw 2x overflow, vc/dt OOB, TPG fmt leak, init_hw rc, irq NULL order, tasklet deinit",
        [
            (
                "\tCAM_DBG(CAM_ISP,\n"
                "\t\t\"CSID:%d res_sel:0x%x Lane type:%d lane_num:%d dt:%d vc:%d cust_node:%u\",\n",
                "\tif (!cid_reserv->in_port) /* COS17_R10_W3A_CAM_IFE_CSID_CORE_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tCAM_DBG(CAM_ISP,\n"
                "\t\t\"CSID:%d res_sel:0x%x Lane type:%d lane_num:%d dt:%d vc:%d cust_node:%u\",\n",
            ),
            (
                "\tif (soc_priv->is_ife_csid_lite && !cid_reserv->can_use_lite) {\n",
                "\tif (!soc_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (soc_priv->is_ife_csid_lite && !cid_reserv->can_use_lite) {\n",
            ),
            (
                "\tvalid_vc_dt = cid_reserv->in_port->num_valid_vc_dt;\n"
                "\n"
                "\t/* CSID  CSI2 v2.0 supports 31 vc  */\n"
                "\tfor (i = 0; i < valid_vc_dt; i++) {\n",
                "\tvalid_vc_dt = cid_reserv->in_port->num_valid_vc_dt;\n"
                "\tif (valid_vc_dt > CAM_ISP_VC_DT_CFG) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\t/* CSID  CSI2 v2.0 supports 31 vc  */\n"
                "\tfor (i = 0; i < valid_vc_dt; i++) {\n",
            ),
            (
                "\tif (cid_reserv->in_port->res_type == CAM_ISP_IFE_IN_RES_TPG && (\n"
                "\t\t(cid_reserv->in_port->format < CAM_FORMAT_MIPI_RAW_8 &&\n"
                "\t\tcid_reserv->in_port->format > CAM_FORMAT_MIPI_RAW_16))) {\n",
                "\tif (cid_reserv->in_port->res_type == CAM_ISP_IFE_IN_RES_TPG &&\n"
                "\t\t(cid_reserv->in_port->format != CAM_FORMAT_YUV422) &&\n"
                "\t\t(cid_reserv->in_port->format < CAM_FORMAT_MIPI_RAW_8 ||\n"
                "\t\tcid_reserv->in_port->format > CAM_FORMAT_MIPI_RAW_16)) {\n",
            ),
            (
                "\tif (reserve->sync_mode >= CAM_ISP_HW_SYNC_MAX) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"CSID: %d Sync Mode: %d\",\n"
                "\t\t\treserve->sync_mode);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < reserve->in_port->num_valid_vc_dt; i++) {\n",
                "\tif (!reserve->in_port || !reserve->out_port ||\n"
                "\t\treserve->in_port->num_valid_vc_dt > CAM_ISP_VC_DT_CFG)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (reserve->sync_mode >= CAM_ISP_HW_SYNC_MAX) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"CSID: %d Sync Mode: %d\",\n"
                "\t\t\tcsid_hw->hw_intf->hw_idx, reserve->sync_mode);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < reserve->in_port->num_valid_vc_dt; i++) {\n",
            ),
            (
                "\t\tif (reserve->in_port->num_valid_vc_dt) {\n"
                "\t\t\tpath_data->dt1 = reserve->in_port->dt[1];\n"
                "\t\t\tpath_data->vc1 = reserve->in_port->vc[1];\n"
                "\t\t\tpath_data->is_valid_vc1_dt1 = 1;\n"
                "\t\t}\n",
                "\t\tif (reserve->in_port->num_valid_vc_dt > 1) {\n"
                "\t\t\tpath_data->dt1 = reserve->in_port->dt[1];\n"
                "\t\t\tpath_data->vc1 = reserve->in_port->vc[1];\n"
                "\t\t\tpath_data->is_valid_vc1_dt1 = 1;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif ((reserve->res_id == CAM_IFE_PIX_PATH_RES_IPP) &&\n"
                "\t\t\t!(cam_ife_csid_is_resolution_supported(csid_hw,\n"
                "\t\t\twidth))) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tpath_data->start_pixel = reserve->in_port->left_start;\n",
                "\t\tif ((reserve->res_id == CAM_IFE_PIX_PATH_RES_IPP) &&\n"
                "\t\t\t!(cam_ife_csid_is_resolution_supported(csid_hw,\n"
                "\t\t\twidth))) {\n"
                "\t\t\tres->res_state = CAM_ISP_RESOURCE_STATE_AVAILABLE;\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tpath_data->start_pixel = reserve->in_port->left_start;\n",
            ),
            (
                "\t\tif ((reserve->res_id == CAM_IFE_PIX_PATH_RES_IPP) &&\n"
                "\t\t\t!(cam_ife_csid_is_resolution_supported(csid_hw,\n"
                "\t\t\twidth))) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tpath_data->master_idx = reserve->master_idx;\n",
                "\t\tif ((reserve->res_id == CAM_IFE_PIX_PATH_RES_IPP) &&\n"
                "\t\t\t!(cam_ife_csid_is_resolution_supported(csid_hw,\n"
                "\t\t\twidth))) {\n"
                "\t\t\tres->res_state = CAM_ISP_RESOURCE_STATE_AVAILABLE;\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tpath_data->master_idx = reserve->master_idx;\n",
            ),
            (
                "\t\tif ((reserve->res_id == CAM_IFE_PIX_PATH_RES_IPP) &&\n"
                "\t\t\t!(cam_ife_csid_is_resolution_supported(csid_hw,\n"
                "\t\t\twidth))) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tpath_data->width  = reserve->in_port->left_width;\n",
                "\t\tif ((reserve->res_id == CAM_IFE_PIX_PATH_RES_IPP) &&\n"
                "\t\t\t!(cam_ife_csid_is_resolution_supported(csid_hw,\n"
                "\t\t\twidth))) {\n"
                "\t\t\tres->res_state = CAM_ISP_RESOURCE_STATE_AVAILABLE;\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tpath_data->width  = reserve->in_port->left_width;\n",
            ),
            (
                "\tid = res->res_id;\n"
                "\tif (!csid_reg->rdi_reg[id]) {\n",
                "\tid = res->res_id;\n"
                "\tif (id >= CAM_IFE_CSID_RDI_MAX || !csid_reg->rdi_reg[id]) {\n",
            ),
            (
                "\t\tif (res_id == CAM_IFE_PIX_PATH_RES_IPP) {\n"
                "\t\t\tcsid_status_addr =\n"
                "\t\t\tcsid_reg->ipp_reg->csid_pxl_status_addr;\n"
                "\t\t} else if (res_id == CAM_IFE_PIX_PATH_RES_PPP) {\n"
                "\t\t\tcsid_status_addr =\n"
                "\t\t\t\tcsid_reg->ppp_reg->csid_pxl_status_addr;\n"
                "\t\t} else if (res_id == CAM_IFE_PIX_PATH_RES_RDI_0 ||\n"
                "\t\t\tres_id == CAM_IFE_PIX_PATH_RES_RDI_1 ||\n"
                "\t\t\tres_id == CAM_IFE_PIX_PATH_RES_RDI_2 ||\n"
                "\t\t\tres_id == CAM_IFE_PIX_PATH_RES_RDI_3) {\n"
                "\t\t\tcsid_status_addr =\n"
                "\t\t\t\tcsid_reg->rdi_reg[res_id]->csid_rdi_status_addr;\n"
                "\t\t} else if (res_id == CAM_IFE_PIX_PATH_RES_UDI_0 ||\n"
                "\t\t\tres_id == CAM_IFE_PIX_PATH_RES_UDI_1 ||\n"
                "\t\t\tres_id == CAM_IFE_PIX_PATH_RES_UDI_2) {\n"
                "\t\t\tid = res_id - CAM_IFE_PIX_PATH_RES_UDI_0;\n"
                "\t\t\tcsid_status_addr =\n"
                "\t\t\t\tcsid_reg->udi_reg[id]->csid_udi_status_addr;\n",
                "\t\tif (res_id == CAM_IFE_PIX_PATH_RES_IPP && csid_reg->ipp_reg) {\n"
                "\t\t\tcsid_status_addr =\n"
                "\t\t\tcsid_reg->ipp_reg->csid_pxl_status_addr;\n"
                "\t\t} else if (res_id == CAM_IFE_PIX_PATH_RES_PPP && csid_reg->ppp_reg) {\n"
                "\t\t\tcsid_status_addr =\n"
                "\t\t\t\tcsid_reg->ppp_reg->csid_pxl_status_addr;\n"
                "\t\t} else if ((res_id == CAM_IFE_PIX_PATH_RES_RDI_0 ||\n"
                "\t\t\tres_id == CAM_IFE_PIX_PATH_RES_RDI_1 ||\n"
                "\t\t\tres_id == CAM_IFE_PIX_PATH_RES_RDI_2 ||\n"
                "\t\t\tres_id == CAM_IFE_PIX_PATH_RES_RDI_3) &&\n"
                "\t\t\tcsid_reg->rdi_reg[res_id]) {\n"
                "\t\t\tcsid_status_addr =\n"
                "\t\t\t\tcsid_reg->rdi_reg[res_id]->csid_rdi_status_addr;\n"
                "\t\t} else if ((res_id == CAM_IFE_PIX_PATH_RES_UDI_0 ||\n"
                "\t\t\tres_id == CAM_IFE_PIX_PATH_RES_UDI_1 ||\n"
                "\t\t\tres_id == CAM_IFE_PIX_PATH_RES_UDI_2) &&\n"
                "\t\t\tcsid_reg->udi_reg[res_id - CAM_IFE_PIX_PATH_RES_UDI_0]) {\n"
                "\t\t\tid = res_id - CAM_IFE_PIX_PATH_RES_UDI_0;\n"
                "\t\t\tcsid_status_addr =\n"
                "\t\t\t\tcsid_reg->udi_reg[id]->csid_udi_status_addr;\n",
            ),
            (
                "\tif (res->res_id == CAM_IFE_PIX_PATH_RES_IPP) {\n"
                "\t\thbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tcsid_reg->ipp_reg->csid_pxl_format_measure1_addr);\n"
                "\t\tvbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tcsid_reg->ipp_reg->csid_pxl_format_measure2_addr);\n"
                "\t} else if (res->res_id == CAM_IFE_PIX_PATH_RES_PPP) {\n"
                "\t\thbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tcsid_reg->ppp_reg->csid_pxl_format_measure1_addr);\n"
                "\t\tvbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tcsid_reg->ppp_reg->csid_pxl_format_measure2_addr);\n"
                "\t} else if (res->res_id == CAM_IFE_PIX_PATH_RES_RDI_0 ||\n"
                "\t\tres->res_id == CAM_IFE_PIX_PATH_RES_RDI_1 ||\n"
                "\t\tres->res_id == CAM_IFE_PIX_PATH_RES_RDI_2 ||\n"
                "\t\tres->res_id == CAM_IFE_PIX_PATH_RES_RDI_3) {\n"
                "\t\trdi_reg = csid_reg->rdi_reg[res->res_id];\n"
                "\t\thbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\trdi_reg->csid_rdi_format_measure1_addr);\n"
                "\t\tvbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\trdi_reg->csid_rdi_format_measure2_addr);\n"
                "\t} else if (res->res_id == CAM_IFE_PIX_PATH_RES_UDI_0 ||\n"
                "\t\tres->res_id == CAM_IFE_PIX_PATH_RES_UDI_1 ||\n"
                "\t\tres->res_id == CAM_IFE_PIX_PATH_RES_UDI_2) {\n"
                "\t\tid = res->res_id - CAM_IFE_PIX_PATH_RES_UDI_0;\n"
                "\t\tudi_reg = csid_reg->udi_reg[id];\n"
                "\t\thbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tudi_reg->csid_udi_format_measure1_addr);\n"
                "\t\tvbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tudi_reg->csid_udi_format_measure2_addr);\n",
                "\tif (res->res_id == CAM_IFE_PIX_PATH_RES_IPP && csid_reg->ipp_reg) {\n"
                "\t\thbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tcsid_reg->ipp_reg->csid_pxl_format_measure1_addr);\n"
                "\t\tvbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tcsid_reg->ipp_reg->csid_pxl_format_measure2_addr);\n"
                "\t} else if (res->res_id == CAM_IFE_PIX_PATH_RES_PPP && csid_reg->ppp_reg) {\n"
                "\t\thbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tcsid_reg->ppp_reg->csid_pxl_format_measure1_addr);\n"
                "\t\tvbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tcsid_reg->ppp_reg->csid_pxl_format_measure2_addr);\n"
                "\t} else if ((res->res_id == CAM_IFE_PIX_PATH_RES_RDI_0 ||\n"
                "\t\tres->res_id == CAM_IFE_PIX_PATH_RES_RDI_1 ||\n"
                "\t\tres->res_id == CAM_IFE_PIX_PATH_RES_RDI_2 ||\n"
                "\t\tres->res_id == CAM_IFE_PIX_PATH_RES_RDI_3) &&\n"
                "\t\tcsid_reg->rdi_reg[res->res_id]) {\n"
                "\t\trdi_reg = csid_reg->rdi_reg[res->res_id];\n"
                "\t\thbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\trdi_reg->csid_rdi_format_measure1_addr);\n"
                "\t\tvbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\trdi_reg->csid_rdi_format_measure2_addr);\n"
                "\t} else if ((res->res_id == CAM_IFE_PIX_PATH_RES_UDI_0 ||\n"
                "\t\tres->res_id == CAM_IFE_PIX_PATH_RES_UDI_1 ||\n"
                "\t\tres->res_id == CAM_IFE_PIX_PATH_RES_UDI_2) &&\n"
                "\t\tcsid_reg->udi_reg[res->res_id - CAM_IFE_PIX_PATH_RES_UDI_0]) {\n"
                "\t\tid = res->res_id - CAM_IFE_PIX_PATH_RES_UDI_0;\n"
                "\t\tudi_reg = csid_reg->udi_reg[id];\n"
                "\t\thbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tudi_reg->csid_udi_format_measure1_addr);\n"
                "\t\tvbi = cam_io_r_mb(soc_info->reg_map[0].mem_base +\n"
                "\t\t\tudi_reg->csid_udi_format_measure2_addr);\n",
            ),
            (
                "\ttime_stamp = (struct cam_csid_get_time_stamp_args  *)cmd_args;\n"
                "\tres = time_stamp->node_res;\n"
                "\tcsid_reg = csid_hw->csid_info->csid_reg;\n"
                "\tsoc_info = &csid_hw->hw_info->soc_info;\n"
                "\n"
                "\tif (res->res_type != CAM_ISP_RESOURCE_PIX_PATH ||\n",
                "\ttime_stamp = (struct cam_csid_get_time_stamp_args  *)cmd_args;\n"
                "\tres = time_stamp->node_res;\n"
                "\tcsid_reg = csid_hw->csid_info->csid_reg;\n"
                "\tsoc_info = &csid_hw->hw_info->soc_info;\n"
                "\n"
                "\tif (!res)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (res->res_type != CAM_ISP_RESOURCE_PIX_PATH ||\n",
            ),
            (
                "\tif (!hw_priv || !get_hw_cap_args) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"CSID: Invalid args\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcsid_hw_info = (struct cam_hw_info  *)hw_priv;\n",
                "\tif (!hw_priv || !get_hw_cap_args ||\n"
                "\t\targ_size != sizeof(struct cam_ife_csid_hw_caps)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"CSID: Invalid args\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcsid_hw_info = (struct cam_hw_info  *)hw_priv;\n",
            ),
            (
                "\t\t} else {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid res_id: %u\", res->res_id);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tCAM_ERR(CAM_ISP, \"CSID:%d Invalid res type state %d\",\n"
                "\t\t\tcsid_hw->hw_intf->hw_idx,\n"
                "\t\t\tres->res_type);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\trc = cam_ife_csid_reset_regs(csid_hw, true);\n"
                "\tif (rc < 0)\n"
                "\t\tCAM_ERR(CAM_ISP, \"CSID: Failed in HW reset\");\n",
                "\t\t} else {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid res_id: %u\", res->res_id);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tcam_ife_csid_disable_hw(csid_hw);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tCAM_ERR(CAM_ISP, \"CSID:%d Invalid res type state %d\",\n"
                "\t\t\tcsid_hw->hw_intf->hw_idx,\n"
                "\t\t\tres->res_type);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (!rc) {\n"
                "\t\trc = cam_ife_csid_reset_regs(csid_hw, true);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"CSID: Failed in HW reset\");\n"
                "\t}\n",
            ),
            (
                "\t/* Change the halt mode */\n"
                "\tres = csid_halt->node_res;\n"
                "\tCAM_DBG(CAM_ISP, \"CSID:%d res_type %d res_id %d\",\n",
                "\t/* Change the halt mode */\n"
                "\tres = csid_halt->node_res;\n"
                "\tif (!res)\n"
                "\t\treturn -EINVAL;\n"
                "\tCAM_DBG(CAM_ISP, \"CSID:%d res_type %d res_id %d\",\n",
            ),
            (
                "\t/* Stop the resource first */\n"
                "\tfor (i = 0; i < csid_stop->num_res; i++) {\n"
                "\t\tres = csid_stop->node_res[i];\n"
                "\t\tCAM_DBG(CAM_ISP, \"CSID:%d res_type %d res_id %d\",\n",
                "\tif (!csid_stop->node_res)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Stop the resource first */\n"
                "\tfor (i = 0; i < csid_stop->num_res; i++) {\n"
                "\t\tres = csid_stop->node_res[i];\n"
                "\t\tif (!res)\n"
                "\t\t\tcontinue;\n"
                "\t\tCAM_DBG(CAM_ISP, \"CSID:%d res_type %d res_id %d\",\n",
            ),
            (
                "\tfor (i = 0; i < csid_stop->num_res; i++) {\n"
                "\t\tres = csid_stop->node_res[i];\n"
                "\t\tres->res_state = CAM_ISP_RESOURCE_STATE_INIT_HW;\n"
                "\t}\n",
                "\tfor (i = 0; i < csid_stop->num_res; i++) {\n"
                "\t\tres = csid_stop->node_res[i];\n"
                "\t\tif (res)\n"
                "\t\t\tres->res_state = CAM_ISP_RESOURCE_STATE_INIT_HW;\n"
                "\t}\n",
            ),
            (
                "\tmin_len = soc_info->reg_map[0].size +\n"
                "\t\tsizeof(struct cam_isp_hw_dump_header) +\n"
                "\t\tsizeof(uint32_t);\n"
                "\tremain_len = dump_args->buf_len - dump_args->offset;\n"
                "\tif (remain_len < min_len) {\n"
                "\t\tCAM_WARN(CAM_ISP, \"Dump buffer exhaust remain %zu, min %u\",\n"
                "\t\t\tremain_len, min_len);\n"
                "\t\treturn -ENOSPC;\n"
                "\t}\n",
                "\tif (!soc_info->mem_block[0] || !soc_info->reg_map[0].mem_base ||\n"
                "\t\tsoc_info->reg_map[0].size > (UINT_MAX -\n"
                "\t\tsizeof(struct cam_isp_hw_dump_header) -\n"
                "\t\tsizeof(uint32_t)) / 2)\n"
                "\t\treturn -EINVAL;\n"
                "\tmin_len = soc_info->reg_map[0].size * 2 +\n"
                "\t\tsizeof(struct cam_isp_hw_dump_header) +\n"
                "\t\tsizeof(uint32_t);\n"
                "\tremain_len = dump_args->buf_len - dump_args->offset;\n"
                "\tif (remain_len < min_len) {\n"
                "\t\tCAM_WARN(CAM_ISP, \"Dump buffer exhaust remain %zu, min %u\",\n"
                "\t\t\tremain_len, min_len);\n"
                "\t\treturn -ENOSPC;\n"
                "\t}\n",
            ),
            (
                "\tif (*evt_payload == NULL) {\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_ISP, \"Invalid payload core %d\",\n",
                "\tif (!evt_payload || *evt_payload == NULL) {\n"
                "\t\tCAM_ERR_RATE_LIMIT(CAM_ISP, \"Invalid payload core %d\",\n",
            ),
            (
                "\tcsid_hw = (struct cam_ife_csid_hw *)data;\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"CSID %d IRQ Handling\", csid_hw->hw_intf->hw_idx);\n"
                "\n"
                "\tif (!data) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"CSID: Invalid arguments\");\n"
                "\t\treturn IRQ_HANDLED;\n"
                "\t}\n",
                "\tif (!data) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"CSID: Invalid arguments\");\n"
                "\t\treturn IRQ_HANDLED;\n"
                "\t}\n"
                "\n"
                "\tcsid_hw = (struct cam_ife_csid_hw *)data;\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"CSID %d IRQ Handling\", csid_hw->hw_intf->hw_idx);\n",
            ),
            (
                "\tnum_paths = ife_csid_hw->csid_info->csid_reg->cmn_reg->num_pix +\n"
                "\t\tife_csid_hw->csid_info->csid_reg->cmn_reg->num_rdis +\n"
                "\t\tife_csid_hw->csid_info->csid_reg->cmn_reg->num_udis;\n",
                "\tif (ife_csid_hw->csid_info->csid_reg->cmn_reg->num_rdis >\n"
                "\t\tCAM_IFE_CSID_RDI_MAX ||\n"
                "\t\tife_csid_hw->csid_info->csid_reg->cmn_reg->num_udis >\n"
                "\t\tCAM_IFE_CSID_UDI_MAX) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tnum_paths = ife_csid_hw->csid_info->csid_reg->cmn_reg->num_pix +\n"
                "\t\tife_csid_hw->csid_info->csid_reg->cmn_reg->num_rdis +\n"
                "\t\tife_csid_hw->csid_info->csid_reg->cmn_reg->num_udis;\n"
                "\tif (num_paths > CAM_IFE_CSID_CID_MAX) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n",
            ),
            (
                "err:\n"
                "\tif (rc) {\n"
                "\t\tkfree(ife_csid_hw->ipp_res.res_priv);\n"
                "\t\tkfree(ife_csid_hw->ppp_res.res_priv);\n"
                "\t\tfor (i = 0; i <\n"
                "\t\t\tife_csid_hw->csid_info->csid_reg->cmn_reg->num_rdis;\n"
                "\t\t\ti++)\n"
                "\t\t\tkfree(ife_csid_hw->rdi_res[i].res_priv);\n"
                "\n"
                "\t\tfor (i = 0; i <\n"
                "\t\t\tife_csid_hw->csid_info->csid_reg->cmn_reg->num_udis;\n"
                "\t\t\ti++)\n"
                "\t\t\tkfree(ife_csid_hw->udi_res[i].res_priv);\n"
                "\n"
                "\t\tfor (i = 0; i < CAM_IFE_CSID_CID_MAX; i++)\n"
                "\t\t\tkfree(ife_csid_hw->cid_res[i].res_priv);\n"
                "\n"
                "\t}\n",
                "err:\n"
                "\tif (rc) {\n"
                "\t\tif (ife_csid_hw->tasklet)\n"
                "\t\t\tcam_tasklet_deinit(&ife_csid_hw->tasklet);\n"
                "\t\tkfree(ife_csid_hw->ipp_res.res_priv);\n"
                "\t\tife_csid_hw->ipp_res.res_priv = NULL;\n"
                "\t\tkfree(ife_csid_hw->ppp_res.res_priv);\n"
                "\t\tife_csid_hw->ppp_res.res_priv = NULL;\n"
                "\t\tfor (i = 0; i < CAM_IFE_CSID_RDI_MAX; i++) {\n"
                "\t\t\tkfree(ife_csid_hw->rdi_res[i].res_priv);\n"
                "\t\t\tife_csid_hw->rdi_res[i].res_priv = NULL;\n"
                "\t\t}\n"
                "\t\tfor (i = 0; i < CAM_IFE_CSID_UDI_MAX; i++) {\n"
                "\t\t\tkfree(ife_csid_hw->udi_res[i].res_priv);\n"
                "\t\t\tife_csid_hw->udi_res[i].res_priv = NULL;\n"
                "\t\t}\n"
                "\t\tfor (i = 0; i < CAM_IFE_CSID_CID_MAX; i++) {\n"
                "\t\t\tkfree(ife_csid_hw->cid_res[i].res_priv);\n"
                "\t\t\tife_csid_hw->cid_res[i].res_priv = NULL;\n"
                "\t\t}\n"
                "\t\tif (ife_csid_hw->hw_info &&\n"
                "\t\t\tife_csid_hw->hw_info->soc_info.soc_private)\n"
                "\t\t\tcam_ife_csid_deinit_soc_resources(\n"
                "\t\t\t\t&ife_csid_hw->hw_info->soc_info);\n"
                "\t}\n",
            ),
            (
                "\t/* release the privdate data memory from resources */\n"
                "\tkfree(ife_csid_hw->ipp_res.res_priv);\n"
                "\tkfree(ife_csid_hw->ppp_res.res_priv);\n"
                "\tfor (i = 0; i <\n"
                "\t\tife_csid_hw->csid_info->csid_reg->cmn_reg->num_rdis;\n"
                "\t\ti++) {\n"
                "\t\tkfree(ife_csid_hw->rdi_res[i].res_priv);\n"
                "\t}\n"
                "\tfor (i = 0; i <\n"
                "\t\tife_csid_hw->csid_info->csid_reg->cmn_reg->num_udis;\n"
                "\t\ti++) {\n"
                "\t\tkfree(ife_csid_hw->udi_res[i].res_priv);\n"
                "\t}\n"
                "\tfor (i = 0; i < CAM_IFE_CSID_CID_MAX; i++)\n"
                "\t\tkfree(ife_csid_hw->cid_res[i].res_priv);\n",
                "\t/* release the privdate data memory from resources */\n"
                "\tif (ife_csid_hw->tasklet)\n"
                "\t\tcam_tasklet_deinit(&ife_csid_hw->tasklet);\n"
                "\tkfree(ife_csid_hw->ipp_res.res_priv);\n"
                "\tife_csid_hw->ipp_res.res_priv = NULL;\n"
                "\tkfree(ife_csid_hw->ppp_res.res_priv);\n"
                "\tife_csid_hw->ppp_res.res_priv = NULL;\n"
                "\tfor (i = 0; i < CAM_IFE_CSID_RDI_MAX; i++) {\n"
                "\t\tkfree(ife_csid_hw->rdi_res[i].res_priv);\n"
                "\t\tife_csid_hw->rdi_res[i].res_priv = NULL;\n"
                "\t}\n"
                "\tfor (i = 0; i < CAM_IFE_CSID_UDI_MAX; i++) {\n"
                "\t\tkfree(ife_csid_hw->udi_res[i].res_priv);\n"
                "\t\tife_csid_hw->udi_res[i].res_priv = NULL;\n"
                "\t}\n"
                "\tfor (i = 0; i < CAM_IFE_CSID_CID_MAX; i++) {\n"
                "\t\tkfree(ife_csid_hw->cid_res[i].res_priv);\n"
                "\t\tife_csid_hw->cid_res[i].res_priv = NULL;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 21. techpack/camera/drivers/cam_isp/cam_isp_context.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/cam_isp_context.c",
        "/* COS17_R10_W3A_CAM_ISP_CONTEXT_FIX */",
        "cam_isp_context.c empty-list guards, mem refcount leak, acquire rc/workq leak, fence_map idx, debugfs IS_ERR_OR_NULL",
        [
            (
                "\t\t\tbuf_start = (uint32_t *)((uint8_t *) buf_addr +\n"
                "\t\t\t\treq_isp->cfg[i].offset);\n"
                "\t\t\tbuf_end = (uint32_t *)((uint8_t *) buf_start +\n"
                "\t\t\t\treq_isp->cfg[i].len - 1);\n",
                "\t\t\tif (!req_isp->cfg[i].len) { /* COS17_R10_W3A_CAM_ISP_CONTEXT_FIX */\n"
                "\t\t\t\tcam_mem_put_cpu_buf(req_isp->cfg[i].handle);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\t\t\tbuf_start = (uint32_t *)((uint8_t *) buf_addr +\n"
                "\t\t\t\treq_isp->cfg[i].offset);\n"
                "\t\t\tbuf_end = (uint32_t *)((uint8_t *) buf_start +\n"
                "\t\t\t\treq_isp->cfg[i].len - 1);\n",
            ),
            (
                "\t\treq_isp->num_deferred_acks = 0;\n"
                "\t\treq_isp->bubble_detected = false;\n"
                "\t\t/*\n",
                "\t\treq_isp->num_deferred_acks = 0;\n"
                "\t\t/*\n",
            ),
            (
                "\t\t\tdone_next_req->resource_handle\n"
                "\t\t\t\t[done_next_req->num_handles++] =\n"
                "\t\t\t\tdone->resource_handle[i];\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (req_isp->fence_map_out[j].sync_id == -1) {\n"
                "\t\t\tif (ctx_isp->isp_device_type == CAM_IFE_DEVICE_TYPE)\n"
                "\t\t\t\thandle_type =\n"
                "\t\t\t\t__cam_isp_resource_handle_id_to_type(\n"
                "\t\t\t\treq_isp->fence_map_out[i].resource_handle);\n"
                "\t\t\telse\n"
                "\t\t\t\thandle_type =\n"
                "\t\t\t\t__cam_isp_tfe_resource_handle_id_to_type(\n"
                "\t\t\t\treq_isp->fence_map_out[i].resource_handle);\n"
                "\n"
                "\t\t\tCAM_WARN(CAM_ISP,\n"
                "\t\t\t\t\"Duplicate BUF_DONE for req %lld : i=%d, j=%d, res=%s\",\n"
                "\t\t\t\treq->request_id, i, j, handle_type);\n"
                "\n"
                "\t\t\ttrace_cam_log_event(\"Duplicate BufDone\",\n"
                "\t\t\t\thandle_type, req->request_id, ctx->ctx_id);\n"
                "\n"
                "\t\t\tdone_next_req->resource_handle\n"
                "\t\t\t\t[done_next_req->num_handles++] =\n"
                "\t\t\t\tdone->resource_handle[i];\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
                "\t\t\tif (done_next_req->num_handles <\n"
                "\t\t\t\tARRAY_SIZE(done_next_req->resource_handle))\n"
                "\t\t\t\tdone_next_req->resource_handle\n"
                "\t\t\t\t\t[done_next_req->num_handles++] =\n"
                "\t\t\t\t\tdone->resource_handle[i];\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (req_isp->fence_map_out[j].sync_id == -1) {\n"
                "\t\t\tif (ctx_isp->isp_device_type == CAM_IFE_DEVICE_TYPE)\n"
                "\t\t\t\thandle_type =\n"
                "\t\t\t\t__cam_isp_resource_handle_id_to_type(\n"
                "\t\t\t\treq_isp->fence_map_out[j].resource_handle);\n"
                "\t\t\telse\n"
                "\t\t\t\thandle_type =\n"
                "\t\t\t\t__cam_isp_tfe_resource_handle_id_to_type(\n"
                "\t\t\t\treq_isp->fence_map_out[j].resource_handle);\n"
                "\n"
                "\t\t\tCAM_WARN(CAM_ISP,\n"
                "\t\t\t\t\"Duplicate BUF_DONE for req %lld : i=%d, j=%d, res=%s\",\n"
                "\t\t\t\treq->request_id, i, j, handle_type);\n"
                "\n"
                "\t\t\ttrace_cam_log_event(\"Duplicate BufDone\",\n"
                "\t\t\t\thandle_type, req->request_id, ctx->ctx_id);\n"
                "\n"
                "\t\t\tif (done_next_req->num_handles <\n"
                "\t\t\t\tARRAY_SIZE(done_next_req->resource_handle))\n"
                "\t\t\t\tdone_next_req->resource_handle\n"
                "\t\t\t\t\t[done_next_req->num_handles++] =\n"
                "\t\t\t\t\tdone->resource_handle[i];\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
            (
                "\tfor (i = 0; i < req_isp->num_deferred_acks; i++) {\n"
                "\t\tj = req_isp->deferred_fence_map_index[i];\n",
                "\tfor (i = 0; i < req_isp->num_deferred_acks &&\n"
                "\t\ti < ARRAY_SIZE(req_isp->deferred_fence_map_index); i++) {\n"
                "\t\tj = req_isp->deferred_fence_map_index[i];\n"
                "\t\tif (j >= CAM_ISP_CTX_RES_MAX)\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "\t\tif (req_isp->fence_map_out[j].sync_id == -1) {\n"
                "\t\t\tif (ctx_isp->isp_device_type == CAM_IFE_DEVICE_TYPE)\n"
                "\t\t\t\thandle_type =\n"
                "\t\t\t\t__cam_isp_resource_handle_id_to_type(\n"
                "\t\t\t\treq_isp->fence_map_out[i].resource_handle);\n"
                "\t\t\telse\n"
                "\t\t\t\thandle_type =\n"
                "\t\t\t\t__cam_isp_tfe_resource_handle_id_to_type(\n"
                "\t\t\t\treq_isp->fence_map_out[i].resource_handle);\n"
                "\n"
                "\t\t\tCAM_WARN(CAM_ISP,\n"
                "\t\t\t\t\"Duplicate BUF_DONE for req %lld : i=%d, j=%d, res=%s\",\n"
                "\t\t\t\treq->request_id, i, j, handle_type);\n"
                "\n"
                "\t\t\ttrace_cam_log_event(\"Duplicate BufDone\",\n"
                "\t\t\t\thandle_type, req->request_id, ctx->ctx_id);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
                "\t\tif (req_isp->fence_map_out[j].sync_id == -1) {\n"
                "\t\t\tif (ctx_isp->isp_device_type == CAM_IFE_DEVICE_TYPE)\n"
                "\t\t\t\thandle_type =\n"
                "\t\t\t\t__cam_isp_resource_handle_id_to_type(\n"
                "\t\t\t\treq_isp->fence_map_out[j].resource_handle);\n"
                "\t\t\telse\n"
                "\t\t\t\thandle_type =\n"
                "\t\t\t\t__cam_isp_tfe_resource_handle_id_to_type(\n"
                "\t\t\t\treq_isp->fence_map_out[j].resource_handle);\n"
                "\n"
                "\t\t\tCAM_WARN(CAM_ISP,\n"
                "\t\t\t\t\"Duplicate BUF_DONE for req %lld : i=%d, j=%d, res=%s\",\n"
                "\t\t\t\treq->request_id, i, j, handle_type);\n"
                "\n"
                "\t\t\ttrace_cam_log_event(\"Duplicate BufDone\",\n"
                "\t\t\t\thandle_type, req->request_id, ctx->ctx_id);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\treq_isp->deferred_fence_map_index[deferred_indx] = j;\n"
                "\t\t\treq_isp->num_deferred_acks++;\n",
                "\t\t\tif (deferred_indx <\n"
                "\t\t\t\tARRAY_SIZE(req_isp->deferred_fence_map_index)) {\n"
                "\t\t\t\treq_isp->deferred_fence_map_index[deferred_indx] = j;\n"
                "\t\t\t\treq_isp->num_deferred_acks++;\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (request_id == 0) {\n"
                "\t\treq = list_first_entry(&ctx->wait_req_list,\n"
                "\t\t\tstruct cam_ctx_request, list);\n"
                "\t\tif (req)\n"
                "\t\t\trequest_id = req->request_id;\n"
                "\t}\n",
                "\tif (request_id == 0 && !list_empty(&ctx->wait_req_list)) {\n"
                "\t\treq = list_first_entry(&ctx->wait_req_list,\n"
                "\t\t\tstruct cam_ctx_request, list);\n"
                "\t\tif (req)\n"
                "\t\t\trequest_id = req->request_id;\n"
                "\t}\n",
            ),
            (
                "\tif (request_id == 0) {\n"
                "\t\treq = list_last_entry(&ctx->active_req_list,\n"
                "\t\t\tstruct cam_ctx_request, list);\n"
                "\t\t__cam_isp_ctx_update_state_monitor_array(ctx_isp,\n"
                "\t\t\tCAM_ISP_STATE_CHANGE_TRIGGER_EPOCH, req->request_id);\n"
                "\t} else {\n",
                "\tif (request_id == 0 && !list_empty(&ctx->active_req_list)) {\n"
                "\t\treq = list_last_entry(&ctx->active_req_list,\n"
                "\t\t\tstruct cam_ctx_request, list);\n"
                "\t\t__cam_isp_ctx_update_state_monitor_array(ctx_isp,\n"
                "\t\t\tCAM_ISP_STATE_CHANGE_TRIGGER_EPOCH, req->request_id);\n"
                "\t} else if (request_id != 0) {\n",
            ),
            (
                "\treq = list_last_entry(&ctx->active_req_list,\n"
                "\t\tstruct cam_ctx_request, list);\n"
                "\tif (req)\n"
                "\t\t__cam_isp_ctx_update_state_monitor_array(ctx_isp,\n"
                "\t\t\tCAM_ISP_STATE_CHANGE_TRIGGER_SOF,\n"
                "\t\t\treq->request_id);\n",
                "\tif (!list_empty(&ctx->active_req_list)) {\n"
                "\t\treq = list_last_entry(&ctx->active_req_list,\n"
                "\t\t\tstruct cam_ctx_request, list);\n"
                "\t\tif (req)\n"
                "\t\t\t__cam_isp_ctx_update_state_monitor_array(ctx_isp,\n"
                "\t\t\t\tCAM_ISP_STATE_CHANGE_TRIGGER_SOF,\n"
                "\t\t\t\treq->request_id);\n"
                "\t}\n",
            ),
            (
                "\treq = list_last_entry(&ctx->active_req_list, struct cam_ctx_request,\n"
                "\t\tlist);\n"
                "\tif (req)\n"
                "\t\t__cam_isp_ctx_update_state_monitor_array(ctx_isp,\n"
                "\t\t\tCAM_ISP_STATE_CHANGE_TRIGGER_EPOCH, req->request_id);\n",
                "\tif (!list_empty(&ctx->active_req_list)) {\n"
                "\t\treq = list_last_entry(&ctx->active_req_list,\n"
                "\t\t\tstruct cam_ctx_request, list);\n"
                "\t\tif (req)\n"
                "\t\t\t__cam_isp_ctx_update_state_monitor_array(ctx_isp,\n"
                "\t\t\t\tCAM_ISP_STATE_CHANGE_TRIGGER_EPOCH,\n"
                "\t\t\t\treq->request_id);\n"
                "\t}\n",
            ),
            (
                "\tuint32_t error_type = error_event_data->error_type;\n",
                "\tuint32_t error_type;\n"
                "\n"
                "\tif (!evt_data)\n"
                "\t\treturn -EINVAL;\n"
                "\terror_type = error_event_data->error_type;\n",
            ),
            (
                "\tprev_active_req_cnt = ctx_isp->active_req_cnt;\n"
                "\treq = list_first_entry(&ctx->active_req_list,\n"
                "\t\tstruct cam_ctx_request, list);\n"
                "\tif (req)\n"
                "\t\tcurr_req_id = req->request_id;\n",
                "\tprev_active_req_cnt = ctx_isp->active_req_cnt;\n"
                "\tif (!list_empty(&ctx->active_req_list)) {\n"
                "\t\treq = list_first_entry(&ctx->active_req_list,\n"
                "\t\t\tstruct cam_ctx_request, list);\n"
                "\t\tif (req)\n"
                "\t\t\tcurr_req_id = req->request_id;\n"
                "\t}\n",
            ),
            (
                "\tstruct cam_isp_hw_sof_event_data      *sof_event_data = evt_data;\n"
                "\tuint64_t  request_id = 0;\n"
                "\n"
                "\t/*\n"
                "\t * Sof in bubble applied state means, reg update not received.\n",
                "\tstruct cam_isp_hw_sof_event_data      *sof_event_data = evt_data;\n"
                "\tuint64_t  request_id = 0;\n"
                "\n"
                "\tif (!evt_data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/*\n"
                "\t * Sof in bubble applied state means, reg update not received.\n",
            ),
            (
                "\treq = list_first_entry(&ctx->active_req_list,\n"
                "\t\tstruct cam_ctx_request, list);\n"
                "\n"
                "\tCAM_INFO(CAM_ISP, \"Received RUP for Bubble Request\", req->request_id);\n",
                "\tif (list_empty(&ctx->active_req_list))\n"
                "\t\treturn 0;\n"
                "\n"
                "\treq = list_first_entry(&ctx->active_req_list,\n"
                "\t\tstruct cam_ctx_request, list);\n"
                "\n"
                "\tCAM_INFO(CAM_ISP, \"Received RUP for Bubble Request %llu\", req->request_id);\n",
            ),
            (
                "\tctx_isp->hw_acquired = false;\n"
                "\tctx_isp->init_received = false;\n"
                "\tctx_isp->support_consumed_addr = false;\n",
                "\tif (ctx_isp->workq)\n"
                "\t\tcam_req_mgr_workq_destroy(&ctx_isp->workq);\n"
                "\tctx_isp->hw_acquired = false;\n"
                "\tctx_isp->init_received = false;\n"
                "\tctx_isp->support_consumed_addr = false;\n",
            ),
            (
                "\tctx_isp->hw_acquired = false;\n"
                "\tctx_isp->init_received = false;\n"
                "\tctx_isp->offline_context = false;\n",
                "\tif (ctx_isp->workq)\n"
                "\t\tcam_req_mgr_workq_destroy(&ctx_isp->workq);\n"
                "\tctx_isp->hw_acquired = false;\n"
                "\tctx_isp->init_received = false;\n"
                "\tctx_isp->offline_context = false;\n",
            ),
            (
                "\t\tCAM_ERR(CAM_ISP, \"invalid buff length: %zu or offset\", len);\n"
                "\t\tspin_lock_bh(&ctx->lock);\n"
                "\t\tlist_add_tail(&req->list, &ctx->free_req_list);\n"
                "\t\tspin_unlock_bh(&ctx->lock);\n"
                "\t\treturn -EINVAL;\n",
                "\t\tCAM_ERR(CAM_ISP, \"invalid buff length: %zu or offset\", len);\n"
                "\t\tcam_mem_put_cpu_buf((int32_t)cmd->packet_handle);\n"
                "\t\tspin_lock_bh(&ctx->lock);\n"
                "\t\tlist_add_tail(&req->list, &ctx->free_req_list);\n"
                "\t\tspin_unlock_bh(&ctx->lock);\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\t\t\tif (rc)\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"Enqueue INIT pkt failed\");\n"
                "\t\t\tctx_isp->init_received = true;\n",
                "\t\t\tif (rc)\n"
                "\t\t\t\tCAM_ERR(CAM_ISP, \"Enqueue INIT pkt failed\");\n"
                "\t\t\telse\n"
                "\t\t\t\tctx_isp->init_received = true;\n",
            ),
            (
                "\t\t} else if ((ctx->state != CAM_CTX_FLUSHED) &&\n"
                "\t\t\t(ctx->state >= CAM_CTX_READY) &&\n"
                "\t\t\tctx->ctx_crm_intf->add_req) {\n",
                "\t\t} else if ((ctx->state != CAM_CTX_FLUSHED) &&\n"
                "\t\t\t(ctx->state >= CAM_CTX_READY) &&\n"
                "\t\t\tctx->ctx_crm_intf && ctx->ctx_crm_intf->add_req) {\n",
            ),
            (
                "\tisp_res = kzalloc(\n"
                "\t\tsizeof(*isp_res)*cmd->num_resources, GFP_KERNEL);\n",
                "\tisp_res = kcalloc(cmd->num_resources, sizeof(*isp_res),\n"
                "\t\tGFP_KERNEL);\n",
            ),
            (
                "\tif (cmd->data_size < sizeof(*acquire_hw_info)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"data_size is not a valid value\");\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tacquire_hw_info = kzalloc(cmd->data_size, GFP_KERNEL);\n"
                "\tif (!acquire_hw_info) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"start copy resources from user\");\n"
                "\n"
                "\tif (copy_from_user(acquire_hw_info, (void __user *)cmd->resource_hdl,\n"
                "\t\tcmd->data_size)) {\n"
                "\t\trc = -EFAULT;\n"
                "\t\tgoto free_res;\n"
                "\t}\n"
                "\n"
                "\tmemset(&param, 0, sizeof(param));\n"
                "\tparam.context_data = ctx;\n"
                "\tparam.event_cb = ctx->irq_cb_intf;\n"
                "\tparam.num_acq = CAM_API_COMPAT_CONSTANT;\n"
                "\tparam.acquire_info_size = cmd->data_size;\n"
                "\tparam.acquire_info = (uint64_t) acquire_hw_info;\n"
                "\n"
                "\t/* call HW manager to reserve the resource */\n"
                "\trc = ctx->hw_mgr_intf->hw_acquire(ctx->hw_mgr_intf->hw_mgr_priv,\n"
                "\t\t&param);\n"
                "\tif (rc != 0) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Acquire device failed\");\n"
                "\t\tgoto free_res;\n"
                "\t}\n"
                "\n"
                "\tctx_isp->support_consumed_addr =\n",
                "\tif (cmd->data_size < sizeof(*acquire_hw_info)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"data_size is not a valid value\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tacquire_hw_info = kzalloc(cmd->data_size, GFP_KERNEL);\n"
                "\tif (!acquire_hw_info) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_ISP, \"start copy resources from user\");\n"
                "\n"
                "\tif (copy_from_user(acquire_hw_info, (void __user *)cmd->resource_hdl,\n"
                "\t\tcmd->data_size)) {\n"
                "\t\trc = -EFAULT;\n"
                "\t\tgoto free_res;\n"
                "\t}\n"
                "\n"
                "\tmemset(&param, 0, sizeof(param));\n"
                "\tparam.context_data = ctx;\n"
                "\tparam.event_cb = ctx->irq_cb_intf;\n"
                "\tparam.num_acq = CAM_API_COMPAT_CONSTANT;\n"
                "\tparam.acquire_info_size = cmd->data_size;\n"
                "\tparam.acquire_info = (uint64_t) acquire_hw_info;\n"
                "\n"
                "\t/* call HW manager to reserve the resource */\n"
                "\trc = ctx->hw_mgr_intf->hw_acquire(ctx->hw_mgr_intf->hw_mgr_priv,\n"
                "\t\t&param);\n"
                "\tif (rc != 0) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Acquire device failed\");\n"
                "\t\tgoto free_res;\n"
                "\t}\n"
                "\n"
                "\tctx_isp->support_consumed_addr =\n",
            ),
            (
                "\tif (cmd->data_size < sizeof(*acquire_hw_info)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"data_size is not a valid value\");\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tif (cmd->data_size < sizeof(*acquire_hw_info)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"data_size is not a valid value\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "\t\tif (rc)\n"
                "\t\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\t\"Failed to create workq for offline IFE rc:%d\",\n"
                "\t\t\t\trc);\n",
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\t\"Failed to create workq for offline IFE rc:%d\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tctx_isp->hw_ctx = param.ctxt_to_hw_map;\n"
                "\t\t\tgoto free_hw;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif ((rc == -ETIMEDOUT) &&\n"
                "\t\t\t(isp_ctx_debug.enable_cdm_cmd_buff_dump))\n"
                "\t\t\trc = cam_isp_ctx_dump_req(req_isp, 0, 0, NULL, false);\n",
                "\t\tif ((rc == -ETIMEDOUT) &&\n"
                "\t\t\t(isp_ctx_debug.enable_cdm_cmd_buff_dump))\n"
                "\t\t\tcam_isp_ctx_dump_req(req_isp, 0, 0, NULL, false);\n",
            ),
            (
                "\tctx_ops = &ctx_isp->substate_machine[ctx_isp->substate_activated];\n",
                "\tif (!ctx_isp->substate_machine ||\n"
                "\t\tctx_isp->substate_activated >= CAM_ISP_CTX_ACTIVATED_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\tctx_ops = &ctx_isp->substate_machine[ctx_isp->substate_activated];\n",
            ),
            (
                "\tirq_ops = &ctx_isp->substate_machine_irq[ctx_isp->substate_activated];\n"
                "\tif (irq_ops->irq_ops[evt_id]) {\n",
                "\tif (!ctx_isp->substate_machine_irq ||\n"
                "\t\tctx_isp->substate_activated >= CAM_ISP_CTX_ACTIVATED_MAX ||\n"
                "\t\tevt_id >= CAM_ISP_HW_EVENT_MAX) {\n"
                "\t\tspin_unlock(&ctx->lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tirq_ops = &ctx_isp->substate_machine_irq[ctx_isp->substate_activated];\n"
                "\tif (irq_ops->irq_ops[evt_id]) {\n",
            ),
            (
                "\tdbgfileptr = debugfs_create_dir(\"camera_isp_ctx\", NULL);\n"
                "\tif (!dbgfileptr) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"DebugFS could not create directory!\");\n"
                "\t\trc = -ENOENT;\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tdbgfileptr = debugfs_create_dir(\"camera_isp_ctx\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(dbgfileptr)) {\n"
                "\t\tif (IS_ERR(dbgfileptr) && PTR_ERR(dbgfileptr) == -ENODEV)\n"
                "\t\t\tCAM_WARN(CAM_ISP, \"DebugFS not enabled in kernel!\");\n"
                "\t\telse\n"
                "\t\t\trc = dbgfileptr ? PTR_ERR(dbgfileptr) : -ENOENT;\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "int cam_isp_context_deinit(struct cam_isp_context *ctx)\n"
                "{\n"
                "\tif (ctx->base)\n"
                "\t\tcam_context_deinit(ctx->base);\n",
                "int cam_isp_context_deinit(struct cam_isp_context *ctx)\n"
                "{\n"
                "\tif (!ctx)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (ctx->workq)\n"
                "\t\tcam_req_mgr_workq_destroy(&ctx->workq);\n"
                "\tif (ctx->base)\n"
                "\t\tcam_context_deinit(ctx->base);\n",
            ),
        ],
    )

    # =========================================================================
    # 22. techpack/camera/drivers/cam_isp/isp_hw_mgr/cam_ife_hw_mgr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/cam_ife_hw_mgr.c",
        "/* COS17_R10_W3A_CAM_IFE_HW_MGR_FIX */",
        "cam_ife_hw_mgr.c go_cmd/stop_res/base/bw/fe OOB, start_hw deadlock/refcount, cmd/dump NULL order, debugfs IS_ERR_OR_NULL",
        [
            (
                "\tif (copy_from_user(&query_isp,\n"
                "\t\tu64_to_user_ptr(query->caps_handle),\n",
                "\tif (!query || !query->caps_handle) /* COS17_R10_W3A_CAM_IFE_HW_MGR_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (copy_from_user(&query_isp,\n"
                "\t\tu64_to_user_ptr(query->caps_handle),\n",
            ),
            (
                "\tcase CAM_ISP_HW_TYPE_VFE:\n"
                "\t\tif (!g_ife_hw_mgr.ife_devices[hw_idx]) {\n",
                "\tcase CAM_ISP_HW_TYPE_VFE:\n"
                "\t\tif (hw_idx >= CAM_IFE_HW_NUM_MAX ||\n"
                "\t\t\t!g_ife_hw_mgr.ife_devices[hw_idx]) {\n",
            ),
            (
                "\t\t\tCAM_ERR(CAM_ISP, \"Can not INIT TFE TPG(id :%d)\",\n"
                "\t\t\t\tctx->res_list_tpg.hw_res[0]->hw_intf->hw_idx);\n",
                "\t\t\tCAM_ERR(CAM_ISP, \"Can not INIT TFE TPG(id :%d)\",\n"
                "\t\t\t\t(ctx->res_list_tpg.hw_res[0] &&\n"
                "\t\t\t\tctx->res_list_tpg.hw_res[0]->hw_intf) ?\n"
                "\t\t\t\tctx->res_list_tpg.hw_res[0]->hw_intf->hw_idx : -1);\n",
            ),
            (
                "\t\tif (ctx->res_list_tpg.res_type == CAM_ISP_RESOURCE_TPG) {\n"
                "\t\t\tCAM_INFO_RATE_LIMIT(CAM_ISP,\n"
                "\t\t\t\t\"Acquired TPG HW:%d\",\n"
                "\t\t\t\tctx->res_list_tpg.hw_res[0]->hw_intf->hw_idx);\n"
                "\t\t}\n",
                "\t\tif (ctx->res_list_tpg.res_type == CAM_ISP_RESOURCE_TPG &&\n"
                "\t\t\tctx->res_list_tpg.hw_res[0] &&\n"
                "\t\t\tctx->res_list_tpg.hw_res[0]->hw_intf) {\n"
                "\t\t\tCAM_INFO_RATE_LIMIT(CAM_ISP,\n"
                "\t\t\t\t\"Acquired TPG HW:%d\",\n"
                "\t\t\t\tctx->res_list_tpg.hw_res[0]->hw_intf->hw_idx);\n"
                "\t\t}\n",
            ),
            (
                "\t\t\tstop_res[cnt] = isp_res;\n"
                "\t\t\tcnt++;\n",
                "\t\t\tif (cnt >= ARRAY_SIZE(stop_res)) {\n"
                "\t\t\t\tCAM_WARN(CAM_ISP, \"stop_res full cnt %u\", cnt);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tstop_res[cnt] = isp_res;\n"
                "\t\t\tcnt++;\n",
            ),
            (
                "\t\tif (i == ctx->num_base) {\n"
                "\t\t\tctx->base[ctx->num_base].split_id = split_id;\n",
                "\t\tif (i == ctx->num_base && ctx->num_base < ARRAY_SIZE(ctx->base)) {\n"
                "\t\t\tctx->base[ctx->num_base].split_id = split_id;\n",
            ),
            (
                "\t\t\thw_intf = ife_hw_mgr->ife_devices[\n"
                "\t\t\t\tcsid_res->hw_res[i]->hw_intf->hw_idx]->hw_intf;\n",
                "\t\t\tif (!csid_res->hw_res[i]->hw_intf ||\n"
                "\t\t\t\tcsid_res->hw_res[i]->hw_intf->hw_idx >= CAM_IFE_HW_NUM_MAX ||\n"
                "\t\t\t\t!ife_hw_mgr->ife_devices[csid_res->hw_res[i]->hw_intf->hw_idx]) {\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\t}\n"
                "\t\t\thw_intf = ife_hw_mgr->ife_devices[\n"
                "\t\t\t\tcsid_res->hw_res[i]->hw_intf->hw_idx]->hw_intf;\n",
            ),
            (
                "\tfor (i = 0; i <= csid_res->is_dual_isp; i++) {\n"
                "\t\tCAM_DBG(CAM_ISP, \"i %d is_dual %d\", i, csid_res->is_dual_isp);\n"
                "\n"
                "\t\tcsid_acquire.res_type = CAM_ISP_RESOURCE_PIX_PATH;\n",
                "\tfor (i = 0; i <= csid_res->is_dual_isp; i++) {\n"
                "\t\tCAM_DBG(CAM_ISP, \"i %d is_dual %d\", i, csid_res->is_dual_isp);\n"
                "\t\tif (!cid_res->hw_res[i]) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto put_res;\n"
                "\t\t}\n"
                "\n"
                "\t\tcsid_acquire.res_type = CAM_ISP_RESOURCE_PIX_PATH;\n",
            ),
            (
                "\tstruct cam_isp_in_port_info       *in_port = NULL;\n"
                "\tuint32_t                           in_port_length = 0;\n"
                "\tuint32_t                           total_in_port_length = 0;\n",
                "\tstruct cam_isp_in_port_info       *in_port = NULL;\n"
                "\tuint32_t                           in_port_length = 0;\n"
                "\tuint32_t                           total_in_port_length = 0;\n"
                "\tuint32_t                           data_len, max_in_bytes;\n",
            ),
            (
                "\tif (acquire_hw_info->input_info_offset >=\n"
                "\t\tacquire_hw_info->input_info_size) {\n"
                "\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\"Invalid size offset 0x%x is greater then size 0x%x\",\n"
                "\t\t\tacquire_hw_info->input_info_offset,\n"
                "\t\t\tacquire_hw_info->input_info_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tin_port = (struct cam_isp_in_port_info *)\n"
                "\t\t((uint8_t *)&acquire_hw_info->data +\n"
                "\t\t acquire_hw_info->input_info_offset);\n"
                "\tfor (i = 0; i < acquire_hw_info->num_inputs; i++) {\n"
                "\n"
                "\t\tif (((uint8_t *)in_port +\n"
                "\t\t\tsizeof(struct cam_isp_in_port_info)) >\n"
                "\t\t\t((uint8_t *)acquire_hw_info +\n"
                "\t\t\tacquire_info_size)) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid size\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((in_port->num_out_res > max_ife_out_res) ||\n"
                "\t\t\t(in_port->num_out_res <= 0)) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid num output res %u\",\n"
                "\t\t\t\tin_port->num_out_res);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tin_port_length = sizeof(struct cam_isp_in_port_info) +\n"
                "\t\t\t(in_port->num_out_res - 1) *\n"
                "\t\t\tsizeof(struct cam_isp_out_port_info);\n"
                "\t\ttotal_in_port_length += in_port_length;\n"
                "\n"
                "\t\tif (total_in_port_length > acquire_hw_info->input_info_size) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"buffer size is not enough\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\tif (acquire_info_size < offsetof(struct cam_isp_acquire_hw_info, data)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Invalid acquire info size %u\", acquire_info_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tdata_len = acquire_info_size -\n"
                "\t\toffsetof(struct cam_isp_acquire_hw_info, data);\n"
                "\tif (acquire_hw_info->input_info_offset >= data_len ||\n"
                "\t\tacquire_hw_info->input_info_offset >=\n"
                "\t\tacquire_hw_info->input_info_size) {\n"
                "\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\"Invalid size offset 0x%x is greater then size 0x%x\",\n"
                "\t\t\tacquire_hw_info->input_info_offset,\n"
                "\t\t\tacquire_hw_info->input_info_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmax_in_bytes = min_t(uint32_t, acquire_hw_info->input_info_size,\n"
                "\t\tdata_len - acquire_hw_info->input_info_offset);\n"
                "\n"
                "\tin_port = (struct cam_isp_in_port_info *)\n"
                "\t\t((uint8_t *)&acquire_hw_info->data +\n"
                "\t\t acquire_hw_info->input_info_offset);\n"
                "\tfor (i = 0; i < acquire_hw_info->num_inputs; i++) {\n"
                "\n"
                "\t\tif (sizeof(struct cam_isp_in_port_info) >\n"
                "\t\t\t(max_in_bytes - total_in_port_length)) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid size\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((in_port->num_out_res > max_ife_out_res) ||\n"
                "\t\t\t(in_port->num_out_res <= 0)) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid num output res %u\",\n"
                "\t\t\t\tin_port->num_out_res);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tin_port_length = sizeof(struct cam_isp_in_port_info) +\n"
                "\t\t\t(in_port->num_out_res - 1) *\n"
                "\t\t\tsizeof(struct cam_isp_out_port_info);\n"
                "\t\tif (in_port_length > (max_in_bytes - total_in_port_length)) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"buffer size is not enough\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\ttotal_in_port_length += in_port_length;\n",
            ),
            (
                "\tstruct cam_isp_in_port_info_v2    *in_port = NULL;\n"
                "\tuint32_t                           in_port_length = 0;\n"
                "\tuint32_t                           total_in_port_length = 0;\n",
                "\tstruct cam_isp_in_port_info_v2    *in_port = NULL;\n"
                "\tuint32_t                           in_port_length = 0;\n"
                "\tuint32_t                           total_in_port_length = 0;\n"
                "\tuint32_t                           data_len, max_in_bytes;\n",
            ),
            (
                "\tif (acquire_hw_info->input_info_offset >=\n"
                "\t\tacquire_hw_info->input_info_size) {\n"
                "\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\"Invalid size offset 0x%x is greater then size 0x%x\",\n"
                "\t\t\tacquire_hw_info->input_info_offset,\n"
                "\t\t\tacquire_hw_info->input_info_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tin_port = (struct cam_isp_in_port_info_v2 *)\n"
                "\t\t((uint8_t *)&acquire_hw_info->data +\n"
                "\t\t acquire_hw_info->input_info_offset);\n"
                "\tfor (i = 0; i < acquire_hw_info->num_inputs; i++) {\n"
                "\n"
                "\t\tif (((uint8_t *)in_port +\n"
                "\t\t\tsizeof(struct cam_isp_in_port_info)) >\n"
                "\t\t\t((uint8_t *)acquire_hw_info +\n"
                "\t\t\tacquire_info_size)) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid size\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((in_port->num_out_res > max_ife_out_res) ||\n"
                "\t\t\t(in_port->num_out_res <= 0)) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid num output res %u\",\n"
                "\t\t\t\tin_port->num_out_res);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tin_port_length = sizeof(struct cam_isp_in_port_info_v2) +\n"
                "\t\t\t(in_port->num_out_res - 1) *\n"
                "\t\t\tsizeof(struct cam_isp_out_port_info_v2);\n"
                "\t\ttotal_in_port_length += in_port_length;\n"
                "\n"
                "\t\tif (total_in_port_length > acquire_hw_info->input_info_size) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"buffer size is not enough\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\tif (acquire_info_size < offsetof(struct cam_isp_acquire_hw_info, data)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Invalid acquire info size %u\", acquire_info_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tdata_len = acquire_info_size -\n"
                "\t\toffsetof(struct cam_isp_acquire_hw_info, data);\n"
                "\tif (acquire_hw_info->input_info_offset >= data_len ||\n"
                "\t\tacquire_hw_info->input_info_offset >=\n"
                "\t\tacquire_hw_info->input_info_size) {\n"
                "\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\"Invalid size offset 0x%x is greater then size 0x%x\",\n"
                "\t\t\tacquire_hw_info->input_info_offset,\n"
                "\t\t\tacquire_hw_info->input_info_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmax_in_bytes = min_t(uint32_t, acquire_hw_info->input_info_size,\n"
                "\t\tdata_len - acquire_hw_info->input_info_offset);\n"
                "\n"
                "\tin_port = (struct cam_isp_in_port_info_v2 *)\n"
                "\t\t((uint8_t *)&acquire_hw_info->data +\n"
                "\t\t acquire_hw_info->input_info_offset);\n"
                "\tfor (i = 0; i < acquire_hw_info->num_inputs; i++) {\n"
                "\n"
                "\t\tif (sizeof(struct cam_isp_in_port_info_v2) >\n"
                "\t\t\t(max_in_bytes - total_in_port_length)) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid size\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((in_port->num_out_res > max_ife_out_res) ||\n"
                "\t\t\t(in_port->num_out_res <= 0)) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid num output res %u\",\n"
                "\t\t\t\tin_port->num_out_res);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tin_port_length = sizeof(struct cam_isp_in_port_info_v2) +\n"
                "\t\t\t(in_port->num_out_res - 1) *\n"
                "\t\t\tsizeof(struct cam_isp_out_port_info_v2);\n"
                "\t\tif (in_port_length > (max_in_bytes - total_in_port_length)) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"buffer size is not enough\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\ttotal_in_port_length += in_port_length;\n",
            ),
            (
                "\tife_bus_rd_res = list_first_entry(&ife_ctx->res_list_ife_in_rd,\n"
                "\t\tstruct cam_isp_hw_mgr_res, list);\n"
                "\n"
                "\tif (!ife_bus_rd_res) {\n",
                "\tif (list_empty(&ife_ctx->res_list_ife_in_rd)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"BUS RD resource has not been acquired\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tife_bus_rd_res = list_first_entry(&ife_ctx->res_list_ife_in_rd,\n"
                "\t\tstruct cam_isp_hw_mgr_res, list);\n"
                "\n"
                "\tif (!ife_bus_rd_res) {\n",
            ),
            (
                "\thw_intf = ife_hw_mgr->ife_devices[\n"
                "\t\tife_bus_rd_res->hw_res[i]->hw_intf->hw_idx]->hw_intf;\n",
                "\tif (!ife_bus_rd_res->hw_res[i] ||\n"
                "\t\t!ife_bus_rd_res->hw_res[i]->hw_intf ||\n"
                "\t\tife_bus_rd_res->hw_res[i]->hw_intf->hw_idx >= CAM_IFE_HW_NUM_MAX ||\n"
                "\t\t!ife_hw_mgr->ife_devices[ife_bus_rd_res->hw_res[i]->hw_intf->hw_idx]) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto put_res;\n"
                "\t}\n"
                "\thw_intf = ife_hw_mgr->ife_devices[\n"
                "\t\tife_bus_rd_res->hw_res[i]->hw_intf->hw_idx]->hw_intf;\n",
            ),
            (
                "\t\thw_intf = ife_hw_mgr->ife_devices[\n"
                "\t\t\tife_bus_rd_res->hw_res[++i]->hw_intf->hw_idx]->hw_intf;\n",
                "\t\t++i;\n"
                "\t\tif (i >= CAM_ISP_HW_SPLIT_MAX || !ife_bus_rd_res->hw_res[i] ||\n"
                "\t\t\t!ife_bus_rd_res->hw_res[i]->hw_intf ||\n"
                "\t\t\tife_bus_rd_res->hw_res[i]->hw_intf->hw_idx >= CAM_IFE_HW_NUM_MAX ||\n"
                "\t\t\t!ife_hw_mgr->ife_devices[ife_bus_rd_res->hw_res[i]->hw_intf->hw_idx]) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\thw_intf = ife_hw_mgr->ife_devices[\n"
                "\t\t\tife_bus_rd_res->hw_res[i]->hw_intf->hw_idx]->hw_intf;\n",
            ),
            (
                "static int cam_ife_mgr_acquire_get_unified_structure_v0(\n"
                "\tstruct cam_isp_acquire_hw_info *acquire_hw_info,\n"
                "\tuint32_t offset, uint32_t *input_size,\n"
                "\tstruct cam_isp_in_port_generic_info *in_port)\n"
                "{\n"
                "\tstruct cam_isp_in_port_info *in = NULL;\n"
                "\tuint32_t in_port_length = 0;\n"
                "\tint32_t rc = 0, i;\n",
                "static int cam_ife_mgr_acquire_get_unified_structure_v0(\n"
                "\tstruct cam_isp_acquire_hw_info *acquire_hw_info,\n"
                "\tuint32_t acquire_info_size,\n"
                "\tuint32_t offset, uint32_t *input_size,\n"
                "\tstruct cam_isp_in_port_generic_info *in_port)\n"
                "{\n"
                "\tstruct cam_isp_in_port_info *in = NULL;\n"
                "\tuint32_t in_port_length = 0;\n"
                "\tuint32_t data_len, max_in_bytes;\n"
                "\tint32_t rc = 0, i;\n",
            ),
            (
                "\tin = (struct cam_isp_in_port_info *)\n"
                "\t\t((uint8_t *)&acquire_hw_info->data +\n"
                "\t\t acquire_hw_info->input_info_offset + *input_size);\n"
                "\n"
                "\tin_port_length = sizeof(struct cam_isp_in_port_info) +\n"
                "\t\t(in->num_out_res - 1) *\n"
                "\t\tsizeof(struct cam_isp_out_port_info);\n"
                "\n"
                "\t*input_size += in_port_length;\n"
                "\n"
                "\tif (!in_port || ((*input_size) > acquire_hw_info->input_info_size)) {\n",
                "\tif (!in_port ||\n"
                "\t\tacquire_info_size < offsetof(struct cam_isp_acquire_hw_info, data)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Input is not proper\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tdata_len = acquire_info_size -\n"
                "\t\toffsetof(struct cam_isp_acquire_hw_info, data);\n"
                "\tif (acquire_hw_info->input_info_offset >= data_len) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Input is not proper\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tmax_in_bytes = min_t(uint32_t, acquire_hw_info->input_info_size,\n"
                "\t\tdata_len - acquire_hw_info->input_info_offset);\n"
                "\tif (*input_size > max_in_bytes ||\n"
                "\t\tsizeof(struct cam_isp_in_port_info) > (max_in_bytes - *input_size)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Input is not proper\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tin = (struct cam_isp_in_port_info *)\n"
                "\t\t((uint8_t *)&acquire_hw_info->data +\n"
                "\t\t acquire_hw_info->input_info_offset + *input_size);\n"
                "\n"
                "\tif (!in->num_out_res || in->num_out_res > max_ife_out_res) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Invalid num_out_res %u\", in->num_out_res);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tin_port_length = sizeof(struct cam_isp_in_port_info) +\n"
                "\t\t(in->num_out_res - 1) *\n"
                "\t\tsizeof(struct cam_isp_out_port_info);\n"
                "\n"
                "\tif (in_port_length > (max_in_bytes - *input_size)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Input is not proper\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\t*input_size += in_port_length;\n"
                "\n"
                "\tif (*input_size > max_in_bytes) {\n",
            ),
            (
                "static int cam_ife_mgr_acquire_get_unified_structure_v2(\n"
                "\tstruct cam_isp_acquire_hw_info *acquire_hw_info,\n"
                "\tuint32_t offset, uint32_t *input_size,\n"
                "\tstruct cam_isp_in_port_generic_info *in_port)\n"
                "{\n"
                "\tstruct cam_isp_in_port_info_v2 *in = NULL;\n"
                "\tuint32_t in_port_length = 0;\n"
                "\tint32_t rc = 0, i;\n",
                "static int cam_ife_mgr_acquire_get_unified_structure_v2(\n"
                "\tstruct cam_isp_acquire_hw_info *acquire_hw_info,\n"
                "\tuint32_t acquire_info_size,\n"
                "\tuint32_t offset, uint32_t *input_size,\n"
                "\tstruct cam_isp_in_port_generic_info *in_port)\n"
                "{\n"
                "\tstruct cam_isp_in_port_info_v2 *in = NULL;\n"
                "\tuint32_t in_port_length = 0;\n"
                "\tuint32_t data_len, max_in_bytes;\n"
                "\tint32_t rc = 0, i;\n",
            ),
            (
                "\tin = (struct cam_isp_in_port_info_v2 *)\n"
                "\t\t((uint8_t *)&acquire_hw_info->data +\n"
                "\t\t acquire_hw_info->input_info_offset + *input_size);\n"
                "\n"
                "\tin_port_length = sizeof(struct cam_isp_in_port_info_v2) +\n"
                "\t\t(in->num_out_res - 1) *\n"
                "\t\tsizeof(struct cam_isp_out_port_info_v2);\n"
                "\n"
                "\t*input_size += in_port_length;\n"
                "\n"
                "\tif (!in_port || ((*input_size) > acquire_hw_info->input_info_size)) {\n",
                "\tif (!in_port ||\n"
                "\t\tacquire_info_size < offsetof(struct cam_isp_acquire_hw_info, data)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Input is not proper\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tdata_len = acquire_info_size -\n"
                "\t\toffsetof(struct cam_isp_acquire_hw_info, data);\n"
                "\tif (acquire_hw_info->input_info_offset >= data_len) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Input is not proper\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tmax_in_bytes = min_t(uint32_t, acquire_hw_info->input_info_size,\n"
                "\t\tdata_len - acquire_hw_info->input_info_offset);\n"
                "\tif (*input_size > max_in_bytes ||\n"
                "\t\tsizeof(struct cam_isp_in_port_info_v2) > (max_in_bytes - *input_size)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Input is not proper\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tin = (struct cam_isp_in_port_info_v2 *)\n"
                "\t\t((uint8_t *)&acquire_hw_info->data +\n"
                "\t\t acquire_hw_info->input_info_offset + *input_size);\n"
                "\n"
                "\tif (!in->num_out_res || in->num_out_res > max_ife_out_res) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Invalid num_out_res %u\", in->num_out_res);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tin_port_length = sizeof(struct cam_isp_in_port_info_v2) +\n"
                "\t\t(in->num_out_res - 1) *\n"
                "\t\tsizeof(struct cam_isp_out_port_info_v2);\n"
                "\n"
                "\tif (in_port_length > (max_in_bytes - *input_size)) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Input is not proper\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\t*input_size += in_port_length;\n"
                "\n"
                "\tif (*input_size > max_in_bytes) {\n",
            ),
            (
                "\tif (in_port->num_valid_vc_dt == 0 ||\n"
                "\t\tin_port->num_valid_vc_dt >= CAM_ISP_VC_DT_CFG) {\n"
                "\t\tif (in->res_type != CAM_ISP_IFE_IN_RES_RD) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid i/p arg invalid vc-dt: %d\",\n"
                "\t\t\t\tin->num_valid_vc_dt);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (in_port->num_valid_vc_dt == 0 ||\n"
                "\t\tin_port->num_valid_vc_dt >= CAM_ISP_VC_DT_CFG) {\n"
                "\t\tif (in->res_type != CAM_ISP_IFE_IN_RES_RD) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid i/p arg invalid vc-dt: %d\",\n"
                "\t\t\t\tin->num_valid_vc_dt);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t\tif (in_port->num_valid_vc_dt >= CAM_ISP_VC_DT_CFG)\n"
                "\t\t\tin_port->num_valid_vc_dt = 0;\n"
                "\t}\n",
            ),
            (
                "static int cam_ife_mgr_acquire_get_unified_structure(\n"
                "\tstruct cam_isp_acquire_hw_info *acquire_hw_info,\n"
                "\tuint32_t offset, uint32_t *input_size,\n"
                "\tstruct cam_isp_in_port_generic_info *in_port)\n"
                "{\n"
                "\tuint32_t major_ver = 0, minor_ver = 0;\n"
                "\n"
                "\tif (acquire_hw_info == NULL || input_size == NULL)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmajor_ver = (acquire_hw_info->common_info_version >> 12) & 0xF;\n"
                "\tminor_ver = (acquire_hw_info->common_info_version) & 0xFFF;\n"
                "\n"
                "\tswitch (major_ver) {\n"
                "\tcase 1:\n"
                "\t\treturn cam_ife_mgr_acquire_get_unified_structure_v0(\n"
                "\t\t\tacquire_hw_info, offset, input_size, in_port);\n"
                "\tcase 2:\n"
                "\t\treturn cam_ife_mgr_acquire_get_unified_structure_v2(\n"
                "\t\t\tacquire_hw_info, offset, input_size, in_port);\n",
                "static int cam_ife_mgr_acquire_get_unified_structure(\n"
                "\tstruct cam_isp_acquire_hw_info *acquire_hw_info,\n"
                "\tuint32_t acquire_info_size,\n"
                "\tuint32_t offset, uint32_t *input_size,\n"
                "\tstruct cam_isp_in_port_generic_info *in_port)\n"
                "{\n"
                "\tuint32_t major_ver = 0, minor_ver = 0;\n"
                "\n"
                "\tif (acquire_hw_info == NULL || input_size == NULL)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmajor_ver = (acquire_hw_info->common_info_version >> 12) & 0xF;\n"
                "\tminor_ver = (acquire_hw_info->common_info_version) & 0xFFF;\n"
                "\n"
                "\tswitch (major_ver) {\n"
                "\tcase 1:\n"
                "\t\treturn cam_ife_mgr_acquire_get_unified_structure_v0(\n"
                "\t\t\tacquire_hw_info, acquire_info_size,\n"
                "\t\t\toffset, input_size, in_port);\n"
                "\tcase 2:\n"
                "\t\treturn cam_ife_mgr_acquire_get_unified_structure_v2(\n"
                "\t\t\tacquire_hw_info, acquire_info_size,\n"
                "\t\t\toffset, input_size, in_port);\n",
            ),
            (
                "\tacquire_hw_info =\n"
                "\t\t(struct cam_isp_acquire_hw_info *)acquire_args->acquire_info;\n"
                "\n"
                "\trc = cam_ife_mgr_check_and_update_fe(ife_ctx, acquire_hw_info,\n",
                "\tacquire_hw_info =\n"
                "\t\t(struct cam_isp_acquire_hw_info *)acquire_args->acquire_info;\n"
                "\tif (!acquire_hw_info ||\n"
                "\t\tacquire_args->acquire_info_size < sizeof(*acquire_hw_info)) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_ctx;\n"
                "\t}\n"
                "\n"
                "\trc = cam_ife_mgr_check_and_update_fe(ife_ctx, acquire_hw_info,\n",
            ),
            (
                "\t\trc = cam_ife_mgr_acquire_get_unified_structure(acquire_hw_info,\n"
                "\t\t\ti, &input_size, &in_port[i]);\n",
                "\t\trc = cam_ife_mgr_acquire_get_unified_structure(acquire_hw_info,\n"
                "\t\t\tacquire_args->acquire_info_size, i, &input_size, &in_port[i]);\n",
            ),
            (
                "\t\tif (!IS_ERR(in_port)) {\n"
                "\t\t\tif (in_port->num_out_res > max_ife_out_res) {\n",
                "\t\tif (!IS_ERR(in_port)) {\n"
                "\t\t\tif (!in_port->num_out_res ||\n"
                "\t\t\t\tin_port->num_out_res > max_ife_out_res) {\n",
            ),
            (
                "\tcam_ife_hw_mgr_release_hw_for_ctx(ife_ctx);\n"
                "\tcam_cdm_release(ife_ctx->cdm_handle);\n",
                "\tcam_ife_hw_mgr_release_hw_for_ctx(ife_ctx);\n"
                "\tif (ife_ctx->cdm_handle)\n"
                "\t\tcam_cdm_release(ife_ctx->cdm_handle);\n",
            ),
            (
                "\t\t\tfor (i = 0; i < bw_config->num_paths; i++) {\n"
                "\t\t\t\tif (bw_config->axi_path[i].usage_data ==\n"
                "\t\t\t\t\tCAM_ISP_USAGE_LEFT_PX) {\n"
                "\t\t\t\t\tmemcpy(&isp_vote->axi_path[j],\n",
                "\t\t\tfor (i = 0; i < bw_config->num_paths && j < ARRAY_SIZE(isp_vote->axi_path); i++) {\n"
                "\t\t\t\tif (bw_config->axi_path[i].usage_data ==\n"
                "\t\t\t\t\tCAM_ISP_USAGE_LEFT_PX) {\n"
                "\t\t\t\t\tmemcpy(&isp_vote->axi_path[j],\n",
            ),
            (
                "\t\t\tfor (i = 0; i < bw_config->num_paths; i++) {\n"
                "\t\t\t\tif (bw_config->axi_path[i].usage_data ==\n"
                "\t\t\t\t\tCAM_ISP_USAGE_RIGHT_PX) {\n"
                "\t\t\t\t\tmemcpy(&isp_vote->axi_path[j],\n",
                "\t\t\tfor (i = 0; i < bw_config->num_paths && j < ARRAY_SIZE(isp_vote->axi_path); i++) {\n"
                "\t\t\t\tif (bw_config->axi_path[i].usage_data ==\n"
                "\t\t\t\t\tCAM_ISP_USAGE_RIGHT_PX) {\n"
                "\t\t\t\t\tmemcpy(&isp_vote->axi_path[j],\n",
            ),
            (
                "\t\tfor (i = 0; i < bw_config->num_paths; i++) {\n"
                "\t\t\tif ((bw_config->axi_path[i].usage_data ==\n"
                "\t\t\t\tCAM_ISP_USAGE_RDI) &&\n",
                "\t\tfor (i = 0; i < bw_config->num_paths && j < ARRAY_SIZE(isp_vote->axi_path); i++) {\n"
                "\t\t\tif ((bw_config->axi_path[i].usage_data ==\n"
                "\t\t\t\tCAM_ISP_USAGE_RDI) &&\n",
            ),
            (
                "\tif (cfg->num_hw_update_entries > 0) {\n"
                "\t\tcdm_cmd = ctx->cdm_cmd;\n",
                "\tif (cfg->num_hw_update_entries > CAM_ISP_CTX_CFG_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (cfg->num_hw_update_entries > 0) {\n"
                "\t\tcdm_cmd = ctx->cdm_cmd;\n",
            ),
            (
                "\t/* stop rest of the CIDs  */\n"
                "\tfor (i = 0; i < ctx->num_base; i++) {\n"
                "\t\tif (i == master_base_idx)\n"
                "\t\t\tcontinue;\n",
                "\t/* stop rest of the CIDs  */\n"
                "\tfor (i = 0; i < ctx->num_base; i++) {\n"
                "\t\tif (ctx->base[i].idx == master_base_idx)\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "\t/* Stop rest of the CSID paths  */\n"
                "\tfor (i = 0; i < ctx->num_base; i++) {\n"
                "\t\tif (i == master_base_idx)\n"
                "\t\t\tcontinue;\n",
                "\t/* Stop rest of the CSID paths  */\n"
                "\tfor (i = 0; i < ctx->num_base; i++) {\n"
                "\t\tif (ctx->base[i].idx == master_base_idx)\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\t\"SAFE SCM call failed:Check TZ/HYP dependency\");\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto deinit_hw;\n"
                "\t\t}\n",
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\t\"SAFE SCM call failed:Check TZ/HYP dependency\");\n"
                "\t\t\tatomic_dec_if_positive(&g_ife_hw_mgr.active_ctx_cnt);\n"
                "\t\t\tmutex_unlock(&g_ife_hw_mgr.ctx_mutex);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto deinit_hw;\n"
                "\t\t}\n",
            ),
            (
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\"Config HW failed, start_only=%d, rc=%d\",\n"
                "\t\t\tstart_isp->start_only, rc);\n"
                "\t\tgoto cdm_streamoff;\n"
                "\t}\n",
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\"Config HW failed, start_only=%d, rc=%d\",\n"
                "\t\t\tstart_isp->start_only, rc);\n"
                "\t\tif (start_isp->start_only)\n"
                "\t\t\tgoto tasklet_stop;\n"
                "\t\tgoto cdm_streamoff;\n"
                "\t}\n",
            ),
            (
                "safe_disable:\n"
                "\tcam_ife_notify_safe_lut_scm(CAM_IFE_SAFE_DISABLE);\n",
                "safe_disable:\n"
                "\tmutex_lock(&g_ife_hw_mgr.ctx_mutex);\n"
                "\tif (atomic_dec_if_positive(&g_ife_hw_mgr.active_ctx_cnt) == 0)\n"
                "\t\tcam_ife_notify_safe_lut_scm(CAM_IFE_SAFE_DISABLE);\n"
                "\tmutex_unlock(&g_ife_hw_mgr.ctx_mutex);\n",
            ),
            (
                "\t\t\t\t\tCAM_ISP_HW_CMD_FE_UPDATE_BUS_RD,\n"
                "\t\t\t\t\t&fe_upd_args,\n"
                "\t\t\t\t\tsizeof(\n"
                "\t\t\t\t\tstruct cam_fe_config));\n",
                "\t\t\t\t\tCAM_ISP_HW_CMD_FE_UPDATE_BUS_RD,\n"
                "\t\t\t\t\t&fe_upd_args,\n"
                "\t\t\t\t\tsizeof(\n"
                "\t\t\t\t\tstruct cam_vfe_fe_update_args));\n",
            ),
            (
                "\t\tbw_config_size = sizeof(struct cam_isp_bw_config) + ((bw_config_u->num_rdi-1)*\n"
                "\t\t\t\t\tsizeof(struct cam_isp_bw_vote));\n"
                "\n"
                "\t\trc = cam_common_mem_kdup((void **)&bw_config, bw_config_u, bw_config_size);\n",
                "\t\tbw_config_size = sizeof(struct cam_isp_bw_config) + ((bw_config_u->num_rdi-1)*\n"
                "\t\t\t\t\tsizeof(struct cam_isp_bw_vote));\n"
                "\t\tif (blob_size < bw_config_size) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid blob size %u expected %zu\",\n"
                "\t\t\t\tblob_size, bw_config_size);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_common_mem_kdup((void **)&bw_config, bw_config_u, bw_config_size);\n",
            ),
            (
                "\t\tmemcpy(&prepare_hw_data->bw_config[bw_config->usage_type],\n"
                "\t\t\tbw_config, sizeof(prepare_hw_data->bw_config[0]));\n",
                "\t\tmemset(&prepare_hw_data->bw_config[bw_config->usage_type], 0,\n"
                "\t\t\tsizeof(prepare_hw_data->bw_config[0]));\n"
                "\t\tmemcpy(&prepare_hw_data->bw_config[bw_config->usage_type],\n"
                "\t\t\tbw_config, min_t(size_t, bw_config_size,\n"
                "\t\t\tsizeof(prepare_hw_data->bw_config[0])));\n",
            ),
            (
                "\t\tbw_config_size = sizeof(struct cam_isp_bw_config_v2) + ((bw_config_u->num_paths-1)*\n"
                "\t\t\t\t\tsizeof(struct cam_axi_per_path_bw_vote));\n"
                "\n"
                "\t\trc = cam_common_mem_kdup((void **)&bw_config, bw_config_u, bw_config_size);\n",
                "\t\tbw_config_size = sizeof(struct cam_isp_bw_config_v2) + ((bw_config_u->num_paths-1)*\n"
                "\t\t\t\t\tsizeof(struct cam_axi_per_path_bw_vote));\n"
                "\t\tif (blob_size < bw_config_size) {\n"
                "\t\t\tCAM_ERR(CAM_ISP, \"Invalid blob size %u expected %zu\",\n"
                "\t\t\t\tblob_size, bw_config_size);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_common_mem_kdup((void **)&bw_config, bw_config_u, bw_config_size);\n",
            ),
            (
                "\t\tCAM_ERR(CAM_ISP, \"Failed to configure frame header\");\n"
                "\t\tgoto end;\n",
                "\t\tCAM_ERR(CAM_ISP, \"Failed to configure frame header\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n",
            ),
            (
                "\t\tprepare_hw_data->num_reg_dump_buf = prepare->num_reg_dump_buf;\n"
                "\t\tif ((prepare_hw_data->num_reg_dump_buf) &&\n"
                "\t\t\t(prepare_hw_data->num_reg_dump_buf <\n"
                "\t\t\tCAM_REG_DUMP_MAX_BUF_ENTRIES)) {\n"
                "\t\t\tmemcpy(prepare_hw_data->reg_dump_buf_desc,\n"
                "\t\t\t\tprepare->reg_dump_buf_desc,\n"
                "\t\t\t\tsizeof(struct cam_cmd_buf_desc) *\n"
                "\t\t\t\tprepare_hw_data->num_reg_dump_buf);\n"
                "\t\t}\n",
                "\t\tif ((prepare->num_reg_dump_buf) &&\n"
                "\t\t\t(prepare->num_reg_dump_buf <=\n"
                "\t\t\tCAM_REG_DUMP_MAX_BUF_ENTRIES)) {\n"
                "\t\t\tprepare_hw_data->num_reg_dump_buf =\n"
                "\t\t\t\tprepare->num_reg_dump_buf;\n"
                "\t\t\tmemcpy(prepare_hw_data->reg_dump_buf_desc,\n"
                "\t\t\t\tprepare->reg_dump_buf_desc,\n"
                "\t\t\t\tsizeof(struct cam_cmd_buf_desc) *\n"
                "\t\t\t\tprepare_hw_data->num_reg_dump_buf);\n"
                "\t\t} else {\n"
                "\t\t\tprepare_hw_data->num_reg_dump_buf = 0;\n"
                "\t\t}\n",
            ),
            (
                "\t/* add go_cmd for offline context */\n"
                "\tif (prepare->num_out_map_entries && prepare->num_in_map_entries &&\n"
                "\t\tctx->is_offline) {\n"
                "\t\trc = cam_isp_add_go_cmd(prepare, &ctx->res_list_ife_in_rd,\n"
                "\t\t\tctx->base[i].idx, &kmd_buf);\n"
                "\t\tif (rc)\n"
                "\t\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\t\"Add GO_CMD faled i: %d, idx: %d, rc: %d\",\n"
                "\t\t\t\ti, ctx->base[i].idx, rc);\n"
                "\t}\n",
                "\t/* add go_cmd for offline context */\n"
                "\tif (prepare->num_out_map_entries && prepare->num_in_map_entries &&\n"
                "\t\tctx->is_offline) {\n"
                "\t\tfor (i = 0; i < ctx->num_base; i++) {\n"
                "\t\t\trc = cam_isp_add_go_cmd(prepare,\n"
                "\t\t\t\t&ctx->res_list_ife_in_rd,\n"
                "\t\t\t\tctx->base[i].idx, &kmd_buf);\n"
                "\t\t\tif (!rc)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tCAM_ERR(CAM_ISP,\n"
                "\t\t\t\t\"Add GO_CMD faled i: %d, idx: %d, rc: %d\",\n"
                "\t\t\t\ti, ctx->base[i].idx, rc);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tio_cfg = (struct cam_buf_io_cfg *)((uint32_t *)&packet->payload +\n"
                "\t\tpacket->io_configs_offset / 4);\n",
                "\tif (!packet)\n"
                "\t\treturn;\n"
                "\n"
                "\tio_cfg = (struct cam_buf_io_cfg *)((uint32_t *)&packet->payload +\n"
                "\t\tpacket->io_configs_offset / 4);\n",
            ),
            (
                "\tpacket  = hw_cmd_args->u.pf_args.pf_data.packet;\n"
                "\tctx_found = hw_cmd_args->u.pf_args.ctx_found;\n"
                "\tresource_type = hw_cmd_args->u.pf_args.resource_type;\n"
                "\n"
                "\tif ((*ctx_found) && (*resource_type))\n",
                "\tpacket  = hw_cmd_args->u.pf_args.pf_data.packet;\n"
                "\tctx_found = hw_cmd_args->u.pf_args.ctx_found;\n"
                "\tresource_type = hw_cmd_args->u.pf_args.resource_type;\n"
                "\tif (!ctx || !packet || !ctx_found || !resource_type)\n"
                "\t\treturn;\n"
                "\n"
                "\tif ((*ctx_found) && (*resource_type))\n",
            ),
            (
                "\tstruct cam_ife_hw_mgr_ctx *ctx = (struct cam_ife_hw_mgr_ctx *)\n"
                "\t\thw_cmd_args->ctxt_to_hw_map;\n"
                "\tstruct cam_isp_hw_cmd_args *isp_hw_cmd_args = NULL;\n"
                "\tstruct cam_packet          *packet;\n"
                "\tunsigned long rem_jiffies = 0;\n"
                "\n"
                "\tif (!hw_mgr_priv || !cmd_args) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Invalid arguments\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tstruct cam_ife_hw_mgr_ctx *ctx;\n"
                "\tstruct cam_isp_hw_cmd_args *isp_hw_cmd_args = NULL;\n"
                "\tstruct cam_packet          *packet;\n"
                "\tunsigned long rem_jiffies = 0;\n"
                "\n"
                "\tif (!hw_mgr_priv || !cmd_args) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"Invalid arguments\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tctx = (struct cam_ife_hw_mgr_ctx *)hw_cmd_args->ctxt_to_hw_map;\n",
            ),
            (
                "\tstruct cam_ife_hw_mgr_ctx *ife_ctx = (struct cam_ife_hw_mgr_ctx *)\n"
                "\t\t\t\t\t\tdump_args->ctxt_to_hw_map;\n"
                "\tint i;\n"
                "\tint rc = 0;\n"
                "\n"
                "\t/* for some targets, information about the IFE registers to be dumped\n"
                "\t * is already submitted with the hw manager. In this case, we\n"
                "\t * can dump just the related registers and skip going to core files.\n"
                "\t */\n"
                "\tif (ife_ctx->num_reg_dump_buf) {\n"
                "\t\tcam_ife_mgr_user_dump_hw(ife_ctx, dump_args);\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tstruct cam_ife_hw_mgr_ctx *ife_ctx;\n"
                "\tint i;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!dump_args || !dump_args->ctxt_to_hw_map)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tife_ctx = (struct cam_ife_hw_mgr_ctx *)dump_args->ctxt_to_hw_map;\n"
                "\n"
                "\t/* for some targets, information about the IFE registers to be dumped\n"
                "\t * is already submitted with the hw manager. In this case, we\n"
                "\t * can dump just the related registers and skip going to core files.\n"
                "\t */\n"
                "\tif (ife_ctx->num_reg_dump_buf) {\n"
                "\t\trc = cam_ife_mgr_user_dump_hw(ife_ctx, dump_args);\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "\thw_mgr_res = list_first_entry(&ife_ctx->res_list_ife_csid,\n"
                "\t\tstruct cam_isp_hw_mgr_res, list);\n",
                "\tif (list_empty(&ife_ctx->res_list_ife_csid))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\thw_mgr_res = list_first_entry(&ife_ctx->res_list_ife_csid,\n"
                "\t\tstruct cam_isp_hw_mgr_res, list);\n",
            ),
            (
                "\tuint32_t error_type = recovery_data->error_type;\n"
                "\tstruct cam_ife_hw_mgr_ctx        *ctx = NULL;\n",
                "\tuint32_t error_type;\n"
                "\tstruct cam_ife_hw_mgr_ctx        *ctx = NULL;\n"
                "\n"
                "\tif (!ife_hw_mgr || !recovery_data)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (recovery_data->no_of_context > CAM_IFE_CTX_MAX)\n"
                "\t\trecovery_data->no_of_context = CAM_IFE_CTX_MAX;\n"
                "\terror_type = recovery_data->error_type;\n",
            ),
            (
                "\trecovery_data = kmemdup(ife_mgr_recovery_data,\n"
                "\t\tsizeof(struct cam_ife_hw_event_recovery_data), GFP_ATOMIC);\n",
                "\tif (!ife_mgr_recovery_data || !ife_mgr_recovery_data->affected_ctx[0])\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trecovery_data = kmemdup(ife_mgr_recovery_data,\n"
                "\t\tsizeof(struct cam_ife_hw_event_recovery_data), GFP_ATOMIC);\n",
            ),
            (
                "\tfor (i = 0; i < max_idx; i++) {\n"
                "\t\tif (affected_core[ife_hwr_mgr_ctx->base[i].idx])\n",
                "\tfor (i = 0; i < max_idx; i++) {\n"
                "\t\tif (ife_hwr_mgr_ctx->base[i].idx >= CAM_IFE_HW_NUM_MAX)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (affected_core[ife_hwr_mgr_ctx->base[i].idx])\n",
            ),
            (
                "\tif (!recovery_data) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"recovery_data parameter is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trecovery_data->no_of_context = 0;\n"
                "\taffected_core[curr_core_idx] = 1;\n",
                "\tif (!recovery_data || curr_core_idx >= CAM_IFE_HW_NUM_MAX) {\n"
                "\t\tCAM_ERR(CAM_ISP, \"recovery_data parameter is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trecovery_data->no_of_context = 0;\n"
                "\taffected_core[curr_core_idx] = 1;\n",
            ),
            (
                "\tif (event_info->res_type == CAM_ISP_RESOURCE_VFE_OUT) {\n"
                "\t\tout_port_id = event_info->res_id & 0xFF;\n"
                "\t\thw_mgr_res =\n"
                "\t\t\t&ife_hw_mgr_ctx->res_list_ife_out[out_port_id];\n",
                "\tif (event_info->res_type == CAM_ISP_RESOURCE_VFE_OUT) {\n"
                "\t\tout_port_id = event_info->res_id & 0xFF;\n"
                "\t\tif (out_port_id >= max_ife_out_res)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\thw_mgr_res =\n"
                "\t\t\t&ife_hw_mgr_ctx->res_list_ife_out[out_port_id];\n",
            ),
            (
                "\t\t\tCAM_ERR_RATE_LIMIT(CAM_ISP,\n"
                "\t\t\t\t\"VFE%d src_clk_rate dump failed\");\n",
                "\t\t\tCAM_ERR_RATE_LIMIT(CAM_ISP,\n"
                "\t\t\t\t\"VFE%d src_clk_rate dump failed\",\n"
                "\t\t\t\tevent_info->hw_idx);\n",
            ),
            (
                "\tstruct cam_isp_hw_reg_update_event_data  rup_event_data;\n"
                "\n"
                "\tife_hwr_irq_rup_cb =\n"
                "\t\tife_hw_mgr_ctx->common.event_cb[CAM_ISP_HW_EVENT_REG_UPDATE];\n",
                "\tstruct cam_isp_hw_reg_update_event_data  rup_event_data = {0};\n"
                "\n"
                "\tife_hwr_irq_rup_cb =\n"
                "\t\tife_hw_mgr_ctx->common.event_cb[CAM_ISP_HW_EVENT_REG_UPDATE];\n"
                "\tif (!ife_hwr_irq_rup_cb)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tstruct cam_isp_hw_epoch_event_data    epoch_done_event_data;\n"
                "\n"
                "\tife_hw_irq_epoch_cb =\n"
                "\t\tife_hw_mgr_ctx->common.event_cb[CAM_ISP_HW_EVENT_EPOCH];\n",
                "\tstruct cam_isp_hw_epoch_event_data    epoch_done_event_data = {0};\n"
                "\n"
                "\tife_hw_irq_epoch_cb =\n"
                "\t\tife_hw_mgr_ctx->common.event_cb[CAM_ISP_HW_EVENT_EPOCH];\n"
                "\tif (!ife_hw_irq_epoch_cb)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tife_hw_irq_sof_cb =\n"
                "\t\tife_hw_mgr_ctx->common.event_cb[CAM_ISP_HW_EVENT_SOF];\n",
                "\tife_hw_irq_sof_cb =\n"
                "\t\tife_hw_mgr_ctx->common.event_cb[CAM_ISP_HW_EVENT_SOF];\n"
                "\tif (!ife_hw_irq_sof_cb)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tstruct cam_isp_hw_eof_event_data      eof_done_event_data;\n"
                "\n"
                "\tife_hw_irq_eof_cb =\n"
                "\t\tife_hw_mgr_ctx->common.event_cb[CAM_ISP_HW_EVENT_EOF];\n",
                "\tstruct cam_isp_hw_eof_event_data      eof_done_event_data = {0};\n"
                "\n"
                "\tife_hw_irq_eof_cb =\n"
                "\t\tife_hw_mgr_ctx->common.event_cb[CAM_ISP_HW_EVENT_EOF];\n"
                "\tif (!ife_hw_irq_eof_cb)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tdbgfileptr = debugfs_create_dir(\"camera_ife\", NULL);\n"
                "\tif (!dbgfileptr) {\n"
                "\t\tCAM_ERR(CAM_ISP,\"DebugFS could not create directory!\");\n"
                "\t\trc = -ENOENT;\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tdbgfileptr = debugfs_create_dir(\"camera_ife\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(dbgfileptr)) {\n"
                "\t\tif (IS_ERR(dbgfileptr) && PTR_ERR(dbgfileptr) == -ENODEV)\n"
                "\t\t\tCAM_WARN(CAM_ISP, \"DebugFS not enabled in kernel!\");\n"
                "\t\telse\n"
                "\t\t\trc = dbgfileptr ? PTR_ERR(dbgfileptr) : -ENOENT;\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "\tmemset(&g_ife_hw_mgr, 0, sizeof(g_ife_hw_mgr));\n",
                "\tif (!hw_mgr_intf)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmemset(&g_ife_hw_mgr, 0, sizeof(g_ife_hw_mgr));\n",
            ),
            (
                "\t\t\tif (j == 0) {\n"
                "\t\t\t\tife_device->hw_ops.process_cmd(\n",
                "\t\t\tif (j == 0 && ife_device->hw_ops.process_cmd) {\n"
                "\t\t\t\tife_device->hw_ops.process_cmd(\n",
            ),
            (
                "\tmax_ife_out_res = g_ife_hw_mgr.max_vfe_out_res_type & 0xFF;\n",
                "\tmax_ife_out_res = g_ife_hw_mgr.max_vfe_out_res_type & 0xFF;\n"
                "\tif (!max_ife_out_res)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\t\tctx_pool->res_list_ife_out = kzalloc((max_ife_out_res *\n"
                "\t\t\tsizeof(struct cam_isp_hw_mgr_res)), GFP_KERNEL);\n",
                "\t\tctx_pool->res_list_ife_out = kcalloc(max_ife_out_res,\n"
                "\t\t\tsizeof(struct cam_isp_hw_mgr_res), GFP_KERNEL);\n",
            ),
            (
                "\t\tcam_tasklet_init(&g_ife_hw_mgr.mgr_common.tasklet_pool[i],\n"
                "\t\t\t&g_ife_hw_mgr.ctx_pool[i], i);\n",
                "\t\trc = cam_tasklet_init(&g_ife_hw_mgr.mgr_common.tasklet_pool[i],\n"
                "\t\t\t&g_ife_hw_mgr.ctx_pool[i], i);\n"
                "\t\tif (rc)\n"
                "\t\t\tgoto end;\n",
            ),
        ],
    )
