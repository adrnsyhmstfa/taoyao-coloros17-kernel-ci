"""Round 12 Wave 2 deep semantic audit fixes (drivers/thermal/).

Covers 37 audited compiled sources (34 modified, 3 CLEAN):
  1. drivers/thermal/cpu_cooling.c
  2. drivers/thermal/devfreq_cooling.c
  3. drivers/thermal/mi_thermal_interface.c
  4. drivers/thermal/msm-tsens.c
  5. drivers/thermal/of-thermal.c
  6. drivers/thermal/power_allocator.c
  7. drivers/thermal/step_wise.c
  8. drivers/thermal/thermal_core.c
  9. drivers/thermal/thermal_debugfs.c
 10. drivers/thermal/thermal_helpers.c
 11. drivers/thermal/thermal_hwmon.c
 12. drivers/thermal/thermal_sysfs.c
 13. drivers/thermal/tsens-calib.c
 14. drivers/thermal/tsens-dbg.c
 15. drivers/thermal/tsens-mtc.c
 16. drivers/thermal/tsens1xxx.c
 17. drivers/thermal/tsens2xxx.c
 18. drivers/thermal/user_space.c
 19. drivers/thermal/qcom/adc-tm-common.c
 20. drivers/thermal/qcom/adc-tm.c
 21. drivers/thermal/qcom/adc-tm5.c
 22. drivers/thermal/qcom/adc-tm7.c
 23. drivers/thermal/qcom/bcl_pmic5.c
 24. drivers/thermal/qcom/bcl_soc.c
 25. drivers/thermal/qcom/cpu_hotplug.c
 26. drivers/thermal/qcom/cpu_isolate.c
 27. drivers/thermal/qcom/cpu_voltage_cooling.c
 28. drivers/thermal/qcom/ddr_cdev.c (CLEAN)
 29. drivers/thermal/qcom/max31760_fan.c
 30. drivers/thermal/qcom/msm_lmh_dcvs.c
 31. drivers/thermal/qcom/policy_engine.c
 32. drivers/thermal/qcom/qcom-spmi-temp-alarm.c
 33. drivers/thermal/qcom/qmi_cooling.c
 34. drivers/thermal/qcom/qmi_sensors.c
 35. drivers/thermal/qcom/sdpm_clk.c
 36. drivers/thermal/qcom/thermal_mitigation_device_service_v01.c (CLEAN)
 37. drivers/thermal/qcom/thermal_sensor_service_v01.c (CLEAN)
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 12 Wave 2 audit fixes."""
    # =========================================================================
    # 1. drivers/thermal/cpu_cooling.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/cpu_cooling.c",
        "/* COS17_R12_W2_CPU_COOLING_FIX */",
        "cpu_cooling: lock list, fix ida mismatch, policy NULL order, qos rc",
        [
            (
                "struct cpufreq_cooling_device {\n"
                "\tint id;\n",
                "struct cpufreq_cooling_device {\n"
                "\tint id; /* COS17_R12_W2_CPU_COOLING_FIX */\n"
                "\tint ida_id;\n",
            ),
            (
                "\tlist_for_each_entry(cpufreq_cdev, &cpufreq_cdev_list, node) {\n"
                "\t\tsscanf(cpufreq_cdev->cdev->type, \"thermal-cpufreq-%d\", &cdev_cpu);\n"
                "\t\tif (cdev_cpu == cpu) {\n"
                "\t\t\tfor (level = 0; level <= cpufreq_cdev->max_level; level++) {\n"
                "\t\t\t\tint target_freq = cpufreq_cdev->freq_table[level].frequency;\n"
                "\t\t\t\tif (max_freq >= target_freq) {\n"
                "\t\t\t\t\tcdev = cpufreq_cdev->cdev;\n"
                "\t\t\t\t\tif (cdev)\n"
                "\t\t\t\t\t\tcdev->ops->set_cur_state(cdev, level);\n"
                "\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}",
                "\tmutex_lock(&cooling_list_lock);\n"
                "\tlist_for_each_entry(cpufreq_cdev, &cpufreq_cdev_list, node) {\n"
                "\t\tcdev = cpufreq_cdev->cdev;\n"
                "\t\tif (!cdev ||\n"
                "\t\t    sscanf(cdev->type, \"thermal-cpufreq-%u\", &cdev_cpu) != 1)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (cdev_cpu == cpu) {\n"
                "\t\t\tfor (level = 0; level <= cpufreq_cdev->max_level; level++) {\n"
                "\t\t\t\tunsigned int target_freq = cpufreq_cdev->freq_table[level].frequency;\n"
                "\n"
                "\t\t\t\tif (max_freq >= target_freq) {\n"
                "\t\t\t\t\tif (cdev->ops && cdev->ops->set_cur_state)\n"
                "\t\t\t\t\t\tcdev->ops->set_cur_state(cdev, level);\n"
                "\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&cooling_list_lock);",
            ),
            (
                "\t\tunsigned long freq = freq_table[i].frequency * 1000;\n",
                "\t\tunsigned long freq = (unsigned long)freq_table[i].frequency * 1000UL;\n",
            ),
            (
                "\tret = freq_qos_update_request(&cpufreq_cdev->qos_req,\n"
                "\t\t\tcpufreq_cdev->freq_table[state].frequency);\n"
                "\tif (ret > 0)\n"
                "\t\tcpufreq_cdev->cpufreq_state = state;\n"
                "\n"
                "\treturn ret;",
                "\tret = freq_qos_update_request(&cpufreq_cdev->qos_req,\n"
                "\t\t\tcpufreq_cdev->freq_table[state].frequency);\n"
                "\tif (ret >= 0) {\n"
                "\t\tcpufreq_cdev->cpufreq_state = state;\n"
                "\t\tret = 0;\n"
                "\t}\n"
                "\n"
                "\treturn ret;",
            ),
            (
                "\tdev = get_cpu_device(policy->cpu);\n"
                "\tif (unlikely(!dev)) {\n"
                "\t\tpr_warn(\"No cpu device for cpu %d\\n\", policy->cpu);\n"
                "\t\treturn ERR_PTR(-ENODEV);\n"
                "\t}\n"
                "\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(policy)) {\n"
                "\t\tpr_err(\"%s: cpufreq policy isn't valid: %p\\n\", __func__, policy);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}",
                "\tif (IS_ERR_OR_NULL(policy)) {\n"
                "\t\tpr_err(\"%s: cpufreq policy isn't valid: %pK\\n\", __func__, policy);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n"
                "\n"
                "\tdev = get_cpu_device(policy->cpu);\n"
                "\tif (unlikely(!dev)) {\n"
                "\t\tpr_warn(\"No cpu device for cpu %d\\n\", policy->cpu);\n"
                "\t\treturn ERR_PTR(-ENODEV);\n"
                "\t}",
            ),
            (
                "\tret = ida_simple_get(&cpufreq_ida, 0, 0, GFP_KERNEL);\n"
                "\tif (ret < 0) {\n"
                "\t\tcdev = ERR_PTR(ret);\n"
                "\t\tgoto free_table;\n"
                "\t}\n"
                "\tcpufreq_cdev->id = policy->cpu;\n"
                "\n"
                "\tsnprintf(dev_name, sizeof(dev_name), \"thermal-cpufreq-%d\",\n"
                "\t\t cpufreq_cdev->id);",
                "\tret = ida_simple_get(&cpufreq_ida, 0, 0, GFP_KERNEL);\n"
                "\tif (ret < 0) {\n"
                "\t\tcdev = ERR_PTR(ret);\n"
                "\t\tgoto free_table;\n"
                "\t}\n"
                "\tcpufreq_cdev->ida_id = ret;\n"
                "\tcpufreq_cdev->id = policy->cpu;\n"
                "\n"
                "\tscnprintf(dev_name, sizeof(dev_name), \"thermal-cpufreq-%d\",\n"
                "\t\t cpufreq_cdev->id);",
            ),
            (
                "remove_ida:\n"
                "\tida_simple_remove(&cpufreq_ida, cpufreq_cdev->id);",
                "remove_ida:\n"
                "\tida_simple_remove(&cpufreq_ida, cpufreq_cdev->ida_id);",
            ),
            (
                "\tthermal_cooling_device_unregister(cdev);\n"
                "\tfreq_qos_remove_request(&cpufreq_cdev->qos_req);\n"
                "\tida_simple_remove(&cpufreq_ida, cpufreq_cdev->id);",
                "\tthermal_cooling_device_unregister(cdev);\n"
                "\tfreq_qos_remove_request(&cpufreq_cdev->qos_req);\n"
                "\tida_simple_remove(&cpufreq_ida, cpufreq_cdev->ida_id);",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/thermal/devfreq_cooling.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/devfreq_cooling.c",
        "/* COS17_R12_W2_DEVFREQ_COOLING_FIX */",
        "devfreq_cooling: guard div0/overflow, num_opps<=0, separate power ops",
        [
            (
                "#include <linux/idr.h>\n",
                "#include <linux/idr.h> /* COS17_R12_W2_DEVFREQ_COOLING_FIX */\n"
                "#include <linux/math64.h>\n",
            ),
            (
                "\t\tdyn_power = dfc->power_table[state];\n"
                "\n"
                "\t\t/* Scale dynamic power for utilization */\n"
                "\t\tdyn_power *= status->busy_time;\n"
                "\t\tdyn_power /= status->total_time;",
                "\t\tdyn_power = dfc->power_table[state];\n"
                "\n"
                "\t\t/* Scale dynamic power for utilization */\n"
                "\t\tif (status->total_time)\n"
                "\t\t\tdyn_power = (u32)min_t(u64,\n"
                "\t\t\t\tdiv64_u64((u64)dyn_power * status->busy_time,\n"
                "\t\t\t\t\t  status->total_time),\n"
                "\t\t\t\tU32_MAX);\n"
                "\t\telse\n"
                "\t\t\tdyn_power = 0;",
            ),
            (
                "\tif (dfc->power_ops->get_real_power) {\n"
                "\t\t/* Scale for resource utilization */\n"
                "\t\test_power = power * dfc->res_util;\n"
                "\t\test_power /= SCALE_ERROR_MITIGATION;\n"
                "\t} else {\n"
                "\t\tstatic_power = get_static_power(dfc, freq);\n"
                "\n"
                "\t\tdyn_power = power - static_power;\n"
                "\t\tdyn_power = dyn_power > 0 ? dyn_power : 0;\n"
                "\n"
                "\t\t/* Scale dynamic power for utilization */\n"
                "\t\tbusy_time = status->busy_time ?: 1;\n"
                "\t\test_power = (dyn_power * status->total_time) / busy_time;\n"
                "\t}",
                "\tif (dfc->power_ops->get_real_power) {\n"
                "\t\t/* Scale for resource utilization */\n"
                "\t\test_power = (s32)min_t(u64,\n"
                "\t\t\tdiv_u64((u64)power * dfc->res_util,\n"
                "\t\t\t\tSCALE_ERROR_MITIGATION),\n"
                "\t\t\tINT_MAX);\n"
                "\t} else {\n"
                "\t\tstatic_power = get_static_power(dfc, freq);\n"
                "\n"
                "\t\tdyn_power = (power > static_power) ?\n"
                "\t\t\t(s32)min_t(u32, power - static_power, INT_MAX) : 0;\n"
                "\n"
                "\t\t/* Scale dynamic power for utilization */\n"
                "\t\tbusy_time = status->busy_time ?: 1;\n"
                "\t\test_power = (s32)min_t(u64,\n"
                "\t\t\tdiv64_u64((u64)dyn_power * status->total_time,\n"
                "\t\t\t\t  busy_time),\n"
                "\t\t\tINT_MAX);\n"
                "\t}",
            ),
            (
                "static struct thermal_cooling_device_ops devfreq_cooling_ops = {\n"
                "\t.get_max_state = devfreq_cooling_get_max_state,\n"
                "\t.get_cur_state = devfreq_cooling_get_cur_state,\n"
                "\t.set_cur_state = devfreq_cooling_set_cur_state,\n"
                "};",
                "static struct thermal_cooling_device_ops devfreq_cooling_ops = {\n"
                "\t.get_max_state = devfreq_cooling_get_max_state,\n"
                "\t.get_cur_state = devfreq_cooling_get_cur_state,\n"
                "\t.set_cur_state = devfreq_cooling_set_cur_state,\n"
                "};\n"
                "\n"
                "static struct thermal_cooling_device_ops devfreq_power_cooling_ops = {\n"
                "\t.get_max_state = devfreq_cooling_get_max_state,\n"
                "\t.get_cur_state = devfreq_cooling_get_cur_state,\n"
                "\t.set_cur_state = devfreq_cooling_set_cur_state,\n"
                "\t.get_requested_power = devfreq_cooling_get_requested_power,\n"
                "\t.state2power = devfreq_cooling_state2power,\n"
                "\t.power2state = devfreq_cooling_power2state,\n"
                "};",
            ),
            (
                "\tnum_opps = dev_pm_opp_get_opp_count(dev);\n"
                "\n"
                "\tif (dfc->power_ops) {",
                "\tnum_opps = dev_pm_opp_get_opp_count(dev);\n"
                "\tif (num_opps <= 0)\n"
                "\t\treturn num_opps ? num_opps : -ENODEV;\n"
                "\n"
                "\tif (dfc->power_ops) {",
            ),
            (
                "\tchar dev_name[THERMAL_NAME_LENGTH];\n"
                "\tint err;\n"
                "\n"
                "\tdfc = kzalloc(sizeof(*dfc), GFP_KERNEL);\n"
                "\tif (!dfc)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tdfc->devfreq = df;\n"
                "\n"
                "\tif (dfc_power) {\n"
                "\t\tdfc->power_ops = dfc_power;\n"
                "\n"
                "\t\tdevfreq_cooling_ops.get_requested_power =\n"
                "\t\t\tdevfreq_cooling_get_requested_power;\n"
                "\t\tdevfreq_cooling_ops.state2power = devfreq_cooling_state2power;\n"
                "\t\tdevfreq_cooling_ops.power2state = devfreq_cooling_power2state;\n"
                "\t}\n"
                "\n"
                "\terr = devfreq_cooling_gen_tables(dfc);\n"
                "\tif (err)\n"
                "\t\tgoto free_dfc;\n"
                "\n"
                "\terr = ida_simple_get(&devfreq_ida, 0, 0, GFP_KERNEL);\n"
                "\tif (err < 0)\n"
                "\t\tgoto free_tables;\n"
                "\tdfc->id = err;\n"
                "\n"
                "\tsnprintf(dev_name, sizeof(dev_name), \"thermal-devfreq-%d\", dfc->id);\n"
                "\n"
                "\tcdev = thermal_of_cooling_device_register(np, dev_name, dfc,\n"
                "\t\t\t\t\t\t  &devfreq_cooling_ops);",
                "\tchar dev_name[THERMAL_NAME_LENGTH];\n"
                "\tstruct thermal_cooling_device_ops *cooling_ops;\n"
                "\tint err;\n"
                "\n"
                "\tif (!df || !df->dev.parent)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tdfc = kzalloc(sizeof(*dfc), GFP_KERNEL);\n"
                "\tif (!dfc)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tdfc->devfreq = df;\n"
                "\n"
                "\tif (dfc_power) {\n"
                "\t\tdfc->power_ops = dfc_power;\n"
                "\t\tcooling_ops = &devfreq_power_cooling_ops;\n"
                "\t} else {\n"
                "\t\tcooling_ops = &devfreq_cooling_ops;\n"
                "\t}\n"
                "\n"
                "\terr = devfreq_cooling_gen_tables(dfc);\n"
                "\tif (err)\n"
                "\t\tgoto free_dfc;\n"
                "\n"
                "\terr = ida_simple_get(&devfreq_ida, 0, 0, GFP_KERNEL);\n"
                "\tif (err < 0)\n"
                "\t\tgoto free_tables;\n"
                "\tdfc->id = err;\n"
                "\n"
                "\tscnprintf(dev_name, sizeof(dev_name), \"thermal-devfreq-%d\", dfc->id);\n"
                "\n"
                "\tcdev = thermal_of_cooling_device_register(np, dev_name, dfc,\n"
                "\t\t\t\t\t\t  cooling_ops);",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/thermal/mi_thermal_interface.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/mi_thermal_interface.c",
        "/* COS17_R12_W2_MI_THERMAL_IF_FIX */",
        "mi_thermal_interface: track notifier registration, NULL guard on exit",
        [
            (
                "\tstruct notifier_block psy_nb;\n"
                "\tint usb_online;\n",
                "\tstruct notifier_block psy_nb; /* COS17_R12_W2_MI_THERMAL_IF_FIX */\n"
                "\tbool psy_registered;\n"
                "\tbool disp_registered;\n"
                "\tint usb_online;\n",
            ),
            (
                "\treturn snprintf(buf, PAGE_SIZE, \"%d\\n\", sm.screen_state);",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", READ_ONCE(sm.screen_state));",
            ),
            (
                "\treturn snprintf(buf, PAGE_SIZE, \"%d\\n\", mi_thermal_dev.usb_online);",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", READ_ONCE(mi_thermal_dev.usb_online));",
            ),
            (
                "\tswitch (blank) {\n"
                "\tcase MI_DISP_DPMS_ON:\n"
                "\t\tsm.screen_state = 1;\n"
                "\t\tbreak;\n"
                "\tcase MI_DISP_DPMS_LP1:\n"
                "\tcase MI_DISP_DPMS_LP2:\n"
                "\tcase MI_DISP_DPMS_POWERDOWN:\n"
                "\t\tsm.screen_state = 0;\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tbreak;\n"
                "\t}",
                "\tswitch (blank) {\n"
                "\tcase MI_DISP_DPMS_ON:\n"
                "\t\tWRITE_ONCE(sm.screen_state, 1);\n"
                "\t\tbreak;\n"
                "\tcase MI_DISP_DPMS_LP1:\n"
                "\tcase MI_DISP_DPMS_LP2:\n"
                "\tcase MI_DISP_DPMS_POWERDOWN:\n"
                "\t\tWRITE_ONCE(sm.screen_state, 0);\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tbreak;\n"
                "\t}",
            ),
            (
                "\tmi_thermal_dev.usb_online = ret.intval;",
                "\tWRITE_ONCE(mi_thermal_dev.usb_online, ret.intval);",
            ),
            (
                "static void destroy_thermal_message_node(void)\n"
                "{\n"
                "\tsysfs_remove_group(&mi_thermal_dev.dev->kobj, &mi_thermal_dev.attrs);\n"
                "\tmi_thermal_dev.class = NULL;\n"
                "\tmi_thermal_dev.dev = NULL;\n"
                "\tmi_thermal_dev.attrs.attrs = NULL;\n"
                "}",
                "static void destroy_thermal_message_node(void)\n"
                "{\n"
                "\tif (mi_thermal_dev.dev)\n"
                "\t\tsysfs_remove_group(&mi_thermal_dev.dev->kobj, &mi_thermal_dev.attrs);\n"
                "\tmi_thermal_dev.class = NULL;\n"
                "\tmi_thermal_dev.dev = NULL;\n"
                "\tmi_thermal_dev.attrs.attrs = NULL;\n"
                "}",
            ),
            (
                "\tif (mi_disp_register_client(&sm.thermal_notifier) < 0) {\n"
                "\t\tpr_warn(\"Thermal: register screen state callback failed\\n\");\n"
                "\t}\n"
                "\tmi_thermal_dev.psy_nb.notifier_call = usb_online_callback;\n"
                "\tret = power_supply_reg_notifier(&mi_thermal_dev.psy_nb);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"usb online notifier registration error. defer. err:%d\\n\",\n"
                "\t\t\tret);\n"
                "\t\tret = -EPROBE_DEFER;\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void __exit mi_thermal_interface_exit(void)\n"
                "{\n"
                "\tmi_disp_unregister_client(&sm.thermal_notifier);\n"
                "\tdestroy_thermal_message_node();\n"
                "}",
                "\tif (mi_disp_register_client(&sm.thermal_notifier) < 0)\n"
                "\t\tpr_warn(\"Thermal: register screen state callback failed\\n\");\n"
                "\telse\n"
                "\t\tmi_thermal_dev.disp_registered = true;\n"
                "\tmi_thermal_dev.psy_nb.notifier_call = usb_online_callback;\n"
                "\tret = power_supply_reg_notifier(&mi_thermal_dev.psy_nb);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"usb online notifier registration error. defer. err:%d\\n\",\n"
                "\t\t\tret);\n"
                "\t} else {\n"
                "\t\tmi_thermal_dev.psy_registered = true;\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void __exit mi_thermal_interface_exit(void)\n"
                "{\n"
                "\tif (mi_thermal_dev.psy_registered) {\n"
                "\t\tpower_supply_unreg_notifier(&mi_thermal_dev.psy_nb);\n"
                "\t\tmi_thermal_dev.psy_registered = false;\n"
                "\t}\n"
                "\tif (mi_thermal_dev.disp_registered) {\n"
                "\t\tmi_disp_unregister_client(&sm.thermal_notifier);\n"
                "\t\tmi_thermal_dev.disp_registered = false;\n"
                "\t}\n"
                "\tdestroy_thermal_message_node();\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 3b. drivers/thermal/tsens.h
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/tsens.h",
        "/* COS17_R12_W2_TSENS_H_FIX */",
        "tsens.h: declare tsens_device_list_lock spinlock",
        [
            (
                "extern struct list_head tsens_device_list;\n",
                "extern struct list_head tsens_device_list; /* COS17_R12_W2_TSENS_H_FIX */\n"
                "extern spinlock_t tsens_device_list_lock;\n",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/thermal/msm-tsens.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/msm-tsens.c",
        "/* COS17_R12_W2_MSM_TSENS_FIX */",
        "msm-tsens: guard governor/trips/tzd NULL/ERR, serialize list & devm wq teardown",
        [
            (
                "LIST_HEAD(tsens_device_list);\n",
                "LIST_HEAD(tsens_device_list);\n"
                "DEFINE_SPINLOCK(tsens_device_list_lock);\n"
                "\n"
                "static void tsens_wq_destroy(void *data)\n"
                "{\n"
                "\tstruct tsens_device *tmdev = data;\n"
                "\tstruct workqueue_struct *wq;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&tsens_device_list_lock, flags);\n"
                "\twq = tmdev->tsens_reinit_work;\n"
                "\ttmdev->tsens_reinit_work = NULL;\n"
                "\tspin_unlock_irqrestore(&tsens_device_list_lock, flags);\n"
                "\tcancel_work_sync(&tmdev->therm_fwk_notify);\n"
                "\tif (wq)\n"
                "\t\tdestroy_workqueue(wq);\n"
                "}\n",
            ),
            (
                "\tif (strnstr(tz->type, \"mdmss\", sizeof(tz->type)) ||\n"
                "\t\t!strnstr(tz->governor->name, \"step_wise\",\n"
                "\t\t\t\tsizeof(tz->governor->name)))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!tz->ops->set_trip_temp) {\n"
                "\t\tdev_err(tmdev->dev, \"%s: No set_trip_temp ops support for %s\\n\",\n"
                "\t\t\t__func__, tz->type);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tnum_trips = of_thermal_get_ntrips(tz);\n"
                "\ttrips = of_thermal_get_trip_points(tz);\n"
                "\tfor (i = 0; i < num_trips; i++)\n"
                "\t\ttsens_thermal_zone_trip_update(tmdev, tz, &trips[i], i);",
                "\tif (!tz->governor || !tz->ops || /* COS17_R12_W2_MSM_TSENS_FIX */\n"
                "\t    strnstr(tz->type, \"mdmss\", sizeof(tz->type)) ||\n"
                "\t    !strnstr(tz->governor->name, \"step_wise\",\n"
                "\t\t     sizeof(tz->governor->name)))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!tz->ops->set_trip_temp) {\n"
                "\t\tdev_err(tmdev->dev, \"%s: No set_trip_temp ops support for %s\\n\",\n"
                "\t\t\t__func__, tz->type);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tnum_trips = of_thermal_get_ntrips(tz);\n"
                "\ttrips = of_thermal_get_trip_points(tz);\n"
                "\tif (num_trips <= 0 || !trips)\n"
                "\t\treturn 0;\n"
                "\tfor (i = 0; i < num_trips; i++)\n"
                "\t\ttsens_thermal_zone_trip_update(tmdev, tz, &trips[i], i);",
            ),
            (
                "static int tsens_tm_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "static int tsens_tm_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct tsens_device *tmdev = platform_get_drvdata(pdev);\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (tmdev) {\n"
                "\t\tspin_lock_irqsave(&tsens_device_list_lock, flags);\n"
                "\t\tlist_del_init(&tmdev->list);\n"
                "\t\tspin_unlock_irqrestore(&tsens_device_list_lock, flags);\n"
                "\t}\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "\tfor (i = 0; i < TSENS_MAX_SENSORS; i++) {\n"
                "\t\tif (tmdev->ops->sensor_en(tmdev, i)) {\n"
                "\t\t\trc = tsens_get_temp(&tmdev->sensor[i], &temp);\n"
                "\t\t\tif (rc) {\n"
                "\t\t\t\tpr_err(\"%s: Error:%d reading temp sensor:%d\\n\",\n"
                "\t\t\t\t\t__func__, rc, i);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\t\t\tTSENS_DBG(tmdev, \"Calling trip_temp for sensor %d\\n\",\n"
                "\t\t\t\t\ti);\n"
                "\t\t\tof_thermal_handle_trip(tmdev->dev, tmdev->sensor[i].tzd);\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (tmdev->zeroc_sensor_id != MIN_TEMP_DEF_OFFSET) {\n"
                "\t\trc = tsens_get_zeroc_status(&tmdev->zeroc, &temp);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"%s: Error:%d reading temp sensor:%d\\n\",\n"
                "\t\t\t\t   __func__, rc, i);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tTSENS_DBG(tmdev, \"Calling trip_temp for sensor %d\\n\", i);\n"
                "\t\tof_thermal_handle_trip(tmdev->dev, tmdev->zeroc.tzd);\n"
                "\t}",
                "\tfor (i = 0; i < TSENS_MAX_SENSORS; i++) {\n"
                "\t\tif (tmdev->ops->sensor_en(tmdev, i) &&\n"
                "\t\t    !IS_ERR_OR_NULL(tmdev->sensor[i].tzd)) {\n"
                "\t\t\trc = tsens_get_temp(&tmdev->sensor[i], &temp);\n"
                "\t\t\tif (rc) {\n"
                "\t\t\t\tpr_err(\"%s: Error:%d reading temp sensor:%d\\n\",\n"
                "\t\t\t\t\t__func__, rc, i);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\t\t\tTSENS_DBG(tmdev, \"Calling trip_temp for sensor %d\\n\",\n"
                "\t\t\t\t\ti);\n"
                "\t\t\tof_thermal_handle_trip(tmdev->dev, tmdev->sensor[i].tzd);\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (tmdev->zeroc_sensor_id != MIN_TEMP_DEF_OFFSET &&\n"
                "\t    !IS_ERR_OR_NULL(tmdev->zeroc.tzd)) {\n"
                "\t\trc = tsens_get_zeroc_status(&tmdev->zeroc, &temp);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"%s: Error:%d reading temp sensor:%u\\n\",\n"
                "\t\t\t\t   __func__, rc, tmdev->zeroc_sensor_id);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tTSENS_DBG(tmdev, \"Calling trip_temp for sensor %u\\n\",\n"
                "\t\t\t  tmdev->zeroc_sensor_id);\n"
                "\t\tof_thermal_handle_trip(tmdev->dev, tmdev->zeroc.tzd);\n"
                "\t}",
            ),
            (
                "\tsnprintf(tsens_name, sizeof(tsens_name), \"tsens_wq_%pa\",\n"
                "\t\t&tmdev->phys_addr_tm);\n"
                "\n"
                "\ttmdev->tsens_reinit_work = alloc_workqueue(tsens_name,\n"
                "\t\tWQ_HIGHPRI, 0);\n"
                "\tif (!tmdev->tsens_reinit_work) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tINIT_WORK(&tmdev->therm_fwk_notify, tsens_therm_fwk_notify);\n"
                "\trc = tsens_thermal_zone_register(tmdev);\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"Error registering the thermal zone\\n\");\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = tsens_register_interrupts(tmdev);\n"
                "\tif (rc < 0) {\n"
                "\t\tpr_err(\"TSENS interrupt register failed:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tsnprintf(tsens_name, sizeof(tsens_name), \"tsens_%pa_0\",\n"
                "\t\t\t\t\t&tmdev->phys_addr_tm);\n"
                "\n"
                "\ttmdev->ipc_log0 = ipc_log_context_create(IPC_LOGPAGES,\n"
                "\t\t\t\t\t\t\ttsens_name, 0);\n"
                "\tif (!tmdev->ipc_log0)\n"
                "\t\tpr_err(\"%s : unable to create IPC Logging 0 for tsens %pa\\n\",\n"
                "\t\t\t\t\t__func__, &tmdev->phys_addr_tm);\n"
                "\n"
                "\tsnprintf(tsens_name, sizeof(tsens_name), \"tsens_%pa_1\",\n"
                "\t\t\t\t\t&tmdev->phys_addr_tm);\n"
                "\n"
                "\ttmdev->ipc_log1 = ipc_log_context_create(IPC_LOGPAGES,\n"
                "\t\t\t\t\t\t\ttsens_name, 0);\n"
                "\tif (!tmdev->ipc_log1)\n"
                "\t\tpr_err(\"%s : unable to create IPC Logging 1 for tsens %pa\\n\",\n"
                "\t\t\t\t\t__func__, &tmdev->phys_addr_tm);\n"
                "\n"
                "\tsnprintf(tsens_name, sizeof(tsens_name), \"tsens_%pa_2\",\n"
                "\t\t\t\t\t&tmdev->phys_addr_tm);\n",
                "\tscnprintf(tsens_name, sizeof(tsens_name), \"tsens_wq_%pa\",\n"
                "\t\t&tmdev->phys_addr_tm);\n"
                "\n"
                "\ttmdev->tsens_reinit_work = alloc_workqueue(tsens_name,\n"
                "\t\tWQ_HIGHPRI, 0);\n"
                "\tif (!tmdev->tsens_reinit_work) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tINIT_WORK(&tmdev->therm_fwk_notify, tsens_therm_fwk_notify);\n"
                "\trc = devm_add_action_or_reset(&pdev->dev, tsens_wq_destroy, tmdev);\n"
                "\tif (rc)\n"
                "\t\treturn rc;\n"
                "\trc = tsens_thermal_zone_register(tmdev);\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"Error registering the thermal zone\\n\");\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = tsens_register_interrupts(tmdev);\n"
                "\tif (rc < 0) {\n"
                "\t\tpr_err(\"TSENS interrupt register failed:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tscnprintf(tsens_name, sizeof(tsens_name), \"tsens_%pa_0\",\n"
                "\t\t\t\t\t&tmdev->phys_addr_tm);\n"
                "\n"
                "\ttmdev->ipc_log0 = ipc_log_context_create(IPC_LOGPAGES,\n"
                "\t\t\t\t\t\t\ttsens_name, 0);\n"
                "\tif (!tmdev->ipc_log0)\n"
                "\t\tpr_err(\"%s : unable to create IPC Logging 0 for tsens %pa\\n\",\n"
                "\t\t\t\t\t__func__, &tmdev->phys_addr_tm);\n"
                "\n"
                "\tscnprintf(tsens_name, sizeof(tsens_name), \"tsens_%pa_1\",\n"
                "\t\t\t\t\t&tmdev->phys_addr_tm);\n"
                "\n"
                "\ttmdev->ipc_log1 = ipc_log_context_create(IPC_LOGPAGES,\n"
                "\t\t\t\t\t\t\ttsens_name, 0);\n"
                "\tif (!tmdev->ipc_log1)\n"
                "\t\tpr_err(\"%s : unable to create IPC Logging 1 for tsens %pa\\n\",\n"
                "\t\t\t\t\t__func__, &tmdev->phys_addr_tm);\n"
                "\n"
                "\tscnprintf(tsens_name, sizeof(tsens_name), \"tsens_%pa_2\",\n"
                "\t\t\t\t\t&tmdev->phys_addr_tm);\n",
            ),
            (
                "\tlist_add_tail(&tmdev->list, &tsens_device_list);\n",
                "\t{\n"
                "\t\tunsigned long flags;\n"
                "\n"
                "\t\tspin_lock_irqsave(&tsens_device_list_lock, flags);\n"
                "\t\tlist_add_tail(&tmdev->list, &tsens_device_list);\n"
                "\t\tspin_unlock_irqrestore(&tsens_device_list_lock, flags);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/thermal/of-thermal.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/of-thermal.c",
        "/* COS17_R12_W2_OF_THERMAL_FIX */",
        "of-thermal: propagate get_temp err, fix krealloc/bitmap/ERR_PTR/UAF",
        [
            (
                "\tfor (idx = 0; idx < data->num_sensor; idx++) {\n"
                "\t\tint temp_read = 0;\n"
                "\n"
                "\t\tif (!data->senps[idx] ||\n"
                "\t\t\t!data->senps[idx]->ops->get_temp)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\tdata->senps[idx]->ops->get_temp(data->senps[idx]->sensor_data,\n"
                "\t\t\t\t\t\t&temp_read);",
                "\tif (!data || data->num_sensor <= 0 || !data->senps) /* COS17_R12_W2_OF_THERMAL_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (idx = 0; idx < data->num_sensor; idx++) {\n"
                "\t\tint temp_read = 0;\n"
                "\t\tint ret;\n"
                "\n"
                "\t\tif (!data->senps[idx] || !data->senps[idx]->ops ||\n"
                "\t\t    !data->senps[idx]->ops->get_temp)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\tret = data->senps[idx]->ops->get_temp(\n"
                "\t\t\tdata->senps[idx]->sensor_data, &temp_read);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;",
            ),
            (
                "\tif (!data->senps[0] || !data->senps[0]->ops->set_trips)\n"
                "\t\treturn -EINVAL;",
                "\tif (!data || data->num_sensor <= 0 || !data->senps ||\n"
                "\t    !data->senps[0] || !data->senps[0]->ops ||\n"
                "\t    !data->senps[0]->ops->set_trips)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (!data->senps[0] || !data->senps[0]->ops->set_emul_temp)\n"
                "\t\treturn -EINVAL;",
                "\tif (!data || data->num_sensor <= 0 || !data->senps ||\n"
                "\t    !data->senps[0] || !data->senps[0]->ops ||\n"
                "\t    !data->senps[0]->ops->set_emul_temp)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (!data->senps[0] || !data->senps[0]->ops->get_trend)\n"
                "\t\treturn -EINVAL;",
                "\tif (!data || data->num_sensor <= 0 || !data->senps ||\n"
                "\t    !data->senps[0] || !data->senps[0]->ops ||\n"
                "\t    !data->senps[0]->ops->get_trend)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (data->num_sensor == 1 && data->senps[0] &&\n"
                "\t\t\tdata->senps[0]->ops->set_trip_temp) {",
                "\tif (data->num_sensor == 1 && data->senps && data->senps[0] &&\n"
                "\t\t\tdata->senps[0]->ops && data->senps[0]->ops->set_trip_temp) {",
            ),
            (
                "\tfor (idx = 0; idx < senps->tz_cnt; idx++) {\n"
                "\t\tdata = senps->tz_list[idx];\n"
                "\t\tzone = data->tzd;\n"
                "\t\tif (data->mode == THERMAL_DEVICE_DISABLED\n"
                "\t\t\t|| data->num_sensor > 1)\n"
                "\t\t\tcontinue;\n"
                "\t\tfor (trip = 0; trip < data->ntrips; trip++) {\n"
                "\t\t\tof_thermal_get_trip_type(zone, trip, &type);",
                "\tif (!senps || !senps->tz_list)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (idx = 0; idx < senps->tz_cnt; idx++) {\n"
                "\t\tdata = senps->tz_list[idx];\n"
                "\t\tif (!data || !data->tzd)\n"
                "\t\t\tcontinue;\n"
                "\t\tzone = data->tzd;\n"
                "\t\tif (data->mode == THERMAL_DEVICE_DISABLED\n"
                "\t\t\t|| data->num_sensor > 1)\n"
                "\t\t\tcontinue;\n"
                "\t\tfor (trip = 0; trip < data->ntrips; trip++) {\n"
                "\t\t\tif (of_thermal_get_trip_type(zone, trip, &type))\n"
                "\t\t\t\tcontinue;",
            ),
            (
                "\tfor (idx = 0; idx < tz->num_sensor; idx++) {\n"
                "\t\tif (tz->senps[idx]->dev == dev)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\tif (idx >= tz->num_sensor) {\n"
                "\t\tdev_err(dev, \"No device pointer match with the zone:%s\\n\",\n"
                "\t\t\t\ttz->tzd->type);\n"
                "\t\tidx = -ENODEV;\n"
                "\t}",
                "\tfor (idx = 0; idx < tz->num_sensor; idx++) {\n"
                "\t\tif (tz->senps && tz->senps[idx] && tz->senps[idx]->dev == dev)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\tif (idx >= tz->num_sensor) {\n"
                "\t\tdev_err(dev, \"No device pointer match with the zone:%s\\n\",\n"
                "\t\t\t\ttz->tzd ? tz->tzd->type : \"unknown\");\n"
                "\t\tidx = -ENODEV;\n"
                "\t}",
            ),
            (
                "int of_thermal_aggregate_trip(struct device *dev,\n"
                "\t\t\t\tstruct thermal_zone_device *tzd,\n"
                "\t\t\t\tenum thermal_trip_type type,\n"
                "\t\t\t\tint *low, int *high)\n"
                "{\n"
                "\tstruct __thermal_zone *tz = tzd->devdata;\n"
                "\tint idx = 0;",
                "int of_thermal_aggregate_trip(struct device *dev,\n"
                "\t\t\t\tstruct thermal_zone_device *tzd,\n"
                "\t\t\t\tenum thermal_trip_type type,\n"
                "\t\t\t\tint *low, int *high)\n"
                "{\n"
                "\tstruct __thermal_zone *tz;\n"
                "\tint idx = 0;\n"
                "\n"
                "\tif (!dev || !tzd || !tzd->devdata || !low || !high)\n"
                "\t\treturn -EINVAL;\n"
                "\ttz = tzd->devdata;",
            ),
            (
                "static void handle_thermal_trip(struct device *dev,\n"
                "\t\tstruct thermal_zone_device *tzd,\n"
                "\t\tbool temp_valid, int trip_temp)\n"
                "{\n"
                "\tstruct thermal_zone_device *zone;\n"
                "\tstruct __thermal_zone *data = tzd->devdata;\n"
                "\tint idx = 0;\n"
                "\tstruct __sensor_param *sens_param = NULL;\n"
                "\tbool notify = false;\n"
                "\tunsigned long tz_status_mask = 0;\n"
                "\n"
                "\tidx = find_sensor_index(dev, data);\n"
                "\tif (idx < 0)\n"
                "\t\treturn;\n"
                "\tsens_param = data->senps[idx];\n"
                "\n"
                "\tfor (idx = 0; idx < sens_param->tz_cnt; idx++) {\n"
                "\t\tdata = sens_param->tz_list[idx];\n"
                "\t\tzone = data->tzd;\n"
                "\t\tif (data->mode == THERMAL_DEVICE_DISABLED ||\n"
                "\t\t\tdata->num_sensor > 1)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (!temp_valid) {\n"
                "\t\t\tthermal_zone_device_update(zone,\n"
                "\t\t\t\tTHERMAL_EVENT_UNSPECIFIED);\n"
                "\t\t} else {\n"
                "\t\t\tset_bit(idx, &tz_status_mask);\n"
                "\t\t\tif (!of_thermal_is_trips_triggered(zone, trip_temp))\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tnotify = true;\n"
                "\t\t\tthermal_zone_device_update_temp(zone,\n"
                "\t\t\t\tTHERMAL_EVENT_UNSPECIFIED, trip_temp);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * It is better to notify at least one thermal zone if trip is violated\n"
                "\t * for none.\n"
                "\t */\n"
                "\tif (temp_valid && !notify) {\n"
                "\t\tidx = find_first_bit(&tz_status_mask, sens_param->tz_cnt);\n"
                "\t\tif (idx < sens_param->tz_cnt) {\n"
                "\t\t\tdata = sens_param->tz_list[idx];\n"
                "\t\t\tzone = data->tzd;\n"
                "\t\t\tthermal_zone_device_update_temp(zone,\n"
                "\t\t\t\tTHERMAL_EVENT_UNSPECIFIED, trip_temp);\n"
                "\t\t}\n"
                "\t}\n"
                "}",
                "static void handle_thermal_trip(struct device *dev,\n"
                "\t\tstruct thermal_zone_device *tzd,\n"
                "\t\tbool temp_valid, int trip_temp)\n"
                "{\n"
                "\tstruct thermal_zone_device *zone;\n"
                "\tstruct __thermal_zone *data;\n"
                "\tint idx = 0;\n"
                "\tstruct __sensor_param *sens_param = NULL;\n"
                "\tbool notify = false;\n"
                "\tunsigned long tz_status_mask = 0;\n"
                "\tunsigned int mask_limit;\n"
                "\n"
                "\tif (!dev || !tzd || !tzd->devdata)\n"
                "\t\treturn;\n"
                "\tdata = tzd->devdata;\n"
                "\tidx = find_sensor_index(dev, data);\n"
                "\tif (idx < 0)\n"
                "\t\treturn;\n"
                "\tsens_param = data->senps[idx];\n"
                "\tif (!sens_param || !sens_param->tz_list)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (idx = 0; idx < sens_param->tz_cnt; idx++) {\n"
                "\t\tdata = sens_param->tz_list[idx];\n"
                "\t\tif (!data || !data->tzd)\n"
                "\t\t\tcontinue;\n"
                "\t\tzone = data->tzd;\n"
                "\t\tif (data->mode == THERMAL_DEVICE_DISABLED ||\n"
                "\t\t\tdata->num_sensor > 1)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (!temp_valid) {\n"
                "\t\t\tthermal_zone_device_update(zone,\n"
                "\t\t\t\tTHERMAL_EVENT_UNSPECIFIED);\n"
                "\t\t} else {\n"
                "\t\t\tif (idx < BITS_PER_LONG)\n"
                "\t\t\t\tset_bit(idx, &tz_status_mask);\n"
                "\t\t\tif (!of_thermal_is_trips_triggered(zone, trip_temp))\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tnotify = true;\n"
                "\t\t\tthermal_zone_device_update_temp(zone,\n"
                "\t\t\t\tTHERMAL_EVENT_UNSPECIFIED, trip_temp);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * It is better to notify at least one thermal zone if trip is violated\n"
                "\t * for none.\n"
                "\t */\n"
                "\tif (temp_valid && !notify) {\n"
                "\t\tmask_limit = min_t(unsigned int, sens_param->tz_cnt, BITS_PER_LONG);\n"
                "\t\tidx = find_first_bit(&tz_status_mask, mask_limit);\n"
                "\t\tif (idx < mask_limit && sens_param->tz_list[idx] &&\n"
                "\t\t    sens_param->tz_list[idx]->tzd) {\n"
                "\t\t\tdata = sens_param->tz_list[idx];\n"
                "\t\t\tzone = data->tzd;\n"
                "\t\t\tthermal_zone_device_update_temp(zone,\n"
                "\t\t\t\tTHERMAL_EVENT_UNSPECIFIED, trip_temp);\n"
                "\t\t}\n"
                "\t}\n"
                "}",
            ),
            (
                "\tmutex_lock(&tzd->lock);\n"
                "\ttz->senps[idx] = sens_param;\n"
                "\tbitmap_set(&tz->registered_sensors, idx, 1);\n"
                "\tsens_param->tz_cnt++;\n"
                "\ttz_list_new = krealloc(sens_param->tz_list,\n"
                "\t\t\tsens_param->tz_cnt * sizeof(struct __thermal_zone *),\n"
                "\t\t\tGFP_KERNEL);\n"
                "\tif (!tz_list_new)\n"
                "\t\tgoto add_sensor_exit;\n"
                "\tsens_param->tz_list = tz_list_new;\n"
                "\tsens_param->tz_list[sens_param->tz_cnt - 1] = tz;",
                "\tif (idx < 0 || idx >= tz->num_sensor || idx >= BITS_PER_LONG)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tmutex_lock(&tzd->lock);\n"
                "\ttz_list_new = krealloc(sens_param->tz_list,\n"
                "\t\t\t(sens_param->tz_cnt + 1) * sizeof(struct __thermal_zone *),\n"
                "\t\t\tGFP_KERNEL);\n"
                "\tif (!tz_list_new) {\n"
                "\t\tmutex_unlock(&tzd->lock);\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}\n"
                "\tsens_param->tz_list = tz_list_new;\n"
                "\tsens_param->tz_list[sens_param->tz_cnt++] = tz;\n"
                "\ttz->senps[idx] = sens_param;\n"
                "\tbitmap_set(&tz->registered_sensors, idx, 1);",
            ),
            (
                "\tsens_param = tz->senps[idx];\n"
                "\n"
                "\tfor (idx = 0; idx < sens_param->tz_cnt; idx++) {",
                "\tsens_param = tz->senps[idx];\n"
                "\tif (!sens_param)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (idx = 0; idx < sens_param->tz_cnt; idx++) {",
            ),
            (
                "\tkfree(sens_param->tz_list);\n"
                "}\n"
                "EXPORT_SYMBOL(thermal_zone_of_sensor_unregister);",
                "\tkfree(sens_param->tz_list);\n"
                "\tsens_param->tz_list = NULL;\n"
                "\tsens_param->tz_cnt = 0;\n"
                "}\n"
                "EXPORT_SYMBOL(thermal_zone_of_sensor_unregister);",
            ),
            (
                "static int thermal_of_populate_trip(struct device_node *np,\n"
                "\t\t\t\t    struct thermal_trip *trip)\n"
                "{\n"
                "\tint prop;\n"
                "\tint ret;",
                "static int thermal_of_populate_trip(struct device_node *np,\n"
                "\t\t\t\t    struct thermal_trip *trip)\n"
                "{\n"
                "\tu32 prop;\n"
                "\tint ret;",
            ),
            (
                "\tret = of_count_phandle_with_args(np, \"thermal-sensors\",\n"
                "\t\t\t\t\t\t\"#thermal-sensor-cells\");\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"%pKOFn: missing thermal-sensors property\\n\", np);\n"
                "\t\tgoto free_tz;\n"
                "\t}\n"
                "\ttz->num_sensor = ret;\n"
                "\tbitmap_zero(&tz->registered_sensors, tz->num_sensor);\n"
                "\n"
                "\tif (tz->num_sensor > 1) {\n"
                "\t\tret = of_property_read_u32(np, \"sensor-aggregation\", &prop);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"%pKOFn: missing sensor-aggregation property\\n\",\n"
                "\t\t\t\t\tnp);\n"
                "\t\t\tgoto free_tz;\n"
                "\t\t}\n"
                "\t\tif (prop >= SENSOR_AGGREGATE_NR) {\n"
                "\t\t\tpr_err(\"%pKOFn: invalid aggregation value:%d\\n\", np,\n"
                "\t\t\t\t\tprop);\n"
                "\t\t\tgoto free_tz;\n"
                "\t\t}\n"
                "\t\ttz->sen_aggregate = prop;\n"
                "\t}",
                "\tret = of_count_phandle_with_args(np, \"thermal-sensors\",\n"
                "\t\t\t\t\t\t\"#thermal-sensor-cells\");\n"
                "\tif (ret <= 0 || ret > BITS_PER_LONG) {\n"
                "\t\tpr_err(\"%pKOFn: invalid thermal-sensors count %d\\n\", np, ret);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto free_tz;\n"
                "\t}\n"
                "\ttz->num_sensor = ret;\n"
                "\tbitmap_zero(&tz->registered_sensors, tz->num_sensor);\n"
                "\n"
                "\tif (tz->num_sensor > 1) {\n"
                "\t\tret = of_property_read_u32(np, \"sensor-aggregation\", &prop);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"%pKOFn: missing sensor-aggregation property\\n\",\n"
                "\t\t\t\t\tnp);\n"
                "\t\t\tgoto free_tz;\n"
                "\t\t}\n"
                "\t\tif (prop >= SENSOR_AGGREGATE_NR) {\n"
                "\t\t\tpr_err(\"%pKOFn: invalid aggregation value:%d\\n\", np,\n"
                "\t\t\t\t\tprop);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto free_tz;\n"
                "\t\t}\n"
                "\t\ttz->sen_aggregate = prop;\n"
                "\t}",
            ),
            (
                "\t\tfor (i = 0; i < tz->ntrips; i++)\n"
                "\t\t\tmask |= 1 << i;",
                "\t\tfor (i = 0; i < tz->ntrips && i < 31; i++)\n"
                "\t\t\tmask |= 1 << i;",
            ),
            (
                "\tfor_each_available_child_of_node(np, child) {\n"
                "\t\tstruct thermal_zone_device *zone;\n"
                "\n"
                "\t\tzone = thermal_zone_get_zone_by_name(child->name);\n"
                "\t\tif (IS_ERR(zone))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tthermal_zone_device_unregister(zone);\n"
                "\t\tkfree(zone->tzp);\n"
                "\t\tkfree(zone->ops);\n"
                "\t\tof_thermal_free_zone(zone->devdata);\n"
                "\t}",
                "\tfor_each_available_child_of_node(np, child) {\n"
                "\t\tstruct thermal_zone_device *zone;\n"
                "\t\tstruct thermal_zone_params *tzp;\n"
                "\t\tstruct thermal_zone_device_ops *ops;\n"
                "\t\tstruct __thermal_zone *data;\n"
                "\n"
                "\t\tzone = thermal_zone_get_zone_by_name(child->name);\n"
                "\t\tif (IS_ERR(zone))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\ttzp = zone->tzp;\n"
                "\t\tops = zone->ops;\n"
                "\t\tdata = zone->devdata;\n"
                "\t\tthermal_zone_device_unregister(zone);\n"
                "\t\tkfree(tzp);\n"
                "\t\tkfree(ops);\n"
                "\t\tof_thermal_free_zone(data);\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/thermal/power_allocator.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/power_allocator.c",
        "/* COS17_R12_W2_POWER_ALLOC_FIX */",
        "power_allocator: fix div0/overflow, actor index skew, INVALID_TRIP guards",
        [
            (
                "#include <linux/rculist.h>\n",
                "#include <linux/math64.h> /* COS17_R12_W2_POWER_ALLOC_FIX */\n"
                "#include <linux/rculist.h>\n",
            ),
            (
                "\ts64 p, i, d, power_range;\n"
                "\ts32 err, max_power_frac;",
                "\ts64 p, i, d, power_range, max_power_frac;\n"
                "\ts32 err;",
            ),
            (
                "\tmax_power_frac = int_to_frac(max_allocatable_power);",
                "\tmax_power_frac = int_to_frac((s64)max_allocatable_power);",
            ),
            (
                "\td = mul_frac(tz->tzp->k_d, err - params->prev_err);\n"
                "\td = div_frac(d, tz->passive_delay);\n"
                "\tparams->prev_err = err;",
                "\td = mul_frac(tz->tzp->k_d, err - params->prev_err);\n"
                "\td = tz->passive_delay ? div_frac(d, tz->passive_delay) : 0;\n"
                "\tparams->prev_err = err;",
            ),
            (
                "\tif (capped_extra_power > 0)\n"
                "\t\tfor (i = 0; i < num_actors; i++)\n"
                "\t\t\tgranted_power[i] += (extra_actor_power[i] *\n"
                "\t\t\t\t\textra_power) / capped_extra_power;",
                "\tif (capped_extra_power > 0)\n"
                "\t\tfor (i = 0; i < num_actors; i++)\n"
                "\t\t\tgranted_power[i] += div_u64((u64)extra_actor_power[i] *\n"
                "\t\t\t\t\textra_power, capped_extra_power);",
            ),
            (
                "\tu32 *weighted_req_power;\n"
                "\tu32 total_req_power, max_allocatable_power, total_weighted_req_power;",
                "\tu32 *weighted_req_power;\n"
                "\tbool *valid;\n"
                "\tu32 total_req_power, max_allocatable_power, total_weighted_req_power;",
            ),
            (
                "\tif (!num_actors) {\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto unlock;\n"
                "\t}",
                "\tif (!num_actors || num_actors > INT_MAX / 5) {\n"
                "\t\tret = num_actors ? -EINVAL : -ENODEV;\n"
                "\t\tgoto unlock;\n"
                "\t}",
            ),
            (
                "\treq_power = kcalloc(num_actors * 5, sizeof(*req_power), GFP_KERNEL);\n"
                "\tif (!req_power) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\n"
                "\tmax_power = &req_power[num_actors];\n"
                "\tgranted_power = &req_power[2 * num_actors];\n"
                "\textra_actor_power = &req_power[3 * num_actors];\n"
                "\tweighted_req_power = &req_power[4 * num_actors];\n"
                "\n"
                "\ti = 0;\n"
                "\ttotal_weighted_req_power = 0;\n"
                "\ttotal_req_power = 0;\n"
                "\tmax_allocatable_power = 0;\n"
                "\n"
                "\tlist_for_each_entry(instance, &tz->thermal_instances, tz_node) {\n"
                "\t\tint weight;\n"
                "\t\tstruct thermal_cooling_device *cdev = instance->cdev;\n"
                "\n"
                "\t\tif (instance->trip != trip_max_desired_temperature)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (!cdev_is_power_actor(cdev))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (cdev->ops->get_requested_power(cdev, tz, &req_power[i]))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (!total_weight)\n"
                "\t\t\tweight = 1 << FRAC_BITS;\n"
                "\t\telse\n"
                "\t\t\tweight = instance->weight;\n"
                "\n"
                "\t\tweighted_req_power[i] = frac_to_int(weight * req_power[i]);\n"
                "\n"
                "\t\tif (power_actor_get_max_power(cdev, tz, &max_power[i]))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\ttotal_req_power += req_power[i];\n"
                "\t\tmax_allocatable_power += max_power[i];\n"
                "\t\ttotal_weighted_req_power += weighted_req_power[i];\n"
                "\n"
                "\t\ti++;\n"
                "\t}\n"
                "\n"
                "\tpower_range = pid_controller(tz, control_temp, max_allocatable_power);\n"
                "\n"
                "\tdivvy_up_power(weighted_req_power, max_power, num_actors,\n"
                "\t\t       total_weighted_req_power, power_range, granted_power,\n"
                "\t\t       extra_actor_power);\n"
                "\n"
                "\ttotal_granted_power = 0;\n"
                "\ti = 0;\n"
                "\tlist_for_each_entry(instance, &tz->thermal_instances, tz_node) {\n"
                "\t\tif (instance->trip != trip_max_desired_temperature)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (!cdev_is_power_actor(instance->cdev))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tpower_actor_set_power(instance->cdev, instance,\n"
                "\t\t\t\t      granted_power[i]);\n"
                "\t\ttotal_granted_power += granted_power[i];\n"
                "\n"
                "\t\ti++;\n"
                "\t}\n"
                "\n"
                "\ttrace_thermal_power_allocator(tz, req_power, total_req_power,\n"
                "\t\t\t\t      granted_power, total_granted_power,\n"
                "\t\t\t\t      num_actors, power_range,\n"
                "\t\t\t\t      max_allocatable_power, tz->temperature,\n"
                "\t\t\t\t      control_temp - tz->temperature);\n"
                "\n"
                "\tkfree(req_power);",
                "\treq_power = kcalloc(num_actors * 5, sizeof(*req_power), GFP_KERNEL);\n"
                "\tif (!req_power) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\tvalid = kcalloc(num_actors, sizeof(*valid), GFP_KERNEL);\n"
                "\tif (!valid) {\n"
                "\t\tkfree(req_power);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\n"
                "\tmax_power = &req_power[num_actors];\n"
                "\tgranted_power = &req_power[2 * num_actors];\n"
                "\textra_actor_power = &req_power[3 * num_actors];\n"
                "\tweighted_req_power = &req_power[4 * num_actors];\n"
                "\n"
                "\ti = 0;\n"
                "\ttotal_weighted_req_power = 0;\n"
                "\ttotal_req_power = 0;\n"
                "\tmax_allocatable_power = 0;\n"
                "\n"
                "\tlist_for_each_entry(instance, &tz->thermal_instances, tz_node) {\n"
                "\t\tu32 weight;\n"
                "\t\tstruct thermal_cooling_device *cdev = instance->cdev;\n"
                "\n"
                "\t\tif (instance->trip != trip_max_desired_temperature)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (!cdev_is_power_actor(cdev))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (i >= num_actors)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (cdev->ops->get_requested_power(cdev, tz, &req_power[i]) ||\n"
                "\t\t    power_actor_get_max_power(cdev, tz, &max_power[i])) {\n"
                "\t\t\treq_power[i] = 0;\n"
                "\t\t\tmax_power[i] = 0;\n"
                "\t\t\tweighted_req_power[i] = 0;\n"
                "\t\t\ti++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!total_weight)\n"
                "\t\t\tweight = 1 << FRAC_BITS;\n"
                "\t\telse\n"
                "\t\t\tweight = instance->weight;\n"
                "\n"
                "\t\tweighted_req_power[i] = (u32)min_t(u64,\n"
                "\t\t\t((u64)weight * req_power[i]) >> FRAC_BITS, U32_MAX);\n"
                "\t\tvalid[i] = true;\n"
                "\n"
                "\t\ttotal_req_power += req_power[i];\n"
                "\t\tmax_allocatable_power += max_power[i];\n"
                "\t\ttotal_weighted_req_power += weighted_req_power[i];\n"
                "\n"
                "\t\ti++;\n"
                "\t}\n"
                "\n"
                "\tpower_range = pid_controller(tz, control_temp, max_allocatable_power);\n"
                "\n"
                "\tdivvy_up_power(weighted_req_power, max_power, num_actors,\n"
                "\t\t       total_weighted_req_power, power_range, granted_power,\n"
                "\t\t       extra_actor_power);\n"
                "\n"
                "\ttotal_granted_power = 0;\n"
                "\ti = 0;\n"
                "\tlist_for_each_entry(instance, &tz->thermal_instances, tz_node) {\n"
                "\t\tif (instance->trip != trip_max_desired_temperature)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (!cdev_is_power_actor(instance->cdev))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (i >= num_actors)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (valid[i]) {\n"
                "\t\t\tpower_actor_set_power(instance->cdev, instance,\n"
                "\t\t\t\t\t      granted_power[i]);\n"
                "\t\t\ttotal_granted_power += granted_power[i];\n"
                "\t\t}\n"
                "\n"
                "\t\ti++;\n"
                "\t}\n"
                "\n"
                "\ttrace_thermal_power_allocator(tz, req_power, total_req_power,\n"
                "\t\t\t\t      granted_power, total_granted_power,\n"
                "\t\t\t\t      num_actors, power_range,\n"
                "\t\t\t\t      max_allocatable_power, tz->temperature,\n"
                "\t\t\t\t      control_temp - tz->temperature);\n"
                "\n"
                "\tkfree(valid);\n"
                "\tkfree(req_power);",
            ),
            (
                "\tfound_first_passive = false;\n"
                "\tlast_active = INVALID_TRIP;\n"
                "\tlast_passive = INVALID_TRIP;",
                "\tparams->trip_switch_on = INVALID_TRIP;\n"
                "\tparams->trip_max_desired_temperature = INVALID_TRIP;\n"
                "\tfound_first_passive = false;\n"
                "\tlast_active = INVALID_TRIP;\n"
                "\tlast_passive = INVALID_TRIP;",
            ),
            (
                "\tif (tz->trips > 0) {\n"
                "\t\tret = tz->ops->get_trip_temp(tz,\n"
                "\t\t\t\t\tparams->trip_max_desired_temperature,\n"
                "\t\t\t\t\t&control_temp);",
                "\tif (tz->trips > 0 &&\n"
                "\t    params->trip_max_desired_temperature != INVALID_TRIP) {\n"
                "\t\tret = tz->ops->get_trip_temp(tz,\n"
                "\t\t\t\t\tparams->trip_max_desired_temperature,\n"
                "\t\t\t\t\t&control_temp);",
            ),
            (
                "\tdev_dbg(&tz->device, \"Unbinding from thermal zone %d\\n\", tz->id);\n"
                "\n"
                "\tif (params->allocated_tzp) {",
                "\tdev_dbg(&tz->device, \"Unbinding from thermal zone %d\\n\", tz->id);\n"
                "\n"
                "\tif (!params)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (params->allocated_tzp) {",
            ),
            (
                "\tif (trip != params->trip_max_desired_temperature)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tret = tz->ops->get_trip_temp(tz, params->trip_switch_on,\n"
                "\t\t\t\t     &switch_on_temp);\n"
                "\tif (!ret && (tz->temperature < switch_on_temp)) {",
                "\tif (!params || trip != params->trip_max_desired_temperature ||\n"
                "\t    params->trip_max_desired_temperature == INVALID_TRIP)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tret = (params->trip_switch_on != INVALID_TRIP) ?\n"
                "\t\ttz->ops->get_trip_temp(tz, params->trip_switch_on,\n"
                "\t\t\t\t       &switch_on_temp) : -EINVAL;\n"
                "\tif (!ret && (tz->temperature < switch_on_temp)) {",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/thermal/step_wise.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/step_wise.c",
        "/* COS17_R12_W2_STEP_WISE_FIX */",
        "step_wise: check get_cur_state/get_trip_* rc, widen old_target",
        [
            (
                "#ifdef CONFIG_QTI_THERMAL\n"
                "static unsigned long get_target_state(struct thermal_instance *instance,\n"
                "\t\t\t\tenum thermal_trend trend, bool throttle)\n"
                "{\n"
                "\tstruct thermal_cooling_device *cdev = instance->cdev;\n"
                "\tunsigned long cur_state;\n"
                "\tunsigned long next_target;\n"
                "\n"
                "\t/*\n"
                "\t * If the throttle condition is not reached and there is no\n"
                "\t * previous mitigaiton request, then there is nothing to compute.\n"
                "\t */\n"
                "\tif (!throttle && instance->target == THERMAL_NO_TARGET)\n"
                "\t\treturn THERMAL_NO_TARGET;\n"
                "\t/*\n"
                "\t * We keep this instance the way it is by default.\n"
                "\t * Otherwise, we use the current state of the\n"
                "\t * cdev in use to determine the next_target.\n"
                "\t */\n"
                "\tcdev->ops->get_cur_state(cdev, &cur_state);\n"
                "\tnext_target = instance->target;\n"
                "\tdev_dbg(&cdev->device, \"cur_state=%ld\\n\", cur_state);\n"
                "\n"
                "\tif (!instance->initialized) {\n"
                "\t\tif (throttle) {\n"
                "\t\t\tnext_target = (cur_state + 1) >= instance->upper ?\n"
                "\t\t\t\t\tinstance->upper :\n"
                "\t\t\t\t\t((cur_state + 1) < instance->lower ?\n"
                "\t\t\t\t\tinstance->lower : (cur_state + 1));",
                "#ifdef CONFIG_QTI_THERMAL\n"
                "static unsigned long get_target_state(struct thermal_instance *instance,\n"
                "\t\t\t\tenum thermal_trend trend, bool throttle)\n"
                "{\n"
                "\tstruct thermal_cooling_device *cdev = instance->cdev; /* COS17_R12_W2_STEP_WISE_FIX */\n"
                "\tunsigned long cur_state = 0;\n"
                "\tunsigned long next_target;\n"
                "\n"
                "\t/*\n"
                "\t * If the throttle condition is not reached and there is no\n"
                "\t * previous mitigaiton request, then there is nothing to compute.\n"
                "\t */\n"
                "\tif (!throttle && instance->target == THERMAL_NO_TARGET)\n"
                "\t\treturn THERMAL_NO_TARGET;\n"
                "\t/*\n"
                "\t * We keep this instance the way it is by default.\n"
                "\t * Otherwise, we use the current state of the\n"
                "\t * cdev in use to determine the next_target.\n"
                "\t */\n"
                "\tnext_target = instance->target;\n"
                "\tif (!cdev || !cdev->ops || !cdev->ops->get_cur_state ||\n"
                "\t    cdev->ops->get_cur_state(cdev, &cur_state))\n"
                "\t\treturn next_target;\n"
                "\tdev_dbg(&cdev->device, \"cur_state=%lu\\n\", cur_state);\n"
                "\n"
                "\tif (!instance->initialized) {\n"
                "\t\tif (throttle) {\n"
                "\t\t\tnext_target = cur_state < instance->upper ?\n"
                "\t\t\t\t\t(cur_state + 1) : instance->upper;\n"
                "\t\t\tif (next_target < instance->lower)\n"
                "\t\t\t\tnext_target = instance->lower;",
            ),
            (
                "#else\n"
                "static unsigned long get_target_state(struct thermal_instance *instance,\n"
                "\t\t\t\tenum thermal_trend trend, bool throttle)\n"
                "{\n"
                "\tstruct thermal_cooling_device *cdev = instance->cdev;\n"
                "\tunsigned long cur_state;\n"
                "\tunsigned long next_target;\n"
                "\n"
                "\t/*\n"
                "\t * We keep this instance the way it is by default.\n"
                "\t * Otherwise, we use the current state of the\n"
                "\t * cdev in use to determine the next_target.\n"
                "\t */\n"
                "\tcdev->ops->get_cur_state(cdev, &cur_state);\n"
                "\tnext_target = instance->target;\n"
                "\tdev_dbg(&cdev->device, \"cur_state=%ld\\n\", cur_state);\n"
                "\n"
                "\tif (!instance->initialized) {\n"
                "\t\tif (throttle) {\n"
                "\t\t\tnext_target = (cur_state + 1) >= instance->upper ?\n"
                "\t\t\t\t\tinstance->upper :\n"
                "\t\t\t\t\t((cur_state + 1) < instance->lower ?\n"
                "\t\t\t\t\tinstance->lower : (cur_state + 1));",
                "#else\n"
                "static unsigned long get_target_state(struct thermal_instance *instance,\n"
                "\t\t\t\tenum thermal_trend trend, bool throttle)\n"
                "{\n"
                "\tstruct thermal_cooling_device *cdev = instance->cdev;\n"
                "\tunsigned long cur_state = 0;\n"
                "\tunsigned long next_target;\n"
                "\n"
                "\t/*\n"
                "\t * We keep this instance the way it is by default.\n"
                "\t * Otherwise, we use the current state of the\n"
                "\t * cdev in use to determine the next_target.\n"
                "\t */\n"
                "\tnext_target = instance->target;\n"
                "\tif (!cdev || !cdev->ops || !cdev->ops->get_cur_state ||\n"
                "\t    cdev->ops->get_cur_state(cdev, &cur_state))\n"
                "\t\treturn next_target;\n"
                "\tdev_dbg(&cdev->device, \"cur_state=%lu\\n\", cur_state);\n"
                "\n"
                "\tif (!instance->initialized) {\n"
                "\t\tif (throttle) {\n"
                "\t\t\tnext_target = cur_state < instance->upper ?\n"
                "\t\t\t\t\t(cur_state + 1) : instance->upper;\n"
                "\t\t\tif (next_target < instance->lower)\n"
                "\t\t\t\tnext_target = instance->lower;",
            ),
            (
                "#ifdef CONFIG_QTI_THERMAL\n"
                "static void thermal_zone_trip_update(struct thermal_zone_device *tz, int trip)\n"
                "{\n"
                "\tint trip_temp, hyst_temp;\n"
                "\tenum thermal_trip_type trip_type;\n"
                "\tenum thermal_trend trend;\n"
                "\tstruct thermal_instance *instance;\n"
                "\tbool throttle = false;\n"
                "\tint old_target;\n"
                "\n"
                "\tif (trip == THERMAL_TRIPS_NONE) {\n"
                "\t\thyst_temp = trip_temp = tz->forced_passive;\n"
                "\t\ttrip_type = THERMAL_TRIPS_NONE;\n"
                "\t} else {\n"
                "\t\ttz->ops->get_trip_temp(tz, trip, &trip_temp);\n"
                "\t\tif (tz->ops->get_trip_hyst) {\n"
                "\t\t\ttz->ops->get_trip_hyst(tz, trip, &hyst_temp);\n"
                "\t\t\thyst_temp = trip_temp - hyst_temp;\n"
                "\t\t} else {\n"
                "\t\t\thyst_temp = trip_temp;\n"
                "\t\t}\n"
                "\t\ttz->ops->get_trip_type(tz, trip, &trip_type);\n"
                "\t}",
                "#ifdef CONFIG_QTI_THERMAL\n"
                "static void thermal_zone_trip_update(struct thermal_zone_device *tz, int trip)\n"
                "{\n"
                "\tint trip_temp = 0, hyst_temp = 0;\n"
                "\tenum thermal_trip_type trip_type = THERMAL_TRIP_PASSIVE;\n"
                "\tenum thermal_trend trend;\n"
                "\tstruct thermal_instance *instance;\n"
                "\tbool throttle = false;\n"
                "\tunsigned long old_target;\n"
                "\n"
                "\tif (trip == THERMAL_TRIPS_NONE) {\n"
                "\t\thyst_temp = trip_temp = tz->forced_passive;\n"
                "\t\ttrip_type = THERMAL_TRIPS_NONE;\n"
                "\t} else {\n"
                "\t\tif (!tz->ops || !tz->ops->get_trip_temp ||\n"
                "\t\t    !tz->ops->get_trip_type ||\n"
                "\t\t    tz->ops->get_trip_temp(tz, trip, &trip_temp) ||\n"
                "\t\t    tz->ops->get_trip_type(tz, trip, &trip_type))\n"
                "\t\t\treturn;\n"
                "\t\tif (tz->ops->get_trip_hyst &&\n"
                "\t\t    !tz->ops->get_trip_hyst(tz, trip, &hyst_temp))\n"
                "\t\t\thyst_temp = trip_temp - hyst_temp;\n"
                "\t\telse\n"
                "\t\t\thyst_temp = trip_temp;\n"
                "\t}",
            ),
            (
                "\t\tinstance->target = get_target_state(instance, trend, throttle);\n"
                "\t\tdev_dbg(&instance->cdev->device, \"old_target=%d, target=%d\\n\",\n"
                "\t\t\t\t\told_target, (int)instance->target);\n"
                "\n"
                "\t\tif (instance->initialized && old_target == instance->target)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (!instance->initialized) {",
                "\t\tinstance->target = get_target_state(instance, trend, throttle);\n"
                "\t\tdev_dbg(&instance->cdev->device, \"old_target=%lu, target=%lu\\n\",\n"
                "\t\t\t\t\told_target, instance->target);\n"
                "\n"
                "\t\tif (instance->initialized && old_target == instance->target)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (!instance->initialized) {",
            ),
            (
                "#else\n"
                "static void thermal_zone_trip_update(struct thermal_zone_device *tz, int trip)\n"
                "{\n"
                "\tint trip_temp;\n"
                "\tenum thermal_trip_type trip_type;\n"
                "\tenum thermal_trend trend;\n"
                "\tstruct thermal_instance *instance;\n"
                "\tbool throttle = false;\n"
                "\tint old_target;\n"
                "\n"
                "\tif (trip == THERMAL_TRIPS_NONE) {\n"
                "\t\ttrip_temp = tz->forced_passive;\n"
                "\t\ttrip_type = THERMAL_TRIPS_NONE;\n"
                "\t} else {\n"
                "\t\ttz->ops->get_trip_temp(tz, trip, &trip_temp);\n"
                "\t\ttz->ops->get_trip_type(tz, trip, &trip_type);\n"
                "\t}",
                "#else\n"
                "static void thermal_zone_trip_update(struct thermal_zone_device *tz, int trip)\n"
                "{\n"
                "\tint trip_temp = 0;\n"
                "\tenum thermal_trip_type trip_type = THERMAL_TRIP_PASSIVE;\n"
                "\tenum thermal_trend trend;\n"
                "\tstruct thermal_instance *instance;\n"
                "\tbool throttle = false;\n"
                "\tunsigned long old_target;\n"
                "\n"
                "\tif (trip == THERMAL_TRIPS_NONE) {\n"
                "\t\ttrip_temp = tz->forced_passive;\n"
                "\t\ttrip_type = THERMAL_TRIPS_NONE;\n"
                "\t} else {\n"
                "\t\tif (!tz->ops || !tz->ops->get_trip_temp ||\n"
                "\t\t    !tz->ops->get_trip_type ||\n"
                "\t\t    tz->ops->get_trip_temp(tz, trip, &trip_temp) ||\n"
                "\t\t    tz->ops->get_trip_type(tz, trip, &trip_type))\n"
                "\t\t\treturn;\n"
                "\t}",
            ),
            (
                "\t\tdev_dbg(&instance->cdev->device, \"old_target=%d, target=%d\\n\",\n"
                "\t\t\t\t\told_target, (int)instance->target);\n"
                "\n"
                "\t\tif (instance->initialized && old_target == instance->target)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/* Activate a passive thermal instance */",
                "\t\tdev_dbg(&instance->cdev->device, \"old_target=%lu, target=%lu\\n\",\n"
                "\t\t\t\t\told_target, instance->target);\n"
                "\n"
                "\t\tif (instance->initialized && old_target == instance->target)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/* Activate a passive thermal instance */",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/thermal/thermal_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/thermal_core.c",
        "/* COS17_R12_W2_THERMAL_CORE_FIX */",
        "thermal_core: NULL governor/ops guards, pm_notify lock, err cleanup, msg lock",
        [
            (
                "static char board_sensor_second_temp[128];\n",
                "static char board_sensor_second_temp[128]; /* COS17_R12_W2_THERMAL_CORE_FIX */\n"
                "static DEFINE_MUTEX(thermal_msg_lock);\n"
                "static bool thermal_message_registered;\n",
            ),
            (
                "\t\tif (pos->governor)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tname = pos->tzp->governor_name;",
                "\t\tif (pos->governor || !pos->tzp)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tname = pos->tzp->governor_name;",
            ),
            (
                "\tlist_for_each_entry(pos, &thermal_tz_list, node) {\n"
                "\t\tif (!strncasecmp(pos->governor->name, governor->name,\n"
                "\t\t\t\t THERMAL_NAME_LENGTH))\n"
                "\t\t\tthermal_set_governor(pos, NULL);\n"
                "\t}",
                "\tlist_for_each_entry(pos, &thermal_tz_list, node) {\n"
                "\t\tif (pos->governor && !strncasecmp(pos->governor->name,\n"
                "\t\t\t\t\t\t governor->name,\n"
                "\t\t\t\t\t\t THERMAL_NAME_LENGTH))\n"
                "\t\t\tthermal_set_governor(pos, NULL);\n"
                "\t}",
            ),
            (
                "static void handle_non_critical_trips(struct thermal_zone_device *tz, int trip)\n"
                "{\n"
                "\ttz->governor ? tz->governor->throttle(tz, trip) :\n"
                "\t\t       def_governor->throttle(tz, trip);\n"
                "}",
                "static void handle_non_critical_trips(struct thermal_zone_device *tz, int trip)\n"
                "{\n"
                "\tif (tz->governor && tz->governor->throttle)\n"
                "\t\ttz->governor->throttle(tz, trip);\n"
                "\telse if (def_governor && def_governor->throttle)\n"
                "\t\tdef_governor->throttle(tz, trip);\n"
                "}",
            ),
            (
                "\tint trip_temp;\n"
                "\n"
                "\ttz->ops->get_trip_temp(tz, trip, &trip_temp);",
                "\tint trip_temp = 0;\n"
                "\n"
                "\tif (!tz->ops || !tz->ops->get_trip_temp ||\n"
                "\t    tz->ops->get_trip_temp(tz, trip, &trip_temp))\n"
                "\t\treturn;",
            ),
            (
                "\t/* Ignore disabled trip points */\n"
                "\tif (test_bit(trip, &tz->trips_disabled))\n"
                "\t\treturn;\n"
                "\n"
                "\ttz->ops->get_trip_type(tz, trip, &type);",
                "\t/* Ignore invalid or disabled trip points */\n"
                "\tif (trip < 0 || trip >= BITS_PER_LONG ||\n"
                "\t    test_bit(trip, &tz->trips_disabled))\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!tz->ops || !tz->ops->get_trip_type ||\n"
                "\t    tz->ops->get_trip_type(tz, trip, &type))\n"
                "\t\treturn;",
            ),
            (
                "\tsprintf(dev->name, \"cdev%d\", dev->id);",
                "\tscnprintf(dev->name, sizeof(dev->name), \"cdev%d\", dev->id);",
            ),
            (
                "\tresult = device_register(&cdev->device);\n"
                "\tif (result) {\n"
                "\t\tida_simple_remove(&thermal_cdev_ida, cdev->id);\n"
                "\t\tput_device(&cdev->device);\n"
                "\t\treturn ERR_PTR(result);\n"
                "\t}",
                "\tresult = device_register(&cdev->device);\n"
                "\tif (result) {\n"
                "\t\tida_simple_remove(&thermal_cdev_ida, cdev->id);\n"
                "\t\tthermal_cooling_device_destroy_sysfs(cdev);\n"
                "\t\tput_device(&cdev->device);\n"
                "\t\treturn ERR_PTR(result);\n"
                "\t}",
            ),
            (
                "\tint trip_temp;\n"
                "\tint id;",
                "\tint trip_temp = 0;\n"
                "\tint id;",
            ),
            (
                "unregister:\n"
                "\tdevice_del(&tz->device);\n",
                "unregister:\n"
                "\tdevice_del(&tz->device);\n"
                "\tmutex_lock(&thermal_governor_lock);\n"
                "\tthermal_set_governor(tz, NULL);\n"
                "\tmutex_unlock(&thermal_governor_lock);\n",
            ),
            (
                "\tcase PM_POST_SUSPEND:\n"
                "\t\tatomic_set(&in_suspend, 0);\n"
                "\t\tlist_for_each_entry(tz, &thermal_tz_list, node) {\n"
                "\t\t\ttz_mode = THERMAL_DEVICE_ENABLED;\n"
                "\t\t\tif (tz->ops->get_mode)\n"
                "\t\t\t\ttz->ops->get_mode(tz, &tz_mode);\n"
                "\n"
                "#ifdef CONFIG_QTI_THERMAL\n"
                "\t\t\tif (tz_mode == THERMAL_DEVICE_DISABLED ||\n"
                "\t\t\t\ttz->polling_delay == 0)\n"
                "\t\t\t\tcontinue;\n"
                "#else\n"
                "\t\t\tif (tz_mode == THERMAL_DEVICE_DISABLED)\n"
                "\t\t\t\tcontinue;\n"
                "#endif\n"
                "\n"
                "\t\t\tthermal_zone_device_init(tz);\n"
                "\t\t\tthermal_zone_device_update(tz,\n"
                "\t\t\t\t\t\t   THERMAL_EVENT_UNSPECIFIED);\n"
                "\t\t}\n"
                "\t\tbreak;",
                "\tcase PM_POST_SUSPEND:\n"
                "\t\tatomic_set(&in_suspend, 0);\n"
                "\t\tmutex_lock(&thermal_list_lock);\n"
                "\t\tlist_for_each_entry(tz, &thermal_tz_list, node) {\n"
                "\t\t\ttz_mode = THERMAL_DEVICE_ENABLED;\n"
                "\t\t\tif (tz->ops->get_mode)\n"
                "\t\t\t\ttz->ops->get_mode(tz, &tz_mode);\n"
                "\n"
                "#ifdef CONFIG_QTI_THERMAL\n"
                "\t\t\tif (tz_mode == THERMAL_DEVICE_DISABLED ||\n"
                "\t\t\t\ttz->polling_delay == 0)\n"
                "\t\t\t\tcontinue;\n"
                "#else\n"
                "\t\t\tif (tz_mode == THERMAL_DEVICE_DISABLED)\n"
                "\t\t\t\tcontinue;\n"
                "#endif\n"
                "\n"
                "\t\t\tthermal_zone_device_init(tz);\n"
                "\t\t\tthermal_zone_device_update(tz,\n"
                "\t\t\t\t\t\t   THERMAL_EVENT_UNSPECIFIED);\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&thermal_list_lock);\n"
                "\t\tbreak;",
            ),
            (
                "static ssize_t\n"
                "thermal_boost_show(struct device *dev,\n"
                "\t\t\t\t      struct device_attribute *attr, char *buf)\n"
                "{\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\", boost_buf);\n"
                "}\n"
                "\n"
                "static ssize_t\n"
                "thermal_boost_store(struct device *dev,\n"
                "\t\t\t\t      struct device_attribute *attr, const char *buf, size_t len)\n"
                "{\n"
                "\tscnprintf(boost_buf, sizeof(boost_buf), \"%s\", buf);\n"
                "\treturn len;\n"
                "}",
                "static ssize_t\n"
                "thermal_boost_show(struct device *dev,\n"
                "\t\t\t\t      struct device_attribute *attr, char *buf)\n"
                "{\n"
                "\tssize_t ret;\n"
                "\n"
                "\tmutex_lock(&thermal_msg_lock);\n"
                "\tret = scnprintf(buf, PAGE_SIZE, \"%s\", boost_buf);\n"
                "\tmutex_unlock(&thermal_msg_lock);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static ssize_t\n"
                "thermal_boost_store(struct device *dev,\n"
                "\t\t\t\t      struct device_attribute *attr, const char *buf, size_t len)\n"
                "{\n"
                "\tmutex_lock(&thermal_msg_lock);\n"
                "\tscnprintf(boost_buf, sizeof(boost_buf), \"%s\", buf);\n"
                "\tmutex_unlock(&thermal_msg_lock);\n"
                "\treturn len;\n"
                "}",
            ),
            (
                "static ssize_t\n"
                "thermal_board_sensor_show(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, char *buf)\n"
                "{\n"
                "\tif (!board_sensor)\n"
                "\t\tboard_sensor = \"invalid\";\n"
                "\n"
                "\treturn snprintf(buf, PAGE_SIZE, \"%s\", board_sensor);\n"
                "}",
                "static ssize_t\n"
                "thermal_board_sensor_show(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, char *buf)\n"
                "{\n"
                "\tif (!board_sensor)\n"
                "\t\tboard_sensor = \"invalid\";\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\", board_sensor);\n"
                "}",
            ),
            (
                "static ssize_t\n"
                "thermal_board_sensor_temp_show(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, char *buf)\n"
                "{\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\", board_sensor_temp);\n"
                "}\n"
                "\n"
                "static ssize_t\n"
                "thermal_board_sensor_temp_store(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, const char *buf, size_t len)\n"
                "{\n"
                "\tscnprintf(board_sensor_temp, sizeof(board_sensor_temp), \"%s\", buf);\n"
                "\n"
                "\treturn len;\n"
                "}",
                "static ssize_t\n"
                "thermal_board_sensor_temp_show(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, char *buf)\n"
                "{\n"
                "\tssize_t ret;\n"
                "\n"
                "\tmutex_lock(&thermal_msg_lock);\n"
                "\tret = scnprintf(buf, PAGE_SIZE, \"%s\", board_sensor_temp);\n"
                "\tmutex_unlock(&thermal_msg_lock);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static ssize_t\n"
                "thermal_board_sensor_temp_store(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, const char *buf, size_t len)\n"
                "{\n"
                "\tmutex_lock(&thermal_msg_lock);\n"
                "\tscnprintf(board_sensor_temp, sizeof(board_sensor_temp), \"%s\", buf);\n"
                "\tmutex_unlock(&thermal_msg_lock);\n"
                "\n"
                "\treturn len;\n"
                "}",
            ),
            (
                "static ssize_t\n"
                "thermal_board_sensor_second_temp_show(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, char *buf)\n"
                "{\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\", board_sensor_second_temp);\n"
                "}\n"
                "\n"
                "static ssize_t\n"
                "thermal_board_sensor_second_temp_store(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, const char *buf, size_t len)\n"
                "{\n"
                "\tscnprintf(board_sensor_second_temp, sizeof(board_sensor_second_temp), \"%s\", buf);\n"
                "\n"
                "\treturn len;\n"
                "}",
                "static ssize_t\n"
                "thermal_board_sensor_second_temp_show(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, char *buf)\n"
                "{\n"
                "\tssize_t ret;\n"
                "\n"
                "\tmutex_lock(&thermal_msg_lock);\n"
                "\tret = scnprintf(buf, PAGE_SIZE, \"%s\", board_sensor_second_temp);\n"
                "\tmutex_unlock(&thermal_msg_lock);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static ssize_t\n"
                "thermal_board_sensor_second_temp_store(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, const char *buf, size_t len)\n"
                "{\n"
                "\tmutex_lock(&thermal_msg_lock);\n"
                "\tscnprintf(board_sensor_second_temp, sizeof(board_sensor_second_temp), \"%s\", buf);\n"
                "\tmutex_unlock(&thermal_msg_lock);\n"
                "\n"
                "\treturn len;\n"
                "}",
            ),
            (
                "\tret = device_register(&thermal_message_dev);\n"
                "\tif (!ret) {",
                "\tret = device_register(&thermal_message_dev);\n"
                "\tif (!ret) {\n"
                "\t\tthermal_message_registered = true;",
            ),
            (
                "static void destroy_thermal_message_node(void)\n"
                "{\n"
                "    sysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_market_download_limit.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_charger_temp.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_modem_limit.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_board_sensor_temp.attr);\n"
                "    sysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_board_sensor_second_temp.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_board_sensor.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_cpu_limits.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_temp_state.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_boost.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_sconfig.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_balance_mode.attr);\n"
                "\tdevice_unregister(&thermal_message_dev);\n"
                "}",
                "static void destroy_thermal_message_node(void)\n"
                "{\n"
                "\tif (!thermal_message_registered)\n"
                "\t\treturn;\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_market_download_limit.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_charger_temp.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_modem_limit.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_board_sensor_temp.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_board_sensor_second_temp.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_board_sensor.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_cpu_limits.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_temp_state.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_boost.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_sconfig.attr);\n"
                "\tsysfs_remove_file(&thermal_message_dev.kobj, &dev_attr_balance_mode.attr);\n"
                "\tdevice_unregister(&thermal_message_dev);\n"
                "\tthermal_message_registered = false;\n"
                "}",
            ),
            (
                "\tmutex_destroy(&thermal_list_lock);\n"
                "\tmutex_destroy(&thermal_governor_lock);\n"
                "}",
                "\tmutex_destroy(&thermal_list_lock);\n"
                "\tmutex_destroy(&thermal_governor_lock);\n"
                "\tmutex_destroy(&poweroff_lock);\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/thermal/thermal_debugfs.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/thermal_debugfs.c",
        "/* COS17_R12_W2_THERMAL_DEBUGFS_FIX */",
        "thermal_debugfs: !CONFIG_DEBUG_FS safe init/exit, count cap, strsep NULLs",
        [
            (
                "\tif (*up_buf) {\n"
                "\t\tupper_lim_token = strsep(up_buf, SPACE_DELIMITER);\n"
                "\t\tupper_lim_token = strnchr(*up_buf, up_buf_end - *up_buf,\n"
                "\t\t\t\t\t\t' ');\n"
                "\t\tif (upper_lim_token && upper_lim_token < up_buf_end)\n"
                "\t\t\tup_buf_end = upper_lim_token;\n"
                "\t}\n"
                "\tif (*low_buf) {\n"
                "\t\tlower_lim_token = strsep(low_buf, SPACE_DELIMITER);\n"
                "\t\tlower_lim_token = strnchr(*low_buf, low_buf_end - *low_buf,\n"
                "\t\t\t\t\t\t' ');\n"
                "\t\tif (lower_lim_token && lower_lim_token < low_buf_end)\n"
                "\t\t\tlow_buf_end = lower_lim_token;\n"
                "\t}\n"
                "\tif (dev_token && *dev_buf < dev_buf_end) {",
                "\tif (*up_buf) { /* COS17_R12_W2_THERMAL_DEBUGFS_FIX */\n"
                "\t\tupper_lim_token = strsep(up_buf, SPACE_DELIMITER);\n"
                "\t\tif (!*up_buf || *up_buf >= up_buf_end)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tupper_lim_token = strnchr(*up_buf, up_buf_end - *up_buf,\n"
                "\t\t\t\t\t\t' ');\n"
                "\t\tif (upper_lim_token && upper_lim_token < up_buf_end)\n"
                "\t\t\tup_buf_end = upper_lim_token;\n"
                "\t}\n"
                "\tif (*low_buf) {\n"
                "\t\tlower_lim_token = strsep(low_buf, SPACE_DELIMITER);\n"
                "\t\tif (!*low_buf || *low_buf >= low_buf_end)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tlower_lim_token = strnchr(*low_buf, low_buf_end - *low_buf,\n"
                "\t\t\t\t\t\t' ');\n"
                "\t\tif (lower_lim_token && lower_lim_token < low_buf_end)\n"
                "\t\t\tlow_buf_end = lower_lim_token;\n"
                "\t}\n"
                "\tif (dev_token && *dev_buf && *dev_buf < dev_buf_end) {",
            ),
            (
                "\t\t\tdev1_token = strsep(dev_buf, \"+\");\n"
                "\t\t\tif (*up_buf) {\n"
                "\t\t\t\tupper_lim_token = strnchr(*up_buf,\n"
                "\t\t\t\t\t\tup_buf_end - *up_buf,\n"
                "\t\t\t\t\t\t'+');\n"
                "\t\t\t\tif (!upper_lim_token ||\n"
                "\t\t\t\t\tupper_lim_token >= up_buf_end)\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\tupper_lim_token = strsep(up_buf, \"+\");\n"
                "\t\t\t}\n"
                "\t\t\tif (*low_buf) {\n"
                "\t\t\t\tlower_lim_token = strnchr(*low_buf,\n"
                "\t\t\t\t\t\tlow_buf_end - *low_buf,\n"
                "\t\t\t\t\t\t'+');\n"
                "\t\t\t\tif (!lower_lim_token ||\n"
                "\t\t\t\t\tlower_lim_token >= low_buf_end)\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\tlower_lim_token = strsep(low_buf, \"+\");\n"
                "\t\t\t}\n"
                "\t\t} while (dev1_token);",
                "\t\t\tdev1_token = strsep(dev_buf, \"+\");\n"
                "\t\t\tif (*up_buf) {\n"
                "\t\t\t\tupper_lim_token = strnchr(*up_buf,\n"
                "\t\t\t\t\t\tup_buf_end - *up_buf,\n"
                "\t\t\t\t\t\t'+');\n"
                "\t\t\t\tif (!upper_lim_token ||\n"
                "\t\t\t\t\tupper_lim_token >= up_buf_end)\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\tupper_lim_token = strsep(up_buf, \"+\");\n"
                "\t\t\t}\n"
                "\t\t\tif (*low_buf) {\n"
                "\t\t\t\tlower_lim_token = strnchr(*low_buf,\n"
                "\t\t\t\t\t\tlow_buf_end - *low_buf,\n"
                "\t\t\t\t\t\t'+');\n"
                "\t\t\t\tif (!lower_lim_token ||\n"
                "\t\t\t\t\tlower_lim_token >= low_buf_end)\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\tlower_lim_token = strsep(low_buf, \"+\");\n"
                "\t\t\t}\n"
                "\t\t} while (dev1_token && *dev_buf && *dev_buf < dev_buf_end);",
            ),
            (
                "\tif (tripT_token && *temp_buf < temp_buf_end) {",
                "\tif (tripT_token && *temp_buf && *temp_buf < temp_buf_end) {",
            ),
            (
                "\twhile (token && token < trip_buf_end) {\n"
                "\t\tint trip;\n"
                "\n"
                "\t\ttoken = strsep((char **)&trip_buf, \" \");\n"
                "\t\tif (kstrtoint(trip_buf, 0, &trip))\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\tif (temp_buf) {\n"
                "\t\t\tret = fetch_and_update_threshold(tz, trip, &temp_buf,\n"
                "\t\t\t\t\t\t\ttemp_buf_end, true);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (hyst_buf) {\n"
                "\t\t\tret = fetch_and_update_threshold(tz, trip, &hyst_buf,\n"
                "\t\t\t\t\t\t\thyst_buf_end, false);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (dev_buf) {\n"
                "\t\t\tret = fetch_and_update_cdev(tz, trip, &dev_buf,\n"
                "\t\t\t\t\tdev_buf_end, &up_buf, up_buf_end,\n"
                "\t\t\t\t\t&low_buf, low_buf_end);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\ttoken = strnchr(trip_buf, trip_buf_end - trip_buf, ' ');\n"
                "\t}",
                "\twhile (token && token < trip_buf_end) {\n"
                "\t\tint trip;\n"
                "\n"
                "\t\ttoken = strsep((char **)&trip_buf, \" \");\n"
                "\t\tif (!trip_buf || kstrtoint(trip_buf, 0, &trip))\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\tif (temp_buf) {\n"
                "\t\t\tret = fetch_and_update_threshold(tz, trip, &temp_buf,\n"
                "\t\t\t\t\t\t\ttemp_buf_end, true);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (hyst_buf) {\n"
                "\t\t\tret = fetch_and_update_threshold(tz, trip, &hyst_buf,\n"
                "\t\t\t\t\t\t\thyst_buf_end, false);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (dev_buf) {\n"
                "\t\t\tret = fetch_and_update_cdev(tz, trip, &dev_buf,\n"
                "\t\t\t\t\tdev_buf_end, &up_buf, up_buf_end,\n"
                "\t\t\t\t\t&low_buf, low_buf_end);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\ttoken = (trip_buf && trip_buf < trip_buf_end) ?\n"
                "\t\t\tstrnchr(trip_buf, trip_buf_end - trip_buf, ' ') : NULL;\n"
                "\t}",
            ),
            (
                "\tif (is_polling) {\n"
                "\t\tif (sscanf(buf, \"polling_delay %d\", &delay) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\ttz->polling_delay = delay;\n"
                "\t} else {\n"
                "\t\tif (sscanf(buf, \"passive_delay %d\", &delay) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\ttz->passive_delay = delay;\n"
                "\t}",
                "\tif (is_polling) {\n"
                "\t\tif (sscanf(buf, \"polling_delay %d\", &delay) != 1 || delay < 0)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\ttz->polling_delay = delay;\n"
                "\t} else {\n"
                "\t\tif (sscanf(buf, \"passive_delay %d\", &delay) != 1 || delay < 0)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\ttz->passive_delay = delay;\n"
                "\t}",
            ),
            (
                "\t\tif (next_buf < buf_end)\n"
                "\t\t\tstrsep(&next_buf, \"\\n\");",
                "\t\tif (next_buf && next_buf < buf_end)\n"
                "\t\t\tstrsep(&next_buf, \"\\n\");",
            ),
            (
                "\tbuf = kzalloc(sizeof(char) * (count + 1), GFP_KERNEL);\n"
                "\tif (!buf)\n"
                "\t\treturn -ENOMEM;",
                "\tif (!count || count >= PAGE_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbuf = kzalloc(sizeof(char) * (count + 1), GFP_KERNEL);\n"
                "\tif (!buf)\n"
                "\t\treturn -ENOMEM;",
            ),
            (
                "int thermal_debug_init(void)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tthermal_debugfs_parent = debugfs_create_dir(\"thermal\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(thermal_debugfs_parent)) {\n"
                "\t\tret = PTR_ERR(thermal_debugfs_parent);\n"
                "\t\tpr_err(\"Error creating thermal debugfs directory. err:%d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tthermal_debugfs_config = debugfs_create_file(\"config\", 0200,\n"
                "\t\t\t\t\tthermal_debugfs_parent, NULL,\n"
                "\t\t\t\t\t&thermal_dbgfs_config_fops);\n"
                "\tif (IS_ERR_OR_NULL(thermal_debugfs_config)) {\n"
                "\t\tret = PTR_ERR(thermal_debugfs_config);\n"
                "\t\tpr_err(\"Error creating thermal config debugfs. err:%d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void thermal_debug_exit(void)\n"
                "{\n"
                "\tdebugfs_remove_recursive(thermal_debugfs_parent);\n"
                "}",
                "int thermal_debug_init(void)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!IS_ENABLED(CONFIG_DEBUG_FS))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tthermal_debugfs_parent = debugfs_create_dir(\"thermal\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(thermal_debugfs_parent)) {\n"
                "\t\tret = thermal_debugfs_parent ?\n"
                "\t\t\tPTR_ERR(thermal_debugfs_parent) : -ENODEV;\n"
                "\t\tthermal_debugfs_parent = NULL;\n"
                "\t\tpr_err(\"Error creating thermal debugfs directory. err:%d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tthermal_debugfs_config = debugfs_create_file(\"config\", 0200,\n"
                "\t\t\t\t\tthermal_debugfs_parent, NULL,\n"
                "\t\t\t\t\t&thermal_dbgfs_config_fops);\n"
                "\tif (IS_ERR_OR_NULL(thermal_debugfs_config)) {\n"
                "\t\tret = thermal_debugfs_config ?\n"
                "\t\t\tPTR_ERR(thermal_debugfs_config) : -ENODEV;\n"
                "\t\tthermal_debugfs_config = NULL;\n"
                "\t\tdebugfs_remove_recursive(thermal_debugfs_parent);\n"
                "\t\tthermal_debugfs_parent = NULL;\n"
                "\t\tpr_err(\"Error creating thermal config debugfs. err:%d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void thermal_debug_exit(void)\n"
                "{\n"
                "\tif (!IS_ERR_OR_NULL(thermal_debugfs_parent)) {\n"
                "\t\tdebugfs_remove_recursive(thermal_debugfs_parent);\n"
                "\t\tthermal_debugfs_parent = NULL;\n"
                "\t}\n"
                "\tthermal_debugfs_config = NULL;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/thermal/thermal_helpers.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/thermal_helpers.c",
        "/* COS17_R12_W2_THERMAL_HELPERS_FIX */",
        "thermal_helpers: guard tz->ops/get_temp/get_trip_* errors and cdev ops",
        [
            (
                "\tif (!tz || IS_ERR(tz) || !tz->ops->get_temp)\n"
                "\t\tgoto exit;\n"
                "\n"
                "\tmutex_lock(&tz->lock);\n"
                "\n"
                "\tret = tz->ops->get_temp(tz, temp);\n"
                "\n"
                "\tif (IS_ENABLED(CONFIG_THERMAL_EMULATION) && tz->emul_temperature) {\n"
                "\t\tfor (count = 0; count < tz->trips; count++) {\n"
                "\t\t\tret = tz->ops->get_trip_type(tz, count, &type);\n"
                "\t\t\tif (!ret && type == THERMAL_TRIP_CRITICAL) {\n"
                "\t\t\t\tret = tz->ops->get_trip_temp(tz, count,\n"
                "\t\t\t\t\t\t&crit_temp);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\t/*\n"
                "\t\t * Only allow emulating a temperature when the real temperature\n"
                "\t\t * is below the critical temperature so that the emulation code\n"
                "\t\t * cannot hide critical conditions.\n"
                "\t\t */\n"
                "\t\tif (!ret && *temp < crit_temp)\n"
                "\t\t\t*temp = tz->emul_temperature;\n"
                "\t}\n"
                "#ifdef CONFIG_QTI_THERMAL\n"
                "\ttrace_thermal_query_temp(tz, *temp);\n"
                "#endif",
                "\tif (!tz || IS_ERR(tz) || !tz->ops || !tz->ops->get_temp || !temp) /* COS17_R12_W2_THERMAL_HELPERS_FIX */\n"
                "\t\tgoto exit;\n"
                "\n"
                "\tmutex_lock(&tz->lock);\n"
                "\n"
                "\tret = tz->ops->get_temp(tz, temp);\n"
                "\n"
                "\tif (!ret && IS_ENABLED(CONFIG_THERMAL_EMULATION) && tz->emul_temperature) {\n"
                "\t\tfor (count = 0; count < tz->trips; count++) {\n"
                "\t\t\tif (!tz->ops->get_trip_type || !tz->ops->get_trip_temp)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tret = tz->ops->get_trip_type(tz, count, &type);\n"
                "\t\t\tif (!ret && type == THERMAL_TRIP_CRITICAL) {\n"
                "\t\t\t\tret = tz->ops->get_trip_temp(tz, count,\n"
                "\t\t\t\t\t\t&crit_temp);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\t/*\n"
                "\t\t * Only allow emulating a temperature when the real temperature\n"
                "\t\t * is below the critical temperature so that the emulation code\n"
                "\t\t * cannot hide critical conditions.\n"
                "\t\t */\n"
                "\t\tif (!ret && *temp < crit_temp)\n"
                "\t\t\t*temp = tz->emul_temperature;\n"
                "\t}\n"
                "#ifdef CONFIG_QTI_THERMAL\n"
                "\tif (!ret)\n"
                "\t\ttrace_thermal_query_temp(tz, *temp);\n"
                "#endif",
            ),
            (
                "\tif (!tz->ops->set_trips || !tz->ops->get_trip_hyst)\n"
                "\t\tgoto exit;\n"
                "\n"
                "\tfor (i = 0; i < tz->trips; i++) {\n"
                "\t\tint trip_low;\n"
                "\n"
                "\t\ttz->ops->get_trip_temp(tz, i, &trip_temp);\n"
                "\t\ttz->ops->get_trip_hyst(tz, i, &hysteresis);",
                "\tif (!tz->ops || !tz->ops->set_trips ||\n"
                "\t    !tz->ops->get_trip_temp || !tz->ops->get_trip_hyst)\n"
                "\t\tgoto exit;\n"
                "\n"
                "\tfor (i = 0; i < tz->trips; i++) {\n"
                "\t\tint trip_low;\n"
                "\n"
                "\t\tif (tz->ops->get_trip_temp(tz, i, &trip_temp) ||\n"
                "\t\t    tz->ops->get_trip_hyst(tz, i, &hysteresis))\n"
                "\t\t\tcontinue;",
            ),
            (
                "\tif (!cdev->ops->set_cur_state(cdev, target))\n"
                "\t\tthermal_cooling_device_stats_update(cdev, target);",
                "\tif (cdev->ops && cdev->ops->set_cur_state &&\n"
                "\t    !cdev->ops->set_cur_state(cdev, target))\n"
                "\t\tthermal_cooling_device_stats_update(cdev, target);",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/thermal/thermal_hwmon.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/thermal_hwmon.c",
        "/* COS17_R12_W2_THERMAL_HWMON_FIX */",
        "thermal_hwmon: scnprintf, strlcpy, lock hwmon->count, attr.name check",
        [
            (
                "\treturn sprintf(buf, \"%d\\n\", temperature);\n"
                "}\n"
                "\n"
                "static ssize_t\n"
                "temp_crit_show(",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", temperature); /* COS17_R12_W2_THERMAL_HWMON_FIX */\n"
                "}\n"
                "\n"
                "static ssize_t\n"
                "temp_crit_show(",
            ),
            (
                "\tret = tz->ops->get_crit_temp(tz, &temperature);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn sprintf(buf, \"%d\\n\", temperature);",
                "\tif (!tz->ops || !tz->ops->get_crit_temp)\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\n"
                "\tret = tz->ops->get_crit_temp(tz, &temperature);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", temperature);",
            ),
            (
                "\t\tstrcpy(type, tz->type);",
                "\t\tstrlcpy(type, tz->type, sizeof(type));",
            ),
            (
                "\tint new_hwmon_device = 1;\n"
                "\tint result;\n",
                "\tint new_hwmon_device = 1;\n"
                "\tint result, idx;\n",
            ),
            (
                "\ttemp->tz = tz;\n"
                "\thwmon->count++;\n"
                "\n"
                "\tsnprintf(temp->temp_input.name, sizeof(temp->temp_input.name),\n"
                "\t\t \"temp%d_input\", hwmon->count);",
                "\ttemp->tz = tz;\n"
                "\tmutex_lock(&thermal_hwmon_list_lock);\n"
                "\thwmon->count++;\n"
                "\tidx = hwmon->count;\n"
                "\tmutex_unlock(&thermal_hwmon_list_lock);\n"
                "\n"
                "\tscnprintf(temp->temp_input.name, sizeof(temp->temp_input.name),\n"
                "\t\t \"temp%d_input\", idx);",
            ),
            (
                "\tif (thermal_zone_crit_temp_valid(tz)) {\n"
                "\t\tsnprintf(temp->temp_crit.name,\n"
                "\t\t\t\tsizeof(temp->temp_crit.name),\n"
                "\t\t\t\t\"temp%d_crit\", hwmon->count);",
                "\tif (thermal_zone_crit_temp_valid(tz)) {\n"
                "\t\tscnprintf(temp->temp_crit.name,\n"
                "\t\t\t\tsizeof(temp->temp_crit.name),\n"
                "\t\t\t\t\"temp%d_crit\", idx);",
            ),
            (
                "\tif (thermal_zone_crit_temp_valid(tz))\n"
                "\t\tdevice_remove_file(hwmon->device, &temp->temp_crit.attr);",
                "\tif (temp->temp_crit.attr.attr.name)\n"
                "\t\tdevice_remove_file(hwmon->device, &temp->temp_crit.attr);",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/thermal/thermal_sysfs.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/thermal_sysfs.c",
        "/* COS17_R12_W2_THERMAL_SYSFS_FIX */",
        "thermal_sysfs: NULL/OOB/overflow/scnprintf/stats group race fixes",
        [
            (
                "#include <linux/vmalloc.h>\n",
                "#include <linux/overflow.h> /* COS17_R12_W2_THERMAL_SYSFS_FIX */\n"
                "#include <linux/vmalloc.h>\n",
            ),
            (
                "\tint offset = 0, ret, i;",
                "\tint offset = 0, ret = 0, i;",
            ),
            (
                "\toffset += scnprintf(buf + offset, PAGE_SIZE - offset, \"algo_type %s\\n\",\n"
                "\t\t\t\ttz->governor->name);",
                "\toffset += scnprintf(buf + offset, PAGE_SIZE - offset, \"algo_type %s\\n\",\n"
                "\t\t\t\ttz->governor ? tz->governor->name : \"none\");",
            ),
            (
                "\tfor (i = 0; i < tz->trips; i++) {\n"
                "\t\tbuf_offset = scnprintf(buf_trip + buf_offset,\n"
                "\t\t\t\tbuf_size - buf_offset, \"%d \", i);",
                "\tfor (i = 0; i < tz->trips; i++) {\n"
                "\t\tbuf_offset += scnprintf(buf_trip + buf_offset,\n"
                "\t\t\t\tbuf_size - buf_offset, \"%d \", i);",
            ),
            (
                "\tbuf_cdev =  kzalloc(buf_size, GFP_KERNEL);\n"
                "\tbuf_cdev_upper = kzalloc(buf_size, GFP_KERNEL);\n"
                "\tbuf_cdev_lower = kzalloc(buf_size, GFP_KERNEL);\n"
                "\tfor (i = 0; i < tz->trips; i++) {\n"
                "\t\tbool first_entry = true;\n"
                "\n"
                "\t\tlist_for_each_entry(instance, &tz->thermal_instances, tz_node) {\n"
                "\t\t\tif (!instance->cdev || instance->trip != i)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tif (first_entry) {\n"
                "\t\t\t\tfirst_entry = false;\n"
                "\t\t\t\tbuf_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev + buf_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf_offset,\n"
                "\t\t\t\t\t\t\" %s\", instance->cdev->type);\n"
                "\t\t\t\tbuf1_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev_upper + buf1_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf1_offset,\n"
                "\t\t\t\t\t\t\" %d\", instance->upper);\n"
                "\t\t\t\tbuf2_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev_lower + buf2_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf2_offset,\n"
                "\t\t\t\t\t\t\" %d\", instance->lower);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tbuf_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev + buf_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf_offset,\n"
                "\t\t\t\t\t\t\"+%s\", instance->cdev->type);\n"
                "\t\t\t\tbuf1_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev_upper + buf1_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf1_offset,\n"
                "\t\t\t\t\t\t\"+%d\", instance->upper);\n"
                "\t\t\t\tbuf2_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev_lower + buf2_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf2_offset,\n"
                "\t\t\t\t\t\t\"+%d\", instance->lower);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}",
                "\tbuf_cdev = kzalloc(buf_size, GFP_KERNEL);\n"
                "\tbuf_cdev_upper = kzalloc(buf_size, GFP_KERNEL);\n"
                "\tbuf_cdev_lower = kzalloc(buf_size, GFP_KERNEL);\n"
                "\tif (!buf_cdev || !buf_cdev_upper || !buf_cdev_lower) {\n"
                "\t\tmutex_unlock(&tz->lock);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto config_exit;\n"
                "\t}\n"
                "\tfor (i = 0; i < tz->trips; i++) {\n"
                "\t\tbool first_entry = true;\n"
                "\n"
                "\t\tlist_for_each_entry(instance, &tz->thermal_instances, tz_node) {\n"
                "\t\t\tif (!instance->cdev || instance->trip != i)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tif (first_entry) {\n"
                "\t\t\t\tfirst_entry = false;\n"
                "\t\t\t\tbuf_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev + buf_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf_offset,\n"
                "\t\t\t\t\t\t\" %s\", instance->cdev->type);\n"
                "\t\t\t\tbuf1_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev_upper + buf1_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf1_offset,\n"
                "\t\t\t\t\t\t\" %lu\", instance->upper);\n"
                "\t\t\t\tbuf2_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev_lower + buf2_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf2_offset,\n"
                "\t\t\t\t\t\t\" %lu\", instance->lower);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tbuf_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev + buf_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf_offset,\n"
                "\t\t\t\t\t\t\"+%s\", instance->cdev->type);\n"
                "\t\t\t\tbuf1_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev_upper + buf1_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf1_offset,\n"
                "\t\t\t\t\t\t\"+%lu\", instance->upper);\n"
                "\t\t\t\tbuf2_offset += scnprintf(\n"
                "\t\t\t\t\t\tbuf_cdev_lower + buf2_offset,\n"
                "\t\t\t\t\t\tbuf_size - buf2_offset,\n"
                "\t\t\t\t\t\t\"+%lu\", instance->lower);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tsnprintf(name, sizeof(name), \"%s\", buf);",
                "\tscnprintf(name, sizeof(name), \"%s\", buf);",
            ),
            (
                "\treturn sprintf(buf, \"%s\\n\", tz->governor->name);",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\",\n"
                "\t\t\t tz->governor ? tz->governor->name : \"none\");",
            ),
            (
                "\tfor (count = 0; count < tz->trips && !passive; count++) {\n"
                "\t\ttz->ops->get_trip_type(tz, count, &trip_type);\n"
                "\n"
                "\t\tif (trip_type == THERMAL_TRIP_PASSIVE)\n"
                "\t\t\tpassive = 1;\n"
                "\t}",
                "\tfor (count = 0; count < tz->trips && !passive; count++) {\n"
                "\t\tif (!tz->ops->get_trip_type(tz, count, &trip_type) &&\n"
                "\t\t    trip_type == THERMAL_TRIP_PASSIVE)\n"
                "\t\t\tpassive = 1;\n"
                "\t}",
            ),
            (
                "\tmutex_lock(&cdev->lock);\n"
                "\tinstance = list_first_entry(&cdev->thermal_instances,\n"
                "\t\t\ttypeof(*instance), cdev_node);\n"
                "\tinstance->target = state;",
                "\tmutex_lock(&cdev->lock);\n"
                "\tif (list_empty(&cdev->thermal_instances)) {\n"
                "\t\tmutex_unlock(&cdev->lock);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\tinstance = list_first_entry(&cdev->thermal_instances,\n"
                "\t\t\ttypeof(*instance), cdev_node);\n"
                "\tinstance->target = state;",
            ),
            (
                "static const struct attribute_group *cooling_device_attr_groups[] = {\n"
                "\t&cooling_device_attr_group,\n"
                "\tNULL, /* Space allocated for cooling_device_stats_attr_group */\n"
                "\tNULL,\n"
                "};",
                "static const struct attribute_group *cooling_device_no_stats_attr_groups[] = {\n"
                "\t&cooling_device_attr_group,\n"
                "\tNULL,\n"
                "};\n"
                "\n"
                "static const struct attribute_group *cooling_device_attr_groups[] = {\n"
                "\t&cooling_device_attr_group,\n"
                "\tNULL, /* Space allocated for cooling_device_stats_attr_group */\n"
                "\tNULL,\n"
                "};",
            ),
            (
                "\tif (stats->state == new_state)\n"
                "\t\tgoto unlock;\n"
                "\n"
                "\tupdate_time_in_state(stats);\n"
                "\tstats->trans_table[stats->state * stats->max_states + new_state]++;",
                "\tif (stats->state == new_state ||\n"
                "\t    new_state >= stats->max_states ||\n"
                "\t    stats->state >= stats->max_states)\n"
                "\t\tgoto unlock;\n"
                "\n"
                "\tupdate_time_in_state(stats);\n"
                "\tstats->trans_table[stats->state * stats->max_states + new_state]++;",
            ),
            (
                "\tfor (i = 0; i < stats->max_states; i++) {\n"
                "\t\tlen += sprintf(buf + len, \"state%u\\t%llu\\n\", i,\n"
                "\t\t\t       ktime_to_ms(stats->time_in_state[i]));\n"
                "\t}",
                "\tfor (i = 0; i < stats->max_states; i++) {\n"
                "\t\tif (len >= PAGE_SIZE - 1)\n"
                "\t\t\tbreak;\n"
                "\t\tlen += scnprintf(buf + len, PAGE_SIZE - len,\n"
                "\t\t\t\t \"state%u\\t%llu\\n\", i,\n"
                "\t\t\t\t ktime_to_ms(stats->time_in_state[i]));\n"
                "\t}",
            ),
            (
                "\tmemset(stats->trans_table, 0,\n"
                "\t       states * states * sizeof(*stats->trans_table));",
                "\tmemset(stats->trans_table, 0,\n"
                "\t       (size_t)states * (size_t)states * sizeof(*stats->trans_table));",
            ),
            (
                "\tlen += snprintf(buf + len, PAGE_SIZE - len, \" From  :    To\\n\");\n"
                "\tlen += snprintf(buf + len, PAGE_SIZE - len, \"       : \");\n"
                "\tfor (i = 0; i < stats->max_states; i++) {\n"
                "\t\tif (len >= PAGE_SIZE)\n"
                "\t\t\tbreak;\n"
                "\t\tlen += snprintf(buf + len, PAGE_SIZE - len, \"state%2u  \", i);\n"
                "\t}\n"
                "\tif (len >= PAGE_SIZE)\n"
                "\t\treturn PAGE_SIZE;\n"
                "\n"
                "\tlen += snprintf(buf + len, PAGE_SIZE - len, \"\\n\");\n"
                "\n"
                "\tfor (i = 0; i < stats->max_states; i++) {\n"
                "\t\tif (len >= PAGE_SIZE)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tlen += snprintf(buf + len, PAGE_SIZE - len, \"state%2u:\", i);\n"
                "\n"
                "\t\tfor (j = 0; j < stats->max_states; j++) {\n"
                "\t\t\tif (len >= PAGE_SIZE)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tlen += snprintf(buf + len, PAGE_SIZE - len, \"%8u \",\n"
                "\t\t\t\tstats->trans_table[i * stats->max_states + j]);\n"
                "\t\t}\n"
                "\t\tif (len >= PAGE_SIZE)\n"
                "\t\t\tbreak;\n"
                "\t\tlen += snprintf(buf + len, PAGE_SIZE - len, \"\\n\");\n"
                "\t}\n"
                "\n"
                "\tif (len >= PAGE_SIZE) {\n"
                "\t\tpr_warn_once(\"Thermal transition table exceeds PAGE_SIZE. Disabling\\n\");\n"
                "\t\treturn -EFBIG;\n"
                "\t}",
                "\tlen += scnprintf(buf + len, PAGE_SIZE - len, \" From  :    To\\n\");\n"
                "\tlen += scnprintf(buf + len, PAGE_SIZE - len, \"       : \");\n"
                "\tfor (i = 0; i < stats->max_states; i++) {\n"
                "\t\tif (len >= PAGE_SIZE - 1)\n"
                "\t\t\tbreak;\n"
                "\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, \"state%2u  \", i);\n"
                "\t}\n"
                "\tif (len >= PAGE_SIZE - 1) {\n"
                "\t\tpr_warn_once(\"Thermal transition table exceeds PAGE_SIZE. Disabling\\n\");\n"
                "\t\treturn -EFBIG;\n"
                "\t}\n"
                "\n"
                "\tlen += scnprintf(buf + len, PAGE_SIZE - len, \"\\n\");\n"
                "\n"
                "\tfor (i = 0; i < stats->max_states; i++) {\n"
                "\t\tif (len >= PAGE_SIZE - 1)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, \"state%2u:\", i);\n"
                "\n"
                "\t\tfor (j = 0; j < stats->max_states; j++) {\n"
                "\t\t\tif (len >= PAGE_SIZE - 1)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, \"%8u \",\n"
                "\t\t\t\tstats->trans_table[i * stats->max_states + j]);\n"
                "\t\t}\n"
                "\t\tif (len >= PAGE_SIZE - 1)\n"
                "\t\t\tbreak;\n"
                "\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, \"\\n\");\n"
                "\t}\n"
                "\n"
                "\tif (len >= PAGE_SIZE - 1) {\n"
                "\t\tpr_warn_once(\"Thermal transition table exceeds PAGE_SIZE. Disabling\\n\");\n"
                "\t\treturn -EFBIG;\n"
                "\t}",
            ),
            (
                "static void cooling_device_stats_setup(struct thermal_cooling_device *cdev)\n"
                "{\n"
                "\tconst struct attribute_group *stats_attr_group = NULL;\n"
                "\tstruct cooling_dev_stats *stats;\n"
                "\tunsigned long states;\n"
                "\tint var;\n"
                "\n"
                "\tif (cdev->ops->get_max_state(cdev, &states))\n"
                "\t\tgoto out;\n"
                "\n"
                "\tstates++; /* Total number of states is highest state + 1 */\n"
                "\n"
                "\tvar = sizeof(*stats);\n"
                "\tvar += sizeof(*stats->time_in_state) * states;\n"
                "\tvar += sizeof(*stats->trans_table) * states * states;\n"
                "\n"
                "\tstats = vzalloc(var);\n"
                "\tif (!stats)\n"
                "\t\tgoto out;\n"
                "\n"
                "\tstats->time_in_state = (ktime_t *)(stats + 1);\n"
                "\tstats->trans_table = (unsigned int *)(stats->time_in_state + states);\n"
                "\tcdev->stats = stats;\n"
                "\tstats->last_time = ktime_get();\n"
                "\tstats->max_states = states;\n"
                "\n"
                "\tspin_lock_init(&stats->lock);\n"
                "\n"
                "\tstats_attr_group = &cooling_device_stats_attr_group;\n"
                "\n"
                "out:\n"
                "\t/* Fill the empty slot left in cooling_device_attr_groups */\n"
                "\tvar = ARRAY_SIZE(cooling_device_attr_groups) - 2;\n"
                "\tcooling_device_attr_groups[var] = stats_attr_group;\n"
                "}",
                "static bool cooling_device_stats_setup(struct thermal_cooling_device *cdev)\n"
                "{\n"
                "\tstruct cooling_dev_stats *stats;\n"
                "\tunsigned long states;\n"
                "\tsize_t var, time_bytes, trans_cnt, trans_bytes;\n"
                "\n"
                "\tif (cdev->ops->get_max_state(cdev, &states) || states == ULONG_MAX)\n"
                "\t\treturn false;\n"
                "\n"
                "\tstates++; /* Total number of states is highest state + 1 */\n"
                "\n"
                "\tif (check_mul_overflow(sizeof(*stats->time_in_state),\n"
                "\t\t\t       (size_t)states, &time_bytes) ||\n"
                "\t    check_mul_overflow((size_t)states, (size_t)states, &trans_cnt) ||\n"
                "\t    check_mul_overflow(sizeof(*stats->trans_table),\n"
                "\t\t\t       trans_cnt, &trans_bytes) ||\n"
                "\t    check_add_overflow(sizeof(*stats), time_bytes, &var) ||\n"
                "\t    check_add_overflow(var, trans_bytes, &var) ||\n"
                "\t    var > (64UL << 20))\n"
                "\t\treturn false;\n"
                "\n"
                "\tstats = vzalloc(var);\n"
                "\tif (!stats)\n"
                "\t\treturn false;\n"
                "\n"
                "\tstats->time_in_state = (ktime_t *)(stats + 1);\n"
                "\tstats->trans_table = (unsigned int *)(stats->time_in_state + states);\n"
                "\tcdev->stats = stats;\n"
                "\tstats->last_time = ktime_get();\n"
                "\tstats->max_states = states;\n"
                "\n"
                "\tspin_lock_init(&stats->lock);\n"
                "\tcooling_device_attr_groups[ARRAY_SIZE(cooling_device_attr_groups) - 2] =\n"
                "\t\t&cooling_device_stats_attr_group;\n"
                "\n"
                "\treturn true;\n"
                "}",
            ),
            (
                "static inline void\n"
                "cooling_device_stats_setup(struct thermal_cooling_device *cdev) {}\n"
                "static inline void\n"
                "cooling_device_stats_destroy(struct thermal_cooling_device *cdev) {}\n"
                "\n"
                "#endif /* CONFIG_THERMAL_STATISTICS */\n"
                "\n"
                "void thermal_cooling_device_setup_sysfs(struct thermal_cooling_device *cdev)\n"
                "{\n"
                "\tcooling_device_stats_setup(cdev);\n"
                "\tcdev->device.groups = cooling_device_attr_groups;\n"
                "}",
                "static inline bool\n"
                "cooling_device_stats_setup(struct thermal_cooling_device *cdev)\n"
                "{\n"
                "\treturn false;\n"
                "}\n"
                "static inline void\n"
                "cooling_device_stats_destroy(struct thermal_cooling_device *cdev) {}\n"
                "\n"
                "#endif /* CONFIG_THERMAL_STATISTICS */\n"
                "\n"
                "void thermal_cooling_device_setup_sysfs(struct thermal_cooling_device *cdev)\n"
                "{\n"
                "\tif (cooling_device_stats_setup(cdev))\n"
                "\t\tcdev->device.groups = cooling_device_attr_groups;\n"
                "\telse\n"
                "\t\tcdev->device.groups = cooling_device_no_stats_attr_groups;\n"
                "}",
            ),
            (
                "\tret = kstrtoint(buf, 0, &weight);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
                "\tret = kstrtoint(buf, 0, &weight);\n"
                "\tif (ret || weight < 0)\n"
                "\t\treturn ret ? ret : -EINVAL;",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/thermal/tsens-calib.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/tsens-calib.c",
        "/* COS17_R12_W2_TSENS_CALIB_FIX */",
        "tsens-calib: zero-init p1/p2 arrays and bound num_sensors",
        [
            (
                "static void compute_intercept_slope(struct tsens_device *tmdev, u32 *p1,\n"
                "\tu32 *p2, u32 mode)\n"
                "{\n"
                "\tint i;\n"
                "\tint num, den;\n"
                "\n"
                "\tfor (i = 0; i < tmdev->ctrl_data->num_sensors; i++) {",
                "static void compute_intercept_slope(struct tsens_device *tmdev, u32 *p1,\n"
                "\tu32 *p2, u32 mode, u32 max_sensors)\n"
                "{\n"
                "\tu32 count; /* COS17_R12_W2_TSENS_CALIB_FIX */\n"
                "\tint i;\n"
                "\tint num, den;\n"
                "\n"
                "\tcount = min_t(u32, tmdev->ctrl_data->num_sensors, max_sensors);\n"
                "\tcount = min_t(u32, count, TSENS_MAX_SENSORS);\n"
                "\tfor (i = 0; i < count; i++) {",
            ),
            (
                "\tu32 p1[TSENS_NUM_SENSORS_8937], p2[TSENS_NUM_SENSORS_8937];",
                "\tu32 p1[TSENS_NUM_SENSORS_8937] = { 0 };\n"
                "\tu32 p2[TSENS_NUM_SENSORS_8937] = { 0 };",
            ),
            (
                "\tcompute_intercept_slope(tmdev, p1, p2, mode);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "int calibrate_405(",
                "\tcompute_intercept_slope(tmdev, p1, p2, mode, TSENS_NUM_SENSORS_8937);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "int calibrate_405(",
            ),
            (
                "\tu32 p1[TSENS_NUM_SENSORS_405], p2[TSENS_NUM_SENSORS_405];",
                "\tu32 p1[TSENS_NUM_SENSORS_405] = { 0 };\n"
                "\tu32 p2[TSENS_NUM_SENSORS_405] = { 0 };",
            ),
            (
                "\tcompute_intercept_slope(tmdev, p1, p2, mode);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "MODULE_LICENSE(",
                "\tcompute_intercept_slope(tmdev, p1, p2, mode, TSENS_NUM_SENSORS_405);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "MODULE_LICENSE(",
            ),
        ],
    )

    # =========================================================================
    # 14. drivers/thermal/tsens-dbg.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/tsens-dbg.c",
        "/* COS17_R12_W2_TSENS_DBG_FIX */",
        "tsens-dbg: fix NULL dbg_func deref, OOB sensor id, local sscanf parse",
        [
            (
                "\treturn snprintf(buf, PAGE_SIZE,\n"
                "\t\t\"Zone =%d th1=%d th2=%d\\n\", tmdev->mtcsys.zone_mtc,",
                "\treturn scnprintf(buf, PAGE_SIZE, /* COS17_R12_W2_TSENS_DBG_FIX */\n"
                "\t\t\"Zone =%d th1=%d th2=%d\\n\", tmdev->mtcsys.zone_mtc,",
            ),
            (
                "\tint ret;\n"
                "\tstruct tsens_device *tmdev = NULL;\n"
                "\n"
                "\ttmdev = tsens_controller_is_present();\n"
                "\tif (!tmdev) {\n"
                "\t\tpr_err(\"No TSENS controller present\\n\");\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\t}\n"
                "\n"
                "\tret = sscanf(buf, \"%d %d %d\", &tmdev->mtcsys.zone_mtc,\n"
                "\t\t\t\t&tmdev->mtcsys.th1, &tmdev->mtcsys.th2);\n"
                "\n"
                "\tif (ret != TSENS_ZONEMASK_PARAMS) {\n"
                "\t\tpr_err(\"Invalid command line arguments\\n\");\n"
                "\t\tcount = -EINVAL;\n"
                "\t} else {\n"
                "\t\tpr_debug(\"store zone_mtc=%d th1=%d th2=%d\\n\",\n"
                "\t\t\t\ttmdev->mtcsys.zone_mtc,\n"
                "\t\t\t\ttmdev->mtcsys.th1, tmdev->mtcsys.th2);\n"
                "\t\tret = tsens_set_mtc_zone_sw_mask(tmdev->mtcsys.zone_mtc,\n"
                "\t\t\t\t\ttmdev->mtcsys.th1, tmdev->mtcsys.th2);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"Invalid command line arguments\\n\");\n"
                "\t\t\tcount = -EINVAL;\n"
                "\t\t}\n"
                "\t}",
                "\tint ret, zone, th1, th2;\n"
                "\tstruct tsens_device *tmdev = NULL;\n"
                "\n"
                "\ttmdev = tsens_controller_is_present();\n"
                "\tif (!tmdev) {\n"
                "\t\tpr_err(\"No TSENS controller present\\n\");\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\t}\n"
                "\n"
                "\tret = sscanf(buf, \"%d %d %d\", &zone, &th1, &th2);\n"
                "\n"
                "\tif (ret != TSENS_ZONEMASK_PARAMS) {\n"
                "\t\tpr_err(\"Invalid command line arguments\\n\");\n"
                "\t\tcount = -EINVAL;\n"
                "\t} else {\n"
                "\t\tpr_debug(\"store zone_mtc=%d th1=%d th2=%d\\n\",\n"
                "\t\t\t\tzone, th1, th2);\n"
                "\t\tret = tsens_set_mtc_zone_sw_mask(zone, th1, th2);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"Invalid command line arguments\\n\");\n"
                "\t\t\tcount = -EINVAL;\n"
                "\t\t} else {\n"
                "\t\t\ttmdev->mtcsys.zone_mtc = zone;\n"
                "\t\t\ttmdev->mtcsys.th1 = th1;\n"
                "\t\t\ttmdev->mtcsys.th2 = th2;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\treturn snprintf(buf, PAGE_SIZE,\n"
                "\t\t\"Log[0]=%d\\nLog[1]=%d\\nLog[2]=%d\\nLog[3]=%d\\nLog[4]=%d\\nLog[5]=%d\\n\",",
                "\treturn scnprintf(buf, PAGE_SIZE,\n"
                "\t\t\"Log[0]=%d\\nLog[1]=%d\\nLog[2]=%d\\nLog[3]=%d\\nLog[4]=%d\\nLog[5]=%d\\n\",",
            ),
            (
                "\treturn snprintf(buf, PAGE_SIZE,\n"
                "\t\t\"Cool = %d\\nYellow = %d\\nRed = %d\\n\",",
                "\treturn scnprintf(buf, PAGE_SIZE,\n"
                "\t\t\"Cool = %d\\nYellow = %d\\nRed = %d\\n\",",
            ),
            (
                "\ttmdev = data;\n"
                "\tver_major = tmdev->ctrl_data->ver_major;",
                "\tif (!data || !data->ctrl_data || !data->pdev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = data;\n"
                "\tver_major = tmdev->ctrl_data->ver_major;",
            ),
            (
                "\tif (!data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_debug(\"%d %d\\n\", id, dbg_type);\n"
                "\ttmdev = data;\n"
                "\tsensor = &tmdev->sensor[id];\n"
                "\tidx = tmdev->tsens_dbg.sensor_dbg_info[sensor->hw_id].idx;\n"
                "\ttmdev->tsens_dbg.sensor_dbg_info[sensor->hw_id].temp[idx%10] = *temp;\n"
                "\ttmdev->tsens_dbg.sensor_dbg_info[sensor->hw_id].time_stmp[idx%10] =\n"
                "\t\t\t\t\tsched_clock();",
                "\tif (!data || !temp || id >= TSENS_MAX_SENSORS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_debug(\"%d %d\\n\", id, dbg_type);\n"
                "\ttmdev = data;\n"
                "\tsensor = &tmdev->sensor[id];\n"
                "\tif (sensor->hw_id >= TSENS_MAX_SENSORS)\n"
                "\t\treturn -EINVAL;\n"
                "\tidx = tmdev->tsens_dbg.sensor_dbg_info[sensor->hw_id].idx;\n"
                "\ttmdev->tsens_dbg.sensor_dbg_info[sensor->hw_id].temp[idx % DEBUG_SIZE] = *temp;\n"
                "\ttmdev->tsens_dbg.sensor_dbg_info[sensor->hw_id].time_stmp[idx % DEBUG_SIZE] =\n"
                "\t\t\t\t\tsched_clock();",
            ),
            (
                "\ttmdev->tsens_dbg.irq_time_stmp[idx%10] =",
                "\ttmdev->tsens_dbg.irq_time_stmp[idx % DEBUG_SIZE] =",
            ),
            (
                "\tif (!data)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_debug(\"%d %d\\n\", id, dbg_type);\n"
                "\ttmdev = data;\n"
                "\tcontroller_id_addr = TSENS_CONTROLLER_ID(tmdev->tsens_tm_addr);",
                "\tif (!data || !data->tsens_tm_addr || !data->tsens_srot_addr)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_debug(\"%d %d\\n\", id, dbg_type);\n"
                "\ttmdev = data;\n"
                "\tcontroller_id_addr = TSENS_CONTROLLER_ID(tmdev->tsens_tm_addr);",
            ),
            (
                "int tsens2xxx_dbg(struct tsens_device *data, u32 id, u32 dbg_type, int *val)\n"
                "{\n"
                "\tif (dbg_type >= TSENS_DBG_LOG_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdbg_arr[dbg_type].dbg_func(data, id, dbg_type, val);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "int tsens2xxx_dbg(struct tsens_device *data, u32 id, u32 dbg_type, int *val)\n"
                "{\n"
                "\tif (dbg_type >= ARRAY_SIZE(dbg_arr) || !dbg_arr[dbg_type].dbg_func)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn dbg_arr[dbg_type].dbg_func(data, id, dbg_type, val);\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 15. drivers/thermal/tsens-mtc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/tsens-mtc.c",
        "/* COS17_R12_W2_TSENS_MTC_FIX */",
        "tsens-mtc: fix zone off-by-one, lock tsens_device_list, and NULL pointer checks",
        [
            (
                "struct tsens_device *tsens_controller_is_present(void)\n"
                "{\n"
                "\tstruct tsens_device *tmdev_chip = NULL;\n"
                "\n"
                "\tif (list_empty(&tsens_device_list)) {\n"
                "\t\tpr_err(\"%s: TSENS controller not available\\n\", __func__);\n"
                "\t\treturn tmdev_chip;\n"
                "\t}\n"
                "\n"
                "\tlist_for_each_entry(tmdev_chip, &tsens_device_list, list)\n"
                "\t\treturn tmdev_chip;\n"
                "\n"
                "\treturn tmdev_chip;\n"
                "}",
                "struct tsens_device *tsens_controller_is_present(void)\n"
                "{\n"
                "\tstruct tsens_device *tmdev_chip = NULL;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&tsens_device_list_lock, flags);\n"
                "\tif (list_empty(&tsens_device_list)) {\n"
                "\t\tspin_unlock_irqrestore(&tsens_device_list_lock, flags);\n"
                "\t\tpr_err(\"%s: TSENS controller not available\\n\", __func__);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tlist_for_each_entry(tmdev_chip, &tsens_device_list, list)\n"
                "\t\tbreak;\n"
                "\tspin_unlock_irqrestore(&tsens_device_list_lock, flags);\n"
                "\n"
                "\treturn tmdev_chip;\n"
                "}",
            ),
            (
                "\tif (zone > TSENS_NUM_MTC_ZONES_SUPPORT)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tsens_controller_is_present();\n"
                "\tif (!tmdev) {\n"
                "\t\tpr_err(\"No TSENS controller present\\n\");\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\t}\n"
                "\n"
                "\tsensor_addr = TSENS_TM_MTC_ZONE0_SW_MASK_ADDR(tmdev->tsens_tm_addr);",
                "\tif (zone >= TSENS_NUM_MTC_ZONES_SUPPORT) /* COS17_R12_W2_TSENS_MTC_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tsens_controller_is_present();\n"
                "\tif (!tmdev || !tmdev->tsens_tm_addr) {\n"
                "\t\tpr_err(\"No TSENS controller present\\n\");\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\t}\n"
                "\n"
                "\tsensor_addr = TSENS_TM_MTC_ZONE0_SW_MASK_ADDR(tmdev->tsens_tm_addr);",
            ),
            (
                "\tif (zone > TSENS_NUM_MTC_ZONES_SUPPORT)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tsens_controller_is_present();\n"
                "\tif (!tmdev) {\n"
                "\t\tpr_err(\"No TSENS controller present\\n\");\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\t}\n"
                "\n"
                "\tver_major = tmdev->ctrl_data->ver_major;\n"
                "\tver_minor = tmdev->ctrl_data->ver_minor;\n"
                "\n"
                "\tif (ver_major == 1 && ver_minor == 4) {\n"
                "\t\tsensor_addr = TSENS_TM_MTC_ZONE0_SW_MASK_ADDR_V14",
                "\tif (zone >= TSENS_NUM_MTC_ZONES_SUPPORT)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tsens_controller_is_present();\n"
                "\tif (!tmdev || !tmdev->ctrl_data || !tmdev->tsens_tm_addr) {\n"
                "\t\tpr_err(\"No TSENS controller present\\n\");\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\t}\n"
                "\n"
                "\tver_major = tmdev->ctrl_data->ver_major;\n"
                "\tver_minor = tmdev->ctrl_data->ver_minor;\n"
                "\n"
                "\tif (ver_major == 1 && ver_minor == 4) {\n"
                "\t\tsensor_addr = TSENS_TM_MTC_ZONE0_SW_MASK_ADDR_V14",
            ),
            (
                "\tif (zone > TSENS_NUM_MTC_ZONES_SUPPORT)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tsens_controller_is_present();\n"
                "\tif (!tmdev) {\n"
                "\t\tpr_err(\"No TSENS controller present\\n\");\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\t}\n"
                "\n"
                "\tver_major = tmdev->ctrl_data->ver_major;\n"
                "\tver_minor = tmdev->ctrl_data->ver_minor;\n"
                "\n"
                "\tif (ver_major == 1 && ver_minor == 4)\n"
                "\t\tsensor_addr = TSENS_TM_MTC_ZONE0_LOG_V14(tmdev->tsens_tm_addr);",
                "\tif (zone >= TSENS_NUM_MTC_ZONES_SUPPORT || !zone_log)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tsens_controller_is_present();\n"
                "\tif (!tmdev || !tmdev->ctrl_data || !tmdev->tsens_tm_addr) {\n"
                "\t\tpr_err(\"No TSENS controller present\\n\");\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\t}\n"
                "\n"
                "\tver_major = tmdev->ctrl_data->ver_major;\n"
                "\tver_minor = tmdev->ctrl_data->ver_minor;\n"
                "\n"
                "\tif (ver_major == 1 && ver_minor == 4)\n"
                "\t\tsensor_addr = TSENS_TM_MTC_ZONE0_LOG_V14(tmdev->tsens_tm_addr);",
            ),
            (
                "\tif (zone > TSENS_NUM_MTC_ZONES_SUPPORT)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tsens_controller_is_present();\n"
                "\tif (!tmdev) {\n"
                "\t\tpr_err(\"No TSENS controller present\\n\");\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\t}\n"
                "\n"
                "\tsensor_addr = TSENS_TM_MTC_ZONE0_HISTORY(tmdev->tsens_tm_addr);",
                "\tif (zone >= TSENS_NUM_MTC_ZONES_SUPPORT || !zone_hist)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tsens_controller_is_present();\n"
                "\tif (!tmdev || !tmdev->tsens_tm_addr) {\n"
                "\t\tpr_err(\"No TSENS controller present\\n\");\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\t}\n"
                "\n"
                "\tsensor_addr = TSENS_TM_MTC_ZONE0_HISTORY(tmdev->tsens_tm_addr);",
            ),
        ],
    )

    # =========================================================================
    # 16. drivers/thermal/tsens1xxx.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/tsens1xxx.c",
        "/* COS17_R12_W2_TSENS1XXX_FIX */",
        "tsens1xxx: div0 slope guard, hw_id bounds, IS_ERR_OR_NULL, signed temp",
        [
            (
                "\tnum = (adc_code * SLOPE_FACTOR) - sensor->offset;\n"
                "\tden = sensor->slope;\n"
                "\n"
                "\tif (num > 0)",
                "\tnum = (adc_code * SLOPE_FACTOR) - sensor->offset; /* COS17_R12_W2_TSENS1XXX_FIX */\n"
                "\tden = sensor->slope;\n"
                "\tif (!den)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (num > 0)",
            ),
            (
                "\tif (!sensor)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = sensor->tmdev;\n"
                "\n"
                "\ttrdy_addr = TSENS_TRDY_ADDR(tmdev->tsens_tm_addr);",
                "\tif (!sensor || !temp || !sensor->tmdev ||\n"
                "\t    sensor->hw_id >= TSENS_MAX_SENSORS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = sensor->tmdev;\n"
                "\n"
                "\ttrdy_addr = TSENS_TRDY_ADDR(tmdev->tsens_tm_addr);",
            ),
            (
                "\ttmdev = tm_sensor->tmdev;\n"
                "\tif (!tmdev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlo_code = TSENS_THRESHOLD_MIN_CODE;",
                "\ttmdev = tm_sensor->tmdev;\n"
                "\tif (!tmdev || tm_sensor->hw_id >= TSENS_MAX_SENSORS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlo_code = TSENS_THRESHOLD_MIN_CODE;",
            ),
            (
                "\tint high_code, low_code, rc = 0;\n"
                "\n"
                "\tif (!tm_sensor)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tm_sensor->tmdev;\n"
                "\tif (!tmdev)\n"
                "\t\treturn -EINVAL;",
                "\tint high_code, low_code, rc = 0;\n"
                "\tint orig_high = high_temp, orig_low = low_temp;\n"
                "\n"
                "\tif (!tm_sensor)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tm_sensor->tmdev;\n"
                "\tif (!tmdev || tm_sensor->hw_id >= TSENS_MAX_SENSORS)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (high_temp != INT_MAX) {\n"
                "\t\trc = tsens_tz_activate_trip_type(tm_sensor,\n"
                "\t\t\t\tTSENS_TRIP_CONFIGURABLE_HI,\n"
                "\t\t\t\tTHERMAL_DEVICE_ENABLED);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"trip high enable error :%d\\n\", rc);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\trc = tsens_tz_activate_trip_type(tm_sensor,\n"
                "\t\t\t\tTSENS_TRIP_CONFIGURABLE_HI,\n"
                "\t\t\t\tTHERMAL_DEVICE_DISABLED);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"trip high disable error :%d\\n\", rc);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (low_temp != INT_MIN) {",
                "\tif (orig_high != INT_MAX) {\n"
                "\t\trc = tsens_tz_activate_trip_type(tm_sensor,\n"
                "\t\t\t\tTSENS_TRIP_CONFIGURABLE_HI,\n"
                "\t\t\t\tTHERMAL_DEVICE_ENABLED);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"trip high enable error :%d\\n\", rc);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\trc = tsens_tz_activate_trip_type(tm_sensor,\n"
                "\t\t\t\tTSENS_TRIP_CONFIGURABLE_HI,\n"
                "\t\t\t\tTHERMAL_DEVICE_DISABLED);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"trip high disable error :%d\\n\", rc);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (orig_low != INT_MIN) {",
            ),
            (
                "\tunsigned int i, status, threshold, temp, th_temp;",
                "\tunsigned int i, status, threshold;\n"
                "\tint temp, th_temp;",
            ),
            (
                "\tfor (i = 0; i < tm->ctrl_data->num_sensors; i++) {\n"
                "\t\tbool upper_thr = false, lower_thr = false;\n"
                "\n"
                "\t\tif (IS_ERR(tm->sensor[i].tzd))\n"
                "\t\t\tcontinue;",
                "\tfor (i = 0; i < tm->ctrl_data->num_sensors && i < TSENS_MAX_SENSORS; i++) {\n"
                "\t\tbool upper_thr = false, lower_thr = false;\n"
                "\n"
                "\t\tif (IS_ERR_OR_NULL(tm->sensor[i].tzd))\n"
                "\t\t\tcontinue;",
            ),
            (
                "\tsensor_en = ((1 << sensor_id) & srot_val);",
                "\tif (sensor_id >= 32)\n"
                "\t\treturn 0;\n"
                "\tsensor_en = ((1U << sensor_id) & srot_val);",
            ),
        ],
    )

    # =========================================================================
    # 17. drivers/thermal/tsens2xxx.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/tsens2xxx.c",
        "/* COS17_R12_W2_TSENS2XXX_FIX */",
        "tsens2xxx: shift UB, IS_ERR_OR_NULL, signed temp, trip code separation",
        [
            (
                "#include <linux/vmalloc.h>\n",
                "#include <linux/bitops.h> /* COS17_R12_W2_TSENS2XXX_FIX */\n"
                "#include <linux/vmalloc.h>\n",
            ),
            (
                "#define TSENS_TM_UPPER_INT_SET(n)\t\t(1 << (n + 16))",
                "#define TSENS_TM_UPPER_INT_SET(n)\t\t(1U << ((n) + 16))",
            ),
            (
                "\tif (!sensor)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = sensor->tmdev;\n"
                "\tsensor_addr = TSENS_TM_SN_STATUS(tmdev->tsens_tm_addr);",
                "\tif (!sensor || !temp || !sensor->tmdev ||\n"
                "\t    sensor->hw_id >= TSENS_MAX_SENSORS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = sensor->tmdev;\n"
                "\tsensor_addr = TSENS_TM_SN_STATUS(tmdev->tsens_tm_addr);",
            ),
            (
                "\tif (!sensor)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = sensor->tmdev;\n"
                "\taddr = TSENS_TM_0C_INT_STATUS(tmdev->tsens_tm_addr);",
                "\tif (!sensor || !status || !sensor->tmdev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = sensor->tmdev;\n"
                "\taddr = TSENS_TM_0C_INT_STATUS(tmdev->tsens_tm_addr);",
            ),
            (
                "\ttmdev = tm_sensor->tmdev;\n"
                "\tif (!tmdev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\n"
                "\tmask = (tm_sensor->hw_id);\n"
                "\tswitch (trip) {\n"
                "\tcase THERMAL_TRIP_CRITICAL:\n"
                "\t\ttmdev->sensor[tm_sensor->hw_id].thr_state.crit_th_state = mode;\n"
                "\t\treg_cntl = readl_relaxed(TSENS_TM_CRITICAL_INT_MASK\n"
                "\t\t\t\t\t\t(tmdev->tsens_tm_addr));\n"
                "\t\tif (mode == THERMAL_DEVICE_DISABLED)\n"
                "\t\t\twritel_relaxed(reg_cntl | (1 << mask),\n"
                "\t\t\t\t(TSENS_TM_CRITICAL_INT_MASK\n"
                "\t\t\t\t(tmdev->tsens_tm_addr)));\n"
                "\t\telse\n"
                "\t\t\twritel_relaxed(reg_cntl & ~(1 << mask),\n"
                "\t\t\t\t(TSENS_TM_CRITICAL_INT_MASK\n"
                "\t\t\t\t(tmdev->tsens_tm_addr)));",
                "\ttmdev = tm_sensor->tmdev;\n"
                "\tif (!tmdev || tm_sensor->hw_id >= TSENS_MAX_SENSORS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmask = (tm_sensor->hw_id);\n"
                "\tswitch (trip) {\n"
                "\tcase THERMAL_TRIP_CRITICAL:\n"
                "\t\ttmdev->sensor[tm_sensor->hw_id].thr_state.crit_th_state = mode;\n"
                "\t\treg_cntl = readl_relaxed(TSENS_TM_CRITICAL_INT_MASK\n"
                "\t\t\t\t\t\t(tmdev->tsens_tm_addr));\n"
                "\t\tif (mode == THERMAL_DEVICE_DISABLED)\n"
                "\t\t\twritel_relaxed(reg_cntl | (1U << mask),\n"
                "\t\t\t\t(TSENS_TM_CRITICAL_INT_MASK\n"
                "\t\t\t\t(tmdev->tsens_tm_addr)));\n"
                "\t\telse\n"
                "\t\t\twritel_relaxed(reg_cntl & ~(1U << mask),\n"
                "\t\t\t\t(TSENS_TM_CRITICAL_INT_MASK\n"
                "\t\t\t\t(tmdev->tsens_tm_addr)));",
            ),
            (
                "\t\tif (mode == THERMAL_DEVICE_DISABLED)\n"
                "\t\t\twritel_relaxed(reg_cntl | (1 << mask),\n"
                "\t\t\t(TSENS_TM_UPPER_LOWER_INT_MASK\n"
                "\t\t\t\t\t\t(tmdev->tsens_tm_addr)));\n"
                "\t\telse\n"
                "\t\t\twritel_relaxed(reg_cntl & ~(1 << mask),\n"
                "\t\t\t(TSENS_TM_UPPER_LOWER_INT_MASK\n"
                "\t\t\t\t\t\t(tmdev->tsens_tm_addr)));",
                "\t\tif (mode == THERMAL_DEVICE_DISABLED)\n"
                "\t\t\twritel_relaxed(reg_cntl | (1U << mask),\n"
                "\t\t\t(TSENS_TM_UPPER_LOWER_INT_MASK\n"
                "\t\t\t\t\t\t(tmdev->tsens_tm_addr)));\n"
                "\t\telse\n"
                "\t\t\twritel_relaxed(reg_cntl & ~(1U << mask),\n"
                "\t\t\t(TSENS_TM_UPPER_LOWER_INT_MASK\n"
                "\t\t\t\t\t\t(tmdev->tsens_tm_addr)));",
            ),
            (
                "\tint rc = 0;\n"
                "\n"
                "\tif (!tm_sensor)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tm_sensor->tmdev;\n"
                "\tif (!tmdev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_debug(\"%s: sensor:%d low_temp(mdegC):%d, high_temp(mdegC):%d\\n\",\n"
                "\t\t\t__func__, tm_sensor->hw_id, low_temp, high_temp);\n"
                "\n"
                "\tspin_lock_irqsave(&tmdev->tsens_upp_low_lock, flags);\n"
                "\n"
                "\tif (high_temp != INT_MAX) {\n"
                "\t\ttmdev->sensor[tm_sensor->hw_id].thr_state.high_temp = high_temp;\n"
                "\t\treg_cntl = readl_relaxed((TSENS_TM_SN_UPPER_LOWER_THRESHOLD\n"
                "\t\t\t\t(tmdev->tsens_tm_addr)) +\n"
                "\t\t\t\t(tm_sensor->hw_id *\n"
                "\t\t\t\tTSENS_TM_SN_ADDR_OFFSET));\n"
                "\t\thigh_temp /= TSENS_TM_SCALE_DECI_MILLIDEG;\n"
                "\t\thigh_temp = TSENS_TM_UPPER_THRESHOLD_SET(high_temp);\n"
                "\t\thigh_temp &= TSENS_TM_UPPER_THRESHOLD_MASK;\n"
                "\t\treg_cntl &= ~TSENS_TM_UPPER_THRESHOLD_MASK;\n"
                "\t\twritel_relaxed(reg_cntl | high_temp,\n"
                "\t\t\t(TSENS_TM_SN_UPPER_LOWER_THRESHOLD\n"
                "\t\t\t\t(tmdev->tsens_tm_addr) +\n"
                "\t\t\t(tm_sensor->hw_id * TSENS_TM_SN_ADDR_OFFSET)));\n"
                "\t}\n"
                "\n"
                "\tif (low_temp != INT_MIN) {\n"
                "\t\ttmdev->sensor[tm_sensor->hw_id].thr_state.low_temp = low_temp;\n"
                "\t\treg_cntl = readl_relaxed((TSENS_TM_SN_UPPER_LOWER_THRESHOLD\n"
                "\t\t\t\t(tmdev->tsens_tm_addr)) +\n"
                "\t\t\t\t(tm_sensor->hw_id *\n"
                "\t\t\t\tTSENS_TM_SN_ADDR_OFFSET));\n"
                "\t\tlow_temp /= TSENS_TM_SCALE_DECI_MILLIDEG;\n"
                "\t\tlow_temp &= TSENS_TM_LOWER_THRESHOLD_MASK;\n"
                "\t\treg_cntl &= ~TSENS_TM_LOWER_THRESHOLD_MASK;\n"
                "\t\twritel_relaxed(reg_cntl | low_temp,\n"
                "\t\t\t(TSENS_TM_SN_UPPER_LOWER_THRESHOLD\n"
                "\t\t\t\t(tmdev->tsens_tm_addr) +\n"
                "\t\t\t(tm_sensor->hw_id * TSENS_TM_SN_ADDR_OFFSET)));\n"
                "\t}",
                "\tu32 high_code, low_code;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!tm_sensor)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttmdev = tm_sensor->tmdev;\n"
                "\tif (!tmdev || !tmdev->tsens_tm_addr ||\n"
                "\t    tm_sensor->hw_id >= TSENS_MAX_SENSORS)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_debug(\"%s: sensor:%d low_temp(mdegC):%d, high_temp(mdegC):%d\\n\",\n"
                "\t\t\t__func__, tm_sensor->hw_id, low_temp, high_temp);\n"
                "\n"
                "\tspin_lock_irqsave(&tmdev->tsens_upp_low_lock, flags);\n"
                "\n"
                "\tif (high_temp != INT_MAX) {\n"
                "\t\ttmdev->sensor[tm_sensor->hw_id].thr_state.high_temp = high_temp;\n"
                "\t\treg_cntl = readl_relaxed((TSENS_TM_SN_UPPER_LOWER_THRESHOLD\n"
                "\t\t\t\t(tmdev->tsens_tm_addr)) +\n"
                "\t\t\t\t(tm_sensor->hw_id *\n"
                "\t\t\t\tTSENS_TM_SN_ADDR_OFFSET));\n"
                "\t\thigh_code = (u32)(high_temp / TSENS_TM_SCALE_DECI_MILLIDEG) &\n"
                "\t\t\tTSENS_TM_LOWER_THRESHOLD_MASK;\n"
                "\t\thigh_code = TSENS_TM_UPPER_THRESHOLD_SET(high_code) &\n"
                "\t\t\tTSENS_TM_UPPER_THRESHOLD_MASK;\n"
                "\t\treg_cntl &= ~TSENS_TM_UPPER_THRESHOLD_MASK;\n"
                "\t\twritel_relaxed(reg_cntl | high_code,\n"
                "\t\t\t(TSENS_TM_SN_UPPER_LOWER_THRESHOLD\n"
                "\t\t\t\t(tmdev->tsens_tm_addr) +\n"
                "\t\t\t(tm_sensor->hw_id * TSENS_TM_SN_ADDR_OFFSET)));\n"
                "\t}\n"
                "\n"
                "\tif (low_temp != INT_MIN) {\n"
                "\t\ttmdev->sensor[tm_sensor->hw_id].thr_state.low_temp = low_temp;\n"
                "\t\treg_cntl = readl_relaxed((TSENS_TM_SN_UPPER_LOWER_THRESHOLD\n"
                "\t\t\t\t(tmdev->tsens_tm_addr)) +\n"
                "\t\t\t\t(tm_sensor->hw_id *\n"
                "\t\t\t\tTSENS_TM_SN_ADDR_OFFSET));\n"
                "\t\tlow_code = (u32)(low_temp / TSENS_TM_SCALE_DECI_MILLIDEG) &\n"
                "\t\t\tTSENS_TM_LOWER_THRESHOLD_MASK;\n"
                "\t\treg_cntl &= ~TSENS_TM_LOWER_THRESHOLD_MASK;\n"
                "\t\twritel_relaxed(reg_cntl | low_code,\n"
                "\t\t\t(TSENS_TM_SN_UPPER_LOWER_THRESHOLD\n"
                "\t\t\t\t(tmdev->tsens_tm_addr) +\n"
                "\t\t\t(tm_sensor->hw_id * TSENS_TM_SN_ADDR_OFFSET)));\n"
                "\t}",
            ),
            (
                "\t\tif (IS_ERR(tm->sensor[i].tzd))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tspin_lock_irqsave(&tm->tsens_crit_lock, flags);",
                "\t\tif (IS_ERR_OR_NULL(tm->sensor[i].tzd) ||\n"
                "\t\t    tm->sensor[i].hw_id >= TSENS_MAX_SENSORS)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tspin_lock_irqsave(&tm->tsens_crit_lock, flags);",
            ),
            (
                "\t\tif ((status & TSENS_TM_SN_STATUS_CRITICAL_STATUS) &&\n"
                "\t\t\t!(int_mask & (1 << tm->sensor[i].hw_id))) {\n"
                "\t\t\tint_mask = readl_relaxed(sensor_int_mask_addr);\n"
                "\t\t\tint_mask_val = (1 << tm->sensor[i].hw_id);",
                "\t\tif ((status & TSENS_TM_SN_STATUS_CRITICAL_STATUS) &&\n"
                "\t\t\t!(int_mask & (1U << tm->sensor[i].hw_id))) {\n"
                "\t\t\tint_mask = readl_relaxed(sensor_int_mask_addr);\n"
                "\t\t\tint_mask_val = (1U << tm->sensor[i].hw_id);",
            ),
            (
                "\tunsigned int i, status, threshold, temp;",
                "\tunsigned int i, status, threshold;\n"
                "\tint temp;",
            ),
            (
                "\t\tif (IS_ERR(tm->sensor[i].tzd))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\trc = tsens2xxx_get_temp(&tm->sensor[i], &temp);",
                "\t\tif (IS_ERR_OR_NULL(tm->sensor[i].tzd) ||\n"
                "\t\t    tm->sensor[i].hw_id >= TSENS_MAX_SENSORS)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\trc = tsens2xxx_get_temp(&tm->sensor[i], &temp);",
            ),
            (
                "\t\tif ((status & TSENS_TM_SN_STATUS_UPPER_STATUS) &&\n"
                "\t\t\t!(int_mask &\n"
                "\t\t\t\t(1 << (tm->sensor[i].hw_id + 16)))) {",
                "\t\tif ((status & TSENS_TM_SN_STATUS_UPPER_STATUS) &&\n"
                "\t\t\t!(int_mask &\n"
                "\t\t\t\tTSENS_TM_UPPER_INT_SET(tm->sensor[i].hw_id))) {",
            ),
            (
                "\t\t\tif (TSENS_TM_UPPER_THRESHOLD_VALUE(threshold) >\n"
                "\t\t\t\t(temp/TSENS_TM_SCALE_DECI_MILLIDEG)) {",
                "\t\t\tif (sign_extend32(TSENS_TM_UPPER_THRESHOLD_VALUE(threshold), 11) >\n"
                "\t\t\t\t(temp / TSENS_TM_SCALE_DECI_MILLIDEG)) {",
            ),
            (
                "\t\tif ((status & TSENS_TM_SN_STATUS_LOWER_STATUS) &&\n"
                "\t\t\t!(int_mask &\n"
                "\t\t\t\t(1 << tm->sensor[i].hw_id))) {\n"
                "\t\t\tint_mask = readl_relaxed(sensor_int_mask_addr);\n"
                "\t\t\tint_mask_val = (1 << tm->sensor[i].hw_id);",
                "\t\tif ((status & TSENS_TM_SN_STATUS_LOWER_STATUS) &&\n"
                "\t\t\t!(int_mask &\n"
                "\t\t\t\t(1U << tm->sensor[i].hw_id))) {\n"
                "\t\t\tint_mask = readl_relaxed(sensor_int_mask_addr);\n"
                "\t\t\tint_mask_val = (1U << tm->sensor[i].hw_id);",
            ),
            (
                "\t\t\tif (TSENS_TM_LOWER_THRESHOLD_VALUE(threshold)\n"
                "\t\t\t\t< (temp/TSENS_TM_SCALE_DECI_MILLIDEG)) {",
                "\t\t\tif (sign_extend32(TSENS_TM_LOWER_THRESHOLD_VALUE(threshold), 11)\n"
                "\t\t\t\t< (temp / TSENS_TM_SCALE_DECI_MILLIDEG)) {",
            ),
            (
                "\tof_thermal_handle_trip_temp(tm->dev, tm->zeroc.tzd, status);",
                "\tif (!IS_ERR_OR_NULL(tm->zeroc.tzd))\n"
                "\t\tof_thermal_handle_trip_temp(tm->dev, tm->zeroc.tzd, status);",
            ),
            (
                "\tsensor_en = ((1 << sensor_id) & srot_val);",
                "\tif (sensor_id >= 32)\n"
                "\t\treturn 0;\n"
                "\tsensor_en = ((1U << sensor_id) & srot_val);",
            ),
            (
                "\t\t\t\tlist_for_each_entry(tmdev_itr,\n"
                "\t\t\t\t\t\t&tsens_device_list, list) {\n"
                "\t\t\t\t\trc = __tsens2xxx_hw_init(tmdev_itr);\n"
                "\t\t\t\t\tif (rc) {\n"
                "\t\t\t\t\t\tpr_err(\n"
                "\t\t\t\t\t\t\"%s: TSENS hw_init error\\n\",\n"
                "\t\t\t\t\t\t\t__func__);\n"
                "\t\t\t\t\t\tbreak;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t}",
                "\t\t\t\t{\n"
                "\t\t\t\t\tunsigned long flags;\n"
                "\n"
                "\t\t\t\t\tspin_lock_irqsave(&tsens_device_list_lock, flags);\n"
                "\t\t\t\t\tlist_for_each_entry(tmdev_itr,\n"
                "\t\t\t\t\t\t\t&tsens_device_list, list) {\n"
                "\t\t\t\t\t\trc = __tsens2xxx_hw_init(tmdev_itr);\n"
                "\t\t\t\t\t\tif (rc) {\n"
                "\t\t\t\t\t\t\tpr_err(\n"
                "\t\t\t\t\t\t\t\"%s: TSENS hw_init error\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__);\n"
                "\t\t\t\t\t\t\tbreak;\n"
                "\t\t\t\t\t\t}\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tspin_unlock_irqrestore(&tsens_device_list_lock, flags);\n"
                "\t\t\t\t}",
            ),
            (
                "\t\t\tlist_for_each_entry(tmdev_itr,\n"
                "\t\t\t\t\t\t&tsens_device_list, list) {\n"
                "\t\t\t\tqueue_work(tmdev_itr->tsens_reinit_work,\n"
                "\t\t\t\t\t&tmdev_itr->therm_fwk_notify);\n"
                "\t\t\t}",
                "\t\t\t{\n"
                "\t\t\t\tunsigned long flags;\n"
                "\n"
                "\t\t\t\tspin_lock_irqsave(&tsens_device_list_lock, flags);\n"
                "\t\t\t\tlist_for_each_entry(tmdev_itr,\n"
                "\t\t\t\t\t\t&tsens_device_list, list) {\n"
                "\t\t\t\t\tif (tmdev_itr->tsens_reinit_work)\n"
                "\t\t\t\t\t\tqueue_work(tmdev_itr->tsens_reinit_work,\n"
                "\t\t\t\t\t\t\t&tmdev_itr->therm_fwk_notify);\n"
                "\t\t\t\t}\n"
                "\t\t\t\tspin_unlock_irqrestore(&tsens_device_list_lock, flags);\n"
                "\t\t\t}",
            ),
        ],
    )

    # =========================================================================
    # 18. drivers/thermal/user_space.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/user_space.c",
        "/* COS17_R12_W2_USER_SPACE_FIX */",
        "user_space: check kasprintf allocation failures before uevent",
        [
            (
                "\tchar *thermal_prop[5];\n"
                "\tint i;\n",
                "\tchar *thermal_prop[5]; /* COS17_R12_W2_USER_SPACE_FIX */\n"
                "\tint i, ret = -ENOMEM;\n",
            ),
            (
                "\tthermal_prop[4] = NULL;\n"
                "\tkobject_uevent_env(&tz->device.kobj, KOBJ_CHANGE, thermal_prop);\n"
                "\tfor (i = 0; i < 4; ++i)\n"
                "\t\tkfree(thermal_prop[i]);\n"
                "\tmutex_unlock(&tz->lock);\n"
                "\treturn 0;",
                "\tthermal_prop[4] = NULL;\n"
                "\tif (thermal_prop[0] && thermal_prop[1] &&\n"
                "\t    thermal_prop[2] && thermal_prop[3]) {\n"
                "\t\tkobject_uevent_env(&tz->device.kobj, KOBJ_CHANGE, thermal_prop);\n"
                "\t\tret = 0;\n"
                "\t}\n"
                "\tfor (i = 0; i < 4; ++i)\n"
                "\t\tkfree(thermal_prop[i]);\n"
                "\tmutex_unlock(&tz->lock);\n"
                "\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 19. drivers/thermal/qcom/adc-tm-common.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/adc-tm-common.c",
        "/* COS17_R12_W2_ADC_TM_COMMON_FIX */",
        "adc-tm-common: 64-bit interp, div0/prescal/negative code guards",
        [
            (
                "\t\t*output = (((int32_t)((pts[i].y - pts[i - 1].y) *\n"
                "\t\t\t(input - pts[i - 1].x)) /\n"
                "\t\t\t(pts[i].x - pts[i - 1].x)) +\n"
                "\t\t\tpts[i - 1].y);",
                "\t\ts32 den = pts[i].x - pts[i - 1].x; /* COS17_R12_W2_ADC_TM_COMMON_FIX */\n"
                "\n"
                "\t\tif (!den)\n"
                "\t\t\t*output = pts[i - 1].y;\n"
                "\t\telse\n"
                "\t\t\t*output = (int)div_s64(\n"
                "\t\t\t\t(s64)(pts[i].y - pts[i - 1].y) *\n"
                "\t\t\t\t(input - pts[i - 1].x), den) +\n"
                "\t\t\t\tpts[i - 1].y;",
            ),
            (
                "\t\t*output = (((int32_t) ((pts[i].x - pts[i-1].x) *\n"
                "\t\t\t(input - pts[i-1].y)) /\n"
                "\t\t\t(pts[i].y - pts[i-1].y)) +\n"
                "\t\t\tpts[i-1].x);",
                "\t\ts32 den = pts[i].y - pts[i - 1].y;\n"
                "\n"
                "\t\tif (!den)\n"
                "\t\t\t*output = pts[i - 1].x;\n"
                "\t\telse\n"
                "\t\t\t*output = div_s64(\n"
                "\t\t\t\t(s64)(pts[i].x - pts[i - 1].x) *\n"
                "\t\t\t\t(input - pts[i - 1].y), den) +\n"
                "\t\t\t\tpts[i - 1].x;",
            ),
            (
                "\tvolt = (s64) code * adc_hc_vdd_ref_mv;\n"
                "\tvolt = div64_s64(volt, (data->full_scale_code_volt));",
                "\tif (!data || !data->full_scale_code_volt)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tvolt = (s64) code * adc_hc_vdd_ref_mv;\n"
                "\tvolt = div64_s64(volt, (data->full_scale_code_volt));",
            ),
            (
                "\tif (code >= RATIO_MAX_ADC7)\n"
                "\t\treturn -EINVAL;",
                "\tif (code < 0 || code >= RATIO_MAX_ADC7)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tparam->low_thr_voltage = resistance * RATIO_MAX_ADC7;\n"
                "\tparam->low_thr_voltage = div64_s64(param->low_thr_voltage,\n"
                "\t\t\t\t\t\t(resistance + R_PU_100K));",
                "\tif (resistance + R_PU_100K <= 0)\n"
                "\t\treturn;\n"
                "\tparam->low_thr_voltage = resistance * RATIO_MAX_ADC7;\n"
                "\tparam->low_thr_voltage = div64_s64(param->low_thr_voltage,\n"
                "\t\t\t\t\t\t(resistance + R_PU_100K));",
            ),
            (
                "\tparam->high_thr_voltage = resistance * RATIO_MAX_ADC7;\n"
                "\tparam->high_thr_voltage = div64_s64(param->high_thr_voltage,\n"
                "\t\t\t\t\t\t(resistance + R_PU_100K));\n"
                "\n"
                "\ttemp = therm_fwd_scale_adc7(param->high_thr_voltage);\n"
                "\n"
                "\tif (temp > param->low_thr_temp)",
                "\tif (resistance + R_PU_100K <= 0)\n"
                "\t\treturn;\n"
                "\tparam->high_thr_voltage = resistance * RATIO_MAX_ADC7;\n"
                "\tparam->high_thr_voltage = div64_s64(param->high_thr_voltage,\n"
                "\t\t\t\t\t\t(resistance + R_PU_100K));\n"
                "\tif (param->high_thr_voltage < 0 ||\n"
                "\t    param->high_thr_voltage >= RATIO_MAX_ADC7)\n"
                "\t\treturn;\n"
                "\n"
                "\ttemp = therm_fwd_scale_adc7(param->high_thr_voltage);\n"
                "\n"
                "\tif (temp > param->low_thr_temp)",
            ),
            (
                "int32_t adc_tm_absolute_rthr(const struct adc_tm_data *data,\n"
                "\t\t\tstruct adc_tm_config *tm_config)\n"
                "{\n"
                "\tint64_t low_thr = 0, high_thr = 0;\n"
                "\n"
                "\tlow_thr =  div_s64(tm_config->low_thr_voltage, tm_config->prescal);",
                "int32_t adc_tm_absolute_rthr(const struct adc_tm_data *data,\n"
                "\t\t\tstruct adc_tm_config *tm_config)\n"
                "{\n"
                "\tint64_t low_thr = 0, high_thr = 0;\n"
                "\n"
                "\tif (!data || !tm_config || !tm_config->prescal)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlow_thr =  div_s64(tm_config->low_thr_voltage, tm_config->prescal);",
            ),
            (
                "int32_t adc_tm_absolute_rthr_adc7(struct adc_tm_config *tm_config)\n"
                "{\n"
                "\tint64_t low_thr = 0, high_thr = 0;\n"
                "\n"
                "\tlow_thr =  div_s64(tm_config->low_thr_voltage, tm_config->prescal);",
                "int32_t adc_tm_absolute_rthr_adc7(struct adc_tm_config *tm_config)\n"
                "{\n"
                "\tint64_t low_thr = 0, high_thr = 0;\n"
                "\n"
                "\tif (!tm_config || !tm_config->prescal)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlow_thr =  div_s64(tm_config->low_thr_voltage, tm_config->prescal);",
            ),
        ],
    )

    # =========================================================================
    # 20. drivers/thermal/qcom/adc-tm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/adc-tm.c",
        "/* COS17_R12_W2_ADC_TM_FIX */",
        "adc-tm: devm_iio_channel_get_all, of_node_put leaks, list/wq cleanup",
        [
            (
                "\treturn adc_tm->ops->get_temp(s, temp);",
                "\tif (!adc_tm || !adc_tm->ops || !adc_tm->ops->get_temp) /* COS17_R12_W2_ADC_TM_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\treturn adc_tm->ops->get_temp(s, temp);",
            ),
            (
                "\tif (adc_tm->ops->set_trips)\n"
                "\t\treturn adc_tm->ops->set_trips(s, low_temp, high_temp);",
                "\tif (adc_tm && adc_tm->ops && adc_tm->ops->set_trips)\n"
                "\t\treturn adc_tm->ops->set_trips(s, low_temp, high_temp);",
            ),
            (
                "\tif (adc_tm->ops->channel_measure)\n"
                "\t\treturn adc_tm->ops->channel_measure(adc_tm, param);",
                "\tif (adc_tm && adc_tm->ops && adc_tm->ops->channel_measure)\n"
                "\t\treturn adc_tm->ops->channel_measure(adc_tm, param);",
            ),
            (
                "\tif (adc_tm->ops->disable_chan)\n"
                "\t\treturn adc_tm->ops->disable_chan(adc_tm, param);",
                "\tif (adc_tm && adc_tm->ops && adc_tm->ops->disable_chan)\n"
                "\t\treturn adc_tm->ops->disable_chan(adc_tm, param);",
            ),
            (
                "\tfor_each_child_of_node(node, child) {\n"
                "\t\tint channel_num, i = 0, adc_rscale_fn = 0;\n"
                "\t\tint calib_type = 0, ret, hw_settle_time = 0;\n"
                "\t\tint decimation, fast_avg_samples;\n"
                "\t\tint prescal = 0;\n"
                "\t\tu32 sid = 0;\n"
                "\t\tstruct iio_channel *chan_adc;\n"
                "\t\tbool non_thermal = false;\n"
                "\n"
                "\t\tret = of_property_read_u32(child, \"reg\", &channel_num);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(dev, \"Invalid channel num\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (adc_tm->data == &data_adc_tm7) {\n"
                "\t\t\tsid = channel_num >> ADC_CHANNEL_OFFSET;\n"
                "\t\t\tchannel_num &= ADC_CHANNEL_MASK;\n"
                "\t\t}\n"
                "\n"
                "\t\thw_settle_time = ADC_TM_DEF_HW_SETTLE_TIME;\n"
                "\t\tret = of_property_read_u32(child, \"qcom,hw-settle-time\",\n"
                "\t\t\t\t\t\t\t&hw_settle_time);\n"
                "\t\tif (!ret) {\n"
                "\t\t\tret = adc_tm_hw_settle_time_from_dt(hw_settle_time,\n"
                "\t\t\t\t\t\tadc_tm->data->hw_settle);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tpr_err(\"Invalid channel hw settle time property\\n\");\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t\thw_settle_time = ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tdecimation = ADC_TM_DECIMATION_DEFAULT;\n"
                "\t\tret = of_property_read_u32(child, \"qcom,decimation\",\n"
                "\t\t\t\t\t\t\t&decimation);\n"
                "\t\tif (!ret) {\n"
                "\t\t\tret = adc_tm_decimation_from_dt(decimation,\n"
                "\t\t\t\t\tadc_tm->data->decimation);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tdev_err(dev, \"Invalid decimation value\\n\");\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t\tdecimation = ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tfast_avg_samples = ADC_TM_DEF_AVG_SAMPLES;\n"
                "\t\tret = of_property_read_u32(child, \"qcom,avg-samples\",\n"
                "\t\t\t\t\t\t\t&fast_avg_samples);\n"
                "\t\tif (!ret) {\n"
                "\t\t\tret = adc_tm_avg_samples_from_dt(fast_avg_samples);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tdev_err(dev, \"Invalid fast average with %d\\n\",\n"
                "\t\t\t\t\t\tret);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tfast_avg_samples = ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (of_property_read_bool(child, \"qcom,ratiometric\"))\n"
                "\t\t\tcalib_type = ADC_RATIO_CAL;\n"
                "\t\telse\n"
                "\t\t\tcalib_type = ADC_ABS_CAL;\n"
                "\n"
                "\t\tif (of_property_read_bool(child, \"qcom,kernel-client\"))\n"
                "\t\t\tnon_thermal = true;\n"
                "\n"
                "\t\tret = of_property_read_u32(child, \"qcom,scale-type\",\n"
                "\t\t\t\t\t\t\t&adc_rscale_fn);\n"
                "\t\tif (ret)\n"
                "\t\t\tadc_rscale_fn = SCALE_RSCALE_NONE;\n"
                "\n"
                "\t\tret = of_property_read_u32(child, \"qcom,prescaling\", &prescal);\n"
                "\t\tif (ret)\n"
                "\t\t\tprescal = 1;\n"
                "\n"
                "\t\t/* Individual channel properties */\n"
                "\t\tadc_tm->sensor[idx].adc_ch = channel_num;\n"
                "\t\tadc_tm->sensor[idx].cal_sel = calib_type;\n"
                "\t\t/* Default to 1 second timer select */\n"
                "\t\tadc_tm->sensor[idx].timer_select = ADC_TIMER_SEL_2;\n"
                "\t\tadc_tm->sensor[idx].hw_settle_time = hw_settle_time;\n"
                "\n"
                "\t\tif (adc_tm->data == &data_adc_tm7) {\n"
                "\t\t\t/* Default to 1 second time select */\n"
                "\t\t\tadc_tm->sensor[idx].meas_time = MEAS_INT_1S;\n"
                "\t\t\tadc_tm->sensor[idx].fast_avg_samples = fast_avg_samples;\n"
                "\t\t\tadc_tm->sensor[idx].decimation = decimation;\n"
                "\t\t\tadc_tm->sensor[idx].sid = sid;\n"
                "\t\t\tadc_tm->sensor[idx].btm_ch = idx;\n"
                "\t\t}\n"
                "\n"
                "\t\tadc_tm->sensor[idx].adc_rscale_fn = adc_rscale_fn;\n"
                "\t\tadc_tm->sensor[idx].non_thermal = non_thermal;\n"
                "\t\tadc_tm->sensor[idx].prescaling = prescal;\n"
                "\n"
                "\t\tif (adc_tm->sensor[idx].non_thermal) {\n"
                "\t\t\tadc_tm->sensor[idx].req_wq = alloc_workqueue(\n"
                "\t\t\t\t\"qpnp_adc_notify_wq\", WQ_HIGHPRI, 0);\n"
                "\t\t\tif (!adc_tm->sensor[idx].req_wq) {\n"
                "\t\t\t\tpr_err(\"Requesting priority wq failed\\n\");\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\t}\n"
                "\t\t\tINIT_WORK(&adc_tm->sensor[idx].work, notify_adc_tm_fn);\n"
                "\t\t}\n"
                "\t\tINIT_LIST_HEAD(&adc_tm->sensor[idx].thr_list);\n"
                "\n"
                "\t\twhile (i < dt_chan_num) {\n"
                "\t\t\tchan_adc = &chan[i];\n"
                "\t\t\tif (chan_adc->channel->channel == channel_num) {",
                "\tfor_each_child_of_node(node, child) {\n"
                "\t\tu32 channel_num, adc_rscale_fn = 0, hw_settle_time = 0;\n"
                "\t\tu32 decimation, fast_avg_samples, prescal = 0, sid = 0;\n"
                "\t\tint i = 0, calib_type = 0, ret;\n"
                "\t\tstruct iio_channel *chan_adc;\n"
                "\t\tbool non_thermal = false;\n"
                "\n"
                "\t\tif (idx >= dt_chan_num) {\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = of_property_read_u32(child, \"reg\", &channel_num);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(dev, \"Invalid channel num\\n\");\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (adc_tm->data == &data_adc_tm7) {\n"
                "\t\t\tsid = channel_num >> ADC_CHANNEL_OFFSET;\n"
                "\t\t\tchannel_num &= ADC_CHANNEL_MASK;\n"
                "\t\t}\n"
                "\n"
                "\t\thw_settle_time = ADC_TM_DEF_HW_SETTLE_TIME;\n"
                "\t\tret = of_property_read_u32(child, \"qcom,hw-settle-time\",\n"
                "\t\t\t\t\t\t\t&hw_settle_time);\n"
                "\t\tif (!ret) {\n"
                "\t\t\tret = adc_tm_hw_settle_time_from_dt(hw_settle_time,\n"
                "\t\t\t\t\t\tadc_tm->data->hw_settle);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tpr_err(\"Invalid channel hw settle time property\\n\");\n"
                "\t\t\t\tof_node_put(child);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t\thw_settle_time = ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tdecimation = ADC_TM_DECIMATION_DEFAULT;\n"
                "\t\tret = of_property_read_u32(child, \"qcom,decimation\",\n"
                "\t\t\t\t\t\t\t&decimation);\n"
                "\t\tif (!ret) {\n"
                "\t\t\tret = adc_tm_decimation_from_dt(decimation,\n"
                "\t\t\t\t\tadc_tm->data->decimation);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tdev_err(dev, \"Invalid decimation value\\n\");\n"
                "\t\t\t\tof_node_put(child);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t\tdecimation = ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tfast_avg_samples = ADC_TM_DEF_AVG_SAMPLES;\n"
                "\t\tret = of_property_read_u32(child, \"qcom,avg-samples\",\n"
                "\t\t\t\t\t\t\t&fast_avg_samples);\n"
                "\t\tif (!ret) {\n"
                "\t\t\tret = adc_tm_avg_samples_from_dt(fast_avg_samples);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tdev_err(dev, \"Invalid fast average with %d\\n\",\n"
                "\t\t\t\t\t\tret);\n"
                "\t\t\t\tof_node_put(child);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tfast_avg_samples = ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (of_property_read_bool(child, \"qcom,ratiometric\"))\n"
                "\t\t\tcalib_type = ADC_RATIO_CAL;\n"
                "\t\telse\n"
                "\t\t\tcalib_type = ADC_ABS_CAL;\n"
                "\n"
                "\t\tif (of_property_read_bool(child, \"qcom,kernel-client\"))\n"
                "\t\t\tnon_thermal = true;\n"
                "\n"
                "\t\tret = of_property_read_u32(child, \"qcom,scale-type\",\n"
                "\t\t\t\t\t\t\t&adc_rscale_fn);\n"
                "\t\tif (ret)\n"
                "\t\t\tadc_rscale_fn = SCALE_RSCALE_NONE;\n"
                "\n"
                "\t\tret = of_property_read_u32(child, \"qcom,prescaling\", &prescal);\n"
                "\t\tif (ret || !prescal)\n"
                "\t\t\tprescal = 1;\n"
                "\n"
                "\t\t/* Individual channel properties */\n"
                "\t\tadc_tm->sensor[idx].adc_ch = channel_num;\n"
                "\t\tadc_tm->sensor[idx].cal_sel = calib_type;\n"
                "\t\t/* Default to 1 second timer select */\n"
                "\t\tadc_tm->sensor[idx].timer_select = ADC_TIMER_SEL_2;\n"
                "\t\tadc_tm->sensor[idx].hw_settle_time = hw_settle_time;\n"
                "\n"
                "\t\tif (adc_tm->data == &data_adc_tm7) {\n"
                "\t\t\t/* Default to 1 second time select */\n"
                "\t\t\tadc_tm->sensor[idx].meas_time = MEAS_INT_1S;\n"
                "\t\t\tadc_tm->sensor[idx].fast_avg_samples = fast_avg_samples;\n"
                "\t\t\tadc_tm->sensor[idx].decimation = decimation;\n"
                "\t\t\tadc_tm->sensor[idx].sid = sid;\n"
                "\t\t\tadc_tm->sensor[idx].btm_ch = idx;\n"
                "\t\t}\n"
                "\n"
                "\t\tadc_tm->sensor[idx].adc_rscale_fn = adc_rscale_fn;\n"
                "\t\tadc_tm->sensor[idx].non_thermal = non_thermal;\n"
                "\t\tadc_tm->sensor[idx].prescaling = prescal;\n"
                "\n"
                "\t\tif (adc_tm->sensor[idx].non_thermal) {\n"
                "\t\t\tadc_tm->sensor[idx].req_wq = alloc_workqueue(\n"
                "\t\t\t\t\"qpnp_adc_notify_wq\", WQ_HIGHPRI, 0);\n"
                "\t\t\tif (!adc_tm->sensor[idx].req_wq) {\n"
                "\t\t\t\tpr_err(\"Requesting priority wq failed\\n\");\n"
                "\t\t\t\tof_node_put(child);\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\t}\n"
                "\t\t\tINIT_WORK(&adc_tm->sensor[idx].work, notify_adc_tm_fn);\n"
                "\t\t}\n"
                "\t\tINIT_LIST_HEAD(&adc_tm->sensor[idx].thr_list);\n"
                "\n"
                "\t\twhile (i < dt_chan_num) {\n"
                "\t\t\tchan_adc = &chan[i];\n"
                "\t\t\tif (chan_adc->channel && chan_adc->channel->channel == channel_num) {",
            ),
            (
                "\tchannels = iio_channel_get_all(dev);",
                "\tchannels = devm_iio_channel_get_all(dev);",
            ),
            (
                "\tret = adc_tm_get_dt_data(pdev, adc_tm, channels, dt_chan_num);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"adc-tm get dt data failed\\n\");\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tret = adc_tm_get_dt_data(pdev, adc_tm, channels, dt_chan_num);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"adc-tm get dt data failed\\n\");\n"
                "\t\tgoto fail;\n"
                "\t}",
            ),
            (
                "\tlist_add_tail(&adc_tm->list, &adc_tm_device_list);\n"
                "\tadc_tm->device_list = &adc_tm_device_list;",
                "\tadc_tm->device_list = &adc_tm_device_list;\n"
                "\tINIT_LIST_HEAD(&adc_tm->list);\n"
                "\tlist_add_tail(&adc_tm->list, &adc_tm_device_list);",
            ),
            (
                "static int adc_tm_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct adc_tm_chip *adc_tm = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (adc_tm->ops->shutdown)\n"
                "\t\tadc_tm->ops->shutdown(adc_tm);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "static int adc_tm_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct adc_tm_chip *adc_tm = platform_get_drvdata(pdev);\n"
                "\tunsigned int i;\n"
                "\n"
                "\tif (!adc_tm)\n"
                "\t\treturn 0;\n"
                "\tif (adc_tm->ops && adc_tm->ops->shutdown)\n"
                "\t\tadc_tm->ops->shutdown(adc_tm);\n"
                "\tif (adc_tm->device_list) {\n"
                "\t\tlist_del_init(&adc_tm->list);\n"
                "\t\tadc_tm->device_list = NULL;\n"
                "\t}\n"
                "\tfor (i = 0; i < adc_tm->dt_channels; i++) {\n"
                "\t\tif (adc_tm->sensor[i].req_wq) {\n"
                "\t\t\tstruct workqueue_struct *wq = adc_tm->sensor[i].req_wq;\n"
                "\n"
                "\t\t\tadc_tm->sensor[i].req_wq = NULL;\n"
                "\t\t\tdestroy_workqueue(wq);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 21. drivers/thermal/qcom/adc-tm5.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/adc-tm5.c",
        "/* COS17_R12_W2_ADC_TM5_FIX */",
        "adc-tm5: fix NULL chip/rscale bounds, rc checks, IS_ERR_OR_NULL, shift",
        [
            (
                "\tstruct adc_tm_chip *chip = NULL;\n"
                "\n"
                "\tret = adc_tm5_get_btm_idx(chip,\n"
                "\t\tsensor->btm_ch, &btm_chan_idx);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"Invalid btm channel idx\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tchip = sensor->chip;\n"
                "\n"
                "\ttm_config.high_thr_voltage = (int64_t)high_thr;\n"
                "\ttm_config.low_thr_voltage = (int64_t)low_thr;\n"
                "\ttm_config.prescal = sensor->prescaling;\n"
                "\n"
                "\tscale_type = sensor->adc_rscale_fn;\n"
                "\tif (scale_type >= SCALE_RSCALE_NONE) {\n"
                "\t\tret = -EBADF;\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tstruct adc_tm_chip *chip; /* COS17_R12_W2_ADC_TM5_FIX */\n"
                "\n"
                "\tif (!sensor || !sensor->chip)\n"
                "\t\treturn -EINVAL;\n"
                "\tchip = sensor->chip;\n"
                "\n"
                "\tret = adc_tm5_get_btm_idx(chip,\n"
                "\t\tsensor->btm_ch, &btm_chan_idx);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"Invalid btm channel idx\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\ttm_config.high_thr_voltage = (int64_t)high_thr;\n"
                "\ttm_config.low_thr_voltage = (int64_t)low_thr;\n"
                "\ttm_config.prescal = sensor->prescaling;\n"
                "\n"
                "\tscale_type = sensor->adc_rscale_fn;\n"
                "\tif (scale_type >= ARRAY_SIZE(adc_tm_rscale_fn) ||\n"
                "\t    !adc_tm_rscale_fn[scale_type].chan) {\n"
                "\t\tret = -EBADF;\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
            (
                "\t/* add channel client to channel list */\n"
                "\tadc_tm_add_to_list(chip, dt_index, param);\n"
                "\n"
                "\t/* set right thresholds for the sensor */\n"
                "\tadc_tm5_manage_thresholds(&chip->sensor[dt_index]);",
                "\t/* add channel client to channel list */\n"
                "\tret = adc_tm_add_to_list(chip, dt_index, param);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto fail_unlock;\n"
                "\n"
                "\t/* set right thresholds for the sensor */\n"
                "\tret = adc_tm5_manage_thresholds(&chip->sensor[dt_index]);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto fail_unlock;",
            ),
            (
                "\tif (ret < 0)\n"
                "\t\tpr_err(\"setting chan:%d threshold failed\\n\", btm_chan_idx);\n"
                "\n"
                "\tpr_debug(\"threshold written is high:%d and low:%d\\n\",\n"
                "\t\t\t\t\t\t\thigh_thr, low_thr);\n"
                "\n"
                "\treturn 0;",
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"setting chan:%d threshold failed\\n\", btm_chan_idx);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"threshold written is high:%d and low:%d\\n\",\n"
                "\t\t\t\t\t\t\thigh_thr, low_thr);\n"
                "\n"
                "\treturn 0;",
            ),
            (
                "\t\tif (!chip->sensor[i].non_thermal &&\n"
                "\t\t\t\tIS_ERR(chip->sensor[i].tzd)) {\n"
                "\t\t\tpr_err(\"thermal device not found\\n\");\n"
                "\t\t\ti++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!chip->sensor[i].non_thermal) {\n"
                "\t\t\tret = adc_tm_get_temp_vadc(&chip->sensor[i], &temp);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\ti++;\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}",
                "\t\tif (!chip->sensor[i].non_thermal &&\n"
                "\t\t\t\tIS_ERR_OR_NULL(chip->sensor[i].tzd)) {\n"
                "\t\t\tpr_err(\"thermal device not found\\n\");\n"
                "\t\t\tstatus_low >>= 1;\n"
                "\t\t\tstatus_high >>= 1;\n"
                "\t\t\ti++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!chip->sensor[i].non_thermal) {\n"
                "\t\t\tret = adc_tm_get_temp_vadc(&chip->sensor[i], &temp);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tstatus_low >>= 1;\n"
                "\t\t\t\tstatus_high >>= 1;\n"
                "\t\t\t\ti++;\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}",
            ),
            (
                "\t\t\t\tqueue_work(chip->sensor[i].req_wq,\n"
                "\t\t\t\t\t\t&chip->sensor[i].work);\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (upper_set) {\n"
                "\t\t\t\tret = adc_tm5_reg_update(chip,\n"
                "\t\t\t\t\tADC_TM_Mn_EN(i),\n"
                "\t\t\t\t\tADC_TM_Mn_HIGH_THR_INT_EN,\n"
                "\t\t\t\t\tfalse);\n"
                "\t\t\t\tif (ret < 0) {\n"
                "\t\t\t\t\tpr_err(\"high thr disable failed\\n\");\n"
                "\t\t\t\t\treturn IRQ_HANDLED;\n"
                "\t\t\t\t}\n"
                "\n"
                "\t\t\t\tchip->sensor[i].high_thr_triggered = true;\n"
                "\n"
                "\t\t\t\tqueue_work(chip->sensor[i].req_wq,\n"
                "\t\t\t\t\t\t&chip->sensor[i].work);",
                "\t\t\t\tif (chip->sensor[i].req_wq)\n"
                "\t\t\t\t\tqueue_work(chip->sensor[i].req_wq,\n"
                "\t\t\t\t\t\t&chip->sensor[i].work);\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (upper_set) {\n"
                "\t\t\t\tret = adc_tm5_reg_update(chip,\n"
                "\t\t\t\t\tADC_TM_Mn_EN(i),\n"
                "\t\t\t\t\tADC_TM_Mn_HIGH_THR_INT_EN,\n"
                "\t\t\t\t\tfalse);\n"
                "\t\t\t\tif (ret < 0) {\n"
                "\t\t\t\t\tpr_err(\"high thr disable failed\\n\");\n"
                "\t\t\t\t\treturn IRQ_HANDLED;\n"
                "\t\t\t\t}\n"
                "\n"
                "\t\t\t\tchip->sensor[i].high_thr_triggered = true;\n"
                "\n"
                "\t\t\t\tif (chip->sensor[i].req_wq)\n"
                "\t\t\t\t\tqueue_work(chip->sensor[i].req_wq,\n"
                "\t\t\t\t\t\t&chip->sensor[i].work);",
            ),
        ],
    )

    # =========================================================================
    # 22. drivers/thermal/qcom/adc-tm7.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/adc-tm7.c",
        "/* COS17_R12_W2_ADC_TM7_FIX */",
        "adc-tm7: fix NULL param deref, rscale/buf bounds, IS_ERR_OR_NULL, shift",
        [
            (
                "\t\tif (client_info->param->id == param->id) {\n"
                "\t\t\tclient_info->low_thr_requested = param->low_thr;\n"
                "\t\t\tclient_info->high_thr_requested = param->high_thr;\n"
                "\t\t\tclient_info->state_request = param->state_request;\n"
                "\t\t\tclient_info->notify_low_thr = false;\n"
                "\t\t\tclient_info->notify_high_thr = false;\n"
                "\t\t\tclient_info_exists = true;\n"
                "\t\t\tpr_debug(\"client found\\n\");\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (!client_info_exists) {\n"
                "\t\tclient_info = devm_kzalloc(chip->dev,\n"
                "\t\t\tsizeof(struct adc_tm_client_info), GFP_KERNEL);\n"
                "\t\tif (!client_info)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\n"
                "\t\tpr_debug(\"new client\\n\");\n"
                "\t\tclient_info->param->id = (uintptr_t) client_info;",
                "\t\tif (client_info->param && /* COS17_R12_W2_ADC_TM7_FIX */\n"
                "\t\t    client_info->param->id == param->id) {\n"
                "\t\t\tclient_info->low_thr_requested = param->low_thr;\n"
                "\t\t\tclient_info->high_thr_requested = param->high_thr;\n"
                "\t\t\tclient_info->state_request = param->state_request;\n"
                "\t\t\tclient_info->notify_low_thr = false;\n"
                "\t\t\tclient_info->notify_high_thr = false;\n"
                "\t\t\tclient_info_exists = true;\n"
                "\t\t\tpr_debug(\"client found\\n\");\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (!client_info_exists) {\n"
                "\t\tclient_info = devm_kzalloc(chip->dev,\n"
                "\t\t\tsizeof(struct adc_tm_client_info), GFP_KERNEL);\n"
                "\t\tif (!client_info)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\n"
                "\t\tpr_debug(\"new client\\n\");\n"
                "\t\tclient_info->param = param;\n"
                "\t\tclient_info->param->id = (uintptr_t) client_info;",
            ),
            (
                "\tif (scale_type >= SCALE_RSCALE_NONE)\n"
                "\t\treturn -EBADF;",
                "\tif (scale_type >= ARRAY_SIZE(adc_tm_rscale_fn) ||\n"
                "\t    !adc_tm_rscale_fn[scale_type].chan)\n"
                "\t\treturn -EBADF;",
            ),
            (
                "\t\tif (client_info->notify_low_thr) {\n"
                "\t\t\tif (client_info->param->threshold_notification",
                "\t\tif (client_info->notify_low_thr && client_info->param) {\n"
                "\t\t\tif (client_info->param->threshold_notification",
            ),
            (
                "\t\tif (client_info->notify_high_thr) {\n"
                "\t\t\tif (client_info->param->threshold_notification",
                "\t\tif (client_info->notify_high_thr && client_info->param) {\n"
                "\t\t\tif (client_info->param->threshold_notification",
            ),
            (
                "\t/* add channel client to channel list */\n"
                "\tadc_tm_add_to_list(chip, dt_index, param);\n"
                "\n"
                "\t/* set right thresholds for the sensor */\n"
                "\tret = adc_tm7_manage_thresholds(&chip->sensor[dt_index]);\n"
                "\tif (ret < 0)\n"
                "\t\tpr_err(\"Error in reverse scaling:%d\\n\", ret);",
                "\t/* add channel client to channel list */\n"
                "\tret = adc_tm_add_to_list(chip, dt_index, param);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto fail_unlock;\n"
                "\n"
                "\t/* set right thresholds for the sensor */\n"
                "\tret = adc_tm7_manage_thresholds(&chip->sensor[dt_index]);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"Error in reverse scaling:%d\\n\", ret);\n"
                "\t\tgoto fail_unlock;\n"
                "\t}",
            ),
            (
                "\t\tif (client_info->param->id == param->id) {\n"
                "\t\t\tclient_info->state_request =\n"
                "\t\t\t\tADC_TM_HIGH_LOW_THR_DISABLE;",
                "\t\tif (client_info->param && client_info->param->id == param->id) {\n"
                "\t\t\tclient_info->state_request =\n"
                "\t\t\t\tADC_TM_HIGH_LOW_THR_DISABLE;",
            ),
            (
                "\tret = adc_tm_read_reg(chip, ADC_TM_Mn_DATA0(0), buf, 16);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"adc-tm read conversion data failed with %d\\n\", ret);\n"
                "\t\tgoto handler_end;\n"
                "\t}",
                "\tret = adc_tm_read_reg(chip, ADC_TM_Mn_DATA0(0), buf, 16);\n"
                "\tif (ret < 0) {\n"
                "\t\tval = 0;\n"
                "\t\tadc_tm_write_reg(chip, ADC_TM_DATA_HOLD_CTL, &val, 1);\n"
                "\t\tpr_err(\"adc-tm read conversion data failed with %d\\n\", ret);\n"
                "\t\tgoto handler_end;\n"
                "\t}",
            ),
            (
                "\tfor (i = 0; i < chip->dt_channels; i++) {\n"
                "\t\tbool upper_set = false, lower_set = false;\n"
                "\t\tu8 data_low = 0, data_high = 0;\n"
                "\t\tu16 code = 0;\n"
                "\t\tint temp;\n"
                "\n"
                "\t\tif (!chip->sensor[i].non_thermal &&\n"
                "\t\t\t\tIS_ERR(chip->sensor[i].tzd)) {\n"
                "\t\t\tpr_err(\"thermal device not found\\n\");\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
                "\tfor (i = 0; i < chip->dt_channels && (2 * i + 1) < sizeof(buf); i++) {\n"
                "\t\tbool upper_set = false, lower_set = false;\n"
                "\t\tu8 data_low = 0, data_high = 0;\n"
                "\t\tu16 code = 0;\n"
                "\t\tint temp;\n"
                "\n"
                "\t\tif (!chip->sensor[i].non_thermal &&\n"
                "\t\t\t\tIS_ERR_OR_NULL(chip->sensor[i].tzd)) {\n"
                "\t\t\tpr_err(\"thermal device not found\\n\");\n"
                "\t\t\tstatus_low >>= 1;\n"
                "\t\t\tstatus_high >>= 1;\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
            ),
            (
                "\t\t\t\tqueue_work(chip->sensor[i].req_wq,\n"
                "\t\t\t\t\t\t&chip->sensor[i].work);\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (upper_set) {\n"
                "\t\t\t\tmutex_lock(&chip->adc_mutex_lock);\n"
                "\t\t\t\tchip->sensor[i].high_thr_en = 0;\n"
                "\t\t\t\tchip->sensor[i].high_thr_triggered = true;\n"
                "\t\t\t\tmutex_unlock(&chip->adc_mutex_lock);\n"
                "\t\t\t\tqueue_work(chip->sensor[i].req_wq,\n"
                "\t\t\t\t\t\t&chip->sensor[i].work);",
                "\t\t\t\tif (chip->sensor[i].req_wq)\n"
                "\t\t\t\t\tqueue_work(chip->sensor[i].req_wq,\n"
                "\t\t\t\t\t\t&chip->sensor[i].work);\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (upper_set) {\n"
                "\t\t\t\tmutex_lock(&chip->adc_mutex_lock);\n"
                "\t\t\t\tchip->sensor[i].high_thr_en = 0;\n"
                "\t\t\t\tchip->sensor[i].high_thr_triggered = true;\n"
                "\t\t\t\tmutex_unlock(&chip->adc_mutex_lock);\n"
                "\t\t\t\tif (chip->sensor[i].req_wq)\n"
                "\t\t\t\t\tqueue_work(chip->sensor[i].req_wq,\n"
                "\t\t\t\t\t\t&chip->sensor[i].work);",
            ),
            (
                "\tif (dt_chans > channels_available) {",
                "\tif (dt_chans > channels_available || dt_chans > 8) {",
            ),
            (
                "\tu8 data = 0;\n"
                "\tint i;\n"
                "\n"
                "\tfor (i = 0; i < chip->dt_channels; i++)\n"
                "\t\tif (chip->sensor[i].req_wq)\n"
                "\t\t\tdestroy_workqueue(chip->sensor[i].req_wq);",
                "\tu8 data = 0;\n"
                "\tint i, irq;\n"
                "\n"
                "\tirq = platform_get_irq_byname(to_platform_device(chip->dev),\n"
                "\t\t\t\t      \"threshold\");\n"
                "\tif (irq >= 0)\n"
                "\t\tdisable_irq(irq);\n"
                "\n"
                "\tfor (i = 0; i < chip->dt_channels; i++) {\n"
                "\t\tif (chip->sensor[i].req_wq) {\n"
                "\t\t\tstruct workqueue_struct *wq = chip->sensor[i].req_wq;\n"
                "\n"
                "\t\t\tchip->sensor[i].req_wq = NULL;\n"
                "\t\t\tdestroy_workqueue(wq);\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tlist_del(&chip->list);",
                "\tif (chip->device_list) {\n"
                "\t\tlist_del_init(&chip->list);\n"
                "\t\tchip->device_list = NULL;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 23. drivers/thermal/qcom/bcl_pmic5.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/bcl_pmic5.c",
        "/* COS17_R12_W2_BCL_PMIC5_FIX */",
        "bcl_pmic5: fix PTR_ERR(NULL), 64-bit math, ccm clamp, irq tz_dev race",
        [
            (
                "\tif (ibat_use_qg_adc)\n"
                "\t\t*val = (int)div_s64(*val * 2000 * 2, scaling_factor);\n"
                "\telse if (no_bit_shift)\n"
                "\t\t*val = (int)div_s64(*val * 1000 * bcl_ibat_ext_ranges[BCL_IBAT_RANGE_LVL0],\n"
                "\t\t\t\tscaling_factor);\n"
                "\telse\n"
                "\t\t*val = (int)div_s64(*val * 2000 * bcl_ibat_ext_ranges[BCL_IBAT_RANGE_LVL0],\n"
                "\t\t\t\tscaling_factor);",
                "\tif (!scaling_factor) /* COS17_R12_W2_BCL_PMIC5_FIX */\n"
                "\t\treturn;\n"
                "\tif (ibat_use_qg_adc)\n"
                "\t\t*val = (int)div_s64((s64)*val * 2000 * 2, scaling_factor);\n"
                "\telse if (no_bit_shift)\n"
                "\t\t*val = (int)div_s64((s64)*val * 1000 * bcl_ibat_ext_ranges[BCL_IBAT_RANGE_LVL0],\n"
                "\t\t\t\tscaling_factor);\n"
                "\telse\n"
                "\t\t*val = (int)div_s64((s64)*val * 2000 * bcl_ibat_ext_ranges[BCL_IBAT_RANGE_LVL0],\n"
                "\t\t\t\tscaling_factor);",
            ),
            (
                "\tif (ibat_use_qg_adc)\n"
                "\t\t*val = (int)div_s64(*val * scaling_factor, 2 * 1000);\n"
                "\telse\n"
                "\t\t*val = (int)div_s64(*val * scaling_factor,\n"
                "\t\t\t\t1000 * bcl_ibat_ext_ranges[BCL_IBAT_RANGE_LVL0]);",
                "\tif (ibat_use_qg_adc)\n"
                "\t\t*val = (int)div_s64((s64)*val * scaling_factor, 2 * 1000);\n"
                "\telse\n"
                "\t\t*val = (int)div_s64((s64)*val * scaling_factor,\n"
                "\t\t\t\t1000 * bcl_ibat_ext_ranges[BCL_IBAT_RANGE_LVL0]);",
            ),
            (
                "static int8_t convert_ibat_to_ccm_val(int ibat)\n"
                "{\n"
                "\tint8_t val = BCL_IBAT_CCM_MAX_VAL;\n"
                "\n"
                "\tval = (int8_t)((ibat - BCL_IBAT_CCM_OFFSET) / BCL_IBAT_CCM_LSB);\n"
                "\n"
                "\tif (val > BCL_IBAT_CCM_MAX_VAL) {\n"
                "\t\tpr_err(\n"
                "\t\t\"CCM thresh:%d is invalid, use MAX supported threshold\\n\",\n"
                "\t\t\tibat);\n"
                "\t\tval = BCL_IBAT_CCM_MAX_VAL;\n"
                "\t}\n"
                "\n"
                "\treturn val;\n"
                "}",
                "static int8_t convert_ibat_to_ccm_val(int ibat)\n"
                "{\n"
                "\tint val;\n"
                "\n"
                "\tval = (ibat < BCL_IBAT_CCM_OFFSET) ? 0 :\n"
                "\t\t(ibat - BCL_IBAT_CCM_OFFSET) / BCL_IBAT_CCM_LSB;\n"
                "\n"
                "\tif (val > BCL_IBAT_CCM_MAX_VAL) {\n"
                "\t\tpr_err(\n"
                "\t\t\"CCM thresh:%d is invalid, use MAX supported threshold\\n\",\n"
                "\t\t\tibat);\n"
                "\t\tval = BCL_IBAT_CCM_MAX_VAL;\n"
                "\t}\n"
                "\n"
                "\treturn (int8_t)val;\n"
                "}",
            ),
            (
                "\tif (irq_status & perph_data->status_bit_idx) {\n"
                "\t\tpr_debug(\n"
                "\t\t\"Irq:%d triggered for bcl type:%s. status:%u ibat=%d vbat=%d\\n\",\n"
                "\t\t\tirq, bcl_int_names[perph_data->type],\n"
                "\t\t\tirq_status, ibat, vbat);\n"
                "\t\tBCL_IPC(bcl_perph,\n"
                "\t\t\"Irq:%d triggered for bcl type:%s. status:%u ibat=%d vbat=%d\\n\",\n"
                "\t\t\tirq, bcl_int_names[perph_data->type],\n"
                "\t\t\tirq_status, ibat, vbat);\n"
                "\t\tof_thermal_handle_trip_temp(perph_data->dev->dev,\n"
                "\t\t\t\tperph_data->tz_dev,\n"
                "\t\t\t\tperph_data->status_bit_idx);\n"
                "\t}",
                "\tif ((irq_status & perph_data->status_bit_idx) &&\n"
                "\t    perph_data->type < BCL_TYPE_MAX && perph_data->tz_dev) {\n"
                "\t\tpr_debug(\n"
                "\t\t\"Irq:%d triggered for bcl type:%s. status:%u ibat=%d vbat=%d\\n\",\n"
                "\t\t\tirq, bcl_int_names[perph_data->type],\n"
                "\t\t\tirq_status, ibat, vbat);\n"
                "\t\tBCL_IPC(bcl_perph,\n"
                "\t\t\"Irq:%d triggered for bcl type:%s. status:%u ibat=%d vbat=%d\\n\",\n"
                "\t\t\tirq, bcl_int_names[perph_data->type],\n"
                "\t\t\tirq_status, ibat, vbat);\n"
                "\t\tof_thermal_handle_trip_temp(perph_data->dev->dev,\n"
                "\t\t\t\tperph_data->tz_dev,\n"
                "\t\t\t\tperph_data->status_bit_idx);\n"
                "\t}",
            ),
            (
                "\tif (IS_ERR_OR_NULL(buf)) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to read nvmem cell %s\\n\", name);\n"
                "\t\treturn PTR_ERR(buf);\n"
                "\t}",
                "\tif (IS_ERR_OR_NULL(buf)) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to read nvmem cell %s\\n\", name);\n"
                "\t\treturn buf ? PTR_ERR(buf) : -ENODATA;\n"
                "\t}",
            ),
            (
                "static void bcl_iadc_bf_degl_set(struct bcl_device *bcl_perph, int time)\n"
                "{\n"
                "\tint ret;\n"
                "\tint data = 0;",
                "static void bcl_iadc_bf_degl_set(struct bcl_device *bcl_perph, int time)\n"
                "{\n"
                "\tint ret;\n"
                "\tunsigned int data = 0;",
            ),
            (
                "\terr = bcl_get_devicetree_data(pdev, bcl_perph);\n"
                "\tif (err) {\n"
                "\t\tbcl_device_ct--;\n"
                "\t\treturn err;\n"
                "\t}",
                "\terr = bcl_get_devicetree_data(pdev, bcl_perph);\n"
                "\tif (err) {\n"
                "\t\tbcl_device_ct--;\n"
                "\t\tbcl_devices[bcl_device_ct] = NULL;\n"
                "\t\treturn err;\n"
                "\t}",
            ),
            (
                "\tsnprintf(bcl_name, sizeof(bcl_name), \"bcl_0x%04x_%d\",",
                "\tscnprintf(bcl_name, sizeof(bcl_name), \"bcl_0x%04x_%d\",",
            ),
            (
                "static void bcl_shutdown(struct platform_device *pdev)\n"
                "{\n"
                "\tint ret;\n"
                "\tint data = 0;\n"
                "        struct bcl_device *bcl_perph =\n"
                "                (struct bcl_device *)dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tret = bcl_read_register(bcl_perph, BCL_MONITOR_EN, &data);",
                "static void bcl_shutdown(struct platform_device *pdev)\n"
                "{\n"
                "\tint ret;\n"
                "\tunsigned int data = 0;\n"
                "\tstruct bcl_device *bcl_perph =\n"
                "\t\t(struct bcl_device *)dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tif (!bcl_perph)\n"
                "\t\treturn;\n"
                "\tret = bcl_read_register(bcl_perph, BCL_MONITOR_EN, &data);",
            ),
        ],
    )

    # =========================================================================
    # 24. drivers/thermal/qcom/bcl_soc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/bcl_soc.c",
        "/* COS17_R12_W2_BCL_SOC_FIX */",
        "bcl_soc: NULL psy/bcl_perph guards, lock trip_temp, track psy_nb reg",
        [
            (
                "\tbool\t\t\t\t\tirq_enabled;\n",
                "\tbool\t\t\t\t\tirq_enabled; /* COS17_R12_W2_BCL_SOC_FIX */\n"
                "\tbool\t\t\t\t\tpsy_nb_registered;\n",
            ),
            (
                "static int bcl_set_soc(void *data, int low, int high)\n"
                "{\n"
                "\tif (high == bcl_perph->trip_temp)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmutex_lock(&bcl_perph->state_trans_lock);",
                "static int bcl_set_soc(void *data, int low, int high)\n"
                "{\n"
                "\tif (!bcl_perph)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tmutex_lock(&bcl_perph->state_trans_lock);\n"
                "\tif (high == bcl_perph->trip_temp)\n"
                "\t\tgoto unlock_and_exit;",
            ),
            (
                "\tif (strcmp(psy->desc->name, \"battery\"))\n"
                "\t\treturn NOTIFY_OK;\n"
                "\tschedule_work(&bcl_perph->soc_eval_work);",
                "\tif (!bcl_perph || !psy || !psy->desc || !psy->desc->name ||\n"
                "\t    strcmp(psy->desc->name, \"battery\"))\n"
                "\t\treturn NOTIFY_OK;\n"
                "\tschedule_work(&bcl_perph->soc_eval_work);",
            ),
            (
                "static int bcl_soc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tpower_supply_unreg_notifier(&bcl_perph->psy_nb);\n"
                "\tflush_work(&bcl_perph->soc_eval_work);\n"
                "\tif (bcl_perph->tz_dev)\n"
                "\t\tthermal_zone_of_sensor_unregister(&pdev->dev,\n"
                "\t\t\t\tbcl_perph->tz_dev);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "static int bcl_soc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tif (!bcl_perph)\n"
                "\t\treturn 0;\n"
                "\tif (bcl_perph->psy_nb_registered) {\n"
                "\t\tpower_supply_unreg_notifier(&bcl_perph->psy_nb);\n"
                "\t\tbcl_perph->psy_nb_registered = false;\n"
                "\t}\n"
                "\tif (bcl_perph->tz_dev)\n"
                "\t\tthermal_zone_of_sensor_unregister(&pdev->dev,\n"
                "\t\t\t\tbcl_perph->tz_dev);\n"
                "\tmutex_lock(&bcl_perph->state_trans_lock);\n"
                "\tbcl_perph->irq_enabled = false;\n"
                "\tmutex_unlock(&bcl_perph->state_trans_lock);\n"
                "\tcancel_work_sync(&bcl_perph->soc_eval_work);\n"
                "\tbcl_perph->tz_dev = NULL;\n"
                "\tmutex_destroy(&bcl_perph->state_trans_lock);\n"
                "\tbcl_perph = NULL;\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "\tret = power_supply_reg_notifier(&bcl_perph->psy_nb);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"soc notifier registration error. defer. err:%d\\n\",\n"
                "\t\t\tret);\n"
                "\t\tret = -EPROBE_DEFER;\n"
                "\t\tgoto bcl_soc_probe_exit;\n"
                "\t}",
                "\tret = power_supply_reg_notifier(&bcl_perph->psy_nb);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"soc notifier registration error. defer. err:%d\\n\",\n"
                "\t\t\tret);\n"
                "\t\tret = -EPROBE_DEFER;\n"
                "\t\tgoto bcl_soc_probe_exit;\n"
                "\t}\n"
                "\tbcl_perph->psy_nb_registered = true;",
            ),
        ],
    )

    # =========================================================================
    # 25. drivers/thermal/qcom/cpu_hotplug.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/cpu_hotplug.c",
        "/* COS17_R12_W2_CPU_HOTPLUG_FIX */",
        "cpu_hotplug: lock state check/rollback, -ENODEV, NULL phandle, scnprintf",
        [
            (
                "\t/* Check if the old cooling action is same as new cooling action */\n"
                "\tif (cpu_hot_cdev->cpu_hot_state == state)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmutex_lock(&cpu_hot_lock);\n"
                "\tcpu = cpu_hot_cdev->cpu_id;\n"
                "\tcpu_hot_cdev->cpu_hot_state = state;\n"
                "\tmutex_unlock(&cpu_hot_lock);\n"
                "\tcpu_dev = get_cpu_device(cpu);\n"
                "\tif (!cpu_dev) {\n"
                "\t\tpr_err(\"CPU:%d cpu dev error\\n\", cpu);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tif (state == CPU_HOTPLUG_LEVEL) {\n"
                "\t\tret = device_offline(cpu_dev);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tpr_err(\"CPU:%d offline error:%d\\n\", cpu, ret);\n"
                "\t} else {\n"
                "\t\tret = device_online(cpu_dev);\n"
                "\t\tif (ret)\n"
                "\t\t\tpr_err(\"CPU:%d online error:%d\\n\", cpu, ret);\n"
                "\t}\n"
                "\tif (ret == 1) {\n"
                "\t\t/* Device is already online or offline. This is not an error */\n"
                "\t\tret = 0;\n"
                "\t}",
                "\tmutex_lock(&cpu_hot_lock); /* COS17_R12_W2_CPU_HOTPLUG_FIX */\n"
                "\t/* Check if the old cooling action is same as new cooling action */\n"
                "\tif (cpu_hot_cdev->cpu_hot_state == state) {\n"
                "\t\tmutex_unlock(&cpu_hot_lock);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tcpu = cpu_hot_cdev->cpu_id;\n"
                "\tcpu_hot_cdev->cpu_hot_state = state;\n"
                "\tmutex_unlock(&cpu_hot_lock);\n"
                "\tcpu_dev = get_cpu_device(cpu);\n"
                "\tif (!cpu_dev) {\n"
                "\t\tpr_err(\"CPU:%d cpu dev error\\n\", cpu);\n"
                "\t\tmutex_lock(&cpu_hot_lock);\n"
                "\t\tcpu_hot_cdev->cpu_hot_state = !state;\n"
                "\t\tmutex_unlock(&cpu_hot_lock);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\tif (state == CPU_HOTPLUG_LEVEL) {\n"
                "\t\tret = device_offline(cpu_dev);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tpr_err(\"CPU:%d offline error:%d\\n\", cpu, ret);\n"
                "\t} else {\n"
                "\t\tret = device_online(cpu_dev);\n"
                "\t\tif (ret)\n"
                "\t\t\tpr_err(\"CPU:%d online error:%d\\n\", cpu, ret);\n"
                "\t}\n"
                "\tif (ret == 1) {\n"
                "\t\t/* Device is already online or offline. This is not an error */\n"
                "\t\tret = 0;\n"
                "\t} else if (ret < 0) {\n"
                "\t\tmutex_lock(&cpu_hot_lock);\n"
                "\t\tcpu_hot_cdev->cpu_hot_state = !state;\n"
                "\t\tmutex_unlock(&cpu_hot_lock);\n"
                "\t}",
            ),
            (
                "\tsnprintf(cdev_name, THERMAL_NAME_LENGTH, \"cpu-hotplug%d\",",
                "\tscnprintf(cdev_name, THERMAL_NAME_LENGTH, \"cpu-hotplug%d\",",
            ),
            (
                "\t\tdev_phandle = of_parse_phandle(subsys_np, \"qcom,cpu\", 0);\n"
                "\t\tfor_each_possible_cpu(cpu) {",
                "\t\tdev_phandle = of_parse_phandle(subsys_np, \"qcom,cpu\", 0);\n"
                "\t\tif (!dev_phandle) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Invalid CPU phandle\\n\");\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tfor_each_possible_cpu(cpu) {",
            ),
            (
                "\t\tlist_add(&cpu_hot_cdev->node, &cpu_hot_cdev_list);",
                "\t\tmutex_lock(&cpu_hot_lock);\n"
                "\t\tlist_add(&cpu_hot_cdev->node, &cpu_hot_cdev_list);\n"
                "\t\tmutex_unlock(&cpu_hot_lock);",
            ),
        ],
    )

    # =========================================================================
    # 26. drivers/thermal/qcom/cpu_isolate.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/cpu_isolate.c",
        "/* COS17_R12_W2_CPU_ISOLATE_FIX */",
        "cpu_isolate: lock state check/list_add, -ENODEV, NULL phandle, scnprintf",
        [
            (
                "\t/* Check if the old cooling action is same as new cooling action */\n"
                "\tif (cpu_isolate_cdev->cpu_isolate_state == state)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmutex_lock(&cpu_isolate_lock);\n"
                "\tcpu = cpu_isolate_cdev->cpu_id;",
                "\tmutex_lock(&cpu_isolate_lock); /* COS17_R12_W2_CPU_ISOLATE_FIX */\n"
                "\t/* Check if the old cooling action is same as new cooling action */\n"
                "\tif (cpu_isolate_cdev->cpu_isolate_state == state) {\n"
                "\t\tmutex_unlock(&cpu_isolate_lock);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tcpu = cpu_isolate_cdev->cpu_id;",
            ),
            (
                "\t\t\tif (!cpu_dev) {\n"
                "\t\t\t\tpr_err(\"CPU:%d cpu dev error\\n\", cpu);\n"
                "\t\t\t\tmutex_unlock(&cpu_isolate_lock);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}",
                "\t\t\tif (!cpu_dev) {\n"
                "\t\t\t\tpr_err(\"CPU:%d cpu dev error\\n\", cpu);\n"
                "\t\t\t\tmutex_unlock(&cpu_isolate_lock);\n"
                "\t\t\t\treturn -ENODEV;\n"
                "\t\t\t}",
            ),
            (
                "\tsnprintf(cdev_name, THERMAL_NAME_LENGTH, \"cpu-isolate%d\",",
                "\tscnprintf(cdev_name, THERMAL_NAME_LENGTH, \"cpu-isolate%d\",",
            ),
            (
                "\t\tdev_phandle = of_parse_phandle(subsys_np, \"qcom,cpu\", 0);\n"
                "\t\tfor_each_possible_cpu(cpu) {",
                "\t\tdev_phandle = of_parse_phandle(subsys_np, \"qcom,cpu\", 0);\n"
                "\t\tif (!dev_phandle) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Invalid CPU phandle\\n\");\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tfor_each_possible_cpu(cpu) {",
            ),
            (
                "\t\tlist_add(&cpu_isolate_cdev->node, &cpu_isolate_cdev_list);",
                "\t\tmutex_lock(&cpu_isolate_lock);\n"
                "\t\tlist_add(&cpu_isolate_cdev->node, &cpu_isolate_cdev_list);\n"
                "\t\tmutex_unlock(&cpu_isolate_lock);",
            ),
        ],
    )

    # =========================================================================
    # 27. drivers/thermal/qcom/cpu_voltage_cooling.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/cpu_voltage_cooling.c",
        "/* COS17_R12_W2_CPU_VOLT_FIX */",
        "cpu_voltage_cooling: fix qos unwind, cdev IS_ERR, fmt str, count reset",
        [
            (
                "\t\tpr_info(\"freq1:%u freq2:%u\\n\", freq_map[idz].frequency[0],",
                "\t\tpr_info(\"freq1:%lu freq2:%lu\\n\", freq_map[idz].frequency[0], /* COS17_R12_W2_CPU_VOLT_FIX */",
            ),
            (
                "\tint idx = 0, ret = 0;\n"
                "\tstruct cpufreq_policy *policy;",
                "\tint idx = 0, added = 0, ret = 0;\n"
                "\tstruct cpufreq_policy *policy;",
            ),
            (
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"CPU%d Failed to add freq constraint (%d)\\n\",\n"
                "\t\t\t\t\tcc_cdev->cpu_map[idx], ret);\n"
                "\t\t\tgoto cc_err_exit;\n"
                "\t\t}\n"
                "\t}\n"
                "\tsnprintf(cc_cdev->cdev_name, THERMAL_NAME_LENGTH,\n"
                "\t\t\tnp->name);\n"
                "\tcc_cdev->cdev = thermal_of_cooling_device_register(\n"
                "\t\t\t\t\tnp, cc_cdev->cdev_name, cc_cdev,\n"
                "\t\t\t\t\t&cc_cooling_ops);\n"
                "\tlist_add(&cc_cdev->node, &cc_cdev_list);\n"
                "\tmutex_unlock(&cc_list_lock);\n"
                "\n"
                "\treturn 0;\n"
                "cc_err_exit:\n"
                "\tmutex_unlock(&cc_list_lock);\n"
                "\tfor (idx = 0; idx < CPU_MAP_CT; idx++)\n"
                "\t\tfreq_qos_remove_request(&cc_cdev->cc_qos_req[idx]);",
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"CPU%d Failed to add freq constraint (%d)\\n\",\n"
                "\t\t\t\t\tcc_cdev->cpu_map[idx], ret);\n"
                "\t\t\tgoto cc_err_exit;\n"
                "\t\t}\n"
                "\t\tadded++;\n"
                "\t}\n"
                "\tstrlcpy(cc_cdev->cdev_name, np->name, THERMAL_NAME_LENGTH);\n"
                "\tcc_cdev->cdev = thermal_of_cooling_device_register(\n"
                "\t\t\t\t\tnp, cc_cdev->cdev_name, cc_cdev,\n"
                "\t\t\t\t\t&cc_cooling_ops);\n"
                "\tif (IS_ERR(cc_cdev->cdev)) {\n"
                "\t\tret = PTR_ERR(cc_cdev->cdev);\n"
                "\t\tcc_cdev->cdev = NULL;\n"
                "\t\tgoto cc_err_exit;\n"
                "\t}\n"
                "\tlist_add(&cc_cdev->node, &cc_cdev_list);\n"
                "\tmutex_unlock(&cc_list_lock);\n"
                "\n"
                "\treturn 0;\n"
                "cc_err_exit:\n"
                "\tmutex_unlock(&cc_list_lock);\n"
                "\tfor (idx = 0; idx < added; idx++)\n"
                "\t\tfreq_qos_remove_request(&cc_cdev->cc_qos_req[idx]);",
            ),
            (
                "\tint cpu_count = 0;\n"
                "\tu32 cpu_map[CPU_MAP_CT];\n"
                "\n"
                "\tfor_each_available_child_of_node(np, subsys_np) {\n"
                "\t\tcpu_count = of_count_phandle_with_args(subsys_np, \"qcom,cluster0\",\n"
                "\t\t\t\t\t\t\tNULL);\n"
                "\t\tfor (idx = 0; idx < cpu_count; idx++) {\n"
                "\t\t\tdev_phandle = of_parse_phandle(subsys_np, \"qcom,cluster0\",\n"
                "\t\t\t\t\t\t\tidx);",
                "\tint cpu_count = 0;\n"
                "\tint cpu_map[CPU_MAP_CT] = { 0 };\n"
                "\n"
                "\tfor_each_available_child_of_node(np, subsys_np) {\n"
                "\t\tcount = 0;\n"
                "\t\tcpu_count = of_count_phandle_with_args(subsys_np, \"qcom,cluster0\",\n"
                "\t\t\t\t\t\t\tNULL);\n"
                "\t\tfor (idx = 0; idx < cpu_count; idx++) {\n"
                "\t\t\tdev_phandle = of_parse_phandle(subsys_np, \"qcom,cluster0\",\n"
                "\t\t\t\t\t\t\tidx);\n"
                "\t\t\tif (!dev_phandle)\n"
                "\t\t\t\tcontinue;",
            ),
            (
                "\t\t\tdev_phandle = of_parse_phandle(subsys_np, \"qcom,cluster1\",\n"
                "\t\t\t\t\t\t\tidx);",
                "\t\t\tdev_phandle = of_parse_phandle(subsys_np, \"qcom,cluster1\",\n"
                "\t\t\t\t\t\t\tidx);\n"
                "\t\t\tif (!dev_phandle)\n"
                "\t\t\t\tcontinue;",
            ),
        ],
    )

    # 28. drivers/thermal/qcom/ddr_cdev.c — CLEAN (no findings)

    # =========================================================================
    # 29. drivers/thermal/qcom/max31760_fan.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/max31760_fan.c",
        "/* COS17_R12_W2_MAX31760_FIX */",
        "max31760_fan: fix gpio_free on fail, vreg unwind, drvdata clear, strlcpy",
        [
            (
                "\tsnprintf(cdev_name, THERMAL_NAME_LENGTH, \"fan-max31760\");",
                "\tstrlcpy(cdev_name, \"fan-max31760\", sizeof(cdev_name)); /* COS17_R12_W2_MAX31760_FIX */",
            ),
            (
                "\tret = gpio_request(pdata->max31760_en_gpio, \"max31760_en_gpio\");\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"max31760 enable gpio request failed, ret:%d\\n\", ret);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tmax31760_enable_gpio(pdata, 1);\n"
                "\n"
                "\treturn ret;\n"
                "\n"
                "error:\n"
                "\tgpio_free(pdata->max31760_en_gpio);\n"
                "\treturn ret;",
                "\tret = gpio_request(pdata->max31760_en_gpio, \"max31760_en_gpio\");\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"max31760 enable gpio request failed, ret:%d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tmax31760_enable_gpio(pdata, 1);\n"
                "\n"
                "\treturn 0;",
            ),
            (
                "\tpdata->vcca_reg = devm_regulator_get(pdata->dev, \"maxim,vcca\");\n"
                "\tif (IS_ERR(pdata->vcca_reg)) {\n"
                "\t\tret = PTR_ERR(pdata->vcca_reg);\n"
                "\t\tdev_err(pdata->dev, \"couldn't get vcca_reg regulator, ret:%d\\n\", ret);\n"
                "\t\tpdata->vcca_reg = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tregulator_set_voltage(pdata->vcca_reg, VCCA_MIN_UV, VCCA_MAX_UV);\n"
                "\tregulator_set_load(pdata->vcca_reg, VCCA_LOAD_UA);\n"
                "\tret = regulator_enable(pdata->vcca_reg);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(pdata->dev, \"vcca_reg regulator failed, ret:%d\\n\", ret);\n"
                "\t\tregulator_set_voltage(pdata->vcca_reg, 0, VCCA_MAX_UV);\n"
                "\t\tregulator_set_load(pdata->vcca_reg, 0);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tpdata->vcca_reg = devm_regulator_get(pdata->dev, \"maxim,vcca\");\n"
                "\tif (IS_ERR(pdata->vcca_reg)) {\n"
                "\t\tret = PTR_ERR(pdata->vcca_reg);\n"
                "\t\tdev_err(pdata->dev, \"couldn't get vcca_reg regulator, ret:%d\\n\", ret);\n"
                "\t\tpdata->vcca_reg = NULL;\n"
                "\t\tregulator_disable(pdata->vdd_reg);\n"
                "\t\tregulator_set_voltage(pdata->vdd_reg, 0, VDD_MAX_UV);\n"
                "\t\tregulator_set_load(pdata->vdd_reg, 0);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tregulator_set_voltage(pdata->vcca_reg, VCCA_MIN_UV, VCCA_MAX_UV);\n"
                "\tregulator_set_load(pdata->vcca_reg, VCCA_LOAD_UA);\n"
                "\tret = regulator_enable(pdata->vcca_reg);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(pdata->dev, \"vcca_reg regulator failed, ret:%d\\n\", ret);\n"
                "\t\tregulator_set_voltage(pdata->vcca_reg, 0, VCCA_MAX_UV);\n"
                "\t\tregulator_set_load(pdata->vcca_reg, 0);\n"
                "\t\tregulator_disable(pdata->vdd_reg);\n"
                "\t\tregulator_set_voltage(pdata->vdd_reg, 0, VDD_MAX_UV);\n"
                "\t\tregulator_set_load(pdata->vdd_reg, 0);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\tthermal_cooling_device_unregister(pdata->cdev);\n"
                "\tregulator_disable(pdata->vdd_reg);\n"
                "\tregulator_disable(pdata->vcca_reg);\n"
                "\tmax31760_enable_gpio(pdata, 0);\n"
                "\tgpio_free(pdata->max31760_en_gpio);",
                "\tif (pdata->cdev)\n"
                "\t\tthermal_cooling_device_unregister(pdata->cdev);\n"
                "\tif (pdata->vdd_reg && !atomic_read(&pdata->in_suspend))\n"
                "\t\tregulator_disable(pdata->vdd_reg);\n"
                "\tif (pdata->vcca_reg)\n"
                "\t\tregulator_disable(pdata->vcca_reg);\n"
                "\tmax31760_enable_gpio(pdata, 0);\n"
                "\tgpio_free(pdata->max31760_en_gpio);\n"
                "\ti2c_set_clientdata(client, NULL);\n"
                "\tdev_set_drvdata(&client->dev, NULL);",
            ),
        ],
    )

    # =========================================================================
    # 30. drivers/thermal/qcom/msm_lmh_dcvs.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/msm_lmh_dcvs.c",
        "/* COS17_R12_W2_MSM_LMH_DCVS_FIX */",
        "msm_lmh_dcvs: fix OPP refcount leaks, NR_CPUS bounds, PTR_ERR(NULL)",
        [
            (
                "\tfor_each_cpu(cpu, &hw->core_map) {\n"
                "\t\tfreq_ceil = UINT_MAX;\n"
                "\t\tfreq_floor = 0;\n"
                "\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\tif (!cpu_dev) {\n"
                "\t\t\tpr_err(\"Error in get CPU%d device\\n\", cpu);\n"
                "\t\t\tidx++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tdev_pm_opp_find_freq_floor(cpu_dev, &freq_ceil);\n"
                "\t\tdev_pm_opp_find_freq_ceil(cpu_dev, &freq_floor);\n"
                "\n"
                "\t\thw->max_freq[idx] = freq_ceil / 1000;\n"
                "\t\tidx++;\n"
                "\t}",
                "\tfor_each_cpu(cpu, &hw->core_map) { /* COS17_R12_W2_MSM_LMH_DCVS_FIX */\n"
                "\t\tstruct dev_pm_opp *opp;\n"
                "\n"
                "\t\tif (idx >= NR_CPUS)\n"
                "\t\t\tbreak;\n"
                "\t\tfreq_ceil = UINT_MAX;\n"
                "\t\tfreq_floor = 0;\n"
                "\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\tif (!cpu_dev) {\n"
                "\t\t\tpr_err(\"Error in get CPU%d device\\n\", cpu);\n"
                "\t\t\tidx++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\topp = dev_pm_opp_find_freq_floor(cpu_dev, &freq_ceil);\n"
                "\t\tif (!IS_ERR(opp))\n"
                "\t\t\tdev_pm_opp_put(opp);\n"
                "\t\topp = dev_pm_opp_find_freq_ceil(cpu_dev, &freq_floor);\n"
                "\t\tif (!IS_ERR(opp))\n"
                "\t\t\tdev_pm_opp_put(opp);\n"
                "\n"
                "\t\thw->max_freq[idx] = freq_ceil / 1000;\n"
                "\t\tidx++;\n"
                "\t}",
            ),
            (
                "\t\tif (IS_ERR(opp_entry) && PTR_ERR(opp_entry) == -ERANGE) {\n"
                "\t\t\topp_entry = dev_pm_opp_find_freq_ceil(cpu_dev,\n"
                "\t\t\t\t\t\t\t\t&freq_val);\n"
                "\t\t\tif (IS_ERR(opp_entry))\n"
                "\t\t\t\tdev_err(cpu_dev,\n"
                "\t\t\t\t\t\"frequency:%lu. opp error:%ld\\n\",\n"
                "\t\t\t\t\tfreq_val, PTR_ERR(opp_entry));\n"
                "\t\t}\n"
                "\t\tif (FREQ_HZ_TO_KHZ(freq_val) == hw->max_freq[idx]) {",
                "\t\tif (IS_ERR(opp_entry) && PTR_ERR(opp_entry) == -ERANGE) {\n"
                "\t\t\topp_entry = dev_pm_opp_find_freq_ceil(cpu_dev,\n"
                "\t\t\t\t\t\t\t\t&freq_val);\n"
                "\t\t\tif (IS_ERR(opp_entry))\n"
                "\t\t\t\tdev_err(cpu_dev,\n"
                "\t\t\t\t\t\"frequency:%lu. opp error:%ld\\n\",\n"
                "\t\t\t\t\tfreq_val, PTR_ERR(opp_entry));\n"
                "\t\t}\n"
                "\t\tif (!IS_ERR(opp_entry))\n"
                "\t\t\tdev_pm_opp_put(opp_entry);\n"
                "\t\tif (idx < NR_CPUS &&\n"
                "\t\t    FREQ_HZ_TO_KHZ(freq_val) == hw->max_freq[idx]) {",
            ),
            (
                "\tif (IS_ERR_OR_NULL(hw->isens_reg[idx])) {\n"
                "\t\tpr_err(\"Regulator:isens_vref init error:%ld\\n\",\n"
                "\t\t\tPTR_ERR(hw->isens_reg[idx]));\n"
                "\t\treturn;\n"
                "\t}",
                "\tif (IS_ERR_OR_NULL(hw->isens_reg[idx])) {\n"
                "\t\tpr_err(\"Regulator:isens_vref init error:%ld\\n\",\n"
                "\t\t\thw->isens_reg[idx] ? PTR_ERR(hw->isens_reg[idx]) : -ENODEV);\n"
                "\t\thw->isens_reg[idx] = NULL;\n"
                "\t\treturn;\n"
                "\t}",
            ),
            (
                "\treturn scnprintf(buf, PAGE_SIZE, \"%lu\\n\", hw->hw_freq_limit);",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%lu\\n\", READ_ONCE(hw->hw_freq_limit));",
            ),
            (
                "\tint affinity = -1;",
                "\tu32 affinity = 0;",
            ),
            (
                "\tfor_each_cpu(cpu, &hw->core_map) {\n"
                "\t\thw->cdev_data[idx].cdev = NULL;\n"
                "\t\thw->cdev_data[idx].max_freq = U32_MAX;\n"
                "\t\thw->max_freq[idx] = U32_MAX;\n"
                "\t\tidx++;\n"
                "\t}",
                "\tfor_each_cpu(cpu, &hw->core_map) {\n"
                "\t\tif (idx >= NR_CPUS)\n"
                "\t\t\tbreak;\n"
                "\t\thw->cdev_data[idx].cdev = NULL;\n"
                "\t\thw->cdev_data[idx].max_freq = U32_MAX;\n"
                "\t\thw->max_freq[idx] = U32_MAX;\n"
                "\t\tidx++;\n"
                "\t}",
            ),
            (
                "\tsnprintf(hw->sensor_name, sizeof(hw->sensor_name), \"limits_sensor-%02d\",",
                "\tscnprintf(hw->sensor_name, sizeof(hw->sensor_name), \"limits_sensor-%02u\",",
            ),
            (
                "\tdevice_create_file(&pdev->dev, &hw->lmh_freq_attr);",
                "\tret = device_create_file(&pdev->dev, &hw->lmh_freq_attr);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"Failed to create lmh_freq_limit sysfs err:%d\\n\", ret);\n"
                "\t\tret = 0;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 31. drivers/thermal/qcom/policy_engine.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/policy_engine.c",
        "/* COS17_R12_W2_POLICY_ENGINE_FIX */",
        "policy_engine: fix PTR_ERR(NULL), devm double-unregister, res fmt",
        [
            (
                "\tdev_dbg(dev, \"pe@0x%x size:%d\\n\", res->start,\n"
                "\t\t\tresource_size(res));",
                "\tdev_dbg(dev, \"pe@%pr\\n\", res); /* COS17_R12_W2_POLICY_ENGINE_FIX */",
            ),
            (
                "\tif (IS_ERR_OR_NULL(pe_sens->tz_dev)) {\n"
                "\t\tret = PTR_ERR(pe_sens->tz_dev);\n"
                "\t\tif (ret != -ENODEV)\n"
                "\t\t\tdev_err(dev, \"sensor register failed. ret:%d\\n\", ret);\n"
                "\t\tpe_sens->tz_dev = NULL;\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tif (IS_ERR_OR_NULL(pe_sens->tz_dev)) {\n"
                "\t\tret = pe_sens->tz_dev ? PTR_ERR(pe_sens->tz_dev) : -ENODEV;\n"
                "\t\tif (ret != -ENODEV)\n"
                "\t\t\tdev_err(dev, \"sensor register failed. ret:%d\\n\", ret);\n"
                "\t\tpe_sens->tz_dev = NULL;\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
            (
                "\t\tthermal_zone_of_sensor_unregister(pe_sens->dev,\n"
                "\t\t\t\tpe_sens->tz_dev);",
                "\t\tdevm_thermal_zone_of_sensor_unregister(pe_sens->dev,\n"
                "\t\t\t\tpe_sens->tz_dev);",
            ),
            (
                "\tthermal_zone_of_sensor_unregister(pe_sens->dev, pe_sens->tz_dev);",
                "\tif (pe_sens && pe_sens->irq_num >= 0) {\n"
                "\t\tdisable_irq_wake(pe_sens->irq_num);\n"
                "\t\tdevm_free_irq(pe_sens->dev, pe_sens->irq_num, pe_sens);\n"
                "\t}\n"
                "\tif (pe_sens && pe_sens->tz_dev) {\n"
                "\t\tdevm_thermal_zone_of_sensor_unregister(pe_sens->dev,\n"
                "\t\t\t\t\t\t      pe_sens->tz_dev);\n"
                "\t\tpe_sens->tz_dev = NULL;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 32. drivers/thermal/qcom/qcom-spmi-temp-alarm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/qcom-spmi-temp-alarm.c",
        "/* COS17_R12_W2_SPMI_TEMP_ALARM_FIX */",
        "qcom-spmi-temp-alarm: trip bounds, temp_map NULL, lock chip->temp, isr",
        [
            (
                "\t\tret = qpnp_tm_update_temp_no_adc(chip);\n"
                "\t\tmutex_unlock(&chip->lock);\n",
                "\t\tret = qpnp_tm_update_temp_no_adc(chip); /* COS17_R12_W2_SPMI_TEMP_ALARM_FIX */\n"
                "\t\tif (!ret)\n"
                "\t\t\t*temp = chip->temp;\n"
                "\t\tmutex_unlock(&chip->lock);\n",
            ),
            (
                "\t\tchip->temp = mili_celsius;\n"
                "\t}\n"
                "\n"
                "\t*temp = chip->temp;",
                "\t\tmutex_lock(&chip->lock);\n"
                "\t\tchip->temp = mili_celsius;\n"
                "\t\t*temp = chip->temp;\n"
                "\t\tmutex_unlock(&chip->lock);\n"
                "\t}",
            ),
            (
                "static int qpnp_tm_update_critical_trip_temp(struct qpnp_tm_chip *chip,\n"
                "\t\t\t\t\t     int temp)\n"
                "{\n"
                "\tlong stage2_threshold_min = (*chip->temp_map)[THRESH_MIN][1];",
                "static int qpnp_tm_update_critical_trip_temp(struct qpnp_tm_chip *chip,\n"
                "\t\t\t\t\t     int temp)\n"
                "{\n"
                "\tlong stage2_threshold_min;\n"
                "\tlong stage2_threshold_max;\n"
                "\tbool disable_s2_shutdown = false;\n"
                "\tbool require_s2_shutdown = false;\n"
                "\tu8 reg;\n"
                "\n"
                "\tif (!chip->temp_map)\n"
                "\t\treturn -EINVAL;\n"
                "\tstage2_threshold_min = (*chip->temp_map)[THRESH_MIN][1];",
            ),
            (
                "\tlong stage2_threshold_max = (*chip->temp_map)[THRESH_MAX][1];\n"
                "\tbool disable_s2_shutdown = false;\n"
                "\tbool require_s2_shutdown = false;\n"
                "\tu8 reg;",
                "\tstage2_threshold_max = (*chip->temp_map)[THRESH_MAX][1];",
            ),
            (
                "\ttrip_points = of_thermal_get_trip_points(chip->tz_dev);\n"
                "\tif (!trip_points)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (trip_points[trip].type != THERMAL_TRIP_CRITICAL)",
                "\tif (!of_thermal_is_trip_valid(chip->tz_dev, trip))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttrip_points = of_thermal_get_trip_points(chip->tz_dev);\n"
                "\tif (!trip_points)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (trip_points[trip].type != THERMAL_TRIP_CRITICAL)",
            ),
            (
                "static irqreturn_t qpnp_tm_isr(int irq, void *data)\n"
                "{\n"
                "\tstruct qpnp_tm_chip *chip = data;\n"
                "\n"
                "\tthermal_zone_device_update(chip->tz_dev, THERMAL_EVENT_UNSPECIFIED);",
                "static irqreturn_t qpnp_tm_isr(int irq, void *data)\n"
                "{\n"
                "\tstruct qpnp_tm_chip *chip = data;\n"
                "\n"
                "\tif (chip->tz_dev)\n"
                "\t\tthermal_zone_device_update(chip->tz_dev, THERMAL_EVENT_UNSPECIFIED);",
            ),
        ],
    )

    # =========================================================================
    # 33. drivers/thermal/qcom/qmi_cooling.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/qmi_cooling.c",
        "/* COS17_R12_W2_QMI_COOLING_FIX */",
        "qmi_cooling: fix cdev ERR_PTR, QMI list bounds, -EREMOTEIO, AB-BA lock",
        [
            (
                "\tstruct qmi_tmd_instance *tmd = qmi_cdev->tmd;\n"
                "\tstruct qmi_txn txn;\n"
                "\n"
                "\tmemset(&req, 0, sizeof(req));",
                "\tstruct qmi_tmd_instance *tmd = qmi_cdev->tmd; /* COS17_R12_W2_QMI_COOLING_FIX */\n"
                "\tstruct qmi_txn txn;\n"
                "\n"
                "\tif (!tmd)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tmemset(&req, 0, sizeof(req));",
            ),
            (
                "\tif (tmd_resp.resp.result != QMI_RESULT_SUCCESS_V01) {\n"
                "\t\tret = tmd_resp.resp.result;\n"
                "\t\tpr_err(\"qmi set state:%d NOT success for %s ret:%d\\n\",\n"
                "\t\t\tstate, qmi_cdev->cdev_name, ret);\n"
                "\t\tgoto qmi_send_exit;\n"
                "\t}",
                "\tif (tmd_resp.resp.result != QMI_RESULT_SUCCESS_V01) {\n"
                "\t\tpr_err(\"qmi set state:%d NOT success for %s res:%d\\n\",\n"
                "\t\t\tstate, qmi_cdev->cdev_name, tmd_resp.resp.result);\n"
                "\t\tret = -EREMOTEIO;\n"
                "\t\tgoto qmi_send_exit;\n"
                "\t}",
            ),
            (
                "\tif (IS_ERR(qmi_cdev->cdev)) {\n"
                "\t\tpr_err(\"Cooling register failed for %s, ret:%ld\\n\",\n"
                "\t\t\tqmi_cdev->cdev_name, PTR_ERR(qmi_cdev->cdev));\n"
                "\t\treturn PTR_ERR(qmi_cdev->cdev);\n"
                "\t}",
                "\tif (IS_ERR(qmi_cdev->cdev)) {\n"
                "\t\tint err = PTR_ERR(qmi_cdev->cdev);\n"
                "\n"
                "\t\tpr_err(\"Cooling register failed for %s, ret:%d\\n\",\n"
                "\t\t\tqmi_cdev->cdev_name, err);\n"
                "\t\tqmi_cdev->cdev = NULL;\n"
                "\t\treturn err;\n"
                "\t}",
            ),
            (
                "\tif (tmd_resp->resp.result != QMI_RESULT_SUCCESS_V01) {\n"
                "\t\tret = tmd_resp->resp.result;\n"
                "\t\tpr_err(\"Get device list NOT success for inst_id:0x%x ret:%d\\n\",\n"
                "\t\t\ttmd->inst_id, ret);\n"
                "\t\tgoto reg_exit;\n"
                "\t}\n"
                "\tmutex_unlock(&tmd->mutex);\n"
                "\n"
                "\tfor (i = 0; i < tmd_resp->mitigation_device_list_len; i++) {",
                "\tif (tmd_resp->resp.result != QMI_RESULT_SUCCESS_V01) {\n"
                "\t\tpr_err(\"Get device list NOT success for inst_id:0x%x res:%d\\n\",\n"
                "\t\t\ttmd->inst_id, tmd_resp->resp.result);\n"
                "\t\tret = -EREMOTEIO;\n"
                "\t\tgoto reg_exit;\n"
                "\t}\n"
                "\tmutex_unlock(&tmd->mutex);\n"
                "\n"
                "\tfor (i = 0; tmd_resp->mitigation_device_list_valid &&\n"
                "\t     i < min_t(u32, tmd_resp->mitigation_device_list_len,\n"
                "\t\t       QMI_TMD_MITIGATION_DEV_LIST_MAX_V01); i++) {",
            ),
            (
                "\tfor (; idx < tmd_inst_cnt; idx++) { /* COS17_R2_QMI_COOLING_FIX */\n"
                "\t\tif (tmd[idx].handle.sock)\n"
                "\t\t\tqmi_handle_release(&tmd[idx].handle);\n"
                "\t\tcancel_work_sync(&tmd[idx].svc_arrive_work);\n"
                "\t\tmutex_lock(&tmd[idx].mutex);\n"
                "\t\tlist_for_each_entry_safe(qmi_cdev, c_next,\n"
                "\t\t\t\t&tmd[idx].tmd_cdev_list, qmi_node) {\n"
                "\t\t\tqmi_cdev->connection_active = false;\n"
                "\t\t\tif (qmi_cdev->cdev)\n"
                "\t\t\t\tthermal_cooling_device_unregister(\n"
                "\t\t\t\t\tqmi_cdev->cdev);\n"
                "\n"
                "\t\t\tlist_del(&qmi_cdev->qmi_node);\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&tmd[idx].mutex);\n"
                "\t}",
                "\tif (!tmd)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (; idx < tmd_inst_cnt; idx++) { /* COS17_R2_QMI_COOLING_FIX */\n"
                "\t\tLIST_HEAD(tmp_list);\n"
                "\n"
                "\t\tif (tmd[idx].handle.sock)\n"
                "\t\t\tqmi_handle_release(&tmd[idx].handle);\n"
                "\t\tcancel_work_sync(&tmd[idx].svc_arrive_work);\n"
                "\t\tmutex_lock(&tmd[idx].mutex);\n"
                "\t\tlist_splice_init(&tmd[idx].tmd_cdev_list, &tmp_list);\n"
                "\t\tlist_for_each_entry(qmi_cdev, &tmp_list, qmi_node)\n"
                "\t\t\tqmi_cdev->connection_active = false;\n"
                "\t\tmutex_unlock(&tmd[idx].mutex);\n"
                "\n"
                "\t\tlist_for_each_entry_safe(qmi_cdev, c_next,\n"
                "\t\t\t\t&tmp_list, qmi_node) {\n"
                "\t\t\tif (qmi_cdev->cdev) {\n"
                "\t\t\t\tthermal_cooling_device_unregister(\n"
                "\t\t\t\t\tqmi_cdev->cdev);\n"
                "\t\t\t\tqmi_cdev->cdev = NULL;\n"
                "\t\t\t}\n"
                "\t\t\tlist_del(&qmi_cdev->qmi_node);\n"
                "\t\t}\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 34. drivers/thermal/qcom/qmi_sensors.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/qmi_sensors.c",
        "/* COS17_R12_W2_QMI_SENSORS_FIX */",
        "qmi_sensors: fix encode/decode_qmi shift UB, NULLs, QMI bounds, dt rc",
        [
            (
                "static int32_t encode_qmi(int32_t val)\n"
                "{\n"
                "\tuint32_t shift = 0, local_val = 0;\n"
                "\tunsigned long temp_val = 0;\n"
                "\n"
                "\tif (val == INT_MAX || val == INT_MIN)\n"
                "\t\treturn 0;\n"
                "\n"
                "\ttemp_val = val = val / 1000;\n"
                "\tif (val < 0) {\n"
                "\t\ttemp_val *= -1;\n"
                "\t\tlocal_val |= 1 << QMI_FL_SIGN_BIT;\n"
                "\t}\n"
                "\tshift = find_last_bit(&temp_val, sizeof(temp_val) * 8);\n"
                "\tlocal_val |= ((shift + 127) << QMI_MANTISSA_MSB);\n"
                "\ttemp_val &= ~(1 << shift);\n"
                "\n"
                "\tlocal_val |= temp_val << (QMI_MANTISSA_MSB - shift);\n"
                "\tpr_debug(\"inp:%d shift:%d out:%x temp_val:%x\\n\",\n"
                "\t\t\tval, shift, local_val, temp_val);\n"
                "\n"
                "\treturn local_val;\n"
                "}\n"
                "\n"
                "static int32_t decode_qmi(int32_t val)\n"
                "{\n"
                "\tint32_t sign = 0, shift = 0, local_val;\n"
                "\n"
                "\tsign = (val & QMI_FL_SIGN) ? -1 : 1;\n"
                "\tshift = (val & QMI_FL_EXP) >> QMI_MANTISSA_MSB;\n"
                "\tshift = QMI_MANTISSA_MSB - (shift - 127);\n"
                "\tlocal_val = (val & QMI_FL_MANTISSA) | QMI_FL_NORM;\n"
                "\tpr_debug(\"val:0x%x sign:%d shift:%d mantissa:%x temp:%d\\n\",\n"
                "\t\t\tval, sign, shift, local_val,\n"
                "\t\t\tsign * (local_val >> shift));\n"
                "\n"
                "\treturn sign * (local_val >> shift);\n"
                "}",
                "static int32_t encode_qmi(int32_t val)\n"
                "{\n"
                "\tuint32_t shift = 0, local_val = 0; /* COS17_R12_W2_QMI_SENSORS_FIX */\n"
                "\tunsigned long temp_val = 0;\n"
                "\n"
                "\tif (val == INT_MAX || val == INT_MIN)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tval = val / 1000;\n"
                "\tif (!val)\n"
                "\t\treturn 0;\n"
                "\tif (val < 0) {\n"
                "\t\ttemp_val = (unsigned long)(-(s64)val);\n"
                "\t\tlocal_val |= 1U << QMI_FL_SIGN_BIT;\n"
                "\t} else {\n"
                "\t\ttemp_val = (unsigned long)val;\n"
                "\t}\n"
                "\tshift = find_last_bit(&temp_val, sizeof(temp_val) * 8);\n"
                "\tif (shift >= 32)\n"
                "\t\treturn 0;\n"
                "\tlocal_val |= ((shift + 127U) << QMI_MANTISSA_MSB);\n"
                "\ttemp_val &= ~(1UL << shift);\n"
                "\n"
                "\tif (shift <= QMI_MANTISSA_MSB)\n"
                "\t\tlocal_val |= (uint32_t)(temp_val << (QMI_MANTISSA_MSB - shift));\n"
                "\telse\n"
                "\t\tlocal_val |= (uint32_t)(temp_val >> (shift - QMI_MANTISSA_MSB));\n"
                "\tpr_debug(\"inp:%d shift:%u out:%x temp_val:%lx\\n\",\n"
                "\t\t\tval, shift, local_val, temp_val);\n"
                "\n"
                "\treturn (int32_t)local_val;\n"
                "}\n"
                "\n"
                "static int32_t decode_qmi(int32_t val)\n"
                "{\n"
                "\tu32 bits = (u32)val;\n"
                "\tint32_t sign, exp, local_val, res;\n"
                "\n"
                "\tif ((bits & ~QMI_FL_SIGN) == 0)\n"
                "\t\treturn 0;\n"
                "\tsign = (bits & QMI_FL_SIGN) ? -1 : 1;\n"
                "\texp = (int32_t)((bits & QMI_FL_EXP) >> QMI_MANTISSA_MSB) - 127;\n"
                "\tif (exp < 0)\n"
                "\t\treturn 0;\n"
                "\tif (exp >= 21)\n"
                "\t\treturn (exp == 128) ? 0 : sign * 2000;\n"
                "\tlocal_val = (int32_t)((bits & QMI_FL_MANTISSA) | QMI_FL_NORM);\n"
                "\tif (exp <= QMI_MANTISSA_MSB)\n"
                "\t\tres = sign * (local_val >> (QMI_MANTISSA_MSB - exp));\n"
                "\telse\n"
                "\t\tres = sign * (local_val << (exp - QMI_MANTISSA_MSB));\n"
                "\tpr_debug(\"val:0x%x sign:%d exp:%d mantissa:%x temp:%d\\n\",\n"
                "\t\t\tval, sign, exp, local_val, res);\n"
                "\n"
                "\treturn res;\n"
                "}",
            ),
            (
                "\tof_thermal_handle_trip_temp(qmi_sens->dev, qmi_sens->tz_dev,\n"
                "\t\t\t\tqmi_sens->last_reading);",
                "\tif (qmi_sens->tz_dev)\n"
                "\t\tof_thermal_handle_trip_temp(qmi_sens->dev, qmi_sens->tz_dev,\n"
                "\t\t\t\t\tqmi_sens->last_reading);",
            ),
            (
                "\tif (!txn) {\n"
                "\t\tpr_err(\"Invalid transaction\\n\");\n"
                "\t\treturn;\n"
                "\t}",
                "\tif (!txn || !ind_msg) {\n"
                "\t\tpr_err(\"Invalid transaction or message\\n\");\n"
                "\t\treturn;\n"
                "\t}",
            ),
            (
                "\tif (resp.resp.result != QMI_RESULT_SUCCESS_V01) {\n"
                "\t\tret = resp.resp.result;\n"
                "\t\tpr_err(\"qmi NOT success for %s ret:%d\\n\",\n"
                "\t\t\tqmi_sens->qmi_name, ret);\n"
                "\t\tgoto qmi_send_exit;\n"
                "\t}",
                "\tif (resp.resp.result != QMI_RESULT_SUCCESS_V01) {\n"
                "\t\tpr_err(\"qmi NOT success for %s res:%d\\n\",\n"
                "\t\t\tqmi_sens->qmi_name, resp.resp.result);\n"
                "\t\tret = -EREMOTEIO;\n"
                "\t\tgoto qmi_send_exit;\n"
                "\t}",
            ),
            (
                "\tif (ts_resp->resp.result != QMI_RESULT_SUCCESS_V01) {\n"
                "\t\tret = ts_resp->resp.result;\n"
                "\t\tpr_err(\"Get sensor list NOT success for inst_id:0x%x ret:%d\\n\",\n"
                "\t\t\tts->inst_id, ret);\n"
                "\t\tgoto reg_exit;\n"
                "\t}\n"
                "\tmutex_unlock(&ts->mutex);\n"
                "\n"
                "\tfor (i = 0; i < ts_resp->sensor_list_len; i++) {",
                "\tif (ts_resp->resp.result != QMI_RESULT_SUCCESS_V01) {\n"
                "\t\tpr_err(\"Get sensor list NOT success for inst_id:0x%x res:%d\\n\",\n"
                "\t\t\tts->inst_id, ts_resp->resp.result);\n"
                "\t\tret = -EREMOTEIO;\n"
                "\t\tgoto reg_exit;\n"
                "\t}\n"
                "\tmutex_unlock(&ts->mutex);\n"
                "\n"
                "\tfor (i = 0; ts_resp->sensor_list_valid &&\n"
                "\t     i < min_t(u32, ts_resp->sensor_list_len,\n"
                "\t\t       QMI_TS_SENSOR_LIST_MAX_V01); i++) {",
            ),
            (
                "\tfor (i = 0; ts_resp->sensor_list_ext01_valid &&\n"
                "\t\t (i < ts_resp->sensor_list_ext01_len); i++) {",
                "\tfor (i = 0; ts_resp->sensor_list_ext01_valid &&\n"
                "\t     i < min_t(u32, ts_resp->sensor_list_ext01_len,\n"
                "\t\t       QMI_TS_SENSOR_LIST_EXT01_MAX_V01); i++) {",
            ),
            (
                "\t\t\tpr_err(\"Sensor:%s set high trip:%d low trip:%d err%d\\n\",\n"
                "\t\t\t\tqmi_sens->tz_dev->type,",
                "\t\t\tpr_err(\"Sensor:%s set high trip:%d low trip:%d err%d\\n\",\n"
                "\t\t\t\tqmi_sens->tz_dev ? qmi_sens->tz_dev->type : qmi_sens->qmi_name,",
            ),
            (
                "\tfor (; idx < ts_inst_cnt; idx++) { /* COS17_R2_QMI_SENSORS_FIX */",
                "\tif (!ts_instances)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (; idx < ts_inst_cnt; idx++) { /* COS17_R2_QMI_SENSORS_FIX */",
            ),
            (
                "\t\t\tconst char *qmi_name;\n"
                "\n"
                "\t\t\tqmi_sens = devm_kzalloc(dev, sizeof(*qmi_sens),\n"
                "\t\t\t\t\t\t\tGFP_KERNEL);\n"
                "\t\t\tif (!qmi_sens) {\n"
                "\t\t\t\tret = -ENOMEM;\n"
                "\t\t\t\tgoto data_fetch_err;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tof_property_read_string_index(subsys_np,\n"
                "\t\t\t\t\t\"qcom,qmi-sensor-names\", sens_idx,\n"
                "\t\t\t\t\t&qmi_name);\n"
                "\t\t\tstrlcpy(qmi_sens->qmi_name, qmi_name,\n"
                "\t\t\t\t\t\tQMI_CLIENT_NAME_LENGTH);",
                "\t\t\tconst char *qmi_name = NULL;\n"
                "\n"
                "\t\t\tqmi_sens = devm_kzalloc(dev, sizeof(*qmi_sens),\n"
                "\t\t\t\t\t\t\tGFP_KERNEL);\n"
                "\t\t\tif (!qmi_sens) {\n"
                "\t\t\t\tret = -ENOMEM;\n"
                "\t\t\t\tgoto data_fetch_err;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tret = of_property_read_string_index(subsys_np,\n"
                "\t\t\t\t\t\"qcom,qmi-sensor-names\", sens_idx,\n"
                "\t\t\t\t\t&qmi_name);\n"
                "\t\t\tif (ret || !qmi_name) {\n"
                "\t\t\t\tdev_err(dev, \"error reading qcom,qmi-sensor-names[%d]: %d\\n\",\n"
                "\t\t\t\t\tsens_idx, ret);\n"
                "\t\t\t\tret = ret ? ret : -EINVAL;\n"
                "\t\t\t\tgoto data_fetch_err;\n"
                "\t\t\t}\n"
                "\t\t\tstrlcpy(qmi_sens->qmi_name, qmi_name,\n"
                "\t\t\t\t\t\tQMI_CLIENT_NAME_LENGTH);",
            ),
        ],
    )

    # =========================================================================
    # 35. drivers/thermal/qcom/sdpm_clk.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/sdpm_clk.c",
        "/* COS17_R12_W2_SDPM_CLK_FIX */",
        "sdpm_clk: fix remove OOB/unreg notifier, probe err unwind, mutex",
        [
            (
                "\tif (freq_data->policy->cpu != sdpm_data->cpu_id)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tdev_dbg(sdpm_data->sdpm_inst->dev, \"CPU%d event:%lu\\n\",\n"
                "\t\t\tfreq_data->policy->cpu, event);\n"
                "\tswitch (event) {\n"
                "\tcase CPUFREQ_PRECHANGE:\n"
                "\t\tif (freq_data->new > freq_data->old)\n"
                "\t\t\tsdpm_csr_write(sdpm_data,\n"
                "\t\t\t\t\tFREQ_KHZ_TO_MHZ(freq_data->new));\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tcase CPUFREQ_POSTCHANGE:\n"
                "\t\tif (freq_data->new < freq_data->old)\n"
                "\t\t\tsdpm_csr_write(sdpm_data,\n"
                "\t\t\t\t\tFREQ_KHZ_TO_MHZ(freq_data->new));\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tdefault:\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\t}",
                "\tif (!freq_data || !freq_data->policy || /* COS17_R12_W2_SDPM_CLK_FIX */\n"
                "\t    freq_data->policy->cpu != sdpm_data->cpu_id)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tdev_dbg(sdpm_data->sdpm_inst->dev, \"CPU%d event:%lu\\n\",\n"
                "\t\t\tfreq_data->policy->cpu, event);\n"
                "\tswitch (event) {\n"
                "\tcase CPUFREQ_PRECHANGE:\n"
                "\t\tmutex_lock(&sdpm_data->sdpm_mutex);\n"
                "\t\tif (freq_data->new > freq_data->old)\n"
                "\t\t\tsdpm_csr_write(sdpm_data,\n"
                "\t\t\t\t\tFREQ_KHZ_TO_MHZ(freq_data->new));\n"
                "\t\tmutex_unlock(&sdpm_data->sdpm_mutex);\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tcase CPUFREQ_POSTCHANGE:\n"
                "\t\tmutex_lock(&sdpm_data->sdpm_mutex);\n"
                "\t\tif (freq_data->new < freq_data->old)\n"
                "\t\t\tsdpm_csr_write(sdpm_data,\n"
                "\t\t\t\t\tFREQ_KHZ_TO_MHZ(freq_data->new));\n"
                "\t\tmutex_unlock(&sdpm_data->sdpm_mutex);\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tdefault:\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\t}",
            ),
            (
                "\tdev_dbg(sdpm_data->sdpm_inst->dev, \"clock:%s event:%lu\\n\",\n"
                "\t\t\tsdpm_data->clock_name, event);",
                "\tif (!ndata)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tdev_dbg(sdpm_data->sdpm_inst->dev, \"clock:%s event:%lu\\n\",\n"
                "\t\t\tsdpm_data->clock_name, event);",
            ),
            (
                "\tint ret = 0, idx = 0, clk_ct = 0, csr = 0, csr_ct = 0, cpu = 0;",
                "\tint ret = 0, idx = 0, clk_ct = 0, csr_ct = 0, cpu = 0;\n"
                "\tu32 csr = 0;",
            ),
            (
                "\tdev_dbg(dev, \"sdpm@0x%x size:%d\\n\", res->start,\n"
                "\t\t\tresource_size(res));",
                "\tdev_dbg(dev, \"sdpm@%pr\\n\", res);",
            ),
            (
                "\t\tret = of_property_read_string_index(dev_node, \"clock-names\",\n"
                "\t\t\t\tidx, &sdpm_clk->clk_data[idx].clock_name);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(dev, \"Couldn't get clk name index:%d. %d\\n\",\n"
                "\t\t\t\t\tidx, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tsdpm_clk->clk_data[idx].clk = devm_clk_get(dev,\n"
                "\t\t\t\tsdpm_clk->clk_data[idx].clock_name);\n"
                "\t\tif (IS_ERR(sdpm_clk->clk_data[idx].clk))\n"
                "\t\t\treturn PTR_ERR(sdpm_clk->clk_data[idx].clk);\n"
                "\n"
                "\t\tret = of_property_read_u32_index(dev_node, \"csr-id\", idx, &csr);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(dev, \"Couldn't get CSR for index:%d. %d\\n\",\n"
                "\t\t\t\t\tidx, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tif (csr > CSR_MAX_VAL) { /* COS17_SDPM_CLK_PROBE_BUGS_FIX */\n"
                "\t\t\tdev_err(dev, \"Invalid CSR %d\\n\", csr);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tdev_dbg(dev, \"SDPM clock:%s csr:%d initialized\\n\",\n"
                "\t\t\t\tsdpm_clk->clk_data[idx].clock_name, csr);\n"
                "\t\tsdpm_clk->clk_data[idx].csr_id = csr;\n"
                "\t\tsdpm_clk->clk_data[idx].sdpm_inst = sdpm_clk;\n"
                "\t\tsdpm_clk->clk_data[idx].clk_rate_nb.notifier_call =\n"
                "\t\t\tsdpm_clock_notifier;\n"
                "\t\tsdpm_clk->clk_data[idx].last_freq = FREQ_HZ_TO_MHZ(\n"
                "\t\t\t\tclk_get_rate(sdpm_clk->clk_data[idx].clk));\n"
                "\t\tsdpm_clk->clk_data[idx].reg_enable = 1;\n"
                "\t\tsdpm_clk->clk_data[idx].reg = NULL;\n"
                "\t\tsdpm_csr_write(&sdpm_clk->clk_data[idx],\n"
                "\t\t\t\tsdpm_clk->clk_data[idx].last_freq);\n"
                "\t\tmutex_init(&sdpm_clk->clk_data[idx].sdpm_mutex);\n"
                "\t\tclk_notifier_register(sdpm_clk->clk_data[idx].clk,\n"
                "\t\t\t\t\t&sdpm_clk->clk_data[idx].clk_rate_nb);\n"
                "\t\tsdpm_clk->clk_data[idx].reg = devm_regulator_get(dev,\n"
                "\t\t\t\t\tsdpm_clk->clk_data[idx].clock_name);\n"
                "\t\tif (IS_ERR(sdpm_clk->clk_data[idx].reg)) {\n"
                "\t\t\tlong reg_err = PTR_ERR(sdpm_clk->clk_data[idx].reg);\n"
                "\n"
                "\t\t\tsdpm_clk->clk_data[idx].reg = NULL;\n"
                "\t\t\tdev_err(dev, \"regulator:%s get err:%ld\\n\",\n"
                "\t\t\t\t\tsdpm_clk->clk_data[idx].clock_name, reg_err);\n"
                "\t\t\tif (reg_err == -EPROBE_DEFER)\n"
                "\t\t\t\treturn reg_err;\n"
                "\t\t} else {\n"
                "\t\t\tsdpm_clk->clk_data[idx].reg_nb.notifier_call =\n"
                "\t\t\t\tsdpm_reg_notifier;\n"
                "\t\t\tregulator_register_notifier(\n"
                "\t\t\t\t\tsdpm_clk->clk_data[idx].reg,\n"
                "\t\t\t\t\t&sdpm_clk->clk_data[idx].reg_nb);\n"
                "\t\t}",
                "\t\tret = of_property_read_string_index(dev_node, \"clock-names\",\n"
                "\t\t\t\tidx, &sdpm_clk->clk_data[idx].clock_name);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(dev, \"Couldn't get clk name index:%d. %d\\n\",\n"
                "\t\t\t\t\tidx, ret);\n"
                "\t\t\tgoto err_unreg;\n"
                "\t\t}\n"
                "\n"
                "\t\tsdpm_clk->clk_data[idx].clk = devm_clk_get(dev,\n"
                "\t\t\t\tsdpm_clk->clk_data[idx].clock_name);\n"
                "\t\tif (IS_ERR(sdpm_clk->clk_data[idx].clk)) {\n"
                "\t\t\tret = PTR_ERR(sdpm_clk->clk_data[idx].clk);\n"
                "\t\t\tsdpm_clk->clk_data[idx].clk = NULL;\n"
                "\t\t\tgoto err_unreg;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = of_property_read_u32_index(dev_node, \"csr-id\", idx, &csr);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(dev, \"Couldn't get CSR for index:%d. %d\\n\",\n"
                "\t\t\t\t\tidx, ret);\n"
                "\t\t\tgoto err_unreg;\n"
                "\t\t}\n"
                "\t\tif (csr > CSR_MAX_VAL) { /* COS17_SDPM_CLK_PROBE_BUGS_FIX */\n"
                "\t\t\tdev_err(dev, \"Invalid CSR %u\\n\", csr);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err_unreg;\n"
                "\t\t}\n"
                "\t\tdev_dbg(dev, \"SDPM clock:%s csr:%u initialized\\n\",\n"
                "\t\t\t\tsdpm_clk->clk_data[idx].clock_name, csr);\n"
                "\t\tsdpm_clk->clk_data[idx].csr_id = csr;\n"
                "\t\tsdpm_clk->clk_data[idx].sdpm_inst = sdpm_clk;\n"
                "\t\tsdpm_clk->clk_data[idx].clk_rate_nb.notifier_call =\n"
                "\t\t\tsdpm_clock_notifier;\n"
                "\t\tsdpm_clk->clk_data[idx].last_freq = FREQ_HZ_TO_MHZ(\n"
                "\t\t\t\tclk_get_rate(sdpm_clk->clk_data[idx].clk));\n"
                "\t\tsdpm_clk->clk_data[idx].reg_enable = 1;\n"
                "\t\tsdpm_clk->clk_data[idx].reg = NULL;\n"
                "\t\tsdpm_csr_write(&sdpm_clk->clk_data[idx],\n"
                "\t\t\t\tsdpm_clk->clk_data[idx].last_freq);\n"
                "\t\tmutex_init(&sdpm_clk->clk_data[idx].sdpm_mutex);\n"
                "\t\tret = clk_notifier_register(sdpm_clk->clk_data[idx].clk,\n"
                "\t\t\t\t\t&sdpm_clk->clk_data[idx].clk_rate_nb);\n"
                "\t\tif (ret)\n"
                "\t\t\tsdpm_clk->clk_data[idx].clk_rate_nb.notifier_call = NULL;\n"
                "\t\tsdpm_clk->clk_data[idx].reg = devm_regulator_get(dev,\n"
                "\t\t\t\t\tsdpm_clk->clk_data[idx].clock_name);\n"
                "\t\tif (IS_ERR(sdpm_clk->clk_data[idx].reg)) {\n"
                "\t\t\tlong reg_err = PTR_ERR(sdpm_clk->clk_data[idx].reg);\n"
                "\n"
                "\t\t\tsdpm_clk->clk_data[idx].reg = NULL;\n"
                "\t\t\tdev_err(dev, \"regulator:%s get err:%ld\\n\",\n"
                "\t\t\t\t\tsdpm_clk->clk_data[idx].clock_name, reg_err);\n"
                "\t\t\tif (reg_err == -EPROBE_DEFER) {\n"
                "\t\t\t\tret = reg_err;\n"
                "\t\t\t\tgoto err_unreg;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tsdpm_clk->clk_data[idx].reg_nb.notifier_call =\n"
                "\t\t\t\tsdpm_reg_notifier;\n"
                "\t\t\tret = regulator_register_notifier(\n"
                "\t\t\t\t\tsdpm_clk->clk_data[idx].reg,\n"
                "\t\t\t\t\t&sdpm_clk->clk_data[idx].reg_nb);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tsdpm_clk->clk_data[idx].reg_nb.notifier_call = NULL;\n"
                "\t\t}",
            ),
            (
                "\t\tret = of_property_read_u32_index(dev_node, \"csr-id\", idx,\n"
                "\t\t\t\t\t\t\t&csr);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(dev, \"Couldn't get CSR for index:%d. %d\\n\",\n"
                "\t\t\t\t\tidx, ret);\n"
                "\t\t\tof_node_put(cpu_phandle);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tif (csr > CSR_MAX_VAL) {\n"
                "\t\t\tdev_err(dev, \"Invalid CSR %d\\n\", csr);\n"
                "\t\t\tof_node_put(cpu_phandle);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tdev_dbg(dev, \"CPU%d clock csr:%d initialized\\n\",\n"
                "\t\t\t\tcpu, csr);\n"
                "\t\tsdpm_clk->clk_data[idx].csr_id = csr;\n"
                "\t\tsdpm_clk->clk_data[idx].cpu_id = cpu;\n"
                "\t\tsdpm_clk->clk_data[idx].sdpm_inst = sdpm_clk;\n"
                "\t\tsdpm_clk->clk_data[idx].clk_rate_nb.notifier_call =\n"
                "\t\t\tsdpm_cpu_notifier;\n"
                "\t\tmutex_init(&sdpm_clk->clk_data[idx].sdpm_mutex);\n"
                "\t\tfreq = UINT_MAX;\n"
                "\t\topp = dev_pm_opp_find_freq_floor(cpu_dev, &freq);\n"
                "\t\tif (IS_ERR(opp)) {\n"
                "\t\t\tdev_err(dev, \"OPP for CPU%d fetch error:%d\\n\", cpu,\n"
                "\t\t\t\t\tPTR_ERR(opp));\n"
                "\t\t\tof_node_put(cpu_phandle);\n"
                "\t\t\treturn PTR_ERR(opp);\n"
                "\t\t}\n"
                "\t\tsdpm_clk->clk_data[idx].last_freq = FREQ_HZ_TO_MHZ(freq);\n"
                "\t\tsdpm_csr_write(&sdpm_clk->clk_data[idx],\n"
                "\t\t\t\tsdpm_clk->clk_data[idx].last_freq);\n"
                "\t\tdev_pm_opp_put(opp);\n"
                "\t\tcpufreq_register_notifier(&sdpm_clk->clk_data[idx].clk_rate_nb,\n"
                "\t\t\t\t\tCPUFREQ_TRANSITION_NOTIFIER);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tof_node_put(cpu_phandle);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int sdpm_clk_device_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct sdpm_clk_instance *sdpm_clk =\n"
                "\t\t(struct sdpm_clk_instance *)dev_get_drvdata(&pdev->dev);\n"
                "\tint idx = 0;\n"
                "\n"
                "\tfor (idx = 0; idx < sdpm_clk->clk_ct; idx++) {\n"
                "\t\tclk_notifier_unregister(sdpm_clk->clk_data[idx].clk,\n"
                "\t\t\t\t\t&sdpm_clk->clk_data[idx].clk_rate_nb);\n"
                "\t\tif (!sdpm_clk->clk_data[idx].reg)\n"
                "\t\t\tcontinue;\n"
                "\t\tregulator_unregister_notifier(sdpm_clk->clk_data[idx].reg,\n"
                "\t\t\t\t\t&sdpm_clk->clk_data[idx].reg_nb);\n"
                "\t}\n"
                "\tcpufreq_unregister_notifier(&sdpm_clk->clk_data[idx].clk_rate_nb,\n"
                "\t\t\t\t\tCPUFREQ_TRANSITION_NOTIFIER);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "\t\tret = of_property_read_u32_index(dev_node, \"csr-id\", idx,\n"
                "\t\t\t\t\t\t\t&csr);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(dev, \"Couldn't get CSR for index:%d. %d\\n\",\n"
                "\t\t\t\t\tidx, ret);\n"
                "\t\t\tof_node_put(cpu_phandle);\n"
                "\t\t\tgoto err_unreg;\n"
                "\t\t}\n"
                "\t\tif (csr > CSR_MAX_VAL) {\n"
                "\t\t\tdev_err(dev, \"Invalid CSR %u\\n\", csr);\n"
                "\t\t\tof_node_put(cpu_phandle);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err_unreg;\n"
                "\t\t}\n"
                "\t\tdev_dbg(dev, \"CPU%d clock csr:%u initialized\\n\",\n"
                "\t\t\t\tcpu, csr);\n"
                "\t\tsdpm_clk->clk_data[idx].csr_id = csr;\n"
                "\t\tsdpm_clk->clk_data[idx].cpu_id = cpu;\n"
                "\t\tsdpm_clk->clk_data[idx].sdpm_inst = sdpm_clk;\n"
                "\t\tsdpm_clk->clk_data[idx].clk_rate_nb.notifier_call =\n"
                "\t\t\tsdpm_cpu_notifier;\n"
                "\t\tmutex_init(&sdpm_clk->clk_data[idx].sdpm_mutex);\n"
                "\t\tfreq = UINT_MAX;\n"
                "\t\topp = dev_pm_opp_find_freq_floor(cpu_dev, &freq);\n"
                "\t\tif (IS_ERR(opp)) {\n"
                "\t\t\tdev_err(dev, \"OPP for CPU%d fetch error:%ld\\n\", cpu,\n"
                "\t\t\t\t\tPTR_ERR(opp));\n"
                "\t\t\tof_node_put(cpu_phandle);\n"
                "\t\t\tret = PTR_ERR(opp);\n"
                "\t\t\tgoto err_unreg;\n"
                "\t\t}\n"
                "\t\tsdpm_clk->clk_data[idx].last_freq = FREQ_HZ_TO_MHZ(freq);\n"
                "\t\tsdpm_csr_write(&sdpm_clk->clk_data[idx],\n"
                "\t\t\t\tsdpm_clk->clk_data[idx].last_freq);\n"
                "\t\tdev_pm_opp_put(opp);\n"
                "\t\tret = cpufreq_register_notifier(&sdpm_clk->clk_data[idx].clk_rate_nb,\n"
                "\t\t\t\t\tCPUFREQ_TRANSITION_NOTIFIER);\n"
                "\t\tif (ret)\n"
                "\t\t\tsdpm_clk->clk_data[idx].clk_rate_nb.notifier_call = NULL;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tof_node_put(cpu_phandle);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_unreg:\n"
                "\tfor (idx = 0; idx < sdpm_clk->clk_ct; idx++) {\n"
                "\t\tif (sdpm_clk->clk_data[idx].clk &&\n"
                "\t\t    sdpm_clk->clk_data[idx].clk_rate_nb.notifier_call) {\n"
                "\t\t\tclk_notifier_unregister(sdpm_clk->clk_data[idx].clk,\n"
                "\t\t\t\t\t\t&sdpm_clk->clk_data[idx].clk_rate_nb);\n"
                "\t\t\tsdpm_clk->clk_data[idx].clk_rate_nb.notifier_call = NULL;\n"
                "\t\t}\n"
                "\t\tif (sdpm_clk->clk_data[idx].reg &&\n"
                "\t\t    sdpm_clk->clk_data[idx].reg_nb.notifier_call) {\n"
                "\t\t\tregulator_unregister_notifier(sdpm_clk->clk_data[idx].reg,\n"
                "\t\t\t\t\t\t      &sdpm_clk->clk_data[idx].reg_nb);\n"
                "\t\t\tsdpm_clk->clk_data[idx].reg_nb.notifier_call = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int sdpm_clk_device_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct sdpm_clk_instance *sdpm_clk =\n"
                "\t\t(struct sdpm_clk_instance *)dev_get_drvdata(&pdev->dev);\n"
                "\tint idx = 0;\n"
                "\n"
                "\tif (!sdpm_clk || !sdpm_clk->clk_data)\n"
                "\t\treturn 0;\n"
                "\tfor (idx = 0; idx < sdpm_clk->clk_ct; idx++) {\n"
                "\t\tif (sdpm_clk->clk_data[idx].clk &&\n"
                "\t\t    sdpm_clk->clk_data[idx].clk_rate_nb.notifier_call)\n"
                "\t\t\tclk_notifier_unregister(sdpm_clk->clk_data[idx].clk,\n"
                "\t\t\t\t\t\t&sdpm_clk->clk_data[idx].clk_rate_nb);\n"
                "\t\tif (sdpm_clk->clk_data[idx].reg &&\n"
                "\t\t    sdpm_clk->clk_data[idx].reg_nb.notifier_call)\n"
                "\t\t\tregulator_unregister_notifier(sdpm_clk->clk_data[idx].reg,\n"
                "\t\t\t\t\t\t      &sdpm_clk->clk_data[idx].reg_nb);\n"
                "\t}\n"
                "\tif (sdpm_clk->clk_data[idx].clk_rate_nb.notifier_call)\n"
                "\t\tcpufreq_unregister_notifier(&sdpm_clk->clk_data[idx].clk_rate_nb,\n"
                "\t\t\t\t\tCPUFREQ_TRANSITION_NOTIFIER);\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
        ],
    )

    # 36. drivers/thermal/qcom/thermal_mitigation_device_service_v01.c — CLEAN
    # 37. drivers/thermal/qcom/thermal_sensor_service_v01.c — CLEAN
