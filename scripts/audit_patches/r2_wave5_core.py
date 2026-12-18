"""Round 2 deep semantic kernel audit patches — Wave 5 (ION, QRTR, Scheduler, Devfreq, Thermal, ASoC)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 2 Wave 5 core kernel, ION, QRTR, scheduler, devfreq, thermal, and ASoC fixes."""
    # =========================================================================
    # 1. ION & QRTR CORE IPC
    # =========================================================================

    # [W5-1] drivers/staging/android/ion/heaps/ion_msm_system_heap.c:
    # - Allocate lock_state BEFORE freeing table_sync so err_free_sg2 can still
    #   run ion_hyp_unassign_sg(&table_sync, ...) on OOM; guard unassign by
    #   (nents_sync && vmid > 0).
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/heaps/ion_msm_system_heap.c",
        "/* COS17_R2_ION_SYS_HEAP_FIX */",
        "ion_msm_system_heap.c alloc lock_state before freeing table_sync and guard unassign by nents_sync",
        [
            (
                "\tbuffer->sg_table = table;\n"
                "\tif (nents_sync)\n"
                "\t\tsg_free_table(&table_sync);\n"
                "\n"
                "\tlock_state = kzalloc(sizeof(*lock_state), GFP_KERNEL);\n"
                "\tif (!lock_state) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_free_sg2;\n"
                "\t}\n"
                "\tbuffer->priv_virt = lock_state;\n"
                "\n"
                "\tion_prepare_sgl_for_force_dma_sync(buffer->sg_table);\n"
                "\treturn 0;\n"
                "\n"
                "err_free_sg2:\n"
                "\tif (vmid > 0)\n"
                "\t\tif (ion_hyp_unassign_sg(&table_sync, &vmid, 1, true))\n"
                "\t\t\tgoto err_free_table_sync;\n",
                "\tlock_state = kzalloc(sizeof(*lock_state), GFP_KERNEL); /* COS17_R2_ION_SYS_HEAP_FIX */\n"
                "\tif (!lock_state) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_free_sg2;\n"
                "\t}\n"
                "\tbuffer->sg_table = table;\n"
                "\tif (nents_sync)\n"
                "\t\tsg_free_table(&table_sync);\n"
                "\tbuffer->priv_virt = lock_state;\n"
                "\n"
                "\tion_prepare_sgl_for_force_dma_sync(buffer->sg_table);\n"
                "\treturn 0;\n"
                "\n"
                "err_free_sg2:\n"
                "\tif (nents_sync && vmid > 0)\n"
                "\t\tif (ion_hyp_unassign_sg(&table_sync, &vmid, 1, true))\n"
                "\t\t\tgoto err_free_table_sync;\n",
            ),
        ],
    )

    # [W5-2] net/qrtr/haven.c:
    # - qrtr_haven_read_new/qrtr_haven_read: check rx_avail < hdr_len and
    #   (int)pkt_len <= 0, breaking out of while loop to prevent IRQ hard lockup.
    # - qrtr_haven_svm_of_parse: remove double of_node_put(np) inside
    #   while ((np = of_find_compatible_node(np, ...))).
    # - qrtr_haven_probe: guard PTR_ERR(NULL)==0 on tx_dbl/rx_dbl.
    # - qrtr_haven_remove: unregister rx_dbl FIRST before endpoint/work teardown.
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/qrtr/haven.c",
        "/* COS17_R2_QRTR_HAVEN_FIX */",
        "net/qrtr/haven.c fix IRQ infinite loop, double of_node_put, PTR_ERR(NULL), and remove teardown order",
        [
            (
                "static void qrtr_haven_read_new(struct qrtr_haven_dev *qdev)\n"
                "{\n"
                "\tstruct haven_ring *ring = &qdev->ring;\n"
                "\tsize_t rx_avail;\n"
                "\tsize_t pkt_len;\n"
                "\tu32 hdr[8];\n"
                "\tint rc;\n"
                "\tsize_t hdr_len = sizeof(hdr);\n"
                "\n"
                "\thaven_rx_peak(&qdev->rx_pipe, &hdr, 0, hdr_len);\n"
                "\tpkt_len = qrtr_peek_pkt_size((void *)&hdr);\n"
                "\tif ((int)pkt_len < 0 || pkt_len > MAX_PKT_SZ) {\n"
                '\t\tdev_err(qdev->dev, "invalid pkt_len %zu\\n", pkt_len);\n'
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\trx_avail = haven_rx_avail(&qdev->rx_pipe);\n"
                "\tif (rx_avail > pkt_len)\n"
                "\t\trx_avail = pkt_len;\n"
                "\n"
                "\thaven_rx_peak(&qdev->rx_pipe, ring->buf, 0, rx_avail);\n"
                "\thaven_rx_advance(&qdev->rx_pipe, rx_avail);\n"
                "\n"
                "\tif (rx_avail == pkt_len) {\n"
                "\t\trc = qrtr_endpoint_post(&qdev->ep, ring->buf, pkt_len);\n"
                "\t\tif (rc == -EINVAL)\n"
                '\t\t\tdev_err(qdev->dev, "invalid ipcrouter packet\\n");\n'
                "\t} else {\n"
                "\t\tring->len = pkt_len;\n"
                "\t\tring->offset = rx_avail;\n"
                "\t}\n"
                "}\n",
                "static int qrtr_haven_read_new(struct qrtr_haven_dev *qdev)\n"
                "{\n"
                "\tstruct haven_ring *ring = &qdev->ring;\n"
                "\tsize_t rx_avail;\n"
                "\tsize_t pkt_len;\n"
                "\tu32 hdr[8];\n"
                "\tint rc;\n"
                "\tsize_t hdr_len = sizeof(hdr);\n"
                "\n"
                "\trx_avail = haven_rx_avail(&qdev->rx_pipe); /* COS17_R2_QRTR_HAVEN_FIX */\n"
                "\tif (rx_avail < hdr_len)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\thaven_rx_peak(&qdev->rx_pipe, &hdr, 0, hdr_len);\n"
                "\tpkt_len = qrtr_peek_pkt_size((void *)&hdr);\n"
                "\tif ((int)pkt_len <= 0 || pkt_len > MAX_PKT_SZ) {\n"
                '\t\tdev_err(qdev->dev, "invalid pkt_len %zu\\n", pkt_len);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (rx_avail > pkt_len)\n"
                "\t\trx_avail = pkt_len;\n"
                "\n"
                "\thaven_rx_peak(&qdev->rx_pipe, ring->buf, 0, rx_avail);\n"
                "\thaven_rx_advance(&qdev->rx_pipe, rx_avail);\n"
                "\n"
                "\tif (rx_avail == pkt_len) {\n"
                "\t\trc = qrtr_endpoint_post(&qdev->ep, ring->buf, pkt_len);\n"
                "\t\tif (rc == -EINVAL)\n"
                '\t\t\tdev_err(qdev->dev, "invalid ipcrouter packet\\n");\n'
                "\t} else {\n"
                "\t\tring->len = pkt_len;\n"
                "\t\tring->offset = rx_avail;\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\twhile (haven_rx_avail(&qdev->rx_pipe)) {\n"
                "\t\tif (qdev->ring.offset)\n"
                "\t\t\tqrtr_haven_read_frag(qdev);\n"
                "\t\telse\n"
                "\t\t\tqrtr_haven_read_new(qdev);\n",
                "\twhile (haven_rx_avail(&qdev->rx_pipe)) {\n"
                "\t\tif (qdev->ring.offset) {\n"
                "\t\t\tqrtr_haven_read_frag(qdev);\n"
                "\t\t} else {\n"
                "\t\t\tif (qrtr_haven_read_new(qdev) < 0)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\twhile ((np = of_find_compatible_node(np, NULL, compat))) {\n"
                '\t\tret = of_property_read_u32(np, "qcom,label", &label);\n'
                "\t\tif (ret) {\n"
                "\t\t\tof_node_put(np);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tif (label == qdev->label)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tof_node_put(np);\n"
                "\t}\n",
                "\twhile ((np = of_find_compatible_node(np, NULL, compat))) {\n"
                '\t\tret = of_property_read_u32(np, "qcom,label", &label);\n'
                "\t\tif (ret)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (label == qdev->label)\n"
                "\t\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\tqdev->tx_dbl = hh_dbl_tx_register(dbl_label);\n"
                "\tif (IS_ERR_OR_NULL(qdev->tx_dbl)) {\n"
                "\t\tret = PTR_ERR(qdev->tx_dbl);\n"
                '\t\tdev_err(qdev->dev, "failed to get haven tx dbl %d\\n", ret);\n'
                "\t\tgoto fail_tx_dbl;\n"
                "\t}\n"
                "\tINIT_WORK(&qdev->work, qrtr_haven_retry_work);\n"
                "\n"
                "\tqdev->ep.xmit = qrtr_haven_send;\n"
                "\tret = qrtr_endpoint_register(&qdev->ep, QRTR_EP_NET_ID_AUTO, false, NULL);\n"
                "\tif (ret)\n"
                "\t\tgoto register_fail;\n"
                "\n"
                "\tqdev->rx_dbl = hh_dbl_rx_register(dbl_label, qrtr_haven_cb, qdev);\n"
                "\tif (IS_ERR_OR_NULL(qdev->rx_dbl)) {\n"
                "\t\tret = PTR_ERR(qdev->rx_dbl);\n",
                "\tqdev->tx_dbl = hh_dbl_tx_register(dbl_label);\n"
                "\tif (IS_ERR_OR_NULL(qdev->tx_dbl)) {\n"
                "\t\tret = qdev->tx_dbl ? PTR_ERR(qdev->tx_dbl) : -EINVAL;\n"
                '\t\tdev_err(qdev->dev, "failed to get haven tx dbl %d\\n", ret);\n'
                "\t\tgoto fail_tx_dbl;\n"
                "\t}\n"
                "\tINIT_WORK(&qdev->work, qrtr_haven_retry_work);\n"
                "\n"
                "\tqdev->ep.xmit = qrtr_haven_send;\n"
                "\tret = qrtr_endpoint_register(&qdev->ep, QRTR_EP_NET_ID_AUTO, false, NULL);\n"
                "\tif (ret)\n"
                "\t\tgoto register_fail;\n"
                "\n"
                "\tqdev->rx_dbl = hh_dbl_rx_register(dbl_label, qrtr_haven_cb, qdev);\n"
                "\tif (IS_ERR_OR_NULL(qdev->rx_dbl)) {\n"
                "\t\tret = qdev->rx_dbl ? PTR_ERR(qdev->rx_dbl) : -EINVAL;\n",
            ),
            (
                "static int qrtr_haven_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qrtr_haven_dev *qdev = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tqrtr_endpoint_unregister(&qdev->ep);\n"
                "\tcancel_work_sync(&qdev->work);\n"
                "\thh_dbl_tx_unregister(qdev->tx_dbl);\n"
                "\thh_dbl_rx_unregister(qdev->rx_dbl);\n"
                "\tif (qdev->master)\n"
                "\t\thh_rm_unregister_notifier(&qdev->rm_nb);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "static int qrtr_haven_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qrtr_haven_dev *qdev = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\thh_dbl_rx_unregister(qdev->rx_dbl);\n"
                "\tqrtr_endpoint_unregister(&qdev->ep);\n"
                "\tcancel_work_sync(&qdev->work);\n"
                "\thh_dbl_tx_unregister(qdev->tx_dbl);\n"
                "\tif (qdev->master)\n"
                "\t\thh_rm_unregister_notifier(&qdev->rm_nb);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. SCHEDULER / CPU-BOOST & DEVFREQ
    # =========================================================================

    # [W5-3] kernel/sched/walt/cpu-boost.c:
    # - store_input_boost_freq: reject empty input and guard strnchr() NULL
    #   before cp++ (fixes NULL+1 0x1 deref panic on malformed CPU:val string).
    # - show_input_boost_freq: use scnprintf to avoid PAGE_SIZE overflow.
    # - update_policy_online: call cpufreq_cpu_put(policy) after boost_adjust_notify
    #   (fixes 6x kobject refcount leak on every touch boost) AND put_online_cpus()
    #   before returning when !policy (fixes permanent cpu_hotplug_lock deadlock).
    # - cpu_boost_init: call cpufreq_cpu_put(policy) on every loop iteration & error,
    #   and return -ENOMEM if !cpu_boost_kobj before sysfs_create_file(NULL, ...).
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/walt/cpu-boost.c",
        "/* COS17_R2_CPU_BOOST_FIX */",
        "cpu-boost.c fix touch-boost cpufreq_cpu_put refcount leak, put_online_cpus leak, strnchr NULL deref, and init unwind",
        [
            (
                "\tconst char *cp = buf;\n"
                "\tbool enabled = false;\n"
                "\n"
                '\twhile ((cp = strpbrk(cp + 1, " :")))\n',
                "\tconst char *cp = buf;\n"
                "\tbool enabled = false;\n"
                "\n"
                "\tif (!count || buf[0] == '\\0') /* COS17_R2_CPU_BOOST_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                '\twhile ((cp = strpbrk(cp + 1, " :")))\n',
            ),
            (
                "\t\tper_cpu(sync_info, cpu).input_boost_freq = val;\n"
                "\t\tcp = strnchr(cp, PAGE_SIZE - (cp - buf), ' ');\n"
                "\t\tcp++;\n"
                "\t}\n",
                "\t\tper_cpu(sync_info, cpu).input_boost_freq = val;\n"
                "\t\tcp = strnchr(cp, PAGE_SIZE - (cp - buf), ' ');\n"
                "\t\tif (!cp) {\n"
                "\t\t\tif (i + 2 < ntokens)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tcp++;\n"
                "\t}\n",
            ),
            (
                "\tfor_each_possible_cpu(cpu) {\n"
                "\t\ts = &per_cpu(sync_info, cpu);\n"
                "\t\tcnt += snprintf(buf + cnt, PAGE_SIZE - cnt,\n"
                '\t\t\t\t"%d:%u ", cpu, s->input_boost_freq);\n'
                "\t}\n"
                '\tcnt += snprintf(buf + cnt, PAGE_SIZE - cnt, "\\n");\n',
                "\tfor_each_possible_cpu(cpu) {\n"
                "\t\ts = &per_cpu(sync_info, cpu);\n"
                "\t\tcnt += scnprintf(buf + cnt, PAGE_SIZE - cnt,\n"
                '\t\t\t\t"%d:%u ", cpu, s->input_boost_freq);\n'
                "\t}\n"
                '\tcnt += scnprintf(buf + cnt, PAGE_SIZE - cnt, "\\n");\n',
            ),
            (
                "\tfor_each_cpu(i, &online_cpus) {\n"
                "\t\tpolicy = cpufreq_cpu_get(i);\n"
                "\t\tif (!policy) {\n"
                '\t\t\tpr_err("%s: cpufreq policy not found for cpu%d\\n",\n'
                "\t\t\t\t\t\t\t__func__, i);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tcpumask_andnot(&online_cpus, &online_cpus,\n"
                "\t\t\t\t\t\tpolicy->related_cpus);\n"
                "\t\tboost_adjust_notify(policy);\n"
                "\t}\n"
                "\tput_online_cpus();\n",
                "\tfor_each_cpu(i, &online_cpus) {\n"
                "\t\tpolicy = cpufreq_cpu_get(i);\n"
                "\t\tif (!policy) {\n"
                '\t\t\tpr_err("%s: cpufreq policy not found for cpu%d\\n",\n'
                "\t\t\t\t\t\t\t__func__, i);\n"
                "\t\t\tput_online_cpus();\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tcpumask_andnot(&online_cpus, &online_cpus,\n"
                "\t\t\t\t\t\tpolicy->related_cpus);\n"
                "\t\tboost_adjust_notify(policy);\n"
                "\t\tcpufreq_cpu_put(policy);\n"
                "\t}\n"
                "\tput_online_cpus();\n",
            ),
            (
                "\t\tret = freq_qos_add_request(&policy->constraints, req,\n"
                "\t\t\t\t\t\tFREQ_QOS_MIN, policy->min);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\tpr_err("%s: Failed to add freq constraint (%d)\\n",\n'
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t}\n"
                "\n"
                '\tcpu_boost_kobj = kobject_create_and_add("cpu_boost",\n'
                "\t\t\t\t\t\t&cpu_subsys.dev_root->kobj);\n"
                "\tif (!cpu_boost_kobj)\n"
                '\t\tpr_err("Failed to initialize sysfs node for cpu_boost.\\n");\n',
                "\t\tret = freq_qos_add_request(&policy->constraints, req,\n"
                "\t\t\t\t\t\tFREQ_QOS_MIN, policy->min);\n"
                "\t\tcpufreq_cpu_put(policy);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\tpr_err("%s: Failed to add freq constraint (%d)\\n",\n'
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t}\n"
                "\n"
                '\tcpu_boost_kobj = kobject_create_and_add("cpu_boost",\n'
                "\t\t\t\t\t\t&cpu_subsys.dev_root->kobj);\n"
                "\tif (!cpu_boost_kobj) {\n"
                '\t\tpr_err("Failed to initialize sysfs node for cpu_boost.\\n");\n'
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
        ],
    )

    # [W5-4] drivers/devfreq/governor_cpufreq.c:
    # - do_timeout & devfreq_cpufreq_gov_stop: detach node->df with WRITE_ONCE
    #   under state_lock before cancel_delayed_work_sync, then restore
    #   devfreq->data and free node (zero deadlock with update_node, zero UAF).
    # - devfreq_cpufreq_hotplug_coming_up / going_down: add missing cpufreq_cpu_put.
    # - devfreq_cpufreq_cpu_hp_init / register_cpufreq / unregister_cpufreq:
    #   store dynamic cpuhp_state instead of passing CPUHP_AP_ONLINE_DYN to
    #   cpuhp_remove_state(), and unwind cpuhp_state after put_online_cpus() on error.
    # - interpolate_freq: guard cpu_max <= cpu_min against division by zero.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/governor_cpufreq.c",
        "/* COS17_R2_DEVFREQ_CPUFREQ_FIX */",
        "governor_cpufreq.c fix cpufreq_cpu_put leaks, dynamic cpuhp_state tracking, div-by-zero, and gov_stop work race",
        [
            (
                "static void do_timeout(struct work_struct *work)\n"
                "{\n"
                "\tstruct devfreq_node *node = container_of(to_delayed_work(work),\n"
                "\t\t\t\t\t\tstruct devfreq_node, dwork);\n"
                "\tstruct devfreq *df = node->df;\n"
                "\n"
                "\tmutex_lock(&df->lock);\n",
                "static void do_timeout(struct work_struct *work)\n"
                "{\n"
                "\tstruct devfreq_node *node = container_of(to_delayed_work(work),\n"
                "\t\t\t\t\t\tstruct devfreq_node, dwork);\n"
                "\tstruct devfreq *df = READ_ONCE(node->df); /* COS17_R2_DEVFREQ_CPUFREQ_FIX */\n"
                "\n"
                "\tif (!df)\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&df->lock);\n",
            ),
            (
                "\tmutex_lock(&state_lock);\n"
                "\tadd_policy(policy);\n"
                "\tupdate_all_devfreqs();\n"
                "\tmutex_unlock(&state_lock);\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int devfreq_cpufreq_hotplug_going_down(unsigned int cpu)\n"
                "{\n"
                "\tstruct cpufreq_policy *policy;\n"
                "\n"
                "\tpolicy = cpufreq_cpu_get(cpu);\n"
                "\tif (!policy) {\n"
                '\t\tpr_err("Policy is null for cpu =%d\\n", cpu);\n'
                "\t\treturn 0;\n"
                "\t}\n"
                "\tmutex_lock(&state_lock);\n"
                "\tif (state[policy->cpu]) {\n"
                "\t\tstate[policy->cpu]->on = false;\n"
                "\t\tupdate_all_devfreqs();\n"
                "\t}\n"
                "\tmutex_unlock(&state_lock);\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int devfreq_cpufreq_cpu_hp_init(void)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tret = cpuhp_setup_state(CPUHP_AP_ONLINE_DYN,\n"
                '\t\t\t\t"DEVFREQ_CPUFREQ",\n'
                "\t\t\t\tdevfreq_cpufreq_hotplug_coming_up,\n"
                "\t\t\t\tdevfreq_cpufreq_hotplug_going_down);\n"
                "\tif (ret < 0) {\n"
                "\t\tcpuhp_remove_state(CPUHP_AP_ONLINE_DYN);\n"
                '\t\tpr_err("devfreq-cpufreq: failed to register HP notifier: %d\\n",\n'
                "\t\t\t\t\t\t\t\t\tret);\n"
                "\t} else\n"
                "\t\tret = 0;\n"
                "\treturn ret;\n"
                "}\n",
                "\tmutex_lock(&state_lock);\n"
                "\tadd_policy(policy);\n"
                "\tupdate_all_devfreqs();\n"
                "\tmutex_unlock(&state_lock);\n"
                "\tcpufreq_cpu_put(policy);\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int devfreq_cpufreq_hotplug_going_down(unsigned int cpu)\n"
                "{\n"
                "\tstruct cpufreq_policy *policy;\n"
                "\n"
                "\tpolicy = cpufreq_cpu_get(cpu);\n"
                "\tif (!policy) {\n"
                '\t\tpr_err("Policy is null for cpu =%d\\n", cpu);\n'
                "\t\treturn 0;\n"
                "\t}\n"
                "\tmutex_lock(&state_lock);\n"
                "\tif (state[policy->cpu]) {\n"
                "\t\tstate[policy->cpu]->on = false;\n"
                "\t\tupdate_all_devfreqs();\n"
                "\t}\n"
                "\tmutex_unlock(&state_lock);\n"
                "\tcpufreq_cpu_put(policy);\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static enum cpuhp_state cpufreq_hp_state;\n"
                "\n"
                "static int devfreq_cpufreq_cpu_hp_init(void)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tret = cpuhp_setup_state(CPUHP_AP_ONLINE_DYN,\n"
                '\t\t\t\t"DEVFREQ_CPUFREQ",\n'
                "\t\t\t\tdevfreq_cpufreq_hotplug_coming_up,\n"
                "\t\t\t\tdevfreq_cpufreq_hotplug_going_down);\n"
                "\tif (ret < 0) {\n"
                '\t\tpr_err("devfreq-cpufreq: failed to register HP notifier: %d\\n",\n'
                "\t\t\t\t\t\t\t\t\tret);\n"
                "\t} else {\n"
                "\t\tcpufreq_hp_state = ret;\n"
                "\t\tret = 0;\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "out:\n"
                "\tput_online_cpus();\n"
                "cnt_not_zero:\n"
                "\tif (!ret)\n"
                "\t\tcpufreq_cnt++;\n"
                "\tmutex_unlock(&cpufreq_reg_lock);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int unregister_cpufreq(void)\n"
                "{\n"
                "\tint cpu;\n"
                "\n"
                "\tmutex_lock(&cpufreq_reg_lock);\n"
                "\n"
                "\tif (cpufreq_cnt > 1)\n"
                "\t\tgoto out;\n"
                "\n"
                "\tcpuhp_remove_state(CPUHP_AP_ONLINE_DYN);\n",
                "out:\n"
                "\tput_online_cpus();\n"
                "\tif (ret && cpufreq_hp_state) {\n"
                "\t\tcpuhp_remove_state_nocalls(cpufreq_hp_state);\n"
                "\t\tcpufreq_hp_state = 0;\n"
                "\t}\n"
                "cnt_not_zero:\n"
                "\tif (!ret)\n"
                "\t\tcpufreq_cnt++;\n"
                "\tmutex_unlock(&cpufreq_reg_lock);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int unregister_cpufreq(void)\n"
                "{\n"
                "\tint cpu;\n"
                "\n"
                "\tmutex_lock(&cpufreq_reg_lock);\n"
                "\n"
                "\tif (cpufreq_cnt > 1)\n"
                "\t\tgoto out;\n"
                "\n"
                "\tif (cpufreq_hp_state) {\n"
                "\t\tcpuhp_remove_state(cpufreq_hp_state);\n"
                "\t\tcpufreq_hp_state = 0;\n"
                "\t}\n",
            ),
            (
                "\tcpu_percent = ((cpu_freq - cpu_min) * 100) / (cpu_max - cpu_min);\n",
                "\tif (cpu_max <= cpu_min)\n"
                "\t\treturn dev_min;\n"
                "\tcpu_percent = ((cpu_freq - cpu_min) * 100) / (cpu_max - cpu_min);\n",
            ),
            (
                "static void devfreq_cpufreq_gov_stop(struct devfreq *devfreq)\n"
                "{\n"
                "\tstruct devfreq_node *node = devfreq->data;\n"
                "\n"
                "\tcancel_delayed_work_sync(&node->dwork);\n"
                "\n"
                "\tmutex_lock(&state_lock);\n"
                "\tdevfreq->data = node->orig_data;\n"
                "\tif (node->map || node->common_map) {\n"
                "\t\tnode->df = NULL;\n"
                "\t} else {\n"
                "\t\tlist_del(&node->list);\n"
                "\t\tkfree(node);\n"
                "\t}\n"
                "\tmutex_unlock(&state_lock);\n"
                "\n"
                "\tsysfs_remove_group(&devfreq->dev.kobj, &dev_attr_group);\n"
                "\tunregister_cpufreq();\n"
                "}\n",
                "static void devfreq_cpufreq_gov_stop(struct devfreq *devfreq)\n"
                "{\n"
                "\tstruct devfreq_node *node = devfreq->data;\n"
                "\tbool free_node = false;\n"
                "\n"
                "\tmutex_lock(&state_lock);\n"
                "\tWRITE_ONCE(node->df, NULL);\n"
                "\tif (!node->map && !node->common_map) {\n"
                "\t\tlist_del(&node->list);\n"
                "\t\tfree_node = true;\n"
                "\t}\n"
                "\tmutex_unlock(&state_lock);\n"
                "\n"
                "\tcancel_delayed_work_sync(&node->dwork);\n"
                "\tdevfreq->data = node->orig_data;\n"
                "\tif (free_node)\n"
                "\t\tkfree(node);\n"
                "\n"
                "\tsysfs_remove_group(&devfreq->dev.kobj, &dev_attr_group);\n"
                "\tunregister_cpufreq();\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 3. QCOM THERMAL & ASOC TOPOLOGY
    # =========================================================================

    # [W5-5] drivers/thermal/qcom/qmi_cooling.c:
    # - of_get_qmi_tmd_platform_data: remove both bogus of_node_put(np) calls on
    #   borrowed dev->of_node (corrupted DT node refcount on every boot).
    # - qmi_tmd_cleanup: guard qmi_handle_release() by tmd[idx].handle.sock and
    #   call it + cancel_work_sync(&tmd[idx].svc_arrive_work) OUTSIDE tmd->mutex
    #   (fixes AB-BA deadlock and sock->sk NULL deref on probe_err); reset globals.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/qmi_cooling.c",
        "/* COS17_R2_QMI_COOLING_FIX */",
        "qmi_cooling.c remove bogus dev->of_node of_node_put and fix qmi_tmd_cleanup lock/NULL-sock/work teardown",
        [
            (
                "static void qmi_tmd_cleanup(void)\n"
                "{\n"
                "\tint idx = 0;\n"
                "\tstruct qmi_tmd_instance *tmd = tmd_instances;\n"
                "\tstruct qmi_cooling_device *qmi_cdev, *c_next;\n"
                "\n"
                "\tfor (; idx < tmd_inst_cnt; idx++) {\n"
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
                "\t\tqmi_handle_release(&tmd[idx].handle);\n"
                "\n"
                "\t\tmutex_unlock(&tmd[idx].mutex);\n"
                "\t}\n"
                "}\n",
                "static void qmi_tmd_cleanup(void)\n"
                "{\n"
                "\tint idx = 0;\n"
                "\tstruct qmi_tmd_instance *tmd = tmd_instances;\n"
                "\tstruct qmi_cooling_device *qmi_cdev, *c_next;\n"
                "\n"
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
                "\t}\n"
                "\ttmd_inst_cnt = 0;\n"
                "\ttmd_instances = NULL;\n"
                "}\n",
            ),
            (
                "\t\tidx++;\n"
                "\t}\n"
                "\tof_node_put(np);\n"
                "\ttmd_instances = tmd;\n"
                "\ttmd_inst_cnt = subsys_cnt;\n"
                "\n"
                "\treturn 0;\n"
                "data_error:\n"
                "\tof_node_put(cdev_np);\n"
                "data_subsys_error:\n"
                "\tof_node_put(subsys_np);\n"
                "\tof_node_put(np);\n",
                "\t\tidx++;\n"
                "\t}\n"
                "\ttmd_instances = tmd;\n"
                "\ttmd_inst_cnt = subsys_cnt;\n"
                "\n"
                "\treturn 0;\n"
                "data_error:\n"
                "\tof_node_put(cdev_np);\n"
                "data_subsys_error:\n"
                "\tof_node_put(subsys_np);\n",
            ),
        ],
    )

    # [W5-6] drivers/thermal/qcom/qmi_sensors.c:
    # - qmi_ts_cleanup: guard qmi_handle_release() by ts->handle.sock and run it
    #   + cancel_work_sync(svc_arrive_work & therm_notify_work) OUTSIDE ts->mutex;
    #   reset ts_instances = NULL.
    # - of_get_qmi_ts_platform_data: put subsys_np on break when idx >= subsys_cnt.
    # - qmi_sens_device_remove: unregister_pm_notifier BEFORE qmi_ts_cleanup().
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/qmi_sensors.c",
        "/* COS17_R2_QMI_SENSORS_FIX */",
        "qmi_sensors.c fix qmi_ts_cleanup lock/NULL-sock/work teardown, of_node_put on break, and pm_notifier order",
        [
            (
                "static void qmi_ts_cleanup(void)\n"
                "{\n"
                "\tstruct qmi_ts_instance *ts;\n"
                "\tstruct qmi_sensor *qmi_sens, *c_next;\n"
                "\tint idx = 0;\n"
                "\n"
                "\tfor (; idx < ts_inst_cnt; idx++) {\n"
                "\t\tts = &ts_instances[idx];\n"
                "\t\tmutex_lock(&ts->mutex);\n"
                "\t\tlist_for_each_entry_safe(qmi_sens, c_next,\n"
                "\t\t\t&ts->ts_sensor_list, ts_node) {\n"
                "\t\t\tqmi_sens->connection_active = false;\n"
                "\t\t\tif (qmi_sens->tz_dev)\n"
                "\t\t\t\tthermal_zone_of_sensor_unregister(\n"
                "\t\t\t\tqmi_sens->dev, qmi_sens->tz_dev);\n"
                "\n"
                "\t\t\tlist_del(&qmi_sens->ts_node);\n"
                "\t\t}\n"
                "\t\tqmi_handle_release(&ts->handle);\n"
                "\n"
                "\t\tmutex_unlock(&ts->mutex);\n"
                "\t}\n"
                "\tts_inst_cnt = 0;\n"
                "}\n",
                "static void qmi_ts_cleanup(void)\n"
                "{\n"
                "\tstruct qmi_ts_instance *ts;\n"
                "\tstruct qmi_sensor *qmi_sens, *c_next;\n"
                "\tint idx = 0;\n"
                "\n"
                "\tfor (; idx < ts_inst_cnt; idx++) { /* COS17_R2_QMI_SENSORS_FIX */\n"
                "\t\tLIST_HEAD(tmp_list);\n"
                "\n"
                "\t\tts = &ts_instances[idx];\n"
                "\t\tif (ts->handle.sock)\n"
                "\t\t\tqmi_handle_release(&ts->handle);\n"
                "\t\tcancel_work_sync(&ts->svc_arrive_work);\n"
                "\t\tmutex_lock(&ts->mutex);\n"
                "\t\tlist_splice_init(&ts->ts_sensor_list, &tmp_list);\n"
                "\t\tlist_for_each_entry(qmi_sens, &tmp_list, ts_node)\n"
                "\t\t\tqmi_sens->connection_active = false;\n"
                "\t\tmutex_unlock(&ts->mutex);\n"
                "\n"
                "\t\tlist_for_each_entry_safe(qmi_sens, c_next, &tmp_list, ts_node) {\n"
                "\t\t\tcancel_work_sync(&qmi_sens->therm_notify_work);\n"
                "\t\t\tif (qmi_sens->tz_dev)\n"
                "\t\t\t\tthermal_zone_of_sensor_unregister(\n"
                "\t\t\t\tqmi_sens->dev, qmi_sens->tz_dev);\n"
                "\t\t\tlist_del(&qmi_sens->ts_node);\n"
                "\t\t}\n"
                "\t}\n"
                "\tts_inst_cnt = 0;\n"
                "\tts_instances = NULL;\n"
                "}\n",
            ),
            (
                "\tfor_each_available_child_of_node(np, subsys_np) {\n"
                "\t\tif (idx >= subsys_cnt)\n"
                "\t\t\tbreak;\n",
                "\tfor_each_available_child_of_node(np, subsys_np) {\n"
                "\t\tif (idx >= subsys_cnt) {\n"
                "\t\t\tof_node_put(subsys_np);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "static int qmi_sens_device_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tqmi_ts_cleanup();\n"
                "\tunregister_pm_notifier(&qmi_sensor_pm_nb);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "static int qmi_sens_device_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tunregister_pm_notifier(&qmi_sensor_pm_nb);\n"
                "\tqmi_ts_cleanup();\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # [W5-7] drivers/thermal/qcom/cpu_hotplug.c:
    # - cpu_hot_remove: cancel_work_sync(&cpu_hot_cdev->reg_work) before
    #   unregistering cooling device / exiting remove so devm_kzalloc cdev is
    #   not accessed after free.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/thermal/qcom/cpu_hotplug.c",
        "/* COS17_R2_CPU_HOTPLUG_FIX */",
        "cpu_hotplug.c cancel reg_work synchronously in cpu_hot_remove before unregistering cdev",
        [
            (
                "\tmutex_lock(&cpu_hot_lock);\n"
                "\tlist_for_each_entry_safe(cpu_hot_cdev, next, &cpu_hot_cdev_list, node) {\n"
                "\t\tif (!cpu_hot_cdev->cdev)\n"
                "\t\t\tgoto loop_skip;\n"
                "\t\tthermal_cooling_device_unregister(cpu_hot_cdev->cdev);\n"
                "\t\tif (cpu_hot_cdev->cpu_hot_state) {\n"
                "\t\t\tcpu_hot_cdev->cpu_hot_state = false;\n"
                "\t\t\tcpu_dev = get_cpu_device(cpu_hot_cdev->cpu_id);\n"
                "\t\t\tif (!cpu_dev) {\n"
                '\t\t\t\tpr_err("CPU:%d cpu dev error\\n",\n'
                "\t\t\t\t\t\tcpu_hot_cdev->cpu_id);\n"
                "\t\t\t\tgoto loop_skip;\n"
                "\t\t\t}\n"
                "\t\t\tret = device_online(cpu_dev);\n"
                "\t\t\tif (ret)\n"
                '\t\t\t\tpr_err("CPU:%d online error:%d\\n",\n'
                "\t\t\t\t\t\tcpu_hot_cdev->cpu_id, ret);\n"
                "\t\t}\n"
                "loop_skip:\n"
                "\t\tlist_del(&cpu_hot_cdev->node);\n"
                "\t}\n"
                "\tmutex_unlock(&cpu_hot_lock);\n",
                "\t{\n"
                "\t\tLIST_HEAD(remove_list); /* COS17_R2_CPU_HOTPLUG_FIX */\n"
                "\n"
                "\t\tmutex_lock(&cpu_hot_lock);\n"
                "\t\tlist_splice_init(&cpu_hot_cdev_list, &remove_list);\n"
                "\t\tmutex_unlock(&cpu_hot_lock);\n"
                "\n"
                "\t\tlist_for_each_entry_safe(cpu_hot_cdev, next, &remove_list, node) {\n"
                "\t\t\tcancel_work_sync(&cpu_hot_cdev->reg_work);\n"
                "\t\t\tmutex_lock(&cpu_hot_lock);\n"
                "\t\t\tif (cpu_hot_cdev->cdev) {\n"
                "\t\t\t\tthermal_cooling_device_unregister(cpu_hot_cdev->cdev);\n"
                "\t\t\t\tcpu_hot_cdev->cdev = NULL;\n"
                "\t\t\t\tif (cpu_hot_cdev->cpu_hot_state) {\n"
                "\t\t\t\t\tcpu_hot_cdev->cpu_hot_state = false;\n"
                "\t\t\t\t\tcpu_dev = get_cpu_device(cpu_hot_cdev->cpu_id);\n"
                "\t\t\t\t\tif (!cpu_dev) {\n"
                '\t\t\t\t\t\tpr_err("CPU:%d cpu dev error\\n",\n'
                "\t\t\t\t\t\t\t\tcpu_hot_cdev->cpu_id);\n"
                "\t\t\t\t\t} else {\n"
                "\t\t\t\t\t\tret = device_online(cpu_dev);\n"
                "\t\t\t\t\t\tif (ret)\n"
                '\t\t\t\t\t\t\tpr_err("CPU:%d online error:%d\\n",\n'
                "\t\t\t\t\t\t\t\t\tcpu_hot_cdev->cpu_id, ret);\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tmutex_unlock(&cpu_hot_lock);\n"
                "\t\t\tlist_del(&cpu_hot_cdev->node);\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # [W5-8] sound/soc/soc-topology.c:
    # - soc_tplg_denum_create: release allocated dvalues/dtexts on all 4 error
    #   exits (create_texts, bind_io, init_kcontrol, add_kcontrol failures).
    apply_anchor_patch(
        kroot,
        patch_file,
        "sound/soc/soc-topology.c",
        "/* COS17_R2_SOC_TOPOLOGY_FIX */",
        "soc-topology.c free dvalues/dtexts on all error exits in soc_tplg_denum_create",
        [
            (
                "\t\t\terr = soc_tplg_denum_create_texts(se, ec);\n"
                "\t\t\tif (err < 0) {\n"
                "\t\t\t\tdev_err(tplg->dev,\n"
                '\t\t\t\t\t"ASoC: could not create texts for %s\\n",\n'
                "\t\t\t\t\tec->hdr.name);\n"
                "\t\t\t\tkfree(se);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tdefault:\n"
                "\t\t\tdev_err(tplg->dev,\n"
                '\t\t\t\t"ASoC: invalid enum control type %d for %s\\n",\n'
                "\t\t\t\tec->hdr.ops.info, ec->hdr.name);\n"
                "\t\t\tkfree(se);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* map io handlers */\n"
                "\t\terr = soc_tplg_kcontrol_bind_io(&ec->hdr, &kc, tplg);\n"
                "\t\tif (err) {\n"
                "\t\t\tsoc_control_err(tplg, &ec->hdr, ec->hdr.name);\n"
                "\t\t\tkfree(se);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* pass control to driver for optional further init */\n"
                "\t\terr = soc_tplg_init_kcontrol(tplg, &kc,\n"
                "\t\t\t(struct snd_soc_tplg_ctl_hdr *) ec);\n"
                "\t\tif (err < 0) {\n"
                '\t\t\tdev_err(tplg->dev, "ASoC: failed to init %s\\n",\n'
                "\t\t\t\tec->hdr.name);\n"
                "\t\t\tkfree(se);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* register control here */\n"
                "\t\tret = soc_tplg_add_kcontrol(tplg,\n"
                "\t\t\t&kc, &se->dobj.control.kcontrol);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\tdev_err(tplg->dev, "ASoC: could not add kcontrol %s\\n",\n'
                "\t\t\t\tec->hdr.name);\n"
                "\t\t\tkfree(se);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
                "\t\t\terr = soc_tplg_denum_create_texts(se, ec);\n"
                "\t\t\tif (err < 0) { /* COS17_R2_SOC_TOPOLOGY_FIX */\n"
                "\t\t\t\tdev_err(tplg->dev,\n"
                '\t\t\t\t\t"ASoC: could not create texts for %s\\n",\n'
                "\t\t\t\t\tec->hdr.name);\n"
                "\t\t\t\tsoc_tplg_denum_remove_values(se);\n"
                "\t\t\t\tkfree(se);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\tdefault:\n"
                "\t\t\tdev_err(tplg->dev,\n"
                '\t\t\t\t"ASoC: invalid enum control type %d for %s\\n",\n'
                "\t\t\t\tec->hdr.ops.info, ec->hdr.name);\n"
                "\t\t\tkfree(se);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* map io handlers */\n"
                "\t\terr = soc_tplg_kcontrol_bind_io(&ec->hdr, &kc, tplg);\n"
                "\t\tif (err) {\n"
                "\t\t\tsoc_control_err(tplg, &ec->hdr, ec->hdr.name);\n"
                "\t\t\tsoc_tplg_denum_remove_texts(se);\n"
                "\t\t\tsoc_tplg_denum_remove_values(se);\n"
                "\t\t\tkfree(se);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* pass control to driver for optional further init */\n"
                "\t\terr = soc_tplg_init_kcontrol(tplg, &kc,\n"
                "\t\t\t(struct snd_soc_tplg_ctl_hdr *) ec);\n"
                "\t\tif (err < 0) {\n"
                '\t\t\tdev_err(tplg->dev, "ASoC: failed to init %s\\n",\n'
                "\t\t\t\tec->hdr.name);\n"
                "\t\t\tsoc_tplg_denum_remove_texts(se);\n"
                "\t\t\tsoc_tplg_denum_remove_values(se);\n"
                "\t\t\tkfree(se);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* register control here */\n"
                "\t\tret = soc_tplg_add_kcontrol(tplg,\n"
                "\t\t\t&kc, &se->dobj.control.kcontrol);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\tdev_err(tplg->dev, "ASoC: could not add kcontrol %s\\n",\n'
                "\t\t\t\tec->hdr.name);\n"
                "\t\t\tsoc_tplg_denum_remove_texts(se);\n"
                "\t\t\tsoc_tplg_denum_remove_values(se);\n"
                "\t\t\tkfree(se);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
        ],
    )
