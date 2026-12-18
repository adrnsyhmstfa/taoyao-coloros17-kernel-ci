"""Round 5 Wave 3: Deep semantic audit fixes for drivers/{power,bluetooth,nfc/qti}/ & net/bluetooth/ (39/39 compiled .o audited)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 5 Wave 3 Power/BT/NFC fixes (30 files modified, 9 .o clean)."""
    # =========================================================================
    # 1. drivers/power/reset/msm-poweroff.c — NULL restart_reason write, of_node_put, probe unwind
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/power/reset/msm-poweroff.c",
        "/* COS17_R5_MSM_POWEROFF_FIX */",
        "msm-poweroff.c guard NULL restart_reason MMIO write, fix of_node_put and probe/kobj cleanup",
        [
            (
                "\taddr = of_iomap(np, 0);\n"
                "\tif (!addr)\n"
                "\t\tpr_err(\"Unable to map memory for DT property: %s\\n\", propname);\n"
                "\n"
                "\treturn addr;\n",
                "\taddr = of_iomap(np, 0); /* COS17_R5_MSM_POWEROFF_FIX */\n"
                "\tof_node_put(np);\n"
                "\tif (!addr)\n"
                "\t\tpr_err(\"Unable to map memory for DT property: %s\\n\", propname);\n"
                "\n"
                "\treturn addr;\n",
            ),
            (
                "\tret = sysfs_create_group(&dload_kobj, &reset_attr_group);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s:Error in creation sysfs_create_group\\n\", __func__);\n"
                "\t\tkobject_del(&dload_kobj);\n"
                "\t}\n",
                "\tret = sysfs_create_group(&dload_kobj, &reset_attr_group);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s:Error in creation sysfs_create_group\\n\", __func__);\n"
                "\t\tkobject_del(&dload_kobj);\n"
                "\t\tkobject_put(&dload_kobj);\n"
                "\t}\n",
            ),
            (
                "\telse if (cmd != NULL) {\n"
                "\t\tif (!strncmp(cmd, \"bootloader\", 10)) {\n"
                "\t\t\treason = PON_RESTART_REASON_BOOTLOADER;\n"
                "\t\t\t__raw_writel(0x77665500, restart_reason);\n"
                "\t\t} else if (!strncmp(cmd, \"recovery\", 8)) {\n"
                "\t\t\treason = PON_RESTART_REASON_RECOVERY;\n"
                "\t\t\t__raw_writel(0x77665502, restart_reason);\n"
                "\t\t} else if (!strcmp(cmd, \"rtc\")) {\n"
                "\t\t\treason = PON_RESTART_REASON_RTC;\n"
                "\t\t\t__raw_writel(0x77665503, restart_reason);\n"
                "\t\t} else if (!strcmp(cmd, \"dm-verity device corrupted\")) {\n"
                "\t\t\treason = PON_RESTART_REASON_DMVERITY_CORRUPTED;\n"
                "\t\t\t__raw_writel(0x77665508, restart_reason);\n"
                "\t\t} else if (!strcmp(cmd, \"dm-verity enforcing\")) {\n"
                "\t\t\treason = PON_RESTART_REASON_DMVERITY_ENFORCE;\n"
                "\t\t\t__raw_writel(0x77665509, restart_reason);\n"
                "\t\t} else if (!strcmp(cmd, \"keys clear\")) {\n"
                "\t\t\treason = PON_RESTART_REASON_KEYS_CLEAR;\n"
                "\t\t\t__raw_writel(0x7766550a, restart_reason);\n"
                "\t\t} else if (!strncmp(cmd, \"oem-\", 4)) {\n"
                "\t\t\tunsigned long code;\n"
                "\t\t\tint ret;\n"
                "\n"
                "\t\t\tret = kstrtoul(cmd + 4, 16, &code);\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\t__raw_writel(0x6f656d00 | (code & 0xff),\n"
                "\t\t\t\t\t     restart_reason);\n"
                "\t\t} else if (!strncmp(cmd, \"edl\", 3)) {\n"
                "\t\t\tenable_emergency_dload_mode();\n"
                "\t\t} else {\n"
                "\t\t\treason = PON_RESTART_REASON_NORMAL;\n"
                "\t\t\t__raw_writel(0x77665501, restart_reason);\n"
                "\t\t}\n"
                "\n"
                "\t} else {\n"
                "\t\treason = PON_RESTART_REASON_NORMAL;\n"
                "\t\t__raw_writel(0x77665501, restart_reason);\n"
                "\t}\n",
                "\telse if (cmd != NULL) {\n"
                "\t\tif (!strncmp(cmd, \"bootloader\", 10)) {\n"
                "\t\t\treason = PON_RESTART_REASON_BOOTLOADER;\n"
                "\t\t\tif (restart_reason)\n"
                "\t\t\t\t__raw_writel(0x77665500, restart_reason);\n"
                "\t\t} else if (!strncmp(cmd, \"recovery\", 8)) {\n"
                "\t\t\treason = PON_RESTART_REASON_RECOVERY;\n"
                "\t\t\tif (restart_reason)\n"
                "\t\t\t\t__raw_writel(0x77665502, restart_reason);\n"
                "\t\t} else if (!strcmp(cmd, \"rtc\")) {\n"
                "\t\t\treason = PON_RESTART_REASON_RTC;\n"
                "\t\t\tif (restart_reason)\n"
                "\t\t\t\t__raw_writel(0x77665503, restart_reason);\n"
                "\t\t} else if (!strcmp(cmd, \"dm-verity device corrupted\")) {\n"
                "\t\t\treason = PON_RESTART_REASON_DMVERITY_CORRUPTED;\n"
                "\t\t\tif (restart_reason)\n"
                "\t\t\t\t__raw_writel(0x77665508, restart_reason);\n"
                "\t\t} else if (!strcmp(cmd, \"dm-verity enforcing\")) {\n"
                "\t\t\treason = PON_RESTART_REASON_DMVERITY_ENFORCE;\n"
                "\t\t\tif (restart_reason)\n"
                "\t\t\t\t__raw_writel(0x77665509, restart_reason);\n"
                "\t\t} else if (!strcmp(cmd, \"keys clear\")) {\n"
                "\t\t\treason = PON_RESTART_REASON_KEYS_CLEAR;\n"
                "\t\t\tif (restart_reason)\n"
                "\t\t\t\t__raw_writel(0x7766550a, restart_reason);\n"
                "\t\t} else if (!strncmp(cmd, \"oem-\", 4)) {\n"
                "\t\t\tunsigned long code;\n"
                "\t\t\tint ret;\n"
                "\n"
                "\t\t\tret = kstrtoul(cmd + 4, 16, &code);\n"
                "\t\t\tif (!ret && restart_reason)\n"
                "\t\t\t\t__raw_writel(0x6f656d00 | (code & 0xff),\n"
                "\t\t\t\t\t     restart_reason);\n"
                "\t\t} else if (!strncmp(cmd, \"edl\", 3)) {\n"
                "\t\t\tenable_emergency_dload_mode();\n"
                "\t\t} else {\n"
                "\t\t\treason = PON_RESTART_REASON_NORMAL;\n"
                "\t\t\tif (restart_reason)\n"
                "\t\t\t\t__raw_writel(0x77665501, restart_reason);\n"
                "\t\t}\n"
                "\n"
                "\t} else {\n"
                "\t\treason = PON_RESTART_REASON_NORMAL;\n"
                "\t\tif (restart_reason)\n"
                "\t\t\t__raw_writel(0x77665501, restart_reason);\n"
                "\t}\n",
            ),
            (
                "\tsetup_dload_mode_support();\n"
                "\n"
                "\tnp = of_find_compatible_node(NULL, NULL,\n"
                "\t\t\t\t\"qcom,msm-imem-restart_reason\");\n"
                "\tif (!np) {\n"
                "\t\tpr_err(\"unable to find DT imem restart reason node\\n\");\n"
                "\t} else {\n"
                "\t\trestart_reason = of_iomap(np, 0);\n"
                "\t\tif (!restart_reason) {\n"
                "\t\t\tpr_err(\"unable to map imem restart reason offset\\n\");\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto err_restart_reason;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmem = platform_get_resource_byname(pdev, IORESOURCE_MEM, \"pshold-base\");\n"
                "\tmsm_ps_hold = devm_ioremap_resource(dev, mem);\n"
                "\tif (IS_ERR(msm_ps_hold))\n"
                "\t\treturn PTR_ERR(msm_ps_hold);\n",
                "\tnp = of_find_compatible_node(NULL, NULL,\n"
                "\t\t\t\t\"qcom,msm-imem-restart_reason\");\n"
                "\tif (!np) {\n"
                "\t\tpr_err(\"unable to find DT imem restart reason node\\n\");\n"
                "\t} else {\n"
                "\t\trestart_reason = of_iomap(np, 0);\n"
                "\t\tof_node_put(np);\n"
                "\t\tif (!restart_reason) {\n"
                "\t\t\tpr_err(\"unable to map imem restart reason offset\\n\");\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto err_restart_reason;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmem = platform_get_resource_byname(pdev, IORESOURCE_MEM, \"pshold-base\");\n"
                "\tmsm_ps_hold = devm_ioremap_resource(dev, mem);\n"
                "\tif (IS_ERR(msm_ps_hold)) {\n"
                "\t\tret = PTR_ERR(msm_ps_hold);\n"
                "\t\tif (restart_reason) {\n"
                "\t\t\tiounmap(restart_reason);\n"
                "\t\t\trestart_reason = NULL;\n"
                "\t\t}\n"
                "\t\tgoto err_restart_reason;\n"
                "\t}\n"
                "\n"
                "\tsetup_dload_mode_support();\n",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/power/reset/qcom-dload-mode.c — bool param OOB read, sysfs UAF, of_node_put
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/power/reset/qcom-dload-mode.c",
        "/* COS17_R5_QCOM_DLOAD_FIX */",
        "qcom-dload-mode.c fix bool param_get_int OOB read, sysfs/kobj remove UAF, and of_node_put",
        [
            (
                "module_param_call(download_mode, param_set_download_mode, param_get_int,\n"
                "\t\t\t&enable_dump, 0644);\n",
                "static int param_get_download_mode(char *buffer,\n"
                "\t\tconst struct kernel_param *kp) /* COS17_R5_QCOM_DLOAD_FIX */\n"
                "{\n"
                "\treturn scnprintf(buffer, PAGE_SIZE, \"%d\\n\", *(bool *)kp->arg ? 1 : 0);\n"
                "}\n"
                "module_param_call(download_mode, param_set_download_mode,\n"
                "\t\t\tparam_get_download_mode, &enable_dump, 0644);\n",
            ),
            (
                "\taddr = of_iomap(np, 0);\n"
                "\tif (!addr)\n"
                "\t\tpr_err(\"Unable to map memory for DT property: %s\\n\", propname);\n"
                "\treturn addr;\n",
                "\taddr = of_iomap(np, 0);\n"
                "\tof_node_put(np);\n"
                "\tif (!addr)\n"
                "\t\tpr_err(\"Unable to map memory for DT property: %s\\n\", propname);\n"
                "\treturn addr;\n",
            ),
            (
                "\tret = sysfs_create_group(&poweroff->kobj, &qcom_dload_attr_group);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: Error in creation sysfs_create_group\\n\", __func__);\n"
                "\t\tkobject_del(&poweroff->kobj);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = sysfs_create_group(&poweroff->kobj, &qcom_dload_attr_group);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: Error in creation sysfs_create_group\\n\", __func__);\n"
                "\t\tkobject_del(&poweroff->kobj);\n"
                "\t\tkobject_put(&poweroff->kobj);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tunregister_restart_handler(&poweroff->restart_nb);\n"
                "\tunregister_reboot_notifier(&poweroff->reboot_nb);\n"
                "\n"
                "\tif (poweroff->dload_dest_addr)\n",
                "\tunregister_restart_handler(&poweroff->restart_nb);\n"
                "\tunregister_reboot_notifier(&poweroff->reboot_nb);\n"
                "\n"
                "\tsysfs_remove_group(&poweroff->kobj, &qcom_dload_attr_group);\n"
                "\tkobject_del(&poweroff->kobj);\n"
                "\tkobject_put(&poweroff->kobj);\n"
                "\n"
                "\tif (poweroff->dload_dest_addr)\n",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/power/reset/qcom-reboot-reason.c — nvmem_cell_put leak on remove
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/power/reset/qcom-reboot-reason.c",
        "/* COS17_R5_QCOM_REBOOT_REASON_FIX */",
        "qcom-reboot-reason.c release nvmem_cell in remove",
        [
            (
                "\tatomic_notifier_chain_unregister(&panic_notifier_list, &reboot->panic_nb);\n"
                "\tunregister_reboot_notifier(&reboot->reboot_nb);\n"
                "\tunregister_restart_handler(&reboot->restart_nb);\n"
                "\treturn 0;\n",
                "\tatomic_notifier_chain_unregister(&panic_notifier_list, &reboot->panic_nb);\n"
                "\tunregister_reboot_notifier(&reboot->reboot_nb);\n"
                "\tunregister_restart_handler(&reboot->restart_nb);\n"
                "\tif (!IS_ERR_OR_NULL(reboot->nvmem_cell)) /* COS17_R5_QCOM_REBOOT_REASON_FIX */\n"
                "\t\tnvmem_cell_put(reboot->nvmem_cell);\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/power/supply/power_supply_core.c — supplied_from OOB, unregister UAF, NULL/ZERO_SIZE_PTR
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/power/supply/power_supply_core.c",
        "/* COS17_R5_POWER_SUPPLY_CORE_FIX */",
        "power_supply_core.c fix supplied_from OOB write, unregister work UAF, desc NULL check, and battery_info ZERO_SIZE_PTR",
        [
            (
                "\t/* All supplies found, allocate char ** array for filling */\n"
                "\tpsy->supplied_from = devm_kzalloc(&psy->dev, sizeof(psy->supplied_from),\n"
                "\t\t\t\t\t  GFP_KERNEL);\n"
                "\tif (!psy->supplied_from)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\t*psy->supplied_from = devm_kcalloc(&psy->dev,\n"
                "\t\t\t\t\t   cnt - 1, sizeof(char *),\n"
                "\t\t\t\t\t   GFP_KERNEL);\n"
                "\tif (!*psy->supplied_from)\n"
                "\t\treturn -ENOMEM;\n",
                "\t/* All supplies found, allocate char ** array for filling */\n"
                "\tpsy->supplied_from = devm_kcalloc(&psy->dev, /* COS17_R5_POWER_SUPPLY_CORE_FIX */\n"
                "\t\t\t\t\t  cnt - 1, sizeof(char *),\n"
                "\t\t\t\t\t  GFP_KERNEL);\n"
                "\tif (!psy->supplied_from)\n"
                "\t\treturn -ENOMEM;\n",
            ),
            (
                "\t\tkfree(propname);\n"
                "\t\ttab_len = size / (2 * sizeof(__be32));\n"
                "\t\tinfo->ocv_table_size[index] = tab_len;\n",
                "\t\tkfree(propname);\n"
                "\t\ttab_len = size / (2 * sizeof(__be32));\n"
                "\t\tif (!tab_len) {\n"
                "\t\t\tpower_supply_put_battery_info(psy, info);\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t\tgoto out_put_node;\n"
                "\t\t}\n"
                "\t\tinfo->ocv_table_size[index] = tab_len;\n",
            ),
            (
                "\tinfo->resist_table_size = len / (2 * sizeof(__be32));\n"
                "\tresist_table = info->resist_table = devm_kcalloc(&psy->dev,\n",
                "\tinfo->resist_table_size = len / (2 * sizeof(__be32));\n"
                "\tif (!info->resist_table_size)\n"
                "\t\tgoto out_put_node;\n"
                "\tresist_table = info->resist_table = devm_kcalloc(&psy->dev,\n",
            ),
            (
                "\tfor (i = 0; i < POWER_SUPPLY_OCV_TEMP_MAX; i++) {\n"
                "\t\tif (info->ocv_table[i])\n"
                "\t\t\tdevm_kfree(&psy->dev, info->ocv_table[i]);\n"
                "\t}\n"
                "\n"
                "\tif (info->resist_table)\n"
                "\t\tdevm_kfree(&psy->dev, info->resist_table);\n",
                "\tfor (i = 0; i < POWER_SUPPLY_OCV_TEMP_MAX; i++) {\n"
                "\t\tif (info->ocv_table[i]) {\n"
                "\t\t\tdevm_kfree(&psy->dev, info->ocv_table[i]);\n"
                "\t\t\tinfo->ocv_table[i] = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (info->resist_table) {\n"
                "\t\tdevm_kfree(&psy->dev, info->resist_table);\n"
                "\t\tinfo->resist_table = NULL;\n"
                "\t}\n",
            ),
            (
                "\tif (!parent)\n"
                "\t\tpr_warn(\"%s: Expected proper parent device for '%s'\\n\",\n"
                "\t\t\t__func__, desc->name);\n"
                "\n"
                "\tif (!desc || !desc->name || !desc->properties || !desc->num_properties)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n",
                "\tif (!desc || !desc->name || !desc->properties || !desc->num_properties)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tif (!parent)\n"
                "\t\tpr_warn(\"%s: Expected proper parent device for '%s'\\n\",\n"
                "\t\t\t__func__, desc->name);\n",
            ),
            (
                "\tpsy->removing = true;\n"
                "\tcancel_work_sync(&psy->changed_work);\n"
                "\tcancel_delayed_work_sync(&psy->deferred_register_work);\n",
                "\tpsy->removing = true;\n"
                "\tcancel_delayed_work_sync(&psy->deferred_register_work);\n"
                "\tcancel_work_sync(&psy->changed_work);\n",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/power/supply/power_supply_hwmon.c — duplicate HWMON_T_MIN_ALARM/LABEL flags
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/power/supply/power_supply_hwmon.c",
        "/* COS17_R5_POWER_SUPPLY_HWMON_FIX */",
        "power_supply_hwmon.c fix copy-paste HWMON_T_MAX_ALARM and duplicate HWMON_T_LABEL flags",
        [
            (
                "\tHWMON_CHANNEL_INFO(temp,\n"
                "\t\t\t   HWMON_T_LABEL     |\n"
                "\t\t\t   HWMON_T_INPUT     |\n"
                "\t\t\t   HWMON_T_MAX       |\n"
                "\t\t\t   HWMON_T_MIN       |\n"
                "\t\t\t   HWMON_T_MIN_ALARM |\n"
                "\t\t\t   HWMON_T_MIN_ALARM,\n"
                "\n"
                "\t\t\t   HWMON_T_LABEL     |\n"
                "\t\t\t   HWMON_T_INPUT     |\n"
                "\t\t\t   HWMON_T_MIN_ALARM |\n"
                "\t\t\t   HWMON_T_LABEL     |\n"
                "\t\t\t   HWMON_T_MAX_ALARM),\n",
                "\tHWMON_CHANNEL_INFO(temp, /* COS17_R5_POWER_SUPPLY_HWMON_FIX */\n"
                "\t\t\t   HWMON_T_LABEL     |\n"
                "\t\t\t   HWMON_T_INPUT     |\n"
                "\t\t\t   HWMON_T_MAX       |\n"
                "\t\t\t   HWMON_T_MIN       |\n"
                "\t\t\t   HWMON_T_MIN_ALARM |\n"
                "\t\t\t   HWMON_T_MAX_ALARM,\n"
                "\n"
                "\t\t\t   HWMON_T_LABEL     |\n"
                "\t\t\t   HWMON_T_INPUT     |\n"
                "\t\t\t   HWMON_T_MIN_ALARM |\n"
                "\t\t\t   HWMON_T_MAX_ALARM),\n",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/power/supply/qti_battery_charger.c — preserves COS17_QTI_BATT_WLS_REG_FIX & COS17_R2_QTI_BATT_TEARDOWN_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/power/supply/qti_battery_charger.c",
        "/* COS17_R5_QTI_BATT_CHG_FIX */",
        "qti_battery_charger.c fix typec_mode OOB, NUL-terminate ADSP strings, get_prop UAF, uevent strscpy, and remove order",
        [
            (
                "\tbcdev = power_supply_get_drvdata(psy);\n"
                "\tif (!bcdev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tpower_supply_put(psy);\n"
                "\n"
                "\tswitch (prop_id) {\n"
                "\tcase BATTERY_RESISTANCE:\n"
                "\t\tpst = &bcdev->psy_list[PSY_TYPE_BATTERY];\n"
                "\t\trc = read_property_id(bcdev, pst, BATT_RESISTANCE);\n"
                "\t\tif (!rc)\n"
                "\t\t\t*val = pst->prop[BATT_RESISTANCE];\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n",
                "\tbcdev = power_supply_get_drvdata(psy); /* COS17_R5_QTI_BATT_CHG_FIX */\n"
                "\tif (!bcdev) {\n"
                "\t\tpower_supply_put(psy);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tswitch (prop_id) {\n"
                "\tcase BATTERY_RESISTANCE:\n"
                "\t\tpst = &bcdev->psy_list[PSY_TYPE_BATTERY];\n"
                "\t\trc = read_property_id(bcdev, pst, BATT_RESISTANCE);\n"
                "\t\tif (!rc)\n"
                "\t\t\t*val = pst->prop[BATT_RESISTANCE];\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tpower_supply_put(psy);\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\t\tif (pst->model && len == sizeof(*model_resp_msg)) {\n"
                "\t\t\tmemcpy(pst->model, model_resp_msg->model, MAX_STR_LEN);\n"
                "\t\t\tack_set = true;\n",
                "\t\tif (pst->model && len == sizeof(*model_resp_msg)) {\n"
                "\t\t\tmemcpy(pst->model, model_resp_msg->model, MAX_STR_LEN);\n"
                "\t\t\tpst->model[MAX_STR_LEN - 1] = '\\0';\n"
                "\t\t\tack_set = true;\n",
            ),
            (
                "\t\tif (pst->version && len == sizeof(*wls_fw_ver_resp_msg)) {\n"
                "\t\t\tmemcpy(pst->version, wls_fw_ver_resp_msg->version, MAX_STR_LEN);\n"
                "\t\t\tack_set = true;\n",
                "\t\tif (pst->version && len == sizeof(*wls_fw_ver_resp_msg)) {\n"
                "\t\t\tmemcpy(pst->version, wls_fw_ver_resp_msg->version, MAX_STR_LEN);\n"
                "\t\t\tpst->version[MAX_STR_LEN - 1] = '\\0';\n"
                "\t\t\tack_set = true;\n",
            ),
            (
                "\t\t\tsnprintf(data, sizeof(data), \"%08lx\", bcdev->ss_auth_data[i]);\n",
                "\t\t\tsnprintf(data, sizeof(data), \"%08x\", bcdev->ss_auth_data[i]);\n",
            ),
            (
                "\tstruct psy_state *pst = &bcdev->psy_list[PSY_TYPE_XM];\n"
                "\tint rc;\n"
                "\n"
                "\trc = read_property_id(bcdev, pst, XM_PROP_TYPEC_MODE);\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", power_supply_usbc_text[pst->prop[XM_PROP_TYPEC_MODE]]);\n",
                "\tstruct psy_state *pst = &bcdev->psy_list[PSY_TYPE_XM];\n"
                "\tu32 mode;\n"
                "\tint rc;\n"
                "\n"
                "\trc = read_property_id(bcdev, pst, XM_PROP_TYPEC_MODE);\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;\n"
                "\n"
                "\tmode = pst->prop[XM_PROP_TYPEC_MODE];\n"
                "\tif (mode >= ARRAY_SIZE(power_supply_usbc_text))\n"
                "\t\tmode = 0;\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", power_supply_usbc_text[mode]);\n",
            ),
            (
                "#if defined(CONFIG_MI_WIRELESS)\n"
                "\t/*add our prop start*/\n"
                "\treverse_chg_state_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[0]+31, prop_buf,MAX_UEVENT_LENGTH-31);\n"
                "\n"
                "\treverse_chg_mode_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[1]+30, prop_buf,MAX_UEVENT_LENGTH-30);\n"
                "\n"
                "\ttx_mac_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[2]+20, prop_buf,MAX_UEVENT_LENGTH-20);\n"
                "\n"
                "\trx_cep_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[3]+20, prop_buf,MAX_UEVENT_LENGTH-20);\n"
                "\n"
                "\trx_cr_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[4]+19, prop_buf,MAX_UEVENT_LENGTH-19);\n"
                "\n"
                "\twls_car_adapter_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[5]+29, prop_buf,MAX_UEVENT_LENGTH-29);\n"
                "\n"
                "\tsoc_decimal_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[6]+25, prop_buf,MAX_UEVENT_LENGTH-25);\n"
                "\n"
                "\tsoc_decimal_rate_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[7]+30, prop_buf,MAX_UEVENT_LENGTH-30);\n"
                "\n"
                "\tshutdown_delay_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[8]+28, prop_buf,MAX_UEVENT_LENGTH-28);\n"
                "\n"
                "\tdev_err(bcdev->dev,\"uevent test : %s\\n %s\\n %s\\n %s\\n %s\\n %s\\n %s\\n %s\\n %s\\n\",\n"
                "\t\t\tenvp[0], envp[1], envp[2], envp[3], envp[4],envp[5], envp[6],envp[7],envp[8]);\n"
                "#else\n"
                "\tsoc_decimal_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[0]+25, prop_buf,MAX_UEVENT_LENGTH-25);\n"
                "\n"
                "\tsoc_decimal_rate_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[1]+30, prop_buf,MAX_UEVENT_LENGTH-30);\n"
                "\n"
                "\tshutdown_delay_show( &(bcdev->battery_class), NULL, prop_buf);\n"
                "\tstrncpy( uevent_string[2]+28, prop_buf,MAX_UEVENT_LENGTH-28);\n"
                "\n"
                "\tdev_err(bcdev->dev,\"uevent test : %s\\n %s\\n %s\\n\",\n"
                "\t\t\tenvp[0], envp[1], envp[2]);\n"
                "#endif\n",
                "#if defined(CONFIG_MI_WIRELESS)\n"
                "\t/*add our prop start*/\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (reverse_chg_state_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[0] + 31, prop_buf, MAX_UEVENT_LENGTH - 31);\n"
                "\telse\n"
                "\t\tuevent_string[0][31] = '\\0';\n"
                "\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (reverse_chg_mode_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[1] + 30, prop_buf, MAX_UEVENT_LENGTH - 30);\n"
                "\telse\n"
                "\t\tuevent_string[1][30] = '\\0';\n"
                "\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (tx_mac_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[2] + 20, prop_buf, MAX_UEVENT_LENGTH - 20);\n"
                "\telse\n"
                "\t\tuevent_string[2][20] = '\\0';\n"
                "\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (rx_cep_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[3] + 20, prop_buf, MAX_UEVENT_LENGTH - 20);\n"
                "\telse\n"
                "\t\tuevent_string[3][20] = '\\0';\n"
                "\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (rx_cr_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[4] + 19, prop_buf, MAX_UEVENT_LENGTH - 19);\n"
                "\telse\n"
                "\t\tuevent_string[4][19] = '\\0';\n"
                "\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (wls_car_adapter_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[5] + 29, prop_buf, MAX_UEVENT_LENGTH - 29);\n"
                "\telse\n"
                "\t\tuevent_string[5][29] = '\\0';\n"
                "\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (soc_decimal_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[6] + 25, prop_buf, MAX_UEVENT_LENGTH - 25);\n"
                "\telse\n"
                "\t\tuevent_string[6][25] = '\\0';\n"
                "\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (soc_decimal_rate_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[7] + 30, prop_buf, MAX_UEVENT_LENGTH - 30);\n"
                "\telse\n"
                "\t\tuevent_string[7][30] = '\\0';\n"
                "\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (shutdown_delay_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[8] + 28, prop_buf, MAX_UEVENT_LENGTH - 28);\n"
                "\telse\n"
                "\t\tuevent_string[8][28] = '\\0';\n"
                "\n"
                "\tdev_err(bcdev->dev,\"uevent test : %s\\n %s\\n %s\\n %s\\n %s\\n %s\\n %s\\n %s\\n %s\\n\",\n"
                "\t\t\tenvp[0], envp[1], envp[2], envp[3], envp[4],envp[5], envp[6],envp[7],envp[8]);\n"
                "#else\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (soc_decimal_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[0] + 25, prop_buf, MAX_UEVENT_LENGTH - 25);\n"
                "\telse\n"
                "\t\tuevent_string[0][25] = '\\0';\n"
                "\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (soc_decimal_rate_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[1] + 30, prop_buf, MAX_UEVENT_LENGTH - 30);\n"
                "\telse\n"
                "\t\tuevent_string[1][30] = '\\0';\n"
                "\n"
                "\tprop_buf[0] = '\\0';\n"
                "\tif (shutdown_delay_show(&(bcdev->battery_class), NULL, prop_buf) >= 0)\n"
                "\t\tstrscpy(uevent_string[2] + 28, prop_buf, MAX_UEVENT_LENGTH - 28);\n"
                "\telse\n"
                "\t\tuevent_string[2][28] = '\\0';\n"
                "\n"
                "\tdev_err(bcdev->dev,\"uevent test : %s\\n %s\\n %s\\n\",\n"
                "\t\t\tenvp[0], envp[1], envp[2]);\n"
                "#endif\n",
            ),
            (
                "\tbcdev->psy_list[PSY_TYPE_WLS].version =\n"
                "\t\tdevm_kzalloc(&pdev->dev, MAX_STR_LEN, GFP_KERNEL);\n"
                "\n"
                "\tmutex_init(&bcdev->rw_lock);\n",
                "\tbcdev->psy_list[PSY_TYPE_WLS].version =\n"
                "\t\tdevm_kzalloc(&pdev->dev, MAX_STR_LEN, GFP_KERNEL);\n"
                "\tif (!bcdev->psy_list[PSY_TYPE_WLS].version)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tmutex_init(&bcdev->rw_lock);\n",
            ),
            (
                "error:\n"
                "\tbcdev->initialized = false;\n"
                "\tcomplete(&bcdev->ack);\n"
                "\tmi_disp_unregister_client(&bcdev->fb_notifier);\n"
                "#ifdef CONFIG_QTI_BATTERY_TAOYAO_STOCK\n"
                "\tcancel_work_sync(&bcdev->fb_notifier_work);\n"
                "#endif\n"
                "\tpmic_glink_unregister_client(bcdev->client);\n"
                "\tunregister_reboot_notifier(&bcdev->shutdown_notifier);\n"
                "\tunregister_reboot_notifier(&bcdev->reboot_notifier);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static int battery_chg_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct battery_chg_dev *bcdev = platform_get_drvdata(pdev);\n"
                "\tint rc;\n"
                "\n"
                "\tdevice_init_wakeup(bcdev->dev, false);\n"
                "\tdebugfs_remove_recursive(bcdev->debugfs_dir);\n"
                "\tclass_unregister(&bcdev->battery_class);\n"
                "\tmi_disp_unregister_client(&bcdev->fb_notifier);\n"
                "#ifdef CONFIG_QTI_BATTERY_TAOYAO_STOCK\n"
                "\tcancel_work_sync(&bcdev->fb_notifier_work);\n"
                "#endif\n"
                "\tunregister_reboot_notifier(&bcdev->shutdown_notifier);\n"
                "\tunregister_reboot_notifier(&bcdev->reboot_notifier);\n"
                "\tqti_typec_class_deinit(bcdev->typec_class);\n"
                "\trc = pmic_glink_unregister_client(bcdev->client);\n"
                "\tcancel_delayed_work_sync(&bcdev->charger_debug_info_print_work);\n"
                "\tcancel_work_sync(&bcdev->usb_type_work);\n"
                "\tcancel_delayed_work_sync(&bcdev->xm_prop_change_work);\n"
                "\tcancel_work_sync(&bcdev->subsys_up_work);\n",
                "error:\n"
                "\tbcdev->initialized = false;\n"
                "\tatomic_set(&bcdev->state, PMIC_GLINK_STATE_DOWN);\n"
                "\tif (sbcdev == bcdev)\n"
                "\t\tsbcdev = NULL;\n"
                "\tcomplete(&bcdev->ack);\n"
                "\tmi_disp_unregister_client(&bcdev->fb_notifier);\n"
                "#ifdef CONFIG_QTI_BATTERY_TAOYAO_STOCK\n"
                "\tcancel_work_sync(&bcdev->fb_notifier_work);\n"
                "#endif\n"
                "\tpmic_glink_unregister_client(bcdev->client);\n"
                "\tunregister_reboot_notifier(&bcdev->shutdown_notifier);\n"
                "\tunregister_reboot_notifier(&bcdev->reboot_notifier);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static int battery_chg_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct battery_chg_dev *bcdev = platform_get_drvdata(pdev);\n"
                "\tint rc;\n"
                "\n"
                "\tbcdev->initialized = false;\n"
                "\tatomic_set(&bcdev->state, PMIC_GLINK_STATE_DOWN);\n"
                "\tif (sbcdev == bcdev)\n"
                "\t\tsbcdev = NULL;\n"
                "\tdevice_init_wakeup(bcdev->dev, false);\n"
                "\tdebugfs_remove_recursive(bcdev->debugfs_dir);\n"
                "\tclass_unregister(&bcdev->battery_class);\n"
                "\tmi_disp_unregister_client(&bcdev->fb_notifier);\n"
                "#ifdef CONFIG_QTI_BATTERY_TAOYAO_STOCK\n"
                "\tcancel_work_sync(&bcdev->fb_notifier_work);\n"
                "#endif\n"
                "\tunregister_reboot_notifier(&bcdev->shutdown_notifier);\n"
                "\tunregister_reboot_notifier(&bcdev->reboot_notifier);\n"
                "\trc = pmic_glink_unregister_client(bcdev->client);\n"
                "\tcancel_delayed_work_sync(&bcdev->charger_debug_info_print_work);\n"
                "\tcancel_work_sync(&bcdev->usb_type_work);\n"
                "\tcancel_delayed_work_sync(&bcdev->xm_prop_change_work);\n"
                "\tcancel_work_sync(&bcdev->subsys_up_work);\n"
                "\tqti_typec_class_deinit(bcdev->typec_class);\n"
                "\tbcdev->typec_class = NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/power/supply/qti_typec_class.c — ERR_PTR partner & chip leaks
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/power/supply/qti_typec_class.c",
        "/* COS17_R5_QTI_TYPEC_CLASS_FIX */",
        "qti_typec_class.c clear ERR_PTR typec_partner and free chip in init error & deinit",
        [
            (
                "int qti_typec_partner_register(struct typec_role_class *chip, int mode)\n"
                "{\n"
                "\n"
                "\tif (!chip || !chip->typec_port)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (!chip->typec_partner) {\n"
                "\t\tchip->typec_partner = typec_register_partner(chip->typec_port,\n"
                "\t\t\t\t\t\t&chip->typec_partner_desc);\n"
                "\t\tif (IS_ERR_OR_NULL(chip->typec_partner))\n"
                "\t\t\treturn PTR_ERR(chip->typec_partner);\n"
                "\t}\n",
                "int qti_typec_partner_register(struct typec_role_class *chip, int mode)\n"
                "{\n"
                "\tint ret; /* COS17_R5_QTI_TYPEC_CLASS_FIX */\n"
                "\n"
                "\tif (!chip || !chip->typec_port)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (!chip->typec_partner) {\n"
                "\t\tchip->typec_partner = typec_register_partner(chip->typec_port,\n"
                "\t\t\t\t\t\t&chip->typec_partner_desc);\n"
                "\t\tif (IS_ERR_OR_NULL(chip->typec_partner)) {\n"
                "\t\t\tret = chip->typec_partner ?\n"
                "\t\t\t\tPTR_ERR(chip->typec_partner) : -ENODEV;\n"
                "\t\t\tchip->typec_partner = NULL;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tchip->typec_port = typec_register_port(dev, &chip->typec_caps);\n"
                "\tif (IS_ERR_OR_NULL(chip->typec_port))\n"
                "\t\treturn ERR_PTR(-ENODEV);\n"
                "\n"
                "\treturn chip;\n"
                "}\n"
                "\n"
                "void qti_typec_class_deinit(struct typec_role_class *chip)\n"
                "{\n"
                "\tif (!chip || !chip->typec_port)\n"
                "\t\treturn;\n"
                "\n"
                "\tqti_typec_partner_unregister(chip);\n"
                "\ttypec_unregister_port(chip->typec_port);\n"
                "\tchip->typec_port = NULL;\n"
                "}\n",
                "\tchip->typec_port = typec_register_port(dev, &chip->typec_caps);\n"
                "\tif (IS_ERR_OR_NULL(chip->typec_port)) {\n"
                "\t\tkfree(chip);\n"
                "\t\treturn ERR_PTR(-ENODEV);\n"
                "\t}\n"
                "\n"
                "\treturn chip;\n"
                "}\n"
                "\n"
                "void qti_typec_class_deinit(struct typec_role_class *chip)\n"
                "{\n"
                "\tif (!chip)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (chip->typec_port) {\n"
                "\t\tqti_typec_partner_unregister(chip);\n"
                "\t\ttypec_unregister_port(chip->typec_port);\n"
                "\t\tchip->typec_port = NULL;\n"
                "\t}\n"
                "\tkfree(chip);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/bluetooth/btfm_slim.c — OOB remove_channel, NULL deref, IS_ERR/chrdev UAF, ret propagation
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bluetooth/btfm_slim.c",
        "/* COS17_R5_BTFM_SLIM_FIX */",
        "btfm_slim.c fix read/hw_init error propagation, enable_ch OOB/ret, alloc_port NULL, and probe/remove chrdev UAF",
        [
            (
                "\tif (ret)\n"
                "\t\tBTFMSLIM_ERR(\"failed (%d)\", ret);\n"
                "\n"
                "\tfor (i = 0; i < bytes; i++)\n"
                "\t\tBTFMSLIM_DBG(\"Read 0x%02x from reg 0x%x\", ((uint8_t *)dest)[i],\n"
                "\t\t\treg + i);\n"
                "\n"
                "\treturn 0;\n",
                "\tif (ret) { /* COS17_R5_BTFM_SLIM_FIX */\n"
                "\t\tBTFMSLIM_ERR(\"failed (%d)\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < bytes; i++)\n"
                "\t\tBTFMSLIM_DBG(\"Read 0x%02x from reg 0x%x\", ((uint8_t *)dest)[i],\n"
                "\t\t\treg + i);\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tif (!btfmslim || !ch)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tBTFMSLIM_DBG(\"port: %d ch: %d\", ch->port, ch->ch);\n",
                "\tif (!btfmslim || !ch || !nchan || nchan > ARRAY_SIZE(ch_h))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tBTFMSLIM_DBG(\"port: %d ch: %d\", ch->port, ch->ch);\n",
            ),
            (
                "remove_channel:\n"
                "\t/* Remove the channel immediately*/\n"
                "\tret = slim_control_ch(btfmslim->slim_pgd, (grp ? ch->grph : ch->ch_hdl),\n"
                "\t\t\tSLIM_CH_REMOVE, true);\n"
                "\tif (ret < 0)\n"
                "\t\tBTFMSLIM_ERR(\"slim_control_ch failed ret[%d]\", ret);\n"
                "\n"
                "\treturn ret;\n",
                "remove_channel:\n"
                "\t/* Remove the channel immediately*/\n"
                "\tif (slim_control_ch(btfmslim->slim_pgd,\n"
                "\t\t\t    (grp ? chan->grph : chan->ch_hdl),\n"
                "\t\t\t    SLIM_CH_REMOVE, true) < 0)\n"
                "\t\tBTFMSLIM_ERR(\"slim_control_ch remove failed\");\n"
                "\n"
                "\treturn ret;\n",
            ),
            (
                "\trx_chs = btfmslim->rx_chs;\n"
                "\ttx_chs = btfmslim->tx_chs;\n"
                "\tif ((chipset_ver >=  QCA_CHEROKEE_SOC_ID_0310) &&\n"
                "\t\t(chipset_ver <=  QCA_CHEROKEE_SOC_ID_0320_UMC)) {\n"
                "\t\tfor (i = 0; (tx_chs->port != BTFM_SLIM_PGD_PORT_LAST) &&\n"
                "\t\t(i < BTFM_SLIM_NUM_CODEC_DAIS); i++, tx_chs++) {\n"
                "\t\t\tif (tx_chs->port == SLAVE_SB_PGD_PORT_TX1_FM)\n"
                "\t\t\t\ttx_chs->port = CHRKVER3_SB_PGD_PORT_TX1_FM;\n"
                "\t\t\telse if (tx_chs->port == SLAVE_SB_PGD_PORT_TX2_FM)\n"
                "\t\t\t\ttx_chs->port = CHRKVER3_SB_PGD_PORT_TX2_FM;\n"
                "\t\t\tBTFMSLIM_INFO(\"Tx port:%d\", tx_chs->port);\n"
                "\t\t}\n"
                "\t\ttx_chs = btfmslim->tx_chs;\n"
                "\t}\n"
                "\tif (!rx_chs || !tx_chs)\n"
                "\t\treturn ret;\n",
                "\trx_chs = btfmslim->rx_chs;\n"
                "\ttx_chs = btfmslim->tx_chs;\n"
                "\tif (!rx_chs || !tx_chs)\n"
                "\t\treturn ret;\n"
                "\tif ((chipset_ver >=  QCA_CHEROKEE_SOC_ID_0310) &&\n"
                "\t\t(chipset_ver <=  QCA_CHEROKEE_SOC_ID_0320_UMC)) {\n"
                "\t\tfor (i = 0; (tx_chs->port != BTFM_SLIM_PGD_PORT_LAST) &&\n"
                "\t\t(i < BTFM_SLIM_NUM_CODEC_DAIS); i++, tx_chs++) {\n"
                "\t\t\tif (tx_chs->port == SLAVE_SB_PGD_PORT_TX1_FM)\n"
                "\t\t\t\ttx_chs->port = CHRKVER3_SB_PGD_PORT_TX1_FM;\n"
                "\t\t\telse if (tx_chs->port == SLAVE_SB_PGD_PORT_TX2_FM)\n"
                "\t\t\t\ttx_chs->port = CHRKVER3_SB_PGD_PORT_TX2_FM;\n"
                "\t\t\tBTFMSLIM_INFO(\"Tx port:%d\", tx_chs->port);\n"
                "\t\t}\n"
                "\t\ttx_chs = btfmslim->tx_chs;\n"
                "\t}\n",
            ),
            (
                "\t/* Start vendor specific initialization and get port information */\n"
                "\tif (btfmslim->vendor_init)\n"
                "\t\tret = btfmslim->vendor_init(btfmslim);\n",
                "\t/* Start vendor specific initialization and get port information */\n"
                "\tif (btfmslim->vendor_init) {\n"
                "\t\tret = btfmslim->vendor_init(btfmslim);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\tif (device_create(btfm_slim_class, NULL, MKDEV(btfm_slim_major, 0),\n"
                "\t\tNULL, \"btfmslim\") == NULL) {\n"
                "\t\tBTFMSLIM_ERR(\"%s: failed to allocate char dev\\n\", __func__);\n"
                "\t\tret = -1;\n"
                "\t\tgoto device_err;\n"
                "\t}\n"
                "\treturn ret;\n"
                "\n"
                "device_err:\n"
                "\tclass_destroy(btfm_slim_class);\n"
                "class_err:\n"
                "\tunregister_chrdev(btfm_slim_major, \"btfm_slim\");\n"
                "register_err:\n"
                "\tbtfm_slim_unregister_codec(&slim->dev);\n"
                "free:\n"
                "\tslim_remove_device(&btfm_slim->slim_ifd);\n"
                "dealloc:\n"
                "\tmutex_destroy(&btfm_slim->io_lock);\n"
                "\tmutex_destroy(&btfm_slim->xfer_lock);\n"
                "\tkfree(btfm_slim);\n"
                "\treturn ret;\n"
                "}\n"
                "static int btfm_slim_remove(struct slim_device *slim)\n"
                "{\n"
                "\tstruct btfmslim *btfm_slim = slim->dev.platform_data;\n"
                "\n"
                "\tBTFMSLIM_DBG(\"\");\n"
                "\tmutex_destroy(&btfm_slim->io_lock);\n"
                "\tmutex_destroy(&btfm_slim->xfer_lock);\n"
                "\tsnd_soc_unregister_component(&slim->dev);\n"
                "\n"
                "\tBTFMSLIM_DBG(\"slim_remove_device() - btfm_slim->slim_ifd\");\n"
                "\tslim_remove_device(&btfm_slim->slim_ifd);\n"
                "\n"
                "\tkfree(btfm_slim);\n",
                "\tif (IS_ERR(device_create(btfm_slim_class, NULL,\n"
                "\t\tMKDEV(btfm_slim_major, 0), NULL, \"btfmslim\"))) {\n"
                "\t\tBTFMSLIM_ERR(\"%s: failed to allocate char dev\\n\", __func__);\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto device_err;\n"
                "\t}\n"
                "\treturn ret;\n"
                "\n"
                "device_err:\n"
                "\tclass_destroy(btfm_slim_class);\n"
                "class_err:\n"
                "\tbtfm_slim_class = NULL;\n"
                "\tunregister_chrdev(btfm_slim_major, \"btfm_slim\");\n"
                "\tbtfm_slim_major = 0;\n"
                "register_err:\n"
                "\tbtfm_slim_drv_data = NULL;\n"
                "\tbtfm_slim_unregister_codec(&slim->dev);\n"
                "free:\n"
                "\tslim->dev.platform_data = NULL;\n"
                "\tslim_remove_device(&btfm_slim->slim_ifd);\n"
                "dealloc:\n"
                "\tmutex_destroy(&btfm_slim->io_lock);\n"
                "\tmutex_destroy(&btfm_slim->xfer_lock);\n"
                "\tkfree(btfm_slim);\n"
                "\treturn ret;\n"
                "}\n"
                "static int btfm_slim_remove(struct slim_device *slim)\n"
                "{\n"
                "\tstruct btfmslim *btfm_slim = slim->dev.platform_data;\n"
                "\n"
                "\tBTFMSLIM_DBG(\"\");\n"
                "\tbtfm_slim_drv_data = NULL;\n"
                "\tif (btfm_slim_class) {\n"
                "\t\tdevice_destroy(btfm_slim_class, MKDEV(btfm_slim_major, 0));\n"
                "\t\tclass_destroy(btfm_slim_class);\n"
                "\t\tbtfm_slim_class = NULL;\n"
                "\t}\n"
                "\tif (btfm_slim_major > 0) {\n"
                "\t\tunregister_chrdev(btfm_slim_major, \"btfm_slim\");\n"
                "\t\tbtfm_slim_major = 0;\n"
                "\t}\n"
                "\tsnd_soc_unregister_component(&slim->dev);\n"
                "\tif (!btfm_slim)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tBTFMSLIM_DBG(\"slim_remove_device() - btfm_slim->slim_ifd\");\n"
                "\tslim_remove_device(&btfm_slim->slim_ifd);\n"
                "\n"
                "\tslim->dev.platform_data = NULL;\n"
                "\tmutex_destroy(&btfm_slim->io_lock);\n"
                "\tmutex_destroy(&btfm_slim->xfer_lock);\n"
                "\tkfree(btfm_slim);\n",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/bluetooth/btfm_slim_codec.c — NULL & OOB channel_map/shutdown/prepare
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bluetooth/btfm_slim_codec.c",
        "/* COS17_R5_BTFM_SLIM_CODEC_FIX */",
        "btfm_slim_codec.c fix NULL derefs and OOB i==BTFM_SLIM_NUM_CODEC_DAIS reads",
        [
            (
                "\tBTFMSLIM_DBG(\"dai->name: %s, dai->id: %d, dai->rate: %d\", dai->name,\n"
                "\t\tdai->id, dai->rate);\n"
                "\n"
                "\tswitch (dai->id) {\n"
                "\tcase BTFM_FM_SLIM_TX:\n"
                "\t\tgrp = true; nchan = 2;\n"
                "\t\tch = btfmslim->tx_chs;\n"
                "\t\trxport = 0;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_BT_SCO_SLIM_TX:\n"
                "\t\tch = btfmslim->tx_chs;\n"
                "\t\trxport = 0;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_BT_SCO_A2DP_SLIM_RX:\n"
                "\tcase BTFM_BT_SPLIT_A2DP_SLIM_RX:\n"
                "\t\tch = btfmslim->rx_chs;\n"
                "\t\trxport = 1;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_SLIM_NUM_CODEC_DAIS:\n"
                "\tdefault:\n"
                "\t\tBTFMSLIM_ERR(\"dai->id is invalid:%d\", dai->id);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* Search for dai->id matched port handler */\n"
                "\tfor (i = 0; (i < BTFM_SLIM_NUM_CODEC_DAIS) &&\n"
                "\t\t(ch->id != BTFM_SLIM_NUM_CODEC_DAIS) &&\n"
                "\t\t(ch->id != dai->id); ch++, i++)\n"
                "\t\t;\n"
                "\n"
                "\tif ((ch->port == BTFM_SLIM_PGD_PORT_LAST) ||\n"
                "\t\t(ch->id == BTFM_SLIM_NUM_CODEC_DAIS)) {\n"
                "\t\tBTFMSLIM_ERR(\"ch is invalid!!\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tBTFMSLIM_DBG(\"dai->name: %s, dai->id: %d, dai->rate: %d\", dai->name,\n"
                "\t\tdai->id, dai->rate);\n"
                "\n"
                "\tif (!btfmslim) /* COS17_R5_BTFM_SLIM_CODEC_FIX */\n"
                "\t\treturn;\n"
                "\n"
                "\tswitch (dai->id) {\n"
                "\tcase BTFM_FM_SLIM_TX:\n"
                "\t\tgrp = true; nchan = 2;\n"
                "\t\tch = btfmslim->tx_chs;\n"
                "\t\trxport = 0;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_BT_SCO_SLIM_TX:\n"
                "\t\tch = btfmslim->tx_chs;\n"
                "\t\trxport = 0;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_BT_SCO_A2DP_SLIM_RX:\n"
                "\tcase BTFM_BT_SPLIT_A2DP_SLIM_RX:\n"
                "\t\tch = btfmslim->rx_chs;\n"
                "\t\trxport = 1;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_SLIM_NUM_CODEC_DAIS:\n"
                "\tdefault:\n"
                "\t\tBTFMSLIM_ERR(\"dai->id is invalid:%d\", dai->id);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!ch)\n"
                "\t\treturn;\n"
                "\n"
                "\t/* Search for dai->id matched port handler */\n"
                "\tfor (i = 0; (i < BTFM_SLIM_NUM_CODEC_DAIS) &&\n"
                "\t\t(ch->id != BTFM_SLIM_NUM_CODEC_DAIS) &&\n"
                "\t\t(ch->id != dai->id); ch++, i++)\n"
                "\t\t;\n"
                "\n"
                "\tif ((i == BTFM_SLIM_NUM_CODEC_DAIS) ||\n"
                "\t\t(ch->port == BTFM_SLIM_PGD_PORT_LAST) ||\n"
                "\t\t(ch->id == BTFM_SLIM_NUM_CODEC_DAIS)) {\n"
                "\t\tBTFMSLIM_ERR(\"ch is invalid!!\");\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tBTFMSLIM_DBG(\"dai->name: %s, dai->id: %d, dai->rate: %d\", dai->name,\n"
                "\t\tdai->id, dai->rate);\n"
                "\n"
                "\t/* save sample rate */\n"
                "\tbtfmslim->sample_rate = dai->rate;\n"
                "\n"
                "\tswitch (dai->id) {\n"
                "\tcase BTFM_FM_SLIM_TX:\n"
                "\t\tgrp = true; nchan = 2;\n"
                "\t\tch = btfmslim->tx_chs;\n"
                "\t\trxport = 0;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_BT_SCO_SLIM_TX:\n"
                "\t\tch = btfmslim->tx_chs;\n"
                "\t\trxport = 0;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_BT_SCO_A2DP_SLIM_RX:\n"
                "\tcase BTFM_BT_SPLIT_A2DP_SLIM_RX:\n"
                "\t\tch = btfmslim->rx_chs;\n"
                "\t\trxport = 1;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_SLIM_NUM_CODEC_DAIS:\n"
                "\tdefault:\n"
                "\t\tBTFMSLIM_ERR(\"dai->id is invalid:%d\", dai->id);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\t/* Search for dai->id matched port handler */\n"
                "\tfor (i = 0; (i < BTFM_SLIM_NUM_CODEC_DAIS) &&\n"
                "\t\t(ch->id != BTFM_SLIM_NUM_CODEC_DAIS) &&\n"
                "\t\t(ch->id != dai->id); ch++, i++)\n"
                "\t\t;\n"
                "\n"
                "\tif ((ch->port == BTFM_SLIM_PGD_PORT_LAST) ||\n"
                "\t\t(ch->id == BTFM_SLIM_NUM_CODEC_DAIS)) {\n"
                "\t\tBTFMSLIM_ERR(\"ch is invalid!!\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tBTFMSLIM_DBG(\"dai->name: %s, dai->id: %d, dai->rate: %d\", dai->name,\n"
                "\t\tdai->id, dai->rate);\n"
                "\n"
                "\tif (!btfmslim)\n"
                "\t\treturn ret;\n"
                "\n"
                "\t/* save sample rate */\n"
                "\tbtfmslim->sample_rate = dai->rate;\n"
                "\n"
                "\tswitch (dai->id) {\n"
                "\tcase BTFM_FM_SLIM_TX:\n"
                "\t\tgrp = true; nchan = 2;\n"
                "\t\tch = btfmslim->tx_chs;\n"
                "\t\trxport = 0;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_BT_SCO_SLIM_TX:\n"
                "\t\tch = btfmslim->tx_chs;\n"
                "\t\trxport = 0;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_BT_SCO_A2DP_SLIM_RX:\n"
                "\tcase BTFM_BT_SPLIT_A2DP_SLIM_RX:\n"
                "\t\tch = btfmslim->rx_chs;\n"
                "\t\trxport = 1;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_SLIM_NUM_CODEC_DAIS:\n"
                "\tdefault:\n"
                "\t\tBTFMSLIM_ERR(\"dai->id is invalid:%d\", dai->id);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tif (!ch)\n"
                "\t\treturn ret;\n"
                "\n"
                "\t/* Search for dai->id matched port handler */\n"
                "\tfor (i = 0; (i < BTFM_SLIM_NUM_CODEC_DAIS) &&\n"
                "\t\t(ch->id != BTFM_SLIM_NUM_CODEC_DAIS) &&\n"
                "\t\t(ch->id != dai->id); ch++, i++)\n"
                "\t\t;\n"
                "\n"
                "\tif ((i == BTFM_SLIM_NUM_CODEC_DAIS) ||\n"
                "\t\t(ch->port == BTFM_SLIM_PGD_PORT_LAST) ||\n"
                "\t\t(ch->id == BTFM_SLIM_NUM_CODEC_DAIS)) {\n"
                "\t\tBTFMSLIM_ERR(\"ch is invalid!!\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tif (!rx_chs || !tx_chs)\n"
                "\t\treturn ret;\n",
                "\tif (!rx_chs || !tx_chs || (rx_num && !rx_slot) || (tx_num && !tx_slot))\n"
                "\t\treturn ret;\n",
            ),
            (
                "\t\tslot = tx_slot;\n"
                "\t\t*rx_slot = 0;\n"
                "\t\t*tx_num = num;\n"
                "\t\t*rx_num = 0;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_BT_SCO_A2DP_SLIM_RX:\n"
                "\tcase BTFM_BT_SPLIT_A2DP_SLIM_RX:\n"
                "\t\tif (!rx_slot || !rx_num) {\n"
                "\t\t\tBTFMSLIM_ERR(\"Invalid rx_slot %p or rx_num %p\",\n"
                "\t\t\t\t rx_slot, rx_num);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tch = btfmslim->rx_chs;\n"
                "\t\tif (!ch)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tslot = rx_slot;\n"
                "\t\t*tx_slot = 0;\n"
                "\t\t*tx_num = 0;\n"
                "\t\t*rx_num = num;\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tBTFMSLIM_ERR(\"Unsupported DAI %d\", dai->id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdo {\n"
                "\t\tif (!ch)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tfor (i = 0; (i < BTFM_SLIM_NUM_CODEC_DAIS) && (ch->id !=\n"
                "\t\t\tBTFM_SLIM_NUM_CODEC_DAIS) && (ch->id != dai->id);\n"
                "\t\t\tch++, i++)\n"
                "\t\t\t;\n"
                "\n"
                "\t\tif (ch->id == BTFM_SLIM_NUM_CODEC_DAIS ||\n"
                "\t\t\ti == BTFM_SLIM_NUM_CODEC_DAIS) {\n",
                "\t\tslot = tx_slot;\n"
                "\t\tif (rx_slot)\n"
                "\t\t\t*rx_slot = 0;\n"
                "\t\t*tx_num = num;\n"
                "\t\tif (rx_num)\n"
                "\t\t\t*rx_num = 0;\n"
                "\t\tbreak;\n"
                "\tcase BTFM_BT_SCO_A2DP_SLIM_RX:\n"
                "\tcase BTFM_BT_SPLIT_A2DP_SLIM_RX:\n"
                "\t\tif (!rx_slot || !rx_num) {\n"
                "\t\t\tBTFMSLIM_ERR(\"Invalid rx_slot %p or rx_num %p\",\n"
                "\t\t\t\t rx_slot, rx_num);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tch = btfmslim->rx_chs;\n"
                "\t\tif (!ch)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tslot = rx_slot;\n"
                "\t\tif (tx_slot)\n"
                "\t\t\t*tx_slot = 0;\n"
                "\t\tif (tx_num)\n"
                "\t\t\t*tx_num = 0;\n"
                "\t\t*rx_num = num;\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tBTFMSLIM_ERR(\"Unsupported DAI %d\", dai->id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdo {\n"
                "\t\tif (!ch)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tfor (i = 0; (i < BTFM_SLIM_NUM_CODEC_DAIS) && (ch->id !=\n"
                "\t\t\tBTFM_SLIM_NUM_CODEC_DAIS) && (ch->id != dai->id);\n"
                "\t\t\tch++, i++)\n"
                "\t\t\t;\n"
                "\n"
                "\t\tif (i == BTFM_SLIM_NUM_CODEC_DAIS ||\n"
                "\t\t\tch->id == BTFM_SLIM_NUM_CODEC_DAIS) {\n",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/bluetooth/btpower.c — ioctl UAF, chrdev/class/vreg/sysfs/GPIO/of_node cleanup
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bluetooth/btpower.c",
        "/* COS17_R5_BTPOWER_FIX */",
        "btpower.c fix bt_ioctl UAF, chrdev/class/rfkill/vreg/GPIO unwinds, and of_node_put leaks",
        [
            (
                "static int bt_configure_gpios(int on)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tint bt_reset_gpio = bt_power_pdata->bt_gpio_sys_rst;\n"
                "\tint wl_reset_gpio = bt_power_pdata->wl_gpio_sys_rst;\n"
                "\tint bt_sw_ctrl_gpio  =  bt_power_pdata->bt_gpio_sw_ctrl;\n"
                "\tint bt_debug_gpio  =  bt_power_pdata->bt_gpio_debug;\n"
                "\tint assert_dbg_gpio = 0;\n"
                "\n"
                "\tif (on) {\n"
                "\t\trc = gpio_request(bt_reset_gpio, \"bt_sys_rst_n\");\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"%s: unable to request gpio %d (%d)\\n\",\n"
                "\t\t\t\t\t__func__, bt_reset_gpio, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "static bool bt_reset_gpio_requested; /* COS17_R5_BTPOWER_FIX */\n"
                "static bool bt_debug_gpio_requested;\n"
                "\n"
                "static int bt_configure_gpios(int on)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tint bt_reset_gpio = bt_power_pdata->bt_gpio_sys_rst;\n"
                "\tint wl_reset_gpio = bt_power_pdata->wl_gpio_sys_rst;\n"
                "\tint bt_sw_ctrl_gpio  =  bt_power_pdata->bt_gpio_sw_ctrl;\n"
                "\tint bt_debug_gpio  =  bt_power_pdata->bt_gpio_debug;\n"
                "\tint assert_dbg_gpio = 0;\n"
                "\n"
                "\tif (on) {\n"
                "\t\trc = gpio_request(bt_reset_gpio, \"bt_sys_rst_n\");\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"%s: unable to request gpio %d (%d)\\n\",\n"
                "\t\t\t\t\t__func__, bt_reset_gpio, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tbt_reset_gpio_requested = true;\n",
            ),
            (
                "\t\tif (assert_dbg_gpio) {\n"
                "\t\t\trc  =  gpio_request(bt_debug_gpio, \"bt_debug_n\");\n"
                "\t\t\tif  (rc)  {\n"
                "\t\t\t\tpr_err(\"unable to request Debug Gpio\\n\");\n"
                "\t\t\t}  else  {\n"
                "\t\t\t\trc = gpio_direction_output(bt_debug_gpio,  1);\n",
                "\t\tif (assert_dbg_gpio) {\n"
                "\t\t\trc  =  gpio_request(bt_debug_gpio, \"bt_debug_n\");\n"
                "\t\t\tif  (rc)  {\n"
                "\t\t\t\tpr_err(\"unable to request Debug Gpio\\n\");\n"
                "\t\t\t}  else  {\n"
                "\t\t\t\tbt_debug_gpio_requested = true;\n"
                "\t\t\t\trc = gpio_direction_output(bt_debug_gpio,  1);\n",
            ),
            (
                "gpio_fail:\n"
                "\t\tif (bt_power_pdata->bt_gpio_sys_rst > 0)\n"
                "\t\t\tgpio_free(bt_power_pdata->bt_gpio_sys_rst);\n"
                "\t\tif (bt_power_pdata->bt_gpio_debug > 0)\n"
                "\t\t\tgpio_free(bt_power_pdata->bt_gpio_debug);\n",
                "gpio_fail:\n"
                "\t\tif (bt_power_pdata->bt_gpio_sys_rst > 0 &&\n"
                "\t\t    bt_reset_gpio_requested) {\n"
                "\t\t\tgpio_free(bt_power_pdata->bt_gpio_sys_rst);\n"
                "\t\t\tbt_reset_gpio_requested = false;\n"
                "\t\t}\n"
                "\t\tif (bt_power_pdata->bt_gpio_debug > 0 &&\n"
                "\t\t    bt_debug_gpio_requested) {\n"
                "\t\t\tgpio_free(bt_power_pdata->bt_gpio_debug);\n"
                "\t\t\tbt_debug_gpio_requested = false;\n"
                "\t\t}\n",
            ),
            (
                "\tret = rfkill_register(rfkill);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"rfkill register failed=%d\\n\", ret);\n"
                "\t\trfkill_destroy(rfkill);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tplatform_set_drvdata(pdev, rfkill);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void bluetooth_power_rfkill_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct rfkill *rfkill;\n"
                "\n"
                "\tpr_debug(\"%s\\n\", __func__);\n"
                "\n"
                "\trfkill = platform_get_drvdata(pdev);\n",
                "\tret = rfkill_register(rfkill);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"rfkill register failed=%d\\n\", ret);\n"
                "\t\tdevice_remove_file(&pdev->dev, &dev_attr_extldo);\n"
                "\t\trfkill_destroy(rfkill);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tplatform_set_drvdata(pdev, rfkill);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void bluetooth_power_rfkill_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct rfkill *rfkill;\n"
                "\n"
                "\tpr_debug(\"%s\\n\", __func__);\n"
                "\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_extldo);\n"
                "\trfkill = platform_get_drvdata(pdev);\n",
            ),
            (
                "\tstruct device_node *np = dev->of_node;\n"
                "\tconst char *vreg_name = vreg_data->name;\n"
                "\n"
                "\tpr_debug(\"%s: vreg dev tree parse for %s\\n\", __func__, vreg_name);\n"
                "\n"
                "\tsnprintf(prop_name, sizeof(prop_name), \"%s-supply\", vreg_name);\n"
                "\tif (of_parse_phandle(np, prop_name, 0)) {\n",
                "\tstruct device_node *np = dev->of_node;\n"
                "\tstruct device_node *phandle;\n"
                "\tconst char *vreg_name = vreg_data->name;\n"
                "\n"
                "\tpr_debug(\"%s: vreg dev tree parse for %s\\n\", __func__, vreg_name);\n"
                "\n"
                "\tsnprintf(prop_name, sizeof(prop_name), \"%s-supply\", vreg_name);\n"
                "\tphandle = of_parse_phandle(np, prop_name, 0);\n"
                "\tif (phandle) {\n"
                "\t\tof_node_put(phandle);\n",
            ),
            (
                "\tstruct device_node *np = dev->of_node;\n"
                "\n"
                "\tpr_debug(\"%s\\n\", __func__);\n"
                "\n"
                "\t*clk_data = NULL;\n"
                "\tif (of_parse_phandle(np, \"clocks\", 0)) {\n"
                "\t\tclk = devm_kzalloc(dev, sizeof(*clk), GFP_KERNEL);\n"
                "\t\tif (!clk) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* Allocated 20 bytes size buffer for clock name string */\n"
                "\t\tclk->name = devm_kzalloc(dev, 20, GFP_KERNEL);\n"
                "\n"
                "\t\t/* Parse clock name from node */\n"
                "\t\tret = of_property_read_string_index(np, \"clock-names\", 0,\n"
                "\t\t\t\t&(clk->name));\n",
                "\tstruct device_node *np = dev->of_node;\n"
                "\tstruct device_node *phandle;\n"
                "\n"
                "\tpr_debug(\"%s\\n\", __func__);\n"
                "\n"
                "\t*clk_data = NULL;\n"
                "\tphandle = of_parse_phandle(np, \"clocks\", 0);\n"
                "\tif (phandle) {\n"
                "\t\tof_node_put(phandle);\n"
                "\t\tclk = devm_kzalloc(dev, sizeof(*clk), GFP_KERNEL);\n"
                "\t\tif (!clk) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* Parse clock name from node */\n"
                "\t\tret = of_property_read_string_index(np, \"clock-names\", 0,\n"
                "\t\t\t\t&(clk->name));\n",
            ),
            (
                "\tfor (; i < num_vregs; i++) {\n"
                "\t\tret = bt_dt_parse_vreg_info(&(pdev->dev),\n"
                "\t\t\t\t\t    &bt_power_pdata->vreg_info[i]);\n"
                "\t\t/* No point to go further if failed to get regulator handler */\n"
                "\t\tif (ret)\n"
                "\t\t\tbreak;\n"
                "\t}\n",
                "\tfor (; i < num_vregs; i++) {\n"
                "\t\tret = bt_dt_parse_vreg_info(&(pdev->dev),\n"
                "\t\t\t\t\t    &bt_power_pdata->vreg_info[i]);\n"
                "\t\t/* No point to go further if failed to get regulator handler */\n"
                "\t\tif (ret) {\n"
                "\t\t\twhile (--i >= 0) {\n"
                "\t\t\t\tif (bt_power_pdata->vreg_info[i].reg) {\n"
                "\t\t\t\t\tregulator_put(bt_power_pdata->vreg_info[i].reg);\n"
                "\t\t\t\t\tbt_power_pdata->vreg_info[i].reg = NULL;\n"
                "\t\t\t\t\tbt_power_pdata->vreg_info[i].is_enabled = false;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "static void bt_power_vreg_put(void)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tstruct bt_power_vreg_data *vreg_info = NULL;\n"
                "\tint num_vregs = bt_power_pdata->num_vregs;\n"
                "\n"
                "\tfor (; i < num_vregs; i++) {\n"
                "\t\tvreg_info = &bt_power_pdata->vreg_info[i];\n"
                "\t\tif (vreg_info->reg)\n"
                "\t\t\tregulator_put(vreg_info->reg);\n"
                "\t}\n"
                "}\n",
                "static void bt_power_vreg_put(void)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tstruct bt_power_vreg_data *vreg_info = NULL;\n"
                "\tint num_vregs;\n"
                "\n"
                "\tif (!bt_power_pdata || !bt_power_pdata->vreg_info)\n"
                "\t\treturn;\n"
                "\n"
                "\tnum_vregs = bt_power_pdata->num_vregs;\n"
                "\tfor (; i < num_vregs; i++) {\n"
                "\t\tvreg_info = &bt_power_pdata->vreg_info[i];\n"
                "\t\tif (vreg_info->reg) {\n"
                "\t\t\tregulator_put(vreg_info->reg);\n"
                "\t\t\tvreg_info->reg = NULL;\n"
                "\t\t\tvreg_info->is_enabled = false;\n"
                "\t\t}\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\t} else {\n"
                "\t\tpr_err(\"%s: Failed to get platform data\\n\", __func__);\n"
                "\t\tgoto free_pdata;\n"
                "\t}\n"
                "\n"
                "\tif (bluetooth_power_rfkill_probe(pdev) < 0)\n"
                "\t\tgoto free_pdata;\n"
                "\n"
                "\tbtpdev = pdev;\n"
                "\tif (btpower_get_tcs_table_info(pdev, bt_power_pdata) < 0)\n"
                "\t\tpr_err(\"%s: Failed to get TCS table info\\n\", __func__);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "free_pdata:\n"
                "\tkfree(bt_power_pdata);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int bt_power_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tdev_dbg(&pdev->dev, \"%s\\n\", __func__);\n"
                "\n"
                "\tbluetooth_power_rfkill_remove(pdev);\n"
                "\tbt_power_vreg_put();\n"
                "\n"
                "\tkfree(bt_power_pdata);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\t} else {\n"
                "\t\tpr_err(\"%s: Failed to get platform data\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto free_pdata;\n"
                "\t}\n"
                "\n"
                "\tret = bluetooth_power_rfkill_probe(pdev);\n"
                "\tif (ret < 0) {\n"
                "\t\tbt_power_vreg_put();\n"
                "\t\tgoto free_pdata;\n"
                "\t}\n"
                "\n"
                "\tbtpdev = pdev;\n"
                "\tif (btpower_get_tcs_table_info(pdev, bt_power_pdata) < 0)\n"
                "\t\tpr_err(\"%s: Failed to get TCS table info\\n\", __func__);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "free_pdata:\n"
                "\tkfree(bt_power_pdata);\n"
                "\tbt_power_pdata = NULL;\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int bt_power_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tdev_dbg(&pdev->dev, \"%s\\n\", __func__);\n"
                "\n"
                "\tbluetooth_power_rfkill_remove(pdev);\n"
                "\tbt_power_vreg_put();\n"
                "\n"
                "\tkfree(bt_power_pdata);\n"
                "\tbt_power_pdata = NULL;\n"
                "\tbtpdev = NULL;\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\tswitch (cmd) {\n"
                "\tcase BT_CMD_SLIM_TEST:\n",
                "\tif (!bt_power_pdata)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tswitch (cmd) {\n"
                "\tcase BT_CMD_SLIM_TEST:\n",
            ),
            (
                "\tcase BT_CMD_SET_IPA_TCS_INFO:\n"
                "\t\tpr_err(\"%s: BT_CMD_SET_IPA_TCS_INFO\\n\", __func__);\n"
                "\t\tbtpower_enable_ipa_vreg(btpdev, bt_power_pdata);\n"
                "\t\tbreak;\n",
                "\tcase BT_CMD_SET_IPA_TCS_INFO:\n"
                "\t\tpr_err(\"%s: BT_CMD_SET_IPA_TCS_INFO\\n\", __func__);\n"
                "\t\tif (!btpdev)\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\tbtpower_enable_ipa_vreg(btpdev, bt_power_pdata);\n"
                "\t\tbreak;\n",
            ),
            (
                "\tif (device_create(bt_class, NULL, MKDEV(bt_major, 0),\n"
                "\t\tNULL, \"btpower\") == NULL) {\n"
                "\t\tpr_err(\"%s: failed to allocate char dev\\n\", __func__);\n"
                "\t\tgoto device_err;\n"
                "\t}\n"
                "\treturn 0;\n"
                "\n"
                "device_err:\n"
                "\tclass_destroy(bt_class);\n"
                "class_err:\n"
                "\tunregister_chrdev(bt_major, \"bt\");\n"
                "chrdev_err:\n",
                "\tif (IS_ERR(device_create(bt_class, NULL, MKDEV(bt_major, 0),\n"
                "\t\tNULL, \"btpower\"))) {\n"
                "\t\tpr_err(\"%s: failed to allocate char dev\\n\", __func__);\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto device_err;\n"
                "\t}\n"
                "\treturn 0;\n"
                "\n"
                "device_err:\n"
                "\tclass_destroy(bt_class);\n"
                "\tbt_class = NULL;\n"
                "class_err:\n"
                "\tunregister_chrdev(bt_major, \"bt\");\n"
                "\tbt_major = 0;\n"
                "chrdev_err:\n",
            ),
            (
                "static void __exit bluetooth_power_exit(void)\n"
                "{\n"
                "\tplatform_driver_unregister(&bt_power_driver);\n"
                "}\n",
                "static void __exit bluetooth_power_exit(void)\n"
                "{\n"
                "\tif (bt_class) {\n"
                "\t\tdevice_destroy(bt_class, MKDEV(bt_major, 0));\n"
                "\t\tclass_destroy(bt_class);\n"
                "\t\tbt_class = NULL;\n"
                "\t}\n"
                "\tif (bt_major > 0) {\n"
                "\t\tunregister_chrdev(bt_major, \"bt\");\n"
                "\t\tbt_major = 0;\n"
                "\t}\n"
                "\tplatform_driver_unregister(&bt_power_driver);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/bluetooth/btsdio.c — probe drvdata race & CVE-2023-1989 remove UAF
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bluetooth/btsdio.c",
        "/* COS17_R5_BTSDIO_FIX */",
        "btsdio.c fix sdio_set_drvdata race in probe and CVE-2023-1989 work UAF in remove",
        [
            (
                "\terr = hci_register_dev(hdev);\n"
                "\tif (err < 0) {\n"
                "\t\thci_free_dev(hdev);\n"
                "\t\treturn err;\n"
                "\t}\n"
                "\n"
                "\tsdio_set_drvdata(func, data);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void btsdio_remove(struct sdio_func *func)\n"
                "{\n"
                "\tstruct btsdio_data *data = sdio_get_drvdata(func);\n"
                "\tstruct hci_dev *hdev;\n"
                "\n"
                "\tBT_DBG(\"func %p\", func);\n"
                "\n"
                "\tif (!data)\n"
                "\t\treturn;\n"
                "\n"
                "\tcancel_work_sync(&data->work);\n"
                "\thdev = data->hdev;\n"
                "\n"
                "\tsdio_set_drvdata(func, NULL);\n"
                "\n"
                "\thci_unregister_dev(hdev);\n"
                "\n"
                "\thci_free_dev(hdev);\n"
                "}\n",
                "\tsdio_set_drvdata(func, data); /* COS17_R5_BTSDIO_FIX */\n"
                "\n"
                "\terr = hci_register_dev(hdev);\n"
                "\tif (err < 0) {\n"
                "\t\tsdio_set_drvdata(func, NULL);\n"
                "\t\thci_free_dev(hdev);\n"
                "\t\treturn err;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void btsdio_remove(struct sdio_func *func)\n"
                "{\n"
                "\tstruct btsdio_data *data = sdio_get_drvdata(func);\n"
                "\tstruct hci_dev *hdev;\n"
                "\n"
                "\tBT_DBG(\"func %p\", func);\n"
                "\n"
                "\tif (!data)\n"
                "\t\treturn;\n"
                "\n"
                "\thdev = data->hdev;\n"
                "\n"
                "\tsdio_set_drvdata(func, NULL);\n"
                "\n"
                "\thci_unregister_dev(hdev);\n"
                "\n"
                "\tcancel_work_sync(&data->work);\n"
                "\n"
                "\thci_free_dev(hdev);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/nfc/qti/nfc_common.c — preserves COS17_R2_NFC_KBUF_UAF_FIX & COS17_NFC_COMMON_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/nfc/qti/nfc_common.c",
        "/* COS17_R5_NFC_COMMON_FIX */",
        "nfc_common.c bound reset_ntf_len against NCI_RESET_NTF_LEN and clear dangling reg on error",
        [
            (
                "\tret = nfc_ldo_vote(nfc_dev);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"%s: LDO voting failed, ret = %d\\n\", __func__, ret);\n"
                "\t\tregulator_put(nfc_dev->reg);\n"
                "\t}\n",
                "\tret = nfc_ldo_vote(nfc_dev); /* COS17_R5_NFC_COMMON_FIX */\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"%s: LDO voting failed, ret = %d\\n\", __func__, ret);\n"
                "\t\tregulator_put(nfc_dev->reg);\n"
                "\t\tnfc_dev->reg = NULL;\n"
                "\t}\n",
            ),
            (
                "\tint ret = 0;\n"
                "\tunsigned char reset_ntf_len = 0;\n"
                "\tchar *nci_reset_cmd = NULL;\n",
                "\tint ret = 0;\n"
                "\tunsigned int reset_ntf_len = 0;\n"
                "\tchar *nci_reset_cmd = NULL;\n",
            ),
            (
                "\treset_ntf_len = NCI_HDR_LEN + nci_reset_ntf[NCI_PAYLOAD_LEN_IDX] - 1;\n"
                "\tif (reset_ntf_len > NCI_HDR_LEN) {\n",
                "\treset_ntf_len = NCI_HDR_LEN + (u8)nci_reset_ntf[NCI_PAYLOAD_LEN_IDX] - 1;\n"
                "\tif (reset_ntf_len > NCI_HDR_LEN && reset_ntf_len < NCI_RESET_NTF_LEN) {\n",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/nfc/qti/nfc_i2c_drv.c — preserves COS17_NFC_I2C_FIX & COS17_R2_NFC_GPIO_UNWIND_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/nfc/qti/nfc_i2c_drv.c",
        "/* COS17_R5_NFC_I2C_FIX */",
        "nfc_i2c_drv.c guard count==0 and short read before cold_reset header check",
        [
            (
                "\ti2c_dev = &nfc_dev->i2c_dev;\n"
                "\n"
                "\tif (count > nfc_dev->kbuflen)\n"
                "\t\tcount = nfc_dev->kbuflen;\n",
                "\ti2c_dev = &nfc_dev->i2c_dev; /* COS17_R5_NFC_I2C_FIX */\n"
                "\n"
                "\tif (!count)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (count > nfc_dev->kbuflen)\n"
                "\t\tcount = nfc_dev->kbuflen;\n",
            ),
            (
                "\tif (nfc_dev->cold_reset.rsp_pending\n"
                "\t\t&& (tmp[0] == COLD_RESET_RSP_GID)\n"
                "\t\t&& (tmp[1] == COLD_RESET_OID)) {\n",
                "\tif (nfc_dev->cold_reset.rsp_pending && ret >= NCI_HDR_LEN\n"
                "\t\t&& (tmp[0] == COLD_RESET_RSP_GID)\n"
                "\t\t&& (tmp[1] == COLD_RESET_OID)) {\n",
            ),
        ],
    )

    # =========================================================================
    # 14. net/bluetooth/a2mp.c — OOB read / skb_pull panic, NULL mgr/bredr_chan, assoc leak
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/a2mp.c",
        "/* COS17_R5_BT_A2MP_FIX */",
        "a2mp.c fix discover_req len underflow, chan_recv_cb NULL/OOB/loop, bredr_chan NULL, and ctrl->assoc leaks",
        [
            (
                "\tif (len < sizeof(*req))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tskb_pull(skb, sizeof(*req));\n"
                "\n"
                "\text_feat = le16_to_cpu(req->ext_feat);\n",
                "\tif (len < sizeof(*req))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlen -= sizeof(*req); /* COS17_R5_BT_A2MP_FIX */\n"
                "\tskb_pull(skb, sizeof(*req));\n"
                "\n"
                "\text_feat = le16_to_cpu(req->ext_feat);\n",
            ),
            (
                "\t\tctrl->assoc = assoc;\n"
                "\t\tctrl->assoc_len = assoc_len;\n"
                "\t\tctrl->assoc_rem_len = assoc_len;\n"
                "\t\tctrl->assoc_len_so_far = 0;\n"
                "\n"
                "\t\tamp_ctrl_put(ctrl);\n"
                "\t}\n"
                "\n"
                "\t/* Create Phys Link */\n",
                "\t\tkfree(ctrl->assoc);\n"
                "\t\tctrl->assoc = assoc;\n"
                "\t\tctrl->assoc_len = assoc_len;\n"
                "\t\tctrl->assoc_rem_len = assoc_len;\n"
                "\t\tctrl->assoc_len_so_far = 0;\n"
                "\n"
                "\t\tamp_ctrl_put(ctrl);\n"
                "\t}\n"
                "\n"
                "\t/* Create Phys Link */\n",
            ),
            (
                "\tmgr->bredr_chan->remote_amp_id = rsp->id;\n",
                "\tif (mgr->bredr_chan)\n"
                "\t\tmgr->bredr_chan->remote_amp_id = rsp->id;\n",
            ),
            (
                "\t\tctrl->assoc = assoc;\n"
                "\t\tctrl->assoc_len = assoc_len;\n"
                "\t\tctrl->assoc_rem_len = assoc_len;\n"
                "\t\tctrl->assoc_len_so_far = 0;\n"
                "\n"
                "\t\tamp_ctrl_put(ctrl);\n"
                "\t}\n"
                "\n"
                "\thcon = phylink_add(hdev, mgr, req->local_id, false);\n",
                "\t\tkfree(ctrl->assoc);\n"
                "\t\tctrl->assoc = assoc;\n"
                "\t\tctrl->assoc_len = assoc_len;\n"
                "\t\tctrl->assoc_rem_len = assoc_len;\n"
                "\t\tctrl->assoc_len_so_far = 0;\n"
                "\n"
                "\t\tamp_ctrl_put(ctrl);\n"
                "\t}\n"
                "\n"
                "\thcon = phylink_add(hdev, mgr, req->local_id, false);\n",
            ),
            (
                "\tstruct a2mp_cmd *hdr;\n"
                "\tstruct amp_mgr *mgr = chan->data;\n"
                "\tint err = 0;\n"
                "\n"
                "\tamp_mgr_get(mgr);\n"
                "\n"
                "\twhile (skb->len >= sizeof(*hdr)) {\n"
                "\t\tu16 len;\n"
                "\n"
                "\t\thdr = (void *) skb->data;\n"
                "\t\tlen = le16_to_cpu(hdr->len);\n",
                "\tstruct a2mp_cmd *hdr;\n"
                "\tstruct amp_mgr *mgr = chan->data;\n"
                "\tu8 code = 0, ident = 0;\n"
                "\tint err = 0;\n"
                "\n"
                "\tif (!mgr) {\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tamp_mgr_get(mgr);\n"
                "\n"
                "\twhile (skb->len >= sizeof(*hdr)) {\n"
                "\t\tu16 len;\n"
                "\n"
                "\t\thdr = (void *) skb->data;\n"
                "\t\tlen = le16_to_cpu(hdr->len);\n"
                "\t\tcode = hdr->code;\n"
                "\t\tident = hdr->ident;\n",
            ),
            (
                "\t\tdefault:\n"
                "\t\t\tBT_ERR(\"Unknown A2MP sig cmd 0x%2.2x\", hdr->code);\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (err) {\n"
                "\t\tstruct a2mp_cmd_rej rej;\n"
                "\n"
                "\t\tmemset(&rej, 0, sizeof(rej));\n"
                "\n"
                "\t\trej.reason = cpu_to_le16(0);\n"
                "\t\thdr = (void *) skb->data;\n"
                "\n"
                "\t\tBT_DBG(\"Send A2MP Rej: cmd 0x%2.2x err %d\", hdr->code, err);\n"
                "\n"
                "\t\ta2mp_send(mgr, A2MP_COMMAND_REJ, hdr->ident, sizeof(rej),\n"
                "\t\t\t  &rej);\n"
                "\t}\n",
                "\t\tdefault:\n"
                "\t\t\tBT_ERR(\"Unknown A2MP sig cmd 0x%2.2x\", hdr->code);\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (err)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (err) {\n"
                "\t\tstruct a2mp_cmd_rej rej;\n"
                "\n"
                "\t\tmemset(&rej, 0, sizeof(rej));\n"
                "\n"
                "\t\trej.reason = cpu_to_le16(0);\n"
                "\n"
                "\t\tBT_DBG(\"Send A2MP Rej: cmd 0x%2.2x err %d\", code, err);\n"
                "\n"
                "\t\ta2mp_send(mgr, A2MP_COMMAND_REJ, ident, sizeof(rej),\n"
                "\t\t\t  &rej);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 15. net/bluetooth/amp.c — NULL skb, assoc heap overflow, frag offset, hci_dev_put leak
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/amp.c",
        "/* COS17_R5_BT_AMP_FIX */",
        "amp.c fix NULL skb & assoc heap overflow, frag offset/bounds, and bredr_hdev refcount leak",
        [
            (
                "static void read_local_amp_assoc_complete(struct hci_dev *hdev, u8 status,\n"
                "\t\t\t\t\t  u16 opcode, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_rp_read_local_amp_assoc *rp = (void *)skb->data;\n"
                "\tstruct amp_assoc *assoc = &hdev->loc_assoc;\n"
                "\tsize_t rem_len, frag_len;\n"
                "\n"
                "\tBT_DBG(\"%s status 0x%2.2x\", hdev->name, rp->status);\n"
                "\n"
                "\tif (rp->status)\n"
                "\t\tgoto send_rsp;\n"
                "\n"
                "\tfrag_len = skb->len - sizeof(*rp);\n"
                "\trem_len = __le16_to_cpu(rp->rem_len);\n"
                "\n"
                "\tif (rem_len > frag_len) {\n"
                "\t\tBT_DBG(\"frag_len %zu rem_len %zu\", frag_len, rem_len);\n"
                "\n"
                "\t\tmemcpy(assoc->data + assoc->offset, rp->frag, frag_len);\n"
                "\t\tassoc->offset += frag_len;\n"
                "\n"
                "\t\t/* Read other fragments */\n"
                "\t\tamp_read_loc_assoc_frag(hdev, rp->phy_handle);\n"
                "\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(assoc->data + assoc->offset, rp->frag, rem_len);\n"
                "\tassoc->len = assoc->offset + rem_len;\n"
                "\tassoc->offset = 0;\n"
                "\n"
                "send_rsp:\n"
                "\t/* Send A2MP Rsp when all fragments are received */\n"
                "\ta2mp_send_getampassoc_rsp(hdev, rp->status);\n"
                "\ta2mp_send_create_phy_link_req(hdev, rp->status);\n"
                "}\n",
                "static void read_local_amp_assoc_complete(struct hci_dev *hdev, u8 status,\n"
                "\t\t\t\t\t  u16 opcode, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_rp_read_local_amp_assoc *rp; /* COS17_R5_BT_AMP_FIX */\n"
                "\tstruct amp_assoc *assoc = &hdev->loc_assoc;\n"
                "\tsize_t rem_len, frag_len;\n"
                "\tu8 rsp_status = HCI_ERROR_UNSPECIFIED;\n"
                "\n"
                "\tif (!skb || skb->len < sizeof(*rp))\n"
                "\t\tgoto send_rsp;\n"
                "\n"
                "\trp = (void *)skb->data;\n"
                "\trsp_status = rp->status;\n"
                "\n"
                "\tBT_DBG(\"%s status 0x%2.2x\", hdev->name, rp->status);\n"
                "\n"
                "\tif (rp->status)\n"
                "\t\tgoto send_rsp;\n"
                "\n"
                "\tfrag_len = skb->len - sizeof(*rp);\n"
                "\trem_len = __le16_to_cpu(rp->rem_len);\n"
                "\n"
                "\tif (rem_len > frag_len) {\n"
                "\t\tBT_DBG(\"frag_len %zu rem_len %zu\", frag_len, rem_len);\n"
                "\n"
                "\t\tif (assoc->offset + frag_len > sizeof(assoc->data)) {\n"
                "\t\t\tassoc->offset = 0;\n"
                "\t\t\trsp_status = HCI_ERROR_UNSPECIFIED;\n"
                "\t\t\tgoto send_rsp;\n"
                "\t\t}\n"
                "\n"
                "\t\tmemcpy(assoc->data + assoc->offset, rp->frag, frag_len);\n"
                "\t\tassoc->offset += frag_len;\n"
                "\n"
                "\t\t/* Read other fragments */\n"
                "\t\tamp_read_loc_assoc_frag(hdev, rp->phy_handle);\n"
                "\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (assoc->offset + rem_len > sizeof(assoc->data)) {\n"
                "\t\tassoc->offset = 0;\n"
                "\t\trsp_status = HCI_ERROR_UNSPECIFIED;\n"
                "\t\tgoto send_rsp;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(assoc->data + assoc->offset, rp->frag, rem_len);\n"
                "\tassoc->len = assoc->offset + rem_len;\n"
                "\tassoc->offset = 0;\n"
                "\n"
                "send_rsp:\n"
                "\t/* Send A2MP Rsp when all fragments are received */\n"
                "\ta2mp_send_getampassoc_rsp(hdev, rsp_status);\n"
                "\ta2mp_send_create_phy_link_req(hdev, rsp_status);\n"
                "}\n",
            ),
            (
                "static void write_remote_amp_assoc_complete(struct hci_dev *hdev, u8 status,\n"
                "\t\t\t\t\t    u16 opcode, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_rp_write_remote_amp_assoc *rp = (void *)skb->data;\n"
                "\n"
                "\tBT_DBG(\"%s status 0x%2.2x phy_handle 0x%2.2x\",\n",
                "static void write_remote_amp_assoc_complete(struct hci_dev *hdev, u8 status,\n"
                "\t\t\t\t\t    u16 opcode, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_rp_write_remote_amp_assoc *rp;\n"
                "\n"
                "\tif (!skb || skb->len < sizeof(*rp))\n"
                "\t\treturn;\n"
                "\n"
                "\trp = (void *)skb->data;\n"
                "\n"
                "\tBT_DBG(\"%s status 0x%2.2x phy_handle 0x%2.2x\",\n",
            ),
            (
                "\tfrag_len = min_t(u16, 248, ctrl->assoc_rem_len);\n"
                "\tlen = frag_len + sizeof(*cp);\n"
                "\n"
                "\tcp = kzalloc(len, GFP_KERNEL);\n"
                "\tif (!cp) {\n"
                "\t\tamp_ctrl_put(ctrl);\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tBT_DBG(\"hcon %p ctrl %p frag_len %u assoc_len %u rem_len %u\",\n"
                "\t       hcon, ctrl, frag_len, ctrl->assoc_len, ctrl->assoc_rem_len);\n"
                "\n"
                "\tcp->phy_handle = hcon->handle;\n"
                "\tcp->len_so_far = cpu_to_le16(ctrl->assoc_len_so_far);\n"
                "\tcp->rem_len = cpu_to_le16(ctrl->assoc_rem_len);\n"
                "\tmemcpy(cp->frag, ctrl->assoc, frag_len);\n",
                "\tfrag_len = min_t(u16, 248, ctrl->assoc_rem_len);\n"
                "\tif (!ctrl->assoc ||\n"
                "\t    ctrl->assoc_len_so_far + frag_len > ctrl->assoc_len) {\n"
                "\t\tamp_ctrl_put(ctrl);\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\tlen = frag_len + sizeof(*cp);\n"
                "\n"
                "\tcp = kzalloc(len, GFP_KERNEL);\n"
                "\tif (!cp) {\n"
                "\t\tamp_ctrl_put(ctrl);\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tBT_DBG(\"hcon %p ctrl %p frag_len %u assoc_len %u rem_len %u\",\n"
                "\t       hcon, ctrl, frag_len, ctrl->assoc_len, ctrl->assoc_rem_len);\n"
                "\n"
                "\tcp->phy_handle = hcon->handle;\n"
                "\tcp->len_so_far = cpu_to_le16(ctrl->assoc_len_so_far);\n"
                "\tcp->rem_len = cpu_to_le16(ctrl->assoc_rem_len);\n"
                "\tmemcpy(cp->frag, ctrl->assoc + ctrl->assoc_len_so_far, frag_len);\n",
            ),
            (
                "\tif (!bredr_hdev || !mgr || !mgr->bredr_chan)\n"
                "\t\treturn;\n",
                "\tif (!bredr_hdev || !mgr || !mgr->bredr_chan) {\n"
                "\t\tif (bredr_hdev)\n"
                "\t\t\thci_dev_put(bredr_hdev);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 16. net/bluetooth/ecdh_helper.c — async KPP -EBUSY stack UAF
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/ecdh_helper.c",
        "/* COS17_R5_BT_ECDH_FIX */",
        "ecdh_helper.c wait on -EBUSY backlog in both KPP async operations",
        [
            (
                "\terr = crypto_kpp_compute_shared_secret(req);\n"
                "\tif (err == -EINPROGRESS) {\n",
                "\terr = crypto_kpp_compute_shared_secret(req);\n"
                "\tif (err == -EINPROGRESS || err == -EBUSY) { /* COS17_R5_BT_ECDH_FIX */\n",
            ),
            (
                "\terr = crypto_kpp_generate_public_key(req);\n"
                "\tif (err == -EINPROGRESS) {\n",
                "\terr = crypto_kpp_generate_public_key(req);\n"
                "\tif (err == -EINPROGRESS || err == -EBUSY) {\n",
            ),
        ],
    )

    # =========================================================================
    # 17. net/bluetooth/hci_conn.c — NULL conn in create_le_conn_complete
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/hci_conn.c",
        "/* COS17_R5_BT_HCI_CONN_FIX */",
        "hci_conn.c guard NULL conn in create_le_conn_complete",
        [
            (
                "\tconn = hci_lookup_le_connect(hdev);\n"
                "\n"
                "\tif (!status) {\n"
                "\t\thci_connect_le_scan_cleanup(conn);\n"
                "\t\tgoto done;\n"
                "\t}\n",
                "\tconn = hci_lookup_le_connect(hdev);\n"
                "\n"
                "\tif (!status) { /* COS17_R5_BT_HCI_CONN_FIX */\n"
                "\t\tif (conn)\n"
                "\t\t\thci_connect_le_scan_cleanup(conn);\n"
                "\t\tgoto done;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 18. net/bluetooth/hci_core.c — active delayed_work reinit, ACL/SCO len bounds, skb leaks
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/hci_core.c",
        "/* COS17_R5_BT_HCI_CORE_FIX */",
        "hci_core.c avoid re-init of active rpa_expired_cb, check ACL/SCO hdr len, and fix skb leaks",
        [
            (
                "\t\tadv_instance->pending = true;\n"
                "\t\tadv_instance->instance = instance;\n"
                "\t\tlist_add(&adv_instance->list, &hdev->adv_instances);\n"
                "\t\thdev->adv_instance_cnt++;\n"
                "\t}\n",
                "\t\tadv_instance->pending = true; /* COS17_R5_BT_HCI_CORE_FIX */\n"
                "\t\tadv_instance->instance = instance;\n"
                "\t\tINIT_DELAYED_WORK(&adv_instance->rpa_expired_cb,\n"
                "\t\t\t\t  adv_instance_rpa_expired);\n"
                "\t\tlist_add(&adv_instance->list, &hdev->adv_instances);\n"
                "\t\thdev->adv_instance_cnt++;\n"
                "\t}\n",
            ),
            (
                "\tadv_instance->tx_power = HCI_TX_POWER_INVALID;\n"
                "\n"
                "\tINIT_DELAYED_WORK(&adv_instance->rpa_expired_cb,\n"
                "\t\t\t  adv_instance_rpa_expired);\n"
                "\n"
                "\tBT_DBG(\"%s for %dMR\", hdev->name, instance);\n",
                "\tadv_instance->tx_power = HCI_TX_POWER_INVALID;\n"
                "\n"
                "\tBT_DBG(\"%s for %dMR\", hdev->name, instance);\n",
            ),
            (
                "\tdefault:\n"
                "\t\tbt_dev_err(hdev, \"unknown dev_type %d\", hdev->dev_type);\n"
                "\t\treturn;\n",
                "\tdefault:\n"
                "\t\tbt_dev_err(hdev, \"unknown dev_type %d\", hdev->dev_type);\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn;\n",
            ),
            (
                "\t\t\tskb = skb_dequeue(&chan->data_q);\n"
                "\n"
                "\t\t\tblocks = __get_blocks(hdev, skb);\n"
                "\t\t\tif (blocks > hdev->block_cnt)\n"
                "\t\t\t\treturn;\n",
                "\t\t\tblocks = __get_blocks(hdev, skb);\n"
                "\t\t\tif (blocks > hdev->block_cnt)\n"
                "\t\t\t\treturn;\n"
                "\n"
                "\t\t\tskb = skb_dequeue(&chan->data_q);\n",
            ),
            (
                "static void hci_acldata_packet(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_acl_hdr *hdr = (void *) skb->data;\n"
                "\tstruct hci_conn *conn;\n"
                "\t__u16 handle, flags;\n"
                "\n"
                "\tskb_pull(skb, HCI_ACL_HDR_SIZE);\n",
                "static void hci_acldata_packet(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_acl_hdr *hdr;\n"
                "\tstruct hci_conn *conn;\n"
                "\t__u16 handle, flags;\n"
                "\n"
                "\tif (skb->len < HCI_ACL_HDR_SIZE) {\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\thdr = (void *) skb->data;\n"
                "\tskb_pull(skb, HCI_ACL_HDR_SIZE);\n",
            ),
            (
                "static void hci_scodata_packet(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_sco_hdr *hdr = (void *) skb->data;\n"
                "\tstruct hci_conn *conn;\n"
                "\t__u16 handle;\n"
                "\n"
                "\tskb_pull(skb, HCI_SCO_HDR_SIZE);\n",
                "static void hci_scodata_packet(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_sco_hdr *hdr;\n"
                "\tstruct hci_conn *conn;\n"
                "\t__u16 handle;\n"
                "\n"
                "\tif (skb->len < HCI_SCO_HDR_SIZE) {\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\thdr = (void *) skb->data;\n"
                "\tskb_pull(skb, HCI_SCO_HDR_SIZE);\n",
            ),
        ],
    )

    # =========================================================================
    # 19. net/bluetooth/hci_event.c — OOB reads / skb_pull panics, hci_dev_lock UAFs, NULL link, sent underflow
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/hci_event.c",
        "/* COS17_R5_BT_HCI_EVENT_FIX */",
        "hci_event.c fix event/adv/inquiry OOB reads, missing hci_dev_lock in 5 handlers, NULL conn->link, and sent underflow",
        [
            (
                "static void hci_inquiry_result_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct inquiry_data data;\n"
                "\tstruct inquiry_info *info = (void *) (skb->data + 1);\n"
                "\tint num_rsp = *((__u8 *) skb->data);\n",
                "static void hci_inquiry_result_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct inquiry_data data; /* COS17_R5_BT_HCI_EVENT_FIX */\n"
                "\tstruct inquiry_info *info;\n"
                "\tint num_rsp;\n"
                "\n"
                "\tif (skb->len < 1)\n"
                "\t\treturn;\n"
                "\n"
                "\tinfo = (void *) (skb->data + 1);\n"
                "\tnum_rsp = *((__u8 *) skb->data);\n",
            ),
            (
                "\tmemcpy(conn->dev_class, ev->dev_class, 3);\n"
                "\n"
                "\thci_dev_unlock(hdev);\n"
                "\n"
                "\tif (ev->link_type == ACL_LINK ||\n",
                "\tmemcpy(conn->dev_class, ev->dev_class, 3);\n"
                "\n"
                "\tif (ev->link_type == ACL_LINK ||\n",
            ),
            (
                "\t} else {\n"
                "\t\tconn->state = BT_CONNECT2;\n"
                "\t\thci_connect_cfm(conn, 0);\n"
                "\t}\n"
                "}\n",
                "\t} else {\n"
                "\t\tconn->state = BT_CONNECT2;\n"
                "\t\thci_connect_cfm(conn, 0);\n"
                "\t}\n"
                "\n"
                "\thci_dev_unlock(hdev);\n"
                "}\n",
            ),
            (
                "\tstruct hci_ev_cmd_complete *ev = (void *) skb->data;\n"
                "\n"
                "\t*opcode = __le16_to_cpu(ev->opcode);\n"
                "\t*status = skb->data[sizeof(*ev)];\n"
                "\n"
                "\tskb_pull(skb, sizeof(*ev));\n",
                "\tstruct hci_ev_cmd_complete *ev;\n"
                "\n"
                "\tif (skb->len < sizeof(*ev))\n"
                "\t\treturn;\n"
                "\n"
                "\tev = (void *) skb->data;\n"
                "\t*opcode = __le16_to_cpu(ev->opcode);\n"
                "\t*status = skb->len > sizeof(*ev) ? skb->data[sizeof(*ev)] : 0;\n"
                "\n"
                "\tskb_pull(skb, sizeof(*ev));\n",
            ),
            (
                "\tstruct hci_ev_cmd_status *ev = (void *) skb->data;\n"
                "\n"
                "\tskb_pull(skb, sizeof(*ev));\n"
                "\n"
                "\t*opcode = __le16_to_cpu(ev->opcode);\n"
                "\t*status = ev->status;\n",
                "\tstruct hci_ev_cmd_status *ev;\n"
                "\n"
                "\tif (skb->len < sizeof(*ev))\n"
                "\t\treturn;\n"
                "\n"
                "\tev = (void *) skb->data;\n"
                "\tskb_pull(skb, sizeof(*ev));\n"
                "\n"
                "\t*opcode = __le16_to_cpu(ev->opcode);\n"
                "\t*status = ev->status;\n",
            ),
            (
                "\t\tconn->sent -= block_count;\n",
                "\t\tif (conn->sent >= block_count)\n"
                "\t\t\tconn->sent -= block_count;\n"
                "\t\telse\n"
                "\t\t\tconn->sent = 0;\n",
            ),
            (
                "static void hci_inquiry_result_with_rssi_evt(struct hci_dev *hdev,\n"
                "\t\t\t\t\t     struct sk_buff *skb)\n"
                "{\n"
                "\tstruct inquiry_data data;\n"
                "\tint num_rsp = *((__u8 *) skb->data);\n",
                "static void hci_inquiry_result_with_rssi_evt(struct hci_dev *hdev,\n"
                "\t\t\t\t\t     struct sk_buff *skb)\n"
                "{\n"
                "\tstruct inquiry_data data;\n"
                "\tint num_rsp;\n"
                "\n"
                "\tif (skb->len < 1)\n"
                "\t\treturn;\n"
                "\n"
                "\tnum_rsp = *((__u8 *) skb->data);\n",
            ),
            (
                "\t\tif (conn->out) {\n"
                "\t\t\tconn->pkt_type = (hdev->esco_type & SCO_ESCO_MASK) |\n"
                "\t\t\t\t\t(hdev->esco_type & EDR_ESCO_MASK);\n"
                "\t\t\tif (hci_setup_sync(conn, conn->link->handle))\n",
                "\t\tif (conn->out && conn->link) {\n"
                "\t\t\tconn->pkt_type = (hdev->esco_type & SCO_ESCO_MASK) |\n"
                "\t\t\t\t\t(hdev->esco_type & EDR_ESCO_MASK);\n"
                "\t\t\tif (hci_setup_sync(conn, conn->link->handle))\n",
            ),
            (
                "static void hci_extended_inquiry_result_evt(struct hci_dev *hdev,\n"
                "\t\t\t\t\t    struct sk_buff *skb)\n"
                "{\n"
                "\tstruct inquiry_data data;\n"
                "\tstruct extended_inquiry_info *info = (void *) (skb->data + 1);\n"
                "\tint num_rsp = *((__u8 *) skb->data);\n"
                "\tsize_t eir_len;\n",
                "static void hci_extended_inquiry_result_evt(struct hci_dev *hdev,\n"
                "\t\t\t\t\t    struct sk_buff *skb)\n"
                "{\n"
                "\tstruct inquiry_data data;\n"
                "\tstruct extended_inquiry_info *info;\n"
                "\tint num_rsp;\n"
                "\tsize_t eir_len;\n"
                "\n"
                "\tif (skb->len < 1)\n"
                "\t\treturn;\n"
                "\n"
                "\tinfo = (void *) (skb->data + 1);\n"
                "\tnum_rsp = *((__u8 *) skb->data);\n",
            ),
            (
                "static void hci_user_passkey_notify_evt(struct hci_dev *hdev,\n"
                "\t\t\t\t\tstruct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_ev_user_passkey_notify *ev = (void *) skb->data;\n"
                "\tstruct hci_conn *conn;\n"
                "\n"
                "\tBT_DBG(\"%s\", hdev->name);\n"
                "\n"
                "\tconn = hci_conn_hash_lookup_ba(hdev, ACL_LINK, &ev->bdaddr);\n"
                "\tif (!conn)\n"
                "\t\treturn;\n"
                "\n"
                "\tconn->passkey_notify = __le32_to_cpu(ev->passkey);\n"
                "\tconn->passkey_entered = 0;\n"
                "\n"
                "\tif (hci_dev_test_flag(hdev, HCI_MGMT))\n"
                "\t\tmgmt_user_passkey_notify(hdev, &conn->dst, conn->type,\n"
                "\t\t\t\t\t conn->dst_type, conn->passkey_notify,\n"
                "\t\t\t\t\t conn->passkey_entered);\n"
                "}\n"
                "\n"
                "static void hci_keypress_notify_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_ev_keypress_notify *ev = (void *) skb->data;\n"
                "\tstruct hci_conn *conn;\n"
                "\n"
                "\tBT_DBG(\"%s\", hdev->name);\n"
                "\n"
                "\tconn = hci_conn_hash_lookup_ba(hdev, ACL_LINK, &ev->bdaddr);\n"
                "\tif (!conn)\n"
                "\t\treturn;\n"
                "\n"
                "\tswitch (ev->type) {\n"
                "\tcase HCI_KEYPRESS_STARTED:\n"
                "\t\tconn->passkey_entered = 0;\n"
                "\t\treturn;\n"
                "\n"
                "\tcase HCI_KEYPRESS_ENTERED:\n"
                "\t\tconn->passkey_entered++;\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase HCI_KEYPRESS_ERASED:\n"
                "\t\tconn->passkey_entered--;\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase HCI_KEYPRESS_CLEARED:\n"
                "\t\tconn->passkey_entered = 0;\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase HCI_KEYPRESS_COMPLETED:\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (hci_dev_test_flag(hdev, HCI_MGMT))\n"
                "\t\tmgmt_user_passkey_notify(hdev, &conn->dst, conn->type,\n"
                "\t\t\t\t\t conn->dst_type, conn->passkey_notify,\n"
                "\t\t\t\t\t conn->passkey_entered);\n"
                "}\n",
                "static void hci_user_passkey_notify_evt(struct hci_dev *hdev,\n"
                "\t\t\t\t\tstruct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_ev_user_passkey_notify *ev = (void *) skb->data;\n"
                "\tstruct hci_conn *conn;\n"
                "\n"
                "\tBT_DBG(\"%s\", hdev->name);\n"
                "\n"
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\tconn = hci_conn_hash_lookup_ba(hdev, ACL_LINK, &ev->bdaddr);\n"
                "\tif (!conn)\n"
                "\t\tgoto unlock;\n"
                "\n"
                "\tconn->passkey_notify = __le32_to_cpu(ev->passkey);\n"
                "\tconn->passkey_entered = 0;\n"
                "\n"
                "\tif (hci_dev_test_flag(hdev, HCI_MGMT))\n"
                "\t\tmgmt_user_passkey_notify(hdev, &conn->dst, conn->type,\n"
                "\t\t\t\t\t conn->dst_type, conn->passkey_notify,\n"
                "\t\t\t\t\t conn->passkey_entered);\n"
                "\n"
                "unlock:\n"
                "\thci_dev_unlock(hdev);\n"
                "}\n"
                "\n"
                "static void hci_keypress_notify_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_ev_keypress_notify *ev = (void *) skb->data;\n"
                "\tstruct hci_conn *conn;\n"
                "\n"
                "\tBT_DBG(\"%s\", hdev->name);\n"
                "\n"
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\tconn = hci_conn_hash_lookup_ba(hdev, ACL_LINK, &ev->bdaddr);\n"
                "\tif (!conn)\n"
                "\t\tgoto unlock;\n"
                "\n"
                "\tswitch (ev->type) {\n"
                "\tcase HCI_KEYPRESS_STARTED:\n"
                "\t\tconn->passkey_entered = 0;\n"
                "\t\tgoto unlock;\n"
                "\n"
                "\tcase HCI_KEYPRESS_ENTERED:\n"
                "\t\tconn->passkey_entered++;\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase HCI_KEYPRESS_ERASED:\n"
                "\t\tconn->passkey_entered--;\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase HCI_KEYPRESS_CLEARED:\n"
                "\t\tconn->passkey_entered = 0;\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase HCI_KEYPRESS_COMPLETED:\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\n"
                "\tif (hci_dev_test_flag(hdev, HCI_MGMT))\n"
                "\t\tmgmt_user_passkey_notify(hdev, &conn->dst, conn->type,\n"
                "\t\t\t\t\t conn->dst_type, conn->passkey_notify,\n"
                "\t\t\t\t\t conn->passkey_entered);\n"
                "\n"
                "unlock:\n"
                "\thci_dev_unlock(hdev);\n"
                "}\n",
            ),
            (
                "\tBT_DBG(\"%s log_handle 0x%4.4x phy_handle 0x%2.2x status 0x%2.2x\",\n"
                "\t       hdev->name, le16_to_cpu(ev->handle), ev->phy_handle,\n"
                "\t       ev->status);\n"
                "\n"
                "\thcon = hci_conn_hash_lookup_handle(hdev, ev->phy_handle);\n"
                "\tif (!hcon)\n"
                "\t\treturn;\n"
                "\n"
                "\t/* Create AMP hchan */\n"
                "\thchan = hci_chan_create(hcon);\n"
                "\tif (!hchan)\n"
                "\t\treturn;\n"
                "\n"
                "\thchan->handle = le16_to_cpu(ev->handle);\n"
                "\thchan->amp = true;\n"
                "\n"
                "\tBT_DBG(\"hcon %p mgr %p hchan %p\", hcon, hcon->amp_mgr, hchan);\n"
                "\n"
                "\tmgr = hcon->amp_mgr;\n"
                "\tif (mgr && mgr->bredr_chan) {\n"
                "\t\tstruct l2cap_chan *bredr_chan = mgr->bredr_chan;\n"
                "\n"
                "\t\tl2cap_chan_lock(bredr_chan);\n"
                "\n"
                "\t\tbredr_chan->conn->mtu = hdev->block_mtu;\n"
                "\t\tl2cap_logical_cfm(bredr_chan, hchan, 0);\n"
                "\t\thci_conn_hold(hcon);\n"
                "\n"
                "\t\tl2cap_chan_unlock(bredr_chan);\n"
                "\t}\n"
                "}\n",
                "\tBT_DBG(\"%s log_handle 0x%4.4x phy_handle 0x%2.2x status 0x%2.2x\",\n"
                "\t       hdev->name, le16_to_cpu(ev->handle), ev->phy_handle,\n"
                "\t       ev->status);\n"
                "\n"
                "\tif (ev->status)\n"
                "\t\treturn;\n"
                "\n"
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\thcon = hci_conn_hash_lookup_handle(hdev, ev->phy_handle);\n"
                "\tif (!hcon)\n"
                "\t\tgoto unlock;\n"
                "\n"
                "\t/* Create AMP hchan */\n"
                "\thchan = hci_chan_create(hcon);\n"
                "\tif (!hchan)\n"
                "\t\tgoto unlock;\n"
                "\n"
                "\thchan->handle = le16_to_cpu(ev->handle);\n"
                "\thchan->amp = true;\n"
                "\n"
                "\tBT_DBG(\"hcon %p mgr %p hchan %p\", hcon, hcon->amp_mgr, hchan);\n"
                "\n"
                "\tmgr = hcon->amp_mgr;\n"
                "\tif (mgr && mgr->bredr_chan) {\n"
                "\t\tstruct l2cap_chan *bredr_chan = mgr->bredr_chan;\n"
                "\n"
                "\t\tl2cap_chan_lock(bredr_chan);\n"
                "\n"
                "\t\tif (bredr_chan->conn)\n"
                "\t\t\tbredr_chan->conn->mtu = hdev->block_mtu;\n"
                "\t\tl2cap_logical_cfm(bredr_chan, hchan, 0);\n"
                "\t\thci_conn_hold(hcon);\n"
                "\n"
                "\t\tl2cap_chan_unlock(bredr_chan);\n"
                "\t}\n"
                "\n"
                "unlock:\n"
                "\thci_dev_unlock(hdev);\n"
                "}\n",
            ),
            (
                "static void hci_le_ext_adv_term_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_evt_le_ext_adv_set_term *ev = (void *) skb->data;\n"
                "\tstruct hci_conn *conn;\n"
                "\n"
                "\tBT_DBG(\"%s status 0x%2.2x\", hdev->name, ev->status);\n"
                "\n"
                "\tif (ev->status) {\n"
                "\t\tstruct adv_info *adv;\n"
                "\n"
                "\t\tadv = hci_find_adv_instance(hdev, ev->handle);\n"
                "\t\tif (!adv)\n"
                "\t\t\treturn;\n"
                "\n"
                "\t\t/* Remove advertising as it has been terminated */\n"
                "\t\thci_remove_adv_instance(hdev, ev->handle);\n"
                "\t\tmgmt_advertising_removed(NULL, hdev, ev->handle);\n"
                "\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tconn = hci_conn_hash_lookup_handle(hdev, __le16_to_cpu(ev->conn_handle));\n"
                "\tif (conn) {\n"
                "\t\tstruct adv_info *adv_instance;\n"
                "\n"
                "\t\tif (hdev->adv_addr_type != ADDR_LE_DEV_RANDOM ||\n"
                "\t\t    bacmp(&conn->resp_addr, BDADDR_ANY))\n"
                "\t\t\treturn;\n"
                "\n"
                "\t\tif (!hdev->cur_adv_instance) {\n"
                "\t\t\tbacpy(&conn->resp_addr, &hdev->random_addr);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tadv_instance = hci_find_adv_instance(hdev, hdev->cur_adv_instance);\n"
                "\t\tif (adv_instance)\n"
                "\t\t\tbacpy(&conn->resp_addr, &adv_instance->random_addr);\n"
                "\t}\n"
                "}\n",
                "static void hci_le_ext_adv_term_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_evt_le_ext_adv_set_term *ev = (void *) skb->data;\n"
                "\tstruct hci_conn *conn;\n"
                "\n"
                "\tBT_DBG(\"%s status 0x%2.2x\", hdev->name, ev->status);\n"
                "\n"
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\tif (ev->status) {\n"
                "\t\tstruct adv_info *adv;\n"
                "\n"
                "\t\tadv = hci_find_adv_instance(hdev, ev->handle);\n"
                "\t\tif (!adv)\n"
                "\t\t\tgoto unlock;\n"
                "\n"
                "\t\t/* Remove advertising as it has been terminated */\n"
                "\t\thci_remove_adv_instance(hdev, ev->handle);\n"
                "\t\tmgmt_advertising_removed(NULL, hdev, ev->handle);\n"
                "\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\n"
                "\tconn = hci_conn_hash_lookup_handle(hdev, __le16_to_cpu(ev->conn_handle));\n"
                "\tif (conn) {\n"
                "\t\tstruct adv_info *adv_instance;\n"
                "\n"
                "\t\tif (hdev->adv_addr_type != ADDR_LE_DEV_RANDOM ||\n"
                "\t\t    bacmp(&conn->resp_addr, BDADDR_ANY))\n"
                "\t\t\tgoto unlock;\n"
                "\n"
                "\t\tif (!hdev->cur_adv_instance) {\n"
                "\t\t\tbacpy(&conn->resp_addr, &hdev->random_addr);\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\n"
                "\t\tadv_instance = hci_find_adv_instance(hdev, hdev->cur_adv_instance);\n"
                "\t\tif (adv_instance)\n"
                "\t\t\tbacpy(&conn->resp_addr, &adv_instance->random_addr);\n"
                "\t}\n"
                "\n"
                "unlock:\n"
                "\thci_dev_unlock(hdev);\n"
                "}\n",
            ),
            (
                "static void hci_le_adv_report_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tu8 num_reports = skb->data[0];\n"
                "\tvoid *ptr = &skb->data[1];\n"
                "\n"
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\twhile (num_reports--) {\n"
                "\t\tstruct hci_ev_le_advertising_info *ev = ptr;\n"
                "\t\ts8 rssi;\n"
                "\n"
                "\t\tif (ptr > (void *)skb_tail_pointer(skb) - sizeof(*ev)) {\n"
                "\t\t\tbt_dev_err(hdev, \"Malicious advertising data.\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (ev->length <= HCI_MAX_AD_LENGTH &&\n"
                "\t\t    ev->data + ev->length <= skb_tail_pointer(skb)) {\n"
                "\t\t\trssi = ev->data[ev->length];\n"
                "\t\t\tprocess_adv_report(hdev, ev->evt_type, &ev->bdaddr,\n"
                "\t\t\t\t\t   ev->bdaddr_type, NULL, 0, rssi,\n"
                "\t\t\t\t\t   ev->data, ev->length, false);\n"
                "\t\t} else {\n"
                "\t\t\tbt_dev_err(hdev, \"Dropping invalid advertising data\");\n"
                "\t\t}\n"
                "\n"
                "\t\tptr += sizeof(*ev) + ev->length + 1;\n"
                "\t}\n"
                "\n"
                "\thci_dev_unlock(hdev);\n"
                "}\n",
                "static void hci_le_adv_report_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tu8 num_reports;\n"
                "\tu8 *ptr;\n"
                "\tu8 *end;\n"
                "\n"
                "\tif (skb->len < 1)\n"
                "\t\treturn;\n"
                "\n"
                "\tnum_reports = skb->data[0];\n"
                "\tptr = &skb->data[1];\n"
                "\tend = skb_tail_pointer(skb);\n"
                "\n"
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\twhile (num_reports--) {\n"
                "\t\tstruct hci_ev_le_advertising_info *ev;\n"
                "\t\ts8 rssi;\n"
                "\n"
                "\t\tif ((size_t)(end - ptr) < sizeof(*ev)) {\n"
                "\t\t\tbt_dev_err(hdev, \"Malicious advertising data.\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tev = (void *)ptr;\n"
                "\t\tif ((size_t)(end - ev->data) < (size_t)ev->length + 1) {\n"
                "\t\t\tbt_dev_err(hdev, \"Dropping invalid advertising data\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (ev->length <= HCI_MAX_AD_LENGTH) {\n"
                "\t\t\trssi = ev->data[ev->length];\n"
                "\t\t\tprocess_adv_report(hdev, ev->evt_type, &ev->bdaddr,\n"
                "\t\t\t\t\t   ev->bdaddr_type, NULL, 0, rssi,\n"
                "\t\t\t\t\t   ev->data, ev->length, false);\n"
                "\t\t} else {\n"
                "\t\t\tbt_dev_err(hdev, \"Dropping invalid advertising data\");\n"
                "\t\t}\n"
                "\n"
                "\t\tptr += sizeof(*ev) + ev->length + 1;\n"
                "\t}\n"
                "\n"
                "\thci_dev_unlock(hdev);\n"
                "}\n",
            ),
            (
                "static void hci_le_ext_adv_report_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tu8 num_reports = skb->data[0];\n"
                "\tvoid *ptr = &skb->data[1];\n"
                "\n"
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\twhile (num_reports--) {\n"
                "\t\tstruct hci_ev_le_ext_adv_report *ev = ptr;\n"
                "\t\tu8 legacy_evt_type;\n"
                "\t\tu16 evt_type;\n"
                "\n"
                "\t\tevt_type = __le16_to_cpu(ev->evt_type);\n"
                "\t\tlegacy_evt_type = ext_evt_type_to_legacy(evt_type);\n"
                "\t\tif (legacy_evt_type != LE_ADV_INVALID) {\n"
                "\t\t\tprocess_adv_report(hdev, legacy_evt_type, &ev->bdaddr,\n"
                "\t\t\t\t\t   ev->bdaddr_type, NULL, 0, ev->rssi,\n"
                "\t\t\t\t\t   ev->data, ev->length,\n"
                "\t\t\t\t\t   !(evt_type & LE_EXT_ADV_LEGACY_PDU));\n"
                "\t\t}\n"
                "\n"
                "\t\tptr += sizeof(*ev) + ev->length;\n"
                "\t}\n"
                "\n"
                "\thci_dev_unlock(hdev);\n"
                "}\n",
                "static void hci_le_ext_adv_report_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tu8 num_reports;\n"
                "\tu8 *ptr;\n"
                "\tu8 *end;\n"
                "\n"
                "\tif (skb->len < 1)\n"
                "\t\treturn;\n"
                "\n"
                "\tnum_reports = skb->data[0];\n"
                "\tptr = &skb->data[1];\n"
                "\tend = skb_tail_pointer(skb);\n"
                "\n"
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\twhile (num_reports--) {\n"
                "\t\tstruct hci_ev_le_ext_adv_report *ev;\n"
                "\t\tu8 legacy_evt_type;\n"
                "\t\tu16 evt_type;\n"
                "\n"
                "\t\tif ((size_t)(end - ptr) < sizeof(*ev)) {\n"
                "\t\t\tbt_dev_err(hdev, \"Malicious ext advertising data.\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tev = (void *)ptr;\n"
                "\t\tif ((size_t)(end - ev->data) < ev->length) {\n"
                "\t\t\tbt_dev_err(hdev, \"Dropping invalid ext advertising data\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tevt_type = __le16_to_cpu(ev->evt_type);\n"
                "\t\tlegacy_evt_type = ext_evt_type_to_legacy(evt_type);\n"
                "\t\tif (legacy_evt_type != LE_ADV_INVALID) {\n"
                "\t\t\tprocess_adv_report(hdev, legacy_evt_type, &ev->bdaddr,\n"
                "\t\t\t\t\t   ev->bdaddr_type, NULL, 0, ev->rssi,\n"
                "\t\t\t\t\t   ev->data, ev->length,\n"
                "\t\t\t\t\t   !(evt_type & LE_EXT_ADV_LEGACY_PDU));\n"
                "\t\t}\n"
                "\n"
                "\t\tptr += sizeof(*ev) + ev->length;\n"
                "\t}\n"
                "\n"
                "\thci_dev_unlock(hdev);\n"
                "}\n",
            ),
            (
                "\thcon = hci_conn_hash_lookup_handle(hdev, handle);\n"
                "\tif (!hcon || hcon->state != BT_CONNECTED)\n"
                "\t\treturn send_conn_param_neg_reply(hdev, handle,\n"
                "\t\t\t\t\t\t HCI_ERROR_UNKNOWN_CONN_ID);\n"
                "\n"
                "\tif (max > hcon->le_conn_max_interval)\n"
                "\t\treturn send_conn_param_neg_reply(hdev, handle,\n"
                "\t\t\t\t\t\t HCI_ERROR_INVALID_LL_PARAMS);\n"
                "\n"
                "\tif (hci_check_conn_params(min, max, latency, timeout))\n"
                "\t\treturn send_conn_param_neg_reply(hdev, handle,\n"
                "\t\t\t\t\t\t HCI_ERROR_INVALID_LL_PARAMS);\n"
                "\n"
                "\tif (hcon->role == HCI_ROLE_MASTER) {\n"
                "\t\tstruct hci_conn_params *params;\n"
                "\t\tu8 store_hint;\n"
                "\n"
                "\t\thci_dev_lock(hdev);\n"
                "\n"
                "\t\tparams = hci_conn_params_lookup(hdev, &hcon->dst,\n"
                "\t\t\t\t\t\thcon->dst_type);\n"
                "\t\tif (params) {\n"
                "\t\t\tparams->conn_min_interval = min;\n"
                "\t\t\tparams->conn_max_interval = max;\n"
                "\t\t\tparams->conn_latency = latency;\n"
                "\t\t\tparams->supervision_timeout = timeout;\n"
                "\t\t\tstore_hint = 0x01;\n"
                "\t\t} else{\n"
                "\t\t\tstore_hint = 0x00;\n"
                "\t\t}\n"
                "\n"
                "\t\thci_dev_unlock(hdev);\n"
                "\n"
                "\t\tmgmt_new_conn_param(hdev, &hcon->dst, hcon->dst_type,\n"
                "\t\t\t\t    store_hint, min, max, latency, timeout);\n"
                "\t}\n",
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\thcon = hci_conn_hash_lookup_handle(hdev, handle);\n"
                "\tif (!hcon || hcon->state != BT_CONNECTED) {\n"
                "\t\thci_dev_unlock(hdev);\n"
                "\t\treturn send_conn_param_neg_reply(hdev, handle,\n"
                "\t\t\t\t\t\t HCI_ERROR_UNKNOWN_CONN_ID);\n"
                "\t}\n"
                "\n"
                "\tif (max > hcon->le_conn_max_interval) {\n"
                "\t\thci_dev_unlock(hdev);\n"
                "\t\treturn send_conn_param_neg_reply(hdev, handle,\n"
                "\t\t\t\t\t\t HCI_ERROR_INVALID_LL_PARAMS);\n"
                "\t}\n"
                "\n"
                "\tif (hci_check_conn_params(min, max, latency, timeout)) {\n"
                "\t\thci_dev_unlock(hdev);\n"
                "\t\treturn send_conn_param_neg_reply(hdev, handle,\n"
                "\t\t\t\t\t\t HCI_ERROR_INVALID_LL_PARAMS);\n"
                "\t}\n"
                "\n"
                "\tif (hcon->role == HCI_ROLE_MASTER) {\n"
                "\t\tstruct hci_conn_params *params;\n"
                "\t\tu8 store_hint;\n"
                "\n"
                "\t\tparams = hci_conn_params_lookup(hdev, &hcon->dst,\n"
                "\t\t\t\t\t\thcon->dst_type);\n"
                "\t\tif (params) {\n"
                "\t\t\tparams->conn_min_interval = min;\n"
                "\t\t\tparams->conn_max_interval = max;\n"
                "\t\t\tparams->conn_latency = latency;\n"
                "\t\t\tparams->supervision_timeout = timeout;\n"
                "\t\t\tstore_hint = 0x01;\n"
                "\t\t} else {\n"
                "\t\t\tstore_hint = 0x00;\n"
                "\t\t}\n"
                "\n"
                "\t\tmgmt_new_conn_param(hdev, &hcon->dst, hcon->dst_type,\n"
                "\t\t\t\t    store_hint, min, max, latency, timeout);\n"
                "\t}\n"
                "\n"
                "\thci_dev_unlock(hdev);\n",
            ),
            (
                "static void hci_le_direct_adv_report_evt(struct hci_dev *hdev,\n"
                "\t\t\t\t\t struct sk_buff *skb)\n"
                "{\n"
                "\tu8 num_reports = skb->data[0];\n"
                "\tstruct hci_ev_le_direct_adv_info *ev = (void *)&skb->data[1];\n",
                "static void hci_le_direct_adv_report_evt(struct hci_dev *hdev,\n"
                "\t\t\t\t\t struct sk_buff *skb)\n"
                "{\n"
                "\tu8 num_reports;\n"
                "\tstruct hci_ev_le_direct_adv_info *ev;\n"
                "\n"
                "\tif (skb->len < 1)\n"
                "\t\treturn;\n"
                "\n"
                "\tnum_reports = skb->data[0];\n"
                "\tev = (void *)&skb->data[1];\n",
            ),
            (
                "static void hci_le_meta_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_ev_le_meta *le_ev = (void *) skb->data;\n"
                "\n"
                "\tskb_pull(skb, sizeof(*le_ev));\n",
                "static void hci_le_meta_evt(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_ev_le_meta *le_ev;\n"
                "\n"
                "\tif (skb->len < sizeof(*le_ev))\n"
                "\t\treturn;\n"
                "\n"
                "\tle_ev = (void *) skb->data;\n"
                "\tskb_pull(skb, sizeof(*le_ev));\n",
            ),
            (
                "void hci_event_packet(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_event_hdr *hdr = (void *) skb->data;\n"
                "\thci_req_complete_t req_complete = NULL;\n"
                "\thci_req_complete_skb_t req_complete_skb = NULL;\n"
                "\tstruct sk_buff *orig_skb = NULL;\n"
                "\tu8 status = 0, event = hdr->evt, req_evt = 0;\n"
                "\tu16 opcode = HCI_OP_NOP;\n"
                "\n"
                "\tif (!event) {\n",
                "void hci_event_packet(struct hci_dev *hdev, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct hci_event_hdr *hdr;\n"
                "\thci_req_complete_t req_complete = NULL;\n"
                "\thci_req_complete_skb_t req_complete_skb = NULL;\n"
                "\tstruct sk_buff *orig_skb = NULL;\n"
                "\tu8 status = 0, event, req_evt = 0;\n"
                "\tu16 opcode = HCI_OP_NOP;\n"
                "\n"
                "\tif (skb->len < HCI_EVENT_HDR_SIZE) {\n"
                "\t\tbt_dev_err(hdev, \"Malformed HCI event packet\");\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\thdr = (void *) skb->data;\n"
                "\tevent = hdr->evt;\n"
                "\n"
                "\tif (!event) {\n",
            ),
        ],
    )

    # =========================================================================
    # 20. net/bluetooth/hci_request.c — stack OOB via strlen on dev_name/short_name, uninit hci_status, req_status/purge
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/hci_request.c",
        "/* COS17_R5_BT_HCI_REQ_FIX */",
        "hci_request.c fix dev_name/short_name strnlen OOB, init *hci_status on error, and req_status/purge cleanup",
        [
            (
                "\terr = hci_req_run_skb(&req, hci_req_sync_complete);\n"
                "\tif (err < 0)\n"
                "\t\treturn ERR_PTR(err);\n",
                "\terr = hci_req_run_skb(&req, hci_req_sync_complete);\n"
                "\tif (err < 0) { /* COS17_R5_BT_HCI_REQ_FIX */\n"
                "\t\thdev->req_status = 0;\n"
                "\t\treturn ERR_PTR(err);\n"
                "\t}\n",
            ),
            (
                "\terr = func(&req, opt);\n"
                "\tif (err) {\n"
                "\t\tif (hci_status)\n"
                "\t\t\t*hci_status = HCI_ERROR_UNSPECIFIED;\n"
                "\t\treturn err;\n"
                "\t}\n",
                "\terr = func(&req, opt);\n"
                "\tif (err) {\n"
                "\t\thci_req_purge(&req);\n"
                "\t\thdev->req_status = 0;\n"
                "\t\tif (hci_status)\n"
                "\t\t\t*hci_status = HCI_ERROR_UNSPECIFIED;\n"
                "\t\treturn err;\n"
                "\t}\n",
            ),
            (
                "\tif (err == -ERESTARTSYS)\n"
                "\t\treturn -EINTR;\n",
                "\tif (err == -ERESTARTSYS) {\n"
                "\t\tif (hci_status)\n"
                "\t\t\t*hci_status = HCI_ERROR_UNSPECIFIED;\n"
                "\t\treturn -EINTR;\n"
                "\t}\n",
            ),
            (
                "\tif (test_bit(HCI_UP, &hdev->flags))\n"
                "\t\tret = __hci_req_sync(hdev, req, opt, timeout, hci_status);\n"
                "\telse\n"
                "\t\tret = -ENETDOWN;\n",
                "\tif (test_bit(HCI_UP, &hdev->flags)) {\n"
                "\t\tret = __hci_req_sync(hdev, req, opt, timeout, hci_status);\n"
                "\t} else {\n"
                "\t\tif (hci_status)\n"
                "\t\t\t*hci_status = HCI_ERROR_UNSPECIFIED;\n"
                "\t\tret = -ENETDOWN;\n"
                "\t}\n",
            ),
            (
                "\tsize_t name_len;\n"
                "\n"
                "\tname_len = strlen(hdev->dev_name);\n",
                "\tsize_t name_len;\n"
                "\n"
                "\tname_len = strnlen(hdev->dev_name, sizeof(hdev->dev_name));\n",
            ),
            (
                "\t/* use complete name if present and fits */\n"
                "\tcomplete_len = strlen(hdev->dev_name);\n"
                "\tif (complete_len && complete_len <= HCI_MAX_SHORT_NAME_LENGTH)\n"
                "\t\treturn eir_append_data(ptr, ad_len, EIR_NAME_COMPLETE,\n"
                "\t\t\t\t       hdev->dev_name, complete_len + 1);\n"
                "\n"
                "\t/* use short name if present */\n"
                "\tshort_len = strlen(hdev->short_name);\n"
                "\tif (short_len)\n"
                "\t\treturn eir_append_data(ptr, ad_len, EIR_NAME_SHORT,\n"
                "\t\t\t\t       hdev->short_name, short_len + 1);\n",
                "\t/* use complete name if present and fits */\n"
                "\tcomplete_len = strnlen(hdev->dev_name, sizeof(hdev->dev_name));\n"
                "\tif (complete_len && complete_len <= HCI_MAX_SHORT_NAME_LENGTH)\n"
                "\t\treturn eir_append_data(ptr, ad_len, EIR_NAME_COMPLETE,\n"
                "\t\t\t\t       hdev->dev_name, complete_len + 1);\n"
                "\n"
                "\t/* use short name if present */\n"
                "\tshort_len = strnlen(hdev->short_name, sizeof(hdev->short_name));\n"
                "\tif (short_len) {\n"
                "\t\tu8 name[HCI_MAX_SHORT_NAME_LENGTH + 1];\n"
                "\n"
                "\t\tmemcpy(name, hdev->short_name, short_len);\n"
                "\t\tname[short_len] = '\\0';\n"
                "\n"
                "\t\treturn eir_append_data(ptr, ad_len, EIR_NAME_SHORT, name,\n"
                "\t\t\t\t       short_len + 1);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 21. net/bluetooth/hci_sock.c — filter OOB, promisc imbalance, negative getsockopt len
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/hci_sock.c",
        "/* COS17_R5_BT_HCI_SOCK_FIX */",
        "hci_sock.c bound filter skb->len, balance hdev->promisc on rebind, and reject negative optlen",
        [
            (
                "\tflt_event = (*(__u8 *)skb->data & HCI_FLT_EVENT_BITS);\n"
                "\n"
                "\tif (!hci_test_bit(flt_event, &flt->event_mask))\n"
                "\t\treturn true;\n"
                "\n"
                "\t/* Check filter only when opcode is set */\n"
                "\tif (!flt->opcode)\n"
                "\t\treturn false;\n"
                "\n"
                "\tif (flt_event == HCI_EV_CMD_COMPLETE &&\n"
                "\t    flt->opcode != get_unaligned((__le16 *)(skb->data + 3)))\n"
                "\t\treturn true;\n"
                "\n"
                "\tif (flt_event == HCI_EV_CMD_STATUS &&\n"
                "\t    flt->opcode != get_unaligned((__le16 *)(skb->data + 4)))\n"
                "\t\treturn true;\n",
                "\tif (skb->len < 1) /* COS17_R5_BT_HCI_SOCK_FIX */\n"
                "\t\treturn true;\n"
                "\n"
                "\tflt_event = (*(__u8 *)skb->data & HCI_FLT_EVENT_BITS);\n"
                "\n"
                "\tif (!hci_test_bit(flt_event, &flt->event_mask))\n"
                "\t\treturn true;\n"
                "\n"
                "\t/* Check filter only when opcode is set */\n"
                "\tif (!flt->opcode)\n"
                "\t\treturn false;\n"
                "\n"
                "\tif (flt_event == HCI_EV_CMD_COMPLETE &&\n"
                "\t    (skb->len < 5 ||\n"
                "\t     flt->opcode != get_unaligned((__le16 *)(skb->data + 3))))\n"
                "\t\treturn true;\n"
                "\n"
                "\tif (flt_event == HCI_EV_CMD_STATUS &&\n"
                "\t    (skb->len < 6 ||\n"
                "\t     flt->opcode != get_unaligned((__le16 *)(skb->data + 4))))\n"
                "\t\treturn true;\n",
            ),
            (
                "\tif (hdev && hci_dev_test_flag(hdev, HCI_UNREGISTER)) {\n"
                "\t\thci_pi(sk)->hdev = NULL;\n"
                "\t\tsk->sk_state = BT_OPEN;\n"
                "\t\thci_dev_put(hdev);\n"
                "\t}\n",
                "\tif (hdev && hci_dev_test_flag(hdev, HCI_UNREGISTER)) {\n"
                "\t\thci_pi(sk)->hdev = NULL;\n"
                "\t\tsk->sk_state = BT_OPEN;\n"
                "\t\tatomic_dec(&hdev->promisc);\n"
                "\t\thci_dev_put(hdev);\n"
                "\t}\n",
            ),
            (
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tlock_sock(sk);\n",
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tif (len < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlock_sock(sk);\n",
            ),
        ],
    )

    # =========================================================================
    # 22. net/bluetooth/hidp/core.c — remote OOB / skb_pull panics & rd_data/report_return leaks
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/hidp/core.c",
        "/* COS17_R5_BT_HIDP_FIX */",
        "hidp/core.c fix remote input/ctrl/intr skb->len OOB reads and rd_data/report_return leaks",
        [
            (
                "\tunsigned char *udata = skb->data + 1;\n"
                "\tsigned char *sdata = skb->data + 1;\n"
                "\tint i, size = skb->len - 1;\n"
                "\n"
                "\tswitch (skb->data[0]) {\n"
                "\tcase 0x01:\t/* Keyboard report */\n"
                "\t\tfor (i = 0; i < 8; i++)\n",
                "\tunsigned char *udata = skb->data + 1; /* COS17_R5_BT_HIDP_FIX */\n"
                "\tsigned char *sdata = skb->data + 1;\n"
                "\tint i, size = skb->len - 1;\n"
                "\n"
                "\tif (skb->len < 1)\n"
                "\t\treturn;\n"
                "\n"
                "\tswitch (skb->data[0]) {\n"
                "\tcase 0x01:\t/* Keyboard report */\n"
                "\t\tif (size < 8)\n"
                "\t\t\treturn;\n"
                "\t\tfor (i = 0; i < 8; i++)\n",
            ),
            (
                "\tcase 0x02:\t/* Mouse report */\n"
                "\t\tinput_report_key(dev, BTN_LEFT,   sdata[0] & 0x01);\n",
                "\tcase 0x02:\t/* Mouse report */\n"
                "\t\tif (size < 3)\n"
                "\t\t\treturn;\n"
                "\t\tinput_report_key(dev, BTN_LEFT,   sdata[0] & 0x01);\n",
            ),
            (
                "\tif (test_bit(HIDP_WAITING_FOR_RETURN, &session->flags) &&\n"
                "\t\t\t\tparam == session->waiting_report_type) {\n"
                "\t\tif (session->waiting_report_number < 0 ||\n"
                "\t\t    session->waiting_report_number == skb->data[0]) {\n"
                "\t\t\t/* hidp_get_raw_report() is waiting on this report. */\n"
                "\t\t\tsession->report_return = skb;\n",
                "\tif (test_bit(HIDP_WAITING_FOR_RETURN, &session->flags) &&\n"
                "\t\t\t\tparam == session->waiting_report_type) {\n"
                "\t\tif (session->waiting_report_number < 0 ||\n"
                "\t\t    (skb->len > 0 &&\n"
                "\t\t     session->waiting_report_number == skb->data[0])) {\n"
                "\t\t\t/* hidp_get_raw_report() is waiting on this report. */\n"
                "\t\t\tkfree_skb(session->report_return);\n"
                "\t\t\tsession->report_return = skb;\n",
            ),
            (
                "static void hidp_recv_ctrl_frame(struct hidp_session *session,\n"
                "\t\t\t\t\tstruct sk_buff *skb)\n"
                "{\n"
                "\tunsigned char hdr, type, param;\n"
                "\tint free_skb = 1;\n"
                "\n"
                "\tBT_DBG(\"session %p skb %p len %d\", session, skb, skb->len);\n"
                "\n"
                "\thdr = skb->data[0];\n"
                "\tskb_pull(skb, 1);\n",
                "static void hidp_recv_ctrl_frame(struct hidp_session *session,\n"
                "\t\t\t\t\tstruct sk_buff *skb)\n"
                "{\n"
                "\tunsigned char hdr, type, param;\n"
                "\tint free_skb = 1;\n"
                "\n"
                "\tBT_DBG(\"session %p skb %p len %d\", session, skb, skb->len);\n"
                "\n"
                "\tif (skb->len < 1) {\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\thdr = skb->data[0];\n"
                "\tskb_pull(skb, 1);\n",
            ),
            (
                "static void hidp_recv_intr_frame(struct hidp_session *session,\n"
                "\t\t\t\tstruct sk_buff *skb)\n"
                "{\n"
                "\tunsigned char hdr;\n"
                "\n"
                "\tBT_DBG(\"session %p skb %p len %d\", session, skb, skb->len);\n"
                "\n"
                "\thdr = skb->data[0];\n"
                "\tskb_pull(skb, 1);\n",
                "static void hidp_recv_intr_frame(struct hidp_session *session,\n"
                "\t\t\t\tstruct sk_buff *skb)\n"
                "{\n"
                "\tunsigned char hdr;\n"
                "\n"
                "\tBT_DBG(\"session %p skb %p len %d\", session, skb, skb->len);\n"
                "\n"
                "\tif (skb->len < 1) {\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\thdr = skb->data[0];\n"
                "\tskb_pull(skb, 1);\n",
            ),
            (
                "\tif (hid_ignore(hid)) {\n"
                "\t\thid_destroy_device(session->hid);\n"
                "\t\tsession->hid = NULL;\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n",
                "\tif (hid_ignore(hid)) {\n"
                "\t\thid_destroy_device(session->hid);\n"
                "\t\tsession->hid = NULL;\n"
                "\t\tkfree(session->rd_data);\n"
                "\t\tsession->rd_data = NULL;\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n",
            ),
            (
                "\thidp_session_dev_destroy(session);\n"
                "\tskb_queue_purge(&session->ctrl_transmit);\n",
                "\thidp_session_dev_destroy(session);\n"
                "\tkfree_skb(session->report_return);\n"
                "\tskb_queue_purge(&session->ctrl_transmit);\n",
            ),
        ],
    )

    # =========================================================================
    # 23. net/bluetooth/l2cap_core.c — 11 bugs (unbalanced unlock, CVE-2020-12352, OOBs, div0, UAF, NULLs)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/l2cap_core.c",
        "/* COS17_R5_BT_L2CAP_CORE_FIX */",
        "l2cap_core.c fix conless unlock, CVE-2020-12352 stack leak, OOB/skb_pull/div0, le_connect_rsp UAF, and NULLs",
        [
            (
                "\tBT_DBG(\"chan %p state %s\", chan, state_to_string(chan->state));\n"
                "\n"
                "\tif (!conn)\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&conn->chan_lock);\n",
                "\tBT_DBG(\"chan %p state %s\", chan, state_to_string(chan->state));\n"
                "\n"
                "\tif (!conn) { /* COS17_R5_BT_L2CAP_CORE_FIX */\n"
                "\t\tl2cap_chan_put(chan);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&conn->chan_lock);\n",
            ),
            (
                "static void l2cap_le_flowctl_init(struct l2cap_chan *chan, u16 tx_credits)\n"
                "{\n"
                "\tchan->sdu = NULL;\n"
                "\tchan->sdu_last_frag = NULL;\n"
                "\tchan->sdu_len = 0;\n"
                "\tchan->tx_credits = tx_credits;\n"
                "\t/* Derive MPS from connection MTU to stop HCI fragmentation */\n"
                "\tchan->mps = min_t(u16, chan->imtu, chan->conn->mtu - L2CAP_HDR_SIZE);\n"
                "\t/* Give enough credits for a full packet */\n"
                "\tchan->rx_credits = (chan->imtu / chan->mps) + 1;\n",
                "static void l2cap_le_flowctl_init(struct l2cap_chan *chan, u16 tx_credits)\n"
                "{\n"
                "\tu16 conn_mtu;\n"
                "\n"
                "\tchan->sdu = NULL;\n"
                "\tchan->sdu_last_frag = NULL;\n"
                "\tchan->sdu_len = 0;\n"
                "\tchan->tx_credits = tx_credits;\n"
                "\t/* Derive MPS from connection MTU to stop HCI fragmentation */\n"
                "\tconn_mtu = chan->conn->mtu > L2CAP_HDR_SIZE ?\n"
                "\t\t   chan->conn->mtu - L2CAP_HDR_SIZE : L2CAP_LE_MIN_MTU;\n"
                "\tchan->mps = min_t(u16, chan->imtu, conn_mtu);\n"
                "\tif (!chan->mps)\n"
                "\t\tchan->mps = L2CAP_LE_MIN_MTU;\n"
                "\t/* Give enough credits for a full packet */\n"
                "\tchan->rx_credits = (chan->imtu / chan->mps) + 1;\n",
            ),
            (
                "static inline int l2cap_get_conf_opt(void **ptr, int *type, int *olen,\n"
                "\t\t\t\t     unsigned long *val)\n"
                "{\n"
                "\tstruct l2cap_conf_opt *opt = *ptr;\n"
                "\tint len;\n"
                "\n"
                "\tlen = L2CAP_CONF_OPT_SIZE + opt->len;\n"
                "\t*ptr += len;\n",
                "static inline int l2cap_get_conf_opt(void **ptr, int *type, int *olen,\n"
                "\t\t\t\t     unsigned long *val, int rem)\n"
                "{\n"
                "\tstruct l2cap_conf_opt *opt = *ptr;\n"
                "\tint len;\n"
                "\n"
                "\tif (rem < L2CAP_CONF_OPT_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlen = L2CAP_CONF_OPT_SIZE + opt->len;\n"
                "\tif (len > rem)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t*ptr += len;\n",
            ),
            (
                "\tl2cap_chan_lock(chan);\n"
                "\n"
                "\tframes_to_ack = __seq_offset(chan, chan->buffer_seq,\n"
                "\t\t\t\t     chan->last_acked_seq);\n"
                "\n"
                "\tif (frames_to_ack)\n"
                "\t\tl2cap_send_rr_or_rnr(chan, 0);\n"
                "\n"
                "\tl2cap_chan_unlock(chan);\n",
                "\tl2cap_chan_lock(chan);\n"
                "\n"
                "\tif (chan->conn) {\n"
                "\t\tframes_to_ack = __seq_offset(chan, chan->buffer_seq,\n"
                "\t\t\t\t\t     chan->last_acked_seq);\n"
                "\n"
                "\t\tif (frames_to_ack)\n"
                "\t\t\tl2cap_send_rr_or_rnr(chan, 0);\n"
                "\t}\n"
                "\n"
                "\tl2cap_chan_unlock(chan);\n",
            ),
            (
                "\tstruct l2cap_conf_efs efs;\n"
                "\tu8 remote_efs = 0;\n"
                "\tu16 mtu = 0;\n"
                "\tu16 result = L2CAP_CONF_SUCCESS;\n"
                "\tu16 size;\n"
                "\n"
                "\tBT_DBG(\"chan %p\", chan);\n"
                "\n"
                "\twhile (len >= L2CAP_CONF_OPT_SIZE) {\n"
                "\t\tlen -= l2cap_get_conf_opt(&req, &type, &olen, &val);\n"
                "\t\tif (len < 0)\n"
                "\t\t\tbreak;\n",
                "\tstruct l2cap_conf_efs efs = { 0 };\n"
                "\tu8 remote_efs = 0;\n"
                "\tu16 mtu = 0;\n"
                "\tu16 result = L2CAP_CONF_SUCCESS;\n"
                "\tu16 size;\n"
                "\n"
                "\tBT_DBG(\"chan %p\", chan);\n"
                "\n"
                "\twhile (len >= L2CAP_CONF_OPT_SIZE) {\n"
                "\t\tint opt_len;\n"
                "\n"
                "\t\topt_len = l2cap_get_conf_opt(&req, &type, &olen, &val, len);\n"
                "\t\tif (opt_len < 0)\n"
                "\t\t\tbreak;\n"
                "\t\tlen -= opt_len;\n",
            ),
            (
                "\t\t\tchan->tx_win_max = L2CAP_DEFAULT_EXT_WINDOW;\n"
                "\t\t\tchan->remote_tx_win = val;\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tdefault:\n"
                "\t\t\tif (hint)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tresult = L2CAP_CONF_UNKNOWN;\n"
                "\t\t\t*((u8 *) ptr++) = type;\n"
                "\t\t\tbreak;\n",
                "\t\t\tif (!val)\n"
                "\t\t\t\treturn -ECONNREFUSED;\n"
                "\t\t\tchan->tx_win_max = L2CAP_DEFAULT_EXT_WINDOW;\n"
                "\t\t\tchan->remote_tx_win = val;\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tdefault:\n"
                "\t\t\tif (hint)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tresult = L2CAP_CONF_UNKNOWN;\n"
                "\t\t\tif (ptr < endptr)\n"
                "\t\t\t\t*((u8 *) ptr++) = type;\n"
                "\t\t\tbreak;\n",
            ),
            (
                "\t\tcase L2CAP_MODE_ERTM:\n"
                "\t\t\tif (!test_bit(CONF_EWS_RECV, &chan->conf_state))\n"
                "\t\t\t\tchan->remote_tx_win = rfc.txwin_size;\n"
                "\t\t\telse\n"
                "\t\t\t\trfc.txwin_size = L2CAP_DEFAULT_TX_WINDOW;\n"
                "\n"
                "\t\t\tchan->remote_max_tx = rfc.max_transmit;\n"
                "\n"
                "\t\t\tsize = min_t(u16, le16_to_cpu(rfc.max_pdu_size),\n"
                "\t\t\t\t     chan->conn->mtu - L2CAP_EXT_HDR_SIZE -\n"
                "\t\t\t\t     L2CAP_SDULEN_SIZE - L2CAP_FCS_SIZE);\n"
                "\t\t\trfc.max_pdu_size = cpu_to_le16(size);\n",
                "\t\tcase L2CAP_MODE_ERTM:\n"
                "\t\t\tif (!test_bit(CONF_EWS_RECV, &chan->conf_state))\n"
                "\t\t\t\tchan->remote_tx_win = rfc.txwin_size ?\n"
                "\t\t\t\t\trfc.txwin_size : 1;\n"
                "\t\t\telse\n"
                "\t\t\t\trfc.txwin_size = L2CAP_DEFAULT_TX_WINDOW;\n"
                "\n"
                "\t\t\tchan->remote_max_tx = rfc.max_transmit;\n"
                "\n"
                "\t\t\tsize = min_t(u16, le16_to_cpu(rfc.max_pdu_size),\n"
                "\t\t\t\t     chan->conn->mtu - L2CAP_EXT_HDR_SIZE -\n"
                "\t\t\t\t     L2CAP_SDULEN_SIZE - L2CAP_FCS_SIZE);\n"
                "\t\t\tif (!size)\n"
                "\t\t\t\treturn -ECONNREFUSED;\n"
                "\t\t\trfc.max_pdu_size = cpu_to_le16(size);\n",
            ),
            (
                "\t\tcase L2CAP_MODE_STREAMING:\n"
                "\t\t\tsize = min_t(u16, le16_to_cpu(rfc.max_pdu_size),\n"
                "\t\t\t\t     chan->conn->mtu - L2CAP_EXT_HDR_SIZE -\n"
                "\t\t\t\t     L2CAP_SDULEN_SIZE - L2CAP_FCS_SIZE);\n"
                "\t\t\trfc.max_pdu_size = cpu_to_le16(size);\n",
                "\t\tcase L2CAP_MODE_STREAMING:\n"
                "\t\t\tsize = min_t(u16, le16_to_cpu(rfc.max_pdu_size),\n"
                "\t\t\t\t     chan->conn->mtu - L2CAP_EXT_HDR_SIZE -\n"
                "\t\t\t\t     L2CAP_SDULEN_SIZE - L2CAP_FCS_SIZE);\n"
                "\t\t\tif (!size)\n"
                "\t\t\t\treturn -ECONNREFUSED;\n"
                "\t\t\trfc.max_pdu_size = cpu_to_le16(size);\n",
            ),
            (
                "\tstruct l2cap_conf_rfc rfc = { .mode = L2CAP_MODE_BASIC };\n"
                "\tstruct l2cap_conf_efs efs;\n"
                "\n"
                "\tBT_DBG(\"chan %p, rsp %p, len %d, req %p\", chan, rsp, len, data);\n"
                "\n"
                "\twhile (len >= L2CAP_CONF_OPT_SIZE) {\n"
                "\t\tlen -= l2cap_get_conf_opt(&rsp, &type, &olen, &val);\n"
                "\t\tif (len < 0)\n"
                "\t\t\tbreak;\n",
                "\tstruct l2cap_conf_rfc rfc = { .mode = L2CAP_MODE_BASIC };\n"
                "\tstruct l2cap_conf_efs efs = { 0 };\n"
                "\n"
                "\tBT_DBG(\"chan %p, rsp %p, len %d, req %p\", chan, rsp, len, data);\n"
                "\n"
                "\twhile (len >= L2CAP_CONF_OPT_SIZE) {\n"
                "\t\tint opt_len;\n"
                "\n"
                "\t\topt_len = l2cap_get_conf_opt(&rsp, &type, &olen, &val, len);\n"
                "\t\tif (opt_len < 0)\n"
                "\t\t\tbreak;\n"
                "\t\tlen -= opt_len;\n",
            ),
            (
                "\twhile (len >= L2CAP_CONF_OPT_SIZE) {\n"
                "\t\tlen -= l2cap_get_conf_opt(&rsp, &type, &olen, &val);\n"
                "\t\tif (len < 0)\n"
                "\t\t\tbreak;\n",
                "\twhile (len >= L2CAP_CONF_OPT_SIZE) {\n"
                "\t\tint opt_len;\n"
                "\n"
                "\t\topt_len = l2cap_get_conf_opt(&rsp, &type, &olen, &val, len);\n"
                "\t\tif (opt_len < 0)\n"
                "\t\t\tbreak;\n"
                "\t\tlen -= opt_len;\n",
            ),
            (
                "\tswitch (type) {\n"
                "\tcase L2CAP_IT_FEAT_MASK:\n"
                "\t\tconn->feat_mask = get_unaligned_le32(rsp->data);\n",
                "\tswitch (type) {\n"
                "\tcase L2CAP_IT_FEAT_MASK:\n"
                "\t\tif (cmd_len < sizeof(*rsp) + 4)\n"
                "\t\t\treturn -EPROTO;\n"
                "\t\tconn->feat_mask = get_unaligned_le32(rsp->data);\n",
            ),
            (
                "\tcase L2CAP_IT_FIXED_CHAN:\n"
                "\t\tconn->remote_fixed_chan = rsp->data[0];\n",
                "\tcase L2CAP_IT_FIXED_CHAN:\n"
                "\t\tif (cmd_len < sizeof(*rsp) + 1)\n"
                "\t\t\treturn -EPROTO;\n"
                "\t\tconn->remote_fixed_chan = rsp->data[0];\n",
            ),
            (
                "\t\tif (!hs_hcon) {\n"
                "\t\t\thci_dev_put(hdev);\n"
                "\t\t\tcmd_reject_invalid_cid(conn, cmd->ident, chan->scid,\n"
                "\t\t\t\t\t       chan->dcid);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n",
                "\t\tif (!hs_hcon || !mgr) {\n"
                "\t\t\thci_dev_put(hdev);\n"
                "\t\t\tcmd_reject_invalid_cid(conn, cmd->ident, chan->scid,\n"
                "\t\t\t\t\t       chan->dcid);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n",
            ),
            (
                "\tchan = __l2cap_get_chan_by_ident(conn, cmd->ident);\n"
                "\tif (!chan) {\n"
                "\t\terr = -EBADSLT;\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\n"
                "\terr = 0;\n"
                "\n"
                "\tl2cap_chan_lock(chan);\n",
                "\tchan = __l2cap_get_chan_by_ident(conn, cmd->ident);\n"
                "\tif (!chan || !l2cap_chan_hold_unless_zero(chan)) {\n"
                "\t\terr = -EBADSLT;\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\n"
                "\terr = 0;\n"
                "\n"
                "\tl2cap_chan_lock(chan);\n",
            ),
            (
                "\tl2cap_chan_unlock(chan);\n"
                "\n"
                "unlock:\n"
                "\tmutex_unlock(&conn->chan_lock);\n"
                "\n"
                "\treturn err;\n"
                "}\n",
                "\tl2cap_chan_unlock(chan);\n"
                "\tl2cap_chan_put(chan);\n"
                "\n"
                "unlock:\n"
                "\tmutex_unlock(&conn->chan_lock);\n"
                "\n"
                "\treturn err;\n"
                "}\n",
            ),
            (
                "\tif (chan->fcs == L2CAP_FCS_CRC16) {\n"
                "\t\tskb_trim(skb, skb->len - L2CAP_FCS_SIZE);\n",
                "\tif (chan->fcs == L2CAP_FCS_CRC16) {\n"
                "\t\tif (skb->len < L2CAP_FCS_SIZE)\n"
                "\t\t\treturn -EBADMSG;\n"
                "\t\tskb_trim(skb, skb->len - L2CAP_FCS_SIZE);\n",
            ),
            (
                "static int l2cap_data_rcv(struct l2cap_chan *chan, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct l2cap_ctrl *control = &bt_cb(skb)->l2cap;\n"
                "\tu16 len;\n"
                "\tu8 event;\n"
                "\n"
                "\t__unpack_control(chan, skb);\n",
                "static int l2cap_data_rcv(struct l2cap_chan *chan, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct l2cap_ctrl *control = &bt_cb(skb)->l2cap;\n"
                "\tu16 len;\n"
                "\tu8 event;\n"
                "\tunsigned int ctrl_size;\n"
                "\n"
                "\tctrl_size = test_bit(FLAG_EXT_CTRL, &chan->flags) ?\n"
                "\t\t    L2CAP_EXT_CTRL_SIZE : L2CAP_ENH_CTRL_SIZE;\n"
                "\tif (skb->len < ctrl_size)\n"
                "\t\tgoto drop;\n"
                "\n"
                "\t__unpack_control(chan, skb);\n",
            ),
            (
                "\tif (!chan->sdu) {\n"
                "\t\tu16 sdu_len;\n"
                "\n"
                "\t\tsdu_len = get_unaligned_le16(skb->data);\n",
                "\tif (!chan->sdu) {\n"
                "\t\tu16 sdu_len;\n"
                "\n"
                "\t\tif (skb->len < L2CAP_SDULEN_SIZE) {\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t\tgoto failed;\n"
                "\t\t}\n"
                "\n"
                "\t\tsdu_len = get_unaligned_le16(skb->data);\n",
            ),
            (
                "\tBT_DBG(\"chan %p, len %d\", chan, skb->len);\n"
                "\n"
                "\tif (chan->state != BT_BOUND && chan->state != BT_CONNECTED)\n"
                "\t\tgoto drop;\n"
                "\n"
                "\tif (chan->imtu < skb->len)\n"
                "\t\tgoto drop;\n"
                "\n"
                "\t/* Store remote BD_ADDR and PSM for msg_name */\n"
                "\tbacpy(&bt_cb(skb)->l2cap.bdaddr, &hcon->dst);\n"
                "\tbt_cb(skb)->l2cap.psm = psm;\n"
                "\n"
                "\tif (!chan->ops->recv(chan, skb)) {\n"
                "\t\tl2cap_chan_unlock(chan);\n"
                "\t\tl2cap_chan_put(chan);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "drop:\n"
                "\tl2cap_chan_put(chan);\n",
                "\tBT_DBG(\"chan %p, len %d\", chan, skb->len);\n"
                "\n"
                "\tl2cap_chan_lock(chan);\n"
                "\n"
                "\tif (chan->state != BT_BOUND && chan->state != BT_CONNECTED)\n"
                "\t\tgoto drop;\n"
                "\n"
                "\tif (chan->imtu < skb->len)\n"
                "\t\tgoto drop;\n"
                "\n"
                "\t/* Store remote BD_ADDR and PSM for msg_name */\n"
                "\tbacpy(&bt_cb(skb)->l2cap.bdaddr, &hcon->dst);\n"
                "\tbt_cb(skb)->l2cap.psm = psm;\n"
                "\n"
                "\tif (!chan->ops->recv(chan, skb)) {\n"
                "\t\tl2cap_chan_unlock(chan);\n"
                "\t\tl2cap_chan_put(chan);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "drop:\n"
                "\tl2cap_chan_unlock(chan);\n"
                "\tl2cap_chan_put(chan);\n",
            ),
            (
                "\tcase L2CAP_CID_CONN_LESS:\n"
                "\t\tpsm = get_unaligned((__le16 *) skb->data);\n"
                "\t\tskb_pull(skb, L2CAP_PSMLEN_SIZE);\n"
                "\t\tl2cap_conless_channel(conn, psm, skb);\n"
                "\t\tbreak;\n",
                "\tcase L2CAP_CID_CONN_LESS:\n"
                "\t\tif (skb->len < L2CAP_PSMLEN_SIZE) {\n"
                "\t\t\tkfree_skb(skb);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpsm = get_unaligned((__le16 *) skb->data);\n"
                "\t\tskb_pull(skb, L2CAP_PSMLEN_SIZE);\n"
                "\t\tl2cap_conless_channel(conn, psm, skb);\n"
                "\t\tbreak;\n",
            ),
        ],
    )

    # =========================================================================
    # 24. net/bluetooth/l2cap_sock.c — getsockopt len, CONNINFO NULL, BT_RCVMTU==0, NULL sk cbs
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/l2cap_sock.c",
        "/* COS17_R5_BT_L2CAP_SOCK_FIX */",
        "l2cap_sock.c fix getsockopt int len, CONNINFO NULL, BT_RCVMTU min, and NULL sk in chan cbs",
        [
            (
                "\tint err = 0;\n"
                "\tsize_t len;\n"
                "\tu32 opt;\n"
                "\n"
                "\tBT_DBG(\"sk %p\", sk);\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tlock_sock(sk);\n",
                "\tint len, err = 0; /* COS17_R5_BT_L2CAP_SOCK_FIX */\n"
                "\tu32 opt;\n"
                "\n"
                "\tBT_DBG(\"sk %p\", sk);\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tif (len < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlock_sock(sk);\n",
            ),
            (
                "\t\tlen = min(len, sizeof(opts));\n",
                "\t\tlen = min_t(unsigned int, len, sizeof(opts));\n",
            ),
            (
                "\tcase L2CAP_CONNINFO:\n"
                "\t\tif (sk->sk_state != BT_CONNECTED &&\n"
                "\t\t    !(sk->sk_state == BT_CONNECT2 &&\n"
                "\t\t      test_bit(BT_SK_DEFER_SETUP, &bt_sk(sk)->flags))) {\n"
                "\t\t\terr = -ENOTCONN;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tmemset(&cinfo, 0, sizeof(cinfo));\n"
                "\t\tcinfo.hci_handle = chan->conn->hcon->handle;\n"
                "\t\tmemcpy(cinfo.dev_class, chan->conn->hcon->dev_class, 3);\n"
                "\n"
                "\t\tlen = min(len, sizeof(cinfo));\n",
                "\tcase L2CAP_CONNINFO:\n"
                "\t\tif (sk->sk_state != BT_CONNECTED &&\n"
                "\t\t    !(sk->sk_state == BT_CONNECT2 &&\n"
                "\t\t      test_bit(BT_SK_DEFER_SETUP, &bt_sk(sk)->flags))) {\n"
                "\t\t\terr = -ENOTCONN;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!chan->conn || !chan->conn->hcon) {\n"
                "\t\t\terr = -ENOTCONN;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tmemset(&cinfo, 0, sizeof(cinfo));\n"
                "\t\tcinfo.hci_handle = chan->conn->hcon->handle;\n"
                "\t\tmemcpy(cinfo.dev_class, chan->conn->hcon->dev_class, 3);\n"
                "\n"
                "\t\tlen = min_t(unsigned int, len, sizeof(cinfo));\n",
            ),
            (
                "\tif (level != SOL_BLUETOOTH)\n"
                "\t\treturn -ENOPROTOOPT;\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tlock_sock(sk);\n",
                "\tif (level != SOL_BLUETOOTH)\n"
                "\t\treturn -ENOPROTOOPT;\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tif (len < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlock_sock(sk);\n",
            ),
            (
                "\t\tif (get_user(opt, (u16 __user *) optval)) {\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tchan->imtu = opt;\n",
                "\t\tif (get_user(opt, (u16 __user *) optval)) {\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (opt < L2CAP_LE_MIN_MTU) {\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tchan->imtu = opt;\n",
            ),
            (
                "\tstruct sock *sk = chan->data;\n"
                "\n"
                "\tsk->sk_state = state;\n",
                "\tstruct sock *sk = chan->data;\n"
                "\n"
                "\tif (!sk)\n"
                "\t\treturn;\n"
                "\n"
                "\tsk->sk_state = state;\n",
            ),
            (
                "static void l2cap_sock_ready_cb(struct l2cap_chan *chan)\n"
                "{\n"
                "\tstruct sock *sk = chan->data;\n"
                "\tstruct sock *parent;\n"
                "\n"
                "\tlock_sock(sk);\n",
                "static void l2cap_sock_ready_cb(struct l2cap_chan *chan)\n"
                "{\n"
                "\tstruct sock *sk = chan->data;\n"
                "\tstruct sock *parent;\n"
                "\n"
                "\tif (!sk)\n"
                "\t\treturn;\n"
                "\n"
                "\tlock_sock(sk);\n",
            ),
            (
                "static void l2cap_sock_defer_cb(struct l2cap_chan *chan)\n"
                "{\n"
                "\tstruct sock *parent, *sk = chan->data;\n"
                "\n"
                "\tlock_sock(sk);\n",
                "static void l2cap_sock_defer_cb(struct l2cap_chan *chan)\n"
                "{\n"
                "\tstruct sock *parent, *sk = chan->data;\n"
                "\n"
                "\tif (!sk)\n"
                "\t\treturn;\n"
                "\n"
                "\tlock_sock(sk);\n",
            ),
            (
                "static void l2cap_sock_set_shutdown_cb(struct l2cap_chan *chan)\n"
                "{\n"
                "\tstruct sock *sk = chan->data;\n"
                "\n"
                "\tlock_sock(sk);\n",
                "static void l2cap_sock_set_shutdown_cb(struct l2cap_chan *chan)\n"
                "{\n"
                "\tstruct sock *sk = chan->data;\n"
                "\n"
                "\tif (!sk)\n"
                "\t\treturn;\n"
                "\n"
                "\tlock_sock(sk);\n",
            ),
            (
                "static void l2cap_sock_suspend_cb(struct l2cap_chan *chan)\n"
                "{\n"
                "\tstruct sock *sk = chan->data;\n"
                "\n"
                "\tset_bit(BT_SK_SUSPEND, &bt_sk(sk)->flags);\n",
                "static void l2cap_sock_suspend_cb(struct l2cap_chan *chan)\n"
                "{\n"
                "\tstruct sock *sk = chan->data;\n"
                "\n"
                "\tif (!sk)\n"
                "\t\treturn;\n"
                "\n"
                "\tset_bit(BT_SK_SUSPEND, &bt_sk(sk)->flags);\n",
            ),
        ],
    )

    # =========================================================================
    # 25. net/bluetooth/mgmt.c — strnlen OOB, OOB completion locks/NULL skb, tlv OOB, leaks
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/mgmt.c",
        "/* COS17_R5_BT_MGMT_FIX */",
        "mgmt.c fix dev/short_name strnlen, OOB completion locks & NULL skb, tlv_data_is_valid OOB, and cmd/conn/skb leaks",
        [
            (
                "\tname_len = strlen(hdev->dev_name);\n"
                "\teir_len = eir_append_data(eir, eir_len, EIR_NAME_COMPLETE,\n"
                "\t\t\t\t  hdev->dev_name, name_len);\n"
                "\n"
                "\tname_len = strlen(hdev->short_name);\n",
                "\tname_len = strnlen(hdev->dev_name, sizeof(hdev->dev_name)); /* COS17_R5_BT_MGMT_FIX */\n"
                "\teir_len = eir_append_data(eir, eir_len, EIR_NAME_COMPLETE,\n"
                "\t\t\t\t  hdev->dev_name, name_len);\n"
                "\n"
                "\tname_len = strnlen(hdev->short_name, sizeof(hdev->short_name));\n",
            ),
            (
                "\t\t/* ENODATA means there were no HCI commands queued */\n"
                "\t\tif (err == -ENODATA) {\n"
                "\t\t\tcancel_delayed_work(&hdev->power_off);\n"
                "\t\t\tqueue_work(hdev->req_workqueue, &hdev->power_off.work);\n"
                "\t\t\terr = 0;\n"
                "\t\t}\n",
                "\t\t/* ENODATA means there were no HCI commands queued */\n"
                "\t\tif (err == -ENODATA) {\n"
                "\t\t\tcancel_delayed_work(&hdev->power_off);\n"
                "\t\t\tqueue_work(hdev->req_workqueue, &hdev->power_off.work);\n"
                "\t\t\terr = 0;\n"
                "\t\t} else if (err < 0) {\n"
                "\t\t\tmgmt_pending_remove(cmd);\n"
                "\t\t}\n",
            ),
            (
                "\tcmd = pending_find(MGMT_OP_READ_LOCAL_OOB_DATA, hdev);\n"
                "\tif (!cmd)\n"
                "\t\treturn;\n",
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\tcmd = pending_find(MGMT_OP_READ_LOCAL_OOB_DATA, hdev);\n"
                "\tif (!cmd)\n"
                "\t\tgoto unlock;\n",
            ),
            (
                "remove:\n"
                "\tmgmt_pending_remove(cmd);\n"
                "}\n",
                "remove:\n"
                "\tmgmt_pending_remove(cmd);\n"
                "unlock:\n"
                "\thci_dev_unlock(hdev);\n"
                "}\n",
            ),
            (
                "\terr = hci_req_run(&req, get_clock_info_complete);\n"
                "\tif (err < 0)\n"
                "\t\tmgmt_pending_remove(cmd);\n",
                "\terr = hci_req_run(&req, get_clock_info_complete);\n"
                "\tif (err < 0) {\n"
                "\t\tif (conn) {\n"
                "\t\t\thci_conn_drop(conn);\n"
                "\t\t\thci_conn_put(conn);\n"
                "\t\t}\n"
                "\t\tmgmt_pending_remove(cmd);\n"
                "\t}\n",
            ),
            (
                "\tcmd = pending_find(MGMT_OP_READ_LOCAL_OOB_EXT_DATA, hdev);\n"
                "\tif (!cmd)\n"
                "\t\treturn;\n"
                "\n"
                "\tmgmt_cp = cmd->param;\n"
                "\n"
                "\tif (status) {\n"
                "\t\tstatus = mgmt_status(status);\n",
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\tcmd = pending_find(MGMT_OP_READ_LOCAL_OOB_EXT_DATA, hdev);\n"
                "\tif (!cmd)\n"
                "\t\tgoto unlock;\n"
                "\n"
                "\tmgmt_cp = cmd->param;\n"
                "\n"
                "\tif (status || !skb) {\n"
                "\t\tstatus = status ? mgmt_status(status) : MGMT_STATUS_FAILED;\n",
            ),
            (
                "done:\n"
                "\tkfree(mgmt_rp);\n"
                "\tmgmt_pending_remove(cmd);\n"
                "}\n",
                "done:\n"
                "\tkfree(mgmt_rp);\n"
                "\tmgmt_pending_remove(cmd);\n"
                "unlock:\n"
                "\thci_dev_unlock(hdev);\n"
                "}\n",
            ),
            (
                "\tfor (i = 0, cur_len = 0; i < len; i += (cur_len + 1)) {\n"
                "\t\tcur_len = data[i];\n"
                "\n"
                "\t\tif (!cur_len)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (data[i + 1] == EIR_FLAGS &&\n"
                "\t\t    (!is_adv_data || flags_managed(adv_flags)))\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\tif (data[i + 1] == EIR_TX_POWER && tx_power_managed(adv_flags))\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\tif (data[i + 1] == EIR_NAME_COMPLETE && name_managed(adv_flags))\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\tif (data[i + 1] == EIR_NAME_SHORT && name_managed(adv_flags))\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\tif (data[i + 1] == EIR_APPEARANCE &&\n"
                "\t\t    appearance_managed(adv_flags))\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\t/* If the current field length would exceed the total data\n"
                "\t\t * length, then it's invalid.\n"
                "\t\t */\n"
                "\t\tif (i + cur_len >= len)\n"
                "\t\t\treturn false;\n"
                "\t}\n",
                "\tfor (i = 0, cur_len = 0; i < len; i += (cur_len + 1)) {\n"
                "\t\tcur_len = data[i];\n"
                "\n"
                "\t\tif (!cur_len)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/* If the current field length would exceed the total data\n"
                "\t\t * length, then it's invalid.\n"
                "\t\t */\n"
                "\t\tif (i + cur_len >= len)\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\tif (data[i + 1] == EIR_FLAGS &&\n"
                "\t\t    (!is_adv_data || flags_managed(adv_flags)))\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\tif (data[i + 1] == EIR_TX_POWER && tx_power_managed(adv_flags))\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\tif (data[i + 1] == EIR_NAME_COMPLETE && name_managed(adv_flags))\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\tif (data[i + 1] == EIR_NAME_SHORT && name_managed(adv_flags))\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\tif (data[i + 1] == EIR_APPEARANCE &&\n"
                "\t\t    appearance_managed(adv_flags))\n"
                "\t\t\treturn false;\n"
                "\t}\n",
            ),
            (
                "\tunsigned int prev_instance_cnt = hdev->adv_instance_cnt;\n",
                "\tunsigned int prev_instance_cnt;\n",
            ),
            (
                "\thci_dev_lock(hdev);\n"
                "\n"
                "\tif (timeout && !hdev_is_powered(hdev)) {\n",
                "\thci_dev_lock(hdev);\n"
                "\tprev_instance_cnt = hdev->adv_instance_cnt;\n"
                "\n"
                "\tif (timeout && !hdev_is_powered(hdev)) {\n",
            ),
            (
                "\tcmd = mgmt_pending_add(sk, MGMT_OP_REMOVE_ADVERTISING, hdev, data,\n"
                "\t\t\t       data_len);\n"
                "\tif (!cmd) {\n"
                "\t\terr = -ENOMEM;\n"
                "\t\tgoto unlock;\n"
                "\t}\n",
                "\tcmd = mgmt_pending_add(sk, MGMT_OP_REMOVE_ADVERTISING, hdev, data,\n"
                "\t\t\t       data_len);\n"
                "\tif (!cmd) {\n"
                "\t\thci_req_purge(&req);\n"
                "\t\terr = -ENOMEM;\n"
                "\t\tgoto unlock;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 26. net/bluetooth/rfcomm/core.c — remote OOB/skb_pull, mtu==0 loop, dlc_accept lock, frag leak
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/rfcomm/core.c",
        "/* COS17_R5_BT_RFCOMM_CORE_FIX */",
        "rfcomm/core.c fix frame/MCC OOB reads, mtu==0 infinite loop, rfcomm_dlc_accept lock, and frag_list leak",
        [
            (
                "static int rfcomm_check_security(struct rfcomm_dlc *d)\n"
                "{\n"
                "\tstruct sock *sk = d->session->sock->sk;\n"
                "\tstruct l2cap_conn *conn = l2cap_pi(sk)->chan->conn;\n"
                "\n"
                "\t__u8 auth_type;\n",
                "static int rfcomm_check_security(struct rfcomm_dlc *d)\n"
                "{\n"
                "\tstruct sock *sk; /* COS17_R5_BT_RFCOMM_CORE_FIX */\n"
                "\tstruct l2cap_conn *conn;\n"
                "\t__u8 auth_type;\n"
                "\n"
                "\tif (!d->session || !d->session->sock || !d->session->sock->sk)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tsk = d->session->sock->sk;\n"
                "\tconn = l2cap_pi(sk)->chan->conn;\n"
                "\tif (!conn || !conn->hcon)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tfor (; frag; frag = next) {\n"
                "\t\tint ret;\n"
                "\n"
                "\t\tnext = frag->next;\n"
                "\n"
                "\t\tret = rfcomm_dlc_send_frag(d, frag);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_kfree_skb_irq(frag);\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\n"
                "\t\tlen += ret;\n"
                "\t}\n"
                "\n"
                "unlock:\n"
                "\tspin_unlock_irqrestore(&d->tx_queue.lock, flags);\n",
                "\tfor (; frag; frag = next) {\n"
                "\t\tint ret;\n"
                "\n"
                "\t\tnext = frag->next;\n"
                "\n"
                "\t\tret = rfcomm_dlc_send_frag(d, frag);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto unlock;\n"
                "\n"
                "\t\tlen += ret;\n"
                "\t}\n"
                "\n"
                "unlock:\n"
                "\tspin_unlock_irqrestore(&d->tx_queue.lock, flags);\n"
                "\n"
                "\twhile (frag) {\n"
                "\t\tnext = frag->next;\n"
                "\t\tkfree_skb(frag);\n"
                "\t\tfrag = next;\n"
                "\t}\n",
            ),
            (
                "void rfcomm_dlc_accept(struct rfcomm_dlc *d)\n"
                "{\n"
                "\tstruct sock *sk = d->session->sock->sk;\n"
                "\tstruct l2cap_conn *conn = l2cap_pi(sk)->chan->conn;\n"
                "\n"
                "\tBT_DBG(\"dlc %p\", d);\n"
                "\n"
                "\trfcomm_send_ua(d->session, d->dlci);\n"
                "\n"
                "\trfcomm_dlc_clear_timer(d);\n"
                "\n"
                "\trfcomm_dlc_lock(d);\n"
                "\td->state = BT_CONNECTED;\n"
                "\td->state_change(d, 0);\n"
                "\trfcomm_dlc_unlock(d);\n"
                "\n"
                "\tif (d->role_switch)\n"
                "\t\thci_conn_switch_role(conn->hcon, 0x00);\n"
                "\n"
                "\trfcomm_send_msc(d->session, 1, d->dlci, d->v24_sig);\n"
                "}\n"
                "\n"
                "static void rfcomm_check_accept(struct rfcomm_dlc *d)\n"
                "{\n"
                "\tif (rfcomm_check_security(d)) {\n"
                "\t\tif (d->defer_setup) {\n"
                "\t\t\tset_bit(RFCOMM_DEFER_SETUP, &d->flags);\n"
                "\t\t\trfcomm_dlc_set_timer(d, RFCOMM_AUTH_TIMEOUT);\n"
                "\n"
                "\t\t\trfcomm_dlc_lock(d);\n"
                "\t\t\td->state = BT_CONNECT2;\n"
                "\t\t\td->state_change(d, 0);\n"
                "\t\t\trfcomm_dlc_unlock(d);\n"
                "\t\t} else\n"
                "\t\t\trfcomm_dlc_accept(d);\n",
                "static void __rfcomm_dlc_accept(struct rfcomm_dlc *d)\n"
                "{\n"
                "\tstruct sock *sk;\n"
                "\tstruct l2cap_conn *conn;\n"
                "\n"
                "\tBT_DBG(\"dlc %p\", d);\n"
                "\n"
                "\tif (!d->session || !d->session->sock || !d->session->sock->sk)\n"
                "\t\treturn;\n"
                "\n"
                "\tsk = d->session->sock->sk;\n"
                "\tconn = l2cap_pi(sk)->chan->conn;\n"
                "\n"
                "\trfcomm_send_ua(d->session, d->dlci);\n"
                "\n"
                "\trfcomm_dlc_clear_timer(d);\n"
                "\n"
                "\trfcomm_dlc_lock(d);\n"
                "\td->state = BT_CONNECTED;\n"
                "\td->state_change(d, 0);\n"
                "\trfcomm_dlc_unlock(d);\n"
                "\n"
                "\tif (d->role_switch && conn && conn->hcon)\n"
                "\t\thci_conn_switch_role(conn->hcon, 0x00);\n"
                "\n"
                "\trfcomm_send_msc(d->session, 1, d->dlci, d->v24_sig);\n"
                "}\n"
                "\n"
                "void rfcomm_dlc_accept(struct rfcomm_dlc *d)\n"
                "{\n"
                "\trfcomm_lock();\n"
                "\t__rfcomm_dlc_accept(d);\n"
                "\trfcomm_unlock();\n"
                "}\n"
                "\n"
                "static void rfcomm_check_accept(struct rfcomm_dlc *d)\n"
                "{\n"
                "\tif (rfcomm_check_security(d)) {\n"
                "\t\tif (d->defer_setup) {\n"
                "\t\t\tset_bit(RFCOMM_DEFER_SETUP, &d->flags);\n"
                "\t\t\trfcomm_dlc_set_timer(d, RFCOMM_AUTH_TIMEOUT);\n"
                "\n"
                "\t\t\trfcomm_dlc_lock(d);\n"
                "\t\t\td->state = BT_CONNECT2;\n"
                "\t\t\td->state_change(d, 0);\n"
                "\t\t\trfcomm_dlc_unlock(d);\n"
                "\t\t} else\n"
                "\t\t\t__rfcomm_dlc_accept(d);\n",
            ),
            (
                "\td->mtu = __le16_to_cpu(pn->mtu);\n"
                "\n"
                "\tif (cr && d->mtu > s->mtu)\n",
                "\td->mtu = __le16_to_cpu(pn->mtu);\n"
                "\n"
                "\tif (!d->mtu)\n"
                "\t\td->mtu = RFCOMM_DEFAULT_MTU;\n"
                "\n"
                "\tif (cr && d->mtu > s->mtu)\n",
            ),
            (
                "static int rfcomm_recv_pn(struct rfcomm_session *s, int cr, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_pn *pn = (void *) skb->data;\n"
                "\tstruct rfcomm_dlc *d;\n"
                "\tu8 dlci = pn->dlci;\n",
                "static int rfcomm_recv_pn(struct rfcomm_session *s, int cr, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_pn *pn;\n"
                "\tstruct rfcomm_dlc *d;\n"
                "\tu8 dlci;\n"
                "\n"
                "\tif (skb->len < sizeof(*pn))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tpn = (void *) skb->data;\n"
                "\tdlci = pn->dlci;\n",
            ),
            (
                "static int rfcomm_recv_rpn(struct rfcomm_session *s, int cr, int len, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_rpn *rpn = (void *) skb->data;\n"
                "\tu8 dlci = __get_dlci(rpn->dlci);\n"
                "\n"
                "\tu8 bit_rate  = 0;\n"
                "\tu8 data_bits = 0;\n"
                "\tu8 stop_bits = 0;\n"
                "\tu8 parity    = 0;\n"
                "\tu8 flow_ctrl = 0;\n"
                "\tu8 xon_char  = 0;\n"
                "\tu8 xoff_char = 0;\n"
                "\tu16 rpn_mask = RFCOMM_RPN_PM_ALL;\n"
                "\n"
                "\tBT_DBG(\"dlci %d cr %d len 0x%x bitr 0x%x line 0x%x flow 0x%x xonc 0x%x xoffc 0x%x pm 0x%x\",\n"
                "\t\tdlci, cr, len, rpn->bit_rate, rpn->line_settings, rpn->flow_ctrl,\n"
                "\t\trpn->xon_char, rpn->xoff_char, rpn->param_mask);\n"
                "\n"
                "\tif (!cr)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (len == 1) {\n"
                "\t\t/* This is a request, return default (according to ETSI TS 07.10) settings */\n"
                "\t\tbit_rate  = RFCOMM_RPN_BR_9600;\n"
                "\t\tdata_bits = RFCOMM_RPN_DATA_8;\n"
                "\t\tstop_bits = RFCOMM_RPN_STOP_1;\n"
                "\t\tparity    = RFCOMM_RPN_PARITY_NONE;\n"
                "\t\tflow_ctrl = RFCOMM_RPN_FLOW_NONE;\n"
                "\t\txon_char  = RFCOMM_RPN_XON_CHAR;\n"
                "\t\txoff_char = RFCOMM_RPN_XOFF_CHAR;\n"
                "\t\tgoto rpn_out;\n"
                "\t}\n",
                "static int rfcomm_recv_rpn(struct rfcomm_session *s, int cr, int len, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_rpn *rpn;\n"
                "\tu8 dlci;\n"
                "\n"
                "\tu8 bit_rate  = 0;\n"
                "\tu8 data_bits = 0;\n"
                "\tu8 stop_bits = 0;\n"
                "\tu8 parity    = 0;\n"
                "\tu8 flow_ctrl = 0;\n"
                "\tu8 xon_char  = 0;\n"
                "\tu8 xoff_char = 0;\n"
                "\tu16 rpn_mask = RFCOMM_RPN_PM_ALL;\n"
                "\n"
                "\tif (skb->len < 1)\n"
                "\t\treturn 0;\n"
                "\n"
                "\trpn = (void *) skb->data;\n"
                "\tdlci = __get_dlci(rpn->dlci);\n"
                "\n"
                "\tif (!cr)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (len == 1) {\n"
                "\t\tBT_DBG(\"dlci %d cr %d len 0x%x\", dlci, cr, len);\n"
                "\t\t/* This is a request, return default (according to ETSI TS 07.10) settings */\n"
                "\t\tbit_rate  = RFCOMM_RPN_BR_9600;\n"
                "\t\tdata_bits = RFCOMM_RPN_DATA_8;\n"
                "\t\tstop_bits = RFCOMM_RPN_STOP_1;\n"
                "\t\tparity    = RFCOMM_RPN_PARITY_NONE;\n"
                "\t\tflow_ctrl = RFCOMM_RPN_FLOW_NONE;\n"
                "\t\txon_char  = RFCOMM_RPN_XON_CHAR;\n"
                "\t\txoff_char = RFCOMM_RPN_XOFF_CHAR;\n"
                "\t\tgoto rpn_out;\n"
                "\t}\n"
                "\n"
                "\tif (skb->len < sizeof(*rpn))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tBT_DBG(\"dlci %d cr %d len 0x%x bitr 0x%x line 0x%x flow 0x%x xonc 0x%x xoffc 0x%x pm 0x%x\",\n"
                "\t\tdlci, cr, len, rpn->bit_rate, rpn->line_settings, rpn->flow_ctrl,\n"
                "\t\trpn->xon_char, rpn->xoff_char, rpn->param_mask);\n",
            ),
            (
                "static int rfcomm_recv_rls(struct rfcomm_session *s, int cr, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_rls *rls = (void *) skb->data;\n"
                "\tu8 dlci = __get_dlci(rls->dlci);\n",
                "static int rfcomm_recv_rls(struct rfcomm_session *s, int cr, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_rls *rls;\n"
                "\tu8 dlci;\n"
                "\n"
                "\tif (skb->len < sizeof(*rls))\n"
                "\t\treturn 0;\n"
                "\n"
                "\trls = (void *) skb->data;\n"
                "\tdlci = __get_dlci(rls->dlci);\n",
            ),
            (
                "static int rfcomm_recv_msc(struct rfcomm_session *s, int cr, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_msc *msc = (void *) skb->data;\n"
                "\tstruct rfcomm_dlc *d;\n"
                "\tu8 dlci = __get_dlci(msc->dlci);\n",
                "static int rfcomm_recv_msc(struct rfcomm_session *s, int cr, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_msc *msc;\n"
                "\tstruct rfcomm_dlc *d;\n"
                "\tu8 dlci;\n"
                "\n"
                "\tif (skb->len < sizeof(*msc))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmsc = (void *) skb->data;\n"
                "\tdlci = __get_dlci(msc->dlci);\n",
            ),
            (
                "static int rfcomm_recv_mcc(struct rfcomm_session *s, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_mcc *mcc = (void *) skb->data;\n"
                "\tu8 type, cr, len;\n"
                "\n"
                "\tcr   = __test_cr(mcc->type);\n",
                "static int rfcomm_recv_mcc(struct rfcomm_session *s, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_mcc *mcc;\n"
                "\tu8 type, cr, len;\n"
                "\n"
                "\tif (skb->len < sizeof(*mcc))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmcc = (void *) skb->data;\n"
                "\tcr   = __test_cr(mcc->type);\n",
            ),
            (
                "\tif (pf && d->cfc) {\n"
                "\t\tu8 credits = *(u8 *) skb->data; skb_pull(skb, 1);\n",
                "\tif (pf && d->cfc) {\n"
                "\t\tu8 credits;\n"
                "\n"
                "\t\tif (skb->len < 1)\n"
                "\t\t\tgoto drop;\n"
                "\n"
                "\t\tcredits = *(u8 *) skb->data;\n"
                "\t\tskb_pull(skb, 1);\n",
            ),
            (
                "static struct rfcomm_session *rfcomm_recv_frame(struct rfcomm_session *s,\n"
                "\t\t\t\t\t\tstruct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_hdr *hdr = (void *) skb->data;\n"
                "\tu8 type, dlci, fcs;\n"
                "\n"
                "\tif (!s) {\n"
                "\t\t/* no session, so free socket data */\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn s;\n"
                "\t}\n"
                "\n"
                "\tdlci = __get_dlci(hdr->addr);\n"
                "\ttype = __get_type(hdr->ctrl);\n"
                "\n"
                "\t/* Trim FCS */\n"
                "\tskb->len--; skb->tail--;\n"
                "\tfcs = *(u8 *)skb_tail_pointer(skb);\n"
                "\n"
                "\tif (__check_fcs(skb->data, type, fcs)) {\n"
                "\t\tBT_ERR(\"bad checksum in packet\");\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn s;\n"
                "\t}\n"
                "\n"
                "\tif (__test_ea(hdr->len))\n"
                "\t\tskb_pull(skb, 3);\n"
                "\telse\n"
                "\t\tskb_pull(skb, 4);\n",
                "static struct rfcomm_session *rfcomm_recv_frame(struct rfcomm_session *s,\n"
                "\t\t\t\t\t\tstruct sk_buff *skb)\n"
                "{\n"
                "\tstruct rfcomm_hdr *hdr;\n"
                "\tu8 type, dlci, fcs;\n"
                "\tunsigned int hdr_len;\n"
                "\n"
                "\tif (!s || skb->len < 4) {\n"
                "\t\t/* no session or malformed frame, free socket data */\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn s;\n"
                "\t}\n"
                "\n"
                "\thdr = (void *) skb->data;\n"
                "\thdr_len = __test_ea(hdr->len) ? 3 : 4;\n"
                "\tif (skb->len < hdr_len + 1) {\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn s;\n"
                "\t}\n"
                "\n"
                "\tdlci = __get_dlci(hdr->addr);\n"
                "\ttype = __get_type(hdr->ctrl);\n"
                "\n"
                "\t/* Trim FCS */\n"
                "\tskb->len--; skb->tail--;\n"
                "\tfcs = *(u8 *)skb_tail_pointer(skb);\n"
                "\n"
                "\tif (__check_fcs(skb->data, type, fcs)) {\n"
                "\t\tBT_ERR(\"bad checksum in packet\");\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn s;\n"
                "\t}\n"
                "\n"
                "\tskb_pull(skb, hdr_len);\n",
            ),
            (
                "\t\t\t\t\td->state_change(d, 0);\n"
                "\t\t\t\t\trfcomm_dlc_unlock(d);\n"
                "\t\t\t\t} else\n"
                "\t\t\t\t\trfcomm_dlc_accept(d);\n",
                "\t\t\t\t\td->state_change(d, 0);\n"
                "\t\t\t\t\trfcomm_dlc_unlock(d);\n"
                "\t\t\t\t} else\n"
                "\t\t\t\t\t__rfcomm_dlc_accept(d);\n",
            ),
        ],
    )

    # =========================================================================
    # 27. net/bluetooth/rfcomm/sock.c — skb leak, CONNINFO NULL, getsockopt int len
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/rfcomm/sock.c",
        "/* COS17_R5_BT_RFCOMM_SOCK_FIX */",
        "rfcomm/sock.c fix sk_data_ready skb leak, RFCOMM_CONNINFO NULL deref, and getsockopt int len",
        [
            (
                "static void rfcomm_sk_data_ready(struct rfcomm_dlc *d, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct sock *sk = d->owner;\n"
                "\tif (!sk)\n"
                "\t\treturn;\n",
                "static void rfcomm_sk_data_ready(struct rfcomm_dlc *d, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct sock *sk = d->owner; /* COS17_R5_BT_RFCOMM_SOCK_FIX */\n"
                "\tif (!sk) {\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tint err = 0;\n"
                "\tsize_t len;\n"
                "\tu32 opt;\n"
                "\n"
                "\tBT_DBG(\"sk %p\", sk);\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tlock_sock(sk);\n",
                "\tint len, err = 0;\n"
                "\tu32 opt;\n"
                "\n"
                "\tBT_DBG(\"sk %p\", sk);\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tif (len < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlock_sock(sk);\n",
            ),
            (
                "\tcase RFCOMM_CONNINFO:\n"
                "\t\tif (sk->sk_state != BT_CONNECTED &&\n"
                "\t\t\t\t\t!rfcomm_pi(sk)->dlc->defer_setup) {\n"
                "\t\t\terr = -ENOTCONN;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tl2cap_sk = rfcomm_pi(sk)->dlc->session->sock->sk;\n"
                "\t\tconn = l2cap_pi(l2cap_sk)->chan->conn;\n"
                "\n"
                "\t\tmemset(&cinfo, 0, sizeof(cinfo));\n"
                "\t\tcinfo.hci_handle = conn->hcon->handle;\n"
                "\t\tmemcpy(cinfo.dev_class, conn->hcon->dev_class, 3);\n"
                "\n"
                "\t\tlen = min(len, sizeof(cinfo));\n",
                "\tcase RFCOMM_CONNINFO:\n"
                "\t\tif (sk->sk_state != BT_CONNECTED &&\n"
                "\t\t    !(sk->sk_state == BT_CONNECT2 &&\n"
                "\t\t      rfcomm_pi(sk)->dlc->defer_setup)) {\n"
                "\t\t\terr = -ENOTCONN;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!rfcomm_pi(sk)->dlc->session ||\n"
                "\t\t    !rfcomm_pi(sk)->dlc->session->sock ||\n"
                "\t\t    !rfcomm_pi(sk)->dlc->session->sock->sk) {\n"
                "\t\t\terr = -ENOTCONN;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tl2cap_sk = rfcomm_pi(sk)->dlc->session->sock->sk;\n"
                "\t\tconn = l2cap_pi(l2cap_sk)->chan->conn;\n"
                "\t\tif (!conn || !conn->hcon) {\n"
                "\t\t\terr = -ENOTCONN;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tmemset(&cinfo, 0, sizeof(cinfo));\n"
                "\t\tcinfo.hci_handle = conn->hcon->handle;\n"
                "\t\tmemcpy(cinfo.dev_class, conn->hcon->dev_class, 3);\n"
                "\n"
                "\t\tlen = min_t(unsigned int, len, sizeof(cinfo));\n",
            ),
            (
                "\tint err = 0;\n"
                "\tsize_t len;\n"
                "\n"
                "\tBT_DBG(\"sk %p\", sk);\n"
                "\n"
                "\tif (level == SOL_RFCOMM)\n"
                "\t\treturn rfcomm_sock_getsockopt_old(sock, optname, optval, optlen);\n"
                "\n"
                "\tif (level != SOL_BLUETOOTH)\n"
                "\t\treturn -ENOPROTOOPT;\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tlock_sock(sk);\n",
                "\tint len, err = 0;\n"
                "\n"
                "\tBT_DBG(\"sk %p\", sk);\n"
                "\n"
                "\tif (level == SOL_RFCOMM)\n"
                "\t\treturn rfcomm_sock_getsockopt_old(sock, optname, optval, optlen);\n"
                "\n"
                "\tif (level != SOL_BLUETOOTH)\n"
                "\t\treturn -ENOPROTOOPT;\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tif (len < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlock_sock(sk);\n",
            ),
            (
                "\t\tlen = min(len, sizeof(sec));\n",
                "\t\tlen = min_t(unsigned int, len, sizeof(sec));\n",
            ),
        ],
    )

    # =========================================================================
    # 28. net/bluetooth/rfcomm/tty.c — pending skb leak, NULL tty_dev, mtu==0 loop
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/rfcomm/tty.c",
        "/* COS17_R5_BT_RFCOMM_TTY_FIX */",
        "rfcomm/tty.c purge pending skbs, guard NULL tty_dev, and prevent dlc->mtu==0 infinite loop",
        [
            (
                "\trfcomm_dlc_put(dlc);\n"
                "\n"
                "\tif (dev->tty_dev)\n"
                "\t\ttty_unregister_device(rfcomm_tty_driver, dev->id);\n",
                "\tskb_queue_purge(&dev->pending); /* COS17_R5_BT_RFCOMM_TTY_FIX */\n"
                "\trfcomm_dlc_put(dlc);\n"
                "\n"
                "\tif (dev->tty_dev)\n"
                "\t\ttty_unregister_device(rfcomm_tty_driver, dev->id);\n",
            ),
            (
                "\tif (dev->tty_dev->parent)\n"
                "\t\tdevice_move(dev->tty_dev, NULL, DPM_ORDER_DEV_LAST);\n",
                "\tif (dev->tty_dev && dev->tty_dev->parent)\n"
                "\t\tdevice_move(dev->tty_dev, NULL, DPM_ORDER_DEV_LAST);\n",
            ),
            (
                "\tif (conn && device_is_registered(&conn->dev))\n"
                "\t\tdevice_move(dev->tty_dev, &conn->dev, DPM_ORDER_DEV_AFTER_PARENT);\n",
                "\tif (conn && dev->tty_dev && device_is_registered(&conn->dev))\n"
                "\t\tdevice_move(dev->tty_dev, &conn->dev, DPM_ORDER_DEV_AFTER_PARENT);\n",
            ),
            (
                "\twhile (count) {\n"
                "\t\tsize = min_t(uint, count, dlc->mtu);\n",
                "\tif (!dlc || !dlc->mtu)\n"
                "\t\treturn 0;\n"
                "\n"
                "\twhile (count) {\n"
                "\t\tsize = min_t(uint, count, dlc->mtu);\n",
            ),
        ],
    )

    # =========================================================================
    # 29. net/bluetooth/sco.c — socket UAFs, getsockopt int len, NULL conn/hcon, hci_conn_drop leak
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/sco.c",
        "/* COS17_R5_BT_SCO_FIX */",
        "sco.c fix socket UAFs in recv_frame/conn_ready/get_sock_listen, getsockopt len, NULL conn, and conn_drop leak",
        [
            (
                "\terr = sco_chan_add(conn, sk, NULL);\n"
                "\tif (err)\n"
                "\t\treturn err;\n",
                "\terr = sco_chan_add(conn, sk, NULL); /* COS17_R5_BT_SCO_FIX */\n"
                "\tif (err) {\n"
                "\t\thci_conn_drop(hcon);\n"
                "\t\treturn err;\n"
                "\t}\n",
            ),
            (
                "static void sco_recv_frame(struct sco_conn *conn, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct sock *sk;\n"
                "\n"
                "\tsco_conn_lock(conn);\n"
                "\tsk = conn->sk;\n"
                "\tsco_conn_unlock(conn);\n"
                "\n"
                "\tif (!sk)\n"
                "\t\tgoto drop;\n"
                "\n"
                "\tBT_DBG(\"sk %p len %d\", sk, skb->len);\n"
                "\n"
                "\tif (sk->sk_state != BT_CONNECTED)\n"
                "\t\tgoto drop;\n"
                "\n"
                "\tif (!sock_queue_rcv_skb(sk, skb))\n"
                "\t\treturn;\n"
                "\n"
                "drop:\n"
                "\tkfree_skb(skb);\n"
                "}\n",
                "static void sco_recv_frame(struct sco_conn *conn, struct sk_buff *skb)\n"
                "{\n"
                "\tstruct sock *sk;\n"
                "\n"
                "\tsco_conn_lock(conn);\n"
                "\tsk = conn->sk;\n"
                "\tif (sk)\n"
                "\t\tsock_hold(sk);\n"
                "\tsco_conn_unlock(conn);\n"
                "\n"
                "\tif (!sk)\n"
                "\t\tgoto drop;\n"
                "\n"
                "\tBT_DBG(\"sk %p len %d\", sk, skb->len);\n"
                "\n"
                "\tif (sk->sk_state != BT_CONNECTED)\n"
                "\t\tgoto drop;\n"
                "\n"
                "\tif (!sock_queue_rcv_skb(sk, skb)) {\n"
                "\t\tsock_put(sk);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "drop:\n"
                "\tif (sk)\n"
                "\t\tsock_put(sk);\n"
                "\tkfree_skb(skb);\n"
                "}\n",
            ),
            (
                "static struct sock *sco_get_sock_listen(bdaddr_t *src)\n"
                "{\n"
                "\tstruct sock *sk = NULL, *sk1 = NULL;\n"
                "\n"
                "\tread_lock(&sco_sk_list.lock);\n"
                "\n"
                "\tsk_for_each(sk, &sco_sk_list.head) {\n"
                "\t\tif (sk->sk_state != BT_LISTEN)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/* Exact match. */\n"
                "\t\tif (!bacmp(&sco_pi(sk)->src, src))\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\t/* Closest match */\n"
                "\t\tif (!bacmp(&sco_pi(sk)->src, BDADDR_ANY))\n"
                "\t\t\tsk1 = sk;\n"
                "\t}\n"
                "\n"
                "\tread_unlock(&sco_sk_list.lock);\n"
                "\n"
                "\treturn sk ? sk : sk1;\n"
                "}\n",
                "static struct sock *sco_get_sock_listen(bdaddr_t *src)\n"
                "{\n"
                "\tstruct sock *sk = NULL, *sk1 = NULL, *res;\n"
                "\n"
                "\tread_lock(&sco_sk_list.lock);\n"
                "\n"
                "\tsk_for_each(sk, &sco_sk_list.head) {\n"
                "\t\tif (sk->sk_state != BT_LISTEN)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/* Exact match. */\n"
                "\t\tif (!bacmp(&sco_pi(sk)->src, src))\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\t/* Closest match */\n"
                "\t\tif (!bacmp(&sco_pi(sk)->src, BDADDR_ANY))\n"
                "\t\t\tsk1 = sk;\n"
                "\t}\n"
                "\n"
                "\tres = sk ? sk : sk1;\n"
                "\tif (res)\n"
                "\t\tsock_hold(res);\n"
                "\n"
                "\tread_unlock(&sco_sk_list.lock);\n"
                "\n"
                "\treturn res;\n"
                "}\n",
            ),
            (
                "\tcase BT_CONNECTED:\n"
                "\tcase BT_CONFIG:\n"
                "\t\tif (sco_pi(sk)->conn->hcon) {\n"
                "\t\t\tsk->sk_state = BT_DISCONN;\n"
                "\t\t\tsco_sock_set_timer(sk, SCO_DISCONN_TIMEOUT);\n"
                "\t\t\tsco_conn_lock(sco_pi(sk)->conn);\n"
                "\t\t\thci_conn_drop(sco_pi(sk)->conn->hcon);\n"
                "\t\t\tsco_pi(sk)->conn->hcon = NULL;\n"
                "\t\t\tsco_conn_unlock(sco_pi(sk)->conn);\n"
                "\t\t} else\n"
                "\t\t\tsco_chan_del(sk, ECONNRESET);\n"
                "\t\tbreak;\n",
                "\tcase BT_CONNECTED:\n"
                "\tcase BT_CONFIG:\n"
                "\t\tif (sco_pi(sk)->conn && sco_pi(sk)->conn->hcon) {\n"
                "\t\t\tsk->sk_state = BT_DISCONN;\n"
                "\t\t\tsco_sock_set_timer(sk, SCO_DISCONN_TIMEOUT);\n"
                "\t\t\tsco_conn_lock(sco_pi(sk)->conn);\n"
                "\t\t\tif (sco_pi(sk)->conn->hcon) {\n"
                "\t\t\t\thci_conn_drop(sco_pi(sk)->conn->hcon);\n"
                "\t\t\t\tsco_pi(sk)->conn->hcon = NULL;\n"
                "\t\t\t}\n"
                "\t\t\tsco_conn_unlock(sco_pi(sk)->conn);\n"
                "\t\t} else\n"
                "\t\t\tsco_chan_del(sk, ECONNRESET);\n"
                "\t\tbreak;\n",
            ),
            (
                "static void sco_sock_close(struct sock *sk)\n"
                "{\n"
                "\tsco_sock_clear_timer(sk);\n"
                "\tlock_sock(sk);\n"
                "\t__sco_sock_close(sk);\n"
                "\trelease_sock(sk);\n"
                "}\n",
                "static void sco_sock_close(struct sock *sk)\n"
                "{\n"
                "\tlock_sock(sk);\n"
                "\tsco_sock_clear_timer(sk);\n"
                "\t__sco_sock_close(sk);\n"
                "\trelease_sock(sk);\n"
                "}\n",
            ),
            (
                "\tif (sk->sk_state == BT_CONNECT2 &&\n"
                "\t    test_bit(BT_SK_DEFER_SETUP, &bt_sk(sk)->flags)) {\n"
                "\t\tsco_conn_defer_accept(pi->conn->hcon, pi->setting);\n",
                "\tif (sk->sk_state == BT_CONNECT2 &&\n"
                "\t    test_bit(BT_SK_DEFER_SETUP, &bt_sk(sk)->flags)) {\n"
                "\t\tif (!pi->conn || !pi->conn->hcon) {\n"
                "\t\t\trelease_sock(sk);\n"
                "\t\t\treturn -ENOTCONN;\n"
                "\t\t}\n"
                "\t\tsco_conn_defer_accept(pi->conn->hcon, pi->setting);\n",
            ),
            (
                "\tint err = 0;\n"
                "\tsize_t len;\n"
                "\n"
                "\tBT_DBG(\"sk %p\", sk);\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tlock_sock(sk);\n"
                "\n"
                "\tswitch (optname) {\n"
                "\tcase SCO_OPTIONS:\n"
                "\t\tif (sk->sk_state != BT_CONNECTED &&\n"
                "\t\t    !(sk->sk_state == BT_CONNECT2 &&\n"
                "\t\t      test_bit(BT_SK_DEFER_SETUP, &bt_sk(sk)->flags))) {\n"
                "\t\t\terr = -ENOTCONN;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\topts.mtu = sco_pi(sk)->conn->mtu;\n"
                "\n"
                "\t\tBT_DBG(\"mtu %d\", opts.mtu);\n"
                "\n"
                "\t\tlen = min(len, sizeof(opts));\n"
                "\t\tif (copy_to_user(optval, (char *)&opts, len))\n"
                "\t\t\terr = -EFAULT;\n"
                "\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase SCO_CONNINFO:\n"
                "\t\tif (sk->sk_state != BT_CONNECTED &&\n"
                "\t\t    !(sk->sk_state == BT_CONNECT2 &&\n"
                "\t\t      test_bit(BT_SK_DEFER_SETUP, &bt_sk(sk)->flags))) {\n"
                "\t\t\terr = -ENOTCONN;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tmemset(&cinfo, 0, sizeof(cinfo));\n"
                "\t\tcinfo.hci_handle = sco_pi(sk)->conn->hcon->handle;\n"
                "\t\tmemcpy(cinfo.dev_class, sco_pi(sk)->conn->hcon->dev_class, 3);\n"
                "\n"
                "\t\tlen = min(len, sizeof(cinfo));\n",
                "\tint len, err = 0;\n"
                "\n"
                "\tBT_DBG(\"sk %p\", sk);\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tif (len < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlock_sock(sk);\n"
                "\n"
                "\tswitch (optname) {\n"
                "\tcase SCO_OPTIONS:\n"
                "\t\tif ((sk->sk_state != BT_CONNECTED &&\n"
                "\t\t     !(sk->sk_state == BT_CONNECT2 &&\n"
                "\t\t       test_bit(BT_SK_DEFER_SETUP, &bt_sk(sk)->flags))) ||\n"
                "\t\t    !sco_pi(sk)->conn) {\n"
                "\t\t\terr = -ENOTCONN;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\topts.mtu = sco_pi(sk)->conn->mtu;\n"
                "\n"
                "\t\tBT_DBG(\"mtu %d\", opts.mtu);\n"
                "\n"
                "\t\tlen = min_t(unsigned int, len, sizeof(opts));\n"
                "\t\tif (copy_to_user(optval, (char *)&opts, len))\n"
                "\t\t\terr = -EFAULT;\n"
                "\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase SCO_CONNINFO:\n"
                "\t\tif ((sk->sk_state != BT_CONNECTED &&\n"
                "\t\t     !(sk->sk_state == BT_CONNECT2 &&\n"
                "\t\t       test_bit(BT_SK_DEFER_SETUP, &bt_sk(sk)->flags))) ||\n"
                "\t\t    !sco_pi(sk)->conn || !sco_pi(sk)->conn->hcon) {\n"
                "\t\t\terr = -ENOTCONN;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tmemset(&cinfo, 0, sizeof(cinfo));\n"
                "\t\tcinfo.hci_handle = sco_pi(sk)->conn->hcon->handle;\n"
                "\t\tmemcpy(cinfo.dev_class, sco_pi(sk)->conn->hcon->dev_class, 3);\n"
                "\n"
                "\t\tlen = min_t(unsigned int, len, sizeof(cinfo));\n",
            ),
            (
                "\tif (level == SOL_SCO)\n"
                "\t\treturn sco_sock_getsockopt_old(sock, optname, optval, optlen);\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tlock_sock(sk);\n",
                "\tif (level == SOL_SCO)\n"
                "\t\treturn sco_sock_getsockopt_old(sock, optname, optval, optlen);\n"
                "\n"
                "\tif (get_user(len, optlen))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tif (len < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlock_sock(sk);\n",
            ),
            (
                "static void sco_conn_ready(struct sco_conn *conn)\n"
                "{\n"
                "\tstruct sock *parent;\n"
                "\tstruct sock *sk = conn->sk;\n"
                "\n"
                "\tBT_DBG(\"conn %p\", conn);\n"
                "\n"
                "\tif (sk) {\n"
                "\t\tsco_sock_clear_timer(sk);\n"
                "\t\tbh_lock_sock(sk);\n"
                "\t\tsk->sk_state = BT_CONNECTED;\n"
                "\t\tsk->sk_state_change(sk);\n"
                "\t\tbh_unlock_sock(sk);\n"
                "\t} else {\n"
                "\t\tsco_conn_lock(conn);\n"
                "\n"
                "\t\tif (!conn->hcon) {\n"
                "\t\t\tsco_conn_unlock(conn);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tparent = sco_get_sock_listen(&conn->hcon->src);\n"
                "\t\tif (!parent) {\n"
                "\t\t\tsco_conn_unlock(conn);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tbh_lock_sock(parent);\n"
                "\n"
                "\t\tsk = sco_sock_alloc(sock_net(parent), NULL,\n"
                "\t\t\t\t    BTPROTO_SCO, GFP_ATOMIC, 0);\n"
                "\t\tif (!sk) {\n"
                "\t\t\tbh_unlock_sock(parent);\n"
                "\t\t\tsco_conn_unlock(conn);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tsco_sock_init(sk, parent);\n"
                "\n"
                "\t\tbacpy(&sco_pi(sk)->src, &conn->hcon->src);\n"
                "\t\tbacpy(&sco_pi(sk)->dst, &conn->hcon->dst);\n"
                "\n"
                "\t\thci_conn_hold(conn->hcon);\n"
                "\t\t__sco_chan_add(conn, sk, parent);\n"
                "\n"
                "\t\tif (test_bit(BT_SK_DEFER_SETUP, &bt_sk(parent)->flags))\n"
                "\t\t\tsk->sk_state = BT_CONNECT2;\n"
                "\t\telse\n"
                "\t\t\tsk->sk_state = BT_CONNECTED;\n"
                "\n"
                "\t\t/* Wake up parent */\n"
                "\t\tparent->sk_data_ready(parent);\n"
                "\n"
                "\t\tbh_unlock_sock(parent);\n"
                "\n"
                "\t\tsco_conn_unlock(conn);\n"
                "\t}\n"
                "}\n",
                "static void sco_conn_ready(struct sco_conn *conn)\n"
                "{\n"
                "\tstruct sock *parent;\n"
                "\tstruct sock *sk;\n"
                "\n"
                "\tBT_DBG(\"conn %p\", conn);\n"
                "\n"
                "\tsco_conn_lock(conn);\n"
                "\tsk = conn->sk;\n"
                "\tif (sk) {\n"
                "\t\tsock_hold(sk);\n"
                "\t\tsco_conn_unlock(conn);\n"
                "\n"
                "\t\tsco_sock_clear_timer(sk);\n"
                "\t\tbh_lock_sock(sk);\n"
                "\t\tsk->sk_state = BT_CONNECTED;\n"
                "\t\tsk->sk_state_change(sk);\n"
                "\t\tbh_unlock_sock(sk);\n"
                "\t\tsock_put(sk);\n"
                "\t} else {\n"
                "\t\tif (!conn->hcon) {\n"
                "\t\t\tsco_conn_unlock(conn);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tparent = sco_get_sock_listen(&conn->hcon->src);\n"
                "\t\tif (!parent) {\n"
                "\t\t\tsco_conn_unlock(conn);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tbh_lock_sock(parent);\n"
                "\n"
                "\t\tsk = sco_sock_alloc(sock_net(parent), NULL,\n"
                "\t\t\t\t    BTPROTO_SCO, GFP_ATOMIC, 0);\n"
                "\t\tif (!sk) {\n"
                "\t\t\tbh_unlock_sock(parent);\n"
                "\t\t\tsock_put(parent);\n"
                "\t\t\tsco_conn_unlock(conn);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tsco_sock_init(sk, parent);\n"
                "\n"
                "\t\tbacpy(&sco_pi(sk)->src, &conn->hcon->src);\n"
                "\t\tbacpy(&sco_pi(sk)->dst, &conn->hcon->dst);\n"
                "\n"
                "\t\thci_conn_hold(conn->hcon);\n"
                "\t\t__sco_chan_add(conn, sk, parent);\n"
                "\n"
                "\t\tif (test_bit(BT_SK_DEFER_SETUP, &bt_sk(parent)->flags))\n"
                "\t\t\tsk->sk_state = BT_CONNECT2;\n"
                "\t\telse\n"
                "\t\t\tsk->sk_state = BT_CONNECTED;\n"
                "\n"
                "\t\t/* Wake up parent */\n"
                "\t\tparent->sk_data_ready(parent);\n"
                "\n"
                "\t\tbh_unlock_sock(parent);\n"
                "\t\tsock_put(parent);\n"
                "\n"
                "\t\tsco_conn_unlock(conn);\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 30. net/bluetooth/smp.c — keypress OOB, NULL SMP_DEV/chan, sscanf check
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/bluetooth/smp.c",
        "/* COS17_R5_BT_SMP_FIX */",
        "smp.c fix keypress_notify OOB read, NULL SMP_DEV/smp_del_chan, and key_size sscanf check",
        [
            (
                "\tif (req->oob_flag == SMP_OOB_PRESENT && SMP_DEV(hdev)->local_oob)\n",
                "\tif (req->oob_flag == SMP_OOB_PRESENT && hdev->smp_data && /* COS17_R5_BT_SMP_FIX */\n"
                "\t    SMP_DEV(hdev) && SMP_DEV(hdev)->local_oob)\n",
            ),
            (
                "\tif (rsp->oob_flag == SMP_OOB_PRESENT && SMP_DEV(hdev)->local_oob)\n",
                "\tif (rsp->oob_flag == SMP_OOB_PRESENT && hdev->smp_data &&\n"
                "\t    SMP_DEV(hdev) && SMP_DEV(hdev)->local_oob)\n",
            ),
            (
                "static int smp_cmd_keypress_notify(struct l2cap_conn *conn,\n"
                "\t\t\t\t   struct sk_buff *skb)\n"
                "{\n"
                "\tstruct smp_cmd_keypress_notify *kp = (void *) skb->data;\n"
                "\n"
                "\tBT_DBG(\"value 0x%02x\", kp->value);\n",
                "static int smp_cmd_keypress_notify(struct l2cap_conn *conn,\n"
                "\t\t\t\t   struct sk_buff *skb)\n"
                "{\n"
                "\tstruct smp_cmd_keypress_notify *kp = (void *) skb->data;\n"
                "\n"
                "\tif (skb->len < sizeof(*kp))\n"
                "\t\treturn SMP_INVALID_PARAMS;\n"
                "\n"
                "\tBT_DBG(\"value 0x%02x\", kp->value);\n",
            ),
            (
                "\t\tstruct l2cap_chan *chan;\n"
                "\n"
                "\t\tchan = hdev->smp_bredr_data;\n"
                "\t\thdev->smp_bredr_data = NULL;\n"
                "\t\tsmp_del_chan(chan);\n"
                "\t}\n"
                "\n"
                "\thci_dev_change_flag(hdev, HCI_FORCE_BREDR_SMP);\n",
                "\t\tstruct l2cap_chan *chan;\n"
                "\n"
                "\t\tchan = hdev->smp_bredr_data;\n"
                "\t\thdev->smp_bredr_data = NULL;\n"
                "\t\tif (chan)\n"
                "\t\t\tsmp_del_chan(chan);\n"
                "\t}\n"
                "\n"
                "\thci_dev_change_flag(hdev, HCI_FORCE_BREDR_SMP);\n",
            ),
            (
                "\tsscanf(buf, \"%hhu\", &key_size);\n"
                "\n"
                "\tif (key_size > hdev->le_max_key_size ||\n",
                "\tif (sscanf(buf, \"%hhu\", &key_size) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (key_size > hdev->le_max_key_size ||\n",
            ),
            (
                "\tsscanf(buf, \"%hhu\", &key_size);\n"
                "\n"
                "\tif (key_size > SMP_MAX_ENC_KEY_SIZE ||\n",
                "\tif (sscanf(buf, \"%hhu\", &key_size) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (key_size > SMP_MAX_ENC_KEY_SIZE ||\n",
            ),
        ],
    )
