# Xiaomi 12 Lite (`taoyao`) — ColorOS 17 / Android 17 Kernel CI

GitHub Actions CI builder untuk mengompilasi kernel **Linux 5.4 (`taoyao-labs/kernel_xiaomi_taoyao`, branch `lineage-24.0` / `arunika`)** secara native dari source dengan integrasi penuh untuk **ColorOS 17 / OxygenOS 17 (Android 17)** maupun AOSP/Lineage:

## Fitur Terintegrasi
- **Base Source:** `taoyao-labs/kernel_xiaomi_taoyao` (`lineage-24.0` = `5.4.302-Arunika` dengan **MGLRU + BBR2 + LLVM Polly** utuh; opsi `arunika` `5.4.305` juga tersedia di dropdown)
- **KernelSU-Next (`legacy`, `CONFIG_KSU_MANUAL_HOOK=y`)** + **SuSFS `v2.4.0`** (non-GKI 5.4 + WildKernels v2.4.0 fixes)
- **NoMount (`maxsteeel/nomount`, `CONFIG_NOMOUNT=y`)** — built-in VFS path redirect tanpa mount trace
- **`fgetpriority` (`aerath-stuff/fgetpriority`, `CONFIG_FGETPRIORITY=y`)** — built-in syscall filter untuk HMA/HMAL/HMA-OSS
- **ColorOS 17 / Android 17 Native Support (`coloros17_mode=true`):**
  - Spoof native UTS `5.4.xxx` → **`5.10.xxx`** di `init/version.c` (kompatibel Android 17 `NetBpfLoad` tanpa merusak ABI driver 5.4)
  - Native **SELinux Enforcing gate** (`security/selinux/{hooks.c,selinuxfs.c}`) agar `second_stage` init ColorOS 17 tidak hang lalu Enforcing penuh
  - Paket **Boot-Only AnyKernel3 ZIP** (AMAN: tidak menyentuh `vendor_boot` maupun `dtbo` ColorOS 17!)
- **RAM, ZRAM & VM Tuning (`ram_vm_tuning=true`):**
  - **MGLRU** (`min_ttl = 1000ms`) + **`CONFIG_MEMCG=y`**
  - **ZRAM default `zstd`** + **`page_cluster = 0`**
  - `vm_swappiness=110`, `vfs_cache_pressure=80`, `watermark_scale_factor=125`
- **Zero-Debug Release Strip (`strip_debug=true`):** mematikan `DEBUG_KERNEL`, `DEBUG_FS`, `IKHEADERS`, `PAGE_OWNER`, `UPROBES`, `SCHED_DEBUG`, `DYNAMIC_DEBUG`, `KGSL_CONTEXT_DEBUG`, `DEBUG_INFO_BTF_SYSFS`, `KSU_SUSFS_ENABLE_LOG`.
- **Verifikasi Otomatis:** memeriksa `.config`, banner `5.10.x`, dan simbol `kernelsu_init`, `susfs_init`, `nomount`, `fgetpriority` di `System.map` sebelum packing ZIP.

## Cara Pakai di GitHub
1. Buat repository baru di GitHub Anda (misal `taoyao-coloros17-kernel-ci`, disarankan **Public** agar kuota GitHub Actions gratis tidak terbatas).
2. Upload isi folder ini (`.github/workflows/build-taoyao-cos17-kernel.yml`, `scripts/apply_cos17_patches.py`, `scripts/pack_ak3.sh`, `README.md`) ke branch `main`.
3. Buka tab **Actions** → pilih **Build Xiaomi 12 Lite (taoyao) ColorOS 17 Kernel** → klik **Run workflow**.
4. Tunggu ~12–18 menit → unduh ZIP AnyKernel3 + `Image` + `SHA256SUMS.txt` dari bagian **Artifacts** (atau **Releases** jika `publish_release` dicentang).
5. Flash ZIP AnyKernel3 lewat **KernelSU Next Manager / OrangeFox** (aman, boot-only).
