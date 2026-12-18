"""Per-folder kernel audit patches for drivers/thermal."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/thermal."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/adc-tm.c",
        "/* COS17_ADC_TM_OF_NODE_PUT_FIX */",
        "adc-tm.c release node refcounts in get_adc_tm and adc_tm_probe",
        [
            (
                "\tlist_for_each_entry(chip, &adc_tm_device_list, list) {\n"
                "\t\tpdev = to_platform_device(chip->dev);\n"
                "\t\tif (pdev->dev.of_node == node)\n"
                "\t\t\treturn chip;\n"
                "\t}\n"
                "\treturn ERR_PTR(-EPROBE_DEFER);",
                "\tlist_for_each_entry(chip, &adc_tm_device_list, list) {\n"
                "\t\tpdev = to_platform_device(chip->dev);\n"
                "\t\tif (pdev->dev.of_node == node) {\n"
                "\t\t\tof_node_put(node); /* COS17_ADC_TM_OF_NODE_PUT_FIX */\n"
                "\t\t\treturn chip;\n"
                "\t\t}\n"
                "\t}\n"
                "\tof_node_put(node);\n"
                "\treturn ERR_PTR(-EPROBE_DEFER);",
            ),
            (
                '\trevid_dev_node = of_parse_phandle(node, "qcom,pmic-revid", 0);\n'
                "\tif (revid_dev_node) {\n"
                "\t\tadc_tm->pmic_rev_id = get_revid_data(revid_dev_node);\n"
                "\t\tif (IS_ERR(adc_tm->pmic_rev_id)) {\n"
                '\t\t\tpr_debug("Unable to get revid\\n");\n'
                "\t\t\treturn -EPROBE_DEFER;\n"
                "\t\t}\n"
                "\t}",
                '\trevid_dev_node = of_parse_phandle(node, "qcom,pmic-revid", 0);\n'
                "\tif (revid_dev_node) {\n"
                "\t\tadc_tm->pmic_rev_id = get_revid_data(revid_dev_node);\n"
                "\t\tof_node_put(revid_dev_node);\n"
                "\t\tif (IS_ERR(adc_tm->pmic_rev_id)) {\n"
                '\t\t\tpr_debug("Unable to get revid\\n");\n'
                "\t\t\treturn -EPROBE_DEFER;\n"
                "\t\t}\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/cpu_hotplug.c",
        "/* COS17_CPU_HOTPLUG_OF_PUT_FIX */",
        "cpu_hotplug.c release dev_phandle refcount in probe",
        [
            (
                '\t\tdev_phandle = of_parse_phandle(subsys_np, "qcom,cpu", 0);\n'
                "\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\t\tif (cpu_dev && cpu_dev->of_node == dev_phandle) {\n"
                "\t\t\t\tcpu_hot_cdev->cpu_id = cpu;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (cpu_hot_cdev->cpu_id == -1) {",
                '\t\tdev_phandle = of_parse_phandle(subsys_np, "qcom,cpu", 0);\n'
                "\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\t\tif (cpu_dev && cpu_dev->of_node == dev_phandle) {\n"
                "\t\t\t\tcpu_hot_cdev->cpu_id = cpu;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tof_node_put(dev_phandle); /* COS17_CPU_HOTPLUG_OF_PUT_FIX */\n"
                "\t\tif (cpu_hot_cdev->cpu_id == -1) {",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/cpu_isolate.c",
        "/* COS17_CPU_ISOLATE_OF_PUT_FIX */",
        "cpu_isolate.c release dev_phandle refcount in probe",
        [
            (
                '\t\tdev_phandle = of_parse_phandle(subsys_np, "qcom,cpu", 0);\n'
                "\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\t\tif (cpu_dev && cpu_dev->of_node == dev_phandle) {\n"
                "\t\t\t\tcpu_isolate_cdev->cpu_id = cpu;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n\n"
                "\t\tif (cpu_isolate_cdev->cpu_id == -1) {",
                '\t\tdev_phandle = of_parse_phandle(subsys_np, "qcom,cpu", 0);\n'
                "\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\t\tif (cpu_dev && cpu_dev->of_node == dev_phandle) {\n"
                "\t\t\t\tcpu_isolate_cdev->cpu_id = cpu;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tof_node_put(dev_phandle); /* COS17_CPU_ISOLATE_OF_PUT_FIX */\n\n"
                "\t\tif (cpu_isolate_cdev->cpu_id == -1) {",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/cpu_voltage_cooling.c",
        "/* COS17_CPU_VOLTAGE_COOLING_OF_PUT_FIX */",
        "cpu_voltage_cooling.c release dev_phandle and subsys_np refcounts in probe",
        [
            (
                '\t\tfor (idx = 0; idx < cpu_count; idx++) {\n'
                '\t\t\tdev_phandle = of_parse_phandle(subsys_np, "qcom,cluster0",\n'
                "\t\t\t\t\t\t\tidx);\n"
                "\t\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\t\t\tif (cpu_dev && cpu_dev->of_node ==\n"
                "\t\t\t\t\t\tdev_phandle) {\n"
                "\t\t\t\t\tcpu_map[count] = cpu;\n"
                "\t\t\t\t\tcount++;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tif (count)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (!count) {\n"
                '\t\t\tpr_debug("Disabled as no core on cluster 0\\n");\n'
                "\t\t\treturn ret;\n"
                "\t\t}\n\n"
                '\t\tcpu_count = of_count_phandle_with_args(subsys_np, "qcom,cluster1",\n'
                "\t\t\t\t\t\t\tNULL);\n"
                "\t\tfor (idx = 0; idx < cpu_count; idx++) {\n"
                '\t\t\tdev_phandle = of_parse_phandle(subsys_np, "qcom,cluster1",\n'
                "\t\t\t\t\t\t\tidx);\n"
                "\t\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\t\t\tif (cpu_dev && cpu_dev->of_node ==\n"
                "\t\t\t\t\t\tdev_phandle) {\n"
                "\t\t\t\t\tcpu_map[count] = cpu;\n"
                "\t\t\t\t\tcount++;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tif (count == 2)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (count != 2) {\n"
                '\t\t\tpr_debug("Disabled as no core on cluster 1\\n");\n'
                "\t\t\treturn ret;\n"
                "\t\t}",
                "\t\tfor (idx = 0; idx < cpu_count; idx++) {\n"
                '\t\t\tdev_phandle = of_parse_phandle(subsys_np, "qcom,cluster0",\n'
                "\t\t\t\t\t\t\tidx);\n"
                "\t\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\t\t\tif (cpu_dev && cpu_dev->of_node ==\n"
                "\t\t\t\t\t\tdev_phandle) {\n"
                "\t\t\t\t\tcpu_map[count] = cpu;\n"
                "\t\t\t\t\tcount++;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tof_node_put(dev_phandle); /* COS17_CPU_VOLTAGE_COOLING_OF_PUT_FIX */\n"
                "\t\t\tif (count)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (!count) {\n"
                '\t\t\tpr_debug("Disabled as no core on cluster 0\\n");\n'
                "\t\t\tof_node_put(subsys_np);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n\n"
                '\t\tcpu_count = of_count_phandle_with_args(subsys_np, "qcom,cluster1",\n'
                "\t\t\t\t\t\t\tNULL);\n"
                "\t\tfor (idx = 0; idx < cpu_count; idx++) {\n"
                '\t\t\tdev_phandle = of_parse_phandle(subsys_np, "qcom,cluster1",\n'
                "\t\t\t\t\t\t\tidx);\n"
                "\t\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\t\tcpu_dev = get_cpu_device(cpu);\n"
                "\t\t\t\tif (cpu_dev && cpu_dev->of_node ==\n"
                "\t\t\t\t\t\tdev_phandle) {\n"
                "\t\t\t\t\tcpu_map[count] = cpu;\n"
                "\t\t\t\t\tcount++;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tof_node_put(dev_phandle);\n"
                "\t\t\tif (count == 2)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (count != 2) {\n"
                '\t\t\tpr_debug("Disabled as no core on cluster 1\\n");\n'
                "\t\t\tof_node_put(subsys_np);\n"
                "\t\t\treturn ret;\n"
                "\t\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/sdpm_clk.c",
        "/* COS17_SDPM_CLK_PROBE_BUGS_FIX */",
        "sdpm_clk.c fix CSR_MAX_VAL bounds, dev_err args, regulator ERR_PTR clear, and of_node_put(cpu_phandle)",
        [
            (
                '\t\tret = of_property_read_u32_index(dev_node, "csr-id", idx, &csr);\n'
                "\t\tif (ret < 0) {\n"
                '\t\t\tdev_err(dev, "Couldn\'t get CSR for index:%d. %d\\n",\n'
                "\t\t\t\t\tidx, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tif (ret > CSR_MAX_VAL) {\n"
                '\t\t\tdev_err(dev, "Invalid CSR %d\\n", csr);\n'
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
                '\t\tret = of_property_read_u32_index(dev_node, "csr-id", idx, &csr);\n'
                "\t\tif (ret < 0) {\n"
                '\t\t\tdev_err(dev, "Couldn\'t get CSR for index:%d. %d\\n",\n'
                "\t\t\t\t\tidx, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tif (csr > CSR_MAX_VAL) { /* COS17_SDPM_CLK_PROBE_BUGS_FIX */\n"
                '\t\t\tdev_err(dev, "Invalid CSR %d\\n", csr);\n'
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
            ),
            (
                "\t\tif (IS_ERR(sdpm_clk->clk_data[idx].reg)) {\n"
                '\t\t\tdev_err(dev, "regulator:%s get err:%d\\n",\n'
                "\t\t\t\t\tdev, sdpm_clk->clk_data[idx].clock_name,\n"
                "\t\t\t\t\tPTR_ERR(sdpm_clk->clk_data[idx].reg));\n"
                "\t\t\tif (PTR_ERR(sdpm_clk->clk_data[idx].reg)\n"
                "\t\t\t\t\t== -EPROBE_DEFER)\n"
                "\t\t\t\treturn PTR_ERR(sdpm_clk->clk_data[idx].reg);\n"
                "\t\t} else {",
                "\t\tif (IS_ERR(sdpm_clk->clk_data[idx].reg)) {\n"
                "\t\t\tlong reg_err = PTR_ERR(sdpm_clk->clk_data[idx].reg);\n\n"
                "\t\t\tsdpm_clk->clk_data[idx].reg = NULL;\n"
                '\t\t\tdev_err(dev, "regulator:%s get err:%ld\\n",\n'
                "\t\t\t\t\tsdpm_clk->clk_data[idx].clock_name, reg_err);\n"
                "\t\t\tif (reg_err == -EPROBE_DEFER)\n"
                "\t\t\t\treturn reg_err;\n"
                "\t\t} else {",
            ),
            (
                '\t\tret = of_property_read_u32_index(dev_node, "csr-id", idx,\n'
                "\t\t\t\t\t\t\t&csr);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\tdev_err(dev, "Couldn\'t get CSR for index:%d. %d\\n",\n'
                "\t\t\t\t\tidx, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tif (ret > CSR_MAX_VAL) {\n"
                '\t\t\tdev_err(dev, "Invalid CSR %d\\n", csr);\n'
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                '\t\tdev_dbg(dev, "CPU%d clock csr:%d initialized\\n",\n'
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
                '\t\t\tdev_err(dev, "OPP for CPU%d fetch error:%d\\n", cpu,\n'
                "\t\t\t\t\tPTR_ERR(opp));\n"
                "\t\t\treturn PTR_ERR(opp);\n"
                "\t\t}\n"
                "\t\tsdpm_clk->clk_data[idx].last_freq = FREQ_HZ_TO_MHZ(freq);\n"
                "\t\tsdpm_csr_write(&sdpm_clk->clk_data[idx],\n"
                "\t\t\t\tsdpm_clk->clk_data[idx].last_freq);\n"
                "\t\tdev_pm_opp_put(opp);\n"
                "\t\tcpufreq_register_notifier(&sdpm_clk->clk_data[idx].clk_rate_nb,\n"
                "\t\t\t\t\tCPUFREQ_TRANSITION_NOTIFIER);\n"
                "\t\tbreak;\n"
                "\t}\n\n"
                "\treturn 0;",
                '\t\tret = of_property_read_u32_index(dev_node, "csr-id", idx,\n'
                "\t\t\t\t\t\t\t&csr);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\tdev_err(dev, "Couldn\'t get CSR for index:%d. %d\\n",\n'
                "\t\t\t\t\tidx, ret);\n"
                "\t\t\tof_node_put(cpu_phandle);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tif (csr > CSR_MAX_VAL) {\n"
                '\t\t\tdev_err(dev, "Invalid CSR %d\\n", csr);\n'
                "\t\t\tof_node_put(cpu_phandle);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                '\t\tdev_dbg(dev, "CPU%d clock csr:%d initialized\\n",\n'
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
                '\t\t\tdev_err(dev, "OPP for CPU%d fetch error:%d\\n", cpu,\n'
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
                "\tof_node_put(cpu_phandle);\n\n"
                "\treturn 0;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/msm_lmh_dcvs.c",
        "/* COS17_MSM_LMH_DCVS_PROBE_ERR_FIX */",
        "msm_lmh_dcvs.c return negative error on ioremap/of_irq_get failure instead of registering NULL regs with ret=0",
        [
            (
                "\thw->osm_hw_reg = devm_ioremap(&pdev->dev, request_reg, 0x4);\n"
                "\tif (!hw->osm_hw_reg) {\n"
                '\t\tpr_err("register remap failed\\n");\n'
                "\t\tgoto probe_exit;\n"
                "\t}\n"
                "\thw->int_clr_reg = devm_ioremap(&pdev->dev, clear_reg, 0x4);\n"
                "\tif (!hw->int_clr_reg) {\n"
                '\t\tpr_err("interrupt clear reg remap failed\\n");\n'
                "\t\tgoto probe_exit;\n"
                "\t}\n\n"
                "\thw->irq_num = of_irq_get(pdev->dev.of_node, 0);\n"
                "\tif (hw->irq_num < 0) {\n"
                '\t\tpr_err("Error getting IRQ number. err:%d\\n", hw->irq_num);\n'
                "\t\tgoto probe_exit;\n"
                "\t}",
                "\thw->osm_hw_reg = devm_ioremap(&pdev->dev, request_reg, 0x4);\n"
                "\tif (!hw->osm_hw_reg) { /* COS17_MSM_LMH_DCVS_PROBE_ERR_FIX */\n"
                '\t\tpr_err("register remap failed\\n");\n'
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\thw->int_clr_reg = devm_ioremap(&pdev->dev, clear_reg, 0x4);\n"
                "\tif (!hw->int_clr_reg) {\n"
                '\t\tpr_err("interrupt clear reg remap failed\\n");\n'
                "\t\treturn -ENOMEM;\n"
                "\t}\n\n"
                "\thw->irq_num = of_irq_get(pdev->dev.of_node, 0);\n"
                "\tif (hw->irq_num < 0) {\n"
                '\t\tpr_err("Error getting IRQ number. err:%d\\n", hw->irq_num);\n'
                "\t\treturn hw->irq_num;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/thermal_core.c",
        "/* COS17_THERMAL_CORE_OF_PUT_FIX */",
        "thermal_core.c release thermal-message node refcount in of_parse_thermal_message",
        [
            (
                "static int of_parse_thermal_message(void)\n"
                "{\n"
                "\tstruct device_node *np;\n\n"
                '\tnp = of_find_node_by_name(NULL, "thermal-message");\n'
                "\tif (!np)\n"
                "\t\treturn -EINVAL;\n\n"
                '\tif (of_property_read_string(np, "board-sensor", &board_sensor))\n'
                "\t\treturn -EINVAL;\n\n"
                '\tpr_info("%s board sensor: %s\\n", __func__, board_sensor);',
                "static int of_parse_thermal_message(void)\n"
                "{\n"
                "\tstruct device_node *np;\n"
                "\tint ret; /* COS17_THERMAL_CORE_OF_PUT_FIX */\n\n"
                '\tnp = of_find_node_by_name(NULL, "thermal-message");\n'
                "\tif (!np)\n"
                "\t\treturn -EINVAL;\n\n"
                '\tret = of_property_read_string(np, "board-sensor", &board_sensor);\n'
                "\tof_node_put(np);\n"
                "\tif (ret)\n"
                "\t\treturn -EINVAL;\n\n"
                '\tpr_info("%s board sensor: %s\\n", __func__, board_sensor);',
            ),
        ],
    )
