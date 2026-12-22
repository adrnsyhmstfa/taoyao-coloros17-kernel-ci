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

## Referensi Tambahan: Linux 6.18 (`android17-6.18`) — `redwood` (SM7325)
- **Repo utama:** https://github.com/Suvkernel/redwood-6.18-kernel (`main`, *Suvkernel 4.9.2*, Linux `6.18.39` / ACK `android17-6.18`)
- **Repo pendamping:** https://github.com/Suvkernel/redwood-6.18-modules & https://github.com/Suvkernel/redwood-6.18-devicetrees
- **Perangkat target:** Redmi Note 12 Pro 5G / POCO X5 Pro 5G (`redwood`, satu SoC SM7325/`yupik` dengan `taoyao`).
- **Hal berguna sebagai referensi `yupik` 6.18:**
  - Early boot `yupik` di 6.18, `arm-smmu` (`pgsize_bitmap` & reserved IOVA regions), `IOMMU_IO_PGTABLE_FAST=y` (wajib agar UFS DMA tidak korup).
  - Deep sleep `s2idle` AOSS/CX/DDR (`qcom,lpm-cluster-dev` + governor `TEO`, `qcom_lpm` dimatikan karena panic).
  - `CONFIG_RUST=y` untuk Rust `ashmem` & Rust Binder (`binder.impl=rust`), `CONFIG_IPA3` untuk `datarmnet`, `WCN6750` `qcacld-3.0`, dan USB-Audio QMI offload.
  - Fallback SELinux `redwood.nlmsg_legacy` untuk policy vendor tanpa aturan `allowxperm` 6.18, plus dukungan modul HyperOS 4 (`mi_disp`, `millet`, `metis`, `migt`, `low_lat_mem`).
  - Catatan penting: `coresight-funnel` dan `tz_log` menyebabkan reset SoC dan sengaja tidak dimuat; `qcom_wdt` masih dimatikan.
- **Tidak bisa langsung di-flash ke `taoyao`:** butuh porting DT (`yupik-taoyao.dts` & `taoyao-sm7325-overlay.dtso`) serta driver khusus board `taoyao` (Novatek **NT37701** + `mi_disp` + Optical FOD/LHBM, dual **TFA9874/TFA9873** bukan AW88261, touch Goodix GT9916/FocalTech FT3680, kamera `taoyao`, haptic AW8622x, charger 67W PPS `SVID 0x2717`).
- **Jalur paling masuk akal:** tetap pakai **`5.4.305` R1–R13** untuk harian → mulai dari **`Meddax/taoyao-kernel-6.12`** dulu jika ingin naik versi → baru pertimbangkan **`6.18`** setelah driver `taoyao` matang dan backup `boot`/`vendor_boot`/`dtbo` aman.

