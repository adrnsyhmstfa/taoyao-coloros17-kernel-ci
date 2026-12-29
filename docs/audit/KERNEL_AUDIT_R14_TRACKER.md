# Kernel Audit Round 14 Tracker (`taoyao` / `5.10.305-Arunika-COS17`)

**Status:** `IMPLEMENTED` (pushed to `main`, CI build deferred per user request)
**Scope:** Custom ColorOS 17 patches, Round 13 peer-review regressions & missed bugs (`fs/incfs/*` 6/6 verified CLEAN), and upstream add-ons (`drivers/fgetpriority/`, `fs/nomount/` v2.4.1, `security/baseband-guard/`).
**Total verified bugs:** **25** (`9 P0`, `11 P1`, `5 P2`).

## Summary by Group

| Group | Area | Bugs | Patch Strategy | File(s) |
|---|---|---:|---|---|
| **Group A** | Custom Binder freeze & `cos17_rkpvb` + `hw_breakpoint` | 6 | Strict `assert` | `scripts/apply_cos17_patches.py` |
| **Group B** | Round 13 peer-review regressions & missed bugs | 9 | Strict `assert` | `scripts/audit_patches/r14_peer_review_fixes.py` |
| **Group C** | Upstream add-ons (`fgetpriority`, `nomount`, `baseband-guard`) | 10 | Non-fatal `fallback skip/warn` (`_r14_replace_optional`) | `scripts/apply_cos17_patches.py` |

> Note: Existing stealth, `MODULE_VERSION`, `add_key` oracle, and silent-log `assert`s for `nomount`, `fgetpriority`, and `baseband-guard` remain **strict**.

---

## Group A — Custom ColorOS 17 Patches (6 bugs, strict `assert`)

| ID | Sev | File | Root Cause | Fix | Status |
|---|---|---|---|---|---|
| BUG-R14-001 | P0 | `drivers/android/binder.c` (`COS17_BINDER_FROZEN_RACE_FIX`) | Operator precedence bug could return `BR_FROZEN_REPLY` instead of `BR_DEAD_REPLY` for dead proc/thread | Parenthesized `(proc->is_dead \|\| (thread && thread->is_dead)) ? BR_DEAD_REPLY : BR_FROZEN_REPLY` | FIXED |
| BUG-R14-002 | P1 | `drivers/android/binder.c` (`COS17_BINDER_FREEZE_PERM_GATE`) | Missing caller privilege check on `BINDER_FREEZE` / `BINDER_GET_FROZEN_INFO` | Gate to root, UID 1000, or `CAP_SYS_NICE`; else `-EPERM` | FIXED |
| BUG-R14-003 | P1 | `drivers/android/binder.c` (`COS17_BINDER_FREEZE_DEAD_RACE_FIX`) | `BINDER_FREEZE` wait could stall if `target_proc` dies concurrently | Check `target_proc->is_dead` under `binder_inner_proc_lock`, add `READ_ONCE(target_proc->is_dead)` to wait condition, wake `freeze_wait` in `binder_deferred_release()` | FIXED |
| BUG-R14-004 | P0 | `drivers/misc/cos17_rkpvb.c` | `cmdline` bounds check, kernel/compat `regs` guard, `poke_user` rollback, `check_add_overflow()`, C89 `loff_t raw_sz` check, `min_vaddr` bias guard, sleepable `get_cmdline()` verification in `arm_tw` (avoids ZRAM swap `-EFAULT` & non-target arming) | Hardened all helpers & added `cos17_rkpvb_clear_tgid()` | FIXED |
| BUG-R14-005 | P1 | `drivers/misc/cos17_rkpvb.c` | Stale target slot across `execve()` | Registered `sched_process_exec` tracepoint (`cos17_rkpvb_tp_exec`) calling `cos17_rkpvb_clear_tgid()` | FIXED |
| BUG-R14-006 | P1 | `arch/arm64/kernel/hw_breakpoint.c` (`COS17_HWBP_PRESET_STEP_FIX`) | Spurious `suspended_step` overwrite when custom bp handler already initiated single-step | Return `0` inside `if (user_mode(regs))` when `debug_info->bps_disabled` is already set | FIXED |

---

## Group B — Round 13 Peer-Review Fixes (9 bugs, strict `assert`)

| ID | Sev | File | Root Cause | Fix | Status |
|---|---|---|---|---|---|
| BUG-R14-007 | P0 | `drivers/perf/qcom_llcc_pmu.c` | R13 regression: `event->cpu` check ran before `config != LLCC_RD_EV`, breaking unrelated ARM64 per-task `PERF_TYPE_RAW` `perf_event_open` calls | Move `if (config != LLCC_RD_EV) return -ENOENT;` before `event->cpu` bounds check | FIXED |
| BUG-R14-008 | P0 | `net/neuron/protocol_bus.c`, `net/neuron/protocol/prot_block_server.c` | Missed R13: `channel->protocol` and `app_dev->protocol` back-pointers not set before `device_add()`; unchecked `prot` in wakeup callbacks | Assign back-pointers with `get_device(&protocol_dev->dev)` before `device_add()` (unwind on error); guard `if (!prot) return -ENODEV;` | FIXED |
| BUG-R14-009 | P1 | `net/neuron/protocol_bus.c` | R13 regression: managed `device_link_add(..., 0)` called before `device_add()` and torn down with `device_link_remove()` / `device_link_del()` | Call `device_add()` first, then `device_link_add(..., 0)`, remove invalid manual link teardown, call `device_unregister()` on failure | FIXED |
| BUG-R14-010 | P1 | `sound/usb/usb_audio_qmi_svc.c` | Incomplete R13: `uadev[]` / `uaudio_qdev` unprotected against concurrent `plat_remove` / QMI / disconnect | Add `static DEFINE_MUTEX(qdev_mutex)` (strict order: `qdev_mutex` -> `chip->dev_lock`), guard `!uaudio_qdev \|\| !uaudio_qdev->domain`, clean up active `uadev[]` before nulling `uaudio_qdev`, take `card_dev` ref for `dev_chip` | FIXED |
| BUG-R14-011 | P1 | `drivers/pci/controller/pci-msm.c` | Incomplete R13: `GLOBAL_INT` not freed in `err_ws` / `msm_pcie_irq_deinit()`; `drv_info` / `drv_supported` / `drv_connect` not flushed on remove / `filtered_bdfs` OOM | Free `GLOBAL_INT` on unwind/deinit; `flush_work(&pcie_drv.drv_connect)` and clear `drv_info`/`drv_supported` | FIXED |
| BUG-R14-012 | P1 | `drivers/hwmon/qti_amoled_ecm.c` | Incomplete R13: `average_work` cancel could race with devm IRQ/hwmon teardown | Register typed `ecm_cancel_average_work` via `devm_add_action_or_reset()` before IRQ & hwmon registration (LIFO-safe, Clang 20 CFI-safe) | FIXED |
| BUG-R14-013 | P2 | `drivers/pci/controller/pci-msm.c` | R13 regression: `i2c_registered` / `rpmsg_registered` were function-local to `pcie_init()`, `pcie_exit()` unregistered unconditionally and cancelled `drv_connect` too early | Promote to `static bool`, guard unregister calls in `pcie_exit()`, move `cancel_work_sync(&pcie_drv.drv_connect)` after unregister | FIXED |
| BUG-R14-014 | P2 | `drivers/pci/controller/pci-msm.c` | Missed R13: negative `gpio_to_irq()` `-errno` wrapped to `u32 pcie_dev->wake_n` | Capture signed `int irq` and assign only when `irq > 0` | FIXED |
| BUG-R14-015 | P2 | `sound/usb/usb_audio_qmi_svc.c` | Missed R13: `xhci_sec_event_ring_setup()` not cleaned up on `!xhci_pa` / `!va` error paths in `prepare_qmi_response()` | Call `xhci_sec_event_ring_cleanup()` when `!er_mapped && !card_slot` | FIXED |

---

## Group C — Upstream Add-Ons (10 bugs, non-fatal `fallback skip/warn`)

| ID | Sev | File | Root Cause | Fix | Status |
|---|---|---|---|---|---|
| BUG-R14-016 | P0 | `drivers/fgetpriority/kernel/routine.h` | Raw `p->real_parent` deref without `rcu_dereference()` and premature `% AID_USER_OFFSET` breaking multi-user/dual-app app-zygote lookup | Use `rcu_dereference(p->real_parent)` and pass unmasked `raw_cuid` to `get_owner_of_app_zygote_uid()` | FIXED (fallback) |
| BUG-R14-017 | P1 | `drivers/fgetpriority/kernel/arm64_branch_patch.h` | Unchecked `aarch64_insn_patch_text()` return value | Return `res` immediately when non-zero before `patched++` | FIXED (fallback) |
| BUG-R14-018 | P0 | `fs/nomount/nomount.c` | `nm_hijacked_iterate_dir()` dropped `rcu_read_unlock()` without holding `dir_node` refcount | Take `atomic_inc_not_zero(&n->refs)` under RCU and balance with `nm_node_put(dir_node)` | FIXED (fallback) |
| BUG-R14-019 | P0 | `fs/nomount/nomount.c` | `nm_hijacked_dir_llseek()` unchecked `nm_get_nm_fop(file->f_op)->orig_fop->llseek` | Guard `!nm_fop \|\| !nm_fop->orig_fop \|\| !nm_fop->orig_fop->llseek` -> `-ESPIPE` | FIXED (fallback) |
| BUG-R14-020 | P0 | `fs/nomount/nomount.c` | `nm_dir_cursor_of()` dereferenced `cur->magic` without `!IS_ERR(cur) && virt_addr_valid(cur)` | Add `!IS_ERR(cur) && virt_addr_valid(cur)` guard | FIXED (fallback) |
| BUG-R14-021 | P0 | `fs/nomount/nomount.c` | `nm_revalidate_backing_child()` & `nm_rebind_path()` passed raw `d_name` to sleepable `nm_lookup_one_len_unlocked()` | Wrap with `take_dentry_name_snapshot()` / `release_dentry_name_snapshot()` | FIXED (fallback) |
| BUG-R14-022 | P1 | `fs/nomount/nomount.c` | `nm_setattr()`, `nm_xattr_get()`, `nm_xattr_set()` missing `!info->r_inode` check | Guard `!info->r_inode` cleanly | FIXED (fallback) |
| BUG-R14-023 | P1 | `fs/nomount/nomount.c` | `nm_resolve_anchor_locked()`, `nm_prepare_native_file()`, `nm_generate_virtual_topology()` missing `if (!inode)` after `d_backing_inode()` | Add `if (!inode)` guards with safe cleanup | FIXED (fallback) |
| BUG-R14-024 | P1 | `fs/nomount/nomount.c` | `nm_add_rule_locked()` `!fresh` error path could leave stale parent/child link | Call `nm_delete_child_locked(node, false)` before `nm_retire_array_locked(array)` | FIXED (fallback) |
| BUG-R14-025 | P2 | `security/baseband-guard/tracing/tracing.c` | `su_sid` / `magisk_sid` still sticky `-EINVAL` and passed `int *` to `u32 *` | Apply non-sticky `READ_ONCE`/`WRITE_ONCE` + `u32 tmp_sid` pattern | FIXED (fallback) |
