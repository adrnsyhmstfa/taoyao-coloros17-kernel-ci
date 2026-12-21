# Kernel Deep Semantic Audit — Round 5 Tracker (`taoyao` / ColorOS 17)

## Baseline & Scope

| Item | Value |
|---|---|
| **Source Kernel Tree (Read-Only)** | `adrnsyhmstfa/kernel_xiaomi_taoyao` (`lineage-24.0-arunika` @ `d531f3157`, 5.4.305) |
| **Locked Round 4 Baseline** | `adrnsyhmstfa/taoyao-coloros17-kernel-ci` `main` @ `c379438` (live-verified CI `#50372731330`, `d24ad10`, `0` warnings, `0` kernel fatal/err, `0` leaked `kallsyms`, `CONFIG_TIPC=y`) |
| **Round 5 Branch** | `audit-r5` → **merged & LOCKED on `main`** (CI `#50413340367` @ `756d5c4`, live-verified on `taoyao`) |
| **Round 5 Full Compiled Scope** | **179 / 179** compiled `.o` files across USB (`dwc3`/`phy`/`typec`/`roles`/`misc`/`common`/`host`/`storage`/`gadget`/`core`), Power/Charger/Reset, Bluetooth (`drivers/bluetooth/` + `net/bluetooth/`), NFC (`drivers/nfc/qti/`), IOMMU/SMMU, DMA-BUF/Fence, DMA Engine (`qcom/gpi`), and Misc (`qseecom`/`compat_qseecom`/`hdcp_qseecom`/`uid_sys_stats`/`sram`/`hwid`, excl. CI-generated `cos17_rkpvb.o`) |
| **Round 5 Patch Package** | `scripts/audit_patches/r5_wave1_usb_dwc3_host.py`, `r5_wave2a_usb_gadget.py`, `r5_wave2b_usb_core.py`, `r5_wave3_power_bt_nfc.py`, `r5_wave4_iommu_dmabuf_qseecom.py` (wired into `apply_all_audit_patches()`) |
| **Local Verification** | `py_compile` PASS · 2× full-stack `apply_cos17_patches.py` idempotency (`818` Pass-1 `[OK]`, `0` `[WARN]`, `0` `[ERR]`, **0 bytes delta** on Pass 2, full diff `3,586,899 B`, SHA-256 `336517bdb6ef65657cebecc0cb9c83a85e05366f69a1879369e9aea6e7a505c4`) · Full Clang (`18.1.3`, `LLVM=1 LLVM_IAS=1`) scratch rebuild of all **`179 / 179`** Round 5 `.o` targets (**`0` errors & `0` warnings**) · `kernel_xiaomi_taoyao` untouched (`d531f3157`, `0` dirty files) |

## Severity Classification
- **`P0` (Fatal / Critical):** Kernel panic, NULL/`ERR_PTR` deref, stack/heap/slab OOB, remote packet OOB/info-leak, UAF, double-free, AB-BA or recursive deadlock, sleeping in atomic/softirq context, IRQ-before-init races, union type confusion, or refcount/PM/IOMMU/IOVA corruption.
- **`P1` (High):** Memory/DMA/IOVA/`skb`/`of_node`/PM/clock leaks on reachable runtime paths, missing bounds/integer-overflow checks on userspace/remote/descriptor/ioctl/configfs/DT inputs, teardown/hotplug races.
- **`P2` (Medium / Cold-Path):** Probe/remove error-unwind leaks, return-code hygiene (`-EFAULT`/`-EINVAL`/`-ENOMEM`), signedness/shift UB, unlikely error-path cleanups.

## Wave Progress

- **Total Waves:** 5 (`Wave 1`, `Wave 2A`, `Wave 2B`, `Wave 3`, `Wave 4`)
- **Completed Waves:** **5 / 5**
- **Target Compiled Files Audited:** **179 / 179 (`100%` coverage)**
- **Round 5 Modified Kernel Source Files:** **122** (`121 .c` + `1 .h`: `drivers/usb/core/hub.h`; `58` `.o` verified clean post-Rounds 1–4)
- **Round 5 Anchor Hunks Applied:** **732**

| Wave | Target Scope | Compiled `.o` | Status | Files Fixed | Hunks | Patch Module | Local Verification |
|---|---|---:|---|---:|---:|---|---|
| **R5-Wave 1** | USB DWC3, PHY, Type-C/UCSI/TCPM, Roles, Redriver, Common, Host (xHCI/EHCI), Storage | 50 | `[x]` Done | 33 (`17` clean) | 172 | `scripts/audit_patches/r5_wave1_usb_dwc3_host.py` | 2× idempotent · Clang 20 CI PASS (`0` warnings) |
| **R5-Wave 2A** | USB Gadget (`udc`, `composite`, `configfs`, `legacy`, and all `function/*` drivers) | 36 | `[x]` Done | 28 (`8` clean) | 201 | `scripts/audit_patches/r5_wave2a_usb_gadget.py` | 2× idempotent · Clang 20 CI PASS (`0` warnings) |
| **R5-Wave 2B** | USB Core (`drivers/usb/core/*`) | 20 | `[x]` Done | 11 (`10 .c` + `1 .h`; `10` clean) | 29 | `scripts/audit_patches/r5_wave2b_usb_core.py` | 2× idempotent · Clang 20 CI PASS (`0` warnings) |
| **R5-Wave 3** | Power/Charger/Reset, Bluetooth Drivers (`btfm_slim`/`btpower`/`btsdio`), NFC (`qti`), Bluetooth Core (`net/bluetooth/*`) | 39 | `[x]` Done | 30 (`9` clean) | 185 | `scripts/audit_patches/r5_wave3_power_bt_nfc.py` | 2× idempotent · Clang 20 CI PASS (`0` warnings) |
| **R5-Wave 4** | IOMMU/SMMU (`arm-smmu*`, `dma-mapping-fast`, `io-pgtable*`, `iova`), DMA-BUF, DMA (`qcom/gpi`), Misc (`qseecom*`, `hdcp_qseecom`, `uid_sys_stats`, `sram`, `hwid`) | 34 | `[x]` Done | 20 (`14` clean) | 145 | `scripts/audit_patches/r5_wave4_iommu_dmabuf_qseecom.py` | 2× idempotent · Clang 20 CI PASS (`0` warnings) |

---

## Detailed Round 5 Audit Log

### R5-Wave 1 — USB DWC3, PHY, Type-C, Host & Storage (`r5_wave1_usb_dwc3_host.py`, 50 `.o` audited, 33 files, 172 hunks)
- **DWC3 & Qualcomm Glue (`8` files):** `drivers/usb/dwc3/{core,debug_ipc,drd,dwc3-msm,dwc3-qcom,ep0,gadget,host}.c` — fix `WARN_ON(!dwc->scratchbuf)`, defer `devm_request_irq` until after `dwc3_alloc_event_buffers` with ordered `devm_free_irq` + `cancel_work_sync` in `err2:` unwind, fix `dwc3-msm` OOB/NULL/lock/PM/extcon/power-supply unwinds (`26` hunks), `drd` work/extcon races, `dwc3-qcom` IRQ/clk/extcon leaks, `ep0` req bounds, `gadget` & `host` cleanup bugs.
- **USB PHY, Type-C, Roles, Redriver & Common (`14` files):** `drivers/usb/phy/{phy-generic,phy-msm-snps-hs,phy-msm-ssusb-qmp,phy-qcom-emu,phy}.c`, `drivers/usb/typec/{bus,class,mux,tcpm/tcpm,ucsi/ucsi,ucsi/ucsi_glink}.c`, `drivers/usb/roles/class.c`, `drivers/usb/misc/ssusb-redriver-nb7vpq904m.c`, `drivers/usb/common/debug.c` — cancel `chg_work` in `usb_remove_phy()`, guard `(unsigned int)index >= ARRAY_SIZE(port->plug)` in `typec_altmode_get_plug()`, serialize `ucsi_partner_change` safely under `ucsi->ppm_lock`, protect `sw->registered` under `sw->lock` and guard `sw->dev.parent->driver`, fix `tcpm`/`ucsi_glink`/`nb7vpq904m` bounds, NULLs, and probe unwinds.
- **USB Host & Storage (`11` files):** `drivers/usb/host/{ehci-platform,pci-quirks,xhci-hub,xhci-mem,xhci-pci,xhci-plat,xhci-ring,xhci}.c`, `drivers/usb/storage/{sierra_ms,transport,uas}.c` — fix `xhci-ring` stream dequeue wrap (`ep_ring->dequeue`) & unused `ep` removal, `xhci` `EP_GETTING_NO_STREAMS` error-path rollback, `xhci_free_command` leaks, `xhci_find_raw_port_number` OOB, `dma_get_sgtable` checks, `xhci-mem`/`xhci-plat`/`xhci-hub` leaks & NULL guards, and `sierra_ms`/`transport`/`uas` bounds & cleanup fixes.

### R5-Wave 2A — USB Gadget Framework & Functions (`r5_wave2a_usb_gadget.py`, 36 `.o` audited, 28 files, 201 hunks)
- **UDC, Composite, ConfigFS & Legacy (`4` files):** `drivers/usb/gadget/{udc/core,composite,configfs,legacy/webcam}.c` — fix `android_setup` `!cdev || gi->unbind` UAF guard without lock-order inversion, `udc/core` lookup/teardown races, `composite` descriptor/req bounds & leaks, `webcam` probe unwind.
- **Qualcomm & Android Gadget Functions (`11` files):** `drivers/usb/gadget/function/{f_diag,u_qdss,f_qdss,f_ccid,f_cdev,f_accessory,f_audio_source,f_gsi,rndis,u_ether,f_ncm}.c` — fix `f_diag` irqsave `kref_put`/`ch_lock`/serial `%.*s` OOB/`-EINVAL` store returns, `f_gsi` ctrl release UAF, `gsi_inst_clean` timer/IPC/interf_group leaks & RNDIS bounds (`19` hunks), `f_cdev` `const char *name` mutation removal & ioctl/read/write UAFs (`16` hunks), `f_accessory`/`f_audio_source`/`f_ccid`/`f_ncm`/`rndis`/`u_ether`/`f_qdss`/`u_qdss` bounds, locks, and teardown leaks.
- **Standard Linux Gadget Functions (`13` files):** `drivers/usb/gadget/function/{f_fs,f_mass_storage,u_serial,f_acm,f_serial,f_hid,u_audio,f_uac2,f_midi,f_uvc,uvc_v4l2,uvc_video,uvc_configfs}.c` — fix `f_fs` `func->eps` NULL guard & AIO/epfile leaks, `u_serial` `port->port_usb` recheck after `gs_start_io`, `f_acm`/`f_serial` EP-enabled & connect error propagation, `f_hid` wait/OOB fixes, `u_audio`/`f_uac2`/`f_midi` (`INIT_WORK` + forward-declared `destroy_alsa_device`) UAF & ALSA leaks, and `f_uvc`/`uvc_v4l2`/`uvc_video`/`uvc_configfs` (`target->ci_parent` NULL, `bLength` OOB, `guidFormat` return length `len`, `sizeof(*frm->dw_frame_interval)`).

### R5-Wave 2B — USB Core (`r5_wave2b_usb_core.py`, 20 `.o` audited, 11 files, 29 hunks)
- `drivers/usb/core/{usb.c,config.c,devio.c,driver.c,file.c,hcd.c,hub.h,hub.c,message.c,phy.c,port.c}` — fix `config.c` SuperSpeed/SSP companion descriptor slab-OOB read order (`size < USB_DT_SS_EP_COMP_SIZE` before deref), short config descriptor copy, and BOS skip bounds; fix `devio.c` userspace ioctl bounds/leaks; fix `hcd.c`/`hub.c`/`hub.h`/`message.c`/`driver.c`/`file.c`/`usb.c` refcount, lock, and teardown races; fix `phy.c` `usb_phy_roothub_set_mode` unbalanced `phy_power_off()` unwind (`phy_set_mode(..., PHY_MODE_INVALID)`); fix `port.c` `usb3_lpm_permit_store` lockless child UAF & peer SS port PM refcount imbalance (preserving R1 marker).

### R5-Wave 3 — Power, Charger, Reset, Bluetooth & NFC (`r5_wave3_power_bt_nfc.py`, 39 `.o` audited, 30 files, 185 hunks)
- **Power / Reset / Supply (`7` files — preserves `COS17_QTI_BATT_WLS_REG_FIX`, `COS17_R2_QTI_BATT_TEARDOWN_FIX`, and Xiaomi ADSP GLINK behavior):** `drivers/power/reset/{msm-poweroff,qcom-dload-mode,qcom-reboot-reason}.c`, `drivers/power/supply/{power_supply_core,power_supply_hwmon,qti_battery_charger,qti_typec_class}.c` — fix thermal/hwmon unwind leaks, `qti_battery_charger` bounds/teardown/NULL guards without altering ADSP GLINK handshakes, `qti_typec_class` partner register/unregister NULL & refcount safety, and reset driver `of_node`/ioremap/panic-notifier cleanups.
- **Bluetooth Drivers & NFC (`6` files — preserves R1/R2 NFC markers & keeps shared `L18B` `nfc_ldo` untouched):** `drivers/bluetooth/{btfm_slim,btfm_slim_codec,btpower,btsdio}.c`, `drivers/nfc/qti/{nfc_common,nfc_i2c_drv}.c` — fix `btfm_slim` `nchan > ARRAY_SIZE(ch_h)` OOB & chrdev teardown UAF, `btfm_slim_codec` `BTFM_SLIM_NUM_CODEC_DAIS` OOB, `btpower` regulator/gpio/ioctl bounds & probe unwinds (`13` hunks), `btsdio` skb/func error cleanup, and `nfc_common`/`nfc_i2c_drv` bounds/lock/unwind safety.
- **Bluetooth Core Stack (`17` files — strict lock ordering preserved across HCI/L2CAP/MGMT/RFCOMM/SCO/SMP):** `net/bluetooth/{a2mp,amp,ecdh_helper,hci_conn,hci_core,hci_event,hci_request,hci_sock,hidp/core,l2cap_core,l2cap_sock,mgmt,rfcomm/core,rfcomm/sock,rfcomm/tty,sco,smp}.c` — fix CVE-2020-12352 stack info-leak, `l2cap_core` (`20` hunks) conless unlock/div-by-zero/OOB/UAF/`l2cap_chan_timeout` ref leak, `hci_event` (`18` hunks) remote packet OOB & NULL/lock guards, `rfcomm` (`21` hunks) DLC/session/TTY UAFs, `mgmt` (`11` hunks) & `l2cap_sock` (`10` hunks) bounds/leaks, `sco` (`9` hunks) socket UAFs & negative `optlen`, `hidp/core` remote 0-byte frame OOB reads & `rd_data`/`report_return` leaks, `a2mp`/`amp` heap-OOB/underflow/`ctrl->assoc` leaks, and `smp` keypress OOB & `force_bredr_smp_write` NULL `smp_del_chan`.

### R5-Wave 4 — IOMMU/SMMU, DMA-BUF, DMA Engine & Misc (`r5_wave4_iommu_dmabuf_qseecom.py`, 34 `.o` audited, 20 files, 145 hunks)
- **IOMMU / SMMU (`11` files — preserves `COS17_ARM_SMMU_DT_FMT_FIX`):** `drivers/iommu/{arm-smmu,arm-smmu-qcom,dma-mapping-fast,io-pgtable-fast,dma-iommu,io-pgtable-arm,io-pgtable-arm-v7s,iommu,iommu-logger,iova,msm_dma_iommu_mapping}.c` — fix `arm-smmu` (`18` hunks) `size_t` negative-errno return in `arm_smmu_map_sg`/`arm_smmu_unmap`, uninit `size`, `device_link_remove`, `arm_smmu_handoff_cbs` NULL/OOB `cbndx`, and `arm_smmu_runtime_resume` clk leak; fix `arm-smmu-qcom` power leaks & TBU defer UAF; fix `dma-mapping-fast` `len` vs `size` IOVA leak, `phys==0` `phys_to_page` deref, 32-bit `array_size` overflow, `map_sg` rollback, and `sg_miter_stop` atomic leak; fix `io-pgtable*`/`dma-iommu`/`iova`/`msm_dma_iommu_mapping` refcount/lock/leak bugs.
- **DMA-BUF & DMA Engine (`3` files):** `drivers/dma-buf/dma-buf.c`, `drivers/dma/{dmaengine,qcom/gpi}.c` — fix `dma-buf` attachment/export/mmap error unwinds & refcount leaks, `dmaengine` channel cleanup, and `qcom/gpi` (`16` hunks) ring/channel/TRE OOB, NULL derefs, and probe/remove unwinds.
- **Misc / QSEECOM / HDCP / UID Stats / SRAM / HWID (`6` files — preserves all 3 existing `qseecom.c` `COS17_*` markers & keeps `/sys/hwid` hidden on ColorOS 17):** `drivers/misc/{qseecom,compat_qseecom,hdcp_qseecom,uid_sys_stats,sram,hwid}.c` — fix `qseecom` (`36` hunks) incomplete-cmd loop/clk, union type confusion, firmware `EI_CLASS` OOB & validation, uint32 entry bounds, open/release/shutdown leaks & cursor panic, `-EFAULT` returns, and bus teardown UAF; fix `compat_qseecom` positive `copy_in_user` -> `-EFAULT`; fix `hdcp_qseecom` NULL `sbuf`/`stream_id`, app_start unwind, `tz_ctxhandle`, rx bounds, and bitmask bug; fix `uid_sys_stats`/`sram` locks/bounds/leaks; fix `hwid.c` `hwid_kobj` leak via `kobject_put()` while keeping `/sys/hwid` hidden.

## CI & Live Device Verification
- **GitHub Actions CI (`audit-r5`, GREEN):** run `#50413340367` (commit `756d5c4`, 2026-12-19, `20m01s`, artifact `taoyao-kernel-20261219-0009`, AOSP Clang 20.0.0 `r547379` ThinLTO + BakaSU + SuSFS v2.4.0 + NoMount + `fgetpriority` + BBG + `cos17_rkpvb`):
  - **Patch Step:** `833` `[OK]`, **`0` `[WARN]`**, **`0` `[ERR]`**
  - **Compiler / Linker:** **`0` Clang 20 warnings**, **`0` LLD warnings**, **`0` stack-frame warnings**
  - **Stealth `kallsyms`:** **`0` leaked add-on/ThinLTO symbols** out of **`80,128`** decoded symbols (checked against all exact `kallsyms.c` hidden prefixes + broad stealth patterns); key Round 5 & baseline symbols (`dwc3_probe`, `dwc3_msm_probe`, `xhci_find_new_dequeue_state`, `usb_get_configuration`, `usb_phy_roothub_set_mode`, `qti_typec_partner_register`, `btfm_slim_enable_ch`, `hci_event_packet`, `l2cap_chan_timeout`, `sco_sock_getsockopt`, `arm_smmu_map_sg`, `arm_smmu_handoff_cbs`, `dma_buf_export`, `qseecom_ioctl`, `hdcp2_open_stream`, `cam_sync_free_user_payload`, `ipa3_alloc_counter_id`, `is_ion_dma_buf`, `binder_ioctl`, `icnss_probe`, `smcinvoke_ioctl`, `set_cpu_min_freq`, `set_cpu_max_freq`, `msm_minidump_init`) linked cleanly
  - **Config & Boot-Only Guard:** `CONFIG_TIPC=y` verified; `config.txt` (`177,399 B`) SHA-256 `eae0ffba0442d15c53d43ee226a01aeadeac1ec71c6fe5c2b440e25198aaf35f` (bit-identical to Rounds 1–4); `unzip -tq` `0` errors (`18` entries, `0` `vendor_boot`/`dtbo`/`dtb`)
  - **Kernel Banner:** `Linux version 5.10.305-Arunika-COS17 (build-user@build-host) ... #1 SMP PREEMPT Fri Dec 18 23:59:00 UTC 2026`
  - **Artifact Checksums (`sha256sum -c` PASS):**
    - AK3 Boot-Only ZIP (`19,579,444 B`): `taoyao-Arunika-COS17_COS17_BootOnly_BakaSU_SuSFS240_NoMount_fgetpriority_20261219-0009.zip` — `bd33456944f653685f40f4918ad936e891d61e8bb45e749c6335fb876c6ad007`
    - `Image` (`41,071,104 B`) — `fc776ffd4e4eca311c2ddaf0ba9acd4e7c0dc136a0596c722d06b910cf866ed7`
    - `config.txt` (`177,399 B`) — `eae0ffba0442d15c53d43ee226a01aeadeac1ec71c6fe5c2b440e25198aaf35f`
- **Live Device Verification (`taoyao`, PASSED & LOCKED):**
  - Kernel: `Linux localhost 5.10.305-Arunika-COS17 #1 SMP PREEMPT Fri Dec 18 23:59:00 UTC 2026 aarch64 Toybox`
  - SELinux: `Enforcing`
  - Network Interfaces (`ip -br link`): `rmnet_ipa0` `<UP,LOWER_UP>`, `rmnet_data0@rmnet_ipa0` `<UP,LOWER_UP>`, `rmnet_data1@rmnet_ipa0` `<UP,LOWER_UP>`, `r_rmnet_data0@rmnet_ipa0` `<UP,LOWER_UP>`, `wlan0` `UP`
  - USB / Charging / Type-C: `Charging` (`51%`, `USB_PD`), `/sys/class/typec/` (`port0`, `port0-partner`)
  - NFC / QSEECOM / Stealth HWID: `/dev/nq-nci` (`nfc:nfc`), `/dev/qseecom` (`system:drmrpc`), `HWID_HIDDEN_OK`
  - Kernel Fatal / Error Count (`BUG:`/`Oops:`/`Call trace:`/`KFENCE`/`Kernel panic`/`CAM_ERR`/`SDE_ERROR`/`Timed-out`): **`0`**
  - Round 5 Subsystem Errors (`dwc3`/`xhci`/`typec`/`ucsi`/`qti_battery`/`btfm`/`btpower`/`Bluetooth:`/`nfc_i2c`/`arm-smmu`/`dma-buf`/`qseecom`/`hdcp`): **`0`**
