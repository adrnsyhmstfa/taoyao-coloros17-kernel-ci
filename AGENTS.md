# AGENTS.md — Xiaomi 12 Lite (`taoyao`) Kernel CI & ROM Porting Context

## 1. User Preferences & Communication
- **Language:** Respond in **Bahasa Indonesia**, concise, honest, evidence-based (never guess or overpromise before checking binaries/configs/logs).
- **Hard rules:** ALWAYS remind FULL REBOOT (never Soft Reboot). NEVER use `resetprop` (even in comments) in shell/.rc. NEVER re-sign `SystemUI.apk`. NEVER touch `ro.sf.lcd_density=440`. NEVER enable `skiavk`/`use_vulkan`. KEEP `persist.renderengine.window_blur_kawase2_preallocate_buffers=false`. `UnlockClockSmoothFix` stays SKIPPED.
- **Security:** NEVER print, commit, or write tokens, API keys, or credentials into any file, script, or log. NEVER instruct the user to relock the bootloader.

## 2. Target Hardware (`taoyao`)
- **Device:** Xiaomi 12 Lite 5G (`taoyao`, model `2203129G`, Qualcomm SM7325 Snapdragon 778G, Adreno 642L, 6/8 GB LPDDR4X).
- **Display:** 6.55" 1080×2400 120Hz AMOLED (Novatek `NT37701`), asymmetrical factory corner bezels, punch-hole center `(540, 62.5)`, Optical FOD at `540|2149|103`.
- **Dynamic Super Geometry:** `BOARD_SUPER_PARTITION_SIZE = 9126805504` (`8.500 GiB`), `qti_dynamic_partitions_a/b = 9122611200` (`8,700 MiB`), LP Metadata v10.0, `metadata_max_size = 65536`, `metadata_slot_count = 3`, alignment `1 MiB`.
- **Charger Hardware Reality:** Controlled by closed Xiaomi ADSP firmware via GLINK (`qti_battery_charger`). **NO true bypass charging** (`night_charging`, `charging_enabled`, `charge_control_limit` are ignored by ADSP). Only `/sys/class/qcom-battery/input_suspend=1` cuts charging current.
- **Required Stock Firmware Base:** Latest HyperOS 1 (`OS1.0.29.0.ULIIDXM` / `OS1.0.39.0.ULIEUXM`).

## 3. GitHub Kernel CI Repository (`adrnsyhmstfa/taoyao-coloros17-kernel-ci`)
- **Structure:**
  - `.github/workflows/build-taoyao-cos17-kernel.yml` — Manual `workflow_dispatch` CI (`ubuntu-24.04`, AOSP Clang `r547379` LLVM 20).
  - `scripts/apply_cos17_patches.py` — Native C source & `taoyao_defconfig` patcher.
  - `scripts/pack_ak3.sh` — ColorOS 17-safe **Boot-Only AnyKernel3** packager.
- **Kernel Tree:** `adrnsyhmstfa/kernel_xiaomi_taoyao` (branch `lineage-24.0-arunika`, latest `d531f31`; lineage-24.0 + 42 arunika driver fixes + OpenELA 5.4.305), `5.10.305-Arunika-COS17` (keep tree clean; test only in `/tmp` clones).
- **Integrated Stack:** **BakaSU** (`main` @ `ee6f4c6d`, clean version name `v4.2.0-rc3-ee6f4c6d`, `35308`, UAPI 6, `COS17_STEALTH_SUPERCALL` gate; Manager `BakaSU_v4.2.0-rc3_35304-arm64-v8a-release.apk`, Drive `1PY38qUAcTFCImtcKMyaOSl2rgV_4iOXr`) + **SuSFS v2.4.0** inline hook (incl. build-time `kallsyms` hide via `scripts/kallsyms.c` + `fs/proc/fd.c` fdinfo fix), NoMount, `fgetpriority`, Baseband Guard, Re:Kernel, ZRAM writeback, F2FS LZ4/ZSTD, BBR2+FQ (+ optional `NET_SCH_CAKE`), `IP_NF_TARGET_TTL`/`IP6_NF_TARGET_HL`/`NETFILTER_XT_TARGET_HL`, Kyber, no DWARF/debugfs/ftrace + 9 extra Qualcomm debug flags stripped (keeping `CONFIG_PROFILING=y`/`CONFIG_UID_SYS_STATS=y`), stock `build-user@build-host`, app-UID (`app_id >= 10000`) `-EACCES` stealth gates on `/proc/config.gz` (`CONFIG_IKCONFIG_PROC=y`) and `/proc/version`.
- **Latest green CI:** run `#49115172637` (commit `0a792a9`, 2026-12-13), `Image` SHA-256 `5456c9c0ef6a92acfb0676ddd0391eec4b46bbbb2a8026db0d70a9f3d05f922f`, AK3 Boot-Only ZIP SHA-256 `db4f02ce89bf10700ca2d4c8bd987d3a2eee589ba2c2bd1e0d8b3d23e0905044` (replaces ROM v2.2 baked `#47678243790` in `v2.3`).
- **CRITICAL CI RULES (DO NOT BREAK!):**
  1. **NEVER touch `Makefile` `PATCHLEVEL`** (breaks `LINUX_VERSION_CODE` across 5.4 drivers/KSU/SuSFS). Spoof Android 17 `5.10.xxx` UTS **ONLY** in `init/version.c`.
  2. **NEVER overwrite `vendor_boot` or `dtbo`** in ColorOS 17 AnyKernel3 ZIPs (`coloros17_mode=true` MUST stay Boot-Only).
  3. **ColorOS 17 SELinux Enforcing Gate:** `security/selinux/hooks.c` boots permissive at `selinux_init`, `security/selinux/selinuxfs.c` ignores `current->comm == "init"` enforce flip during `second_stage`, allowing userspace `setenforce 1` to enforce cleanly.
  4. **GitHub Actions Constraints:** Maximum **10** `workflow_dispatch.inputs`; always pass `--localversion="${{ inputs.localversion }}"` with `=` (leading `-`); always set `DEBIAN_FRONTEND=noninteractive` & `NEEDRESTART_MODE=a` for `apt-get`.

## 4. ROM Porting Engineering Rules (ColorOS 17 / PixelOS 17 / HyperOS 3)
- Always verify modified **ext4** partitions with `e2fsck -fn == 0` and **EROFS** partitions with `fsck.erofs`.
- Always preserve exact `uid:gid`, octal `mode`, and NUL-terminated `security.selinux` / `security.capability` xattrs.
- Always run FULL 10-CIL `secilc -m -M true -G -N -c 30` cross-partition SELinux verification (`rc=0`) before packing `super.img`.
- Always verify ALL partition SHA-256s + ALL 6 LP metadata slots directly from the final sparse `super.img` (using `repack_super_all.py`, never raw `lpunpack` on sparse images), and run `unzip -tq` (0 errors) before release.
- `vbmeta.img` & `vbmeta_system.img` must be flashed with `--disable-verity --disable-verification`.

## 4b. ROM State (Master ROM v2.2, `0` KSU modules)
- **`Port_ColorOS_OP13R_17.0.0.105_Xiaomi12Lite.zip`** (6,080,627,551 B, SHA-256 `bb5de6944d29e0d9252e3f9ebedc567971ce50fb8be9df35522f4486c9b20e4b`). Builder: `scripts/polish_v22_bake.py`.
- Bakes: BrightnessHapticsFix v1.0, FodStuckIconFix v1.2 (+ APEX dm guard), LockscreenColorModeFix v1.0, ControlCenterSize480 v1.3 (`TaoyaoControlCenterOpt480RRO`, priority 997, blur_radius 140, BlurService 120Hz pacing 2/1/8/16), kernel `#47678243790`, BakaSU APK in `Root/`.
- **Pending polish (HANDOFF §84.A):** Instagram Story cutout overlap (Android 17 edge-to-edge). Live fix: `Settings.Global cutout_hide_app_list` (comma-separated). Optional RRO `config_mainBuiltInDisplayCutoutRectApproximation` → literal rect `M 480,0 h 98 v 98 h -98 Z @left`.
- Upload large files sequentially; separate `zip -r -1`; always `unzip -tq`.

## 4c. Locked Post-v2.2 Updates (`2026-12-13`)
- **ControlCenterSize480 `v1.5` LOCKED (`2.88%` jank live-verified, HANDOFF §84.C):** `Taoyao_OP13R_ControlCenterSize480_v1.5_KSU.zip` (Drive `17biVQo_KVft7VCn7w0b0z7sFPlew4Pbp`, builder `scripts/build_control_center_480_smooth_v15_ksu.py`). Fixes SF half-vsync blur subtraction (`18/16` pacing), disables SystemUI first-pull memory/cache/filepage trim (`persist.systemui.trim.*`), uses 120ms SM7325 IRQ boost + cooled 32-node `powerhint.json` + Smart AOT.
- **Hybrid Fastboot + OrangeFox R12.9 — Stage 1 LIVE-PASSED 100% (HANDOFF §85.3):** `vendor_boot_ofox_r129.img` (Drive `1A_vOZrSpG2cdSJ0JgQPiiCVB9mzyaqHZ`, `49.49 MiB`, SHA-256 `490b10eb1505362196e20bd98e88cf4fb2af0715c8661ecc0621b3134735b734`, builder `scripts/build_vendor_boot_ofox_r129.py`). Verified on-device: normal ColorOS 17 boot, OrangeFox R12.9 boot, and Android 17 FBE `/data` decryption (`/sdcard` readable). Stock `v2.2` rollback image: `vendor_boot_stock_v22.img` (Drive `1UBDo4QKeqiFAqE3zlGJbf-PRVbhU7HUV`).
- **Stage 2 Opsi 1 Hybrid `v2.2` ZIP LIVE-PASSED 100% ON DEVICE (Dirty Upgrade, HANDOFF §85.5):** `Port_ColorOS_OP13R_17.0.0.105_Xiaomi12Lite_v2.2_Hybrid_OFOX_R129.zip` (`6,008,031,068 B`, SHA-256 `68625a9f3453137723233194640fb9efa63f19624380546019ae2ee7fb4b7344`, `/storage/emulated/0/Download/`). Fixed OFOX AOSP `ziptool -p` OOM `SIGABRT` (`rc=134`) on >4 GiB entries using custom static freestanding `aarch64` `zipstream` (`scripts/zipstream.c`, `18 KiB`, ~2.2 MiB constant RAM) + `simg2block` (`scripts/simg2block.c`, `5.1 KiB`), pure-shell `update-binary` (`scripts/taoyao_hybrid_update_binary.sh`, `11,034 B`, `fox_zip_installer_code == 0`, zero `resetprop`, Pass 1 SHA-256 before write, anti-unmap `/data`, `bootctl set-active-boot-slot 0`), and ZIP64 layout (`scripts/build_hybrid_v22_zip.py` & `scripts/repack_hybrid_v22_zipstream.py`, `22` entries, `super.img` VERY LAST). Verified live post-boot: `5.10.305-Arunika-COS17`, slot `_a`, `15/15` `_a` logical partitions, all 10 BakaSU/KSU modules intact, VoLTE `v1.4` `MMTEL READY`. Next optional: Drive upload of Hybrid `v2.2` ZIP or Opsi 2 (`v2.3`).
- **VoLTE / IMS HIDL `@1.7` Fix `v1.4` LIVE-VERIFIED (HANDOFF §86):** `Taoyao_OP13R_VoLTE_HIDL_Fix_v1.4_KSU.zip` (Drive `18hsqNc8Rn9BIXIoWotuRByMn4sbkSMqt`, `583,721 B`, SHA-256 `33e0ccc6ebc022544e1f6e54b99cf745bb44a8dba0883aba8df78bf61bbbe366`, builder `scripts/build_volte_hidl_fix_v14_ksu.py`). Uses non-MIUI SM7325 `Spacewar` `ims.apk` (zero `sharedUserId`, dual AIDL+HIDL `@1.0..1.9`) + `Spacewar` `libimsmedia_jni.so`/`libimscamera_jni.so` in `system/system_ext/lib64/` + bidirectional `hwbinder`/`rild`/`vendor_radio_prop` `sepolicy.rule` + `package_cache` purge & `oat/` empty bind-mount. Live-verified on both SIMs (`51010`/`51089`): `MMTEL state=READY`, `isBound=true`, zero crash, zero SELinux AVC.
- **Show Fingerprint Icon Toggle Fix `v1.0` LIVE-VERIFIED (HANDOFF §87):** `Taoyao_OP13R_FodIconToggleFix_v1.0_KSU.zip` (Drive `1wOefXpfjbD4BIc0XCg-MEgzcB6FmZJ0w`, `9,737 B`, SHA-256 `5a9128c20f00f762bff2e2e68442379db400767d83432addadf6a7db2a4b7f97`, builder `scripts/build_fod_icon_toggle_fix_v10_ksu.py`). Non-locking guard on `/system/bin/taoyao_boot_init.sh` line 45 so `show_fingerprint_when_screen_off=0` persists across FULL REBOOT.
- **MiuiCamera VLOG Mode Fix `v1.0` LIVE-VERIFIED (HANDOFF §88):** `Taoyao_OP13R_MiuiCameraVlogFix_v1.0_KSU.zip` (Drive `17T4nRBEQYA452U-CbTWt0Z2xOzmfPl-d`, `2,824 B`, SHA-256 `d366cd3e6a519a0b3a466b954acd03b6fce3e5f205ed0aac1f01a98551b72edd`, builder `scripts/build_miuicamera_vlog_fix_v10_ksu.py`). 8-byte in-place patch at `0x601014` (`mov w0, #1; ret`) in Qigsaw `libvvmediaeditor.so` bypassing `ro.product.brand` check without touching global brand prop.
- **Kernel CI `#49115172637` LOCKED FOR `v2.3` (HANDOFF §89):** BakaSU `v4.2.0-rc3-ee6f4c6d` (`35308/6`, clean version name without `-dirty`), SuSFS v2.4.0 build-time `kallsyms` hide, Paket 1 (`NET_SCH_CAKE`, TTL/HL targets, 9 extra Qualcomm debug flags stripped while preserving `CONFIG_PROFILING`/`CONFIG_UID_SYS_STATS=y`), stock `build-user@build-host`, and `/proc/version` app-UID (`(current_uid().val % 100000) >= 10000` → `-EACCES`) gate eliminating Duck Detector `@ mentions` (`@localhost`).
- **LineageOS Health HAL Removal LOCKED FOR `v2.3` (NO `service.d` script, HANDOFF §89):** Permanently delete ONLY 3 files from `vendor` when baking `v2.3` to fix Duck Detector `[▲ WARNING] Custom ROM` (`vendor.lineage.health.IChargingControl/default` & `IFastCharge/default`): `/vendor/bin/hw/vendor.lineage.health-service.default`, `/vendor/etc/init/vendor.lineage.health-service.default.rc`, `/vendor/etc/vintf/manifest/vendor.lineage.health-service.default.xml`. Live-verified on device: zero VINTF `compatibility_matrix` references across all partitions (`vendor`/`system`/`system_ext`/`product`/`odm`), Duck Detector `Custom ROM` turns Clean, and fast charging (`USB_PD` 8.81V, `4.32V | 4897 mA | 21.1W @ 41.0°C`, `batterysecret`, `mi_thermald`, `android.hardware.health-service.qti`, OPLUS `ChargeFastCharger=true`) stays 100% normal. **NEVER delete** `android.hardware.ir-service.lineage` or `android.hardware.power-service.lineage-libperfmgr`.

## 5. Google Drive Inventory
- **Full Handoff (Sections 1–89):** `HANDOFF_TAOYAO_COLOROS17_PORT.md` — `1eBHguy6oZkimdm3PLB1FvHIvCHAvxJHm`
- `AGENTS.md`: `117Qb1wH47AIb8kDMLz6LxT8ZtXhZ4zbW`; latest sanitized scripts archive `taoyao_all_scripts_20261213.tar.gz`: `1t5fZFFcBxmXewZ38RAbgjibSra2sQEgm` in `Archive_MDs_and_Scripts` `15KNxYXI103dyH-5ki_mm84mO7W_a0wA6` (previous: `taoyao_all_scripts_20261207.tar.gz` `1VLiksLsMvFfI5twNZLICqw8Nmir9MG9s`)
- ROM folder `OxygenOS17_OP13R_Xiaomi12Lite_taoyao_Port`: `1v_azplT-EBozRdngOVVr8olYDfJ3ce05`
  - **v2.2:** Drive `16v3kf85GT2Jfsanq4iIpEfkrlMGf2IIB` (.sha256 `1gS87KRjjjmrzgVwpzH6o0vWAbGXQMsrr`), PixelDrain `https://pixeldrain.com/u/6Htib7F4`
  - v2.1 `1Xr38-_vLZ0Lmr5mJdLI5iFg5i42KPmdt`, v2.0 `1k5K6QTBMHJ-uvmx9iNFcGdON3egBic9V`, v1.9 `1ce22khzPn59Dn7-Tsef2k7qxxgX9jV5F`
  - `KSU_Modules_and_Fixes` `1Y59XkcNA4FLvYFetvq5pPHzNVfNYXdHh`:
    - `Taoyao_OP13R_ControlCenterSize480_v1.5_KSU.zip`: `17biVQo_KVft7VCn7w0b0z7sFPlew4Pbp`
    - `Taoyao_OP13R_VoLTE_HIDL_Fix_v1.4_KSU.zip`: `18hsqNc8Rn9BIXIoWotuRByMn4sbkSMqt`
    - `Taoyao_OP13R_FodIconToggleFix_v1.0_KSU.zip`: `1wOefXpfjbD4BIc0XCg-MEgzcB6FmZJ0w`
    - `Taoyao_OP13R_MiuiCameraVlogFix_v1.0_KSU.zip`: `17T4nRBEQYA452U-CbTWt0Z2xOzmfPl-d`
    - `vendor_boot_ofox_r129.img`: `1A_vOZrSpG2cdSJ0JgQPiiCVB9mzyaqHZ`
    - `vendor_boot_stock_v22.img`: `1UBDo4QKeqiFAqE3zlGJbf-PRVbhU7HUV`
  - `Kernel_and_Recovery`: `1QMwZnCl7loSU-GVzGTBN5BHLMiIue9CN`
- `PixelOS17_lisa_Xiaomi12Lite_taoyao_Port` `1_b4e1dtwnWxqQG0flk6NcqKtgto3hLjR`; `Taoyao_HyperOS3_Port` `1IqC5dTulsVTdqqwJDTZUOTkmNN3nsC9W`; `NothingOS5_Asteroids_Xiaomi12Lite_taoyao_Port` `14aCvez4fu_iAao1upL8Shpr5mIDKi4k1`

## 6. Session Handoff (2026-12-13)
- **CI repo `main`:** `0a792a9` (+ docs lock commit on top). **Kernel repo `lineage-24.0-arunika`:** `d531f31` (clean, do not touch; test only in `/tmp` clones).
- **Latest green CI:** `#49115172637` (`0a792a9`) — artifact `taoyao-kernel-20261213-1341` (`19,760,964 B` AK3 Boot-Only ZIP), BakaSU `v4.2.0-rc3-ee6f4c6d` (`35308/6`, UAPI 6, no `-dirty`), SuSFS v2.4.0 build-time `kallsyms` hide, Paket 1, stock `build-user@build-host` + `/proc/version` app-UID `-EACCES` gate.
- **Upstream BakaSU note:** `dev` (PR `#699`, open) bumps UAPI to `7`; keep CI on `main` (UAPI `6`) for daily compatibility until `#699` lands and Manager is updated together.
- **Open items:** `KeyMint VINTF` mismatch in Duck Detector (`keymaster=41, attestation=3` vs `@4.1`) is TEE/TrickyStore layer; Instagram Story cutout/statusbar polish (HANDOFF §84.A / §86.1); assemble ROM `v2.3` including locked §84.C–§89 items.
- **Reminders:** respond in Bahasa Indonesia; ALWAYS remind FULL REBOOT after flashing/module changes; use `/usr/bin/python3` for PyYAML checks; never print tokens.
