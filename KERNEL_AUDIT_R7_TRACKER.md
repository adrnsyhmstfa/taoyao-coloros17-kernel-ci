# Kernel Deep Semantic Audit — Round 7 Tracker (`taoyao` / ColorOS 17)

## Baseline & Scope

| Item | Value |
|---|---|
| **Source Kernel Tree (Read-Only)** | `adrnsyhmstfa/kernel_xiaomi_taoyao` (`lineage-24.0-arunika` @ `d531f3157`, 5.4.305) |
| **Locked Round 6 Baseline** | `adrnsyhmstfa/taoyao-coloros17-kernel-ci` `main` @ `6e50468` (live-verified CI `#50430981493`, `593b49f`, `0` warnings, `0` `Call trace:`, `0` kernel fatal/err, `0` leaked `kallsyms` out of `80,150`, `CONFIG_TIPC=y`) |
| **Round 7 Branch** | `audit-r7` (isolated branch from locked `main` @ `6e50468`; do NOT merge to `main` before live-device verification) |
| **Round 7 Full Compiled Scope (Opsi B + R6 VIDC Hygiene)** | **313 / 313** remaining compiled Wi-Fi `.o` files under `drivers/staging/qcacld-3.0/` (excluding the `257` `qca-wifi-host-cmn` `.o` files locked in Round 3) across `core/hdd/` (`86 .o`), `core/mac/` (`49 .o`), `core/{cds,dp,pld,sap,sme,wma}/` (`45 .o`), `components/{pmo,target_if,tdls,cmn_services}/` (`66 .o`), and `components/{action_oui,blacklist_mgr,cp_stats,disa,dsc,fw_offload,interop_issues_ap,ipa,mlme,nan,p2p,umac,wmi}/` + `os_if/*` (`67 .o`), plus **Wave 0** VIDC log-hygiene fixes (`msm_vidc_common.c`, `msm_vidc_debug.c`, `msm_v4l2_vidc.c`) |
| **Round 7 Patch Package** | `scripts/audit_patches/r7_wave0_vidc_hygiene.py`, `r7_wave1_hdd_part1.py`, `r7_wave2_hdd_part2.py`, `r7_wave3_mac_core.py`, `r7_wave4_wma_sme_sap.py`, `r7_wave5_pmo_targetif_tdls.py`, `r7_wave6_components_osif.py` |
| **Local Verification** | *In progress* |

## Severity Classification
- **`P0` (Fatal / Critical):** Kernel panic, NULL/`ERR_PTR` deref, heap/stack/OTA-frame/WMI-TLV/`nlattr` OOB, UAF, double-free, AB-BA or spinlock/mutex/IRQ deadlock, div-by-zero, integer overflow/underflow in allocations/copies, DMA/nbuf/IPA ring corruption.
- **`P1` (High):** Memory/`qdf_nbuf`/`skb`/`wlan_objmgr` refcount leaks on reachable runtime paths, missing bounds/NUL-termination checks on userspace/cfg80211/ioctl/FW inputs, `snprintf` accumulation overflows (`scnprintf`), uninitialized stack leaks to userspace/FW, suspend/WoW/teardown races.
- **`P2` (Medium / Cold-Path):** Probe/attach/detach error-unwind leaks, log/format hygiene, unlikely error-path cleanups.

## Wave Progress

- **Total Waves:** 6 Wi-Fi waves + Wave 0 VIDC hygiene
- **Completed Waves:** *In progress*
- **Target Compiled Wi-Fi Files:** **313** (`drivers/staging/qcacld-3.0/`)

| Wave | Target Scope | Compiled `.o` | Status | Files Fixed | Hunks | Patch Module | Local Verification |
|---|---|---:|---|---:|---:|---|---|
| **R7-Wave 0** | VIDC Log Hygiene (`msm_vidc_common.c` decoder-only `VP9_LEVEL`, `msm_vidc_debug.c` & `msm_v4l2_vidc.c` `!CONFIG_DEBUG_FS` guard) | 3 (follow-up) | `[x]` Done | 3 | 5 | `scripts/audit_patches/r7_wave0_vidc_hygiene.py` | 2× idempotent · Clang scratch `3/3 .o` (`0` err / `0` warn) |
| **R7-Wave 1** | `core/hdd/` Part 1 (`wlan_hdd_active_tos.c`..`wlan_hdd_station_info.c`) | 43 | `[~]` Auditing | — | — | `scripts/audit_patches/r7_wave1_hdd_part1.py` | Pending |
| **R7-Wave 2** | `core/hdd/` Part 2 (`wlan_hdd_stats.c`..`wlan_hdd_wowl.c`) | 43 | `[~]` Auditing | — | — | `scripts/audit_patches/r7_wave2_hdd_part2.py` | Pending |
| **R7-Wave 3** | `core/mac/` (`dph`/`pe`/`lim`/`sch`/`sys`/`cfg` — 802.11 management frame parser & FSM) | 49 | `[~]` Auditing | — | — | `scripts/audit_patches/r7_wave3_mac_core.py` | Pending |
| **R7-Wave 4** | `core/{cds,dp,pld,sap,sme,wma}/` (WMI FW handlers, SME/CSR, CDS, DP/TXRX, SAP, PLD) | 45 | `[~]` Auditing | — | — | `scripts/audit_patches/r7_wave4_wma_sme_sap.py` | Pending |
| **R7-Wave 5** | `components/{pmo,target_if,tdls,cmn_services}/` (PMO WoW/offload, Target IF, TDLS, Policy/IF Mgr) | 66 | `[~]` Auditing | — | — | `scripts/audit_patches/r7_wave5_pmo_targetif_tdls.py` | Pending |
| **R7-Wave 6** | Remaining `components/*` (incl. `ipa`, `mlme`, `p2p`, `nan`, `dsc`, `umac`, `wmi`, `fw_offload`) + all `os_if/*` | 67 | `[~]` Auditing | — | — | `scripts/audit_patches/r7_wave6_components_osif.py` | Pending |
