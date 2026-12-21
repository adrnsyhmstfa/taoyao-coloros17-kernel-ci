# Kernel Deep Semantic Audit — Round 4 Tracker (`taoyao` / ColorOS 17)

## Baseline & Scope

| Item | Value |
|---|---|
| **Source Kernel Tree (Read-Only)** | `adrnsyhmstfa/kernel_xiaomi_taoyao` (`lineage-24.0-arunika` @ `d531f3157`, 5.4.305) |
| **Locked Round 3 Baseline** | `adrnsyhmstfa/taoyao-coloros17-kernel-ci` `main` @ `010083c` (live-verified CI `#50318595000`, `b9ab02f`, `0` warnings, `0` kernel errors, `0` leaked `kallsyms`, Duck Detector Build 1200 `[✔ CLEAR] OK`) |
| **Round 4 Branch** | `audit-r4` → **merged & LOCKED on `main`** (CI `#50372731330` @ `d24ad10`, live-verified on `taoyao`) |
| **Round 4 Full Compiled Scope** | **152 / 152** compiled `.o` files across 4 core Android IPC/Memory & Qualcomm Modem/SoC/Wi-Fi platform subsystems (`drivers/android/`, `drivers/staging/android/`, `techpack/dataipa/`, `drivers/soc/qcom/`) |
| **Round 4 Patch Package** | `scripts/audit_patches/r4_wave1_binder_ion.py`, `r4_wave2_dataipa_part1.py`, `r4_wave2_dataipa_part2.py`, `r4_wave3_soc_qcom_part1.py`, `r4_wave4_soc_qcom_part2.py` (wired into `apply_all_audit_patches()`) |
| **Local Verification** | `py_compile` PASS · 2× full-stack `apply_cos17_patches.py` idempotency (`696` Pass-1 `[OK]`, `0` `[WARN]`, **0 bytes delta** on Pass 2, full diff `3,192,125 B`, SHA-256 `e49fbc671541d0a3d8f8d1cc6f1fdac121dfb86ee8db45f2d9d5967497bb443f`) · Full Clang (`18.1.3`, `LLVM=1 LLVM_IAS=1`) scratch rebuild across all 4 Round 4 subsystems (**`152/152` `.o` rebuilt + `12` `built-in.a` archived, `0` errors & `0` warnings**) · `kernel_xiaomi_taoyao` untouched (`d531f3157`, `0` dirty files) |

## Severity Classification
- **`P0` (Fatal / Critical):** Kernel panic, NULL/`ERR_PTR` deref, stack/heap/slab OOB, UAF, double-free, AB-BA or recursive deadlock, sleeping in atomic/NAPI/softirq context, IRQ-before-init races, type confusion, or refcount/PM/SMMU corruption.
- **`P1` (High):** Memory/DMA/`skb`/`of_node`/active-client/PM leaks on reachable runtime paths, missing bounds/integer-overflow checks on userspace/QMI/ioctl/DT inputs, teardown/SSR races.
- **`P2` (Medium / Cold-Path):** Probe/remove error-unwind leaks, return-code hygiene (`-EFAULT`/`-ENOMEM`), shift/signedness UB, unlikely error-path cleanups.

## Wave Progress

- **Total Waves:** 4
- **Completed Waves:** **4 / 4**
- **Target Compiled Files Audited:** **152 / 152 (`100%` coverage)**
- **Round 4 Modified Kernel Source Files:** **128** (`127 .c` + `1 .h`: `drivers/staging/android/ion/ion_private.h`; `25` `.o` verified clean post-Rounds 1–3)
- **Round 4 Anchor Hunks Applied:** **922**

| Wave | Target Scope | Compiled `.o` | Status | Files Fixed | Hunks | Patch Module(s) | Verification |
|---|---|---:|---|---:|---:|---|---|
| **R4-Wave 1** | Android Binder & ION/Ashmem (`drivers/android/` 4, `drivers/staging/android/` 15) | 19 | `[x]` Done | 14 (`13 .c` + `1 .h`) | 50 | `scripts/audit_patches/r4_wave1_binder_ion.py` | 2× idempotent · Clang 20 CI PASS (`0` warnings) |
| **R4-Wave 2** | Qualcomm DataIPA (`techpack/dataipa/`: GSI, IPA clients, IPA RM, IPAv3 core/HAL/dump) | 49 | `[x]` Done | 44 (`24` + `20`) | 449 (`216` + `233`) | `scripts/audit_patches/r4_wave2_dataipa_part1.py` + `r4_wave2_dataipa_part2.py` | 2× idempotent · Clang 20 CI PASS (`0` warnings) |
| **R4-Wave 3** | Qualcomm SoC Core Part A (`drivers/soc/qcom/` Part A incl. all 5 `icnss2/*.o` & `qdsp6v2/cdsp-loader.o`) | 43 | `[x]` Done | 34 | 183 | `scripts/audit_patches/r4_wave3_soc_qcom_part1.py` | 2× idempotent · Clang 20 CI PASS (`0` warnings) |
| **R4-Wave 4** | Qualcomm SoC Core Part B (`drivers/soc/qcom/` Part B: PIL, SMCInvoke, HWKM, SPCOM, GLINK, Minidump, DCC, Perf/Thermal/WDT) | 41 | `[x]` Done | 36 | 240 | `scripts/audit_patches/r4_wave4_soc_qcom_part2.py` | 2× idempotent · Clang 20 CI PASS (`0` warnings) |

---

## Detailed Round 4 Audit Log

### R4-Wave 1 — Android Binder, BinderFS, Ashmem & ION (`r4_wave1_binder_ion.py`, 19 `.o` audited, 14 files, 50 hunks)
- **Binder & BinderFS (`2` files — preserves `BINDER_FREEZE` / `BINDER_GET_FROZEN_INFO` & upstream freeze fixes):**
  - `drivers/android/binder.c`: fix `TF_UPDATE_TXN` transaction leak, reply `tmp_ref` leak, read-buffer bounds, and `-EFAULT` buffer leak.
  - `drivers/android/binderfs.c`: fix IDA max off-by-one, remount race/corruption, and binder-control minor leak.
- **Ashmem & ION / MSM ION Heaps (`12` files — `11 .c` + `1 .h`):**
  - `drivers/staging/android/ashmem.c`: fix 32-bit `pin.len` truncation and `pgend` underflow in `ashmem_pin_unpin`.
  - `drivers/staging/android/ion/{ion_private.h,ion_dma_buf.c,ion.c,ion_buffer.c,ion_heap.c}`: add `is_ion_dma_buf()` type guard (`P0` dmabuf type-confusion fix), fix map/unmap locking & `kmap` `IS_ERR`/bounds/leak, fix `query->cnt` signedness & defer `fd_install` until `copy_to_user` succeeds, guard signed shift UB & `kmap_cnt` underflow, clamp shrink `to_scan`, and stop deferred-free kthread before draining.
  - `drivers/staging/android/ion/heaps/{msm_ion_dma_buf,ion_msm_system_heap,ion_system_secure_heap,ion_carveout_heap,ion_system_heap,msm_ion}.c`: enforce `is_ion_dma_buf()` type check, fix `kmap` overflow/bounds/leak & `map_attrs`/sync range, bound `vmid >= VMID_LAST` & restore `private_flags` on `err_free`, fix stack `mutex_init`/`out1` leak/negative `nr_regions`, fix dangling `priv_virt` & unchecked `gen_pool_add`, destroy pools on `ion_device_add_heap` fail, and guard `__ffs(0)` + probe unwind.

### R4-Wave 2 — Qualcomm DataIPA (`r4_wave2_dataipa_part1.py` + `r4_wave2_dataipa_part2.py`, 49 `.o` audited, 44 files, 449 hunks)
- **GSI & IPA RM (`4` files):**
  - `gsi/gsi.c`: fix IRQ-before-init race, OOB `chid`/`rp_idx`/`coal_info`, jiffies double-conversion, NULL/bounds & unwinds (`32` hunks).
  - `ipa_rm.c`, `ipa_rm_{dependency_graph,peers_list,resource}.c`: fix consumer lookup lock/NULL, work leaks, `queue_work` fail leak, `EINVAL` sign, destroy order (`destroy_workqueue` before graph delete), index off-by-one/validation, and dangling error pointers.
- **IPA Clients (`7` files — preserves `COS17_IPA_GSB_SKB_BOUNDS_FIX`):**
  - `ipa_clients/{ipa_usb,ipa_wdi3,ipa_mhi_client,ipa_uc_offload,ipa_gsb,ipa_wigig,rndis_ipa}.c`: fix lock-before-NULL & mutex deadlocks, `hdr_len > IPA_HDR_MAX_SIZE` OOB, PM/SMMU unwinds, unbalanced `mutex_unlock` in `ipa_bridge_disconnect_internal`, `GFP_ATOMIC` in RX softirq, `sg_set_page` corruption in `ipa_wigig_clone_sg_table`, `rndis_encapsulate_skb` OOM `skb_push` panic, `ipa_to_usb_hdl` handle mixup, and `IS_ERR_OR_NULL` debugfs checks.
- **IPAv3 Core, Data Path, Utils, Filter/Route, Stats, PM, uC/WDI/MHI/WiGig, HAL & Reg Dump (`33` files — preserves all 9 existing `COS17_*` markers & SM7325 IPAv4.11 semantics):**
  - `ipa_v3/{ipa,ipa_client,ipa_dp,ipa_utils,ipa_nat,ipa_odl,ipa_qmi_service,ipa_uc,ipa_uc_ntn,ipa_interrupts,ipa_intf,ipa_hdr,ipa_dma,ipa_debugfs,rmnet_ipa,rmnet_ctl_ipa,teth_bridge}.c`: fix `pad_to_32`, `active_clients` panic/destroy, `ipv6ct` mmap type-confusion OOB, firewall IND QMI `.ei` type-confusion, `uc_memcpy` `sizeof(*cmd)` OOB, `rmnet_ipa` QMI filter rule OOB / `GET_MTU` `copy_to_user` / `IPA_QMAP_HEADER_LENGTH` pull, WLAN RX `fail_provide_rx_buffer` double `list_del` panic, negative modulo in `__trigger_repl_work`, NAPI `GFP_ATOMIC` / div-by-zero / borrowed `WAN_COAL_CONS` event-ring destruction, 12× OOB `ep[clnt_hdl].valid` error prints, IPAv4.5+ HOLB disable `&ipa3_ctx->ep[clnt_hdl].holb` & `DEC_EP` leak, FnR counter alloc/remove off-by-one, `tag_process` double-free & `desc[i]` OOB, `IPA_SRC_RSRC_GRP_23`, `memset_io`, and `rmnet_ctl_ipa` teardown/PM bugs.
  - `ipa_v3/{ipa_flt,ipa_rt,ipa_hw_stats,ipa_mhi,ipa_pm,ipa_uc_holb_monitor,ipa_uc_mhi,ipa_uc_wdi,ipa_wdi3_i,ipa_wigig_i}.c`, `ipa_v3/ipahal/{ipahal,ipahal_reg,ipahal_fltrt,ipahal_hw_stats}.c`, `ipa_v3/dump/ipa_reg_dump.c`: fix local-table `goto hdr_update_fail` double-free, 6× `ipa3_commit_rt` & 5× `ipa_hw_stats` DMA OOM returning `0`, `bool ipa3_mhi_stop_gsi_channel` returning `-EINVAL` (`true`), `ipa_pm_register` off-by-one & `ipa_pm_set_throughput` UAF, `ipa_uc_holb_monitor` client[] OOB, `ipa_uc_wdi` SMMU `bad_mapping` PA-as-IOVA unwind & `disconnect_gsi_wdi_pipe` client-type bug, `ipa_wdi3_i` doorbell double-free & active-client leak, `ipa_wigig_i` SMMU rollback/unmap/`ilog2(0)`/msg leak, `ipahal_fltrt` `TCP_SYN_L2TP` `ihl_meq32` overwrite & duplicate `rng16` block, `ipahal_hw_stats` `start_entry + hdr_entries` loop bound, and `ipa_reg_dump` `memcpy_fromio`/SHRAM/`access[asub]` bounds.

### R4-Wave 3 — Qualcomm SoC Core Part A & ICNSS2 (`r4_wave3_soc_qcom_part1.py`, 43 `.o` audited, 34 files, 183 hunks)
- **ICNSS2 WCN6750 Wi-Fi Platform (`4` of `5` `.o` patched):**
  - `drivers/soc/qcom/icnss2/{main,qmi,power,debug}.c`: fix `IS_ERR`/NULL derefs, PSF teardown UAF, `tcdev` race, M3/QDSS leaks, MSI OOB, `athdiag`/`get_info` overflows, QDSS OOB/loop, dummy BDF read, hang underflow, `INIT_WORK` race before notifier, CPR NULL MMIO deref, and `single_release` leak.
- **Subsystem Restart, CDSP, QMI, IPC, SMEM, RPMh, Minidump, QBT & Memory (`30` files):**
  - `drivers/soc/qcom/{cdsprm,cmd-db,llcc-slice,mem-offline,mem_buf_dma_buf,msm_minidump,msm_subsystem_restart,pmic_glink,qbt_handler,qcom_ipcc,qmi_encdec,qmi_interface,qsee_ipc_irq,qsee_ipc_irq_bridge,rimps_log,rpmh-rsc,rpmh,rpmhpd,rq_stats,secure_buffer,service-notifier,smem,smp2p,smp2p_sleepstate,soc_sleep_stats,socinfo,spss_utils,subsystem_notif,sysmon_subsystem_stats}.c` + `qdsp6v2/cdsp-loader.c`: fix `qmi_encdec` stale upper bytes & TLV underflow, `qmi_interface` `qmi->sock` UAF/NULL, `msm_minidump` `regno`/strtab/overlap OOB, `msm_subsystem_restart` NULL unregister & `restart_orders` OOB, `cdsprm` VTCM OOB & `IS_ERR tcdev`, `qbt_handler` stack leak & `scratch_buf` race, `pmic_glink` probe/remove UAF & `rpdev` TOCTOU, `spss_utils` ioctl `-EFAULT` / CMAC / timeout overflow, `smem`/`smp2p`/`socinfo`/`llcc-slice`/`mem-offline`/`mem_buf_dma_buf`/`secure_buffer`/`rpmh*`/`sysmon_subsystem_stats` OOB/UAF/div-by-zero/leaks.

### R4-Wave 4 — Qualcomm SoC Core Part B (`r4_wave4_soc_qcom_part2.py`, 41 `.o` audited, 36 files, 240 hunks)
- **Security / Crypto / TEE / PIL / SSR (`8` files):**
  - `drivers/soc/qcom/{smcinvoke,hwkm,crypto-qti-hwkm,spcom,peripheral-loader,subsys-pil-tz,guestvm_loader,sysmon-qmi}.c`: fix `smcinvoke` `dma_buf_fd` UAF, `SMCINVOKE_TZ_MAX_BUF_SIZE` / `context_type` / `PAGE_ALIGN` wrap & probe/exit order, `hwkm`/`crypto-qti-hwkm` global retries race / key bounds / zero-init, `spcom` `shared_sync_lock` deadlock & remove workqueue UAF, `peripheral-loader` minidump TOC `IS_ERR`/OOB & aux unmap, `subsys-pil-tz` `scm_pas_bw` refcount underflow & auth unwind leaks, `guestvm_loader` & `sysmon-qmi` NULL/overflow/init races.
- **GLINK, Diagnostics, Perf/Memlat, WDT, Power & Platform (`28` files):**
  - `drivers/soc/qcom/{altmode-glink,boot_stats,core_hang_detect,dcc_v2,ddr_stats,eud,fsa4480-i2c,glink_pkt,glink_probe,hyp_core_ctl,llcc_perfmon,mem-buf,memory_dump_v2,microdump_collector,minidump_log,msm_glink_ssr,msm_performance,pmic-pon-log,qcom_rimps,qcom_wdt_core,qfprom-sys,qpnp-pbs,ramdump,rimps_memlat,sensors_ssc,service-locator,smsm,subsystem_sleep_stats}.c`: fix `rimps_memlat` missing `%s` format crash & cpuhp deadlock, `msm_performance` `strnchr` `0x1` deref / shared file-scope `perf_freq_lock` `freq_qos` race / cpuhp deadlock / PMU unwind, `qcom_wdt_core` `kthread_stop` deadlock & remove order, `dcc_v2` `first_crc` OOB MMIO / `loop_cnt` underflow / `dcc_delete_files` unwind, `ddr_stats` residency OOB / `%pa` crash / `MAX_MSG_LEN`, `llcc_perfmon` port OOB fn-ptr call, `hyp_core_ctl` vcpu/cpumask OOB & `strnchr` `0x1` deref, `glink_pkt`/`glink_probe`/`altmode-glink`/`msm_glink_ssr` sentinel OOB & teardown UAF, `minidump_log`/`ramdump`/`memory_dump_v2` NULL/overflow/race fixes, and `boot_stats`/`eud`/`fsa4480-i2c`/`mem-buf`/`qpnp-pbs`/`qfprom-sys`/`sensors_ssc`/`service-locator`/`smsm`/`subsystem_sleep_stats` bounds/UAF/refcount leaks.

### Post-CI & Cross-Audit Review Fixes (Applied Before Live Flash)
- `9701811` (`drivers/soc/qcom/msm_minidump.c`): pass exact remaining destination buffer size `elfh_size - (strtbl_off + MAX_STRTBL_SIZE)` to `strlcpy` to eliminate the sole Clang 20 `-Wstrlcpy-strlcat-size` warning caught on initial CI `#50346157695`.
- `5d482ab` (`techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_utils.c`): fix off-by-one `+ 2` → `+ 1` OOB write in `ipa3_alloc_counter_id()` on both upstream `else` branches (`L7147`/`L7192`) and post-loop trailing free-block checks (`allow_less`), plus overflow-safe upper-bound guards before `mark_hw_cnt`/`mark_sw_cnt`.
- `d24ad10` (`drivers/soc/qcom/msm_performance.c`): replace separate per-function local mutexes (`perf_min_freq_lock`/`perf_max_freq_lock`) with a single shared file-scope `static DEFINE_MUTEX(perf_freq_lock)` serializing concurrent `ready_for_freq_updates` / `freq_qos_request_init()` across `set_cpu_min_freq()` and `set_cpu_max_freq()`.

## CI & Live Device Verification
- **GitHub Actions CI (`audit-r4`, GREEN):** run `#50372731330` (commit `d24ad10`, 2026-12-18, `22m26s`, artifact `taoyao-kernel-20261218-1956`, AOSP Clang 20.0.0 `r547379` ThinLTO + BakaSU + SuSFS v2.4.0 + NoMount + `fgetpriority` + BBG + `cos17_rkpvb`):
  - **Patch Step:** `711` `[OK]`, **`0` `[WARN]`**, **`0` `[ERR]`**
  - **Compiler / Linker:** **`0` Clang 20 warnings**, **`0` LLD warnings**, **`0` stack-frame warnings**
  - **Stealth `kallsyms`:** **`0` leaked add-on/ThinLTO symbols** out of **`80,127`** decoded symbols (checked against all 55 `kallsyms.c` hidden prefixes + broad stealth patterns); key symbols (`cam_sync_free_user_payload`, `target_if_init_spectral_capability`, `init_deinit_populate_mac_phy_cap_ext2`, `ipa3_alloc_counter_id`, `ipa3_cfg_ep_holb`, `ipa3_tx_dp`, `is_ion_dma_buf`, `binder_ioctl`, `icnss_probe`, `smcinvoke_ioctl`, `set_cpu_min_freq`, `set_cpu_max_freq`, `msm_minidump_init`) linked cleanly
  - **Config & Boot-Only Guard:** `CONFIG_TIPC=y` verified; `config.txt` (`177,399 B`) SHA-256 `eae0ffba0442d15c53d43ee226a01aeadeac1ec71c6fe5c2b440e25198aaf35f` (bit-identical to Rounds 1–3); `unzip -tq` `0` errors (`18` entries, `0` `vendor_boot`/`dtbo`/`dtb`)
  - **Kernel Banner:** `Linux version 5.10.305-Arunika-COS17 (build-user@build-host) ... #1 SMP PREEMPT Fri Dec 18 19:41:22 UTC 2026`
  - **Artifact Checksums (`sha256sum -c` PASS):**
    - AK3 Boot-Only ZIP (`19,568,971 B`): `taoyao-Arunika-COS17_COS17_BootOnly_BakaSU_SuSFS240_NoMount_fgetpriority_20261218-1956.zip` — `b707e9742e185dfb6872cf834913f74c4f4e1b98118a584b4c770b9c0630f864`
    - `Image` (`41,005,568 B`) — `fb5f99612919916ea3b6db060e0cbe1a0d214f508f99e7379594d95a26e4d6b0`
    - `config.txt` (`177,399 B`) — `eae0ffba0442d15c53d43ee226a01aeadeac1ec71c6fe5c2b440e25198aaf35f`
- **Live Device Verification (`taoyao`, PASSED & LOCKED):**
  - Kernel: `Linux localhost 5.10.305-Arunika-COS17 #1 SMP PREEMPT Fri Dec 18 19:41:22 UTC 2026 aarch64 Toybox`
  - SELinux: `Enforcing`
  - Network Interfaces (`ip -br link`): `wlan0` `UP`, `rmnet_ipa0` `<UP,LOWER_UP>`, `rmnet_data0@rmnet_ipa0` `<UP,LOWER_UP>`, `rmnet_data1@rmnet_ipa0` `<UP,LOWER_UP>`, `r_rmnet_data0@rmnet_ipa0` `<UP,LOWER_UP>` (dual SIM & charging active)
  - Kernel Fatal / Error Count (`BUG:`/`Oops:`/`Call trace:`/`KFENCE`/`Kernel panic`/`CAM_ERR`/`SDE_ERROR`/`Timed-out`): **`0`**
  - Round 4 Subsystem Errors (`binder`/`ion`/`ipa`/`gsi`/`icnss`/`smcinvoke`/`minidump`/`msm_perf`): **`0`**
