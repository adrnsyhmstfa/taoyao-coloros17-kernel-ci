"""Round 12 Wave 1 deep semantic audit fixes: UFS, UFS QCOM PHY, MMC/SDHCI/CQHCI.

Covers all 24 compiled `.o` sources (31,244 LOC across drivers/scsi/ufs/,
drivers/phy/qualcomm/, and drivers/mmc/host/):
  FIXED (15 files):
    - drivers/scsi/ufs/tc-dwc-g210-pltfrm.c
    - drivers/scsi/ufs/ufs_bsg.c
    - drivers/scsi/ufs/ufshcd-crypto-qti.c
    - drivers/scsi/ufs/ufshcd-crypto.c
    - drivers/scsi/ufs/ufshcd-pltfrm.c
    - drivers/scsi/ufs/ufs-sysfs.c
    - drivers/scsi/ufs/ufs-qcom.c
    - drivers/scsi/ufs/ufshcd.c
    - drivers/phy/qualcomm/phy-qcom-ufs.c
    - drivers/phy/qualcomm/phy-qcom-ufs-qrbtc-sdm845.c
    - drivers/mmc/host/cqhci-crypto-qti.c
    - drivers/mmc/host/cqhci-crypto.c
    - drivers/mmc/host/cqhci.c
    - drivers/mmc/host/sdhci-msm.c
    - drivers/mmc/host/sdhci.c
  CLEAN (9 files, untouched):
    - drivers/scsi/ufs/tc-dwc-g210.c
    - drivers/scsi/ufs/ufshcd-dwc.c
    - drivers/phy/qualcomm/phy-qcom-ufs-qmp-14nm.c
    - drivers/phy/qualcomm/phy-qcom-ufs-qmp-v3-660.c
    - drivers/phy/qualcomm/phy-qcom-ufs-qmp-v3.c
    - drivers/phy/qualcomm/phy-qcom-ufs-qmp-v4-lahaina.c
    - drivers/phy/qualcomm/phy-qcom-ufs-qmp-v4-yupik.c
    - drivers/phy/qualcomm/phy-qcom-ufs-qmp-v4.c
    - drivers/mmc/host/sdhci-pltfm.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 12 Wave 1 UFS, UFS PHY, and MMC/SDHCI/CQHCI audit fixes."""
    # =========================================================================
    # 1. drivers/scsi/ufs/tc-dwc-g210-pltfrm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/scsi/ufs/tc-dwc-g210-pltfrm.c",
        "/* COS17_R12_W1_TC_DWC_G210_FIX */",
        "tc-dwc-g210-pltfrm.c NULL of_id guard before dereferencing of_id->data",
        [
            (
                "\tof_id = of_match_node(tc_dwc_g210_pltfm_match, dev->of_node);\n"
                "\tvops = (struct ufs_hba_variant_ops *)of_id->data;\n",
                "\tof_id = of_match_node(tc_dwc_g210_pltfm_match, dev->of_node);\n"
                "\tif (!of_id) /* COS17_R12_W1_TC_DWC_G210_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\tvops = (struct ufs_hba_variant_ops *)of_id->data;\n",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/scsi/ufs/ufs_bsg.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/scsi/ufs/ufs_bsg.c",
        "/* COS17_R12_W1_UFS_BSG_FIX */",
        "ufs_bsg.c OOB reply write guard, desc_len clamping & bsg_queue NULL clear",
        [
            (
                "\tint desc_len = 0;\n"
                "\tenum query_opcode desc_op = UPIU_QUERY_OPCODE_NOP;\n"
                "\tint ret;\n",
                "\tint desc_len = 0;\n"
                "\tint orig_desc_len = 0; /* COS17_R12_W1_UFS_BSG_FIX */\n"
                "\tenum query_opcode desc_op = UPIU_QUERY_OPCODE_NOP;\n"
                "\tint ret;\n",
            ),
            (
                "\t\tret = ufs_bsg_alloc_desc_buffer(hba, job, &desc_buff,\n"
                "\t\t\t\t\t\t&desc_len, desc_op);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpm_runtime_put_sync(hba->dev);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
                "\t\tret = ufs_bsg_alloc_desc_buffer(hba, job, &desc_buff,\n"
                "\t\t\t\t\t\t&desc_len, desc_op);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpm_runtime_put_sync(hba->dev);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\torig_desc_len = desc_len;\n",
            ),
            (
                "\tif (desc_op == UPIU_QUERY_OPCODE_READ_DESC && desc_len)\n"
                "\t\tbsg_reply->reply_payload_rcv_len =\n"
                "\t\t\tsg_copy_from_buffer(job->request_payload.sg_list,\n"
                "\t\t\t\t\t    job->request_payload.sg_cnt,\n"
                "\t\t\t\t\t    desc_buff, desc_len);\n"
                "\n"
                "\tkfree(desc_buff);\n"
                "\n"
                "out:\n"
                "\tbsg_reply->result = ret;\n"
                "\tjob->reply_len = sizeof(struct ufs_bsg_reply);\n"
                "\t/* complete the job here only if no error */\n"
                "\tif (ret == 0)\n"
                "\t\tbsg_job_done(job, ret, bsg_reply->reply_payload_rcv_len);\n",
                "\tif (desc_len < 0)\n"
                "\t\tdesc_len = 0;\n"
                "\telse if (desc_len > orig_desc_len)\n"
                "\t\tdesc_len = orig_desc_len;\n"
                "\tif (!ret && desc_op == UPIU_QUERY_OPCODE_READ_DESC &&\n"
                "\t    desc_len > 0)\n"
                "\t\tbsg_reply->reply_payload_rcv_len =\n"
                "\t\t\tsg_copy_from_buffer(job->request_payload.sg_list,\n"
                "\t\t\t\t\t    job->request_payload.sg_cnt,\n"
                "\t\t\t\t\t    desc_buff, desc_len);\n"
                "\n"
                "\tkfree(desc_buff);\n"
                "\n"
                "out:\n"
                "\tif (bsg_reply && reply_len >= sizeof(struct ufs_bsg_reply)) {\n"
                "\t\tbsg_reply->result = ret;\n"
                "\t\tjob->reply_len = sizeof(struct ufs_bsg_reply);\n"
                "\t}\n"
                "\t/* complete the job here only if no error */\n"
                "\tif (ret == 0)\n"
                "\t\tbsg_job_done(job, ret, bsg_reply->reply_payload_rcv_len);\n",
            ),
            (
                "\tbsg_remove_queue(hba->bsg_queue);\n"
                "\n"
                "\tdevice_del(bsg_dev);\n"
                "\tput_device(bsg_dev);\n",
                "\tbsg_remove_queue(hba->bsg_queue);\n"
                "\thba->bsg_queue = NULL;\n"
                "\n"
                "\tdevice_del(bsg_dev);\n"
                "\tput_device(bsg_dev);\n",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/scsi/ufs/ufshcd-crypto-qti.c
    #    (preserves existing COS17_UFS_CRYPTO_PM_LEAK_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/scsi/ufs/ufshcd-crypto-qti.c",
        "/* COS17_R12_W1_UFS_CRYPTO_QTI_FIX */",
        "ufshcd-crypto-qti.c enable fail return, balanced PM snapshot, num_crypto_cap & init cleanup",
        [
            (
                "\terr = crypto_qti_enable(hba->crypto_vops->priv);\n"
                "\tif (err) {\n"
                "\t\tpr_err(\"%s: Error enabling crypto, err %d\\n\",\n"
                "\t\t\t\t__func__, err);\n"
                "\t\tufshcd_crypto_qti_disable(hba);\n"
                "\t}\n"
                "\n"
                "\tufshcd_crypto_enable_spec(hba);\n",
                "\terr = crypto_qti_enable(hba->crypto_vops->priv);\n"
                "\tif (err) { /* COS17_R12_W1_UFS_CRYPTO_QTI_FIX */\n"
                "\t\tpr_err(\"%s: Error enabling crypto, err %d\\n\",\n"
                "\t\t\t\t__func__, err);\n"
                "\t\tufshcd_crypto_qti_disable(hba);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tufshcd_crypto_enable_spec(hba);\n",
            ),
            (
                "\tstruct ufs_hba *hba = keyslot_manager_private(ksm);\n"
                "\tint err = 0;\n"
                "\tu8 data_unit_mask;\n"
                "\tint crypto_alg_id;\n",
                "\tstruct ufs_hba *hba = keyslot_manager_private(ksm);\n"
                "\tint err = 0;\n"
                "\tu8 data_unit_mask;\n"
                "\tint crypto_alg_id;\n"
                "\tbool pm_get;\n",
            ),
            (
                "\tif (!hba->pm_op_in_progress)\n"
                "\t\tpm_runtime_get_sync(hba->dev);\n"
                "\terr = ufshcd_hold(hba, false);\n"
                "\tif (err) {\n"
                "\t\tpr_err(\"%s: failed to enable clocks, err %d\\n\", __func__, err);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\terr = crypto_qti_keyslot_program(hba->crypto_vops->priv, key, slot,\n"
                "\t\t\t\t\tdata_unit_mask, crypto_alg_id);\n"
                "\tif (err)\n"
                "\t\tpr_err(\"%s: failed with error %d\\n\", __func__, err);\n"
                "\n"
                "\tufshcd_release(hba);\n"
                "out:\n"
                "\tif (!hba->pm_op_in_progress)\n"
                "\t\tpm_runtime_put_sync(hba->dev);\n",
                "\tpm_get = !READ_ONCE(hba->pm_op_in_progress);\n"
                "\tif (pm_get)\n"
                "\t\tpm_runtime_get_sync(hba->dev);\n"
                "\terr = ufshcd_hold(hba, false);\n"
                "\tif (err) {\n"
                "\t\tpr_err(\"%s: failed to enable clocks, err %d\\n\", __func__, err);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\terr = crypto_qti_keyslot_program(hba->crypto_vops->priv, key, slot,\n"
                "\t\t\t\t\tdata_unit_mask, crypto_alg_id);\n"
                "\tif (err)\n"
                "\t\tpr_err(\"%s: failed with error %d\\n\", __func__, err);\n"
                "\n"
                "\tufshcd_release(hba);\n"
                "out:\n"
                "\tif (pm_get)\n"
                "\t\tpm_runtime_put_sync(hba->dev);\n",
            ),
            (
                "\thba->crypto_cfg_register =\n"
                "\t\t (u32)hba->crypto_capabilities.config_array_ptr * 0x100;\n"
                "\thba->crypto_cap_array =\n"
                "\t\t devm_kcalloc(hba->dev,\n",
                "\thba->crypto_cfg_register =\n"
                "\t\t (u32)hba->crypto_capabilities.config_array_ptr * 0x100;\n"
                "\tif (!hba->crypto_capabilities.num_crypto_cap) {\n"
                "\t\terr = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\thba->crypto_cap_array =\n"
                "\t\t devm_kcalloc(hba->dev,\n",
            ),
            (
                "\terr = crypto_qti_init_crypto(hba->dev, mmio_base, hwkm_ice_mmio,\n"
                "\t\t\t\t     (void **)&hba->crypto_vops->priv);\n"
                "\tif (err) {\n"
                "\t\tpr_err(\"%s: Error initiating crypto, err %d\\n\",\n"
                "\t\t\t\t\t__func__, err);\n"
                "\t}\n"
                "\treturn err;\n",
                "\terr = crypto_qti_init_crypto(hba->dev, mmio_base, hwkm_ice_mmio,\n"
                "\t\t\t\t     (void **)&hba->crypto_vops->priv);\n"
                "\tif (err) {\n"
                "\t\tpr_err(\"%s: Error initiating crypto, err %d\\n\",\n"
                "\t\t\t\t\t__func__, err);\n"
                "\t\tif (hba->ksm) {\n"
                "\t\t\tkeyslot_manager_destroy(hba->ksm);\n"
                "\t\t\thba->ksm = NULL;\n"
                "\t\t}\n"
                "\t\thba->crypto_capabilities.reg_val = 0;\n"
                "\t}\n"
                "\treturn err;\n",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/scsi/ufs/ufshcd-crypto.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/scsi/ufs/ufshcd-crypto.c",
        "/* COS17_R12_W1_UFS_CRYPTO_FIX */",
        "ufshcd-crypto.c NULL ksm guard & dangling pointer clears",
        [
            (
                "\t/* Reset might clear all keys, so reprogram all the keys. */\n"
                "\tkeyslot_manager_reprogram_all_keys(hba->ksm);\n",
                "\t/* Reset might clear all keys, so reprogram all the keys. */\n"
                "\tif (hba->ksm) /* COS17_R12_W1_UFS_CRYPTO_FIX */\n"
                "\t\tkeyslot_manager_reprogram_all_keys(hba->ksm);\n",
            ),
            (
                "out_free_caps:\n"
                "\tdevm_kfree(hba->dev, hba->crypto_cap_array);\n"
                "out:\n",
                "out_free_caps:\n"
                "\tdevm_kfree(hba->dev, hba->crypto_cap_array);\n"
                "\thba->crypto_cap_array = NULL;\n"
                "out:\n",
            ),
            (
                "void ufshcd_crypto_destroy_rq_keyslot_manager_spec(struct ufs_hba *hba,\n"
                "\t\t\t\t\t\t   struct request_queue *q)\n"
                "{\n"
                "\tkeyslot_manager_destroy(hba->ksm);\n"
                "}\n",
                "void ufshcd_crypto_destroy_rq_keyslot_manager_spec(struct ufs_hba *hba,\n"
                "\t\t\t\t\t\t   struct request_queue *q)\n"
                "{\n"
                "\tkeyslot_manager_destroy(hba->ksm);\n"
                "\thba->ksm = NULL;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/scsi/ufs/ufshcd-pltfrm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/scsi/ufs/ufshcd-pltfrm.c",
        "/* COS17_R12_W1_UFSHCD_PLTFRM_FIX */",
        "ufshcd-pltfrm.c devm_kstrdup leaks/NULL checks, DT freq-table mod/overflow check & scnprintf",
        [
            (
                "\tstruct device_node *np = dev->of_node;\n"
                "\tchar *name;\n",
                "\tstruct device_node *np = dev->of_node;\n"
                "\tconst char *name; /* COS17_R12_W1_UFSHCD_PLTFRM_FIX */\n",
            ),
            (
                "\tif (len <= 0)\n"
                "\t\tgoto out;\n"
                "\n"
                "\tsz = len / sizeof(*clkfreq);\n"
                "\tif (sz != 2 * cnt) {\n",
                "\tif (len <= 0 || (len % sizeof(*clkfreq)) != 0)\n"
                "\t\tgoto out;\n"
                "\n"
                "\tsz = len / sizeof(*clkfreq);\n"
                "\tif (cnt < 0 || sz != 2 * (size_t)cnt) {\n",
            ),
            (
                "\t\tret = of_property_read_string_index(np,\n"
                "\t\t\t\t\"clock-names\", i/2, (const char **)&name);\n",
                "\t\tret = of_property_read_string_index(np,\n"
                "\t\t\t\t\"clock-names\", i/2, &name);\n",
            ),
            (
                "\t\tclki->min_freq = clkfreq[i];\n"
                "\t\tclki->max_freq = clkfreq[i+1];\n"
                "\t\tclki->name = kstrdup(name, GFP_KERNEL);\n",
                "\t\tclki->min_freq = clkfreq[i];\n"
                "\t\tclki->max_freq = clkfreq[i+1];\n"
                "\t\tclki->name = devm_kstrdup(dev, name, GFP_KERNEL);\n"
                "\t\tif (!clki->name) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
            ),
            (
                "\tsnprintf(prop_name, MAX_PROP_SIZE, \"%s-supply\", name);\n"
                "\tif (!phandle_exists(np, prop_name, 0)) {\n"
                "\t\tdev_info(dev, \"%s: Unable to find %s regulator, assuming enabled\\n\",\n"
                "\t\t\t\t__func__, prop_name);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tvreg = devm_kzalloc(dev, sizeof(*vreg), GFP_KERNEL);\n"
                "\tif (!vreg)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tvreg->name = kstrdup(name, GFP_KERNEL);\n"
                "\tsnprintf(prop_name, MAX_PROP_SIZE, \"%s-max-microamp\", name);\n"
                "\tif (of_property_read_u32(np, prop_name, &vreg->max_uA)) {\n"
                "\t\tdev_info(dev, \"%s: unable to find %s\\n\", __func__, prop_name);\n"
                "\t\tvreg->max_uA = 0;\n"
                "\t}\n"
                "\n"
                "#if defined(CONFIG_SCSI_UFSHCD_QTI)\n"
                "\tsnprintf(prop_name, MAX_PROP_SIZE, \"%s-min-microamp\", name);\n",
                "\tscnprintf(prop_name, MAX_PROP_SIZE, \"%s-supply\", name);\n"
                "\tif (!phandle_exists(np, prop_name, 0)) {\n"
                "\t\tdev_info(dev, \"%s: Unable to find %s regulator, assuming enabled\\n\",\n"
                "\t\t\t\t__func__, prop_name);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tvreg = devm_kzalloc(dev, sizeof(*vreg), GFP_KERNEL);\n"
                "\tif (!vreg)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tvreg->name = devm_kstrdup(dev, name, GFP_KERNEL);\n"
                "\tif (!vreg->name)\n"
                "\t\treturn -ENOMEM;\n"
                "\tscnprintf(prop_name, MAX_PROP_SIZE, \"%s-max-microamp\", name);\n"
                "\tif (of_property_read_u32(np, prop_name, &vreg->max_uA)) {\n"
                "\t\tdev_info(dev, \"%s: unable to find %s\\n\", __func__, prop_name);\n"
                "\t\tvreg->max_uA = 0;\n"
                "\t}\n"
                "\n"
                "#if defined(CONFIG_SCSI_UFSHCD_QTI)\n"
                "\tscnprintf(prop_name, MAX_PROP_SIZE, \"%s-min-microamp\", name);\n",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/scsi/ufs/ufs-sysfs.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/scsi/ufs/ufs-sysfs.c",
        "/* COS17_R12_W1_UFS_SYSFS_FIX */",
        "ufs-sysfs.c GFP_KERNEL, desc_len/NULL guards, pm_lvl bounds & scnprintf conversions",
        [
            (
                "\treturn sprintf(buf, \"%d\\n\", hba->rpm_lvl);\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", hba->rpm_lvl); /* COS17_R12_W1_UFS_SYSFS_FIX */\n",
            ),
            (
                "\treturn sprintf(buf, \"%s\\n\", ufschd_ufs_dev_pwr_mode_to_string(\n"
                "\t\t\tufs_pm_lvl_states[hba->rpm_lvl].dev_state));\n",
                "\tenum ufs_pm_level lvl = READ_ONCE(hba->rpm_lvl);\n"
                "\n"
                "\tif ((unsigned int)lvl >= UFS_PM_LVL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", ufschd_ufs_dev_pwr_mode_to_string(\n"
                "\t\t\tufs_pm_lvl_states[lvl].dev_state));\n",
            ),
            (
                "\treturn sprintf(buf, \"%s\\n\", ufschd_uic_link_state_to_string(\n"
                "\t\t\tufs_pm_lvl_states[hba->rpm_lvl].link_state));\n",
                "\tenum ufs_pm_level lvl = READ_ONCE(hba->rpm_lvl);\n"
                "\n"
                "\tif ((unsigned int)lvl >= UFS_PM_LVL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", ufschd_uic_link_state_to_string(\n"
                "\t\t\tufs_pm_lvl_states[lvl].link_state));\n",
            ),
            (
                "\treturn sprintf(buf, \"%d\\n\", hba->spm_lvl);\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", hba->spm_lvl);\n",
            ),
            (
                "\treturn sprintf(buf, \"%s\\n\", ufschd_ufs_dev_pwr_mode_to_string(\n"
                "\t\t\t\tufs_pm_lvl_states[hba->spm_lvl].dev_state));\n",
                "\tenum ufs_pm_level lvl = READ_ONCE(hba->spm_lvl);\n"
                "\n"
                "\tif ((unsigned int)lvl >= UFS_PM_LVL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", ufschd_ufs_dev_pwr_mode_to_string(\n"
                "\t\t\t\tufs_pm_lvl_states[lvl].dev_state));\n",
            ),
            (
                "\treturn sprintf(buf, \"%s\\n\", ufschd_uic_link_state_to_string(\n"
                "\t\t\t\tufs_pm_lvl_states[hba->spm_lvl].link_state));\n",
                "\tenum ufs_pm_level lvl = READ_ONCE(hba->spm_lvl);\n"
                "\n"
                "\tif ((unsigned int)lvl >= UFS_PM_LVL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", ufschd_uic_link_state_to_string(\n"
                "\t\t\t\tufs_pm_lvl_states[lvl].link_state));\n",
            ),
            (
                "\tcase 1:\n"
                "\t\tret = sprintf(sysfs_buf, \"0x%02X\\n\", *desc_buf);\n"
                "\t\tbreak;\n"
                "\tcase 2:\n"
                "\t\tret = sprintf(sysfs_buf, \"0x%04X\\n\",\n"
                "\t\t\tget_unaligned_be16(desc_buf));\n"
                "\t\tbreak;\n"
                "\tcase 4:\n"
                "\t\tret = sprintf(sysfs_buf, \"0x%08X\\n\",\n"
                "\t\t\tget_unaligned_be32(desc_buf));\n"
                "\t\tbreak;\n"
                "\tcase 8:\n"
                "\t\tret = sprintf(sysfs_buf, \"0x%016llX\\n\",\n"
                "\t\t\tget_unaligned_be64(desc_buf));\n"
                "\t\tbreak;\n",
                "\tcase 1:\n"
                "\t\tret = scnprintf(sysfs_buf, PAGE_SIZE, \"0x%02X\\n\", *desc_buf);\n"
                "\t\tbreak;\n"
                "\tcase 2:\n"
                "\t\tret = scnprintf(sysfs_buf, PAGE_SIZE, \"0x%04X\\n\",\n"
                "\t\t\tget_unaligned_be16(desc_buf));\n"
                "\t\tbreak;\n"
                "\tcase 4:\n"
                "\t\tret = scnprintf(sysfs_buf, PAGE_SIZE, \"0x%08X\\n\",\n"
                "\t\t\tget_unaligned_be32(desc_buf));\n"
                "\t\tbreak;\n"
                "\tcase 8:\n"
                "\t\tret = scnprintf(sysfs_buf, PAGE_SIZE, \"0x%016llX\\n\",\n"
                "\t\t\tget_unaligned_be64(desc_buf));\n"
                "\t\tbreak;\n",
            ),
            (
                "\tdesc_buf = kzalloc(QUERY_DESC_MAX_SIZE, GFP_ATOMIC);\t\t\\\n"
                "\tif (!desc_buf)                                                  \\\n"
                "\t\treturn -ENOMEM;                                         \\\n"
                "\tpm_runtime_get_sync(hba->dev);\t\t\t\t\t\\\n"
                "\tret = ufshcd_query_descriptor_retry(hba,\t\t\t\\\n"
                "\t\tUPIU_QUERY_OPCODE_READ_DESC, QUERY_DESC_IDN_DEVICE,\t\\\n"
                "\t\t0, 0, desc_buf, &desc_len);\t\t\t\t\\\n"
                "\tif (ret) {\t\t\t\t\t\t\t\\\n"
                "\t\tret = -EINVAL;\t\t\t\t\t\t\\\n"
                "\t\tgoto out;\t\t\t\t\t\t\\\n"
                "\t}\t\t\t\t\t\t\t\t\\\n"
                "\tindex = desc_buf[DEVICE_DESC_PARAM##_pname];\t\t\t\\\n"
                "\tkfree(desc_buf);\t\t\t\t\t\t\\\n"
                "\tdesc_buf = NULL;\t\t\t\t\t\t\\\n"
                "\tret = ufshcd_read_string_desc(hba, index, &desc_buf,\t\t\\\n"
                "\t\t\t\t      SD_ASCII_STD);\t\t\t\\\n"
                "\tif (ret < 0)\t\t\t\t\t\t\t\\\n"
                "\t\tgoto out;\t\t\t\t\t\t\\\n"
                "\tret = snprintf(buf, PAGE_SIZE, \"%s\\n\", desc_buf);\t\t\\\n",
                "\tdesc_buf = kzalloc(QUERY_DESC_MAX_SIZE, GFP_KERNEL);\t\t\\\n"
                "\tif (!desc_buf)                                                  \\\n"
                "\t\treturn -ENOMEM;                                         \\\n"
                "\tpm_runtime_get_sync(hba->dev);\t\t\t\t\t\\\n"
                "\tret = ufshcd_query_descriptor_retry(hba,\t\t\t\\\n"
                "\t\tUPIU_QUERY_OPCODE_READ_DESC, QUERY_DESC_IDN_DEVICE,\t\\\n"
                "\t\t0, 0, desc_buf, &desc_len);\t\t\t\t\\\n"
                "\tif (ret || desc_len <= DEVICE_DESC_PARAM##_pname) {\t\t\\\n"
                "\t\tret = -EINVAL;\t\t\t\t\t\t\\\n"
                "\t\tgoto out;\t\t\t\t\t\t\\\n"
                "\t}\t\t\t\t\t\t\t\t\\\n"
                "\tindex = desc_buf[DEVICE_DESC_PARAM##_pname];\t\t\t\\\n"
                "\tkfree(desc_buf);\t\t\t\t\t\t\\\n"
                "\tdesc_buf = NULL;\t\t\t\t\t\t\\\n"
                "\tret = ufshcd_read_string_desc(hba, index, &desc_buf,\t\t\\\n"
                "\t\t\t\t      SD_ASCII_STD);\t\t\t\\\n"
                "\tif (ret < 0)\t\t\t\t\t\t\t\\\n"
                "\t\tgoto out;\t\t\t\t\t\t\\\n"
                "\tret = scnprintf(buf, PAGE_SIZE, \"%s\\n\",\t\t\t\t\\\n"
                "\t\t\tdesc_buf ? (const char *)desc_buf : \"\");\t\\\n",
            ),
            (
                "\treturn snprintf(buf, PAGE_SIZE, \"%s\\n\", flag ? \"true\" : \"false\"); \\\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", flag ? \"true\" : \"false\"); \\\n",
            ),
            (
                "\treturn snprintf(buf, PAGE_SIZE, \"0x%08X\\n\", value);\t\t\\\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"0x%08X\\n\", value);\t\t\\\n",
            ),
            (
                "\treturn sprintf(buf, \"0x%08X\\n\", value);\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"0x%08X\\n\", value);\n",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/scsi/ufs/ufs-qcom.c
    #    (preserves COS17_R2_UFS_QOS_FIX and COS17_UFS_QCOM_QOS_LEAK_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/scsi/ufs/ufs-qcom.c",
        "/* COS17_R12_W1_UFS_QCOM_FIX */",
        "ufs-qcom.c bus-vote fmt oops, remove NULL deref, IRQ re-enable, DT bounds, ioctl, host id & QoS fixes",
        [
            (
                "#include <linux/blk-mq.h>\n",
                "#include <linux/blk-mq.h>\n"
                "#include <linux/overflow.h> /* COS17_R12_W1_UFS_QCOM_FIX */\n",
            ),
            # ufs_qcom_host_reset: re-enable IRQ if reset_control_assert fails
            (
                "\tret = reset_control_assert(host->core_reset);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(hba->dev, \"%s: core_reset assert failed, err = %d\\n\",\n"
                "\t\t\t\t __func__, ret);\n"
                "\t\tgoto out;\n"
                "\t}\n",
                "\tret = reset_control_assert(host->core_reset);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(hba->dev, \"%s: core_reset assert failed, err = %d\\n\",\n"
                "\t\t\t\t __func__, ret);\n"
                "\t\tgoto reenable_irq;\n"
                "\t}\n",
            ),
            (
                "\tif (reenable_intr) {\n"
                "\t\tenable_irq(hba->irq);\n"
                "\t\thba->is_irq_enabled = true;\n"
                "\t}\n",
                "reenable_irq:\n"
                "\tif (reenable_intr) {\n"
                "\t\tenable_irq(hba->irq);\n"
                "\t\thba->is_irq_enabled = true;\n"
                "\t}\n",
            ),
            # ufs_qcom_hce_enable_notify: propagate power-up error before enabling lane clocks
            (
                "\tcase PRE_CHANGE:\n"
                "\t\tufs_qcom_force_mem_config(hba);\n"
                "\t\tufs_qcom_power_up_sequence(hba);\n",
                "\tcase PRE_CHANGE:\n"
                "\t\tufs_qcom_force_mem_config(hba);\n"
                "\t\terr = ufs_qcom_power_up_sequence(hba);\n"
                "\t\tif (err)\n"
                "\t\t\tbreak;\n",
            ),
            # ufs_qcom_config_vreg: regulator_set_load returns >= 0 on success
            (
                "\t\tret = regulator_set_load(vreg->reg, uA_load);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto out;\n",
                "\t\tret = regulator_set_load(vreg->reg, uA_load);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto out;\n",
            ),
            # add_group_qos: NULL-check get_cpu_device(cpu)
            (
                "static int add_group_qos(struct qos_cpu_group *qcg, enum constraint type)\n"
                "{\n"
                "\tint cpu, err;\n"
                "\tstruct dev_pm_qos_request *qos_req = qcg->qos_req;\n"
                "\n"
                "\tfor_each_cpu(cpu, &qcg->mask) {\n"
                "\t\tdev_dbg(qcg->host->hba->dev, \"%s: cpu: %d | mask: 0x%08x | assoc-qos-req: 0x%08x\\n\",\n"
                "\t\t\t__func__, cpu, qcg->mask, qos_req);\n"
                "\t\tmemset(qos_req, 0,\n"
                "\t\t       sizeof(struct dev_pm_qos_request));\n"
                "\t\terr = dev_pm_qos_add_request(get_cpu_device(cpu),\n",
                "static int add_group_qos(struct qos_cpu_group *qcg, enum constraint type)\n"
                "{\n"
                "\tint cpu, err;\n"
                "\tstruct device *cpu_dev;\n"
                "\tstruct dev_pm_qos_request *qos_req = qcg->qos_req;\n"
                "\n"
                "\tfor_each_cpu(cpu, &qcg->mask) {\n"
                "\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\tif (!cpu_dev)\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\tdev_dbg(qcg->host->hba->dev, \"%s: cpu: %d | mask: 0x%08x | assoc-qos-req: 0x%08x\\n\",\n"
                "\t\t\t__func__, cpu, qcg->mask, qos_req);\n"
                "\t\tmemset(qos_req, 0,\n"
                "\t\t       sizeof(struct dev_pm_qos_request));\n"
                "\t\terr = dev_pm_qos_add_request(cpu_dev,\n",
            ),
            # remove_group_qos: continue removing remaining CPUs and record first error
            (
                "static int remove_group_qos(struct qos_cpu_group *qcg)\n"
                "{\n"
                "\tint err, cpu;\n"
                "\tstruct dev_pm_qos_request *qos_req = qcg->qos_req;\n"
                "\n"
                "\tfor_each_cpu(cpu, &qcg->mask) {\n"
                "\t\tif (!dev_pm_qos_request_active(qos_req)) {\n"
                "\t\t\tqos_req++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\terr = dev_pm_qos_remove_request(qos_req);\n"
                "\t\tif (err < 0)\n"
                "\t\t\treturn err;\n"
                "\t\tqos_req++;\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n",
                "static int remove_group_qos(struct qos_cpu_group *qcg)\n"
                "{\n"
                "\tint err, first_err = 0, cpu;\n"
                "\tstruct dev_pm_qos_request *qos_req = qcg->qos_req;\n"
                "\n"
                "\tif (!qos_req)\n"
                "\t\treturn 0;\n"
                "\tfor_each_cpu(cpu, &qcg->mask) {\n"
                "\t\tif (!dev_pm_qos_request_active(qos_req)) {\n"
                "\t\t\tqos_req++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\terr = dev_pm_qos_remove_request(qos_req);\n"
                "\t\tif (err < 0 && !first_err)\n"
                "\t\t\tfirst_err = err;\n"
                "\t\tqos_req++;\n"
                "\t}\n"
                "\treturn first_err;\n"
                "}\n",
            ),
            # ufs_qcom_get_ib_ab: fix negative index & off-by-one and check num_paths
            (
                "\tif (index > host->qbsd->num_usecase)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tusecase = host->qbsd->usecase;\n",
                "\tif (index < 0 || (unsigned int)index >= host->qbsd->num_usecase)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tusecase = host->qbsd->usecase;\n"
                "\tif (!usecase || usecase[index].num_paths < 2)\n"
                "\t\treturn -EINVAL;\n",
            ),
            # __ufs_qcom_set_bus_vote: fix P0/P1 format-string crash (int err passed to %s)
            (
                "\tif (err) {\n"
                "\t\tdev_err(dev, \"Error: failed setting (%s) bus vote\\n\", err,\n"
                "\t\t\tUFS_DDR);\n"
                "\t\treturn err;\n"
                "\t}\n",
                "\tif (err) {\n"
                "\t\tdev_err(dev, \"Error: failed (%d) setting (%s) bus vote\\n\", err,\n"
                "\t\t\tUFS_DDR);\n"
                "\t\treturn err;\n"
                "\t}\n",
            ),
            (
                "\tif (err) {\n"
                "\t\tdev_err(dev, \"Error: failed setting (%s) bus vote\\n\", err,\n"
                "\t\t\tCPU_UFS);\n"
                "\t\treturn err;\n"
                "\t}\n",
                "\tif (err) {\n"
                "\t\tdev_err(dev, \"Error: failed (%d) setting (%s) bus vote\\n\", err,\n"
                "\t\t\tCPU_UFS);\n"
                "\t\treturn err;\n"
                "\t}\n",
            ),
            # ufs_qcom_get_bus_scale_data: overflow-safe DT vector bounds + devm_kcalloc + be32_to_cpu
            (
                "\tconst uint32_t *vec_arr = NULL;\n"
                "\tbool mem_err = false;\n",
                "\tconst uint32_t *vec_arr = NULL;\n"
                "\tsize_t total_u32 = 0, total_bytes = 0;\n"
                "\tbool mem_err = false;\n",
            ),
            (
                "\tret = of_property_read_u32(of_node, \"qcom,ufs-bus-bw,num-cases\",\n"
                "\t\t&qsd->num_usecase);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"Error: num-usecases not found\\n\");\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tusecase = devm_kzalloc(dev, (sizeof(struct qcom_bus_path) *\n"
                "\t\t\t\t   qsd->num_usecase), GFP_KERNEL);\n"
                "\tif (!usecase)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tret = of_property_read_u32(of_node, \"qcom,ufs-bus-bw,num-paths\",\n"
                "\t\t\t\t   &num_paths);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"Error: num_paths not found\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tvec_arr = of_get_property(of_node, \"qcom,ufs-bus-bw,vectors-KBps\",\n"
                "\t\t\t\t  &len);\n"
                "\tif (vec_arr == NULL) {\n"
                "\t\tpr_err(\"Error: Vector array not found\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < qsd->num_usecase; i++) {\n"
                "\t\tusecase[i].num_paths = num_paths;\n"
                "\t\tusecase[i].vec = devm_kzalloc(dev, num_paths *\n"
                "\t\t\t\t\t      sizeof(struct qcom_bus_vectors),\n"
                "\t\t\t\t\t      GFP_KERNEL);\n"
                "\t\tif (!usecase[i].vec) {\n"
                "\t\t\tmem_err = true;\n"
                "\t\t\tdev_err(dev, \"Error: Failed to alloc mem for vectors\\n\");\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\n"
                "\t\tfor (j = 0; j < num_paths; j++) {\n"
                "\t\t\tuint32_t tab;\n"
                "\t\t\tint idx = ((i * num_paths) + j) * 2;\n"
                "\n"
                "\t\t\ttab = vec_arr[idx];\n"
                "\t\t\tusecase[i].vec[j].ab = ((tab & 0xff000000) >> 24) |\n"
                "\t\t\t\t((tab & 0x00ff0000) >> 8) |\n"
                "\t\t\t\t((tab & 0x0000ff00) << 8) | (tab << 24);\n"
                "\n"
                "\t\t\ttab = vec_arr[idx + 1];\n"
                "\t\t\tusecase[i].vec[j].ib = ((tab & 0xff000000) >> 24) |\n"
                "\t\t\t\t((tab & 0x00ff0000) >> 8) |\n"
                "\t\t\t\t((tab & 0x0000ff00) << 8) | (tab << 24);\n",
                "\tret = of_property_read_u32(of_node, \"qcom,ufs-bus-bw,num-cases\",\n"
                "\t\t&qsd->num_usecase);\n"
                "\tif (ret || !qsd->num_usecase) {\n"
                "\t\tpr_err(\"Error: num-usecases not found\\n\");\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tret = of_property_read_u32(of_node, \"qcom,ufs-bus-bw,num-paths\",\n"
                "\t\t\t\t   &num_paths);\n"
                "\tif (ret || num_paths <= 0) {\n"
                "\t\tpr_err(\"Error: num_paths not found\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tvec_arr = of_get_property(of_node, \"qcom,ufs-bus-bw,vectors-KBps\",\n"
                "\t\t\t\t  &len);\n"
                "\tif (!vec_arr || len <= 0) {\n"
                "\t\tpr_err(\"Error: Vector array not found\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\tif (check_mul_overflow((size_t)qsd->num_usecase, (size_t)num_paths,\n"
                "\t\t\t       &total_u32) ||\n"
                "\t    check_mul_overflow(total_u32, (size_t)2, &total_u32) ||\n"
                "\t    check_mul_overflow(total_u32, sizeof(u32), &total_bytes) ||\n"
                "\t    total_bytes > (size_t)len) {\n"
                "\t\tdev_err(dev, \"Error: Vector array size mismatch\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tusecase = devm_kcalloc(dev, qsd->num_usecase,\n"
                "\t\t\t       sizeof(struct qcom_bus_path), GFP_KERNEL);\n"
                "\tif (!usecase)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tfor (i = 0; i < qsd->num_usecase; i++) {\n"
                "\t\tusecase[i].num_paths = num_paths;\n"
                "\t\tusecase[i].vec = devm_kcalloc(dev, num_paths,\n"
                "\t\t\t\t\t      sizeof(struct qcom_bus_vectors),\n"
                "\t\t\t\t\t      GFP_KERNEL);\n"
                "\t\tif (!usecase[i].vec) {\n"
                "\t\t\tmem_err = true;\n"
                "\t\t\tdev_err(dev, \"Error: Failed to alloc mem for vectors\\n\");\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\n"
                "\t\tfor (j = 0; j < num_paths; j++) {\n"
                "\t\t\tint idx = ((i * num_paths) + j) * 2;\n"
                "\n"
                "\t\t\tusecase[i].vec[j].ab =\n"
                "\t\t\t\tbe32_to_cpu((__force __be32)vec_arr[idx]);\n"
                "\t\t\tusecase[i].vec[j].ib =\n"
                "\t\t\t\tbe32_to_cpu((__force __be32)vec_arr[idx + 1]);\n",
            ),
            # ufs_qcom_pwr_change_notify: guard shift width
            (
                "\t\tval = ~(MAX_U32 << dev_req_params->lane_tx);\n",
                "\t\tval = dev_req_params->lane_tx >= 32 ? MAX_U32 :\n"
                "\t\t\t~(MAX_U32 << dev_req_params->lane_tx);\n",
            ),
            # ufs_qcom_parse_reg_info: of_node_put leak, goto out on regulator_get err & scnprintf
            (
                "\tstruct device_node *np = dev->of_node;\n"
                "\n"
                "\tif (!np) {\n"
                "\t\tdev_err(dev, \"%s: non DT initialization\\n\", __func__);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tsnprintf(prop_name, MAX_PROP_SIZE, \"%s-supply\", name);\n"
                "\tif (!of_parse_phandle(np, prop_name, 0)) {\n"
                "\t\tdev_info(dev, \"%s: Unable to find %s regulator, assuming enabled\\n\",\n"
                "\t\t\t __func__, prop_name);\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tvreg = devm_kzalloc(dev, sizeof(*vreg), GFP_KERNEL);\n"
                "\tif (!vreg)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tvreg->name = name;\n"
                "\n"
                "\tsnprintf(prop_name, MAX_PROP_SIZE, \"%s-max-microamp\", name);\n"
                "\tret = of_property_read_u32(np, prop_name, &vreg->max_uA);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"%s: unable to find %s err %d\\n\",\n"
                "\t\t\t__func__, prop_name, ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tvreg->reg = devm_regulator_get(dev, vreg->name);\n"
                "\tif (IS_ERR(vreg->reg)) {\n"
                "\t\tret = PTR_ERR(vreg->reg);\n"
                "\t\tdev_err(dev, \"%s: %s get failed, err=%d\\n\",\n"
                "\t\t\t__func__, vreg->name, ret);\n"
                "\t}\n"
                "\n"
                "\tsnprintf(prop_name, MAX_PROP_SIZE, \"%s-min-uV\", name);\n",
                "\tstruct device_node *np = dev->of_node;\n"
                "\tstruct device_node *supply_np;\n"
                "\n"
                "\tif (!np) {\n"
                "\t\tdev_err(dev, \"%s: non DT initialization\\n\", __func__);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tscnprintf(prop_name, MAX_PROP_SIZE, \"%s-supply\", name);\n"
                "\tsupply_np = of_parse_phandle(np, prop_name, 0);\n"
                "\tif (!supply_np) {\n"
                "\t\tdev_info(dev, \"%s: Unable to find %s regulator, assuming enabled\\n\",\n"
                "\t\t\t __func__, prop_name);\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tof_node_put(supply_np);\n"
                "\n"
                "\tvreg = devm_kzalloc(dev, sizeof(*vreg), GFP_KERNEL);\n"
                "\tif (!vreg)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tvreg->name = name;\n"
                "\n"
                "\tscnprintf(prop_name, MAX_PROP_SIZE, \"%s-max-microamp\", name);\n"
                "\tret = of_property_read_u32(np, prop_name, &vreg->max_uA);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"%s: unable to find %s err %d\\n\",\n"
                "\t\t\t__func__, prop_name, ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tvreg->reg = devm_regulator_get(dev, vreg->name);\n"
                "\tif (IS_ERR(vreg->reg)) {\n"
                "\t\tret = PTR_ERR(vreg->reg);\n"
                "\t\tdev_err(dev, \"%s: %s get failed, err=%d\\n\",\n"
                "\t\t\t__func__, vreg->name, ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tscnprintf(prop_name, MAX_PROP_SIZE, \"%s-min-uV\", name);\n",
            ),
            # ufs_qcom_query_ioctl: buf_size validation, alloc_len clamping, -EFAULT returns
            (
                "\tint length = 0;\n"
                "\tvoid *data_ptr;\n",
                "\tint length = 0;\n"
                "\tint alloc_len = 0;\n"
                "\tvoid *data_ptr;\n",
            ),
            (
                "\terr = copy_from_user(ioctl_data, buffer,\n"
                "\t\t\t     sizeof(struct ufs_ioctl_query_data));\n"
                "\tif (err) {\n"
                "\t\tdev_err(hba->dev,\n"
                "\t\t\t\"%s: Failed copying buffer from user, err %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\tgoto out_release_mem;\n"
                "\t}\n",
                "\tif (copy_from_user(ioctl_data, buffer,\n"
                "\t\t\t   sizeof(struct ufs_ioctl_query_data))) {\n"
                "\t\tdev_err(hba->dev,\n"
                "\t\t\t\"%s: Failed copying buffer from user\\n\", __func__);\n"
                "\t\terr = -EFAULT;\n"
                "\t\tgoto out_release_mem;\n"
                "\t}\n",
            ),
            (
                "\t\tlength = min_t(int, QUERY_DESC_MAX_SIZE,\n"
                "\t\t\t       ioctl_data->buf_size);\n"
                "\t\tdesc = kzalloc(length, GFP_KERNEL);\n",
                "\t\tif (!ioctl_data->buf_size)\n"
                "\t\t\tgoto out_einval;\n"
                "\t\tlength = min_t(int, QUERY_DESC_MAX_SIZE,\n"
                "\t\t\t       ioctl_data->buf_size);\n"
                "\t\talloc_len = length;\n"
                "\t\tdesc = kzalloc(length, GFP_KERNEL);\n",
            ),
            (
                "\tcase UPIU_QUERY_OPCODE_WRITE_ATTR:\n"
                "\t\terr = copy_from_user(&att,\n"
                "\t\t\t\t     buffer +\n"
                "\t\t\t\t     sizeof(struct ufs_ioctl_query_data),\n"
                "\t\t\t\t     sizeof(u32));\n"
                "\t\tif (err) {\n"
                "\t\t\tdev_err(hba->dev,\n"
                "\t\t\t\t\"%s: Failed copying buffer from user, err %d\\n\",\n"
                "\t\t\t\t__func__, err);\n"
                "\t\t\tgoto out_release_mem;\n"
                "\t\t}\n",
                "\tcase UPIU_QUERY_OPCODE_WRITE_ATTR:\n"
                "\t\tif (copy_from_user(&att,\n"
                "\t\t\t\t   buffer +\n"
                "\t\t\t\t   sizeof(struct ufs_ioctl_query_data),\n"
                "\t\t\t\t   sizeof(u32))) {\n"
                "\t\t\tdev_err(hba->dev,\n"
                "\t\t\t\t\"%s: Failed copying buffer from user\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tgoto out_release_mem;\n"
                "\t\t}\n",
            ),
            (
                "\tcase UPIU_QUERY_OPCODE_READ_DESC:\n"
                "\t\tioctl_data->buf_size = min_t(int, ioctl_data->buf_size, length);\n"
                "\t\tdata_ptr = desc;\n"
                "\t\tbreak;\n",
                "\tcase UPIU_QUERY_OPCODE_READ_DESC:\n"
                "\t\tif (length < 0)\n"
                "\t\t\tlength = 0;\n"
                "\t\telse if (length > alloc_len)\n"
                "\t\t\tlength = alloc_len;\n"
                "\t\tioctl_data->buf_size = min_t(int, ioctl_data->buf_size, length);\n"
                "\t\tdata_ptr = desc;\n"
                "\t\tbreak;\n",
            ),
            (
                "\t/* copy to user */\n"
                "\terr = copy_to_user(buffer, ioctl_data,\n"
                "\t\t\t   sizeof(struct ufs_ioctl_query_data));\n"
                "\tif (err)\n"
                "\t\tdev_err(hba->dev, \"%s: Failed copying back to user.\\n\",\n"
                "\t\t\t__func__);\n"
                "\terr = copy_to_user(buffer + sizeof(struct ufs_ioctl_query_data),\n"
                "\t\t\t   data_ptr, ioctl_data->buf_size);\n"
                "\tif (err)\n"
                "\t\tdev_err(hba->dev, \"%s: err %d copying back to user.\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\tgoto out_release_mem;\n",
                "\t/* copy to user */\n"
                "\tif (copy_to_user(buffer, ioctl_data,\n"
                "\t\t\t sizeof(struct ufs_ioctl_query_data))) {\n"
                "\t\tdev_err(hba->dev, \"%s: Failed copying back to user.\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\terr = -EFAULT;\n"
                "\t\tgoto out_release_mem;\n"
                "\t}\n"
                "\tif (ioctl_data->buf_size &&\n"
                "\t    copy_to_user(buffer + sizeof(struct ufs_ioctl_query_data),\n"
                "\t\t\t data_ptr, ioctl_data->buf_size)) {\n"
                "\t\tdev_err(hba->dev, \"%s: Failed copying payload to user.\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\terr = -EFAULT;\n"
                "\t}\n"
                "\tgoto out_release_mem;\n",
            ),
            # cpu_to_group: NULL check r and use nr_cpu_ids
            (
                "static struct qos_cpu_group *cpu_to_group(struct ufs_qcom_qos_req *r,\n"
                "\t\t\t\t\t  unsigned int cpu)\n"
                "{\n"
                "\tint i;\n"
                "\tstruct qos_cpu_group *g = r->qcg;\n"
                "\n"
                "\tif (cpu > num_possible_cpus())\n"
                "\t\treturn NULL;\n",
                "static struct qos_cpu_group *cpu_to_group(struct ufs_qcom_qos_req *r,\n"
                "\t\t\t\t\t  unsigned int cpu)\n"
                "{\n"
                "\tint i;\n"
                "\tstruct qos_cpu_group *g;\n"
                "\n"
                "\tif (!r || !r->qcg || cpu >= nr_cpu_ids)\n"
                "\t\treturn NULL;\n"
                "\tg = r->qcg;\n",
            ),
            # ufs_qcom_qos_init: reset mask, check return, kcalloc (preserve COS17_UFS_QCOM_QOS_LEAK_FIX)
            (
                "\tfor_each_available_child_of_node(np, group_node) {\n"
                "\t\tof_property_read_u32(group_node, \"mask\", &mask);\n"
                "\t\tqcg->mask.bits[0] = mask;\n"
                "\t\tif (!cpumask_subset(&qcg->mask, cpu_possible_mask)) {\n"
                "\t\t\tdev_err(dev, \"Invalid group mask\\n\");\n"
                "\t\t\tof_node_put(group_node); /* COS17_UFS_QCOM_QOS_LEAK_FIX */\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\n"
                "\t\terr = of_property_count_u32_elems(group_node, \"vote\");\n"
                "\t\tif (err <= 0) {\n"
                "\t\t\tdev_err(dev, \"1 vote is needed, bailing out: %d\\n\",\n"
                "\t\t\t\terr);\n"
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\t\tqcg->votes = kmalloc(sizeof(*qcg->votes) * err, GFP_KERNEL);\n",
                "\tfor_each_available_child_of_node(np, group_node) {\n"
                "\t\tmask = 0;\n"
                "\t\tif (of_property_read_u32(group_node, \"mask\", &mask) || !mask) {\n"
                "\t\t\tdev_err(dev, \"Invalid or missing group mask\\n\");\n"
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\t\tqcg->mask.bits[0] = mask;\n"
                "\t\tif (!cpumask_subset(&qcg->mask, cpu_possible_mask)) {\n"
                "\t\t\tdev_err(dev, \"Invalid group mask\\n\");\n"
                "\t\t\tof_node_put(group_node); /* COS17_UFS_QCOM_QOS_LEAK_FIX */\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\n"
                "\t\terr = of_property_count_u32_elems(group_node, \"vote\");\n"
                "\t\tif (err <= 0) {\n"
                "\t\t\tdev_err(dev, \"1 vote is needed, bailing out: %d\\n\",\n"
                "\t\t\t\terr);\n"
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\t\tqcg->votes = kcalloc(err, sizeof(*qcg->votes), GFP_KERNEL);\n",
            ),
            # ufs_qcom_init: prevent negative hba->dev->id underflow on ufs_qcom_hosts[]
            (
                "\tif (hba->dev->id < MAX_UFS_QCOM_HOSTS)\n"
                "\t\tufs_qcom_hosts[hba->dev->id] = host;\n",
                "\tif (hba->dev->id >= 0 && hba->dev->id < MAX_UFS_QCOM_HOSTS)\n"
                "\t\tufs_qcom_hosts[hba->dev->id] = host;\n",
            ),
            # power_mode_show: bounds-check names[]
            (
                "\t\tnames[hba->pwr_info.pwr_rx],\n"
                "\t\tnames[hba->pwr_info.pwr_tx],\n",
                "\t\thba->pwr_info.pwr_rx < ARRAY_SIZE(names) ?\n"
                "\t\t\tnames[hba->pwr_info.pwr_rx] : \"INVALID MODE\",\n"
                "\t\thba->pwr_info.pwr_tx < ARRAY_SIZE(names) ?\n"
                "\t\t\tnames[hba->pwr_info.pwr_tx] : \"INVALID MODE\",\n",
            ),
            # ufs_qcom_remove: fix P0/P1 NULL deref when host->ufs_qos == NULL + free QoS resources
            (
                "\tstruct ufs_qcom_qos_req *r = host->ufs_qos;\n"
                "\tstruct qos_cpu_group *qcg = r->qcg;\n"
                "\tint i;\n"
                "\n"
                "\tpm_runtime_get_sync(&(pdev)->dev);\n"
                "\tfor (i = 0; i < r->num_groups; i++, qcg++)\n"
                "\t\tremove_group_qos(qcg);\n"
                "\tufshcd_remove(hba);\n",
                "\tstruct ufs_qcom_qos_req *r = host->ufs_qos;\n"
                "\tstruct qos_cpu_group *qcg;\n"
                "\tint i;\n"
                "\n"
                "\tpm_runtime_get_sync(&(pdev)->dev);\n"
                "\tif (r) {\n"
                "\t\tif (r->workq)\n"
                "\t\t\tdestroy_workqueue(r->workq);\n"
                "\t\tif (r->qcg) {\n"
                "\t\t\tfor (i = 0, qcg = r->qcg; i < r->num_groups; i++, qcg++) {\n"
                "\t\t\t\tremove_group_qos(qcg);\n"
                "\t\t\t\tkfree(qcg->qos_req);\n"
                "\t\t\t\tkfree(qcg->votes);\n"
                "\t\t\t}\n"
                "\t\t\tkfree(r->qcg);\n"
                "\t\t}\n"
                "\t\tkfree(r);\n"
                "\t\thost->ufs_qos = NULL;\n"
                "\t}\n"
                "\tufshcd_remove(hba);\n",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/scsi/ufs/ufshcd.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/scsi/ufs/ufshcd.c",
        "/* COS17_R12_W1_UFSHCD_FIX */",
        "ufshcd.c UTF-16 OOB, desc_param OOB, init crypto leak, devfreq empty, shift UB & cleanup fixes",
        [
            # ufshcd_print_pwr_info: bounds-check names[]
            (
                "\t\t names[hba->pwr_info.pwr_rx],\n"
                "\t\t names[hba->pwr_info.pwr_tx],\n",
                "\t\t hba->pwr_info.pwr_rx < ARRAY_SIZE(names) ? /* COS17_R12_W1_UFSHCD_FIX */\n"
                "\t\t\tnames[hba->pwr_info.pwr_rx] : \"INVALID MODE\",\n"
                "\t\t hba->pwr_info.pwr_tx < ARRAY_SIZE(names) ?\n"
                "\t\t\tnames[hba->pwr_info.pwr_tx] : \"INVALID MODE\",\n",
            ),
            # ufshcd_utrl_clear / ufshcd_utmrl_clear: unsigned shift
            (
                "\tif (hba->quirks & UFSHCI_QUIRK_BROKEN_REQ_LIST_CLR)\n"
                "\t\tufshcd_writel(hba, (1 << pos), REG_UTP_TRANSFER_REQ_LIST_CLEAR);\n"
                "\telse\n"
                "\t\tufshcd_writel(hba, ~(1 << pos),\n"
                "\t\t\t\tREG_UTP_TRANSFER_REQ_LIST_CLEAR);\n",
                "\tif (hba->quirks & UFSHCI_QUIRK_BROKEN_REQ_LIST_CLR)\n"
                "\t\tufshcd_writel(hba, (1U << pos), REG_UTP_TRANSFER_REQ_LIST_CLEAR);\n"
                "\telse\n"
                "\t\tufshcd_writel(hba, ~(1U << pos),\n"
                "\t\t\t\tREG_UTP_TRANSFER_REQ_LIST_CLEAR);\n",
            ),
            (
                "\tif (hba->quirks & UFSHCI_QUIRK_BROKEN_REQ_LIST_CLR)\n"
                "\t\tufshcd_writel(hba, (1 << pos), REG_UTP_TASK_REQ_LIST_CLEAR);\n"
                "\telse\n"
                "\t\tufshcd_writel(hba, ~(1 << pos), REG_UTP_TASK_REQ_LIST_CLEAR);\n",
                "\tif (hba->quirks & UFSHCI_QUIRK_BROKEN_REQ_LIST_CLR)\n"
                "\t\tufshcd_writel(hba, (1U << pos), REG_UTP_TASK_REQ_LIST_CLEAR);\n"
                "\telse\n"
                "\t\tufshcd_writel(hba, ~(1U << pos), REG_UTP_TASK_REQ_LIST_CLEAR);\n",
            ),
            # ufshcd_set_clk_freq: move clk_get_rate inside !IS_ERR_OR_NULL
            (
                "\t\t\t\tclki->curr_freq = clki->min_freq;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tdev_dbg(hba->dev, \"%s: clk: %s, rate: %lu\\n\", __func__,\n"
                "\t\t\t\tclki->name, clk_get_rate(clki->clk));\n"
                "\t}\n",
                "\t\t\t\tclki->curr_freq = clki->min_freq;\n"
                "\t\t\t}\n"
                "\t\t\tdev_dbg(hba->dev, \"%s: clk: %s, rate: %lu\\n\", __func__,\n"
                "\t\t\t\t\tclki->name, clk_get_rate(clki->clk));\n"
                "\t\t}\n"
                "\t}\n",
            ),
            # ufshcd_devfreq_target: check list_empty & clki->clk before deref
            (
                "\tif (!ufshcd_is_clkscaling_supported(hba))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tclki = list_first_entry(&hba->clk_list_head, struct ufs_clk_info, list);\n"
                "\t/* Override with the closest supported frequency */\n"
                "\t*freq = (unsigned long) clk_round_rate(clki->clk, *freq);\n",
                "\tif (!ufshcd_is_clkscaling_supported(hba))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (list_empty(clk_list))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tclki = list_first_entry(clk_list, struct ufs_clk_info, list);\n"
                "\tif (IS_ERR_OR_NULL(clki->clk))\n"
                "\t\treturn 0;\n"
                "\t/* Override with the closest supported frequency */\n"
                "\t*freq = (unsigned long) clk_round_rate(clki->clk, *freq);\n",
            ),
            # ufshcd_devfreq_get_dev_status: check list_empty before list_first_entry
            (
                "\tif (!scaling->window_start_t)\n"
                "\t\tgoto start_window;\n"
                "\n"
                "\tclki = list_first_entry(clk_list, struct ufs_clk_info, list);\n",
                "\tif (!scaling->window_start_t || list_empty(clk_list))\n"
                "\t\tgoto start_window;\n"
                "\n"
                "\tclki = list_first_entry(clk_list, struct ufs_clk_info, list);\n",
            ),
            # ufshcd_devfreq_remove: guard list_empty before list_first_entry
            (
                "\tclki = list_first_entry(clk_list, struct ufs_clk_info, list);\n"
                "\tdev_pm_opp_remove(hba->dev, clki->min_freq);\n"
                "\tdev_pm_opp_remove(hba->dev, clki->max_freq);\n",
                "\tif (!list_empty(clk_list)) {\n"
                "\t\tclki = list_first_entry(clk_list, struct ufs_clk_info, list);\n"
                "\t\tdev_pm_opp_remove(hba->dev, clki->min_freq);\n"
                "\t\tdev_pm_opp_remove(hba->dev, clki->max_freq);\n"
                "\t}\n",
            ),
            # ufshcd_init/exit_clk_scaling & gating: scnprintf + NULL workq guards
            (
                "\tsnprintf(wq_name, sizeof(wq_name), \"ufs_clkscaling_%d\",\n"
                "\t\t hba->host->host_no);\n",
                "\tscnprintf(wq_name, sizeof(wq_name), \"ufs_clkscaling_%d\",\n"
                "\t\t hba->host->host_no);\n",
            ),
            (
                "\tdestroy_workqueue(hba->clk_scaling.workq);\n",
                "\tif (hba->clk_scaling.workq)\n"
                "\t\tdestroy_workqueue(hba->clk_scaling.workq);\n",
            ),
            (
                "\tsnprintf(wq_name, ARRAY_SIZE(wq_name), \"ufs_clk_gating_%d\",\n"
                "\t\t hba->host->host_no);\n",
                "\tscnprintf(wq_name, sizeof(wq_name), \"ufs_clk_gating_%d\",\n"
                "\t\t hba->host->host_no);\n",
            ),
            (
                "\tdestroy_workqueue(hba->clk_gating.clk_gating_workq);\n",
                "\tif (hba->clk_gating.clk_gating_workq)\n"
                "\t\tdestroy_workqueue(hba->clk_gating.clk_gating_workq);\n",
            ),
            # ufshcd_send_command: unsigned shift for tag 31
            (
                "\tufshcd_writel(hba, 1 << task_tag, REG_UTP_TRANSFER_REQ_DOOR_BELL);\n",
                "\tufshcd_writel(hba, 1U << task_tag, REG_UTP_TRANSFER_REQ_DOOR_BELL);\n",
            ),
            # ufshcd_prepare_utp_query_req_upiu: guard descriptor & len
            (
                "\t/* Copy the Descriptor */\n"
                "\tif (query->request.upiu_req.opcode == UPIU_QUERY_OPCODE_WRITE_DESC)\n"
                "\t\tmemcpy(ucd_req_ptr + 1, query->descriptor, len);\n",
                "\t/* Copy the Descriptor */\n"
                "\tif (query->request.upiu_req.opcode == UPIU_QUERY_OPCODE_WRITE_DESC &&\n"
                "\t    query->descriptor && len <= QUERY_DESC_MAX_SIZE)\n"
                "\t\tmemcpy(ucd_req_ptr + 1, query->descriptor, len);\n",
            ),
            # ufshcd_clear_cmd: unsigned shift
            (
                "ufshcd_clear_cmd(struct ufs_hba *hba, int tag)\n"
                "{\n"
                "\tint err = 0;\n"
                "\tunsigned long flags;\n"
                "\tu32 mask = 1 << tag;\n",
                "ufshcd_clear_cmd(struct ufs_hba *hba, int tag)\n"
                "{\n"
                "\tint err = 0;\n"
                "\tunsigned long flags;\n"
                "\tu32 mask = 1U << tag;\n",
            ),
            # ufshcd_read_desc_param: prevent silent success on !buff_len & OOB memcpy
            (
                "\tif (ret || !buff_len) {\n"
                "\t\tdev_err(hba->dev, \"%s: Failed to get full descriptor length\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tif (ret || !buff_len) {\n"
                "\t\tdev_err(hba->dev, \"%s: Failed to get full descriptor length\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn ret ? ret : -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\t/* Sanity check */\n"
                "\tif (desc_buf[QUERY_DESC_DESC_TYPE_OFFSET] != desc_id) {\n"
                "\t\tdev_err(hba->dev, \"%s: invalid desc_id %d in descriptor header\",\n"
                "\t\t\t__func__, desc_buf[QUERY_DESC_DESC_TYPE_OFFSET]);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\t/* Check wherher we will not copy more data, than available */\n"
                "\tif (is_kmalloc && param_size > buff_len)\n"
                "\t\tparam_size = buff_len;\n"
                "\n"
                "\tif (is_kmalloc)\n"
                "\t\tmemcpy(param_read_buf, &desc_buf[param_offset], param_size);\n",
                "\t/* Sanity check */\n"
                "\tif (buff_len < QUERY_DESC_HDR_SIZE ||\n"
                "\t    desc_buf[QUERY_DESC_DESC_TYPE_OFFSET] != desc_id) {\n"
                "\t\tdev_err(hba->dev, \"%s: invalid desc_id in descriptor header\",\n"
                "\t\t\t__func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\t/* Check whether we will not copy more data, than available */\n"
                "\tif (is_kmalloc) {\n"
                "\t\tif (param_offset >= buff_len) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tif (param_size > buff_len - param_offset)\n"
                "\t\t\tparam_size = buff_len - param_offset;\n"
                "\t\tmemcpy(param_read_buf, &desc_buf[param_offset], param_size);\n"
                "\t}\n",
            ),
            # ufshcd_read_string_desc: fix 2x slab OOB read (bytes passed instead of UTF-16 chars)
            (
                "\t\tret = utf16s_to_utf8s(uc_str->uc,\n"
                "\t\t\t\t      uc_str->len - QUERY_DESC_HDR_SIZE,\n"
                "\t\t\t\t      UTF16_BIG_ENDIAN, str, ascii_len - 1);\n"
                "\n"
                "\t\t/* replace non-printable or non-ASCII characters with spaces */\n"
                "\t\tfor (i = 0; i < ret; i++)\n"
                "\t\t\tstr[i] = ufshcd_remove_non_printable(str[i]);\n"
                "\n"
                "\t\tstr[ret++] = '\\0';\n",
                "\t\tret = utf16s_to_utf8s(uc_str->uc,\n"
                "\t\t\t\t      (uc_str->len - QUERY_DESC_HDR_SIZE) / 2,\n"
                "\t\t\t\t      UTF16_BIG_ENDIAN, str, ascii_len - 1);\n"
                "\t\tif (ret < 0 || ret >= ascii_len)\n"
                "\t\t\tret = 0;\n"
                "\n"
                "\t\t/* replace non-printable or non-ASCII characters with spaces */\n"
                "\t\tfor (i = 0; i < ret; i++)\n"
                "\t\t\tstr[i] = ufshcd_remove_non_printable(str[i]);\n"
                "\n"
                "\t\tstr[ret++] = '\\0';\n",
            ),
            # ufshcd_transfer_rsp_status: avoid sign-extension on tag 31
            (
                "\t\tufshcd_print_trs(hba, 1 << lrbp->task_tag, true);\n",
                "\t\tufshcd_print_trs(hba, 1UL << lrbp->task_tag, true);\n",
            ),
            # ufshcd_clear_tm_cmd & __ufshcd_issue_tm_cmd: unsigned shifts
            (
                "static int ufshcd_clear_tm_cmd(struct ufs_hba *hba, int tag)\n"
                "{\n"
                "\tint err = 0;\n"
                "\tu32 mask = 1 << tag;\n",
                "static int ufshcd_clear_tm_cmd(struct ufs_hba *hba, int tag)\n"
                "{\n"
                "\tint err = 0;\n"
                "\tu32 mask = 1U << tag;\n",
            ),
            (
                "\tufshcd_writel(hba, 1 << task_tag, REG_UTP_TASK_REQ_DOOR_BELL);\n",
                "\tufshcd_writel(hba, 1U << task_tag, REG_UTP_TASK_REQ_DOOR_BELL);\n",
            ),
            # ufshcd_issue_devman_upiu_cmd: guard buff_len & QUERY_DESC_MAX_SIZE
            (
                "\tif (desc_buff && desc_op == UPIU_QUERY_OPCODE_WRITE_DESC) {\n"
                "\t\t/* The Data Segment Area is optional depending upon the query\n"
                "\t\t * function value. for WRITE DESCRIPTOR, the data segment\n"
                "\t\t * follows right after the tsf.\n"
                "\t\t */\n"
                "\t\tmemcpy(lrbp->ucd_req_ptr + 1, desc_buff, *buff_len);\n"
                "\t\t*buff_len = 0;\n"
                "\t}\n",
                "\tif (desc_buff && desc_op == UPIU_QUERY_OPCODE_WRITE_DESC) {\n"
                "\t\t/* The Data Segment Area is optional depending upon the query\n"
                "\t\t * function value. for WRITE DESCRIPTOR, the data segment\n"
                "\t\t * follows right after the tsf.\n"
                "\t\t */\n"
                "\t\tif (!buff_len || *buff_len < 0 ||\n"
                "\t\t    *buff_len > QUERY_DESC_MAX_SIZE) {\n"
                "\t\t\tblk_put_request(req);\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t\tgoto out_unlock;\n"
                "\t\t}\n"
                "\t\tmemcpy(lrbp->ucd_req_ptr + 1, desc_buff, *buff_len);\n"
                "\t\t*buff_len = 0;\n"
                "\t}\n",
            ),
            (
                "\t\tif (*buff_len >= resp_len) {\n"
                "\t\t\tmemcpy(desc_buff, descp, resp_len);\n"
                "\t\t\t*buff_len = resp_len;\n"
                "\t\t} else {\n"
                "\t\t\tdev_warn(hba->dev, \"rsp size is bigger than buffer\");\n"
                "\t\t\t*buff_len = 0;\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t}\n",
                "\t\tif (!buff_len || resp_len > QUERY_DESC_MAX_SIZE) {\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t} else if (*buff_len >= resp_len) {\n"
                "\t\t\tmemcpy(desc_buff, descp, resp_len);\n"
                "\t\t\t*buff_len = resp_len;\n"
                "\t\t} else {\n"
                "\t\t\tdev_warn(hba->dev, \"rsp size is bigger than buffer\");\n"
                "\t\t\t*buff_len = 0;\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t}\n",
            ),
            # ufshcd_abort: unsigned/unsigned-long shifts for tag 31
            (
                "\tif (!(reg & (1 << tag))) {\n"
                "\t\tdev_err(hba->dev,\n"
                "\t\t\"%s: cmd was completed, but without a notifying intr, tag = %d\",\n",
                "\tif (!(reg & (1U << tag))) {\n"
                "\t\tdev_err(hba->dev,\n"
                "\t\t\"%s: cmd was completed, but without a notifying intr, tag = %d\",\n",
            ),
            (
                "\t\tufshcd_print_trs(hba, 1 << tag, true);\n",
                "\t\tufshcd_print_trs(hba, 1UL << tag, true);\n",
            ),
            (
                "\t\tufshcd_print_trs(hba, 1 << tag, false);\n",
                "\t\tufshcd_print_trs(hba, 1UL << tag, false);\n",
            ),
            (
                "\t\t\tif (reg & (1 << tag)) {\n",
                "\t\t\tif (reg & (1U << tag)) {\n",
            ),
            # ufshcd_find_max_sup_active_icc_level & ufshcd_set_active_icc_lvl: bounds checks
            (
                "\tif (hba->vreg_info.vcc && hba->vreg_info.vcc->max_uA)\n"
                "\t\ticc_level = ufshcd_get_max_icc_level(\n"
                "\t\t\t\thba->vreg_info.vcc->max_uA,\n"
                "\t\t\t\tPOWER_DESC_MAX_ACTV_ICC_LVLS - 1,\n"
                "\t\t\t\t&desc_buf[PWR_DESC_ACTIVE_LVLS_VCC_0]);\n"
                "\n"
                "\tif (hba->vreg_info.vccq && hba->vreg_info.vccq->max_uA)\n"
                "\t\ticc_level = ufshcd_get_max_icc_level(\n"
                "\t\t\t\thba->vreg_info.vccq->max_uA,\n"
                "\t\t\t\ticc_level,\n"
                "\t\t\t\t&desc_buf[PWR_DESC_ACTIVE_LVLS_VCCQ_0]);\n"
                "\n"
                "\tif (hba->vreg_info.vccq2 && hba->vreg_info.vccq2->max_uA)\n"
                "\t\ticc_level = ufshcd_get_max_icc_level(\n"
                "\t\t\t\thba->vreg_info.vccq2->max_uA,\n"
                "\t\t\t\ticc_level,\n"
                "\t\t\t\t&desc_buf[PWR_DESC_ACTIVE_LVLS_VCCQ2_0]);\n",
                "\tif (len < PWR_DESC_ACTIVE_LVLS_VCCQ2_0 +\n"
                "\t\t  2 * POWER_DESC_MAX_ACTV_ICC_LVLS) {\n"
                "\t\tdev_err(hba->dev,\n"
                "\t\t\t\"%s: Power descriptor too short (%d)\", __func__, len);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (hba->vreg_info.vcc && hba->vreg_info.vcc->max_uA)\n"
                "\t\ticc_level = ufshcd_get_max_icc_level(\n"
                "\t\t\t\thba->vreg_info.vcc->max_uA,\n"
                "\t\t\t\tPOWER_DESC_MAX_ACTV_ICC_LVLS - 1,\n"
                "\t\t\t\t&desc_buf[PWR_DESC_ACTIVE_LVLS_VCC_0]);\n"
                "\n"
                "\tif (hba->vreg_info.vccq && hba->vreg_info.vccq->max_uA)\n"
                "\t\ticc_level = ufshcd_get_max_icc_level(\n"
                "\t\t\t\thba->vreg_info.vccq->max_uA,\n"
                "\t\t\t\ticc_level,\n"
                "\t\t\t\t&desc_buf[PWR_DESC_ACTIVE_LVLS_VCCQ_0]);\n"
                "\n"
                "\tif (hba->vreg_info.vccq2 && hba->vreg_info.vccq2->max_uA)\n"
                "\t\ticc_level = ufshcd_get_max_icc_level(\n"
                "\t\t\t\thba->vreg_info.vccq2->max_uA,\n"
                "\t\t\t\ticc_level,\n"
                "\t\t\t\t&desc_buf[PWR_DESC_ACTIVE_LVLS_VCCQ2_0]);\n",
            ),
            (
                "\tint buff_len = hba->desc_size.pwr_desc;\n"
                "\tu8 *desc_buf;\n"
                "\tu32 icc_level;\n"
                "\n"
                "\tdesc_buf = kmalloc(buff_len, GFP_KERNEL);\n",
                "\tint buff_len = hba->desc_size.pwr_desc;\n"
                "\tu8 *desc_buf;\n"
                "\tu32 icc_level;\n"
                "\n"
                "\tif (buff_len <= 0)\n"
                "\t\treturn;\n"
                "\tdesc_buf = kzalloc(buff_len, GFP_KERNEL);\n",
            ),
            # ufshcd_set_low_vcc_level: NULL vreg guard & check sleep/disable/enable errors
            (
                "\tif (!vreg->low_voltage_sup || vreg->low_voltage_active)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* Put the device in sleep before lowering VCC level */\n"
                "\tret = ufshcd_set_dev_pwr_mode(hba, UFS_SLEEP_PWR_MODE);\n"
                "\n"
                "\t/* Switch off VCC before switching it ON at 2.5v */\n"
                "\tret = ufshcd_disable_vreg(hba->dev, vreg);\n"
                "\t/* add ~2ms delay before renabling VCC at lower voltage */\n"
                "\tusleep_range(2000, 2100);\n"
                "\t/* Now turn back VCC ON at low voltage */\n"
                "\tvreg->low_voltage_active = true;\n"
                "\tret = ufshcd_enable_vreg(hba->dev, vreg);\n"
                "\n"
                "\t/* Bring the device in active now */\n"
                "\tret = ufshcd_set_dev_pwr_mode(hba, UFS_ACTIVE_PWR_MODE);\n",
                "\tif (!vreg || !vreg->low_voltage_sup || vreg->low_voltage_active)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* Put the device in sleep before lowering VCC level */\n"
                "\tret = ufshcd_set_dev_pwr_mode(hba, UFS_SLEEP_PWR_MODE);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\t/* Switch off VCC before switching it ON at 2.5v */\n"
                "\tret = ufshcd_disable_vreg(hba->dev, vreg);\n"
                "\tif (ret)\n"
                "\t\tgoto wake_dev;\n"
                "\t/* add ~2ms delay before renabling VCC at lower voltage */\n"
                "\tusleep_range(2000, 2100);\n"
                "\t/* Now turn back VCC ON at low voltage */\n"
                "\tvreg->low_voltage_active = true;\n"
                "\tret = ufshcd_enable_vreg(hba->dev, vreg);\n"
                "\tif (ret) {\n"
                "\t\tvreg->low_voltage_active = false;\n"
                "\t\tufshcd_enable_vreg(hba->dev, vreg);\n"
                "\t}\n"
                "\n"
                "wake_dev:\n"
                "\t/* Bring the device in active now */\n"
                "\tif (!ret)\n"
                "\t\tret = ufshcd_set_dev_pwr_mode(hba, UFS_ACTIVE_PWR_MODE);\n"
                "\telse\n"
                "\t\tufshcd_set_dev_pwr_mode(hba, UFS_ACTIVE_PWR_MODE);\n",
            ),
            # ufshcd_scsi_add_wlus: clear dangling sdev_ufs_device
            (
                "remove_sdev_ufs_device:\n"
                "\tscsi_remove_device(hba->sdev_ufs_device);\n",
                "remove_sdev_ufs_device:\n"
                "\tscsi_remove_device(hba->sdev_ufs_device);\n"
                "\thba->sdev_ufs_device = NULL;\n",
            ),
            # ufshcd_wb_probe: initialize d_lu_wb_buf_alloc & guard WB descriptor offsets
            (
                "\tu32 d_lu_wb_buf_alloc;\n",
                "\tu32 d_lu_wb_buf_alloc = 0;\n",
            ),
            (
                "\tif (hba->desc_size.dev_desc < DEVICE_DESC_PARAM_EXT_UFS_FEATURE_SUP + 4)\n"
                "\t\tgoto wb_disabled;\n",
                "\tif (hba->desc_size.dev_desc <\n"
                "\t    DEVICE_DESC_PARAM_WB_SHARED_ALLOC_UNITS + 4)\n"
                "\t\tgoto wb_disabled;\n",
            ),
            # ufs_get_device_desc: kzalloc & check dev_desc length before indexing
            (
                "\tdesc_buf = kmalloc(buff_len, GFP_KERNEL);\n"
                "\tif (!desc_buf) {\n"
                "\t\terr = -ENOMEM;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\terr = ufshcd_read_device_desc(hba, desc_buf, hba->desc_size.dev_desc);\n"
                "\tif (err) {\n"
                "\t\tdev_err(hba->dev, \"%s: Failed reading Device Desc. err = %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\tgoto out;\n"
                "\t}\n",
                "\tif (hba->desc_size.dev_desc <= DEVICE_DESC_PARAM_PRDCT_NAME) {\n"
                "\t\terr = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tdesc_buf = kzalloc(buff_len, GFP_KERNEL);\n"
                "\tif (!desc_buf) {\n"
                "\t\terr = -ENOMEM;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\terr = ufshcd_read_device_desc(hba, desc_buf, hba->desc_size.dev_desc);\n"
                "\tif (err) {\n"
                "\t\tdev_err(hba->dev, \"%s: Failed reading Device Desc. err = %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\tgoto out;\n"
                "\t}\n",
            ),
            # ufshcd_set_dev_ref_clk: prevent OOB on ufs_ref_clk_freqs[REF_CLK_FREQ_INVAL]
            (
                "\tu32 freq = hba->dev_ref_clk_freq;\n"
                "\n"
                "\terr = ufshcd_query_attr_retry(hba, UPIU_QUERY_OPCODE_READ_ATTR,\n",
                "\tu32 freq = hba->dev_ref_clk_freq;\n"
                "\n"
                "\tif (freq >= ARRAY_SIZE(ufs_ref_clk_freqs) - 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\terr = ufshcd_query_attr_retry(hba, UPIU_QUERY_OPCODE_READ_ATTR,\n",
            ),
            # __ufshcd_setup_clocks: keep clki->enabled in sync on rollback
            (
                "\t\tlist_for_each_entry(clki, head, list) {\n"
                "\t\t\tif (!IS_ERR_OR_NULL(clki->clk) && clki->enabled)\n"
                "\t\t\t\tclk_disable_unprepare(clki->clk);\n"
                "\t\t}\n",
                "\t\tlist_for_each_entry(clki, head, list) {\n"
                "\t\t\tif (!IS_ERR_OR_NULL(clki->clk) && clki->enabled) {\n"
                "\t\t\t\tclk_disable_unprepare(clki->clk);\n"
                "\t\t\t\tclki->enabled = false;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            # ufshcd_remove: cancel pending works before tearing down host/workqueue
            (
                "\tufs_bsg_remove(hba);\n"
                "\tufs_sysfs_remove_nodes(hba->dev);\n",
                "\tcancel_delayed_work_sync(&hba->rpm_dev_flush_recheck_work);\n"
                "\tufs_bsg_remove(hba);\n"
                "\tufs_sysfs_remove_nodes(hba->dev);\n",
            ),
            (
                "\tdestroy_workqueue(hba->eh_wq);\n"
                "\t/* disable interrupts */\n",
                "\tcancel_work_sync(&hba->eeh_work);\n"
                "\tdestroy_workqueue(hba->eh_wq);\n"
                "\t/* disable interrupts */\n",
            ),
            # ufshcd_init: scnprintf + fix queue/tagset leak on ufshcd_hba_init_crypto failure
            (
                "\tsnprintf(eh_wq_name, sizeof(eh_wq_name), \"ufs_eh_wq_%d\",\n"
                "\t\t hba->host->host_no);\n",
                "\tscnprintf(eh_wq_name, sizeof(eh_wq_name), \"ufs_eh_wq_%d\",\n"
                "\t\t hba->host->host_no);\n",
            ),
            (
                "\terr = ufshcd_hba_init_crypto(hba);\n"
                "\tif (err) {\n"
                "\t\tdev_err(hba->dev, \"crypto setup failed\\n\");\n"
                "\t\tgoto out_remove_scsi_host;\n"
                "\t}\n",
                "\terr = ufshcd_hba_init_crypto(hba);\n"
                "\tif (err) {\n"
                "\t\tdev_err(hba->dev, \"crypto setup failed\\n\");\n"
                "\t\tgoto free_tmf_queue;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/phy/qualcomm/phy-qcom-ufs.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/phy/qualcomm/phy-qcom-ufs.c",
        "/* COS17_R12_W1_PHY_QCOM_UFS_FIX */",
        "phy-qcom-ufs.c -EINVAL, reset error bail, of_node_put leak, ERR_PTR clear, dump_regs & power_off unwind",
        [
            (
                "#include \"phy-qcom-ufs-i.h\"\n",
                "#include <linux/of.h> /* COS17_R12_W1_PHY_QCOM_UFS_FIX */\n"
                "#include \"phy-qcom-ufs-i.h\"\n",
            ),
            (
                "\tif (!tbl_A) {\n"
                "\t\tdev_err(dev, \"%s: tbl_A is NULL\\n\", __func__);\n"
                "\t\tret = EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n",
                "\tif (!tbl_A) {\n"
                "\t\tdev_err(dev, \"%s: tbl_A is NULL\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n",
            ),
            (
                "\t\tif (!tbl_B) {\n"
                "\t\t\tdev_err(dev, \"%s: tbl_B is NULL\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\tret = EINVAL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
                "\t\tif (!tbl_B) {\n"
                "\t\t\tdev_err(dev, \"%s: tbl_B is NULL\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
            ),
            (
                "\tret = reset_control_deassert(ufs_qcom_phy->ufs_reset);\n"
                "\tif (ret)\n"
                "\t\tdev_err(dev, \"Failed to deassert UFS PHY reset %d\\n\", ret);\n",
                "\tret = reset_control_deassert(ufs_qcom_phy->ufs_reset);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"Failed to deassert UFS PHY reset %d\\n\", ret);\n"
                "\t\tgoto out;\n"
                "\t}\n",
            ),
            (
                "\tchar prop_name[MAX_PROP_NAME];\n"
                "\n"
                "\tif (dev->of_node) {\n"
                "\t\tsnprintf(prop_name, MAX_PROP_NAME, \"%s-supply\", name);\n"
                "\t\tif (!of_parse_phandle(dev->of_node, prop_name, 0)) {\n"
                "\t\t\tdev_dbg(dev, \"No vreg data found for %s\\n\", prop_name);\n"
                "\t\t\treturn -ENODATA;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tvreg->name = name;\n"
                "\tvreg->reg = devm_regulator_get(dev, name);\n"
                "\tif (IS_ERR(vreg->reg)) {\n"
                "\t\terr = PTR_ERR(vreg->reg);\n"
                "\t\tdev_err(dev, \"failed to get %s, %d\\n\", name, err);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (dev->of_node) {\n"
                "\t\tsnprintf(prop_name, MAX_PROP_NAME, \"%s-max-microamp\", name);\n",
                "\tchar prop_name[MAX_PROP_NAME];\n"
                "\tstruct device_node *supply_np;\n"
                "\n"
                "\tif (dev->of_node) {\n"
                "\t\tscnprintf(prop_name, MAX_PROP_NAME, \"%s-supply\", name);\n"
                "\t\tsupply_np = of_parse_phandle(dev->of_node, prop_name, 0);\n"
                "\t\tif (!supply_np) {\n"
                "\t\t\tdev_dbg(dev, \"No vreg data found for %s\\n\", prop_name);\n"
                "\t\t\treturn -ENODATA;\n"
                "\t\t}\n"
                "\t\tof_node_put(supply_np);\n"
                "\t}\n"
                "\n"
                "\tvreg->name = name;\n"
                "\tvreg->reg = devm_regulator_get(dev, name);\n"
                "\tif (IS_ERR(vreg->reg)) {\n"
                "\t\terr = PTR_ERR(vreg->reg);\n"
                "\t\tvreg->reg = NULL;\n"
                "\t\tdev_err(dev, \"failed to get %s, %d\\n\", name, err);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (dev->of_node) {\n"
                "\t\tscnprintf(prop_name, MAX_PROP_NAME, \"%s-max-microamp\", name);\n",
            ),
            (
                "out_disable_phy:\n"
                "\tufs_qcom_phy_disable_vreg(dev, &phy_common->vdda_phy);\n",
                "out_disable_phy:\n"
                "\tphy_common->phy_spec_ops->power_control(phy_common, false);\n"
                "\tufs_qcom_phy_disable_vreg(dev, &phy_common->vdda_phy);\n",
            ),
            (
                "\tif (offset % 4 != 0 || len % 4 != 0) /* keep readl happy */\n"
                "\t\treturn -EINVAL;\n",
                "\tif (offset < 0 || len <= 0 || offset % 4 != 0 || len % 4 != 0)\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/phy/qualcomm/phy-qcom-ufs-qrbtc-sdm845.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/phy/qualcomm/phy-qcom-ufs-qrbtc-sdm845.c",
        "/* COS17_R12_W1_PHY_QRBTC_FIX */",
        "phy-qcom-ufs-qrbtc-sdm845.c missing %d format specifier in dev_err",
        [
            (
                "\tif (ret)\n"
                "\t\tdev_err(phy_common->dev, \"Failed to get reset control\\n\", ret);\n",
                "\tif (ret) /* COS17_R12_W1_PHY_QRBTC_FIX */\n"
                "\t\tdev_err(phy_common->dev, \"Failed to get reset control: %d\\n\", ret);\n",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/mmc/host/cqhci-crypto-qti.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/mmc/host/cqhci-crypto-qti.c",
        "/* COS17_R12_W1_CQHCI_CRYPTO_QTI_FIX */",
        "cqhci-crypto-qti.c -ENOMEM on ioremap NULL, num_crypto_cap guard, init failure & recovery NULL ksm",
        [
            (
                "\thost->crypto_cfg_register =\n"
                "\t\t(u32)host->crypto_capabilities.config_array_ptr * 0x100;\n"
                "\thost->crypto_cap_array =\n",
                "\thost->crypto_cfg_register =\n"
                "\t\t(u32)host->crypto_capabilities.config_array_ptr * 0x100;\n"
                "\tif (!host->crypto_capabilities.num_crypto_cap) { /* COS17_R12_W1_CQHCI_CRYPTO_QTI_FIX */\n"
                "\t\terr = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\thost->crypto_cap_array =\n",
            ),
            (
                "\tif (!host->icemmio) {\n"
                "\t\tpr_err(\"%s failed to remap ice regs\\n\", __func__);\n"
                "\t\treturn PTR_ERR(host->icemmio);\n"
                "\t}\n",
                "\tif (!host->icemmio) {\n"
                "\t\tpr_err(\"%s failed to remap ice regs\\n\", __func__);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\terr = crypto_qti_init_crypto(&host->pdev->dev, host->icemmio,\n"
                "\t\t\t\t     hwkm_ice_mmio,\n"
                "\t\t\t\t     (void **)&host->crypto_vops->priv);\n"
                "\tif (err) {\n"
                "\t\tpr_err(\"%s: Error initiating crypto, err %d\\n\",\n"
                "\t\t\t\t\t__func__, err);\n"
                "\t}\n"
                "\treturn err;\n",
                "\terr = crypto_qti_init_crypto(&host->pdev->dev, host->icemmio,\n"
                "\t\t\t\t     hwkm_ice_mmio,\n"
                "\t\t\t\t     (void **)&host->crypto_vops->priv);\n"
                "\tif (err) {\n"
                "\t\tpr_err(\"%s: Error initiating crypto, err %d\\n\",\n"
                "\t\t\t\t\t__func__, err);\n"
                "\t\tif (host->mmc && host->mmc->ksm) {\n"
                "\t\t\tkeyslot_manager_destroy(host->mmc->ksm);\n"
                "\t\t\thost->mmc->ksm = NULL;\n"
                "\t\t}\n"
                "\t\tif (host->mmc)\n"
                "\t\t\thost->mmc->caps2 &= ~MMC_CAP2_CRYPTO;\n"
                "\t\thost->caps &= ~CQHCI_TASK_DESC_SZ_128;\n"
                "\t\thost->crypto_capabilities.reg_val = 0;\n"
                "\t}\n"
                "\treturn err;\n",
            ),
            (
                "\tkeyslot_manager_reprogram_all_keys(host->mmc->ksm);\n",
                "\tif (host->mmc && host->mmc->ksm)\n"
                "\t\tkeyslot_manager_reprogram_all_keys(host->mmc->ksm);\n",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/mmc/host/cqhci-crypto.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/mmc/host/cqhci-crypto.c",
        "/* COS17_R12_W1_CQHCI_CRYPTO_FIX */",
        "cqhci-crypto.c missing return after vops->program_key, NULL ice_ctx/ksm & dangling clears",
        [
            (
                "\tif (host->crypto_vops && host->crypto_vops->program_key)\n"
                "\t\thost->crypto_vops->program_key(host, cfg, slot);\n",
                "\tif (host->crypto_vops && host->crypto_vops->program_key) { /* COS17_R12_W1_CQHCI_CRYPTO_FIX */\n"
                "\t\thost->crypto_vops->program_key(host, cfg, slot);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "out_free_caps:\n"
                "\tdevm_kfree(mmc_dev(host->mmc), host->crypto_cap_array);\n",
                "out_free_caps:\n"
                "\tdevm_kfree(mmc_dev(host->mmc), host->crypto_cap_array);\n"
                "\thost->crypto_cap_array = NULL;\n",
            ),
            (
                "void cqhci_crypto_destroy_rq_keyslot_manager_spec(struct cqhci_host *host,\n"
                "\t\t\t\t\t      struct request_queue *q)\n"
                "{\n"
                "\tkeyslot_manager_destroy(host->ksm);\n"
                "}\n",
                "void cqhci_crypto_destroy_rq_keyslot_manager_spec(struct cqhci_host *host,\n"
                "\t\t\t\t\t      struct request_queue *q)\n"
                "{\n"
                "\tkeyslot_manager_destroy(host->ksm);\n"
                "\thost->ksm = NULL;\n"
                "}\n",
            ),
            (
                "\tif (!req->bio ||\n"
                "\t    !bio_crypt_should_process(req)) {\n"
                "\t\t*ice_ctx = 0;\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (!req || !req->bio ||\n"
                "\t    !bio_crypt_should_process(req)) {\n"
                "\t\tif (ice_ctx)\n"
                "\t\t\t*ice_ctx = 0;\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\t/* Reset/Recovery might clear all keys, so reprogram all the keys. */\n"
                "\tkeyslot_manager_reprogram_all_keys(host->ksm);\n",
                "\t/* Reset/Recovery might clear all keys, so reprogram all the keys. */\n"
                "\tif (host->ksm)\n"
                "\t\tkeyslot_manager_reprogram_all_keys(host->ksm);\n",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/mmc/host/cqhci.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/mmc/host/cqhci.c",
        "/* COS17_R12_W1_CQHCI_FIX */",
        "cqhci.c clear freed DMA bases & unsigned shift for DCMD slot 31",
        [
            (
                "\tcq_host->trans_desc_base = NULL;\n"
                "\tcq_host->desc_base = NULL;\n",
                "\tcq_host->trans_desc_base = NULL; /* COS17_R12_W1_CQHCI_FIX */\n"
                "\tcq_host->desc_base = NULL;\n"
                "\tcq_host->trans_desc_dma_base = 0;\n"
                "\tcq_host->desc_dma_base = 0;\n",
            ),
            (
                "\tcqhci_writel(cq_host, 1 << tag, CQHCI_TDBR);\n"
                "\tif (!(cqhci_readl(cq_host, CQHCI_TDBR) & (1 << tag)))\n",
                "\tcqhci_writel(cq_host, 1U << tag, CQHCI_TDBR);\n"
                "\tif (!(cqhci_readl(cq_host, CQHCI_TDBR) & (1U << tag)))\n",
            ),
        ],
    )

    # =========================================================================
    # 14. drivers/mmc/host/sdhci-msm.c
    #     (preserves existing COS17_SDHCI_MSM_QOS_DT_PUT_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/mmc/host/sdhci-msm.c",
        "/* COS17_R12_W1_SDHCI_MSM_FIX */",
        "sdhci-msm.c vreg NULL deref, probe UAF, QoS bool/leak/notifier UAF, DT overflow, MCI offset & remove fixes",
        [
            (
                "#include <linux/clk/qcom.h>\n",
                "#include <linux/clk/qcom.h>\n"
                "#include <linux/overflow.h> /* COS17_R12_W1_SDHCI_MSM_FIX */\n",
            ),
            # struct qos_cpu_group: curr_vote was bool, compared with S32_MAX / votes[type]
            (
                "\tbool initialized;\n"
                "\tbool curr_vote;\n",
                "\tbool initialized;\n"
                "\tunsigned int curr_vote;\n",
            ),
            # msm_find_most_appropriate_phase: guard array indices inside loop
            (
                "\tfor (cnt = 0; cnt < total_phases; cnt++) {\n"
                "\t\tranges[row_index][col_index] = phase_table[cnt];\n",
                "\tfor (cnt = 0; cnt < total_phases; cnt++) {\n"
                "\t\tif (row_index >= MAX_PHASES || col_index >= MAX_PHASES)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tranges[row_index][col_index] = phase_table[cnt];\n",
            ),
            # msm_init_cm_dll: unsigned long dll_clock format specifier
            (
                "\t\t\t\tpr_err(\"%s: %s: Non standard clk freq =%u\\n\",\n",
                "\t\t\t\tpr_err(\"%s: %s: Non standard clk freq =%lu\\n\",\n",
            ),
            # sdhci_msm_dt_parse_vreg_info: of_parse_phandle refcount leak
            (
                "\tstruct device_node *np = dev->of_node;\n"
                "\n"
                "\tsnprintf(prop_name, MAX_PROP_SIZE, \"%s-supply\", vreg_name);\n"
                "\tif (!of_parse_phandle(np, prop_name, 0)) {\n"
                "\t\tdev_info(dev, \"No vreg data found for %s\\n\", vreg_name);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tstruct device_node *np = dev->of_node;\n"
                "\tstruct device_node *supply_np;\n"
                "\n"
                "\tscnprintf(prop_name, MAX_PROP_SIZE, \"%s-supply\", vreg_name);\n"
                "\tsupply_np = of_parse_phandle(np, prop_name, 0);\n"
                "\tif (!supply_np) {\n"
                "\t\tdev_info(dev, \"No vreg data found for %s\\n\", vreg_name);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tof_node_put(supply_np);\n",
            ),
            # sdhci_msm_check_power_status: missing braces around timeout warning + log
            (
                "\t\tif (!wait_event_timeout(msm_host->pwr_irq_wait,\n"
                "\t\t\t\tmsm_host->pwr_irq_flag,\n"
                "\t\t\t\tmsecs_to_jiffies(MSM_PWR_IRQ_TIMEOUT_MS)))\n"
                "\t\t\tdev_warn(&msm_host->pdev->dev,\n"
                "\t\t\t\t \"%s: pwr_irq for req: (%d) timed out\\n\",\n"
                "\t\t\t\t mmc_hostname(host->mmc), req_type);\n"
                "\t\t\tmmc_log_string(host->mmc,\n"
                "\t\t\t\t\"request(%d) timed out waiting for pwr_irq\\n\",\n"
                "\t\t\t\treq_type);\n",
                "\t\tif (!wait_event_timeout(msm_host->pwr_irq_wait,\n"
                "\t\t\t\tmsm_host->pwr_irq_flag,\n"
                "\t\t\t\tmsecs_to_jiffies(MSM_PWR_IRQ_TIMEOUT_MS))) {\n"
                "\t\t\tdev_warn(&msm_host->pdev->dev,\n"
                "\t\t\t\t \"%s: pwr_irq for req: (%d) timed out\\n\",\n"
                "\t\t\t\t mmc_hostname(host->mmc), req_type);\n"
                "\t\t\tmmc_log_string(host->mmc,\n"
                "\t\t\t\t\"request(%d) timed out waiting for pwr_irq\\n\",\n"
                "\t\t\t\treq_type);\n"
                "\t\t}\n",
            ),
            # sdhci_msm_setup_vreg: NULL deref if vdd-io-supply absent
            (
                "\tif (!enable && vreg_table[1]->is_always_on && !mmc->card)\n",
                "\tif (!enable && vreg_table[1] && vreg_table[1]->is_always_on && !mmc->card)\n",
            ),
            # sdhci_msm_registers_save / restore: guard core_dll_usr_ctl (0 on MCI)
            (
                "\tmsm_host->regs_restore.dll_usr_ctl = readl_relaxed(host->ioaddr +\n"
                "\t\tmsm_offset->core_dll_usr_ctl);\n",
                "\tif (msm_offset->core_dll_usr_ctl)\n"
                "\t\tmsm_host->regs_restore.dll_usr_ctl = readl_relaxed(host->ioaddr +\n"
                "\t\t\tmsm_offset->core_dll_usr_ctl);\n",
            ),
            (
                "\t\twritel_relaxed(msm_host->regs_restore.dll_usr_ctl,\n"
                "\t\t\thost->ioaddr + msm_offset->core_dll_usr_ctl);\n",
                "\t\tif (msm_offset->core_dll_usr_ctl)\n"
                "\t\t\twritel_relaxed(msm_host->regs_restore.dll_usr_ctl,\n"
                "\t\t\t\thost->ioaddr + msm_offset->core_dll_usr_ctl);\n",
            ),
            # sdhci_msm_dt_get_array: alignment check & devm_kcalloc
            (
                "\tsz = *len = *len / sizeof(*arr);\n"
                "\tif (sz <= 0 || (size > 0 && (sz > size))) {\n"
                "\t\tdev_err(dev, \"%s invalid size\\n\", prop_name);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tarr = devm_kzalloc(dev, sz * sizeof(*arr), GFP_KERNEL);\n",
                "\tif (*len <= 0 || (*len % sizeof(*arr)) != 0) {\n"
                "\t\tdev_err(dev, \"%s invalid size\\n\", prop_name);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tsz = *len = *len / sizeof(*arr);\n"
                "\tif (!sz || (size > 0 && (sz > size))) {\n"
                "\t\tdev_err(dev, \"%s invalid size\\n\", prop_name);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tarr = devm_kcalloc(dev, sz, sizeof(*arr), GFP_KERNEL);\n",
            ),
            # sdhci_msm_bus_get_vote_for_bw: guard empty table
            (
                "\tfor (i = 0; i < size; i++) {\n"
                "\t\tif (bw <= table[i])\n"
                "\t\t\treturn i;\n"
                "\t}\n"
                "\n"
                "\treturn i - 1;\n",
                "\tif (!size)\n"
                "\t\treturn 0;\n"
                "\tfor (i = 0; i < size; i++) {\n"
                "\t\tif (bw <= table[i])\n"
                "\t\t\treturn i;\n"
                "\t}\n"
                "\n"
                "\treturn i - 1;\n",
            ),
            # sdhci_msm_bus_set_vote: bounds check & preserve ddr_rc
            (
                "\tstruct msm_bus_path *usecase = bvd->usecase;\n"
                "\tstruct msm_bus_vectors *vec = usecase[vote].vec;\n"
                "\tint ddr_rc = 0, cpu_rc = 0;\n"
                "\n"
                "\tif (vote == bvd->curr_vote)\n"
                "\t\treturn 0;\n",
                "\tstruct msm_bus_path *usecase = bvd->usecase;\n"
                "\tstruct msm_bus_vectors *vec;\n"
                "\tint ddr_rc = 0, cpu_rc = 0;\n"
                "\n"
                "\tif (!usecase || vote < 0 ||\n"
                "\t    (unsigned int)vote >= bvd->num_usecase ||\n"
                "\t    usecase[vote].num_paths < 2)\n"
                "\t\treturn -EINVAL;\n"
                "\tvec = usecase[vote].vec;\n"
                "\tif (vote == bvd->curr_vote)\n"
                "\t\treturn 0;\n",
            ),
            (
                "out:\n"
                "\treturn cpu_rc;\n",
                "out:\n"
                "\treturn ddr_rc ? ddr_rc : cpu_rc;\n",
            ),
            # sdhci_msm_get_bus_vote_data: overflow-safe DT bounds & devm_kcalloc
            (
                "\tconst u32 *vec_arr = NULL;\n"
                "\n"
                "\tif (!pdev) {\n"
                "\t\tdev_err(dev, \"Null platform device!\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tbvd = devm_kzalloc(dev, sizeof(*bvd), GFP_KERNEL);\n",
                "\tconst u32 *vec_arr = NULL;\n"
                "\tsize_t total_u32 = 0, total_bytes = 0;\n"
                "\n"
                "\tif (!pdev) {\n"
                "\t\tdev_err(dev, \"Null platform device!\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tbvd = devm_kzalloc(dev, sizeof(*bvd), GFP_KERNEL);\n",
            ),
            (
                "\tret = of_property_read_u32(of_node, \"qcom,msm-bus,num-cases\",\n"
                "\t\t&bvd->num_usecase);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"num-usecases not found err:(%d)\\n\", ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tusecase = devm_kzalloc(dev, (sizeof(struct msm_bus_path) *\n"
                "\t\t\t\t   bvd->num_usecase), GFP_KERNEL);\n"
                "\tif (!usecase)\n"
                "\t\tgoto out;\n"
                "\n"
                "\tret = of_property_read_u32(of_node, \"qcom,msm-bus,num-paths\",\n"
                "\t\t\t\t   &num_paths);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"num_paths not found err:(%d)\\n\", ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tvec_arr = of_get_property(of_node, \"qcom,msm-bus,vectors-KBps\", &len);\n"
                "\tif (!vec_arr) {\n"
                "\t\tdev_err(dev, \"Vector array not found\\n\");\n"
                "\t\tgoto out;\n"
                "\t}\n",
                "\tret = of_property_read_u32(of_node, \"qcom,msm-bus,num-cases\",\n"
                "\t\t&bvd->num_usecase);\n"
                "\tif (ret || !bvd->num_usecase) {\n"
                "\t\tdev_err(dev, \"num-usecases not found err:(%d)\\n\", ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tret = of_property_read_u32(of_node, \"qcom,msm-bus,num-paths\",\n"
                "\t\t\t\t   &num_paths);\n"
                "\tif (ret || num_paths <= 0) {\n"
                "\t\tdev_err(dev, \"num_paths not found err:(%d)\\n\", ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tvec_arr = of_get_property(of_node, \"qcom,msm-bus,vectors-KBps\", &len);\n"
                "\tif (!vec_arr || len <= 0) {\n"
                "\t\tdev_err(dev, \"Vector array not found\\n\");\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tif (check_mul_overflow((size_t)bvd->num_usecase, (size_t)num_paths,\n"
                "\t\t\t       &total_u32) ||\n"
                "\t    check_mul_overflow(total_u32, (size_t)2, &total_u32) ||\n"
                "\t    check_mul_overflow(total_u32, sizeof(u32), &total_bytes) ||\n"
                "\t    total_bytes > (size_t)len) {\n"
                "\t\tdev_err(dev, \"Vector array size mismatch\\n\");\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tusecase = devm_kcalloc(dev, bvd->num_usecase,\n"
                "\t\t\t       sizeof(struct msm_bus_path), GFP_KERNEL);\n"
                "\tif (!usecase)\n"
                "\t\tgoto out;\n",
            ),
            # sdhci_msm_bus_unregister: NULL-check bsd
            (
                "\tstruct sdhci_msm_bus_vote_data *bsd = host->bus_vote_data;\n"
                "\n"
                "\tif (bsd->sdhc_ddr)\n",
                "\tstruct sdhci_msm_bus_vote_data *bsd = host->bus_vote_data;\n"
                "\n"
                "\tif (!bsd)\n"
                "\t\treturn;\n"
                "\tif (bsd->sdhc_ddr)\n",
            ),
            # sdhci_msm_hw_reset: guard cqe_ops pointers
            (
                "\tif (host->mmc->caps2 & MMC_CAP2_CQE) {\n"
                "\t\thost->mmc->cqe_ops->cqe_disable(host->mmc);\n"
                "\t\thost->mmc->cqe_enabled = false;\n"
                "\t}\n",
                "\tif ((host->mmc->caps2 & MMC_CAP2_CQE) && host->mmc->cqe_ops &&\n"
                "\t    host->mmc->cqe_ops->cqe_disable) {\n"
                "\t\thost->mmc->cqe_ops->cqe_disable(host->mmc);\n"
                "\t\thost->mmc->cqe_enabled = false;\n"
                "\t}\n",
            ),
            # cpu_to_group: NULL check r and fix off-by-one
            (
                "static struct qos_cpu_group *cpu_to_group(struct sdhci_msm_qos_req *r, int cpu)\n"
                "{\n"
                "\tint i;\n"
                "\tstruct qos_cpu_group *g = r->qcg;\n"
                "\n"
                "\tif (cpu < 0 || cpu > num_possible_cpus())\n"
                "\t\treturn NULL;\n",
                "static struct qos_cpu_group *cpu_to_group(struct sdhci_msm_qos_req *r, int cpu)\n"
                "{\n"
                "\tint i;\n"
                "\tstruct qos_cpu_group *g;\n"
                "\n"
                "\tif (!r || !r->qcg || cpu < 0 || cpu >= nr_cpu_ids)\n"
                "\t\treturn NULL;\n"
                "\tg = r->qcg;\n",
            ),
            # remove_group_qos: NULL guard & continue removing remaining CPUs
            (
                "static int remove_group_qos(struct qos_cpu_group *qcg)\n"
                "{\n"
                "\tint err, cpu;\n"
                "\tstruct dev_pm_qos_request *qos_req = qcg->qos_req;\n"
                "\n"
                "\tfor_each_cpu(cpu, &qcg->mask) {\n"
                "\t\tif (!dev_pm_qos_request_active(qos_req)) {\n"
                "\t\t\t++qos_req;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\terr = dev_pm_qos_remove_request(qos_req);\n"
                "\t\tif (err < 0)\n"
                "\t\t\treturn err;\n"
                "\t\tqos_req++;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "static int remove_group_qos(struct qos_cpu_group *qcg)\n"
                "{\n"
                "\tint err, first_err = 0, cpu;\n"
                "\tstruct dev_pm_qos_request *qos_req = qcg->qos_req;\n"
                "\n"
                "\tif (!qos_req)\n"
                "\t\treturn 0;\n"
                "\tfor_each_cpu(cpu, &qcg->mask) {\n"
                "\t\tif (!dev_pm_qos_request_active(qos_req)) {\n"
                "\t\t\t++qos_req;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\terr = dev_pm_qos_remove_request(qos_req);\n"
                "\t\tif (err < 0 && !first_err)\n"
                "\t\t\tfirst_err = err;\n"
                "\t\tqos_req++;\n"
                "\t}\n"
                "\n"
                "\treturn first_err;\n"
                "}\n",
            ),
            # add_group_qos: NULL-check get_cpu_device(cpu)
            (
                "static int add_group_qos(struct qos_cpu_group *qcg, enum constraint type)\n"
                "{\n"
                "\tint cpu, err;\n"
                "\tstruct dev_pm_qos_request *qos_req = qcg->qos_req;\n"
                "\n"
                "\tfor_each_cpu(cpu, &qcg->mask) {\n"
                "\t\tmemset(qos_req, 0,\n"
                "\t\t\t\tsizeof(struct dev_pm_qos_request));\n"
                "\t\terr = dev_pm_qos_add_request(get_cpu_device(cpu),\n",
                "static int add_group_qos(struct qos_cpu_group *qcg, enum constraint type)\n"
                "{\n"
                "\tint cpu, err;\n"
                "\tstruct device *cpu_dev;\n"
                "\tstruct dev_pm_qos_request *qos_req = qcg->qos_req;\n"
                "\n"
                "\tfor_each_cpu(cpu, &qcg->mask) {\n"
                "\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\tif (!cpu_dev)\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\tmemset(qos_req, 0,\n"
                "\t\t\t\tsizeof(struct dev_pm_qos_request));\n"
                "\t\terr = dev_pm_qos_add_request(cpu_dev,\n",
            ),
            # sdhci_msm_setup_qos: check qr before deref + fix rollback leak & affinity notifier UAF
            (
                "\tstruct sdhci_msm_qos_req *qr = msm_host->sdhci_qos;\n"
                "\tstruct qos_cpu_group *qcg = qr->qcg;\n"
                "\tstruct mmc_host *mmc = msm_host->mmc;\n"
                "\tstruct sdhci_host *host = mmc_priv(mmc);\n"
                "\tint i, err;\n"
                "\n"
                "\tif (!msm_host->sdhci_qos)\n"
                "\t\treturn 0;\n",
                "\tstruct sdhci_msm_qos_req *qr = msm_host->sdhci_qos;\n"
                "\tstruct qos_cpu_group *qcg;\n"
                "\tstruct mmc_host *mmc = msm_host->mmc;\n"
                "\tstruct sdhci_host *host = mmc_priv(mmc);\n"
                "\tint i, err;\n"
                "\n"
                "\tif (!qr || !qr->qcg)\n"
                "\t\treturn 0;\n"
                "\tqcg = qr->qcg;\n",
            ),
            (
                "\t\tif (!qcg->qos_req) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Memory allocation failed\\n\");\n"
                "\t\t\tif (!i)\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\tgoto free_mem;\n"
                "\t\t}\n"
                "\t\terr = add_group_qos(qcg, S32_MAX);\n"
                "\t\tif (err < 0) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Fail (%d) add qos-req: grp-%d\\n\",\n"
                "\t\t\t\t\terr, i);\n"
                "\t\t\tif (!i) {\n"
                "\t\t\t\tkfree(qcg->qos_req);\n"
                "\t\t\t\treturn err;\n"
                "\t\t\t}\n"
                "\t\t\tgoto free_mem;\n"
                "\t\t}\n"
                "\t\tqcg->initialized = true;\n"
                "\t\tdev_dbg(&pdev->dev, \"%s: qcg: 0x%08x | mask: 0x%08x\\n\",\n"
                "\t\t\t\t __func__, qcg, qcg->mask);\n"
                "\t}\n"
                "\n"
                "\t/* Vote pmqos during setup for first set of mask*/\n"
                "\tsdhci_msm_update_qos_constraints(qr->qcg, QOS_PERF);\n"
                "\tqr->active_mask = cpumask_first(&qr->qcg->mask);\n"
                "\treturn 0;\n"
                "\n"
                "free_mem:\n"
                "\twhile (i--) {\n"
                "\t\tkfree(qcg->qos_req);\n"
                "\t\tqcg--;\n"
                "\t}\n"
                "\n"
                "\treturn err;\n",
                "\t\tif (!qcg->qos_req) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Memory allocation failed\\n\");\n"
                "\t\t\terr = -ENOMEM;\n"
                "\t\t\tgoto free_mem;\n"
                "\t\t}\n"
                "\t\terr = add_group_qos(qcg, S32_MAX);\n"
                "\t\tif (err < 0) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Fail (%d) add qos-req: grp-%d\\n\",\n"
                "\t\t\t\t\terr, i);\n"
                "\t\t\tremove_group_qos(qcg);\n"
                "\t\t\tkfree(qcg->qos_req);\n"
                "\t\t\tqcg->qos_req = NULL;\n"
                "\t\t\tgoto free_mem;\n"
                "\t\t}\n"
                "\t\tqcg->initialized = true;\n"
                "\t\tdev_dbg(&pdev->dev, \"%s: qcg: 0x%08x | mask: 0x%08x\\n\",\n"
                "\t\t\t\t __func__, qcg, qcg->mask);\n"
                "\t}\n"
                "\n"
                "\t/* Vote pmqos during setup for first set of mask*/\n"
                "\tsdhci_msm_update_qos_constraints(qr->qcg, QOS_PERF);\n"
                "\tqr->active_mask = cpumask_first(&qr->qcg->mask);\n"
                "\treturn 0;\n"
                "\n"
                "free_mem:\n"
                "\twhile (--i >= 0) {\n"
                "\t\tqcg = &qr->qcg[i];\n"
                "\t\tremove_group_qos(qcg);\n"
                "\t\tkfree(qcg->qos_req);\n"
                "\t\tqcg->qos_req = NULL;\n"
                "\t\tqcg->initialized = false;\n"
                "\t}\n"
                "\tirq_set_affinity_notifier(host->irq, NULL);\n"
                "#ifdef CONFIG_SMP\n"
                "\tirq_set_affinity_hint(host->irq, NULL);\n"
                "#endif\n"
                "\n"
                "\treturn err;\n",
            ),
            # sdhci_msm_qos_init: track parsed group count, reset mask, kcalloc (preserve COS17_SDHCI_MSM_QOS_DT_PUT_FIX)
            (
                "\tint i, err, mask = 0;\n"
                "\n"
                "\tqr = kzalloc(sizeof(*qr), GFP_KERNEL);\n",
                "\tint i, err, mask = 0;\n"
                "\tunsigned int parsed = 0;\n"
                "\n"
                "\tqr = kzalloc(sizeof(*qr), GFP_KERNEL);\n",
            ),
            (
                "\tfor_each_available_child_of_node(np, group_node) {\n"
                "\t\terr = of_property_read_u32(group_node, \"mask\", &mask);\n"
                "\t\tif (err) {\n"
                "\t\t\tdev_dbg(&pdev->dev, \"Error reading group mask: %d\\n\",\n"
                "\t\t\t\t\terr);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tqcg->mask.bits[0] = mask;\n"
                "\t\tif (!cpumask_subset(&qcg->mask, cpu_possible_mask)) { /* COS17_SDHCI_MSM_QOS_DT_PUT_FIX */\n"
                "\t\t\tdev_err(&pdev->dev, \"Invalid group mask\\n\");\n"
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\n"
                "\t\terr = of_property_count_u32_elems(group_node, \"vote\");\n"
                "\t\tif (err <= 0) {\n"
                "\t\t\tdev_err(&pdev->dev, \"1 vote is needed, bailing out\\n\");\n"
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\t\tqcg->votes = kmalloc(sizeof(*qcg->votes) * err, GFP_KERNEL);\n"
                "\t\tif (!qcg->votes) {\n"
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\t\tfor (i = 0; i < err; i++) {\n"
                "\t\t\tif (of_property_read_u32_index(group_node, \"vote\", i,\n"
                "\t\t\t\t\t\t&qcg->votes[i])) {\n"
                "\t\t\t\tof_node_put(group_node);\n"
                "\t\t\t\tgoto out_vote_err;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tqcg->host = msm_host;\n"
                "\t\t++qcg;\n"
                "\t}\n"
                "\terr = sdhci_msm_setup_qos(msm_host);\n",
                "\tfor_each_available_child_of_node(np, group_node) {\n"
                "\t\tmask = 0;\n"
                "\t\terr = of_property_read_u32(group_node, \"mask\", &mask);\n"
                "\t\tif (err) {\n"
                "\t\t\tdev_dbg(&pdev->dev, \"Error reading group mask: %d\\n\",\n"
                "\t\t\t\t\terr);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tqcg->mask.bits[0] = mask;\n"
                "\t\tif (!mask || !cpumask_subset(&qcg->mask, cpu_possible_mask)) { /* COS17_SDHCI_MSM_QOS_DT_PUT_FIX */\n"
                "\t\t\tdev_err(&pdev->dev, \"Invalid group mask\\n\");\n"
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\n"
                "\t\terr = of_property_count_u32_elems(group_node, \"vote\");\n"
                "\t\tif (err <= 0) {\n"
                "\t\t\tdev_err(&pdev->dev, \"1 vote is needed, bailing out\\n\");\n"
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\t\tqcg->votes = kcalloc(err, sizeof(*qcg->votes), GFP_KERNEL);\n"
                "\t\tif (!qcg->votes) {\n"
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\t\tfor (i = 0; i < err; i++) {\n"
                "\t\t\tif (of_property_read_u32_index(group_node, \"vote\", i,\n"
                "\t\t\t\t\t\t&qcg->votes[i])) {\n"
                "\t\t\t\tof_node_put(group_node);\n"
                "\t\t\t\tgoto out_vote_err;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tqcg->host = msm_host;\n"
                "\t\t++qcg;\n"
                "\t\t++parsed;\n"
                "\t}\n"
                "\tif (!parsed)\n"
                "\t\tgoto out_vote_err;\n"
                "\tqr->num_groups = parsed;\n"
                "\terr = sdhci_msm_setup_qos(msm_host);\n",
            ),
            # err_stats_show: Auto-Cmd printed MMC_ERR_ADMA instead of MMC_ERR_AUTO_CMD
            (
                "\tscnprintf(tmp, sizeof(tmp), \"# Auto-Cmd Error: %d\\n\",\n"
                "\t\thost->mmc->err_stats[MMC_ERR_ADMA]);\n",
                "\tscnprintf(tmp, sizeof(tmp), \"# Auto-Cmd Error: %d\\n\",\n"
                "\t\thost->mmc->err_stats[MMC_ERR_AUTO_CMD]);\n",
            ),
            # sdhci_msm_probe: set ret = -EINVAL when !var_info
            (
                "\tif (!var_info) {\n"
                "\t\tdev_err(&pdev->dev, \"Compatible string not found\\n\");\n"
                "\t\tgoto pltfm_free;\n"
                "\t}\n",
                "\tif (!var_info) {\n"
                "\t\tdev_err(&pdev->dev, \"Compatible string not found\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto pltfm_free;\n"
                "\t}\n",
            ),
            # sdhci_msm_probe: call sdhci_remove_host on sdiowakeup_irq request failure
            (
                "\t\t\tmsm_host->sdiowakeup_irq = -1;\n"
                "\t\t\tmsm_host->is_sdiowakeup_enabled = false;\n"
                "\t\t\tgoto vreg_deinit;\n",
                "\t\t\tmsm_host->sdiowakeup_irq = -1;\n"
                "\t\t\tmsm_host->is_sdiowakeup_enabled = false;\n"
                "\t\t\tgoto remove_host;\n",
            ),
            (
                "pm_runtime_disable:\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\tpm_runtime_set_suspended(&pdev->dev);\n"
                "\tpm_runtime_put_noidle(&pdev->dev);\n",
                "remove_host:\n"
                "\tif (msm_host->sdhci_qos) {\n"
                "\t\tirq_set_affinity_notifier(host->irq, NULL);\n"
                "#ifdef CONFIG_SMP\n"
                "\t\tirq_set_affinity_hint(host->irq, NULL);\n"
                "#endif\n"
                "\t}\n"
                "\tsdhci_remove_host(host, 0);\n"
                "pm_runtime_disable:\n"
                "\tif (msm_host->sdhci_qos) {\n"
                "\t\tstruct sdhci_msm_qos_req *qr = msm_host->sdhci_qos;\n"
                "\t\tstruct qos_cpu_group *qcg;\n"
                "\t\tunsigned int gi;\n"
                "\n"
                "\t\tirq_set_affinity_notifier(host->irq, NULL);\n"
                "#ifdef CONFIG_SMP\n"
                "\t\tirq_set_affinity_hint(host->irq, NULL);\n"
                "#endif\n"
                "\t\tif (qr->qcg) {\n"
                "\t\t\tfor (gi = 0, qcg = qr->qcg; gi < qr->num_groups;\n"
                "\t\t\t     gi++, qcg++) {\n"
                "\t\t\t\tremove_group_qos(qcg);\n"
                "\t\t\t\tkfree(qcg->qos_req);\n"
                "\t\t\t\tkfree(qcg->votes);\n"
                "\t\t\t}\n"
                "\t\t\tkfree(qr->qcg);\n"
                "\t\t}\n"
                "\t\tkfree(qr);\n"
                "\t\tmsm_host->sdhci_qos = NULL;\n"
                "\t}\n"
                "\tif (msm_host->workq) {\n"
                "\t\tcancel_delayed_work_sync(&msm_host->clk_gating_work);\n"
                "\t\tdestroy_workqueue(msm_host->workq);\n"
                "\t\tmsm_host->workq = NULL;\n"
                "\t}\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\tpm_runtime_set_suspended(&pdev->dev);\n"
                "\tpm_runtime_put_noidle(&pdev->dev);\n",
            ),
            # sdhci_msm_remove: clean affinity notifier, wakeup irq, workq & QoS allocations
            (
                "\tsdhci_remove_host(host, dead);\n"
                "\n"
                "\tsdhci_msm_vreg_init(&pdev->dev, msm_host, false);\n"
                "\n"
                "\tpm_runtime_get_sync(&pdev->dev);\n"
                "\n"
                "\t/* Add delay to complete resume where qos vote is scheduled */\n"
                "\tif (!r)\n"
                "\t\tgoto skip_removing_qos;\n"
                "\tqcg = r->qcg;\n"
                "\tmsleep(50);\n"
                "\tfor (i = 0; i < r->num_groups; i++, qcg++) {\n"
                "\t\tsdhci_msm_update_qos_constraints(qcg, QOS_MAX);\n"
                "\t\tremove_group_qos(qcg);\n"
                "\t}\n"
                "\tdestroy_workqueue(msm_host->workq);\n"
                "\n"
                "skip_removing_qos:\n",
                "\tif (r) {\n"
                "\t\tirq_set_affinity_notifier(host->irq, NULL);\n"
                "#ifdef CONFIG_SMP\n"
                "\t\tirq_set_affinity_hint(host->irq, NULL);\n"
                "#endif\n"
                "\t}\n"
                "\tif (sdhci_is_valid_gpio_wakeup_int(msm_host) &&\n"
                "\t    msm_host->is_sdiowakeup_enabled) {\n"
                "\t\tfree_irq(msm_host->sdiowakeup_irq, host);\n"
                "\t\tmsm_host->is_sdiowakeup_enabled = false;\n"
                "\t}\n"
                "\tsdhci_remove_host(host, dead);\n"
                "\n"
                "\tsdhci_msm_vreg_init(&pdev->dev, msm_host, false);\n"
                "\n"
                "\tpm_runtime_get_sync(&pdev->dev);\n"
                "\n"
                "\t/* Add delay to complete resume where qos vote is scheduled */\n"
                "\tif (r && r->qcg) {\n"
                "\t\tqcg = r->qcg;\n"
                "\t\tmsleep(50);\n"
                "\t\tfor (i = 0; i < r->num_groups; i++, qcg++) {\n"
                "\t\t\tif (qcg->qos_req)\n"
                "\t\t\t\tsdhci_msm_update_qos_constraints(qcg, QOS_MAX);\n"
                "\t\t\tremove_group_qos(qcg);\n"
                "\t\t\tkfree(qcg->qos_req);\n"
                "\t\t\tkfree(qcg->votes);\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (r) {\n"
                "\t\tkfree(r->qcg);\n"
                "\t\tkfree(r);\n"
                "\t\tmsm_host->sdhci_qos = NULL;\n"
                "\t}\n"
                "\tif (msm_host->workq) {\n"
                "\t\tcancel_delayed_work_sync(&msm_host->clk_gating_work);\n"
                "\t\tdestroy_workqueue(msm_host->workq);\n"
                "\t\tmsm_host->workq = NULL;\n"
                "\t}\n",
            ),
            # Guard queue_delayed_work against NULL msm_host->workq
            (
                "\tqueue_delayed_work(msm_host->workq,\n"
                "\t\t\t&msm_host->clk_gating_work,\n"
                "\t\t\tmsecs_to_jiffies(msm_host->clk_gating_delay));\n",
                "\tif (msm_host->workq)\n"
                "\t\tqueue_delayed_work(msm_host->workq,\n"
                "\t\t\t\t&msm_host->clk_gating_work,\n"
                "\t\t\t\tmsecs_to_jiffies(msm_host->clk_gating_delay));\n",
            ),
            (
                "\t\tqueue_delayed_work(msm_host->workq,\n"
                "\t\t\t\t&msm_host->clk_gating_work, 0);\n",
                "\t\tif (msm_host->workq)\n"
                "\t\t\tqueue_delayed_work(msm_host->workq,\n"
                "\t\t\t\t\t&msm_host->clk_gating_work, 0);\n",
            ),
        ],
    )

    # =========================================================================
    # 15. drivers/mmc/host/sdhci.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/mmc/host/sdhci.c",
        "/* COS17_R12_W1_SDHCI_FIX */",
        "sdhci.c adma_show_error OOB bound, div-by-zero guards, bounce unmap, timer sync & scnprintf",
        [
            (
                "\tsnprintf(host->led_name, sizeof(host->led_name),\n"
                "\t\t \"%s::\", mmc_hostname(mmc));\n",
                "\tscnprintf(host->led_name, sizeof(host->led_name), /* COS17_R12_W1_SDHCI_FIX */\n"
                "\t\t \"%s::\", mmc_hostname(mmc));\n",
            ),
            (
                "\t\tfreq = host->mmc->actual_clock ? : host->clock;\n"
                "\t\ttransfer_time = (u64)blksz * NSEC_PER_SEC * (8 / bus_width);\n"
                "\t\tdo_div(transfer_time, freq);\n",
                "\t\tfreq = host->mmc->actual_clock ? : host->clock;\n"
                "\t\ttransfer_time = (u64)blksz * NSEC_PER_SEC * (8 / bus_width);\n"
                "\t\tif (freq)\n"
                "\t\t\tdo_div(transfer_time, freq);\n"
                "\t\telse\n"
                "\t\t\ttransfer_time = 0;\n",
            ),
            (
                "\tcount = 0;\n"
                "\tcurrent_timeout = (1 << 13) * 1000 / host->timeout_clk;\n",
                "\tif (!host->timeout_clk)\n"
                "\t\treturn 0xE;\n"
                "\tcount = 0;\n"
                "\tcurrent_timeout = (1 << 13) * 1000 / host->timeout_clk;\n",
            ),
            (
                "#if defined(CONFIG_SDC_QTI)\n"
                "\t\t\thost->timeout_clk /= host->timeout_clk_div;\n"
                "#endif\n"
                "\t\t\thost->mmc->max_busy_timeout =\n"
                "\t\t\t\thost->ops->get_max_timeout_count ?\n"
                "\t\t\t\thost->ops->get_max_timeout_count(host) :\n"
                "\t\t\t\t1 << 27;\n"
                "\t\t\thost->mmc->max_busy_timeout /= host->timeout_clk;\n",
                "#if defined(CONFIG_SDC_QTI)\n"
                "\t\t\tif (host->timeout_clk_div)\n"
                "\t\t\t\thost->timeout_clk /= host->timeout_clk_div;\n"
                "#endif\n"
                "\t\t\thost->mmc->max_busy_timeout =\n"
                "\t\t\t\thost->ops->get_max_timeout_count ?\n"
                "\t\t\t\thost->ops->get_max_timeout_count(host) :\n"
                "\t\t\t\t1 << 27;\n"
                "\t\t\tif (host->timeout_clk)\n"
                "\t\t\t\thost->mmc->max_busy_timeout /= host->timeout_clk;\n",
            ),
            (
                "\twhile (true) {\n"
                "\t\tstruct sdhci_adma2_64_desc *dma_desc = desc;\n",
                "\tif (!desc || !host->desc_sz)\n"
                "\t\treturn;\n"
                "\n"
                "\twhile ((size_t)((u8 *)desc - (u8 *)host->adma_table) +\n"
                "\t       host->desc_sz <= host->adma_table_sz) {\n"
                "\t\tstruct sdhci_adma2_64_desc *dma_desc = desc;\n",
            ),
            (
                "#if defined(CONFIG_SDC_QTI)\n"
                "\t\thost->timeout_clk /= host->timeout_clk_div;\n"
                "#endif\n"
                "\n"
                "\t\tmmc->max_busy_timeout = host->ops->get_max_timeout_count ?\n"
                "\t\t\thost->ops->get_max_timeout_count(host) : 1 << 27;\n"
                "\t\tmmc->max_busy_timeout /= host->timeout_clk;\n",
                "#if defined(CONFIG_SDC_QTI)\n"
                "\t\tif (host->timeout_clk_div)\n"
                "\t\t\thost->timeout_clk /= host->timeout_clk_div;\n"
                "#endif\n"
                "\n"
                "\t\tmmc->max_busy_timeout = host->ops->get_max_timeout_count ?\n"
                "\t\t\thost->ops->get_max_timeout_count(host) : 1 << 27;\n"
                "\t\tif (host->timeout_clk)\n"
                "\t\t\tmmc->max_busy_timeout /= host->timeout_clk;\n",
            ),
            (
                "unirq:\n"
                "\tsdhci_do_reset(host, SDHCI_RESET_ALL);\n"
                "\tsdhci_writel(host, 0, SDHCI_INT_ENABLE);\n"
                "\tsdhci_writel(host, 0, SDHCI_SIGNAL_ENABLE);\n"
                "\tfree_irq(host->irq, host);\n",
                "unirq:\n"
                "\tsdhci_do_reset(host, SDHCI_RESET_ALL);\n"
                "\tsdhci_writel(host, 0, SDHCI_INT_ENABLE);\n"
                "\tsdhci_writel(host, 0, SDHCI_SIGNAL_ENABLE);\n"
                "\tfree_irq(host->irq, host);\n"
                "\tdel_timer_sync(&host->timer);\n"
                "\tdel_timer_sync(&host->data_timer);\n",
            ),
            (
                "\tif (host->align_buffer)\n"
                "\t\tdma_free_coherent(mmc_dev(mmc), host->align_buffer_sz +\n"
                "\t\t\t\t  host->adma_table_sz, host->align_buffer,\n"
                "\t\t\t\t  host->align_addr);\n"
                "\thost->adma_table = NULL;\n"
                "\thost->align_buffer = NULL;\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(sdhci_cleanup_host);\n",
                "\tif (host->bounce_buffer_size) {\n"
                "\t\tdma_unmap_single(mmc->parent, host->bounce_addr,\n"
                "\t\t\t\t host->bounce_buffer_size, DMA_BIDIRECTIONAL);\n"
                "\t\thost->bounce_buffer_size = 0;\n"
                "\t}\n"
                "\tif (host->align_buffer)\n"
                "\t\tdma_free_coherent(mmc_dev(mmc), host->align_buffer_sz +\n"
                "\t\t\t\t  host->adma_table_sz, host->align_buffer,\n"
                "\t\t\t\t  host->align_addr);\n"
                "\thost->adma_table = NULL;\n"
                "\thost->align_buffer = NULL;\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(sdhci_cleanup_host);\n",
            ),
            (
                "\tif (host->align_buffer)\n"
                "\t\tdma_free_coherent(mmc_dev(mmc), host->align_buffer_sz +\n"
                "\t\t\t\t  host->adma_table_sz, host->align_buffer,\n"
                "\t\t\t\t  host->align_addr);\n"
                "\n"
                "\thost->adma_table = NULL;\n"
                "\thost->align_buffer = NULL;\n"
                "}\n"
                "\n"
                "EXPORT_SYMBOL_GPL(sdhci_remove_host);\n",
                "\tif (host->bounce_buffer_size) {\n"
                "\t\tdma_unmap_single(mmc->parent, host->bounce_addr,\n"
                "\t\t\t\t host->bounce_buffer_size, DMA_BIDIRECTIONAL);\n"
                "\t\thost->bounce_buffer_size = 0;\n"
                "\t}\n"
                "\tif (host->align_buffer)\n"
                "\t\tdma_free_coherent(mmc_dev(mmc), host->align_buffer_sz +\n"
                "\t\t\t\t  host->adma_table_sz, host->align_buffer,\n"
                "\t\t\t\t  host->align_addr);\n"
                "\n"
                "\thost->adma_table = NULL;\n"
                "\thost->align_buffer = NULL;\n"
                "}\n"
                "\n"
                "EXPORT_SYMBOL_GPL(sdhci_remove_host);\n",
            ),
        ],
    )
