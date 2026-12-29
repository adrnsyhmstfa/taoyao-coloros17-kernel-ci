#!/usr/bin/env python3
"""
Native source patcher for Xiaomi 12 Lite (taoyao, SM7325) Linux 5.4 kernel
targeting ColorOS 17 / Android 17 (SDK 37):
  1. Native UTS release spoof (5.4.xxx -> 5.10.xxx) in init/version.c (NetBpfLoad A17)
     WITHOUT touching Makefile LINUX_VERSION_CODE (preserves 100% 5.4 driver/KSU/SuSFS ABI!)
  2. Native ColorOS 17 SELinux Enforcing gate in security/selinux/{hooks.c,selinuxfs.c}
  3. Native ZRAM lz4 default + page_cluster=0 + MGLRU ON (1000ms) + VM tuning (swappiness=100)
  4. Release defconfig hygiene (MGLRU + MEMCG + BBR2 + EROFS HIPRI + BakaSU + SuSFS 2.4.0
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
        if "COS17_ENFORCE_GATE" in txt:
            return txt
        inc_anchor = "#include <linux/string.h>"
        assert inc_anchor in txt, "Anchor string.h not found in security/selinux/selinuxfs.c"
        if "#include <linux/cred.h>" not in txt:
            txt = txt.replace(inc_anchor, inc_anchor + "\n#include <linux/cred.h>", 1)
        old_block = (
            '\tif (sscanf(page, "%d", &new_value) != 1)\n'
            "\t\tgoto out;\n"
            "\n"
            "\tnew_value = !!new_value;\n"
            "\n"
            "\told_value = enforcing_enabled(state);\n"
            "\tif (new_value != old_value) {\n"
            "\t\tlength = avc_has_perm(&selinux_state,\n"
            "\t\t\t\t      current_sid(), SECINITSID_SECURITY,\n"
            "\t\t\t\t      SECCLASS_SECURITY, SECURITY__SETENFORCE,\n"
            "\t\t\t\t      NULL);\n"
            "\t\tif (length)\n"
            "\t\t\tgoto out;\n"
        )
        new_block = (
            '\tif (sscanf(page, "%d", &new_value) != 1)\n'
            "\t\tgoto out;\n"
            "\n"
            "\tnew_value = !!new_value;\n"
            "\n"
            "\tmutex_lock(&fsi->mutex);\n"
            "\told_value = enforcing_enabled(state);\n"
            "\t/* COS17_ENFORCE_GATE: keep second_stage init permissive; userspace setenforce 1 enforces */\n"
            "\tif (new_value && !old_value && current &&\n"
            "\t    uid_eq(current_uid(), GLOBAL_ROOT_UID) &&\n"
            '\t    !strcmp(current->comm, "init"))\n'
            "\t\tnew_value = 0;\n"
            "\n"
            "\tif (new_value != old_value) {\n"
            "\t\tlength = avc_has_perm(&selinux_state,\n"
            "\t\t\t\t      current_sid(), SECINITSID_SECURITY,\n"
            "\t\t\t\t      SECCLASS_SECURITY, SECURITY__SETENFORCE,\n"
            "\t\t\t\t      NULL);\n"
            "\t\tif (length)\n"
            "\t\t\tgoto out_unlock;\n"
        )
        assert txt.count(old_block) == 1, "Anchor sel_write_enforce block not found in security/selinux/selinuxfs.c"
        txt = txt.replace(old_block, new_block, 1)
        old_tail = (
            "\tlength = count;\n"
            "out:\n"
            "\tkfree(page);\n"
            "\treturn length;\n"
            "}\n"
            "#else\n"
            "#define sel_write_enforce NULL\n"
        )
        new_tail = (
            "\tlength = count;\n"
            "out_unlock:\n"
            "\tmutex_unlock(&fsi->mutex);\n"
            "out:\n"
            "\tkfree(page);\n"
            "\treturn length;\n"
            "}\n"
            "#else\n"
            "#define sel_write_enforce NULL\n"
        )
        assert txt.count(old_tail) == 1, "Anchor sel_write_enforce out tail not found in security/selinux/selinuxfs.c"
        return txt.replace(old_tail, new_tail, 1)

    patch_file(os.path.join(kroot, "security/selinux/selinuxfs.c"), "sel_write_enforce ColorOS17 gate", _sfs)

    # 3. security/selinux/selinuxfs.c: report enforcing=1 to Zygote at zygote-start so
    #    gIsSecurityEnforced=true and apps get Android 17 Seccomp-BPF (Seccomp: 2) while
    #    real early-boot SELinux stays permissive until boot_completed setenforce 1
    def _sfs_zygote_seccomp(txt: str) -> str:
        if "COS17_ZYGOTE_SECCOMP_GATE" in txt:
            return txt
        inc_anchor = "#include <linux/string.h>"
        assert inc_anchor in txt, "Anchor string.h not found in security/selinux/selinuxfs.c"
        if "#include <linux/cred.h>" not in txt:
            txt = txt.replace(inc_anchor, inc_anchor + "\n#include <linux/cred.h>", 1)
        target = (
            "\tssize_t length;\n\n"
            '\tlength = scnprintf(tmpbuf, TMPBUFLEN, "%d",\n'
            "\t\t\t   enforcing_enabled(fsi->state));"
        )
        assert target in txt, "Anchor sel_read_enforce scnprintf not found in security/selinux/selinuxfs.c"
        replacement = (
            "\tssize_t length;\n"
            "\tint enforced = enforcing_enabled(fsi->state);\n\n"
            "\t/* COS17_ZYGOTE_SECCOMP_GATE: Zygote caches security_getenforce() once at\n"
            "\t * zygote-start (before boot_completed setenforce 1) solely for Seccomp-BPF. */\n"
            "\tif (!enforced && current &&\n"
            "\t    ((current_uid().val == 0 &&\n"
            '\t      (!strcmp(current->comm, "main") ||\n'
            '\t       !strcmp(current->comm, "zygote64") ||\n'
            '\t       !strcmp(current->comm, "zygote"))) ||\n'
            '\t     !strcmp(current->comm, "webview_zygote")))\n'
            "\t\tenforced = 1;\n\n"
            '\tlength = scnprintf(tmpbuf, TMPBUFLEN, "%d", enforced);'
        )
        return txt.replace(target, replacement, 1)

    patch_file(
        os.path.join(kroot, "security/selinux/selinuxfs.c"),
        "sel_read_enforce Zygote Seccomp gate",
        _sfs_zygote_seccomp,
    )


def patch_ram_vm_zram(kroot: str) -> None:
    # 1. ZRAM default compressor -> lz4 + 90s boot-guard
    def _zram(txt: str) -> str:
        out, n = re.subn(
            r'static\s+const\s+char\s*\*default_compressor\s*=\s*"[^"]+";',
            'static const char *default_compressor = "lz4";',
            txt,
            count=1,
        )
        assert n == 1, "Anchor default_compressor not found in drivers/block/zram/zram_drv.c"
        if "COS17_ZRAM_GUARD" not in out:
            target = "strcpy(zram->compressor, compressor);"
            assert target in out, "Anchor strcpy(zram->compressor, compressor) not found"
            guard = (
                "/* COS17_ZRAM_GUARD: keep lz4 during early boot (90s); allow manual runtime change */\n"
                '\tif (strcmp(compressor, "lz4") && time_before(jiffies, INITIAL_JIFFIES + 90 * HZ))\n'
                '\t\tstrlcpy(compressor, "lz4", sizeof(compressor));\n'
                "\tstrcpy(zram->compressor, compressor);"
            )
            out = out.replace(target, guard, 1)
        return out

    patch_file(os.path.join(kroot, "drivers/block/zram/zram_drv.c"), "ZRAM default lz4 + 90s boot-guard", _zram)

    # 2. page_cluster = 0 in mm/swap.c (no wasteful sequential ZRAM readahead)
    def _swap(txt: str) -> str:
        out = re.sub(r'(\bpage_cluster\s*=\s*)[23];', r'\g<1>0;', txt)
        assert "page_cluster = 0;" in out, "Anchor page_cluster not found in mm/swap.c"
        return out

    patch_file(os.path.join(kroot, "mm/swap.c"), "page_cluster -> 0", _swap)

    # 3. vm_swappiness = 100 & MGLRU ON (min_ttl = 1000ms) in mm/vmscan.c
    def _vmscan(txt: str) -> str:
        out = re.sub(r'\bint\s+vm_swappiness\s*=\s*\d+;', 'int vm_swappiness = 100;', txt, count=1)
        assert "CONFIG_LRU_GEN_ENABLED" in out, "Anchor CONFIG_LRU_GEN_ENABLED not found in mm/vmscan.c"
        if "static unsigned long lru_gen_min_ttl __read_mostly;" in out:
            out = out.replace(
                "static unsigned long lru_gen_min_ttl __read_mostly;",
                "static unsigned long lru_gen_min_ttl __read_mostly = HZ; /* 1000ms */",
                1,
            )
        return out

    patch_file(os.path.join(kroot, "mm/vmscan.c"), "vm_swappiness=100 & lru_gen_min_ttl=1000ms (MGLRU ON)", _vmscan)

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

    # Disable legacy non-configfs webcam gadget (locks a600000.dwc3 with EBUSY on Android configfs MTP/ADB/RNDIS)
    sc("--disable", "USB_G_WEBCAM")

    # Core Android 17 / ColorOS 17 requirements
    for opt in (
        "EROFS_FS", "EROFS_FS_ZIP", "EROFS_FS_XATTR", "EROFS_FS_POSIX_ACL",
        "EROFS_FS_SECURITY", "EROFS_FS_PCPU_KTHREAD", "EROFS_FS_PCPU_KTHREAD_HIPRI",
        "F2FS_FS", "F2FS_FS_XATTR", "F2FS_FS_POSIX_ACL", "F2FS_FS_SECURITY",
        "F2FS_FS_COMPRESSION", "F2FS_FS_LZ4", "F2FS_FS_ZSTD",
        "OVERLAY_FS", "OVERLAY_FS_REDIRECT_ALWAYS_FOLLOW",
        "TMPFS_XATTR", "CGROUP_PIDS",
        "COMPAT", "COMPAT_VDSO", "DM_USER", "BOOT_CONFIG", "LIBXBC", "NVMEM",
        "IKCONFIG", "IKCONFIG_PROC",
        "BPF", "BPF_SYSCALL", "BPF_JIT", "BPF_JIT_ALWAYS_ON", "BPF_UNPRIV_DEFAULT_OFF",
        "SECURITY_SELINUX", "SECURITY_SELINUX_DEVELOP", "SECURITY_DMESG_RESTRICT",
        "STACKPROTECTOR", "STACKPROTECTOR_STRONG",
        "ZRAM", "ZRAM_WRITEBACK", "CRYPTO_ZSTD", "CRYPTO_LZ4",
        "ARM64_CRYPTO", "CRYPTO_CHACHA20_NEON", "CRYPTO_POLY1305_NEON",
        "CRYPTO_NHPOLY1305_NEON", "CRYPTO_GHASH_ARM64_CE", "CRYPTO_AES_ARM64_CE_CCM",
        "CRYPTO_SHA512_ARM64",
        "NET_SCH_FQ", "NET_SCH_FQ_CODEL", "NET_SCH_CAKE", "NET_SCH_DEFAULT",
        "IP_NF_TARGET_TTL", "IP6_NF_TARGET_HL", "NETFILTER_XT_TARGET_HL",
        "PSI", "FREEZER", "CGROUP_FREEZER",
        "LTO", "LTO_CLANG", "THINLTO", "LLVM_POLLY",
        "SCHED_WALT", "HZ_250", "RCU_BOOST", "WQ_POWER_EFFICIENT_DEFAULT", "SUSPEND_SKIP_SYNC",
        "BLK_CGROUP_IOCOST", "BLK_CGROUP_IOPRIO", "MQ_IOSCHED_KYBER",
    ):
        sc("--enable", opt)

    # Finer 5% UCLAMP granularity & max mmap ASLR entropy (64-bit 24b + compat 16b) matching Android 12-17 GKI
    sc("--set-val", "UCLAMP_BUCKETS_COUNT", "20")
    sc("--set-val", "ARCH_MMAP_RND_BITS", "24")
    sc("--set-val", "ARCH_MMAP_RND_COMPAT_BITS", "16")

    # Enable BBR2 + FQ default qdisc if tcp_bbr2.c exists (otherwise fallback default qdisc to FQ-CoDel)
    if os.path.exists(os.path.join(kroot, "net/ipv4/tcp_bbr2.c")):
        for opt in ("TCP_CONG_ADVANCED", "TCP_CONG_BBR", "TCP_CONG_BBR2", "DEFAULT_BBR2", "DEFAULT_FQ"):
            sc("--enable", opt)
        for opt in ("DEFAULT_PFIFO_FAST", "DEFAULT_FQ_CODEL"):
            sc("--disable", opt)
        sc("--set-str", "DEFAULT_TCP_CONG", "bbr2")
    else:
        sc("--enable", "DEFAULT_FQ_CODEL")
        for opt in ("DEFAULT_PFIFO_FAST", "DEFAULT_FQ"):
            sc("--disable", opt)
    sc("--set-str", "CMDLINE", "quiet")

    # MGLRU + MEMCG (Re:Kernel intentionally excluded to eliminate /proc/rekernel & netlink leaks)
    if args.ram_vm_tuning:
        for opt in ("LRU_GEN", "LRU_GEN_ENABLED", "MEMCG", "MEMCG_SWAP", "MEMCG_SWAP_ENABLED"):
            sc("--enable", opt)
        sc("--disable", "LRU_GEN_STATS")
        sc("--disable", "SLUB_MEMCG_SYSFS_ON")

    # BakaSU (main, UAPI 7, inline hook) + SuSFS v2.4.0
    if args.enable_ksu_susfs:
        for opt in (
            "KSU",
            "KSU_MULTI_MANAGER_SUPPORT",
            "KSU_SUSFS",
            "KSU_SUSFS_SUS_PATH",
            "KSU_SUSFS_SUS_MOUNT",
            "KSU_SUSFS_SUS_KSTAT",
            "KSU_SUSFS_SUS_MAP",
            "KSU_SUSFS_SPOOF_UNAME",
            "KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS",
            "KSU_SUSFS_SPOOF_CMDLINE_OR_BOOTCONFIG",
            "KSU_SUSFS_OPEN_REDIRECT",
            "KSU_SUSFS_PRIORITY_UID_FILTER",
            "KALLSYMS",
        ):
            sc("--enable", opt)
        for opt in (
            "KSU_DEBUG",
            "KSU_TRACEPOINT_HOOK",
            "KSU_MANUAL_HOOK",
            "KSU_SUSFS_ENABLE_LOG",
            "KPROBES",
            "KRETPROBES",
        ):
            sc("--disable", opt)

    # NoMount
    if args.enable_nomount:
        sc("--enable", "NOMOUNT")

    # fgetpriority (built-in)
    if args.enable_fgetpriority:
        sc("--enable", "FGETPRIORITY")

    # Strip debug / profiler / dead foreign driver & test / legacy attack-surface overhead
    # (keep IKCONFIG_PROC=y for Android 17 system_server, STACKPROTECTOR_STRONG=y for kernel hardening,
    #  and TIPC=y because Qualcomm SM7325 /vendor/bin/netmgrd requires AF_TIPC in netmgr_tipc_listener_init;
    #  app-level stealth is enforced in kernel/configs.c via app_id >= 10000 open+read gate)
    if args.strip_debug:
        for opt in (
            "DEBUG_KERNEL", "DEBUG_FS", "DEBUG_BUGVERBOSE", "DEBUG_STACK_USAGE",
            "DEBUG_MISC", "DEBUG_INFO", "DEBUG_INFO_DWARF4", "DEBUG_INFO_REDUCED",
            "DEBUG_INFO_SPLIT", "DEBUG_INFO_BTF",
            "IKHEADERS", "PAGE_OWNER", "PAGE_EXTENSION", "STACKDEPOT",
            "BLK_DEBUG_FS", "BT_DEBUGFS", "CMA_DEBUGFS", "REGMAP_ALLOW_WRITE_DEBUGFS",
            "QCOM_KGSL_CONTEXT_DEBUG", "ARM_QCOM_CPUFREQ_HW_DEBUG", "COMMON_CLK_QCOM_DEBUG",
            "REGMAP_QTI_DEBUG", "REGULATOR_QTI_DEBUG", "QMP_DEBUGFS_CLIENT",
            "MSM_DEBUGCC_LAHAINA", "SM_DEBUGCC_SHIMA", "SM_DEBUGCC_YUPIK",
            "IOMMU_TLBSYNC_DEBUG", "QTI_BATTERY_GLINK_DEBUG", "MSM_GPI_DMA_DEBUG",
            "SPMI_MSM_PMIC_ARB_DEBUG", "SPMI_QTI_GLINK_DEBUG",
            "QCOM_RTB", "QCOM_RTB_QGKI", "QCOM_RTB_SEPARATE_CPUS",
            "QTI_TZ_LOG", "MSM_REMOTEQDSS", "MSM_IDLE_STATS",
            "INTERCONNECT_TEST", "USB_EHSET_TEST_FIXTURE", "USB_LINK_LAYER_TEST",
            "SCSI_UFS_HISI", "PCIE_KIRIN", "THERMAL_EMULATION",
            "NETFILTER_XT_TARGET_TRACE",
            "TOUCHSCREEN_SYNAPTICS_DSX_TEST_REPORTING",
            "IO_URING",
            "ARCH_HISI", "ARCH_SUNXI", "MTK_TIMER",
            "SERIAL_SPRD", "SERIAL_SPRD_CONSOLE", "PINCTRL_AMD",
            "ANDROID_VSOC", "USB_DUMMY_HCD", "USB_GSPCA", "XZ_DEC_X86",
            "MEDIA_RADIO_SUPPORT",
            "UPROBES", "SCHED_DEBUG", "DYNAMIC_DEBUG", "DYNAMIC_DEBUG_CORE",
            "DEBUG_INFO_BTF_SYSFS", "PRINTK_CALLER",
            "FUNCTION_ERROR_INJECTION", "MAGIC_SYSRQ",
            "CLEANCACHE",
            "TOUCHSCREEN_SYNAPTICS_DSX", "TOUCHSCREEN_USB_COMPOSITE",
            "RC_MAP", "DRM_LONTIUM_LT9611UXC",
            "HID_QVR", "HID_PRODIKEYS", "HID_PICOLCD",
            "LIBNVDIMM", "MTD", "HID_AKSYS_QRD", "SCSI_UFSHCD_PCI", "KEYBOARD_ATKBD",
            "EROFS_FS_DEBUG", "F2FS_CHECK_FS",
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


def patch_bakasu_54_compat(kroot: str) -> None:
    """Apply Linux 5.4 path_umount backport + SELinux static exports for BakaSU (KALLSYMS_ALL=n)."""
    # 1. fs/internal.h: declare path_umount
    def _internal_h(txt: str) -> str:
        if "path_umount(" in txt:
            return txt
        target = "extern void __init mnt_init(void);"
        assert target in txt, "Anchor mnt_init not found in fs/internal.h"
        return txt.replace(target, target + "\nextern int path_umount(struct path *path, int flags);", 1)

    patch_file(os.path.join(kroot, "fs/internal.h"), "declare path_umount", _internal_h)

    # 2. fs/namespace.c: backport can_umount + path_umount for Linux 5.4
    def _namespace(txt: str) -> str:
        if "int path_umount(" in txt:
            return txt
        target = "static bool is_mnt_ns_file(struct dentry *dentry)"
        assert target in txt, "Anchor is_mnt_ns_file not found in fs/namespace.c"
        backport = """static int can_umount(const struct path *path, int flags)
{
\tstruct mount *mnt = real_mount(path->mnt);

\tif (flags & ~(MNT_FORCE | MNT_DETACH | MNT_EXPIRE | UMOUNT_NOFOLLOW))
\t\treturn -EINVAL;
\tif (!may_mount())
\t\treturn -EPERM;
\tif (path->dentry != path->mnt->mnt_root)
\t\treturn -EINVAL;
\tif (!check_mnt(mnt))
\t\treturn -EINVAL;
\tif (mnt->mnt.mnt_flags & MNT_LOCKED)
\t\treturn -EINVAL;
\tif (flags & MNT_FORCE && !capable(CAP_SYS_ADMIN))
\t\treturn -EPERM;
\treturn 0;
}

int path_umount(struct path *path, int flags)
{
\tstruct mount *mnt = real_mount(path->mnt);
\tint ret;

\tret = can_umount(path, flags);
\tif (!ret)
\t\tret = do_umount(mnt, flags);
\tdput(path->dentry);
\tmntput_no_expire(mnt);
\treturn ret;
}

"""
        return txt.replace(target, backport + target, 1)

    patch_file(os.path.join(kroot, "fs/namespace.c"), "backport path_umount", _namespace)

    # 3. security/selinux/selinuxfs.c: export sel_handle_status_ops & write_op for static_export_check.mk
    def _selinuxfs(txt: str) -> str:
        status_pat = "static const struct file_operations sel_handle_status_ops = {"
        if status_pat in txt:
            txt = txt.replace(status_pat, "struct file_operations sel_handle_status_ops = {", 1)
        else:
            assert "struct file_operations sel_handle_status_ops = {" in txt, (
                "Anchor sel_handle_status_ops not found in security/selinux/selinuxfs.c"
            )

        write_pat = "static ssize_t (*const write_op[])(struct file *, char *, size_t) = {"
        if write_pat in txt:
            txt = txt.replace(write_pat, "ssize_t (*const write_op[])(struct file *, char *, size_t) = {", 1)
        else:
            assert "ssize_t (*const write_op[])(struct file *, char *, size_t) = {" in txt, (
                "Anchor write_op not found in security/selinux/selinuxfs.c"
            )
        return txt

    patch_file(
        os.path.join(kroot, "security/selinux/selinuxfs.c"),
        "export sel_handle_status_ops & write_op",
        _selinuxfs,
    )

    # 4. security/selinux/ss/services.c: export context_struct_compute_av & security_dump_masked_av
    def _services(txt: str) -> str:
        compute_pat = "static void context_struct_compute_av("
        if compute_pat in txt:
            cnt = txt.count(compute_pat)
            assert cnt >= 2, f"Expected >= 2 occurrences of '{compute_pat}' in services.c, got {cnt}"
            txt = txt.replace(compute_pat, "void context_struct_compute_av(")
        else:
            assert "void context_struct_compute_av(" in txt, (
                "Anchor context_struct_compute_av not found in security/selinux/ss/services.c"
            )

        dump_pat = "static void security_dump_masked_av("
        if dump_pat in txt:
            txt = txt.replace(dump_pat, "void security_dump_masked_av(", 1)
        else:
            assert "void security_dump_masked_av(" in txt, (
                "Anchor security_dump_masked_av not found in security/selinux/ss/services.c"
            )
        return txt

    patch_file(
        os.path.join(kroot, "security/selinux/ss/services.c"),
        "export context_struct_compute_av & security_dump_masked_av",
        _services,
    )

    # 5. security/selinux/hooks.c: export inode_doinit_with_dentry (used by selinux_hide_auto.c when KALLSYMS_ALL=n)
    def _selinux_hooks(txt: str) -> str:
        pat = "static int inode_doinit_with_dentry("
        if pat in txt:
            cnt = txt.count(pat)
            assert cnt >= 2, f"Expected >= 2 occurrences of '{pat}' in security/selinux/hooks.c, got {cnt}"
            txt = txt.replace(pat, "int inode_doinit_with_dentry(")
        else:
            assert "int inode_doinit_with_dentry(" in txt, (
                "Anchor inode_doinit_with_dentry not found in security/selinux/hooks.c"
            )
        return txt

    patch_file(
        os.path.join(kroot, "security/selinux/hooks.c"),
        "export inode_doinit_with_dentry",
        _selinux_hooks,
    )

    # 6. KernelSU/kernel/supercall/supercall.c: restrict KSU_INSTALL_MAGIC2 fd install to root/manager/allowed_for_su
    #    (closes Duck Detector ksuReadonlySupercall leak, matching KernelSU-Next privilege gate)
    def _bakasu_supercall(txt: str) -> str:
        if "/* COS17_STEALTH_SUPERCALL */" in txt:
            return txt
        target = "    if (magic2 == KSU_INSTALL_MAGIC2) {\n        int fd = ksu_install_fd();"
        assert target in txt, "Anchor KSU_INSTALL_MAGIC2 not found in KernelSU/kernel/supercall/supercall.c"
        replacement = (
            "    if (magic2 == KSU_INSTALL_MAGIC2) {\n"
            "        /* COS17_STEALTH_SUPERCALL */\n"
            "        if (ksu_get_uid_t(current_uid()) != 0 && !allowed_for_su())\n"
            "            return 0;\n"
            "        int fd = ksu_install_fd();"
        )
        return txt.replace(target, replacement, 1)

    patch_file(
        os.path.join(kroot, "KernelSU/kernel/supercall/supercall.c"),
        "BakaSU supercall fd privilege gate",
        _bakasu_supercall,
    )

    # 7. KernelSU/kernel/Kbuild: omit cosmetic dirty suffix caused by our intentional
    #    supercall privilege-gate patch above while preserving exact upstream SHA & version code
    def _bakasu_kbuild_no_dirty(txt: str) -> str:
        marker = "# COS17_CLEAN_VERSION_NAME"
        if marker in txt:
            return txt
        target = (
            "ifneq ($(shell cd $(KSU_SRC); $(GIT_BIN) diff-index --quiet HEAD; echo $$?),0)\n"
            "KSU_COMMIT_SHA  := $(KSU_COMMIT_SHA)-dirty\n"
            "endif\n"
        )
        assert target in txt, "Anchor -dirty block not found in KernelSU/kernel/Kbuild"
        replacement = (
            f"{marker}: keep upstream SHA clean despite COS17 supercall patch\n"
        )
        return txt.replace(target, replacement, 1)

    patch_file(
        os.path.join(kroot, "KernelSU/kernel/Kbuild"),
        "BakaSU Kbuild clean version name",
        _bakasu_kbuild_no_dirty,
    )


def patch_susfs_proc_fd(kroot: str) -> None:
    """Apply SuSFS v2.4.0 fdinfo spoofing cleanly onto Android 5.4 fs/proc/fd.c (which has extra ino line)."""
    def _fd(txt: str) -> str:
        if "bypass_orig_flow:" in txt and "susfs_sus_kstat_spoof_proc_fd_seq_show(" in txt:
            return txt

        # Defensive check for Hunk #1 declarations (normally applied by susfs_patch_to_5.4.patch)
        if "#include <linux/susfs_def.h>" not in txt:
            inc_anchor = "#include <linux/proc_fs.h>"
            assert inc_anchor in txt, "Anchor proc_fs.h not found in fs/proc/fd.c"
            txt = txt.replace(
                inc_anchor,
                inc_anchor + "\n#ifdef CONFIG_KSU_SUSFS\n#include <linux/susfs_def.h>\n#endif // #ifdef CONFIG_KSU_SUSFS",
                1,
            )
        if "susfs_sus_kstat_spoof_proc_fd_seq_show" not in txt:
            fn_anchor = "static int seq_show(struct seq_file *m, void *v)"
            assert fn_anchor in txt, "Anchor seq_show not found in fs/proc/fd.c"
            decls = (
                "#ifdef CONFIG_KSU_SUSFS_SUS_MOUNT\n"
                "extern int susfs_get_non_sus_mnt_id_from_mnt(struct mount *orig_mnt);\n"
                "#endif // #ifdef CONFIG_KSU_SUSFS_SUS_MOUNT\n\n"
                "#ifdef CONFIG_KSU_SUSFS_SUS_KSTAT\n"
                "extern bool susfs_is_inode_sus_kstat(struct inode *inode, bool *out_is_fuse);\n"
                "extern void susfs_sus_kstat_spoof_proc_fd_seq_show(int *out_target_mnt_id, unsigned long *out_target_ino, dev_t target_dev);\n"
                "#endif // #ifdef CONFIG_KSU_SUSFS_SUS_KSTAT\n"
            )
            txt = txt.replace(fn_anchor, decls + fn_anchor, 1)

        assert "#include <linux/susfs_def.h>" in txt, "Missing susfs_def.h include in fs/proc/fd.c"
        assert "susfs_sus_kstat_spoof_proc_fd_seq_show" in txt, "Missing susfs fd externs in fs/proc/fd.c"

        target = (
            '\tseq_printf(m, "pos:\\t%lli\\nflags:\\t0%o\\nmnt_id:\\t%i\\nino:\\t%lu\\n",\n'
            "\t\t   (long long)file->f_pos, f_flags,\n"
            "\t\t   real_mount(file->f_path.mnt)->mnt_id,\n"
            "\t\t   file_inode(file)->i_ino);"
        )
        assert target in txt, "Anchor seq_printf(pos/flags/mnt_id/ino) not found in fs/proc/fd.c"

        replacement = (
            "#ifdef CONFIG_KSU_SUSFS_SUS_KSTAT\n"
            "\tif (susfs_is_current_app_uid()) {\n"
            "\t\tstruct inode *inode = file_inode(file);\n"
            "\t\tbool is_fuse = false;\n"
            "\t\tif (susfs_is_inode_sus_kstat(inode, &is_fuse)) {\n"
            "\t\t\tint mnt_id = real_mount(file->f_path.mnt)->mnt_id;\n"
            "\t\t\tunsigned long ino = inode->i_ino;\n"
            "\t\t\tsusfs_sus_kstat_spoof_proc_fd_seq_show(&mnt_id, &ino, inode->i_sb->s_dev);\n"
            '\t\t\tseq_printf(m, "pos:\\t%lli\\nflags:\\t0%o\\nmnt_id:\\t%i\\nino:\\t%lu\\n",\n'
            "\t\t\t\t\t(long long)file->f_pos, f_flags,\n"
            "\t\t\t\t\tmnt_id, ino);\n"
            "\t\t\tgoto bypass_orig_flow;\n"
            "\t\t}\n"
            "\t}\n"
            "#endif // #ifdef CONFIG_KSU_SUSFS_SUS_KSTAT\n\n"
            "#ifdef CONFIG_KSU_SUSFS_SUS_MOUNT\n"
            "\tif (likely(susfs_is_current_proc_umounted())) {\n"
            "\t\tstruct mount *mnt = real_mount(file->f_path.mnt);\n"
            "\t\tif (mnt->mnt_id >= DEFAULT_KSU_MNT_ID) {\n"
            '\t\t\tseq_printf(m, "pos:\\t%lli\\nflags:\\t0%o\\nmnt_id:\\t%i\\nino:\\t%lu\\n",\n'
            "\t\t\t\t\t(long long)file->f_pos, f_flags,\n"
            "\t\t\t\t\tsusfs_get_non_sus_mnt_id_from_mnt(mnt),\n"
            "\t\t\t\t\tfile_inode(file)->i_ino);\n"
            "\t\t\tgoto bypass_orig_flow;\n"
            "\t\t}\n"
            "\t}\n"
            "#endif // #ifdef CONFIG_KSU_SUSFS_SUS_MOUNT\n\n"
            + target
            + "\n\n#if defined(CONFIG_KSU_SUSFS_SUS_MOUNT) || defined(CONFIG_KSU_SUSFS_SUS_KSTAT)\n"
            "bypass_orig_flow:\n"
            "#endif // #if defined(CONFIG_KSU_SUSFS_SUS_MOUNT) || defined(CONFIG_KSU_SUSFS_SUS_KSTAT)"
        )
        return txt.replace(target, replacement, 1)

    patch_file(os.path.join(kroot, "fs/proc/fd.c"), "SuSFS v2.4.0 proc fdinfo spoofing", _fd)


def patch_ikconfig_app_stealth(kroot: str) -> None:
    """Keep /proc/config.gz working for Android system services (app_id < 10000) while blocking user/banking apps (app_id >= 10000) at both open() and read()."""
    def _configs(txt: str) -> str:
        inc_anchor = "#include <linux/uaccess.h>"
        fn_anchor = "return simple_read_from_buffer(buf, len, offset,"
        fops_anchor = "static const struct file_operations ikconfig_file_ops = {\n\t.owner = THIS_MODULE,\n\t.read = ikconfig_read_current,"
        assert inc_anchor in txt and fn_anchor in txt, "Anchors missing in kernel/configs.c"
        assert fops_anchor in txt or "COS17_STEALTH_IKCONFIG_OPEN" in txt, "Anchor ikconfig_file_ops missing in kernel/configs.c"
        if "#include <linux/cred.h>" not in txt:
            txt = txt.replace(inc_anchor, inc_anchor + "\n#include <linux/cred.h>", 1)
        if "/* COS17_STEALTH_IKCONFIG */" not in txt:
            gate = (
                "/* COS17_STEALTH_IKCONFIG */\n"
                "\tif ((current_uid().val % 100000) >= 10000)\n"
                "\t\treturn -EACCES;\n\n\t"
            )
            txt = txt.replace(fn_anchor, gate + fn_anchor, 1)
        if "/* COS17_STEALTH_IKCONFIG_OPEN */" not in txt:
            open_fn = (
                "static int ikconfig_open_current(struct inode *inode, struct file *file)\n"
                "{\n"
                "\t/* COS17_STEALTH_IKCONFIG_OPEN */\n"
                "\tif ((current_uid().val % 100000) >= 10000)\n"
                "\t\treturn -EACCES;\n"
                "\treturn 0;\n"
                "}\n\n"
                "static const struct file_operations ikconfig_file_ops = {\n"
                "\t.owner = THIS_MODULE,\n"
                "\t.open = ikconfig_open_current,\n"
                "\t.read = ikconfig_read_current,"
            )
            txt = txt.replace(fops_anchor, open_fn, 1)
        return txt

    patch_file(os.path.join(kroot, "kernel/configs.c"), "ikconfig app-UID stealth gate (open+read)", _configs)


def _r14_replace_optional(txt: str, old: str, new: str, label: str) -> str:
    """Apply an optional upstream bug-fix anchor with non-fatal skip/warn fallback."""
    if new in txt:
        return txt
    if old in txt:
        return txt.replace(old, new, 1)
    print(f"[WARN] R14 optional anchor missing ({label}); skipping")
    return txt


def patch_nomount_stealth(kroot: str) -> None:
    """Prevent built-in NoMount from creating /sys/module/nomount/version, close add_key('nomount') oracle, silence dmesg logs, and apply R14 optional fixes."""
    def _nomount(txt: str) -> str:
        marker_ver = "COS17_NOMOUNT_NO_SYSFS_MODVER"
        marker_key = "COS17_NOMOUNT_NO_KEY_ORACLE"
        if marker_ver not in txt:
            target = "MODULE_VERSION(NOMOUNT_VERSION);"
            assert target in txt, "Anchor MODULE_VERSION(NOMOUNT_VERSION); not found in fs/nomount/nomount.c"
            txt = txt.replace(
                target,
                f"/* {marker_ver}: omit built-in /sys/module/nomount/version */",
                1,
            )
        if marker_key not in txt:
            key_old = "    if (!capable(CAP_SYS_ADMIN)) return -EPERM;"
            key_already = "    if (!capable(CAP_SYS_ADMIN)) return -ENODEV;"
            if key_old in txt:
                txt = txt.replace(
                    key_old,
                    f"    if (!capable(CAP_SYS_ADMIN)) return -ENODEV; /* {marker_key} */",
                    1,
                )
            elif key_already in txt:
                txt = txt.replace(
                    key_already,
                    f"    if (!capable(CAP_SYS_ADMIN)) return -ENODEV; /* {marker_key} */",
                    1,
                )
            else:
                raise AssertionError(
                    "Anchor nm_key_preparse CAP_SYS_ADMIN check not found in fs/nomount/nomount.c"
                )

        # Round 14 Group C (7 optional NoMount v2.4.1 bug fixes — fallback skip/warn)
        # 1. nm_revalidate_backing_child: snapshot dentry name before sleepable lookup
        txt = _r14_replace_optional(
            txt,
            "slow_lookup:\n"
            "    if (flags & LOOKUP_RCU) return -ECHILD;\n"
            "    backing = nm_lookup_one_len_unlocked(name->name, backing_parent, name->len);",
            "slow_lookup:\n"
            "    if (flags & LOOKUP_RCU) return -ECHILD;\n"
            "    { /* COS17_R14_NM_NAME_SNAP_1 */\n"
            "        struct name_snapshot nm_sname;\n"
            "        take_dentry_name_snapshot(&nm_sname, dentry);\n"
            "        backing = nm_lookup_one_len_unlocked(nm_sname.name.name, backing_parent, nm_sname.name.len);\n"
            "        release_dentry_name_snapshot(&nm_sname);\n"
            "    }",
            "nomount nm_revalidate_backing_child snapshot",
        )
        # 2. nm_rebind_path: snapshot dentry name before sleepable lookup
        txt = _r14_replace_optional(
            txt,
            "    const char *name;\n"
            "    unsigned seq;\n"
            "    u16 len;",
            "    struct name_snapshot nm_sname; /* COS17_R14_NM_NAME_SNAP_2 */",
            "nomount nm_rebind_path locals",
        )
        txt = _r14_replace_optional(
            txt,
            "    for (;;) {\n"
            "        seq = raw_seqcount_begin(&dentry->d_seq);\n"
            "        parent = dget_parent(dentry);\n"
            "        name = dentry->d_name.name;\n"
            "        len = dentry->d_name.len;\n"
            "        if (!read_seqcount_retry(&dentry->d_seq, seq)) break;\n"
            "        dput(parent);\n"
            "    }\n\n"
            "    if (!d_backing_inode(parent)) {\n"
            "        dput(parent);\n"
            "        return -ENOENT;\n"
            "    }\n\n"
            "    new = nm_lookup_one_len_unlocked(name, parent, len);",
            "    parent = dget_parent(dentry);\n"
            "    if (!d_backing_inode(parent)) {\n"
            "        dput(parent);\n"
            "        return -ENOENT;\n"
            "    }\n"
            "    take_dentry_name_snapshot(&nm_sname, dentry);\n"
            "    new = nm_lookup_one_len_unlocked(nm_sname.name.name, parent, nm_sname.name.len);\n"
            "    release_dentry_name_snapshot(&nm_sname);",
            "nomount nm_rebind_path snapshot lookup",
        )
        # 3. nm_dir_cursor_of: validate !IS_ERR(cur) && virt_addr_valid(cur)
        txt = _r14_replace_optional(
            txt,
            "    return (cur && (uintptr_t)cur >= TASK_SIZE && !((uintptr_t)cur & 3) &&\n"
            "            cur->magic == NM_CURSOR_MAGIC) ? cur : NULL;",
            "    return (cur && !IS_ERR(cur) && (uintptr_t)cur >= TASK_SIZE && !((uintptr_t)cur & 3) &&\n"
            "            virt_addr_valid(cur) && cur->magic == NM_CURSOR_MAGIC) ? cur : NULL; /* COS17_R14_NM_CURSOR_VALID */",
            "nomount nm_dir_cursor_of virt_addr_valid",
        )
        # 4. nm_hijacked_dir_llseek: NULL-check nm_fop/orig_fop/llseek
        txt = _r14_replace_optional(
            txt,
            "static loff_t nm_hijacked_dir_llseek(struct file *file, loff_t offset, int whence)\n"
            "{\n"
            "    return nm_dir_cursor_llseek(file, offset, whence, nm_get_nm_fop(file->f_op)->orig_fop->llseek);\n"
            "}",
            "static loff_t nm_hijacked_dir_llseek(struct file *file, loff_t offset, int whence)\n"
            "{\n"
            "    struct nm_dir_ops *nm_fop = nm_get_nm_fop(file->f_op); /* COS17_R14_NM_LLSEEK_NULL */\n"
            "    if (unlikely(!nm_fop || !nm_fop->orig_fop || !nm_fop->orig_fop->llseek))\n"
            "        return -ESPIPE;\n"
            "    return nm_dir_cursor_llseek(file, offset, whence, nm_fop->orig_fop->llseek);\n"
            "}",
            "nomount nm_hijacked_dir_llseek NULL check",
        )
        # 5. nm_hijacked_iterate_dir: hold ref on dir_node across rcu_read_unlock()
        txt = _r14_replace_optional(
            txt,
            "        if ((n = rcu_dereference(nm_fop->node)) && rcu_access_pointer(n->children) &&\n"
            "            (READ_ONCE(n->readdir_count) || cookie_mode))\n"
            "            dir_node = n;",
            "        if ((n = rcu_dereference(nm_fop->node)) && rcu_access_pointer(n->children) &&\n"
            "            (READ_ONCE(n->readdir_count) || cookie_mode) &&\n"
            "            atomic_inc_not_zero(&n->refs)) /* COS17_R14_NM_DIR_REF */\n"
            "            dir_node = n;",
            "nomount nm_hijacked_iterate_dir atomic_inc_not_zero",
        )
        txt = _r14_replace_optional(
            txt,
            "    if (cookie_mode) {\n"
            "        if (likely(!uid_blocked))\n"
            "            nm_emit_virtual_children(ctx, dir_node, fsuid, true, cur->dedupe, cur);\n"
            "        return 0;\n"
            "    }\n"
            "    return nm_iterate_view(file, ctx, orig_fop, dir_node, true, opaque, fsuid, uid_blocked);",
            "    if (cookie_mode) {\n"
            "        if (likely(!uid_blocked))\n"
            "            nm_emit_virtual_children(ctx, dir_node, fsuid, true, cur->dedupe, cur);\n"
            "        nm_node_put(dir_node);\n"
            "        return 0;\n"
            "    }\n"
            "    {\n"
            "        int nm_ret = nm_iterate_view(file, ctx, orig_fop, dir_node, true, opaque, fsuid, uid_blocked);\n"
            "        nm_node_put(dir_node);\n"
            "        return nm_ret;\n"
            "    }",
            "nomount nm_hijacked_iterate_dir nm_node_put",
        )
        # 6. nm_setattr / nm_xattr_get / nm_xattr_set: NULL-check info->r_inode
        txt = _r14_replace_optional(
            txt,
            "    if (!info->r_path.dentry) return 0;\n\n"
            "    r_inode = info->r_inode;",
            "    if (!info->r_path.dentry) return 0;\n"
            "    if (unlikely(!info->r_inode)) return -ENOENT; /* COS17_R14_NM_RINODE_1 */\n\n"
            "    r_inode = info->r_inode;",
            "nomount nm_setattr r_inode NULL check",
        )
        txt = _r14_replace_optional(
            txt,
            "        if (unlikely(!info || !info->r_path.dentry)) return -ENODATA;\n"
            "        return __vfs_getxattr(info->r_path.dentry, info->r_inode,",
            "        if (unlikely(!info || !info->r_path.dentry || !info->r_inode)) return -ENODATA; /* COS17_R14_NM_RINODE_2 */\n"
            "        return __vfs_getxattr(info->r_path.dentry, info->r_inode,",
            "nomount nm_xattr_get r_inode NULL check",
        )
        txt = _r14_replace_optional(
            txt,
            "        if (unlikely(!info || !info->r_path.dentry)) return -ENODATA;\n"
            "        if (sb_rdonly(info->r_inode->i_sb)) return -EROFS;",
            "        if (unlikely(!info || !info->r_path.dentry || !info->r_inode)) return -ENODATA; /* COS17_R14_NM_RINODE_3 */\n"
            "        if (sb_rdonly(info->r_inode->i_sb)) return -EROFS;",
            "nomount nm_xattr_set r_inode NULL check",
        )
        # 7. d_backing_inode() NULL checks in resolve_anchor / prepare_native_file / generate_virtual_topology
        txt = _r14_replace_optional(
            txt,
            "    inode = d_backing_inode(anchor.dentry);\n"
            "    if (!S_ISDIR(inode->i_mode)) {",
            "    inode = d_backing_inode(anchor.dentry);\n"
            "    if (!inode || !S_ISDIR(inode->i_mode)) { /* COS17_R14_NM_DINODE_1 */",
            "nomount nm_resolve_anchor_locked inode NULL check",
        )
        txt = _r14_replace_optional(
            txt,
            "    struct inode *inode = d_backing_inode(path.dentry);\n"
            "    if (path.dentry->d_parent == parent->dentry) {",
            "    struct inode *inode = d_backing_inode(path.dentry);\n"
            "    if (!inode) { path_put(&path); return; } /* COS17_R14_NM_DINODE_2 */\n"
            "    if (path.dentry->d_parent == parent->dentry) {",
            "nomount nm_prepare_native_file inode NULL check",
        )
        txt = _r14_replace_optional(
            txt,
            "            struct inode *inode = d_backing_inode(path.dentry);\n"
            "            struct nm_node *anchor = NULL;\n"
            "            bool virtual = inode->i_op == &nm_dir_iops;",
            "            struct inode *inode = d_backing_inode(path.dentry);\n"
            "            struct nm_node *anchor = NULL;\n"
            "            bool virtual = inode && inode->i_op == &nm_dir_iops; /* COS17_R14_NM_DINODE_3 */\n"
            "            if (!inode) { path_put(&path); err = -ENOENT; goto skip_anchor_dir; }",
            "nomount nm_generate_virtual_topology inode NULL check",
        )
        txt = _r14_replace_optional(
            txt,
            "            if (anchor && (!anchor_fresh || err)) nm_node_put(anchor);\n"
            "            path_put(&path);",
            "            if (anchor && (!anchor_fresh || err)) nm_node_put(anchor);\n"
            "            path_put(&path);\n"
            "skip_anchor_dir:\n"
            "            ;",
            "nomount nm_generate_virtual_topology skip_anchor_dir label",
        )
        # 8. nm_add_rule_locked !fresh error unwind
        txt = _r14_replace_optional(
            txt,
            "            } else {\n"
            "                RCU_INIT_POINTER(node->rules, NULL);\n"
            "                nm_retire_array_locked(array);\n"
            "            }",
            "            } else {\n"
            "                RCU_INIT_POINTER(node->rules, NULL);\n"
            "                nm_delete_child_locked(node, false); /* COS17_R14_NM_ADD_RULE_UNWIND */\n"
            "                nm_retire_array_locked(array);\n"
            "            }",
            "nomount nm_add_rule_locked !fresh unwind",
        )
        return txt

    patch_file(os.path.join(kroot, "fs/nomount/nomount.c"), "NoMount sysfs modver strip, add_key oracle stealth & R14 optional fixes", _nomount)

    def _nomount_h(txt: str) -> str:
        marker = "COS17_NOMOUNT_SILENT_LOG"
        if marker in txt:
            return txt
        target = (
            "/* logs */\n"
            '#define nm_debug(fmt, ...) printk(KERN_DEBUG "NoMount: [DEBUG] " fmt, ##__VA_ARGS__)\n'
            '#define nm_info(fmt, ...) printk(KERN_INFO "NoMount: " fmt, ##__VA_ARGS__)\n'
            '#define nm_warn(fmt, ...) printk(KERN_WARNING "NoMount: [WARN] " fmt, ##__VA_ARGS__)\n'
            '#define nm_err(fmt, ...)  printk(KERN_ERR "NoMount: [ERROR] " fmt, ##__VA_ARGS__)'
        )
        assert target in txt, "Anchor NoMount log macros not found in fs/nomount/nomount.h"
        replacement = (
            f"/* {marker}: suppress boot/runtime dmesg & .rodata log strings cleanly */\n"
            '#define nm_debug(fmt, ...) no_printk(KERN_DEBUG "NoMount: [DEBUG] " fmt, ##__VA_ARGS__)\n'
            '#define nm_info(fmt, ...) no_printk(KERN_INFO "NoMount: " fmt, ##__VA_ARGS__)\n'
            '#define nm_warn(fmt, ...) no_printk(KERN_WARNING "NoMount: [WARN] " fmt, ##__VA_ARGS__)\n'
            '#define nm_err(fmt, ...)  no_printk(KERN_ERR "NoMount: [ERROR] " fmt, ##__VA_ARGS__)'
        )
        return txt.replace(target, replacement, 1)

    patch_file(os.path.join(kroot, "fs/nomount/nomount.h"), "NoMount silent dmesg log macros", _nomount_h)


def patch_bbg_safety(kroot: str) -> None:
    """Serialize Baseband-guard allowed_devs hashtable, zero-init deny cmdbuf, and avoid sticky -EINVAL sid caches."""
    bbg_c = os.path.join(kroot, "security/baseband-guard/baseband_guard.c")
    if os.path.exists(bbg_c):
        def _bbg_main(txt: str) -> str:
            marker = "/* COS17_BBG_LOCK_FIX */"
            if marker not in txt:
                inc_anchor = "#include <linux/hashtable.h>"
                assert inc_anchor in txt, "Anchor hashtable.h not found in baseband_guard.c"
                if "#include <linux/spinlock.h>" not in txt:
                    txt = txt.replace(inc_anchor, inc_anchor + "\n#include <linux/spinlock.h>", 1)

                ht_old = (
                    "struct device_hash_node { dev_t dev; struct hlist_node h; };\n"
                    "DEFINE_HASHTABLE(allowed_devs, 7);\n\n"
                    "static bool allow_has(dev_t dev)\n"
                    "{\n"
                    "\tstruct device_hash_node *p;\n\n"
                    "\thash_for_each_possible(allowed_devs, p, h, (u64)dev)\n"
                    "\t\tif (p->dev == dev) return true;\n"
                    "\treturn false;\n"
                    "}\n\n"
                    "static void allow_add(dev_t dev)\n"
                    "{\n"
                    "\tstruct device_hash_node *n;\n"
                    "\tif (!dev || allow_has(dev)) return;\n"
                    "\tn = kmalloc(sizeof(*n), GFP_ATOMIC);\n"
                    "\tif (!n) return;\n"
                    "\tn->dev = dev;\n"
                    "\thash_add(allowed_devs, &n->h, (u64)dev);\n"
                    '\tbb_pr("allow-cache dev %u:%u\\n", MAJOR(dev), MINOR(dev));\n'
                    "}"
                )
                assert ht_old in txt, "Anchor allowed_devs hashtable not found in baseband_guard.c"
                ht_new = (
                    "struct device_hash_node { dev_t dev; struct hlist_node h; };\n"
                    f"static DEFINE_HASHTABLE(bbg_allowed_devs, 7); {marker}\n"
                    "static DEFINE_SPINLOCK(bbg_allowed_devs_lock);\n\n"
                    "static bool bbg_allow_has_locked(dev_t dev)\n"
                    "{\n"
                    "\tstruct device_hash_node *p;\n\n"
                    "\thash_for_each_possible(bbg_allowed_devs, p, h, (u64)dev)\n"
                    "\t\tif (p->dev == dev) return true;\n"
                    "\treturn false;\n"
                    "}\n\n"
                    "static bool allow_has(dev_t dev)\n"
                    "{\n"
                    "\tunsigned long flags;\n"
                    "\tbool found;\n\n"
                    "\tspin_lock_irqsave(&bbg_allowed_devs_lock, flags);\n"
                    "\tfound = bbg_allow_has_locked(dev);\n"
                    "\tspin_unlock_irqrestore(&bbg_allowed_devs_lock, flags);\n"
                    "\treturn found;\n"
                    "}\n\n"
                    "static void allow_add(dev_t dev)\n"
                    "{\n"
                    "\tstruct device_hash_node *n;\n"
                    "\tunsigned long flags;\n"
                    "\tbool added = false;\n\n"
                    "\tif (!dev || allow_has(dev)) return;\n"
                    "\tn = kmalloc(sizeof(*n), GFP_ATOMIC);\n"
                    "\tif (!n) return;\n"
                    "\tn->dev = dev;\n"
                    "\tspin_lock_irqsave(&bbg_allowed_devs_lock, flags);\n"
                    "\tif (!bbg_allow_has_locked(dev)) {\n"
                    "\t\thash_add(bbg_allowed_devs, &n->h, (u64)dev);\n"
                    "\t\tadded = true;\n"
                    "\t}\n"
                    "\tspin_unlock_irqrestore(&bbg_allowed_devs_lock, flags);\n"
                    "\tif (!added) {\n"
                    "\t\tkfree(n);\n"
                    "\t\treturn;\n"
                    "\t}\n"
                    '\tbb_pr("allow-cache dev %u:%u\\n", MAJOR(dev), MINOR(dev));\n'
                    "}"
                )
                txt = txt.replace(ht_old, ht_new, 1)

            cmd_old = "\tchar *cmdbuf  = kmalloc(CMD_BUFLEN,  GFP_ATOMIC);"
            if cmd_old in txt:
                txt = txt.replace(cmd_old, "\tchar *cmdbuf  = kzalloc(CMD_BUFLEN,  GFP_ATOMIC);", 1)
            return txt

        patch_file(bbg_c, "Baseband-guard spinlock & kzalloc cmdbuf fix", _bbg_main)

    bbg_tr = os.path.join(kroot, "security/baseband-guard/tracing/tracing.c")
    if os.path.exists(bbg_tr):
        def _bbg_tr(txt: str) -> str:
            marker = "/* COS17_BBG_KSUSID_FIX */"
            if marker not in txt:
                ks_pat = re.compile(
                    r'\tif \(ksu_sid == -1\) \{\n'
                    r'[ \t]+if \(security_secctx_to_secid\("u:r:ksu:s0", strlen\("u:r:ksu:s0"\), &ksu_sid\) != 0\) \{\n'
                    r'[ \t]+ksu_sid = -EINVAL;\n'
                    r'[ \t]+\}\n'
                    r'[ \t]+\}'
                )
                ks_new = (
                    f"\tif (READ_ONCE(ksu_sid) < 0) {{ {marker}\n"
                    "\t\tu32 tmp_sid = 0;\n\n"
                    '\t\tif (!security_secctx_to_secid("u:r:ksu:s0", strlen("u:r:ksu:s0"), &tmp_sid))\n'
                    "\t\t\tWRITE_ONCE(ksu_sid, (int)tmp_sid);\n"
                    "\t}"
                )
                txt, cnt = ks_pat.subn(ks_new, txt, count=1)
                assert cnt == 1, "Anchor ksu_sid lookup block not found in baseband-guard/tracing/tracing.c"

            # Round 14 Group C (1 optional BBG bug fix — non-sticky su_sid/magisk_sid + u32 tmp_sid)
            txt = _r14_replace_optional(
                txt,
                "\tif (su_sid == -1) { // root impl compatible\n"
                '\t\tif (security_secctx_to_secid("u:r:su:s0", strlen("u:r:su:s0"), &su_sid)) {\n'
                "\t\t\tsu_sid = -EINVAL;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tif (magisk_sid == -1) {\n"
                '\t\tif (security_secctx_to_secid("u:r:magisk:s0", strlen("u:r:magisk:s0"), &magisk_sid) != 0) {\n'
                "\t\t\tmagisk_sid = -EINVAL;\n"
                "\t\t}\n"
                "\t}",
                "\tif (READ_ONCE(su_sid) < 0) { /* COS17_R14_BBG_SIDS_FIX */\n"
                "\t\tu32 tmp_sid = 0;\n\n"
                '\t\tif (!security_secctx_to_secid("u:r:su:s0", strlen("u:r:su:s0"), &tmp_sid))\n'
                "\t\t\tWRITE_ONCE(su_sid, (int)tmp_sid);\n"
                "\t}\n\n"
                "\tif (READ_ONCE(magisk_sid) < 0) {\n"
                "\t\tu32 tmp_sid = 0;\n\n"
                '\t\tif (!security_secctx_to_secid("u:r:magisk:s0", strlen("u:r:magisk:s0"), &tmp_sid))\n'
                "\t\t\tWRITE_ONCE(magisk_sid, (int)tmp_sid);\n"
                "\t}",
                "bbg tracing.c non-sticky su_sid/magisk_sid",
            )
            return txt

        patch_file(bbg_tr, "Baseband-guard non-sticky ksu_sid/su_sid/magisk_sid lookup fix", _bbg_tr)


def patch_fgetpriority_stealth(kroot: str) -> None:
    """Keep fgetpriority self-patch kallsyms-independent, silence boot dmesg log strings, and apply R14 optional fixes."""
    def _raw(txt: str) -> str:
        marker = "COS17_FGETPRIORITY_KALLSYMS_SAFE"
        if marker in txt:
            return txt
        target = "int ret = arm64_b_or_bl_patch(hook_p, get_ksym_size(hook_p, estimate_sz), hook_p, tgt);"
        assert target in txt, "Anchor self_patch_hook not found in drivers/fgetpriority/routine_raw.c"
        replacement = (
            f"/* {marker} */ "
            "int ret = arm64_b_or_bl_patch(hook_p, estimate_sz, hook_p, tgt);"
        )
        return txt.replace(target, replacement, 1)

    def _main(txt: str) -> str:
        marker = "COS17_FGETPRIORITY_SILENT_LOG"
        if marker in txt:
            return txt
        target = (
            "#ifdef pr_fmt\n"
            "#undef pr_fmt\n"
            "#define pr_fmt(fmt) \"fgetpriority: \" fmt\n"
            "#endif"
        )
        assert target in txt, "Anchor pr_fmt not found in drivers/fgetpriority/main.c"
        replacement = (
            f"{target}\n"
            f"/* {marker}: suppress boot dmesg & .rodata log strings cleanly */\n"
            "#undef pr_info\n"
            "#define pr_info(fmt, ...) no_printk(fmt, ##__VA_ARGS__)"
        )
        return txt.replace(target, replacement, 1)

    def _routine_h(txt: str) -> str:
        # Round 14 Group C (fgetpriority bug 1 — rcu_dereference real_parent & multi-user normalization order)
        txt = _r14_replace_optional(
            txt,
            "    for_each_process(p) {\n"
            "        if (task_uid(p).val == uid && p->real_parent)\n"
            "        {\n"
            "        \towner = task_uid(p->real_parent).val;\n"
            "         \tbreak;\n"
            "        }\n"
            "    }",
            "    for_each_process(p) { /* COS17_R14_FGP_RCU_PARENT */\n"
            "        struct task_struct *parent = rcu_dereference(p->real_parent);\n\n"
            "        if (task_uid(p).val == uid && parent) {\n"
            "            owner = task_uid(parent).val;\n"
            "            break;\n"
            "        }\n"
            "    }",
            "fgetpriority routine.h rcu_dereference(p->real_parent)",
        )
        txt = _r14_replace_optional(
            txt,
            "\tint cuid = current_uid().val;\n"
            "\tif (unlikely(cuid >= AID_USER_OFFSET))\n"
            "\t\tcuid %= AID_USER_OFFSET;\n\n"
            "\tif (cuid < MIN_APP_PROCESS_UID)\n"
            "\t\treturn false;\n\n"
            "\tif (cuid >= MIN_ISOLATED_PROCESS_UID)\n"
            "\t\tcuid = get_owner_of_app_zygote_uid(cuid);",
            "\tint raw_cuid = current_uid().val; /* COS17_R14_FGP_MULTIUSER_ORDER */\n"
            "\tint cuid = (unlikely(raw_cuid >= AID_USER_OFFSET)) ? (raw_cuid % AID_USER_OFFSET) : raw_cuid;\n\n"
            "\tif (cuid < MIN_APP_PROCESS_UID)\n"
            "\t\treturn false;\n\n"
            "\tif (cuid >= MIN_ISOLATED_PROCESS_UID) {\n"
            "\t\tcuid = get_owner_of_app_zygote_uid(raw_cuid);\n"
            "\t\tif (unlikely(cuid >= AID_USER_OFFSET))\n"
            "\t\t\tcuid %= AID_USER_OFFSET;\n"
            "\t}",
            "fgetpriority routine.h multi-user app-zygote order",
        )
        return txt

    def _branch_patch_h(txt: str) -> str:
        # Round 14 Group C (fgetpriority bug 2 — check aarch64_insn_patch_text() return value)
        return _r14_replace_optional(
            txt,
            "\tint res = aarch64_insn_patch_text(arr_addr, arr_insn, 1);\n"
            '\tpr_info("%s: patched callsite: 0x%lx ret: %d\\n", __func__, curr_addr, res);\n'
            "\tpatched++;",
            "\tint res = aarch64_insn_patch_text(arr_addr, arr_insn, 1); /* COS17_R14_FGP_PATCH_RET */\n"
            '\tpr_info("%s: patched callsite: 0x%lx ret: %d\\n", __func__, curr_addr, res);\n'
            "\tif (res)\n"
            "\t\treturn res;\n"
            "\tpatched++;",
            "fgetpriority arm64_branch_patch.h check patch return",
        )

    patch_file(
        os.path.join(kroot, "drivers/fgetpriority/routine_raw.c"),
        "fgetpriority kallsyms-independent self-patch",
        _raw,
    )
    patch_file(
        os.path.join(kroot, "drivers/fgetpriority/main.c"),
        "fgetpriority silent pr_info boot log",
        _main,
    )
    fgp_rh = os.path.join(kroot, "drivers/fgetpriority/routine.h")
    if not os.path.exists(fgp_rh):
        fgp_rh = os.path.join(kroot, "drivers/fgetpriority/kernel/routine.h")
    if os.path.exists(fgp_rh):
        patch_file(fgp_rh, "fgetpriority R14 optional rcu_dereference & multi-user order", _routine_h)
    fgp_bp = os.path.join(kroot, "drivers/fgetpriority/arm64_branch_patch.h")
    if not os.path.exists(fgp_bp):
        fgp_bp = os.path.join(kroot, "drivers/fgetpriority/kernel/arm64_branch_patch.h")
    if os.path.exists(fgp_bp):
        patch_file(fgp_bp, "fgetpriority R14 optional aarch64_insn_patch_text return check", _branch_patch_h)


def patch_kallsyms_extra_hide(kroot: str) -> None:
    """Extend SuSFS build-time scripts/kallsyms.c filter to handle ThinLTO .llvm.* suffixes and hide all BakaSU, SuSFS, fgetpriority, NoMount, and Baseband Guard symbols."""
    def _ksym(txt: str) -> str:
        marker = "COS17_EXTRA_KALLSYMS_HIDE"
        if marker in txt:
            return txt
        target = (
            "\tif (ksu_susfs_symbol_hide) {\n"
            "\t\tconst char * const *p;\n\n"
            "\t\tfor (p = ksu_susfs_prefixes; *p; p++)\n"
            "\t\t\tif (!strcmp(sym_name, *p))\n"
            "\t\t\t\treturn 0;\n"
            "\t}"
        )
        assert target in txt, "Anchor ksu_susfs_symbol_hide loop not found in scripts/kallsyms.c"
        replacement = (
            "\tif (ksu_susfs_symbol_hide) {\n"
            f"\t\t/* {marker}: strip ThinLTO/clone suffixes (.llvm./.isra./.constprop.) for SuSFS exact\n"
            "\t\t * list and prefix-hide BakaSU, SuSFS, fgetpriority, NoMount, and Baseband Guard symbols */\n"
            "\t\tstatic const char * const cos17_extra_hide_prefixes[] = {\n"
            '\t\t\t"ksu_",\n'
            '\t\t\t"susfs_",\n'
            '\t\t\t"fgetpriority",\n'
            '\t\t\t"gphook_",\n'
            '\t\t\t"getpriority_hook_",\n'
            '\t\t\t"getpriority_kp_",\n'
            '\t\t\t"kp_find_user",\n'
            '\t\t\t"get_ksym_size",\n'
            '\t\t\t"init_kprobe",\n'
            '\t\t\t"nomount",\n'
            '\t\t\t"nm_",\n'
            '\t\t\t"dummy_key_",\n'
            '\t\t\t"baseband_guard",\n'
            '\t\t\t"bbg_",\n'
            '\t\t\t"bb_file_permission",\n'
            '\t\t\t"bb_file_ioctl",\n'
            '\t\t\t"bb_inode_setattr",\n'
            '\t\t\t"bb_bprm_set_creds",\n'
            '\t\t\t"bb_cred_",\n'
            '\t\t\t"allow_has",\n'
            '\t\t\t"allow_add",\n'
            '\t\t\t"is_zram_device",\n'
            '\t\t\t"slot_suffix_from_cmdline",\n'
            '\t\t\t"partition_name_in_allowlist",\n'
            '\t\t\t"is_allowed_partition_dev_resolve",\n'
            '\t\t\t"reverse_allow_match_and_cache",\n'
            '\t\t\t"do_ksu_",\n'
            '\t\t\t"do_track_throne",\n'
            '\t\t\t"is_ksud_",\n'
            '\t\t\t"setup_ksu_cred",\n'
            '\t\t\t"crown_manager",\n'
            '\t\t\t"detect_conflict_thread",\n'
            '\t\t\t"do_dynamic_manager",\n'
            '\t\t\t"do_get_kernel_patch_implement",\n'
            '\t\t\t"do_get_managers",\n'
            '\t\t\t"do_get_hook_type",\n'
            '\t\t\t"do_get_full_version",\n'
            '\t\t\t"has_v1_signature_file",\n'
            '\t\t\t"manage_try_umount",\n'
            '\t\t\t"my_sel_open_handle_status",\n'
            '\t\t\t"my_write_access",\n'
            '\t\t\t"my_write_context",\n'
            '\t\t\t"stop_init_rc_hook",\n'
            '\t\t\t"get_pkg_from_apk_path",\n'
            '\t\t\t"is_manager",\n'
            '\t\t\t"is_zygote_next",\n'
            '\t\t\t"try_umount",\n'
            '\t\t\t"security_context_to_sid_live",\n'
            '\t\t\t"uid_policy_",\n'
            '\t\t\t"default_uid_policy_umount",\n'
            '\t\t\t"require_load_policy_perm",\n'
            '\t\t\t"do_check_fastbootd",\n'
            '\t\t\t"phys_from_virt",\n'
            '\t\t\t"cos17_rkpvb_",\n'
            '\t\t\t"__initcall_cos17_rkpvb",\n'
            "\t\t\tNULL\n"
            "\t\t};\n"
            "\t\tconst char * const *p;\n"
            "\t\tconst char *dot = strchr(sym_name, '.');\n"
            "\t\tsize_t base_len = dot ? (size_t)(dot - sym_name) : strlen(sym_name);\n\n"
            "\t\tfor (p = ksu_susfs_prefixes; *p; p++)\n"
            "\t\t\tif (!strcmp(sym_name, *p) ||\n"
            "\t\t\t    (dot && strlen(*p) == base_len && !strncmp(sym_name, *p, base_len)))\n"
            "\t\t\t\treturn 0;\n"
            "\t\tfor (p = cos17_extra_hide_prefixes; *p; p++)\n"
            "\t\t\tif (!strncmp(sym_name, *p, strlen(*p)))\n"
            "\t\t\t\treturn 0;\n"
            "\t}"
        )
        return txt.replace(target, replacement, 1)

    patch_file(os.path.join(kroot, "scripts/kallsyms.c"), "kallsyms ThinLTO + extra add-on symbol hiding", _ksym)


def patch_driver_safety_fixes(kroot: str) -> None:
    """Fix verified memory-safety, stack-overflow, and crash bugs in thermal_core.c, goodix_ts_core.c, and fs/kernfs/file.c."""
    # 1. drivers/thermal/thermal_core.c: fix 4096-into-128 BSS overflow + format-string bugs
    def _thermal(txt: str) -> str:
        replacements = [
            (
                "\treturn snprintf(buf, PAGE_SIZE, boost_buf);",
                '\treturn scnprintf(buf, PAGE_SIZE, "%s", boost_buf);',
            ),
            (
                "\tint ret;\n\tret = snprintf(boost_buf, PAGE_SIZE, buf);",
                '\tscnprintf(boost_buf, sizeof(boost_buf), "%s", buf);',
            ),
            (
                "\treturn snprintf(buf, PAGE_SIZE, board_sensor_temp);",
                '\treturn scnprintf(buf, PAGE_SIZE, "%s", board_sensor_temp);',
            ),
            (
                "\tsnprintf(board_sensor_temp, PAGE_SIZE, buf);",
                '\tscnprintf(board_sensor_temp, sizeof(board_sensor_temp), "%s", buf);',
            ),
            (
                "\treturn snprintf(buf, PAGE_SIZE, board_sensor_second_temp);",
                '\treturn scnprintf(buf, PAGE_SIZE, "%s", board_sensor_second_temp);',
            ),
            (
                "\tsnprintf(board_sensor_second_temp, PAGE_SIZE, buf);",
                '\tscnprintf(board_sensor_second_temp, sizeof(board_sensor_second_temp), "%s", buf);',
            ),
        ]
        if 'sizeof(boost_buf)' in txt and 'sizeof(board_sensor_second_temp)' in txt:
            return txt
        for old, new in replacements:
            assert old in txt, f"Anchor not found in drivers/thermal/thermal_core.c: {old!r}"
            txt = txt.replace(old, new, 1)
        return txt

    patch_file(
        os.path.join(kroot, "drivers/thermal/thermal_core.c"),
        "thermal_core.c BSS overflow & format-string fix",
        _thermal,
    )

    # 2. drivers/input/touchscreen/goodix_9916/goodix_ts_core.c: fix missing braces + unbalanced pm_runtime_enable
    def _goodix(txt: str) -> str:
        if "pm_runtime_enabled(global_spi_parent_device)" in txt:
            return txt
        pairs = [
            (
                "\t\tif (global_spi_parent_device != NULL)\n"
                "\t\t\tpm_runtime_set_autosuspend_delay(global_spi_parent_device, 250);\n"
                "\t\t\tpm_runtime_use_autosuspend(global_spi_parent_device);\n"
                "\t\t\tpm_runtime_enable(global_spi_parent_device);",
                "\t\tif (global_spi_parent_device != NULL) {\n"
                "\t\t\tpm_runtime_set_autosuspend_delay(global_spi_parent_device, 250);\n"
                "\t\t\tpm_runtime_use_autosuspend(global_spi_parent_device);\n"
                "\t\t\tif (!pm_runtime_enabled(global_spi_parent_device))\n"
                "\t\t\t\tpm_runtime_enable(global_spi_parent_device);\n"
                "\t\t}",
            ),
            (
                "\t\tif (global_spi_parent_device != NULL)\n"
                "\t\t\tpm_runtime_set_autosuspend_delay(global_spi_parent_device, 50);\n"
                "\t\t\tpm_runtime_use_autosuspend(global_spi_parent_device);\n"
                "\t\t\tpm_runtime_enable(global_spi_parent_device);",
                "\t\tif (global_spi_parent_device != NULL) {\n"
                "\t\t\tpm_runtime_set_autosuspend_delay(global_spi_parent_device, 50);\n"
                "\t\t\tpm_runtime_use_autosuspend(global_spi_parent_device);\n"
                "\t\t\tif (!pm_runtime_enabled(global_spi_parent_device))\n"
                "\t\t\t\tpm_runtime_enable(global_spi_parent_device);\n"
                "\t\t}",
            ),
        ]
        for old, new in pairs:
            assert old in txt, "Anchor global_spi_parent_device block not found in goodix_ts_core.c"
            txt = txt.replace(old, new, 1)
        return txt

    goodix_path = os.path.join(kroot, "drivers/input/touchscreen/goodix_9916/goodix_ts_core.c")
    if os.path.exists(goodix_path):
        patch_file(goodix_path, "goodix_ts_core.c missing braces & pm_runtime_enable guard", _goodix)

    # 3. fs/kernfs/file.c: shrink buf_onstack from 4097B (4176B stack frame warning) to 128B (kmalloc fallback already present)
    def _kernfs(txt: str) -> str:
        marker = "/* COS17_KERNFS_STACK_FIX */"
        if marker in txt:
            return txt
        target = "\tchar buf_onstack[SZ_4K + 1] __aligned(sizeof(long));"
        assert target in txt, "Anchor buf_onstack[SZ_4K + 1] not found in fs/kernfs/file.c"
        return txt.replace(
            target,
            f"\tchar buf_onstack[128] __aligned(sizeof(long)); {marker}",
            1,
        )

    patch_file(
        os.path.join(kroot, "fs/kernfs/file.c"),
        "kernfs_fop_write 4KB->128B stack frame fix",
        _kernfs,
    )

    # 4. lib/iov_iter.c: remove duplicate kmap_local_page/memset/kunmap_local after memzero_page() in pipe_zero()
    #    (fixes real double-zeroing merge artifact + -Wdeclaration-after-statement warning)
    def _iov_iter(txt: str) -> str:
        marker = "/* COS17_IOV_ITER_DOUBLE_ZERO_FIX */"
        if marker in txt:
            return txt
        target = (
            "\t\tmemzero_page(pipe->bufs[idx].page, off, chunk);\n"
            "\t\tchar *p = kmap_local_page(pipe->bufs[idx].page);\n"
            "\t\tmemset(p + off, 0, chunk);\n"
            "\t\tkunmap_local(p);"
        )
        assert target in txt, "Anchor duplicate pipe_zero memset not found in lib/iov_iter.c"
        return txt.replace(
            target,
            f"\t\tmemzero_page(pipe->bufs[idx].page, off, chunk); {marker}",
            1,
        )

    patch_file(
        os.path.join(kroot, "lib/iov_iter.c"),
        "lib/iov_iter.c pipe_zero double-zeroing fix",
        _iov_iter,
    )

    # 5. goodix_9916/goodix_brl_hw.c: heap-allocate 2000B frame_buf in brld_get_framedata (eliminates 2080B stack frame)
    def _goodix_brl(txt: str) -> str:
        marker = "/* COS17_GOODIX_STACK_FIX */"
        if marker in txt:
            return txt
        decl_old = (
            "\tunsigned char frame_buf[FRAME_DATA_MAX_LEN];\n"
            "\tunsigned char *cur_ptr;\n"
            "\tu32 flag_addr = cd->ic_info.misc.frame_data_addr;\n"
        )
        decl_new = (
            "\tunsigned char *frame_buf;\n"
            "\tunsigned char *cur_ptr;\n"
            "\tu32 flag_addr = cd->ic_info.misc.frame_data_addr;\n\n"
            f"\tframe_buf = kzalloc(FRAME_DATA_MAX_LEN, GFP_KERNEL); {marker}\n"
            "\tif (!frame_buf)\n"
            "\t\treturn -ENOMEM;\n"
        )
        exit_old = (
            "\tmemcpy((u8 *)(info->buff + info->used_size), cur_ptr + 8,\n"
            "\t\t\tcd->ic_info.misc.mutual_struct_len - 8);\n\n"
            "exit:\n"
            "\treturn ret;"
        )
        exit_new = (
            "\tmemcpy((u8 *)(info->buff + info->used_size), cur_ptr + 8,\n"
            "\t\t\tcd->ic_info.misc.mutual_struct_len - 8);\n\n"
            "exit:\n"
            "\tkfree(frame_buf);\n"
            "\treturn ret;"
        )
        assert decl_old in txt, "Anchor brld_get_framedata frame_buf not found in goodix_brl_hw.c"
        assert exit_old in txt, "Anchor brld_get_framedata exit not found in goodix_brl_hw.c"
        txt = txt.replace(decl_old, decl_new, 1)
        txt = txt.replace(exit_old, exit_new, 1)
        return txt

    goodix_brl_path = os.path.join(kroot, "drivers/input/touchscreen/goodix_9916/goodix_brl_hw.c")
    if os.path.exists(goodix_brl_path):
        patch_file(goodix_brl_path, "goodix_brl_hw.c brld_get_framedata heap frame_buf fix", _goodix_brl)

    # 6. goodix_9916/goodix_ts_inspect.c: fix all 18x NULL deref & 1-byte memset bugs
    #    (vmalloc + memset(ptr,0,sizeof(*ptr)) before NULL check -> vzalloc)
    #    and move 4x 2000B stack frame_buf arrays into heap-allocated struct goodix_ts_test
    #    (eliminates 2176B stack frame warning in goodix_capacitance_test)
    def _goodix_inspect(txt: str) -> str:
        marker_vz = "/* COS17_GOODIX_VZALLOC_FIX */"
        marker_vz_all = "/* COS17_GOODIX_VZALLOC_ALL_FIX */"
        marker_st = "/* COS17_GOODIX_INSPECT_STACK_FIX */"
        if marker_vz in txt and marker_vz_all in txt and marker_st in txt:
            return txt
        if marker_vz_all not in txt:
            pat = re.compile(
                r"^(\t)(\w+)\s*=\s*(?:\(char\*\))?vmalloc\(([^;\n]+)\);\n\tmemset\(\2,0,sizeof\(\*\2\)\);",
                re.M,
            )
            txt, cnt_vm = pat.subn(
                rf"\1\2 = vzalloc(\3); {marker_vz} {marker_vz_all}",
                txt,
            )
            assert cnt_vm == 18, f"Expected 18 vmalloc+memset blocks in goodix_ts_inspect.c, got {cnt_vm}"
        if marker_st not in txt:
            fb_decl = "\tunsigned char frame_buf[FRAME_DATA_MAX_LEN];"
            cnt_fb = txt.count(fb_decl)
            assert cnt_fb == 4, f"Expected 4 frame_buf stack arrays in goodix_ts_inspect.c, got {cnt_fb}"
            txt = txt.replace(fb_decl, "\tunsigned char *frame_buf = ts_test->frame_buf;")

            fb_sz = "ts_test_read(ts_test, flag_addr, frame_buf, sizeof(frame_buf));"
            cnt_sz = txt.count(fb_sz)
            assert cnt_sz == 4, f"Expected 4 sizeof(frame_buf) calls in goodix_ts_inspect.c, got {cnt_sz}"
            txt = txt.replace(fb_sz, "ts_test_read(ts_test, flag_addr, frame_buf, FRAME_DATA_MAX_LEN);")

            st_anchor = "\tchar test_info[TS_RAWDATA_RESULT_MAX];\n};"
            assert st_anchor in txt, "Anchor struct goodix_ts_test end not found in goodix_ts_inspect.c"
            txt = txt.replace(
                st_anchor,
                f"\tchar test_info[TS_RAWDATA_RESULT_MAX];\n\tunsigned char frame_buf[FRAME_DATA_MAX_LEN]; {marker_st}\n}};",
                1,
            )
        return txt

    goodix_inspect_path = os.path.join(kroot, "drivers/input/touchscreen/goodix_9916/goodix_ts_inspect.c")
    if os.path.exists(goodix_inspect_path):
        patch_file(
            goodix_inspect_path,
            "goodix_ts_inspect.c vzalloc NULL-deref & 2KB stack frame fix",
            _goodix_inspect,
        )

    # 7. techpack/display/msm/mi_disp/{mi_disp_procfs.c,mi_disp_log.c}:
    #    fix strim() shifting kmalloc pointer before kfree() (SLUB corruption),
    #    count == 0 ZERO_SIZE_PTR underflow, unbounded kmalloc(count), and missing NUL-termination
    def _midisp_procfs(txt: str) -> str:
        marker = "/* COS17_MIDISP_PROCFS_FIX */"
        if marker in txt:
            return txt
        tx_old = (
            "\tstruct disp_display *dd_ptr = PDE_DATA(file_inode(filp));\n"
            "\tchar *input = NULL;\n"
            "\tint type;\n"
            "\tint ret = 0;\n\n"
            "\tif (dd_ptr->intf_type != MI_INTF_DSI) {\n"
            '\t\tDISP_ERROR("unsupported display(%s intf)\\n",\n'
            "\t\t\tget_disp_intf_type_name(dd_ptr->intf_type));\n"
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tinput = kmalloc(count, GFP_KERNEL);\n"
            "\tif (!input) {\n"
            "\t\treturn -ENOMEM;\n"
            "\t}\n"
            "\tif (copy_from_user(input, buf, count)) {\n"
            '\t\tDISP_ERROR("copy from user failed\\n");\n'
            "\t\tret = -EFAULT;\n"
            "\t\tgoto exit;\n"
            "\t}\n"
            "\tinput[count-1] = '\\0';\n"
            '\tDISP_DEBUG("copy_from_user input: %s\\n", input);\n\n'
            "\t/* removes leading and trailing whitespace from input_copy */\n"
            "\tinput = strim(input);\n"
            "\tret = kstrtoint(input, 10, &type);"
        )
        tx_new = (
            "\tstruct disp_display *dd_ptr = PDE_DATA(file_inode(filp));\n"
            f"\tchar *input = NULL, *trimmed; {marker}\n"
            "\tint type;\n"
            "\tint ret = 0;\n\n"
            "\tif (dd_ptr->intf_type != MI_INTF_DSI) {\n"
            '\t\tDISP_ERROR("unsupported display(%s intf)\\n",\n'
            "\t\t\tget_disp_intf_type_name(dd_ptr->intf_type));\n"
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tif (!count || count > PAGE_SIZE)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tinput = kmalloc(count + 1, GFP_KERNEL);\n"
            "\tif (!input) {\n"
            "\t\treturn -ENOMEM;\n"
            "\t}\n"
            "\tif (copy_from_user(input, buf, count)) {\n"
            '\t\tDISP_ERROR("copy from user failed\\n");\n'
            "\t\tret = -EFAULT;\n"
            "\t\tgoto exit;\n"
            "\t}\n"
            "\tinput[count] = '\\0';\n"
            '\tDISP_DEBUG("copy_from_user input: %s\\n", input);\n\n'
            "\t/* removes leading and trailing whitespace without shifting kmalloc pointer */\n"
            "\ttrimmed = strim(input);\n"
            "\tret = kstrtoint(trimmed, 10, &type);"
        )
        assert tx_old in txt, "Anchor mi_disp_procfs_tx_cmd_set_write not found in mi_disp_procfs.c"
        txt = txt.replace(tx_old, tx_new, 1)

        rw_old = (
            "\tinput = kmalloc(count, GFP_KERNEL);\n"
            "\tif (!input) {\n"
            "\t\treturn -ENOMEM;\n"
            "\t}\n"
            "\tif (copy_from_user(input, buf, count)) {\n"
            '\t\tDISP_ERROR("copy from user failed\\n");\n'
            "\t\tret = -EFAULT;\n"
            "\t\tgoto exit;\n"
            "\t}\n"
            "\tinput[count-1] = '\\0';\n"
            '\tDISP_DEBUG("copy_from_user input: %s\\n", input);\n\n'
            "\tret = mi_dsi_display_write_mipi_reg(dd_ptr->display, input);"
        )
        rw_new = (
            "\tif (!count || count > PAGE_SIZE)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tinput = kmalloc(count + 1, GFP_KERNEL);\n"
            "\tif (!input) {\n"
            "\t\treturn -ENOMEM;\n"
            "\t}\n"
            "\tif (copy_from_user(input, buf, count)) {\n"
            '\t\tDISP_ERROR("copy from user failed\\n");\n'
            "\t\tret = -EFAULT;\n"
            "\t\tgoto exit;\n"
            "\t}\n"
            "\tinput[count] = '\\0';\n"
            '\tDISP_DEBUG("copy_from_user input: %s\\n", input);\n\n'
            "\tret = mi_dsi_display_write_mipi_reg(dd_ptr->display, input);"
        )
        assert rw_old in txt, "Anchor mi_disp_procfs_mipi_rw_write not found in mi_disp_procfs.c"
        return txt.replace(rw_old, rw_new, 1)

    midisp_procfs_path = os.path.join(kroot, "techpack/display/msm/mi_disp/mi_disp_procfs.c")
    if os.path.exists(midisp_procfs_path):
        patch_file(midisp_procfs_path, "mi_disp_procfs.c strim/kfree & count bounds fix", _midisp_procfs)

    def _midisp_log(txt: str) -> str:
        marker = "/* COS17_MIDISP_LOG_FIX */"
        if marker in txt:
            return txt
        log_old = (
            "\tinput = kmalloc(count, GFP_KERNEL);\n"
            "\tif (!input) {\n"
            "\t\tret = -ENOMEM;\n"
            "\t\tgoto err_exit;\n"
            "\t}\n"
            "\tif (copy_from_user(input, buf, count)) {\n"
            '\t\tDISP_ERROR("copy from user failed\\n");\n'
            "\t\tret = -EFAULT;\n"
            "\t\tgoto err_free_mem;\n"
            "\t}\n\n"
            "\tlog_buf = &disp_log->log[LOG_TYPE_USER];"
        )
        log_new = (
            f"\tif (!count || count > PAGE_SIZE) {{ {marker}\n"
            "\t\tret = -EINVAL;\n"
            "\t\tgoto err_exit;\n"
            "\t}\n\n"
            "\tinput = kmalloc(count + 1, GFP_KERNEL);\n"
            "\tif (!input) {\n"
            "\t\tret = -ENOMEM;\n"
            "\t\tgoto err_exit;\n"
            "\t}\n"
            "\tif (copy_from_user(input, buf, count)) {\n"
            '\t\tDISP_ERROR("copy from user failed\\n");\n'
            "\t\tret = -EFAULT;\n"
            "\t\tgoto err_free_mem;\n"
            "\t}\n"
            "\tinput[count] = '\\0';\n\n"
            "\tlog_buf = &disp_log->log[LOG_TYPE_USER];"
        )
        assert log_old in txt, "Anchor mi_disp_log_write not found in mi_disp_log.c"
        return txt.replace(log_old, log_new, 1)

    def _midisp_log_read(txt: str) -> str:
        marker = "/* COS17_MIDISP_LOG_READ_FIX */"
        if marker in txt:
            return txt
        wrap_old = (
            "\tif (log_buf->pos.wrap) {\n"
            "\t\tif (log_buf->pos.offset + read_len < log_buf->size) {\n"
            "\t\t\tif (copy_to_user(buf, &log_buf->buf[log_buf->pos.offset],\n"
            "\t\t\t\t\tread_len)) {\n"
            "\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\tgoto out;\n"
            "\t\t\t}\n"
            "\t\t} else {\n"
            "\t\t\tif (copy_to_user(buf, &log_buf->buf[log_buf->pos.offset],\n"
            "\t\t\t\t\tlog_buf->size - log_buf->pos.offset)) {\n"
            "\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\tgoto out;\n"
            "\t\t\t}\n"
            "\t\t\tif (copy_to_user(buf + log_buf->size - log_buf->pos.offset,\n"
            "\t\t\t\t\t&log_buf->buf[log_buf->pos.offset],\n"
            "\t\t\t\t\tread_len - (log_buf->size - log_buf->pos.offset))) {\n"
            "\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\tgoto out;\n"
            "\t\t\t}\n"
            "\t\t}"
        )
        wrap_new = (
            f"\tif (log_buf->pos.wrap) {{ {marker}\n"
            "\t\tif (log_buf->pos.offset >= log_buf->size) {\n"
            "\t\t\tret = -EIO;\n"
            "\t\t\tgoto out;\n"
            "\t\t}\n"
            "\t\tif (log_buf->pos.offset + read_len <= log_buf->size) {\n"
            "\t\t\tif (copy_to_user(buf, &log_buf->buf[log_buf->pos.offset],\n"
            "\t\t\t\t\tread_len)) {\n"
            "\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\tgoto out;\n"
            "\t\t\t}\n"
            "\t\t} else {\n"
            "\t\t\tif (copy_to_user(buf, &log_buf->buf[log_buf->pos.offset],\n"
            "\t\t\t\t\tlog_buf->size - log_buf->pos.offset)) {\n"
            "\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\tgoto out;\n"
            "\t\t\t}\n"
            "\t\t\tif (copy_to_user(buf + log_buf->size - log_buf->pos.offset,\n"
            "\t\t\t\t\t&log_buf->buf[0],\n"
            "\t\t\t\t\tread_len - (log_buf->size - log_buf->pos.offset))) {\n"
            "\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\tgoto out;\n"
            "\t\t\t}\n"
            "\t\t}"
        )
        assert wrap_old in txt, "Anchor mi_disp_log_read wrap not found in mi_disp_log.c"
        return txt.replace(wrap_old, wrap_new, 1)

    midisp_log_path = os.path.join(kroot, "techpack/display/msm/mi_disp/mi_disp_log.c")
    if os.path.exists(midisp_log_path):
        patch_file(midisp_log_path, "mi_disp_log.c count bounds & NUL-termination fix", _midisp_log)
        patch_file(midisp_log_path, "mi_disp_log.c wrap-around read OOB fix", _midisp_log_read)

    # 8. techpack/audio/asoc/codecs/tfa9874/src/tfa98xx.c:
    #    fix profile_write unbounded stack overflow on char name[100] and
    #    list_for_each_entry OOB cursor deref in reg_write / rw_read / rw_write
    def _tfa98xx_misc(txt: str) -> str:
        marker = "/* COS17_TFA98XX_MISC_FIX */"
        if marker in txt:
            return txt

        prof_old = (
            "\tstruct tfa98xx *tfa98xx = NULL;\n"
            "\tchar name[100] = { 0 };\n"
            "\tint ret = 0;\n"
            "\tint profileID = 0;\n\n"
            '\tpr_info("entry count=%d\\n", (int)count);\n\n'
            "\tmemset(name, 0x00, sizeof(name));\n"
            "\tret = copy_from_user(name, user_buf, count);\n"
            '\tpr_info("profile name=%s\\n", name);'
        )
        prof_new = (
            "\tstruct tfa98xx *tfa98xx = NULL;\n"
            f"\tchar name[100] = {{ 0 }}; {marker}\n"
            "\tint profileID = 0;\n\n"
            '\tpr_info("entry count=%d\\n", (int)count);\n\n'
            "\tif (!count || count >= sizeof(name))\n"
            "\t\treturn -EINVAL;\n"
            "\tif (copy_from_user(name, user_buf, count))\n"
            "\t\treturn -EFAULT;\n"
            "\tname[count] = '\\0';\n"
            '\tpr_info("profile name=%s\\n", name);'
        )
        assert prof_old in txt, "Anchor tfa98xx_misc_device_profile_write not found in tfa98xx.c"
        txt = txt.replace(prof_old, prof_new, 1)

        reg_old = (
            "\tstruct tfa98xx *tfa98xx = NULL;\n"
            "\tu8 address[2] = {0, 0};\n"
            "\tint ret = 0;\n\n"
            '\tpr_info("entry    count=%d\\n", (int)count);\n'
            "\tif (count != 2) {\n"
            '\t\tpr_err("invalid register address\\n");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tret = copy_from_user(address, user_buf, count);\n"
            "\tif (ret) {\n"
            '\t\tpr_err("copy data from user space failed.\\n");\n'
            "\t}\n\n"
            "    gCurrentAddress = (uint16_t)address[0];  /* device address */\n"
            "    list_for_each_entry(tfa98xx, &tfa98xx_device_list, list) {\n"
            "        if (gCurrentAddress == tfa98xx->i2c->addr) {\n"
            "            break;                \n"
            "        }\n"
            "    }\n"
            "    tfa98xx->reg = address[1]; /* sub address */"
        )
        reg_new = (
            "\tstruct tfa98xx *pos, *tfa98xx = NULL;\n"
            "\tu8 address[2] = {0, 0};\n"
            "\tint ret = 0;\n\n"
            '\tpr_info("entry    count=%d\\n", (int)count);\n'
            "\tif (count != 2) {\n"
            '\t\tpr_err("invalid register address\\n");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tret = copy_from_user(address, user_buf, count);\n"
            "\tif (ret) {\n"
            '\t\tpr_err("copy data from user space failed.\\n");\n'
            "\t\treturn -EFAULT;\n"
            "\t}\n\n"
            "\tgCurrentAddress = (uint16_t)address[0];  /* device address */\n"
            "\tlist_for_each_entry(pos, &tfa98xx_device_list, list) {\n"
            "\t\tif (gCurrentAddress == pos->i2c->addr) {\n"
            "\t\t\ttfa98xx = pos;\n"
            "\t\t\tbreak;\n"
            "\t\t}\n"
            "\t}\n"
            "\tif (!tfa98xx)\n"
            "\t\treturn -ENODEV;\n"
            "\ttfa98xx->reg = address[1]; /* sub address */"
        )
        assert reg_old in txt, "Anchor tfa98xx_misc_device_reg_write not found in tfa98xx.c"
        txt = txt.replace(reg_old, reg_new, 1)

        rdr_old = (
            "\tstruct tfa98xx *tfa98xx = NULL;\n"
            "\tstruct i2c_msg msgs[] = {\n"
            "\t\t{\n"
            "\t\t\t.addr = 0,\n"
            "\t\t\t.flags = 0,\n"
            "\t\t\t.len = 1,\n"
            "\t\t\t.buf = NULL,\n"
            "\t\t},\n"
            "\t\t{\n"
            "\t\t\t.addr = 0,\n"
            "\t\t\t.flags = I2C_M_RD,\n"
            "\t\t\t.len = count,\n"
            "\t\t\t.buf = NULL,\n"
            "\t\t},\n"
            "\t};\n\n"
            "\tu8 *data;\n"
            "\tint ret;\n"
            "\tint retries = I2C_RETRIES;\n\n"
            '\tpr_info("entry    count=%d\\n", (int)count);\n'
            "    list_for_each_entry(tfa98xx, &tfa98xx_device_list, list) {\n"
            "        if (gCurrentAddress == tfa98xx->i2c->addr) {\n"
            "            msgs[0].addr = tfa98xx->i2c->addr;\n"
            "            msgs[0].buf = &tfa98xx->reg;\n"
            "            msgs[1].addr = tfa98xx->i2c->addr;\n"
            "            break;\n"
            "        }\n"
            "    }\n\n"
            "\tdata = kmalloc(count+1, GFP_KERNEL);"
        )
        rdr_new = (
            "\tstruct tfa98xx *pos, *tfa98xx = NULL;\n"
            "\tstruct i2c_msg msgs[] = {\n"
            "\t\t{\n"
            "\t\t\t.addr = 0,\n"
            "\t\t\t.flags = 0,\n"
            "\t\t\t.len = 1,\n"
            "\t\t\t.buf = NULL,\n"
            "\t\t},\n"
            "\t\t{\n"
            "\t\t\t.addr = 0,\n"
            "\t\t\t.flags = I2C_M_RD,\n"
            "\t\t\t.len = count,\n"
            "\t\t\t.buf = NULL,\n"
            "\t\t},\n"
            "\t};\n\n"
            "\tu8 *data;\n"
            "\tint ret;\n"
            "\tint retries = I2C_RETRIES;\n\n"
            '\tpr_info("entry    count=%d\\n", (int)count);\n'
            "\tif (!count || count > PAGE_SIZE)\n"
            "\t\treturn -EINVAL;\n"
            "\tlist_for_each_entry(pos, &tfa98xx_device_list, list) {\n"
            "\t\tif (gCurrentAddress == pos->i2c->addr) {\n"
            "\t\t\ttfa98xx = pos;\n"
            "\t\t\tmsgs[0].addr = tfa98xx->i2c->addr;\n"
            "\t\t\tmsgs[0].buf = &tfa98xx->reg;\n"
            "\t\t\tmsgs[1].addr = tfa98xx->i2c->addr;\n"
            "\t\t\tbreak;\n"
            "\t\t}\n"
            "\t}\n"
            "\tif (!tfa98xx)\n"
            "\t\treturn -ENODEV;\n\n"
            "\tdata = kmalloc(count + 1, GFP_KERNEL);"
        )
        assert rdr_old in txt, "Anchor tfa98xx_misc_device_rw_read not found in tfa98xx.c"
        txt = txt.replace(rdr_old, rdr_new, 1)

        rww_old = (
            "\tstruct tfa98xx *tfa98xx = NULL;\n"
            "\tu8 *data;\n"
            "\tint ret;\n"
            "\tint retries = I2C_RETRIES;\n"
            '\tpr_info("entry    count=%d\\n", (int)count);\n\n'
            "    data = kmalloc(count+1, GFP_KERNEL);\n"
            "\tif (data == NULL) {\n"
            '\t\tpr_debug("can not allocate memory\\n");\n'
            "\t\treturn  -ENOMEM;\n"
            "\t}\n"
            "    list_for_each_entry(tfa98xx, &tfa98xx_device_list, list) {\n"
            "        if (gCurrentAddress == tfa98xx->i2c->addr) {\n"
            "            break;\n"
            "        }\n"
            "    }\n\n"
            '\tpr_info("tfa98xx->reg=0x%x\\n", tfa98xx->reg);\n\n'
            "\tdata[0] = tfa98xx->reg;\n"
            "\tif (copy_from_user(&data[1], user_buf, count)) {\n"
            '\t\tpr_err("copy to user space failed.\\n");\n'
            "\t}"
        )
        rww_new = (
            "\tstruct tfa98xx *pos, *tfa98xx = NULL;\n"
            "\tu8 *data;\n"
            "\tint ret;\n"
            "\tint retries = I2C_RETRIES;\n"
            '\tpr_info("entry    count=%d\\n", (int)count);\n\n'
            "\tif (!count || count > PAGE_SIZE)\n"
            "\t\treturn -EINVAL;\n"
            "\tlist_for_each_entry(pos, &tfa98xx_device_list, list) {\n"
            "\t\tif (gCurrentAddress == pos->i2c->addr) {\n"
            "\t\t\ttfa98xx = pos;\n"
            "\t\t\tbreak;\n"
            "\t\t}\n"
            "\t}\n"
            "\tif (!tfa98xx)\n"
            "\t\treturn -ENODEV;\n\n"
            "\tdata = kmalloc(count + 1, GFP_KERNEL);\n"
            "\tif (data == NULL) {\n"
            '\t\tpr_debug("can not allocate memory\\n");\n'
            "\t\treturn -ENOMEM;\n"
            "\t}\n\n"
            '\tpr_info("tfa98xx->reg=0x%x\\n", tfa98xx->reg);\n\n'
            "\tdata[0] = tfa98xx->reg;\n"
            "\tif (copy_from_user(&data[1], user_buf, count)) {\n"
            '\t\tpr_err("copy to user space failed.\\n");\n'
            "\t\tkfree(data);\n"
            "\t\treturn -EFAULT;\n"
            "\t}"
        )
        assert rww_old in txt, "Anchor tfa98xx_misc_device_rw_write not found in tfa98xx.c"
        return txt.replace(rww_old, rww_new, 1)

    tfa98xx_path = os.path.join(kroot, "techpack/audio/asoc/codecs/tfa9874/src/tfa98xx.c")
    if os.path.exists(tfa98xx_path):
        patch_file(tfa98xx_path, "tfa98xx.c misc device stack overflow & OOB cursor fix", _tfa98xx_misc)

    # 9. goodix_9916/goodix_ts_core.c (goodix_selftest_write stack overflow) &
    #    xiaomi/xiaomi_touch.c (xiaomi_touch_dev_ioctl copy_from_user, getModeAll check, SET_LONG_VALUE OOB)
    def _goodix_selftest(txt: str) -> str:
        marker = "/* COS17_GOODIX_SELFTEST_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tint retval = 0;\n"
            "\tchar tmp[6];\n\n"
            "\tif (copy_from_user(tmp, buf, count)) {\n"
            "\t\tretval = -EFAULT;\n"
            "\t\tgoto out;\n"
            "\t}"
        )
        new = (
            "\tint retval = 0;\n"
            f"\tchar tmp[16] = {{ 0 }}; {marker}\n\n"
            "\tif (!count || count >= sizeof(tmp))\n"
            "\t\treturn -EINVAL;\n"
            "\tif (copy_from_user(tmp, buf, count)) {\n"
            "\t\tretval = -EFAULT;\n"
            "\t\tgoto out;\n"
            "\t}\n"
            "\ttmp[count] = '\\0';"
        )
        assert old in txt, "Anchor goodix_selftest_write not found in goodix_ts_core.c"
        return txt.replace(old, new, 1)

    if os.path.exists(goodix_path):
        patch_file(goodix_path, "goodix_ts_core.c goodix_selftest_write stack overflow fix", _goodix_selftest)

    def _xiaomi_touch(txt: str) -> str:
        marker = "/* COS17_XIAOMI_TOUCH_IOCTL_FIX */"
        if marker in txt:
            return txt
        cfu_old = (
            "\tmutex_lock(&dev->mutex);\n"
            "\tret = copy_from_user(&buf, (int __user *)argp, sizeof(buf));"
        )
        cfu_new = (
            "\tmutex_lock(&dev->mutex);\n"
            f"\tif (copy_from_user(&buf, (int __user *)argp, sizeof(buf))) {{ {marker}\n"
            "\t\tmutex_unlock(&dev->mutex);\n"
            "\t\treturn -EFAULT;\n"
            "\t}\n"
            "\tret = 0;"
        )
        assert cfu_old in txt, "Anchor copy_from_user not found in xiaomi_touch.c"
        txt = txt.replace(cfu_old, cfu_new, 1)

        sw_old = (
            "\tcase GET_MODE_VALUE:\n"
            "\t\tif (touch_data->getModeValue)\n"
            "\t\t\tret = touch_data->getModeAll(buf[1], buf);\n"
            "\t\tbreak;\n"
            "\tcase SET_LONG_VALUE:\n"
            "\t\tif (touch_data->setModeLongValue && buf[2] <= MAX_BUF_SIZE)\n"
            "\t\t\tret = touch_data->setModeLongValue(buf[1], buf[2], &buf[3]);\n"
            "\t\tbreak;"
        )
        sw_new = (
            "\tcase GET_MODE_VALUE:\n"
            "\t\tif (touch_data->getModeAll)\n"
            "\t\t\tret = touch_data->getModeAll(buf[1], buf);\n"
            "\t\tbreak;\n"
            "\tcase SET_LONG_VALUE:\n"
            "\t\tif (buf[2] < 0 || buf[2] > MAX_BUF_SIZE - 4) {\n"
            "\t\t\tret = -EINVAL;\n"
            "\t\t\tbreak;\n"
            "\t\t}\n"
            "\t\tif (touch_data->setModeLongValue)\n"
            "\t\t\tret = touch_data->setModeLongValue(buf[1], buf[2], &buf[3]);\n"
            "\t\tbreak;"
        )
        assert sw_old in txt, "Anchor GET_MODE_VALUE/SET_LONG_VALUE not found in xiaomi_touch.c"
        txt = txt.replace(sw_old, sw_new, 1)

        thp_old = (
            "\t} else if (user_cmd == SET_LONG_VALUE) {\n"
            "\t\ttouch_data->thp_cmd_buf[0] = user_cmd;"
        )
        thp_new = (
            "\t} else if (user_cmd == SET_LONG_VALUE && ret >= 0 &&\n"
            "\t\t   buf[2] >= 0 && buf[2] <= MAX_BUF_SIZE - 4) {\n"
            "\t\ttouch_data->thp_cmd_buf[0] = user_cmd;"
        )
        assert thp_old in txt, "Anchor SET_LONG_VALUE thp_cmd_buf copy not found in xiaomi_touch.c"
        return txt.replace(thp_old, thp_new, 1)

    def _xiaomi_touch_harden(txt: str) -> str:
        marker = "/* COS17_XIAOMI_TOUCH_HARDEN_FIX */"
        if marker in txt:
            return txt

        mmap_old = (
            "\tif (!pdata) {\n"
            '\t\tpr_err("%s invalid memory\\n", __func__);\n'
            "\t\treturn -ENOMEM;\n"
            "\t}\n\n"
            "\t/*\n"
            "\ttx_num = pdata->touch_data->get_touch_tx_num();\n"
            "\trx_num = pdata->touch_data->get_touch_rx_num();\n"
            "\t*/\n\n"
            "\tpos = (unsigned long)pdata->phy_base + offset;"
        )
        mmap_new = (
            f"\tif (!pdata || !pdata->raw_data) {{ {marker}\n"
            '\t\tpr_err("%s invalid memory\\n", __func__);\n'
            "\t\treturn -ENOMEM;\n"
            "\t}\n\n"
            "\tif (!size || size > RAW_SIZE ||\n"
            "\t    vma->vm_pgoff > (RAW_SIZE >> PAGE_SHIFT) ||\n"
            "\t    offset > RAW_SIZE - size) {\n"
            '\t\tpr_err("%s invalid mmap range: off=%lu size=%lu\\n",\n'
            "\t\t       __func__, offset, size);\n"
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tpos = (unsigned long)pdata->phy_base + offset;"
        )
        assert mmap_old in txt, "Anchor xiaomi_touch_dev_mmap not found in xiaomi_touch.c"
        txt = txt.replace(mmap_old, mmap_new, 1)

        reg_old = (
            "\tif (!touch_pdata)\n"
            "\t\tret = -ENOMEM;\n\n"
            "\ttouch_data = touch_pdata->touch_data[touchId];"
        )
        reg_new = (
            "\tif (!touch_pdata || !data || touchId < 0 || touchId > 1)\n"
            "\t\treturn -EINVAL;\n\n"
            "\ttouch_data = touch_pdata->touch_data[touchId];\n"
            "\tif (!touch_data)\n"
            "\t\treturn -ENOMEM;"
        )
        assert reg_old in txt, "Anchor xiaomitouch_register_modedata not found in xiaomi_touch.c"
        txt = txt.replace(reg_old, reg_new, 1)

        prox_old = '\treturn snprintf(buf, PAGE_SIZE, "%d\\n", pdata->prox_changed);'
        prox_new = '\treturn snprintf(buf, PAGE_SIZE, "%d\\n", pdata->prox_value);'
        assert prox_old in txt, "Anchor prox_sensor_show not found in xiaomi_touch.c"
        txt = txt.replace(prox_old, prox_new, 1)

        copy_old = (
            "int copy_touch_rawdata(char *raw_base,  int len)\n"
            "{\n"
            "\tstruct xiaomi_touch *dev = NULL;\n\n"
            "\tif (!touch_pdata) {"
        )
        copy_new = (
            "int copy_touch_rawdata(char *raw_base,  int len)\n"
            "{\n"
            "\tstruct xiaomi_touch *dev = NULL;\n\n"
            "\tif (!raw_base || len <= 0 || len > RAW_SIZE)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tif (!touch_pdata) {"
        )
        assert copy_old in txt, "Anchor copy_touch_rawdata not found in xiaomi_touch.c"
        txt = txt.replace(copy_old, copy_new, 1)

        thp_show_old = (
            "static ssize_t thp_cmd_status_show(struct device *dev,\n"
            "struct device_attribute *attr, char *buf)\n"
            "{\n"
            "\tstruct xiaomi_touch_interface *touch_data = NULL;\n"
            "\tmutex_lock(&dev->mutex);\n\n"
            "\tif (!touch_pdata) {\n"
            "\t\tmutex_unlock(&dev->mutex);\n"
            "\t\treturn -ENOMEM;\n"
            "\t}\n"
            "\ttouch_data = touch_pdata->touch_data[0];\n"
            "\tmemcpy(buf, touch_data->thp_cmd_buf, touch_data->thp_cmd_size * sizeof(int));\n"
            "\tmutex_unlock(&dev->mutex);\n"
            "\treturn touch_data->thp_cmd_size * sizeof(int);\n"
            "}"
        )
        thp_show_new = (
            "static ssize_t thp_cmd_status_show(struct device *dev,\n"
            "struct device_attribute *attr, char *buf)\n"
            "{\n"
            "\tstruct xiaomi_touch_interface *touch_data = NULL;\n"
            "\tint sz;\n"
            "\tsize_t bytes;\n\n"
            "\tmutex_lock(&dev->mutex);\n\n"
            "\tif (!touch_pdata || !touch_pdata->touch_data[0]) {\n"
            "\t\tmutex_unlock(&dev->mutex);\n"
            "\t\treturn -ENOMEM;\n"
            "\t}\n"
            "\ttouch_data = touch_pdata->touch_data[0];\n"
            "\tsz = clamp(touch_data->thp_cmd_size, 0, MAX_BUF_SIZE);\n"
            "\tbytes = min_t(size_t, (size_t)sz * sizeof(int), PAGE_SIZE);\n"
            "\tmemcpy(buf, touch_data->thp_cmd_buf, bytes);\n"
            "\tmutex_unlock(&dev->mutex);\n"
            "\treturn bytes;\n"
            "}"
        )
        assert thp_show_old in txt, "Anchor thp_cmd_status_show not found in xiaomi_touch.c"
        txt = txt.replace(thp_show_old, thp_show_new, 1)

        thp_store_old = (
            "static ssize_t thp_cmd_status_store(struct device *dev,\n"
            "struct device_attribute *attr, const char *buf, size_t count)\n"
            "{\n"
            "\tstruct xiaomi_touch_interface *touch_data = NULL;\n"
            "\tunsigned int input[MAX_BUF_SIZE];\n"
            "\tconst char *p = buf;\n"
            "\tbool new_data = false;\n"
            "\tint para_cnt = 0;\n"
            "\tint i = 0;\n\n"
            "\tif (!touch_pdata) {\n"
            "\t\treturn -ENOMEM;\n"
            "\t}\n"
            "\ttouch_data = touch_pdata->touch_data[0];\n\n"
            "\tmemset(input, 0x00, sizeof(int) * MAX_BUF_SIZE);\n\n"
            "\tfor (p = buf; *p != '\\0'; p++) {\n"
            "\t\tif (*p >= '0' && *p <= '9') {\n"
            "\t\t\tinput[i] = input[i] * 10 + (*p - '0');\n"
            "\t\t\tif (!new_data) {\n"
            "\t\t\t\tnew_data = true;\n"
            "\t\t\t\tpara_cnt++;\n"
            "\t\t\t}\n"
            "\t\t} else if (*p == ' ') {\n"
            "\t\t\tif (new_data) {\n"
            "\t\t\t\ti++;\n"
            "\t\t\t\tnew_data = false;\n"
            "\t\t\t}\n"
            "\t\t} else {\n"
            "\t\t\tbreak;\n"
            "\t\t}\n"
            "\t}\n\n"
            '\tpr_info("%s size:%d, cmd:%d, %d, %d, %d\\n", __func__, para_cnt, input[0], input[1], input[2], input[3]);\n'
            "\tmemcpy(touch_data->thp_cmd_buf, input, sizeof(int) * para_cnt);\n"
            "\ttouch_data->thp_cmd_size = para_cnt;\n"
            '\tsysfs_notify(&xiaomi_touch_device->dev->kobj, NULL, "touch_thp_cmd");\n\n'
            "\treturn count;\n"
            "}"
        )
        thp_store_new = (
            "static ssize_t thp_cmd_status_store(struct device *dev,\n"
            "struct device_attribute *attr, const char *buf, size_t count)\n"
            "{\n"
            "\tstruct xiaomi_touch_interface *touch_data = NULL;\n"
            "\tunsigned int input[MAX_BUF_SIZE];\n"
            "\tconst char *p = buf;\n"
            "\tbool new_data = false;\n"
            "\tint para_cnt = 0;\n"
            "\tint i = 0;\n\n"
            "\tif (!touch_pdata || !touch_pdata->touch_data[0] ||\n"
            "\t    !xiaomi_touch_device || !xiaomi_touch_device->dev) {\n"
            "\t\treturn -ENODEV;\n"
            "\t}\n"
            "\ttouch_data = touch_pdata->touch_data[0];\n\n"
            "\tmemset(input, 0x00, sizeof(input));\n\n"
            "\tfor (p = buf; (size_t)(p - buf) < count && *p != '\\0'; p++) {\n"
            "\t\tif (*p >= '0' && *p <= '9') {\n"
            "\t\t\tif (i >= MAX_BUF_SIZE)\n"
            "\t\t\t\tbreak;\n"
            "\t\t\tinput[i] = input[i] * 10 + (*p - '0');\n"
            "\t\t\tif (!new_data) {\n"
            "\t\t\t\tnew_data = true;\n"
            "\t\t\t\tpara_cnt++;\n"
            "\t\t\t}\n"
            "\t\t} else if (*p == ' ') {\n"
            "\t\t\tif (new_data) {\n"
            "\t\t\t\ti++;\n"
            "\t\t\t\tnew_data = false;\n"
            "\t\t\t}\n"
            "\t\t} else {\n"
            "\t\t\tbreak;\n"
            "\t\t}\n"
            "\t}\n\n"
            "\tif (para_cnt > MAX_BUF_SIZE)\n"
            "\t\tpara_cnt = MAX_BUF_SIZE;\n"
            '\tpr_info("%s size:%d, cmd:%d, %d, %d, %d\\n", __func__, para_cnt, input[0], input[1], input[2], input[3]);\n'
            "\tmutex_lock(&dev->mutex);\n"
            "\tmemcpy(touch_data->thp_cmd_buf, input, sizeof(int) * para_cnt);\n"
            "\ttouch_data->thp_cmd_size = para_cnt;\n"
            "\tmutex_unlock(&dev->mutex);\n"
            '\tsysfs_notify(&xiaomi_touch_device->dev->kobj, NULL, "touch_thp_cmd");\n\n'
            "\treturn count;\n"
            "}"
        )
        assert thp_store_old in txt, "Anchor thp_cmd_status_store not found in xiaomi_touch.c"
        txt = txt.replace(thp_store_old, thp_store_new, 1)

        sscanf_old = 'if (sscanf(buf, "%d", &input) < 0)'
        assert txt.count(sscanf_old) == 12, f"Expected 12 sscanf(<0) in xiaomi_touch.c, got {txt.count(sscanf_old)}"
        txt = txt.replace(sscanf_old, 'if (sscanf(buf, "%d", &input) != 1)')

        collect_old = "if (!touch_pdata || !touch_pdata->last_touch_events || slot >= MAX_TOUCH_ID || event_state[slot] == state)"
        collect_new = "if (!touch_pdata || !touch_pdata->last_touch_events || slot < 0 || slot >= MAX_TOUCH_ID || event_state[slot] == state)"
        assert collect_old in txt, "Anchor last_touch_events_collect not found in xiaomi_touch.c"
        txt = txt.replace(collect_old, collect_new, 1)

        probe_old = (
            "\tif (!xiaomi_touch_dev.class) {\n"
            '\t\tpr_err("%s create device class err\\n", __func__);\n'
            "\t\tgoto class_create_err;\n"
            "\t}\n\n"
            "\txiaomi_touch_dev.dev = device_create(xiaomi_touch_dev.class, NULL, 'T', NULL, \"touch_dev\");\n"
            "\tif (!xiaomi_touch_dev.dev) {\n"
            '\t\tpr_err("%s create device dev err\\n", __func__);\n'
            "\t\tgoto device_create_err;\n"
            "\t}"
        )
        probe_new = (
            "\tif (IS_ERR_OR_NULL(xiaomi_touch_dev.class)) {\n"
            '\t\tpr_err("%s create device class err\\n", __func__);\n'
            "\t\tret = xiaomi_touch_dev.class ? PTR_ERR(xiaomi_touch_dev.class) : -ENOMEM;\n"
            "\t\txiaomi_touch_dev.class = NULL;\n"
            "\t\tgoto class_create_err;\n"
            "\t}\n\n"
            "\txiaomi_touch_dev.dev = device_create(xiaomi_touch_dev.class, NULL, 'T', NULL, \"touch_dev\");\n"
            "\tif (IS_ERR_OR_NULL(xiaomi_touch_dev.dev)) {\n"
            '\t\tpr_err("%s create device dev err\\n", __func__);\n'
            "\t\tret = xiaomi_touch_dev.dev ? PTR_ERR(xiaomi_touch_dev.dev) : -ENOMEM;\n"
            "\t\txiaomi_touch_dev.dev = NULL;\n"
            "\t\tgoto device_create_err;\n"
            "\t}"
        )
        assert probe_old in txt, "Anchor class_create/device_create error check not found in xiaomi_touch.c"
        return txt.replace(probe_old, probe_new, 1)

    xiaomi_touch_path = os.path.join(kroot, "drivers/input/touchscreen/xiaomi/xiaomi_touch.c")
    if os.path.exists(xiaomi_touch_path):
        patch_file(xiaomi_touch_path, "xiaomi_touch.c ioctl bounds & NULL-check fix", _xiaomi_touch)
        patch_file(xiaomi_touch_path, "xiaomi_touch.c mmap, thp_cmd, sysfs & probe harden fix", _xiaomi_touch_harden)

    # 10. drivers/media/rc/ir-spi-xiaomi.c: fix krealloc UAF, ioctl/write mutex races, and 150KB DMA leak
    def _ir_spi_xiaomi(txt: str) -> str:
        marker = "/* COS17_IR_SPI_XIAOMI_FIX */"
        if marker in txt:
            return txt

        def_old = "#define IR_SPI_DATA_BUFFER\t\t    150000"
        def_new = (
            "#define IR_SPI_DATA_BUFFER\t\t    150000\n"
            f"#define IR_SPI_MAX_ALLOC\t\t    (256 * 1024) {marker}"
        )
        assert def_old in txt, "Anchor IR_SPI_DATA_BUFFER not found in ir-spi-xiaomi.c"
        txt = txt.replace(def_old, def_new, 1)

        rw_old = (
            "static ssize_t ir_spi_chardev_write(struct file *file,\n"
            "\t\t\t\t\tconst char __user *buffer,\n"
            "\t\t\t\t\tsize_t length, loff_t *offset)\n"
            "{\n"
            "\tstruct ir_spi_data *idata = file->private_data;\n"
            "\tbool please_free = false;\n"
            "\tint ret = 0;\n\n"
            "\tif (idata->xfer.len && (idata->xfer.len != length))\n"
            "\t\treturn -EINVAL;\n\n"
            "\tmutex_lock(&idata->mutex);\n\n"
            "\tif (!idata->xfer.len) {\n"
            "\t\tidata->buffer = kmalloc(length, GFP_DMA);\n\n"
            "\t\tif (!idata->buffer) {\n"
            "\t\t\tret = -ENOMEM;\n"
            "\t\t\tgoto out_unlock;\n"
            "\t\t}\n\n"
            "\t\tidata->xfer.len = length;\n"
            "\t\tplease_free = true;\n"
            "\t}\n\n"
            "\tif (copy_from_user(idata->buffer, buffer, length)) {\n"
            "\t\tret = -EFAULT;\n"
            "\t\tgoto out_free;\n"
            "\t}\n"
            "\tidata->xfer.tx_buf = idata->buffer;\n"
            '\tdev_warn(&idata->spi->dev, "xfer.len%d buffer_size %d\\n",(int)idata->xfer.len,idata->buffer_size);\n'
            "\tret = spi_sync_transfer(idata->spi, &idata->xfer, 1);\n"
            "\tif (ret)\n"
            '\t\tdev_err(&idata->spi->dev, "unable to deliver the signal\\n");\n'
            "out_free:\n"
            "\tif (please_free) {\n"
            "\t\tkfree(idata->buffer);\n"
            "\t\tidata->xfer.len = 0;\n"
            "\t\tidata->buffer = NULL;\n"
            "\t}\n\n"
            "out_unlock:\n"
            "\tmutex_unlock(&idata->mutex);\n\n"
            "\treturn ret ? ret : length;\n"
            "}\n\n"
            "static int ir_spi_chardev_open(struct inode *inode, struct file *file)\n"
            "{\n"
            "\tstruct ir_spi_data *idata;\n"
            "\tidata = ir_spi_data_g;\n\n"
            "\tif (unlikely(idata->nusers >= SHRT_MAX)) {\n"
            '\t\tdev_err(&idata->spi->dev, "device busy\\n");\n'
            "\t\treturn -EBUSY;\n"
            "\t}\n\n"
            "\tfile->private_data = idata;\n\n"
            "\tmutex_lock(&idata->mutex);\n"
            "\tidata->nusers++;\n"
            "\tmutex_unlock(&idata->mutex);\n\n"
            "\treturn 0;\n"
            "}\n\n"
            "static int ir_spi_chardev_close(struct inode *inode, struct file *file)\n"
            "{\n"
            "\tstruct ir_spi_data *idata;\n"
            "\tidata = ir_spi_data_g;\n\n"
            "\tmutex_lock(&idata->mutex);\n"
            "\tidata->nusers--;\n"
        )
        rw_new = (
            "static ssize_t ir_spi_chardev_write(struct file *file,\n"
            "\t\t\t\t\tconst char __user *buffer,\n"
            "\t\t\t\t\tsize_t length, loff_t *offset)\n"
            "{\n"
            "\tstruct ir_spi_data *idata = file->private_data;\n"
            "\tu8 *tmp_buf = NULL, *tx_buf;\n"
            "\tint ret = 0;\n\n"
            "\tif (!idata)\n"
            "\t\treturn -ENODEV;\n"
            "\tif (!length || length > IR_SPI_MAX_ALLOC)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tmutex_lock(&idata->mutex);\n\n"
            "\tif (idata->xfer.len) {\n"
            "\t\tif (idata->xfer.len != length || !idata->buffer ||\n"
            "\t\t    length > (size_t)idata->buffer_size) {\n"
            "\t\t\tret = -EINVAL;\n"
            "\t\t\tgoto out_unlock;\n"
            "\t\t}\n"
            "\t\ttx_buf = idata->buffer;\n"
            "\t} else {\n"
            "\t\ttmp_buf = kmalloc(length, GFP_KERNEL | GFP_DMA);\n"
            "\t\tif (!tmp_buf) {\n"
            "\t\t\tret = -ENOMEM;\n"
            "\t\t\tgoto out_unlock;\n"
            "\t\t}\n"
            "\t\tidata->xfer.len = length;\n"
            "\t\ttx_buf = tmp_buf;\n"
            "\t}\n\n"
            "\tif (copy_from_user(tx_buf, buffer, length)) {\n"
            "\t\tret = -EFAULT;\n"
            "\t\tgoto out_free;\n"
            "\t}\n"
            "\tidata->xfer.tx_buf = tx_buf;\n"
            '\tdev_warn(&idata->spi->dev, "xfer.len%d buffer_size %d\\n",(int)idata->xfer.len,idata->buffer_size);\n'
            "\tret = spi_sync_transfer(idata->spi, &idata->xfer, 1);\n"
            "\tif (ret)\n"
            '\t\tdev_err(&idata->spi->dev, "unable to deliver the signal\\n");\n'
            "out_free:\n"
            "\tif (tmp_buf) {\n"
            "\t\tkfree(tmp_buf);\n"
            "\t\tidata->xfer.len = 0;\n"
            "\t\tidata->xfer.tx_buf = NULL;\n"
            "\t}\n\n"
            "out_unlock:\n"
            "\tmutex_unlock(&idata->mutex);\n\n"
            "\treturn ret ? (ssize_t)ret : (ssize_t)length;\n"
            "}\n\n"
            "static int ir_spi_chardev_open(struct inode *inode, struct file *file)\n"
            "{\n"
            "\tstruct ir_spi_data *idata = ir_spi_data_g;\n\n"
            "\tif (!idata)\n"
            "\t\treturn -ENODEV;\n\n"
            "\tmutex_lock(&idata->mutex);\n"
            "\tif (unlikely(idata->nusers >= SHRT_MAX)) {\n"
            '\t\tdev_err(&idata->spi->dev, "device busy\\n");\n'
            "\t\tmutex_unlock(&idata->mutex);\n"
            "\t\treturn -EBUSY;\n"
            "\t}\n\n"
            "\tfile->private_data = idata;\n"
            "\tidata->nusers++;\n"
            "\tmutex_unlock(&idata->mutex);\n\n"
            "\treturn 0;\n"
            "}\n\n"
            "static int ir_spi_chardev_close(struct inode *inode, struct file *file)\n"
            "{\n"
            "\tstruct ir_spi_data *idata = ir_spi_data_g;\n\n"
            "\tif (!idata)\n"
            "\t\treturn 0;\n\n"
            "\tmutex_lock(&idata->mutex);\n"
            "\tif (idata->nusers > 0)\n"
            "\t\tidata->nusers--;\n"
        )
        assert rw_old in txt, "Anchor ir_spi_chardev_write/open/close not found in ir-spi-xiaomi.c"
        txt = txt.replace(rw_old, rw_new, 1)

        ioctl_old = (
            "\t\tcase LIRC_SET_SEND_MODE: {\n"
            "\t\t\tvoid *new;\n\n"
            "\t\t\tret = get_user(p, (__u32 __user *) arg);\n"
            "\t\t\tif (ret)\n"
            "\t\t\t\treturn ret;\n\n"
            "\t\t\t/*\n"
            "\t\t\t * the user is trying to set the same\n"
            "\t\t\t * length of the current value\n"
            "\t\t\t */\n"
            "\t\t\tif (idata->xfer.len == p)\n"
            "\t\t\t\treturn 0;\n\n"
            "\t\t\t/*\n"
            "\t\t\t * multiple users should use the driver with the\n"
            "\t\t\t * length, otherwise return EPERM same data\n"
            "\t\t\t */\n"
            "\t\t\tif (idata->nusers > 1)\n"
            "\t\t\t\treturn -EPERM;\n\n"
            "\t\t\t/*\n"
            "\t\t\t * if the buffer is already allocated, reallocate it with the\n"
            "\t\t\t * desired value. If the desired value is 0, then the buffer is\n"
            "\t\t\t * freed from krealloc()\n"
            "\t\t\t */\n"
            "\t\t\tif (idata->xfer.len){\n"
            "\t\t\t\tnew = krealloc(idata->buffer, p, GFP_DMA);\n"
            "\t\t\t\t}\n"
            "\t\t\telse{\n"
            "\t\t\t\tif ((p>idata->buffer_size) || (idata->buffer == NULL)){\n"
            '\t\t\t\t\tprintk ("IR new malloc %d",(int)idata->xfer.len);\n'
            "\t\t\t\t\tif (idata->buffer != NULL)\n"
            "\t\t\t\t\t{\n"
            "\t\t\t\t\t\tkfree (idata->buffer);\n"
            "\t\t\t\t\t\tidata->buffer = NULL;\n"
            "\t\t\t\t\t}\n"
            "\t\t\t\t\tnew = kmalloc(p, GFP_DMA);\n"
            "\t\t\t\t\tif (!new)\n"
            "\t\t\t\t\t\treturn -ENOMEM;\n"
            "\t\t\t\t\tidata->buffer = new;\n"
            "\t\t\t\t\tidata->buffer_size = p;\n"
            "\t\t\t\t}\n"
            "\t\t\t}\n\n"
            "\t\t\tmutex_lock(&idata->mutex);\n"
            "\t\t\tidata->xfer.len = p;\n"
            "\t\t\tmutex_unlock(&idata->mutex);\n\n"
            "\t\t\treturn 0;\n"
            "\t\t}"
        )
        ioctl_new = (
            "\t\tcase LIRC_SET_SEND_MODE: {\n"
            "\t\t\tvoid *new;\n\n"
            "\t\t\tif (!idata)\n"
            "\t\t\t\treturn -ENODEV;\n\n"
            "\t\t\tret = get_user(p, (__u32 __user *) arg);\n"
            "\t\t\tif (ret)\n"
            "\t\t\t\treturn ret;\n\n"
            "\t\t\tif (p > IR_SPI_MAX_ALLOC)\n"
            "\t\t\t\treturn -EINVAL;\n\n"
            "\t\t\tmutex_lock(&idata->mutex);\n"
            "\t\t\tif (idata->xfer.len == p) {\n"
            "\t\t\t\tmutex_unlock(&idata->mutex);\n"
            "\t\t\t\treturn 0;\n"
            "\t\t\t}\n\n"
            "\t\t\tif (idata->nusers > 1) {\n"
            "\t\t\t\tmutex_unlock(&idata->mutex);\n"
            "\t\t\t\treturn -EPERM;\n"
            "\t\t\t}\n\n"
            "\t\t\tif (p == 0) {\n"
            "\t\t\t\tidata->xfer.len = 0;\n"
            "\t\t\t\tmutex_unlock(&idata->mutex);\n"
            "\t\t\t\treturn 0;\n"
            "\t\t\t}\n\n"
            "\t\t\tif ((int)p > idata->buffer_size || idata->buffer == NULL) {\n"
            "\t\t\t\tnew = kmalloc(p, GFP_KERNEL | GFP_DMA);\n"
            "\t\t\t\tif (!new) {\n"
            "\t\t\t\t\tmutex_unlock(&idata->mutex);\n"
            "\t\t\t\t\treturn -ENOMEM;\n"
            "\t\t\t\t}\n"
            "\t\t\t\tkfree(idata->buffer);\n"
            "\t\t\t\tidata->buffer = new;\n"
            "\t\t\t\tidata->buffer_size = (int)p;\n"
            "\t\t\t}\n\n"
            "\t\t\tidata->xfer.len = p;\n"
            "\t\t\tmutex_unlock(&idata->mutex);\n\n"
            "\t\t\treturn 0;\n"
            "\t\t}"
        )
        assert ioctl_old in txt, "Anchor LIRC_SET_SEND_MODE not found in ir-spi-xiaomi.c"
        txt = txt.replace(ioctl_old, ioctl_new, 1)

        probe_old = "\tbuffer = kmalloc(IR_SPI_DATA_BUFFER, GFP_DMA);"
        probe_new = "\tbuffer = kmalloc(IR_SPI_DATA_BUFFER, GFP_KERNEL | GFP_DMA);"
        assert probe_old in txt, "Anchor xm_ir_spi_probe kmalloc not found in ir-spi-xiaomi.c"
        return txt.replace(probe_old, probe_new, 1)

    ir_spi_path = os.path.join(kroot, "drivers/media/rc/ir-spi-xiaomi.c")
    if os.path.exists(ir_spi_path):
        patch_file(ir_spi_path, "ir-spi-xiaomi.c krealloc UAF, mutex & DMA leak fix", _ir_spi_xiaomi)

    # 11. techpack/display/msm/mi_disp/mi_disp_file.c & mi_dsi_panel.c:
    #     fix NONBLOCK set_feature UAF, rx/tx length bounds / overflow,
    #     get_panel_info/get_wp_info negative return comparison, and panel NULL lock
    def _midisp_file(txt: str) -> str:
        marker = "/* COS17_MIDISP_FILE_FIX */"
        if marker in txt:
            return txt

        sf_old = (
            "\tmi_dsi_display_set_disp_param(dd_ptr->display, ctl);\n\n"
            "\tkfree(cur_work);\n"
            "}"
        )
        sf_new = (
            f"\tmi_dsi_display_set_disp_param(dd_ptr->display, ctl); {marker}\n\n"
            "\tkfree(ctl->rx_ptr);\n"
            "\tkfree(ctl->tx_ptr);\n"
            "\tkfree(cur_work);\n"
            "}"
        )
        assert sf_old in txt, "Anchor mi_disp_set_feature_work_handler not found in mi_disp_file.c"
        txt = txt.replace(sf_old, sf_new, 1)

        nb_old = (
            "\t\t\tctl.feature_id = req->feature_id;\n"
            "\t\t\tctl.feature_val = req->feature_val;\n"
            "\t\t\tif (req->tx_len) {\n"
            "\t\t\t\tctl.tx_len = req->tx_len;\n"
            "\t\t\t\tctl.tx_ptr = kzalloc(ctl.tx_len, GFP_KERNEL);\n"
            "\t\t\t\tif (!ctl.tx_ptr) {\n"
            "\t\t\t\t\tret = -ENOMEM;\n"
            "\t\t\t\t\tgoto exit;\n"
            "\t\t\t\t}\n"
            "\t\t\t\tif (copy_from_user(ctl.tx_ptr, (void __user *)req->tx_ptr, ctl.tx_len) != 0) {\n"
            "\t\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\t\tgoto err_free_tx;\n"
            "\t\t\t\t}\n"
            "\t\t\t}\n"
            "\t\t\tif (req->rx_len) {\n"
            "\t\t\t\tctl.rx_len = req->rx_len;\n"
            "\t\t\t\tctl.rx_ptr = kzalloc(ctl.rx_len, GFP_KERNEL);\n"
            "\t\t\t\tif (!ctl.rx_ptr) {\n"
            "\t\t\t\t\tret = -ENOMEM;\n"
            "\t\t\t\t\tgoto err_free_tx;\n"
            "\t\t\t\t}\n"
            "\t\t\t}\n\n"
            "\t\t\tif (req->base.flag == MI_DISP_FLAG_NONBLOCK) {\n"
            "\t\t\t\tret = mi_disp_set_feature_queue_work(dd_ptr, &ctl, sizeof(ctl));\n"
            "\t\t\t} else {\n"
            "\t\t\t\tret = mi_dsi_display_set_disp_param(dd_ptr->display, &ctl);\n"
            "\t\t\t}\n\n"
            "\t\t\tif (req->rx_len && !ret) {"
        )
        nb_new = (
            "\t\t\tctl.feature_id = req->feature_id;\n"
            "\t\t\tctl.feature_val = req->feature_val;\n"
            "\t\t\tif (req->tx_len > (64 * 1024) || req->rx_len > (64 * 1024)) {\n"
            "\t\t\t\tret = -EINVAL;\n"
            "\t\t\t\tgoto exit;\n"
            "\t\t\t}\n"
            "\t\t\tif (req->tx_len) {\n"
            "\t\t\t\tctl.tx_len = req->tx_len;\n"
            "\t\t\t\tctl.tx_ptr = kzalloc(ctl.tx_len, GFP_KERNEL);\n"
            "\t\t\t\tif (!ctl.tx_ptr) {\n"
            "\t\t\t\t\tret = -ENOMEM;\n"
            "\t\t\t\t\tgoto exit;\n"
            "\t\t\t\t}\n"
            "\t\t\t\tif (copy_from_user(ctl.tx_ptr, (void __user *)req->tx_ptr, ctl.tx_len) != 0) {\n"
            "\t\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\t\tgoto err_free_tx;\n"
            "\t\t\t\t}\n"
            "\t\t\t}\n"
            "\t\t\tif (req->rx_len) {\n"
            "\t\t\t\tctl.rx_len = req->rx_len;\n"
            "\t\t\t\tctl.rx_ptr = kzalloc(ctl.rx_len, GFP_KERNEL);\n"
            "\t\t\t\tif (!ctl.rx_ptr) {\n"
            "\t\t\t\t\tret = -ENOMEM;\n"
            "\t\t\t\t\tgoto err_free_tx;\n"
            "\t\t\t\t}\n"
            "\t\t\t}\n\n"
            "\t\t\tif (req->base.flag == MI_DISP_FLAG_NONBLOCK) {\n"
            "\t\t\t\tret = mi_disp_set_feature_queue_work(dd_ptr, &ctl, sizeof(ctl));\n"
            "\t\t\t\tif (!ret) {\n"
            "\t\t\t\t\tctl.tx_ptr = NULL;\n"
            "\t\t\t\t\tctl.rx_ptr = NULL;\n"
            "\t\t\t\t}\n"
            "\t\t\t} else {\n"
            "\t\t\t\tret = mi_dsi_display_set_disp_param(dd_ptr->display, &ctl);\n"
            "\t\t\t}\n\n"
            "\t\t\tif (req->rx_len && !ret && ctl.rx_ptr) {"
        )
        assert nb_old in txt, "Anchor mi_disp_ioctl_set_feature not found in mi_disp_file.c"
        txt = txt.replace(nb_old, nb_new, 1)

        panel_old = (
            "\t\t\tlen = mi_dsi_display_read_panel_info(dd_ptr->display,\n"
            "\t\t\t\t\tpanel_name, sizeof(panel_name));\n"
            "\t\t\tif (len > req->info_len)\n"
            "\t\t\t\tlen = req->info_len;\n"
            "\t\t\treq->info_len = strlen(panel_name);\n"
            "\t\t\tif (len && buf) {\n"
            "\t\t\t\tif (copy_to_user(buf, panel_name, len)) {\n"
            "\t\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\t}\n"
            "\t\t\t}"
        )
        panel_new = (
            "\t\t\tlen = mi_dsi_display_read_panel_info(dd_ptr->display,\n"
            "\t\t\t\t\tpanel_name, sizeof(panel_name));\n"
            "\t\t\tif (len < 0) {\n"
            "\t\t\t\tret = len;\n"
            "\t\t\t} else {\n"
            "\t\t\t\tif ((u32)len > req->info_len)\n"
            "\t\t\t\t\tlen = req->info_len;\n"
            "\t\t\t\treq->info_len = strlen(panel_name);\n"
            "\t\t\t\tif (len && buf) {\n"
            "\t\t\t\t\tif (copy_to_user(buf, panel_name, len))\n"
            "\t\t\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\t}\n"
            "\t\t\t}"
        )
        assert panel_old in txt, "Anchor mi_disp_ioctl_get_panel_info not found in mi_disp_file.c"
        txt = txt.replace(panel_old, panel_new, 1)

        wp_old = (
            "\t\t\tlen = mi_dsi_display_read_wp_info(dd_ptr->display,\n"
            "\t\t\t\t\twp_info, sizeof(wp_info));\n"
            "\t\t\tif (len > req->info_len)\n"
            "\t\t\t\tlen = req->info_len;\n"
            "\t\t\treq->info_len = strlen(wp_info);\n"
            "\t\t\tif (len && buf) {\n"
            "\t\t\t\tif (copy_to_user(buf, wp_info, len)) {\n"
            "\t\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\t}\n"
            "\t\t\t}"
        )
        wp_new = (
            "\t\t\tlen = mi_dsi_display_read_wp_info(dd_ptr->display,\n"
            "\t\t\t\t\twp_info, sizeof(wp_info));\n"
            "\t\t\tif (len < 0) {\n"
            "\t\t\t\tret = len;\n"
            "\t\t\t} else {\n"
            "\t\t\t\tif ((u32)len > req->info_len)\n"
            "\t\t\t\t\tlen = req->info_len;\n"
            "\t\t\t\treq->info_len = strlen(wp_info);\n"
            "\t\t\t\tif (len && buf) {\n"
            "\t\t\t\t\tif (copy_to_user(buf, wp_info, len))\n"
            "\t\t\t\t\t\tret = -EFAULT;\n"
            "\t\t\t\t}\n"
            "\t\t\t}"
        )
        assert wp_old in txt, "Anchor mi_disp_ioctl_get_wp_info not found in mi_disp_file.c"
        txt = txt.replace(wp_old, wp_new, 1)

        wdsi_old = "\t\t\tif (!req->tx_len) {"
        wdsi_new = "\t\t\tif (!req->tx_len || req->tx_len > (64 * 1024)) {"
        assert wdsi_old in txt, "Anchor mi_disp_ioctl_write_dsi_cmd not found in mi_disp_file.c"
        txt = txt.replace(wdsi_old, wdsi_new, 1)

        rdsi_old = "\t\t\tif (!req->tx_len || !req->rx_len) {"
        rdsi_new = "\t\t\tif (!req->tx_len || !req->rx_len || req->tx_len > (64 * 1024) || req->rx_len > (64 * 1024)) {"
        assert rdsi_old in txt, "Anchor mi_disp_ioctl_read_dsi_cmd not found in mi_disp_file.c"
        return txt.replace(rdsi_old, rdsi_new, 1)

    midisp_file_path = os.path.join(kroot, "techpack/display/msm/mi_disp/mi_disp_file.c")
    if os.path.exists(midisp_file_path):
        patch_file(midisp_file_path, "mi_disp_file.c nonblock UAF & bounds fix", _midisp_file)

    def _midsi_panel(txt: str) -> str:
        marker = "/* COS17_MIDSI_PANEL_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tmutex_lock(&panel->panel_lock);\n\n"
            "\tif (!panel || !panel->panel_initialized) {"
        )
        assert txt.count(old) == 2, f"Expected 2 panel NULL-before-lock anchors in mi_dsi_panel.c, got {txt.count(old)}"
        new = (
            f"\tif (!panel) {{ {marker}\n"
            '\t\tDISP_ERROR("invalid panel\\n");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tmutex_lock(&panel->panel_lock);\n\n"
            "\tif (!panel->panel_initialized) {"
        )
        return txt.replace(old, new)

    midsi_panel_path = os.path.join(kroot, "techpack/display/msm/mi_disp/mi_dsi_panel.c")
    if os.path.exists(midsi_panel_path):
        patch_file(midsi_panel_path, "mi_dsi_panel.c NULL check before mutex_lock fix", _midsi_panel)

    # 12. drivers/input/fingerprint/goodix_fod/netlink.c:
    #     fix 100B OOB read & skb leak in nl_data_ready(), pid <= 0 check, and slen bounds
    def _goodix_fod_netlink(txt: str) -> str:
        marker = "/* COS17_GOODIX_FOD_NETLINK_FIX */"
        if marker in txt:
            return txt

        send_old = (
            "\tif (!message || !nl_sk || !pid) {\n"
            "\t\treturn;\n"
            "\t}\n\n"
            "\tskb_1 = alloc_skb(len, GFP_KERNEL);\n\n"
            "\tif (!skb_1) {\n"
            '\t\tpr_err("alloc_skb error\\n");\n'
            "\t\treturn;\n"
            "\t}\n\n"
            "\tslen = strlen(message);\n"
            "\tnlh = nlmsg_put(skb_1, 0, 0, 0, MAX_MSGSIZE, 0);\n"
            "\tNETLINK_CB(skb_1).portid = 0;\n"
            "\tNETLINK_CB(skb_1).dst_group = 0;\n"
            "\tmessage[slen] = '\\0';\n"
            "\tmemcpy(NLMSG_DATA(nlh), message, slen + 1);"
        )
        send_new = (
            f"\tif (!message || !nl_sk || pid <= 0) {{ {marker}\n"
            "\t\treturn;\n"
            "\t}\n\n"
            "\tskb_1 = alloc_skb(len, GFP_KERNEL);\n\n"
            "\tif (!skb_1) {\n"
            '\t\tpr_err("alloc_skb error\\n");\n'
            "\t\treturn;\n"
            "\t}\n\n"
            "\tslen = strnlen(message, MAX_MSGSIZE - 1);\n"
            "\tnlh = nlmsg_put(skb_1, 0, 0, 0, MAX_MSGSIZE, 0);\n"
            "\tif (!nlh) {\n"
            "\t\tkfree_skb(skb_1);\n"
            "\t\treturn;\n"
            "\t}\n"
            "\tNETLINK_CB(skb_1).portid = 0;\n"
            "\tNETLINK_CB(skb_1).dst_group = 0;\n"
            "\tmemcpy(NLMSG_DATA(nlh), message, slen);\n"
            "\t((char *)NLMSG_DATA(nlh))[slen] = '\\0';"
        )
        assert send_old in txt, "Anchor sendnlmsg not found in goodix_fod/netlink.c"
        txt = txt.replace(send_old, send_new, 1)

        recv_old = (
            "void nl_data_ready(struct sk_buff *__skb)\n"
            "{\n"
            "\tstruct sk_buff *skb;\n"
            "\tstruct nlmsghdr *nlh;\n"
            "\tchar str[100];\n"
            "\tskb = skb_get(__skb);\n\n"
            "\tif (skb->len >= NLMSG_SPACE(0)) {\n"
            "\t\tnlh = nlmsg_hdr(skb);\n"
            "\t\tmemcpy(str, NLMSG_DATA(nlh), sizeof(str));\n"
            "\t\tpid = nlh->nlmsg_pid;\n"
            "\t\tkfree_skb(skb);\n"
            "\t}\n"
            "}"
        )
        recv_new = (
            "void nl_data_ready(struct sk_buff *__skb)\n"
            "{\n"
            "\tstruct sk_buff *skb;\n"
            "\tstruct nlmsghdr *nlh;\n\n"
            "\tskb = skb_get(__skb);\n\n"
            "\tif (skb->len >= NLMSG_SPACE(0)) {\n"
            "\t\tnlh = nlmsg_hdr(skb);\n"
            "\t\tpid = nlh->nlmsg_pid;\n"
            "\t}\n"
            "\tkfree_skb(skb);\n"
            "}"
        )
        assert recv_old in txt, "Anchor nl_data_ready not found in goodix_fod/netlink.c"
        return txt.replace(recv_old, recv_new, 1)

    gf_nl_path = os.path.join(kroot, "drivers/input/fingerprint/goodix_fod/netlink.c")
    if os.path.exists(gf_nl_path):
        patch_file(gf_nl_path, "goodix_fod/netlink.c OOB read, skb leak & pid guard fix", _goodix_fod_netlink)

    # 13. drivers/input/touchscreen/focaltech_3680/focaltech_ex_fun.c:
    #     fix fts_ta_buf UAF/leak, 0777 procfs perms, debug read/write bounds, and fw/lockdown read length clamp
    def _focaltech_ex_fun(txt: str) -> str:
        marker = "/* COS17_FOCALTECH_EX_FUN_FIX */"
        if marker in txt:
            return txt

        dw_old = (
            "static ssize_t fts_debug_write(\n"
            "    struct file *filp, const char __user *buff, size_t count, loff_t *ppos)\n"
            "{\n"
            "    u8 *writebuf = NULL;\n"
            "    u8 tmpbuf[PROC_BUF_SIZE] = { 0 };\n"
            "    int buflen = count;\n"
            "    int writelen = 0;\n"
            "    int ret = 0;\n"
            "    char tmp[PROC_BUF_SIZE];\n"
            "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp));\n"
            "    struct ftxxxx_proc *proc = &ts_data->proc;\n\n"
            "    if (buflen < 1) {\n"
            '        FTS_ERROR("apk proc count(%d) fail", buflen);\n'
            "        return -EINVAL;\n"
            "    }"
        )
        dw_new = (
            f"static ssize_t fts_debug_write( {marker}\n"
            "    struct file *filp, const char __user *buff, size_t count, loff_t *ppos)\n"
            "{\n"
            "    u8 *writebuf = NULL;\n"
            "    u8 tmpbuf[PROC_BUF_SIZE] = { 0 };\n"
            "    int buflen = 0;\n"
            "    int writelen = 0;\n"
            "    int ret = 0;\n"
            "    char tmp[PROC_BUF_SIZE];\n"
            "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp));\n"
            "    struct ftxxxx_proc *proc = &ts_data->proc;\n\n"
            "    if (!count || count > (64 * 1024)) {\n"
            '        FTS_ERROR("apk proc count(%zu) fail", count);\n'
            "        return -EINVAL;\n"
            "    }\n"
            "    buflen = (int)count;"
        )
        assert dw_old in txt, "Anchor fts_debug_write not found in focaltech_ex_fun.c"
        txt = txt.replace(dw_old, dw_new, 1)

        wreg_old = (
            "    case PROC_WRITE_REGISTER:\n"
            "        ret = fts_write_reg(writebuf[1], writebuf[2]);"
        )
        wreg_new = (
            "    case PROC_WRITE_REGISTER:\n"
            "        if (buflen < 3) {\n"
            "            ret = -EINVAL;\n"
            "            goto proc_write_err;\n"
            "        }\n"
            "        ret = fts_write_reg(writebuf[1], writebuf[2]);"
        )
        assert wreg_old in txt, "Anchor PROC_WRITE_REGISTER not found in focaltech_ex_fun.c"
        txt = txt.replace(wreg_old, wreg_new, 1)

        cfg_old = (
            "    case PROC_CONFIGURE:\n"
            "        ts_data->spi->mode = writebuf[1];\n"
            "        ts_data->spi->bits_per_word = writebuf[2];\n"
            "        ts_data->spi->max_speed_hz = *(u32 *)(writebuf + 4);"
        )
        cfg_new = (
            "    case PROC_CONFIGURE:\n"
            "        if (buflen < 8) {\n"
            "            ret = -EINVAL;\n"
            "            goto proc_write_err;\n"
            "        }\n"
            "        ts_data->spi->mode = writebuf[1];\n"
            "        ts_data->spi->bits_per_word = writebuf[2];\n"
            "        ts_data->spi->max_speed_hz = *(u32 *)(writebuf + 4);"
        )
        assert cfg_old in txt, "Anchor PROC_CONFIGURE not found in focaltech_ex_fun.c"
        txt = txt.replace(cfg_old, cfg_new, 1)

        dr_old = (
            "static ssize_t fts_debug_read(\n"
            "    struct file *filp, char __user *buff, size_t count, loff_t *ppos)\n"
            "{\n"
            "    int ret = 0;\n"
            "    int num_read_chars = 0;\n"
            "    int buflen = count;\n"
            "    u8 *readbuf = NULL;\n"
            "    u8 tmpbuf[PROC_BUF_SIZE] = { 0 };\n"
            "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp));\n"
            "    struct ftxxxx_proc *proc = &ts_data->proc;\n\n"
            "    if (buflen <= 0) {\n"
            '        FTS_ERROR("apk proc read count(%d) fail", buflen);\n'
            "        return -EINVAL;\n"
            "    }"
        )
        dr_new = (
            "static ssize_t fts_debug_read(\n"
            "    struct file *filp, char __user *buff, size_t count, loff_t *ppos)\n"
            "{\n"
            "    int ret = 0;\n"
            "    int num_read_chars = 0;\n"
            "    int buflen = 0;\n"
            "    u8 *readbuf = NULL;\n"
            "    u8 tmpbuf[PROC_BUF_SIZE] = { 0 };\n"
            "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp));\n"
            "    struct ftxxxx_proc *proc = &ts_data->proc;\n\n"
            "    if (!count || count > (64 * 1024)) {\n"
            '        FTS_ERROR("apk proc read count(%zu) fail", count);\n'
            "        return -EINVAL;\n"
            "    }\n"
            "    buflen = (int)count;"
        )
        assert dr_old in txt, "Anchor fts_debug_read not found in focaltech_ex_fun.c"
        txt = txt.replace(dr_old, dr_new, 1)

        dr_err_old = (
            "    ret = num_read_chars;\n"
            "proc_read_err:\n"
            "    if ((num_read_chars > 0) && copy_to_user(buff, readbuf, num_read_chars)) {"
        )
        dr_err_new = (
            "    ret = num_read_chars;\n"
            "proc_read_err:\n"
            "    if (ret > 0 && num_read_chars > 0 && copy_to_user(buff, readbuf, num_read_chars)) {"
        )
        assert dr_err_old in txt, "Anchor fts_debug_read proc_read_err not found in focaltech_ex_fun.c"
        txt = txt.replace(dr_err_old, dr_err_new, 1)

        ta_old = (
            "static int fts_ta_open(struct inode *inode, struct file *file)\n"
            "{\n"
            "    struct fts_ts_data *ts_data = PDE_DATA(inode);\n\n"
            "    if (ts_data->touch_analysis_support) {\n"
            '        FTS_INFO("fts_ta open");\n'
            "        ts_data->ta_buf = kzalloc(FTS_MAX_TOUCH_BUF, GFP_KERNEL);\n"
            "        if (!ts_data->ta_buf) {\n"
            '            FTS_ERROR("kzalloc for ta_buf fails");\n'
            "            return -ENOMEM;\n"
            "        }\n"
            "    }\n"
            "    return 0;\n"
            "}\n\n"
            "static int fts_ta_release(struct inode *inode, struct file *file)\n"
            "{\n"
            "    struct fts_ts_data *ts_data = PDE_DATA(inode);\n\n"
            "    if (ts_data->touch_analysis_support) {\n"
            '        FTS_INFO("fts_ta close");\n'
            "        ts_data->ta_flag = 0;\n"
            "        if (ts_data->ta_buf) {\n"
            "            kfree(ts_data->ta_buf);\n"
            "            ts_data->ta_buf = NULL;\n"
            "        }\n"
            "    }\n"
            "    return 0;\n"
            "}\n\n"
            "static ssize_t fts_ta_read(\n"
            "    struct file *filp, char __user *buff, size_t count, loff_t *ppos)\n"
            "{\n"
            "    int read_num = (int)count;\n"
            "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp));\n\n"
            "    if (!ts_data->touch_analysis_support || !ts_data->ta_buf) {\n"
            '        FTS_ERROR("touch_analysis is disabled, or ta_buf is NULL");\n'
            "        return -EINVAL;\n"
            "    }\n\n"
            "    if (!(filp->f_flags & O_NONBLOCK)) {\n"
            "        ts_data->ta_flag = 1;\n"
            "        wait_event_interruptible(ts_data->ts_waitqueue, !ts_data->ta_flag);\n"
            "    }\n\n"
            "    read_num = (ts_data->ta_size < read_num) ? ts_data->ta_size : read_num;\n"
            "    if ((read_num > 0) && (copy_to_user(buff, ts_data->ta_buf, read_num))) {\n"
            '        FTS_ERROR("copy to user error");\n'
            "        return -EFAULT;\n"
            "    }\n\n"
            "    return read_num;\n"
            "}"
        )
        ta_new = (
            "static DEFINE_MUTEX(fts_ta_lock);\n"
            "static unsigned int fts_ta_users;\n\n"
            "static int fts_ta_open(struct inode *inode, struct file *file)\n"
            "{\n"
            "    struct fts_ts_data *ts_data = PDE_DATA(inode);\n\n"
            "    mutex_lock(&fts_ta_lock);\n"
            "    if (ts_data->touch_analysis_support) {\n"
            "        if (fts_ta_users) {\n"
            "            mutex_unlock(&fts_ta_lock);\n"
            "            return -EBUSY;\n"
            "        }\n"
            '        FTS_INFO("fts_ta open");\n'
            "        if (!ts_data->ta_buf) {\n"
            "            ts_data->ta_buf = kzalloc(FTS_MAX_TOUCH_BUF, GFP_KERNEL);\n"
            "            if (!ts_data->ta_buf) {\n"
            '                FTS_ERROR("kzalloc for ta_buf fails");\n'
            "                mutex_unlock(&fts_ta_lock);\n"
            "                return -ENOMEM;\n"
            "            }\n"
            "        }\n"
            "        fts_ta_users = 1;\n"
            "    }\n"
            "    mutex_unlock(&fts_ta_lock);\n"
            "    return 0;\n"
            "}\n\n"
            "static int fts_ta_release(struct inode *inode, struct file *file)\n"
            "{\n"
            "    struct fts_ts_data *ts_data = PDE_DATA(inode);\n\n"
            "    mutex_lock(&fts_ta_lock);\n"
            "    if (ts_data->touch_analysis_support && fts_ta_users > 0) {\n"
            '        FTS_INFO("fts_ta close");\n'
            "        fts_ta_users--;\n"
            "        if (!fts_ta_users) {\n"
            "            ts_data->ta_flag = 0;\n"
            "            wake_up_interruptible(&ts_data->ts_waitqueue);\n"
            "            if (ts_data->irq > 0)\n"
            "                synchronize_irq(ts_data->irq);\n"
            "            if (ts_data->ta_buf) {\n"
            "                kfree(ts_data->ta_buf);\n"
            "                ts_data->ta_buf = NULL;\n"
            "            }\n"
            "        }\n"
            "    }\n"
            "    mutex_unlock(&fts_ta_lock);\n"
            "    return 0;\n"
            "}\n\n"
            "static ssize_t fts_ta_read(\n"
            "    struct file *filp, char __user *buff, size_t count, loff_t *ppos)\n"
            "{\n"
            "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp));\n"
            "    size_t avail, rlen;\n\n"
            "    mutex_lock(&fts_ta_lock);\n"
            "    if (!ts_data->touch_analysis_support || !ts_data->ta_buf) {\n"
            '        FTS_ERROR("touch_analysis is disabled, or ta_buf is NULL");\n'
            "        mutex_unlock(&fts_ta_lock);\n"
            "        return -EINVAL;\n"
            "    }\n"
            "    if (!(filp->f_flags & O_NONBLOCK)) {\n"
            "        ts_data->ta_flag = 1;\n"
            "        mutex_unlock(&fts_ta_lock);\n"
            "        if (wait_event_interruptible(ts_data->ts_waitqueue, !ts_data->ta_flag)) {\n"
            "            ts_data->ta_flag = 0;\n"
            "            return -ERESTARTSYS;\n"
            "        }\n"
            "        mutex_lock(&fts_ta_lock);\n"
            "        if (!ts_data->touch_analysis_support || !ts_data->ta_buf) {\n"
            "            mutex_unlock(&fts_ta_lock);\n"
            "            return -EINVAL;\n"
            "        }\n"
            "    }\n\n"
            "    avail = min_t(size_t, ts_data->ta_size, FTS_MAX_TOUCH_BUF);\n"
            "    rlen = min(count, avail);\n"
            "    if (rlen > 0 && copy_to_user(buff, ts_data->ta_buf, rlen)) {\n"
            '        FTS_ERROR("copy to user error");\n'
            "        mutex_unlock(&fts_ta_lock);\n"
            "        return -EFAULT;\n"
            "    }\n"
            "    mutex_unlock(&fts_ta_lock);\n\n"
            "    return (ssize_t)rlen;\n"
            "}"
        )
        assert ta_old in txt, "Anchor fts_ta_open/release/read not found in focaltech_ex_fun.c"
        txt = txt.replace(ta_old, ta_new, 1)

        perm_old1 = "proc->proc_entry = proc_create_data(PROC_NAME, 0777, NULL, &fts_proc_fops, ts_data);"
        perm_new1 = "proc->proc_entry = proc_create_data(PROC_NAME, 0600, NULL, &fts_proc_fops, ts_data);"
        perm_old2 = 'ts_data->proc_ta.proc_entry = proc_create_data("fts_ta", 0777, NULL,'
        perm_new2 = 'ts_data->proc_ta.proc_entry = proc_create_data("fts_ta", 0600, NULL,'
        assert perm_old1 in txt and perm_old2 in txt, "Anchor proc_create_data 0777 not found in focaltech_ex_fun.c"
        txt = txt.replace(perm_old1, perm_new1, 1).replace(perm_old2, perm_new2, 1)

        fw_old = (
            "    ret = copy_to_user(buf, tmp, cnt);\n"
            "    *pos += cnt;\n"
            "    if (ret != 0)\n"
            "        return 0;\n"
            "    else\n"
            "        return cnt;"
        )
        fw_new = "    return simple_read_from_buffer(buf, count, pos, tmp, cnt);"
        assert fw_old in txt, "Anchor fts_fw_version_read copy_to_user not found in focaltech_ex_fun.c"
        txt = txt.replace(fw_old, fw_new, 1)

        ld_old = (
            "static ssize_t fts_lockdown_info_read(struct file *filp,\n"
            "            char __user *buf, size_t count, loff_t *pos)\n"
            "{\n"
            "    int cnt = 0, ret = 0;\n"
            "    char tmp[PROC_BUF_SIZE];\n"
            "    struct fts_ts_data *ts_data = fts_data;\n\n"
            "    if (*pos != 0)\n"
            "        return 0;\n\n"
            "    cnt = snprintf(tmp, PROC_BUF_SIZE,\n"
            '            "0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x\\n",\n'
            "            ts_data->lockdown_info[0], ts_data->lockdown_info[1],\n"
            "            ts_data->lockdown_info[2], ts_data->lockdown_info[3],\n"
            "            ts_data->lockdown_info[4], ts_data->lockdown_info[5],\n"
            "            ts_data->lockdown_info[6], ts_data->lockdown_info[7]);\n"
            "    ret = copy_to_user(buf, tmp, cnt);\n"
            "    *pos += cnt;\n"
            "    if (ret != 0)\n"
            "        return 0;\n"
            "    else\n"
            "        return cnt;\n"
            "}"
        )
        ld_new = (
            "static ssize_t fts_lockdown_info_read(struct file *filp,\n"
            "            char __user *buf, size_t count, loff_t *pos)\n"
            "{\n"
            "    int cnt = 0;\n"
            "    char tmp[PROC_BUF_SIZE];\n"
            "    struct fts_ts_data *ts_data = fts_data;\n\n"
            "    cnt = snprintf(tmp, PROC_BUF_SIZE,\n"
            '            "0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x\\n",\n'
            "            ts_data->lockdown_info[0], ts_data->lockdown_info[1],\n"
            "            ts_data->lockdown_info[2], ts_data->lockdown_info[3],\n"
            "            ts_data->lockdown_info[4], ts_data->lockdown_info[5],\n"
            "            ts_data->lockdown_info[6], ts_data->lockdown_info[7]);\n"
            "    return simple_read_from_buffer(buf, count, pos, tmp, cnt);\n"
            "}"
        )
        assert ld_old in txt, "Anchor fts_lockdown_info_read not found in focaltech_ex_fun.c"
        return txt.replace(ld_old, ld_new, 1)

    ft_ex_path = os.path.join(kroot, "drivers/input/touchscreen/focaltech_3680/focaltech_ex_fun.c")
    if os.path.exists(ft_ex_path):
        patch_file(ft_ex_path, "focaltech_ex_fun.c ta_buf UAF, procfs 0600 & bounds fix", _focaltech_ex_fun)

    # 14. drivers/input/misc/aw8622x_haptic/aw8624.c:
    #     fix ZERO_SIZE_PTR crash on len == 0, unbounded kzalloc, and copy_from_user leak
    def _aw8624_chardev(txt: str) -> str:
        marker = "/* COS17_AW8624_CHARDEV_FIX */"
        if marker in txt:
            return txt

        rd_old = (
            "static ssize_t aw8624_file_read(struct file *filp, char *buff, size_t len,\n"
            "\t\t\t\tloff_t *offset)\n"
            "{\n"
            "\tstruct aw8624 *aw8624 = (struct aw8624 *)filp->private_data;\n"
            "\tint ret = 0;\n"
            "\tint i = 0;\n"
            "\tunsigned char reg_val = 0;\n"
            "\tunsigned char *pbuff = NULL;\n"
            '\tpr_info("%s: enter\\n", __func__);\n'
            "\tmutex_lock(&aw8624->lock);\n\n"
            '\tdev_info(aw8624->dev, "%s: len=%zu\\n", __func__, len);\n\n'
            "\tswitch (aw8624->fileops.cmd) {\n"
            "\tcase AW8624_HAPTIC_CMD_READ_REG:\n"
            "\t\tpbuff = (unsigned char *)kzalloc(len, GFP_KERNEL);\n"
            "\t\tif (pbuff != NULL) {\n"
            "\t\t\tfor (i = 0; i < len; i++) {\n"
            "\t\t\t\taw8624_i2c_read(aw8624, aw8624->fileops.reg + i,\n"
            "\t\t\t\t\t\t&reg_val);\n"
            "\t\t\t\tpbuff[i] = reg_val;\n"
            "\t\t\t}\n"
            "\t\t\tfor (i = 0; i < len; i++) {\n"
            '\t\t\t\tdev_info(aw8624->dev, "%s: pbuff[%d]=0x%02x\\n",\n'
            "\t\t\t\t\t __func__, i, pbuff[i]);\n"
            "\t\t\t}\n"
            "\t\t\tret = copy_to_user(buff, pbuff, len);\n"
            "\t\t\tif (ret) {\n"
            '\t\t\t\tdev_err(aw8624->dev, "%s: copy to user fail\\n",\n'
            "\t\t\t\t\t__func__);\n"
            "\t\t\t}\n"
            "\t\t\tkfree(pbuff);\n"
            "\t\t} else {\n"
            '\t\t\tdev_err(aw8624->dev, "%s: alloc memory fail\\n",\n'
            "\t\t\t\t__func__);\n"
            "\t\t}\n"
            "\t\tbreak;\n"
            "\tdefault:\n"
            '\t\tdev_err(aw8624->dev, "%s, unknown cmd %d \\n", __func__,\n'
            "\t\t\taw8624->fileops.cmd);\n"
            "\t\tbreak;\n"
            "\t}\n\n"
            "\tmutex_unlock(&aw8624->lock);\n\n"
            "\treturn len;\n"
            "}"
        )
        rd_new = (
            f"static ssize_t aw8624_file_read(struct file *filp, char *buff, size_t len, {marker}\n"
            "\t\t\t\tloff_t *offset)\n"
            "{\n"
            "\tstruct aw8624 *aw8624 = (struct aw8624 *)filp->private_data;\n"
            "\tint ret = 0;\n"
            "\tint i = 0;\n"
            "\tunsigned char reg_val = 0;\n"
            "\tunsigned char *pbuff = NULL;\n\n"
            '\tpr_info("%s: enter\\n", __func__);\n'
            "\tif (!aw8624)\n"
            "\t\treturn -ENODEV;\n"
            "\tif (!len || len > PAGE_SIZE)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tmutex_lock(&aw8624->lock);\n\n"
            '\tdev_info(aw8624->dev, "%s: len=%zu\\n", __func__, len);\n\n'
            "\tswitch (aw8624->fileops.cmd) {\n"
            "\tcase AW8624_HAPTIC_CMD_READ_REG:\n"
            "\t\tpbuff = (unsigned char *)kzalloc(len, GFP_KERNEL);\n"
            "\t\tif (pbuff != NULL) {\n"
            "\t\t\tfor (i = 0; i < len; i++) {\n"
            "\t\t\t\taw8624_i2c_read(aw8624, aw8624->fileops.reg + i,\n"
            "\t\t\t\t\t\t&reg_val);\n"
            "\t\t\t\tpbuff[i] = reg_val;\n"
            "\t\t\t}\n"
            "\t\t\tfor (i = 0; i < len; i++) {\n"
            '\t\t\t\tdev_info(aw8624->dev, "%s: pbuff[%d]=0x%02x\\n",\n'
            "\t\t\t\t\t __func__, i, pbuff[i]);\n"
            "\t\t\t}\n"
            "\t\t\tret = copy_to_user(buff, pbuff, len);\n"
            "\t\t\tif (ret) {\n"
            '\t\t\t\tdev_err(aw8624->dev, "%s: copy to user fail\\n",\n'
            "\t\t\t\t\t__func__);\n"
            "\t\t\t\tret = -EFAULT;\n"
            "\t\t\t}\n"
            "\t\t\tkfree(pbuff);\n"
            "\t\t} else {\n"
            '\t\t\tdev_err(aw8624->dev, "%s: alloc memory fail\\n",\n'
            "\t\t\t\t__func__);\n"
            "\t\t\tret = -ENOMEM;\n"
            "\t\t}\n"
            "\t\tbreak;\n"
            "\tdefault:\n"
            '\t\tdev_err(aw8624->dev, "%s, unknown cmd %d \\n", __func__,\n'
            "\t\t\taw8624->fileops.cmd);\n"
            "\t\tbreak;\n"
            "\t}\n\n"
            "\tmutex_unlock(&aw8624->lock);\n\n"
            "\treturn ret ? (ssize_t)ret : (ssize_t)len;\n"
            "}"
        )
        assert rd_old in txt, "Anchor aw8624_file_read not found in aw8624.c"
        txt = txt.replace(rd_old, rd_new, 1)

        wr_old = (
            "static ssize_t aw8624_file_write(struct file *filp, const char *buff,\n"
            "\t\t\t\t size_t len, loff_t *off)\n"
            "{\n"
            "\tstruct aw8624 *aw8624 = (struct aw8624 *)filp->private_data;\n"
            "\tint i = 0;\n"
            "\tint ret = 0;\n"
            "\tunsigned char *pbuff = NULL;\n"
            '\tpr_info("%s: enter\\n", __func__);\n'
            "\tpbuff = (unsigned char *)kzalloc(len, GFP_KERNEL);\n"
            "\tif (pbuff == NULL) {\n"
            '\t\tdev_err(aw8624->dev, "%s: alloc memory fail\\n", __func__);\n'
            "\t\treturn len;\n"
            "\t}\n"
            "\tret = copy_from_user(pbuff, buff, len);\n"
            "\tif (ret) {\n"
            '\t\tdev_err(aw8624->dev, "%s: copy from user fail\\n", __func__);\n'
            "\t\treturn len;\n"
            "\t}"
        )
        wr_new = (
            "static ssize_t aw8624_file_write(struct file *filp, const char *buff,\n"
            "\t\t\t\t size_t len, loff_t *off)\n"
            "{\n"
            "\tstruct aw8624 *aw8624 = (struct aw8624 *)filp->private_data;\n"
            "\tint i = 0;\n"
            "\tint ret = 0;\n"
            "\tunsigned char *pbuff = NULL;\n\n"
            '\tpr_info("%s: enter\\n", __func__);\n'
            "\tif (!aw8624)\n"
            "\t\treturn -ENODEV;\n"
            "\tif (!len || len > PAGE_SIZE)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tpbuff = (unsigned char *)kzalloc(len, GFP_KERNEL);\n"
            "\tif (pbuff == NULL) {\n"
            '\t\tdev_err(aw8624->dev, "%s: alloc memory fail\\n", __func__);\n'
            "\t\treturn -ENOMEM;\n"
            "\t}\n"
            "\tret = copy_from_user(pbuff, buff, len);\n"
            "\tif (ret) {\n"
            '\t\tdev_err(aw8624->dev, "%s: copy from user fail\\n", __func__);\n'
            "\t\tkfree(pbuff);\n"
            "\t\treturn -EFAULT;\n"
            "\t}"
        )
        assert wr_old in txt, "Anchor aw8624_file_write not found in aw8624.c"
        return txt.replace(wr_old, wr_new, 1)

    aw8624_path = os.path.join(kroot, "drivers/input/misc/aw8622x_haptic/aw8624.c")
    if os.path.exists(aw8624_path):
        patch_file(aw8624_path, "aw8624.c ZERO_SIZE_PTR crash & copy_from_user leak fix", _aw8624_chardev)

    # 15. drivers/soc/qcom/spss_utils.c, goodix_ts_tools.c & goodix_brl_fwupdate.c:
    #     fix copy_from_user(<0), kzalloc(0) ZERO_SIZE_PTR, sscanf(<0), fw size/offset bounds & leak
    def _spss_utils(txt: str) -> str:
        marker = "/* COS17_SPSS_CFU_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t/* copy the saved cmacs from user buffer to loacl variable */\n"
            "\tret = copy_from_user(fw_and_apps_cmacs, cmac_buf_ptr, cmac_buf_size);\n"
            "\tif (ret < 0) {\n"
            '\t\tpr_err("copy_from_user() from cmac_buf_ptr failed.\\n");\n'
            "\t\treturn -EFAULT;\n"
            "\t}"
        )
        new = (
            "\t/* copy the saved cmacs from user buffer to loacl variable */\n"
            "\tret = copy_from_user(fw_and_apps_cmacs, cmac_buf_ptr, cmac_buf_size);\n"
            f"\tif (ret) {{ {marker}\n"
            '\t\tpr_err("copy_from_user() from cmac_buf_ptr failed.\\n");\n'
            "\t\treturn -EFAULT;\n"
            "\t}"
        )
        assert old in txt, "Anchor copy_from_user < 0 not found in spss_utils.c"
        return txt.replace(old, new, 1)

    spss_path = os.path.join(kroot, "drivers/soc/qcom/spss_utils.c")
    if os.path.exists(spss_path):
        patch_file(spss_path, "spss_utils.c copy_from_user return check fix", _spss_utils)

    def _goodix_tools(txt: str) -> str:
        marker = "/* COS17_GOODIX_TOOLS_ZERO_FIX */"
        if marker in txt:
            return txt
        max_old = "\tif (length > MAX_BUF_LENGTH) {"
        max_new = f"\tif (!length || length > MAX_BUF_LENGTH) {{ {marker}"
        cfg_old = "\tif (length > GOODIX_CFG_MAX_SIZE) {"
        cfg_new = f"\tif (!length || length > GOODIX_CFG_MAX_SIZE) {{ {marker}"
        assert txt.count(max_old) == 3, f"Expected 3 MAX_BUF_LENGTH checks in goodix_ts_tools.c, got {txt.count(max_old)}"
        assert txt.count(cfg_old) == 1, f"Expected 1 GOODIX_CFG_MAX_SIZE check in goodix_ts_tools.c, got {txt.count(cfg_old)}"
        return txt.replace(max_old, max_new).replace(cfg_old, cfg_new, 1)

    goodix_tools_path = os.path.join(kroot, "drivers/input/touchscreen/goodix_9916/goodix_ts_tools.c")
    if os.path.exists(goodix_tools_path):
        patch_file(goodix_tools_path, "goodix_ts_tools.c ZERO_SIZE_PTR length==0 fix", _goodix_tools)

    def _goodix_fwupdate(txt: str) -> str:
        marker = "/* COS17_GOODIX_FWUPDATE_FIX */"
        if marker in txt:
            return txt
        old = (
            "static ssize_t goodix_sysfs_fwsize_store(\n"
            "\t\tstruct device *dev, struct device_attribute *attr,\n"
            "\t\tconst char *buf, size_t count)\n"
            "{\n"
            "\tstruct fw_update_ctrl *fw_ctrl = &goodix_fw_update_ctrl;\n"
            "\tstruct firmware *fw;\n"
            "\tu8 **data;\n"
            "\tsize_t size = 0;\n\n"
            "\tif (!fw_ctrl)\n"
            "\t\treturn -EINVAL;\n\n"
            '\tif (sscanf(buf, "%zu", &size) < 0 || !size) {\n'
            '\t\tts_err("Failed to get fwsize");\n'
            "\t\treturn -EFAULT;\n"
            "\t}\n\n"
            "\t/* use vmalloc to alloc huge memory */\n"
            "\tfw = vmalloc(sizeof(*fw) + size);\n"
            "\tif (!fw)\n"
            "\t\treturn -ENOMEM;\n"
            "\tmutex_lock(&fw_ctrl->mutex);\n"
            "\tmemset(fw, 0x00, sizeof(*fw) + size);\n"
            "\tdata = (u8 **)&fw->data;\n"
            "\t*data = (u8 *)fw + sizeof(struct firmware);\n"
            "\tfw->size = size;\n"
            "\tfw_ctrl->fw_data.firmware = fw;\n"
            "\tfw_ctrl->mode = UPDATE_MODE_SRC_SYSFS;\n"
            "\tmutex_unlock(&fw_ctrl->mutex);\n"
            "\treturn count;\n"
            "}\n\n"
            "static ssize_t goodix_sysfs_fwimage_store(struct file *file,\n"
            "\t\tstruct kobject *kobj, struct bin_attribute *attr,\n"
            "\t\tchar *buf, loff_t pos, size_t count)\n"
            "{\n"
            "\tstruct fw_update_ctrl *fw_ctrl = &goodix_fw_update_ctrl;\n"
            "\tstruct firmware_data *fw_data;\n\n"
            "\tfw_data = &fw_ctrl->fw_data;\n\n"
            "\tif (!fw_data->firmware) {\n"
            '\t\tts_err("Need set fw image size first");\n'
            "\t\treturn -ENOMEM;\n"
            "\t}\n\n"
            "\tif (fw_data->firmware->size == 0) {\n"
            '\t\tts_err("Invalid firmware size");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tif (pos + count > fw_data->firmware->size)\n"
            "\t\treturn -EFAULT;\n"
            "\tmutex_lock(&fw_ctrl->mutex);\n"
            "\tmemcpy((u8 *)&fw_data->firmware->data[pos], buf, count);\n"
            "\tmutex_unlock(&fw_ctrl->mutex);\n"
            "\treturn count;\n"
            "}"
        )
        new = (
            f"static struct firmware *goodix_sysfs_fw; {marker}\n\n"
            "static ssize_t goodix_sysfs_fwsize_store(\n"
            "\t\tstruct device *dev, struct device_attribute *attr,\n"
            "\t\tconst char *buf, size_t count)\n"
            "{\n"
            "\tstruct fw_update_ctrl *fw_ctrl = &goodix_fw_update_ctrl;\n"
            "\tstruct firmware *fw;\n"
            "\tu8 **data;\n"
            "\tsize_t size = 0;\n\n"
            "\tif (!fw_ctrl)\n"
            "\t\treturn -EINVAL;\n\n"
            '\tif (sscanf(buf, "%zu", &size) != 1 || !size || size > (16 * 1024 * 1024)) {\n'
            '\t\tts_err("Failed to get fwsize");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\t/* use vzalloc to alloc huge memory */\n"
            "\tfw = vzalloc(sizeof(*fw) + size);\n"
            "\tif (!fw)\n"
            "\t\treturn -ENOMEM;\n"
            "\tmutex_lock(&fw_ctrl->mutex);\n"
            "\tif (goodix_sysfs_fw) {\n"
            "\t\tif (fw_ctrl->fw_data.firmware == goodix_sysfs_fw)\n"
            "\t\t\tfw_ctrl->fw_data.firmware = NULL;\n"
            "\t\tvfree(goodix_sysfs_fw);\n"
            "\t\tgoodix_sysfs_fw = NULL;\n"
            "\t}\n"
            "\tdata = (u8 **)&fw->data;\n"
            "\t*data = (u8 *)fw + sizeof(struct firmware);\n"
            "\tfw->size = size;\n"
            "\tfw_ctrl->fw_data.firmware = fw;\n"
            "\tgoodix_sysfs_fw = fw;\n"
            "\tfw_ctrl->mode = UPDATE_MODE_SRC_SYSFS;\n"
            "\tmutex_unlock(&fw_ctrl->mutex);\n"
            "\treturn count;\n"
            "}\n\n"
            "static ssize_t goodix_sysfs_fwimage_store(struct file *file,\n"
            "\t\tstruct kobject *kobj, struct bin_attribute *attr,\n"
            "\t\tchar *buf, loff_t pos, size_t count)\n"
            "{\n"
            "\tstruct fw_update_ctrl *fw_ctrl = &goodix_fw_update_ctrl;\n"
            "\tstruct firmware_data *fw_data;\n\n"
            "\tmutex_lock(&fw_ctrl->mutex);\n"
            "\tfw_data = &fw_ctrl->fw_data;\n\n"
            "\tif (!fw_data->firmware) {\n"
            "\t\tmutex_unlock(&fw_ctrl->mutex);\n"
            '\t\tts_err("Need set fw image size first");\n'
            "\t\treturn -ENOMEM;\n"
            "\t}\n\n"
            "\tif (fw_data->firmware->size == 0) {\n"
            "\t\tmutex_unlock(&fw_ctrl->mutex);\n"
            '\t\tts_err("Invalid firmware size");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tif (pos < 0 || (u64)pos > fw_data->firmware->size ||\n"
            "\t    count > fw_data->firmware->size - (size_t)pos) {\n"
            "\t\tmutex_unlock(&fw_ctrl->mutex);\n"
            "\t\treturn -EFAULT;\n"
            "\t}\n"
            "\tmemcpy((u8 *)&fw_data->firmware->data[pos], buf, count);\n"
            "\tmutex_unlock(&fw_ctrl->mutex);\n"
            "\treturn count;\n"
            "}"
        )
        assert old in txt, "Anchor goodix_sysfs_fwsize_store/fwimage_store not found in goodix_brl_fwupdate.c"
        return txt.replace(old, new, 1)

    goodix_fw_path = os.path.join(kroot, "drivers/input/touchscreen/goodix_9916/goodix_brl_fwupdate.c")
    if os.path.exists(goodix_fw_path):
        patch_file(goodix_fw_path, "goodix_brl_fwupdate.c sysfs bounds, race & leak fix", _goodix_fwupdate)

    # 16. techpack/audio/dsp/elliptic/* & apr_elliptic.c:
    #     fix userspace pointer deref under PAN, spinlock kfifo_from_user, FIFO/sysfs overflow,
    #     OOB memcpy, APR length bounds/NULL checks, and cdev init/wakeup ordering
    def _elliptic_core(txt: str) -> str:
        marker = "/* COS17_ELLIPTIC_CORE_FIX */"
        if marker in txt:
            return txt
        pop_old = (
            "\tif (size > ELLIPTIC_MSG_BUF_SIZE)\n"
            '\t\tEL_PRINT_E("pop size %zu too large", size);\n\n'
            "\tfifo_result = kfifo_out(&elliptic_data->fifo_isr,"
        )
        pop_new = (
            f"\tif (size > ELLIPTIC_MSG_BUF_SIZE) {{ {marker}\n"
            '\t\tEL_PRINT_E("pop size %zu too large", size);\n'
            "\t\treturn;\n"
            "\t}\n\n"
            "\tfifo_result = kfifo_out(&elliptic_data->fifo_isr,"
        )
        assert pop_old in txt, "Anchor elliptic_data_isr_fifo_pop not found in elliptic.c"
        txt = txt.replace(pop_old, pop_new, 1)

        clean_old = (
            "int elliptic_data_cleanup(struct elliptic_data *elliptic_data)\n"
            "{\n"
            "\tspin_unlock(&elliptic_data->fifo_isr_spinlock);\n"
            "\tkfifo_free(&elliptic_data->fifo_isr);\n"
            "\treturn 0;\n"
            "}"
        )
        clean_new = (
            "int elliptic_data_cleanup(struct elliptic_data *elliptic_data)\n"
            "{\n"
            "\tkfifo_free(&elliptic_data->fifo_isr);\n"
            "\treturn 0;\n"
            "}"
        )
        assert clean_old in txt, "Anchor elliptic_data_cleanup not found in elliptic.c"
        txt = txt.replace(clean_old, clean_new, 1)

        push_old = (
            "int elliptic_data_push(int deviceid,\n"
            "\tconst char *buffer,\n"
            "\tsize_t buffer_size,\n"
            "\telliptic_data_push_t data_source)\n"
            "{\n"
            "\tsize_t available_space;\n"
            "\tsize_t space_required;\n"
            "\tsize_t zeros_to_pad;\n"
            "\tunsigned int copied_from_user;\n"
            "\tint copy_from_user_result;\n"
            "\tint err;\n"
            "\tint i;\n"
            "\tint i_max;\n\n"
            "\tunsigned long flags;\n"
            "\tstruct elliptic_device *device;\n"
            "\tstruct elliptic_data *elliptic_data;\n"
            "\tunsigned int fifo_result;\n"
            "\tstatic uint8_t zero_pad_buffer[ELLIPTIC_MSG_BUF_SIZE];\n\n"
            "\terr = 0;\n"
            "\tfifo_result = 0;\n"
            "\tcopied_from_user = 0;\n"
            "\tcopy_from_user_result = 0;\n"
            "\tif (buffer_size > ELLIPTIC_MSG_BUF_SIZE)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tzeros_to_pad = ELLIPTIC_MSG_BUF_SIZE - buffer_size;\n\n"
            "\ti = 0;\n"
            "\ti_max = ELLIPTIC_NUM_DEVICES;\n\n"
            "\tif (deviceid != ELLIPTIC_ALL_DEVICES) {\n"
            "\t\t/* Copy to specific device */\n"
            "\t\ti = deviceid;\n"
            "\t\ti_max = i + 1;\n"
            "\t}\n\n"
            "\tfor (; i < i_max; ++i) {\n"
            "\t\tdevice = &elliptic_devices[i];\n"
            "\t\telliptic_data = &device->el_data;\n\n"
            "\t\tif ((!device->opened))\n"
            "\t\t\tcontinue;\n\n"
            "\t\tavailable_space = kfifo_avail(&elliptic_data->fifo_isr);\n"
            "\t\tspace_required = ELLIPTIC_MSG_BUF_SIZE;\n\n"
            "\t\tspin_lock_irqsave(&elliptic_data->fifo_isr_spinlock, flags);\n\n"
            "\t\tif (available_space < space_required) {\n\n"
            "\t\t\t++elliptic_data->isr_fifo_discard;\n"
            "\t\t\telliptic_data_isr_fifo_pop(elliptic_data,\n"
            "\t\t\t\tELLIPTIC_MSG_BUF_SIZE);\n"
            "\t\t}\n\n"
            "\t\tif (data_source == ELLIPTIC_DATA_PUSH_FROM_KERNEL) {\n"
            "\t\t\tfifo_result = kfifo_in(&elliptic_data->fifo_isr,\n"
            "\t\t\t\tbuffer, buffer_size);\n\n"
            "\t\t\tif (fifo_result == 0) {\n"
            "\t\t\t\tspin_unlock_irqrestore(\n"
            "\t\t\t\t\t&elliptic_data->fifo_isr_spinlock,\n"
            "\t\t\t\t\tflags);\n"
            "\t\t\t\tcontinue;\n"
            "\t\t\t}\n"
            "\t\t} else if (data_source == ELLIPTIC_DATA_PUSH_FROM_USERSPACE) {\n"
            "\t\t\tcopy_from_user_result = kfifo_from_user(\n"
            "\t\t\t\t&elliptic_data->fifo_isr, buffer,\n"
            "\t\t\t\tbuffer_size, &copied_from_user);\n\n"
            "\t\t\tif (-EFAULT == copy_from_user_result) {\n"
            "\t\t\t\tspin_unlock_irqrestore(\n"
            "\t\t\t\t\t&elliptic_data->fifo_isr_spinlock,\n"
            "\t\t\t\t\tflags);\n"
            "\t\t\t\tcontinue;\n"
            "\t\t\t}\n"
            "\t\t}\n\n\n"
            "\t\tif (zeros_to_pad > 0) {\n"
            "\t\t\tfifo_result = kfifo_in(\n"
            "\t\t\t\t&elliptic_data->fifo_isr, zero_pad_buffer,\n"
            "\t\t\t\tzeros_to_pad);\n\n"
            "\t\t\tif (fifo_result == 0) {\n"
            "\t\t\t\telliptic_data_isr_fifo_pop(elliptic_data,\n"
            "\t\t\t\t\tbuffer_size);\n\n"
            "\t\t\t\tspin_unlock_irqrestore(\n"
            "\t\t\t\t\t&elliptic_data->fifo_isr_spinlock,\n"
            "\t\t\t\t\tflags);\n\n"
            "\t\t\t\t++elliptic_data->isr_fifo_discard;\n"
            "\t\t\t\tcontinue;\n"
            "\t\t\t}\n"
            "\t\t}\n\n\n"
            "\t\t++elliptic_data->isr_write_total;\n"
            "\t\tspin_unlock_irqrestore(\n"
            "\t\t\t&elliptic_data->fifo_isr_spinlock, flags);\n"
            "\t\twake_up_interruptible(&elliptic_data->fifo_isr_not_empty);\n"
            "\t\t__pm_wakeup_event(wake_source, elliptic_data->wakeup_timeout);\n"
            "\t}\n\n"
            "\treturn err;\n"
            "}"
        )
        push_new = (
            "int elliptic_data_push(int deviceid,\n"
            "\tconst char *buffer,\n"
            "\tsize_t buffer_size,\n"
            "\telliptic_data_push_t data_source)\n"
            "{\n"
            "\tsize_t available_space;\n"
            "\tsize_t space_required;\n"
            "\tsize_t zeros_to_pad;\n"
            "\tint err;\n"
            "\tint i;\n"
            "\tint i_max;\n\n"
            "\tunsigned long flags;\n"
            "\tstruct elliptic_device *device;\n"
            "\tstruct elliptic_data *elliptic_data;\n"
            "\tunsigned int fifo_result;\n"
            "\tu8 *user_kbuf = NULL;\n"
            "\tconst char *src_buf = buffer;\n"
            "\tstatic uint8_t zero_pad_buffer[ELLIPTIC_MSG_BUF_SIZE];\n\n"
            "\terr = 0;\n"
            "\tfifo_result = 0;\n"
            "\tif (!elliptic_devices)\n"
            "\t\treturn -ENODEV;\n"
            "\tif (buffer_size > ELLIPTIC_MSG_BUF_SIZE)\n"
            "\t\treturn -EINVAL;\n"
            "\tif (!buffer && buffer_size > 0)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tzeros_to_pad = ELLIPTIC_MSG_BUF_SIZE - buffer_size;\n\n"
            "\ti = 0;\n"
            "\ti_max = ELLIPTIC_NUM_DEVICES;\n\n"
            "\tif (deviceid != ELLIPTIC_ALL_DEVICES) {\n"
            "\t\tif (deviceid < 0 || deviceid >= ELLIPTIC_NUM_DEVICES)\n"
            "\t\t\treturn -EINVAL;\n"
            "\t\t/* Copy to specific device */\n"
            "\t\ti = deviceid;\n"
            "\t\ti_max = i + 1;\n"
            "\t}\n\n"
            "\tif (data_source == ELLIPTIC_DATA_PUSH_FROM_USERSPACE && buffer_size > 0) {\n"
            "\t\tuser_kbuf = kmalloc(buffer_size, GFP_KERNEL);\n"
            "\t\tif (!user_kbuf)\n"
            "\t\t\treturn -ENOMEM;\n"
            "\t\tif (copy_from_user(user_kbuf,\n"
            "\t\t\t\t(const void __user *)buffer, buffer_size)) {\n"
            "\t\t\tkfree(user_kbuf);\n"
            "\t\t\treturn -EFAULT;\n"
            "\t\t}\n"
            "\t\tsrc_buf = (const char *)user_kbuf;\n"
            "\t}\n\n"
            "\tfor (; i < i_max; ++i) {\n"
            "\t\tdevice = &elliptic_devices[i];\n"
            "\t\telliptic_data = &device->el_data;\n\n"
            "\t\tif ((!device->opened))\n"
            "\t\t\tcontinue;\n\n"
            "\t\tspace_required = ELLIPTIC_MSG_BUF_SIZE;\n"
            "\t\tspin_lock_irqsave(&elliptic_data->fifo_isr_spinlock, flags);\n"
            "\t\tavailable_space = kfifo_avail(&elliptic_data->fifo_isr);\n\n"
            "\t\tif (available_space < space_required) {\n\n"
            "\t\t\t++elliptic_data->isr_fifo_discard;\n"
            "\t\t\telliptic_data_isr_fifo_pop(elliptic_data,\n"
            "\t\t\t\tELLIPTIC_MSG_BUF_SIZE);\n"
            "\t\t}\n\n"
            "\t\tif (buffer_size > 0) {\n"
            "\t\t\tfifo_result = kfifo_in(&elliptic_data->fifo_isr,\n"
            "\t\t\t\tsrc_buf, buffer_size);\n\n"
            "\t\t\tif (fifo_result != buffer_size) {\n"
            "\t\t\t\tspin_unlock_irqrestore(\n"
            "\t\t\t\t\t&elliptic_data->fifo_isr_spinlock,\n"
            "\t\t\t\t\tflags);\n"
            "\t\t\t\tcontinue;\n"
            "\t\t\t}\n"
            "\t\t}\n\n"
            "\t\tif (zeros_to_pad > 0) {\n"
            "\t\t\tfifo_result = kfifo_in(\n"
            "\t\t\t\t&elliptic_data->fifo_isr, zero_pad_buffer,\n"
            "\t\t\t\tzeros_to_pad);\n\n"
            "\t\t\tif (fifo_result != zeros_to_pad) {\n"
            "\t\t\t\tif (buffer_size > 0)\n"
            "\t\t\t\t\telliptic_data_isr_fifo_pop(elliptic_data,\n"
            "\t\t\t\t\t\tbuffer_size);\n\n"
            "\t\t\t\tspin_unlock_irqrestore(\n"
            "\t\t\t\t\t&elliptic_data->fifo_isr_spinlock,\n"
            "\t\t\t\t\tflags);\n\n"
            "\t\t\t\t++elliptic_data->isr_fifo_discard;\n"
            "\t\t\t\tcontinue;\n"
            "\t\t\t}\n"
            "\t\t}\n\n"
            "\t\t++elliptic_data->isr_write_total;\n"
            "\t\tspin_unlock_irqrestore(\n"
            "\t\t\t&elliptic_data->fifo_isr_spinlock, flags);\n"
            "\t\twake_up_interruptible(&elliptic_data->fifo_isr_not_empty);\n"
            "\t\t__pm_wakeup_event(wake_source, elliptic_data->wakeup_timeout);\n"
            "\t}\n\n"
            "\tkfree(user_kbuf);\n"
            "\treturn err;\n"
            "}"
        )
        assert push_old in txt, "Anchor elliptic_data_push not found in elliptic.c"
        txt = txt.replace(push_old, push_new, 1)

        rw_old = (
            "static ssize_t device_read(struct file *fp, char __user *buff,\n"
            "\tsize_t length, loff_t *ppos)\n"
            "{\n"
            "\tssize_t bytes_read = 0;\n"
            "\tstruct elliptic_device *elliptic_device;\n"
            "\tstruct elliptic_data *elliptic_data;\n\n"
            "\telliptic_device = (struct elliptic_device *)fp->private_data;\n"
            "\telliptic_data = (struct elliptic_data *)&elliptic_device->el_data;\n\n"
            "\tbytes_read = elliptic_data_pop(elliptic_data, buff, length);\n\n"
            "\treturn bytes_read;\n"
            "}\n\n"
            "/**\n"
            "*\n"
            "* @return number of bytes actually written\n"
            "*/\n"
            "static ssize_t device_write(struct file *fp, const char *buff,\n"
            "\tsize_t length, loff_t *ppos)\n"
            "{\n"
            "\tssize_t ret_val;\n\n"
            "\tret_val = 0;\n"
            "\tif ((buff != NULL) && (length != 0))\n"
            "\t\tret_val = elliptic_data_io_write(ELLIPTIC_ULTRASOUND_SET_PARAMS,\n"
            "\t\t\tbuff, length);\n\n"
            "\treturn ret_val >= 0 ? (ssize_t)length : 0;\n"
            "}\n\n\n"
            "static long device_ioctl(struct file *fp, unsigned int number,\n"
            "\tunsigned long param)\n"
            "{\n"
            "\tstruct elliptic_device *device;\n"
            "\tstruct elliptic_data *elliptic_data;\n"
            "\tint err;\n"
            "\tunsigned int mirror_tag, mirror_payload_size;\n"
            "\tunsigned char *data_ptr;\n\n"
            "\tdevice = (struct elliptic_device *)(fp->private_data);\n"
            "\telliptic_data = &device->el_data;\n\n"
            "\tswitch (number) {\n"
            "\tcase IOCTL_ELLIPTIC_DATA_IO_CANCEL:\n"
            '\t\tEL_PRINT_D("IOCTL_ELLIPTIC_CANCEL_READ %ld",\n'
            "\t\t\tparam);\n"
            "\t\telliptic_data_cancel(elliptic_data);\n"
            "\t\tbreak;\n\n"
            "\tcase IOCTL_ELLIPTIC_DATA_IO_MIRROR:\n"
            "\t\tdata_ptr = (unsigned char *)param;\n"
            "\t\tmirror_tag = *(unsigned int *)data_ptr;\n"
            "\t\tmirror_payload_size = *((unsigned int *)data_ptr + 1);\n\n"
            "\t\tif ((mirror_tag == MIRROR_TAG) &&\n"
            "\t\t\t(mirror_payload_size != 0) &&\n"
            "\t\t\t(mirror_payload_size <=\n"
            "\t\t\t(ELLIPTIC_SET_PARAMS_SIZE * 4))) {\n\n"
            "\t\t\terr = elliptic_data_io_write(\n"
            "\t\t\t\tELLIPTIC_ULTRASOUND_SET_PARAMS,\n"
            "\t\t\t\t(data_ptr + 8), mirror_payload_size);\n\n"
            "\t\t\tif (err != 0) {\n"
            '\t\t\t\tEL_PRINT_E("elliptic_data_io_write failed");\n'
            "\t\t\t\treturn err;\n"
            "\t\t\t}\n\n"
            "\t\t} else {\n"
            '\t\t\tEL_PRINT_E("TAG or Length is not valid");\n'
            "\t\t}\n\n"
            "\t\tbreak;\n\n"
            "\tdefault:\n"
            '\t\tEL_PRINT_W("UNKNOWN IOCTL number=%d", number);\n'
            "\t\tbreak;\n"
            "\t}\n\n"
            "\treturn 0;\n"
            "}"
        )
        rw_new = (
            "static ssize_t device_read(struct file *fp, char __user *buff,\n"
            "\tsize_t length, loff_t *ppos)\n"
            "{\n"
            "\tssize_t bytes_read = 0;\n"
            "\tstruct elliptic_device *elliptic_device;\n"
            "\tstruct elliptic_data *elliptic_data;\n\n"
            "\telliptic_device = (struct elliptic_device *)fp->private_data;\n"
            "\tif (!elliptic_device)\n"
            "\t\treturn -ENODEV;\n"
            "\telliptic_data = (struct elliptic_data *)&elliptic_device->el_data;\n\n"
            "\tbytes_read = elliptic_data_pop(elliptic_data, buff, length);\n\n"
            "\treturn bytes_read;\n"
            "}\n\n"
            "/**\n"
            "*\n"
            "* @return number of bytes actually written\n"
            "*/\n"
            "static ssize_t device_write(struct file *fp, const char __user *buff,\n"
            "\tsize_t length, loff_t *ppos)\n"
            "{\n"
            "\tssize_t ret_val = 0;\n"
            "\tchar *kbuf;\n\n"
            "\tif (!buff || !length)\n"
            "\t\treturn 0;\n"
            "\tif (length > 4096)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tkbuf = memdup_user(buff, length);\n"
            "\tif (IS_ERR(kbuf))\n"
            "\t\treturn PTR_ERR(kbuf);\n\n"
            "\tret_val = elliptic_data_io_write(ELLIPTIC_ULTRASOUND_SET_PARAMS,\n"
            "\t\tkbuf, length);\n"
            "\tkfree(kbuf);\n\n"
            "\treturn ret_val >= 0 ? (ssize_t)length : ret_val;\n"
            "}\n\n\n"
            "static long device_ioctl(struct file *fp, unsigned int number,\n"
            "\tunsigned long param)\n"
            "{\n"
            "\tstruct elliptic_device *device;\n"
            "\tstruct elliptic_data *elliptic_data;\n"
            "\tint err;\n"
            "\tunsigned int mirror_tag, mirror_payload_size;\n"
            "\tu32 mirror_hdr[2];\n"
            "\tu8 *kbuf;\n\n"
            "\tdevice = (struct elliptic_device *)(fp->private_data);\n"
            "\tif (!device)\n"
            "\t\treturn -ENODEV;\n"
            "\telliptic_data = &device->el_data;\n\n"
            "\tswitch (number) {\n"
            "\tcase IOCTL_ELLIPTIC_DATA_IO_CANCEL:\n"
            '\t\tEL_PRINT_D("IOCTL_ELLIPTIC_CANCEL_READ %ld",\n'
            "\t\t\tparam);\n"
            "\t\telliptic_data_cancel(elliptic_data);\n"
            "\t\tbreak;\n\n"
            "\tcase IOCTL_ELLIPTIC_DATA_IO_MIRROR:\n"
            "\t\tif (!param || copy_from_user(mirror_hdr,\n"
            "\t\t\t\t(const void __user *)param,\n"
            "\t\t\t\tsizeof(mirror_hdr)))\n"
            "\t\t\treturn -EFAULT;\n"
            "\t\tmirror_tag = mirror_hdr[0];\n"
            "\t\tmirror_payload_size = mirror_hdr[1];\n\n"
            "\t\tif ((mirror_tag == MIRROR_TAG) &&\n"
            "\t\t\t(mirror_payload_size != 0) &&\n"
            "\t\t\t(mirror_payload_size <=\n"
            "\t\t\t(ELLIPTIC_SET_PARAMS_SIZE * 4))) {\n"
            "\t\t\tkbuf = memdup_user(\n"
            "\t\t\t\t(const u8 __user *)param + sizeof(mirror_hdr),\n"
            "\t\t\t\tmirror_payload_size);\n"
            "\t\t\tif (IS_ERR(kbuf))\n"
            "\t\t\t\treturn PTR_ERR(kbuf);\n\n"
            "\t\t\terr = elliptic_data_io_write(\n"
            "\t\t\t\tELLIPTIC_ULTRASOUND_SET_PARAMS,\n"
            "\t\t\t\tkbuf, mirror_payload_size);\n"
            "\t\t\tkfree(kbuf);\n\n"
            "\t\t\tif (err != 0) {\n"
            '\t\t\t\tEL_PRINT_E("elliptic_data_io_write failed");\n'
            "\t\t\t\treturn err;\n"
            "\t\t\t}\n\n"
            "\t\t} else {\n"
            '\t\t\tEL_PRINT_E("TAG or Length is not valid");\n'
            "\t\t\treturn -EINVAL;\n"
            "\t\t}\n\n"
            "\t\tbreak;\n\n"
            "\tdefault:\n"
            '\t\tEL_PRINT_W("UNKNOWN IOCTL number=%d", number);\n'
            "\t\tbreak;\n"
            "\t}\n\n"
            "\treturn 0;\n"
            "}"
        )
        assert rw_old in txt, "Anchor device_read/write/ioctl not found in elliptic.c"
        txt = txt.replace(rw_old, rw_new, 1)

        close_old = (
            "\tdevice = filp->private_data;\n"
            "\telliptic_data = &device->el_data;\n"
            "\tminor = iminor(inode);\n"
            "\tif (device == NULL) {\n"
            '\t\tEL_PRINT_E("device not found");\n'
            "\t\treturn -ENODEV;\n"
            "\t}"
        )
        close_new = (
            "\tdevice = filp->private_data;\n"
            "\tif (device == NULL) {\n"
            '\t\tEL_PRINT_E("device not found");\n'
            "\t\treturn -ENODEV;\n"
            "\t}\n"
            "\telliptic_data = &device->el_data;\n"
            "\tminor = iminor(inode);"
        )
        assert close_old in txt, "Anchor device_close not found in elliptic.c"
        return txt.replace(close_old, close_new, 1)

    el_core_path = os.path.join(kroot, "techpack/audio/dsp/elliptic/elliptic.c")
    if os.path.exists(el_core_path):
        patch_file(el_core_path, "elliptic.c PAN/copy_from_user, spinlock & FIFO fixes", _elliptic_core)

    def _elliptic_sysfs(txt: str) -> str:
        marker = "/* COS17_ELLIPTIC_SYSFS_FIX */"
        if marker in txt:
            return txt
        old = txt[txt.index("static ssize_t calibration_show_core(") : txt.index("\n\nelliptic_attr(calibration);")]
        new = (
            f"static ssize_t calibration_show_core(struct kobject *dev, {marker}\n"
            "\tstruct kobj_attribute *attr, char *buf, size_t buf_size, int pretty)\n"
            "{\n"
            "\tssize_t result;\n"
            "\tsize_t length = 0;\n"
            "\tint i;\n"
            "\tuint8_t *caldata;\n\n"
            "\tstruct elliptic_shared_data_block *calibration_obj =\n"
            "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_CALIBRATION_DATA);\n\n"
            "\tif (!buf_size)\n"
            "\t\treturn 0;\n\n"
            "\tif (kobject_create_and_add_failed)\n"
            '\t\tEL_PRINT_E("kobject_create_and_add_failed");\n\n'
            "\tif (sysfs_create_group_failed)\n"
            '\t\tEL_PRINT_E("sysfs_create_group_failed");\n\n'
            "\tif (calibration_obj == NULL) {\n"
            '\t\tEL_PRINT_E("calibration_obj is NULL");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tif (calibration_obj->size > PAGE_SIZE) {\n"
            '\t\tEL_PRINT_E("calibration_obj->size > PAGE_SIZE");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tcaldata = (uint8_t *)calibration_obj->buffer;\n"
            "\tlength = 0;\n"
            "\tif (pretty) {\n"
            "\t\tif (calibration_obj->size >= 2 &&\n"
            "\t\t\tcaldata[0] == 0xDE && caldata[1] == 0xAD) {\n"
            "\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"Calibration Data: not loaded");\n'
            "\t\t} else {\n"
            "\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"Calibration Data: ");\n'
            "\t\t\tfor (i = 0; i < (int)calibration_obj->size; ++i)\n"
            "\t\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"0x%02x ", caldata[i]);\n'
            "\t\t}\n"
            "\t} else {\n"
            "\t\tfor (i = 0; i < (int)calibration_obj->size; ++i)\n"
            "\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t"0x%02x ", caldata[i]);\n'
            "\t}\n"
            '\tlength += scnprintf(buf + length, buf_size - length, "\\n\\n");\n'
            "\tresult = (ssize_t)length;\n"
            "\treturn result;\n"
            "}\n\n"
            "static ssize_t calibration_show(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf)\n"
            "{\n"
            "\treturn calibration_show_core(dev, attr, buf, PAGE_SIZE, 0);\n"
            "}\n\n"
            "static ssize_t calibration_v2_show_core(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf, size_t buf_size, int pretty)\n"
            "{\n"
            "\tssize_t result;\n"
            "\tsize_t length = 0;\n"
            "\tsize_t max_disp;\n"
            "\tint i;\n"
            "\tuint8_t *caldata;\n\n"
            "\tstruct elliptic_shared_data_block *calibration_obj =\n"
            "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_CALIBRATION_V2_DATA);\n\n"
            "\tif (!buf_size)\n"
            "\t\treturn 0;\n\n"
            "\tif (kobject_create_and_add_failed)\n"
            '\t\tEL_PRINT_E("kobject_create_and_add_failed");\n\n'
            "\tif (sysfs_create_group_failed)\n"
            '\t\tEL_PRINT_E("sysfs_create_group_failed");\n\n'
            "\tif (calibration_obj == NULL) {\n"
            '\t\tEL_PRINT_E("calibration_obj is NULL");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tif (calibration_obj->size > PAGE_SIZE) {\n"
            '\t\tEL_PRINT_E("calibration_obj->size > PAGE_SIZE");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tcaldata = (uint8_t *)calibration_obj->buffer;\n"
            "\tlength = 0;\n"
            "\tif (pretty) {\n"
            "\t\tif (calibration_obj->size >= 2 &&\n"
            "\t\t\tcaldata[0] == 0xDE && caldata[1] == 0xAD) {\n"
            "\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"Calibration Ext Data: not loaded");\n'
            "\t\t} else {\n"
            "\t\t\tint j = (ELLIPTIC_CALIBRATION_V2_DATA_SIZE>>2) - 1;\n\n"
            "\t\t\tmax_disp = min_t(size_t, calibration_obj->size,\n"
            "\t\t\t\t\tELLIPTIC_CALIBRATION_MAX_DISPLAY_COUNT);\n"
            "\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"Calibration Ext Data: ");\n'
            "\t\t\tfor (i = 0; i < (int)max_disp; ++i)\n"
            "\t\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"0x%02x ", caldata[i]);\n'
            "\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"\\nTruncated at %d",\n'
            "\t\t\t\t\t\t\t\t(int)max_disp);\n"
            "\t\t\tif (j >= 7 && (size_t)j < calibration_obj->size)\n"
            "\t\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t"\\nmisc: %u %u %u %u %u %u %u %u\\n",\n'
            "\t\t\t\t\t\tcaldata[j-7], caldata[j-6], caldata[j-5],\n"
            "\t\t\t\t\t\tcaldata[j-4], caldata[j-3], caldata[j-2],\n"
            "\t\t\t\t\t\tcaldata[j-1], caldata[j]);\n"
            "\t\t}\n"
            "\t} else {\n"
            "\t\tfor (i = 0; i < (int)calibration_obj->size; ++i)\n"
            "\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t"0x%02x ", caldata[i]);\n'
            "\t}\n"
            '\tlength += scnprintf(buf + length, buf_size - length, "\\n\\n");\n'
            "\tresult = (ssize_t)length;\n"
            "\treturn result;\n"
            "}\n\n"
            "static ssize_t calibration_v2_show(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf)\n"
            "{\n"
            "\treturn calibration_v2_show_core(dev, attr, buf, PAGE_SIZE, 0);\n"
            "}\n\n"
            "static ssize_t diagnostics_show_core(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf, size_t buf_size, int pretty)\n"
            "{\n"
            "\tssize_t result;\n"
            "\tsize_t length = 0;\n"
            "\tsize_t max_sec;\n"
            "\tuint32_t *data32;\n"
            "\tint i;\n\n"
            "\tstruct elliptic_shared_data_block *diagnostics_obj =\n"
            "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_DIAGNOSTICS_DATA);\n\n"
            "\tif (!buf_size)\n"
            "\t\treturn 0;\n\n"
            "\tif (kobject_create_and_add_failed)\n"
            '\t\tEL_PRINT_E("kobject_create_and_add_failed");\n\n'
            "\tif (sysfs_create_group_failed)\n"
            '\t\tEL_PRINT_E("sysfs_create_group_failed");\n\n'
            "\tif (diagnostics_obj == NULL) {\n"
            '\t\tEL_PRINT_E("diagnostics_obj is NULL");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tif (diagnostics_obj->size > PAGE_SIZE) {\n"
            '\t\tEL_PRINT_E("diagnostics_obj->size > PAGE_SIZE");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tlength = 0;\n"
            "\tdata32 = (uint32_t *)diagnostics_obj->buffer;\n\n"
            "\tif (pretty) {\n"
            "\t\tmax_sec = min_t(size_t, diagnostics_obj->size >> 4,\n"
            "\t\t\t\tELLIPTIC_DIAGNOSTICS_DATA_SECTION_COUNT);\n"
            "\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t"Diagnostics:\\n  counters:\\n");\n'
            "\t\tfor (i = 0; i < (int)max_sec; i++)\n"
            '\t\t\tlength += scnprintf(buf + length, buf_size - length, "   %u %u %u %u\\n",\n'
            "\t\t\t\tdata32[4*i], data32[4*i+1], data32[4*i+2], data32[4*i+3]);\n"
            "\t} else {\n"
            "\t\tfor (i = 0; i < (int)(diagnostics_obj->size >> 4); ++i)\n"
            '\t\t\tlength += scnprintf(buf + length, buf_size - length, "   %u %u %u %u\\n",\n'
            "\t\t\t\tdata32[4*i], data32[4*i+1], data32[4*i+2], data32[4*i+3]);\n"
            "\t}\n"
            '\tlength += scnprintf(buf + length, buf_size - length, "\\n\\n");\n'
            "\tresult = (ssize_t)length;\n"
            "\treturn result;\n"
            "}\n\n"
            "static ssize_t diagnostics_show(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf)\n"
            "{\n"
            "\treturn diagnostics_show_core(dev, attr, buf, PAGE_SIZE, 0);\n"
            "}\n\n"
            "static ssize_t ml_show_core(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf, size_t buf_size, int pretty)\n"
            "{\n"
            "\tssize_t result;\n"
            "\tsize_t length = 0;\n"
            "\tsize_t max_ml;\n"
            "\tint i;\n"
            "\tuint32_t *mldata;\n\n"
            "\tstruct elliptic_shared_data_block *ml_obj =\n"
            "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_ML_DATA);\n\n"
            "\tif (!buf_size)\n"
            "\t\treturn 0;\n\n"
            "\tif (kobject_create_and_add_failed)\n"
            '\t\tEL_PRINT_E("kobject_create_and_add_failed");\n\n'
            "\tif (sysfs_create_group_failed)\n"
            '\t\tEL_PRINT_E("sysfs_create_group_failed");\n\n'
            "\tif (ml_obj == NULL) {\n"
            '\t\tEL_PRINT_E("ml_obj is NULL");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tif (ml_obj->size > PAGE_SIZE) {\n"
            '\t\tEL_PRINT_E("ml_obj->size > PAGE_SIZE");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tmldata = (uint32_t *)ml_obj->buffer;\n"
            "\tlength = 0;\n"
            "\tif (pretty) {\n"
            "\t\tif (ml_obj->size >= 8 &&\n"
            "\t\t\tmldata[0] == 0x0 && mldata[1] == 0x0) {\n"
            "\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"ML Data: not loaded");\n'
            "\t\t} else {\n"
            "\t\t\tmax_ml = min_t(size_t, ml_obj->size >> 2,\n"
            "\t\t\t\t\tELLIPTIC_ML_DISPLAY_COUNT);\n"
            "\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"ML Data: ");\n'
            "\t\t\tfor (i = 0; i < (int)max_ml; ++i)\n"
            "\t\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"0x%08x ", mldata[i]);\n'
            "\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"\\nTruncated at %d",\n'
            "\t\t\t\t\t\t\t\t(int)max_ml);\n"
            "\t\t}\n"
            "\t} else {\n"
            "\t\tint values = ml_obj->size >> 2;\n\n"
            "\t\tfor (i = 0; i < values; ++i)\n"
            "\t\t\tlength += scnprintf(buf + length, buf_size - length,\n"
            '\t\t\t\t\t\t\t\t"0x%08x ", mldata[i]);\n'
            "\t}\n"
            '\tlength += scnprintf(buf + length, buf_size - length, "\\n\\n");\n'
            "\tresult = (ssize_t)length;\n"
            "\treturn result;\n"
            "}\n\n"
            "static ssize_t ml_show(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf)\n"
            "{\n"
            "\treturn ml_show_core(dev, attr, buf, PAGE_SIZE, 0);\n"
            "}\n\n\n"
            "static ssize_t version_show_core(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf, size_t buf_size, int pretty)\n"
            "{\n"
            "\tssize_t result;\n"
            "\tstruct elliptic_engine_version_info *version_info;\n"
            "\tint length;\n\n"
            "\tstruct elliptic_shared_data_block *version_obj =\n"
            "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_VERSION_INFO);\n\n"
            "\tif (!buf_size)\n"
            "\t\treturn 0;\n\n"
            "\tif (kobject_create_and_add_failed)\n"
            '\t\tEL_PRINT_E("kobject_create_and_add_failed");\n\n'
            "\tif (sysfs_create_group_failed)\n"
            '\t\tEL_PRINT_E("sysfs_create_group_failed");\n\n'
            "\tif (version_obj == NULL) {\n"
            '\t\tEL_PRINT_E("version_obj is NULL");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tif (version_obj->size > PAGE_SIZE ||\n"
            "\t    version_obj->size < sizeof(*version_info)) {\n"
            '\t\tEL_PRINT_E("version_obj->size invalid");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tversion_info = (struct elliptic_engine_version_info *)\n"
            "\t\tversion_obj->buffer;\n\n"
            "\tif (pretty) {\n"
            "\t\tif (version_info->major == 0xDE &&\n"
            "\t\t\tversion_info->minor == 0xAD) {\n"
            '\t\t\tlength = scnprintf(buf, buf_size, "Version: unknown\\n");\n'
            "\t\t} else {\n"
            '\t\t\tlength = scnprintf(buf, buf_size, "Version: %d.%d.%d.%d\\n",\n'
            "\t\t\t\tversion_info->major, version_info->minor,\n"
            "\t\t\t\tversion_info->build, version_info->revision);\n"
            "\t\t}\n"
            "\t} else {\n"
            '\t\tlength = scnprintf(buf, buf_size, "%d.%d.%d.%d\\n",\n'
            "\t\t\tversion_info->major, version_info->minor,\n"
            "\t\t\tversion_info->build, version_info->revision);\n"
            "\t}\n"
            "\tresult = (ssize_t)length;\n"
            "\treturn result;\n"
            "}\n\n"
            "static ssize_t version_show(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf)\n"
            "{\n"
            "\treturn version_show_core(dev, attr, buf, PAGE_SIZE, 0);\n"
            "}\n\n\n"
            "static ssize_t branch_show_core(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf, size_t buf_size, int pretty)\n"
            "{\n"
            "\tint length = 0;\n"
            "\tint slen;\n\n"
            "\tstruct elliptic_shared_data_block *branch_obj =\n"
            "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_BRANCH_INFO);\n\n"
            "\tif (!buf_size)\n"
            "\t\treturn 0;\n\n"
            "\tif (branch_obj == NULL) {\n"
            '\t\tEL_PRINT_E("branch_obj not found");\n'
            "\t\treturn 0;\n"
            "\t}\n\n"
            "\tif (branch_obj->size > PAGE_SIZE) {\n"
            '\t\tEL_PRINT_E("branch_obj->size > PAGE_SIZE");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n"
            "\tslen = (int)strnlen((const char *)(branch_obj->buffer),\n"
            "\t\t\t    branch_obj->size);\n"
            "\tif (pretty) {\n"
            '\t\tlength = scnprintf(buf, buf_size, "Branch: %.*s\\n",\n'
            "\t\t\tslen, (const char *)(branch_obj->buffer));\n"
            "\t} else {\n"
            '\t\tlength = scnprintf(buf, buf_size, "%.*s\\n",\n'
            "\t\t\tslen, (const char *)(branch_obj->buffer));\n"
            "\t}\n\n"
            "\treturn (ssize_t)length;\n"
            "}\n\n"
            "static ssize_t branch_show(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf)\n"
            "{\n"
            "\treturn branch_show_core(dev, attr, buf, PAGE_SIZE, 0);\n"
            "}\n\n"
            "static ssize_t tag_show_core(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf, size_t buf_size, int pretty)\n"
            "{\n"
            "\tint length = 0;\n"
            "\tint slen;\n\n"
            "\tstruct elliptic_shared_data_block *tag_obj =\n"
            "\t\telliptic_get_shared_obj(ELLIPTIC_OBJ_ID_TAG_INFO);\n\n"
            "\tif (!buf_size)\n"
            "\t\treturn 0;\n\n"
            "\tif (tag_obj == NULL) {\n"
            '\t\tEL_PRINT_E("tag_obj not found");\n'
            "\t\treturn 0;\n"
            "\t}\n\n"
            "\tif (tag_obj->size > PAGE_SIZE) {\n"
            '\t\tEL_PRINT_E("tag_obj->size > PAGE_SIZE");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n"
            "\tslen = (int)strnlen((const char *)(tag_obj->buffer),\n"
            "\t\t\t    tag_obj->size);\n"
            "\tif (pretty) {\n"
            '\t\tlength = scnprintf(buf, buf_size, "Tag: %.*s\\n",\n'
            "\t\t\tslen, (const char *)(tag_obj->buffer));\n"
            "\t} else {\n"
            '\t\tlength = scnprintf(buf, buf_size, "%.*s\\n",\n'
            "\t\t\tslen, (const char *)(tag_obj->buffer));\n"
            "\t}\n\n"
            "\treturn (ssize_t)length;\n"
            "}\n\n"
            "static ssize_t tag_show(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf)\n"
            "{\n"
            "\treturn tag_show_core(dev, attr, buf, PAGE_SIZE, 0);\n"
            "}\n\n"
            "static ssize_t cache_show(char *buf, size_t buf_size, int pretty)\n"
            "{\n"
            "\tstruct elliptic_system_configuration_parameters_cache *cache =\n"
            "\t\t\t\t&elliptic_system_configuration_cache;\n\n"
            "\tsize_t length = 0;\n\n"
            "\tif (!buf_size)\n"
            "\t\treturn 0;\n\n"
            '\tlength = scnprintf(buf, buf_size, "Cache:\\n");\n'
            '\tlength += scnprintf(buf + length, buf_size - length, "    mi:%d\\n",\n'
            "\t\t\t\t\t\tcache->microphone_index);\n"
            '\tlength += scnprintf(buf + length, buf_size - length, "    om:%d\\n",\n'
            "\t\t\t\t\t\tcache->operation_mode);\n"
            '\tlength += scnprintf(buf + length, buf_size - length, "   omf:%d\\n",\n'
            "\t\t\t\t\t\tcache->operation_mode_flags);\n"
            '\tlength += scnprintf(buf + length, buf_size - length, "    cs:%d\\n",\n'
            "\t\t\t\t\t\tcache->calibration_state);\n"
            '\tlength += scnprintf(buf + length, buf_size - length, "    cp:%d\\n",\n'
            "\t\t\t\t\t\tcache->calibration_profile);\n"
            '\tlength += scnprintf(buf + length, buf_size - length, "    ug:%d\\n",\n'
            "\t\t\t\t\t\tcache->ultrasound_gain);\n"
            '\tlength += scnprintf(buf + length, buf_size - length, "    ll:%d\\n",\n'
            "\t\t\t\t\t\tcache->log_level);\n"
            '\tlength += scnprintf(buf + length, buf_size - length, "    es:%d\\n",\n'
            "\t\t\t\t\t\tcache->engine_suspend);\n\n"
            "\treturn (ssize_t)length;\n"
            "}\n\n"
            "static ssize_t opmode_show(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf)\n"
            "{\n"
            "\tstruct elliptic_system_configuration_parameters_cache *cache =\n"
            "\t\t\t\t&elliptic_system_configuration_cache;\n\n"
            '\treturn scnprintf(buf, PAGE_SIZE, "%d\\n", cache->operation_mode);\n'
            "}\n\n"
            "static ssize_t opmode_flags_show(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf)\n"
            "{\n"
            "\tstruct elliptic_system_configuration_parameters_cache *cache =\n"
            "\t\t\t\t&elliptic_system_configuration_cache;\n\n"
            '\treturn scnprintf(buf, PAGE_SIZE, "%d\\n",\n'
            "\t\t\t\t\tcache->operation_mode_flags);\n"
            "}\n\n"
            "static ssize_t driver_version_show(char *buf, size_t buf_size)\n"
            "{\n"
            "\tif (!buf_size)\n"
            "\t\treturn 0;\n\n"
            '\treturn (ssize_t)scnprintf(buf, buf_size, "Driver version: %s-%s (%s)\\n",\n'
            "\t\t\t\tbuild_name, build_number, build_source_version);\n"
            "}\n\n"
            "static ssize_t state_show(struct kobject *dev,\n"
            "\tstruct kobj_attribute *attr, char *buf)\n"
            "{\n"
            "\tsize_t length = 0;\n"
            "\tssize_t ret;\n\n"
            "\tret = driver_version_show(buf + length, PAGE_SIZE - length);\n"
            "\tif (ret > 0)\n"
            "\t\tlength += (size_t)ret;\n"
            "\tif (length < PAGE_SIZE) {\n"
            "\t\tret = version_show_core(dev, attr, buf + length, PAGE_SIZE - length, 1);\n"
            "\t\tif (ret > 0)\n"
            "\t\t\tlength += (size_t)ret;\n"
            "\t}\n"
            "\tif (length < PAGE_SIZE) {\n"
            "\t\tret = branch_show_core(dev, attr, buf + length, PAGE_SIZE - length, 1);\n"
            "\t\tif (ret > 0)\n"
            "\t\t\tlength += (size_t)ret;\n"
            "\t}\n"
            "\tif (length < PAGE_SIZE) {\n"
            "\t\tret = tag_show_core(dev, attr, buf + length, PAGE_SIZE - length, 1);\n"
            "\t\tif (ret > 0)\n"
            "\t\t\tlength += (size_t)ret;\n"
            "\t}\n"
            "\tif (length < PAGE_SIZE) {\n"
            "\t\tret = calibration_show_core(dev, attr, buf + length, PAGE_SIZE - length, 1);\n"
            "\t\tif (ret > 0)\n"
            "\t\t\tlength += (size_t)ret;\n"
            "\t}\n"
            "\tif (length < PAGE_SIZE) {\n"
            "\t\tret = calibration_v2_show_core(dev, attr, buf + length, PAGE_SIZE - length, 1);\n"
            "\t\tif (ret > 0)\n"
            "\t\t\tlength += (size_t)ret;\n"
            "\t}\n"
            "\tif (length < PAGE_SIZE) {\n"
            "\t\tret = diagnostics_show_core(dev, attr, buf + length, PAGE_SIZE - length, 1);\n"
            "\t\tif (ret > 0)\n"
            "\t\t\tlength += (size_t)ret;\n"
            "\t}\n"
            "\tif (length < PAGE_SIZE) {\n"
            "\t\tret = ml_show_core(dev, attr, buf + length, PAGE_SIZE - length, 1);\n"
            "\t\tif (ret > 0)\n"
            "\t\t\tlength += (size_t)ret;\n"
            "\t}\n"
            "\tif (length < PAGE_SIZE) {\n"
            "\t\tret = cache_show(buf + length, PAGE_SIZE - length, 1);\n"
            "\t\tif (ret > 0)\n"
            "\t\t\tlength += (size_t)ret;\n"
            "\t}\n"
            "\treturn (ssize_t)length;\n"
            "}"
        )
        assert old in txt, "Anchor calibration_show_core..state_show not found in elliptic_sysfs.c"
        return txt.replace(old, new, 1)

    el_sysfs_path = os.path.join(kroot, "techpack/audio/dsp/elliptic/elliptic_sysfs.c")
    if os.path.exists(el_sysfs_path):
        patch_file(el_sysfs_path, "elliptic_sysfs.c scnprintf/size/bounds fixes", _elliptic_sysfs)

    def _elliptic_mixer(txt: str) -> str:
        marker = "/* COS17_ELLIPTIC_MIXER_FIX */"
        if marker in txt:
            return txt
        get_old = (
            "\tmemcpy(caldata, (uint8_t *)&elliptic_engine_calibration_data_cache,\n"
            "\t\tmax_size);\n"
            "\treturn copied;\n"
            "}\n\n"
            "int get_elliptic_calibration_v2_data(uint8_t *caldata, uint32_t max_size)\n"
            "{\n"
            "\tuint32_t copied;\n\n"
            "\tcopied = ELLIPTIC_CALIBRATION_V2_DATA_SIZE;\n"
            "\tif (max_size < ELLIPTIC_CALIBRATION_V2_DATA_SIZE) {\n"
            "\t\tcopied = max_size;\n"
            '\t\tEL_PRINT_D("size mismatch : %u vs %u",\n'
            "\t\t\t(uint32_t)ELLIPTIC_CALIBRATION_V2_DATA_SIZE, max_size);\n"
            "\t}\n\n"
            "\tmemcpy(caldata, (uint8_t *)&elliptic_engine_calibration_v2_data_cache,\n"
            "\t\tmax_size);\n"
            "\treturn copied;\n"
            "}\n\n"
            "int get_elliptic_diagnostics_data(uint8_t *diagdata, uint32_t max_size)\n"
            "{\n"
            "\tuint32_t copied;\n\n"
            "\tcopied = ELLIPTIC_DIAGNOSTICS_DATA_SIZE;\n"
            "\tif (max_size < ELLIPTIC_DIAGNOSTICS_DATA_SIZE) {\n"
            "\t\tcopied = max_size;\n"
            '\t\tEL_PRINT_D("size mismatch : %u vs %u",\n'
            "\t\t\t(uint32_t)ELLIPTIC_DIAGNOSTICS_DATA_SIZE, max_size);\n"
            "\t}\n\n"
            "\tmemcpy(diagdata, (uint8_t *)&elliptic_engine_diagnostics_data_cache,\n"
            "\t\tmax_size);"
        )
        get_new = (
            f"\tmemcpy(caldata, (uint8_t *)&elliptic_engine_calibration_data_cache, {marker}\n"
            "\t\tcopied);\n"
            "\treturn copied;\n"
            "}\n\n"
            "int get_elliptic_calibration_v2_data(uint8_t *caldata, uint32_t max_size)\n"
            "{\n"
            "\tuint32_t copied;\n\n"
            "\tcopied = ELLIPTIC_CALIBRATION_V2_DATA_SIZE;\n"
            "\tif (max_size < ELLIPTIC_CALIBRATION_V2_DATA_SIZE) {\n"
            "\t\tcopied = max_size;\n"
            '\t\tEL_PRINT_D("size mismatch : %u vs %u",\n'
            "\t\t\t(uint32_t)ELLIPTIC_CALIBRATION_V2_DATA_SIZE, max_size);\n"
            "\t}\n\n"
            "\tmemcpy(caldata, (uint8_t *)&elliptic_engine_calibration_v2_data_cache,\n"
            "\t\tcopied);\n"
            "\treturn copied;\n"
            "}\n\n"
            "int get_elliptic_diagnostics_data(uint8_t *diagdata, uint32_t max_size)\n"
            "{\n"
            "\tuint32_t copied;\n\n"
            "\tcopied = ELLIPTIC_DIAGNOSTICS_DATA_SIZE;\n"
            "\tif (max_size < ELLIPTIC_DIAGNOSTICS_DATA_SIZE) {\n"
            "\t\tcopied = max_size;\n"
            '\t\tEL_PRINT_D("size mismatch : %u vs %u",\n'
            "\t\t\t(uint32_t)ELLIPTIC_DIAGNOSTICS_DATA_SIZE, max_size);\n"
            "\t}\n\n"
            "\tmemcpy(diagdata, (uint8_t *)&elliptic_engine_diagnostics_data_cache,\n"
            "\t\tcopied);"
        )
        assert get_old in txt, "Anchor get_elliptic_*_data not found in elliptic_mixer_controls.c"
        txt = txt.replace(get_old, get_new, 1)

        rx_old = (
            '\tEL_PRINT_E("ultrasound_rx_port: enable=%d ret=%d",\n'
            "\t\tultrasound_tx_port_cache, ret);\n\n"
            "\treturn 0;\n"
            "}"
        )
        rx_new = (
            '\tEL_PRINT_E("ultrasound_rx_port: enable=%d ret=%d",\n'
            "\t\tultrasound_rx_port_cache, ret);\n\n"
            "\treturn ret;\n"
            "}"
        )
        assert rx_old in txt, "Anchor elliptic_ultrasound_rx_port_set not found in elliptic_mixer_controls.c"
        return txt.replace(rx_old, rx_new, 1)

    el_mix_path = os.path.join(kroot, "techpack/audio/dsp/elliptic/elliptic_mixer_controls.c")
    if os.path.exists(el_mix_path):
        patch_file(el_mix_path, "elliptic_mixer_controls.c OOB memcpy & rx_port ret fix", _elliptic_mixer)

    def _apr_elliptic(txt: str) -> str:
        marker = "/* COS17_APR_ELLIPTIC_FIX */"
        if marker in txt:
            return txt
        afe_old = (
            "\tu8 *packed_param_data = NULL;\n"
            "\tint packed_data_size = sizeof(union param_hdrs) + length;\n"
            "\tint ret = 0;\n\n"
            '\tpr_debug("[ELUS]: inside %s\\n", __func__);'
        )
        afe_new = (
            "\tu8 *packed_param_data = NULL;\n"
            "\tint packed_data_size = 0;\n"
            "\tint ret = 0;\n\n"
            '\tpr_debug("[ELUS]: inside %s\\n", __func__);\n\n'
            f"\tif (!prot_config || !length || length > (64 * 1024)) {{ {marker}\n"
            "\t\treturn -EINVAL;\n"
            "\t}\n"
            "\tpacked_data_size = sizeof(union param_hdrs) + length;"
        )
        assert afe_old in txt, "Anchor afe_set_parameter not found in apr_elliptic.c"
        txt = txt.replace(afe_old, afe_new, 1)

        msg_old = (
            "\t\tdata_block =\n"
            "\t\telliptic_get_shared_obj(\n"
            "\t\t\tELLIPTIC_OBJ_ID_VERSION_INFO);\n"
            "\t\tcopy_size = min_t(size_t, data_block->size,"
        )
        msg_new = (
            "\t\tdata_block =\n"
            "\t\telliptic_get_shared_obj(\n"
            "\t\t\tELLIPTIC_OBJ_ID_VERSION_INFO);\n"
            "\t\tif (!data_block || !data_block->buffer)\n"
            "\t\t\treturn -EINVAL;\n"
            "\t\tcopy_size = min_t(size_t, data_block->size,"
        )
        assert msg_old in txt, "Anchor process_version_msg not found in apr_elliptic.c"
        txt = txt.replace(msg_old, msg_new, 1)

        br_old = (
            "\t\tdata_block =\n"
            "\t\telliptic_get_shared_obj(\n"
            "\t\t\tELLIPTIC_OBJ_ID_BRANCH_INFO);\n"
            "\t\tcopy_size = min_t(size_t, data_block->size,\n"
            "\t\t\t(size_t)ELLIPTIC_BRANCH_INFO_MAX_SIZE);"
        )
        br_new = (
            "\t\tdata_block =\n"
            "\t\telliptic_get_shared_obj(\n"
            "\t\t\tELLIPTIC_OBJ_ID_BRANCH_INFO);\n"
            "\t\tif (!data_block || !data_block->buffer)\n"
            "\t\t\treturn -EINVAL;\n"
            "\t\tcopy_size = min_t(size_t, data_block->size,\n"
            "\t\t\tmin_t(size_t, payload_size,\n"
            "\t\t\t      (size_t)ELLIPTIC_BRANCH_INFO_MAX_SIZE));"
        )
        assert br_old in txt, "Anchor process_branch_msg not found in apr_elliptic.c"
        txt = txt.replace(br_old, br_new, 1)

        tag_old = (
            "\t\tdata_block =\n"
            "\t\telliptic_get_shared_obj(\n"
            "\t\t\tELLIPTIC_OBJ_ID_TAG_INFO);\n"
            "\t\tcopy_size = min_t(size_t, data_block->size,"
        )
        tag_new = (
            "\t\tdata_block =\n"
            "\t\telliptic_get_shared_obj(\n"
            "\t\t\tELLIPTIC_OBJ_ID_TAG_INFO);\n"
            "\t\tif (!data_block || !data_block->buffer)\n"
            "\t\t\treturn -EINVAL;\n"
            "\t\tcopy_size = min_t(size_t, data_block->size,"
        )
        assert tag_old in txt, "Anchor process_tag_msg not found in apr_elliptic.c"
        txt = txt.replace(tag_old, tag_new, 1)

        for obj_id in (
            "ELLIPTIC_OBJ_ID_CALIBRATION_DATA",
            "ELLIPTIC_OBJ_ID_CALIBRATION_V2_DATA",
            "ELLIPTIC_OBJ_ID_ML_DATA",
            "ELLIPTIC_OBJ_ID_DIAGNOSTICS_DATA",
        ):
            o_old = (
                "\t\tdata_block = elliptic_get_shared_obj(\n"
                f"\t\t\t{obj_id});\n"
                "\t\tcopy_size = min_t(size_t, data_block->size,"
            )
            o_new = (
                "\t\tdata_block = elliptic_get_shared_obj(\n"
                f"\t\t\t{obj_id});\n"
                "\t\tif (!data_block || !data_block->buffer)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tcopy_size = min_t(size_t, data_block->size,"
            )
            assert o_old in txt, f"Anchor {obj_id} not found in apr_elliptic.c"
            txt = txt.replace(o_old, o_new, 1)
        return txt

    el_apr_path = os.path.join(kroot, "techpack/audio/dsp/apr_elliptic.c")
    if os.path.exists(el_apr_path):
        patch_file(el_apr_path, "apr_elliptic.c bounds & NULL data_block fixes", _apr_elliptic)

    def _elliptic_us_io(txt: str) -> str:
        marker = "/* COS17_ELLIPTIC_US_IO_FIX */"
        if marker in txt:
            return txt
        old = (
            "\telliptic_userspace_major = MAJOR(device_number);\n\n"
            "\tdevice_number = MKDEV(elliptic_userspace_major, 0);\n"
            "\tdevice = device_create(\n"
            "\t\telliptic_class, NULL, device_number,\n"
            "\t\tNULL, USERSPACE_IO_DEVICE_NAME);\n\n"
            "\tif (IS_ERR(device)) {\n"
            "\t\tunregister_chrdev(\n"
            "\t\t\telliptic_userspace_major, USERSPACE_IO_DEVICE_NAME);\n"
            '\t\tpr_err("Failed to create the device\\n");\n'
            "\t\treturn PTR_ERR(device);\n"
            "\t}\n\n"
            "\tcdev_init(&io_device.cdev, &elliptic_userspace_fops);\n"
            "\tio_device.cdev.owner = THIS_MODULE;\n"
            "\terr = cdev_add(&io_device.cdev, device_number, 1);\n"
            "\tif (err) {\n"
            '\t\tEL_PRINT_W("error %d while trying to add %s%d",\n'
            "\t\t\terr, ELLIPTIC_DEVICENAME, 0);\n"
            "\t\treturn err;\n"
            "\t}\n\n"
            "\tsema_init(&io_device.sem, 1);\n"
            "\treturn 0;"
        )
        new = (
            f"\tsema_init(&io_device.sem, 1); {marker}\n"
            "\telliptic_userspace_major = MAJOR(device_number);\n\n"
            "\tdevice_number = MKDEV(elliptic_userspace_major, 0);\n"
            "\tcdev_init(&io_device.cdev, &elliptic_userspace_fops);\n"
            "\tio_device.cdev.owner = THIS_MODULE;\n"
            "\terr = cdev_add(&io_device.cdev, device_number, 1);\n"
            "\tif (err) {\n"
            "\t\tunregister_chrdev_region(device_number, 1);\n"
            '\t\tEL_PRINT_W("error %d while trying to add %s%d",\n'
            "\t\t\terr, ELLIPTIC_DEVICENAME, 0);\n"
            "\t\treturn err;\n"
            "\t}\n\n"
            "\tdevice = device_create(\n"
            "\t\telliptic_class, NULL, device_number,\n"
            "\t\tNULL, USERSPACE_IO_DEVICE_NAME);\n\n"
            "\tif (IS_ERR(device)) {\n"
            "\t\tcdev_del(&io_device.cdev);\n"
            "\t\tunregister_chrdev_region(device_number, 1);\n"
            '\t\tpr_err("Failed to create the device\\n");\n'
            "\t\treturn PTR_ERR(device);\n"
            "\t}\n\n"
            "\treturn 0;"
        )
        assert old in txt, "Anchor elliptic_userspace_io_driver_init not found"
        return txt.replace(old, new, 1)

    el_usio_path = os.path.join(kroot, "techpack/audio/dsp/elliptic/io_modules/userspace/elliptic_data_userspace_io.c")
    if os.path.exists(el_usio_path):
        patch_file(el_usio_path, "elliptic_data_userspace_io.c init order fix", _elliptic_us_io)

    def _elliptic_us_ctrl(txt: str) -> str:
        marker = "/* COS17_ELLIPTIC_US_CTRL_FIX */"
        if marker in txt:
            return txt
        init_old = (
            "\telliptic_userspace_ctrl_major = MAJOR(device_number);\n\n"
            "\tdevice_number = MKDEV(elliptic_userspace_ctrl_major, 0);\n"
            "\tdevice = device_create(\n"
            "\t\telliptic_class, NULL, device_number,\n"
            "\t\tNULL, USERSPACE_CTRL_IO_DEVICE_NAME);\n\n"
            "\tif (IS_ERR(device)) {\n"
            "\t\tunregister_chrdev(\n"
            "\t\t\telliptic_userspace_ctrl_major,\n"
            "\t\t\tUSERSPACE_CTRL_IO_DEVICE_NAME);\n"
            '\t\tEL_PRINT_E("Failed to create the device\\n");\n'
            "\t\treturn PTR_ERR(device);\n"
            "\t}\n\n"
            "\tcdev_init(&ctrl_device.cdev, &elliptic_userspace_ctrl_fops);\n"
            "\tctrl_device.cdev.owner = THIS_MODULE;\n"
            "\terr = cdev_add(&ctrl_device.cdev, device_number, 1);\n"
            "\tif (err) {\n"
            '\t\tEL_PRINT_W("error %d while trying to add %s%d",\n'
            "\t\t\terr, ELLIPTIC_DEVICENAME, 0);\n"
            "\t\treturn err;\n"
            "\t}\n\n"
            "\tsema_init(&ctrl_device.sem, 1);\n"
            "\tmutex_init(&ctrl_device.data_lock);\n"
            "\tinit_waitqueue_head(&ctrl_device.data_available);\n"
            "\treturn 0;"
        )
        init_new = (
            f"\tsema_init(&ctrl_device.sem, 1); {marker}\n"
            "\tmutex_init(&ctrl_device.data_lock);\n"
            "\tinit_waitqueue_head(&ctrl_device.data_available);\n"
            "\telliptic_userspace_ctrl_major = MAJOR(device_number);\n\n"
            "\tdevice_number = MKDEV(elliptic_userspace_ctrl_major, 0);\n"
            "\tcdev_init(&ctrl_device.cdev, &elliptic_userspace_ctrl_fops);\n"
            "\tctrl_device.cdev.owner = THIS_MODULE;\n"
            "\terr = cdev_add(&ctrl_device.cdev, device_number, 1);\n"
            "\tif (err) {\n"
            "\t\tunregister_chrdev_region(device_number, 1);\n"
            '\t\tEL_PRINT_W("error %d while trying to add %s%d",\n'
            "\t\t\terr, ELLIPTIC_DEVICENAME, 0);\n"
            "\t\treturn err;\n"
            "\t}\n\n"
            "\tdevice = device_create(\n"
            "\t\telliptic_class, NULL, device_number,\n"
            "\t\tNULL, USERSPACE_CTRL_IO_DEVICE_NAME);\n\n"
            "\tif (IS_ERR(device)) {\n"
            "\t\tcdev_del(&ctrl_device.cdev);\n"
            "\t\tunregister_chrdev_region(device_number, 1);\n"
            '\t\tEL_PRINT_E("Failed to create the device\\n");\n'
            "\t\treturn PTR_ERR(device);\n"
            "\t}\n\n"
            "\treturn 0;"
        )
        assert init_old in txt, "Anchor elliptic_userspace_ctrl_driver_init not found"
        txt = txt.replace(init_old, init_new, 1)

        wake_old = (
            "\tmemcpy(pong_buffer, data, data_size);\n"
            "\twake_up_interruptible(&ctrl_device.data_available);\n"
            "\tatomic_set(&ctrl_device.data_state, 1);\n"
            "\tmutex_unlock(&ctrl_device.data_lock);"
        )
        wake_new = (
            "\tmemcpy(pong_buffer, data, data_size);\n"
            "\tatomic_set(&ctrl_device.data_state, 1);\n"
            "\tmutex_unlock(&ctrl_device.data_lock);\n"
            "\twake_up_interruptible(&ctrl_device.data_available);"
        )
        assert wake_old in txt, "Anchor elliptic_userspace_ctrl_write wakeup not found"
        return txt.replace(wake_old, wake_new, 1)

    el_usctrl_path = os.path.join(kroot, "techpack/audio/dsp/elliptic/io_modules/userspace/elliptic_data_userspace_ctrl.c")
    if os.path.exists(el_usctrl_path):
        patch_file(el_usctrl_path, "elliptic_data_userspace_ctrl.c init & wakeup race fix", _elliptic_us_ctrl)

    # 17. drivers/input/misc/aw8622x_haptic/{aw8622x.c,aw8624.c}:
    #     fix off-by-one and missing upper-bound checks on seq[] / loop[] sysfs writes
    def _aw8622x_seq(txt: str) -> str:
        marker = "/* COS17_AW8622X_SEQ_FIX */"
        if marker in txt:
            return txt
        seq_old = (
            '\tif (sscanf(buf, "%x %x", &databuf[0], &databuf[1]) == 2) {\n'
            "\t\tif (databuf[0] > AW8622X_SEQUENCER_SIZE) {"
        )
        seq_new = (
            f'\tif (sscanf(buf, "%x %x", &databuf[0], &databuf[1]) == 2) {{ {marker}\n'
            "\t\tif (databuf[0] >= AW8622X_SEQUENCER_SIZE) {"
        )
        assert seq_old in txt, "Anchor aw8622x_seq_store not found in aw8622x.c"
        txt = txt.replace(seq_old, seq_new, 1)

        loop_old = (
            '\tif (sscanf(buf, "%x %x", &databuf[0], &databuf[1]) == 2) {\n'
            '\t\taw_dev_err(aw8622x->dev, "%s: seq%d loop=0x%02X\\n", __func__,\n'
            "\t\t\t    databuf[0], databuf[1]);\n"
            "\t\tmutex_lock(&aw8622x->lock);"
        )
        loop_new = (
            '\tif (sscanf(buf, "%x %x", &databuf[0], &databuf[1]) == 2) {\n'
            "\t\tif (databuf[0] >= AW8622X_SEQUENCER_SIZE) {\n"
            '\t\t\taw_dev_err(aw8622x->dev, "%s input value out of range\\n",\n'
            "\t\t\t\t   __func__);\n"
            "\t\t\treturn count;\n"
            "\t\t}\n"
            '\t\taw_dev_err(aw8622x->dev, "%s: seq%d loop=0x%02X\\n", __func__,\n'
            "\t\t\t    databuf[0], databuf[1]);\n"
            "\t\tmutex_lock(&aw8622x->lock);"
        )
        assert loop_old in txt, "Anchor aw8622x_loop_store not found in aw8622x.c"
        return txt.replace(loop_old, loop_new, 1)

    aw8622x_path = os.path.join(kroot, "drivers/input/misc/aw8622x_haptic/aw8622x.c")
    if os.path.exists(aw8622x_path):
        patch_file(aw8622x_path, "aw8622x.c seq/loop bounds check fix", _aw8622x_seq)

    def _aw8624_seq(txt: str) -> str:
        marker = "/* COS17_AW8624_SEQ_FIX */"
        if marker in txt:
            return txt
        seq_old = (
            '\tif (2 == sscanf(buf, "%x %x", &databuf[0], &databuf[1])) {\n'
            '\t\tpr_debug("%s: seq%d=0x%x\\n", __FUNCTION__, databuf[0],\n'
            "\t\t\t databuf[1]);\n"
            "\t\tmutex_lock(&aw8624->lock);"
        )
        seq_new = (
            f'\tif (2 == sscanf(buf, "%x %x", &databuf[0], &databuf[1])) {{ {marker}\n'
            "\t\tif (databuf[0] >= AW8624_SEQUENCER_SIZE)\n"
            "\t\t\treturn count;\n"
            '\t\tpr_debug("%s: seq%d=0x%x\\n", __FUNCTION__, databuf[0],\n'
            "\t\t\t databuf[1]);\n"
            "\t\tmutex_lock(&aw8624->lock);"
        )
        assert seq_old in txt, "Anchor aw8624_seq_store not found in aw8624.c"
        txt = txt.replace(seq_old, seq_new, 1)

        loop_old = (
            '\tif (2 == sscanf(buf, "%x %x", &databuf[0], &databuf[1])) {\n'
            '\t\tpr_debug("%s: seq%d loop=0x%x\\n", __FUNCTION__, databuf[0],\n'
            "\t\t\t databuf[1]);\n"
            "\t\tmutex_lock(&aw8624->lock);"
        )
        loop_new = (
            '\tif (2 == sscanf(buf, "%x %x", &databuf[0], &databuf[1])) {\n'
            "\t\tif (databuf[0] >= AW8624_SEQUENCER_SIZE)\n"
            "\t\t\treturn count;\n"
            '\t\tpr_debug("%s: seq%d loop=0x%x\\n", __FUNCTION__, databuf[0],\n'
            "\t\t\t databuf[1]);\n"
            "\t\tmutex_lock(&aw8624->lock);"
        )
        assert loop_old in txt, "Anchor aw8624_loop_store not found in aw8624.c"
        return txt.replace(loop_old, loop_new, 1)

    if os.path.exists(aw8624_path):
        patch_file(aw8624_path, "aw8624.c seq/loop bounds check fix", _aw8624_seq)

    # 18. techpack/display/msm/mi_disp/mi_disp_file.c:
    #     fix u32 recv_len signedness check & error-log bug in mi_disp_ioctl_read_dsi_cmd
    #     (tx_len/rx_len 64KB bounds are already applied by _midisp_file above)
    def _midisp_dsi_cmd(txt: str) -> str:
        marker = "/* COS17_MIDISP_DSI_CMD_FIX */"
        if marker in txt:
            return txt
        decl_old = (
            "\tu32 recv_buf_len;\n"
            "\tu32 recv_len;"
        )
        decl_new = (
            "\tu32 recv_buf_len;\n"
            f"\tint recv_len; {marker}"
        )
        assert decl_old in txt, "Anchor recv_len decl not found in mi_disp_file.c"
        txt = txt.replace(decl_old, decl_new, 1)

        chk_old = (
            "\t\t\trecv_len = mi_dsi_display_read_dsi_cmd(dd_ptr->display, &ctl);\n"
            "\t\t\tif (recv_len <= 0 || recv_len != ctl.rx_len) {\n"
            '\t\t\t\tDISP_ERROR("read dsi cmd transfer failed rc = %d\\n", ret);'
        )
        chk_new = (
            "\t\t\trecv_len = mi_dsi_display_read_dsi_cmd(dd_ptr->display, &ctl);\n"
            "\t\t\tif (recv_len <= 0 || recv_len != (int)ctl.rx_len) {\n"
            '\t\t\t\tDISP_ERROR("read dsi cmd transfer failed rc = %d\\n", recv_len);'
        )
        assert chk_old in txt, "Anchor recv_len check not found in mi_disp_file.c"
        return txt.replace(chk_old, chk_new, 1)

    if os.path.exists(midisp_file_path):
        patch_file(midisp_file_path, "mi_disp_file.c DSI cmd recv_len sign/log fix", _midisp_dsi_cmd)

    # 19. drivers/input/fingerprint/goodix_fod/gf_spi.c:
    #     fix open mutex deadlock & users > 0 GPIO free, release NULL/underflow,
    #     disable_regulator_3V0 NULL deref, and input_unregister_device double-free
    def _goodix_fod_spi(txt: str) -> str:
        marker = "/* COS17_GOODIX_FOD_SPI_FIX */"
        if marker in txt:
            return txt
        vreg_old = (
            "static int disable_regulator_3V0(struct regulator *vreg);\n"
            "static int enable_regulator_3V0(struct device *dev,struct regulator **pp_vreg);\n\n"
            "static int disable_regulator_3V0(struct regulator *vreg)\n"
            "{\n"
            "\tdevm_regulator_put(vreg);\n"
            "\tvreg = NULL;\n"
            "\treturn 0;\n"
            "}"
        )
        vreg_new = (
            f"static int disable_regulator_3V0(struct regulator **pp_vreg); {marker}\n"
            "static int enable_regulator_3V0(struct device *dev,struct regulator **pp_vreg);\n\n"
            "static int disable_regulator_3V0(struct regulator **pp_vreg)\n"
            "{\n"
            "\tif (!pp_vreg || IS_ERR_OR_NULL(*pp_vreg))\n"
            "\t\treturn 0;\n"
            "\tregulator_disable(*pp_vreg);\n"
            "\tdevm_regulator_put(*pp_vreg);\n"
            "\t*pp_vreg = NULL;\n"
            "\treturn 0;\n"
            "}"
        )
        assert vreg_old in txt, "Anchor disable_regulator_3V0 not found in gf_spi.c"
        txt = txt.replace(vreg_old, vreg_new, 1)

        open_old = (
            "\tif (status == 0) {\n\n"
            "#ifdef GF_PW_CTL\n"
            '\t\trc = gpio_request(gf_dev->pwr_gpio, "goodix_pwr");\n\n'
            "\t\tif (rc) {\n"
            "\t\t\tdev_err(&gf_dev->spi->dev,\n"
            '\t\t\t\t"Failed to request PWR GPIO. rc = %d\\n", rc);\n'
            "\t\t\tmutex_unlock(&device_list_lock);\n"
            "\t\t\terr = -EPERM;\n"
            "\t\t\tgoto open_error1;\n"
            "\t\t}\n"
            "#endif\n"
            '\t\trc = gpio_request(gf_dev->reset_gpio, "gpio-reset");\n\n'
            "\t\tif (rc) {\n"
            "\t\t\tdev_err(&gf_dev->spi->dev,\n"
            '\t\t\t\t"Failed to request RESET GPIO. rc = %d\\n", rc);\n'
            "\t\t\tmutex_unlock(&device_list_lock);\n"
            "\t\t\terr = -EPERM;\n"
            "\t\t\tgoto open_error1;\n"
            "\t\t} else {\n"
            '\t\t\tdev_err(&gf_dev->spi->dev, "requestd RESET GPIO = %d\\n",\n'
            "\t\t\t\tgf_dev->reset_gpio);\n"
            "\t\t\tgpio_direction_output(gf_dev->reset_gpio, 0);\n"
            "\t\t}\n"
            '\t\trc = gpio_request(gf_dev->irq_gpio, "gpio-irq");\n\n'
            "\t\tif (rc) {\n"
            "\t\t\tdev_err(&gf_dev->spi->dev,\n"
            '\t\t\t\t"Failed to request IRQ GPIO %d . rc = %d\\n",\n'
            "\t\t\t\tgf_dev->irq_gpio, rc);\n"
            "\t\t\tmutex_unlock(&device_list_lock);\n"
            "\t\t\terr = -EPERM;\n"
            "\t\t\tgoto open_error2;\n"
            "\t\t}\n\n"
            "\t\tgpio_direction_input(gf_dev->irq_gpio);\n"
            "\t\trc = request_threaded_irq(gf_dev->irq, NULL, gf_irq,\n"
            "\t\t\t\t\t  IRQF_TRIGGER_RISING | IRQF_ONESHOT,\n"
            '\t\t\t\t\t  "gf", gf_dev);\n\n'
            "\t\tif (!rc) {\n"
            "\t\t\tenable_irq_wake(gf_dev->irq);\n"
            "\t\t\tgf_dev->irq_enabled = 1;\n"
            "\t\t\tgf_disable_irq(gf_dev);\n"
            "\t\t} else {\n"
            "\t\t\terr = -EPERM;\n"
            "\t\t\tgoto open_error3;\n"
            "\t\t}\n\n"
            "\t\tgf_dev->users++;\n"
            "\t\tfilp->private_data = gf_dev;\n"
            "\t\tnonseekable_open(inode, filp);\n"
            '\t\tpr_debug("Succeed to open device. irq = %d\\n", gf_dev->irq);\n'
            "\t} else {\n"
            '\t\tpr_debug("No device for minor %d\\n", iminor(inode));\n'
            "\t}\n\n"
            "\tmutex_unlock(&device_list_lock);\n"
            "\treturn status;\n"
            "open_error3:\n"
            "\tgpio_free(gf_dev->irq_gpio);\n"
            "open_error2:\n"
            "\tgpio_free(gf_dev->reset_gpio);\n"
            "open_error1:\n"
            "\treturn err;"
        )
        open_new = (
            "\tif (status == 0) {\n"
            "\t\tif (gf_dev->users == 0) {\n"
            "#ifdef GF_PW_CTL\n"
            '\t\t\trc = gpio_request(gf_dev->pwr_gpio, "goodix_pwr");\n'
            "\t\t\tif (rc) {\n"
            "\t\t\t\tdev_err(&gf_dev->spi->dev,\n"
            '\t\t\t\t\t"Failed to request PWR GPIO. rc = %d\\n", rc);\n'
            "\t\t\t\terr = -EPERM;\n"
            "\t\t\t\tgoto open_error0;\n"
            "\t\t\t}\n"
            "#endif\n"
            '\t\t\trc = gpio_request(gf_dev->reset_gpio, "gpio-reset");\n'
            "\t\t\tif (rc) {\n"
            "\t\t\t\tdev_err(&gf_dev->spi->dev,\n"
            '\t\t\t\t\t"Failed to request RESET GPIO. rc = %d\\n", rc);\n'
            "\t\t\t\terr = -EPERM;\n"
            "\t\t\t\tgoto open_error1;\n"
            "\t\t\t} else {\n"
            '\t\t\t\tdev_err(&gf_dev->spi->dev, "requestd RESET GPIO = %d\\n",\n'
            "\t\t\t\t\tgf_dev->reset_gpio);\n"
            "\t\t\t\tgpio_direction_output(gf_dev->reset_gpio, 0);\n"
            "\t\t\t}\n"
            '\t\t\trc = gpio_request(gf_dev->irq_gpio, "gpio-irq");\n'
            "\t\t\tif (rc) {\n"
            "\t\t\t\tdev_err(&gf_dev->spi->dev,\n"
            '\t\t\t\t\t"Failed to request IRQ GPIO %d . rc = %d\\n",\n'
            "\t\t\t\t\tgf_dev->irq_gpio, rc);\n"
            "\t\t\t\terr = -EPERM;\n"
            "\t\t\t\tgoto open_error2;\n"
            "\t\t\t}\n\n"
            "\t\t\tgpio_direction_input(gf_dev->irq_gpio);\n"
            "\t\t\trc = request_threaded_irq(gf_dev->irq, NULL, gf_irq,\n"
            "\t\t\t\t\t\t  IRQF_TRIGGER_RISING | IRQF_ONESHOT,\n"
            '\t\t\t\t\t\t  "gf", gf_dev);\n'
            "\t\t\tif (!rc) {\n"
            "\t\t\t\tenable_irq_wake(gf_dev->irq);\n"
            "\t\t\t\tgf_dev->irq_enabled = 1;\n"
            "\t\t\t\tgf_disable_irq(gf_dev);\n"
            "\t\t\t} else {\n"
            "\t\t\t\terr = -EPERM;\n"
            "\t\t\t\tgoto open_error3;\n"
            "\t\t\t}\n"
            "\t\t}\n\n"
            "\t\tgf_dev->users++;\n"
            "\t\tfilp->private_data = gf_dev;\n"
            "\t\tnonseekable_open(inode, filp);\n"
            '\t\tpr_debug("Succeed to open device. irq = %d\\n", gf_dev->irq);\n'
            "\t} else {\n"
            '\t\tpr_debug("No device for minor %d\\n", iminor(inode));\n'
            "\t}\n\n"
            "\tmutex_unlock(&device_list_lock);\n"
            "\treturn status;\n"
            "open_error3:\n"
            "\tgpio_free(gf_dev->irq_gpio);\n"
            "open_error2:\n"
            "\tgpio_free(gf_dev->reset_gpio);\n"
            "open_error1:\n"
            "#ifdef GF_PW_CTL\n"
            "\tgpio_free(gf_dev->pwr_gpio);\n"
            "open_error0:\n"
            "#endif\n"
            "\tmutex_unlock(&device_list_lock);\n"
            "\treturn err;"
        )
        assert open_old in txt, "Anchor gf_open not found in gf_spi.c"
        txt = txt.replace(open_old, open_new, 1)

        rel_old = (
            "\tmutex_lock(&device_list_lock);\n"
            "\tgf_dev = filp->private_data;\n"
            "\tfilp->private_data = NULL;\n"
            "\t/*\n"
            "\t *Disable fp_vdd_vreg regulator\n"
            "\t */\n"
            "#ifdef CONFIG_FINGERPRINT_FP_VREG_CONTROL\n"
            '\tpr_info("disable fp_vdd_vreg!\\n");\n\n'
            "\tif (regulator_is_enabled(gf_dev->vreg)) {\n"
            "\t\tregulator_disable(gf_dev->vreg);\n"
            "\t\tregulator_put(gf_dev->vreg);\n"
            "\t\tgf_dev->vreg = NULL;\n"
            "\t}\n"
            "#endif\n"
            "\tgf_dev->users--;\n\n"
            "\tif (!gf_dev->users) {"
        )
        rel_new = (
            "\tmutex_lock(&device_list_lock);\n"
            "\tgf_dev = filp->private_data;\n"
            "\tfilp->private_data = NULL;\n"
            "\tif (!gf_dev) {\n"
            "\t\tmutex_unlock(&device_list_lock);\n"
            "\t\treturn -ENODEV;\n"
            "\t}\n"
            "\t/*\n"
            "\t *Disable fp_vdd_vreg regulator\n"
            "\t */\n"
            "#ifdef CONFIG_FINGERPRINT_FP_VREG_CONTROL\n"
            '\tpr_info("disable fp_vdd_vreg!\\n");\n\n'
            "\tif (regulator_is_enabled(gf_dev->vreg)) {\n"
            "\t\tregulator_disable(gf_dev->vreg);\n"
            "\t\tregulator_put(gf_dev->vreg);\n"
            "\t\tgf_dev->vreg = NULL;\n"
            "\t}\n"
            "#endif\n"
            "\tif (gf_dev->users > 0 && --gf_dev->users == 0) {"
        )
        assert rel_old in txt, "Anchor gf_release not found in gf_spi.c"
        txt = txt.replace(rel_old, rel_new, 1)

        prb_old = (
            "error_regulator:\n"
            "\tdisable_regulator_3V0(p_3v0_vreg);\n\n"
            "\tinput_unregister_device(gf_dev->input);\n"
            "error_input:\n\n"
            "\tif (gf_dev->input != NULL) {\n"
            "\t\tinput_free_device(gf_dev->input);\n"
            "\t}"
        )
        prb_new = (
            "error_regulator:\n"
            "\tdisable_regulator_3V0(&p_3v0_vreg);\n\n"
            "\tif (gf_dev->input != NULL) {\n"
            "\t\tinput_unregister_device(gf_dev->input);\n"
            "\t\tgf_dev->input = NULL;\n"
            "\t}\n"
            "error_input:\n\n"
            "\tif (gf_dev->input != NULL) {\n"
            "\t\tinput_free_device(gf_dev->input);\n"
            "\t\tgf_dev->input = NULL;\n"
            "\t}"
        )
        assert prb_old in txt, "Anchor gf_probe error_regulator not found in gf_spi.c"
        txt = txt.replace(prb_old, prb_new, 1)

        rem_old = (
            "\tdisable_regulator_3V0(p_3v0_vreg);\n"
            "\t/*wakeup_source_destroy(fp_wakelock);*/\n"
            "\twakeup_source_unregister(fp_wakelock);\n"
            "\tfp_wakelock = NULL;\n"
            "\t/* make sure ops on existing fds can abort cleanly */\n"
            "\tif (gf_dev->irq) {\n"
            "\t\tfree_irq(gf_dev->irq, gf_dev);\n"
            "\t}\n\n"
            "\tif (gf_dev->input != NULL) {\n"
            "\t\tinput_unregister_device(gf_dev->input);\n"
            "\t}\n\n"
            "\tinput_free_device(gf_dev->input);"
        )
        rem_new = (
            "\tdisable_regulator_3V0(&p_3v0_vreg);\n"
            "\t/*wakeup_source_destroy(fp_wakelock);*/\n"
            "\twakeup_source_unregister(fp_wakelock);\n"
            "\tfp_wakelock = NULL;\n"
            "\t/* make sure ops on existing fds can abort cleanly */\n"
            "\tif (gf_dev->irq) {\n"
            "\t\tfree_irq(gf_dev->irq, gf_dev);\n"
            "\t}\n\n"
            "\tif (gf_dev->input != NULL) {\n"
            "\t\tinput_unregister_device(gf_dev->input);\n"
            "\t\tgf_dev->input = NULL;\n"
            "\t}"
        )
        assert rem_old in txt, "Anchor gf_remove not found in gf_spi.c"
        return txt.replace(rem_old, rem_new, 1)

    gf_spi_path = os.path.join(kroot, "drivers/input/fingerprint/goodix_fod/gf_spi.c")
    if os.path.exists(gf_spi_path):
        patch_file(gf_spi_path, "goodix_fod gf_spi.c deadlock, vreg & input double-free fix", _goodix_fod_spi)

    # 20. drivers/input/touchscreen/goodix_9916/goodix_ts_core.c:
    #     fix 0666 procfs permissions (use 0440), validate tx/rx/used_size bounds, and clean up tp_data_dump
    def _goodix_procfs(txt: str) -> str:
        marker = "/* COS17_GOODIX_PROCFS_FIX */"
        if marker in txt:
            return txt
        raw_old = (
            "\trx = info->buff[0];\n"
            "\ttx = info->buff[1];\n"
            '\tseq_printf(m, "TX:%d  RX:%d\\n", tx, rx);'
        )
        raw_new = (
            "\trx = info->buff[0];\n"
            "\ttx = info->buff[1];\n"
            f"\tif (tx <= 0 || rx <= 0 || tx > 256 || rx > 256 || {marker}\n"
            "\t    (size_t)2 + (size_t)2 * tx * rx > ARRAY_SIZE(info->buff)) {\n"
            '\t\tts_err("Invalid rawdata dims tx=%d rx=%d", tx, rx);\n'
            "\t\tret = -EINVAL;\n"
            "\t\tgoto exit;\n"
            "\t}\n"
            '\tseq_printf(m, "TX:%d  RX:%d\\n", tx, rx);'
        )
        assert raw_old in txt, "Anchor rawdata_proc_show dims not found in goodix_ts_core.c"
        txt = txt.replace(raw_old, raw_new, 1)

        frm_old = (
            "\tret = cd->hw_ops->get_frame_data(cd, info);\n"
            "\tif (ret < 0 || info->used_size == 0)\n"
            "\t\tgoto exit;"
        )
        frm_new = (
            "\tret = cd->hw_ops->get_frame_data(cd, info);\n"
            "\tif (ret < 0 || info->used_size <= 0 ||\n"
            "\t    info->used_size > (int)ARRAY_SIZE(info->buff))\n"
            "\t\tgoto exit;"
        )
        assert frm_old in txt, "Anchor framedata_proc_show not found in goodix_ts_core.c"
        txt = txt.replace(frm_old, frm_new, 1)

        proc_old = (
            "static void goodix_ts_procfs_init(struct goodix_ts_core *core_data)\n"
            "{\n"
            '\tif (!proc_mkdir("goodix_ts", NULL))\n'
            "\t\treturn;\n"
            '\tproc_create_data("tp_data_dump",\n'
            "\t\t\t0666, NULL, &rawdata_proc_fops, core_data);\n"
            '\tproc_create_data("goodix_ts/tp_capacitance_data",\n'
            "\t\t\t0666, NULL, &rawdata_proc_fops, core_data);\n\n"
            "\tif (core_data->bus->ic_type == IC_TYPE_BERLIN_D) {\n"
            '\t\tproc_create_data("goodix_ts/get_frame_data",\n'
            "\t\t\t\t0666, NULL, &framedata_proc_fops, core_data);\n"
            "\t}\n"
            "}\n\n"
            "static void goodix_ts_procfs_exit(struct goodix_ts_core *core_data)\n"
            "{\n"
            '\tremove_proc_entry("goodix_ts/tp_capacitance_data", NULL);\n'
            "\tif (core_data->bus->ic_type == IC_TYPE_BERLIN_D)\n"
            '\t\tremove_proc_entry("goodix_ts/get_frame_data", NULL);\n'
            '\tremove_proc_entry("goodix_ts", NULL);\n'
            "}"
        )
        proc_new = (
            "static void goodix_ts_procfs_init(struct goodix_ts_core *core_data)\n"
            "{\n"
            '\tif (!proc_mkdir("goodix_ts", NULL))\n'
            "\t\treturn;\n"
            '\tproc_create_data("tp_data_dump",\n'
            "\t\t\t0440, NULL, &rawdata_proc_fops, core_data);\n"
            '\tproc_create_data("goodix_ts/tp_capacitance_data",\n'
            "\t\t\t0440, NULL, &rawdata_proc_fops, core_data);\n\n"
            "\tif (core_data->bus->ic_type == IC_TYPE_BERLIN_D) {\n"
            '\t\tproc_create_data("goodix_ts/get_frame_data",\n'
            "\t\t\t\t0440, NULL, &framedata_proc_fops, core_data);\n"
            "\t}\n"
            "}\n\n"
            "static void goodix_ts_procfs_exit(struct goodix_ts_core *core_data)\n"
            "{\n"
            '\tremove_proc_entry("tp_data_dump", NULL);\n'
            '\tremove_proc_entry("goodix_ts/tp_capacitance_data", NULL);\n'
            "\tif (core_data->bus->ic_type == IC_TYPE_BERLIN_D)\n"
            '\t\tremove_proc_entry("goodix_ts/get_frame_data", NULL);\n'
            '\tremove_proc_entry("goodix_ts", NULL);\n'
            "}"
        )
        assert proc_old in txt, "Anchor goodix_ts_procfs_init/exit not found in goodix_ts_core.c"
        return txt.replace(proc_old, proc_new, 1)

    goodix_core_proc_path = os.path.join(kroot, "drivers/input/touchscreen/goodix_9916/goodix_ts_core.c")
    if os.path.exists(goodix_core_proc_path):
        patch_file(goodix_core_proc_path, "goodix_ts_core.c 0440 procfs & rawdata bounds fix", _goodix_procfs)

    # 21. techpack/camera/drivers/cam_sensor_module/*:
    #     fix 5 dead copy_from_user < 0 checks and shadowed local rc in CAM_STOP_DEV
    def _cam_actuator_cfu(txt: str) -> str:
        marker = "/* COS17_CAM_ACTUATOR_CFU_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\trc = copy_from_user(&actuator_acq_dev,\n"
            "\t\t\tu64_to_user_ptr(cmd->handle),\n"
            "\t\t\tsizeof(actuator_acq_dev));\n"
            "\t\tif (rc < 0) {\n"
            '\t\t\tCAM_ERR(CAM_ACTUATOR, "Failed Copying from user\\n");\n'
            "\t\t\tgoto release_mutex;\n"
            "\t\t}"
        )
        new = (
            f"\t\tif (copy_from_user(&actuator_acq_dev, {marker}\n"
            "\t\t\tu64_to_user_ptr(cmd->handle),\n"
            "\t\t\tsizeof(actuator_acq_dev))) {\n"
            '\t\t\tCAM_ERR(CAM_ACTUATOR, "Failed Copying from user\\n");\n'
            "\t\t\trc = -EFAULT;\n"
            "\t\t\tgoto release_mutex;\n"
            "\t\t}"
        )
        assert old in txt, "Anchor copy_from_user < 0 not found in cam_actuator_core.c"
        return txt.replace(old, new, 1)

    cam_act_path = os.path.join(kroot, "techpack/camera/drivers/cam_sensor_module/cam_actuator/cam_actuator_core.c")
    if os.path.exists(cam_act_path):
        patch_file(cam_act_path, "cam_actuator_core.c copy_from_user check fix", _cam_actuator_cfu)

    def _cam_csiphy_cfu(txt: str) -> str:
        marker = "/* COS17_CAM_CSIPHY_CFU_FIX */"
        if marker in txt:
            return txt
        acq_old = (
            "\t\trc = copy_from_user(&csiphy_acq_dev,\n"
            "\t\t\tu64_to_user_ptr(cmd->handle),\n"
            "\t\t\tsizeof(csiphy_acq_dev));\n"
            "\t\tif (rc < 0) {\n"
            '\t\t\tCAM_ERR(CAM_CSIPHY, "Failed copying from User");\n'
            "\t\t\tgoto release_mutex;\n"
            "\t\t}"
        )
        acq_new = (
            f"\t\tif (copy_from_user(&csiphy_acq_dev, {marker}\n"
            "\t\t\tu64_to_user_ptr(cmd->handle),\n"
            "\t\t\tsizeof(csiphy_acq_dev))) {\n"
            '\t\t\tCAM_ERR(CAM_CSIPHY, "Failed copying from User");\n'
            "\t\t\trc = -EFAULT;\n"
            "\t\t\tgoto release_mutex;\n"
            "\t\t}"
        )
        assert acq_old in txt, "Anchor acq copy_from_user < 0 not found in cam_csiphy_core.c"
        txt = txt.replace(acq_old, acq_new, 1)

        stop_old = (
            "\tcase CAM_STOP_DEV: {\n"
            "\t\tint32_t offset, rc = 0;\n"
            "\t\tstruct cam_start_stop_dev_cmd config;\n\n"
            "\t\trc = copy_from_user(&config, (void __user *)cmd->handle,\n"
            "\t\t\t\t\tsizeof(config));\n"
            "\t\tif (rc < 0) {\n"
            '\t\t\tCAM_ERR(CAM_CSIPHY, "Failed copying from User");\n'
            "\t\t\tgoto release_mutex;\n"
            "\t\t}"
        )
        stop_new = (
            "\tcase CAM_STOP_DEV: {\n"
            "\t\tint32_t offset;\n"
            "\t\tstruct cam_start_stop_dev_cmd config;\n\n"
            "\t\tif (copy_from_user(&config, (void __user *)cmd->handle,\n"
            "\t\t\t\t\tsizeof(config))) {\n"
            '\t\t\tCAM_ERR(CAM_CSIPHY, "Failed copying from User");\n'
            "\t\t\trc = -EFAULT;\n"
            "\t\t\tgoto release_mutex;\n"
            "\t\t}"
        )
        assert stop_old in txt, "Anchor stop copy_from_user < 0 not found in cam_csiphy_core.c"
        txt = txt.replace(stop_old, stop_new, 1)

        start_old = (
            "\t\trc = copy_from_user(&config, (void __user *)cmd->handle,\n"
            "\t\t\tsizeof(config));\n"
            "\t\tif (rc < 0) {\n"
            '\t\t\tCAM_ERR(CAM_CSIPHY, "Failed copying from User");\n'
            "\t\t\tgoto release_mutex;\n"
            "\t\t}"
        )
        start_new = (
            "\t\tif (copy_from_user(&config, (void __user *)cmd->handle,\n"
            "\t\t\tsizeof(config))) {\n"
            '\t\t\tCAM_ERR(CAM_CSIPHY, "Failed copying from User");\n'
            "\t\t\trc = -EFAULT;\n"
            "\t\t\tgoto release_mutex;\n"
            "\t\t}"
        )
        assert start_old in txt, "Anchor start copy_from_user < 0 not found in cam_csiphy_core.c"
        return txt.replace(start_old, start_new, 1)

    cam_csiphy_path = os.path.join(kroot, "techpack/camera/drivers/cam_sensor_module/cam_csiphy/cam_csiphy_core.c")
    if os.path.exists(cam_csiphy_path):
        patch_file(cam_csiphy_path, "cam_csiphy_core.c copy_from_user & shadowed rc fix", _cam_csiphy_cfu)

    def _cam_sensor_cfu(txt: str) -> str:
        marker = "/* COS17_CAM_SENSOR_CFU_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\trc = copy_from_user(&sensor_acq_dev,\n"
            "\t\t\tu64_to_user_ptr(cmd->handle),\n"
            "\t\t\tsizeof(sensor_acq_dev));\n"
            "\t\tif (rc < 0) {\n"
            '\t\t\tCAM_ERR(CAM_SENSOR, "Failed Copying from user");\n'
            "\t\t\tgoto release_mutex;\n"
            "\t\t}"
        )
        new = (
            f"\t\tif (copy_from_user(&sensor_acq_dev, {marker}\n"
            "\t\t\tu64_to_user_ptr(cmd->handle),\n"
            "\t\t\tsizeof(sensor_acq_dev))) {\n"
            '\t\t\tCAM_ERR(CAM_SENSOR, "Failed Copying from user");\n'
            "\t\t\trc = -EFAULT;\n"
            "\t\t\tgoto release_mutex;\n"
            "\t\t}"
        )
        assert old in txt, "Anchor copy_from_user < 0 not found in cam_sensor_core.c"
        return txt.replace(old, new, 1)

    cam_sens_path = os.path.join(kroot, "techpack/camera/drivers/cam_sensor_module/cam_sensor/cam_sensor_core.c")
    if os.path.exists(cam_sens_path):
        patch_file(cam_sens_path, "cam_sensor_core.c copy_from_user check fix", _cam_sensor_cfu)

    # 22. drivers/nfc/qti/{nfc_i2c_drv.c,nfc_common.c}:
    #     fix unlocked irq_enabled race, NULL check before &nfc_dev->i2c_dev,
    #     zero-length ZERO_SIZE_PTR write, and probe init ordering before cdev_add/device_create
    def _nfc_i2c(txt: str) -> str:
        marker = "/* COS17_NFC_I2C_FIX */"
        if marker in txt:
            return txt
        rd_old = (
            "\tstruct nfc_dev *nfc_dev = filp->private_data;\n"
            "\tstruct i2c_dev *i2c_dev = &nfc_dev->i2c_dev;\n\n"
            "\tif (!nfc_dev)\n"
            "\t\treturn -ENODEV;"
        )
        rd_new = (
            f"\tstruct nfc_dev *nfc_dev = filp->private_data; {marker}\n"
            "\tstruct i2c_dev *i2c_dev;\n\n"
            "\tif (!nfc_dev)\n"
            "\t\treturn -ENODEV;\n"
            "\ti2c_dev = &nfc_dev->i2c_dev;"
        )
        assert rd_old in txt, "Anchor nfc_i2c_dev_read header not found in nfc_i2c_drv.c"
        txt = txt.replace(rd_old, rd_new, 1)

        irq_old = (
            "\t\t\tif (!i2c_dev->irq_enabled) {\n"
            "\t\t\t\ti2c_dev->irq_enabled = true;\n"
            "\t\t\t\tenable_irq(i2c_dev->client->irq);\n"
            "\t\t\t}"
        )
        irq_new = "\t\t\ti2c_enable_irq(nfc_dev);"
        assert irq_old in txt, "Anchor unlocked enable_irq not found in nfc_i2c_drv.c"
        txt = txt.replace(irq_old, irq_new, 1)

        wr_old = (
            "\tif (!nfc_dev) {\n"
            "\t\tret = -ENODEV;\n"
            "\t\tgoto out;\n"
            "\t}\n\n"
            "\tif (count > nfc_dev->kbuflen) {"
        )
        wr_new = (
            "\tif (!nfc_dev) {\n"
            "\t\tret = -ENODEV;\n"
            "\t\tgoto out;\n"
            "\t}\n\n"
            "\tif (!count) {\n"
            "\t\tret = 0;\n"
            "\t\tgoto out;\n"
            "\t}\n\n"
            "\tif (count > nfc_dev->kbuflen) {"
        )
        assert wr_old in txt, "Anchor nfc_i2c_dev_write not found in nfc_i2c_drv.c"
        return txt.replace(wr_old, wr_new, 1)

    nfc_i2c_path = os.path.join(kroot, "drivers/nfc/qti/nfc_i2c_drv.c")
    if os.path.exists(nfc_i2c_path):
        patch_file(nfc_i2c_path, "nfc_i2c_drv.c irq lock & zero write fix", _nfc_i2c)

    def _nfc_common(txt: str) -> str:
        marker = "/* COS17_NFC_COMMON_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tcdev_init(&nfc_dev->c_dev, nfc_fops);\n"
            "\tret = cdev_add(&nfc_dev->c_dev, nfc_dev->devno, count);\n"
            "\tif (ret < 0) {\n"
            '\t\tpr_err("%s: failed to add cdev ret %d\\n", __func__, ret);\n'
            "\t\tclass_destroy(nfc_dev->nfc_class);\n"
            "\t\tunregister_chrdev_region(nfc_dev->devno, count);\n"
            "\t\treturn ret;\n"
            "\t}\n"
            "\tnfc_dev->nfc_device = device_create(nfc_dev->nfc_class, NULL,\n"
            "\t\t\t\t\t    nfc_dev->devno, nfc_dev, devname);\n"
            "\tif (IS_ERR(nfc_dev->nfc_device)) {\n"
            "\t\tret = PTR_ERR(nfc_dev->nfc_device);\n"
            '\t\tpr_err("%s: failed to create the device ret %d\\n",\n'
            "\t\t\t__func__, ret);\n"
            "\t\tcdev_del(&nfc_dev->c_dev);\n"
            "\t\tclass_destroy(nfc_dev->nfc_class);\n"
            "\t\tunregister_chrdev_region(nfc_dev->devno, count);\n"
            "\t\treturn ret;\n"
            "\t}\n\n"
            "\tnfc_dev->ipcl = ipc_log_context_create(NUM_OF_IPC_LOG_PAGES,\n"
            "\t\t\t\t\t\tdev_name(nfc_dev->nfc_device), 0);\n\n"
            "\tnfc_dev->kbuflen = MAX_BUFFER_SIZE;\n"
            "\tnfc_dev->kbuf = kzalloc(MAX_BUFFER_SIZE, GFP_KERNEL | GFP_DMA);\n"
            "\tif (!nfc_dev->kbuf) {\n"
            "\t\tnfc_misc_remove(nfc_dev, count);\n"
            "\t\treturn -ENOMEM;\n"
            "\t}\n\n"
            "\tnfc_dev->cold_reset.rsp_pending = false;\n"
            "\tnfc_dev->cold_reset.is_nfc_enabled = false;\n"
            "\tinit_waitqueue_head(&nfc_dev->cold_reset.read_wq);"
        )
        new = (
            f"\tnfc_dev->kbuflen = MAX_BUFFER_SIZE; {marker}\n"
            "\tnfc_dev->kbuf = kzalloc(MAX_BUFFER_SIZE, GFP_KERNEL | GFP_DMA);\n"
            "\tif (!nfc_dev->kbuf) {\n"
            "\t\tclass_destroy(nfc_dev->nfc_class);\n"
            "\t\tunregister_chrdev_region(nfc_dev->devno, count);\n"
            "\t\treturn -ENOMEM;\n"
            "\t}\n"
            "\tnfc_dev->cold_reset.rsp_pending = false;\n"
            "\tnfc_dev->cold_reset.is_nfc_enabled = false;\n"
            "\tinit_waitqueue_head(&nfc_dev->cold_reset.read_wq);\n\n"
            "\tcdev_init(&nfc_dev->c_dev, nfc_fops);\n"
            "\tret = cdev_add(&nfc_dev->c_dev, nfc_dev->devno, count);\n"
            "\tif (ret < 0) {\n"
            '\t\tpr_err("%s: failed to add cdev ret %d\\n", __func__, ret);\n'
            "\t\tkfree(nfc_dev->kbuf);\n"
            "\t\tnfc_dev->kbuf = NULL;\n"
            "\t\tclass_destroy(nfc_dev->nfc_class);\n"
            "\t\tunregister_chrdev_region(nfc_dev->devno, count);\n"
            "\t\treturn ret;\n"
            "\t}\n"
            "\tnfc_dev->nfc_device = device_create(nfc_dev->nfc_class, NULL,\n"
            "\t\t\t\t\t    nfc_dev->devno, nfc_dev, devname);\n"
            "\tif (IS_ERR(nfc_dev->nfc_device)) {\n"
            "\t\tret = PTR_ERR(nfc_dev->nfc_device);\n"
            '\t\tpr_err("%s: failed to create the device ret %d\\n",\n'
            "\t\t\t__func__, ret);\n"
            "\t\tcdev_del(&nfc_dev->c_dev);\n"
            "\t\tkfree(nfc_dev->kbuf);\n"
            "\t\tnfc_dev->kbuf = NULL;\n"
            "\t\tclass_destroy(nfc_dev->nfc_class);\n"
            "\t\tunregister_chrdev_region(nfc_dev->devno, count);\n"
            "\t\treturn ret;\n"
            "\t}\n\n"
            "\tnfc_dev->ipcl = ipc_log_context_create(NUM_OF_IPC_LOG_PAGES,\n"
            "\t\t\t\t\t\tdev_name(nfc_dev->nfc_device), 0);"
        )
        assert old in txt, "Anchor nfc_misc_probe not found in nfc_common.c"
        return txt.replace(old, new, 1)

    nfc_common_path = os.path.join(kroot, "drivers/nfc/qti/nfc_common.c")
    if os.path.exists(nfc_common_path):
        patch_file(nfc_common_path, "nfc_common.c probe init order fix", _nfc_common)

    # 23. drivers/power/supply/qti_battery_charger.c, focaltech_test.c,
    #     drivers/thermal/mi_thermal_interface.c, techpack/audio/.../tfa98xx.c:
    #     fix strsep NULL deref, selftest simple_read_from_buffer/bounds,
    #     mi_thermal 0444/NULL/refcount leak, and bounded strlcpy in tfa98xx
    def _qti_batt_wls(txt: str) -> str:
        marker = "/* COS17_QTI_BATT_WLS_REG_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (kstrtou16(token, 0, &reg_addr) || !reg_addr)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tif (kstrtou8(p, 0, &reg_val))\n"
            "\t\treturn -EINVAL;"
        )
        new = (
            "\tif (kstrtou16(token, 0, &reg_addr) || !reg_addr)\n"
            "\t\treturn -EINVAL;\n\n"
            f"\tif (!p || kstrtou8(p, 0, &reg_val)) {{ {marker}\n"
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        assert old in txt, "Anchor wireless_register_store not found in qti_battery_charger.c"
        return txt.replace(old, new, 1)

    qti_batt_path = os.path.join(kroot, "drivers/power/supply/qti_battery_charger.c")
    if os.path.exists(qti_batt_path):
        patch_file(qti_batt_path, "qti_battery_charger.c wireless_register NULL deref fix", _qti_batt_wls)

    def _focaltech_selftest(txt: str) -> str:
        marker = "/* COS17_FOCALTECH_SELFTEST_FIX */"
        if marker in txt:
            return txt
        old = (
            "static ssize_t tp_selftest_read(struct file *file, char __user *buf, size_t count, loff_t *pos)\n"
            "{\n"
            "    char tmp[5];\n"
            "    int cnt;\n\n"
            "    if (*pos != 0)\n"
            "        return 0;\n\n"
            '    cnt = snprintf(tmp, sizeof(tp_selftest_result), "%d\\n", tp_selftest_result);\n'
            "    if (copy_to_user(buf, tmp, strlen(tmp)))\n"
            "        return -EFAULT;\n"
            "    *pos += cnt;\n"
            "    return cnt;\n"
            "}\n\n"
            "ssize_t tp_selftest_write(struct file *file, const char __user *buf, size_t count, loff_t *pos)\n"
            "{\n"
            "    char tmp[6];\n"
            "    int ret;\n"
            "    struct fts_test *tdata = fts_ftest;\n"
            "    struct fts_ts_data *ts_data = fts_data;\n"
            "    struct input_dev *input_dev;\n"
            '    char *ini_file_name = "Conf_MultipleTest.ini";\n\n'
            "    tp_selftest_result = SELFTEST_INVALID;\n"
            "    if (ts_data->suspended) {\n"
            '        FTS_INFO("In suspend, no test, return now");\n'
            "        return -EINVAL;\n"
            "    }\n\n"
            "    input_dev = ts_data->input_dev;\n\n"
            "    if (!tdata || !tdata->func || count > sizeof(tmp)) {"
        )
        new = (
            "static ssize_t tp_selftest_read(struct file *file, char __user *buf, size_t count, loff_t *pos)\n"
            "{\n"
            f"    char tmp[16]; {marker}\n"
            "    int cnt;\n\n"
            '    cnt = scnprintf(tmp, sizeof(tmp), "%d\\n", tp_selftest_result);\n'
            "    return simple_read_from_buffer(buf, count, pos, tmp, cnt);\n"
            "}\n\n"
            "ssize_t tp_selftest_write(struct file *file, const char __user *buf, size_t count, loff_t *pos)\n"
            "{\n"
            "    char tmp[8] = { 0 };\n"
            "    int ret;\n"
            "    struct fts_test *tdata = fts_ftest;\n"
            "    struct fts_ts_data *ts_data = fts_data;\n"
            "    struct input_dev *input_dev;\n"
            '    char *ini_file_name = "Conf_MultipleTest.ini";\n\n'
            "    tp_selftest_result = SELFTEST_INVALID;\n"
            "    if (!ts_data)\n"
            "        return -ENODEV;\n"
            "    if (ts_data->suspended) {\n"
            '        FTS_INFO("In suspend, no test, return now");\n'
            "        return -EINVAL;\n"
            "    }\n\n"
            "    input_dev = ts_data->input_dev;\n\n"
            "    if (!tdata || !tdata->func || !count || count > 6) {"
        )
        assert old in txt, "Anchor tp_selftest_read/write not found in focaltech_test.c"
        return txt.replace(old, new, 1)

    fts_test_path = os.path.join(kroot, "drivers/input/touchscreen/focaltech_3680/focaltech_test/focaltech_test.c")
    if os.path.exists(fts_test_path):
        patch_file(fts_test_path, "focaltech_test.c tp_selftest_read/write bounds fix", _focaltech_selftest)

    def _mi_thermal(txt: str) -> str:
        marker = "/* COS17_MI_THERMAL_FIX */"
        if marker in txt:
            return txt
        attr_old = (
            "static DEVICE_ATTR(screen_state, 0664,\n"
            "\t\tthermal_screen_state_show, NULL);\n\n"
            "static ssize_t thermal_usb_online_show(struct device *dev,\n"
            "\t\tstruct device_attribute *attr, char *buf)\n"
            "{\n"
            '\treturn snprintf(buf, PAGE_SIZE, "%d\\n", mi_thermal_dev.usb_online);\n'
            "}\n\n"
            "static DEVICE_ATTR(usb_online, 0664,\n"
            "\t\tthermal_usb_online_show, NULL);"
        )
        attr_new = (
            f"static DEVICE_ATTR(screen_state, 0444, {marker}\n"
            "\t\tthermal_screen_state_show, NULL);\n\n"
            "static ssize_t thermal_usb_online_show(struct device *dev,\n"
            "\t\tstruct device_attribute *attr, char *buf)\n"
            "{\n"
            '\treturn snprintf(buf, PAGE_SIZE, "%d\\n", mi_thermal_dev.usb_online);\n'
            "}\n\n"
            "static DEVICE_ATTR(usb_online, 0444,\n"
            "\t\tthermal_usb_online_show, NULL);"
        )
        assert attr_old in txt, "Anchor DEVICE_ATTR not found in mi_thermal_interface.c"
        txt = txt.replace(attr_old, attr_new, 1)

        cb_old = (
            '\tsysfs_notify(&mi_thermal_dev.dev->kobj, NULL, "screen_state");\n\n'
            "\treturn NOTIFY_OK;\n"
            "}\n\n"
            "static int usb_online_callback(struct notifier_block *nb,\n"
            "\t\tunsigned long val, void *data)\n"
            "{\n"
            "\tstatic struct power_supply *usb_psy;\n"
            "\tstruct power_supply *psy = data;\n"
            "\tunion power_supply_propval ret = {0,};\n"
            "\tint err = 0;\n\n"
            '\tif (strcmp(psy->desc->name, "usb"))\n'
            "\t\treturn NOTIFY_OK;\n\n"
            "\tif (!usb_psy)\n"
            '\t\tusb_psy = power_supply_get_by_name("usb");\n'
            "\tif (usb_psy) {\n"
            "\t\terr = power_supply_get_property(usb_psy,\n"
            "\t\t\t\tPOWER_SUPPLY_PROP_ONLINE, &ret);\n"
            "\t\tif (err) {\n"
            '\t\t\tpr_err("usb online read error:%d\\n",err);\n'
            "\t\t\treturn err;\n"
            "\t\t}\n"
            "\t\tmi_thermal_dev.usb_online = ret.intval;\n"
            '\t\tsysfs_notify(&mi_thermal_dev.dev->kobj, NULL, "usb_online");\n'
            "\t}\n\n"
            "\treturn NOTIFY_OK;\n"
            "}\n\n"
            "static int create_thermal_message_node(void)\n"
            "{\n"
            "\tint ret = 0;\n"
            "\tmi_thermal_dev.class = &thermal_class;\n"
            "\tmi_thermal_dev.dev = &thermal_message_dev;\n"
            "\tmi_thermal_dev.attrs.attrs = mi_thermal_dev_attr_group;\n"
            "\tret = sysfs_create_group(&mi_thermal_dev.dev->kobj, &mi_thermal_dev.attrs);\n"
            "\tif (ret) {\n"
            '\t\tpr_err("%s ERROR: Cannot create sysfs structure!:%d\\n", __func__, ret);\n'
            "\t\tret = -ENODEV;\n"
            "\t\treturn ret;\n"
            "\t}\n"
            "\treturn ret;\n"
            "}"
        )
        cb_new = (
            "\tif (mi_thermal_dev.dev)\n"
            '\t\tsysfs_notify(&mi_thermal_dev.dev->kobj, NULL, "screen_state");\n\n'
            "\treturn NOTIFY_OK;\n"
            "}\n\n"
            "static int usb_online_callback(struct notifier_block *nb,\n"
            "\t\tunsigned long val, void *data)\n"
            "{\n"
            "\tstruct power_supply *psy = data;\n"
            "\tunion power_supply_propval ret = {0,};\n"
            "\tint err = 0;\n\n"
            "\tif (val != PSY_EVENT_PROP_CHANGED || !psy || !psy->desc || !psy->desc->name)\n"
            "\t\treturn NOTIFY_OK;\n\n"
            '\tif (strcmp(psy->desc->name, "usb"))\n'
            "\t\treturn NOTIFY_OK;\n\n"
            "\terr = power_supply_get_property(psy,\n"
            "\t\t\tPOWER_SUPPLY_PROP_ONLINE, &ret);\n"
            "\tif (err) {\n"
            '\t\tpr_err("usb online read error:%d\\n", err);\n'
            "\t\treturn NOTIFY_OK;\n"
            "\t}\n"
            "\tmi_thermal_dev.usb_online = ret.intval;\n"
            "\tif (mi_thermal_dev.dev)\n"
            '\t\tsysfs_notify(&mi_thermal_dev.dev->kobj, NULL, "usb_online");\n\n'
            "\treturn NOTIFY_OK;\n"
            "}\n\n"
            "static int create_thermal_message_node(void)\n"
            "{\n"
            "\tint ret = 0;\n"
            "\tmi_thermal_dev.class = &thermal_class;\n"
            "\tmi_thermal_dev.dev = &thermal_message_dev;\n"
            "\tmi_thermal_dev.attrs.attrs = mi_thermal_dev_attr_group;\n"
            "\tret = sysfs_create_group(&mi_thermal_dev.dev->kobj, &mi_thermal_dev.attrs);\n"
            "\tif (ret) {\n"
            '\t\tpr_err("%s ERROR: Cannot create sysfs structure!:%d\\n", __func__, ret);\n'
            "\t\tmi_thermal_dev.dev = NULL;\n"
            "\t\tmi_thermal_dev.class = NULL;\n"
            "\t\tret = -ENODEV;\n"
            "\t\treturn ret;\n"
            "\t}\n"
            "\treturn ret;\n"
            "}"
        )
        assert cb_old in txt, "Anchor callbacks not found in mi_thermal_interface.c"
        return txt.replace(cb_old, cb_new, 1)

    mi_therm_path = os.path.join(kroot, "drivers/thermal/mi_thermal_interface.c")
    if os.path.exists(mi_therm_path):
        patch_file(mi_therm_path, "mi_thermal_interface.c 0444, NULL & refcount fix", _mi_thermal)

    def _tfa98xx_strcpy(txt: str) -> str:
        marker = "/* COS17_TFA98XX_STRCPY_FIX */"
        if marker in txt:
            return txt
        prof_old = (
            "\tlist_for_each_entry(bprof, &profile_list, list) {\n"
            "\t\tif (bprof->item_id == id) {\n"
            "\t\t\tstrcpy(buf, bprof->basename);\n"
            "\t\t\treturn 0;\n"
            "\t\t}\n"
            "\t}"
        )
        prof_new = (
            "\tlist_for_each_entry(bprof, &profile_list, list) {\n"
            "\t\tif (bprof->item_id == id) {\n"
            f"\t\t\tstrlcpy(buf, bprof->basename, MAX_CONTROL_NAME); {marker}\n"
            "\t\t\treturn 0;\n"
            "\t\t}\n"
            "\t}"
        )
        assert prof_old in txt, "Anchor get_profile_from_list not found in tfa98xx.c"
        txt = txt.replace(prof_old, prof_new, 1)

        info_old = (
            "\tif (uinfo->value.enumerated.item >= count)\n"
            "\t\tuinfo->value.enumerated.item = count - 1;\n\n"
            "\terr = get_profile_from_list(profile_name, uinfo->value.enumerated.item);\n"
            "\tif (err != 0)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tstrcpy(uinfo->value.enumerated.name, profile_name);"
        )
        info_new = (
            "\tif (count <= 0)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tif (uinfo->value.enumerated.item >= count)\n"
            "\t\tuinfo->value.enumerated.item = count - 1;\n\n"
            "\terr = get_profile_from_list(profile_name, uinfo->value.enumerated.item);\n"
            "\tif (err != 0)\n"
            "\t\treturn -EINVAL;\n\n"
            "\tstrlcpy(uinfo->value.enumerated.name, profile_name,\n"
            "\t\tsizeof(uinfo->value.enumerated.name));"
        )
        assert info_old in txt, "Anchor tfa98xx_info_profile not found in tfa98xx.c"
        return txt.replace(info_old, info_new, 1)

    tfa_strcpy_path = os.path.join(kroot, "techpack/audio/asoc/codecs/tfa9874/src/tfa98xx.c")
    if os.path.exists(tfa_strcpy_path):
        patch_file(tfa_strcpy_path, "tfa98xx.c bounded strlcpy fix", _tfa98xx_strcpy)

    # 30. Round 3 Audio fixes: mutex deadlocks in msm-pcm-q6-v2, msm-compress-q6-v2, model_loader + tfa9874 NULL/RPC bounds
    def _msm_pcm_mutex(txt: str) -> str:
        marker = "/* COS17_MSM_PCM_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\t} else {\n"
            '\t\t\tpr_err("%s: prtd not found\\n", __func__);\n'
            "\t\t\treturn -ENODEV;\n"
            "\t\t}\n"
            "\t} else {\n"
            '\t\tpr_err("%s: substream ref count is invalid\\n", __func__);\n'
            "\t\treturn -ENODEV;\n"
            "\t}\n"
            "exit:"
        )
        new = (
            f"\t\t}} else {{ {marker}\n"
            '\t\t\tpr_err("%s: prtd not found\\n", __func__);\n'
            "\t\t\trc = -ENODEV;\n"
            "\t\t\tgoto exit;\n"
            "\t\t}\n"
            "\t} else {\n"
            '\t\tpr_err("%s: substream ref count is invalid\\n", __func__);\n'
            "\t\trc = -ENODEV;\n"
            "\t\tgoto exit;\n"
            "\t}\n"
            "exit:"
        )
        assert old in txt, "Anchor msm_pcm_soft_volume mutex leak not found in msm-pcm-q6-v2.c"
        return txt.replace(old, new, 1)

    msm_pcm_path = os.path.join(kroot, "techpack/audio/asoc/msm-pcm-q6-v2.c")
    if os.path.exists(msm_pcm_path):
        patch_file(msm_pcm_path, "msm-pcm-q6-v2.c mutex_unlock leak fix", _msm_pcm_mutex)

    def _msm_compress_mutex(txt: str) -> str:
        marker = "/* COS17_MSM_COMPRESS_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tmutex_lock(&pdata->lock);\n"
            "\tcstream = pdata->cstream[fe_id];\n"
            "\tif (cstream == NULL) {\n"
            '\t\tpr_err("%s cstream is null\\n", __func__);\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tprtd = cstream->runtime->private_data;\n"
            "\tif (!prtd) {\n"
            '\t\tpr_err("%s: prtd is null\\n", __func__);\n'
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        new = (
            "\tmutex_lock(&pdata->lock);\n"
            "\tcstream = pdata->cstream[fe_id];\n"
            f"\tif (cstream == NULL) {{ {marker}\n"
            '\t\tpr_err("%s cstream is null\\n", __func__);\n'
            "\t\tret = -EINVAL;\n"
            "\t\tgoto done;\n"
            "\t}\n\n"
            "\tprtd = cstream->runtime->private_data;\n"
            "\tif (!prtd) {\n"
            '\t\tpr_err("%s: prtd is null\\n", __func__);\n'
            "\t\tret = -EINVAL;\n"
            "\t\tgoto done;\n"
            "\t}"
        )
        assert old in txt, "Anchor msm_compr mutex leak not found in msm-compress-q6-v2.c"
        return txt.replace(old, new, 1)

    msm_cmp_path = os.path.join(kroot, "techpack/audio/asoc/msm-compress-q6-v2.c")
    if os.path.exists(msm_cmp_path):
        patch_file(msm_cmp_path, "msm-compress-q6-v2.c mutex_unlock leak fix", _msm_compress_mutex)

    def _model_loader_mutex(txt: str) -> str:
        marker = "/* COS17_MODEL_LOADER_MUTEX_FIX */"
        if marker in txt:
            return txt
        free_old = (
            "\tmutex_lock(&client->cmd_lock);\n"
            '\tpr_debug("%s: endter\\n",__func__);\n'
            "\tif (NULL == sm || NULL == client)\n"
            "\t\treturn -EFAULT;"
        )
        free_new = (
            f"\tif (NULL == sm || NULL == client) {{ {marker}\n"
            "\t\treturn -EFAULT;\n"
            "\t}\n\n"
            "\tmutex_lock(&client->cmd_lock);\n"
            '\tpr_debug("%s: endter\\n",__func__);'
        )
        assert free_old in txt, "Anchor voice_snd_model_buf_free not found in model_loader.c"
        txt = txt.replace(free_old, free_new, 1)

        alloc_old = (
            "\tmutex_lock(&client->cmd_lock);\n\n"
            '\tpr_debug("%s: enter\\n",__func__);\n\n'
            "\tif (NULL == sm || NULL == client)\n"
            "\t\treturn -EFAULT;"
        )
        alloc_new = (
            "\tif (NULL == sm || NULL == client)\n"
            "\t\treturn -EFAULT;\n\n"
            "\tmutex_lock(&client->cmd_lock);\n\n"
            '\tpr_debug("%s: enter\\n",__func__);'
        )
        assert alloc_old in txt, "Anchor voice_snd_model_buf_alloc not found in model_loader.c"
        return txt.replace(alloc_old, alloc_new, 1)

    model_loader_path = os.path.join(kroot, "techpack/audio/dsp/model_loader.c")
    if os.path.exists(model_loader_path):
        patch_file(model_loader_path, "model_loader.c NULL check before mutex_lock fix", _model_loader_mutex)

    def _tfa_container_null(txt: str) -> str:
        marker = "/* COS17_TFA_CONTAINER_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\tblob = kmalloc(tfadsp_max_msg_size, GFP_KERNEL);\n"
            "\t\t/* add command ID for multi-msg = 0x008015 */"
        )
        new = (
            "\t\tblob = kmalloc(tfadsp_max_msg_size, GFP_KERNEL);\n"
            f"\t\tif (!blob) {marker}\n"
            "\t\t\treturn Tfa98xx_Error_Fail;\n"
            "\t\t/* add command ID for multi-msg = 0x008015 */"
        )
        assert old in txt, "Anchor blob kmalloc not found in tfa_container.c"
        return txt.replace(old, new, 1)

    tfa_cnt_path = os.path.join(kroot, "techpack/audio/asoc/codecs/tfa9874/src/tfa_container.c")
    if os.path.exists(tfa_cnt_path):
        patch_file(tfa_cnt_path, "tfa_container.c blob NULL check fix", _tfa_container_null)

    def _tfa98xx_rpc(txt: str) -> str:
        marker = "/* COS17_TFA98XX_RPC_BOUNDS_FIX */"
        if marker in txt:
            return txt
        rd_old = (
            "\tstruct tfa98xx *tfa98xx = file->private_data;\n"
            "\tuint8_t *buffer = NULL;\n"
            "\tint ret = 0;\n\n"
            "\tbuffer = kmalloc(count, GFP_KERNEL);"
        )
        rd_new = (
            "\tstruct tfa98xx *tfa98xx = file->private_data;\n"
            "\tuint8_t *buffer = NULL;\n"
            "\tint ret = 0;\n\n"
            f"\tif (!tfa98xx) {marker}\n"
            "\t\treturn -ENODEV;\n"
            "\tif (!count)\n"
            "\t\treturn 0;\n"
            "\tif (count > (64 * 1024))\n"
            "\t\treturn -EINVAL;\n\n"
            "\tbuffer = kmalloc(count, GFP_KERNEL);"
        )
        assert rd_old in txt, "Anchor tfa98xx_misc_device_rpc_read not found in tfa98xx.c"
        txt = txt.replace(rd_old, rd_new, 1)

        wr_old = (
            "\tstruct tfa98xx *tfa98xx = file->private_data;\n"
            "\tuint8_t *buffer;\n"
            "\tint err = 0;\n\n"
            "\tif (count == 0)\n"
            "\t\treturn 0;\n\n"
            "\t/* msg_file.name is not used */\n"
            "\tbuffer = kmalloc(count, GFP_KERNEL);"
        )
        wr_new = (
            "\tstruct tfa98xx *tfa98xx = file->private_data;\n"
            "\tuint8_t *buffer;\n"
            "\tint err = 0;\n\n"
            "\tif (!tfa98xx)\n"
            "\t\treturn -ENODEV;\n"
            "\tif (count == 0)\n"
            "\t\treturn 0;\n"
            "\tif (count > (64 * 1024))\n"
            "\t\treturn -EINVAL;\n\n"
            "\t/* msg_file.name is not used */\n"
            "\tbuffer = kmalloc(count, GFP_KERNEL);"
        )
        assert wr_old in txt, "Anchor tfa98xx_misc_device_rpc_write not found in tfa98xx.c"
        return txt.replace(wr_old, wr_new, 1)

    if os.path.exists(tfa_strcpy_path):
        patch_file(tfa_strcpy_path, "tfa98xx.c rpc read/write count bounds & NULL fix", _tfa98xx_rpc)

    # 31. Round 3 Display fixes: dsi_ctrl/dsi_phy/sde_dbg mutex deadlocks + mi_dsi_panel/sde_hw_catalog NULL deref
    def _dsi_ctrl_mutex(txt: str) -> str:
        marker = "/* COS17_DSI_CTRL_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\tif (rc) {\n"
            "\t\t\tDSI_CTRL_ERR(dsi_ctrl->ctrl,\n"
            '\t\t\t\t\t"failed to get io mem, rc = %d\\n", rc);\n'
            "\t\t\treturn rc;\n"
            "\t\t}"
        )
        new = (
            "\t\tif (rc) {\n"
            "\t\t\tDSI_CTRL_ERR(dsi_ctrl->ctrl,\n"
            '\t\t\t\t\t"failed to get io mem, rc = %d\\n", rc);\n'
            f"\t\t\tbreak; {marker}\n"
            "\t\t}"
        )
        assert old in txt, "Anchor dsi_ctrl_get_io_resources not found in dsi_ctrl.c"
        return txt.replace(old, new, 1)

    dsi_ctrl_path = os.path.join(kroot, "techpack/display/msm/dsi/dsi_ctrl.c")
    if os.path.exists(dsi_ctrl_path):
        patch_file(dsi_ctrl_path, "dsi_ctrl.c mutex_unlock leak fix", _dsi_ctrl_mutex)

    def _dsi_phy_mutex(txt: str) -> str:
        marker = "/* COS17_DSI_PHY_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\tif (rc) {\n"
            "\t\t\tDSI_PHY_ERR(dsi_phy->phy,\n"
            '\t\t\t\t\t"failed to get io mem, rc = %d\\n", rc);\n'
            "\t\t\treturn rc;\n"
            "\t\t}"
        )
        new = (
            "\t\tif (rc) {\n"
            "\t\t\tDSI_PHY_ERR(dsi_phy->phy,\n"
            '\t\t\t\t\t"failed to get io mem, rc = %d\\n", rc);\n'
            f"\t\t\tbreak; {marker}\n"
            "\t\t}"
        )
        assert old in txt, "Anchor dsi_phy_get_io_resources not found in dsi_phy.c"
        return txt.replace(old, new, 1)

    dsi_phy_path = os.path.join(kroot, "techpack/display/msm/dsi/dsi_phy.c")
    if os.path.exists(dsi_phy_path):
        patch_file(dsi_phy_path, "dsi_phy.c mutex_unlock leak fix", _dsi_phy_mutex)

    def _sde_dbg_mutex(txt: str) -> str:
        marker = "/* COS17_SDE_DBG_MUTEX_FIX */"
        if marker in txt:
            return txt
        reg_old = (
            "\tSDE_DBG_LOG_DUMP_ADDR(dump_name, dump_addr, len_padded, (unsigned long)(addr - base_addr));\n\n"
            "\tif (_sde_power_check(sde_dbg_base.dump_mode)) {\n"
            "\t\trc = pm_runtime_get_sync(sde_dbg_base.dev);\n"
            "\t\tif (rc < 0) {\n"
            '\t\t\tpr_err("failed to enable power %d\\n", rc);\n'
            "\t\t\treturn;\n"
            "\t\t}\n"
            "\t}"
        )
        reg_new = (
            "\tSDE_DBG_LOG_DUMP_ADDR(dump_name, dump_addr, len_padded, (unsigned long)(addr - base_addr));\n\n"
            "\tif (_sde_power_check(sde_dbg_base.dump_mode)) {\n"
            "\t\trc = pm_runtime_get_sync(sde_dbg_base.dev);\n"
            "\t\tif (rc < 0) {\n"
            '\t\t\tpr_err("failed to enable power %d\\n", rc);\n'
            "\t\t\tpm_runtime_put_noidle(sde_dbg_base.dev);\n"
            "\t\t\treturn;\n"
            "\t\t}\n"
            "\t}"
        )
        assert reg_old in txt, "Anchor _sde_dump_reg not found in sde_dbg.c"
        txt = txt.replace(reg_old, reg_new, 1)

        arr_old = (
            "\tif (_sde_power_check(sde_dbg_base.dump_mode)) {\n"
            "\t\trc = pm_runtime_get_sync(sde_dbg_base.dev);\n"
            "\t\tif (rc < 0) {\n"
            '\t\t\tpr_err("failed to enable power %d\\n", rc);\n'
            "\t\t\treturn;\n"
            "\t\t}\n"
            "\t}\n\n"
            "\tstart = ktime_get();"
        )
        arr_new = (
            "\tif (_sde_power_check(sde_dbg_base.dump_mode)) {\n"
            "\t\trc = pm_runtime_get_sync(sde_dbg_base.dev);\n"
            "\t\tif (rc < 0) {\n"
            '\t\t\tpr_err("failed to enable power %d\\n", rc);\n'
            f"\t\t\tpm_runtime_put_noidle(sde_dbg_base.dev); {marker}\n"
            "\t\t\tmutex_unlock(&sde_dbg_base.mutex);\n"
            "\t\t\treturn;\n"
            "\t\t}\n"
            "\t}\n\n"
            "\tstart = ktime_get();"
        )
        assert arr_old in txt, "Anchor _sde_dump_array not found in sde_dbg.c"
        return txt.replace(arr_old, arr_new, 1)

    sde_dbg_path = os.path.join(kroot, "techpack/display/msm/sde_dbg.c")
    if os.path.exists(sde_dbg_path):
        patch_file(sde_dbg_path, "sde_dbg.c mutex_unlock leak fix", _sde_dbg_mutex)

    def _midsi_nolp_null(txt: str) -> str:
        marker = "/* COS17_MIDSI_NOLP_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct mi_dsi_panel_cfg *mi_cfg;\n"
            "\tstruct dsi_cmd_desc *cmds = NULL;\n"
            "\tstruct dsi_display_mode_priv_info *priv_info = panel->cur_mode->priv_info;\n"
            "\tu8 *tx_buf;\n"
            "\tu32 bl_index;\n"
            "\tint rc = 0;\n\n"
            "\tif (!panel) {\n"
            '\t\tDISP_ERROR("invalid params\\n");\n'
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        new = (
            "\tstruct mi_dsi_panel_cfg *mi_cfg;\n"
            "\tstruct dsi_cmd_desc *cmds = NULL;\n"
            "\tstruct dsi_display_mode_priv_info *priv_info;\n"
            "\tu8 *tx_buf;\n"
            "\tu32 bl_index;\n"
            "\tint rc = 0;\n\n"
            f"\tif (!panel || !panel->cur_mode || !panel->cur_mode->priv_info) {{ {marker}\n"
            '\t\tDISP_ERROR("invalid params\\n");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n"
            "\tpriv_info = panel->cur_mode->priv_info;"
        )
        assert old in txt, "Anchor mi_dsi_panel_nolp_set_backlight not found in mi_dsi_panel.c"
        return txt.replace(old, new, 1)

    if os.path.exists(midsi_panel_path):
        patch_file(midsi_panel_path, "mi_dsi_panel.c nolp cur_mode/priv_info NULL fix", _midsi_nolp_null)

    def _sde_catalog_null(txt: str) -> str:
        marker = "/* COS17_SDE_CATALOG_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct sde_sc_cfg *sc_cfg = sde_cfg->sc_cfg;\n"
            "\tstruct device_node *llcc_node;\n"
            "\tint rc = 0;\n\n"
            "\tif (!sde_cfg) {\n"
            '\t\tSDE_ERROR("invalid argument\\n");\n'
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        new = (
            "\tstruct sde_sc_cfg *sc_cfg;\n"
            "\tstruct device_node *llcc_node;\n"
            "\tint rc = 0;\n\n"
            "\tif (!sde_cfg) {\n"
            '\t\tSDE_ERROR("invalid argument\\n");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n"
            f"\tsc_cfg = sde_cfg->sc_cfg; {marker}"
        )
        assert old in txt, "Anchor sde_cache_parse_dt not found in sde_hw_catalog.c"
        return txt.replace(old, new, 1)

    sde_cat_path = os.path.join(kroot, "techpack/display/msm/sde/sde_hw_catalog.c")
    if os.path.exists(sde_cat_path):
        patch_file(sde_cat_path, "sde_hw_catalog.c sde_cfg deref before NULL fix", _sde_catalog_null)

    # 32. Round 3 Camera fixes: cam_icp_hw_mgr mutex deadlocks + cam_ois_core NULL deref
    def _cam_icp_mutex(txt: str) -> str:
        marker = "/* COS17_CAM_ICP_MUTEX_FIX */"
        if marker in txt:
            return txt
        cmd_old = (
            "\trc = cam_packet_util_validate_cmd_desc(cmd_desc);\n"
            "\tif (rc)\n"
            "\t\treturn rc;\n\n"
            "\tif (!cmd_desc[0].length ||"
        )
        cmd_new = (
            "\trc = cam_packet_util_validate_cmd_desc(cmd_desc);\n"
            "\tif (rc)\n"
            f"\t\tgoto end; {marker}\n\n"
            "\tif (!cmd_desc[0].length ||"
        )
        assert cmd_old in txt, "Anchor cam_packet_util_validate_cmd_desc not found in cam_icp_hw_mgr.c"
        txt = txt.replace(cmd_old, cmd_new, 1)

        pkt_old = (
            "\tif (cam_packet_util_validate_packet(packet, prepare_args->remain_len))\n"
            "\t\treturn -EINVAL;"
        )
        pkt_new = (
            "\tif (cam_packet_util_validate_packet(packet, prepare_args->remain_len)) {\n"
            "\t\tmutex_unlock(&ctx_data->ctx_mutex);\n"
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        assert pkt_old in txt, "Anchor cam_packet_util_validate_packet not found in cam_icp_hw_mgr.c"
        return txt.replace(pkt_old, pkt_new, 1)

    cam_icp_path = os.path.join(kroot, "techpack/camera/drivers/cam_icp/icp_hw/icp_hw_mgr/cam_icp_hw_mgr.c")
    if os.path.exists(cam_icp_path):
        patch_file(cam_icp_path, "cam_icp_hw_mgr.c mutex_unlock leak fixes", _cam_icp_mutex)

    def _cam_ois_null(txt: str) -> str:
        marker = "/* COS17_CAM_OIS_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct device                     *dev = &(o_ctrl->pdev->dev);\n"
            "\tstruct cam_sensor_i2c_reg_setting  i2c_reg_setting;\n"
            "\tvoid                              *vaddr = NULL;\n\n"
            "\tif (!o_ctrl) {\n"
            '\t\tCAM_ERR(CAM_OIS, "Invalid Args");\n'
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        new = (
            f"\tstruct device                     *dev; {marker}\n"
            "\tstruct cam_sensor_i2c_reg_setting  i2c_reg_setting;\n"
            "\tvoid                              *vaddr = NULL;\n\n"
            "\tif (!o_ctrl || !o_ctrl->pdev) {\n"
            '\t\tCAM_ERR(CAM_OIS, "Invalid Args");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n"
            "\tdev = &(o_ctrl->pdev->dev);"
        )
        assert old in txt, "Anchor cam_ois_fw_download not found in cam_ois_core.c"
        return txt.replace(old, new, 1)

    cam_ois_path = os.path.join(kroot, "techpack/camera/drivers/cam_sensor_module/cam_ois/cam_ois_core.c")
    if os.path.exists(cam_ois_path):
        patch_file(cam_ois_path, "cam_ois_core.c o_ctrl/pdev deref before NULL fix", _cam_ois_null)

    # 33. Round 3 WLAN, IPA, and PCI-MSM safety fixes
    def _qdf_trace_spinlock(txt: str) -> str:
        marker = "/* COS17_QDF_TRACE_SPINLOCK_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (rec->code >= QDF_DP_TRACE_MAX) {\n"
            "\t\tQDF_TRACE_ERROR(QDF_MODULE_ID_QDF,\n"
            '\t\t\t\t"invalid record code %u, max code %u",\n'
            "\t\t\t\trec->code, QDF_DP_TRACE_MAX);\n"
            "\t\treturn;\n"
            "\t}"
        )
        new = (
            "\tif (rec->code >= QDF_DP_TRACE_MAX) {\n"
            "\t\tQDF_TRACE_ERROR(QDF_MODULE_ID_QDF,\n"
            '\t\t\t\t"invalid record code %u, max code %u",\n'
            "\t\t\t\trec->code, QDF_DP_TRACE_MAX);\n"
            f"\t\tspin_unlock_bh(&l_dp_trace_lock); {marker}\n"
            "\t\treturn;\n"
            "\t}"
        )
        assert old in txt, "Anchor qdf_dp_trace spin_unlock leak not found in qdf_trace.c"
        return txt.replace(old, new, 1)

    qdf_trace_path = os.path.join(kroot, "drivers/staging/qca-wifi-host-cmn/qdf/linux/src/qdf_trace.c")
    if os.path.exists(qdf_trace_path):
        patch_file(qdf_trace_path, "qdf_trace.c spin_unlock_bh leak fix", _qdf_trace_spinlock)

    def _wma_vdev_down_null(txt: str) -> str:
        marker = "/* COS17_WMA_VDEV_DOWN_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tuint8_t vdev_id;\n"
            "\tstruct wma_txrx_node *iface = &wma->interfaces[resp->vdev_id];\n"
            "\tuint32_t vdev_stop_type;\n"
            "\tQDF_STATUS status;\n\n"
            "\tif (!resp) {\n"
            '\t\twma_err("req is NULL");\n'
            "\t\treturn;\n"
            "\t}\n\n"
            "\tvdev_id = resp->vdev_id;"
        )
        new = (
            "\tuint8_t vdev_id;\n"
            "\tstruct wma_txrx_node *iface;\n"
            "\tuint32_t vdev_stop_type;\n"
            "\tQDF_STATUS status;\n\n"
            f"\tif (!wma || !resp) {{ {marker}\n"
            '\t\twma_err("req is NULL");\n'
            "\t\treturn;\n"
            "\t}\n\n"
            "\tvdev_id = resp->vdev_id;\n"
            "\tif (vdev_id >= wma->max_bssid) {\n"
            '\t\twma_err("Invalid vdev_id %u", vdev_id);\n'
            "\t\tqdf_mem_free(resp);\n"
            "\t\treturn;\n"
            "\t}\n"
            "\tiface = &wma->interfaces[vdev_id];"
        )
        assert old in txt, "Anchor wma_send_vdev_down not found in wma_dev_if.c"
        return txt.replace(old, new, 1)

    wma_dev_if_path = os.path.join(kroot, "drivers/staging/qcacld-3.0/core/wma/src/wma_dev_if.c")
    if os.path.exists(wma_dev_if_path):
        patch_file(wma_dev_if_path, "wma_dev_if.c vdev_down NULL/bounds fix", _wma_vdev_down_null)

    def _ipa_holb_mutex(txt: str) -> str:
        marker = "/* COS17_IPA_HOLB_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tclient_idx = ipa3_get_holb_client_idx_by_ch(gsi_ch);\n"
            "\tif (client_idx == -EINVAL) {\n"
            '\t\tIPAERR("Invalid client with GSI chan %d\\n", gsi_ch);\n'
            "\t\treturn client_idx;\n"
            "\t}"
        )
        new = (
            "\tclient_idx = ipa3_get_holb_client_idx_by_ch(gsi_ch);\n"
            "\tif (client_idx == -EINVAL) {\n"
            '\t\tIPAERR("Invalid client with GSI chan %d\\n", gsi_ch);\n'
            f"\t\tmutex_unlock(&ipa3_ctx->uc_ctx.holb_monitor.uc_holb_lock); {marker}\n"
            "\t\treturn client_idx;\n"
            "\t}"
        )
        assert old in txt, "Anchor uc_holb_lock leak not found in ipa_uc_holb_monitor.c"
        return txt.replace(old, new, 1)

    ipa_holb_path = os.path.join(kroot, "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_uc_holb_monitor.c")
    if os.path.exists(ipa_holb_path):
        patch_file(ipa_holb_path, "ipa_uc_holb_monitor.c mutex_unlock leak fix", _ipa_holb_mutex)

    def _pci_msm_list_safe(txt: str) -> str:
        marker = "/* COS17_PCI_MSM_LIST_SAFE_FIX */"
        if marker in txt:
            return txt
        decl_old = (
            "\tstruct msm_pcie_device_info *dev_info;\n\n"
            "\tmutex_lock(&pcie_drv.drv_lock);"
        )
        decl_new = (
            f"\tstruct msm_pcie_device_info *dev_info, *tmp; {marker}\n\n"
            "\tmutex_lock(&pcie_drv.drv_lock);"
        )
        assert decl_old in txt, "Anchor msm_pcie_remove decl not found in pci-msm.c"
        txt = txt.replace(decl_old, decl_new, 1)

        loop_old = (
            "\tlist_for_each_entry(dev_info, &msm_pcie_dev[rc_idx].enum_ep_list,\n"
            "\t\t\t    pcidev_node) {\n"
            "\t\tlist_del(&dev_info->pcidev_node);\n"
            "\t\tkfree(dev_info);\n"
            "\t}\n\n"
            "\tlist_for_each_entry(dev_info, &msm_pcie_dev[rc_idx].susp_ep_list,\n"
            "\t\t\t    pcidev_node) {\n"
            "\t\tlist_del(&dev_info->pcidev_node);\n"
            "\t\tkfree(dev_info);\n"
            "\t}"
        )
        loop_new = (
            "\tlist_for_each_entry_safe(dev_info, tmp, &msm_pcie_dev[rc_idx].enum_ep_list,\n"
            "\t\t\t\t pcidev_node) {\n"
            "\t\tlist_del(&dev_info->pcidev_node);\n"
            "\t\tkfree(dev_info);\n"
            "\t}\n\n"
            "\tlist_for_each_entry_safe(dev_info, tmp, &msm_pcie_dev[rc_idx].susp_ep_list,\n"
            "\t\t\t\t pcidev_node) {\n"
            "\t\tlist_del(&dev_info->pcidev_node);\n"
            "\t\tkfree(dev_info);\n"
            "\t}"
        )
        assert loop_old in txt, "Anchor msm_pcie_remove loops not found in pci-msm.c"
        return txt.replace(loop_old, loop_new, 1)

    pci_msm_path = os.path.join(kroot, "drivers/pci/controller/pci-msm.c")
    if os.path.exists(pci_msm_path):
        patch_file(pci_msm_path, "pci-msm.c list_for_each_entry_safe UAF fix", _pci_msm_list_safe)

    # 34. Round 3 TEE (qseecom_remove sleep-in-spinlock) & Haptic (aw8624 ioctl mutex deadlock)
    def _qseecom_remove_spinlock(txt: str) -> str:
        marker = "/* COS17_QSEECOM_REMOVE_SPINLOCK_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct qseecom_registered_kclient_list *kclient = NULL;\n"
            "\tstruct qseecom_registered_kclient_list *kclient_tmp = NULL;\n"
            "\tunsigned long flags = 0;\n"
            "\tint ret = 0;\n\n"
            "\tatomic_set(&qseecom.qseecom_state, QSEECOM_STATE_NOT_READY);\n"
            "\tspin_lock_irqsave(&qseecom.registered_kclient_list_lock, flags);\n\n"
            "\tlist_for_each_entry_safe(kclient, kclient_tmp,\n"
            "\t\t&qseecom.registered_kclient_list_head, list) {\n\n"
            "\t\t/* Break the loop if client handle is NULL */\n"
            "\t\tif (!kclient->handle) {\n"
            "\t\t\tlist_del(&kclient->list);\n"
            "\t\t\tkzfree(kclient);\n"
            "\t\t\tbreak;\n"
            "\t\t}\n\n"
            "\t\tlist_del(&kclient->list);\n"
            "\t\tmutex_lock(&app_access_lock);\n"
            "\t\tret = qseecom_unload_app(kclient->handle->dev, false);\n"
            "\t\tmutex_unlock(&app_access_lock);\n"
            "\t\tif (!ret) {\n"
            "\t\t\tkzfree(kclient->handle->dev);\n"
            "\t\t\tkzfree(kclient->handle);\n"
            "\t\t\tkzfree(kclient);\n"
            "\t\t}\n"
            "\t}\n\n"
            "\tspin_unlock_irqrestore(&qseecom.registered_kclient_list_lock, flags);"
        )
        new = (
            f"\tstruct qseecom_registered_kclient_list *kclient = NULL; {marker}\n"
            "\tunsigned long flags = 0;\n"
            "\tint ret = 0;\n\n"
            "\tatomic_set(&qseecom.qseecom_state, QSEECOM_STATE_NOT_READY);\n"
            "\tspin_lock_irqsave(&qseecom.registered_kclient_list_lock, flags);\n\n"
            "\twhile (!list_empty(&qseecom.registered_kclient_list_head)) {\n"
            "\t\tkclient = list_first_entry(&qseecom.registered_kclient_list_head,\n"
            "\t\t\tstruct qseecom_registered_kclient_list, list);\n"
            "\t\tlist_del(&kclient->list);\n"
            "\t\tspin_unlock_irqrestore(&qseecom.registered_kclient_list_lock, flags);\n\n"
            "\t\t/* Break the loop if client handle is NULL */\n"
            "\t\tif (!kclient->handle) {\n"
            "\t\t\tkzfree(kclient);\n"
            "\t\t\tspin_lock_irqsave(&qseecom.registered_kclient_list_lock, flags);\n"
            "\t\t\tbreak;\n"
            "\t\t}\n\n"
            "\t\tmutex_lock(&app_access_lock);\n"
            "\t\tret = qseecom_unload_app(kclient->handle->dev, false);\n"
            "\t\tmutex_unlock(&app_access_lock);\n"
            "\t\tif (!ret) {\n"
            "\t\t\tkzfree(kclient->handle->dev);\n"
            "\t\t\tkzfree(kclient->handle);\n"
            "\t\t\tkzfree(kclient);\n"
            "\t\t}\n"
            "\t\tspin_lock_irqsave(&qseecom.registered_kclient_list_lock, flags);\n"
            "\t}\n\n"
            "\tspin_unlock_irqrestore(&qseecom.registered_kclient_list_lock, flags);"
        )
        assert old in txt, "Anchor qseecom_remove spinlock loop not found in qseecom.c"
        return txt.replace(old, new, 1)

    qseecom_path = os.path.join(kroot, "drivers/misc/qseecom.c")
    if os.path.exists(qseecom_path):
        patch_file(qseecom_path, "qseecom.c qseecom_remove sleep-in-spinlock fix", _qseecom_remove_spinlock)

    def _aw8624_ioctl_mutex(txt: str) -> str:
        marker = "/* COS17_AW8624_IOCTL_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (_IOC_TYPE(cmd) != AW8624_HAPTIC_IOCTL_MAGIC) {\n"
            '\t\tdev_err(aw8624->dev, "%s: cmd magic err\\n", __func__);\n'
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        new = (
            "\tif (_IOC_TYPE(cmd) != AW8624_HAPTIC_IOCTL_MAGIC) {\n"
            '\t\tdev_err(aw8624->dev, "%s: cmd magic err\\n", __func__);\n'
            f"\t\tmutex_unlock(&aw8624->lock); {marker}\n"
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        assert old in txt, "Anchor aw8624_file_unlocked_ioctl not found in aw8624.c"
        return txt.replace(old, new, 1)

    aw8624_path = os.path.join(kroot, "drivers/input/misc/aw8622x_haptic/aw8624.c")
    if os.path.exists(aw8624_path):
        patch_file(aw8624_path, "aw8624.c ioctl mutex_unlock leak fix", _aw8624_ioctl_mutex)

    # 35. Round 3 Touch fixes: goodix palm NULL deref, focaltech sysfs/test safety, xiaomi_touch KASLR leak
    def _goodix_palm_null(txt: str) -> str:
        marker = "/* COS17_GOODIX_PALM_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "static int goodix_palm_sensor_write(int value)\n"
            "{\n"
            "\tstruct goodix_ts_hw_ops *hw_ops = goodix_core_data->hw_ops;\n"
            "\tint ret = 0;\n\n"
            '\tts_info("palm sensor value : %d", value);\n'
            "\tif (!goodix_core_data) {\n"
            '\t\tts_err("goodix core data os NULL");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n\n"
            "\tgoodix_core_data->palm_status = value;\n"
            "\tif (goodix_core_data->work_status == TP_NORMAL)\n"
            "\t\tret = hw_ops->palm_on(goodix_core_data, !!value);\n\n"
            "\treturn ret;\n"
            "}"
        )
        new = (
            "static int goodix_palm_sensor_write(int value)\n"
            "{\n"
            f"\tstruct goodix_ts_hw_ops *hw_ops; {marker}\n"
            "\tint ret = 0;\n\n"
            '\tts_info("palm sensor value : %d", value);\n'
            "\tif (!goodix_core_data) {\n"
            '\t\tts_err("goodix core data os NULL");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n"
            "\thw_ops = goodix_core_data->hw_ops;\n\n"
            "\tgoodix_core_data->palm_status = value;\n"
            "\tif (goodix_core_data->work_status == TP_NORMAL && hw_ops && hw_ops->palm_on)\n"
            "\t\tret = hw_ops->palm_on(goodix_core_data, !!value);\n\n"
            "\treturn ret;\n"
            "}"
        )
        assert old in txt, "Anchor goodix_palm_sensor_write not found in goodix_ts_core.c"
        return txt.replace(old, new, 1)

    goodix_palm_path = os.path.join(kroot, "drivers/input/touchscreen/goodix_9916/goodix_ts_core.c")
    if os.path.exists(goodix_palm_path):
        patch_file(goodix_palm_path, "goodix_ts_core.c goodix_palm_sensor_write NULL fix", _goodix_palm_null)

    def _fts_printbuf_null(txt: str) -> str:
        marker = "/* COS17_FOCALTECH_PRINTBUF_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "    tmpbuf = kzalloc(tmplen, GFP_KERNEL);\n\n"
            "    for (i = 0; i < length; i = i + tmpline) {"
        )
        new = (
            "    tmpbuf = kzalloc(tmplen, GFP_KERNEL);\n"
            f"    if (!tmpbuf) {marker}\n"
            "        return;\n\n"
            "    for (i = 0; i < length; i = i + tmpline) {"
        )
        assert old in txt, "Anchor print_buffer kzalloc not found in focaltech_test.c"
        return txt.replace(old, new, 1)

    fts_test_r3_path = os.path.join(kroot, "drivers/input/touchscreen/focaltech_3680/focaltech_test/focaltech_test.c")
    if os.path.exists(fts_test_r3_path):
        patch_file(fts_test_r3_path, "focaltech_test.c print_buffer NULL check fix", _fts_printbuf_null)

    def _fts_sysfs_safety(txt: str) -> str:
        marker = "/* COS17_FOCALTECH_SYSFS_SAFETY_FIX */"
        if marker in txt:
            return txt
        irq_old = (
            "static ssize_t fts_irq_show(\n"
            "    struct device *dev, struct device_attribute *attr, char *buf)\n"
            "{\n"
            "    ssize_t count = 0;\n"
            "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
            "    struct irq_desc *desc = irq_to_desc(ts_data->irq);\n\n"
            '    count = snprintf(buf, PAGE_SIZE, "irq_depth:%d\\n", desc->depth);'
        )
        irq_new = (
            "static ssize_t fts_irq_show(\n"
            "    struct device *dev, struct device_attribute *attr, char *buf)\n"
            "{\n"
            f"    ssize_t count = 0; {marker}\n"
            "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
            "    struct irq_desc *desc = irq_to_desc(ts_data->irq);\n\n"
            "    if (!desc)\n"
            "        return -EINVAL;\n\n"
            '    count = scnprintf(buf, PAGE_SIZE, "irq_depth:%d\\n", desc->depth);'
        )
        assert irq_old in txt, "Anchor fts_irq_show not found in focaltech_ex_fun.c"
        txt = txt.replace(irq_old, irq_new, 1)

        hex_old = (
            "        if ((single >= '0') && (single <= '9')) {\n"
            "            value += (single - '0') * base;\n"
            "        } else if ((single >= 'a') && (single <= 'z')) {\n"
            "            value += (single - 'a' + 10) * base;\n"
            "        } else if ((single >= 'A') && (single <= 'Z')) {"
        )
        hex_new = (
            "        if ((single >= '0') && (single <= '9')) {\n"
            "            value += (single - '0') * base;\n"
            "        } else if ((single >= 'a') && (single <= 'f')) {\n"
            "            value += (single - 'a' + 10) * base;\n"
            "        } else if ((single >= 'A') && (single <= 'F')) {"
        )
        assert hex_old in txt, "Anchor shex_to_int not found in focaltech_ex_fun.c"
        txt = txt.replace(hex_old, hex_new, 1)

        rw_old = (
            "            } else {\n"
            "                char reg;\n"
            "                reg = rw_op.reg & 0xFF;\n\n"
            "                rw_op.res = fts_read(&reg, 1, rw_op.opbuf, rw_op.len);\n"
            "            }"
        )
        rw_new = (
            "            } else if (rw_op.opbuf && rw_op.len > 0) {\n"
            "                char reg;\n"
            "                reg = rw_op.reg & 0xFF;\n\n"
            "                rw_op.res = fts_read(&reg, 1, rw_op.opbuf, rw_op.len);\n"
            "            } else {\n"
            "                rw_op.res = -EINVAL;\n"
            "            }"
        )
        assert rw_old in txt, "Anchor fts_tprwreg_store read not found in focaltech_ex_fun.c"
        txt = txt.replace(rw_old, rw_new, 1)

        wr_old = (
            "            } else {\n"
            "                rw_op.res = fts_write(rw_op.opbuf, rw_op.len);\n"
            "            }"
        )
        wr_new = (
            "            } else if (rw_op.opbuf && rw_op.len > 0) {\n"
            "                rw_op.res = fts_write(rw_op.opbuf, rw_op.len);\n"
            "            } else {\n"
            "                rw_op.res = -EINVAL;\n"
            "            }"
        )
        assert wr_old in txt, "Anchor fts_tprwreg_store write not found in focaltech_ex_fun.c"
        txt = txt.replace(wr_old, wr_new, 1)

        assert "snprintf(buf + count, PAGE_SIZE," in txt, "Anchor snprintf(buf + count, PAGE_SIZE, missing in focaltech_ex_fun.c"
        txt = txt.replace("snprintf(buf + count, PAGE_SIZE,", "scnprintf(buf + count, PAGE_SIZE - count,")
        txt = txt.replace("snprintf(buf, PAGE_SIZE,", "scnprintf(buf, PAGE_SIZE,")
        return txt

    fts_ex_fun_r3_path = os.path.join(kroot, "drivers/input/touchscreen/focaltech_3680/focaltech_ex_fun.c")
    if os.path.exists(fts_ex_fun_r3_path):
        patch_file(fts_ex_fun_r3_path, "focaltech_ex_fun.c sysfs scnprintf, desc NULL, shex & rw_op fix", _fts_sysfs_safety)

    def _fts_ex_mode_scnprintf(txt: str) -> str:
        marker = "/* COS17_FOCALTECH_SCNPRINTF_FIX */"
        if marker in txt:
            return txt
        assert "snprintf(buf + count, PAGE_SIZE," in txt, "Anchor snprintf missing in focaltech_ex_mode.c"
        txt = txt.replace(
            "static ssize_t fts_glove_mode_show(",
            f"static ssize_t fts_glove_mode_show( {marker}",
            1,
        )
        return txt.replace("snprintf(buf + count, PAGE_SIZE,", "scnprintf(buf + count, PAGE_SIZE - count,")

    fts_ex_mode_path = os.path.join(kroot, "drivers/input/touchscreen/focaltech_3680/focaltech_ex_mode.c")
    if os.path.exists(fts_ex_mode_path):
        patch_file(fts_ex_mode_path, "focaltech_ex_mode.c scnprintf PAGE_SIZE - count fix", _fts_ex_mode_scnprintf)

    def _fts_gesture_scnprintf(txt: str) -> str:
        marker = "/* COS17_FOCALTECH_SCNPRINTF_FIX */"
        if marker in txt:
            return txt
        assert "snprintf(buf + count, PAGE_SIZE," in txt, "Anchor snprintf missing in focaltech_gesture.c"
        txt = txt.replace(
            "static ssize_t fts_gesture_show(",
            f"static ssize_t fts_gesture_show( {marker}",
            1,
        )
        txt = txt.replace("snprintf(buf + count, PAGE_SIZE,", "scnprintf(buf + count, PAGE_SIZE - count,")
        return txt.replace("snprintf(buf, PAGE_SIZE,", "scnprintf(buf, PAGE_SIZE,")

    fts_gesture_path = os.path.join(kroot, "drivers/input/touchscreen/focaltech_3680/focaltech_gesture.c")
    if os.path.exists(fts_gesture_path):
        patch_file(fts_gesture_path, "focaltech_gesture.c scnprintf PAGE_SIZE - count fix", _fts_gesture_scnprintf)

    def _xiaomi_touch_no_kaslr_leak(txt: str) -> str:
        marker = "/* COS17_XIAOMI_TOUCH_NO_KASLR_LEAK */"
        if marker in txt:
            return txt
        old = '\tpr_info("%s: kernel base:%lld, phy base:%lld\\n", __func__,\t(unsigned long)pdata->raw_data, (unsigned long)pdata->phy_base);'
        assert old in txt, "Anchor raw_data/phy_base pr_info not found in xiaomi_touch.c"
        return txt.replace(old, f"\t{marker}", 1)

    xiaomi_touch_r3_path = os.path.join(kroot, "drivers/input/touchscreen/xiaomi/xiaomi_touch.c")
    if os.path.exists(xiaomi_touch_r3_path):
        patch_file(xiaomi_touch_r3_path, "xiaomi_touch.c strip raw kernel/phys addr dmesg leak", _xiaomi_touch_no_kaslr_leak)

    # 36. Round 4 Camera mutex deadlock fixes: cam_sensor_core, cam_lrme_hw_core, cam_top_tpg_ver1
    def _cam_sensor_mutex(txt: str) -> str:
        marker = "/* COS17_CAM_SENSOR_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\t\trc = s_ctrl->bridge_intf.crm_cb->notify_timer(&timer);\n"
            "\t\t\tif (rc) {\n"
            "\t\t\t\tCAM_ERR(CAM_SENSOR,\n"
            '\t\t\t\t\t"Enable CRM SOF freeze timer failed rc: %d",\n'
            "\t\t\t\t\trc);\n"
            "\t\t\t\treturn rc;\n"
            "\t\t\t}"
        )
        new = (
            "\t\t\trc = s_ctrl->bridge_intf.crm_cb->notify_timer(&timer);\n"
            "\t\t\tif (rc) {\n"
            "\t\t\t\tCAM_ERR(CAM_SENSOR,\n"
            '\t\t\t\t\t"Enable CRM SOF freeze timer failed rc: %d",\n'
            "\t\t\t\t\trc);\n"
            f"\t\t\t\tgoto release_mutex; {marker}\n"
            "\t\t\t}"
        )
        assert old in txt, "Anchor notify_timer return rc not found in cam_sensor_core.c"
        return txt.replace(old, new, 1)

    cam_sensor_r4_path = os.path.join(kroot, "techpack/camera/drivers/cam_sensor_module/cam_sensor/cam_sensor_core.c")
    if os.path.exists(cam_sensor_r4_path):
        patch_file(cam_sensor_r4_path, "cam_sensor_core.c notify_timer mutex_unlock leak fix", _cam_sensor_mutex)

    def _cam_lrme_mutex(txt: str) -> str:
        marker = "/* COS17_CAM_LRME_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (lrme_core->req_submit != NULL) {\n"
            '\t\tCAM_ERR(CAM_LRME, "req_submit is not NULL");\n'
            "\t\treturn -EBUSY;\n"
            "\t}"
        )
        new = (
            "\tif (lrme_core->req_submit != NULL) {\n"
            '\t\tCAM_ERR(CAM_LRME, "req_submit is not NULL");\n'
            f"\t\tmutex_unlock(&lrme_hw->hw_mutex); {marker}\n"
            "\t\treturn -EBUSY;\n"
            "\t}"
        )
        assert old in txt, "Anchor req_submit mutex_unlock leak not found in cam_lrme_hw_core.c"
        return txt.replace(old, new, 1)

    cam_lrme_path = os.path.join(kroot, "techpack/camera/drivers/cam_lrme/lrme_hw_mgr/lrme_hw/cam_lrme_hw_core.c")
    if os.path.exists(cam_lrme_path):
        patch_file(cam_lrme_path, "cam_lrme_hw_core.c hw_mutex unlock leak fix", _cam_lrme_mutex)

    def _cam_tpg_mutex(txt: str) -> str:
        marker = "/* COS17_CAM_TPG_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\trc = cam_top_tpg_get_format(reserv->in_port[0]->format,\n"
            "\t\t\t&encode_format);\n"
            "\t\tif (rc)\n"
            "\t\t\treturn rc;\n\n"
            "\t\ttpg_data->dt_cfg[i].data_type = reserv->in_port[i]->dt;"
        )
        new = (
            "\t\trc = cam_top_tpg_get_format(reserv->in_port[i]->format,\n"
            "\t\t\t&encode_format);\n"
            "\t\tif (rc)\n"
            f"\t\t\tgoto error; {marker}\n\n"
            "\t\ttpg_data->dt_cfg[i].data_type = reserv->in_port[i]->dt;"
        )
        assert old in txt, "Anchor multi-DT get_format not found in cam_top_tpg_ver1.c"
        return txt.replace(old, new, 1)

    cam_tpg_path = os.path.join(kroot, "techpack/camera/drivers/cam_isp/isp_hw_mgr/isp_hw/top_tpg/cam_top_tpg_ver1.c")
    if os.path.exists(cam_tpg_path):
        patch_file(cam_tpg_path, "cam_top_tpg_ver1.c mutex_unlock & port index fix", _cam_tpg_mutex)

    # 37. Round 4 Audio, PCI-MSM & Slimbus safety fixes
    def _msm_transcode_mutex(txt: str) -> str:
        marker = "/* COS17_MSM_TRANSCODE_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tmutex_lock(&trans->lock);\n\n"
            "\trtd = snd_pcm_substream_chip(cstream);\n"
            "\tif (!rtd) {\n"
            '\t\tpr_err("%s: rtd is NULL\\n", __func__);\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n"
            "\tcomponent = snd_soc_rtdcom_lookup(rtd, DRV_NAME);\n"
            "\tif (!component) {\n"
            '\t\tpr_err("%s: component is NULL\\n", __func__);\n'
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        new = (
            "\tmutex_lock(&trans->lock);\n\n"
            "\trtd = snd_pcm_substream_chip(cstream);\n"
            f"\tif (!rtd) {{ {marker}\n"
            '\t\tpr_err("%s: rtd is NULL\\n", __func__);\n'
            "\t\tret = -EINVAL;\n"
            "\t\tgoto exit;\n"
            "\t}\n"
            "\tcomponent = snd_soc_rtdcom_lookup(rtd, DRV_NAME);\n"
            "\tif (!component) {\n"
            '\t\tpr_err("%s: component is NULL\\n", __func__);\n'
            "\t\tret = -EINVAL;\n"
            "\t\tgoto exit;\n"
            "\t}"
        )
        assert old in txt, "Anchor msm_transcode_loopback_set_params not found in msm-transcode-loopback-q6-v2.c"
        return txt.replace(old, new, 1)

    msm_transcode_path = os.path.join(kroot, "techpack/audio/asoc/msm-transcode-loopback-q6-v2.c")
    if os.path.exists(msm_transcode_path):
        patch_file(msm_transcode_path, "msm-transcode-loopback-q6-v2.c mutex_unlock leak fix", _msm_transcode_mutex)

    def _tfa_dsp_kmalloc(txt: str) -> str:
        marker = "/* COS17_TFA_DSP_KMALLOC_FIX */"
        if marker in txt:
            return txt
        s1_old = (
            "\t\t\tblob = kmalloc(64 * 1024, GFP_KERNEL); // max length is 64k\n"
            "\t\t\tlen = tfa_tib_dsp_msgmulti(tfa, -1, (const char*)blob);"
        )
        s1_new = (
            "\t\t\tblob = kmalloc(64 * 1024, GFP_KERNEL); // max length is 64k\n"
            f"\t\t\tif (!blob) {{ {marker}\n"
            "\t\t\t\tif (intbuf) {\n"
            "\t\t\t\t\tkmem_cache_free(tfa->cachep, intbuf);\n"
            "\t\t\t\t\tintbuf = NULL;\n"
            "\t\t\t\t}\n"
            "\t\t\t\treturn Tfa98xx_Error_Fail;\n"
            "\t\t\t}\n"
            "\t\t\tlen = tfa_tib_dsp_msgmulti(tfa, -1, (const char*)blob);\n"
            "\t\t\tif (len < 0) {\n"
            "\t\t\t\tkfree(blob);\n"
            "\t\t\t\tif (intbuf) {\n"
            "\t\t\t\t\tkmem_cache_free(tfa->cachep, intbuf);\n"
            "\t\t\t\t\tintbuf = NULL;\n"
            "\t\t\t\t}\n"
            "\t\t\t\treturn Tfa98xx_Error_Fail;\n"
            "\t\t\t}"
        )
        assert s1_old in txt, "Anchor 64k blob #1 not found in tfa_dsp.c"
        txt = txt.replace(s1_old, s1_new, 1)

        s2_old = (
            "\t\t\tblob = kmalloc(64 * 1024, GFP_KERNEL); //max length is 64k\n"
            "\t\t\tlength = tfa_tib_dsp_msgmulti(tfa, -1, (const char*)blob);"
        )
        s2_new = (
            "\t\t\tblob = kmalloc(64 * 1024, GFP_KERNEL); //max length is 64k\n"
            "\t\t\tif (!blob) {\n"
            "\t\t\t\tif (intbuf) {\n"
            "\t\t\t\t\tkmem_cache_free(tfa->cachep, intbuf);\n"
            "\t\t\t\t\tintbuf = NULL;\n"
            "\t\t\t\t}\n"
            "\t\t\t\tlastmessage = 0;\n"
            "\t\t\t\treturn Tfa98xx_Error_Fail;\n"
            "\t\t\t}\n"
            "\t\t\tlength = tfa_tib_dsp_msgmulti(tfa, -1, (const char*)blob);\n"
            "\t\t\tif (length < 0) {\n"
            "\t\t\t\tkfree(blob);\n"
            "\t\t\t\tif (intbuf) {\n"
            "\t\t\t\t\tkmem_cache_free(tfa->cachep, intbuf);\n"
            "\t\t\t\t\tintbuf = NULL;\n"
            "\t\t\t\t}\n"
            "\t\t\t\tlastmessage = 0;\n"
            "\t\t\t\treturn Tfa98xx_Error_Fail;\n"
            "\t\t\t}"
        )
        assert s2_old in txt, "Anchor 64k blob #2 not found in tfa_dsp.c"
        return txt.replace(s2_old, s2_new, 1)

    tfa_dsp_path = os.path.join(kroot, "techpack/audio/asoc/codecs/tfa9874/src/tfa_dsp.c")
    if os.path.exists(tfa_dsp_path):
        patch_file(tfa_dsp_path, "tfa_dsp.c 64KB kmalloc NULL & len checks", _tfa_dsp_kmalloc)

    def _tfa_container_buf_null(txt: str) -> str:
        marker = "/* COS17_TFA_CONTAINER_BUF_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (length == -1) {\n"
            "\t\tint i;\n"
            "\t\t/* set last length field to zero */"
        )
        new = (
            "\tif (length == -1) {\n"
            "\t\tint i;\n"
            f"\t\tif (!buf) {{ {marker}\n"
            "\t\t\tkfree(blob);\n"
            "\t\t\tblob = NULL;\n"
            "\t\t\treturn -1;\n"
            "\t\t}\n"
            "\t\t/* set last length field to zero */"
        )
        assert old in txt, "Anchor length == -1 not found in tfa_container.c"
        return txt.replace(old, new, 1)

    tfa_cnt_r4_path = os.path.join(kroot, "techpack/audio/asoc/codecs/tfa9874/src/tfa_container.c")
    if os.path.exists(tfa_cnt_r4_path):
        patch_file(tfa_cnt_r4_path, "tfa_container.c buf NULL check in flush branch", _tfa_container_buf_null)

    def _pci_msm_probe_mutex(txt: str) -> str:
        marker = "/* COS17_PCI_MSM_PROBE_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (size) {\n"
            "\t\tpcie_dev->filtered_bdfs = devm_kzalloc(&pdev->dev, size,\n"
            "\t\t\t\t\t\t       GFP_KERNEL);\n"
            "\t\tif (!pcie_dev->filtered_bdfs)\n"
            "\t\t\treturn -ENOMEM;"
        )
        new = (
            "\tif (size) {\n"
            "\t\tpcie_dev->filtered_bdfs = devm_kzalloc(&pdev->dev, size,\n"
            "\t\t\t\t\t\t       GFP_KERNEL);\n"
            "\t\tif (!pcie_dev->filtered_bdfs) {\n"
            "\t\t\tret = -ENOMEM;\n"
            f"\t\t\tgoto decrease_rc_num; {marker}\n"
            "\t\t}"
        )
        assert old in txt, "Anchor filtered_bdfs mutex leak not found in pci-msm.c"
        return txt.replace(old, new, 1)

    pci_msm_r4_path = os.path.join(kroot, "drivers/pci/controller/pci-msm.c")
    if os.path.exists(pci_msm_r4_path):
        patch_file(pci_msm_r4_path, "pci-msm.c probe filtered_bdfs mutex_unlock fix", _pci_msm_probe_mutex)

    def _slimbus_mutex(txt: str) -> str:
        marker = "/* COS17_SLIMBUS_MUTEX_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\tif (ctrl->ports[pn].state == SLIM_P_CFG)\n"
            "\t\t\treturn -EISCONN;\n"
            "\t\tctrl->ports[pn].cfg = *cfg;"
        )
        new = (
            "\t\tif (ctrl->ports[pn].state == SLIM_P_CFG) {\n"
            f"\t\t\tmutex_unlock(&ctrl->sched.m_reconf); {marker}\n"
            "\t\t\treturn -EISCONN;\n"
            "\t\t}\n"
            "\t\tctrl->ports[pn].cfg = *cfg;"
        )
        assert old in txt, "Anchor slim_config_mgrports not found in slimbus.c"
        return txt.replace(old, new, 1)

    slimbus_path = os.path.join(kroot, "drivers/slimbus/slimbus.c")
    if os.path.exists(slimbus_path):
        patch_file(slimbus_path, "slimbus.c slim_config_mgrports mutex_unlock fix", _slimbus_mutex)

    def _slim_msm_oob(txt: str) -> str:
        marker = "/* COS17_SLIM_MSM_OOB_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct slim_port_cfg cfg = dev->ctrl.ports[portnum].cfg;\n\n"
            "\tif (!dev) {\n"
            '\t\tpr_err("%s:Dev node is null\\n", __func__);\n'
            "\t\treturn;\n"
            "\t}\n"
            "\tif (portnum >= dev->port_nums) {\n"
            '\t\tpr_err("%s:Invalid port\\n", __func__);\n'
            "\t\treturn;\n"
            "\t}\n"
            "\tctrl = &dev->ctrl;"
        )
        new = (
            f"\tstruct slim_port_cfg cfg; {marker}\n\n"
            "\tif (!dev) {\n"
            '\t\tpr_err("%s:Dev node is null\\n", __func__);\n'
            "\t\treturn;\n"
            "\t}\n"
            "\tif (portnum >= dev->port_nums) {\n"
            '\t\tpr_err("%s:Invalid port\\n", __func__);\n'
            "\t\treturn;\n"
            "\t}\n"
            "\tcfg = dev->ctrl.ports[portnum].cfg;\n"
            "\tctrl = &dev->ctrl;"
        )
        assert old in txt, "Anchor msm_hw_set_port not found in slim-msm.c"
        return txt.replace(old, new, 1)

    slim_msm_path = os.path.join(kroot, "drivers/slimbus/slim-msm.c")
    if os.path.exists(slim_msm_path):
        patch_file(slim_msm_path, "slim-msm.c msm_hw_set_port OOB & NULL check order fix", _slim_msm_oob)

    # 38. Round 4 Display & FastRPC NULL-deref fixes
    def _sde_plane_ctl_null(txt: str) -> str:
        marker = "/* COS17_SDE_PLANE_CTL_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tctl = mixer->hw_ctl;\n"
            "\tif (!mixer) {\n"
            '\t\tDRM_ERROR("invalid ctl %pK\\n", ctl);'
        )
        new = (
            "\tctl = mixer->hw_ctl;\n"
            f"\tif (!ctl) {{ {marker}\n"
            '\t\tDRM_ERROR("invalid ctl %pK\\n", ctl);'
        )
        assert old in txt, "Anchor invalid ctl !mixer copy-paste bug not found in sde_plane.c"
        return txt.replace(old, new, 1)

    sde_plane_path = os.path.join(kroot, "techpack/display/msm/sde/sde_plane.c")
    if os.path.exists(sde_plane_path):
        patch_file(sde_plane_path, "sde_plane.c ctl NULL check copy-paste fix", _sde_plane_ctl_null)

    def _dsi_display_null(txt: str) -> str:
        marker = "/* COS17_DSI_DISPLAY_NULL_FIX */"
        if marker in txt:
            return txt
        s1_old = (
            "\tstruct dsi_display *display = file->private_data;\n"
            "\tchar *buf;\n"
            "\tint rc = 0;\n"
            "\tstruct drm_panel_esd_config *esd_config = &display->panel->esd_config;\n"
            "\tu32 esd_trigger;\n"
            "\tsize_t len;\n\n"
            "\tif (!display)\n"
            "\t\treturn -ENODEV;"
        )
        s1_new = (
            "\tstruct dsi_display *display = file->private_data;\n"
            "\tchar *buf;\n"
            "\tint rc = 0;\n"
            f"\tstruct drm_panel_esd_config *esd_config; {marker}\n"
            "\tu32 esd_trigger;\n"
            "\tsize_t len;\n\n"
            "\tif (!display || !display->panel)\n"
            "\t\treturn -ENODEV;\n"
            "\tesd_config = &display->panel->esd_config;"
        )
        assert s1_old in txt, "Anchor debugfs esd deref before NULL not found in dsi_display.c"
        txt = txt.replace(s1_old, s1_new, 1)

        s2_old = (
            "\tstruct dsi_display_ctrl *ctrl;\n"
            "\tstruct dsi_host_common_cfg *host = &display->panel->host_config;\n"
            "\tbool is_split_link, is_cmd_mode;\n"
            "\tu32 num_dfps_rates, timing_mode_count, display_mode_count;\n"
            "\tu32 sublinks_count, mode_idx, array_idx = 0;\n"
            "\tstruct dsi_dyn_clk_caps *dyn_clk_caps;\n"
            "\tint i, start, end, rc = -EINVAL;\n\n"
            "\tif (!display || !out_modes) {\n"
            '\t\tDSI_ERR("Invalid params\\n");\n'
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        s2_new = (
            "\tstruct dsi_display_ctrl *ctrl;\n"
            "\tstruct dsi_host_common_cfg *host;\n"
            "\tbool is_split_link, is_cmd_mode;\n"
            "\tu32 num_dfps_rates, timing_mode_count, display_mode_count;\n"
            "\tu32 sublinks_count, mode_idx, array_idx = 0;\n"
            "\tstruct dsi_dyn_clk_caps *dyn_clk_caps;\n"
            "\tint i, start, end, rc = -EINVAL;\n\n"
            "\tif (!display || !display->panel || !out_modes) {\n"
            '\t\tDSI_ERR("Invalid params\\n");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n"
            "\thost = &display->panel->host_config;"
        )
        assert s2_old in txt, "Anchor dsi_display_get_modes deref before NULL not found in dsi_display.c"
        return txt.replace(s2_old, s2_new, 1)

    dsi_display_path = os.path.join(kroot, "techpack/display/msm/dsi/dsi_display.c")
    if os.path.exists(dsi_display_path):
        patch_file(dsi_display_path, "dsi_display.c defer panel derefs until after NULL checks", _dsi_display_null)

    def _dsi_panel_ops_null(txt: str) -> str:
        marker = "/* COS17_DSI_PANEL_OPS_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct dsi_display_mode *mode;\n"
            "\tconst struct mipi_dsi_host_ops *ops = panel->host->ops;\n\n"
            "\tif (!panel || !panel->cur_mode)\n"
            "\t\treturn -EINVAL;"
        )
        new = (
            "\tstruct dsi_display_mode *mode;\n"
            f"\tconst struct mipi_dsi_host_ops *ops; {marker}\n\n"
            "\tif (!panel || !panel->host || !panel->cur_mode)\n"
            "\t\treturn -EINVAL;\n"
            "\tops = panel->host->ops;"
        )
        assert old in txt, "Anchor panel->host->ops not found in dsi_panel.c"
        return txt.replace(old, new, 1)

    dsi_panel_path = os.path.join(kroot, "techpack/display/msm/dsi/dsi_panel.c")
    if os.path.exists(dsi_panel_path):
        patch_file(dsi_panel_path, "dsi_panel.c defer host->ops deref after NULL check", _dsi_panel_ops_null)

    def _midsi_panel_ops_null(txt: str) -> str:
        marker = "/* COS17_MIDSI_PANEL_OPS_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct dsi_display_mode *mode;\n"
            "\tconst struct mipi_dsi_host_ops *ops = panel->host->ops;\n\n"
            "\tif (!panel || !panel->cur_mode) {\n"
            '\t\tDISP_ERROR("invalid params\\n");\n'
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        new = (
            "\tstruct dsi_display_mode *mode;\n"
            f"\tconst struct mipi_dsi_host_ops *ops; {marker}\n\n"
            "\tif (!panel || !panel->host || !panel->cur_mode) {\n"
            '\t\tDISP_ERROR("invalid params\\n");\n'
            "\t\treturn -EINVAL;\n"
            "\t}\n"
            "\tops = panel->host->ops;"
        )
        assert old in txt, "Anchor panel->host->ops not found in mi_dsi_panel.c"
        return txt.replace(old, new, 1)

    if os.path.exists(midsi_panel_path):
        patch_file(midsi_panel_path, "mi_dsi_panel.c defer host->ops deref after NULL check", _midsi_panel_ops_null)

    def _sde_core_perf_null(txt: str) -> str:
        marker = "/* COS17_SDE_CORE_PERF_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct sde_core_perf *perf = file->private_data;\n"
            "\tstruct sde_perf_cfg *cfg = &perf->catalog->perf;\n"
            "\tu32 perf_mode = 0;\n"
            "\tchar buf[10];\n"
            "\tint ret = 0;\n\n"
            "\tif (!perf)\n"
            "\t\treturn -ENODEV;"
        )
        new = (
            "\tstruct sde_core_perf *perf = file->private_data;\n"
            f"\tstruct sde_perf_cfg *cfg; {marker}\n"
            "\tu32 perf_mode = 0;\n"
            "\tchar buf[10];\n"
            "\tint ret = 0;\n\n"
            "\tif (!perf || !perf->catalog)\n"
            "\t\treturn -ENODEV;\n"
            "\tcfg = &perf->catalog->perf;"
        )
        assert old in txt, "Anchor _sde_core_perf_mode_write not found in sde_core_perf.c"
        return txt.replace(old, new, 1)

    sde_perf_path = os.path.join(kroot, "techpack/display/msm/sde/sde_core_perf.c")
    if os.path.exists(sde_perf_path):
        patch_file(sde_perf_path, "sde_core_perf.c defer catalog->perf deref after NULL check", _sde_core_perf_null)

    def _sde_enc_cmd_null(txt: str) -> str:
        marker = "/* COS17_SDE_ENC_CMD_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct sde_encoder_phys_cmd *cmd_enc =\n"
            "\t\tto_sde_encoder_phys_cmd(phys_enc);\n"
            "\tstruct sde_rm *rm = &phys_enc->sde_kms->rm;\n"
            "\tstruct sde_rm_hw_iter iter;\n"
            "\tint i, instance;\n\n"
            "\tif (!phys_enc || !mode || !adj_mode) {\n"
            '\t\tSDE_ERROR("invalid args\\n");\n'
            "\t\treturn;\n"
            "\t}"
        )
        new = (
            f"\tstruct sde_encoder_phys_cmd *cmd_enc; {marker}\n"
            "\tstruct sde_rm *rm;\n"
            "\tstruct sde_rm_hw_iter iter;\n"
            "\tint i, instance;\n\n"
            "\tif (!phys_enc || !phys_enc->sde_kms || !mode || !adj_mode) {\n"
            '\t\tSDE_ERROR("invalid args\\n");\n'
            "\t\treturn;\n"
            "\t}\n"
            "\tcmd_enc = to_sde_encoder_phys_cmd(phys_enc);\n"
            "\trm = &phys_enc->sde_kms->rm;"
        )
        assert old in txt, "Anchor phys_enc->sde_kms->rm not found in sde_encoder_phys_cmd.c"
        return txt.replace(old, new, 1)

    sde_enc_cmd_path = os.path.join(kroot, "techpack/display/msm/sde/sde_encoder_phys_cmd.c")
    if os.path.exists(sde_enc_cmd_path):
        patch_file(sde_enc_cmd_path, "sde_encoder_phys_cmd.c defer sde_kms deref after NULL check", _sde_enc_cmd_null)

    def _adsprpc_mmap_null(txt: str) -> str:
        marker = "/* COS17_ADSPRPC_MMAP_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct fastrpc_apps *apps = fl->apps;\n"
            "\tint cid = fl->cid;\n"
            "\tstruct fastrpc_channel_ctx *chan = NULL;\n"
            "\tstruct fastrpc_mmap *map = NULL;\n"
            "\tdma_addr_t region_phys = 0;\n"
            "\tvoid *region_vaddr = NULL;\n"
            "\tunsigned long flags;\n"
            "\tint err = 0, vmid, sgl_index = 0;\n"
            "\tstruct scatterlist *sgl = NULL;\n"
            "\tbool take_ref = true;\n\n"
            "\tif (!fl) {\n"
            "\t\terr = -EBADF;\n"
            "\t\tgoto bail;\n"
            "\t}\n"
            "\tcid = fl->cid;"
        )
        new = (
            f"\tstruct fastrpc_apps *apps; {marker}\n"
            "\tint cid;\n"
            "\tstruct fastrpc_channel_ctx *chan = NULL;\n"
            "\tstruct fastrpc_mmap *map = NULL;\n"
            "\tdma_addr_t region_phys = 0;\n"
            "\tvoid *region_vaddr = NULL;\n"
            "\tunsigned long flags;\n"
            "\tint err = 0, vmid, sgl_index = 0;\n"
            "\tstruct scatterlist *sgl = NULL;\n"
            "\tbool take_ref = true;\n\n"
            "\tif (!fl) {\n"
            "\t\terr = -EBADF;\n"
            "\t\tgoto bail;\n"
            "\t}\n"
            "\tapps = fl->apps;\n"
            "\tcid = fl->cid;"
        )
        assert old in txt, "Anchor fastrpc_mmap_create not found in adsprpc.c"
        return txt.replace(old, new, 1)

    adsprpc_path = os.path.join(kroot, "drivers/char/adsprpc.c")
    if os.path.exists(adsprpc_path):
        patch_file(adsprpc_path, "adsprpc.c defer fl->apps/cid deref after NULL check", _adsprpc_mmap_null)

    # 39. Round 4 Touch & WLAN hardening fixes
    def _xiaomi_touch_null(txt: str) -> str:
        marker = "/* COS17_XIAOMI_TOUCH_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct xiaomi_touch_pdata *pdata = file->private_data;\n"
            "\tvoid __user *argp = (void __user *) arg;\n"
            "\tstruct xiaomi_touch_interface *touch_data = NULL;\n"
            "\tstruct xiaomi_touch *dev = pdata->device;\n"
            "\tint user_cmd = _IOC_NR(cmd);\n\n"
            "\tmutex_lock(&dev->mutex);"
        )
        new = (
            "\tstruct xiaomi_touch_pdata *pdata = file->private_data;\n"
            "\tvoid __user *argp = (void __user *) arg;\n"
            "\tstruct xiaomi_touch_interface *touch_data = NULL;\n"
            f"\tstruct xiaomi_touch *dev; {marker}\n"
            "\tint user_cmd = _IOC_NR(cmd);\n\n"
            "\tif (!pdata || !pdata->device) {\n"
            '\t\tpr_err("%s invalid memory\\n", __func__);\n'
            "\t\treturn -ENODEV;\n"
            "\t}\n"
            "\tdev = pdata->device;\n\n"
            "\tmutex_lock(&dev->mutex);"
        )
        assert old in txt, "Anchor dev = pdata->device not found in xiaomi_touch.c"
        return txt.replace(old, new, 1)

    if os.path.exists(xiaomi_touch_r3_path):
        patch_file(xiaomi_touch_r3_path, "xiaomi_touch.c defer pdata->device deref after NULL check", _xiaomi_touch_null)

    def _goodix_rawdata_null(txt: str) -> str:
        marker = "/* COS17_GOODIX_RAWDATA_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct ts_rawdata_info *info;\n"
            "\tstruct goodix_ts_core *cd = m->private;\n"
            "\tint tx;\n"
            "\tint rx;\n"
            "\tint ret;\n"
            "\tint i;\n"
            "\tint index;\n\n"
            "\tif (!m || !v || !cd) {\n"
            '\t\tts_err("rawdata_proc_show, input null ptr");\n'
            "\t\treturn -EIO;\n"
            "\t}"
        )
        new = (
            "\tstruct ts_rawdata_info *info;\n"
            f"\tstruct goodix_ts_core *cd; {marker}\n"
            "\tint tx;\n"
            "\tint rx;\n"
            "\tint ret;\n"
            "\tint i;\n"
            "\tint index;\n\n"
            "\tif (!m || !v || !m->private) {\n"
            '\t\tts_err("rawdata_proc_show, input null ptr");\n'
            "\t\treturn -EIO;\n"
            "\t}\n"
            "\tcd = m->private;"
        )
        assert old in txt, "Anchor rawdata_proc_show not found in goodix_ts_core.c"
        return txt.replace(old, new, 1)

    goodix_rawdata_path = os.path.join(kroot, "drivers/input/touchscreen/goodix_9916/goodix_ts_core.c")
    if os.path.exists(goodix_rawdata_path):
        patch_file(goodix_rawdata_path, "goodix_ts_core.c rawdata_proc_show NULL check order fix", _goodix_rawdata_null)

    def _goodix_fwimage_perm(txt: str) -> str:
        marker = "/* COS17_GOODIX_FWIMAGE_PERM_FIX */"
        if marker in txt:
            return txt
        old = (
            '\tfw_ctrl->attr_fwimage.attr.name = "fwimage";\n'
            "\tfw_ctrl->attr_fwimage.attr.mode = 0666;\n"
            "\tfw_ctrl->attr_fwimage.size = 0;"
        )
        new = (
            '\tfw_ctrl->attr_fwimage.attr.name = "fwimage";\n'
            f"\tfw_ctrl->attr_fwimage.attr.mode = 0660; {marker}\n"
            "\tfw_ctrl->attr_fwimage.size = 0;"
        )
        assert old in txt, "Anchor attr_fwimage.attr.mode = 0666 not found in goodix_brl_fwupdate.c"
        return txt.replace(old, new, 1)

    if os.path.exists(goodix_fw_path):
        patch_file(goodix_fw_path, "goodix_brl_fwupdate.c tighten fwimage sysfs 0666 -> 0660", _goodix_fwimage_perm)

    def _goodix_gesture_perm(txt: str) -> str:
        marker = "/* COS17_GOODIX_GESTURE_PERM_FIX */"
        if marker in txt:
            return txt
        old = (
            "const struct goodix_ext_attribute gesture_attrs[] = {\n"
            "\t__EXTMOD_ATTR(type, 0666, gsx_gesture_type_show,\n"
            "\t\tgsx_gesture_type_store),\n"
            "\t__EXTMOD_ATTR(enable, 0666, gsx_gesture_enable_show,\n"
            "\t\tgsx_gesture_enable_store),\n"
            "\t__EXTMOD_ATTR(data, 0444, gsx_gesture_data_show, NULL)\n"
            "};"
        )
        new = (
            f"const struct goodix_ext_attribute gesture_attrs[] = {{ {marker}\n"
            "\t__EXTMOD_ATTR(type, 0664, gsx_gesture_type_show,\n"
            "\t\tgsx_gesture_type_store),\n"
            "\t__EXTMOD_ATTR(enable, 0664, gsx_gesture_enable_show,\n"
            "\t\tgsx_gesture_enable_store),\n"
            "\t__EXTMOD_ATTR(data, 0444, gsx_gesture_data_show, NULL)\n"
            "};"
        )
        assert old in txt, "Anchor gesture_attrs 0666 not found in goodix_ts_gesture.c"
        return txt.replace(old, new, 1)

    goodix_gest_path = os.path.join(kroot, "drivers/input/touchscreen/goodix_9916/goodix_ts_gesture.c")
    if os.path.exists(goodix_gest_path):
        patch_file(goodix_gest_path, "goodix_ts_gesture.c tighten gesture_attrs 0666 -> 0664", _goodix_gesture_perm)

    def _wma_utils_no_px(txt: str) -> str:
        marker = "/* COS17_WMA_UTILS_NO_PX_LEAK */"
        if marker in txt:
            return txt
        old = (
            '\tpr_info("%s: %d: memcpy %px %px len %d", __func__, __LINE__,\n'
            "\t\tstats_ext_event->event_data, buf_ptr,\n"
            "\t\tstats_ext_event->event_data_len);\n"
            "\tqdf_mem_copy(stats_ext_event->event_data,\n"
            "\t\t     buf_ptr, stats_ext_event->event_data_len);\n\n"
            "\tcdp_txrx_ext_stats_request(soc_hdl, OL_TXRX_PDEV_ID, &ext_stats);\n"
            '\tpr_info("%s: %d: memcpy %px %px len %d", __func__, __LINE__,\n'
            "\t\tstats_ext_event->event_data +\n"
            "\t\tstats_ext_event->event_data_len, &ext_stats,\n"
            "\t\tsizeof(struct cdp_txrx_ext_stats));"
        )
        new = (
            f'\tpr_info("%s: %d: memcpy %pK %pK len %d", __func__, __LINE__, {marker}\n'
            "\t\tstats_ext_event->event_data, buf_ptr,\n"
            "\t\tstats_ext_event->event_data_len);\n"
            "\tqdf_mem_copy(stats_ext_event->event_data,\n"
            "\t\t     buf_ptr, stats_ext_event->event_data_len);\n\n"
            "\tcdp_txrx_ext_stats_request(soc_hdl, OL_TXRX_PDEV_ID, &ext_stats);\n"
            '\tpr_info("%s: %d: memcpy %pK %pK len %zu", __func__, __LINE__,\n'
            "\t\tstats_ext_event->event_data +\n"
            "\t\tstats_ext_event->event_data_len, &ext_stats,\n"
            "\t\tsizeof(struct cdp_txrx_ext_stats));"
        )
        assert old in txt, "Anchor memcpy %px %px not found in wma_utils.c"
        return txt.replace(old, new, 1)

    wma_utils_path = os.path.join(kroot, "drivers/staging/qcacld-3.0/core/wma/src/wma_utils.c")
    if os.path.exists(wma_utils_path):
        patch_file(wma_utils_path, "wma_utils.c replace raw %px KASLR leaks with %pK", _wma_utils_no_px)

    def _goodix_proc_sysfs_bounds(txt: str) -> str:
        marker = "/* COS17_GOODIX_PROC_SYSFS_BOUNDS_FIX */"
        if marker in txt:
            return txt

        chip_old = (
            "static ssize_t goodix_ts_chip_info_show(struct device  *dev,\n"
            "\t\tstruct device_attribute *attr, char *buf)\n"
            "{\n"
            "\tstruct goodix_ts_core *core_data = dev_get_drvdata(dev);\n"
            "\tstruct goodix_ts_hw_ops *hw_ops = core_data->hw_ops;\n"
            "\tstruct goodix_fw_version chip_ver;\n"
            "\tu8 temp_pid[8] = {0};\n"
            "\tint ret;\n"
            "\tint cnt = -EINVAL;\n\n"
            "\tif (hw_ops->read_version) {\n"
            "\t\tret = hw_ops->read_version(core_data, &chip_ver);\n"
            "\t\tif (!ret) {\n"
            "\t\t\tmemcpy(temp_pid, chip_ver.rom_pid, sizeof(chip_ver.rom_pid));\n"
            '\t\t\tcnt = snprintf(&buf[0], PAGE_SIZE,\n'
            '\t\t\t\t"rom_pid:%s\\nrom_vid:%02x%02x%02x\\n",\n'
            "\t\t\t\ttemp_pid, chip_ver.rom_vid[0],\n"
            "\t\t\t\tchip_ver.rom_vid[1], chip_ver.rom_vid[2]);\n"
            '\t\t\tcnt += snprintf(&buf[cnt], PAGE_SIZE,\n'
            '\t\t\t\t"patch_pid:%s\\npatch_vid:%02x%02x%02x%02x\\n",\n'
            "\t\t\t\tchip_ver.patch_pid, chip_ver.patch_vid[0],\n"
            "\t\t\t\tchip_ver.patch_vid[1], chip_ver.patch_vid[2],\n"
            "\t\t\t\tchip_ver.patch_vid[3]);\n"
            '\t\t\tcnt += snprintf(&buf[cnt], PAGE_SIZE,\n'
            '\t\t\t\t"sensorid:%d\\n", chip_ver.sensor_id);\n'
            "\t\t}\n"
            "\t}\n\n"
            "\tif (hw_ops->get_ic_info) {\n"
            "\t\tret = hw_ops->get_ic_info(core_data, &core_data->ic_info);\n"
            "\t\tif (!ret) {\n"
            '\t\t\tcnt += snprintf(&buf[cnt], PAGE_SIZE,\n'
            '\t\t\t\t"config_id:%x\\n", core_data->ic_info.version.config_id);\n'
            '\t\t\tcnt += snprintf(&buf[cnt], PAGE_SIZE,\n'
            '\t\t\t\t"config_version:%x\\n", core_data->ic_info.version.config_version);\n'
            "\t\t}\n"
            "\t}\n\n"
            "\treturn cnt;\n"
            "}"
        )
        chip_new = (
            "static ssize_t goodix_ts_chip_info_show(struct device  *dev,\n"
            "\t\tstruct device_attribute *attr, char *buf)\n"
            "{\n"
            f"\tstruct goodix_ts_core *core_data = dev_get_drvdata(dev); {marker}\n"
            "\tstruct goodix_ts_hw_ops *hw_ops;\n"
            "\tstruct goodix_fw_version chip_ver;\n"
            "\tu8 temp_pid[8] = {0};\n"
            "\tint ret;\n"
            "\tint cnt = 0;\n\n"
            "\tif (!core_data || !core_data->hw_ops)\n"
            "\t\treturn -EINVAL;\n"
            "\thw_ops = core_data->hw_ops;\n\n"
            "\tif (hw_ops->read_version) {\n"
            "\t\tret = hw_ops->read_version(core_data, &chip_ver);\n"
            "\t\tif (!ret) {\n"
            "\t\t\tmemcpy(temp_pid, chip_ver.rom_pid, sizeof(chip_ver.rom_pid));\n"
            '\t\t\tcnt = scnprintf(&buf[0], PAGE_SIZE,\n'
            '\t\t\t\t"rom_pid:%s\\nrom_vid:%02x%02x%02x\\n",\n'
            "\t\t\t\ttemp_pid, chip_ver.rom_vid[0],\n"
            "\t\t\t\tchip_ver.rom_vid[1], chip_ver.rom_vid[2]);\n"
            '\t\t\tcnt += scnprintf(&buf[cnt], PAGE_SIZE - cnt,\n'
            '\t\t\t\t"patch_pid:%s\\npatch_vid:%02x%02x%02x%02x\\n",\n'
            "\t\t\t\tchip_ver.patch_pid, chip_ver.patch_vid[0],\n"
            "\t\t\t\tchip_ver.patch_vid[1], chip_ver.patch_vid[2],\n"
            "\t\t\t\tchip_ver.patch_vid[3]);\n"
            '\t\t\tcnt += scnprintf(&buf[cnt], PAGE_SIZE - cnt,\n'
            '\t\t\t\t"sensorid:%d\\n", chip_ver.sensor_id);\n'
            "\t\t}\n"
            "\t}\n\n"
            "\tif (hw_ops->get_ic_info) {\n"
            "\t\tret = hw_ops->get_ic_info(core_data, &core_data->ic_info);\n"
            "\t\tif (!ret) {\n"
            '\t\t\tcnt += scnprintf(&buf[cnt], PAGE_SIZE - cnt,\n'
            '\t\t\t\t"config_id:%x\\n", core_data->ic_info.version.config_id);\n'
            '\t\t\tcnt += scnprintf(&buf[cnt], PAGE_SIZE - cnt,\n'
            '\t\t\t\t"config_version:%x\\n", core_data->ic_info.version.config_version);\n'
            "\t\t}\n"
            "\t}\n\n"
            "\treturn cnt ? cnt : -EINVAL;\n"
            "}"
        )
        assert txt.count(chip_old) == 1, "Anchor goodix_ts_chip_info_show not unique in goodix_ts_core.c"
        txt = txt.replace(chip_old, chip_new, 1)

        lockdown_old = (
            "static ssize_t goodix_lockdown_info_read(struct file *file, char __user *buf,\n"
            "\t\t\t\t\t\t\t size_t count, loff_t *pos)\n"
            "{\n"
            "\tint cnt = 0, ret = 0;\n"
            "#define TP_INFO_MAX_LENGTH 50\n"
            "\tchar tmp[TP_INFO_MAX_LENGTH];\n\n"
            "\tif (*pos != 0 || !goodix_core_data)\n"
            "\t\treturn 0;\n\n"
            "\tcnt = snprintf(tmp, TP_INFO_MAX_LENGTH,\n"
            '\t\t\t"0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x\\n",\n'
            "\t\t\tgoodix_core_data->lockdown_info[0], goodix_core_data->lockdown_info[1],\n"
            "\t\t\tgoodix_core_data->lockdown_info[2], goodix_core_data->lockdown_info[3],\n"
            "\t\t\tgoodix_core_data->lockdown_info[4], goodix_core_data->lockdown_info[5],\n"
            "\t\t\tgoodix_core_data->lockdown_info[6], goodix_core_data->lockdown_info[7]);\n\n"
            "\tret = copy_to_user(buf, tmp, cnt);\n"
            "\t*pos += cnt;\n"
            "\tif (ret != 0)\n"
            "\t\treturn 0;\n"
            "\telse\n"
            "\t\treturn cnt;\n"
            "}"
        )
        lockdown_new = (
            "static ssize_t goodix_lockdown_info_read(struct file *file, char __user *buf,\n"
            "\t\t\t\t\t\t\t size_t count, loff_t *pos)\n"
            "{\n"
            "\tint cnt = 0;\n"
            "\tsize_t to_copy;\n"
            "#define TP_INFO_MAX_LENGTH 50\n"
            "\tchar tmp[TP_INFO_MAX_LENGTH];\n\n"
            "\tif (*pos != 0 || !goodix_core_data)\n"
            "\t\treturn 0;\n\n"
            "\tcnt = scnprintf(tmp, TP_INFO_MAX_LENGTH,\n"
            '\t\t\t"0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x\\n",\n'
            "\t\t\tgoodix_core_data->lockdown_info[0], goodix_core_data->lockdown_info[1],\n"
            "\t\t\tgoodix_core_data->lockdown_info[2], goodix_core_data->lockdown_info[3],\n"
            "\t\t\tgoodix_core_data->lockdown_info[4], goodix_core_data->lockdown_info[5],\n"
            "\t\t\tgoodix_core_data->lockdown_info[6], goodix_core_data->lockdown_info[7]);\n\n"
            "\tto_copy = min_t(size_t, cnt, count);\n"
            "\tif (copy_to_user(buf, tmp, to_copy))\n"
            "\t\treturn -EFAULT;\n"
            "\t*pos += to_copy;\n"
            "\treturn to_copy;\n"
            "}"
        )
        assert txt.count(lockdown_old) == 1, "Anchor goodix_lockdown_info_read not unique in goodix_ts_core.c"
        txt = txt.replace(lockdown_old, lockdown_new, 1)

        fwver_old = (
            "static ssize_t goodix_fw_version_info_read(struct file *file, char __user *buf,\n"
            "\t\tsize_t count, loff_t *pos)\n"
            "{\n"
            "\tstruct goodix_ts_hw_ops *hw_ops = goodix_core_data->hw_ops;\n"
            "\tstruct goodix_fw_version chip_ver;\n"
            "\tchar k_buf[100] = {0};\n"
            "\tint ret = 0;\n"
            "\tint cnt = -EINVAL;\n\n"
            "\tif (*pos != 0 || !hw_ops)\n"
            "\t\treturn 0;\n"
            "\tif (hw_ops->read_version) {\n"
            "\t\tret = hw_ops->read_version(goodix_core_data, &chip_ver);\n"
            "\t\tif (!ret) {\n"
            "\t\t\tcnt = snprintf(&k_buf[0], sizeof(k_buf),\n"
            '\t\t\t\t\t"patch_pid:%s\\n",\n'
            "\t\t\t\t\tchip_ver.patch_pid);\n"
            "\t\t\tcnt += snprintf(&k_buf[cnt], sizeof(k_buf),\n"
            '\t\t\t\t\t"patch_vid:%02x%02x%02x%02x\\n",\n'
            "\t\t\t\t\tchip_ver.patch_vid[0], chip_ver.patch_vid[1],\n"
            "\t\t\t\t\tchip_ver.patch_vid[2], chip_ver.patch_vid[3]);\n"
            "\t\t}\n"
            "\t}\n\n"
            "\tif (hw_ops->get_ic_info) {\n"
            "\t\tret = hw_ops->get_ic_info(goodix_core_data, &goodix_core_data->ic_info);\n"
            "\t\tif (!ret) {\n"
            "\t\t\tcnt += snprintf(&k_buf[cnt], sizeof(k_buf),\n"
            '\t\t\t\t\t"config_version:%x\\n", goodix_core_data->ic_info.version.config_version);\n'
            "\t\t}\n"
            "\t}\n"
            "\tcnt = cnt > count ? count : cnt;\n"
            "\tret = copy_to_user(buf, k_buf, cnt);\n"
            "\t*pos += cnt;\n"
            "\tif (ret != 0)\n"
            "\t\treturn 0;\n"
            "\telse\n"
            "\t\treturn cnt;\n"
            "}"
        )
        fwver_new = (
            "static ssize_t goodix_fw_version_info_read(struct file *file, char __user *buf,\n"
            "\t\tsize_t count, loff_t *pos)\n"
            "{\n"
            "\tstruct goodix_ts_hw_ops *hw_ops;\n"
            "\tstruct goodix_fw_version chip_ver;\n"
            "\tchar k_buf[100] = {0};\n"
            "\tint ret = 0;\n"
            "\tint cnt = 0;\n"
            "\tsize_t to_copy;\n\n"
            "\tif (*pos != 0 || !goodix_core_data || !goodix_core_data->hw_ops)\n"
            "\t\treturn 0;\n"
            "\thw_ops = goodix_core_data->hw_ops;\n"
            "\tif (hw_ops->read_version) {\n"
            "\t\tret = hw_ops->read_version(goodix_core_data, &chip_ver);\n"
            "\t\tif (!ret) {\n"
            "\t\t\tcnt = scnprintf(&k_buf[0], sizeof(k_buf),\n"
            '\t\t\t\t\t"patch_pid:%s\\n",\n'
            "\t\t\t\t\tchip_ver.patch_pid);\n"
            "\t\t\tcnt += scnprintf(&k_buf[cnt], sizeof(k_buf) - cnt,\n"
            '\t\t\t\t\t"patch_vid:%02x%02x%02x%02x\\n",\n'
            "\t\t\t\t\tchip_ver.patch_vid[0], chip_ver.patch_vid[1],\n"
            "\t\t\t\t\tchip_ver.patch_vid[2], chip_ver.patch_vid[3]);\n"
            "\t\t}\n"
            "\t}\n\n"
            "\tif (hw_ops->get_ic_info) {\n"
            "\t\tret = hw_ops->get_ic_info(goodix_core_data, &goodix_core_data->ic_info);\n"
            "\t\tif (!ret) {\n"
            "\t\t\tcnt += scnprintf(&k_buf[cnt], sizeof(k_buf) - cnt,\n"
            '\t\t\t\t\t"config_version:%x\\n", goodix_core_data->ic_info.version.config_version);\n'
            "\t\t}\n"
            "\t}\n"
            "\tif (cnt <= 0)\n"
            "\t\treturn -EINVAL;\n"
            "\tto_copy = min_t(size_t, cnt, count);\n"
            "\tif (copy_to_user(buf, k_buf, to_copy))\n"
            "\t\treturn -EFAULT;\n"
            "\t*pos += to_copy;\n"
            "\treturn to_copy;\n"
            "}"
        )
        assert txt.count(fwver_old) == 1, "Anchor goodix_fw_version_info_read not unique in goodix_ts_core.c"
        txt = txt.replace(fwver_old, fwver_new, 1)

        selftest_old = (
            "static ssize_t goodix_selftest_read(struct file *file, char __user *buf,\n"
            "\t\tsize_t count, loff_t *pos)\n"
            "{\n"
            "\tchar tmp[5] = { 0 };\n"
            "\tint cnt;\n\n"
            "\tif (*pos != 0 || !goodix_core_data)\n"
            "\t\treturn 0;\n"
            '\tcnt = snprintf(tmp, sizeof(goodix_core_data->result_type), "%d\\n",\n'
            "\t\t\tgoodix_core_data->result_type);\n"
            "\tif (copy_to_user(buf, tmp, strlen(tmp))) {\n"
            "\t\treturn -EFAULT;\n"
            "\t}\n"
            "\t*pos += cnt;\n"
            "\treturn cnt;\n"
            "}"
        )
        selftest_new = (
            "static ssize_t goodix_selftest_read(struct file *file, char __user *buf,\n"
            "\t\tsize_t count, loff_t *pos)\n"
            "{\n"
            "\tchar tmp[5] = { 0 };\n"
            "\tint cnt;\n"
            "\tsize_t to_copy;\n\n"
            "\tif (*pos != 0 || !goodix_core_data)\n"
            "\t\treturn 0;\n"
            '\tcnt = scnprintf(tmp, sizeof(tmp), "%d\\n",\n'
            "\t\t\tgoodix_core_data->result_type);\n"
            "\tto_copy = min_t(size_t, cnt, count);\n"
            "\tif (copy_to_user(buf, tmp, to_copy)) {\n"
            "\t\treturn -EFAULT;\n"
            "\t}\n"
            "\t*pos += to_copy;\n"
            "\treturn to_copy;\n"
            "}"
        )
        assert txt.count(selftest_old) == 1, "Anchor goodix_selftest_read not unique in goodix_ts_core.c"
        txt = txt.replace(selftest_old, selftest_new, 1)
        return txt

    goodix_bounds_path = os.path.join(kroot, "drivers/input/touchscreen/goodix_9916/goodix_ts_core.c")
    if os.path.exists(goodix_bounds_path):
        patch_file(goodix_bounds_path, "goodix_ts_core.c procfs/sysfs stack underflow, info leak & copy bounds fix", _goodix_proc_sysfs_bounds)

    _is_err_fixes = [
        (
            "drivers/gpu/msm/adreno_a6xx.c",
            "/* COS17_ADRENO_CPR_IS_ERR_FIX */",
            "adreno_a6xx.c handle ERR_PTR from devm_ioremap_resource",
            [(
                "\t\tgx_cpr_virt = devm_ioremap_resource(&device->pdev->dev, res);\n"
                "\t\tif (!gx_cpr_virt) {\n"
                '\t\t\tdev_err(device->dev, "Failed to map GX CPR\\n");\n'
                "\t\t\treturn;\n"
                "\t\t}",
                "\t\tgx_cpr_virt = devm_ioremap_resource(&device->pdev->dev, res);\n"
                "\t\tif (IS_ERR_OR_NULL(gx_cpr_virt)) { /* COS17_ADRENO_CPR_IS_ERR_FIX */\n"
                '\t\t\tdev_err(device->dev, "Failed to map GX CPR\\n");\n'
                "\t\t\tgx_cpr_virt = NULL;\n"
                "\t\t\treturn;\n"
                "\t\t}",
            )],
        ),
        (
            "drivers/soc/qcom/subsys-pil-tz.c",
            "/* COS17_PIL_ICC_IS_ERR_FIX */",
            "subsys-pil-tz.c handle ERR_PTR from of_icc_get",
            [(
                "\td->bus_client = of_icc_get(&pdev->dev, NULL);\n"
                "\tif (!d->bus_client)\n"
                '\t\tpr_warn("%s: Unable to register bus client\\n", __func__);\n\n'
                "\treturn 0;",
                "\td->bus_client = of_icc_get(&pdev->dev, NULL);\n"
                "\tif (IS_ERR(d->bus_client)) { /* COS17_PIL_ICC_IS_ERR_FIX */\n"
                "\t\tint rc = PTR_ERR(d->bus_client);\n\n"
                '\t\tpr_warn("%s: Unable to register bus client (%d)\\n", __func__, rc);\n'
                "\t\td->bus_client = NULL;\n"
                "\t\tif (rc == -EPROBE_DEFER)\n"
                "\t\t\treturn rc;\n"
                "\t} else if (!d->bus_client) {\n"
                '\t\tpr_warn("%s: Unable to register bus client\\n", __func__);\n'
                "\t}\n\n"
                "\treturn 0;",
            )],
        ),
        (
            "drivers/soc/qcom/fsa4480-i2c.c",
            "/* COS17_FSA4480_IS_ERR_FIX */",
            "fsa4480-i2c.c handle ERR_PTR from iio_channel_get and set error rc",
            [(
                '\t\tfsa_priv->iio_ch = iio_channel_get(fsa_priv->dev, "typec_mode");\n'
                "\t\tif (!fsa_priv->iio_ch) {\n"
                "\t\t\tdev_err(fsa_priv->dev,\n"
                '\t\t\t\t"%s: iio_channel_get failed for typec_mode\\n",\n'
                "\t\t\t\t__func__);\n"
                "\t\t\tgoto err_supply;\n"
                "\t\t}",
                '\t\tfsa_priv->iio_ch = iio_channel_get(fsa_priv->dev, "typec_mode");\n'
                "\t\tif (IS_ERR_OR_NULL(fsa_priv->iio_ch)) { /* COS17_FSA4480_IS_ERR_FIX */\n"
                "\t\t\trc = fsa_priv->iio_ch ? PTR_ERR(fsa_priv->iio_ch) : -EINVAL;\n"
                "\t\t\tfsa_priv->iio_ch = NULL;\n"
                "\t\t\tdev_err(fsa_priv->dev,\n"
                '\t\t\t\t"%s: iio_channel_get failed for typec_mode: %d\\n",\n'
                "\t\t\t\t__func__, rc);\n"
                "\t\t\tgoto err_supply;\n"
                "\t\t}",
            )],
        ),
        (
            "drivers/clk/qcom/gdsc-regulator.c",
            "/* COS17_GDSC_REGMAP_IS_ERR_FIX */",
            "gdsc-regulator.c handle ERR_PTR from devm_regmap_init_mmio",
            [(
                "\tsc->regmap = devm_regmap_init_mmio(dev, sc->gdscr, &gdsc_regmap_config);\n"
                "\tif (!sc->regmap) {\n"
                '\t\tdev_err(dev, "Couldn\'t get regmap\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tsc->regmap = devm_regmap_init_mmio(dev, sc->gdscr, &gdsc_regmap_config);\n"
                "\tif (IS_ERR_OR_NULL(sc->regmap)) { /* COS17_GDSC_REGMAP_IS_ERR_FIX */\n"
                '\t\tdev_err(dev, "Couldn\'t get regmap\\n");\n'
                "\t\treturn sc->regmap ? PTR_ERR(sc->regmap) : -EINVAL;\n"
                "\t}",
            )],
        ),
        (
            "drivers/soc/qcom/smcinvoke.c",
            "/* COS17_SMCINVOKE_DEV_IS_ERR_FIX */",
            "smcinvoke.c handle ERR_PTR from device_create",
            [(
                "\tclass_dev = device_create(driver_class, NULL, smcinvoke_device_no,\n"
                "\t\t\t\t\t\tNULL, SMCINVOKE_DEV);\n"
                "\tif (!class_dev) {\n"
                '\t\tpr_err("class_device_create failed %d\\n", rc);\n'
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto exit_destroy_class;\n"
                "\t}",
                "\tclass_dev = device_create(driver_class, NULL, smcinvoke_device_no,\n"
                "\t\t\t\t\t\tNULL, SMCINVOKE_DEV);\n"
                "\tif (IS_ERR_OR_NULL(class_dev)) { /* COS17_SMCINVOKE_DEV_IS_ERR_FIX */\n"
                "\t\trc = class_dev ? PTR_ERR(class_dev) : -ENOMEM;\n"
                '\t\tpr_err("class_device_create failed %d\\n", rc);\n'
                "\t\tgoto exit_destroy_class;\n"
                "\t}",
            )],
        ),
        (
            "drivers/soc/qcom/sensors_ssc.c",
            "/* COS17_SENSORS_SSC_IS_ERR_FIX */",
            "sensors_ssc.c handle ERR_PTR from class_create",
            [(
                "\tsns_ctl.dev_class = class_create(THIS_MODULE, CLASS_NAME);\n"
                "\tif (sns_ctl.dev_class == NULL) {\n"
                '\t\tpr_err("%s: class_create fail.\\n", __func__);\n'
                "\t\tgoto res_err;\n"
                "\t}",
                "\tsns_ctl.dev_class = class_create(THIS_MODULE, CLASS_NAME);\n"
                "\tif (IS_ERR_OR_NULL(sns_ctl.dev_class)) { /* COS17_SENSORS_SSC_IS_ERR_FIX */\n"
                "\t\tsns_ctl.dev_class = NULL;\n"
                '\t\tpr_err("%s: class_create fail.\\n", __func__);\n'
                "\t\tgoto res_err;\n"
                "\t}",
            )],
        ),
        (
            "drivers/soc/qcom/cdsprm.c",
            "/* COS17_CDSPRM_KTHREAD_IS_ERR_FIX */",
            "cdsprm.c handle ERR_PTR from kthread_run",
            [(
                "\tgcdsprm.cdsprm_wq_task = kthread_run(process_cdsp_request_thread,\n"
                '\t\t\t\t\tNULL, "cdsprm-wq");\n\n'
                "\tif (!gcdsprm.cdsprm_wq_task) {\n"
                '\t\tpr_err("Failed to create kernel thread\\n");\n'
                "\t\treturn -ENOMEM;\n"
                "\t}",
                "\tgcdsprm.cdsprm_wq_task = kthread_run(process_cdsp_request_thread,\n"
                '\t\t\t\t\tNULL, "cdsprm-wq");\n\n'
                "\tif (IS_ERR_OR_NULL(gcdsprm.cdsprm_wq_task)) { /* COS17_CDSPRM_KTHREAD_IS_ERR_FIX */\n"
                "\t\tint kerr = gcdsprm.cdsprm_wq_task ? PTR_ERR(gcdsprm.cdsprm_wq_task) : -ENOMEM;\n\n"
                "\t\tgcdsprm.cdsprm_wq_task = NULL;\n"
                '\t\tpr_err("Failed to create kernel thread\\n");\n'
                "\t\treturn kerr;\n"
                "\t}",
            )],
        ),
        (
            "drivers/soc/qcom/qcom_soc_wdt.c",
            "/* COS17_QCOM_WDT_IS_ERR_FIX */",
            "qcom_soc_wdt.c handle ERR_PTR from devm_ioremap_resource",
            [
                (
                    "#include <linux/io.h>",
                    "#include <linux/io.h>\n#include <linux/err.h>",
                ),
                (
                    "\twdog_dd->base  = devm_ioremap_resource(&pdev->dev, res);\n"
                    "\tif (!wdog_dd->base) {\n"
                    '\t\tdev_err(&pdev->dev, "%s cannot map wdog register space\\n",\n'
                    "\t\t\t\t__func__);\n"
                    "\t\treturn -ENXIO;\n"
                    "\t}",
                    "\twdog_dd->base  = devm_ioremap_resource(&pdev->dev, res);\n"
                    "\tif (IS_ERR_OR_NULL(wdog_dd->base)) { /* COS17_QCOM_WDT_IS_ERR_FIX */\n"
                    '\t\tdev_err(&pdev->dev, "%s cannot map wdog register space\\n",\n'
                    "\t\t\t\t__func__);\n"
                    "\t\treturn wdog_dd->base ? PTR_ERR(wdog_dd->base) : -ENXIO;\n"
                    "\t}",
                ),
            ],
        ),
        (
            "drivers/thermal/qcom/policy_engine.c",
            "/* COS17_POLICY_ENGINE_IS_ERR_FIX */",
            "policy_engine.c handle ERR_PTR from devm_ioremap_resource",
            [(
                "\tpe_sens->regmap = devm_ioremap_resource(dev, res);\n"
                "\tif (!pe_sens->regmap) {\n"
                '\t\tdev_err(dev, "Couldn\'t get regmap\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tpe_sens->regmap = devm_ioremap_resource(dev, res);\n"
                "\tif (IS_ERR_OR_NULL(pe_sens->regmap)) { /* COS17_POLICY_ENGINE_IS_ERR_FIX */\n"
                '\t\tdev_err(dev, "Couldn\'t get regmap\\n");\n'
                "\t\treturn pe_sens->regmap ? PTR_ERR(pe_sens->regmap) : -EINVAL;\n"
                "\t}",
            )],
        ),
        (
            "drivers/thermal/qcom/sdpm_clk.c",
            "/* COS17_SDPM_CLK_IS_ERR_FIX */",
            "sdpm_clk.c handle ERR_PTR from devm_ioremap_resource",
            [(
                "\tsdpm_clk->regmap = devm_ioremap_resource(dev, res);\n"
                "\tif (!sdpm_clk->regmap) {\n"
                '\t\tdev_err(dev, "Couldn\'t get regmap\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tsdpm_clk->regmap = devm_ioremap_resource(dev, res);\n"
                "\tif (IS_ERR_OR_NULL(sdpm_clk->regmap)) { /* COS17_SDPM_CLK_IS_ERR_FIX */\n"
                '\t\tdev_err(dev, "Couldn\'t get regmap\\n");\n'
                "\t\treturn sdpm_clk->regmap ? PTR_ERR(sdpm_clk->regmap) : -EINVAL;\n"
                "\t}",
            )],
        ),
        (
            "drivers/media/platform/msm/cvp/msm_cvp_dsp.c",
            "/* COS17_CVP_DSP_KTHREAD_IS_ERR_FIX */",
            "msm_cvp_dsp.c handle ERR_PTR from kthread_run",
            [(
                "\tme->dsp_thread = kthread_run(cvp_dsp_thread, me, tname);\n"
                "\tif (!me->dsp_thread) {\n"
                '\t\tdprintk(CVP_ERR, "%s create %s fail", __func__, tname);\n'
                "\t\trc = -ECHILD;\n"
                "\t\tme->state = DSP_INVALID;\n"
                "\t\tgoto register_bail;\n"
                "\t}",
                "\tme->dsp_thread = kthread_run(cvp_dsp_thread, me, tname);\n"
                "\tif (IS_ERR_OR_NULL(me->dsp_thread)) { /* COS17_CVP_DSP_KTHREAD_IS_ERR_FIX */\n"
                "\t\tme->dsp_thread = NULL;\n"
                '\t\tdprintk(CVP_ERR, "%s create %s fail", __func__, tname);\n'
                "\t\trc = -ECHILD;\n"
                "\t\tme->state = DSP_INVALID;\n"
                "\t\tgoto register_bail;\n"
                "\t}",
            )],
        ),
        (
            "drivers/media/platform/msm/cvp/msm_cvp.c",
            "/* COS17_CVP_FENCE_KTHREAD_IS_ERR_FIX */",
            "msm_cvp.c handle ERR_PTR from kthread_run",
            [
                (
                    '#include "msm_cvp_buf.h"',
                    '#include "msm_cvp_buf.h"\n#include <linux/err.h>',
                ),
                (
                    "\t\tthread = kthread_run(cvp_fence_thread, inst, tname);\n"
                    "\t\tif (!thread) {\n"
                    '\t\t\tdprintk(CVP_ERR, "%s create %s fail", __func__, tname);\n'
                    "\t\t\trc = -ECHILD;\n"
                    "\t\t\tgoto exit;\n"
                    "\t\t}",
                    "\t\tthread = kthread_run(cvp_fence_thread, inst, tname);\n"
                    "\t\tif (IS_ERR_OR_NULL(thread)) { /* COS17_CVP_FENCE_KTHREAD_IS_ERR_FIX */\n"
                    '\t\t\tdprintk(CVP_ERR, "%s create %s fail", __func__, tname);\n'
                    "\t\t\trc = -ECHILD;\n"
                    "\t\t\tgoto exit;\n"
                    "\t\t}",
                ),
            ],
        ),
        (
            "techpack/audio/dsp/elliptic/elliptic.c",
            "/* COS17_ELLIPTIC_CLASS_IS_ERR_FIX */",
            "elliptic.c handle ERR_PTR from class_create",
            [(
                '\telliptic_class = class_create(THIS_MODULE, "chardev");\n\n'
                "\tif (elliptic_class == NULL) {\n"
                '\t\tEL_PRINT_E("Class creation failed");\n'
                "\t\tgoto fail;\n"
                "\t}",
                '\telliptic_class = class_create(THIS_MODULE, "chardev");\n\n'
                "\tif (IS_ERR_OR_NULL(elliptic_class)) { /* COS17_ELLIPTIC_CLASS_IS_ERR_FIX */\n"
                "\t\terr = elliptic_class ? PTR_ERR(elliptic_class) : -ENOMEM;\n"
                "\t\telliptic_class = NULL;\n"
                '\t\tEL_PRINT_E("Class creation failed");\n'
                "\t\tgoto fail;\n"
                "\t}",
            )],
        ),
    ]

    for rel_path, marker, desc, pairs in _is_err_fixes:
        full_path = os.path.join(kroot, rel_path)
        if not os.path.exists(full_path):
            continue

        def _make_is_err_xform(m=marker, p_list=pairs, rp=rel_path):
            def _xform(txt: str) -> str:
                if m in txt:
                    return txt
                for old, new in p_list:
                    if old.startswith("#include") and "#include <linux/err.h>" in txt:
                        continue
                    assert txt.count(old) == 1, f"Anchor not unique in {rp}: {old!r}"
                    txt = txt.replace(old, new, 1)
                return txt
            return _xform

        patch_file(full_path, desc, _make_is_err_xform())

    _pm_runtime_fixes = [
        (
            "drivers/gpu/msm/kgsl.c",
            "/* COS17_KGSL_PM_RUNTIME_FIX */",
            "kgsl.c call pm_runtime_put_noidle on pm_runtime_get_sync failure",
            [(
                "\tresult = pm_runtime_get_sync(&device->pdev->dev);\n"
                "\tif (result < 0) {\n"
                "\t\tdev_err(device->dev,\n"
                '\t\t\t     "Runtime PM: Unable to wake up the device, rc = %d\\n",\n'
                "\t\t\t     result);\n"
                "\t\treturn result;\n"
                "\t}",
                "\tresult = pm_runtime_get_sync(&device->pdev->dev);\n"
                "\tif (result < 0) { /* COS17_KGSL_PM_RUNTIME_FIX */\n"
                "\t\tpm_runtime_put_noidle(&device->pdev->dev);\n"
                "\t\tdev_err(device->dev,\n"
                '\t\t\t     "Runtime PM: Unable to wake up the device, rc = %d\\n",\n'
                "\t\t\t     result);\n"
                "\t\treturn result;\n"
                "\t}",
            )],
        ),
        (
            "techpack/display/msm/dsi/dsi_ctrl.c",
            "/* COS17_DSI_CTRL_PM_RUNTIME_FIX */",
            "dsi_ctrl.c call pm_runtime_put_noidle on pm_runtime_get_sync failure",
            [(
                "\t\trc = pm_runtime_get_sync(dsi_ctrl->drm_dev->dev);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl,\n"
                '\t\t\t\t"Power resource enable failed, rc=%d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}",
                "\t\trc = pm_runtime_get_sync(dsi_ctrl->drm_dev->dev);\n"
                "\t\tif (rc < 0) { /* COS17_DSI_CTRL_PM_RUNTIME_FIX */\n"
                "\t\t\tpm_runtime_put_noidle(dsi_ctrl->drm_dev->dev);\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl,\n"
                '\t\t\t\t"Power resource enable failed, rc=%d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}",
            )],
        ),
        (
            "techpack/display/msm/dsi/dsi_display.c",
            "/* COS17_DSI_DISPLAY_PM_RUNTIME_FIX */",
            "dsi_display.c call pm_runtime_put_noidle on pm_runtime_get_sync failure",
            [(
                "\trc = pm_runtime_get_sync(display->drm_dev->dev);\n"
                "\tif (rc < 0) {\n"
                '\t\tDSI_ERR("failed to vote gdsc for continuous splash, rc=%d\\n",\n'
                "\t\t\t\t\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}",
                "\trc = pm_runtime_get_sync(display->drm_dev->dev);\n"
                "\tif (rc < 0) { /* COS17_DSI_DISPLAY_PM_RUNTIME_FIX */\n"
                "\t\tpm_runtime_put_noidle(display->drm_dev->dev);\n"
                '\t\tDSI_ERR("failed to vote gdsc for continuous splash, rc=%d\\n",\n'
                "\t\t\t\t\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}",
            )],
        ),
        (
            "techpack/display/msm/dp/dp_power.c",
            "/* COS17_DP_POWER_PM_RUNTIME_FIX */",
            "dp_power.c call pm_runtime_put_noidle on pm_runtime_get_sync failure",
            [(
                "\trc = pm_runtime_get_sync(dp_power->drm_dev->dev);\n"
                "\tif (rc < 0) {\n"
                '\t\tDP_ERR("Power resource enable failed\\n");\n'
                "\t\tgoto err_sde_power;\n"
                "\t}",
                "\trc = pm_runtime_get_sync(dp_power->drm_dev->dev);\n"
                "\tif (rc < 0) { /* COS17_DP_POWER_PM_RUNTIME_FIX */\n"
                "\t\tpm_runtime_put_noidle(dp_power->drm_dev->dev);\n"
                '\t\tDP_ERR("Power resource enable failed\\n");\n'
                "\t\tgoto err_sde_power;\n"
                "\t}",
            )],
        ),
        (
            "techpack/display/msm/msm_drv.c",
            "/* COS17_MSM_DRV_PM_RUNTIME_FIX */",
            "msm_drv.c balance pm_runtime on pm_runtime_get_sync failure",
            [(
                "\tret = pm_runtime_get_sync(dev);\n"
                "\tif (ret < 0) {\n"
                '\t\tdev_err(dev, "resource enable failed: %d\\n", ret);\n'
                "\t\tgoto pm_runtime_error;\n"
                "\t}",
                "\tret = pm_runtime_get_sync(dev);\n"
                "\tif (ret < 0) { /* COS17_MSM_DRV_PM_RUNTIME_FIX */\n"
                "\t\tpm_runtime_put_noidle(dev);\n"
                "\t\tpm_runtime_disable(dev);\n"
                '\t\tdev_err(dev, "resource enable failed: %d\\n", ret);\n'
                "\t\tgoto pm_runtime_error;\n"
                "\t}",
            )],
        ),
        (
            "techpack/display/msm/sde/sde_kms.c",
            "/* COS17_SDE_KMS_PM_RUNTIME_FIX */",
            "sde_kms.c call pm_runtime_put_noidle on pm_runtime_get_sync failure",
            [
                (
                    "\t\tret = pm_runtime_get_sync(sde_kms->dev->dev);\n"
                    "\t\tif (ret < 0) {\n"
                    '\t\t\tSDE_ERROR("failed to enable resource, ret:%d\\n", ret);\n'
                    "\t\t\treturn ret;\n"
                    "\t\t}",
                    "\t\tret = pm_runtime_get_sync(sde_kms->dev->dev);\n"
                    "\t\tif (ret < 0) { /* COS17_SDE_KMS_PM_RUNTIME_FIX */\n"
                    "\t\t\tpm_runtime_put_noidle(sde_kms->dev->dev);\n"
                    '\t\t\tSDE_ERROR("failed to enable resource, ret:%d\\n", ret);\n'
                    "\t\t\treturn ret;\n"
                    "\t\t}",
                ),
                (
                    '\tSDE_ATRACE_BEGIN("prepare_commit");\n'
                    "\trc = pm_runtime_get_sync(sde_kms->dev->dev);\n"
                    "\tif (rc < 0) {\n"
                    '\t\tSDE_ERROR("failed to enable power resources %d\\n", rc);\n'
                    "\t\tSDE_EVT32(rc, SDE_EVTLOG_ERROR);\n"
                    "\t\tgoto end;\n"
                    "\t}",
                    '\tSDE_ATRACE_BEGIN("prepare_commit");\n'
                    "\trc = pm_runtime_get_sync(sde_kms->dev->dev);\n"
                    "\tif (rc < 0) {\n"
                    "\t\tpm_runtime_put_noidle(sde_kms->dev->dev);\n"
                    '\t\tSDE_ERROR("failed to enable power resources %d\\n", rc);\n'
                    "\t\tSDE_EVT32(rc, SDE_EVTLOG_ERROR);\n"
                    "\t\tgoto end;\n"
                    "\t}",
                ),
            ],
        ),
        (
            "techpack/display/msm/sde/sde_crtc.c",
            "/* COS17_SDE_CRTC_PM_RUNTIME_FIX */",
            "sde_crtc.c call pm_runtime_put_noidle on pm_runtime_get_sync failures",
            [
                (
                    "\t\tret = pm_runtime_get_sync(crtc->dev->dev);\n"
                    "\t\tif (ret < 0)\n"
                    "\t\t\treturn ret;",
                    "\t\tret = pm_runtime_get_sync(crtc->dev->dev);\n"
                    "\t\tif (ret < 0) { /* COS17_SDE_CRTC_PM_RUNTIME_FIX */\n"
                    "\t\t\tpm_runtime_put_noidle(crtc->dev->dev);\n"
                    "\t\t\treturn ret;\n"
                    "\t\t}",
                ),
                (
                    "\trc = pm_runtime_get_sync(crtc->dev->dev);\n"
                    "\tif (rc < 0)\n"
                    "\t\treturn rc;",
                    "\trc = pm_runtime_get_sync(crtc->dev->dev);\n"
                    "\tif (rc < 0) {\n"
                    "\t\tpm_runtime_put_noidle(crtc->dev->dev);\n"
                    "\t\treturn rc;\n"
                    "\t}",
                ),
                (
                    "\t\tret = pm_runtime_get_sync(crtc_drm->dev->dev);\n"
                    "\t\tif (ret < 0) {\n"
                    "\t\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\t\tkfree(node);\n"
                    "\t\t\treturn ret;\n"
                    "\t\t}",
                    "\t\tret = pm_runtime_get_sync(crtc_drm->dev->dev);\n"
                    "\t\tif (ret < 0) {\n"
                    "\t\t\tpm_runtime_put_noidle(crtc_drm->dev->dev);\n"
                    "\t\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\t\tkfree(node);\n"
                    "\t\t\treturn ret;\n"
                    "\t\t}",
                ),
                (
                    "\tret = pm_runtime_get_sync(crtc_drm->dev->dev);\n"
                    "\tif (ret < 0) {\n"
                    '\t\tSDE_ERROR("failed to enable power resource %d\\n", ret);\n'
                    "\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\tkfree(node);\n"
                    "\t\treturn ret;\n"
                    "\t}",
                    "\tret = pm_runtime_get_sync(crtc_drm->dev->dev);\n"
                    "\tif (ret < 0) {\n"
                    "\t\tpm_runtime_put_noidle(crtc_drm->dev->dev);\n"
                    '\t\tSDE_ERROR("failed to enable power resource %d\\n", ret);\n'
                    "\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\tkfree(node);\n"
                    "\t\treturn ret;\n"
                    "\t}",
                ),
            ],
        ),
        (
            "techpack/display/msm/sde/sde_encoder.c",
            "/* COS17_SDE_ENCODER_PM_RUNTIME_FIX */",
            "sde_encoder.c call pm_runtime_put_noidle on pm_runtime_get_sync failures",
            [
                (
                    "\t\trc = pm_runtime_get_sync(drm_enc->dev->dev);\n"
                    "\t\tif (rc < 0) {\n"
                    '\t\t\tSDE_ERROR("failed to enable power resource %d\\n", rc);\n'
                    "\t\t\tSDE_EVT32(rc, SDE_EVTLOG_ERROR);\n"
                    "\t\t\treturn rc;\n"
                    "\t\t}",
                    "\t\trc = pm_runtime_get_sync(drm_enc->dev->dev);\n"
                    "\t\tif (rc < 0) { /* COS17_SDE_ENCODER_PM_RUNTIME_FIX */\n"
                    "\t\t\tpm_runtime_put_noidle(drm_enc->dev->dev);\n"
                    '\t\t\tSDE_ERROR("failed to enable power resource %d\\n", rc);\n'
                    "\t\t\tSDE_EVT32(rc, SDE_EVTLOG_ERROR);\n"
                    "\t\t\treturn rc;\n"
                    "\t\t}",
                ),
                (
                    "\trc = pm_runtime_get_sync(drm_enc->dev->dev);\n"
                    "\tif (rc < 0)\n"
                    "\t\treturn rc;",
                    "\trc = pm_runtime_get_sync(drm_enc->dev->dev);\n"
                    "\tif (rc < 0) {\n"
                    "\t\tpm_runtime_put_noidle(drm_enc->dev->dev);\n"
                    "\t\treturn rc;\n"
                    "\t}",
                ),
            ],
        ),
        (
            "techpack/display/msm/sde/sde_core_irq.c",
            "/* COS17_SDE_CORE_IRQ_PM_RUNTIME_FIX */",
            "sde_core_irq.c call pm_runtime_put_noidle on pm_runtime_get_sync failures",
            [
                (
                    "\t\trc = pm_runtime_get_sync(sde_kms->dev->dev);\n"
                    "\t\tif (rc < 0) {\n"
                    '\t\t\tSDE_ERROR("failed to enable power resource %d\\n", rc);\n'
                    "\t\t\tSDE_EVT32(rc, SDE_EVTLOG_ERROR);\n"
                    "\t\t\treturn;\n"
                    "\t\t}",
                    "\t\trc = pm_runtime_get_sync(sde_kms->dev->dev);\n"
                    "\t\tif (rc < 0) { /* COS17_SDE_CORE_IRQ_PM_RUNTIME_FIX */\n"
                    "\t\t\tpm_runtime_put_noidle(sde_kms->dev->dev);\n"
                    '\t\t\tSDE_ERROR("failed to enable power resource %d\\n", rc);\n'
                    "\t\t\tSDE_EVT32(rc, SDE_EVTLOG_ERROR);\n"
                    "\t\t\treturn;\n"
                    "\t\t}",
                ),
                (
                    "\n\trc = pm_runtime_get_sync(sde_kms->dev->dev);\n"
                    "\tif (rc < 0) {\n"
                    '\t\tSDE_ERROR("failed to enable power resource %d\\n", rc);\n'
                    "\t\tSDE_EVT32(rc, SDE_EVTLOG_ERROR);\n"
                    "\t\treturn;\n"
                    "\t}",
                    "\n\trc = pm_runtime_get_sync(sde_kms->dev->dev);\n"
                    "\tif (rc < 0) {\n"
                    "\t\tpm_runtime_put_noidle(sde_kms->dev->dev);\n"
                    '\t\tSDE_ERROR("failed to enable power resource %d\\n", rc);\n'
                    "\t\tSDE_EVT32(rc, SDE_EVTLOG_ERROR);\n"
                    "\t\treturn;\n"
                    "\t}",
                ),
            ],
        ),
        (
            "techpack/display/msm/sde/sde_color_processing.c",
            "/* COS17_SDE_CP_PM_RUNTIME_FIX */",
            "sde_color_processing.c call pm_runtime_put_noidle on pm_runtime_get_sync failures",
            [
                (
                    "\tpriv = kms->dev->dev_private;\n"
                    "\tret = pm_runtime_get_sync(kms->dev->dev);\n"
                    "\tif (ret < 0) {\n"
                    '\t\tSDE_ERROR("failed to enable power resource %d\\n", ret);\n'
                    "\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\treturn;\n"
                    "\t}",
                    "\tpriv = kms->dev->dev_private;\n"
                    "\tret = pm_runtime_get_sync(kms->dev->dev);\n"
                    "\tif (ret < 0) { /* COS17_SDE_CP_PM_RUNTIME_FIX */\n"
                    "\t\tpm_runtime_put_noidle(kms->dev->dev);\n"
                    '\t\tSDE_ERROR("failed to enable power resource %d\\n", ret);\n'
                    "\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\treturn;\n"
                    "\t}",
                ),
                (
                    "\t\t/* unlock histogram */\n"
                    "\t\tret = pm_runtime_get_sync(kms->dev->dev);\n"
                    "\t\tif (ret < 0) {\n"
                    '\t\t\tSDE_ERROR("failed to enable power resource %d\\n", ret);\n'
                    "\t\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\t\treturn;\n"
                    "\t\t}",
                    "\t\t/* unlock histogram */\n"
                    "\t\tret = pm_runtime_get_sync(kms->dev->dev);\n"
                    "\t\tif (ret < 0) {\n"
                    "\t\t\tpm_runtime_put_noidle(kms->dev->dev);\n"
                    '\t\t\tSDE_ERROR("failed to enable power resource %d\\n", ret);\n'
                    "\t\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\t\treturn;\n"
                    "\t\t}",
                ),
                (
                    "\t\t\tret = pm_runtime_get_sync(kms->dev->dev);\n"
                    "\t\t\tif (ret < 0) {\n"
                    '\t\t\t\tSDE_ERROR("failed to enable power %d\\n", ret);\n'
                    "\t\t\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\t\t\treturn;\n"
                    "\t\t\t}",
                    "\t\t\tret = pm_runtime_get_sync(kms->dev->dev);\n"
                    "\t\t\tif (ret < 0) {\n"
                    "\t\t\t\tpm_runtime_put_noidle(kms->dev->dev);\n"
                    '\t\t\t\tSDE_ERROR("failed to enable power %d\\n", ret);\n'
                    "\t\t\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\t\t\treturn;\n"
                    "\t\t\t}",
                ),
                (
                    "\tret = pm_runtime_get_sync(kms->dev->dev);\n"
                    "\tif (ret < 0) {\n"
                    '\t\tSDE_ERROR("failed to enable power resource %d\\n", ret);\n'
                    "\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\treturn;\n"
                    "\t}\n\n"
                    "\t/* read histogram data into blob */",
                    "\tret = pm_runtime_get_sync(kms->dev->dev);\n"
                    "\tif (ret < 0) {\n"
                    "\t\tpm_runtime_put_noidle(kms->dev->dev);\n"
                    '\t\tSDE_ERROR("failed to enable power resource %d\\n", ret);\n'
                    "\t\tSDE_EVT32(ret, SDE_EVTLOG_ERROR);\n"
                    "\t\treturn;\n"
                    "\t}\n\n"
                    "\t/* read histogram data into blob */",
                ),
            ],
        ),
        (
            "techpack/display/msm/sde_dbg.c",
            "/* COS17_SDE_DBG_PM_RUNTIME_FIX */",
            "sde_dbg.c call pm_runtime_put_noidle on pm_runtime_get_sync failure",
            [(
                "\t\trc = pm_runtime_get_sync(sde_dbg_base.dev);\n"
                "\t\tif (rc < 0) {\n"
                '\t\t\tpr_err("failed to enable power %d\\n", rc);\n'
                "\t\t\tlen = rc;\n"
                "\t\t\tgoto end;\n"
                "\t\t}",
                "\t\trc = pm_runtime_get_sync(sde_dbg_base.dev);\n"
                "\t\tif (rc < 0) { /* COS17_SDE_DBG_PM_RUNTIME_FIX */\n"
                "\t\t\tpm_runtime_put_noidle(sde_dbg_base.dev);\n"
                '\t\t\tpr_err("failed to enable power %d\\n", rc);\n'
                "\t\t\tlen = rc;\n"
                "\t\t\tgoto end;\n"
                "\t\t}",
            )],
        ),
    ]

    for rel_path, marker, desc, pairs in _pm_runtime_fixes:
        full_path = os.path.join(kroot, rel_path)
        if not os.path.exists(full_path):
            continue

        def _make_pm_xform(m=marker, p_list=pairs, rp=rel_path):
            def _xform(txt: str) -> str:
                if m in txt:
                    return txt
                for old, new in p_list:
                    assert txt.count(old) == 1, f"Anchor not unique in {rp}: {old!r}"
                    txt = txt.replace(old, new, 1)
                return txt
            return _xform

        patch_file(full_path, desc, _make_pm_xform())

    def _audio_hwacc_rc(txt: str) -> str:
        marker = "/* COS17_AUDIO_HWACC_RC_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\tq6asm_read_v2(effects->ac, effects->config.buf_cfg.input_len);\n"
            "\t\t/* Read might fail initially, don't error out */\n"
            "\t\tif (rc < 0)\n"
            '\t\t\tpr_err("%s: read failed\\n", __func__);'
        )
        new = (
            f"\t\trc = q6asm_read_v2(effects->ac, effects->config.buf_cfg.input_len); {marker}\n"
            "\t\t/* Read might fail initially, don't error out */\n"
            "\t\tif (rc < 0)\n"
            '\t\t\tpr_err("%s: read failed\\n", __func__);'
        )
        assert txt.count(old) == 1, "Anchor q6asm_read_v2 not unique in audio_hwacc_effects.c"
        return txt.replace(old, new, 1)

    audio_hwacc_path = os.path.join(kroot, "techpack/audio/dsp/codecs/audio_hwacc_effects.c")
    if os.path.exists(audio_hwacc_path):
        patch_file(audio_hwacc_path, "audio_hwacc_effects.c assign q6asm_read_v2 return value to rc", _audio_hwacc_rc)

    def _rmnet_iplen(txt: str) -> str:
        marker = "/* COS17_RMNET_IPLEN_SIGNED_FIX */"
        if marker in txt:
            return txt
        old = (
            "static void rmnet_map_move_headers(struct sk_buff *skb)\n"
            "{\n"
            "\tstruct iphdr *iph;\n"
            "\tu16 ip_len;\n"
            "\tu16 trans_len = 0;\n"
            "\tu8 proto;"
        )
        new = (
            "static void rmnet_map_move_headers(struct sk_buff *skb)\n"
            "{\n"
            "\tstruct iphdr *iph;\n"
            f"\tint ip_len; {marker}\n"
            "\tu16 trans_len = 0;\n"
            "\tu8 proto;"
        )
        assert txt.count(old) == 1, "Anchor rmnet_map_move_headers not unique in rmnet_map_data.c"
        return txt.replace(old, new, 1)

    rmnet_map_path = os.path.join(kroot, "techpack/datarmnet/core/rmnet_map_data.c")
    if os.path.exists(rmnet_map_path):
        patch_file(rmnet_map_path, "rmnet_map_data.c fix u16 ip_len underflow in rmnet_map_move_headers", _rmnet_iplen)

    def _cam_smmu_map_sg(txt: str) -> str:
        marker = "/* COS17_CAM_SMMU_MAP_SG_FIX */"
        if marker in txt:
            return txt

        h1_old = (
            "\tif (size != sec_heap_iova_len) {\n"
            '\t\tCAM_ERR(CAM_SMMU, "IOMMU mapping failed");\n'
            "\t\tgoto err_unmap_sg;\n"
            "\t}"
        )
        h1_new = (
            f"\tif (size != sec_heap_iova_len) {{ {marker}\n"
            '\t\tCAM_ERR(CAM_SMMU, "IOMMU mapping failed");\n'
            "\t\trc = -ENOMEM;\n"
            "\t\tgoto err_unmap_sg;\n"
            "\t}"
        )
        assert txt.count(h1_old) == 1, "Anchor reserve_sec_heap not unique in cam_smmu_api.c"
        txt = txt.replace(h1_old, h1_new, 1)

        h2_old = (
            "\t\tsize = iommu_map_sg(domain, iova, table->sgl, table->nents,\n"
            "\t\t\t\tprot);\n\n"
            "\t\tif (size < 0) {\n"
            '\t\t\tCAM_ERR(CAM_SMMU, "IOMMU mapping failed");\n'
            "\t\t\trc = cam_smmu_free_iova(iova,\n"
            "\t\t\t\tsize, iommu_cb_set.cb_info[idx].handle);\n"
            "\t\t\tif (rc)\n"
            '\t\t\t\tCAM_ERR(CAM_SMMU, "IOVA free failed");\n'
            "\t\t\trc = -ENOMEM;\n"
            "\t\t\tgoto err_unmap_sg;\n"
            "\t\t}"
        )
        h2_new = (
            "\t\tsize = iommu_map_sg(domain, iova, table->sgl, table->nents,\n"
            "\t\t\t\tprot);\n\n"
            "\t\tif (!size || IS_ERR_VALUE(size) || size < *len_ptr) {\n"
            '\t\t\tCAM_ERR(CAM_SMMU, "IOMMU mapping failed");\n'
            "\t\t\tif (size && !IS_ERR_VALUE(size))\n"
            "\t\t\t\tiommu_unmap(domain, iova, size);\n"
            "\t\t\trc = cam_smmu_free_iova(iova,\n"
            "\t\t\t\t*len_ptr, iommu_cb_set.cb_info[idx].handle);\n"
            "\t\t\tif (rc)\n"
            '\t\t\t\tCAM_ERR(CAM_SMMU, "IOVA free failed");\n'
            "\t\t\trc = -ENOMEM;\n"
            "\t\t\tgoto err_unmap_sg;\n"
            "\t\t}"
        )
        assert txt.count(h2_old) == 1, "Anchor map_buffer_validate not unique in cam_smmu_api.c"
        txt = txt.replace(h2_old, h2_new, 1)

        h3a_old = (
            "\tif (iommu_map_sg(domain,\n"
            "\t\tiova,\n"
            "\t\ttable->sgl,\n"
            "\t\ttable->nents,\n"
            "\t\tiommu_dir) != virt_len) {\n"
            '\t\tCAM_ERR(CAM_SMMU, "iommu_map_sg() failed");\n'
            "\t\tgoto err_iommu_map;\n"
            "\t}"
        )
        h3a_new = (
            "\tif (iommu_map_sg(domain,\n"
            "\t\tiova,\n"
            "\t\ttable->sgl,\n"
            "\t\ttable->nents,\n"
            "\t\tiommu_dir) != virt_len) {\n"
            '\t\tCAM_ERR(CAM_SMMU, "iommu_map_sg() failed");\n'
            "\t\trc = -ENOMEM;\n"
            "\t\tgoto err_scratch_va;\n"
            "\t}"
        )
        assert txt.count(h3a_old) == 1, "Anchor map_scratch_buffer iommu_map_sg not unique in cam_smmu_api.c"
        txt = txt.replace(h3a_old, h3a_new, 1)

        h3b_old = (
            "err_mapping_info:\n"
            "\tunmapped = iommu_unmap(domain, iova,  virt_len);\n"
            "\tif (unmapped != virt_len)\n"
            '\t\tCAM_ERR(CAM_SMMU, "Unmapped only %zx instead of %zx",\n'
            "\t\t\tunmapped, virt_len);\n"
            "err_iommu_map:\n"
            "\t__free_pages(page, get_order(phys_len));"
        )
        h3b_new = (
            "err_mapping_info:\n"
            "\tunmapped = iommu_unmap(domain, iova,  virt_len);\n"
            "\tif (unmapped != virt_len)\n"
            '\t\tCAM_ERR(CAM_SMMU, "Unmapped only %zx instead of %zx",\n'
            "\t\t\tunmapped, virt_len);\n"
            "err_scratch_va:\n"
            "\tcam_smmu_free_scratch_va(&iommu_cb_set.cb_info[idx].scratch_map,\n"
            "\t\tiova, virt_len);\n"
            "err_iommu_map:\n"
            "\t__free_pages(page, get_order(phys_len));"
        )
        assert txt.count(h3b_old) == 1, "Anchor map_scratch_buffer err_mapping_info not unique in cam_smmu_api.c"
        txt = txt.replace(h3b_old, h3b_new, 1)
        return txt

    cam_smmu_path = os.path.join(kroot, "techpack/camera/drivers/cam_smmu/cam_smmu_api.c")
    if os.path.exists(cam_smmu_path):
        patch_file(cam_smmu_path, "cam_smmu_api.c fix iommu_map_sg checks, rc=0 and scratch_va leaks", _cam_smmu_map_sg)

    def _cam_cci_rc(txt: str) -> str:
        marker = "/* COS17_CAM_CCI_RC_SIGNED_FIX */"
        if marker in txt:
            return txt
        old = (
            "static int32_t cam_cci_release(struct v4l2_subdev *sd,\n"
            "\tenum cci_i2c_master_t master)\n"
            "{\n"
            "\tuint8_t rc = 0;\n"
            "\tstruct cci_device *cci_dev;"
        )
        new = (
            "static int32_t cam_cci_release(struct v4l2_subdev *sd,\n"
            "\tenum cci_i2c_master_t master)\n"
            "{\n"
            f"\tint32_t rc = 0; {marker}\n"
            "\tstruct cci_device *cci_dev;"
        )
        assert txt.count(old) == 1, "Anchor cam_cci_release not unique in cam_cci_core.c"
        return txt.replace(old, new, 1)

    cam_cci_path = os.path.join(kroot, "techpack/camera/drivers/cam_sensor_module/cam_cci/cam_cci_core.c")
    if os.path.exists(cam_cci_path):
        patch_file(cam_cci_path, "cam_cci_core.c fix uint8_t rc in cam_cci_release", _cam_cci_rc)

    _wlan_signed_fixes = [
        (
            "drivers/staging/qcacld-3.0/os_if/interop_issues_ap/src/wlan_cfg80211_interop_issues_ap.c",
            "/* COS17_WLAN_INTEROP_COUNT_SIGNED_FIX */",
            "wlan_cfg80211_interop_issues_ap.c fix uint32_t count < 0 check",
            [(
                "\tuint32_t count = 0;\n"
                "\tstruct wlan_interop_issues_ap_info interop_issues_ap = {0};",
                "\tint count = 0; /* COS17_WLAN_INTEROP_COUNT_SIGNED_FIX */\n"
                "\tstruct wlan_interop_issues_ap_info interop_issues_ap = {0};",
            )],
        ),
        (
            "drivers/staging/qca-wifi-host-cmn/target_if/spectral/target_if_spectral.c",
            "/* COS17_WLAN_SPECTRAL_CFREQ2_SIGNED_FIX */",
            "target_if_spectral.c fix uint32_t cfreq2 < 0 check",
            [(
                "\tuint32_t agile_end_freq;\n"
                "\tuint32_t cfreq2;",
                "\tuint32_t agile_end_freq;\n"
                "\tint16_t cfreq2; /* COS17_WLAN_SPECTRAL_CFREQ2_SIGNED_FIX */",
            )],
        ),
        (
            "drivers/staging/qca-wifi-host-cmn/dp/inc/cdp_txrx_ops.h",
            "/* COS17_WLAN_MON_VDEV_SIGNED_FIX */",
            "cdp_txrx_ops.h return int from txrx_get_mon_vdev_from_pdev",
            [(
                "\tuint8_t (*txrx_get_mon_vdev_from_pdev)(struct cdp_soc_t *soc,\n"
                "\t\t\t\t\t       uint8_t pdev_id);",
                "\tint (*txrx_get_mon_vdev_from_pdev)(struct cdp_soc_t *soc, /* COS17_WLAN_MON_VDEV_SIGNED_FIX */\n"
                "\t\t\t\t\t   uint8_t pdev_id);",
            )],
        ),
        (
            "drivers/staging/qca-wifi-host-cmn/dp/inc/cdp_txrx_cmn.h",
            "/* COS17_WLAN_MON_VDEV_SIGNED_FIX */",
            "cdp_txrx_cmn.h return int from cdp_get_mon_vdev_from_pdev",
            [(
                "static inline uint8_t\n"
                "cdp_get_mon_vdev_from_pdev(ol_txrx_soc_handle soc, uint8_t pdev_id)",
                "static inline int /* COS17_WLAN_MON_VDEV_SIGNED_FIX */\n"
                "cdp_get_mon_vdev_from_pdev(ol_txrx_soc_handle soc, uint8_t pdev_id)",
            )],
        ),
        (
            "drivers/staging/qca-wifi-host-cmn/dp/wifi3.0/dp_main.c",
            "/* COS17_WLAN_MON_VDEV_SIGNED_FIX */",
            "dp_main.c return int from dp_get_mon_vdev_from_pdev_wifi3",
            [(
                "static uint8_t dp_get_mon_vdev_from_pdev_wifi3(struct cdp_soc_t *soc_hdl,\n"
                "\t\t\t\t\t       uint8_t pdev_id)",
                "static int dp_get_mon_vdev_from_pdev_wifi3(struct cdp_soc_t *soc_hdl, /* COS17_WLAN_MON_VDEV_SIGNED_FIX */\n"
                "\t\t\t\t\t   uint8_t pdev_id)",
            )],
        ),
        (
            "drivers/staging/qcacld-3.0/core/dp/txrx/ol_txrx.h",
            "/* COS17_WLAN_MON_VDEV_SIGNED_FIX */",
            "ol_txrx.h declare int return for ol_txrx_get_mon_vdev_from_pdev",
            [(
                "uint8_t ol_txrx_get_mon_vdev_from_pdev(struct cdp_soc_t *soc,\n"
                "\t\t\t\t       uint8_t pdev_id);",
                "int ol_txrx_get_mon_vdev_from_pdev(struct cdp_soc_t *soc, /* COS17_WLAN_MON_VDEV_SIGNED_FIX */\n"
                "\t\t\t\t   uint8_t pdev_id);",
            )],
        ),
        (
            "drivers/staging/qcacld-3.0/core/dp/txrx/ol_txrx.c",
            "/* COS17_WLAN_MON_VDEV_SIGNED_FIX */",
            "ol_txrx.c return int and guard monitor_vdev NULL in ol_txrx_get_mon_vdev_from_pdev",
            [(
                "uint8_t ol_txrx_get_mon_vdev_from_pdev(struct cdp_soc_t *soc_hdl,\n"
                "\t\t\t\t       uint8_t pdev_id)\n"
                "{\n"
                "\tstruct ol_txrx_soc_t *soc = (struct ol_txrx_soc_t *)soc_hdl;\n"
                "\tol_txrx_pdev_handle pdev = ol_txrx_get_pdev_from_pdev_id(soc, pdev_id);\n\n"
                "\tif (qdf_unlikely(!pdev))\n"
                "\t\treturn -EINVAL;",
                "int ol_txrx_get_mon_vdev_from_pdev(struct cdp_soc_t *soc_hdl, /* COS17_WLAN_MON_VDEV_SIGNED_FIX */\n"
                "\t\t\t\t   uint8_t pdev_id)\n"
                "{\n"
                "\tstruct ol_txrx_soc_t *soc = (struct ol_txrx_soc_t *)soc_hdl;\n"
                "\tol_txrx_pdev_handle pdev = ol_txrx_get_pdev_from_pdev_id(soc, pdev_id);\n\n"
                "\tif (qdf_unlikely(!pdev || !pdev->monitor_vdev))\n"
                "\t\treturn -EINVAL;",
            )],
        ),
        (
            "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_rx_monitor.c",
            "/* COS17_WLAN_MON_VDEV_SIGNED_FIX */",
            "wlan_hdd_rx_monitor.c fix uint8_t vdev_id < 0 check",
            [(
                "\tvoid *soc = cds_get_context(QDF_MODULE_ID_SOC);\n"
                "\tuint8_t vdev_id;\n\n"
                "\thdd_enter_dev(dev);\n\n"
                "\tvdev_id = cdp_get_mon_vdev_from_pdev(soc, OL_TXRX_PDEV_ID);\n"
                "\tif (vdev_id < 0)\n"
                "\t\treturn -EINVAL;\n\n"
                "\treturn cdp_set_monitor_mode(soc, vdev_id, false);",
                "\tvoid *soc = cds_get_context(QDF_MODULE_ID_SOC);\n"
                "\tint vdev_id; /* COS17_WLAN_MON_VDEV_SIGNED_FIX */\n\n"
                "\thdd_enter_dev(dev);\n\n"
                "\tvdev_id = cdp_get_mon_vdev_from_pdev(soc, OL_TXRX_PDEV_ID);\n"
                "\tif (vdev_id < 0)\n"
                "\t\treturn -EINVAL;\n\n"
                "\treturn cdp_set_monitor_mode(soc, (uint8_t)vdev_id, false);",
            )],
        ),
    ]

    for rel_path, marker, desc, pairs in _wlan_signed_fixes:
        full_path = os.path.join(kroot, rel_path)
        if not os.path.exists(full_path):
            continue

        def _make_wlan_xform(m=marker, p_list=pairs, rp=rel_path):
            def _xform(txt: str) -> str:
                if m in txt:
                    return txt
                for old, new in p_list:
                    assert txt.count(old) == 1, f"Anchor not unique in {rp}: {old!r}"
                    txt = txt.replace(old, new, 1)
                return txt
            return _xform

        patch_file(full_path, desc, _make_wlan_xform())

    def _wcd938x_mode(txt: str) -> str:
        marker = "/* COS17_WCD938X_MODE_SIGNED_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tint ret = 0;\n"
            "\tu8 mode = 0;\n\n"
            '\tdev_dbg(component->dev, "%s wname: %s event: %d\\n", __func__,\n'
            "\t\tw->name, event);\n\n"
            "\tswitch (event) {\n"
            "\tcase SND_SOC_DAPM_PRE_PMU:\n"
            "\t\tsnd_soc_component_update_bits(component,\n"
            "\t\t\t\tWCD938X_DIGITAL_CDC_ANA_CLK_CTL, 0x08, 0x08);"
        )
        new = (
            "\tint ret = 0;\n"
            f"\tint mode = 0; {marker}\n\n"
            '\tdev_dbg(component->dev, "%s wname: %s event: %d\\n", __func__,\n'
            "\t\tw->name, event);\n\n"
            "\tswitch (event) {\n"
            "\tcase SND_SOC_DAPM_PRE_PMU:\n"
            "\t\tsnd_soc_component_update_bits(component,\n"
            "\t\t\t\tWCD938X_DIGITAL_CDC_ANA_CLK_CTL, 0x08, 0x08);"
        )
        assert txt.count(old) == 1, "Anchor wcd938x_enable_req not unique in wcd938x.c"
        return txt.replace(old, new, 1)

    wcd938x_path = os.path.join(kroot, "techpack/audio/asoc/codecs/wcd938x/wcd938x.c")
    if os.path.exists(wcd938x_path):
        patch_file(wcd938x_path, "wcd938x.c fix u8 mode < 0 check in wcd938x_enable_req", _wcd938x_mode)

    def _tfa98xx_pga(txt: str) -> str:
        marker = "/* COS17_TFA98XX_PGA_SIGNED_FIX */"
        if marker in txt:
            return txt
        old = (
            "static int tfa98xx_dbgfs_pga_gain_get(void *data, u64 *val)\n"
            "{\n"
            "\tstruct i2c_client *i2c = (struct i2c_client *)data;\n"
            "\tstruct tfa98xx *tfa98xx = i2c_get_clientdata(i2c);\n"
            "\tunsigned int value;\n\n"
            "\tvalue = tfa_get_pga_gain(tfa98xx->tfa);"
        )
        new = (
            "static int tfa98xx_dbgfs_pga_gain_get(void *data, u64 *val)\n"
            "{\n"
            "\tstruct i2c_client *i2c = (struct i2c_client *)data;\n"
            "\tstruct tfa98xx *tfa98xx = i2c_get_clientdata(i2c);\n"
            f"\tint value; {marker}\n\n"
            "\tvalue = tfa_get_pga_gain(tfa98xx->tfa);"
        )
        assert txt.count(old) == 1, "Anchor tfa98xx_dbgfs_pga_gain_get not unique in tfa98xx.c"
        return txt.replace(old, new, 1)

    tfa98xx_pga_path = os.path.join(kroot, "techpack/audio/asoc/codecs/tfa9874/src/tfa98xx.c")
    if os.path.exists(tfa98xx_pga_path):
        patch_file(tfa98xx_pga_path, "tfa98xx.c fix unsigned int value < 0 check in tfa98xx_dbgfs_pga_gain_get", _tfa98xx_pga)

    def _sleep_stats_null(txt: str) -> str:
        marker = "/* COS17_SLEEP_STATS_NULL_FIX */"
        if marker in txt:
            return txt
        old1 = (
            "\toffset_addr = devm_ioremap(&pdev->dev, res->start + config->offset_addr, sizeof(u32));\n"
            "\tif (IS_ERR(offset_addr)) {\n"
            "\t\tret = PTR_ERR(offset_addr);\n"
            "\t\tgoto fail_device_create;\n"
            "\t}"
        )
        new1 = (
            "\toffset_addr = devm_ioremap(&pdev->dev, res->start + config->offset_addr, sizeof(u32));\n"
            f"\tif (!offset_addr) {{ {marker}\n"
            "\t\tret = -ENOMEM;\n"
            "\t\tgoto fail_device_create;\n"
            "\t}"
        )
        old2 = (
            "\tstats_data->config = devm_kcalloc(&pdev->dev, config->num_records,\n"
            "\t\t\t\tsizeof(struct stats_config *), GFP_KERNEL);\n\n"
            "\tstats_data->reg = devm_kcalloc(&pdev->dev, config->num_records, sizeof(void __iomem *),\n"
            "\t\t\t\tGFP_KERNEL);\n\n"
            "\tfor (i = 0; i < config->num_records; i++) {"
        )
        new2 = (
            "\tstats_data->config = devm_kcalloc(&pdev->dev, config->num_records,\n"
            "\t\t\t\tsizeof(struct stats_config *), GFP_KERNEL);\n\n"
            "\tstats_data->reg = devm_kcalloc(&pdev->dev, config->num_records, sizeof(void __iomem *),\n"
            "\t\t\t\tGFP_KERNEL);\n"
            "\tif (!stats_data->config || !stats_data->reg) {\n"
            "\t\tret = -ENOMEM;\n"
            "\t\tgoto fail_device_create;\n"
            "\t}\n\n"
            "\tfor (i = 0; i < config->num_records; i++) {"
        )
        old3 = (
            "\toffset_addr = devm_ioremap(&pdev->dev, res->start + config->ddr_offset_addr, sizeof(u32));\n"
            "\tif (IS_ERR(offset_addr)) {\n"
            "\t\tret = PTR_ERR(offset_addr);\n"
            "\t\tgoto fail_device_create;\n"
            "\t}"
        )
        new3 = (
            "\toffset_addr = devm_ioremap(&pdev->dev, res->start + config->ddr_offset_addr, sizeof(u32));\n"
            "\tif (!offset_addr) {\n"
            "\t\tret = -ENOMEM;\n"
            "\t\tgoto fail_device_create;\n"
            "\t}"
        )
        assert txt.count(old1) == 1, "Anchor old1 not unique in subsystem_sleep_stats.c"
        assert txt.count(old2) == 1, "Anchor old2 not unique in subsystem_sleep_stats.c"
        assert txt.count(old3) == 1, "Anchor old3 not unique in subsystem_sleep_stats.c"
        txt = txt.replace(old1, new1, 1)
        txt = txt.replace(old2, new2, 1)
        return txt.replace(old3, new3, 1)

    sleep_stats_path = os.path.join(kroot, "drivers/soc/qcom/subsystem_sleep_stats.c")
    if os.path.exists(sleep_stats_path):
        patch_file(sleep_stats_path, "subsystem_sleep_stats.c fix devm_ioremap IS_ERR & devm_kcalloc NULL checks", _sleep_stats_null)

    def _rimps_log_ioremap(txt: str) -> str:
        marker = "/* COS17_RIMPS_LOG_IOREMAP_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\tmem_base = devm_ioremap(&pdev->dev, res->start,\n"
            "\t\t\t\t\tresource_size(res));\n"
            "\t\tif (IS_ERR(mem_base)) {\n"
            "\t\t\tret =  PTR_ERR(mem_base);\n"
            "\t\t\tgoto exit;\n"
            "\t\t}"
        )
        new = (
            "\t\tmem_base = devm_ioremap(&pdev->dev, res->start,\n"
            "\t\t\t\t\tresource_size(res));\n"
            f"\t\tif (!mem_base) {{ {marker}\n"
            "\t\t\tret = -ENOMEM;\n"
            "\t\t\tgoto exit;\n"
            "\t\t}"
        )
        assert txt.count(old) == 1, "Anchor mem_base devm_ioremap not unique in rimps_log.c"
        return txt.replace(old, new, 1)

    rimps_log_path = os.path.join(kroot, "drivers/soc/qcom/rimps_log.c")
    if os.path.exists(rimps_log_path):
        patch_file(rimps_log_path, "rimps_log.c fix devm_ioremap IS_ERR check", _rimps_log_ioremap)

    def _rimps_memlat_ioremap(txt: str) -> str:
        marker = "/* COS17_RIMPS_MEMLAT_IOREMAP_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\tmon->perf_base = devm_ioremap(&pdev->dev, res->start,\n"
            "\t\t\t\t\t\tresource_size(res));\n"
            "\t\tif (IS_ERR(mon->perf_base)) {\n"
            '\t\t\tdev_err(dev, "Unable to map perf-base\\n");\n'
            "\t\t\treturn -ENOMEM;\n"
            "\t\t}"
        )
        new = (
            "\t\tmon->perf_base = devm_ioremap(&pdev->dev, res->start,\n"
            "\t\t\t\t\t\tresource_size(res));\n"
            f"\t\tif (!mon->perf_base) {{ {marker}\n"
            '\t\t\tdev_err(dev, "Unable to map perf-base\\n");\n'
            "\t\t\treturn -ENOMEM;\n"
            "\t\t}"
        )
        assert txt.count(old) == 1, "Anchor mon->perf_base devm_ioremap not unique in rimps_memlat.c"
        return txt.replace(old, new, 1)

    rimps_memlat_path = os.path.join(kroot, "drivers/soc/qcom/rimps_memlat.c")
    if os.path.exists(rimps_memlat_path):
        patch_file(rimps_memlat_path, "rimps_memlat.c fix devm_ioremap IS_ERR check", _rimps_memlat_ioremap)

    def _mem_buf_errptr(txt: str) -> str:
        marker = "/* COS17_MEM_BUF_ERRPTR_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (ret < 0) {\n"
            '\t\tpr_err("%s: failed to send memory allocation response rc: %d\\n",\n'
            "\t\t       __func__, ret);\n"
            "\t\tmutex_lock(&mem_buf_xfer_mem_list_lock);\n"
            "\t\tlist_del(&xfer_mem->entry);\n"
            "\t\tmutex_unlock(&mem_buf_xfer_mem_list_lock);\n"
            "\t\tmem_buf_cleanup_alloc_req(xfer_mem);\n"
            "\t} else {"
        )
        new = (
            "\tif (ret < 0) {\n"
            '\t\tpr_err("%s: failed to send memory allocation response rc: %d\\n",\n'
            "\t\t       __func__, ret);\n"
            f"\t\tif (!IS_ERR_OR_NULL(xfer_mem)) {{ {marker}\n"
            "\t\t\tmutex_lock(&mem_buf_xfer_mem_list_lock);\n"
            "\t\t\tlist_del(&xfer_mem->entry);\n"
            "\t\t\tmutex_unlock(&mem_buf_xfer_mem_list_lock);\n"
            "\t\t\tmem_buf_cleanup_alloc_req(xfer_mem);\n"
            "\t\t}\n"
            "\t} else {"
        )
        assert txt.count(old) == 1, "Anchor mem_buf_alloc_work error path not unique in mem-buf.c"
        return txt.replace(old, new, 1)

    mem_buf_path = os.path.join(kroot, "drivers/soc/qcom/mem-buf.c")
    if os.path.exists(mem_buf_path):
        patch_file(mem_buf_path, "mem-buf.c guard ERR_PTR(xfer_mem) deref on hh_msgq_send failure", _mem_buf_errptr)

    def _cam_eeprom_clk(txt: str) -> str:
        marker = "/* COS17_CAM_EEPROM_CLK_IS_ERR_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tfor (i = 0; i < soc_info->num_clk; i++) {\n"
            "\t\tsoc_info->clk[i] = devm_clk_get(soc_info->dev,\n"
            "\t\t\tsoc_info->clk_name[i]);\n"
            "\t\tif (!soc_info->clk[i]) {\n"
            '\t\t\tCAM_ERR(CAM_EEPROM, "get failed for %s",\n'
            "\t\t\t\tsoc_info->clk_name[i]);\n"
            "\t\t\trc = -ENOENT;\n"
            "\t\t\treturn rc;\n"
            "\t\t}\n"
            "\t}"
        )
        new = (
            "\tfor (i = 0; i < soc_info->num_clk; i++) {\n"
            "\t\tsoc_info->clk[i] = devm_clk_get(soc_info->dev,\n"
            "\t\t\tsoc_info->clk_name[i]);\n"
            f"\t\tif (IS_ERR_OR_NULL(soc_info->clk[i])) {{ {marker}\n"
            '\t\t\tCAM_ERR(CAM_EEPROM, "get failed for %s",\n'
            "\t\t\t\tsoc_info->clk_name[i]);\n"
            "\t\t\trc = soc_info->clk[i] ? PTR_ERR(soc_info->clk[i]) : -ENOENT;\n"
            "\t\t\tsoc_info->clk[i] = NULL;\n"
            "\t\t\treturn rc;\n"
            "\t\t}\n"
            "\t}"
        )
        assert txt.count(old) == 1, "Anchor devm_clk_get not unique in cam_eeprom_soc.c"
        return txt.replace(old, new, 1)

    cam_eeprom_soc_path = os.path.join(kroot, "techpack/camera/drivers/cam_sensor_module/cam_eeprom/cam_eeprom_soc.c")
    if os.path.exists(cam_eeprom_soc_path):
        patch_file(cam_eeprom_soc_path, "cam_eeprom_soc.c fix devm_clk_get IS_ERR vs NULL check", _cam_eeprom_clk)

    def _cam_ois_clk(txt: str) -> str:
        marker = "/* COS17_CAM_OIS_CLK_IS_ERR_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tfor (i = 0; i < soc_info->num_clk; i++) {\n"
            "\t\tsoc_info->clk[i] = devm_clk_get(soc_info->dev,\n"
            "\t\t\tsoc_info->clk_name[i]);\n"
            "\t\tif (!soc_info->clk[i]) {\n"
            '\t\t\tCAM_ERR(CAM_SENSOR, "get failed for %s",\n'
            "\t\t\t\tsoc_info->clk_name[i]);\n"
            "\t\t\trc = -ENOENT;\n"
            "\t\t\treturn rc;\n"
            "\t\t}\n"
            "\t}"
        )
        new = (
            "\tfor (i = 0; i < soc_info->num_clk; i++) {\n"
            "\t\tsoc_info->clk[i] = devm_clk_get(soc_info->dev,\n"
            "\t\t\tsoc_info->clk_name[i]);\n"
            f"\t\tif (IS_ERR_OR_NULL(soc_info->clk[i])) {{ {marker}\n"
            '\t\t\tCAM_ERR(CAM_SENSOR, "get failed for %s",\n'
            "\t\t\t\tsoc_info->clk_name[i]);\n"
            "\t\t\trc = soc_info->clk[i] ? PTR_ERR(soc_info->clk[i]) : -ENOENT;\n"
            "\t\t\tsoc_info->clk[i] = NULL;\n"
            "\t\t\treturn rc;\n"
            "\t\t}\n"
            "\t}"
        )
        assert txt.count(old) == 1, "Anchor devm_clk_get not unique in cam_ois_soc.c"
        return txt.replace(old, new, 1)

    cam_ois_soc_path = os.path.join(kroot, "techpack/camera/drivers/cam_sensor_module/cam_ois/cam_ois_soc.c")
    if os.path.exists(cam_ois_soc_path):
        patch_file(cam_ois_soc_path, "cam_ois_soc.c fix devm_clk_get IS_ERR vs NULL check", _cam_ois_clk)

    def _cam_sensor_clk(txt: str) -> str:
        marker = "/* COS17_CAM_SENSOR_CLK_IS_ERR_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tfor (i = 0; i < soc_info->num_clk; i++) {\n"
            "\t\tsoc_info->clk[i] = devm_clk_get(soc_info->dev,\n"
            "\t\t\t\t\tsoc_info->clk_name[i]);\n"
            "\t\tif (!soc_info->clk[i]) {\n"
            '\t\t\tCAM_ERR(CAM_SENSOR, "get failed for %s",\n'
            "\t\t\t\t soc_info->clk_name[i]);\n"
            "\t\t\trc = -ENOENT;\n"
            "\t\t\treturn rc;\n"
            "\t\t}\n"
            "\t}"
        )
        new = (
            "\tfor (i = 0; i < soc_info->num_clk; i++) {\n"
            "\t\tsoc_info->clk[i] = devm_clk_get(soc_info->dev,\n"
            "\t\t\t\t\tsoc_info->clk_name[i]);\n"
            f"\t\tif (IS_ERR_OR_NULL(soc_info->clk[i])) {{ {marker}\n"
            '\t\t\tCAM_ERR(CAM_SENSOR, "get failed for %s",\n'
            "\t\t\t\t soc_info->clk_name[i]);\n"
            "\t\t\trc = soc_info->clk[i] ? PTR_ERR(soc_info->clk[i]) : -ENOENT;\n"
            "\t\t\tsoc_info->clk[i] = NULL;\n"
            "\t\t\treturn rc;\n"
            "\t\t}\n"
            "\t}"
        )
        assert txt.count(old) == 1, "Anchor devm_clk_get not unique in cam_sensor_soc.c"
        return txt.replace(old, new, 1)

    cam_sensor_soc_path = os.path.join(kroot, "techpack/camera/drivers/cam_sensor_module/cam_sensor/cam_sensor_soc.c")
    if os.path.exists(cam_sensor_soc_path):
        patch_file(cam_sensor_soc_path, "cam_sensor_soc.c fix devm_clk_get IS_ERR vs NULL check", _cam_sensor_clk)

    def _cam_soc_util_clk(txt: str) -> str:
        marker = "/* COS17_CAM_SOC_UTIL_CLK_IS_ERR_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tfor (i = 0; i < soc_info->num_clk; i++) {\n"
            "\t\tsoc_info->clk[i] = clk_get(soc_info->dev,\n"
            "\t\t\tsoc_info->clk_name[i]);\n"
            "\t\tif (!soc_info->clk[i]) {\n"
            '\t\t\tCAM_ERR(CAM_UTIL, "get failed for %s",\n'
            "\t\t\t\tsoc_info->clk_name[i]);\n"
            "\t\t\trc = -ENOENT;\n"
            "\t\t\tgoto put_clk;\n"
            "\t\t}\n"
            "\t}"
        )
        new = (
            "\tfor (i = 0; i < soc_info->num_clk; i++) {\n"
            "\t\tsoc_info->clk[i] = clk_get(soc_info->dev,\n"
            "\t\t\tsoc_info->clk_name[i]);\n"
            f"\t\tif (IS_ERR_OR_NULL(soc_info->clk[i])) {{ {marker}\n"
            '\t\t\tCAM_ERR(CAM_UTIL, "get failed for %s",\n'
            "\t\t\t\tsoc_info->clk_name[i]);\n"
            "\t\t\trc = soc_info->clk[i] ? PTR_ERR(soc_info->clk[i]) : -ENOENT;\n"
            "\t\t\tsoc_info->clk[i] = NULL;\n"
            "\t\t\tgoto put_clk;\n"
            "\t\t}\n"
            "\t}"
        )
        assert txt.count(old) == 1, "Anchor clk_get not unique in cam_soc_util.c"
        return txt.replace(old, new, 1)

    cam_soc_util_path = os.path.join(kroot, "techpack/camera/drivers/cam_utils/cam_soc_util.c")
    if os.path.exists(cam_soc_util_path):
        patch_file(cam_soc_util_path, "cam_soc_util.c fix clk_get IS_ERR vs NULL check", _cam_soc_util_clk)

    def _dsi_phy_oom_rc(txt: str) -> str:
        marker = "/* COS17_DSI_PHY_OOM_RC_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tregs = &phy->pwr_info.digital;\n"
            "\tregs->vregs = devm_kzalloc(&pdev->dev, sizeof(struct dsi_vreg),\n"
            "\t\t\t\t   GFP_KERNEL);\n"
            "\tif (!regs->vregs)\n"
            "\t\tgoto error;"
        )
        new = (
            "\tregs = &phy->pwr_info.digital;\n"
            "\tregs->vregs = devm_kzalloc(&pdev->dev, sizeof(struct dsi_vreg),\n"
            "\t\t\t\t   GFP_KERNEL);\n"
            f"\tif (!regs->vregs) {{ {marker}\n"
            "\t\trc = -ENOMEM;\n"
            "\t\tgoto error;\n"
            "\t}"
        )
        assert txt.count(old) == 1, "Anchor dsi_phy_supplies_init OOM not unique in dsi_phy.c"
        return txt.replace(old, new, 1)

    dsi_phy_oom_path = os.path.join(kroot, "techpack/display/msm/dsi/dsi_phy.c")
    if os.path.exists(dsi_phy_oom_path):
        patch_file(dsi_phy_oom_path, "dsi_phy.c return -ENOMEM in dsi_phy_supplies_init on OOM", _dsi_phy_oom_rc)

    def _vidc_probe_oom_rc(txt: str) -> str:
        marker = "/* COS17_VIDC_PROBE_OOM_RC_FIX */"
        if marker in txt:
            return txt
        old1 = (
            "\tvidc_driver->ctxt = kcalloc(core->platform_data->max_inst_count,\n"
            "\t\tsizeof(*vidc_driver->ctxt), GFP_KERNEL);\n"
            "\tif (!vidc_driver->ctxt)\n"
            "\t\tgoto err_vidc_context;"
        )
        new1 = (
            "\tvidc_driver->ctxt = kcalloc(core->platform_data->max_inst_count,\n"
            "\t\tsizeof(*vidc_driver->ctxt), GFP_KERNEL);\n"
            f"\tif (!vidc_driver->ctxt) {{ {marker}\n"
            "\t\trc = -ENOMEM;\n"
            "\t\tgoto err_vidc_context;\n"
            "\t}"
        )
        old2 = (
            "\tif (vidc_driver->num_cores  + 1 > MSM_VIDC_CORES_MAX) {\n"
            "\t\tmutex_unlock(&vidc_driver->lock);\n"
            '\t\td_vpr_e("Maximum cores already exist, core_no = %d\\n",\n'
            "\t\t\tvidc_driver->num_cores);\n"
            "\t\tgoto err_cores_exceeded;\n"
            "\t}"
        )
        new2 = (
            "\tif (vidc_driver->num_cores  + 1 > MSM_VIDC_CORES_MAX) {\n"
            "\t\tmutex_unlock(&vidc_driver->lock);\n"
            '\t\td_vpr_e("Maximum cores already exist, core_no = %d\\n",\n'
            "\t\t\tvidc_driver->num_cores);\n"
            "\t\trc = -EINVAL;\n"
            "\t\tgoto err_cores_exceeded;\n"
            "\t}"
        )
        old3 = (
            "\tcore->vidc_core_workq = create_singlethread_workqueue(\n"
            '\t\t\t"vidc_core_workq");\n'
            "\tif (!core->vidc_core_workq) {\n"
            '\t\td_vpr_e("%s: create core workq failed\\n", __func__);\n'
            "\t\tgoto err_core_workq;\n"
            "\t}"
        )
        new3 = (
            "\tcore->vidc_core_workq = create_singlethread_workqueue(\n"
            '\t\t\t"vidc_core_workq");\n'
            "\tif (!core->vidc_core_workq) {\n"
            '\t\td_vpr_e("%s: create core workq failed\\n", __func__);\n'
            "\t\trc = -ENOMEM;\n"
            "\t\tgoto err_core_workq;\n"
            "\t}"
        )
        assert txt.count(old1) == 1, "Anchor old1 not unique in msm_v4l2_vidc.c"
        assert txt.count(old2) == 1, "Anchor old2 not unique in msm_v4l2_vidc.c"
        assert txt.count(old3) == 1, "Anchor old3 not unique in msm_v4l2_vidc.c"
        txt = txt.replace(old1, new1, 1)
        txt = txt.replace(old2, new2, 1)
        return txt.replace(old3, new3, 1)

    vidc_probe_path = os.path.join(kroot, "techpack/video/msm/vidc/msm_v4l2_vidc.c")
    if os.path.exists(vidc_probe_path):
        patch_file(vidc_probe_path, "msm_v4l2_vidc.c set rc on ctxt/cores/workq failure paths", _vidc_probe_oom_rc)

    def _dai_q6_auxpcm_oom(txt: str) -> str:
        marker = "/* COS17_DAI_Q6_AUXPCM_OOM_RC_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tauxpcm_pdata = kzalloc(sizeof(struct msm_dai_auxpcm_pdata),\n"
            "\t\t\t\tGFP_KERNEL);\n\n"
            "\tif (!auxpcm_pdata) {\n"
            '\t\tdev_err(&pdev->dev, "Failed to allocate memory for platform data\\n");\n'
            "\t\tgoto fail_pdata_nomem;\n"
            "\t}"
        )
        new = (
            "\tauxpcm_pdata = kzalloc(sizeof(struct msm_dai_auxpcm_pdata),\n"
            "\t\t\t\tGFP_KERNEL);\n\n"
            f"\tif (!auxpcm_pdata) {{ {marker}\n"
            '\t\tdev_err(&pdev->dev, "Failed to allocate memory for platform data\\n");\n'
            "\t\trc = -ENOMEM;\n"
            "\t\tgoto fail_pdata_nomem;\n"
            "\t}"
        )
        assert txt.count(old) == 1, "Anchor auxpcm_pdata OOM not unique in msm-dai-q6-v2.c"
        return txt.replace(old, new, 1)

    dai_q6_path = os.path.join(kroot, "techpack/audio/asoc/msm-dai-q6-v2.c")
    if os.path.exists(dai_q6_path):
        patch_file(dai_q6_path, "msm-dai-q6-v2.c return -ENOMEM on auxpcm_pdata OOM", _dai_q6_auxpcm_oom)

    def _dai_q6_hdmi_cond(txt: str) -> str:
        marker = "/* COS17_DAI_Q6_HDMI_COND_FIX */"
        if marker in txt:
            return txt
        old = (
            "static int get_port_id(int dai_id)\n"
            "{\n"
            "\t/* Currently, display devices share a common AFE port */\n"
            "\tif (dai_id != HDMI_RX || dai_id != HDMI_RX_MS)\n"
            "\t\treturn DISPLAY_PORT_RX;\n\n"
            "\treturn dai_id;\n"
            "}"
        )
        new = (
            "static int get_port_id(int dai_id)\n"
            "{\n"
            "\t/* Currently, display devices share a common AFE port */\n"
            f"\tif (dai_id != HDMI_RX && dai_id != HDMI_RX_MS) {marker}\n"
            "\t\treturn DISPLAY_PORT_RX;\n\n"
            "\treturn dai_id;\n"
            "}"
        )
        assert txt.count(old) == 1, "Anchor get_port_id not unique in msm-dai-q6-hdmi-v2.c"
        return txt.replace(old, new, 1)

    dai_q6_hdmi_path = os.path.join(kroot, "techpack/audio/asoc/msm-dai-q6-hdmi-v2.c")
    if os.path.exists(dai_q6_hdmi_path):
        patch_file(dai_q6_hdmi_path, "msm-dai-q6-hdmi-v2.c fix always-true dai_id != HDMI_RX || dai_id != HDMI_RX_MS check", _dai_q6_hdmi_cond)

    def _bolero_pm_leak(txt: str) -> str:
        marker = "/* COS17_BOLERO_PM_LEAK_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (priv->macro_params[VA_MACRO].dev) {\n"
            "\t\tpm_runtime_get_sync(priv->macro_params[VA_MACRO].dev);\n"
            "\t\tif (!bolero_check_core_votes(priv->macro_params[VA_MACRO].dev))\n"
            "\t\t\tgoto ssr_err;\n"
            "\t}"
        )
        new = (
            "\tif (priv->macro_params[VA_MACRO].dev) {\n"
            "\t\tpm_runtime_get_sync(priv->macro_params[VA_MACRO].dev);\n"
            f"\t\tif (!bolero_check_core_votes(priv->macro_params[VA_MACRO].dev)) {{ {marker}\n"
            "\t\t\tret = -EINVAL;\n"
            "\t\t\tgoto err;\n"
            "\t\t}\n"
            "\t}"
        )
        assert txt.count(old) == 2, f"Expected 2 bolero_check_core_votes anchors in bolero-cdc.c, got {txt.count(old)}"
        return txt.replace(old, new)

    bolero_cdc_path = os.path.join(kroot, "techpack/audio/asoc/codecs/bolero/bolero-cdc.c")
    if os.path.exists(bolero_cdc_path):
        patch_file(bolero_cdc_path, "bolero-cdc.c fix pm_runtime refcount leak & rc=0 on core vote failure", _bolero_pm_leak)

    def _midisp_log_vscnprintf(txt: str) -> str:
        marker = "/* COS17_MIDISP_LOG_VSCNPRINTF_FIX */"
        if marker in txt:
            return txt
        old = (
            '\ttext_len = snprintf(text, sizeof(textbuf), "[%5lld.%06lld] ",\n'
            "\t\t\t\t\tts_sec, ts_usec);\n"
            "\ttext_len += vsnprintf(text + text_len, sizeof(textbuf) - text_len,\n"
            "\t\t\t\t\tfmt, args);"
        )
        new = (
            f'\ttext_len = scnprintf(text, sizeof(textbuf), "[%5lld.%06lld] ", {marker}\n'
            "\t\t\t\t\tts_sec, ts_usec);\n"
            "\ttext_len += vscnprintf(text + text_len, sizeof(textbuf) - text_len,\n"
            "\t\t\t\t\tfmt, args);"
        )
        assert txt.count(old) == 1, "Anchor mi_disp_log_printk_func not unique in mi_disp_log.c"
        return txt.replace(old, new, 1)

    midisp_log_vscn_path = os.path.join(kroot, "techpack/display/msm/mi_disp/mi_disp_log.c")
    if os.path.exists(midisp_log_vscn_path):
        patch_file(midisp_log_vscn_path, "mi_disp_log.c use scnprintf/vscnprintf to prevent OOB .bss read", _midisp_log_vscnprintf)

    def _midsi_panel_scnprintf(txt: str) -> str:
        marker = "/* COS17_MIDSI_PANEL_SCNPRINTF_FIX */"
        if marker in txt:
            return txt
        old1 = (
            "\tif (g_dsi_read_cfg.is_read) {\n"
            "\t\tfor (i = 0; i < g_dsi_read_cfg.cmds_rlen; i++) {\n"
            "\t\t\tif (i == g_dsi_read_cfg.cmds_rlen - 1) {\n"
            '\t\t\t\tcount += snprintf(buf + count, size - count, "0x%02X\\n",\n'
            "\t\t\t\t     g_dsi_read_cfg.rbuf[i]);\n"
            "\t\t\t} else {\n"
            '\t\t\t\tcount += snprintf(buf + count, size - count, "0x%02X,",\n'
            "\t\t\t\t     g_dsi_read_cfg.rbuf[i]);\n"
            "\t\t\t}\n"
            "\t\t}\n"
            "\t}"
        )
        new1 = (
            "\tif (g_dsi_read_cfg.is_read) {\n"
            f"\t\tfor (i = 0; i < g_dsi_read_cfg.cmds_rlen; i++) {{ {marker}\n"
            "\t\t\tif (i == g_dsi_read_cfg.cmds_rlen - 1) {\n"
            '\t\t\t\tcount += scnprintf(buf + count, size - count, "0x%02X\\n",\n'
            "\t\t\t\t     g_dsi_read_cfg.rbuf[i]);\n"
            "\t\t\t} else {\n"
            '\t\t\t\tcount += scnprintf(buf + count, size - count, "0x%02X,",\n'
            "\t\t\t\t     g_dsi_read_cfg.rbuf[i]);\n"
            "\t\t\t}\n"
            "\t\t}\n"
            "\t}"
        )
        old2 = (
            '\t\tbuf_count = snprintf(buffer, buf_size, "%02X", cmds->msg.tx_len);\n'
            "\t\ttx_buf = (u8 *)cmds->msg.tx_buf;\n"
            "\t\tfor (j = 0; j < cmds->msg.tx_len ; j++) {\n"
            '\t\t\tbuf_count += snprintf(buffer + buf_count, buf_size - buf_count, " %02X", tx_buf[j]);\n'
            "\t\t}"
        )
        new2 = (
            '\t\tbuf_count = scnprintf(buffer, buf_size, "%02X", cmds->msg.tx_len);\n'
            "\t\ttx_buf = (u8 *)cmds->msg.tx_buf;\n"
            "\t\tfor (j = 0; j < cmds->msg.tx_len ; j++) {\n"
            '\t\t\tbuf_count += scnprintf(buffer + buf_count, buf_size - buf_count, " %02X", tx_buf[j]);\n'
            "\t\t}"
        )
        old3 = (
            '\tcount = snprintf(buf, size, "%s: dsi cmd_set name\\n", "id");\n\n'
            "\tfor (type = DSI_CMD_SET_PRE_ON; type < DSI_CMD_SET_MAX; type++) {\n"
            '\t\tcount += snprintf(buf + count, size - count, "%02d: %s\\n",\n'
            "\t\t\t\t     type, cmd_set_prop_map[type]);\n"
            "\t}"
        )
        new3 = (
            '\tcount = scnprintf(buf, size, "%s: dsi cmd_set name\\n", "id");\n\n'
            "\tfor (type = DSI_CMD_SET_PRE_ON; type < DSI_CMD_SET_MAX; type++) {\n"
            '\t\tcount += scnprintf(buf + count, size - count, "%02d: %s\\n",\n'
            "\t\t\t\t     type, cmd_set_prop_map[type]);\n"
            "\t}"
        )
        old4 = (
            '\tcount = snprintf(buf, size, "%040s: feature vaule\\n", "feature name[feature id]");\n\n'
            "\tmutex_lock(&panel->panel_lock);\n"
            "\tfor (i = DISP_FEATURE_DIMMING; i < DISP_FEATURE_MAX; i++) {\n"
            '\t\tcount += snprintf(buf + count, size - count, "%036s[%02d]: %d\\n",\n'
            "\t\t\t\t     get_disp_feature_id_name(i), i, mi_cfg->feature_val[i]);\n"
            "\t}"
        )
        new4 = (
            '\tcount = scnprintf(buf, size, "%040s: feature vaule\\n", "feature name[feature id]");\n\n'
            "\tmutex_lock(&panel->panel_lock);\n"
            "\tfor (i = DISP_FEATURE_DIMMING; i < DISP_FEATURE_MAX; i++) {\n"
            '\t\tcount += scnprintf(buf + count, size - count, "%036s[%02d]: %d\\n",\n'
            "\t\t\t\t     get_disp_feature_id_name(i), i, mi_cfg->feature_val[i]);\n"
            "\t}"
        )
        assert txt.count(old1) == 1, "Anchor old1 not unique in mi_dsi_panel.c"
        assert txt.count(old2) == 1, "Anchor old2 not unique in mi_dsi_panel.c"
        assert txt.count(old3) == 1, "Anchor old3 not unique in mi_dsi_panel.c"
        assert txt.count(old4) == 1, "Anchor old4 not unique in mi_dsi_panel.c"
        txt = txt.replace(old1, new1, 1)
        txt = txt.replace(old2, new2, 1)
        txt = txt.replace(old3, new3, 1)
        return txt.replace(old4, new4, 1)

    midsi_panel_scn_path = os.path.join(kroot, "techpack/display/msm/mi_disp/mi_dsi_panel.c")
    if os.path.exists(midsi_panel_scn_path):
        patch_file(midsi_panel_scn_path, "mi_dsi_panel.c use scnprintf to prevent negative size wrap", _midsi_panel_scnprintf)

    def _mi_hwconf_scnprintf(txt: str) -> str:
        marker = "/* COS17_MI_HWCONF_SCNPRINTF_FIX */"
        if marker in txt:
            return txt
        anchor = "\tint size = *offset;"
        old_s = "size += snprintf(print_buf + size, PAGE_SIZE - size,"
        assert txt.count(anchor) == 1, "Anchor int size = *offset not unique in mi_hwconf_manager.c"
        assert txt.count(old_s) == 21, f"Expected 21 snprintf anchors in mi_hwconf_manager.c, got {txt.count(old_s)}"
        txt = txt.replace(anchor, f"\tint size = *offset; {marker}", 1)
        return txt.replace(old_s, "size += scnprintf(print_buf + size, PAGE_SIZE - size,")

    mi_hwconf_path = os.path.join(kroot, "techpack/display/msm/mi_disp/mi_hwconf_manager.c")
    if os.path.exists(mi_hwconf_path):
        patch_file(mi_hwconf_path, "mi_hwconf_manager.c use scnprintf in hw_item_print", _mi_hwconf_scnprintf)

    def _socinfo_images_scnprintf(txt: str) -> str:
        marker = "/* COS17_SOCINFO_IMAGES_SCNPRINTF_FIX */"
        if marker in txt:
            return txt
        old = (
            '\t\tpos += snprintf(buf + pos, PAGE_SIZE - pos, "%d:\\n",\n'
            "\t\t\timage);\n"
            "\t\tpos += snprintf(buf + pos, PAGE_SIZE - pos,\n"
            '\t\t\t"\\tCRM:\\t\\t%-.75s\\n", image_address);\n'
            "\t\tpos += snprintf(buf + pos, PAGE_SIZE - pos,\n"
            '\t\t\t"\\tVariant:\\t%-.20s\\n",\n'
            "\t\t\timage_address + SMEM_IMAGE_VERSION_VARIANT_OFFSET);\n"
            "\t\tpos += snprintf(buf + pos, PAGE_SIZE - pos,\n"
            '\t\t\t"\\tVersion:\\t%-.33s\\n",\n'
            "\t\t\timage_address + SMEM_IMAGE_VERSION_OEM_OFFSET);"
        )
        new = (
            f"\t\tif (pos >= PAGE_SIZE - 1) {marker}\n"
            "\t\t\tbreak;\n"
            '\t\tpos += scnprintf(buf + pos, PAGE_SIZE - pos, "%d:\\n",\n'
            "\t\t\timage);\n"
            "\t\tpos += scnprintf(buf + pos, PAGE_SIZE - pos,\n"
            '\t\t\t"\\tCRM:\\t\\t%-.75s\\n", image_address);\n'
            "\t\tpos += scnprintf(buf + pos, PAGE_SIZE - pos,\n"
            '\t\t\t"\\tVariant:\\t%-.20s\\n",\n'
            "\t\t\timage_address + SMEM_IMAGE_VERSION_VARIANT_OFFSET);\n"
            "\t\tpos += scnprintf(buf + pos, PAGE_SIZE - pos,\n"
            '\t\t\t"\\tVersion:\\t%-.33s\\n",\n'
            "\t\t\timage_address + SMEM_IMAGE_VERSION_OEM_OFFSET);"
        )
        assert txt.count(old) == 1, "Anchor msm_get_images not unique in socinfo.c"
        return txt.replace(old, new, 1)

    socinfo_path = os.path.join(kroot, "drivers/soc/qcom/socinfo.c")
    if os.path.exists(socinfo_path):
        patch_file(socinfo_path, "socinfo.c prevent PAGE_SIZE overflow in msm_get_images", _socinfo_images_scnprintf)

    def _cam_eeprom_probe_rc(txt: str) -> str:
        marker = "/* COS17_CAM_EEPROM_PROBE_RC_FIX */"
        if marker in txt:
            return txt
        old1 = (
            "\tif (!i2c_check_functionality(client->adapter, I2C_FUNC_I2C)) {\n"
            '\t\tCAM_ERR(CAM_EEPROM, "i2c_check_functionality failed");\n'
            "\t\tgoto probe_failure;\n"
            "\t}"
        )
        new1 = (
            f"\tif (!i2c_check_functionality(client->adapter, I2C_FUNC_I2C)) {{ {marker}\n"
            '\t\tCAM_ERR(CAM_EEPROM, "i2c_check_functionality failed");\n'
            "\t\trc = -EIO;\n"
            "\t\tgoto probe_failure;\n"
            "\t}"
        )
        old2 = (
            "\tsoc_private = kzalloc(sizeof(*soc_private), GFP_KERNEL);\n"
            "\tif (!soc_private)\n"
            "\t\tgoto ectrl_free;"
        )
        new2 = (
            "\tsoc_private = kzalloc(sizeof(*soc_private), GFP_KERNEL);\n"
            "\tif (!soc_private) {\n"
            "\t\trc = -ENOMEM;\n"
            "\t\tgoto ectrl_free;\n"
            "\t}"
        )
        old3 = (
            "\teb_info = kzalloc(sizeof(*eb_info), GFP_KERNEL);\n"
            "\tif (!eb_info)\n"
            "\t\tgoto spi_free;"
        )
        new3 = (
            "\teb_info = kzalloc(sizeof(*eb_info), GFP_KERNEL);\n"
            "\tif (!eb_info) {\n"
            "\t\trc = -ENOMEM;\n"
            "\t\tgoto spi_free;\n"
            "\t}"
        )
        assert txt.count(old1) == 1, "Anchor old1 not unique in cam_eeprom_dev.c"
        assert txt.count(old2) == 1, "Anchor old2 not unique in cam_eeprom_dev.c"
        assert txt.count(old3) == 1, "Anchor old3 not unique in cam_eeprom_dev.c"
        txt = txt.replace(old1, new1, 1)
        txt = txt.replace(old2, new2, 1)
        return txt.replace(old3, new3, 1)

    cam_eeprom_dev_path = os.path.join(kroot, "techpack/camera/drivers/cam_sensor_module/cam_eeprom/cam_eeprom_dev.c")
    if os.path.exists(cam_eeprom_dev_path):
        patch_file(cam_eeprom_dev_path, "cam_eeprom_dev.c return negative errno on I2C check and OOM failures", _cam_eeprom_probe_rc)

    def _rgmu_ioremap(txt: str) -> str:
        marker = "/* COS17_RGMU_IOREMAP_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tdevice->gmu_core.reg_virt = devm_ioremap(&pdev->dev,\n"
            "\t\t\tres->start,\n"
            "\t\t\tresource_size(res));\n\n"
            "\tif (IS_ERR(device->gmu_core.reg_virt)) {\n"
            '\t\tdev_err(&pdev->dev, "Unable to map the RGMU registers\\n");\n'
            "\t\treturn PTR_ERR(device->gmu_core.reg_virt);\n"
            "\t}"
        )
        new = (
            "\tdevice->gmu_core.reg_virt = devm_ioremap(&pdev->dev,\n"
            "\t\t\tres->start,\n"
            "\t\t\tresource_size(res));\n\n"
            f"\tif (!device->gmu_core.reg_virt) {{ {marker}\n"
            '\t\tdev_err(&pdev->dev, "Unable to map the RGMU registers\\n");\n'
            "\t\treturn -ENOMEM;\n"
            "\t}"
        )
        assert txt.count(old) == 1, "Anchor devm_ioremap not unique in adreno_a6xx_rgmu.c"
        return txt.replace(old, new, 1)

    rgmu_path = os.path.join(kroot, "drivers/gpu/msm/adreno_a6xx_rgmu.c")
    if os.path.exists(rgmu_path):
        patch_file(rgmu_path, "adreno_a6xx_rgmu.c fix devm_ioremap IS_ERR check", _rgmu_ioremap)

    def _ol_tx_hl_scnprintf(txt: str) -> str:
        marker = "/* COS17_OL_TX_HL_SCNPRINTF_FIX */"
        if marker in txt:
            return txt
        old1 = (
            "\tTAILQ_FOREACH(vdev, &pdev->vdev_list, vdev_list_elem) {\n"
            "\t\tbytes_written += snprintf(&comb_log_str[bytes_written],\n"
            '\t\t\t\tfree_size, "%d (%d,%d)(%d,%d)(%d,%d) |",\n'
            "\t\t\t\tvdev->vdev_id, vdev->tx_desc_limit,\n"
            "\t\t\t\tqdf_atomic_read(&vdev->tx_desc_count),\n"
            "\t\t\t\tqdf_atomic_read(&vdev->os_q_paused),\n"
            "\t\t\t\tvdev->prio_q_paused, vdev->queue_stop_th,\n"
            "\t\t\t\tvdev->queue_restart_th);\n"
            "\t\tfree_size -= bytes_written;\n"
            "\t}"
        )
        new1 = (
            f"\tTAILQ_FOREACH(vdev, &pdev->vdev_list, vdev_list_elem) {{ {marker}\n"
            "\t\tbytes_written += scnprintf(&comb_log_str[bytes_written],\n"
            '\t\t\t\tfree_size - bytes_written, "%d (%d,%d)(%d,%d)(%d,%d) |",\n'
            "\t\t\t\tvdev->vdev_id, vdev->tx_desc_limit,\n"
            "\t\t\t\tqdf_atomic_read(&vdev->tx_desc_count),\n"
            "\t\t\t\tqdf_atomic_read(&vdev->os_q_paused),\n"
            "\t\t\t\tvdev->prio_q_paused, vdev->queue_stop_th,\n"
            "\t\t\t\tvdev->queue_restart_th);\n"
            "\t}"
        )
        old2 = (
            "\tbytes_written = snprintf(&comb_log_str[bytes_written], free_size,\n"
            '\t\t\t\t "%d ",\n'
            "\t\t\t\t qdf_atomic_read(&pdev->target_tx_credit));\n"
            "\tfor (i = 0; i < OL_TX_MAX_TXQ_GROUPS; i++) {\n"
            "\t\tbytes_written += snprintf(&comb_log_str[bytes_written],\n"
            '\t\t\t\t\t  free_size, "|%d, (0x%x, %d)", i,\n'
            "\t\t\t\t\t  OL_TXQ_GROUP_VDEV_ID_MASK_GET(\n"
            "\t\t\t\t\t  pdev->txq_grps[i].membership),\n"
            "\t\t\t\t\t  qdf_atomic_read(\n"
            "\t\t\t\t\t  &pdev->txq_grps[i].credit));\n"
            "\t       free_size -= bytes_written;\n"
            "\t}"
        )
        new2 = (
            "\tbytes_written = scnprintf(&comb_log_str[bytes_written], free_size,\n"
            '\t\t\t\t "%d ",\n'
            "\t\t\t\t qdf_atomic_read(&pdev->target_tx_credit));\n"
            "\tfor (i = 0; i < OL_TX_MAX_TXQ_GROUPS; i++) {\n"
            "\t\tbytes_written += scnprintf(&comb_log_str[bytes_written],\n"
            '\t\t\t\t\t  free_size - bytes_written, "|%d, (0x%x, %d)", i,\n'
            "\t\t\t\t\t  OL_TXQ_GROUP_VDEV_ID_MASK_GET(\n"
            "\t\t\t\t\t  pdev->txq_grps[i].membership),\n"
            "\t\t\t\t\t  qdf_atomic_read(\n"
            "\t\t\t\t\t  &pdev->txq_grps[i].credit));\n"
            "\t}"
        )
        assert txt.count(old1) == 1, "Anchor old1 not unique in ol_tx_hl.c"
        assert txt.count(old2) == 1, "Anchor old2 not unique in ol_tx_hl.c"
        txt = txt.replace(old1, new1, 1)
        return txt.replace(old2, new2, 1)

    ol_tx_hl_path = os.path.join(kroot, "drivers/staging/qcacld-3.0/core/dp/txrx/ol_tx_hl.c")
    if os.path.exists(ol_tx_hl_path):
        patch_file(ol_tx_hl_path, "ol_tx_hl.c fix free_size underflow via scnprintf", _ol_tx_hl_scnprintf)

    def _sme_api_j_overflow(txt: str) -> str:
        marker = "/* COS17_SME_API_J_OVERFLOW_FIX */"
        if marker in txt:
            return txt
        pairs = [
            (
                "\tuint8_t oldChannelList[CFG_VALID_CHANNEL_LIST_LEN * 5] = { 0 };\n"
                "\tuint8_t newChannelList[CFG_VALID_CHANNEL_LIST_LEN * 5] = { 0 };\n"
                "\tuint8_t i = 0, j = 0;\n"
                "\tenum band_info band = -1;",
                "\tuint8_t oldChannelList[CFG_VALID_CHANNEL_LIST_LEN * 5] = { 0 };\n"
                "\tuint8_t newChannelList[CFG_VALID_CHANNEL_LIST_LEN * 5] = { 0 };\n"
                f"\tuint8_t i = 0;\n\tsize_t j = 0; {marker}\n"
                "\tenum band_info band = -1;",
            ),
            (
                "\tif (curchnl_list_info->freq_list) {\n"
                "\t\tfor (i = 0; i < curchnl_list_info->numOfChannels; i++) {\n"
                "\t\t\tj += snprintf(oldChannelList + j,\n"
                '\t\t\t\tsizeof(oldChannelList) - j, "%d",\n'
                "\t\t\t\tcurchnl_list_info->freq_list[i]);\n"
                "\t\t}\n"
                "\t}",
                "\tif (curchnl_list_info->freq_list) {\n"
                "\t\tfor (i = 0; i < curchnl_list_info->numOfChannels; i++) {\n"
                "\t\t\tj += scnprintf(oldChannelList + j,\n"
                '\t\t\t\tsizeof(oldChannelList) - j, "%d",\n'
                "\t\t\t\tcurchnl_list_info->freq_list[i]);\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\t\tif (curchnl_list_info->freq_list) {\n"
                "\t\t\tj = 0;\n"
                "\t\t\tfor (i = 0; i < curchnl_list_info->numOfChannels; i++) {\n"
                "\t\t\t\tj += snprintf(newChannelList + j,\n"
                '\t\t\t\t\tsizeof(newChannelList) - j, "%d",\n'
                "\t\t\t\t\tcurchnl_list_info->freq_list[i]);\n"
                "\t\t\t}\n"
                "\t\t}",
                "\t\tif (curchnl_list_info->freq_list) {\n"
                "\t\t\tj = 0;\n"
                "\t\t\tfor (i = 0; i < curchnl_list_info->numOfChannels; i++) {\n"
                "\t\t\t\tj += scnprintf(newChannelList + j,\n"
                '\t\t\t\t\tsizeof(newChannelList) - j, "%d",\n'
                "\t\t\t\t\tcurchnl_list_info->freq_list[i]);\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "void sme_dump_freq_list(tCsrChannelInfo *chan_info)\n"
                "{\n"
                "\tuint8_t *channel_list;\n"
                "\tuint8_t i = 0, j = 0;\n"
                "\tuint32_t buflen = CFG_VALID_CHANNEL_LIST_LEN * 4;\n\n"
                "\tchannel_list = qdf_mem_malloc(buflen);\n"
                "\tif (!channel_list)\n"
                "\t\treturn;\n\n"
                "\tif (chan_info->freq_list) {\n"
                "\t\tfor (i = 0; i < chan_info->numOfChannels; i++) {\n"
                "\t\t\tif (j < buflen)\n"
                "\t\t\t\tj += snprintf(channel_list + j, buflen - j,\n"
                '\t\t\t\t\t      "%d ", chan_info->freq_list[i]);\n'
                "\t\t\telse\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}",
                "void sme_dump_freq_list(tCsrChannelInfo *chan_info)\n"
                "{\n"
                "\tuint8_t *channel_list;\n"
                "\tuint8_t i = 0;\n\tsize_t j = 0;\n"
                "\tuint32_t buflen = CFG_VALID_CHANNEL_LIST_LEN * 4;\n\n"
                "\tchannel_list = qdf_mem_malloc(buflen);\n"
                "\tif (!channel_list)\n"
                "\t\treturn;\n\n"
                "\tif (chan_info->freq_list) {\n"
                "\t\tfor (i = 0; i < chan_info->numOfChannels; i++) {\n"
                "\t\t\tif (j < buflen)\n"
                "\t\t\t\tj += scnprintf(channel_list + j, buflen - j,\n"
                '\t\t\t\t\t      "%d ", chan_info->freq_list[i]);\n'
                "\t\t\telse\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tuint8_t oldChannelList[CFG_VALID_CHANNEL_LIST_LEN * 5] = { 0 };\n"
                "\tuint8_t newChannelList[CFG_VALID_CHANNEL_LIST_LEN * 5] = { 0 };\n"
                "\tuint8_t i = 0, j = 0;\n"
                "\ttCsrChannelInfo *chan_info;",
                "\tuint8_t oldChannelList[CFG_VALID_CHANNEL_LIST_LEN * 5] = { 0 };\n"
                "\tuint8_t newChannelList[CFG_VALID_CHANNEL_LIST_LEN * 5] = { 0 };\n"
                "\tuint8_t i = 0;\n\tsize_t j = 0;\n"
                "\ttCsrChannelInfo *chan_info;",
            ),
            (
                "\t\tfor (i = 0; i < chan_info->numOfChannels; i++) {\n"
                "\t\t\tif (j < sizeof(oldChannelList))\n"
                "\t\t\t\tj += snprintf(oldChannelList + j,\n"
                "\t\t\t\t\tsizeof(oldChannelList) -\n"
                '\t\t\t\t\tj, " %d",\n'
                "\t\t\t\t\tchan_info->freq_list[i]);\n"
                "\t\t\telse\n"
                "\t\t\t\tbreak;\n"
                "\t\t}",
                "\t\tfor (i = 0; i < chan_info->numOfChannels; i++) {\n"
                "\t\t\tif (j < sizeof(oldChannelList))\n"
                "\t\t\t\tj += scnprintf(oldChannelList + j,\n"
                "\t\t\t\t\tsizeof(oldChannelList) -\n"
                '\t\t\t\t\tj, " %d",\n'
                "\t\t\t\t\tchan_info->freq_list[i]);\n"
                "\t\t\telse\n"
                "\t\t\t\tbreak;\n"
                "\t\t}",
            ),
            (
                "\t\tfor (i = 0; i < chan_info->numOfChannels; i++) {\n"
                "\t\t\tif (j < sizeof(newChannelList))\n"
                "\t\t\t\tj += snprintf(newChannelList + j,\n"
                "\t\t\t\t\tsizeof(newChannelList) -\n"
                '\t\t\t\t\tj, " %d", chan_info->freq_list[i]);\n'
                "\t\t\telse\n"
                "\t\t\t\tbreak;\n"
                "\t\t}",
                "\t\tfor (i = 0; i < chan_info->numOfChannels; i++) {\n"
                "\t\t\tif (j < sizeof(newChannelList))\n"
                "\t\t\t\tj += scnprintf(newChannelList + j,\n"
                "\t\t\t\t\tsizeof(newChannelList) -\n"
                '\t\t\t\t\tj, " %d", chan_info->freq_list[i]);\n'
                "\t\t\telse\n"
                "\t\t\t\tbreak;\n"
                "\t\t}",
            ),
        ]
        for idx, (old, new) in enumerate(pairs, 1):
            assert txt.count(old) == 1, f"Anchor sme_api pair {idx} not unique (count={txt.count(old)})"
            txt = txt.replace(old, new, 1)
        return txt

    sme_api_path = os.path.join(kroot, "drivers/staging/qcacld-3.0/core/sme/src/common/sme_api.c")
    if os.path.exists(sme_api_path):
        patch_file(sme_api_path, "sme_api.c fix uint8_t j wrap & snprintf overflow via size_t + scnprintf", _sme_api_j_overflow)

    def _cam_icp_bounds(txt: str) -> str:
        marker = "/* COS17_CAM_ICP_BOUNDS_FIX */"
        if marker in txt:
            return txt
        old1 = (
            "\tio_size = size / sizeof(uint32_t);\n"
            "\tptr = (uint32_t *)vaddr_ptr;\n"
            "\tfor (i = 0; i < io_size; i++) {\n"
            "\t\tused += snprintf(buf + used,\n"
            '\t\t\tsizeof(buf) - used, "0X%08X-", ptr[i]);'
        )
        new1 = (
            f"\tif (size > len) {marker}\n"
            "\t\tsize = (uint32_t)len;\n"
            "\tio_size = size / sizeof(uint32_t);\n"
            "\tptr = (uint32_t *)vaddr_ptr;\n"
            "\tfor (i = 0; i < io_size; i++) {\n"
            "\t\tused += scnprintf(buf + used,\n"
            '\t\t\tsizeof(buf) - used, "0X%08X-", ptr[i]);'
        )
        old2 = "\t\t\tif (path_index >= CAM_ICP_MAX_PER_PATH_VOTES) {"
        new2 = "\t\t\tif (path_index < 0 || path_index >= CAM_ICP_MAX_PER_PATH_VOTES) {"
        old3 = (
            "\tif (ctx_id >= CAM_ICP_CTX_MAX) {\n"
            '\t\tCAM_ERR(CAM_ICP, "ctx_id is wrong: %d", ctx_id);\n'
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        new3 = (
            "\tif (ctx_id < 0 || ctx_id >= CAM_ICP_CTX_MAX) {\n"
            '\t\tCAM_ERR(CAM_ICP, "ctx_id is wrong: %d", ctx_id);\n'
            "\t\treturn -EINVAL;\n"
            "\t}"
        )
        assert txt.count(old1) == 1, "Anchor old1 not unique in cam_icp_hw_mgr.c"
        assert txt.count(old2) == 1, "Anchor old2 not unique in cam_icp_hw_mgr.c"
        assert txt.count(old3) == 1, "Anchor old3 not unique in cam_icp_hw_mgr.c"
        txt = txt.replace(old1, new1, 1)
        txt = txt.replace(old2, new2, 1)
        return txt.replace(old3, new3, 1)

    cam_icp_bounds_path = os.path.join(kroot, "techpack/camera/drivers/cam_icp/icp_hw/icp_hw_mgr/cam_icp_hw_mgr.c")
    if os.path.exists(cam_icp_bounds_path):
        patch_file(cam_icp_bounds_path, "cam_icp_hw_mgr.c clamp dump size & guard negative path_index/ctx_id", _cam_icp_bounds)

    def _cam_req_mgr_pd_bounds(txt: str) -> str:
        marker = "/* COS17_CAM_REQ_MGR_PD_BOUNDS_FIX */"
        if marker in txt:
            return txt
        old = "if (pd >= CAM_PIPELINE_DELAY_MAX) {"
        new = f"if (pd < 0 || pd >= CAM_PIPELINE_DELAY_MAX) {{ {marker}"
        assert txt.count(old) == 4, f"Expected 4 pd bounds anchors in cam_req_mgr_core.c, got {txt.count(old)}"
        return txt.replace(old, new)

    cam_req_mgr_path = os.path.join(kroot, "techpack/camera/drivers/cam_req_mgr/cam_req_mgr_core.c")
    if os.path.exists(cam_req_mgr_path):
        patch_file(cam_req_mgr_path, "cam_req_mgr_core.c guard negative signed pd before array index", _cam_req_mgr_pd_bounds)

    def _icnss_ce_id_bounds(s: str) -> str:
        if "COS17_ICNSS_CE_ID_BOUNDS_FIX" in s:
            return s
        old = (
            "int icnss_get_irq(struct device *dev, int ce_id)\n"
            "{\n"
            "\tint irq;\n"
            "\n"
            "\tif (!penv || !penv->pdev || !dev)\n"
            "\t\treturn -ENODEV;\n"
            "\n"
            "\tif (ce_id >= ICNSS_MAX_IRQ_REGISTRATIONS)\n"
            "\t\treturn -EINVAL;"
        )
        new = (
            "int icnss_get_irq(struct device *dev, int ce_id)\n"
            "{\n"
            "\tint irq;\n"
            "\n"
            "\tif (!penv || !penv->pdev || !dev)\n"
            "\t\treturn -ENODEV;\n"
            "\n"
            "\tif (ce_id < 0 || ce_id >= ICNSS_MAX_IRQ_REGISTRATIONS) /* COS17_ICNSS_CE_ID_BOUNDS_FIX */\n"
            "\t\treturn -EINVAL;"
        )
        assert s.count(old) == 1, f"icnss_get_irq anchor count={s.count(old)}"
        return s.replace(old, new, 1)

    icnss_main_path = os.path.join(kroot, "drivers/soc/qcom/icnss2/main.c")
    if os.path.exists(icnss_main_path):
        patch_file(icnss_main_path, "icnss2/main.c guard negative signed ce_id in icnss_get_irq", _icnss_ce_id_bounds)

    def _sde_rsc_index_bounds(s: str) -> str:
        if "COS17_SDE_RSC_INDEX_BOUNDS_FIX" in s:
            return s
        old = (
            "\tif (rsc_index >= MAX_RSC_COUNT) {\n"
            '\t\tpr_err("invalid rsc index:%d\\n", rsc_index);'
        )
        new = (
            "\tif (rsc_index < 0 || rsc_index >= MAX_RSC_COUNT) { /* COS17_SDE_RSC_INDEX_BOUNDS_FIX */\n"
            '\t\tpr_err("invalid rsc index:%d\\n", rsc_index);'
        )
        assert s.count(old) == 3, f"sde_rsc signed rsc_index anchor count={s.count(old)}"
        return s.replace(old, new)

    sde_rsc_path = os.path.join(kroot, "techpack/display/msm/sde_rsc.c")
    if os.path.exists(sde_rsc_path):
        patch_file(sde_rsc_path, "sde_rsc.c guard negative signed rsc_index before array index", _sde_rsc_index_bounds)

    def _pcm_routing_fe_bounds(s: str) -> str:
        if "COS17_PCM_ROUTING_FE_BOUNDS_FIX" in s:
            return s
        old = (
            "\tif (fe_id >= MSM_FRONTEND_DAI_MAX) {\n"
            '\t\tpr_err("%s: invalid FE %d\\n", __func__, fe_id);\n'
            "\t\treturn 0;\n"
            "\t}"
        )
        new = (
            "\tif (fe_id < 0 || fe_id >= MSM_FRONTEND_DAI_MAX) { /* COS17_PCM_ROUTING_FE_BOUNDS_FIX */\n"
            '\t\tpr_err("%s: invalid FE %d\\n", __func__, fe_id);\n'
            "\t\treturn 0;\n"
            "\t}"
        )
        assert s.count(old) == 2, f"msm-pcm-routing-v2 signed fe_id anchor count={s.count(old)}"
        return s.replace(old, new)

    pcm_routing_path = os.path.join(kroot, "techpack/audio/asoc/msm-pcm-routing-v2.c")
    if os.path.exists(pcm_routing_path):
        patch_file(pcm_routing_path, "msm-pcm-routing-v2.c guard negative signed fe_id before array index", _pcm_routing_fe_bounds)

    def _spcom_safety(txt: str) -> str:
        marker = "/* COS17_SPCOM_SAFETY_FIX */"
        if marker in txt:
            return txt
        pairs = [
            (
                "\tcdev = kzalloc(sizeof(*cdev), GFP_KERNEL);\n"
                "\tif (!cdev) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto exit_unregister_drv;\n"
                "\t}",
                f"\tcdev = cdev_alloc(); {marker}\n"
                "\tif (!cdev) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto exit_unregister_drv;\n"
                "\t}",
            ),
            (
                "\tcdev_init(cdev, &fops);\n"
                "\tcdev->owner = THIS_MODULE;",
                "\tcdev->ops = &fops;\n"
                "\tcdev->owner = THIS_MODULE;",
            ),
            (
                "exit_free_cdev:\n"
                "\tkfree(cdev);",
                "exit_free_cdev:\n"
                "\tkobject_put(&cdev->kobj);",
            ),
            (
                "\tmutex_lock(&ch->lock);\n"
                "\tdevice_destroy(spcom_dev->driver_class, ch->devt);\n"
                "\tkfree(ch->cdev);\n"
                "\tmutex_unlock(&ch->lock);",
                "\tmutex_lock(&ch->lock);\n"
                "\tdevice_destroy(spcom_dev->driver_class, ch->devt);\n"
                "\tif (ch->cdev) {\n"
                "\t\tcdev_del(ch->cdev);\n"
                "\t\tch->cdev = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&ch->lock);",
            ),
            (
                "\t\tif (ch->rpmsg_abort) {\n"
                "\t\t\tif (ch->rpmsg_rx_buf) {\n"
                '\t\t\t\tspcom_pr_dbg("ch [%s] rx aborted free %zd bytes\\n",\n'
                "\t\t\t\t\tch->name, ch->actual_rx_size);\n"
                "\t\t\t\tkfree(ch->rpmsg_rx_buf);\n"
                "\t\t\t\tch->actual_rx_size = 0;\n"
                "\t\t\t}\n"
                "\t\t\tgoto rx_aborted;\n"
                "\t\t}",
                "\t\tif (ch->rpmsg_abort) {\n"
                "\t\t\tif (ch->rpmsg_rx_buf) {\n"
                '\t\t\t\tspcom_pr_dbg("ch [%s] rx aborted free %zd bytes\\n",\n'
                "\t\t\t\t\tch->name, ch->actual_rx_size);\n"
                "\t\t\t\tkfree(ch->rpmsg_rx_buf);\n"
                "\t\t\t\tch->rpmsg_rx_buf = NULL;\n"
                "\t\t\t\tch->actual_rx_size = 0;\n"
                "\t\t\t}\n"
                "\t\t\tgoto rx_aborted;\n"
                "\t\t}",
            ),
            (
                "\tif (!ch) {\n"
                '\t\tspcom_pr_err("%s: invalid ch\\n", ch->name);\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (!ch) {\n"
                '\t\tspcom_pr_err("invalid ch\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
        ]
        for idx, (old, new) in enumerate(pairs, 1):
            assert txt.count(old) == 1, f"spcom.c anchor pair {idx} count={txt.count(old)}"
            txt = txt.replace(old, new, 1)
        return txt

    spcom_path = os.path.join(kroot, "drivers/soc/qcom/spcom.c")
    if os.path.exists(spcom_path):
        patch_file(spcom_path, "spcom.c fix cdev UAF, rpmsg_rx_buf double-free, and NULL deref", _spcom_safety)

    def _aw8622x_sysfs_scnprintf(txt: str) -> str:
        marker = "/* COS17_AW8622X_SYSFS_SCNPRINTF_FIX */"
        if marker in txt:
            return txt
        pairs = [
            (
                "\tfor (i = 0; i < AW8622X_REG_MAX; i++) {\n"
                "\t\tif (!(aw8622x_reg_access[i] & REG_RD_ACCESS))\n"
                "\t\t\tcontinue;\n"
                "\t\taw8622x_i2c_read(aw8622x, i, &reg_val);\n"
                "\t\tlen += snprintf(buf + len, PAGE_SIZE - len,\n"
                '\t\t\t\t"reg:0x%02X=0x%02X\\n", i, reg_val);\n'
                "\t}",
                f"\tfor (i = 0; i < AW8622X_REG_MAX; i++) {{ {marker}\n"
                "\t\tif (!(aw8622x_reg_access[i] & REG_RD_ACCESS))\n"
                "\t\t\tcontinue;\n"
                "\t\tif (len >= PAGE_SIZE - 1)\n"
                "\t\t\tbreak;\n"
                "\t\taw8622x_i2c_read(aw8622x, i, &reg_val);\n"
                "\t\tlen += scnprintf(buf + len, PAGE_SIZE - len,\n"
                '\t\t\t\t"reg:0x%02X=0x%02X\\n", i, reg_val);\n'
                "\t}",
            ),
            (
                "\tlen += snprintf(buf + len, PAGE_SIZE - len,\n"
                '\t\t\t"haptic_ram len = %d\\n", aw8622x->ram.len);\n'
                "\tfor (i = 0; i < aw8622x->ram.len; i++) {\n"
                "\t\taw8622x_i2c_read(aw8622x, AW8622X_REG_RAMDATA, &reg_val);\n"
                "\t\tif (i % 5 == 0)\n"
                "\t\t\tlen += snprintf(buf + len,\n"
                '\t\t\t\tPAGE_SIZE - len, "0x%02X\\n", reg_val);\n'
                "\t\telse\n"
                "\t\t\tlen += snprintf(buf + len,\n"
                '\t\t\t\tPAGE_SIZE - len, "0x%02X,", reg_val);\n'
                "\t}\n"
                '\tlen += snprintf(buf + len, PAGE_SIZE - len, "\\n");',
                "\tlen += scnprintf(buf + len, PAGE_SIZE - len,\n"
                '\t\t\t"haptic_ram len = %d\\n", aw8622x->ram.len);\n'
                "\tfor (i = 0; i < aw8622x->ram.len; i++) {\n"
                "\t\tif (len >= PAGE_SIZE - 1)\n"
                "\t\t\tbreak;\n"
                "\t\taw8622x_i2c_read(aw8622x, AW8622X_REG_RAMDATA, &reg_val);\n"
                "\t\tif (i % 5 == 0)\n"
                "\t\t\tlen += scnprintf(buf + len,\n"
                '\t\t\t\tPAGE_SIZE - len, "0x%02X\\n", reg_val);\n'
                "\t\telse\n"
                "\t\t\tlen += scnprintf(buf + len,\n"
                '\t\t\t\tPAGE_SIZE - len, "0x%02X,", reg_val);\n'
                "\t}\n"
                '\tlen += scnprintf(buf + len, PAGE_SIZE - len, "\\n");',
            ),
        ]
        for idx, (old, new) in enumerate(pairs, 1):
            assert txt.count(old) == 1, f"aw8622x.c anchor pair {idx} count={txt.count(old)}"
            txt = txt.replace(old, new, 1)
        return txt

    aw8622x_sysfs_path = os.path.join(kroot, "drivers/input/misc/aw8622x_haptic/aw8622x.c")
    if os.path.exists(aw8622x_sysfs_path):
        patch_file(aw8622x_sysfs_path, "aw8622x.c prevent sysfs PAGE_SIZE overflow via scnprintf", _aw8622x_sysfs_scnprintf)

    def _aw8624_sysfs_scnprintf(txt: str) -> str:
        marker = "/* COS17_AW8624_SYSFS_SCNPRINTF_FIX */"
        if marker in txt:
            return txt
        pairs = [
            (
                "\tfor (i = 0; i < AW8624_REG_MAX; i++) {\n"
                "\t\tif (!(aw8624_reg_access[i] & REG_RD_ACCESS))\n"
                "\t\t\tcontinue;\n"
                "\t\taw8624_i2c_read(aw8624, i, &reg_val);\n"
                "\t\tlen +=\n"
                '\t\t    snprintf(buf + len, PAGE_SIZE - len, "reg:0x%02x=0x%02x \\n",\n'
                "\t\t\t     i, reg_val);\n"
                "\t}",
                f"\tfor (i = 0; i < AW8624_REG_MAX; i++) {{ {marker}\n"
                "\t\tif (!(aw8624_reg_access[i] & REG_RD_ACCESS))\n"
                "\t\t\tcontinue;\n"
                "\t\tif (len >= PAGE_SIZE - 1)\n"
                "\t\t\tbreak;\n"
                "\t\taw8624_i2c_read(aw8624, i, &reg_val);\n"
                "\t\tlen +=\n"
                '\t\t    scnprintf(buf + len, PAGE_SIZE - len, "reg:0x%02x=0x%02x \\n",\n'
                "\t\t\t      i, reg_val);\n"
                "\t}",
            ),
            (
                '\tlen += snprintf(buf + len, PAGE_SIZE - len, "aw8624_haptic_ram:\\n");\n'
                "\tfor (i = 0; i < aw8624->ram.len; i++) {\n"
                "\t\taw8624_i2c_read(aw8624, AW8624_REG_RAMDATA, &reg_val);\n"
                '\t\tlen += snprintf(buf + len, PAGE_SIZE - len, "0x%02x,", reg_val);\n'
                "\t}\n"
                '\tlen += snprintf(buf + len, PAGE_SIZE - len, "\\n");',
                '\tlen += scnprintf(buf + len, PAGE_SIZE - len, "aw8624_haptic_ram:\\n");\n'
                "\tfor (i = 0; i < aw8624->ram.len; i++) {\n"
                "\t\tif (len >= PAGE_SIZE - 1)\n"
                "\t\t\tbreak;\n"
                "\t\taw8624_i2c_read(aw8624, AW8624_REG_RAMDATA, &reg_val);\n"
                '\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, "0x%02x,", reg_val);\n'
                "\t}\n"
                '\tlen += scnprintf(buf + len, PAGE_SIZE - len, "\\n");',
            ),
        ]
        for idx, (old, new) in enumerate(pairs, 1):
            assert txt.count(old) == 1, f"aw8624.c anchor pair {idx} count={txt.count(old)}"
            txt = txt.replace(old, new, 1)
        return txt

    aw8624_sysfs_path = os.path.join(kroot, "drivers/input/misc/aw8622x_haptic/aw8624.c")
    if os.path.exists(aw8624_sysfs_path):
        patch_file(aw8624_sysfs_path, "aw8624.c prevent sysfs PAGE_SIZE overflow via scnprintf", _aw8624_sysfs_scnprintf)

    def _dp_stats_stack_scnprintf(txt: str) -> str:
        marker = "/* COS17_DP_STATS_SCNPRINTF_FIX */"
        if marker in txt:
            return txt
        pairs = [
            (
                "\tchar rxdma_err_cnt[DP_MAX_STRING_LEN];\n"
                "\tuint32_t tag_len = (HTT_STATS_TLV_LENGTH_GET(*tag_buf) >> 2);\n\n"
                "\ttag_len = qdf_min(tag_len, (uint32_t)HTT_RX_RXDMA_MAX_ERR_CODE);\n\n"
                '\tDP_PRINT_STATS("HTT_RX_SOC_FW_REFILL_RING_NUM_RXDMA_ERR_TLV_V");\n\n'
                "\tfor (i = 0; i <  tag_len; i++) {\n"
                "\t\tindex += snprintf(&rxdma_err_cnt[index],\n"
                "\t\t\t\tDP_MAX_STRING_LEN - index,\n"
                '\t\t\t\t" %u:%u,", i,\n'
                "\t\t\t\tdp_stats_buf->rxdma_err[i]);\n"
                "\t}",
                f"\tchar rxdma_err_cnt[DP_MAX_STRING_LEN] = {{0}}; {marker}\n"
                "\tuint32_t tag_len = (HTT_STATS_TLV_LENGTH_GET(*tag_buf) >> 2);\n\n"
                "\ttag_len = qdf_min(tag_len, (uint32_t)HTT_RX_RXDMA_MAX_ERR_CODE);\n\n"
                '\tDP_PRINT_STATS("HTT_RX_SOC_FW_REFILL_RING_NUM_RXDMA_ERR_TLV_V");\n\n'
                "\tfor (i = 0; i <  tag_len; i++) {\n"
                "\t\tif (index >= DP_MAX_STRING_LEN - 1)\n"
                "\t\t\tbreak;\n"
                "\t\tindex += scnprintf(&rxdma_err_cnt[index],\n"
                "\t\t\t\tDP_MAX_STRING_LEN - index,\n"
                '\t\t\t\t" %u:%u,", i,\n'
                "\t\t\t\tdp_stats_buf->rxdma_err[i]);\n"
                "\t}",
            ),
            (
                "\tchar reo_err_cnt[DP_MAX_STRING_LEN];\n"
                "\tuint32_t tag_len = (HTT_STATS_TLV_LENGTH_GET(*tag_buf) >> 2);\n\n"
                "\ttag_len = qdf_min(tag_len, (uint32_t)HTT_RX_REO_MAX_ERR_CODE);\n\n"
                '\tDP_PRINT_STATS("HTT_RX_SOC_FW_REFILL_RING_NUM_REO_ERR_TLV_V");\n\n'
                "\tfor (i = 0; i <  tag_len; i++) {\n"
                "\t\tindex += snprintf(&reo_err_cnt[index],\n"
                "\t\t\t\tDP_MAX_STRING_LEN - index,\n"
                '\t\t\t\t" %u:%u,", i,\n'
                "\t\t\t\tdp_stats_buf->reo_err[i]);\n"
                "\t}",
                "\tchar reo_err_cnt[DP_MAX_STRING_LEN] = {0};\n"
                "\tuint32_t tag_len = (HTT_STATS_TLV_LENGTH_GET(*tag_buf) >> 2);\n\n"
                "\ttag_len = qdf_min(tag_len, (uint32_t)HTT_RX_REO_MAX_ERR_CODE);\n\n"
                '\tDP_PRINT_STATS("HTT_RX_SOC_FW_REFILL_RING_NUM_REO_ERR_TLV_V");\n\n'
                "\tfor (i = 0; i <  tag_len; i++) {\n"
                "\t\tif (index >= DP_MAX_STRING_LEN - 1)\n"
                "\t\t\tbreak;\n"
                "\t\tindex += scnprintf(&reo_err_cnt[index],\n"
                "\t\t\t\tDP_MAX_STRING_LEN - index,\n"
                '\t\t\t\t" %u:%u,", i,\n'
                "\t\t\t\tdp_stats_buf->reo_err[i]);\n"
                "\t}",
            ),
            (
                "\tchar phy_errs[DP_MAX_STRING_LEN];\n\n"
                '\tDP_PRINT_STATS("HTT_RX_PDEV_FW_STATS_PHY_ERR_TLV");\n\n'
                '\tDP_PRINT_STATS("mac_id_word: %u",\n'
                "\t\t       dp_stats_buf->mac_id__word);\n"
                '\tDP_PRINT_STATS("total_phy_err_cnt: %u",\n'
                "\t\t       dp_stats_buf->total_phy_err_cnt);\n\n"
                "\tfor (i = 0; i < HTT_STATS_PHY_ERR_MAX; i++) {\n"
                "\t\tindex += snprintf(&phy_errs[index],\n"
                "\t\t\t\tDP_MAX_STRING_LEN - index,\n"
                '\t\t\t\t" %u:%u,", i, dp_stats_buf->phy_err[i]);\n'
                "\t}",
                "\tchar phy_errs[DP_MAX_STRING_LEN] = {0};\n\n"
                '\tDP_PRINT_STATS("HTT_RX_PDEV_FW_STATS_PHY_ERR_TLV");\n\n'
                '\tDP_PRINT_STATS("mac_id_word: %u",\n'
                "\t\t       dp_stats_buf->mac_id__word);\n"
                '\tDP_PRINT_STATS("total_phy_err_cnt: %u",\n'
                "\t\t       dp_stats_buf->total_phy_err_cnt);\n\n"
                "\tfor (i = 0; i < HTT_STATS_PHY_ERR_MAX; i++) {\n"
                "\t\tif (index >= DP_MAX_STRING_LEN - 1)\n"
                "\t\t\tbreak;\n"
                "\t\tindex += scnprintf(&phy_errs[index],\n"
                "\t\t\t\tDP_MAX_STRING_LEN - index,\n"
                '\t\t\t\t" %u:%u,", i, dp_stats_buf->phy_err[i]);\n'
                "\t}",
            ),
        ]
        for idx, (old, new) in enumerate(pairs, 1):
            assert txt.count(old) == 1, f"dp_stats.c anchor pair {idx} count={txt.count(old)}"
            txt = txt.replace(old, new, 1)
        return txt

    dp_stats_path = os.path.join(kroot, "drivers/staging/qca-wifi-host-cmn/dp/wifi3.0/dp_stats.c")
    if os.path.exists(dp_stats_path):
        patch_file(dp_stats_path, "dp_stats.c fix stack buffer overflow & uninit read via scnprintf", _dp_stats_stack_scnprintf)

    def _adsp_loader_null(txt: str) -> str:
        marker = "/* COS17_ADSP_LOADER_NULL_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (!pdev) {\n"
            '\t\tdev_err(&pdev->dev, "%s: Platform device null\\n", __func__);\n'
            "\t\tgoto fail;\n"
            "\t}"
        )
        new = (
            f"\tif (!pdev) {{ {marker}\n"
            '\t\tpr_err("%s: Platform device null\\n", __func__);\n'
            "\t\tgoto fail;\n"
            "\t}"
        )
        assert txt.count(old) == 1, f"adsp-loader.c anchor count={txt.count(old)}"
        return txt.replace(old, new, 1)

    adsp_loader_path = os.path.join(kroot, "techpack/audio/dsp/adsp-loader.c")
    if os.path.exists(adsp_loader_path):
        patch_file(adsp_loader_path, "adsp-loader.c fix NULL pdev->dev dereference in error path", _adsp_loader_null)

    def _epss_l3_ioremap(txt: str) -> str:
        marker = "/* COS17_EPSS_L3_IOREMAP_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tqp->base = devm_ioremap(&pdev->dev, res->start, resource_size(res));\n"
            "\tif (IS_ERR(qp->base))\n"
            "\t\treturn PTR_ERR(qp->base);"
        )
        new = (
            "\tqp->base = devm_ioremap(&pdev->dev, res->start, resource_size(res));\n"
            f"\tif (!qp->base) {marker}\n"
            "\t\treturn -ENOMEM;"
        )
        assert txt.count(old) == 1, f"epss-l3.c anchor count={txt.count(old)}"
        return txt.replace(old, new, 1)

    epss_l3_path = os.path.join(kroot, "drivers/interconnect/qcom/epss-l3.c")
    if os.path.exists(epss_l3_path):
        patch_file(epss_l3_path, "epss-l3.c fix devm_ioremap IS_ERR check", _epss_l3_ioremap)

    def _snps_hs_ioremap(txt: str) -> str:
        marker = "/* COS17_SNPS_HS_IOREMAP_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\tphy->phy_rcal_reg = devm_ioremap_nocache(dev,\n"
            "\t\t\t\t\tres->start, resource_size(res));\n"
            "\t\tif (IS_ERR(phy->phy_rcal_reg)) {\n"
            '\t\t\tdev_err(dev, "couldn\'t ioremap phy_rcal_reg\\n");\n'
            "\t\t\tphy->phy_rcal_reg = NULL;\n"
            "\t\t}"
        )
        new = (
            "\t\tphy->phy_rcal_reg = devm_ioremap_nocache(dev,\n"
            "\t\t\t\t\tres->start, resource_size(res));\n"
            f"\t\tif (!phy->phy_rcal_reg) {marker}\n"
            '\t\t\tdev_err(dev, "couldn\'t ioremap phy_rcal_reg\\n");'
        )
        assert txt.count(old) == 1, f"phy-msm-snps-hs.c anchor count={txt.count(old)}"
        return txt.replace(old, new, 1)

    snps_hs_path = os.path.join(kroot, "drivers/usb/phy/phy-msm-snps-hs.c")
    if os.path.exists(snps_hs_path):
        patch_file(snps_hs_path, "phy-msm-snps-hs.c fix devm_ioremap_nocache IS_ERR check", _snps_hs_ioremap)

    def _ufs_crypto_pm_leak(txt: str) -> str:
        marker = "/* COS17_UFS_CRYPTO_PM_LEAK_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tpm_runtime_get_sync(hba->dev);\n"
            "\terr = ufshcd_hold(hba, false);\n"
            "\tif (err) {\n"
            '\t\tpr_err("%s: failed to enable clocks, err %d\\n", __func__, err);\n'
            "\t\treturn err;\n"
            "\t}"
        )
        new = (
            "\tpm_runtime_get_sync(hba->dev);\n"
            "\terr = ufshcd_hold(hba, false);\n"
            f"\tif (err) {{ {marker}\n"
            '\t\tpr_err("%s: failed to enable clocks, err %d\\n", __func__, err);\n'
            "\t\tpm_runtime_put_sync(hba->dev);\n"
            "\t\treturn err;\n"
            "\t}"
        )
        assert txt.count(old) == 2, f"ufshcd-crypto-qti.c anchor count={txt.count(old)}"
        return txt.replace(old, new)

    ufs_crypto_path = os.path.join(kroot, "drivers/scsi/ufs/ufshcd-crypto-qti.c")
    if os.path.exists(ufs_crypto_path):
        patch_file(ufs_crypto_path, "ufshcd-crypto-qti.c fix pm_runtime_get_sync leak on ufshcd_hold error", _ufs_crypto_pm_leak)

    def _clk_regmap_pm_leak(txt: str) -> str:
        marker = "/* COS17_CLK_REGMAP_PM_LEAK_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (pm_runtime_enabled(rclk->dev)) {\n"
            "\t\tret = pm_runtime_get_sync(rclk->dev);\n"
            "\t\tif (ret < 0)\n"
            "\t\t\treturn ret;\n"
            "\t}"
        )
        new = (
            "\tif (pm_runtime_enabled(rclk->dev)) {\n"
            "\t\tret = pm_runtime_get_sync(rclk->dev);\n"
            f"\t\tif (ret < 0) {{ {marker}\n"
            "\t\t\tpm_runtime_put_noidle(rclk->dev);\n"
            "\t\t\treturn ret;\n"
            "\t\t}\n"
            "\t}"
        )
        assert txt.count(old) == 1, f"clk-regmap.c anchor count={txt.count(old)}"
        return txt.replace(old, new, 1)

    clk_regmap_path = os.path.join(kroot, "drivers/clk/qcom/clk-regmap.c")
    if os.path.exists(clk_regmap_path):
        patch_file(clk_regmap_path, "clk-regmap.c fix pm_runtime_get_sync refcount leak", _clk_regmap_pm_leak)

    def _sde_kms_pd_pm_leak(txt: str) -> str:
        marker = "/* COS17_SDE_KMS_PD_PM_LEAK_FIX */"
        if marker in txt:
            return txt
        old = (
            "\trc = pm_runtime_get_sync(sde_kms->dev->dev);\n"
            "\tif (rc > 0)\n"
            "\t\trc = 0;\n\n"
            "\tSDE_EVT32(rc, genpd->device_count);"
        )
        new = (
            "\trc = pm_runtime_get_sync(sde_kms->dev->dev);\n"
            f"\tif (rc < 0) {marker}\n"
            "\t\tpm_runtime_put_noidle(sde_kms->dev->dev);\n"
            "\telse if (rc > 0)\n"
            "\t\trc = 0;\n\n"
            "\tSDE_EVT32(rc, genpd->device_count);"
        )
        assert txt.count(old) == 1, f"sde_kms.c pd_enable anchor count={txt.count(old)}"
        return txt.replace(old, new, 1)

    sde_kms_pd_path = os.path.join(kroot, "techpack/display/msm/sde/sde_kms.c")
    if os.path.exists(sde_kms_pd_path):
        patch_file(sde_kms_pd_path, "sde_kms.c fix pm_runtime_get_sync leak in sde_kms_pd_enable", _sde_kms_pd_pm_leak)

    def _pcie_qcom_pm_leak(txt: str) -> str:
        marker = "/* COS17_PCIE_QCOM_PM_LEAK_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tpm_runtime_enable(dev);\n"
            "\tret = pm_runtime_get_sync(dev);\n"
            "\tif (ret < 0) {\n"
            "\t\tpm_runtime_disable(dev);\n"
            "\t\treturn ret;\n"
            "\t}"
        )
        new = (
            "\tpm_runtime_enable(dev);\n"
            "\tret = pm_runtime_get_sync(dev);\n"
            f"\tif (ret < 0) {{ {marker}\n"
            "\t\tpm_runtime_put_noidle(dev);\n"
            "\t\tpm_runtime_disable(dev);\n"
            "\t\treturn ret;\n"
            "\t}"
        )
        assert txt.count(old) == 1, f"pcie-qcom.c anchor count={txt.count(old)}"
        return txt.replace(old, new, 1)

    pcie_qcom_path = os.path.join(kroot, "drivers/pci/controller/dwc/pcie-qcom.c")
    if os.path.exists(pcie_qcom_path):
        patch_file(pcie_qcom_path, "pcie-qcom.c fix pm_runtime_get_sync refcount leak in probe", _pcie_qcom_pm_leak)

    def _cvp_list_cursor(txt: str) -> str:
        marker = "/* COS17_CVP_LIST_CURSOR_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (core->ssr_type == SSR_SESSION_ABORT) {\n"
            "\t\tstruct msm_cvp_inst *inst = NULL, *s;\n\n"
            '\t\tdprintk(CVP_ERR, "Session abort triggered\\n");\n'
            "\t\tlist_for_each_entry(inst, &core->instances, list) {\n"
            "\t\t\tdprintk(CVP_WARN,\n"
            '\t\t\t\t"Session to abort: inst %#x cmd %x ref %x\\n",\n'
            "\t\t\t\tinst, inst->cur_cmd_type,\n"
            "\t\t\t\tkref_read(&inst->kref));\n"
            "\t\t\tbreak;\n"
            "\t\t}"
        )
        new = (
            "\tif (core->ssr_type == SSR_SESSION_ABORT) {\n"
            f"\t\tstruct msm_cvp_inst *inst = NULL, *tmp, *s; {marker}\n\n"
            '\t\tdprintk(CVP_ERR, "Session abort triggered\\n");\n'
            "\t\tlist_for_each_entry(tmp, &core->instances, list) {\n"
            "\t\t\tinst = tmp;\n"
            "\t\t\tdprintk(CVP_WARN,\n"
            '\t\t\t\t"Session to abort: inst %#x cmd %x ref %x\\n",\n'
            "\t\t\t\tinst, inst->cur_cmd_type,\n"
            "\t\t\t\tkref_read(&inst->kref));\n"
            "\t\t\tbreak;\n"
            "\t\t}"
        )
        assert txt.count(old) == 1, f"msm_cvp_common.c anchor count={txt.count(old)}"
        return txt.replace(old, new, 1)

    cvp_list_path = os.path.join(kroot, "drivers/media/platform/msm/cvp/msm_cvp_common.c")
    if os.path.exists(cvp_list_path):
        patch_file(cvp_list_path, "msm_cvp_common.c fix list_for_each_entry OOB cursor check", _cvp_list_cursor)

    def _qcrypto_list_cursor(txt: str) -> str:
        marker = "/* COS17_QCRYPTO_LIST_CURSOR_FIX */"
        if marker in txt:
            return txt
        pairs = [
            (
                "\tstruct crypto_engine *entry = NULL;\n"
                "\tunsigned long flags;\n\n"
                "\tspin_lock_irqsave(&cp->lock, flags);\n"
                "\tlist_for_each_entry(entry, &cp->engine_list, elist) {\n"
                "\t\tif (entry->ce_device == device)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&cp->lock, flags);\n\n"
                "\tif (((entry != NULL) && (entry->ce_device != device)) ||\n"
                "\t\t(entry == NULL)) {\n"
                '\t\tpr_err("Device node for CE device %d NOT FOUND!!\\n",\n'
                "\t\t\t\tdevice);\n"
                "\t\treturn NULL;\n"
                "\t}\n\n"
                "\treturn entry;",
                f"\tstruct crypto_engine *entry, *found = NULL; {marker}\n"
                "\tunsigned long flags;\n\n"
                "\tspin_lock_irqsave(&cp->lock, flags);\n"
                "\tlist_for_each_entry(entry, &cp->engine_list, elist) {\n"
                "\t\tif (entry->ce_device == device) {\n"
                "\t\t\tfound = entry;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&cp->lock, flags);\n\n"
                "\tif (!found) {\n"
                '\t\tpr_err("Device node for CE device %d NOT FOUND!!\\n",\n'
                "\t\t\t\tdevice);\n"
                "\t\treturn NULL;\n"
                "\t}\n\n"
                "\treturn found;",
            ),
            (
                "\tstruct crypto_engine *entry = NULL;\n"
                "\tunsigned long flags;\n\n"
                "\tspin_lock_irqsave(&cp->lock, flags);\n"
                "\tlist_for_each_entry(entry, &cp->engine_list, elist) {\n"
                "\t\tif ((entry->ce_device == device) &&\n"
                "\t\t\t(entry->ce_hw_instance == hw_instance))\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&cp->lock, flags);\n\n"
                "\tif (((entry != NULL) &&\n"
                "\t\t((entry->ce_device != device)\n"
                "\t\t|| (entry->ce_hw_instance != hw_instance)))\n"
                "\t\t|| (entry == NULL)) {\n"
                '\t\tpr_err("Device node for CE device %d NOT FOUND!!\\n",\n'
                "\t\t\t\t\t\t device);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\treturn entry;",
                "\tstruct crypto_engine *entry, *found = NULL;\n"
                "\tunsigned long flags;\n\n"
                "\tspin_lock_irqsave(&cp->lock, flags);\n"
                "\tlist_for_each_entry(entry, &cp->engine_list, elist) {\n"
                "\t\tif ((entry->ce_device == device) &&\n"
                "\t\t\t(entry->ce_hw_instance == hw_instance)) {\n"
                "\t\t\tfound = entry;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&cp->lock, flags);\n\n"
                "\tif (!found) {\n"
                '\t\tpr_err("Device node for CE device %d NOT FOUND!!\\n",\n'
                "\t\t\t\t\t\t device);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\treturn found;",
            ),
        ]
        for idx, (old, new) in enumerate(pairs, 1):
            assert txt.count(old) == 1, f"qcrypto.c anchor pair {idx} count={txt.count(old)}"
            txt = txt.replace(old, new, 1)
        return txt

    qcrypto_list_path = os.path.join(kroot, "drivers/crypto/msm/qcrypto.c")
    if os.path.exists(qcrypto_list_path):
        patch_file(qcrypto_list_path, "qcrypto.c fix list_for_each_entry OOB cursor checks", _qcrypto_list_cursor)

    def _dwc3_msm_list_cursor(txt: str) -> str:
        marker = "/* COS17_DWC3_MSM_LIST_CURSOR_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tstruct dwc3_msm_req_complete *req_complete = NULL;\n\n"
            "\t/* Find original request complete function and remove it from list */\n"
            "\tlist_for_each_entry(req_complete, &mdwc->req_complete_list, list_item) {\n"
            "\t\tif (req_complete->req == request)\n"
            "\t\t\tbreak;\n"
            "\t}\n"
            "\tif (!req_complete || req_complete->req != request) {"
        )
        new = (
            f"\tstruct dwc3_msm_req_complete *req_complete = NULL, *req_iter; {marker}\n\n"
            "\t/* Find original request complete function and remove it from list */\n"
            "\tlist_for_each_entry(req_iter, &mdwc->req_complete_list, list_item) {\n"
            "\t\tif (req_iter->req == request) {\n"
            "\t\t\treq_complete = req_iter;\n"
            "\t\t\tbreak;\n"
            "\t\t}\n"
            "\t}\n"
            "\tif (!req_complete) {"
        )
        assert txt.count(old) == 1, f"dwc3-msm.c anchor count={txt.count(old)}"
        return txt.replace(old, new, 1)

    dwc3_msm_list_path = os.path.join(kroot, "drivers/usb/dwc3/dwc3-msm.c")
    if os.path.exists(dwc3_msm_list_path):
        patch_file(dwc3_msm_list_path, "dwc3-msm.c fix list_for_each_entry OOB cursor check", _dwc3_msm_list_cursor)

    def _q6lsm_list_cursor(txt: str) -> str:
        marker = "/* COS17_Q6LSM_LIST_CURSOR_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\tif (param_type == LSM_REG_MULTI_SND_MODEL) {\n"
            "\t\t\tif(list_empty(&client->stage_cfg[p_info->stage_idx].sound_models)) {\n"
            '\t\t\t\t pr_err("%s: sound_models list is empty \\n",\n'
            "                                 __func__);\n"
            "\t\t\t\t return -EINVAL;\n"
            "\t\t\t}\n\n"
            "\t\t\tlist_for_each_entry(sm,\n"
            "\t\t\t\t\t    &client->stage_cfg[p_info->stage_idx].sound_models,\n"
            "\t\t\t\t\t    list) {\n"
            '\t\t\t\tpr_debug("%s: current snd_model: %d, looking for snd_model %d\\n",\n'
            "\t\t\t\t\t__func__, sm->model_id, p_info->model_id);\n"
            "\t\t\t\tif (sm->model_id == p_info->model_id)\n"
            "\t\t\t\t\tbreak;\n"
            "\t\t\t}\n"
            "\t\t} else {\n"
            "\t\t\tsm = &client->stage_cfg[p_info->stage_idx].sound_model;\n"
            "\t\t}"
        )
        new = (
            f"\t\tif (param_type == LSM_REG_MULTI_SND_MODEL) {{ {marker}\n"
            "\t\t\tstruct lsm_sound_model *sm_iter;\n\n"
            "\t\t\tif(list_empty(&client->stage_cfg[p_info->stage_idx].sound_models)) {\n"
            '\t\t\t\t pr_err("%s: sound_models list is empty \\n",\n'
            "                                 __func__);\n"
            "\t\t\t\t return -EINVAL;\n"
            "\t\t\t}\n\n"
            "\t\t\tlist_for_each_entry(sm_iter,\n"
            "\t\t\t\t\t    &client->stage_cfg[p_info->stage_idx].sound_models,\n"
            "\t\t\t\t\t    list) {\n"
            '\t\t\t\tpr_debug("%s: current snd_model: %d, looking for snd_model %d\\n",\n'
            "\t\t\t\t\t__func__, sm_iter->model_id, p_info->model_id);\n"
            "\t\t\t\tif (sm_iter->model_id == p_info->model_id) {\n"
            "\t\t\t\t\tsm = sm_iter;\n"
            "\t\t\t\t\tbreak;\n"
            "\t\t\t\t}\n"
            "\t\t\t}\n"
            "\t\t\tif (!sm) {\n"
            '\t\t\t\tpr_err("%s: snd_model id %d not found\\n",\n'
            "\t\t\t\t       __func__, p_info->model_id);\n"
            "\t\t\t\treturn -EINVAL;\n"
            "\t\t\t}\n"
            "\t\t} else {\n"
            "\t\t\tsm = &client->stage_cfg[p_info->stage_idx].sound_model;\n"
            "\t\t}"
        )
        assert txt.count(old) == 1, f"q6lsm.c anchor count={txt.count(old)}"
        return txt.replace(old, new, 1)

    q6lsm_list_path = os.path.join(kroot, "techpack/audio/dsp/q6lsm.c")
    if os.path.exists(q6lsm_list_path):
        patch_file(q6lsm_list_path, "q6lsm.c fix list_for_each_entry OOB cursor deref", _q6lsm_list_cursor)

    def _msm_lsm_list_cursor(txt: str) -> str:
        marker = "/* COS17_MSM_LSM_LIST_CURSOR_FIX */"
        if marker in txt:
            return txt
        old = (
            "\t\tlist_for_each_entry(sm,\n"
            "\t\t\t\t   &client->stage_cfg[p_info->stage_idx].sound_models,\n"
            "\t\t\t\t   list) {\n"
            "\t\t\tdev_dbg(rtd->dev,\n"
            '\t\t\t\t"%s: current snd_model: %d, looking for snd_model %d\\n",\n'
            "\t\t\t\t __func__, sm->model_id, p_info->model_id);\n"
            "\t\t\tif (sm->model_id == p_info->model_id)\n"
            "\t\t\t\tbreak;\n"
            "\t\t}\n\n"
            "\t\tif (sm->model_id == p_info->model_id) {"
        )
        new = (
            "\t\t{\n"
            "\t\t\tstruct lsm_sound_model *sm_iter;\n\n"
            "\t\t\tlist_for_each_entry(sm_iter,\n"
            "\t\t\t\t\t   &client->stage_cfg[p_info->stage_idx].sound_models,\n"
            "\t\t\t\t\t   list) {\n"
            "\t\t\t\tdev_dbg(rtd->dev,\n"
            '\t\t\t\t\t"%s: current snd_model: %d, looking for snd_model %d\\n",\n'
            "\t\t\t\t\t __func__, sm_iter->model_id, p_info->model_id);\n"
            "\t\t\t\tif (sm_iter->model_id == p_info->model_id) {\n"
            "\t\t\t\t\tsm = sm_iter;\n"
            "\t\t\t\t\tbreak;\n"
            "\t\t\t\t}\n"
            "\t\t\t}\n"
            "\t\t}\n\n"
            f"\t\tif (sm) {{ {marker}"
        )
        assert txt.count(old) == 1, f"msm-lsm-client.c anchor count={txt.count(old)}"
        return txt.replace(old, new, 1)

    msm_lsm_list_path = os.path.join(kroot, "techpack/audio/asoc/msm-lsm-client.c")
    if os.path.exists(msm_lsm_list_path):
        patch_file(msm_lsm_list_path, "msm-lsm-client.c fix list_for_each_entry OOB cursor deref", _msm_lsm_list_cursor)

    def _audio_multi_aac_safety(txt: str) -> str:
        marker = "/* COS17_AUDIO_MULTI_AAC_FIX */"
        if marker in txt:
            return txt
        pairs = [
            (
                "\t\tq6asm_cfg_aac_sel_mix_coef(audio->ac, *mix_coeff);\n"
                "\t\tif (rc < 0)\n"
                '\t\t\tpr_err("%s asm aac_sel_mix_coef failed rc=%d\\n",\n'
                "\t\t\t\t __func__, rc);",
                f"\t\trc = q6asm_cfg_aac_sel_mix_coef(audio->ac, *mix_coeff); {marker}\n"
                "\t\tif (rc < 0)\n"
                '\t\t\tpr_err("%s asm aac_sel_mix_coef failed rc=%d\\n",\n'
                "\t\t\t\t __func__, rc);",
            ),
            (
                "\t\tif (copy_from_user(&aac_config, (void *)arg,\n"
                "\t\t\tsizeof(aac_config))) {\n"
                '\t\t\tpr_err("%s: copy_from_user for AUDIO_SET_AAC_CONFIG failed\\n"\n'
                "\t\t\t\t, __func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\trc = audio_ioctl_shared(file, cmd, &aac_config);",
                "\t\tif (copy_from_user(&aac_config, (void *)arg,\n"
                "\t\t\tsizeof(aac_config))) {\n"
                '\t\t\tpr_err("%s: copy_from_user for AUDIO_SET_AAC_CONFIG failed\\n"\n'
                "\t\t\t\t, __func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\trc = audio_ioctl_shared(file, cmd, &aac_config);",
            ),
        ]
        for idx, (old, new) in enumerate(pairs, 1):
            assert txt.count(old) == 1, f"audio_multi_aac.c anchor pair {idx} count={txt.count(old)}"
            txt = txt.replace(old, new, 1)
        return txt

    aac_multi_path = os.path.join(kroot, "techpack/audio/dsp/codecs/audio_multi_aac.c")
    if os.path.exists(aac_multi_path):
        patch_file(aac_multi_path, "audio_multi_aac.c fix stack leak on cfu fail & unassigned rc", _audio_multi_aac_safety)

    def _smp2p_bounds(txt: str) -> str:
        marker = "/* COS17_SMP2P_BOUNDS_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tchar buf[SMP2P_MAX_ENTRY_NAME];\n"
            "\tu32 val;\n"
            "\tint i;\n\n"
            "\t/* Match newly created entries */\n"
            "\tfor (i = smp2p->valid_entries; i < in->valid_entries; i++) {\n"
            "\t\tlist_for_each_entry(entry, &smp2p->inbound, node) {\n"
            "\t\t\tmemcpy(buf, in->entries[i].name, sizeof(buf));\n"
            "\t\t\tif (!strcmp(buf, entry->name)) {\n"
            "\t\t\t\tentry->value = &in->entries[i].value;\n"
            "\t\t\t\tbreak;\n"
            "\t\t\t}\n"
            "\t\t}\n"
            "\t}"
        )
        new = (
            f"\tchar buf[SMP2P_MAX_ENTRY_NAME + 1]; {marker}\n"
            "\tu16 valid_entries;\n"
            "\tu32 val;\n"
            "\tint i;\n\n"
            "\t/* Match newly created entries */\n"
            "\tvalid_entries = min_t(u16, in->valid_entries, SMP2P_MAX_ENTRY);\n"
            "\tfor (i = smp2p->valid_entries; i < valid_entries; i++) {\n"
            "\t\tmemcpy(buf, in->entries[i].name, SMP2P_MAX_ENTRY_NAME);\n"
            "\t\tbuf[SMP2P_MAX_ENTRY_NAME] = '\\0';\n"
            "\t\tlist_for_each_entry(entry, &smp2p->inbound, node) {\n"
            "\t\t\tif (!strcmp(buf, entry->name)) {\n"
            "\t\t\t\tentry->value = &in->entries[i].value;\n"
            "\t\t\t\tbreak;\n"
            "\t\t\t}\n"
            "\t\t}\n"
            "\t}"
        )
        assert txt.count(old) == 1, f"smp2p.c anchor count={txt.count(old)}"
        return txt.replace(old, new, 1)

    smp2p_path = os.path.join(kroot, "drivers/soc/qcom/smp2p.c")
    if os.path.exists(smp2p_path):
        patch_file(smp2p_path, "smp2p.c clamp valid_entries & NUL-terminate name buffer", _smp2p_bounds)

    _script_dir = os.path.dirname(os.path.abspath(__file__))
    if _script_dir not in sys.path:
        sys.path.insert(0, _script_dir)
    from audit_patches import apply_all_audit_patches
    apply_all_audit_patches(kroot, patch_file)


def patch_compiler_warning_fixes(kroot: str) -> None:
    """Silence all remaining verified Clang 20 compiler warnings cleanly (0 behavior change)."""
    def _simple_replace(rel_path: str, desc: str, pairs, optional: bool = True) -> None:
        full_path = os.path.join(kroot, rel_path)
        if not os.path.exists(full_path):
            if optional:
                return
            raise FileNotFoundError(f"Missing kernel source file: {full_path}")

        def _xform(txt: str) -> str:
            for old, new in pairs:
                if new in txt:
                    continue
                assert old in txt, f"Anchor not found in {rel_path}: {old!r}"
                txt = txt.replace(old, new, 1)
            return txt

        patch_file(full_path, desc, _xform)

    # 1. techpack/display/msm/sde/sde_connector.c: -Wsometimes-uninitialized on 'display'
    _simple_replace(
        "techpack/display/msm/sde/sde_connector.c",
        "sde_connector.c initialize display pointer",
        [(
            "\tstruct backlight_properties props;\n\tstruct dsi_display *display;",
            "\tstruct backlight_properties props;\n\tstruct dsi_display *display = NULL;",
        )],
    )

    # 2. techpack/audio/asoc/codecs/tfa9874/src/tfa98xx.c: -Wmisleading-indentation (mixed spaces/tabs)
    _simple_replace(
        "techpack/audio/asoc/codecs/tfa9874/src/tfa98xx.c",
        "tfa98xx.c normalize indentation",
        [(
            "    if (0 == tfa98xx_device_count)\n    \ttfa98xx_ext_reset(tfa98xx);",
            "\tif (0 == tfa98xx_device_count)\n\t\ttfa98xx_ext_reset(tfa98xx);",
        )],
    )

    # 3. kernel/bpf/syscall.c: -Wunused-variable 'ptr' in map_lookup_elem()
    _simple_replace(
        "kernel/bpf/syscall.c",
        "kernel/bpf/syscall.c drop unused ptr variable",
        [(
            "\tstruct bpf_map *map;\n\tvoid *key, *value, *ptr;\n\tu8 key_onstack[SZ_16]",
            "\tstruct bpf_map *map;\n\tvoid *key, *value; /* COS17_BPF_UNUSED_FIX */\n\tu8 key_onstack[SZ_16]",
        )],
        optional=False,
    )

    # 4. qca-wifi-host-cmn: -Wunused-variable 'srng' & 'msdu_end' when debug traces compile out
    _simple_replace(
        "drivers/staging/qca-wifi-host-cmn/dp/wifi3.0/dp_rx_err.c",
        "dp_rx_err.c mark srng __maybe_unused",
        [(
            "\t\tstruct hal_srng *srng = (struct hal_srng *)wbm_rel_srng;",
            "\t\tstruct hal_srng *srng __maybe_unused = (struct hal_srng *)wbm_rel_srng;",
        )],
    )
    _simple_replace(
        "drivers/staging/qca-wifi-host-cmn/hal/wifi3.0/qca6750/hal_6750.c",
        "hal_6750.c mark msdu_end __maybe_unused",
        [(
            "\tstruct rx_msdu_end *msdu_end = (struct rx_msdu_end *)msduend;",
            "\tstruct rx_msdu_end *msdu_end __maybe_unused = (struct rx_msdu_end *)msduend;",
        )],
    )

    # 5. 6x -Wstrict-prototypes (headers already declare '(void)')
    _simple_replace(
        "drivers/input/touchscreen/focaltech_3680/focaltech_core.c",
        "focaltech_core.c strict prototype",
        [("static void fts_restore_normal_mode()", "static void fts_restore_normal_mode(void)")],
    )
    _simple_replace(
        "drivers/input/touchscreen/focaltech_3680/focaltech_gesture.c",
        "focaltech_gesture.c strict prototype",
        [("void fts_fod_recovery()", "void fts_fod_recovery(void)")],
    )
    _simple_replace(
        "drivers/input/touchscreen/xiaomi/xiaomi_touch.c",
        "xiaomi_touch.c strict prototypes",
        [
            ("struct class *get_xiaomi_touch_class()", "struct class *get_xiaomi_touch_class(void)"),
            ("struct device *get_xiaomi_touch_dev()", "struct device *get_xiaomi_touch_dev(void)"),
            ("int update_touch_rawdata()", "int update_touch_rawdata(void)"),
        ],
    )
    _simple_replace(
        "techpack/display/msm/mi_disp/mi_hwconf_manager.c",
        "mi_hwconf_manager.c strict prototype",
        [("static char *hw_item_dump()", "static char *hw_item_dump(void)")],
    )


def patch_binder_freeze(kroot: str) -> None:
    """Re-enable BINDER_FREEZE & BINDER_GET_FROZEN_INFO ioctls and fix 2 upstream Linux 5.4 binder freeze races/leaks."""
    def _binder(txt: str) -> str:
        # 1. Remove stale 2023 LineageOS #if 0 around BINDER_FREEZE / BINDER_GET_FROZEN_INFO
        marker = "/* COS17_BINDER_FREEZE_ENABLED */"
        if marker not in txt:
            pat_open = "#if 0\n\tcase BINDER_FREEZE: {"
            pat_close = (
                "\t\tbreak;\n"
                "\t}\n"
                "#endif\n"
                "\tcase BINDER_ENABLE_ONEWAY_SPAM_DETECTION: {"
            )
            if pat_open in txt:
                assert pat_close in txt, "Anchor '#endif / case BINDER_ENABLE_ONEWAY_SPAM_DETECTION:' not found in drivers/android/binder.c"
                txt = txt.replace(pat_open, f"\t{marker}\n\tcase BINDER_FREEZE: {{", 1)
                txt = txt.replace(
                    pat_close,
                    "\t\tbreak;\n\t}\n\tcase BINDER_ENABLE_ONEWAY_SPAM_DETECTION: {",
                    1,
                )
            else:
                plain_case = "\tcase BINDER_FREEZE: {"
                assert plain_case in txt, "Anchor 'case BINDER_FREEZE:' not found in drivers/android/binder.c"
                txt = txt.replace(plain_case, f"\t{marker}\n{plain_case}", 1)

        # 2. Fix unlocked read of proc->is_frozen in binder_proc_transaction() (prioritize BR_DEAD_REPLY over BR_FROZEN_REPLY)
        race_marker = "/* COS17_BINDER_FROZEN_RACE_FIX */"
        if race_marker not in txt:
            race_old = (
                "\tif ((proc->is_frozen && !oneway) || proc->is_dead ||\n"
                "\t\t\t(thread && thread->is_dead)) {\n"
                "\t\tbinder_inner_proc_unlock(proc);\n"
                "\t\tbinder_node_unlock(node);\n"
                "\t\treturn proc->is_frozen ? BR_FROZEN_REPLY : BR_DEAD_REPLY;\n"
                "\t}"
            )
            assert race_old in txt, "Anchor binder_proc_transaction is_frozen race not found in drivers/android/binder.c"
            race_new = (
                "\tif ((proc->is_frozen && !oneway) || proc->is_dead ||\n"
                "\t\t\t(thread && thread->is_dead)) {\n"
                f"\t\tint ret = (proc->is_dead || (thread && thread->is_dead)) ? BR_DEAD_REPLY : BR_FROZEN_REPLY; {race_marker}\n\n"
                "\t\tbinder_inner_proc_unlock(proc);\n"
                "\t\tbinder_node_unlock(node);\n"
                "\t\treturn ret;\n"
                "\t}"
            )
            txt = txt.replace(race_old, race_new, 1)

        # 3. Fix partial-freeze leak when a PID has multiple binder contexts and a later one returns -EAGAIN
        rb_marker = "/* COS17_BINDER_FREEZE_ROLLBACK */"
        if rb_marker not in txt:
            rb_old = (
                "\t\tfor (i = 0; i < target_procs_count; i++) {\n"
                "\t\t\tif (ret >= 0)\n"
                "\t\t\t\tret = binder_ioctl_freeze(&info,\n"
                "\t\t\t\t\t\t\t  target_procs[i]);\n\n"
                "\t\t\tbinder_proc_dec_tmpref(target_procs[i]);\n"
                "\t\t}"
            )
            assert rb_old in txt, "Anchor BINDER_FREEZE loop not found in drivers/android/binder.c"
            rb_new = (
                f"\t\t{rb_marker}\n"
                "\t\tfor (i = 0; i < target_procs_count; i++) {\n"
                "\t\t\tret = binder_ioctl_freeze(&info, target_procs[i]);\n"
                "\t\t\tif (ret < 0)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (ret < 0 && info.enable) {\n"
                "\t\t\tstruct binder_freeze_info unfreeze_info = {\n"
                "\t\t\t\t.pid = info.pid,\n"
                "\t\t\t\t.enable = 0,\n"
                "\t\t\t\t.timeout_ms = 0,\n"
                "\t\t\t};\n"
                "\t\t\tint j;\n\n"
                "\t\t\tfor (j = 0; j < i; j++)\n"
                "\t\t\t\tbinder_ioctl_freeze(&unfreeze_info, target_procs[j]);\n"
                "\t\t}\n"
                "\t\tfor (i = 0; i < target_procs_count; i++)\n"
                "\t\t\tbinder_proc_dec_tmpref(target_procs[i]);"
            )
            txt = txt.replace(rb_old, rb_new, 1)

        # 4. Gate BINDER_FREEZE & BINDER_GET_FROZEN_INFO to root, system_server (UID 1000), or CAP_SYS_NICE (R14 P0)
        perm_marker = "/* COS17_BINDER_FREEZE_PERM_GATE */"
        if perm_marker not in txt:
            perm_check = (
                f"\t\t{perm_marker}\n"
                "\t\tif (!uid_eq(current_euid(), GLOBAL_ROOT_UID) &&\n"
                "\t\t    from_kuid(&init_user_ns, current_euid()) != 1000 &&\n"
                "\t\t    !capable(CAP_SYS_NICE)) {\n"
                "\t\t\tret = -EPERM;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n\n"
            )
            bf_old = "\t\tif (copy_from_user(&info, ubuf, sizeof(info))) {\n\t\t\tret = -EFAULT;\n\t\t\tgoto err;\n\t\t}\n\n\t\tmutex_lock(&binder_procs_lock);"
            assert bf_old in txt, "Anchor BINDER_FREEZE copy_from_user not found in drivers/android/binder.c"
            txt = txt.replace(bf_old, perm_check + bf_old, 1)

            bgfi_old = "\tcase BINDER_GET_FROZEN_INFO: {\n\t\tstruct binder_frozen_status_info info;\n\n"
            assert bgfi_old in txt, "Anchor BINDER_GET_FROZEN_INFO not found in drivers/android/binder.c"
            txt = txt.replace(bgfi_old, bgfi_old + perm_check, 1)

        # 5. Prevent dead-proc freeze overwrite & stalled freeze_wait on proc death (R14 P1)
        dead_marker = "/* COS17_BINDER_FREEZE_DEAD_RACE_FIX */"
        if dead_marker not in txt:
            fi_old = (
                "\tbinder_inner_proc_lock(target_proc);\n"
                "\ttarget_proc->sync_recv = false;\n"
                "\ttarget_proc->async_recv = false;\n"
                "\ttarget_proc->is_frozen = true;\n"
                "\tbinder_inner_proc_unlock(target_proc);\n\n"
                "\tif (info->timeout_ms > 0)\n"
                "\t\tret = wait_event_interruptible_timeout(\n"
                "\t\t\ttarget_proc->freeze_wait,\n"
                "\t\t\t(!target_proc->outstanding_txns),\n"
                "\t\t\tmsecs_to_jiffies(info->timeout_ms));"
            )
            fi_new = (
                f"\t{dead_marker}\n"
                "\tbinder_inner_proc_lock(target_proc);\n"
                "\tif (target_proc->is_dead) {\n"
                "\t\tbinder_inner_proc_unlock(target_proc);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\ttarget_proc->sync_recv = false;\n"
                "\ttarget_proc->async_recv = false;\n"
                "\ttarget_proc->is_frozen = true;\n"
                "\tbinder_inner_proc_unlock(target_proc);\n\n"
                "\tif (info->timeout_ms > 0)\n"
                "\t\tret = wait_event_interruptible_timeout(\n"
                "\t\t\ttarget_proc->freeze_wait,\n"
                "\t\t\t(!READ_ONCE(target_proc->outstanding_txns) ||\n"
                "\t\t\t READ_ONCE(target_proc->is_dead)),\n"
                "\t\t\tmsecs_to_jiffies(info->timeout_ms));"
            )
            assert fi_old in txt, "Anchor binder_ioctl_freeze lock block not found in drivers/android/binder.c"
            txt = txt.replace(fi_old, fi_new, 1)

            rel_old = (
                "\tproc->is_dead = true;\n"
                "\tproc->is_frozen = false;\n"
                "\tproc->sync_recv = false;\n"
                "\tproc->async_recv = false;"
            )
            rel_new = (
                "\tproc->is_dead = true;\n"
                "\tproc->is_frozen = false;\n"
                "\tproc->sync_recv = false;\n"
                "\tproc->async_recv = false;\n"
                "\twake_up_interruptible_all(&proc->freeze_wait);"
            )
            assert rel_old in txt, "Anchor binder_deferred_release is_dead block not found in drivers/android/binder.c"
            txt = txt.replace(rel_old, rel_new, 1)

        return txt

    patch_file(
        os.path.join(kroot, "drivers/android/binder.c"),
        "enable BINDER_FREEZE/BINDER_GET_FROZEN_INFO + perm gate, dead-proc race & rollback fixes",
        _binder,
    )


def patch_proc_version_app_stealth(kroot: str) -> None:
    """Block unprivileged user apps (app_id >= 10000) from opening /proc/version (-EACCES), matching stock Android SELinux."""
    def _proc_ver(txt: str) -> str:
        if "/* COS17_STEALTH_PROC_VERSION */" in txt:
            return txt
        inc_anchor = "#include <linux/utsname.h>"
        fn_anchor = "static int __init proc_version_init(void)"
        init_anchor = 'proc_create_single("version", 0, NULL, version_proc_show);'
        assert inc_anchor in txt, "Anchor utsname.h not found in fs/proc/version.c"
        assert fn_anchor in txt, "Anchor proc_version_init not found in fs/proc/version.c"
        assert init_anchor in txt, "Anchor proc_create_single not found in fs/proc/version.c"
        if "#include <linux/cred.h>" not in txt:
            txt = txt.replace(inc_anchor, inc_anchor + "\n#include <linux/cred.h>", 1)
        wrapper = (
            "static int version_proc_open(struct inode *inode, struct file *file)\n"
            "{\n"
            "\t/* COS17_STEALTH_PROC_VERSION */\n"
            "\tif ((current_uid().val % 100000) >= 10000)\n"
            "\t\treturn -EACCES;\n"
            "\treturn single_open(file, version_proc_show, NULL);\n"
            "}\n\n"
            "static const struct file_operations version_proc_fops = {\n"
            "\t.open\t\t= version_proc_open,\n"
            "\t.read\t\t= seq_read,\n"
            "\t.llseek\t\t= seq_lseek,\n"
            "\t.release\t= single_release,\n"
            "};\n\n"
            + fn_anchor
        )
        txt = txt.replace(fn_anchor, wrapper, 1)
        txt = txt.replace(init_anchor, 'proc_create("version", 0, NULL, &version_proc_fops);', 1)
        return txt

    patch_file(os.path.join(kroot, "fs/proc/version.c"), "proc/version app-UID stealth gate", _proc_ver)


def patch_cos17_rkpvb(kroot: str) -> None:
    """Install built-in stealth per-task ARM64 HW_BREAKPOINT_X RKP vb_state patcher (zero CONFIG_MODULES / sysfs / procfs / dmesg)."""
    src_path = os.path.join(kroot, "drivers/misc/cos17_rkpvb.c")
    driver_src = r'''// SPDX-License-Identifier: GPL-2.0
/*
 * Built-in stealth per-task ARM64 hardware breakpoint patch for RKP CBOR
 * provisioning key 8 (vb_state) on com.eltavine.duckdetector.
 *
 * Requires no CONFIG_MODULES, no /proc/modules, no sysfs/procfs nodes,
 * and no userspace helper: auto-resolves i2d_ASN1_OCTET_STRING directly
 * from the target process's mapped conscrypt libcrypto.so / libjavacrypto.so.
 */

#include <linux/kernel.h>
#include <linux/init.h>
#include <linux/perf_event.h>
#include <linux/hw_breakpoint.h>
#include <linux/sched.h>
#include <linux/sched/task.h>
#include <linux/sched/signal.h>
#include <linux/sched/mm.h>
#include <linux/cred.h>
#include <linux/uaccess.h>
#include <linux/slab.h>
#include <linux/vmalloc.h>
#include <linux/mm.h>
#include <linux/fs.h>
#include <linux/file.h>
#include <linux/dcache.h>
#include <linux/elf.h>
#include <linux/list.h>
#include <linux/mutex.h>
#include <linux/spinlock.h>
#include <linux/task_work.h>
#include <linux/refcount.h>
#include <linux/jiffies.h>
#include <linux/time64.h>
#include <linux/workqueue.h>
#include <linux/rcupdate.h>
#include <linux/thread_info.h>
#include <linux/ptrace.h>
#include <linux/pid.h>
#include <linux/string.h>
#include <linux/tracepoint.h>
#include <asm/barrier.h>
#include <asm/debug-monitors.h>
#include <asm/hw_breakpoint.h>
#include <asm/sysreg.h>
#include <asm/processor.h>

#if defined(CONFIG_ARM64) && defined(CONFIG_HAVE_HW_BREAKPOINT) && defined(CONFIG_TRACEPOINTS)

#ifndef DT_GNU_HASH
#define DT_GNU_HASH 0x6ffffef5
#endif

#define COS17_RKPVB_AID_APP_START	10000
#define COS17_RKPVB_AID_APP_END		19999
#define COS17_RKPVB_AID_USER_OFFSET	100000
#define COS17_RKPVB_MAX_TRACKED		32
#define COS17_RKPVB_MAX_ARMED		1024
#define COS17_RKPVB_SCAN_MAX		512
#define COS17_RKPVB_PATCH_MAX		512
#define COS17_RKPVB_CBOR_MAX_DEPTH	16
#define COS17_RKPVB_MAX_LOADS		16
#define COS17_RKPVB_MAX_SYMS		200000
#define COS17_RKPVB_MAX_TABLE_BYTES	(8UL << 20)
#define COS17_RKPVB_REAP_DELAY		(60 * HZ)

static const char cos17_rkpvb_target_pkg[] = "com.eltavine.duckdetector";
static const char cos17_rkpvb_target_sym[] = "i2d_ASN1_OCTET_STRING";

static inline bool cos17_rkpvb_is_app_uid(kuid_t uid)
{
	u32 appid = __kuid_val(uid) % COS17_RKPVB_AID_USER_OFFSET;

	return appid >= COS17_RKPVB_AID_APP_START &&
	       appid <= COS17_RKPVB_AID_APP_END;
}

static inline bool cos17_rkpvb_comm_match(const char *comm)
{
	return strstr(comm, "duckdetector") != NULL ||
	       strncmp(comm, "com.eltavine.", 13) == 0;
}

/* ---- tracked process table (atomic-context safe: spinlock only) ---- */
struct cos17_rkpvb_proc {
	pid_t tgid;
	char state;		/* 0 = empty, 'U' = unconfirmed, 'Y' = confirmed */
	u64 born;
	u64 last;
	unsigned long bp_addr;
};

static struct cos17_rkpvb_proc cos17_rkpvb_tracked[COS17_RKPVB_MAX_TRACKED];
static u64 cos17_rkpvb_tracked_tick;
static DEFINE_SPINLOCK(cos17_rkpvb_tracked_lock);

static inline u64 cos17_rkpvb_proc_born(struct task_struct *t)
{
	return t->group_leader->start_time;
}

static char cos17_rkpvb_tgid_state(pid_t tgid, u64 born, unsigned long *out_va)
{
	unsigned long flags;
	char s = 0;
	unsigned long va = 0;
	int i;

	spin_lock_irqsave(&cos17_rkpvb_tracked_lock, flags);
	for (i = 0; i < COS17_RKPVB_MAX_TRACKED; i++) {
		if (cos17_rkpvb_tracked[i].state &&
		    cos17_rkpvb_tracked[i].tgid == tgid &&
		    cos17_rkpvb_tracked[i].born == born) {
			s = cos17_rkpvb_tracked[i].state;
			va = cos17_rkpvb_tracked[i].bp_addr;
			cos17_rkpvb_tracked[i].last = ++cos17_rkpvb_tracked_tick;
			break;
		}
	}
	spin_unlock_irqrestore(&cos17_rkpvb_tracked_lock, flags);
	if (out_va)
		*out_va = va;
	return s;
}

static void cos17_rkpvb_set_tgid_state(pid_t tgid, u64 born, char state)
{
	unsigned long flags;
	int i, slot = -1, lru = 0;

	spin_lock_irqsave(&cos17_rkpvb_tracked_lock, flags);
	for (i = 0; i < COS17_RKPVB_MAX_TRACKED; i++) {
		if (cos17_rkpvb_tracked[i].state &&
		    cos17_rkpvb_tracked[i].tgid == tgid &&
		    cos17_rkpvb_tracked[i].born == born) {
			if (state == 'Y' || cos17_rkpvb_tracked[i].state != 'Y')
				cos17_rkpvb_tracked[i].state = state;
			cos17_rkpvb_tracked[i].last = ++cos17_rkpvb_tracked_tick;
			goto out;
		}
		if (!cos17_rkpvb_tracked[i].state) {
			if (slot < 0)
				slot = i;
		} else if (cos17_rkpvb_tracked[i].last < cos17_rkpvb_tracked[lru].last) {
			lru = i;
		}
	}
	if (slot < 0)
		slot = lru;
	cos17_rkpvb_tracked[slot].tgid = tgid;
	cos17_rkpvb_tracked[slot].born = born;
	cos17_rkpvb_tracked[slot].state = state;
	cos17_rkpvb_tracked[slot].bp_addr = 0;
	cos17_rkpvb_tracked[slot].last = ++cos17_rkpvb_tracked_tick;
out:
	spin_unlock_irqrestore(&cos17_rkpvb_tracked_lock, flags);
}

static void cos17_rkpvb_set_tgid_va(pid_t tgid, u64 born, unsigned long va)
{
	unsigned long flags;
	int i;

	spin_lock_irqsave(&cos17_rkpvb_tracked_lock, flags);
	for (i = 0; i < COS17_RKPVB_MAX_TRACKED; i++) {
		if (cos17_rkpvb_tracked[i].state &&
		    cos17_rkpvb_tracked[i].tgid == tgid &&
		    cos17_rkpvb_tracked[i].born == born) {
			cos17_rkpvb_tracked[i].bp_addr = va;
			cos17_rkpvb_tracked[i].last = ++cos17_rkpvb_tracked_tick;
			break;
		}
	}
	spin_unlock_irqrestore(&cos17_rkpvb_tracked_lock, flags);
}

static void cos17_rkpvb_clear_tgid(pid_t tgid, u64 born)
{
	unsigned long flags;
	int i;

	spin_lock_irqsave(&cos17_rkpvb_tracked_lock, flags);
	for (i = 0; i < COS17_RKPVB_MAX_TRACKED; i++) {
		if (cos17_rkpvb_tracked[i].state &&
		    cos17_rkpvb_tracked[i].tgid == tgid &&
		    cos17_rkpvb_tracked[i].born == born) {
			cos17_rkpvb_tracked[i].state = 0;
			cos17_rkpvb_tracked[i].bp_addr = 0;
			break;
		}
	}
	spin_unlock_irqrestore(&cos17_rkpvb_tracked_lock, flags);
}

/* ---- CBOR definite-length parser & key 8 vb_state rewriter ---- */
static bool cos17_rkpvb_is_vb_word(const unsigned char *p, int n)
{
	if (n == 5 && !memcmp(p, "green", 5))
		return true;
	if (n == 6 && !memcmp(p, "orange", 6))
		return true;
	if (n == 6 && !memcmp(p, "yellow", 6))
		return true;
	if (n == 3 && !memcmp(p, "red", 3))
		return true;
	return false;
}

static int cos17_rkpvb_cbor_head(const unsigned char *p, int avail,
				 u64 *arg, int *hdr)
{
	int ai, n, i;
	u64 v = 0;

	if (avail < 1)
		return -1;
	ai = p[0] & 0x1f;
	if (ai < 24) {
		*arg = ai;
		*hdr = 1;
		return p[0] >> 5;
	}
	if (ai > 27)
		return -1;
	n = 1 << (ai - 24);
	if (avail < 1 + n)
		return -1;
	for (i = 1; i <= n; i++)
		v = (v << 8) | p[i];
	*arg = v;
	*hdr = 1 + n;
	return p[0] >> 5;
}

static int cos17_rkpvb_cbor_item_len(const unsigned char *p, int avail, int depth)
{
	u64 arg, i, count;
	int hdr, mt, n, each;

	if (depth > COS17_RKPVB_CBOR_MAX_DEPTH)
		return 0;
	mt = cos17_rkpvb_cbor_head(p, avail, &arg, &hdr);
	if (mt < 0)
		return 0;
	switch (mt) {
	case 0:
	case 1:
	case 7:
		return hdr;
	case 2:
	case 3:
		return arg <= (u64)(avail - hdr) ? hdr + (int)arg : 0;
	case 4:
	case 5:
		if (arg > (u64)avail)
			return 0;
		count = (mt == 5) ? arg * 2 : arg;
		n = hdr;
		for (i = 0; i < count; i++) {
			each = cos17_rkpvb_cbor_item_len(p + n, avail - n, depth + 1);
			if (!each)
				return 0;
			n += each;
		}
		return n;
	case 6:
		each = cos17_rkpvb_cbor_item_len(p + hdr, avail - hdr, depth + 1);
		return each ? hdr + each : 0;
	}
	return 0;
}

static int cos17_rkpvb_patch_vb(unsigned char *buf, int len, bool *did_edit)
{
	u64 pairs, kval, vval, i;
	int hdr, khdr, vhdr, kmt, vmt, klen, vlen, off, keypos;

	*did_edit = false;
	if (cos17_rkpvb_cbor_head(buf, len, &pairs, &hdr) != 5 || pairs > (u64)len)
		return len;
	off = hdr;
	for (i = 0; i < pairs; i++) {
		keypos = off;
		klen = cos17_rkpvb_cbor_item_len(buf + off, len - off, 1);
		if (!klen)
			return len;
		kmt = cos17_rkpvb_cbor_head(buf + off, len - off, &kval, &khdr);
		off += klen;

		vlen = cos17_rkpvb_cbor_item_len(buf + off, len - off, 1);
		if (!vlen)
			return len;
		vmt = cos17_rkpvb_cbor_head(buf + off, len - off, &vval, &vhdr);

		if (kmt == 0 && kval == 8 && vmt == 3 &&
		    cos17_rkpvb_is_vb_word(buf + off + vhdr, (int)vval)) {
			if (vval == 5)
				return len;
			if (vval > 5) {
				int tail = off + vlen;
				int shrink = vlen - 6;

				buf[off] = 0x60 | 5;
				memcpy(buf + off + 1, "green", 5);
				if (shrink)
					memmove(buf + off + 6, buf + tail, len - tail);
				*did_edit = true;
				return len - shrink;
			}
			buf[keypos + khdr - 1] = 0x09;
			*did_edit = true;
			return len;
		}
		off += vlen;
	}
	return len;
}

/* ---- tagged-pointer-safe atomic user memory access ---- */
#ifdef TASK_SIZE_MAX
#define COS17_RKPVB_USER_TOP TASK_SIZE_MAX
#elif defined(TASK_SIZE_64)
#define COS17_RKPVB_USER_TOP TASK_SIZE_64
#else
#define COS17_RKPVB_USER_TOP (UL(1) << VA_BITS)
#endif

#ifndef untagged_addr
#define untagged_addr(addr) ((unsigned long)(addr) & ~(0xffUL << 56))
#endif

static bool cos17_rkpvb_user_range_ok(unsigned long uaddr, size_t n)
{
	unsigned long a = untagged_addr(uaddr);

	return n <= COS17_RKPVB_USER_TOP && a <= COS17_RKPVB_USER_TOP - n;
}

static int cos17_rkpvb_peek_user(void *dst, unsigned long uaddr, size_t n)
{
	unsigned long left;

	if (!uaddr || !cos17_rkpvb_user_range_ok(uaddr, n))
		return -EFAULT;
	pagefault_disable();
	left = __copy_from_user_inatomic(dst, (const void __user *)uaddr, n);
	pagefault_enable();
	return left ? -EFAULT : 0;
}

static int cos17_rkpvb_poke_user(unsigned long uaddr, const void *src, size_t n)
{
	unsigned long left;

	if (!uaddr || !cos17_rkpvb_user_range_ok(uaddr, n))
		return -EFAULT;
	pagefault_disable();
	left = __copy_to_user_inatomic((void __user *)uaddr, src, n);
	pagefault_enable();
	return left ? -EFAULT : 0;
}

static bool cos17_rkpvb_cmdline_matches(void)
{
	struct mm_struct *mm = current->mm;
	char buf[sizeof(cos17_rkpvb_target_pkg)];
	unsigned long start, end;

	if (!mm)
		return false;
	start = READ_ONCE(mm->arg_start);
	end = READ_ONCE(mm->arg_end);
	if (!start || end <= start || (end - start) < sizeof(buf))
		return false;
	if (cos17_rkpvb_peek_user(buf, start, sizeof(buf)))
		return false;
	return memcmp(buf, cos17_rkpvb_target_pkg, sizeof(buf)) == 0;
}

/* ---- ARM64 single-step past custom hardware breakpoint ---- */
#define COS17_BCR_E		0x1ULL
#define COS17_BCR_PMC_MASK	(0x3ULL << 1)
#define COS17_BCR_PMC_EL0	((u64)AARCH64_BREAKPOINT_EL0 << 1)

#define COS17_BCR_R(n) case n: AARCH64_DBG_READ(n, bcr, v); break
#define COS17_BCR_W(n) case n: AARCH64_DBG_WRITE(n, bcr, v); break

static u64 cos17_rkpvb_bcr_read(int n)
{
	u64 v = 0;

	switch (n) {
	COS17_BCR_R(0); COS17_BCR_R(1); COS17_BCR_R(2); COS17_BCR_R(3);
	COS17_BCR_R(4); COS17_BCR_R(5); COS17_BCR_R(6); COS17_BCR_R(7);
	COS17_BCR_R(8); COS17_BCR_R(9); COS17_BCR_R(10); COS17_BCR_R(11);
	COS17_BCR_R(12); COS17_BCR_R(13); COS17_BCR_R(14); COS17_BCR_R(15);
	}
	return v;
}

static void cos17_rkpvb_bcr_write(int n, u64 v)
{
	switch (n) {
	COS17_BCR_W(0); COS17_BCR_W(1); COS17_BCR_W(2); COS17_BCR_W(3);
	COS17_BCR_W(4); COS17_BCR_W(5); COS17_BCR_W(6); COS17_BCR_W(7);
	COS17_BCR_W(8); COS17_BCR_W(9); COS17_BCR_W(10); COS17_BCR_W(11);
	COS17_BCR_W(12); COS17_BCR_W(13); COS17_BCR_W(14); COS17_BCR_W(15);
	}
}

static int cos17_rkpvb_brps_here(void)
{
	int n = (int)((read_sysreg(id_aa64dfr0_el1) >> 12) & 0xf) + 1;

	return n > ARM_MAX_BRP ? ARM_MAX_BRP : n;
}

static void cos17_rkpvb_step_over(struct pt_regs *regs)
{
	struct debug_info *di = &current->thread.debug;
	int i, n;

	if (!user_mode(regs) || di->bps_disabled)
		return;

	di->bps_disabled = 1;
	n = cos17_rkpvb_brps_here();
	for (i = 0; i < n; i++) {
		u64 ctrl = cos17_rkpvb_bcr_read(i);

		if ((ctrl & COS17_BCR_E) &&
		    (ctrl & COS17_BCR_PMC_MASK) == COS17_BCR_PMC_EL0)
			cos17_rkpvb_bcr_write(i, ctrl & ~COS17_BCR_E);
	}
	isb();

	if (di->wps_disabled)
		return;

	if (test_thread_flag(TIF_SINGLESTEP))
		di->suspended_step = 1;
	else
		user_enable_single_step(current);
}

/* ---- breakpoint handler (atomic context) ---- */
struct cos17_rkpvb_asn1_peek {
	int length;
	int type;
	unsigned long data;
};

static atomic_t cos17_rkpvb_dbg_hits = ATOMIC_INIT(0); /* TEMP_DIAG_REMOVE_AFTER_FIX */

static void cos17_rkpvb_patch_hit(struct pt_regs *regs)
{
	struct cos17_rkpvb_asn1_peek st;
	unsigned long obj;
	unsigned char kbuf[COS17_RKPVB_PATCH_MAX];
	int newlen, hno, prc1 = 0, prc2 = 0;
	bool did_edit;
	pid_t tgid = current->tgid;
	u64 born = cos17_rkpvb_proc_born(current);
	char state;

	hno = atomic_inc_return(&cos17_rkpvb_dbg_hits);
	if (!user_mode(regs) || compat_user_mode(regs)) {
		if (hno <= 5)
			pr_info("RKPVB_DBG: hit#%d drop mode\n", hno);
		return;
	}
	state = cos17_rkpvb_tgid_state(tgid, born, NULL);

	if (!state || !cos17_rkpvb_is_app_uid(current_uid())) {
		if (hno <= 5)
			pr_info("RKPVB_DBG: hit#%d drop state=%d uid=%u\n", hno, state, current_uid().val);
		return;
	}
	if (state != 'Y') {
		if (!cos17_rkpvb_cmdline_matches()) {
			if (hno <= 5)
				pr_info("RKPVB_DBG: hit#%d cmdline mismatch tgid=%d\n", hno, tgid);
			return;
		}
		cos17_rkpvb_set_tgid_state(tgid, born, 'Y');
	}

	obj = regs->regs[0];
	if (cos17_rkpvb_peek_user(&st, obj, sizeof(st))) {
		if (hno <= 10)
			pr_info("RKPVB_DBG: hit#%d peek st fail obj=%lx\n", hno, obj);
		return;
	}
	if (st.length <= 0 || st.length > (int)sizeof(kbuf) || !st.data) {
		if (hno <= 20)
			pr_info("RKPVB_DBG: hit#%d skip len=%d data=%lx\n", hno, st.length, st.data);
		return;
	}
	if (cos17_rkpvb_peek_user(kbuf, st.data, (size_t)st.length)) {
		if (hno <= 20)
			pr_info("RKPVB_DBG: hit#%d peek data fail len=%d\n", hno, st.length);
		return;
	}

	newlen = cos17_rkpvb_patch_vb(kbuf, st.length, &did_edit);
	if (!did_edit) {
		if (hno <= 20)
			pr_info("RKPVB_DBG: hit#%d no_edit len=%d b0=0x%02x\n", hno, st.length, kbuf[0]);
		return;
	}

	if (newlen != st.length) {
		int nl = newlen;

		prc1 = cos17_rkpvb_poke_user(obj, &nl, sizeof(nl));
		if (prc1) {
			pr_info("RKPVB_DBG: hit#%d poke len fail=%d old=%d new=%d\n", hno, prc1, st.length, newlen);
			return;
		}
	}
	prc2 = cos17_rkpvb_poke_user(st.data, kbuf, (size_t)newlen);
	if (prc2 && newlen != st.length) {
		int ol = st.length;

		cos17_rkpvb_poke_user(obj, &ol, sizeof(ol));
	}
	pr_info("RKPVB_DBG: hit#%d PATCHED old=%d new=%d prc1=%d prc2=%d\n", hno, st.length, newlen, prc1, prc2);
}

static void cos17_rkpvb_bp_handler(struct perf_event *bp,
				   struct perf_sample_data *data,
				   struct pt_regs *regs)
{
	cos17_rkpvb_patch_hit(regs);
	cos17_rkpvb_step_over(regs);
}

/* ---- ELF64 dynamic symbol VA resolver (process context) ---- */
struct cos17_rkpvb_load {
	u64 va;
	u64 off;
	u64 sz;
};

static DEFINE_MUTEX(cos17_rkpvb_resolve_lock);
static bool cos17_rkpvb_cache_valid;
static struct super_block *cos17_rkpvb_cache_sb;
static dev_t cos17_rkpvb_cache_dev;
static unsigned long cos17_rkpvb_cache_ino;
static loff_t cos17_rkpvb_cache_size;
static struct timespec64 cos17_rkpvb_cache_mtime;
static unsigned long cos17_rkpvb_cache_delta;

static bool cos17_rkpvb_ends_with_lib(const char *path, const char *name)
{
	size_t lp = strlen(path);
	size_t ln = strlen(name);

	if (ln + 1 > lp)
		return false;
	return path[lp - ln - 1] == '/' && !strcmp(path + lp - ln, name);
}

static struct file *cos17_rkpvb_find_lib(struct mm_struct *mm,
					 const char *name,
					 unsigned long *out_base)
{
	struct vm_area_struct *vma;
	struct file *cand = NULL;
	struct file *best = NULL;
	unsigned long base = 0;
	bool have_apex = false;
	char *buf;

	buf = kmalloc(512, GFP_KERNEL);
	if (!buf)
		return NULL;

	down_read(&mm->mmap_sem);
	for (vma = mm->mmap; vma; vma = vma->vm_next) {
		char *p;
		bool is_apex;

		if (!vma->vm_file || vma->vm_pgoff != 0)
			continue;
		p = d_path(&vma->vm_file->f_path, buf, 512);
		if (IS_ERR(p))
			continue;
		if (!cos17_rkpvb_ends_with_lib(p, name))
			continue;
		if (cand && have_apex)
			continue;
		is_apex = strstr(p, "conscrypt") != NULL;
		if (!cand || (!have_apex && is_apex)) {
			cand = vma->vm_file;
			base = vma->vm_start;
			have_apex = is_apex;
		}
	}
	if (cand) {
		best = get_file(cand);
		*out_base = base;
	}
	up_read(&mm->mmap_sem);

	kfree(buf);
	return best;
}

static int cos17_rkpvb_read_at(struct file *f, void *buf, size_t n, u64 off)
{
	loff_t pos = (loff_t)off;
	ssize_t r;

	if (pos < 0)
		return -EINVAL;
	r = kernel_read(f, buf, n, &pos);
	return (r == (ssize_t)n) ? 0 : -EIO;
}

static bool cos17_rkpvb_vaddr_to_off(const struct cos17_rkpvb_load *loads,
				     int nload, u64 va, u64 *out_off)
{
	int i;

	for (i = 0; i < nload; i++) {
		if (va >= loads[i].va && (va - loads[i].va) < loads[i].sz)
			return !check_add_overflow(loads[i].off, va - loads[i].va, out_off);
	}
	return false;
}

static u64 cos17_rkpvb_gnu_hash_nsyms(struct file *f, u64 gh_off, u64 fsize)
{
	u32 gh[4];
	u32 *buckets = NULL;
	u64 buckets_off, chains_off, max_b = 0, idx;
	u32 i;

	if (gh_off > fsize || fsize - gh_off < sizeof(gh))
		return 0;
	if (cos17_rkpvb_read_at(f, gh, sizeof(gh), gh_off))
		return 0;
	if (!gh[0] || gh[0] > 65536 || gh[2] > 65536)
		return 0;

	buckets_off = gh_off + sizeof(gh) + (u64)gh[2] * sizeof(u64);
	if (buckets_off > fsize || fsize - buckets_off < (u64)gh[0] * sizeof(u32))
		return 0;
	buckets = kvmalloc_array(gh[0], sizeof(u32), GFP_KERNEL);
	if (!buckets)
		return 0;
	if (cos17_rkpvb_read_at(f, buckets, (size_t)gh[0] * sizeof(u32), buckets_off)) {
		kvfree(buckets);
		return 0;
	}
	for (i = 0; i < gh[0]; i++) {
		if (buckets[i] > max_b)
			max_b = buckets[i];
	}
	kvfree(buckets);

	if (max_b < gh[1] || max_b >= COS17_RKPVB_MAX_SYMS)
		return 0;

	chains_off = buckets_off + (u64)gh[0] * sizeof(u32);
	idx = max_b;
	while (idx < COS17_RKPVB_MAX_SYMS) {
		u32 chain = 0;
		u64 coff = chains_off + (idx - gh[1]) * sizeof(u32);

		if (coff > fsize || fsize - coff < sizeof(u32))
			return 0;
		if (cos17_rkpvb_read_at(f, &chain, sizeof(chain), coff))
			return 0;
		if (chain & 1U)
			return idx + 1;
		idx++;
	}
	return 0;
}

static int cos17_rkpvb_elf_sym_delta(struct file *f, const char *sym,
				     unsigned long *out_delta)
{
	Elf64_Ehdr eh;
	Elf64_Phdr *ph = NULL;
	Elf64_Dyn *dyns = NULL;
	struct cos17_rkpvb_load loads[COS17_RKPVB_MAX_LOADS];
	unsigned char *symbuf = NULL;
	char *strbuf = NULL;
	u64 fsize, min_vaddr = ~0ULL;
	u64 dyn_off = 0, dyn_filesz = 0;
	u64 symtab_va = 0, strtab_va = 0, strsz = 0, syment = sizeof(Elf64_Sym);
	u64 hash_va = 0, gnu_hash_va = 0;
	u64 symtab_off = 0, strtab_off = 0, nsyms = 0, symtab_sz;
	int nload = 0, rc = -ENOENT;
	u64 i;
	loff_t raw_sz;

	raw_sz = i_size_read(file_inode(f));
	if (raw_sz <= (loff_t)sizeof(eh))
		return -EINVAL;
	fsize = (u64)raw_sz;
	if (cos17_rkpvb_read_at(f, &eh, sizeof(eh), 0))
		return -EIO;
	if (memcmp(eh.e_ident, ELFMAG, SELFMAG) ||
	    eh.e_ident[EI_CLASS] != ELFCLASS64 ||
	    eh.e_ident[EI_DATA] != ELFDATA2LSB ||
	    eh.e_phentsize != sizeof(Elf64_Phdr) ||
	    !eh.e_phnum || eh.e_phnum > 64)
		return -EINVAL;
	if (eh.e_phoff > fsize ||
	    fsize - eh.e_phoff < (u64)eh.e_phnum * sizeof(Elf64_Phdr))
		return -EINVAL;

	ph = kcalloc(eh.e_phnum, sizeof(Elf64_Phdr), GFP_KERNEL);
	if (!ph)
		return -ENOMEM;
	if (cos17_rkpvb_read_at(f, ph, (size_t)eh.e_phnum * sizeof(Elf64_Phdr), eh.e_phoff))
		goto out;

	for (i = 0; i < eh.e_phnum; i++) {
		if (ph[i].p_type == PT_LOAD) {
			if (ph[i].p_vaddr < min_vaddr)
				min_vaddr = ph[i].p_vaddr;
			if (nload < COS17_RKPVB_MAX_LOADS) {
				loads[nload].va = ph[i].p_vaddr;
				loads[nload].off = ph[i].p_offset;
				loads[nload].sz = ph[i].p_filesz;
				nload++;
			}
		} else if (ph[i].p_type == PT_DYNAMIC) {
			dyn_off = ph[i].p_offset;
			dyn_filesz = ph[i].p_filesz;
		}
	}
	if (!dyn_off || !dyn_filesz || dyn_filesz > (1UL << 20) ||
	    dyn_off > fsize || fsize - dyn_off < dyn_filesz)
		goto out;

	dyns = kvmalloc((size_t)dyn_filesz, GFP_KERNEL);
	if (!dyns) {
		rc = -ENOMEM;
		goto out;
	}
	if (cos17_rkpvb_read_at(f, dyns, (size_t)dyn_filesz, dyn_off))
		goto out;

	for (i = 0; i < dyn_filesz / sizeof(Elf64_Dyn); i++) {
		if (dyns[i].d_tag == DT_NULL)
			break;
		switch (dyns[i].d_tag) {
		case DT_SYMTAB:
			symtab_va = dyns[i].d_un.d_ptr;
			break;
		case DT_STRTAB:
			strtab_va = dyns[i].d_un.d_ptr;
			break;
		case DT_STRSZ:
			strsz = dyns[i].d_un.d_val;
			break;
		case DT_SYMENT:
			syment = dyns[i].d_un.d_val;
			break;
		case DT_HASH:
			hash_va = dyns[i].d_un.d_ptr;
			break;
		case DT_GNU_HASH:
			gnu_hash_va = dyns[i].d_un.d_ptr;
			break;
		}
	}

	if (!symtab_va || !strtab_va || !strsz ||
	    strsz > COS17_RKPVB_MAX_TABLE_BYTES ||
	    syment != sizeof(Elf64_Sym))
		goto out;
	if (!cos17_rkpvb_vaddr_to_off(loads, nload, symtab_va, &symtab_off) ||
	    !cos17_rkpvb_vaddr_to_off(loads, nload, strtab_va, &strtab_off))
		goto out;

	if (hash_va) {
		u64 hoff;
		u32 hhdr[2];

		if (cos17_rkpvb_vaddr_to_off(loads, nload, hash_va, &hoff) &&
		    hoff <= fsize && fsize - hoff >= sizeof(hhdr) &&
		    !cos17_rkpvb_read_at(f, hhdr, sizeof(hhdr), hoff))
			nsyms = hhdr[1];
	}
	if (!nsyms && gnu_hash_va) {
		u64 ghoff;

		if (cos17_rkpvb_vaddr_to_off(loads, nload, gnu_hash_va, &ghoff))
			nsyms = cos17_rkpvb_gnu_hash_nsyms(f, ghoff, fsize);
	}
	if (!nsyms && strtab_va > symtab_va)
		nsyms = (strtab_va - symtab_va) / syment;
	if (!nsyms || nsyms > COS17_RKPVB_MAX_SYMS)
		goto out;

	symtab_sz = nsyms * syment;
	if (symtab_sz > COS17_RKPVB_MAX_TABLE_BYTES ||
	    symtab_off > fsize || fsize - symtab_off < symtab_sz ||
	    strtab_off > fsize || fsize - strtab_off < strsz)
		goto out;

	symbuf = kvmalloc((size_t)symtab_sz, GFP_KERNEL);
	strbuf = kvmalloc((size_t)strsz + 1, GFP_KERNEL);
	if (!symbuf || !strbuf) {
		rc = -ENOMEM;
		goto out;
	}
	if (cos17_rkpvb_read_at(f, symbuf, (size_t)symtab_sz, symtab_off) ||
	    cos17_rkpvb_read_at(f, strbuf, (size_t)strsz, strtab_off))
		goto out;
	strbuf[strsz] = '\0';

	for (i = 0; i < nsyms; i++) {
		const Elf64_Sym *s = (const Elf64_Sym *)(symbuf + i * syment);

		if (!s->st_name || !s->st_value || s->st_name >= strsz)
			continue;
		if (!strcmp(strbuf + s->st_name, sym)) {
			u64 bias = (min_vaddr == ~0ULL) ? 0 : (min_vaddr & PAGE_MASK);

			if (s->st_value < bias)
				break;
			*out_delta = (unsigned long)(s->st_value - bias);
			rc = 0;
			break;
		}
	}

out:
	kvfree(strbuf);
	kvfree(symbuf);
	kvfree(dyns);
	kfree(ph);
	return rc;
}

static unsigned long cos17_rkpvb_resolve_va(struct mm_struct *mm)
{
	static const char * const lib_names[] = {
		"libcrypto.so",
		"libjavacrypto.so",
	};
	size_t h;

	for (h = 0; h < ARRAY_SIZE(lib_names); h++) {
		struct file *f;
		struct inode *ino;
		unsigned long base = 0, delta = 0, va;
		bool ok = false;

		f = cos17_rkpvb_find_lib(mm, lib_names[h], &base);
		if (!f)
			continue;
		ino = file_inode(f);

		mutex_lock(&cos17_rkpvb_resolve_lock);
		if (cos17_rkpvb_cache_valid &&
		    cos17_rkpvb_cache_sb == ino->i_sb &&
		    cos17_rkpvb_cache_dev == (ino->i_sb ? ino->i_sb->s_dev : 0) &&
		    cos17_rkpvb_cache_ino == ino->i_ino &&
		    cos17_rkpvb_cache_size == i_size_read(ino) &&
		    timespec64_equal(&cos17_rkpvb_cache_mtime, &ino->i_mtime)) {
			delta = cos17_rkpvb_cache_delta;
			ok = true;
		} else if (!cos17_rkpvb_elf_sym_delta(f, cos17_rkpvb_target_sym, &delta)) {
			cos17_rkpvb_cache_sb = ino->i_sb;
			cos17_rkpvb_cache_dev = ino->i_sb ? ino->i_sb->s_dev : 0;
			cos17_rkpvb_cache_ino = ino->i_ino;
			cos17_rkpvb_cache_size = i_size_read(ino);
			cos17_rkpvb_cache_mtime = ino->i_mtime;
			cos17_rkpvb_cache_delta = delta;
			cos17_rkpvb_cache_valid = true;
			ok = true;
		}
		mutex_unlock(&cos17_rkpvb_resolve_lock);
		fput(f);

		if (ok && !check_add_overflow(base, delta, &va)) {
			pr_info("RKPVB_DBG: resolve %s base=%lx delta=%lx va=%lx\n",
				lib_names[h], base, delta, va); /* TEMP_DIAG_REMOVE_AFTER_FIX */
			if ((va & 3UL) == 0 && cos17_rkpvb_user_range_ok(va, 4))
				return va;
		} else {
			pr_info("RKPVB_DBG: resolve %s fail ok=%d base=%lx delta=%lx\n",
				lib_names[h], ok, base, delta); /* TEMP_DIAG_REMOVE_AFTER_FIX */
		}
	}
	return 0;
}

/* ---- per-task hardware breakpoint arming & dead-task reaping ---- */
struct cos17_rkpvb_armed {
	struct list_head node;
	struct perf_event *bp;
	struct task_struct *task;
};

static LIST_HEAD(cos17_rkpvb_armed_list);
static DEFINE_MUTEX(cos17_rkpvb_armed_lock);
static int cos17_rkpvb_armed_count;

static void cos17_rkpvb_reap_work_fn(struct work_struct *work);
static DECLARE_DELAYED_WORK(cos17_rkpvb_reap_work, cos17_rkpvb_reap_work_fn);

static void cos17_rkpvb_arm_free_locked(struct cos17_rkpvb_armed *a)
{
	list_del(&a->node);
	if (cos17_rkpvb_armed_count > 0)
		cos17_rkpvb_armed_count--;
	if (a->bp)
		unregister_hw_breakpoint(a->bp);
	put_task_struct(a->task);
	kfree(a);
}

static void cos17_rkpvb_reap_dead(void)
{
	struct cos17_rkpvb_armed *a, *tmp;

	list_for_each_entry_safe(a, tmp, &cos17_rkpvb_armed_list, node) {
		if (a->task->exit_state || !pid_alive(a->task))
			cos17_rkpvb_arm_free_locked(a);
	}
}

static void cos17_rkpvb_reap_work_fn(struct work_struct *work)
{
	bool more;

	mutex_lock(&cos17_rkpvb_armed_lock);
	cos17_rkpvb_reap_dead();
	more = cos17_rkpvb_armed_count > 0;
	mutex_unlock(&cos17_rkpvb_armed_lock);

	if (more)
		schedule_delayed_work(&cos17_rkpvb_reap_work,
				      COS17_RKPVB_REAP_DELAY);
}

static bool cos17_rkpvb_is_armed_locked(struct task_struct *task)
{
	struct cos17_rkpvb_armed *it;

	list_for_each_entry(it, &cos17_rkpvb_armed_list, node) {
		if (it->task == task)
			return true;
	}
	return false;
}

static void cos17_rkpvb_arm_task(struct task_struct *task, unsigned long va)
{
	struct perf_event_attr attr;
	struct cos17_rkpvb_armed *a;
	struct perf_event *bp;
	bool keep = false;

	if (!va || (task->flags & PF_EXITING))
		return;

	mutex_lock(&cos17_rkpvb_armed_lock);
	cos17_rkpvb_reap_dead();
	if (cos17_rkpvb_is_armed_locked(task) ||
	    cos17_rkpvb_armed_count >= COS17_RKPVB_MAX_ARMED) {
		mutex_unlock(&cos17_rkpvb_armed_lock);
		return;
	}
	mutex_unlock(&cos17_rkpvb_armed_lock);

	a = kzalloc(sizeof(*a), GFP_KERNEL);
	if (!a)
		return;

	hw_breakpoint_init(&attr);
	attr.bp_addr = va;
	attr.bp_len = HW_BREAKPOINT_LEN_4;
	attr.bp_type = HW_BREAKPOINT_X;

	bp = register_user_hw_breakpoint(&attr, cos17_rkpvb_bp_handler, NULL, task);
	if (IS_ERR_OR_NULL(bp)) {
		pr_info("RKPVB_DBG: arm_task pid=%d err=%ld va=%lx\n",
			task->pid, IS_ERR(bp) ? PTR_ERR(bp) : 0L, va); /* TEMP_DIAG_REMOVE_AFTER_FIX */
		kfree(a);
		return;
	}

	get_task_struct(task);
	a->bp = bp;
	a->task = task;

	mutex_lock(&cos17_rkpvb_armed_lock);
	if (!cos17_rkpvb_is_armed_locked(task) &&
	    cos17_rkpvb_armed_count < COS17_RKPVB_MAX_ARMED) {
		list_add(&a->node, &cos17_rkpvb_armed_list);
		cos17_rkpvb_armed_count++;
		keep = true;
	}
	mutex_unlock(&cos17_rkpvb_armed_lock);

	if (keep) {
		pr_info("RKPVB_DBG: arm_task OK pid=%d tgid=%d va=%lx armed=%d\n",
			task->pid, task->tgid, va, cos17_rkpvb_armed_count); /* TEMP_DIAG_REMOVE_AFTER_FIX */
		schedule_delayed_work(&cos17_rkpvb_reap_work,
				      COS17_RKPVB_REAP_DELAY);
	} else {
		unregister_hw_breakpoint(bp);
		put_task_struct(task);
		kfree(a);
	}
}

static void cos17_rkpvb_arm_tw(struct callback_head *head)
{
	unsigned long va = 0;
	u64 born;
	char state;

	if (current->flags & PF_EXITING)
		goto out;

	born = cos17_rkpvb_proc_born(current);
	state = cos17_rkpvb_tgid_state(current->tgid, born, &va);
	if (state != 'Y') {
		char cmdline[sizeof(cos17_rkpvb_target_pkg)];
		int n;

		memset(cmdline, 0, sizeof(cmdline));
		n = get_cmdline(current, cmdline, sizeof(cmdline));
		pr_info("RKPVB_DBG: arm_tw pid=%d tgid=%d state=%d cmd_n=%d cmd='%.26s'\n",
			current->pid, current->tgid, state, n, cmdline); /* TEMP_DIAG_REMOVE_AFTER_FIX */
		if (n >= (int)(sizeof(cos17_rkpvb_target_pkg) - 1) &&
		    memcmp(cmdline, cos17_rkpvb_target_pkg,
			   sizeof(cos17_rkpvb_target_pkg)) == 0)
			cos17_rkpvb_set_tgid_state(current->tgid, born, 'Y');
	}
	if (!va) {
		struct mm_struct *mm = get_task_mm(current);

		if (mm) {
			va = cos17_rkpvb_resolve_va(mm);
			mmput(mm);
		}
		if (va)
			cos17_rkpvb_set_tgid_va(current->tgid, born, va);
	}
	if (!va) {
		pr_info("RKPVB_DBG: arm_tw pid=%d tgid=%d va=0\n",
			current->pid, current->tgid); /* TEMP_DIAG_REMOVE_AFTER_FIX */
		goto out;
	}

	cos17_rkpvb_arm_task(current, va);

	if (current->pid == current->tgid) {
		struct task_struct **siblings;

		siblings = kcalloc(COS17_RKPVB_SCAN_MAX, sizeof(*siblings), GFP_KERNEL);
		if (siblings) {
			struct task_struct *t;
			int n = 0, i;

			rcu_read_lock();
			for_each_thread(current, t) {
				if (t == current)
					continue;
				if (n >= COS17_RKPVB_SCAN_MAX)
					break;
				if (!refcount_inc_not_zero(&t->usage))
					continue;
				siblings[n++] = t;
			}
			rcu_read_unlock();

			for (i = 0; i < n; i++) {
				if (!(siblings[i]->flags & PF_EXITING))
					cos17_rkpvb_arm_task(siblings[i], va);
				put_task_struct(siblings[i]);
			}
			kfree(siblings);
		}
	}

out:
	kfree(head);
}

static void cos17_rkpvb_queue_arm(struct task_struct *task)
{
	struct callback_head *tw;

	tw = kzalloc(sizeof(*tw), GFP_ATOMIC);
	if (!tw)
		return;
	init_task_work(tw, cos17_rkpvb_arm_tw);
	if (task_work_add(task, tw, true))
		kfree(tw);
}

/* ---- tracepoints (atomic context) ---- */
static struct tracepoint *cos17_rkpvb_tp_rename_ptr;
static struct tracepoint *cos17_rkpvb_tp_fork_ptr;
static struct tracepoint *cos17_rkpvb_tp_exec_ptr;

static void cos17_rkpvb_tp_find(struct tracepoint *tp, void *priv)
{
	if (!strcmp(tp->name, "task_rename"))
		cos17_rkpvb_tp_rename_ptr = tp;
	else if (!strcmp(tp->name, "sched_process_fork"))
		cos17_rkpvb_tp_fork_ptr = tp;
	else if (!strcmp(tp->name, "sched_process_exec"))
		cos17_rkpvb_tp_exec_ptr = tp;
}

static void cos17_rkpvb_tp_exec(void *data, struct task_struct *p,
				pid_t old_pid, struct linux_binprm *bprm)
{
	cos17_rkpvb_clear_tgid(p->tgid, cos17_rkpvb_proc_born(p));
}

static void cos17_rkpvb_tp_rename(void *data, struct task_struct *task,
				  const char *comm)
{
	char cbuf[TASK_COMM_LEN];
	unsigned long va = 0;
	u64 born;
	char state;

	if (task != current || current->in_execve)
		return;
	if (!cos17_rkpvb_is_app_uid(current_uid()))
		return;
	if (strscpy(cbuf, comm, sizeof(cbuf)) < 0)
		cbuf[sizeof(cbuf) - 1] = '\0';
	if (!cos17_rkpvb_comm_match(cbuf))
		return;

	born = cos17_rkpvb_proc_born(current);
	state = cos17_rkpvb_tgid_state(current->tgid, born, &va);
	if (state && va)
		return;

	pr_info("RKPVB_DBG: tp_rename pid=%d tgid=%d uid=%u comm='%s'\n",
		current->pid, current->tgid, current_uid().val, cbuf); /* TEMP_DIAG_REMOVE_AFTER_FIX */
	cos17_rkpvb_set_tgid_state(current->tgid, born, 'U');
	cos17_rkpvb_queue_arm(current);
}

static void cos17_rkpvb_tp_fork(void *data, struct task_struct *parent,
				struct task_struct *child)
{
	if (child->tgid == child->pid)
		return;
	if (cos17_rkpvb_tgid_state(child->tgid, cos17_rkpvb_proc_born(child), NULL))
		cos17_rkpvb_queue_arm(child);
}

static int __init cos17_rkpvb_init(void)
{
	int ret;

	for_each_kernel_tracepoint(cos17_rkpvb_tp_find, NULL);
	pr_info("RKPVB_DBG: init rename=%pK fork=%pK exec=%pK\n",
		cos17_rkpvb_tp_rename_ptr, cos17_rkpvb_tp_fork_ptr,
		cos17_rkpvb_tp_exec_ptr); /* TEMP_DIAG_REMOVE_AFTER_FIX */
	if (!cos17_rkpvb_tp_rename_ptr || !cos17_rkpvb_tp_fork_ptr)
		return 0;

	ret = tracepoint_probe_register(cos17_rkpvb_tp_rename_ptr,
					(void *)cos17_rkpvb_tp_rename, NULL);
	if (ret) {
		pr_info("RKPVB_DBG: reg rename fail=%d\n", ret);
		return 0;
	}

	ret = tracepoint_probe_register(cos17_rkpvb_tp_fork_ptr,
					(void *)cos17_rkpvb_tp_fork, NULL);
	if (ret) {
		pr_info("RKPVB_DBG: reg fork fail=%d\n", ret);
		tracepoint_probe_unregister(cos17_rkpvb_tp_rename_ptr,
					    (void *)cos17_rkpvb_tp_rename, NULL);
		return 0;
	}
	if (cos17_rkpvb_tp_exec_ptr)
		tracepoint_probe_register(cos17_rkpvb_tp_exec_ptr,
					  (void *)cos17_rkpvb_tp_exec, NULL);
	pr_info("RKPVB_DBG: init OK\n");
	return 0;
}
late_initcall(cos17_rkpvb_init);

#endif /* CONFIG_ARM64 && CONFIG_HAVE_HW_BREAKPOINT && CONFIG_TRACEPOINTS */
'''
    with open(src_path, "w", encoding="utf-8") as f:
        f.write(driver_src)
    print(f"[PATCH] Installed built-in stealth RKP vb_state driver -> {src_path}")

    def _mk(txt: str) -> str:
        marker = "# COS17_RKPVB_BUILTIN"
        if marker in txt:
            return txt
        if not txt.endswith("\n"):
            txt += "\n"
        return txt + f"{marker}\nobj-y += cos17_rkpvb.o\n"

    patch_file(
        os.path.join(kroot, "drivers/misc/Makefile"),
        "wire built-in cos17_rkpvb.o into drivers/misc/Makefile",
        _mk,
    )

    def _hwbp(txt: str) -> str:
        marker = "/* COS17_HWBP_PRESET_STEP_FIX */"
        if marker in txt:
            return txt
        old = (
            "\tif (user_mode(regs)) {\n"
            "\t\tdebug_info->bps_disabled = 1;"
        )
        new = (
            "\tif (user_mode(regs)) {\n"
            f"\t\t{marker}\n"
            "\t\tif (debug_info->bps_disabled)\n"
            "\t\t\treturn 0;\n"
            "\t\tdebug_info->bps_disabled = 1;"
        )
        assert old in txt, "Anchor breakpoint_handler user_mode not found in arch/arm64/kernel/hw_breakpoint.c"
        return txt.replace(old, new, 1)

    patch_file(
        os.path.join(kroot, "arch/arm64/kernel/hw_breakpoint.c"),
        "avoid spurious suspended_step when custom bp handler already initiated single-step",
        _hwbp,
    )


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

    patch_driver_safety_fixes(args.kernel_root)
    patch_compiler_warning_fixes(args.kernel_root)
    patch_binder_freeze(args.kernel_root)
    if args.enable_ksu_susfs:
        patch_bakasu_54_compat(args.kernel_root)
        patch_susfs_proc_fd(args.kernel_root)
        patch_kallsyms_extra_hide(args.kernel_root)
        patch_cos17_rkpvb(args.kernel_root)
    if args.enable_nomount:
        patch_nomount_stealth(args.kernel_root)
    if args.enable_fgetpriority:
        patch_fgetpriority_stealth(args.kernel_root)
    if args.enable_bbg:
        patch_bbg_safety(args.kernel_root)
    if args.coloros17_mode:
        patch_uts_510(args.kernel_root, args.localversion)
        patch_coloros17_selinux_gate(args.kernel_root)
    if args.ram_vm_tuning:
        patch_ram_vm_zram(args.kernel_root)
    if args.strip_debug:
        patch_ikconfig_app_stealth(args.kernel_root)
        patch_proc_version_app_stealth(args.kernel_root)
    apply_defconfig_tweaks(args.kernel_root, args)


if __name__ == "__main__":
    main()
