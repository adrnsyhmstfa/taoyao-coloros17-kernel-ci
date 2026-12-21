"""Round 12 Wave 4 deep semantic audit fixes.

Covers 23 audited compiled sources (21 modified, 2 CLEAN):
  Modified (21):
    1. drivers/devfreq/arm-memlat-mon.c
    2. drivers/devfreq/bimc-bwmon.c
    3. drivers/devfreq/devfreq-event.c
    4. drivers/devfreq/devfreq.c
    5. drivers/devfreq/devfreq_icc.c
    6. drivers/devfreq/devfreq_qcom_qoslat.c
    7. drivers/devfreq/devfreq_simple_dev.c
    8. drivers/devfreq/governor_bw_hwmon.c
    9. drivers/devfreq/governor_cpufreq.c
   10. drivers/devfreq/governor_memlat.c
   11. drivers/devfreq/governor_passive.c
   12. drivers/devfreq/governor_simpleondemand.c
   13. drivers/devfreq/governor_userspace.c
   14. drivers/interconnect/core.c
   15. drivers/interconnect/qcom/bcm-voter.c
   16. drivers/interconnect/qcom/epss-l3.c
   17. drivers/interconnect/qcom/icc-rpmh.c
   18. drivers/interconnect/qcom/qnoc-qos.c
   19. drivers/interconnect/qcom/lahaina.c
   20. drivers/interconnect/qcom/shima.c
   21. drivers/interconnect/qcom/yupik.c
  CLEAN (2):
   22. drivers/devfreq/governor_performance.c
   23. drivers/devfreq/governor_powersave.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 12 Wave 4 audit fixes."""
    # =========================================================================
    # 1. drivers/devfreq/arm-memlat-mon.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/arm-memlat-mon.c",
        "/* COS17_R12_W4_ARM_MEMLAT_MON_FIX */",
        "arm-memlat-mon.c cpuhp state ID, div-by-zero, rollback, sparse CPU, and NULL fixes",
        [
            (
                "static int hp_idle_register_cnt;\n",
                "static int hp_idle_register_cnt; /* COS17_R12_W4_ARM_MEMLAT_MON_FIX */\n"
                "static enum cpuhp_state memlat_hp_state;\n"
                "static bool idle_notif_registered;\n",
            ),
            (
                "\tunsigned long delta = ktime_us_delta(now, cpu_grp->last_update_ts);\n"
                "\n"
                "\tcpu_grp->last_ts_delta_us = delta;\n"
                "\tcpu_grp->last_update_ts = now;\n"
                "\n"
                "\tfor_each_cpu(cpu, &cpu_grp->cpus) {\n"
                "\t\tstruct cpu_data *cpu_data = to_cpu_data(cpu_grp, cpu);\n"
                "\t\tstruct event_data *common_evs = cpu_data->common_evs;\n"
                "\n"
                "\t\tfor (i = 0; i < NUM_COMMON_EVS; i++) {\n"
                "\t\t\tcpu_grp->read_event_cpu = cpu;\n"
                "\t\t\tread_event(&common_evs[i]);\n"
                "\t\t\tcpu_grp->read_event_cpu = -1;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!common_evs[STALL_IDX].pevent)\n"
                "\t\t\tcommon_evs[STALL_IDX].last_delta =\n"
                "\t\t\t\tcommon_evs[CYC_IDX].last_delta;\n"
                "\n"
                "\t\tcpu_data->freq = common_evs[CYC_IDX].last_delta / delta;\n"
                "\t\tcpu_data->stall_pct = mult_frac(100,\n"
                "\t\t\t\tcommon_evs[STALL_IDX].last_delta,\n"
                "\t\t\t\tcommon_evs[CYC_IDX].last_delta);\n"
                "\t}\n",
                "\ts64 delta_us = ktime_us_delta(now, cpu_grp->last_update_ts);\n"
                "\tunsigned long delta = delta_us > 0 ? (unsigned long)delta_us : 0;\n"
                "\n"
                "\tcpu_grp->last_ts_delta_us = delta;\n"
                "\tcpu_grp->last_update_ts = now;\n"
                "\n"
                "\tfor_each_cpu(cpu, &cpu_grp->cpus) {\n"
                "\t\tstruct cpu_data *cpu_data = to_cpu_data(cpu_grp, cpu);\n"
                "\t\tstruct event_data *common_evs = cpu_data->common_evs;\n"
                "\n"
                "\t\tfor (i = 0; i < NUM_COMMON_EVS; i++) {\n"
                "\t\t\tcpu_grp->read_event_cpu = cpu;\n"
                "\t\t\tread_event(&common_evs[i]);\n"
                "\t\t\tcpu_grp->read_event_cpu = -1;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!common_evs[STALL_IDX].pevent)\n"
                "\t\t\tcommon_evs[STALL_IDX].last_delta =\n"
                "\t\t\t\tcommon_evs[CYC_IDX].last_delta;\n"
                "\n"
                "\t\tcpu_data->freq = delta ?\n"
                "\t\t\tcommon_evs[CYC_IDX].last_delta / delta : 0;\n"
                "\t\tcpu_data->stall_pct = common_evs[CYC_IDX].last_delta ?\n"
                "\t\t\tmult_frac(100,\n"
                "\t\t\t\tcommon_evs[STALL_IDX].last_delta,\n"
                "\t\t\t\tcommon_evs[CYC_IDX].last_delta) : 0;\n"
                "\t}\n",
            ),
            (
                "\t\tif (mon->access_ev_id && mon->wb_ev_id)\n"
                "\t\t\tdevstats->wb_pct =\n"
                "\t\t\t\tmult_frac(100, mon->wb_ev[mon_idx].last_delta,\n"
                "\t\t\t\t\t  mon->access_ev[mon_idx].last_delta);\n",
                "\t\tif (mon->access_ev_id && mon->wb_ev_id &&\n"
                "\t\t    mon->access_ev && mon->wb_ev &&\n"
                "\t\t    mon->access_ev[mon_idx].last_delta)\n"
                "\t\t\tdevstats->wb_pct =\n"
                "\t\t\t\tmult_frac(100, mon->wb_ev[mon_idx].last_delta,\n"
                "\t\t\t\t\t  mon->access_ev[mon_idx].last_delta);\n",
            ),
            (
                "static int init_common_evs(struct memlat_cpu_grp *cpu_grp,\n",
                "static void free_common_evs(struct memlat_cpu_grp *cpu_grp);\n"
                "\n"
                "static int init_common_evs(struct memlat_cpu_grp *cpu_grp,\n",
            ),
            (
                "\t\tfor (i = 0; i < NUM_COMMON_EVS; i++) {\n"
                "\t\t\tret = set_event(&common_evs[i], cpu,\n"
                "\t\t\t\t\tcpu_grp->common_ev_ids[i], attr);\n"
                "\t\t\tif (ret < 0)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n",
                "\t\tfor (i = 0; i < NUM_COMMON_EVS; i++) {\n"
                "\t\t\tret = set_event(&common_evs[i], cpu,\n"
                "\t\t\t\t\tcpu_grp->common_ev_ids[i], attr);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tfree_common_evs(cpu_grp);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\t\tdf = mon->hw.df;\n"
                "\t\tmutex_lock(&df->lock);\n",
                "\t\tdf = mon->hw.df;\n"
                "\t\tif (!df)\n"
                "\t\t\tcontinue;\n"
                "\t\tmutex_lock(&df->lock);\n",
            ),
            (
                "\t\tif (cpu_up) {\n"
                "\t\t\tret = set_event(&mon->miss_ev[idx], cpu,\n"
                "\t\t\t\t\t\t\tmon->miss_ev_id, attr);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tpr_err(\"event %d not set for cpu %d ret %d\\n\",\n"
                "\t\t\t\t\tmon->miss_ev[idx], cpu, ret);\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tdelete_event(&mon->miss_ev[idx]);\n"
                "\t\t}\n",
                "\t\tif (cpu_up) {\n"
                "\t\t\tret = set_event(&mon->miss_ev[idx], cpu,\n"
                "\t\t\t\t\t\t\tmon->miss_ev_id, attr);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tpr_err(\"event %u not set for cpu %u ret %d\\n\",\n"
                "\t\t\t\t\tmon->miss_ev_id, cpu, ret);\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n"
                "\t\t\tif (mon->access_ev_id && mon->wb_ev_id &&\n"
                "\t\t\t    mon->access_ev && mon->wb_ev) {\n"
                "\t\t\t\tret = set_event(&mon->access_ev[idx], cpu,\n"
                "\t\t\t\t\t\tmon->access_ev_id, attr);\n"
                "\t\t\t\tif (ret)\n"
                "\t\t\t\t\tgoto exit;\n"
                "\t\t\t\tret = set_event(&mon->wb_ev[idx], cpu,\n"
                "\t\t\t\t\t\tmon->wb_ev_id, attr);\n"
                "\t\t\t\tif (ret)\n"
                "\t\t\t\t\tgoto exit;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tdelete_event(&mon->miss_ev[idx]);\n"
                "\t\t\tif (mon->access_ev)\n"
                "\t\t\t\tdelete_event(&mon->access_ev[idx]);\n"
                "\t\t\tif (mon->wb_ev)\n"
                "\t\t\t\tdelete_event(&mon->wb_ev[idx]);\n"
                "\t\t}\n",
            ),
            (
                "\tif (!cpu_grp)\n"
                "\t\treturn -ENODEV;\n"
                "\tmutex_lock(&cpu_grp->mons_lock);\n",
                "\tif (!cpu_grp)\n"
                "\t\treturn 0;\n"
                "\tmutex_lock(&cpu_grp->mons_lock);\n",
            ),
            (
                "\tstruct memlat_cpu_grp *cpu_grp = per_cpu(per_cpu_grp, cpu);\n"
                "\tunsigned int ret = 0;\n"
                "\n"
                "\tif (!cpu_grp)\n"
                "\t\treturn -ENODEV;\n",
                "\tstruct memlat_cpu_grp *cpu_grp = per_cpu(per_cpu_grp, cpu);\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!cpu_grp)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tif (ret < 0)\n"
                "\t\tpr_err(\"memlat: failed to register CPU hotplug notifier: %d\\n\",\n"
                "\t\t\t\t\t\t\t\t\tret);\n"
                "\telse\n"
                "\t\tret = 0;\n"
                "\treturn ret;\n",
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"memlat: failed to register CPU hotplug notifier: %d\\n\",\n"
                "\t\t\t\t\t\t\t\t\tret);\n"
                "\t} else {\n"
                "\t\tmemlat_hp_state = ret;\n"
                "\t\tret = 0;\n"
                "\t}\n"
                "\treturn ret;\n",
            ),
            (
                "\tbool should_init_cpu_grp;\n"
                "\tstruct perf_event_attr *attr = alloc_attr();\n"
                "\tunsigned long flags;\n",
                "\tbool should_init_cpu_grp;\n"
                "\tbool did_reg_notify = false;\n"
                "\tbool did_init_common = false;\n"
                "\tbool unreg_notify = false;\n"
                "\tstruct perf_event_attr *attr = alloc_attr();\n"
                "\tunsigned long flags;\n",
            ),
            (
                "\t\t\tidle_notifier_register(&memlat_event_idle_nb);\n"
                "\t\t}\n"
                "\t\thp_idle_register_cnt++;\n"
                "\t\tmutex_unlock(&notify_lock);\n"
                "\t\tret = init_common_evs(cpu_grp, attr);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto unlock_out;\n"
                "\n"
                "\t\tINIT_DEFERRABLE_WORK(&cpu_grp->work, &memlat_monitor_work);\n"
                "\t}\n"
                "\n"
                "\tif (mon->miss_ev) {\n"
                "\t\tfor_each_cpu(cpu, &mon->cpus) {\n"
                "\t\t\tunsigned int idx = cpu - cpumask_first(&mon->cpus);\n"
                "\n"
                "\t\t\tif (per_cpu(cpu_is_hp, cpu))\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tret = set_event(&mon->miss_ev[idx], cpu,\n"
                "\t\t\t\t\tmon->miss_ev_id, attr);\n"
                "\t\t\tif (ret < 0)\n"
                "\t\t\t\tgoto unlock_out;\n"
                "\n"
                "\t\t\tif (mon->access_ev_id && mon->wb_ev_id) {\n"
                "\t\t\t\tret = set_event(&mon->access_ev[idx], cpu,\n"
                "\t\t\t\t\t\tmon->access_ev_id, attr);\n"
                "\t\t\t\tif (ret)\n"
                "\t\t\t\t\tgoto unlock_out;\n"
                "\n"
                "\t\t\t\tret = set_event(&mon->wb_ev[idx], cpu,\n"
                "\t\t\t\t\t\tmon->wb_ev_id, attr);\n"
                "\t\t\t\tif (ret)\n"
                "\t\t\t\t\tgoto unlock_out;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&cpu_grp->mon_active_lock, flags);\n"
                "\tcpu_grp->num_active_mons++;\n"
                "\tmon->is_active = true;\n"
                "\tspin_unlock_irqrestore(&cpu_grp->mon_active_lock, flags);\n"
                "\n"
                "\n"
                "\tif (should_init_cpu_grp)\n"
                "\t\tqueue_delayed_work(memlat_wq, &cpu_grp->work,\n"
                "\t\t\t\t   msecs_to_jiffies(cpu_grp->update_ms));\n"
                "\n"
                "unlock_out:\n"
                "\tmutex_unlock(&cpu_grp->mons_lock);\n"
                "\tkfree(attr);\n"
                "\n"
                "\treturn ret;\n",
                "\t\t\tidle_notifier_register(&memlat_event_idle_nb);\n"
                "\t\t\tidle_notif_registered = true;\n"
                "\t\t}\n"
                "\t\thp_idle_register_cnt++;\n"
                "\t\tdid_reg_notify = true;\n"
                "\t\tmutex_unlock(&notify_lock);\n"
                "\t\tret = init_common_evs(cpu_grp, attr);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto err_rollback;\n"
                "\t\tdid_init_common = true;\n"
                "\n"
                "\t\tINIT_DEFERRABLE_WORK(&cpu_grp->work, &memlat_monitor_work);\n"
                "\t}\n"
                "\n"
                "\tif (mon->miss_ev) {\n"
                "\t\tfor_each_cpu(cpu, &mon->cpus) {\n"
                "\t\t\tunsigned int idx = cpu - cpumask_first(&mon->cpus);\n"
                "\n"
                "\t\t\tif (per_cpu(cpu_is_hp, cpu))\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tret = set_event(&mon->miss_ev[idx], cpu,\n"
                "\t\t\t\t\tmon->miss_ev_id, attr);\n"
                "\t\t\tif (ret < 0)\n"
                "\t\t\t\tgoto err_rollback;\n"
                "\n"
                "\t\t\tif (mon->access_ev_id && mon->wb_ev_id) {\n"
                "\t\t\t\tret = set_event(&mon->access_ev[idx], cpu,\n"
                "\t\t\t\t\t\tmon->access_ev_id, attr);\n"
                "\t\t\t\tif (ret)\n"
                "\t\t\t\t\tgoto err_rollback;\n"
                "\n"
                "\t\t\t\tret = set_event(&mon->wb_ev[idx], cpu,\n"
                "\t\t\t\t\t\tmon->wb_ev_id, attr);\n"
                "\t\t\t\tif (ret)\n"
                "\t\t\t\t\tgoto err_rollback;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&cpu_grp->mon_active_lock, flags);\n"
                "\tcpu_grp->num_active_mons++;\n"
                "\tmon->is_active = true;\n"
                "\tspin_unlock_irqrestore(&cpu_grp->mon_active_lock, flags);\n"
                "\n"
                "\tif (should_init_cpu_grp)\n"
                "\t\tqueue_delayed_work(memlat_wq, &cpu_grp->work,\n"
                "\t\t\t\t   msecs_to_jiffies(cpu_grp->update_ms));\n"
                "\n"
                "\tmutex_unlock(&cpu_grp->mons_lock);\n"
                "\tkfree(attr);\n"
                "\treturn 0;\n"
                "\n"
                "err_rollback:\n"
                "\tif (mon->miss_ev) {\n"
                "\t\tfor_each_cpu(cpu, &mon->cpus) {\n"
                "\t\t\tunsigned int idx = cpu - cpumask_first(&mon->cpus);\n"
                "\n"
                "\t\t\tdelete_event(&mon->miss_ev[idx]);\n"
                "\t\t\tif (mon->access_ev)\n"
                "\t\t\t\tdelete_event(&mon->access_ev[idx]);\n"
                "\t\t\tif (mon->wb_ev)\n"
                "\t\t\t\tdelete_event(&mon->wb_ev[idx]);\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (did_init_common)\n"
                "\t\tfree_common_evs(cpu_grp);\n"
                "\tif (did_reg_notify) {\n"
                "\t\tmutex_lock(&notify_lock);\n"
                "\t\tif (hp_idle_register_cnt > 0) {\n"
                "\t\t\thp_idle_register_cnt--;\n"
                "\t\t\tif (!hp_idle_register_cnt)\n"
                "\t\t\t\tunreg_notify = true;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&notify_lock);\n"
                "\t}\n"
                "unlock_out:\n"
                "\tmutex_unlock(&cpu_grp->mons_lock);\n"
                "\tif (unreg_notify) {\n"
                "\t\tmutex_lock(&notify_lock);\n"
                "\t\tif (!hp_idle_register_cnt) {\n"
                "\t\t\tif (memlat_hp_state) {\n"
                "\t\t\t\tcpuhp_remove_state_nocalls(memlat_hp_state);\n"
                "\t\t\t\tmemlat_hp_state = 0;\n"
                "\t\t\t}\n"
                "\t\t\tif (idle_notif_registered) {\n"
                "\t\t\t\tidle_notifier_unregister(&memlat_event_idle_nb);\n"
                "\t\t\t\tidle_notif_registered = false;\n"
                "\t\t\t}\n"
                "\t\t\tfor_each_cpu(cpu, cpu_possible_mask) {\n"
                "\t\t\t\tper_cpu(cpu_is_hp, cpu) = false;\n"
                "\t\t\t\tper_cpu(cpu_is_idle, cpu) = false;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&notify_lock);\n"
                "\t}\n"
                "\tkfree(attr);\n"
                "\n"
                "\treturn ret;\n",
            ),
            (
                "\tunsigned long flags;\n"
                "\n"
                "\tmutex_lock(&cpu_grp->mons_lock);\n"
                "\tspin_lock_irqsave(&cpu_grp->mon_active_lock, flags);\n"
                "\tmon->is_active = false;\n"
                "\tcpu_grp->num_active_mons--;\n"
                "\tspin_unlock_irqrestore(&cpu_grp->mon_active_lock, flags);\n"
                "\n"
                "\tfor_each_cpu(cpu, &mon->cpus) {\n"
                "\t\tunsigned int idx = cpu - cpumask_first(&mon->cpus);\n"
                "\t\tstruct dev_stats *devstats = to_devstats(mon, cpu);\n"
                "\n"
                "\t\tif (mon->miss_ev) {\n"
                "\t\t\tdelete_event(&mon->miss_ev[idx]);\n"
                "\t\t\tif (mon->wb_ev)\n"
                "\t\t\t\tdelete_event(&mon->wb_ev[idx]);\n"
                "\t\t\tif (mon->access_ev)\n"
                "\t\t\t\tdelete_event(&mon->access_ev[idx]);\n"
                "\t\t}\n"
                "\t\tdevstats->inst_count = 0;\n"
                "\t\tdevstats->mem_count = 0;\n"
                "\t\tdevstats->freq = 0;\n"
                "\t\tdevstats->stall_pct = 0;\n"
                "\t\tdevstats->wb_pct = 0;\n"
                "\t}\n"
                "\n"
                "\tif (!cpu_grp->num_active_mons) {\n"
                "\t\tcancel_delayed_work(&cpu_grp->work);\n"
                "\t\tfree_common_evs(cpu_grp);\n"
                "\t\tmutex_lock(&notify_lock);\n"
                "\t\thp_idle_register_cnt--;\n"
                "\t\tmutex_unlock(&notify_lock);\n"
                "\t}\n"
                "\tmutex_unlock(&cpu_grp->mons_lock);\n"
                "\tmutex_lock(&notify_lock);\n"
                "\tif (!hp_idle_register_cnt) {\n"
                "\t\tcpuhp_remove_state_nocalls(CPUHP_AP_ONLINE_DYN);\n"
                "\t\tidle_notifier_unregister(&memlat_event_idle_nb);\n"
                "\t\tfor_each_cpu(cpu, cpu_possible_mask) {\n"
                "\t\t\tper_cpu(cpu_is_hp, cpu) = false;\n"
                "\t\t\tper_cpu(cpu_is_idle, cpu) = false;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&notify_lock);\n",
                "\tunsigned long flags;\n"
                "\tbool unreg_notify = false;\n"
                "\tbool was_active = false;\n"
                "\n"
                "\tmutex_lock(&cpu_grp->mons_lock);\n"
                "\tspin_lock_irqsave(&cpu_grp->mon_active_lock, flags);\n"
                "\tif (mon->is_active) {\n"
                "\t\tmon->is_active = false;\n"
                "\t\twas_active = true;\n"
                "\t\tif (cpu_grp->num_active_mons)\n"
                "\t\t\tcpu_grp->num_active_mons--;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&cpu_grp->mon_active_lock, flags);\n"
                "\n"
                "\tfor_each_cpu(cpu, &mon->cpus) {\n"
                "\t\tunsigned int idx = cpu - cpumask_first(&mon->cpus);\n"
                "\t\tstruct dev_stats *devstats = to_devstats(mon, cpu);\n"
                "\n"
                "\t\tif (mon->miss_ev) {\n"
                "\t\t\tdelete_event(&mon->miss_ev[idx]);\n"
                "\t\t\tif (mon->wb_ev)\n"
                "\t\t\t\tdelete_event(&mon->wb_ev[idx]);\n"
                "\t\t\tif (mon->access_ev)\n"
                "\t\t\t\tdelete_event(&mon->access_ev[idx]);\n"
                "\t\t}\n"
                "\t\tdevstats->inst_count = 0;\n"
                "\t\tdevstats->mem_count = 0;\n"
                "\t\tdevstats->freq = 0;\n"
                "\t\tdevstats->stall_pct = 0;\n"
                "\t\tdevstats->wb_pct = 0;\n"
                "\t}\n"
                "\n"
                "\tif (was_active && !cpu_grp->num_active_mons) {\n"
                "\t\tcancel_delayed_work(&cpu_grp->work);\n"
                "\t\tfree_common_evs(cpu_grp);\n"
                "\t\tmutex_lock(&notify_lock);\n"
                "\t\tif (hp_idle_register_cnt > 0) {\n"
                "\t\t\thp_idle_register_cnt--;\n"
                "\t\t\tif (!hp_idle_register_cnt)\n"
                "\t\t\t\tunreg_notify = true;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&notify_lock);\n"
                "\t}\n"
                "\tmutex_unlock(&cpu_grp->mons_lock);\n"
                "\tif (unreg_notify) {\n"
                "\t\tmutex_lock(&notify_lock);\n"
                "\t\tif (!hp_idle_register_cnt) {\n"
                "\t\t\tif (memlat_hp_state) {\n"
                "\t\t\t\tcpuhp_remove_state_nocalls(memlat_hp_state);\n"
                "\t\t\t\tmemlat_hp_state = 0;\n"
                "\t\t\t}\n"
                "\t\t\tif (idle_notif_registered) {\n"
                "\t\t\t\tidle_notifier_unregister(&memlat_event_idle_nb);\n"
                "\t\t\t\tidle_notif_registered = false;\n"
                "\t\t\t}\n"
                "\t\t\tfor_each_cpu(cpu, cpu_possible_mask) {\n"
                "\t\t\t\tper_cpu(cpu_is_hp, cpu) = false;\n"
                "\t\t\t\tper_cpu(cpu_is_idle, cpu) = false;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&notify_lock);\n"
                "\t}\n",
            ),
            (
                "\tstruct memlat_cpu_grp *cpu_grp = mon->cpu_grp;\n"
                "\n"
                "\tmutex_lock(&df->lock);\n",
                "\tstruct memlat_cpu_grp *cpu_grp = mon->cpu_grp;\n"
                "\n"
                "\tif (!df)\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&df->lock);\n",
            ),
            (
                "\tint ddr_type_of = -1;\n"
                "\tint ddr_type = of_fdt_get_ddrtype();\n"
                "\tint ret;\n"
                "\n"
                "\tfor_each_child_of_node(dev->of_node, of_child) {\n",
                "\tu32 ddr_type_of = 0;\n"
                "\tint ddr_type = of_fdt_get_ddrtype();\n"
                "\tint ret;\n"
                "\n"
                "\tif (ddr_type < 0)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tfor_each_child_of_node(dev->of_node, of_child) {\n",
            ),
            (
                "\tnum_cpus = cpumask_weight(&cpu_grp->cpus);\n",
                "\tnum_cpus = (cpumask_last(&cpu_grp->cpus) -\n"
                "\t\t    cpumask_first(&cpu_grp->cpus)) + 1;\n",
            ),
            (
                "\tmutex_lock(&cpu_grp->init_mons_lock);\n"
                "\tmon = &cpu_grp->mons[cpu_grp->num_inited_mons];\n"
                "\tspin_lock_irqsave(&cpu_grp->mon_active_lock, flags);\n"
                "\tmon->is_active = false;\n"
                "\tspin_unlock_irqrestore(&cpu_grp->mon_active_lock, flags);\n"
                "\tmon->requested_update_ms = 0;\n"
                "\tmon->cpu_grp = cpu_grp;\n",
                "\tmutex_lock(&cpu_grp->init_mons_lock);\n"
                "\tif (cpu_grp->num_inited_mons >= cpu_grp->num_mons) {\n"
                "\t\tret = -ENOSPC;\n"
                "\t\tgoto unlock_out;\n"
                "\t}\n"
                "\tmon = &cpu_grp->mons[cpu_grp->num_inited_mons];\n"
                "\tmemset(mon, 0, sizeof(*mon));\n"
                "\tspin_lock_irqsave(&cpu_grp->mon_active_lock, flags);\n"
                "\tmon->is_active = false;\n"
                "\tspin_unlock_irqrestore(&cpu_grp->mon_active_lock, flags);\n"
                "\tmon->requested_update_ms = 0;\n"
                "\tmon->cpu_grp = cpu_grp;\n",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/devfreq/bimc-bwmon.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/bimc-bwmon.c",
        "/* COS17_R12_W4_BIMC_BWMON_FIX */",
        "bimc-bwmon.c irqsave glb_lock, mport/count_unit bounds, zone underflow, shared IRQ race, 64-bit math",
        [
            (
                "static void mon_glb_irq_enable(struct bwmon *m)\n"
                "{\n"
                "\tu32 val;\n"
                "\n"
                "\tval = readl_relaxed(GLB_INT_EN(m));\n"
                "\tval |= 1 << m->mport;\n"
                "\twritel_relaxed(val, GLB_INT_EN(m));\n"
                "}\n"
                "\n"
                "static __always_inline\n"
                "void mon_irq_enable(struct bwmon *m, enum mon_reg_type type)\n"
                "{\n"
                "\tu32 val;\n"
                "\n"
                "\tspin_lock(&glb_lock);\n"
                "\tswitch (type) {\n"
                "\tcase MON1:\n"
                "\t\tmon_glb_irq_enable(m);\n"
                "\t\tval = readl_relaxed(MON_INT_EN(m));\n"
                "\t\tval |= MON_INT_ENABLE;\n"
                "\t\twritel_relaxed(val, MON_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\tcase MON2:\n"
                "\t\tmon_glb_irq_enable(m);\n"
                "\t\tval = readl_relaxed(MON_INT_EN(m));\n"
                "\t\tval |= MON2_INT_STATUS_MASK;\n"
                "\t\twritel_relaxed(val, MON_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\tcase MON3:\n"
                "\t\tval = readl_relaxed(MON3_INT_EN(m));\n"
                "\t\tval |= MON3_INT_STATUS_MASK;\n"
                "\t\twritel_relaxed(val, MON3_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tspin_unlock(&glb_lock);\n",
                "static void mon_glb_irq_enable(struct bwmon *m) /* COS17_R12_W4_BIMC_BWMON_FIX */\n"
                "{\n"
                "\tu32 val;\n"
                "\n"
                "\tval = readl_relaxed(GLB_INT_EN(m));\n"
                "\tval |= 1U << m->mport;\n"
                "\twritel_relaxed(val, GLB_INT_EN(m));\n"
                "}\n"
                "\n"
                "static __always_inline\n"
                "void mon_irq_enable(struct bwmon *m, enum mon_reg_type type)\n"
                "{\n"
                "\tunsigned long flags;\n"
                "\tu32 val;\n"
                "\n"
                "\tspin_lock_irqsave(&glb_lock, flags);\n"
                "\tswitch (type) {\n"
                "\tcase MON1:\n"
                "\t\tmon_glb_irq_enable(m);\n"
                "\t\tval = readl_relaxed(MON_INT_EN(m));\n"
                "\t\tval |= MON_INT_ENABLE;\n"
                "\t\twritel_relaxed(val, MON_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\tcase MON2:\n"
                "\t\tmon_glb_irq_enable(m);\n"
                "\t\tval = readl_relaxed(MON_INT_EN(m));\n"
                "\t\tval |= MON2_INT_STATUS_MASK;\n"
                "\t\twritel_relaxed(val, MON_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\tcase MON3:\n"
                "\t\tval = readl_relaxed(MON3_INT_EN(m));\n"
                "\t\tval |= MON3_INT_STATUS_MASK;\n"
                "\t\twritel_relaxed(val, MON3_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&glb_lock, flags);\n",
            ),
            (
                "static void mon_glb_irq_disable(struct bwmon *m)\n"
                "{\n"
                "\tu32 val;\n"
                "\n"
                "\tval = readl_relaxed(GLB_INT_EN(m));\n"
                "\tval &= ~(1 << m->mport);\n"
                "\twritel_relaxed(val, GLB_INT_EN(m));\n"
                "}\n"
                "\n"
                "static __always_inline\n"
                "void mon_irq_disable(struct bwmon *m, enum mon_reg_type type)\n"
                "{\n"
                "\tu32 val;\n"
                "\n"
                "\tspin_lock(&glb_lock);\n"
                "\n"
                "\tswitch (type) {\n"
                "\tcase MON1:\n"
                "\t\tmon_glb_irq_disable(m);\n"
                "\t\tval = readl_relaxed(MON_INT_EN(m));\n"
                "\t\tval &= ~MON_INT_ENABLE;\n"
                "\t\twritel_relaxed(val, MON_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\tcase MON2:\n"
                "\t\tmon_glb_irq_disable(m);\n"
                "\t\tval = readl_relaxed(MON_INT_EN(m));\n"
                "\t\tval &= ~MON2_INT_STATUS_MASK;\n"
                "\t\twritel_relaxed(val, MON_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\tcase MON3:\n"
                "\t\tval = readl_relaxed(MON3_INT_EN(m));\n"
                "\t\tval &= ~MON3_INT_STATUS_MASK;\n"
                "\t\twritel_relaxed(val, MON3_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tspin_unlock(&glb_lock);\n",
                "static void mon_glb_irq_disable(struct bwmon *m)\n"
                "{\n"
                "\tu32 val;\n"
                "\n"
                "\tval = readl_relaxed(GLB_INT_EN(m));\n"
                "\tval &= ~(1U << m->mport);\n"
                "\twritel_relaxed(val, GLB_INT_EN(m));\n"
                "}\n"
                "\n"
                "static __always_inline\n"
                "void mon_irq_disable(struct bwmon *m, enum mon_reg_type type)\n"
                "{\n"
                "\tunsigned long flags;\n"
                "\tu32 val;\n"
                "\n"
                "\tspin_lock_irqsave(&glb_lock, flags);\n"
                "\n"
                "\tswitch (type) {\n"
                "\tcase MON1:\n"
                "\t\tmon_glb_irq_disable(m);\n"
                "\t\tval = readl_relaxed(MON_INT_EN(m));\n"
                "\t\tval &= ~MON_INT_ENABLE;\n"
                "\t\twritel_relaxed(val, MON_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\tcase MON2:\n"
                "\t\tmon_glb_irq_disable(m);\n"
                "\t\tval = readl_relaxed(MON_INT_EN(m));\n"
                "\t\tval &= ~MON2_INT_STATUS_MASK;\n"
                "\t\twritel_relaxed(val, MON_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\tcase MON3:\n"
                "\t\tval = readl_relaxed(MON3_INT_EN(m));\n"
                "\t\tval &= ~MON3_INT_STATUS_MASK;\n"
                "\t\twritel_relaxed(val, MON3_INT_EN(m));\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&glb_lock, flags);\n",
            ),
            (
                "\twritel_relaxed(1 << m->mport, GLB_INT_CLR(m));\n",
                "\twritel_relaxed(1U << m->mport, GLB_INT_CLR(m));\n",
            ),
            (
                "static u32 mbps_to_count(unsigned long mbps, unsigned int ms, u8 shift)\n"
                "{\n"
                "\tmbps *= ms;\n"
                "\n"
                "\tif (shift > MB_SHIFT)\n"
                "\t\tmbps >>= shift - MB_SHIFT;\n"
                "\telse\n"
                "\t\tmbps <<= MB_SHIFT - shift;\n"
                "\n"
                "\treturn DIV_ROUND_UP(mbps, MSEC_PER_SEC);\n"
                "}\n",
                "static u32 mbps_to_count(unsigned long mbps, unsigned int ms, u8 shift)\n"
                "{\n"
                "\tu64 count = (u64)mbps * ms;\n"
                "\n"
                "\tif (shift >= 32)\n"
                "\t\treturn 0;\n"
                "\tif (shift > MB_SHIFT)\n"
                "\t\tcount >>= shift - MB_SHIFT;\n"
                "\telse\n"
                "\t\tcount <<= MB_SHIFT - shift;\n"
                "\n"
                "\tcount = DIV_ROUND_UP_ULL(count, MSEC_PER_SEC);\n"
                "\treturn (u32)min_t(u64, count, U32_MAX);\n"
                "}\n",
            ),
            (
                "\t\thi = min(hi, m->thres_lim);\n"
                "\t\tmed = min(med, hi - 1);\n"
                "\t\tlo = min(lo, med-1);\n",
                "\t\thi = min(hi, m->thres_lim);\n"
                "\t\tmed = hi ? min(med, hi - 1) : 0;\n"
                "\t\tlo = med ? min(lo, med - 1) : 0;\n",
            ),
            (
                "\tu32 zone_counts;\n"
                "\tu32 zone;\n"
                "\n"
                "\tzone = get_bitmask_order(m->intr_status);\n"
                "\tif (zone) {\n"
                "\t\tzone--;\n"
                "\t} else {\n"
                "\t\tswitch (type) {\n"
                "\t\tcase MON1:\n"
                "\t\t\tWARN(1, \"Invalid\\n\");\n"
                "\t\t\treturn 0;\n"
                "\t\tcase MON2:\n"
                "\t\t\tzone_counts = readl_relaxed(MON2_ZONE_CNT(m));\n"
                "\t\t\tbreak;\n"
                "\t\tcase MON3:\n"
                "\t\t\tzone_counts = readl_relaxed(MON3_ZONE_CNT(m));\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (zone_counts) {\n"
                "\t\t\tzone = get_bitmask_order(zone_counts) - 1;\n"
                "\t\t\tzone /= 8;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tm->intr_status = 0;\n"
                "\treturn zone;\n",
                "\tu32 zone_counts = 0;\n"
                "\tu32 intr_status;\n"
                "\tu32 zone;\n"
                "\n"
                "\tintr_status = xchg(&m->intr_status, 0);\n"
                "\tzone = get_bitmask_order(intr_status);\n"
                "\tif (zone) {\n"
                "\t\tzone--;\n"
                "\t} else {\n"
                "\t\tswitch (type) {\n"
                "\t\tcase MON1:\n"
                "\t\t\tWARN(1, \"Invalid\\n\");\n"
                "\t\t\treturn 0;\n"
                "\t\tcase MON2:\n"
                "\t\t\tzone_counts = readl_relaxed(MON2_ZONE_CNT(m));\n"
                "\t\t\tbreak;\n"
                "\t\tcase MON3:\n"
                "\t\t\tzone_counts = readl_relaxed(MON3_ZONE_CNT(m));\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (zone_counts) {\n"
                "\t\t\tzone = get_bitmask_order(zone_counts) - 1;\n"
                "\t\t\tzone /= 8;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn min_t(u32, zone, 3U);\n",
            ),
            (
                "static unsigned int mbps_to_bytes(unsigned long mbps, unsigned int ms,\n"
                "\t\t\t\t  unsigned int tolerance_percent)\n"
                "{\n"
                "\tmbps *= (100 + tolerance_percent) * ms;\n"
                "\tmbps /= 100;\n"
                "\tmbps = DIV_ROUND_UP(mbps, MSEC_PER_SEC);\n"
                "\tmbps *= SZ_1M;\n"
                "\treturn mbps;\n"
                "}\n",
                "static unsigned int mbps_to_bytes(unsigned long mbps, unsigned int ms,\n"
                "\t\t\t\t  unsigned int tolerance_percent)\n"
                "{\n"
                "\tu64 bytes = (u64)mbps * (100U + tolerance_percent) * ms;\n"
                "\n"
                "\tdo_div(bytes, 100U);\n"
                "\tbytes = DIV_ROUND_UP_ULL(bytes, MSEC_PER_SEC);\n"
                "\tbytes = min_t(u64, bytes, U32_MAX / SZ_1M);\n"
                "\treturn (unsigned int)(bytes * SZ_1M);\n"
                "}\n",
            ),
            (
                "static irqreturn_t\n"
                "__bwmon_intr_handler(int irq, void *dev, enum mon_reg_type type)\n"
                "{\n"
                "\tstruct bwmon *m = dev;\n"
                "\n"
                "\tm->intr_status = mon_irq_status(m, type);\n"
                "\tif (!m->intr_status)\n"
                "\t\treturn IRQ_NONE;\n",
                "static irqreturn_t\n"
                "__bwmon_intr_handler(int irq, void *dev, enum mon_reg_type type)\n"
                "{\n"
                "\tstruct bwmon *m = dev;\n"
                "\tu32 status;\n"
                "\n"
                "\tstatus = mon_irq_status(m, type);\n"
                "\tif (!status)\n"
                "\t\treturn IRQ_NONE;\n"
                "\tWRITE_ONCE(m->intr_status, status);\n",
            ),
            (
                "\tswitch (type) {\n"
                "\tcase MON1:\n"
                "\t\thandler = bwmon_intr_handler;\n"
                "\t\tlimit = mbps_to_bytes(mbps, hw->df->profile->polling_ms, 0);\n"
                "\t\tbreak;\n",
                "\tif (!hw->df || !hw->df->profile)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tswitch (type) {\n"
                "\tcase MON1:\n"
                "\t\thandler = bwmon_intr_handler;\n"
                "\t\tlimit = mbps_to_bytes(mbps, hw->df->profile->polling_ms, 0);\n"
                "\t\tbreak;\n",
            ),
            (
                "\t\tret = of_property_read_u32(dev->of_node, \"qcom,mport\", &data);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(dev, \"mport not found! (%d)\\n\", ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tm->mport = data;\n",
                "\t\tret = of_property_read_u32(dev->of_node, \"qcom,mport\", &data);\n"
                "\t\tif (ret < 0 || data >= 32) {\n"
                "\t\t\tdev_err(dev, \"mport not found or invalid! (%d, %u)\\n\",\n"
                "\t\t\t\tret, data);\n"
                "\t\t\treturn ret < 0 ? ret : -EINVAL;\n"
                "\t\t}\n"
                "\t\tm->mport = data;\n",
            ),
            (
                "\t\tif (ret < 0) { /* COS17_BIMC_BWMON_DT_REFCOUNT_FIX */\n"
                "\t\t\tdev_err(dev, \"HW sampling rate not specified!\\n\");\n"
                "\t\t\tof_node_put(m->hw.of_node);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (of_property_read_u32(dev->of_node, \"qcom,count-unit\", &count_unit))\n"
                "\t\tcount_unit = SZ_1M;\n"
                "\tm->count_shift = order_base_2(count_unit);\n",
                "\t\tif (ret < 0 || !m->hw_timer_hz) { /* COS17_BIMC_BWMON_DT_REFCOUNT_FIX */\n"
                "\t\t\tdev_err(dev, \"HW sampling rate not specified or zero!\\n\");\n"
                "\t\t\tof_node_put(m->hw.of_node);\n"
                "\t\t\treturn ret < 0 ? ret : -EINVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (of_property_read_u32(dev->of_node, \"qcom,count-unit\", &count_unit))\n"
                "\t\tcount_unit = SZ_1M;\n"
                "\tif (!count_unit || count_unit > BIT(31)) {\n"
                "\t\tdev_err(dev, \"Invalid count-unit: %u\\n\", count_unit);\n"
                "\t\tof_node_put(m->hw.of_node);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tm->count_shift = order_base_2(count_unit);\n",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/devfreq/devfreq-event.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/devfreq-event.c",
        "/* COS17_R12_W4_DEVFREQ_EVENT_FIX */",
        "devfreq-event.c TOCTOU locking, NULL checks, error propagation, scnprintf",
        [
            (
                "\tif (!devfreq_event_is_enabled(edev))\n"
                "\t\treturn -EPERM;\n"
                "\n"
                "\tmutex_lock(&edev->lock);\n"
                "\tret = edev->desc->ops->set_event(edev);\n"
                "\tmutex_unlock(&edev->lock);\n",
                "\tmutex_lock(&edev->lock); /* COS17_R12_W4_DEVFREQ_EVENT_FIX */\n"
                "\tif (edev->enable_count <= 0) {\n"
                "\t\tmutex_unlock(&edev->lock);\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\tret = edev->desc->ops->set_event(edev);\n"
                "\tmutex_unlock(&edev->lock);\n",
            ),
            (
                "\tif (!devfreq_event_is_enabled(edev))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tedata->total_count = edata->load_count = 0;\n"
                "\n"
                "\tmutex_lock(&edev->lock);\n"
                "\tret = edev->desc->ops->get_event(edev, edata);\n"
                "\tif (ret < 0)\n"
                "\t\tedata->total_count = edata->load_count = 0;\n"
                "\tmutex_unlock(&edev->lock);\n",
                "\tif (!edata)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&edev->lock);\n"
                "\tif (edev->enable_count <= 0) {\n"
                "\t\tmutex_unlock(&edev->lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tedata->total_count = edata->load_count = 0;\n"
                "\tret = edev->desc->ops->get_event(edev, edata);\n"
                "\tif (ret < 0)\n"
                "\t\tedata->total_count = edata->load_count = 0;\n"
                "\tmutex_unlock(&edev->lock);\n",
            ),
            (
                "\tif (!devfreq_event_is_enabled(edev))\n"
                "\t\treturn -EPERM;\n"
                "\n"
                "\tmutex_lock(&edev->lock);\n"
                "\tif (edev->desc->ops && edev->desc->ops->reset)\n"
                "\t\tret = edev->desc->ops->reset(edev);\n"
                "\tmutex_unlock(&edev->lock);\n",
                "\tmutex_lock(&edev->lock);\n"
                "\tif (edev->enable_count <= 0) {\n"
                "\t\tmutex_unlock(&edev->lock);\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\tif (edev->desc->ops && edev->desc->ops->reset)\n"
                "\t\tret = edev->desc->ops->reset(edev);\n"
                "\tmutex_unlock(&edev->lock);\n",
            ),
            (
                "\tif (!dev->of_node)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n",
                "\tif (!dev || !dev->of_node)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n",
            ),
            (
                "\t\tif (of_node_name_eq(node, edev->desc->name))\n",
                "\t\tif (edev->desc && edev->desc->name &&\n"
                "\t\t    of_node_name_eq(node, edev->desc->name))\n",
            ),
            (
                "\tif (IS_ERR(edev)) {\n"
                "\t\tdevres_free(ptr);\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}\n",
                "\tif (IS_ERR(edev)) {\n"
                "\t\tdevres_free(ptr);\n"
                "\t\treturn edev;\n"
                "\t}\n",
            ),
            (
                "\tif (!edev || !edev->desc)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn sprintf(buf, \"%s\\n\", edev->desc->name);\n",
                "\tif (!edev || !edev->desc || !edev->desc->name)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", edev->desc->name);\n",
            ),
            (
                "\treturn sprintf(buf, \"%d\\n\", edev->enable_count);\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", edev->enable_count);\n",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/devfreq/devfreq.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/devfreq.c",
        "/* COS17_R12_W4_DEVFREQ_CORE_FIX */",
        "devfreq.c gov start/stop/revert NULL/state fixes, suspend_count, freq_table bounds, scnprintf",
        [
            (
                "\t/* Immediately exit if previous_freq is not initialized yet. */\n"
                "\tif (!devfreq->previous_freq)\n"
                "\t\tgoto out;\n",
                "\t/* Immediately exit if previous_freq is not initialized yet. */\n"
                "\tif (!devfreq->previous_freq || !devfreq->time_in_state || /* COS17_R12_W4_DEVFREQ_CORE_FIX */\n"
                "\t    !devfreq->trans_table)\n"
                "\t\tgoto out;\n",
            ),
            (
                "\tif (devfreq->profile->get_cur_freq)\n"
                "\t\tdevfreq->profile->get_cur_freq(devfreq->dev.parent, &cur_freq);\n"
                "\telse\n"
                "\t\tcur_freq = devfreq->previous_freq;\n",
                "\tif (!devfreq->profile->get_cur_freq ||\n"
                "\t    devfreq->profile->get_cur_freq(devfreq->dev.parent, &cur_freq))\n"
                "\t\tcur_freq = devfreq->previous_freq;\n",
            ),
            (
                "\tqueue_delayed_work(devfreq_wq, &devfreq->work,\n"
                "\t\t\t\tmsecs_to_jiffies(devfreq->profile->polling_ms));\n"
                "\tmutex_unlock(&devfreq->lock);\n",
                "\tif (!devfreq->stop_polling && devfreq->profile->polling_ms)\n"
                "\t\tqueue_delayed_work(devfreq_wq, &devfreq->work,\n"
                "\t\t\t\tmsecs_to_jiffies(devfreq->profile->polling_ms));\n"
                "\tmutex_unlock(&devfreq->lock);\n",
            ),
            (
                "\tstrncpy(devfreq->governor_name, governor_name, DEVFREQ_NAME_LEN);\n",
                "\tstrscpy(devfreq->governor_name, governor_name, DEVFREQ_NAME_LEN);\n",
            ),
            (
                "\tif (err) {\n"
                "\t\tdev_err(dev, \"%s: Unable to start governor for the device\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto err_init;\n"
                "\t}\n",
                "\tif (err) {\n"
                "\t\tdev_err(dev, \"%s: Unable to start governor for the device\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tdevfreq->governor = NULL;\n"
                "\t\tgoto err_init;\n"
                "\t}\n",
            ),
            (
                "\tif (devfreq->governor)\n"
                "\t\tdevfreq->governor->event_handler(devfreq,\n"
                "\t\t\t\t\t\t DEVFREQ_GOV_STOP, NULL);\n"
                "\tdevice_unregister(&devfreq->dev);\n",
                "\tif (devfreq->governor) {\n"
                "\t\tdevfreq->governor->event_handler(devfreq,\n"
                "\t\t\t\t\t\t DEVFREQ_GOV_STOP, NULL);\n"
                "\t\tdevfreq->governor = NULL;\n"
                "\t}\n"
                "\tdevice_unregister(&devfreq->dev);\n",
            ),
            (
                "\tif (devfreq->governor) {\n"
                "\t\tevent_mutex_lock(devfreq);\n"
                "\t\tret = devfreq->governor->event_handler(devfreq,\n"
                "\t\t\t\t\tDEVFREQ_GOV_SUSPEND, NULL);\n"
                "\t\tevent_mutex_unlock(devfreq);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tif (devfreq->suspend_freq >= devfreq->scaling_min_freq) {\n"
                "\t\tmutex_lock(&devfreq->lock);\n"
                "\t\tret = devfreq_set_target(devfreq, devfreq->suspend_freq, 0);\n"
                "\t\tmutex_unlock(&devfreq->lock);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n",
                "\tif (devfreq->governor) {\n"
                "\t\tevent_mutex_lock(devfreq);\n"
                "\t\tret = devfreq->governor->event_handler(devfreq,\n"
                "\t\t\t\t\tDEVFREQ_GOV_SUSPEND, NULL);\n"
                "\t\tevent_mutex_unlock(devfreq);\n"
                "\t\tif (ret) {\n"
                "\t\t\tatomic_dec(&devfreq->suspend_count);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (devfreq->suspend_freq >= devfreq->scaling_min_freq) {\n"
                "\t\tmutex_lock(&devfreq->lock);\n"
                "\t\tret = devfreq_set_target(devfreq, devfreq->suspend_freq, 0);\n"
                "\t\tmutex_unlock(&devfreq->lock);\n"
                "\t\tif (ret) {\n"
                "\t\t\tif (devfreq->governor) {\n"
                "\t\t\t\tevent_mutex_lock(devfreq);\n"
                "\t\t\t\tdevfreq->governor->event_handler(devfreq,\n"
                "\t\t\t\t\t\tDEVFREQ_GOV_RESUME, NULL);\n"
                "\t\t\t\tevent_mutex_unlock(devfreq);\n"
                "\t\t\t}\n"
                "\t\t\tatomic_dec(&devfreq->suspend_count);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (atomic_dec_return(&devfreq->suspend_count) >= 1)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (devfreq->resume_freq) {\n"
                "\t\tmutex_lock(&devfreq->lock);\n"
                "\t\tret = devfreq_set_target(devfreq, devfreq->resume_freq, 0);\n"
                "\t\tmutex_unlock(&devfreq->lock);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tif (devfreq->governor) {\n"
                "\t\tevent_mutex_lock(devfreq);\n"
                "\t\tret = devfreq->governor->event_handler(devfreq,\n"
                "\t\t\t\t\tDEVFREQ_GOV_RESUME, NULL);\n"
                "\t\tevent_mutex_unlock(devfreq);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n",
                "\tret = atomic_dec_if_positive(&devfreq->suspend_count);\n"
                "\tif (ret != 0)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (devfreq->resume_freq) {\n"
                "\t\tmutex_lock(&devfreq->lock);\n"
                "\t\tret = devfreq_set_target(devfreq, devfreq->resume_freq, 0);\n"
                "\t\tmutex_unlock(&devfreq->lock);\n"
                "\t\tif (ret) {\n"
                "\t\t\tatomic_inc(&devfreq->suspend_count);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (devfreq->governor) {\n"
                "\t\tevent_mutex_lock(devfreq);\n"
                "\t\tret = devfreq->governor->event_handler(devfreq,\n"
                "\t\t\t\t\tDEVFREQ_GOV_RESUME, NULL);\n"
                "\t\tevent_mutex_unlock(devfreq);\n"
                "\t\tif (ret) {\n"
                "\t\t\tatomic_inc(&devfreq->suspend_count);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\t\tif (ret) {\n"
                "\t\t\t\tdev_warn(dev, \"%s: Governor %s start=%d\\n\",\n"
                "\t\t\t\t\t __func__, devfreq->governor->name,\n"
                "\t\t\t\t\t ret);\n"
                "\t\t\t}\n",
                "\t\t\tif (ret) {\n"
                "\t\t\t\tdev_warn(dev, \"%s: Governor %s start=%d\\n\",\n"
                "\t\t\t\t\t __func__, devfreq->governor->name,\n"
                "\t\t\t\t\t ret);\n"
                "\t\t\t\tdevfreq->governor = NULL;\n"
                "\t\t\t}\n",
            ),
            (
                "\treturn sprintf(buf, \"%s\\n\", dev_name(devfreq->dev.parent));\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", dev_name(devfreq->dev.parent));\n",
            ),
            (
                "\treturn sprintf(buf, \"%s\\n\", to_devfreq(dev)->governor->name);\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", to_devfreq(dev)->governor->name);\n",
            ),
            (
                "\tprev_governor = df->governor;\n"
                "\tdf->governor = governor;\n"
                "\tstrncpy(df->governor_name, governor->name, DEVFREQ_NAME_LEN);\n"
                "\tret = df->governor->event_handler(df, DEVFREQ_GOV_START, NULL);\n"
                "\tif (ret) {\n"
                "\t\tdev_warn(dev, \"%s: Governor %s not started(%d)\\n\",\n"
                "\t\t\t __func__, df->governor->name, ret);\n"
                "\t\tdf->governor = prev_governor;\n"
                "\t\tstrncpy(df->governor_name, prev_governor->name,\n"
                "\t\t\tDEVFREQ_NAME_LEN);\n"
                "\t\tret = df->governor->event_handler(df, DEVFREQ_GOV_START, NULL);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\t\"%s: reverting to Governor %s failed (%d)\\n\",\n"
                "\t\t\t\t__func__, df->governor_name, ret);\n"
                "\t\t\tdf->governor = NULL;\n"
                "\t\t}\n"
                "\t}\n",
                "\tprev_governor = df->governor;\n"
                "\tdf->governor = governor;\n"
                "\tstrscpy(df->governor_name, governor->name, DEVFREQ_NAME_LEN);\n"
                "\tret = df->governor->event_handler(df, DEVFREQ_GOV_START, NULL);\n"
                "\tif (ret) {\n"
                "\t\tdev_warn(dev, \"%s: Governor %s not started(%d)\\n\",\n"
                "\t\t\t __func__, df->governor->name, ret);\n"
                "\t\tdf->governor = prev_governor;\n"
                "\t\tif (prev_governor) {\n"
                "\t\t\tstrscpy(df->governor_name, prev_governor->name,\n"
                "\t\t\t\tDEVFREQ_NAME_LEN);\n"
                "\t\t\tif (df->governor->event_handler(df, DEVFREQ_GOV_START, NULL)) {\n"
                "\t\t\t\tdev_err(dev,\n"
                "\t\t\t\t\t\"%s: reverting to Governor %s failed\\n\",\n"
                "\t\t\t\t\t__func__, df->governor_name);\n"
                "\t\t\t\tdf->governor = NULL;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tdf->governor_name[0] = '\\0';\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (df->governor && df->governor->immutable) {\n"
                "\t\tcount = scnprintf(&buf[count], DEVFREQ_NAME_LEN,\n"
                "\t\t\t\t  \"%s \", df->governor_name);\n"
                "\t/*\n"
                "\t * The devfreq device shows the registered governor except for\n"
                "\t * immutable governors such as passive governor .\n"
                "\t */\n"
                "\t} else {\n"
                "\t\tstruct devfreq_governor *governor;\n"
                "\n"
                "\t\tlist_for_each_entry(governor, &devfreq_governor_list, node) {\n"
                "\t\t\tif (governor->immutable)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tcount += scnprintf(&buf[count], (PAGE_SIZE - count - 2),\n"
                "\t\t\t\t\t   \"%s \", governor->name);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmutex_unlock(&devfreq_list_lock);\n"
                "\n"
                "\t/* Truncate the trailing space */\n"
                "\tif (count)\n"
                "\t\tcount--;\n"
                "\n"
                "\tcount += sprintf(&buf[count], \"\\n\");\n",
                "\tif (df->governor && df->governor->immutable) {\n"
                "\t\tcount = scnprintf(&buf[count], PAGE_SIZE - 1,\n"
                "\t\t\t\t  \"%s \", df->governor_name);\n"
                "\t/*\n"
                "\t * The devfreq device shows the registered governor except for\n"
                "\t * immutable governors such as passive governor .\n"
                "\t */\n"
                "\t} else {\n"
                "\t\tstruct devfreq_governor *governor;\n"
                "\n"
                "\t\tlist_for_each_entry(governor, &devfreq_governor_list, node) {\n"
                "\t\t\tif (governor->immutable)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tif (count >= PAGE_SIZE - 2)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tcount += scnprintf(&buf[count], (PAGE_SIZE - count - 2),\n"
                "\t\t\t\t\t   \"%s \", governor->name);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmutex_unlock(&devfreq_list_lock);\n"
                "\n"
                "\t/* Truncate the trailing space */\n"
                "\tif (count)\n"
                "\t\tcount--;\n"
                "\n"
                "\tcount += scnprintf(&buf[count], PAGE_SIZE - count, \"\\n\");\n",
            ),
            (
                "\tif (devfreq->profile->get_cur_freq &&\n"
                "\t\t!devfreq->profile->get_cur_freq(devfreq->dev.parent, &freq))\n"
                "\t\treturn sprintf(buf, \"%lu\\n\", freq);\n"
                "\n"
                "\treturn sprintf(buf, \"%lu\\n\", devfreq->previous_freq);\n",
                "\tif (devfreq->profile->get_cur_freq &&\n"
                "\t\t!devfreq->profile->get_cur_freq(devfreq->dev.parent, &freq))\n"
                "\t\treturn scnprintf(buf, PAGE_SIZE, \"%lu\\n\", freq);\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%lu\\n\", devfreq->previous_freq);\n",
            ),
            (
                "\treturn sprintf(buf, \"%lu\\n\", to_devfreq(dev)->previous_freq);\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%lu\\n\", to_devfreq(dev)->previous_freq);\n",
            ),
            (
                "\treturn sprintf(buf, \"%d\\n\", to_devfreq(dev)->profile->polling_ms);\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%u\\n\", to_devfreq(dev)->profile->polling_ms);\n",
            ),
            (
                "\t\t/* Get minimum frequency according to sorting order */\n"
                "\t\tif (freq_table[0] < freq_table[df->profile->max_state - 1])\n"
                "\t\t\tvalue = freq_table[0];\n"
                "\t\telse\n"
                "\t\t\tvalue = freq_table[df->profile->max_state - 1];\n",
                "\t\tif (!freq_table || !df->profile->max_state) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* Get minimum frequency according to sorting order */\n"
                "\t\tif (freq_table[0] < freq_table[df->profile->max_state - 1])\n"
                "\t\t\tvalue = freq_table[0];\n"
                "\t\telse\n"
                "\t\t\tvalue = freq_table[df->profile->max_state - 1];\n",
            ),
            (
                "\treturn sprintf(buf, \"%lu\\n\", max(df->scaling_min_freq, df->min_freq));\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%lu\\n\", max(df->scaling_min_freq, df->min_freq));\n",
            ),
            (
                "\t\t/* Get maximum frequency according to sorting order */\n"
                "\t\tif (freq_table[0] < freq_table[df->profile->max_state - 1])\n"
                "\t\t\tvalue = freq_table[df->profile->max_state - 1];\n"
                "\t\telse\n"
                "\t\t\tvalue = freq_table[0];\n",
                "\t\tif (!freq_table || !df->profile->max_state) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* Get maximum frequency according to sorting order */\n"
                "\t\tif (freq_table[0] < freq_table[df->profile->max_state - 1])\n"
                "\t\t\tvalue = freq_table[df->profile->max_state - 1];\n"
                "\t\telse\n"
                "\t\t\tvalue = freq_table[0];\n",
            ),
            (
                "\treturn sprintf(buf, \"%lu\\n\", min(df->scaling_max_freq, df->max_freq));\n",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%lu\\n\", min(df->scaling_max_freq, df->max_freq));\n",
            ),
            (
                "\tfor (i = 0; i < df->profile->max_state; i++)\n"
                "\t\tcount += scnprintf(&buf[count], (PAGE_SIZE - count - 2),\n"
                "\t\t\t\t\"%lu \", df->profile->freq_table[i]);\n"
                "\n"
                "\tmutex_unlock(&df->lock);\n"
                "\t/* Truncate the trailing space */\n"
                "\tif (count)\n"
                "\t\tcount--;\n"
                "\n"
                "\tcount += sprintf(&buf[count], \"\\n\");\n",
                "\tfor (i = 0; i < df->profile->max_state; i++) {\n"
                "\t\tif (count >= PAGE_SIZE - 2)\n"
                "\t\t\tbreak;\n"
                "\t\tcount += scnprintf(&buf[count], (PAGE_SIZE - count - 2),\n"
                "\t\t\t\t\"%lu \", df->profile->freq_table[i]);\n"
                "\t}\n"
                "\n"
                "\tmutex_unlock(&df->lock);\n"
                "\t/* Truncate the trailing space */\n"
                "\tif (count)\n"
                "\t\tcount--;\n"
                "\n"
                "\tcount += scnprintf(&buf[count], PAGE_SIZE - count, \"\\n\");\n",
            ),
            (
                "\tif (max_state == 0)\n"
                "\t\treturn sprintf(buf, \"Not Supported.\\n\");\n",
                "\tif (max_state == 0 || !devfreq->profile->freq_table ||\n"
                "\t    !devfreq->trans_table || !devfreq->time_in_state)\n"
                "\t\treturn scnprintf(buf, PAGE_SIZE, \"Not Supported.\\n\");\n",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/devfreq/devfreq_icc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/devfreq_icc.c",
        "/* COS17_R12_W4_DEVFREQ_ICC_FIX */",
        "devfreq_icc.c remove UAF order, ddr_type shift UB, MMIO bounds, opp_table leak, U32 clamp",
        [
            (
                "\tstruct devfreq\t\t\t*df;\n"
                "\tstruct devfreq_dev_profile\tdp;\n",
                "\tstruct devfreq\t\t\t*df; /* COS17_R12_W4_DEVFREQ_ICC_FIX */\n"
                "\tstruct opp_table\t\t*opp_table;\n"
                "\tbool\t\t\t\tof_opp_added;\n"
                "\tbool\t\t\t\tl3_opp_added;\n"
                "\tstruct devfreq_dev_profile\tdp;\n",
            ),
            (
                "static u64 mbps_to_hz_icc(u32 in, uint width)\n"
                "{\n"
                "\tu64 result;\n"
                "\tu32 quot = in / width;\n"
                "\tu32 rem = in % width;\n"
                "\n"
                "\tresult = quot * MBYTE + div_u64(rem * MBYTE, width);\n"
                "\treturn result;\n"
                "}\n",
                "static u64 mbps_to_hz_icc(u32 in, uint width)\n"
                "{\n"
                "\tu64 result;\n"
                "\tu32 quot, rem;\n"
                "\n"
                "\tif (!width)\n"
                "\t\treturn 0;\n"
                "\tquot = in / width;\n"
                "\trem = in % width;\n"
                "\tresult = (u64)quot * MBYTE + div_u64((u64)rem * MBYTE, width);\n"
                "\treturn result;\n"
                "}\n",
            ),
            (
                "\tret = icc_set_bw(d->icc_path, icc_ab, icc_ib);\n",
                "\tret = icc_set_bw(d->icc_path,\n"
                "\t\t\t (u32)min_t(u64, icc_ab, U32_MAX),\n"
                "\t\t\t (u32)min_t(u64, icc_ib, U32_MAX));\n",
            ),
            (
                "\tstruct resource res;\n"
                "\tvoid __iomem *ftbl_base;\n"
                "\tunsigned int ftbl_row_size = FTBL_ROW_SIZE;\n",
                "\tstruct resource res;\n"
                "\tresource_size_t res_size;\n"
                "\tvoid __iomem *ftbl_base;\n"
                "\tunsigned int ftbl_row_size = FTBL_ROW_SIZE;\n",
            ),
            (
                "\tftbl_base = devm_ioremap(dev, res.start, resource_size(&res));\n"
                "\tif (!ftbl_base) {\n"
                "\t\tdev_err(dev, \"Unable to map ftbl-base!\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tof_property_read_u32(dev->of_node, \"qcom,ftbl-row-size\",\n"
                "\t\t\t\t\t\t&ftbl_row_size);\n"
                "\n"
                "\tfor (i = 0; i < MAX_L3_ENTRIES; i++) {\n"
                "\t\tdata = readl_relaxed(ftbl_base + i * ftbl_row_size);\n",
                "\tres_size = resource_size(&res);\n"
                "\tftbl_base = devm_ioremap(dev, res.start, res_size);\n"
                "\tif (!ftbl_base) {\n"
                "\t\tdev_err(dev, \"Unable to map ftbl-base!\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tof_property_read_u32(dev->of_node, \"qcom,ftbl-row-size\",\n"
                "\t\t\t\t\t\t&ftbl_row_size);\n"
                "\tif (ftbl_row_size < sizeof(u32)) {\n"
                "\t\tdev_err(dev, \"Invalid ftbl-row-size: %u\\n\", ftbl_row_size);\n"
                "\t\tdevm_iounmap(dev, ftbl_base);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < MAX_L3_ENTRIES; i++) {\n"
                "\t\tif ((u64)i * ftbl_row_size + sizeof(u32) > res_size)\n"
                "\t\t\tbreak;\n"
                "\t\tdata = readl_relaxed(ftbl_base + i * ftbl_row_size);\n",
            ),
            (
                "\tdevm_iounmap(dev, ftbl_base);\n"
                "\tuse_cached_l3_freqs = true;\n"
                "\n"
                "\treturn 0;\n",
                "\tdevm_iounmap(dev, ftbl_base);\n"
                "\tif (!i) {\n"
                "\t\tdev_err(dev, \"Empty L3 frequency table!\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tuse_cached_l3_freqs = true;\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tstruct opp_table *opp_table;\n"
                "\tu32 version;\n",
                "\tstruct opp_table *opp_table;\n"
                "\tint ddr_type;\n"
                "\tu32 version;\n",
            ),
            (
                "\tif (of_device_is_compatible(dev->of_node, \"qcom,devfreq-icc-ddr\")) {\n"
                "\t\tversion = (1 << of_fdt_get_ddrtype());\n"
                "\t\topp_table = dev_pm_opp_set_supported_hw(dev, &version, 1);\n"
                "\t\tif (IS_ERR(opp_table)) {\n"
                "\t\t\tdev_err(dev, \"Failed to set supported hardware\\n\");\n"
                "\t\t\treturn PTR_ERR(opp_table);\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (of_device_is_compatible(dev->of_node, \"qcom,devfreq-icc-ddr\")) {\n"
                "\t\tddr_type = of_fdt_get_ddrtype();\n"
                "\t\tif (ddr_type < 0 || ddr_type >= 32) {\n"
                "\t\t\tdev_err(dev, \"Invalid DDR type: %d\\n\", ddr_type);\n"
                "\t\t\treturn ddr_type < 0 ? ddr_type : -EINVAL;\n"
                "\t\t}\n"
                "\t\tversion = 1U << ddr_type;\n"
                "\t\topp_table = dev_pm_opp_set_supported_hw(dev, &version, 1);\n"
                "\t\tif (IS_ERR(opp_table)) {\n"
                "\t\t\tdev_err(dev, \"Failed to set supported hardware\\n\");\n"
                "\t\t\treturn PTR_ERR(opp_table);\n"
                "\t\t}\n"
                "\t\td->opp_table = opp_table;\n"
                "\t}\n",
            ),
            (
                "\t\tif (ret < 0 || !d->width) {\n"
                "\t\t\tdev_err(dev, \"Missing or invalid bus-width: %d\\n\", ret);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\t\tif (ret < 0 || !d->width) {\n"
                "\t\t\tdev_err(dev, \"Missing or invalid bus-width: %d\\n\", ret);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err_opp;\n"
                "\t\t}\n",
            ),
            (
                "\t\tmutex_lock(&l3_freqs_lock);\n"
                "\t\tif (use_cached_l3_freqs) {\n"
                "\t\t\tmutex_unlock(&l3_freqs_lock);\n"
                "\t\t\tret = copy_l3_opp_table(dev);\n"
                "\t\t} else {\n"
                "\t\t\tret = populate_l3_opp_table(dev);\n"
                "\t\t\tmutex_unlock(&l3_freqs_lock);\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tret = dev_pm_opp_of_add_table(dev);\n"
                "\t}\n",
                "\t\tmutex_lock(&l3_freqs_lock);\n"
                "\t\tif (use_cached_l3_freqs)\n"
                "\t\t\tret = copy_l3_opp_table(dev);\n"
                "\t\telse\n"
                "\t\t\tret = populate_l3_opp_table(dev);\n"
                "\t\tmutex_unlock(&l3_freqs_lock);\n"
                "\t\tif (!ret)\n"
                "\t\t\td->l3_opp_added = true;\n"
                "\t} else {\n"
                "\t\tret = dev_pm_opp_of_add_table(dev);\n"
                "\t\tif (!ret)\n"
                "\t\t\td->of_opp_added = true;\n"
                "\t}\n",
            ),
            (
                "\t\tif (ret != -EPROBE_DEFER)\n"
                "\t\t\tdev_err(dev, \"Unable to register icc path: %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\t\tif (ret != -EPROBE_DEFER)\n"
                "\t\t\tdev_err(dev, \"Unable to register icc path: %d\\n\", ret);\n"
                "\t\tgoto err_opp;\n"
                "\t}\n",
            ),
            (
                "\td->df = devfreq_add_device(dev, p, gov_name, NULL);\n"
                "\tif (IS_ERR(d->df)) {\n"
                "\t\ticc_put(d->icc_path);\n"
                "\t\treturn PTR_ERR(d->df);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "int devfreq_remove_icc(struct device *dev)\n"
                "{\n"
                "\tstruct dev_data *d = dev_get_drvdata(dev);\n"
                "\n"
                "\ticc_put(d->icc_path);\n"
                "\tdevfreq_remove_device(d->df);\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "int devfreq_suspend_icc(struct device *dev)\n"
                "{\n"
                "\tstruct dev_data *d = dev_get_drvdata(dev);\n"
                "\n"
                "\treturn devfreq_suspend_device(d->df);\n"
                "}\n"
                "\n"
                "int devfreq_resume_icc(struct device *dev)\n"
                "{\n"
                "\tstruct dev_data *d = dev_get_drvdata(dev);\n"
                "\n"
                "\treturn devfreq_resume_device(d->df);\n"
                "}\n",
                "\td->df = devfreq_add_device(dev, p, gov_name, NULL);\n"
                "\tif (IS_ERR(d->df)) {\n"
                "\t\tret = PTR_ERR(d->df);\n"
                "\t\td->df = NULL;\n"
                "\t\ticc_put(d->icc_path);\n"
                "\t\td->icc_path = NULL;\n"
                "\t\tgoto err_opp;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_opp:\n"
                "\tif (d->of_opp_added) {\n"
                "\t\tdev_pm_opp_of_remove_table(dev);\n"
                "\t\td->of_opp_added = false;\n"
                "\t}\n"
                "\tif (d->l3_opp_added) {\n"
                "\t\tdev_pm_opp_remove_table(dev);\n"
                "\t\td->l3_opp_added = false;\n"
                "\t}\n"
                "\tif (d->opp_table) {\n"
                "\t\tdev_pm_opp_put_supported_hw(d->opp_table);\n"
                "\t\td->opp_table = NULL;\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "int devfreq_remove_icc(struct device *dev)\n"
                "{\n"
                "\tstruct dev_data *d = dev_get_drvdata(dev);\n"
                "\n"
                "\tif (!d)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(d->df)) {\n"
                "\t\tdevfreq_remove_device(d->df);\n"
                "\t\td->df = NULL;\n"
                "\t}\n"
                "\ticc_put(d->icc_path);\n"
                "\td->icc_path = NULL;\n"
                "\tif (d->of_opp_added) {\n"
                "\t\tdev_pm_opp_of_remove_table(dev);\n"
                "\t\td->of_opp_added = false;\n"
                "\t}\n"
                "\tif (d->l3_opp_added) {\n"
                "\t\tdev_pm_opp_remove_table(dev);\n"
                "\t\td->l3_opp_added = false;\n"
                "\t}\n"
                "\tif (d->opp_table) {\n"
                "\t\tdev_pm_opp_put_supported_hw(d->opp_table);\n"
                "\t\td->opp_table = NULL;\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "int devfreq_suspend_icc(struct device *dev)\n"
                "{\n"
                "\tstruct dev_data *d = dev_get_drvdata(dev);\n"
                "\n"
                "\tif (!d || IS_ERR_OR_NULL(d->df))\n"
                "\t\treturn -ENODEV;\n"
                "\treturn devfreq_suspend_device(d->df);\n"
                "}\n"
                "\n"
                "int devfreq_resume_icc(struct device *dev)\n"
                "{\n"
                "\tstruct dev_data *d = dev_get_drvdata(dev);\n"
                "\n"
                "\tif (!d || IS_ERR_OR_NULL(d->df))\n"
                "\t\treturn -ENODEV;\n"
                "\treturn devfreq_resume_device(d->df);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/devfreq/devfreq_qcom_qoslat.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/devfreq_qcom_qoslat.c",
        "/* COS17_R12_W4_DEVFREQ_QOSLAT_FIX */",
        "devfreq_qcom_qoslat.c serialize mbox updates, preserve agg_qos_level on fail, probe rollback",
        [
            (
                "#include <linux/of.h>\n",
                "#include <linux/mutex.h> /* COS17_R12_W4_DEVFREQ_QOSLAT_FIX */\n"
                "#include <linux/of.h>\n",
            ),
            (
                "static DEFINE_SPINLOCK(qoslat_lock);\n"
                "static unsigned int agg_qos_level = QOS_LEVEL_OFF;\n"
                "\n"
                "#define MAX_MSG_LEN\t96\n"
                "static int update_qos_level(struct device *dev)\n"
                "{\n"
                "\tstruct qoslat_data *d;\n"
                "\tstruct qmp_pkt pkt;\n"
                "\tchar mbox_msg[MAX_MSG_LEN + 1] = {0};\n"
                "\tchar *qos_msg = \"off\";\n"
                "\tunsigned int qos_lvl = QOS_LEVEL_OFF;\n"
                "\tint ret;\n"
                "\n"
                "\tspin_lock(&qoslat_lock);\n"
                "\tlist_for_each_entry(d, &qoslat_list, list)\n"
                "\t\tqos_lvl = max(d->qos_level, qos_lvl);\n"
                "\n"
                "\tif (qos_lvl == agg_qos_level) {\n"
                "\t\tspin_unlock(&qoslat_lock);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tagg_qos_level = qos_lvl;\n"
                "\n"
                "\tif (agg_qos_level == QOS_LEVEL_ON)\n"
                "\t\tqos_msg = \"on\";\n"
                "\tspin_unlock(&qoslat_lock);\n"
                "\n"
                "\td = dev_get_drvdata(dev);\n"
                "\n"
                "\tsnprintf(mbox_msg, MAX_MSG_LEN, \"{class: ddr, perfmode: %s}\", qos_msg);\n"
                "\tpkt.size = MAX_MSG_LEN;\n"
                "\tpkt.data = mbox_msg;\n"
                "\n"
                "\tret = mbox_send_message(d->mbox, &pkt);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(dev, \"Failed to send mbox message: %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int dev_target(struct device *dev, unsigned long *freq, u32 flags)\n"
                "{\n"
                "\tstruct qoslat_data *d = dev_get_drvdata(dev);\n"
                "\tstruct dev_pm_opp *opp;\n"
                "\n"
                "\topp = devfreq_recommended_opp(dev, freq, flags);\n"
                "\tif (!IS_ERR(opp))\n"
                "\t\tdev_pm_opp_put(opp);\n"
                "\telse\n"
                "\t\treturn PTR_ERR(opp);\n"
                "\n"
                "\tif (*freq == d->qos_level)\n"
                "\t\treturn 0;\n"
                "\n"
                "\td->qos_level = *freq;\n"
                "\n"
                "\treturn update_qos_level(dev);\n"
                "}\n",
                "static DEFINE_SPINLOCK(qoslat_lock);\n"
                "static DEFINE_MUTEX(qoslat_mbox_lock);\n"
                "static unsigned int agg_qos_level = QOS_LEVEL_OFF;\n"
                "\n"
                "#define MAX_MSG_LEN\t96\n"
                "static int update_qos_level(struct device *dev)\n"
                "{\n"
                "\tstruct qoslat_data *d;\n"
                "\tstruct qmp_pkt pkt;\n"
                "\tchar mbox_msg[MAX_MSG_LEN + 1] = {0};\n"
                "\tconst char *qos_msg = \"off\";\n"
                "\tunsigned int qos_lvl = QOS_LEVEL_OFF;\n"
                "\tint ret;\n"
                "\n"
                "\tmutex_lock(&qoslat_mbox_lock);\n"
                "\tspin_lock(&qoslat_lock);\n"
                "\tlist_for_each_entry(d, &qoslat_list, list)\n"
                "\t\tqos_lvl = max(d->qos_level, qos_lvl);\n"
                "\tspin_unlock(&qoslat_lock);\n"
                "\n"
                "\tif (qos_lvl == agg_qos_level) {\n"
                "\t\tmutex_unlock(&qoslat_mbox_lock);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (qos_lvl == QOS_LEVEL_ON)\n"
                "\t\tqos_msg = \"on\";\n"
                "\n"
                "\td = dev_get_drvdata(dev);\n"
                "\n"
                "\tscnprintf(mbox_msg, MAX_MSG_LEN, \"{class: ddr, perfmode: %s}\", qos_msg);\n"
                "\tpkt.size = MAX_MSG_LEN;\n"
                "\tpkt.data = mbox_msg;\n"
                "\n"
                "\tret = mbox_send_message(d->mbox, &pkt);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(dev, \"Failed to send mbox message: %d\\n\", ret);\n"
                "\t\tmutex_unlock(&qoslat_mbox_lock);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tagg_qos_level = qos_lvl;\n"
                "\tmutex_unlock(&qoslat_mbox_lock);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int dev_target(struct device *dev, unsigned long *freq, u32 flags)\n"
                "{\n"
                "\tstruct qoslat_data *d = dev_get_drvdata(dev);\n"
                "\tstruct dev_pm_opp *opp;\n"
                "\tunsigned int old_level;\n"
                "\tint ret;\n"
                "\n"
                "\topp = devfreq_recommended_opp(dev, freq, flags);\n"
                "\tif (!IS_ERR(opp))\n"
                "\t\tdev_pm_opp_put(opp);\n"
                "\telse\n"
                "\t\treturn PTR_ERR(opp);\n"
                "\n"
                "\tspin_lock(&qoslat_lock);\n"
                "\told_level = d->qos_level;\n"
                "\tif (*freq == old_level) {\n"
                "\t\tspin_unlock(&qoslat_lock);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\td->qos_level = *freq;\n"
                "\tspin_unlock(&qoslat_lock);\n"
                "\n"
                "\tret = update_qos_level(dev);\n"
                "\tif (ret < 0) {\n"
                "\t\tspin_lock(&qoslat_lock);\n"
                "\t\td->qos_level = old_level;\n"
                "\t\tspin_unlock(&qoslat_lock);\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "\td->df = devfreq_add_device(dev, p, gov_name, NULL);\n"
                "\tif (IS_ERR(d->df)) {\n"
                "\t\tret = PTR_ERR(d->df);\n"
                "\t\tdev_err(dev, \"Failed to add devfreq device: %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tspin_lock(&qoslat_lock);\n"
                "\tlist_add_tail(&d->list, &qoslat_list);\n"
                "\tspin_unlock(&qoslat_lock);\n",
                "\tspin_lock(&qoslat_lock);\n"
                "\tlist_add_tail(&d->list, &qoslat_list);\n"
                "\tspin_unlock(&qoslat_lock);\n"
                "\n"
                "\td->df = devfreq_add_device(dev, p, gov_name, NULL);\n"
                "\tif (IS_ERR(d->df)) {\n"
                "\t\tret = PTR_ERR(d->df);\n"
                "\t\tdev_err(dev, \"Failed to add devfreq device: %d\\n\", ret);\n"
                "\t\tspin_lock(&qoslat_lock);\n"
                "\t\tlist_del(&d->list);\n"
                "\t\tspin_unlock(&qoslat_lock);\n"
                "\t\tdev_pm_opp_of_remove_table(dev);\n"
                "\t\tmbox_free_channel(d->mbox);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/devfreq/devfreq_simple_dev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/devfreq_simple_dev.c",
        "/* COS17_R12_W4_DEVFREQ_SIMPLE_DEV_FIX */",
        "devfreq_simple_dev.c bounds, 64-bit freq math, DT len, clk_unprepare/opp cleanup on remove",
        [
            (
                "#include <linux/devfreq.h>\n",
                "#include <linux/devfreq.h> /* COS17_R12_W4_DEVFREQ_SIMPLE_DEV_FIX */\n"
                "#include <linux/pm_opp.h>\n",
            ),
            (
                "\tbool\t\t\t\tfreq_in_khz;\n"
                "\tunsigned int\t\t\twidth;\n",
                "\tbool\t\t\t\tfreq_in_khz;\n"
                "\tbool\t\t\t\tclk_prepared;\n"
                "\tunsigned int\t\t\twidth;\n",
            ),
            (
                "\tatmost = p->freq_table[0];\n"
                "\tatleast = p->freq_table[p->max_state-1];\n",
                "\tif (!p->freq_table || p->max_state <= 0)\n"
                "\t\treturn;\n"
                "\tatmost = p->freq_table[0];\n"
                "\tatleast = p->freq_table[p->max_state - 1];\n",
            ),
            (
                "static u64 mbps_to_hz(u32 in, uint width)\n"
                "{\n"
                "\tu64 result;\n"
                "\tu32 quot = in / width;\n"
                "\tu32 rem = in % width;\n"
                "\n"
                "\tresult = quot * MBYTE + div_u64(rem * MBYTE, width);\n"
                "\treturn result;\n"
                "}\n",
                "static u64 mbps_to_hz(u32 in, uint width)\n"
                "{\n"
                "\tu64 result;\n"
                "\tu32 quot, rem;\n"
                "\n"
                "\tif (!width)\n"
                "\t\treturn 0;\n"
                "\tquot = in / width;\n"
                "\trem = in % width;\n"
                "\tresult = (u64)quot * MBYTE + div_u64((u64)rem * MBYTE, width);\n"
                "\treturn result;\n"
                "}\n",
            ),
            (
                "\t\tif (ret < 0 || !d->width) {\n"
                "\t\t\tdev_err(dev, \"Missing or invalid bus-width: %d\\n\", ret);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\t\tif (ret < 0 || !d->width) {\n"
                "\t\t\tdev_err(dev, \"Missing or invalid bus-width: %d\\n\", ret);\n"
                "\t\t\tdev_pm_opp_of_remove_table(dev);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
            ),
            (
                "\tlen /= sizeof(*data);\n"
                "\tdata = devm_kzalloc(dev, len * sizeof(*data), GFP_KERNEL);\n",
                "\tlen /= sizeof(*data);\n"
                "\tif (len <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tdata = devm_kzalloc(dev, len * sizeof(*data), GFP_KERNEL);\n",
            ),
            (
                "\t\tf = clk_round_rate(d->clk, data[i] * 1000);\n",
                "\t\tf = clk_round_rate(d->clk, (unsigned long)data[i] * 1000UL);\n",
            ),
            (
                "\tif (of_property_read_bool(dev->of_node, \"qcom,prepare-clk\")) {\n"
                "\t\tret = clk_prepare(d->clk);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\td->df = devfreq_add_device(dev, p, gov_name, NULL);\n"
                "\tif (IS_ERR(d->df)) {\n"
                "\t\tret = PTR_ERR_OR_ZERO(d->df);\n"
                "\t\tgoto add_err;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "add_err:\n"
                "\tif (of_property_read_bool(dev->of_node, \"qcom,prepare-clk\"))\n"
                "\t\tclk_unprepare(d->clk);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int devfreq_clock_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct dev_data *d = platform_get_drvdata(pdev);\n"
                "\n"
                "\tdevfreq_remove_device(d->df);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\tif (of_property_read_bool(dev->of_node, \"qcom,prepare-clk\")) {\n"
                "\t\tret = clk_prepare(d->clk);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto add_err;\n"
                "\t\td->clk_prepared = true;\n"
                "\t}\n"
                "\n"
                "\td->df = devfreq_add_device(dev, p, gov_name, NULL);\n"
                "\tif (IS_ERR(d->df)) {\n"
                "\t\tret = PTR_ERR(d->df);\n"
                "\t\tgoto add_err;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "add_err:\n"
                "\tif (d->clk_prepared)\n"
                "\t\tclk_unprepare(d->clk);\n"
                "\tif (!d->freq_in_khz)\n"
                "\t\tdev_pm_opp_of_remove_table(dev);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int devfreq_clock_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct dev_data *d = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (!d)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (d->df)\n"
                "\t\tdevfreq_remove_device(d->df);\n"
                "\tif (d->clk_prepared)\n"
                "\t\tclk_unprepare(d->clk);\n"
                "\tif (!d->freq_in_khz)\n"
                "\t\tdev_pm_opp_of_remove_table(&pdev->dev);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/devfreq/governor_bw_hwmon.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/governor_bw_hwmon.c",
        "/* COS17_R12_W4_GOV_BW_HWMON_FIX */",
        "governor_bw_hwmon.c div0, show_list_attr overflow, NULL dev_ab/callbacks, UP_WAKE underflow, list cleanup",
        [
            (
                "\tret = kstrtoint(buf, 10, &val);\t\t\t\t\t\\\n",
                "\tret = kstrtouint(buf, 10, &val); /* COS17_R12_W4_GOV_BW_HWMON_FIX */ \\\n",
            ),
            (
                "\tfor (i = 0; i < n && hw->name[i]; i++)\t\t\t\t\\\n"
                "\t\tcnt += scnprintf(buf + cnt, PAGE_SIZE, \"%u \", hw->name[i]);\\\n"
                "\tcnt += scnprintf(buf + cnt, PAGE_SIZE, \"\\n\");\t\t\t\\\n",
                "\tfor (i = 0; i < n && hw->name[i] && cnt < PAGE_SIZE; i++)\t\\\n"
                "\t\tcnt += scnprintf(buf + cnt, PAGE_SIZE - cnt, \"%u \", hw->name[i]);\\\n"
                "\tif (cnt < PAGE_SIZE)\t\t\t\t\t\t\\\n"
                "\t\tcnt += scnprintf(buf + cnt, PAGE_SIZE - cnt, \"\\n\");\t\\\n",
            ),
            (
                "\tnumvals = min(numvals, n - 1);\t\t\t\t\t\\\n",
                "\tnumvals = min_t(int, max(numvals, 0), n - 1);\t\t\t\\\n",
            ),
            (
                "static unsigned long bytes_to_mbps(unsigned long long bytes, unsigned int us)\n"
                "{\n"
                "\tbytes *= USEC_PER_SEC;\n"
                "\tdo_div(bytes, us);\n"
                "\tbytes = DIV_ROUND_UP_ULL(bytes, SZ_1M);\n"
                "\treturn bytes;\n"
                "}\n"
                "\n"
                "static unsigned int mbps_to_bytes(unsigned long mbps, unsigned int ms)\n"
                "{\n"
                "\tmbps *= ms;\n"
                "\tmbps = DIV_ROUND_UP(mbps, MSEC_PER_SEC);\n"
                "\tmbps *= SZ_1M;\n"
                "\treturn mbps;\n"
                "}\n",
                "static unsigned long bytes_to_mbps(unsigned long long bytes, unsigned int us)\n"
                "{\n"
                "\tif (!us)\n"
                "\t\treturn 0;\n"
                "\tbytes = min_t(unsigned long long, bytes, U64_MAX / USEC_PER_SEC);\n"
                "\tbytes *= USEC_PER_SEC;\n"
                "\tdo_div(bytes, us);\n"
                "\tbytes = DIV_ROUND_UP_ULL(bytes, SZ_1M);\n"
                "\treturn bytes;\n"
                "}\n"
                "\n"
                "static unsigned int mbps_to_bytes(unsigned long mbps, unsigned int ms)\n"
                "{\n"
                "\tu64 bytes = (u64)mbps * ms;\n"
                "\n"
                "\tbytes = DIV_ROUND_UP_ULL(bytes, MSEC_PER_SEC);\n"
                "\tbytes = min_t(u64, bytes, U32_MAX / SZ_1M);\n"
                "\treturn (unsigned int)(bytes * SZ_1M);\n"
                "}\n",
            ),
            (
                "\tdf = hwmon->df;\n"
                "\tnode = df->data;\n"
                "\n"
                "\tts = ktime_get();\n",
                "\tdf = READ_ONCE(hwmon->df);\n"
                "\tif (!df)\n"
                "\t\treturn 0;\n"
                "\tnode = READ_ONCE(df->data);\n"
                "\tif (!node || !node->hw)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tts = ktime_get();\n",
            ),
            (
                "\tdf = hwmon->df;\n"
                "\tnode = df->data;\n"
                "\n"
                "\t/*\n"
                "\t * If this read is in response to an IRQ, the HW monitor should\n",
                "\tdf = READ_ONCE(hwmon->df);\n"
                "\tif (!df)\n"
                "\t\treturn 0;\n"
                "\tnode = READ_ONCE(df->data);\n"
                "\tif (!node || !node->hw)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/*\n"
                "\t * If this read is in response to an IRQ, the HW monitor should\n",
            ),
            (
                "\treturn node->hw->df->max_freq;\n",
                "\treturn (node->hw && node->hw->df) ? node->hw->df->max_freq : mbps;\n",
            ),
            (
                "\tunsigned int new_bw, io_percent = node->io_percent;\n",
                "\tunsigned long new_bw;\n"
                "\tunsigned int io_percent = node->io_percent;\n",
            ),
            (
                "\tif (node->wake == UP_WAKE) {\n"
                "\t\treq_mbps += ((meas_mbps - node->prev_req)\n"
                "\t\t\t\t* node->up_scale) / 100;\n",
                "\tif (node->wake == UP_WAKE) {\n"
                "\t\tif (meas_mbps > node->prev_req)\n"
                "\t\t\treq_mbps += ((meas_mbps - node->prev_req)\n"
                "\t\t\t\t\t* node->up_scale) / 100;\n",
            ),
            (
                "\t} else {\n"
                "\t\tnode->down_cnt = node->down_count;\n"
                "\t\tnode->bytes = hw->set_thres(hw, thres);\n"
                "\t}\n",
                "\t} else if (hw->set_thres) {\n"
                "\t\tnode->down_cnt = node->down_count;\n"
                "\t\tnode->bytes = hw->set_thres(hw, thres);\n"
                "\t}\n",
            ),
            (
                "\tdf = hwmon->df;\n"
                "\tif (!df)\n"
                "\t\treturn -ENODEV;\n"
                "\tnode = df->data;\n",
                "\tdf = READ_ONCE(hwmon->df);\n"
                "\tif (!df)\n"
                "\t\treturn -ENODEV;\n"
                "\tnode = READ_ONCE(df->data);\n",
            ),
            (
                "\tunsigned long resume_ab = *node->dev_ab;\n",
                "\tunsigned long resume_ab = node->dev_ab ? *node->dev_ab : 0;\n",
            ),
            (
                "\tif (!node->mon_started) {\n"
                "\t\t*freq = node->resume_freq;\n"
                "\t\t*node->dev_ab = node->resume_ab;\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (!node->mon_started) {\n"
                "\t\t*freq = node->resume_freq;\n"
                "\t\tif (node->dev_ab)\n"
                "\t\t\t*node->dev_ab = node->resume_ab;\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\tret = kstrtoint(buf, 10, &val);\n",
                "\tret = kstrtouint(buf, 10, &val);\n",
            ),
            (
                "\tcase DEVFREQ_GOV_INTERVAL:\n"
                "\t\tnode = df->data;\n"
                "\t\tsample_ms = *(unsigned int *)data;\n"
                "\t\tif (sample_ms < node->sample_ms) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\n"
                "\t\tsample_ms = max(MIN_MS, sample_ms);\n"
                "\t\tsample_ms = min(MAX_MS, sample_ms);\n"
                "\t\t/*\n"
                "\t\t * Suspend/resume the HW monitor around the interval update\n"
                "\t\t * to prevent the HW monitor IRQ from trying to change\n"
                "\t\t * stop/start the delayed workqueue while the interval update\n"
                "\t\t * is happening.\n"
                "\t\t */\n"
                "\t\thw = node->hw;\n"
                "\t\thw->suspend_hwmon(hw);\n"
                "\t\tdevfreq_interval_update(df, &sample_ms);\n"
                "\t\tret = hw->resume_hwmon(hw);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(df->dev.parent,\n"
                "\t\t\t\t\"Unable to resume HW monitor (%d)\\n\", ret);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tbreak;\n",
                "\tcase DEVFREQ_GOV_INTERVAL:\n"
                "\t\tnode = df->data;\n"
                "\t\tif (!data || !node || !node->hw) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tsample_ms = *(unsigned int *)data;\n"
                "\t\tif (sample_ms < node->sample_ms) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\n"
                "\t\tsample_ms = max(MIN_MS, sample_ms);\n"
                "\t\tsample_ms = min(MAX_MS, sample_ms);\n"
                "\t\t/*\n"
                "\t\t * Suspend/resume the HW monitor around the interval update\n"
                "\t\t * to prevent the HW monitor IRQ from trying to change\n"
                "\t\t * stop/start the delayed workqueue while the interval update\n"
                "\t\t * is happening.\n"
                "\t\t */\n"
                "\t\thw = node->hw;\n"
                "\t\tif (hw->suspend_hwmon)\n"
                "\t\t\thw->suspend_hwmon(hw);\n"
                "\t\tdevfreq_interval_update(df, &sample_ms);\n"
                "\t\tif (hw->resume_hwmon) {\n"
                "\t\t\tret = hw->resume_hwmon(hw);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tdev_err(df->dev.parent,\n"
                "\t\t\t\t\t\"Unable to resume HW monitor (%d)\\n\", ret);\n"
                "\t\t\t\tgoto out;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tbreak;\n",
            ),
            (
                "\tif (!ret)\n"
                "\t\tdev_dbg(dev, \"BW HWmon governor registered.\\n\");\n"
                "\telse\n"
                "\t\tdev_err(dev, \"BW HWmon governor registration failed!\\n\");\n",
                "\tif (!ret) {\n"
                "\t\tdev_dbg(dev, \"BW HWmon governor registered.\\n\");\n"
                "\t} else {\n"
                "\t\tmutex_lock(&list_lock);\n"
                "\t\tlist_del(&node->list);\n"
                "\t\tmutex_unlock(&list_lock);\n"
                "\t\tdev_err(dev, \"BW HWmon governor registration failed!\\n\");\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/devfreq/governor_cpufreq.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/governor_cpufreq.c",
        "/* COS17_R12_W4_GOV_CPUFREQ_FIX */",
        "governor_cpufreq.c sparse CPU OOB, gov_start sysfs/rollback, interpolate bounds, kstrtouint",
        [
            (
                "\tstruct devfreq *df = READ_ONCE(node->df); /* COS17_R2_DEVFREQ_CPUFREQ_FIX */\n"
                "\n"
                "\tif (!df)\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&df->lock);\n"
                "\tnode->drop = true;\n"
                "\tupdate_devfreq(df);\n"
                "\tmutex_unlock(&df->lock);\n",
                "\tstruct devfreq *df = READ_ONCE(node->df); /* COS17_R2_DEVFREQ_CPUFREQ_FIX */\n"
                "\n"
                "\tif (!df)\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&df->lock);\n"
                "\tif (READ_ONCE(node->df) == df) {\n"
                "\t\tnode->drop = true;\n"
                "\t\tupdate_devfreq(df);\n"
                "\t}\n"
                "\tmutex_unlock(&df->lock);\n",
            ),
            (
                "\tstruct devfreq_node *n = df->data;\t\t\t\t\\\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%u\\n\", n->name);\t\t\\\n",
                "\tstruct devfreq_node *n = df->data; /* COS17_R12_W4_GOV_CPUFREQ_FIX */ \\\n"
                "\tif (!n)\t\t\t\t\t\t\t\t\\\n"
                "\t\treturn -ENODEV;\t\t\t\t\t\t\\\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%u\\n\", n->name);\t\t\\\n",
            ),
            (
                "\tret = kstrtoint(buf, 10, &val);\t\t\t\t\t\\\n"
                "\tif (ret)\t\t\t\t\t\t\t\\\n"
                "\t\treturn ret;\t\t\t\t\t\t\\\n"
                "\tval = max(val, _min);\t\t\t\t\t\t\\\n"
                "\tval = min(val, _max);\t\t\t\t\t\t\\\n"
                "\tn->name = val;\t\t\t\t\t\t\t\\\n",
                "\tif (!n)\t\t\t\t\t\t\t\t\\\n"
                "\t\treturn -ENODEV;\t\t\t\t\t\t\\\n"
                "\tret = kstrtouint(buf, 10, &val);\t\t\t\t\\\n"
                "\tif (ret)\t\t\t\t\t\t\t\\\n"
                "\t\treturn ret;\t\t\t\t\t\t\\\n"
                "\tval = max(val, _min);\t\t\t\t\t\t\\\n"
                "\tval = min(val, _max);\t\t\t\t\t\t\\\n"
                "\tn->name = val;\t\t\t\t\t\t\t\\\n",
            ),
            (
                "\ts = state[freq->policy->cpu];\n",
                "\tif (!freq || !freq->policy || freq->policy->cpu >= NR_CPUS)\n"
                "\t\tgoto out;\n"
                "\ts = state[freq->policy->cpu];\n",
            ),
            (
                "\tif (cpufreq_cnt > 1)\n"
                "\t\tgoto out;\n",
                "\tif (cpufreq_cnt <= 0)\n"
                "\t\tgoto unlock;\n"
                "\tif (cpufreq_cnt > 1)\n"
                "\t\tgoto out;\n",
            ),
            (
                "out:\n"
                "\tcpufreq_cnt--;\n"
                "\tmutex_unlock(&cpufreq_reg_lock);\n",
                "out:\n"
                "\tcpufreq_cnt--;\n"
                "unlock:\n"
                "\tmutex_unlock(&cpufreq_reg_lock);\n",
            ),
            (
                "static unsigned int interpolate_freq(struct devfreq *df, unsigned int cpu)\n"
                "{\n"
                "\tunsigned long *freq_table = df->profile->freq_table;\n"
                "\tunsigned int cpu_min = state[cpu]->min_freq;\n"
                "\tunsigned int cpu_max = state[cpu]->max_freq;\n"
                "\tunsigned int cpu_freq = state[cpu]->freq;\n"
                "\tunsigned int dev_min, dev_max, cpu_percent;\n"
                "\n"
                "\tif (freq_table) {\n"
                "\t\tdev_min = freq_table[0];\n"
                "\t\tdev_max = freq_table[df->profile->max_state - 1];\n"
                "\t} else {\n"
                "\t\tif (df->max_freq <= df->min_freq)\n"
                "\t\t\treturn 0;\n"
                "\t\tdev_min = df->min_freq;\n"
                "\t\tdev_max = df->max_freq;\n"
                "\t}\n"
                "\n"
                "\tif (cpu_max <= cpu_min)\n"
                "\t\treturn dev_min;\n"
                "\tcpu_percent = ((cpu_freq - cpu_min) * 100) / (cpu_max - cpu_min);\n"
                "\treturn dev_min + mult_frac(dev_max - dev_min, cpu_percent, 100);\n"
                "}\n"
                "\n"
                "static unsigned int cpu_to_dev_freq(struct devfreq *df, unsigned int cpu)\n"
                "{\n"
                "\tstruct freq_map *map = NULL;\n"
                "\tunsigned int cpu_khz = 0, freq;\n"
                "\tstruct devfreq_node *n = df->data;\n"
                "\n"
                "\tif (!state[cpu] || !state[cpu]->on || state[cpu]->first_cpu != cpu) {\n"
                "\t\tfreq = 0;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (n->common_map)\n"
                "\t\tmap = n->common_map;\n"
                "\telse if (n->map)\n"
                "\t\tmap = n->map[cpu];\n"
                "\n"
                "\tcpu_khz = state[cpu]->freq;\n",
                "static unsigned int interpolate_freq(struct devfreq *df,\n"
                "\t\t\t\t     struct cpu_state *s)\n"
                "{\n"
                "\tunsigned long *freq_table = df->profile ? df->profile->freq_table : NULL;\n"
                "\tunsigned int cpu_min = s->min_freq;\n"
                "\tunsigned int cpu_max = s->max_freq;\n"
                "\tunsigned int cpu_freq = s->freq;\n"
                "\tunsigned int dev_min, dev_max, cpu_percent;\n"
                "\n"
                "\tif (freq_table && df->profile->max_state > 0) {\n"
                "\t\tdev_min = min(freq_table[0],\n"
                "\t\t\t      freq_table[df->profile->max_state - 1]);\n"
                "\t\tdev_max = max(freq_table[0],\n"
                "\t\t\t      freq_table[df->profile->max_state - 1]);\n"
                "\t} else {\n"
                "\t\tif (df->max_freq <= df->min_freq)\n"
                "\t\t\treturn 0;\n"
                "\t\tdev_min = df->min_freq;\n"
                "\t\tdev_max = df->max_freq;\n"
                "\t}\n"
                "\n"
                "\tif (cpu_max <= cpu_min)\n"
                "\t\treturn dev_min;\n"
                "\tif (cpu_freq < cpu_min)\n"
                "\t\tcpu_freq = cpu_min;\n"
                "\tif (cpu_freq > cpu_max)\n"
                "\t\tcpu_freq = cpu_max;\n"
                "\tcpu_percent = ((cpu_freq - cpu_min) * 100) / (cpu_max - cpu_min);\n"
                "\treturn dev_min + mult_frac(dev_max - dev_min, cpu_percent, 100);\n"
                "}\n"
                "\n"
                "static unsigned int cpu_to_dev_freq(struct devfreq *df, unsigned int cpu)\n"
                "{\n"
                "\tstruct freq_map *map = NULL;\n"
                "\tstruct cpu_state *s;\n"
                "\tunsigned int cpu_khz = 0, freq;\n"
                "\tstruct devfreq_node *n = df->data;\n"
                "\n"
                "\tif (cpu >= NR_CPUS) {\n"
                "\t\tfreq = 0;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\ts = READ_ONCE(state[cpu]);\n"
                "\tif (!s || !s->on || s->first_cpu != cpu) {\n"
                "\t\tfreq = 0;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (n->common_map)\n"
                "\t\tmap = n->common_map;\n"
                "\telse if (n->map)\n"
                "\t\tmap = n->map[cpu];\n"
                "\n"
                "\tcpu_khz = s->freq;\n",
            ),
            (
                "\t\tfreq = interpolate_freq(df, cpu);\n",
                "\t\tfreq = interpolate_freq(df, s);\n",
            ),
            (
                "\tmutex_lock(&state_lock);\n"
                "\tif (n->common_map) {\n",
                "\tif (!n)\n"
                "\t\treturn -ENODEV;\n"
                "\tmutex_lock(&state_lock);\n"
                "\tif (n->common_map) {\n",
            ),
            (
                "\tret = sysfs_create_group(&devfreq->dev.kobj, &dev_attr_group);\n"
                "\tif (ret) {\n"
                "\t\tunregister_cpufreq();\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&state_lock);\n"
                "\n"
                "\tnode = find_devfreq_node(devfreq->dev.parent);\n"
                "\tif (node == NULL) {\n"
                "\t\tnode = kzalloc(sizeof(struct devfreq_node), GFP_KERNEL);\n"
                "\t\tif (!node) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto alloc_fail;\n"
                "\t\t}\n"
                "\t\talloc = true;\n"
                "\t\tnode->dev = devfreq->dev.parent;\n"
                "\t\tlist_add_tail(&node->list, &devfreq_list);\n"
                "\t}\n"
                "\n"
                "\tINIT_DELAYED_WORK(&node->dwork, do_timeout);\n"
                "\n"
                "\tnode->df = devfreq;\n"
                "\tnode->orig_data = devfreq->data;\n"
                "\tdevfreq->data = node;\n"
                "\n"
                "\tret = update_node(node);\n"
                "\tif (ret)\n"
                "\t\tgoto update_fail;\n"
                "\n"
                "\tmutex_unlock(&state_lock);\n"
                "\treturn 0;\n"
                "\n"
                "update_fail:\n"
                "\tdevfreq->data = node->orig_data;\n"
                "\tif (alloc) {\n"
                "\t\tlist_del(&node->list);\n"
                "\t\tkfree(node);\n"
                "\t}\n"
                "alloc_fail:\n"
                "\tmutex_unlock(&state_lock);\n"
                "\tsysfs_remove_group(&devfreq->dev.kobj, &dev_attr_group);\n"
                "\tunregister_cpufreq();\n"
                "\treturn ret;\n",
                "\tmutex_lock(&state_lock);\n"
                "\n"
                "\tnode = find_devfreq_node(devfreq->dev.parent);\n"
                "\tif (node == NULL) {\n"
                "\t\tnode = kzalloc(sizeof(struct devfreq_node), GFP_KERNEL);\n"
                "\t\tif (!node) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto alloc_fail;\n"
                "\t\t}\n"
                "\t\talloc = true;\n"
                "\t\tnode->dev = devfreq->dev.parent;\n"
                "\t\tINIT_DELAYED_WORK(&node->dwork, do_timeout);\n"
                "\t\tlist_add_tail(&node->list, &devfreq_list);\n"
                "\t}\n"
                "\n"
                "\tnode->df = devfreq;\n"
                "\tnode->orig_data = devfreq->data;\n"
                "\tdevfreq->data = node;\n"
                "\n"
                "\tret = update_node(node);\n"
                "\tif (ret)\n"
                "\t\tgoto update_fail;\n"
                "\n"
                "\tmutex_unlock(&state_lock);\n"
                "\n"
                "\tret = sysfs_create_group(&devfreq->dev.kobj, &dev_attr_group);\n"
                "\tif (ret) {\n"
                "\t\tmutex_lock(&state_lock);\n"
                "\t\tWRITE_ONCE(node->df, NULL);\n"
                "\t\tif (alloc)\n"
                "\t\t\tlist_del(&node->list);\n"
                "\t\tmutex_unlock(&state_lock);\n"
                "\t\tcancel_delayed_work_sync(&node->dwork);\n"
                "\t\tdevfreq->data = node->orig_data;\n"
                "\t\tif (alloc)\n"
                "\t\t\tkfree(node);\n"
                "\t\tunregister_cpufreq();\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\treturn 0;\n"
                "\n"
                "update_fail:\n"
                "\tWRITE_ONCE(node->df, NULL);\n"
                "\tdevfreq->data = node->orig_data;\n"
                "\tif (alloc) {\n"
                "\t\tlist_del(&node->list);\n"
                "\t\tkfree(node);\n"
                "\t}\n"
                "alloc_fail:\n"
                "\tmutex_unlock(&state_lock);\n"
                "\tunregister_cpufreq();\n"
                "\treturn ret;\n",
            ),
            (
                "\tif (len % NUM_COLS || len == 0)\n"
                "\t\treturn NULL;\n"
                "\tnf = len / NUM_COLS;\n"
                "\n"
                "\ttbl = kzalloc((nf + 1) * sizeof(*tbl), GFP_KERNEL);\n"
                "\tif (!tbl)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tfor (i = 0, j = 0; i < nf; i++, j += 2) {\n"
                "\t\tof_property_read_u32_index(of_node, prop_name, j, &data);\n"
                "\t\ttbl[i].cpu_khz = data;\n"
                "\n"
                "\t\tof_property_read_u32_index(of_node, prop_name, j + 1, &data);\n"
                "\t\ttbl[i].target_freq = data;\n"
                "\t}\n",
                "\tif (len < 0 || len % NUM_COLS || len == 0)\n"
                "\t\treturn NULL;\n"
                "\tnf = len / NUM_COLS;\n"
                "\n"
                "\ttbl = kzalloc((nf + 1) * sizeof(*tbl), GFP_KERNEL);\n"
                "\tif (!tbl)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tfor (i = 0, j = 0; i < nf; i++, j += 2) {\n"
                "\t\tif (of_property_read_u32_index(of_node, prop_name, j, &data)) {\n"
                "\t\t\tkfree(tbl);\n"
                "\t\t\treturn NULL;\n"
                "\t\t}\n"
                "\t\ttbl[i].cpu_khz = data;\n"
                "\n"
                "\t\tif (of_property_read_u32_index(of_node, prop_name, j + 1, &data)) {\n"
                "\t\t\tkfree(tbl);\n"
                "\t\t\treturn NULL;\n"
                "\t\t}\n"
                "\t\ttbl[i].target_freq = data;\n"
                "\t}\n",
            ),
            (
                "\tstatic char prop_name[] = PROP_TABLE \"-999999\";\n"
                "\tint cpu, ret, cnt = 0, prop_sz = ARRAY_SIZE(prop_name);\n",
                "\tchar prop_name[sizeof(PROP_TABLE) + 12];\n"
                "\tint cpu, ret, cnt = 0, prop_sz = ARRAY_SIZE(prop_name);\n",
            ),
            (
                "\t\ttbl_list = kcalloc(num_possible_cpus(), sizeof(*tbl_list), GFP_KERNEL);\n",
                "\t\ttbl_list = kcalloc(nr_cpu_ids, sizeof(*tbl_list), GFP_KERNEL);\n",
            ),
            (
                "\tmutex_lock(&state_lock);\n"
                "\tnode->of_node = target_of_node;\n"
                "\tnode->map = tbl_list;\n"
                "\tnode->common_map = common_tbl;\n"
                "\tlist_add_tail(&node->list, &devfreq_list);\n"
                "\tmutex_unlock(&state_lock);\n",
                "\tINIT_DELAYED_WORK(&node->dwork, do_timeout);\n"
                "\tmutex_lock(&state_lock);\n"
                "\tnode->of_node = target_of_node;\n"
                "\tnode->map = tbl_list;\n"
                "\tnode->common_map = common_tbl;\n"
                "\tlist_add_tail(&node->list, &devfreq_list);\n"
                "\tmutex_unlock(&state_lock);\n",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/devfreq/governor_memlat.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/governor_memlat.c",
        "/* COS17_R12_W4_GOV_MEMLAT_FIX */",
        "governor_memlat.c core_to_dev_freq underflow, 64-bit ratio, register rollback, NULL guards",
        [
            (
                "\tstruct core_dev_map *map = n->hw->freq_map;\n"
                "\tunsigned int cnt = 0;\n"
                "\n"
                "\tcnt += scnprintf(buf, PAGE_SIZE, \"Core freq (MHz)\\tDevice BW\\n\");\n",
                "\tstruct core_dev_map *map = n->hw->freq_map; /* COS17_R12_W4_GOV_MEMLAT_FIX */\n"
                "\tunsigned int cnt = 0;\n"
                "\n"
                "\tif (!map)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tcnt += scnprintf(buf, PAGE_SIZE, \"Core freq (MHz)\\tDevice BW\\n\");\n",
            ),
            (
                "\tif (!map->core_mhz)\n"
                "\t\tmap--;\n"
                "\tfreq = map->target_freq;\n",
                "\tif (!map->core_mhz && map != hw->freq_map)\n"
                "\t\tmap--;\n"
                "\tfreq = map->target_freq;\n",
            ),
            (
                "\tunsigned long max_freq = 0;\n"
                "\tunsigned int ratio;\n",
                "\tunsigned long max_freq = 0, ratio_ul;\n"
                "\tunsigned int ratio;\n",
            ),
            (
                "\thw->get_cnt(hw);\n"
                "\n"
                "\tfor (i = 0; i < hw->num_cores; i++) {\n"
                "\t\tratio = hw->core_stats[i].inst_count;\n"
                "\n"
                "\t\tif (hw->core_stats[i].mem_count)\n"
                "\t\t\tratio /= hw->core_stats[i].mem_count;\n",
                "\tif (!hw || !hw->get_cnt || !hw->core_stats || !hw->num_cores)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\thw->get_cnt(hw);\n"
                "\n"
                "\tfor (i = 0; i < hw->num_cores; i++) {\n"
                "\t\tratio_ul = hw->core_stats[i].inst_count;\n"
                "\n"
                "\t\tif (hw->core_stats[i].mem_count)\n"
                "\t\t\tratio_ul /= hw->core_stats[i].mem_count;\n"
                "\t\tratio = (unsigned int)min_t(unsigned long, ratio_ul, UINT_MAX);\n",
            ),
            (
                "\tcase DEVFREQ_GOV_INTERVAL:\n"
                "\t\tnode = df->data;\n"
                "\t\thw = node->hw;\n"
                "\t\tsample_ms = *(unsigned int *)data;\n",
                "\tcase DEVFREQ_GOV_INTERVAL:\n"
                "\t\tnode = df->data;\n"
                "\t\tif (!data || !node || !node->hw)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\thw = node->hw;\n"
                "\t\tsample_ms = *(unsigned int *)data;\n",
            ),
            (
                "\tif (len % NUM_COLS || len == 0)\n"
                "\t\treturn NULL;\n",
                "\tif (len < 0 || len % NUM_COLS || len == 0)\n"
                "\t\treturn NULL;\n",
            ),
            (
                "\tphandle_node = of_parse_phandle(of_node, \"qcom,core-dev-table\", 0);\n",
                "\tif (!of_node)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tphandle_node = of_parse_phandle(of_node, \"qcom,core-dev-table\", 0);\n",
            ),
            (
                "\tif (!compute_use_cnt)\n"
                "\t\tret = devfreq_add_governor(&devfreq_gov_compute);\n"
                "\tif (!ret)\n"
                "\t\tcompute_use_cnt++;\n"
                "\tmutex_unlock(&state_lock);\n"
                "\n"
                "out:\n"
                "\tif (!ret)\n"
                "\t\tdev_dbg(dev, \"Compute governor registered.\\n\");\n"
                "\telse\n"
                "\t\tdev_err(dev, \"Compute governor registration failed!\\n\");\n",
                "\tif (!compute_use_cnt)\n"
                "\t\tret = devfreq_add_governor(&devfreq_gov_compute);\n"
                "\tif (!ret)\n"
                "\t\tcompute_use_cnt++;\n"
                "\tmutex_unlock(&state_lock);\n"
                "\n"
                "\tif (ret) {\n"
                "\t\tmutex_lock(&list_lock);\n"
                "\t\tlist_del(&node->list);\n"
                "\t\tmutex_unlock(&list_lock);\n"
                "\t}\n"
                "\n"
                "out:\n"
                "\tif (!ret)\n"
                "\t\tdev_dbg(dev, \"Compute governor registered.\\n\");\n"
                "\telse\n"
                "\t\tdev_err(dev, \"Compute governor registration failed!\\n\");\n",
            ),
            (
                "\tif (!memlat_use_cnt)\n"
                "\t\tret = devfreq_add_governor(&devfreq_gov_memlat);\n"
                "\tif (!ret)\n"
                "\t\tmemlat_use_cnt++;\n"
                "\tmutex_unlock(&state_lock);\n"
                "\n"
                "out:\n"
                "\tif (!ret)\n"
                "\t\tdev_dbg(dev, \"Memory Latency governor registered.\\n\");\n"
                "\telse\n"
                "\t\tdev_err(dev, \"Memory Latency governor registration failed!\\n\");\n",
                "\tif (!memlat_use_cnt)\n"
                "\t\tret = devfreq_add_governor(&devfreq_gov_memlat);\n"
                "\tif (!ret)\n"
                "\t\tmemlat_use_cnt++;\n"
                "\tmutex_unlock(&state_lock);\n"
                "\n"
                "\tif (ret) {\n"
                "\t\tmutex_lock(&list_lock);\n"
                "\t\tlist_del(&node->list);\n"
                "\t\tmutex_unlock(&list_lock);\n"
                "\t}\n"
                "\n"
                "out:\n"
                "\tif (!ret)\n"
                "\t\tdev_dbg(dev, \"Memory Latency governor registered.\\n\");\n"
                "\telse\n"
                "\t\tdev_err(dev, \"Memory Latency governor registration failed!\\n\");\n",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/devfreq/governor_passive.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/governor_passive.c",
        "/* COS17_R12_W4_GOV_PASSIVE_FIX */",
        "governor_passive.c NULL checks for p_data/parent/profile/target and clear this on stop",
        [
            (
                "\tstruct devfreq_passive_data *p_data\n"
                "\t\t\t= (struct devfreq_passive_data *)devfreq->data;\n"
                "\tstruct devfreq *parent_devfreq = (struct devfreq *)p_data->parent;\n"
                "\tunsigned long child_freq = ULONG_MAX;\n"
                "\tstruct dev_pm_opp *opp;\n"
                "\tint i, count, ret = 0;\n",
                "\tstruct devfreq_passive_data *p_data = devfreq->data; /* COS17_R12_W4_GOV_PASSIVE_FIX */\n"
                "\tstruct devfreq *parent_devfreq;\n"
                "\tunsigned long child_freq = ULONG_MAX;\n"
                "\tstruct dev_pm_opp *opp;\n"
                "\tint i, count, ret = 0;\n"
                "\n"
                "\tif (!p_data)\n"
                "\t\treturn -EINVAL;\n"
                "\tparent_devfreq = (struct devfreq *)p_data->parent;\n",
            ),
            (
                "\tif (!devfreq->profile || !devfreq->profile->freq_table\n"
                "\t\t|| devfreq->profile->max_state <= 0)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!parent_devfreq || !parent_devfreq->profile ||\n"
                "\t    !parent_devfreq->profile->freq_table)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!devfreq->profile || !devfreq->profile->freq_table\n"
                "\t\t|| devfreq->profile->max_state <= 0)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (!devfreq->governor)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!devfreq->governor || !devfreq->profile ||\n"
                "\t    !devfreq->profile->target)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tstruct devfreq_freqs *freqs = (struct devfreq_freqs *)ptr;\n"
                "\tunsigned long freq = freqs->new;\n",
                "\tstruct devfreq_freqs *freqs = (struct devfreq_freqs *)ptr;\n"
                "\tunsigned long freq;\n"
                "\n"
                "\tif (!devfreq || !parent || !freqs)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tfreq = freqs->new;\n",
            ),
            (
                "\tstruct devfreq_passive_data *p_data\n"
                "\t\t\t= (struct devfreq_passive_data *)devfreq->data;\n"
                "\tstruct devfreq *parent = (struct devfreq *)p_data->parent;\n"
                "\tstruct notifier_block *nb = &p_data->nb;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!parent)\n"
                "\t\treturn -EPROBE_DEFER;\n",
                "\tstruct devfreq_passive_data *p_data = devfreq->data;\n"
                "\tstruct devfreq *parent;\n"
                "\tstruct notifier_block *nb;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!p_data)\n"
                "\t\treturn -EINVAL;\n"
                "\tparent = (struct devfreq *)p_data->parent;\n"
                "\tnb = &p_data->nb;\n"
                "\n"
                "\tif (!parent)\n"
                "\t\treturn -EPROBE_DEFER;\n",
            ),
            (
                "\tcase DEVFREQ_GOV_STOP:\n"
                "\t\tWARN_ON(devfreq_unregister_notifier(parent, nb,\n"
                "\t\t\t\t\tDEVFREQ_TRANSITION_NOTIFIER));\n"
                "\t\tbreak;\n",
                "\tcase DEVFREQ_GOV_STOP:\n"
                "\t\tWARN_ON(devfreq_unregister_notifier(parent, nb,\n"
                "\t\t\t\t\tDEVFREQ_TRANSITION_NOTIFIER));\n"
                "\t\tp_data->this = NULL;\n"
                "\t\tbreak;\n",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/devfreq/governor_simpleondemand.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/governor_simpleondemand.c",
        "/* COS17_R12_W4_GOV_SIMPLEONDEMAND_FIX */",
        "governor_simpleondemand.c post-shift zero guard, busy overflow guard, div64_ul",
        [
            (
                "\t/* Prevent overflow */\n"
                "\tif (stat->busy_time >= (1 << 24) || stat->total_time >= (1 << 24)) {\n"
                "\t\tstat->busy_time >>= 7;\n"
                "\t\tstat->total_time >>= 7;\n"
                "\t}\n",
                "\t/* Prevent overflow */ /* COS17_R12_W4_GOV_SIMPLEONDEMAND_FIX */\n"
                "\tif (stat->busy_time >= stat->total_time) {\n"
                "\t\t*freq = DEVFREQ_MAX_FREQ;\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (stat->busy_time >= (1UL << 24) || stat->total_time >= (1UL << 24)) {\n"
                "\t\tstat->busy_time >>= 7;\n"
                "\t\tstat->total_time >>= 7;\n"
                "\t\tif (stat->total_time == 0) {\n"
                "\t\t\t*freq = DEVFREQ_MAX_FREQ;\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tb = div_u64(a, stat->total_time);\n",
                "\tb = div64_ul(a, stat->total_time);\n",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/devfreq/governor_userspace.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/devfreq/governor_userspace.c",
        "/* COS17_R12_W4_GOV_USERSPACE_FIX */",
        "governor_userspace.c kstrtoul check, NULL data guards, scnprintf, init leak fix",
        [
            (
                "\tif (data->valid)\n"
                "\t\t*freq = data->user_frequency;\n"
                "\telse\n"
                "\t\t*freq = df->previous_freq; /* No user freq specified yet */\n",
                "\tif (!data) /* COS17_R12_W4_GOV_USERSPACE_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (data->valid)\n"
                "\t\t*freq = data->user_frequency;\n"
                "\telse\n"
                "\t\t*freq = df->previous_freq; /* No user freq specified yet */\n",
            ),
            (
                "\tmutex_lock(&devfreq->lock);\n"
                "\tdata = devfreq->data;\n"
                "\n"
                "\tsscanf(buf, \"%lu\", &wanted);\n"
                "\tdata->user_frequency = wanted;\n"
                "\tdata->valid = true;\n"
                "\terr = update_devfreq(devfreq);\n"
                "\tif (err == 0)\n"
                "\t\terr = count;\n"
                "\tmutex_unlock(&devfreq->lock);\n",
                "\terr = kstrtoul(buf, 0, &wanted);\n"
                "\tif (err)\n"
                "\t\treturn err;\n"
                "\n"
                "\tmutex_lock(&devfreq->lock);\n"
                "\tdata = devfreq->data;\n"
                "\tif (!data) {\n"
                "\t\tmutex_unlock(&devfreq->lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdata->user_frequency = wanted;\n"
                "\tdata->valid = true;\n"
                "\terr = update_devfreq(devfreq);\n"
                "\tif (err == 0)\n"
                "\t\terr = count;\n"
                "\tmutex_unlock(&devfreq->lock);\n",
            ),
            (
                "\tmutex_lock(&devfreq->lock);\n"
                "\tdata = devfreq->data;\n"
                "\n"
                "\tif (data->valid)\n"
                "\t\terr = sprintf(buf, \"%lu\\n\", data->user_frequency);\n"
                "\telse\n"
                "\t\terr = sprintf(buf, \"undefined\\n\");\n"
                "\tmutex_unlock(&devfreq->lock);\n",
                "\tmutex_lock(&devfreq->lock);\n"
                "\tdata = devfreq->data;\n"
                "\tif (!data) {\n"
                "\t\tmutex_unlock(&devfreq->lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (data->valid)\n"
                "\t\terr = scnprintf(buf, PAGE_SIZE, \"%lu\\n\", data->user_frequency);\n"
                "\telse\n"
                "\t\terr = scnprintf(buf, PAGE_SIZE, \"undefined\\n\");\n"
                "\tmutex_unlock(&devfreq->lock);\n",
            ),
            (
                "\terr = sysfs_create_group(&devfreq->dev.kobj, &dev_attr_group);\n"
                "out:\n"
                "\treturn err;\n",
                "\terr = sysfs_create_group(&devfreq->dev.kobj, &dev_attr_group);\n"
                "\tif (err) {\n"
                "\t\tdevfreq->data = NULL;\n"
                "\t\tkfree(data);\n"
                "\t}\n"
                "out:\n"
                "\treturn err;\n",
            ),
        ],
    )

    # =========================================================================
    # 14. drivers/interconnect/core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/interconnect/core.c",
        "/* COS17_R12_W4_ICC_CORE_FIX */",
        "interconnect/core.c path_free_nolock UAF fix, path_find cycle/visited/provider fixes, debugfs IS_ERR_OR_NULL",
        [
            (
                "static struct icc_path *path_init(struct device *dev, struct icc_node *dst,\n"
                "\t\t\t\t  ssize_t num_nodes)\n",
                "static void path_free_nolock(struct icc_path *path) /* COS17_R12_W4_ICC_CORE_FIX */\n"
                "{\n"
                "\tstruct icc_node *node;\n"
                "\tsize_t i;\n"
                "\n"
                "\tfor (i = 0; i < path->num_nodes; i++) {\n"
                "\t\tnode = path->reqs[i].node;\n"
                "\t\thlist_del(&path->reqs[i].req_node);\n"
                "\t\tif (node && node->provider && !WARN_ON(!node->provider->users))\n"
                "\t\t\tnode->provider->users--;\n"
                "\t}\n"
                "\tkfree(path);\n"
                "}\n"
                "\n"
                "static struct icc_path *path_init(struct device *dev, struct icc_node *dst,\n"
                "\t\t\t\t  ssize_t num_nodes)\n",
            ),
            (
                "\tlist_add(&src->search_list, &traverse_list);\n"
                "\tsrc->reverse = NULL;\n",
                "\tsrc->is_traversed = true;\n"
                "\tlist_add(&src->search_list, &traverse_list);\n"
                "\tsrc->reverse = NULL;\n",
            ),
            (
                "\t\t\t\tif (!tmp) {\n"
                "\t\t\t\t\tpath = ERR_PTR(-ENOENT);\n"
                "\t\t\t\t\tgoto out;\n"
                "\t\t\t\t}\n",
                "\t\t\t\tif (!tmp) {\n"
                "\t\t\t\t\tlist_splice_init(&edge_list, &visited_list);\n"
                "\t\t\t\t\tlist_splice_init(&traverse_list, &visited_list);\n"
                "\t\t\t\t\tpath = ERR_PTR(-ENOENT);\n"
                "\t\t\t\t\tgoto out;\n"
                "\t\t\t\t}\n",
            ),
            (
                "\tif (found)\n"
                "\t\tpath = path_init(dev, dst, depth);\n",
                "\tif (found) {\n"
                "\t\tfor (n = dst; n; n = n->reverse) {\n"
                "\t\t\tif (!n->provider)\n"
                "\t\t\t\treturn ERR_PTR(-EPROBE_DEFER);\n"
                "\t\t}\n"
                "\t\tpath = path_init(dev, dst, depth);\n"
                "\t}\n",
            ),
            (
                "\t\tif (provider->dev->of_node == spec->np)\n",
                "\t\tif (provider->dev && provider->dev->of_node == spec->np)\n",
            ),
            (
                "\tif (!path->name) {\n"
                "\t\tkfree(path);\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}\n",
                "\tif (!path->name) {\n"
                "\t\tmutex_lock(&icc_lock);\n"
                "\t\tpath_free_nolock(path);\n"
                "\t\tmutex_unlock(&icc_lock);\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}\n",
            ),
            (
                "void icc_set_tag(struct icc_path *path, u32 tag)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tif (!path)\n"
                "\t\treturn;\n",
                "void icc_set_tag(struct icc_path *path, u32 tag)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tif (!path || WARN_ON(IS_ERR(path)))\n"
                "\t\treturn;\n",
            ),
            (
                "\tif (!path || !path->num_nodes)\n"
                "\t\treturn 0;\n",
                "\tif (WARN_ON(IS_ERR(path)))\n"
                "\t\treturn PTR_ERR(path);\n"
                "\tif (!path || !path->num_nodes)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tif (!path->name) {\n"
                "\t\tkfree(path);\n"
                "\t\tpath = ERR_PTR(-ENOMEM);\n"
                "\t}\n",
                "\tif (!path->name) {\n"
                "\t\tpath_free_nolock(path);\n"
                "\t\tpath = ERR_PTR(-ENOMEM);\n"
                "\t}\n",
            ),
            (
                "\tif (!node->provider)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!node || !node->provider)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tsrc->links[slot] = src->links[--src->num_links];\n"
                "\n"
                "\tnew = krealloc(src->links, src->num_links * sizeof(*src->links),\n"
                "\t\t       GFP_KERNEL);\n"
                "\tif (new)\n"
                "\t\tsrc->links = new;\n"
                "\telse\n"
                "\t\tret = -ENOMEM;\n",
                "\tsrc->links[slot] = src->links[--src->num_links];\n"
                "\n"
                "\tif (!src->num_links) {\n"
                "\t\tkfree(src->links);\n"
                "\t\tsrc->links = NULL;\n"
                "\t} else {\n"
                "\t\tnew = krealloc(src->links, src->num_links * sizeof(*src->links),\n"
                "\t\t\t       GFP_KERNEL);\n"
                "\t\tif (new)\n"
                "\t\t\tsrc->links = new;\n"
                "\t}\n",
            ),
            (
                "\ticc_debugfs_dir = debugfs_create_dir(\"interconnect\", NULL);\n"
                "\tdebugfs_create_file(\"interconnect_summary\", 0444,\n"
                "\t\t\t    icc_debugfs_dir, NULL, &icc_summary_fops);\n"
                "\tdebugfs_create_file(\"interconnect_graph\", 0444,\n"
                "\t\t\t    icc_debugfs_dir, NULL, &icc_graph_fops);\n",
                "\ticc_debugfs_dir = debugfs_create_dir(\"interconnect\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(icc_debugfs_dir)) {\n"
                "\t\ticc_debugfs_dir = NULL;\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tdebugfs_create_file(\"interconnect_summary\", 0444,\n"
                "\t\t\t    icc_debugfs_dir, NULL, &icc_summary_fops);\n"
                "\tdebugfs_create_file(\"interconnect_graph\", 0444,\n"
                "\t\t\t    icc_debugfs_dir, NULL, &icc_graph_fops);\n",
            ),
        ],
    )

    # =========================================================================
    # 15. drivers/interconnect/qcom/bcm-voter.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/interconnect/qcom/bcm-voter.c",
        "/* COS17_R12_W4_BCM_VOTER_FIX */",
        "bcm-voter.c bcm_div zero guard, tcs_list_gen bounds, bcm_voters mutex, NULL checks",
        [
            (
                "#include <linux/module.h>\n",
                "#include <linux/module.h> /* COS17_R12_W4_BCM_VOTER_FIX */\n"
                "#include <linux/mutex.h>\n",
            ),
            (
                "static LIST_HEAD(bcm_voters);\n",
                "static LIST_HEAD(bcm_voters);\n"
                "static DEFINE_MUTEX(bcm_voters_lock);\n",
            ),
            (
                "static u64 bcm_div(u64 num, u64 base)\n"
                "{\n"
                "\t/* Ensure that small votes aren't lost. */\n",
                "static u64 bcm_div(u64 num, u64 base)\n"
                "{\n"
                "\tif (!base)\n"
                "\t\treturn 0;\n"
                "\t/* Ensure that small votes aren't lost. */\n",
            ),
            (
                "\t\t\tnode = bcm->nodes[i];\n"
                "\t\t\ttemp = bcm_div(node->sum_avg[bucket] * bcm_width,\n",
                "\t\t\tnode = bcm->nodes[i];\n"
                "\t\t\tif (!node)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\ttemp = bcm_div(node->sum_avg[bucket] * bcm_width,\n",
            ),
            (
                "\tlist_for_each_entry(bcm, bcm_list, list) {\n"
                "\t\tcommit = false;\n",
                "\tlist_for_each_entry(bcm, bcm_list, list) {\n"
                "\t\tif (idx >= MAX_BCMS || batch >= MAX_VCD - 1) {\n"
                "\t\t\tpr_err_ratelimited(\"BCM TCS list overflow\\n\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tcommit = false;\n",
            ),
            (
                "\t\tif (n[batch] >= MAX_RPMH_PAYLOAD) {\n"
                "\t\t\tif (!commit) {\n"
                "\t\t\t\tn[batch] = cur_vcd_size;\n"
                "\t\t\t\tn[batch + 1] = cur_vcd_size;\n"
                "\t\t\t}\n"
                "\t\t\tbatch++;\n"
                "\t\t}\n",
                "\t\tif (n[batch] >= MAX_RPMH_PAYLOAD) {\n"
                "\t\t\tif (!commit && batch + 1 < MAX_VCD - 1) {\n"
                "\t\t\t\tn[batch] = cur_vcd_size;\n"
                "\t\t\t\tn[batch + 1] = cur_vcd_size;\n"
                "\t\t\t}\n"
                "\t\t\tbatch++;\n"
                "\t\t}\n",
            ),
            (
                "\tnode = of_parse_phandle(np, \"qcom,bcm-voters\", idx);\n"
                "\n"
                "\tlist_for_each_entry(temp, &bcm_voters, voter_node) {\n"
                "\t\tif (temp->np == node) {\n"
                "\t\t\tvoter = temp;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tof_node_put(node); /* COS17_BCM_VOTER_OF_NODE_PUT_FIX */\n",
                "\tnode = of_parse_phandle(np, \"qcom,bcm-voters\", idx);\n"
                "\tif (!node)\n"
                "\t\treturn ERR_PTR(-ENODEV);\n"
                "\n"
                "\tmutex_lock(&bcm_voters_lock);\n"
                "\tlist_for_each_entry(temp, &bcm_voters, voter_node) {\n"
                "\t\tif (temp->np == node) {\n"
                "\t\t\tvoter = temp;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&bcm_voters_lock);\n"
                "\tof_node_put(node); /* COS17_BCM_VOTER_OF_NODE_PUT_FIX */\n",
            ),
            (
                "void qcom_icc_bcm_voter_add(struct bcm_voter *voter, struct qcom_icc_bcm *bcm)\n"
                "{\n"
                "\tif (!voter)\n"
                "\t\treturn;\n",
                "void qcom_icc_bcm_voter_add(struct bcm_voter *voter, struct qcom_icc_bcm *bcm)\n"
                "{\n"
                "\tif (!voter || !bcm)\n"
                "\t\treturn;\n",
            ),
            (
                "\tlist_add_tail(&voter->voter_node, &bcm_voters);\n",
                "\tmutex_lock(&bcm_voters_lock);\n"
                "\tlist_add_tail(&voter->voter_node, &bcm_voters);\n"
                "\tmutex_unlock(&bcm_voters_lock);\n",
            ),
        ],
    )

    # =========================================================================
    # 16. drivers/interconnect/qcom/epss-l3.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/interconnect/qcom/epss-l3.c",
        "/* COS17_R12_W4_EPSS_L3_FIX */",
        "epss-l3.c remove UAF, probe drvdata NULL deref, LUT OOB/u32/MMIO bounds, struct_size, link err",
        [
            (
                "#include <linux/of_platform.h>\n",
                "#include <linux/of_platform.h> /* COS17_R12_W4_EPSS_L3_FIX */\n"
                "#include <linux/overflow.h>\n",
            ),
            (
                "\tfor (index = 0; index < qp->max_state; index++) {\n"
                "\t\tif (qp->lut_freqs[index] >= rate)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\twritel_relaxed(index, EPSS_L3_VOTE_REG(qp->base, qn->domain, qn->cpu));\n",
                "\tif (!qp->max_state)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (index = 0; index < qp->max_state; index++) {\n"
                "\t\tif (qp->lut_freqs[index] >= rate)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\tif (index >= qp->max_state)\n"
                "\t\tindex = qp->max_state - 1;\n"
                "\n"
                "\twritel_relaxed(index, EPSS_L3_VOTE_REG(qp->base, qn->domain, qn->cpu));\n",
            ),
            (
                "\tstruct qcom_epss_l3_icc_provider *qp = platform_get_drvdata(pdev);\n"
                "\tstruct icc_provider *provider = &qp->provider;\n"
                "\tstruct icc_node *n;\n"
                "\n"
                "\tlist_for_each_entry(n, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(n);\n"
                "\t\ticc_node_destroy(n->id);\n"
                "\t}\n",
                "\tstruct qcom_epss_l3_icc_provider *qp = platform_get_drvdata(pdev);\n"
                "\tstruct icc_provider *provider;\n"
                "\tstruct icc_node *n, *tmp;\n"
                "\n"
                "\tif (!qp)\n"
                "\t\treturn 0;\n"
                "\tprovider = &qp->provider;\n"
                "\n"
                "\tlist_for_each_entry_safe(n, tmp, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(n);\n"
                "\t\ticc_node_destroy(n->id);\n"
                "\t}\n",
            ),
            (
                "\tu32 info, src, lval, i, prev_freq = 0, freq;\n",
                "\tu32 info, src, lval, i;\n"
                "\tunsigned long prev_freq = 0, freq;\n",
            ),
            (
                "\tfor (i = 0; i < LUT_MAX_ENTRIES; i++) {\n"
                "\t\tinfo = readl_relaxed(qp->base + REG_FREQ_LUT +\n"
                "\t\t\t\t     i * LUT_ROW_SIZE);\n",
                "\tfor (i = 0; i < LUT_MAX_ENTRIES; i++) {\n"
                "\t\tif (REG_FREQ_LUT + (i * LUT_ROW_SIZE) + sizeof(u32) >\n"
                "\t\t    resource_size(res))\n"
                "\t\t\tbreak;\n"
                "\t\tinfo = readl_relaxed(qp->base + REG_FREQ_LUT +\n"
                "\t\t\t\t     i * LUT_ROW_SIZE);\n",
            ),
            (
                "\tdata = devm_kcalloc(&pdev->dev, num_nodes, sizeof(*node), GFP_KERNEL);\n",
                "\tdata = devm_kzalloc(&pdev->dev,\n"
                "\t\t\t    struct_size(data, nodes, num_nodes), GFP_KERNEL);\n",
            ),
            (
                "\tret = icc_provider_add(provider);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"error adding interconnect provider\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tplatform_set_drvdata(pdev, qp);\n"
                "\n"
                "\tret = icc_provider_add(provider);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"error adding interconnect provider\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\t\tfor (j = 0; j < qnodes[i]->num_links; j++)\n"
                "\t\t\ticc_link_create(node, qnodes[i]->links[j]);\n",
                "\t\tfor (j = 0; j < qnodes[i]->num_links; j++) {\n"
                "\t\t\tret = icc_link_create(node, qnodes[i]->links[j]);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto err;\n"
                "\t\t}\n",
            ),
            (
                "\tdata->num_nodes = num_nodes;\n"
                "\n"
                "\tplatform_set_drvdata(pdev, qp);\n"
                "\n"
                "\treturn ret;\n",
                "\tdata->num_nodes = num_nodes;\n"
                "\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 17. drivers/interconnect/qcom/icc-rpmh.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/interconnect/qcom/icc-rpmh.c",
        "/* COS17_R12_W4_ICC_RPMH_FIX */",
        "icc-rpmh.c NULL/bounds checks on voter_idx, noc_ops, cmd_db aux data, MAX_BCM_PER_NODE",
        [
            (
                "\tqn = node->data;\n"
                "\n"
                "\tfor (i = 0; i < QCOM_ICC_NUM_BUCKETS; i++) {\n",
                "\tif (!node || !node->data) /* COS17_R12_W4_ICC_RPMH_FIX */\n"
                "\t\treturn;\n"
                "\tqn = node->data;\n"
                "\n"
                "\tfor (i = 0; i < QCOM_ICC_NUM_BUCKETS; i++) {\n",
            ),
            (
                "\tqn = node->data;\n"
                "\tqp = to_qcom_provider(node->provider);\n",
                "\tif (!node || !node->data || !node->provider)\n"
                "\t\treturn -EINVAL;\n"
                "\tqn = node->data;\n"
                "\tqp = to_qcom_provider(node->provider);\n",
            ),
            (
                "\tfor (i = 0; i < qn->num_bcms; i++)\n"
                "\t\tqcom_icc_bcm_voter_add(qp->voters[qn->bcms[i]->voter_idx],\n"
                "\t\t\t\t       qn->bcms[i]);\n",
                "\tfor (i = 0; i < qn->num_bcms; i++) {\n"
                "\t\tif (qn->bcms[i] && qn->bcms[i]->voter_idx >= 0 &&\n"
                "\t\t    qn->bcms[i]->voter_idx < qp->num_voters)\n"
                "\t\t\tqcom_icc_bcm_voter_add(qp->voters[qn->bcms[i]->voter_idx],\n"
                "\t\t\t\t\t       qn->bcms[i]);\n"
                "\t}\n",
            ),
            (
                "\t\tqn->noc_ops->set_qos(qn);\n",
                "\t\tif (qn->noc_ops && qn->noc_ops->set_qos)\n"
                "\t\t\tqn->noc_ops->set_qos(qn);\n",
            ),
            (
                "\tdata = cmd_db_read_aux_data(bcm->name, &data_count);\n"
                "\tif (IS_ERR(data)) {\n"
                "\t\tdev_err(dev, \"%s command db read error (%ld)\\n\",\n"
                "\t\t\tbcm->name, PTR_ERR(data));\n"
                "\t\treturn PTR_ERR(data);\n"
                "\t}\n"
                "\tif (!data_count) {\n"
                "\t\tdev_err(dev, \"%s command db missing or partial aux data\\n\",\n"
                "\t\t\tbcm->name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tdata = cmd_db_read_aux_data(bcm->name, &data_count);\n"
                "\tif (IS_ERR_OR_NULL(data)) {\n"
                "\t\tdev_err(dev, \"%s command db read error (%ld)\\n\",\n"
                "\t\t\tbcm->name, PTR_ERR(data));\n"
                "\t\treturn data ? PTR_ERR(data) : -EINVAL;\n"
                "\t}\n"
                "\tif (data_count < sizeof(*data)) {\n"
                "\t\tdev_err(dev, \"%s command db missing or partial aux data\\n\",\n"
                "\t\t\tbcm->name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 0; i < bcm->num_nodes; i++) {\n"
                "\t\tqn = bcm->nodes[i];\n"
                "\t\tqn->bcms[qn->num_bcms] = bcm;\n"
                "\t\tqn->num_bcms++;\n"
                "\t}\n",
                "\tfor (i = 0; i < bcm->num_nodes; i++) {\n"
                "\t\tqn = bcm->nodes[i];\n"
                "\t\tif (!qn)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (qn->num_bcms >= MAX_BCM_PER_NODE) {\n"
                "\t\t\tdev_err(dev, \"Too many BCMs on node %s\\n\", qn->name);\n"
                "\t\t\treturn -ENOSPC;\n"
                "\t\t}\n"
                "\t\tqn->bcms[qn->num_bcms] = bcm;\n"
                "\t\tqn->num_bcms++;\n"
                "\t}\n",
            ),
            (
                "\t\tif (bcm_needs_qos_proxy(bcm)) {\n"
                "\t\t\tkeepalive = bcm->keepalive;\n"
                "\t\t\tbcm->keepalive = true;\n"
                "\n"
                "\t\t\tvoter = qp->voters[bcm->voter_idx];\n",
                "\t\tif (bcm_needs_qos_proxy(bcm)) {\n"
                "\t\t\tif (bcm->voter_idx < 0 || bcm->voter_idx >= qp->num_voters)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tkeepalive = bcm->keepalive;\n"
                "\t\t\tbcm->keepalive = true;\n"
                "\n"
                "\t\t\tvoter = qp->voters[bcm->voter_idx];\n",
            ),
            (
                "\t\tif (bcm_needs_qos_proxy(bcm)) {\n"
                "\t\t\tvoter = qp->voters[bcm->voter_idx];\n",
                "\t\tif (bcm_needs_qos_proxy(bcm)) {\n"
                "\t\t\tif (bcm->voter_idx < 0 || bcm->voter_idx >= qp->num_voters)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tvoter = qp->voters[bcm->voter_idx];\n",
            ),
        ],
    )

    # =========================================================================
    # 18. drivers/interconnect/qcom/qnoc-qos.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/interconnect/qcom/qnoc-qos.c",
        "/* COS17_R12_W4_QNOC_QOS_FIX */",
        "qnoc-qos.c NULL config/regs guards and bimc regmap_update_bits mask/val order fix",
        [
            (
                "static void qcom_icc_set_qos(struct qcom_icc_node *node)\n"
                "{\n"
                "\tstruct qcom_icc_qosbox *qos = node->qosbox;\n"
                "\tint port;\n"
                "\n"
                "\tif (!node->regmap)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!qos)\n"
                "\t\treturn;\n",
                "static void qcom_icc_set_qos(struct qcom_icc_node *node) /* COS17_R12_W4_QNOC_QOS_FIX */\n"
                "{\n"
                "\tstruct qcom_icc_qosbox *qos;\n"
                "\tint port;\n"
                "\n"
                "\tif (!node || !node->regmap)\n"
                "\t\treturn;\n"
                "\n"
                "\tqos = node->qosbox;\n"
                "\tif (!qos || !qos->config || !qos->regs)\n"
                "\t\treturn;\n",
            ),
            (
                "static void qcom_icc_set_bimc_qos(struct qcom_icc_node *node)\n"
                "{\n"
                "\tstruct qcom_icc_qosbox *qos = node->qosbox;\n"
                "\tint port, i;\n"
                "\n"
                "\tif (!node->regmap)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!qos)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (port = 0; port < qos->num_ports; port++) {\n"
                "\t\tfor (i = 0; i < NUM_BKE_HEALTH_LEVELS; i++) {\n"
                "\t\t\tregmap_update_bits(node->regmap,\n"
                "\t\t\t\tQOSGEN_M_BKE_HEALTH(qos, port, i),\n"
                "\t\t\t\t((qos->config->prio << QOS_PRIOLVL_SHFT) |\n"
                "\t\t\t\t(qos->config->prio << QOS_AREQPRIO_SHFT)),\n"
                "\t\t\t\t(QOS_PRIOLVL_MASK | QOS_AREQPRIO_MASK));\n"
                "\t\t};\n"
                "\n"
                "\t\tregmap_update_bits(node->regmap,\n"
                "\t\t\tQOSGEN_M_BKE_EN(qos, port),\n"
                "\t\t\tqos->config->bke_enable << QOS_BKE_EN_SHFT,\n"
                "\t\t\tQOS_BKE_EN_MASK);\n"
                "\t};\n"
                "}\n",
                "static void qcom_icc_set_bimc_qos(struct qcom_icc_node *node)\n"
                "{\n"
                "\tstruct qcom_icc_qosbox *qos;\n"
                "\tint port, i;\n"
                "\n"
                "\tif (!node || !node->regmap)\n"
                "\t\treturn;\n"
                "\n"
                "\tqos = node->qosbox;\n"
                "\tif (!qos || !qos->config || !qos->regs)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (port = 0; port < qos->num_ports; port++) {\n"
                "\t\tfor (i = 0; i < NUM_BKE_HEALTH_LEVELS; i++) {\n"
                "\t\t\tregmap_update_bits(node->regmap,\n"
                "\t\t\t\tQOSGEN_M_BKE_HEALTH(qos, port, i),\n"
                "\t\t\t\t(QOS_PRIOLVL_MASK | QOS_AREQPRIO_MASK),\n"
                "\t\t\t\t((qos->config->prio << QOS_PRIOLVL_SHFT) |\n"
                "\t\t\t\t(qos->config->prio << QOS_AREQPRIO_SHFT)));\n"
                "\t\t}\n"
                "\n"
                "\t\tregmap_update_bits(node->regmap,\n"
                "\t\t\tQOSGEN_M_BKE_EN(qos, port),\n"
                "\t\t\tQOS_BKE_EN_MASK,\n"
                "\t\t\tqos->config->bke_enable << QOS_BKE_EN_SHFT);\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 19. drivers/interconnect/qcom/lahaina.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/interconnect/qcom/lahaina.c",
        "/* COS17_R12_W4_QNOC_LAHAINA_FIX */",
        "lahaina.c clk double-put, dangling provider, list_safe UAF, probe_list unlink, struct_size",
        [
            (
                "#include <linux/of_platform.h>\n",
                "#include <linux/of_platform.h> /* COS17_R12_W4_QNOC_LAHAINA_FIX */\n"
                "#include <linux/overflow.h>\n",
            ),
            (
                "\tstruct icc_node *node;\n",
                "\tstruct icc_node *node, *tmp;\n",
            ),
            (
                "\tdata = devm_kcalloc(&pdev->dev, num_nodes, sizeof(*node), GFP_KERNEL);\n",
                "\tdata = devm_kzalloc(&pdev->dev,\n"
                "\t\t\t    struct_size(data, nodes, num_nodes), GFP_KERNEL);\n",
            ),
            (
                "\tqp->dev = &pdev->dev;\n"
                "\tqp->bcms = desc->bcms;\n",
                "\tINIT_LIST_HEAD(&qp->probe_list);\n"
                "\tqp->dev = &pdev->dev;\n"
                "\tqp->bcms = desc->bcms;\n",
            ),
            (
                "\tqp->num_clks = devm_clk_bulk_get_all(qp->dev, &qp->clks);\n"
                "\tif (qp->num_clks < 0)\n"
                "\t\treturn qp->num_clks;\n"
                "\n"
                "\tret = clk_bulk_prepare_enable(qp->num_clks, qp->clks);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to enable clocks\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tqp->num_clks = devm_clk_bulk_get_all(qp->dev, &qp->clks);\n"
                "\tif (qp->num_clks < 0) {\n"
                "\t\ticc_provider_del(provider);\n"
                "\t\treturn qp->num_clks;\n"
                "\t}\n"
                "\n"
                "\tret = clk_bulk_prepare_enable(qp->num_clks, qp->clks);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to enable clocks\\n\");\n"
                "\t\ticc_provider_del(provider);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\t\tif (qnodes[i]->qosbox) {\n"
                "\t\t\tqnodes[i]->noc_ops->set_qos(qnodes[i]);\n"
                "\t\t\tqnodes[i]->qosbox->initialized = true;\n"
                "\t\t}\n",
                "\t\tif (qnodes[i]->qosbox && qnodes[i]->noc_ops &&\n"
                "\t\t    qnodes[i]->noc_ops->set_qos) {\n"
                "\t\t\tqnodes[i]->noc_ops->set_qos(qnodes[i]);\n"
                "\t\t\tqnodes[i]->qosbox->initialized = true;\n"
                "\t\t}\n",
            ),
            (
                "\t\tfor (j = 0; j < qnodes[i]->num_links; j++)\n"
                "\t\t\ticc_link_create(node, qnodes[i]->links[j]);\n",
                "\t\tfor (j = 0; j < qnodes[i]->num_links; j++) {\n"
                "\t\t\tret = icc_link_create(node, qnodes[i]->links[j]);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto err;\n"
                "\t\t}\n",
            ),
            (
                "\treturn ret;\n"
                "err:\n"
                "\tlist_for_each_entry(node, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(node);\n"
                "\t\ticc_node_destroy(node->id);\n"
                "\t}\n"
                "\n"
                "\tclk_bulk_disable_unprepare(qp->num_clks, qp->clks);\n"
                "\tclk_bulk_put_all(qp->num_clks, qp->clks);\n"
                "\n"
                "\ticc_provider_del(provider);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int qnoc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qcom_icc_provider *qp = platform_get_drvdata(pdev);\n"
                "\tstruct icc_provider *provider = &qp->provider;\n"
                "\tstruct icc_node *n;\n"
                "\n"
                "\tlist_for_each_entry(n, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(n);\n"
                "\t\ticc_node_destroy(n->id);\n"
                "\t}\n"
                "\n"
                "\tclk_bulk_put_all(qp->num_clks, qp->clks);\n"
                "\n"
                "\treturn icc_provider_del(provider);\n"
                "}\n",
                "\treturn 0;\n"
                "err:\n"
                "\tlist_for_each_entry_safe(node, tmp, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(node);\n"
                "\t\ticc_node_destroy(node->id);\n"
                "\t}\n"
                "\n"
                "\tclk_bulk_disable_unprepare(qp->num_clks, qp->clks);\n"
                "\n"
                "\ticc_provider_del(provider);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int qnoc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qcom_icc_provider *qp = platform_get_drvdata(pdev);\n"
                "\tstruct icc_provider *provider;\n"
                "\tstruct icc_node *n, *tmp;\n"
                "\n"
                "\tif (!qp)\n"
                "\t\treturn 0;\n"
                "\tprovider = &qp->provider;\n"
                "\n"
                "\tmutex_lock(&probe_list_lock);\n"
                "\tlist_del_init(&qp->probe_list);\n"
                "\tmutex_unlock(&probe_list_lock);\n"
                "\n"
                "\tlist_for_each_entry_safe(n, tmp, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(n);\n"
                "\t\ticc_node_destroy(n->id);\n"
                "\t}\n"
                "\n"
                "\treturn icc_provider_del(provider);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 20. drivers/interconnect/qcom/shima.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/interconnect/qcom/shima.c",
        "/* COS17_R12_W4_QNOC_SHIMA_FIX */",
        "shima.c clk double-put, dangling provider, list_safe UAF, probe_list unlink, struct_size",
        [
            (
                "#include <linux/of_platform.h>\n",
                "#include <linux/of_platform.h> /* COS17_R12_W4_QNOC_SHIMA_FIX */\n"
                "#include <linux/overflow.h>\n",
            ),
            (
                "\tstruct icc_node *node;\n",
                "\tstruct icc_node *node, *tmp;\n",
            ),
            (
                "\tdata = devm_kcalloc(&pdev->dev, num_nodes, sizeof(*node), GFP_KERNEL);\n",
                "\tdata = devm_kzalloc(&pdev->dev,\n"
                "\t\t\t    struct_size(data, nodes, num_nodes), GFP_KERNEL);\n",
            ),
            (
                "\tqp->dev = &pdev->dev;\n"
                "\tqp->bcms = desc->bcms;\n",
                "\tINIT_LIST_HEAD(&qp->probe_list);\n"
                "\tqp->dev = &pdev->dev;\n"
                "\tqp->bcms = desc->bcms;\n",
            ),
            (
                "\tqp->num_clks = devm_clk_bulk_get_all(qp->dev, &qp->clks);\n"
                "\tif (qp->num_clks < 0)\n"
                "\t\treturn qp->num_clks;\n"
                "\n"
                "\tfor (i = 0; i < qp->num_bcms; i++)\n"
                "\t\tqcom_icc_bcm_init(qp->bcms[i], &pdev->dev);\n"
                "\n"
                "\tret = qcom_icc_enable_qos_deps(qp);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n",
                "\tqp->num_clks = devm_clk_bulk_get_all(qp->dev, &qp->clks);\n"
                "\tif (qp->num_clks < 0) {\n"
                "\t\ticc_provider_del(provider);\n"
                "\t\treturn qp->num_clks;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < qp->num_bcms; i++)\n"
                "\t\tqcom_icc_bcm_init(qp->bcms[i], &pdev->dev);\n"
                "\n"
                "\tret = qcom_icc_enable_qos_deps(qp);\n"
                "\tif (ret) {\n"
                "\t\ticc_provider_del(provider);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\t\tif (qnodes[i]->qosbox) {\n"
                "\t\t\tqnodes[i]->noc_ops->set_qos(qnodes[i]);\n"
                "\t\t\tqnodes[i]->qosbox->initialized = true;\n"
                "\t\t}\n",
                "\t\tif (qnodes[i]->qosbox && qnodes[i]->noc_ops &&\n"
                "\t\t    qnodes[i]->noc_ops->set_qos) {\n"
                "\t\t\tqnodes[i]->noc_ops->set_qos(qnodes[i]);\n"
                "\t\t\tqnodes[i]->qosbox->initialized = true;\n"
                "\t\t}\n",
            ),
            (
                "\t\tfor (j = 0; j < qnodes[i]->num_links; j++)\n"
                "\t\t\ticc_link_create(node, qnodes[i]->links[j]);\n",
                "\t\tfor (j = 0; j < qnodes[i]->num_links; j++) {\n"
                "\t\t\tret = icc_link_create(node, qnodes[i]->links[j]);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto err;\n"
                "\t\t}\n",
            ),
            (
                "\treturn ret;\n"
                "err:\n"
                "\tlist_for_each_entry(node, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(node);\n"
                "\t\ticc_node_destroy(node->id);\n"
                "\t}\n"
                "\n"
                "\tqcom_icc_disable_qos_deps(qp);\n"
                "\tclk_bulk_put_all(qp->num_clks, qp->clks);\n"
                "\n"
                "\ticc_provider_del(provider);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int qnoc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qcom_icc_provider *qp = platform_get_drvdata(pdev);\n"
                "\tstruct icc_provider *provider = &qp->provider;\n"
                "\tstruct icc_node *n;\n"
                "\n"
                "\tlist_for_each_entry(n, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(n);\n"
                "\t\ticc_node_destroy(n->id);\n"
                "\t}\n"
                "\n"
                "\tclk_bulk_put_all(qp->num_clks, qp->clks);\n"
                "\n"
                "\treturn icc_provider_del(provider);\n"
                "}\n",
                "\treturn 0;\n"
                "err:\n"
                "\tlist_for_each_entry_safe(node, tmp, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(node);\n"
                "\t\ticc_node_destroy(node->id);\n"
                "\t}\n"
                "\n"
                "\tqcom_icc_disable_qos_deps(qp);\n"
                "\n"
                "\ticc_provider_del(provider);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int qnoc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qcom_icc_provider *qp = platform_get_drvdata(pdev);\n"
                "\tstruct icc_provider *provider;\n"
                "\tstruct icc_node *n, *tmp;\n"
                "\n"
                "\tif (!qp)\n"
                "\t\treturn 0;\n"
                "\tprovider = &qp->provider;\n"
                "\n"
                "\tmutex_lock(&probe_list_lock);\n"
                "\tlist_del_init(&qp->probe_list);\n"
                "\tmutex_unlock(&probe_list_lock);\n"
                "\n"
                "\tlist_for_each_entry_safe(n, tmp, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(n);\n"
                "\t\ticc_node_destroy(n->id);\n"
                "\t}\n"
                "\n"
                "\treturn icc_provider_del(provider);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 21. drivers/interconnect/qcom/yupik.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/interconnect/qcom/yupik.c",
        "/* COS17_R12_W4_QNOC_YUPIK_FIX */",
        "yupik.c unchecked clk enable & err disable, clk double-put, dangling provider, list_safe UAF, probe_list unlink",
        [
            (
                "#include <linux/of_platform.h>\n",
                "#include <linux/of_platform.h> /* COS17_R12_W4_QNOC_YUPIK_FIX */\n"
                "#include <linux/overflow.h>\n",
            ),
            (
                "\tstruct icc_node *node;\n",
                "\tstruct icc_node *node, *tmp;\n",
            ),
            (
                "\tdata = devm_kcalloc(&pdev->dev, num_nodes, sizeof(*node), GFP_KERNEL);\n",
                "\tdata = devm_kzalloc(&pdev->dev,\n"
                "\t\t\t    struct_size(data, nodes, num_nodes), GFP_KERNEL);\n",
            ),
            (
                "\tqp->dev = &pdev->dev;\n"
                "\tqp->bcms = desc->bcms;\n",
                "\tINIT_LIST_HEAD(&qp->probe_list);\n"
                "\tqp->dev = &pdev->dev;\n"
                "\tqp->bcms = desc->bcms;\n",
            ),
            (
                "\tqp->num_clks = devm_clk_bulk_get_all(qp->dev, &qp->clks);\n"
                "\tif (qp->num_clks < 0)\n"
                "\t\treturn qp->num_clks;\n"
                "\n"
                "\tret = clk_bulk_prepare_enable(qp->num_clks, qp->clks);\n",
                "\tqp->num_clks = devm_clk_bulk_get_all(qp->dev, &qp->clks);\n"
                "\tif (qp->num_clks < 0) {\n"
                "\t\ticc_provider_del(provider);\n"
                "\t\treturn qp->num_clks;\n"
                "\t}\n"
                "\n"
                "\tret = clk_bulk_prepare_enable(qp->num_clks, qp->clks);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to enable clocks\\n\");\n"
                "\t\ticc_provider_del(provider);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\t\tif (qnodes[i]->qosbox) {\n"
                "\t\t\tqnodes[i]->noc_ops->set_qos(qnodes[i]);\n"
                "\t\t\tqnodes[i]->qosbox->initialized = true;\n"
                "\t\t}\n",
                "\t\tif (qnodes[i]->qosbox && qnodes[i]->noc_ops &&\n"
                "\t\t    qnodes[i]->noc_ops->set_qos) {\n"
                "\t\t\tqnodes[i]->noc_ops->set_qos(qnodes[i]);\n"
                "\t\t\tqnodes[i]->qosbox->initialized = true;\n"
                "\t\t}\n",
            ),
            (
                "\t\tfor (j = 0; j < qnodes[i]->num_links; j++)\n"
                "\t\t\ticc_link_create(node, qnodes[i]->links[j]);\n",
                "\t\tfor (j = 0; j < qnodes[i]->num_links; j++) {\n"
                "\t\t\tret = icc_link_create(node, qnodes[i]->links[j]);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto err;\n"
                "\t\t}\n",
            ),
            (
                "\treturn ret;\n"
                "err:\n"
                "\tlist_for_each_entry(node, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(node);\n"
                "\t\ticc_node_destroy(node->id);\n"
                "\t}\n"
                "\n"
                "\tclk_bulk_put_all(qp->num_clks, qp->clks);\n"
                "\n"
                "\ticc_provider_del(provider);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int qnoc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qcom_icc_provider *qp = platform_get_drvdata(pdev);\n"
                "\tstruct icc_provider *provider = &qp->provider;\n"
                "\tstruct icc_node *n;\n"
                "\n"
                "\tlist_for_each_entry(n, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(n);\n"
                "\t\ticc_node_destroy(n->id);\n"
                "\t}\n"
                "\n"
                "\tclk_bulk_put_all(qp->num_clks, qp->clks);\n"
                "\n"
                "\treturn icc_provider_del(provider);\n"
                "}\n",
                "\treturn 0;\n"
                "err:\n"
                "\tlist_for_each_entry_safe(node, tmp, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(node);\n"
                "\t\ticc_node_destroy(node->id);\n"
                "\t}\n"
                "\n"
                "\tclk_bulk_disable_unprepare(qp->num_clks, qp->clks);\n"
                "\n"
                "\ticc_provider_del(provider);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int qnoc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qcom_icc_provider *qp = platform_get_drvdata(pdev);\n"
                "\tstruct icc_provider *provider;\n"
                "\tstruct icc_node *n, *tmp;\n"
                "\n"
                "\tif (!qp)\n"
                "\t\treturn 0;\n"
                "\tprovider = &qp->provider;\n"
                "\n"
                "\tmutex_lock(&probe_list_lock);\n"
                "\tlist_del_init(&qp->probe_list);\n"
                "\tmutex_unlock(&probe_list_lock);\n"
                "\n"
                "\tlist_for_each_entry_safe(n, tmp, &provider->nodes, node_list) {\n"
                "\t\ticc_node_del(n);\n"
                "\t\ticc_node_destroy(n->id);\n"
                "\t}\n"
                "\n"
                "\treturn icc_provider_del(provider);\n"
                "}\n",
            ),
        ],
    )
