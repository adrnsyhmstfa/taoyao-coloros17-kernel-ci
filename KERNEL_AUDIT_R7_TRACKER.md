# Kernel Deep Semantic Audit — Round 7 Tracker (`taoyao` / ColorOS 17)

## Baseline & Scope

| Item | Value |
|---|---|
| **Source Kernel Tree (Read-Only)** | `adrnsyhmstfa/kernel_xiaomi_taoyao` (`lineage-24.0-arunika` @ `d531f3157`, 5.4.305) |
| **Locked Round 6 Baseline** | `adrnsyhmstfa/taoyao-coloros17-kernel-ci` `main` @ `6e50468` (live-verified CI `#50430981493`, `593b49f`, `0` warnings, `0` `Call trace:`, `0` kernel fatal/err, `0` leaked `kallsyms` out of `80,150`, `CONFIG_TIPC=y`) |
| **Round 7 Branch** | `audit-r7` (isolated branch from locked `main` @ `6e50468`; do NOT merge to `main` before live-device verification) |
| **Round 7 Full Compiled Scope (Opsi B + R6 VIDC Hygiene)** | **313 / 313** remaining compiled Wi-Fi `.o` files under `drivers/staging/qcacld-3.0/` (excluding the `257` `qca-wifi-host-cmn` `.o` files locked in Round 3) across `core/hdd/` (`86 .o`), `core/mac/` (`49 .o`), `core/{cds,dp,pld,sap,sme,wma}/` (`45 .o`), `components/{pmo,target_if,tdls,cmn_services}/` (`66 .o`), and `components/{action_oui,blacklist_mgr,cp_stats,disa,dsc,fw_offload,interop_issues_ap,ipa,mlme,nan,p2p,umac,wmi}/` + `os_if/*` (`67 .o`), plus **Wave 0** VIDC log-hygiene fixes (`msm_vidc_common.c`, `msm_vidc_debug.c`, `msm_v4l2_vidc.c`) |
| **Round 7 Patch Package** | `scripts/audit_patches/r7_wave0_vidc_hygiene.py`, `r7_wave1_hdd_part1.py`, `r7_wave2_hdd_part2.py`, `r7_wave3_mac_core.py`, `r7_wave4_wma_sme_sap.py`, `r7_wave5_pmo_targetif_tdls.py`, `r7_wave6_components_osif.py` |
| **Local Verification** | Pass 1 `1,099 [OK]` / `0 [WARN]` / `0 [ERR]`; Pass 2 100% bit-identical (`SHA1 == SHA2` across `898` files); Clang scratch `316/316 .o` (`313/313` `qcacld-3.0` + `3/3` VIDC) built with `0` errors & `0` warnings; `kernel_xiaomi_taoyao` untouched (`0` dirty files) |
| **CI Verification** | *Pending GitHub Actions run on `audit-r7`* |

## Severity Classification
- **`P0` (Fatal / Critical):** Kernel panic, NULL/`ERR_PTR` deref, heap/stack/OTA-frame/WMI-TLV/`nlattr` OOB, UAF, double-free, AB-BA or spinlock/mutex/IRQ deadlock, div-by-zero, integer overflow/underflow in allocations/copies, DMA/nbuf/IPA ring corruption.
- **`P1` (High):** Memory/`qdf_nbuf`/`skb`/`wlan_objmgr` refcount leaks on reachable runtime paths, missing bounds/NUL-termination checks on userspace/cfg80211/ioctl/FW inputs, `snprintf` accumulation overflows (`scnprintf`), uninitialized stack leaks to userspace/FW, suspend/WoW/teardown races.
- **`P2` (Medium / Cold-Path):** Probe/attach/detach error-unwind leaks, log/format hygiene, unlikely error-path cleanups.

## Wave Progress

- **Total Waves:** 6 Wi-Fi waves + Wave 0 VIDC hygiene (**`7 / 7` waves complete**)
- **Audited Compiled Wi-Fi Objects:** **313 / 313** (`drivers/staging/qcacld-3.0/`: `116` CLEAN, `197` `.c` + `1` `.h` FIXED) + **3 / 3** VIDC follow-up (`3` FIXED)
- **Total Round 7 Fixes:** **`201` source files / `1,051` anchor hunks**

| Wave | Target Scope | Compiled `.o` | Status | Files Fixed | Hunks | Patch Module | Local Verification |
|---|---|---:|---|---:|---:|---|---|
| **R7-Wave 0** | VIDC Log Hygiene (`msm_vidc_common.c` decoder-only `VP9_LEVEL`, `msm_vidc_debug.c` & `msm_v4l2_vidc.c` `!CONFIG_DEBUG_FS` guard) | 3 (follow-up) | `[x]` Done | 3 | 5 | `scripts/audit_patches/r7_wave0_vidc_hygiene.py` | 2× idempotent · Clang `3/3 .o` (`0` err / `0` warn) |
| **R7-Wave 1** | `core/hdd/` Part 1 (`wlan_hdd_active_tos.c`..`wlan_hdd_station_info.c`) | 43 (`10` clean) | `[x]` Done | 33 | 138 | `scripts/audit_patches/r7_wave1_hdd_part1.py` | 2× idempotent · Clang `43/43 .o` (`0` err / `0` warn) |
| **R7-Wave 2** | `core/hdd/` Part 2 (`wlan_hdd_stats.c`..`wlan_hdd_wowl.c`) | 43 (`27` clean) | `[x]` Done | 16 | 125 | `scripts/audit_patches/r7_wave2_hdd_part2.py` | 2× idempotent · Clang `43/43 .o` (`0` err / `0` warn) |
| **R7-Wave 3** | `core/mac/` (`dph`/`pe`/`lim`/`sch`/`sys` — 802.11 management frame parser & FSM) | 49 (`17` clean) | `[x]` Done | 32 | 178 | `scripts/audit_patches/r7_wave3_mac_core.py` | 2× idempotent · Clang `49/49 .o` (`0` err / `0` warn) |
| **R7-Wave 4** | `core/{cds,dp,pld,sap,sme,wma}/` (WMI FW handlers, SME/CSR, CDS, DP/TXRX, SAP, PLD) | 45 (`7` clean) | `[x]` Done | 38 | 233 | `scripts/audit_patches/r7_wave4_wma_sme_sap.py` | 2× idempotent · Clang `45/45 .o` (`0` err / `0` warn) |
| **R7-Wave 5** | `components/{pmo,target_if,tdls,cmn_services}/` (PMO WoW/offload, Target IF, TDLS, Policy/IF Mgr) | 66 (`28` clean) | `[x]` Done | 39 (`38.c+1.h`) | 186 | `scripts/audit_patches/r7_wave5_pmo_targetif_tdls.py` | 2× idempotent · Clang `66/66 .o` (`0` err / `0` warn) |
| **R7-Wave 6** | Remaining `components/*` (`action_oui`, `blm`, `cp_stats`, `disa`, `dsc`, `fw_offload`, `interop_issues_ap`, `ipa`, `mlme`, `nan`, `p2p`, `umac`, `wmi`) + all `os_if/*` | 67 (`27` clean) | `[x]` Done | 40 | 186 | `scripts/audit_patches/r7_wave6_components_osif.py` | 2× idempotent · Clang `67/67 .o` (`0` err / `0` warn) |
| **Total** | **Wave 0 VIDC + Full `qcacld-3.0` (`313/313 .o`)** | **316** | **`[x]` Local Pass** | **201** | **1,051** | **7 modules wired in `__init__.py`** | **`316/316 .o` (`0` err / `0` warn) · `SHA1==SHA2`** |

## Highlighted Critical (`P0`) Fixes Across Round 7
- **Wave 1 & Wave 2 (`core/hdd/` — 86 `.o`, 49 files / 263 hunks):** Fixed assoc/reassoc IE heap overflow & ESE beacon report stack overflow/infinite loop (`wlan_hdd_assoc.c`), peer stats stride OOB & WMA double-free/roam SKB UAF (`wlan_hdd_stats.c`), TWT SKB UAF/double-frees & integer overflows (`wlan_hdd_twt.c`), WEXT/ioctl/cfg80211/hostapd/sysfs bounds, NULL `wdev->netdev` derefs, and `tx_rx`/`wmm`/`wowl` safety.
- **Wave 3 (`core/mac/` — 49 `.o`, 32 files / 178 hunks):** Fixed remote OTA 1B OOB & `uint8_t`/`uint16_t` length underflows in `dot11f.c` & `parser_api.c`, remote OTA stack overflow & heap OOB/leak in `rrm_api.c`, remote OTA 202B stack OOB + GTK/IGTK heap overflow in `lim_process_fils.c`, remote OTA TPE `vdev_mlme` heap overflow in `lim_process_sme_req_messages.c`, guaranteed 18B MSCS heap overflow in `lim_send_management_frames.c`, LFR3 roam beacon 12B OOB read in `lim_api.c`, `parsedAssocReq` & `limAssocResponseData` UAF/double-frees, and OTA TSPEC div-by-zero in `lim_admit_control.c`.
- **Wave 4 (`core/{cds,dp,pld,sap,sme,wma}/` — 45 `.o`, 38 files / 233 hunks):** Fixed DP FISA div-by-zero & `INVALID_NAPI` OOB spinlock (`dp_fisa_rx.c`), FST CMEM event hang/bounds (`dp_rx_fst.c`), SAP ACL/channel-selection off-by-one OOB (`sap_ch_select.c`, `sap_fsm.c`), WMA triangular `peer_stats += j` OOB & `data[-1]` underflow (`wma_utils.c`), raw pointer TLV arithmetic replaced with TLV-validated fields (`wma_features.c`, `wma_main.c`), CSA wrapper `uint8_t` wrap, roam stats TLV overflow (`wma_scan_roam.c`), SME global-lock deadlock & PLM/SAE/PMKID stack OOB (`sme_api.c`), CSR RSN IE UAF (`csr_util.c`), double-free in `csr_api_scan.c`, and roam sync OOB/underflow/key-wipe (`csr_api_roam.c`).
- **Wave 5 (`components/{cmn_services,pmo,target_if,tdls}/` — 66 `.o`, 39 files / 186 hunks):** Fixed Policy Manager `qdf_conc_list_lock` deadlock (`wlan_policy_mgr_get_set_utils.c`), concurrency array OOB (`2 * MAX_NUMBER_OF_CONC_CONNECTIONS`), `nan_sap_conc_work` lifecycle & `psoc_open` double-destroy, PMO WoW div-by-zero & MC/NS/LPHB/GTK bounds, Target IF CP stats double-free & peer ref leak, and TDLS SKB double-free (`wlan_tdls_tgt_api.c`), `vdev` UAF/refcount underflow (`wlan_tdls_cmds_process.c`), NULL `set_mode->vdev`, serialization deadlock (`wlan_tdls_mgmt.c`), and locked CT table bounds (`wlan_tdls_ct.c`).
- **Wave 6 (`components/*` + `os_if/*` — 67 `.o`, 40 files / 186 hunks):** Fixed 6 guaranteed-NULL `msg_ex->name` derefs, `session_id` OOB & `tx_ref_cnt` race in `wlan_ipa_core.c`, `rt_debug_lock` destroy-before-timer-stop (`wlan_ipa_stats.c`), 3 `psoc_cp_stats_priv` lock deadlocks (`wlan_cp_stats_mc_ucfg_api.c`), TOCTOU heap OOB (`wlan_cp_stats_mc_tgt_api.c`), NAN spinlock double-unlock & `vdev` UAF/leak (`nan_ucfg_api.c`), P2P_DEVICE NULL `wdev->netdev` crashes (`os_if_nan.c`, `wlan_cfg80211_p2p.c`, `wlan_cfg80211_tdls.c`), `sizeof(params->he_6ghz_capa)` pointer-size overflow (`wlan_cfg80211_tdls.c`), swapped `disable_rso` args (`wlan_cm_roam_api.c`), spurious `vdev` ref release (`wlan_cm_tgt_if_tx_api.c`), and WMI roam TLV clamping (`wmi_unified_roam_tlv.c`).
