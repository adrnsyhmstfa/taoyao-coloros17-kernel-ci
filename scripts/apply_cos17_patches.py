
#!/usr/bin/env python3
"""
Native source patcher for Xiaomi 12 Lite (taoyao, SM7325) Linux 5.4 kernel
targeting ColorOS 17 / Android 17 (SDK 37):
  1. Native UTS release spoof (5.4.xxx -> 5.10.xxx) in init/version.c (NetBpfLoad A17)
     WITHOUT touching Makefile LINUX_VERSION_CODE (preserves 100% 5.4 driver/KSU/SuSFS ABI!)
  2. Native ColorOS 17 SELinux Enforcing gate in security/selinux/{hooks.c,selinuxfs.c}
  3. Native ZRAM zstd default + page_cluster=0 + MGLRU 1000ms + VM tuning
  4. Release defconfig hygiene (MGLRU + MEMCG + BBR2 + EROFS HIPRI + KSU-Next + SuSFS 2.4.0
     + NoMount + fgetpriority + Zero Debug overhead)
"""
import argparse
import os
import re
import subprocess
import sys


def patch_file(path: str, desc: str, transform) -> None:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing kernel source file: {path}")
    orig = open(path, "r", encoding="utf-8").read()
    new = transform(orig)
    if new == orig:
        print(f"[WARN] No change needed / already applied: {desc} ({path})")
        return
    open(path, "w", encoding="utf-8").write(new)
    print(f"[OK] Patched {desc} ({path})")


def patch_uts_510(kroot: str, localversion: str) -> None:
    # Read SUBLEVEL from Makefile
    mk = open(os.path.join(kroot, "Makefile"), "r", encoding="utf-8").read()
    m_sub = re.search(r"^SUBLEVEL\s*=\s*(\d+)", mk, re.M)
    sub = m_sub.group(1) if m_sub else "302"
    spoof_rel = f"5.10.{sub}{localversion}"

    def _xform(txt: str) -> str:
        # Replace .release = UTS_RELEASE, and linux_banner UTS_RELEASE
        out = re.sub(
            r'(\.release\s*=\s*)UTS_RELEASE(,)',
            rf'\1"{spoof_rel}"\2',
            txt,
            count=1,
        )
        out = re.sub(
            r'("Linux version "\s*)UTS_RELEASE(\s*" \(")',
            rf'\1"{spoof_rel}"\2',
            out,
            count=1,
        )
        assert spoof_rel in out, f"Failed to inject spoofed UTS release {spoof_rel} into init/version.c"
        return out

    patch_file(os.path.join(kroot, "init/version.c"), f"UTS release -> {spoof_rel}", _xform)


def patch_coloros17_selinux_gate(kroot: str) -> None:
    # 1. security/selinux/hooks.c: start permissive at selinux_init so A17 second_stage init won't hang
    def _hooks(txt: str) -> str:
        if "/* COS17_ENFORCE_GATE */" in txt:
            return txt
        target = "enforcing_set(&selinux_state, selinux_enforcing_boot);"
        assert target in txt, "Anchor selinux_enforcing_boot not found in security/selinux/hooks.c"
        return txt.replace(target, "enforcing_set(&selinux_state, false); /* COS17_ENFORCE_GATE */", 1)

    patch_file(os.path.join(kroot, "security/selinux/hooks.c"), "selinux_init boot permissive", _hooks)

    # 2. security/selinux/selinuxfs.c: block early PID1 'init' enforce flip; allow setenforce 1 from userspace
    def _sfs(txt: str) -> str:
        if "/* COS17_ENFORCE_GATE */" in txt:
            return txt
        # Inject right after `if (sscanf(page, "%d", &new_value) != 1)` block
        m = re.search(r'(if\s*\(sscanf\(page,\s*"%d",\s*&new_value\)\s*!=\s*1\)\s*\n\s*goto out;)', txt)
        assert m, "Anchor sscanf new_value not found in security/selinux/selinuxfs.c"
        inject = (
            m.group(1)
            + "\n\n\t/* COS17_ENFORCE_GATE: keep second_stage init permissive; userspace setenforce 1 enforces */\n"
            + '\tif (new_value && current && !strcmp(current->comm, "init"))\n'
            + "\t\tnew_value = 0;"
        )
        return txt[: m.start()] + inject + txt[m.end() :]

    patch_file(os.path.join(kroot, "security/selinux/selinuxfs.c"), "sel_write_enforce ColorOS17 gate", _sfs)


def patch_ram_vm_zram(kroot: str) -> None:
    # 1. ZRAM default compressor -> zstd + 90s boot-guard
    def _zram(txt: str) -> str:
        out, n = re.subn(
            r'static\s+const\s+char\s*\*default_compressor\s*=\s*"[^"]+";',
            'static const char *default_compressor = "zstd";',
            txt,
            count=1,
        )
        assert n == 1, "Anchor default_compressor not found in drivers/block/zram/zram_drv.c"
        if "/* COS17_ZRAM_GUARD */" not in out:
            target = "strcpy(zram->compressor, compressor);"
            assert target in out, "Anchor strcpy(zram->compressor, compressor) not found"
            guard = (
                "/* COS17_ZRAM_GUARD: keep zstd during early boot (90s); allow manual runtime change */\n"
                '\tif (strcmp(compressor, "zstd") && time_before(jiffies, INITIAL_JIFFIES + 90 * HZ))\n'
                '\t\tstrlcpy(compressor, "zstd", sizeof(compressor));\n'
                "\tstrcpy(zram->compressor, compressor);"
            )
            out = out.replace(target, guard, 1)
        return out

    patch_file(os.path.join(kroot, "drivers/block/zram/zram_drv.c"), "ZRAM default zstd + 90s boot-guard", _zram)

    # 2. page_cluster = 0 in mm/swap.c (no wasteful sequential ZRAM readahead)
    def _swap(txt: str) -> str:
        out = re.sub(r'(\bpage_cluster\s*=\s*)[23];', r'\g<1>0;', txt)
        assert "page_cluster = 0;" in out, "Anchor page_cluster not found in mm/swap.c"
        return out

    patch_file(os.path.join(kroot, "mm/swap.c"), "page_cluster -> 0", _swap)

    # 3. vm_swappiness = 110 & MGLRU min_ttl = 1000ms in mm/vmscan.c
    def _vmscan(txt: str) -> str:
        out = re.sub(r'\bint\s+vm_swappiness\s*=\s*\d+;', 'int vm_swappiness = 110;', txt, count=1)
        if "static unsigned long lru_gen_min_ttl __read_mostly;" in out:
            out = out.replace(
                "static unsigned long lru_gen_min_ttl __read_mostly;",
                "static unsigned long lru_gen_min_ttl __read_mostly = HZ; /* 1000ms */",
                1,
            )
        return out

    patch_file(os.path.join(kroot, "mm/vmscan.c"), "vm_swappiness=110 & lru_gen_min_ttl=1000ms", _vmscan)

    # 4. vfs_cache_pressure = 80 in fs/dcache.c
    def _dcache(txt: str) -> str:
        return re.sub(
            r'(\bint\s+sysctl_vfs_cache_pressure(?:\s+__read_mostly)?\s*=\s*)\d+;',
            r'\g<1>80;',
            txt,
            count=1,
        )

    patch_file(os.path.join(kroot, "fs/dcache.c"), "vfs_cache_pressure -> 80", _dcache)

    # 5. watermark_scale_factor = 125 in mm/page_alloc.c
    def _page_alloc(txt: str) -> str:
        return re.sub(r'\bint\s+watermark_scale_factor\s*=\s*\d+;', 'int watermark_scale_factor = 125;', txt, count=1)

    patch_file(os.path.join(kroot, "mm/page_alloc.c"), "watermark_scale_factor -> 125", _page_alloc)


def apply_defconfig_tweaks(kroot: str, args) -> None:
    cfg_tool = os.path.join(kroot, "scripts/config")
    defcfg = os.path.join(kroot, "arch/arm64/configs", args.defconfig)
    assert os.path.exists(cfg_tool), f"Missing {cfg_tool}"
    assert os.path.exists(defcfg), f"Missing {defcfg}"

    def sc(*flags):
        subprocess.check_call([cfg_tool, "--file", defcfg, *flags])

    # Localversion
    sc("--set-str", "LOCALVERSION", args.localversion)
    sc("--disable", "LOCALVERSION_AUTO")

    # Core Android 17 / ColorOS 17 requirements
    for opt in (
        "EROFS_FS", "EROFS_FS_ZIP", "EROFS_FS_XATTR", "EROFS_FS_POSIX_ACL",
        "EROFS_FS_SECURITY", "EROFS_FS_PCPU_KTHREAD", "EROFS_FS_PCPU_KTHREAD_HIPRI",
        "F2FS_FS", "F2FS_FS_XATTR", "F2FS_FS_POSIX_ACL", "F2FS_FS_SECURITY",
        "OVERLAY_FS", "OVERLAY_FS_REDIRECT_ALWAYS_FOLLOW",
        "COMPAT", "COMPAT_VDSO", "DM_USER", "BOOT_CONFIG", "LIBXBC",
        "BPF", "BPF_SYSCALL", "BPF_JIT", "BPF_JIT_ALWAYS_ON",
        "SECURITY_SELINUX", "SECURITY_SELINUX_DEVELOP",
        "ZRAM", "CRYPTO_ZSTD", "CRYPTO_LZ4", "PSI", "FREEZER", "CGROUP_FREEZER",
        "LTO", "LTO_CLANG", "THINLTO", "LLVM_POLLY",
        "SCHED_WALT", "HZ_250", "WQ_POWER_EFFICIENT_DEFAULT", "SUSPEND_SKIP_SYNC",
        "BLK_CGROUP_IOCOST", "BLK_CGROUP_IOPRIO",
    ):
        sc("--enable", opt)

    # Enable BBR2 only if tcp_bbr2.c exists in this branch (present on lineage-24.0)
    if os.path.exists(os.path.join(kroot, "net/ipv4/tcp_bbr2.c")):
        for opt in ("TCP_CONG_ADVANCED", "TCP_CONG_BBR", "TCP_CONG_BBR2", "DEFAULT_BBR2"):
            sc("--enable", opt)
        sc("--set-str", "DEFAULT_TCP_CONG", "bbr2")
    sc("--set-str", "CMDLINE", "quiet")

    # MGLRU + MEMCG + Re:Kernel
    if args.ram_vm_tuning:
        for opt in ("LRU_GEN", "LRU_GEN_ENABLED", "MEMCG", "MEMCG_SWAP", "MEMCG_SWAP_ENABLED"):
            sc("--enable", opt)
        if os.path.exists(os.path.join(kroot, "drivers/net/rekernel/Kconfig")):
            sc("--enable", "REKERNEL")
        sc("--disable", "LRU_GEN_STATS")
        sc("--disable", "SLUB_MEMCG_SYSFS_ON")

    # KernelSU-Next + SuSFS 2.4.0
    if args.enable_ksu_susfs:
        for opt in (
            "KSU", "KSU_MANUAL_HOOK", "KSU_SUSFS",
            "KSU_SUSFS_SUS_PATH", "KSU_SUSFS_SUS_MOUNT",
            "KSU_SUSFS_AUTO_ADD_SUS_KSU_DEFAULT_MOUNT", "KSU_SUSFS_AUTO_ADD_SUS_BIND_MOUNT",
            "KSU_SUSFS_SUS_KSTAT", "KSU_SUSFS_SUS_MAP",
            "KSU_SUSFS_SPOOF_UNAME", "KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS",
            "KSU_SUSFS_SPOOF_CMDLINE_OR_BOOTCONFIG", "KSU_SUSFS_OPEN_REDIRECT",
            "KSU_SUSFS_PRIORITY_UID_FILTER",
        ):
            sc("--enable", opt)
        sc("--disable", "KSU_DEBUG")
        sc("--disable", "KSU_KPROBES_HOOK")
        sc("--disable", "KSU_SUSFS_ENABLE_LOG")

    # NoMount
    if args.enable_nomount:
        sc("--enable", "NOMOUNT")

    # fgetpriority (built-in)
    if args.enable_fgetpriority:
        sc("--enable", "FGETPRIORITY")

    # Strip debug / profiler overhead + hide /proc/config.gz for banking stealth
    if args.strip_debug:
        for opt in (
            "IKCONFIG_PROC",
            "DEBUG_KERNEL", "DEBUG_FS", "DEBUG_BUGVERBOSE", "DEBUG_STACK_USAGE",
            "DEBUG_MISC", "IKHEADERS", "PAGE_OWNER", "PAGE_EXTENSION", "STACKDEPOT",
            "BLK_DEBUG_FS", "BT_DEBUGFS", "CMA_DEBUGFS", "REGMAP_ALLOW_WRITE_DEBUGFS",
            "QCOM_KGSL_CONTEXT_DEBUG", "ARM_QCOM_CPUFREQ_HW_DEBUG", "COMMON_CLK_QCOM_DEBUG",
            "REGMAP_QTI_DEBUG", "REGULATOR_QTI_DEBUG", "QMP_DEBUGFS_CLIENT",
            "QTI_TZ_LOG", "MSM_REMOTEQDSS", "MSM_IDLE_STATS",
            "INTERCONNECT_TEST", "USB_EHSET_TEST_FIXTURE", "USB_LINK_LAYER_TEST",
            "UPROBES", "SCHED_DEBUG", "DYNAMIC_DEBUG", "DEBUG_INFO_BTF_SYSFS",
            "STACKPROTECTOR", "STACKPROTECTOR_STRONG", "EROFS_FS_DEBUG", "F2FS_CHECK_FS",
        ):
            sc("--disable", opt)

    # Baseband Guard (protects critical baseband/persist partitions from illegal writes)
    if args.enable_bbg:
        sc("--enable", "BBG")
        sc("--disable", "BBG_BLOCK_BOOT")
        lsm_hdr = os.path.join(kroot, "include/linux/lsm_hooks.h")
        if os.path.exists(lsm_hdr) and "DEFINE_LSM" in open(lsm_hdr, "r", encoding="utf-8", errors="ignore").read():
            txt = open(defcfg, "r", encoding="utf-8").read()
            m_lsm = re.search(r'^CONFIG_LSM="([^"]*)"', txt, re.M)
            if m_lsm:
                if "baseband_guard" not in m_lsm.group(1):
                    sc("--set-str", "LSM", m_lsm.group(1) + ",baseband_guard")
            else:
                sec_kcfg = open(os.path.join(kroot, "security/Kconfig"), "r", encoding="utf-8", errors="ignore").read()
                base_lsm = "lockdown,yama,loadpin,safesetid,integrity,selinux,smack,tomoyo,apparmor"
                if "bpf" in sec_kcfg:
                    base_lsm += ",bpf"
                sc("--set-str", "LSM", base_lsm + ",baseband_guard")

    print(f"[OK] Updated defconfig: {defcfg}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kernel-root", required=True)
    ap.add_argument("--defconfig", default="taoyao_defconfig")
    ap.add_argument("--localversion", default="-Arunika-COS17")
    ap.add_argument("--coloros17-mode", action="store_true")
    ap.add_argument("--ram-vm-tuning", action="store_true")
    ap.add_argument("--enable-ksu-susfs", action="store_true")
    ap.add_argument("--enable-nomount", action="store_true")
    ap.add_argument("--enable-fgetpriority", action="store_true")
    ap.add_argument("--enable-bbg", action="store_true")
    ap.add_argument("--strip-debug", action="store_true")
    args = ap.parse_args()

    if args.coloros17_mode:
        patch_uts_510(args.kernel_root, args.localversion)
        patch_coloros17_selinux_gate(args.kernel_root)
    if args.ram_vm_tuning:
        patch_ram_vm_zram(args.kernel_root)
    apply_defconfig_tweaks(args.kernel_root, args)


if __name__ == "__main__":
    main()
