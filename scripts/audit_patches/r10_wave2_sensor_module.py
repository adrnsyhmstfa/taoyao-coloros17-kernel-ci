"""Round 10 Wave 2 deep semantic audit fixes: techpack/camera/drivers/cam_sensor_module.

Covers all 27 compiled sources (27 modified / 0 clean) under
techpack/camera/drivers/cam_sensor_module/:
  1.  cam_actuator/cam_actuator_soc.c
  2.  cam_actuator/cam_actuator_dev.c
  3.  cam_actuator/cam_actuator_core.c
  4.  cam_cci/cam_cci_soc.c
  5.  cam_cci/cam_cci_dev.c
  6.  cam_cci/cam_cci_core.c
  7.  cam_csiphy/cam_csiphy_dev.c
  8.  cam_csiphy/cam_csiphy_soc.c
  9.  cam_csiphy/cam_csiphy_core.c
  10. cam_eeprom/cam_eeprom_soc.c
  11. cam_eeprom/cam_eeprom_dev.c
  12. cam_eeprom/cam_eeprom_core.c
  13. cam_flash/cam_flash_soc.c
  14. cam_flash/cam_flash_dev.c
  15. cam_flash/cam_flash_core.c
  16. cam_ois/cam_ois_soc.c
  17. cam_ois/cam_ois_dev.c
  18. cam_ois/cam_ois_core.c
  19. cam_res_mgr/cam_res_mgr.c
  20. cam_sensor/cam_sensor_soc.c
  21. cam_sensor/cam_sensor_dev.c
  22. cam_sensor/cam_sensor_core.c
  23. cam_sensor_io/cam_sensor_cci_i2c.c
  24. cam_sensor_io/cam_sensor_io.c
  25. cam_sensor_io/cam_sensor_qup_i2c.c
  26. cam_sensor_io/cam_sensor_spi.c
  27. cam_sensor_utils/cam_sensor_util.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 10 Wave 2 camera sensor module audit fixes."""
    # =========================================================================
    # 1. techpack/camera/drivers/cam_sensor_module/cam_actuator/cam_actuator_soc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_actuator/cam_actuator_soc.c",
        "/* COS17_R10_W2_CAM_ACTUATOR_SOC_FIX */",
        "cam_actuator_soc.c guard and put of_get_parent reference",
        [
            (
                "\t\tof_parent = of_get_parent(of_node);\n"
                "\t\tif (of_property_read_u32(of_parent, \"cell-index\",\n"
                "\t\t\t\t&a_ctrl->cci_num) < 0)\n"
                "\t\t\t/* Set default master 0 */\n"
                "\t\t\ta_ctrl->cci_num = CCI_DEVICE_0;\n",
                "\t\tof_parent = of_get_parent(of_node); /* COS17_R10_W2_CAM_ACTUATOR_SOC_FIX */\n"
                "\t\tif (!of_parent || of_property_read_u32(of_parent, \"cell-index\",\n"
                "\t\t\t\t&a_ctrl->cci_num) < 0)\n"
                "\t\t\t/* Set default master 0 */\n"
                "\t\t\ta_ctrl->cci_num = CCI_DEVICE_0;\n"
                "\t\tof_node_put(of_parent);\n",
            ),
        ],
    )

    # =========================================================================
    # 2. techpack/camera/drivers/cam_sensor_module/cam_actuator/cam_actuator_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_actuator/cam_actuator_dev.c",
        "/* COS17_R10_W2_CAM_ACTUATOR_DEV_FIX */",
        "cam_actuator_dev.c delete pending i2c requests, free gpio_num_info, and unwind platform driver on init error",
        [
            (
                "\tsoc_private =\n"
                "\t\t(struct cam_actuator_soc_private *)a_ctrl->soc_info.soc_private;\n"
                "\tpower_info = &soc_private->power_info;\n"
                "\n"
                "\tkfree(a_ctrl->io_master_info.cci_client);\n"
                "\ta_ctrl->io_master_info.cci_client = NULL;\n"
                "\tkfree(a_ctrl->soc_info.soc_private);\n"
                "\ta_ctrl->soc_info.soc_private = NULL;\n"
                "\tkfree(a_ctrl->i2c_data.per_frame);\n"
                "\ta_ctrl->i2c_data.per_frame = NULL;\n",
                "\t/* COS17_R10_W2_CAM_ACTUATOR_DEV_FIX */\n"
                "\tif (a_ctrl->i2c_data.init_settings.is_settings_valid == 1)\n"
                "\t\tdelete_request(&a_ctrl->i2c_data.init_settings);\n"
                "\tif (a_ctrl->i2c_data.per_frame) {\n"
                "\t\tint i;\n"
                "\n"
                "\t\tfor (i = 0; i < MAX_PER_FRAME_ARRAY; i++) {\n"
                "\t\t\tif (a_ctrl->i2c_data.per_frame[i].is_settings_valid == 1)\n"
                "\t\t\t\tdelete_request(&a_ctrl->i2c_data.per_frame[i]);\n"
                "\t\t}\n"
                "\t}\n"
                "\tsoc_private =\n"
                "\t\t(struct cam_actuator_soc_private *)a_ctrl->soc_info.soc_private;\n"
                "\tif (soc_private) {\n"
                "\t\tpower_info = &soc_private->power_info;\n"
                "\t\tkfree(power_info->gpio_num_info);\n"
                "\t\tpower_info->gpio_num_info = NULL;\n"
                "\t}\n"
                "\n"
                "\tkfree(a_ctrl->io_master_info.cci_client);\n"
                "\ta_ctrl->io_master_info.cci_client = NULL;\n"
                "\tkfree(a_ctrl->soc_info.soc_private);\n"
                "\ta_ctrl->soc_info.soc_private = NULL;\n"
                "\tkfree(a_ctrl->i2c_data.per_frame);\n"
                "\ta_ctrl->i2c_data.per_frame = NULL;\n",
            ),
            (
                "\tsoc_private =\n"
                "\t\t(struct cam_actuator_soc_private *)a_ctrl->soc_info.soc_private;\n"
                "\tpower_info = &soc_private->power_info;\n"
                "\n"
                "\t/*Free Allocated Mem */\n"
                "\tkfree(a_ctrl->i2c_data.per_frame); /* COS17_R2_CAM_ACTUATOR_SOC_PRIV_FIX */\n",
                "\tif (a_ctrl->i2c_data.init_settings.is_settings_valid == 1)\n"
                "\t\tdelete_request(&a_ctrl->i2c_data.init_settings);\n"
                "\tif (a_ctrl->i2c_data.per_frame) {\n"
                "\t\tint i;\n"
                "\n"
                "\t\tfor (i = 0; i < MAX_PER_FRAME_ARRAY; i++) {\n"
                "\t\t\tif (a_ctrl->i2c_data.per_frame[i].is_settings_valid == 1)\n"
                "\t\t\t\tdelete_request(&a_ctrl->i2c_data.per_frame[i]);\n"
                "\t\t}\n"
                "\t}\n"
                "\tsoc_private =\n"
                "\t\t(struct cam_actuator_soc_private *)a_ctrl->soc_info.soc_private;\n"
                "\tif (soc_private) {\n"
                "\t\tpower_info = &soc_private->power_info;\n"
                "\t\tkfree(power_info->gpio_num_info);\n"
                "\t\tpower_info->gpio_num_info = NULL;\n"
                "\t}\n"
                "\n"
                "\t/*Free Allocated Mem */\n"
                "\tkfree(a_ctrl->i2c_data.per_frame); /* COS17_R2_CAM_ACTUATOR_SOC_PRIV_FIX */\n",
            ),
            (
                "\trc = i2c_add_driver(&cam_actuator_driver_i2c);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_ACTUATOR, \"i2c_add_driver failed rc = %d\", rc);\n"
                "\n"
                "\treturn rc;\n",
                "\trc = i2c_add_driver(&cam_actuator_driver_i2c);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_ACTUATOR, \"i2c_add_driver failed rc = %d\", rc);\n"
                "\t\tplatform_driver_unregister(&cam_actuator_platform_driver);\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 3. techpack/camera/drivers/cam_sensor_module/cam_actuator/cam_actuator_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_actuator/cam_actuator_core.c",
        "/* COS17_R10_W2_CAM_ACTUATOR_CORE_FIX */",
        "cam_actuator_core.c preserve errors, check num_cmd_buf, free requests on failure, and destroy handle on copy_to_user error",
        [
            (
                "\tlist_for_each_entry(i2c_list,\n"
                "\t\t&(i2c_set->list_head), list) {\n"
                "\t\trc = cam_actuator_i2c_modes_util(\n"
                "\t\t\t&(a_ctrl->io_master_info),\n"
                "\t\t\ti2c_list);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Failed to apply settings: %d\",\n"
                "\t\t\t\trc);\n"
                "\t\t} else {\n"
                "\t\t\tCAM_DBG(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Success:request ID: %d\",\n"
                "\t\t\t\ti2c_set->request_id);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n",
                "\tlist_for_each_entry(i2c_list, /* COS17_R10_W2_CAM_ACTUATOR_CORE_FIX */\n"
                "\t\t&(i2c_set->list_head), list) {\n"
                "\t\trc = cam_actuator_i2c_modes_util(\n"
                "\t\t\t&(a_ctrl->io_master_info),\n"
                "\t\t\ti2c_list);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Failed to apply settings: %d\",\n"
                "\t\t\t\trc);\n"
                "\t\t\treturn rc;\n"
                "\t\t} else {\n"
                "\t\t\tCAM_DBG(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Success:request ID: %d\",\n"
                "\t\t\t\ti2c_set->request_id);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\t\tif (a_ctrl->cam_act_state == CAM_ACTUATOR_ACQUIRE) {\n"
                "\t\t\trc = cam_actuator_power_up(a_ctrl);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\t\" Actuator Power up failed\");\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t}\n"
                "\t\t\ta_ctrl->cam_act_state = CAM_ACTUATOR_CONFIG;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_actuator_apply_settings(a_ctrl,\n"
                "\t\t\t&a_ctrl->i2c_data.init_settings);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR, \"Cannot apply Init settings\");\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tif (a_ctrl->cam_act_state == CAM_ACTUATOR_ACQUIRE) {\n"
                "\t\t\trc = cam_actuator_power_up(a_ctrl);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\t\" Actuator Power up failed\");\n"
                "\t\t\t\tdelete_request(&a_ctrl->i2c_data.init_settings);\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t}\n"
                "\t\t\ta_ctrl->cam_act_state = CAM_ACTUATOR_CONFIG;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_actuator_apply_settings(a_ctrl,\n"
                "\t\t\t&a_ctrl->i2c_data.init_settings);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR, \"Cannot apply Init settings\");\n"
                "\t\t\tdelete_request(&a_ctrl->i2c_data.init_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "\t\ti2c_reg_settings->is_settings_valid = 1;\n"
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += csl_packet->cmd_buf_offset / sizeof(uint32_t);\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_sensor_i2c_command_parser(\n"
                "\t\t\t&a_ctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings,\n"
                "\t\t\tcmd_desc, 1, NULL);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Auto move lens parsing failed: %d\", rc);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\trc = cam_actuator_update_req_mgr(a_ctrl, csl_packet);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Failed in adding request to request manager\");\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR, \"No cmd buf for auto move lens\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\ti2c_reg_settings->is_settings_valid = 1;\n"
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += csl_packet->cmd_buf_offset / sizeof(uint32_t);\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_sensor_i2c_command_parser(\n"
                "\t\t\t&a_ctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings,\n"
                "\t\t\tcmd_desc, 1, NULL);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Auto move lens parsing failed: %d\", rc);\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\trc = cam_actuator_update_req_mgr(a_ctrl, csl_packet);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Failed in adding request to request manager\");\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "\t\ti2c_reg_settings->is_settings_valid = 1;\n"
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += csl_packet->cmd_buf_offset / sizeof(uint32_t);\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_sensor_i2c_command_parser(\n"
                "\t\t\t&a_ctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings,\n"
                "\t\t\tcmd_desc, 1, NULL);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Manual move lens parsing failed: %d\", rc);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_actuator_update_req_mgr(a_ctrl, csl_packet);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Failed in adding request to request manager\");\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR, \"No cmd buf for manual move lens\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\ti2c_reg_settings->is_settings_valid = 1;\n"
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += csl_packet->cmd_buf_offset / sizeof(uint32_t);\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_sensor_i2c_command_parser(\n"
                "\t\t\t&a_ctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings,\n"
                "\t\t\tcmd_desc, 1, NULL);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Manual move lens parsing failed: %d\", rc);\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_actuator_update_req_mgr(a_ctrl, csl_packet);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"Failed in adding request to request manager\");\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += (csl_packet->cmd_buf_offset / sizeof(uint32_t));\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\ti2c_read_settings.is_settings_valid = 1;\n"
                "\t\ti2c_read_settings.request_id = 0;\n"
                "\t\trc = cam_sensor_i2c_command_parser(&a_ctrl->io_master_info,\n"
                "\t\t\t&i2c_read_settings,\n"
                "\t\t\tcmd_desc, 1, io_cfg);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"actuator read pkt parsing failed: %d\", rc);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR, \"No cmd buf for actuator read\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += (csl_packet->cmd_buf_offset / sizeof(uint32_t));\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\ti2c_read_settings.is_settings_valid = 1;\n"
                "\t\ti2c_read_settings.request_id = 0;\n"
                "\t\trc = cam_sensor_i2c_command_parser(&a_ctrl->io_master_info,\n"
                "\t\t\t&i2c_read_settings,\n"
                "\t\t\tcmd_desc, 1, io_cfg);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\"actuator read pkt parsing failed: %d\", rc);\n"
                "\t\t\tdelete_request(&i2c_read_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (copy_to_user(u64_to_user_ptr(cmd->handle),\n"
                "\t\t\t&actuator_acq_dev,\n"
                "\t\t\tsizeof(struct cam_sensor_acquire_dev))) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR, \"Failed Copy to User\");\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
                "\t\tif (copy_to_user(u64_to_user_ptr(cmd->handle),\n"
                "\t\t\t&actuator_acq_dev,\n"
                "\t\t\tsizeof(struct cam_sensor_acquire_dev))) {\n"
                "\t\t\tCAM_ERR(CAM_ACTUATOR, \"Failed Copy to User\");\n"
                "\t\t\tcam_destroy_device_hdl(actuator_acq_dev.device_handle);\n"
                "\t\t\ta_ctrl->bridge_intf.device_hdl = -1;\n"
                "\t\t\ta_ctrl->bridge_intf.session_hdl = -1;\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\tif (rc < 0)\n"
                "\t\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\t\"Failed to apply Init settings: rc = %d\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\t/* Delete the request even if the apply is failed */\n"
                "\t\t\trc = delete_request(&a_ctrl->i2c_data.init_settings);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\t\"Failed in Deleting the Init Pkt: %d\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\t\tgoto release_mutex;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tCAM_ERR(CAM_ACTUATOR, \"Invalid Opcode %d\", cmd->op_code);\n"
                "\t}\n",
                "\t\t\tif (rc < 0)\n"
                "\t\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\t\"Failed to apply Init settings: rc = %d\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\t/* Delete the request even if the apply is failed */\n"
                "\t\t\t{\n"
                "\t\t\t\tint32_t del_rc =\n"
                "\t\t\t\t\tdelete_request(&a_ctrl->i2c_data.init_settings);\n"
                "\t\t\t\tif (del_rc < 0) {\n"
                "\t\t\t\t\tCAM_ERR(CAM_ACTUATOR,\n"
                "\t\t\t\t\t\t\"Failed in Deleting the Init Pkt: %d\",\n"
                "\t\t\t\t\t\tdel_rc);\n"
                "\t\t\t\t\tif (!rc)\n"
                "\t\t\t\t\t\trc = del_rc;\n"
                "\t\t\t\t\tgoto release_mutex;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tCAM_ERR(CAM_ACTUATOR, \"Invalid Opcode %d\", cmd->op_code);\n"
                "\t\trc = -EINVAL;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 4. techpack/camera/drivers/cam_sensor_module/cam_cci/cam_cci_soc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_cci/cam_cci_soc.c",
        "/* COS17_R10_W2_CAM_CCI_SOC_FIX */",
        "cam_cci_soc.c NULL order, refcount leak, destroy write_wq, of_get_child_by_name, wq init unwind, and signed rc",
        [
            (
                "\tstruct cci_device *cci_dev;\n"
                "\tenum cci_i2c_master_t master = c_ctrl->cci_info->cci_i2c_master;\n"
                "\tstruct cam_ahb_vote ahb_vote;\n"
                "\tstruct cam_axi_vote axi_vote = {0};\n"
                "\tstruct cam_hw_soc_info *soc_info = NULL;\n"
                "\tvoid __iomem *base = NULL;\n"
                "\n"
                "\tcci_dev = v4l2_get_subdevdata(sd);\n"
                "\tif (!cci_dev || !c_ctrl) {\n"
                "\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\"failed: invalid params cci_dev:%pK, c_ctrl:%pK\",\n"
                "\t\t\tcci_dev, c_ctrl);\n"
                "\t\trc = -EINVAL;\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tstruct cci_device *cci_dev; /* COS17_R10_W2_CAM_CCI_SOC_FIX */\n"
                "\tenum cci_i2c_master_t master;\n"
                "\tstruct cam_ahb_vote ahb_vote;\n"
                "\tstruct cam_axi_vote axi_vote = {0};\n"
                "\tstruct cam_hw_soc_info *soc_info = NULL;\n"
                "\tvoid __iomem *base = NULL;\n"
                "\n"
                "\tcci_dev = v4l2_get_subdevdata(sd);\n"
                "\tif (!cci_dev || !c_ctrl || !c_ctrl->cci_info) {\n"
                "\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\"failed: invalid params cci_dev:%pK, c_ctrl:%pK\",\n"
                "\t\t\tcci_dev, c_ctrl);\n"
                "\t\trc = -EINVAL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tmaster = c_ctrl->cci_info->cci_i2c_master;\n",
            ),
            (
                "\trc = cam_cpas_start(cci_dev->cpas_handle, &ahb_vote, &axi_vote);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"CPAS start failed rc= %d\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\trc = cam_cpas_start(cci_dev->cpas_handle, &ahb_vote, &axi_vote);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"CPAS start failed rc= %d\", rc);\n"
                "\t\tcci_dev->ref_count--;\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "void cam_cci_soc_remove(struct platform_device *pdev,\n"
                "\tstruct cci_device *cci_dev)\n"
                "{\n"
                "\tstruct cam_hw_soc_info *soc_info = &cci_dev->soc_info;\n"
                "\n"
                "\tcam_soc_util_release_platform_resource(soc_info);\n"
                "}\n",
                "void cam_cci_soc_remove(struct platform_device *pdev,\n"
                "\tstruct cci_device *cci_dev)\n"
                "{\n"
                "\tint i;\n"
                "\tstruct cam_hw_soc_info *soc_info = &cci_dev->soc_info;\n"
                "\n"
                "\tfor (i = 0; i < MASTER_MAX; i++) {\n"
                "\t\tif (cci_dev->write_wq[i]) {\n"
                "\t\t\tdestroy_workqueue(cci_dev->write_wq[i]);\n"
                "\t\t\tcci_dev->write_wq[i] = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tcam_soc_util_release_platform_resource(soc_info);\n"
                "}\n",
            ),
            (
                "\t\tif (count == I2C_STANDARD_MODE)\n"
                "\t\t\tsrc_node = of_find_node_by_name(of_node,\n"
                "\t\t\t\t\"qcom,i2c_standard_mode\");\n"
                "\t\telse if (count == I2C_FAST_MODE)\n"
                "\t\t\tsrc_node = of_find_node_by_name(of_node,\n"
                "\t\t\t\t\"qcom,i2c_fast_mode\");\n"
                "\t\telse if (count == I2C_FAST_PLUS_MODE)\n"
                "\t\t\tsrc_node = of_find_node_by_name(of_node,\n"
                "\t\t\t\t\"qcom,i2c_fast_plus_mode\");\n"
                "\t\telse\n"
                "\t\t\tsrc_node = of_find_node_by_name(of_node,\n"
                "\t\t\t\t\"qcom,i2c_custom_mode\");\n",
                "\t\tif (count == I2C_STANDARD_MODE)\n"
                "\t\t\tsrc_node = of_get_child_by_name(of_node,\n"
                "\t\t\t\t\"qcom,i2c_standard_mode\");\n"
                "\t\telse if (count == I2C_FAST_MODE)\n"
                "\t\t\tsrc_node = of_get_child_by_name(of_node,\n"
                "\t\t\t\t\"qcom,i2c_fast_mode\");\n"
                "\t\telse if (count == I2C_FAST_PLUS_MODE)\n"
                "\t\t\tsrc_node = of_get_child_by_name(of_node,\n"
                "\t\t\t\t\"qcom,i2c_fast_plus_mode\");\n"
                "\t\telse\n"
                "\t\t\tsrc_node = of_get_child_by_name(of_node,\n"
                "\t\t\t\t\"qcom,i2c_custom_mode\");\n",
            ),
            (
                "\tfor (i = 0; i < MASTER_MAX; i++) {\n"
                "\t\tnew_cci_dev->write_wq[i] = create_singlethread_workqueue(\n"
                "\t\t\t\"cam_cci_wq\");\n"
                "\t\tif (!new_cci_dev->write_wq[i])\n"
                "\t\t\tCAM_ERR(CAM_CCI, \"Failed to create write wq\");\n"
                "\t}\n"
                "\tCAM_DBG(CAM_CCI, \"Exit\");\n"
                "\treturn 0;\n",
                "\tfor (i = 0; i < MASTER_MAX; i++) {\n"
                "\t\tnew_cci_dev->write_wq[i] = create_singlethread_workqueue(\n"
                "\t\t\t\"cam_cci_wq\");\n"
                "\t\tif (!new_cci_dev->write_wq[i]) {\n"
                "\t\t\tCAM_ERR(CAM_CCI, \"Failed to create write wq\");\n"
                "\t\t\twhile (--i >= 0) {\n"
                "\t\t\t\tdestroy_workqueue(new_cci_dev->write_wq[i]);\n"
                "\t\t\t\tnew_cci_dev->write_wq[i] = NULL;\n"
                "\t\t\t}\n"
                "\t\t\tcam_soc_util_release_platform_resource(soc_info);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t}\n"
                "\tCAM_DBG(CAM_CCI, \"Exit\");\n"
                "\treturn 0;\n",
            ),
            (
                "int cam_cci_soc_release(struct cci_device *cci_dev,\n"
                "\tenum cci_i2c_master_t master)\n"
                "{\n"
                "\tuint8_t i = 0, rc = 0;\n"
                "\tstruct cam_hw_soc_info *soc_info = &cci_dev->soc_info;\n",
                "int cam_cci_soc_release(struct cci_device *cci_dev,\n"
                "\tenum cci_i2c_master_t master)\n"
                "{\n"
                "\tuint8_t i = 0;\n"
                "\tint32_t rc = 0;\n"
                "\tstruct cam_hw_soc_info *soc_info = &cci_dev->soc_info;\n"
                "\n"
                "\tif (master < 0 || master >= MASTER_MAX)\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 5. techpack/camera/drivers/cam_sensor_module/cam_cci/cam_cci_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_cci/cam_cci_dev.c",
        "/* COS17_R10_W2_CAM_CCI_DEV_FIX */",
        "cam_cci_dev.c negative index check, irq NULL guard, !CONFIG_DEBUG_FS handling, bind/unbind leak and UAF fixes",
        [
            (
                "\tif (cci_dev_index < MAX_CCI)\n"
                "\t\tsub_device = g_cci_subdev[cci_dev_index];\n",
                "\tif (cci_dev_index >= 0 && cci_dev_index < MAX_CCI) /* COS17_R10_W2_CAM_CCI_DEV_FIX */\n"
                "\t\tsub_device = g_cci_subdev[cci_dev_index];\n",
            ),
            (
                "\tstruct cci_device *cci_dev = v4l2_get_subdevdata(sd);\n"
                "\tirqreturn_t ret;\n"
                "\tstruct cam_hw_soc_info *soc_info =\n"
                "\t\t&cci_dev->soc_info;\n"
                "\n"
                "\tret = cam_cci_irq(soc_info->irq_line->start, cci_dev);\n",
                "\tstruct cci_device *cci_dev = v4l2_get_subdevdata(sd);\n"
                "\tirqreturn_t ret;\n"
                "\tstruct cam_hw_soc_info *soc_info;\n"
                "\n"
                "\tif (!cci_dev || !cci_dev->soc_info.irq_line) {\n"
                "\t\t*handled = false;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tsoc_info = &cci_dev->soc_info;\n"
                "\tret = cam_cci_irq(soc_info->irq_line->start, cci_dev);\n",
            ),
            (
                "\t\tdbgfileptr = debugfs_create_dir(\"cam_cci\", NULL);\n"
                "\t\tif (!dbgfileptr) {\n"
                "\t\t\tCAM_ERR(CAM_CCI, \"debugfs directory creation fail\");\n"
                "\t\t\trc = -ENOENT;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tdbgfileptr = debugfs_create_dir(\"cam_cci\", NULL);\n"
                "\t\tif (IS_ERR_OR_NULL(dbgfileptr)) {\n"
                "\t\t\tif (PTR_ERR(dbgfileptr) == -ENODEV) {\n"
                "\t\t\t\tCAM_WARN(CAM_CCI, \"DebugFS not enabled\");\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t}\n"
                "\t\t\tCAM_ERR(CAM_CCI, \"debugfs directory creation fail\");\n"
                "\t\t\trc = dbgfileptr ? PTR_ERR(dbgfileptr) : -ENOENT;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "\trc = cam_register_subdev(&(new_cci_dev->v4l2_dev_str));\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Fail with cam_register_subdev rc: %d\", rc);\n"
                "\t\tgoto cci_no_resource;\n"
                "\t}\n"
                "\n"
                "\tplatform_set_drvdata(pdev, &(new_cci_dev->v4l2_dev_str.sd));\n"
                "\tv4l2_set_subdevdata(&new_cci_dev->v4l2_dev_str.sd, new_cci_dev);\n"
                "\tif (soc_info->index >= MAX_CCI) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Invalid index: %d max supported:%d\",\n"
                "\t\t\tsoc_info->index, MAX_CCI-1);\n"
                "\t\tgoto cci_no_resource;\n"
                "\t}\n",
                "\trc = cam_register_subdev(&(new_cci_dev->v4l2_dev_str));\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Fail with cam_register_subdev rc: %d\", rc);\n"
                "\t\tgoto cci_soc_remove;\n"
                "\t}\n"
                "\n"
                "\tplatform_set_drvdata(pdev, &(new_cci_dev->v4l2_dev_str.sd));\n"
                "\tv4l2_set_subdevdata(&new_cci_dev->v4l2_dev_str.sd, new_cci_dev);\n"
                "\tif (soc_info->index >= MAX_CCI) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Invalid index: %d max supported:%d\",\n"
                "\t\t\tsoc_info->index, MAX_CCI-1);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto cci_unregister_subdev;\n"
                "\t}\n",
            ),
            (
                "cci_unregister_subdev:\n"
                "\tcam_unregister_subdev(&(new_cci_dev->v4l2_dev_str));\n"
                "cci_no_resource:\n"
                "\tdevm_kfree(&pdev->dev, new_cci_dev);\n"
                "\treturn rc;\n",
                "cci_unregister_subdev:\n"
                "\tif (soc_info->index < MAX_CCI)\n"
                "\t\tg_cci_subdev[soc_info->index] = NULL;\n"
                "\tcam_unregister_subdev(&(new_cci_dev->v4l2_dev_str));\n"
                "cci_soc_remove:\n"
                "\tcam_cci_soc_remove(pdev, new_cci_dev);\n"
                "cci_no_resource:\n"
                "\tdevm_kfree(&pdev->dev, new_cci_dev);\n"
                "\treturn rc;\n",
            ),
            (
                "\tstruct v4l2_subdev *subdev = platform_get_drvdata(pdev);\n"
                "\tstruct cci_device *cci_dev =\n"
                "\t\tv4l2_get_subdevdata(subdev);\n"
                "\n"
                "\tcam_cpas_unregister_client(cci_dev->cpas_handle);\n"
                "\tdebugfs_remove_recursive(debugfs_root);\n"
                "\tcam_cci_soc_remove(pdev, cci_dev);\n"
                "\trc = cam_unregister_subdev(&(cci_dev->v4l2_dev_str));\n"
                "\tif (rc < 0)\n"
                "\t\tCAM_ERR(CAM_CCI, \"Fail with cam_unregister_subdev. rc:%d\", rc);\n"
                "\n"
                "\tdevm_kfree(&pdev->dev, cci_dev);\n",
                "\tstruct v4l2_subdev *subdev = platform_get_drvdata(pdev);\n"
                "\tstruct cci_device *cci_dev;\n"
                "\n"
                "\tif (!subdev)\n"
                "\t\treturn;\n"
                "\tcci_dev = v4l2_get_subdevdata(subdev);\n"
                "\tif (!cci_dev)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (cci_dev->soc_info.index < MAX_CCI)\n"
                "\t\tg_cci_subdev[cci_dev->soc_info.index] = NULL;\n"
                "\tcam_cpas_unregister_client(cci_dev->cpas_handle);\n"
                "\tif (debugfs_root) {\n"
                "\t\tdebugfs_remove_recursive(debugfs_root);\n"
                "\t\tdebugfs_root = NULL;\n"
                "\t}\n"
                "\tcam_cci_soc_remove(pdev, cci_dev);\n"
                "\trc = cam_unregister_subdev(&(cci_dev->v4l2_dev_str));\n"
                "\tif (rc < 0)\n"
                "\t\tCAM_ERR(CAM_CCI, \"Fail with cam_unregister_subdev. rc:%d\", rc);\n"
                "\n"
                "\tdevm_kfree(&pdev->dev, cci_dev);\n",
            ),
        ],
    )

    # =========================================================================
    # 6. techpack/camera/drivers/cam_sensor_module/cam_cci/cam_cci_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_cci/cam_cci_core.c",
        "/* COS17_R10_W2_CAM_CCI_CORE_FIX */",
        "cam_cci_core.c fix infinite loop, div-by-zero, stack overflow, signed returns, error codes, sync MMIO guard, and format string",
        [
            (
                "static uint32_t cam_cci_wait(struct cci_device *cci_dev,\n",
                "static int32_t cam_cci_wait(struct cci_device *cci_dev, /* COS17_R10_W2_CAM_CCI_CORE_FIX */\n",
            ),
            (
                "\tif (c_ctrl->cmd == MSM_CCI_I2C_WRITE_SEQ ||\n"
                "\t\tc_ctrl->cmd == MSM_CCI_I2C_WRITE_BURST) {\n"
                "\t\taddr_len = cam_cci_convert_type_to_num_bytes(msg->addr_type);\n"
                "\t\tlen = (size + addr_len) <= (cci_dev->payload_size) ?\n"
                "\t\t\t(size + addr_len):cci_dev->payload_size;\n"
                "\t} else {\n"
                "\t\taddr_len = cam_cci_convert_type_to_num_bytes(msg->addr_type);\n"
                "\t\tdata_len = cam_cci_convert_type_to_num_bytes(msg->data_type);\n"
                "\t\tlen = data_len + addr_len;\n",
                "\tif (c_ctrl->cmd == MSM_CCI_I2C_WRITE_SEQ ||\n"
                "\t\tc_ctrl->cmd == MSM_CCI_I2C_WRITE_BURST) {\n"
                "\t\taddr_len = cam_cci_convert_type_to_num_bytes(msg->addr_type);\n"
                "\t\tif (!addr_len)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tlen = (size + addr_len) <= (cci_dev->payload_size) ?\n"
                "\t\t\t(size + addr_len):cci_dev->payload_size;\n"
                "\t} else {\n"
                "\t\taddr_len = cam_cci_convert_type_to_num_bytes(msg->addr_type);\n"
                "\t\tdata_len = cam_cci_convert_type_to_num_bytes(msg->data_type);\n"
                "\t\tif (!addr_len || !data_len ||\n"
                "\t\t\t(data_len + addr_len) > cci_dev->payload_size)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tlen = data_len + addr_len;\n",
            ),
            (
                "\tuint16_t i = 0, j = 0, k = 0, h = 0, len = 0;\n",
                "\tuint16_t i = 0, j = 0, k = 0, h = 0;\n"
                "\tint32_t len = 0;\n",
            ),
            (
                "\tif (i2c_msg->addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"failed: invalid addr_type 0x%X\",\n"
                "\t\t\ti2c_msg->addr_type);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (i2c_msg->data_type >= CAMERA_SENSOR_I2C_TYPE_MAX) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"failed: invalid data_type 0x%X\",\n"
                "\t\t\ti2c_msg->data_type);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\treg_offset = master * 0x200 + queue * 0x100;\n"
                "\n"
                "\tcam_io_w_mb(cci_dev->cci_wait_sync_cfg.cid,\n"
                "\t\tbase + CCI_SET_CID_SYNC_TIMER_ADDR +\n"
                "\t\tcci_dev->cci_wait_sync_cfg.csid *\n"
                "\t\tCCI_SET_CID_SYNC_TIMER_OFFSET);\n",
                "\tif (i2c_msg->addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID ||\n"
                "\t\ti2c_msg->addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"failed: invalid addr_type 0x%X\",\n"
                "\t\t\ti2c_msg->addr_type);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (i2c_msg->data_type <= CAMERA_SENSOR_I2C_TYPE_INVALID ||\n"
                "\t\ti2c_msg->data_type >= CAMERA_SENSOR_I2C_TYPE_MAX) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"failed: invalid data_type 0x%X\",\n"
                "\t\t\ti2c_msg->data_type);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\treg_offset = master * 0x200 + queue * 0x100;\n"
                "\n"
                "\tif (cci_dev->valid_sync && cci_dev->cci_wait_sync_cfg.csid >= 0)\n"
                "\t\tcam_io_w_mb(cci_dev->cci_wait_sync_cfg.cid,\n"
                "\t\t\tbase + CCI_SET_CID_SYNC_TIMER_ADDR +\n"
                "\t\t\tcci_dev->cci_wait_sync_cfg.csid *\n"
                "\t\t\tCCI_SET_CID_SYNC_TIMER_OFFSET);\n",
            ),
            (
                "\t\t\t} else {\n"
                "\t\t\t\tif ((i + 1) <= cci_dev->payload_size) {\n"
                "\t\t\t\t\tswitch (i2c_msg->data_type) {\n",
                "\t\t\t} else {\n"
                "\t\t\t\tuint8_t nbytes = cam_cci_convert_type_to_num_bytes(\n"
                "\t\t\t\t\ti2c_msg->data_type);\n"
                "\t\t\t\tif (nbytes && (i + nbytes) <= sizeof(data) &&\n"
                "\t\t\t\t\t(i + nbytes) <= (cci_dev->payload_size + 1)) {\n"
                "\t\t\t\t\tswitch (i2c_msg->data_type) {\n",
            ),
            (
                "\tif (c_ctrl->cci_info->retries > CCI_I2C_READ_MAX_RETRIES) {\n"
                "\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\"Invalid read retries info retries from slave: %d, max retries : %d\",\n"
                "\t\t\tc_ctrl->cci_info->retries, CCI_I2C_READ_MAX_RETRIES);\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n"
                "\n"
                "\tif (read_cfg->data == NULL) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Data ptr is NULL\");\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n"
                "\n"
                "\tif (read_cfg->addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"failed : Invalid addr type: %u\",\n"
                "\t\t\tread_cfg->addr_type);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n",
                "\tif (c_ctrl->cci_info->retries > CCI_I2C_READ_MAX_RETRIES) {\n"
                "\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\"Invalid read retries info retries from slave: %d, max retries : %d\",\n"
                "\t\t\tc_ctrl->cci_info->retries, CCI_I2C_READ_MAX_RETRIES);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n"
                "\n"
                "\tif (read_cfg->data == NULL) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Data ptr is NULL\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n"
                "\n"
                "\tif (read_cfg->addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID ||\n"
                "\t\tread_cfg->addr_type >= CAMERA_SENSOR_I2C_TYPE_DWORD) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"failed : Invalid addr type: %u\",\n"
                "\t\t\tread_cfg->addr_type);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n",
            ),
            (
                "\twhile (total_read_words != exp_words) {\n",
                "\twhile (total_read_words < exp_words) {\n",
            ),
            (
                "\t\tif (total_read_words == exp_words) {\n",
                "\t\tif (total_read_words >= exp_words) {\n",
            ),
            (
                "\t\t\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\t\t\"wait timeout for RD_DONE irq for cci: %d, master: %d, rc = %d FIFO buf_lvl:0x%x, rc: %d\",\n"
                "\t\t\t\t\tcci_dev->soc_info.index, master,\n"
                "\t\t\t\t\tval, rc);\n",
                "\t\t\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\t\t\"wait timeout for RD_DONE irq for cci: %d, master: %d, FIFO buf_lvl:0x%x, rc: %d\",\n"
                "\t\t\t\t\tcci_dev->soc_info.index, master,\n"
                "\t\t\t\t\tval, rc);\n",
            ),
            (
                "\tif (c_ctrl->cci_info->retries > CCI_I2C_READ_MAX_RETRIES) {\n"
                "\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\"Invalid read retries info retries from slave: %d, max retries : %d\",\n"
                "\t\t\tc_ctrl->cci_info->retries, CCI_I2C_READ_MAX_RETRIES);\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n"
                "\n"
                "\tif (read_cfg->data == NULL) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Data ptr is NULL\");\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_CCI, \"master %d, queue %d\", master, queue);\n",
                "\tif (c_ctrl->cci_info->retries > CCI_I2C_READ_MAX_RETRIES) {\n"
                "\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\"Invalid read retries info retries from slave: %d, max retries : %d\",\n"
                "\t\t\tc_ctrl->cci_info->retries, CCI_I2C_READ_MAX_RETRIES);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n"
                "\n"
                "\tif (read_cfg->data == NULL) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Data ptr is NULL\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_CCI, \"master %d, queue %d\", master, queue);\n",
            ),
            (
                "\tif (read_cfg->addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Failed : Invalid addr type: %u\",\n"
                "\t\t\tread_cfg->addr_type);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n",
                "\tif (read_cfg->addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID ||\n"
                "\t\tread_cfg->addr_type >= CAMERA_SENSOR_I2C_TYPE_DWORD) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Failed : Invalid addr type: %u\",\n"
                "\t\t\tread_cfg->addr_type);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto rel_mutex_q;\n"
                "\t}\n",
            ),
            (
                "\tif (c_ctrl->cci_info->retries > CCI_I2C_READ_MAX_RETRIES) {\n"
                "\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\"Invalid read retries info retries from slave: %d, max retries : %d\",\n"
                "\t\t\tc_ctrl->cci_info->retries, CCI_I2C_READ_MAX_RETRIES);\n"
                "\t\tgoto ERROR;\n"
                "\t}\n",
                "\tif (c_ctrl->cci_info->retries > CCI_I2C_READ_MAX_RETRIES) {\n"
                "\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\"Invalid read retries info retries from slave: %d, max retries : %d\",\n"
                "\t\t\tc_ctrl->cci_info->retries, CCI_I2C_READ_MAX_RETRIES);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto ERROR;\n"
                "\t}\n",
            ),
            (
                "\tcci_dev = v4l2_get_subdevdata(sd);\n"
                "\n"
                "\twrite_async = kzalloc(sizeof(*write_async), GFP_KERNEL);\n"
                "\tif (!write_async) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Memory allocation failed for write_async\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\n"
                "\tINIT_WORK(&write_async->work, cam_cci_write_async_helper);\n"
                "\twrite_async->cci_dev = cci_dev;\n"
                "\twrite_async->c_ctrl = *c_ctrl;\n"
                "\twrite_async->queue = queue;\n"
                "\twrite_async->sync_en = sync_en;\n"
                "\n"
                "\tcci_i2c_write_cfg = &c_ctrl->cfg.cci_i2c_write_cfg;\n"
                "\tcci_i2c_write_cfg_w = &write_async->c_ctrl.cfg.cci_i2c_write_cfg;\n"
                "\n"
                "\tif (cci_i2c_write_cfg->size == 0) {\n"
                "\t\tkfree(write_async);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcci_i2c_write_cfg_w->reg_setting =\n"
                "\t\tkzalloc(sizeof(struct cam_sensor_i2c_reg_array)*\n"
                "\t\tcci_i2c_write_cfg->size, GFP_KERNEL);\n",
                "\tcci_dev = v4l2_get_subdevdata(sd);\n"
                "\tif (!cci_dev || !c_ctrl || !c_ctrl->cci_info ||\n"
                "\t\tqueue < 0 || queue >= NUM_QUEUES || !cci_dev->write_wq[queue])\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcci_i2c_write_cfg = &c_ctrl->cfg.cci_i2c_write_cfg;\n"
                "\tif (!cci_i2c_write_cfg->reg_setting ||\n"
                "\t\t!cci_i2c_write_cfg->size ||\n"
                "\t\tcci_i2c_write_cfg->size > CCI_I2C_MAX_WRITE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\twrite_async = kzalloc(sizeof(*write_async), GFP_KERNEL);\n"
                "\tif (!write_async) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Memory allocation failed for write_async\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tINIT_WORK(&write_async->work, cam_cci_write_async_helper);\n"
                "\twrite_async->cci_dev = cci_dev;\n"
                "\twrite_async->c_ctrl = *c_ctrl;\n"
                "\twrite_async->queue = queue;\n"
                "\twrite_async->sync_en = sync_en;\n"
                "\n"
                "\tcci_i2c_write_cfg_w = &write_async->c_ctrl.cfg.cci_i2c_write_cfg;\n"
                "\n"
                "\tcci_i2c_write_cfg_w->reg_setting =\n"
                "\t\tkcalloc(cci_i2c_write_cfg->size,\n"
                "\t\tsizeof(struct cam_sensor_i2c_reg_array), GFP_KERNEL);\n",
            ),
            (
                "\tif ((!read_cfg->num_byte) || (read_cfg->num_byte > CCI_I2C_MAX_READ)) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"read num bytes 0\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto ERROR;\n"
                "\t}\n"
                "\n"
                "\tread_bytes = read_cfg->num_byte;\n"
                "\n"
                "\t/*\n",
                "\tif ((!read_cfg->num_byte) || (read_cfg->num_byte > CCI_I2C_MAX_READ) ||\n"
                "\t\t(read_cfg->data_type >= CAMERA_SENSOR_I2C_TYPE_MAX)) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"Invalid read num_byte %u or data_type %d\",\n"
                "\t\t\tread_cfg->num_byte, read_cfg->data_type);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto ERROR;\n"
                "\t}\n"
                "\n"
                "\tread_bytes = read_cfg->num_byte;\n"
                "\n"
                "\t/*\n",
            ),
            (
                "\t\tif (read_bytes >= CCI_I2C_MAX_BYTE_COUNT) {\n"
                "\t\t\tread_cfg->addr += (CCI_I2C_MAX_BYTE_COUNT /\n"
                "\t\t\t\tread_cfg->data_type);\n",
                "\t\tif (read_bytes >= CCI_I2C_MAX_BYTE_COUNT) {\n"
                "\t\t\tif (read_cfg->data_type <= CAMERA_SENSOR_I2C_TYPE_INVALID) {\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto ERROR;\n"
                "\t\t\t}\n"
                "\t\t\tread_cfg->addr += (CCI_I2C_MAX_BYTE_COUNT /\n"
                "\t\t\t\tread_cfg->data_type);\n",
            ),
            (
                "\tif (!cci_dev || !c_ctrl) {\n"
                "\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\"Failed: invalid params cci_dev:%pK, c_ctrl:%pK\",\n"
                "\t\t\tcci_dev, c_ctrl);\n"
                "\t\trc = -EINVAL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tmaster = c_ctrl->cci_info->cci_i2c_master;\n",
                "\tif (!cci_dev || !c_ctrl || !c_ctrl->cci_info) {\n"
                "\t\tCAM_ERR(CAM_CCI,\n"
                "\t\t\t\"Failed: invalid params cci_dev:%pK, c_ctrl:%pK\",\n"
                "\t\t\tcci_dev, c_ctrl);\n"
                "\t\trc = -EINVAL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tmaster = c_ctrl->cci_info->cci_i2c_master;\n",
            ),
            (
                "\tif (!cci_ctrl) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"CCI_CTRL IS NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmaster = cci_ctrl->cci_info->cci_i2c_master;\n"
                "\tif (master >= MASTER_MAX) {\n",
                "\tif (!cci_ctrl || !cci_ctrl->cci_info) {\n"
                "\t\tCAM_ERR(CAM_CCI, \"CCI_CTRL OR CCI_INFO IS NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmaster = cci_ctrl->cci_info->cci_i2c_master;\n"
                "\tif (master < 0 || master >= MASTER_MAX) {\n",
            ),
        ],
    )

    # =========================================================================
    # 7. techpack/camera/drivers/cam_sensor_module/cam_csiphy/cam_csiphy_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_csiphy/cam_csiphy_dev.c",
        "/* COS17_R10_W2_CAM_CSIPHY_DEV_FIX */",
        "cam_csiphy_dev.c NULL guard, !CONFIG_DEBUG_FS handling, fuse error errno and format fix, and soc release unwind",
        [
            (
                "\tstruct csiphy_device *csiphy_dev = v4l2_get_subdevdata(sd);\n"
                "\n"
                "\tswitch (message_type) {\n",
                "\tstruct csiphy_device *csiphy_dev = v4l2_get_subdevdata(sd); /* COS17_R10_W2_CAM_CSIPHY_DEV_FIX */\n"
                "\n"
                "\tif (!csiphy_dev)\n"
                "\t\treturn;\n"
                "\tswitch (message_type) {\n",
            ),
            (
                "\t\tdbgfileptr = debugfs_create_dir(\"camera_csiphy\", NULL);\n"
                "\t\tif (!dbgfileptr) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY,\n"
                "\t\t\t\t\"Debugfs could not create directory!\");\n"
                "\t\t\trc = -ENOENT;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tdbgfileptr = debugfs_create_dir(\"camera_csiphy\", NULL);\n"
                "\t\tif (IS_ERR_OR_NULL(dbgfileptr)) {\n"
                "\t\t\tif (PTR_ERR(dbgfileptr) == -ENODEV) {\n"
                "\t\t\t\tCAM_WARN(CAM_CSIPHY, \"DebugFS not enabled\");\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t}\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY,\n"
                "\t\t\t\t\"Debugfs could not create directory!\");\n"
                "\t\t\trc = dbgfileptr ? PTR_ERR(dbgfileptr) : -ENOENT;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "\t\tCAM_ERR(CAM_CSIPHY, \"PHY%d is not supported: %d\",\n"
                "\t\t\tnew_csiphy_dev->soc_info.index);\n"
                "\t\tgoto csiphy_no_resource;\n",
                "\t\tCAM_INFO(CAM_CSIPHY, \"PHY%d is fused off / not supported\",\n"
                "\t\t\tnew_csiphy_dev->soc_info.index);\n"
                "\t\t/* Fused-off CSIPHY4 must return 0 so component_bind_all() succeeds */\n"
                "\t\trc = 0;\n"
                "\t\tgoto csiphy_soc_release;\n",
            ),
            (
                "\trc = cam_register_subdev(&(new_csiphy_dev->v4l2_dev_str));\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CSIPHY, \"cam_register_subdev Failed rc: %d\", rc);\n"
                "\t\tgoto csiphy_no_resource;\n"
                "\t}\n",
                "\trc = cam_register_subdev(&(new_csiphy_dev->v4l2_dev_str));\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CSIPHY, \"cam_register_subdev Failed rc: %d\", rc);\n"
                "\t\tgoto csiphy_soc_release;\n"
                "\t}\n",
            ),
            (
                "csiphy_unregister_subdev:\n"
                "\tcam_unregister_subdev(&(new_csiphy_dev->v4l2_dev_str));\n"
                "csiphy_no_resource:\n"
                "\tmutex_destroy(&new_csiphy_dev->mutex);\n",
                "csiphy_unregister_subdev:\n"
                "\tcam_unregister_subdev(&(new_csiphy_dev->v4l2_dev_str));\n"
                "csiphy_soc_release:\n"
                "\tcam_csiphy_soc_release(new_csiphy_dev);\n"
                "csiphy_no_resource:\n"
                "\tmutex_destroy(&new_csiphy_dev->mutex);\n",
            ),
            (
                "\tstruct v4l2_subdev *subdev = platform_get_drvdata(pdev);\n"
                "\tstruct csiphy_device *csiphy_dev = v4l2_get_subdevdata(subdev);\n",
                "\tstruct v4l2_subdev *subdev = platform_get_drvdata(pdev);\n"
                "\tstruct csiphy_device *csiphy_dev;\n"
                "\n"
                "\tif (!subdev)\n"
                "\t\treturn;\n"
                "\tcsiphy_dev = v4l2_get_subdevdata(subdev);\n"
                "\tif (!csiphy_dev)\n"
                "\t\treturn;\n",
            ),
        ],
    )

    # =========================================================================
    # 8. techpack/camera/drivers/cam_sensor_module/cam_csiphy/cam_csiphy_soc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_csiphy/cam_csiphy_soc.c",
        "/* COS17_R10_W2_CAM_CSIPHY_SOC_FIX */",
        "cam_csiphy_soc.c mem_block/src_clk_idx/rx_clk_src_idx bounds checks and ref_count leak fix",
        [
            (
                "\tif (!soc_info) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tCAM_ERR(CAM_CSIPHY, \"invalid input %d\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\taddr = soc_info->reg_map[0].mem_base;\n"
                "\tsize = resource_size(soc_info->mem_block[0]);\n",
                "\tif (!soc_info || !soc_info->num_reg_map || !soc_info->mem_block[0]) { /* COS17_R10_W2_CAM_CSIPHY_SOC_FIX */\n"
                "\t\trc = -EINVAL;\n"
                "\t\tCAM_ERR(CAM_CSIPHY, \"invalid input %d\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\taddr = soc_info->reg_map[0].mem_base;\n"
                "\tsize = resource_size(soc_info->mem_block[0]);\n",
            ),
            (
                "\tfor (cam_vote_level = 0;\n"
                "\t\t\tcam_vote_level < CAM_MAX_VOTE; cam_vote_level++) {\n"
                "\t\tif (soc_info->clk_level_valid[cam_vote_level] != true)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (soc_info->clk_rate[cam_vote_level]\n"
                "\t\t\t[csiphy_dev->rx_clk_src_idx] > phy_data_rate) {\n",
                "\tif (csiphy_dev->rx_clk_src_idx < 0 ||\n"
                "\t\tcsiphy_dev->rx_clk_src_idx >= CAM_SOC_MAX_CLK)\n"
                "\t\treturn CAM_SVS_VOTE;\n"
                "\n"
                "\tfor (cam_vote_level = 0;\n"
                "\t\t\tcam_vote_level < CAM_MAX_VOTE; cam_vote_level++) {\n"
                "\t\tif (soc_info->clk_level_valid[cam_vote_level] != true)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (soc_info->clk_rate[cam_vote_level]\n"
                "\t\t\t[csiphy_dev->rx_clk_src_idx] > phy_data_rate) {\n",
            ),
            (
                "\trc = cam_soc_util_enable_platform_resource(soc_info, true,\n"
                "\t\tvote_level, true);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CSIPHY, \"failed to enable platform resources %d\",\n"
                "\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = cam_soc_util_set_src_clk_rate(soc_info,\n"
                "\t\tsoc_info->clk_rate[0][soc_info->src_clk_idx]);\n"
                "\tclk_rate = cam_soc_util_get_clk_rate_applied(soc_info,\n"
                "\t\tcsiphy_dev->rx_clk_src_idx, true, vote_level);\n"
                "\tcam_subdev_notify_message(CAM_TFE_DEVICE_TYPE,\n"
                "\t\tCAM_SUBDEV_MESSAGE_CLOCK_UPDATE,\n"
                "\t\tclk_rate);\n"
                "\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CSIPHY, \"csiphy_clk_set_rate failed rc: %d\", rc);\n"
                "\t\tgoto csiphy_disable_platform_resource;\n"
                "\t}\n"
                "\n"
                "\tcam_csiphy_reset(csiphy_dev);\n"
                "\n"
                "\treturn rc;\n"
                "\n"
                "\n"
                "csiphy_disable_platform_resource:\n"
                "\tcam_soc_util_disable_platform_resource(soc_info, true, true);\n"
                "\n"
                "\treturn rc;\n",
                "\trc = cam_soc_util_enable_platform_resource(soc_info, true,\n"
                "\t\tvote_level, true);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CSIPHY, \"failed to enable platform resources %d\",\n"
                "\t\t\trc);\n"
                "\t\tcsiphy_dev->ref_count--;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tif (soc_info->src_clk_idx < 0 ||\n"
                "\t\tsoc_info->src_clk_idx >= soc_info->num_clk) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto csiphy_disable_platform_resource;\n"
                "\t}\n"
                "\trc = cam_soc_util_set_src_clk_rate(soc_info,\n"
                "\t\tsoc_info->clk_rate[0][soc_info->src_clk_idx]);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_CSIPHY, \"csiphy_clk_set_rate failed rc: %d\", rc);\n"
                "\t\tgoto csiphy_disable_platform_resource;\n"
                "\t}\n"
                "\tclk_rate = cam_soc_util_get_clk_rate_applied(soc_info,\n"
                "\t\tcsiphy_dev->rx_clk_src_idx, true, vote_level);\n"
                "\tcam_subdev_notify_message(CAM_TFE_DEVICE_TYPE,\n"
                "\t\tCAM_SUBDEV_MESSAGE_CLOCK_UPDATE,\n"
                "\t\tclk_rate);\n"
                "\n"
                "\tcam_csiphy_reset(csiphy_dev);\n"
                "\n"
                "\treturn rc;\n"
                "\n"
                "\n"
                "csiphy_disable_platform_resource:\n"
                "\tcam_soc_util_disable_platform_resource(soc_info, true, true);\n"
                "\tcsiphy_dev->ref_count--;\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\tcsiphy_dev->csiphy_max_clk =\n"
                "\t\tsoc_info->clk_rate[0][soc_info->src_clk_idx];\n",
                "\tif (soc_info->src_clk_idx >= 0 &&\n"
                "\t\tsoc_info->src_clk_idx < soc_info->num_clk)\n"
                "\t\tcsiphy_dev->csiphy_max_clk =\n"
                "\t\t\tsoc_info->clk_rate[0][soc_info->src_clk_idx];\n",
            ),
        ],
    )

    # =========================================================================
    # 9. techpack/camera/drivers/cam_sensor_module/cam_csiphy/cam_csiphy_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_csiphy/cam_csiphy_core.c",
        "/* COS17_R10_W2_CAM_CSIPHY_CORE_FIX */",
        "cam_csiphy_core.c fix instance offset return, lane_cnt sanitize, missing error codes, handle leak, and start_dev_count underflow",
        [
            (
                "\tfor (i = 0; i < csiphy_dev->acquire_count; i++) {\n"
                "\t\tif (dev_handle ==\n"
                "\t\t\tcsiphy_dev->csiphy_info[i].hdl_data.device_hdl)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\treturn i;\n",
                "\tfor (i = 0; i < csiphy_dev->session_max_device_support &&\n"
                "\t\ti < CSIPHY_MAX_INSTANCES_PER_PHY; i++) { /* COS17_R10_W2_CAM_CSIPHY_CORE_FIX */\n"
                "\t\tif (dev_handle ==\n"
                "\t\t\tcsiphy_dev->csiphy_info[i].hdl_data.device_hdl)\n"
                "\t\t\treturn i;\n"
                "\t}\n"
                "\n"
                "\treturn -EINVAL;\n",
            ),
            (
                "\t\tcsiphy_dev->csiphy_info[index].lane_cnt =\n"
                "\t\t\tcam_cmd_csiphy_info.lane_cnt;\n",
                "\t\trc = cam_csiphy_sanitize_lane_cnt(csiphy_dev, index,\n"
                "\t\t\tcam_cmd_csiphy_info.lane_cnt);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"Wrong lane_cnt: %u\",\n"
                "\t\t\t\tcam_cmd_csiphy_info.lane_cnt);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tcsiphy_dev->csiphy_info[index].lane_cnt =\n"
                "\t\t\tcam_cmd_csiphy_info.lane_cnt;\n",
            ),
            (
                "\t\tif (copy_from_user(&csiphy_acq_params,\n"
                "\t\t\tu64_to_user_ptr(csiphy_acq_dev.info_handle),\n"
                "\t\t\tsizeof(csiphy_acq_params))) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY,\n"
                "\t\t\t\t\"Failed copying from User\");\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
                "\t\tif (copy_from_user(&csiphy_acq_params,\n"
                "\t\t\tu64_to_user_ptr(csiphy_acq_dev.info_handle),\n"
                "\t\t\tsizeof(csiphy_acq_params))) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY,\n"
                "\t\t\t\t\"Failed copying from User\");\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
            ),
            (
                "\t\tcsiphy_dev->csiphy_info[index].hdl_data.device_hdl =\n"
                "\t\t\tcsiphy_acq_dev.device_handle;\n"
                "\t\tcsiphy_dev->csiphy_info[index].hdl_data.session_hdl =\n"
                "\t\t\tcsiphy_acq_dev.session_handle;\n"
                "\t\tcsiphy_dev->csiphy_info[index].csiphy_3phase =\n"
                "\t\t\tcsiphy_acq_params.csiphy_3phase;\n"
                "\n"
                "\t\tCAM_DBG(CAM_CSIPHY, \"Add dev_handle:0x%x at index: %d \",\n"
                "\t\t\tcsiphy_dev->csiphy_info[index].hdl_data.device_hdl,\n"
                "\t\t\tindex);\n"
                "\t\tif (copy_to_user(u64_to_user_ptr(cmd->handle),\n"
                "\t\t\t\t&csiphy_acq_dev,\n"
                "\t\t\t\tsizeof(struct cam_sensor_acquire_dev))) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"Failed copying from User\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!csiphy_dev->acquire_count) {\n"
                "\t\t\tg_phy_data[csiphy_dev->soc_info.index].is_3phase =\n"
                "\t\t\t\t\tcsiphy_acq_params.csiphy_3phase;\n"
                "\t\t\tCAM_DBG(CAM_CSIPHY,\n"
                "\t\t\t\t\t\"g_csiphy data is updated for index: %d is_3phase: %u\",\n"
                "\t\t\t\t\tcsiphy_dev->soc_info.index,\n"
                "\t\t\t\t\tg_phy_data[csiphy_dev->soc_info.index].is_3phase);\n"
                "\t\t}\n",
                "\t\tif (index < 0 || index >= CSIPHY_MAX_INSTANCES_PER_PHY) {\n"
                "\t\t\tcam_destroy_device_hdl(csiphy_acq_dev.device_handle);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\t\tcsiphy_dev->csiphy_info[index].hdl_data.device_hdl =\n"
                "\t\t\tcsiphy_acq_dev.device_handle;\n"
                "\t\tcsiphy_dev->csiphy_info[index].hdl_data.session_hdl =\n"
                "\t\t\tcsiphy_acq_dev.session_handle;\n"
                "\t\tcsiphy_dev->csiphy_info[index].csiphy_3phase =\n"
                "\t\t\tcsiphy_acq_params.csiphy_3phase;\n"
                "\n"
                "\t\tCAM_DBG(CAM_CSIPHY, \"Add dev_handle:0x%x at index: %d \",\n"
                "\t\t\tcsiphy_dev->csiphy_info[index].hdl_data.device_hdl,\n"
                "\t\t\tindex);\n"
                "\t\tif (copy_to_user(u64_to_user_ptr(cmd->handle),\n"
                "\t\t\t\t&csiphy_acq_dev,\n"
                "\t\t\t\tsizeof(struct cam_sensor_acquire_dev))) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"Failed copying to User\");\n"
                "\t\t\tcam_destroy_device_hdl(csiphy_acq_dev.device_handle);\n"
                "\t\t\tcsiphy_dev->csiphy_info[index].hdl_data.device_hdl = -1;\n"
                "\t\t\tcsiphy_dev->csiphy_info[index].hdl_data.session_hdl = -1;\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!csiphy_dev->acquire_count &&\n"
                "\t\t\tcsiphy_dev->soc_info.index < MAX_CSIPHY) {\n"
                "\t\t\tg_phy_data[csiphy_dev->soc_info.index].is_3phase =\n"
                "\t\t\t\t\tcsiphy_acq_params.csiphy_3phase;\n"
                "\t\t\tCAM_DBG(CAM_CSIPHY,\n"
                "\t\t\t\t\t\"g_csiphy data is updated for index: %d is_3phase: %u\",\n"
                "\t\t\t\t\tcsiphy_dev->soc_info.index,\n"
                "\t\t\t\t\tg_phy_data[csiphy_dev->soc_info.index].is_3phase);\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (csiphy_dev->csiphy_state != CAM_CSIPHY_START) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"Not in right state to stop : %d\",\n"
                "\t\t\t\tcsiphy_dev->csiphy_state);\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\toffset = cam_csiphy_get_instance_offset(csiphy_dev,\n"
                "\t\t\tconfig.dev_handle);\n"
                "\t\tif (offset < 0 ||\n"
                "\t\t\toffset >= csiphy_dev->session_max_device_support) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"Index is invalid: %d\", offset);\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (--csiphy_dev->start_dev_count) {\n",
                "\t\tif (csiphy_dev->csiphy_state != CAM_CSIPHY_START) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"Not in right state to stop : %d\",\n"
                "\t\t\t\tcsiphy_dev->csiphy_state);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\toffset = cam_csiphy_get_instance_offset(csiphy_dev,\n"
                "\t\t\tconfig.dev_handle);\n"
                "\t\tif (offset < 0 ||\n"
                "\t\t\toffset >= csiphy_dev->session_max_device_support) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"Index is invalid: %d\", offset);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (csiphy_dev->start_dev_count <= 0) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"Invalid start_dev_count: %d\",\n"
                "\t\t\t\tcsiphy_dev->start_dev_count);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\t\tif (--csiphy_dev->start_dev_count) {\n",
            ),
            (
                "\t\toffset = cam_csiphy_get_instance_offset(csiphy_dev,\n"
                "\t\t\trelease.dev_handle);\n"
                "\t\tif (offset < 0 ||\n"
                "\t\t\toffset >= csiphy_dev->session_max_device_support) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"index is invalid: %d\", offset);\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
                "\t\toffset = cam_csiphy_get_instance_offset(csiphy_dev,\n"
                "\t\t\trelease.dev_handle);\n"
                "\t\tif (offset < 0 ||\n"
                "\t\t\toffset >= csiphy_dev->session_max_device_support) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"index is invalid: %d\", offset);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif ((csiphy_dev->csiphy_state == CAM_CSIPHY_START) &&\n"
                "\t\t\t(csiphy_dev->start_dev_count >\n"
                "\t\t\tcsiphy_dev->session_max_device_support)) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY,\n"
                "\t\t\t\t\"Invalid start count: %d, Max supported devices: %u\",\n"
                "\t\t\t\tcsiphy_dev->start_dev_count,\n"
                "\t\t\t\tcsiphy_dev->session_max_device_support);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\toffset = cam_csiphy_get_instance_offset(csiphy_dev,\n"
                "\t\t\tconfig.dev_handle);\n"
                "\t\tif (offset < 0 ||\n"
                "\t\t\toffset >= csiphy_dev->session_max_device_support) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"index is invalid: %d\", offset);\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
                "\t\tif ((csiphy_dev->csiphy_state == CAM_CSIPHY_START) &&\n"
                "\t\t\t(csiphy_dev->start_dev_count >=\n"
                "\t\t\tcsiphy_dev->session_max_device_support)) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY,\n"
                "\t\t\t\t\"Invalid start count: %d, Max supported devices: %u\",\n"
                "\t\t\t\tcsiphy_dev->start_dev_count,\n"
                "\t\t\t\tcsiphy_dev->session_max_device_support);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\toffset = cam_csiphy_get_instance_offset(csiphy_dev,\n"
                "\t\t\tconfig.dev_handle);\n"
                "\t\tif (offset < 0 ||\n"
                "\t\t\toffset >= csiphy_dev->session_max_device_support) {\n"
                "\t\t\tCAM_ERR(CAM_CSIPHY, \"index is invalid: %d\", offset);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\t\t\tCAM_ERR(CAM_CSIPHY,\n"
                "\t\t\t\t\t\t\"sec_cam: camera fuse bit not set\");\n"
                "\t\t\t\t\tgoto release_mutex;\n",
                "\t\t\t\t\tCAM_ERR(CAM_CSIPHY,\n"
                "\t\t\t\t\t\t\"sec_cam: camera fuse bit not set\");\n"
                "\t\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\t\tgoto release_mutex;\n",
            ),
        ],
    )

    # =========================================================================
    # 10. techpack/camera/drivers/cam_sensor_module/cam_eeprom/cam_eeprom_soc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_eeprom/cam_eeprom_soc.c",
        "/* COS17_R10_W2_CAM_EEPROM_SOC_FIX */",
        "cam_eeprom_soc.c memory map overflow/vzalloc bounds, of_node_put, format arg, and uninit temp fix",
        [
            (
                "\tmap = vzalloc((sizeof(*map) * data->num_map));\n",
                "\tif (!data->num_map || data->num_map > /* COS17_R10_W2_CAM_EEPROM_SOC_FIX */\n"
                "\t\t(MSM_EEPROM_MAX_MEM_MAP_CNT * MSM_EEPROM_MEMORY_MAP_MAX_SIZE)) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"invalid num-blocks %u\", data->num_map);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmap = vzalloc(array_size(data->num_map, sizeof(*map)));\n",
            ),
            (
                "\t\tdata->num_data += map[i].mem.valid_size;\n"
                "\t}\n"
                "\n"
                "\tdata->mapdata = vzalloc(data->num_data);\n",
                "\t\tif (map[i].mem.valid_size > U32_MAX - data->num_data) {\n"
                "\t\t\tCAM_ERR(CAM_EEPROM, \"num_data overflow\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto ERROR;\n"
                "\t\t}\n"
                "\t\tdata->num_data += map[i].mem.valid_size;\n"
                "\t}\n"
                "\n"
                "\tif (!data->num_data) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"num_data is zero\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto ERROR;\n"
                "\t}\n"
                "\tdata->mapdata = vzalloc(data->num_data);\n",
            ),
            (
                "\t\tof_parent = of_get_parent(of_node);\n"
                "\t\tif (of_property_read_u32(of_parent, \"cell-index\",\n"
                "\t\t\t\t&e_ctrl->cci_num) < 0)\n"
                "\t\t\t/* Set default master 0 */\n"
                "\t\t\te_ctrl->cci_num = CCI_DEVICE_0;\n"
                "\n"
                "\t\te_ctrl->io_master_info.cci_client->cci_device = e_ctrl->cci_num;\n"
                "\t\tCAM_DBG(CAM_EEPROM, \"cci-index %d\", e_ctrl->cci_num, rc);\n",
                "\t\tof_parent = of_get_parent(of_node);\n"
                "\t\tif (!of_parent || of_property_read_u32(of_parent, \"cell-index\",\n"
                "\t\t\t\t&e_ctrl->cci_num) < 0)\n"
                "\t\t\t/* Set default master 0 */\n"
                "\t\t\te_ctrl->cci_num = CCI_DEVICE_0;\n"
                "\t\tof_node_put(of_parent);\n"
                "\n"
                "\t\te_ctrl->io_master_info.cci_client->cci_device = e_ctrl->cci_num;\n"
                "\t\tCAM_DBG(CAM_EEPROM, \"cci-index %d\", e_ctrl->cci_num);\n",
            ),
            (
                "\t\trc = of_property_read_u32(of_node, \"slave-addr\", &temp);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\tCAM_DBG(CAM_EEPROM, \"failed: no slave-addr rc %d\", rc);\n"
                "\n"
                "\t\tsoc_private->i2c_info.slave_addr = temp;\n"
                "\n"
                "\t\trc = of_property_read_u32(of_node, \"i2c-freq-mode\", &temp);\n"
                "\t\tsoc_private->i2c_info.i2c_freq_mode = temp;\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_EEPROM,\n"
                "\t\t\t\t\"i2c-freq-mode read fail %d\", rc);\n"
                "\t\t\tsoc_private->i2c_info.i2c_freq_mode = 0;\n"
                "\t\t}\n",
                "\t\ttemp = 0;\n"
                "\t\trc = of_property_read_u32(of_node, \"slave-addr\", &temp);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\tCAM_DBG(CAM_EEPROM, \"failed: no slave-addr rc %d\", rc);\n"
                "\t\telse\n"
                "\t\t\tsoc_private->i2c_info.slave_addr = temp;\n"
                "\n"
                "\t\ttemp = 0;\n"
                "\t\trc = of_property_read_u32(of_node, \"i2c-freq-mode\", &temp);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_EEPROM,\n"
                "\t\t\t\t\"i2c-freq-mode read fail %d\", rc);\n"
                "\t\t\tsoc_private->i2c_info.i2c_freq_mode = 0;\n"
                "\t\t} else {\n"
                "\t\t\tsoc_private->i2c_info.i2c_freq_mode = temp;\n"
                "\t\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 11. techpack/camera/drivers/cam_sensor_module/cam_eeprom/cam_eeprom_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_eeprom/cam_eeprom_dev.c",
        "/* COS17_R10_W2_CAM_EEPROM_DEV_FIX */",
        "cam_eeprom_dev.c fix i2c_remove type confusion, mutex_destroy order, gpio_num_info leak, spi_set_drvdata, and init unwind",
        [
            (
                "static int cam_eeprom_i2c_driver_remove(struct i2c_client *client)\n"
                "{\n"
                "\tint                             i;\n"
                "\tstruct v4l2_subdev             *sd = i2c_get_clientdata(client);\n"
                "\tstruct cam_eeprom_ctrl_t       *e_ctrl;\n"
                "\tstruct cam_eeprom_soc_private  *soc_private;\n"
                "\tstruct cam_hw_soc_info         *soc_info;\n"
                "\n"
                "\tif (!sd) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"Subdevice is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\te_ctrl = (struct cam_eeprom_ctrl_t *)v4l2_get_subdevdata(sd);\n"
                "\tif (!e_ctrl) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"eeprom device is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsoc_private =\n"
                "\t\t(struct cam_eeprom_soc_private *)e_ctrl->soc_info.soc_private;\n"
                "\tif (!soc_private) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"soc_info.soc_private is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tCAM_INFO(CAM_EEPROM, \"i2c driver remove invoked\");\n"
                "\tsoc_info = &e_ctrl->soc_info;\n"
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tmutex_lock(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_eeprom_shutdown(e_ctrl);\n"
                "\tmutex_unlock(&(e_ctrl->eeprom_mutex));\n"
                "\tmutex_destroy(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_unregister_subdev(&(e_ctrl->v4l2_dev_str));\n"
                "\tkfree(soc_private);\n"
                "\tv4l2_set_subdevdata(&e_ctrl->v4l2_dev_str.sd, NULL);\n"
                "\tkfree(e_ctrl);\n",
                "static int cam_eeprom_i2c_driver_remove(struct i2c_client *client)\n"
                "{\n"
                "\tint                             i;\n"
                "\tstruct cam_eeprom_ctrl_t       *e_ctrl = i2c_get_clientdata(client); /* COS17_R10_W2_CAM_EEPROM_DEV_FIX */\n"
                "\tstruct cam_eeprom_soc_private  *soc_private;\n"
                "\tstruct cam_hw_soc_info         *soc_info;\n"
                "\n"
                "\tif (!e_ctrl) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"eeprom device is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsoc_private =\n"
                "\t\t(struct cam_eeprom_soc_private *)e_ctrl->soc_info.soc_private;\n"
                "\tif (!soc_private) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"soc_info.soc_private is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tCAM_INFO(CAM_EEPROM, \"i2c driver remove invoked\");\n"
                "\tsoc_info = &e_ctrl->soc_info;\n"
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tif (soc_info->clk[i])\n"
                "\t\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tmutex_lock(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_eeprom_shutdown(e_ctrl);\n"
                "\tmutex_unlock(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_unregister_subdev(&(e_ctrl->v4l2_dev_str));\n"
                "\tmutex_destroy(&(e_ctrl->eeprom_mutex));\n"
                "\tkfree(soc_private->power_info.gpio_num_info);\n"
                "\tsoc_private->power_info.gpio_num_info = NULL;\n"
                "\tkfree(soc_private);\n"
                "\tv4l2_set_subdevdata(&e_ctrl->v4l2_dev_str.sd, NULL);\n"
                "\tkfree(e_ctrl);\n",
            ),
            (
                "\tv4l2_set_subdevdata(&e_ctrl->v4l2_dev_str.sd, e_ctrl);\n"
                "\treturn rc;\n"
                "\n"
                "board_free:\n",
                "\tv4l2_set_subdevdata(&e_ctrl->v4l2_dev_str.sd, e_ctrl);\n"
                "\tspi_set_drvdata(spi, &e_ctrl->v4l2_dev_str.sd);\n"
                "\treturn rc;\n"
                "\n"
                "board_free:\n",
            ),
            (
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tmutex_lock(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_eeprom_shutdown(e_ctrl);\n"
                "\tmutex_unlock(&(e_ctrl->eeprom_mutex));\n"
                "\tmutex_destroy(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_unregister_subdev(&(e_ctrl->v4l2_dev_str));\n"
                "\tkfree(e_ctrl->io_master_info.spi_client);\n",
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tif (soc_info->clk[i])\n"
                "\t\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tmutex_lock(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_eeprom_shutdown(e_ctrl);\n"
                "\tmutex_unlock(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_unregister_subdev(&(e_ctrl->v4l2_dev_str));\n"
                "\tmutex_destroy(&(e_ctrl->eeprom_mutex));\n"
                "\tkfree(e_ctrl->io_master_info.spi_client);\n",
            ),
            (
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tmutex_lock(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_eeprom_shutdown(e_ctrl);\n"
                "\tmutex_unlock(&(e_ctrl->eeprom_mutex));\n"
                "\tmutex_destroy(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_unregister_subdev(&(e_ctrl->v4l2_dev_str));\n"
                "\tkfree(soc_info->soc_private);\n"
                "\tkfree(e_ctrl->io_master_info.cci_client);\n",
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tif (soc_info->clk[i])\n"
                "\t\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tmutex_lock(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_eeprom_shutdown(e_ctrl);\n"
                "\tmutex_unlock(&(e_ctrl->eeprom_mutex));\n"
                "\tcam_unregister_subdev(&(e_ctrl->v4l2_dev_str));\n"
                "\tmutex_destroy(&(e_ctrl->eeprom_mutex));\n"
                "\tif (soc_info->soc_private) {\n"
                "\t\tstruct cam_eeprom_soc_private *soc_priv =\n"
                "\t\t\tsoc_info->soc_private;\n"
                "\t\tkfree(soc_priv->power_info.gpio_num_info);\n"
                "\t\tsoc_priv->power_info.gpio_num_info = NULL;\n"
                "\t}\n"
                "\tkfree(soc_info->soc_private);\n"
                "\tkfree(e_ctrl->io_master_info.cci_client);\n",
            ),
            (
                "\trc = spi_register_driver(&cam_eeprom_spi_driver);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"spi_register_driver failed rc = %d\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = i2c_add_driver(&cam_eeprom_i2c_driver);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"i2c_add_driver failed rc = %d\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\trc = spi_register_driver(&cam_eeprom_spi_driver);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"spi_register_driver failed rc = %d\", rc);\n"
                "\t\tplatform_driver_unregister(&cam_eeprom_platform_driver);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = i2c_add_driver(&cam_eeprom_i2c_driver);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"i2c_add_driver failed rc = %d\", rc);\n"
                "\t\tspi_unregister_driver(&cam_eeprom_spi_driver);\n"
                "\t\tplatform_driver_unregister(&cam_eeprom_platform_driver);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 12. techpack/camera/drivers/cam_sensor_module/cam_eeprom/cam_eeprom_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_eeprom/cam_eeprom_core.c",
        "/* COS17_R10_W2_CAM_EEPROM_CORE_FIX */",
        "cam_eeprom_core.c fix double-vfree, handle leak, 12B poll OOB read, list corruption, infinite loop, num_io_configs OOB, and power state leaks",
        [
            (
                "\tvfree(e_ctrl->cal_data.mapdata);\n"
                "\tvfree(e_ctrl->cal_data.map);\n"
                "\te_ctrl->cal_data.num_data = 0;\n"
                "\te_ctrl->cal_data.num_map = 0;\n"
                "\te_ctrl->cam_eeprom_state = CAM_EEPROM_ACQUIRE;\n",
                "\tvfree(e_ctrl->cal_data.mapdata); /* COS17_R10_W2_CAM_EEPROM_CORE_FIX */\n"
                "\te_ctrl->cal_data.mapdata = NULL;\n"
                "\tvfree(e_ctrl->cal_data.map);\n"
                "\te_ctrl->cal_data.map = NULL;\n"
                "\te_ctrl->cal_data.num_data = 0;\n"
                "\te_ctrl->cal_data.num_map = 0;\n"
                "\te_ctrl->cam_eeprom_state = CAM_EEPROM_ACQUIRE;\n",
            ),
            (
                "\tif (copy_to_user(u64_to_user_ptr(cmd->handle),\n"
                "\t\t&eeprom_acq_dev, sizeof(struct cam_sensor_acquire_dev))) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"EEPROM:ACQUIRE_DEV: copy to user failed\");\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\tif (copy_to_user(u64_to_user_ptr(cmd->handle),\n"
                "\t\t&eeprom_acq_dev, sizeof(struct cam_sensor_acquire_dev))) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"EEPROM:ACQUIRE_DEV: copy to user failed\");\n"
                "\t\tcam_destroy_device_hdl(eeprom_acq_dev.device_handle);\n"
                "\t\te_ctrl->bridge_intf.device_hdl = -1;\n"
                "\t\te_ctrl->bridge_intf.session_hdl = -1;\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\telse if (cmm_hdr->cmd_type == CAMERA_SENSOR_CMD_TYPE_WAIT)\n"
                "\t\tvalidate_size = sizeof(struct cam_cmd_unconditional_wait);\n"
                "\n"
                "\tif (remain_buf_len < validate_size ||\n"
                "\t    *num_map >= (MSM_EEPROM_MAX_MEM_MAP_CNT *\n"
                "\t\tMSM_EEPROM_MEMORY_MAP_MAX_SIZE)) {\n",
                "\telse if (cmm_hdr->cmd_type == CAMERA_SENSOR_CMD_TYPE_WAIT)\n"
                "\t\tvalidate_size = (generic_op_code == CAMERA_SENSOR_WAIT_OP_COND) ?\n"
                "\t\t\tsizeof(struct cam_cmd_conditional_wait) :\n"
                "\t\t\tsizeof(struct cam_cmd_unconditional_wait);\n"
                "\n"
                "\tif (*num_map < 0 || remain_buf_len < validate_size ||\n"
                "\t    *num_map >= (MSM_EEPROM_MAX_MEM_MAP_CNT *\n"
                "\t\tMSM_EEPROM_MEMORY_MAP_MAX_SIZE)) {\n",
            ),
            (
                "\t\tif (payload_count >= U32_MAX - data->num_data) {\n",
                "\t\tif (payload_count < 0 ||\n"
                "\t\t\t(uint32_t)payload_count >= U32_MAX - data->num_data) {\n",
            ),
            (
                "\t\t\tmap[*num_map].poll.valid_size = 1;\n"
                "\t\t}\n"
                "\t\tcmd_buf += cmd_length_in_bytes / sizeof(int32_t);\n",
                "\t\t\tmap[*num_map].poll.valid_size = 1;\n"
                "\t\t} else {\n"
                "\t\t\tCAM_ERR(CAM_EEPROM, \"Invalid wait op_code %u\",\n"
                "\t\t\t\tgeneric_op_code);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tcmd_buf += cmd_length_in_bytes / sizeof(int32_t);\n",
            ),
            (
                "deallocate_i2c_list:\n"
                "\tkfree(i2c_list);\n"
                "\treturn rc;\n",
                "deallocate_i2c_list:\n"
                "\tlist_del(&(i2c_list->list));\n"
                "\tkfree(i2c_list->seq_settings.reg_data);\n"
                "\tkfree(i2c_list);\n"
                "\treturn rc;\n",
            ),
            (
                "\t\tif (generic_op_code ==\n"
                "\t\t\tCAMERA_SENSOR_WAIT_OP_HW_UCND)\n"
                "\t\t\ti2c_list->i2c_settings.reg_setting[offset - 1].delay =\n"
                "\t\t\t\tcmd_uncond_wait->delay;\n",
                "\t\tif (generic_op_code ==\n"
                "\t\t\tCAMERA_SENSOR_WAIT_OP_HW_UCND) {\n"
                "\t\t\tif (!i2c_list->i2c_settings.reg_setting ||\n"
                "\t\t\t\toffset > i2c_list->i2c_settings.size)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\ti2c_list->i2c_settings.reg_setting[offset - 1].delay =\n"
                "\t\t\t\tcmd_uncond_wait->delay;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\tdefault:\n"
                "\t\t\t\tCAM_ERR(CAM_EEPROM,\n"
                "\t\t\t\t\t\"Invalid Cmd_type rxed: %d\\n\",\n"
                "\t\t\t\t\tcmm_hdr->cmd_type);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tbreak;\n",
                "\t\t\tdefault:\n"
                "\t\t\t\tCAM_ERR(CAM_EEPROM,\n"
                "\t\t\t\t\t\"Invalid Cmd_type rxed: %d\\n\",\n"
                "\t\t\t\t\tcmm_hdr->cmd_type);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto end;\n",
            ),
            (
                "\t\trc = cam_packet_util_validate_cmd_desc(&cmd_desc[i]);\n"
                "\t\tif (rc)\n"
                "\t\t\treturn rc;\n"
                "\n"
                "\t\ttotal_cmd_buf_in_bytes = cmd_desc[i].length;\n"
                "\t\tprocessed_cmd_buf_in_bytes = 0;\n"
                "\t\tif (!total_cmd_buf_in_bytes)\n"
                "\t\t\tcontinue;\n"
                "\t\trc = cam_mem_get_cpu_buf(cmd_desc[i].mem_handle,\n"
                "\t\t\t&generic_pkt_addr, &pkt_len);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_EEPROM, \"Failed to get cpu buf\");\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "\t\trc = cam_packet_util_validate_cmd_desc(&cmd_desc[i]);\n"
                "\t\tif (rc) {\n"
                "\t\t\tvfree(e_ctrl->cal_data.map);\n"
                "\t\t\te_ctrl->cal_data.map = NULL;\n"
                "\t\t\te_ctrl->cal_data.num_map = 0;\n"
                "\t\t\te_ctrl->cal_data.num_data = 0;\n"
                "\t\t\tkfree(power_info->power_setting);\n"
                "\t\t\tkfree(power_info->power_down_setting);\n"
                "\t\t\tpower_info->power_setting = NULL;\n"
                "\t\t\tpower_info->power_down_setting = NULL;\n"
                "\t\t\tpower_info->power_setting_size = 0;\n"
                "\t\t\tpower_info->power_down_setting_size = 0;\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\n"
                "\t\ttotal_cmd_buf_in_bytes = cmd_desc[i].length;\n"
                "\t\tprocessed_cmd_buf_in_bytes = 0;\n"
                "\t\tif (!total_cmd_buf_in_bytes)\n"
                "\t\t\tcontinue;\n"
                "\t\trc = cam_mem_get_cpu_buf(cmd_desc[i].mem_handle,\n"
                "\t\t\t&generic_pkt_addr, &pkt_len);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_EEPROM, \"Failed to get cpu buf\");\n"
                "\t\t\tvfree(e_ctrl->cal_data.map);\n"
                "\t\t\te_ctrl->cal_data.map = NULL;\n"
                "\t\t\te_ctrl->cal_data.num_map = 0;\n"
                "\t\t\te_ctrl->cal_data.num_data = 0;\n"
                "\t\t\tkfree(power_info->power_setting);\n"
                "\t\t\tkfree(power_info->power_down_setting);\n"
                "\t\t\tpower_info->power_setting = NULL;\n"
                "\t\t\tpower_info->power_down_setting = NULL;\n"
                "\t\t\tpower_info->power_setting_size = 0;\n"
                "\t\t\tpower_info->power_down_setting_size = 0;\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\t\tmap[num_map + 1].saddr = i2c_info->slave_addr;\n"
                "\t\t\t\trc = cam_eeprom_update_slaveInfo(e_ctrl,\n"
                "\t\t\t\t\tcmd_buf);\n",
                "\t\t\t\tmap[num_map + 1].saddr = i2c_info->slave_addr;\n"
                "\t\t\t\trc = cam_eeprom_update_slaveInfo(e_ctrl,\n"
                "\t\t\t\t\tcmd_buf);\n"
                "\t\t\t\tif (rc) {\n"
                "\t\t\t\t\tCAM_ERR(CAM_EEPROM, \"update_slaveInfo failed %d\", rc);\n"
                "\t\t\t\t\tgoto end;\n"
                "\t\t\t\t}\n",
            ),
            (
                "\t\t\t\tnum_map++;\n"
                "\t\t\t\trc = cam_eeprom_parse_memory_map(\n"
                "\t\t\t\t\t&e_ctrl->cal_data, cmd_buf,\n"
                "\t\t\t\t\ttotal_cmd_buf_in_bytes,\n"
                "\t\t\t\t\t&cmd_length_in_bytes, &num_map,\n"
                "\t\t\t\t\t(remain_len -\n"
                "\t\t\t\t\tprocessed_cmd_buf_in_bytes));\n"
                "\t\t\t\tprocessed_cmd_buf_in_bytes +=\n"
                "\t\t\t\t\tcmd_length_in_bytes;\n"
                "\t\t\t\tcmd_buf += cmd_length_in_bytes/sizeof(uint32_t);\n",
                "\t\t\t\tnum_map++;\n"
                "\t\t\t\tcmd_length_in_bytes = 0;\n"
                "\t\t\t\trc = cam_eeprom_parse_memory_map(\n"
                "\t\t\t\t\t&e_ctrl->cal_data, cmd_buf,\n"
                "\t\t\t\t\ttotal_cmd_buf_in_bytes,\n"
                "\t\t\t\t\t&cmd_length_in_bytes, &num_map,\n"
                "\t\t\t\t\t(remain_len -\n"
                "\t\t\t\t\tprocessed_cmd_buf_in_bytes));\n"
                "\t\t\t\tif (rc < 0 || !cmd_length_in_bytes) {\n"
                "\t\t\t\t\tif (!rc)\n"
                "\t\t\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\t\tgoto end;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tprocessed_cmd_buf_in_bytes +=\n"
                "\t\t\t\t\tcmd_length_in_bytes;\n"
                "\t\t\t\tcmd_buf += cmd_length_in_bytes/sizeof(uint32_t);\n",
            ),
            (
                "end:\n"
                "\tcam_mem_put_cpu_buf(cmd_desc[i].mem_handle);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "/**\n"
                " * cam_eeprom_get_cal_data",
                "end:\n"
                "\tvfree(e_ctrl->cal_data.map);\n"
                "\te_ctrl->cal_data.map = NULL;\n"
                "\te_ctrl->cal_data.num_map = 0;\n"
                "\te_ctrl->cal_data.num_data = 0;\n"
                "\tkfree(power_info->power_setting);\n"
                "\tkfree(power_info->power_down_setting);\n"
                "\tpower_info->power_setting = NULL;\n"
                "\tpower_info->power_down_setting = NULL;\n"
                "\tpower_info->power_setting_size = 0;\n"
                "\tpower_info->power_down_setting_size = 0;\n"
                "\tcam_mem_put_cpu_buf(cmd_desc[i].mem_handle);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "/**\n"
                " * cam_eeprom_get_cal_data",
            ),
            (
                "\tio_cfg = (struct cam_buf_io_cfg *) ((uint8_t *)\n"
                "\t\t&csl_packet->payload +\n"
                "\t\tcsl_packet->io_configs_offset);\n"
                "\tplane_offset = io_cfg->offsets[0];\n"
                "\tmem_handle   = io_cfg->mem_handle[0];\n",
                "\tif (!csl_packet->num_io_configs ||\n"
                "\t\t!e_ctrl->cal_data.mapdata || !e_ctrl->cal_data.num_data) {\n"
                "\t\tCAM_ERR(CAM_EEPROM, \"Invalid io_configs or empty cal_data\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tio_cfg = (struct cam_buf_io_cfg *) ((uint8_t *)\n"
                "\t\t&csl_packet->payload +\n"
                "\t\tcsl_packet->io_configs_offset);\n"
                "\tplane_offset = io_cfg->offsets[0];\n"
                "\tmem_handle   = io_cfg->mem_handle[0];\n",
            ),
            (
                "\t\t\trc = cam_eeprom_get_cal_data(e_ctrl, csl_packet);\n"
                "\t\t\tvfree(e_ctrl->cal_data.mapdata);\n"
                "\t\t\tvfree(e_ctrl->cal_data.map);\n"
                "\t\t\te_ctrl->cal_data.num_data = 0;\n"
                "\t\t\te_ctrl->cal_data.num_map = 0;\n",
                "\t\t\trc = cam_eeprom_get_cal_data(e_ctrl, csl_packet);\n"
                "\t\t\tvfree(e_ctrl->cal_data.mapdata);\n"
                "\t\t\te_ctrl->cal_data.mapdata = NULL;\n"
                "\t\t\tvfree(e_ctrl->cal_data.map);\n"
                "\t\t\te_ctrl->cal_data.map = NULL;\n"
                "\t\t\te_ctrl->cal_data.num_data = 0;\n"
                "\t\t\te_ctrl->cal_data.num_map = 0;\n",
            ),
            (
                "\t\t\t} else {\n"
                "\t\t\t\trc = cam_eeprom_get_cal_data(e_ctrl, csl_packet);\n"
                "\t\t\t\trc = cam_eeprom_power_down(e_ctrl);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n",
                "\t\t\t} else {\n"
                "\t\t\t\tint32_t pd_rc;\n"
                "\n"
                "\t\t\t\trc = cam_eeprom_get_cal_data(e_ctrl, csl_packet);\n"
                "\t\t\t\tpd_rc = cam_eeprom_power_down(e_ctrl);\n"
                "\t\t\t\tif (!rc)\n"
                "\t\t\t\t\trc = pd_rc;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\te_ctrl->cam_eeprom_state = CAM_EEPROM_ACQUIRE;\n"
                "\t\tvfree(e_ctrl->cal_data.mapdata);\n"
                "\t\tvfree(e_ctrl->cal_data.map);\n"
                "\t\tkfree(power_info->power_setting);\n",
                "\t\te_ctrl->cam_eeprom_state = CAM_EEPROM_ACQUIRE;\n"
                "\t\tvfree(e_ctrl->cal_data.mapdata);\n"
                "\t\te_ctrl->cal_data.mapdata = NULL;\n"
                "\t\tvfree(e_ctrl->cal_data.map);\n"
                "\t\te_ctrl->cal_data.map = NULL;\n"
                "\t\tkfree(power_info->power_setting);\n",
            ),
            (
                "\t\trc = camera_io_dev_erase(&e_ctrl->io_master_info,\n"
                "\t\t\te_ctrl->eebin_info.start_address,\n"
                "\t\t\te_ctrl->eebin_info.size);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_EEPROM, \"Failed in erase : %d\", rc);\n"
                "\t\t\tcam_mem_put_cpu_buf(dev_config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* Buffer time margin */\n"
                "\t\tusleep_range(10*1000, 11*1000);\n"
                "\n"
                "\t\trc = cam_eeprom_write(e_ctrl);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_EEPROM, \"Failed: rc : %d\", rc);\n"
                "\t\t\tcam_mem_put_cpu_buf(dev_config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "\t\trc = camera_io_dev_erase(&e_ctrl->io_master_info,\n"
                "\t\t\te_ctrl->eebin_info.start_address,\n"
                "\t\t\te_ctrl->eebin_info.size);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_EEPROM, \"Failed in erase : %d\", rc);\n"
                "\t\t\tcam_eeprom_power_down(e_ctrl);\n"
                "\t\t\tcam_mem_put_cpu_buf(dev_config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* Buffer time margin */\n"
                "\t\tusleep_range(10*1000, 11*1000);\n"
                "\n"
                "\t\trc = cam_eeprom_write(e_ctrl);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_EEPROM, \"Failed: rc : %d\", rc);\n"
                "\t\t\tcam_eeprom_power_down(e_ctrl);\n"
                "\t\t\tcam_mem_put_cpu_buf(dev_config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "memdata_free:\n"
                "\tvfree(e_ctrl->cal_data.mapdata);\n"
                "error:\n"
                "\tcam_mem_put_cpu_buf(dev_config.packet_handle);\n"
                "\tkfree(power_info->power_setting);\n"
                "\tkfree(power_info->power_down_setting);\n"
                "\tpower_info->power_setting = NULL;\n"
                "\tpower_info->power_down_setting = NULL;\n"
                "\tvfree(e_ctrl->cal_data.map);\n"
                "\te_ctrl->cal_data.num_data = 0;\n",
                "memdata_free:\n"
                "\tvfree(e_ctrl->cal_data.mapdata);\n"
                "\te_ctrl->cal_data.mapdata = NULL;\n"
                "error:\n"
                "\tcam_mem_put_cpu_buf(dev_config.packet_handle);\n"
                "\tkfree(power_info->power_setting);\n"
                "\tkfree(power_info->power_down_setting);\n"
                "\tpower_info->power_setting = NULL;\n"
                "\tpower_info->power_down_setting = NULL;\n"
                "\tpower_info->power_setting_size = 0;\n"
                "\tpower_info->power_down_setting_size = 0;\n"
                "\tvfree(e_ctrl->cal_data.map);\n"
                "\te_ctrl->cal_data.map = NULL;\n"
                "\te_ctrl->cal_data.num_data = 0;\n",
            ),
            (
                "\tdefault:\n"
                "\t\tCAM_DBG(CAM_EEPROM, \"invalid opcode\");\n"
                "\t\tbreak;\n",
                "\tdefault:\n"
                "\t\tCAM_DBG(CAM_EEPROM, \"invalid opcode\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tbreak;\n",
            ),
        ],
    )

    # =========================================================================
    # 13. techpack/camera/drivers/cam_sensor_module/cam_flash/cam_flash_soc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_flash/cam_flash_soc.c",
        "/* COS17_R10_W2_CAM_FLASH_SOC_FIX */",
        "cam_flash_soc.c guard NULL soc_private, fix LED count logs, and unregister triggers on DT error",
        [
            (
                "\tsoc_private = fctrl->soc_info.soc_private;\n"
                "\n"
                "\tif (fctrl->switch_trigger) {\n",
                "\tsoc_private = fctrl->soc_info.soc_private; /* COS17_R10_W2_CAM_FLASH_SOC_FIX */\n"
                "\tif (!soc_private)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (fctrl->switch_trigger) {\n",
            ),
            (
                "\t\tif (fctrl->flash_num_sources > CAM_FLASH_MAX_LED_TRIGGERS) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Invalid LED count: %d\", count);\n",
                "\t\tif (fctrl->flash_num_sources > CAM_FLASH_MAX_LED_TRIGGERS) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Invalid LED count: %d\",\n"
                "\t\t\t\tfctrl->flash_num_sources);\n",
            ),
            (
                "\t\tif (fctrl->torch_num_sources > CAM_FLASH_MAX_LED_TRIGGERS) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Invalid LED count: %d\", count);\n",
                "\t\tif (fctrl->torch_num_sources > CAM_FLASH_MAX_LED_TRIGGERS) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Invalid LED count: %d\",\n"
                "\t\t\t\tfctrl->torch_num_sources);\n",
            ),
            (
                "free_soc_private:\n"
                "\tkfree(soc_info->soc_private);\n"
                "\tsoc_info->soc_private = NULL;\n",
                "free_soc_private:\n"
                "\tcam_flash_put_source_node_data(fctrl);\n"
                "\tkfree(soc_info->soc_private);\n"
                "\tsoc_info->soc_private = NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 14. techpack/camera/drivers/cam_sensor_module/cam_flash/cam_flash_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_flash/cam_flash_dev.c",
        "/* COS17_R10_W2_CAM_FLASH_DEV_FIX */",
        "cam_flash_dev.c fix copy errno/handle leak, NULL guard, of_node_put, remove/unbind/probe leaks, and init unwind",
        [
            (
                "\t\trc = copy_from_user(&flash_acq_dev,\n"
                "\t\t\tu64_to_user_ptr(cmd->handle),\n"
                "\t\t\tsizeof(flash_acq_dev));\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Failed Copying from User\");\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
                "\t\trc = copy_from_user(&flash_acq_dev, /* COS17_R10_W2_CAM_FLASH_DEV_FIX */\n"
                "\t\t\tu64_to_user_ptr(cmd->handle),\n"
                "\t\t\tsizeof(flash_acq_dev));\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Failed Copying from User\");\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Failed Copy to User with rc = %d\",\n"
                "\t\t\t\trc);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Failed Copy to User with rc = %d\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tcam_destroy_device_hdl(flash_acq_dev.device_handle);\n"
                "\t\t\tfctrl->bridge_intf.device_hdl = -1;\n"
                "\t\t\tfctrl->bridge_intf.session_hdl = -1;\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
            ),
            (
                "\tfctrl = v4l2_get_subdevdata(sd);\n"
                "\tsoc_private = fctrl->soc_info.soc_private;\n",
                "\tfctrl = v4l2_get_subdevdata(sd);\n"
                "\tif (!fctrl) {\n"
                "\t\tCAM_ERR(CAM_FLASH, \"fctrl is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tsoc_private = fctrl->soc_info.soc_private;\n",
            ),
            (
                "\tCAM_INFO(CAM_FLASH, \"i2c driver remove invoked\");\n"
                "\t/*Free Allocated Mem */\n"
                "\tkfree(fctrl->i2c_data.per_frame);\n"
                "\tfctrl->i2c_data.per_frame = NULL;\n"
                "\tkfree(fctrl);\n",
                "\tCAM_INFO(CAM_FLASH, \"i2c driver remove invoked\");\n"
                "\tif (fctrl->bridge_intf.ops.get_dev_info) {\n"
                "\t\tmutex_lock(&fctrl->flash_mutex);\n"
                "\t\tcam_flash_shutdown(fctrl);\n"
                "\t\tmutex_unlock(&fctrl->flash_mutex);\n"
                "\t\tcam_unregister_subdev(&(fctrl->v4l2_dev_str));\n"
                "\t\tmutex_destroy(&fctrl->flash_mutex);\n"
                "\t}\n"
                "\tcam_flash_put_source_node_data(fctrl);\n"
                "\t/*Free Allocated Mem */\n"
                "\tkfree(fctrl->power_info.gpio_num_info);\n"
                "\tfctrl->power_info.gpio_num_info = NULL;\n"
                "\tkfree(fctrl->io_master_info.cci_client);\n"
                "\tfctrl->io_master_info.cci_client = NULL;\n"
                "\tkfree(fctrl->soc_info.soc_private);\n"
                "\tfctrl->soc_info.soc_private = NULL;\n"
                "\tkfree(fctrl->i2c_data.per_frame);\n"
                "\tfctrl->i2c_data.per_frame = NULL;\n"
                "\tv4l2_set_subdevdata(&fctrl->v4l2_dev_str.sd, NULL);\n"
                "\tkfree(fctrl);\n",
            ),
            (
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH,\n"
                "\t\t\t\t\"failed: cam_flash_init_default_params rc %d\",\n"
                "\t\t\t\trc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\n"
                "\t\tof_parent = of_get_parent(pdev->dev.of_node);\n"
                "\t\tif (of_property_read_u32(of_parent, \"cell-index\",\n"
                "\t\t\t\t&fctrl->cci_num) < 0)\n"
                "\t\t/* Set default master 0 */\n"
                "\t\t\tfctrl->cci_num = CCI_DEVICE_0;\n"
                "\n"
                "\t\tfctrl->io_master_info.cci_client->cci_device = fctrl->cci_num;\n"
                "\t\tCAM_DBG(CAM_FLASH, \"cci-index %d\", fctrl->cci_num, rc);\n"
                "\n"
                "\t\tsoc_info = &fctrl->soc_info;\n"
                "\t\trc = cam_sensor_util_init_gpio_pin_tbl(soc_info,\n"
                "\t\t\t&fctrl->power_info.gpio_num_info);\n"
                "\t\tif ((rc < 0) || (!fctrl->power_info.gpio_num_info)) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"No/Error Flash GPIOs\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\trc = cam_sensor_util_regulator_powerup(soc_info);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"regulator power up for flash failed %d\",  rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH,\n"
                "\t\t\t\t\"failed: cam_flash_init_default_params rc %d\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tgoto free_after_powerup;\n"
                "\t\t}\n"
                "\n"
                "\t\tof_parent = of_get_parent(pdev->dev.of_node);\n"
                "\t\tif (!of_parent || of_property_read_u32(of_parent, \"cell-index\",\n"
                "\t\t\t\t&fctrl->cci_num) < 0)\n"
                "\t\t/* Set default master 0 */\n"
                "\t\t\tfctrl->cci_num = CCI_DEVICE_0;\n"
                "\t\tof_node_put(of_parent);\n"
                "\n"
                "\t\tfctrl->io_master_info.cci_client->cci_device = fctrl->cci_num;\n"
                "\t\tCAM_DBG(CAM_FLASH, \"cci-index %d\", fctrl->cci_num);\n"
                "\n"
                "\t\tsoc_info = &fctrl->soc_info;\n"
                "\t\trc = cam_sensor_util_init_gpio_pin_tbl(soc_info,\n"
                "\t\t\t&fctrl->power_info.gpio_num_info);\n"
                "\t\tif ((rc < 0) || (!fctrl->power_info.gpio_num_info)) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"No/Error Flash GPIOs\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto free_after_powerup;\n"
                "\t\t}\n"
                "\t\trc = cam_sensor_util_regulator_powerup(soc_info);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"regulator power up for flash failed %d\",  rc);\n"
                "\t\t\tgoto free_after_powerup;\n"
                "\t\t}\n",
            ),
            (
                "free_resource:\n"
                "\tkfree(fctrl->i2c_data.per_frame);\n"
                "\tkfree(fctrl->soc_info.soc_private);\n"
                "\tcam_soc_util_release_platform_resource(&fctrl->soc_info);\n"
                "\tfctrl->i2c_data.per_frame = NULL;\n"
                "\tfctrl->soc_info.soc_private = NULL;\n"
                "\tkfree(fctrl);\n"
                "\tfctrl = NULL;\n"
                "\treturn rc;\n",
                "free_resource:\n"
                "\tcam_flash_put_source_node_data(fctrl);\n"
                "\tkfree(fctrl->power_info.gpio_num_info);\n"
                "\tkfree(fctrl->i2c_data.per_frame);\n"
                "\tkfree(fctrl->soc_info.soc_private);\n"
                "\tcam_soc_util_release_platform_resource(&fctrl->soc_info);\n"
                "\tfctrl->i2c_data.per_frame = NULL;\n"
                "\tfctrl->soc_info.soc_private = NULL;\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tkfree(fctrl);\n"
                "\tfctrl = NULL;\n"
                "\treturn rc;\n"
                "free_after_powerup:\n"
                "\tcam_flash_put_source_node_data(fctrl);\n"
                "\tkfree(fctrl->power_info.gpio_num_info);\n"
                "\tkfree(fctrl->io_master_info.cci_client);\n"
                "\tkfree(fctrl->i2c_data.per_frame);\n"
                "\tkfree(fctrl->soc_info.soc_private);\n"
                "\tcam_soc_util_release_platform_resource(&fctrl->soc_info);\n"
                "\tfctrl->soc_info.soc_private = NULL;\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tkfree(fctrl);\n"
                "\treturn rc;\n",
            ),
            (
                "\tcam_unregister_subdev(&(fctrl->v4l2_dev_str));\n"
                "\tcam_flash_put_source_node_data(fctrl);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tv4l2_set_subdevdata(&fctrl->v4l2_dev_str.sd, NULL);\n"
                "\tkfree(fctrl);\n",
                "\tcam_unregister_subdev(&(fctrl->v4l2_dev_str));\n"
                "\tmutex_destroy(&fctrl->flash_mutex);\n"
                "\tcam_flash_put_source_node_data(fctrl);\n"
                "\tkfree(fctrl->power_info.gpio_num_info);\n"
                "\tkfree(fctrl->io_master_info.cci_client);\n"
                "\tkfree(fctrl->i2c_data.per_frame);\n"
                "\tkfree(fctrl->soc_info.soc_private);\n"
                "\tcam_soc_util_release_platform_resource(&fctrl->soc_info);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tv4l2_set_subdevdata(&fctrl->v4l2_dev_str.sd, NULL);\n"
                "\tkfree(fctrl);\n",
            ),
            (
                "\tif (!soc_info->gpio_data->cam_gpio_common_tbl_size) {\n"
                "\t\tCAM_DBG(CAM_FLASH, \"No GPIO found\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!soc_info->gpio_data->cam_gpio_common_tbl_size) {\n"
                "\t\tCAM_DBG(CAM_FLASH, \"No GPIO found\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_ctrl;\n"
                "\t}\n",
            ),
            (
                "free_ctrl:\n"
                "\tkfree(fctrl);\n"
                "\tfctrl = NULL;\n"
                "\treturn rc;\n",
                "free_ctrl:\n"
                "\tcam_flash_put_source_node_data(fctrl);\n"
                "\tkfree(fctrl->power_info.gpio_num_info);\n"
                "\tkfree(fctrl->io_master_info.cci_client);\n"
                "\tkfree(fctrl->soc_info.soc_private);\n"
                "\tcam_soc_util_release_platform_resource(&fctrl->soc_info);\n"
                "\tclient->dev.driver_data = NULL;\n"
                "\tkfree(fctrl);\n"
                "\tfctrl = NULL;\n"
                "\treturn rc;\n",
            ),
            (
                "\trc = i2c_add_driver(&cam_flash_i2c_driver);\n"
                "\tif (rc < 0)\n"
                "\t\tCAM_ERR(CAM_FLASH, \"i2c_add_driver failed rc: %d\", rc);\n"
                "\n"
                "\treturn rc;\n",
                "\trc = i2c_add_driver(&cam_flash_i2c_driver);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_FLASH, \"i2c_add_driver failed rc: %d\", rc);\n"
                "\t\tplatform_driver_unregister(&cam_flash_platform_driver);\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 15. techpack/camera/drivers/cam_sensor_module/cam_flash/cam_flash_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_flash/cam_flash_core.c",
        "/* COS17_R10_W2_CAM_FLASH_CORE_FIX */",
        "cam_flash_core.c NULL guards, signed req_id diff, remain_len/num_cmd_buf/cmd_desc validation, request cleanup, and device_hdl != -1 typo",
        [
            (
                "\tfctrl = (struct cam_flash_ctrl *) cam_get_device_priv(flush->dev_hdl);\n",
                "\tif (!flush) /* COS17_R10_W2_CAM_FLASH_CORE_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\tfctrl = (struct cam_flash_ctrl *) cam_get_device_priv(flush->dev_hdl);\n",
            ),
            (
                "\t\tif (top < req_id) {\n"
                "\t\t\tif ((((top % MAX_PER_FRAME_ARRAY) - (req_id %\n"
                "\t\t\t\tMAX_PER_FRAME_ARRAY)) >= BATCH_SIZE_MAX) ||\n"
                "\t\t\t\t(((top % MAX_PER_FRAME_ARRAY) - (req_id %\n"
                "\t\t\t\tMAX_PER_FRAME_ARRAY)) <= -BATCH_SIZE_MAX))\n"
                "\t\t\t\tdel_req_id = req_id;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!del_req_id)\n"
                "\t\t\treturn rc;\n",
                "\t\tif (top < req_id) {\n"
                "\t\t\tint64_t diff = (int64_t)(top % MAX_PER_FRAME_ARRAY) -\n"
                "\t\t\t\t(int64_t)(req_id % MAX_PER_FRAME_ARRAY);\n"
                "\t\t\tif ((diff >= BATCH_SIZE_MAX) || (diff <= -BATCH_SIZE_MAX))\n"
                "\t\t\t\tdel_req_id = req_id;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!del_req_id)\n"
                "\t\t\treturn rc;\n",
            ),
            (
                "\t\tif (top < req_id) {\n"
                "\t\t\tif ((((top % MAX_PER_FRAME_ARRAY) - (req_id %\n"
                "\t\t\t\tMAX_PER_FRAME_ARRAY)) >= BATCH_SIZE_MAX) ||\n"
                "\t\t\t\t(((top % MAX_PER_FRAME_ARRAY) - (req_id %\n"
                "\t\t\t\tMAX_PER_FRAME_ARRAY)) <= -BATCH_SIZE_MAX))\n"
                "\t\t\t\tdel_req_id = req_id;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!del_req_id)\n"
                "\t\t\treturn 0;\n",
                "\t\tif (top < req_id) {\n"
                "\t\t\tint64_t diff = (int64_t)(top % MAX_PER_FRAME_ARRAY) -\n"
                "\t\t\t\t(int64_t)(req_id % MAX_PER_FRAME_ARRAY);\n"
                "\t\t\tif ((diff >= BATCH_SIZE_MAX) || (diff <= -BATCH_SIZE_MAX))\n"
                "\t\t\t\tdel_req_id = req_id;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!del_req_id)\n"
                "\t\t\treturn 0;\n",
            ),
            (
                "\t\t\tcase CAMERA_SENSOR_FLASH_CMD_TYPE_INIT_INFO:\n"
                "\t\t\t\tif (len_of_buffer <\n"
                "\t\t\t\t\tsizeof(struct cam_flash_init)) {\n",
                "\t\t\tcase CAMERA_SENSOR_FLASH_CMD_TYPE_INIT_INFO:\n"
                "\t\t\t\tif (remain_len < processed_cmd_buf_in_bytes ||\n"
                "\t\t\t\t\t(remain_len - processed_cmd_buf_in_bytes) <\n"
                "\t\t\t\t\tsizeof(struct cam_flash_init)) {\n",
            ),
            (
                "\t\tif (i2c_reg_settings->is_settings_valid == true) {\n"
                "\t\t\tCAM_DBG(CAM_FLASH, \"settings already valid\");\n"
                "\t\t\ti2c_reg_settings->request_id = 0;\n"
                "\t\t\ti2c_reg_settings->is_settings_valid = false;\n"
                "\t\t\tgoto update_req_mgr;\n"
                "\t\t}\n"
                "\t\ti2c_reg_settings->is_settings_valid = true;\n"
                "\t\ti2c_reg_settings->request_id =\n"
                "\t\t\tcsl_packet->header.request_id;\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_sensor_i2c_command_parser(\n"
                "\t\t\t&fctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings, cmd_desc, 1, NULL);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH,\n"
                "\t\t\t\"Failed in parsing i2c packets\");\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "\t\tif (i2c_reg_settings->is_settings_valid == true) {\n"
                "\t\t\tCAM_DBG(CAM_FLASH, \"settings already valid\");\n"
                "\t\t\ti2c_reg_settings->request_id = 0;\n"
                "\t\t\ti2c_reg_settings->is_settings_valid = false;\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tgoto update_req_mgr;\n"
                "\t\t}\n"
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"No cmd buf for SET_OPS\");\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\ti2c_reg_settings->is_settings_valid = true;\n"
                "\t\ti2c_reg_settings->request_id =\n"
                "\t\t\tcsl_packet->header.request_id;\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_sensor_i2c_command_parser(\n"
                "\t\t\t&fctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings, cmd_desc, 1, NULL);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH,\n"
                "\t\t\t\"Failed in parsing i2c packets\");\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "\t\ti2c_reg_settings->is_settings_valid = true;\n"
                "\t\ti2c_reg_settings->request_id =\n"
                "\t\t\tcsl_packet->header.request_id;\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_sensor_i2c_command_parser(\n"
                "\t\t\t&fctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings, cmd_desc, 1, NULL);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH,\n"
                "\t\t\t\"Failed in parsing i2c NRT packets\");\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"No cmd buf for NRT SET_OPS\");\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\ti2c_reg_settings->is_settings_valid = true;\n"
                "\t\ti2c_reg_settings->request_id =\n"
                "\t\t\tcsl_packet->header.request_id;\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_sensor_i2c_command_parser(\n"
                "\t\t\t&fctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings, cmd_desc, 1, NULL);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH,\n"
                "\t\t\t\"Failed in parsing i2c NRT packets\");\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "\t\tfctrl->streamoff_count = fctrl->streamoff_count + 1;\n"
                "\t\ti2c_reg_settings       = &i2c_data->streamoff_settings;\n"
                "\t\ti2c_reg_settings->request_id = 0;\n"
                "\t\ti2c_reg_settings->is_settings_valid = 1;\n"
                "\t\toffset = (uint32_t *)((uint8_t *)&csl_packet->payload +\n"
                "\t\t\tcsl_packet->cmd_buf_offset);\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_sensor_i2c_command_parser(&fctrl->io_master_info,\n"
                "\t\t\t\ti2c_reg_settings,\n"
                "\t\t\t\tcmd_desc, 1, NULL);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH,\n"
                "\t\t\t\"Failed in parsing i2c Stream off packets\");\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"No cmd buf for stream off\");\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tfctrl->streamoff_count = fctrl->streamoff_count + 1;\n"
                "\t\ti2c_reg_settings       = &i2c_data->streamoff_settings;\n"
                "\t\ti2c_reg_settings->request_id = 0;\n"
                "\t\ti2c_reg_settings->is_settings_valid = 1;\n"
                "\t\toffset = (uint32_t *)((uint8_t *)&csl_packet->payload +\n"
                "\t\t\tcsl_packet->cmd_buf_offset);\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_sensor_i2c_command_parser(&fctrl->io_master_info,\n"
                "\t\t\t\ti2c_reg_settings,\n"
                "\t\t\t\tcmd_desc, 1, NULL);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH,\n"
                "\t\t\t\"Failed in parsing i2c Stream off packets\");\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tfctrl->streamoff_count--;\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "\t\t/* INIT packet*/\n"
                "\t\toffset = (uint32_t *)((uint8_t *)&csl_packet->payload +\n"
                "\t\t\tcsl_packet->cmd_buf_offset);\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_mem_get_cpu_buf(cmd_desc->mem_handle,\n",
                "\t\t/* INIT packet*/\n"
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\toffset = (uint32_t *)((uint8_t *)&csl_packet->payload +\n"
                "\t\t\tcsl_packet->cmd_buf_offset);\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_packet_util_validate_cmd_desc(cmd_desc);\n"
                "\t\tif (rc) {\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\trc = cam_mem_get_cpu_buf(cmd_desc->mem_handle,\n",
            ),
            (
                "\t\tflash_data->cmn_attr.request_id = csl_packet->header.request_id;\n"
                "\t\tflash_data->cmn_attr.is_settings_valid = true;\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_mem_get_cpu_buf(cmd_desc->mem_handle,\n"
                "\t\t\t&cmd_buf_ptr, &len_of_buffer);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Fail in get buffer: 0x%x\",\n"
                "\t\t\t\tcmd_desc->mem_handle);\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((len_of_buffer < sizeof(struct common_header)) ||\n"
                "\t\t\t(cmd_desc->offset >\n"
                "\t\t\t(len_of_buffer - sizeof(struct common_header)))) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"not enough buffer\");\n"
                "\t\t\tcam_mem_put_cpu_buf(cmd_desc->mem_handle);\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_packet_util_validate_cmd_desc(cmd_desc);\n"
                "\t\tif (rc) {\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tflash_data->cmn_attr.request_id = csl_packet->header.request_id;\n"
                "\t\tflash_data->cmn_attr.is_settings_valid = true;\n"
                "\t\trc = cam_mem_get_cpu_buf(cmd_desc->mem_handle,\n"
                "\t\t\t&cmd_buf_ptr, &len_of_buffer);\n"
                "\t\tif (rc) {\n"
                "\t\t\tflash_data->cmn_attr.is_settings_valid = false;\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Fail in get buffer: 0x%x\",\n"
                "\t\t\t\tcmd_desc->mem_handle);\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((len_of_buffer < sizeof(struct common_header)) ||\n"
                "\t\t\t(cmd_desc->offset >\n"
                "\t\t\t(len_of_buffer - sizeof(struct common_header)))) {\n"
                "\t\t\tflash_data->cmn_attr.is_settings_valid = false;\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"not enough buffer\");\n"
                "\t\t\tcam_mem_put_cpu_buf(cmd_desc->mem_handle);\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "\t\tfctrl->nrt_info.cmn_attr.is_settings_valid = true;\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_mem_get_cpu_buf(cmd_desc->mem_handle,\n"
                "\t\t\t&cmd_buf_ptr, &len_of_buffer);\n"
                "\t\tif (rc) {\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Fail in get buffer: %d\", rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((len_of_buffer < sizeof(struct common_header)) ||\n"
                "\t\t\t(cmd_desc->offset >\n"
                "\t\t\t(len_of_buffer - sizeof(struct common_header)))) {\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Not enough buffer\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tcam_mem_put_cpu_buf(cmd_desc->mem_handle);\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\trc = cam_packet_util_validate_cmd_desc(cmd_desc);\n"
                "\t\tif (rc) {\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tfctrl->nrt_info.cmn_attr.is_settings_valid = true;\n"
                "\t\trc = cam_mem_get_cpu_buf(cmd_desc->mem_handle,\n"
                "\t\t\t&cmd_buf_ptr, &len_of_buffer);\n"
                "\t\tif (rc) {\n"
                "\t\t\tfctrl->nrt_info.cmn_attr.is_settings_valid = false;\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Fail in get buffer: %d\", rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((len_of_buffer < sizeof(struct common_header)) ||\n"
                "\t\t\t(cmd_desc->offset >\n"
                "\t\t\t(len_of_buffer - sizeof(struct common_header)))) {\n"
                "\t\t\tfctrl->nrt_info.cmn_attr.is_settings_valid = false;\n"
                "\t\t\tCAM_ERR(CAM_FLASH, \"Not enough buffer\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tcam_mem_put_cpu_buf(cmd_desc->mem_handle);\n"
                "\t\t\tcam_mem_put_cpu_buf(config.packet_handle);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "int cam_flash_publish_dev_info(struct cam_req_mgr_device_info *info)\n"
                "{\n"
                "\tinfo->dev_id = CAM_REQ_MGR_DEVICE_FLASH;\n",
                "int cam_flash_publish_dev_info(struct cam_req_mgr_device_info *info)\n"
                "{\n"
                "\tif (!info)\n"
                "\t\treturn -EINVAL;\n"
                "\tinfo->dev_id = CAM_REQ_MGR_DEVICE_FLASH;\n",
            ),
            (
                "\tif (fctrl->bridge_intf.device_hdl != 1) {\n",
                "\tif (fctrl->bridge_intf.device_hdl != -1) {\n",
            ),
        ],
    )

    # =========================================================================
    # 16. techpack/camera/drivers/cam_sensor_module/cam_ois/cam_ois_soc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_ois/cam_ois_soc.c",
        "/* COS17_R10_W2_CAM_OIS_SOC_FIX */",
        "cam_ois_soc.c validate cci_i2c_master bounds, guard/put of_get_parent, and fix CAM_DBG format arg",
        [
            (
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_DBG(CAM_OIS, \"failed rc %d\", rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\n"
                "\t\tof_parent = of_get_parent(of_node);\n"
                "\t\tif (of_property_read_u32(of_parent, \"cell-index\",\n"
                "\t\t\t\t&o_ctrl->cci_num) < 0)\n"
                "\t\t\t/* Set default master 0 */\n"
                "\t\t\to_ctrl->cci_num = CCI_DEVICE_0;\n"
                "\n"
                "\t\to_ctrl->io_master_info.cci_client->cci_device = o_ctrl->cci_num;\n"
                "\t\tCAM_DBG(CAM_OIS, \"cci-device %d\", o_ctrl->cci_num, rc);\n",
                "\t\tif (rc < 0 || o_ctrl->cci_i2c_master >= MASTER_MAX) { /* COS17_R10_W2_CAM_OIS_SOC_FIX */\n"
                "\t\t\tCAM_DBG(CAM_OIS, \"failed rc %d master %d\", rc,\n"
                "\t\t\t\to_ctrl->cci_i2c_master);\n"
                "\t\t\treturn rc < 0 ? rc : -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tof_parent = of_get_parent(of_node);\n"
                "\t\tif (!of_parent || of_property_read_u32(of_parent, \"cell-index\",\n"
                "\t\t\t\t&o_ctrl->cci_num) < 0)\n"
                "\t\t\t/* Set default master 0 */\n"
                "\t\t\to_ctrl->cci_num = CCI_DEVICE_0;\n"
                "\t\tof_node_put(of_parent);\n"
                "\n"
                "\t\to_ctrl->io_master_info.cci_client->cci_device = o_ctrl->cci_num;\n"
                "\t\tCAM_DBG(CAM_OIS, \"cci-device %d\", o_ctrl->cci_num);\n",
            ),
        ],
    )

    # =========================================================================
    # 17. techpack/camera/drivers/cam_sensor_module/cam_ois/cam_ois_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_ois/cam_ois_dev.c",
        "/* COS17_R10_W2_CAM_OIS_DEV_FIX */",
        "cam_ois_dev.c init missing mutex/lists/device_hdl, fix i2c_check errno, clk/gpio cleanup, and driver_init unwind",
        [
            (
                "\tif (!i2c_check_functionality(client->adapter, I2C_FUNC_I2C)) {\n"
                "\t\tCAM_ERR(CAM_OIS, \"i2c_check_functionality failed\");\n"
                "\t\tgoto probe_failure;\n"
                "\t}\n",
                "\tif (!i2c_check_functionality(client->adapter, I2C_FUNC_I2C)) { /* COS17_R10_W2_CAM_OIS_DEV_FIX */\n"
                "\t\tCAM_ERR(CAM_OIS, \"i2c_check_functionality failed\");\n"
                "\t\trc = -EIO;\n"
                "\t\tgoto probe_failure;\n"
                "\t}\n",
            ),
            (
                "\to_ctrl->soc_info.soc_private = soc_private;\n"
                "\trc = cam_ois_driver_soc_init(o_ctrl);\n",
                "\to_ctrl->soc_info.soc_private = soc_private;\n"
                "\tINIT_LIST_HEAD(&(o_ctrl->i2c_init_data.list_head));\n"
                "\tINIT_LIST_HEAD(&(o_ctrl->i2c_calib_data.list_head));\n"
                "\tINIT_LIST_HEAD(&(o_ctrl->i2c_mode_data.list_head));\n"
                "\tINIT_LIST_HEAD(&(o_ctrl->i2c_time_data.list_head));\n"
                "\tmutex_init(&(o_ctrl->ois_mutex));\n"
                "\to_ctrl->bridge_intf.device_hdl = -1;\n"
                "\to_ctrl->bridge_intf.session_hdl = -1;\n"
                "\trc = cam_ois_driver_soc_init(o_ctrl);\n",
            ),
            (
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tmutex_lock(&(o_ctrl->ois_mutex));\n"
                "\tcam_ois_shutdown(o_ctrl);\n"
                "\tmutex_unlock(&(o_ctrl->ois_mutex));\n"
                "\tcam_unregister_subdev(&(o_ctrl->v4l2_dev_str));\n"
                "\n"
                "\tsoc_private =\n"
                "\t\t(struct cam_ois_soc_private *)soc_info->soc_private;\n"
                "\tpower_info = &soc_private->power_info;\n"
                "\n"
                "\tkfree(o_ctrl->soc_info.soc_private);\n"
                "\tv4l2_set_subdevdata(&o_ctrl->v4l2_dev_str.sd, NULL);\n"
                "\tkfree(o_ctrl);\n",
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tif (soc_info->clk[i])\n"
                "\t\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tmutex_lock(&(o_ctrl->ois_mutex));\n"
                "\tcam_ois_shutdown(o_ctrl);\n"
                "\tmutex_unlock(&(o_ctrl->ois_mutex));\n"
                "\tcam_unregister_subdev(&(o_ctrl->v4l2_dev_str));\n"
                "\tmutex_destroy(&(o_ctrl->ois_mutex));\n"
                "\n"
                "\tsoc_private =\n"
                "\t\t(struct cam_ois_soc_private *)soc_info->soc_private;\n"
                "\tif (soc_private) {\n"
                "\t\tpower_info = &soc_private->power_info;\n"
                "\t\tkfree(power_info->gpio_num_info);\n"
                "\t\tpower_info->gpio_num_info = NULL;\n"
                "\t}\n"
                "\n"
                "\tkfree(o_ctrl->soc_info.soc_private);\n"
                "\tv4l2_set_subdevdata(&o_ctrl->v4l2_dev_str.sd, NULL);\n"
                "\tkfree(o_ctrl);\n",
            ),
            (
                "\tINIT_LIST_HEAD(&(o_ctrl->i2c_mode_data.list_head));\n"
                "\tmutex_init(&(o_ctrl->ois_mutex));\n",
                "\tINIT_LIST_HEAD(&(o_ctrl->i2c_mode_data.list_head));\n"
                "\tINIT_LIST_HEAD(&(o_ctrl->i2c_time_data.list_head));\n"
                "\tmutex_init(&(o_ctrl->ois_mutex));\n",
            ),
            (
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tmutex_lock(&(o_ctrl->ois_mutex));\n"
                "\tcam_ois_shutdown(o_ctrl);\n"
                "\tmutex_unlock(&(o_ctrl->ois_mutex));\n"
                "\tcam_unregister_subdev(&(o_ctrl->v4l2_dev_str));\n"
                "\n"
                "\tsoc_private =\n"
                "\t\t(struct cam_ois_soc_private *)o_ctrl->soc_info.soc_private;\n"
                "\tpower_info = &soc_private->power_info;\n"
                "\n"
                "\tkfree(o_ctrl->soc_info.soc_private);\n"
                "\tkfree(o_ctrl->io_master_info.cci_client);\n",
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tif (soc_info->clk[i])\n"
                "\t\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tmutex_lock(&(o_ctrl->ois_mutex));\n"
                "\tcam_ois_shutdown(o_ctrl);\n"
                "\tmutex_unlock(&(o_ctrl->ois_mutex));\n"
                "\tcam_unregister_subdev(&(o_ctrl->v4l2_dev_str));\n"
                "\tmutex_destroy(&(o_ctrl->ois_mutex));\n"
                "\n"
                "\tsoc_private =\n"
                "\t\t(struct cam_ois_soc_private *)o_ctrl->soc_info.soc_private;\n"
                "\tif (soc_private) {\n"
                "\t\tpower_info = &soc_private->power_info;\n"
                "\t\tkfree(power_info->gpio_num_info);\n"
                "\t\tpower_info->gpio_num_info = NULL;\n"
                "\t}\n"
                "\n"
                "\tkfree(o_ctrl->soc_info.soc_private);\n"
                "\tkfree(o_ctrl->io_master_info.cci_client);\n",
            ),
            (
                "\trc = i2c_add_driver(&cam_ois_i2c_driver);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_OIS, \"i2c_add_driver failed rc = %d\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\trc = i2c_add_driver(&cam_ois_i2c_driver);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_OIS, \"i2c_add_driver failed rc = %d\", rc);\n"
                "\t\tplatform_driver_unregister(&cam_ois_platform_driver);\n"
                "\t\tregistered_driver.platform_driver = 0;\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 18. techpack/camera/drivers/cam_sensor_module/cam_ois/cam_ois_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_ois/cam_ois_core.c",
        "/* COS17_R10_W2_CAM_OIS_CORE_FIX */",
        "cam_ois_core.c handle leak, fw size truncation, packet_size validation, num_cmd_buf guards, request cleanup, and state fixes",
        [
            (
                "\tif (copy_to_user(u64_to_user_ptr(cmd->handle), &ois_acq_dev,\n"
                "\t\tsizeof(struct cam_sensor_acquire_dev))) {\n"
                "\t\tCAM_ERR(CAM_OIS, \"ACQUIRE_DEV: copy to user failed\");\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\tif (copy_to_user(u64_to_user_ptr(cmd->handle), &ois_acq_dev, /* COS17_R10_W2_CAM_OIS_CORE_FIX */\n"
                "\t\tsizeof(struct cam_sensor_acquire_dev))) {\n"
                "\t\tCAM_ERR(CAM_OIS, \"ACQUIRE_DEV: copy to user failed\");\n"
                "\t\tcam_destroy_device_hdl(ois_acq_dev.device_handle);\n"
                "\t\to_ctrl->bridge_intf.device_hdl = -1;\n"
                "\t\to_ctrl->bridge_intf.session_hdl = -1;\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\tuint16_t                           total_bytes = 0;\n",
                "\tuint32_t                           total_bytes = 0;\n",
            ),
            (
                "\t\tCAM_ERR(CAM_OIS, \"Failed to locate %s\", fw_name_prog);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\ttotal_bytes = fw->size;\n"
                "\ti2c_reg_setting.addr_type = CAMERA_SENSOR_I2C_TYPE_BYTE;\n"
                "\ti2c_reg_setting.data_type = CAMERA_SENSOR_I2C_TYPE_BYTE;\n"
                "\ti2c_reg_setting.size = total_bytes;\n"
                "\ti2c_reg_setting.delay = 0;\n"
                "\tfw_size = (sizeof(struct cam_sensor_i2c_reg_array) * total_bytes);\n"
                "\tvaddr = vmalloc(fw_size);\n"
                "\tif (!vaddr) {\n"
                "\t\tCAM_ERR(CAM_OIS,\n"
                "\t\t\t\"Failed in allocating i2c_array: fw_size: %u\", fw_size);\n"
                "\t\trelease_firmware(fw);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\ti2c_reg_setting.reg_setting = (struct cam_sensor_i2c_reg_array *) (\n"
                "\t\tvaddr);\n"
                "\n"
                "\tfor (cnt = 0, ptr = (uint8_t *)fw->data; cnt < total_bytes;\n",
                "\t\tCAM_ERR(CAM_OIS, \"Failed to locate %s\", fw_name_prog);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tif (!fw->size || fw->size > (U32_MAX /\n"
                "\t\tsizeof(struct cam_sensor_i2c_reg_array))) {\n"
                "\t\trelease_firmware(fw);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\ttotal_bytes = fw->size;\n"
                "\ti2c_reg_setting.addr_type = CAMERA_SENSOR_I2C_TYPE_BYTE;\n"
                "\ti2c_reg_setting.data_type = CAMERA_SENSOR_I2C_TYPE_BYTE;\n"
                "\ti2c_reg_setting.size = total_bytes;\n"
                "\ti2c_reg_setting.delay = 0;\n"
                "\tfw_size = (sizeof(struct cam_sensor_i2c_reg_array) * total_bytes);\n"
                "\tvaddr = vmalloc(fw_size);\n"
                "\tif (!vaddr) {\n"
                "\t\tCAM_ERR(CAM_OIS,\n"
                "\t\t\t\"Failed in allocating i2c_array: fw_size: %u\", fw_size);\n"
                "\t\trelease_firmware(fw);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\ti2c_reg_setting.reg_setting = (struct cam_sensor_i2c_reg_array *) (\n"
                "\t\tvaddr);\n"
                "\n"
                "\tfor (cnt = 0, ptr = (uint8_t *)fw->data; cnt < total_bytes;\n",
            ),
            (
                "\trc = request_firmware(&fw, fw_name_coeff, dev);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_OIS, \"Failed to locate %s\", fw_name_coeff);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\ttotal_bytes = fw->size;\n"
                "\ti2c_reg_setting.addr_type = CAMERA_SENSOR_I2C_TYPE_BYTE;\n"
                "\ti2c_reg_setting.data_type = CAMERA_SENSOR_I2C_TYPE_BYTE;\n"
                "\ti2c_reg_setting.size = total_bytes;\n"
                "\ti2c_reg_setting.delay = 0;\n"
                "\tfw_size = (sizeof(struct cam_sensor_i2c_reg_array) * total_bytes);\n",
                "\trc = request_firmware(&fw, fw_name_coeff, dev);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_OIS, \"Failed to locate %s\", fw_name_coeff);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tif (!fw->size || fw->size > (U32_MAX /\n"
                "\t\tsizeof(struct cam_sensor_i2c_reg_array))) {\n"
                "\t\trelease_firmware(fw);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\ttotal_bytes = fw->size;\n"
                "\ti2c_reg_setting.addr_type = CAMERA_SENSOR_I2C_TYPE_BYTE;\n"
                "\ti2c_reg_setting.data_type = CAMERA_SENSOR_I2C_TYPE_BYTE;\n"
                "\ti2c_reg_setting.size = total_bytes;\n"
                "\ti2c_reg_setting.delay = 0;\n"
                "\tfw_size = (sizeof(struct cam_sensor_i2c_reg_array) * total_bytes);\n",
            ),
            (
                "\tif (packet_size <= remain_len) {\n"
                "\t\trc = cam_common_mem_kdup((void **)&csl_packet,\n"
                "\t\t\tcsl_packet_u, packet_size);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"Alloc and copy request %lld packet fail\",\n"
                "\t\t\t\tcsl_packet_u->header.request_id);\n"
                "\t\t\tgoto put_ref;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tCAM_ERR(CAM_OIS, \"Invalid packet header size %u\",\n"
                "\t\t\tpacket_size);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto put_ref;\n"
                "\t}\n"
                "\n"
                "\tif (cam_packet_util_validate_packet(csl_packet,\n"
                "\t\tremain_len)) {\n",
                "\tif (packet_size >= sizeof(struct cam_packet) &&\n"
                "\t\tpacket_size <= remain_len) {\n"
                "\t\trc = cam_common_mem_kdup((void **)&csl_packet,\n"
                "\t\t\tcsl_packet_u, packet_size);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"Alloc and copy request %lld packet fail\",\n"
                "\t\t\t\tcsl_packet_u->header.request_id);\n"
                "\t\t\tgoto put_ref;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tCAM_ERR(CAM_OIS, \"Invalid packet header size %u\",\n"
                "\t\t\tpacket_size);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto put_ref;\n"
                "\t}\n"
                "\n"
                "\tif (cam_packet_util_validate_packet(csl_packet,\n"
                "\t\tpacket_size)) {\n",
            ),
            (
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += (csl_packet->cmd_buf_offset / sizeof(uint32_t));\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\ti2c_reg_settings = &(o_ctrl->i2c_mode_data);\n"
                "\t\ti2c_reg_settings->is_settings_valid = 1;\n"
                "\t\ti2c_reg_settings->request_id = 0;\n"
                "\t\trc = cam_sensor_i2c_command_parser(&o_ctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings,\n"
                "\t\t\tcmd_desc, 1, NULL);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"OIS pkt parsing failed: %d\", rc);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_ois_apply_settings(o_ctrl, i2c_reg_settings);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"Cannot apply mode settings\");\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"No cmd buf for OIS control\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += (csl_packet->cmd_buf_offset / sizeof(uint32_t));\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\ti2c_reg_settings = &(o_ctrl->i2c_mode_data);\n"
                "\t\ti2c_reg_settings->is_settings_valid = 1;\n"
                "\t\ti2c_reg_settings->request_id = 0;\n"
                "\t\trc = cam_sensor_i2c_command_parser(&o_ctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings,\n"
                "\t\t\tcmd_desc, 1, NULL);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"OIS pkt parsing failed: %d\", rc);\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_ois_apply_settings(o_ctrl, i2c_reg_settings);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"Cannot apply mode settings\");\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += (csl_packet->cmd_buf_offset / sizeof(uint32_t));\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\ti2c_read_settings.is_settings_valid = 1;\n"
                "\t\ti2c_read_settings.request_id = 0;\n"
                "\t\trc = cam_sensor_i2c_command_parser(&o_ctrl->io_master_info,\n"
                "\t\t\t&i2c_read_settings,\n"
                "\t\t\tcmd_desc, 1, &io_cfg[0]);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"OIS read pkt parsing failed: %d\", rc);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"No cmd buf for OIS read\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += (csl_packet->cmd_buf_offset / sizeof(uint32_t));\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\ti2c_read_settings.is_settings_valid = 1;\n"
                "\t\ti2c_read_settings.request_id = 0;\n"
                "\t\trc = cam_sensor_i2c_command_parser(&o_ctrl->io_master_info,\n"
                "\t\t\t&i2c_read_settings,\n"
                "\t\t\tcmd_desc, 1, &io_cfg[0]);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"OIS read pkt parsing failed: %d\", rc);\n"
                "\t\t\tdelete_request(&i2c_read_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += (csl_packet->cmd_buf_offset / sizeof(uint32_t));\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\ti2c_reg_settings = &(o_ctrl->i2c_time_data);\n"
                "\t\ti2c_reg_settings->is_settings_valid = 1;\n"
                "\t\ti2c_reg_settings->request_id = 0;\n"
                "\t\trc = cam_sensor_i2c_command_parser(&o_ctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings,\n"
                "\t\t\tcmd_desc, 1, NULL);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"OIS pkt parsing failed: %d\", rc);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_ois_update_time(i2c_reg_settings);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"Cannot update time\");\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_ois_apply_settings(o_ctrl, i2c_reg_settings);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"Cannot apply mode settings\");\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"No cmd buf for OIS write time\");\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\t\toffset += (csl_packet->cmd_buf_offset / sizeof(uint32_t));\n"
                "\t\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\t\ti2c_reg_settings = &(o_ctrl->i2c_time_data);\n"
                "\t\ti2c_reg_settings->is_settings_valid = 1;\n"
                "\t\ti2c_reg_settings->request_id = 0;\n"
                "\t\trc = cam_sensor_i2c_command_parser(&o_ctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings,\n"
                "\t\t\tcmd_desc, 1, NULL);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"OIS pkt parsing failed: %d\", rc);\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_ois_update_time(i2c_reg_settings);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"Cannot update time\");\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_ois_apply_settings(o_ctrl, i2c_reg_settings);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_OIS, \"Cannot apply mode settings\");\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "pwr_dwn:\n"
                "\tcam_ois_power_down(o_ctrl);\n",
                "pwr_dwn:\n"
                "\tcam_ois_power_down(o_ctrl);\n"
                "\to_ctrl->cam_ois_state = CAM_OIS_ACQUIRE;\n",
            ),
            (
                "\tcase CAM_STOP_DEV:\n"
                "\t\tif (o_ctrl->cam_ois_state != CAM_OIS_START) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tCAM_WARN(CAM_OIS,\n"
                "\t\t\t\"Not in right state for stop : %d\",\n"
                "\t\t\to_ctrl->cam_ois_state);\n"
                "\t\t}\n"
                "\t\to_ctrl->cam_ois_state = CAM_OIS_CONFIG;\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tCAM_ERR(CAM_OIS, \"invalid opcode\");\n"
                "\t\tgoto release_mutex;\n",
                "\tcase CAM_STOP_DEV:\n"
                "\t\tif (o_ctrl->cam_ois_state != CAM_OIS_START) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tCAM_WARN(CAM_OIS,\n"
                "\t\t\t\"Not in right state for stop : %d\",\n"
                "\t\t\to_ctrl->cam_ois_state);\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\t\to_ctrl->cam_ois_state = CAM_OIS_CONFIG;\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tCAM_ERR(CAM_OIS, \"invalid opcode\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto release_mutex;\n",
            ),
        ],
    )

    # =========================================================================
    # 19. techpack/camera/drivers/cam_sensor_module/cam_res_mgr/cam_res_mgr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_res_mgr/cam_res_mgr.c",
        "/* COS17_R10_W2_CAM_RES_MGR_FIX */",
        "cam_res_mgr.c NULL/bounds guards, dev_num reset, gpio leak/free fixes, power_on_count floor, DT error check, and devm_pinctrl_put NULL guard",
        [
            (
                "void cam_res_mgr_led_trigger_register(const char *name, struct led_trigger **tp)\n"
                "{\n"
                "\tbool found = false;\n"
                "\tstruct cam_flash_res *flash_res;\n"
                "\n"
                "\tif (!cam_res) {\n",
                "void cam_res_mgr_led_trigger_register(const char *name, struct led_trigger **tp)\n"
                "{\n"
                "\tbool found = false; /* COS17_R10_W2_CAM_RES_MGR_FIX */\n"
                "\tstruct cam_flash_res *flash_res;\n"
                "\n"
                "\tif (!name || !tp)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!cam_res) {\n",
            ),
            (
                "int cam_res_mgr_util_get_idx_from_shared_pctrl_gpio(\n"
                "\tuint gpio)\n"
                "{\n"
                "\tint index = 0;\n"
                "\tstruct cam_res_mgr_dt *dt = &cam_res->dt;\n",
                "int cam_res_mgr_util_get_idx_from_shared_pctrl_gpio(\n"
                "\tuint gpio)\n"
                "{\n"
                "\tint index = 0;\n"
                "\tstruct cam_res_mgr_dt *dt;\n"
                "\n"
                "\tif (!cam_res)\n"
                "\t\treturn -EINVAL;\n"
                "\tdt = &cam_res->dt;\n",
            ),
            (
                "int cam_res_mgr_util_get_idx_from_shared_gpio(\n"
                "\tuint gpio)\n"
                "{\n"
                "\tint index = 0;\n"
                "\tstruct cam_res_mgr_dt *dt = &cam_res->dt;\n",
                "int cam_res_mgr_util_get_idx_from_shared_gpio(\n"
                "\tuint gpio)\n"
                "{\n"
                "\tint index = 0;\n"
                "\tstruct cam_res_mgr_dt *dt;\n"
                "\n"
                "\tif (!cam_res)\n"
                "\t\treturn -EINVAL;\n"
                "\tdt = &cam_res->dt;\n",
            ),
            (
                "\tif (is_shared_gpio && is_shared_pctrl_gpio) {\n"
                "\t\tCAM_ERR(CAM_RES,\n"
                "\t\t\t\"gpio %u cannot be shared between pinctrl and gpio\");\n",
                "\tif (is_shared_gpio && is_shared_pctrl_gpio) {\n"
                "\t\tCAM_ERR(CAM_RES,\n"
                "\t\t\t\"gpio %u cannot be shared between pinctrl and gpio\",\n"
                "\t\t\tgpio);\n",
            ),
            (
                "\tfor (index = 0; index < dt->num_shared_gpio; index++) {\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_gpio[index]) {\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n",
                "\tfor (index = 0; index < dt->num_shared_gpio; index++) {\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_gpio[index]) {\n"
                "\t\t\t\tdev_num = 0;\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n",
            ),
            (
                "\tfor (index = 0; index < dt->num_shared_pctrl_gpio; index++) {\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_pctrl_gpio[index]) {\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n",
                "\tfor (index = 0; index < dt->num_shared_pctrl_gpio; index++) {\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_pctrl_gpio[index]) {\n"
                "\t\t\t\tdev_num = 0;\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n",
            ),
            (
                "\tif (cam_res->pctrl_res[idx].pstatus == PINCTRL_STATUS_PUT) {\n"
                "\t\tCAM_DBG(CAM_RES, \"The shared pinctrl alerady been put.!\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (active &&\n"
                "\t\t(cam_res->pctrl_res[idx].pstatus != PINCTRL_STATUS_ACTIVE)) {\n"
                "\t\tCAM_DBG(CAM_RES,\n"
                "\t\t\t\"pinctrl select state to active for the shared_pctrl_gpio idx: %d\",\n"
                "\t\t\tidx);\n"
                "\t\trc = pinctrl_select_state(cam_res->pinctrl,\n"
                "\t\t\tcam_res->pctrl_res[idx].active);\n"
                "\t\tcam_res->pctrl_res[idx].pstatus = PINCTRL_STATUS_ACTIVE;\n"
                "\t} else if (!active &&\n"
                "\t\t(cam_res->pctrl_res[idx].pstatus == PINCTRL_STATUS_ACTIVE)) {\n"
                "\t\tCAM_DBG(CAM_RES,\n"
                "\t\t\t\"pinctrl select state to suspend for the shared_pctrl_gpio idx: %d\",\n"
                "\t\t\tidx);\n"
                "\t\trc = pinctrl_select_state(cam_res->pinctrl,\n"
                "\t\t\tcam_res->pctrl_res[idx].suspend);\n"
                "\t\tcam_res->pctrl_res[idx].pstatus = PINCTRL_STATUS_SUSPEND;\n"
                "\t}\n",
                "\tif (idx < 0 || idx >= MAX_SHARED_PCTRL_GPIO_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (cam_res->pctrl_res[idx].pstatus == PINCTRL_STATUS_PUT) {\n"
                "\t\tCAM_DBG(CAM_RES, \"The shared pinctrl alerady been put.!\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (active &&\n"
                "\t\t(cam_res->pctrl_res[idx].pstatus != PINCTRL_STATUS_ACTIVE)) {\n"
                "\t\tCAM_DBG(CAM_RES,\n"
                "\t\t\t\"pinctrl select state to active for the shared_pctrl_gpio idx: %d\",\n"
                "\t\t\tidx);\n"
                "\t\trc = pinctrl_select_state(cam_res->pinctrl,\n"
                "\t\t\tcam_res->pctrl_res[idx].active);\n"
                "\t\tif (!rc)\n"
                "\t\t\tcam_res->pctrl_res[idx].pstatus = PINCTRL_STATUS_ACTIVE;\n"
                "\t} else if (!active &&\n"
                "\t\t(cam_res->pctrl_res[idx].pstatus == PINCTRL_STATUS_ACTIVE)) {\n"
                "\t\tCAM_DBG(CAM_RES,\n"
                "\t\t\t\"pinctrl select state to suspend for the shared_pctrl_gpio idx: %d\",\n"
                "\t\t\tidx);\n"
                "\t\trc = pinctrl_select_state(cam_res->pinctrl,\n"
                "\t\t\tcam_res->pctrl_res[idx].suspend);\n"
                "\t\tif (!rc)\n"
                "\t\t\tcam_res->pctrl_res[idx].pstatus = PINCTRL_STATUS_SUSPEND;\n"
                "\t}\n",
            ),
            (
                "\t\tgpio_res = kzalloc(sizeof(struct cam_gpio_res), GFP_KERNEL);\n"
                "\t\tif (!gpio_res) {\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tgpio_res->gpio = gpio;\n"
                "\t\tgpio_res->power_on_count = 0;\n"
                "\t\tINIT_LIST_HEAD(&gpio_res->list);\n"
                "\t\tINIT_LIST_HEAD(&gpio_res->dev_list);\n"
                "\n"
                "\t\trc = cam_res_mgr_add_device(dev, gpio_res);\n"
                "\t\tif (rc) {\n"
                "\t\t\tkfree(gpio_res);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\tlist_add_tail(&gpio_res->list, &cam_res->gpio_res_list);\n"
                "\t}\n"
                "\n"
                "\t/* if shared gpio is in pinctrl gpio list */\n"
                "\tif (!gpio_found && cam_res\n"
                "\t\t&& cam_res->shared_gpio_enabled &&\n"
                "\t\tcam_res_mgr_gpio_is_in_shared_pctrl_gpio(gpio)) {\n"
                "\t\tpctrl_idx =\n"
                "\t\t\tcam_res_mgr_util_get_idx_from_shared_pctrl_gpio(gpio);\n"
                "\t\tCAM_DBG(CAM_RES,\n"
                "\t\t\t\"shared_pctrl_gpio is at idx: %d\", pctrl_idx);\n"
                "\t\tif (pctrl_idx < 0) {\n"
                "\t\t\tCAM_ERR(CAM_RES,\n"
                "\t\t\t\t\"pctrl_gpio: %u not found\", gpio);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tgpio_res = kzalloc(sizeof(struct cam_gpio_res), GFP_KERNEL);\n"
                "\t\tif (!gpio_res) {\n"
                "\t\t\tgpio_free(gpio);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tgpio_res->gpio = gpio;\n"
                "\t\tgpio_res->power_on_count = 0;\n"
                "\t\tINIT_LIST_HEAD(&gpio_res->list);\n"
                "\t\tINIT_LIST_HEAD(&gpio_res->dev_list);\n"
                "\n"
                "\t\trc = cam_res_mgr_add_device(dev, gpio_res);\n"
                "\t\tif (rc) {\n"
                "\t\t\tkfree(gpio_res);\n"
                "\t\t\tgpio_free(gpio);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\tlist_add_tail(&gpio_res->list, &cam_res->gpio_res_list);\n"
                "\t}\n"
                "\n"
                "\t/* if shared gpio is in pinctrl gpio list */\n"
                "\tif (!gpio_found && cam_res\n"
                "\t\t&& cam_res->shared_gpio_enabled &&\n"
                "\t\tcam_res_mgr_gpio_is_in_shared_pctrl_gpio(gpio)) {\n"
                "\t\tpctrl_idx =\n"
                "\t\t\tcam_res_mgr_util_get_idx_from_shared_pctrl_gpio(gpio);\n"
                "\t\tCAM_DBG(CAM_RES,\n"
                "\t\t\t\"shared_pctrl_gpio is at idx: %d\", pctrl_idx);\n"
                "\t\tif (pctrl_idx < 0) {\n"
                "\t\t\tCAM_ERR(CAM_RES,\n"
                "\t\t\t\t\"pctrl_gpio: %u not found\", gpio);\n"
                "\t\t\tif (gpio_res) {\n"
                "\t\t\t\tstruct cam_dev_res *dres, *tmp;\n"
                "\n"
                "\t\t\t\tlist_for_each_entry_safe(dres, tmp,\n"
                "\t\t\t\t\t&gpio_res->dev_list, list) {\n"
                "\t\t\t\t\tlist_del_init(&dres->list);\n"
                "\t\t\t\t\tkfree(dres);\n"
                "\t\t\t\t}\n"
                "\t\t\t\tlist_del_init(&gpio_res->list);\n"
                "\t\t\t\tkfree(gpio_res);\n"
                "\t\t\t}\n"
                "\t\t\tgpio_free(gpio);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "\t\t} else {\n"
                "\t\t\tlist_for_each_entry(dev_res,\n"
                "\t\t\t\t&gpio_res->dev_list, list) {\n"
                "\t\t\t\tif (dev_res->dev == dev) {\n"
                "\t\t\t\t\tlist_del_init(&dev_res->list);\n"
                "\t\t\t\t\tkfree(dev_res);\n"
                "\t\t\t\t\tneed_free = false;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n",
                "\t\t} else {\n"
                "\t\t\tneed_free = false;\n"
                "\t\t\tlist_for_each_entry(dev_res,\n"
                "\t\t\t\t&gpio_res->dev_list, list) {\n"
                "\t\t\t\tif (dev_res->dev == dev) {\n"
                "\t\t\t\t\tlist_del_init(&dev_res->list);\n"
                "\t\t\t\t\tkfree(dev_res);\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "\t\t} else {\n"
                "\t\t\tgpio_res->power_on_count--;\n"
                "\t\t\tif (gpio_res->power_on_count < 1) {\n",
                "\t\t} else {\n"
                "\t\t\tif (gpio_res->power_on_count > 0)\n"
                "\t\t\t\tgpio_res->power_on_count--;\n"
                "\t\t\tif (gpio_res->power_on_count < 1) {\n",
            ),
            (
                "\tif (cam_res->dt.num_shared_gpio || cam_res->dt.num_shared_pctrl_gpio) {\n",
                "\tif (cam_res->dt.num_shared_gpio > 0 || cam_res->dt.num_shared_pctrl_gpio > 0) {\n",
            ),
            (
                "\t\tdevm_pinctrl_put(cam_res->pinctrl);\n"
                "\t\tcam_res->pinctrl = NULL;\n",
                "\t\tif (cam_res->pinctrl) {\n"
                "\t\t\tdevm_pinctrl_put(cam_res->pinctrl);\n"
                "\t\t\tcam_res->pinctrl = NULL;\n"
                "\t\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 20. techpack/camera/drivers/cam_sensor_module/cam_sensor/cam_sensor_soc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_sensor/cam_sensor_soc.c",
        "/* COS17_R10_W2_CAM_SENSOR_SOC_FIX */",
        "cam_sensor_soc.c validate cci_i2c_master, guard/put of_get_parent, and free gpio_num_info on error",
        [
            (
                "\t\tif (rc < 0) {\n"
                "\t\t\t/* Set default master 0 */\n"
                "\t\t\ts_ctrl->cci_i2c_master = MASTER_0;\n"
                "\t\t\trc = 0;\n"
                "\t\t}\n"
                "\n"
                "\t\tof_parent = of_get_parent(of_node);\n"
                "\t\tif (of_property_read_u32(of_parent, \"cell-index\",\n"
                "\t\t\t\t&s_ctrl->cci_num) < 0)\n"
                "\t\t\t/* Set default master 0 */\n"
                "\t\t\ts_ctrl->cci_num = CCI_DEVICE_0;\n",
                "\t\tif (rc < 0 || s_ctrl->cci_i2c_master >= MASTER_MAX) { /* COS17_R10_W2_CAM_SENSOR_SOC_FIX */\n"
                "\t\t\t/* Set default master 0 */\n"
                "\t\t\ts_ctrl->cci_i2c_master = MASTER_0;\n"
                "\t\t\trc = 0;\n"
                "\t\t}\n"
                "\n"
                "\t\tof_parent = of_get_parent(of_node);\n"
                "\t\tif (!of_parent || of_property_read_u32(of_parent, \"cell-index\",\n"
                "\t\t\t\t&s_ctrl->cci_num) < 0)\n"
                "\t\t\t/* Set default master 0 */\n"
                "\t\t\ts_ctrl->cci_num = CCI_DEVICE_0;\n"
                "\t\tof_node_put(of_parent);\n",
            ),
            (
                "FREE_SENSOR_DATA:\n"
                "\tkfree(sensordata);\n"
                "\treturn rc;\n",
                "FREE_SENSOR_DATA:\n"
                "\tkfree(sensordata->power_info.gpio_num_info);\n"
                "\tkfree(sensordata);\n"
                "\ts_ctrl->sensordata = NULL;\n"
                "\treturn rc;\n",
            ),
            (
                "FREE_DT_DATA:\n"
                "\tkfree(s_ctrl->sensordata);\n"
                "\ts_ctrl->sensordata = NULL;\n",
                "FREE_DT_DATA:\n"
                "\tif (s_ctrl->sensordata)\n"
                "\t\tkfree(s_ctrl->sensordata->power_info.gpio_num_info);\n"
                "\tkfree(s_ctrl->sensordata);\n"
                "\ts_ctrl->sensordata = NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 21. techpack/camera/drivers/cam_sensor_module/cam_sensor/cam_sensor_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_sensor/cam_sensor_dev.c",
        "/* COS17_R10_W2_CAM_SENSOR_DEV_FIX */",
        "cam_sensor_dev.c guard devm_clk_put, free sensordata/gpio_num_info/cci_client, and unwind platform driver on init error",
        [
            (
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tkfree(s_ctrl->i2c_data.per_frame);\n"
                "\tkfree(s_ctrl->i2c_data.frame_skip);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n",
                "\tfor (i = 0; i < soc_info->num_clk; i++) /* COS17_R10_W2_CAM_SENSOR_DEV_FIX */\n"
                "\t\tif (soc_info->clk[i])\n"
                "\t\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tif (s_ctrl->sensordata) {\n"
                "\t\tkfree(s_ctrl->sensordata->power_info.gpio_num_info);\n"
                "\t\tkfree(s_ctrl->sensordata);\n"
                "\t\ts_ctrl->sensordata = NULL;\n"
                "\t}\n"
                "\tif (s_ctrl->io_master_info.master_type == CCI_MASTER) {\n"
                "\t\tkfree(s_ctrl->io_master_info.cci_client);\n"
                "\t\ts_ctrl->io_master_info.cci_client = NULL;\n"
                "\t}\n"
                "\tkfree(s_ctrl->i2c_data.per_frame);\n"
                "\tkfree(s_ctrl->i2c_data.frame_skip);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n",
            ),
            (
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tkfree(s_ctrl->i2c_data.per_frame);\n"
                "\tkfree(s_ctrl->i2c_data.frame_skip);\n"
                "\tv4l2_set_subdevdata(&(s_ctrl->v4l2_dev_str.sd), NULL);\n",
                "\tfor (i = 0; i < soc_info->num_clk; i++)\n"
                "\t\tif (soc_info->clk[i])\n"
                "\t\t\tdevm_clk_put(soc_info->dev, soc_info->clk[i]);\n"
                "\n"
                "\tif (s_ctrl->sensordata) {\n"
                "\t\tkfree(s_ctrl->sensordata->power_info.gpio_num_info);\n"
                "\t\tkfree(s_ctrl->sensordata);\n"
                "\t\ts_ctrl->sensordata = NULL;\n"
                "\t}\n"
                "\tkfree(s_ctrl->i2c_data.per_frame);\n"
                "\tkfree(s_ctrl->i2c_data.frame_skip);\n"
                "\tv4l2_set_subdevdata(&(s_ctrl->v4l2_dev_str.sd), NULL);\n",
            ),
            (
                "\trc = i2c_add_driver(&cam_sensor_driver_i2c);\n"
                "\tif (rc)\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"i2c_add_driver failed rc = %d\", rc);\n"
                "\n"
                "\treturn rc;\n",
                "\trc = i2c_add_driver(&cam_sensor_driver_i2c);\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"i2c_add_driver failed rc = %d\", rc);\n"
                "\t\tplatform_driver_unregister(&cam_sensor_platform_driver);\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 22. techpack/camera/drivers/cam_sensor_module/cam_sensor/cam_sensor_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_sensor/cam_sensor_core.c",
        "/* COS17_R10_W2_CAM_SENSOR_CORE_FIX */",
        "cam_sensor_core.c fix READ errno, num_cmd_buf/cmd_desc bounds, req cleanup, handle leak, NULL guards, and signed req_id diff",
        [
            (
                "\t\tif (csl_packet->num_io_configs == 0) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR, \"No I/O configs to process\");\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tif (csl_packet->num_io_configs == 0) { /* COS17_R10_W2_CAM_SENSOR_CORE_FIX */\n"
                "\t\t\tCAM_ERR(CAM_SENSOR, \"No I/O configs to process\");\n"
                "\t\t\ti2c_reg_settings->is_settings_valid = 0;\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\toffset += csl_packet->cmd_buf_offset / 4;\n"
                "\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\n"
                "\trc = cam_sensor_i2c_command_parser(&s_ctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings, cmd_desc, 1, io_cfg);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Fail parsing I2C Pkt: %d\", rc);\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif ((csl_packet->header.op_code & 0xFFFFFF) ==\n"
                "\t\tCAM_SENSOR_PACKET_OPCODE_SENSOR_UPDATE) {\n"
                "\t\ti2c_reg_settings->request_id =\n"
                "\t\t\tcsl_packet->header.request_id;\n"
                "\t\trc = cam_sensor_update_req_mgr(s_ctrl, csl_packet);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR,\n"
                "\t\t\t\t\"Failed in adding request to req_mgr\");\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (!csl_packet->num_cmd_buf) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"No cmd buf in sensor packet\");\n"
                "\t\tdelete_request(i2c_reg_settings);\n"
                "\t\tif ((csl_packet->header.op_code & 0xFFFFFF) ==\n"
                "\t\t\tCAM_SENSOR_PACKET_OPCODE_SENSOR_STREAMON &&\n"
                "\t\t\ts_ctrl->streamon_count > 0)\n"
                "\t\t\ts_ctrl->streamon_count--;\n"
                "\t\tif ((csl_packet->header.op_code & 0xFFFFFF) ==\n"
                "\t\t\tCAM_SENSOR_PACKET_OPCODE_SENSOR_STREAMOFF &&\n"
                "\t\t\ts_ctrl->streamoff_count > 0)\n"
                "\t\t\ts_ctrl->streamoff_count--;\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\toffset = (uint32_t *)&csl_packet->payload;\n"
                "\toffset += csl_packet->cmd_buf_offset / 4;\n"
                "\tcmd_desc = (struct cam_cmd_buf_desc *)(offset);\n"
                "\n"
                "\trc = cam_sensor_i2c_command_parser(&s_ctrl->io_master_info,\n"
                "\t\t\ti2c_reg_settings, cmd_desc, 1, io_cfg);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Fail parsing I2C Pkt: %d\", rc);\n"
                "\t\tdelete_request(i2c_reg_settings);\n"
                "\t\tif ((csl_packet->header.op_code & 0xFFFFFF) ==\n"
                "\t\t\tCAM_SENSOR_PACKET_OPCODE_SENSOR_STREAMON &&\n"
                "\t\t\ts_ctrl->streamon_count > 0)\n"
                "\t\t\ts_ctrl->streamon_count--;\n"
                "\t\tif ((csl_packet->header.op_code & 0xFFFFFF) ==\n"
                "\t\t\tCAM_SENSOR_PACKET_OPCODE_SENSOR_STREAMOFF &&\n"
                "\t\t\ts_ctrl->streamoff_count > 0)\n"
                "\t\t\ts_ctrl->streamoff_count--;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif ((csl_packet->header.op_code & 0xFFFFFF) ==\n"
                "\t\tCAM_SENSOR_PACKET_OPCODE_SENSOR_UPDATE) {\n"
                "\t\ti2c_reg_settings->request_id =\n"
                "\t\t\tcsl_packet->header.request_id;\n"
                "\t\trc = cam_sensor_update_req_mgr(s_ctrl, csl_packet);\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR,\n"
                "\t\t\t\t\"Failed in adding request to req_mgr\");\n"
                "\t\t\tdelete_request(i2c_reg_settings);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (pkt->num_cmd_buf != 2) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Expected More Command Buffers : %d\",\n"
                "\t\t\t pkt->num_cmd_buf);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tif (pkt->num_cmd_buf != 2) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Expected More Command Buffers : %d\",\n"
                "\t\t\t pkt->num_cmd_buf);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\tif (offsetof(struct cam_packet, payload) + (size_t)pkt->cmd_buf_offset +\n"
                "\t\t(size_t)pkt->num_cmd_buf * sizeof(struct cam_cmd_buf_desc) > len) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"cmd_desc out of packet bounds\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "\tif (!s_ctrl || !arg) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"s_ctrl is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpower_info = &s_ctrl->sensordata->power_info;\n",
                "\tif (!s_ctrl || !s_ctrl->sensordata || !arg) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"s_ctrl is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpower_info = &s_ctrl->sensordata->power_info;\n",
            ),
            (
                "\t\tif (copy_to_user(u64_to_user_ptr(cmd->handle),\n"
                "\t\t\t&sensor_acq_dev,\n"
                "\t\t\tsizeof(struct cam_sensor_acquire_dev))) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR, \"Failed Copy to User\");\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_sensor_power_up(s_ctrl);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR, \"Sensor Power up failed\");\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
                "\t\tif (copy_to_user(u64_to_user_ptr(cmd->handle),\n"
                "\t\t\t&sensor_acq_dev,\n"
                "\t\t\tsizeof(struct cam_sensor_acquire_dev))) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR, \"Failed Copy to User\");\n"
                "\t\t\tcam_destroy_device_hdl(sensor_acq_dev.device_handle);\n"
                "\t\t\ts_ctrl->bridge_intf.device_hdl = -1;\n"
                "\t\t\ts_ctrl->bridge_intf.session_hdl = -1;\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = cam_sensor_power_up(s_ctrl);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR, \"Sensor Power up failed\");\n"
                "\t\t\tcam_destroy_device_hdl(sensor_acq_dev.device_handle);\n"
                "\t\t\ts_ctrl->bridge_intf.device_hdl = -1;\n"
                "\t\t\ts_ctrl->bridge_intf.session_hdl = -1;\n"
                "\t\t\tgoto release_mutex;\n"
                "\t\t}\n",
            ),
            (
                "\tstruct cam_sensor_ctrl_t *s_ctrl = v4l2_get_subdevdata(sd);\n"
                "\n"
                "\tmutex_lock(&(s_ctrl->cam_sensor_mutex));\n",
                "\tstruct cam_sensor_ctrl_t *s_ctrl = v4l2_get_subdevdata(sd);\n"
                "\n"
                "\tif (!s_ctrl)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&(s_ctrl->cam_sensor_mutex));\n",
            ),
            (
                "\tif (!s_ctrl) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"failed: %pK\", s_ctrl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tsoc_info = &s_ctrl->soc_info;\n"
                "\n"
                "\tpower_info = &s_ctrl->sensordata->power_info;\n",
                "\tif (!s_ctrl || !s_ctrl->sensordata) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"failed: %pK\", s_ctrl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tsoc_info = &s_ctrl->soc_info;\n"
                "\n"
                "\tpower_info = &s_ctrl->sensordata->power_info;\n",
            ),
            (
                "\tif (!s_ctrl) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"failed: s_ctrl %pK\", s_ctrl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpower_info = &s_ctrl->sensordata->power_info;\n",
                "\tif (!s_ctrl || !s_ctrl->sensordata) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"failed: s_ctrl %pK\", s_ctrl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpower_info = &s_ctrl->sensordata->power_info;\n",
            ),
            (
                "\t\tif (top < req_id) {\n"
                "\t\t\tif ((((top % MAX_PER_FRAME_ARRAY) - (req_id %\n"
                "\t\t\t\tMAX_PER_FRAME_ARRAY)) >= BATCH_SIZE_MAX) ||\n"
                "\t\t\t\t(((top % MAX_PER_FRAME_ARRAY) - (req_id %\n"
                "\t\t\t\tMAX_PER_FRAME_ARRAY)) <= -BATCH_SIZE_MAX))\n"
                "\t\t\t\tdel_req_id = req_id;\n"
                "\t\t}\n",
                "\t\tif (top < req_id) {\n"
                "\t\t\tint64_t diff = (int64_t)(top % MAX_PER_FRAME_ARRAY) -\n"
                "\t\t\t\t(int64_t)(req_id % MAX_PER_FRAME_ARRAY);\n"
                "\t\t\tif ((diff >= BATCH_SIZE_MAX) || (diff <= -BATCH_SIZE_MAX))\n"
                "\t\t\t\tdel_req_id = req_id;\n"
                "\t\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 23. techpack/camera/drivers/cam_sensor_module/cam_sensor_io/cam_sensor_cci_i2c.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_sensor_io/cam_sensor_cci_i2c.c",
        "/* COS17_R10_W2_CAM_SENSOR_CCI_I2C_FIX */",
        "cam_sensor_cci_i2c.c add NULL guards, reject invalid types/0 len, and check cci_ctrl.status before reading buf",
        [
            (
                "\tif (addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID\n"
                "\t\t|| addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX\n"
                "\t\t|| data_type <= CAMERA_SENSOR_I2C_TYPE_INVALID\n"
                "\t\t|| data_type >= CAMERA_SENSOR_I2C_TYPE_MAX)\n"
                "\t\treturn rc;\n",
                "\tif (!cci_client || !cci_client->cci_subdev || !data) /* COS17_R10_W2_CAM_SENSOR_CCI_I2C_FIX */\n"
                "\t\treturn rc;\n"
                "\n"
                "\tif (addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID\n"
                "\t\t|| addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX\n"
                "\t\t|| data_type <= CAMERA_SENSOR_I2C_TYPE_INVALID\n"
                "\t\t|| data_type >= CAMERA_SENSOR_I2C_TYPE_MAX)\n"
                "\t\treturn rc;\n",
            ),
            (
                "\trc = cci_ctrl.status;\n"
                "\tif (data_type == CAMERA_SENSOR_I2C_TYPE_BYTE)\n",
                "\trc = cci_ctrl.status;\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;\n"
                "\tif (data_type == CAMERA_SENSOR_I2C_TYPE_BYTE)\n",
            ),
            (
                "\tif ((addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX)\n"
                "\t\t|| (data_type >= CAMERA_SENSOR_I2C_TYPE_MAX)\n"
                "\t\t|| (num_byte > I2C_REG_DATA_MAX)) {\n",
                "\tif (!cci_client || !cci_client->cci_subdev || !data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif ((addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID)\n"
                "\t\t|| (addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX)\n"
                "\t\t|| (data_type >= CAMERA_SENSOR_I2C_TYPE_MAX)\n"
                "\t\t|| (!num_byte) || (num_byte > I2C_REG_DATA_MAX)) {\n",
            ),
            (
                "\trc = v4l2_subdev_call(cci_client->cci_subdev,\n"
                "\t\tcore, ioctl, VIDIOC_MSM_CCI_CFG, &cci_ctrl);\n"
                "\trc = cci_ctrl.status;\n"
                "\tCAM_DBG(CAM_SENSOR, \"addr = 0x%x, rc = %d\", addr, rc);\n"
                "\tfor (i = 0; i < num_byte; i++) {\n"
                "\t\tdata[i] = buf[i];\n"
                "\t\tCAM_DBG(CAM_SENSOR, \"Byte %d: Data: 0x%x\\n\", i, data[i]);\n"
                "\t}\n",
                "\trc = v4l2_subdev_call(cci_client->cci_subdev,\n"
                "\t\tcore, ioctl, VIDIOC_MSM_CCI_CFG, &cci_ctrl);\n"
                "\tif (rc < 0) {\n"
                "\t\tkfree(buf);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\trc = cci_ctrl.status;\n"
                "\tCAM_DBG(CAM_SENSOR, \"addr = 0x%x, rc = %d\", addr, rc);\n"
                "\tif (rc >= 0) {\n"
                "\t\tfor (i = 0; i < num_byte; i++) {\n"
                "\t\t\tdata[i] = buf[i];\n"
                "\t\t\tCAM_DBG(CAM_SENSOR, \"Byte %d: Data: 0x%x\\n\",\n"
                "\t\t\t\ti, data[i]);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (!client || !write_setting)\n"
                "\t\treturn rc;\n",
                "\tif (!client || !client->cci_client ||\n"
                "\t\t!client->cci_client->cci_subdev ||\n"
                "\t\t!write_setting || !write_setting->reg_setting)\n"
                "\t\treturn rc;\n",
            ),
            (
                "int32_t cam_sensor_cci_i2c_util(struct cam_sensor_cci_client *cci_client,\n"
                "\tuint16_t cci_cmd)\n"
                "{\n"
                "\tint32_t rc = 0;\n"
                "\tstruct cam_cci_ctrl cci_ctrl;\n"
                "\n"
                "\tcci_ctrl.cmd = cci_cmd;\n",
                "int32_t cam_sensor_cci_i2c_util(struct cam_sensor_cci_client *cci_client,\n"
                "\tuint16_t cci_cmd)\n"
                "{\n"
                "\tint32_t rc = 0;\n"
                "\tstruct cam_cci_ctrl cci_ctrl;\n"
                "\n"
                "\tif (!cci_client || !cci_client->cci_subdev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcci_ctrl.cmd = cci_cmd;\n",
            ),
        ],
    )

    # =========================================================================
    # 24. techpack/camera/drivers/cam_sensor_module/cam_sensor_io/cam_sensor_io.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_sensor_io/cam_sensor_io.c",
        "/* COS17_R10_W2_CAM_SENSOR_IO_FIX */",
        "cam_sensor_io.c add NULL guards, remove dead duplicate SPI_MASTER branch, and check cci_subdev",
        [
            (
                "\tif (!io_master_info) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Invalid Args\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (io_master_info->master_type == CCI_MASTER) {\n"
                "\t\treturn cam_cci_i2c_read(io_master_info->cci_client,\n",
                "\tif (!io_master_info || !data) { /* COS17_R10_W2_CAM_SENSOR_IO_FIX */\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Invalid Args\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (io_master_info->master_type == CCI_MASTER) {\n"
                "\t\treturn cam_cci_i2c_read(io_master_info->cci_client,\n",
            ),
            (
                "\tif (io_master_info->master_type == CCI_MASTER) {\n"
                "\t\treturn cam_camera_cci_i2c_read_seq(io_master_info->cci_client,\n"
                "\t\t\taddr, data, addr_type, data_type, num_bytes);\n"
                "\t} else if (io_master_info->master_type == I2C_MASTER) {\n"
                "\t\treturn cam_qup_i2c_read_seq(io_master_info->client,\n"
                "\t\t\taddr, data, addr_type, num_bytes);\n"
                "\t} else if (io_master_info->master_type == SPI_MASTER) {\n"
                "\t\treturn cam_spi_read_seq(io_master_info,\n"
                "\t\t\taddr, data, addr_type, num_bytes);\n"
                "\t} else if (io_master_info->master_type == SPI_MASTER) {\n"
                "\t\treturn cam_spi_write_seq(io_master_info,\n"
                "\t\t\taddr, data, addr_type, num_bytes);\n"
                "\t} else {\n",
                "\tif (!io_master_info || !data) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Invalid Args\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (io_master_info->master_type == CCI_MASTER) {\n"
                "\t\treturn cam_camera_cci_i2c_read_seq(io_master_info->cci_client,\n"
                "\t\t\taddr, data, addr_type, data_type, num_bytes);\n"
                "\t} else if (io_master_info->master_type == I2C_MASTER) {\n"
                "\t\treturn cam_qup_i2c_read_seq(io_master_info->client,\n"
                "\t\t\taddr, data, addr_type, num_bytes);\n"
                "\t} else if (io_master_info->master_type == SPI_MASTER) {\n"
                "\t\treturn cam_spi_read_seq(io_master_info,\n"
                "\t\t\taddr, data, addr_type, num_bytes);\n"
                "\t} else {\n",
            ),
            (
                "\tif (io_master_info->master_type == CCI_MASTER) {\n"
                "\t\tio_master_info->cci_client->cci_subdev =\n"
                "\t\tcam_cci_get_subdev(io_master_info->cci_client->cci_device);\n"
                "\t\treturn cam_sensor_cci_i2c_util(io_master_info->cci_client,\n"
                "\t\t\tMSM_CCI_INIT);\n",
                "\tif (io_master_info->master_type == CCI_MASTER) {\n"
                "\t\tif (!io_master_info->cci_client)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tio_master_info->cci_client->cci_subdev =\n"
                "\t\tcam_cci_get_subdev(io_master_info->cci_client->cci_device);\n"
                "\t\tif (!io_master_info->cci_client->cci_subdev)\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\treturn cam_sensor_cci_i2c_util(io_master_info->cci_client,\n"
                "\t\t\tMSM_CCI_INIT);\n",
            ),
            (
                "\tif (io_master_info->master_type == CCI_MASTER) {\n"
                "\t\treturn cam_sensor_cci_i2c_util(io_master_info->cci_client,\n"
                "\t\t\tMSM_CCI_RELEASE);\n",
                "\tif (io_master_info->master_type == CCI_MASTER) {\n"
                "\t\tif (!io_master_info->cci_client)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\treturn cam_sensor_cci_i2c_util(io_master_info->cci_client,\n"
                "\t\t\tMSM_CCI_RELEASE);\n",
            ),
        ],
    )

    # =========================================================================
    # 25. techpack/camera/drivers/cam_sensor_module/cam_sensor_io/cam_sensor_qup_i2c.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_sensor_io/cam_sensor_qup_i2c.c",
        "/* COS17_R10_W2_CAM_SENSOR_QUP_I2C_FIX */",
        "cam_sensor_qup_i2c.c NULL guards, short i2c_transfer check, avoid mutating caller reg_addr, and burst alloc overflow guard",
        [
            (
                "\tint32_t rc = 0;\n"
                "\tuint16_t saddr = dev_client->addr >> 1;\n"
                "\tstruct i2c_msg msgs[] = {\n",
                "\tint32_t rc = 0; /* COS17_R10_W2_CAM_SENSOR_QUP_I2C_FIX */\n"
                "\tuint16_t saddr;\n"
                "\tstruct i2c_msg msgs[2];\n"
                "\n"
                "\tif (!dev_client || !dev_client->adapter || !rxdata)\n"
                "\t\treturn -EINVAL;\n"
                "\tsaddr = dev_client->addr >> 1;\n"
                "\tmsgs[0] = (struct i2c_msg){\n",
            ),
            (
                "\t\t{\n"
                "\t\t\t.addr  = saddr,\n"
                "\t\t\t.flags = 0,\n"
                "\t\t\t.len   = addr_type,\n"
                "\t\t\t.buf   = rxdata,\n"
                "\t\t},\n"
                "\t\t{\n"
                "\t\t\t.addr  = saddr,\n"
                "\t\t\t.flags = I2C_M_RD,\n"
                "\t\t\t.len   = data_length,\n"
                "\t\t\t.buf   = rxdata,\n"
                "\t\t},\n"
                "\t};\n"
                "\trc = i2c_transfer(dev_client->adapter, msgs, 2);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"failed 0x%x\", saddr);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\t\t\t.addr  = saddr,\n"
                "\t\t\t.flags = 0,\n"
                "\t\t\t.len   = addr_type,\n"
                "\t\t\t.buf   = rxdata,\n"
                "\t};\n"
                "\tmsgs[1] = (struct i2c_msg){\n"
                "\t\t\t.addr  = saddr,\n"
                "\t\t\t.flags = I2C_M_RD,\n"
                "\t\t\t.len   = data_length,\n"
                "\t\t\t.buf   = rxdata,\n"
                "\t};\n"
                "\trc = i2c_transfer(dev_client->adapter, msgs, 2);\n"
                "\tif (rc != 2) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"failed 0x%x rc %d\", saddr, rc);\n"
                "\t\treturn rc < 0 ? rc : -EIO;\n"
                "\t}\n",
            ),
            (
                "\tint32_t rc = 0;\n"
                "\tuint16_t saddr = dev_client->client->addr >> 1;\n"
                "\tstruct i2c_msg msg[] = {\n"
                "\t\t{\n"
                "\t\t\t.addr = saddr,\n"
                "\t\t\t.flags = 0,\n"
                "\t\t\t.len = length,\n"
                "\t\t\t.buf = txdata,\n"
                "\t\t },\n"
                "\t};\n"
                "\trc = i2c_transfer(dev_client->client->adapter, msg, 1);\n"
                "\tif (rc < 0) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"failed 0x%x\", saddr);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tint32_t rc = 0;\n"
                "\tuint16_t saddr;\n"
                "\tstruct i2c_msg msg[1];\n"
                "\n"
                "\tif (!dev_client || !dev_client->client ||\n"
                "\t\t!dev_client->client->adapter || !txdata)\n"
                "\t\treturn -EINVAL;\n"
                "\tsaddr = dev_client->client->addr >> 1;\n"
                "\tmsg[0] = (struct i2c_msg){\n"
                "\t\t\t.addr = saddr,\n"
                "\t\t\t.flags = 0,\n"
                "\t\t\t.len = length,\n"
                "\t\t\t.buf = txdata,\n"
                "\t};\n"
                "\trc = i2c_transfer(dev_client->client->adapter, msg, 1);\n"
                "\tif (rc != 1) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"failed 0x%x rc %d\", saddr, rc);\n"
                "\t\treturn rc < 0 ? rc : -EIO;\n"
                "\t}\n",
            ),
            (
                "\tif (addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID\n"
                "\t\t|| addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX\n"
                "\t\t|| data_type <= CAMERA_SENSOR_I2C_TYPE_INVALID\n"
                "\t\t|| data_type >= CAMERA_SENSOR_I2C_TYPE_MAX) {\n",
                "\tif (!client || !data)\n"
                "\t\treturn rc;\n"
                "\n"
                "\tif (addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID\n"
                "\t\t|| addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX\n"
                "\t\t|| data_type <= CAMERA_SENSOR_I2C_TYPE_INVALID\n"
                "\t\t|| data_type >= CAMERA_SENSOR_I2C_TYPE_MAX) {\n",
            ),
            (
                "\tif (addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID\n"
                "\t\t|| addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX) {\n",
                "\tif (!client || !data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID\n"
                "\t\t|| addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX) {\n",
            ),
            (
                "\treg_setting = write_setting->reg_setting;\n"
                "\n"
                "\tfor (i = 0; i < write_setting->size; i++) {\n"
                "\t\tCAM_DBG(CAM_SENSOR, \"addr 0x%x data 0x%x\",\n",
                "\treg_setting = write_setting->reg_setting;\n"
                "\tif (!reg_setting)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < write_setting->size; i++) {\n"
                "\t\tCAM_DBG(CAM_SENSOR, \"addr 0x%x data 0x%x\",\n",
            ),
            (
                "\treg_setting = write_setting->reg_setting;\n"
                "\n"
                "\tfor (i = 0; i < write_setting->size; i++) {\n"
                "\t\treg_setting->reg_addr += i;\n"
                "\t\trc = cam_qup_i2c_write(client, reg_setting,\n"
                "\t\t\twrite_setting->addr_type, write_setting->data_type);\n",
                "\treg_setting = write_setting->reg_setting;\n"
                "\tif (!reg_setting)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < write_setting->size; i++) {\n"
                "\t\tstruct cam_sensor_i2c_reg_array tmp = *reg_setting;\n"
                "\n"
                "\t\ttmp.reg_addr += i;\n"
                "\t\trc = cam_qup_i2c_write(client, &tmp,\n"
                "\t\t\twrite_setting->addr_type, write_setting->data_type);\n",
            ),
            (
                "\tbuf = kzalloc((write_setting->addr_type +\n"
                "\t\t\t(write_setting->size * write_setting->data_type)),\n"
                "\t\t\tGFP_KERNEL);\n",
                "\t{\n"
                "\t\tsize_t data_len = 0, buf_len = 0;\n"
                "\n"
                "\t\tif (!client || !write_setting || !write_setting->size ||\n"
                "\t\t\t!write_setting->reg_setting ||\n"
                "\t\t\twrite_setting->addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID ||\n"
                "\t\t\twrite_setting->addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX ||\n"
                "\t\t\twrite_setting->data_type <= CAMERA_SENSOR_I2C_TYPE_INVALID ||\n"
                "\t\t\twrite_setting->data_type >= CAMERA_SENSOR_I2C_TYPE_MAX ||\n"
                "\t\t\tcheck_mul_overflow((size_t)write_setting->size,\n"
                "\t\t\t\t(size_t)write_setting->data_type, &data_len) ||\n"
                "\t\t\tcheck_add_overflow((size_t)write_setting->addr_type,\n"
                "\t\t\t\tdata_len, &buf_len) ||\n"
                "\t\t\tbuf_len > KMALLOC_MAX_SIZE)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tbuf = kzalloc(buf_len, GFP_KERNEL);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 26. techpack/camera/drivers/cam_sensor_module/cam_sensor_io/cam_sensor_spi.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_sensor_io/cam_sensor_spi.c",
        "/* COS17_R10_W2_CAM_SENSOR_SPI_FIX */",
        "cam_sensor_spi.c NULL/addr_len/overflow guards, negative num_bytes, wait timeout, data_type check, uint32_t len, and div-by-zero fixes",
        [
            (
                "\tif (!addr_len)\n"
                "\t\treturn;\n",
                "\tif (!addr_len || !str ||\n"
                "\t\taddr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID ||\n"
                "\t\t(uint32_t)addr_type > addr_len) /* COS17_R10_W2_CAM_SENSOR_SPI_FIX */\n"
                "\t\treturn;\n",
            ),
            (
                "\tint32_t rc = -EINVAL;\n"
                "\tstruct spi_device *spi = client->spi_client->spi_master;\n"
                "\tstruct device *dev = NULL;\n"
                "\tchar *ctx = NULL, *crx = NULL;\n"
                "\tuint32_t len, hlen;\n"
                "\tuint8_t retries = client->spi_client->retries;\n"
                "\tuint32_t txr = 0, rxr = 0;\n"
                "\tvoid  *vaddr_tx = NULL;\n"
                "\tvoid  *vaddr_rx = NULL;\n"
                "\n"
                "\thlen = cam_camera_spi_get_hlen(inst);\n"
                "\tlen = hlen + num_byte;\n"
                "\tdev = &(spi->dev);\n",
                "\tint32_t rc = -EINVAL;\n"
                "\tstruct spi_device *spi;\n"
                "\tstruct device *dev = NULL;\n"
                "\tchar *ctx = NULL, *crx = NULL;\n"
                "\tuint32_t len, hlen;\n"
                "\tuint8_t retries;\n"
                "\tuint32_t txr = 0, rxr = 0;\n"
                "\tvoid  *vaddr_tx = NULL;\n"
                "\tvoid  *vaddr_rx = NULL;\n"
                "\n"
                "\tif (!client || !client->spi_client ||\n"
                "\t\t!client->spi_client->spi_master || !inst)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (inst->addr_len &&\n"
                "\t\t(addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID ||\n"
                "\t\t(uint32_t)addr_type > inst->addr_len))\n"
                "\t\treturn -EINVAL;\n"
                "\tspi = client->spi_client->spi_master;\n"
                "\tretries = client->spi_client->retries;\n"
                "\thlen = cam_camera_spi_get_hlen(inst);\n"
                "\tif (!hlen || num_byte > U32_MAX - hlen)\n"
                "\t\treturn -EINVAL;\n"
                "\tlen = hlen + num_byte;\n"
                "\tdev = &(spi->dev);\n",
            ),
            (
                "\tint32_t rc = -EINVAL;\n"
                "\tstruct spi_device *spi = client->spi_client->spi_master;\n"
                "\tchar *ctx = NULL, *crx = NULL;\n"
                "\tuint32_t hlen;\n"
                "\tuint8_t retries = client->spi_client->retries;\n"
                "\n"
                "\thlen = cam_camera_spi_get_hlen(inst);\n",
                "\tint32_t rc = -EINVAL;\n"
                "\tstruct spi_device *spi;\n"
                "\tchar *ctx = NULL, *crx = NULL;\n"
                "\tuint32_t hlen;\n"
                "\tuint8_t retries;\n"
                "\n"
                "\tif (!client || !client->spi_client ||\n"
                "\t\t!client->spi_client->spi_master || !inst)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (inst->addr_len &&\n"
                "\t\t(addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID ||\n"
                "\t\t(uint32_t)addr_type > inst->addr_len))\n"
                "\t\treturn -EINVAL;\n"
                "\tspi = client->spi_client->spi_master;\n"
                "\tretries = client->spi_client->retries;\n"
                "\thlen = cam_camera_spi_get_hlen(inst);\n"
                "\tif (!hlen)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (num_bytes == 0) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"num_byte: 0x%x\", num_bytes);\n",
                "\tif (num_bytes <= 0) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"num_byte: 0x%x\", num_bytes);\n",
            ),
            (
                "\tif (i > inst->delay_count) {\n",
                "\tif (inst->delay_count && i >= inst->delay_count) {\n",
            ),
            (
                "\tstruct cam_camera_spi_inst *pg =\n"
                "\t\t&client->spi_client->cmd_tbl.page_program;\n"
                "\tstruct spi_device *spi = client->spi_client->spi_master;\n"
                "\tuint8_t retries = client->spi_client->retries;\n"
                "\tuint8_t header_len = sizeof(pg->opcode) + pg->addr_len + pg->dummy_len;\n",
                "\tstruct cam_camera_spi_inst *pg;\n"
                "\tstruct spi_device *spi;\n"
                "\tuint8_t retries;\n"
                "\tuint8_t header_len;\n"
                "\n"
                "\tif (!client || !client->spi_client ||\n"
                "\t\t!client->spi_client->spi_master || !data || !tx)\n"
                "\t\treturn -EINVAL;\n"
                "\tpg = &client->spi_client->cmd_tbl.page_program;\n"
                "\tif (pg->addr_len &&\n"
                "\t\t(addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID ||\n"
                "\t\t(uint32_t)addr_type > pg->addr_len))\n"
                "\t\treturn -EINVAL;\n"
                "\tspi = client->spi_client->spi_master;\n"
                "\tretries = client->spi_client->retries;\n"
                "\theader_len = sizeof(pg->opcode) + pg->addr_len + pg->dummy_len;\n",
            ),
            (
                "\tstruct cam_camera_spi_inst *pg =\n"
                "\t\t&client->spi_client->cmd_tbl.page_program;\n"
                "\tuint8_t header_len = sizeof(pg->opcode) + pg->addr_len + pg->dummy_len;\n"
                "\tuint16_t len = 0;\n"
                "\tchar buf[CAMERA_SENSOR_I2C_TYPE_MAX];\n"
                "\tchar *tx;\n"
                "\tint rc = -EINVAL;\n"
                "\n"
                "\tif ((addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID)\n"
                "\t\t|| (addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX)\n"
                "\t\t|| (data_type <= CAMERA_SENSOR_I2C_TYPE_INVALID)\n"
                "\t\t|| (data_type != CAMERA_SENSOR_I2C_TYPE_MAX))\n"
                "\t\treturn rc;\n",
                "\tstruct cam_camera_spi_inst *pg;\n"
                "\tuint8_t header_len;\n"
                "\tuint16_t len = 0;\n"
                "\tchar buf[CAMERA_SENSOR_I2C_TYPE_MAX];\n"
                "\tchar *tx;\n"
                "\tint rc = -EINVAL;\n"
                "\n"
                "\tif (!client || !client->spi_client)\n"
                "\t\treturn rc;\n"
                "\tpg = &client->spi_client->cmd_tbl.page_program;\n"
                "\theader_len = sizeof(pg->opcode) + pg->addr_len + pg->dummy_len;\n"
                "\tif ((addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID)\n"
                "\t\t|| (addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX)\n"
                "\t\t|| (pg->addr_len && (uint32_t)addr_type > pg->addr_len)\n"
                "\t\t|| (data_type <= CAMERA_SENSOR_I2C_TYPE_INVALID)\n"
                "\t\t|| (data_type >= CAMERA_SENSOR_I2C_TYPE_MAX))\n"
                "\t\treturn rc;\n",
            ),
            (
                "\tstruct cam_camera_spi_inst *pg =\n"
                "\t\t&client->spi_client->cmd_tbl.page_program;\n"
                "\tconst uint32_t page_size = client->spi_client->page_size;\n"
                "\tuint8_t header_len = sizeof(pg->opcode) + pg->addr_len + pg->dummy_len;\n"
                "\tuint16_t len;\n"
                "\tuint32_t cur_len, end;\n"
                "\tchar *tx, *pdata = data;\n"
                "\tint rc = -EINVAL;\n"
                "\n"
                "\tif ((addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX) ||\n"
                "\t\t(addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID))\n"
                "\t\treturn rc;\n",
                "\tstruct cam_camera_spi_inst *pg;\n"
                "\tuint32_t page_size;\n"
                "\tuint8_t header_len;\n"
                "\tuint32_t len;\n"
                "\tuint32_t cur_len, end;\n"
                "\tchar *tx, *pdata = data;\n"
                "\tint rc = -EINVAL;\n"
                "\n"
                "\tif (!client || !client->spi_client || !data || !num_byte)\n"
                "\t\treturn rc;\n"
                "\tpg = &client->spi_client->cmd_tbl.page_program;\n"
                "\tpage_size = client->spi_client->page_size;\n"
                "\theader_len = sizeof(pg->opcode) + pg->addr_len + pg->dummy_len;\n"
                "\tif (!page_size || (addr_type >= CAMERA_SENSOR_I2C_TYPE_MAX) ||\n"
                "\t\t(addr_type <= CAMERA_SENSOR_I2C_TYPE_INVALID) ||\n"
                "\t\t(pg->addr_len && (uint32_t)addr_type > pg->addr_len) ||\n"
                "\t\tnum_byte > U32_MAX - header_len ||\n"
                "\t\tpage_size > U32_MAX - header_len)\n"
                "\t\treturn rc;\n",
            ),
            (
                "\tstruct cam_camera_spi_inst *se = &client->spi_client->cmd_tbl.erase;\n"
                "\tint rc = 0;\n"
                "\tuint32_t cur;\n"
                "\tuint32_t end = addr + size;\n"
                "\tuint32_t erase_size = client->spi_client->erase_size;\n"
                "\n"
                "\tend = addr + size;\n",
                "\tstruct cam_camera_spi_inst *se;\n"
                "\tint rc = 0;\n"
                "\tuint32_t cur;\n"
                "\tuint32_t end;\n"
                "\tuint32_t erase_size;\n"
                "\n"
                "\tif (!client || !client->spi_client)\n"
                "\t\treturn -EINVAL;\n"
                "\terase_size = client->spi_client->erase_size;\n"
                "\tif (!erase_size || size > U32_MAX - addr)\n"
                "\t\treturn -EINVAL;\n"
                "\tse = &client->spi_client->cmd_tbl.erase;\n"
                "\tend = addr + size;\n",
            ),
        ],
    )

    # =========================================================================
    # 27. techpack/camera/drivers/cam_sensor_module/cam_sensor_utils/cam_sensor_util.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_sensor_utils/cam_sensor_util.c",
        "/* COS17_R10_W2_CAM_SENSOR_UTIL_FIX */",
        "cam_sensor_util.c alloc/overflow, list leak, qtimer put_cpu_buf, poll OOB, power settings pre-check, DT count wrap, gpio/bob/power_up/down fixes",
        [
            (
                "\ttmp = kzalloc(sizeof(struct i2c_settings_list), GFP_KERNEL);\n"
                "\n"
                "\tif (tmp != NULL)\n"
                "\t\tlist_add_tail(&(tmp->list),\n"
                "\t\t\t&(i2c_reg_settings->list_head));\n"
                "\telse\n"
                "\t\treturn NULL;\n"
                "\n"
                "\ttmp->i2c_settings.reg_setting = (struct cam_sensor_i2c_reg_array *)\n"
                "\t\tvzalloc(size * sizeof(struct cam_sensor_i2c_reg_array));\n",
                "\tif (!i2c_reg_settings || !size) /* COS17_R10_W2_CAM_SENSOR_UTIL_FIX */\n"
                "\t\treturn NULL;\n"
                "\n"
                "\ttmp = kzalloc(sizeof(struct i2c_settings_list), GFP_KERNEL);\n"
                "\n"
                "\tif (tmp != NULL)\n"
                "\t\tlist_add_tail(&(tmp->list),\n"
                "\t\t\t&(i2c_reg_settings->list_head));\n"
                "\telse\n"
                "\t\treturn NULL;\n"
                "\n"
                "\ttmp->i2c_settings.reg_setting = (struct cam_sensor_i2c_reg_array *)\n"
                "\t\tvzalloc(array_size(size, sizeof(struct cam_sensor_i2c_reg_array)));\n",
            ),
            (
                "\t\tif (generic_op_code ==\n"
                "\t\t\tCAMERA_SENSOR_WAIT_OP_HW_UCND)\n"
                "\t\t\ti2c_list->i2c_settings.reg_setting[offset - 1].delay =\n"
                "\t\t\t\tcmd_uncond_wait->delay;\n",
                "\t\tif (generic_op_code ==\n"
                "\t\t\tCAMERA_SENSOR_WAIT_OP_HW_UCND) {\n"
                "\t\t\tif (!i2c_list->i2c_settings.reg_setting ||\n"
                "\t\t\t\toffset > i2c_list->i2c_settings.size)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\ti2c_list->i2c_settings.reg_setting[offset - 1].delay =\n"
                "\t\t\t\tcmd_uncond_wait->delay;\n"
                "\t\t}\n",
            ),
            (
                "\tint32_t rc = 0, cnt, payload_count;\n"
                "\n"
                "\tpayload_count = cam_cmd_i2c_random_wr->header.count;\n"
                "\ti2c_list = cam_sensor_get_i2c_ptr(i2c_reg_settings,\n",
                "\tint32_t rc = 0, cnt;\n"
                "\tuint32_t payload_count;\n"
                "\n"
                "\tpayload_count = cam_cmd_i2c_random_wr->header.count;\n"
                "\tif (!payload_count)\n"
                "\t\treturn -EINVAL;\n"
                "\ti2c_list = cam_sensor_get_i2c_ptr(i2c_reg_settings,\n",
            ),
            (
                "\telse\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ti2c_list->i2c_settings.addr_type =\n"
                "\t\tcam_cmd_i2c_continuous_wr->header.addr_type;\n",
                "\telse {\n"
                "\t\tlist_del(&(i2c_list->list));\n"
                "\t\tvfree(i2c_list->i2c_settings.reg_setting);\n"
                "\t\tkfree(i2c_list);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\ti2c_list->i2c_settings.addr_type =\n"
                "\t\tcam_cmd_i2c_continuous_wr->header.addr_type;\n",
            ),
            (
                "\t\trc = cam_sensor_util_get_current_qtimer_ns(&qtime_ns);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR, \"failed to get qtimer rc:%d\");\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "\t\trc = cam_sensor_util_get_current_qtimer_ns(&qtime_ns);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR, \"failed to get qtimer rc:%d\", rc);\n"
                "\t\t\tcam_mem_put_cpu_buf(io_cfg->mem_handle[0]);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "static int32_t cam_sensor_handle_random_read(\n"
                "\tstruct cam_cmd_i2c_random_rd *cmd_i2c_random_rd,\n"
                "\tstruct i2c_settings_array *i2c_reg_settings,\n"
                "\tuint16_t *cmd_length_in_bytes,\n",
                "static int32_t cam_sensor_handle_random_read(\n"
                "\tstruct cam_cmd_i2c_random_rd *cmd_i2c_random_rd,\n"
                "\tstruct i2c_settings_array *i2c_reg_settings,\n"
                "\tuint32_t *cmd_length_in_bytes,\n",
            ),
            (
                "\trc = cam_sensor_get_io_buffer(io_cfg, &(i2c_list->i2c_settings));\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Failed to get read buffer: %d\", rc);\n"
                "\t} else {\n"
                "\t\t*cmd_length_in_bytes = sizeof(struct i2c_rdwr_header) +\n",
                "\trc = cam_sensor_get_io_buffer(io_cfg, &(i2c_list->i2c_settings));\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Failed to get read buffer: %d\", rc);\n"
                "\t\tlist_del(&(i2c_list->list));\n"
                "\t\tvfree(i2c_list->i2c_settings.reg_setting);\n"
                "\t\tkfree(i2c_list);\n"
                "\t} else {\n"
                "\t\t*cmd_length_in_bytes = sizeof(struct i2c_rdwr_header) +\n",
            ),
            (
                "static int32_t cam_sensor_handle_continuous_read(\n"
                "\tstruct cam_cmd_i2c_continuous_rd *cmd_i2c_continuous_rd,\n"
                "\tstruct i2c_settings_array *i2c_reg_settings,\n"
                "\tuint16_t *cmd_length_in_bytes, int32_t *offset,\n",
                "static int32_t cam_sensor_handle_continuous_read(\n"
                "\tstruct cam_cmd_i2c_continuous_rd *cmd_i2c_continuous_rd,\n"
                "\tstruct i2c_settings_array *i2c_reg_settings,\n"
                "\tuint32_t *cmd_length_in_bytes, int32_t *offset,\n",
            ),
            (
                "\trc = cam_sensor_get_io_buffer(io_cfg, &(i2c_list->i2c_settings));\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Failed to get read buffer: %d\", rc);\n"
                "\t} else {\n"
                "\t\t*cmd_length_in_bytes = sizeof(struct cam_cmd_i2c_continuous_rd);\n",
                "\trc = cam_sensor_get_io_buffer(io_cfg, &(i2c_list->i2c_settings));\n"
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Failed to get read buffer: %d\", rc);\n"
                "\t\tlist_del(&(i2c_list->list));\n"
                "\t\tvfree(i2c_list->i2c_settings.reg_setting);\n"
                "\t\tkfree(i2c_list);\n"
                "\t} else {\n"
                "\t\t*cmd_length_in_bytes = sizeof(struct cam_cmd_i2c_continuous_rd);\n",
            ),
            (
                "\t\t\t\t} else if (generic_op_code ==\n"
                "\t\t\t\t\tCAMERA_SENSOR_WAIT_OP_COND) {\n"
                "\t\t\t\t\trc = cam_sensor_handle_poll(\n",
                "\t\t\t\t} else if (generic_op_code ==\n"
                "\t\t\t\t\tCAMERA_SENSOR_WAIT_OP_COND) {\n"
                "\t\t\t\t\tif ((remain_len - byte_cnt) <\n"
                "\t\t\t\t\t\tsizeof(struct cam_cmd_conditional_wait)) {\n"
                "\t\t\t\t\t\tCAM_ERR(CAM_SENSOR,\n"
                "\t\t\t\t\t\t\t\"Not enough poll buffer\");\n"
                "\t\t\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\t\t\tgoto end;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\trc = cam_sensor_handle_poll(\n",
            ),
            (
                "\t\t\tcase CAMERA_SENSOR_CMD_TYPE_I2C_RNDM_RD: {\n"
                "\t\t\t\tuint16_t cmd_length_in_bytes   = 0;\n",
                "\t\t\tcase CAMERA_SENSOR_CMD_TYPE_I2C_RNDM_RD: {\n"
                "\t\t\t\tuint32_t cmd_length_in_bytes   = 0;\n",
            ),
            (
                "\t\t\tcase CAMERA_SENSOR_CMD_TYPE_I2C_CONT_RD: {\n"
                "\t\t\t\tuint16_t cmd_length_in_bytes   = 0;\n",
                "\t\t\tcase CAMERA_SENSOR_CMD_TYPE_I2C_CONT_RD: {\n"
                "\t\t\t\tuint32_t cmd_length_in_bytes   = 0;\n",
            ),
            (
                "\tlist_for_each_entry(i2c_list,\n"
                "\t\t&(i2c_settings->list_head), list) {\n"
                "\t\tread_buff = i2c_list->i2c_settings.read_buff;\n"
                "\t\tbuff_length = i2c_list->i2c_settings.read_buff_len;\n"
                "\t\tif ((read_buff == NULL) || (buff_length == 0)) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR,\n"
                "\t\t\t\t\"Invalid input buffer, buffer: %pK, length: %d\",\n"
                "\t\t\t\tread_buff, buff_length);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (i2c_list->op_code == CAM_SENSOR_I2C_READ_RANDOM) {\n"
                "\t\t\tread_length = i2c_list->i2c_settings.data_type *\n"
                "\t\t\t\ti2c_list->i2c_settings.size;\n"
                "\t\t\tif ((read_length > buff_length) ||\n"
                "\t\t\t\t(read_length < i2c_list->i2c_settings.size)) {\n",
                "\tif (!i2c_settings || !io_master_info)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlist_for_each_entry(i2c_list,\n"
                "\t\t&(i2c_settings->list_head), list) {\n"
                "\t\tread_buff = i2c_list->i2c_settings.read_buff;\n"
                "\t\tbuff_length = i2c_list->i2c_settings.read_buff_len;\n"
                "\t\tif ((read_buff == NULL) || (buff_length == 0) ||\n"
                "\t\t\t!i2c_list->i2c_settings.reg_setting ||\n"
                "\t\t\ti2c_list->i2c_settings.data_type >= CAMERA_SENSOR_I2C_TYPE_MAX) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR,\n"
                "\t\t\t\t\"Invalid input buffer, buffer: %pK, length: %d\",\n"
                "\t\t\t\tread_buff, buff_length);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (i2c_list->op_code == CAM_SENSOR_I2C_READ_RANDOM) {\n"
                "\t\t\tif (i2c_list->i2c_settings.data_type <=\n"
                "\t\t\t\tCAMERA_SENSOR_I2C_TYPE_INVALID ||\n"
                "\t\t\t\tcheck_mul_overflow((uint32_t)i2c_list->i2c_settings.data_type,\n"
                "\t\t\t\ti2c_list->i2c_settings.size, &read_length) ||\n"
                "\t\t\t\t(read_length > buff_length)) {\n",
            ),
            (
                "\t\t} else if (i2c_list->op_code == CAM_SENSOR_I2C_READ_SEQ) {\n"
                "\t\t\tread_length = i2c_list->i2c_settings.size;\n"
                "\t\t\tif (read_length > buff_length) {\n",
                "\t\t} else if (i2c_list->op_code == CAM_SENSOR_I2C_READ_SEQ) {\n"
                "\t\t\tread_length = i2c_list->i2c_settings.size;\n"
                "\t\t\tif (!read_length || read_length > INT_MAX ||\n"
                "\t\t\t\tread_length > buff_length) {\n",
            ),
            (
                "\tint32_t rc = 0, tot_size = 0, last_cmd_type = 0;\n"
                "\tint32_t i = 0, pwr_up = 0, pwr_down = 0;\n"
                "\tstruct cam_sensor_power_setting *pwr_settings;\n"
                "\tvoid *ptr = cmd_buf, *scr;\n"
                "\tstruct common_header *cmm_hdr = (struct common_header *)cmd_buf;\n"
                "\tstruct cam_cmd_power *pwr_cmd =\n"
                "\t\tkzalloc(sizeof(struct cam_cmd_power), GFP_KERNEL);\n"
                "\tif (!pwr_cmd)\n"
                "\t\treturn -ENOMEM;\n"
                "\tmemcpy(pwr_cmd, cmd_buf, sizeof(struct cam_cmd_power));\n"
                "\n"
                "\tif (!pwr_cmd || !cmd_length || cmd_buf_len < (size_t)cmd_length ||\n"
                "\t\tcam_sensor_validate(cmd_buf, cmd_buf_len)) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Invalid Args: pwr_cmd %pK, cmd_length: %d\",\n"
                "\t\t\tpwr_cmd, cmd_length);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_power_command;\n"
                "\t}\n"
                "\n"
                "\tpower_info->power_setting_size = 0;\n"
                "\tpower_info->power_setting =\n"
                "\t\tkzalloc(sizeof(struct cam_sensor_power_setting) *\n"
                "\t\t\tMAX_POWER_CONFIG, GFP_KERNEL);\n"
                "\tif (!power_info->power_setting) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_power_command;\n"
                "\t}\n"
                "\n"
                "\tpower_info->power_down_setting_size = 0;\n"
                "\tpower_info->power_down_setting =\n"
                "\t\tkzalloc(sizeof(struct cam_sensor_power_setting) *\n"
                "\t\t\tMAX_POWER_CONFIG, GFP_KERNEL);\n"
                "\tif (!power_info->power_down_setting) {\n"
                "\t\tkfree(power_info->power_setting);\n"
                "\t\tpower_info->power_setting = NULL;\n"
                "\t\tpower_info->power_setting_size = 0;\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_power_command;\n"
                "\t}\n",
                "\tint32_t rc = 0, last_cmd_type = 0;\n"
                "\tsize_t tot_size = 0;\n"
                "\tint32_t i = 0, pwr_up = 0, pwr_down = 0;\n"
                "\tstruct cam_sensor_power_setting *pwr_settings;\n"
                "\tvoid *ptr = cmd_buf, *scr;\n"
                "\tstruct common_header *cmm_hdr = (struct common_header *)cmd_buf;\n"
                "\n"
                "\tif (!cmd_buf || !power_info || !cmd_length ||\n"
                "\t\tcmd_buf_len < (size_t)cmd_length ||\n"
                "\t\tcam_sensor_validate(cmd_buf, cmd_buf_len)) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Invalid Args: cmd_buf %pK, cmd_length: %u\",\n"
                "\t\t\tcmd_buf, cmd_length);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tkfree(power_info->power_setting);\n"
                "\tpower_info->power_setting = NULL;\n"
                "\tkfree(power_info->power_down_setting);\n"
                "\tpower_info->power_down_setting = NULL;\n"
                "\n"
                "\tpower_info->power_setting_size = 0;\n"
                "\tpower_info->power_setting =\n"
                "\t\tkzalloc(sizeof(struct cam_sensor_power_setting) *\n"
                "\t\t\tMAX_POWER_CONFIG, GFP_KERNEL);\n"
                "\tif (!power_info->power_setting)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tpower_info->power_down_setting_size = 0;\n"
                "\tpower_info->power_down_setting =\n"
                "\t\tkzalloc(sizeof(struct cam_sensor_power_setting) *\n"
                "\t\t\tMAX_POWER_CONFIG, GFP_KERNEL);\n"
                "\tif (!power_info->power_down_setting) {\n"
                "\t\tkfree(power_info->power_setting);\n"
                "\t\tpower_info->power_setting = NULL;\n"
                "\t\tpower_info->power_setting_size = 0;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\t\t\tfor (i = 0; i < pwr_cmd->count; i++, pwr_up++) {\n"
                "\t\t\t\tpower_info->power_setting[pwr_up].seq_type =\n"
                "\t\t\t\tpwr_cmd->power_settings[i].power_seq_type;\n"
                "\t\t\t\tpower_info->power_setting[pwr_up].config_val =\n"
                "\t\t\t\tpwr_cmd->power_settings[i].config_val_low;\n"
                "\t\t\t\tpower_info->power_setting[pwr_up].delay = 0;\n"
                "\t\t\t\tif (i) {\n"
                "\t\t\t\t\tscr = scr +\n"
                "\t\t\t\t\t\tsizeof(\n"
                "\t\t\t\t\t\tstruct cam_power_settings);\n"
                "\t\t\t\t\ttot_size = tot_size +\n"
                "\t\t\t\t\t\tsizeof(\n"
                "\t\t\t\t\t\tstruct cam_power_settings);\n"
                "\t\t\t\t}\n"
                "\t\t\t\tif (tot_size > cmd_length) {\n"
                "\t\t\t\t\tCAM_ERR(CAM_SENSOR,\n"
                "\t\t\t\t\t\t\"Error: Cmd Buffer is wrong\");\n"
                "\t\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\t\tgoto free_power_settings;\n"
                "\t\t\t\t}\n",
                "\t\t\tfor (i = 0; i < pwr_cmd->count; i++, pwr_up++) {\n"
                "\t\t\t\tif (i) {\n"
                "\t\t\t\t\tscr = scr +\n"
                "\t\t\t\t\t\tsizeof(\n"
                "\t\t\t\t\t\tstruct cam_power_settings);\n"
                "\t\t\t\t\ttot_size = tot_size +\n"
                "\t\t\t\t\t\tsizeof(\n"
                "\t\t\t\t\t\tstruct cam_power_settings);\n"
                "\t\t\t\t}\n"
                "\t\t\t\tif (tot_size > (size_t)cmd_length) {\n"
                "\t\t\t\t\tCAM_ERR(CAM_SENSOR,\n"
                "\t\t\t\t\t\t\"Error: Cmd Buffer is wrong\");\n"
                "\t\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\t\tgoto free_power_settings;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tpower_info->power_setting[pwr_up].seq_type =\n"
                "\t\t\t\tpwr_cmd->power_settings[i].power_seq_type;\n"
                "\t\t\t\tpower_info->power_setting[pwr_up].config_val =\n"
                "\t\t\t\tpwr_cmd->power_settings[i].config_val_low;\n"
                "\t\t\t\tpower_info->power_setting[pwr_up].delay = 0;\n",
            ),
            (
                "\t\t\ttot_size = tot_size +\n"
                "\t\t\t\tsizeof(struct cam_cmd_unconditional_wait);\n"
                "\t\t\tif (tot_size > cmd_length) {\n"
                "\t\t\t\tCAM_ERR(CAM_SENSOR, \"Command Buffer is wrong\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n",
                "\t\t\ttot_size = tot_size +\n"
                "\t\t\t\tsizeof(struct cam_cmd_unconditional_wait);\n"
                "\t\t\tif (tot_size > (size_t)cmd_length) {\n"
                "\t\t\t\tCAM_ERR(CAM_SENSOR, \"Command Buffer is wrong\");\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto free_power_settings;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t\tfor (i = 0; i < pwr_cmd->count; i++, pwr_down++) {\n"
                "\t\t\t\tpwr_settings =\n"
                "\t\t\t\t&power_info->power_down_setting[pwr_down];\n"
                "\t\t\t\tpwr_settings->seq_type =\n"
                "\t\t\t\tpwr_cmd->power_settings[i].power_seq_type;\n"
                "\t\t\t\tpwr_settings->config_val =\n"
                "\t\t\t\tpwr_cmd->power_settings[i].config_val_low;\n"
                "\t\t\t\tpower_info->power_down_setting[pwr_down].delay\n"
                "\t\t\t\t\t= 0;\n"
                "\t\t\t\tif (i) {\n"
                "\t\t\t\t\tscr = scr +\n"
                "\t\t\t\t\t\tsizeof(\n"
                "\t\t\t\t\t\tstruct cam_power_settings);\n"
                "\t\t\t\t\ttot_size =\n"
                "\t\t\t\t\t\ttot_size +\n"
                "\t\t\t\t\t\tsizeof(\n"
                "\t\t\t\t\t\tstruct cam_power_settings);\n"
                "\t\t\t\t}\n"
                "\t\t\t\tif (tot_size > cmd_length) {\n"
                "\t\t\t\t\tCAM_ERR(CAM_SENSOR,\n"
                "\t\t\t\t\t\t\"Command Buffer is wrong\");\n"
                "\t\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\t\tgoto free_power_settings;\n"
                "\t\t\t\t}\n",
                "\t\t\tfor (i = 0; i < pwr_cmd->count; i++, pwr_down++) {\n"
                "\t\t\t\tif (i) {\n"
                "\t\t\t\t\tscr = scr +\n"
                "\t\t\t\t\t\tsizeof(\n"
                "\t\t\t\t\t\tstruct cam_power_settings);\n"
                "\t\t\t\t\ttot_size =\n"
                "\t\t\t\t\t\ttot_size +\n"
                "\t\t\t\t\t\tsizeof(\n"
                "\t\t\t\t\t\tstruct cam_power_settings);\n"
                "\t\t\t\t}\n"
                "\t\t\t\tif (tot_size > (size_t)cmd_length) {\n"
                "\t\t\t\t\tCAM_ERR(CAM_SENSOR,\n"
                "\t\t\t\t\t\t\"Command Buffer is wrong\");\n"
                "\t\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\t\tgoto free_power_settings;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tpwr_settings =\n"
                "\t\t\t\t&power_info->power_down_setting[pwr_down];\n"
                "\t\t\t\tpwr_settings->seq_type =\n"
                "\t\t\t\tpwr_cmd->power_settings[i].power_seq_type;\n"
                "\t\t\t\tpwr_settings->config_val =\n"
                "\t\t\t\tpwr_cmd->power_settings[i].config_val_low;\n"
                "\t\t\t\tpower_info->power_down_setting[pwr_down].delay\n"
                "\t\t\t\t\t= 0;\n",
            ),
            (
                "\tgoto free_power_command;\n"
                "free_power_settings:\n"
                "\tkfree(power_info->power_down_setting);\n"
                "\tkfree(power_info->power_setting);\n"
                "\tpower_info->power_down_setting = NULL;\n"
                "\tpower_info->power_setting = NULL;\n"
                "\tpower_info->power_down_setting_size = 0;\n"
                "\tpower_info->power_setting_size = 0;\n"
                "free_power_command:\n"
                "\tkfree(pwr_cmd);\n"
                "\tpwr_cmd = NULL;\n"
                "\treturn rc;\n",
                "\treturn rc;\n"
                "free_power_settings:\n"
                "\tkfree(power_info->power_down_setting);\n"
                "\tkfree(power_info->power_setting);\n"
                "\tpower_info->power_down_setting = NULL;\n"
                "\tpower_info->power_setting = NULL;\n"
                "\tpower_info->power_down_setting_size = 0;\n"
                "\tpower_info->power_setting_size = 0;\n"
                "\treturn rc;\n",
            ),
            (
                "\tcount = of_property_count_strings(of_node, \"qcom,cam-power-seq-type\");\n"
                "\tpower_info->power_setting_size = count;\n"
                "\n"
                "\tCAM_DBG(CAM_SENSOR, \"qcom,cam-power-seq-type count %d\", count);\n"
                "\n"
                "\tif (count <= 0)\n"
                "\t\treturn 0;\n",
                "\tcount = of_property_count_strings(of_node, \"qcom,cam-power-seq-type\");\n"
                "\n"
                "\tCAM_DBG(CAM_SENSOR, \"qcom,cam-power-seq-type count %d\", count);\n"
                "\n"
                "\tif (count <= 0)\n"
                "\t\treturn 0;\n"
                "\tif (count > MAX_POWER_CONFIG)\n"
                "\t\treturn -EINVAL;\n"
                "\tpower_info->power_setting_size = count;\n",
            ),
            (
                "ERROR1:\n"
                "\tkfree(ps);\n"
                "\treturn rc;\n",
                "ERROR1:\n"
                "\tkfree(ps);\n"
                "\tpower_info->power_setting = NULL;\n"
                "\tpower_info->power_setting_size = 0;\n"
                "\treturn rc;\n",
            ),
            (
                "\t\t} else if (val >= gpio_array_size) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR, \"gpio-vio invalid %d\", val);\n"
                "\t\t\tgoto free_gpio_info;\n"
                "\t\t}\n",
                "\t\t} else if (val >= gpio_array_size) {\n"
                "\t\t\tCAM_ERR(CAM_SENSOR, \"gpio-vio invalid %d\", val);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto free_gpio_info;\n"
                "\t\t}\n",
            ),
            (
                "free_gpio_info:\n"
                "\tkfree(gpio_num_info);\n"
                "\tgpio_num_info = NULL;\n"
                "\treturn rc;\n",
                "free_gpio_info:\n"
                "\tkfree(gpio_num_info);\n"
                "\t*pgpio_num_info = NULL;\n"
                "\treturn rc;\n",
            ),
            (
                "int cam_sensor_bob_pwm_mode_switch(struct cam_hw_soc_info *soc_info,\n"
                "\tint bob_reg_idx, bool flag)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tuint32_t op_current =\n"
                "\t\t(flag == true) ? soc_info->rgltr_op_mode[bob_reg_idx] : 0;\n",
                "int cam_sensor_bob_pwm_mode_switch(struct cam_hw_soc_info *soc_info,\n"
                "\tint bob_reg_idx, bool flag)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tuint32_t op_current;\n"
                "\n"
                "\tif (!soc_info || bob_reg_idx < 0 ||\n"
                "\t\tbob_reg_idx >= soc_info->num_rgltr)\n"
                "\t\treturn -EINVAL;\n"
                "\top_current =\n"
                "\t\t(flag == true) ? soc_info->rgltr_op_mode[bob_reg_idx] : 0;\n",
            ),
            (
                "\tif (!gpio_num_info) {\n"
                "\t\tCAM_INFO(CAM_SENSOR, \"Input Parameters are not proper\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_SENSOR, \"Seq type: %d, config: %d\", seq_type, val);\n"
                "\n"
                "\tgpio_offset = seq_type;\n",
                "\tif (!gpio_num_info || seq_type < 0 ||\n"
                "\t\tseq_type >= SENSOR_SEQ_TYPE_MAX) {\n"
                "\t\tCAM_INFO(CAM_SENSOR, \"Input Parameters are not proper\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tCAM_DBG(CAM_SENSOR, \"Seq type: %d, config: %d\", seq_type, val);\n"
                "\n"
                "\tgpio_offset = seq_type;\n",
            ),
            (
                "\tif (!ctrl) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Invalid ctrl handle\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!ctrl || !soc_info) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Invalid ctrl handle\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ctrl->power_setting_size > MAX_POWER_CONFIG ||\n"
                "\t\t(ctrl->power_setting_size && !ctrl->power_setting))\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\t\t\tif (power_setting->seq_val >= soc_info->num_clk) {\n"
                "\t\t\t\tCAM_ERR(CAM_SENSOR, \"clk index %d >= max %u\",\n"
                "\t\t\t\t\tpower_setting->seq_val,\n"
                "\t\t\t\t\tsoc_info->num_clk);\n"
                "\t\t\t\tgoto power_up_failed;\n"
                "\t\t\t}\n",
                "\t\t\tif (power_setting->seq_val >= soc_info->num_clk) {\n"
                "\t\t\t\tCAM_ERR(CAM_SENSOR, \"clk index %d >= max %u\",\n"
                "\t\t\t\t\tpower_setting->seq_val,\n"
                "\t\t\t\t\tsoc_info->num_clk);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto power_up_failed;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t\tfor (j = 0; j < soc_info->num_clk; j++) {\n"
                "\t\t\t\trc = cam_soc_util_clk_enable(soc_info->clk[j],\n"
                "\t\t\t\t\tsoc_info->clk_name[j],\n"
                "\t\t\t\t\tsoc_info->clk_rate[0][j],\n"
                "\t\t\t\t\tNULL);\n"
                "\t\t\t\tif (rc)\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t}\n",
                "\t\t\tfor (j = 0; j < soc_info->num_clk; j++) {\n"
                "\t\t\t\trc = cam_soc_util_clk_enable(soc_info->clk[j],\n"
                "\t\t\t\t\tsoc_info->clk_name[j],\n"
                "\t\t\t\t\tsoc_info->clk_rate[0][j],\n"
                "\t\t\t\t\tNULL);\n"
                "\t\t\t\tif (rc) {\n"
                "\t\t\t\t\tfor (i = j - 1; i >= 0; i--)\n"
                "\t\t\t\t\t\tcam_soc_util_clk_disable(\n"
                "\t\t\t\t\t\t\tsoc_info->clk[i],\n"
                "\t\t\t\t\t\t\tsoc_info->clk_name[i]);\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t\tif (no_gpio) {\n"
                "\t\t\t\tCAM_ERR(CAM_SENSOR, \"request gpio failed\");\n"
                "\t\t\t\tgoto power_up_failed;\n"
                "\t\t\t}\n"
                "\t\t\tif (!gpio_num_info) {\n"
                "\t\t\t\tCAM_ERR(CAM_SENSOR, \"Invalid gpio_num_info\");\n"
                "\t\t\t\tgoto power_up_failed;\n"
                "\t\t\t}\n",
                "\t\t\tif (no_gpio) {\n"
                "\t\t\t\tCAM_ERR(CAM_SENSOR, \"request gpio failed\");\n"
                "\t\t\t\trc = no_gpio;\n"
                "\t\t\t\tgoto power_up_failed;\n"
                "\t\t\t}\n"
                "\t\t\tif (!gpio_num_info) {\n"
                "\t\t\t\tCAM_ERR(CAM_SENSOR, \"Invalid gpio_num_info\");\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto power_up_failed;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t\tif (power_setting->seq_val >= CAM_VREG_MAX) {\n"
                "\t\t\t\tCAM_ERR(CAM_SENSOR, \"vreg index %d >= max %d\",\n"
                "\t\t\t\t\tpower_setting->seq_val,\n"
                "\t\t\t\t\tCAM_VREG_MAX);\n"
                "\t\t\t\tgoto power_up_failed;\n"
                "\t\t\t}\n",
                "\t\t\tif (power_setting->seq_val >= CAM_VREG_MAX) {\n"
                "\t\t\t\tCAM_ERR(CAM_SENSOR, \"vreg index %d >= max %d\",\n"
                "\t\t\t\t\tpower_setting->seq_val,\n"
                "\t\t\t\t\tCAM_VREG_MAX);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto power_up_failed;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t\t\trc =  cam_soc_util_regulator_disable(\n"
                "\t\t\t\t\tsoc_info->rgltr[vreg_idx],\n"
                "\t\t\t\t\tsoc_info->rgltr_name[vreg_idx],\n"
                "\t\t\t\t\tsoc_info->rgltr_min_volt[vreg_idx],\n"
                "\t\t\t\t\tsoc_info->rgltr_max_volt[vreg_idx],\n"
                "\t\t\t\t\tsoc_info->rgltr_op_mode[vreg_idx],\n"
                "\t\t\t\t\tsoc_info->rgltr_delay[vreg_idx]);\n"
                "\n"
                "\t\t\t\tif (rc) {\n",
                "\t\t\t\tret = cam_soc_util_regulator_disable(\n"
                "\t\t\t\t\tsoc_info->rgltr[vreg_idx],\n"
                "\t\t\t\t\tsoc_info->rgltr_name[vreg_idx],\n"
                "\t\t\t\t\tsoc_info->rgltr_min_volt[vreg_idx],\n"
                "\t\t\t\t\tsoc_info->rgltr_max_volt[vreg_idx],\n"
                "\t\t\t\t\tsoc_info->rgltr_op_mode[vreg_idx],\n"
                "\t\t\t\t\tsoc_info->rgltr_delay[vreg_idx]);\n"
                "\n"
                "\t\t\t\tif (ret) {\n",
            ),
            (
                "\t\tdevm_pinctrl_put(ctrl->pinctrl_info.pinctrl);\n"
                "\t}\n"
                "\n"
                "\tctrl->cam_pinctrl_status = 0;\n",
                "\t\tif (ctrl->pinctrl_info.pinctrl) {\n"
                "\t\t\tdevm_pinctrl_put(ctrl->pinctrl_info.pinctrl);\n"
                "\t\t\tctrl->pinctrl_info.pinctrl = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tctrl->cam_pinctrl_status = 0;\n",
            ),
            (
                "\tif (ctrl->power_down_setting_size > MAX_POWER_CONFIG) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Invalid: power setting size %d\",\n"
                "\t\t\tctrl->power_setting_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (ctrl->power_down_setting_size > MAX_POWER_CONFIG ||\n"
                "\t\t(ctrl->power_down_setting_size && !ctrl->power_down_setting)) {\n"
                "\t\tCAM_ERR(CAM_SENSOR, \"Invalid: power setting size %d\",\n"
                "\t\t\tctrl->power_down_setting_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\t\t\tif (!gpio_num_info->valid[pd->seq_type])\n"
                "\t\t\t\tcontinue;\n",
                "\t\t\tif (!gpio_num_info || !gpio_num_info->valid[pd->seq_type])\n"
                "\t\t\t\tcontinue;\n",
            ),
            (
                "\t\t\tif (ps) {\n"
                "\t\t\t\tif (pd->seq_val < num_vreg) {\n",
                "\t\t\tif (ps) {\n"
                "\t\t\t\tif (ps->seq_val < num_vreg) {\n",
            ),
            (
                "\t\tdevm_pinctrl_put(ctrl->pinctrl_info.pinctrl);\n"
                "\t}\n"
                "\n"
                "\tcam_sensor_util_request_gpio_table(soc_info, 0);\n",
                "\t\tif (ctrl->pinctrl_info.pinctrl) {\n"
                "\t\t\tdevm_pinctrl_put(ctrl->pinctrl_info.pinctrl);\n"
                "\t\t\tctrl->pinctrl_info.pinctrl = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tcam_sensor_util_request_gpio_table(soc_info, 0);\n",
            ),
        ],
    )
