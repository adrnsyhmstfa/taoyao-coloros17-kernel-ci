"""Round 5 Wave 4: Deep semantic audit fixes for drivers/iommu/, drivers/dma-buf/, drivers/dma/, and drivers/misc/ (34/34 compiled .o audited)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 5 Wave 4 IOMMU/DMA-BUF/DMA/Misc(QSEECOM) fixes (20 files modified, 14 .o clean)."""
    # =========================================================================
    # 1. drivers/iommu/arm-smmu.c (preserves COS17_ARM_SMMU_DT_FMT_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/arm-smmu.c",
        "/* COS17_R5_ARM_SMMU_FIX */",
        "arm-smmu.c fix size_t errno return, uninit size, init unwind/UAF, device_link UAF, add_master unwind, handoff OOB, power leaks",
        [
            (
                "\tmutex_lock(&smmu->idr_mutex);\n"
                "\tidr_remove(&smmu->asid_idr, cfg->asid);\n"
                "\tmutex_unlock(&smmu->idr_mutex);\n"
                "}\n",
                "\tmutex_lock(&smmu->idr_mutex); /* COS17_R5_ARM_SMMU_FIX */\n"
                "\tidr_remove(&smmu->asid_idr, cfg->asid);\n"
                "\tmutex_unlock(&smmu->idr_mutex);\n"
                "\tcfg->asid = INVALID_ASID;\n"
                "}\n",
            ),
            (
                "\tarm_smmu_secure_domain_lock(smmu_domain);\n"
                "\tret = arm_smmu_assign_table(smmu_domain);\n"
                "\tif (ret == -EPROBE_DEFER) {\n"
                "\t\tarm_smmu_secure_domain_unlock(smmu_domain);\n"
                "\t\tgoto out_clear_smmu;\n"
                "\t}\n"
                "\tarm_smmu_secure_domain_unlock(smmu_domain);\n"
                "\n"
                "\t/* Update the domain's page sizes to reflect the page table format */\n"
                "\tdomain->pgsize_bitmap = ttbr0_pgtbl_info->pgtbl_cfg.pgsize_bitmap;\n"
                "\tdomain->geometry.aperture_end = (1UL << ias) - 1;\n"
                "\tret = arm_smmu_adjust_domain_geometry(dev, domain);\n"
                "\tif (ret)\n"
                "\t\tgoto out_logger;\n"
                "\tdomain->geometry.force_aperture = true;\n"
                "\n"
                "\tif (domain->type == IOMMU_DOMAIN_DMA) {\n"
                "\t\tret = arm_smmu_get_dma_cookie(dev, smmu_domain);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto out_logger;\n"
                "\t}\n"
                "\n"
                "\t/* Assign an asid */\n"
                "\tret = arm_smmu_init_asid(domain, smmu);\n"
                "\tif (ret)\n"
                "\t\tgoto out_logger;\n"
                "\n"
                "\tret = arm_smmu_setup_context_bank(smmu_domain, smmu, dev);\n"
                "\tif (ret)\n"
                "\t\tgoto out_logger;\n"
                "\n"
                "\tstrlcpy(smmu_domain->domain.name, dev_name(dev),\n"
                "\t\tsizeof(smmu_domain->domain.name));\n"
                "\tmutex_unlock(&smmu_domain->init_mutex);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "out_logger:\n",
                "\tarm_smmu_secure_domain_lock(smmu_domain);\n"
                "\tret = arm_smmu_assign_table(smmu_domain);\n"
                "\tif (ret == -EPROBE_DEFER) {\n"
                "\t\tarm_smmu_secure_domain_unlock(smmu_domain);\n"
                "\t\tgoto out_logger;\n"
                "\t}\n"
                "\tarm_smmu_secure_domain_unlock(smmu_domain);\n"
                "\n"
                "\t/* Update the domain's page sizes to reflect the page table format */\n"
                "\tdomain->pgsize_bitmap = ttbr0_pgtbl_info->pgtbl_cfg.pgsize_bitmap;\n"
                "\tdomain->geometry.aperture_end = (1UL << ias) - 1;\n"
                "\tret = arm_smmu_adjust_domain_geometry(dev, domain);\n"
                "\tif (ret)\n"
                "\t\tgoto out_logger;\n"
                "\tdomain->geometry.force_aperture = true;\n"
                "\n"
                "\tif (domain->type == IOMMU_DOMAIN_DMA) {\n"
                "\t\tret = arm_smmu_get_dma_cookie(dev, smmu_domain);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto out_logger;\n"
                "\t}\n"
                "\n"
                "\t/* Assign an asid */\n"
                "\tret = arm_smmu_init_asid(domain, smmu);\n"
                "\tif (ret)\n"
                "\t\tgoto out_put_cookie;\n"
                "\n"
                "\tret = arm_smmu_setup_context_bank(smmu_domain, smmu, dev);\n"
                "\tif (ret)\n"
                "\t\tgoto out_put_cookie;\n"
                "\n"
                "\tstrlcpy(smmu_domain->domain.name, dev_name(dev),\n"
                "\t\tsizeof(smmu_domain->domain.name));\n"
                "\tmutex_unlock(&smmu_domain->init_mutex);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "out_put_cookie:\n"
                "\tif (domain->type == IOMMU_DOMAIN_DMA) {\n"
                "\t\tif (test_bit(DOMAIN_ATTR_FAST, smmu_domain->attributes) &&\n"
                "\t\t    IS_ENABLED(CONFIG_IOMMU_IO_PGTABLE_FAST))\n"
                "\t\t\tfast_smmu_put_dma_cookie(domain);\n"
                "\t\telse if (!test_bit(DOMAIN_ATTR_S1_BYPASS,\n"
                "\t\t\t\t   smmu_domain->attributes))\n"
                "\t\t\tiommu_put_dma_cookie(domain);\n"
                "\t}\n"
                "out_logger:\n",
            ),
            (
                "\tif (dynamic) {\n"
                "\t\tarm_smmu_free_asid(domain);\n"
                "\t\tfree_io_pgtable_ops(smmu_domain->pgtbl_ops[1]);\n"
                "\t\tfree_io_pgtable_ops(smmu_domain->pgtbl_ops[0]);\n"
                "\t\tarm_smmu_power_off(smmu, smmu->pwr);\n",
                "\tif (dynamic) {\n"
                "\t\tarm_smmu_free_asid(domain);\n"
                "\t\tfree_io_pgtable_ops(smmu_domain->pgtbl_ops[1]);\n"
                "\t\tfree_io_pgtable_ops(smmu_domain->pgtbl_ops[0]);\n"
                "\t\tsmmu_domain->pgtbl_ops[1] = NULL;\n"
                "\t\tsmmu_domain->pgtbl_ops[0] = NULL;\n"
                "\t\tarm_smmu_power_off(smmu, smmu->pwr);\n",
            ),
            (
                "\tfree_io_pgtable_ops(smmu_domain->pgtbl_ops[1]);\n"
                "\tfree_io_pgtable_ops(smmu_domain->pgtbl_ops[0]);\n"
                "\tarm_smmu_secure_domain_lock(smmu_domain);\n",
                "\tfree_io_pgtable_ops(smmu_domain->pgtbl_ops[1]);\n"
                "\tfree_io_pgtable_ops(smmu_domain->pgtbl_ops[0]);\n"
                "\tsmmu_domain->pgtbl_ops[1] = NULL;\n"
                "\tsmmu_domain->pgtbl_ops[0] = NULL;\n"
                "\tarm_smmu_secure_domain_lock(smmu_domain);\n",
            ),
            (
                "\tmutex_lock(&smmu->stream_map_mutex);\n"
                "\tfor_each_cfg_sme(fwspec, i, idx) {\n"
                "\t\tif (s2cr[idx].attach_count++ > 0)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\ts2cr[idx].type = type;\n"
                "\t\ts2cr[idx].privcfg = S2CR_PRIVCFG_DEFAULT;\n"
                "\t\ts2cr[idx].cbndx = cbndx;\n"
                "\t\tif (arm_smmu_write_sme(smmu, idx)) {\n"
                "\t\t\tmutex_unlock(&smmu->stream_map_mutex);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&smmu->stream_map_mutex);\n",
                "\tmutex_lock(&smmu->stream_map_mutex);\n"
                "\tfor_each_cfg_sme(fwspec, i, idx) {\n"
                "\t\tif (s2cr[idx].attach_count++ > 0)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\ts2cr[idx].type = type;\n"
                "\t\ts2cr[idx].privcfg = S2CR_PRIVCFG_DEFAULT;\n"
                "\t\ts2cr[idx].cbndx = cbndx;\n"
                "\t\tif (arm_smmu_write_sme(smmu, idx)) {\n"
                "\t\t\twhile (i >= 0) {\n"
                "\t\t\t\tidx = fwspec_smendx(fwspec, i);\n"
                "\t\t\t\tif (--s2cr[idx].attach_count == 0) {\n"
                "\t\t\t\t\tarm_smmu_gr0_write(smmu,\n"
                "\t\t\t\t\t\tARM_SMMU_GR0_SMR(idx), 0);\n"
                "\t\t\t\t\tarm_smmu_gr0_write(smmu,\n"
                "\t\t\t\t\t\tARM_SMMU_GR0_S2CR(idx), 0);\n"
                "\t\t\t\t}\n"
                "\t\t\t\ti--;\n"
                "\t\t\t}\n"
                "\t\t\tmutex_unlock(&smmu->stream_map_mutex);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&smmu->stream_map_mutex);\n",
            ),
            (
                "\tif (atomic_domain)\n"
                "\t\tarm_smmu_power_on_atomic(smmu->pwr);\n"
                "\telse\n"
                "\t\tarm_smmu_power_on(smmu->pwr);\n"
                "\n"
                "\tarm_smmu_domain_remove_master(smmu_domain, fwspec);\n"
                "\tarm_smmu_power_off(smmu, smmu->pwr);\n",
                "\tif (atomic_domain) {\n"
                "\t\tif (arm_smmu_power_on_atomic(smmu->pwr)) {\n"
                "\t\t\tarm_smmu_power_off_slow(smmu->pwr);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t} else if (arm_smmu_power_on(smmu->pwr)) {\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tarm_smmu_domain_remove_master(smmu_domain, fwspec);\n"
                "\tarm_smmu_power_off(smmu, smmu->pwr);\n",
            ),
            (
                "\tlist_for_each_entry(pte_info, &smmu_domain->pte_info_list, entry) {\n"
                "\t\tret = hyp_assign_phys(virt_to_phys(pte_info->virt_addr),\n"
                "\t\t\t\t      PAGE_SIZE, &source_vmid, 1,\n"
                "\t\t\t\t      dest_vmids, dest_perms, 2);\n"
                "\n"
                "\t\tif (ret == -EPROBE_DEFER)\n"
                "\t\t\treturn ret;\n"
                "\n"
                "\t\tif (WARN_ON(ret))\n"
                "\t\t\tbreak;\n"
                "\t}\n",
                "\tlist_for_each_entry_safe(pte_info, temp, &smmu_domain->pte_info_list,\n"
                "\t\t\t\t entry) {\n"
                "\t\tret = hyp_assign_phys(virt_to_phys(pte_info->virt_addr),\n"
                "\t\t\t\t      PAGE_SIZE, &source_vmid, 1,\n"
                "\t\t\t\t      dest_vmids, dest_perms, 2);\n"
                "\n"
                "\t\tif (ret == -EPROBE_DEFER)\n"
                "\t\t\treturn ret;\n"
                "\n"
                "\t\tlist_del(&pte_info->entry);\n"
                "\t\tkfree(pte_info);\n"
                "\n"
                "\t\tif (WARN_ON(ret))\n"
                "\t\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\tlist_for_each_entry(pte_info, &smmu_domain->unassign_list, entry) {\n"
                "\t\tret = hyp_assign_phys(virt_to_phys(pte_info->virt_addr),\n"
                "\t\t\t\t      PAGE_SIZE, source_vmlist, 2,\n"
                "\t\t\t\t      &dest_vmids, &dest_perms, 1);\n"
                "\n"
                "\t\tif (ret == -EPROBE_DEFER)\n"
                "\t\t\treturn;\n"
                "\n"
                "\t\tif (WARN_ON(ret))\n"
                "\t\t\tbreak;\n"
                "\t\tfree_pages((unsigned long)pte_info->virt_addr,\n"
                "\t\t\t   get_order(pte_info->size));\n"
                "\t}\n",
                "\tlist_for_each_entry_safe(pte_info, temp, &smmu_domain->unassign_list,\n"
                "\t\t\t\t entry) {\n"
                "\t\tret = hyp_assign_phys(virt_to_phys(pte_info->virt_addr),\n"
                "\t\t\t\t      PAGE_SIZE, source_vmlist, 2,\n"
                "\t\t\t\t      &dest_vmids, &dest_perms, 1);\n"
                "\n"
                "\t\tif (ret == -EPROBE_DEFER)\n"
                "\t\t\treturn;\n"
                "\n"
                "\t\tif (WARN_ON(ret))\n"
                "\t\t\tbreak;\n"
                "\t\tfree_pages((unsigned long)pte_info->virt_addr,\n"
                "\t\t\t   get_order(pte_info->size));\n"
                "\t\tlist_del(&pte_info->entry);\n"
                "\t\tkfree(pte_info);\n"
                "\t}\n",
            ),
            (
                "\tiova = arm_smmu_mask_iova(smmu_domain, iova);\n"
                "\tret = arm_smmu_domain_power_on(domain, smmu_domain->smmu);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n",
                "\tiova = arm_smmu_mask_iova(smmu_domain, iova);\n"
                "\tif (arm_smmu_domain_power_on(domain, smmu_domain->smmu))\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tint ret;\n"
                "\tsize_t size, batch_size, size_to_unmap = 0;\n"
                "\tunsigned long flags;\n",
                "\tint ret;\n"
                "\tsize_t size = 0, batch_size, size_to_unmap = 0;\n"
                "\tunsigned long flags;\n",
            ),
            (
                "\tiova = arm_smmu_mask_iova(smmu_domain, iova);\n"
                "\n"
                "\tif (!IS_ENABLED(CONFIG_ARM_SMMU_SKIP_MAP_POWER_ON)) {\n"
                "\t\tret = arm_smmu_domain_power_on(domain, smmu_domain->smmu);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n",
                "\tiova = arm_smmu_mask_iova(smmu_domain, iova);\n"
                "\n"
                "\tif (!IS_ENABLED(CONFIG_ARM_SMMU_SKIP_MAP_POWER_ON)) {\n"
                "\t\tret = arm_smmu_domain_power_on(domain, smmu_domain->smmu);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "static void arm_smmu_remove_device(struct device *dev)\n"
                "{\n"
                "\tstruct iommu_fwspec *fwspec = dev_iommu_fwspec_get(dev);\n"
                "\tstruct arm_smmu_device *smmu;\n"
                "\tstruct device_link *link;\n"
                "\tint ret;\n",
                "static void arm_smmu_remove_device(struct device *dev)\n"
                "{\n"
                "\tstruct iommu_fwspec *fwspec = dev_iommu_fwspec_get(dev);\n"
                "\tstruct arm_smmu_device *smmu;\n"
                "\tint ret;\n",
            ),
            (
                "\t/* Remove the device link between dev and the smmu if any */\n"
                "\tlist_for_each_entry(link, &smmu->dev->links.consumers, s_node) {\n"
                "\t\tif (link->consumer == dev)\n"
                "\t\t\tdevice_link_del(link);\n"
                "\t}\n",
                "\t/* Remove the device link between dev and the smmu if any */\n"
                "\tdevice_link_remove(dev, smmu->dev);\n",
            ),
            (
                "\tfor (i = 0; i < smmu->num_mapping_groups; i++) {\n"
                "\t\traw_smr = arm_smmu_gr0_read(smmu, ARM_SMMU_GR0_SMR(i));\n",
                "\tif (!smmu->smrs)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (i = 0; i < smmu->num_mapping_groups; i++) {\n"
                "\t\traw_smr = arm_smmu_gr0_read(smmu, ARM_SMMU_GR0_SMR(i));\n",
            ),
            (
                "\t\tif (s2cr.type != S2CR_TYPE_TRANS)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tsmmu->smrs[i] = smr;\n"
                "\t\tsmmu->s2crs[i] = s2cr;\n"
                "\t\tbitmap_set(smmu->context_map, s2cr.cbndx, 1);\n",
                "\t\tif (s2cr.type != S2CR_TYPE_TRANS ||\n"
                "\t\t    s2cr.cbndx >= smmu->num_context_banks)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tsmmu->smrs[i] = smr;\n"
                "\t\tsmmu->s2crs[i] = s2cr;\n"
                "\t\tbitmap_set(smmu->context_map, s2cr.cbndx, 1);\n",
            ),
            (
                "\tif (smmu->version == ARM_SMMU_V2) {\n"
                "\t\tif (smmu->num_context_banks > smmu->num_context_irqs) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\t\"found %d context interrupt(s) but have %d context banks. assuming %d context interrupts.\\n\",\n"
                "\t\t\t\tsmmu->num_context_irqs, smmu->num_context_banks,\n"
                "\t\t\t\tsmmu->num_context_banks);\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\t}\n",
                "\tif (smmu->version == ARM_SMMU_V2) {\n"
                "\t\tif (smmu->num_context_banks > smmu->num_context_irqs) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\t\"found %d context interrupt(s) but have %d context banks. assuming %d context interrupts.\\n\",\n"
                "\t\t\t\tsmmu->num_context_irqs, smmu->num_context_banks,\n"
                "\t\t\t\tsmmu->num_context_banks);\n"
                "\t\t\terr = -ENODEV;\n"
                "\t\t\tgoto out_power_off;\n"
                "\t\t}\n",
            ),
            (
                "\terr = iommu_device_register(&smmu->iommu);\n"
                "\n"
                "\tif (err) {\n"
                "\t\tdev_err(dev, \"Failed to register iommu\\n\");\n"
                "\t\treturn err;\n"
                "\t}\n",
                "\terr = iommu_device_register(&smmu->iommu);\n"
                "\n"
                "\tif (err) {\n"
                "\t\tdev_err(dev, \"Failed to register iommu\\n\");\n"
                "\t\tgoto out_power_off;\n"
                "\t}\n",
            ),
            (
                "\tret = arm_smmu_power_on(smmu->pwr);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tarm_smmu_device_reset(smmu);\n",
                "\tret = arm_smmu_power_on(smmu->pwr);\n"
                "\tif (ret) {\n"
                "\t\tclk_bulk_disable(smmu->num_clks, smmu->clks);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tarm_smmu_device_reset(smmu);\n",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/iommu/arm-smmu-qcom.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/arm-smmu-qcom.c",
        "/* COS17_R5_ARM_SMMU_QCOM_FIX */",
        "arm-smmu-qcom.c fix capture_reg_lock power leaks, TBU defer UAF/dup-IRQ, init_cb NULL deref, and sel==0 underflow",
        [
            (
                "\tif (!mutex_trylock(&capture_reg_lock)) {\n"
                "\t\tdev_warn_ratelimited(smmu->dev,\n"
                "\t\t\t\"capture bus regs in use, not dumping it.\\n\");\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tarm_smmu_debug_get_capture_snapshot(tbu_base, snapshot);\n",
                "\tif (!mutex_trylock(&capture_reg_lock)) { /* COS17_R5_ARM_SMMU_QCOM_FIX */\n"
                "\t\tdev_warn_ratelimited(smmu->dev,\n"
                "\t\t\t\"capture bus regs in use, not dumping it.\\n\");\n"
                "\t\tarm_smmu_power_off(tbu->smmu, tbu->pwr);\n"
                "\t\tarm_smmu_power_off(smmu, smmu->pwr);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tarm_smmu_debug_get_capture_snapshot(tbu_base, snapshot);\n",
            ),
            (
                "\tif (sel > 4) {\n"
                "\t\tgoto invalid_format;\n"
                "\t} else if (sel == 4) {\n"
                "\t\tif (kstrtou64(comma1 + 1, 0, &val))\n"
                "\t\t\tgoto invalid_format;\n"
                "\t\tgoto program_capturebus;\n"
                "\t}\n"
                "\n"
                "\tcomma2 = strnchr(comma1 + 1, count, ',');\n",
                "\tif (sel == 0 || sel > 4) {\n"
                "\t\tgoto invalid_format;\n"
                "\t} else if (sel == 4) {\n"
                "\t\tif (kstrtou64(comma1 + 1, 0, &val))\n"
                "\t\t\tgoto invalid_format;\n"
                "\t\tgoto program_capturebus;\n"
                "\t}\n"
                "\n"
                "\tcomma2 = strnchr(comma1 + 1, count - (comma1 + 1 - buf), ',');\n",
            ),
            (
                "\tif (!mutex_trylock(&capture_reg_lock)) {\n"
                "\t\tdev_warn_ratelimited(smmu->dev,\n"
                "\t\t\t\"capture bus regs in use, not configuring it.\\n\");\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tif (sel == 4)\n",
                "\tif (!mutex_trylock(&capture_reg_lock)) {\n"
                "\t\tdev_warn_ratelimited(smmu->dev,\n"
                "\t\t\t\"capture bus regs in use, not configuring it.\\n\");\n"
                "\t\tarm_smmu_power_off(tbu->smmu, tbu->pwr);\n"
                "\t\tarm_smmu_power_off(smmu, smmu->pwr);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tif (sel == 4)\n",
            ),
            (
                "\tif (!mutex_trylock(&capture_reg_lock)) {\n"
                "\t\tdev_warn_ratelimited(smmu->dev,\n"
                "\t\t\t\"capture bus regs in use, not configuring it.\\n\");\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tarm_smmu_debug_get_mask_and_match(tbu_base,\n",
                "\tif (!mutex_trylock(&capture_reg_lock)) {\n"
                "\t\tdev_warn_ratelimited(smmu->dev,\n"
                "\t\t\t\"capture bus regs in use, not configuring it.\\n\");\n"
                "\t\tarm_smmu_power_off(tbu->smmu, tbu->pwr);\n"
                "\t\tarm_smmu_power_off(smmu, smmu->pwr);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tarm_smmu_debug_get_mask_and_match(tbu_base,\n",
            ),
            (
                "\tif (!mutex_trylock(&capture_reg_lock)) {\n"
                "\t\tdev_warn_ratelimited(smmu->dev,\n"
                "\t\t\t\"capture bus regs in use, not dumping it.\\n\");\n"
                "\t\treturn IRQ_NONE;\n"
                "\t}\n",
                "\tif (!mutex_trylock(&capture_reg_lock)) {\n"
                "\t\tdev_warn_ratelimited(smmu->dev,\n"
                "\t\t\t\"capture bus regs in use, not dumping it.\\n\");\n"
                "\t\tarm_smmu_power_off(tbu->smmu, tbu->pwr);\n"
                "\t\tarm_smmu_power_off(smmu, smmu->pwr);\n"
                "\t\treturn IRQ_NONE;\n"
                "\t}\n",
            ),
            (
                "\tstruct qsmmuv500_group_iommudata *iommudata =\n"
                "\t\tto_qsmmuv500_group_iommudata(dev->iommu_group);\n"
                "\tint idx = smmu_domain->cfg.cbndx;\n"
                "\tconst struct iommu_flush_ops *tlb;\n"
                "\n"
                "\tif (!iommudata->has_actlr)\n"
                "\t\treturn;\n",
                "\tstruct qsmmuv500_group_iommudata *iommudata =\n"
                "\t\tdev->iommu_group ?\n"
                "\t\tto_qsmmuv500_group_iommudata(dev->iommu_group) : NULL;\n"
                "\tint idx = smmu_domain->cfg.cbndx;\n"
                "\tconst struct iommu_flush_ops *tlb;\n"
                "\n"
                "\tif (!iommudata || !iommudata->has_actlr)\n"
                "\t\treturn;\n",
            ),
            (
                "\ttbu = dev_get_drvdata(dev);\n"
                "\n"
                "\tINIT_LIST_HEAD(&tbu->list);\n"
                "\ttbu->smmu = &data->smmu;\n"
                "\tlist_add(&tbu->list, &data->tbus);\n"
                "\n"
                "\twhile ((res = platform_get_resource(pdev, IORESOURCE_IRQ, num_irqs)))\n"
                "\t\tnum_irqs++;\n"
                "\n"
                "\ttbu->irqs = devm_kzalloc(dev, sizeof(*tbu->irqs) * num_irqs,\n"
                "\t\t\t\t  GFP_KERNEL);\n"
                "\tif (!tbu->irqs)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tfor (i = 0; i < num_irqs; ++i) {\n"
                "\t\tint irq = platform_get_irq(pdev, i);\n"
                "\n"
                "\t\tif (irq < 0) {\n"
                "\t\t\tdev_err(dev, \"failed to get irq index %d\\n\", i);\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\t}\n"
                "\t\ttbu->irqs[i] = irq;\n"
                "\n"
                "\t\terr = devm_request_threaded_irq(tbu->dev, tbu->irqs[i],\n"
                "\t\t\t\t\tNULL, arm_smmu_debug_capture_bus_match,\n"
                "\t\t\t\t\tIRQF_ONESHOT | IRQF_SHARED,\n"
                "\t\t\t\t\t\"capture bus\", tbu);\n"
                "\t\tif (err) {\n"
                "\t\t\tdev_err(dev, \"failed to request capture bus irq%d (%u)\\n\",\n"
                "\t\t\t\ti, tbu->irqs[i]);\n"
                "\t\t\treturn err;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tqsmmuv500_tbu_testbus_init(tbu);\n",
                "\ttbu = dev_get_drvdata(dev);\n"
                "\tif (!tbu)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tINIT_LIST_HEAD(&tbu->list);\n"
                "\ttbu->smmu = &data->smmu;\n"
                "\n"
                "\twhile ((res = platform_get_resource(pdev, IORESOURCE_IRQ, num_irqs)))\n"
                "\t\tnum_irqs++;\n"
                "\n"
                "\tif (num_irqs) {\n"
                "\t\ttbu->irqs = devm_kzalloc(data->smmu.dev,\n"
                "\t\t\t\t\t sizeof(*tbu->irqs) * num_irqs,\n"
                "\t\t\t\t\t GFP_KERNEL);\n"
                "\t\tif (!tbu->irqs) {\n"
                "\t\t\ttbu->smmu = NULL;\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < num_irqs; ++i) {\n"
                "\t\tint irq = platform_get_irq(pdev, i);\n"
                "\n"
                "\t\tif (irq < 0) {\n"
                "\t\t\tdev_err(dev, \"failed to get irq index %d\\n\", i);\n"
                "\t\t\ttbu->smmu = NULL;\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\t}\n"
                "\t\ttbu->irqs[i] = irq;\n"
                "\n"
                "\t\terr = devm_request_threaded_irq(data->smmu.dev, tbu->irqs[i],\n"
                "\t\t\t\t\tNULL, arm_smmu_debug_capture_bus_match,\n"
                "\t\t\t\t\tIRQF_ONESHOT | IRQF_SHARED,\n"
                "\t\t\t\t\t\"capture bus\", tbu);\n"
                "\t\tif (err) {\n"
                "\t\t\tdev_err(dev, \"failed to request capture bus irq%d (%u)\\n\",\n"
                "\t\t\t\ti, tbu->irqs[i]);\n"
                "\t\t\ttbu->smmu = NULL;\n"
                "\t\t\treturn err;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tlist_add(&tbu->list, &data->tbus);\n"
                "\tqsmmuv500_tbu_testbus_init(tbu);\n",
            ),
            (
                "\t/* Attempt to register child devices */\n"
                "\tret = device_for_each_child(dev, data, qsmmuv500_tbu_register);\n"
                "\tif (ret)\n"
                "\t\treturn ERR_PTR(-EPROBE_DEFER);\n",
                "\t/* Attempt to register child devices */\n"
                "\tret = device_for_each_child(dev, data, qsmmuv500_tbu_register);\n"
                "\tif (ret) {\n"
                "\t\tstruct qsmmuv500_tbu_device *tbu, *tmp;\n"
                "\n"
                "\t\tlist_for_each_entry_safe(tbu, tmp, &data->tbus, list) {\n"
                "\t\t\tlist_del_init(&tbu->list);\n"
                "\t\t\ttbu->smmu = NULL;\n"
                "\t\t}\n"
                "\t\treturn ERR_PTR(-EPROBE_DEFER);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/iommu/dma-mapping-fast.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/dma-mapping-fast.c",
        "/* COS17_R5_DMA_MAPPING_FAST_FIX */",
        "dma-mapping-fast.c fix len vs size IOVA leak, unsync free_iova, sg_miter_stop atomic leak, phys==0 deref, 32-bit array_size overflow, map_sg err",
        [
            (
                "fail_free_iova:\n"
                "\t__fast_smmu_free_iova(mapping, iova, size);\n"
                "fail:\n",
                "fail_free_iova: /* COS17_R5_DMA_MAPPING_FAST_FIX */\n"
                "\t__fast_smmu_free_iova(mapping, iova, len);\n"
                "fail:\n",
            ),
            (
                "\tif (!skip_sync && !is_coherent) {\n"
                "\t\tphys_addr_t phys;\n"
                "\n"
                "\t\tphys = av8l_fast_iova_to_phys_public(mapping->pgtbl_ops, iova);\n"
                "\t\tWARN_ON(!phys);\n"
                "\n"
                "\t\t__fast_dma_page_dev_to_cpu(phys_to_page(phys), offset,\n"
                "\t\t\t\t\t\tsize, dir);\n"
                "\t}\n",
                "\tif (!skip_sync && !is_coherent) {\n"
                "\t\tphys_addr_t phys;\n"
                "\n"
                "\t\tphys = av8l_fast_iova_to_phys_public(mapping->pgtbl_ops, iova);\n"
                "\t\tif (!WARN_ON(!phys))\n"
                "\t\t\t__fast_dma_page_dev_to_cpu(phys_to_page(phys), offset,\n"
                "\t\t\t\t\t\t   size, dir);\n"
                "\t}\n",
            ),
            (
                "\tif (!av8l_fast_iova_coherent_public(mapping->pgtbl_ops, iova)) {\n"
                "\t\tphys_addr_t phys;\n"
                "\n"
                "\t\tphys = av8l_fast_iova_to_phys_public(mapping->pgtbl_ops, iova);\n"
                "\t\tWARN_ON(!phys);\n"
                "\n"
                "\t\t__fast_dma_page_dev_to_cpu(phys_to_page(phys), offset,\n"
                "\t\t\t\t\t\tsize, dir);\n"
                "\t}\n",
                "\tif (!av8l_fast_iova_coherent_public(mapping->pgtbl_ops, iova)) {\n"
                "\t\tphys_addr_t phys;\n"
                "\n"
                "\t\tphys = av8l_fast_iova_to_phys_public(mapping->pgtbl_ops, iova);\n"
                "\t\tif (!WARN_ON(!phys))\n"
                "\t\t\t__fast_dma_page_dev_to_cpu(phys_to_page(phys), offset,\n"
                "\t\t\t\t\t\t   size, dir);\n"
                "\t}\n",
            ),
            (
                "\tif (!av8l_fast_iova_coherent_public(mapping->pgtbl_ops, iova)) {\n"
                "\t\tphys_addr_t phys;\n"
                "\n"
                "\t\tphys = av8l_fast_iova_to_phys_public(mapping->pgtbl_ops, iova);\n"
                "\t\tWARN_ON(!phys);\n"
                "\n"
                "\t\t__fast_dma_page_cpu_to_dev(phys_to_page(phys), offset,\n"
                "\t\t\t\t\t\tsize, dir);\n"
                "\t}\n",
                "\tif (!av8l_fast_iova_coherent_public(mapping->pgtbl_ops, iova)) {\n"
                "\t\tphys_addr_t phys;\n"
                "\n"
                "\t\tphys = av8l_fast_iova_to_phys_public(mapping->pgtbl_ops, iova);\n"
                "\t\tif (!WARN_ON(!phys))\n"
                "\t\t\t__fast_dma_page_cpu_to_dev(phys_to_page(phys), offset,\n"
                "\t\t\t\t\t\t   size, dir);\n"
                "\t}\n",
            ),
            (
                "\tsize_t unused;\n"
                "\n"
                "\tiova_len = iommu_dma_prepare_map_sg(dev, mapping->iovad, sg, nents);\n"
                "\n"
                "\tspin_lock_irqsave(&mapping->lock, flags);\n"
                "\tiova = __fast_smmu_alloc_iova(mapping, attrs, iova_len);\n"
                "\tspin_unlock_irqrestore(&mapping->lock, flags);\n"
                "\n"
                "\tif (unlikely(iova == DMA_ERROR_CODE))\n"
                "\t\tgoto fail;\n"
                "\n"
                "\tav8l_fast_map_sg_public(mapping->pgtbl_ops, iova, sg, nents, prot,\n"
                "\t\t\t\t&unused);\n",
                "\tsize_t mapped = 0;\n"
                "\n"
                "\tiova_len = iommu_dma_prepare_map_sg(dev, mapping->iovad, sg, nents);\n"
                "\n"
                "\tspin_lock_irqsave(&mapping->lock, flags);\n"
                "\tiova = __fast_smmu_alloc_iova(mapping, attrs, iova_len);\n"
                "\tspin_unlock_irqrestore(&mapping->lock, flags);\n"
                "\n"
                "\tif (unlikely(iova == DMA_ERROR_CODE))\n"
                "\t\tgoto fail;\n"
                "\n"
                "\tif (unlikely(av8l_fast_map_sg_public(mapping->pgtbl_ops, iova, sg,\n"
                "\t\t\t\t\t     nents, prot, &mapped) < 0)) {\n"
                "\t\tif (mapped)\n"
                "\t\t\tav8l_fast_unmap_public(mapping->pgtbl_ops, iova,\n"
                "\t\t\t\t\t       mapped);\n"
                "\t\tspin_lock_irqsave(&mapping->lock, flags);\n"
                "\t\t__fast_smmu_free_iova(mapping, iova, iova_len);\n"
                "\t\tspin_unlock_irqrestore(&mapping->lock, flags);\n"
                "\t\tgoto fail;\n"
                "\t}\n",
            ),
            (
                "\tstruct page **pages;\n"
                "\tunsigned int i = 0, array_size = count * sizeof(*pages);\n",
                "\tstruct page **pages;\n"
                "\tunsigned int i = 0;\n"
                "\tsize_t array_size = (size_t)count * sizeof(*pages);\n",
            ),
            (
                "release_mapping:\n"
                "\tav8l_fast_unmap_public(mapping->pgtbl_ops, iova, size);\n"
                "release_iova:\n"
                "\t__fast_smmu_free_iova(mapping, iova, size);\n"
                "release_page:\n",
                "release_mapping:\n"
                "\tav8l_fast_unmap_public(mapping->pgtbl_ops, iova, size);\n"
                "release_iova:\n"
                "\tspin_lock_irqsave(&mapping->lock, flags);\n"
                "\t__fast_smmu_free_iova(mapping, iova, size);\n"
                "\tspin_unlock_irqrestore(&mapping->lock, flags);\n"
                "release_page:\n",
            ),
            (
                "\twhile (sg_miter_next(&miter)) {\n"
                "\t\tif (unlikely(av8l_fast_map_public(\n"
                "\t\t\t\t     mapping->pgtbl_ops, iova_iter,\n"
                "\t\t\t\t     page_to_phys(miter.page),\n"
                "\t\t\t\t     miter.length, prot))) {\n"
                "\t\t\tdev_err(dev, \"no map public\\n\");\n"
                "\t\t\t/* TODO: unwind previously successful mappings */\n"
                "\t\t\tgoto out_free_iova;\n"
                "\t\t}\n"
                "\t\tiova_iter += miter.length;\n"
                "\t}\n"
                "\tsg_miter_stop(&miter);\n",
                "\twhile (sg_miter_next(&miter)) {\n"
                "\t\tif (unlikely(av8l_fast_map_public(\n"
                "\t\t\t\t     mapping->pgtbl_ops, iova_iter,\n"
                "\t\t\t\t     page_to_phys(miter.page),\n"
                "\t\t\t\t     miter.length, prot))) {\n"
                "\t\t\tdev_err(dev, \"no map public\\n\");\n"
                "\t\t\tsg_miter_stop(&miter);\n"
                "\t\t\tif (iova_iter > dma_addr)\n"
                "\t\t\t\tav8l_fast_unmap_public(mapping->pgtbl_ops,\n"
                "\t\t\t\t\t\t       dma_addr,\n"
                "\t\t\t\t\t\t       iova_iter - dma_addr);\n"
                "\t\t\tgoto out_free_iova;\n"
                "\t\t}\n"
                "\t\tiova_iter += miter.length;\n"
                "\t}\n"
                "\tsg_miter_stop(&miter);\n",
            ),
            (
                "\tif (dma_base + size > (SZ_1G * 4ULL)) {\n"
                "\t\tdev_err(dev, \"Iova end address too large\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (dma_end < dma_base || dma_base + size > (SZ_1G * 4ULL)) {\n"
                "\t\tdev_err(dev, \"Iova end address too large\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/iommu/io-pgtable-fast.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/io-pgtable-fast.c",
        "/* COS17_R5_IO_PGTABLE_FAST_FIX */",
        "io-pgtable-fast.c fix upper-bound vmap OOB, av8l_fast_map_sg error/size propagation, and prepopulate 4GB bounds",
        [
            (
                "\tav8l_fast_iopte *ptep = iopte_pmd_offset(data->pmds, data->base, iova);\n"
                "\tunsigned long i, nptes = size >> AV8L_FAST_PAGE_SHIFT;\n"
                "\tav8l_fast_iopte pte;\n"
                "\n"
                "\tif (IS_ERR(ptep)) {\n"
                "\t\tpr_err(\"Invalid iova : 0x%lx, as it is less than base : 0x%llx\\n\",\n"
                "\t\t\t\tiova, data->base);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tav8l_fast_iopte *ptep = iopte_pmd_offset(data->pmds, data->base, iova);\n"
                "\tunsigned long i, nptes = size >> AV8L_FAST_PAGE_SHIFT;\n"
                "\tunsigned long aligned_iova = round_down(iova, SZ_4K);\n"
                "\tav8l_fast_iopte pte;\n"
                "\n"
                "\tif (IS_ERR(ptep) || iova > data->end || /* COS17_R5_IO_PGTABLE_FAST_FIX */\n"
                "\t    (nptes &&\n"
                "\t     ((u64)(nptes - 1) << AV8L_FAST_PAGE_SHIFT) >\n"
                "\t     data->end - aligned_iova)) {\n"
                "\t\tpr_err(\"Invalid iova: 0x%lx size: 0x%zx range: [0x%llx, 0x%llx]\\n\",\n"
                "\t\t       iova, size, data->base, data->end);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tptep = iopte_pmd_offset(data->pmds, data->base, iova);\n"
                "\tnptes = size >> AV8L_FAST_PAGE_SHIFT;\n"
                "\n"
                "\tif (IS_ERR(ptep)) {\n"
                "\t\tpr_err(\"Invalid iova : 0x%lx, as it is less than base : 0x%llx\\n\",\n"
                "\t\t\t\tiova, data->base);\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tptep = iopte_pmd_offset(data->pmds, data->base, iova);\n"
                "\tnptes = size >> AV8L_FAST_PAGE_SHIFT;\n"
                "\n"
                "\tif (IS_ERR(ptep) || iova > data->end ||\n"
                "\t    (nptes &&\n"
                "\t     ((u64)(nptes - 1) << AV8L_FAST_PAGE_SHIFT) >\n"
                "\t     data->end - round_down(iova, SZ_4K))) {\n"
                "\t\tpr_err(\"Invalid iova: 0x%lx size: 0x%zx range: [0x%llx, 0x%llx]\\n\",\n"
                "\t\t       iova, size, data->base, data->end);\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "static int av8l_fast_map_sg(struct io_pgtable_ops *ops,\n"
                "\t\t\tunsigned long iova, struct scatterlist *sgl,\n"
                "\t\t\tunsigned int nents, int prot, size_t *size)\n"
                "{\n"
                "\tstruct scatterlist *sg;\n"
                "\tint i;\n"
                "\n"
                "\tfor_each_sg(sgl, sg, nents, i) {\n"
                "\t\tav8l_fast_map(ops, iova, sg_phys(sg), sg->length, prot);\n"
                "\t\tiova += sg->length;\n"
                "\t}\n"
                "\n"
                "\treturn nents;\n"
                "}\n",
                "static int av8l_fast_map_sg(struct io_pgtable_ops *ops,\n"
                "\t\t\tunsigned long iova, struct scatterlist *sgl,\n"
                "\t\t\tunsigned int nents, int prot, size_t *size)\n"
                "{\n"
                "\tstruct scatterlist *sg;\n"
                "\tsize_t mapped = 0;\n"
                "\tint i, ret;\n"
                "\n"
                "\tfor_each_sg(sgl, sg, nents, i) {\n"
                "\t\tret = av8l_fast_map(ops, iova, sg_phys(sg), sg->length, prot);\n"
                "\t\tif (ret) {\n"
                "\t\t\tif (size)\n"
                "\t\t\t\t*size = mapped;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tiova += sg->length;\n"
                "\t\tmapped += sg->length;\n"
                "\t}\n"
                "\n"
                "\tif (size)\n"
                "\t\t*size = mapped;\n"
                "\treturn nents;\n"
                "}\n",
            ),
            (
                "\tif (IS_ERR(ptep)) {\n"
                "\t\tpr_err(\"Invalid iova : 0x%lx, as it is less than base : 0x%llx\\n\",\n"
                "\t\t\t\tiova, data->base);\n"
                "\t\treturn false;\n"
                "\t}\n",
                "\tif (IS_ERR(ptep) || iova > data->end) {\n"
                "\t\tpr_err(\"Invalid iova: 0x%lx range: [0x%llx, 0x%llx]\\n\",\n"
                "\t\t       iova, data->base, data->end);\n"
                "\t\treturn false;\n"
                "\t}\n",
            ),
            (
                "\tdma_addr_t base = pgtbl_info->iova_base;\n"
                "\tdma_addr_t end = pgtbl_info->iova_end;\n"
                "\n"
                "\tpages = kmalloc(sizeof(*pages) * NUM_PGTBL_PAGES, __GFP_NOWARN |\n",
                "\tdma_addr_t base = pgtbl_info->iova_base;\n"
                "\tdma_addr_t end = pgtbl_info->iova_end;\n"
                "\n"
                "\tif (base >= end || end > (SZ_1G * 4ULL))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpages = kmalloc(sizeof(*pages) * NUM_PGTBL_PAGES, __GFP_NOWARN |\n",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/iommu/dma-iommu.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/dma-iommu.c",
        "/* COS17_R5_DMA_IOMMU_FIX */",
        "dma-iommu.c fix double IOVA free in alloc_remap, uninit is_fast/s1_bypass, and fq_domain init error",
        [
            (
                "\tif (!cookie->fq_domain && !iommu_domain_get_attr(domain,\n"
                "\t\t\tDOMAIN_ATTR_DMA_USE_FLUSH_QUEUE, &attr) && attr) {\n"
                "\t\tcookie->fq_domain = domain;\n"
                "\t\tinit_iova_flush_queue(iovad, iommu_dma_flush_iotlb_all, NULL);\n"
                "\t}\n",
                "\tif (!cookie->fq_domain && !iommu_domain_get_attr(domain, /* COS17_R5_DMA_IOMMU_FIX */\n"
                "\t\t\tDOMAIN_ATTR_DMA_USE_FLUSH_QUEUE, &attr) && attr) {\n"
                "\t\tif (init_iova_flush_queue(iovad, iommu_dma_flush_iotlb_all,\n"
                "\t\t\t\t\t  NULL))\n"
                "\t\t\tpr_warn(\"iova flush queue initialization failed\\n\");\n"
                "\t\telse\n"
                "\t\t\tcookie->fq_domain = domain;\n"
                "\t}\n",
            ),
            (
                "out_unmap:\n"
                "\t__iommu_dma_unmap(dev, iova, size);\n"
                "out_free_sg:\n"
                "\tsg_free_table(&sgt);\n"
                "out_free_iova:\n"
                "\tiommu_dma_free_iova(cookie, iova, size);\n"
                "out_free_pages:\n",
                "out_unmap:\n"
                "\t__iommu_dma_unmap(dev, iova, size);\n"
                "\tsg_free_table(&sgt);\n"
                "\tgoto out_free_pages;\n"
                "out_free_sg:\n"
                "\tsg_free_table(&sgt);\n"
                "out_free_iova:\n"
                "\tiommu_dma_free_iova(cookie, iova, size);\n"
                "out_free_pages:\n",
            ),
            (
                "\tint is_fast, ret = 0;\n"
                "\n"
                "\tiommu_domain_get_attr(domain, DOMAIN_ATTR_FAST, &is_fast);\n",
                "\tint is_fast = 0, ret = 0;\n"
                "\n"
                "\tiommu_domain_get_attr(domain, DOMAIN_ATTR_FAST, &is_fast);\n",
            ),
            (
                "\tint s1_bypass;\n"
                "\n"
                "\tif (!domain)\n"
                "\t\tgoto out_err;\n",
                "\tint s1_bypass = 0;\n"
                "\n"
                "\tif (!domain)\n"
                "\t\tgoto out_err;\n",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/iommu/io-pgtable-arm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/io-pgtable-arm.c",
        "/* COS17_R5_IO_PGTABLE_ARM_FIX */",
        "io-pgtable-arm.c fix uninit pgd_ttbr1 free via kzalloc+NULL guard and 1UL shift UB",
        [
            (
                "\t__arm_lpae_free_pgtable(data, ARM_LPAE_START_LVL(data), data->pgd);\n"
                "\t__arm_lpae_free_pgtable(data, ARM_LPAE_START_LVL(data),\n"
                "\t\t\t\tdata->pgd_ttbr1);\n"
                "\tkfree(data);\n",
                "\t__arm_lpae_free_pgtable(data, ARM_LPAE_START_LVL(data), data->pgd); /* COS17_R5_IO_PGTABLE_ARM_FIX */\n"
                "\tif (data->pgd_ttbr1)\n"
                "\t\t__arm_lpae_free_pgtable(data, ARM_LPAE_START_LVL(data),\n"
                "\t\t\t\t\tdata->pgd_ttbr1);\n"
                "\tkfree(data);\n",
            ),
            (
                "\tif (!arm_lpae_iova_to_pte(data, iova, &lvl, &pte)) {\n"
                "\t\tiova &= ((1 << ARM_LPAE_LVL_SHIFT(lvl, data)) - 1);\n",
                "\tif (!arm_lpae_iova_to_pte(data, iova, &lvl, &pte)) {\n"
                "\t\tiova &= ((1UL << ARM_LPAE_LVL_SHIFT(lvl, data)) - 1);\n",
            ),
            (
                "\tdata = kmalloc(sizeof(*data), GFP_KERNEL);\n"
                "\tif (!data)\n"
                "\t\treturn NULL;\n",
                "\tdata = kzalloc(sizeof(*data), GFP_KERNEL);\n"
                "\tif (!data)\n"
                "\t\treturn NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/iommu/io-pgtable-arm-v7s.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/io-pgtable-arm-v7s.c",
        "/* COS17_R5_IO_PGTABLE_V7S_FIX */",
        "io-pgtable-arm-v7s.c preserve blk_paddr on 1MB section split (upstream a3f2857b4209)",
        [
            (
                "\tarm_v7s_iopte pte, *tablep;\n"
                "\tint i, unmap_idx, num_entries, num_ptes;\n"
                "\n"
                "\ttablep = __arm_v7s_alloc_table(2, GFP_ATOMIC, data);\n"
                "\tif (!tablep)\n"
                "\t\treturn 0; /* Bytes unmapped */\n"
                "\n"
                "\tnum_ptes = ARM_V7S_PTES_PER_LVL(2, cfg);\n"
                "\tnum_entries = size >> ARM_V7S_LVL_SHIFT(2);\n"
                "\tunmap_idx = ARM_V7S_LVL_IDX(iova, 2, cfg);\n"
                "\n"
                "\tpte = arm_v7s_prot_to_pte(arm_v7s_pte_to_prot(blk_pte, 1), 2, cfg);\n"
                "\tif (num_entries > 1)\n"
                "\t\tpte = arm_v7s_pte_to_cont(pte, 2);\n"
                "\n"
                "\tfor (i = 0; i < num_ptes; i += num_entries, pte += size) {\n"
                "\t\t/* Unmap! */\n"
                "\t\tif (i == unmap_idx)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t__arm_v7s_set_pte(&tablep[i], pte, num_entries, cfg);\n"
                "\t}\n",
                "\tarm_v7s_iopte pte, *tablep;\n"
                "\tphys_addr_t blk_paddr;\n"
                "\tint i, unmap_idx, num_entries, num_ptes;\n"
                "\n"
                "\ttablep = __arm_v7s_alloc_table(2, GFP_ATOMIC, data); /* COS17_R5_IO_PGTABLE_V7S_FIX */\n"
                "\tif (!tablep)\n"
                "\t\treturn 0; /* Bytes unmapped */\n"
                "\n"
                "\tnum_ptes = ARM_V7S_PTES_PER_LVL(2, cfg);\n"
                "\tnum_entries = size >> ARM_V7S_LVL_SHIFT(2);\n"
                "\tunmap_idx = ARM_V7S_LVL_IDX(iova, 2, cfg);\n"
                "\n"
                "\tblk_paddr = iopte_to_paddr(blk_pte, 1, cfg);\n"
                "\tpte = arm_v7s_prot_to_pte(arm_v7s_pte_to_prot(blk_pte, 1), 2, cfg);\n"
                "\tif (num_entries > 1)\n"
                "\t\tpte = arm_v7s_pte_to_cont(pte, 2);\n"
                "\n"
                "\tfor (i = 0; i < num_ptes; i += num_entries, blk_paddr += size) {\n"
                "\t\t/* Unmap! */\n"
                "\t\tif (i == unmap_idx)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t__arm_v7s_set_pte(&tablep[i],\n"
                "\t\t\t\t  pte | paddr_to_iopte(blk_paddr, 2, cfg),\n"
                "\t\t\t\t  num_entries, cfg);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/iommu/iommu.c (preserves COS17_IOMMU_RESV_SCNPRINTF_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/iommu.c",
        "/* COS17_R5_IOMMU_GROUP_ALLOC_FIX */",
        "iommu.c fix double ida_simple_remove and iommu_group leak on create_file failure",
        [
            (
                "\tret = kobject_init_and_add(&group->kobj, &iommu_group_ktype,\n"
                "\t\t\t\t   NULL, \"%d\", group->id);\n"
                "\tif (ret) {\n"
                "\t\tida_simple_remove(&iommu_group_ida, group->id);\n"
                "\t\tkobject_put(&group->kobj);\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\t}\n"
                "\n"
                "\tgroup->devices_kobj = kobject_create_and_add(\"devices\", &group->kobj);\n"
                "\tif (!group->devices_kobj) {\n"
                "\t\tkobject_put(&group->kobj); /* triggers .release & free */\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * The devices_kobj holds a reference on the group kobject, so\n"
                "\t * as long as that exists so will the group.  We can therefore\n"
                "\t * use the devices_kobj for reference counting.\n"
                "\t */\n"
                "\tkobject_put(&group->kobj);\n"
                "\n"
                "\tret = iommu_group_create_file(group,\n"
                "\t\t\t\t      &iommu_group_attr_reserved_regions);\n"
                "\tif (ret)\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\n"
                "\tret = iommu_group_create_file(group, &iommu_group_attr_type);\n"
                "\tif (ret)\n"
                "\t\treturn ERR_PTR(ret);\n",
                "\tret = kobject_init_and_add(&group->kobj, &iommu_group_ktype,\n"
                "\t\t\t\t   NULL, \"%d\", group->id);\n"
                "\tif (ret) { /* COS17_R5_IOMMU_GROUP_ALLOC_FIX */\n"
                "\t\tkobject_put(&group->kobj);\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\t}\n"
                "\n"
                "\tgroup->devices_kobj = kobject_create_and_add(\"devices\", &group->kobj);\n"
                "\tif (!group->devices_kobj) {\n"
                "\t\tkobject_put(&group->kobj); /* triggers .release & free */\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * The devices_kobj holds a reference on the group kobject, so\n"
                "\t * as long as that exists so will the group.  We can therefore\n"
                "\t * use the devices_kobj for reference counting.\n"
                "\t */\n"
                "\tkobject_put(&group->kobj);\n"
                "\n"
                "\tret = iommu_group_create_file(group,\n"
                "\t\t\t\t      &iommu_group_attr_reserved_regions);\n"
                "\tif (ret) {\n"
                "\t\tiommu_group_put(group);\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\t}\n"
                "\n"
                "\tret = iommu_group_create_file(group, &iommu_group_attr_type);\n"
                "\tif (ret) {\n"
                "\t\tiommu_group_put(group);\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/iommu/iommu-logger.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/iommu-logger.c",
        "/* COS17_R5_IOMMU_LOGGER_FIX */",
        "iommu-logger.c check IS_ERR on iommu_group_get_for_dev before iommu_group_put",
        [
            (
                "\tgroup = iommu_group_get_for_dev(dev);\n"
                "\tiommu_group_put(group);\n",
                "\tgroup = iommu_group_get_for_dev(dev); /* COS17_R5_IOMMU_LOGGER_FIX */\n"
                "\tif (IS_ERR(group)) {\n"
                "\t\tkfree(client_name);\n"
                "\t\tkfree(logger);\n"
                "\t\treturn ERR_CAST(group);\n"
                "\t}\n"
                "\tiommu_group_put(group);\n",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/iommu/iova.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/iova.c",
        "/* COS17_R5_IOVA_RCACHE_FIX */",
        "iova.c fix NULL magazine/cpu_rcaches dereference on rcache allocation failure",
        [
            (
                "static bool iova_magazine_full(struct iova_magazine *mag)\n"
                "{\n"
                "\treturn (mag && mag->size == IOVA_MAG_SIZE);\n"
                "}\n",
                "static bool iova_magazine_full(struct iova_magazine *mag)\n"
                "{\n"
                "\treturn (!mag || mag->size == IOVA_MAG_SIZE); /* COS17_R5_IOVA_RCACHE_FIX */\n"
                "}\n",
            ),
            (
                "\tcpu_rcache = raw_cpu_ptr(rcache->cpu_rcaches);\n"
                "\tspin_lock_irqsave(&cpu_rcache->lock, flags);\n"
                "\n"
                "\tif (!iova_magazine_full(cpu_rcache->loaded)) {\n"
                "\t\tcan_insert = true;\n"
                "\t} else if (!iova_magazine_full(cpu_rcache->prev)) {\n"
                "\t\tswap(cpu_rcache->prev, cpu_rcache->loaded);\n"
                "\t\tcan_insert = true;\n"
                "\t} else {\n"
                "\t\tstruct iova_magazine *new_mag = iova_magazine_alloc(GFP_ATOMIC);\n"
                "\n"
                "\t\tif (new_mag) {\n"
                "\t\t\tspin_lock(&rcache->lock);\n"
                "\t\t\tif (rcache->depot_size < MAX_GLOBAL_MAGS) {\n"
                "\t\t\t\trcache->depot[rcache->depot_size++] =\n"
                "\t\t\t\t\t\tcpu_rcache->loaded;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tmag_to_free = cpu_rcache->loaded;\n"
                "\t\t\t}\n"
                "\t\t\tspin_unlock(&rcache->lock);\n"
                "\n"
                "\t\t\tcpu_rcache->loaded = new_mag;\n"
                "\t\t\tcan_insert = true;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (!rcache->cpu_rcaches)\n"
                "\t\treturn false;\n"
                "\n"
                "\tcpu_rcache = raw_cpu_ptr(rcache->cpu_rcaches);\n"
                "\tspin_lock_irqsave(&cpu_rcache->lock, flags);\n"
                "\n"
                "\tif (!iova_magazine_full(cpu_rcache->loaded)) {\n"
                "\t\tcan_insert = true;\n"
                "\t} else if (!iova_magazine_full(cpu_rcache->prev)) {\n"
                "\t\tswap(cpu_rcache->prev, cpu_rcache->loaded);\n"
                "\t\tcan_insert = true;\n"
                "\t} else {\n"
                "\t\tstruct iova_magazine *new_mag = iova_magazine_alloc(GFP_ATOMIC);\n"
                "\n"
                "\t\tif (new_mag) {\n"
                "\t\t\tif (cpu_rcache->loaded) {\n"
                "\t\t\t\tspin_lock(&rcache->lock);\n"
                "\t\t\t\tif (rcache->depot_size < MAX_GLOBAL_MAGS) {\n"
                "\t\t\t\t\trcache->depot[rcache->depot_size++] =\n"
                "\t\t\t\t\t\t\tcpu_rcache->loaded;\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\tmag_to_free = cpu_rcache->loaded;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tspin_unlock(&rcache->lock);\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tcpu_rcache->loaded = new_mag;\n"
                "\t\t\tcan_insert = true;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tcpu_rcache = raw_cpu_ptr(rcache->cpu_rcaches);\n"
                "\tspin_lock_irqsave(&cpu_rcache->lock, flags);\n"
                "\n"
                "\tif (!iova_magazine_empty(cpu_rcache->loaded)) {\n",
                "\tif (!rcache->cpu_rcaches)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tcpu_rcache = raw_cpu_ptr(rcache->cpu_rcaches);\n"
                "\tspin_lock_irqsave(&cpu_rcache->lock, flags);\n"
                "\n"
                "\tif (!iova_magazine_empty(cpu_rcache->loaded)) {\n",
            ),
            (
                "\tfor (i = 0; i < IOVA_RANGE_CACHE_MAX_SIZE; ++i) {\n"
                "\t\trcache = &iovad->rcaches[i];\n"
                "\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\tcpu_rcache = per_cpu_ptr(rcache->cpu_rcaches, cpu);\n"
                "\t\t\tiova_magazine_free(cpu_rcache->loaded);\n"
                "\t\t\tiova_magazine_free(cpu_rcache->prev);\n"
                "\t\t}\n"
                "\t\tfree_percpu(rcache->cpu_rcaches);\n",
                "\tfor (i = 0; i < IOVA_RANGE_CACHE_MAX_SIZE; ++i) {\n"
                "\t\trcache = &iovad->rcaches[i];\n"
                "\t\tif (rcache->cpu_rcaches) {\n"
                "\t\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\t\tcpu_rcache = per_cpu_ptr(rcache->cpu_rcaches, cpu);\n"
                "\t\t\t\tiova_magazine_free(cpu_rcache->loaded);\n"
                "\t\t\t\tiova_magazine_free(cpu_rcache->prev);\n"
                "\t\t\t}\n"
                "\t\t\tfree_percpu(rcache->cpu_rcaches);\n"
                "\t\t}\n",
            ),
            (
                "\tfor (i = 0; i < IOVA_RANGE_CACHE_MAX_SIZE; ++i) {\n"
                "\t\trcache = &iovad->rcaches[i];\n"
                "\t\tcpu_rcache = per_cpu_ptr(rcache->cpu_rcaches, cpu);\n",
                "\tfor (i = 0; i < IOVA_RANGE_CACHE_MAX_SIZE; ++i) {\n"
                "\t\trcache = &iovad->rcaches[i];\n"
                "\t\tif (!rcache->cpu_rcaches)\n"
                "\t\t\tcontinue;\n"
                "\t\tcpu_rcache = per_cpu_ptr(rcache->cpu_rcaches, cpu);\n",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/iommu/msm_dma_iommu_mapping.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/msm_dma_iommu_mapping.c",
        "/* COS17_R5_MSM_DMA_IOMMU_FIX */",
        "msm_dma_iommu_mapping.c fix clone_sgl SG_END clobber, meta UAF, ref/DMA leaks, and duplicate rb_tree hang",
        [
            (
                "static void msm_iommu_meta_add(struct msm_iommu_meta *meta)\n",
                "static int msm_iommu_meta_add(struct msm_iommu_meta *meta) /* COS17_R5_MSM_DMA_IOMMU_FIX */\n",
            ),
            (
                "\t\telse\n"
                "\t\t\tpr_err(\"%s: dma_buf %pK already exists\\n\", __func__,\n"
                "\t\t\t       entry->buffer);\n"
                "\t}\n"
                "\n"
                "\trb_link_node(&meta->node, parent, p);\n"
                "\trb_insert_color(&meta->node, root);\n"
                "}\n",
                "\t\telse {\n"
                "\t\t\tpr_err(\"%s: dma_buf %pK already exists\\n\", __func__,\n"
                "\t\t\t       entry->buffer);\n"
                "\t\t\treturn -EEXIST;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\trb_link_node(&meta->node, parent, p);\n"
                "\trb_insert_color(&meta->node, root);\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\tmsm_iommu_meta_add(meta);\n"
                "\n"
                "\treturn meta;\n",
                "\tif (msm_iommu_meta_add(meta)) {\n"
                "\t\tkfree(meta);\n"
                "\t\treturn ERR_PTR(-EEXIST);\n"
                "\t}\n"
                "\n"
                "\treturn meta;\n",
            ),
            (
                "\tnext = table.sgl;\n"
                "\tfor_each_sg(sg, s, nents, i) {\n"
                "\t\t*next = *s;\n"
                "\t\tnext = sg_next(next);\n"
                "\t}\n",
                "\tnext = table.sgl;\n"
                "\tfor_each_sg(sg, s, nents, i) {\n"
                "\t\tsg_set_page(next, sg_page(s), s->length, s->offset);\n"
                "\t\tsg_dma_address(next) = sg_dma_address(s);\n"
                "\t\tsg_dma_len(next) = sg_dma_len(s);\n"
                "\t\tnext = sg_next(next);\n"
                "\t}\n",
            ),
            (
                "\t\tiommu_map->sgl = clone_sgl(sg, nents);\n"
                "\t\tif (!iommu_map->sgl) {\n"
                "\t\t\tkfree(iommu_map);\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out_unlock;\n"
                "\t\t}\n",
                "\t\tiommu_map->sgl = clone_sgl(sg, nents);\n"
                "\t\tif (!iommu_map->sgl) {\n"
                "\t\t\tdma_unmap_sg_attrs(dev, sg, nents, dir, attrs);\n"
                "\t\t\tkfree(iommu_map);\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out_unlock;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\tret = -EINVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&iommu_meta->lock);\n"
                "\treturn ret;\n",
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto out_unlock;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&iommu_meta->lock);\n"
                "\treturn ret;\n",
            ),
            (
                "\tmutex_lock(&msm_iommu_map_mutex);\n"
                "\tmeta = msm_iommu_meta_lookup(dma_buf->priv);\n"
                "\tif (!meta) {\n"
                "\t\tWARN(1, \"%s: (%pK) was never mapped\\n\", __func__, dma_buf);\n"
                "\t\tmutex_unlock(&msm_iommu_map_mutex);\n"
                "\t\tgoto out;\n"
                "\n"
                "\t}\n"
                "\tmutex_unlock(&msm_iommu_map_mutex);\n"
                "\n"
                "\tmutex_lock(&meta->lock);\n"
                "\tiommu_map = msm_iommu_lookup(meta, dev);\n"
                "\n"
                "\tif (!iommu_map) {\n"
                "\t\tWARN(1, \"%s: (%pK) was never mapped for device  %p\\n\", __func__,\n"
                "\t\t\t\tdma_buf, dev);\n"
                "\t\tmutex_unlock(&meta->lock);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (dir != iommu_map->dir)\n"
                "\t\tWARN(1, \"%s: (%pK) dir:%d differs from original dir:%d\\n\",\n"
                "\t\t     __func__, dma_buf, dir, iommu_map->dir);\n"
                "\n"
                "\tif (attrs && ((attrs & DMA_ATTR_SKIP_CPU_SYNC) == 0))\n"
                "\t\tdma_sync_sg_for_cpu(dev, iommu_map->sgl, iommu_map->nents, dir);\n"
                "\n"
                "\tiommu_map->attrs = attrs;\n"
                "\tkref_put(&iommu_map->ref, msm_iommu_map_release);\n"
                "\tmutex_unlock(&meta->lock);\n"
                "\n"
                "\tmsm_iommu_meta_put(meta);\n",
                "\tmutex_lock(&msm_iommu_map_mutex);\n"
                "\tmeta = msm_iommu_meta_lookup(dma_buf->priv);\n"
                "\tif (!meta) {\n"
                "\t\tWARN(1, \"%s: (%pK) was never mapped\\n\", __func__, dma_buf);\n"
                "\t\tmutex_unlock(&msm_iommu_map_mutex);\n"
                "\t\tgoto out;\n"
                "\n"
                "\t}\n"
                "\tkref_get(&meta->ref);\n"
                "\tmutex_unlock(&msm_iommu_map_mutex);\n"
                "\n"
                "\tmutex_lock(&meta->lock);\n"
                "\tiommu_map = msm_iommu_lookup(meta, dev);\n"
                "\n"
                "\tif (!iommu_map) {\n"
                "\t\tWARN(1, \"%s: (%pK) was never mapped for device  %p\\n\", __func__,\n"
                "\t\t\t\tdma_buf, dev);\n"
                "\t\tmutex_unlock(&meta->lock);\n"
                "\t\tmsm_iommu_meta_put(meta);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (dir != iommu_map->dir)\n"
                "\t\tWARN(1, \"%s: (%pK) dir:%d differs from original dir:%d\\n\",\n"
                "\t\t     __func__, dma_buf, dir, iommu_map->dir);\n"
                "\n"
                "\tif (attrs && ((attrs & DMA_ATTR_SKIP_CPU_SYNC) == 0))\n"
                "\t\tdma_sync_sg_for_cpu(dev, iommu_map->sgl, iommu_map->nents, dir);\n"
                "\n"
                "\tiommu_map->attrs = attrs;\n"
                "\tkref_put(&iommu_map->ref, msm_iommu_map_release);\n"
                "\tmutex_unlock(&meta->lock);\n"
                "\n"
                "\tmutex_lock(&msm_iommu_map_mutex);\n"
                "\tif (!kref_put(&meta->ref, msm_iommu_meta_destroy))\n"
                "\t\tkref_put(&meta->ref, msm_iommu_meta_destroy);\n"
                "\tmutex_unlock(&msm_iommu_map_mutex);\n",
            ),
            (
                "\tmutex_lock(&msm_iommu_map_mutex);\n"
                "\tmeta = msm_iommu_meta_lookup(buffer);\n"
                "\tif (!meta) {\n"
                "\t\t/* Already unmapped (assuming no late unmapping) */\n"
                "\t\tmutex_unlock(&msm_iommu_map_mutex);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tmutex_unlock(&msm_iommu_map_mutex);\n",
                "\tmutex_lock(&msm_iommu_map_mutex);\n"
                "\tmeta = msm_iommu_meta_lookup(buffer);\n"
                "\tif (!meta) {\n"
                "\t\t/* Already unmapped (assuming no late unmapping) */\n"
                "\t\tmutex_unlock(&msm_iommu_map_mutex);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tkref_get(&meta->ref);\n"
                "\tmutex_unlock(&msm_iommu_map_mutex);\n",
            ),
            (
                "\tINIT_LIST_HEAD(&meta->iommu_maps);\n"
                "\tmutex_unlock(&meta->lock);\n"
                "\n"
                "\tmsm_iommu_meta_put(meta);\n",
                "\tINIT_LIST_HEAD(&meta->iommu_maps);\n"
                "\tmutex_unlock(&meta->lock);\n"
                "\n"
                "\tmutex_lock(&msm_iommu_map_mutex);\n"
                "\tif (!kref_put(&meta->ref, msm_iommu_meta_destroy))\n"
                "\t\tkref_put(&meta->ref, msm_iommu_meta_destroy);\n"
                "\tmutex_unlock(&msm_iommu_map_mutex);\n",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/dma-buf/dma-buf.c (CVE-2021-47165 + NULL guards)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/dma-buf/dma-buf.c",
        "/* COS17_R5_DMABUF_POLL_FIX */",
        "dma-buf.c fix CVE-2021-47165 poll callback file ref UAF/BUG_ON and WARN_ON(!dmabuf) returns",
        [
            (
                "static void dma_buf_poll_cb(struct dma_fence *fence, struct dma_fence_cb *cb)\n"
                "{\n"
                "\tstruct dma_buf_poll_cb_t *dcb = (struct dma_buf_poll_cb_t *)cb;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&dcb->poll->lock, flags);\n"
                "\twake_up_locked_poll(dcb->poll, dcb->active);\n"
                "\tdcb->active = 0;\n"
                "\tspin_unlock_irqrestore(&dcb->poll->lock, flags);\n"
                "}\n",
                "static void dma_buf_poll_cb(struct dma_fence *fence, struct dma_fence_cb *cb)\n"
                "{\n"
                "\tstruct dma_buf_poll_cb_t *dcb = (struct dma_buf_poll_cb_t *)cb;\n"
                "\tstruct dma_buf *dmabuf = container_of(dcb->poll, struct dma_buf, poll);\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&dcb->poll->lock, flags); /* COS17_R5_DMABUF_POLL_FIX */\n"
                "\twake_up_locked_poll(dcb->poll, dcb->active);\n"
                "\tdcb->active = 0;\n"
                "\tspin_unlock_irqrestore(&dcb->poll->lock, flags);\n"
                "\tfput(dmabuf->file);\n"
                "}\n",
            ),
            (
                "\t\tspin_lock_irq(&dmabuf->poll.lock);\n"
                "\t\tif (dcb->active) {\n"
                "\t\t\tdcb->active |= pevents;\n"
                "\t\t\tevents &= ~pevents;\n"
                "\t\t} else\n"
                "\t\t\tdcb->active = pevents;\n"
                "\t\tspin_unlock_irq(&dmabuf->poll.lock);\n",
                "\t\tspin_lock_irq(&dmabuf->poll.lock);\n"
                "\t\tif (dcb->active) {\n"
                "\t\t\tdcb->active |= pevents;\n"
                "\t\t\tevents &= ~pevents;\n"
                "\t\t} else {\n"
                "\t\t\tdcb->active = pevents;\n"
                "\t\t\tget_file(dmabuf->file);\n"
                "\t\t}\n"
                "\t\tspin_unlock_irq(&dmabuf->poll.lock);\n",
            ),
            (
                "\t\tspin_lock_irq(&dmabuf->poll.lock);\n"
                "\t\tif (dcb->active)\n"
                "\t\t\tevents &= ~EPOLLOUT;\n"
                "\t\telse\n"
                "\t\t\tdcb->active = EPOLLOUT;\n"
                "\t\tspin_unlock_irq(&dmabuf->poll.lock);\n",
                "\t\tspin_lock_irq(&dmabuf->poll.lock);\n"
                "\t\tif (dcb->active) {\n"
                "\t\t\tevents &= ~EPOLLOUT;\n"
                "\t\t} else {\n"
                "\t\t\tdcb->active = EPOLLOUT;\n"
                "\t\t\tget_file(dmabuf->file);\n"
                "\t\t}\n"
                "\t\tspin_unlock_irq(&dmabuf->poll.lock);\n",
            ),
            (
                "int dma_buf_end_cpu_access(struct dma_buf *dmabuf,\n"
                "\t\t\t   enum dma_data_direction direction)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tWARN_ON(!dmabuf);\n",
                "int dma_buf_end_cpu_access(struct dma_buf *dmabuf,\n"
                "\t\t\t   enum dma_data_direction direction)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (WARN_ON(!dmabuf))\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "int dma_buf_end_cpu_access_partial(struct dma_buf *dmabuf,\n"
                "\t\t\t\t   enum dma_data_direction direction,\n"
                "\t\t\t\t   unsigned int offset, unsigned int len)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tWARN_ON(!dmabuf);\n",
                "int dma_buf_end_cpu_access_partial(struct dma_buf *dmabuf,\n"
                "\t\t\t\t   enum dma_data_direction direction,\n"
                "\t\t\t\t   unsigned int offset, unsigned int len)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (WARN_ON(!dmabuf))\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "void *dma_buf_kmap(struct dma_buf *dmabuf, unsigned long page_num)\n"
                "{\n"
                "\tWARN_ON(!dmabuf);\n",
                "void *dma_buf_kmap(struct dma_buf *dmabuf, unsigned long page_num)\n"
                "{\n"
                "\tif (WARN_ON(!dmabuf))\n"
                "\t\treturn NULL;\n",
            ),
            (
                "void dma_buf_kunmap(struct dma_buf *dmabuf, unsigned long page_num,\n"
                "\t\t    void *vaddr)\n"
                "{\n"
                "\tWARN_ON(!dmabuf);\n",
                "void dma_buf_kunmap(struct dma_buf *dmabuf, unsigned long page_num,\n"
                "\t\t    void *vaddr)\n"
                "{\n"
                "\tif (WARN_ON(!dmabuf))\n"
                "\t\treturn;\n",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/dma/dmaengine.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/dma/dmaengine.c",
        "/* COS17_R5_DMAENGINE_FIX */",
        "dmaengine.c fix kobject name leak and idr_ref UAF via put_device on device_register fail",
        [
            (
                "\t\trc = device_register(&chan->dev->device);\n"
                "\t\tif (rc) {\n"
                "\t\t\tfree_percpu(chan->local);\n"
                "\t\t\tchan->local = NULL;\n"
                "\t\t\tkfree(chan->dev);\n"
                "\t\t\tatomic_dec(idr_ref);\n"
                "\t\t\tgoto err_out;\n"
                "\t\t}\n",
                "\t\trc = device_register(&chan->dev->device);\n"
                "\t\tif (rc) { /* COS17_R5_DMAENGINE_FIX */\n"
                "\t\t\tfree_percpu(chan->local);\n"
                "\t\t\tchan->local = NULL;\n"
                "\t\t\tput_device(&chan->dev->device);\n"
                "\t\t\tif (chancnt == 1)\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\tgoto err_out;\n"
                "\t\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 14. drivers/dma/qcom/gpi.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/dma/qcom/gpi.c",
        "/* COS17_R5_QCOM_GPI_FIX */",
        "gpi.c fix gpi_config infinite loop, NULL vd/callback derefs, chid/tre_index/ring-wrap/dbg OOB, ev_ring UAF, shift UB, probe/remove leaks",
        [
            (
                "\t/* Copy the ev ring */\n"
                "\tif (!dbg_reg_table->ev_ring) {\n"
                "\t\tdbg_reg_table->ev_ring_len = gpii->ev_ring.len;\n"
                "\t\tdbg_reg_table->ev_ring =\n"
                "\t\t\t\tkzalloc(dbg_reg_table->ev_ring_len, gfp);\n"
                "\t\tif (!dbg_reg_table->ev_ring)\n"
                "\t\t\treturn;\n"
                "\t}\n"
                "\tmemcpy(dbg_reg_table->ev_ring, gpii->ev_ring.base,\n"
                "\t\tdbg_reg_table->ev_ring_len);\n"
                "\n"
                "\t/* Copy Transfer rings */\n"
                "\tfor (chan = 0; chan < MAX_CHANNELS_PER_GPII; chan++) {\n"
                "\t\tstruct gpii_chan *gpii_chan = &gpii->gpii_chan[chan];\n"
                "\n"
                "\t\tif (!dbg_reg_table->ch_ring[chan]) {\n"
                "\t\t\tdbg_reg_table->ch_ring_len[chan] =\n"
                "\t\t\t\t\tgpii_chan->ch_ring.len;\n"
                "\t\t\tdbg_reg_table->ch_ring[chan] =\n"
                "\t\t\t\tkzalloc(dbg_reg_table->ch_ring_len[chan], gfp);\n"
                "\t\t\tif (!dbg_reg_table->ch_ring[chan])\n"
                "\t\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tmemcpy(dbg_reg_table->ch_ring[chan], gpii_chan->ch_ring.base,\n"
                "\t\t       dbg_reg_table->ch_ring_len[chan]);\n"
                "\t}\n",
                "\t/* Copy the ev ring */ /* COS17_R5_QCOM_GPI_FIX */\n"
                "\tif (gpii->ev_ring.base && gpii->ev_ring.len) {\n"
                "\t\tif (!dbg_reg_table->ev_ring) {\n"
                "\t\t\tdbg_reg_table->ev_ring_len = gpii->ev_ring.len;\n"
                "\t\t\tdbg_reg_table->ev_ring =\n"
                "\t\t\t\t\tkzalloc(dbg_reg_table->ev_ring_len, gfp);\n"
                "\t\t\tif (!dbg_reg_table->ev_ring)\n"
                "\t\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tmemcpy(dbg_reg_table->ev_ring, gpii->ev_ring.base,\n"
                "\t\t       min(dbg_reg_table->ev_ring_len, gpii->ev_ring.len));\n"
                "\t}\n"
                "\n"
                "\t/* Copy Transfer rings */\n"
                "\tfor (chan = 0; chan < MAX_CHANNELS_PER_GPII; chan++) {\n"
                "\t\tstruct gpii_chan *gpii_chan = &gpii->gpii_chan[chan];\n"
                "\n"
                "\t\tif (!gpii_chan->ch_ring.base || !gpii_chan->ch_ring.len)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (!dbg_reg_table->ch_ring[chan]) {\n"
                "\t\t\tdbg_reg_table->ch_ring_len[chan] =\n"
                "\t\t\t\t\tgpii_chan->ch_ring.len;\n"
                "\t\t\tdbg_reg_table->ch_ring[chan] =\n"
                "\t\t\t\tkzalloc(dbg_reg_table->ch_ring_len[chan], gfp);\n"
                "\t\t\tif (!dbg_reg_table->ch_ring[chan])\n"
                "\t\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tmemcpy(dbg_reg_table->ch_ring[chan], gpii_chan->ch_ring.base,\n"
                "\t\t       min(dbg_reg_table->ch_ring_len[chan],\n"
                "\t\t\t   gpii_chan->ch_ring.len));\n"
                "\t}\n",
            ),
            (
                "\tmsm_gpi_cb.timestamp = sched_clock();\n"
                "\tclient_info->callback(&gpii_chan->vc.chan, &msm_gpi_cb,\n"
                "\t\t\t      client_info->cb_param);\n",
                "\tmsm_gpi_cb.timestamp = sched_clock();\n"
                "\tif (client_info->callback)\n"
                "\t\tclient_info->callback(&gpii_chan->vc.chan, &msm_gpi_cb,\n"
                "\t\t\t\t      client_info->cb_param);\n",
            ),
            (
                "\tclient_info->callback(&gpii_chan->vc.chan, &msm_gpi_cb,\n"
                "\t\t\t      client_info->cb_param);\n"
                "\n"
                "\treturn;\n"
                "\n"
                "error_irq:\n",
                "\tif (client_info->callback)\n"
                "\t\tclient_info->callback(&gpii_chan->vc.chan, &msm_gpi_cb,\n"
                "\t\t\t\t      client_info->cb_param);\n"
                "\n"
                "\treturn;\n"
                "\n"
                "error_irq:\n",
            ),
            (
                "\tGPII_VERB(gpii_chan->gpii, gpii_chan->chid, \"sending CB event:%s\\n\",\n"
                "\t\t  TO_GPI_CB_EVENT_STR(msm_gpi_cb.cb_event));\n"
                "\tclient_info->callback(&gpii_chan->vc.chan, &msm_gpi_cb,\n"
                "\t\t\t      client_info->cb_param);\n",
                "\tGPII_VERB(gpii_chan->gpii, gpii_chan->chid, \"sending CB event:%s\\n\",\n"
                "\t\t  TO_GPI_CB_EVENT_STR(msm_gpi_cb.cb_event));\n"
                "\tif (client_info->callback)\n"
                "\t\tclient_info->callback(&gpii_chan->vc.chan, &msm_gpi_cb,\n"
                "\t\t\t\t      client_info->cb_param);\n",
            ),
            (
                "\tspin_lock_irqsave(&gpii_chan->vc.lock, flags);\n"
                "\tvd = vchan_next_desc(&gpii_chan->vc);\n"
                "\tgpi_desc = to_gpi_desc(vd);\n"
                "\tlist_del(&vd->node);\n"
                "\tspin_unlock_irqrestore(&gpii_chan->vc.lock, flags);\n"
                "\tkfree(gpi_desc);\n"
                "\tgpi_desc = NULL;\n",
                "\tspin_lock_irqsave(&gpii_chan->vc.lock, flags);\n"
                "\tvd = vchan_next_desc(&gpii_chan->vc);\n"
                "\tif (!vd) {\n"
                "\t\tspin_unlock_irqrestore(&gpii_chan->vc.lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tgpi_desc = to_gpi_desc(vd);\n"
                "\tlist_del(&vd->node);\n"
                "\tspin_unlock_irqrestore(&gpii_chan->vc.lock, flags);\n"
                "\tkfree(gpi_desc);\n",
            ),
            (
                "\tvoid *tre = ch_ring->base +\n"
                "\t\t(ch_ring->el_size * imed_event->tre_index);\n"
                "\tstruct msm_gpi_dma_async_tx_cb_param *tx_cb_param;\n"
                "\tunsigned long flags;\n"
                "\tu32 chid;\n"
                "\tstruct gpii_chan *gpii_tx_chan = &gpii->gpii_chan[GPI_TX_CHAN];\n",
                "\tvoid *tre;\n"
                "\tstruct msm_gpi_dma_async_tx_cb_param *tx_cb_param;\n"
                "\tunsigned long flags;\n"
                "\tu32 chid;\n"
                "\tstruct gpii_chan *gpii_tx_chan = &gpii->gpii_chan[GPI_TX_CHAN];\n"
                "\n"
                "\tif (unlikely(!ch_ring->base ||\n"
                "\t\t     imed_event->tre_index >= ch_ring->elements)) {\n"
                "\t\tGPII_ERR(gpii, gpii_chan->chid,\n"
                "\t\t\t \"invalid tre_index:%u (elements:%u)\\n\",\n"
                "\t\t\t imed_event->tre_index, ch_ring->elements);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\ttre = ch_ring->base + (ch_ring->el_size * imed_event->tre_index);\n",
            ),
            (
                "\t\t\tswitch (type) {\n"
                "\t\t\tcase XFER_COMPLETE_EV_TYPE:\n"
                "\t\t\t\tgpii_chan = &gpii->gpii_chan[chid];\n"
                "\t\t\t\tgpi_process_xfer_compl_event(gpii_chan,\n"
                "\t\t\t\t\t\t&gpi_event->xfer_compl_event);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tcase STALE_EV_TYPE:\n",
                "\t\t\tif (type != STALE_EV_TYPE &&\n"
                "\t\t\t    unlikely(chid >= MAX_CHANNELS_PER_GPII)) {\n"
                "\t\t\t\tGPII_ERR(gpii, GPI_DBG_COMMON,\n"
                "\t\t\t\t\t \"invalid chid:%u for type:0x%x\\n\",\n"
                "\t\t\t\t\t chid, type);\n"
                "\t\t\t\tgpi_ring_recycle_ev_element(ev_ring);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\t\t\tswitch (type) {\n"
                "\t\t\tcase XFER_COMPLETE_EV_TYPE:\n"
                "\t\t\t\tgpii_chan = &gpii->gpii_chan[chid];\n"
                "\t\t\t\tgpi_process_xfer_compl_event(gpii_chan,\n"
                "\t\t\t\t\t\t&gpi_event->xfer_compl_event);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tcase STALE_EV_TYPE:\n",
            ),
            (
                "static void gpi_free_ring(struct gpi_ring *ring,\n"
                "\t\t\t  struct gpii *gpii)\n"
                "{\n"
                "\tdma_free_coherent(gpii->gpi_dev->dev, ring->alloc_size,\n"
                "\t\t\t  ring->pre_aligned, ring->dma_handle);\n"
                "\tmemset(ring, 0, sizeof(*ring));\n"
                "}\n",
                "static void gpi_free_ring(struct gpi_ring *ring,\n"
                "\t\t\t  struct gpii *gpii)\n"
                "{\n"
                "\tif (!ring->pre_aligned)\n"
                "\t\treturn;\n"
                "\tdma_free_coherent(gpii->gpi_dev->dev, ring->alloc_size,\n"
                "\t\t\t  ring->pre_aligned, ring->dma_handle);\n"
                "\tmemset(ring, 0, sizeof(*ring));\n"
                "}\n",
            ),
            (
                "\tu64 len = elements * el_size;\n"
                "\tint bit;\n"
                "\n"
                "\t/* ring len must be power of 2 */\n",
                "\tu64 len = (u64)elements * el_size;\n"
                "\tint bit;\n"
                "\n"
                "\tif (!elements || !el_size)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* ring len must be power of 2 */\n",
            ),
            (
                "\twhile (rp != rp1) {\n"
                "\t\tgpi_event = rp1;\n"
                "\t\tchid = gpi_event->xfer_compl_event.chid;\n"
                "\t\ttype = gpi_event->xfer_compl_event.type;\n"
                "\t\tGPII_ERR(gpii, GPI_DBG_COMMON,\n"
                "\t\t  \"chid:%u type:0x%x %08x %08x %08x %08x\\n\", chid, type,\n"
                "\t\tgpi_event->gpi_ere.dword[0], gpi_event->gpi_ere.dword[1],\n"
                "\t\tgpi_event->gpi_ere.dword[2], gpi_event->gpi_ere.dword[3]);\n"
                "\t\trp1 += ev_ring->el_size;\n"
                "\t}\n",
                "\tfor (i = 0; rp1 && rp != rp1 && i < ev_ring->elements; i++) {\n"
                "\t\tgpi_event = rp1;\n"
                "\t\tchid = gpi_event->xfer_compl_event.chid;\n"
                "\t\ttype = gpi_event->xfer_compl_event.type;\n"
                "\t\tGPII_ERR(gpii, GPI_DBG_COMMON,\n"
                "\t\t  \"chid:%u type:0x%x %08x %08x %08x %08x\\n\", chid, type,\n"
                "\t\tgpi_event->gpi_ere.dword[0], gpi_event->gpi_ere.dword[1],\n"
                "\t\tgpi_event->gpi_ere.dword[2], gpi_event->gpi_ere.dword[3]);\n"
                "\t\trp1 += ev_ring->el_size;\n"
                "\t\tif (rp1 >= ev_ring->base + ev_ring->len)\n"
                "\t\t\trp1 = ev_ring->base;\n"
                "\t}\n",
            ),
            (
                "error_start_chan:\n"
                "\tfor (i = i - 1; i >= 0; i++) {\n"
                "\t\tgpi_send_cmd(gpii, gpii_chan, GPI_CH_CMD_STOP);\n"
                "\t\tgpi_send_cmd(gpii, gpii_chan, GPI_CH_CMD_RESET);\n"
                "\t}\n"
                "\ti = 2;\n"
                "error_alloc_chan:\n"
                "\tfor (i = i - 1; i >= 0; i--)\n"
                "\t\tgpi_reset_chan(gpii_chan, GPI_CH_CMD_DE_ALLOC);\n",
                "error_start_chan:\n"
                "\tfor (i = i - 1; i >= 0; i--) {\n"
                "\t\tgpi_send_cmd(gpii, &gpii->gpii_chan[i], GPI_CH_CMD_STOP);\n"
                "\t\tgpi_send_cmd(gpii, &gpii->gpii_chan[i], GPI_CH_CMD_RESET);\n"
                "\t}\n"
                "\ti = MAX_CHANNELS_PER_GPII;\n"
                "error_alloc_chan:\n"
                "\tfor (i = i - 1; i >= 0; i--)\n"
                "\t\tgpi_reset_chan(&gpii->gpii_chan[i], GPI_CH_CMD_DE_ALLOC);\n",
            ),
            (
                "\t/* wait for threads to complete out */\n"
                "\ttasklet_kill(&gpii->ev_task);\n"
                "\n"
                "\t/* send command to de allocate event ring */\n"
                "\tif (cur_state == ACTIVE_STATE)\n"
                "\t\tgpi_send_cmd(gpii, NULL, GPI_EV_CMD_DEALLOC);\n"
                "\n"
                "\tgpi_free_ring(&gpii->ev_ring, gpii);\n"
                "\n"
                "\t/* disable interrupts */\n"
                "\tif (cur_state == ACTIVE_STATE)\n"
                "\t\tgpi_disable_interrupts(gpii);\n",
                "\t/* send command to de allocate event ring */\n"
                "\tif (cur_state == ACTIVE_STATE) {\n"
                "\t\tgpi_send_cmd(gpii, NULL, GPI_EV_CMD_DEALLOC);\n"
                "\t\t/* disable interrupts before freeing ev_ring */\n"
                "\t\tgpi_disable_interrupts(gpii);\n"
                "\t}\n"
                "\n"
                "\t/* wait for threads to complete out */\n"
                "\ttasklet_kill(&gpii->ev_task);\n"
                "\n"
                "\tgpi_free_ring(&gpii->ev_ring, gpii);\n",
            ),
            (
                "\t/* debug purpose */\n"
                "\tgpi_dev_dbg[arr_idx++] = gpi_dev;\n",
                "\t/* debug purpose */\n"
                "\tif (arr_idx < ARRAY_SIZE(gpi_dev_dbg))\n"
                "\t\tgpi_dev_dbg[arr_idx++] = gpi_dev;\n",
            ),
            (
                "\tret = of_dma_controller_register(gpi_dev->dev->of_node,\n"
                "\t\t\t\t\t gpi_of_dma_xlate, gpi_dev);\n"
                "\tif (ret) {\n"
                "\t\tGPI_ERR(gpi_dev, \"of_dma_controller_reg failed ret:%d\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = of_dma_controller_register(gpi_dev->dev->of_node,\n"
                "\t\t\t\t\t gpi_of_dma_xlate, gpi_dev);\n"
                "\tif (ret) {\n"
                "\t\tGPI_ERR(gpi_dev, \"of_dma_controller_reg failed ret:%d\", ret);\n"
                "\t\tdma_async_device_unregister(&gpi_dev->dma_device);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tdebugfs_remove(pdentry);\n"
                "\treturn 0;\n"
                "}\n",
                "\tdebugfs_remove_recursive(gpi_dev->dentry);\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "static void __exit gpi_exit(void)\n"
                "{\n"
                "\tplatform_driver_unregister(&gpi_driver);\n"
                "}\n",
                "static void __exit gpi_exit(void)\n"
                "{\n"
                "\tplatform_driver_unregister(&gpi_driver);\n"
                "\tdebugfs_remove_recursive(pdentry);\n"
                "\tpdentry = NULL;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 15. drivers/misc/uid_sys_stats.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/misc/uid_sys_stats.c",
        "/* COS17_R5_UID_SYS_STATS_FIX */",
        "uid_sys_stats.c replace unsafe RCU while_each_thread with for_each_process_thread and fix uid_remove_write DoS loop",
        [
            (
                "\trcu_read_lock();\n"
                "\tdo_each_thread(temp, task) {\n"
                "\t\tuid = from_kuid_munged(user_ns, task_uid(task));\n"
                "\t\tif (!uid_entry || uid_entry->uid != uid)\n"
                "\t\t\tuid_entry = find_or_register_uid(uid);\n"
                "\t\tif (!uid_entry) {\n"
                "\t\t\trcu_read_unlock();\n"
                "\t\t\trt_mutex_unlock(&uid_lock);\n"
                "\t\t\tpr_err(\"%s: failed to find the uid_entry for uid %d\\n\",\n"
                "\t\t\t\t__func__, uid);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t\t/* avoid double accounting of dying threads */\n"
                "\t\tif (!(task->flags & PF_EXITING)) {\n"
                "\t\t\ttask_cputime_adjusted(task, &utime, &stime);\n"
                "\t\t\tuid_entry->active_utime += utime;\n"
                "\t\t\tuid_entry->active_stime += stime;\n"
                "\t\t}\n"
                "\t} while_each_thread(temp, task);\n"
                "\trcu_read_unlock();\n",
                "\trcu_read_lock(); /* COS17_R5_UID_SYS_STATS_FIX */\n"
                "\tfor_each_process_thread(temp, task) {\n"
                "\t\tuid = from_kuid_munged(user_ns, task_uid(task));\n"
                "\t\tif (!uid_entry || uid_entry->uid != uid)\n"
                "\t\t\tuid_entry = find_or_register_uid(uid);\n"
                "\t\tif (!uid_entry) {\n"
                "\t\t\trcu_read_unlock();\n"
                "\t\t\trt_mutex_unlock(&uid_lock);\n"
                "\t\t\tpr_err(\"%s: failed to find the uid_entry for uid %d\\n\",\n"
                "\t\t\t\t__func__, uid);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t\t/* avoid double accounting of dying threads */\n"
                "\t\tif (!(task->flags & PF_EXITING)) {\n"
                "\t\t\ttask_cputime_adjusted(task, &utime, &stime);\n"
                "\t\t\tuid_entry->active_utime += utime;\n"
                "\t\t\tuid_entry->active_stime += stime;\n"
                "\t\t}\n"
                "\t}\n"
                "\trcu_read_unlock();\n",
            ),
            (
                "\tstruct uid_entry *uid_entry;\n"
                "\tstruct hlist_node *tmp;\n"
                "\tchar uids[128];\n"
                "\tchar *start_uid, *end_uid = NULL;\n"
                "\tlong int uid_start = 0, uid_end = 0;\n",
                "\tstruct uid_entry *uid_entry;\n"
                "\tstruct hlist_node *tmp;\n"
                "\tchar uids[128];\n"
                "\tchar *start_uid, *end_uid = NULL;\n"
                "\tu32 uid_start = 0, uid_end = 0;\n"
                "\tunsigned int bkt;\n",
            ),
            (
                "\tif (kstrtol(start_uid, 10, &uid_start) != 0 ||\n"
                "\t\tkstrtol(end_uid, 10, &uid_end) != 0) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trt_mutex_lock(&uid_lock);\n"
                "\n"
                "\tfor (; uid_start <= uid_end; uid_start++) {\n"
                "\t\thash_for_each_possible_safe(hash_table, uid_entry, tmp,\n"
                "\t\t\t\t\t\t\thash, (uid_t)uid_start) {\n"
                "\t\t\tif (uid_start == uid_entry->uid) {\n"
                "\t\t\t\tremove_uid_tasks(uid_entry);\n"
                "\t\t\t\thash_del(&uid_entry->hash);\n"
                "\t\t\t\tkfree(uid_entry);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\trt_mutex_unlock(&uid_lock);\n",
                "\tif (kstrtou32(start_uid, 10, &uid_start) != 0 ||\n"
                "\t\tkstrtou32(end_uid, 10, &uid_end) != 0) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (uid_start > uid_end)\n"
                "\t\treturn count;\n"
                "\n"
                "\trt_mutex_lock(&uid_lock);\n"
                "\n"
                "\thash_for_each_safe(hash_table, bkt, tmp, uid_entry, hash) {\n"
                "\t\tif (uid_entry->uid >= uid_start &&\n"
                "\t\t    uid_entry->uid <= uid_end) {\n"
                "\t\t\tremove_uid_tasks(uid_entry);\n"
                "\t\t\thash_del(&uid_entry->hash);\n"
                "\t\t\tkfree(uid_entry);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\trt_mutex_unlock(&uid_lock);\n",
            ),
            (
                "\trcu_read_lock();\n"
                "\tdo_each_thread(temp, task) {\n"
                "\t\tuid = from_kuid_munged(user_ns, task_uid(task));\n"
                "\t\tif (!uid_entry || uid_entry->uid != uid)\n"
                "\t\t\tuid_entry = find_or_register_uid(uid);\n"
                "\t\tif (!uid_entry)\n"
                "\t\t\tcontinue;\n"
                "\t\tadd_uid_io_stats(uid_entry, task, UID_STATE_TOTAL_CURR);\n"
                "\t} while_each_thread(temp, task);\n"
                "\trcu_read_unlock();\n",
                "\trcu_read_lock();\n"
                "\tfor_each_process_thread(temp, task) {\n"
                "\t\tuid = from_kuid_munged(user_ns, task_uid(task));\n"
                "\t\tif (!uid_entry || uid_entry->uid != uid)\n"
                "\t\t\tuid_entry = find_or_register_uid(uid);\n"
                "\t\tif (!uid_entry)\n"
                "\t\t\tcontinue;\n"
                "\t\tadd_uid_io_stats(uid_entry, task, UID_STATE_TOTAL_CURR);\n"
                "\t}\n"
                "\trcu_read_unlock();\n",
            ),
            (
                "\trcu_read_lock();\n"
                "\tdo_each_thread(temp, task) {\n"
                "\t\tif (from_kuid_munged(user_ns, task_uid(task)) != uid_entry->uid)\n"
                "\t\t\tcontinue;\n"
                "\t\tadd_uid_io_stats(uid_entry, task, UID_STATE_TOTAL_CURR);\n"
                "\t} while_each_thread(temp, task);\n"
                "\trcu_read_unlock();\n",
                "\trcu_read_lock();\n"
                "\tfor_each_process_thread(temp, task) {\n"
                "\t\tif (from_kuid_munged(user_ns, task_uid(task)) != uid_entry->uid)\n"
                "\t\t\tcontinue;\n"
                "\t\tadd_uid_io_stats(uid_entry, task, UID_STATE_TOTAL_CURR);\n"
                "\t}\n"
                "\trcu_read_unlock();\n",
            ),
        ],
    )

    # =========================================================================
    # 16. drivers/misc/compat_qseecom.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/misc/compat_qseecom.c",
        "/* COS17_R5_COMPAT_QSEECOM_FIX */",
        "compat_qseecom.c convert positive copy_in_user byte counts into -EFAULT across 5 compat helpers",
        [
            (
                "\terr |= copy_in_user(data->img_name, data32->img_name,\n"
                "\t\t\t\tMAX_APP_NAME_SIZE);\n"
                "\terr |= get_user(app_arch, &data32->app_arch);\n"
                "\terr |= put_user(app_arch, &data->app_arch);\n"
                "\terr |= get_user(app_id, &data32->app_id);\n"
                "\terr |= put_user(app_id, &data->app_id);\n"
                "\treturn err;\n",
                "\terr |= copy_in_user(data->img_name, data32->img_name,\n"
                "\t\t\t\tMAX_APP_NAME_SIZE);\n"
                "\terr |= get_user(app_arch, &data32->app_arch);\n"
                "\terr |= put_user(app_arch, &data->app_arch);\n"
                "\terr |= get_user(app_id, &data32->app_id);\n"
                "\terr |= put_user(app_id, &data->app_id);\n"
                "\treturn err ? -EFAULT : 0; /* COS17_R5_COMPAT_QSEECOM_FIX */\n",
            ),
            (
                "\terr = copy_in_user(data->hash32, data32->hash32, QSEECOM_HASH_SIZE);\n"
                "\terr |= get_user(usage, &data32->usage);\n"
                "\terr |= put_user(usage, &data->usage);\n"
                "\n"
                "\treturn err;\n",
                "\terr = copy_in_user(data->hash32, data32->hash32, QSEECOM_HASH_SIZE);\n"
                "\terr |= get_user(usage, &data32->usage);\n"
                "\terr |= put_user(usage, &data->usage);\n"
                "\n"
                "\treturn err ? -EFAULT : 0;\n",
            ),
            (
                "\terr = copy_in_user(data->current_hash32, data32->current_hash32,\n"
                "\t\t\t\tQSEECOM_HASH_SIZE);\n"
                "\terr |= copy_in_user(data->new_hash32, data32->new_hash32,\n"
                "\t\t\t\tQSEECOM_HASH_SIZE);\n"
                "\terr |= get_user(usage, &data32->usage);\n"
                "\terr |= put_user(usage, &data->usage);\n"
                "\n"
                "\treturn err;\n",
                "\terr = copy_in_user(data->current_hash32, data32->current_hash32,\n"
                "\t\t\t\tQSEECOM_HASH_SIZE);\n"
                "\terr |= copy_in_user(data->new_hash32, data32->new_hash32,\n"
                "\t\t\t\tQSEECOM_HASH_SIZE);\n"
                "\terr |= get_user(usage, &data32->usage);\n"
                "\terr |= put_user(usage, &data->usage);\n"
                "\n"
                "\treturn err ? -EFAULT : 0;\n",
            ),
            (
                "\terr |= copy_in_user(data->digest, data32->digest,\n"
                "\t\t\t\tSHA256_DIGEST_LENGTH);\n"
                "\treturn err;\n",
                "\terr |= copy_in_user(data->digest, data32->digest,\n"
                "\t\t\t\tSHA256_DIGEST_LENGTH);\n"
                "\treturn err ? -EFAULT : 0;\n",
            ),
            (
                "\terr |= put_user(app_id, &data32->app_id);\n"
                "\treturn err;\n"
                "}\n"
                "\n"
                "static int compat_put_qseecom_qseos_version_req(\n",
                "\terr |= put_user(app_id, &data32->app_id);\n"
                "\treturn err ? -EFAULT : 0;\n"
                "}\n"
                "\n"
                "static int compat_put_qseecom_qseos_version_req(\n",
            ),
        ],
    )

    # =========================================================================
    # 17. drivers/misc/hdcp_qseecom.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/misc/hdcp_qseecom.c",
        "/* COS17_R5_HDCP_QSEECOM_FIX */",
        "hdcp_qseecom.c fix sbuf/stream_id NULL checks, app_start unwind leak, ctxhandle, rx msg bounds, and bitmask/rc bugs",
        [
            (
                "\tif (!handle->qseecom_handle) { \\\n"
                "\t\tpr_err(\"invalid qseecom_handle while processing %s\\n\", #x); \\\n"
                "\t\trc = -EINVAL; \\\n"
                "\t\tgoto error; \\\n"
                "\t} \\\n",
                "\tif (!handle->qseecom_handle || !handle->qseecom_handle->sbuf) { /* COS17_R5_HDCP_QSEECOM_FIX */ \\\n"
                "\t\tpr_err(\"invalid qseecom_handle while processing %s\\n\", #x); \\\n"
                "\t\trc = -EINVAL; \\\n"
                "\t\tgoto error; \\\n"
                "\t} \\\n",
            ),
            (
                "\trc = hdcp2_app_load(handle);\n"
                "\tif (rc)\n"
                "\t\tgoto error;\n"
                "\n"
                "\tif (!handle->legacy_app) {\n"
                "\t\trc = hdcp2_app_session_init(handle);\n"
                "\t\tif (rc)\n"
                "\t\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tif (handle->tx_init == NULL) {\n"
                "\t\tpr_err(\"invalid txmtr init function pointer\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\trc = handle->tx_init(handle);\n"
                "\n"
                "error:\n"
                "\treturn rc;\n",
                "\trc = hdcp2_app_load(handle);\n"
                "\tif (rc)\n"
                "\t\tgoto error;\n"
                "\n"
                "\tif (!handle->legacy_app) {\n"
                "\t\trc = hdcp2_app_session_init(handle);\n"
                "\t\tif (rc)\n"
                "\t\t\tgoto err_unload;\n"
                "\t}\n"
                "\n"
                "\tif (handle->tx_init == NULL) {\n"
                "\t\tpr_err(\"invalid txmtr init function pointer\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err_deinit_session;\n"
                "\t}\n"
                "\n"
                "\trc = handle->tx_init(handle);\n"
                "\tif (rc)\n"
                "\t\tgoto err_deinit_session;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_deinit_session:\n"
                "\tif (!handle->legacy_app)\n"
                "\t\thdcp2_app_session_deinit(handle);\n"
                "err_unload:\n"
                "\thdcp2_app_unload(handle);\n"
                "error:\n"
                "\treturn rc;\n",
            ),
            (
                "\tif (!handle->app_data.request.data) {\n"
                "\t\tpr_err(\"invalid request buffer\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tif (!handle->app_data.request.data ||\n"
                "\t    handle->app_data.request.length > MAX_RX_MESSAGE_SIZE) {\n"
                "\t\tpr_err(\"invalid request buffer or length %u\\n\",\n"
                "\t\t       handle->app_data.request.length);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\thdcp2_app_init_var(send_timeout);\n"
                "\n"
                "\trc = hdcp2_app_process_cmd(send_timeout);\n",
                "\thdcp2_app_init_var(send_timeout);\n"
                "\n"
                "\treq_buf->ctxhandle = handle->tz_ctxhandle;\n"
                "\n"
                "\trc = hdcp2_app_process_cmd(send_timeout);\n",
            ),
            (
                "\thdcp2_app_init_var(force_encryption);\n"
                "\tif (handle->hdcp_state == HDCP_STATE_AUTHENTICATED)\n"
                "\t\tmsleep(SLEEP_FORCE_ENCRYPTION_MS);\n"
                "\n"
                "\treq_buf->ctxhandle = handle->tz_ctxhandle;\n"
                "\treq_buf->enable = enable;\n"
                "\n"
                "\trc = hdcp2_app_process_cmd(force_encryption);\n"
                "\tif (rc || (rsp_buf->commandid != hdcp_cmd_force_encryption))\n"
                "\t\tgoto error;\n",
                "\thdcp2_app_init_var(force_encryption);\n"
                "\tif (handle->hdcp_state & HDCP_STATE_AUTHENTICATED)\n"
                "\t\tmsleep(SLEEP_FORCE_ENCRYPTION_MS);\n"
                "\n"
                "\treq_buf->ctxhandle = handle->tz_ctxhandle;\n"
                "\treq_buf->enable = enable;\n"
                "\n"
                "\trc = hdcp2_app_process_cmd(force_encryption);\n"
                "\tif (rc)\n"
                "\t\tgoto error;\n"
                "\tif (rsp_buf->commandid != hdcp_cmd_force_encryption) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\tcase HDCP2_CMD_STOP:\n"
                "\t\trc = hdcp2_app_stop(handle);\n"
                "\tdefault:\n"
                "\t\tgoto error;\n",
                "\tcase HDCP2_CMD_STOP:\n"
                "\t\trc = hdcp2_app_stop(handle);\n"
                "\t\tgoto error;\n"
                "\tdefault:\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n",
            ),
            (
                "int hdcp2_open_stream(void *ctx, uint8_t vc_payload_id, uint8_t stream_number,\n"
                "\t\tuint32_t *stream_id)\n"
                "{\n"
                "\tstruct hdcp2_handle *handle = NULL;\n"
                "\n"
                "\tif (!ctx) {\n",
                "int hdcp2_open_stream(void *ctx, uint8_t vc_payload_id, uint8_t stream_number,\n"
                "\t\tuint32_t *stream_id)\n"
                "{\n"
                "\tstruct hdcp2_handle *handle = NULL;\n"
                "\n"
                "\tif (!ctx || !stream_id) {\n",
            ),
            (
                "static int hdcp1_app_load(struct hdcp1_handle *handle)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!handle) {\n"
                "\t\tpr_err(\"invalid handle\\n\");\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "static int hdcp1_app_load(struct hdcp1_handle *handle)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!handle) {\n"
                "\t\tpr_err(\"invalid handle\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 18. drivers/misc/qseecom.c (preserves all 3 existing COS17_* markers)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/misc/qseecom.c",
        "/* COS17_R5_QSEECOM_FIX */",
        "qseecom.c fix incomplete_cmd loop/clk, union type confusion, fw OOB, uint32 entries, open/release/shutdown leaks & cursor panic, EFAULT, bus teardown UAF",
        [
            (
                "\tif (req_mode > HIGH) {\n"
                "\t\tpr_err(\"Invalid bandwidth mode (%d)\\n\", req_mode);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (req_mode < INACTIVE || req_mode > HIGH) { /* COS17_R5_QSEECOM_FIX */\n"
                "\t\tpr_err(\"Invalid bandwidth mode (%d)\\n\", req_mode);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tstruct sglist_info *table = NULL;\n"
                "\n"
                "\tqseecom.app_block_ref_cnt++;\n"
                "\twhile (resp->result == QSEOS_RESULT_INCOMPLETE) {\n",
                "\tstruct sglist_info *table = NULL;\n"
                "\tbool clk_enabled = false;\n"
                "\n"
                "\tqseecom.app_block_ref_cnt++;\n"
                "\twhile (ret == 0 && resp->result == QSEOS_RESULT_INCOMPLETE) {\n"
                "\t\tclk_enabled = false;\n",
            ),
            (
                "\t\tif ((lstnr == RPMB_SERVICE) || (lstnr == SSD_SERVICE)) {\n"
                "\t\t\tret = __qseecom_enable_clk(CLK_QSEE);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t}\n",
                "\t\tif ((lstnr == RPMB_SERVICE) || (lstnr == SSD_SERVICE)) {\n"
                "\t\t\tret = __qseecom_enable_clk(CLK_QSEE);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\tclk_enabled = true;\n"
                "\t\t}\n",
            ),
            (
                "exit:\n"
                "\t\tmutex_unlock(&listener_access_lock);\n"
                "\t\tif ((lstnr == RPMB_SERVICE) || (lstnr == SSD_SERVICE))\n"
                "\t\t\t__qseecom_disable_clk(CLK_QSEE);\n",
                "exit:\n"
                "\t\tmutex_unlock(&listener_access_lock);\n"
                "\t\tif (clk_enabled)\n"
                "\t\t\t__qseecom_disable_clk(CLK_QSEE);\n",
            ),
            (
                "\tstruct sglist_info *table = NULL;\n"
                "\n"
                "\twhile (ret == 0 && resp->result == QSEOS_RESULT_INCOMPLETE) {\n",
                "\tstruct sglist_info *table = NULL;\n"
                "\tbool clk_enabled = false;\n"
                "\n"
                "\twhile (ret == 0 && resp->result == QSEOS_RESULT_INCOMPLETE) {\n"
                "\t\tclk_enabled = false;\n",
            ),
            (
                "\t\tif (lstnr == RPMB_SERVICE) {\n"
                "\t\t\tret = __qseecom_enable_clk(CLK_QSEE);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t}\n",
                "\t\tif (lstnr == RPMB_SERVICE) {\n"
                "\t\t\tret = __qseecom_enable_clk(CLK_QSEE);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\tclk_enabled = true;\n"
                "\t\t}\n",
            ),
            (
                "exit:\n"
                "\t\tmutex_unlock(&listener_access_lock);\n"
                "\t\tif (lstnr == RPMB_SERVICE)\n"
                "\t\t\t__qseecom_disable_clk(CLK_QSEE);\n",
                "exit:\n"
                "\t\tmutex_unlock(&listener_access_lock);\n"
                "\t\tif (clk_enabled)\n"
                "\t\t\t__qseecom_disable_clk(CLK_QSEE);\n",
            ),
            (
                "\t\tentry = kmalloc(sizeof(*entry), GFP_KERNEL);\n"
                "\t\tif (!entry) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto loadapp_err;\n"
                "\t\t}\n",
                "\t\tentry = kmalloc(sizeof(*entry), GFP_KERNEL);\n"
                "\t\tif (!entry) {\n"
                "\t\t\t__qseecom_unload_app(data, app_id);\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto loadapp_err;\n"
                "\t\t}\n",
            ),
            (
                "\tif (copy_to_user(argp, &load_img_req, sizeof(load_img_req))) {\n"
                "\t\tpr_err(\"copy_to_user failed\\n\");\n"
                "\t\tret = -EFAULT;\n"
                "\t\tif (first_time) {\n"
                "\t\t\tspin_lock_irqsave(\n"
                "\t\t\t\t&qseecom.registered_app_list_lock, flags);\n"
                "\t\t\tlist_del(&entry->list);\n"
                "\t\t\tspin_unlock_irqrestore(\n"
                "\t\t\t\t&qseecom.registered_app_list_lock, flags);\n"
                "\t\t\tkzfree(entry);\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (copy_to_user(argp, &load_img_req, sizeof(load_img_req))) {\n"
                "\t\tpr_err(\"copy_to_user failed\\n\");\n"
                "\t\tret = -EFAULT;\n"
                "\t\tif (first_time) {\n"
                "\t\t\tspin_lock_irqsave(\n"
                "\t\t\t\t&qseecom.registered_app_list_lock, flags);\n"
                "\t\t\tlist_del(&entry->list);\n"
                "\t\t\tspin_unlock_irqrestore(\n"
                "\t\t\t\t&qseecom.registered_app_list_lock, flags);\n"
                "\t\t\tkzfree(entry);\n"
                "\t\t\t__qseecom_unload_app(data, app_id);\n"
                "\t\t\tdata->client.app_id = 0;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\tif (sg_ptr->nents > QSEECOM_MAX_SG_ENTRY) {\n"
                "\t\t\tpr_warn(\"Num of scattered entries\\n\");\n"
                "\t\t\tpr_warn(\" (%d) is greater than %d\\n\",\n"
                "\t\t\t\tsg_ptr->nents, QSEECOM_MAX_SG_ENTRY);\n"
                "\t\t\tif (cleanup) {\n",
                "\t\tif (sg_ptr->nents > QSEECOM_MAX_SG_ENTRY) {\n"
                "\t\t\tif (data->type != QSEECOM_CLIENT_APP)\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\tpr_warn(\"Num of scattered entries\\n\");\n"
                "\t\t\tpr_warn(\" (%d) is greater than %d\\n\",\n"
                "\t\t\t\tsg_ptr->nents, QSEECOM_MAX_SG_ENTRY);\n"
                "\t\t\tif (cleanup) {\n",
            ),
            (
                "err:\n"
                "\tfor (i = 0; i < MAX_ION_FD; i++) {\n"
                "\t\tif (data->client.sec_buf_fd[i].is_sec_buf_fd &&\n"
                "\t\t\tdata->client.sec_buf_fd[i].vbase) {\n"
                "\t\t\tdma_free_coherent(qseecom.dev,\n"
                "\t\t\t\tdata->client.sec_buf_fd[i].size,\n"
                "\t\t\t\tdata->client.sec_buf_fd[i].vbase,\n"
                "\t\t\t\tdata->client.sec_buf_fd[i].pbase);\n"
                "\t\t\tmemset(&data->client.sec_buf_fd[i], 0,\n"
                "\t\t\t\tsizeof(data->client.sec_buf_fd[i]));\n"
                "\t\t}\n"
                "\t}\n",
                "err:\n"
                "\tif (data->type == QSEECOM_CLIENT_APP) {\n"
                "\t\tfor (i = 0; i < MAX_ION_FD; i++) {\n"
                "\t\t\tif (data->client.sec_buf_fd[i].is_sec_buf_fd &&\n"
                "\t\t\t\tdata->client.sec_buf_fd[i].vbase) {\n"
                "\t\t\t\tdma_free_coherent(qseecom.dev,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].size,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].vbase,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].pbase);\n"
                "\t\t\t\tmemset(&data->client.sec_buf_fd[i], 0,\n"
                "\t\t\t\t\tsizeof(data->client.sec_buf_fd[i]));\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\tret = __qseecom_send_cmd(data, &send_cmd_req, true);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto out;\n"
                "\t\tret = __qseecom_update_cmd_buf_64(&req, true, data);\n",
                "\t\tret = __qseecom_send_cmd(data, &send_cmd_req, true);\n"
                "\t\tif (ret) {\n"
                "\t\t\t__qseecom_update_cmd_buf_64(&req, true, data);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tret = __qseecom_update_cmd_buf_64(&req, true, data);\n",
            ),
            (
                "\tstruct elf64_hdr *ehdr64;\n"
                "\n"
                "\tapp_arch = *(unsigned char *)(fw_entry->data + EI_CLASS);\n",
                "\tstruct elf64_hdr *ehdr64;\n"
                "\n"
                "\tif (fw_entry->size <= EI_CLASS)\n"
                "\t\treturn false;\n"
                "\tapp_arch = *(unsigned char *)(fw_entry->data + EI_CLASS);\n",
            ),
            (
                "\tload_req->img_len = fw_entry->size;\n"
                "\tif (load_req->img_len > fw_size) {\n",
                "\tif (!__qseecom_is_fw_image_valid(fw_entry)) {\n"
                "\t\tret = -EIO;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tload_req->img_len = fw_entry->size;\n"
                "\tif (load_req->img_len > fw_size) {\n",
            ),
            (
                "\tcase QSEOS_RESULT_FAILURE:\n"
                "\t\tpr_err(\"scm call failed with response QSEOS_RESULT FAILURE\\n\");\n"
                "\t\tbreak;\n",
                "\tcase QSEOS_RESULT_FAILURE:\n"
                "\t\tpr_err(\"scm call failed with response QSEOS_RESULT FAILURE\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tbreak;\n",
            ),
            (
                "\t\tcase QSEOS_RESULT_FAILURE:\n"
                "\t\t\tpr_err(\"scm fail resp.result QSEOS_RESULT FAILURE\\n\");\n"
                "\t\t\tbreak;\n",
                "\t\tcase QSEOS_RESULT_FAILURE:\n"
                "\t\t\tpr_err(\"scm fail resp.result QSEOS_RESULT FAILURE\\n\");\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tbreak;\n",
            ),
            (
                "\tif (!app_name) {\n"
                "\t\tpr_err(\"failed to get the app name\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!handle || !app_name) {\n"
                "\t\tpr_err(\"failed to get the app name or handle\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tspin_lock_irqsave(&qseecom.registered_kclient_list_lock, flags);\n"
                "\tlist_for_each_entry(kclient, &qseecom.registered_kclient_list_head,\n"
                "\t\t\t\tlist) {\n"
                "\t\tif (kclient->handle == (*handle)) {\n"
                "\t\t\tlist_del(&kclient->list);\n"
                "\t\t\tfound_handle = true;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&qseecom.registered_kclient_list_lock, flags);\n"
                "\tif (!found_handle)\n"
                "\t\tpr_err(\"Unable to find the handle, exiting\\n\");\n"
                "\telse\n"
                "\t\tret = qseecom_unload_app(data, false);\n",
                "\tspin_lock_irqsave(&qseecom.registered_kclient_list_lock, flags);\n"
                "\tlist_for_each_entry(kclient, &qseecom.registered_kclient_list_head,\n"
                "\t\t\t\tlist) {\n"
                "\t\tif (kclient->handle == (*handle)) {\n"
                "\t\t\tfound_handle = true;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&qseecom.registered_kclient_list_lock, flags);\n"
                "\tif (!found_handle) {\n"
                "\t\tpr_err(\"Unable to find the handle, exiting\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t} else {\n"
                "\t\tret = qseecom_unload_app(data, false);\n"
                "\t\tif (ret == 0) {\n"
                "\t\t\tspin_lock_irqsave(&qseecom.registered_kclient_list_lock,\n"
                "\t\t\t\t\t  flags);\n"
                "\t\t\tlist_del(&kclient->list);\n"
                "\t\t\tspin_unlock_irqrestore(&qseecom.registered_kclient_list_lock,\n"
                "\t\t\t\t\t       flags);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (qseecom.qsee.instance != qseecom.ce_drv.instance) {\n"
                "\t\tret = __qseecom_enable_clk(CLK_CE_DRV);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n",
                "\tif (qseecom.qsee.instance != qseecom.ce_drv.instance) {\n"
                "\t\tret = __qseecom_enable_clk(CLK_CE_DRV);\n"
                "\t\tif (ret) {\n"
                "\t\t\t__qseecom_disable_clk(CLK_QSEE);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tstruct qseecom_key_select_ireq set_key_ireq;\n"
                "\tuint32_t entries = 0;\n",
                "\tstruct qseecom_key_select_ireq set_key_ireq;\n"
                "\tint entries = 0;\n",
            ),
            (
                "\tstruct qseecom_key_select_ireq clear_key_ireq;\n"
                "\tuint32_t entries = 0;\n",
                "\tstruct qseecom_key_select_ireq clear_key_ireq;\n"
                "\tint entries = 0;\n",
            ),
            (
                "\t\t\t\tpr_err(\"Invalid offset/req len 0x%x/0x%x\\n\",\n"
                "\t\t\t\t\treq->req_len,\n"
                "\t\t\t\t\treq->ifd_data[i].cmd_buf_offset);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tupdate = (uint32_t *)((char *) req->req_ptr +\n"
                "\t\t\t\treq->ifd_data[i].cmd_buf_offset);\n"
                "\t\t\tif (!update) {\n"
                "\t\t\t\tpr_err(\"update pointer is NULL\\n\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n",
                "\t\t\t\tpr_err(\"Invalid offset/req len 0x%x/0x%x\\n\",\n"
                "\t\t\t\t\treq->req_len,\n"
                "\t\t\t\t\treq->ifd_data[i].cmd_buf_offset);\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\t}\n"
                "\t\t\tupdate = (uint32_t *)((char *) req->req_ptr +\n"
                "\t\t\t\treq->ifd_data[i].cmd_buf_offset);\n"
                "\t\t\tif (!update) {\n"
                "\t\t\t\tpr_err(\"update pointer is NULL\\n\");\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\t}\n",
            ),
            (
                "err:\n"
                "\tif (!IS_ERR_OR_NULL(sg_ptr)) {\n"
                "\t\tqseecom_dmabuf_unmap(sg_ptr, attach, dmabuf);\n"
                "\t\tMAKE_NULL(sg_ptr, attach, dmabuf);\n"
                "\t}\n"
                "\treturn -ENOMEM;\n"
                "}\n"
                "\n"
                "static int __qseecom_qteec_issue_cmd(",
                "err:\n"
                "\tif (data->type == QSEECOM_CLIENT_APP) {\n"
                "\t\tfor (i = 0; i < MAX_ION_FD; i++) {\n"
                "\t\t\tif (data->client.sec_buf_fd[i].is_sec_buf_fd &&\n"
                "\t\t\t    data->client.sec_buf_fd[i].vbase) {\n"
                "\t\t\t\tdma_free_coherent(qseecom.dev,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].size,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].vbase,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].pbase);\n"
                "\t\t\t\tmemset(&data->client.sec_buf_fd[i], 0,\n"
                "\t\t\t\t\tsizeof(data->client.sec_buf_fd[i]));\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (!IS_ERR_OR_NULL(sg_ptr)) {\n"
                "\t\tqseecom_dmabuf_unmap(sg_ptr, attach, dmabuf);\n"
                "\t\tMAKE_NULL(sg_ptr, attach, dmabuf);\n"
                "\t}\n"
                "\treturn ret ? ret : -ENOMEM;\n"
                "}\n"
                "\n"
                "static int __qseecom_qteec_issue_cmd(",
            ),
            (
                "\t\tatomic_dec(&data->ioctl_count);\n"
                "\t\twake_up_all(&data->abort_wq);\n"
                "\t\tmutex_unlock(&app_access_lock);\n"
                "\t\tif (ret)\n"
                "\t\t\tpr_err(\"failed qseecom_send_cmd: %d\\n\", ret);\n"
                "\t\t__qseecom_clean_data_sglistinfo(data);\n",
                "\t\t__qseecom_clean_data_sglistinfo(data);\n"
                "\t\tatomic_dec(&data->ioctl_count);\n"
                "\t\twake_up_all(&data->abort_wq);\n"
                "\t\tmutex_unlock(&app_access_lock);\n"
                "\t\tif (ret)\n"
                "\t\t\tpr_err(\"failed qseecom_send_cmd: %d\\n\", ret);\n",
            ),
            (
                "\t\tatomic_dec(&data->ioctl_count);\n"
                "\t\twake_up_all(&data->abort_wq);\n"
                "\t\tmutex_unlock(&app_access_lock);\n"
                "\t\tif (ret)\n"
                "\t\t\tpr_err(\"failed open_session_cmd: %d\\n\", ret);\n"
                "\t\t__qseecom_clean_data_sglistinfo(data);\n",
                "\t\t__qseecom_clean_data_sglistinfo(data);\n"
                "\t\tatomic_dec(&data->ioctl_count);\n"
                "\t\twake_up_all(&data->abort_wq);\n"
                "\t\tmutex_unlock(&app_access_lock);\n"
                "\t\tif (ret)\n"
                "\t\t\tpr_err(\"failed open_session_cmd: %d\\n\", ret);\n",
            ),
            (
                "\t\tatomic_dec(&data->ioctl_count);\n"
                "\t\twake_up_all(&data->abort_wq);\n"
                "\t\tmutex_unlock(&app_access_lock);\n"
                "\t\tif (ret)\n"
                "\t\t\tpr_err(\"failed Invoke cmd: %d\\n\", ret);\n"
                "\t\t__qseecom_clean_data_sglistinfo(data);\n",
                "\t\t__qseecom_clean_data_sglistinfo(data);\n"
                "\t\tatomic_dec(&data->ioctl_count);\n"
                "\t\twake_up_all(&data->abort_wq);\n"
                "\t\tmutex_unlock(&app_access_lock);\n"
                "\t\tif (ret)\n"
                "\t\t\tpr_err(\"failed Invoke cmd: %d\\n\", ret);\n",
            ),
            (
                "\tif (!data->sglistinfo_ptr)\n"
                "\t\treturn -ENOMEM;\n"
                "\treturn ret;\n"
                "}\n",
                "\tif (!data->sglistinfo_ptr) {\n"
                "\t\tfile->private_data = NULL;\n"
                "\t\tkfree(data);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "\t\tcase QSEECOM_CLIENT_APP:\n"
                "\t\t\tpr_debug(\"release app %d (%s)\\n\",\n"
                "\t\t\t\tdata->client.app_id, data->client.app_name);\n"
                "\t\t\tif (data->client.app_id) {\n"
                "\t\t\t\tfree_private_data = false;\n"
                "\t\t\t\tmutex_lock(&unload_app_pending_list_lock);\n"
                "\t\t\t\tret = qseecom_prepare_unload_app(data);\n"
                "\t\t\t\tmutex_unlock(&unload_app_pending_list_lock);\n"
                "\t\t\t\t__wakeup_unload_app_kthread();\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n",
                "\t\tcase QSEECOM_CLIENT_APP:\n"
                "\t\t\tpr_debug(\"release app %d (%s)\\n\",\n"
                "\t\t\t\tdata->client.app_id, data->client.app_name);\n"
                "\t\t\tif (data->client.app_id) {\n"
                "\t\t\t\tmutex_lock(&unload_app_pending_list_lock);\n"
                "\t\t\t\tret = qseecom_prepare_unload_app(data);\n"
                "\t\t\t\tmutex_unlock(&unload_app_pending_list_lock);\n"
                "\t\t\t\tif (!ret) {\n"
                "\t\t\t\t\tfree_private_data = false;\n"
                "\t\t\t\t\t__wakeup_unload_app_kthread();\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tif (free_private_data && data->client.dmabuf) {\n"
                "\t\t\t\tqseecom_vaddr_unmap(data->client.sb_virt,\n"
                "\t\t\t\t\tdata->client.sgt, data->client.attach,\n"
                "\t\t\t\t\tdata->client.dmabuf);\n"
                "\t\t\t\tMAKE_NULL(data->client.sgt, data->client.attach,\n"
                "\t\t\t\t\tdata->client.dmabuf);\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n",
            ),
            (
                "\tret = copy_from_user(pinfo, argp,\n"
                "\t\t\t\tsizeof(struct qseecom_ce_info_req));\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"copy_from_user failed\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = copy_from_user(pinfo, argp,\n"
                "\t\t\t\tsizeof(struct qseecom_ce_info_req));\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"copy_from_user failed\\n\");\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\tbool found = false;\n"
                "\n"
                "\tret = copy_from_user(pinfo, argp,\n"
                "\t\t\t\tsizeof(struct qseecom_ce_info_req));\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n",
                "\tbool found = false;\n"
                "\n"
                "\tret = copy_from_user(pinfo, argp,\n"
                "\t\t\t\tsizeof(struct qseecom_ce_info_req));\n"
                "\tif (ret)\n"
                "\t\treturn -EFAULT;\n",
            ),
            (
                "\tstruct qseecom_ce_pipe_entry *pce_entry;\n"
                "\n"
                "\tret = copy_from_user(pinfo, argp,\n"
                "\t\t\t\tsizeof(struct qseecom_ce_info_req));\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n",
                "\tstruct qseecom_ce_pipe_entry *pce_entry;\n"
                "\n"
                "\tret = copy_from_user(pinfo, argp,\n"
                "\t\t\t\tsizeof(struct qseecom_ce_info_req));\n"
                "\tif (ret)\n"
                "\t\treturn -EFAULT;\n",
            ),
            (
                "\tqseecom_bus_scale_update_request(qseecom.qsee_perf_client, 0);\n"
                "\ticc_put(qseecom.icc_path);\n"
                "\tcancel_work_sync(&qseecom.bw_inactive_req_ws);\n"
                "\tdel_timer_sync(&qseecom.bw_scale_down_timer);\n",
                "\tdel_timer_sync(&qseecom.bw_scale_down_timer);\n"
                "\tcancel_work_sync(&qseecom.bw_inactive_req_ws);\n"
                "\tqseecom_bus_scale_update_request(qseecom.qsee_perf_client, 0);\n"
                "\ticc_put(qseecom.icc_path);\n",
            ),
            (
                "\tif (rc) {\n"
                "\t\tpr_err(\"Failed to initialize reserved mem, ret %d\\n\", rc);\n"
                "\t\tgoto exit_del_cdev;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "exit_del_cdev:\n"
                "\tcdev_del(&qseecom.cdev);\n",
                "\tif (rc) {\n"
                "\t\tpr_err(\"Failed to initialize reserved mem, ret %d\\n\", rc);\n"
                "\t\tkfree(qseecom.dev->dma_parms);\n"
                "\t\tqseecom.dev->dma_parms = NULL;\n"
                "\t\tgoto exit_del_cdev;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "exit_del_cdev:\n"
                "\tcdev_del(&qseecom.cdev);\n",
            ),
            (
                "\trmem = of_reserved_mem_lookup(node);\n"
                "\tif (!rmem) {\n"
                "\t\tpr_err(\"unable to acquire memory-region of heap %d\\n\", heapid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\trmem = of_reserved_mem_lookup(node);\n"
                "\tif (!rmem) {\n"
                "\t\tpr_err(\"unable to acquire memory-region of heap %d\\n\", heapid);\n"
                "\t\tof_node_put(node);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tdel_timer_sync(&(qseecom.bw_scale_down_timer));\n"
                "\tqseecom.timer_running = false;\n"
                "\n"
                "\tmutex_unlock(&clk_access_lock);\n",
                "\tif (qseecom.support_bus_scaling) {\n"
                "\t\tdel_timer_sync(&(qseecom.bw_scale_down_timer));\n"
                "\t\tqseecom.timer_running = false;\n"
                "\t}\n"
                "\n"
                "\tmutex_unlock(&clk_access_lock);\n",
            ),
            (
                "\tif (qclk->clk_access_cnt || qseecom.cumulative_mode) {\n"
                "\t\tqseecom.bw_scale_down_timer.expires = jiffies +\n",
                "\tif (qseecom.support_bus_scaling &&\n"
                "\t    (qclk->clk_access_cnt || qseecom.cumulative_mode)) {\n"
                "\t\tqseecom.bw_scale_down_timer.expires = jiffies +\n",
            ),
        ],
    )

    # =========================================================================
    # 19. drivers/misc/sram.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/misc/sram.c",
        "/* COS17_R5_SRAM_FIX */",
        "sram.c fix exported bin_file leak on protect_exec failure and unchecked clk_prepare_enable",
        [
            (
                "\tif (block->protect_exec) {\n"
                "\t\tret = sram_check_protect_exec(sram, block, part);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\n"
                "\t\tret = sram_add_pool(sram, block, start, part);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\n"
                "\t\tsram_add_protect_exec(part);\n"
                "\t}\n",
                "\tif (block->protect_exec) { /* COS17_R5_SRAM_FIX */\n"
                "\t\tret = sram_check_protect_exec(sram, block, part);\n"
                "\t\tif (ret) {\n"
                "\t\t\tif (block->export)\n"
                "\t\t\t\tdevice_remove_bin_file(sram->dev, &part->battr);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = sram_add_pool(sram, block, start, part);\n"
                "\t\tif (ret) {\n"
                "\t\t\tif (block->export)\n"
                "\t\t\t\tdevice_remove_bin_file(sram->dev, &part->battr);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tsram_add_protect_exec(part);\n"
                "\t}\n",
            ),
            (
                "\tsram->clk = devm_clk_get(sram->dev, NULL);\n"
                "\tif (IS_ERR(sram->clk))\n"
                "\t\tsram->clk = NULL;\n"
                "\telse\n"
                "\t\tclk_prepare_enable(sram->clk);\n",
                "\tsram->clk = devm_clk_get(sram->dev, NULL);\n"
                "\tif (IS_ERR(sram->clk)) {\n"
                "\t\tsram->clk = NULL;\n"
                "\t} else {\n"
                "\t\tret = clk_prepare_enable(sram->clk);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 20. drivers/misc/hwid.c (fix kobject_put leak without exposing new /sys/hwid)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/misc/hwid.c",
        "/* COS17_R5_HWID_FIX */",
        "hwid.c release kobject refcount cleanly on sys_fail/exit while keeping /sys/hwid absent",
        [
            (
                "sys_fail:\n"
                "\tkobject_del(hwid_kobj);\n"
                "fail:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "/*****************************************************************************\n"
                "*  Name: hwid_module_exit\n"
                "*****************************************************************************/\n"
                "static void __exit hwid_module_exit(void)\n"
                "{\n"
                "\tif (hwid_kobj) {\n"
                "\t\tsysfs_remove_group(hwid_kobj, &attr_group);\n"
                "\t\tkobject_del(hwid_kobj);\n"
                "\t}\n",
                "sys_fail: /* COS17_R5_HWID_FIX */\n"
                "\tif (!ret)\n"
                "\t\tsysfs_remove_group(hwid_kobj, &attr_group);\n"
                "\tkobject_put(hwid_kobj);\n"
                "\thwid_kobj = NULL;\n"
                "fail:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "/*****************************************************************************\n"
                "*  Name: hwid_module_exit\n"
                "*****************************************************************************/\n"
                "static void __exit hwid_module_exit(void)\n"
                "{\n"
                "\tif (hwid_kobj) {\n"
                "\t\tsysfs_remove_group(hwid_kobj, &attr_group);\n"
                "\t\tkobject_put(hwid_kobj);\n"
                "\t\thwid_kobj = NULL;\n"
                "\t}\n",
            ),
        ],
    )
