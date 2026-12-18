"""Per-folder kernel audit patches for drivers/devfreq."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/devfreq."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/arm-memlat-mon.c",
        "/* COS17_ARM_MEMLAT_DT_REFCOUNT_FIX */",
        "arm-memlat-mon.c release DT phandle refcounts in loop and error path",
        [
            (
                "\t\t}\n"
                "\t\tdev_phandle = of_parse_phandle(dev->of_node,\n"
                '\t\t\t\t\t\t"qcom,cpulist", i++);\n',
                "\t\t}\n"
                "\t\tof_node_put(dev_phandle); /* COS17_ARM_MEMLAT_DT_REFCOUNT_FIX */\n"
                "\t\tdev_phandle = of_parse_phandle(dev->of_node,\n"
                '\t\t\t\t\t\t"qcom,cpulist", i++);\n',
            ),
            (
                "\tstruct memlat_mon *mon;\n"
                "\tstruct memlat_hwmon *hw;\n",
                "\tstruct memlat_mon *mon;\n"
                "\tstruct memlat_hwmon *hw = NULL;\n",
            ),
            (
                "\tif (!ret)\n"
                "\t\tcpu_grp->num_inited_mons++;\n"
                "\n"
                "unlock_out:\n"
                "\tmutex_unlock(&cpu_grp->init_mons_lock);\n"
                "\treturn ret;\n",
                "\tif (!ret)\n"
                "\t\tcpu_grp->num_inited_mons++;\n"
                "\n"
                "unlock_out:\n"
                "\tif (ret && hw && hw->of_node) {\n"
                "\t\tof_node_put(hw->of_node);\n"
                "\t\thw->of_node = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&cpu_grp->init_mons_lock);\n"
                "\treturn ret;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/bimc-bwmon.c",
        "/* COS17_BIMC_BWMON_DT_REFCOUNT_FIX */",
        "bimc-bwmon.c release m->hw.of_node DT refcount on probe error paths",
        [
            (
                "\t\tif (ret < 0) {\n"
                '\t\t\tdev_err(dev, "HW sampling rate not specified!\\n");\n'
                "\t\t\treturn ret;\n"
                "\t\t}\n",
                "\t\tif (ret < 0) { /* COS17_BIMC_BWMON_DT_REFCOUNT_FIX */\n"
                '\t\t\tdev_err(dev, "HW sampling rate not specified!\\n");\n'
                "\t\t\tof_node_put(m->hw.of_node);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
            (
                "\tret = register_bw_hwmon(dev, &m->hw);\n"
                "\tif (ret < 0) {\n"
                '\t\tdev_err(dev, "Dev BW hwmon registration failed: %d\\n", ret);\n'
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = register_bw_hwmon(dev, &m->hw);\n"
                "\tif (ret < 0) {\n"
                '\t\tdev_err(dev, "Dev BW hwmon registration failed: %d\\n", ret);\n'
                "\t\tof_node_put(m->hw.of_node);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/governor_cpufreq.c",
        "/* COS17_GOV_CPUFREQ_FIX */",
        "governor_cpufreq.c fix DT refcount leaks and NULL node->map deref on exit",
        [
            (
                "\tnode = kzalloc(sizeof(struct devfreq_node), GFP_KERNEL);\n"
                "\tif (!node)\n"
                "\t\treturn -ENOMEM;\n",
                "\tnode = kzalloc(sizeof(struct devfreq_node), GFP_KERNEL);\n"
                "\tif (!node) { /* COS17_GOV_CPUFREQ_FIX */\n"
                "\t\tof_node_put(target_of_node);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "err_list:\n"
                "\tkfree(node);\n"
                "\treturn ret;\n",
                "err_list:\n"
                "\tof_node_put(target_of_node);\n"
                "\tkfree(node);\n"
                "\treturn ret;\n",
            ),
            (
                '\tof_par = of_find_node_by_name(NULL, "devfreq-cpufreq");\n'
                "\tif (!of_par)\n"
                "\t\treturn;\n"
                "\n"
                "\tret = devfreq_remove_governor(&devfreq_cpufreq);\n"
                "\tif (ret)\n"
                '\t\tpr_err("Governor remove failed!\\n");\n'
                "\n"
                "\tmutex_lock(&state_lock);\n"
                "\tlist_for_each_entry_safe(node, tmp, &devfreq_list, list) {\n"
                "\t\tkfree(node->common_map);\n"
                "\t\tfor_each_possible_cpu(cpu)\n"
                "\t\t\tkfree(node->map[cpu]);\n"
                "\t\tkfree(node->map);\n"
                "\t\tlist_del(&node->list);\n"
                "\t\tkfree(node);\n"
                "\t}\n",
                '\tof_par = of_find_node_by_name(NULL, "devfreq-cpufreq");\n'
                "\tif (!of_par)\n"
                "\t\treturn;\n"
                "\tof_node_put(of_par);\n"
                "\n"
                "\tret = devfreq_remove_governor(&devfreq_cpufreq);\n"
                "\tif (ret)\n"
                '\t\tpr_err("Governor remove failed!\\n");\n'
                "\n"
                "\tmutex_lock(&state_lock);\n"
                "\tlist_for_each_entry_safe(node, tmp, &devfreq_list, list) {\n"
                "\t\tkfree(node->common_map);\n"
                "\t\tif (node->map) {\n"
                "\t\t\tfor_each_possible_cpu(cpu)\n"
                "\t\t\t\tkfree(node->map[cpu]);\n"
                "\t\t\tkfree(node->map);\n"
                "\t\t}\n"
                "\t\tof_node_put(node->of_node);\n"
                "\t\tlist_del(&node->list);\n"
                "\t\tkfree(node);\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/governor_memlat.c",
        "/* COS17_GOV_MEMLAT_DT_REFCOUNT_FIX */",
        "governor_memlat.c fix double of_parse_phandle and child DT node refcount leaks",
        [
            (
                "\tstruct memlat_node *node;\n"
                "\tstruct device_node *of_node = dev->of_node;\n",
                "\tstruct memlat_node *node;\n"
                "\tstruct device_node *of_node = NULL, *phandle_node = NULL;\n",
            ),
            (
                "\tif (hw->get_child_of_node)\n"
                "\t\tof_node = hw->get_child_of_node(dev);\n"
                "\n"
                '\tif (of_parse_phandle(of_node, "qcom,core-dev-table", 0))\n'
                '\t\tof_node = of_parse_phandle(of_node, "qcom,core-dev-table", 0);\n'
                "\n"
                '\thw->freq_map = init_core_dev_map(dev, of_node, "qcom,core-dev-table");\n',
                "\tif (hw->get_child_of_node) /* COS17_GOV_MEMLAT_DT_REFCOUNT_FIX */\n"
                "\t\tof_node = hw->get_child_of_node(dev);\n"
                "\telse\n"
                "\t\tof_node = of_node_get(dev->of_node);\n"
                "\n"
                '\tphandle_node = of_parse_phandle(of_node, "qcom,core-dev-table", 0);\n'
                "\tif (phandle_node) {\n"
                "\t\tof_node_put(of_node);\n"
                "\t\tof_node = phandle_node;\n"
                "\t}\n"
                "\n"
                '\thw->freq_map = init_core_dev_map(dev, of_node, "qcom,core-dev-table");\n'
                "\tof_node_put(of_node);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/devfreq.c",
        "/* COS17_DEVFREQ_TRANS_STAT_SCNPRINTF_FIX */",
        "devfreq.c use scnprintf in trans_stat_show to prevent sysfs PAGE_SIZE overflow",
        [
            (
                '\tlen = sprintf(buf, "     From  :   To\\n");\n'
                '\tlen += sprintf(buf + len, "           :");\n'
                "\tfor (i = 0; i < max_state; i++)\n"
                '\t\tlen += sprintf(buf + len, "%10lu",\n'
                "\t\t\t\tdevfreq->profile->freq_table[i]);\n"
                "\n"
                '\tlen += sprintf(buf + len, "   time(ms)\\n");\n'
                "\n"
                "\tfor (i = 0; i < max_state; i++) {\n"
                "\t\tif (devfreq->profile->freq_table[i]\n"
                "\t\t\t\t\t== devfreq->previous_freq) {\n"
                '\t\t\tlen += sprintf(buf + len, "*");\n'
                "\t\t} else {\n"
                '\t\t\tlen += sprintf(buf + len, " ");\n'
                "\t\t}\n"
                '\t\tlen += sprintf(buf + len, "%10lu:",\n'
                "\t\t\t\tdevfreq->profile->freq_table[i]);\n"
                "\t\tfor (j = 0; j < max_state; j++)\n"
                '\t\t\tlen += sprintf(buf + len, "%10u",\n'
                "\t\t\t\tdevfreq->trans_table[(i * max_state) + j]);\n"
                '\t\tlen += sprintf(buf + len, "%10u\\n",\n'
                "\t\t\tjiffies_to_msecs(devfreq->time_in_state[i]));\n"
                "\t}\n"
                "\n"
                '\tlen += sprintf(buf + len, "Total transition : %u\\n",\n'
                "\t\t\t\t\tdevfreq->total_trans);\n",
                '\tlen = scnprintf(buf, PAGE_SIZE, "     From  :   To\\n"); /* COS17_DEVFREQ_TRANS_STAT_SCNPRINTF_FIX */\n'
                '\tlen += scnprintf(buf + len, PAGE_SIZE - len, "           :");\n'
                "\tfor (i = 0; i < max_state; i++)\n"
                '\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, "%10lu",\n'
                "\t\t\t\tdevfreq->profile->freq_table[i]);\n"
                "\n"
                '\tlen += scnprintf(buf + len, PAGE_SIZE - len, "   time(ms)\\n");\n'
                "\n"
                "\tfor (i = 0; i < max_state; i++) {\n"
                "\t\tif (devfreq->profile->freq_table[i]\n"
                "\t\t\t\t\t== devfreq->previous_freq) {\n"
                '\t\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, "*");\n'
                "\t\t} else {\n"
                '\t\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, " ");\n'
                "\t\t}\n"
                '\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, "%10lu:",\n'
                "\t\t\t\tdevfreq->profile->freq_table[i]);\n"
                "\t\tfor (j = 0; j < max_state; j++)\n"
                '\t\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, "%10u",\n'
                "\t\t\t\tdevfreq->trans_table[(i * max_state) + j]);\n"
                '\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, "%10u\\n",\n'
                "\t\t\tjiffies_to_msecs(devfreq->time_in_state[i]));\n"
                "\t}\n"
                "\n"
                '\tlen += scnprintf(buf + len, PAGE_SIZE - len, "Total transition : %u\\n",\n'
                "\t\t\t\t\tdevfreq->total_trans);\n",
            ),
        ],
    )
