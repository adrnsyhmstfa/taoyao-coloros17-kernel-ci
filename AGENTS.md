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
- **Kernel Tree:** `adrnsyhmstfa/kernel_xiaomi_taoyao` (branch `lineage-24.0-arunika`, latest `d531f31`; lineage-24.0 + 42 arunika driver fixes + OpenELA 5.4.305), `5.10.305-Arunika-COS17`.
- **Integrated Stack:** **BakaSU** (`main`, UAPI 6; Manager `BakaSU_v4.2.0-rc3_35304-arm64-v8a-release.apk`, Drive `1PY38qUAcTFCImtcKMyaOSl2rgV_4iOXr`) + **SuSFS v2.4.0** inline hook (incl. `fs/proc/fd.c` fdinfo fix), NoMount, `fgetpriority`, Baseband Guard, Re:Kernel, ZRAM writeback, F2FS LZ4/ZSTD, BBR2+FQ, Kyber, no DWARF/debugfs/ftrace, `CONFIG_IKCONFIG_PROC=n`.
- **Latest green CI:** run `#47678243790` (commit `da138e0`), `Image` SHA-256 `53ff158b1fac72a9391bad25267469239054e8535cc858e53653719632406e63`.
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

## 5. Google Drive Inventory
- **Full Handoff (Sections 1–84.A):** `HANDOFF_TAOYAO_COLOROS17_PORT.md` — `1eBHguy6oZkimdm3PLB1FvHIvCHAvxJHm`
- `AGENTS.md`: `117Qb1wH47AIb8kDMLz6LxT8ZtXhZ4zbW`; scripts backup `taoyao_all_scripts_20261207.tar.gz`: `1VLiksLsMvFfI5twNZLICqw8Nmir9MG9s` in `Archive_MDs_and_Scripts` `15KNxYXI103dyH-5ki_mm84mO7W_a0wA6`
- ROM folder `OxygenOS17_OP13R_Xiaomi12Lite_taoyao_Port`: `1v_azplT-EBozRdngOVVr8olYDfJ3ce05`
  - **v2.2:** Drive `16v3kf85GT2Jfsanq4iIpEfkrlMGf2IIB` (.sha256 `1gS87KRjjjmrzgVwpzH6o0vWAbGXQMsrr`), PixelDrain `https://pixeldrain.com/u/6Htib7F4`
  - v2.1 `1Xr38-_vLZ0Lmr5mJdLI5iFg5i42KPmdt`, v2.0 `1k5K6QTBMHJ-uvmx9iNFcGdON3egBic9V`, v1.9 `1ce22khzPn59Dn7-Tsef2k7qxxgX9jV5F`
  - `KSU_Modules_and_Fixes` `1Y59XkcNA4FLvYFetvq5pPHzNVfNYXdHh`; `Kernel_and_Recovery` `1QMwZnCl7loSU-GVzGTBN5BHLMiIue9CN`
- `PixelOS17_lisa_Xiaomi12Lite_taoyao_Port` `1_b4e1dtwnWxqQG0flk6NcqKtgto3hLjR`; `Taoyao_HyperOS3_Port` `1IqC5dTulsVTdqqwJDTZUOTkmNN3nsC9W`; `NothingOS5_Asteroids_Xiaomi12Lite_taoyao_Port` `14aCvez4fu_iAao1upL8Shpr5mIDKi4k1`

## 6. Session Handoff (2026-12-12)
- **CI repo `main`:** `d4743fb` (docs on top of `da138e0`). **Kernel repo `lineage-24.0-arunika`:** `d531f31` (clean, do not touch; test only in `/tmp` clones).
- **Builds:** green `#47678243790` (`da138e0`). New run `#48982801588` triggered 2026-12-12 (picks BakaSU `main` `ee6f4c6d`, ksud/manager-only changes after `8b98ae91`; no kernel-side change, UAPI 6, no new release beyond `v4.2.0-rc3`). Check: `gh run view 48982801588 --repo adrnsyhmstfa/taoyao-coloros17-kernel-ci --json status,conclusion`.
- **Open items:** Duck Detector `@localhost` left as-is (false positive); KeyMint VINTF mismatch is TEE/TrickyStore layer (check `/data/adb/tricky_store/target.txt`); optional audit of user's 10 KSU modules; Instagram Story cutout polish (HANDOFF §84.A).
- **Reminders:** answer in Bahasa Indonesia; always remind FULL reboot after flashing/module changes; use `/usr/bin/python3` for PyYAML checks; never print tokens.
