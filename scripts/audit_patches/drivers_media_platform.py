"""Per-folder kernel audit patches for drivers/media/platform."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/media/platform."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/media/platform/msm/cvp/cvp_fw_load.c",
        "/* COS17_CVP_FW_OF_PUT_FIX */",
        "cvp_fw_load.c release memory-region DT node refcount",
        [
            (
                "\trc = of_address_to_resource(node, 0, &res);\n"
                "\tif (rc) {\n"
                "\t\tdprintk(CVP_ERR,\n"
                '\t\t\t"%s: error %d getting \\"memory-region\\" resource\\n",\n'
                "\t\t\t\t__func__, rc);\n"
                "\t\tgoto exit;\n"
                "\t}",
                "\trc = of_address_to_resource(node, 0, &res);\n"
                "\tof_node_put(node); /* COS17_CVP_FW_OF_PUT_FIX */\n"
                "\tif (rc) {\n"
                "\t\tdprintk(CVP_ERR,\n"
                '\t\t\t"%s: error %d getting \\"memory-region\\" resource\\n",\n'
                "\t\t\t\t__func__, rc);\n"
                "\t\tgoto exit;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/media/platform/msm/cvp/msm_cvp_res_parse.c",
        "/* COS17_CVP_RES_REG_OF_FIX */",
        "msm_cvp_res_parse.c handle NULL from of_parse_phandle and release regulator_node refcount",
        [
            (
                "\t\tregulator_node = of_parse_phandle(domains_parent_node,\n"
                "\t\t\t\tdomains_property->name, 0);\n"
                "\t\tif (IS_ERR(regulator_node)) {\n"
                '\t\t\tdprintk(CVP_WARN, "%s is not a phandle\\n",\n'
                "\t\t\t\t\tdomains_property->name);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tregulators->count++;\n\n"
                "\t\t/* populate regulator info */\n"
                "\t\trinfo = &regulators->regulator_tbl[regulators->count - 1];\n"
                "\t\trinfo->name = devm_kzalloc(&pdev->dev,\n"
                "\t\t\t(supply - domains_property->name) + 1, GFP_KERNEL);\n"
                "\t\tif (!rinfo->name) {\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tdprintk(CVP_ERR,\n"
                '\t\t\t\t\t"Failed to alloc memory for regulator name\\n");\n'
                "\t\t\tgoto err_reg_name_alloc;\n"
                "\t\t}\n"
                "\t\tstrlcpy(rinfo->name, domains_property->name,\n"
                "\t\t\t(supply - domains_property->name) + 1);\n\n"
                "\t\trinfo->has_hw_power_collapse = of_property_read_bool(\n"
                '\t\t\tregulator_node, "qcom,support-hw-trigger");\n\n'
                '\t\tdprintk(CVP_CORE, "Found regulator %s: h/w collapse = %s\\n",\n'
                "\t\t\t\trinfo->name,\n"
                '\t\t\t\trinfo->has_hw_power_collapse ? "yes" : "no");\n'
                "\t}",
                "\t\tregulator_node = of_parse_phandle(domains_parent_node,\n"
                "\t\t\t\tdomains_property->name, 0);\n"
                "\t\tif (IS_ERR_OR_NULL(regulator_node)) { /* COS17_CVP_RES_REG_OF_FIX */\n"
                '\t\t\tdprintk(CVP_WARN, "%s is not a phandle\\n",\n'
                "\t\t\t\t\tdomains_property->name);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tregulators->count++;\n\n"
                "\t\t/* populate regulator info */\n"
                "\t\trinfo = &regulators->regulator_tbl[regulators->count - 1];\n"
                "\t\trinfo->name = devm_kzalloc(&pdev->dev,\n"
                "\t\t\t(supply - domains_property->name) + 1, GFP_KERNEL);\n"
                "\t\tif (!rinfo->name) {\n"
                "\t\t\tof_node_put(regulator_node);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tdprintk(CVP_ERR,\n"
                '\t\t\t\t\t"Failed to alloc memory for regulator name\\n");\n'
                "\t\t\tgoto err_reg_name_alloc;\n"
                "\t\t}\n"
                "\t\tstrlcpy(rinfo->name, domains_property->name,\n"
                "\t\t\t(supply - domains_property->name) + 1);\n\n"
                "\t\trinfo->has_hw_power_collapse = of_property_read_bool(\n"
                '\t\t\tregulator_node, "qcom,support-hw-trigger");\n'
                "\t\tof_node_put(regulator_node);\n\n"
                '\t\tdprintk(CVP_CORE, "Found regulator %s: h/w collapse = %s\\n",\n'
                "\t\t\t\trinfo->name,\n"
                '\t\t\t\trinfo->has_hw_power_collapse ? "yes" : "no");\n'
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/media/platform/msm/cvp/cvp_hfi.c",
        "/* COS17_CVP_HFI_IOREMAP_RC_FIX */",
        "cvp_hfi.c set rc = -ENOMEM when register_base ioremap fails",
        [
            (
                "\tif (!hal->register_base) {\n"
                "\t\tdprintk(CVP_ERR,\n"
                '\t\t\t"could not map reg addr %pa of size %d\\n",\n'
                "\t\t\t&res->register_base, res->register_size);\n"
                "\t\tgoto error_irq_fail;\n"
                "\t}",
                "\tif (!hal->register_base) { /* COS17_CVP_HFI_IOREMAP_RC_FIX */\n"
                "\t\tdprintk(CVP_ERR,\n"
                '\t\t\t"could not map reg addr %pa of size %d\\n",\n'
                "\t\t\t&res->register_base, res->register_size);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto error_irq_fail;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/media/platform/msm/cvp/msm_smem.c",
        "/* COS17_MSM_SMEM_DMA_ERR_FIX */",
        "msm_smem.c check full dma_addr_t against DMA_MAPPING_ERROR before u32 cast",
        [
            (
                "\tphys_addr_t paddr;\n"
                "\tu32 size;\n",
                "\tphys_addr_t paddr;\n"
                "\tu32 size;\n"
                "\tdma_addr_t mapped_iova; /* COS17_MSM_SMEM_DMA_ERR_FIX */\n",
            ),
            (
                "\t*iova = dma_map_resource(cb->dev, paddr, size, DMA_BIDIRECTIONAL, 0);\n"
                "\tif (*iova == DMA_MAPPING_ERROR) {\n"
                '\t\tdprintk(CVP_WARN, "%s: fail to map IPCC regs\\n", __func__);\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\treturn 0;",
                "\tmapped_iova = dma_map_resource(cb->dev, paddr, size, DMA_BIDIRECTIONAL, 0);\n"
                "\tif (mapped_iova == DMA_MAPPING_ERROR || mapped_iova > U32_MAX) {\n"
                '\t\tdprintk(CVP_WARN, "%s: fail to map IPCC regs\\n", __func__);\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\t*iova = (u32)mapped_iova;\n"
                "\treturn 0;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/media/platform/msm/synx/synx_util.c",
        "/* COS17_SYNX_UTIL_OOM_FREE_FIX */",
        "synx_util.c free synx_datas when synx_objs allocation fails in synx_util_validate_merge",
        [
            (
                "\tsynx_objs = kcalloc(num_objs, sizeof(*synx_objs), GFP_KERNEL);\n"
                "\tif (!synx_objs)\n"
                "\t\treturn -ENOMEM;",
                "\tsynx_objs = kcalloc(num_objs, sizeof(*synx_objs), GFP_KERNEL);\n"
                "\tif (!synx_objs) { /* COS17_SYNX_UTIL_OOM_FREE_FIX */\n"
                "\t\tkfree(synx_datas);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/media/platform/msm/synx/synx_debugfs.c",
        "/* COS17_SYNX_DBG_TS_TAUTOLOGY_FIX */",
        "synx_debugfs.c check err_node->timestamp[0] instead of array address != NULL",
        [
            (
                "\t\t\tif (err_node->timestamp != NULL) {",
                "\t\t\tif (err_node->timestamp[0] != '\\0') { /* COS17_SYNX_DBG_TS_TAUTOLOGY_FIX */",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/media/platform/msm/synx/synx.c",
        "/* COS17_SYNX_READ_ZERO_INIT_FIX */",
        "synx.c zero-initialize struct synx_userpayload_info before copy_to_user",
        [
            (
                "\tstruct synx_userpayload_info data;",
                "\tstruct synx_userpayload_info data = {0}; /* COS17_SYNX_READ_ZERO_INIT_FIX */",
            ),
        ],
    )
