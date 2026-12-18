"""Per-folder kernel audit patches for drivers/soc/qcom."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/soc/qcom."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/icnss2/main.c",
        "/* COS17_ICNSS_DT_OOM_FIX */",
        "icnss2/main.c release DT dev_node refcounts and return -ENOMEM on BAR ioremap OOM",
        [
            (
                '\tif (strcmp("qcom,smp2p_map_wlan_1_in", dev_node->name) == 0) {\n'
                "\t\tret = irq = of_irq_get_byname(dev_node,\n"
                '\t\t\t\t\t      "qcom,smp2p-force-fatal-error");\n'
                "\t\tif (ret < 0) {\n"
                '\t\t\ticnss_pr_err("Unable to get force-fatal-error irq %d\\n",\n'
                "\t\t\t\t     irq);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tret = devm_request_threaded_irq(dev, irq, NULL, fw_error_fatal_handler,\n",
                '\tif (strcmp("qcom,smp2p_map_wlan_1_in", dev_node->name) == 0) { /* COS17_ICNSS_DT_OOM_FIX */\n'
                "\t\tret = irq = of_irq_get_byname(dev_node,\n"
                '\t\t\t\t\t      "qcom,smp2p-force-fatal-error");\n'
                "\t\tif (ret < 0) {\n"
                '\t\t\ticnss_pr_err("Unable to get force-fatal-error irq %d\\n",\n'
                "\t\t\t\t     irq);\n"
                "\t\t\tof_node_put(dev_node);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t}\n"
                "\tof_node_put(dev_node);\n"
                "\n"
                "\tret = devm_request_threaded_irq(dev, irq, NULL, fw_error_fatal_handler,\n",
            ),
            (
                '\tif (strcmp("qcom,smp2p_map_wlan_1_in", dev_node->name) == 0) {\n'
                "\t\tret = irq = of_irq_get_byname(dev_node,\n"
                '\t\t\t\t\t      "qcom,smp2p-early-crash-ind");\n'
                "\t\tif (ret < 0) {\n"
                '\t\t\ticnss_pr_err("Unable to get early-crash-ind irq %d\\n",\n'
                "\t\t\t\t     irq);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tret = devm_request_threaded_irq(dev, irq, NULL,\n",
                '\tif (strcmp("qcom,smp2p_map_wlan_1_in", dev_node->name) == 0) {\n'
                "\t\tret = irq = of_irq_get_byname(dev_node,\n"
                '\t\t\t\t\t      "qcom,smp2p-early-crash-ind");\n'
                "\t\tif (ret < 0) {\n"
                '\t\t\ticnss_pr_err("Unable to get early-crash-ind irq %d\\n",\n'
                "\t\t\t\t     irq);\n"
                "\t\t\tof_node_put(dev_node);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t}\n"
                "\tof_node_put(dev_node);\n"
                "\n"
                "\tret = devm_request_threaded_irq(dev, irq, NULL,\n",
            ),
            (
                "\t\tif (!priv->mem_base_va) {\n"
                '\t\t\ticnss_pr_err("Ioremap failed for bar address\\n");\n'
                "\t\t\tgoto device_info_failure;\n"
                "\t\t}\n",
                "\t\tif (!priv->mem_base_va) {\n"
                '\t\t\ticnss_pr_err("Ioremap failed for bar address\\n");\n'
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto device_info_failure;\n"
                "\t\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/icnss2/qmi.c",
        "/* COS17_ICNSS_QMI_ENOMEM_SIGN_FIX */",
        "icnss2/qmi.c return negative -ENOMEM on p_qdss_trace_data kzalloc failure",
        [
            (
                "\tif (!p_qdss_trace_data) {\n"
                "\t\tret = ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tif (!p_qdss_trace_data) {\n"
                "\t\tret = -ENOMEM; /* COS17_ICNSS_QMI_ENOMEM_SIGN_FIX */\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/boot_stats.c",
        "/* COS17_BOOT_STATS_DT_PUT_FIX */",
        "boot_stats.c release np_mpm2 and np_imem DT refcounts on success in mpm_parse_dt",
        [
            (
                "\t} else\n"
                "\t\tgoto err2;\n"
                "\n"
                "\treturn 0;\n",
                "\t} else\n"
                "\t\tgoto err2;\n"
                "\n"
                "\tof_node_put(np_mpm2); /* COS17_BOOT_STATS_DT_PUT_FIX */\n"
                "\tof_node_put(np_imem);\n"
                "\treturn 0;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/llcc-slice.c",
        "/* COS17_LLCC_SLICE_UNREG_ERRPTR_FIX */",
        "llcc-slice.c guard ERR_PTR platform devices before platform_device_unregister",
        [
            (
                "err_dereg:\n"
                "\tplatform_device_unregister(llcc_edac);\n"
                "\tplatform_device_unregister(llcc_perfmon);\n",
                "err_dereg:\n"
                "\tif (!IS_ERR_OR_NULL(llcc_edac)) /* COS17_LLCC_SLICE_UNREG_ERRPTR_FIX */\n"
                "\t\tplatform_device_unregister(llcc_edac);\n"
                "\tif (!IS_ERR_OR_NULL(llcc_perfmon))\n"
                "\t\tplatform_device_unregister(llcc_perfmon);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/llcc-tcm.c",
        "/* COS17_LLCC_TCM_ERR_DT_FIX */",
        "llcc-tcm.c balance DT refcount across error paths and return -ENOMEM on ioremap OOM",
        [
            (
                "\tret = of_address_to_resource(node, 0, &r);\n"
                "\tif (ret)\n"
                "\t\tgoto slice_cfg_err;\n"
                "\tof_node_put(node);\n"
                "\n"
                "\tdrv_data->tcm_data->phys_addr = r.start;\n"
                "\tdrv_data->tcm_data->mem_size =\n"
                "\t\tdrv_data->tcm_slice->slice_size * SZ_1K;\n"
                "\tdrv_data->tcm_data->virt_addr = ioremap(drv_data->tcm_data->phys_addr,\n"
                "\t\t\tdrv_data->tcm_data->mem_size);\n"
                "\tif (IS_ERR_OR_NULL(drv_data->tcm_data->virt_addr))\n"
                "\t\tgoto slice_cfg_err;\n"
                "\n"
                "\n"
                "\tmutex_init(&drv_data->lock);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "slice_cfg_err:\n"
                "\tllcc_slice_putd(drv_data->tcm_slice);\n"
                "cfg_err:\n"
                "\tdrv_data = ERR_PTR(-ENODEV);\n"
                "\treturn ret;\n",
                "\tret = of_address_to_resource(node, 0, &r);\n"
                "\tif (ret)\n"
                "\t\tgoto slice_cfg_err;\n"
                "\n"
                "\tdrv_data->tcm_data->phys_addr = r.start;\n"
                "\tdrv_data->tcm_data->mem_size =\n"
                "\t\tdrv_data->tcm_slice->slice_size * SZ_1K;\n"
                "\tdrv_data->tcm_data->virt_addr = ioremap(drv_data->tcm_data->phys_addr,\n"
                "\t\t\tdrv_data->tcm_data->mem_size);\n"
                "\tif (IS_ERR_OR_NULL(drv_data->tcm_data->virt_addr)) { /* COS17_LLCC_TCM_ERR_DT_FIX */\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto slice_cfg_err;\n"
                "\t}\n"
                "\n"
                "\n"
                "\tmutex_init(&drv_data->lock);\n"
                "\tof_node_put(node);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "slice_cfg_err:\n"
                "\tllcc_slice_putd(drv_data->tcm_slice);\n"
                "cfg_err:\n"
                "\tof_node_put(node);\n"
                "\tdrv_data = ERR_PTR(-ENODEV);\n"
                "\treturn ret;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/mem-offline.c",
        "/* COS17_MEM_OFFLINE_DT_NULL_FIX */",
        "mem-offline.c guard missing reg property/cell size and balance memory DT refcount",
        [
            (
                '\tnode = of_find_node_by_name(of_root, "memory");\n'
                "\tif (!node) {\n"
                '\t\tpr_err("mem-offine: memory node not found in DT\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tnr_address_cells = of_n_addr_cells(of_root);\n"
                "\tnr_size_cells = of_n_size_cells(of_root);\n"
                "\n"
                '\tprop = of_find_property(node, "reg", &len);\n'
                "\n"
                "\tnum_cells = len / sizeof(__be32);\n",
                '\tnode = of_find_node_by_name(of_node_get(of_root), "memory"); /* COS17_MEM_OFFLINE_DT_NULL_FIX */\n'
                "\tif (!node) {\n"
                '\t\tpr_err("mem-offine: memory node not found in DT\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tnr_address_cells = of_n_addr_cells(of_root);\n"
                "\tnr_size_cells = of_n_size_cells(of_root);\n"
                "\n"
                '\tprop = of_find_property(node, "reg", &len);\n'
                "\tif (!prop || !(nr_address_cells + nr_size_cells)) {\n"
                "\t\tof_node_put(node);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tnum_cells = len / sizeof(__be32);\n",
            ),
            (
                '\tpr_debug("mem-offline: movable_bitmap is %lx\\n", movable_bitmap);\n'
                "\treturn 0;\n",
                "\tof_node_put(node);\n"
                '\tpr_debug("mem-offline: movable_bitmap is %lx\\n", movable_bitmap);\n'
                "\treturn 0;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qsee_ipc_irq.c",
        "/* COS17_QSEE_IPC_IRQ_DT_PUT_FIX */",
        "qsee_ipc_irq.c release syscon DT node refcount after syscon_node_to_regmap",
        [
            (
                "\tqirq->regmap = syscon_node_to_regmap(syscon);\n"
                "\tif (IS_ERR(qirq->regmap))\n",
                "\tqirq->regmap = syscon_node_to_regmap(syscon);\n"
                "\tof_node_put(syscon); /* COS17_QSEE_IPC_IRQ_DT_PUT_FIX */\n"
                "\tif (IS_ERR(qirq->regmap))\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/rimps_memlat.c",
        "/* COS17_RIMPS_MEMLAT_DT_PUT_FIX */",
        "rimps_memlat.c release dev_phandle DT refcount in get_mask_from_dev_handle loop",
        [
            (
                "\t\t\t\tret = 0;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tdev_phandle = of_parse_phandle(dev->of_node,\n"
                '\t\t\t\t\t\t"qcom,cpulist", i++);\n',
                "\t\t\t\tret = 0;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tof_node_put(dev_phandle); /* COS17_RIMPS_MEMLAT_DT_PUT_FIX */\n"
                "\t\tdev_phandle = of_parse_phandle(dev->of_node,\n"
                '\t\t\t\t\t\t"qcom,cpulist", i++);\n',
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qbt_handler.c",
        "/* COS17_QBT_HANDLER_UNINIT_FMT_FIX */",
        "qbt_handler.c fix uninitialized kfifo stack leak and printf format arg mismatches",
        [
            (
                "\t\t\trc = -EINVAL;\n"
                '\t\t\tpr_err("unsupported version %d\\n",\n'
                "\t\t\t\t\tdrvdata->fd_touch.config.version);\n"
                "\t\t\tgoto end;\n",
                "\t\t\trc = -EINVAL; /* COS17_QBT_HANDLER_UNINIT_FMT_FIX */\n"
                '\t\t\tpr_err("unsupported version %d\\n",\n'
                "\t\t\t\t\tdrvdata->fd_touch.config.version.version);\n"
                "\t\t\tgoto end;\n",
            ),
            (
                "\tstruct ipc_event fw_event;\n",
                "\tstruct ipc_event fw_event = { 0 };\n",
            ),
            (
                "\t\tmutex_lock(&drvdata->ipc_events_mutex);\n"
                "\t\tif (!kfifo_get(&drvdata->ipc_events, &fw_event))\n"
                '\t\t\tpr_err("IPC events fifo: error removing item\\n");\n'
                '\t\tpr_debug("IPC event %d at minor no %d read at time %lu uS\\n",\n'
                "\t\t\t\t(int)fw_event.ev, minor_no,\n"
                "\t\t\t\t(unsigned long)ktime_to_us(ktime_get()));\n"
                "\t\tnum_bytes = copy_to_user(ubuf, &fw_event.ev,\n"
                "\t\t\t\tsizeof(fw_event.ev));\n"
                "\t\tmutex_unlock(&drvdata->ipc_events_mutex);\n"
                "\t} else {\n"
                '\t\tpr_err("Invalid minor number\\n");\n'
                "\t}\n"
                "\tif (num_bytes != 0)\n"
                '\t\tpr_warn("Could not copy %d bytes\\n");\n',
                "\t\tmutex_lock(&drvdata->ipc_events_mutex);\n"
                "\t\tif (!kfifo_get(&drvdata->ipc_events, &fw_event)) {\n"
                '\t\t\tpr_err("IPC events fifo: error removing item\\n");\n'
                "\t\t\tmutex_unlock(&drvdata->ipc_events_mutex);\n"
                "\t\t\treturn -EAGAIN;\n"
                "\t\t}\n"
                '\t\tpr_debug("IPC event %d at minor no %d read at time %lu uS\\n",\n'
                "\t\t\t\t(int)fw_event.ev, minor_no,\n"
                "\t\t\t\t(unsigned long)ktime_to_us(ktime_get()));\n"
                "\t\tnum_bytes = copy_to_user(ubuf, &fw_event.ev,\n"
                "\t\t\t\tsizeof(fw_event.ev));\n"
                "\t\tmutex_unlock(&drvdata->ipc_events_mutex);\n"
                "\t} else {\n"
                '\t\tpr_err("Invalid minor number\\n");\n'
                "\t}\n"
                "\tif (num_bytes != 0)\n"
                '\t\tpr_warn("Could not copy %zd bytes\\n", num_bytes);\n',
            ),
        ],
    )
