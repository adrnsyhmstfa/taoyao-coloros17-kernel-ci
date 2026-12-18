# Kernel Bug Audit & Fix Tracker (`taoyao` / ColorOS 17)

## Baseline & Scope

| Item | Value |
|---|---|
| **Source Kernel Tree (Read-Only)** | `adrnsyhmstfa/kernel_xiaomi_taoyao` (`lineage-24.0-arunika` @ `d531f3157`, 5.4.305) |
| **CI / Patch Repository** | `adrnsyhmstfa/taoyao-coloros17-kernel-ci` (`main`) |
| **Audit Starting Commit** | `199352c` (post-`f504817`, green CI run `#50044825045`) |
| **Compiled Kernel Scope (`taoyao_defconfig`)** | **3,860** compiled `.c` files across **127** active folders (minus `b78bc02` disabled configs) |
| **Baseline Verification (`4a13e1d..199352c`)** | ✅ **PASSED** — 2× `apply_cos17_patches.py` idempotent (`0` second-pass diffs); **107/107** active modified `.o` targets compiled with Clang (`RC=0`, `0` warnings/errors). Note: `ol_tx_hl.c` and `ol_txrx.c` patched earlier are not compiled in `taoyao` (`wifi3.0` path active). |
| **Audit Modular Package** | `scripts/audit_patches/` (invoked at end of `patch_driver_safety_fixes()` in `scripts/apply_cos17_patches.py`) |

## Bug Classes Audited (15 Classes)

1. `IS_ERR` vs `NULL` mismatch (`devm_ioremap_resource`, `devm_clk_get`, `of_icc_get`, `devm_regmap_init*`, `iio_channel_get`, `regulator_get`, `kthread_*`, `dma_buf_get`, `gpiod_get`, `phy_get`, `reset_control_get`, `qcom_smem_get`, `iommu_domain_alloc`, `class_create`, `device_create`, `debugfs_*` vs `kzalloc`/`kmalloc`/`vzalloc`/`ioremap`/`devm_ioremap`)
2. `pm_runtime_get_sync()` refcount leaks on error paths
3. `list_for_each_entry()` OOB cursor dereference / NULL check after loop; unsafe `list_del`/`kfree` inside non-`_safe` loops
4. `copy_from_user()` / `copy_to_user()` `< 0` checks, unchecked calls, uninitialized stack info leaks
5. Unsigned variables (`u8`/`u16`/`u32`/`u64`/`size_t`/`unsigned`) tested `< 0`
6. Signed `int` indices from ioctl/sysfs/userspace/IPC missing `< 0` lower-bound validation
7. Unsafe `snprintf`/`vsnprintf` accumulation (`+= snprintf`), unbounded `sprintf`/`strcpy`/`strcat`, missing NUL termination, sysfs `PAGE_SIZE` overflow
8. `mutex_lock` / `spin_lock` leaks on early `return`/`goto`, double-lock deadlocks, sleepable calls inside spinlock
9. Missing NULL checks after allocators (`kzalloc`/`kmalloc`/`kcalloc`/`vzalloc`/`devm_kzalloc`/`kstrdup`/`kmemdup`/`alloc_skb`) & dereference-before-NULL checks
10. Error paths returning stale `rc = 0` / `ret = 0`
11. Use-after-free & double-free bugs
12. Integer overflow / unsigned underflow in packet length or buffer size calculations
13. Resource/refcount leaks (`of_parse_phandle`, `of_find_node_*`, `dma_buf_get`, `clk_prepare_enable`)
14. `%px` KASLR pointer leaks & world-writable (`0666`/`0777`) sysfs/procfs/debugfs permissions
15. Logic errors (`x != A || x != B` tautologies, `sizeof(ptr)` instead of `sizeof(*ptr)`, `!x & MASK` precedence, ignored fallible returns)

## Pre-Tracker Historical Baseline (`99cb184..199352c`)

Prior to this tracker (`199352c`), 139 unique files were patched in `scripts/apply_cos17_patches.py` (including haptic bounds `99cb184`, `mi_disp` bounds/NUL `3c84223`/`d165b6d`, `goodix_fod` `d76364e`, `goodix_9916` `b4687f1`/`f0af219`/`dde8008`, `focaltech_3680`/`xiaomi_touch` `089e9d4`/`dde8008`, `qti_nfc` `4e13c4c`, `qti_battery_charger`/`mi_thermal` `0f1646b`, `tfa9874`/ASoC/Audio mutex & bounds `4a13e1d`/`042cafe`/`d11d41e`/`de8ac06`/`3bb1569`/`019f3b2`/`a069e8d`/`48bc88b`/`bd7db05`/`199352c`, Display mutex/`IS_ERR`/NULL `74dc4da`/`72b759a`/`286da6e`/`de8ac06`/`a069e8d`/`1a30ec4`, Camera `copy_from_user`/mutex/`cam_smmu`/clk/eeprom/icp `5662124`/`0bbb88c`/`7eab709`/`be3801d`/`c6d935f`/`09d0a35`/`4a2729a`, SoC/PCI/USB/CVP/Crypto/UFS/GPU/WLAN `8b6f8ec`/`955ecdd`/`7577b6c`/`468378c`/`e913fd4`/`2e87540`/`a1f8681`/`ad8001c`/`cd45b97`/`c4a39c3`/`6de5ae4`/`a069e8d`/`19e17a5`/`48bc88b`/`1a30ec4`/`0dcb1ca`/`199352c`). All audit work below audits **remaining and unpatched code post-`199352c`** without duplicating prior fixes.

---

## Master Folder Progress

- **Total Folders:** 127 (Tier 1: 7, Tier 2: 69, Tier 3: 38, Tier 4: 13)
- **Audited Folders:** 127 / 127 (100.0%)
- **Audited Compiled `.c` Files:** 3,860 / 3,860 (100.0%)
- **New Bugs Fixed (Post-`199352c`):** 220

### Tier 1 — `techpack/*` (Wave 1)

| Folder | Compiled `.c` | Pre-`199352c` Patched | Status | Bugs Fixed (New) | Commit | Notes |
|---|---:|---:|---|---:|---|---|
| `techpack/stub` | 1 | 0 | `[x]` Clean | 0 | `4cad048` | Full manual read of `stub.c` (empty stub only) |
| `techpack/datarmnet` | 13 | 1 | `[x]` Fixed | 8 | `47c9d29` | `rmnet_genl` div0 & skb leak, `rmnet_descriptor` ack OOB/NULL deinit, `rmnet_config` RCU teardown/err leak, `rmnet_handlers` & `rmnet_map_data` u16 underflows, `rmnet_map_command` bounds (13/13 `.o` OK) |
| `techpack/video` | 19 | 1 | `[x]` Fixed | 7 | `63bec7e` | `hfi_common` ioremap rc=0 & `__handle_reset_clk` ERR_PTR/rc=0, `res_parse` `of_parse_phandle` NULL/`of_node_put`/`cb_lock`, `msm_vidc_common` `dpb_extra_binfo` leak & `!inst` order, `msm_vidc_debug` EINVAL fallthrough (19/19 `.o` OK) |
| `techpack/dataipa` | 49 | 1 | `[x]` Fixed | 10 | `619baff` | `ipa_wdi3_i` ioremap NULL+leak, `ipa.c` `log_buffer[0]` OOM/RM ioctl refcount leak/compat copy, `ipa_odl` & `rmnet_ipa` stack leaks/copy_to_user, `ipa_gsb` skb bounds, `ipa_flt`/`ipa_wigig_i` neg index, `ipa_qmi_service` OOM leak (8/8 modified `.o` OK, 49/49 AST pass) |
| `techpack/audio` | 128 | 23 | `[x]` Fixed | 6 | `34dc96d` | `msm-cdc-supply` `of_node_put(regulator_node)`, `lahaina` `int dev_num` check, `q6lsm` deref before NULL check, `audio_wmapro` `\|\|`->`&&` `asfpacketlength`, `q6afe` 2x `clk_src_name` empty checks (5/5 modified `.o` OK, 128/128 AST pass) |
| `techpack/display` | 137 | 23 | `[x]` Fixed | 18 | `45ad5e5` | `dsi_panel` DSC overlap & `!panel` order, `sde_hw_intf`/`pingpong`/`vdc` NULL order, `sde_vm_common` `ERR_PTR(-ENOMEM)`, `sde_hw_reg_dma_v1` `ctl->idx`, `sde_kms` bool check & DT puts, `dp_debug`/`sde_dbg_evtlog` `scnprintf`, `dp_audio`/`dsi_display`/`dsi_pwr`/`msm_drv` DT/dev refcount fixes (13/13 modified `.o` OK, 137/137 AST pass) |
| `techpack/camera` | 140 | 15 | `[x]` Fixed | 18 | `7e91bdc` | `cam_actuator`/`ois`/`sensor` NULL order, `cam_ife_csid_core` VC/DT overlap, `cam_isp_dev`/`sfe_top`/`ois_dev`/`soc_util` `-ENOMEM` + cleanup, `cam_cpas_soc` `of_node_put` + `cell-index` bounds, `cam_smmu_api` OOB cursor, `cam_ife_hw_mgr` `deinit`, bus signed `rm/wm_idx` (14/14 modified `.o` OK, 140/140 AST pass) |

### Tier 2 — Qualcomm / Xiaomi / Android / Staging Drivers (Waves 2–3)

| Folder | Compiled `.c` | Pre-`199352c` Patched | Status | Bugs Fixed (New) | Commit | Notes |
|---|---:|---:|---|---:|---|---|
| `drivers/nfc/qti` | 2 | 2 | `[x]` Clean | 0 | `9012d15` | Static scan `0` hits + full 2/2 Clang extra AST pass clean |
| `drivers/slimbus` | 3 | 2 | `[x]` Clean | 0 | `9012d15` | `slimbus.c` `LIST_CURSOR_OOB` cursor unused post-loop + 3/3 Clang extra AST pass clean |
| `drivers/android` | 4 | 1 | `[x]` Clean | 0 | `9012d15` | `binder`/`binder_alloc`/`binderfs` lock/OOM/`copy_from_user` audited + 4/4 Clang AST pass clean |
| `drivers/crypto/msm` | 5 | 1 | `[x]` Fixed | 2 | `70d4653` | `qce50.c` set `*rc = -ENOMEM` on `iovec_vmem` & `dummyreq_in_buf` OOM in `qce_open` (1/1 modified `.o` OK, 5/5 AST pass) |
| `drivers/power/reset` | 3 | 0 | `[x]` Clean | 0 | `9012d15` | Static scan `0` hits + full 3/3 Clang extra AST pass clean |
| `drivers/power/supply` | 7 | 1 | `[x]` Clean | 0 | `9012d15` | `power_supply_sysfs.c` bounded `PAGE_SIZE` formatting audited + 7/7 Clang AST pass clean |
| `drivers/char` | 8 | 1 | `[x]` Fixed | 1 | `92257d2` | `rdbg.c` `qcom_smem_get()` `ERR_PTR` handled via `IS_ERR_OR_NULL` with `PTR_ERR` propagation (1/1 modified `.o` OK, 8/8 AST pass) |
| `drivers/misc` | 6 | 1 | `[x]` Fixed | 1 | `ae9ac70` | `qseecom.c` compare `uint32_t clk_access_cnt == UINT_MAX` instead of unreachable `ULONG_MAX` in `__qseecom_enable_clk` (1/1 modified `.o` OK, 6/6 AST pass) |
| `drivers/interconnect/qcom` | 7 | 1 | `[x]` Fixed | 1 | `980e2fc` | `bcm-voter.c` release `of_parse_phandle` node refcount via `of_node_put(node)` in `of_bcm_voter_get` (1/1 modified `.o` OK, 7/7 AST pass) |
| `drivers/scsi/ufs` | 10 | 1 | `[x]` Fixed | 2 | `bc5c9cc` | `ufs-qcom.c` `of_node_put(group_node)` on 4 early breaks + `goto out_vote_err` freeing prior `qcg->votes` on error/OOM in `ufs_qcom_qos_init` (1/1 modified `.o` OK, 10/10 AST pass) |
| `drivers/input/fingerprint` | 3 | 2 | `[x]` Clean | 0 | `9012d15` | `CONFIG_FINGERPRINT_FP_VREG_CONTROL` inactive + `gf_spi.c` audited + 3/3 Clang AST pass clean |
| `drivers/input/misc` | 5 | 2 | `[x]` Fixed | 1 | `9c34b08` | `aw8624.c` replace tautological `aw8624_ram_data == NULL` array check with `sizeof(aw8624_ram_data) < 4` (1/1 modified `.o` OK, 5/5 AST pass) |
| `drivers/input/touchscreen` | 23 | 12 | `[x]` Clean | 0 | `3e8219e` | `goodix_9916`/`focaltech_3680` sysfs/test bounds & pre-`199352c` fixes audited + 23/23 Clang AST pass clean |
| `drivers/input/joystick` | 1 | 0 | `[x]` Clean | 0 | `3e8219e` | Static scan `0` hits + 1/1 Clang extra AST pass clean |
| `drivers/input/keyboard` | 1 | 0 | `[x]` Clean | 0 | `3e8219e` | Static scan `0` hits + 1/1 Clang extra AST pass clean |
| `drivers/input/serio` | 3 | 0 | `[x]` Clean | 0 | `3e8219e` | `serio.c` mutex lock return & bounded `PAGE_SIZE` sysfs audited + 3/3 Clang AST pass clean |
| `drivers/media/platform` | 21 | 3 | `[x]` Fixed | 8 | `32669b1` | `cvp_fw_load` DT put, `msm_cvp_res_parse` `IS_ERR_OR_NULL`+DT put, `cvp_hfi` ioremap `-ENOMEM`, `msm_smem` 64-bit `DMA_MAPPING_ERROR`, `synx_util` OOM `kfree`, `synx_debugfs` array check, `synx` `= {0}` stack leak (7/7 modified `.o` OK, 21/21 AST pass) |
| `drivers/media/rc` | 5 | 1 | `[x]` Clean | 0 | `0311c0f` | `rc-ir-raw`/`lirc_dev`/`rc-main` audited + `ir-spi-xiaomi.c` `0666` HAL perm preserved + 5/5 AST clean |
| `drivers/media/cec` | 5 | 0 | `[x]` Clean | 0 | `0311c0f` | `cec-adap`/`cec-notifier`/`cec-api` (`memcpy`/`={}`) audited + 5/5 AST clean |
| `drivers/media/common` | 6 | 0 | `[x]` Clean | 0 | `0311c0f` | `videobuf2-v4l2.c` lock/reverse cursor audited + 6/6 AST clean |
| `drivers/media/i2c` | 1 | 0 | `[x]` Clean | 0 | `0311c0f` | `ir-kbd-i2c.c` mutex_lock_interruptible audited + 1/1 AST clean |
| `drivers/media/mc` | 5 | 0 | `[x]` Clean | 0 | `0311c0f` | `mc-device.c` ioctl user copies & bounds audited + 5/5 AST clean |
| `drivers/media/usb` | 10 | 0 | `[x]` Clean | 0 | `0311c0f` | `uvc_ctrl`/`uvc_v4l2`/`uvc_driver` list teardown & user copies audited + 10/10 AST clean |
| `drivers/media/v4l2-core` | 16 | 0 | `[x]` Clean | 0 | `0311c0f` | `v4l2-ctrls`/`v4l2-device`/`v4l2-ioctl` lock & cursor checks audited + 16/16 AST clean |
| `drivers/pci/controller` | 14 | 2 | `[x]` Fixed | 4 | `75665c5` | `pci-msm.c` `of_node`/`i2c_client_node` DT refcount leaks & `rc_idx`/`rc_index` `< 0` bounds, `pcie-al.c` `%px`->`%p` (2/2 modified `.o` OK, 14/14 AST pass) |
| `drivers/pci/endpoint` | 3 | 0 | `[x]` Clean | 0 | `0311c0f` | Static scan `0` hits + full 3/3 Clang extra AST pass clean |
| `drivers/pci/pcie` | 6 | 0 | `[x]` Clean | 0 | `0311c0f` | `aspm.c`/`aer.c` list cursor & sysfs bounds audited + 6/6 AST clean |
| `drivers/usb/common` | 2 | 0 | `[x]` Clean | 0 | `882169f` | 2/2 audited + Clang AST pass clean |
| `drivers/usb/core` | 20 | 0 | `[x]` Fixed | 1 | `c584b85` | `port.c` `usb_port_runtime_resume` release `pm_runtime_put(&peer->dev)` when `usb_autopm_get_interface` fails (1/1 modified `.o` OK, 20/20 AST pass) |
| `drivers/usb/dwc3` | 11 | 1 | `[x]` Clean | 0 | `3e8219e` | `gadget.c` cursor & `ep0.c` temporary unlock audited + 11/11 Clang AST pass clean |
| `drivers/usb/gadget` | 36 | 0 | `[x]` Fixed | 3 | `7496b1c` | `f_ncm.c` clear `skb_tx_data`/`skb_tx_ndp = NULL` on `err:`, `configfs.c` clear dangling `android_device` & `kfree(gadget_driver.function)` on `gadgets_make` err (2/2 modified `.o` OK, 36/36 AST pass) |
| `drivers/usb/host` | 13 | 0 | `[x]` Clean | 0 | `882169f` | `xhci-hub`/`xhci-ring` locks & cursors audited + 13/13 Clang AST pass clean |
| `drivers/usb/misc` | 1 | 0 | `[x]` Clean | 0 | `882169f` | 1/1 audited + Clang AST pass clean |
| `drivers/usb/phy` | 6 | 1 | `[x]` Fixed | 1 | `6e238ae` | `phy-qcom-emu.c` check `!qphy->qscratch_base` instead of dead `IS_ERR` after `devm_ioremap_nocache` (1/1 modified `.o` OK, 6/6 AST pass) |
| `drivers/usb/roles` | 1 | 0 | `[x]` Clean | 0 | `882169f` | `roles/class.c` audited + 1/1 Clang AST pass clean |
| `drivers/usb/storage` | 9 | 0 | `[x]` Clean | 0 | `882169f` | `uas.c`/`usb.c` audited + 9/9 Clang AST pass clean |
| `drivers/usb/typec` | 7 | 0 | `[x]` Clean | 0 | `3e8219e` | `tcpm`/`bus`/`class` lock, strcpy, and sysfs sprintf bounds audited + 7/7 Clang AST pass clean |
| `drivers/thermal` | 37 | 4 | `[x]` Fixed | 13 | `8664a02` | `adc-tm`/`cpu_hotplug`/`cpu_isolate`/`cpu_voltage_cooling`/`thermal_core` DT `of_node_put` leaks, `sdpm_clk` 2x `csr > CSR_MAX_VAL` + `dev_err` args + `reg = NULL` + `of_node_put`, `msm_lmh_dcvs` probe ioremap/irq error returns (7/7 modified `.o` OK, 37/37 AST pass) |
| `drivers/gpu/msm` | 51 | 3 | `[x]` Fixed | 5 | `b7b5397` | `adreno.c` `adreno_of_get_pwrlevels`/`l3_pwrlevel_probe`/`adreno_has_gmu_node` DT `of_node_get`/`of_node_put` leaks, `kgsl_iommu.c` NULL `pdev` guard in `kgsl_iommu_probe_child`, `kgsl_snapshot.c` `-ENOMEM` on OOM (3/3 modified `.o` OK, 51/51 AST pass) |
| `drivers/gpu/drm` | 80 | 0 | `[x]` Fixed | 2 | `c7e740b` | `drm_sysfs.c` `modes_show` `snprintf`->`scnprintf`, `ttm_page_alloc_dma.c` `ttm_dma_pool_init` `p += snprintf`->`scnprintf` (2/2 modified `.o` OK, 80/80 AST pass) |
| `drivers/gpu/trace` | 1 | 0 | `[x]` Clean | 0 | `629823f` | 0 scan hits + 1/1 Clang AST pass clean |
| `drivers/soc/qcom` | 84 | 15 | `[x]` Fixed | 13 | `6ee342d` | `icnss2/main.c`/`qmi.c` DT refcounts & `-ENOMEM`, `boot_stats`/`qsee_ipc_irq`/`rimps_memlat` DT leaks, `llcc-slice`/`llcc-tcm` `IS_ERR_OR_NULL`/DT/`-ENOMEM`, `mem-offline` NULL/div-0/DT, `qbt_handler` uninit stack & format fixes (9/9 modified `.o` OK, 84/84 AST pass) |
| `drivers/clk/qcom` | 35 | 2 | `[x]` Fixed | 1 | `55474ad` | `clk-opp.c` `derive_device_list` `of_node_put(dev_node)` DT refcount fix (1/1 modified `.o` OK, 35/35 AST pass) |
| `drivers/pinctrl/qcom` | 6 | 0 | `[x]` Clean | 0 | `629823f` | 0 scan hits + 6/6 Clang AST pass clean |
| `drivers/spmi` | 2 | 0 | `[x]` Clean | 0 | `629823f` | 0 scan hits + 2/2 Clang AST pass clean |
| `drivers/iommu` | 17 | 0 | `[x]` Fixed | 6 | `7d91317` | `arm-smmu.c` `get_range_prop` format crash & DT `of_node_get`/`of_node_put`, `arm_iommu_get_of_node`/`arm_smmu_setup_default_domain`/`__bus_lookup_iommu_group`/`of_get_device_group` DT leaks, `iommu.c` `scnprintf` (2/2 modified `.o` OK, 17/17 AST pass) |
| `drivers/regulator` | 15 | 0 | `[x]` Clean | 0 | `629823f` | Bounded single-value sysfs `sprintf`, `of_get_regulator` put by caller, `constraints` checked + 15/15 Clang AST pass clean |
| `drivers/remoteproc` | 5 | 0 | `[x]` Clean | 0 | `ee670b4` | `remoteproc_core`/`sysfs`/`debugfs` locks, unwinds, and `sprintf` audited + 5/5 Clang AST pass clean |
| `drivers/rpmsg` | 5 | 0 | `[x]` Fixed | 1 | `cb7ecdd` | `rpmsg_core.c` `rpmsg_register_device_override` bound `driver_override` copy with `strscpy(..., RPMSG_NAME_SIZE)` (1/1 modified `.o` OK, 5/5 AST pass) |
| `drivers/mailbox` | 2 | 0 | `[x]` Clean | 0 | `ee670b4` | `mailbox.c`/`msm_qmp.c` list loops audited + 2/2 Clang AST pass clean |
| `drivers/devfreq` | 15 | 0 | `[x]` Fixed | 8 | `e433f2c` | `arm-memlat-mon.c`/`bimc-bwmon.c`/`governor_cpufreq.c`/`governor_memlat.c` DT `of_node_get`/`of_node_put` leaks, `governor_cpufreq` exit `node->map` NULL deref, `devfreq.c` `trans_stat_show` `scnprintf` (5/5 modified `.o` OK, 15/15 AST pass) |
| `drivers/edac` | 10 | 0 | `[x]` Clean | 0 | `ee670b4` | Bounded sysfs `sprintf`, `edac_mc_alloc` NULL unwind, and `EDAC_MC_LABEL_LEN`/`EDAC_MAX_LABELS` audited + 10/10 Clang AST pass clean |
| `drivers/hwspinlock` | 2 | 0 | `[x]` Clean | 0 | `ee670b4` | 0 scan hits + 2/2 Clang AST pass clean |
| `drivers/bluetooth` | 5 | 0 | `[x]` Clean | 0 | `68c3d05` | 0 scan hits + 5/5 Clang AST pass clean |
| `drivers/dma` | 4 | 0 | `[x]` Clean | 0 | `68c3d05` | `dmaengine.c` unwind & list locks audited + 4/4 Clang AST pass clean |
| `drivers/dma-buf` | 7 | 0 | `[x]` Clean | 0 | `68c3d05` | `dma-buf.c`/`sync_file.c` fence & fd error paths audited + 7/7 Clang AST pass clean |
| `drivers/i2c` | 8 | 0 | `[x]` Clean | 0 | `68c3d05` | `i2c-core-base.c` DT refcounts & probe/remove unwinds audited + 8/8 Clang AST pass clean |
| `drivers/spi` | 3 | 0 | `[x]` Clean | 0 | `68c3d05` | `spidev.c` mutex/ioctl bounds audited + 3/3 Clang AST pass clean |
| `drivers/mmc` | 25 | 0 | `[x]` Fixed | 1 | `21bd0c1` | `host/sdhci-msm.c` `sdhci_msm_qos_init` release `group_node` DT refcounts across 4 `goto out_vote_err` paths (1/1 modified `.o` OK, Clang AST pass clean) |
| `drivers/phy` | 9 | 0 | `[x]` Clean | 0 | `68c3d05` | `phy-core.c` `of_node_get`/`of_node_put` & lock unwinds audited + 9/9 Clang AST pass clean |
| `drivers/platform` | 11 | 0 | `[x]` Fixed | 3 | `61b4ba1` | `msm/sps/sps.c` double `mutex_unlock` on `-EEXIST` & `virt_addr` `ioremap` leak on OOM, `msm/msm-geni-se.c` `geni_se_remove_earlycon_icc_vote` NULL drvdata guard + `put_device` leak (2/2 modified `.o` OK, Clang AST pass clean) |
| `drivers/leds` | 8 | 0 | `[x]` Clean | 0 | `68c3d05` | `led-triggers.c`/`led-class-multicolor.c` sysfs/lock paths audited + 8/8 Clang AST pass clean |
| `drivers/extcon` | 3 | 0 | `[x]` Clean | 0 | `68c3d05` | `extcon.c` lock/refcount paths audited + 3/3 Clang AST pass clean |
| `drivers/firmware/arm_scmi` | 10 | 0 | `[x]` Clean | 0 | `68c3d05` | `perf.c` xfer lifetime & cleanup audited + 10/10 Clang AST pass clean |
| `drivers/firmware/efi` | 21 | 0 | `[x]` Clean | 0 | `68c3d05` | `efi.c`/`esrt.c` DT/kobject & error paths audited + 21/21 Clang AST pass clean |
| `drivers/firmware/psci` | 1 | 0 | `[x]` Clean | 0 | `68c3d05` | 0 scan hits + 1/1 Clang AST pass clean |
| `drivers/staging/android` | 15 | 0 | `[x]` Fixed | 1 | `7d42343` | `ion/heaps/ion_cma_heap.c` `ion_cma_has_kernel_mapping` release `mem_region` DT refcount from `of_parse_phandle` (1/1 modified `.o` OK, 15/15 AST pass clean) |
| `drivers/staging/qca-wifi-host-cmn` | 257 | 6 | `[x]` Fixed | 7 | `92e1da0` | `dp_rx_mon_status.c` 2x `>= OFDMA_NUM_USERS` OOB, `dp_rx_err.c` `return false` after invalid `sa_idx`, `ce_main.c` `ce_init` NULL `attr` guard, `ce_service.c` `hif_dump_desc_data_buf` heap OOB read + `scnprintf`, `wlan_serialization_{non_scan,scan}.c` pre-deref NULL checks (6/6 modified `.o` OK, 257/257 AST pass clean) |
| `drivers/staging/qcacld-3.0` | 313 | 5 | `[x]` Fixed | 6 | `79aab66` | `sap_module.c` OWE IE `uint8_t` wraparound + DH IE 3-byte OOB guard, `sap_fsm.c` NULL `sap_ctx` order, `wlan_hdd_ioctl.c` neighbor refresh ms bounds, `wlan_hdd_stats.c` `WLAN_INVALID_VDEV_ID` + CPU loop reset, `csr_api_roam.c` `uint32_t opr_freq`, `wma_dev_if.c` `uint8_t maxTxPower` (6/6 modified `.o` OK, AST warnings cleared) |

### Tier 3 — Remaining `drivers/*` (Wave 4)

| Folder | Compiled `.c` | Pre-`199352c` Patched | Status | Bugs Fixed (New) | Commit | Notes |
|---|---:|---:|---|---:|---|---|
| `drivers/amba` | 1 | 0 | `[x]` Clean | 0 | `d536b00` | Static scan hits cleared; Clang extra-AST sweep clean (0 warnings) |
| `drivers/base` | 51 | 0 | `[x]` Clean | 0 | `d536b00` | 51 `.c` files audited (`regmap`, `power`, `firmware_loader`, `core`, etc.); all static scan hits cleared; Clang extra-AST sweep clean |
| `drivers/block` | 5 | 1 | `[x]` Fixed | 1 | `c5859c5` | `loop.c` `loop_get_status` release `loop_ctl_mutex` before `-EOVERFLOW` return (1/1 modified `.o` OK, Clang AST pass clean) |
| `drivers/bus` | 7 | 0 | `[x]` Fixed | 4 | `b6cbcd9` | `mhi_boot.c` `kfree(img_info->mhi_buf)` on `error_alloc_segment`; `mhi_init.c` (`of_parse_ev_cfg`/`of_parse_ch_cfg`) & `mhi_main.c` (`mhi_assign_of_node`) DT node refcount balance (3/3 modified `.o` OK, Clang AST pass clean) |
| `drivers/clk` | 15 | 0 | `[x]` Clean | 0 | `d536b00` | Excl. `qcom`; static scan hits cleared; Clang extra-AST sweep clean |
| `drivers/clocksource` | 6 | 0 | `[x]` Clean | 0 | `d536b00` | Static scan hits cleared; Clang extra-AST sweep clean |
| `drivers/cpufreq` | 9 | 0 | `[x]` Fixed | 3 | `f2986f3` | `qcom-cpufreq-hw.c` check `!base` (`-ENOMEM`) instead of `IS_ERR(base)` on `devm_ioremap`; `cpufreq.c` `cpufreq_online` set `ret = -ENOMEM` / `-EINVAL` before `goto out_destroy_policy` (2/2 modified `.o` OK, Clang AST pass clean) |
| `drivers/cpuidle` | 7 | 0 | `[x]` Fixed | 2 | `57ab0ed` | `lpm-levels-of.c` release `of_get_cpu_node` refcount in cluster mask loop & use signed `int index` for `of_property_match_string` error check (1/1 modified `.o` OK, Clang AST pass clean) |
| `drivers/dax` | 2 | 0 | `[x]` Clean | 0 | `d536b00` | `CONFIG_DAX` disabled in stripped `.config`; both files audited directly via source (all scan hits clean) |
| `drivers/firmware` | 4 | 0 | `[x]` Clean | 0 | `d536b00` | Excl. `arm_scmi`/`efi`/`psci`; static scan hits cleared; Clang extra-AST sweep clean |
| `drivers/gnss` | 1 | 0 | `[x]` Clean | 0 | `d536b00` | Static scan hits cleared; Clang extra-AST sweep clean |
| `drivers/gpio` | 6 | 0 | `[x]` Clean | 0 | `d536b00` | `gpiolib-of.c:762` `&mm_gc->gc` address-only check before `!mm_gc` verified safe; static scan hits cleared; Clang extra-AST sweep clean |
| `drivers/hid` | 41 | 0 | `[x]` Clean | 0 | `be7ea46` | All static scan hits cleared (`hidraw`, `hiddev`, `uhid`, `usbhid`, `hid-logitech-dj`, `wacom_sys`); Clang extra-AST sweep clean |
| `drivers/hwmon` | 2 | 0 | `[x]` Clean | 0 | `be7ea46` | Static scan hits cleared; Clang extra-AST sweep clean |
| `drivers/iio` | 7 | 0 | `[x]` Clean | 0 | `be7ea46` | Static scan hits cleared (`industrialio-*`); Clang extra-AST sweep clean |
| `drivers/input` | 8 | 0 | `[x]` Clean | 0 | `be7ea46` | Excl. Tier 2 subdirs; static scan hits cleared (`evdev`, `input`, `input-mt`, `input-compat`); Clang extra-AST sweep clean |
| `drivers/interconnect` | 1 | 0 | `[x]` Clean | 0 | `be7ea46` | Excl. `qcom`; `core.c` static scan hits cleared; Clang extra-AST sweep clean |
| `drivers/irqchip` | 13 | 0 | `[x]` Fixed | 3 | `7b94c0a` | `irq-gic-v3.c` release `of_find_node_by_phandle` refcount in `partition_domain_translate`; `irq-gic-v3-its.c` free LPI range on OOM in `its_lpi_alloc` & `its_create_device` (2/2 modified `.o` OK, Clang AST pass clean) |
| `drivers/md` | 24 | 0 | `[x]` Fixed | 1 | `ff0d21c` | `dm-bow.c` set `ret = -ENOMEM` on `bc->log_sector` OOM before `goto bad` in `dm_bow_ctr` (1/1 modified `.o` OK, Clang AST pass clean) |
| `drivers/mfd` | 5 | 0 | `[x]` Fixed | 1 | `f0350dc` | `qcom-i2c-pmic.c` check `IS_ERR(chip->regmap)` instead of `!chip->regmap` on `devm_regmap_init_i2c` (1/1 modified `.o` OK, Clang AST pass clean) |
| `drivers/net` | 63 | 0 | `[x]` Fixed | 2 | `1ddd405` | `cnss2/qmi.c` return `-ENOMEM` instead of `+ENOMEM` on `p_qdss_trace_data` OOM; `cnss2/pci.c` guard NULL `iommu_domain` before `iommu_set_fault_handler` `BUG_ON` in `cnss_pci_init_smmu` (2/2 modified `.o` OK, Clang AST pass clean) |
| `drivers/nvmem` | 3 | 0 | `[x]` Fixed | 1 | `1d00d63` | `core.c` release `of_parse_phandle` `nvmem_np` refcount in `of_nvmem_device_get` (1/1 modified `.o` OK, Clang AST pass clean) |
| `drivers/of` | 12 | 0 | `[x]` Clean | 0 | `be7ea46` | Static scan hits cleared (`base.c`, `irq.c`); Clang extra-AST sweep clean |
| `drivers/opp` | 3 | 0 | `[x]` Fixed | 3 | `6586c9b` | `core.c` set `-ENOMEM` on `genpd_virt_devs` OOM; `of.c` check `count <= 0` on `of_count_phandle_with_args` & avoid `%pOF` use-after-`of_node_put` on `required_np` (2/2 modified `.o` OK, Clang AST pass clean) |
| `drivers/pci` | 24 | 0 | `[x]` Clean | 0 | `be7ea46` | Excl. `controller`/`endpoint`/`pcie`; static scan hits cleared (`bus`, `ecam`, `msi`, `pci`, `pci-sysfs`, `quirks`, `rom`, `setup-bus`); Clang extra-AST sweep clean |
| `drivers/perf` | 3 | 0 | `[x]` Clean | 0 | `clean_t3b3` | `arm_pmu.c` OOM path verified clean; Clang extra-AST sweep clean |
| `drivers/pinctrl` | 7 | 0 | `[x]` Clean | 0 | `clean_t3b3` | Excl. `qcom`; `core.c`, `devicetree.c`, `pinctrl-single.c` scan hits cleared; Clang extra-AST sweep clean |
| `drivers/pwm` | 3 | 0 | `[x]` Clean | 0 | `clean_t3b3` | `core.c` & `sysfs.c` lock/sysfs hits cleared; Clang extra-AST sweep clean |
| `drivers/ras` | 1 | 0 | `[x]` Clean | 0 | `clean_t3b3` | 0 scanner hits; Clang extra-AST sweep clean |
| `drivers/reset` | 2 | 0 | `[x]` Clean | 0 | `clean_t3b3` | 0 scanner hits; DT/`IS_ERR` checks verified; Clang extra-AST sweep clean |
| `drivers/rtc` | 12 | 0 | `[x]` Clean | 0 | `clean_t3b3` | `dev.c` & `interface.c` locks & zeroed structs cleared; Clang extra-AST sweep clean |
| `drivers/scsi` | 17 | 0 | `[x]` Clean | 0 | `clean_t3b3` | Excl. `ufs`; `scsi_error.c`, `scsi_scan.c`, `sd.c`, `sg.c` scan hits cleared; Clang extra-AST sweep clean |
| `drivers/tty` | 30 | 0 | `[x]` Clean | 0 | `clean_t3b3` | `msm_geni_serial.c`, `serial_core.c`, `8250_of.c`, `tty_*.c` scan hits cleared; Clang extra-AST sweep clean |
| `drivers/uio` | 2 | 0 | `[x]` Clean | 0 | `clean_t3b3` | Static scan hits cleared; Clang extra-AST sweep clean |
| `drivers/video` | 8 | 0 | `[x]` Fixed | 2 | `ee759aa` | `of_display_timing.c` release `native_mode` on `entryfail` and `entry` on `timingfail` in `of_get_display_timings` (1/1 modified `.o` OK, Clang AST pass clean) |
| `drivers/virt` | 8 | 0 | `[x]` Fixed | 7 | `4568e4c` | `haven/hh_ctrl.c` release `/hypervisor` DT refcount; `hh_irq_lend.c` signed `int ret` for `hh_rm_vm_irq_accept`; `hh_rm_core.c` `IS_ERR` on `hh_rm_alloc_connection`, free fragmented notif, clear `curr_connection` on abort/init-fail, check `idr_alloc_cyclic` & remove IDR on `hh_rm_call` error (3/3 modified `.o` OK, Clang AST pass clean) |
| `drivers/virtio` | 2 | 0 | `[x]` Clean | 0 | `clean_t3b3` | `virtio_ring.c` OOM & `virtio.c` sysfs hits cleared; Clang extra-AST sweep clean |
| `drivers/watchdog` | 2 | 0 | `[x]` Clean | 0 | `clean_t3b3` | `watchdog_dev.c` sysfs hits cleared; Clang extra-AST sweep clean |

### Tier 4 — Core Kernel (Wave 5)

| Folder | Compiled `.c` | Pre-`199352c` Patched | Status | Bugs Fixed (New) | Commit | Notes |
|---|---:|---:|---|---:|---|---|
| `arch` | 72 | 0 | `[x]` Clean | 0 | `clean_t4b2` | Static scan hits (`perf_trace_*`, `bpf_jit_comp.c`, `cpu_errata.c`, `cpufeature.c`, `cpuinfo.c`, `traps.c`) cleared (`CONFIG_DEBUG_FS=n`); Clang extra-AST sweep clean (224/224 Batch 2 `.o`) |
| `block` | 46 | 0 | `[x]` Fixed | 1 | `block_t4b1` | `badblocks.c` use `scnprintf` in `badblocks_show` to prevent sysfs return `> PAGE_SIZE` (1/1 modified `.o` OK, Clang extra-AST pass clean) |
| `certs` | 2 | 0 | `[x]` Clean | 0 | `clean_t4b1` | `0` scanner hits; Clang extra-AST sweep clean |
| `crypto` | 80 | 0 | `[x]` Clean | 0 | `clean_t4b2` | All 40 static scan hits (`algapi`, `algboss`, `api`, `asymmetric_keys/*`, AEAD, `gf128mul`, `rsa-pkcs1pad`, `testmgr`) cleared; Clang extra-AST sweep clean |
| `fs` | 319 | 5 | `[x]` Fixed | 1 | `fs_t4b3` | `exfat/super.c` fix tautological `unsigned short allow_utime == -1` comparison in `parse_options` (cast to `(unsigned short)-1` matching L923; preserves COS17/SuSFS `fs` patches; 319/319 Clang extra-AST sweep + 1/1 modified `.o` clean) |
| `init` | 8 | 1 | `[x]` Clean | 0 | `clean_t4b1` | Preserves COS17 UTS spoof (`init/version.c`); `do_mounts.c`, `initramfs.c`, `main.c` `strcpy`/`sprintf` bounds verified; Clang extra-AST sweep clean |
| `kernel` | 225 | 2 | `[x]` Fixed | 1 | `kernel_t4b3` | `sched/walt/boost.c` release `of_find_node_by_path("/sched-hmp")` DT refcount in `sched_boost_parse_dt` (preserves `configs.c`, `bpf/syscall.c`; 225/225 Clang extra-AST sweep + 1/1 modified `.o` clean) |
| `lib` | 175 | 1 | `[x]` Clean | 0 | `clean_t4b3_lib` | Preserves `lib/iov_iter.c` fix; all 39 scan hits (`assoc_array`, `idr`, `kobject`, `infutil`, `vsprintf`, `seq_buf`, `dec_and_lock`, `lockref`) cleared; 175/175 Clang extra-AST sweep clean |
| `mm` | 72 | 3 | `[x]` Clean | 0 | `clean_t4b2` | Preserves RAM/VM/MGLRU patches (`swap.c`, `vmscan.c`, `page_alloc.c`); compiled scan hits cleared (`slub.c` `md_dump_slabowner` is `#ifdef CONFIG_QCOM_MINIDUMP_PANIC_DUMP=n`); Clang extra-AST sweep clean |
| `net` | 502 | 1 | `[x]` Fixed | 20 | `net_t4b3` | `ipv4/arp_scan.c` (5 bugs: `tmp`/`uid_tmp`/`msg` OOM NULL checks, `user_pid < 0` `nlmsg_free`+return, bounded `nl_data_ready` log, `milink_srv_exit` double `sock_release`/NULL); `ipv4/tcp_cong.c` (2) & `tcp_ulp.c` (1) `scnprintf` `maxlen` guard; `neuron/protocol_bus.c` (2: `-ENOMEM` on `processes` OOM & `release` NULL/app `put_device`), `application_bus.c` (1: `app_dev->protocol` NULL guard), `channel_bus.c` (2: `channel_dev->protocol` NULL guard & remove double `kfree`), `neuron_service.c` (1: probe unwind order, partial channel loop & `of_node_put`), `prot_block_server.c` (2: `alloc_skb(size+1)`/`skb_put_zero`/`strlcpy`/move `-EPROTO` check & `kthread_run` `IS_ERR`), `ch_haven_recv.c` (1) & `ch_haven_send.c` (1: `kthread_run` `IS_ERR` & `hh_rm_unregister_notifier`); `qrtr/mhi.c` (1: `!qdev` guard in `status_callback`) & `qrtr/haven.c` (1: `rm_nb`/`ep` cleanup on probe fail/remove). Preserves `CONFIG_TIPC=y` + pre-`199352c` patches; 502/502 Clang extra-AST sweep + 12/12 modified `.o` clean |
| `scripts` | 1 | 0 | `[x]` Clean | 0 | `clean_t4b1` | `scripts/mod/empty.c` (`0` scanner hits); Clang extra-AST sweep clean |
| `security` | 38 | 3 | `[x]` Clean | 0 | `clean_t4b1` | Preserves COS17 SELinux gates; `keys/*` & `selinux/*` OOM/lock/buffer candidates verified clean; Clang extra-AST sweep clean |
| `sound` | 60 | 0 | `[x]` Fixed | 8 | `sound_t4b1` | `usb_audio_qmi_svc.c` (5 bugs): check `dma_get_sgtable`/unmap `MEM_XFER_BUF`/free `sgt` on `prepare_qmi_response` errors, guard `card_num < 0` in `uaudio_disconnect_cb`, require `in_use` in `!enable` `info_idx_from_ifnum`, reject `info_idx < 0` on disable in `handle_uaudio_stream_req` (+ bounds guard on unlock/cleanup), reset/guard `chip` in `uaudio_qmi_disconnect_work`; `soc-ops.c` (3 bugs): validate 64-bit `long` `ucontrol` integer values before 32-bit narrowing in `snd_soc_put_volsw`, `snd_soc_put_volsw_sx`, `snd_soc_put_volsw_range` and drop dead `unsigned int < 0` checks (2/2 modified `.o` OK, Clang extra-AST pass clean) |

---

## Detailed Per-Folder Audit Log

### 1. `techpack/stub` (1 `.c` file — Clean)
- **Scope:** `techpack/stub/stub.c` (1/1 compiled).
- **Method:** Direct full-file read + v2 scanner (`0` candidates).
- **Findings:** Empty placeholder function `_techpack_stub(void)` only; `0` bugs.
- **Verification:** Unmodified (`stub.c` intact in CI baseline).

### 2. `techpack/datarmnet` (13 `.c` files — 8 Bugs Fixed)
- **Scope:** All 13 compiled files under `techpack/datarmnet/core/`.
- **Patch Module:** `scripts/audit_patches/techpack_datarmnet.py`
- **Findings & Fixes:**
  1. `rmnet_genl.c` (`rmnet_create_pid_bps_resp`): `RMNET_GENL_NSEC_TO_SEC(time_diff_ns)` evaluates to `0` when Netlink `PID_BPS_REQ` queries arrive `< 1s` apart (or clock moves back), causing `do_div(..., 0)` kernel panic; guarded clock regression (`tx_bps = 0`) and clamped `time_diff_sec >= 1`.
  2. `rmnet_genl.c` (`rmnet_core_genl_send_resp`): Freed leaked Netlink `skb` via `nlmsg_free(skb)` when `genlmsg_put` or `nla_put` fails (preserving `genlmsg_unicast` ownership).
  3. `rmnet_descriptor.c` (`rmnet_descriptor_deinit`): Guarded `if (!pool) return;` and cleared `port->frag_desc_pool = NULL;` preventing NULL deref when `pool` allocation fails in `rmnet_descriptor_init`.
  4. `rmnet_descriptor.c` (`rmnet_frag_send_ack` / `rmnet_frag_command`): Added `alloc_len >= sizeof(*qmap) + sizeof(*cmd)` bounds check, `skb_put_zero()`, and valid `qmap` + `cmd` copy instead of OOB write / transmitting uninitialized zero-length SKB.
  5. `rmnet_config.c` (`rmnet_register_real_device`): Released `netdev_rx_handler_unregister(real_dev)`, `dev_put(real_dev)`, and `kfree(port)` on `rmnet_descriptor_init()` failure.
  6. `rmnet_handlers.c` (`__rmnet_map_ingress_handler`): Guarded `ntohs(qmap->pkt_len) < pad` before `u16 len` subtraction to prevent 16-bit underflow on malformed QMAP packets.
  7. `rmnet_map_data.c` (`rmnet_map_segment_coal_skb`): Guarded IPv4 `coal_meta.ip_len < sizeof(*iph)` and `pkt_len < coal_meta.ip_len + coal_meta.trans_len` before subtraction in single-NLO fast-forward and multi-NLO loop.
  8. `rmnet_map_command.c` (`rmnet_map_command`, `rmnet_map_send_ack`): Added `skb->len >= sizeof(struct rmnet_map_header) + sizeof(*cmd)` validation before dereferencing `cmd`, and `skb->len >= sizeof(struct rmnet_map_dl_csum_trailer)` check before `pskb_trim`.
- **Verification:** `apply_cos17_patches.py` 2× idempotent (`0` diffs on pass 2); all 13/13 `techpack/datarmnet/core/*.o` compiled with Clang (`RC=0`, `0` warnings/errors).

### 3. `techpack/video` (19 `.c` files — 7 Bugs Fixed)
- **Scope:** All 19 compiled files under `techpack/video/msm/vidc/`.
- **Patch Module:** `scripts/audit_patches/techpack_video.py`
- **Findings & Fixes:**
  1. `hfi_common.c` (`__init_regs_and_interrupts`): Set `rc = -ENOMEM;` before `goto error_irq_fail;` when `devm_ioremap_nocache()` fails (previously returned stale `rc = 0`).
  2. `hfi_common.c` (`__handle_reset_clk`): Cleared `rst = NULL` and jumped to `failed_to_reset` when `devm_reset_control_get()` returns `ERR_PTR`, fixed `!rst` checks to `IS_ERR_OR_NULL(rst)` (avoiding `PTR_ERR(NULL) == 0`), returned `-EINVAL` on default case, and returned `rc` instead of hardcoded `0`.
  3. `msm_vidc_res_parse.c` (`msm_vidc_load_regulator_table`): Fixed `IS_ERR(regulator_node)` to `IS_ERR_OR_NULL(regulator_node)` (`of_parse_phandle` returns `NULL`), and added missing `of_node_put(regulator_node)` on loop exit and OOM path.
  4. `msm_vidc_res_parse.c` (`msm_vidc_populate_context_bank`): Protected `list_del(&cb->list)` in `err_setup_cb` with `core->resources.cb_lock`.
  5. `msm_vidc_res_parse.c` (`msm_vidc_populate_legacy_context_bank`): Added missing `of_node_put()` on `domains_parent_node`, `domains_child_node`, and `ctx_node` across all exit/error paths, and protected `list_del(&cb->list)` with `res->cb_lock`.
  6. `msm_vidc_common.c` (`set_dpb_only_buffers`, `msm_comm_set_recon_buffers`): Freed `inst->dpb_extra_binfo` (and cleared pointer to `NULL`) when `msm_comm_smem_alloc` fails instead of calling `kfree(NULL binfo)`, and initialized `buf_list` after `if (!inst)`.
  7. `msm_vidc_debug.c` (`debug_level_write`): Added missing `goto exit;` after `rc = -EINVAL;` so invalid bounds/offsets do not fall through to `simple_write_to_buffer`.
- **Verification:** `apply_cos17_patches.py` 2× idempotent (`0` diffs on pass 2); all 19/19 `techpack/video/msm/vidc/*.o` compiled with Clang (`RC=0`, `0` warnings/errors, including extra AST warning pass).

### 4. `techpack/dataipa` (49 `.c` files — 10 Bugs Fixed)
- **Scope:** All 49 compiled files under `techpack/dataipa/` (respecting pre-`199352c` fix in `ipa_uc_holb_monitor.c`).
- **Patch Module:** `scripts/audit_patches/techpack_dataipa.py`
- **Findings & Fixes:**
  1. `ipa_wdi3_i.c` (`ipa3_conn_wdi3_pipes`): Added missing `NULL` checks after both `ioremap()` doorbell mappings (previously immediate NULL deref in `iowrite32`), and added missing `iounmap(db_addr)` after both writes (preventing double ioremap leak).
  2. `ipa.c` (`ipa3_init_active_clients_log` — spotted via Clang AST `-Wtautological-pointer-compare`): Fixed `log_buffer == NULL` array check to `log_buffer[0] == NULL || !active_clients_table_buf` with cleanup on OOM.
  3. `ipa.c` (`ipa3_ioctl`): Replaced direct `return -EINVAL;` in `IPA_IOC_RM_ADD_DEPENDENCY` / `IPA_IOC_RM_DEL_DEPENDENCY` with `retval = -EINVAL; break;` so `IPA_ACTIVE_CLIENTS_DEC_SIMPLE()` runs (preventing permanent IPA clock refcount leak).
  4. `ipa.c` (`compat_ipa3_nat_ipv6ct_alloc_table`, `compat_ipa3_ioctl`): Zero-initialized stack structs (`table_alloc32`, `nat_mem32`, `nat_mem`) and returned `-EFAULT` instead of positive uncopied byte counts from `copy_from_user`/`copy_to_user`.
  5. `ipa_odl.c` (`ipa_adpl_ioctl`): Zero-initialized stack struct `odl_pipe_info` before partial field assignment and `copy_to_user`.
  6. `rmnet_ipa.c` (`ipa3_wwan_ioctl`): Zero-initialized `ext_ioctl_data` and `ioctl_data` stack structs (eliminating `if_name`/union stack leaks on `GET_LLP`/`GET_QOS`/`GET_OPMODE`), and added `break;` on `copy_to_user` failure before `copy_from_user` in `RMNET_IOCTL_GET_EPID` and `RMNET_IOCTL_GET_EP_PAIR`.
  7. `ipa_gsb.c` (`ipa_gsb_ipa_notify_cb`): Added `skb->len < sizeof(struct ipa_gsb_mux_hdr)` validation before reading `mux_hdr->iface_hdl` and dropped dead `u8 hdl < 0` test.
  8. `ipa_flt.c` (`__ipa_add_ep_flt_rule`): Added `ipa_ep_idx < 0` guard before indexing `ipa3_ctx->flt_tbl[ipa_ep_idx][ip]`.
  9. `ipa_wigig_i.c` (`ipa3_wigig_disconn_pipe`): Guarded any negative `ipa_ep_idx < 0` (not just `== -1`) before indexing `ipa3_ctx->ep[ipa_ep_idx]`.
  10. `ipa_qmi_service.c` (`ipa3_qmi_service_init_worker`): Freed `ipa3_qmi_ctx` on `destroy_ipa_A7_svc_wq` when `ipa3_svc_handle` `vzalloc()` fails.
- **Verification:** `apply_cos17_patches.py` 2× idempotent (`0` diffs on pass 2); all 8/8 newly modified `.o` targets compiled with Clang (`RC=0`, `0` warnings/errors), and all 49/49 `techpack/dataipa` files compiled cleanly under Clang extra AST warnings (`RC=0`).




