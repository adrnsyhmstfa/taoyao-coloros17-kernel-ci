"""Per-folder kernel audit patches for techpack/display."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in techpack/display."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_panel.c",
        "/* COS17_DSI_PANEL_AUDIT_FIX */",
        "dsi_panel.c fix DSC minor version overlap compare and &panel->utils NULL order",
        [
            (
                "\t\tif ((priv_info->dsc.config.dsc_version_major != 0x1) &&\n"
                "\t\t\t\t((priv_info->dsc.config.dsc_version_minor\n"
                "\t\t\t\t  != 0x1) ||\n"
                "\t\t\t\t (priv_info->dsc.config.dsc_version_minor\n"
                "\t\t\t\t  != 0x2))) {",
                "\t\tif ((priv_info->dsc.config.dsc_version_major != 0x1) || /* COS17_DSI_PANEL_AUDIT_FIX */\n"
                "\t\t\t\t((priv_info->dsc.config.dsc_version_minor\n"
                "\t\t\t\t  != 0x1) &&\n"
                "\t\t\t\t (priv_info->dsc.config.dsc_version_minor\n"
                "\t\t\t\t  != 0x2))) {",
            ),
            (
                "\tstruct property *data;\n"
                "\tstruct dsi_parser_utils *utils = &panel->utils;\n\n"
                "\tif (!panel) {\n"
                '\t\tDSI_ERR("Invalid Params\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tstruct property *data;\n"
                "\tstruct dsi_parser_utils *utils = NULL;\n\n"
                "\tif (!panel) {\n"
                '\t\tDSI_ERR("Invalid Params\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tutils = &panel->utils;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_intf.c",
        "/* COS17_SDE_HW_INTF_NULL_ORDER_FIX */",
        "sde_hw_intf.c defer &intf->hw until after NULL check",
        [
            (
                "static int sde_hw_intf_connect_external_te(struct sde_hw_intf *intf,\n"
                "\t\tbool enable_external_te)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &intf->hw;\n"
                "\tu32 cfg;\n"
                "\tint orig;\n\n"
                "\tif (!intf)\n"
                "\t\treturn -EINVAL;",
                "static int sde_hw_intf_connect_external_te(struct sde_hw_intf *intf,\n"
                "\t\tbool enable_external_te)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = NULL; /* COS17_SDE_HW_INTF_NULL_ORDER_FIX */\n"
                "\tu32 cfg;\n"
                "\tint orig;\n\n"
                "\tif (!intf)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "static int sde_hw_intf_get_vsync_info(struct sde_hw_intf *intf,\n"
                "\t\tstruct sde_hw_pp_vsync_info *info)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &intf->hw;\n"
                "\tu32 val;\n\n"
                "\tif (!intf || !info)\n"
                "\t\treturn -EINVAL;",
                "static int sde_hw_intf_get_vsync_info(struct sde_hw_intf *intf,\n"
                "\t\tstruct sde_hw_pp_vsync_info *info)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = NULL;\n"
                "\tu32 val;\n\n"
                "\tif (!intf || !info)\n"
                "\t\treturn -EINVAL;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_pingpong.c",
        "/* COS17_SDE_HW_PP_NULL_ORDER_FIX */",
        "sde_hw_pingpong.c defer &pp->hw until after NULL check",
        [
            (
                "static int sde_hw_pp_connect_external_te(struct sde_hw_pingpong *pp,\n"
                "\t\tbool enable_external_te)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &pp->hw;\n"
                "\tu32 cfg;\n"
                "\tint orig;\n\n"
                "\tif (!pp)\n"
                "\t\treturn -EINVAL;",
                "static int sde_hw_pp_connect_external_te(struct sde_hw_pingpong *pp,\n"
                "\t\tbool enable_external_te)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = NULL; /* COS17_SDE_HW_PP_NULL_ORDER_FIX */\n"
                "\tu32 cfg;\n"
                "\tint orig;\n\n"
                "\tif (!pp)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "static u32 sde_hw_pp_get_line_count(struct sde_hw_pingpong *pp)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &pp->hw;\n"
                "\tu32 height, init;\n"
                "\tu32 line = 0xFFFF;\n\n"
                "\tif (!pp)\n"
                "\t\treturn 0;",
                "static u32 sde_hw_pp_get_line_count(struct sde_hw_pingpong *pp)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = NULL;\n"
                "\tu32 height, init;\n"
                "\tu32 line = 0xFFFF;\n\n"
                "\tif (!pp)\n"
                "\t\treturn 0;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_vdc.c",
        "/* COS17_SDE_HW_VDC_NULL_ORDER_FIX */",
        "sde_hw_vdc.c defer &hw_vdc->hw and check vdc before deref",
        [
            (
                "static void sde_hw_vdc_config(struct sde_hw_vdc *hw_vdc,\n"
                "\tstruct msm_display_vdc_info *vdc)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *vdc_reg = &hw_vdc->hw;\n"
                "\tu32 idx;\n"
                "\tu32 data = 0;\n"
                "\tint i = 0;\n"
                "\tu8 bits_per_component;\n"
                "\tint addr_off = 0;\n"
                "\tu32 slice_num_bits_ub, slice_num_bits_ldw;\n\n"
                "\tif (!hw_vdc)\n"
                "\t\treturn;",
                "static void sde_hw_vdc_config(struct sde_hw_vdc *hw_vdc,\n"
                "\tstruct msm_display_vdc_info *vdc)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *vdc_reg = NULL; /* COS17_SDE_HW_VDC_NULL_ORDER_FIX */\n"
                "\tu32 idx;\n"
                "\tu32 data = 0;\n"
                "\tint i = 0;\n"
                "\tu8 bits_per_component;\n"
                "\tint addr_off = 0;\n"
                "\tu32 slice_num_bits_ub, slice_num_bits_ldw;\n\n"
                "\tif (!hw_vdc || !vdc)\n"
                "\t\treturn;\n"
                "\tvdc_reg = &hw_vdc->hw;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_vm_common.c",
        "/* COS17_SDE_VM_ERR_PTR_FIX */",
        "sde_vm_common.c return ERR_PTR(-ENOMEM) instead of positive ENOMEM",
        [
            (
                "\tsgl_desc = kzalloc(offsetof(struct hh_sgl_desc,\n"
                "\t\t\t   sgl_entries[num_mem_entry]), GFP_KERNEL);\n"
                "\tif (!sgl_desc)\n"
                "\t\treturn ERR_PTR(ENOMEM);",
                "\tsgl_desc = kzalloc(offsetof(struct hh_sgl_desc,\n"
                "\t\t\t   sgl_entries[num_mem_entry]), GFP_KERNEL);\n"
                "\tif (!sgl_desc)\n"
                "\t\treturn ERR_PTR(-ENOMEM); /* COS17_SDE_VM_ERR_PTR_FIX */",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_reg_dma_v1.c",
        "/* COS17_REG_DMA_CTL_IDX_FIX */",
        "sde_hw_reg_dma_v1.c fix impossible ctl->idx range check (&& -> ||)",
        [
            (
                "\tif (cfg->ctl->idx < CTL_0 && cfg->ctl->idx >= CTL_MAX) {\n"
                '\t\tDRM_ERROR("invalid ctl idx %d\\n", cfg->ctl->idx);\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (cfg->ctl->idx < CTL_0 || cfg->ctl->idx >= CTL_MAX) { /* COS17_REG_DMA_CTL_IDX_FIX */\n"
                '\t\tDRM_ERROR("invalid ctl idx %d\\n", cfg->ctl->idx);\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_kms.c",
        "/* COS17_SDE_KMS_AUDIT_FIX */",
        "sde_kms.c fix bool power check in complete_commit and release DT nodes in splash parser",
        [
            (
                "\tif (sde_kms_power_resource_is_enabled(sde_kms->dev) < 0) {\n"
                '\t\tSDE_ERROR("power resource is not enabled\\n");\n'
                "\t\treturn;\n"
                "\t}",
                "\tif (!sde_kms_power_resource_is_enabled(sde_kms->dev)) { /* COS17_SDE_KMS_AUDIT_FIX */\n"
                '\t\tSDE_ERROR("power resource is not enabled\\n");\n'
                "\t\treturn;\n"
                "\t}",
            ),
            (
                "static int _sde_kms_get_splash_data(struct sde_kms *sde_kms,\n"
                "\t\t\tstruct sde_splash_data *data)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tint ret = 0;\n"
                "\tstruct device_node *parent, *node, *node1;\n"
                "\tstruct resource r, r1;\n"
                '\tconst char *node_name = "splash_region";\n'
                "\tstruct sde_splash_mem *mem;\n"
                "\tbool share_splash_mem = false;\n"
                "\tint num_displays, num_regions;\n"
                "\tstruct sde_splash_display *splash_display;\n\n"
                "\tif (!data)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tmemset(data, 0, sizeof(*data));\n\n"
                '\tparent = of_find_node_by_path("/reserved-memory");\n'
                "\tif (!parent) {\n"
                '\t\tSDE_ERROR("failed to find reserved-memory node\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tnode = of_find_node_by_name(parent, node_name);\n"
                "\tif (!node) {\n"
                '\t\tSDE_DEBUG("failed to find node %s\\n", node_name);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                '\tnode1 = of_find_node_by_name(NULL, "disp_rdump_region");',
                "static int _sde_kms_get_splash_data(struct sde_kms *sde_kms,\n"
                "\t\t\tstruct sde_splash_data *data)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tint ret = 0;\n"
                "\tstruct device_node *parent = NULL, *node = NULL, *node1 = NULL;\n"
                "\tstruct resource r, r1;\n"
                '\tconst char *node_name = "splash_region";\n'
                "\tstruct sde_splash_mem *mem;\n"
                "\tbool share_splash_mem = false;\n"
                "\tint num_displays, num_regions;\n"
                "\tstruct sde_splash_display *splash_display;\n\n"
                "\tif (!data)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tmemset(data, 0, sizeof(*data));\n\n"
                '\tparent = of_find_node_by_path("/reserved-memory");\n'
                "\tif (!parent) {\n"
                '\t\tSDE_ERROR("failed to find reserved-memory node\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tnode = of_find_node_by_name(parent, node_name);\n"
                "\tif (!node) {\n"
                '\t\tSDE_DEBUG("failed to find node %s\\n", node_name);\n'
                "\t\tret = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n\n"
                '\tnode1 = of_find_node_by_name(NULL, "disp_rdump_region");',
            ),
            (
                "\tif (num_displays > MAX_DSI_DISPLAYS) {\n"
                '\t\tSDE_ERROR("invalid number of built in displays %d\\n",\n'
                "\t\t\t\tnum_displays);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (num_displays > MAX_DSI_DISPLAYS) {\n"
                '\t\tSDE_ERROR("invalid number of built in displays %d\\n",\n'
                "\t\t\t\tnum_displays);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}",
            ),
            (
                "\t\t\tif (of_address_to_resource(node, i, &r)) {\n"
                '\t\t\t\tSDE_ERROR("invalid data for:%s\\n", node_name);\n'
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}",
                "\t\t\tif (of_address_to_resource(node, i, &r)) {\n"
                '\t\t\t\tSDE_ERROR("invalid data for:%s\\n", node_name);\n'
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t}",
            ),
            (
                "\tsde_kms->splash_data.type = SDE_SPLASH_HANDOFF;\n\n"
                "\treturn ret;\n"
                "}",
                "\tsde_kms->splash_data.type = SDE_SPLASH_HANDOFF;\n\n"
                "end:\n"
                "\tof_node_put(node1);\n"
                "\tof_node_put(node);\n"
                "\tof_node_put(parent);\n"
                "\treturn ret;\n"
                "}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_debug.c",
        "/* COS17_DP_DEBUG_SCNPRINTF_FIX */",
        "dp_debug.c use scnprintf in DPCD debugfs read to prevent heap overflow",
        [
            (
                '\tlen += snprintf(buf, buf_size, "0x%x", debug->aux->reg);\n\n'
                "\tif (!debug->aux->read) {\n"
                "\t\twhile (1) {\n"
                "\t\t\tif (debug->aux->reg + offset >= buf_size ||\n"
                "\t\t\t    offset >= debug->aux->size)\n"
                "\t\t\t\tbreak;\n\n"
                '\t\t\tlen += snprintf(buf + len, buf_size - len, "0x%x",\n'
                "\t\t\t\tdebug->dpcd[debug->aux->reg + offset++]);\n"
                "\t\t}\n\n"
                "\t\tnotify = true;\n"
                "\t}",
                '\tlen += scnprintf(buf, buf_size, "0x%x", debug->aux->reg); /* COS17_DP_DEBUG_SCNPRINTF_FIX */\n\n'
                "\tif (!debug->aux->read) {\n"
                "\t\twhile (len < buf_size - 1) {\n"
                "\t\t\tif (debug->aux->reg + offset >= buf_size ||\n"
                "\t\t\t    offset >= debug->aux->size)\n"
                "\t\t\t\tbreak;\n\n"
                '\t\t\tlen += scnprintf(buf + len, buf_size - len, "0x%x",\n'
                "\t\t\t\tdebug->dpcd[debug->aux->reg + offset++]);\n"
                "\t\t}\n\n"
                "\t\tnotify = true;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_dbg_evtlog.c",
        "/* COS17_SDE_EVTLOG_SCNPRINTF_FIX */",
        "sde_dbg_evtlog.c use scnprintf and bound padding to prevent buffer overflow",
        [
            (
                "\tif (!evtlog || !evtlog_buf)\n"
                "\t\treturn 0;",
                "\tif (!evtlog || !evtlog_buf || evtlog_buf_size <= 0) /* COS17_SDE_EVTLOG_SCNPRINTF_FIX */\n"
                "\t\treturn 0;",
            ),
            (
                '\toff = snprintf((evtlog_buf + off), (evtlog_buf_size - off), "%s:%-4d",\n'
                "\t\tlog->name, log->line);\n\n"
                "\tif (off < SDE_EVTLOG_BUF_ALIGN) {\n"
                "\t\tmemset((evtlog_buf + off), 0x20, (SDE_EVTLOG_BUF_ALIGN - off));\n"
                "\t\toff = SDE_EVTLOG_BUF_ALIGN;\n"
                "\t}\n\n"
                "\toff += snprintf((evtlog_buf + off), (evtlog_buf_size - off),\n"
                '\t\t"=>[%-8d:%-11llu:%9llu][%-4d]:[%-4d]:", evtlog->first,\n'
                "\t\tlog->time, (log->time - prev_log->time), log->pid, log->cpu);\n\n"
                "\tfor (i = 0; i < log->data_cnt; i++)\n"
                "\t\toff += snprintf((evtlog_buf + off), (evtlog_buf_size - off),\n"
                '\t\t\t"%x ", log->data[i]);\n\n'
                '\toff += snprintf((evtlog_buf + off), (evtlog_buf_size - off), "\\n");',
                '\toff = scnprintf((evtlog_buf + off), (evtlog_buf_size - off), "%s:%-4d",\n'
                "\t\tlog->name, log->line);\n\n"
                "\tif (off < SDE_EVTLOG_BUF_ALIGN && SDE_EVTLOG_BUF_ALIGN < evtlog_buf_size) {\n"
                "\t\tmemset((evtlog_buf + off), 0x20, (SDE_EVTLOG_BUF_ALIGN - off));\n"
                "\t\toff = SDE_EVTLOG_BUF_ALIGN;\n"
                "\t}\n\n"
                "\toff += scnprintf((evtlog_buf + off), (evtlog_buf_size - off),\n"
                '\t\t"=>[%-8d:%-11llu:%9llu][%-4d]:[%-4d]:", evtlog->first,\n'
                "\t\tlog->time, (log->time - prev_log->time), log->pid, log->cpu);\n\n"
                "\tfor (i = 0; i < log->data_cnt; i++)\n"
                "\t\toff += scnprintf((evtlog_buf + off), (evtlog_buf_size - off),\n"
                '\t\t\t"%x ", log->data[i]);\n\n'
                '\toff += scnprintf((evtlog_buf + off), (evtlog_buf_size - off), "\\n");',
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_audio.c",
        "/* COS17_DP_AUDIO_OF_NODE_PUT_FIX */",
        "dp_audio.c release pd device_node refcount in deregister_ext_disp",
        [
            (
                "#if defined(CONFIG_MSM_EXT_DISPLAY)\n"
                "\trc = msm_ext_disp_deregister_intf(audio->ext_pdev, ext);\n"
                "\tif (rc)\n"
                '\t\tDP_ERR("failed to deregister disp\\n");\n'
                "#endif\n\n"
                "end:\n"
                "\treturn rc;",
                "#if defined(CONFIG_MSM_EXT_DISPLAY)\n"
                "\trc = msm_ext_disp_deregister_intf(audio->ext_pdev, ext);\n"
                "\tif (rc)\n"
                '\t\tDP_ERR("failed to deregister disp\\n");\n'
                "#endif\n\n"
                "end: /* COS17_DP_AUDIO_OF_NODE_PUT_FIX */\n"
                "\tof_node_put(pd);\n"
                "\treturn rc;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_display.c",
        "/* COS17_DSI_DISPLAY_MDP_NODE_PUT_FIX */",
        "dsi_display.c release temporary mdp_node refcount after probe parsing",
        [
            (
                "\tboot_disp->node = pdev->dev.of_node;\n"
                "\tboot_disp->disp = display;\n\n"
                "\tdisplay->panel_node = panel_node;",
                "\tof_node_put(mdp_node); /* COS17_DSI_DISPLAY_MDP_NODE_PUT_FIX */\n"
                "\tboot_disp->node = pdev->dev.of_node;\n"
                "\tboot_disp->disp = display;\n\n"
                "\tdisplay->panel_node = panel_node;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_pwr.c",
        "/* COS17_DSI_PWR_OF_NODE_PUT_FIX */",
        "dsi_pwr.c release supply_root_node refcounts when parsed from DT",
        [
            (
                "\tint rc = 0;\n"
                "\tstruct device_node *supply_root_node = NULL;\n\n"
                "\tif (!utils || !regs) {\n"
                '\t\tDSI_ERR("Bad params\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tregs->count = 0;\n"
                "\tsupply_root_node = utils->get_child_by_name(utils->data, supply_name);\n"
                "\tif (!supply_root_node) {\n"
                "\t\tsupply_root_node = of_parse_phandle(utils->node,\n"
                "\t\t\t\t\tsupply_name, 0);\n"
                "\t\tif (!supply_root_node) {\n"
                '\t\t\tDSI_DEBUG("No supply entry present for %s\\n",\n'
                "\t\t\t\t\tsupply_name);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tregs->count = utils->get_available_child_count(supply_root_node);\n"
                "\tif (regs->count == 0) {\n"
                '\t\tDSI_ERR("No vregs defined for %s\\n", supply_name);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tregs->vregs = kcalloc(regs->count, sizeof(*regs->vregs), GFP_KERNEL);\n"
                "\tif (!regs->vregs) {\n"
                "\t\tregs->count = 0;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n\n"
                "\trc = dsi_pwr_parse_supply_node(utils, supply_root_node, regs);\n"
                "\tif (rc) {\n"
                '\t\tDSI_ERR("failed to parse supply node for %s, rc = %d\\n",\n'
                "\t\t\tsupply_name, rc);\n\n"
                "\t\tkfree(regs->vregs);\n"
                "\t\tregs->vregs = NULL;\n"
                "\t\tregs->count = 0;\n"
                "\t}\n\n"
                "\treturn rc;",
                "\tint rc = 0;\n"
                "\tstruct device_node *supply_root_node = NULL;\n"
                "\tbool put_node = false; /* COS17_DSI_PWR_OF_NODE_PUT_FIX */\n\n"
                "\tif (!utils || !regs) {\n"
                '\t\tDSI_ERR("Bad params\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tregs->count = 0;\n"
                "\tsupply_root_node = utils->get_child_by_name(utils->data, supply_name);\n"
                "\tif (!supply_root_node) {\n"
                "\t\tsupply_root_node = of_parse_phandle(utils->node,\n"
                "\t\t\t\t\tsupply_name, 0);\n"
                "\t\tif (!supply_root_node) {\n"
                '\t\t\tDSI_DEBUG("No supply entry present for %s\\n",\n'
                "\t\t\t\t\tsupply_name);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tput_node = true;\n"
                "\t}\n\n"
                "\tregs->count = utils->get_available_child_count(supply_root_node);\n"
                "\tif (regs->count == 0) {\n"
                '\t\tDSI_ERR("No vregs defined for %s\\n", supply_name);\n'
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n\n"
                "\tregs->vregs = kcalloc(regs->count, sizeof(*regs->vregs), GFP_KERNEL);\n"
                "\tif (!regs->vregs) {\n"
                "\t\tregs->count = 0;\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n\n"
                "\trc = dsi_pwr_parse_supply_node(utils, supply_root_node, regs);\n"
                "\tif (rc) {\n"
                '\t\tDSI_ERR("failed to parse supply node for %s, rc = %d\\n",\n'
                "\t\t\tsupply_name, rc);\n\n"
                "\t\tkfree(regs->vregs);\n"
                "\t\tregs->vregs = NULL;\n"
                "\t\tregs->count = 0;\n"
                "\t}\n\n"
                "end:\n"
                "\tif (put_node)\n"
                "\t\tof_node_put(supply_root_node);\n"
                "\treturn rc;",
            ),
            (
                "\tif (regs->count == 0) {\n"
                '\t\tDSI_ERR("No vregs defined for %s\\n", supply_name);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tregs->vregs = devm_kcalloc(dev, regs->count, sizeof(*regs->vregs),\n"
                "\t\t\t\t   GFP_KERNEL);\n"
                "\tif (!regs->vregs) {\n"
                "\t\tregs->count = 0;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n\n"
                "\tutils.data = of_node;\n"
                "\tutils.node = of_node;\n\n"
                "\trc = dsi_pwr_parse_supply_node(&utils, supply_root_node, regs);\n"
                "\tif (rc) {\n"
                '\t\tDSI_ERR("failed to parse supply node for %s, rc = %d\\n",\n'
                "\t\t       supply_name, rc);\n"
                "\t\tdevm_kfree(dev, regs->vregs);\n"
                "\t\tregs->vregs = NULL;\n"
                "\t\tregs->count = 0;\n"
                "\t}\n\n"
                "\treturn rc;",
                "\tif (regs->count == 0) {\n"
                '\t\tDSI_ERR("No vregs defined for %s\\n", supply_name);\n'
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n\n"
                "\tregs->vregs = devm_kcalloc(dev, regs->count, sizeof(*regs->vregs),\n"
                "\t\t\t\t   GFP_KERNEL);\n"
                "\tif (!regs->vregs) {\n"
                "\t\tregs->count = 0;\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n\n"
                "\tutils.data = of_node;\n"
                "\tutils.node = of_node;\n\n"
                "\trc = dsi_pwr_parse_supply_node(&utils, supply_root_node, regs);\n"
                "\tif (rc) {\n"
                '\t\tDSI_ERR("failed to parse supply node for %s, rc = %d\\n",\n'
                "\t\t       supply_name, rc);\n"
                "\t\tdevm_kfree(dev, regs->vregs);\n"
                "\t\tregs->vregs = NULL;\n"
                "\t\tregs->count = 0;\n"
                "\t}\n\n"
                "end:\n"
                "\tof_node_put(supply_root_node);\n"
                "\treturn rc;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_drv.c",
        "/* COS17_MSM_DRV_DEP_CHECK_REF_FIX */",
        "msm_drv.c fix of_node_put/put_device leaks and NULL pdev deref in dependency check",
        [
            (
                "\tfor (i = 0; ; i++) {\n"
                '\t\tnode = of_parse_phandle(np, "connectors", i);\n'
                "\t\tif (!node)\n"
                "\t\t\tbreak;\n\n"
                '\t\tif (of_node_name_eq(node,"qcom,sde_rscc") &&\n'
                "\t\t\t\tof_device_is_available(node) &&\n"
                "\t\t\t\tof_node_check_flag(node, OF_POPULATED)) {\n"
                "\t\t\tstruct platform_device *pdev =\n"
                "\t\t\t\t\tof_find_device_by_node(node);\n"
                "\t\t\tif (!platform_get_drvdata(pdev)) {\n"
                "\t\t\t\tdev_err(dev,\n"
                '\t\t\t\t\t"qcom,sde_rscc not probed yet\\n");\n'
                "\t\t\t\treturn -EPROBE_DEFER;\n"
                "\t\t\t} else {\n"
                "\t\t\t\treturn 0;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}",
                "\tfor (i = 0; ; i++) { /* COS17_MSM_DRV_DEP_CHECK_REF_FIX */\n"
                '\t\tnode = of_parse_phandle(np, "connectors", i);\n'
                "\t\tif (!node)\n"
                "\t\t\tbreak;\n\n"
                '\t\tif (of_node_name_eq(node,"qcom,sde_rscc") &&\n'
                "\t\t\t\tof_device_is_available(node) &&\n"
                "\t\t\t\tof_node_check_flag(node, OF_POPULATED)) {\n"
                "\t\t\tstruct platform_device *pdev =\n"
                "\t\t\t\t\tof_find_device_by_node(node);\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\tif (!pdev)\n"
                "\t\t\t\treturn -EPROBE_DEFER;\n"
                "\t\t\tif (!platform_get_drvdata(pdev)) {\n"
                "\t\t\t\tput_device(&pdev->dev);\n"
                "\t\t\t\tdev_err(dev,\n"
                '\t\t\t\t\t"qcom,sde_rscc not probed yet\\n");\n'
                "\t\t\t\treturn -EPROBE_DEFER;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tput_device(&pdev->dev);\n"
                "\t\t\t\treturn 0;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tof_node_put(node);\n"
                "\t}",
            ),
        ],
    )
