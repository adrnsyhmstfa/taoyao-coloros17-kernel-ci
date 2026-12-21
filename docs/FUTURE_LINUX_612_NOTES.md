# Catatan Riset Masa Depan: Porting `taoyao` ke Linux 6.12 LTS

> **Status:** Disimpan sebagai referensi saja (**belum dikerjakan**, kernel `5.4.305` R1–R13 tetap jadi baseline aktif & stabil di `main`).

## Upstream yang Sudah Ada di GitHub
- **Repo utama:** https://github.com/Meddax/taoyao-kernel-6.12 (`linux-6.12`, rilis `v0.34`, Linux `6.12.96 LTS` / `android16-6.12` GKI)
- **Isi penting:** Sudah mem-port driver `LA.UM.9.14` (`msm_drm`/`mi_disp` NT37701 120Hz/FOD/LHBM, `camera` Spectra 570L, `audio` + dual `tfa9874`, `msm_kgsl`, `msm-vidc`, `qcacld-3.0`, `dataipa`/`rmnet`, `qti_battery_charger` 67W PPS, `goodix`/`focaltech`/`aw8622x`, NFC) + bridge kompatibilitas blob `/vendor` 5.4 (`/dev/ion`, `taoyao_perf_compat.c`, Rust `ashmem`, `SuSFS v2.4.0`, `Baseband Guard`).
- **Verifikasi upstream saat ini:** Stock HyperOS/MIUI & AOSP (belum ColorOS 17).

## 4 Catatan Wajib Sebelum Porting ke ColorOS 17
1. **Wajib flash `boot` + `vendor_boot` + `dtbo` (bukan Boot-Only):**
   `CONFIG_MODULES=y` (GKI modular dengan ratusan `.ko` first-stage di `vendor_boot` + DTB/DTBO baru). Installer `anykernel/ty-lib.sh` me-repack `vendor_boot` dan membuat restore ZIP otomatis ke `/sdcard/taoyao-6.12-backup/`. **Risiko lebih tinggi** dibanding Boot-Only — wajib punya backup `boot`/`vendor_boot`/`dtbo` dulu (terutama bila tanpa PC).
2. **Kompatibilitas ColorOS 17:**
   - Port `COS17_ENFORCE_GATE` + `COS17_ZYGOTE_SECCOMP_GATE` ke `security/selinux/` Linux 6.12.
   - Ubah `CONFIG_TIPC=m` → `CONFIG_TIPC=y` di `taoyao_defconfig` agar `netmgrd`/sinyal seluler tetap aman.
   - Cek kompatibilitas `fstab` / ramdisk `vendor_boot` ColorOS 17 serta node FOD/AOD ColorOS.
3. **Root & Stealth Stack:**
   Upstream memakai SukiSU-Nova + `CONFIG_MODULES=y`. Jika ingin mempertahankan BakaSU + NoMount + `fgetpriority` + `cos17_rkpvb` + stealth `kallsyms`, semua patch perlu di-port dan diuji ulang pada arsitektur modular 6.12.
4. **Prosedur Uji:**
   Selalu simpan backup `boot`/`vendor_boot`/`dtbo` sebelum uji flash, dan **wajib FULL REBOOT (jangan Soft Reboot)**.
