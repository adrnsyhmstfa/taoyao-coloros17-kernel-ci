"""Round 11 Wave 3 deep semantic audit fixes: firmware/SCM, SCMI, QRTR, UIO.

Covers all 19 audited compiled sources (19/19 fixed, 0 clean):
  1. drivers/firmware/qcom_scm.c
  2. drivers/firmware/qcom_scm-smc.c
  3. drivers/firmware/qtee_shmbridge.c
  4. drivers/firmware/arm_scmi/base.c
  5. drivers/firmware/arm_scmi/bus.c
  6. drivers/firmware/arm_scmi/clock.c
  7. drivers/firmware/arm_scmi/driver.c
  8. drivers/firmware/arm_scmi/memlat_vendor.c
  9. drivers/firmware/arm_scmi/perf.c
 10. drivers/firmware/arm_scmi/plh_vendor.c
 11. drivers/firmware/arm_scmi/power.c
 12. drivers/firmware/arm_scmi/reset.c
 13. drivers/firmware/arm_scmi/sensors.c
 14. net/qrtr/haven.c
 15. net/qrtr/mhi.c
 16. net/qrtr/ns.c
 17. net/qrtr/qrtr.c
 18. net/qrtr/smd.c
 19. drivers/uio/msm_sharedmem/msm_sharedmem.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 11 Wave 3 firmware, SCMI, QRTR, and UIO audit fixes."""
    # =========================================================================
    # 1. drivers/firmware/qcom_scm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/qcom_scm.c",
        "/* COS17_R11_W3_QCOM_SCM_FIX */",
        "qcom_scm.c __scm NULL guards, bool error returns, assign_mem bounds, probe ordering",
        [
            (
                "static int qcom_scm_clk_enable(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tret = clk_prepare_enable(__scm->core_clk);",
                "static int qcom_scm_clk_enable(void) /* COS17_R11_W3_QCOM_SCM_FIX */\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\n"
                "\tret = clk_prepare_enable(__scm->core_clk);",
            ),
            (
                "static void qcom_scm_clk_disable(void)\n"
                "{\n"
                "\tclk_disable_unprepare(__scm->core_clk);",
                "static void qcom_scm_clk_disable(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn;\n"
                "\tclk_disable_unprepare(__scm->core_clk);",
            ),
            (
                "int qcom_scm_set_warm_boot_addr_mc(void *entry, u32 aff0, u32 aff1, u32 aff2, u32 flags)\n"
                "{\n"
                "\treturn __qcom_scm_set_warm_boot_addr_mc(__scm->dev, entry, aff0, aff1, aff2, flags);\n"
                "}",
                "int qcom_scm_set_warm_boot_addr_mc(void *entry, u32 aff0, u32 aff1, u32 aff2, u32 flags)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_set_warm_boot_addr_mc(__scm->dev, entry, aff0, aff1, aff2, flags);\n"
                "}",
            ),
            (
                "int qcom_scm_set_warm_boot_addr(void *entry, const cpumask_t *cpus)\n"
                "{\n"
                "\treturn __qcom_scm_set_warm_boot_addr(__scm->dev, entry, cpus);\n"
                "}",
                "int qcom_scm_set_warm_boot_addr(void *entry, const cpumask_t *cpus)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_set_warm_boot_addr(__scm->dev, entry, cpus);\n"
                "}",
            ),
            (
                "int qcom_scm_sec_wdog_deactivate(void)\n"
                "{\n"
                "\treturn __qcom_scm_sec_wdog_deactivate(__scm->dev);\n"
                "}",
                "int qcom_scm_sec_wdog_deactivate(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_sec_wdog_deactivate(__scm->dev);\n"
                "}",
            ),
            (
                "int qcom_scm_sec_wdog_trigger(void)\n"
                "{\n"
                "\treturn __qcom_scm_sec_wdog_trigger(__scm->dev);\n"
                "}",
                "int qcom_scm_sec_wdog_trigger(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_sec_wdog_trigger(__scm->dev);\n"
                "}",
            ),
            (
                "#ifdef CONFIG_TLB_CONF_HANDLER\n"
                "int qcom_scm_tlb_conf_handler(unsigned long addr)\n"
                "{\n"
                "\treturn __qcom_scm_tlb_conf_handler(__scm->dev, addr);\n"
                "}",
                "#ifdef CONFIG_TLB_CONF_HANDLER\n"
                "int qcom_scm_tlb_conf_handler(unsigned long addr)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_tlb_conf_handler(__scm->dev, addr);\n"
                "}",
            ),
            (
                "int qcom_scm_set_remote_state(u32 state, u32 id)\n"
                "{\n"
                "\treturn __qcom_scm_set_remote_state(__scm->dev, state, id);\n"
                "}",
                "int qcom_scm_set_remote_state(u32 state, u32 id)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_set_remote_state(__scm->dev, state, id);\n"
                "}",
            ),
            (
                "int qcom_scm_spin_cpu(void)\n"
                "{\n"
                "\treturn __qcom_scm_spin_cpu(__scm->dev);\n"
                "}",
                "int qcom_scm_spin_cpu(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_spin_cpu(__scm->dev);\n"
                "}",
            ),
            (
                "int qcom_scm_config_cpu_errata(void)\n"
                "{\n"
                "\treturn __qcom_scm_config_cpu_errata(__scm->dev);\n"
                "}",
                "int qcom_scm_config_cpu_errata(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_config_cpu_errata(__scm->dev);\n"
                "}",
            ),
            (
                "bool qcom_scm_pas_supported(u32 peripheral)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tret = __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_PIL,",
                "bool qcom_scm_pas_supported(u32 peripheral)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (!__scm)\n"
                "\t\treturn false;\n"
                "\n"
                "\tret = __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_PIL,",
            ),
            (
                "int qcom_scm_pas_init_image(u32 peripheral, const void *metadata, size_t size)\n"
                "{\n"
                "\tdma_addr_t mdata_phys;\n"
                "\tvoid *mdata_buf;\n"
                "\tint ret;\n"
                "\n"
                "\t/*",
                "int qcom_scm_pas_init_image(u32 peripheral, const void *metadata, size_t size)\n"
                "{\n"
                "\tdma_addr_t mdata_phys;\n"
                "\tvoid *mdata_buf;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\tif (!metadata || !size)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/*",
            ),
            (
                "static int qcom_scm_pas_reset_assert(struct reset_controller_dev *rcdev,\n"
                "\t\t\t\t     unsigned long idx)\n"
                "{\n"
                "\tif (idx != 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn __qcom_scm_pas_mss_reset(__scm->dev, 1);\n"
                "}\n"
                "\n"
                "static int qcom_scm_pas_reset_deassert(struct reset_controller_dev *rcdev,\n"
                "\t\t\t\t       unsigned long idx)\n"
                "{\n"
                "\tif (idx != 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn __qcom_scm_pas_mss_reset(__scm->dev, 0);\n"
                "}",
                "static int qcom_scm_pas_reset_assert(struct reset_controller_dev *rcdev,\n"
                "\t\t\t\t     unsigned long idx)\n"
                "{\n"
                "\tstruct qcom_scm *scm = container_of(rcdev, struct qcom_scm, reset);\n"
                "\n"
                "\tif (idx != 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn __qcom_scm_pas_mss_reset(scm->dev, 1);\n"
                "}\n"
                "\n"
                "static int qcom_scm_pas_reset_deassert(struct reset_controller_dev *rcdev,\n"
                "\t\t\t\t       unsigned long idx)\n"
                "{\n"
                "\tstruct qcom_scm *scm = container_of(rcdev, struct qcom_scm, reset);\n"
                "\n"
                "\tif (idx != 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn __qcom_scm_pas_mss_reset(scm->dev, 0);\n"
                "}",
            ),
            (
                "int qcom_scm_tz_blsp_modify_owner(int food, u64 subsystem, int *out)\n"
                "{\n"
                "\treturn __qcom_scm_tz_blsp_modify_owner(__scm->dev, subsystem, food,\n"
                "\t\t\t\t\t       out);\n"
                "}",
                "int qcom_scm_tz_blsp_modify_owner(int food, u64 subsystem, int *out)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_tz_blsp_modify_owner(__scm->dev, subsystem, food,\n"
                "\t\t\t\t\t       out);\n"
                "}",
            ),
            (
                "bool qcom_scm_is_secure_wdog_trigger_available(void)\n"
                "{\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_BOOT,\n"
                "\t\t\t\t\t\tQCOM_SCM_BOOT_SEC_WDOG_TRIGGER);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_is_secure_wdog_trigger_available);\n"
                "\n"
                "bool qcom_scm_is_mode_switch_available(void)\n"
                "{\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_BOOT,\n"
                "\t\t\t\t\t\tQCOM_SCM_BOOT_SWITCH_MODE);\n"
                "}",
                "bool qcom_scm_is_secure_wdog_trigger_available(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn false;\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_BOOT,\n"
                "\t\t\t\t\t\tQCOM_SCM_BOOT_SEC_WDOG_TRIGGER) > 0;\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_is_secure_wdog_trigger_available);\n"
                "\n"
                "bool qcom_scm_is_mode_switch_available(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn false;\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_BOOT,\n"
                "\t\t\t\t\t\tQCOM_SCM_BOOT_SWITCH_MODE) > 0;\n"
                "}",
            ),
            (
                "int qcom_scm_restore_sec_cfg(u32 device_id, u32 spare)\n"
                "{\n"
                "\treturn __qcom_scm_restore_sec_cfg(__scm->dev, device_id, spare);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_restore_sec_cfg);\n"
                "\n"
                "int qcom_scm_iommu_secure_ptbl_size(u32 spare, size_t *size)\n"
                "{\n"
                "\treturn __qcom_scm_iommu_secure_ptbl_size(__scm->dev, spare, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_iommu_secure_ptbl_size);\n"
                "\n"
                "int qcom_scm_iommu_secure_ptbl_init(u64 addr, u32 size, u32 spare)\n"
                "{\n"
                "\treturn __qcom_scm_iommu_secure_ptbl_init(__scm->dev, addr, size, spare);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_iommu_secure_ptbl_init);\n"
                "\n"
                "int qcom_scm_mem_protect_video(u32 cp_start, u32 cp_size,\n"
                "\t\t\t       u32 cp_nonpixel_start, u32 cp_nonpixel_size)\n"
                "{\n"
                "\treturn __qcom_scm_mem_protect_video(__scm->dev, cp_start, cp_size,\n"
                "\t\t\t\t\tcp_nonpixel_start, cp_nonpixel_size);\n"
                "}",
                "int qcom_scm_restore_sec_cfg(u32 device_id, u32 spare)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_restore_sec_cfg(__scm->dev, device_id, spare);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_restore_sec_cfg);\n"
                "\n"
                "int qcom_scm_iommu_secure_ptbl_size(u32 spare, size_t *size)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_iommu_secure_ptbl_size(__scm->dev, spare, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_iommu_secure_ptbl_size);\n"
                "\n"
                "int qcom_scm_iommu_secure_ptbl_init(u64 addr, u32 size, u32 spare)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_iommu_secure_ptbl_init(__scm->dev, addr, size, spare);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_iommu_secure_ptbl_init);\n"
                "\n"
                "int qcom_scm_mem_protect_video(u32 cp_start, u32 cp_size,\n"
                "\t\t\t       u32 cp_nonpixel_start, u32 cp_nonpixel_size)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_mem_protect_video(__scm->dev, cp_start, cp_size,\n"
                "\t\t\t\t\tcp_nonpixel_start, cp_nonpixel_size);\n"
                "}",
            ),
            (
                "int qcom_scm_mem_protect_lock_id2_flat(phys_addr_t list_addr,\n"
                "\t\t\t\tsize_t list_size, size_t chunk_size,\n"
                "\t\t\t\tsize_t memory_usage, int lock)\n"
                "{\n"
                "\treturn __qcom_scm_mem_protect_lock_id2_flat(__scm->dev, list_addr,\n"
                "\t\t\t\tlist_size, chunk_size, memory_usage, lock);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_mem_protect_lock_id2_flat);\n"
                "\n"
                "int qcom_scm_iommu_secure_map(phys_addr_t sg_list_addr, size_t num_sg,\n"
                "\t\t\t\tsize_t sg_block_size, u64 sec_id, int cbndx,\n"
                "\t\t\t\tunsigned long iova, size_t total_len)\n"
                "{\n"
                "\treturn __qcom_scm_iommu_secure_map(__scm->dev, sg_list_addr, num_sg,\n"
                "\t\t\t\tsg_block_size, sec_id, cbndx, iova, total_len);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_iommu_secure_map);\n"
                "\n"
                "int qcom_scm_iommu_secure_unmap(u64 sec_id, int cbndx, unsigned long iova,\n"
                "\t\t\t\tsize_t total_len)\n"
                "{\n"
                "\treturn __qcom_scm_iommu_secure_unmap(__scm->dev, sec_id, cbndx, iova,\n"
                "\t\t\t\t\t\ttotal_len);\n"
                "}",
                "int qcom_scm_mem_protect_lock_id2_flat(phys_addr_t list_addr,\n"
                "\t\t\t\tsize_t list_size, size_t chunk_size,\n"
                "\t\t\t\tsize_t memory_usage, int lock)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_mem_protect_lock_id2_flat(__scm->dev, list_addr,\n"
                "\t\t\t\tlist_size, chunk_size, memory_usage, lock);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_mem_protect_lock_id2_flat);\n"
                "\n"
                "int qcom_scm_iommu_secure_map(phys_addr_t sg_list_addr, size_t num_sg,\n"
                "\t\t\t\tsize_t sg_block_size, u64 sec_id, int cbndx,\n"
                "\t\t\t\tunsigned long iova, size_t total_len)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_iommu_secure_map(__scm->dev, sg_list_addr, num_sg,\n"
                "\t\t\t\tsg_block_size, sec_id, cbndx, iova, total_len);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_iommu_secure_map);\n"
                "\n"
                "int qcom_scm_iommu_secure_unmap(u64 sec_id, int cbndx, unsigned long iova,\n"
                "\t\t\t\tsize_t total_len)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_iommu_secure_unmap(__scm->dev, sec_id, cbndx, iova,\n"
                "\t\t\t\t\t\ttotal_len);\n"
                "}",
            ),
            (
                "\tint ret, i, b;\n"
                "\tunsigned long srcvm_bits = *srcvm;\n"
                "\n"
                "\tsrc_sz = hweight_long(srcvm_bits) * sizeof(*src);\n"
                "\tmem_to_map_sz = sizeof(*mem_to_map);\n"
                "\tdest_sz = dest_cnt * sizeof(*destvm);",
                "\tint ret, i, b;\n"
                "\tunsigned long srcvm_bits;\n"
                "\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\tif (!srcvm || (dest_cnt && !newvm) || dest_cnt > 1024)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsrcvm_bits = *srcvm;\n"
                "\tsrc_sz = hweight_long(srcvm_bits) * sizeof(*src);\n"
                "\tmem_to_map_sz = sizeof(*mem_to_map);\n"
                "\tdest_sz = dest_cnt * sizeof(*destvm);",
            ),
            (
                "int qcom_scm_mem_protect_sd_ctrl(u32 devid, phys_addr_t mem_addr, u64 mem_size,\n"
                "\t\t\t\tu32 vmid)\n"
                "{\n"
                "\treturn __qcom_scm_mem_protect_sd_ctrl(__scm->dev, devid, mem_addr,\n"
                "\t\t\t\t\t\tmem_size, vmid);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_mem_protect_sd_ctrl);\n"
                "\n"
                "bool qcom_scm_kgsl_set_smmu_aperture_available(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tret = __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_MP,\n"
                "\t\t\t\t\tQCOM_SCM_MP_CP_SMMU_APERTURE_ID);\n"
                "\n"
                "\treturn ret > 0;\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_kgsl_set_smmu_aperture_available);\n"
                "\n"
                "int qcom_scm_kgsl_set_smmu_aperture(unsigned int num_context_bank)\n"
                "{\n"
                "\treturn __qcom_scm_kgsl_set_smmu_aperture(__scm->dev,\n"
                "\t\t\t\t\t\tnum_context_bank);\n"
                "}",
                "int qcom_scm_mem_protect_sd_ctrl(u32 devid, phys_addr_t mem_addr, u64 mem_size,\n"
                "\t\t\t\tu32 vmid)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_mem_protect_sd_ctrl(__scm->dev, devid, mem_addr,\n"
                "\t\t\t\t\t\tmem_size, vmid);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_mem_protect_sd_ctrl);\n"
                "\n"
                "bool qcom_scm_kgsl_set_smmu_aperture_available(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (!__scm)\n"
                "\t\treturn false;\n"
                "\n"
                "\tret = __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_MP,\n"
                "\t\t\t\t\tQCOM_SCM_MP_CP_SMMU_APERTURE_ID);\n"
                "\n"
                "\treturn ret > 0;\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_kgsl_set_smmu_aperture_available);\n"
                "\n"
                "int qcom_scm_kgsl_set_smmu_aperture(unsigned int num_context_bank)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_kgsl_set_smmu_aperture(__scm->dev,\n"
                "\t\t\t\t\t\tnum_context_bank);\n"
                "}",
            ),
            (
                "int qcom_scm_smmu_prepare_atos_id(u64 dev_id, int cb_num, int operation)\n"
                "{\n"
                "\treturn __qcom_scm_smmu_prepare_atos_id(__scm->dev, dev_id, cb_num,\n"
                "\t\t\t\t\t\toperation);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_smmu_prepare_atos_id);\n"
                "\n"
                "/**\n"
                " * qcom_mdf_assign_memory_to_subsys - SDE memory protect.\n"
                " *\n"
                " */\n"
                "int qcom_mdf_assign_memory_to_subsys(u64 start_addr, u64 end_addr,\n"
                "\t\tphys_addr_t paddr, u64 size)\n"
                "{\n"
                "\treturn __qcom_mdf_assign_memory_to_subsys(__scm->dev,\n"
                "\t\tstart_addr, end_addr, paddr, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_mdf_assign_memory_to_subsys);\n"
                "\n"
                "int qcom_scm_get_feat_version_cp(u64 *version)\n"
                "{\n"
                "\treturn __qcom_scm_get_feat_version(__scm->dev, QCOM_SCM_MP_CP_FEAT_ID,\n"
                "\t\t\t\t\t\tversion);\n"
                "}",
                "int qcom_scm_smmu_prepare_atos_id(u64 dev_id, int cb_num, int operation)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_smmu_prepare_atos_id(__scm->dev, dev_id, cb_num,\n"
                "\t\t\t\t\t\toperation);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_smmu_prepare_atos_id);\n"
                "\n"
                "/**\n"
                " * qcom_mdf_assign_memory_to_subsys - SDE memory protect.\n"
                " *\n"
                " */\n"
                "int qcom_mdf_assign_memory_to_subsys(u64 start_addr, u64 end_addr,\n"
                "\t\tphys_addr_t paddr, u64 size)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_mdf_assign_memory_to_subsys(__scm->dev,\n"
                "\t\tstart_addr, end_addr, paddr, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_mdf_assign_memory_to_subsys);\n"
                "\n"
                "int qcom_scm_get_feat_version_cp(u64 *version)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_get_feat_version(__scm->dev, QCOM_SCM_MP_CP_FEAT_ID,\n"
                "\t\t\t\t\t\tversion);\n"
                "}",
            ),
            (
                "int qcom_scm_dcvs_init_v2(phys_addr_t addr, size_t size, int *version)\n"
                "{\n"
                "\treturn __qcom_scm_dcvs_init_v2(__scm->dev, addr, size, version);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_dcvs_init_v2);\n"
                "\n"
                "int qcom_scm_dcvs_init_ca_v2(phys_addr_t addr, size_t size)\n"
                "{\n"
                "\treturn __qcom_scm_dcvs_init_ca_v2(__scm->dev, addr, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_dcvs_init_ca_v2);\n"
                "\n"
                "int qcom_scm_dcvs_update(int level, s64 total_time, s64 busy_time)\n"
                "{\n"
                "\treturn __qcom_scm_dcvs_update(__scm->dev, level, total_time, busy_time);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_dcvs_update);\n"
                "\n"
                "int qcom_scm_dcvs_update_v2(int level, s64 total_time, s64 busy_time)\n"
                "{\n"
                "\treturn __qcom_scm_dcvs_update_v2(__scm->dev, level, total_time,\n"
                "\t\t\t\t\t busy_time);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_dcvs_update_v2);\n"
                "\n"
                "int qcom_scm_dcvs_update_ca_v2(int level, s64 total_time, s64 busy_time,\n"
                "\t\t\t       int context_count)\n"
                "{\n"
                "\treturn __qcom_scm_dcvs_update_ca_v2(__scm->dev, level, total_time,\n"
                "\t\t\t\t\t    busy_time, context_count);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_dcvs_update_ca_v2);\n"
                "\n"
                "int qcom_scm_config_set_ice_key(uint32_t index, phys_addr_t paddr, size_t size,\n"
                "\t\t\t\tuint32_t cipher, unsigned int data_unit,\n"
                "\t\t\t\tunsigned int food)\n"
                "{\n"
                "\treturn __qcom_scm_config_set_ice_key(__scm->dev, index, paddr, size,\n"
                "\t\t\t\t\t     cipher, data_unit, food);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_config_set_ice_key);\n"
                "\n"
                "int qcom_scm_clear_ice_key(uint32_t index,  unsigned int food)\n"
                "{\n"
                "\treturn __qcom_scm_clear_ice_key(__scm->dev, index, food);\n"
                "}",
                "int qcom_scm_dcvs_init_v2(phys_addr_t addr, size_t size, int *version)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_dcvs_init_v2(__scm->dev, addr, size, version);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_dcvs_init_v2);\n"
                "\n"
                "int qcom_scm_dcvs_init_ca_v2(phys_addr_t addr, size_t size)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_dcvs_init_ca_v2(__scm->dev, addr, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_dcvs_init_ca_v2);\n"
                "\n"
                "int qcom_scm_dcvs_update(int level, s64 total_time, s64 busy_time)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_dcvs_update(__scm->dev, level, total_time, busy_time);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_dcvs_update);\n"
                "\n"
                "int qcom_scm_dcvs_update_v2(int level, s64 total_time, s64 busy_time)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_dcvs_update_v2(__scm->dev, level, total_time,\n"
                "\t\t\t\t\t busy_time);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_dcvs_update_v2);\n"
                "\n"
                "int qcom_scm_dcvs_update_ca_v2(int level, s64 total_time, s64 busy_time,\n"
                "\t\t\t       int context_count)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_dcvs_update_ca_v2(__scm->dev, level, total_time,\n"
                "\t\t\t\t\t    busy_time, context_count);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_dcvs_update_ca_v2);\n"
                "\n"
                "int qcom_scm_config_set_ice_key(uint32_t index, phys_addr_t paddr, size_t size,\n"
                "\t\t\t\tuint32_t cipher, unsigned int data_unit,\n"
                "\t\t\t\tunsigned int food)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_config_set_ice_key(__scm->dev, index, paddr, size,\n"
                "\t\t\t\t\t     cipher, data_unit, food);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_config_set_ice_key);\n"
                "\n"
                "int qcom_scm_clear_ice_key(uint32_t index,  unsigned int food)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_clear_ice_key(__scm->dev, index, food);\n"
                "}",
            ),
            (
                "bool qcom_scm_hdcp_available(void)\n"
                "{\n"
                "\tint ret = qcom_scm_clk_enable();\n"
                "\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tret = __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_HDCP,\n"
                "\t\t\t\t\t\tQCOM_SCM_HDCP_INVOKE);\n"
                "\n"
                "\tqcom_scm_clk_disable();\n"
                "\n"
                "\treturn ret > 0 ? true : false;\n"
                "}",
                "bool qcom_scm_hdcp_available(void)\n"
                "{\n"
                "\tint ret = qcom_scm_clk_enable();\n"
                "\n"
                "\tif (ret)\n"
                "\t\treturn false;\n"
                "\n"
                "\tret = __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_HDCP,\n"
                "\t\t\t\t\t\tQCOM_SCM_HDCP_INVOKE);\n"
                "\n"
                "\tqcom_scm_clk_disable();\n"
                "\n"
                "\treturn ret > 0 ? true : false;\n"
                "}",
            ),
            (
                "bool qcom_scm_is_lmh_debug_set_available(void)\n"
                "{\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_LMH,\n"
                "\t\t\t\t\tQCOM_SCM_LMH_DEBUG_SET);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_is_lmh_debug_set_available);\n"
                "\n"
                "bool qcom_scm_is_lmh_debug_read_buf_size_available(void)\n"
                "{\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_LMH,\n"
                "\t\t\t\t\tQCOM_SCM_LMH_DEBUG_READ_BUF_SIZE);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_is_lmh_debug_read_buf_size_available);\n"
                "\n"
                "bool qcom_scm_is_lmh_debug_read_buf_available(void)\n"
                "{\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_LMH,\n"
                "\t\t\t\t\tQCOM_SCM_LMH_DEBUG_READ);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_is_lmh_debug_read_buf_available);\n"
                "\n"
                "bool qcom_scm_is_lmh_debug_get_type_available(void)\n"
                "{\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_LMH,\n"
                "\t\t\t\t\tQCOM_SCM_LMH_DEBUG_GET_TYPE);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_is_lmh_debug_get_type_available);\n"
                "\n"
                "int qcom_scm_lmh_read_buf_size(int *size)\n"
                "{\n"
                "\treturn __qcom_scm_lmh_read_buf_size(__scm->dev, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_lmh_read_buf_size);\n"
                "\n"
                "int qcom_scm_lmh_limit_dcvsh(phys_addr_t payload, uint32_t payload_size,\n"
                "\t\t\tu64 limit_node, uint32_t node_id, u64 version)\n"
                "{\n"
                "\treturn __qcom_scm_lmh_limit_dcvsh(__scm->dev, payload, payload_size,\n"
                "\t\t\t\t\tlimit_node, node_id, version);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_lmh_limit_dcvsh);\n"
                "\n"
                "int qcom_scm_lmh_debug_read(phys_addr_t payload, uint32_t size)\n"
                "{\n"
                "\treturn __qcom_scm_lmh_debug_read(__scm->dev, payload, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_lmh_debug_read);\n"
                "\n"
                "int qcom_scm_lmh_debug_set_config_write(phys_addr_t payload, int payload_size,\n"
                "\t\t\t\t\tuint32_t *buf, int buf_size)\n"
                "{\n"
                "\treturn __qcom_scm_lmh_debug_config_write(__scm->dev,\n"
                "\t\t\tQCOM_SCM_LMH_DEBUG_SET, payload, payload_size, buf,\n"
                "\t\t\tbuf_size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_lmh_debug_set_config_write);\n"
                "\n"
                "int qcom_scm_lmh_get_type(phys_addr_t payload, u64 payload_size,\n"
                "\t\tu64 debug_type, uint32_t get_from, uint32_t *size)\n"
                "{\n"
                "\treturn __qcom_scm_lmh_get_type(__scm->dev, payload, payload_size,\n"
                "\t\t\t\t\tdebug_type, get_from, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_lmh_get_type);\n"
                "\n"
                "int qcom_scm_lmh_fetch_data(u32 node_id, u32 debug_type, uint32_t *peak,\n"
                "\t\tuint32_t *avg)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tret = __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_LMH,",
                "bool qcom_scm_is_lmh_debug_set_available(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn false;\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_LMH,\n"
                "\t\t\t\t\tQCOM_SCM_LMH_DEBUG_SET) > 0;\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_is_lmh_debug_set_available);\n"
                "\n"
                "bool qcom_scm_is_lmh_debug_read_buf_size_available(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn false;\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_LMH,\n"
                "\t\t\t\t\tQCOM_SCM_LMH_DEBUG_READ_BUF_SIZE) > 0;\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_is_lmh_debug_read_buf_size_available);\n"
                "\n"
                "bool qcom_scm_is_lmh_debug_read_buf_available(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn false;\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_LMH,\n"
                "\t\t\t\t\tQCOM_SCM_LMH_DEBUG_READ) > 0;\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_is_lmh_debug_read_buf_available);\n"
                "\n"
                "bool qcom_scm_is_lmh_debug_get_type_available(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn false;\n"
                "\treturn __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_LMH,\n"
                "\t\t\t\t\tQCOM_SCM_LMH_DEBUG_GET_TYPE) > 0;\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_is_lmh_debug_get_type_available);\n"
                "\n"
                "int qcom_scm_lmh_read_buf_size(int *size)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_lmh_read_buf_size(__scm->dev, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_lmh_read_buf_size);\n"
                "\n"
                "int qcom_scm_lmh_limit_dcvsh(phys_addr_t payload, uint32_t payload_size,\n"
                "\t\t\tu64 limit_node, uint32_t node_id, u64 version)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_lmh_limit_dcvsh(__scm->dev, payload, payload_size,\n"
                "\t\t\t\t\tlimit_node, node_id, version);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_lmh_limit_dcvsh);\n"
                "\n"
                "int qcom_scm_lmh_debug_read(phys_addr_t payload, uint32_t size)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_lmh_debug_read(__scm->dev, payload, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_lmh_debug_read);\n"
                "\n"
                "int qcom_scm_lmh_debug_set_config_write(phys_addr_t payload, int payload_size,\n"
                "\t\t\t\t\tuint32_t *buf, int buf_size)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_lmh_debug_config_write(__scm->dev,\n"
                "\t\t\tQCOM_SCM_LMH_DEBUG_SET, payload, payload_size, buf,\n"
                "\t\t\tbuf_size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_lmh_debug_set_config_write);\n"
                "\n"
                "int qcom_scm_lmh_get_type(phys_addr_t payload, u64 payload_size,\n"
                "\t\tu64 debug_type, uint32_t get_from, uint32_t *size)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_lmh_get_type(__scm->dev, payload, payload_size,\n"
                "\t\t\t\t\tdebug_type, get_from, size);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_lmh_get_type);\n"
                "\n"
                "int qcom_scm_lmh_fetch_data(u32 node_id, u32 debug_type, uint32_t *peak,\n"
                "\t\tuint32_t *avg)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\n"
                "\tret = __qcom_scm_is_call_available(__scm->dev, QCOM_SCM_SVC_LMH,",
            ),
            (
                "int qcom_scm_smmu_change_pgtbl_format(u64 dev_id, int cbndx)\n"
                "{\n"
                "\treturn __qcom_scm_smmu_change_pgtbl_format(__scm->dev, dev_id, cbndx);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_smmu_change_pgtbl_format);\n"
                "\n"
                "int qcom_scm_qsmmu500_wait_safe_toggle(bool en)\n"
                "{\n"
                "\treturn __qcom_scm_qsmmu500_wait_safe_toggle(__scm->dev, en);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_qsmmu500_wait_safe_toggle);\n"
                "\n"
                "int qcom_scm_smmu_notify_secure_lut(u64 dev_id, bool secure)\n"
                "{\n"
                "\treturn __qcom_scm_smmu_notify_secure_lut(__scm->dev, dev_id, secure);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_smmu_notify_secure_lut);\n"
                "\n"
                "int qcom_scm_qdss_invoke(phys_addr_t paddr, size_t size, u64 *out)\n"
                "{\n"
                "\treturn __qcom_scm_qdss_invoke(__scm->dev, paddr, size, out);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_qdss_invoke);\n"
                "\n"
                "int qcom_scm_camera_protect_all(uint32_t protect, uint32_t param)\n"
                "{\n"
                "\treturn __qcom_scm_camera_protect_all(__scm->dev, protect, param);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_camera_protect_all);\n"
                "\n"
                "int qcom_scm_camera_protect_phy_lanes(bool protect, u64 regmask)\n"
                "{\n"
                "\treturn __qcom_scm_camera_protect_phy_lanes(__scm->dev, protect,\n"
                "\t\t\t\t\t\t    regmask);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_camera_protect_phy_lanes);\n"
                "\n"
                "int qcom_scm_tsens_reinit(int *tsens_ret)\n"
                "{\n"
                "\treturn __qcom_scm_tsens_reinit(__scm->dev, tsens_ret);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_tsens_reinit);\n"
                "\n"
                "int qcom_scm_ice_restore_cfg(void)\n"
                "{\n"
                "\treturn __qcom_scm_ice_restore_cfg(__scm->dev);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_ice_restore_cfg);\n"
                "\n"
                "int qcom_scm_get_tz_log_feat_id(u64 *version)\n"
                "{\n"
                "\treturn __qcom_scm_get_feat_version(__scm->dev, QCOM_SCM_FEAT_LOG_ID,\n"
                "\t\t\t\t\t   version);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_get_tz_log_feat_id);\n"
                "\n"
                "int qcom_scm_get_tz_feat_id_version(u64 feat_id, u64 *version)\n"
                "{\n"
                "\treturn __qcom_scm_get_feat_version(__scm->dev, feat_id,\n"
                "\t\t\t\t\t   version);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_get_tz_feat_id_version);\n"
                "\n"
                "int qcom_scm_register_qsee_log_buf(phys_addr_t buf, size_t len)\n"
                "{\n"
                "\treturn __qcom_scm_register_qsee_log_buf(__scm->dev, buf, len);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_register_qsee_log_buf);\n"
                "\n"
                "int qcom_scm_query_encrypted_log_feature(u64 *enabled)\n"
                "{\n"
                "\treturn __qcom_scm_query_encrypted_log_feature(__scm->dev, enabled);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_query_encrypted_log_feature);\n"
                "\n"
                "int qcom_scm_request_encrypted_log(phys_addr_t buf, size_t len,\n"
                "\t\t\t\t\t\tuint32_t log_id)\n"
                "{\n"
                "\treturn __qcom_scm_request_encrypted_log(__scm->dev, buf, len, log_id);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_request_encrypted_log);\n"
                "\n"
                "int qcom_scm_invoke_smc_legacy(phys_addr_t in_buf, size_t in_buf_size,\n"
                "\t\tphys_addr_t out_buf, size_t out_buf_size, int32_t *result,\n"
                "\t\tu64 *response_type, unsigned int *data)\n"
                "{\n"
                "\treturn __qcom_scm_invoke_smc_legacy(__scm->dev, in_buf, in_buf_size, out_buf,\n"
                "\t\tout_buf_size, result, response_type, data);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_invoke_smc_legacy);\n"
                "\n"
                "int qcom_scm_invoke_smc(phys_addr_t in_buf, size_t in_buf_size,\n"
                "\t\tphys_addr_t out_buf, size_t out_buf_size, int32_t *result,\n"
                "\t\tu64 *response_type, unsigned int *data)\n"
                "{\n"
                "\treturn __qcom_scm_invoke_smc(__scm->dev, in_buf, in_buf_size, out_buf,\n"
                "\t\t\tout_buf_size, result, response_type, data);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_invoke_smc);\n"
                "\n"
                "int qcom_scm_invoke_callback_response(phys_addr_t out_buf,\n"
                "\tsize_t out_buf_size, int32_t *result, u64 *response_type,\n"
                "\tunsigned int *data)\n"
                "{\n"
                "\treturn __qcom_scm_invoke_callback_response(__scm->dev, out_buf,\n"
                "\t\t\tout_buf_size, result, response_type, data);\n"
                "}",
                "int qcom_scm_smmu_change_pgtbl_format(u64 dev_id, int cbndx)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_smmu_change_pgtbl_format(__scm->dev, dev_id, cbndx);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_smmu_change_pgtbl_format);\n"
                "\n"
                "int qcom_scm_qsmmu500_wait_safe_toggle(bool en)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_qsmmu500_wait_safe_toggle(__scm->dev, en);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_qsmmu500_wait_safe_toggle);\n"
                "\n"
                "int qcom_scm_smmu_notify_secure_lut(u64 dev_id, bool secure)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_smmu_notify_secure_lut(__scm->dev, dev_id, secure);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_smmu_notify_secure_lut);\n"
                "\n"
                "int qcom_scm_qdss_invoke(phys_addr_t paddr, size_t size, u64 *out)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_qdss_invoke(__scm->dev, paddr, size, out);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_qdss_invoke);\n"
                "\n"
                "int qcom_scm_camera_protect_all(uint32_t protect, uint32_t param)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_camera_protect_all(__scm->dev, protect, param);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_camera_protect_all);\n"
                "\n"
                "int qcom_scm_camera_protect_phy_lanes(bool protect, u64 regmask)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_camera_protect_phy_lanes(__scm->dev, protect,\n"
                "\t\t\t\t\t\t    regmask);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_camera_protect_phy_lanes);\n"
                "\n"
                "int qcom_scm_tsens_reinit(int *tsens_ret)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_tsens_reinit(__scm->dev, tsens_ret);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_tsens_reinit);\n"
                "\n"
                "int qcom_scm_ice_restore_cfg(void)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_ice_restore_cfg(__scm->dev);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_ice_restore_cfg);\n"
                "\n"
                "int qcom_scm_get_tz_log_feat_id(u64 *version)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_get_feat_version(__scm->dev, QCOM_SCM_FEAT_LOG_ID,\n"
                "\t\t\t\t\t   version);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_get_tz_log_feat_id);\n"
                "\n"
                "int qcom_scm_get_tz_feat_id_version(u64 feat_id, u64 *version)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_get_feat_version(__scm->dev, feat_id,\n"
                "\t\t\t\t\t   version);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_get_tz_feat_id_version);\n"
                "\n"
                "int qcom_scm_register_qsee_log_buf(phys_addr_t buf, size_t len)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_register_qsee_log_buf(__scm->dev, buf, len);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_register_qsee_log_buf);\n"
                "\n"
                "int qcom_scm_query_encrypted_log_feature(u64 *enabled)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_query_encrypted_log_feature(__scm->dev, enabled);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_query_encrypted_log_feature);\n"
                "\n"
                "int qcom_scm_request_encrypted_log(phys_addr_t buf, size_t len,\n"
                "\t\t\t\t\t\tuint32_t log_id)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_request_encrypted_log(__scm->dev, buf, len, log_id);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_request_encrypted_log);\n"
                "\n"
                "int qcom_scm_invoke_smc_legacy(phys_addr_t in_buf, size_t in_buf_size,\n"
                "\t\tphys_addr_t out_buf, size_t out_buf_size, int32_t *result,\n"
                "\t\tu64 *response_type, unsigned int *data)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_invoke_smc_legacy(__scm->dev, in_buf, in_buf_size, out_buf,\n"
                "\t\tout_buf_size, result, response_type, data);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_invoke_smc_legacy);\n"
                "\n"
                "int qcom_scm_invoke_smc(phys_addr_t in_buf, size_t in_buf_size,\n"
                "\t\tphys_addr_t out_buf, size_t out_buf_size, int32_t *result,\n"
                "\t\tu64 *response_type, unsigned int *data)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_invoke_smc(__scm->dev, in_buf, in_buf_size, out_buf,\n"
                "\t\t\tout_buf_size, result, response_type, data);\n"
                "}\n"
                "EXPORT_SYMBOL(qcom_scm_invoke_smc);\n"
                "\n"
                "int qcom_scm_invoke_callback_response(phys_addr_t out_buf,\n"
                "\tsize_t out_buf_size, int32_t *result, u64 *response_type,\n"
                "\tunsigned int *data)\n"
                "{\n"
                "\tif (!__scm)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\treturn __qcom_scm_invoke_callback_response(__scm->dev, out_buf,\n"
                "\t\t\tout_buf_size, result, response_type, data);\n"
                "}",
            ),
            (
                "\tscm = devm_kzalloc(&pdev->dev, sizeof(*scm), GFP_KERNEL);\n"
                "\tif (!scm)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tret = qcom_scm_find_dload_address(&pdev->dev, &scm->dload_mode_addr);",
                "\tscm = devm_kzalloc(&pdev->dev, sizeof(*scm), GFP_KERNEL);\n"
                "\tif (!scm)\n"
                "\t\treturn -ENOMEM;\n"
                "\tscm->dev = &pdev->dev;\n"
                "\n"
                "\tret = qcom_scm_find_dload_address(&pdev->dev, &scm->dload_mode_addr);",
            ),
            (
                "\tscm->restart_nb.notifier_call = qcom_scm_do_restart;\n"
                "\tscm->restart_nb.priority = 130;\n"
                "\tregister_restart_handler(&scm->restart_nb);\n"
                "\n"
                "\t__scm = scm;\n"
                "\t__scm->dev = &pdev->dev;\n"
                "\n"
                "\t__qcom_scm_init();\n"
                "\n"
                "\tret = dma_set_mask_and_coherent(&pdev->dev, DMA_BIT_MASK(64));\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn 0;",
                "\tret = dma_set_mask_and_coherent(&pdev->dev, DMA_BIT_MASK(64));\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tscm->restart_nb.notifier_call = qcom_scm_do_restart;\n"
                "\tscm->restart_nb.priority = 130;\n"
                "\tregister_restart_handler(&scm->restart_nb);\n"
                "\n"
                "\t__scm = scm;\n"
                "\n"
                "\t__qcom_scm_init();\n"
                "\n"
                "\treturn 0;",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/firmware/qcom_scm-smc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/qcom_scm-smc.c",
        "/* COS17_R11_W3_QCOM_SCM_SMC_FIX */",
        "qcom_scm-smc.c warm-boot OOB, legacy buf_offset, NULL guards, hdcp req_cnt, qseecom stack leak",
        [
            (
                "\tstruct qtee_shm shm = {0};\n"
                "\tbool use_qtee_shmbridge;",
                "\tstruct qtee_shm shm = {0}; /* COS17_R11_W3_QCOM_SCM_SMC_FIX */\n"
                "\tbool use_qtee_shmbridge = false;",
            ),
            (
                "\tdo {\n"
                "\t\tdma_sync_single_for_cpu(dev, cmd_phys + sizeof(*cmd) + cmd_len,\n"
                "\t\t\t\t\tsizeof(*rsp), DMA_FROM_DEVICE);\n"
                "\t} while (!rsp->is_complete);\n"
                "\n"
                "\tdma_sync_single_for_cpu(dev, cmd_phys + sizeof(*cmd) + cmd_len +\n"
                "\t\t\t\tle32_to_cpu(rsp->buf_offset),\n"
                "\t\t\t\tresp_len, DMA_FROM_DEVICE);\n"
                "\n"
                "\tres_buf = legacy_get_response_buffer(rsp);\n"
                "\tfor (i = 0; i < MAX_QCOM_SCM_RETS; i++)\n"
                "\t\tdesc->res[i] = le32_to_cpu(res_buf[i]);",
                "\tdo {\n"
                "\t\tdma_sync_single_for_cpu(dev, cmd_phys + sizeof(*cmd) + cmd_len,\n"
                "\t\t\t\t\tsizeof(*rsp), DMA_FROM_DEVICE);\n"
                "\t} while (!rsp->is_complete);\n"
                "\n"
                "\t{\n"
                "\t\tsize_t rsp_off = sizeof(*cmd) + cmd_len;\n"
                "\t\tsize_t buf_off = le32_to_cpu(rsp->buf_offset);\n"
                "\t\tsize_t total_len = alloc_len;\n"
                "\n"
                "\t\tif (buf_off < sizeof(*rsp) ||\n"
                "\t\t    buf_off > total_len - rsp_off ||\n"
                "\t\t    resp_len > total_len - rsp_off - buf_off) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tdma_sync_single_for_cpu(dev, cmd_phys + rsp_off + buf_off,\n"
                "\t\t\t\t\tresp_len, DMA_FROM_DEVICE);\n"
                "\t\tres_buf = (__le32 *)((u8 *)rsp + buf_off);\n"
                "\t\tfor (i = 0; i < MAX_QCOM_SCM_RETS; i++)\n"
                "\t\t\tdesc->res[i] = le32_to_cpu(res_buf[i]);\n"
                "\t}",
            ),
            (
                "\tfor_each_cpu(cpu, cpus) {\n"
                "\t\tif (entry == qcom_scm_wb[cpu].entry)\n"
                "\t\t\tcontinue;\n"
                "\t\tflags |= qcom_scm_wb[cpu].flag;\n"
                "\t}",
                "\tif (!cpus || cpumask_empty(cpus))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor_each_cpu(cpu, cpus) {\n"
                "\t\tif (cpu >= ARRAY_SIZE(qcom_scm_wb))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tif (entry == qcom_scm_wb[cpu].entry)\n"
                "\t\t\tcontinue;\n"
                "\t\tflags |= qcom_scm_wb[cpu].flag;\n"
                "\t}",
            ),
            (
                "\tret = qcom_scm_call_atomic(dev, &desc);\n"
                "\tif (ret >= 0)\n"
                "\t\t*val = desc.res[0];",
                "\tret = qcom_scm_call_atomic(dev, &desc);\n"
                "\tif (ret >= 0 && val)\n"
                "\t\t*val = desc.res[0];",
            ),
            (
                "\tret = qcom_scm_call(dev, &desc);\n"
                "\n"
                "\tif (ret >= 0)\n"
                "\t\t*version = desc.res[0];",
                "\tret = qcom_scm_call(dev, &desc);\n"
                "\n"
                "\tif (ret >= 0 && version)\n"
                "\t\t*version = desc.res[0];",
            ),
            (
                "int __qcom_scm_hdcp_req(struct device *dev, struct qcom_scm_hdcp_req *req,\n"
                "\t\t\tu32 req_cnt, u32 *resp)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct qcom_scm_desc desc = {\n"
                "\t\t.svc = QCOM_SCM_SVC_HDCP,\n"
                "\t\t.cmd = QCOM_SCM_HDCP_INVOKE,\n"
                "\t\t.owner = ARM_SMCCC_OWNER_SIP,\n"
                "\t};\n"
                "\n"
                "\tif (req_cnt > QCOM_SCM_HDCP_MAX_REQ_CNT)\n"
                "\t\treturn -ERANGE;\n"
                "\n"
                "\tdesc.args[0] = req[0].addr;\n"
                "\tdesc.args[1] = req[0].val;\n"
                "\tdesc.args[2] = req[1].addr;\n"
                "\tdesc.args[3] = req[1].val;\n"
                "\tdesc.args[4] = req[2].addr;\n"
                "\tdesc.args[5] = req[2].val;\n"
                "\tdesc.args[6] = req[3].addr;\n"
                "\tdesc.args[7] = req[3].val;\n"
                "\tdesc.args[8] = req[4].addr;\n"
                "\tdesc.args[9] = req[4].val;\n"
                "\tdesc.arginfo = QCOM_SCM_ARGS(10);\n"
                "\n"
                "\tret = qcom_scm_call(dev, &desc);\n"
                "\t*resp = desc.res[0];",
                "int __qcom_scm_hdcp_req(struct device *dev, struct qcom_scm_hdcp_req *req,\n"
                "\t\t\tu32 req_cnt, u32 *resp)\n"
                "{\n"
                "\tint ret;\n"
                "\tu32 i;\n"
                "\tstruct qcom_scm_desc desc = {\n"
                "\t\t.svc = QCOM_SCM_SVC_HDCP,\n"
                "\t\t.cmd = QCOM_SCM_HDCP_INVOKE,\n"
                "\t\t.owner = ARM_SMCCC_OWNER_SIP,\n"
                "\t};\n"
                "\n"
                "\tif (!req || !resp || !req_cnt)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (req_cnt > QCOM_SCM_HDCP_MAX_REQ_CNT)\n"
                "\t\treturn -ERANGE;\n"
                "\n"
                "\tfor (i = 0; i < req_cnt; i++) {\n"
                "\t\tdesc.args[i * 2] = req[i].addr;\n"
                "\t\tdesc.args[i * 2 + 1] = req[i].val;\n"
                "\t}\n"
                "\tdesc.arginfo = QCOM_SCM_ARGS(10);\n"
                "\n"
                "\tret = qcom_scm_call(dev, &desc);\n"
                "\t*resp = desc.res[0];",
            ),
            (
                "\tif (buf_size < 3)\n"
                "\t\treturn -EINVAL;",
                "\tif (!buf || buf_size < 3)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "int __qcom_scm_tsens_reinit(struct device *dev, int *tsens_ret)\n"
                "{\n"
                "\tunsigned int ret;",
                "int __qcom_scm_tsens_reinit(struct device *dev, int *tsens_ret)\n"
                "{\n"
                "\tint ret;",
            ),
            (
                "int __qcom_scm_qseecom_do(struct device *dev, u32 cmd_id, struct scm_desc *desc,\n"
                "\t\t\t  bool retry)\n"
                "{\n"
                "\tint _ret;\n"
                "\tstruct qcom_scm_desc _desc;\n"
                "\n"
                "\tmemcpy(&_desc.args, desc->args, sizeof(_desc.args));",
                "int __qcom_scm_qseecom_do(struct device *dev, u32 cmd_id, struct scm_desc *desc,\n"
                "\t\t\t  bool retry)\n"
                "{\n"
                "\tint _ret;\n"
                "\tstruct qcom_scm_desc _desc = { };\n"
                "\n"
                "\tif (!desc)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmemcpy(&_desc.args, desc->args, sizeof(_desc.args));",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/firmware/qtee_shmbridge.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/qtee_shmbridge.c",
        "/* COS17_R11_W3_QTEE_SHMBRIDGE_FIX */",
        "qtee_shmbridge.c static list/mutex init, handle leak, size overflow, dangling teardown, formats",
        [
            (
                "static struct bridge_info default_bridge;\n"
                "static struct bridge_list bridge_list_head;",
                "static struct bridge_info default_bridge; /* COS17_R11_W3_QTEE_SHMBRIDGE_FIX */\n"
                "static struct bridge_list bridge_list_head = {\n"
                "\t.head = LIST_HEAD_INIT(bridge_list_head.head),\n"
                "\t.lock = __MUTEX_INITIALIZER(bridge_list_head.lock),\n"
                "};",
            ),
            (
                "\tret = qtee_shmbridge_list_add_nolock(paddr, *handle);\n"
                "exit:\n"
                "\tmutex_unlock(&bridge_list_head.lock);",
                "\tret = qtee_shmbridge_list_add_nolock(paddr, *handle);\n"
                "\tif (ret) {\n"
                "\t\tqcom_scm_delete_shm_bridge(*handle);\n"
                "\t\t*handle = 0;\n"
                "\t}\n"
                "exit:\n"
                "\tmutex_unlock(&bridge_list_head.lock);",
            ),
            (
                "\t\tpr_err(\"Failed to del bridge %lld, ret = %d\\n\", handle, ret);",
                "\t\tpr_err(\"Failed to del bridge %llu, ret = %d\\n\", handle, ret);",
            ),
            (
                "\tif (size > default_bridge.size) {\n"
                "\t\tpr_err(\"requestd size %zu is larger than bridge size %d\\n\",\n"
                "\t\t\tsize, default_bridge.size);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}",
                "\tif (!size || !default_bridge.genpool) {\n"
                "\t\tret = default_bridge.genpool ? -EINVAL : -ENODEV;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tif (size > default_bridge.size) {\n"
                "\t\tpr_err(\"requestd size %zu is larger than bridge size %zu\\n\",\n"
                "\t\t\tsize, default_bridge.size);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}",
            ),
            (
                "\tif (IS_ERR_OR_NULL(shm) || !shm->vaddr)\n"
                "\t\treturn;\n"
                "\tgen_pool_free(default_bridge.genpool, (unsigned long)shm->vaddr,\n"
                "\t\t      shm->size);\n"
                "}",
                "\tif (IS_ERR_OR_NULL(shm) || !shm->vaddr || !default_bridge.genpool)\n"
                "\t\treturn;\n"
                "\tgen_pool_free(default_bridge.genpool, (unsigned long)shm->vaddr,\n"
                "\t\t      shm->size);\n"
                "\tshm->vaddr = NULL;\n"
                "}",
            ),
            (
                "void qtee_shmbridge_flush_shm_buf(struct qtee_shm *shm)\n"
                "{\n"
                "\tif (shm)\n"
                "\t\treturn dma_sync_single_for_device(default_bridge.dev,\n"
                "\t\t\t\tshm->paddr, shm->size, DMA_TO_DEVICE);\n"
                "}\n"
                "EXPORT_SYMBOL(qtee_shmbridge_flush_shm_buf);\n"
                "\n"
                "/* cache invalidation operation for buffer sub-allocated from default bridge */\n"
                "void qtee_shmbridge_inv_shm_buf(struct qtee_shm *shm)\n"
                "{\n"
                "\tif (shm)\n"
                "\t\treturn dma_sync_single_for_cpu(default_bridge.dev,\n"
                "\t\t\t\tshm->paddr, shm->size, DMA_FROM_DEVICE);\n"
                "}",
                "void qtee_shmbridge_flush_shm_buf(struct qtee_shm *shm)\n"
                "{\n"
                "\tif (!IS_ERR_OR_NULL(shm) && default_bridge.dev && shm->size)\n"
                "\t\tdma_sync_single_for_device(default_bridge.dev,\n"
                "\t\t\t\tshm->paddr, shm->size, DMA_TO_DEVICE);\n"
                "}\n"
                "EXPORT_SYMBOL(qtee_shmbridge_flush_shm_buf);\n"
                "\n"
                "/* cache invalidation operation for buffer sub-allocated from default bridge */\n"
                "void qtee_shmbridge_inv_shm_buf(struct qtee_shm *shm)\n"
                "{\n"
                "\tif (!IS_ERR_OR_NULL(shm) && default_bridge.dev && shm->size)\n"
                "\t\tdma_sync_single_for_cpu(default_bridge.dev,\n"
                "\t\t\t\tshm->paddr, shm->size, DMA_FROM_DEVICE);\n"
                "}",
            ),
            (
                "\tif (ret)\n"
                "\t\tdefault_bridge.size = DEFAULT_BRIDGE_SIZE;\n"
                "\telse\n"
                "\t\tdefault_bridge.size = custom_bridge_size * MIN_BRIDGE_SIZE;\n"
                "\n"
                "\tpr_debug(\"qtee shmbridge registered default bridge with size %x bytes\\n\",\n"
                "\t\tdefault_bridge.size);",
                "\tif (ret) {\n"
                "\t\tdefault_bridge.size = DEFAULT_BRIDGE_SIZE;\n"
                "\t} else {\n"
                "\t\tsize_t bridge_sz;\n"
                "\n"
                "\t\tif (!custom_bridge_size ||\n"
                "\t\t    custom_bridge_size > (SIZE_MAX / MIN_BRIDGE_SIZE)) {\n"
                "\t\t\tpr_err(\"invalid custom bridge size %u\\n\",\n"
                "\t\t\t       custom_bridge_size);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tbridge_sz = (size_t)custom_bridge_size * MIN_BRIDGE_SIZE;\n"
                "\t\tif (get_order(bridge_sz) >= MAX_ORDER) {\n"
                "\t\t\tpr_err(\"custom bridge size %zu exceeds MAX_ORDER\\n\",\n"
                "\t\t\t       bridge_sz);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tdefault_bridge.size = bridge_sz;\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"qtee shmbridge registered default bridge with size %zx bytes\\n\",\n"
                "\t\tdefault_bridge.size);",
            ),
            (
                "\tmutex_init(&bridge_list_head.lock);\n"
                "\tINIT_LIST_HEAD(&bridge_list_head.head);\n"
                "\n"
                "\t/* temporarily disable shm bridge mechanism */",
                "\t/* temporarily disable shm bridge mechanism */",
            ),
            (
                "\tpr_debug(\"qtee shmbridge registered default bridge with size %d bytes\\n\",\n"
                "\t\t\tdefault_bridge.size);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "exit_deregister_default_bridge:\n"
                "\tqtee_shmbridge_deregister(default_bridge.handle);\n"
                "\tqtee_shmbridge_enable(false);\n"
                "exit_destroy_pool:\n"
                "\tgen_pool_destroy(default_bridge.genpool);\n"
                "exit_unmap:\n"
                "\tdma_unmap_single(&pdev->dev, default_bridge.paddr, default_bridge.size,\n"
                "\t\t\tDMA_TO_DEVICE);\n"
                "exit_freebuf:\n"
                "\tfree_pages((long)default_bridge.vaddr, get_order(default_bridge.size));\n"
                "\tdefault_bridge.vaddr = NULL;\n"
                "exit:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int qtee_shmbridge_probe(struct platform_device *pdev)\n"
                "{\n"
                "#ifdef CONFIG_ARM64\n"
                "\tdma_set_mask(&pdev->dev, DMA_BIT_MASK(64));\n"
                "#endif\n"
                "\treturn qtee_shmbridge_init(pdev);\n"
                "}\n"
                "\n"
                "static int qtee_shmbridge_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tqtee_shmbridge_deregister(default_bridge.handle);\n"
                "\tgen_pool_destroy(default_bridge.genpool);\n"
                "\tdma_unmap_single(&pdev->dev, default_bridge.paddr, default_bridge.size,\n"
                "\t\t\tDMA_TO_DEVICE);\n"
                "\tfree_pages((long)default_bridge.vaddr, get_order(default_bridge.size));\n"
                "\treturn 0;\n"
                "}",
                "\tpr_debug(\"qtee shmbridge registered default bridge with size %zu bytes\\n\",\n"
                "\t\t\tdefault_bridge.size);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "exit_deregister_default_bridge:\n"
                "\tqtee_shmbridge_enable(false);\n"
                "exit_destroy_pool:\n"
                "\tgen_pool_destroy(default_bridge.genpool);\n"
                "\tdefault_bridge.genpool = NULL;\n"
                "exit_unmap:\n"
                "\tdma_unmap_single(&pdev->dev, default_bridge.paddr, default_bridge.size,\n"
                "\t\t\tDMA_TO_DEVICE);\n"
                "\tdefault_bridge.paddr = 0;\n"
                "\tdefault_bridge.dev = NULL;\n"
                "exit_freebuf:\n"
                "\tfree_pages((unsigned long)default_bridge.vaddr,\n"
                "\t\t   get_order(default_bridge.size));\n"
                "\tdefault_bridge.vaddr = NULL;\n"
                "\tdefault_bridge.size = 0;\n"
                "exit:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int qtee_shmbridge_probe(struct platform_device *pdev)\n"
                "{\n"
                "#ifdef CONFIG_ARM64\n"
                "\tdma_set_mask(&pdev->dev, DMA_BIT_MASK(64));\n"
                "#endif\n"
                "\treturn qtee_shmbridge_init(pdev);\n"
                "}\n"
                "\n"
                "static int qtee_shmbridge_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tif (!default_bridge.vaddr)\n"
                "\t\treturn 0;\n"
                "\tif (default_bridge.handle) {\n"
                "\t\tqtee_shmbridge_deregister(default_bridge.handle);\n"
                "\t\tdefault_bridge.handle = 0;\n"
                "\t}\n"
                "\tif (default_bridge.genpool) {\n"
                "\t\tgen_pool_destroy(default_bridge.genpool);\n"
                "\t\tdefault_bridge.genpool = NULL;\n"
                "\t}\n"
                "\tdma_unmap_single(&pdev->dev, default_bridge.paddr, default_bridge.size,\n"
                "\t\t\tDMA_TO_DEVICE);\n"
                "\tfree_pages((unsigned long)default_bridge.vaddr,\n"
                "\t\t   get_order(default_bridge.size));\n"
                "\tdefault_bridge.vaddr = NULL;\n"
                "\tdefault_bridge.paddr = 0;\n"
                "\tdefault_bridge.size = 0;\n"
                "\tdefault_bridge.dev = NULL;\n"
                "\treturn 0;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/firmware/arm_scmi/base.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/arm_scmi/base.c",
        "/* COS17_R11_W3_SCMI_BASE_FIX */",
        "arm_scmi/base.c rx.len bounds validation, protocol list OOB read, NUL termination, uninit name",
        [
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tattr_info = t->rx.buf;\n"
                "\t\trev->num_protocols = attr_info->num_protocols;\n"
                "\t\trev->num_agents = attr_info->num_agents;\n"
                "\t}",
                "\tret = scmi_do_xfer(handle, t); /* COS17_R11_W3_SCMI_BASE_FIX */\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(*attr_info)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t} else {\n"
                "\t\t\tattr_info = t->rx.buf;\n"
                "\t\t\trev->num_protocols = attr_info->num_protocols;\n"
                "\t\t\trev->num_agents = attr_info->num_agents;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret)\n"
                "\t\tmemcpy(vendor_id, t->rx.buf, size);",
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tsize_t cpy_len = min_t(size_t, t->rx.len, size - 1);\n"
                "\n"
                "\t\tmemcpy(vendor_id, t->rx.buf, cpy_len);\n"
                "\t\tvendor_id[cpy_len] = '\\0';\n"
                "\t}",
            ),
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\timpl_ver = t->rx.buf;\n"
                "\t\trev->impl_ver = le32_to_cpu(*impl_ver);\n"
                "\t}",
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(*impl_ver)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t} else {\n"
                "\t\t\timpl_ver = t->rx.buf;\n"
                "\t\t\trev->impl_ver = le32_to_cpu(*impl_ver);\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\t\tloop_num_ret = le32_to_cpu(*num_ret);\n"
                "\t\tif (loop_num_ret > MAX_PROTOCOLS_IMP - tot_num_ret) {\n"
                "\t\t\tdev_err(dev, \"No. of Protocol > MAX_PROTOCOLS_IMP\");\n"
                "\t\t\tbreak;\n"
                "\t\t}",
                "\t\tif (t->rx.len < sizeof(*num_ret)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tloop_num_ret = le32_to_cpu(*num_ret);\n"
                "\t\tif (loop_num_ret > t->rx.len - sizeof(*num_ret)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (loop_num_ret > MAX_PROTOCOLS_IMP - tot_num_ret) {\n"
                "\t\t\tdev_err(dev, \"No. of Protocol > MAX_PROTOCOLS_IMP\");\n"
                "\t\t\tbreak;\n"
                "\t\t}",
            ),
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret)\n"
                "\t\tstrlcpy(name, t->rx.buf, SCMI_MAX_STR_SIZE);",
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tsize_t cpy_len = min_t(size_t, t->rx.len, SCMI_MAX_STR_SIZE - 1);\n"
                "\n"
                "\t\tmemcpy(name, t->rx.buf, cpy_len);\n"
                "\t\tname[cpy_len] = '\\0';\n"
                "\t}",
            ),
            (
                "\tfor (id = 0; id < rev->num_agents; id++) {\n"
                "\t\tscmi_base_discover_agent_get(handle, id, name);\n"
                "\t\tdev_dbg(dev, \"Agent %d: %s\\n\", id, name);\n"
                "\t}",
                "\tfor (id = 0; id < rev->num_agents; id++) {\n"
                "\t\tname[0] = '\\0';\n"
                "\t\tif (!scmi_base_discover_agent_get(handle, id, name))\n"
                "\t\t\tdev_dbg(dev, \"Agent %d: %s\\n\", id, name);\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/firmware/arm_scmi/bus.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/arm_scmi/bus.c",
        "/* COS17_R11_W3_SCMI_BUS_FIX */",
        "arm_scmi/bus.c protocol_lock, of_node refcount, teardown ordering, id bounds, idr_destroy",
        [
            (
                "#include <linux/device.h>\n",
                "#include <linux/device.h>\n"
                "#include <linux/of.h>\n",
            ),
            (
                "static int scmi_protocol_init(int protocol_id, struct scmi_handle *handle)\n"
                "{\n"
                "\tscmi_prot_init_fn_t fn = idr_find(&scmi_protocols, protocol_id);\n"
                "\n"
                "\tif (unlikely(!fn))\n"
                "\t\treturn -EINVAL;\n"
                "\treturn fn(handle);\n"
                "}",
                "static int scmi_protocol_init(int protocol_id, struct scmi_handle *handle)\n"
                "{\n"
                "\tscmi_prot_init_fn_t fn; /* COS17_R11_W3_SCMI_BUS_FIX */\n"
                "\n"
                "\tspin_lock(&protocol_lock);\n"
                "\tfn = idr_find(&scmi_protocols, protocol_id);\n"
                "\tspin_unlock(&protocol_lock);\n"
                "\n"
                "\tif (unlikely(!fn))\n"
                "\t\treturn -EINVAL;\n"
                "\treturn fn(handle);\n"
                "}",
            ),
            (
                "static void scmi_device_release(struct device *dev)\n"
                "{\n"
                "\tkfree(to_scmi_dev(dev));\n"
                "}",
                "static void scmi_device_release(struct device *dev)\n"
                "{\n"
                "\tof_node_put(dev->of_node);\n"
                "\tkfree(to_scmi_dev(dev));\n"
                "}",
            ),
            (
                "\tscmi_dev->dev.parent = parent;\n"
                "\tscmi_dev->dev.of_node = np;\n"
                "\tscmi_dev->dev.bus = &scmi_bus_type;\n"
                "\tscmi_dev->dev.release = scmi_device_release;\n"
                "\tdev_set_name(&scmi_dev->dev, \"scmi_dev.%d\", id);\n"
                "\n"
                "\tretval = device_register(&scmi_dev->dev);\n"
                "\tif (retval)\n"
                "\t\tgoto put_dev;\n"
                "\n"
                "\treturn scmi_dev;\n"
                "put_dev:\n"
                "\tput_device(&scmi_dev->dev);\n"
                "\tida_simple_remove(&scmi_bus_id, id);\n"
                "\treturn NULL;\n"
                "}\n"
                "\n"
                "void scmi_device_destroy(struct scmi_device *scmi_dev)\n"
                "{\n"
                "\tscmi_handle_put(scmi_dev->handle);\n"
                "\tida_simple_remove(&scmi_bus_id, scmi_dev->id);\n"
                "\tdevice_unregister(&scmi_dev->dev);\n"
                "}",
                "\tscmi_dev->dev.parent = parent;\n"
                "\tscmi_dev->dev.of_node = of_node_get(np);\n"
                "\tscmi_dev->dev.bus = &scmi_bus_type;\n"
                "\tscmi_dev->dev.release = scmi_device_release;\n"
                "\tdev_set_name(&scmi_dev->dev, \"scmi_dev.%d\", id);\n"
                "\n"
                "\tretval = device_register(&scmi_dev->dev);\n"
                "\tif (retval)\n"
                "\t\tgoto put_dev;\n"
                "\n"
                "\treturn scmi_dev;\n"
                "put_dev:\n"
                "\tida_simple_remove(&scmi_bus_id, id);\n"
                "\tput_device(&scmi_dev->dev);\n"
                "\treturn NULL;\n"
                "}\n"
                "\n"
                "void scmi_device_destroy(struct scmi_device *scmi_dev)\n"
                "{\n"
                "\tconst struct scmi_handle *handle;\n"
                "\tint id;\n"
                "\n"
                "\tif (!scmi_dev)\n"
                "\t\treturn;\n"
                "\thandle = scmi_dev->handle;\n"
                "\tid = scmi_dev->id;\n"
                "\tdevice_unregister(&scmi_dev->dev);\n"
                "\tscmi_handle_put(handle);\n"
                "\tida_simple_remove(&scmi_bus_id, id);\n"
                "}",
            ),
            (
                "int scmi_protocol_register(int protocol_id, scmi_prot_init_fn_t fn)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tspin_lock(&protocol_lock);",
                "int scmi_protocol_register(int protocol_id, scmi_prot_init_fn_t fn)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (protocol_id < 0 || protocol_id >= INT_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock(&protocol_lock);",
            ),
            (
                "\tbus_unregister(&scmi_bus_type);\n"
                "\tida_destroy(&scmi_bus_id);\n"
                "}",
                "\tbus_unregister(&scmi_bus_type);\n"
                "\tidr_destroy(&scmi_protocols);\n"
                "\tida_destroy(&scmi_bus_id);\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/firmware/arm_scmi/clock.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/arm_scmi/clock.c",
        "/* COS17_R11_W3_SCMI_CLOCK_FIX */",
        "arm_scmi/clock.c rx.len & describe_rates OOB, name NUL, info_get bounds, init checks",
        [
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tci->num_clocks = le16_to_cpu(attr->num_clocks);\n"
                "\t\tci->max_async_req = attr->max_async_req;\n"
                "\t}",
                "\tret = scmi_do_xfer(handle, t); /* COS17_R11_W3_SCMI_CLOCK_FIX */\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(*attr)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t} else {\n"
                "\t\t\tci->num_clocks = le16_to_cpu(attr->num_clocks);\n"
                "\t\t\tci->max_async_req = attr->max_async_req;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret)\n"
                "\t\tstrlcpy(clk->name, attr->name, SCMI_MAX_STR_SIZE);\n"
                "\telse\n"
                "\t\tclk->name[0] = '\\0';",
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret && t->rx.len > offsetof(struct scmi_msg_resp_clock_attributes, name)) {\n"
                "\t\tsize_t name_len = min_t(size_t,\n"
                "\t\t\tt->rx.len - offsetof(struct scmi_msg_resp_clock_attributes, name),\n"
                "\t\t\tSCMI_MAX_STR_SIZE - 1);\n"
                "\n"
                "\t\tmemcpy(clk->name, attr->name, name_len);\n"
                "\t\tclk->name[name_len] = '\\0';\n"
                "\t} else {\n"
                "\t\tif (!ret)\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\tclk->name[0] = '\\0';\n"
                "\t}",
            ),
            (
                "\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto err;\n"
                "\n"
                "\t\trates_flag = le32_to_cpu(rlist->num_rates_flags);\n"
                "\t\tnum_remaining = NUM_REMAINING(rates_flag);\n"
                "\t\trate_discrete = RATE_DISCRETE(rates_flag);\n"
                "\t\tnum_returned = NUM_RETURNED(rates_flag);\n"
                "\n"
                "\t\tif (tot_rate_cnt + num_returned > SCMI_MAX_NUM_RATES) {\n"
                "\t\t\tdev_err(handle->dev, \"No. of rates > MAX_NUM_RATES\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!rate_discrete) {\n"
                "\t\t\tclk->range.min_rate = RATE_TO_U64(rlist->rate[0]);",
                "\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto err;\n"
                "\n"
                "\t\tif (t->rx.len < sizeof(*rlist)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\n"
                "\t\trates_flag = le32_to_cpu(rlist->num_rates_flags);\n"
                "\t\tnum_remaining = NUM_REMAINING(rates_flag);\n"
                "\t\trate_discrete = RATE_DISCRETE(rates_flag);\n"
                "\t\tnum_returned = NUM_RETURNED(rates_flag);\n"
                "\n"
                "\t\tif (tot_rate_cnt + num_returned > SCMI_MAX_NUM_RATES) {\n"
                "\t\t\tdev_err(handle->dev, \"No. of rates > MAX_NUM_RATES\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!rate_discrete) {\n"
                "\t\t\tif (t->rx.len < sizeof(*rlist) + 3 * sizeof(rlist->rate[0])) {\n"
                "\t\t\t\tret = -EPROTO;\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\t}\n"
                "\t\t\tclk->range.min_rate = RATE_TO_U64(rlist->rate[0]);",
            ),
            (
                "\t\trate = &clk->list.rates[tot_rate_cnt];\n"
                "\t\tfor (cnt = 0; cnt < num_returned; cnt++, rate++) {",
                "\t\tif (num_returned > (t->rx.len - sizeof(*rlist)) / sizeof(rlist->rate[0])) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\n"
                "\t\trate = &clk->list.rates[tot_rate_cnt];\n"
                "\t\tfor (cnt = 0; cnt < num_returned; cnt++, rate++) {",
            ),
            (
                "\tret = scmi_xfer_get_init(handle, CLOCK_RATE_GET, SCMI_PROTOCOL_CLOCK,\n"
                "\t\t\t\t sizeof(__le32), sizeof(u64), &t);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tput_unaligned_le32(clk_id, t->tx.buf);\n"
                "\n"
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret)\n"
                "\t\t*value = get_unaligned_le64(t->rx.buf);",
                "\tif (!value)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = scmi_xfer_get_init(handle, CLOCK_RATE_GET, SCMI_PROTOCOL_CLOCK,\n"
                "\t\t\t\t sizeof(__le32), sizeof(u64), &t);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tput_unaligned_le32(clk_id, t->tx.buf);\n"
                "\n"
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(u64))\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\telse\n"
                "\t\t\t*value = get_unaligned_le64(t->rx.buf);\n"
                "\t}",
            ),
            (
                "static const struct scmi_clock_info *\n"
                "scmi_clock_info_get(const struct scmi_handle *handle, u32 clk_id)\n"
                "{\n"
                "\tstruct clock_info *ci = handle->clk_priv;\n"
                "\tstruct scmi_clock_info *clk = ci->clk + clk_id;\n"
                "\n"
                "\tif (!clk->name[0])\n"
                "\t\treturn NULL;\n"
                "\n"
                "\treturn clk;\n"
                "}",
                "static const struct scmi_clock_info *\n"
                "scmi_clock_info_get(const struct scmi_handle *handle, u32 clk_id)\n"
                "{\n"
                "\tstruct clock_info *ci = handle->clk_priv;\n"
                "\tstruct scmi_clock_info *clk;\n"
                "\n"
                "\tif (!ci || clk_id >= ci->num_clocks)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tclk = ci->clk + clk_id;\n"
                "\tif (!clk->name[0])\n"
                "\t\treturn NULL;\n"
                "\n"
                "\treturn clk;\n"
                "}",
            ),
            (
                "static int scmi_clock_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tu32 version;\n"
                "\tint clkid, ret;\n"
                "\tstruct clock_info *cinfo;\n"
                "\n"
                "\tscmi_version_get(handle, SCMI_PROTOCOL_CLOCK, &version);\n"
                "\n"
                "\tdev_dbg(handle->dev, \"Clock Version %d.%d\\n\",\n"
                "\t\tPROTOCOL_REV_MAJOR(version), PROTOCOL_REV_MINOR(version));\n"
                "\n"
                "\tcinfo = devm_kzalloc(handle->dev, sizeof(*cinfo), GFP_KERNEL);\n"
                "\tif (!cinfo)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tscmi_clock_protocol_attributes_get(handle, cinfo);",
                "static int scmi_clock_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tu32 version = 0;\n"
                "\tint clkid, ret;\n"
                "\tstruct clock_info *cinfo;\n"
                "\n"
                "\tscmi_version_get(handle, SCMI_PROTOCOL_CLOCK, &version);\n"
                "\n"
                "\tdev_dbg(handle->dev, \"Clock Version %d.%d\\n\",\n"
                "\t\tPROTOCOL_REV_MAJOR(version), PROTOCOL_REV_MINOR(version));\n"
                "\n"
                "\tcinfo = devm_kzalloc(handle->dev, sizeof(*cinfo), GFP_KERNEL);\n"
                "\tif (!cinfo)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tret = scmi_clock_protocol_attributes_get(handle, cinfo);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/firmware/arm_scmi/driver.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/arm_scmi/driver.c",
        "/* COS17_R11_W3_SCMI_DRIVER_FIX */",
        "arm_scmi/driver.c fetch length underflow, rx xfer_id OOB, delayed_resp NULL, mbox leak, prot_id",
        [
            (
                "static void scmi_fetch_response(struct scmi_xfer *xfer,\n"
                "\t\t\t\tstruct scmi_shared_mem __iomem *mem)\n"
                "{\n"
                "\txfer->hdr.status = ioread32(mem->msg_payload);\n"
                "\t/* Skip the length of header and status in payload area i.e 8 bytes */\n"
                "\txfer->rx.len = min_t(size_t, xfer->rx.len, ioread32(&mem->length) - 8);\n"
                "\n"
                "\t/* Take a copy to the rx buffer.. */\n"
                "\tmemcpy_fromio(xfer->rx.buf, mem->msg_payload + 4, xfer->rx.len);\n"
                "}",
                "static void scmi_fetch_response(struct scmi_xfer *xfer,\n"
                "\t\t\t\tstruct scmi_shared_mem __iomem *mem)\n"
                "{\n"
                "\tu32 msg_len = ioread32(&mem->length); /* COS17_R11_W3_SCMI_DRIVER_FIX */\n"
                "\n"
                "\tif (msg_len < 8) {\n"
                "\t\txfer->hdr.status = SCMI_ERR_COMMS;\n"
                "\t\txfer->rx.len = 0;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\txfer->hdr.status = ioread32(mem->msg_payload);\n"
                "\t/* Skip the length of header and status in payload area i.e 8 bytes */\n"
                "\txfer->rx.len = min_t(size_t, xfer->rx.len, msg_len - 8);\n"
                "\n"
                "\t/* Take a copy to the rx buffer.. */\n"
                "\tif (xfer->rx.len)\n"
                "\t\tmemcpy_fromio(xfer->rx.buf, mem->msg_payload + 4, xfer->rx.len);\n"
                "}",
            ),
            (
                "\t/* Are we even expecting this? */\n"
                "\tif (!test_bit(xfer_id, minfo->xfer_alloc_table)) {\n"
                "\t\tdev_err(dev, \"message for %d is not expected!\\n\", xfer_id);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\txfer = &minfo->xfer_block[xfer_id];\n"
                "\n"
                "\t/* rx.len could be shrunk in the sync do_xfer, so reset to maxsz */\n"
                "\tif (msg_type == MSG_TYPE_DELAYED_RESP)\n"
                "\t\txfer->rx.len = info->desc->max_msg_size;\n"
                "\n"
                "\tscmi_dump_header_dbg(dev, &xfer->hdr);\n"
                "\n"
                "\tscmi_fetch_response(xfer, mem);\n"
                "\n"
                "\tif (msg_type == MSG_TYPE_DELAYED_RESP)\n"
                "\t\tcomplete(xfer->async_done);\n"
                "\telse\n"
                "\t\tcomplete(&xfer->done);",
                "\t/* Are we even expecting this? */\n"
                "\tif (xfer_id >= info->desc->max_msg ||\n"
                "\t    !test_bit(xfer_id, minfo->xfer_alloc_table)) {\n"
                "\t\tdev_err(dev, \"message for %d is not expected!\\n\", xfer_id);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\txfer = &minfo->xfer_block[xfer_id];\n"
                "\n"
                "\t/* rx.len could be shrunk in the sync do_xfer, so reset to maxsz */\n"
                "\tif (msg_type == MSG_TYPE_DELAYED_RESP) {\n"
                "\t\tstruct completion *async_done = READ_ONCE(xfer->async_done);\n"
                "\n"
                "\t\tif (!async_done) {\n"
                "\t\t\tdev_err(dev, \"unexpected delayed resp for %d\\n\", xfer_id);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\txfer->rx.len = info->desc->max_msg_size;\n"
                "\t\tscmi_dump_header_dbg(dev, &xfer->hdr);\n"
                "\t\tscmi_fetch_response(xfer, mem);\n"
                "\t\tcomplete(async_done);\n"
                "\t} else {\n"
                "\t\tscmi_dump_header_dbg(dev, &xfer->hdr);\n"
                "\t\tscmi_fetch_response(xfer, mem);\n"
                "\t\tcomplete(&xfer->done);\n"
                "\t}",
            ),
            (
                "int scmi_xfer_get_init(const struct scmi_handle *handle, u8 msg_id, u8 prot_id,\n"
                "\t\t       size_t tx_size, size_t rx_size, struct scmi_xfer **p)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct scmi_xfer *xfer;\n"
                "\tstruct scmi_info *info = handle_to_scmi_info(handle);\n"
                "\tstruct scmi_xfers_info *minfo = &info->tx_minfo;\n"
                "\tstruct device *dev = info->dev;",
                "int scmi_xfer_get_init(const struct scmi_handle *handle, u8 msg_id, u8 prot_id,\n"
                "\t\t       size_t tx_size, size_t rx_size, struct scmi_xfer **p)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct scmi_xfer *xfer;\n"
                "\tstruct scmi_info *info;\n"
                "\tstruct scmi_xfers_info *minfo;\n"
                "\tstruct device *dev;\n"
                "\n"
                "\tif (!handle || !p)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tinfo = handle_to_scmi_info(handle);\n"
                "\tminfo = &info->tx_minfo;\n"
                "\tdev = info->dev;",
            ),
            (
                "\tret = scmi_xfer_get_init(handle, PROTOCOL_VERSION, protocol, 0,\n"
                "\t\t\t\t sizeof(*version), &t);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\trev_info = t->rx.buf;\n"
                "\t\t*version = le32_to_cpu(*rev_info);\n"
                "\t}",
                "\tif (!version)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = scmi_xfer_get_init(handle, PROTOCOL_VERSION, protocol, 0,\n"
                "\t\t\t\t sizeof(*version), &t);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(*rev_info)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t} else {\n"
                "\t\t\trev_info = t->rx.buf;\n"
                "\t\t\t*version = le32_to_cpu(*rev_info);\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tconst char *desc = tx ? \"Tx\" : \"Rx\";",
                "\tconst char *desc = tx ? \"Tx\" : \"Rx\";\n"
                "\tbool chan_requested = false;",
            ),
            (
                "\tshmem = of_parse_phandle(np, \"shmem\", idx);\n"
                "\tret = of_address_to_resource(shmem, 0, &res);\n"
                "\tof_node_put(shmem);",
                "\tshmem = of_parse_phandle(np, \"shmem\", idx);\n"
                "\tif (!shmem) {\n"
                "\t\tdev_err(dev, \"failed to parse SCMI %s shmem phandle\\n\", desc);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\tret = of_address_to_resource(shmem, 0, &res);\n"
                "\tof_node_put(shmem);",
            ),
            (
                "\tif (IS_ERR(cinfo->chan)) {\n"
                "\t\tret = PTR_ERR(cinfo->chan);\n"
                "\t\tif (ret != -EPROBE_DEFER)\n"
                "\t\t\tdev_err(dev, \"failed to request SCMI %s mailbox\\n\",\n"
                "\t\t\t\tdesc);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "idr_alloc:\n"
                "\tret = idr_alloc(idr, cinfo, prot_id, prot_id + 1, GFP_KERNEL);\n"
                "\tif (ret != prot_id) {\n"
                "\t\tdev_err(dev, \"unable to allocate SCMI idr slot err %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tif (IS_ERR(cinfo->chan)) {\n"
                "\t\tret = PTR_ERR(cinfo->chan);\n"
                "\t\tif (ret != -EPROBE_DEFER)\n"
                "\t\t\tdev_err(dev, \"failed to request SCMI %s mailbox\\n\",\n"
                "\t\t\t\tdesc);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tchan_requested = true;\n"
                "\n"
                "idr_alloc:\n"
                "\tret = idr_alloc(idr, cinfo, prot_id, prot_id + 1, GFP_KERNEL);\n"
                "\tif (ret != prot_id) {\n"
                "\t\tdev_err(dev, \"unable to allocate SCMI idr slot err %d\\n\", ret);\n"
                "\t\tif (chan_requested)\n"
                "\t\t\tmbox_free_channel(cinfo->chan);\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
            (
                "\t\tif (!FIELD_FIT(MSG_PROTOCOL_ID_MASK, prot_id))\n"
                "\t\t\tdev_err(dev, \"Out of range protocol %d\\n\", prot_id);",
                "\t\tif (!FIELD_FIT(MSG_PROTOCOL_ID_MASK, prot_id)) {\n"
                "\t\t\tdev_err(dev, \"Out of range protocol %d\\n\", prot_id);\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/firmware/arm_scmi/memlat_vendor.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/arm_scmi/memlat_vendor.c",
        "/* COS17_R11_W3_SCMI_MEMLAT_FIX */",
        "arm_scmi/memlat_vendor.c NULL buf, stale tx val, get_data bounds/reset, init version",
        [
            (
                "#include \"common.h\"",
                "#include <linux/sizes.h> /* COS17_R11_W3_SCMI_MEMLAT_FIX */\n"
                "#include \"common.h\"",
            ),
            (
                "\tif (nr_entries > MAX_PMU_ENTRIES)\n"
                "\t\treturn -EINVAL;",
                "\tif (nr_entries > MAX_PMU_ENTRIES || (nr_entries && !buf))\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (nr_rows > MAX_MAP_ENTRIES)\n"
                "\t\treturn -EINVAL;",
                "\tif (nr_rows > MAX_MAP_ENTRIES || (nr_rows && !buf))\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tmsg = t->tx.buf;\n"
                "\tmsg->cpumask = cpu_to_le32(cpus_mpidr);\n"
                "\tmsg->mon_type = cpu_to_le32(mon_type);\n"
                "\tret = scmi_do_xfer(handle, t);",
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tmsg = t->tx.buf;\n"
                "\tmsg->cpumask = cpu_to_le32(cpus_mpidr);\n"
                "\tmsg->mon_type = cpu_to_le32(mon_type);\n"
                "\tmsg->val = 0;\n"
                "\tret = scmi_do_xfer(handle, t);",
            ),
            (
                "\tret = scmi_xfer_get_init(handle, MEMLAT_GET_DATA,\n"
                "\t\t\t\t SCMI_PROTOCOL_MEMLAT, sizeof(*msg),\n"
                "\t\t\t\t SCMI_MAX_RX_SIZE, &t);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tdo {\n"
                "\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\tif (ret == -ETIMEDOUT)\n"
                "\t\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tmemcpy((buf + prev_cnt), t->rx.buf, t->rx.len);\n"
                "\t\tprev_cnt += t->rx.len;\n"
                "\t} while (t->rx.len >= SCMI_MAX_GET_DATA_SIZE);",
                "\tif (!handle || !buf)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = scmi_xfer_get_init(handle, MEMLAT_GET_DATA,\n"
                "\t\t\t\t SCMI_PROTOCOL_MEMLAT, sizeof(*msg),\n"
                "\t\t\t\t SCMI_MAX_RX_SIZE, &t);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tdo {\n"
                "\t\tmemset(t->tx.buf, 0, sizeof(*msg));\n"
                "\t\tt->rx.len = SCMI_MAX_RX_SIZE;\n"
                "\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\tif (ret == -ETIMEDOUT) {\n"
                "\t\t\tmemset(t->tx.buf, 0, sizeof(*msg));\n"
                "\t\t\tt->rx.len = SCMI_MAX_RX_SIZE;\n"
                "\t\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\t}\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (t->rx.len > SCMI_MAX_RX_SIZE ||\n"
                "\t\t    prev_cnt > SZ_64K - t->rx.len) {\n"
                "\t\t\tret = -EOVERFLOW;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tmemcpy((buf + prev_cnt), t->rx.buf, t->rx.len);\n"
                "\t\tprev_cnt += t->rx.len;\n"
                "\t} while (t->rx.len >= SCMI_MAX_GET_DATA_SIZE);",
            ),
            (
                "static int scmi_memlat_vendor_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tu32 version;",
                "static int scmi_memlat_vendor_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tu32 version = 0;",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/firmware/arm_scmi/perf.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/arm_scmi/perf.c",
        "/* COS17_R11_W3_SCMI_PERF_FIX */",
        "arm_scmi/perf.c rx.len/OPP OOB, div64/div0, domain bounds, fc size u32, of_node_put, opp_count=0",
        [
            (
                "#include <linux/sort.h>",
                "#include <linux/math64.h> /* COS17_R11_W3_SCMI_PERF_FIX */\n"
                "#include <linux/sort.h>",
            ),
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tu16 flags = le16_to_cpu(attr->flags);\n"
                "\n"
                "\t\tpi->num_domains = le16_to_cpu(attr->num_domains);\n"
                "\t\tpi->power_scale_mw = POWER_SCALE_IN_MILLIWATT(flags);\n"
                "\t\tpi->stats_addr = le32_to_cpu(attr->stats_addr_low) |\n"
                "\t\t\t\t(u64)le32_to_cpu(attr->stats_addr_high) << 32;\n"
                "\t\tpi->stats_size = le32_to_cpu(attr->stats_size);\n"
                "\t}",
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(*attr)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t} else {\n"
                "\t\t\tu16 flags = le16_to_cpu(attr->flags);\n"
                "\n"
                "\t\t\tpi->num_domains = le16_to_cpu(attr->num_domains);\n"
                "\t\t\tpi->power_scale_mw = POWER_SCALE_IN_MILLIWATT(flags);\n"
                "\t\t\tpi->stats_addr = le32_to_cpu(attr->stats_addr_low) |\n"
                "\t\t\t\t\t(u64)le32_to_cpu(attr->stats_addr_high) << 32;\n"
                "\t\t\tpi->stats_size = le32_to_cpu(attr->stats_size);\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tu32 flags = le32_to_cpu(attr->flags);\n"
                "\n"
                "\t\tdom_info->set_limits = SUPPORTS_SET_LIMITS(flags);\n"
                "\t\tdom_info->set_perf = SUPPORTS_SET_PERF_LVL(flags);\n"
                "\t\tdom_info->perf_limit_notify = SUPPORTS_PERF_LIMIT_NOTIFY(flags);\n"
                "\t\tdom_info->perf_level_notify = SUPPORTS_PERF_LEVEL_NOTIFY(flags);\n"
                "\t\tdom_info->perf_fastchannels = SUPPORTS_PERF_FASTCHANNELS(flags);\n"
                "\t\tdom_info->sustained_freq_khz =\n"
                "\t\t\t\t\tle32_to_cpu(attr->sustained_freq_khz);\n"
                "\t\tdom_info->sustained_perf_level =\n"
                "\t\t\t\t\tle32_to_cpu(attr->sustained_perf_level);\n"
                "\t\tif (!dom_info->sustained_freq_khz ||\n"
                "\t\t    !dom_info->sustained_perf_level)\n"
                "\t\t\t/* CPUFreq converts to kHz, hence default 1000 */\n"
                "\t\t\tdom_info->mult_factor =\t1000;\n"
                "\t\telse\n"
                "\t\t\tdom_info->mult_factor =\n"
                "\t\t\t\t\t(dom_info->sustained_freq_khz * 1000) /\n"
                "\t\t\t\t\tdom_info->sustained_perf_level;\n"
                "\t\tstrlcpy(dom_info->name, attr->name, SCMI_MAX_STR_SIZE);\n"
                "\t}",
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret && t->rx.len >= offsetof(struct scmi_msg_resp_perf_domain_attributes, name)) {\n"
                "\t\tu32 flags = le32_to_cpu(attr->flags);\n"
                "\t\tsize_t name_len = min_t(size_t,\n"
                "\t\t\tt->rx.len - offsetof(struct scmi_msg_resp_perf_domain_attributes, name),\n"
                "\t\t\tSCMI_MAX_STR_SIZE - 1);\n"
                "\n"
                "\t\tdom_info->set_limits = SUPPORTS_SET_LIMITS(flags);\n"
                "\t\tdom_info->set_perf = SUPPORTS_SET_PERF_LVL(flags);\n"
                "\t\tdom_info->perf_limit_notify = SUPPORTS_PERF_LIMIT_NOTIFY(flags);\n"
                "\t\tdom_info->perf_level_notify = SUPPORTS_PERF_LEVEL_NOTIFY(flags);\n"
                "\t\tdom_info->perf_fastchannels = SUPPORTS_PERF_FASTCHANNELS(flags);\n"
                "\t\tdom_info->sustained_freq_khz =\n"
                "\t\t\t\t\tle32_to_cpu(attr->sustained_freq_khz);\n"
                "\t\tdom_info->sustained_perf_level =\n"
                "\t\t\t\t\tle32_to_cpu(attr->sustained_perf_level);\n"
                "\t\tif (!dom_info->sustained_freq_khz ||\n"
                "\t\t    !dom_info->sustained_perf_level)\n"
                "\t\t\t/* CPUFreq converts to kHz, hence default 1000 */\n"
                "\t\t\tdom_info->mult_factor =\t1000;\n"
                "\t\telse\n"
                "\t\t\tdom_info->mult_factor = div64_u64(\n"
                "\t\t\t\t(u64)dom_info->sustained_freq_khz * 1000ULL,\n"
                "\t\t\t\tdom_info->sustained_perf_level);\n"
                "\t\tif (!dom_info->mult_factor)\n"
                "\t\t\tdom_info->mult_factor = 1000;\n"
                "\t\tmemcpy(dom_info->name, attr->name, name_len);\n"
                "\t\tdom_info->name[name_len] = '\\0';\n"
                "\t} else if (!ret) {\n"
                "\t\tret = -EPROTO;\n"
                "\t}",
            ),
            (
                "static int opp_cmp_func(const void *opp1, const void *opp2)\n"
                "{\n"
                "\tconst struct scmi_opp *t1 = opp1, *t2 = opp2;\n"
                "\n"
                "\treturn t1->perf - t2->perf;\n"
                "}",
                "static int opp_cmp_func(const void *opp1, const void *opp2)\n"
                "{\n"
                "\tconst struct scmi_opp *t1 = opp1, *t2 = opp2;\n"
                "\n"
                "\treturn (t1->perf > t2->perf) - (t1->perf < t2->perf);\n"
                "}",
            ),
            (
                "\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\tif (ret)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tnum_returned = le16_to_cpu(level_info->num_returned);\n"
                "\t\tnum_remaining = le16_to_cpu(level_info->num_remaining);\n"
                "\t\tif (tot_opp_cnt + num_returned > MAX_OPPS) {",
                "\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\tif (ret)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (t->rx.len < sizeof(*level_info)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tnum_returned = le16_to_cpu(level_info->num_returned);\n"
                "\t\tnum_remaining = le16_to_cpu(level_info->num_remaining);\n"
                "\t\tif (num_returned > (t->rx.len - sizeof(*level_info)) / sizeof(level_info->opp[0])) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (tot_opp_cnt + num_returned > MAX_OPPS) {",
            ),
            (
                "static int scmi_perf_limits_set(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t\tu32 max_perf, u32 min_perf)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom = pi->dom_info + domain;",
                "static int scmi_perf_limits_set(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t\tu32 max_perf, u32 min_perf)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom;\n"
                "\n"
                "\tif (!pi || domain >= pi->num_domains)\n"
                "\t\treturn -EINVAL;\n"
                "\tdom = pi->dom_info + domain;",
            ),
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tlimits = t->rx.buf;\n"
                "\n"
                "\t\t*max_perf = le32_to_cpu(limits->max_level);\n"
                "\t\t*min_perf = le32_to_cpu(limits->min_level);\n"
                "\t}",
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(*limits)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t} else {\n"
                "\t\t\tlimits = t->rx.buf;\n"
                "\n"
                "\t\t\t*max_perf = le32_to_cpu(limits->max_level);\n"
                "\t\t\t*min_perf = le32_to_cpu(limits->min_level);\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "static int scmi_perf_limits_get(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t\tu32 *max_perf, u32 *min_perf)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom = pi->dom_info + domain;",
                "static int scmi_perf_limits_get(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t\tu32 *max_perf, u32 *min_perf)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom;\n"
                "\n"
                "\tif (!pi || !max_perf || !min_perf || domain >= pi->num_domains)\n"
                "\t\treturn -EINVAL;\n"
                "\tdom = pi->dom_info + domain;",
            ),
            (
                "static int scmi_perf_level_set(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t       u32 level, bool poll)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom = pi->dom_info + domain;",
                "static int scmi_perf_level_set(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t       u32 level, bool poll)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom;\n"
                "\n"
                "\tif (!pi || domain >= pi->num_domains)\n"
                "\t\treturn -EINVAL;\n"
                "\tdom = pi->dom_info + domain;",
            ),
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret)\n"
                "\t\t*level = get_unaligned_le32(t->rx.buf);",
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(u32))\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\telse\n"
                "\t\t\t*level = get_unaligned_le32(t->rx.buf);\n"
                "\t}",
            ),
            (
                "static int scmi_perf_level_get(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t       u32 *level, bool poll)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom = pi->dom_info + domain;",
                "static int scmi_perf_level_get(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t       u32 *level, bool poll)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom;\n"
                "\n"
                "\tif (!pi || !level || domain >= pi->num_domains)\n"
                "\t\treturn -EINVAL;\n"
                "\tdom = pi->dom_info + domain;",
            ),
            (
                "\tu64 phys_addr;\n"
                "\tu8 size;\n"
                "\tvoid __iomem *addr;",
                "\tu64 phys_addr;\n"
                "\tu32 size;\n"
                "\tvoid __iomem *addr;",
            ),
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (ret)\n"
                "\t\tgoto err_xfer;\n"
                "\n"
                "\tresp = t->rx.buf;",
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (ret || t->rx.len < sizeof(*resp))\n"
                "\t\tgoto err_xfer;\n"
                "\n"
                "\tresp = t->rx.buf;",
            ),
            (
                "\t\taddr = devm_ioremap(handle->dev, phys_addr, size);\n"
                "\t\tif (!addr)\n"
                "\t\t\tgoto err_xfer;",
                "\t\taddr = devm_ioremap(handle->dev, phys_addr, size);\n"
                "\t\tif (!addr) {\n"
                "\t\t\tdevm_kfree(handle->dev, db);\n"
                "\t\t\tgoto err_xfer;\n"
                "\t\t}",
            ),
            (
                "static int scmi_dev_domain_id(struct device *dev)\n"
                "{\n"
                "\tstruct of_phandle_args clkspec;\n"
                "\n"
                "\tif (of_parse_phandle_with_args(dev->of_node, \"clocks\", \"#clock-cells\",\n"
                "\t\t\t\t       0, &clkspec))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn clkspec.args[0];\n"
                "}",
                "static int scmi_dev_domain_id(struct device *dev)\n"
                "{\n"
                "\tstruct of_phandle_args clkspec;\n"
                "\n"
                "\tif (of_parse_phandle_with_args(dev->of_node, \"clocks\", \"#clock-cells\",\n"
                "\t\t\t\t       0, &clkspec))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tof_node_put(clkspec.np);\n"
                "\tif (clkspec.args_count < 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn clkspec.args[0];\n"
                "}",
            ),
            (
                "\tdomain = scmi_dev_domain_id(dev);\n"
                "\tif (domain < 0)\n"
                "\t\treturn domain;\n"
                "\n"
                "\tdom = pi->dom_info + domain;",
                "\tdomain = scmi_dev_domain_id(dev);\n"
                "\tif (domain < 0)\n"
                "\t\treturn domain;\n"
                "\n"
                "\tif (!pi || domain >= pi->num_domains)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdom = pi->dom_info + domain;",
            ),
            (
                "\tif (domain < 0)\n"
                "\t\treturn domain;\n"
                "\n"
                "\tdom = pi->dom_info + domain;\n"
                "\t/* uS to nS */\n"
                "\treturn dom->opp[dom->opp_count - 1].trans_latency_us * 1000;",
                "\tif (domain < 0)\n"
                "\t\treturn domain;\n"
                "\n"
                "\tif (!pi || domain >= pi->num_domains)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tdom = pi->dom_info + domain;\n"
                "\tif (!dom->opp_count)\n"
                "\t\treturn 0;\n"
                "\t/* uS to nS */\n"
                "\treturn dom->opp[dom->opp_count - 1].trans_latency_us * 1000;",
            ),
            (
                "static int scmi_dvfs_freq_set(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t      unsigned long freq, bool poll)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom = pi->dom_info + domain;\n"
                "\n"
                "\treturn scmi_perf_level_set(handle, domain, freq / dom->mult_factor,\n"
                "\t\t\t\t   poll);\n"
                "}\n"
                "\n"
                "static int scmi_dvfs_freq_get(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t      unsigned long *freq, bool poll)\n"
                "{\n"
                "\tint ret;\n"
                "\tu32 level;\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom = pi->dom_info + domain;\n"
                "\n"
                "\tret = scmi_perf_level_get(handle, domain, &level, poll);\n"
                "\tif (!ret)\n"
                "\t\t*freq = level * dom->mult_factor;\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int scmi_dvfs_est_power_get(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t\t   unsigned long *freq, unsigned long *power)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom;\n"
                "\tunsigned long opp_freq;\n"
                "\tint idx, ret = -EINVAL;\n"
                "\tstruct scmi_opp *opp;\n"
                "\n"
                "\tdom = pi->dom_info + domain;\n"
                "\tif (!dom)\n"
                "\t\treturn -EIO;",
                "static int scmi_dvfs_freq_set(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t      unsigned long freq, bool poll)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom;\n"
                "\n"
                "\tif (!pi || domain >= pi->num_domains)\n"
                "\t\treturn -EINVAL;\n"
                "\tdom = pi->dom_info + domain;\n"
                "\tif (!dom->mult_factor)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn scmi_perf_level_set(handle, domain, freq / dom->mult_factor,\n"
                "\t\t\t\t   poll);\n"
                "}\n"
                "\n"
                "static int scmi_dvfs_freq_get(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t      unsigned long *freq, bool poll)\n"
                "{\n"
                "\tint ret;\n"
                "\tu32 level;\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom;\n"
                "\n"
                "\tif (!pi || !freq || domain >= pi->num_domains)\n"
                "\t\treturn -EINVAL;\n"
                "\tdom = pi->dom_info + domain;\n"
                "\n"
                "\tret = scmi_perf_level_get(handle, domain, &level, poll);\n"
                "\tif (!ret)\n"
                "\t\t*freq = level * dom->mult_factor;\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int scmi_dvfs_est_power_get(const struct scmi_handle *handle, u32 domain,\n"
                "\t\t\t\t   unsigned long *freq, unsigned long *power)\n"
                "{\n"
                "\tstruct scmi_perf_info *pi = handle->perf_priv;\n"
                "\tstruct perf_dom_info *dom;\n"
                "\tunsigned long opp_freq;\n"
                "\tint idx, ret = -EINVAL;\n"
                "\tstruct scmi_opp *opp;\n"
                "\n"
                "\tif (!pi || !freq || !power || domain >= pi->num_domains)\n"
                "\t\treturn -EINVAL;\n"
                "\tdom = pi->dom_info + domain;",
            ),
            (
                "static int scmi_perf_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tint domain;\n"
                "\tu32 version;\n"
                "\tstruct scmi_perf_info *pinfo;\n"
                "\n"
                "\tscmi_version_get(handle, SCMI_PROTOCOL_PERF, &version);\n"
                "\n"
                "\tdev_dbg(handle->dev, \"Performance Version %d.%d\\n\",\n"
                "\t\tPROTOCOL_REV_MAJOR(version), PROTOCOL_REV_MINOR(version));\n"
                "\n"
                "\tpinfo = devm_kzalloc(handle->dev, sizeof(*pinfo), GFP_KERNEL);\n"
                "\tif (!pinfo)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tscmi_perf_attributes_get(handle, pinfo);",
                "static int scmi_perf_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tint domain, ret;\n"
                "\tu32 version = 0;\n"
                "\tstruct scmi_perf_info *pinfo;\n"
                "\n"
                "\tscmi_version_get(handle, SCMI_PROTOCOL_PERF, &version);\n"
                "\n"
                "\tdev_dbg(handle->dev, \"Performance Version %d.%d\\n\",\n"
                "\t\tPROTOCOL_REV_MAJOR(version), PROTOCOL_REV_MINOR(version));\n"
                "\n"
                "\tpinfo = devm_kzalloc(handle->dev, sizeof(*pinfo), GFP_KERNEL);\n"
                "\tif (!pinfo)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tret = scmi_perf_attributes_get(handle, pinfo);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/firmware/arm_scmi/plh_vendor.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/arm_scmi/plh_vendor.c",
        "/* COS17_R11_W3_SCMI_PLH_FIX */",
        "arm_scmi/plh_vendor.c NULL/zero init_args, shift UB, init version",
        [
            (
                "\tif (init_len % 2)\n"
                "\t\talign_init_len += 1; /* align in multiple of u32 */",
                "\tif (!p_init_args || !init_len) /* COS17_R11_W3_SCMI_PLH_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (init_len % 2)\n"
                "\t\talign_init_len += 1; /* align in multiple of u32 */",
            ),
            (
                "\t\tmsg_val |= ((*p_init_args++) << 16);",
                "\t\tmsg_val |= ((uint32_t)(*p_init_args++) << 16);",
            ),
            (
                "static int scmi_plh_vendor_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tu32 version;",
                "static int scmi_plh_vendor_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tu32 version = 0;",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/firmware/arm_scmi/power.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/arm_scmi/power.c",
        "/* COS17_R11_W3_SCMI_POWER_FIX */",
        "arm_scmi/power.c rx.len bounds, name NUL, state NULL, name_get bounds, init checks",
        [
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tpi->num_domains = le16_to_cpu(attr->num_domains);\n"
                "\t\tpi->stats_addr = le32_to_cpu(attr->stats_addr_low) |\n"
                "\t\t\t\t(u64)le32_to_cpu(attr->stats_addr_high) << 32;\n"
                "\t\tpi->stats_size = le32_to_cpu(attr->stats_size);\n"
                "\t}",
                "\tret = scmi_do_xfer(handle, t); /* COS17_R11_W3_SCMI_POWER_FIX */\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(*attr)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t} else {\n"
                "\t\t\tpi->num_domains = le16_to_cpu(attr->num_domains);\n"
                "\t\t\tpi->stats_addr = le32_to_cpu(attr->stats_addr_low) |\n"
                "\t\t\t\t\t(u64)le32_to_cpu(attr->stats_addr_high) << 32;\n"
                "\t\t\tpi->stats_size = le32_to_cpu(attr->stats_size);\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tu32 flags = le32_to_cpu(attr->flags);\n"
                "\n"
                "\t\tdom_info->state_set_notify = SUPPORTS_STATE_SET_NOTIFY(flags);\n"
                "\t\tdom_info->state_set_async = SUPPORTS_STATE_SET_ASYNC(flags);\n"
                "\t\tdom_info->state_set_sync = SUPPORTS_STATE_SET_SYNC(flags);\n"
                "\t\tstrlcpy(dom_info->name, attr->name, SCMI_MAX_STR_SIZE);\n"
                "\t}",
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret && t->rx.len >= offsetof(struct scmi_msg_resp_power_domain_attributes, name)) {\n"
                "\t\tu32 flags = le32_to_cpu(attr->flags);\n"
                "\t\tsize_t name_len = min_t(size_t,\n"
                "\t\t\tt->rx.len - offsetof(struct scmi_msg_resp_power_domain_attributes, name),\n"
                "\t\t\tSCMI_MAX_STR_SIZE - 1);\n"
                "\n"
                "\t\tdom_info->state_set_notify = SUPPORTS_STATE_SET_NOTIFY(flags);\n"
                "\t\tdom_info->state_set_async = SUPPORTS_STATE_SET_ASYNC(flags);\n"
                "\t\tdom_info->state_set_sync = SUPPORTS_STATE_SET_SYNC(flags);\n"
                "\t\tmemcpy(dom_info->name, attr->name, name_len);\n"
                "\t\tdom_info->name[name_len] = '\\0';\n"
                "\t} else if (!ret) {\n"
                "\t\tret = -EPROTO;\n"
                "\t}",
            ),
            (
                "\tret = scmi_xfer_get_init(handle, POWER_STATE_GET, SCMI_PROTOCOL_POWER,\n"
                "\t\t\t\t sizeof(u32), sizeof(u32), &t);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tput_unaligned_le32(domain, t->tx.buf);\n"
                "\n"
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret)\n"
                "\t\t*state = get_unaligned_le32(t->rx.buf);",
                "\tif (!state)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = scmi_xfer_get_init(handle, POWER_STATE_GET, SCMI_PROTOCOL_POWER,\n"
                "\t\t\t\t sizeof(u32), sizeof(u32), &t);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tput_unaligned_le32(domain, t->tx.buf);\n"
                "\n"
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(u32))\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\telse\n"
                "\t\t\t*state = get_unaligned_le32(t->rx.buf);\n"
                "\t}",
            ),
            (
                "static char *scmi_power_name_get(const struct scmi_handle *handle, u32 domain)\n"
                "{\n"
                "\tstruct scmi_power_info *pi = handle->power_priv;\n"
                "\tstruct power_dom_info *dom = pi->dom_info + domain;\n"
                "\n"
                "\treturn dom->name;\n"
                "}",
                "static char *scmi_power_name_get(const struct scmi_handle *handle, u32 domain)\n"
                "{\n"
                "\tstruct scmi_power_info *pi = handle->power_priv;\n"
                "\tstruct power_dom_info *dom;\n"
                "\n"
                "\tif (!pi || domain >= pi->num_domains)\n"
                "\t\treturn NULL;\n"
                "\tdom = pi->dom_info + domain;\n"
                "\n"
                "\treturn dom->name;\n"
                "}",
            ),
            (
                "static int scmi_power_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tint domain;\n"
                "\tu32 version;\n"
                "\tstruct scmi_power_info *pinfo;\n"
                "\n"
                "\tscmi_version_get(handle, SCMI_PROTOCOL_POWER, &version);\n"
                "\n"
                "\tdev_dbg(handle->dev, \"Power Version %d.%d\\n\",\n"
                "\t\tPROTOCOL_REV_MAJOR(version), PROTOCOL_REV_MINOR(version));\n"
                "\n"
                "\tpinfo = devm_kzalloc(handle->dev, sizeof(*pinfo), GFP_KERNEL);\n"
                "\tif (!pinfo)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tscmi_power_attributes_get(handle, pinfo);",
                "static int scmi_power_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tint domain, ret;\n"
                "\tu32 version = 0;\n"
                "\tstruct scmi_power_info *pinfo;\n"
                "\n"
                "\tscmi_version_get(handle, SCMI_PROTOCOL_POWER, &version);\n"
                "\n"
                "\tdev_dbg(handle->dev, \"Power Version %d.%d\\n\",\n"
                "\t\tPROTOCOL_REV_MAJOR(version), PROTOCOL_REV_MINOR(version));\n"
                "\n"
                "\tpinfo = devm_kzalloc(handle->dev, sizeof(*pinfo), GFP_KERNEL);\n"
                "\tif (!pinfo)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tret = scmi_power_attributes_get(handle, pinfo);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/firmware/arm_scmi/reset.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/arm_scmi/reset.c",
        "/* COS17_R11_W3_SCMI_RESET_FIX */",
        "arm_scmi/reset.c rx.len bounds, name NUL, domain bounds, init checks",
        [
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tattr = get_unaligned_le32(t->rx.buf);\n"
                "\t\tpi->num_domains = attr & NUM_RESET_DOMAIN_MASK;\n"
                "\t}",
                "\tret = scmi_do_xfer(handle, t); /* COS17_R11_W3_SCMI_RESET_FIX */\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(attr)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t} else {\n"
                "\t\t\tattr = get_unaligned_le32(t->rx.buf);\n"
                "\t\t\tpi->num_domains = attr & NUM_RESET_DOMAIN_MASK;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tu32 attributes = le32_to_cpu(attr->attributes);\n"
                "\n"
                "\t\tdom_info->async_reset = SUPPORTS_ASYNC_RESET(attributes);\n"
                "\t\tdom_info->reset_notify = SUPPORTS_NOTIFY_RESET(attributes);\n"
                "\t\tdom_info->latency_us = le32_to_cpu(attr->latency);\n"
                "\t\tif (dom_info->latency_us == U32_MAX)\n"
                "\t\t\tdom_info->latency_us = 0;\n"
                "\t\tstrlcpy(dom_info->name, attr->name, SCMI_MAX_STR_SIZE);\n"
                "\t}",
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret && t->rx.len >= offsetof(struct scmi_msg_resp_reset_domain_attributes, name)) {\n"
                "\t\tu32 attributes = le32_to_cpu(attr->attributes);\n"
                "\t\tsize_t name_len = min_t(size_t,\n"
                "\t\t\tt->rx.len - offsetof(struct scmi_msg_resp_reset_domain_attributes, name),\n"
                "\t\t\tSCMI_MAX_STR_SIZE - 1);\n"
                "\n"
                "\t\tdom_info->async_reset = SUPPORTS_ASYNC_RESET(attributes);\n"
                "\t\tdom_info->reset_notify = SUPPORTS_NOTIFY_RESET(attributes);\n"
                "\t\tdom_info->latency_us = le32_to_cpu(attr->latency);\n"
                "\t\tif (dom_info->latency_us == U32_MAX)\n"
                "\t\t\tdom_info->latency_us = 0;\n"
                "\t\tmemcpy(dom_info->name, attr->name, name_len);\n"
                "\t\tdom_info->name[name_len] = '\\0';\n"
                "\t} else if (!ret) {\n"
                "\t\tret = -EPROTO;\n"
                "\t}",
            ),
            (
                "static char *scmi_reset_name_get(const struct scmi_handle *handle, u32 domain)\n"
                "{\n"
                "\tstruct scmi_reset_info *pi = handle->reset_priv;\n"
                "\tstruct reset_dom_info *dom = pi->dom_info + domain;\n"
                "\n"
                "\treturn dom->name;\n"
                "}\n"
                "\n"
                "static int scmi_reset_latency_get(const struct scmi_handle *handle, u32 domain)\n"
                "{\n"
                "\tstruct scmi_reset_info *pi = handle->reset_priv;\n"
                "\tstruct reset_dom_info *dom = pi->dom_info + domain;\n"
                "\n"
                "\treturn dom->latency_us;\n"
                "}",
                "static char *scmi_reset_name_get(const struct scmi_handle *handle, u32 domain)\n"
                "{\n"
                "\tstruct scmi_reset_info *pi = handle->reset_priv;\n"
                "\tstruct reset_dom_info *dom;\n"
                "\n"
                "\tif (!pi || domain >= pi->num_domains)\n"
                "\t\treturn NULL;\n"
                "\tdom = pi->dom_info + domain;\n"
                "\n"
                "\treturn dom->name;\n"
                "}\n"
                "\n"
                "static int scmi_reset_latency_get(const struct scmi_handle *handle, u32 domain)\n"
                "{\n"
                "\tstruct scmi_reset_info *pi = handle->reset_priv;\n"
                "\tstruct reset_dom_info *dom;\n"
                "\n"
                "\tif (!pi || domain >= pi->num_domains)\n"
                "\t\treturn -EINVAL;\n"
                "\tdom = pi->dom_info + domain;\n"
                "\n"
                "\treturn dom->latency_us;\n"
                "}",
            ),
            (
                "static int scmi_reset_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tint domain;\n"
                "\tu32 version;\n"
                "\tstruct scmi_reset_info *pinfo;\n"
                "\n"
                "\tscmi_version_get(handle, SCMI_PROTOCOL_RESET, &version);\n"
                "\n"
                "\tdev_dbg(handle->dev, \"Reset Version %d.%d\\n\",\n"
                "\t\tPROTOCOL_REV_MAJOR(version), PROTOCOL_REV_MINOR(version));\n"
                "\n"
                "\tpinfo = devm_kzalloc(handle->dev, sizeof(*pinfo), GFP_KERNEL);\n"
                "\tif (!pinfo)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tscmi_reset_attributes_get(handle, pinfo);",
                "static int scmi_reset_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tint domain, ret;\n"
                "\tu32 version = 0;\n"
                "\tstruct scmi_reset_info *pinfo;\n"
                "\n"
                "\tscmi_version_get(handle, SCMI_PROTOCOL_RESET, &version);\n"
                "\n"
                "\tdev_dbg(handle->dev, \"Reset Version %d.%d\\n\",\n"
                "\t\tPROTOCOL_REV_MAJOR(version), PROTOCOL_REV_MINOR(version));\n"
                "\n"
                "\tpinfo = devm_kzalloc(handle->dev, sizeof(*pinfo), GFP_KERNEL);\n"
                "\tif (!pinfo)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tret = scmi_reset_attributes_get(handle, pinfo);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/firmware/arm_scmi/sensors.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/firmware/arm_scmi/sensors.c",
        "/* COS17_R11_W3_SCMI_SENSORS_FIX */",
        "arm_scmi/sensors.c rx.len/desc OOB, name overread, reading_get/info_get bounds, init checks",
        [
            (
                "\tret = scmi_do_xfer(handle, t);\n"
                "\tif (!ret) {\n"
                "\t\tsi->num_sensors = le16_to_cpu(attr->num_sensors);\n"
                "\t\tsi->max_requests = attr->max_requests;\n"
                "\t\tsi->reg_addr = le32_to_cpu(attr->reg_addr_low) |\n"
                "\t\t\t\t(u64)le32_to_cpu(attr->reg_addr_high) << 32;\n"
                "\t\tsi->reg_size = le32_to_cpu(attr->reg_size);\n"
                "\t}",
                "\tret = scmi_do_xfer(handle, t); /* COS17_R11_W3_SCMI_SENSORS_FIX */\n"
                "\tif (!ret) {\n"
                "\t\tif (t->rx.len < sizeof(*attr)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t} else {\n"
                "\t\t\tsi->num_sensors = le16_to_cpu(attr->num_sensors);\n"
                "\t\t\tsi->max_requests = attr->max_requests;\n"
                "\t\t\tsi->reg_addr = le32_to_cpu(attr->reg_addr_low) |\n"
                "\t\t\t\t\t(u64)le32_to_cpu(attr->reg_addr_high) << 32;\n"
                "\t\t\tsi->reg_size = le32_to_cpu(attr->reg_size);\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\tif (ret)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tnum_returned = le16_to_cpu(buf->num_returned);\n"
                "\t\tnum_remaining = le16_to_cpu(buf->num_remaining);\n"
                "\n"
                "\t\tif (desc_index + num_returned > si->num_sensors) {",
                "\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\tif (ret)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (t->rx.len < sizeof(*buf)) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tnum_returned = le16_to_cpu(buf->num_returned);\n"
                "\t\tnum_remaining = le16_to_cpu(buf->num_remaining);\n"
                "\n"
                "\t\tif (num_returned > (t->rx.len - sizeof(*buf)) / sizeof(buf->desc[0])) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (desc_index + num_returned > si->num_sensors) {",
            ),
            (
                "\t\t\tstrlcpy(s->name, buf->desc[cnt].name, SCMI_MAX_STR_SIZE);",
                "\t\t\tmemcpy(s->name, buf->desc[cnt].name, SCMI_MAX_STR_SIZE - 1);\n"
                "\t\t\ts->name[SCMI_MAX_STR_SIZE - 1] = '\\0';",
            ),
            (
                "\tstruct sensors_info *si = handle->sensor_priv;\n"
                "\tstruct scmi_sensor_info *s = si->sensors + sensor_id;\n"
                "\n"
                "\tret = scmi_xfer_get_init(handle, SENSOR_READING_GET,",
                "\tstruct sensors_info *si = handle->sensor_priv;\n"
                "\tstruct scmi_sensor_info *s;\n"
                "\n"
                "\tif (!si || !value || sensor_id >= si->num_sensors)\n"
                "\t\treturn -EINVAL;\n"
                "\ts = si->sensors + sensor_id;\n"
                "\n"
                "\tret = scmi_xfer_get_init(handle, SENSOR_READING_GET,",
            ),
            (
                "\tif (s->async) {\n"
                "\t\tsensor->flags = cpu_to_le32(SENSOR_READ_ASYNC);\n"
                "\t\tret = scmi_do_xfer_with_response(handle, t);\n"
                "\t\tif (!ret)\n"
                "\t\t\t*value = get_unaligned_le64((void *)\n"
                "\t\t\t\t\t\t    ((__le32 *)t->rx.buf + 1));\n"
                "\t} else {\n"
                "\t\tsensor->flags = cpu_to_le32(0);\n"
                "\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\tif (!ret)\n"
                "\t\t\t*value = get_unaligned_le64(t->rx.buf);\n"
                "\t}",
                "\tif (s->async) {\n"
                "\t\tsensor->flags = cpu_to_le32(SENSOR_READ_ASYNC);\n"
                "\t\tret = scmi_do_xfer_with_response(handle, t);\n"
                "\t\tif (!ret) {\n"
                "\t\t\tif (t->rx.len < sizeof(__le32) + sizeof(u64))\n"
                "\t\t\t\tret = -EPROTO;\n"
                "\t\t\telse\n"
                "\t\t\t\t*value = get_unaligned_le64((void *)\n"
                "\t\t\t\t\t\t\t    ((__le32 *)t->rx.buf + 1));\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tsensor->flags = cpu_to_le32(0);\n"
                "\t\tret = scmi_do_xfer(handle, t);\n"
                "\t\tif (!ret) {\n"
                "\t\t\tif (t->rx.len < sizeof(u64))\n"
                "\t\t\t\tret = -EPROTO;\n"
                "\t\t\telse\n"
                "\t\t\t\t*value = get_unaligned_le64(t->rx.buf);\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "static const struct scmi_sensor_info *\n"
                "scmi_sensor_info_get(const struct scmi_handle *handle, u32 sensor_id)\n"
                "{\n"
                "\tstruct sensors_info *si = handle->sensor_priv;\n"
                "\n"
                "\treturn si->sensors + sensor_id;\n"
                "}",
                "static const struct scmi_sensor_info *\n"
                "scmi_sensor_info_get(const struct scmi_handle *handle, u32 sensor_id)\n"
                "{\n"
                "\tstruct sensors_info *si = handle->sensor_priv;\n"
                "\n"
                "\tif (!si || sensor_id >= si->num_sensors)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\treturn si->sensors + sensor_id;\n"
                "}",
            ),
            (
                "static int scmi_sensors_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tu32 version;\n"
                "\tstruct sensors_info *sinfo;\n"
                "\n"
                "\tscmi_version_get(handle, SCMI_PROTOCOL_SENSOR, &version);\n"
                "\n"
                "\tdev_dbg(handle->dev, \"Sensor Version %d.%d\\n\",\n"
                "\t\tPROTOCOL_REV_MAJOR(version), PROTOCOL_REV_MINOR(version));\n"
                "\n"
                "\tsinfo = devm_kzalloc(handle->dev, sizeof(*sinfo), GFP_KERNEL);\n"
                "\tif (!sinfo)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tscmi_sensor_attributes_get(handle, sinfo);",
                "static int scmi_sensors_protocol_init(struct scmi_handle *handle)\n"
                "{\n"
                "\tint ret;\n"
                "\tu32 version = 0;\n"
                "\tstruct sensors_info *sinfo;\n"
                "\n"
                "\tscmi_version_get(handle, SCMI_PROTOCOL_SENSOR, &version);\n"
                "\n"
                "\tdev_dbg(handle->dev, \"Sensor Version %d.%d\\n\",\n"
                "\t\tPROTOCOL_REV_MAJOR(version), PROTOCOL_REV_MINOR(version));\n"
                "\n"
                "\tsinfo = devm_kzalloc(handle->dev, sizeof(*sinfo), GFP_KERNEL);\n"
                "\tif (!sinfo)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tret = scmi_sensor_attributes_get(handle, sinfo);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 14. net/qrtr/haven.c (existing: COS17_R2_QRTR_HAVEN_FIX, COS17_QRTR_HAVEN_CLEANUP_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/qrtr/haven.c",
        "/* COS17_R11_W3_QRTR_HAVEN_FIX */",
        "qrtr/haven.c FIFO bounds, tx timeout, frag bounds, rm_cb NULL, memset_io, map size, formats",
        [
            (
                "\thead = le32_to_cpu(*pipe->head);\n"
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\n"
                "\tif (head < tail)",
                "\thead = le32_to_cpu(*pipe->head); /* COS17_R11_W3_QRTR_HAVEN_FIX */\n"
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\n"
                "\tif (head >= pipe->length || tail >= pipe->length)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (head < tail)",
            ),
            (
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\ttail += offset;\n"
                "\tif (tail >= pipe->length)\n"
                "\t\ttail -= pipe->length;\n"
                "\n"
                "\tif (WARN_ON_ONCE(tail > pipe->length))\n"
                "\t\treturn;",
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\tif (WARN_ON_ONCE(!pipe->length || tail >= pipe->length ||\n"
                "\t\t\t count > pipe->length || offset > pipe->length))\n"
                "\t\treturn;\n"
                "\ttail = (u32)(((u64)tail + offset) % pipe->length);",
            ),
            (
                "\thead = le32_to_cpu(*pipe->head);\n"
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\n"
                "\tif (tail <= head)",
                "\thead = le32_to_cpu(*pipe->head);\n"
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\n"
                "\tif (head >= pipe->length || tail >= pipe->length)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (tail <= head)",
            ),
            (
                "\thead = le32_to_cpu(*pipe->head);\n"
                "\tif (WARN_ON_ONCE(head > pipe->length))\n"
                "\t\treturn;",
                "\thead = le32_to_cpu(*pipe->head);\n"
                "\tif (WARN_ON_ONCE(head >= pipe->length || count > pipe->length))\n"
                "\t\treturn;",
            ),
            (
                "static void haven_wait_for_tx_avail(struct qrtr_haven_dev *qdev)\n"
                "{\n"
                "\thaven_set_tx_notify(qdev);\n"
                "\twait_event_timeout(qdev->tx_avail_notify,\n"
                "\t\t\t   haven_tx_avail(&qdev->tx_pipe), 10 * HZ);\n"
                "}",
                "static long haven_wait_for_tx_avail(struct qrtr_haven_dev *qdev)\n"
                "{\n"
                "\thaven_set_tx_notify(qdev);\n"
                "\treturn wait_event_timeout(qdev->tx_avail_notify,\n"
                "\t\t\t\t  haven_tx_avail(&qdev->tx_pipe), 10 * HZ);\n"
                "}",
            ),
            (
                "\t\tif (!tx_avail) {\n"
                "\t\t\thaven_wait_for_tx_avail(qdev);\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
                "\t\tif (!tx_avail) {\n"
                "\t\t\tif (!haven_wait_for_tx_avail(qdev)) {\n"
                "\t\t\t\thaven_clr_tx_notify(qdev);\n"
                "\t\t\t\tkfree_skb(skb);\n"
                "\t\t\t\treturn -ETIMEDOUT;\n"
                "\t\t\t}\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
            ),
            (
                "\tu32 hdr[8];\n"
                "\tint rc;",
                "\tu32 hdr[8] = { 0 };\n"
                "\tint rc;",
            ),
            (
                "\trx_avail = haven_rx_avail(&qdev->rx_pipe);\n"
                "\tif (rx_avail + ring->offset > ring->len)\n"
                "\t\trx_avail = ring->len - ring->offset;",
                "\trx_avail = haven_rx_avail(&qdev->rx_pipe);\n"
                "\tif (!rx_avail || ring->len > MAX_PKT_SZ ||\n"
                "\t    ring->offset >= ring->len) {\n"
                "\t\tring->offset = 0;\n"
                "\t\tring->len = 0;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tif (rx_avail > ring->len - ring->offset)\n"
                "\t\trx_avail = ring->len - ring->offset;",
            ),
            (
                "\t\tpr_err(\"%s: hyp_assign_phys failed addr=%x size=%u err=%d\\n\",\n"
                "\t\t       __func__, qdev->res.start, qdev->size, ret);",
                "\t\tpr_err(\"%s: hyp_assign_phys failed addr=%pa size=%zu err=%d\\n\",\n"
                "\t\t       __func__, &qdev->res.start, qdev->size, ret);",
            ),
            (
                "\tvm_status_payload = data;\n"
                "\tif (vm_status_payload->vm_status != HH_RM_VM_STATUS_READY)",
                "\tvm_status_payload = data;\n"
                "\tif (!vm_status_payload ||\n"
                "\t    vm_status_payload->vm_status != HH_RM_VM_STATUS_READY)",
            ),
            (
                "\tif (qdev->master)\n"
                "\t\tmemset(qdev->base, 0, sizeof(*descs) * 10);",
                "\tif (qdev->master)\n"
                "\t\tmemset_io(qdev->base, 0, sizeof(*descs) * 10);",
            ),
            (
                "\tsize = resource_size(&qdev->res);\n"
                "\n"
                "\tqdev->base = devm_ioremap_nocache(dev, qdev->res.start, size);",
                "\tsize = resource_size(&qdev->res);\n"
                "\tif (size < FIFO_1_START + FIFO_SIZE) {\n"
                "\t\tdev_err(dev, \"shared mem too small: %pa\\n\", &size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tqdev->base = devm_ioremap_nocache(dev, qdev->res.start, size);",
            ),
        ],
    )

    # =========================================================================
    # 15. net/qrtr/mhi.c (existing: COS17_QRTR_MHI_QDEV_NULL_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/qrtr/mhi.c",
        "/* COS17_R11_W3_QRTR_MHI_FIX */",
        "qrtr/mhi.c sock_hold UAF race, in_reset check, dl_callback/remove NULL guards",
        [
            (
                "\tif (!qdev || mhi_res->transaction_status)\n"
                "\t\treturn;",
                "\tif (!qdev || !mhi_res || !mhi_res->buf_addr || /* COS17_R11_W3_QRTR_MHI_FIX */\n"
                "\t    mhi_res->transaction_status)\n"
                "\t\treturn;",
            ),
            (
                "\tstruct qrtr_mhi_pkt *pkt;\n"
                "\tint rc;\n"
                "\n"
                "\trc = skb_linearize(skb);",
                "\tstruct qrtr_mhi_pkt *pkt;\n"
                "\tstruct sock *sk;\n"
                "\tint rc;\n"
                "\n"
                "\tif (atomic_read(&qdev->in_reset)) {\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn -ECONNRESET;\n"
                "\t}\n"
                "\n"
                "\trc = skb_linearize(skb);",
            ),
            (
                "\tspin_lock_bh(&qdev->ul_lock);\n"
                "\tlist_add_tail(&pkt->node, &qdev->ul_pkts);\n"
                "\trc = mhi_queue_transfer(qdev->mhi_dev, DMA_TO_DEVICE, skb, skb->len,\n"
                "\t\t\t\tMHI_EOT);\n"
                "\tif (rc) {\n"
                "\t\tlist_del(&pkt->node);\n"
                "\t\tkfree_skb(skb);\n"
                "\t\tkfree(pkt);\n"
                "\t\tspin_unlock_bh(&qdev->ul_lock);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tspin_unlock_bh(&qdev->ul_lock);\n"
                "\tif (skb->sk)\n"
                "\t\tsock_hold(skb->sk);",
                "\tsk = skb->sk;\n"
                "\tif (sk)\n"
                "\t\tsock_hold(sk);\n"
                "\n"
                "\tspin_lock_bh(&qdev->ul_lock);\n"
                "\tlist_add_tail(&pkt->node, &qdev->ul_pkts);\n"
                "\trc = mhi_queue_transfer(qdev->mhi_dev, DMA_TO_DEVICE, skb, skb->len,\n"
                "\t\t\t\tMHI_EOT);\n"
                "\tif (rc) {\n"
                "\t\tlist_del(&pkt->node);\n"
                "\t\tspin_unlock_bh(&qdev->ul_lock);\n"
                "\t\tkfree_skb(skb);\n"
                "\t\tif (sk)\n"
                "\t\t\tsock_put(sk);\n"
                "\t\tkfree(pkt);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tspin_unlock_bh(&qdev->ul_lock);",
            ),
            (
                "\tstruct qrtr_mhi_dev *qdev = dev_get_drvdata(&mhi_dev->dev);\n"
                "\n"
                "\tqrtr_endpoint_unregister(&qdev->ep);",
                "\tstruct qrtr_mhi_dev *qdev = dev_get_drvdata(&mhi_dev->dev);\n"
                "\n"
                "\tif (!qdev)\n"
                "\t\treturn;\n"
                "\tqrtr_endpoint_unregister(&qdev->ep);",
            ),
        ],
    )

    # =========================================================================
    # 16. net/qrtr/ns.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/qrtr/ns.c",
        "/* COS17_R11_W3_QRTR_NS_FIX */",
        "qrtr/ns.c RCU UAF in qrtr_get_service_id, xa_store leak, msglen bounds, init/remove NULL guards",
        [
            (
                "#include <linux/xarray.h>",
                "#include <linux/rcupdate.h> /* COS17_R11_W3_QRTR_NS_FIX */\n"
                "#include <linux/xarray.h>",
            ),
            (
                "\tstruct list_head qli;\n"
                "};\n"
                "\n"
                "struct qrtr_node {",
                "\tstruct list_head qli;\n"
                "\tstruct rcu_head rcu;\n"
                "};\n"
                "\n"
                "struct qrtr_node {",
            ),
            (
                "\txa_store(&nodes, node_id, node, GFP_KERNEL);\n"
                "\n"
                "\treturn node;",
                "\tif (xa_err(xa_store(&nodes, node_id, node, GFP_KERNEL))) {\n"
                "\t\tkfree(node);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\treturn node;",
            ),
            (
                "unsigned int qrtr_get_service_id(unsigned int node_id, unsigned int port_id)\n"
                "{\n"
                "\tstruct qrtr_server *srv;\n"
                "\tstruct qrtr_node *node;\n"
                "\tunsigned long index;\n"
                "\n"
                "\tnode = xa_load(&nodes, node_id);\n"
                "\tif (!node)\n"
                "\t\treturn 0;\n"
                "\n"
                "\txa_for_each(&node->servers, index, srv) {\n"
                "\t\tif (srv->node == node_id && srv->port == port_id)\n"
                "\t\t\treturn srv->service;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "unsigned int qrtr_get_service_id(unsigned int node_id, unsigned int port_id)\n"
                "{\n"
                "\tstruct qrtr_server *srv;\n"
                "\tstruct qrtr_node *node;\n"
                "\tunsigned long index;\n"
                "\tunsigned int svc_id = 0;\n"
                "\n"
                "\trcu_read_lock();\n"
                "\tnode = xa_load(&nodes, node_id);\n"
                "\tif (!node) {\n"
                "\t\trcu_read_unlock();\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\txa_for_each(&node->servers, index, srv) {\n"
                "\t\tif (srv->node == node_id && srv->port == port_id) {\n"
                "\t\t\tsvc_id = srv->service;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\trcu_read_unlock();\n"
                "\n"
                "\treturn svc_id;\n"
                "}",
            ),
            (
                "\t\t} else {\n"
                "\t\t\tkfree(old);\n"
                "\t\t}",
                "\t\t} else {\n"
                "\t\t\tkfree_rcu(old, rcu);\n"
                "\t\t}",
            ),
            (
                "\t\tlookup_notify(&lookup->sq, srv, false);\n"
                "\t}\n"
                "\n"
                "\tkfree(srv);",
                "\t\tlookup_notify(&lookup->sq, srv, false);\n"
                "\t}\n"
                "\n"
                "\tkfree_rcu(srv, rcu);",
            ),
            (
                "\tfor (;;) {\n"
                "\t\tiv.iov_base = recv_buf;\n"
                "\t\tiv.iov_len = recv_buf_size;\n"
                "\n"
                "\t\tmsglen = kernel_recvmsg(qrtr_ns.sock, &msg, &iv, 1,\n"
                "\t\t\t\t\tiv.iov_len, MSG_DONTWAIT);\n"
                "\n"
                "\t\tif (msglen == -EAGAIN)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (msglen < 0) {\n"
                "\t\t\tpr_err(\"error receiving packet: %zd\\n\", msglen);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tpkt = recv_buf;\n"
                "\t\tcmd = le32_to_cpu(pkt->cmd);\n"
                "\t\tif (cmd < ARRAY_SIZE(qrtr_ctrl_pkt_strings) &&\n"
                "\t\t    qrtr_ctrl_pkt_strings[cmd])\n"
                "\t\t\ttrace_qrtr_ns_message(qrtr_ctrl_pkt_strings[cmd],\n"
                "\t\t\t\t\t      sq.sq_node, sq.sq_port);\n"
                "\n"
                "\t\tns_log_msg(pkt, &sq);\n"
                "\n"
                "\t\tret = 0;\n"
                "\t\tswitch (cmd) {\n"
                "\t\tcase QRTR_TYPE_HELLO:\n"
                "\t\t\tret = ctrl_cmd_hello(&sq);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_BYE:\n"
                "\t\t\tret = ctrl_cmd_bye(&sq);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_DEL_CLIENT:\n"
                "\t\t\tret = ctrl_cmd_del_client(&sq,\n"
                "\t\t\t\t\tle32_to_cpu(pkt->client.node),\n"
                "\t\t\t\t\tle32_to_cpu(pkt->client.port));\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_NEW_SERVER:\n"
                "\t\t\tret = ctrl_cmd_new_server(&sq,\n"
                "\t\t\t\t\tle32_to_cpu(pkt->server.service),\n"
                "\t\t\t\t\tle32_to_cpu(pkt->server.instance),\n"
                "\t\t\t\t\tle32_to_cpu(pkt->server.node),\n"
                "\t\t\t\t\tle32_to_cpu(pkt->server.port));\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_DEL_SERVER:\n"
                "\t\t\tret = ctrl_cmd_del_server(&sq,\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.service),\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.instance),\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.node),\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.port));\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_EXIT:\n"
                "\t\tcase QRTR_TYPE_PING:\n"
                "\t\tcase QRTR_TYPE_RESUME_TX:\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_NEW_LOOKUP:\n"
                "\t\t\tret = ctrl_cmd_new_lookup(&sq,\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.service),\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.instance));\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_DEL_LOOKUP:\n"
                "\t\t\tctrl_cmd_del_lookup(&sq,\n"
                "\t\t\t\t    le32_to_cpu(pkt->server.service),\n"
                "\t\t\t\t    le32_to_cpu(pkt->server.instance));\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tpr_err(\"failed while handling packet from %d:%d\",\n"
                "\t\t\t       sq.sq_node, sq.sq_port);",
                "\tfor (;;) {\n"
                "\t\tmsg.msg_namelen = sizeof(sq);\n"
                "\t\tiv.iov_base = recv_buf;\n"
                "\t\tiv.iov_len = recv_buf_size;\n"
                "\n"
                "\t\tmsglen = kernel_recvmsg(qrtr_ns.sock, &msg, &iv, 1,\n"
                "\t\t\t\t\tiv.iov_len, MSG_DONTWAIT);\n"
                "\n"
                "\t\tif (msglen == -EAGAIN)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (msglen < 0) {\n"
                "\t\t\tpr_err(\"error receiving packet: %zd\\n\", msglen);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (msglen < (ssize_t)sizeof(pkt->cmd)) {\n"
                "\t\t\tpr_err_ratelimited(\"short packet: %zd\\n\", msglen);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tpkt = recv_buf;\n"
                "\t\tcmd = le32_to_cpu(pkt->cmd);\n"
                "\n"
                "\t\tif ((cmd == QRTR_TYPE_DEL_CLIENT &&\n"
                "\t\t     msglen < (ssize_t)(offsetof(struct qrtr_ctrl_pkt, client.port) +\n"
                "\t\t\t\t\tsizeof(pkt->client.port))) ||\n"
                "\t\t    ((cmd == QRTR_TYPE_NEW_SERVER || cmd == QRTR_TYPE_DEL_SERVER) &&\n"
                "\t\t     msglen < (ssize_t)sizeof(*pkt)) ||\n"
                "\t\t    ((cmd == QRTR_TYPE_NEW_LOOKUP || cmd == QRTR_TYPE_DEL_LOOKUP) &&\n"
                "\t\t     msglen < (ssize_t)(offsetof(struct qrtr_ctrl_pkt, server.instance) +\n"
                "\t\t\t\t\tsizeof(pkt->server.instance)))) {\n"
                "\t\t\tpr_err_ratelimited(\"truncated ctrl cmd 0x%x len %zd\\n\",\n"
                "\t\t\t\t\t   cmd, msglen);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (cmd < ARRAY_SIZE(qrtr_ctrl_pkt_strings) &&\n"
                "\t\t    qrtr_ctrl_pkt_strings[cmd])\n"
                "\t\t\ttrace_qrtr_ns_message(qrtr_ctrl_pkt_strings[cmd],\n"
                "\t\t\t\t\t      sq.sq_node, sq.sq_port);\n"
                "\n"
                "\t\tns_log_msg(pkt, &sq);\n"
                "\n"
                "\t\tret = 0;\n"
                "\t\tswitch (cmd) {\n"
                "\t\tcase QRTR_TYPE_HELLO:\n"
                "\t\t\tret = ctrl_cmd_hello(&sq);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_BYE:\n"
                "\t\t\tret = ctrl_cmd_bye(&sq);\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_DEL_CLIENT:\n"
                "\t\t\tret = ctrl_cmd_del_client(&sq,\n"
                "\t\t\t\t\tle32_to_cpu(pkt->client.node),\n"
                "\t\t\t\t\tle32_to_cpu(pkt->client.port));\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_NEW_SERVER:\n"
                "\t\t\tret = ctrl_cmd_new_server(&sq,\n"
                "\t\t\t\t\tle32_to_cpu(pkt->server.service),\n"
                "\t\t\t\t\tle32_to_cpu(pkt->server.instance),\n"
                "\t\t\t\t\tle32_to_cpu(pkt->server.node),\n"
                "\t\t\t\t\tle32_to_cpu(pkt->server.port));\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_DEL_SERVER:\n"
                "\t\t\tret = ctrl_cmd_del_server(&sq,\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.service),\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.instance),\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.node),\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.port));\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_EXIT:\n"
                "\t\tcase QRTR_TYPE_PING:\n"
                "\t\tcase QRTR_TYPE_RESUME_TX:\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_NEW_LOOKUP:\n"
                "\t\t\tret = ctrl_cmd_new_lookup(&sq,\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.service),\n"
                "\t\t\t\t\t le32_to_cpu(pkt->server.instance));\n"
                "\t\t\tbreak;\n"
                "\t\tcase QRTR_TYPE_DEL_LOOKUP:\n"
                "\t\t\tctrl_cmd_del_lookup(&sq,\n"
                "\t\t\t\t    le32_to_cpu(pkt->server.service),\n"
                "\t\t\t\t    le32_to_cpu(pkt->server.instance));\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tpr_err(\"failed while handling packet from %u:%u\\n\",\n"
                "\t\t\t       sq.sq_node, sq.sq_port);",
            ),
            (
                "\tif (IS_ERR(qrtr_ns.task)) {\n"
                "\t\tpr_err(\"failed to spawn worker thread %ld\\n\",\n"
                "\t\t       PTR_ERR(qrtr_ns.task));\n"
                "\t\tgoto err_sock;\n"
                "\t}",
                "\tif (IS_ERR(qrtr_ns.task)) {\n"
                "\t\tpr_err(\"failed to spawn worker thread %ld\\n\",\n"
                "\t\t       PTR_ERR(qrtr_ns.task));\n"
                "\t\tqrtr_ns.task = NULL;\n"
                "\t\tgoto err_sock;\n"
                "\t}",
            ),
            (
                "err_wq:\n"
                "\tkthread_stop(qrtr_ns.task);\n"
                "err_sock:\n"
                "\tsock_release(qrtr_ns.sock);\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(qrtr_ns_init);\n"
                "\n"
                "void qrtr_ns_remove(void)\n"
                "{\n"
                "\tkthread_flush_worker(&qrtr_ns.kworker);\n"
                "\tkthread_stop(qrtr_ns.task);\n"
                "\tsock_release(qrtr_ns.sock);\n"
                "}",
                "err_wq:\n"
                "\tkthread_stop(qrtr_ns.task);\n"
                "\tqrtr_ns.task = NULL;\n"
                "err_sock:\n"
                "\tsock_release(qrtr_ns.sock);\n"
                "\tqrtr_ns.sock = NULL;\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(qrtr_ns_init);\n"
                "\n"
                "void qrtr_ns_remove(void)\n"
                "{\n"
                "\tif (qrtr_ns.task) {\n"
                "\t\tkthread_flush_worker(&qrtr_ns.kworker);\n"
                "\t\tkthread_stop(qrtr_ns.task);\n"
                "\t\tqrtr_ns.task = NULL;\n"
                "\t}\n"
                "\tif (qrtr_ns.sock) {\n"
                "\t\tsock_release(qrtr_ns.sock);\n"
                "\t\tqrtr_ns.sock = NULL;\n"
                "\t}\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 17. net/qrtr/qrtr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/qrtr/qrtr.c",
        "/* COS17_R11_W3_QRTR_CORE_FIX */",
        "qrtr.c skb/refcount/node leaks, peek overflow, endpoint_post OOB, radix resume, sendmsg/getname",
        [
            (
                "\tskb_copy_bits(skb, 0, &pkt, sizeof(pkt));\n"
                "\tif (le32_to_cpu(pkt.cmd) != QRTR_TYPE_RESUME_TX)\n"
                "\t\treturn;\n"
                "\n"
                "\tsrc.sq_family = AF_QIPCRTR;\n"
                "\tsrc.sq_node = le32_to_cpu(pkt.client.node);\n"
                "\tsrc.sq_port = le32_to_cpu(pkt.client.port);\n"
                "\tkey = (u64)src.sq_node << 32 | src.sq_port;\n"
                "\n"
                "\tmutex_lock(&node->qrtr_tx_lock);\n"
                "\tflow = radix_tree_lookup(&node->qrtr_tx_flow, key);\n"
                "\tif (!flow) {\n"
                "\t\tmutex_unlock(&node->qrtr_tx_lock);\n"
                "\t\treturn;\n"
                "\t}",
                "\tif (skb->len < offsetof(struct qrtr_ctrl_pkt, client.port) + /* COS17_R11_W3_QRTR_CORE_FIX */\n"
                "\t\t       sizeof(pkt.client.port)) {\n"
                "\t\tconsume_skb(skb);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tskb_copy_bits(skb, 0, &pkt, min_t(size_t, skb->len, sizeof(pkt)));\n"
                "\tif (le32_to_cpu(pkt.cmd) != QRTR_TYPE_RESUME_TX) {\n"
                "\t\tconsume_skb(skb);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tsrc.sq_family = AF_QIPCRTR;\n"
                "\tsrc.sq_node = le32_to_cpu(pkt.client.node);\n"
                "\tsrc.sq_port = le32_to_cpu(pkt.client.port);\n"
                "\tkey = (u64)src.sq_node << 32 | src.sq_port;\n"
                "\n"
                "\tmutex_lock(&node->qrtr_tx_lock);\n"
                "\tflow = radix_tree_lookup(&node->qrtr_tx_flow, key);\n"
                "\tif (!flow) {\n"
                "\t\tmutex_unlock(&node->qrtr_tx_lock);\n"
                "\t\tconsume_skb(skb);\n"
                "\t\treturn;\n"
                "\t}",
            ),
            (
                "\t\tif (flow) {\n"
                "\t\t\tINIT_LIST_HEAD(&flow->waiters);\n"
                "\t\t\tradix_tree_insert(&node->qrtr_tx_flow, key, flow);\n"
                "\t\t}",
                "\t\tif (flow) {\n"
                "\t\t\tINIT_LIST_HEAD(&flow->waiters);\n"
                "\t\t\tif (radix_tree_insert(&node->qrtr_tx_flow, key, flow)) {\n"
                "\t\t\t\tkfree(flow);\n"
                "\t\t\t\tflow = NULL;\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "static void qrtr_tx_flow_failed(struct qrtr_node *node, int dest_node,\n"
                "\t\t\t\tint dest_port)\n"
                "{\n"
                "\tunsigned long key = (u64)dest_node << 32 | dest_port;",
                "static void qrtr_tx_flow_failed(struct qrtr_node *node, int dest_node,\n"
                "\t\t\t\tint dest_port)\n"
                "{\n"
                "\tunsigned long key = (u64)(u32)dest_node << 32 | (u32)dest_port;",
            ),
            (
                "\tunsigned int ver;\n"
                "\n"
                "\t/* Version field in v1 is little endian, so this works for both cases */\n"
                "\tver = *(u8 *)data;\n"
                "\n"
                "\tswitch (ver) {\n"
                "\tcase QRTR_PROTO_VER_1:\n"
                "\t\tv1 = data;\n"
                "\t\thdrlen = sizeof(*v1);\n"
                "\t\tsize = le32_to_cpu(v1->size);\n"
                "\t\tbreak;\n"
                "\tcase QRTR_PROTO_VER_2:\n"
                "\t\tv2 = data;\n"
                "\t\thdrlen = sizeof(*v2) + v2->optlen;\n"
                "\t\tsize = le32_to_cpu(v2->size);\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tpr_err(\"qrtr: Invalid version %d\\n\", ver);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn ALIGN(size, 4) + hdrlen;",
                "\tunsigned int ver;\n"
                "\tu64 total;\n"
                "\n"
                "\tif (!data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Version field in v1 is little endian, so this works for both cases */\n"
                "\tver = *(u8 *)data;\n"
                "\n"
                "\tswitch (ver) {\n"
                "\tcase QRTR_PROTO_VER_1:\n"
                "\t\tv1 = data;\n"
                "\t\thdrlen = sizeof(*v1);\n"
                "\t\tsize = le32_to_cpu(v1->size);\n"
                "\t\tbreak;\n"
                "\tcase QRTR_PROTO_VER_2:\n"
                "\t\tv2 = data;\n"
                "\t\thdrlen = sizeof(*v2) + v2->optlen;\n"
                "\t\tsize = le32_to_cpu(v2->size);\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tpr_err(\"qrtr: Invalid version %d\\n\", ver);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\ttotal = ALIGN((u64)size, 4) + hdrlen;\n"
                "\tif (total > INT_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn (int)total;",
            ),
            (
                "int qrtr_endpoint_post(struct qrtr_endpoint *ep, const void *data, size_t len)\n"
                "{\n"
                "\tstruct qrtr_node *node = ep->node;",
                "int qrtr_endpoint_post(struct qrtr_endpoint *ep, const void *data, size_t len)\n"
                "{\n"
                "\tstruct qrtr_node *node;",
            ),
            (
                "\tif (len == 0 || len & 3)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tskb = alloc_skb_with_frags(sizeof(*v1), len, 0, &errcode, GFP_ATOMIC);",
                "\tif (!ep || !ep->node || !data || len == 0 || len & 3)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tnode = ep->node;\n"
                "\tskb = alloc_skb_with_frags(sizeof(*v1), len, 0, &errcode, GFP_ATOMIC);",
            ),
            (
                "\tcase QRTR_PROTO_VER_2:\n"
                "\t\tif (len < sizeof(*v2))\n"
                "\t\t\tgoto err;\n"
                "\t\tv2 = data;\n"
                "\t\thdrlen = sizeof(*v2) + v2->optlen;",
                "\tcase QRTR_PROTO_VER_2:\n"
                "\t\tif (len < sizeof(*v2))\n"
                "\t\t\tgoto err;\n"
                "\t\tv2 = data;\n"
                "\t\thdrlen = sizeof(*v2) + v2->optlen;\n"
                "\t\tif (len < hdrlen)\n"
                "\t\t\tgoto err;",
            ),
            (
                "\tif (cb->type == QRTR_TYPE_NEW_SERVER) {\n"
                "\t\tpkt = (void *)data + hdrlen;\n"
                "\t\tqrtr_node_assign(node, le32_to_cpu(pkt->server.node));\n"
                "\t}",
                "\tif (cb->type == QRTR_TYPE_NEW_SERVER) {\n"
                "\t\tif (size < offsetof(struct qrtr_ctrl_pkt, server.node) +\n"
                "\t\t\t   sizeof(pkt->server.node))\n"
                "\t\t\tgoto err;\n"
                "\t\tpkt = (void *)data + hdrlen;\n"
                "\t\tqrtr_node_assign(node, le32_to_cpu(pkt->server.node));\n"
                "\t}",
            ),
            (
                "\t\tif (sock_queue_rcv_skb(&ipc->sk, skb))\n"
                "\t\t\tgoto err;",
                "\t\tif (sock_queue_rcv_skb(&ipc->sk, skb)) {\n"
                "\t\t\tqrtr_port_put(ipc);\n"
                "\t\t\tgoto err;\n"
                "\t\t}",
            ),
            (
                "\tif (svc_arr && svc_arr->size) {\n"
                "\t\tnode->no_wake_svc.arr = kmalloc_array(svc_arr->size, sizeof(u32), GFP_KERNEL);\n"
                "\t\tmemcpy((void *)node->no_wake_svc.arr, (void *)svc_arr->arr,\n"
                "\t\t\t\tsvc_arr->size * sizeof(u32));\n"
                "\t\tnode->no_wake_svc.size = svc_arr->size;\n"
                "\t}",
                "\tif (svc_arr && svc_arr->size && svc_arr->arr) {\n"
                "\t\tnode->no_wake_svc.arr = kmalloc_array(svc_arr->size, sizeof(u32), GFP_KERNEL);\n"
                "\t\tif (!node->no_wake_svc.arr) {\n"
                "\t\t\tkthread_stop(node->task);\n"
                "\t\t\tkfree(node);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t\tmemcpy((void *)node->no_wake_svc.arr, (void *)svc_arr->arr,\n"
                "\t\t\t\tsvc_arr->size * sizeof(u32));\n"
                "\t\tnode->no_wake_svc.size = svc_arr->size;\n"
                "\t}",
            ),
            (
                "void qrtr_endpoint_unregister(struct qrtr_endpoint *ep)\n"
                "{\n"
                "\tstruct radix_tree_iter iter;\n"
                "\tstruct qrtr_node *node = ep->node;\n"
                "\tunsigned long flags;\n"
                "\tvoid __rcu **slot;\n"
                "\n"
                "\tmutex_lock(&node->ep_lock);\n"
                "\tnode->ep = NULL;\n"
                "\tmutex_unlock(&node->ep_lock);\n"
                "\n"
                "\t/* Notify the local controller about the event */\n"
                "\tdown_read(&qrtr_epts_lock);\n"
                "\tspin_lock_irqsave(&qrtr_nodes_lock, flags);\n"
                "\tradix_tree_for_each_slot(slot, &qrtr_nodes, &iter, 0) {\n"
                "\t\tif (node != *slot)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tspin_unlock_irqrestore(&qrtr_nodes_lock, flags);\n"
                "\n"
                "\t\tqrtr_notify_bye(iter.index);\n"
                "\t\tqrtr_fwd_del_proc(node, iter.index);\n"
                "\n"
                "\t\tspin_lock_irqsave(&qrtr_nodes_lock, flags);\n"
                "\t}",
                "void qrtr_endpoint_unregister(struct qrtr_endpoint *ep)\n"
                "{\n"
                "\tstruct radix_tree_iter iter;\n"
                "\tstruct qrtr_node *node;\n"
                "\tunsigned long flags;\n"
                "\tunsigned int nid;\n"
                "\tvoid __rcu **slot;\n"
                "\n"
                "\tif (!ep || !ep->node)\n"
                "\t\treturn;\n"
                "\tnode = ep->node;\n"
                "\n"
                "\tmutex_lock(&node->ep_lock);\n"
                "\tnode->ep = NULL;\n"
                "\tmutex_unlock(&node->ep_lock);\n"
                "\n"
                "\t/* Notify the local controller about the event */\n"
                "\tdown_read(&qrtr_epts_lock);\n"
                "\tspin_lock_irqsave(&qrtr_nodes_lock, flags);\n"
                "\tradix_tree_for_each_slot(slot, &qrtr_nodes, &iter, 0) {\n"
                "\t\tif (node != *slot)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tnid = iter.index;\n"
                "\t\tslot = radix_tree_iter_resume(slot, &iter);\n"
                "\t\tspin_unlock_irqrestore(&qrtr_nodes_lock, flags);\n"
                "\n"
                "\t\tqrtr_notify_bye(nid);\n"
                "\t\tqrtr_fwd_del_proc(node, nid);\n"
                "\n"
                "\t\tspin_lock_irqsave(&qrtr_nodes_lock, flags);\n"
                "\t}",
            ),
            (
                "\t} else if (*port == QRTR_PORT_CTRL) {\n"
                "\t\trc = idr_alloc(&qrtr_ports, ipc, 0, 1, GFP_ATOMIC);\n"
                "\t} else {\n"
                "\t\trc = idr_alloc_cyclic(&qrtr_ports, ipc, *port, *port + 1,",
                "\t} else if (*port == QRTR_PORT_CTRL) {\n"
                "\t\trc = idr_alloc(&qrtr_ports, ipc, 0, 1, GFP_ATOMIC);\n"
                "\t} else if (*port < 0 || *port == INT_MAX) {\n"
                "\t\trc = -EINVAL;\n"
                "\t} else {\n"
                "\t\trc = idr_alloc_cyclic(&qrtr_ports, ipc, *port, *port + 1,",
            ),
            (
                "\tif (!ipc || &ipc->sk == skb->sk) { /* do not send to self */\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\t/* Keep resetting NETRESET until socket is closed */\n"
                "\tif (sk && sk->sk_err == ENETRESET) {\n"
                "\t\tsock_hold(sk);\n"
                "\t\tsk->sk_err = ENETRESET;\n"
                "\t\tif (sk->sk_error_report)\n"
                "\t\t\tsk->sk_error_report(sk);\n"
                "\t\tsock_put(sk);\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn 0;\n"
                "\t}",
                "\tif (!ipc || &ipc->sk == skb->sk) { /* do not send to self */\n"
                "\t\tif (ipc)\n"
                "\t\t\tqrtr_port_put(ipc);\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\t/* Keep resetting NETRESET until socket is closed */\n"
                "\tif (sk && sk->sk_err == ENETRESET) {\n"
                "\t\tsock_hold(sk);\n"
                "\t\tsk->sk_err = ENETRESET;\n"
                "\t\tif (sk->sk_error_report)\n"
                "\t\t\tsk->sk_error_report(sk);\n"
                "\t\tsock_put(sk);\n"
                "\t\tqrtr_port_put(ipc);\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn 0;\n"
                "\t}",
            ),
            (
                "\t\tskb_set_owner_w(skbn, skb->sk);\n"
                "\t\tqrtr_node_enqueue(node, skbn, type, from, to, flags);",
                "\t\tif (skb->sk)\n"
                "\t\t\tskb_set_owner_w(skbn, skb->sk);\n"
                "\t\tqrtr_node_enqueue(node, skbn, type, from, to, flags);",
            ),
            (
                "\tstruct qrtr_ctrl_pkt pkt;\n"
                "\tstruct qrtr_node *node;",
                "\tstruct qrtr_ctrl_pkt pkt = { 0 };\n"
                "\tstruct qrtr_node *node;",
            ),
            (
                "\tif (addr->sq_port == QRTR_PORT_CTRL && type == QRTR_TYPE_NEW_SERVER) {\n"
                "\t\tipc->state = QRTR_STATE_MULTI;\n"
                "\n"
                "\t\t/* drop new server cmds that are not forwardable to dst node*/\n"
                "\t\tskb_copy_bits(skb, 0, &pkt, sizeof(pkt));\n"
                "\t\tsrv_node = qrtr_node_lookup(pkt.server.node);",
                "\tif (addr->sq_port == QRTR_PORT_CTRL && type == QRTR_TYPE_NEW_SERVER) {\n"
                "\t\tif (len < sizeof(pkt)) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tkfree_skb(skb);\n"
                "\t\t\tgoto out_node;\n"
                "\t\t}\n"
                "\t\tipc->state = QRTR_STATE_MULTI;\n"
                "\n"
                "\t\t/* drop new server cmds that are not forwardable to dst node*/\n"
                "\t\tskb_copy_bits(skb, 0, &pkt, sizeof(pkt));\n"
                "\t\tsrv_node = qrtr_node_lookup(le32_to_cpu(pkt.server.node));",
            ),
            (
                "\tskb = qrtr_alloc_ctrl_packet(&pkt);\n"
                "\tif (!skb)\n"
                "\t\treturn -ENOMEM;",
                "\tskb = qrtr_alloc_ctrl_packet(&pkt);\n"
                "\tif (!skb) {\n"
                "\t\tqrtr_node_release(node);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}",
            ),
            (
                "\tlock_sock(sk);\n"
                "\tif (peer) {\n"
                "\t\tif (sk->sk_state != TCP_ESTABLISHED) {\n"
                "\t\t\trelease_sock(sk);\n"
                "\t\t\treturn -ENOTCONN;\n"
                "\t\t}\n"
                "\n"
                "\t\tqaddr = ipc->peer;\n"
                "\t} else {\n"
                "\t\tqaddr = ipc->us;\n"
                "\t}\n"
                "\trelease_sock(sk);\n"
                "\n"
                "\tqaddr.sq_family = AF_QIPCRTR;",
                "\tmemset(&qaddr, 0, sizeof(qaddr));\n"
                "\tlock_sock(sk);\n"
                "\tif (peer) {\n"
                "\t\tif (sk->sk_state != TCP_ESTABLISHED) {\n"
                "\t\t\trelease_sock(sk);\n"
                "\t\t\treturn -ENOTCONN;\n"
                "\t\t}\n"
                "\n"
                "\t\tqaddr.sq_node = ipc->peer.sq_node;\n"
                "\t\tqaddr.sq_port = ipc->peer.sq_port;\n"
                "\t} else {\n"
                "\t\tqaddr.sq_node = ipc->us.sq_node;\n"
                "\t\tqaddr.sq_port = ipc->us.sq_port;\n"
                "\t}\n"
                "\trelease_sock(sk);\n"
                "\n"
                "\tqaddr.sq_family = AF_QIPCRTR;",
            ),
        ],
    )

    # =========================================================================
    # 18. net/qrtr/smd.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/qrtr/smd.c",
        "/* COS17_R11_W3_QRTR_SMD_FIX */",
        "qrtr/smd.c callback len/data check, non-wake-svc read error, remove NULL guard",
        [
            (
                "\trc = qrtr_endpoint_post(&qdev->ep, data, len);",
                "\tif (!data || len <= 0) { /* COS17_R11_W3_QRTR_SMD_FIX */\n"
                "\t\tdev_err(qdev->dev, \"invalid ipcrouter packet len=%d\\n\", len);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\trc = qrtr_endpoint_post(&qdev->ep, data, len);",
            ),
            (
                "\t\tof_property_read_u32_array(rpdev->dev.of_node, \"qcom,non-wake-svc\",\n"
                "\t\t\t\tsvc_arr.arr, size);",
                "\t\trc = of_property_read_u32_array(rpdev->dev.of_node, \"qcom,non-wake-svc\",\n"
                "\t\t\t\t\t\tsvc_arr.arr, size);\n"
                "\t\tif (rc) {\n"
                "\t\t\tkfree(svc_arr.arr);\n"
                "\t\t\tsvc_arr.arr = NULL;\n"
                "\t\t\tsvc_arr.size = 0;\n"
                "\t\t}",
            ),
            (
                "\tstruct qrtr_smd_dev *qdev = dev_get_drvdata(&rpdev->dev);\n"
                "\n"
                "\tqrtr_endpoint_unregister(&qdev->ep);",
                "\tstruct qrtr_smd_dev *qdev = dev_get_drvdata(&rpdev->dev);\n"
                "\n"
                "\tif (!qdev)\n"
                "\t\treturn;\n"
                "\tqrtr_endpoint_unregister(&qdev->ep);",
            ),
        ],
    )

    # =========================================================================
    # 19. drivers/uio/msm_sharedmem/msm_sharedmem.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/uio/msm_sharedmem/msm_sharedmem.c",
        "/* COS17_R11_W3_MSM_SHAREDMEM_FIX */",
        "msm_sharedmem.c mmap/resource overflow guards, DMA leak/reclaim cleanup, format typo",
        [
            (
                "#define MPSS_RMTS_CLIENT_ID 1\n"
                "\n"
                "static int uio_get_mem_index",
                "#define MPSS_RMTS_CLIENT_ID 1 /* COS17_R11_W3_MSM_SHAREDMEM_FIX */\n"
                "\n"
                "struct msm_sharedmem_priv {\n"
                "\tvoid *vaddr;\n"
                "\tdma_addr_t dma_handle;\n"
                "\tphys_addr_t phys_addr;\n"
                "\tu32 size;\n"
                "\tu32 tot_sz;\n"
                "\tbool is_dynamic;\n"
                "\tbool vm_nav_path;\n"
                "\tbool perms_set;\n"
                "};\n"
                "\n"
                "static int uio_get_mem_index",
            ),
            (
                "\tif (vma->vm_end - vma->vm_start > mem->size) {",
                "\tif (vma->vm_end <= vma->vm_start ||\n"
                "\t    vma->vm_end - vma->vm_start > mem->size) {",
            ),
            (
                "static void setup_shared_ram_perms(u32 client_id, phys_addr_t addr, u32 size,\n"
                "\t\t\t\t   bool vm_nav_path)\n"
                "{\n"
                "\tint ret;\n"
                "\tu32 source_vmlist[1] = {VMID_HLOS};\n"
                "\n"
                "\tif (client_id != MPSS_RMTS_CLIENT_ID)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (vm_nav_path) {\n"
                "\t\tint dest_vmids[3] = {VMID_HLOS, VMID_MSS_MSA, VMID_NAV};\n"
                "\t\tint dest_perms[3] = {PERM_READ|PERM_WRITE,\n"
                "\t\t\t\t     PERM_READ|PERM_WRITE,\n"
                "\t\t\t\t\tPERM_READ|PERM_WRITE};\n"
                "\n"
                "\t\tret = hyp_assign_phys(addr, size, source_vmlist, 1, dest_vmids,\n"
                "\t\t\t\t\tdest_perms, 3);\n"
                "\t} else {\n"
                "\t\tint dest_vmids[2] = {VMID_HLOS, VMID_MSS_MSA};\n"
                "\t\tint dest_perms[2] = {PERM_READ|PERM_WRITE,\n"
                "\t\t\t\t     PERM_READ|PERM_WRITE};\n"
                "\n"
                "\t\tret = hyp_assign_phys(addr, size, source_vmlist, 1, dest_vmids,\n"
                "\t\t\t\t\tdest_perms, 2);\n"
                "\t}\n"
                "\tif (ret != 0) {\n"
                "\t\tif (ret == -EINVAL)\n"
                "\t\t\tpr_warn(\"hyp_assign_phys is not supported!\\n\");\n"
                "\t\telse\n"
                "\t\t\tpr_err(\"hyp_assign_phys failed IPA=0x016%pa size=%u err=%d\\n\",\n"
                "\t\t\t\t&addr, size, ret);\n"
                "\t}\n"
                "}",
                "static bool setup_shared_ram_perms(u32 client_id, phys_addr_t addr, u32 size,\n"
                "\t\t\t\t   bool vm_nav_path)\n"
                "{\n"
                "\tint ret;\n"
                "\tu32 source_vmlist[1] = {VMID_HLOS};\n"
                "\n"
                "\tif (client_id != MPSS_RMTS_CLIENT_ID)\n"
                "\t\treturn false;\n"
                "\n"
                "\tif (vm_nav_path) {\n"
                "\t\tint dest_vmids[3] = {VMID_HLOS, VMID_MSS_MSA, VMID_NAV};\n"
                "\t\tint dest_perms[3] = {PERM_READ|PERM_WRITE,\n"
                "\t\t\t\t     PERM_READ|PERM_WRITE,\n"
                "\t\t\t\t\tPERM_READ|PERM_WRITE};\n"
                "\n"
                "\t\tret = hyp_assign_phys(addr, size, source_vmlist, 1, dest_vmids,\n"
                "\t\t\t\t\tdest_perms, 3);\n"
                "\t} else {\n"
                "\t\tint dest_vmids[2] = {VMID_HLOS, VMID_MSS_MSA};\n"
                "\t\tint dest_perms[2] = {PERM_READ|PERM_WRITE,\n"
                "\t\t\t\t     PERM_READ|PERM_WRITE};\n"
                "\n"
                "\t\tret = hyp_assign_phys(addr, size, source_vmlist, 1, dest_vmids,\n"
                "\t\t\t\t\tdest_perms, 2);\n"
                "\t}\n"
                "\tif (ret != 0) {\n"
                "\t\tif (ret == -EINVAL)\n"
                "\t\t\tpr_warn(\"hyp_assign_phys is not supported!\\n\");\n"
                "\t\telse\n"
                "\t\t\tpr_err(\"hyp_assign_phys failed IPA=%pa size=%u err=%d\\n\",\n"
                "\t\t\t\t&addr, size, ret);\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\treturn true;\n"
                "}\n"
                "\n"
                "static void cleanup_shared_ram(struct device *dev,\n"
                "\t\t\t       struct msm_sharedmem_priv *priv)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!priv || !priv->is_dynamic || !priv->vaddr)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (priv->perms_set) {\n"
                "\t\tint dest_vmids[1] = {VMID_HLOS};\n"
                "\t\tint dest_perms[1] = {PERM_READ|PERM_WRITE};\n"
                "\n"
                "\t\tif (priv->vm_nav_path) {\n"
                "\t\t\tu32 src_vmids[3] = {VMID_HLOS, VMID_MSS_MSA, VMID_NAV};\n"
                "\n"
                "\t\t\tret = hyp_assign_phys(priv->phys_addr, priv->size,\n"
                "\t\t\t\t\t      src_vmids, 3, dest_vmids,\n"
                "\t\t\t\t\t      dest_perms, 1);\n"
                "\t\t} else {\n"
                "\t\t\tu32 src_vmids[2] = {VMID_HLOS, VMID_MSS_MSA};\n"
                "\n"
                "\t\t\tret = hyp_assign_phys(priv->phys_addr, priv->size,\n"
                "\t\t\t\t\t      src_vmids, 2, dest_vmids,\n"
                "\t\t\t\t\t      dest_perms, 1);\n"
                "\t\t}\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"failed to reclaim shared ram err=%d\\n\", ret);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tpriv->perms_set = false;\n"
                "\t}\n"
                "\tdma_free_coherent(dev, priv->tot_sz, priv->vaddr, priv->dma_handle);\n"
                "\tpriv->vaddr = NULL;\n"
                "}",
            ),
            (
                "\tstruct uio_info *info = NULL;\n"
                "\tstruct resource *clnt_res = NULL;\n"
                "\tu32 client_id = ((u32)~0U);\n"
                "\tu32 shared_mem_size = 0;\n"
                "\tu32 shared_mem_tot_sz = 0;\n"
                "\tvoid *shared_mem = NULL;\n"
                "\tphys_addr_t shared_mem_pyhsical = 0;\n"
                "\tbool is_addr_dynamic = false;\n"
                "\tbool guard_memory = false;\n"
                "\tbool vm_nav_path = false;",
                "\tstruct uio_info *info = NULL;\n"
                "\tstruct msm_sharedmem_priv *priv = NULL;\n"
                "\tstruct resource *clnt_res = NULL;\n"
                "\tresource_size_t res_size;\n"
                "\tu32 client_id = ((u32)~0U);\n"
                "\tu32 shared_mem_size = 0;\n"
                "\tu32 shared_mem_tot_sz = 0;\n"
                "\tvoid *shared_mem = NULL;\n"
                "\tdma_addr_t dma_handle = 0;\n"
                "\tphys_addr_t shared_mem_pyhsical = 0;\n"
                "\tbool is_addr_dynamic = false;\n"
                "\tbool guard_memory = false;\n"
                "\tbool vm_nav_path = false;\n"
                "\tbool perms_set = false;",
            ),
            (
                "\tinfo = devm_kzalloc(&pdev->dev, sizeof(struct uio_info), GFP_KERNEL);\n"
                "\tif (!info)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tshared_mem_size = resource_size(clnt_res);\n"
                "\tshared_mem_pyhsical = clnt_res->start;\n"
                "\n"
                "\tif (shared_mem_size == 0) {\n"
                "\t\tpr_err(\"Shared memory size is zero\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (shared_mem_pyhsical == 0) {\n"
                "\t\tis_addr_dynamic = true;\n"
                "\n"
                "\t\t/*\n"
                "\t\t * If guard_memory is set, then the shared memory region\n"
                "\t\t * will be guarded by SZ_4K at the start and at the end.\n"
                "\t\t * This is needed to overcome the XPU limitation on few\n"
                "\t\t * MSM HW, so as to make this memory not contiguous with\n"
                "\t\t * other allocations that may possibly happen from other\n"
                "\t\t * clients in the system.\n"
                "\t\t */\n"
                "\t\tguard_memory = of_property_read_bool(pdev->dev.of_node,\n"
                "\t\t\t\t\"qcom,guard-memory\");\n"
                "\n"
                "\t\tshared_mem_tot_sz = guard_memory ? shared_mem_size + SZ_8K :\n"
                "\t\t\t\t\tshared_mem_size;\n"
                "\n"
                "\t\tshared_mem = dma_alloc_coherent(&pdev->dev, shared_mem_tot_sz,\n"
                "\t\t\t\t\t&shared_mem_pyhsical, GFP_KERNEL);\n"
                "\t\tif (shared_mem == NULL)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\tif (guard_memory)\n"
                "\t\t\tshared_mem_pyhsical += SZ_4K;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * If this dtsi property is set, then the shared memory region\n"
                "\t * will be given access to vm-nav-path also.\n"
                "\t */\n"
                "\tvm_nav_path = of_property_read_bool(pdev->dev.of_node,\n"
                "\t\t\t\"qcom,vm-nav-path\");\n"
                "\n"
                "\t/* Set up the permissions for the shared ram that was allocated. */\n"
                "\tsetup_shared_ram_perms(client_id, shared_mem_pyhsical, shared_mem_size,\n"
                "\t\t\t\tvm_nav_path);\n"
                "\n"
                "\t/* Setup device */\n"
                "\tinfo->mmap = sharedmem_mmap; /* Custom mmap function. */\n"
                "\tinfo->name = clnt_res->name;\n"
                "\tinfo->version = \"1.0\";\n"
                "\tinfo->mem[0].addr = shared_mem_pyhsical;\n"
                "\tinfo->mem[0].size = shared_mem_size;\n"
                "\tinfo->mem[0].memtype = UIO_MEM_PHYS;\n"
                "\n"
                "\tret = uio_register_device(&pdev->dev, info);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"uio register failed ret=%d\\n\", ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tdev_set_drvdata(&pdev->dev, info);\n"
                "\n"
                "\tpr_info(\"Device created for client '%s'\\n\", clnt_res->name);\n"
                "out:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int msm_sharedmem_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct uio_info *info = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tuio_unregister_device(info);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "\tinfo = devm_kzalloc(&pdev->dev, sizeof(struct uio_info), GFP_KERNEL);\n"
                "\tif (!info)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tpriv = devm_kzalloc(&pdev->dev, sizeof(*priv), GFP_KERNEL);\n"
                "\tif (!priv)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tres_size = resource_size(clnt_res);\n"
                "\tif (res_size == 0 || res_size > U32_MAX) {\n"
                "\t\tpr_err(\"Shared memory size is invalid: %pa\\n\", &res_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tshared_mem_size = (u32)res_size;\n"
                "\tshared_mem_pyhsical = clnt_res->start;\n"
                "\n"
                "\tif (shared_mem_pyhsical == 0) {\n"
                "\t\tis_addr_dynamic = true;\n"
                "\n"
                "\t\t/*\n"
                "\t\t * If guard_memory is set, then the shared memory region\n"
                "\t\t * will be guarded by SZ_4K at the start and at the end.\n"
                "\t\t * This is needed to overcome the XPU limitation on few\n"
                "\t\t * MSM HW, so as to make this memory not contiguous with\n"
                "\t\t * other allocations that may possibly happen from other\n"
                "\t\t * clients in the system.\n"
                "\t\t */\n"
                "\t\tguard_memory = of_property_read_bool(pdev->dev.of_node,\n"
                "\t\t\t\t\"qcom,guard-memory\");\n"
                "\n"
                "\t\tif (guard_memory && shared_mem_size > U32_MAX - SZ_8K) {\n"
                "\t\t\tpr_err(\"Guarded shared memory size overflows\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tshared_mem_tot_sz = guard_memory ? shared_mem_size + SZ_8K :\n"
                "\t\t\t\t\tshared_mem_size;\n"
                "\n"
                "\t\tshared_mem = dma_alloc_coherent(&pdev->dev, shared_mem_tot_sz,\n"
                "\t\t\t\t\t&dma_handle, GFP_KERNEL);\n"
                "\t\tif (shared_mem == NULL)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\tshared_mem_pyhsical = dma_handle;\n"
                "\t\tif (guard_memory)\n"
                "\t\t\tshared_mem_pyhsical += SZ_4K;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * If this dtsi property is set, then the shared memory region\n"
                "\t * will be given access to vm-nav-path also.\n"
                "\t */\n"
                "\tvm_nav_path = of_property_read_bool(pdev->dev.of_node,\n"
                "\t\t\t\"qcom,vm-nav-path\");\n"
                "\n"
                "\t/* Set up the permissions for the shared ram that was allocated. */\n"
                "\tperms_set = setup_shared_ram_perms(client_id, shared_mem_pyhsical,\n"
                "\t\t\t\t\t   shared_mem_size, vm_nav_path);\n"
                "\n"
                "\tpriv->vaddr = shared_mem;\n"
                "\tpriv->dma_handle = dma_handle;\n"
                "\tpriv->phys_addr = shared_mem_pyhsical;\n"
                "\tpriv->size = shared_mem_size;\n"
                "\tpriv->tot_sz = shared_mem_tot_sz;\n"
                "\tpriv->is_dynamic = is_addr_dynamic;\n"
                "\tpriv->vm_nav_path = vm_nav_path;\n"
                "\tpriv->perms_set = perms_set;\n"
                "\n"
                "\t/* Setup device */\n"
                "\tinfo->priv = priv;\n"
                "\tinfo->mmap = sharedmem_mmap; /* Custom mmap function. */\n"
                "\tinfo->name = clnt_res->name ?: DRIVER_NAME;\n"
                "\tinfo->version = \"1.0\";\n"
                "\tinfo->mem[0].addr = shared_mem_pyhsical;\n"
                "\tinfo->mem[0].size = shared_mem_size;\n"
                "\tinfo->mem[0].memtype = UIO_MEM_PHYS;\n"
                "\n"
                "\tret = uio_register_device(&pdev->dev, info);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"uio register failed ret=%d\\n\", ret);\n"
                "\t\tcleanup_shared_ram(&pdev->dev, priv);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tdev_set_drvdata(&pdev->dev, info);\n"
                "\n"
                "\tpr_info(\"Device created for client '%s'\\n\", info->name);\n"
                "out:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int msm_sharedmem_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct uio_info *info = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tif (!info)\n"
                "\t\treturn 0;\n"
                "\tuio_unregister_device(info);\n"
                "\tcleanup_shared_ram(&pdev->dev, info->priv);\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
        ],
    )
