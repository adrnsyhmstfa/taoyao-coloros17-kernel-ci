"""Per-folder kernel audit patches for techpack/camera."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in techpack/camera."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_actuator/cam_actuator_core.c",
        "/* COS17_CAM_ACTUATOR_NULL_ORDER_FIX */",
        "cam_actuator_core.c defer &a_ctrl->soc_info until after NULL check",
        [
            (
                "\tstruct cam_sensor_power_ctrl_t *power_info;\n"
                "\tstruct cam_hw_soc_info *soc_info = &a_ctrl->soc_info;\n"
                "\tstruct cam_actuator_soc_private  *soc_private;\n\n"
                "\tif (!a_ctrl) {",
                "\tstruct cam_sensor_power_ctrl_t *power_info;\n"
                "\tstruct cam_hw_soc_info *soc_info = NULL; /* COS17_CAM_ACTUATOR_NULL_ORDER_FIX */\n"
                "\tstruct cam_actuator_soc_private  *soc_private;\n\n"
                "\tif (!a_ctrl) {",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_ois/cam_ois_core.c",
        "/* COS17_CAM_OIS_NULL_ORDER_FIX */",
        "cam_ois_core.c defer &o_ctrl->soc_info until after NULL check",
        [
            (
                "\tstruct cam_sensor_power_ctrl_t  *power_info;\n"
                "\tstruct cam_hw_soc_info          *soc_info =\n"
                "\t\t&o_ctrl->soc_info;\n"
                "\tstruct cam_ois_soc_private *soc_private;\n\n"
                "\tif (!o_ctrl) {",
                "\tstruct cam_sensor_power_ctrl_t  *power_info;\n"
                "\tstruct cam_hw_soc_info          *soc_info = NULL; /* COS17_CAM_OIS_NULL_ORDER_FIX */\n"
                "\tstruct cam_ois_soc_private *soc_private;\n\n"
                "\tif (!o_ctrl) {",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_sensor/cam_sensor_core.c",
        "/* COS17_CAM_SENSOR_NULL_ORDER_FIX */",
        "cam_sensor_core.c defer &s_ctrl->soc_info until after NULL check",
        [
            (
                "\tstruct cam_camera_slave_info *slave_info;\n"
                "\tstruct cam_hw_soc_info *soc_info =\n"
                "\t\t&s_ctrl->soc_info;\n\n"
                "\tif (!s_ctrl) {\n"
                '\t\tCAM_ERR(CAM_SENSOR, "failed: %pK", s_ctrl);\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tstruct cam_camera_slave_info *slave_info;\n"
                "\tstruct cam_hw_soc_info *soc_info = NULL; /* COS17_CAM_SENSOR_NULL_ORDER_FIX */\n\n"
                "\tif (!s_ctrl) {\n"
                '\t\tCAM_ERR(CAM_SENSOR, "failed: %pK", s_ctrl);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tsoc_info = &s_ctrl->soc_info;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/ife_csid_hw/cam_ife_csid_core.c",
        "/* COS17_CAM_CSID_VC_DT_OVERLAP_FIX */",
        "cam_ife_csid_core.c fix always-true || version check in cam_ife_match_vc_dt_pair",
        [
            (
                "\tif ((camera_hw_version != CAM_CPAS_TITAN_480_V100) ||\n"
                "\t\t(camera_hw_version != CAM_CPAS_TITAN_580_V100) ||\n"
                "\t\t(camera_hw_version != CAM_CPAS_TITAN_570_V200))\n"
                "\t\tnum_valid_vc_dt = 1;",
                "\tif ((camera_hw_version != CAM_CPAS_TITAN_480_V100) && /* COS17_CAM_CSID_VC_DT_OVERLAP_FIX */\n"
                "\t\t(camera_hw_version != CAM_CPAS_TITAN_580_V100) &&\n"
                "\t\t(camera_hw_version != CAM_CPAS_TITAN_570_V200))\n"
                "\t\tnum_valid_vc_dt = 1;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/cam_isp_dev.c",
        "/* COS17_CAM_ISP_DEV_ERR_RC_FIX */",
        "cam_isp_dev.c return -ENOMEM and preserve error rc across cam_subdev_remove",
        [
            (
                "\tif (!g_isp_dev.ctx) {\n"
                "\t\tCAM_ERR(CAM_ISP,\n"
                '\t\t\t"Mem Allocation failed for ISP base context");\n'
                "\t\tgoto unregister;\n"
                "\t}\n\n"
                "\tg_isp_dev.ctx_isp = kcalloc(g_isp_dev.max_context,\n"
                "\t\tsizeof(struct cam_isp_context),\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!g_isp_dev.ctx_isp) {\n"
                "\t\tCAM_ERR(CAM_ISP,\n"
                '\t\t\t"Mem Allocation failed for Isp private context");\n'
                "\t\tkfree(g_isp_dev.ctx);\n"
                "\t\tg_isp_dev.ctx = NULL;\n"
                "\t\tgoto unregister;\n"
                "\t}",
                "\tif (!g_isp_dev.ctx) { /* COS17_CAM_ISP_DEV_ERR_RC_FIX */\n"
                "\t\tCAM_ERR(CAM_ISP,\n"
                '\t\t\t"Mem Allocation failed for ISP base context");\n'
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto unregister;\n"
                "\t}\n\n"
                "\tg_isp_dev.ctx_isp = kcalloc(g_isp_dev.max_context,\n"
                "\t\tsizeof(struct cam_isp_context),\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!g_isp_dev.ctx_isp) {\n"
                "\t\tCAM_ERR(CAM_ISP,\n"
                '\t\t\t"Mem Allocation failed for Isp private context");\n'
                "\t\tkfree(g_isp_dev.ctx);\n"
                "\t\tg_isp_dev.ctx = NULL;\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto unregister;\n"
                "\t}",
            ),
            (
                "unregister:\n"
                "\trc = cam_subdev_remove(&g_isp_dev.sd);\n"
                "err:\n"
                "\treturn rc;",
                "unregister:\n"
                "\tcam_subdev_remove(&g_isp_dev.sd);\n"
                "err:\n"
                "\treturn rc;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/sfe_top/cam_sfe_top.c",
        "/* COS17_CAM_SFE_TOP_ENOMEM_FIX */",
        "cam_sfe_top.c return -ENOMEM on path_data allocation failure",
        [
            (
                "\t\t\tif (!path_data) {\n"
                "\t\t\t\tCAM_DBG(CAM_SFE,\n"
                '\t\t\t\t\t"Failed to alloc SFE [%u] pix data",\n'
                "\t\t\t\t\thw_intf->hw_idx);\n"
                "\t\t\t\tgoto deinit_resources;\n"
                "\t\t\t}",
                "\t\t\tif (!path_data) { /* COS17_CAM_SFE_TOP_ENOMEM_FIX */\n"
                "\t\t\t\tCAM_DBG(CAM_SFE,\n"
                '\t\t\t\t\t"Failed to alloc SFE [%u] pix data",\n'
                "\t\t\t\t\thw_intf->hw_idx);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tgoto deinit_resources;\n"
                "\t\t\t}",
            ),
            (
                "\t\t\tif (!path_data) {\n"
                "\t\t\t\tCAM_DBG(CAM_SFE,\n"
                '\t\t\t\t\t"Failed to alloc SFE [%u] rdi data res_id: %u",\n'
                "\t\t\t\t\thw_intf->hw_idx,\n"
                "\t\t\t\t\t(CAM_ISP_HW_SFE_IN_RDI0 + j));\n"
                "\t\t\t\tgoto deinit_resources;\n"
                "\t\t\t}",
                "\t\t\tif (!path_data) {\n"
                "\t\t\t\tCAM_DBG(CAM_SFE,\n"
                '\t\t\t\t\t"Failed to alloc SFE [%u] rdi data res_id: %u",\n'
                "\t\t\t\t\thw_intf->hw_idx,\n"
                "\t\t\t\t\t(CAM_ISP_HW_SFE_IN_RDI0 + j));\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tgoto deinit_resources;\n"
                "\t\t\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_ois/cam_ois_dev.c",
        "/* COS17_CAM_OIS_DEV_ENOMEM_FIX */",
        "cam_ois_dev.c return -ENOMEM on cci_client allocation failure",
        [
            (
                "\to_ctrl->io_master_info.cci_client = kzalloc(\n"
                "\t\tsizeof(struct cam_sensor_cci_client), GFP_KERNEL);\n"
                "\tif (!o_ctrl->io_master_info.cci_client)\n"
                "\t\tgoto free_o_ctrl;",
                "\to_ctrl->io_master_info.cci_client = kzalloc(\n"
                "\t\tsizeof(struct cam_sensor_cci_client), GFP_KERNEL);\n"
                "\tif (!o_ctrl->io_master_info.cci_client) { /* COS17_CAM_OIS_DEV_ENOMEM_FIX */\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_o_ctrl;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_utils/cam_soc_util.c",
        "/* COS17_CAM_SOC_UTIL_GPIO_ERR_FIX */",
        "cam_soc_util.c return -ENOMEM and free gpio_array on gconf OOM",
        [
            (
                "\tgpio_array = kcalloc(gpio_array_size, sizeof(uint16_t), GFP_KERNEL);\n"
                "\tif (!gpio_array)\n"
                "\t\tgoto free_gpio_conf;\n\n"
                "\tfor (i = 0; i < gpio_array_size; i++) {\n"
                "\t\tgpio_array[i] = of_get_gpio(of_node, i);\n"
                '\t\tCAM_DBG(CAM_UTIL, "gpio_array[%d] = %d", i, gpio_array[i]);\n'
                "\t}\n\n"
                "\tgconf = kzalloc(sizeof(*gconf), GFP_KERNEL);\n"
                "\tif (!gconf)\n"
                "\t\treturn -ENOMEM;",
                "\tgpio_array = kcalloc(gpio_array_size, sizeof(uint16_t), GFP_KERNEL);\n"
                "\tif (!gpio_array) { /* COS17_CAM_SOC_UTIL_GPIO_ERR_FIX */\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_gpio_conf;\n"
                "\t}\n\n"
                "\tfor (i = 0; i < gpio_array_size; i++) {\n"
                "\t\tgpio_array[i] = of_get_gpio(of_node, i);\n"
                '\t\tCAM_DBG(CAM_UTIL, "gpio_array[%d] = %d", i, gpio_array[i]);\n'
                "\t}\n\n"
                "\tgconf = kzalloc(sizeof(*gconf), GFP_KERNEL);\n"
                "\tif (!gconf) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_gpio_array;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_cpas/cam_cpas_soc.c",
        "/* COS17_CAM_CPAS_SOC_REF_BOUNDS_FIX */",
        "cam_cpas_soc.c put camnoc_node/parent_node and bounds-check parent cell-index",
        [
            (
                "\t\tif (*camnoc_idx >=\n"
                "\t\t\tCAM_CPAS_MAX_AXI_PORTS) {\n"
                '\t\t\tCAM_ERR(CAM_CPAS, "CAMNOC axi index overshoot %d",\n'
                "\t\t\t\t*camnoc_idx);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
                "\t\tif (*camnoc_idx >= /* COS17_CAM_CPAS_SOC_REF_BOUNDS_FIX */\n"
                "\t\t\tCAM_CPAS_MAX_AXI_PORTS) {\n"
                '\t\t\tCAM_ERR(CAM_CPAS, "CAMNOC axi index overshoot %d",\n'
                "\t\t\t\t*camnoc_idx);\n"
                "\t\t\tof_node_put(camnoc_node);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
            ),
            (
                "\t\t\tparent_node = of_parse_phandle(curr_node,\n"
                '\t\t\t\t"parent-node", 0);\n'
                "\t\t\tif (parent_node) {\n"
                '\t\t\t\tof_property_read_u32(parent_node, "cell-index",\n'
                "\t\t\t\t\t&cell_idx);\n"
                "\t\t\t\tcurr_node_ptr->parent_node =\n"
                "\t\t\t\t\tsoc_private->tree_node[cell_idx];\n"
                "\t\t\t} else {",
                "\t\t\tparent_node = of_parse_phandle(curr_node,\n"
                '\t\t\t\t"parent-node", 0);\n'
                "\t\t\tif (parent_node) {\n"
                '\t\t\t\trc = of_property_read_u32(parent_node, "cell-index",\n'
                "\t\t\t\t\t&cell_idx);\n"
                "\t\t\t\tof_node_put(parent_node);\n"
                "\t\t\t\tif (rc || cell_idx >= CAM_CPAS_MAX_TREE_NODES) {\n"
                '\t\t\t\t\tCAM_ERR(CAM_CPAS, "Invalid parent cell idx %u rc:%d",\n'
                "\t\t\t\t\t\tcell_idx, rc);\n"
                "\t\t\t\t\tof_node_put(curr_node);\n"
                "\t\t\t\t\tof_node_put(level_node);\n"
                "\t\t\t\t\treturn rc ? rc : -EINVAL;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tcurr_node_ptr->parent_node =\n"
                "\t\t\t\t\tsoc_private->tree_node[cell_idx];\n"
                "\t\t\t} else {",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_smmu/cam_smmu_api.c",
        "/* COS17_CAM_SMMU_OOB_CURSOR_FIX */",
        "cam_smmu_api.c use closest_mapping->len instead of exhausted list cursor",
        [
            (
                '\t\t\t"Closest map fd %d 0x%lx %llu-%llu 0x%lx-0x%lx buf=%pK mem %0x",\n'
                "\t\t\tclosest_mapping->ion_fd, current_addr,\n"
                "\t\t\tmapping->len, closest_mapping->len,\n"
                "\t\t\t(unsigned long)closest_mapping->paddr,\n"
                "\t\t\t(unsigned long)closest_mapping->paddr + mapping->len,",
                '\t\t\t"Closest map fd %d 0x%lx %llu-%llu 0x%lx-0x%lx buf=%pK mem %0x", /* COS17_CAM_SMMU_OOB_CURSOR_FIX */\n'
                "\t\t\tclosest_mapping->ion_fd, current_addr,\n"
                "\t\t\tclosest_mapping->len, closest_mapping->len,\n"
                "\t\t\t(unsigned long)closest_mapping->paddr,\n"
                "\t\t\t(unsigned long)closest_mapping->paddr + closest_mapping->len,",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/cam_ife_hw_mgr.c",
        "/* COS17_CAM_IFE_BUS_RD_DEINIT_FIX */",
        "cam_ife_hw_mgr.c jump to deinit on BUS RD init failure instead of leaking resources",
        [
            (
                "\t\tif (rc) {\n"
                '\t\t\tCAM_ERR(CAM_ISP, "Can not IFE BUS RD (%d)",\n'
                "\t\t\t\t hw_mgr_res->res_id);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
                "\t\tif (rc) { /* COS17_CAM_IFE_BUS_RD_DEINIT_FIX */\n"
                '\t\t\tCAM_ERR(CAM_ISP, "Can not IFE BUS RD (%d)",\n'
                "\t\t\t\t hw_mgr_res->res_id);\n"
                "\t\t\tgoto deinit;\n"
                "\t\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/sfe_hw/sfe_bus/cam_sfe_bus_rd.c",
        "/* COS17_CAM_SFE_BUS_RM_IDX_TYPE_FIX */",
        "cam_sfe_bus_rd.c use signed int for rm_idx before < 0 check",
        [
            (
                "\tuint32_t                                rm_idx = 0;",
                "\tint                                     rm_idx = 0; /* COS17_CAM_SFE_BUS_RM_IDX_TYPE_FIX */",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/vfe_hw/vfe_bus/cam_vfe_bus_rd_ver1.c",
        "/* COS17_CAM_VFE_RD_RM_IDX_TYPE_FIX */",
        "cam_vfe_bus_rd_ver1.c use signed int for rm_idx before < 0 check",
        [
            (
                "\tuint32_t                                     rm_idx = 0;",
                "\tint                                          rm_idx = 0; /* COS17_CAM_VFE_RD_RM_IDX_TYPE_FIX */",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/vfe_hw/vfe_bus/cam_vfe_bus_ver2.c",
        "/* COS17_CAM_VFE_WM_IDX_TYPE_FIX */",
        "cam_vfe_bus_ver2.c use signed int for wm_idx before < 0 check",
        [
            (
                "\tuint32_t wm_idx = 0;\n"
                "\tstruct cam_isp_resource_node              *wm_res_local = NULL;",
                "\tint wm_idx = 0; /* COS17_CAM_VFE_WM_IDX_TYPE_FIX */\n"
                "\tstruct cam_isp_resource_node              *wm_res_local = NULL;",
            ),
        ],
    )
