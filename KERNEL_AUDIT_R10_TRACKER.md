# Kernel Deep Semantic Audit — Round 10 Tracker (`taoyao` / ColorOS 17)

## Baseline & Scope

| Item | Value |
|---|---|
| **Source Kernel Tree (Read-Only)** | `adrnsyhmstfa/kernel_xiaomi_taoyao` (`lineage-24.0-arunika` @ `d531f3157`, 5.4.305) |
| **Locked Round 9 Baseline** | `adrnsyhmstfa/taoyao-coloros17-kernel-ci` `main` @ `f4849c8` (live-verified CI `#50467607948`, `ca19566`, `0` warnings, `0` `Call trace:`, `0` leaked `kallsyms` out of `80,213`, `CONFIG_TIPC=y`) |
| **Round 10 Branch** | `audit-r10` (branched from locked Round 9 `f4849c8`, preserving atomic per-wave commits) |
| **Round 10 Full Compiled Scope (Full `techpack/camera/`)** | **140 / 140** compiled camera `.o` files under `techpack/camera/` (`132,108 LOC`): `camera_main` (`1 .o`), `cam_core` (`4 .o`), `cam_req_mgr` (`7 .o`), `cam_sync` (`2 .o`), `cam_smmu` (`1 .o`), `cam_utils` (`8 .o`), `cam_cdm` (`6 .o`), `cam_cpas` (`5 .o`), `cam_cust` (`7 .o`), `cam_sensor_module` (`27 .o`), `cam_isp` (`44 .o`, split 3A/3B `26 + 18`), `cam_icp` (`13 .o`), `cam_jpeg` (`9 .o`), `cam_lrme` (`6 .o`) — preserving all prior R1–R2 `COS17_*` patches |
| **Round 10 Patch Package** | `scripts/audit_patches/r10_wave1a_core_req_sync_smmu.py`, `r10_wave1b_cdm_cpas_cust.py`, `r10_wave2_sensor_module.py`, `r10_wave3a_isp_core_csid_sfe.py`, `r10_wave3b_isp_vfe.py`, `r10_wave4_icp_jpeg_lrme.py` |
| **Local Verification** | Pass 1 `BASE_P1: 1,331 [OK]` / `0 [WARN]` / `0 [ERR]`, `CAM_P1: 129 [OK]` / `0 [WARN]` / `0 [ERR]`; Pass 2 100% bit-identical (`SHA1 == SHA2` across `1,154` files); Clang scratch `140/140 .o` + `techpack/camera/built-in.a` built with `0` errors & `0` warnings; hazard scan `CLEAN`; `kernel_xiaomi_taoyao` untouched (`0` dirty files) |
| **CI & Live Verification** | *Pending GitHub Actions CI run on `audit-r10` and live physical `taoyao` boot test* |

## Severity Classification
- **`P0` (Fatal / Critical):** Kernel panic, NULL/`ERR_PTR` deref, direct userspace pointer deref, heap/stack/packet/CDM/IO/ioctl/firmware/DMA OOB, UAF, double-free, type confusion, mutex/spinlock/workqueue deadlock, AB-BA deadlock, div-by-zero, integer overflow/underflow in allocations/copies/offsets, uninitialized lock/list races.
- **`P1` (High):** Memory/ION/DMA-BUF/SMMU/clk/regulator/`of_node`/IRQ/`devm` refcount leaks on reachable runtime paths, missing bounds/NUL-termination checks on userspace/FW/DT inputs, `snprintf` accumulation overflows (`scnprintf`), uninitialized stack leaks to userspace/HW, `!CONFIG_DEBUG_FS` init failures.
- **`P2` (Medium / Cold-Path):** Probe/unbind/remove teardown ordering & leaks, log/format-specifier bugs, unlikely error-path cleanups.

## Wave Progress

- **Total Waves:** 6 parallel camera waves (**`6 / 6` waves complete**)
- **Audited Compiled Camera Objects:** **140 / 140** (`techpack/camera/`: `12` CLEAN, `128` FIXED)
- **Total Round 10 Fixes:** **`128` source files / `1,355` anchor hunks**

| Wave | Target Scope | Compiled `.o` | Status | Files Fixed | Hunks | Patch Module | Local Verification |
|---|---|---:|---|---:|---:|---|---|
| **R10-Wave 1A** | `camera_main`, `cam_core`, `cam_req_mgr`, `cam_sync`, `cam_smmu`, `cam_utils` | 23 (`2` clean) | `[x]` Done | 21 | 258 | `scripts/audit_patches/r10_wave1a_core_req_sync_smmu.py` | 2× idempotent · Clang `23/23 .o` (`0` err / `0` warn) |
| **R10-Wave 1B** | `cam_cdm`, `cam_cpas`, `cam_cust` | 18 (`0` clean) | `[x]` Done | 18 | 194 | `scripts/audit_patches/r10_wave1b_cdm_cpas_cust.py` | 2× idempotent · Clang `18/18 .o` (`0` err / `0` warn) |
| **R10-Wave 2** | `cam_sensor_module/*` (sensor, actuator, OIS, CCI, CSIPHY, EEPROM, flash, res_mgr, I2C/SPI, util) | 27 (`0` clean) | `[x]` Done | 27 | 217 | `scripts/audit_patches/r10_wave2_sensor_module.py` | 2× idempotent · Clang `27/27 .o` (`0` err / `0` warn) |
| **R10-Wave 3A** | `cam_isp` core, `ife_hw_mgr`, `packet_parser`, `tasklet_util`, `irq_controller`, `csid`, `sfe`, `top_tpg` | 26 (`4` clean) | `[x]` Done | 22 | 257 | `scripts/audit_patches/r10_wave3a_isp_core_csid_sfe.py` | 2× idempotent · Clang `26/26 .o` (`0` err / `0` warn) |
| **R10-Wave 3B** | `cam_isp` `vfe_hw` (VFE core/dev/soc, `vfe_bus`, `vfe_top` CAMIF/RDI/FE) | 18 (`2` clean) | `[x]` Done | 16 | 246 | `scripts/audit_patches/r10_wave3b_isp_vfe.py` | 2× idempotent · Clang `18/18 .o` (`0` err / `0` warn) |
| **R10-Wave 4** | `cam_icp` (`13 .o`), `cam_jpeg` (`9 .o`), `cam_lrme` (`6 .o`) | 28 (`4` clean) | `[x]` Done | 24 | 183 | `scripts/audit_patches/r10_wave4_icp_jpeg_lrme.py` | 2× idempotent · Clang `28/28 .o` (`0` err / `0` warn) |
| **Total** | **Full `techpack/camera/` (`140/140 .o`)** | **140** | **`[x]` Local Pass** | **128** | **1,355** | **6 modules wired in `__init__.py`** | **`140/140 .o` (`0` err / `0` warn) · `SHA1==SHA2`** |

## Highlighted Critical (`P0`) Fixes Across Round 10
- **Wave 1A (`camera_main`/`cam_core`/`cam_req_mgr`/`cam_sync`/`cam_smmu`/`cam_utils` — 23 `.o`, 21 files / 258 hunks):** Fixed `cam_smmu_api.c` wrong free of global `cb_info` in `cb_component_bind`, PF worker lock/snapshot, `HANDLE_INIT` race, and 6× `of_node_put(child_node)`; fixed `cam_mem_mgr.c` AB-BA lock order, refcount underflow, and `tbl.dentry` reset; fixed `cam_sync.c` NULL workqueue / `sync_id` bounds / `destroy_workqueue` ordering; fixed `cam_req_mgr_dev.c` `LINK` rollback and `kmem_cache_destroy` ordering; fixed `cam_context.c` / `cam_context_utils.c` `skip_free_req` rollback & flush bounds; fixed `cam_soc_util.c` `SIZE_MAX` DMI overflow & idempotent MMIO release.
- **Wave 1B (`cam_cdm`/`cam_cpas`/`cam_cust` — 18 `.o`, 18 files / 194 hunks):** Fixed `cam_custom_context.c` unconditional `custom_ctx = NULL` deref & `cam_mem_put_cpu_buf` leak; fixed `cam_cdm_util.c` DWORD-vs-byte OOB/underflow & `cam_cdm_hw_core.c` `&&`→`||` BL length bug + 32-bit `len + offset` overflow; fixed `cam_cdm_core_common.c` `hw_mutex` UAF/AB-BA ordering & inverted `cam_cdm_acquire` OOB; fixed `cam_cpas_hw.c` `client_mutex[-1]` OOB, `camnoc_bus_width` div-by-0, & unused `ahb_cleanup` label; fixed `cam_custom_hw_mgr.c` `cam_mem_put_cpu_buf` underflow & wrong event IDs.
- **Wave 2 (`cam_sensor_module/*` — 27 `.o`, 27 files / 217 hunks):** Fixed `cam_eeprom_dev.c` `e_ctrl` vs `v4l2_subdev` type confusion & missing `spi_set_drvdata`; fixed `cam_cci_core.c` `uint8_t data[12]` stack overflow, div-by-0, & `cam_cci_soc.c` 4× `of_find_node_by_name` `of_node_put` UAF; fixed `cam_ois_dev.c` uninit list heads/mutex; fixed `cam_sensor_util.c` pre-validation `pwr_cmd` & `cam_cmd_conditional_wait` OOB; fixed `cam_sensor_spi.c`/`qup_i2c.c` div-by-0 & overflow guards; fixed `cam_flash_core.c` `device_hdl != -1` typo; fixed `cam_res_mgr.c` `num_shared_gpio > 0` & `need_free` guards.
- **Wave 3A (`cam_isp` core/`ife_hw_mgr`/`csid`/`sfe`/`top_tpg` — 26 `.o`, 22 files / 257 hunks):** Fixed `cam_isp_packet_parser.c` dual stripe & IO offset OOB; fixed `cam_ife_hw_mgr.c` `ctx->base[i].idx` OOB, `BW_CONFIG` copy clamp, `start_hw` deadlock/`atomic_dec_if_positive`, `put_res` label, & `cam_isp_blob_fe_update` size sync; fixed `cam_ife_csid_core.c` 2× register dump overflow & `num_valid_vc_dt` OOB; fixed `cam_sfe_bus_wr.c` deinit heap OOB & `print_dimensions` type confusion; fixed `cam_sfe_top.c` `top_priv` type confusion; fixed `cam_tasklet_util.c` & `cam_irq_controller.c` lock/UAF issues.
- **Wave 3B (`cam_isp` `vfe_hw` — 18 `.o`, 16 files / 246 hunks):** Fixed SM7325-active `cam_vfe_bus_ver3.c` deinit heap slab OOB & wrong `buf_done_controller` unsubscribe; fixed SM7325-active `cam_vfe_top_ver3.c` `res_type` vs `res_id` type confusion & heap OOB; fixed SM7325-active `cam_vfe_camif_lite_ver3.c` infinite loop at `dump_lcr:` & RDI1 offsets; fixed `cam_vfe_camif_lite_ver2.c`, `cam_vfe_camif_ver2.c`, & `cam_vfe_bus_rd_ver1.c` `res_priv` casts; fixed `cam_vfe_bus_ver2.c` RDI3 off-by-1 & `cam_vfe_core.c` spinlock-deinit bug.
- **Wave 4 (`cam_icp`/`cam_jpeg`/`cam_lrme` — 28 `.o`, 24 files / 183 hunks):** Fixed `cam_icp_hw_mgr.c` 4× BSS overflow (`256`→`1024` words) & async stack-UAF/uninit DMA leaks; fixed `hfi.c` `READ_ONCE` queue header/index/size bounds & `readl_poll_timeout`; fixed `a5_core.c` ELF32 phdr validation; fixed `cam_jpeg_hw_mgr.c` double `mutex_unlock`, unlocked `free_req_list`, & `err_requeue_req` deinit; fixed `cam_lrme_hw_core.c` 2× dump overflow & `<=` off-by-1 OOB; fixed `cam_lrme_hw_soc.c` C90 `cpas_rc` declaration & always-stop CPAS.
