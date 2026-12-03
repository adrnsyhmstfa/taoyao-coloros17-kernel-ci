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
        "IKCONFIG", "IKCONFIG_PROC",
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

    # Strip debug / profiler overhead (keep IKCONFIG_PROC=y for Android 17 system_server;
    # app-level stealth is enforced in kernel/configs.c via uid >= 10000 gate)
    if args.strip_debug:
        for opt in (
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


def patch_ksu_next_manual_hooks(kroot: str) -> None:
    """Apply exact KernelSU-Next v3.4.0-legacy manual hooks + Linux 5.4 path_umount backport."""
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

    # 3. drivers/input/input.c: ksu_handle_input_handle_event
    def _input(txt: str) -> str:
        if "ksu_handle_input_handle_event" in txt:
            return txt
        sig = "void input_event(struct input_dev *dev,"
        body = "if (is_event_supported(type, dev->evbit, EV_MAX)) {"
        assert sig in txt and body in txt, "Anchor missing in drivers/input/input.c"
        ext = (
            "#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "extern bool ksu_input_hook __read_mostly;\n"
            "extern int ksu_handle_input_handle_event(unsigned int *type,\n"
            "\t\t\t\t\t unsigned int *code, int *value);\n"
            "#endif\n\n"
        )
        call = (
            "#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "\tif (unlikely(ksu_input_hook))\n"
            "\t\tksu_handle_input_handle_event(&type, &code, &value);\n"
            "#endif\n\n\t"
        )
        txt = txt.replace(sig, ext + sig, 1)
        return txt.replace(body, call + body, 1)

    patch_file(os.path.join(kroot, "drivers/input/input.c"), "KSU-Next input hook", _input)

    # 4. fs/exec.c: ksu_handle_execveat_ksud + ksu_handle_execveat_sucompat
    def _exec(txt: str) -> str:
        if "ksu_handle_execveat_sucompat" in txt:
            return txt
        sig = "static int __do_execve_file(int fd, struct filename *filename,"
        body = "if (IS_ERR(filename))\n\t\treturn PTR_ERR(filename);"
        assert sig in txt and body in txt, "Anchor missing in fs/exec.c"
        ext = (
            "#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "extern bool ksu_execveat_hook __read_mostly;\n"
            "extern int ksu_handle_execveat_ksud(int *fd, struct filename **filename_ptr,\n"
            "\t\t\t\t    struct user_arg_ptr *argv,\n"
            "\t\t\t\t    struct user_arg_ptr *envp, int *flags);\n"
            "extern int ksu_handle_execveat_sucompat(int *fd, struct filename **filename_ptr,\n"
            "\t\t\t\t\tvoid *__never_use_argv,\n"
            "\t\t\t\t\tvoid *__never_use_envp,\n"
            "\t\t\t\t\tint *__never_use_flags);\n"
            "#endif\n\n"
        )
        call = (
            "\n\n#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "\tif (filename) {\n"
            "\t\tif (unlikely(ksu_execveat_hook))\n"
            "\t\t\tksu_handle_execveat_ksud(&fd, &filename, &argv, &envp, &flags);\n"
            "\t\tksu_handle_execveat_sucompat(&fd, &filename, NULL, NULL, &flags);\n"
            "\t}\n"
            "#endif"
        )
        txt = txt.replace(sig, ext + sig, 1)
        return txt.replace(body, body + call, 1)

    patch_file(os.path.join(kroot, "fs/exec.c"), "KSU-Next execveat hooks", _exec)

    # 5. fs/open.c: ksu_handle_faccessat
    def _open(txt: str) -> str:
        if "ksu_handle_faccessat" in txt:
            return txt
        sig = "long do_faccessat(int dfd, const char __user *filename, int mode)"
        body = "if (mode & ~S_IRWXO)"
        assert sig in txt and body in txt, "Anchor missing in fs/open.c"
        ext = (
            "#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "__attribute__((hot))\n"
            "extern int ksu_handle_faccessat(int *dfd, const char __user **filename_user,\n"
            "\t\t\t\tint *mode, int *flags);\n"
            "#endif\n\n"
        )
        call = (
            "#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "\tksu_handle_faccessat(&dfd, &filename, &mode, NULL);\n"
            "#endif\n\n\t"
        )
        txt = txt.replace(sig, ext + sig, 1)
        return txt.replace(body, call + body, 1)

    patch_file(os.path.join(kroot, "fs/open.c"), "KSU-Next faccessat hook", _open)

    # 6. fs/read_write.c: ksu_handle_vfs_read
    def _rw(txt: str) -> str:
        if "ksu_handle_vfs_read" in txt:
            return txt
        sig = "ssize_t vfs_read(struct file *file, char __user *buf, size_t count, loff_t *pos)"
        body = sig + "\n{\n\tssize_t ret;"
        assert body in txt, "Anchor missing in fs/read_write.c"
        ext = (
            "#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "extern bool ksu_init_rc_hook __read_mostly;\n"
            "extern int ksu_handle_vfs_read(struct file **file_ptr, char __user **buf_ptr,\n"
            "\t\t\t       size_t *count_ptr, loff_t **pos);\n"
            "#endif\n\n"
        )
        call = (
            "\n\n#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "\tif (unlikely(ksu_init_rc_hook))\n"
            "\t\tksu_handle_vfs_read(&file, &buf, &count, &pos);\n"
            "#endif"
        )
        return txt.replace(body, ext + body + call, 1)

    patch_file(os.path.join(kroot, "fs/read_write.c"), "KSU-Next vfs_read hook", _rw)

    # 7. fs/stat.c: ksu_handle_stat
    def _stat(txt: str) -> str:
        if "ksu_handle_stat" in txt:
            return txt
        sig = "int vfs_statx(int dfd, const char __user *filename, int flags,"
        body = "if ((flags & ~(AT_SYMLINK_NOFOLLOW | AT_NO_AUTOMOUNT |"
        assert sig in txt and body in txt, "Anchor missing in fs/stat.c"
        ext = (
            "#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "__attribute__((hot))\n"
            "extern int ksu_handle_stat(int *dfd, const char __user **filename_user,\n"
            "\t\t\t   int *flags);\n"
            "#endif\n\n"
        )
        call = (
            "#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "\tksu_handle_stat(&dfd, &filename, &flags);\n"
            "#endif\n\n\t"
        )
        txt = txt.replace(sig, ext + sig, 1)
        return txt.replace(body, call + body, 1)

    patch_file(os.path.join(kroot, "fs/stat.c"), "KSU-Next vfs_statx hook", _stat)

    # 8. kernel/reboot.c: ksu_handle_sys_reboot
    def _reboot(txt: str) -> str:
        if "ksu_handle_sys_reboot" in txt:
            return txt
        sig = "SYSCALL_DEFINE4(reboot, int, magic1, int, magic2, unsigned int, cmd,"
        body = "if (!ns_capable(pid_ns->user_ns, CAP_SYS_BOOT))"
        assert sig in txt and body in txt, "Anchor missing in kernel/reboot.c"
        ext = (
            "#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "extern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd,\n"
            "\t\t\t\t void __user **arg);\n"
            "#endif\n\n"
        )
        call = (
            "#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)\n"
            "\tksu_handle_sys_reboot(magic1, magic2, cmd, &arg);\n"
            "#endif\n\n\t"
        )
        txt = txt.replace(sig, ext + sig, 1)
        return txt.replace(body, call + body, 1)

    patch_file(os.path.join(kroot, "kernel/reboot.c"), "KSU-Next sys_reboot hook", _reboot)


def patch_ikconfig_app_stealth(kroot: str) -> None:
    """Keep /proc/config.gz working for Android system_server (uid < 10000) while blocking user/banking apps (uid >= 10000)."""
    def _configs(txt: str) -> str:
        if "/* COS17_STEALTH_IKCONFIG */" in txt:
            return txt
        inc_anchor = "#include <linux/uaccess.h>"
        fn_anchor = "return simple_read_from_buffer(buf, len, offset,"
        assert inc_anchor in txt and fn_anchor in txt, "Anchors missing in kernel/configs.c"
        if "#include <linux/cred.h>" not in txt:
            txt = txt.replace(inc_anchor, inc_anchor + "\n#include <linux/cred.h>", 1)
        gate = (
            "/* COS17_STEALTH_IKCONFIG */\n"
            "\tif (current_uid().val >= 10000)\n"
            "\t\treturn -EACCES;\n\n\t"
        )
        return txt.replace(fn_anchor, gate + fn_anchor, 1)

    patch_file(os.path.join(kroot, "kernel/configs.c"), "ikconfig app-UID stealth gate", _configs)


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

    if args.enable_ksu_susfs:
        patch_ksu_next_manual_hooks(args.kernel_root)
    if args.coloros17_mode:
        patch_uts_510(args.kernel_root, args.localversion)
        patch_coloros17_selinux_gate(args.kernel_root)
    if args.ram_vm_tuning:
        patch_ram_vm_zram(args.kernel_root)
    if args.strip_debug:
        patch_ikconfig_app_stealth(args.kernel_root)
    apply_defconfig_tweaks(args.kernel_root, args)


if __name__ == "__main__":
    main()
