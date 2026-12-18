# Kernel Deep Semantic Audit — Round 3 Tracker (`taoyao` / ColorOS 17)

## Baseline & Scope

| Item | Value |
|---|---|
| **Source Kernel Tree (Read-Only)** | `adrnsyhmstfa/kernel_xiaomi_taoyao` (`lineage-24.0-arunika` @ `d531f3157`, 5.4.305) |
| **Locked Round 2 Baseline** | `adrnsyhmstfa/taoyao-coloros17-kernel-ci` `main` @ `d288641` (live-verified CI `#50277595587`, `0` warnings, `0` kernel crashes, `0` leaked `kallsyms`) |
| **Round 3 Branch** | `audit-r3` → fast-forward merged & LOCKED in `main` (CI `#50318595000`, `b9ab02f`) |
| **Round 3 Full Compiled Scope** | **355 / 355** compiled `.o` files across 8 core storage/wireless/modem/security subsystems (post-Round-1+2 in `/tmp/kernel_audit_work`) |
| **Round 3 Patch Package** | `scripts/audit_patches/r3_*.py` + hardened `COS17_ENFORCE_GATE` in `scripts/apply_cos17_patches.py` (wired into `apply_all_audit_patches()`) |
| **Local Verification** | `py_compile` PASS · 2× full-stack `apply_cos17_patches.py` idempotency (`567` Pass-1 patches, `0` WARN, **0 bytes diff** on Pass 2, SHA-256 `6d8f2a7e6027967a794861aab7c0b3e743389d09b78508a4103ec64b9fb9dbd1`) · Full Clang (`18.1.3`, `LLVM=1 LLVM_IAS=1`) rebuild across all 8 Round 3 subsystems (**`442` `.o` rebuilt including `136/136` modified `.c` targets + `9` `built-in.a` archived, `0` errors & `0` warnings**) · `kernel_xiaomi_taoyao` untouched (`d531f3157`) |

## Severity Classification
- **`P0` (Fatal / Critical):** Kernel panic, NULL/ERR_PTR deref, stack/heap/slab OOB, UAF, double-free, AB-BA or recursive deadlock, sleeping in atomic context, IRQ lockup, hot-path resource/refcount exhaustion, or filesystem data corruption.
- **`P1` (High):** Memory/DMA/skb/of_node/refcount leaks on reachable runtime paths, missing bounds/integer-overflow checks on userspace/WMI/ioctl input, teardown races.
- **`P2` (Medium / Cold-Path):** Probe/remove error-unwind leaks, minor return-code hygiene (`-EFAULT`), unlikely error-path cleanups.

## Wave Progress

- **Total Waves:** 4
- **Completed Waves:** **4 / 4**
- **Target Compiled Files Audited:** **355 / 355 (`100%` coverage)**
- **Round 3 Modified Kernel Source Files:** **138** (`136 .c` + `2 .h`: `fs/f2fs/f2fs.h`, `drivers/staging/qca-wifi-host-cmn/hal/wifi3.0/hal_internal.h`) + `scripts/apply_cos17_patches.py` (`COS17_ENFORCE_GATE` hardening)
- **Round 3 Anchor Hunks Applied:** **438** (plus `123` `qdf_snprint` → `qdf_scnprintf` site conversions in `dp_stats.c`)

| Wave | Target Scope | Compiled `.o` | Status | Files Fixed | Hunks | Patch Module | Verification |
|---|---|---:|---|---:|---:|---|---|
| **R3-Wave 1** | Storage & FS (`fs/f2fs/` 21, `fs/erofs/` 11, `drivers/block/zram/` 2, `drivers/md/` 24) | 58 | `[x]` Done | 29 (28 `.c` + 1 `.h`) | 72 | `scripts/audit_patches/r3_wave1_storage_fs.py` | 2× idempotent · Clang PASS (`0` warnings) |
| **R3-Wave 2** | Wireless PCIe/Modem/SELinux (`drivers/net/wireless/cnss2/` 9, `techpack/datarmnet/` 13, `security/selinux/` 18 + COS17 hook) | 40 | `[x]` Done | 23 (+ `apply_cos17_patches.py`) | 96 | `scripts/audit_patches/r3_wave2_cnss_rmnet_selinux.py` | 2× idempotent · Clang PASS (`0` warnings) |
| **R3-Wave 3** | `qca-wifi-host-cmn` Part A (`dp/` 18, `hal/` 4, `hif/` 18, `htc/` 4, `qdf/` 26, `wmi/` 34, core/misc 16) | 120 | `[x]` Done | 30 (29 `.c` + 1 `.h`) | 85 | `scripts/audit_patches/r3_wave3_qcawifi_core.py` | 2× idempotent · Clang PASS (`0` warnings) |
| **R3-Wave 4** | `qca-wifi-host-cmn` Part B (`umac/` 92, `target_if/` 30, `os_if/` 10, `spectral/` 5) | 137 | `[x]` Done | 56 | 185 | `scripts/audit_patches/r3_wave4_qcawifi_umac.py` | 2× idempotent · Clang PASS (`0` warnings) |

---

## Detailed Round 3 Audit Log

### R3-Wave 1 — Storage & Filesystems (`r3_wave1_storage_fs.py`, 58 `.o` audited, 29 files, 72 hunks)
- **ZRAM (`1` file — preserves `COS17_ZRAM_GUARD` & `lz4` default):**
  - `drivers/block/zram/zram_drv.c`: fix `zram_reset_device` / `backing_dev` lock/teardown races, writeback/idle stats & bounds safety, and zero-size/overflow validation.
- **EROFS (`5` files):**
  - `fs/erofs/{zdata,zmap,decompressor,pcpubuf,dir}.c`: harden compressed cluster/extent bounds, decompression error paths, pcpubuf sizing, and directory offset/name bounds.
- **Device Mapper (`8` files):**
  - `drivers/md/{dm,dm-ioctl,dm-bow,dm-user,dm-verity-fec,dm-snap-persistent,dm-stats,dm-crypt}.c`: fix ioctl parameter bounds & infoleaks, `dm-bow`/`dm-user` lifecycle and bounds bugs, `dm-verity-fec` error unwind/NULL checks, `dm-snap-persistent` metadata bounds, `dm-stats` integer overflow/bounds, and `dm-crypt` error cleanup.
- **F2FS (`15` files — `14 .c` + `1 .h`):**
  - `fs/f2fs/f2fs.h`: fix in-flight DIC/verity post-read context handling.
  - `fs/f2fs/{compress,data,gc,segment,super,checkpoint,acl,inode,dir,inline,recovery,file,sysfs,debug}.c`: fix bio/page leak on `bio_add_page` error in `f2fs_grab_read_bio`, compress cluster/page-array bounds & teardown, GC/segment/checkpoint/recovery error paths, inode/dir/inline/ACL bounds, and sysfs/debug input validation.

### R3-Wave 2 — SELinux, CNSS2 & DataRmNet (`r3_wave2_cnss_rmnet_selinux.py` + `apply_cos17_patches.py`, 40 `.o` audited, 23 files, 96 hunks)
- **ColorOS 17 SELinux Gate Hardening (`scripts/apply_cos17_patches.py`):**
  - Serialized `COS17_ENFORCE_GATE` inside `sel_write_enforce()` under `fsi->mutex`, normalized `new_value = !!new_value`, restricted gate strictly to `new_value && !old_value && uid_eq(current_uid(), GLOBAL_ROOT_UID) && !strcmp(current->comm, "init")`, and cleaned up via `out_unlock:`. Preserves `COS17_ZYGOTE_SECCOMP_GATE`.
- **SELinux (`8` files):**
  - `security/selinux/{hooks,selinuxfs,netif}.c` & `security/selinux/ss/{services,conditional,policydb,avtab,sidtab}.c`: fix policy/conditional/avtab/sidtab allocation & error-unwind bounds, `selinuxfs` write/parse safety, and `netif`/hook ref/NULL checks.
- **CNSS2 PCIe WLAN Platform (`6` files):**
  - `drivers/net/wireless/cnss2/{pci,main,qmi,power,debug,bus}.c`: harden SMMU/dump descriptor bounds (`0x1000 / sizeof(*dump_seg)`), QMI response/TLV bounds, PCI/bus NULL checks, power/regulator error unwind, and debugfs/sysfs input validation. Coexists with Round 1 `COS17_CNSS2_PCI_SMMU_NULL_FIX`.
- **Qualcomm DataRmNet (`9` files):**
  - `techpack/datarmnet/core/{rmnet_config,rmnet_map_command,qmi_rmnet,rmnet_map_data,rmnet_descriptor,rmnet_vnd,rmnet_handlers,rmnet_ctl_client,rmnet_ctl_ipa}.c`: fix MAP command/data packet length & offset validation, descriptor/skb leak & UAF paths, VND/config locking & bounds, and IPA/ctl client teardown safety.

### R3-Wave 3 — `qca-wifi-host-cmn` Core (`r3_wave3_qcawifi_core.py`, 120 `.o` audited, 30 files, 85 hunks)
- **WBUFF / HTC / HIF / HAL (`8` files — `7 .c` + `1 .h`):**
  - `wbuff/src/wbuff.c`: prevent pool UAF/double-free on deregister, fix deinit order, and free skb on invalid slot.
  - `htc/{htc_send,htc_recv}.c`: re-enqueue `sys_pm_queue` onto `TxQueue` on early loop breaks; validate HTC header & EP0 message lengths before reading.
  - `hif/src/ce/{ce_service_srng,ce_main}.c`: call `hal_srng_access_end_reap()` when `!src_desc`; restore `num_sends_allowed` on send error.
  - `hal/wifi3.0/{hal_internal.h,hal_reo.c,hal_srng.c}`: widen `reo_res_bitmap` to `unsigned long` for ARM64 atomic bitops; use `HAL_OFFSET_DW` for `REO_FLUSH_QUEUE_STATUS_2`; check `shadow_rdptr_mem_vaddr` and `reg_write_wq` allocation.
- **QDF / Scheduler / Pktlog / WMI (`9` files):**
  - `qdf/linux/src/qdf_crypto.c`, `qdf/src/qdf_flex_mem.c`: fix `qdf_aes_s2v` over-read via padded `buf`; fix off-by-one `ptr >= high_addr` in `__qdf_flex_mem_free`.
  - `scheduler/src/scheduler_api.c`, `utils/pktlog/linux_ac.c`: fix OOB queue map clear `[qid]` vs `[qidx]` + bounds; zero-init stack `enable` in sysctl handler.
  - `wmi/src/{wmi_unified,wmi_unified_cp_stats_tlv,wmi_unified_tlv,wmi_unified_vdev_tlv,wmi_tlv_helper}.c`: fix event `ctx[idx]` compaction mismatch and diag workqueue UAF/leak on detach; harden CP stats / roam trigger / TBTT / `WMITLV_TAG_ARRAY_STRUC` TLV bounds.
- **DP WiFi 3.0 (`13` files):**
  - `dp/wifi3.0/{dp_tx_desc,dp_stats,dp_htt,dp_rx_mon_status,dp_rx_mon_dest,dp_rx_defrag,dp_rx_err,dp_rx,dp_peer,dp_tx,dp_rx_buffer_pool,dp_tx_flow_control,dp_main}.c`: fix infinite OOB unwind loops in `dp_tx_ext_desc_pool_alloc`; convert all `123` `qdf_snprint` sites in `dp_stats.c` to `qdf_scnprintf` + fix loop/copy bounds; fix HTT split-TLV infinite loop, `pdev_id`/`ring_id` (`HTT_SW_UMAC_RING_IDX_MAX`)/`peer_id` OOB, and `tlv_buf_head` leak; fix monitor replenish off-by-one, CFR peer unref, `msdu_list` zero-size, and `mon_mpdu` leak; fix defrag peer UAF, dangling `frag`, unlock-after-unref, and `tid_lock` cleanup races; fix `mic_error` locking & `reo_err_code` bounds; fix intrabss `da_peer` UAF/unshare double-free, `sa/da_idx` & `tid` OOB; fix `bss`/`self` peer getter UAF, `peer_id`/`hw_peer_id` OOB (`QDF_STATUS_E_INVAL`); fix TX `tid` OOB, TSO UAF, SG stack overflow, headroom UAF, vdev ref leaks, and comp bounds; fix `vdev_flush_peers` deadlock, monitor `intr_ctx` OOB, `dp_pdev_attach_wifi3` SLUB crash (`wlan_minidump_remove(pdev)` + `dp_context_free_mem`), and double-free pointers.

### R3-Wave 4 — `qca-wifi-host-cmn` UMAC / `target_if` / `os_if` / `spectral` (`r3_wave4_qcawifi_umac.py`, 137 `.o` audited, 56 files, 185 hunks)
- **`os_if/` (`5` files):**
  - `os_if_wifi_pos.c`: prevent 32-bit wrap in `(field_info->count - 1) * sizeof(struct wifi_pos_field)` (`P0`) and validate `CLD80211_ATTR_CMD` `nla_len >= sizeof(uint32_t)`.
  - `wlan_cfg80211_spectral.c`, `os_if_spectral_netlink.c`: zero-init stack `sscan_req` (~92B kernel stack infoleak fix), check `ucfg_spectral_control()` error status, validate `nla_len` in `get_status()`, and guard NULL `ps->skb[smsg_type]`.
  - `wlan_ioctl_ftm.c`, `wlan_cfg80211_scan.c`: reject `length <= 0`, map `copy_to_user` failure to `QDF_STATUS_E_FAULT`, return negative errno, and free dequeued vendor scan `req` on `!netdev` / `vdev_try_get_ref` error.
- **`spectral/` (`4` files):**
  - `spectral_common.c`, `wlan_spectral_{ucfg,tgt,utils}_api.c`: zero-init `sp_out`, check `sptrlc_get_*` return status, and replace raw negative Linux errnos with `QDF_STATUS_E_PERM` / `CH_WIDTH_INVALID`.
- **`target_if/` (`15` files):**
  - `target_if_spectral.c`, `target_if_spectral_phyerr.c`: switch `spectral->spectral_lock` to `qdf_spin_lock_bh`/`unlock_bh` (`P0` softirq self-deadlock fix), fix `ptlv + 4` (+16B) pointer arithmetic, enforce Gen2/Gen3 TLV & `MAX_NUM_BINS` & `payload->dbr_len` bounds, convert WMI cmd errors to Linux errnos, return `false` in `bool` helpers, validate `table_id < PSOC_MAX_CHAINMASK_TABLES` & `cap_list`, and unwind init locks.
  - `target_if_cfr_enh.c`, `target_if_cp_stats.c`, `target_if_crypto.c`, `target_if_dp.c`, `target_if_ftm.c`, `target_if_direct_buf_rx_main.c`, `service_ready_util.c`, `init_cmd_api.c`, `init_event_handler.c`, `target_if_vdev_mgr_{tx,rx}_ops.c`, `target_if_scan.c`, `target_if_wifi_pos.c`: fix `ul_mu_user_info++`, `get_lut_entry` bounds, `lut_lock` init order, `process_infra_stats_event` callback check, 8B `key_rsc_ctr` copy (avoids 8B struct OOB read), DBR NULL `ring_entry`/double-free/`uint32_t i`/bounds/leaks, `mac_phy_count` OOB & `bool valid` 160/80+80 validation bug, `mem_reqs` zero-init, `abi_ver` & `num_radios == 0` div-by-zero, `wlan_vdev_get_id(tvdev)` + CSA event unregister, and `q_params`/`event_info`/refcount leaks.
- **`umac/` (`32` files):**
  - `wifi_pos/{wifi_pos_main,wifi_pos_api}.c`: widen `idx` to `uint32_t`, bounds-check `req->buf` & `offset + 4 <= req->buf_len` (`P0`), validate `caps` & `channels` (`num_ch` loop instead of `NUM_CHANNELS` `P0`), guard `tx_ops->data_req_tx`, bound `vdev_idx`, and fix `current_dwell_time_min`.
  - `regulatory/` (`8` files): bound 6GHz rule append against `MAX_REG_RULES` (`P0`), validate `ap_type`/`client_type`/`phy_id`/`num_channels`/`CH_AVOID_MAX_RANGE`, fix `0` error returns on power/freq getters & `false` on `bool` helpers, check `reg_db_parser` allocs, capture SRD status, destroy `reg_rules_lock` on error, and pre-init `*dfs_reg = DFS_UNINIT_REGION`.
  - `scan/` (`7` files): bound vendor IE OUI comparisons in `util_gen_new_ie` (`P0`), widen `extn_rem_len` to `int16_t`, validate `max_bssid <= 8` & adaptive 11r len, free dropped 6GHz beacon `scan_entry`/`scan_node`, bound 6GHz `temp_list`/`rnr_chan_info`/`hint`/`chan_list`, fix `pdev_id >= WLAN_UMAC_MAX_PDEVS`, PNO `list_idx`/`mawc` overwrite, `bool` return, `ucfg_scan_init_chanlist_params` status return, and `event_info` NULL-deref-before-check.
  - `cmn_services/` (`5` files — `wlan_crypto_global_api.c`, `wlan_mgmt_txrx_tgt_api.c`, `wlan_serialization_main.c`, `wlan_sm_engine.c`, `wlan_utility.c`): fix `P0` peer ref UAF across 8 crypto APIs, `req_key->type`/`keyix`/`keyid` OOB & IGTK/BIGTK slot corruption, MMIE underflow, RSN negative cipher shift, WAPI IE `+4` check, mgmt RX `buflen`/HT-ctrl IV/action/`psoc_ctx`/`desc_id` bounds (`P0`), serialization `error_free` OOB `pdev_q[2]` + `ser_pdev_obj` leak (`P0`) + `timer_lock` order + vdev deinit unregister, SM engine `in_state_transition` sticky lockup & `parent_state` bounds (`P0`), and `oui_size <= elem_len`.
  - `cfr/`, `cp_stats/`, `green_ap/`, `dfs/`, `mlme/vdev_mgr/` (`10` files): bound `dfs_get_nol` & PSOC NOL save/reinit to `DFS_CHAN_MAX` (`P0`), guard `nol_completed_ms >= nol_timeout_ms` underflow & `pdev_id`, fix `bangradar` `QDF_STATUS`, `!dfs` `-EINVAL`, `DFS_SET_PRI_MULTIPILER` `indata` check, deferred `radar_params` leak/dangling ptr, CFR `lut`/`cfr_current_sta_count` underflow/errno, `cp_stats_ctx_init` NULL guard, Green AP `bool` returns, `vdev_mgr_ops` `dfs_reg` init, and `peer_flush_tids_send` status propagation.

## CI & Live Device Verification (PASSED & LOCKED)
- **Live-Device Polish (`b9ab02f`):** Fixed `WCN6750` (`TARGET_TYPE_QCA6750` / `icnss2`) `pdev` init regression where `ext_svc_param->num_chainmask_tables == 0` left `table->cap_list == NULL` in `target_if_init_spectral_capability()`, plus empty-`phy_bit_map` skip in `init_deinit_populate_mac_phy_cap_ext2()` and `num_channels == 0` handling in `reg_cache_channel_freq_state()`.
- **GitHub Actions CI:** run `#50318595000` (`b9ab02f`, 2026-12-18, `16m15s`, artifact `taoyao-kernel-20261218-1500`):
  - `601` `[OK]` / **`0` `[WARN]`** in patch step; **`0` Clang 20 compiler warnings**, **`0` LLD warnings**, **`0` stack-frame warnings**.
  - **`0` leaked add-on/ThinLTO symbols** out of `80,110` decoded `kallsyms` (`cam_sync_free_user_payload` `T`, `target_if_init_spectral_capability` `T`, `init_deinit_populate_mac_phy_cap_ext2` `T`, `CONFIG_TIPC=y`).
  - **Checksums (SHA-256):**
    - AK3 Boot-Only ZIP (`19,560,332 B`, `unzip -tq` 0 errors, strictly Boot-Only): `6f23721324a14637e7c0771d8ee802c910c3bc630aa74712c896f04cebc20923`
    - `Image` (`41,005,568 B`): `9fabaf67ce6dde7f71dfcc4692951c91b463669f172d3f229cc138494d8ed0b7`
    - `config.txt` (`177,399 B`, bit-identical to Round 2): `eae0ffba0442d15c53d43ee226a01aeadeac1ec71c6fe5c2b440e25198aaf35f`
- **Live Device (`taoyao`, `#1 SMP PREEMPT Fri Dec 18 14:51:59 UTC 2026`, `Enforcing`):**
  - Verified via `r3_wifi_ok.txt` + Duck Detector Build 1200 (`duck_detector_report_CPH2691_20261218_153440.txt`): Wi-Fi `wlan0` UP, cellular `rmnet_ipa0`/`rmnet_data0..2`/`r_rmnet_data0` UP, **`0`** kernel errors (`BUG`/`Oops`/`Call trace`/`KFENCE`/`panic`/`CAM_ERR`/`SDE_ERROR`/`Timed-out`), and Duck Detector Build 1200 **`[✔ CLEAR] OK`** (`0 Danger · 0 Warning · 22 Ready`, `cos17_rkpvb` `vb_state="green" (key 8)`).
  - Fast-forward merged into `main` preserving all atomic Round 3 commits (no squash).

