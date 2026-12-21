# Kernel Deep Semantic Audit — Round 2 Tracker (`taoyao` / ColorOS 17)

## Baseline & Scope

| Item | Value |
|---|---|
| **Source Kernel Tree (Read-Only)** | `adrnsyhmstfa/kernel_xiaomi_taoyao` (`lineage-24.0-arunika` @ `d531f3157`, 5.4.305) |
| **Locked Round 1 Baseline** | `adrnsyhmstfa/taoyao-coloros17-kernel-ci` `main` @ `93a7ef2` (merged `87e5f02`, live-verified CI `#50218962539`, `0` warnings, `0` kernel crashes, `0` leaked symbols) |
| **Round 2 Branch** | `audit-r2` (isolated from `origin/main` until CI + live-device verification pass) |
| **Compiled Kernel Scope (`taoyao_defconfig`)** | **3,860+** compiled `.c` files (audited post-Round-1-patched in `/tmp/kernel_audit_work`) |
| **Round 2 Patch Package** | `scripts/audit_patches/r2_*.py` (wired into `apply_all_audit_patches()` in `scripts/audit_patches/__init__.py`) |
| **Local Verification** | `py_compile` PASS · 2× `apply_cos17_patches.py` idempotency (`429` Pass-1 patches, **0 bytes diff** on Pass 2) · **`84/84` compiled `.o` targets** rebuilt with Ubuntu Clang `18.1.3` (`LLVM=1 LLVM_IAS=1`) with **`0` errors & `0` warnings** · `cam_sync_free_user_payload` `T`/`U` linkage verified via `llvm-nm` · `kernel_xiaomi_taoyao` untouched (`d531f3157`) |

## Deep Semantic Bug Classes (R2-1 – R2-6)

1. **R2-1 (Locking & Atomic Context):** Sleeping calls (`GFP_KERNEL`, `mutex_lock`, `destroy_workqueue`, `copy_*_user`) held inside `spin_lock*` / IRQ context, recursive self-deadlocks, AB-BA mutex inversions, unprotected shared list/pointer mutations, missing `put_online_cpus()`.
2. **R2-2 (UAF, Double-Free & Teardown Races):** Dereference after `kfree`/`dma_buf_put`/`proc_remove`, freeing private structs before `cancel_work_sync`/`cancel_delayed_work_sync`/`hrtimer_cancel`/`free_irq`/`misc_deregister`, dangling global list entries or `struct devfreq_node` work races.
3. **R2-3 (Userspace Boundary, IOCTL, OOB & Integer Overflow):** Stack/heap/`.bss` buffer overflows, `ABS_MT_SLOT` / `mode` / `reg_rw` OOB indexing, uninitialized stack structs leaked via `copy_to_user` / netlink, positive raw `copy_*_user` byte returns instead of `-EFAULT`, missing NUL termination, `count` underflow.
4. **R2-4 (DMA / IOMMU / Refcount Lifecycle):** Unmatched `dma_buf_get`/`fget`/`cpufreq_cpu_get`/`of_node_put`, `PTR_ERR(NULL)==0` silent success on `IS_ERR_OR_NULL`, partial `iommu_map_sg` leaks, `put_unused_fd()` on already-installed fds, inverted `PAGE_MASK` + `for_each_sg_page` `nents` bug.
5. **R2-5 (COS17 Custom Stack & Round 1 Self-Audit):** Deep review of `cos17_rkpvb.c`, `apply_cos17_patches.py` custom hooks, and all 48 Round 1 `scripts/audit_patches/*.py` modules for subtle caller/callee invariant mismatches.
6. **R2-6 (Error Unwind & Teardown Ordering):** Unbalanced `regulator_enable`/`disable`, `memblock_add_node` rollback, dynamic `cpuhp_state` tracking, inverted `remove()` / probe error cleanup ordering.

## Wave Progress

- **Total Waves:** 5
- **Completed Waves:** **5 / 5**
- **Round 2 Modified Source Files:** **85** (`84` `.c` + `1` `.h`)
- **Round 2 Anchor Hunks Applied:** **272**
- **Local Build Verification:** **`84/84` `.o` PASS (`0` errors, `0` Clang warnings)**

| Wave | Target Scope | Status | Files | Hunks | Patch Module | Local Verification |
|---|---|---|---:|---:|---|---|
| **Wave 1** | Custom COS17 stack (`cos17_rkpvb.c`, `apply_cos17_patches.py`) & Round 1 48-module self-audit | `[x]` Done | 0 (clean) | 0 | — | 0 regressions found |
| **Wave 2** | Xiaomi hardware drivers (`goodix_9916`, `focaltech_3680`, `xiaomi_touch`, `goodix_fod`, `aw8622x`, `qti_battery_charger`, `qti_nfc`, `mi_disp`, `dsi`, `sde`, `msm_drv`) | `[x]` Done | 31 | 88 | `scripts/audit_patches/r2_wave2_xiaomi.py` | 31/31 `.o` PASS (0 warnings) |
| **Wave 3** | Multimedia & GPU (`techpack/camera`, `drivers/gpu/msm`, `techpack/audio` + Bolero macros, `techpack/video`) | `[x]` Done | 30 (29 `.c` + 1 `.h`) | 90 | `scripts/audit_patches/r2_wave3_multimedia_gpu.py` | 29/29 `.o` PASS (0 warnings) |
| **Wave 4** | Connectivity, IPC, Storage & USB (`qseecom`, `smcinvoke`, `mem-buf`, `spcom`, `sensors_ssc`, `last_kmsg`, `msm_glink_ssr`, `smp2p`, `qbt_handler`, `ipa_intf`, `qcacld-3.0`, `ufs-qcom`, `f_fs`, `f_gsi`, `f_qdss`, `f_hid`) | `[x]` Done | 16 | 71 | `scripts/audit_patches/r2_wave4_connectivity_ipc.py` | 16/16 `.o` PASS (0 warnings) |
| **Wave 5** | Core Android/QCOM Kernel Paths (`ion_msm_system_heap`, `net/qrtr/haven`, `kernel/sched/walt/cpu-boost`, `governor_cpufreq`, `qmi_cooling`, `qmi_sensors`, `cpu_hotplug`, `soc-topology`) | `[x]` Done | 8 | 23 | `scripts/audit_patches/r2_wave5_core.py` | 8/8 `.o` PASS (0 warnings) |

---

## Detailed Round 2 Audit Log

### Wave 1 — Custom COS17 Stack & Round 1 Self-Audit (`0` Regressions)
- Audited `drivers/misc/cos17_rkpvb.c` (RCU `refcount_inc_not_zero`, 60s self-stopping `delayed_work` reaper, ELF64 cache key, ARM64 `HW_BREAKPOINT_X` slot isolation, CBOR key 8 rewrite), `scripts/apply_cos17_patches.py` (UTS 5.10, ColorOS 17 SELinux enforce/Zygote Seccomp gate, ZRAM/MGLRU, `/proc/config.gz` + `/proc/version` multi-user UID stealth gates), and all 48 Round 1 `scripts/audit_patches/*.py` modules.
- Confirmed zero semantic regressions; Round 1 `cam_smmu_api.c` fix (`8a3bd15`) remains intact and complemented by Wave 3's sec_heap `dma_buf` independent refcount and partial `iommu_unmap` cleanup.

### Wave 2 — Xiaomi Hardware Drivers (`r2_wave2_xiaomi.py`, 31 files, 88 hunks)
- **Goodix 9916 Touch (`5` files):**
  - `goodix_brl_hw.c`: fix `brl_read_config` 64B overflow and 10-finger touch `.bss` overflow.
  - `goodix_ts_tools.c`: bound `read_config_data` `copy_to_user` and return `-EFAULT` on `GTP_TOOLS_VER`.
  - `goodix_ts_core.c`: fix `reg_rw` OOB + `kbuf` leak, `iovdd` NULL deref, input double-free, `power_supply` leak, `gtp_mode` OOB, and `class_destroy` ordering.
  - `goodix_brl_fwupdate.c`: fix AB-BA sysfs deadlock, `fwsize_show` race, and `goodix_sysfs_fw` leak.
  - `goodix_brl_spi.c`: free partial `rx_buf`/`tx_buf` on allocation failure.
- **Focaltech 3680 & Xiaomi Touch (`4` files):**
  - `focaltech_ex_fun.c`: clear `proc_entry` after `proc_remove` (prevents double `proc_remove` UAF).
  - `focaltech_core.c`: fix `power_supply` leak, negative mode OOB, dual DRM notifier chain corruption, and `remove` UAF.
  - `focaltech_test.c`: avoid mismatched `mutex_unlock` and `fts_irq_enable` on early suspend/OOM exits in `datadump_show`.
  - `xiaomi_touch.c`: fix `dev->mutex` AB-BA deadlock and procfs `remove` teardown UAF.
- **Goodix FOD & AW8622x/AW8624 Haptics (`5` files):**
  - `goodix_fod/netlink.c`: zero-init 32B netlink message buffer (prevents slab infoleak).
  - `goodix_fod/gf_spi.c`: balance `disable_irq_wake` and prevent double `free_irq`/`gpio_free` on `remove`.
  - `aw8622x.c`, `aw8624.c`: fix `rtp_container` UAF locking, impossible bounds checks, `haptic_audio` unlock, and double `mutex_unlock` on `-ERESTARTSYS`.
  - `aw_haptic.c`: fix `awinic_i2c_remove` teardown ordering (sysfs/timed_output/IRQ/hrtimer/workqueue/mutex/free) for both `AW8624` and `AW8622x`.
- **Battery Charger & NFC (`3` files):**
  - `qti_battery_charger.c`: unregister `shutdown_notifier`, cancel pending works (including `cancel_delayed_work_sync(&bcdev->xm_prop_change_work)`), and fix `typec_class` error unwind.
  - `nfc_i2c_drv.c`, `nfc_common.c`: assign `nfc_dev->gpio` fields as configured for error unwind; unregister chardev before freeing `nfc_dev->kbuf`.
- **Display (`mi_disp`, `dsi`, `sde`, `msm_drv` — `14` files):**
  - `mi_sde_connector.c`: remove duplicate `mutex_unlock(&dsi_display->panel->panel_lock)`.
  - `mi_dsi_display.c`: fix 480B `.bss` overflow in `oled_wp`/`sec_oled_wp`/`cell_id` `module_param_string`.
  - `mi_hwconf_manager.c`: fix sibling-list UAF, `crypto_key` OOB read, tree/`print_buf` race, and module exit UAF.
  - `mi_disp_log.c`: fix NULL deref, ring-buffer OOB read, and atomic-safe `spin_lock_irqsave` snapshot before `copy_to_user`.
  - `mi_disp_feature.c`, `mi_cooling_device.c`, `mi_dsi_panel.c`: check `IS_ERR(thread)` before `sched_setscheduler`; init blocking notifier head before registering cdev; fix format specifier, `rc=-EINVAL`, and cmd packet leak.
  - `dsi_pwr.c`: fix `of_node_put` leaks (with unused label cleaned) and regulator refcount desync on enable failure.
  - `sde_crtc.c`, `sde_connector.c`: remove illegal `put_unused_fd()` on already-installed fence fds.
  - `msm_drv.c`, `sde_encoder.c`, `sde_hdcp_2x.c`, `sde_power_handle.c`: fix kthread `ERR_PTR`/UAF, `rmfb2` ABA, `pm_runtime`/`of_node` leaks, `clk_bulk_get` alloc, dangling `input_handler`, HDCP `stream_lock`, uninit `clock_name`, bus rollback loop, and `event_list` race.

### Wave 3 — Multimedia & GPU (`r2_wave3_multimedia_gpu.py`, 30 files, 90 hunks)
- **Camera (`12` files — 11 `.c` + 1 `.h`):**
  - `cam_smmu_api.c`: take independent `dma_buf` ref in `cam_smmu_reserve_sec_heap`, unmap partial IOMMU mappings, fix `PTR_ERR(NULL)==0`, `rc=-EINVAL`, and `err_alloc` unwind.
  - `cam_mem_mgr.c`: enforce consistent lock order `ref_lock -> m_lock -> q_lock`, fix `dma_buf_fd` ref leak and SMMU rollback leaks, destroy locks only in `deinit`.
  - `cam_cdm_virtual_core.c`: fix always-false length check and unbalanced `cam_mem_put_cpu_buf`.
  - `cam_res_mgr.c`: fix `flash_res`/`gpio_res` UAFs, NULL derefs, pinctrl suspend check, and dangling `cam_res`.
  - `cam_sync_private.h`, `cam_sync.c`, `cam_sync_util.c`: add `cam_sync_free_user_payload()` helper for `kmem_cache_free` (static `kmem_payload_pool`), zero `v4l2_event` stack struct, use `spin_lock_bh` in `get_obj_ref`, fix bind/unbind cleanup.
  - `bps_dev.c`, `ipe_dev.c`: release soc resources/IRQ and drvdata on CPAS register failure.
  - `cam_ife_hw_mgr.c`: fix `ife_ctx` pool leaks, `in_port` leak, `recovery_data` leaks, and remove now-unused `free_mem:` label.
  - `cam_req_mgr_core.c`, `cam_actuator_dev.c`: release `is_used`/clear `in_q` on `reserve_link` error; free `soc_private` in i2c remove.
- **GPU / KGSL (`3` files):**
  - `kgsl_sharedmem.c`: fix inverted `PAGE_MASK`/`~PAGE_MASK` AND `for_each_sg_page` `sgt->nents` + explicit `npages` decrement in `kgsl_cache_range_op`.
  - `kgsl.c`, `kgsl_timeline.c`: fix `dma_buf` `PTR_ERR(NULL)==0`, 64K align typo, `gpuobj_sync` skip ptr advance, `vm_open` NULL/UAF, and IRQ-safe `spin_lock_irqsave` on `fence_lock`.
- **Audio & Bolero Macros (`12` files):**
  - `q6asm.c`, `msm-lsm-client.c`, `audio_utils_aio.c`, `q6audio_v2_aio.c`, `msm-pcm-q6-noirq.c`, `msm-compress-q6-v2.c`, `msm-pcm-routing-v2.c`: per-region `asm_buffer_node`, hold `event_lock` across payload `memcpy`, fix `drv_evt`/queue-flush UAFs with `LIST_HEAD(flush_list)` outside `dsp_lock`, guard ION cleanup, zero-init stack unions, `get_dma_buf` before `dma_buf_fd`, probe/remove ordering, and `cancel_delayed_work_sync` outside lock before `mutex_destroy`.
  - `bolero-cdc.c`, `rx-macro.c`, `tx-macro.c`, `va-macro.c`, `wsa-macro.c`: cancel `*_add_child_devices_work` before teardown and fix `swr_ctrl_data` UAF / unregister ordering.
- **Video / VIDC (`3` files):**
  - `msm_smem.c`: fix silent return `0` on IOVA truncation and leaked IOMMU mapping (`msm_dma_put_device_address` 4-arg).
  - `msm_vidc_common.c`, `msm_v4l2_vidc.c`: acquire `mbuf` `kref` under `registeredbufs.lock`; unlink `core->list` and clear `vidc_driver->ctxt` on probe error/remove.

### Wave 4 — Connectivity, IPC, Storage & USB (`r2_wave4_connectivity_ipc.py`, 16 files, 71 hunks)
- **TEE / QSEECOM & SMCInvoke (`2` files):**
  - `qseecom.c`: fix shmbridge `-EEXIST` destructor overwrite, `new_sgt` `PTR_ERR(NULL)==0`, duplicate `qseecom_set_client_mem_param` leak (`-EBUSY`), uninit `sg_ptr`, `__boundary_checks_offset` 23B heap OOB, double `dma_free_coherent`, `qseecom_start_app` `registered_app_list` rollback, QTEEC `exit:` coherent SG cleanup & error preservation, and `-EFAULT` returns across `copy_*_user` IOCTL handlers.
  - `smcinvoke.c`: fix **kernel stack buffer overflow** in `marshal_out_tzcb_req` (`arr_filp[j]`/`tzhandles_to_release[j]` bounded by `OBJECT_COUNTS_MAX_OO`), `get_server_id` `fput()` leak, `smcinvoke_create_bridge` `perms_list` leak, `g_smcinvoke_lock` discipline around `marshal_out_invoke_req` (`NO_LOCK`) and `kref_put(delete_cb_txn)`, and `-EFAULT` returns.
- **QCOM SoC / IPC (`7` files):**
  - `mem-buf.c`: `memblock_remove()` unwind on `arch_add_memory` failure; propagate `PTR_ERR(sgl_desc)`/`PTR_ERR(dmabuf)` instead of returning `ERR_PTR(0)`.
  - `spcom.c`: fix `regulator_enable`/`disable` imbalance, `modify_ion_addr` double `dma_buf_put` + `ERR_PTR` detach crash, `spcom_device_open` recursive `ch->lock` deadlock, `SPCOM_ION_FD_UNLOCK_ALL` ordering, `spcom_rpdev_cb` `rx_item` OOM leak + `spcom_msg_hdr` min length, and `rx_aborted` list drain.
  - `sensors_ssc.c`: `INIT_WORK(&slpi_ldr_work, ...)` before `slpi_loader_init_sysfs()` and `cancel_work_sync` on error/remove.
  - `last_kmsg.c`: free `record->buf` & `record` per read iteration (fixes massive slab leak on every `/proc/last_kmsg` read).
  - `msm_glink_ssr.c`, `smp2p.c`: remove double `of_node_put` in `of_for_each_phandle`; add missing `of_node_put` + `kfree(entry)` in `smp2p` probe/restore.
  - `qbt_handler.c`: bounds-check `ABS_MT_SLOT` (`0 <= value < MT_MAX_FINGERS`) and guard `disable_irq` by `is_wuhb_connected`.
- **IPA v3, WLAN, UFS & USB Gadget (`7` files):**
  - `ipa_intf.c`: eliminate `msg_lock` ↔ `msg_wlan_client_lock` AB-BA mutex deadlock, free `entry->buff` on disconnect, check `count < needed` before `list_del`/`copy_to_user` + free `msg->buff` on `-EFAULT` in `ipa3_read`, and NUL-terminate `ext->name`.
  - `wlan_hdd_main.c`: bound `copy_from_user` by `min(count, sizeof(buf) - 1)` into zero-initialized `buf[4]`.
  - `ufs-qcom.c`: fix OOB `kfree(qcg->qos_req)`, `qcg[0]` leak, and active `dev_pm_qos_request` UAF in `ufs_qcom_setup_qos`.
  - `f_fs.c`, `f_gsi.c`, `f_qdss.c`, `f_hid.c`: `FUNCTIONFS_ENDPOINT_DESC` speed fallback + NULL check; `f_gsi` `-EFAULT`/error-status/wait-interrupt/`os_desc_table=NULL`; `f_qdss` move `destroy_workqueue` outside `channel_lock` (fixes sleeping-in-atomic), fix configfs `&&`->`||`, unlink/destroy/free in `usb_qdss_free_inst`; `f_hid` `put_device(&hidg->dev)` on `dev_set_name` failure.

### Wave 5 — Core Android/QCOM Kernel Paths (`r2_wave5_core.py`, 8 files, 23 hunks)
- `ion_msm_system_heap.c`: allocate `lock_state` before freeing `table_sync` and guard `ion_hyp_unassign_sg` by `nents_sync && vmid > 0`.
- `net/qrtr/haven.c`: check `rx_avail < hdr_len` and `(int)pkt_len <= 0` breaking loop in `qrtr_haven_read` (prevents IRQ hard lockup), remove double `of_node_put`, guard `PTR_ERR(NULL)` on `tx_dbl`/`rx_dbl`, and unregister `rx_dbl` first in `qrtr_haven_remove`.
- `kernel/sched/walt/cpu-boost.c`: fix `cpufreq_cpu_put(policy)` refcount leak on every touch boost (`update_policy_online` & `cpu_boost_init`), add `put_online_cpus()` on `!policy` early return (fixes permanent `cpu_hotplug_lock` deadlock), guard `strnchr()` NULL before `cp++` (fixes `0x1` deref panic), use `scnprintf`, and check `!cpu_boost_kobj`.
- `drivers/devfreq/governor_cpufreq.c`: add `cpufreq_cpu_put(policy)` in hotplug callbacks, track dynamic `cpufreq_hp_state` instead of `cpuhp_remove_state(CPUHP_AP_ONLINE_DYN)`, guard `cpu_max <= cpu_min` div-by-zero, and fix `devfreq_cpufreq_gov_stop` ↔ `do_timeout` race via `WRITE_ONCE`/`READ_ONCE(node->df)` + ordered `cancel_delayed_work_sync` (preserving `update_node` lock hierarchy without deadlock).
- `drivers/thermal/qcom/qmi_cooling.c`: remove both bogus `of_node_put(np)` calls on borrowed `dev->of_node`; guard `qmi_handle_release` by `handle.sock` and run it + `cancel_work_sync(svc_arrive_work)` outside `tmd->mutex`.
- `drivers/thermal/qcom/qmi_sensors.c`: guard `qmi_handle_release` by `handle.sock`, run it + `cancel_work_sync(svc_arrive_work & therm_notify_work)` outside `ts->mutex`, add `of_node_put(subsys_np)` on break, and call `unregister_pm_notifier` before `qmi_ts_cleanup()`.
- `drivers/thermal/qcom/cpu_hotplug.c`: splice list and run `cancel_work_sync(&cpu_hot_cdev->reg_work)` before unregistering cdev in `cpu_hot_remove()`.
- `sound/soc/soc-topology.c`: free `dvalues` / `dtexts` via `soc_tplg_denum_remove_values`/`texts` on all 4 error exits in `soc_tplg_denum_create()`.

## CI & Live Device Verification (PASSED & LOCKED)
- **GitHub Actions CI:** run `#50277595587` (`d8a21ea`, 2026-12-18, `21m08s`, artifact `taoyao-kernel-20261218-1057`):
  - **`0` Clang 20 warnings**, **`0` LLD stack-frame warnings**, **`0` patch warnings**.
  - **`0` leaked add-on/ThinLTO symbols** out of `80,120` decoded `kallsyms` (`cam_sync_free_user_payload` `T`, `find_user` `T`, `__arm64_sys_getpriority` `T`, `CONFIG_TIPC=y`).
  - **Checksums (SHA-256):**
    - AK3 Boot-Only ZIP (`19,553,193 B`, `unzip -tq` 0 errors): `625f9cf367e63d819a6af2b439cdb256d64133e11feab2e8e891e9a14a698687`
    - `Image` (`41,005,568 B`): `961cca7d1d33e8f4cb69b2ce96582ce2be97054f2bc5b3772e43192c848ea5e3`
    - `config.txt` (`177,399 B`): `eae0ffba0442d15c53d43ee226a01aeadeac1ec71c6fe5c2b440e25198aaf35f`
- **Live Device (`taoyao`, `#1 SMP PREEMPT Fri Dec 18 10:45:33 UTC 2026`, `Enforcing`):**
  - Verified via `r2_live_audit.txt` + user live check: **`0`** `BUG`/`Oops`/`WARNING`/`Call trace`/`KFENCE`/`Bad of_node_put`/`refcount_t`/`deadlock`/`CAM_ERR`/`SDE_ERROR`/`pstore` errors; camera, touch/Control Center 60↔120Hz, cellular/VoLTE (`rmnet_data0..1`), Wi-Fi (`wlan0`), stereo TFA9874 96kHz/24-bit, `PD_PPS`/`ffc`, and Duck Detector 100% clean.
  - Fast-forward merged into `main` preserving all 5 atomic wave commits.
