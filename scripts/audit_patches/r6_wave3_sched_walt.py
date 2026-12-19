"""Round 6 Wave 3 deep semantic audit patches: Core Scheduler & Qualcomm WALT (31/31 .o audited, 11 fixed, 20 clean)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 6 Wave 3 audit fixes across kernel/sched/ and kernel/sched/walt/."""
    # =========================================================================
    # 1. kernel/sched/core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/core.c",
        "/* COS17_R6_SCHED_CORE_FIX */",
        "sched/core.c fix walt_schedgp_attach uninit css deref and is_sched_lib_based_app empty token / VMA skip",
        [
            (
                "\t\t\tname = d_path(&vma->vm_file->f_path,\n"
                "\t\t\t\t\tpath_buf, LIB_PATH_LENGTH);\n"
                "\t\t\tif (IS_ERR(name))\n"
                "\t\t\t\tgoto release_sem;\n"
                "\n"
                "\t\t\tstrlcpy(tmp_lib_name, sched_lib_name, LIB_PATH_LENGTH);\n"
                "\t\t\tlib_list = tmp_lib_name;\n"
                "\t\t\twhile ((libname = strsep(&lib_list, \",\"))) {\n"
                "\t\t\t\tlibname = skip_spaces(libname);\n"
                "\t\t\t\tif (strnstr(name, libname,\n"
                "\t\t\t\t\tstrnlen(name, LIB_PATH_LENGTH))) {\n"
                "\t\t\t\t\tfound = true;\n"
                "\t\t\t\t\tgoto release_sem;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
                "\t\t\tname = d_path(&vma->vm_file->f_path, /* COS17_R6_SCHED_CORE_FIX */\n"
                "\t\t\t\t\tpath_buf, LIB_PATH_LENGTH);\n"
                "\t\t\tif (IS_ERR(name))\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\tstrlcpy(tmp_lib_name, sched_lib_name, LIB_PATH_LENGTH);\n"
                "\t\t\tlib_list = tmp_lib_name;\n"
                "\t\t\twhile ((libname = strsep(&lib_list, \",\"))) {\n"
                "\t\t\t\tlibname = skip_spaces(libname);\n"
                "\t\t\t\tif (!*libname)\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\tif (strnstr(name, libname,\n"
                "\t\t\t\t\tstrnlen(name, LIB_PATH_LENGTH))) {\n"
                "\t\t\t\t\tfound = true;\n"
                "\t\t\t\t\tgoto release_sem;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
            ),
            (
                "static void walt_schedgp_attach(struct cgroup_taskset *tset)\n"
                "{\n"
                "\tstruct task_struct *task;\n"
                "\tstruct cgroup_subsys_state *css;\n"
                "\tbool colocate;\n"
                "\tstruct task_group *tg;\n"
                "\n"
                "\tcgroup_taskset_first(tset, &css);\n"
                "\ttg = css_tg(css);\n"
                "\n"
                "\tcolocate = tg->wtg.colocate;\n"
                "\n"
                "\tcgroup_taskset_for_each(task, css, tset)\n"
                "\t\tsync_cgroup_colocation(task, colocate);\n"
                "}\n",
                "static void walt_schedgp_attach(struct cgroup_taskset *tset)\n"
                "{\n"
                "\tstruct task_struct *task;\n"
                "\tstruct cgroup_subsys_state *css;\n"
                "\n"
                "\tcgroup_taskset_for_each(task, css, tset)\n"
                "\t\tsync_cgroup_colocation(task, css_tg(css)->wtg.colocate);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. kernel/sched/cpudeadline.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/cpudeadline.c",
        "/* COS17_R6_SCHED_CPUDL_FIX */",
        "cpudeadline.c guard empty heap in cpudl_maximum() and best_cpu != -1 before cpumask_test_cpu()",
        [
            (
                "static inline int cpudl_maximum(struct cpudl *cp)\n"
                "{\n"
                "\treturn cp->elements[0].cpu;\n"
                "}\n"
                "\n"
                "/*\n"
                " * cpudl_find - find the best (later-dl) CPU in the system\n"
                " * @cp: the cpudl max-heap context\n"
                " * @p: the task\n"
                " * @later_mask: a mask to fill in with the selected CPUs (or NULL)\n"
                " *\n"
                " * Returns: int - CPUs were found\n"
                " */\n"
                "int cpudl_find(struct cpudl *cp, struct task_struct *p,\n"
                "\t       struct cpumask *later_mask)\n"
                "{\n"
                "\tconst struct sched_dl_entity *dl_se = &p->dl;\n"
                "\n"
                "\tif (later_mask &&\n"
                "\t    cpumask_and(later_mask, cp->free_cpus, p->cpus_ptr) &&\n"
                "\t    cpumask_and(later_mask, later_mask, cpu_active_mask)) {\n"
                "\t\treturn 1;\n"
                "\t} else {\n"
                "\t\tint best_cpu = cpudl_maximum(cp);\n"
                "\n"
                "\t\tWARN_ON(best_cpu != -1 && !cpu_present(best_cpu));\n"
                "\n"
                "\t\tif (cpumask_test_cpu(best_cpu, p->cpus_ptr) &&\n"
                "\t\t    cpumask_test_cpu(best_cpu, cpu_active_mask) &&\n"
                "\t\t    dl_time_before(dl_se->deadline, cp->elements[0].dl)) {\n",
                "static inline int cpudl_maximum(struct cpudl *cp)\n"
                "{\n"
                "\treturn READ_ONCE(cp->size) ? cp->elements[0].cpu : -1; /* COS17_R6_SCHED_CPUDL_FIX */\n"
                "}\n"
                "\n"
                "/*\n"
                " * cpudl_find - find the best (later-dl) CPU in the system\n"
                " * @cp: the cpudl max-heap context\n"
                " * @p: the task\n"
                " * @later_mask: a mask to fill in with the selected CPUs (or NULL)\n"
                " *\n"
                " * Returns: int - CPUs were found\n"
                " */\n"
                "int cpudl_find(struct cpudl *cp, struct task_struct *p,\n"
                "\t       struct cpumask *later_mask)\n"
                "{\n"
                "\tconst struct sched_dl_entity *dl_se = &p->dl;\n"
                "\n"
                "\tif (later_mask &&\n"
                "\t    cpumask_and(later_mask, cp->free_cpus, p->cpus_ptr) &&\n"
                "\t    cpumask_and(later_mask, later_mask, cpu_active_mask)) {\n"
                "\t\treturn 1;\n"
                "\t} else {\n"
                "\t\tint best_cpu = cpudl_maximum(cp);\n"
                "\n"
                "\t\tWARN_ON(best_cpu != -1 && !cpu_present(best_cpu));\n"
                "\n"
                "\t\tif (best_cpu != -1 &&\n"
                "\t\t    cpumask_test_cpu(best_cpu, p->cpus_ptr) &&\n"
                "\t\t    cpumask_test_cpu(best_cpu, cpu_active_mask) &&\n"
                "\t\t    dl_time_before(dl_se->deadline, cp->elements[0].dl)) {\n",
            ),
        ],
    )

    # =========================================================================
    # 3. kernel/sched/cpufreq_schedutil.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/cpufreq_schedutil.c",
        "/* COS17_R6_SCHEDUTIL_FIX */",
        "cpufreq_schedutil.c fix track_cycles u64 underflow, curr_cycles 32-bit truncation, and tunables_restore ns unit",
        [
            (
                "\tupto = min(upto, next_ws);\n"
                "\t/* Track cycles in current window */\n"
                "\tdelta_ns = upto - sg_policy->last_cyc_update_time;\n",
                "\tupto = min(upto, next_ws); /* COS17_R6_SCHEDUTIL_FIX */\n"
                "\tif (upto <= sg_policy->last_cyc_update_time)\n"
                "\t\treturn;\n"
                "\t/* Track cycles in current window */\n"
                "\tdelta_ns = upto - sg_policy->last_cyc_update_time;\n",
            ),
            (
                "\t\tsugov_track_cycles(sg_policy, prev_freq, curr_ws);\n"
                "\t\tavg_freq = sg_policy->curr_cycles;\n"
                "\t\tavg_freq /= sched_ravg_window / (NSEC_PER_SEC / KHZ);\n",
                "\t\tsugov_track_cycles(sg_policy, prev_freq, curr_ws);\n"
                "\t\tavg_freq = div64_u64(sg_policy->curr_cycles,\n"
                "\t\t\t\t     sched_ravg_window / (NSEC_PER_SEC / KHZ));\n",
            ),
            (
                "\ttunables->up_rate_limit_us = cached->up_rate_limit_us;\n"
                "\ttunables->down_rate_limit_us = cached->down_rate_limit_us;\n"
                "\tsg_policy->up_rate_delay_ns = cached->up_rate_limit_us;\n"
                "\tsg_policy->down_rate_delay_ns = cached->down_rate_limit_us;\n",
                "\ttunables->up_rate_limit_us = cached->up_rate_limit_us;\n"
                "\ttunables->down_rate_limit_us = cached->down_rate_limit_us;\n"
                "\tsg_policy->up_rate_delay_ns = cached->up_rate_limit_us * NSEC_PER_USEC;\n"
                "\tsg_policy->down_rate_delay_ns = cached->down_rate_limit_us * NSEC_PER_USEC;\n",
            ),
        ],
    )

    # =========================================================================
    # 4. kernel/sched/fair.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/fair.c",
        "/* COS17_R6_SCHED_FAIR_FIX */",
        "sched/fair.c fix capacity div0, cpu_isolated(cpu) typo, LONG_MAX sentinel, new_util_cuml underflow, push_task checks, and ilb break",
        [
            (
                "\t\t/* Adjust by relative CPU capacity of the group */\n"
                "\t\tavg_load = (avg_load * SCHED_CAPACITY_SCALE) /\n"
                "\t\t\t\t\tgroup->sgc->capacity;\n"
                "\t\trunnable_load = (runnable_load * SCHED_CAPACITY_SCALE) /\n"
                "\t\t\t\t\tgroup->sgc->capacity;\n",
                "\t\tif (!group->sgc->capacity) /* COS17_R6_SCHED_FAIR_FIX */\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/* Adjust by relative CPU capacity of the group */\n"
                "\t\tavg_load = (avg_load * SCHED_CAPACITY_SCALE) /\n"
                "\t\t\t\t\tgroup->sgc->capacity;\n"
                "\t\trunnable_load = (runnable_load * SCHED_CAPACITY_SCALE) /\n"
                "\t\t\t\t\tgroup->sgc->capacity;\n",
            ),
            (
                "\t\tif ((!available_idle_cpu(cpu) && !sched_idle_cpu(cpu)) ||\n"
                "\t\t\t\tcpu_isolated(target))\n"
                "\t\t\tcontinue;\n",
                "\t\tif ((!available_idle_cpu(cpu) && !sched_idle_cpu(cpu)) ||\n"
                "\t\t\t\tcpu_isolated(cpu))\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "\tif (p->state == TASK_RUNNING)\n"
                "\t\tmost_spare_wake_cap = ULONG_MAX;\n",
                "\tif (p->state == TASK_RUNNING)\n"
                "\t\tmost_spare_wake_cap = LONG_MAX;\n",
            ),
            (
                "\t\t\tif (task_in_cum_window_demand(cpu_rq(i), p))\n"
                "\t\t\t\tnew_util_cuml = cpu_util_cum(i, 0) +\n"
                "\t\t\t\t\t\tmin_util - task_util(p);\n",
                "\t\t\tif (task_in_cum_window_demand(cpu_rq(i), p))\n"
                "\t\t\t\tnew_util_cuml = max_t(long,\n"
                "\t\t\t\t\t(long)cpu_util_cum(i, 0) +\n"
                "\t\t\t\t\t(long)min_util - (long)task_util(p), 0);\n",
            ),
            (
                "\t/* Isolated CPU has no weight */\n"
                "\tif (!group->group_weight) {\n"
                "\t\tsgs->group_capacity = 0;\n",
                "\t/* Isolated CPU has no weight */\n"
                "\tif (!group->group_weight || !group->sgc->capacity) {\n"
                "\t\tsgs->group_capacity = 0;\n",
            ),
            (
                "\t/* XXX broken for overlapping NUMA groups */\n"
                "\tsds.avg_load = (SCHED_CAPACITY_SCALE * sds.total_load)\n"
                "\t\t\t\t\t\t/ sds.total_capacity;\n",
                "\tif (!sds.total_capacity)\n"
                "\t\tgoto out_balanced;\n"
                "\n"
                "\t/* XXX broken for overlapping NUMA groups */\n"
                "\tsds.avg_load = (SCHED_CAPACITY_SCALE * sds.total_load)\n"
                "\t\t\t\t\t\t/ sds.total_capacity;\n",
            ),
            (
                "\tif (push_task) {\n"
                "\t\tif (task_on_rq_queued(push_task) &&\n"
                "\t\t\tpush_task->state == TASK_RUNNING &&\n"
                "\t\t\ttask_cpu(push_task) == busiest_cpu &&\n"
                "\t\t\t\t\tcpu_online(target_cpu)) {\n",
                "\tif (push_task) {\n"
                "\t\tif (task_on_rq_queued(push_task) &&\n"
                "\t\t\tpush_task->state == TASK_RUNNING &&\n"
                "\t\t\ttask_cpu(push_task) == busiest_cpu &&\n"
                "\t\t\tcpu_online(target_cpu) && !cpu_isolated(target_cpu) &&\n"
                "\t\t\tcpumask_test_cpu(target_cpu, push_task->cpus_ptr)) {\n",
            ),
            (
                "\tunsigned long ref_cap = capacity_orig_of(cpu);\n"
                "\tunsigned long best_cap = 0, best_cap_cpu = -1;\n",
                "\tunsigned long ref_cap = capacity_orig_of(cpu);\n"
                "\tunsigned long best_cap = 0;\n"
                "\tint best_cap_cpu = -1;\n",
            ),
            (
                "\t\t/* The first preference is for the same capacity CPU */\n"
                "\t\tif (cap == ref_cap) {\n"
                "\t\t\tilb = i;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\t/* The first preference is for the same capacity CPU */\n"
                "\t\tif (cap == ref_cap) {\n"
                "\t\t\tilb = i;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 5. kernel/sched/psi.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/psi.c",
        "/* COS17_R6_SCHED_PSI_FIX */",
        "sched/psi.c fix window_update u32 truncation / u64 mul overflow and psi_write off-by-one NUL",
        [
            (
                "\telse {\n"
                "\t\tu32 remaining;\n"
                "\n"
                "\t\tremaining = win->size - elapsed;\n"
                "\t\tgrowth += div64_u64(win->prev_growth * remaining, win->size);\n"
                "\t}\n",
                "\telse { /* COS17_R6_SCHED_PSI_FIX */\n"
                "\t\tu64 remaining;\n"
                "\n"
                "\t\tremaining = win->size - elapsed;\n"
                "\t\tgrowth += div64_u64(win->prev_growth * (remaining >> 10),\n"
                "\t\t\t\t    win->size >> 10);\n"
                "\t}\n",
            ),
            (
                "\tbuf_size = min(nbytes, sizeof(buf));\n"
                "\tif (copy_from_user(buf, user_buf, buf_size))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tbuf[buf_size - 1] = '\\0';\n",
                "\tbuf_size = min(nbytes, sizeof(buf) - 1);\n"
                "\tif (copy_from_user(buf, user_buf, buf_size))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tbuf[buf_size] = '\\0';\n",
            ),
        ],
    )

    # =========================================================================
    # 6. kernel/sched/rt.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/rt.c",
        "/* COS17_R6_SCHED_RT_FIX */",
        "sched/rt.c fix dump_throttled_rt_tasks stack buffer overflow and task_may_not_preempt NULL task deref",
        [
            (
                "\tpos += snprintf(pos, sizeof(buf),\n"
                "\t\t\"sched: RT throttling activated for rt_rq %pK (cpu %d)\\n\",\n"
                "\t\trt_rq, cpu_of(rq_of_rt_rq(rt_rq)));\n"
                "\n"
                "\tpos += snprintf(pos, end - pos,\n"
                "\t\t\t\"rt_period_timer: expires=%lld now=%llu runtime=%llu period=%llu\\n\",\n"
                "\t\t\thrtimer_get_expires_ns(&rt_b->rt_period_timer),\n"
                "\t\t\tktime_get_ns(), sched_rt_runtime(rt_rq),\n"
                "\t\t\tsched_rt_period(rt_rq));\n"
                "\n"
                "\tif (bitmap_empty(array->bitmap, MAX_RT_PRIO))\n"
                "\t\tgoto out;\n"
                "\n"
                "\tpos += snprintf(pos, end - pos, \"potential CPU hogs:\\n\");\n"
                "#ifdef CONFIG_SCHED_INFO\n"
                "\tif (sched_info_on())\n"
                "\t\tpos += snprintf(pos, end - pos,\n"
                "\t\t\t\t\"current %s (%d) is running for %llu nsec\\n\",\n"
                "\t\t\t\tcurrent->comm, current->pid,\n"
                "\t\t\t\trq_clock(rq_of_rt_rq(rt_rq)) -\n"
                "\t\t\t\tcurrent->sched_info.last_arrival);\n"
                "#endif\n"
                "\n"
                "\tidx = sched_find_first_bit(array->bitmap);\n"
                "\twhile (idx < MAX_RT_PRIO) {\n"
                "\t\tlist_for_each_entry(rt_se, array->queue + idx, run_list) {\n"
                "\t\t\tstruct task_struct *p;\n"
                "\n"
                "\t\t\tif (!rt_entity_is_task(rt_se))\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\tp = rt_task_of(rt_se);\n"
                "\t\t\tif (pos < end)\n"
                "\t\t\t\tpos += snprintf(pos, end - pos, \"\\t%s (%d)\\n\",\n"
                "\t\t\t\t\tp->comm, p->pid);\n"
                "\t\t}\n"
                "\t\tidx = find_next_bit(array->bitmap, MAX_RT_PRIO, idx + 1);\n"
                "\t}\n",
                "\tpos += scnprintf(pos, end - pos, /* COS17_R6_SCHED_RT_FIX */\n"
                "\t\t\"sched: RT throttling activated for rt_rq %pK (cpu %d)\\n\",\n"
                "\t\trt_rq, cpu_of(rq_of_rt_rq(rt_rq)));\n"
                "\n"
                "\tpos += scnprintf(pos, end - pos,\n"
                "\t\t\t\"rt_period_timer: expires=%lld now=%llu runtime=%llu period=%llu\\n\",\n"
                "\t\t\thrtimer_get_expires_ns(&rt_b->rt_period_timer),\n"
                "\t\t\tktime_get_ns(), sched_rt_runtime(rt_rq),\n"
                "\t\t\tsched_rt_period(rt_rq));\n"
                "\n"
                "\tif (bitmap_empty(array->bitmap, MAX_RT_PRIO))\n"
                "\t\tgoto out;\n"
                "\n"
                "\tpos += scnprintf(pos, end - pos, \"potential CPU hogs:\\n\");\n"
                "#ifdef CONFIG_SCHED_INFO\n"
                "\tif (sched_info_on())\n"
                "\t\tpos += scnprintf(pos, end - pos,\n"
                "\t\t\t\t\"current %s (%d) is running for %llu nsec\\n\",\n"
                "\t\t\t\tcurrent->comm, current->pid,\n"
                "\t\t\t\trq_clock(rq_of_rt_rq(rt_rq)) -\n"
                "\t\t\t\tcurrent->sched_info.last_arrival);\n"
                "#endif\n"
                "\n"
                "\tidx = sched_find_first_bit(array->bitmap);\n"
                "\twhile (idx < MAX_RT_PRIO) {\n"
                "\t\tlist_for_each_entry(rt_se, array->queue + idx, run_list) {\n"
                "\t\t\tstruct task_struct *p;\n"
                "\n"
                "\t\t\tif (!rt_entity_is_task(rt_se))\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\tp = rt_task_of(rt_se);\n"
                "\t\t\tif (pos < end)\n"
                "\t\t\t\tpos += scnprintf(pos, end - pos, \"\\t%s (%d)\\n\",\n"
                "\t\t\t\t\tp->comm, p->pid);\n"
                "\t\t}\n"
                "\t\tidx = find_next_bit(array->bitmap, MAX_RT_PRIO, idx + 1);\n"
                "\t}\n",
            ),
            (
                "bool\n"
                "task_may_not_preempt(struct task_struct *task, int cpu)\n"
                "{\n"
                "\t__u32 softirqs = per_cpu(active_softirqs, cpu) |\n"
                "\t\t\t __IRQ_STAT(cpu, __softirq_pending);\n"
                "\tstruct task_struct *cpu_ksoftirqd = per_cpu(ksoftirqd, cpu);\n"
                "\n"
                "\treturn ((softirqs & LONG_SOFTIRQ_MASK) &&\n"
                "\t\t(task == cpu_ksoftirqd ||\n"
                "\t\t task_thread_info(task)->preempt_count & SOFTIRQ_MASK));\n"
                "}\n",
                "bool\n"
                "task_may_not_preempt(struct task_struct *task, int cpu)\n"
                "{\n"
                "\t__u32 softirqs;\n"
                "\tstruct task_struct *cpu_ksoftirqd;\n"
                "\n"
                "\tif (!task)\n"
                "\t\treturn false;\n"
                "\n"
                "\tsoftirqs = per_cpu(active_softirqs, cpu) |\n"
                "\t\t   __IRQ_STAT(cpu, __softirq_pending);\n"
                "\tcpu_ksoftirqd = per_cpu(ksoftirqd, cpu);\n"
                "\n"
                "\treturn ((softirqs & LONG_SOFTIRQ_MASK) &&\n"
                "\t\t(task == cpu_ksoftirqd ||\n"
                "\t\t task_thread_info(task)->preempt_count & SOFTIRQ_MASK));\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 7. kernel/sched/topology.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/topology.c",
        "/* COS17_R6_SCHED_TOPO_FIX */",
        "sched/topology.c guard empty cpumasks before cpu_rq/per_cpu and honor sched_energy_update",
        [
            (
                "\tstruct perf_domain *pd = NULL, *tmp;\n"
                "\tint cpu = cpumask_first(cpu_map);\n"
                "\tstruct root_domain *rd = cpu_rq(cpu)->rd;\n",
                "\tstruct perf_domain *pd = NULL, *tmp; /* COS17_R6_SCHED_TOPO_FIX */\n"
                "\tint cpu = cpumask_first(cpu_map);\n"
                "\tstruct root_domain *rd;\n"
                "\n"
                "\tif (cpu >= nr_cpu_ids)\n"
                "\t\treturn false;\n"
                "\n"
                "\trd = cpu_rq(cpu)->rd;\n",
            ),
            (
                "static void detach_destroy_domains(const struct cpumask *cpu_map)\n"
                "{\n"
                "\tunsigned int cpu = cpumask_any(cpu_map);\n"
                "\tint i;\n"
                "\n"
                "\tif (rcu_access_pointer(per_cpu(sd_asym_cpucapacity, cpu)))\n",
                "static void detach_destroy_domains(const struct cpumask *cpu_map)\n"
                "{\n"
                "\tunsigned int cpu = cpumask_any(cpu_map);\n"
                "\tint i;\n"
                "\n"
                "\tif (cpu >= nr_cpu_ids)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (rcu_access_pointer(per_cpu(sd_asym_cpucapacity, cpu)))\n",
            ),
            (
                "\t\t\t\trd = cpu_rq(cpumask_any(doms_cur[i]))->rd;\n"
                "\t\t\t\tdl_clear_root_domain(rd);\n",
                "\t\t\t\tif (!cpumask_empty(doms_cur[i])) {\n"
                "\t\t\t\t\trd = cpu_rq(cpumask_any(doms_cur[i]))->rd;\n"
                "\t\t\t\t\tdl_clear_root_domain(rd);\n"
                "\t\t\t\t}\n",
            ),
            (
                "\t/* Build perf. domains: */\n"
                "\tfor (i = 0; i < ndoms_new; i++) {\n"
                "\t\tfor (j = 0; j < n; j++) {\n"
                "\t\t\tif (cpumask_equal(doms_new[i], doms_cur[j]) &&\n"
                "\t\t\t    cpu_rq(cpumask_first(doms_cur[j]))->rd->pd) {\n",
                "\t/* Build perf. domains: */\n"
                "\tfor (i = 0; i < ndoms_new; i++) {\n"
                "\t\tfor (j = 0; j < n && !sched_energy_update; j++) {\n"
                "\t\t\tif (!cpumask_empty(doms_cur[j]) &&\n"
                "\t\t\t    cpumask_equal(doms_new[i], doms_cur[j]) &&\n"
                "\t\t\t    cpu_rq(cpumask_first(doms_cur[j]))->rd->pd) {\n",
            ),
        ],
    )

    # =========================================================================
    # 8. kernel/sched/walt/core_ctl.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/walt/core_ctl.c",
        "/* COS17_R6_WALT_CORE_CTL_FIX */",
        "core_ctl.c fix sysfs scnprintf overflow, not_preferred CPU bounds, nr_isolated_cpus underflow, and cluster_init unwind",
        [
            (
                "\tfor (i = 0; i < state->num_cpus; i++)\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count, \"%u \",\n"
                "\t\t\t\t  state->busy_up_thres[i]);\n"
                "\n"
                "\tcount += snprintf(buf + count, PAGE_SIZE - count, \"\\n\");\n",
                "\tfor (i = 0; i < state->num_cpus; i++) /* COS17_R6_WALT_CORE_CTL_FIX */\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count, \"%u \",\n"
                "\t\t\t\t   state->busy_up_thres[i]);\n"
                "\n"
                "\tcount += scnprintf(buf + count, PAGE_SIZE - count, \"\\n\");\n",
            ),
            (
                "\tfor (i = 0; i < state->num_cpus; i++)\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count, \"%u \",\n"
                "\t\t\t\t  state->busy_down_thres[i]);\n"
                "\n"
                "\tcount += snprintf(buf + count, PAGE_SIZE - count, \"\\n\");\n",
                "\tfor (i = 0; i < state->num_cpus; i++)\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count, \"%u \",\n"
                "\t\t\t\t   state->busy_down_thres[i]);\n"
                "\n"
                "\tcount += scnprintf(buf + count, PAGE_SIZE - count, \"\\n\");\n",
            ),
            (
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"CPU%u\\n\", cpu);\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tCPU: %u\\n\", c->cpu);\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tOnline: %u\\n\",\n"
                "\t\t\t\t\tcpu_online(c->cpu));\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tIsolated: %u\\n\",\n"
                "\t\t\t\t\tcpu_isolated(c->cpu));\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tFirst CPU: %u\\n\",\n"
                "\t\t\t\t\t\tcluster->first_cpu);\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tBusy%%: %u\\n\", c->busy);\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tIs busy: %u\\n\", c->is_busy);\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tNot preferred: %u\\n\",\n"
                "\t\t\t\t\t\tc->not_preferred);\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tNr running: %u\\n\", cluster->nrrun);\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\"\\tActive CPUs: %u\\n\", get_active_cpu_count(cluster));\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\"\\tNeed CPUs: %u\\n\", cluster->need_cpus);\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\"\\tNr isolated CPUs: %u\\n\",\n"
                "\t\t\t\t\t\tcluster->nr_isolated_cpus);\n"
                "\t\tcount += snprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\"\\tBoost: %u\\n\", (unsigned int) cluster->boost);\n",
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"CPU%u\\n\", cpu);\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tCPU: %u\\n\", c->cpu);\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tOnline: %u\\n\",\n"
                "\t\t\t\t\tcpu_online(c->cpu));\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tIsolated: %u\\n\",\n"
                "\t\t\t\t\tcpu_isolated(c->cpu));\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tFirst CPU: %u\\n\",\n"
                "\t\t\t\t\t\tcluster->first_cpu);\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tBusy%%: %u\\n\", c->busy);\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tIs busy: %u\\n\", c->is_busy);\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tNot preferred: %u\\n\",\n"
                "\t\t\t\t\t\tc->not_preferred);\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\t\"\\tNr running: %u\\n\", cluster->nrrun);\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\"\\tActive CPUs: %u\\n\", get_active_cpu_count(cluster));\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\"\\tNeed CPUs: %u\\n\", cluster->need_cpus);\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\"\\tNr isolated CPUs: %u\\n\",\n"
                "\t\t\t\t\t\tcluster->nr_isolated_cpus);\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\t\"\\tBoost: %u\\n\", (unsigned int) cluster->boost);\n",
            ),
            (
                "static ssize_t store_not_preferred(struct cluster_data *state,\n"
                "\t\t\t\t   const char *buf, size_t count)\n"
                "{\n"
                "\tstruct cpu_data *c;\n"
                "\tunsigned int i, mask;\n"
                "\tunsigned int val[MAX_CPUS_PER_CLUSTER];\n"
                "\tunsigned long flags;\n"
                "\tint ret;\n"
                "\tint not_preferred_count = 0;\n"
                "\n"
                "\tret = sscanf(buf, \"%u %u %u %u %u %u\\n\",\n"
                "\t\t\t&val[0], &val[1], &val[2], &val[3],\n"
                "\t\t\t&val[4], &val[5]);\n"
                "\tif (ret != state->num_cpus)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_irqsave(&state_lock, flags);\n"
                "\tfor (i = 0, mask = 0; i < state->num_cpus;) {\n"
                "\t\tif (!cpumask_test_cpu(i + mask + state->first_cpu, cpu_possible_mask)) {\n"
                "\t\t\tmask++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tc = &per_cpu(cpu_state, i + mask + state->first_cpu);\n"
                "\t\tc->not_preferred = val[i];\n"
                "\t\tnot_preferred_count += !!val[i];\n"
                "\t\ti++;\n"
                "\t}\n"
                "\tstate->nr_not_preferred_cpus = not_preferred_count;\n"
                "\tspin_unlock_irqrestore(&state_lock, flags);\n"
                "\n"
                "\treturn count;\n"
                "}\n"
                "\n"
                "static ssize_t show_not_preferred(const struct cluster_data *state, char *buf)\n"
                "{\n"
                "\tstruct cpu_data *c;\n"
                "\tssize_t count = 0;\n"
                "\tunsigned long flags;\n"
                "\tint i, mask;\n"
                "\n"
                "\tspin_lock_irqsave(&state_lock, flags);\n"
                "\tfor (i = 0, mask = 0; i < state->num_cpus;) {\n"
                "\t\tif (!cpumask_test_cpu(i + mask + state->first_cpu, cpu_possible_mask)) {\n"
                "\t\t\tmask++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tc = &per_cpu(cpu_state, i + mask + state->first_cpu);\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\"CPU#%d: %u\\n\", c->cpu, c->not_preferred);\n"
                "\t\ti++;\n"
                "\t}\n"
                "\n"
                "\tspin_unlock_irqrestore(&state_lock, flags);\n"
                "\n"
                "\treturn count;\n"
                "}\n",
                "static ssize_t store_not_preferred(struct cluster_data *state,\n"
                "\t\t\t\t   const char *buf, size_t count)\n"
                "{\n"
                "\tstruct cpu_data *c;\n"
                "\tunsigned int i = 0, cpu;\n"
                "\tunsigned int val[MAX_CPUS_PER_CLUSTER];\n"
                "\tunsigned long flags;\n"
                "\tint ret;\n"
                "\tint not_preferred_count = 0;\n"
                "\n"
                "\tret = sscanf(buf, \"%u %u %u %u %u %u\\n\",\n"
                "\t\t\t&val[0], &val[1], &val[2], &val[3],\n"
                "\t\t\t&val[4], &val[5]);\n"
                "\tif (ret != state->num_cpus || state->num_cpus > MAX_CPUS_PER_CLUSTER)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_irqsave(&state_lock, flags);\n"
                "\tfor_each_cpu(cpu, &state->cpu_mask) {\n"
                "\t\tif (i >= MAX_CPUS_PER_CLUSTER)\n"
                "\t\t\tbreak;\n"
                "\t\tc = &per_cpu(cpu_state, cpu);\n"
                "\t\tc->not_preferred = val[i];\n"
                "\t\tnot_preferred_count += !!val[i];\n"
                "\t\ti++;\n"
                "\t}\n"
                "\tstate->nr_not_preferred_cpus = not_preferred_count;\n"
                "\tspin_unlock_irqrestore(&state_lock, flags);\n"
                "\n"
                "\treturn count;\n"
                "}\n"
                "\n"
                "static ssize_t show_not_preferred(const struct cluster_data *state, char *buf)\n"
                "{\n"
                "\tstruct cpu_data *c;\n"
                "\tssize_t count = 0;\n"
                "\tunsigned long flags;\n"
                "\tunsigned int cpu;\n"
                "\n"
                "\tspin_lock_irqsave(&state_lock, flags);\n"
                "\tfor_each_cpu(cpu, &state->cpu_mask) {\n"
                "\t\tc = &per_cpu(cpu_state, cpu);\n"
                "\t\tcount += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "\t\t\t\"CPU#%d: %u\\n\", c->cpu, c->not_preferred);\n"
                "\t}\n"
                "\n"
                "\tspin_unlock_irqrestore(&state_lock, flags);\n"
                "\n"
                "\treturn count;\n"
                "}\n",
            ),
            (
                "\tcluster->nr_isolated_cpus -= nr_unisolated;\n"
                "\tspin_unlock_irqrestore(&state_lock, flags);\n"
                "}\n",
                "\tcluster->nr_isolated_cpus -= min(cluster->nr_isolated_cpus,\n"
                "\t\t\t\t\t nr_unisolated);\n"
                "\tspin_unlock_irqrestore(&state_lock, flags);\n"
                "}\n",
            ),
            (
                "\t\tif (state->isolated_by_us) {\n"
                "\t\t\tsched_unisolate_cpu_unlocked(cpu);\n"
                "\t\t\tstate->isolated_by_us = false;\n"
                "\t\t\tunisolated = true;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* Move a CPU to the end of the LRU when it goes offline. */\n"
                "\t\tmove_cpu_lru(state);\n"
                "\n"
                "\t\tstate->busy = 0;\n"
                "\t\tcluster->active_cpus = get_active_cpu_count(cluster);\n"
                "\t}\n"
                "\n"
                "\tneed = apply_limits(cluster, cluster->need_cpus);\n"
                "\tspin_lock_irqsave(&state_lock, flags);\n"
                "\tif (unisolated)\n"
                "\t\tcluster->nr_isolated_cpus--;\n",
                "\t\tif (state->isolated_by_us) {\n"
                "\t\t\tif (!sched_unisolate_cpu_unlocked(cpu))\n"
                "\t\t\t\tunisolated = true;\n"
                "\t\t\tstate->isolated_by_us = false;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* Move a CPU to the end of the LRU when it goes offline. */\n"
                "\t\tmove_cpu_lru(state);\n"
                "\n"
                "\t\tstate->busy = 0;\n"
                "\t\tcluster->active_cpus = get_active_cpu_count(cluster);\n"
                "\t}\n"
                "\n"
                "\tneed = apply_limits(cluster, cluster->need_cpus);\n"
                "\tspin_lock_irqsave(&state_lock, flags);\n"
                "\tif (unisolated && cluster->nr_isolated_cpus)\n"
                "\t\tcluster->nr_isolated_cpus--;\n",
            ),
            (
                "\tcluster = &cluster_state[num_clusters];\n"
                "\t++num_clusters;\n"
                "\n"
                "\tcpumask_copy(&cluster->cpu_mask, mask);\n"
                "\tcluster->num_cpus = cpumask_weight(mask);\n"
                "\tif (cluster->num_cpus > MAX_CPUS_PER_CLUSTER) {\n"
                "\t\tpr_err(\"HW configuration not supported\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (cpumask_empty(mask) || cpumask_weight(mask) > MAX_CPUS_PER_CLUSTER) {\n"
                "\t\tpr_err(\"HW configuration not supported\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tcluster = &cluster_state[num_clusters];\n"
                "\t++num_clusters;\n"
                "\n"
                "\tcpumask_copy(&cluster->cpu_mask, mask);\n"
                "\tcluster->num_cpus = cpumask_weight(mask);\n",
            ),
            (
                "\tcluster->core_ctl_thread = kthread_run(try_core_ctl, (void *) cluster,\n"
                "\t\t\t\t\t\"core_ctl/%d\", first_cpu);\n"
                "\tif (IS_ERR(cluster->core_ctl_thread))\n"
                "\t\treturn PTR_ERR(cluster->core_ctl_thread);\n",
                "\tcluster->core_ctl_thread = kthread_run(try_core_ctl, (void *) cluster,\n"
                "\t\t\t\t\t\"core_ctl/%d\", first_cpu);\n"
                "\tif (IS_ERR(cluster->core_ctl_thread)) {\n"
                "\t\tint err = PTR_ERR(cluster->core_ctl_thread);\n"
                "\n"
                "\t\tcluster->core_ctl_thread = NULL;\n"
                "\t\t--num_clusters;\n"
                "\t\treturn err;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 9. kernel/sched/walt/cpu-boost.c (preserves COS17_R2_CPU_BOOST_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/walt/cpu-boost.c",
        "/* COS17_R6_WALT_CPU_BOOST_FIX */",
        "cpu-boost.c fix init unwind leaks, sscanf check, cpu_possible bounds, and signed ret logging",
        [
            (
                "#define store_one(file_name)\t\t\t\t\t\\\n"
                "static ssize_t store_##file_name\t\t\t\t\\\n"
                "(struct kobject *kobj, struct kobj_attribute *attr,\t\t\\\n"
                "const char *buf, size_t count)\t\t\t\t\t\\\n"
                "{\t\t\t\t\t\t\t\t\\\n"
                "\t\t\t\t\t\t\t\t\\\n"
                "\tsscanf(buf, \"%u\", &file_name);\t\t\t\t\\\n"
                "\treturn count;\t\t\t\t\t\t\\\n"
                "}\n",
                "#define store_one(file_name)\t\t\t\t\t\\\n"
                "static ssize_t store_##file_name /* COS17_R6_WALT_CPU_BOOST_FIX */\t\\\n"
                "(struct kobject *kobj, struct kobj_attribute *attr,\t\t\\\n"
                "const char *buf, size_t count)\t\t\t\t\t\\\n"
                "{\t\t\t\t\t\t\t\t\\\n"
                "\tif (sscanf(buf, \"%u\", &file_name) != 1)\t\t\t\\\n"
                "\t\treturn -EINVAL;\t\t\t\t\t\\\n"
                "\treturn count;\t\t\t\t\t\t\\\n"
                "}\n",
            ),
            (
                "\t\tif (sscanf(cp, \"%u:%u\", &cpu, &val) != 2)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tif (cpu >= num_possible_cpus())\n"
                "\t\t\treturn -EINVAL;\n",
                "\t\tif (sscanf(cp, \"%u:%u\", &cpu, &val) != 2)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tif (cpu >= nr_cpu_ids || !cpu_possible(cpu))\n"
                "\t\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (ret < 0)\n"
                "\t\tpr_err(\"Failed to update freq constraint in boost_adjust: %d\\n\",\n"
                "\t\t\t\t\t\t\t\tib_min);\n",
                "\tif (ret < 0)\n"
                "\t\tpr_err(\"Failed to update freq constraint in boost_adjust: %d\\n\",\n"
                "\t\t\t\t\t\t\t\tret);\n",
            ),
            (
                "static void do_input_boost_rem(struct work_struct *work)\n"
                "{\n"
                "\tunsigned int i, ret;\n",
                "static void do_input_boost_rem(struct work_struct *work)\n"
                "{\n"
                "\tunsigned int i;\n"
                "\tint ret;\n",
            ),
            (
                "static void do_input_boost(struct work_struct *work)\n"
                "{\n"
                "\tunsigned int i, ret;\n",
                "static void do_input_boost(struct work_struct *work)\n"
                "{\n"
                "\tunsigned int i;\n"
                "\tint ret;\n",
            ),
            (
                "int cpu_boost_init(void)\n"
                "{\n"
                "\tint cpu, ret;\n"
                "\tstruct cpu_sync *s;\n"
                "\tstruct cpufreq_policy *policy;\n"
                "\tstruct freq_qos_request *req;\n"
                "\n"
                "\tcpu_boost_wq = alloc_workqueue(\"cpuboost_wq\", WQ_HIGHPRI, 0);\n"
                "\tif (!cpu_boost_wq)\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tINIT_WORK(&input_boost_work, do_input_boost);\n"
                "\tINIT_DELAYED_WORK(&input_boost_rem, do_input_boost_rem);\n"
                "\n"
                "\tfor_each_possible_cpu(cpu) {\n"
                "\t\ts = &per_cpu(sync_info, cpu);\n"
                "\t\ts->cpu = cpu;\n"
                "\t\treq = &per_cpu(qos_req, cpu);\n"
                "\t\tpolicy = cpufreq_cpu_get(cpu);\n"
                "\t\tif (!policy) {\n"
                "\t\t\tpr_err(\"%s: cpufreq policy not found for cpu%d\\n\",\n"
                "\t\t\t\t\t\t\t__func__, cpu);\n"
                "\t\t\treturn -ESRCH;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = freq_qos_add_request(&policy->constraints, req,\n"
                "\t\t\t\t\t\tFREQ_QOS_MIN, policy->min);\n"
                "\t\tcpufreq_cpu_put(policy);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"%s: Failed to add freq constraint (%d)\\n\",\n"
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t}\n"
                "\n"
                "\tcpu_boost_kobj = kobject_create_and_add(\"cpu_boost\",\n"
                "\t\t\t\t\t\t&cpu_subsys.dev_root->kobj);\n"
                "\tif (!cpu_boost_kobj) {\n"
                "\t\tpr_err(\"Failed to initialize sysfs node for cpu_boost.\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tret = sysfs_create_file(cpu_boost_kobj, &input_boost_ms_attr.attr);\n"
                "\tif (ret)\n"
                "\t\tpr_err(\"Failed to create input_boost_ms node: %d\\n\", ret);\n"
                "\n"
                "\tret = sysfs_create_file(cpu_boost_kobj, &input_boost_freq_attr.attr);\n"
                "\tif (ret)\n"
                "\t\tpr_err(\"Failed to create input_boost_freq node: %d\\n\", ret);\n"
                "\n"
                "\tret = sysfs_create_file(cpu_boost_kobj,\n"
                "\t\t\t\t&sched_boost_on_input_attr.attr);\n"
                "\tif (ret)\n"
                "\t\tpr_err(\"Failed to create sched_boost_on_input node: %d\\n\", ret);\n"
                "\n"
                "\tret = input_register_handler(&cpuboost_input_handler);\n"
                "\treturn 0;\n"
                "}\n",
                "int cpu_boost_init(void)\n"
                "{\n"
                "\tint cpu, tmp_cpu, ret;\n"
                "\tstruct cpu_sync *s;\n"
                "\tstruct cpufreq_policy *policy;\n"
                "\tstruct freq_qos_request *req;\n"
                "\n"
                "\tcpu_boost_wq = alloc_workqueue(\"cpuboost_wq\", WQ_HIGHPRI, 0);\n"
                "\tif (!cpu_boost_wq)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tINIT_WORK(&input_boost_work, do_input_boost);\n"
                "\tINIT_DELAYED_WORK(&input_boost_rem, do_input_boost_rem);\n"
                "\n"
                "\tfor_each_possible_cpu(cpu) {\n"
                "\t\ts = &per_cpu(sync_info, cpu);\n"
                "\t\ts->cpu = cpu;\n"
                "\t\treq = &per_cpu(qos_req, cpu);\n"
                "\t\tpolicy = cpufreq_cpu_get(cpu);\n"
                "\t\tif (!policy) {\n"
                "\t\t\tpr_err(\"%s: cpufreq policy not found for cpu%d\\n\",\n"
                "\t\t\t\t\t\t\t__func__, cpu);\n"
                "\t\t\tret = -ESRCH;\n"
                "\t\t\tgoto err_qos;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = freq_qos_add_request(&policy->constraints, req,\n"
                "\t\t\t\t\t\tFREQ_QOS_MIN, policy->min);\n"
                "\t\tcpufreq_cpu_put(policy);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"%s: Failed to add freq constraint (%d)\\n\",\n"
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\tgoto err_qos;\n"
                "\t\t}\n"
                "\n"
                "\t}\n"
                "\n"
                "\tcpu_boost_kobj = kobject_create_and_add(\"cpu_boost\",\n"
                "\t\t\t\t\t\t&cpu_subsys.dev_root->kobj);\n"
                "\tif (!cpu_boost_kobj) {\n"
                "\t\tpr_err(\"Failed to initialize sysfs node for cpu_boost.\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_qos;\n"
                "\t}\n"
                "\n"
                "\tret = sysfs_create_file(cpu_boost_kobj, &input_boost_ms_attr.attr);\n"
                "\tif (ret)\n"
                "\t\tpr_err(\"Failed to create input_boost_ms node: %d\\n\", ret);\n"
                "\n"
                "\tret = sysfs_create_file(cpu_boost_kobj, &input_boost_freq_attr.attr);\n"
                "\tif (ret)\n"
                "\t\tpr_err(\"Failed to create input_boost_freq node: %d\\n\", ret);\n"
                "\n"
                "\tret = sysfs_create_file(cpu_boost_kobj,\n"
                "\t\t\t\t&sched_boost_on_input_attr.attr);\n"
                "\tif (ret)\n"
                "\t\tpr_err(\"Failed to create sched_boost_on_input node: %d\\n\", ret);\n"
                "\n"
                "\tret = input_register_handler(&cpuboost_input_handler);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"Failed to register input handler: %d\\n\", ret);\n"
                "\t\tkobject_put(cpu_boost_kobj);\n"
                "\t\tcpu_boost_kobj = NULL;\n"
                "\t\tgoto err_qos;\n"
                "\t}\n"
                "\treturn 0;\n"
                "\n"
                "err_qos:\n"
                "\tfor_each_possible_cpu(tmp_cpu) {\n"
                "\t\tif (tmp_cpu == cpu)\n"
                "\t\t\tbreak;\n"
                "\t\tfreq_qos_remove_request(&per_cpu(qos_req, tmp_cpu));\n"
                "\t}\n"
                "\tdestroy_workqueue(cpu_boost_wq);\n"
                "\tcpu_boost_wq = NULL;\n"
                "\treturn ret;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 10. kernel/sched/walt/qc_vas.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/walt/qc_vas.c",
        "/* COS17_R6_WALT_QC_VAS_FIX */",
        "qc_vas.c unwind push_task/active_balance on stop_one_cpu_nowait fail, cap margin levels, and <= 1 avail_cpus",
        [
            (
                "\t\t\t\tret = stop_one_cpu_nowait(prev_cpu,\n"
                "\t\t\t\t\tactive_load_balance_cpu_stop, rq,\n"
                "\t\t\t\t\t&rq->active_balance_work);\n"
                "\t\t\t\tif (!ret)\n"
                "\t\t\t\t\tclear_reserved(new_cpu);\n"
                "\t\t\t\telse\n"
                "\t\t\t\t\twake_up_if_idle(new_cpu);\n",
                "\t\t\t\tret = stop_one_cpu_nowait(prev_cpu, /* COS17_R6_WALT_QC_VAS_FIX */\n"
                "\t\t\t\t\tactive_load_balance_cpu_stop, rq,\n"
                "\t\t\t\t\t&rq->active_balance_work);\n"
                "\t\t\t\tif (!ret) {\n"
                "\t\t\t\t\tunsigned long flags;\n"
                "\t\t\t\t\tstruct task_struct *push_task = NULL;\n"
                "\n"
                "\t\t\t\t\tclear_reserved(new_cpu);\n"
                "\t\t\t\t\traw_spin_lock_irqsave(&rq->lock, flags);\n"
                "\t\t\t\t\tif (rq->wrq.push_task == p) {\n"
                "\t\t\t\t\t\tpush_task = p;\n"
                "\t\t\t\t\t\trq->wrq.push_task = NULL;\n"
                "\t\t\t\t\t\trq->active_balance = 0;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\traw_spin_unlock_irqrestore(&rq->lock,\n"
                "\t\t\t\t\t\t\t\t   flags);\n"
                "\t\t\t\t\tif (push_task)\n"
                "\t\t\t\t\t\tput_task_struct(push_task);\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\twake_up_if_idle(new_cpu);\n"
                "\t\t\t\t}\n",
            ),
            (
                "\tint cap_margin_levels = num_sched_clusters - 1;\n",
                "\tint cap_margin_levels = num_sched_clusters > 1 ?\n"
                "\t\tmin_t(int, num_sched_clusters - 1, MAX_MARGIN_LEVELS) : 0;\n",
            ),
            (
                "\tint cap_margin_levels = num_sched_clusters ? num_sched_clusters - 1 : 0;\n",
                "\tint cap_margin_levels = num_sched_clusters ?\n"
                "\t\tmin_t(int, num_sched_clusters - 1, MAX_MARGIN_LEVELS) : 0;\n",
            ),
            (
                "\t/* We cannot isolate ALL cpus in the system */\n"
                "\tif (cpumask_weight(&avail_cpus) == 1) {\n",
                "\t/* We cannot isolate ALL cpus in the system */\n"
                "\tif (cpumask_weight(&avail_cpus) <= 1) {\n",
            ),
        ],
    )

    # =========================================================================
    # 11. kernel/sched/walt/walt.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "kernel/sched/walt/walt.c",
        "/* COS17_R6_WALT_CORE_FIX */",
        "walt.c fix __sched_set_group_id exiting/NULL UAF, max_cap_cpu OOB, early_param uninit, init_cpu_array leak, and empty cluster list",
        [
            (
                "static int __init set_sched_ravg_window(char *str)\n"
                "{\n"
                "\tunsigned int window_size;\n"
                "\n"
                "\tget_option(&str, &window_size);\n"
                "\n"
                "\tif (window_size < DEFAULT_SCHED_RAVG_WINDOW ||\n"
                "\t\t\twindow_size > MAX_SCHED_RAVG_WINDOW) {\n"
                "\t\tWARN_ON(1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsched_ravg_window = window_size;\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "early_param(\"sched_ravg_window\", set_sched_ravg_window);\n"
                "\n"
                "static int __init set_sched_predl(char *str)\n"
                "{\n"
                "\tunsigned int predl;\n"
                "\n"
                "\tget_option(&str, &predl);\n"
                "\tsched_predl = !!predl;\n"
                "\treturn 0;\n"
                "}\n",
                "static int __init set_sched_ravg_window(char *str)\n"
                "{\n"
                "\tint window_size; /* COS17_R6_WALT_CORE_FIX */\n"
                "\n"
                "\tif (!get_option(&str, &window_size))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (window_size < DEFAULT_SCHED_RAVG_WINDOW ||\n"
                "\t\t\twindow_size > MAX_SCHED_RAVG_WINDOW) {\n"
                "\t\tWARN_ON(1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsched_ravg_window = window_size;\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "early_param(\"sched_ravg_window\", set_sched_ravg_window);\n"
                "\n"
                "static int __init set_sched_predl(char *str)\n"
                "{\n"
                "\tint predl;\n"
                "\n"
                "\tif (!get_option(&str, &predl))\n"
                "\t\treturn -EINVAL;\n"
                "\tsched_predl = !!predl;\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\t/* FIXME: Prime always last cpu */\n"
                "\tmax_cap_cpu = cpumask_last(&asym_freq_match_cpus);\n"
                "\tutil = __cpu_util_freq_walt(cpu, walt_load);\n",
                "\t/* FIXME: Prime always last cpu */\n"
                "\tmax_cap_cpu = cpumask_last(&asym_freq_match_cpus);\n"
                "\tif (max_cap_cpu >= nr_cpu_ids)\n"
                "\t\treturn __cpu_util_freq_walt(cpu, walt_load);\n"
                "\tutil = __cpu_util_freq_walt(cpu, walt_load);\n",
            ),
            (
                "\tfor (i = 0; i < num_sched_clusters; i++) {\n"
                "\t\ttmp_array[i] = kcalloc(num_sched_clusters, sizeof(cpumask_t),\n"
                "\t\t\tGFP_ATOMIC);\n"
                "\t\tif (!tmp_array[i])\n"
                "\t\t\treturn NULL;\n"
                "\t}\n",
                "\tfor (i = 0; i < num_sched_clusters; i++) {\n"
                "\t\ttmp_array[i] = kcalloc(num_sched_clusters, sizeof(cpumask_t),\n"
                "\t\t\tGFP_ATOMIC);\n"
                "\t\tif (!tmp_array[i]) {\n"
                "\t\t\twhile (--i >= 0)\n"
                "\t\t\t\tkfree(tmp_array[i]);\n"
                "\t\t\tkfree(tmp_array);\n"
                "\t\t\treturn NULL;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t/*\n"
                "\t * Ensure cluster ids are visible to all CPUs before making\n"
                "\t * cluster_head visible.\n"
                "\t */\n"
                "\tmove_list(&cluster_head, &new_head, false);\n",
                "\tif (list_empty(&new_head))\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n"
                "\t * Ensure cluster ids are visible to all CPUs before making\n"
                "\t * cluster_head visible.\n"
                "\t */\n"
                "\tmove_list(&cluster_head, &new_head, false);\n",
            ),
            (
                "\tif (!group_id) {\n"
                "\t\tremove_task_from_group(p);\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tgrp = lookup_related_thread_group(group_id);\n",
                "\tif (!group_id) {\n"
                "\t\tremove_task_from_group(p);\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tif ((p->flags & PF_EXITING) || !p->wts.curr_window_cpu ||\n"
                "\t    !p->wts.prev_window_cpu) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tgrp = lookup_related_thread_group(group_id);\n",
            ),
        ],
    )
