"""Round 6 Wave 1A deep semantic audit patches: Adreno Core / A3xx / A5xx / A6xx / GMU / HFI / HWSched / RPMh / Dispatch (26/26 .o audited, 19 fixed, 7 clean)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 6 Wave 1A Adreno Core/GMU/HFI/Dispatch fixes."""
    # =========================================================================
    # 1. drivers/gpu/msm/adreno.c (15 bugs, 22 hunks; preserves COS17_ADRENO_DT_REFCOUNT_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno.c",
        "/* COS17_R6_ADRENO_CORE_FIX */",
        "adreno.c fix firmware/efuse/MMIO bounds, DT refcounts, LLCC/probe unwinds, div-by-zero, clear_pending NULL",
        [
            (
                "\tfirmware->memdesc = kgsl_allocate_global(device, fw->size - 4, 0,\n"
                "\t\t\t\tKGSL_MEMFLAGS_GPUREADONLY, KGSL_MEMDESC_UCODE,\n"
                "\t\t\t\t\"ucode\");\n",
                "\tif (fw->size < 4 * sizeof(u32)) { /* COS17_R6_ADRENO_CORE_FIX */\n"
                "\t\tdev_err(device->dev, \"Invalid firmware(%s) size: %zu\\n\",\n"
                "\t\t\t\tfwfile, fw->size);\n"
                "\t\trelease_firmware(fw);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfirmware->memdesc = kgsl_allocate_global(device, fw->size - 4, 0,\n"
                "\t\t\t\tKGSL_MEMFLAGS_GPUREADONLY, KGSL_MEMDESC_UCODE,\n"
                "\t\t\t\t\"ucode\");\n",
            ),
            (
                "\tif (offset >= efuse_len)\n"
                "\t\treturn -ERANGE;\n",
                "\tif (efuse_len < sizeof(u32) || offset > efuse_len - sizeof(u32))\n"
                "\t\treturn -ERANGE;\n",
            ),
            (
                "\tint i;\n"
                "\tstruct device_node *node;\n"
                "\n"
                "\t/*\n"
                "\t * When \"qcom,gpu-models\" is defined, use gpu model node to match\n"
                "\t * on a compatible string, otherwise match using legacy way.\n"
                "\t */\n"
                "\tnode = adreno_get_gpu_model_node(pdev);\n"
                "\tif (!node || !of_find_property(node, \"compatible\", NULL))\n"
                "\t\tnode = pdev->dev.of_node;\n"
                "\n"
                "\t/* Check to see if any of the entries match on a compatible string */\n"
                "\tfor (i = 0; i < ARRAY_SIZE(adreno_gpulist); i++) {\n"
                "\t\tif (adreno_gpulist[i]->compatible &&\n"
                "\t\t\tof_device_is_compatible(node,\n"
                "\t\t\t\tadreno_gpulist[i]->compatible))\n"
                "\t\t\treturn adreno_gpulist[i];\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < ARRAY_SIZE(adreno_gpulist); i++) {\n"
                "\t\tif (core == adreno_gpulist[i]->core &&\n"
                "\t\t    _rev_match(major, adreno_gpulist[i]->major) &&\n"
                "\t\t    _rev_match(minor, adreno_gpulist[i]->minor) &&\n"
                "\t\t    _rev_match(patchid, adreno_gpulist[i]->patchid))\n"
                "\t\t\treturn adreno_gpulist[i];\n"
                "\t}\n"
                "\n"
                "\treturn NULL;\n",
                "\tint i;\n"
                "\tstruct device_node *model_node, *node;\n"
                "\tconst struct adreno_gpu_core *gpucore = NULL;\n"
                "\n"
                "\t/*\n"
                "\t * When \"qcom,gpu-models\" is defined, use gpu model node to match\n"
                "\t * on a compatible string, otherwise match using legacy way.\n"
                "\t */\n"
                "\tmodel_node = adreno_get_gpu_model_node(pdev);\n"
                "\tnode = model_node;\n"
                "\tif (!node || !of_find_property(node, \"compatible\", NULL))\n"
                "\t\tnode = pdev->dev.of_node;\n"
                "\n"
                "\t/* Check to see if any of the entries match on a compatible string */\n"
                "\tfor (i = 0; i < ARRAY_SIZE(adreno_gpulist); i++) {\n"
                "\t\tif (adreno_gpulist[i]->compatible &&\n"
                "\t\t\tof_device_is_compatible(node,\n"
                "\t\t\t\tadreno_gpulist[i]->compatible)) {\n"
                "\t\t\tgpucore = adreno_gpulist[i];\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < ARRAY_SIZE(adreno_gpulist); i++) {\n"
                "\t\tif (core == adreno_gpulist[i]->core &&\n"
                "\t\t    _rev_match(major, adreno_gpulist[i]->major) &&\n"
                "\t\t    _rev_match(minor, adreno_gpulist[i]->minor) &&\n"
                "\t\t    _rev_match(patchid, adreno_gpulist[i]->patchid)) {\n"
                "\t\t\tgpucore = adreno_gpulist[i];\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "done:\n"
                "\tof_node_put(model_node);\n"
                "\treturn gpucore;\n",
            ),
            (
                "\tnode = of_find_node_by_name(pdev->dev.of_node, \"qcom,soc-hw-revisions\");\n",
                "\tnode = of_find_node_by_name(of_node_get(pdev->dev.of_node),\n"
                "\t\t\t\"qcom,soc-hw-revisions\");\n",
            ),
            (
                "\tif (!ADRENO_FEATURE(adreno_dev, ADRENO_LM) || of_property_read_u32(node,\n"
                "\t\t\t\t\"qcom,throttle-pwrlevel\", &throttle_level))\n"
                "\t\treturn;\n",
                "\tif (!ADRENO_FEATURE(adreno_dev, ADRENO_LM) ||\n"
                "\t\t\t!pwrctrl->num_pwrlevels ||\n"
                "\t\t\tof_property_read_u32(node,\n"
                "\t\t\t\t\"qcom,throttle-pwrlevel\", &throttle_level))\n"
                "\t\treturn;\n",
            ),
            (
                "\tnode = of_find_node_by_name(parent, \"qcom,gpu-pwrlevels\");\n",
                "\tnode = of_find_node_by_name(of_node_get(parent), \"qcom,gpu-pwrlevels\");\n",
            ),
            (
                "\tu32 bin[3];\n"
                "\tu32 val;\n"
                "\n"
                "\tif (of_property_read_u32_array(pdev->dev.of_node,\n"
                "\t\t\"qcom,gpu-speed-bin\", bin, 3))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (adreno_efuse_map(pdev))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tadreno_efuse_read_u32(bin[0], &val);\n"
                "\tadreno_efuse_unmap();\n"
                "\n"
                "\treturn (val & bin[1]) >> bin[2];\n",
                "\tu32 bin[3];\n"
                "\tu32 val = 0;\n"
                "\tint ret;\n"
                "\n"
                "\tif (of_property_read_u32_array(pdev->dev.of_node,\n"
                "\t\t\"qcom,gpu-speed-bin\", bin, 3))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (adreno_efuse_map(pdev))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tret = adreno_efuse_read_u32(bin[0], &val);\n"
                "\tadreno_efuse_unmap();\n"
                "\tif (ret)\n"
                "\t\treturn 0;\n"
                "\n"
                "\treturn (val & bin[1]) >> bin[2];\n",
            ),
            (
                "\tnode = of_find_node_by_name(pdev->dev.of_node, \"qcom,gpu-models\");\n",
                "\tnode = of_find_node_by_name(of_node_get(pdev->dev.of_node),\n"
                "\t\t\t\"qcom,gpu-models\");\n",
            ),
            (
                "\t\tif (ret == -EPROBE_DEFER) {\n"
                "\t\t\tllcc_slice_putd(adreno_dev->gpu_llc_slice);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
                "\t\tif (ret == -EPROBE_DEFER) {\n"
                "\t\t\tif (!IS_ERR_OR_NULL(adreno_dev->gpu_llc_slice)) {\n"
                "\t\t\t\tllcc_slice_putd(adreno_dev->gpu_llc_slice);\n"
                "\t\t\t\tadreno_dev->gpu_llc_slice = NULL;\n"
                "\t\t\t\tadreno_dev->gpu_llc_slice_enable = false;\n"
                "\t\t\t}\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
            (
                "\tstatus = kgsl_bus_init(device, pdev);\n"
                "\tif (status)\n"
                "\t\tgoto err;\n"
                "\n"
                "\t/*\n"
                "\t * Bind the GMU components (if applicable) before doing the KGSL\n"
                "\t * platform probe\n"
                "\t */\n"
                "\tif (adreno_has_gmu_node(dev->of_node)) {\n"
                "\t\tstatus = component_bind_all(dev, NULL);\n"
                "\t\tif (status) {\n"
                "\t\t\tkgsl_bus_close(device);\n"
                "\t\t\treturn status;\n"
                "\t\t}\n"
                "\t}\n",
                "\tstatus = kgsl_bus_init(device, pdev);\n"
                "\tif (status) {\n"
                "\t\tdevice->pdev = NULL;\n"
                "\t\tidr_destroy(&device->context_idr);\n"
                "\t\treturn status;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * Bind the GMU components (if applicable) before doing the KGSL\n"
                "\t * platform probe\n"
                "\t */\n"
                "\tif (adreno_has_gmu_node(dev->of_node)) {\n"
                "\t\tstatus = component_bind_all(dev, NULL);\n"
                "\t\tif (status) {\n"
                "\t\t\tdevice->pdev = NULL;\n"
                "\t\t\tidr_destroy(&device->context_idr);\n"
                "\t\t\tkgsl_bus_close(device);\n"
                "\t\t\treturn status;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "err:\n"
                "\tdevice->pdev = NULL;\n"
                "\n"
                "\tif (adreno_has_gmu_node(dev->of_node))\n"
                "\t\tcomponent_unbind_all(dev, NULL);\n"
                "\n"
                "\tidr_destroy(&device->context_idr);\n"
                "\tkgsl_bus_close(device);\n"
                "\n"
                "\treturn status;\n",
                "err:\n"
                "\tif (!IS_ERR_OR_NULL(adreno_dev->gpuhtw_llc_slice)) {\n"
                "\t\tllcc_slice_putd(adreno_dev->gpuhtw_llc_slice);\n"
                "\t\tadreno_dev->gpuhtw_llc_slice = NULL;\n"
                "\t\tadreno_dev->gpuhtw_llc_slice_enable = false;\n"
                "\t}\n"
                "\tif (!IS_ERR_OR_NULL(adreno_dev->gpu_llc_slice)) {\n"
                "\t\tllcc_slice_putd(adreno_dev->gpu_llc_slice);\n"
                "\t\tadreno_dev->gpu_llc_slice = NULL;\n"
                "\t\tadreno_dev->gpu_llc_slice_enable = false;\n"
                "\t}\n"
                "\n"
                "\tdevice->pdev = NULL;\n"
                "\n"
                "\tif (adreno_has_gmu_node(dev->of_node))\n"
                "\t\tcomponent_unbind_all(dev, NULL);\n"
                "\n"
                "\tidr_destroy(&device->context_idr);\n"
                "\tkgsl_bus_close(device);\n"
                "\n"
                "\treturn status;\n",
            ),
            (
                "\tif (efuse_base != NULL)\n"
                "\t\tiounmap(efuse_base);\n",
                "\tadreno_efuse_unmap();\n",
            ),
            (
                "\t\tadreno_ft_regs = NULL;\n"
                "\t\tadreno_ft_regs_val = NULL;\n"
                "\n"
                "\t\treturn;\n",
                "\t\tadreno_ft_regs = NULL;\n"
                "\t\tadreno_ft_regs_val = NULL;\n"
                "\t\tadreno_ft_regs_num = 0;\n"
                "\n"
                "\t\treturn;\n",
            ),
            (
                "\tif (!adreno_is_cx_dbgc_register(device, offsetwords))\n"
                "\t\treturn;\n"
                "\n"
                "\tcx_dbgc_offset = (offsetwords << 2) - adreno_dev->cx_dbgc_base;\n"
                "\t*value = __raw_readl(adreno_dev->cx_dbgc_virt + cx_dbgc_offset);\n",
                "\tif (!adreno_is_cx_dbgc_register(device, offsetwords)) {\n"
                "\t\t*value = 0;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcx_dbgc_offset = (offsetwords << 2) - adreno_dev->cx_dbgc_base;\n"
                "\tif (adreno_dev->cx_dbgc_len < sizeof(u32) ||\n"
                "\t\tcx_dbgc_offset > adreno_dev->cx_dbgc_len - sizeof(u32)) {\n"
                "\t\t*value = 0;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\t*value = __raw_readl(adreno_dev->cx_dbgc_virt + cx_dbgc_offset);\n",
            ),
            (
                "\tif (!adreno_is_cx_dbgc_register(device, offsetwords))\n"
                "\t\treturn;\n"
                "\n"
                "\tcx_dbgc_offset = (offsetwords << 2) - adreno_dev->cx_dbgc_base;\n"
                "\ttrace_kgsl_regwrite(device, offsetwords, value);\n",
                "\tif (!adreno_is_cx_dbgc_register(device, offsetwords))\n"
                "\t\treturn;\n"
                "\n"
                "\tcx_dbgc_offset = (offsetwords << 2) - adreno_dev->cx_dbgc_base;\n"
                "\tif (adreno_dev->cx_dbgc_len < sizeof(u32) ||\n"
                "\t\tcx_dbgc_offset > adreno_dev->cx_dbgc_len - sizeof(u32))\n"
                "\t\treturn;\n"
                "\ttrace_kgsl_regwrite(device, offsetwords, value);\n",
            ),
            (
                "\tcx_misc_offset = (offsetwords << 2);\n"
                "\tif (!adreno_dev->cx_misc_virt ||\n"
                "\t\t(cx_misc_offset >= adreno_dev->cx_misc_len))\n"
                "\t\treturn;\n"
                "\n"
                "\t*value = __raw_readl(adreno_dev->cx_misc_virt + cx_misc_offset);\n",
                "\tif (!adreno_dev->cx_misc_virt ||\n"
                "\t\tadreno_dev->cx_misc_len < sizeof(u32) ||\n"
                "\t\toffsetwords > ((adreno_dev->cx_misc_len - sizeof(u32)) >> 2)) {\n"
                "\t\t*value = 0;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcx_misc_offset = (offsetwords << 2);\n"
                "\t*value = __raw_readl(adreno_dev->cx_misc_virt + cx_misc_offset);\n",
            ),
            (
                "\tisense_offset = (offsetwords << 2);\n"
                "\tif (!adreno_dev->isense_virt ||\n"
                "\t\t(isense_offset >= adreno_dev->isense_len))\n"
                "\t\treturn;\n"
                "\n"
                "\t*value =  __raw_readl(adreno_dev->isense_virt + isense_offset);\n",
                "\tif (!adreno_dev->isense_virt ||\n"
                "\t\tadreno_dev->isense_len < sizeof(u32) ||\n"
                "\t\toffsetwords > ((adreno_dev->isense_len - sizeof(u32)) >> 2)) {\n"
                "\t\t*value = 0;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tisense_offset = (offsetwords << 2);\n"
                "\t*value =  __raw_readl(adreno_dev->isense_virt + isense_offset);\n",
            ),
            (
                "\tcx_misc_offset = (offsetwords << 2);\n"
                "\tif (!adreno_dev->cx_misc_virt ||\n"
                "\t\t(cx_misc_offset >= adreno_dev->cx_misc_len))\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n"
                "\t * ensure previous writes post before this one,\n",
                "\tif (!adreno_dev->cx_misc_virt ||\n"
                "\t\tadreno_dev->cx_misc_len < sizeof(u32) ||\n"
                "\t\toffsetwords > ((adreno_dev->cx_misc_len - sizeof(u32)) >> 2))\n"
                "\t\treturn;\n"
                "\n"
                "\tcx_misc_offset = (offsetwords << 2);\n"
                "\t/*\n"
                "\t * ensure previous writes post before this one,\n",
            ),
            (
                "\t\t/* clock sourced from GFX3D */\n"
                "\t\ts64 freq = kgsl_pwrctrl_active_freq(pwr) / 1000000;\n"
                "\t\tdo_div(gpu_busy, freq);\n"
                "\t\tstats->busy_time = gpu_busy;\n",
                "\t\t/* clock sourced from GFX3D */\n"
                "\t\ts64 freq = kgsl_pwrctrl_active_freq(pwr) / 1000000;\n"
                "\n"
                "\t\tif (freq > 0)\n"
                "\t\t\tdo_div(gpu_busy, freq);\n"
                "\t\telse\n"
                "\t\t\tgpu_busy = 0;\n"
                "\t\tstats->busy_time = gpu_busy;\n",
            ),
            (
                "\tif (gpudev->clear_pending_transactions(adreno_dev))\n"
                "\t\treturn false;\n",
                "\tif (gpudev->clear_pending_transactions &&\n"
                "\t\t\tgpudev->clear_pending_transactions(adreno_dev))\n"
                "\t\treturn false;\n",
            ),
            (
                "\tscnprintf(str, bufsz, adreno_get_gpu_model(device));\n",
                "\tscnprintf(str, bufsz, \"%s\", adreno_get_gpu_model(device));\n",
            ),
            (
                "\tgmu_core_register();\n"
                "\tret = platform_driver_register(&adreno_platform_driver);\n"
                "\tif (ret)\n"
                "\t\tkgsl_core_exit();\n",
                "\tgmu_core_register();\n"
                "\tret = platform_driver_register(&adreno_platform_driver);\n"
                "\tif (ret) {\n"
                "\t\tgmu_core_unregister();\n"
                "\t\tkgsl_core_exit();\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/gpu/msm/adreno_a3xx.c (3 bugs, 5 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a3xx.c",
        "/* COS17_R6_A3XX_FIX */",
        "adreno_a3xx.c fix match_data NULL, fw size OOB/ZERO_SIZE_PTR, AHB_ERROR BIT() mask",
        [
            (
                "\tadreno_dev = (struct adreno_device *)\n"
                "\t\tof_device_get_match_data(&pdev->dev);\n"
                "\n"
                "\tmemset(adreno_dev, 0, sizeof(*adreno_dev));\n",
                "\tadreno_dev = (struct adreno_device *) /* COS17_R6_A3XX_FIX */\n"
                "\t\tof_device_get_match_data(&pdev->dev);\n"
                "\tif (!adreno_dev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tmemset(adreno_dev, 0, sizeof(*adreno_dev));\n",
            ),
            (
                "\tif (fw)\n"
                "\t\t*buf = kmalloc(fw->size, GFP_KERNEL);\n"
                "\telse\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!fw || !fw->size || fw->size > INT_MAX) {\n"
                "\t\trelease_firmware(fw);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t*buf = kmalloc(fw->size, GFP_KERNEL);\n",
            ),
            (
                "\t\t/* PM4 size is 3 dword aligned plus 1 dword of version */\n"
                "\t\tif (len % ((sizeof(uint32_t) * 3)) != sizeof(uint32_t)) {\n",
                "\t\t/* PM4 size is 3 dword aligned plus 1 dword of version */\n"
                "\t\tif (len < (sizeof(uint32_t) * 4) ||\n"
                "\t\t\tlen % ((sizeof(uint32_t) * 3)) != sizeof(uint32_t)) {\n",
            ),
            (
                "\t\t/* PFP size shold be dword aligned */\n"
                "\t\tif (len % sizeof(uint32_t) != 0) {\n",
                "\t\t/* PFP size shold be dword aligned */\n"
                "\t\tif (len < (sizeof(uint32_t) * 2) ||\n"
                "\t\t\tlen % sizeof(uint32_t) != 0) {\n",
            ),
            (
                "\tkgsl_regwrite(device, A3XX_RBBM_INT_CLEAR_CMD,\n"
                "\t\tstatus & ~A3XX_INT_RBBM_AHB_ERROR);\n"
                "\n"
                "\t/* Call the helper to execute the callbacks */\n"
                "\tret = adreno_irq_callbacks(adreno_dev, a3xx_irq_funcs, status);\n"
                "\n"
                "\ttrace_kgsl_a3xx_irq_status(adreno_dev, status);\n"
                "\n"
                "\t/* Now clear AHB_ERROR if it was set */\n"
                "\tif (status & A3XX_INT_RBBM_AHB_ERROR)\n"
                "\t\tkgsl_regwrite(device, A3XX_RBBM_INT_CLEAR_CMD,\n"
                "\t\t\tA3XX_INT_RBBM_AHB_ERROR);\n",
                "\tkgsl_regwrite(device, A3XX_RBBM_INT_CLEAR_CMD,\n"
                "\t\tstatus & ~BIT(A3XX_INT_RBBM_AHB_ERROR));\n"
                "\n"
                "\t/* Call the helper to execute the callbacks */\n"
                "\tret = adreno_irq_callbacks(adreno_dev, a3xx_irq_funcs, status);\n"
                "\n"
                "\ttrace_kgsl_a3xx_irq_status(adreno_dev, status);\n"
                "\n"
                "\t/* Now clear AHB_ERROR if it was set */\n"
                "\tif (status & BIT(A3XX_INT_RBBM_AHB_ERROR))\n"
                "\t\tkgsl_regwrite(device, A3XX_RBBM_INT_CLEAR_CMD,\n"
                "\t\t\tBIT(A3XX_INT_RBBM_AHB_ERROR));\n",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/gpu/msm/adreno_a3xx_snapshot.c (2 bugs, 3 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a3xx_snapshot.c",
        "/* COS17_R6_A3XX_SNAP_FIX */",
        "adreno_a3xx_snapshot.c fix shader_mem resource size check and PM4/PFP fw->size underflow",
        [
            (
                "\t\tif (res)\n"
                "\t\t\tdevice->shader_mem_virt =\n"
                "\t\t\t\tdevm_ioremap_resource(&device->pdev->dev, res);\n",
                "\t\tif (res && resource_size(res) >= (shader_read_len << 2)) /* COS17_R6_A3XX_SNAP_FIX */\n"
                "\t\t\tdevice->shader_mem_virt =\n"
                "\t\t\t\tdevm_ioremap_resource(&device->pdev->dev, res);\n",
            ),
            (
                "\tstruct adreno_firmware *fw = ADRENO_FW(adreno_dev, ADRENO_FW_PM4);\n"
                "\tsize_t size = fw->size - 1;\n"
                "\n"
                "\tif (remain < DEBUG_SECTION_SZ(size)) {\n",
                "\tstruct adreno_firmware *fw = ADRENO_FW(adreno_dev, ADRENO_FW_PM4);\n"
                "\tsize_t size;\n"
                "\n"
                "\tif (fw->size <= 1)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tsize = fw->size - 1;\n"
                "\n"
                "\tif (remain < DEBUG_SECTION_SZ(size)) {\n",
            ),
            (
                "\tstruct adreno_firmware *fw = ADRENO_FW(adreno_dev, ADRENO_FW_PFP);\n"
                "\tint size = fw->size - 1;\n"
                "\n"
                "\tif (remain < DEBUG_SECTION_SZ(size)) {\n",
                "\tstruct adreno_firmware *fw = ADRENO_FW(adreno_dev, ADRENO_FW_PFP);\n"
                "\tsize_t size;\n"
                "\n"
                "\tif (fw->size <= 1)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tsize = fw->size - 1;\n"
                "\n"
                "\tif (remain < DEBUG_SECTION_SZ(size)) {\n",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/gpu/msm/adreno_a5xx.c (8 bugs, 10 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a5xx.c",
        "/* COS17_R6_A5XX_FIX */",
        "adreno_a5xx.c fix efuse uninit, match_data NULL, GPMU fw OOB/UAF, throttling sign, locking, AHB_ERROR BIT()",
        [
            (
                "\tunsigned int row0, row2;\n"
                "\tunsigned int multiplier, gfx_active, leakage_pwr_on, coeff;\n"
                "\n"
                "\tif (of_property_read_u32(device->pdev->dev.of_node,\n"
                "\t\t\"qcom,base-leakage-coefficient\", &coeff))\n"
                "\t\treturn;\n"
                "\n"
                "\tif (adreno_efuse_map(device->pdev))\n"
                "\t\treturn;\n"
                "\n"
                "\tadreno_efuse_read_u32(A530_QFPROM_RAW_PTE_ROW0_MSB, &row0);\n"
                "\tadreno_efuse_read_u32(A530_QFPROM_RAW_PTE_ROW2_MSB, &row2);\n"
                "\n"
                "\tmultiplier = (row0 >> 1) & 0x3;\n"
                "\tgfx_active = (row2 >> 2) & 0xFF;\n"
                "\n"
                "\tleakage_pwr_on = gfx_active * (1 << multiplier);\n"
                "\n"
                "\tadreno_dev->lm_leakage = (leakage_pwr_on << 16) |\n"
                "\t\t((leakage_pwr_on * coeff) / 100);\n"
                "\n"
                "\tadreno_efuse_unmap();\n",
                "\tunsigned int row0 = 0, row2 = 0; /* COS17_R6_A5XX_FIX */\n"
                "\tunsigned int multiplier, gfx_active, leakage_pwr_on, coeff;\n"
                "\n"
                "\tif (of_property_read_u32(device->pdev->dev.of_node,\n"
                "\t\t\"qcom,base-leakage-coefficient\", &coeff))\n"
                "\t\treturn;\n"
                "\n"
                "\tif (adreno_efuse_map(device->pdev))\n"
                "\t\treturn;\n"
                "\n"
                "\tif (adreno_efuse_read_u32(A530_QFPROM_RAW_PTE_ROW0_MSB, &row0) ||\n"
                "\t\tadreno_efuse_read_u32(A530_QFPROM_RAW_PTE_ROW2_MSB, &row2)) {\n"
                "\t\tadreno_efuse_unmap();\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmultiplier = (row0 >> 1) & 0x3;\n"
                "\tgfx_active = (row2 >> 2) & 0xFF;\n"
                "\n"
                "\tleakage_pwr_on = gfx_active * (1 << multiplier);\n"
                "\n"
                "\tadreno_dev->lm_leakage = (leakage_pwr_on << 16) |\n"
                "\t\t((leakage_pwr_on * coeff) / 100);\n"
                "\n"
                "\tadreno_efuse_unmap();\n",
            ),
            (
                "\tadreno_dev = (struct adreno_device *)\n"
                "\t\tof_device_get_match_data(&pdev->dev);\n"
                "\n"
                "\tmemset(adreno_dev, 0, sizeof(*adreno_dev));\n",
                "\tadreno_dev = (struct adreno_device *)\n"
                "\t\tof_device_get_match_data(&pdev->dev);\n"
                "\tif (!adreno_dev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tmemset(adreno_dev, 0, sizeof(*adreno_dev));\n",
            ),
            (
                "\tdata = (uint32_t *)fw->data;\n"
                "\n"
                "\tif (data[0] >= (fw->size / sizeof(uint32_t)) || data[0] < 2)\n"
                "\t\tgoto err;\n"
                "\n"
                "\tif (data[1] != GPMU_FIRMWARE_ID)\n"
                "\t\tgoto err;\n"
                "\tret = _read_fw2_block_header(device, &data[2],\n"
                "\t\tdata[0] - 2, GPMU_FIRMWARE_ID, gmu_major, 0);\n"
                "\tif (ret)\n"
                "\t\tgoto err;\n"
                "\n"
                "\t/* Integer overflow check for cmd_size */\n"
                "\tif (data[2] > (data[0] - 2))\n"
                "\t\tgoto err;\n"
                "\n"
                "\tcmds = data + data[2] + 3;\n"
                "\tcmd_size = data[0] - data[2] - 2;\n"
                "\n"
                "\tif (cmd_size > GPMU_INST_RAM_SIZE) {\n"
                "\t\tdev_err(device->dev,\n"
                "\t\t\t\"GPMU firmware block size is larger than RAM size\\n\");\n"
                "\t\tgoto err;\n"
                "\t}\n",
                "\tif (fw->size < 3 * sizeof(uint32_t)) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tdata = (uint32_t *)fw->data;\n"
                "\n"
                "\tif (data[0] >= (fw->size / sizeof(uint32_t)) || data[0] < 3) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tif (data[1] != GPMU_FIRMWARE_ID) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tret = _read_fw2_block_header(device, &data[2],\n"
                "\t\tdata[0] - 2, GPMU_FIRMWARE_ID, gmu_major, 0);\n"
                "\tif (ret)\n"
                "\t\tgoto err;\n"
                "\n"
                "\t/* Integer overflow check for cmd_size */\n"
                "\tif (data[2] > (data[0] - 2)) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tcmds = data + data[2] + 3;\n"
                "\tcmd_size = data[0] - data[2] - 2;\n"
                "\n"
                "\tif (cmd_size > GPMU_INST_RAM_SIZE) {\n"
                "\t\tdev_err(device->dev,\n"
                "\t\t\t\"GPMU firmware block size is larger than RAM size\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n",
            ),
            (
                "\tdev_err(device->dev, str);\n",
                "\tdev_err(device->dev, \"%s\", str);\n",
            ),
            (
                "\tif (header == NULL)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\theader_size = header[0];\n",
                "\tif (header == NULL)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tif (remain < 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\theader_size = header[0];\n",
            ),
            (
                "err:\n"
                "\trelease_firmware(fw);\n",
                "err:\n"
                "\tadreno_dev->lm_sequence = NULL;\n"
                "\tadreno_dev->lm_size = 0;\n"
                "\trelease_firmware(fw);\n",
            ),
            (
                "\tadj = th[CRC_MORE50PCT] - th[IDLE_10PCT];\n",
                "\tadj = (int64_t)th[CRC_MORE50PCT] - (int64_t)th[IDLE_10PCT];\n",
            ),
            (
                "\tif (test_bit(ADRENO_DEVICE_GPMU_INITIALIZED, &adreno_dev->priv))\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n"
                "\t * If GPMU has already experienced a restart or is in the process of it\n"
                "\t * after the watchdog timeout, then there is no need to reset GPMU\n"
                "\t * again.\n"
                "\t */\n"
                "\tif (device->state != KGSL_STATE_NAP &&\n"
                "\t\tdevice->state != KGSL_STATE_AWARE &&\n"
                "\t\tdevice->state != KGSL_STATE_ACTIVE)\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&device->mutex);\n",
                "\tmutex_lock(&device->mutex);\n"
                "\n"
                "\tif (test_bit(ADRENO_DEVICE_GPMU_INITIALIZED, &adreno_dev->priv)) {\n"
                "\t\tmutex_unlock(&device->mutex);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * If GPMU has already experienced a restart or is in the process of it\n"
                "\t * after the watchdog timeout, then there is no need to reset GPMU\n"
                "\t * again.\n"
                "\t */\n"
                "\tif (device->state != KGSL_STATE_NAP &&\n"
                "\t\tdevice->state != KGSL_STATE_AWARE &&\n"
                "\t\tdevice->state != KGSL_STATE_ACTIVE) {\n"
                "\t\tmutex_unlock(&device->mutex);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tmutex_lock(&device->mutex);\n"
                "\n"
                "\t/* Wait for the storm to clear up */\n",
                "\tmutex_lock(&device->mutex);\n"
                "\n"
                "\tif (!kgsl_state_is_awake(device)) {\n"
                "\t\tclear_bit(ADRENO_DEVICE_CACHE_FLUSH_TS_SUSPENDED,\n"
                "\t\t\t&adreno_dev->priv);\n"
                "\t\tmutex_unlock(&device->mutex);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* Wait for the storm to clear up */\n",
            ),
            (
                "\tkgsl_regwrite(device, A5XX_RBBM_INT_CLEAR_CMD,\n"
                "\t\tstatus & ~A5XX_INT_RBBM_AHB_ERROR);\n"
                "\n"
                "\t/* Call the helper function for callbacks */\n"
                "\tret = adreno_irq_callbacks(adreno_dev, a5xx_irq_funcs, status);\n"
                "\n"
                "\ttrace_kgsl_a5xx_irq_status(adreno_dev, status);\n"
                "\n"
                "\t/* Now chear AHB_ERROR if it was set */\n"
                "\tif (status & A5XX_INT_RBBM_AHB_ERROR)\n"
                "\t\tkgsl_regwrite(device, A5XX_RBBM_INT_CLEAR_CMD,\n"
                "\t\t\tA5XX_INT_RBBM_AHB_ERROR);\n",
                "\tkgsl_regwrite(device, A5XX_RBBM_INT_CLEAR_CMD,\n"
                "\t\tstatus & ~BIT(A5XX_INT_RBBM_AHB_ERROR));\n"
                "\n"
                "\t/* Call the helper function for callbacks */\n"
                "\tret = adreno_irq_callbacks(adreno_dev, a5xx_irq_funcs, status);\n"
                "\n"
                "\ttrace_kgsl_a5xx_irq_status(adreno_dev, status);\n"
                "\n"
                "\t/* Now chear AHB_ERROR if it was set */\n"
                "\tif (status & BIT(A5XX_INT_RBBM_AHB_ERROR))\n"
                "\t\tkgsl_regwrite(device, A5XX_RBBM_INT_CLEAR_CMD,\n"
                "\t\t\tBIT(A5XX_INT_RBBM_AHB_ERROR));\n",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/gpu/msm/adreno_a5xx_snapshot.c (6 bugs, 8 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a5xx_snapshot.c",
        "/* COS17_R6_A5XX_SNAP_FIX */",
        "adreno_a5xx_snapshot.c fix PM4/PFP/preempt/registers NULL guards, shader byte stride, MERCIU 2x OOB, inverted IS_ERR_OR_NULL",
        [
            (
                "\tstruct adreno_firmware *fw = ADRENO_FW(adreno_dev, ADRENO_FW_PM4);\n"
                "\tsize_t size = fw->size;\n"
                "\n"
                "\tif (remain < DEBUG_SECTION_SZ(size)) {\n",
                "\tstruct adreno_firmware *fw = ADRENO_FW(adreno_dev, ADRENO_FW_PM4); /* COS17_R6_A5XX_SNAP_FIX */\n"
                "\tsize_t size = fw->size;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(fw->memdesc) || !fw->memdesc->hostptr || !size ||\n"
                "\t\t\t(size * sizeof(uint32_t) > fw->memdesc->size))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (remain < DEBUG_SECTION_SZ(size)) {\n",
            ),
            (
                "\tstruct adreno_firmware *fw = ADRENO_FW(adreno_dev, ADRENO_FW_PFP);\n"
                "\tint size = fw->size;\n"
                "\n"
                "\tif (remain < DEBUG_SECTION_SZ(size)) {\n",
                "\tstruct adreno_firmware *fw = ADRENO_FW(adreno_dev, ADRENO_FW_PFP);\n"
                "\tsize_t size = fw->size;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(fw->memdesc) || !fw->memdesc->hostptr || !size ||\n"
                "\t\t\t(size * sizeof(uint32_t) > fw->memdesc->size))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (remain < DEBUG_SECTION_SZ(size)) {\n",
            ),
            (
                "\t\t\tinfo.offset = a5xx_shader_blocks[i].offset +\n"
                "\t\t\t\t(j * a5xx_shader_blocks[i].sz);\n",
                "\t\t\tinfo.offset = a5xx_shader_blocks[i].offset +\n"
                "\t\t\t\t(j * a5xx_shader_blocks[i].sz *\n"
                "\t\t\t\t\tsizeof(unsigned int));\n",
            ),
            (
                "\tunsigned int *src = (unsigned int *) registers->hostptr;\n"
                "\tstruct registers *regs = (struct registers *)priv;\n"
                "\tunsigned int j, k;\n"
                "\tunsigned int count = 0;\n"
                "\n"
                "\tif (!crash_dump_valid)\n"
                "\t\treturn a5xx_legacy_snapshot_registers(device, buf, remain,\n"
                "\t\t\t\tregs->regs, regs->size);\n",
                "\tunsigned int *src;\n"
                "\tstruct registers *regs = (struct registers *)priv;\n"
                "\tunsigned int j, k;\n"
                "\tunsigned int count = 0;\n"
                "\n"
                "\tif (!crash_dump_valid || IS_ERR_OR_NULL(registers) ||\n"
                "\t\t\t!registers->hostptr)\n"
                "\t\treturn a5xx_legacy_snapshot_registers(device, buf, remain,\n"
                "\t\t\t\tregs->regs, regs->size);\n"
                "\n"
                "\tsrc = (unsigned int *) registers->hostptr;\n",
            ),
            (
                "\tu8 *ptr = buf + sizeof(*header);\n"
                "\n"
                "\tif (remain < (SZ_64K + sizeof(*header))) {\n",
                "\tu8 *ptr = buf + sizeof(*header);\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(memdesc) || !memdesc->hostptr ||\n"
                "\t\t\tmemdesc->size < SZ_64K)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (remain < (SZ_64K + sizeof(*header))) {\n",
            ),
            (
                "\tstruct kgsl_snapshot_regs *header = (struct kgsl_snapshot_regs *)buf;\n"
                "\tunsigned int *data = (unsigned int *)(buf + sizeof(*header));\n"
                "\tint count = 0, i;\n"
                "\n"
                "\t/* Figure out how many registers we are going to dump */\n",
                "\tstruct kgsl_snapshot_regs *header = (struct kgsl_snapshot_regs *)buf;\n"
                "\tunsigned int *data = (unsigned int *)(buf + sizeof(*header));\n"
                "\tint count = 0, i;\n"
                "\n"
                "\tif (!crash_dump_valid || IS_ERR_OR_NULL(registers) ||\n"
                "\t\t\t!registers->hostptr)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* Figure out how many registers we are going to dump */\n",
            ),
            (
                "\tfor (i = 0; i < size; i++) {\n"
                "\t\tkgsl_regread(device, A5XX_CP_MERCIU_DBG_DATA_1,\n"
                "\t\t\t&data[(i * 2)]);\n"
                "\t\tkgsl_regread(device, A5XX_CP_MERCIU_DBG_DATA_2,\n"
                "\t\t\t&data[(i * 2) + 1]);\n"
                "\t}\n",
                "\tfor (i = 0; i < (size >> 1); i++) {\n"
                "\t\tkgsl_regread(device, A5XX_CP_MERCIU_DBG_DATA_1,\n"
                "\t\t\t&data[(i * 2)]);\n"
                "\t\tkgsl_regread(device, A5XX_CP_MERCIU_DBG_DATA_2,\n"
                "\t\t\t&data[(i * 2) + 1]);\n"
                "\t}\n",
            ),
            (
                "\t/* The script buffers needs 2 extra qwords on the end */\n"
                "\tif (!IS_ERR_OR_NULL(capturescript))\n"
                "\t\tcapturescript = kgsl_allocate_global(device,\n"
                "\t\t\tscript_size + 16, 0, KGSL_MEMFLAGS_GPUREADONLY,\n"
                "\t\t\tKGSL_MEMDESC_PRIVILEGED, \"capturescript\");\n"
                "\n"
                "\tif (IS_ERR(capturescript))\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(registers))\n"
                "\t\tregisters = kgsl_allocate_global(device, data_size, 0, 0,\n"
                "\t\t\tKGSL_MEMDESC_PRIVILEGED, \"capturescript_regs\");\n"
                "\n"
                "\tif (IS_ERR(registers))\n"
                "\t\treturn;\n",
                "\t/* The script buffers needs 2 extra qwords on the end */\n"
                "\tif (IS_ERR_OR_NULL(capturescript))\n"
                "\t\tcapturescript = kgsl_allocate_global(device,\n"
                "\t\t\tscript_size + 16, 0, KGSL_MEMFLAGS_GPUREADONLY,\n"
                "\t\t\tKGSL_MEMDESC_PRIVILEGED, \"capturescript\");\n"
                "\n"
                "\tif (IS_ERR(capturescript))\n"
                "\t\treturn;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(registers))\n"
                "\t\tregisters = kgsl_allocate_global(device, data_size, 0, 0,\n"
                "\t\t\tKGSL_MEMDESC_PRIVILEGED, \"capturescript_regs\");\n"
                "\n"
                "\tif (IS_ERR(registers))\n"
                "\t\treturn;\n",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/gpu/msm/adreno_a6xx.c (4 bugs, 4 hunks; preserves COS17_ADRENO_CPR_IS_ERR_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a6xx.c",
        "/* COS17_R6_A6XX_FIX */",
        "adreno_a6xx.c fix ddr_qos_dev refcount leak, format string, match_data NULL, pwrup_reglist OOB",
        [
            (
                "\t/* Devfreq device has the same name as its parent device */\n"
                "\tdevfreq_dev = device_find_child(ddr_qos_dev, ddr_qos_dev, match_name);\n"
                "\tif (!devfreq_dev)\n"
                "\t\treturn;\n",
                "\t/* Devfreq device has the same name as its parent device */\n"
                "\tdevfreq_dev = device_find_child(ddr_qos_dev, ddr_qos_dev, match_name); /* COS17_R6_A6XX_FIX */\n"
                "\tput_device(ddr_qos_dev);\n"
                "\tif (!devfreq_dev)\n"
                "\t\treturn;\n",
            ),
            (
                "\tdev_err(device->dev, str);\n",
                "\tdev_err(device->dev, \"%s\", str);\n",
            ),
            (
                "\tadreno_dev = (struct adreno_device *)\n"
                "\t\tof_device_get_match_data(&pdev->dev);\n"
                "\n"
                "\tmemset(adreno_dev, 0, sizeof(*adreno_dev));\n",
                "\tadreno_dev = (struct adreno_device *)\n"
                "\t\tof_device_get_match_data(&pdev->dev);\n"
                "\tif (!adreno_dev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tmemset(adreno_dev, 0, sizeof(*adreno_dev));\n",
            ),
            (
                "\tvoid *ptr = adreno_dev->pwrup_reglist->hostptr;\n"
                "\tstruct cpu_gpu_lock *lock = ptr;\n"
                "\tu32 *data = ptr + sizeof(*lock);\n"
                "\tint i, offset = 0;\n"
                "\tu32 pending_pairs = 2; /* No of pairs to add: <select,value> and <cntl,1> */\n"
                "\n"
                "\tif (cpu_gpu_lock(lock)) {\n"
                "\t\tcpu_gpu_unlock(lock);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * If the perfcounter select register is already present in reglist\n"
                "\t * update it, otherwise append the <select register, value> pair to\n"
                "\t * the end of the list.\n"
                "\t */\n"
                "\tfor (i = 0; i < lock->list_length >> 1; i++) {\n"
                "\t\tif (data[offset] == reg->select) {\n"
                "\t\t\tdata[offset + 1] = reg->countable;\n"
                "\t\t\tgoto update;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (data[offset] == A6XX_RBBM_PERFCTR_CNTL)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\toffset += 2;\n"
                "\t}\n"
                "\n"
                "\t/* Ensure there is enough space in the reglist buffer for new pairs */\n"
                "\tif ((offset + (pending_pairs * 2)) >=\n"
                "\t\t(adreno_dev->pwrup_reglist->size / sizeof(u32))) {\n"
                "\t\tcpu_gpu_unlock(lock);\n"
                "\t\treturn -ENOSPC;\n"
                "\t}\n",
                "\tvoid *ptr;\n"
                "\tstruct cpu_gpu_lock *lock;\n"
                "\tu32 *data;\n"
                "\tu32 i, offset = 0, max_dwords;\n"
                "\tu32 pending_pairs = 2; /* No of pairs to add: <select,value> and <cntl,1> */\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(adreno_dev->pwrup_reglist) ||\n"
                "\t\t!adreno_dev->pwrup_reglist->hostptr ||\n"
                "\t\tadreno_dev->pwrup_reglist->size < sizeof(*lock))\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tptr = adreno_dev->pwrup_reglist->hostptr;\n"
                "\tlock = ptr;\n"
                "\tdata = ptr + sizeof(*lock);\n"
                "\tmax_dwords = (adreno_dev->pwrup_reglist->size - sizeof(*lock)) /\n"
                "\t\tsizeof(u32);\n"
                "\n"
                "\tif (cpu_gpu_lock(lock)) {\n"
                "\t\tcpu_gpu_unlock(lock);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * If the perfcounter select register is already present in reglist\n"
                "\t * update it, otherwise append the <select register, value> pair to\n"
                "\t * the end of the list.\n"
                "\t */\n"
                "\tfor (i = 0; i < (lock->list_length >> 1) && (offset + 1) < max_dwords;\n"
                "\t\t\ti++) {\n"
                "\t\tif (data[offset] == reg->select) {\n"
                "\t\t\tdata[offset + 1] = reg->countable;\n"
                "\t\t\tgoto update;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (data[offset] == A6XX_RBBM_PERFCTR_CNTL)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\toffset += 2;\n"
                "\t}\n"
                "\n"
                "\t/* Ensure there is enough space in the reglist buffer for new pairs */\n"
                "\tif ((offset + (pending_pairs * 2)) > max_dwords) {\n"
                "\t\tcpu_gpu_unlock(lock);\n"
                "\t\treturn -ENOSPC;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/gpu/msm/adreno_a6xx_gmu.c (6 bugs, 9 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a6xx_gmu.c",
        "/* COS17_R6_A6XX_GMU_FIX */",
        "adreno_a6xx_gmu.c fix rscc_virt NULL, GMU FW/VMA bounds, oob_clear underflow/UB, reserve_block/acd/remove fixes",
        [
            (
                "\tif (!adreno_is_a650_family(adreno_dev))\n"
                "\t\treturn timed_poll_check(device, offset + RSCC_OFFSET_LEGACY,\n"
                "\t\t\t\texpected_ret, timeout, mask);\n"
                "\n"
                "\treturn readl_poll_timeout(gmu->rscc_virt + (offset << 2), value,\n",
                "\tif (!adreno_is_a650_family(adreno_dev)) /* COS17_R6_A6XX_GMU_FIX */\n"
                "\t\treturn timed_poll_check(device, offset + RSCC_OFFSET_LEGACY,\n"
                "\t\t\t\texpected_ret, timeout, mask);\n"
                "\n"
                "\tif (!gmu->rscc_virt)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\treturn readl_poll_timeout(gmu->rscc_virt + (offset << 2), value,\n",
            ),
            (
                "\tif (adreno_is_a650_family(adreno_dev))\n"
                "\t\trscc = gmu->rscc_virt;\n"
                "\telse\n"
                "\t\trscc = device->gmu_core.reg_virt + 0x23000;\n"
                "\n"
                "\t/* Disable SDE clock gating */\n",
                "\tif (adreno_is_a650_family(adreno_dev))\n"
                "\t\trscc = gmu->rscc_virt;\n"
                "\telse\n"
                "\t\trscc = device->gmu_core.reg_virt + 0x23000;\n"
                "\n"
                "\tif (!rscc)\n"
                "\t\treturn;\n"
                "\n"
                "\t/* Disable SDE clock gating */\n",
            ),
            (
                "\t\tif ((addr >= md->gmuaddr) &&\n"
                "\t\t(((addr + size) <= (md->gmuaddr + md->size))))\n"
                "\t\t\treturn md;\n",
                "\t\tif ((addr >= md->gmuaddr) &&\n"
                "\t\t\t((u64)addr + size <= (u64)md->gmuaddr + md->size))\n"
                "\t\t\treturn md;\n",
            ),
            (
                "\t\tif ((addr >= vma->start) &&\n"
                "\t\t\t((addr + size) <= (vma->start + vma->size)))\n"
                "\t\t\treturn i;\n",
                "\t\tif ((addr >= vma->start) &&\n"
                "\t\t\t((u64)addr + size <= (u64)vma->start + vma->size))\n"
                "\t\t\treturn i;\n",
            ),
            (
                "\tstruct a6xx_gmu_device *gmu = to_a6xx_gmu(adreno_dev);\n"
                "\tconst u8 *fw = (const u8 *)gmu->fw_image->data;\n"
                "\n"
                "\tif (adreno_is_a630(adreno_dev) || adreno_is_a615_family(adreno_dev))\n"
                "\t\treturn _load_legacy_gmu_fw(KGSL_DEVICE(adreno_dev), gmu);\n"
                "\n"
                "\twhile (fw < gmu->fw_image->data + gmu->fw_image->size) {\n"
                "\t\tconst struct gmu_block_header *blk  =\n"
                "\t\t\t\t\t(const struct gmu_block_header *)fw;\n"
                "\t\tint id;\n"
                "\n"
                "\t\tfw += sizeof(*blk);\n"
                "\n"
                "\t\t/* Don't deal with zero size blocks */\n"
                "\t\tif (blk->size == 0)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tid = find_vma_block(gmu, blk->addr, blk->size);\n"
                "\n"
                "\t\tif (id < 0) {\n"
                "\t\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\t\"Unknown block in GMU FW addr:0x%x size:0x%x\\n\",\n"
                "\t\t\t\tblk->addr, blk->size);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (id == GMU_ITCM) {\n"
                "\t\t\tload_tcm(adreno_dev, fw,\n"
                "\t\t\t\tA6XX_GMU_CM3_ITCM_START,\n"
                "\t\t\t\tgmu->vma[GMU_ITCM].start, blk);\n"
                "\t\t} else if (id == GMU_DTCM) {\n"
                "\t\t\tload_tcm(adreno_dev, fw,\n"
                "\t\t\t\tA6XX_GMU_CM3_DTCM_START,\n"
                "\t\t\t\tgmu->vma[GMU_DTCM].start, blk);\n"
                "\t\t} else {\n"
                "\t\t\tstruct gmu_memdesc *md =\n"
                "\t\t\t\tfind_gmu_memdesc(gmu, blk->addr, blk->size);\n"
                "\n"
                "\t\t\tif (!md) {\n"
                "\t\t\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\t\t\"No backing memory for GMU FW block addr:0x%x size:0x%x\\n\",\n"
                "\t\t\t\t\tblk->addr, blk->size);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n",
                "\tstruct a6xx_gmu_device *gmu = to_a6xx_gmu(adreno_dev);\n"
                "\tconst u8 *fw, *fw_end;\n"
                "\n"
                "\tif (!gmu->fw_image || !gmu->fw_image->data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfw = (const u8 *)gmu->fw_image->data;\n"
                "\tfw_end = fw + gmu->fw_image->size;\n"
                "\n"
                "\tif (adreno_is_a630(adreno_dev) || adreno_is_a615_family(adreno_dev))\n"
                "\t\treturn _load_legacy_gmu_fw(KGSL_DEVICE(adreno_dev), gmu);\n"
                "\n"
                "\twhile (fw < fw_end) {\n"
                "\t\tconst struct gmu_block_header *blk;\n"
                "\t\tint id;\n"
                "\n"
                "\t\tif ((size_t)(fw_end - fw) < sizeof(*blk))\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\tblk = (const struct gmu_block_header *)fw;\n"
                "\t\tfw += sizeof(*blk);\n"
                "\n"
                "\t\t/* Don't deal with zero size blocks */\n"
                "\t\tif (blk->size == 0)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (blk->size > (size_t)(fw_end - fw))\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\tid = find_vma_block(gmu, blk->addr, blk->size);\n"
                "\n"
                "\t\tif (id < 0) {\n"
                "\t\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\t\"Unknown block in GMU FW addr:0x%x size:0x%x\\n\",\n"
                "\t\t\t\tblk->addr, blk->size);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (id == GMU_ITCM) {\n"
                "\t\t\tload_tcm(adreno_dev, fw,\n"
                "\t\t\t\tA6XX_GMU_CM3_ITCM_START,\n"
                "\t\t\t\tgmu->vma[GMU_ITCM].start, blk);\n"
                "\t\t} else if (id == GMU_DTCM) {\n"
                "\t\t\tload_tcm(adreno_dev, fw,\n"
                "\t\t\t\tA6XX_GMU_CM3_DTCM_START,\n"
                "\t\t\t\tgmu->vma[GMU_DTCM].start, blk);\n"
                "\t\t} else {\n"
                "\t\t\tstruct gmu_memdesc *md =\n"
                "\t\t\t\tfind_gmu_memdesc(gmu, blk->addr, blk->size);\n"
                "\n"
                "\t\t\tif (!md || !md->hostptr) {\n"
                "\t\t\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\t\t\"No backing memory for GMU FW block addr:0x%x size:0x%x\\n\",\n"
                "\t\t\t\t\tblk->addr, blk->size);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (req == oob_perfcntr && --gmu->num_oob_perfcntr)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (adreno_is_a630(adreno_dev) || adreno_is_a615_family(adreno_dev)) {\n"
                "\t\tclear = BIT(req + 24);\n"
                "\t} else {\n"
                "\t\tclear = BIT(31 - req * 2);\n"
                "\t\tif (req >= oob_boot_slumber) {\n"
                "\t\t\tdev_err(&gmu->pdev->dev, \"Unsupported OOB clear %s\\n\",\n"
                "\t\t\t\toob_to_str(req));\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (req == oob_perfcntr) {\n"
                "\t\tif (!gmu->num_oob_perfcntr)\n"
                "\t\t\treturn;\n"
                "\t\tif (--gmu->num_oob_perfcntr)\n"
                "\t\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (adreno_is_a630(adreno_dev) || adreno_is_a615_family(adreno_dev)) {\n"
                "\t\tclear = BIT(req + 24);\n"
                "\t} else {\n"
                "\t\tif (req >= oob_boot_slumber) {\n"
                "\t\t\tdev_err(&gmu->pdev->dev, \"Unsupported OOB clear %s\\n\",\n"
                "\t\t\t\toob_to_str(req));\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tclear = BIT(31 - req * 2);\n"
                "\t}\n",
            ),
            (
                "\tint ret;\n"
                "\tstruct gmu_memdesc *md;\n"
                "\tstruct gmu_vma_entry *vma = &gmu->vma[vma_id];\n"
                "\n"
                "\tif (gmu->global_entries == ARRAY_SIZE(gmu->gmu_globals))\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tmd = &gmu->gmu_globals[gmu->global_entries];\n"
                "\n"
                "\tmd->size = PAGE_ALIGN(size);\n"
                "\n"
                "\tmd->hostptr = dma_alloc_attrs(&gmu->pdev->dev, (size_t)md->size,\n"
                "\t\t&md->physaddr, GFP_KERNEL, 0);\n"
                "\n"
                "\tif (md->hostptr == NULL)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tmemset(md->hostptr, 0x0, size);\n"
                "\n"
                "\tif (!addr)\n"
                "\t\taddr = vma->next_va;\n"
                "\n"
                "\tmd->gmuaddr = addr;\n"
                "\n"
                "\tret = iommu_map(gmu->domain, addr,\n"
                "\t\tmd->physaddr, md->size, IOMMU_READ | IOMMU_WRITE | IOMMU_PRIV);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\"Unable to map GMU kernel block: addr:0x%08x size:0x%x :%d\\n\",\n"
                "\t\t\tmd->gmuaddr, md->size, ret);\n"
                "\t\tdma_free_attrs(&gmu->pdev->dev, (size_t)size,\n"
                "\t\t\t(void *)md->hostptr, md->physaddr, 0);\n"
                "\t\tmemset(md, 0, sizeof(*md));\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\t}\n",
                "\tint ret;\n"
                "\tstruct gmu_memdesc *md;\n"
                "\tstruct gmu_vma_entry *vma;\n"
                "\tu32 aligned_size;\n"
                "\n"
                "\tif (!gmu->vma || vma_id >= gmu->num_vmas)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\taligned_size = PAGE_ALIGN(size);\n"
                "\tif (!size || aligned_size < size)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tif (gmu->global_entries == ARRAY_SIZE(gmu->gmu_globals))\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tvma = &gmu->vma[vma_id];\n"
                "\tmd = &gmu->gmu_globals[gmu->global_entries];\n"
                "\n"
                "\tmd->size = aligned_size;\n"
                "\n"
                "\tmd->hostptr = dma_alloc_attrs(&gmu->pdev->dev, (size_t)md->size,\n"
                "\t\t&md->physaddr, GFP_KERNEL, 0);\n"
                "\n"
                "\tif (md->hostptr == NULL)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tmemset(md->hostptr, 0x0, md->size);\n"
                "\n"
                "\tif (!addr)\n"
                "\t\taddr = vma->next_va;\n"
                "\n"
                "\tmd->gmuaddr = addr;\n"
                "\n"
                "\tret = iommu_map(gmu->domain, addr,\n"
                "\t\tmd->physaddr, md->size, IOMMU_READ | IOMMU_WRITE | IOMMU_PRIV);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\"Unable to map GMU kernel block: addr:0x%08x size:0x%x :%d\\n\",\n"
                "\t\t\tmd->gmuaddr, md->size, ret);\n"
                "\t\tdma_free_attrs(&gmu->pdev->dev, (size_t)md->size,\n"
                "\t\t\t(void *)md->hostptr, md->physaddr, 0);\n"
                "\t\tmemset(md, 0, sizeof(*md));\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\t}\n",
            ),
            (
                "\tstruct adreno_device *adreno_dev = ADRENO_DEVICE(device);\n"
                "\tstruct kgsl_pwrctrl *pwr = &device->pwrctrl;\n"
                "\tstruct kgsl_pwrlevel *pwrlevel =\n"
                "\t\t\t&pwr->pwrlevels[pwr->num_pwrlevels - 1];\n"
                "\tstruct hfi_acd_table_cmd *cmd = &gmu->hfi.acd_table;\n"
                "\tint ret, i, cmd_idx = 0;\n"
                "\n"
                "\tif (!ADRENO_FEATURE(adreno_dev, ADRENO_ACD))\n"
                "\t\treturn;\n"
                "\n"
                "\tcmd->hdr = CREATE_MSG_HDR(H2F_MSG_ACD_TBL, sizeof(*cmd), HFI_MSG_CMD);\n"
                "\n"
                "\tcmd->version = 1;\n"
                "\tcmd->stride = 1;\n"
                "\tcmd->enable_by_level = 0;\n"
                "\n"
                "\t/*\n"
                "\t * Iterate through each gpu power level and generate a mask for GMU\n"
                "\t * firmware for ACD enabled levels and store the corresponding control\n"
                "\t * register configurations to the acd_table structure.\n"
                "\t */\n"
                "\tfor (i = 0; i < pwr->num_pwrlevels; i++) {\n"
                "\t\tif (pwrlevel->acd_level) {\n"
                "\t\t\tcmd->enable_by_level |= (1 << (i + 1));\n"
                "\t\t\tcmd->data[cmd_idx++] = pwrlevel->acd_level;\n"
                "\t\t}\n"
                "\t\tpwrlevel--;\n"
                "\t}\n",
                "\tstruct adreno_device *adreno_dev = ADRENO_DEVICE(device);\n"
                "\tstruct kgsl_pwrctrl *pwr = &device->pwrctrl;\n"
                "\tstruct kgsl_pwrlevel *pwrlevel;\n"
                "\tstruct hfi_acd_table_cmd *cmd = &gmu->hfi.acd_table;\n"
                "\tint ret, i, cmd_idx = 0;\n"
                "\n"
                "\tif (!ADRENO_FEATURE(adreno_dev, ADRENO_ACD) || !pwr->num_pwrlevels)\n"
                "\t\treturn;\n"
                "\n"
                "\tpwrlevel = &pwr->pwrlevels[pwr->num_pwrlevels - 1];\n"
                "\n"
                "\tcmd->hdr = CREATE_MSG_HDR(H2F_MSG_ACD_TBL, sizeof(*cmd), HFI_MSG_CMD);\n"
                "\n"
                "\tcmd->version = 1;\n"
                "\tcmd->stride = 1;\n"
                "\tcmd->enable_by_level = 0;\n"
                "\n"
                "\t/*\n"
                "\t * Iterate through each gpu power level and generate a mask for GMU\n"
                "\t * firmware for ACD enabled levels and store the corresponding control\n"
                "\t * register configurations to the acd_table structure.\n"
                "\t */\n"
                "\tfor (i = 0; i < pwr->num_pwrlevels; i++) {\n"
                "\t\tif (pwrlevel->acd_level) {\n"
                "\t\t\tif (cmd_idx >= ARRAY_SIZE(cmd->data)) {\n"
                "\t\t\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\t\t\"Too many ACD levels: %d\\n\", cmd_idx);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tcmd->enable_by_level |= (1 << (i + 1));\n"
                "\t\t\tcmd->data[cmd_idx++] = pwrlevel->acd_level;\n"
                "\t\t}\n"
                "\t\tpwrlevel--;\n"
                "\t}\n",
            ),
            (
                "\tif (!IS_ERR_OR_NULL(gmu->mailbox.channel))\n"
                "\t\tmbox_free_channel(gmu->mailbox.channel);\n"
                "\n"
                "\tadreno_dev->acd_enabled = false;\n"
                "\n"
                "\tif (gmu->fw_image)\n"
                "\t\trelease_firmware(gmu->fw_image);\n"
                "\n"
                "\ta6xx_free_gmu_globals(gmu);\n"
                "\n"
                "\tvfree(gmu->itcm_shadow);\n",
                "\tif (!IS_ERR_OR_NULL(gmu->mailbox.channel)) {\n"
                "\t\tmbox_free_channel(gmu->mailbox.channel);\n"
                "\t\tgmu->mailbox.channel = NULL;\n"
                "\t}\n"
                "\n"
                "\tadreno_dev->acd_enabled = false;\n"
                "\n"
                "\tif (gmu->fw_image) {\n"
                "\t\trelease_firmware(gmu->fw_image);\n"
                "\t\tgmu->fw_image = NULL;\n"
                "\t}\n"
                "\n"
                "\ta6xx_free_gmu_globals(gmu);\n"
                "\n"
                "\tvfree(gmu->itcm_shadow);\n"
                "\tgmu->itcm_shadow = NULL;\n"
                "\n"
                "\tclear_bit(GMU_ENABLED, &device->gmu_core.flags);\n"
                "\tdevice->gmu_core.dev_ops = NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/gpu/msm/adreno_a6xx_gmu_snapshot.c (1 bug, 1 hunk)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a6xx_gmu_snapshot.c",
        "/* COS17_R6_A6XX_GMU_SNAP_FIX */",
        "adreno_a6xx_gmu_snapshot.c guard optional gmu->rscc_virt NULL",
        [
            (
                "\tstruct adreno_device *adreno_dev = ADRENO_DEVICE(device);\n"
                "\tstruct a6xx_gmu_device *gmu = to_a6xx_gmu(adreno_dev);\n"
                "\n"
                "\t/* Figure out how many registers we are going to dump */\n",
                "\tstruct adreno_device *adreno_dev = ADRENO_DEVICE(device);\n"
                "\tstruct a6xx_gmu_device *gmu = to_a6xx_gmu(adreno_dev);\n"
                "\n"
                "\tif (!gmu->rscc_virt) /* COS17_R6_A6XX_GMU_SNAP_FIX */\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* Figure out how many registers we are going to dump */\n",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/gpu/msm/adreno_a6xx_hfi.c (4 bugs, 4 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a6xx_hfi.c",
        "/* COS17_R6_A6XX_HFI_FIX */",
        "adreno_a6xx_hfi.c fix HFI queue TOCTOU/OOB/div0, ack memcpy stack overflow, hfi_stop NULL",
        [
            (
                "\tstruct gmu_memdesc *mem_addr = gmu->hfi.hfi_mem;\n"
                "\tstruct hfi_queue_table *tbl = mem_addr->hostptr;\n"
                "\tstruct hfi_queue_header *hdr = &tbl->qhdr[queue_idx];\n"
                "\tuint32_t *queue;\n"
                "\tuint32_t msg_hdr;\n"
                "\tuint32_t i, read;\n"
                "\tuint32_t size;\n"
                "\tint result = 0;\n"
                "\n"
                "\tif (hdr->status == HFI_QUEUE_STATUS_DISABLED)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (hdr->read_index == hdr->write_index)\n"
                "\t\treturn -ENODATA;\n"
                "\n"
                "\t/* Clear the output data before populating */\n"
                "\tmemset(output, 0, max_size);\n"
                "\n"
                "\tqueue = HOST_QUEUE_START_ADDR(mem_addr, queue_idx);\n"
                "\tmsg_hdr = queue[hdr->read_index];\n"
                "\tsize = MSG_HDR_GET_SIZE(msg_hdr);\n"
                "\n"
                "\tif (size > (max_size >> 2)) {\n"
                "\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\"HFI message too big: hdr:0x%x rd idx=%d\\n\",\n"
                "\t\t\tmsg_hdr, hdr->read_index);\n"
                "\t\tresult = -EMSGSIZE;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tread = hdr->read_index;\n"
                "\n"
                "\tif (read < hdr->queue_size) {\n"
                "\t\tfor (i = 0; i < size && i < (max_size >> 2); i++) {\n"
                "\t\t\toutput[i] = queue[read];\n"
                "\t\t\tread = (read + 1)%hdr->queue_size;\n"
                "\t\t}\n"
                "\t\tresult = size;\n"
                "\t} else {\n"
                "\t\t/* In case FW messed up */\n"
                "\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\"Read index %d greater than queue size %d\\n\",\n"
                "\t\t\thdr->read_index, hdr->queue_size);\n"
                "\t\tresult = -ENODATA;\n"
                "\t}\n"
                "\n"
                "\tif (GMU_VER_MAJOR(gmu->ver.hfi) >= 2)\n"
                "\t\tread = ALIGN(read, SZ_4) % hdr->queue_size;\n"
                "\n"
                "\thdr->read_index = read;\n",
                "\tstruct gmu_memdesc *mem_addr = gmu->hfi.hfi_mem; /* COS17_R6_A6XX_HFI_FIX */\n"
                "\tstruct hfi_queue_table *tbl;\n"
                "\tstruct hfi_queue_header *hdr;\n"
                "\tuint32_t *queue;\n"
                "\tuint32_t msg_hdr;\n"
                "\tuint32_t i, read, write, qsize;\n"
                "\tuint32_t size;\n"
                "\tint result = 0;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(mem_addr) || !mem_addr->hostptr ||\n"
                "\t\tqueue_idx >= HFI_QUEUE_HDR_MAX ||\n"
                "\t\t(HFI_QUEUE_OFFSET(queue_idx) + HFI_QUEUE_SIZE) > mem_addr->size)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttbl = mem_addr->hostptr;\n"
                "\thdr = &tbl->qhdr[queue_idx];\n"
                "\n"
                "\tif (hdr->status == HFI_QUEUE_STATUS_DISABLED)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tqsize = READ_ONCE(hdr->queue_size);\n"
                "\tread = READ_ONCE(hdr->read_index);\n"
                "\twrite = READ_ONCE(hdr->write_index);\n"
                "\n"
                "\tif (read == write)\n"
                "\t\treturn -ENODATA;\n"
                "\n"
                "\tif (!qsize || qsize > (HFI_QUEUE_SIZE >> 2) ||\n"
                "\t\tread >= qsize || write >= qsize) {\n"
                "\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\"Invalid HFI queue[%u] hdr: qsize=%u rd=%u wt=%u\\n\",\n"
                "\t\t\tqueue_idx, qsize, read, write);\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n"
                "\n"
                "\t/* Clear the output data before populating */\n"
                "\tmemset(output, 0, max_size);\n"
                "\n"
                "\tqueue = HOST_QUEUE_START_ADDR(mem_addr, queue_idx);\n"
                "\tmsg_hdr = queue[read];\n"
                "\tsize = MSG_HDR_GET_SIZE(msg_hdr);\n"
                "\n"
                "\tif (size > (max_size >> 2)) {\n"
                "\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\"HFI message too big: hdr:0x%x rd idx=%d\\n\",\n"
                "\t\t\tmsg_hdr, read);\n"
                "\t\tresult = -EMSGSIZE;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < size && i < (max_size >> 2); i++) {\n"
                "\t\toutput[i] = queue[read];\n"
                "\t\tread = (read + 1) % qsize;\n"
                "\t}\n"
                "\tresult = size;\n"
                "\n"
                "\tif (GMU_VER_MAJOR(gmu->ver.hfi) >= 2)\n"
                "\t\tread = ALIGN(read, SZ_4) % qsize;\n"
                "\n"
                "\thdr->read_index = read;\n",
            ),
            (
                "\tstruct a6xx_gmu_device *gmu = to_a6xx_gmu(adreno_dev);\n"
                "\tstruct hfi_queue_table *tbl = gmu->hfi.hfi_mem->hostptr;\n"
                "\tstruct hfi_queue_header *hdr = &tbl->qhdr[queue_idx];\n"
                "\tuint32_t *queue;\n"
                "\tuint32_t i, write, empty_space;\n"
                "\tuint32_t size = MSG_HDR_GET_SIZE(*msg);\n"
                "\tu32 align_size = ALIGN(size, SZ_4);\n"
                "\tuint32_t id = MSG_HDR_GET_ID(*msg);\n"
                "\n"
                "\tif (hdr->status == HFI_QUEUE_STATUS_DISABLED)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tqueue = HOST_QUEUE_START_ADDR(gmu->hfi.hfi_mem, queue_idx);\n"
                "\n"
                "\ttrace_kgsl_hfi_send(id, size, MSG_HDR_GET_SEQNUM(*msg));\n"
                "\n"
                "\tempty_space = (hdr->write_index >= hdr->read_index) ?\n"
                "\t\t\t(hdr->queue_size - (hdr->write_index - hdr->read_index))\n"
                "\t\t\t: (hdr->read_index - hdr->write_index);\n"
                "\n"
                "\tif (empty_space <= align_size)\n"
                "\t\treturn -ENOSPC;\n"
                "\n"
                "\twrite = hdr->write_index;\n"
                "\n"
                "\tfor (i = 0; i < size; i++) {\n"
                "\t\tqueue[write] = msg[i];\n"
                "\t\twrite = (write + 1) % hdr->queue_size;\n"
                "\t}\n"
                "\n"
                "\t/* Cookify any non used data at the end of the write buffer */\n"
                "\tif (GMU_VER_MAJOR(gmu->ver.hfi) >= 2) {\n"
                "\t\tfor (; i < align_size; i++) {\n"
                "\t\t\tqueue[write] = 0xFAFAFAFA;\n"
                "\t\t\twrite = (write + 1) % hdr->queue_size;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\thdr->write_index = write;\n",
                "\tstruct a6xx_gmu_device *gmu = to_a6xx_gmu(adreno_dev);\n"
                "\tstruct gmu_memdesc *mem_addr = gmu->hfi.hfi_mem;\n"
                "\tstruct hfi_queue_table *tbl;\n"
                "\tstruct hfi_queue_header *hdr;\n"
                "\tuint32_t *queue;\n"
                "\tuint32_t i, read, write, qsize, empty_space;\n"
                "\tuint32_t size = MSG_HDR_GET_SIZE(*msg);\n"
                "\tu32 align_size = ALIGN(size, SZ_4);\n"
                "\tuint32_t id = MSG_HDR_GET_ID(*msg);\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(mem_addr) || !mem_addr->hostptr ||\n"
                "\t\tqueue_idx >= HFI_QUEUE_HDR_MAX ||\n"
                "\t\t(HFI_QUEUE_OFFSET(queue_idx) + HFI_QUEUE_SIZE) > mem_addr->size)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttbl = mem_addr->hostptr;\n"
                "\thdr = &tbl->qhdr[queue_idx];\n"
                "\n"
                "\tif (hdr->status == HFI_QUEUE_STATUS_DISABLED)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tqsize = READ_ONCE(hdr->queue_size);\n"
                "\tread = READ_ONCE(hdr->read_index);\n"
                "\twrite = READ_ONCE(hdr->write_index);\n"
                "\n"
                "\tif (!qsize || qsize > (HFI_QUEUE_SIZE >> 2) ||\n"
                "\t\tread >= qsize || write >= qsize) {\n"
                "\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\"Invalid HFI queue[%u] hdr: qsize=%u rd=%u wt=%u\\n\",\n"
                "\t\t\tqueue_idx, qsize, read, write);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tqueue = HOST_QUEUE_START_ADDR(mem_addr, queue_idx);\n"
                "\n"
                "\ttrace_kgsl_hfi_send(id, size, MSG_HDR_GET_SEQNUM(*msg));\n"
                "\n"
                "\tempty_space = (write >= read) ? (qsize - (write - read))\n"
                "\t\t\t: (read - write);\n"
                "\n"
                "\tif (empty_space <= align_size)\n"
                "\t\treturn -ENOSPC;\n"
                "\n"
                "\tfor (i = 0; i < size; i++) {\n"
                "\t\tqueue[write] = msg[i];\n"
                "\t\twrite = (write + 1) % qsize;\n"
                "\t}\n"
                "\n"
                "\t/* Cookify any non used data at the end of the write buffer */\n"
                "\tif (GMU_VER_MAJOR(gmu->ver.hfi) >= 2) {\n"
                "\t\tfor (; i < align_size; i++) {\n"
                "\t\t\tqueue[write] = 0xFAFAFAFA;\n"
                "\t\t\twrite = (write + 1) % qsize;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\thdr->write_index = write;\n",
            ),
            (
                "\tif (HDR_CMP_SEQNUM(ret_cmd->sent_hdr, req_hdr)) {\n"
                "\t\tmemcpy(&ret_cmd->results, ack, MSG_HDR_GET_SIZE(hdr) << 2);\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (HDR_CMP_SEQNUM(ret_cmd->sent_hdr, req_hdr)) {\n"
                "\t\tmemcpy(&ret_cmd->results, ack,\n"
                "\t\t\tmin_t(size_t, MSG_HDR_GET_SIZE(hdr) << 2,\n"
                "\t\t\t\tsizeof(ret_cmd->results)));\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\tstruct gmu_memdesc *mem_addr = gmu->hfi.hfi_mem;\n"
                "\tstruct hfi_queue_table *tbl = mem_addr->hostptr;\n"
                "\tstruct hfi_queue_header *hdr;\n"
                "\tstruct kgsl_device *device = KGSL_DEVICE(adreno_dev);\n"
                "\tunsigned int i;\n"
                "\n"
                "\t/* Flush HFI queues */\n"
                "\tfor (i = 0; i < HFI_QUEUE_MAX; i++) {\n"
                "\t\thdr = &tbl->qhdr[i];\n"
                "\t\tif (hdr->status == HFI_QUEUE_STATUS_DISABLED)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (hdr->read_index != hdr->write_index)\n"
                "\t\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\"HFI queue[%d] is not empty before close: rd=%d,wt=%d\\n\",\n"
                "\t\t\t\ti, hdr->read_index, hdr->write_index);\n"
                "\t}\n",
                "\tstruct gmu_memdesc *mem_addr = gmu->hfi.hfi_mem;\n"
                "\tstruct hfi_queue_table *tbl;\n"
                "\tstruct hfi_queue_header *hdr;\n"
                "\tstruct kgsl_device *device = KGSL_DEVICE(adreno_dev);\n"
                "\tunsigned int i;\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(mem_addr) && mem_addr->hostptr) {\n"
                "\t\ttbl = mem_addr->hostptr;\n"
                "\t\t/* Flush HFI queues */\n"
                "\t\tfor (i = 0; i < HFI_QUEUE_MAX; i++) {\n"
                "\t\t\thdr = &tbl->qhdr[i];\n"
                "\t\t\tif (hdr->status == HFI_QUEUE_STATUS_DISABLED)\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\tif (hdr->read_index != hdr->write_index)\n"
                "\t\t\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\t\"HFI queue[%d] is not empty before close: rd=%d,wt=%d\\n\",\n"
                "\t\t\t\t\ti, hdr->read_index, hdr->write_index);\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/gpu/msm/adreno_a6xx_hwsched.c (3 bugs, 5 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a6xx_hwsched.c",
        "/* COS17_R6_A6XX_HWSCHED_FIX */",
        "adreno_a6xx_hwsched.c fix snapshot RB/preemption NULL/OOB, gpu_boot oob_clear mismatch, bind double gmu_remove",
        [
            (
                "\tstruct kgsl_memdesc *rb = (struct kgsl_memdesc *)priv;\n"
                "\n"
                "\tif (remain < rb->size + sizeof(*header)) {\n",
                "\tstruct kgsl_memdesc *rb = (struct kgsl_memdesc *)priv; /* COS17_R6_A6XX_HWSCHED_FIX */\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(rb) || !rb->hostptr)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (remain < rb->size + sizeof(*header)) {\n",
            ),
            (
                "\tsize_t section_size = sizeof(*section_header) + sizeof(*header) +\n"
                "\t\tA6XX_SNAPSHOT_CP_CTXRECORD_SIZE_IN_BYTES;\n"
                "\n"
                "\tif (snapshot->remain < section_size) {\n",
                "\tsize_t section_size = sizeof(*section_header) + sizeof(*header) +\n"
                "\t\tA6XX_SNAPSHOT_CP_CTXRECORD_SIZE_IN_BYTES;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(md) || !md->hostptr ||\n"
                "\t\toffset > md->size ||\n"
                "\t\t(md->size - offset) < A6XX_SNAPSHOT_CP_CTXRECORD_SIZE_IN_BYTES)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (snapshot->remain < section_size) {\n",
            ),
            (
                "\tif (a6xx_core->ctxt_record_size)\n"
                "\t\tctxt_record_size = a6xx_core->ctxt_record_size;\n"
                "\n"
                "\t/* All preemption records exist as a single mem alloc entry */\n"
                "\tfor (offset = 0; offset < md->size; offset += ctxt_record_size)\n",
                "\tif (IS_ERR_OR_NULL(md) || !md->hostptr)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (a6xx_core->ctxt_record_size)\n"
                "\t\tctxt_record_size = a6xx_core->ctxt_record_size;\n"
                "\n"
                "\t/* All preemption records exist as a single mem alloc entry */\n"
                "\tfor (offset = 0;\n"
                "\t\toffset + A6XX_SNAPSHOT_CP_CTXRECORD_SIZE_IN_BYTES <= md->size;\n"
                "\t\toffset += ctxt_record_size)\n",
            ),
            (
                "\tret = kgsl_mmu_start(device);\n"
                "\tif (ret)\n"
                "\t\tgoto err;\n"
                "\n"
                "\tret = a6xx_gmu_oob_set(device, oob_gpu);\n",
                "\tret = kgsl_mmu_start(device);\n"
                "\tif (ret) {\n"
                "\t\ta6xx_hwsched_gmu_power_off(adreno_dev);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tret = a6xx_gmu_oob_set(device, oob_gpu);\n",
            ),
            (
                "\tret = a6xx_gmu_probe(device, to_platform_device(dev));\n"
                "\tif (ret)\n"
                "\t\tgoto error;\n",
                "\tret = a6xx_gmu_probe(device, to_platform_device(dev));\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/gpu/msm/adreno_a6xx_hwsched_hfi.c (8 bugs, 7 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a6xx_hwsched_hfi.c",
        "/* COS17_R6_A6XX_HWSCHED_HFI_FIX */",
        "adreno_a6xx_hwsched_hfi.c fix add_waiter race, gmu_import wrap/sgt NULL, log OOB, f2h_main deadlock, probe/sysfs races",
        [
            (
                "\tinit_completion(&ack->complete);\n"
                "\twrite_lock_irq(&hfi->msglock);\n"
                "\tlist_add_tail(&ack->node, &hfi->msglist);\n"
                "\twrite_unlock_irq(&hfi->msglock);\n"
                "\n"
                "\tack->sent_hdr = hdr;\n",
                "\tinit_completion(&ack->complete); /* COS17_R6_A6XX_HWSCHED_HFI_FIX */\n"
                "\tack->sent_hdr = hdr;\n"
                "\twrite_lock_irq(&hfi->msglock);\n"
                "\tlist_add_tail(&ack->node, &hfi->msglist);\n"
                "\twrite_unlock_irq(&hfi->msglock);\n",
            ),
            (
                "\tif ((vma->next_va + desc->size) > (vma->start + vma->size)) {\n"
                "\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\"GMU mapping too big. available: %d required: %d\\n\",\n"
                "\t\t\tvma->next_va - vma->start, desc->size);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\t/* Alloc sgt for map and then free it */\n"
                "\tif (gpu_md->pages != NULL)\n"
                "\t\tsgt = kgsl_alloc_sgt_from_pages(gpu_md);\n"
                "\telse\n"
                "\t\tsgt = gpu_md->sgt;\n"
                "\n"
                "\tif (IS_ERR(sgt))\n"
                "\t\treturn -ENOMEM;\n",
                "\tif (((u64)vma->next_va + desc->size) > ((u64)vma->start + vma->size)) {\n"
                "\t\tdev_err(&gmu->pdev->dev,\n"
                "\t\t\t\"GMU mapping too big. available: %d required: %d\\n\",\n"
                "\t\t\tvma->next_va - vma->start, desc->size);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\t/* Alloc sgt for map and then free it */\n"
                "\tif (gpu_md->pages != NULL)\n"
                "\t\tsgt = kgsl_alloc_sgt_from_pages(gpu_md);\n"
                "\telse\n"
                "\t\tsgt = gpu_md->sgt;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(sgt))\n"
                "\t\treturn -ENOMEM;\n",
            ),
            (
                "\tgmu_fault_snapshot(device);\n"
                "\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static void reset_hfi_queues(struct adreno_device *adreno_dev)\n"
                "{\n"
                "\tstruct a6xx_gmu_device *gmu = to_a6xx_gmu(adreno_dev);\n"
                "\tstruct hfi_queue_table *tbl = gmu->hfi.hfi_mem->hostptr;\n"
                "\tu32 i;\n",
                "\tgmu_fault_snapshot(device);\n"
                "\n"
                "\treturn -EINVAL;\n"
                "}\n"
                "\n"
                "static void reset_hfi_queues(struct adreno_device *adreno_dev)\n"
                "{\n"
                "\tstruct a6xx_gmu_device *gmu = to_a6xx_gmu(adreno_dev);\n"
                "\tstruct hfi_queue_table *tbl;\n"
                "\tu32 i;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(gmu->hfi.hfi_mem) || !gmu->hfi.hfi_mem->hostptr)\n"
                "\t\treturn;\n"
                "\n"
                "\ttbl = gmu->hfi.hfi_mem->hostptr;\n",
            ),
            (
                "\tstruct hfi_log_block *cmd = data;\n"
                "\tu32 *log_event = gmu->gmu_log->hostptr;\n"
                "\tu32 start, end;\n"
                "\n"
                "\tstart = cmd->start_index;\n"
                "\tend = cmd->stop_index;\n"
                "\n"
                "\tlog_event += start * 4;\n",
                "\tstruct hfi_log_block *cmd = data;\n"
                "\tu32 *log_event;\n"
                "\tu32 start, end, max_events;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(gmu->gmu_log) || !gmu->gmu_log->hostptr)\n"
                "\t\treturn;\n"
                "\n"
                "\tlog_event = gmu->gmu_log->hostptr;\n"
                "\tmax_events = gmu->gmu_log->size / (4 * sizeof(u32));\n"
                "\tstart = cmd->start_index;\n"
                "\tend = cmd->stop_index;\n"
                "\n"
                "\tif (start > end || end > max_events)\n"
                "\t\treturn;\n"
                "\n"
                "\tlog_event += start * 4;\n",
            ),
            (
                "\t\twait_event_interruptible(hfi->f2h_wq,\n"
                "\t\t\t((!llist_empty(&hfi->f2h_msglist) ||\n"
                "\t\t\t  !llist_empty(&hfi->f2h_secondary_list))\n"
                "\t\t\t && !kthread_should_stop()));\n",
                "\t\twait_event_interruptible(hfi->f2h_wq,\n"
                "\t\t\t!llist_empty(&hfi->f2h_msglist) ||\n"
                "\t\t\t!llist_empty(&hfi->f2h_secondary_list) ||\n"
                "\t\t\tkthread_should_stop());\n",
            ),
            (
                "\tinit_llist_head(&hw_hfi->f2h_msglist);\n"
                "\n"
                "\tinit_waitqueue_head(&hw_hfi->f2h_wq);\n"
                "\n"
                "\thw_hfi->f2h_task = kthread_run(hfi_f2h_main, adreno_dev, \"gmu_f2h\");\n"
                "\n"
                "\tf2h_cache = KMEM_CACHE(f2h_packet, 0);\n"
                "\n"
                "\treturn 0;\n",
                "\tinit_llist_head(&hw_hfi->f2h_msglist);\n"
                "\tinit_llist_head(&hw_hfi->f2h_secondary_list);\n"
                "\n"
                "\tinit_waitqueue_head(&hw_hfi->f2h_wq);\n"
                "\n"
                "\tf2h_cache = KMEM_CACHE(f2h_packet, 0);\n"
                "\tif (!f2h_cache)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\thw_hfi->f2h_task = kthread_run(hfi_f2h_main, adreno_dev, \"gmu_f2h\");\n"
                "\tif (IS_ERR(hw_hfi->f2h_task)) {\n"
                "\t\tint ret = PTR_ERR(hw_hfi->f2h_task);\n"
                "\n"
                "\t\thw_hfi->f2h_task = NULL;\n"
                "\t\tkmem_cache_destroy(f2h_cache);\n"
                "\t\tf2h_cache = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tstruct pending_cmd pending_ack;\n"
                "\tint rc;\n"
                "\n"
                "\tif (device->state != KGSL_STATE_ACTIVE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tCMD_MSG_HDR(cmd, H2F_MSG_GET_VALUE);\n"
                "\n"
                "\tcmd.hdr = MSG_HDR_SET_SEQNUM(cmd.hdr, seqnum);\n"
                "\tcmd.type = HFI_VALUE_PREEMPT_COUNT;\n"
                "\tcmd.subtype = 0;\n"
                "\n"
                "\tadd_waiter(hfi, cmd.hdr, &pending_ack);\n"
                "\n"
                "\trc = a6xx_hfi_cmdq_write(adreno_dev, (u32 *)&cmd);\n"
                "\tif (rc)\n"
                "\t\tgoto done;\n"
                "\n"
                "\trc = wait_ack_completion(adreno_dev, &pending_ack);\n"
                "\tif (rc)\n"
                "\t\tgoto done;\n"
                "\n"
                "\trc = check_ack_failure(adreno_dev, &pending_ack);\n"
                "\n"
                "done:\n"
                "\tdel_waiter(hfi, &pending_ack);\n"
                "\n"
                "\treturn rc ? rc : pending_ack.results[2];\n",
                "\tstruct pending_cmd pending_ack;\n"
                "\tint rc;\n"
                "\n"
                "\tmutex_lock(&device->mutex);\n"
                "\n"
                "\tif (device->state != KGSL_STATE_ACTIVE ||\n"
                "\t\t!test_bit(GMU_PRIV_HFI_STARTED, &gmu->flags)) {\n"
                "\t\tmutex_unlock(&device->mutex);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (WARN_ON(sizeof(cmd) > HFI_MAX_MSG_SIZE)) {\n"
                "\t\tmutex_unlock(&device->mutex);\n"
                "\t\treturn -EMSGSIZE;\n"
                "\t}\n"
                "\tcmd.hdr = CREATE_MSG_HDR(H2F_MSG_GET_VALUE, sizeof(cmd), HFI_MSG_CMD);\n"
                "\n"
                "\tcmd.hdr = MSG_HDR_SET_SEQNUM(cmd.hdr, seqnum);\n"
                "\tcmd.type = HFI_VALUE_PREEMPT_COUNT;\n"
                "\tcmd.subtype = 0;\n"
                "\n"
                "\tadd_waiter(hfi, cmd.hdr, &pending_ack);\n"
                "\n"
                "\trc = a6xx_hfi_cmdq_write(adreno_dev, (u32 *)&cmd);\n"
                "\tif (rc)\n"
                "\t\tgoto done;\n"
                "\n"
                "\trc = wait_ack_completion(adreno_dev, &pending_ack);\n"
                "\tif (rc)\n"
                "\t\tgoto done;\n"
                "\n"
                "\trc = check_ack_failure(adreno_dev, &pending_ack);\n"
                "\n"
                "done:\n"
                "\tdel_waiter(hfi, &pending_ack);\n"
                "\tmutex_unlock(&device->mutex);\n"
                "\n"
                "\treturn rc ? rc : pending_ack.results[2];\n",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/gpu/msm/adreno_a6xx_perfcounter.c (2 bugs, 1 hunk)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a6xx_perfcounter.c",
        "/* COS17_R6_A6XX_PERFCTR_FIX */",
        "adreno_a6xx_perfcounter.c guard GMU_DISPATCH NULL ringbuffer and check perfcounter_update ret",
        [
            (
                "\tif (!(device->state == KGSL_STATE_ACTIVE))\n"
                "\t\treturn a6xx_counter_enable(adreno_dev, group, counter,\n"
                "\t\t\tcountable);\n"
                "\n"
                "\tif (group->flags & ADRENO_PERFCOUNTER_GROUP_RESTORE)\n"
                "\t\ta6xx_perfcounter_update(adreno_dev, reg, false);\n",
                "\tif (device->state != KGSL_STATE_ACTIVE || /* COS17_R6_A6XX_PERFCTR_FIX */\n"
                "\t\ttest_bit(GMU_DISPATCH, &device->gmu_core.flags))\n"
                "\t\treturn a6xx_counter_enable(adreno_dev, group, counter,\n"
                "\t\t\tcountable);\n"
                "\n"
                "\tif (group->flags & ADRENO_PERFCOUNTER_GROUP_RESTORE) {\n"
                "\t\tret = a6xx_perfcounter_update(adreno_dev, reg, false);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/gpu/msm/adreno_a6xx_preempt.c (1 bug, 1 hunk)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a6xx_preempt.c",
        "/* COS17_R6_A6XX_PREEMPT_FIX */",
        "adreno_a6xx_preempt.c transition TRIGGERED->NONE before clearing next_rb on fenced write fail",
        [
            (
                "\t/* Trigger the preemption */\n"
                "\tif (adreno_gmu_fenced_write(adreno_dev, ADRENO_REG_CP_PREEMPT, cntl,\n"
                "\t\t\t\t\tFENCE_STATUS_WRITEDROPPED1_MASK)) {\n"
                "\t\tadreno_dev->next_rb = NULL;\n"
                "\t\tdel_timer(&adreno_dev->preempt.timer);\n"
                "\t\tgoto err;\n"
                "\t}\n",
                "\t/* Trigger the preemption */\n"
                "\tif (adreno_gmu_fenced_write(adreno_dev, ADRENO_REG_CP_PREEMPT, cntl, /* COS17_R6_A6XX_PREEMPT_FIX */\n"
                "\t\t\t\t\tFENCE_STATUS_WRITEDROPPED1_MASK)) {\n"
                "\t\tif (!adreno_move_preempt_state(adreno_dev,\n"
                "\t\t\t\tADRENO_PREEMPT_TRIGGERED, ADRENO_PREEMPT_NONE))\n"
                "\t\t\treturn;\n"
                "\t\tdel_timer(&adreno_dev->preempt.timer);\n"
                "\t\tadreno_dev->next_rb = NULL;\n"
                "\t\tgoto err;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 14. drivers/gpu/msm/adreno_a6xx_rgmu.c (4 bugs, 4 hunks; preserves COS17_RGMU_IOREMAP_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a6xx_rgmu.c",
        "/* COS17_R6_A6XX_RGMU_FIX */",
        "adreno_a6xx_rgmu.c fix oob_clear underflow, disable_clks leak/regulator balance, fw checks, pwrlevel OOB",
        [
            (
                "\tif (req == oob_perfcntr && --rgmu->num_oob_perfcntr)\n"
                "\t\treturn;\n",
                "\tif (req == oob_perfcntr) { /* COS17_R6_A6XX_RGMU_FIX */\n"
                "\t\tif (!rgmu->num_oob_perfcntr)\n"
                "\t\t\treturn;\n"
                "\t\tif (--rgmu->num_oob_perfcntr)\n"
                "\t\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\t/* Check GX GDSC is status */\n"
                "\tif (a6xx_rgmu_gx_is_on(device)) {\n"
                "\n"
                "\t\tif (IS_ERR_OR_NULL(rgmu->gx_gdsc))\n"
                "\t\t\treturn;\n"
                "\n"
                "\t\t/*\n"
                "\t\t * Switch gx gdsc control from RGMU to CPU. Force non-zero\n"
                "\t\t * reference count in clk driver so next disable call will\n"
                "\t\t * turn off the GDSC.\n"
                "\t\t */\n"
                "\t\tret = regulator_enable(rgmu->gx_gdsc);\n"
                "\t\tif (ret)\n"
                "\t\t\tdev_err(&rgmu->pdev->dev,\n"
                "\t\t\t\t\t\"Fail to enable gx gdsc:%d\\n\", ret);\n"
                "\n"
                "\t\tret = regulator_disable(rgmu->gx_gdsc);\n"
                "\t\tif (ret)\n"
                "\t\t\tdev_err(&rgmu->pdev->dev,\n"
                "\t\t\t\t\t\"Fail to disable gx gdsc:%d\\n\", ret);\n"
                "\n"
                "\t\tif (a6xx_rgmu_gx_is_on(device))\n"
                "\t\t\tdev_err(&rgmu->pdev->dev, \"gx is stuck on\\n\");\n"
                "\t}\n",
                "\t/* Check GX GDSC is status */\n"
                "\tif (a6xx_rgmu_gx_is_on(device) && !IS_ERR_OR_NULL(rgmu->gx_gdsc)) {\n"
                "\t\t/*\n"
                "\t\t * Switch gx gdsc control from RGMU to CPU. Force non-zero\n"
                "\t\t * reference count in clk driver so next disable call will\n"
                "\t\t * turn off the GDSC.\n"
                "\t\t */\n"
                "\t\tret = regulator_enable(rgmu->gx_gdsc);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(&rgmu->pdev->dev,\n"
                "\t\t\t\t\t\"Fail to enable gx gdsc:%d\\n\", ret);\n"
                "\t\t} else {\n"
                "\t\t\tret = regulator_disable(rgmu->gx_gdsc);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tdev_err(&rgmu->pdev->dev,\n"
                "\t\t\t\t\t\"Fail to disable gx gdsc:%d\\n\", ret);\n"
                "\t\t}\n"
                "\n"
                "\t\tif (a6xx_rgmu_gx_is_on(device))\n"
                "\t\t\tdev_err(&rgmu->pdev->dev, \"gx is stuck on\\n\");\n"
                "\t}\n",
            ),
            (
                "\tret = request_firmware(&fw, a6xx_core->gmufw_name, &rgmu->pdev->dev);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(&rgmu->pdev->dev, \"request_firmware (%s) failed: %d\\n\",\n"
                "\t\t\t\ta6xx_core->gmufw_name, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\trgmu->fw_hostptr = devm_kmemdup(&rgmu->pdev->dev, fw->data,\n"
                "\t\t\t\t\tfw->size, GFP_KERNEL);\n",
                "\tif (!a6xx_core->gmufw_name)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = request_firmware(&fw, a6xx_core->gmufw_name, &rgmu->pdev->dev);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(&rgmu->pdev->dev, \"request_firmware (%s) failed: %d\\n\",\n"
                "\t\t\t\ta6xx_core->gmufw_name, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tif (fw->size < sizeof(u32)) {\n"
                "\t\trelease_firmware(fw);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trgmu->fw_hostptr = devm_kmemdup(&rgmu->pdev->dev, fw->data,\n"
                "\t\t\t\t\tfw->size, GFP_KERNEL);\n",
            ),
            (
                "\tif (pwrlevel == INVALID_DCVS_IDX)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (pwrlevel == INVALID_DCVS_IDX ||\n"
                "\t\tpwrlevel >= device->pwrctrl.num_pwrlevels)\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 15. drivers/gpu/msm/adreno_a6xx_rpmh.c (4 bugs, 4 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a6xx_rpmh.c",
        "/* COS17_R6_A6XX_RPMH_FIX */",
        "adreno_a6xx_rpmh.c fix cmd_db_read_aux_data ERR_PTR/size, div-by-zero, cnoc_table ERR_PTR kfree and BW table bounds",
        [
            (
                "\tarc->val = cmd_db_read_aux_data(res_id, &len);\n"
                "\n"
                "\t/*\n"
                "\t * cmd_db_read_aux_data() gives us a zero-padded table of\n",
                "\tarc->val = cmd_db_read_aux_data(res_id, &len); /* COS17_R6_A6XX_RPMH_FIX */\n"
                "\tif (IS_ERR_OR_NULL(arc->val) || len < sizeof(*arc->val))\n"
                "\t\treturn IS_ERR(arc->val) ? PTR_ERR(arc->val) : -EINVAL;\n"
                "\n"
                "\t/*\n"
                "\t * cmd_db_read_aux_data() gives us a zero-padded table of\n",
            ),
            (
                "\t\tpeak = ((u64) ib) * bcms[i].width;\n"
                "\t\tdo_div(peak, bcms[i].buswidth);\n"
                "\n"
                "\t\t/* Input bandwidth value is in KBps */\n"
                "\t\tx = avg * 1000ULL;\n"
                "\t\tdo_div(x, bcms[i].unit);\n"
                "\n"
                "\t\t/* Input bandwidth value is in KBps */\n"
                "\t\ty = peak * 1000ULL;\n"
                "\t\tdo_div(y, bcms[i].unit);\n",
                "\t\tif (!bcms[i].buswidth || !bcms[i].unit)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tpeak = ((u64) ib) * bcms[i].width;\n"
                "\t\tdo_div(peak, bcms[i].buswidth);\n"
                "\n"
                "\t\t/* Input bandwidth value is in KBps */\n"
                "\t\tx = avg * 1000ULL;\n"
                "\t\tdo_div(x, bcms[i].unit);\n"
                "\n"
                "\t\t/* Input bandwidth value is in KBps */\n"
                "\t\ty = peak * 1000ULL;\n"
                "\t\tdo_div(y, bcms[i].unit);\n",
            ),
            (
                "\t\tdata = cmd_db_read_aux_data(bcms[i].name, &l);\n"
                "\n"
                "\t\tvotes->addrs[i] = cmd_db_read_addr(bcms[i].name);\n",
                "\t\tl = 0;\n"
                "\t\tdata = cmd_db_read_aux_data(bcms[i].name, &l);\n"
                "\t\tif (IS_ERR_OR_NULL(data) || l < sizeof(*data)) {\n"
                "\t\t\tfree_rpmh_bw_votes(votes);\n"
                "\t\t\treturn IS_ERR(data) ? ERR_CAST(data) : ERR_PTR(-EINVAL);\n"
                "\t\t}\n"
                "\n"
                "\t\tvotes->addrs[i] = cmd_db_read_addr(bcms[i].name);\n",
            ),
            (
                "static void build_bw_table_cmd(struct hfi_bwtable_cmd *cmd,\n"
                "\t\tstruct rpmh_bw_votes *ddr, struct rpmh_bw_votes *cnoc)\n"
                "{\n"
                "\tu32 i, j;\n"
                "\n"
                "\tcmd->bw_level_num = ddr->num_levels;\n"
                "\tcmd->ddr_cmds_num = ddr->num_cmds;\n"
                "\tcmd->ddr_wait_bitmask = ddr->wait_bitmask;\n"
                "\n"
                "\tfor (i = 0; i < ddr->num_cmds; i++)\n"
                "\t\tcmd->ddr_cmd_addrs[i] = ddr->addrs[i];\n"
                "\n"
                "\tfor (i = 0; i < ddr->num_levels; i++)\n"
                "\t\tfor (j = 0; j < ddr->num_cmds; j++)\n"
                "\t\t\tcmd->ddr_cmd_data[i][j] = (u32) ddr->cmds[i][j];\n"
                "\n"
                "\tif (!cnoc)\n"
                "\t\treturn;\n"
                "\n"
                "\tcmd->cnoc_cmds_num = cnoc->num_cmds;\n"
                "\t\tcmd->cnoc_wait_bitmask = cnoc->wait_bitmask;\n"
                "\n"
                "\tfor (i = 0; i < cnoc->num_cmds; i++)\n"
                "\t\tcmd->cnoc_cmd_addrs[i] = cnoc->addrs[i];\n"
                "\n"
                "\tfor (i = 0; i < cnoc->num_levels; i++)\n"
                "\t\tfor (j = 0; j < cnoc->num_cmds; j++)\n"
                "\t\t\tcmd->cnoc_cmd_data[i][j] = (u32) cnoc->cmds[i][j];\n"
                "}\n"
                "\n"
                "static int build_bw_table(struct adreno_device *adreno_dev)\n"
                "{\n"
                "\tstruct a6xx_gmu_device *gmu = to_a6xx_gmu(adreno_dev);\n"
                "\tstruct kgsl_device *device = KGSL_DEVICE(adreno_dev);\n"
                "\tstruct kgsl_pwrctrl *pwr = &device->pwrctrl;\n"
                "\tstruct rpmh_bw_votes *ddr, *cnoc = NULL;\n"
                "\tu32 *cnoc_table;\n"
                "\tu32 count;\n"
                "\n"
                "\tddr = build_rpmh_bw_votes(a660_ddr_bcms, ARRAY_SIZE(a660_ddr_bcms),\n"
                "\t\tpwr->ddr_table, pwr->ddr_table_count);\n"
                "\tif (IS_ERR(ddr))\n"
                "\t\treturn PTR_ERR(ddr);\n"
                "\n"
                "\tcnoc_table = kgsl_bus_get_table(device->pdev, \"qcom,bus-table-cnoc\",\n"
                "\t\t&count);\n"
                "\n"
                "\tif (count > 0)\n"
                "\t\tcnoc = build_rpmh_bw_votes(a660_cnoc_bcms,\n"
                "\t\t\tARRAY_SIZE(a660_cnoc_bcms), cnoc_table, count);\n"
                "\n"
                "\tkfree(cnoc_table);\n"
                "\n"
                "\tif (IS_ERR(cnoc)) {\n"
                "\t\tfree_rpmh_bw_votes(ddr);\n"
                "\t\treturn PTR_ERR(cnoc);\n"
                "\t}\n",
                "static void build_bw_table_cmd(struct hfi_bwtable_cmd *cmd,\n"
                "\t\tstruct rpmh_bw_votes *ddr, struct rpmh_bw_votes *cnoc)\n"
                "{\n"
                "\tu32 i, j;\n"
                "\tu32 ddr_levels = min_t(u32, ddr->num_levels,\n"
                "\t\t\tARRAY_SIZE(cmd->ddr_cmd_data));\n"
                "\tu32 ddr_cmds = min_t(u32, ddr->num_cmds,\n"
                "\t\t\tARRAY_SIZE(cmd->ddr_cmd_addrs));\n"
                "\tu32 cnoc_levels, cnoc_cmds;\n"
                "\n"
                "\tcmd->bw_level_num = ddr_levels;\n"
                "\tcmd->ddr_cmds_num = ddr_cmds;\n"
                "\tcmd->ddr_wait_bitmask = ddr->wait_bitmask;\n"
                "\n"
                "\tfor (i = 0; i < ddr_cmds; i++)\n"
                "\t\tcmd->ddr_cmd_addrs[i] = ddr->addrs[i];\n"
                "\n"
                "\tfor (i = 0; i < ddr_levels; i++)\n"
                "\t\tfor (j = 0; j < ddr_cmds; j++)\n"
                "\t\t\tcmd->ddr_cmd_data[i][j] = (u32) ddr->cmds[i][j];\n"
                "\n"
                "\tif (!cnoc)\n"
                "\t\treturn;\n"
                "\n"
                "\tcnoc_levels = min_t(u32, cnoc->num_levels,\n"
                "\t\t\tARRAY_SIZE(cmd->cnoc_cmd_data));\n"
                "\tcnoc_cmds = min_t(u32, cnoc->num_cmds,\n"
                "\t\t\tARRAY_SIZE(cmd->cnoc_cmd_addrs));\n"
                "\n"
                "\tcmd->cnoc_cmds_num = cnoc_cmds;\n"
                "\tcmd->cnoc_wait_bitmask = cnoc->wait_bitmask;\n"
                "\n"
                "\tfor (i = 0; i < cnoc_cmds; i++)\n"
                "\t\tcmd->cnoc_cmd_addrs[i] = cnoc->addrs[i];\n"
                "\n"
                "\tfor (i = 0; i < cnoc_levels; i++)\n"
                "\t\tfor (j = 0; j < cnoc_cmds; j++)\n"
                "\t\t\tcmd->cnoc_cmd_data[i][j] = (u32) cnoc->cmds[i][j];\n"
                "}\n"
                "\n"
                "static int build_bw_table(struct adreno_device *adreno_dev)\n"
                "{\n"
                "\tstruct a6xx_gmu_device *gmu = to_a6xx_gmu(adreno_dev);\n"
                "\tstruct kgsl_device *device = KGSL_DEVICE(adreno_dev);\n"
                "\tstruct kgsl_pwrctrl *pwr = &device->pwrctrl;\n"
                "\tstruct rpmh_bw_votes *ddr, *cnoc = NULL;\n"
                "\tu32 *cnoc_table;\n"
                "\tint count = 0;\n"
                "\n"
                "\tif (!pwr->ddr_table || pwr->ddr_table_count <= 0 ||\n"
                "\t\tpwr->ddr_table_count > ARRAY_SIZE(gmu->hfi.bw_table.ddr_cmd_data))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tddr = build_rpmh_bw_votes(a660_ddr_bcms, ARRAY_SIZE(a660_ddr_bcms),\n"
                "\t\tpwr->ddr_table, pwr->ddr_table_count);\n"
                "\tif (IS_ERR(ddr))\n"
                "\t\treturn PTR_ERR(ddr);\n"
                "\n"
                "\tcnoc_table = kgsl_bus_get_table(device->pdev, \"qcom,bus-table-cnoc\",\n"
                "\t\t&count);\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(cnoc_table)) {\n"
                "\t\tif (count > 0 &&\n"
                "\t\t\tcount <= ARRAY_SIZE(gmu->hfi.bw_table.cnoc_cmd_data))\n"
                "\t\t\tcnoc = build_rpmh_bw_votes(a660_cnoc_bcms,\n"
                "\t\t\t\tARRAY_SIZE(a660_cnoc_bcms), cnoc_table, count);\n"
                "\t\telse if (count > (int)ARRAY_SIZE(gmu->hfi.bw_table.cnoc_cmd_data))\n"
                "\t\t\tcnoc = ERR_PTR(-EINVAL);\n"
                "\t\tkfree(cnoc_table);\n"
                "\t}\n"
                "\n"
                "\tif (IS_ERR(cnoc)) {\n"
                "\t\tfree_rpmh_bw_votes(ddr);\n"
                "\t\treturn PTR_ERR(cnoc);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 16. drivers/gpu/msm/adreno_a6xx_snapshot.c (5 bugs, 6 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_a6xx_snapshot.c",
        "/* COS17_R6_A6XX_SNAP_FIX */",
        "adreno_a6xx_snapshot.c fix shader byte stride, mempool OOB write, uninit regread val, preempt/crashdump NULL",
        [
            (
                "\t\t\tinfo.offset = a6xx_shader_blocks[i].offset +\n"
                "\t\t\t\t(j * a6xx_shader_blocks[i].sz);\n",
                "\t\t\tinfo.offset = a6xx_shader_blocks[i].offset + /* COS17_R6_A6XX_SNAP_FIX */\n"
                "\t\t\t\t(j * a6xx_shader_blocks[i].sz *\n"
                "\t\t\t\t\tsizeof(unsigned int));\n",
            ),
            (
                "\tif (buf < snapshot->ptr) {\n"
                "\t\tunsigned int *data;\n"
                "\n"
                "\t\t/* Skip over the headers */\n"
                "\t\tbuf += sizeof(struct kgsl_snapshot_section_header) +\n"
                "\t\t\t\tsizeof(struct kgsl_snapshot_indexed_regs);\n"
                "\n"
                "\t\tdata = (unsigned int *)buf + 0x2000;\n"
                "\t\t*data = pool_size;\n"
                "\t}\n",
                "\tif (snapshot->ptr > buf &&\n"
                "\t\t(size_t)(snapshot->ptr - buf) >=\n"
                "\t\t\tsizeof(struct kgsl_snapshot_section_header) +\n"
                "\t\t\tsizeof(struct kgsl_snapshot_indexed_regs) +\n"
                "\t\t\t((0x2000 + 1) * sizeof(unsigned int))) {\n"
                "\t\tunsigned int *data;\n"
                "\n"
                "\t\t/* Skip over the headers */\n"
                "\t\tbuf += sizeof(struct kgsl_snapshot_section_header) +\n"
                "\t\t\t\tsizeof(struct kgsl_snapshot_indexed_regs);\n"
                "\n"
                "\t\tdata = (unsigned int *)buf + 0x2000;\n"
                "\t\t*data = pool_size;\n"
                "\t}\n",
            ),
            (
                "\t\tfor (k = start; k <= end; k++) {\n"
                "\t\t\tunsigned int val;\n"
                "\n"
                "\t\t\tadreno_isense_regread(adreno_dev,\n",
                "\t\tfor (k = start; k <= end; k++) {\n"
                "\t\t\tunsigned int val = 0;\n"
                "\n"
                "\t\t\tadreno_isense_regread(adreno_dev,\n",
            ),
            (
                "\t\tfor (k = start; k <= end; k++) {\n"
                "\t\t\tunsigned int val;\n"
                "\n"
                "\t\t\tadreno_cx_misc_regread(adreno_dev, k, &val);\n",
                "\t\tfor (k = start; k <= end; k++) {\n"
                "\t\t\tunsigned int val = 0;\n"
                "\n"
                "\t\t\tadreno_cx_misc_regread(adreno_dev, k, &val);\n",
            ),
            (
                "\tstruct kgsl_memdesc *memdesc = priv;\n"
                "\tstruct kgsl_snapshot_gpu_object_v2 *header =\n"
                "\t\t(struct kgsl_snapshot_gpu_object_v2 *)buf;\n"
                "\tu8 *ptr = buf + sizeof(*header);\n"
                "\n"
                "\tif (remain < (A6XX_SNAPSHOT_CP_CTXRECORD_SIZE_IN_BYTES +\n",
                "\tstruct kgsl_memdesc *memdesc = priv;\n"
                "\tstruct kgsl_snapshot_gpu_object_v2 *header =\n"
                "\t\t(struct kgsl_snapshot_gpu_object_v2 *)buf;\n"
                "\tu8 *ptr = buf + sizeof(*header);\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(memdesc) || !memdesc->hostptr ||\n"
                "\t\tmemdesc->size < A6XX_SNAPSHOT_CP_CTXRECORD_SIZE_IN_BYTES)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (remain < (A6XX_SNAPSHOT_CP_CTXRECORD_SIZE_IN_BYTES +\n",
            ),
            (
                "\t\tif (!a6xx_is_smmu_stalled(device))\n"
                "\t\t\tmemset(a6xx_crashdump_registers->hostptr, 0xaa,\n"
                "\t\t\t\t\ta6xx_crashdump_registers->size);\n",
                "\t\tif (!a6xx_is_smmu_stalled(device) &&\n"
                "\t\t\t!IS_ERR_OR_NULL(a6xx_crashdump_registers) &&\n"
                "\t\t\ta6xx_crashdump_registers->hostptr)\n"
                "\t\t\tmemset(a6xx_crashdump_registers->hostptr, 0xaa,\n"
                "\t\t\t\t\ta6xx_crashdump_registers->size);\n",
            ),
        ],
    )

    # =========================================================================
    # 17. drivers/gpu/msm/adreno_cp_parser.c (4 bugs, 11 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_cp_parser.c",
        "/* COS17_R6_CP_PARSER_FIX */",
        "adreno_cp_parser.c fix load_state_unit_sizes OOB, set_draw_state OOB, unbounded IB recursion, empty list leak",
        [
            (
                "static int ib_parse_set_draw_state(struct kgsl_device *device,\n"
                "\tunsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tstruct ib_parser_variables *ib_parse_vars);\n"
                "\n"
                "static int ib_parse_type7_set_draw_state(struct kgsl_device *device,\n"
                "\tunsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list);\n",
                "/* COS17_R6_CP_PARSER_FIX */\n"
                "static int ib_parse_set_draw_state(struct kgsl_device *device,\n"
                "\tunsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tstruct ib_parser_variables *ib_parse_vars,\n"
                "\tint ib_level);\n"
                "\n"
                "static int ib_parse_type7_set_draw_state(struct kgsl_device *device,\n"
                "\tunsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tint ib_level);\n",
            ),
            (
                "\tblock = (pkt[1] >> 19) & 0x07;\n"
                "\ttype = pkt[2] & 0x03;\n"
                "\n"
                "\tif (type == 0)\n",
                "\tblock = (pkt[1] >> 19) & 0x07;\n"
                "\tif (block >= ARRAY_SIZE(load_state_unit_sizes))\n"
                "\t\treturn 0;\n"
                "\n"
                "\ttype = pkt[2] & 0x03;\n"
                "\n"
                "\tif (type == 0)\n",
            ),
            (
                "static int ib_parse_draw_indx(struct kgsl_device *device, unsigned int *pkt,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tstruct ib_parser_variables *ib_parse_vars)\n",
                "static int ib_parse_draw_indx(struct kgsl_device *device, unsigned int *pkt,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tstruct ib_parser_variables *ib_parse_vars,\n"
                "\tint ib_level)\n",
            ),
            (
                "\t\tret = adreno_ib_find_objs(device, process,\n"
                "\t\t\tib_parse_vars->set_draw_groups[i].cmd_stream_addr,\n"
                "\t\t\tib_parse_vars->set_draw_groups[i].cmd_stream_dwords,\n"
                "\t\t\t0, SNAPSHOT_GPU_OBJECT_DRAW,\n"
                "\t\t\tib_obj_list, 2);\n",
                "\t\tret = adreno_ib_find_objs(device, process,\n"
                "\t\t\tib_parse_vars->set_draw_groups[i].cmd_stream_addr,\n"
                "\t\t\tib_parse_vars->set_draw_groups[i].cmd_stream_dwords,\n"
                "\t\t\t0, SNAPSHOT_GPU_OBJECT_DRAW,\n"
                "\t\t\tib_obj_list, ib_level + 1);\n",
            ),
            (
                "static int ib_parse_type7(struct kgsl_device *device, unsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tstruct ib_parser_variables *ib_parse_vars)\n"
                "{\n"
                "\tint opcode = cp_type7_opcode(*ptr);\n"
                "\n"
                "\tswitch (opcode) {\n"
                "\tcase CP_SET_DRAW_STATE:\n"
                "\t\treturn ib_parse_type7_set_draw_state(device, ptr, process,\n"
                "\t\t\t\t\tib_obj_list);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "/*\n"
                " * Parse all the type3 opcode packets that may contain important information,\n"
                " * such as additional GPU buffers to grab or a draw initator\n"
                " */\n"
                "\n"
                "static int ib_parse_type3(struct kgsl_device *device, unsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tstruct ib_parser_variables *ib_parse_vars)\n"
                "{\n"
                "\tint opcode = cp_type3_opcode(*ptr);\n"
                "\n"
                "\tswitch (opcode) {\n"
                "\tcase  CP_LOAD_STATE:\n"
                "\t\treturn ib_parse_load_state(ptr, process, ib_obj_list,\n"
                "\t\t\t\t\tib_parse_vars);\n"
                "\tcase CP_SET_BIN_DATA:\n"
                "\t\treturn ib_parse_set_bin_data(ptr, process, ib_obj_list,\n"
                "\t\t\t\t\tib_parse_vars);\n"
                "\tcase CP_MEM_WRITE:\n"
                "\t\treturn ib_parse_mem_write(ptr, process, ib_obj_list,\n"
                "\t\t\t\t\tib_parse_vars);\n"
                "\tcase CP_DRAW_INDX:\n"
                "\tcase CP_DRAW_INDX_OFFSET:\n"
                "\tcase CP_DRAW_INDIRECT:\n"
                "\tcase CP_DRAW_INDX_INDIRECT:\n"
                "\t\treturn ib_parse_draw_indx(device, ptr, process, ib_obj_list,\n"
                "\t\t\t\t\tib_parse_vars);\n"
                "\tcase CP_SET_DRAW_STATE:\n"
                "\t\treturn ib_parse_set_draw_state(device, ptr, process,\n"
                "\t\t\t\t\tib_obj_list, ib_parse_vars);\n"
                "\t}\n",
                "static int ib_parse_type7(struct kgsl_device *device, unsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tstruct ib_parser_variables *ib_parse_vars,\n"
                "\tint ib_level)\n"
                "{\n"
                "\tint opcode = cp_type7_opcode(*ptr);\n"
                "\n"
                "\tswitch (opcode) {\n"
                "\tcase CP_SET_DRAW_STATE:\n"
                "\t\treturn ib_parse_type7_set_draw_state(device, ptr, process,\n"
                "\t\t\t\t\tib_obj_list, ib_level);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "/*\n"
                " * Parse all the type3 opcode packets that may contain important information,\n"
                " * such as additional GPU buffers to grab or a draw initator\n"
                " */\n"
                "\n"
                "static int ib_parse_type3(struct kgsl_device *device, unsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tstruct ib_parser_variables *ib_parse_vars,\n"
                "\tint ib_level)\n"
                "{\n"
                "\tint opcode = cp_type3_opcode(*ptr);\n"
                "\n"
                "\tswitch (opcode) {\n"
                "\tcase  CP_LOAD_STATE:\n"
                "\t\treturn ib_parse_load_state(ptr, process, ib_obj_list,\n"
                "\t\t\t\t\tib_parse_vars);\n"
                "\tcase CP_SET_BIN_DATA:\n"
                "\t\treturn ib_parse_set_bin_data(ptr, process, ib_obj_list,\n"
                "\t\t\t\t\tib_parse_vars);\n"
                "\tcase CP_MEM_WRITE:\n"
                "\t\treturn ib_parse_mem_write(ptr, process, ib_obj_list,\n"
                "\t\t\t\t\tib_parse_vars);\n"
                "\tcase CP_DRAW_INDX:\n"
                "\tcase CP_DRAW_INDX_OFFSET:\n"
                "\tcase CP_DRAW_INDIRECT:\n"
                "\tcase CP_DRAW_INDX_INDIRECT:\n"
                "\t\treturn ib_parse_draw_indx(device, ptr, process, ib_obj_list,\n"
                "\t\t\t\t\tib_parse_vars, ib_level);\n"
                "\tcase CP_SET_DRAW_STATE:\n"
                "\t\treturn ib_parse_set_draw_state(device, ptr, process,\n"
                "\t\t\t\t\tib_obj_list, ib_parse_vars, ib_level);\n"
                "\t}\n",
            ),
            (
                "static int ib_parse_type7_set_draw_state(struct kgsl_device *device,\n"
                "\tunsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list)\n"
                "{\n"
                "\tint size = type7_pkt_size(*ptr);\n"
                "\tint i;\n"
                "\tint grp_id;\n"
                "\tint ret = 0;\n"
                "\tint flags;\n"
                "\tuint64_t cmd_stream_dwords;\n"
                "\tuint64_t cmd_stream_addr;\n"
                "\n"
                "\t/*\n"
                "\t * size is the size of the packet that does not include the DWORD\n"
                "\t * for the packet header, we only want to loop here through the\n"
                "\t * packet parameters from ptr[1] till ptr[size] where ptr[0] is the\n"
                "\t * packet header. In each loop we look at 3 DWORDS hence increment\n"
                "\t * loop counter by 3 always\n"
                "\t */\n"
                "\tfor (i = 1; i <= size; i += 3) {\n"
                "\t\tgrp_id = (ptr[i] & 0x1F000000) >> 24;\n"
                "\t\t/* take action based on flags */\n"
                "\t\tflags = (ptr[i] & 0x000F0000) >> 16;\n"
                "\n"
                "\t\t/*\n"
                "\t\t * dirty flag or no flags both mean we need to load it for\n"
                "\t\t * next draw. No flags is used when the group is activated\n"
                "\t\t * or initialized for the first time in the IB\n"
                "\t\t */\n"
                "\t\tif (flags & 0x1 || !flags) {\n"
                "\t\t\tcmd_stream_dwords = ptr[i] & 0x0000FFFF;\n"
                "\t\t\tcmd_stream_addr = ptr[i + 2];\n"
                "\t\t\tcmd_stream_addr = cmd_stream_addr << 32 | ptr[i + 1];\n"
                "\t\t\tif (cmd_stream_dwords)\n"
                "\t\t\t\tret = adreno_ib_find_objs(device, process,\n"
                "\t\t\t\t\tcmd_stream_addr, cmd_stream_dwords,\n"
                "\t\t\t\t\t0, SNAPSHOT_GPU_OBJECT_DRAW,\n"
                "\t\t\t\t\tib_obj_list, 2);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\t/* load immediate */\n"
                "\t\tif (flags & 0x8) {\n"
                "\t\t\tuint64_t gpuaddr = ptr[i + 2];\n"
                "\n"
                "\t\t\tgpuaddr = gpuaddr << 32 | ptr[i + 1];\n"
                "\t\t\tret = adreno_ib_find_objs(device, process,\n"
                "\t\t\t\tgpuaddr, (ptr[i] & 0x0000FFFF),\n"
                "\t\t\t\t0, SNAPSHOT_GPU_OBJECT_IB,\n"
                "\t\t\t\tib_obj_list, 2);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int ib_parse_set_draw_state(struct kgsl_device *device,\n"
                "\tunsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tstruct ib_parser_variables *ib_parse_vars)\n"
                "{\n"
                "\tint size = type0_pkt_size(*ptr);\n"
                "\tint i;\n"
                "\tint grp_id;\n"
                "\tint ret = 0;\n"
                "\tint flags;\n"
                "\tstruct set_draw_state *group;\n"
                "\n"
                "\t/*\n"
                "\t * size is the size of the packet that does not include the DWORD\n"
                "\t * for the packet header, we only want to loop here through the\n"
                "\t * packet parameters from ptr[1] till ptr[size] where ptr[0] is the\n"
                "\t * packet header. In each loop we look at 2 DWORDS hence increment\n"
                "\t * loop counter by 2 always\n"
                "\t */\n"
                "\tfor (i = 1; i <= size; i += 2) {\n"
                "\t\tgrp_id = (ptr[i] & 0x1F000000) >> 24;\n"
                "\t\t/* take action based on flags */\n"
                "\t\tflags = (ptr[i] & 0x000F0000) >> 16;\n"
                "\t\t/* Disable all groups */\n"
                "\t\tif (flags & 0x4) {\n"
                "\t\t\tint j;\n"
                "\n"
                "\t\t\tfor (j = 0; j < NUM_SET_DRAW_GROUPS; j++) {\n"
                "\t\t\t\tgroup = &(ib_parse_vars->set_draw_groups[j]);\n"
                "\t\t\t\tgroup->cmd_stream_dwords = 0;\n"
                "\t\t\t}\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\t/* disable flag */\n"
                "\t\tif (flags & 0x2) {\n"
                "\t\t\tgroup = &(ib_parse_vars->set_draw_groups[grp_id]);\n"
                "\t\t\tgroup->cmd_stream_dwords = 0;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\t/*\n"
                "\t\t * dirty flag or no flags both mean we need to load it for\n"
                "\t\t * next draw. No flags is used when the group is activated\n"
                "\t\t * or initialized for the first time in the IB\n"
                "\t\t */\n"
                "\t\tif (flags & 0x1 || !flags) {\n"
                "\t\t\tgroup = &(ib_parse_vars->set_draw_groups[grp_id]);\n"
                "\t\t\tgroup->cmd_stream_dwords = ptr[i] & 0x0000FFFF;\n"
                "\t\t\tgroup->cmd_stream_addr =  ptr[i + 1];\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\t/* load immediate */\n"
                "\t\tif (flags & 0x8) {\n"
                "\t\t\tret = adreno_ib_find_objs(device, process,\n"
                "\t\t\t\tptr[i + 1], (ptr[i] & 0x0000FFFF),\n"
                "\t\t\t\t0, SNAPSHOT_GPU_OBJECT_IB,\n"
                "\t\t\t\tib_obj_list, 2);\n",
                "static int ib_parse_type7_set_draw_state(struct kgsl_device *device,\n"
                "\tunsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tint ib_level)\n"
                "{\n"
                "\tint size = type7_pkt_size(*ptr);\n"
                "\tint i;\n"
                "\tint grp_id;\n"
                "\tint ret = 0;\n"
                "\tint flags;\n"
                "\tuint64_t cmd_stream_dwords;\n"
                "\tuint64_t cmd_stream_addr;\n"
                "\n"
                "\t/*\n"
                "\t * size is the size of the packet that does not include the DWORD\n"
                "\t * for the packet header, we only want to loop here through the\n"
                "\t * packet parameters from ptr[1] till ptr[size] where ptr[0] is the\n"
                "\t * packet header. In each loop we look at 3 DWORDS hence increment\n"
                "\t * loop counter by 3 always\n"
                "\t */\n"
                "\tfor (i = 1; i + 2 <= size; i += 3) {\n"
                "\t\tgrp_id = (ptr[i] & 0x1F000000) >> 24;\n"
                "\t\t/* take action based on flags */\n"
                "\t\tflags = (ptr[i] & 0x000F0000) >> 16;\n"
                "\n"
                "\t\t/*\n"
                "\t\t * dirty flag or no flags both mean we need to load it for\n"
                "\t\t * next draw. No flags is used when the group is activated\n"
                "\t\t * or initialized for the first time in the IB\n"
                "\t\t */\n"
                "\t\tif (flags & 0x1 || !flags) {\n"
                "\t\t\tcmd_stream_dwords = ptr[i] & 0x0000FFFF;\n"
                "\t\t\tcmd_stream_addr = ptr[i + 2];\n"
                "\t\t\tcmd_stream_addr = cmd_stream_addr << 32 | ptr[i + 1];\n"
                "\t\t\tif (cmd_stream_dwords)\n"
                "\t\t\t\tret = adreno_ib_find_objs(device, process,\n"
                "\t\t\t\t\tcmd_stream_addr, cmd_stream_dwords,\n"
                "\t\t\t\t\t0, SNAPSHOT_GPU_OBJECT_DRAW,\n"
                "\t\t\t\t\tib_obj_list, ib_level + 1);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\t/* load immediate */\n"
                "\t\tif (flags & 0x8) {\n"
                "\t\t\tuint64_t gpuaddr = ptr[i + 2];\n"
                "\n"
                "\t\t\tgpuaddr = gpuaddr << 32 | ptr[i + 1];\n"
                "\t\t\tret = adreno_ib_find_objs(device, process,\n"
                "\t\t\t\tgpuaddr, (ptr[i] & 0x0000FFFF),\n"
                "\t\t\t\t0, SNAPSHOT_GPU_OBJECT_IB,\n"
                "\t\t\t\tib_obj_list, ib_level + 1);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int ib_parse_set_draw_state(struct kgsl_device *device,\n"
                "\tunsigned int *ptr,\n"
                "\tstruct kgsl_process_private *process,\n"
                "\tstruct adreno_ib_object_list *ib_obj_list,\n"
                "\tstruct ib_parser_variables *ib_parse_vars,\n"
                "\tint ib_level)\n"
                "{\n"
                "\tint size = type0_pkt_size(*ptr);\n"
                "\tint i;\n"
                "\tint grp_id;\n"
                "\tint ret = 0;\n"
                "\tint flags;\n"
                "\tstruct set_draw_state *group;\n"
                "\n"
                "\t/*\n"
                "\t * size is the size of the packet that does not include the DWORD\n"
                "\t * for the packet header, we only want to loop here through the\n"
                "\t * packet parameters from ptr[1] till ptr[size] where ptr[0] is the\n"
                "\t * packet header. In each loop we look at 2 DWORDS hence increment\n"
                "\t * loop counter by 2 always\n"
                "\t */\n"
                "\tfor (i = 1; i + 1 <= size; i += 2) {\n"
                "\t\tgrp_id = (ptr[i] & 0x1F000000) >> 24;\n"
                "\t\t/* take action based on flags */\n"
                "\t\tflags = (ptr[i] & 0x000F0000) >> 16;\n"
                "\t\t/* Disable all groups */\n"
                "\t\tif (flags & 0x4) {\n"
                "\t\t\tint j;\n"
                "\n"
                "\t\t\tfor (j = 0; j < NUM_SET_DRAW_GROUPS; j++) {\n"
                "\t\t\t\tgroup = &(ib_parse_vars->set_draw_groups[j]);\n"
                "\t\t\t\tgroup->cmd_stream_dwords = 0;\n"
                "\t\t\t}\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\t/* disable flag */\n"
                "\t\tif (flags & 0x2) {\n"
                "\t\t\tgroup = &(ib_parse_vars->set_draw_groups[grp_id]);\n"
                "\t\t\tgroup->cmd_stream_dwords = 0;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\t/*\n"
                "\t\t * dirty flag or no flags both mean we need to load it for\n"
                "\t\t * next draw. No flags is used when the group is activated\n"
                "\t\t * or initialized for the first time in the IB\n"
                "\t\t */\n"
                "\t\tif (flags & 0x1 || !flags) {\n"
                "\t\t\tgroup = &(ib_parse_vars->set_draw_groups[grp_id]);\n"
                "\t\t\tgroup->cmd_stream_dwords = ptr[i] & 0x0000FFFF;\n"
                "\t\t\tgroup->cmd_stream_addr =  ptr[i + 1];\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\t/* load immediate */\n"
                "\t\tif (flags & 0x8) {\n"
                "\t\t\tret = adreno_ib_find_objs(device, process,\n"
                "\t\t\t\tptr[i + 1], (ptr[i] & 0x0000FFFF),\n"
                "\t\t\t\t0, SNAPSHOT_GPU_OBJECT_IB,\n"
                "\t\t\t\tib_obj_list, ib_level + 1);\n",
            ),
            (
                "\tif (ib_level == 2)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (ib_level >= 2)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tstruct adreno_device *adreno_dev = ADRENO_DEVICE(device);\n"
                "\n"
                "\t/* check that this IB is not already on list */\n",
                "\tstruct adreno_device *adreno_dev = ADRENO_DEVICE(device);\n"
                "\n"
                "\tif (ib_level > 3 || dwords > (U64_MAX >> 2))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* check that this IB is not already on list */\n",
            ),
            (
                "\t\t\t\tret = ib_parse_type3(device, &src[i], process,\n"
                "\t\t\t\t\t\tib_obj_list,\n"
                "\t\t\t\t\t\t&ib_parse_vars);\n",
                "\t\t\t\tret = ib_parse_type3(device, &src[i], process,\n"
                "\t\t\t\t\t\tib_obj_list,\n"
                "\t\t\t\t\t\t&ib_parse_vars, ib_level);\n",
            ),
            (
                "\t\t\t\tret = ib_parse_type7(device, &src[i], process,\n"
                "\t\t\t\t\t\tib_obj_list,\n"
                "\t\t\t\t\t\t&ib_parse_vars);\n",
                "\t\t\t\tret = ib_parse_type7(device, &src[i], process,\n"
                "\t\t\t\t\t\tib_obj_list,\n"
                "\t\t\t\t\t\t&ib_parse_vars, ib_level);\n",
            ),
            (
                "\t/* Even if there was an error return the remaining objects found */\n"
                "\tif (ib_obj_list->num_objs)\n"
                "\t\t*out_ib_obj_list = ib_obj_list;\n"
                "\n"
                "\treturn ret;\n",
                "\t/* Even if there was an error return the remaining objects found */\n"
                "\tif (ib_obj_list->num_objs)\n"
                "\t\t*out_ib_obj_list = ib_obj_list;\n"
                "\telse\n"
                "\t\tadreno_ib_destroy_obj_list(ib_obj_list);\n"
                "\n"
                "\treturn ret;\n",
            ),
        ],
    )

    # =========================================================================
    # 18. drivers/gpu/msm/adreno_dispatch.c (6 bugs, 13 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_dispatch.c",
        "/* COS17_R6_ADRENO_DISPATCH_FIX */",
        "adreno_dispatch.c fix context queue race/overflow, mid-loop UAF rollback, 64-bit fault base, close/init/inflight fixes",
        [
            (
                "\tif (kgsl_context_invalid(&drawctxt->base))\n"
                "\t\tret = 1;\n",
                "\tif (kgsl_context_invalid(&drawctxt->base) || /* COS17_R6_ADRENO_DISPATCH_FIX */\n"
                "\t\tkgsl_context_detached(&drawctxt->base))\n"
                "\t\tret = 1;\n",
            ),
            (
                "\t/* This function can be called in an atomic context */\n"
                "\tjob = kmem_cache_alloc(jobs_cache, GFP_ATOMIC);\n",
                "\tif (!jobs_cache) {\n"
                "\t\tkgsl_context_put(&drawctxt->base);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\t/* This function can be called in an atomic context */\n"
                "\tjob = kmem_cache_alloc(jobs_cache, GFP_ATOMIC);\n",
            ),
            (
                "\tif ((drawctxt->queued + count) > (_context_drawqueue_size - 1)) {\n"
                "\t\ttrace_adreno_drawctxt_sleep(drawctxt);\n"
                "\t\tspin_unlock(&drawctxt->lock);\n"
                "\n"
                "\t\tret = wait_event_interruptible_timeout(drawctxt->wq,\n"
                "\t\t\t_check_context_queue(drawctxt, count),\n"
                "\t\t\tmsecs_to_jiffies(_context_queue_wait));\n"
                "\n"
                "\t\tspin_lock(&drawctxt->lock);\n"
                "\t\ttrace_adreno_drawctxt_wake(drawctxt);\n"
                "\n"
                "\t\t/*\n"
                "\t\t * Account for the possibility that the context got invalidated\n"
                "\t\t * while we were sleeping\n"
                "\t\t */\n"
                "\t\tif (ret > 0)\n"
                "\t\t\tret = _check_context_state(&drawctxt->base);\n"
                "\t\telse if (ret == 0)\n"
                "\t\t\tret = -ETIMEDOUT;\n"
                "\t}\n",
                "\twhile ((drawctxt->queued + count) > (_context_drawqueue_size - 1)) {\n"
                "\t\ttrace_adreno_drawctxt_sleep(drawctxt);\n"
                "\t\tspin_unlock(&drawctxt->lock);\n"
                "\n"
                "\t\tret = wait_event_interruptible_timeout(drawctxt->wq,\n"
                "\t\t\t_check_context_queue(drawctxt, count),\n"
                "\t\t\tmsecs_to_jiffies(_context_queue_wait));\n"
                "\n"
                "\t\tspin_lock(&drawctxt->lock);\n"
                "\t\ttrace_adreno_drawctxt_wake(drawctxt);\n"
                "\n"
                "\t\t/*\n"
                "\t\t * Account for the possibility that the context got invalidated\n"
                "\t\t * while we were sleeping\n"
                "\t\t */\n"
                "\t\tif (ret > 0)\n"
                "\t\t\tret = _check_context_state(&drawctxt->base);\n"
                "\t\telse if (ret == 0)\n"
                "\t\t\tret = -ETIMEDOUT;\n"
                "\n"
                "\t\tif (ret)\n"
                "\t\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\tint ret;\n"
                "\tunsigned int i, user_ts;\n",
                "\tint ret;\n"
                "\tunsigned int i, user_ts;\n"
                "\tunsigned int old_tail, old_queued, old_ts, old_queued_ts;\n",
            ),
            (
                "\tjob = kmem_cache_alloc(jobs_cache, GFP_KERNEL);\n",
                "\tif (!jobs_cache)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tjob = kmem_cache_alloc(jobs_cache, GFP_KERNEL);\n",
            ),
            (
                "\tfor (i = 0; i < count; i++) {\n"
                "\n"
                "\t\tswitch (drawobj[i]->type) {\n"
                "\t\tcase MARKEROBJ_TYPE:\n"
                "\t\t\tret = drawctxt_queue_markerobj(adreno_dev, drawctxt,\n"
                "\t\t\t\tdrawobj[i], timestamp, user_ts);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tspin_unlock(&drawctxt->lock);\n"
                "\t\t\t\tkmem_cache_free(jobs_cache, job);\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (ret == 1)\n"
                "\t\t\t\tgoto done;\n"
                "\t\t\telse if (ret)\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\tbreak;\n"
                "\t\tcase CMDOBJ_TYPE:\n"
                "\t\t\tret = drawctxt_queue_cmdobj(adreno_dev, drawctxt,\n"
                "\t\t\t\tdrawobj[i], timestamp, user_ts);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tspin_unlock(&drawctxt->lock);\n"
                "\t\t\t\tkmem_cache_free(jobs_cache, job);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tcase SYNCOBJ_TYPE:\n"
                "\t\t\tdrawctxt_queue_syncobj(drawctxt, drawobj[i], timestamp);\n"
                "\t\t\tbreak;\n"
                "\t\tcase TIMELINEOBJ_TYPE:\n"
                "\t\t\tret = drawctxt_queue_auxobj(adreno_dev,\n"
                "\t\t\t\tdrawctxt, drawobj[i], timestamp, user_ts);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tspin_unlock(&drawctxt->lock);\n"
                "\t\t\t\tkmem_cache_free(jobs_cache, job);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tdefault:\n"
                "\t\t\tspin_unlock(&drawctxt->lock);\n"
                "\t\t\tkmem_cache_free(jobs_cache, job);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t}\n",
                "\told_tail = drawctxt->drawqueue_tail;\n"
                "\told_queued = drawctxt->queued;\n"
                "\told_ts = drawctxt->timestamp;\n"
                "\told_queued_ts = drawctxt->queued_timestamp;\n"
                "\n"
                "\tfor (i = 0; i < count; i++) {\n"
                "\n"
                "\t\tswitch (drawobj[i]->type) {\n"
                "\t\tcase MARKEROBJ_TYPE:\n"
                "\t\t\tret = drawctxt_queue_markerobj(adreno_dev, drawctxt,\n"
                "\t\t\t\tdrawobj[i], timestamp, user_ts);\n"
                "\t\t\tif (ret == 1) {\n"
                "\t\t\t\tspin_unlock(&drawctxt->lock);\n"
                "\t\t\t\tkmem_cache_free(jobs_cache, job);\n"
                "\t\t\t\tgoto done;\n"
                "\t\t\t}\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto err_rollback;\n"
                "\t\t\tbreak;\n"
                "\t\tcase CMDOBJ_TYPE:\n"
                "\t\t\tret = drawctxt_queue_cmdobj(adreno_dev, drawctxt,\n"
                "\t\t\t\tdrawobj[i], timestamp, user_ts);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto err_rollback;\n"
                "\t\t\tbreak;\n"
                "\t\tcase SYNCOBJ_TYPE:\n"
                "\t\t\tdrawctxt_queue_syncobj(drawctxt, drawobj[i], timestamp);\n"
                "\t\t\tbreak;\n"
                "\t\tcase TIMELINEOBJ_TYPE:\n"
                "\t\t\tret = drawctxt_queue_auxobj(adreno_dev,\n"
                "\t\t\t\tdrawctxt, drawobj[i], timestamp, user_ts);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto err_rollback;\n"
                "\t\t\tbreak;\n"
                "\t\tdefault:\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err_rollback;\n"
                "\t\t}\n"
                "\n"
                "\t}\n",
            ),
            (
                "\tif (test_and_clear_bit(ADRENO_CONTEXT_FAULT, &context->priv))\n"
                "\t\treturn -EPROTO;\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\tif (test_and_clear_bit(ADRENO_CONTEXT_FAULT, &context->priv))\n"
                "\t\treturn -EPROTO;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_rollback:\n"
                "\tdrawctxt->drawqueue_tail = old_tail;\n"
                "\tdrawctxt->queued = old_queued;\n"
                "\tdrawctxt->timestamp = old_ts;\n"
                "\tdrawctxt->queued_timestamp = old_queued_ts;\n"
                "\tspin_unlock(&drawctxt->lock);\n"
                "\tkmem_cache_free(jobs_cache, job);\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "static void process_cmdobj_fault(struct kgsl_device *device,\n"
                "\t\tstruct kgsl_drawobj_cmd **replay, int count,\n"
                "\t\tunsigned int base,\n"
                "\t\tint fault)\n",
                "static void process_cmdobj_fault(struct kgsl_device *device,\n"
                "\t\tstruct kgsl_drawobj_cmd **replay, int count,\n"
                "\t\tuint64_t base,\n"
                "\t\tint fault)\n",
            ),
            (
                "static void recover_dispatch_q(struct kgsl_device *device,\n"
                "\t\tstruct adreno_dispatcher_drawqueue *dispatch_q,\n"
                "\t\tint fault,\n"
                "\t\tunsigned int base)\n",
                "static void recover_dispatch_q(struct kgsl_device *device,\n"
                "\t\tstruct adreno_dispatcher_drawqueue *dispatch_q,\n"
                "\t\tint fault,\n"
                "\t\tuint64_t base)\n",
            ),
            (
                "\tstruct kgsl_device *device = KGSL_DEVICE(adreno_dev);\n"
                "\n"
                "\tmutex_lock(&dispatcher->mutex);\n",
                "\tstruct kgsl_device *device = KGSL_DEVICE(adreno_dev);\n"
                "\n"
                "\tif (!test_and_clear_bit(ADRENO_DISPATCHER_INIT, &dispatcher->priv))\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&dispatcher->mutex);\n",
            ),
            (
                "\tkmem_cache_destroy(jobs_cache);\n"
                "\n"
                "\tsysfs_remove_files(&device->dev->kobj, _preempt_attr_list);\n",
                "\tkmem_cache_destroy(jobs_cache);\n"
                "\tjobs_cache = NULL;\n"
                "\n"
                "\tsysfs_remove_files(&device->dev->kobj, _preempt_attr_list);\n",
            ),
            (
                "static DISPATCHER_UINT_ATTR(inflight, 0644, ADRENO_DISPATCH_DRAWQUEUE_SIZE,\n"
                "\t_dispatcher_q_inflight_hi);\n"
                "\n"
                "static DISPATCHER_UINT_ATTR(inflight_low_latency, 0644,\n"
                "\tADRENO_DISPATCH_DRAWQUEUE_SIZE, _dispatcher_q_inflight_lo);\n",
                "static DISPATCHER_UINT_ATTR(inflight, 0644,\n"
                "\tADRENO_DISPATCH_DRAWQUEUE_SIZE - 1, _dispatcher_q_inflight_hi);\n"
                "\n"
                "static DISPATCHER_UINT_ATTR(inflight_low_latency, 0644,\n"
                "\tADRENO_DISPATCH_DRAWQUEUE_SIZE - 1, _dispatcher_q_inflight_lo);\n",
            ),
            (
                "\tret = kobject_init_and_add(&dispatcher->kobj, &ktype_dispatcher,\n"
                "\t\t&device->dev->kobj, \"dispatch\");\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tWARN_ON(sysfs_create_files(&device->dev->kobj, _preempt_attr_list));\n"
                "\n"
                "\tmutex_init(&dispatcher->mutex);\n"
                "\n"
                "\ttimer_setup(&dispatcher->timer, adreno_dispatcher_timer, 0);\n"
                "\n"
                "\ttimer_setup(&dispatcher->fault_timer, adreno_dispatcher_fault_timer, 0);\n"
                "\n"
                "\tkthread_init_work(&dispatcher->work, adreno_dispatcher_work);\n"
                "\n"
                "\tinit_completion(&dispatcher->idle_gate);\n"
                "\tcomplete_all(&dispatcher->idle_gate);\n"
                "\n"
                "\tjobs_cache = KMEM_CACHE(adreno_dispatch_job, 0);\n",
                "\tret = kobject_init_and_add(&dispatcher->kobj, &ktype_dispatcher,\n"
                "\t\t&device->dev->kobj, \"dispatch\");\n"
                "\tif (ret) {\n"
                "\t\tkobject_put(&dispatcher->kobj);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tWARN_ON(sysfs_create_files(&device->dev->kobj, _preempt_attr_list));\n"
                "\n"
                "\tmutex_init(&dispatcher->mutex);\n"
                "\n"
                "\ttimer_setup(&dispatcher->timer, adreno_dispatcher_timer, 0);\n"
                "\n"
                "\ttimer_setup(&dispatcher->fault_timer, adreno_dispatcher_fault_timer, 0);\n"
                "\n"
                "\tkthread_init_work(&dispatcher->work, adreno_dispatcher_work);\n"
                "\n"
                "\tinit_completion(&dispatcher->idle_gate);\n"
                "\tcomplete_all(&dispatcher->idle_gate);\n"
                "\n"
                "\tjobs_cache = KMEM_CACHE(adreno_dispatch_job, 0);\n"
                "\tif (!jobs_cache) {\n"
                "\t\tsysfs_remove_files(&device->dev->kobj, _preempt_attr_list);\n"
                "\t\tkobject_put(&dispatcher->kobj);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 19. drivers/gpu/msm/adreno_hwsched.c (5 bugs, 10 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno_hwsched.c",
        "/* COS17_R6_ADRENO_HWSCHED_FIX */",
        "adreno_hwsched.c fix inverted _check_context_queue, queue loop overflow, mid-loop UAF rollback, retire leak, cache NULLs",
        [
            (
                "\tif (kgsl_context_invalid(&drawctxt->base))\n"
                "\t\tret = false;\n",
                "\tif (kgsl_context_invalid(&drawctxt->base) || /* COS17_R6_ADRENO_HWSCHED_FIX */\n"
                "\t\tkgsl_context_detached(&drawctxt->base))\n"
                "\t\tret = true;\n",
            ),
            (
                "\tjob = kmem_cache_alloc(jobs_cache, GFP_ATOMIC);\n",
                "\tif (!jobs_cache) {\n"
                "\t\tkgsl_context_put(&drawctxt->base);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tjob = kmem_cache_alloc(jobs_cache, GFP_ATOMIC);\n",
            ),
            (
                "\tobj = kmem_cache_alloc(obj_cache, GFP_KERNEL);\n",
                "\tif (!obj_cache)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tobj = kmem_cache_alloc(obj_cache, GFP_KERNEL);\n",
            ),
            (
                "\tif ((drawctxt->queued + count) > (_context_drawqueue_size - 1)) {\n"
                "\t\ttrace_adreno_drawctxt_sleep(drawctxt);\n"
                "\t\tspin_unlock(&drawctxt->lock);\n"
                "\n"
                "\t\tret = wait_event_interruptible_timeout(drawctxt->wq,\n"
                "\t\t\t_check_context_queue(drawctxt, count),\n"
                "\t\t\tmsecs_to_jiffies(_context_queue_wait));\n"
                "\n"
                "\t\tspin_lock(&drawctxt->lock);\n"
                "\t\ttrace_adreno_drawctxt_wake(drawctxt);\n"
                "\n"
                "\t\t/*\n"
                "\t\t * Account for the possibility that the context got invalidated\n"
                "\t\t * while we were sleeping\n"
                "\t\t */\n"
                "\t\tif (ret > 0)\n"
                "\t\t\tret = _check_context_state(&drawctxt->base);\n"
                "\t\telse if (ret == 0)\n"
                "\t\t\tret = -ETIMEDOUT;\n"
                "\t}\n",
                "\twhile ((drawctxt->queued + count) > (_context_drawqueue_size - 1)) {\n"
                "\t\ttrace_adreno_drawctxt_sleep(drawctxt);\n"
                "\t\tspin_unlock(&drawctxt->lock);\n"
                "\n"
                "\t\tret = wait_event_interruptible_timeout(drawctxt->wq,\n"
                "\t\t\t_check_context_queue(drawctxt, count),\n"
                "\t\t\tmsecs_to_jiffies(_context_queue_wait));\n"
                "\n"
                "\t\tspin_lock(&drawctxt->lock);\n"
                "\t\ttrace_adreno_drawctxt_wake(drawctxt);\n"
                "\n"
                "\t\t/*\n"
                "\t\t * Account for the possibility that the context got invalidated\n"
                "\t\t * while we were sleeping\n"
                "\t\t */\n"
                "\t\tif (ret > 0)\n"
                "\t\t\tret = _check_context_state(&drawctxt->base);\n"
                "\t\telse if (ret == 0)\n"
                "\t\t\tret = -ETIMEDOUT;\n"
                "\n"
                "\t\tif (ret)\n"
                "\t\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\tint ret;\n"
                "\tunsigned int i, user_ts;\n",
                "\tint ret;\n"
                "\tunsigned int i, user_ts;\n"
                "\tunsigned int old_tail, old_queued, old_ts, old_queued_ts;\n",
            ),
            (
                "\tjob = kmem_cache_alloc(jobs_cache, GFP_KERNEL);\n",
                "\tif (!jobs_cache)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tjob = kmem_cache_alloc(jobs_cache, GFP_KERNEL);\n",
            ),
            (
                "\tfor (i = 0; i < count; i++) {\n"
                "\n"
                "\t\tswitch (drawobj[i]->type) {\n"
                "\t\tcase MARKEROBJ_TYPE:\n"
                "\t\t\tret = _queue_markerobj(adreno_dev, drawctxt,\n"
                "\t\t\t\t\tCMDOBJ(drawobj[i]),\n"
                "\t\t\t\t\ttimestamp, user_ts);\n"
                "\t\t\tif (ret == 1) {\n"
                "\t\t\t\tspin_unlock(&drawctxt->lock);\n"
                "\t\t\t\tkmem_cache_free(jobs_cache, job);\n"
                "\t\t\t\treturn 0;\n"
                "\t\t\t} else if (ret) {\n"
                "\t\t\t\tspin_unlock(&drawctxt->lock);\n"
                "\t\t\t\tkmem_cache_free(jobs_cache, job);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tcase CMDOBJ_TYPE:\n"
                "\t\t\tret = _queue_cmdobj(adreno_dev, drawctxt,\n"
                "\t\t\t\t\t\tCMDOBJ(drawobj[i]),\n"
                "\t\t\t\t\t\ttimestamp, user_ts);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tspin_unlock(&drawctxt->lock);\n"
                "\t\t\t\tkmem_cache_free(jobs_cache, job);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tcase SYNCOBJ_TYPE:\n"
                "\t\t\t_queue_syncobj(drawctxt, SYNCOBJ(drawobj[i]),\n"
                "\t\t\t\t\t\ttimestamp);\n"
                "\t\t\tbreak;\n"
                "\t\tdefault:\n"
                "\t\t\tspin_unlock(&drawctxt->lock);\n"
                "\t\t\tkmem_cache_free(jobs_cache, job);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t}\n",
                "\told_tail = drawctxt->drawqueue_tail;\n"
                "\told_queued = drawctxt->queued;\n"
                "\told_ts = drawctxt->timestamp;\n"
                "\told_queued_ts = drawctxt->queued_timestamp;\n"
                "\n"
                "\tfor (i = 0; i < count; i++) {\n"
                "\n"
                "\t\tswitch (drawobj[i]->type) {\n"
                "\t\tcase MARKEROBJ_TYPE:\n"
                "\t\t\tret = _queue_markerobj(adreno_dev, drawctxt,\n"
                "\t\t\t\t\tCMDOBJ(drawobj[i]),\n"
                "\t\t\t\t\ttimestamp, user_ts);\n"
                "\t\t\tif (ret == 1) {\n"
                "\t\t\t\tspin_unlock(&drawctxt->lock);\n"
                "\t\t\t\tkmem_cache_free(jobs_cache, job);\n"
                "\t\t\t\treturn 0;\n"
                "\t\t\t} else if (ret)\n"
                "\t\t\t\tgoto err_rollback;\n"
                "\t\t\tbreak;\n"
                "\t\tcase CMDOBJ_TYPE:\n"
                "\t\t\tret = _queue_cmdobj(adreno_dev, drawctxt,\n"
                "\t\t\t\t\t\tCMDOBJ(drawobj[i]),\n"
                "\t\t\t\t\t\ttimestamp, user_ts);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto err_rollback;\n"
                "\t\t\tbreak;\n"
                "\t\tcase SYNCOBJ_TYPE:\n"
                "\t\t\t_queue_syncobj(drawctxt, SYNCOBJ(drawobj[i]),\n"
                "\t\t\t\t\t\ttimestamp);\n"
                "\t\t\tbreak;\n"
                "\t\tdefault:\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err_rollback;\n"
                "\t\t}\n"
                "\n"
                "\t}\n",
            ),
            (
                "\t} else\n"
                "\t\tkmem_cache_free(jobs_cache, job);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\t} else\n"
                "\t\tkmem_cache_free(jobs_cache, job);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_rollback:\n"
                "\tdrawctxt->drawqueue_tail = old_tail;\n"
                "\tdrawctxt->queued = old_queued;\n"
                "\tdrawctxt->timestamp = old_ts;\n"
                "\tdrawctxt->queued_timestamp = old_queued_ts;\n"
                "\tspin_unlock(&drawctxt->lock);\n"
                "\tkmem_cache_free(jobs_cache, job);\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "\t\t\tif (profile_buffer == NULL)\n"
                "\t\t\t\treturn;\n"
                "\n"
                "\t\t\tkgsl_memdesc_unmap(&entry->memdesc);\n",
                "\t\t\tif (profile_buffer != NULL)\n"
                "\t\t\t\tkgsl_memdesc_unmap(&entry->memdesc);\n",
            ),
            (
                "\tkmem_cache_destroy(jobs_cache);\n"
                "\tkmem_cache_destroy(obj_cache);\n",
                "\tkmem_cache_destroy(jobs_cache);\n"
                "\tjobs_cache = NULL;\n"
                "\tkmem_cache_destroy(obj_cache);\n"
                "\tobj_cache = NULL;\n",
            ),
        ],
    )
