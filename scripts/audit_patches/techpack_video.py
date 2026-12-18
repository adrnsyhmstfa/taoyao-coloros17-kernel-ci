"""Per-folder kernel audit patches for techpack/video."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in techpack/video."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/hfi_common.c",
        "/* COS17_VIDC_HFI_IOREMAP_RESET_FIX */",
        "hfi_common.c set -ENOMEM on register ioremap failure and fix __handle_reset_clk ERR_PTR/rc=0",
        [
            (
                "\tif (!hal->register_base) {\n"
                '\t\td_vpr_e("could not map reg addr %pa of size %d\\n",\n'
                "\t\t\t&res->register_base, res->register_size);\n"
                "\t\tgoto error_irq_fail;\n"
                "\t}",
                "\tif (!hal->register_base) { /* COS17_VIDC_HFI_IOREMAP_RESET_FIX */\n"
                '\t\td_vpr_e("could not map reg addr %pa of size %d\\n",\n'
                "\t\t\t&res->register_base, res->register_size);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto error_irq_fail;\n"
                "\t}",
            ),
            (
                "\tswitch (state) {\n"
                "\tcase INIT:\n"
                "\t\tif (rst)\n"
                "\t\t\tgoto skip_reset_init;\n\n"
                "\t\trst = devm_reset_control_get(&res->pdev->dev,\n"
                "\t\t\t\trst_set->reset_tbl[reset_index].name);\n"
                "\t\tif (IS_ERR(rst))\n"
                "\t\t\trc = PTR_ERR(rst);\n\n"
                "\t\trst_set->reset_tbl[reset_index].rst = rst;\n"
                "\t\tbreak;\n"
                "\tcase ASSERT:\n"
                "\t\tif (!rst) {\n"
                "\t\t\trc = PTR_ERR(rst);\n"
                "\t\t\tgoto failed_to_reset;\n"
                "\t\t}\n\n"
                "\t\trc = reset_control_assert(rst);\n"
                "\t\tbreak;\n"
                "\tcase DEASSERT:\n"
                "\t\tif (!rst) {\n"
                "\t\t\trc = PTR_ERR(rst);\n"
                "\t\t\tgoto failed_to_reset;\n"
                "\t\t}\n"
                "\t\trc = reset_control_deassert(rst);\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                '\t\ts_vpr_e(sid, "Invalid reset request\\n");\n'
                "\t\tif (rc)\n"
                "\t\t\tgoto failed_to_reset;\n"
                "\t}\n\n"
                "\treturn 0;",
                "\tswitch (state) {\n"
                "\tcase INIT:\n"
                "\t\tif (rst)\n"
                "\t\t\tgoto skip_reset_init;\n\n"
                "\t\trst = devm_reset_control_get(&res->pdev->dev,\n"
                "\t\t\t\trst_set->reset_tbl[reset_index].name);\n"
                "\t\tif (IS_ERR(rst)) {\n"
                "\t\t\trc = PTR_ERR(rst);\n"
                "\t\t\trst_set->reset_tbl[reset_index].rst = NULL;\n"
                "\t\t\tgoto failed_to_reset;\n"
                "\t\t}\n\n"
                "\t\trst_set->reset_tbl[reset_index].rst = rst;\n"
                "\t\tbreak;\n"
                "\tcase ASSERT:\n"
                "\t\tif (IS_ERR_OR_NULL(rst)) {\n"
                "\t\t\trc = rst ? PTR_ERR(rst) : -EINVAL;\n"
                "\t\t\tgoto failed_to_reset;\n"
                "\t\t}\n\n"
                "\t\trc = reset_control_assert(rst);\n"
                "\t\tbreak;\n"
                "\tcase DEASSERT:\n"
                "\t\tif (IS_ERR_OR_NULL(rst)) {\n"
                "\t\t\trc = rst ? PTR_ERR(rst) : -EINVAL;\n"
                "\t\t\tgoto failed_to_reset;\n"
                "\t\t}\n"
                "\t\trc = reset_control_deassert(rst);\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                '\t\ts_vpr_e(sid, "Invalid reset request\\n");\n'
                "\t\trc = -EINVAL;\n"
                "\t\tgoto failed_to_reset;\n"
                "\t}\n\n"
                "\treturn rc;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_res_parse.c",
        "/* COS17_VIDC_RES_OF_NODE_LOCK_FIX */",
        "msm_vidc_res_parse.c fix of_parse_phandle NULL check, of_node_put leaks, and cb_lock",
        [
            (
                "\t\t/* make sure prop isn't being misused */\n"
                "\t\tregulator_node = of_parse_phandle(domains_parent_node,\n"
                "\t\t\t\tdomains_property->name, 0);\n"
                "\t\tif (IS_ERR(regulator_node)) {\n"
                '\t\t\td_vpr_e("%s is not a phandle\\n",\n'
                "\t\t\t\tdomains_property->name);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tregulators->count++;\n\n"
                "\t\t/* populate regulator info */\n"
                "\t\trinfo = &regulators->regulator_tbl[regulators->count - 1];\n"
                "\t\trinfo->name = devm_kzalloc(&pdev->dev,\n"
                "\t\t\t(supply - domains_property->name) + 1, GFP_KERNEL);\n"
                "\t\tif (!rinfo->name) {\n"
                "\t\t\trc = -ENOMEM;\n"
                '\t\t\td_vpr_e("Failed to alloc memory for regulator name\\n");\n'
                "\t\t\tgoto err_reg_name_alloc;\n"
                "\t\t}\n"
                "\t\tstrlcpy(rinfo->name, domains_property->name,\n"
                "\t\t\t(supply - domains_property->name) + 1);\n\n"
                "\t\trinfo->has_hw_power_collapse = of_property_read_bool(\n"
                '\t\t\tregulator_node, "qcom,support-hw-trigger");',
                "\t\t/* make sure prop isn't being misused */ /* COS17_VIDC_RES_OF_NODE_LOCK_FIX */\n"
                "\t\tregulator_node = of_parse_phandle(domains_parent_node,\n"
                "\t\t\t\tdomains_property->name, 0);\n"
                "\t\tif (IS_ERR_OR_NULL(regulator_node)) {\n"
                '\t\t\td_vpr_e("%s is not a phandle\\n",\n'
                "\t\t\t\tdomains_property->name);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tregulators->count++;\n\n"
                "\t\t/* populate regulator info */\n"
                "\t\trinfo = &regulators->regulator_tbl[regulators->count - 1];\n"
                "\t\trinfo->name = devm_kzalloc(&pdev->dev,\n"
                "\t\t\t(supply - domains_property->name) + 1, GFP_KERNEL);\n"
                "\t\tif (!rinfo->name) {\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tof_node_put(regulator_node);\n"
                '\t\t\td_vpr_e("Failed to alloc memory for regulator name\\n");\n'
                "\t\t\tgoto err_reg_name_alloc;\n"
                "\t\t}\n"
                "\t\tstrlcpy(rinfo->name, domains_property->name,\n"
                "\t\t\t(supply - domains_property->name) + 1);\n\n"
                "\t\trinfo->has_hw_power_collapse = of_property_read_bool(\n"
                '\t\t\tregulator_node, "qcom,support-hw-trigger");\n'
                "\t\tof_node_put(regulator_node);",
            ),
            (
                "\tiommu_set_fault_handler(cb->domain,\n"
                "\t\tmsm_vidc_smmu_fault_handler, (void *)core);\n\n"
                "\treturn 0;\n\n"
                "err_setup_cb:\n"
                "\tlist_del(&cb->list);\n"
                "\treturn rc;\n"
                "}",
                "\tiommu_set_fault_handler(cb->domain,\n"
                "\t\tmsm_vidc_smmu_fault_handler, (void *)core);\n\n"
                "\treturn 0;\n\n"
                "err_setup_cb:\n"
                "\tmutex_lock(&core->resources.cb_lock);\n"
                "\tlist_del(&cb->list);\n"
                "\tmutex_unlock(&core->resources.cb_lock);\n"
                "\treturn rc;\n"
                "}",
            ),
            (
                "\t/* set up each context bank for legacy DT bindings*/\n"
                "\tfor_each_child_of_node(domains_parent_node,\n"
                "\t\tdomains_child_node) {\n"
                "\t\tcb = devm_kzalloc(&pdev->dev, sizeof(*cb), GFP_KERNEL);\n"
                "\t\tif (!cb) {\n"
                '\t\t\td_vpr_e("%s: Failed to allocate cb\\n", __func__);\n'
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}",
                "\t/* set up each context bank for legacy DT bindings*/\n"
                "\tfor_each_child_of_node(domains_parent_node,\n"
                "\t\tdomains_child_node) {\n"
                "\t\tcb = devm_kzalloc(&pdev->dev, sizeof(*cb), GFP_KERNEL);\n"
                "\t\tif (!cb) {\n"
                '\t\t\td_vpr_e("%s: Failed to allocate cb\\n", __func__);\n'
                "\t\t\tof_node_put(domains_child_node);\n"
                "\t\t\tof_node_put(domains_parent_node);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}",
            ),
            (
                "\t\td_vpr_h(\n"
                '\t\t\t"context bank %s secure %d addr start = %#x size = %#x buffer_type = %#x\\n",\n'
                "\t\t\tcb->name, cb->is_secure, cb->addr_range.start,\n"
                "\t\t\tcb->addr_range.size, cb->buffer_type);\n"
                "\t}\n"
                "\treturn rc;\n\n"
                "err_setup_cb:\n"
                "\tlist_del(&cb->list);\n"
                "\treturn rc;\n"
                "}",
                "\t\td_vpr_h(\n"
                '\t\t\t"context bank %s secure %d addr start = %#x size = %#x buffer_type = %#x\\n",\n'
                "\t\t\tcb->name, cb->is_secure, cb->addr_range.start,\n"
                "\t\t\tcb->addr_range.size, cb->buffer_type);\n"
                "\t\tof_node_put(ctx_node);\n"
                "\t\tctx_node = NULL;\n"
                "\t}\n"
                "\tof_node_put(domains_parent_node);\n"
                "\treturn rc;\n\n"
                "err_setup_cb:\n"
                "\tof_node_put(ctx_node);\n"
                "\tof_node_put(domains_child_node);\n"
                "\tof_node_put(domains_parent_node);\n"
                "\tmutex_lock(&res->cb_lock);\n"
                "\tlist_del(&cb->list);\n"
                "\tmutex_unlock(&res->cb_lock);\n"
                "\treturn rc;\n"
                "}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_common.c",
        "/* COS17_VIDC_COMMON_DPB_RECON_FIX */",
        "msm_vidc_common.c free dpb_extra_binfo on smem alloc fail and check !inst before &inst->refbufs",
        [
            (
                "\t\trc = msm_comm_smem_alloc(inst,\n"
                "\t\t\tf->fmt.pix_mp.plane_fmt[1].sizeimage, 1, smem_flags,\n"
                "\t\t\tbuffer_type, 0, &inst->dpb_extra_binfo->smem);\n"
                "\t\tif (rc) {\n"
                "\t\t\ts_vpr_e(inst->sid,\n"
                '\t\t\t\t"Failed to allocate output memory\\n");\n'
                "\t\t\tgoto err_no_mem;\n"
                "\t\t}",
                "\t\trc = msm_comm_smem_alloc(inst,\n"
                "\t\t\tf->fmt.pix_mp.plane_fmt[1].sizeimage, 1, smem_flags,\n"
                "\t\t\tbuffer_type, 0, &inst->dpb_extra_binfo->smem);\n"
                "\t\tif (rc) { /* COS17_VIDC_COMMON_DPB_RECON_FIX */\n"
                "\t\t\ts_vpr_e(inst->sid,\n"
                '\t\t\t\t"Failed to allocate output memory\\n");\n'
                "\t\t\tkfree(inst->dpb_extra_binfo);\n"
                "\t\t\tinst->dpb_extra_binfo = NULL;\n"
                "\t\t\tgoto fail_kzalloc;\n"
                "\t\t}",
            ),
            (
                "\tstruct recon_buf *binfo;\n"
                "\tstruct msm_vidc_list *buf_list = &inst->refbufs;\n\n"
                "\tif (!inst) {\n"
                '\t\td_vpr_e("%s: invalid parameters\\n", __func__);\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tstruct recon_buf *binfo;\n"
                "\tstruct msm_vidc_list *buf_list;\n\n"
                "\tif (!inst) {\n"
                '\t\td_vpr_e("%s: invalid parameters\\n", __func__);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tbuf_list = &inst->refbufs;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_debug.c",
        "/* COS17_VIDC_DEBUG_LEVEL_EINVAL_FIX */",
        "msm_vidc_debug.c return -EINVAL immediately on invalid debug_level_write",
        [
            (
                "\tif (*ppos != 0 || count >= sizeof(kbuf) || count == 0) {\n"
                '\t\td_vpr_e("returning error - pos %d, count %d\\n", *ppos, count);\n'
                "\t\trc = -EINVAL;\n"
                "\t}",
                "\tif (*ppos != 0 || count >= sizeof(kbuf) || count == 0) { /* COS17_VIDC_DEBUG_LEVEL_EINVAL_FIX */\n"
                '\t\td_vpr_e("returning error - pos %d, count %d\\n", *ppos, count);\n'
                "\t\trc = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}",
            ),
        ],
    )
