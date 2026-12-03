# AGENTS.md — Xiaomi 12 Lite (`taoyao`) Kernel CI & ROM Porting Context

## 1. User Preferences & Communication
- **Language:** Respond in **Bahasa Indonesia**, concise, honest, evidence-based (never guess or overpromise before checking binaries/configs/logs).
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
- **Upstream Kernel Tree:** `taoyao-labs/kernel_xiaomi_taoyao`
  - `lineage-24.0` (`5.4.302-Arunika`): **Preferred for ColorOS 17** — includes **MGLRU** (`CONFIG_LRU_GEN`), **TCP BBR2**, `CONFIG_DM_USER`, `CONFIG_BOOT_CONFIG`, `CONFIG_LLVM_POLLY`.
  - `arunika` (`5.4.305-Arunika`): Latest upstream 5.4.305, but lacks MGLRU, BBR2, and `DM_USER` in source.
- **Integrated Stack:**
  - **KernelSU-Next `v3.4.0-legacy`** (`CONFIG_KSU_MANUAL_HOOK=y`, official manager cert `79e590113c4c4c0c222978e413a5faa801666957b1212a328e46c00c69821bf7`) + **SuSFS `v2.4.0`** (`JackA1ltman/NonGKI_Kernel_Build_2nd` `susfs_patch_to_5.4.patch` + `susfs_inline_hook_patches.sh`).
  - **NoMount** (`maxsteeel/nomount`, `CONFIG_NOMOUNT=y`).
  - **`fgetpriority`** (`aerath-stuff/fgetpriority`, `CONFIG_FGETPRIORITY=y`).
  - **Baseband Guard** (`vc-teahouse/Baseband-guard`, `CONFIG_BBG=y`, `CONFIG_BBG_BLOCK_BOOT=n`, LSM `baseband_guard`).
  - **Re:Kernel** (`CONFIG_REKERNEL=y` + `CONFIG_PSI=y` + `CONFIG_FREEZER=y` + `CONFIG_CGROUP_FREEZER=y`).
  - **RAM / ZRAM / Stealth:** ZRAM default `zstd` + 90s boot-guard in `comp_algorithm_store`, `page_cluster=0`, MGLRU `min_ttl=1000ms`, `vm_swappiness=110`, `vfs_cache_pressure=80`, `watermark_scale_factor=125`, `CONFIG_IKCONFIG_PROC=n` (hides `/proc/config.gz`), and all debug/profiler/UPROBES/IKHEADERS/KGSL_DEBUG configs disabled.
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

## 5. Google Drive 400 GB Asset Inventory (Primary Archive)
- **Full Technical Handoff (Sections 1–81):** `HANDOFF_TAOYAO_COLOROS17_PORT.md` — Drive ID `1eBHguy6oZkimdm3PLB1FvHIvCHAvxJHm`
- **Root Folders:**
  - `OxygenOS17_OP13R_Xiaomi12Lite_taoyao_Port`: `1v_azplT-EBozRdngOVVr8olYDfJ3ce05`
    - `Kernel_and_Recovery`: `1QMwZnCl7loSU-GVzGTBN5BHLMiIue9CN` (includes `taoyao_coloros17_kernel_ci.zip` `1sNQfeH6TUsoTnFcsgoG6qGNqktmccCZb`, Arunika v5.1 `boot.img`/AK3, OrangeFox R12.0)
    - `KSU_Modules_and_Fixes`: `1Y59XkcNA4FLvYFetvq5pPHzNVfNYXdHh`
    - `Archive_MDs_and_Scripts`: `15KNxYXI103dyH-5ki_mm84mO7W_a0wA6`
    - Master ROM ColorOS 17 v1.9 (`0` KSU modules): `1ce22khzPn59Dn7-Tsef2k7qxxgX9jV5F` (PixelDrain mirror: `https://pixeldrain.com/u/QC9zqGjw`; Telegraph Changelog: `https://telegra.ph/ColorOS-17-Xiaomi-12-Lite-12-03`)
  - `PixelOS17_lisa_Xiaomi12Lite_taoyao_Port`: `1_b4e1dtwnWxqQG0flk6NcqKtgto3hLjR`
    - `PixelOS_17.0_lisa_Port_Xiaomi12Lite_taoyao_v1.0.zip`: `1MOwsAY_Fkiet2nir7tgMFcmPUil0lbBe` (`3.342 GiB`, SHA-256 `872b2a8f875f8b799d45e37c20c415f58dc4645e6ca4f9563a267603f9410dbb`)
  - `Taoyao_HyperOS3_Port`: `1IqC5dTulsVTdqqwJDTZUOTkmNN3nsC9W`
  - `NothingOS5_Asteroids_Xiaomi12Lite_taoyao_Port`: `14aCvez4fu_iAao1upL8Shpr5mIDKi4k1`
