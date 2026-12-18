"""Round 4 deep semantic kernel audit patches — Wave 4 (drivers/soc/qcom Part B)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 4 Wave 4 soc/qcom Part B fixes (41 compiled .o audited)."""
    # =========================================================================
    # 1. Altmode GLINK (drivers/soc/qcom/altmode-glink.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/altmode-glink.c",
        "/* COS17_R4_ALTMODE_GLINK_FIX */",
        "altmode-glink.c fix client UAF race, remove order, dev/of_node ref leaks",
        [
            (
                "static struct altmode_dev *to_altmode_device(struct device_node *amdev_node)\n"
                "{\n"
                "\tstruct platform_device *altmode_pdev;\n"
                "\n"
                "\taltmode_pdev = of_find_device_by_node(amdev_node);\n"
                "\tif (altmode_pdev)\n"
                "\t\treturn platform_get_drvdata(altmode_pdev);\n"
                "\n"
                "\treturn NULL;\n"
                "}\n",
                "static struct altmode_dev *to_altmode_device(struct device_node *amdev_node)\n"
                "{\n"
                "\tstruct platform_device *altmode_pdev;\n"
                "\tstruct altmode_dev *amdev = NULL; /* COS17_R4_ALTMODE_GLINK_FIX */\n"
                "\n"
                "\taltmode_pdev = of_find_device_by_node(amdev_node);\n"
                "\tif (altmode_pdev) {\n"
                "\t\tamdev = platform_get_drvdata(altmode_pdev);\n"
                "\t\tput_device(&altmode_pdev->dev);\n"
                "\t}\n"
                "\n"
                "\treturn amdev;\n"
                "}\n",
            ),
            (
                "\t\tnotify_node = kzalloc(sizeof(*notify_node), GFP_KERNEL);\n"
                "\t\tif (!notify_node) {\n"
                "\t\t\tmutex_unlock(&notify_lock);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n",
                "\t\tnotify_node = kzalloc(sizeof(*notify_node), GFP_KERNEL);\n"
                "\t\tif (!notify_node) {\n"
                "\t\t\tmutex_unlock(&notify_lock);\n"
                "\t\t\tof_node_put(amdev_node);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n",
            ),
            (
                "\tif (pargs.args_count != 1) {\n"
                "\t\tdev_err(client_dev, \"Error in port_index specification\\n\");\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n"
                "\n"
                "\tif (pargs.args[0] >= MAX_NUM_PORTS) {\n"
                "\t\tdev_err(client_dev, \"Invalid port_index: %d, max is %d\\n\",\n"
                "\t\t\t\tpargs.args[0], MAX_NUM_PORTS - 1);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
                "\tif (pargs.args_count != 1) {\n"
                "\t\tdev_err(client_dev, \"Error in port_index specification\\n\");\n"
                "\t\tof_node_put(pargs.np);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n"
                "\n"
                "\tif (pargs.args[0] >= MAX_NUM_PORTS) {\n"
                "\t\tdev_err(client_dev, \"Invalid port_index: %d, max is %d\\n\",\n"
                "\t\t\t\tpargs.args[0], MAX_NUM_PORTS - 1);\n"
                "\t\tof_node_put(pargs.np);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
            ),
            (
                "\tcancel_work_sync(&client->client_cb_work);\n"
                "\n"
                "\tmutex_lock(&amdev->client_lock);\n"
                "\tidr_remove(&amdev->client_idr, IDR_KEY(client));\n"
                "\n"
                "\tlist_for_each_entry_safe(pos, tmp, &amdev->client_list, c_node) {\n"
                "\t\tif (pos == client)\n"
                "\t\t\tlist_del(&pos->c_node);\n"
                "\t}\n"
                "\tmutex_unlock(&amdev->client_lock);\n",
                "\tmutex_lock(&amdev->client_lock);\n"
                "\tidr_remove(&amdev->client_idr, IDR_KEY(client));\n"
                "\n"
                "\tlist_for_each_entry_safe(pos, tmp, &amdev->client_list, c_node) {\n"
                "\t\tif (pos == client)\n"
                "\t\t\tlist_del(&pos->c_node);\n"
                "\t}\n"
                "\tmutex_unlock(&amdev->client_lock);\n"
                "\n"
                "\tcancel_work_sync(&client->client_cb_work);\n",
            ),
            (
                "\t\tmutex_lock(&amdev->client_lock);\n"
                "\t\tamclient = idr_find(&amdev->client_idr, IDR_KEY_GEN(svid,\n"
                "\t\t\t\t\tport_index));\n"
                "\t\tmutex_unlock(&amdev->client_lock);\n"
                "\n"
                "\t\tif (!amclient) {\n"
                "\t\t\taltmode_dbg(\"No client associated with SVID %#x port %u\\n\",\n"
                "\t\t\t\t\tsvid, port_index);\n"
                "\t\t\tamdev->ack_port_index = port_index;\n"
                "\t\t\tschedule_delayed_work(&amdev->send_pan_ack_work,\n"
                "\t\t\t\t\tmsecs_to_jiffies(20));\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\n"
                "\t\taltmode_dbg(\"Payload: %*ph\\n\", NOTIFY_PAYLOAD_SIZE,\n"
                "\t\t\t\tnotify_msg->payload);\n"
                "\n"
                "\t\tcancel_work_sync(&amclient->client_cb_work);\n"
                "\t\tmemcpy(&amclient->msg, notify_msg->payload,\n"
                "\t\t\t\tsizeof(amclient->msg));\n"
                "\t\tschedule_work(&amclient->client_cb_work);\n",
                "\t\tmutex_lock(&amdev->client_lock);\n"
                "\t\tamclient = idr_find(&amdev->client_idr, IDR_KEY_GEN(svid,\n"
                "\t\t\t\t\tport_index));\n"
                "\n"
                "\t\tif (!amclient) {\n"
                "\t\t\tmutex_unlock(&amdev->client_lock);\n"
                "\t\t\taltmode_dbg(\"No client associated with SVID %#x port %u\\n\",\n"
                "\t\t\t\t\tsvid, port_index);\n"
                "\t\t\tamdev->ack_port_index = port_index;\n"
                "\t\t\tschedule_delayed_work(&amdev->send_pan_ack_work,\n"
                "\t\t\t\t\tmsecs_to_jiffies(20));\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\n"
                "\t\taltmode_dbg(\"Payload: %*ph\\n\", NOTIFY_PAYLOAD_SIZE,\n"
                "\t\t\t\tnotify_msg->payload);\n"
                "\n"
                "\t\tmemcpy(&amclient->msg, notify_msg->payload,\n"
                "\t\t\t\tsizeof(amclient->msg));\n"
                "\t\tschedule_work(&amclient->client_cb_work);\n"
                "\t\tmutex_unlock(&amdev->client_lock);\n",
            ),
            (
                "\tdebugfs_remove_recursive(amdev->debugfs_dir);\n"
                "\n"
                "\tcancel_delayed_work_sync(&amdev->send_pan_en_work);\n"
                "\tcancel_delayed_work_sync(&amdev->send_pan_ack_work);\n"
                "\tidr_destroy(&amdev->client_idr);\n"
                "\tatomic_set(&amdev->pan_en_sent, 0);\n"
                "\n"
                "\tmutex_lock(&notify_lock);\n"
                "\tlist_for_each_entry_safe(npos, ntmp, &probe_notify_list, node) {\n"
                "\t\tof_node_put(npos->amdev_node);\n"
                "\t\tlist_del(&npos->node);\n"
                "\t\tkfree(npos);\n"
                "\t}\n"
                "\tmutex_unlock(&notify_lock);\n"
                "\n"
                "\tmutex_lock(&amdev->client_lock);\n"
                "\tlist_for_each_entry_safe(client, tmp, &amdev->client_list, c_node)\n"
                "\t\tlist_del(&client->c_node);\n"
                "\tmutex_unlock(&amdev->client_lock);\n"
                "\n"
                "\tipc_log_context_destroy(altmode_ipc_log);\n"
                "\taltmode_ipc_log = NULL;\n"
                "\n"
                "\trc = pmic_glink_unregister_client(amdev->pgclient);\n"
                "\tif (rc < 0)\n"
                "\t\tdev_err(amdev->dev, \"Error in pmic_glink de-registration: %d\\n\",\n"
                "\t\t\t\trc);\n",
                "\trc = pmic_glink_unregister_client(amdev->pgclient);\n"
                "\tif (rc < 0)\n"
                "\t\tdev_err(amdev->dev, \"Error in pmic_glink de-registration: %d\\n\",\n"
                "\t\t\t\trc);\n"
                "\n"
                "\tdebugfs_remove_recursive(amdev->debugfs_dir);\n"
                "\n"
                "\tcancel_delayed_work_sync(&amdev->send_pan_en_work);\n"
                "\tcancel_delayed_work_sync(&amdev->send_pan_ack_work);\n"
                "\tidr_destroy(&amdev->client_idr);\n"
                "\tatomic_set(&amdev->pan_en_sent, 0);\n"
                "\n"
                "\tmutex_lock(&notify_lock);\n"
                "\tlist_for_each_entry_safe(npos, ntmp, &probe_notify_list, node) {\n"
                "\t\tof_node_put(npos->amdev_node);\n"
                "\t\tlist_del(&npos->node);\n"
                "\t\tkfree(npos);\n"
                "\t}\n"
                "\tmutex_unlock(&notify_lock);\n"
                "\n"
                "\tmutex_lock(&amdev->client_lock);\n"
                "\tlist_for_each_entry_safe(client, tmp, &amdev->client_list, c_node)\n"
                "\t\tlist_del(&client->c_node);\n"
                "\tmutex_unlock(&amdev->client_lock);\n"
                "\n"
                "\tipc_log_context_destroy(altmode_ipc_log);\n"
                "\taltmode_ipc_log = NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 2. Boot Stats (drivers/soc/qcom/boot_stats.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/boot_stats.c",
        "/* COS17_R4_BOOT_STATS_FIX */",
        "boot_stats.c fix sysfs PAGE_SIZE overflow, init order race, sclk retry, missing arg, and leaks",
        [
            (
                "\twhile (loop_zero_count--) {\n"
                "\t\tt1 = readl_no_log(sclk_tick);\n"
                "\t\tdo {\n"
                "\t\t\tudelay(1);\n"
                "\t\t\tt2 = t1;\n"
                "\t\t\tt1 = readl_no_log(sclk_tick);\n"
                "\t\t} while ((t2 != t1) && --loop_count);\n"
                "\t\tif (!loop_count) {\n"
                "\t\t\tpr_err(\"boot_stats: SCLK  did not stabilize\\n\");\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tif (t1)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tudelay(tmp);\n"
                "\t}\n"
                "\tif (!loop_zero_count) {\n"
                "\t\tpr_err(\"boot_stats: SCLK reads zero\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\twhile (loop_zero_count-- > 0) { /* COS17_R4_BOOT_STATS_FIX */\n"
                "\t\tloop_count = 10;\n"
                "\t\tt1 = readl_no_log(sclk_tick);\n"
                "\t\tdo {\n"
                "\t\t\tudelay(1);\n"
                "\t\t\tt2 = t1;\n"
                "\t\t\tt1 = readl_no_log(sclk_tick);\n"
                "\t\t} while ((t2 != t1) && --loop_count);\n"
                "\t\tif (!loop_count) {\n"
                "\t\t\tpr_err(\"boot_stats: SCLK  did not stabilize\\n\");\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tif (t1)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tudelay(tmp);\n"
                "\t}\n"
                "\tif (!t1) {\n"
                "\t\tpr_err(\"boot_stats: SCLK reads zero\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\tbuf = kmalloc(BOOTKPI_BUF_SIZE, GFP_KERNEL);\n",
                "\tbuf = kzalloc(BOOTKPI_BUF_SIZE, GFP_KERNEL);\n",
            ),
            (
                "\trc = scnprintf(user_buffer, temp + 1, \"%s\\n\", buf);\n",
                "\trc = scnprintf(user_buffer, min_t(size_t, temp + 1, PAGE_SIZE), \"%s\\n\", buf);\n",
            ),
            (
                "err:\n"
                "\tkobject_del(bootkpi_obj);\n"
                "kobj_err:\n"
                "\tkfree(attr_grp);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int init_bootkpi(void)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tret = bootkpi_sysfs_init();\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tINIT_LIST_HEAD(&boot_marker_list.list);\n"
                "\tspin_lock_init(&boot_marker_list.slock);\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void exit_bootkpi(void)\n"
                "{\n"
                "\tboot_marker_cleanup();\n"
                "\tsysfs_remove_group(bootkpi_obj, attr_grp);\n"
                "\tkobject_del(bootkpi_obj);\n"
                "\tkfree(attr_grp);\n"
                "}\n",
                "err:\n"
                "\tkobject_put(bootkpi_obj);\n"
                "\tbootkpi_obj = NULL;\n"
                "kobj_err:\n"
                "\tkfree(attr_grp);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int init_bootkpi(void)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tINIT_LIST_HEAD(&boot_marker_list.list);\n"
                "\tspin_lock_init(&boot_marker_list.slock);\n"
                "\n"
                "\tret = bootkpi_sysfs_init();\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void exit_bootkpi(void)\n"
                "{\n"
                "\tboot_marker_cleanup();\n"
                "\tsysfs_remove_group(bootkpi_obj, attr_grp);\n"
                "\tkobject_put(bootkpi_obj);\n"
                "\tbootkpi_obj = NULL;\n"
                "\tkfree(attr_grp);\n"
                "}\n",
            ),
            (
                "err2:\n"
                "\tof_node_put(np_mpm2);\n"
                "err1:\n"
                "\tof_node_put(np_imem);\n"
                "\treturn -ENODEV;\n",
                "err2:\n"
                "\tof_node_put(np_mpm2);\n"
                "err1:\n"
                "\tif (boot_stats) {\n"
                "\t\tiounmap(boot_stats);\n"
                "\t\tboot_stats = NULL;\n"
                "\t}\n"
                "\tof_node_put(np_imem);\n"
                "\treturn -ENODEV;\n",
            ),
            (
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"boot_stats: BootKPI init failed %d\\n\");\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"boot_stats: BootKPI init failed %d\\n\", ret);\n"
                "\t\t\tiounmap(boot_stats);\n"
                "\t\t\tiounmap(mpm_counter_base);\n"
                "\t\t\tboot_stats = NULL;\n"
                "\t\t\tmpm_counter_base = NULL;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 3. Core Hang Detect (drivers/soc/qcom/core_hang_detect.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/core_hang_detect.c",
        "/* COS17_R4_CORE_HANG_FIX */",
        "core_hang_detect.c guard treg/creg CPU OOB read and put cpu_node ref",
        [
            (
                "\tfor_each_possible_cpu(cpu) {\n"
                "\t\tcpu_node = of_get_cpu_node(cpu, NULL);\n"
                "\t\tif (cpu_node != NULL) {\n"
                "\t\t\thang_det->threshold[cpu] = treg[cpu];\n"
                "\t\t\thang_det->config[cpu] = creg[cpu];\n"
                "\t\t\tcpu_count++;\n"
                "\t\t}\n"
                "\t}\n",
                "\tfor_each_possible_cpu(cpu) { /* COS17_R4_CORE_HANG_FIX */\n"
                "\t\tif (cpu >= num_regs)\n"
                "\t\t\tbreak;\n"
                "\t\tcpu_node = of_get_cpu_node(cpu, NULL);\n"
                "\t\tif (cpu_node != NULL) {\n"
                "\t\t\thang_det->threshold[cpu] = treg[cpu];\n"
                "\t\t\thang_det->config[cpu] = creg[cpu];\n"
                "\t\t\tcpu_count++;\n"
                "\t\t\tof_node_put(cpu_node);\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 4. Crypto QTI HWKM (drivers/soc/qcom/crypto-qti-hwkm.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/crypto-qti-hwkm.c",
        "/* COS17_R4_CRYPTO_HWKM_FIX */",
        "crypto-qti-hwkm.c zero-init cmds/rsps, bound wrapped key/raw secret memcpy, handle KDF/read errors & GP slot clear",
        [
            (
                "\tstruct hwkm_cmd cmd_unwrap;\n"
                "\tstruct hwkm_cmd cmd_kdf;\n"
                "\tstruct hwkm_rsp rsp_unwrap;\n"
                "\tstruct hwkm_rsp rsp_kdf;\n",
                "\tstruct hwkm_cmd cmd_unwrap = { 0 }; /* COS17_R4_CRYPTO_HWKM_FIX */\n"
                "\tstruct hwkm_cmd cmd_kdf = { 0 };\n"
                "\tstruct hwkm_rsp rsp_unwrap = { 0 };\n"
                "\tstruct hwkm_rsp rsp_kdf = { 0 };\n",
            ),
            (
                "\tif ((key->size) == KEY_WRAPPED_SIZE) {\n"
                "\t\tcmd_unwrap.unwrap.sz = key->size;\n"
                "\t\tmemcpy(cmd_unwrap.unwrap.wkb, key->raw,\n"
                "\t\t\t\tcmd_unwrap.unwrap.sz);\n"
                "\t} else {\n"
                "\t\tcmd_unwrap.unwrap.sz = (key->size) - RAW_SECRET_SIZE;\n"
                "\t\tmemcpy(cmd_unwrap.unwrap.wkb, (key->raw) + RAW_SECRET_SIZE,\n"
                "\t\t\t\tcmd_unwrap.unwrap.sz);\n"
                "\t}\n",
                "\tif ((key->size) == KEY_WRAPPED_SIZE) {\n"
                "\t\tcmd_unwrap.unwrap.sz = key->size;\n"
                "\t\tmemcpy(cmd_unwrap.unwrap.wkb, key->raw,\n"
                "\t\t\t\tcmd_unwrap.unwrap.sz);\n"
                "\t} else {\n"
                "\t\tif (key->size <= RAW_SECRET_SIZE ||\n"
                "\t\t    (key->size - RAW_SECRET_SIZE) > HWKM_MAX_BLOB_SIZE) {\n"
                "\t\t\tqti_hwkm_clocks(false);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tcmd_unwrap.unwrap.sz = (key->size) - RAW_SECRET_SIZE;\n"
                "\t\tmemcpy(cmd_unwrap.unwrap.wkb, (key->raw) + RAW_SECRET_SIZE,\n"
                "\t\t\t\tcmd_unwrap.unwrap.sz);\n"
                "\t}\n",
            ),
            (
                "\tif (err_clear && (err_clear != SLOT_EMPTY_ERROR)) {\n"
                "\t\tpr_err(\"%s: Error clearing ICE slot %d, err %d\\n\",\n"
                "\t\t\t__func__, KEYMANAGER_ICE_MAP_SLOT(slot), err_clear);\n"
                "\t\tqti_hwkm_clocks(false);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (err_clear && (err_clear != SLOT_EMPTY_ERROR)) {\n"
                "\t\tpr_err(\"%s: Error clearing ICE slot %d, err %d\\n\",\n"
                "\t\t\t__func__, KEYMANAGER_ICE_MAP_SLOT(slot), err_clear);\n"
                "\t\tcrypto_qti_hwkm_evict_slot(GP_KEYSLOT, false);\n"
                "\t\tqti_hwkm_clocks(false);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tstruct hwkm_cmd cmd_unwrap;\n"
                "\tstruct hwkm_cmd cmd_kdf;\n"
                "\tstruct hwkm_cmd cmd_read;\n"
                "\tstruct hwkm_rsp rsp_unwrap;\n"
                "\tstruct hwkm_rsp rsp_kdf;\n"
                "\tstruct hwkm_rsp rsp_read;\n",
                "\tstruct hwkm_cmd cmd_unwrap = { 0 };\n"
                "\tstruct hwkm_cmd cmd_kdf = { 0 };\n"
                "\tstruct hwkm_cmd cmd_read = { 0 };\n"
                "\tstruct hwkm_rsp rsp_unwrap = { 0 };\n"
                "\tstruct hwkm_rsp rsp_kdf = { 0 };\n"
                "\tstruct hwkm_rsp rsp_read = { 0 };\n",
            ),
            (
                "\tif (wrapped_key_size != KEY_WRAPPED_SIZE) {\n"
                "\t\tmemcpy(secret, wrapped_key, secret_size);\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (wrapped_key_size != KEY_WRAPPED_SIZE) {\n"
                "\t\tif (wrapped_key_size < secret_size)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tmemcpy(secret, wrapped_key, secret_size);\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\tif (err_clear && (err_clear != SLOT_EMPTY_ERROR)) {\n"
                "\t\tpr_err(\"%s: Error clearing raw secret slot %d, err %d\\n\",\n"
                "\t\t\t__func__, RAW_SECRET_KEYSLOT, err_clear);\n"
                "\t\tqti_hwkm_clocks(false);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (err_clear && (err_clear != SLOT_EMPTY_ERROR)) {\n"
                "\t\tpr_err(\"%s: Error clearing raw secret slot %d, err %d\\n\",\n"
                "\t\t\t__func__, RAW_SECRET_KEYSLOT, err_clear);\n"
                "\t\tcrypto_qti_hwkm_evict_slot(GP_KEYSLOT, false);\n"
                "\t\tqti_hwkm_clocks(false);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\terr_program = qti_hwkm_handle_cmd(&cmd_kdf, &rsp_kdf);\n"
                "\tif (err_program) {\n"
                "\t\tpr_err(\"%s: Error deriving secret %d, slot %d\\n\", __func__,\n"
                "\t\t\t\t\terr_program, RAW_SECRET_KEYSLOT);\n"
                "\t\terr_program = -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t//Read the KDF key for raw secret\n"
                "\tcmd_read.op = KEY_SLOT_RDWR;\n"
                "\tcmd_read.rdwr.slot = RAW_SECRET_KEYSLOT;\n"
                "\tcmd_read.rdwr.is_write = false;\n"
                "\terr_program = qti_hwkm_handle_cmd(&cmd_read, &rsp_read);\n"
                "\tif (err_program) {\n"
                "\t\tpr_err(\"%s: Error with key read %d\\n\", __func__, err_program);\n"
                "\t\terr_program = -EINVAL;\n"
                "\t}\n"
                "\tmemcpy(secret, rsp_read.rdwr.key, rsp_read.rdwr.sz);\n"
                "\n"
                "\terr_clear = crypto_qti_hwkm_evict_slot(GP_KEYSLOT, false);\n",
                "\terr_program = qti_hwkm_handle_cmd(&cmd_kdf, &rsp_kdf);\n"
                "\tif (err_program) {\n"
                "\t\tpr_err(\"%s: Error deriving secret %d, slot %d\\n\", __func__,\n"
                "\t\t\t\t\terr_program, RAW_SECRET_KEYSLOT);\n"
                "\t\terr_program = -EINVAL;\n"
                "\t\tgoto clear_slots;\n"
                "\t}\n"
                "\n"
                "\t//Read the KDF key for raw secret\n"
                "\tcmd_read.op = KEY_SLOT_RDWR;\n"
                "\tcmd_read.rdwr.slot = RAW_SECRET_KEYSLOT;\n"
                "\tcmd_read.rdwr.is_write = false;\n"
                "\terr_program = qti_hwkm_handle_cmd(&cmd_read, &rsp_read);\n"
                "\tif (err_program) {\n"
                "\t\tpr_err(\"%s: Error with key read %d\\n\", __func__, err_program);\n"
                "\t\terr_program = -EINVAL;\n"
                "\t\tgoto clear_slots;\n"
                "\t}\n"
                "\tif (rsp_read.rdwr.sz > secret_size ||\n"
                "\t    rsp_read.rdwr.sz > HWKM_MAX_KEY_SIZE) {\n"
                "\t\terr_program = -EINVAL;\n"
                "\t\tgoto clear_slots;\n"
                "\t}\n"
                "\tmemcpy(secret, rsp_read.rdwr.key, rsp_read.rdwr.sz);\n"
                "\n"
                "clear_slots:\n"
                "\terr_clear = crypto_qti_hwkm_evict_slot(GP_KEYSLOT, false);\n",
            ),
        ],
    )

    # =========================================================================
    # 5. DCC v2 (drivers/soc/qcom/dcc_v2.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/dcc_v2.c",
        "/* COS17_R4_DCC_V2_FIX */",
        "dcc_v2.c fix first_crc OOB MMIO, loop_cnt underflow, link reset, scnprintf, DT OOB, cti_trig & leaks",
        [
            (
                "\t\t\t} else {\n"
                "\t\t\t\tloop_start = true;\n"
                "\t\t\t\tloop_cnt = entry->loop_cnt - 1;\n"
                "\t\t\t\tloop_len = total_len;\n"
                "\t\t\t\tloop_off = sram_offset;\n"
                "\t\t\t}\n",
                "\t\t\t} else {\n"
                "\t\t\t\tif (!entry->loop_cnt) { /* COS17_R4_DCC_V2_FIX */\n"
                "\t\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\t\tgoto overstep;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tloop_start = true;\n"
                "\t\t\t\tloop_cnt = entry->loop_cnt - 1;\n"
                "\t\t\t\tloop_len = total_len;\n"
                "\t\t\t\tloop_off = sram_offset;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t\t\t/* Reset link and prev_off */\n"
                "\t\t\t\taddr = 0x00;\n"
                "\t\t\t\tprev_off = 0;\n"
                "\t\t\t\tprev_addr = addr;\n"
                "\t\t\t}\n",
                "\t\t\t\t/* Reset link and prev_off */\n"
                "\t\t\t\taddr = 0x00;\n"
                "\t\t\t\tlink = 0;\n"
                "\t\t\t\tprev_off = 0;\n"
                "\t\t\t\tprev_addr = addr;\n"
                "\t\t\t}\n",
            ),
            (
                "static void __dcc_first_crc(struct dcc_drvdata *drvdata)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\t/*\n"
                "\t * Need to send 2 triggers to DCC. First trigger sets CRC error status\n"
                "\t * bit. So need second trigger to reset this bit.\n"
                "\t */\n"
                "\tfor (i = 0; i < 2; i++) {\n"
                "\t\tif (!dcc_ready(drvdata))\n"
                "\t\t\tdev_err(drvdata->dev, \"DCC is not ready\\n\");\n"
                "\n"
                "\t\tdcc_writel(drvdata, 1,\n"
                "\t\t\t   DCC_LL_SW_TRIGGER(drvdata->curr_list));\n"
                "\t}\n"
                "\n"
                "\t/* Clear CRC error interrupt */\n"
                "\tdcc_writel(drvdata, BIT(1),\n"
                "\t\t   DCC_LL_INT_STATUS(drvdata->curr_list));\n"
                "}\n",
                "static void __dcc_first_crc(struct dcc_drvdata *drvdata, int list)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\t/*\n"
                "\t * Need to send 2 triggers to DCC. First trigger sets CRC error status\n"
                "\t * bit. So need second trigger to reset this bit.\n"
                "\t */\n"
                "\tfor (i = 0; i < 2; i++) {\n"
                "\t\tif (!dcc_ready(drvdata))\n"
                "\t\t\tdev_err(drvdata->dev, \"DCC is not ready\\n\");\n"
                "\n"
                "\t\tdcc_writel(drvdata, 1,\n"
                "\t\t\t   DCC_LL_SW_TRIGGER(list));\n"
                "\t}\n"
                "\n"
                "\t/* Clear CRC error interrupt */\n"
                "\tdcc_writel(drvdata, BIT(1),\n"
                "\t\t   DCC_LL_INT_STATUS(list));\n"
                "}\n",
            ),
            (
                "\t\t\tif (ret)\n"
                "\t\t\t\ttransaction_timeout =\n"
                "\t\t\t\t\t\tDEFAULT_TRANSACTION_TIMEOUT;\n",
                "\t\t\tif (ret) {\n"
                "\t\t\t\ttransaction_timeout =\n"
                "\t\t\t\t\t\tDEFAULT_TRANSACTION_TIMEOUT;\n"
                "\t\t\t\tret = 0;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t\t__dcc_first_crc(drvdata);\n",
                "\t\t\t__dcc_first_crc(drvdata, list);\n",
            ),
            (
                "\t\tcase DCC_READ_WRITE_TYPE:\n"
                "\t\t\tlen = snprintf(local_buf, 64,\n"
                "\t\t\t\t       \"Index: 0x%x, mask: 0x%x, val: 0x%x\\n\",\n"
                "\t\t\t\t       entry->index, entry->mask,\n"
                "\t\t\t\t       entry->write_val);\n"
                "\t\t\tbreak;\n"
                "\t\tcase DCC_LOOP_TYPE:\n"
                "\t\t\tlen = snprintf(local_buf, 64, \"Index: 0x%x, Loop: %d\\n\",\n"
                "\t\t\t\t       entry->index, entry->loop_cnt);\n"
                "\t\t\tbreak;\n"
                "\t\tcase DCC_WRITE_TYPE:\n"
                "\t\t\tlen = snprintf(local_buf, 64,\n"
                "\t\t\t\t       \"Write Index: 0x%x, Base: 0x%x, Offset: 0x%x, len: 0x%x APB: %d\\n\",\n"
                "\t\t\t\t       entry->index, entry->base,\n"
                "\t\t\t\t       entry->offset, entry->len,\n"
                "\t\t\t\t       entry->apb_bus);\n"
                "\t\t\tbreak;\n"
                "\t\tdefault:\n"
                "\t\t\tlen = snprintf(local_buf, 64,\n"
                "\t\t\t\t       \"Read Index: 0x%x, Base: 0x%x, Offset: 0x%x, len: 0x%x APB: %d\\n\",\n"
                "\t\t\t\t       entry->index, entry->base,\n"
                "\t\t\t\t       entry->offset, entry->len,\n"
                "\t\t\t\t       entry->apb_bus);\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((count + len) > PAGE_SIZE) {\n",
                "\t\tcase DCC_READ_WRITE_TYPE:\n"
                "\t\t\tlen = scnprintf(local_buf, sizeof(local_buf),\n"
                "\t\t\t\t       \"Index: 0x%x, mask: 0x%x, val: 0x%x\\n\",\n"
                "\t\t\t\t       entry->index, entry->mask,\n"
                "\t\t\t\t       entry->write_val);\n"
                "\t\t\tbreak;\n"
                "\t\tcase DCC_LOOP_TYPE:\n"
                "\t\t\tlen = scnprintf(local_buf, sizeof(local_buf), \"Index: 0x%x, Loop: %d\\n\",\n"
                "\t\t\t\t       entry->index, entry->loop_cnt);\n"
                "\t\t\tbreak;\n"
                "\t\tcase DCC_WRITE_TYPE:\n"
                "\t\t\tlen = scnprintf(local_buf, sizeof(local_buf),\n"
                "\t\t\t\t       \"Write Index: 0x%x, Base: 0x%x, Offset: 0x%x, len: 0x%x APB: %d\\n\",\n"
                "\t\t\t\t       entry->index, entry->base,\n"
                "\t\t\t\t       entry->offset, entry->len,\n"
                "\t\t\t\t       entry->apb_bus);\n"
                "\t\t\tbreak;\n"
                "\t\tdefault:\n"
                "\t\t\tlen = scnprintf(local_buf, sizeof(local_buf),\n"
                "\t\t\t\t       \"Read Index: 0x%x, Base: 0x%x, Offset: 0x%x, len: 0x%x APB: %d\\n\",\n"
                "\t\t\t\t       entry->index, entry->base,\n"
                "\t\t\t\t       entry->offset, entry->len,\n"
                "\t\t\t\t       entry->apb_bus);\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((count + len) >= PAGE_SIZE) {\n",
            ),
            (
                "\tif (val)\n"
                "\t\tdrvdata->cti_trig = 1;\n"
                "\telse\n"
                "\t\tdrvdata->cti_trig = 0;\n"
                "out:\n"
                "\tmutex_unlock(&drvdata->mutex);\n"
                "\treturn ret;\n",
                "\tif (val)\n"
                "\t\tdrvdata->cti_trig = 1;\n"
                "\telse\n"
                "\t\tdrvdata->cti_trig = 0;\n"
                "out:\n"
                "\tmutex_unlock(&drvdata->mutex);\n"
                "\treturn ret ? ret : size;\n",
            ),
            (
                "\tif (curr_link_list >= drvdata->nr_link_list) {\n"
                "\t\tdev_err(drvdata->dev, \"List configuration failed.\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tif (curr_link_list >= drvdata->nr_link_list) {\n"
                "\t\tdev_err(drvdata->dev, \"List configuration failed.\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\t\ti = 0;\n"
                "\t\twhile (i < len) {\n"
                "\t\t\tentry = be32_to_cpu(prop[i++]);\n",
                "\t\ti = 0;\n"
                "\t\twhile (i + 3 < len) {\n"
                "\t\t\tentry = be32_to_cpu(prop[i++]);\n",
            ),
            (
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(drvdata->dev,\n"
                "\t\t\t\t\"DCC link list config failed err:%d\\n\", ret);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(drvdata->dev,\n"
                "\t\t\t\t\"DCC link list config failed err:%d\\n\", ret);\n"
                "\t\t\tof_node_put(link_node);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "static int dcc_create_files(struct device *dev,\n"
                "\t\t\t    const struct device_attribute **attrs)\n"
                "{\n"
                "\tint ret = 0, i;\n"
                "\n"
                "\tfor (i = 0; attrs[i] != NULL; i++) {\n"
                "\t\tret = device_create_file(dev, attrs[i]);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(dev, \"DCC: Couldn't create sysfs attribute: %s\\n\",\n"
                "\t\t\t\tattrs[i]->attr.name);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n",
                "static void dcc_delete_files(struct device *dev,\n"
                "\t\t\t     const struct device_attribute **attrs)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tfor (i = 0; attrs[i] != NULL; i++)\n"
                "\t\tdevice_remove_file(dev, attrs[i]);\n"
                "}\n"
                "\n"
                "static int dcc_create_files(struct device *dev,\n"
                "\t\t\t    const struct device_attribute **attrs)\n"
                "{\n"
                "\tint ret = 0, i;\n"
                "\n"
                "\tfor (i = 0; attrs[i] != NULL; i++) {\n"
                "\t\tret = device_create_file(dev, attrs[i]);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(dev, \"DCC: Couldn't create sysfs attribute: %s\\n\",\n"
                "\t\t\t\tattrs[i]->attr.name);\n"
                "\t\t\twhile (i-- > 0)\n"
                "\t\t\t\tdevice_remove_file(dev, attrs[i]);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "\tret = dcc_create_files(dev, dcc_attrs);\n"
                "\tif (ret)\n"
                "\t\tgoto err;\n",
                "\tret = dcc_create_files(dev, dcc_attrs);\n"
                "\tif (ret) {\n"
                "\t\tdcc_sram_dev_exit(drvdata);\n"
                "\t\tgoto err;\n"
                "\t}\n",
            ),
            (
                "static int dcc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct dcc_drvdata *drvdata = platform_get_drvdata(pdev);\n"
                "\n"
                "\tdcc_sram_dev_exit(drvdata);\n",
                "static int dcc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct dcc_drvdata *drvdata = platform_get_drvdata(pdev);\n"
                "\n"
                "\tdcc_delete_files(&pdev->dev, dcc_attrs);\n"
                "\tdcc_sram_dev_exit(drvdata);\n",
            ),
        ],
    )

    # =========================================================================
    # 6. DDR Stats (drivers/soc/qcom/ddr_stats.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/ddr_stats.c",
        "/* COS17_R4_DDR_STATS_FIX */",
        "ddr_stats.c fix residency OOB, NULL ddr_pdata, MAX_MSG_LEN OOB, %pa crash, negative entry_count, and leaks",
        [
            (
                "#define MAX_MSG_LEN\t\t35\n",
                "#define MAX_MSG_LEN\t\t36 /* COS17_R4_DDR_STATS_FIX */\n",
            ),
            (
                "\t\tif (((name >> 8) & 0xFF) == 0x1) {\n"
                "\t\t\tdata[j].freq = name >> 16;\n"
                "\t\t\tdata[j].residency = stats_data[i].duration;\n"
                "\t\t\tif (++j > num)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tif (((name >> 8) & 0xFF) == 0x1) {\n"
                "\t\t\tif (j >= num)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tdata[j].freq = name >> 16;\n"
                "\t\t\tdata[j].residency = stats_data[i].duration;\n"
                "\t\t\tj++;\n"
                "\t\t}\n",
            ),
            (
                "int ddr_stats_get_ss_count(void)\n"
                "{\n"
                "\treturn ddr_pdata->read_ddr_vote ? MAX_DRV : -EOPNOTSUPP;\n"
                "}\n",
                "int ddr_stats_get_ss_count(void)\n"
                "{\n"
                "\tif (!ddr_pdata)\n"
                "\t\treturn -ENODEV;\n"
                "\treturn ddr_pdata->read_ddr_vote ? MAX_DRV : -EOPNOTSUPP;\n"
                "}\n",
            ),
            (
                "\tif (!ddr_pdata->read_ddr_vote)\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\n"
                "\tif (!vote_info || !(ss_count == MAX_DRV) || !ddr_pdata)\n"
                "\t\treturn -ENODEV;\n",
                "\tif (!ddr_pdata || !vote_info || ss_count != MAX_DRV)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (!ddr_pdata->read_ddr_vote)\n"
                "\t\treturn -EOPNOTSUPP;\n",
            ),
            (
                "\treturn sysfs_create_file(ddr_stats_kobj, &ddr_stats_ka->ka.attr);\n",
                "\t{\n"
                "\t\tint rc = sysfs_create_file(ddr_stats_kobj, &ddr_stats_ka->ka.attr);\n"
                "\n"
                "\t\tif (rc) {\n"
                "\t\t\tkobject_put(ddr_stats_kobj);\n"
                "\t\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t\t}\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\tif (!ddr_pdata->reg) {\n"
                "\t\tpr_err(\"ERROR could not ioremap start=%pa, len=%u\\n\",\n"
                "\t\t       phys_addr_base, phys_size);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tkey = readl_relaxed(ddr_pdata->reg + offsetof(struct ddr_stats_data, key));\n"
                "\tif (key != MAGIC_KEY1) {\n"
                "\t\tpr_err(\"Invalid key\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tddr_pdata->entry_count = readl_relaxed(ddr_pdata->reg + offsetof(struct ddr_stats_data,\n"
                "\t\t\t\t    entry_count));\n"
                "\tif (ddr_pdata->entry_count > MAX_NUM_MODES) {\n"
                "\t\tpr_err(\"Invalid entry count\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (!ddr_pdata->reg) {\n"
                "\t\tpr_err(\"ERROR could not ioremap start=%pa, len=%u\\n\",\n"
                "\t\t       &phys_addr_base, phys_size);\n"
                "\t\tddr_pdata = NULL;\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tkey = readl_relaxed(ddr_pdata->reg + offsetof(struct ddr_stats_data, key));\n"
                "\tif (key != MAGIC_KEY1) {\n"
                "\t\tpr_err(\"Invalid key\\n\");\n"
                "\t\tddr_pdata = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tddr_pdata->entry_count = readl_relaxed(ddr_pdata->reg + offsetof(struct ddr_stats_data,\n"
                "\t\t\t\t    entry_count));\n"
                "\tif (ddr_pdata->entry_count < 0 ||\n"
                "\t    ddr_pdata->entry_count > MAX_NUM_MODES) {\n"
                "\t\tpr_err(\"Invalid entry count\\n\");\n"
                "\t\tddr_pdata = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\treturn ddr_stats_create_sysfs(pdev, ddr_pdata);\n"
                "}\n"
                "\n"
                "static int ddr_stats_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct ddr_stats_kobj_attr *ddr_stats_ka;\n"
                "\n"
                "\tddr_stats_ka = (struct ddr_stats_kobj_attr *)\n"
                "\t\t\tplatform_get_drvdata(pdev);\n"
                "\n"
                "\tif (ddr_pdata->read_ddr_vote)\n"
                "\t\tmbox_free_channel(ddr_stats_ka->pd->stats_mbox_ch);\n"
                "\n"
                "\tsysfs_remove_file(ddr_stats_ka->kobj, &ddr_stats_ka->ka.attr);\n"
                "\tkobject_put(ddr_stats_ka->kobj);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\n"
                "\treturn 0;\n",
                "\t{\n"
                "\t\tint ret = ddr_stats_create_sysfs(pdev, ddr_pdata);\n"
                "\n"
                "\t\tif (ret) {\n"
                "\t\t\tif (ddr_pdata->read_ddr_vote)\n"
                "\t\t\t\tmbox_free_channel(ddr_pdata->stats_mbox_ch);\n"
                "\t\t\tddr_pdata = NULL;\n"
                "\t\t}\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "}\n"
                "\n"
                "static int ddr_stats_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct ddr_stats_kobj_attr *ddr_stats_ka;\n"
                "\n"
                "\tddr_stats_ka = (struct ddr_stats_kobj_attr *)\n"
                "\t\t\tplatform_get_drvdata(pdev);\n"
                "\n"
                "\tif (ddr_pdata && ddr_pdata->read_ddr_vote)\n"
                "\t\tmbox_free_channel(ddr_stats_ka->pd->stats_mbox_ch);\n"
                "\n"
                "\tsysfs_remove_file(ddr_stats_ka->kobj, &ddr_stats_ka->ka.attr);\n"
                "\tkobject_put(ddr_stats_ka->kobj);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tddr_pdata = NULL;\n"
                "\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 7. EUD (drivers/soc/qcom/eud.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/eud.c",
        "/* COS17_R4_EUD_FIX */",
        "eud.c fix uninit SCM val, IRQ-before-init race, ret==0 error, bitwise mask, and remove UAF",
        [
            (
                "static int check_eud_mode_mgr2(struct eud_chip *chip)\n"
                "{\n"
                "\tu32 val;\n"
                "\n"
                "\tqcom_scm_io_readl(chip->eud_mode_mgr2_phys_base, &val);\n"
                "\treturn val & BIT(0);\n"
                "}\n",
                "static int check_eud_mode_mgr2(struct eud_chip *chip)\n"
                "{\n"
                "\tu32 val = 0; /* COS17_R4_EUD_FIX */\n"
                "\n"
                "\tif (qcom_scm_io_readl(chip->eud_mode_mgr2_phys_base, &val))\n"
                "\t\treturn 0;\n"
                "\treturn val & BIT(0);\n"
                "}\n",
            ),
            (
                "\twritel_relaxed(~EUD_INT_TX | ~EUD_INT_RX,\n"
                "\t\t\tport->membase + EUD_REG_INT_STATUS_1);\n"
                "\t/* Ensure Register Writes Complete */\n"
                "\twmb();\n"
                "}\n"
                "\n"
                "static const char *eud_type",
                "\twritel_relaxed(~(EUD_INT_TX | EUD_INT_RX),\n"
                "\t\t\tport->membase + EUD_REG_INT_STATUS_1);\n"
                "\t/* Ensure Register Writes Complete */\n"
                "\twmb();\n"
                "}\n"
                "\n"
                "static const char *eud_type",
            ),
            (
                "\tport->type = PORT_EUD_UART;\n"
                "\twritel_relaxed(~EUD_INT_TX | ~EUD_INT_RX,\n"
                "\t\t\tport->membase + EUD_REG_INT_STATUS_1);\n",
                "\tport->type = PORT_EUD_UART;\n"
                "\twritel_relaxed(~(EUD_INT_TX | EUD_INT_RX),\n"
                "\t\t\tport->membase + EUD_REG_INT_STATUS_1);\n",
            ),
            (
                "\tret = devm_request_irq(&pdev->dev, chip->eud_irq, handle_eud_irq,\n"
                "\t\t\t\tIRQF_TRIGGER_HIGH, \"eud_irq\", chip);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(chip->dev, \"request failed for eud irq\\n\");\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdevice_init_wakeup(&pdev->dev, true);\n"
                "\tenable_irq_wake(chip->eud_irq);\n"
                "\n"
                "\tINIT_WORK(&chip->eud_work, eud_event_notifier);\n"
                "\n"
                "\tpdev->id = 0;\n"
                "\tport = &chip->port;\n"
                "\tport->line = pdev->id;\n"
                "\tport->type = PORT_EUD_UART;\n"
                "\tport->dev = chip->dev;\n"
                "\tport->fifosize = MAX_FIFO_SIZE;\n"
                "\tport->iotype = SERIAL_IO_MEM;\n"
                "\tport->flags = UPF_BOOT_AUTOCONF;\n"
                "\tport->membase = chip->eud_reg_base;\n"
                "\tport->irq = chip->eud_irq;\n"
                "\tport->ops = &eud_uart_ops;\n"
                "\n"
                "\t/*\n"
                "\t * Before enabling EUD, check for TCSR register\n"
                "\t * and if present, enable it.\n"
                "\t */\n"
                "\teud_tcsr_check_state = of_property_read_bool(\n"
                "\t\tpdev->dev.of_node, \"qcom,eud-tcsr-check-enable\");\n"
                "\n"
                "\tif (eud_tcsr_check_state) {\n"
                "\t\tres = platform_get_resource_byname(pdev, IORESOURCE_MEM,\n"
                "\t\t\t\t\t\"eud_tcsr_check_reg\");\n"
                "\t\tif (res) {\n"
                "\t\t\teud_tcsr_check = res->start;\n"
                "\t\t\tret = qcom_scm_io_writel(eud_tcsr_check,\n"
                "\t\t\t\t\tEUD_TCSR_ENABLE_BIT);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tdev_err(&pdev->dev,\n"
                "\t\t\t\t\"TCSR qcom_scm_io_writel failed with rc:%d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tdev_err(chip->dev,\n"
                "\t\t\t\t\"Failed to get resource for tcsr check!\\n\");\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (chip->secure_eud_en && check_eud_mode_mgr2(chip))\n"
                "\t\tenable = 1;\n"
                "\n"
                "\tret = of_property_read_u32(pdev->dev.of_node, \"interrupt-mask\",\n"
                "\t\t\t&chip->int_mask);\n"
                "\tif (ret)\n"
                "\t\tchip->int_mask = EUD_REG_INT1_EN_MASK;\n"
                "\n"
                "\tret = uart_add_one_port(&eud_uart_driver, port);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(chip->dev, \"failed to add uart port!\\n\");\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tINIT_WORK(&chip->eud_work, eud_event_notifier);\n"
                "\n"
                "\tpdev->id = 0;\n"
                "\tport = &chip->port;\n"
                "\tport->line = pdev->id;\n"
                "\tport->type = PORT_EUD_UART;\n"
                "\tport->dev = chip->dev;\n"
                "\tport->fifosize = MAX_FIFO_SIZE;\n"
                "\tport->iotype = SERIAL_IO_MEM;\n"
                "\tport->flags = UPF_BOOT_AUTOCONF;\n"
                "\tport->membase = chip->eud_reg_base;\n"
                "\tport->irq = chip->eud_irq;\n"
                "\tport->ops = &eud_uart_ops;\n"
                "\n"
                "\t/*\n"
                "\t * Before enabling EUD, check for TCSR register\n"
                "\t * and if present, enable it.\n"
                "\t */\n"
                "\teud_tcsr_check_state = of_property_read_bool(\n"
                "\t\tpdev->dev.of_node, \"qcom,eud-tcsr-check-enable\");\n"
                "\n"
                "\tif (eud_tcsr_check_state) {\n"
                "\t\tres = platform_get_resource_byname(pdev, IORESOURCE_MEM,\n"
                "\t\t\t\t\t\"eud_tcsr_check_reg\");\n"
                "\t\tif (res) {\n"
                "\t\t\teud_tcsr_check = res->start;\n"
                "\t\t\tret = qcom_scm_io_writel(eud_tcsr_check,\n"
                "\t\t\t\t\tEUD_TCSR_ENABLE_BIT);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tdev_err(&pdev->dev,\n"
                "\t\t\t\t\"TCSR qcom_scm_io_writel failed with rc:%d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tdev_err(chip->dev,\n"
                "\t\t\t\t\"Failed to get resource for tcsr check!\\n\");\n"
                "\t\t\tret = -ENODEV;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (chip->secure_eud_en && check_eud_mode_mgr2(chip))\n"
                "\t\tenable = 1;\n"
                "\n"
                "\tret = of_property_read_u32(pdev->dev.of_node, \"interrupt-mask\",\n"
                "\t\t\t&chip->int_mask);\n"
                "\tif (ret)\n"
                "\t\tchip->int_mask = EUD_REG_INT1_EN_MASK;\n"
                "\n"
                "\tret = uart_add_one_port(&eud_uart_driver, port);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(chip->dev, \"failed to add uart port!\\n\");\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tret = devm_request_irq(&pdev->dev, chip->eud_irq, handle_eud_irq,\n"
                "\t\t\t\tIRQF_TRIGGER_HIGH, \"eud_irq\", chip);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(chip->dev, \"request failed for eud irq\\n\");\n"
                "\t\tuart_remove_one_port(&eud_uart_driver, port);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdevice_init_wakeup(&pdev->dev, true);\n"
                "\tenable_irq_wake(chip->eud_irq);\n",
            ),
            (
                "\tif (chip->usb_psy)\n"
                "\t\tpower_supply_put(chip->usb_psy);\n"
                "\n"
                "\tuart_remove_one_port(&eud_uart_driver, port);\n"
                "\tdevice_init_wakeup(chip->dev, false);\n",
                "\teud_ready = false;\n"
                "\teud_private = NULL;\n"
                "\tdisable_irq_wake(chip->eud_irq);\n"
                "\tdevm_free_irq(&pdev->dev, chip->eud_irq, chip);\n"
                "\tcancel_work_sync(&chip->eud_work);\n"
                "\n"
                "\tif (chip->usb_psy)\n"
                "\t\tpower_supply_put(chip->usb_psy);\n"
                "\n"
                "\tuart_remove_one_port(&eud_uart_driver, port);\n"
                "\tdevice_init_wakeup(chip->dev, false);\n",
            ),
        ],
    )

    # =========================================================================
    # 8. FSA4480 I2C (drivers/soc/qcom/fsa4480-i2c.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/fsa4480-i2c.c",
        "/* COS17_R4_FSA4480_FIX */",
        "fsa4480-i2c.c fix NULL deref before check, probe notifier ordering, put_device & iio_ch leaks",
        [
            (
                "\tstruct device *dev;\n"
                "\tenum typec_accessory acc = ((struct ucsi_glink_constat_info *)ptr)->acc;\n"
                "\n"
                "\tif (!fsa_priv)\n"
                "\t\treturn -EINVAL;\n",
                "\tstruct device *dev;\n"
                "\tenum typec_accessory acc; /* COS17_R4_FSA4480_FIX */\n"
                "\n"
                "\tif (!fsa_priv || !ptr)\n"
                "\t\treturn -EINVAL;\n"
                "\tacc = ((struct ucsi_glink_constat_info *)ptr)->acc;\n",
            ),
            (
                "\tfsa_priv = (struct fsa4480_priv *)i2c_get_clientdata(client);\n"
                "\tif (!fsa_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = blocking_notifier_chain_register\n"
                "\t\t\t\t(&fsa_priv->fsa4480_notifier, nb);\n"
                "\tif (rc)\n"
                "\t\treturn rc;\n"
                "\n"
                "\t/*\n"
                "\t * as part of the init sequence check if there is a connected\n"
                "\t * USB C analog adapter\n"
                "\t */\n"
                "\tdev_dbg(fsa_priv->dev, \"%s: verify if USB adapter is already inserted\\n\",\n"
                "\t\t__func__);\n"
                "\trc = fsa4480_usbc_analog_setup_switches(fsa_priv);\n"
                "\tregmap_update_bits(fsa_priv->regmap, FSA4480_SWITCH_CONTROL, 0x07,\n"
                "\t\t\t   fsa_priv->switch_control);\n"
                "\treturn rc;\n",
                "\tfsa_priv = (struct fsa4480_priv *)i2c_get_clientdata(client);\n"
                "\tif (!fsa_priv) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc = blocking_notifier_chain_register\n"
                "\t\t\t\t(&fsa_priv->fsa4480_notifier, nb);\n"
                "\tif (rc) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * as part of the init sequence check if there is a connected\n"
                "\t * USB C analog adapter\n"
                "\t */\n"
                "\tdev_dbg(fsa_priv->dev, \"%s: verify if USB adapter is already inserted\\n\",\n"
                "\t\t__func__);\n"
                "\trc = fsa4480_usbc_analog_setup_switches(fsa_priv);\n"
                "\tregmap_update_bits(fsa_priv->regmap, FSA4480_SWITCH_CONTROL, 0x07,\n"
                "\t\t\t   fsa_priv->switch_control);\n"
                "\tput_device(&client->dev);\n"
                "\treturn rc;\n",
            ),
            (
                "\tfsa_priv = (struct fsa4480_priv *)i2c_get_clientdata(client);\n"
                "\tif (!fsa_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&fsa_priv->notification_lock);\n"
                "\n"
                "\tfsa4480_usbc_update_settings(fsa_priv, 0x18, 0xF8);\n"
                "\trc = blocking_notifier_chain_unregister\n"
                "\t\t\t\t(&fsa_priv->fsa4480_notifier, nb);\n"
                "\tmutex_unlock(&fsa_priv->notification_lock);\n"
                "\n"
                "\treturn rc;\n",
                "\tfsa_priv = (struct fsa4480_priv *)i2c_get_clientdata(client);\n"
                "\tif (!fsa_priv) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&fsa_priv->notification_lock);\n"
                "\n"
                "\tfsa4480_usbc_update_settings(fsa_priv, 0x18, 0xF8);\n"
                "\trc = blocking_notifier_chain_unregister\n"
                "\t\t\t\t(&fsa_priv->fsa4480_notifier, nb);\n"
                "\tmutex_unlock(&fsa_priv->notification_lock);\n"
                "\tput_device(&client->dev);\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\tfsa_priv = (struct fsa4480_priv *)i2c_get_clientdata(client);\n"
                "\tif (!fsa_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!fsa_priv->regmap)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tswitch (event) {\n"
                "\tcase FSA_MIC_GND_SWAP:\n"
                "\t\tregmap_read(fsa_priv->regmap, FSA4480_SWITCH_CONTROL,\n"
                "\t\t\t\t&fsa_priv->switch_control);\n"
                "\t\tif ((fsa_priv->switch_control & 0x07) == 0x07)\n"
                "\t\t\tfsa_priv->switch_control = 0x0;\n"
                "\t\telse\n"
                "\t\t\tfsa_priv->switch_control = 0x7;\n"
                "\t\tfsa4480_usbc_update_settings(fsa_priv, fsa_priv->switch_control,\n"
                "\t\t\t\t\t     0x9F);\n"
                "\t\tbreak;\n"
                "\tcase FSA_USBC_ORIENTATION_CC1:\n"
                "\t\tfsa4480_usbc_update_settings(fsa_priv, 0x18, 0xF8);\n"
                "\t\treturn fsa4480_validate_display_port_settings(fsa_priv);\n"
                "\tcase FSA_USBC_ORIENTATION_CC2:\n"
                "\t\tfsa4480_usbc_update_settings(fsa_priv, 0x78, 0xF8);\n"
                "\t\treturn fsa4480_validate_display_port_settings(fsa_priv);\n"
                "\tcase FSA_USBC_DISPLAYPORT_DISCONNECTED:\n"
                "\t\tfsa4480_usbc_update_settings(fsa_priv, 0x18, 0xF8);\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
                "\tfsa_priv = (struct fsa4480_priv *)i2c_get_clientdata(client);\n"
                "\tif (!fsa_priv || !fsa_priv->regmap) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t{\n"
                "\t\tint rc = 0;\n"
                "\n"
                "\t\tswitch (event) {\n"
                "\t\tcase FSA_MIC_GND_SWAP:\n"
                "\t\t\tregmap_read(fsa_priv->regmap, FSA4480_SWITCH_CONTROL,\n"
                "\t\t\t\t\t&fsa_priv->switch_control);\n"
                "\t\t\tif ((fsa_priv->switch_control & 0x07) == 0x07)\n"
                "\t\t\t\tfsa_priv->switch_control = 0x0;\n"
                "\t\t\telse\n"
                "\t\t\t\tfsa_priv->switch_control = 0x7;\n"
                "\t\t\tfsa4480_usbc_update_settings(fsa_priv, fsa_priv->switch_control,\n"
                "\t\t\t\t\t\t     0x9F);\n"
                "\t\t\tbreak;\n"
                "\t\tcase FSA_USBC_ORIENTATION_CC1:\n"
                "\t\t\tfsa4480_usbc_update_settings(fsa_priv, 0x18, 0xF8);\n"
                "\t\t\trc = fsa4480_validate_display_port_settings(fsa_priv);\n"
                "\t\t\tbreak;\n"
                "\t\tcase FSA_USBC_ORIENTATION_CC2:\n"
                "\t\t\tfsa4480_usbc_update_settings(fsa_priv, 0x78, 0xF8);\n"
                "\t\t\trc = fsa4480_validate_display_port_settings(fsa_priv);\n"
                "\t\t\tbreak;\n"
                "\t\tcase FSA_USBC_DISPLAYPORT_DISCONNECTED:\n"
                "\t\t\tfsa4480_usbc_update_settings(fsa_priv, 0x18, 0xF8);\n"
                "\t\t\tbreak;\n"
                "\t\tdefault:\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\t\tfsa_priv->use_powersupply = 0;\n"
                "\t\trc = register_ucsi_glink_notifier(&fsa_priv->nb);\n"
                "\t\tif (rc) {\n"
                "\t\t\tdev_err(fsa_priv->dev,\n"
                "\t\t\t  \"%s: ucsi glink notifier registration failed: %d\\n\",\n"
                "\t\t\t  __func__, rc);\n"
                "\t\t\tgoto err_data;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tfsa_priv->use_powersupply = 1;\n"
                "\t\tfsa_priv->usb_psy = power_supply_get_by_name(\"usb\");\n"
                "\t\tif (!fsa_priv->usb_psy) {\n"
                "\t\t\trc = -EPROBE_DEFER;\n"
                "\t\t\tdev_dbg(fsa_priv->dev,\n"
                "\t\t\t\t\"%s: could not get USB psy info: %d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\t\tgoto err_data;\n"
                "\t\t}\n"
                "\n"
                "\t\tfsa_priv->iio_ch = iio_channel_get(fsa_priv->dev, \"typec_mode\");\n"
                "\t\tif (IS_ERR_OR_NULL(fsa_priv->iio_ch)) { /* COS17_FSA4480_IS_ERR_FIX */\n"
                "\t\t\trc = fsa_priv->iio_ch ? PTR_ERR(fsa_priv->iio_ch) : -EINVAL;\n"
                "\t\t\tfsa_priv->iio_ch = NULL;\n"
                "\t\t\tdev_err(fsa_priv->dev,\n"
                "\t\t\t\t\"%s: iio_channel_get failed for typec_mode: %d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\t\tgoto err_supply;\n"
                "\t\t}\n"
                "\t\trc = power_supply_reg_notifier(&fsa_priv->nb);\n"
                "\t\tif (rc) {\n"
                "\t\t\tdev_err(fsa_priv->dev,\n"
                "\t\t\t\t\"%s: power supply reg failed: %d\\n\",\n"
                "\t\t\t__func__, rc);\n"
                "\t\t\tgoto err_supply;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&fsa_priv->notification_lock);\n"
                "\ti2c_set_clientdata(i2c, fsa_priv);\n"
                "\n"
                "\tINIT_WORK(&fsa_priv->usbc_analog_work,\n"
                "\t\t  fsa4480_usbc_analog_work_fn);\n"
                "\n"
                "\tfsa_priv->fsa4480_notifier.rwsem =\n"
                "\t\t(struct rw_semaphore)__RWSEM_INITIALIZER\n"
                "\t\t((fsa_priv->fsa4480_notifier).rwsem);\n"
                "\tfsa_priv->fsa4480_notifier.head = NULL;\n",
                "\t\tmutex_init(&fsa_priv->notification_lock);\n"
                "\t\ti2c_set_clientdata(i2c, fsa_priv);\n"
                "\t\tINIT_WORK(&fsa_priv->usbc_analog_work,\n"
                "\t\t\t  fsa4480_usbc_analog_work_fn);\n"
                "\t\tfsa_priv->fsa4480_notifier.rwsem =\n"
                "\t\t\t(struct rw_semaphore)__RWSEM_INITIALIZER\n"
                "\t\t\t((fsa_priv->fsa4480_notifier).rwsem);\n"
                "\t\tfsa_priv->fsa4480_notifier.head = NULL;\n"
                "\t\tfsa_priv->use_powersupply = 0;\n"
                "\t\trc = register_ucsi_glink_notifier(&fsa_priv->nb);\n"
                "\t\tif (rc) {\n"
                "\t\t\tdev_err(fsa_priv->dev,\n"
                "\t\t\t  \"%s: ucsi glink notifier registration failed: %d\\n\",\n"
                "\t\t\t  __func__, rc);\n"
                "\t\t\tgoto err_data;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tmutex_init(&fsa_priv->notification_lock);\n"
                "\t\ti2c_set_clientdata(i2c, fsa_priv);\n"
                "\t\tINIT_WORK(&fsa_priv->usbc_analog_work,\n"
                "\t\t\t  fsa4480_usbc_analog_work_fn);\n"
                "\t\tfsa_priv->fsa4480_notifier.rwsem =\n"
                "\t\t\t(struct rw_semaphore)__RWSEM_INITIALIZER\n"
                "\t\t\t((fsa_priv->fsa4480_notifier).rwsem);\n"
                "\t\tfsa_priv->fsa4480_notifier.head = NULL;\n"
                "\t\tfsa_priv->use_powersupply = 1;\n"
                "\t\tfsa_priv->usb_psy = power_supply_get_by_name(\"usb\");\n"
                "\t\tif (!fsa_priv->usb_psy) {\n"
                "\t\t\trc = -EPROBE_DEFER;\n"
                "\t\t\tdev_dbg(fsa_priv->dev,\n"
                "\t\t\t\t\"%s: could not get USB psy info: %d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\t\tgoto err_data;\n"
                "\t\t}\n"
                "\n"
                "\t\tfsa_priv->iio_ch = iio_channel_get(fsa_priv->dev, \"typec_mode\");\n"
                "\t\tif (IS_ERR_OR_NULL(fsa_priv->iio_ch)) { /* COS17_FSA4480_IS_ERR_FIX */\n"
                "\t\t\trc = fsa_priv->iio_ch ? PTR_ERR(fsa_priv->iio_ch) : -EINVAL;\n"
                "\t\t\tfsa_priv->iio_ch = NULL;\n"
                "\t\t\tdev_err(fsa_priv->dev,\n"
                "\t\t\t\t\"%s: iio_channel_get failed for typec_mode: %d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\t\tgoto err_supply;\n"
                "\t\t}\n"
                "\t\trc = power_supply_reg_notifier(&fsa_priv->nb);\n"
                "\t\tif (rc) {\n"
                "\t\t\tdev_err(fsa_priv->dev,\n"
                "\t\t\t\t\"%s: power supply reg failed: %d\\n\",\n"
                "\t\t\t__func__, rc);\n"
                "\t\t\tgoto err_supply;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "err_supply:\n"
                "\tpower_supply_put(fsa_priv->usb_psy);\n",
                "err_supply:\n"
                "\tif (fsa_priv->iio_ch)\n"
                "\t\tiio_channel_release(fsa_priv->iio_ch);\n"
                "\tpower_supply_put(fsa_priv->usb_psy);\n",
            ),
            (
                "\tif (fsa_priv->use_powersupply) {\n"
                "\t\t/* deregister from PMI */\n"
                "\t\tpower_supply_unreg_notifier(&fsa_priv->nb);\n"
                "\t\tpower_supply_put(fsa_priv->usb_psy);\n"
                "\t} else {\n",
                "\tif (fsa_priv->use_powersupply) {\n"
                "\t\t/* deregister from PMI */\n"
                "\t\tpower_supply_unreg_notifier(&fsa_priv->nb);\n"
                "\t\tif (fsa_priv->iio_ch)\n"
                "\t\t\tiio_channel_release(fsa_priv->iio_ch);\n"
                "\t\tpower_supply_put(fsa_priv->usb_psy);\n"
                "\t} else {\n",
            ),
        ],
    )

    # =========================================================================
    # 9. GLINK Pkt & Probe (glink_pkt.c, glink_probe.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/glink_pkt.c",
        "/* COS17_R4_GLINK_PKT_FIX */",
        "glink_pkt.c fix rpmsg_device_id sentinel OOB, inverted drv_registered, SSR NULL deref, ERR_PTR/chrdev cleanup",
        [
            (
                "\tstruct glink_pkt_device *gpdev = dev_get_drvdata(&rpdev->dev);\n"
                "\tunsigned long flags;\n"
                "\tstruct sk_buff *skb;\n"
                "\n"
                "\tskb = alloc_skb(len, GFP_ATOMIC);\n",
                "\tstruct glink_pkt_device *gpdev = dev_get_drvdata(&rpdev->dev); /* COS17_R4_GLINK_PKT_FIX */\n"
                "\tunsigned long flags;\n"
                "\tstruct sk_buff *skb;\n"
                "\n"
                "\tif (!gpdev || len < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tskb = alloc_skb(len, GFP_ATOMIC);\n",
            ),
            (
                "\tif (gpdev->drv_registered && gpdev->enable_ch_close) {\n"
                "\t\tunregister_rpmsg_driver(&gpdev->drv);\n"
                "\t\tgpdev->drv_registered = 0;\n"
                "\t}\n"
                "\tput_device(dev);\n",
                "\tif (refcount_read(&gpdev->refcount) <= 1 &&\n"
                "\t    gpdev->drv_registered && gpdev->enable_ch_close) {\n"
                "\t\tunregister_rpmsg_driver(&gpdev->drv);\n"
                "\t\tgpdev->drv_registered = 0;\n"
                "\t}\n"
                "\tput_device(dev);\n",
            ),
            (
                "\tif (!completion_done(&gpdev->ch_open)) {\n"
                "\t\tGLINK_PKT_ERR(\"%s channel in reset\\n\", gpdev->ch_name);\n"
                "\t\tmutex_unlock(&gpdev->lock);\n"
                "\t\treturn -ENETRESET;\n"
                "\t}\n",
                "\tif (!completion_done(&gpdev->ch_open) || !gpdev->rpdev) {\n"
                "\t\tGLINK_PKT_ERR(\"%s channel in reset\\n\", gpdev->ch_name);\n"
                "\t\tmutex_unlock(&gpdev->lock);\n"
                "\t\treturn -ENETRESET;\n"
                "\t}\n",
            ),
            (
                "\tmatch = devm_kzalloc(dev, sizeof(*match), GFP_KERNEL);\n",
                "\tmatch = devm_kcalloc(dev, 2, sizeof(*match), GFP_KERNEL);\n",
            ),
            (
                "\t\tGLINK_PKT_ERR(\"failed to parse dt ret:%d\\n\", ret);\n"
                "\t\tida_simple_remove(&glink_pkt_minor_ida, MINOR(dev->devt));\n",
                "\t\tGLINK_PKT_ERR(\"failed to parse dt ret:%d\\n\", ret);\n"
                "\t\tida_simple_remove(&glink_pkt_minor_ida, minor);\n",
            ),
            (
                "\tif (glink_pkt_init_rpmsg(gpdev)) {\n"
                "\t\tgpdev->drv_registered = 1;\n"
                "\t\tgoto free_dev;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "free_dev:\n"
                "\tput_device(dev);\n",
                "\tret = glink_pkt_init_rpmsg(gpdev);\n"
                "\tif (ret) {\n"
                "\t\tdevice_del(dev);\n"
                "\t\tgoto free_dev;\n"
                "\t}\n"
                "\tgpdev->drv_registered = 1;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "free_dev:\n"
                "\tput_device(dev);\n",
            ),
            (
                "static void glink_pkt_deinit(void)\n"
                "{\n"
                "\tclass_destroy(glink_pkt_class);\n"
                "\tunregister_chrdev_region(MAJOR(glink_pkt_major), num_glink_pkt_devs);\n"
                "}\n",
                "static void glink_pkt_deinit(void)\n"
                "{\n"
                "\tif (!IS_ERR_OR_NULL(glink_pkt_class)) {\n"
                "\t\tclass_destroy(glink_pkt_class);\n"
                "\t\tglink_pkt_class = NULL;\n"
                "\t}\n"
                "\tunregister_chrdev_region(glink_pkt_major, num_glink_pkt_devs);\n"
                "}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/glink_probe.c",
        "/* COS17_R4_GLINK_PROBE_FIX */",
        "glink_probe.c fix unknown transport NULL fn-ptr, remove/exit teardown UAF, and of_node ref",
        [
            (
                "\teinfo->dev = dev;\n"
                "\teinfo->node = np;\n",
                "\teinfo->dev = dev; /* COS17_R4_GLINK_PROBE_FIX */\n"
                "\teinfo->node = of_node_get(np);\n",
            ),
            (
                "\t} else if (!strcmp(transport, \"spss\")) {\n"
                "\t\teinfo->register_fn = glink_probe_spss_reg;\n"
                "\t\teinfo->unregister_fn = glink_probe_spss_unreg;\n"
                "\t}\n",
                "\t} else if (!strcmp(transport, \"spss\")) {\n"
                "\t\teinfo->register_fn = glink_probe_spss_reg;\n"
                "\t\teinfo->unregister_fn = glink_probe_spss_unreg;\n"
                "\t} else {\n"
                "\t\tGLINK_ERR(dev, \"%s unknown transport %s\\n\", einfo->ssr_label, transport);\n"
                "\t\tof_node_put(einfo->node);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto free_einfo;\n"
                "\t}\n",
            ),
            (
                "\tfor_each_available_child_of_node(pn, cn) {\n"
                "\t\tlist_for_each_entry_safe(einfo, tmp, &edge_infos, list) {\n"
                "\t\t\tsubsys_notif_unregister_notifier(einfo->notifier_handle,\n"
                "\t\t\t\t\t\t\t &einfo->nb);\n"
                "\t\t\tlist_del(&einfo->list);\n"
                "\t\t}\n"
                "\t}\n",
                "\t(void)pn;\n"
                "\t(void)cn;\n"
                "\tlist_for_each_entry_safe(einfo, tmp, &edge_infos, list) {\n"
                "\t\tsubsys_notif_unregister_notifier(einfo->notifier_handle,\n"
                "\t\t\t\t\t\t &einfo->nb);\n"
                "\t\tif (einfo->unregister_fn)\n"
                "\t\t\teinfo->unregister_fn(einfo);\n"
                "\t\tof_node_put(einfo->node);\n"
                "\t\tlist_del(&einfo->list);\n"
                "\t}\n",
            ),
            (
                "\tif (glink_ilc)\n"
                "\t\tipc_log_context_destroy(glink_ilc);\n"
                "\n"
                "\tplatform_driver_unregister(&glink_probe_driver);\n",
                "\tplatform_driver_unregister(&glink_probe_driver);\n"
                "\n"
                "\tif (glink_ilc) {\n"
                "\t\tipc_log_context_destroy(glink_ilc);\n"
                "\t\tglink_ilc = NULL;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 10. GuestVM Loader (drivers/soc/qcom/guestvm_loader.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/guestvm_loader.c",
        "/* COS17_R4_GUESTVM_LOADER_FIX */",
        "guestvm_loader.c fix nb_handler deref before cmd check and probe/remove ordering UAF",
        [
            (
                "\tstruct hh_rm_notif_vm_status_payload *vm_status_payload = data;\n"
                "\tu8 vm_status = vm_status_payload->vm_status;\n"
                "\tint ret;\n"
                "\n"
                "\tpriv = container_of(this, struct guestvm_loader_private, guestvm_nb);\n"
                "\n"
                "\tif (cmd != HH_RM_NOTIF_VM_STATUS)\n"
                "\t\treturn NOTIFY_DONE;\n",
                "\tstruct hh_rm_notif_vm_status_payload *vm_status_payload = data;\n"
                "\tu8 vm_status; /* COS17_R4_GUESTVM_LOADER_FIX */\n"
                "\tint ret;\n"
                "\n"
                "\tif (cmd != HH_RM_NOTIF_VM_STATUS || !data)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\n"
                "\tvm_status = vm_status_payload->vm_status;\n"
                "\tpriv = container_of(this, struct guestvm_loader_private, guestvm_nb);\n",
            ),
            (
                "\tret = kobject_init_and_add(&priv->vm_loader_kobj, &guestvm_kobj_type,\n"
                "\t\t\t\t   kernel_kobj, \"load_guestvm\");\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"sysfs create and add failed\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto error_return;\n"
                "\t}\n"
                "\n"
                "\tret = sysfs_create_group(&priv->vm_loader_kobj, &attr_group);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"sysfs create group failed %d\\n\", ret);\n"
                "\t\tgoto error_return;\n"
                "\t}\n"
                "\n"
                "\tinit_completion(&priv->vm_start);\n"
                "\tinit_completion(&isolation_done);\n"
                "\tpriv->guestvm_nb.notifier_call = guestvm_loader_nb_handler;\n"
                "\tret = hh_rm_register_notifier(&priv->guestvm_nb);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treserve_cpus_len = of_property_read_variable_u32_array(\n"
                "\t\t\t\t\tpdev->dev.of_node,\n"
                "\t\t\t\t\t\"qcom,reserved-cpus\",\n"
                "\t\t\t\t\treserve_cpus, 0, NUM_RESERVED_CPUS);\n"
                "\tfor (i = 0; i < reserve_cpus_len; i++)\n"
                "\t\tif (reserve_cpus[i] < num_possible_cpus())\n"
                "\t\t\tcpumask_set_cpu(reserve_cpus[i], &guestvm_reserve_cpus);\n"
                "\n"
                "\t/* Default to (4,5) as reserve cpus */\n"
                "\tif (reserve_cpus_len <= 0) {\n"
                "\t\tcpumask_set_cpu(4, &guestvm_reserve_cpus);\n"
                "\t\tcpumask_set_cpu(5, &guestvm_reserve_cpus);\n"
                "\t}\n"
                "\n"
                "\tret = of_property_read_u32(pdev->dev.of_node, \"qcom,unisolate-timeout-ms\",\n"
                "\t\t\t\t&guestvm_unisolate_timeout);\n"
                "\tif (ret)\n"
                "\t\tguestvm_unisolate_timeout = DEFAULT_UNISO_TIMEOUT_MS;\n"
                "\ttimer_setup(&guestvm_cpu_isolate_timer, guestvm_timer_callback, 0);\n"
                "\tpriv->vm_status = HH_RM_VM_STATUS_NO_STATE;\n"
                "\treturn 0;\n",
                "\tinit_completion(&priv->vm_start);\n"
                "\tinit_completion(&isolation_done);\n"
                "\treserve_cpus_len = of_property_read_variable_u32_array(\n"
                "\t\t\t\t\tpdev->dev.of_node,\n"
                "\t\t\t\t\t\"qcom,reserved-cpus\",\n"
                "\t\t\t\t\treserve_cpus, 0, NUM_RESERVED_CPUS);\n"
                "\tfor (i = 0; i < reserve_cpus_len; i++)\n"
                "\t\tif (reserve_cpus[i] < num_possible_cpus())\n"
                "\t\t\tcpumask_set_cpu(reserve_cpus[i], &guestvm_reserve_cpus);\n"
                "\n"
                "\t/* Default to (4,5) as reserve cpus */\n"
                "\tif (reserve_cpus_len <= 0) {\n"
                "\t\tcpumask_set_cpu(4, &guestvm_reserve_cpus);\n"
                "\t\tcpumask_set_cpu(5, &guestvm_reserve_cpus);\n"
                "\t}\n"
                "\n"
                "\tret = of_property_read_u32(pdev->dev.of_node, \"qcom,unisolate-timeout-ms\",\n"
                "\t\t\t\t&guestvm_unisolate_timeout);\n"
                "\tif (ret)\n"
                "\t\tguestvm_unisolate_timeout = DEFAULT_UNISO_TIMEOUT_MS;\n"
                "\ttimer_setup(&guestvm_cpu_isolate_timer, guestvm_timer_callback, 0);\n"
                "\tpriv->vm_status = HH_RM_VM_STATUS_NO_STATE;\n"
                "\n"
                "\tpriv->guestvm_nb.notifier_call = guestvm_loader_nb_handler;\n"
                "\tret = hh_rm_register_notifier(&priv->guestvm_nb);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tret = kobject_init_and_add(&priv->vm_loader_kobj, &guestvm_kobj_type,\n"
                "\t\t\t\t   kernel_kobj, \"load_guestvm\");\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"sysfs create and add failed\\n\");\n"
                "\t\thh_rm_unregister_notifier(&priv->guestvm_nb);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto error_return;\n"
                "\t}\n"
                "\n"
                "\tret = sysfs_create_group(&priv->vm_loader_kobj, &attr_group);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"sysfs create group failed %d\\n\", ret);\n"
                "\t\thh_rm_unregister_notifier(&priv->guestvm_nb);\n"
                "\t\tgoto error_return;\n"
                "\t}\n"
                "\treturn 0;\n",
            ),
            (
                "static int guestvm_loader_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct guestvm_loader_private *priv = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (priv->vm_loaded) {\n"
                "\t\tsubsystem_put(priv->vm_loaded);\n"
                "\t\tinit_completion(&priv->vm_start);\n"
                "\t}\n"
                "\n"
                "\tif (kobject_name(&priv->vm_loader_kobj) != NULL) {\n"
                "\t\tkobject_del(&priv->vm_loader_kobj);\n"
                "\t\tkobject_put(&priv->vm_loader_kobj);\n"
                "\n"
                "\t\tmemset(&priv->vm_loader_kobj, 0, sizeof(priv->vm_loader_kobj));\n"
                "\t}\n",
                "static int guestvm_loader_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct guestvm_loader_private *priv = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (kobject_name(&priv->vm_loader_kobj) != NULL) {\n"
                "\t\tsysfs_remove_group(&priv->vm_loader_kobj, &attr_group);\n"
                "\t\tkobject_del(&priv->vm_loader_kobj);\n"
                "\t\tkobject_put(&priv->vm_loader_kobj);\n"
                "\n"
                "\t\tmemset(&priv->vm_loader_kobj, 0, sizeof(priv->vm_loader_kobj));\n"
                "\t}\n"
                "\thh_rm_unregister_notifier(&priv->guestvm_nb);\n"
                "\tdel_timer_sync(&guestvm_cpu_isolate_timer);\n"
                "\tcancel_work_sync(&unisolation_work);\n"
                "\n"
                "\tif (priv->vm_loaded) {\n"
                "\t\tsubsystem_put(priv->vm_loaded);\n"
                "\t\tinit_completion(&priv->vm_start);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 11. HWKM (drivers/soc/qcom/hwkm.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/hwkm.c",
        "/* COS17_R4_HWKM_FIX */",
        "hwkm.c fix global retries race, stack/size bounds, km_device NULL/UAF, reverse_bytes underflow, clock/format leaks",
        [
            (
                "int retries;\n"
                "#define WAIT_UNTIL(cond)\t\t\t\\\n"
                "for (retries = 0; !(cond) && (retries < MAX_RETRIES); retries++)\n",
                "/* COS17_R4_HWKM_FIX */\n"
                "#define WAIT_UNTIL(cond)\t\t\t\\\n"
                "do {\t\t\t\t\t\t\\\n"
                "\tint __retries;\t\t\t\t\\\n"
                "\tfor (__retries = 0; !(cond) && (__retries < MAX_RETRIES); __retries++) \\\n"
                "\t\t;\t\t\t\t\\\n"
                "} while (0)\n",
            ),
            (
                "\t\terr = -1;\n"
                "\t\treturn -err;\n",
                "\t\terr = -EIO;\n"
                "\t\treturn err;\n",
            ),
            (
                "\tswitch (dest) {\n"
                "\tcase KM_MASTER:\n",
                "\tif (!km_device)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tswitch (dest) {\n"
                "\tcase KM_MASTER:\n",
            ),
            (
                "\tsize_t left = 0;\n"
                "\tsize_t right = 0;\n"
                "\n"
                "\tfor (left = 0, right = len - 1; left < right; left++, right--) {\n",
                "\tsize_t left = 0;\n"
                "\tsize_t right = 0;\n"
                "\n"
                "\tif (len < 2)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (left = 0, right = len - 1; left < right; left++, right--) {\n",
            ),
            (
                "\tpr_debug(\"%s: SYSTEM_KDF start\\n\", __func__);\n",
                "\tif (cmd_in->kdf.sz > HWKM_MAX_CTX_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_debug(\"%s: SYSTEM_KDF start\\n\", __func__);\n",
            ),
            (
                "\tif (cmd_in->rdwr.is_write) {\n"
                "\t\tserialize_policy(&policy, &cmd_in->rdwr.policy);\n",
                "\tif (cmd_in->rdwr.is_write) {\n"
                "\t\tif (cmd_in->rdwr.sz > HWKM_MAX_KEY_SIZE)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tserialize_policy(&policy, &cmd_in->rdwr.policy);\n",
            ),
            (
                "\tif (status) {\n"
                "\t\tpr_err(\"%s: Error running transaction %d\\n\", __func__, status);\n"
                "\t\treturn status;\n"
                "\t}\n"
                "\n"
                "\trsp_in->status = rsp[RESPONSE_ERR_IDX];\n"
                "\tif (rsp_in->status) {\n"
                "\t\tpr_err(\"%s: KEY_SLOT_RDWR error status 0x%x\\n\",\n"
                "\t\t\t\t__func__, rsp_in->status);\n"
                "\t\treturn rsp_in->status;\n"
                "\t}\n",
                "\tif (status) {\n"
                "\t\tpr_err(\"%s: Error running transaction %d\\n\", __func__, status);\n"
                "\t\tmemzero_explicit(cmd, sizeof(cmd));\n"
                "\t\treturn status;\n"
                "\t}\n"
                "\n"
                "\trsp_in->status = rsp[RESPONSE_ERR_IDX];\n"
                "\tif (rsp_in->status) {\n"
                "\t\tpr_err(\"%s: KEY_SLOT_RDWR error status 0x%x\\n\",\n"
                "\t\t\t\t__func__, rsp_in->status);\n"
                "\t\tmemzero_explicit(cmd, sizeof(cmd));\n"
                "\t\treturn rsp_in->status;\n"
                "\t}\n",
            ),
            (
                "\tret = of_property_read_u32_array(np, \"qcom,op-freq-hz\", clkfreq, len);\n"
                "\n"
                "\tINIT_LIST_HEAD(&hwkm_dev->clk_list_head);\n"
                "\n"
                "\tfor (i = 0; i < cnt; i++) {\n"
                "\t\tret = of_property_read_string_index(np,\n"
                "\t\t\t\"clock-names\", i, (const char **)&name);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto out;\n"
                "\n"
                "\t\tclki = devm_kzalloc(dev, sizeof(*clki), GFP_KERNEL);\n"
                "\t\tif (!clki) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tclki->max_freq = clkfreq[i];\n"
                "\t\tclki->name = kstrdup(name, GFP_KERNEL);\n"
                "\t\tlist_add_tail(&clki->list, &hwkm_dev->clk_list_head);\n",
                "\tret = of_property_read_u32_array(np, \"qcom,op-freq-hz\", clkfreq, len);\n"
                "\tif (ret)\n"
                "\t\tgoto out;\n"
                "\n"
                "\tINIT_LIST_HEAD(&hwkm_dev->clk_list_head);\n"
                "\n"
                "\tfor (i = 0; i < cnt; i++) {\n"
                "\t\tret = of_property_read_string_index(np,\n"
                "\t\t\t\"clock-names\", i, (const char **)&name);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto out;\n"
                "\n"
                "\t\tclki = devm_kzalloc(dev, sizeof(*clki), GFP_KERNEL);\n"
                "\t\tif (!clki) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tclki->max_freq = clkfreq[i];\n"
                "\t\tclki->name = devm_kstrdup(dev, name, GFP_KERNEL);\n"
                "\t\tif (!clki->name) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tlist_add_tail(&clki->list, &hwkm_dev->clk_list_head);\n",
            ),
            (
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(dev, \"Unable to %s HWKM clock\\n\",\n"
                "\t\t\t\tenable?\"enable\":\"disable\");\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(dev, \"Unable to %s HWKM clock\\n\",\n"
                "\t\t\t\tenable?\"enable\":\"disable\");\n"
                "\t\t\tif (enable) {\n"
                "\t\t\t\tstruct hwkm_clk_info *prev = clki;\n"
                "\n"
                "\t\t\t\tlist_for_each_entry_continue_reverse(prev, head, list)\n"
                "\t\t\t\t\tif (prev->name)\n"
                "\t\t\t\t\t\tclk_disable_unprepare(prev->clk);\n"
                "\t\t\t}\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
            ),
            (
                "int qti_hwkm_clocks(bool on)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tret = qti_hwkm_enable_disable_clocks(km_device, on);\n",
                "int qti_hwkm_clocks(bool on)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!km_device)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tret = qti_hwkm_enable_disable_clocks(km_device, on);\n",
            ),
            (
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: Error running commands\\n\", __func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: Error running commands %d\\n\", __func__, ret);\n"
                "\t\tqti_hwkm_disable_slave_receive_mode(km_device);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tif (!hwkm_slave_mmio_base) {\n"
                "\t\tpr_err(\"%s: HWKM ICE slave mmio invalid\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tkm_device->ice_base = hwkm_slave_mmio_base;\n",
                "\tif (!hwkm_slave_mmio_base || !km_device) {\n"
                "\t\tpr_err(\"%s: HWKM ICE slave mmio or device invalid\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tkm_device->ice_base = hwkm_slave_mmio_base;\n",
            ),
            (
                "static int qti_hwkm_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tkfree(km_device);\n"
                "\treturn 0;\n"
                "}\n",
                "static int qti_hwkm_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tkfree(km_device);\n"
                "\tkm_device = NULL;\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 12. Hyp Core Ctl (drivers/soc/qcom/hyp_core_ctl.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/hyp_core_ctl.c",
        "/* COS17_R4_HYP_CORE_CTL_FIX */",
        "hyp_core_ctl.c fix vcpu/cpumask OOB, strnchr 0x1 deref, timer/probe ordering, and stack init",
        [
            (
                "\tfor_each_cpu(i, &vcpu_adjust_mask) {\n"
                "\t\treplacement_cpu = cpumask_any(temp);\n"
                "\t\tcpumask_clear_cpu(replacement_cpu, temp);\n",
                "\tfor_each_cpu(i, &vcpu_adjust_mask) { /* COS17_R4_HYP_CORE_CTL_FIX */\n"
                "\t\treplacement_cpu = cpumask_any(temp);\n"
                "\t\tif (replacement_cpu >= nr_cpu_ids)\n"
                "\t\t\tbreak;\n"
                "\t\tcpumask_clear_cpu(replacement_cpu, temp);\n",
            ),
            (
                "\tif (!is_vcpu_info_populated) {\n"
                "\t\thh_cpumap[nr_vcpus].cap_id = cap_id;\n"
                "\t\thh_cpumap[nr_vcpus].pcpu = cpu_idx;\n"
                "\t\thh_cpumap[nr_vcpus].curr_pcpu = cpu_idx;\n",
                "\tif (!is_vcpu_info_populated) {\n"
                "\t\tif (nr_vcpus >= NR_CPUS || cpu_idx >= nr_cpu_ids)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\thh_cpumap[nr_vcpus].cap_id = cap_id;\n"
                "\t\thh_cpumap[nr_vcpus].pcpu = cpu_idx;\n"
                "\t\thh_cpumap[nr_vcpus].curr_pcpu = cpu_idx;\n",
            ),
            (
                "\tstruct hh_rm_notif_vm_status_payload *vm_status_payload = data;\n"
                "\tu8 vm_status = vm_status_payload->vm_status;\n"
                "\n"
                "\tif (cmd == HH_RM_NOTIF_VM_STATUS &&\n"
                "\t\t\tvm_status == HH_RM_VM_STATUS_RUNNING &&\n"
                "\t\t\t!is_vcpu_info_populated) {\n",
                "\tstruct hh_rm_notif_vm_status_payload *vm_status_payload = data;\n"
                "\tu8 vm_status;\n"
                "\n"
                "\tif (cmd != HH_RM_NOTIF_VM_STATUS || !data || !the_hcd)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tvm_status = vm_status_payload->vm_status;\n"
                "\tif (vm_status == HH_RM_VM_STATUS_RUNNING &&\n"
                "\t\t\t!is_vcpu_info_populated) {\n",
            ),
            (
                "\tvpmg_cap_id = cap_id;\n"
                "\tret = request_irq(virq_num, hh_susp_res_irq_handler, 0,\n"
                "\t\t\t\"hh_susp_res_irq\", NULL);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"%s: IRQ registration failed ret=%d\\n\", __func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\ttimer_setup(&hh_suspend_timer, hh_suspend_timer_callback, 0);\n",
                "\tvpmg_cap_id = cap_id;\n"
                "\ttimer_setup(&hh_suspend_timer, hh_suspend_timer_callback, 0);\n"
                "\tret = request_irq(virq_num, hh_susp_res_irq_handler, 0,\n"
                "\t\t\t\"hh_susp_res_irq\", NULL);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"%s: IRQ registration failed ret=%d\\n\", __func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\twhile ((cp = strpbrk(cp + 1, \" :\")))\n"
                "\t\tntokens++;\n"
                "\n"
                "\t/* CPU:value pair */\n"
                "\tif (!(ntokens % 2))\n"
                "\t\tgoto err_out;\n"
                "\n"
                "\tcp = buf;\n"
                "\tfor (i = 0; i < ntokens; i += 2) {\n"
                "\t\tif (sscanf(cp, \"%u:%u\", &cpu, &val) != 2)\n"
                "\t\t\tgoto err_out;\n"
                "\t\tif (cpu >= num_possible_cpus())\n"
                "\t\t\tgoto err_out;\n"
                "\n"
                "\t\tper_cpu(qos_min_freq, cpu) = val;\n"
                "\t\tcp = strnchr(cp, strlen(cp), ' ');\n"
                "\t\tcp++;\n"
                "\t}\n",
                "\tif (!count || !*cp)\n"
                "\t\tgoto err_out;\n"
                "\twhile ((cp = strpbrk(cp + 1, \" :\")))\n"
                "\t\tntokens++;\n"
                "\n"
                "\t/* CPU:value pair */\n"
                "\tif (!(ntokens % 2))\n"
                "\t\tgoto err_out;\n"
                "\n"
                "\tcp = buf;\n"
                "\tfor (i = 0; i < ntokens; i += 2) {\n"
                "\t\tif (sscanf(cp, \"%u:%u\", &cpu, &val) != 2)\n"
                "\t\t\tgoto err_out;\n"
                "\t\tif (cpu >= num_possible_cpus())\n"
                "\t\t\tgoto err_out;\n"
                "\n"
                "\t\tper_cpu(qos_min_freq, cpu) = val;\n"
                "\t\tcp = strnchr(cp, strlen(cp), ' ');\n"
                "\t\tif (!cp)\n"
                "\t\t\tbreak;\n"
                "\t\tcp++;\n"
                "\t}\n",
            ),
            (
                "\tchar kbuf[CPULIST_SZ];\n"
                "\tint ret;\n"
                "\tcpumask_t temp_mask;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tmutex_lock(&the_hcd->reservation_mutex);\n",
                "\tchar kbuf[CPULIST_SZ] = { 0 };\n"
                "\tint ret;\n"
                "\tcpumask_t temp_mask;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (*ppos != 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&the_hcd->reservation_mutex);\n",
            ),
            (
                "\tsched_setscheduler_nocheck(hcd->task, SCHED_FIFO, &param);\n"
                "\n"
                "\tret = sysfs_create_group(&cpu_subsys.dev_root->kobj,\n"
                "\t\t\t\t &hyp_core_ctl_attr_group);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"Fail to create sysfs files. ret=%d\\n\", ret);\n"
                "\t\tgoto stop_task;\n"
                "\t}\n"
                "\n"
                "\tcpuhp_setup_state_nocalls(CPUHP_AP_ONLINE_DYN,\n"
                "\t\t\t\t  \"qcom/hyp_core_ctl:online\",\n"
                "\t\t\t\t  hyp_core_ctl_hp_online, NULL);\n"
                "\n"
                "\tcpuhp_setup_state_nocalls(CPUHP_HYP_CORE_CTL_ISOLATION_DEAD,\n"
                "\t\t\t\t  \"qcom/hyp_core_ctl:dead\",\n"
                "\t\t\t\t  NULL, hyp_core_ctl_hp_offline);\n"
                "\n"
                "\tcpu_cooling_max_level_notifier_register(&hyp_core_ctl_nb);\n"
                "\thyp_core_ctl_debugfs_init();\n"
                "\n"
                "\tthe_hcd = hcd;\n"
                "\tinit_done = true;\n"
                "\treturn 0;\n"
                "\n"
                "stop_task:\n"
                "\tkthread_stop(hcd->task);\n",
                "\tsched_setscheduler_nocheck(hcd->task, SCHED_FIFO, &param);\n"
                "\tthe_hcd = hcd;\n"
                "\n"
                "\tret = sysfs_create_group(&cpu_subsys.dev_root->kobj,\n"
                "\t\t\t\t &hyp_core_ctl_attr_group);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"Fail to create sysfs files. ret=%d\\n\", ret);\n"
                "\t\tgoto stop_task;\n"
                "\t}\n"
                "\n"
                "\tcpuhp_setup_state_nocalls(CPUHP_AP_ONLINE_DYN,\n"
                "\t\t\t\t  \"qcom/hyp_core_ctl:online\",\n"
                "\t\t\t\t  hyp_core_ctl_hp_online, NULL);\n"
                "\n"
                "\tcpuhp_setup_state_nocalls(CPUHP_HYP_CORE_CTL_ISOLATION_DEAD,\n"
                "\t\t\t\t  \"qcom/hyp_core_ctl:dead\",\n"
                "\t\t\t\t  NULL, hyp_core_ctl_hp_offline);\n"
                "\n"
                "\tcpu_cooling_max_level_notifier_register(&hyp_core_ctl_nb);\n"
                "\thyp_core_ctl_debugfs_init();\n"
                "\n"
                "\tinit_done = true;\n"
                "\treturn 0;\n"
                "\n"
                "stop_task:\n"
                "\tthe_hcd = NULL;\n"
                "\tkthread_stop(hcd->task);\n",
            ),
        ],
    )

    # =========================================================================
    # 13. LLCC Perfmon (drivers/soc/qcom/llcc_perfmon.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/llcc_perfmon.c",
        "/* COS17_R4_LLCC_PERFMON_FIX */",
        "llcc_perfmon.c fix port OOB fn-ptr call, counter bounds/lock, hrtimer negative/clk balance, probe/remove order",
        [
            (
                "\tstruct clk *clock;\n"
                "};\n",
                "\tstruct clk *clock;\n"
                "\tbool started; /* COS17_R4_LLCC_PERFMON_FIX */\n"
                "};\n",
            ),
            (
                "\tperfmon_counter_dump(llcc_priv);\n"
                "\tfor (i = 0; i < llcc_priv->configured_cntrs - 1; i++) {\n",
                "\tmutex_lock(&llcc_priv->mutex);\n"
                "\tif (!llcc_priv->configured_cntrs) {\n"
                "\t\tmutex_unlock(&llcc_priv->mutex);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tperfmon_counter_dump(llcc_priv);\n"
                "\tfor (i = 0; i < llcc_priv->configured_cntrs - 1; i++) {\n",
            ),
            (
                "\tif (llcc_priv->expires)\n"
                "\t\thrtimer_forward_now(&llcc_priv->hrtimer, llcc_priv->expires);\n",
                "\tif (llcc_priv->expires)\n"
                "\t\thrtimer_forward_now(&llcc_priv->hrtimer, llcc_priv->expires);\n"
                "\tmutex_unlock(&llcc_priv->mutex);\n",
            ),
            (
                "\t\tif (j == (MAX_CNTR - end_cntrs))\n"
                "\t\t\tbreak;\n",
                "\t\tif (j + end_cntrs >= MAX_CNTR)\n"
                "\t\t\tbreak;\n",
            ),
            (
                "\t\tif (j == (llcc_priv->configured_cntrs - end_cntrs))\n"
                "\t\t\tbreak;\n",
                "\t\tif (llcc_priv->configured_cntrs < end_cntrs ||\n"
                "\t\t    j >= (llcc_priv->configured_cntrs - end_cntrs))\n"
                "\t\t\tbreak;\n",
            ),
            (
                "\t\tif (kstrtoul(token, 0, &port))\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tllcc_priv->filtered_ports |= 1 << port;\n"
                "\t\tport_ops = llcc_priv->port_ops[port];\n",
                "\t\tif (kstrtoul(token, 0, &port))\n"
                "\t\t\tbreak;\n"
                "\t\tif (port >= MAX_NUMBER_OF_PORTS || !llcc_priv->port_ops[port])\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tllcc_priv->filtered_ports |= 1U << port;\n"
                "\t\tport_ops = llcc_priv->port_ops[port];\n",
            ),
            (
                "\t\tif (kstrtoul(token, 0, &port))\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tllcc_priv->filtered_ports &= ~(1 << port);\n"
                "\t\tport_ops = llcc_priv->port_ops[port];\n",
                "\t\tif (kstrtoul(token, 0, &port))\n"
                "\t\t\tbreak;\n"
                "\t\tif (port >= MAX_NUMBER_OF_PORTS || !llcc_priv->port_ops[port])\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tllcc_priv->filtered_ports &= ~(1U << port);\n"
                "\t\tport_ops = llcc_priv->port_ops[port];\n",
            ),
            (
                "\t\tret = clk_prepare_enable(llcc_priv->clock);\n"
                "\t\tif (ret) {\n"
                "\t\t\tmutex_unlock(&llcc_priv->mutex);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\t\tif (llcc_priv->started) {\n"
                "\t\t\tmutex_unlock(&llcc_priv->mutex);\n"
                "\t\t\treturn count;\n"
                "\t\t}\n"
                "\t\tret = clk_prepare_enable(llcc_priv->clock);\n"
                "\t\tif (ret) {\n"
                "\t\t\tmutex_unlock(&llcc_priv->mutex);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tllcc_priv->started = true;\n",
            ),
            (
                "\tif (!start)\n"
                "\t\tclk_disable_unprepare(llcc_priv->clock);\n",
                "\tif (!start && llcc_priv->started) {\n"
                "\t\tclk_disable_unprepare(llcc_priv->clock);\n"
                "\t\tllcc_priv->started = false;\n"
                "\t}\n",
            ),
            (
                "\tif (kstrtos64(buf, 0, &llcc_priv->expires))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&llcc_priv->mutex);\n"
                "\tif (!llcc_priv->expires) {\n",
                "\t{\n"
                "\t\ts64 expires;\n"
                "\n"
                "\t\tif (kstrtos64(buf, 0, &expires) || expires < 0)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tmutex_lock(&llcc_priv->mutex);\n"
                "\t\tllcc_priv->expires = expires;\n"
                "\t}\n"
                "\tif (!llcc_priv->expires) {\n",
            ),
            (
                "\tllcc_priv->num_banks = (val & LB_CNT_MASK) >> LB_CNT_SHIFT;\n"
                "\tfor (val = 0; val < llcc_priv->num_banks; val++)\n"
                "\t\tllcc_priv->bank_off[val] = BANK_OFFSET * val;\n"
                "\n"
                "\tllcc_priv->version = REV_0;\n"
                "\tllcc_bcast_read(llcc_priv, LLCC_COMMON_HW_INFO, &val);\n"
                "\tif (val == LLCC_VERSION_1)\n"
                "\t\tllcc_priv->version = REV_1;\n"
                "\telse if (val == LLCC_VERSION_2)\n"
                "\t\tllcc_priv->version = REV_2;\n"
                "\n"
                "\tllcc_priv->clock = devm_clk_get(pdev->dev.parent, \"qdss_clk\");\n"
                "\tif (IS_ERR_OR_NULL(llcc_priv->clock)) {\n"
                "\t\tpr_err(\"failed to get clock node\\n\");\n"
                "\t\treturn PTR_ERR(llcc_priv->clock);\n"
                "\t}\n"
                "\n"
                "\tresult = sysfs_create_group(&pdev->dev.kobj, &llcc_perfmon_group);\n"
                "\tif (result) {\n"
                "\t\tpr_err(\"Unable to create sysfs group\\n\");\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&llcc_priv->mutex);\n"
                "\tplatform_set_drvdata(pdev, llcc_priv);\n"
                "\tllcc_register_event_port(llcc_priv, &feac_port_ops, EVENT_PORT_FEAC);\n"
                "\tllcc_register_event_port(llcc_priv, &ferc_port_ops, EVENT_PORT_FERC);\n"
                "\tllcc_register_event_port(llcc_priv, &fewc_port_ops, EVENT_PORT_FEWC);\n"
                "\tllcc_register_event_port(llcc_priv, &beac_port_ops, EVENT_PORT_BEAC);\n"
                "\tllcc_register_event_port(llcc_priv, &berc_port_ops, EVENT_PORT_BERC);\n"
                "\tllcc_register_event_port(llcc_priv, &trp_port_ops, EVENT_PORT_TRP);\n"
                "\tllcc_register_event_port(llcc_priv, &drp_port_ops, EVENT_PORT_DRP);\n"
                "\tllcc_register_event_port(llcc_priv, &pmgr_port_ops, EVENT_PORT_PMGR);\n"
                "\thrtimer_init(&llcc_priv->hrtimer, CLOCK_MONOTONIC, HRTIMER_MODE_REL);\n"
                "\tllcc_priv->hrtimer.function = llcc_perfmon_timer_handler;\n"
                "\tllcc_priv->expires = 0;\n"
                "\tpr_info(\"Revision %d, has %d memory controllers connected with LLCC\\n\",\n"
                "\t\t\tllcc_priv->version, llcc_priv->num_mc);\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int llcc_perfmon_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct llcc_perfmon_private *llcc_priv = platform_get_drvdata(pdev);\n"
                "\n"
                "\twhile (hrtimer_active(&llcc_priv->hrtimer))\n"
                "\t\thrtimer_cancel(&llcc_priv->hrtimer);\n"
                "\n"
                "\tmutex_destroy(&llcc_priv->mutex);\n"
                "\tsysfs_remove_group(&pdev->dev.kobj, &llcc_perfmon_group);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\treturn 0;\n",
                "\tllcc_priv->num_banks = (val & LB_CNT_MASK) >> LB_CNT_SHIFT;\n"
                "\tif (llcc_priv->num_banks > NUM_CHANNELS)\n"
                "\t\treturn -EINVAL;\n"
                "\tfor (val = 0; val < llcc_priv->num_banks; val++)\n"
                "\t\tllcc_priv->bank_off[val] = BANK_OFFSET * val;\n"
                "\n"
                "\tllcc_priv->version = REV_0;\n"
                "\tllcc_bcast_read(llcc_priv, LLCC_COMMON_HW_INFO, &val);\n"
                "\tif (val == LLCC_VERSION_1)\n"
                "\t\tllcc_priv->version = REV_1;\n"
                "\telse if (val == LLCC_VERSION_2)\n"
                "\t\tllcc_priv->version = REV_2;\n"
                "\n"
                "\tllcc_priv->clock = devm_clk_get(pdev->dev.parent, \"qdss_clk\");\n"
                "\tif (IS_ERR_OR_NULL(llcc_priv->clock)) {\n"
                "\t\tpr_err(\"failed to get clock node\\n\");\n"
                "\t\treturn llcc_priv->clock ? PTR_ERR(llcc_priv->clock) : -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&llcc_priv->mutex);\n"
                "\tplatform_set_drvdata(pdev, llcc_priv);\n"
                "\tllcc_register_event_port(llcc_priv, &feac_port_ops, EVENT_PORT_FEAC);\n"
                "\tllcc_register_event_port(llcc_priv, &ferc_port_ops, EVENT_PORT_FERC);\n"
                "\tllcc_register_event_port(llcc_priv, &fewc_port_ops, EVENT_PORT_FEWC);\n"
                "\tllcc_register_event_port(llcc_priv, &beac_port_ops, EVENT_PORT_BEAC);\n"
                "\tllcc_register_event_port(llcc_priv, &berc_port_ops, EVENT_PORT_BERC);\n"
                "\tllcc_register_event_port(llcc_priv, &trp_port_ops, EVENT_PORT_TRP);\n"
                "\tllcc_register_event_port(llcc_priv, &drp_port_ops, EVENT_PORT_DRP);\n"
                "\tllcc_register_event_port(llcc_priv, &pmgr_port_ops, EVENT_PORT_PMGR);\n"
                "\thrtimer_init(&llcc_priv->hrtimer, CLOCK_MONOTONIC, HRTIMER_MODE_REL);\n"
                "\tllcc_priv->hrtimer.function = llcc_perfmon_timer_handler;\n"
                "\tllcc_priv->expires = 0;\n"
                "\n"
                "\tresult = sysfs_create_group(&pdev->dev.kobj, &llcc_perfmon_group);\n"
                "\tif (result) {\n"
                "\t\tpr_err(\"Unable to create sysfs group\\n\");\n"
                "\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\tpr_info(\"Revision %d, has %d memory controllers connected with LLCC\\n\",\n"
                "\t\t\tllcc_priv->version, llcc_priv->num_mc);\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int llcc_perfmon_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct llcc_perfmon_private *llcc_priv = platform_get_drvdata(pdev);\n"
                "\n"
                "\tsysfs_remove_group(&pdev->dev.kobj, &llcc_perfmon_group);\n"
                "\twhile (hrtimer_active(&llcc_priv->hrtimer))\n"
                "\t\thrtimer_cancel(&llcc_priv->hrtimer);\n"
                "\tif (llcc_priv->started) {\n"
                "\t\tclk_disable_unprepare(llcc_priv->clock);\n"
                "\t\tllcc_priv->started = false;\n"
                "\t}\n"
                "\n"
                "\tmutex_destroy(&llcc_priv->mutex);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 14. Mem-Buf (drivers/soc/qcom/mem-buf.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/mem-buf.c",
        "/* COS17_R4_MEM_BUF_FIX */",
        "mem-buf.c fix kmemdup NULL/ERR_PTR, ALIGN wrap, txn init order, remove kthread UAF, and msg size check",
        [
            (
                "\tmutex_lock(&mem_buf_idr_mutex);\n"
                "\tret = idr_alloc_cyclic(&mem_buf_txn_idr, txn, 0, U16_MAX, GFP_KERNEL);\n"
                "\tmutex_unlock(&mem_buf_idr_mutex);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"%s: failed to allocate transaction id rc: %d\\n\",\n"
                "\t\t       __func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\ttxn->txn_id = ret;\n"
                "\tinit_completion(&txn->txn_done);\n"
                "\ttxn->resp_buf = resp_buf;\n",
                "\tinit_completion(&txn->txn_done); /* COS17_R4_MEM_BUF_FIX */\n"
                "\ttxn->resp_buf = resp_buf;\n"
                "\tmutex_lock(&mem_buf_idr_mutex);\n"
                "\tret = idr_alloc_cyclic(&mem_buf_txn_idr, txn, 0, U16_MAX, GFP_KERNEL);\n"
                "\tmutex_unlock(&mem_buf_idr_mutex);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"%s: failed to allocate transaction id rc: %d\\n\",\n"
                "\t\t       __func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\ttxn->txn_id = ret;\n",
            ),
            (
                "\t} else if ((hdr->msg_type == MEM_BUF_ALLOC_REQ ||\n"
                "\t\t    hdr->msg_type == MEM_BUF_ALLOC_RELINQUISH) &&\n"
                "\t\t   (mem_buf_capability & MEM_BUF_CAP_SUPPLIER)) {\n"
                "\t\trmt_msg = kmalloc(sizeof(*rmt_msg), GFP_KERNEL);\n",
                "\t} else if ((hdr->msg_type == MEM_BUF_ALLOC_REQ ||\n"
                "\t\t    hdr->msg_type == MEM_BUF_ALLOC_RELINQUISH) &&\n"
                "\t\t   (mem_buf_capability & MEM_BUF_CAP_SUPPLIER)) {\n"
                "\t\tif ((hdr->msg_type == MEM_BUF_ALLOC_REQ &&\n"
                "\t\t     size < sizeof(struct mem_buf_alloc_req)) ||\n"
                "\t\t    (hdr->msg_type == MEM_BUF_ALLOC_RELINQUISH &&\n"
                "\t\t     size < sizeof(struct mem_buf_alloc_relinquish))) {\n"
                "\t\t\tkfree(buf);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\trmt_msg = kmalloc(sizeof(*rmt_msg), GFP_KERNEL);\n",
            ),
            (
                "static void *mem_buf_retrieve_ion_mem_type_data(\n"
                "\t\t\t\t\tstruct mem_buf_ion_data *mem_type_data)\n"
                "{\n"
                "\tpr_debug(\"%s: ION heap ID: 0x%x\\n\", __func__, mem_type_data->heap_id);\n"
                "\treturn kmemdup(mem_type_data, sizeof(*mem_type_data), GFP_KERNEL);\n"
                "}\n",
                "static void *mem_buf_retrieve_ion_mem_type_data(\n"
                "\t\t\t\t\tstruct mem_buf_ion_data *mem_type_data)\n"
                "{\n"
                "\tvoid *dup;\n"
                "\n"
                "\tif (!mem_type_data)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\tpr_debug(\"%s: ION heap ID: 0x%x\\n\", __func__, mem_type_data->heap_id);\n"
                "\tdup = kmemdup(mem_type_data, sizeof(*mem_type_data), GFP_KERNEL);\n"
                "\treturn dup ? dup : ERR_PTR(-ENOMEM);\n"
                "}\n",
            ),
            (
                "\tmembuf->size = ALIGN(alloc_data->size, MEM_BUF_MHP_ALIGNMENT);\n",
                "\tmembuf->size = ALIGN(alloc_data->size, MEM_BUF_MHP_ALIGNMENT);\n"
                "\tif (!alloc_data->size || membuf->size < alloc_data->size) {\n"
                "\t\tkfree(membuf);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
            ),
            (
                "\thh_msgq_unregister(mem_buf_hh_msgq_hdl);\n"
                "\tmem_buf_hh_msgq_hdl = NULL;\n"
                "\tkthread_stop(mem_buf_msgq_recv_thr);\n"
                "\tmem_buf_msgq_recv_thr = NULL;\n",
                "\tkthread_stop(mem_buf_msgq_recv_thr);\n"
                "\tmem_buf_msgq_recv_thr = NULL;\n"
                "\thh_msgq_unregister(mem_buf_hh_msgq_hdl);\n"
                "\tmem_buf_hh_msgq_hdl = NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 15. Memory Dump v2 & Microdump (memory_dump_v2.c, microdump_collector.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/memory_dump_v2.c",
        "/* COS17_R4_MEM_DUMP_V2_FIX */",
        "memory_dump_v2.c fix wrong of_node_put, core_reg_num u32 wrap, drvdata order, dma_get_sgtable & of_node leaks",
        [
            (
                "\tu32 system_regs_input_index = SYSTEM_REGS_INPUT_INDEX +\n"
                "\t\t\tcore_reg_num * 2;\n"
                "\tu32 regdump_output_byte_offset = (system_regs_input_index + 1)\n"
                "\t\t\t* sizeof(uint32_t);\n"
                "\tstruct reg_dump_data *p;\n"
                "\tstruct cpuss_dump_data *cpudata = dev_get_drvdata(dev);\n"
                "\n"
                "\tmutex_lock(&cpudata->mutex);\n"
                "\n"
                "\tif (regdump_output_byte_offset >= cpudata->size ||\n"
                "\t\t\tregdump_output_byte_offset / sizeof(uint32_t)\n"
                "\t\t\t< system_regs_input_index + 1) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err;\n"
                "\t}\n",
                "\tu64 sys_idx64 = (u64)SYSTEM_REGS_INPUT_INDEX + (u64)core_reg_num * 2;\n"
                "\tu64 out_off64 = (sys_idx64 + 1) * sizeof(uint32_t); /* COS17_R4_MEM_DUMP_V2_FIX */\n"
                "\tu32 system_regs_input_index;\n"
                "\tu32 regdump_output_byte_offset;\n"
                "\tstruct reg_dump_data *p;\n"
                "\tstruct cpuss_dump_data *cpudata = dev_get_drvdata(dev);\n"
                "\n"
                "\tmutex_lock(&cpudata->mutex);\n"
                "\n"
                "\tif (out_off64 >= cpudata->size || out_off64 > U32_MAX ||\n"
                "\t    sys_idx64 < PERCORE_INDEX) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tsystem_regs_input_index = (u32)sys_idx64;\n"
                "\tregdump_output_byte_offset = (u32)out_off64;\n",
            ),
            (
                "\t\t\tlen = scnprintf(local_buf, 64, \"system registers:\\n\");\n"
                "\t\t\tif ((count + len) > PAGE_SIZE) {\n",
                "\t\t\tlen = scnprintf(local_buf, 64, \"system registers:\\n\");\n"
                "\t\t\tif ((count + len) >= PAGE_SIZE) {\n",
            ),
            (
                "\t\tif ((count + len) > PAGE_SIZE) {\n"
                "\t\t\tdev_err(dev, \"Couldn't write complete config\\n\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tstrlcat(buf, local_buf, PAGE_SIZE);\n"
                "\t\tcount += len;\n"
                "\t}\n",
                "\t\tif ((count + len) >= PAGE_SIZE) {\n"
                "\t\t\tdev_err(dev, \"Couldn't write complete config\\n\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tstrlcat(buf, local_buf, PAGE_SIZE);\n"
                "\t\tcount += len;\n"
                "\t}\n",
            ),
            (
                "\tmutex_init(&cpudata->mutex);\n"
                "\tret = register_dump_create_files(&pdev->dev,\n"
                "\t\t\tregister_dump_attrs);\n"
                "\tif (ret) {\n"
                "\t\tdevm_kfree(&pdev->dev, cpudata);\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tplatform_set_drvdata(pdev, cpudata);\n",
                "\tmutex_init(&cpudata->mutex);\n"
                "\tplatform_set_drvdata(pdev, cpudata);\n"
                "\tret = register_dump_create_files(&pdev->dev,\n"
                "\t\t\tregister_dump_attrs);\n"
                "\tif (ret) {\n"
                "\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t\tdevm_kfree(&pdev->dev, cpudata);\n"
                "\t\tgoto fail;\n"
                "\t}\n",
            ),
            (
                "\timem_base = of_iomap(np, 0);\n"
                "\tif (!imem_base) {\n"
                "\t\tpr_err(\"mem dump base table imem offset mapping failed\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\timem_base = of_iomap(np, 0);\n"
                "\tof_node_put(np);\n"
                "\tif (!imem_base) {\n"
                "\t\tpr_err(\"mem dump base table imem offset mapping failed\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\t\tret = of_reserved_mem_device_init_by_idx(dev,\n"
                "\t\t\t\tdev->of_node, 0);\n"
                "\t\tof_node_put(dev->of_node);\n",
                "\t\tret = of_reserved_mem_device_init_by_idx(dev,\n"
                "\t\t\t\tdev->of_node, 0);\n"
                "\t\tof_node_put(mem_node);\n",
            ),
            (
                "\tdma_get_sgtable(&pdev->dev, &mem_dump_sgt, dump_vaddr,\n"
                "\t\t\t\t\t\tdma_handle, total_size);\n"
                "\tphys_addr = page_to_phys(sg_page(mem_dump_sgt.sgl));\n"
                "\tsg_free_table(&mem_dump_sgt);\n",
                "\tret = dma_get_sgtable(&pdev->dev, &mem_dump_sgt, dump_vaddr,\n"
                "\t\t\t\t\t\tdma_handle, total_size);\n"
                "\tif (ret) {\n"
                "\t\tdma_free_coherent(&pdev->dev, total_size,\n"
                "\t\t\t\t  dump_vaddr, dma_handle);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tphys_addr = page_to_phys(sg_page(mem_dump_sgt.sgl));\n"
                "\tsg_free_table(&mem_dump_sgt);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/microdump_collector.c",
        "/* COS17_R4_MICRODUMP_FIX */",
        "microdump_collector.c check IS_ERR_OR_NULL on create_ramdump_device",
        [
            (
                "\tdrv->microdump_dev = create_ramdump_device(\"microdump_modem\", NULL);\n"
                "\tif (!drv->microdump_dev) {\n"
                "\t\tpr_err(\"%s: Unable to create a microdump_modem ramdump device\\n\"\n"
                "\t\t\t, __func__);\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto out_kfree;\n"
                "\t}\n",
                "\tdrv->microdump_dev = create_ramdump_device(\"microdump_modem\", NULL); /* COS17_R4_MICRODUMP_FIX */\n"
                "\tif (IS_ERR_OR_NULL(drv->microdump_dev)) {\n"
                "\t\tpr_err(\"%s: Unable to create a microdump_modem ramdump device\\n\"\n"
                "\t\t\t, __func__);\n"
                "\t\tret = drv->microdump_dev ? PTR_ERR(drv->microdump_dev) : -ENODEV;\n"
                "\t\tdrv->microdump_dev = NULL;\n"
                "\t\tgoto out_kfree;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 16. Minidump Log (drivers/soc/qcom/minidump_log.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/minidump_log.c",
        "/* COS17_R4_MINIDUMP_LOG_FIX */",
        "minidump_log.c fix vmalloc_to_page NULL, trace buffer race, regs_before_stop NULL, slab_owner lock/size overflow",
        [
            (
                "\tif (is_vmap_stack) {\n"
                "\t\tsp_page = vmalloc_to_page((const void *) sp);\n"
                "\t\tksp_entry->phys_addr = page_to_phys(sp_page);\n"
                "\t} else {\n",
                "\tif (is_vmap_stack) { /* COS17_R4_MINIDUMP_LOG_FIX */\n"
                "\t\tsp_page = vmalloc_to_page((const void *) sp);\n"
                "\t\tif (!sp_page)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tksp_entry->phys_addr = page_to_phys(sp_page);\n"
                "\t} else {\n",
            ),
            (
                "\tif (likely(is_vmap_stack)) {\n"
                "\t\tsp_page = vmalloc_to_page((const void *) sp);\n"
                "\t\tksp_entry->phys_addr = page_to_phys(sp_page);\n"
                "\t} else {\n",
                "\tif (likely(is_vmap_stack)) {\n"
                "\t\tsp_page = vmalloc_to_page((const void *) sp);\n"
                "\t\tif (!sp_page)\n"
                "\t\t\treturn;\n"
                "\t\tksp_entry->phys_addr = page_to_phys(sp_page);\n"
                "\t} else {\n",
            ),
            (
                "#ifdef CONFIG_QCOM_MINIDUMP_FTRACE\n"
                "void minidump_add_trace_event(char *buf, size_t size)\n"
                "{\n"
                "\tchar *addr;\n"
                "\n"
                "\tif (!READ_ONCE(md_ftrace_buf_addr) ||\n"
                "\t    (size > (size_t)MD_FTRACE_BUF_SIZE))\n"
                "\t\treturn;\n"
                "\n"
                "\tif ((md_ftrace_buf_current + size) > (size_t)MD_FTRACE_BUF_SIZE)\n"
                "\t\tmd_ftrace_buf_current = 0;\n"
                "\taddr = md_ftrace_buf_addr + md_ftrace_buf_current;\n"
                "\tmemcpy(addr, buf, size);\n"
                "\tmd_ftrace_buf_current += size;\n"
                "}\n",
                "#ifdef CONFIG_QCOM_MINIDUMP_FTRACE\n"
                "static DEFINE_RAW_SPINLOCK(md_ftrace_buf_lock);\n"
                "\n"
                "void minidump_add_trace_event(char *buf, size_t size)\n"
                "{\n"
                "\tunsigned long flags;\n"
                "\tchar *addr;\n"
                "\n"
                "\tif (!READ_ONCE(md_ftrace_buf_addr) ||\n"
                "\t    (size > (size_t)MD_FTRACE_BUF_SIZE))\n"
                "\t\treturn;\n"
                "\n"
                "\traw_spin_lock_irqsave(&md_ftrace_buf_lock, flags);\n"
                "\tif ((md_ftrace_buf_current + size) > (size_t)MD_FTRACE_BUF_SIZE)\n"
                "\t\tmd_ftrace_buf_current = 0;\n"
                "\taddr = md_ftrace_buf_addr + md_ftrace_buf_current;\n"
                "\tmemcpy(addr, buf, size);\n"
                "\tmd_ftrace_buf_current += size;\n"
                "\traw_spin_unlock_irqrestore(&md_ftrace_buf_lock, flags);\n"
                "}\n",
            ),
            (
                "\tunsigned long ipi_stop_addr = kallsyms_lookup_name(\"regs_before_stop\");\n"
                "\tint cpu;\n"
                "\tstruct pt_regs *regs;\n"
                "\n"
                "\tfor_each_possible_cpu(cpu) {\n",
                "\tunsigned long ipi_stop_addr = kallsyms_lookup_name(\"regs_before_stop\");\n"
                "\tint cpu;\n"
                "\tstruct pt_regs *regs;\n"
                "\n"
                "\tif (!ipi_stop_addr)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor_each_possible_cpu(cpu) {\n",
            ),
            (
                "static void update_dump_size(char *name, size_t size,\n"
                "\t\tchar **addr, size_t *dump_size)\n"
                "{\n"
                "\tif ((*dump_size) == 0) {\n",
                "static void update_dump_size(char *name, size_t size,\n"
                "\t\tchar **addr, size_t *dump_size)\n"
                "{\n"
                "\tif (size > (size_t)(INT_MAX / SZ_1M))\n"
                "\t\treturn;\n"
                "\tif ((*dump_size) == 0) {\n",
            ),
            (
                "#ifdef CONFIG_SLUB_DEBUG\n"
                "static ssize_t slab_owner_dump_size_write(struct file *file,\n"
                "\t\t\t\t\t  const char __user *ubuf,\n"
                "\t\t\t\t\t  size_t count, loff_t *offset)\n"
                "{\n"
                "\tunsigned long long  size;\n"
                "\n"
                "\tif (kstrtoull_from_user(ubuf, count, 0, &size)) {\n"
                "\t\tpr_err_ratelimited(\"Invalid format for size\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tupdate_dump_size(\"SLABOWNER\", size,\n"
                "\t\t\t&md_slabowner_dump_addr, &md_slabowner_dump_size);\n"
                "\treturn count;\n"
                "}\n",
                "#ifdef CONFIG_SLUB_DEBUG\n"
                "static DEFINE_MUTEX(slab_owner_dump_size_lock);\n"
                "\n"
                "static ssize_t slab_owner_dump_size_write(struct file *file,\n"
                "\t\t\t\t\t  const char __user *ubuf,\n"
                "\t\t\t\t\t  size_t count, loff_t *offset)\n"
                "{\n"
                "\tunsigned long long  size;\n"
                "\n"
                "\tif (kstrtoull_from_user(ubuf, count, 0, &size) ||\n"
                "\t    size > (unsigned long long)(INT_MAX / SZ_1M)) {\n"
                "\t\tpr_err_ratelimited(\"Invalid format for size\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_lock(&slab_owner_dump_size_lock);\n"
                "\tupdate_dump_size(\"SLABOWNER\", size,\n"
                "\t\t\t&md_slabowner_dump_addr, &md_slabowner_dump_size);\n"
                "\tmutex_unlock(&slab_owner_dump_size_lock);\n"
                "\treturn count;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 17. MSM GLINK SSR & MSM Performance (msm_glink_ssr.c, msm_performance.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/msm_glink_ssr.c",
        "/* COS17_R4_GLINK_SSR_FIX */",
        "msm_glink_ssr.c fix callback NULL deref on probe/remove race and ssr_ilc leak",
        [
            (
                "\tstruct glink_ssr *ssr = dev_get_drvdata(&rpdev->dev);\n"
                "\n"
                "\tif (len < sizeof(*msg)) {\n",
                "\tstruct glink_ssr *ssr = dev_get_drvdata(&rpdev->dev); /* COS17_R4_GLINK_SSR_FIX */\n"
                "\n"
                "\tif (!ssr || !ssr->dev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (len < (int)sizeof(*msg)) {\n",
            ),
            (
                "\tMSM_SSR_INFO(\"%s: received seq_num:%d\\n\",\n"
                "\t\t    ssr->dev->parent->of_node->name,\n"
                "\t\t    le32_to_cpu(msg->seq_num));\n",
                "\tMSM_SSR_INFO(\"%s: received seq_num:%d\\n\",\n"
                "\t\t    (ssr->dev->parent && ssr->dev->parent->of_node) ?\n"
                "\t\t    ssr->dev->parent->of_node->name : \"glink_ssr\",\n"
                "\t\t    le32_to_cpu(msg->seq_num));\n",
            ),
            (
                "\tssr_ilc = ipc_log_context_create(MSM_SSR_LOG_PAGE_CNT,\n"
                "\t\t\t\t   \"glink_ssr\", 0);\n"
                "\n"
                "\tglink_ssr_init_notify(ssr);\n"
                "\n"
                "\tdev_set_drvdata(&rpdev->dev, ssr);\n",
                "\tif (!ssr_ilc)\n"
                "\t\tssr_ilc = ipc_log_context_create(MSM_SSR_LOG_PAGE_CNT,\n"
                "\t\t\t\t\t   \"glink_ssr\", 0);\n"
                "\n"
                "\tdev_set_drvdata(&rpdev->dev, ssr);\n"
                "\tglink_ssr_init_notify(ssr);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/msm_performance.c",
        "/* COS17_R4_MSM_PERF_FIX */",
        "msm_performance.c fix strnchr 0x1 deref, freq_qos mutex race, cpuhp deadlock, kobj/pmu leaks, game_pid return",
        [
            (
                "static bool ready_for_freq_updates;\n"
                "\n"
                "static int freq_qos_request_init(void)\n",
                "static bool ready_for_freq_updates;\n"
                "static DEFINE_MUTEX(perf_freq_lock); /* COS17_R4_MSM_PERF_FIX */\n"
                "\n"
                "static int freq_qos_request_init(void)\n",
            ),
            (
                "\tif (!ready_for_freq_updates) {\n"
                "\t\tret = freq_qos_request_init();\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"%s: Failed to init qos requests policy for ret=%d\\n\",\n"
                "\t\t\t\t__func__, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tready_for_freq_updates = true;\n"
                "\t}\n"
                "\n"
                "\twhile ((cp = strpbrk(cp + 1, \" :\")))\n"
                "\t\tntokens++;\n"
                "\n"
                "\t/* CPU:value pair */\n"
                "\tif (!(ntokens % 2))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcp = buf;\n"
                "\tcpumask_clear(limit_mask_min);\n"
                "\tfor (i = 0; i < ntokens; i += 2) {\n"
                "\t\tif (sscanf(cp, \"%u:%u\", &cpu, &val) != 2)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tif (cpu >= nr_cpu_ids)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (cpu_possible(cpu)) {\n"
                "\t\t\ti_cpu_stats = &per_cpu(msm_perf_cpu_stats, cpu);\n"
                "\n"
                "\t\t\ti_cpu_stats->min = val;\n"
                "\t\t\tcpumask_set_cpu(cpu, limit_mask_min);\n"
                "\t\t}\n"
                "\n"
                "\t\tcp = strnchr(cp, strlen(cp), ' ');\n"
                "\t\tcp++;\n"
                "\t}\n",
                "\tif (!*cp)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&perf_freq_lock);\n"
                "\tif (!ready_for_freq_updates) {\n"
                "\t\tret = freq_qos_request_init();\n"
                "\t\tif (ret) {\n"
                "\t\t\tmutex_unlock(&perf_freq_lock);\n"
                "\t\t\tpr_err(\"%s: Failed to init qos requests policy for ret=%d\\n\",\n"
                "\t\t\t\t__func__, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tready_for_freq_updates = true;\n"
                "\t}\n"
                "\n"
                "\twhile ((cp = strpbrk(cp + 1, \" :\")))\n"
                "\t\tntokens++;\n"
                "\n"
                "\t/* CPU:value pair */\n"
                "\tif (!(ntokens % 2)) {\n"
                "\t\tmutex_unlock(&perf_freq_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcp = buf;\n"
                "\tcpumask_clear(limit_mask_min);\n"
                "\tfor (i = 0; i < ntokens; i += 2) {\n"
                "\t\tif (sscanf(cp, \"%u:%u\", &cpu, &val) != 2) {\n"
                "\t\t\tmutex_unlock(&perf_freq_lock);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tif (cpu >= nr_cpu_ids)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (cpu_possible(cpu)) {\n"
                "\t\t\ti_cpu_stats = &per_cpu(msm_perf_cpu_stats, cpu);\n"
                "\n"
                "\t\t\ti_cpu_stats->min = val;\n"
                "\t\t\tcpumask_set_cpu(cpu, limit_mask_min);\n"
                "\t\t}\n"
                "\n"
                "\t\tcp = strnchr(cp, strlen(cp), ' ');\n"
                "\t\tif (!cp)\n"
                "\t\t\tbreak;\n"
                "\t\tcp++;\n"
                "\t}\n",
            ),
            (
                "\t\tfor_each_cpu(j, policy.related_cpus)\n"
                "\t\t\tcpumask_clear_cpu(j, limit_mask_min);\n"
                "\t}\n"
                "\tput_online_cpus();\n"
                "\n"
                "\treturn 0;\n",
                "\t\tfor_each_cpu(j, policy.related_cpus)\n"
                "\t\t\tcpumask_clear_cpu(j, limit_mask_min);\n"
                "\t}\n"
                "\tput_online_cpus();\n"
                "\tmutex_unlock(&perf_freq_lock);\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tif (!ready_for_freq_updates) {\n"
                "\t\tret = freq_qos_request_init();\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"%s: Failed to init qos requests policy for ret=%d\\n\",\n"
                "\t\t\t\t__func__, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tready_for_freq_updates = true;\n"
                "\t}\n"
                "\n"
                "\twhile ((cp = strpbrk(cp + 1, \" :\")))\n"
                "\t\tntokens++;\n"
                "\n"
                "\t/* CPU:value pair */\n"
                "\tif (!(ntokens % 2))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcp = buf;\n"
                "\tcpumask_clear(limit_mask_max);\n"
                "\tfor (i = 0; i < ntokens; i += 2) {\n"
                "\t\tif (sscanf(cp, \"%u:%u\", &cpu, &val) != 2)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tif (cpu >= nr_cpu_ids)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (cpu_possible(cpu)) {\n"
                "\t\t\ti_cpu_stats = &per_cpu(msm_perf_cpu_stats, cpu);\n"
                "\n"
                "\t\t\ti_cpu_stats->max = val;\n"
                "\t\t\tcpumask_set_cpu(cpu, limit_mask_max);\n"
                "\t\t}\n"
                "\n"
                "\t\tcp = strnchr(cp, strlen(cp), ' ');\n"
                "\t\tcp++;\n"
                "\t}\n",
                "\tif (!*cp)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&perf_freq_lock);\n"
                "\tif (!ready_for_freq_updates) {\n"
                "\t\tret = freq_qos_request_init();\n"
                "\t\tif (ret) {\n"
                "\t\t\tmutex_unlock(&perf_freq_lock);\n"
                "\t\t\tpr_err(\"%s: Failed to init qos requests policy for ret=%d\\n\",\n"
                "\t\t\t\t__func__, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tready_for_freq_updates = true;\n"
                "\t}\n"
                "\n"
                "\twhile ((cp = strpbrk(cp + 1, \" :\")))\n"
                "\t\tntokens++;\n"
                "\n"
                "\t/* CPU:value pair */\n"
                "\tif (!(ntokens % 2)) {\n"
                "\t\tmutex_unlock(&perf_freq_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcp = buf;\n"
                "\tcpumask_clear(limit_mask_max);\n"
                "\tfor (i = 0; i < ntokens; i += 2) {\n"
                "\t\tif (sscanf(cp, \"%u:%u\", &cpu, &val) != 2) {\n"
                "\t\t\tmutex_unlock(&perf_freq_lock);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tif (cpu >= nr_cpu_ids)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (cpu_possible(cpu)) {\n"
                "\t\t\ti_cpu_stats = &per_cpu(msm_perf_cpu_stats, cpu);\n"
                "\n"
                "\t\t\ti_cpu_stats->max = val;\n"
                "\t\t\tcpumask_set_cpu(cpu, limit_mask_max);\n"
                "\t\t}\n"
                "\n"
                "\t\tcp = strnchr(cp, strlen(cp), ' ');\n"
                "\t\tif (!cp)\n"
                "\t\t\tbreak;\n"
                "\t\tcp++;\n"
                "\t}\n",
            ),
            (
                "\t\tfor_each_cpu(j, policy.related_cpus)\n"
                "\t\t\tcpumask_clear_cpu(j, limit_mask_max);\n"
                "\t}\n"
                "\tput_online_cpus();\n"
                "\n"
                "\treturn 0;\n",
                "\t\tfor_each_cpu(j, policy.related_cpus)\n"
                "\t\t\tcpumask_clear_cpu(j, limit_mask_max);\n"
                "\t}\n"
                "\tput_online_cpus();\n"
                "\tmutex_unlock(&perf_freq_lock);\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\t/* Create events per CPU */\n"
                "\tfor_each_possible_cpu(cpu) {\n"
                "\t\t/* create Instruction event */\n"
                "\t\tattr.config = INST_EV;\n"
                "\t\tret = set_event(&pmu_events[INST_EVENT][cpu], cpu);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\t/* create cycle event */\n"
                "\t\tattr.config = CYC_EV;\n"
                "\t\tret = set_event(&pmu_events[CYC_EVENT][cpu], cpu);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tfree_pmu_counters(cpu);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
                "\t/* Create events per CPU */\n"
                "\tfor_each_possible_cpu(cpu) {\n"
                "\t\t/* create Instruction event */\n"
                "\t\tattr.config = INST_EV;\n"
                "\t\tret = set_event(&pmu_events[INST_EVENT][cpu], cpu);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tfor_each_possible_cpu(cpu)\n"
                "\t\t\t\tfree_pmu_counters(cpu);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\t/* create cycle event */\n"
                "\t\tattr.config = CYC_EV;\n"
                "\t\tret = set_event(&pmu_events[CYC_EVENT][cpu], cpu);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tfor_each_possible_cpu(cpu)\n"
                "\t\t\t\tfree_pmu_counters(cpu);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
            (
                "\tnotify_kobj = kobject_create_and_add(\"notify\", module_kobj);\n"
                "\tif (!notify_kobj) {\n"
                "\t\tpr_err(\"msm_perf: Failed to add notify_kobj\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tret = sysfs_create_group(notify_kobj, &notify_attr_group);\n"
                "\tif (ret) {\n"
                "\t\tkobject_put(notify_kobj);\n"
                "\t\tpr_err(\"msm_perf: Failed to create sysfs\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\treturn 0;\n",
                "\tnotify_kobj = kobject_create_and_add(\"notify\", module_kobj);\n"
                "\tkobject_put(module_kobj);\n"
                "\tif (!notify_kobj) {\n"
                "\t\tpr_err(\"msm_perf: Failed to add notify_kobj\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tret = sysfs_create_group(notify_kobj, &notify_attr_group);\n"
                "\tif (ret) {\n"
                "\t\tkobject_put(notify_kobj);\n"
                "\t\tnotify_kobj = NULL;\n"
                "\t\tpr_err(\"msm_perf: Failed to create sysfs\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\treturn 0;\n",
            ),
            (
                "\tevents_kobj = kobject_create_and_add(\"events\", module_kobj);\n"
                "\tif (!events_kobj) {\n"
                "\t\tpr_err(\"msm_perf: Failed to add events_kobj\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tret = sysfs_create_group(events_kobj, &events_attr_group);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"msm_perf: Failed to create sysfs\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_init(&(events_group.cpu_hotplug_lock));\n"
                "\tevents_notify_thread = kthread_run(events_notify_userspace,\n"
                "\t\t\t\t\tNULL, \"msm_perf:events_notify\");\n"
                "\tif (IS_ERR(events_notify_thread))\n"
                "\t\treturn PTR_ERR(events_notify_thread);\n",
                "\tevents_kobj = kobject_create_and_add(\"events\", module_kobj);\n"
                "\tkobject_put(module_kobj);\n"
                "\tif (!events_kobj) {\n"
                "\t\tpr_err(\"msm_perf: Failed to add events_kobj\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tret = sysfs_create_group(events_kobj, &events_attr_group);\n"
                "\tif (ret) {\n"
                "\t\tkobject_put(events_kobj);\n"
                "\t\tevents_kobj = NULL;\n"
                "\t\tpr_err(\"msm_perf: Failed to create sysfs\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_init(&(events_group.cpu_hotplug_lock));\n"
                "\tevents_notify_thread = kthread_run(events_notify_userspace,\n"
                "\t\t\t\t\tNULL, \"msm_perf:events_notify\");\n"
                "\tif (IS_ERR(events_notify_thread)) {\n"
                "\t\tsysfs_remove_group(events_kobj, &events_attr_group);\n"
                "\t\tkobject_put(events_kobj);\n"
                "\t\tevents_kobj = NULL;\n"
                "\t\treturn PTR_ERR(events_notify_thread);\n"
                "\t}\n",
            ),
            (
                "\tret = strlen(buf);\n"
                "\tatomic_set(&game_status_pid, usr_val);\n"
                "\treturn ret;\n",
                "\tatomic_set(&game_status_pid, usr_val);\n"
                "\treturn 0;\n",
            ),
            (
                "\tret = cpuhp_setup_state_nocalls(CPUHP_AP_ONLINE_DYN,\n"
                "\t\t\"msm_performance_cpu_hotplug\",\n"
                "\t\thotplug_notify_up,\n"
                "\t\thotplug_notify_down);\n",
                "\tret = cpuhp_setup_state_nocalls_cpuslocked(CPUHP_AP_ONLINE_DYN,\n"
                "\t\t\"msm_performance_cpu_hotplug\",\n"
                "\t\thotplug_notify_up,\n"
                "\t\thotplug_notify_down);\n",
            ),
        ],
    )

    # =========================================================================
    # 18. Peripheral Loader (drivers/soc/qcom/peripheral-loader.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/peripheral-loader.c",
        "/* COS17_R4_PIL_FIX */",
        "peripheral-loader.c fix minidump TOC IS_ERR/OOB, aux offset/unmap/reassign, init/release leaks, AOP stack & of_node_put",
        [
            (
                "static void unmap_aux_minidump_regions(struct aux_minidump_info *aux_mdump,\n"
                "\t\t\t\t       int num_aux_md_ids)\n"
                "{\n"
                "\tunsigned int i = 0;\n"
                "\n"
                "\twhile (i < num_aux_md_ids && aux_mdump[i].region_info_aux) {\n"
                "\t\tiounmap(aux_mdump[i].region_info_aux);\n"
                "\t\ti++;\n"
                "\t}\n"
                "}\n",
                "static void unmap_aux_minidump_regions(struct aux_minidump_info *aux_mdump,\n"
                "\t\t\t\t       int num_aux_md_ids)\n"
                "{\n"
                "\tint i; /* COS17_R4_PIL_FIX */\n"
                "\n"
                "\tif (!aux_mdump)\n"
                "\t\treturn;\n"
                "\tfor (i = 0; i < num_aux_md_ids; i++) {\n"
                "\t\tif (aux_mdump[i].region_info_aux)\n"
                "\t\t\tiounmap(aux_mdump[i].region_info_aux);\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\tfor (i = 0; i < num_aux_md_ids; i++) {\n"
                "\t\ts = &rd_segs[next_offset];\n"
                "\t\tnext_offset = prepare_minidump_segments(s,\n"
                "\t\t\t\t\taux_mdump[i].region_info_aux,\n"
                "\t\t\t\t\taux_mdump[i].seg_cnt,\n"
                "\t\t\t\t\tss_valid_seg_cnt);\n"
                "\t\tif (next_offset < 0)\n"
                "\t\t\treturn next_offset;\n"
                "\t}\n",
                "\tfor (i = 0; i < num_aux_md_ids; i++) {\n"
                "\t\tint rc;\n"
                "\n"
                "\t\ts = &rd_segs[next_offset];\n"
                "\t\trc = prepare_minidump_segments(s,\n"
                "\t\t\t\t\taux_mdump[i].region_info_aux,\n"
                "\t\t\t\t\taux_mdump[i].seg_cnt,\n"
                "\t\t\t\t\tss_valid_seg_cnt);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\treturn rc;\n"
                "\t\tnext_offset += rc;\n"
                "\t}\n",
            ),
            (
                "\tif (desc->subsys_vmid > 0)\n"
                "\t\tret = pil_assign_mem_to_subsys(desc, priv->region_start,\n"
                "\t\t\t(priv->region_end - priv->region_start));\n"
                "\n"
                "seg_mapping_fail:\n",
                "seg_mapping_fail:\n"
                "\tif (desc->subsys_vmid > 0) {\n"
                "\t\tint assign_ret = pil_assign_mem_to_subsys(desc,\n"
                "\t\t\tpriv->region_start,\n"
                "\t\t\t(priv->region_end - priv->region_start));\n"
                "\t\tif (!ret)\n"
                "\t\t\tret = assign_ret;\n"
                "\t}\n",
            ),
            (
                "\tchar mbox_msg[MAX_LEN];\n",
                "\tchar mbox_msg[MAX_LEN] = { 0 };\n",
            ),
            (
                "\t\tof_property_for_each_u32(node, \"qcom,aux-minidump-ids\", prop,\n"
                "\t\t\t\t\t p, id) {\n"
                "\t\t\tdesc->aux_minidump_ids[i] = id;\n",
                "\t\tof_property_for_each_u32(node, \"qcom,aux-minidump-ids\", prop,\n"
                "\t\t\t\t\t p, id) {\n"
                "\t\t\tif (id >= MAX_NUM_OF_SS)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tdesc->aux_minidump_ids[i] = id;\n",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(g_md_toc)) {\n"
                "\t\t\t/* Get Global minidump ToC*/\n"
                "\t\t\tg_md_toc = qcom_smem_get(QCOM_SMEM_HOST_ANY,\n"
                "\t\t\t\tSBL_MINIDUMP_SMEM_ID, &size);\n"
                "\t\t\tif (PTR_ERR(g_md_toc) == -EPROBE_DEFER) {\n"
                "\t\t\t\tg_md_toc = NULL;\n"
                "\t\t\t\tpr_err(\"SMEM is not initialized.\\n\");\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (g_md_toc && g_md_toc->md_toc_init == true) {\n"
                "\t\t\tss_toc_addr = &g_md_toc->md_ss_toc[desc->minidump_id];\n",
                "\t\tif (IS_ERR_OR_NULL(g_md_toc)) {\n"
                "\t\t\t/* Get Global minidump ToC*/\n"
                "\t\t\tg_md_toc = qcom_smem_get(QCOM_SMEM_HOST_ANY,\n"
                "\t\t\t\tSBL_MINIDUMP_SMEM_ID, &size);\n"
                "\t\t\tif (IS_ERR(g_md_toc)) {\n"
                "\t\t\t\tif (PTR_ERR(g_md_toc) == -EPROBE_DEFER)\n"
                "\t\t\t\t\tpr_err(\"SMEM is not initialized.\\n\");\n"
                "\t\t\t\tg_md_toc = NULL;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (g_md_toc && g_md_toc->md_toc_init == true &&\n"
                "\t\t    desc->minidump_id >= 0 && desc->minidump_id < MAX_NUM_OF_SS) {\n"
                "\t\t\tss_toc_addr = &g_md_toc->md_ss_toc[desc->minidump_id];\n",
            ),
            (
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(desc->dev,\n"
                "\t\t\t\t\"Unable to request proxy unvote IRQ: %d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t\tdisable_irq(desc->proxy_unvote_irq);\n"
                "\t}\n"
                "\n"
                "\tsnprintf(priv->wname, sizeof(priv->wname), \"pil-%s\", desc->name);\n"
                "\n"
                "\tpriv->ws = wakeup_source_register(desc->dev, priv->wname);\n"
                "\tif (!priv->ws) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t\tgoto err;\n"
                "\t}\n",
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(desc->dev,\n"
                "\t\t\t\t\"Unable to request proxy unvote IRQ: %d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\t\tgoto err_parse_dt;\n"
                "\t\t}\n"
                "\t\tdisable_irq(desc->proxy_unvote_irq);\n"
                "\t}\n"
                "\n"
                "\tsnprintf(priv->wname, sizeof(priv->wname), \"pil-%s\", desc->name);\n"
                "\n"
                "\tpriv->ws = wakeup_source_register(desc->dev, priv->wname);\n"
                "\tif (!priv->ws) {\n"
                "\t\tif (desc->proxy_unvote_irq)\n"
                "\t\t\tfree_irq(desc->proxy_unvote_irq, desc);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_parse_dt;\n"
                "\t}\n",
            ),
            (
                "err:\n"
                "\tkfree(desc->aux_minidump);\n"
                "\tkfree(desc->aux_minidump_ids);\n"
                "\tkfree(priv);\n"
                "\treturn ret;\n"
                "}\n"
                "EXPORT_SYMBOL(pil_desc_init);\n"
                "\n"
                "/**\n"
                " * pil_desc_release() - Release a pil descriptor\n"
                " * @desc: descriptor to free\n"
                " */\n"
                "void pil_desc_release(struct pil_desc *desc)\n"
                "{\n"
                "\tstruct pil_priv *priv = desc->priv;\n"
                "\n"
                "\tif (priv) {\n"
                "\t\tida_simple_remove(&pil_ida, priv->id);\n"
                "\t\tflush_delayed_work(&priv->proxy);\n"
                "\t\twakeup_source_unregister(priv->ws);\n"
                "\t}\n"
                "\tdesc->priv = NULL;\n"
                "\tkfree(priv);\n"
                "}\n",
                "err:\n"
                "\tkfree(desc->aux_minidump);\n"
                "\tdesc->aux_minidump = NULL;\n"
                "\tkfree(desc->aux_minidump_ids);\n"
                "\tdesc->aux_minidump_ids = NULL;\n"
                "\tdesc->priv = NULL;\n"
                "\tkfree(priv);\n"
                "\treturn ret;\n"
                "}\n"
                "EXPORT_SYMBOL(pil_desc_init);\n"
                "\n"
                "/**\n"
                " * pil_desc_release() - Release a pil descriptor\n"
                " * @desc: descriptor to free\n"
                " */\n"
                "void pil_desc_release(struct pil_desc *desc)\n"
                "{\n"
                "\tstruct pil_priv *priv = desc->priv;\n"
                "\n"
                "\tif (priv) {\n"
                "\t\tif (desc->proxy_unvote_irq)\n"
                "\t\t\tfree_irq(desc->proxy_unvote_irq, desc);\n"
                "\t\tida_simple_remove(&pil_ida, priv->id);\n"
                "\t\tflush_delayed_work(&priv->proxy);\n"
                "\t\twakeup_source_unregister(priv->ws);\n"
                "\t}\n"
                "\tkfree(desc->aux_minidump);\n"
                "\tdesc->aux_minidump = NULL;\n"
                "\tkfree(desc->aux_minidump_ids);\n"
                "\tdesc->aux_minidump_ids = NULL;\n"
                "\tdesc->priv = NULL;\n"
                "\tkfree(priv);\n"
                "}\n",
            ),
            (
                "\tif (of_address_to_resource(np, 0, &res)) {\n"
                "\t\tpr_warn(\"pil: address to resource for %s failed\\n\", prop);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tbase_addr = ioremap(res.start, resource_size(&res));\n"
                "\tif (!base_addr) {\n"
                "\t\tpr_warn(\"pil: could not map region for %s\\n\", prop);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tif (out_size)\n"
                "\t\t*out_size = resource_size(&res);\n"
                "\n"
                "\treturn base_addr;\n",
                "\tif (of_address_to_resource(np, 0, &res)) {\n"
                "\t\tof_node_put(np);\n"
                "\t\tpr_warn(\"pil: address to resource for %s failed\\n\", prop);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\tof_node_put(np);\n"
                "\n"
                "\tbase_addr = ioremap(res.start, resource_size(&res));\n"
                "\tif (!base_addr) {\n"
                "\t\tpr_warn(\"pil: could not map region for %s\\n\", prop);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tif (out_size)\n"
                "\t\t*out_size = resource_size(&res);\n"
                "\n"
                "\treturn base_addr;\n",
            ),
        ],
    )

    # =========================================================================
    # 19. PMIC PON Log / QCOM RIMPS / QCOM WDT / QFPROM / QPNP PBS
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/pmic-pon-log.c",
        "/* COS17_R4_PMIC_PON_FIX */",
        "pmic-pon-log.c destroy ipc_log context on parse error",
        [
            (
                "\tret = pmic_pon_log_parse(nvmem, ipc_log);\n"
                "\tif (ret < 0)\n"
                "\t\tdev_err(&pdev->dev, \"PMIC PON log parsing failed, ret=%d\\n\",\n"
                "\t\t\tret);\n",
                "\tret = pmic_pon_log_parse(nvmem, ipc_log); /* COS17_R4_PMIC_PON_FIX */\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(&pdev->dev, \"PMIC PON log parsing failed, ret=%d\\n\",\n"
                "\t\t\tret);\n"
                "\t\tif (ipc_log)\n"
                "\t\t\tipc_log_context_destroy(ipc_log);\n"
                "\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qcom_rimps.c",
        "/* COS17_R4_QCOM_RIMPS_FIX */",
        "qcom_rimps.c check sp->args_count before sp->args[0] read and disable IRQ before mbox unregister",
        [
            (
                "\tunsigned long ind = sp->args[0];\n"
                "\n"
                "\tif (sp->args_count != 1)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n",
                "\tunsigned long ind; /* COS17_R4_QCOM_RIMPS_FIX */\n"
                "\n"
                "\tif (sp->args_count != 1)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\tind = sp->args[0];\n",
            ),
            (
                "static int qcom_rimps_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qcom_rimps_ipc *rimps_ipc = platform_get_drvdata(pdev);\n"
                "\n"
                "\tmbox_controller_unregister(&rimps_ipc->mbox);\n",
                "static int qcom_rimps_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qcom_rimps_ipc *rimps_ipc = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (rimps_ipc->irq > 0)\n"
                "\t\tdevm_free_irq(&pdev->dev, rimps_ipc->irq, rimps_ipc);\n"
                "\tmbox_controller_unregister(&rimps_ipc->mbox);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qcom_wdt_core.c",
        "/* COS17_R4_QCOM_WDT_FIX */",
        "qcom_wdt_core.c fix kthread_stop deadlock, remove sysfs/timer/NULL ordering, boot_log_buf NULL, irq < 0",
        [
            (
                "static void release_boot_log_buf(void)\n"
                "{\n"
                "\tif (!boot_log_buf)\n"
                "\t\treturn;\n"
                "\n"
                "\tkfree(boot_log_buf);\n"
                "}\n",
                "static void release_boot_log_buf(void)\n"
                "{\n"
                "\tif (!boot_log_buf) /* COS17_R4_QCOM_WDT_FIX */\n"
                "\t\treturn;\n"
                "\n"
                "\tkfree(boot_log_buf);\n"
                "\tboot_log_buf = NULL;\n"
                "}\n",
            ),
            (
                "\twhile (!kthread_should_stop()) {\n"
                "\t\tdo {\n"
                "\t\t\tret = wait_event_interruptible(wdog_dd->pet_complete,\n"
                "\t\t\t\t\t\twdog_dd->timer_expired);\n"
                "\t\t} while (ret != 0);\n"
                "\n"
                "\t\twdog_dd->thread_start = sched_clock();\n"
                "\t\tfor_each_cpu(cpu, cpu_present_mask)\n"
                "\t\t\twdog_dd->ping_start[cpu] = wdog_dd->ping_end[cpu] = 0;\n"
                "\n"
                "\t\tif (wdog_dd->do_ipi_ping)\n"
                "\t\t\tqcom_wdt_ping_other_cpus(wdog_dd);\n"
                "\n"
                "\t\tdo {\n"
                "\t\t\tret = wait_event_interruptible(wdog_dd->pet_complete,\n"
                "\t\t\t\t\t\twdog_dd->user_pet_complete);\n"
                "\t\t} while (ret != 0);\n",
                "\twhile (!kthread_should_stop()) {\n"
                "\t\tdo {\n"
                "\t\t\tret = wait_event_interruptible(wdog_dd->pet_complete,\n"
                "\t\t\t\t\t\twdog_dd->timer_expired ||\n"
                "\t\t\t\t\t\tkthread_should_stop());\n"
                "\t\t} while (ret != 0);\n"
                "\t\tif (kthread_should_stop())\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\twdog_dd->thread_start = sched_clock();\n"
                "\t\tfor_each_cpu(cpu, cpu_present_mask)\n"
                "\t\t\twdog_dd->ping_start[cpu] = wdog_dd->ping_end[cpu] = 0;\n"
                "\n"
                "\t\tif (wdog_dd->do_ipi_ping)\n"
                "\t\t\tqcom_wdt_ping_other_cpus(wdog_dd);\n"
                "\n"
                "\t\tdo {\n"
                "\t\t\tret = wait_event_interruptible(wdog_dd->pet_complete,\n"
                "\t\t\t\t\t\twdog_dd->user_pet_complete ||\n"
                "\t\t\t\t\t\tkthread_should_stop());\n"
                "\t\t} while (ret != 0);\n"
                "\t\tif (kthread_should_stop())\n"
                "\t\t\tbreak;\n",
            ),
            (
                "\tdevice_remove_file(wdog_dd->dev, &dev_attr_disable);\n"
                "\tif (wdog_dd->irq_ppi)\n"
                "\t\tfree_percpu((void __percpu *)wdog_dd->wdog_cpu_dd);\n"
                "\tirq_dispose_mapping(wdog_dd->bark_irq);\n"
                "\tdev_info(wdog_dd->dev, \"QCOM Apps Watchdog Exit - Deactivated\\n\");\n"
                "\tdel_timer_sync(&wdog_dd->pet_timer);\n"
                "\tif (wdog_dd->user_pet_enabled)\n"
                "\t\tdel_timer_sync(&wdog_dd->user_pet_timer);\n"
                "\twdog_dd->timer_expired = true;\n"
                "\twdog_dd->user_pet_complete = true;\n"
                "\tkthread_stop(wdog_dd->watchdog_task);\n"
                "\tflush_work(&wdog_dd->irq_counts_work);\n"
                "\trelease_boot_log_buf();\n"
                "\treturn 0;\n",
                "\tdevice_remove_file(wdog_dd->dev, &dev_attr_disable);\n"
                "\tif (QCOM_WATCHDOG_USERSPACE_PET) {\n"
                "\t\tdevice_remove_file(wdog_dd->dev, &dev_attr_pet_time);\n"
                "\t\tdevice_remove_file(wdog_dd->dev, &dev_attr_user_pet_enabled);\n"
                "\t}\n"
                "\twdog_dd->timer_expired = true;\n"
                "\twdog_dd->user_pet_complete = true;\n"
                "\twake_up(&wdog_dd->pet_complete);\n"
                "\tkthread_stop(wdog_dd->watchdog_task);\n"
                "\tdel_timer_sync(&wdog_dd->pet_timer);\n"
                "\tif (wdog_dd->user_pet_enabled)\n"
                "\t\tdel_timer_sync(&wdog_dd->user_pet_timer);\n"
                "\tif (wdog_dd->irq_ppi)\n"
                "\t\tfree_percpu((void __percpu *)wdog_dd->wdog_cpu_dd);\n"
                "\tirq_dispose_mapping(wdog_dd->bark_irq);\n"
                "\tdev_info(wdog_dd->dev, \"QCOM Apps Watchdog Exit - Deactivated\\n\");\n"
                "\tflush_work(&wdog_dd->irq_counts_work);\n"
                "\trelease_boot_log_buf();\n"
                "\twdog_data = NULL;\n"
                "\treturn 0;\n",
            ),
            (
                "\tpdata->bark_irq = platform_get_irq(pdev, 0);\n"
                "\tpdata->irq_ppi = irq_is_percpu(pdata->bark_irq);\n",
                "\tpdata->bark_irq = platform_get_irq(pdev, 0);\n"
                "\tpdata->irq_ppi = (pdata->bark_irq >= 0) ?\n"
                "\t\t\t irq_is_percpu(pdata->bark_irq) : false;\n",
            ),
            (
                "\tret = qcom_wdt_init(wdog_dd, pdev);\n"
                "\tif (ret) {\n"
                "\t\tkthread_stop(wdog_dd->watchdog_task);\n"
                "\t\tgoto err;\n"
                "\t}\n",
                "\tret = qcom_wdt_init(wdog_dd, pdev);\n"
                "\tif (ret) {\n"
                "\t\twdog_dd->timer_expired = true;\n"
                "\t\twdog_dd->user_pet_complete = true;\n"
                "\t\twake_up(&wdog_dd->pet_complete);\n"
                "\t\tkthread_stop(wdog_dd->watchdog_task);\n"
                "\t\tgoto err;\n"
                "\t}\n",
            ),
            (
                "err:\n"
                "\treturn ret;\n",
                "err:\n"
                "\twdog_data = NULL;\n"
                "\treturn ret;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qfprom-sys.c",
        "/* COS17_R4_QFPROM_SYS_FIX */",
        "qfprom-sys.c fix pos read offset, unchecked DT string array / NULL cell ret, and remove UAF order",
        [
            (
                "\tlen = min(len, count);\n"
                "\tmemcpy(buf, data, len);\n"
                "\tkfree(data);\n"
                "\treturn len;\n",
                "\t{\n"
                "\t\tssize_t rc = memory_read_from_buffer(buf, count, &pos, data, len); /* COS17_R4_QFPROM_SYS_FIX */\n"
                "\n"
                "\t\tkfree(data);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\tret = of_property_read_string_array(dev->of_node, \"nvmem-cell-names\",\n"
                "\t\t\t\t\t\tcells, cell_count);\n"
                "\n"
                "\tfor (i = 0; i < cell_count; i++) {\n"
                "\t\tcell = nvmem_cell_get(dev, cells[i]);\n"
                "\t\tif (IS_ERR_OR_NULL(cell)) {\n"
                "\t\t\tret = PTR_ERR(cell);\n",
                "\tret = of_property_read_string_array(dev->of_node, \"nvmem-cell-names\",\n"
                "\t\t\t\t\t\tcells, cell_count);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tfor (i = 0; i < cell_count; i++) {\n"
                "\t\tcell = nvmem_cell_get(dev, cells[i]);\n"
                "\t\tif (IS_ERR_OR_NULL(cell)) {\n"
                "\t\t\tret = cell ? PTR_ERR(cell) : -EINVAL;\n",
            ),
            (
                "\tfor (i = 0; i < priv->cell_count; i++) {\n"
                "\t\tnvmem_cell_put(priv->cells[i]);\n"
                "\t\tsysfs_remove_bin_file(&pdev->dev.kobj, priv->attrs[i]);\n"
                "\t}\n",
                "\tfor (i = 0; i < priv->cell_count; i++) {\n"
                "\t\tsysfs_remove_bin_file(&pdev->dev.kobj, priv->attrs[i]);\n"
                "\t\tnvmem_cell_put(priv->cells[i]);\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qpnp-pbs.c",
        "/* COS17_R4_QPNP_PBS_FIX */",
        "qpnp-pbs.c fix wait_for_ack u16 wrap timeout, error clobber, and missing remove callback",
        [
            (
                "\tu16 retries = 2000, dly = 1000;\n"
                "\tu8 val;\n"
                "\n"
                "\twhile (retries--) {\n",
                "\tint retries = 2000; /* COS17_R4_QPNP_PBS_FIX */\n"
                "\tu16 dly = 1000;\n"
                "\tu8 val;\n"
                "\n"
                "\twhile (retries-- > 0) {\n",
            ),
            (
                "\t\tif (val & BIT(bit_pos)) {\n"
                "\t\t\tpr_debug(\"PBS sequence for bit %d executed!\\n\",\n"
                "\t\t\t\t\t\t bit_pos);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tusleep_range(dly, dly + 100);\n"
                "\t}\n"
                "\n"
                "\tif (!retries) {\n"
                "\t\tpr_err(\"Timeout for PBS ACK/NACK for bit %d\\n\", bit_pos);\n"
                "\t\treturn -ETIMEDOUT;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
                "\t\tif (val & BIT(bit_pos)) {\n"
                "\t\t\tpr_debug(\"PBS sequence for bit %d executed!\\n\",\n"
                "\t\t\t\t\t\t bit_pos);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\n"
                "\t\tusleep_range(dly, dly + 100);\n"
                "\t}\n"
                "\n"
                "\tpr_err(\"Timeout for PBS ACK/NACK for bit %d\\n\", bit_pos);\n"
                "\treturn -ETIMEDOUT;\n",
            ),
            (
                "error:\n"
                "\t/* Clear all the requested bitmap */\n"
                "\trc = qpnp_pbs_masked_write(pbs, pbs->base + PBS_CLIENT_SCRATCH1,\n"
                "\t\t\t\t\t\tbitmap, 0);\n"
                "\tif (rc < 0)\n"
                "\t\tpr_err(\"Failed to clear %x reg bit rc=%d\\n\",\n"
                "\t\t\t\t\tPBS_CLIENT_SCRATCH1, rc);\n",
                "error:\n"
                "\t/* Clear all the requested bitmap */\n"
                "\t{\n"
                "\t\tint clr_rc = qpnp_pbs_masked_write(pbs,\n"
                "\t\t\tpbs->base + PBS_CLIENT_SCRATCH1, bitmap, 0);\n"
                "\t\tif (clr_rc < 0)\n"
                "\t\t\tpr_err(\"Failed to clear %x reg bit rc=%d\\n\",\n"
                "\t\t\t\t\tPBS_CLIENT_SCRATCH1, clr_rc);\n"
                "\t\tif (!rc)\n"
                "\t\t\trc = clr_rc;\n"
                "\t}\n",
            ),
            (
                "static struct platform_driver qpnp_pbs_driver = {\n"
                "\t.driver\t= {\n"
                "\t\t.name\t\t= QPNP_PBS_DEV_NAME,\n"
                "\t\t.of_match_table\t= qpnp_pbs_match_table,\n"
                "\t},\n"
                "\t.probe\t= qpnp_pbs_probe,\n"
                "};\n",
                "static int qpnp_pbs_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qpnp_pbs *pbs = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tif (pbs) {\n"
                "\t\tmutex_lock(&pbs_list_lock);\n"
                "\t\tlist_del(&pbs->link);\n"
                "\t\tmutex_unlock(&pbs_list_lock);\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static struct platform_driver qpnp_pbs_driver = {\n"
                "\t.driver\t= {\n"
                "\t\t.name\t\t= QPNP_PBS_DEV_NAME,\n"
                "\t\t.of_match_table\t= qpnp_pbs_match_table,\n"
                "\t},\n"
                "\t.probe\t= qpnp_pbs_probe,\n"
                "\t.remove\t= qpnp_pbs_remove,\n"
                "};\n",
            ),
        ],
    )

    # =========================================================================
    # 20. Ramdump (drivers/soc/qcom/ramdump.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/ramdump.c",
        "/* COS17_R4_RAMDUMP_FIX */",
        "ramdump.c fix destroy_ramdump_device deref-before-check, strtab overflow, readers_left race, class/ioremap/seg leaks",
        [
            (
                "\t*pos = 0;\n"
                "\treset_ramdump_entry(entry);\n"
                "\treturn ret;\n",
                "\t*pos = 0; /* COS17_R4_RAMDUMP_FIX */\n"
                "\tmutex_lock(&rd_dev->consumer_lock);\n"
                "\tif (entry->data_ready)\n"
                "\t\treset_ramdump_entry(entry);\n"
                "\tmutex_unlock(&rd_dev->consumer_lock);\n"
                "\treturn ret;\n",
            ),
            (
                "\tramdump_class = class_create(THIS_MODULE, RAMDUMP_NAME);\n"
                "\tret = alloc_chrdev_region(&ramdump_dev, 0, RAMDUMP_NUM_DEVICES,\n"
                "\t\t\t\t  RAMDUMP_NAME);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_warn(\"%s: unable to allocate major\\n\", __func__);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tramdump_class = class_create(THIS_MODULE, RAMDUMP_NAME);\n"
                "\tif (IS_ERR(ramdump_class)) {\n"
                "\t\tret = PTR_ERR(ramdump_class);\n"
                "\t\tramdump_class = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tret = alloc_chrdev_region(&ramdump_dev, 0, RAMDUMP_NUM_DEVICES,\n"
                "\t\t\t\t  RAMDUMP_NAME);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_warn(\"%s: unable to allocate major\\n\", __func__);\n"
                "\t\tclass_destroy(ramdump_class);\n"
                "\t\tramdump_class = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "void destroy_ramdump_device(void *dev)\n"
                "{\n"
                "\tstruct ramdump_device *rd_dev = dev;\n"
                "\tint minor = MINOR(rd_dev->cdev.dev);\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(rd_dev))\n"
                "\t\treturn;\n",
                "void destroy_ramdump_device(void *dev)\n"
                "{\n"
                "\tstruct ramdump_device *rd_dev = dev;\n"
                "\tint minor;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(rd_dev))\n"
                "\t\treturn;\n"
                "\tminor = MINOR(rd_dev->cdev.dev);\n",
            ),
            (
                "\tif ((strtab == NULL) || (name == NULL))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tret = idx;\n"
                "\tidx += strlcpy((strtab + idx), name, MAX_NAME_LENGTH);\n"
                "\t*strtable_idx = idx + 1;\n",
                "\tif ((strtab == NULL) || (name == NULL))\n"
                "\t\treturn 0;\n"
                "\tif (idx < 0 || idx >= MAX_STRTBL_SIZE - 1)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tret = idx;\n"
                "\tidx += scnprintf(strtab + idx,\n"
                "\t\t\t min_t(size_t, MAX_NAME_LENGTH, MAX_STRTBL_SIZE - idx),\n"
                "\t\t\t \"%s\", name);\n"
                "\t*strtable_idx = idx + 1;\n",
            ),
            (
                "\t\t\t} else\n"
                "\t\t\t\tmemcpy_fromio(data + offset, ptr,\n"
                "\t\t\t\t\t      segment->size);\n"
                "\t\t}\n"
                "\t\toffset += segment->size;\n",
                "\t\t\t} else {\n"
                "\t\t\t\tmemcpy_fromio(data + offset, ptr,\n"
                "\t\t\t\t\t      segment->size);\n"
                "\t\t\t\tdevm_iounmap(dev, ptr);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\toffset += segment->size;\n",
            ),
            (
                "\t\t\t} else\n"
                "\t\t\t\tmemcpy_fromio(data + offset, ptr,\n"
                "\t\t\t\t\t      segment->size);\n"
                "\t\t}\n"
                "\n"
                "\t\toffset += phdr->p_filesz;\n",
                "\t\t\t} else {\n"
                "\t\t\t\tmemcpy_fromio(data + offset, ptr,\n"
                "\t\t\t\t\t      segment->size);\n"
                "\t\t\t\tdevm_iounmap(dev, ptr);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\toffset += phdr->p_filesz;\n",
            ),
            (
                "\tehdr = (struct elf32_hdr *)fw->data;\n"
                "\tphdrs = (struct elf32_phdr *)(ehdr + 1);\n"
                "\tINIT_LIST_HEAD(&head);\n"
                "\n"
                "\tfor (i = 0; i < ehdr->e_phnum; i++) {\n"
                "\t\tphdr = &phdrs[i];\n"
                "\n"
                "\t\tif (phdr->p_type != PT_LOAD)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif ((phdr->p_flags & QCOM_MDT_TYPE_MASK) == QCOM_MDT_TYPE_HASH)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (!phdr->p_memsz)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\n"
                "\t\tsegment = kzalloc(sizeof(*segment), GFP_KERNEL);\n"
                "\t\tif (!segment)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\n"
                "\t\tsegment->da = phdr->p_paddr;\n"
                "\t\tsegment->size = phdr->p_memsz;\n"
                "\n"
                "\t\tlist_add_tail(&segment->node, &head);\n"
                "\t}\n"
                "\tdo_elf_dump(&head, dev);\n"
                "\treturn 0;\n",
                "\tif (!fw || !fw->data || fw->size < sizeof(*ehdr))\n"
                "\t\treturn -EINVAL;\n"
                "\tehdr = (struct elf32_hdr *)fw->data;\n"
                "\tif (fw->size < sizeof(*ehdr) + (size_t)ehdr->e_phnum * sizeof(*phdrs))\n"
                "\t\treturn -EINVAL;\n"
                "\tphdrs = (struct elf32_phdr *)(ehdr + 1);\n"
                "\tINIT_LIST_HEAD(&head);\n"
                "\n"
                "\tfor (i = 0; i < ehdr->e_phnum; i++) {\n"
                "\t\tphdr = &phdrs[i];\n"
                "\n"
                "\t\tif (phdr->p_type != PT_LOAD)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif ((phdr->p_flags & QCOM_MDT_TYPE_MASK) == QCOM_MDT_TYPE_HASH)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (!phdr->p_memsz)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tsegment = kzalloc(sizeof(*segment), GFP_KERNEL);\n"
                "\t\tif (!segment) {\n"
                "\t\t\tstruct qcom_dump_segment *tmp;\n"
                "\n"
                "\t\t\tlist_for_each_entry_safe(segment, tmp, &head, node) {\n"
                "\t\t\t\tlist_del(&segment->node);\n"
                "\t\t\t\tkfree(segment);\n"
                "\t\t\t}\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\n"
                "\t\tsegment->da = phdr->p_paddr;\n"
                "\t\tsegment->size = phdr->p_memsz;\n"
                "\n"
                "\t\tlist_add_tail(&segment->node, &head);\n"
                "\t}\n"
                "\tdo_elf_dump(&head, dev);\n"
                "\t{\n"
                "\t\tstruct qcom_dump_segment *tmp;\n"
                "\n"
                "\t\tlist_for_each_entry_safe(segment, tmp, &head, node) {\n"
                "\t\t\tlist_del(&segment->node);\n"
                "\t\t\tkfree(segment);\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 21. RIMPS Memlat (drivers/soc/qcom/rimps_memlat.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/rimps_memlat.c",
        "/* COS17_R4_RIMPS_MEMLAT_FIX */",
        "rimps_memlat.c fix missing %s format crash, cpuhp deadlock/unlock, NULL handle, PMU leaks/UAF, probe & sysfs returns",
        [
            (
                "\tif (ret < 0) {\t\t\t\t\t\t\t\\\n"
                "\t\tpr_err(\"failed to set mon tunable %s, ret = %d\\n\",\t\\\n"
                "\t\t\t\t\t\t\"name\", ret);\t\t\\\n"
                "\t\tcount = 0;\t\t\t\t\t\t\\\n"
                "\t}\t\t\t\t\t\t\t\t\\\n"
                "\tmutex_unlock(&cpu_grp->mons_lock);\t\t\t\t\t\\\n"
                "\treturn count;\t\t\t\t\t\t\t\\\n",
                "\tif (ret < 0) { /* COS17_R4_RIMPS_MEMLAT_FIX */\t\t\t\\\n"
                "\t\tpr_err(\"failed to set mon tunable %s, ret = %d\\n\",\t\\\n"
                "\t\t\t\t\t\t#name, ret);\t\t\\\n"
                "\t\tmutex_unlock(&cpu_grp->mons_lock);\t\t\t\\\n"
                "\t\treturn ret;\t\t\t\t\t\t\\\n"
                "\t}\t\t\t\t\t\t\t\t\\\n"
                "\tmutex_unlock(&cpu_grp->mons_lock);\t\t\t\t\t\\\n"
                "\treturn count;\t\t\t\t\t\t\t\\\n",
            ),
            (
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"failed to set mon tunable %s, ret = %d\\n\",\n"
                "\t\t\t\t\t\t\"name\", ret);\n"
                "\t\tcount = 0;\n"
                "\t}\n"
                "\tmutex_unlock(&cpu_grp->mons_lock);\n"
                "\treturn count;\n"
                "}\n"
                "\n"
                "static ssize_t store_max_freq",
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"failed to set min_freq tunable, ret = %d\\n\", ret);\n"
                "\t\tmutex_unlock(&cpu_grp->mons_lock);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tmutex_unlock(&cpu_grp->mons_lock);\n"
                "\treturn count;\n"
                "}\n"
                "\n"
                "static ssize_t store_max_freq",
            ),
            (
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"failed to set max_freq tunable %s, ret = %d\\n\", ret);\n"
                "\t\tcount = 0;\n"
                "\t}\n"
                "\n"
                "\tmutex_unlock(&cpu_grp->mons_lock);\n"
                "\treturn count;\n",
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"failed to set max_freq tunable %s, ret = %d\\n\",\n"
                "\t\t       mon->mon_name, ret);\n"
                "\t\tmutex_unlock(&cpu_grp->mons_lock);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tmutex_unlock(&cpu_grp->mons_lock);\n"
                "\treturn count;\n",
            ),
            (
                "\tif (!ops)\n"
                "\t\treturn 0;\n",
                "\tif (!ops)\n"
                "\t\treturn -ENODEV;\n",
            ),
            (
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"failed to set log level ret = %d\\n\", ret);\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"failed to set log level ret = %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\t\tpevent = set_event(cpu_grp->common_ev_ids[INST_IDX],\n"
                "\t\t\t\t\t\tcpu, attr);\n"
                "\t\tif (!pevent || IS_ERR(pevent))\n"
                "\t\t\treturn -ENODEV;\n"
                "\n"
                "\t\tcpus_data->common_evs[INST_IDX] = pevent;\n"
                "\t\tpmu[INST_IDX].event_id = cpu_grp->common_ev_ids[INST_IDX];\n"
                "\t\tpmu[INST_IDX].hw_cntr_idx = pevent->hw.idx + 1;\n"
                "\n"
                "\t\tpevent = set_event(cpu_grp->common_ev_ids[CYC_IDX], cpu, attr);\n"
                "\t\tif (!pevent || IS_ERR(pevent)) {\n"
                "\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\tcpus_data->common_evs[INST_IDX]);\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\t}\n"
                "\n"
                "\t\tcpus_data->common_evs[CYC_IDX] = pevent;\n"
                "\t\tpmu[CYC_IDX].event_id = cpu_grp->common_ev_ids[CYC_IDX];\n"
                "\t\tpmu[CYC_IDX].hw_cntr_idx = pevent->hw.idx;\n"
                "\n"
                "\t\tif (cpu_grp->common_ev_ids[STALL_IDX] != INVALID_PMU_EVENT_ID) {\n"
                "\t\t\tpevent = set_event(cpu_grp->common_ev_ids[STALL_IDX], cpu, attr);\n"
                "\t\t\tif (!pevent || IS_ERR(pevent)) {\n"
                "\t\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\tcpus_data->common_evs[INST_IDX]);\n"
                "\t\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\tcpus_data->common_evs[CYC_IDX]);\n"
                "\t\t\t\treturn -ENODEV;\n"
                "\t\t\t}\n",
                "\t\tpevent = set_event(cpu_grp->common_ev_ids[INST_IDX],\n"
                "\t\t\t\t\t\tcpu, attr);\n"
                "\t\tif (!pevent || IS_ERR(pevent)) {\n"
                "\t\t\tkfree(attr);\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\t}\n"
                "\n"
                "\t\tcpus_data->common_evs[INST_IDX] = pevent;\n"
                "\t\tpmu[INST_IDX].event_id = cpu_grp->common_ev_ids[INST_IDX];\n"
                "\t\tpmu[INST_IDX].hw_cntr_idx = pevent->hw.idx + 1;\n"
                "\n"
                "\t\tpevent = set_event(cpu_grp->common_ev_ids[CYC_IDX], cpu, attr);\n"
                "\t\tif (!pevent || IS_ERR(pevent)) {\n"
                "\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\tcpus_data->common_evs[INST_IDX]);\n"
                "\t\t\tcpus_data->common_evs[INST_IDX] = NULL;\n"
                "\t\t\tkfree(attr);\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\t}\n"
                "\n"
                "\t\tcpus_data->common_evs[CYC_IDX] = pevent;\n"
                "\t\tpmu[CYC_IDX].event_id = cpu_grp->common_ev_ids[CYC_IDX];\n"
                "\t\tpmu[CYC_IDX].hw_cntr_idx = pevent->hw.idx;\n"
                "\n"
                "\t\tif (cpu_grp->common_ev_ids[STALL_IDX] != INVALID_PMU_EVENT_ID) {\n"
                "\t\t\tpevent = set_event(cpu_grp->common_ev_ids[STALL_IDX], cpu, attr);\n"
                "\t\t\tif (!pevent || IS_ERR(pevent)) {\n"
                "\t\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\tcpus_data->common_evs[INST_IDX]);\n"
                "\t\t\t\tcpus_data->common_evs[INST_IDX] = NULL;\n"
                "\t\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\tcpus_data->common_evs[CYC_IDX]);\n"
                "\t\t\t\tcpus_data->common_evs[CYC_IDX] = NULL;\n"
                "\t\t\t\tkfree(attr);\n"
                "\t\t\t\treturn -ENODEV;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\tpevent = set_event(mon->mon_ev_ids[MISS_IDX], cpu, attr);\n"
                "\t\tif (!pevent || IS_ERR(pevent))\n"
                "\t\t\treturn -ENODEV;\n"
                "\n"
                "\t\tev_data->mon_evs[MISS_IDX] = pevent;\n"
                "\t\tpmu[MISS_IDX].event_id = mon->mon_ev_ids[MISS_IDX];\n"
                "\t\tpmu[MISS_IDX].hw_cntr_idx = pevent->hw.idx + 1;\n"
                "\n"
                "\t\tif (mon->mon_ev_ids[L2WB_IDX] != INVALID_PMU_EVENT_ID) {\n"
                "\t\t\tpevent = set_event(mon->mon_ev_ids[L2WB_IDX],\n"
                "\t\t\t\t\t\tcpu, attr);\n"
                "\t\t\tif (!pevent || IS_ERR(pevent)) {\n"
                "\t\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\tev_data->mon_evs[MISS_IDX]);\n"
                "\t\t\t\treturn -ENODEV;\n"
                "\t\t\t}\n"
                "\t\t\tev_data->mon_evs[L2WB_IDX] = pevent;\n"
                "\t\t\tpmu[L2WB_IDX].event_id = mon->mon_ev_ids[L2WB_IDX];\n"
                "\t\t\tpmu[L2WB_IDX].hw_cntr_idx = pevent->hw.idx + 1;\n"
                "\t\t} else {\n"
                "\t\t\tev_data->mon_evs[L2WB_IDX] = NULL;\n"
                "\t\t\tpmu[L2WB_IDX].event_id = INVALID_PMU_EVENT_ID;\n"
                "\t\t\tpmu[L2WB_IDX].hw_cntr_idx = INVALID_PMU_HW_IDX;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (mon->mon_ev_ids[L3_ACCESS_IDX] != INVALID_PMU_EVENT_ID) {\n"
                "\n"
                "\t\t\tpevent = set_event(mon->mon_ev_ids[L3_ACCESS_IDX],\n"
                "\t\t\t\t\t\tcpu, attr);\n"
                "\t\t\tif (!pevent || IS_ERR(pevent)) {\n"
                "\t\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\tev_data->mon_evs[MISS_IDX]);\n"
                "\t\t\t\tif (ev_data->mon_evs[L2WB_IDX])\n"
                "\t\t\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\t\tev_data->mon_evs[L2WB_IDX]);\n"
                "\t\t\t\treturn -ENODEV;\n"
                "\t\t\t}\n",
                "\t\tpevent = set_event(mon->mon_ev_ids[MISS_IDX], cpu, attr);\n"
                "\t\tif (!pevent || IS_ERR(pevent)) {\n"
                "\t\t\tkfree(attr);\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\t}\n"
                "\n"
                "\t\tev_data->mon_evs[MISS_IDX] = pevent;\n"
                "\t\tpmu[MISS_IDX].event_id = mon->mon_ev_ids[MISS_IDX];\n"
                "\t\tpmu[MISS_IDX].hw_cntr_idx = pevent->hw.idx + 1;\n"
                "\n"
                "\t\tif (mon->mon_ev_ids[L2WB_IDX] != INVALID_PMU_EVENT_ID) {\n"
                "\t\t\tpevent = set_event(mon->mon_ev_ids[L2WB_IDX],\n"
                "\t\t\t\t\t\tcpu, attr);\n"
                "\t\t\tif (!pevent || IS_ERR(pevent)) {\n"
                "\t\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\tev_data->mon_evs[MISS_IDX]);\n"
                "\t\t\t\tev_data->mon_evs[MISS_IDX] = NULL;\n"
                "\t\t\t\tkfree(attr);\n"
                "\t\t\t\treturn -ENODEV;\n"
                "\t\t\t}\n"
                "\t\t\tev_data->mon_evs[L2WB_IDX] = pevent;\n"
                "\t\t\tpmu[L2WB_IDX].event_id = mon->mon_ev_ids[L2WB_IDX];\n"
                "\t\t\tpmu[L2WB_IDX].hw_cntr_idx = pevent->hw.idx + 1;\n"
                "\t\t} else {\n"
                "\t\t\tev_data->mon_evs[L2WB_IDX] = NULL;\n"
                "\t\t\tpmu[L2WB_IDX].event_id = INVALID_PMU_EVENT_ID;\n"
                "\t\t\tpmu[L2WB_IDX].hw_cntr_idx = INVALID_PMU_HW_IDX;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (mon->mon_ev_ids[L3_ACCESS_IDX] != INVALID_PMU_EVENT_ID) {\n"
                "\n"
                "\t\t\tpevent = set_event(mon->mon_ev_ids[L3_ACCESS_IDX],\n"
                "\t\t\t\t\t\tcpu, attr);\n"
                "\t\t\tif (!pevent || IS_ERR(pevent)) {\n"
                "\t\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\tev_data->mon_evs[MISS_IDX]);\n"
                "\t\t\t\tev_data->mon_evs[MISS_IDX] = NULL;\n"
                "\t\t\t\tif (ev_data->mon_evs[L2WB_IDX]) {\n"
                "\t\t\t\t\tperf_event_release_kernel(\n"
                "\t\t\t\t\t\tev_data->mon_evs[L2WB_IDX]);\n"
                "\t\t\t\t\tev_data->mon_evs[L2WB_IDX] = NULL;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tkfree(attr);\n"
                "\t\t\t\treturn -ENODEV;\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (!cpu_grp)\n"
                "\t\tgoto exit;\n"
                "\n"
                "\tops = cpu_grp->handle->memlat_ops;\n",
                "\tif (!cpu_grp || !cpu_grp->handle)\n"
                "\t\tgoto exit;\n"
                "\n"
                "\tops = cpu_grp->handle->memlat_ops;\n",
            ),
            (
                "static int memlat_event_cpu_hp_init(void)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tret = cpuhp_setup_state_nocalls(CPUHP_AP_ONLINE_DYN,\n",
                "static int memlat_event_cpu_hp_init(void)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tret = cpuhp_setup_state_nocalls_cpuslocked(CPUHP_AP_ONLINE_DYN,\n",
            ),
            (
                "\tif (!lpm_hp_notifier_registered) {\n"
                "\t\tget_online_cpus();\n"
                "\t\tret = memlat_event_cpu_hp_init();\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(dev, \"failed to register to hp\\n\");\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tcpu_pm_register_notifier(&memlat_event_idle_nb);\n"
                "\t\tlpm_hp_notifier_registered = true;\n"
                "\t\tput_online_cpus();\n"
                "\t}\n",
                "\tif (!lpm_hp_notifier_registered) {\n"
                "\t\tget_online_cpus();\n"
                "\t\tret = memlat_event_cpu_hp_init();\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tput_online_cpus();\n"
                "\t\t\tdev_err(dev, \"failed to register to hp\\n\");\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tcpu_pm_register_notifier(&memlat_event_idle_nb);\n"
                "\t\tlpm_hp_notifier_registered = true;\n"
                "\t\tput_online_cpus();\n"
                "\t}\n",
            ),
            (
                "\t\t\tkobject_put(rimps_kobj);\n"
                "\t\t\treturn -ENODEV;\n",
                "\t\t\tkobject_put(rimps_kobj);\n"
                "\t\t\trimps_kobj = NULL;\n"
                "\t\t\treturn -ENODEV;\n",
            ),
            (
                "\tmon = &cpu_grp->mons[cpu_grp->num_inited_mons];\n",
                "\tif (cpu_grp->num_inited_mons >= cpu_grp->num_mons)\n"
                "\t\treturn -EINVAL;\n"
                "\tmon = &cpu_grp->mons[cpu_grp->num_inited_mons];\n",
            ),
            (
                "\tsetup_mon_pmu_events(mon, &mon->cpus, false);\n",
                "\tret = setup_mon_pmu_events(mon, &mon->cpus, false);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n",
            ),
            (
                "\tret = kobject_init_and_add(&mon->kobj, &ktype_mon,\n"
                "\t\t\t   &cpu_grp->kobj, \"%s\", mon->mon_name);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n",
                "\tret = kobject_init_and_add(&mon->kobj, &ktype_mon,\n"
                "\t\t\t   &cpu_grp->kobj, \"%s\", mon->mon_name);\n"
                "\tif (ret < 0) {\n"
                "\t\tkobject_put(&mon->kobj);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tcase MEMLAT_CPU_GRP:\n"
                "\t\tret = memlat_cpu_grp_probe(pdev);\n"
                "\t\tif (of_get_available_child_count(dev->of_node))\n"
                "\t\t\tof_platform_populate(dev->of_node, NULL, NULL, dev);\n"
                "\t\tbreak;\n",
                "\tcase MEMLAT_CPU_GRP:\n"
                "\t\tret = memlat_cpu_grp_probe(pdev);\n"
                "\t\tif (!ret && of_get_available_child_count(dev->of_node))\n"
                "\t\t\tof_platform_populate(dev->of_node, NULL, NULL, dev);\n"
                "\t\tbreak;\n",
            ),
        ],
    )

    # =========================================================================
    # 22. Sensors SSC & Service Locator (sensors_ssc.c, service-locator.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/sensors_ssc.c",
        "/* COS17_R4_SENSORS_SSC_FIX */",
        "sensors_ssc.c fix ERR_PTR pil_h, slpi_private/workqueue teardown order, cdev_alloc UAF, and kobject leak",
        [
            (
                "\tpriv->pil_h = subsystem_get_with_fwname(\"slpi\", firmware_name);\n"
                "\tif (IS_ERR(priv->pil_h)) {\n"
                "\t\tdev_err(&pdev->dev, \"%s: pil get failed,\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\tpriv->pil_h = subsystem_get_with_fwname(\"slpi\", firmware_name); /* COS17_R4_SENSORS_SSC_FIX */\n"
                "\tif (IS_ERR(priv->pil_h)) {\n"
                "\t\tpriv->pil_h = NULL;\n"
                "\t\tdev_err(&pdev->dev, \"%s: pil get failed,\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto fail;\n"
                "\t}\n",
            ),
            (
                "\tret = sysfs_create_group(priv->boot_slpi_obj, priv->attr_group);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"%s: sysfs create group failed %d\\n\",\n"
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\tgoto error_return;\n"
                "\t}\n"
                "\n"
                "\tslpi_private = pdev;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "error_return:\n"
                "\n"
                "\tif (priv->boot_slpi_obj) {\n"
                "\t\tkobject_del(priv->boot_slpi_obj);\n"
                "\t\tpriv->boot_slpi_obj = NULL;\n"
                "\t}\n",
                "\tslpi_private = pdev;\n"
                "\tret = sysfs_create_group(priv->boot_slpi_obj, priv->attr_group);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"%s: sysfs create group failed %d\\n\",\n"
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\tslpi_private = NULL;\n"
                "\t\tgoto error_return;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "error_return:\n"
                "\n"
                "\tif (priv->boot_slpi_obj) {\n"
                "\t\tkobject_put(priv->boot_slpi_obj);\n"
                "\t\tpriv->boot_slpi_obj = NULL;\n"
                "\t}\n",
            ),
            (
                "\tif (priv->boot_slpi_obj) {\n"
                "\t\tsysfs_remove_group(priv->boot_slpi_obj, priv->attr_group);\n"
                "\t\tkobject_del(priv->boot_slpi_obj);\n"
                "\t\tpriv->boot_slpi_obj = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
                "\tif (priv->boot_slpi_obj) {\n"
                "\t\tsysfs_remove_group(priv->boot_slpi_obj, priv->attr_group);\n"
                "\t\tkobject_put(priv->boot_slpi_obj);\n"
                "\t\tpriv->boot_slpi_obj = NULL;\n"
                "\t}\n"
                "\tslpi_private = NULL;\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tcdev_init(sns_ctl.cdev, &sensors_ssc_fops);\n"
                "\tsns_ctl.cdev->owner = THIS_MODULE;\n"
                "\n"
                "\tret = cdev_add(sns_ctl.cdev, sns_ctl.dev_num, 1);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: cdev_add fail.\\n\", __func__);\n"
                "\t\tgoto cdev_add_err;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "cdev_add_err:\n"
                "\tkfree(sns_ctl.cdev);\n"
                "cdev_alloc_err:\n"
                "\tdevice_destroy(sns_ctl.dev_class, sns_ctl.dev_num);\n"
                "device_create_err:\n"
                "\tunregister_chrdev_region(sns_ctl.dev_num, 1);\n"
                "alloc_chrdev_region_err:\n"
                "\tclass_destroy(sns_ctl.dev_class);\n"
                "res_err:\n"
                "\tslpi_loader_remove(pdev);\n"
                "\tcancel_work_sync(&slpi_ldr_work);\n"
                "\treturn -ENODEV;\n"
                "}\n"
                "\n"
                "static int sensors_ssc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tslpi_loader_remove(pdev);\n"
                "\tcancel_work_sync(&slpi_ldr_work);\n"
                "\tcdev_del(sns_ctl.cdev);\n"
                "\tkfree(sns_ctl.cdev);\n"
                "\tsns_ctl.cdev = NULL;\n",
                "\tsns_ctl.cdev->ops = &sensors_ssc_fops;\n"
                "\tsns_ctl.cdev->owner = THIS_MODULE;\n"
                "\n"
                "\tret = cdev_add(sns_ctl.cdev, sns_ctl.dev_num, 1);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: cdev_add fail.\\n\", __func__);\n"
                "\t\tgoto cdev_add_err;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "cdev_add_err:\n"
                "\tkobject_put(&sns_ctl.cdev->kobj);\n"
                "\tsns_ctl.cdev = NULL;\n"
                "cdev_alloc_err:\n"
                "\tdevice_destroy(sns_ctl.dev_class, sns_ctl.dev_num);\n"
                "device_create_err:\n"
                "\tunregister_chrdev_region(sns_ctl.dev_num, 1);\n"
                "alloc_chrdev_region_err:\n"
                "\tclass_destroy(sns_ctl.dev_class);\n"
                "res_err:\n"
                "\tcancel_work_sync(&slpi_ldr_work);\n"
                "\tslpi_loader_remove(pdev);\n"
                "\treturn -ENODEV;\n"
                "}\n"
                "\n"
                "static int sensors_ssc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tcancel_work_sync(&slpi_ldr_work);\n"
                "\tslpi_loader_remove(pdev);\n"
                "\tcdev_del(sns_ctl.cdev);\n"
                "\tsns_ctl.cdev = NULL;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/service-locator.c",
        "/* COS17_R4_SVC_LOCATOR_FIX */",
        "service-locator.c fix multi-page pagination OOB/loop and signal QMI handle leak",
        [
            (
                "\tfor (i = offset; i < resp->domain_list_len; i++) {\n"
                "\t\tpd->domain_list[i].instance_id =\n"
                "\t\t\t\t\tresp->domain_list[i].instance_id;\n"
                "\t\tstrlcpy(pd->domain_list[i].name, resp->domain_list[i].name,\n"
                "\t\t\tQMI_SERVREG_LOC_NAME_LENGTH_V01 + 1);\n"
                "\t\tpd->domain_list[i].service_data_valid =\n"
                "\t\t\t\t\tresp->domain_list[i].service_data_valid;\n"
                "\t\tpd->domain_list[i].service_data =\n"
                "\t\t\t\t\tresp->domain_list[i].service_data;\n"
                "\t}\n",
                "\tfor (i = 0; i < resp->domain_list_len &&\n"
                "\t     i < QMI_SERVREG_LOC_LIST_LENGTH_V01 &&\n"
                "\t     (offset + i) < pd->total_domains; i++) { /* COS17_R4_SVC_LOCATOR_FIX */\n"
                "\t\tpd->domain_list[offset + i].instance_id =\n"
                "\t\t\t\t\tresp->domain_list[i].instance_id;\n"
                "\t\tstrlcpy(pd->domain_list[offset + i].name, resp->domain_list[i].name,\n"
                "\t\t\tQMI_SERVREG_LOC_NAME_LENGTH_V01 + 1);\n"
                "\t\tpd->domain_list[offset + i].service_data_valid =\n"
                "\t\t\t\t\tresp->domain_list[i].service_data_valid;\n"
                "\t\tpd->domain_list[offset + i].service_data =\n"
                "\t\t\t\t\tresp->domain_list[i].service_data;\n"
                "\t}\n",
            ),
            (
                "\tdo {\n"
                "\t\treq->domain_offset += domains_read;\n",
                "\tdo {\n"
                "\t\treq->domain_offset = domains_read;\n",
            ),
            (
                "\t\tif (resp->domain_list_len >  resp->total_domains) {\n"
                "\t\t\t/* Always read total_domains from the response msg */\n"
                "\t\t\tresp->domain_list_len = resp->total_domains;\n"
                "\t\t}\n"
                "\t\t/* Copy the response*/\n"
                "\t\tstore_get_domain_list_response(pd, resp, domains_read);\n"
                "\t\tdomains_read += resp->domain_list_len;\n"
                "\t} while (domains_read < resp->total_domains);\n",
                "\t\tif (resp->domain_list_len > QMI_SERVREG_LOC_LIST_LENGTH_V01)\n"
                "\t\t\tresp->domain_list_len = QMI_SERVREG_LOC_LIST_LENGTH_V01;\n"
                "\t\tif (resp->domain_list_len > pd->total_domains - domains_read)\n"
                "\t\t\tresp->domain_list_len = pd->total_domains - domains_read;\n"
                "\t\tif (!resp->domain_list_len)\n"
                "\t\t\tbreak;\n"
                "\t\t/* Copy the response*/\n"
                "\t\tstore_get_domain_list_response(pd, resp, domains_read);\n"
                "\t\tdomains_read += resp->domain_list_len;\n"
                "\t} while (domains_read < pd->total_domains);\n",
            ),
            (
                "\tif (rc < 0) {\n"
                "\t\tpr_err(\"Wait for locator service interrupted by signal\\n\");\n"
                "\t\tgoto inited;\n"
                "\t}\n",
                "\tif (rc < 0) {\n"
                "\t\tpr_err(\"Wait for locator service interrupted by signal\\n\");\n"
                "\t\tqmi_handle_release(&service_locator.clnt_handle);\n"
                "\t\tgoto inited;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 23. SMCInvoke (drivers/soc/qcom/smcinvoke.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/smcinvoke.c",
        "/* COS17_R4_SMCINVOKE_FIX */",
        "smcinvoke.c fix dma_buf_fd UAF/flags, context_type check, OOB bounds, PAGE_ALIGN wrap, ID loops, probe/exit order",
        [
            (
                "#define SMCINVOKE_TZ_MIN_BUF_SIZE       4096\n",
                "#define SMCINVOKE_TZ_MIN_BUF_SIZE       4096\n"
                "#define SMCINVOKE_TZ_MAX_BUF_SIZE       (4 * 1024 * 1024)\n",
            ),
            (
                "static uint16_t next_cb_server_id_locked(void)\n"
                "{\n"
                "\tif (g_last_cb_server_id == CBOBJ_SERVER_ID_END)\n"
                "\t\tg_last_cb_server_id = CBOBJ_SERVER_ID_START;\n"
                "\n"
                "\twhile (find_cb_server_locked(++g_last_cb_server_id))\n"
                "\t\t;\n"
                "\n"
                "\treturn g_last_cb_server_id;\n"
                "}\n",
                "static uint16_t next_cb_server_id_locked(void)\n"
                "{\n"
                "\tuint32_t tries = 0; /* COS17_R4_SMCINVOKE_FIX */\n"
                "\n"
                "\tdo {\n"
                "\t\tif (g_last_cb_server_id >= CBOBJ_SERVER_ID_END)\n"
                "\t\t\tg_last_cb_server_id = CBOBJ_SERVER_ID_START;\n"
                "\t\telse\n"
                "\t\t\tg_last_cb_server_id++;\n"
                "\t} while (find_cb_server_locked(g_last_cb_server_id) &&\n"
                "\t\t ++tries < (CBOBJ_SERVER_ID_END - CBOBJ_SERVER_ID_START));\n"
                "\n"
                "\treturn g_last_cb_server_id;\n"
                "}\n",
            ),
            (
                "static uint32_t next_mem_region_obj_id_locked(void)\n"
                "{\n"
                "\tif (g_last_mem_rgn_id == MAX_LOCAL_OBJ_ID)\n"
                "\t\tg_last_mem_rgn_id = 0;\n"
                "\n"
                "\twhile (find_mem_obj_locked(++g_last_mem_rgn_id, SMCINVOKE_MEM_RGN_OBJ))\n"
                "\t\t;\n"
                "\n"
                "\treturn g_last_mem_rgn_id;\n"
                "}\n"
                "\n"
                "static uint32_t next_mem_map_obj_id_locked(void)\n"
                "{\n"
                "\tif (g_last_mem_map_obj_id == MAX_LOCAL_OBJ_ID)\n"
                "\t\tg_last_mem_map_obj_id = 0;\n"
                "\n"
                "\twhile (find_mem_obj_locked(++g_last_mem_map_obj_id,\n"
                "\t\t\t\t\tSMCINVOKE_MEM_MAP_OBJ))\n"
                "\t\t;\n"
                "\n"
                "\treturn g_last_mem_map_obj_id;\n"
                "}\n",
                "static uint32_t next_mem_region_obj_id_locked(void)\n"
                "{\n"
                "\tuint32_t tries = 0;\n"
                "\n"
                "\tdo {\n"
                "\t\tif (g_last_mem_rgn_id >= MAX_LOCAL_OBJ_ID)\n"
                "\t\t\tg_last_mem_rgn_id = 0;\n"
                "\t\tg_last_mem_rgn_id++;\n"
                "\t} while (find_mem_obj_locked(g_last_mem_rgn_id, SMCINVOKE_MEM_RGN_OBJ) &&\n"
                "\t\t ++tries < MAX_LOCAL_OBJ_ID);\n"
                "\n"
                "\treturn g_last_mem_rgn_id;\n"
                "}\n"
                "\n"
                "static uint32_t next_mem_map_obj_id_locked(void)\n"
                "{\n"
                "\tuint32_t tries = 0;\n"
                "\n"
                "\tdo {\n"
                "\t\tif (g_last_mem_map_obj_id >= MAX_LOCAL_OBJ_ID)\n"
                "\t\t\tg_last_mem_map_obj_id = 0;\n"
                "\t\tg_last_mem_map_obj_id++;\n"
                "\t} while (find_mem_obj_locked(g_last_mem_map_obj_id,\n"
                "\t\t\t\t     SMCINVOKE_MEM_MAP_OBJ) &&\n"
                "\t\t ++tries < MAX_LOCAL_OBJ_ID);\n"
                "\n"
                "\treturn g_last_mem_map_obj_id;\n"
                "}\n",
            ),
            (
                "\tif (mem_obj->sgt)\n"
                "\t\tdma_buf_unmap_attachment(mem_obj->buf_attach,\n"
                "\t\t\t\t\tmem_obj->sgt, DMA_BIDIRECTIONAL);\n"
                "\tif (mem_obj->buf_attach)\n"
                "\t\tdma_buf_detach(mem_obj->dma_buf, mem_obj->buf_attach);\n",
                "\tif (mem_obj->sgt) {\n"
                "\t\tdma_buf_unmap_attachment(mem_obj->buf_attach,\n"
                "\t\t\t\t\tmem_obj->sgt, DMA_BIDIRECTIONAL);\n"
                "\t\tmem_obj->sgt = NULL;\n"
                "\t}\n"
                "\tif (mem_obj->buf_attach) {\n"
                "\t\tdma_buf_detach(mem_obj->dma_buf, mem_obj->buf_attach);\n"
                "\t\tmem_obj->buf_attach = NULL;\n"
                "\t}\n",
            ),
            (
                "\t\tif (mem_obj != NULL) {\n"
                "\t\t\tunsigned long flags = 0;\n"
                "\t\t\tint fd;\n"
                "\n"
                "\t\t\tif (dma_buf_get_flags(mem_obj->dma_buf, &flags))\n"
                "\t\t\t\tgoto exit_lock;\n"
                "\t\t\tfd = dma_buf_fd(mem_obj->dma_buf, flags);\n"
                "\n"
                "\t\t\tif (fd < 0)\n"
                "\t\t\t\tgoto exit_lock;\n"
                "\t\t\t*uhandle = fd;\n"
                "\t\t\tret = 0;\n"
                "\t\t}\n",
                "\t\tif (mem_obj != NULL) {\n"
                "\t\t\tint fd;\n"
                "\n"
                "\t\t\tget_dma_buf(mem_obj->dma_buf);\n"
                "\t\t\tfd = dma_buf_fd(mem_obj->dma_buf, O_CLOEXEC);\n"
                "\t\t\tif (fd < 0) {\n"
                "\t\t\t\tdma_buf_put(mem_obj->dma_buf);\n"
                "\t\t\t\tgoto exit_lock;\n"
                "\t\t\t}\n"
                "\t\t\t*uhandle = fd;\n"
                "\t\t\tret = 0;\n"
                "\t\t}\n",
            ),
            (
                "\tif (msg->hdr.counts != OBJECT_COUNTS_PACK(0, 1, 1, 1) ||\n"
                "\t\t(buf_len - msg->args[0].b.offset <  msg->args[0].b.size)) {\n",
                "\tif (msg->hdr.counts != OBJECT_COUNTS_PACK(0, 1, 1, 1) ||\n"
                "\t    msg->args[0].b.offset > buf_len ||\n"
                "\t    (buf_len - msg->args[0].b.offset < msg->args[0].b.size) ||\n"
                "\t    msg->args[0].b.size < sizeof(*ob)) {\n",
            ),
            (
                "\treturn PAGE_ALIGN(total_size);\n",
                "\tif (PAGE_ALIGN(total_size) < total_size)\n"
                "\t\treturn 0;\n"
                "\treturn PAGE_ALIGN(total_size);\n",
            ),
            (
                "\t\tif (tmp_arg.b.size > tz_args[i].b.size)\n"
                "\t\t\tgoto out;\n"
                "\t\tif (copy_from_user((uint8_t *)(tzcb_req) + tz_args[i].b.offset,\n",
                "\t\tif (tmp_arg.b.size > tz_args[i].b.size ||\n"
                "\t\t    tz_args[i].b.offset > cb_txn->cb_req_bytes ||\n"
                "\t\t    tmp_arg.b.size > cb_txn->cb_req_bytes - tz_args[i].b.offset)\n"
                "\t\t\tgoto out;\n"
                "\t\tif (copy_from_user((uint8_t *)(tzcb_req) + tz_args[i].b.offset,\n",
            ),
            (
                "\tstruct smcinvoke_piggyback_msg *msg = buf;\n"
                "\tint32_t *objs = msg->objs;\n"
                "\n"
                "\tfor (i = 0; i < msg->counts; i++) {\n",
                "\tstruct smcinvoke_piggyback_msg *msg = buf;\n"
                "\tint32_t *objs = msg->objs;\n"
                "\n"
                "\tif (buf_size < sizeof(*msg))\n"
                "\t\treturn;\n"
                "\tif (msg->counts > (buf_size - sizeof(*msg)) / sizeof(int32_t))\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (i = 0; i < msg->counts; i++) {\n",
            ),
            (
                "\tif (_IOC_SIZE(cmd) != sizeof(int32_t))\n"
                "\t\treturn -EINVAL;\n",
                "\tif (_IOC_SIZE(cmd) != sizeof(int32_t) || !filp_data ||\n"
                "\t    filp_data->context_type != SMCINVOKE_OBJ_TYPE_SERVER)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (g_max_cb_buf_size < server_req.cb_buf_size)\n"
                "\t\tg_max_cb_buf_size = server_req.cb_buf_size;\n"
                "\n"
                "\tmutex_unlock(&g_smcinvoke_lock);\n"
                "\tret = get_fd_for_obj(SMCINVOKE_OBJ_TYPE_SERVER,\n"
                "\t\t\t\tserver_info->server_id, &server_fd);\n"
                "\n"
                "\tif (ret)\n"
                "\t\trelease_cb_server(server_info->server_id);\n"
                "\n"
                "\treturn server_fd;\n",
                "\tif (server_req.cb_buf_size > SMCINVOKE_TZ_MAX_BUF_SIZE) {\n"
                "\t\tserver_req.cb_buf_size = SMCINVOKE_TZ_MAX_BUF_SIZE;\n"
                "\t\tserver_info->cb_buf_size = SMCINVOKE_TZ_MAX_BUF_SIZE;\n"
                "\t}\n"
                "\tif (g_max_cb_buf_size < server_req.cb_buf_size)\n"
                "\t\tg_max_cb_buf_size = server_req.cb_buf_size;\n"
                "\n"
                "\tmutex_unlock(&g_smcinvoke_lock);\n"
                "\tret = get_fd_for_obj(SMCINVOKE_OBJ_TYPE_SERVER,\n"
                "\t\t\t\tserver_info->server_id, &server_fd);\n"
                "\n"
                "\tif (ret) {\n"
                "\t\trelease_cb_server(server_info->server_id);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn server_fd;\n",
            ),
            (
                "\tprocess_piggyback_data(out_buf, SMCINVOKE_TZ_MIN_BUF_SIZE);\n"
                "out:\n",
                "\tif (!ret)\n"
                "\t\tprocess_piggyback_data(out_buf, SMCINVOKE_TZ_MIN_BUF_SIZE);\n"
                "out:\n",
            ),
            (
                "\trc = dma_set_mask_and_coherent(&pdev->dev, DMA_BIT_MASK(64));\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"dma_set_mask_and_coherent failed %d\\n\", rc);\n"
                "\t\tgoto exit_destroy_device;\n"
                "\t}\n",
                "\trc = dma_set_mask_and_coherent(&pdev->dev, DMA_BIT_MASK(64));\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"dma_set_mask_and_coherent failed %d\\n\", rc);\n"
                "\t\tcdev_del(&smcinvoke_cdev);\n"
                "\t\tgoto exit_destroy_device;\n"
                "\t}\n",
            ),
            (
                "static void smcinvoke_exit(void)\n"
                "{\n"
                "\tipc_log_context_destroy(ipc_logging_context);\n"
                "\tplatform_driver_unregister(&smcinvoke_plat_driver);\n"
                "}\n",
                "static void smcinvoke_exit(void)\n"
                "{\n"
                "\tplatform_driver_unregister(&smcinvoke_plat_driver);\n"
                "\tipc_log_context_destroy(ipc_logging_context);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 24. SMSM (drivers/soc/qcom/smsm.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/smsm.c",
        "/* COS17_R4_SMSM_FIX */",
        "smsm.c fix IRQ-before-domain race, local_host OOB, and size mul overflow",
        [
            (
                "\tret = devm_request_threaded_irq(smsm->dev, irq,\n"
                "\t\t\t\t\tNULL, smsm_intr,\n"
                "\t\t\t\t\tIRQF_ONESHOT,\n"
                "\t\t\t\t\t\"smsm\", (void *)entry);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(smsm->dev, \"failed to request interrupt\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tentry->domain = irq_domain_add_linear(node, 32, &smsm_irq_ops, entry);\n"
                "\tif (!entry->domain) {\n"
                "\t\tdev_err(smsm->dev, \"failed to add irq_domain\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\tentry->domain = irq_domain_add_linear(node, 32, &smsm_irq_ops, entry); /* COS17_R4_SMSM_FIX */\n"
                "\tif (!entry->domain) {\n"
                "\t\tdev_err(smsm->dev, \"failed to add irq_domain\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tret = devm_request_threaded_irq(smsm->dev, irq,\n"
                "\t\t\t\t\tNULL, smsm_intr,\n"
                "\t\t\t\t\tIRQF_ONESHOT,\n"
                "\t\t\t\t\t\"smsm\", (void *)entry);\n"
                "\tif (ret) {\n"
                "\t\tirq_domain_remove(entry->domain);\n"
                "\t\tentry->domain = NULL;\n"
                "\t\tdev_err(smsm->dev, \"failed to request interrupt\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tof_property_read_u32(pdev->dev.of_node,\n"
                "\t\t\t     \"qcom,local-host\",\n"
                "\t\t\t     &smsm->local_host);\n",
                "\tof_property_read_u32(pdev->dev.of_node,\n"
                "\t\t\t     \"qcom,local-host\",\n"
                "\t\t\t     &smsm->local_host);\n"
                "\tif (smsm->local_host >= smsm->num_entries ||\n"
                "\t    smsm->local_host >= smsm->num_hosts) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out_put;\n"
                "\t}\n",
            ),
            (
                "\tsize = smsm->num_entries * smsm->num_hosts * sizeof(u32);\n",
                "\tif (check_mul_overflow((size_t)smsm->num_entries,\n"
                "\t\t\t       (size_t)smsm->num_hosts * sizeof(u32), &size)) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out_put;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 25. SPCOM (drivers/soc/qcom/spcom.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/spcom.c",
        "/* COS17_R4_SPCOM_FIX */",
        "spcom.c fix shared_sync_lock deadlock, remove workqueue UAF/leaks, chardev minor count, unlock dma_buf ref, rpdev NULL",
        [
            (
                "static int spcom_create_predefined_channels_chardev(void)\n"
                "{\n"
                "\tint i;\n"
                "\tint ret;\n"
                "\tstatic bool is_predefined_created;\n",
                "static bool is_predefined_created; /* COS17_R4_SPCOM_FIX */\n"
                "\n"
                "static int spcom_create_predefined_channels_chardev(void)\n"
                "{\n"
                "\tint i;\n"
                "\tint ret;\n",
            ),
            (
                "static int spcom_destroy_predefined_channels_chardev(void)\n"
                "{\n"
                "\tint i;\n"
                "\tint ret;\n"
                "\tstatic bool is_predefined_created;\n"
                "\n"
                "\tif (!is_predefined_created)\n"
                "\t\treturn 0;\n",
                "static int spcom_destroy_predefined_channels_chardev(void)\n"
                "{\n"
                "\tint i;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!is_predefined_created)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\t\t\tspcom_pr_info(\"restart - spss started.\\n\");\n"
                "\t\t}\n"
                "\t}\n"
                "\tspcom_pr_dbg(\"restart - PIL FW loading process is complete\\n\");\n",
                "\t\t\tspcom_pr_info(\"restart - spss started.\\n\");\n"
                "\t\t} else {\n"
                "\t\t\tret = -ENODEV;\n"
                "\t\t\tgoto disable_pmic_vote;\n"
                "\t\t}\n"
                "\t}\n"
                "\tspcom_pr_dbg(\"restart - PIL FW loading process is complete\\n\");\n",
            ),
            (
                "\t\tif (ch->rpmsg_abort) {\n"
                "\t\t\tspcom_pr_err(\"ch [%s] aborted\\n\", ch->name);\n"
                "\t\t\tret = -ECANCELED;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tif (ch->rpmsg_abort || !ch->rpdev) {\n"
                "\t\t\tspcom_pr_err(\"ch [%s] aborted\\n\", ch->name);\n"
                "\t\t\tret = -ECANCELED;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (ch->rpmsg_abort) {\n"
                "\t\t\tspcom_pr_err(\"ch[%s]: aborted, txn_id=%d\\n\",\n"
                "\t\t\t\t     ch->name, ch->txn_id);\n"
                "\t\t\tret = -ECANCELED;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tif (ch->rpmsg_abort || !ch->rpdev) {\n"
                "\t\t\tspcom_pr_err(\"ch[%s]: aborted, txn_id=%d\\n\",\n"
                "\t\t\t\t     ch->name, ch->txn_id);\n"
                "\t\t\tret = -ECANCELED;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\tif (fd != (int) SPCOM_ION_FD_UNLOCK_ALL) {\n"
                "\t\tdma_buf = dma_buf_get(fd);\n"
                "\t\tif (IS_ERR_OR_NULL(dma_buf)) {\n"
                "\t\t\tspcom_pr_err(\"fail to get dma buf handle\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tdma_buf_put(dma_buf);\n"
                "\t}\n",
                "\tif (fd != (int) SPCOM_ION_FD_UNLOCK_ALL) {\n"
                "\t\tdma_buf = dma_buf_get(fd);\n"
                "\t\tif (IS_ERR_OR_NULL(dma_buf)) {\n"
                "\t\t\tspcom_pr_err(\"fail to get dma buf handle\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tmutex_unlock(&ch->lock);\n"
                "\n"
                "\tif (!found) {\n"
                "\t\tspcom_pr_err(\"ch [%s] fd [%d] was not found\\n\", ch->name, fd);\n"
                "\t\treturn -ENODEV;\n",
                "\tmutex_unlock(&ch->lock);\n"
                "\tif (fd != (int) SPCOM_ION_FD_UNLOCK_ALL && dma_buf)\n"
                "\t\tdma_buf_put(dma_buf);\n"
                "\n"
                "\tif (!found) {\n"
                "\t\tspcom_pr_err(\"ch [%s] fd [%d] was not found\\n\", ch->name, fd);\n"
                "\t\treturn -ENODEV;\n",
            ),
            (
                "\tif (ch->num_clients > 1) {\n"
                "\t\t/*\n"
                "\t\t * Shared client is trying to close channel,\n"
                "\t\t * release the sync_lock if applicable\n"
                "\t\t */\n"
                "\t\tif (ch->active_pid == pid) {\n"
                "\t\t\tspcom_pr_dbg(\"active_pid [%x] is releasing ch [%s] sync lock\\n\",\n"
                "\t\t\t\t ch->active_pid, name);\n"
                "\t\t\t/* No longer the current active user of the channel */\n"
                "\t\t\tch->active_pid = 0;\n"
                "\t\t\tmutex_unlock(&ch->shared_sync_lock);\n"
                "\t\t}\n"
                "\t\tch->num_clients--;\n"
                "\t\tch->is_busy = false;\n"
                "\t\tmutex_unlock(&ch->lock);\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (ch->is_sharable && ch->active_pid == pid) {\n"
                "\t\tspcom_pr_dbg(\"active_pid [%x] is releasing ch [%s] sync lock\\n\",\n"
                "\t\t\t ch->active_pid, name);\n"
                "\t\tch->active_pid = 0;\n"
                "\t\tmutex_unlock(&ch->shared_sync_lock);\n"
                "\t}\n"
                "\tif (ch->num_clients > 1) {\n"
                "\t\tch->num_clients--;\n"
                "\t\tch->is_busy = false;\n"
                "\t\tmutex_unlock(&ch->lock);\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\tif (ch->cdev) {\n"
                "\t\tcdev_del(ch->cdev);\n"
                "\t\tch->cdev = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&ch->lock);\n",
                "\tif (ch->cdev) {\n"
                "\t\tcdev_del(ch->cdev);\n"
                "\t\tch->cdev = NULL;\n"
                "\t}\n"
                "\tch->name[0] = '\\0';\n"
                "\tmutex_unlock(&ch->lock);\n",
            ),
            (
                "\tunsigned int baseminor = 0;\n"
                "\tunsigned int count = 1;\n"
                "\tvoid *priv = spcom_dev;\n"
                "\n"
                "\tret = alloc_chrdev_region(&spcom_dev->device_no, baseminor, count,\n"
                "\t\t\t\t DEVICE_NAME);\n",
                "\tunsigned int baseminor = 0;\n"
                "\tunsigned int count = SPCOM_MAX_CHANNELS + 1;\n"
                "\tvoid *priv = spcom_dev;\n"
                "\n"
                "\tret = alloc_chrdev_region(&spcom_dev->device_no, baseminor, count,\n"
                "\t\t\t\t DEVICE_NAME);\n",
            ),
            (
                "\tret = cdev_add(&spcom_dev->cdev,\n"
                "\t\t       MKDEV(MAJOR(spcom_dev->device_no), 0),\n"
                "\t\t       SPCOM_MAX_CHANNELS);\n",
                "\tret = cdev_add(&spcom_dev->cdev,\n"
                "\t\t       MKDEV(MAJOR(spcom_dev->device_no), 0),\n"
                "\t\t       1);\n",
            ),
            (
                "exit_unreg_chrdev_region:\n"
                "\tunregister_chrdev_region(spcom_dev->device_no, 1);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void spcom_unregister_chrdev(void)\n"
                "{\n"
                "\tcdev_del(&spcom_dev->cdev);\n"
                "\tdevice_destroy(spcom_dev->driver_class, spcom_dev->device_no);\n"
                "\tclass_destroy(spcom_dev->driver_class);\n"
                "\n"
                "\tmutex_lock(&spcom_dev->chdev_count_lock);\n"
                "\tunregister_chrdev_region(spcom_dev->device_no, spcom_dev->chdev_count);\n"
                "\tmutex_unlock(&spcom_dev->chdev_count_lock);\n",
                "exit_unreg_chrdev_region:\n"
                "\tunregister_chrdev_region(spcom_dev->device_no, SPCOM_MAX_CHANNELS + 1);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void spcom_unregister_chrdev(void)\n"
                "{\n"
                "\tcdev_del(&spcom_dev->cdev);\n"
                "\tdevice_destroy(spcom_dev->driver_class, spcom_dev->device_no);\n"
                "\tclass_destroy(spcom_dev->driver_class);\n"
                "\n"
                "\tmutex_lock(&spcom_dev->chdev_count_lock);\n"
                "\tunregister_chrdev_region(spcom_dev->device_no, SPCOM_MAX_CHANNELS + 1);\n"
                "\tmutex_unlock(&spcom_dev->chdev_count_lock);\n",
            ),
            (
                "static int spcom_rpdev_cb(struct rpmsg_device *rpdev,\n"
                "\t\t\t  void *data, int len, void *priv, u32 src)\n"
                "{\n"
                "\tstruct spcom_channel *ch;\n"
                "\tstatic DECLARE_WORK(rpmsg_rx_consumer, spcom_signal_rx_done);\n",
                "static DECLARE_WORK(rpmsg_rx_consumer, spcom_signal_rx_done);\n"
                "\n"
                "static int spcom_rpdev_cb(struct rpmsg_device *rpdev,\n"
                "\t\t\t  void *data, int len, void *priv, u32 src)\n"
                "{\n"
                "\tstruct spcom_channel *ch;\n",
            ),
            (
                "fail_while_chardev_reg:\n"
                "\tkfree(dev);\n",
                "fail_while_chardev_reg:\n"
                "\twakeup_source_unregister(dev->ws);\n"
                "\tkfree(dev);\n",
            ),
            (
                "\tsubsystem_get_retval = subsystem_get(\"spss\");\n"
                "\tif (!subsystem_get_retval) {\n"
                "\t\tspcom_pr_err(\"unable to trigger spss SSR\\n\");\n"
                "\t\tatomic_dec(&spcom_dev->remove_in_progress);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tsubsystem_get_retval = subsystem_get(\"spss\");\n"
                "\tif (IS_ERR_OR_NULL(subsystem_get_retval)) {\n"
                "\t\tspcom_pr_err(\"unable to trigger spss SSR\\n\");\n"
                "\t\tatomic_dec(&spcom_dev->remove_in_progress);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\t/* destroy existing channel char devices */\n"
                "\tfor (i = 0; i < SPCOM_MAX_CHANNELS; i++) {\n"
                "\t\tconst char *name = spcom_dev->channels[i].name;\n"
                "\n"
                "\t\tif (name[0] == 0)\n"
                "\t\t\tbreak;\n"
                "\t\tret = spcom_destroy_channel_chardev(name);\n"
                "\t\tif (ret) {\n"
                "\t\t\tspcom_pr_err(\"failed to destroy chardev [%s], ret [%d]\\n\",\n"
                "\t\t\t       name, ret);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/* destroy control char device */\n"
                "\tspcom_unregister_chrdev();\n"
                "\n"
                "\t/* release uncompleted rx */\n"
                "\tspin_lock_irqsave(&spcom_dev->rx_lock, flags);\n"
                "\twhile (!list_empty(&spcom_dev->rx_list_head)) {\n"
                "\t\t/* detach last entry */\n"
                "\t\trx_item = list_last_entry(&spcom_dev->rx_list_head,\n"
                "\t\t\t\t\t  struct rx_buff_list, list);\n"
                "\t\tlist_del(&rx_item->list);\n"
                "\t\tif (!rx_item) {\n"
                "\t\t\tspcom_pr_err(\"empty entry in pending rx list\\n\");\n"
                "\t\t\tspin_lock_irqsave(&spcom_dev->rx_lock, flags);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tkfree(rx_item);\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&spcom_dev->rx_lock, flags);\n"
                "\twakeup_source_unregister(spcom_dev->ws);\n",
                "\tis_predefined_created = false;\n"
                "\t/* destroy existing channel char devices */\n"
                "\tfor (i = 0; i < SPCOM_MAX_CHANNELS; i++) {\n"
                "\t\tconst char *name = spcom_dev->channels[i].name;\n"
                "\n"
                "\t\tif (name[0] == 0)\n"
                "\t\t\tcontinue;\n"
                "\t\tret = spcom_destroy_channel_chardev(name);\n"
                "\t\tif (ret) {\n"
                "\t\t\tspcom_pr_err(\"failed to destroy chardev [%s], ret [%d]\\n\",\n"
                "\t\t\t       name, ret);\n"
                "\t\t\tsubsystem_put(subsystem_get_retval);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/* destroy control char device */\n"
                "\tspcom_unregister_chrdev();\n"
                "\tcancel_work_sync(&rpmsg_rx_consumer);\n"
                "\n"
                "\t/* release uncompleted rx */\n"
                "\tspin_lock_irqsave(&spcom_dev->rx_lock, flags);\n"
                "\twhile (!list_empty(&spcom_dev->rx_list_head)) {\n"
                "\t\t/* detach last entry */\n"
                "\t\trx_item = list_last_entry(&spcom_dev->rx_list_head,\n"
                "\t\t\t\t\t  struct rx_buff_list, list);\n"
                "\t\tlist_del(&rx_item->list);\n"
                "\t\tkfree(rx_item->rpmsg_rx_buf);\n"
                "\t\tkfree(rx_item);\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&spcom_dev->rx_lock, flags);\n"
                "\tsubsystem_put(subsystem_get_retval);\n"
                "\twakeup_source_unregister(spcom_dev->ws);\n",
            ),
        ],
    )

    # =========================================================================
    # 26. Subsys PIL TZ (drivers/soc/qcom/subsys-pil-tz.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/subsys-pil-tz.c",
        "/* COS17_R4_PIL_TZ_FIX */",
        "subsys-pil-tz.c fix scm_pas_bw refcount underflow, auth error clk/reg leaks, IS_ERR ramdump, SMEM OOB, DT/exit leaks",
        [
            (
                "\tif (!ret) {\n"
                "\t\tpr_err(\"[%s]: Error ready timed out\\n\", d->desc.name);\n"
                "\t\treturn -ETIMEDOUT;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
                "\tif (!ret) { /* COS17_R4_PIL_TZ_FIX */\n"
                "\t\tpr_err(\"[%s]: Error ready timed out\\n\", d->desc.name);\n"
                "\t\treturn -ETIMEDOUT;\n"
                "\t}\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tmutex_lock(&scm_pas_bw_mutex);\n"
                "\tif (!scm_pas_bw_count) {\n"
                "\t\tret = icc_set_bw(scm_perf_client, PIL_TZ_AVG_BW,\n"
                "\t\t\t\t\t\tPIL_TZ_PEAK_BW);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto err_bus;\n"
                "\t\tscm_pas_bw_count++;\n"
                "\t}\n",
                "\tmutex_lock(&scm_pas_bw_mutex);\n"
                "\tif (!scm_pas_bw_count) {\n"
                "\t\tret = icc_set_bw(scm_perf_client, PIL_TZ_AVG_BW,\n"
                "\t\t\t\t\t\tPIL_TZ_PEAK_BW);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto err_bus;\n"
                "\t}\n"
                "\tscm_pas_bw_count++;\n",
            ),
            (
                "\tmutex_lock(&scm_pas_bw_mutex);\n"
                "\tif (scm_pas_bw_count-- == 1)\n"
                "\t\ticc_set_bw(scm_perf_client, 0, 0);\n"
                "\tmutex_unlock(&scm_pas_bw_mutex);\n",
                "\tmutex_lock(&scm_pas_bw_mutex);\n"
                "\tif (scm_pas_bw_count > 0 && --scm_pas_bw_count == 0)\n"
                "\t\ticc_set_bw(scm_perf_client, 0, 0);\n"
                "\tmutex_unlock(&scm_pas_bw_mutex);\n",
            ),
            (
                "\t\tof_property_read_string_index(dev->of_node,\n"
                "\t\t\t\t\t      propname, i,\n"
                "\t\t\t\t\t      &clock_name);\n",
                "\t\tif (of_property_read_string_index(dev->of_node,\n"
                "\t\t\t\t\t\t  propname, i,\n"
                "\t\t\t\t\t\t  &clock_name))\n"
                "\t\t\treturn -EINVAL;\n",
            ),
            (
                "\t\tof_property_read_string_index(dev->of_node,\n"
                "\t\t\t\t\t      propname, i,\n"
                "\t\t\t\t\t      &reg_name);\n",
                "\t\tif (of_property_read_string_index(dev->of_node,\n"
                "\t\t\t\t\t\t  propname, i,\n"
                "\t\t\t\t\t\t  &reg_name))\n"
                "\t\t\treturn -EINVAL;\n",
            ),
            (
                "\t\trc = snprintf(reg_uV_uA_name, ARRAY_SIZE(reg_uV_uA_name),\n"
                "\t\t\t \"qcom,%s-uV-uA\", reg_name);\n"
                "\t\tif (rc < strlen(reg_name) + 6) {\n",
                "\t\trc = snprintf(reg_uV_uA_name, ARRAY_SIZE(reg_uV_uA_name),\n"
                "\t\t\t \"qcom,%s-uV-uA\", reg_name);\n"
                "\t\tif (rc < 0 || rc >= ARRAY_SIZE(reg_uV_uA_name)) {\n",
            ),
            (
                "\trc = enable_regulators(d, pil->dev, d->proxy_regs,\n"
                "\t\t\t\t\td->proxy_reg_count, false);\n"
                "\tif (rc)\n"
                "\t\treturn rc;\n"
                "\n"
                "\trc = prepare_enable_clocks(pil->dev, d->proxy_clks,\n"
                "\t\t\t\t\t\t\td->proxy_clk_count);\n"
                "\tif (rc)\n"
                "\t\tgoto err_clks;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_clks:\n"
                "\tdisable_regulators(d, d->proxy_regs, d->proxy_reg_count, false);\n"
                "\n"
                "\treturn rc;\n",
                "\trc = enable_regulators(d, pil->dev, d->proxy_regs,\n"
                "\t\t\t\t\td->proxy_reg_count, false);\n"
                "\tif (rc)\n"
                "\t\tgoto err_regs;\n"
                "\n"
                "\trc = prepare_enable_clocks(pil->dev, d->proxy_clks,\n"
                "\t\t\t\t\t\t\td->proxy_clk_count);\n"
                "\tif (rc)\n"
                "\t\tgoto err_clks;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_clks:\n"
                "\tdisable_regulators(d, d->proxy_regs, d->proxy_reg_count, false);\n"
                "err_regs:\n"
                "\tif (d->bus_client)\n"
                "\t\ticc_set_bw(d->bus_client, 0, 0);\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\trc = enable_regulators(d, pil->dev, d->regs, d->reg_count, false);\n"
                "\tif (rc)\n"
                "\t\treturn rc;\n"
                "\n"
                "\trc = prepare_enable_clocks(pil->dev, d->clks, d->clk_count);\n"
                "\tif (rc)\n"
                "\t\tgoto err_clks;\n"
                "\n"
                "\tscm_ret = qcom_scm_pas_auth_and_reset(d->pas_id);\n"
                "\n"
                "\tpfn_start = pil->priv->region_start >> PAGE_SHIFT;\n"
                "\tif (pfn_valid(pfn_start) && !scm_ret) {\n"
                "\t\tpfn_end = (PAGE_ALIGN(pil->priv->region_start +\n"
                "\t\t\t\tpil->priv->region_size)) >> PAGE_SHIFT;\n"
                "\t\tfor (pfn = pfn_start; pfn < pfn_end; pfn++)\n"
                "\t\t\tset_page_private(pfn_to_page(pfn), SECURE_PAGE_MAGIC);\n"
                "\t}\n"
                "\n"
                "\tscm_pas_disable_bw();\n"
                "\tif (rc)\n"
                "\t\tgoto err_reset;\n"
                "\n"
                "\treturn scm_ret;\n"
                "err_reset:\n"
                "\tdisable_unprepare_clocks(d->clks, d->clk_count);\n"
                "err_clks:\n"
                "\tdisable_regulators(d, d->regs, d->reg_count, false);\n"
                "\n"
                "\treturn rc;\n",
                "\trc = enable_regulators(d, pil->dev, d->regs, d->reg_count, false);\n"
                "\tif (rc) {\n"
                "\t\tscm_pas_disable_bw();\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = prepare_enable_clocks(pil->dev, d->clks, d->clk_count);\n"
                "\tif (rc) {\n"
                "\t\tscm_pas_disable_bw();\n"
                "\t\tgoto err_clks;\n"
                "\t}\n"
                "\n"
                "\tscm_ret = qcom_scm_pas_auth_and_reset(d->pas_id);\n"
                "\n"
                "\tpfn_start = pil->priv->region_start >> PAGE_SHIFT;\n"
                "\tif (pfn_valid(pfn_start) && !scm_ret) {\n"
                "\t\tpfn_end = (PAGE_ALIGN(pil->priv->region_start +\n"
                "\t\t\t\tpil->priv->region_size)) >> PAGE_SHIFT;\n"
                "\t\tfor (pfn = pfn_start; pfn < pfn_end; pfn++)\n"
                "\t\t\tset_page_private(pfn_to_page(pfn), SECURE_PAGE_MAGIC);\n"
                "\t}\n"
                "\n"
                "\tscm_pas_disable_bw();\n"
                "\tif (scm_ret) {\n"
                "\t\trc = scm_ret;\n"
                "\t\tgoto err_reset;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "err_reset:\n"
                "\tdisable_unprepare_clocks(d->clks, d->clk_count);\n"
                "err_clks:\n"
                "\tdisable_regulators(d, d->regs, d->reg_count, false);\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\tstrlcpy(reason, smem_reason, min(size, (size_t)MAX_SSR_REASON_LEN));\n",
                "\t{\n"
                "\t\tsize_t copy_len = min_t(size_t, size, sizeof(reason) - 1);\n"
                "\n"
                "\t\tmemcpy(reason, smem_reason, copy_len);\n"
                "\t\treason[copy_len] = '\\0';\n"
                "\t}\n",
            ),
            (
                "\tif (d->shutdown_ack_irq)\n"
                "\t\tdisable_irq(d->shutdown_ack_irq);\n",
                "\tif (d->shutdown_ack_irq)\n"
                "\t\tdisable_irq(d->shutdown_ack_irq);\n"
                "\tif (d->ramdump_disable_irq)\n"
                "\t\tdisable_irq(d->ramdump_disable_irq);\n",
            ),
            (
                "\td->ramdump_dev = create_ramdump_device(d->subsys_desc.name,\n"
                "\t\t\t\t\t\t\t\t&pdev->dev);\n"
                "\tif (!d->ramdump_dev) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto err_ramdump;\n"
                "\t}\n"
                "\n"
                "\tscnprintf(md_node, sizeof(md_node), \"md_%s\", d->subsys_desc.name);\n"
                "\n"
                "\td->minidump_dev = create_ramdump_device(md_node, &pdev->dev);\n"
                "\tif (!d->minidump_dev) {\n"
                "\t\tpr_err(\"%s: Unable to create a %s minidump device.\\n\",\n"
                "\t\t\t\t__func__, d->subsys_desc.name);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto err_minidump;\n"
                "\t}\n",
                "\td->ramdump_dev = create_ramdump_device(d->subsys_desc.name,\n"
                "\t\t\t\t\t\t\t\t&pdev->dev);\n"
                "\tif (IS_ERR_OR_NULL(d->ramdump_dev)) {\n"
                "\t\trc = d->ramdump_dev ? PTR_ERR(d->ramdump_dev) : -ENOMEM;\n"
                "\t\td->ramdump_dev = NULL;\n"
                "\t\tgoto err_ramdump;\n"
                "\t}\n"
                "\n"
                "\tscnprintf(md_node, sizeof(md_node), \"md_%s\", d->subsys_desc.name);\n"
                "\n"
                "\td->minidump_dev = create_ramdump_device(md_node, &pdev->dev);\n"
                "\tif (IS_ERR_OR_NULL(d->minidump_dev)) {\n"
                "\t\tpr_err(\"%s: Unable to create a %s minidump device.\\n\",\n"
                "\t\t\t\t__func__, d->subsys_desc.name);\n"
                "\t\trc = d->minidump_dev ? PTR_ERR(d->minidump_dev) : -ENOMEM;\n"
                "\t\td->minidump_dev = NULL;\n"
                "\t\tgoto err_minidump;\n"
                "\t}\n",
            ),
            (
                "err_ramdump:\n"
                "\tpil_desc_release(&d->desc);\n",
                "err_ramdump:\n"
                "\tif (!IS_ERR_OR_NULL(d->desc.mbox)) {\n"
                "\t\tmbox_free_channel(d->desc.mbox);\n"
                "\t\td->desc.mbox = NULL;\n"
                "\t}\n"
                "\tif (!IS_ERR_OR_NULL(d->state)) {\n"
                "\t\tqcom_smem_state_put(d->state);\n"
                "\t\td->state = NULL;\n"
                "\t}\n"
                "\tpil_desc_release(&d->desc);\n",
            ),
            (
                "\tif (match->data == pil_tz_scm_pas_probe) {\n"
                "\t\ticc_put(scm_perf_client);\n"
                "\t} else {\n"
                "\t\tsubsys_unregister(d->subsys);\n"
                "\t\tdestroy_ramdump_device(d->ramdump_dev);\n"
                "\t\tdestroy_ramdump_device(d->minidump_dev);\n"
                "\t\tpil_desc_release(&d->desc);\n"
                "\t\tif (d->bus_client)\n"
                "\t\t\ticc_put(d->bus_client);\n"
                "\t}\n",
                "\tif (match->data == pil_tz_scm_pas_probe) {\n"
                "\t\tif (!IS_ERR_OR_NULL(scm_perf_client))\n"
                "\t\t\ticc_put(scm_perf_client);\n"
                "\t\tscm_perf_client = NULL;\n"
                "\t\tis_inited = 0;\n"
                "\t} else {\n"
                "\t\tsubsys_unregister(d->subsys);\n"
                "\t\tdestroy_ramdump_device(d->ramdump_dev);\n"
                "\t\tdestroy_ramdump_device(d->minidump_dev);\n"
                "\t\tif (!IS_ERR_OR_NULL(d->desc.mbox))\n"
                "\t\t\tmbox_free_channel(d->desc.mbox);\n"
                "\t\tif (!IS_ERR_OR_NULL(d->state))\n"
                "\t\t\tqcom_smem_state_put(d->state);\n"
                "\t\tpil_desc_release(&d->desc);\n"
                "\t\tif (d->bus_client)\n"
                "\t\t\ticc_put(d->bus_client);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 27. Subsystem Sleep Stats & Sysmon QMI (subsystem_sleep_stats.c, sysmon-qmi.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/subsystem_sleep_stats.c",
        "/* COS17_R4_SUBSYS_SLEEP_STATS_FIX */",
        "subsystem_sleep_stats.c fix probe/remove chardev order & device_destroy UAF, ioctl -EFAULT/-ENODEV",
        [
            (
                "\t\tret = copy_to_user((void __user *)arg, temp, sizeof(struct sleep_stats));\n"
                "\t} else if (rpmh_stats_present) {\n"
                "\t\tddr_stats_sleep_stat(drvdata, temp);\n"
                "\t\tret = copy_to_user((void __user *)arg, temp,\n"
                "\t\t\t\t\tDDR_STATS_MAX_NUM_MODES * sizeof(struct sleep_stats));\n"
                "\t}\n"
                "\n"
                "\tkfree(temp);\n"
                "\tmutex_unlock(&sleep_stats_mutex);\n"
                "\n"
                "\treturn ret;\n",
                "\t\tret = copy_to_user((void __user *)arg, temp, sizeof(struct sleep_stats)) ? -EFAULT : 0; /* COS17_R4_SUBSYS_SLEEP_STATS_FIX */\n"
                "\t} else if (rpmh_stats_present) {\n"
                "\t\tddr_stats_sleep_stat(drvdata, temp);\n"
                "\t\tret = copy_to_user((void __user *)arg, temp,\n"
                "\t\t\t\t\tDDR_STATS_MAX_NUM_MODES * sizeof(struct sleep_stats)) ? -EFAULT : 0;\n"
                "\t} else {\n"
                "\t\tret = -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tkfree(temp);\n"
                "\tmutex_unlock(&sleep_stats_mutex);\n"
                "\n"
                "\treturn ret;\n",
            ),
            (
                "\tret = alloc_chrdev_region(&stats_data->dev_no, STATS_BASEMINOR,\n"
                "\t\t\t\t  STATS_MAX_MINOR, STATS_DEVICE_NAME);\n"
                "\tif (ret)\n"
                "\t\tgoto fail_alloc_chrdev;\n"
                "\n"
                "\tcdev_init(&stats_data->stats_cdev, &stats_data_fops);\n"
                "\tret = cdev_add(&stats_data->stats_cdev, stats_data->dev_no, 1);\n"
                "\tif (ret)\n"
                "\t\tgoto fail_cdev_add;\n"
                "\n"
                "\tstats_data->stats_class = class_create(THIS_MODULE, STATS_DEVICE_NAME);\n"
                "\tif (IS_ERR_OR_NULL(stats_data->stats_class)) {\n"
                "\t\tret =  -EINVAL;\n"
                "\t\tgoto fail_class_create;\n"
                "\t}\n"
                "\n"
                "\tstats_data->stats_device = device_create(stats_data->stats_class, NULL,\n"
                "\t\t\t\t\t\t stats_data->dev_no, NULL,\n"
                "\t\t\t\t\t\t STATS_DEVICE_NAME);\n"
                "\tif (IS_ERR_OR_NULL(stats_data->stats_device)) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto fail_device_create;\n"
                "\t}\n"
                "\n"
                "\tconfig = device_get_match_data(&pdev->dev);\n"
                "\tif (!config) {\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto fail_device_create;\n"
                "\t}\n"
                "\n"
                "\tres = platform_get_resource(pdev, IORESOURCE_MEM, 0);\n"
                "\tif (!res) {\n"
                "\t\tret = PTR_ERR(res);\n"
                "\t\trpmh_stats_present = false;\n"
                "\t\tgoto skip_stats;\n"
                "\t} else\n"
                "\t\trpmh_stats_present = true;\n"
                "\n"
                "\toffset_addr = devm_ioremap(&pdev->dev, res->start + config->offset_addr, sizeof(u32));\n"
                "\tif (!offset_addr) { /* COS17_SLEEP_STATS_NULL_FIX */\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto fail_device_create;\n"
                "\t}\n"
                "\n"
                "\tstats_base = res->start | readl_relaxed(offset_addr);\n"
                "\tstats_size = resource_size(res);\n"
                "\n"
                "\tstats_data->reg_base = devm_ioremap(&pdev->dev, stats_base, stats_size);\n"
                "\tif (!stats_data->reg_base) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto fail_device_create;\n"
                "\t}\n"
                "\n"
                "\tstats_data->config = devm_kcalloc(&pdev->dev, config->num_records,\n"
                "\t\t\t\tsizeof(struct stats_config *), GFP_KERNEL);\n"
                "\n"
                "\tstats_data->reg = devm_kcalloc(&pdev->dev, config->num_records, sizeof(void __iomem *),\n"
                "\t\t\t\tGFP_KERNEL);\n"
                "\tif (!stats_data->config || !stats_data->reg) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto fail_device_create;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < config->num_records; i++) {\n"
                "\t\tstats_data->config[i] = config;\n"
                "\t\toffset = (i * sizeof(struct sleep_stats));\n"
                "\t\tstats_data->reg[i] = stats_data->reg_base + offset;\n"
                "\t}\n"
                "\n"
                "\toffset_addr = devm_ioremap(&pdev->dev, res->start + config->ddr_offset_addr, sizeof(u32));\n"
                "\tif (!offset_addr) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto fail_device_create;\n"
                "\t}\n"
                "\n"
                "\tstats_base = res->start | readl_relaxed(offset_addr);\n"
                "\tstats_data->ddr_reg = devm_ioremap(&pdev->dev, stats_base, stats_size);\n"
                "\tif (!stats_data->ddr_reg) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto fail_device_create;\n"
                "\t}\n"
                "\n"
                "\tstats_data->ddr_key = readl_relaxed(stats_data->ddr_reg + DDR_STATS_MAGIC_KEY_ADDR);\n"
                "\tif (stats_data->ddr_key != DDR_STATS_MAGIC_KEY) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto fail_device_create;\n"
                "\t}\n"
                "\n"
                "\tstats_data->ddr_entry_count = readl_relaxed(stats_data->ddr_reg + DDR_STATS_NUM_MODES_ADDR);\n"
                "\tif (stats_data->ddr_entry_count > DDR_STATS_MAX_NUM_MODES) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto fail_device_create;\n"
                "\t}\n"
                "\n"
                "skip_stats:\n"
                "\tplatform_set_drvdata(pdev, stats_data);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "fail_device_create:\n"
                "\tclass_destroy(stats_data->stats_class);\n"
                "fail_class_create:\n"
                "\tcdev_del(&stats_data->stats_cdev);\n"
                "fail_cdev_add:\n"
                "\tunregister_chrdev_region(stats_data->dev_no, 1);\n"
                "fail_alloc_chrdev:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int subsystem_stats_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct sleep_stats_data *stats_data;\n"
                "\n"
                "\tstats_data = platform_get_drvdata(pdev);\n"
                "\tif (!stats_data)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tclass_destroy(stats_data->stats_class);\n"
                "\tcdev_del(&stats_data->stats_cdev);\n"
                "\tunregister_chrdev_region(stats_data->dev_no, 1);\n",
                "\tconfig = device_get_match_data(&pdev->dev);\n"
                "\tif (!config)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tres = platform_get_resource(pdev, IORESOURCE_MEM, 0);\n"
                "\tif (!res) {\n"
                "\t\trpmh_stats_present = false;\n"
                "\t\tgoto skip_stats;\n"
                "\t}\n"
                "\n"
                "\toffset_addr = devm_ioremap(&pdev->dev, res->start + config->offset_addr, sizeof(u32));\n"
                "\tif (!offset_addr) { /* COS17_SLEEP_STATS_NULL_FIX */\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tstats_base = res->start | readl_relaxed(offset_addr);\n"
                "\tstats_size = resource_size(res);\n"
                "\n"
                "\tstats_data->reg_base = devm_ioremap(&pdev->dev, stats_base, stats_size);\n"
                "\tif (!stats_data->reg_base)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tstats_data->config = devm_kcalloc(&pdev->dev, config->num_records,\n"
                "\t\t\t\tsizeof(struct stats_config *), GFP_KERNEL);\n"
                "\n"
                "\tstats_data->reg = devm_kcalloc(&pdev->dev, config->num_records, sizeof(void __iomem *),\n"
                "\t\t\t\tGFP_KERNEL);\n"
                "\tif (!stats_data->config || !stats_data->reg)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tfor (i = 0; i < config->num_records; i++) {\n"
                "\t\tstats_data->config[i] = config;\n"
                "\t\toffset = (i * sizeof(struct sleep_stats));\n"
                "\t\tstats_data->reg[i] = stats_data->reg_base + offset;\n"
                "\t}\n"
                "\n"
                "\toffset_addr = devm_ioremap(&pdev->dev, res->start + config->ddr_offset_addr, sizeof(u32));\n"
                "\tif (!offset_addr)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tstats_base = res->start | readl_relaxed(offset_addr);\n"
                "\tstats_data->ddr_reg = devm_ioremap(&pdev->dev, stats_base, stats_size);\n"
                "\tif (!stats_data->ddr_reg)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tstats_data->ddr_key = readl_relaxed(stats_data->ddr_reg + DDR_STATS_MAGIC_KEY_ADDR);\n"
                "\tif (stats_data->ddr_key != DDR_STATS_MAGIC_KEY)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tstats_data->ddr_entry_count = readl_relaxed(stats_data->ddr_reg + DDR_STATS_NUM_MODES_ADDR);\n"
                "\tif (stats_data->ddr_entry_count > DDR_STATS_MAX_NUM_MODES)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trpmh_stats_present = true;\n"
                "\n"
                "skip_stats:\n"
                "\tret = alloc_chrdev_region(&stats_data->dev_no, STATS_BASEMINOR,\n"
                "\t\t\t\t  STATS_MAX_MINOR, STATS_DEVICE_NAME);\n"
                "\tif (ret)\n"
                "\t\tgoto fail_alloc_chrdev;\n"
                "\n"
                "\tcdev_init(&stats_data->stats_cdev, &stats_data_fops);\n"
                "\tret = cdev_add(&stats_data->stats_cdev, stats_data->dev_no, 1);\n"
                "\tif (ret)\n"
                "\t\tgoto fail_cdev_add;\n"
                "\n"
                "\tstats_data->stats_class = class_create(THIS_MODULE, STATS_DEVICE_NAME);\n"
                "\tif (IS_ERR_OR_NULL(stats_data->stats_class)) {\n"
                "\t\tret =  -EINVAL;\n"
                "\t\tgoto fail_class_create;\n"
                "\t}\n"
                "\n"
                "\tstats_data->stats_device = device_create(stats_data->stats_class, NULL,\n"
                "\t\t\t\t\t\t stats_data->dev_no, NULL,\n"
                "\t\t\t\t\t\t STATS_DEVICE_NAME);\n"
                "\tif (IS_ERR_OR_NULL(stats_data->stats_device)) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto fail_device_create;\n"
                "\t}\n"
                "\n"
                "\tplatform_set_drvdata(pdev, stats_data);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "fail_device_create:\n"
                "\tclass_destroy(stats_data->stats_class);\n"
                "fail_class_create:\n"
                "\tcdev_del(&stats_data->stats_cdev);\n"
                "fail_cdev_add:\n"
                "\tunregister_chrdev_region(stats_data->dev_no, 1);\n"
                "fail_alloc_chrdev:\n"
                "\trpmh_stats_present = false;\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int subsystem_stats_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct sleep_stats_data *stats_data;\n"
                "\n"
                "\tstats_data = platform_get_drvdata(pdev);\n"
                "\tif (!stats_data)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tdevice_destroy(stats_data->stats_class, stats_data->dev_no);\n"
                "\tclass_destroy(stats_data->stats_class);\n"
                "\tcdev_del(&stats_data->stats_cdev);\n"
                "\tunregister_chrdev_region(stats_data->dev_no, 1);\n"
                "\trpmh_stats_present = false;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/sysmon-qmi.c",
        "/* COS17_R4_SYSMON_QMI_FIX */",
        "sysmon-qmi.c fix deref-before-NULL, get_reason buffer overflow/uninit resp, completion/qmi_add_lookup init, instance_id<=0",
        [
            (
                "\tstruct qmi_ssctl_subsys_event_req_msg req;\n"
                "\tstruct qmi_ssctl_subsys_event_resp_msg resp = { { 0, 0 } };\n"
                "\tstruct sysmon_qmi_data *data = NULL, *temp;\n"
                "\tconst char *event_ss = event_desc->name;\n"
                "\tconst char *dest_ss = dest_desc->name;\n"
                "\tint ret;\n"
                "\tstruct qmi_txn txn;\n"
                "\n"
                "\tif (notif < 0 || notif >= SUBSYS_NOTIF_TYPE_COUNT ||\n"
                "\t    !is_ssctl_event(notif) || event_ss == NULL || dest_ss == NULL)\n"
                "\t\treturn -EINVAL;\n",
                "\tstruct qmi_ssctl_subsys_event_req_msg req = { 0 }; /* COS17_R4_SYSMON_QMI_FIX */\n"
                "\tstruct qmi_ssctl_subsys_event_resp_msg resp = { { 0, 0 } };\n"
                "\tstruct sysmon_qmi_data *data = NULL, *temp;\n"
                "\tconst char *event_ss;\n"
                "\tconst char *dest_ss;\n"
                "\tint ret;\n"
                "\tstruct qmi_txn txn;\n"
                "\n"
                "\tif (!dest_desc || !event_desc || notif < 0 ||\n"
                "\t    notif >= SUBSYS_NOTIF_TYPE_COUNT || !is_ssctl_event(notif))\n"
                "\t\treturn -EINVAL;\n"
                "\tevent_ss = event_desc->name;\n"
                "\tdest_ss = dest_desc->name;\n"
                "\tif (event_ss == NULL || dest_ss == NULL)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (data->instance_id < 0) {\n"
                "\t\tpr_debug(\"No SSCTL_V2 support for %s. Revert to SSCTL_V0\\n\",\n"
                "\t\t\t\t\t\t\t\tdest_ss);\n"
                "\t\tret = sysmon_send_event_no_qmi(dest_desc, event_desc, notif);\n",
                "\tif (data->instance_id <= 0) {\n"
                "\t\tpr_debug(\"No SSCTL_V2 support for %s. Revert to SSCTL_V0\\n\",\n"
                "\t\t\t\t\t\t\t\tdest_ss);\n"
                "\t\tret = sysmon_send_event_no_qmi(dest_desc, event_desc, notif);\n",
            ),
            (
                "\tstruct sysmon_qmi_data *data = NULL, *temp;\n"
                "\tconst char *dest_ss = dest_desc->name;\n"
                "\tchar req = 0;\n"
                "\tint ret, shutdown_ack_ret;\n"
                "\tstruct qmi_txn txn;\n"
                "\n"
                "\tif (dest_ss == NULL)\n"
                "\t\treturn -EINVAL;\n",
                "\tstruct sysmon_qmi_data *data = NULL, *temp;\n"
                "\tconst char *dest_ss;\n"
                "\tchar req = 0;\n"
                "\tint ret, shutdown_ack_ret;\n"
                "\tstruct qmi_txn txn;\n"
                "\n"
                "\tif (!dest_desc || !dest_desc->name)\n"
                "\t\treturn -EINVAL;\n"
                "\tdest_ss = dest_desc->name;\n",
            ),
            (
                "\tif (data->instance_id < 0) {\n"
                "\t\tpr_debug(\"No SSCTL_V2 support for %s. Revert to SSCTL_V0\\n\",\n"
                "\t\t\t\t\t\t\t\tdest_ss);\n"
                "\t\tret = sysmon_send_shutdown_no_qmi(dest_desc);\n",
                "\tif (data->instance_id <= 0) {\n"
                "\t\tpr_debug(\"No SSCTL_V2 support for %s. Revert to SSCTL_V0\\n\",\n"
                "\t\t\t\t\t\t\t\tdest_ss);\n"
                "\t\tret = sysmon_send_shutdown_no_qmi(dest_desc);\n",
            ),
            (
                "\tstruct qmi_ssctl_get_failure_reason_resp_msg resp;\n"
                "\tstruct sysmon_qmi_data *data = NULL, *temp;\n"
                "\tstruct qmi_txn txn;\n"
                "\tconst char *dest_ss = dest_desc->name;\n"
                "\tstatic const char expect[] = \"ssr:return:\";\n"
                "\tchar req = 0;\n"
                "\tint ret;\n"
                "\n"
                "\tif (dest_ss == NULL || buf == NULL || len == 0)\n"
                "\t\treturn -EINVAL;\n",
                "\tstruct qmi_ssctl_get_failure_reason_resp_msg resp = { 0 };\n"
                "\tstruct sysmon_qmi_data *data = NULL, *temp;\n"
                "\tstruct qmi_txn txn;\n"
                "\tconst char *dest_ss;\n"
                "\tstatic const char expect[] = \"ssr:return:\";\n"
                "\tchar req = 0;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!dest_desc || !dest_desc->name || buf == NULL || len == 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tdest_ss = dest_desc->name;\n",
            ),
            (
                "\tif (data->instance_id < 0) {\n"
                "\t\tpr_debug(\"No SSCTL_V2 support for %s. Revert to SSCTL_V0\\n\",\n"
                "\t\t\t\t\t\t\t\tdest_ss);\n"
                "\t\tret = sysmon_get_reason_no_qmi(dest_desc, buf, len);\n",
                "\tif (data->instance_id <= 0) {\n"
                "\t\tpr_debug(\"No SSCTL_V2 support for %s. Revert to SSCTL_V0\\n\",\n"
                "\t\t\t\t\t\t\t\tdest_ss);\n"
                "\t\tret = sysmon_get_reason_no_qmi(dest_desc, buf, len);\n",
            ),
            (
                "\tif (!strcmp(resp.error_message, expect)) {\n"
                "\t\tpr_err(\"Unexpected response %s\\n\", resp.error_message);\n"
                "\t\tret = -EPROTO;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tstrlcpy(buf, resp.error_message, resp.error_message_len);\n",
                "\t{\n"
                "\t\tsize_t msg_len = resp.error_message_valid ?\n"
                "\t\t\tmin_t(size_t, resp.error_message_len,\n"
                "\t\t\t      QMI_SSCTL_ERROR_MSG_LENGTH) : 0;\n"
                "\t\tsize_t copy_len;\n"
                "\n"
                "\t\tif (msg_len >= sizeof(expect) - 1 &&\n"
                "\t\t    !strncmp(resp.error_message, expect, sizeof(expect) - 1)) {\n"
                "\t\t\tpr_err(\"Unexpected response %.*s\\n\",\n"
                "\t\t\t       (int)msg_len, resp.error_message);\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tcopy_len = min_t(size_t, len - 1, msg_len);\n"
                "\t\tmemcpy(buf, resp.error_message, copy_len);\n"
                "\t\tbuf[copy_len] = '\\0';\n"
                "\t}\n",
            ),
            (
                "\tdata = kmalloc(sizeof(*data), GFP_KERNEL);\n"
                "\tif (!data)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tdata->desc = desc;\n"
                "\tdata->name = desc->name;\n"
                "\tdata->instance_id = desc->ssctl_instance_id;\n"
                "\tdata->legacy_version = false;\n"
                "\tdata->connected = false;\n"
                "\n"
                "\tif (data->instance_id <= 0) {\n"
                "\t\tpr_debug(\"SSCTL instance id not defined\\n\");\n"
                "\t\tgoto add_list;\n"
                "\t}\n"
                "\n"
                "\trc = qmi_handle_init(&data->clnt_handle,\n"
                "\t\t\tQMI_SSCTL_RESP_MSG_LENGTH, &ssctl_ops,\n"
                "\t\t\tqmi_indication_handler);\n"
                "\tif (rc < 0) {\n"
                "\t\tpr_err(\"Sysmon QMI handle init failed rc:%d\\n\", rc);\n"
                "\t\tkfree(data);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tqmi_add_lookup(&data->clnt_handle, SSCTL_SERVICE_ID,\n"
                "\t\t\tSSCTL_VER_2, data->instance_id);\n"
                "add_list:\n"
                "\tinit_completion(&desc->shutdown_ack);\n",
                "\tdata = kzalloc(sizeof(*data), GFP_KERNEL);\n"
                "\tif (!data)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tdata->desc = desc;\n"
                "\tdata->name = desc->name;\n"
                "\tdata->instance_id = desc->ssctl_instance_id;\n"
                "\tdata->legacy_version = false;\n"
                "\tdata->connected = false;\n"
                "\tinit_completion(&desc->shutdown_ack);\n"
                "\n"
                "\tif (data->instance_id <= 0) {\n"
                "\t\tpr_debug(\"SSCTL instance id not defined\\n\");\n"
                "\t\tgoto add_list;\n"
                "\t}\n"
                "\n"
                "\trc = qmi_handle_init(&data->clnt_handle,\n"
                "\t\t\tQMI_SSCTL_RESP_MSG_LENGTH, &ssctl_ops,\n"
                "\t\t\tqmi_indication_handler);\n"
                "\tif (rc < 0) {\n"
                "\t\tpr_err(\"Sysmon QMI handle init failed rc:%d\\n\", rc);\n"
                "\t\tkfree(data);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = qmi_add_lookup(&data->clnt_handle, SSCTL_SERVICE_ID,\n"
                "\t\t\tSSCTL_VER_2, data->instance_id);\n"
                "\tif (rc < 0) {\n"
                "\t\tqmi_handle_release(&data->clnt_handle);\n"
                "\t\tkfree(data);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "add_list:\n",
            ),
        ],
    )
