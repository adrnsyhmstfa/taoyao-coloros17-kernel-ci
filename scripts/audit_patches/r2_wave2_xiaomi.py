"""Round 2 deep semantic kernel audit patches — Wave 2 (Xiaomi Hardware Drivers)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 2 Wave 2 Xiaomi hardware driver fixes."""
    # =========================================================================
    # 1. GOODIX 9916 TOUCHSCREEN (drivers/input/touchscreen/goodix_9916/)
    # =========================================================================

    # [W2-1 & W2-2] goodix_brl_hw.c:
    # - Fix 64-byte heap overflow in brl_read_config() (missing sizeof(cfg_head) check).
    # - Fix 2-byte static .bss overflow in goodix_touch_handler() on 10-finger touch.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_brl_hw.c",
        "/* COS17_R2_GOODIX_BRL_HW_FIX */",
        "goodix_brl_hw.c fix brl_read_config 64B overflow and 10-finger touch .bss overflow",
        [
            (
                "\tcfg_head.cfg_len = le16_to_cpu(cfg_head.cfg_len);\n"
                "\tif (cfg_head.cfg_len > misc->fw_buffer_max_len ||\n"
                "\t    cfg_head.cfg_len > size) {\n"
                '\t\tts_err("cfg len exceed buffer size %d > %d", cfg_head.cfg_len,\n'
                "\t\t\t misc->fw_buffer_max_len);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n",
                "\tcfg_head.cfg_len = le16_to_cpu(cfg_head.cfg_len); /* COS17_R2_GOODIX_BRL_HW_FIX */\n"
                "\tif (size < sizeof(cfg_head) ||\n"
                "\t    cfg_head.cfg_len > misc->fw_buffer_max_len ||\n"
                "\t    cfg_head.cfg_len > size - sizeof(cfg_head)) {\n"
                '\t\tts_err("cfg len exceed buffer size %d > %d", cfg_head.cfg_len,\n'
                "\t\t\t misc->fw_buffer_max_len);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n",
            ),
            (
                "\tstatic u8 buffer[IRQ_EVENT_HEAD_LEN +\n"
                "\t\t\t BYTES_PER_POINT * GOODIX_MAX_TOUCH + 2 + 8];\n",
                "\tstatic u8 buffer[IRQ_EVENT_HEAD_LEN +\n"
                "\t\t\t BYTES_PER_POINT * GOODIX_MAX_TOUCH +\n"
                "\t\t\t COOR_DATA_CHECKSUM_SIZE + 2 + 8];\n",
            ),
        ],
    )

    # [W2-1] goodix_ts_tools.c: clamp read_config_data ret <= length & return -EFAULT on GTP_TOOLS_VER
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_ts_tools.c",
        "/* COS17_R2_GOODIX_TOOLS_FIX */",
        "goodix_ts_tools.c bound read_config_data copy_to_user and return -EFAULT on GTP_TOOLS_VER",
        [
            (
                "\tif (ret <= 0)\n"
                "\t\tgoto err_out;\n"
                "\n"
                "\tif (copy_to_user((u8 *)arg + I2C_MSG_HEAD_LEN, tmp_buf, ret)) {\n",
                "\tif (ret <= 0 || ret > length) { /* COS17_R2_GOODIX_TOOLS_FIX */\n"
                "\t\tif (ret > length)\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tif (copy_to_user((u8 *)arg + I2C_MSG_HEAD_LEN, tmp_buf, ret)) {\n",
            ),
            (
                "\tcase GTP_TOOLS_VER:\n"
                "\t\tret = copy_to_user((u8 *)arg, &goodix_tools_ver,\n"
                "\t\t\t\t\tsizeof(u16));\n"
                "\t\tif (ret)\n"
                '\t\t\tts_err("failed copy driver version info to user");\n'
                "\t\tbreak;\n",
                "\tcase GTP_TOOLS_VER:\n"
                "\t\tif (copy_to_user((u8 *)arg, &goodix_tools_ver,\n"
                "\t\t\t\t\tsizeof(u16))) {\n"
                '\t\t\tts_err("failed copy driver version info to user");\n'
                "\t\t\tret = -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;\n",
            ),
        ],
    )

    # [W2-3..8] goodix_ts_core.c:
    # - Fix sysfs reg_rw OOB read & 5904B .bss overflow via stale rw_len.
    # - Return error on iovdd regulator_get failure before regulator_set_voltage.
    # - Remove double-free input_free_device after input_unregister_device.
    # - Balance power_supply_get_by_name("usb") with power_supply_put().
    # - Bounds-check gtp_mode (incl. < 0) BEFORE writing touch_mode[gtp_mode].
    # - Fix tpdbg_read/tpdbg_write bounds and avoid destroying borrowed xiaomi_touch class.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_ts_core.c",
        "/* COS17_R2_GOODIX_CORE_FIX */",
        "goodix_ts_core.c fix reg_rw OOB, iovdd NULL deref, input double-free, psy leak, gtp_mode OOB, and class destroy",
        [
            (
                "\tif (!rw_addr || !rw_len) {\n"
                '\t\tts_err("address(0x%x) and length(%d) can\'t be null",\n'
                "\t\t\trw_addr, rw_len);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (rw_flag != 1) {\n"
                '\t\tts_err("invalid rw flag %d, only support [1/2]", rw_flag);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!rw_addr || !rw_len || rw_len > sizeof(show_buf)) { /* COS17_R2_GOODIX_CORE_FIX */\n"
                '\t\tts_err("address(0x%x) and length(%d) invalid",\n'
                "\t\t\trw_addr, rw_len);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (rw_flag != 1) {\n"
                '\t\tts_err("invalid rw flag %d, only support [1/2]", rw_flag);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tchar *pos = NULL;\n"
                "\tchar *token = NULL;\n"
                "\tlong result = 0;\n"
                "\tint ret;\n"
                "\tint i;\n"
                "\n"
                "\tif (!buf || !count) {\n"
                '\t\tts_err("invalid parame");\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tif (buf[0] == 'r') {\n"
                "\t\trw_flag = 1;\n"
                "\t} else if (buf[0] == 'w') {\n"
                "\t\trw_flag = 2;\n"
                "\t} else {\n"
                '\t\tts_err("string must start with \'r/w\'");\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\t/* get addr */\n"
                "\tpos = (char *)buf;\n"
                "\tpos += 2;\n"
                '\ttoken = strsep(&pos, ":");\n'
                "\tif (!token) {\n"
                '\t\tts_err("invalid address info");\n'
                "\t\tgoto err_out;\n"
                "\t} else {\n"
                "\t\tif (kstrtol(token, 16, &result)) {\n"
                '\t\t\tts_err("failed get addr info");\n'
                "\t\t\tgoto err_out;\n"
                "\t\t}\n"
                "\t\trw_addr = (u32)result;\n"
                '\t\tts_info("rw addr is 0x%x", rw_addr);\n'
                "\t}\n"
                "\n"
                "\t/* get length */\n"
                '\ttoken = strsep(&pos, ":");\n'
                "\tif (!token) {\n"
                '\t\tts_err("invalid length info");\n'
                "\t\tgoto err_out;\n"
                "\t} else {\n"
                "\t\tif (kstrtol(token, 0, &result)) {\n"
                '\t\t\tts_err("failed get length info");\n'
                "\t\t\tgoto err_out;\n"
                "\t\t}\n"
                "\t\trw_len = (u32)result;\n"
                '\t\tts_info("rw length info is %d", rw_len);\n'
                "\t\tif (rw_len > sizeof(store_buf)) {\n"
                '\t\t\tts_err("data len > %lu", sizeof(store_buf));\n'
                "\t\t\tgoto err_out;\n"
                "\t\t}\n"
                "\t}\n",
                "\tchar *pos = NULL;\n"
                "\tchar *token = NULL;\n"
                "\tchar *kbuf = NULL;\n"
                "\tlong result = 0;\n"
                "\tu32 local_flag, local_addr, local_len;\n"
                "\tint ret;\n"
                "\tint i;\n"
                "\n"
                "\tif (!buf || count < 3 || count > PAGE_SIZE) {\n"
                '\t\tts_err("invalid parame");\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tif (buf[0] == 'r') {\n"
                "\t\tlocal_flag = 1;\n"
                "\t} else if (buf[0] == 'w') {\n"
                "\t\tlocal_flag = 2;\n"
                "\t} else {\n"
                '\t\tts_err("string must start with \'r/w\'");\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tkbuf = kstrndup(buf, count, GFP_KERNEL);\n"
                "\tif (!kbuf)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\t/* get addr */\n"
                "\tpos = kbuf + 2;\n"
                '\ttoken = strsep(&pos, ":");\n'
                "\tif (!token) {\n"
                '\t\tts_err("invalid address info");\n'
                "\t\tkfree(kbuf);\n"
                "\t\tgoto err_out;\n"
                "\t} else {\n"
                "\t\tif (kstrtol(token, 16, &result)) {\n"
                '\t\t\tts_err("failed get addr info");\n'
                "\t\t\tkfree(kbuf);\n"
                "\t\t\tgoto err_out;\n"
                "\t\t}\n"
                "\t\tlocal_addr = (u32)result;\n"
                '\t\tts_info("rw addr is 0x%x", local_addr);\n'
                "\t}\n"
                "\n"
                "\t/* get length */\n"
                '\ttoken = strsep(&pos, ":");\n'
                "\tif (!token) {\n"
                '\t\tts_err("invalid length info");\n'
                "\t\tkfree(kbuf);\n"
                "\t\tgoto err_out;\n"
                "\t} else {\n"
                "\t\tif (kstrtol(token, 0, &result)) {\n"
                '\t\t\tts_err("failed get length info");\n'
                "\t\t\tkfree(kbuf);\n"
                "\t\t\tgoto err_out;\n"
                "\t\t}\n"
                "\t\tif (result <= 0 || result > sizeof(store_buf) ||\n"
                "\t\t    result > sizeof(show_buf)) {\n"
                '\t\t\tts_err("data len > %lu", sizeof(store_buf));\n'
                "\t\t\tkfree(kbuf);\n"
                "\t\t\tgoto err_out;\n"
                "\t\t}\n"
                "\t\tlocal_len = (u32)result;\n"
                '\t\tts_info("rw length info is %d", local_len);\n'
                "\t}\n"
                "\trw_flag = local_flag;\n"
                "\trw_addr = local_addr;\n"
                "\trw_len = local_len;\n",
            ),
            (
                "\tif (rw_flag == 1)\n"
                "\t\treturn count;\n"
                "\n"
                "\tfor (i = 0; i < rw_len; i++) {\n"
                '\t\ttoken = strsep(&pos, ":");\n'
                "\t\tif (!token) {\n"
                '\t\t\tts_err("invalid data info");\n'
                "\t\t\tgoto err_out;\n"
                "\t\t} else {\n"
                "\t\t\tif (kstrtol(token, 16, &result)) {\n"
                '\t\t\t\tts_err("failed get data[%d] info", i);\n'
                "\t\t\t\tgoto err_out;\n"
                "\t\t\t}\n"
                "\t\t\tstore_buf[i] = (u8)result;\n"
                "\t\t\tts_info(\"get data[%d]=0x%x\", i, store_buf[i]);\n"
                "\t\t}\n"
                "\t}\n"
                "\tret = hw_ops->write(core_data, rw_addr, store_buf, rw_len);\n"
                "\tif (ret < 0) {\n"
                '\t\tts_err("failed write addr(%x) data %*ph", rw_addr,\n'
                "\t\t\trw_len, store_buf);\n"
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                '\tts_info("%s write to addr (%x) with data %*ph",\n'
                '\t\t"success", rw_addr, rw_len, store_buf);\n'
                "\n"
                "\treturn count;\n",
                "\tif (rw_flag == 1) {\n"
                "\t\tkfree(kbuf);\n"
                "\t\treturn count;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < rw_len; i++) {\n"
                '\t\ttoken = strsep(&pos, ":");\n'
                "\t\tif (!token) {\n"
                '\t\t\tts_err("invalid data info");\n'
                "\t\t\tkfree(kbuf);\n"
                "\t\t\tgoto err_out;\n"
                "\t\t} else {\n"
                "\t\t\tif (kstrtol(token, 16, &result)) {\n"
                '\t\t\t\tts_err("failed get data[%d] info", i);\n'
                "\t\t\t\tkfree(kbuf);\n"
                "\t\t\t\tgoto err_out;\n"
                "\t\t\t}\n"
                "\t\t\tstore_buf[i] = (u8)result;\n"
                '\t\t\tts_info("get data[%d]=0x%x", i, store_buf[i]);\n'
                "\t\t}\n"
                "\t}\n"
                "\tkfree(kbuf);\n"
                "\tret = hw_ops->write(core_data, rw_addr, store_buf, rw_len);\n"
                "\tif (ret < 0) {\n"
                '\t\tts_err("failed write addr(%x) data %*ph", rw_addr,\n'
                "\t\t\trw_len, store_buf);\n"
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                '\tts_info("%s write to addr (%x) with data %*ph",\n'
                '\t\t"success", rw_addr, rw_len, store_buf);\n'
                "\n"
                "\treturn count;\n",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(core_data->iovdd)) {\n"
                "\t\t\tret = PTR_ERR(core_data->iovdd);\n"
                '\t\t\tts_err("Failed to get regulator iovdd:%d", ret);\n'
                "\t\t\tcore_data->iovdd = NULL;\n"
                "\t\t}\n",
                "\t\tif (IS_ERR_OR_NULL(core_data->iovdd)) {\n"
                "\t\t\tret = core_data->iovdd ? PTR_ERR(core_data->iovdd) : -ENODEV;\n"
                '\t\t\tts_err("Failed to get regulator iovdd:%d", ret);\n'
                "\t\t\tcore_data->iovdd = NULL;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
            (
                "void goodix_ts_input_dev_remove(struct goodix_ts_core *core_data)\n"
                "{\n"
                "\tif (!core_data->input_dev)\n"
                "\t\treturn;\n"
                "\tinput_unregister_device(core_data->input_dev);\n"
                "\tinput_free_device(core_data->input_dev);\n"
                "\tcore_data->input_dev = NULL;\n"
                "}\n"
                "\n"
                "void goodix_ts_pen_dev_remove(struct goodix_ts_core *core_data)\n"
                "{\n"
                "\tif (!core_data->pen_dev)\n"
                "\t\treturn;\n"
                "\tinput_unregister_device(core_data->pen_dev);\n"
                "\tinput_free_device(core_data->pen_dev);\n"
                "\tcore_data->pen_dev = NULL;\n"
                "}\n",
                "void goodix_ts_input_dev_remove(struct goodix_ts_core *core_data)\n"
                "{\n"
                "\tif (!core_data->input_dev)\n"
                "\t\treturn;\n"
                "\tinput_unregister_device(core_data->input_dev);\n"
                "\tcore_data->input_dev = NULL;\n"
                "}\n"
                "\n"
                "void goodix_ts_pen_dev_remove(struct goodix_ts_core *core_data)\n"
                "{\n"
                "\tif (!core_data->pen_dev)\n"
                "\t\treturn;\n"
                "\tinput_unregister_device(core_data->pen_dev);\n"
                "\tcore_data->pen_dev = NULL;\n"
                "}\n",
            ),
            (
                "\tusb_psy = power_supply_get_by_name(\"usb\");\n"
                "\tif (usb_psy) {\n"
                "\t\trc = power_supply_get_property(usb_psy, POWER_SUPPLY_PROP_ONLINE, &val);\n"
                "\t\tif (!rc)\n"
                "\t\t\treturn val.intval;\n"
                "\t}\n",
                "\tusb_psy = power_supply_get_by_name(\"usb\");\n"
                "\tif (usb_psy) {\n"
                "\t\trc = power_supply_get_property(usb_psy, POWER_SUPPLY_PROP_ONLINE, &val);\n"
                "\t\tpower_supply_put(usb_psy);\n"
                "\t\tif (!rc)\n"
                "\t\t\treturn val.intval;\n"
                "\t}\n",
            ),
            (
                "\txiaomi_touch_interfaces.touch_mode[gtp_mode][SET_CUR_VALUE] = gtp_value;\n"
                "\tif (gtp_mode >= Touch_Mode_NUM) {\n"
                '\t\tts_err("gtp mode is error:%d", gtp_mode);\n'
                "\t\treturn -EINVAL;\n"
                "\t} else if (xiaomi_touch_interfaces.touch_mode[gtp_mode][SET_CUR_VALUE] >\n",
                "\tif (gtp_mode < 0 || gtp_mode >= Touch_Mode_NUM) {\n"
                '\t\tts_err("gtp mode is error:%d", gtp_mode);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\txiaomi_touch_interfaces.touch_mode[gtp_mode][SET_CUR_VALUE] = gtp_value;\n"
                "\tif (xiaomi_touch_interfaces.touch_mode[gtp_mode][SET_CUR_VALUE] >\n",
            ),
            (
                "\tif (pos < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (pos >= len)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (copy_to_user(buf, str, len))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\t*ppos = pos + len;\n"
                "\n"
                "\treturn len;\n"
                "}\n"
                "\n"
                "static ssize_t tpdbg_write(struct file *file, const char __user *buf,\n"
                "\t\tsize_t size, loff_t *ppos)\n"
                "{\n"
                "\tstruct goodix_ts_core *core_data = file->private_data;\n"
                "\tstruct goodix_ts_hw_ops *hw_ops = core_data->hw_ops;\n"
                "\tchar *cmd = kzalloc(size + 1, GFP_KERNEL);\n"
                "\tint ret = size;\n",
                "\tif (pos < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\treturn simple_read_from_buffer(buf, size, ppos, str, len);\n"
                "}\n"
                "\n"
                "static ssize_t tpdbg_write(struct file *file, const char __user *buf,\n"
                "\t\tsize_t size, loff_t *ppos)\n"
                "{\n"
                "\tstruct goodix_ts_core *core_data = file->private_data;\n"
                "\tstruct goodix_ts_hw_ops *hw_ops = core_data->hw_ops;\n"
                "\tchar *cmd;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!size || size > 64)\n"
                "\t\treturn -EINVAL;\n"
                "\tcmd = kzalloc(size + 1, GFP_KERNEL);\n"
                "\tret = size;\n",
            ),
            (
                "            if (sysfs_create_file(&core_data->goodix_touch_dev->kobj, &dev_attr_fod_test.attr)) {\n"
                '                ts_err("Failed to create fod_test sysfs group!\\n");\n'
                "                goto err_class_create;\n"
                "            }\n",
                "            if (sysfs_create_file(&core_data->goodix_touch_dev->kobj, &dev_attr_fod_test.attr)) {\n"
                '                ts_err("Failed to create fod_test sysfs group!\\n");\n'
                "                device_destroy(core_data->goodix_tp_class, 0x38);\n"
                "                core_data->goodix_touch_dev = NULL;\n"
                "                goto err_class_create;\n"
                "            }\n",
            ),
            (
                "err_class_create:\n"
                "    class_destroy(core_data->goodix_tp_class);\n"
                "    core_data->goodix_tp_class = NULL;\n",
                "err_class_create:\n"
                "#ifndef GOODIX_XIAOMI_TOUCHFEATURE\n"
                "    class_destroy(core_data->goodix_tp_class);\n"
                "#endif\n"
                "    core_data->goodix_tp_class = NULL;\n",
            ),
        ],
    )

    # [W2-9] goodix_brl_fwupdate.c: fix AB-BA sysfs deadlock, lockless fwsize_show, and vzalloc leak
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_brl_fwupdate.c",
        "/* COS17_R2_GOODIX_FWUPDATE_LOCK_FIX */",
        "goodix_brl_fwupdate.c fix AB-BA sysfs deadlock, fwsize_show race, and goodix_sysfs_fw leak",
        [
            (
                "\tif (fw_ctrl && fw_ctrl->fw_data.firmware)\n"
                '\t\tr = snprintf(buf, PAGE_SIZE, "%zu\\n",\n'
                "\t\t\t\tfw_ctrl->fw_data.firmware->size);\n"
                "\treturn r;\n",
                "\tmutex_lock(&fw_ctrl->mutex); /* COS17_R2_GOODIX_FWUPDATE_LOCK_FIX */\n"
                "\tif (fw_ctrl->fw_data.firmware)\n"
                '\t\tr = snprintf(buf, PAGE_SIZE, "%zu\\n",\n'
                "\t\t\t\tfw_ctrl->fw_data.firmware->size);\n"
                "\tmutex_unlock(&fw_ctrl->mutex);\n"
                "\treturn r;\n",
            ),
            (
                "\tmutex_lock(&goodix_fw_update_ctrl.mutex);\n"
                "\tgoodix_fw_sysfs_remove();\n"
                "\tgoodix_fw_update_ctrl.initialized = 0;\n"
                "\tmutex_unlock(&goodix_fw_update_ctrl.mutex);\n",
                "\tgoodix_fw_sysfs_remove();\n"
                "\tmutex_lock(&goodix_fw_update_ctrl.mutex);\n"
                "\tif (goodix_sysfs_fw) {\n"
                "\t\tif (goodix_fw_update_ctrl.fw_data.firmware == goodix_sysfs_fw)\n"
                "\t\t\tgoodix_fw_update_ctrl.fw_data.firmware = NULL;\n"
                "\t\tvfree(goodix_sysfs_fw->data);\n"
                "\t\tvfree(goodix_sysfs_fw);\n"
                "\t\tgoodix_sysfs_fw = NULL;\n"
                "\t}\n"
                "\tgoodix_fw_update_ctrl.initialized = 0;\n"
                "\tmutex_unlock(&goodix_fw_update_ctrl.mutex);\n",
            ),
        ],
    )

    # [W2-10] goodix_brl_spi.c: free partial rx_buf/tx_buf on OOM
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_brl_spi.c",
        "/* COS17_R2_GOODIX_SPI_OOM_FIX */",
        "goodix_brl_spi.c free partial rx_buf/tx_buf on allocation failure",
        [
            (
                "\trx_buf = kzalloc(SPI_READ_PREFIX_LEN + len, GFP_KERNEL);\n"
                "\ttx_buf = kzalloc(SPI_READ_PREFIX_LEN + len, GFP_KERNEL);\n"
                "\tif (!rx_buf || !tx_buf) {\n"
                '\t\tts_err("alloc tx/rx_buf failed, size:%d",\n'
                "\t\t\tSPI_READ_PREFIX_LEN + len);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\trx_buf = kzalloc(SPI_READ_PREFIX_LEN + len, GFP_KERNEL); /* COS17_R2_GOODIX_SPI_OOM_FIX */\n"
                "\ttx_buf = kzalloc(SPI_READ_PREFIX_LEN + len, GFP_KERNEL);\n"
                "\tif (!rx_buf || !tx_buf) {\n"
                '\t\tts_err("alloc tx/rx_buf failed, size:%d",\n'
                "\t\t\tSPI_READ_PREFIX_LEN + len);\n"
                "\t\tkfree(rx_buf);\n"
                "\t\tkfree(tx_buf);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\trx_buf = kzalloc(SPI_READ_PREFIX_LEN - 1 + len, GFP_KERNEL);\n"
                "\ttx_buf = kzalloc(SPI_READ_PREFIX_LEN - 1 + len, GFP_KERNEL);\n"
                "\tif (!rx_buf || !tx_buf) {\n"
                '\t\tts_err("alloc tx/rx_buf failed, size:%d",\n'
                "\t\t\tSPI_READ_PREFIX_LEN - 1 + len);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\trx_buf = kzalloc(SPI_READ_PREFIX_LEN - 1 + len, GFP_KERNEL);\n"
                "\ttx_buf = kzalloc(SPI_READ_PREFIX_LEN - 1 + len, GFP_KERNEL);\n"
                "\tif (!rx_buf || !tx_buf) {\n"
                '\t\tts_err("alloc tx/rx_buf failed, size:%d",\n'
                "\t\t\tSPI_READ_PREFIX_LEN - 1 + len);\n"
                "\t\tkfree(rx_buf);\n"
                "\t\tkfree(tx_buf);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. FOCALTECH 3680 & XIAOMI TOUCH (drivers/input/touchscreen/)
    # =========================================================================

    # [W2-11] focaltech_ex_fun.c: clear proc_entry after proc_remove to prevent double-free UAF
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_ex_fun.c",
        "/* COS17_R2_FTS_PROC_NULL_FIX */",
        "focaltech_ex_fun.c clear proc_entry after proc_remove to avoid double proc_remove UAF",
        [
            (
                "    if (proc->proc_entry) {\n"
                "#if (LINUX_VERSION_CODE >= KERNEL_VERSION(3, 10, 0))\n"
                "        proc_remove(proc->proc_entry);\n"
                "#else\n"
                "        remove_proc_entry(PROC_NAME, NULL);\n"
                "#endif\n"
                "    }\n"
                "\n"
                "#if (LINUX_VERSION_CODE >= KERNEL_VERSION(3, 10, 0))\n"
                "    if (ts_data->proc_ta.proc_entry)\n"
                "        proc_remove(ts_data->proc_ta.proc_entry);\n"
                "#endif\n",
                "    if (proc->proc_entry) { /* COS17_R2_FTS_PROC_NULL_FIX */\n"
                "#if (LINUX_VERSION_CODE >= KERNEL_VERSION(3, 10, 0))\n"
                "        proc_remove(proc->proc_entry);\n"
                "#else\n"
                "        remove_proc_entry(PROC_NAME, NULL);\n"
                "#endif\n"
                "        proc->proc_entry = NULL;\n"
                "    }\n"
                "\n"
                "#if (LINUX_VERSION_CODE >= KERNEL_VERSION(3, 10, 0))\n"
                "    if (ts_data->proc_ta.proc_entry) {\n"
                "        proc_remove(ts_data->proc_ta.proc_entry);\n"
                "        ts_data->proc_ta.proc_entry = NULL;\n"
                "    }\n"
                "#endif\n",
            ),
        ],
    )

    # [W2-12..14] focaltech_core.c:
    # - Balance power_supply_get_by_name("usb") with power_supply_put().
    # - Guard negative mode in fts_reset_mode() & pass mode to FTS_ERROR.
    # - Do not register same fb_notif on two notifier chains; unregister
    #   mi_disp + power_supply_notifier BEFORE canceling works & destroying wq;
    #   do not class_destroy borrowed xiaomi_touch class.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_core.c",
        "/* COS17_R2_FTS_CORE_FIX */",
        "focaltech_core.c fix psy leak, negative mode OOB, dual notifier chain corruption, and remove UAF",
        [
            (
                "\tusb_psy = power_supply_get_by_name(\"usb\");\n"
                "\tif (usb_psy) {\n"
                "\t\trc = power_supply_get_property(usb_psy, POWER_SUPPLY_PROP_ONLINE, &val);\n"
                "\t\tif (!rc)\n"
                "\t\t\treturn val.intval;\n"
                "\t}\n",
                "\tusb_psy = power_supply_get_by_name(\"usb\"); /* COS17_R2_FTS_CORE_FIX */\n"
                "\tif (usb_psy) {\n"
                "\t\trc = power_supply_get_property(usb_psy, POWER_SUPPLY_PROP_ONLINE, &val);\n"
                "\t\tpower_supply_put(usb_psy);\n"
                "\t\tif (!rc)\n"
                "\t\t\treturn val.intval;\n"
                "\t}\n",
            ),
            (
                "    } else if (mode < Touch_Report_Rate) {\n"
                "        fts_restore_mode_value(mode, GET_DEF_VALUE);\n"
                "    } else {\n"
                '        FTS_ERROR("mode:%d don\'t support");\n'
                "    }\n",
                "    } else if (mode > Touch_Game_Mode && mode < Touch_Report_Rate) {\n"
                "        fts_restore_mode_value(mode, GET_DEF_VALUE);\n"
                "    } else {\n"
                '        FTS_ERROR("mode:%d don\'t support", mode);\n'
                "    }\n",
            ),
            (
                "    if (mode < Touch_Mode_NUM && mode >= 0) {\n"
                "        value = xiaomi_touch_interfaces.touch_mode[mode][value_type];\n"
                '        /* FTS_INFO("mode:%d, value_type:%d, value:%d", mode, value_type, value); */\n'
                "    } else {\n"
                '        FTS_ERROR("mode:%d don\'t support");\n'
                "    }\n",
                "    if (mode < Touch_Mode_NUM && mode >= 0) {\n"
                "        value = xiaomi_touch_interfaces.touch_mode[mode][value_type];\n"
                '        /* FTS_INFO("mode:%d, value_type:%d, value:%d", mode, value_type, value); */\n'
                "    } else {\n"
                '        FTS_ERROR("mode:%d don\'t support", mode);\n'
                "    }\n",
            ),
            (
                "#elif defined(CONFIG_DRM)\n"
                "    ts_data->fb_notif.notifier_call = drm_notifier_callback;\n"
                "    ret = mi_disp_register_client(&ts_data->fb_notif);\n"
                "    if (ret) {\n"
                '        FTS_ERROR("[DRM]Unable to register fb_notifier: %d", ret);\n'
                "    }\n"
                "#if defined(CONFIG_DRM_PANEL)\n"
                "    if (active_panel) {\n"
                "        ret = drm_panel_notifier_register(active_panel, &ts_data->fb_notif);\n"
                "        if (ret)\n"
                '            FTS_ERROR("[DRM]drm_panel_notifier_register fail: %d\\n", ret);\n'
                "    }\n"
                "#else\n"
                "    ret = msm_drm_register_client(&ts_data->fb_notif);\n"
                "    if (ret) {\n"
                '        FTS_ERROR("[DRM]Unable to register fb_notifier: %d\\n", ret);\n'
                "    }\n"
                "#endif\n",
                "#elif defined(CONFIG_DRM)\n"
                "    ts_data->fb_notif.notifier_call = drm_notifier_callback;\n"
                "    ret = mi_disp_register_client(&ts_data->fb_notif);\n"
                "    if (ret) {\n"
                '        FTS_ERROR("[DRM]Unable to register fb_notifier: %d", ret);\n'
                "    }\n",
            ),
            (
                "err_class_create:\n"
                "    class_destroy(ts_data->fts_tp_class);\n"
                "    ts_data->fts_tp_class = NULL;\n",
                "err_class_create:\n"
                "    ts_data->fts_tp_class = NULL;\n",
            ),
            (
                "    cancel_work_sync(&fts_data->resume_work);\n"
                "    cancel_work_sync(&fts_data->suspend_work);\n"
                "    fts_point_report_check_exit(ts_data);\n",
                "    power_supply_unreg_notifier(&ts_data->power_supply_notifier);\n"
                "#if defined(CONFIG_DRM)\n"
                "    mi_disp_unregister_client(&ts_data->fb_notif);\n"
                "#endif\n"
                "    cancel_work_sync(&ts_data->power_supply_work);\n"
                "    cancel_work_sync(&fts_data->resume_work);\n"
                "    cancel_work_sync(&fts_data->suspend_work);\n"
                "    fts_point_report_check_exit(ts_data);\n",
            ),
            (
                "#elif defined(CONFIG_DRM)\n"
                "#if defined(CONFIG_DRM_PANEL)\n"
                "    if (active_panel)\n"
                "        drm_panel_notifier_unregister(active_panel, &ts_data->fb_notif);\n"
                "#else\n"
                "    if (msm_drm_unregister_client(&ts_data->fb_notif))\n"
                '        FTS_ERROR("[DRM]Error occurred while unregistering fb_notifier.\\n");\n'
                "#endif\n",
                "#elif defined(CONFIG_DRM)\n"
                "    /* mi_disp_unregister_client already called before workqueue teardown */\n",
            ),
        ],
    )

    # [W2-15] focaltech_test.c: avoid unlocking unheld mutex and enabling IRQ on early exit
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_test/focaltech_test.c",
        "/* COS17_R2_FTS_TEST_LOCK_FIX */",
        "focaltech_test.c skip mutex_unlock and fts_irq_enable on early suspend/OOM exits in datadump_show",
        [
            (
                "    if (ts_data->suspended) {\n"
                '        FTS_INFO("In suspend, no test, return now");\n'
                "        ret = -EINVAL;\n"
                "        goto out;\n"
                "    }\n"
                "    rawdata = (int *)vmalloc(PAGE_SIZE * 2);\n"
                "    if (!rawdata) {\n"
                "        ret = -ENOMEM;\n"
                "        goto out;\n"
                "    }\n"
                "    memset(rawdata, 0, PAGE_SIZE * 2);\n"
                "    differ_data = (int *)vmalloc(PAGE_SIZE * 2);\n"
                "    if (!differ_data) {\n"
                "        ret = -ENOMEM;\n"
                "        goto out;\n"
                "    }\n",
                "    if (ts_data->suspended) { /* COS17_R2_FTS_TEST_LOCK_FIX */\n"
                '        FTS_INFO("In suspend, no test, return now");\n'
                "        ret = -EINVAL;\n"
                "        goto out_free;\n"
                "    }\n"
                "    rawdata = (int *)vmalloc(PAGE_SIZE * 2);\n"
                "    if (!rawdata) {\n"
                "        ret = -ENOMEM;\n"
                "        goto out_free;\n"
                "    }\n"
                "    memset(rawdata, 0, PAGE_SIZE * 2);\n"
                "    differ_data = (int *)vmalloc(PAGE_SIZE * 2);\n"
                "    if (!differ_data) {\n"
                "        ret = -ENOMEM;\n"
                "        goto out_free;\n"
                "    }\n",
            ),
            (
                "out:\n"
                "    enter_work_mode();\n"
                "    fts_irq_enable();\n"
                "    mutex_unlock(&input_dev->mutex);\n"
                "    if (rawdata) {\n",
                "out:\n"
                "    enter_work_mode();\n"
                "    fts_irq_enable();\n"
                "    mutex_unlock(&input_dev->mutex);\n"
                "out_free:\n"
                "    if (rawdata) {\n",
            ),
        ],
    )

    # [W2-16 & W2-17] xiaomi_touch.c:
    # - Lock xiaomi_touch_dev.mutex instead of device-core dev->mutex (AB-BA deadlock).
    # - Remove /proc/last_touch_events BEFORE freeing last_touch_events; clear touch_pdata.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/xiaomi/xiaomi_touch.c",
        "/* COS17_R2_XIAOMI_TOUCH_FIX */",
        "xiaomi_touch.c fix dev->mutex AB-BA deadlock and procfs remove teardown UAF",
        [
            (
                "\tmutex_lock(&dev->mutex);\n"
                "\n"
                "\tif (!touch_pdata || !touch_pdata->touch_data[0]) {\n"
                "\t\tmutex_unlock(&dev->mutex);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\tsz = clamp(touch_data->thp_cmd_size, 0, MAX_BUF_SIZE);\n"
                "\tbytes = min_t(size_t, (size_t)sz * sizeof(int), PAGE_SIZE);\n"
                "\tmemcpy(buf, touch_data->thp_cmd_buf, bytes);\n"
                "\tmutex_unlock(&dev->mutex);\n",
                "\tmutex_lock(&xiaomi_touch_dev.mutex); /* COS17_R2_XIAOMI_TOUCH_FIX */\n"
                "\n"
                "\tif (!touch_pdata || !touch_pdata->touch_data[0]) {\n"
                "\t\tmutex_unlock(&xiaomi_touch_dev.mutex);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\tsz = clamp(touch_data->thp_cmd_size, 0, MAX_BUF_SIZE);\n"
                "\tbytes = min_t(size_t, (size_t)sz * sizeof(int), PAGE_SIZE);\n"
                "\tmemcpy(buf, touch_data->thp_cmd_buf, bytes);\n"
                "\tmutex_unlock(&xiaomi_touch_dev.mutex);\n",
            ),
            (
                "\tmutex_lock(&dev->mutex);\n"
                "\tmemcpy(touch_data->thp_cmd_buf, input, sizeof(int) * para_cnt);\n"
                "\ttouch_data->thp_cmd_size = para_cnt;\n"
                "\tmutex_unlock(&dev->mutex);\n",
                "\tmutex_lock(&xiaomi_touch_dev.mutex);\n"
                "\tmemcpy(touch_data->thp_cmd_buf, input, sizeof(int) * para_cnt);\n"
                "\ttouch_data->thp_cmd_size = para_cnt;\n"
                "\tmutex_unlock(&xiaomi_touch_dev.mutex);\n",
            ),
            (
                "\tif (touch_pdata->last_touch_events) {\n"
                "\t\tkfree(touch_pdata->last_touch_events);\n"
                "\t\ttouch_pdata->last_touch_events = NULL;\n"
                "\t}\n"
                "\tif (touch_pdata->last_touch_events_proc != NULL) {\n"
                '\t\tremove_proc_entry("last_touch_events", NULL);\n'
                "\t\ttouch_pdata->last_touch_events_proc = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (touch_pdata->touch_data[0]) {\n"
                "\t\tkfree(touch_pdata->touch_data[0]);\n"
                "\t\ttouch_pdata->touch_data[0] = NULL;\n"
                "\t}\n"
                "\tif (touch_pdata->touch_data[1]) {\n"
                "\t\tkfree(touch_pdata->touch_data[1]);\n"
                "\t\ttouch_pdata->touch_data[1] = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
                "\tif (touch_pdata->last_touch_events_proc != NULL) {\n"
                '\t\tremove_proc_entry("last_touch_events", NULL);\n'
                "\t\ttouch_pdata->last_touch_events_proc = NULL;\n"
                "\t}\n"
                "\tif (touch_pdata->last_touch_events) {\n"
                "\t\tkfree(touch_pdata->last_touch_events);\n"
                "\t\ttouch_pdata->last_touch_events = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (touch_pdata->touch_data[0]) {\n"
                "\t\tkfree(touch_pdata->touch_data[0]);\n"
                "\t\ttouch_pdata->touch_data[0] = NULL;\n"
                "\t}\n"
                "\tif (touch_pdata->touch_data[1]) {\n"
                "\t\tkfree(touch_pdata->touch_data[1]);\n"
                "\t\ttouch_pdata->touch_data[1] = NULL;\n"
                "\t}\n"
                "\ttouch_pdata = NULL;\n"
                "\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 3. GOODIX FOD FINGERPRINT (drivers/input/fingerprint/goodix_fod/)
    # =========================================================================

    # [W2-18] netlink.c: zero-initialize 32B netlink payload before copying short event string
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/fingerprint/goodix_fod/netlink.c",
        "/* COS17_R2_GOODIX_FOD_ZERO_FIX */",
        "goodix_fod/netlink.c zero-init 32B netlink message buffer to prevent slab infoleak",
        [
            (
                "\tNETLINK_CB(skb_1).portid = 0;\n"
                "\tNETLINK_CB(skb_1).dst_group = 0;\n"
                "\tmemcpy(NLMSG_DATA(nlh), message, slen);\n"
                "\t((char *)NLMSG_DATA(nlh))[slen] = '\\0';\n",
                "\tNETLINK_CB(skb_1).portid = 0; /* COS17_R2_GOODIX_FOD_ZERO_FIX */\n"
                "\tNETLINK_CB(skb_1).dst_group = 0;\n"
                "\tmemset(NLMSG_DATA(nlh), 0, MAX_MSGSIZE);\n"
                "\tmemcpy(NLMSG_DATA(nlh), message, slen);\n"
                "\t((char *)NLMSG_DATA(nlh))[slen] = '\\0';\n",
            ),
        ],
    )

    # [W2-19] gf_spi.c: balance enable_irq_wake and prevent double free_irq/gpio_free in gf_remove
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/fingerprint/goodix_fod/gf_spi.c",
        "/* COS17_R2_GF_SPI_IRQ_GPIO_FIX */",
        "gf_spi.c balance disable_irq_wake and avoid double free_irq/gpio_free on remove",
        [
            (
                "\tif (gf_dev->users > 0 && --gf_dev->users == 0) {\n"
                '\t\tpr_debug("disble_irq. irq = %d\\n", gf_dev->irq);\n'
                "\t\tgf_disable_irq(gf_dev);\n"
                "\t\t/*power off the sensor */\n"
                "\t\tgf_dev->device_available = 0;\n"
                "\t\tfree_irq(gf_dev->irq, gf_dev);\n"
                "\t\tgpio_free(gf_dev->irq_gpio);\n"
                "\t\tgpio_free(gf_dev->reset_gpio);\n"
                "\t\tgf_power_off(gf_dev);\n"
                "#ifdef GF_PW_CTL\n"
                "\t\tgpio_free(gf_dev->pwr_gpio);\n"
                "#endif\n"
                "\t}\n",
                "\tif (gf_dev->users > 0 && --gf_dev->users == 0) { /* COS17_R2_GF_SPI_IRQ_GPIO_FIX */\n"
                '\t\tpr_debug("disble_irq. irq = %d\\n", gf_dev->irq);\n'
                "\t\tgf_disable_irq(gf_dev);\n"
                "\t\t/*power off the sensor */\n"
                "\t\tgf_dev->device_available = 0;\n"
                "\t\tif (gf_dev->irq) {\n"
                "\t\t\tdisable_irq_wake(gf_dev->irq);\n"
                "\t\t\tfree_irq(gf_dev->irq, gf_dev);\n"
                "\t\t\tgf_dev->irq = 0;\n"
                "\t\t}\n"
                "\t\tif (gpio_is_valid(gf_dev->irq_gpio)) {\n"
                "\t\t\tgpio_free(gf_dev->irq_gpio);\n"
                "\t\t\tgf_dev->irq_gpio = -EINVAL;\n"
                "\t\t}\n"
                "\t\tif (gpio_is_valid(gf_dev->reset_gpio)) {\n"
                "\t\t\tgpio_free(gf_dev->reset_gpio);\n"
                "\t\t\tgf_dev->reset_gpio = -EINVAL;\n"
                "\t\t}\n"
                "\t\tgf_power_off(gf_dev);\n"
                "#ifdef GF_PW_CTL\n"
                "\t\tif (gpio_is_valid(gf_dev->pwr_gpio)) {\n"
                "\t\t\tgpio_free(gf_dev->pwr_gpio);\n"
                "\t\t\tgf_dev->pwr_gpio = -EINVAL;\n"
                "\t\t}\n"
                "#endif\n"
                "\t}\n",
            ),
            (
                "\t/* make sure ops on existing fds can abort cleanly */\n"
                "\tif (gf_dev->irq) {\n"
                "\t\tfree_irq(gf_dev->irq, gf_dev);\n"
                "\t}\n",
                "\t/* make sure ops on existing fds can abort cleanly */\n"
                "\tmutex_lock(&device_list_lock);\n"
                "\tif (gf_dev->irq) {\n"
                "\t\tdisable_irq_wake(gf_dev->irq);\n"
                "\t\tfree_irq(gf_dev->irq, gf_dev);\n"
                "\t\tgf_dev->irq = 0;\n"
                "\t}\n"
                "\tmutex_unlock(&device_list_lock);\n",
            ),
        ],
    )

    # =========================================================================
    # 4. AW8622X / AW8624 HAPTICS (drivers/input/misc/aw8622x_haptic/)
    # =========================================================================

    # [W2-20..22] aw8622x.c:
    # - Fix impossible && bounds check -> || and protect rtp_container with rtp_lock.
    # - Move mutex_unlock(&aw8622x->haptic_audio.lock) and kfree(hap_ctr) inside if (databuf[2]).
    # - Remove double mutex_unlock on -ERESTARTSYS in aw8622x_haptics_upload_effect.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/misc/aw8622x_haptic/aw8622x.c",
        "/* COS17_R2_AW8622X_FIX */",
        "aw8622x.c fix rtp_container UAF lock, impossible bounds check, haptic_audio unlock, and double unlock",
        [
            (
                "\tif ((aw8622x->effect_id < aw8622x->dts_info.effect_id_boundary) &&\n"
                "\t    (aw8622x->effect_id > aw8622x->dts_info.effect_max))\n"
                "\t\treturn;\n",
                "\tif ((aw8622x->effect_id < aw8622x->dts_info.effect_id_boundary) || /* COS17_R2_AW8622X_FIX */\n"
                "\t    (aw8622x->effect_id > aw8622x->dts_info.effect_max))\n"
                "\t\treturn;\n",
            ),
            (
                "\t\t/* fw loaded */\n"
                "\t\tret = request_firmware(&rtp_file,\n"
                "\t\t\t\t       aw8622x_rtp_name[aw8622x->rtp_file_num],\n"
                "\t\t\t\t       aw8622x->dev);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\taw_dev_err(aw8622x->dev, "%s: failed to read %s\\n", __func__,\n'
                "\t\t\t\t   aw8622x_rtp_name[aw8622x->rtp_file_num]);\n"
                "\t\t\tif (aw8622x->wk_lock_flag == 1) {\n"
                "\t\t\t\t\tpm_relax(aw8622x->dev);\n"
                "\t\t\t\t\taw8622x->wk_lock_flag = 0;\n"
                "\t\t\t\t}\n"
                "\t\t\tmutex_unlock(&aw8622x->lock);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\taw8622x->rtp_init = 0;\n"
                "\t\tvfree(aw8622x->rtp_container);\n"
                "\t\taw8622x->rtp_container = vmalloc(rtp_file->size + sizeof(int));\n"
                "\t\tif (!aw8622x->rtp_container) {\n"
                "\t\t\trelease_firmware(rtp_file);\n"
                '\t\t\taw_dev_err(aw8622x->dev, "%s: error allocating memory\\n",\n'
                "\t\t\t\t   __func__);\n"
                "\t\t    if (aw8622x->wk_lock_flag == 1) {\n"
                "\t\t\t\t\tpm_relax(aw8622x->dev);\n"
                "\t\t\t\t\taw8622x->wk_lock_flag = 0;\n"
                "\t\t\t\t}\n"
                "\t\t\tmutex_unlock(&aw8622x->lock);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\taw8622x->rtp_container->len = rtp_file->size;\n"
                '\t\taw_dev_err(aw8622x->dev, "%s: rtp file:[%s] size = %dbytes\\n",\n'
                "\t\t\t    __func__, aw8622x_rtp_name[aw8622x->rtp_file_num],\n"
                "\t\t\t    aw8622x->rtp_container->len);\n"
                "\t\tmemcpy(aw8622x->rtp_container->data, rtp_file->data, rtp_file->size);\n"
                "\t\trelease_firmware(rtp_file);\n"
                "\t\taw8622x->rtp_init = 1;\n",
                "\t\taw8622x->rtp_init = 0;\n"
                "\t\t/* fw loaded */\n"
                "\t\tret = request_firmware(&rtp_file,\n"
                "\t\t\t\t       aw8622x_rtp_name[aw8622x->rtp_file_num],\n"
                "\t\t\t\t       aw8622x->dev);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\taw_dev_err(aw8622x->dev, "%s: failed to read %s\\n", __func__,\n'
                "\t\t\t\t   aw8622x_rtp_name[aw8622x->rtp_file_num]);\n"
                "\t\t\tif (aw8622x->wk_lock_flag == 1) {\n"
                "\t\t\t\t\tpm_relax(aw8622x->dev);\n"
                "\t\t\t\t\taw8622x->wk_lock_flag = 0;\n"
                "\t\t\t\t}\n"
                "\t\t\tmutex_unlock(&aw8622x->lock);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tmutex_lock(&aw8622x->rtp_lock);\n"
                "\t\tvfree(aw8622x->rtp_container);\n"
                "\t\taw8622x->rtp_container = vmalloc(rtp_file->size + sizeof(int));\n"
                "\t\tif (!aw8622x->rtp_container) {\n"
                "\t\t\tmutex_unlock(&aw8622x->rtp_lock);\n"
                "\t\t\trelease_firmware(rtp_file);\n"
                '\t\t\taw_dev_err(aw8622x->dev, "%s: error allocating memory\\n",\n'
                "\t\t\t\t   __func__);\n"
                "\t\t    if (aw8622x->wk_lock_flag == 1) {\n"
                "\t\t\t\t\tpm_relax(aw8622x->dev);\n"
                "\t\t\t\t\taw8622x->wk_lock_flag = 0;\n"
                "\t\t\t\t}\n"
                "\t\t\tmutex_unlock(&aw8622x->lock);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\taw8622x->rtp_container->len = rtp_file->size;\n"
                '\t\taw_dev_err(aw8622x->dev, "%s: rtp file:[%s] size = %dbytes\\n",\n'
                "\t\t\t    __func__, aw8622x_rtp_name[aw8622x->rtp_file_num],\n"
                "\t\t\t    aw8622x->rtp_container->len);\n"
                "\t\tmemcpy(aw8622x->rtp_container->data, rtp_file->data, rtp_file->size);\n"
                "\t\taw8622x->rtp_init = 1;\n"
                "\t\tmutex_unlock(&aw8622x->rtp_lock);\n"
                "\t\trelease_firmware(rtp_file);\n",
            ),
            (
                "\t\t\t\t\tHRTIMER_MODE_REL);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&aw8622x->haptic_audio.lock);\n"
                "\t\tkfree(hap_ctr);\n"
                "\t}\n",
                "\t\t\t\t\tHRTIMER_MODE_REL);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tmutex_unlock(&aw8622x->haptic_audio.lock);\n"
                "\t\t\tkfree(hap_ctr);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\tif (ret == -ERESTARTSYS) {\n"
                "\t\t\tmutex_unlock(&aw8622x->lock);\n"
                '\t\t\tpr_err("%s: wake up by signal return erro\\n", __func__);\n'
                "\t\t\treturn ret;\n"
                "\t\t}\n",
                "\t\tif (ret == -ERESTARTSYS) {\n"
                '\t\t\tpr_err("%s: wake up by signal return erro\\n", __func__);\n'
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
        ],
    )

    # [W2-20 & W2-22] aw8624.c: fix impossible && bounds check, rtp_lock protection, double unlock
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/misc/aw8622x_haptic/aw8624.c",
        "/* COS17_R2_AW8624_FIX */",
        "aw8624.c fix rtp_lock UAF, impossible bounds check, and double mutex_unlock on -ERESTARTSYS",
        [
            (
                "\tif ((aw8624->effect_id < aw8624->info.effect_id_boundary) &&\n"
                "\t    (aw8624->effect_id > aw8624->info.effect_max))\n"
                "\t\treturn;\n",
                "\tif ((aw8624->effect_id < aw8624->info.effect_id_boundary) || /* COS17_R2_AW8624_FIX */\n"
                "\t    (aw8624->effect_id > aw8624->info.effect_max))\n"
                "\t\treturn;\n",
            ),
            (
                "\t\t/* fw loaded */\n"
                "\t\tret = request_firmware(&rtp_file,\n"
                "\t\t\t\t       aw8624_rtp_name[aw8624->rtp_file_num],\n"
                "\t\t\t\t       aw8624->dev);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\tpr_err("%s: failed to read %s\\n", __func__,\n'
                "\t\t\t       aw8624_rtp_name[aw8624->rtp_file_num]);\n"
                "\t\t\tif (aw8624->wk_lock_flag == 1) {\n"
                "\t\t\t\tpm_relax(aw8624->dev);\n"
                "\t\t\t\taw8624->wk_lock_flag = 0;\n"
                "\t\t\t}\n"
                "\t\t\tmutex_unlock(&aw8624->lock);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\taw8624->rtp_init = 0;\n"
                "\t\tvfree(aw8624_rtp);\n"
                "\t\taw8624_rtp = vmalloc(rtp_file->size + sizeof(int));\n"
                "\t\tif (!aw8624_rtp) {\n"
                "\t\t\trelease_firmware(rtp_file);\n"
                '\t\t\tpr_err("%s: error allocating memory\\n", __func__);\n'
                "\t\t\tif (aw8624->wk_lock_flag == 1) {\n"
                "\t\t\t\tpm_relax(aw8624->dev);\n"
                "\t\t\t\taw8624->wk_lock_flag = 0;\n"
                "\t\t\t}\n"
                "\t\t\tmutex_unlock(&aw8624->lock);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\taw8624_rtp->len = rtp_file->size;\n"
                '\t\tpr_info("%s: rtp file [%s] size = %d\\n", __func__,\n'
                "\t\t\taw8624_rtp_name[aw8624->rtp_file_num], aw8624_rtp->len);\n"
                "\t\tmemcpy(aw8624_rtp->data, rtp_file->data, rtp_file->size);\n"
                "\t\trelease_firmware(rtp_file);\n"
                "\n"
                "\t\taw8624->rtp_init = 1;\n",
                "\t\taw8624->rtp_init = 0;\n"
                "\t\t/* fw loaded */\n"
                "\t\tret = request_firmware(&rtp_file,\n"
                "\t\t\t\t       aw8624_rtp_name[aw8624->rtp_file_num],\n"
                "\t\t\t\t       aw8624->dev);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\tpr_err("%s: failed to read %s\\n", __func__,\n'
                "\t\t\t       aw8624_rtp_name[aw8624->rtp_file_num]);\n"
                "\t\t\tif (aw8624->wk_lock_flag == 1) {\n"
                "\t\t\t\tpm_relax(aw8624->dev);\n"
                "\t\t\t\taw8624->wk_lock_flag = 0;\n"
                "\t\t\t}\n"
                "\t\t\tmutex_unlock(&aw8624->lock);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tmutex_lock(&aw8624->rtp_lock);\n"
                "\t\tvfree(aw8624_rtp);\n"
                "\t\taw8624_rtp = vmalloc(rtp_file->size + sizeof(int));\n"
                "\t\tif (!aw8624_rtp) {\n"
                "\t\t\tmutex_unlock(&aw8624->rtp_lock);\n"
                "\t\t\trelease_firmware(rtp_file);\n"
                '\t\t\tpr_err("%s: error allocating memory\\n", __func__);\n'
                "\t\t\tif (aw8624->wk_lock_flag == 1) {\n"
                "\t\t\t\tpm_relax(aw8624->dev);\n"
                "\t\t\t\taw8624->wk_lock_flag = 0;\n"
                "\t\t\t}\n"
                "\t\t\tmutex_unlock(&aw8624->lock);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\taw8624_rtp->len = rtp_file->size;\n"
                '\t\tpr_info("%s: rtp file [%s] size = %d\\n", __func__,\n'
                "\t\t\taw8624_rtp_name[aw8624->rtp_file_num], aw8624_rtp->len);\n"
                "\t\tmemcpy(aw8624_rtp->data, rtp_file->data, rtp_file->size);\n"
                "\t\taw8624->rtp_init = 1;\n"
                "\t\tmutex_unlock(&aw8624->rtp_lock);\n"
                "\t\trelease_firmware(rtp_file);\n",
            ),
            (
                "\t\tif (ret == -ERESTARTSYS) {\n"
                "\t\t\tmutex_unlock(&aw8624->lock);\n"
                '\t\t\tpr_err("%s: wake up by signal return erro\\n", __func__);\n'
                "\t\t\treturn ret;\n"
                "\t\t}\n",
                "\t\tif (ret == -ERESTARTSYS) {\n"
                '\t\t\tpr_err("%s: wake up by signal return erro\\n", __func__);\n'
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
        ],
    )

    # [W2-23] aw_haptic.c (CRLF!): fix teardown ordering (sysfs/IRQ -> timers -> works -> wq -> vfree -> mutex_destroy)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/misc/aw8622x_haptic/aw_haptic.c",
        "/* COS17_R2_AW_HAPTIC_REMOVE_FIX */",
        "aw_haptic.c fix remove teardown ordering for aw8622x and aw8624",
        [
            (
                "\tif (awinic->name == AW8624) {\n"
                '\t\taw_dev_err(&i2c->dev, "%s remove aw8624\\n", __func__);\n'
                "\t\tsysfs_remove_group(&i2c->dev.kobj, &aw8624_vibrator_attribute_group);\n"
                "\n"
                "\t\tdevm_free_irq(&i2c->dev, gpio_to_irq(awinic->aw8624->irq_gpio),\n"
                "\t\t\t      awinic->aw8624);\n"
                "\t\tif (gpio_is_valid(awinic->aw8624->irq_gpio))\n"
                "\t\t\tdevm_gpio_free(&i2c->dev, awinic->aw8624->irq_gpio);\n"
                "\t\tif (gpio_is_valid(awinic->aw8624->reset_gpio))\n"
                "\t\t\tdevm_gpio_free(&i2c->dev, awinic->aw8624->reset_gpio);\n"
                "\t\tif (awinic->aw8624 != NULL) {\n"
                "\t\t\tflush_workqueue(awinic->aw8624->work_queue);\n"
                "\t\t\tdestroy_workqueue(awinic->aw8624->work_queue);\n"
                "\t\t}\n"
                "\t\tdevice_init_wakeup(awinic->aw8624->dev, false);\n"
                "\t\tdevm_kfree(&i2c->dev, awinic->aw8624);\n"
                "\t\tawinic->aw8624 = NULL;\n"
                "\t} else if (awinic->name == AW86223 || awinic->name == AW86224_5) {\n"
                '\t\taw_dev_err(&i2c->dev, "%s remove aw8622x\\n", __func__);\n'
                "\t\tcancel_delayed_work_sync(&awinic->aw8622x->ram_work);\n"
                "\t\tcancel_work_sync(&awinic->aw8622x->haptic_audio.work);\n"
                "\t\thrtimer_cancel(&awinic->aw8622x->haptic_audio.timer);\n"
                "\t\tif (awinic->aw8622x->isUsedIntn)\n"
                "\t\t\tcancel_work_sync(&awinic->aw8622x->rtp_work);\n"
                "\t\tcancel_work_sync(&awinic->aw8622x->long_vibrate_work);\n"
                "\n"
                "\t\thrtimer_cancel(&awinic->aw8622x->timer);\n"
                "\t\tmutex_destroy(&awinic->aw8622x->lock);\n"
                "\t\tmutex_destroy(&awinic->aw8622x->rtp_lock);\n"
                "\t\tmutex_destroy(&awinic->aw8622x->haptic_audio.lock);\n"
                "\t\tsysfs_remove_group(&awinic->aw8622x->i2c->dev.kobj,\n"
                "\t\t\t&aw8622x_vibrator_attribute_group);\n"
                "\t\tdevm_free_irq(&i2c->dev, gpio_to_irq(awinic->aw8622x->irq_gpio),\n"
                "\t\t\t      awinic->aw8622x);\n"
                "#ifdef TIMED_OUTPUT\n"
                "\t\ttimed_output_dev_unregister(&awinic->aw8622x->vib_dev);\n"
                "#endif\n"
                "\t\tdevm_kfree(&i2c->dev, awinic->aw8622x);\n"
                "\t\tawinic->aw8622x = NULL;\n",
                "\tif (awinic->name == AW8624 && awinic->aw8624) { /* COS17_R2_AW_HAPTIC_REMOVE_FIX */\n"
                '\t\taw_dev_err(&i2c->dev, "%s remove aw8624\\n", __func__);\n'
                "\t\tsysfs_remove_group(&i2c->dev.kobj, &aw8624_vibrator_attribute_group);\n"
                "\n"
                "\t\tdevm_free_irq(&i2c->dev, gpio_to_irq(awinic->aw8624->irq_gpio),\n"
                "\t\t\t      awinic->aw8624);\n"
                "\t\thrtimer_cancel(&awinic->aw8624->haptic_audio.timer);\n"
                "\t\thrtimer_cancel(&awinic->aw8624->timer);\n"
                "\t\tcancel_delayed_work_sync(&awinic->aw8624->ram_work);\n"
                "\t\tcancel_work_sync(&awinic->aw8624->haptic_audio.work);\n"
                "\t\tcancel_work_sync(&awinic->aw8624->rtp_work);\n"
                "\t\tcancel_work_sync(&awinic->aw8624->vibrator_work);\n"
                "\t\tcancel_work_sync(&awinic->aw8624->set_gain_work);\n"
                "\t\tif (awinic->aw8624->work_queue) {\n"
                "\t\t\tflush_workqueue(awinic->aw8624->work_queue);\n"
                "\t\t\tdestroy_workqueue(awinic->aw8624->work_queue);\n"
                "\t\t}\n"
                "\t\tif (gpio_is_valid(awinic->aw8624->irq_gpio))\n"
                "\t\t\tdevm_gpio_free(&i2c->dev, awinic->aw8624->irq_gpio);\n"
                "\t\tif (gpio_is_valid(awinic->aw8624->reset_gpio))\n"
                "\t\t\tdevm_gpio_free(&i2c->dev, awinic->aw8624->reset_gpio);\n"
                "\t\tdevice_init_wakeup(awinic->aw8624->dev, false);\n"
                "\t\tmutex_destroy(&awinic->aw8624->lock);\n"
                "\t\tmutex_destroy(&awinic->aw8624->rtp_lock);\n"
                "\t\tmutex_destroy(&awinic->aw8624->haptic_audio.lock);\n"
                "\t\tdevm_kfree(&i2c->dev, awinic->aw8624);\n"
                "\t\tawinic->aw8624 = NULL;\n"
                "\t} else if ((awinic->name == AW86223 || awinic->name == AW86224_5) && awinic->aw8622x) {\n"
                '\t\taw_dev_err(&i2c->dev, "%s remove aw8622x\\n", __func__);\n'
                "\t\tsysfs_remove_group(&awinic->aw8622x->i2c->dev.kobj,\n"
                "\t\t\t&aw8622x_vibrator_attribute_group);\n"
                "#ifdef TIMED_OUTPUT\n"
                "\t\ttimed_output_dev_unregister(&awinic->aw8622x->vib_dev);\n"
                "#endif\n"
                "\t\tdevm_free_irq(&i2c->dev, gpio_to_irq(awinic->aw8622x->irq_gpio),\n"
                "\t\t\t      awinic->aw8622x);\n"
                "\t\thrtimer_cancel(&awinic->aw8622x->haptic_audio.timer);\n"
                "\t\thrtimer_cancel(&awinic->aw8622x->timer);\n"
                "\t\tcancel_delayed_work_sync(&awinic->aw8622x->ram_work);\n"
                "\t\tcancel_work_sync(&awinic->aw8622x->haptic_audio.work);\n"
                "\t\tif (awinic->aw8622x->isUsedIntn)\n"
                "\t\t\tcancel_work_sync(&awinic->aw8622x->rtp_work);\n"
                "\t\tcancel_work_sync(&awinic->aw8622x->long_vibrate_work);\n"
                "\t\tcancel_work_sync(&awinic->aw8622x->set_gain_work);\n"
                "\t\tif (awinic->aw8622x->work_queue) {\n"
                "\t\t\tflush_workqueue(awinic->aw8622x->work_queue);\n"
                "\t\t\tdestroy_workqueue(awinic->aw8622x->work_queue);\n"
                "\t\t}\n"
                "\t\tvfree(awinic->aw8622x->rtp_container);\n"
                "\t\tawinic->aw8622x->rtp_container = NULL;\n"
                "\t\tmutex_destroy(&awinic->aw8622x->lock);\n"
                "\t\tmutex_destroy(&awinic->aw8622x->rtp_lock);\n"
                "\t\tmutex_destroy(&awinic->aw8622x->haptic_audio.lock);\n"
                "\t\tdevm_kfree(&i2c->dev, awinic->aw8622x);\n"
                "\t\tawinic->aw8622x = NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 5. BATTERY CHARGER & NFC (drivers/power/supply/ & drivers/nfc/qti/)
    # =========================================================================

    # [W2-24] qti_battery_charger.c: unregister shutdown_notifier, cancel works, fix typec_class unwind
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/power/supply/qti_battery_charger.c",
        "/* COS17_R2_QTI_BATT_TEARDOWN_FIX */",
        "qti_battery_charger.c unregister shutdown_notifier, cancel pending works, and fix typec_class error unwind",
        [
            (
                "\tif (bcdev->connector_type == USB_CONNECTOR_TYPE_MICRO_USB) {\n"
                "\t\tbcdev->typec_class = qti_typec_class_init(bcdev->dev);\n"
                "\t\tif (IS_ERR_OR_NULL(bcdev->typec_class)) {\n"
                '\t\t\tdev_err(dev, "Failed to init typec class err=%d\\n",\n'
                "\t\t\t\tPTR_ERR(bcdev->typec_class));\n"
                "\t\t\treturn PTR_ERR(bcdev->typec_class);\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (bcdev->connector_type == USB_CONNECTOR_TYPE_MICRO_USB) { /* COS17_R2_QTI_BATT_TEARDOWN_FIX */\n"
                "\t\tbcdev->typec_class = qti_typec_class_init(bcdev->dev);\n"
                "\t\tif (IS_ERR_OR_NULL(bcdev->typec_class)) {\n"
                "\t\t\trc = bcdev->typec_class ? PTR_ERR(bcdev->typec_class) : -ENOMEM;\n"
                '\t\t\tdev_err(dev, "Failed to init typec class err=%d\\n", rc);\n'
                "\t\t\tclass_unregister(&bcdev->battery_class);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tpmic_glink_unregister_client(bcdev->client);\n"
                "\tunregister_reboot_notifier(&bcdev->reboot_notifier);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static int battery_chg_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct battery_chg_dev *bcdev = platform_get_drvdata(pdev);\n"
                "\tint rc;\n"
                "\n"
                "\tdevice_init_wakeup(bcdev->dev, false);\n"
                "\tdebugfs_remove_recursive(bcdev->debugfs_dir);\n"
                "\tclass_unregister(&bcdev->battery_class);\n"
                "\tmi_disp_unregister_client(&bcdev->fb_notifier);\n"
                "#ifdef CONFIG_QTI_BATTERY_TAOYAO_STOCK\n"
                "\tcancel_work_sync(&bcdev->fb_notifier_work);\n"
                "#endif\n"
                "\tunregister_reboot_notifier(&bcdev->reboot_notifier);\n"
                "\tqti_typec_class_deinit(bcdev->typec_class);\n"
                "\trc = pmic_glink_unregister_client(bcdev->client);\n"
                "\tif (rc < 0) {\n"
                '\t\tpr_err("Error unregistering from pmic_glink, rc=%d\\n", rc);\n'
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
                "\tpmic_glink_unregister_client(bcdev->client);\n"
                "\tunregister_reboot_notifier(&bcdev->shutdown_notifier);\n"
                "\tunregister_reboot_notifier(&bcdev->reboot_notifier);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static int battery_chg_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct battery_chg_dev *bcdev = platform_get_drvdata(pdev);\n"
                "\tint rc;\n"
                "\n"
                "\tdevice_init_wakeup(bcdev->dev, false);\n"
                "\tdebugfs_remove_recursive(bcdev->debugfs_dir);\n"
                "\tclass_unregister(&bcdev->battery_class);\n"
                "\tmi_disp_unregister_client(&bcdev->fb_notifier);\n"
                "#ifdef CONFIG_QTI_BATTERY_TAOYAO_STOCK\n"
                "\tcancel_work_sync(&bcdev->fb_notifier_work);\n"
                "#endif\n"
                "\tunregister_reboot_notifier(&bcdev->shutdown_notifier);\n"
                "\tunregister_reboot_notifier(&bcdev->reboot_notifier);\n"
                "\tqti_typec_class_deinit(bcdev->typec_class);\n"
                "\trc = pmic_glink_unregister_client(bcdev->client);\n"
                "\tcancel_delayed_work_sync(&bcdev->charger_debug_info_print_work);\n"
                "\tcancel_work_sync(&bcdev->usb_type_work);\n"
                "\tcancel_delayed_work_sync(&bcdev->xm_prop_change_work);\n"
                "\tcancel_work_sync(&bcdev->subsys_up_work);\n"
                "\tif (rc < 0) {\n"
                '\t\tpr_err("Error unregistering from pmic_glink, rc=%d\\n", rc);\n'
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # [W2-25] nfc_i2c_drv.c: store nfc_dev->gpio.* immediately as each GPIO is configured
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/nfc/qti/nfc_i2c_drv.c",
        "/* COS17_R2_NFC_GPIO_UNWIND_FIX */",
        "nfc_i2c_drv.c assign nfc_dev->gpio fields as configured so probe error frees correct GPIOs",
        [
            (
                "\tret = configure_gpio(nfc_gpio.ven, GPIO_OUTPUT);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("%s: unable to request nfc reset gpio [%d]\\n",\n'
                "\t\t       __func__, nfc_gpio.ven);\n"
                "\t\tgoto err_free_nfc_dev;\n"
                "\t}\n"
                "\tret = configure_gpio(nfc_gpio.irq, GPIO_IRQ);\n"
                "\tif (ret <= 0) {\n"
                '\t\tpr_err("%s: unable to request nfc irq gpio [%d]\\n",\n'
                "\t\t       __func__, nfc_gpio.irq);\n"
                "\t\tgoto err_free_ven;\n"
                "\t}\n"
                "\tclient->irq = ret;\n"
                "\tret = configure_gpio(nfc_gpio.dwl_req, GPIO_OUTPUT);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("%s: unable to request nfc firm downl gpio [%d]\\n",\n'
                "\t\t       __func__, nfc_gpio.dwl_req);\n"
                "\t\tgoto err_free_irq;\n"
                "\t}\n"
                "\n"
                "\tret = configure_gpio(nfc_gpio.clkreq, GPIO_INPUT);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("%s: unable to request nfc clkreq gpio [%d]\\n",\n'
                "\t\t       __func__, nfc_gpio.clkreq);\n"
                "\t\tgoto err_free_dwl_req;\n"
                "\t}\n"
                "\n"
                "\tnfc_dev->gpio.ven = nfc_gpio.ven;\n"
                "\tnfc_dev->gpio.irq = nfc_gpio.irq;\n"
                "\tnfc_dev->gpio.dwl_req = nfc_gpio.dwl_req;\n"
                "\tnfc_dev->gpio.clkreq = nfc_gpio.clkreq;\n",
                "\tret = configure_gpio(nfc_gpio.ven, GPIO_OUTPUT); /* COS17_R2_NFC_GPIO_UNWIND_FIX */\n"
                "\tif (ret) {\n"
                '\t\tpr_err("%s: unable to request nfc reset gpio [%d]\\n",\n'
                "\t\t       __func__, nfc_gpio.ven);\n"
                "\t\tgoto err_free_nfc_dev;\n"
                "\t}\n"
                "\tnfc_dev->gpio.ven = nfc_gpio.ven;\n"
                "\tret = configure_gpio(nfc_gpio.irq, GPIO_IRQ);\n"
                "\tif (ret <= 0) {\n"
                '\t\tpr_err("%s: unable to request nfc irq gpio [%d]\\n",\n'
                "\t\t       __func__, nfc_gpio.irq);\n"
                "\t\tgoto err_free_ven;\n"
                "\t}\n"
                "\tnfc_dev->gpio.irq = nfc_gpio.irq;\n"
                "\tclient->irq = ret;\n"
                "\tret = configure_gpio(nfc_gpio.dwl_req, GPIO_OUTPUT);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("%s: unable to request nfc firm downl gpio [%d]\\n",\n'
                "\t\t       __func__, nfc_gpio.dwl_req);\n"
                "\t\tgoto err_free_irq;\n"
                "\t}\n"
                "\tnfc_dev->gpio.dwl_req = nfc_gpio.dwl_req;\n"
                "\n"
                "\tret = configure_gpio(nfc_gpio.clkreq, GPIO_INPUT);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("%s: unable to request nfc clkreq gpio [%d]\\n",\n'
                "\t\t       __func__, nfc_gpio.clkreq);\n"
                "\t\tgoto err_free_dwl_req;\n"
                "\t}\n"
                "\tnfc_dev->gpio.clkreq = nfc_gpio.clkreq;\n",
            ),
        ],
    )

    # [W2-26] nfc_common.c: destroy chardev BEFORE freeing nfc_dev->kbuf
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/nfc/qti/nfc_common.c",
        "/* COS17_R2_NFC_KBUF_UAF_FIX */",
        "nfc_common.c unregister chardev before freeing nfc_dev->kbuf",
        [
            (
                "\tkfree(nfc_dev->kbuf);\n"
                "\tdevice_destroy(nfc_dev->nfc_class, nfc_dev->devno);\n"
                "\tcdev_del(&nfc_dev->c_dev);\n"
                "\tclass_destroy(nfc_dev->nfc_class);\n"
                "\tunregister_chrdev_region(nfc_dev->devno, count);\n",
                "\tdevice_destroy(nfc_dev->nfc_class, nfc_dev->devno); /* COS17_R2_NFC_KBUF_UAF_FIX */\n"
                "\tcdev_del(&nfc_dev->c_dev);\n"
                "\tclass_destroy(nfc_dev->nfc_class);\n"
                "\tunregister_chrdev_region(nfc_dev->devno, count);\n"
                "\tkfree(nfc_dev->kbuf);\n"
                "\tnfc_dev->kbuf = NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 6. DISPLAY (techpack/display/msm/)
    # =========================================================================

    # [W2-27] mi_sde_connector.c: remove unconditional double mutex_unlock(&panel_lock)
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/mi_disp/mi_sde_connector.c",
        "/* COS17_R2_MI_SDE_DOUBLE_UNLOCK_FIX */",
        "mi_sde_connector.c remove duplicate mutex_unlock(&dsi_display->panel->panel_lock)",
        [
            (
                "\tmutex_unlock(&dsi_display->panel->panel_lock);\n"
                "\n"
                "\tmutex_unlock(&dsi_display->panel->panel_lock);\n"
                "\n"
                "\treturn rc;\n",
                "\tmutex_unlock(&dsi_display->panel->panel_lock); /* COS17_R2_MI_SDE_DOUBLE_UNLOCK_FIX */\n"
                "\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # [W2-28] mi_dsi_display.c: pass sizeof(buf) instead of MAX_CMDLINE_PARAM_LEN (512) for 32B arrays
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/mi_disp/mi_dsi_display.c",
        "/* COS17_R2_MI_DSI_PARAM_SIZE_FIX */",
        "mi_dsi_display.c fix 480B .bss overflow in oled_wp/sec_oled_wp/cell_id module_param_string",
        [
            (
                "module_param_string(oled_wp, oled_wp_info_str, MAX_CMDLINE_PARAM_LEN,\n"
                "\t\t\t\t\t\t\t\t0600);\n"
                'MODULE_PARM_DESC(oled_wp, "msm_drm.oled_wp=<wp info> while <wp info> is \'white point info\' ");\n'
                "\n"
                "module_param_string(sec_oled_wp, sec_oled_wp_info_str, MAX_CMDLINE_PARAM_LEN,\n"
                "\t\t\t\t\t\t\t\t0600);\n"
                'MODULE_PARM_DESC(sec_oled_wp, "msm_drm.sec_oled_wp=<wp info> while <wp info> is \'white point info\' ");\n'
                "\n"
                "module_param_string(cell_id, cell_id_info_str, MAX_CMDLINE_PARAM_LEN,\n"
                "\t\t\t\t\t\t\t\t0600);\n",
                "/* COS17_R2_MI_DSI_PARAM_SIZE_FIX */\n"
                "module_param_string(oled_wp, oled_wp_info_str, sizeof(oled_wp_info_str),\n"
                "\t\t\t\t\t\t\t\t0600);\n"
                'MODULE_PARM_DESC(oled_wp, "msm_drm.oled_wp=<wp info> while <wp info> is \'white point info\' ");\n'
                "\n"
                "module_param_string(sec_oled_wp, sec_oled_wp_info_str, sizeof(sec_oled_wp_info_str),\n"
                "\t\t\t\t\t\t\t\t0600);\n"
                'MODULE_PARM_DESC(sec_oled_wp, "msm_drm.sec_oled_wp=<wp info> while <wp info> is \'white point info\' ");\n'
                "\n"
                "module_param_string(cell_id, cell_id_info_str, sizeof(cell_id_info_str),\n"
                "\t\t\t\t\t\t\t\t0600);\n",
            ),
        ],
    )

    # [W2-29] mi_hwconf_manager.c:
    # - Detach item->next = NULL before hw_item_free(item) in hw_item_remove (sibling UAF).
    # - Bound hw_info_store memcpy to min(count, sizeof(crypto_key)).
    # - Protect hw_monitor tree and print_buf with dedicated hw_mon_tree_lock.
    # - Fix hwconf_init error / hwconf_exit teardown ordering & kobject_put + NULL globals.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/mi_disp/mi_hwconf_manager.c",
        "/* COS17_R2_MI_HWCONF_FIX */",
        "mi_hwconf_manager.c fix sibling-list UAF, crypto_key OOB read, tree/print_buf race, and exit UAF",
        [
            (
                "\tif (item) {\n"
                "\t\tif (in_list) {\n"
                "\t\t\tparent->next = item->next;\n"
                "\t\t} else {\n"
                "\t\t\tparent->child = item->next;\n"
                "\t\t}\n"
                "\n"
                "\t\thw_item_free(item);\n"
                "\t}\n",
                "\tif (item) { /* COS17_R2_MI_HWCONF_FIX */\n"
                "\t\tif (in_list) {\n"
                "\t\t\tparent->next = item->next;\n"
                "\t\t} else {\n"
                "\t\t\tparent->child = item->next;\n"
                "\t\t}\n"
                "\t\titem->next = NULL;\n"
                "\t\thw_item_free(item);\n"
                "\t}\n",
            ),
            (
                "static RAW_NOTIFIER_HEAD(hw_mon_notifier_list);\n"
                "static DEFINE_MUTEX(hw_mon_notifier_lock);\n",
                "static RAW_NOTIFIER_HEAD(hw_mon_notifier_list);\n"
                "static DEFINE_MUTEX(hw_mon_notifier_lock);\n"
                "static DEFINE_MUTEX(hw_mon_tree_lock);\n",
            ),
            (
                "int update_hw_monitor_info(char *component_name, char *mon_key, char *mon_value)\n"
                "{\n"
                "\thw_item *component;\n"
                "\thw_item *child;\n"
                "\n"
                "\tif (!info_manager || !info_manager->hw_monitor) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcomponent = hw_item_get_child(info_manager->hw_monitor,\n"
                "\t\t\t\t\tcomponent_name);\n"
                "\tif (!component) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tchild = hw_item_get_child(component, mon_key);\n"
                "\tif (!child) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\thw_item_update_child(child, mon_key, mon_value);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "EXPORT_SYMBOL(update_hw_monitor_info);\n"
                "\n"
                "int add_hw_monitor_info(char *component_name, char *mon_key, char *mon_value)\n"
                "{\n"
                "\thw_item *component;\n"
                "\n"
                "\tif (!info_manager || !info_manager->hw_monitor) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcomponent = hw_item_get_child(info_manager->hw_monitor,\n"
                "\t\t\t\t\tcomponent_name);\n"
                "\tif (!component) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hw_item_get_child(component, mon_key)) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\thw_item_add_child(component, mon_key, mon_value);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "EXPORT_SYMBOL(add_hw_monitor_info);\n"
                "\n"
                "int register_hw_monitor_info(char *component_name)\n"
                "{\n"
                "\thw_item *component;\n"
                "\n"
                "\tif (!info_manager || !info_manager->hw_monitor) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcomponent = hw_item_get_child(info_manager->hw_monitor,\n"
                "\t\t\t\t\tcomponent_name);\n"
                "\tif (component) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\thw_item_add_child(info_manager->hw_monitor,\n"
                "\t\t\t      component_name, NULL);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "EXPORT_SYMBOL(register_hw_monitor_info);\n"
                "\n"
                "int unregister_hw_monitor_info(char *component_name)\n"
                "{\n"
                "\thw_item *component;\n"
                "\n"
                "\tif (!info_manager || !info_manager->hw_monitor) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcomponent = hw_item_get_child(info_manager->hw_monitor,\n"
                "\t\t\t\t\tcomponent_name);\n"
                "\tif (!component)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\thw_item_remove(info_manager->hw_monitor, component_name);\n"
                "\treturn 0;\n"
                "}\n"
                "EXPORT_SYMBOL(unregister_hw_monitor_info);\n"
                "\n"
                "static ssize_t hw_info_store(struct kobject *kobj,\n"
                "\t\t\t     struct kobj_attribute *attr, const char *buf,\n"
                "\t\t\t     size_t count)\n"
                "{\n"
                "\tmemcpy(crypto_key, buf, sizeof(crypto_key));\n"
                "\n"
                "\treturn count;\n"
                "}\n",
                "int update_hw_monitor_info(char *component_name, char *mon_key, char *mon_value)\n"
                "{\n"
                "\thw_item *component;\n"
                "\thw_item *child;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tmutex_lock(&hw_mon_tree_lock);\n"
                "\tif (!info_manager || !info_manager->hw_monitor) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tcomponent = hw_item_get_child(info_manager->hw_monitor,\n"
                "\t\t\t\t\tcomponent_name);\n"
                "\tif (!component) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tchild = hw_item_get_child(component, mon_key);\n"
                "\tif (!child) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\thw_item_update_child(child, mon_key, mon_value);\n"
                "out:\n"
                "\tmutex_unlock(&hw_mon_tree_lock);\n"
                "\treturn rc;\n"
                "}\n"
                "EXPORT_SYMBOL(update_hw_monitor_info);\n"
                "\n"
                "int add_hw_monitor_info(char *component_name, char *mon_key, char *mon_value)\n"
                "{\n"
                "\thw_item *component;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tmutex_lock(&hw_mon_tree_lock);\n"
                "\tif (!info_manager || !info_manager->hw_monitor) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tcomponent = hw_item_get_child(info_manager->hw_monitor,\n"
                "\t\t\t\t\tcomponent_name);\n"
                "\tif (!component) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (hw_item_get_child(component, mon_key)) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\thw_item_add_child(component, mon_key, mon_value);\n"
                "out:\n"
                "\tmutex_unlock(&hw_mon_tree_lock);\n"
                "\treturn rc;\n"
                "}\n"
                "EXPORT_SYMBOL(add_hw_monitor_info);\n"
                "\n"
                "int register_hw_monitor_info(char *component_name)\n"
                "{\n"
                "\thw_item *component;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tmutex_lock(&hw_mon_tree_lock);\n"
                "\tif (!info_manager || !info_manager->hw_monitor) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tcomponent = hw_item_get_child(info_manager->hw_monitor,\n"
                "\t\t\t\t\tcomponent_name);\n"
                "\tif (component) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\thw_item_add_child(info_manager->hw_monitor,\n"
                "\t\t\t      component_name, NULL);\n"
                "out:\n"
                "\tmutex_unlock(&hw_mon_tree_lock);\n"
                "\treturn rc;\n"
                "}\n"
                "EXPORT_SYMBOL(register_hw_monitor_info);\n"
                "\n"
                "int unregister_hw_monitor_info(char *component_name)\n"
                "{\n"
                "\thw_item *component;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tmutex_lock(&hw_mon_tree_lock);\n"
                "\tif (!info_manager || !info_manager->hw_monitor) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tcomponent = hw_item_get_child(info_manager->hw_monitor,\n"
                "\t\t\t\t\tcomponent_name);\n"
                "\tif (!component) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\thw_item_remove(info_manager->hw_monitor, component_name);\n"
                "out:\n"
                "\tmutex_unlock(&hw_mon_tree_lock);\n"
                "\treturn rc;\n"
                "}\n"
                "EXPORT_SYMBOL(unregister_hw_monitor_info);\n"
                "\n"
                "static ssize_t hw_info_store(struct kobject *kobj,\n"
                "\t\t\t     struct kobj_attribute *attr, const char *buf,\n"
                "\t\t\t     size_t count)\n"
                "{\n"
                "\tsize_t copy_len = min(count, sizeof(crypto_key));\n"
                "\n"
                "\tmemset(crypto_key, 0, sizeof(crypto_key));\n"
                "\tmemcpy(crypto_key, buf, copy_len);\n"
                "\n"
                "\treturn count;\n"
                "}\n",
            ),
            (
                "\tmutex_lock(&hw_mon_notifier_lock);\n"
                "\traw_notifier_call_chain(&hw_mon_notifier_list,\n"
                "\t\t\t\t\t0, NULL);\n"
                "\tmutex_unlock(&hw_mon_notifier_lock);\n"
                "\n"
                '\treturn snprintf(buf, PAGE_SIZE, "%s\\n", hw_item_dump());\n',
                "\t{\n"
                "\t\tssize_t len = 0;\n"
                "\n"
                "\t\tmutex_lock(&hw_mon_notifier_lock);\n"
                "\t\traw_notifier_call_chain(&hw_mon_notifier_list,\n"
                "\t\t\t\t\t\t0, NULL);\n"
                "\t\tmutex_unlock(&hw_mon_notifier_lock);\n"
                "\n"
                "\t\tmutex_lock(&hw_mon_tree_lock);\n"
                "\t\tif (info_manager && info_manager->hw_monitor && print_buf)\n"
                '\t\t\tlen = scnprintf(buf, PAGE_SIZE, "%s\\n", hw_item_dump());\n'
                "\t\tmutex_unlock(&hw_mon_tree_lock);\n"
                "\t\treturn len;\n"
                "\t}\n",
            ),
            (
                "sys_fail:\n"
                "\tkobject_del(info_manager->hwconf_kobj);\n"
                "fail:\n"
                "\thw_item_free(info_manager->hw_monitor);\n"
                "hw_monitor_fail:\n"
                "\tkfree(print_buf);\n"
                "print_buf_fail:\n"
                "\tkfree(info_manager);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void hwconf_exit(void)\n"
                "{\n"
                "\tif (info_manager) {\n"
                "\t\thw_item_free(info_manager->hw_monitor);\n"
                "\n"
                "\t\tif (info_manager->hwconf_kobj) {\n"
                "\t\t\tsysfs_remove_group(info_manager->hwconf_kobj, &attr_group);\n"
                "\t\t\tkobject_del(info_manager->hwconf_kobj);\n"
                "\t\t}\n"
                "\t\tdebugfs_remove(info_manager->hwconf_check);\n"
                "\t\tkfree(print_buf);\n"
                "\t\tkfree(info_manager);\n"
                "\t}\n"
                "}\n",
                "sys_fail:\n"
                "\tkobject_put(info_manager->hwconf_kobj);\n"
                "fail:\n"
                "\thw_item_free(info_manager->hw_monitor);\n"
                "hw_monitor_fail:\n"
                "\tkfree(print_buf);\n"
                "\tprint_buf = NULL;\n"
                "print_buf_fail:\n"
                "\tkfree(info_manager);\n"
                "\tinfo_manager = NULL;\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void hwconf_exit(void)\n"
                "{\n"
                "\tif (info_manager) {\n"
                "\t\tif (info_manager->hwconf_kobj) {\n"
                "\t\t\tsysfs_remove_group(info_manager->hwconf_kobj, &attr_group);\n"
                "\t\t\tkobject_put(info_manager->hwconf_kobj);\n"
                "\t\t}\n"
                "\t\tdebugfs_remove(info_manager->hwconf_check);\n"
                "\t\tmutex_lock(&hw_mon_tree_lock);\n"
                "\t\thw_item_free(info_manager->hw_monitor);\n"
                "\t\tkfree(print_buf);\n"
                "\t\tprint_buf = NULL;\n"
                "\t\tkfree(info_manager);\n"
                "\t\tinfo_manager = NULL;\n"
                "\t\tmutex_unlock(&hw_mon_tree_lock);\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # [W2-30] mi_disp_log.c:
    # - Check !g_disp_log after mi_disp_log_init() in mi_disp_log_kenrel_printk.
    # - Snapshot ring buffer under log_buf->lock (spinlock_t) into a local
    #   kmalloc buffer in mi_disp_log_read() before copy_to_user (no sleep-in-atomic,
    #   no wrap/offset underflow race).
    # - Bound user_buf_show & kernel_buf_show under log_buf->lock with scnprintf("%.*s\n").
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/mi_disp/mi_disp_log.c",
        "/* COS17_R2_MI_DISP_LOG_FIX */",
        "mi_disp_log.c fix NULL deref, ring-buffer OOB read, and lockless copy_to_user race",
        [
            (
                "\tif (!g_disp_log)\n"
                "\t\tmi_disp_log_init();\n"
                "\tlog_buf = &g_disp_log->log[LOG_TYPE_KERNEL];\n",
                "\tif (!g_disp_log)\n"
                "\t\tmi_disp_log_init();\n"
                "\tif (!g_disp_log) /* COS17_R2_MI_DISP_LOG_FIX */\n"
                "\t\treturn 0;\n"
                "\tlog_buf = &g_disp_log->log[LOG_TYPE_KERNEL];\n",
            ),
            (
                "\tstruct log_buf *log_buf = &disp_log->log[LOG_TYPE_USER];\n"
                "\tsize_t max_len = log_buf->pos.wrap ? log_buf->size : log_buf->pos.offset;\n"
                "\tsize_t read_len = 0;\n"
                "\tssize_t ret;\n"
                "\n"
                "\tret = mutex_lock_interruptible(&disp_log->lock);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tif (count > max_len)\n"
                "\t\tread_len = max_len;\n"
                "\telse\n"
                "\t\tread_len = count;\n"
                "\n"
                "\tif (log_buf->pos.wrap) { /* COS17_MIDISP_LOG_READ_FIX */\n"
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
                "\t\t}\n"
                "\t} else {\n"
                "\t\tif (copy_to_user(buf, log_buf->buf, read_len)) {\n"
                "\t\t\tret = -EFAULT;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tret = read_len;\n"
                "out:\n"
                "\tmutex_unlock(&disp_log->lock);\n"
                "\treturn ret;\n",
                "\tstruct log_buf *log_buf = &disp_log->log[LOG_TYPE_USER];\n"
                "\tsize_t max_len, read_len = 0, off, tail;\n"
                "\tunsigned long flags;\n"
                "\tchar *tmp;\n"
                "\tssize_t ret;\n"
                "\n"
                "\ttmp = kmalloc(log_buf->size, GFP_KERNEL);\n"
                "\tif (!tmp)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tret = mutex_lock_interruptible(&disp_log->lock);\n"
                "\tif (ret) {\n"
                "\t\tkfree(tmp);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&log_buf->lock, flags);\n"
                "\tmax_len = log_buf->pos.wrap ? log_buf->size : log_buf->pos.offset;\n"
                "\tif (max_len > log_buf->size)\n"
                "\t\tmax_len = log_buf->size;\n"
                "\tread_len = min(count, max_len);\n"
                "\tif (log_buf->pos.wrap) { /* COS17_MIDISP_LOG_READ_FIX */\n"
                "\t\toff = log_buf->pos.offset;\n"
                "\t\tif (off >= log_buf->size) {\n"
                "\t\t\tspin_unlock_irqrestore(&log_buf->lock, flags);\n"
                "\t\t\tret = -EIO;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\ttail = log_buf->size - off;\n"
                "\t\tif (read_len <= tail) {\n"
                "\t\t\tmemcpy(tmp, &log_buf->buf[off], read_len);\n"
                "\t\t} else {\n"
                "\t\t\tmemcpy(tmp, &log_buf->buf[off], tail);\n"
                "\t\t\tmemcpy(tmp + tail, &log_buf->buf[0], read_len - tail);\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tmemcpy(tmp, log_buf->buf, read_len);\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&log_buf->lock, flags);\n"
                "\n"
                "\tif (read_len && copy_to_user(buf, tmp, read_len)) {\n"
                "\t\tret = -EFAULT;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tret = read_len;\n"
                "out:\n"
                "\tmutex_unlock(&disp_log->lock);\n"
                "\tkfree(tmp);\n"
                "\treturn ret;\n",
            ),
            (
                "static ssize_t user_buf_show(struct device *device,\n"
                "\t\t\t   struct device_attribute *attr,\n"
                "\t\t\t   char *buf)\n"
                "{\n"
                "\tstruct disp_log *disp_log = dev_get_drvdata(device);\n"
                "\tssize_t count = 0;\n"
                "\tstruct log_buf *log_buf = NULL;\n"
                "\n"
                "\tlog_buf = &disp_log->log[LOG_TYPE_USER];\n"
                "\t/* sysfs can only support PAGE_SIZE buffer */\n"
                '\tcount = snprintf(buf, PAGE_SIZE,"%s\\n", log_buf->buf);\n'
                "\treturn count;\n"
                "}\n"
                "\n"
                "static ssize_t kernel_buf_show(struct device *device,\n"
                "\t\t\t   struct device_attribute *attr,\n"
                "\t\t\t   char *buf)\n"
                "{\n"
                "\tstruct disp_log *disp_log = dev_get_drvdata(device);\n"
                "\tssize_t count = 0;\n"
                "\tstruct log_buf *log_buf = NULL;\n"
                "\n"
                "\tlog_buf = &disp_log->log[LOG_TYPE_KERNEL];\n"
                "\t/* sysfs can only support PAGE_SIZE buffer */\n"
                '\tcount = snprintf(buf, PAGE_SIZE,"%s\\n", log_buf->buf);\n'
                "\treturn count;\n"
                "}\n",
                "static ssize_t user_buf_show(struct device *device,\n"
                "\t\t\t   struct device_attribute *attr,\n"
                "\t\t\t   char *buf)\n"
                "{\n"
                "\tstruct disp_log *disp_log = dev_get_drvdata(device);\n"
                "\tssize_t count = 0;\n"
                "\tstruct log_buf *log_buf = &disp_log->log[LOG_TYPE_USER];\n"
                "\tunsigned long flags;\n"
                "\tsize_t len;\n"
                "\n"
                "\tspin_lock_irqsave(&log_buf->lock, flags);\n"
                "\tlen = log_buf->pos.wrap ? log_buf->size : log_buf->pos.offset;\n"
                "\tlen = min_t(size_t, len, min_t(size_t, log_buf->size, PAGE_SIZE - 2));\n"
                '\tcount = scnprintf(buf, PAGE_SIZE, "%.*s\\n", (int)len, log_buf->buf);\n'
                "\tspin_unlock_irqrestore(&log_buf->lock, flags);\n"
                "\treturn count;\n"
                "}\n"
                "\n"
                "static ssize_t kernel_buf_show(struct device *device,\n"
                "\t\t\t   struct device_attribute *attr,\n"
                "\t\t\t   char *buf)\n"
                "{\n"
                "\tstruct disp_log *disp_log = dev_get_drvdata(device);\n"
                "\tssize_t count = 0;\n"
                "\tstruct log_buf *log_buf = &disp_log->log[LOG_TYPE_KERNEL];\n"
                "\tunsigned long flags;\n"
                "\tsize_t len;\n"
                "\n"
                "\tspin_lock_irqsave(&log_buf->lock, flags);\n"
                "\tlen = log_buf->pos.wrap ? log_buf->size : log_buf->pos.offset;\n"
                "\tlen = min_t(size_t, len, min_t(size_t, log_buf->size, PAGE_SIZE - 2));\n"
                '\tcount = scnprintf(buf, PAGE_SIZE, "%.*s\\n", (int)len, log_buf->buf);\n'
                "\tspin_unlock_irqrestore(&log_buf->lock, flags);\n"
                "\treturn count;\n"
                "}\n",
            ),
        ],
    )

    # [W2-31] mi_disp_feature.c: check IS_ERR(dt_ptr->thread) BEFORE sched_setscheduler()
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/mi_disp/mi_disp_feature.c",
        "/* COS17_R2_MI_DISP_KTHREAD_ERR_FIX */",
        "mi_disp_feature.c check IS_ERR(thread) before sched_setscheduler",
        [
            (
                "\t\tdt_ptr->thread = kthread_run(kthread_worker_fn,\n"
                '\t\t\t\t&dt_ptr->worker, "disp_feature:%d", disp_id);\n'
                "\n"
                "\t\tret = sched_setscheduler(dt_ptr->thread, SCHED_FIFO, &param);\n"
                "\t\tif (ret)\n"
                '\t\t\tDISP_WARN("display thread priority update failed: %d\\n", ret);\n'
                "\n"
                "\t\tif (IS_ERR(dt_ptr->thread)) {\n"
                '\t\t\tDISP_ERROR("failed to create disp_feature kthread\\n");\n'
                "\t\t\tdt_ptr->thread = NULL;\n"
                "\t\t}\n"
                '\t\tDISP_INFO("create disp_feature:%d kthread success\\n", disp_id);\n'
                "\n"
                "\t\tdt_ptr = &df->d_display[disp_id].fod_thread;\n"
                "\t\tdt_ptr->dd_ptr = &df->d_display[disp_id];\n"
                "\t\tkthread_init_worker(&dt_ptr->worker);\n"
                "\t\tdt_ptr->thread = kthread_run(kthread_worker_fn,\n"
                '\t\t\t\t&dt_ptr->worker, "disp_fod:%d", disp_id);\n'
                "\n"
                "\t\tret = sched_setscheduler(dt_ptr->thread, SCHED_FIFO, &param);\n"
                "\t\tif (ret)\n"
                '\t\t\tDISP_WARN("display thread priority update failed: %d\\n", ret);\n'
                "\n"
                "\t\tif (IS_ERR(dt_ptr->thread)) {\n"
                '\t\t\tDISP_ERROR("failed to create disp_feature kthread\\n");\n'
                "\t\t\tdt_ptr->thread = NULL;\n"
                "\t\t}\n",
                "\t\tdt_ptr->thread = kthread_run(kthread_worker_fn, /* COS17_R2_MI_DISP_KTHREAD_ERR_FIX */\n"
                '\t\t\t\t&dt_ptr->worker, "disp_feature:%d", disp_id);\n'
                "\t\tif (IS_ERR(dt_ptr->thread)) {\n"
                '\t\t\tDISP_ERROR("failed to create disp_feature kthread\\n");\n'
                "\t\t\tdt_ptr->thread = NULL;\n"
                "\t\t} else {\n"
                "\t\t\tret = sched_setscheduler(dt_ptr->thread, SCHED_FIFO, &param);\n"
                "\t\t\tif (ret)\n"
                '\t\t\t\tDISP_WARN("display thread priority update failed: %d\\n", ret);\n'
                "\t\t}\n"
                '\t\tDISP_INFO("create disp_feature:%d kthread success\\n", disp_id);\n'
                "\n"
                "\t\tdt_ptr = &df->d_display[disp_id].fod_thread;\n"
                "\t\tdt_ptr->dd_ptr = &df->d_display[disp_id];\n"
                "\t\tkthread_init_worker(&dt_ptr->worker);\n"
                "\t\tdt_ptr->thread = kthread_run(kthread_worker_fn,\n"
                '\t\t\t\t&dt_ptr->worker, "disp_fod:%d", disp_id);\n'
                "\t\tif (IS_ERR(dt_ptr->thread)) {\n"
                '\t\t\tDISP_ERROR("failed to create disp_fod kthread\\n");\n'
                "\t\t\tdt_ptr->thread = NULL;\n"
                "\t\t} else {\n"
                "\t\t\tret = sched_setscheduler(dt_ptr->thread, SCHED_FIFO, &param);\n"
                "\t\t\tif (ret)\n"
                '\t\t\t\tDISP_WARN("display thread priority update failed: %d\\n", ret);\n'
                "\t\t}\n",
            ),
        ],
    )

    # [W2-32] mi_cooling_device.c: init notifier_head BEFORE thermal_of_cooling_device_register
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/mi_disp/mi_cooling_device.c",
        "/* COS17_R2_MI_COOLING_NOTIFIER_INIT_FIX */",
        "mi_cooling_device.c init blocking notifier head before registering thermal cooling device",
        [
            (
                "\tdisp_cdev->thermal_state = 0;\n"
                "\tdisp_cdev->bd = bd;\n"
                "\tdisp_cdev->cdev = thermal_of_cooling_device_register(dev->of_node,\n"
                "\t\t\t\tbl_node_name, disp_cdev,\n"
                "\t\t\t\t&mi_sde_cdev_ops);\n"
                "\tif (IS_ERR_OR_NULL(disp_cdev->cdev)) {\n"
                '\t\tpr_err("cooling device register failed\\n");\n'
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\tBLOCKING_INIT_NOTIFIER_HEAD(&disp_cdev->notifier_head);\n"
                "\tblocking_notifier_chain_register(&disp_cdev->notifier_head, n);\n",
                "\tdisp_cdev->thermal_state = 0; /* COS17_R2_MI_COOLING_NOTIFIER_INIT_FIX */\n"
                "\tdisp_cdev->bd = bd;\n"
                "\tBLOCKING_INIT_NOTIFIER_HEAD(&disp_cdev->notifier_head);\n"
                "\tblocking_notifier_chain_register(&disp_cdev->notifier_head, n);\n"
                "\tdisp_cdev->cdev = thermal_of_cooling_device_register(dev->of_node,\n"
                "\t\t\t\tbl_node_name, disp_cdev,\n"
                "\t\t\t\t&mi_sde_cdev_ops);\n"
                "\tif (IS_ERR_OR_NULL(disp_cdev->cdev)) {\n"
                "\t\tblocking_notifier_chain_unregister(&disp_cdev->notifier_head, n);\n"
                '\t\tpr_err("cooling device register failed\\n");\n'
                "\t\treturn -ENODEV;\n"
                "\t}\n",
            ),
        ],
    )

    # [W2-33] mi_dsi_panel.c: fix %s format bug, return -EINVAL, and destroy cmd packets on bad tx_state
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/mi_disp/mi_dsi_panel.c",
        "/* COS17_R2_MI_DSI_PANEL_CMD_FIX */",
        "mi_dsi_panel.c fix format specifier, rc=-EINVAL, and cmd packet leak on unrecognized tx_state",
        [
            (
                "\t} else {\n"
                '\t\tDISP_ERROR("%s panel command state unrecognized-%s\\n",\n'
                "\t\t\tpanel->type, cmd_sets.state);\n"
                "\t\tgoto exit_free1;\n"
                "\t}\n",
                "\t} else { /* COS17_R2_MI_DSI_PANEL_CMD_FIX */\n"
                '\t\tDISP_ERROR("%s panel command state unrecognized-%d\\n",\n'
                "\t\t\tpanel->type, ctl->tx_state);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto exit_free2;\n"
                "\t}\n",
            ),
        ],
    )

    # [W2-34] dsi_pwr.c: fix of_node_put leaks and regulator refcount desync on enable failure
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_pwr.c",
        "/* COS17_R2_DSI_PWR_FIX */",
        "dsi_pwr.c fix of_node_put leaks and regulator refcount increment on enable failure",
        [
            (
                "\t\trc = utils->read_string(node, \"qcom,supply-name\", &st);\n"
                "\t\tif (rc) {\n"
                '\t\t\tDSI_ERR("failed to read name, rc = %d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\n"
                "\t\tsnprintf(regs->vregs[i].vreg_name,\n"
                "\t\t\t ARRAY_SIZE(regs->vregs[i].vreg_name),\n"
                '\t\t\t "%s", st);\n'
                "\n"
                "\t\trc = utils->read_u32(node, \"qcom,supply-min-voltage\", &tmp);\n"
                "\t\tif (rc) {\n"
                '\t\t\tDSI_ERR("failed to read min voltage, rc = %d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tregs->vregs[i].min_voltage = tmp;\n"
                "\n"
                "\t\trc = utils->read_u32(node, \"qcom,supply-max-voltage\", &tmp);\n"
                "\t\tif (rc) {\n"
                '\t\t\tDSI_ERR("failed to read max voltage, rc = %d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tregs->vregs[i].max_voltage = tmp;\n"
                "\n"
                "\t\trc = utils->read_u32(node, \"qcom,supply-enable-load\", &tmp);\n"
                "\t\tif (rc) {\n"
                '\t\t\tDSI_ERR("failed to read enable load, rc = %d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tregs->vregs[i].enable_load = tmp;\n"
                "\n"
                "\t\trc = utils->read_u32(node, \"qcom,supply-disable-load\", &tmp);\n"
                "\t\tif (rc) {\n"
                '\t\t\tDSI_ERR("failed to read disable load, rc = %d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}\n",
                "\t\trc = utils->read_string(node, \"qcom,supply-name\", &st); /* COS17_R2_DSI_PWR_FIX */\n"
                "\t\tif (rc) {\n"
                '\t\t\tDSI_ERR("failed to read name, rc = %d\\n", rc);\n'
                "\t\t\tgoto error_put;\n"
                "\t\t}\n"
                "\n"
                "\t\tsnprintf(regs->vregs[i].vreg_name,\n"
                "\t\t\t ARRAY_SIZE(regs->vregs[i].vreg_name),\n"
                '\t\t\t "%s", st);\n'
                "\n"
                "\t\trc = utils->read_u32(node, \"qcom,supply-min-voltage\", &tmp);\n"
                "\t\tif (rc) {\n"
                '\t\t\tDSI_ERR("failed to read min voltage, rc = %d\\n", rc);\n'
                "\t\t\tgoto error_put;\n"
                "\t\t}\n"
                "\t\tregs->vregs[i].min_voltage = tmp;\n"
                "\n"
                "\t\trc = utils->read_u32(node, \"qcom,supply-max-voltage\", &tmp);\n"
                "\t\tif (rc) {\n"
                '\t\t\tDSI_ERR("failed to read max voltage, rc = %d\\n", rc);\n'
                "\t\t\tgoto error_put;\n"
                "\t\t}\n"
                "\t\tregs->vregs[i].max_voltage = tmp;\n"
                "\n"
                "\t\trc = utils->read_u32(node, \"qcom,supply-enable-load\", &tmp);\n"
                "\t\tif (rc) {\n"
                '\t\t\tDSI_ERR("failed to read enable load, rc = %d\\n", rc);\n'
                "\t\t\tgoto error_put;\n"
                "\t\t}\n"
                "\t\tregs->vregs[i].enable_load = tmp;\n"
                "\n"
                "\t\trc = utils->read_u32(node, \"qcom,supply-disable-load\", &tmp);\n"
                "\t\tif (rc) {\n"
                '\t\t\tDSI_ERR("failed to read disable load, rc = %d\\n", rc);\n'
                "\t\t\tgoto error_put;\n"
                "\t\t}\n",
            ),
            (
                "error:\n"
                "\treturn rc;\n"
                "}\n",
                "error_put:\n"
                "\tif (utils->get_next_child == of_get_next_available_child)\n"
                "\t\tof_node_put(node);\n"
                "\treturn rc;\n"
                "}\n",
            ),
            (
                "\tsupply_root_node = utils->get_child_by_name(utils->data, supply_name);\n"
                "\tif (!supply_root_node) {\n"
                "\t\tsupply_root_node = of_parse_phandle(utils->node,\n"
                "\t\t\t\t\tsupply_name, 0);\n"
                "\t\tif (!supply_root_node) {\n"
                '\t\t\tDSI_DEBUG("No supply entry present for %s\\n",\n'
                "\t\t\t\t\tsupply_name);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tput_node = true;\n"
                "\t}\n",
                "\tsupply_root_node = utils->get_child_by_name(utils->data, supply_name);\n"
                "\tif (!supply_root_node) {\n"
                "\t\tsupply_root_node = of_parse_phandle(utils->node,\n"
                "\t\t\t\t\tsupply_name, 0);\n"
                "\t\tif (!supply_root_node) {\n"
                '\t\t\tDSI_DEBUG("No supply entry present for %s\\n",\n'
                "\t\t\t\t\tsupply_name);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tput_node = true;\n"
                "\t} else if (utils->get_child_by_name == of_get_child_by_name) {\n"
                "\t\tput_node = true;\n"
                "\t}\n",
            ),
            (
                "\tif (enable) {\n"
                "\t\tif (regs->refcount == 0) {\n"
                "\t\t\trc = dsi_pwr_enable_vregs(regs, true);\n"
                "\t\t\tif (rc)\n"
                '\t\t\t\tDSI_ERR("failed to enable regulators\\n");\n'
                "\t\t}\n"
                "\t\tregs->refcount++;\n"
                "\t} else {\n",
                "\tif (enable) {\n"
                "\t\tif (regs->refcount == 0) {\n"
                "\t\t\trc = dsi_pwr_enable_vregs(regs, true);\n"
                "\t\t\tif (rc)\n"
                '\t\t\t\tDSI_ERR("failed to enable regulators\\n");\n'
                "\t\t}\n"
                "\t\tif (!rc)\n"
                "\t\t\tregs->refcount++;\n"
                "\t} else {\n",
            ),
        ],
    )

    # [W2-35] sde_crtc.c & sde_connector.c: never call put_unused_fd() after fd_install()
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_crtc.c",
        "/* COS17_R2_SDE_CRTC_FENCE_FD_FIX */",
        "sde_crtc.c remove illegal put_unused_fd() on already-installed fence fd",
        [
            (
                "\t\t\tret = copy_to_user((uint64_t __user *)(uintptr_t)val,\n"
                "\t\t\t\t\t&fence_user_fd, sizeof(uint64_t));\n"
                "\t\t\tif (ret) {\n"
                '\t\t\t\tSDE_ERROR("copy to user failed rc:%d\\n", ret);\n'
                "\t\t\t\tput_unused_fd(fence_user_fd);\n"
                "\t\t\t\tret = -EFAULT;\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n",
                "\t\t\tret = copy_to_user((uint64_t __user *)(uintptr_t)val,\n"
                "\t\t\t\t\t&fence_user_fd, sizeof(uint64_t));\n"
                "\t\t\tif (ret) { /* COS17_R2_SDE_CRTC_FENCE_FD_FIX */\n"
                '\t\t\t\tSDE_ERROR("copy to user failed rc:%d\\n", ret);\n'
                "\t\t\t\tret = -EFAULT;\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_connector.c",
        "/* COS17_R2_SDE_CONN_FENCE_FD_FIX */",
        "sde_connector.c remove illegal put_unused_fd() on already-installed retire fence fd",
        [
            (
                "\t\t\trc = copy_to_user((uint64_t __user *)(uintptr_t)val,\n"
                "\t\t\t\t\t&fence_user_fd, sizeof(uint64_t));\n"
                "\t\t\tif (rc) {\n"
                '\t\t\t\tSDE_ERROR("copy to user failed rc:%d\\n", rc);\n'
                "\t\t\t\t/*\n"
                "\t\t\t\t * fence will be released with timeline\n"
                "\t\t\t\t * update\n"
                "\t\t\t\t */\n"
                "\t\t\t\tput_unused_fd(fence_user_fd);\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t}\n",
                "\t\t\trc = copy_to_user((uint64_t __user *)(uintptr_t)val,\n"
                "\t\t\t\t\t&fence_user_fd, sizeof(uint64_t));\n"
                "\t\t\tif (rc) { /* COS17_R2_SDE_CONN_FENCE_FD_FIX */\n"
                '\t\t\t\tSDE_ERROR("copy to user failed rc:%d\\n", rc);\n'
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t}\n",
            ),
        ],
    )

    # [W2-36 & W2-37] msm_drv.c:
    # - Fix msm_clk_bulk_get devm_kcalloc element size.
    # - Stop pp_event_thread in msm_drm_uninit before kfree(priv).
    # - Check IS_ERR() before sched_setscheduler() at all 3 kthread_run sites and unwind on pp_event_thread fail.
    # - Fix rmfb2 ABA race (put after fbs_lock), pm_runtime_put_noidle on get_sync error, and connectors of_node leak.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_drv.c",
        "/* COS17_R2_MSM_DRV_FIX */",
        "msm_drv.c fix kthread ERR_PTR/UAF, rmfb2 ABA, pm_runtime leak, connectors of_node leak, and clk_bulk_get alloc",
        [
            (
                "\tlocal = devm_kcalloc(dev, sizeof(struct clk_bulk_data *),\n"
                "\t\tcount, GFP_KERNEL);\n",
                "\tlocal = devm_kcalloc(dev, count, sizeof(*local), /* COS17_R2_MSM_DRV_FIX */\n"
                "\t\tGFP_KERNEL);\n",
            ),
            (
                "\t\tif (priv->event_thread[i].thread) {\n"
                "\t\t\tkthread_flush_worker(&priv->event_thread[i].worker);\n"
                "\t\t\tkthread_stop(priv->event_thread[i].thread);\n"
                "\t\t\tpriv->event_thread[i].thread = NULL;\n"
                "\t\t}\n"
                "\t}\n",
                "\t\tif (priv->event_thread[i].thread) {\n"
                "\t\t\tkthread_flush_worker(&priv->event_thread[i].worker);\n"
                "\t\t\tkthread_stop(priv->event_thread[i].thread);\n"
                "\t\t\tpriv->event_thread[i].thread = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (priv->pp_event_thread) {\n"
                "\t\tkthread_flush_worker(&priv->pp_event_worker);\n"
                "\t\tkthread_stop(priv->pp_event_thread);\n"
                "\t\tpriv->pp_event_thread = NULL;\n"
                "\t}\n",
            ),
            (
                "\t\tpriv->disp_thread[i].thread =\n"
                "\t\t\tkthread_run(kthread_worker_fn,\n"
                "\t\t\t\t&priv->disp_thread[i].worker,\n"
                '\t\t\t\t"crtc_commit:%d", priv->disp_thread[i].crtc_id);\n'
                "\t\tret = sched_setscheduler(priv->disp_thread[i].thread,\n"
                "\t\t\t\t\t\t\tSCHED_FIFO, &param);\n"
                "\t\tif (ret)\n"
                '\t\t\tpr_warn("display thread priority update failed: %d\\n",\n'
                "\t\t\t\t\t\t\t\t\tret);\n"
                "\n"
                "\t\tif (IS_ERR(priv->disp_thread[i].thread)) {\n"
                '\t\t\tdev_err(dev, "failed to create crtc_commit kthread\\n");\n'
                "\t\t\tpriv->disp_thread[i].thread = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* initialize event thread */\n"
                "\t\tpriv->event_thread[i].crtc_id = priv->crtcs[i]->base.id;\n"
                "\t\tkthread_init_worker(&priv->event_thread[i].worker);\n"
                "\t\tpriv->event_thread[i].dev = ddev;\n"
                "\t\tpriv->event_thread[i].thread =\n"
                "\t\t\tkthread_run(kthread_worker_fn,\n"
                "\t\t\t\t&priv->event_thread[i].worker,\n"
                '\t\t\t\t"crtc_event:%d", priv->event_thread[i].crtc_id);\n'
                "\t\t/**\n"
                "\t\t * event thread should also run at same priority as disp_thread\n"
                "\t\t * because it is handling frame_done events. A lower priority\n"
                "\t\t * event thread and higher priority disp_thread can causes\n"
                "\t\t * frame_pending counters beyond 2. This can lead to commit\n"
                "\t\t * failure at crtc commit level.\n"
                "\t\t */\n"
                "\t\tret = sched_setscheduler(priv->event_thread[i].thread,\n"
                "\t\t\t\t\t\t\tSCHED_FIFO, &param);\n"
                "\t\tif (ret)\n"
                '\t\t\tpr_warn("display event thread priority update failed: %d\\n",\n'
                "\t\t\t\t\t\t\t\t\tret);\n"
                "\n"
                "\t\tif (IS_ERR(priv->event_thread[i].thread)) {\n"
                '\t\t\tdev_err(dev, "failed to create crtc_event kthread\\n");\n'
                "\t\t\tpriv->event_thread[i].thread = NULL;\n"
                "\t\t}\n",
                "\t\tpriv->disp_thread[i].thread =\n"
                "\t\t\tkthread_run(kthread_worker_fn,\n"
                "\t\t\t\t&priv->disp_thread[i].worker,\n"
                '\t\t\t\t"crtc_commit:%d", priv->disp_thread[i].crtc_id);\n'
                "\t\tif (IS_ERR(priv->disp_thread[i].thread)) {\n"
                '\t\t\tdev_err(dev, "failed to create crtc_commit kthread\\n");\n'
                "\t\t\tpriv->disp_thread[i].thread = NULL;\n"
                "\t\t} else {\n"
                "\t\t\tret = sched_setscheduler(priv->disp_thread[i].thread,\n"
                "\t\t\t\t\t\t\tSCHED_FIFO, &param);\n"
                "\t\t\tif (ret)\n"
                '\t\t\t\tpr_warn("display thread priority update failed: %d\\n",\n'
                "\t\t\t\t\t\t\t\t\tret);\n"
                "\t\t}\n"
                "\n"
                "\t\t/* initialize event thread */\n"
                "\t\tpriv->event_thread[i].crtc_id = priv->crtcs[i]->base.id;\n"
                "\t\tkthread_init_worker(&priv->event_thread[i].worker);\n"
                "\t\tpriv->event_thread[i].dev = ddev;\n"
                "\t\tpriv->event_thread[i].thread =\n"
                "\t\t\tkthread_run(kthread_worker_fn,\n"
                "\t\t\t\t&priv->event_thread[i].worker,\n"
                '\t\t\t\t"crtc_event:%d", priv->event_thread[i].crtc_id);\n'
                "\t\tif (IS_ERR(priv->event_thread[i].thread)) {\n"
                '\t\t\tdev_err(dev, "failed to create crtc_event kthread\\n");\n'
                "\t\t\tpriv->event_thread[i].thread = NULL;\n"
                "\t\t} else {\n"
                "\t\t\tret = sched_setscheduler(priv->event_thread[i].thread,\n"
                "\t\t\t\t\t\t\tSCHED_FIFO, &param);\n"
                "\t\t\tif (ret)\n"
                '\t\t\t\tpr_warn("display event thread priority update failed: %d\\n",\n'
                "\t\t\t\t\t\t\t\t\tret);\n"
                "\t\t}\n",
            ),
            (
                "\tpriv->pp_event_thread = kthread_run(kthread_worker_fn,\n"
                '\t\t\t&priv->pp_event_worker, "pp_event");\n'
                "\n"
                "\tret = sched_setscheduler(priv->pp_event_thread,\n"
                "\t\t\t\t\t\tSCHED_FIFO, &param);\n"
                "\tif (ret)\n"
                '\t\tpr_warn("pp_event thread priority update failed: %d\\n",\n'
                "\t\t\t\t\t\t\t\tret);\n"
                "\n"
                "\tif (IS_ERR(priv->pp_event_thread)) {\n"
                '\t\tdev_err(dev, "failed to create pp_event kthread\\n");\n'
                "\t\tret = PTR_ERR(priv->pp_event_thread);\n"
                "\t\tpriv->pp_event_thread = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tpriv->pp_event_thread = kthread_run(kthread_worker_fn,\n"
                '\t\t\t&priv->pp_event_worker, "pp_event");\n'
                "\tif (IS_ERR(priv->pp_event_thread)) {\n"
                '\t\tdev_err(dev, "failed to create pp_event kthread\\n");\n'
                "\t\tret = PTR_ERR(priv->pp_event_thread);\n"
                "\t\tpriv->pp_event_thread = NULL;\n"
                "\t\tfor (i = priv->num_crtcs - 1; i >= 0; i--) {\n"
                "\t\t\tif (priv->disp_thread[i].thread) {\n"
                "\t\t\t\tkthread_stop(priv->disp_thread[i].thread);\n"
                "\t\t\t\tpriv->disp_thread[i].thread = NULL;\n"
                "\t\t\t}\n"
                "\t\t\tif (priv->event_thread[i].thread) {\n"
                "\t\t\t\tkthread_stop(priv->event_thread[i].thread);\n"
                "\t\t\t\tpriv->event_thread[i].thread = NULL;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tret = sched_setscheduler(priv->pp_event_thread,\n"
                "\t\t\t\t\t\tSCHED_FIFO, &param);\n"
                "\tif (ret)\n"
                '\t\tpr_warn("pp_event thread priority update failed: %d\\n",\n'
                "\t\t\t\t\t\t\t\tret);\n",
            ),
            (
                "\t/* drop extra ref from traversing drm_framebuffer_lookup */\n"
                "\tdrm_framebuffer_put(fb);\n"
                "\n"
                "\tmutex_lock(&file_priv->fbs_lock);\n"
                "\tlist_for_each_entry(fbl, &file_priv->fbs, filp_head)\n"
                "\t\tif (fb == fbl)\n"
                "\t\t\tfound = 1;\n"
                "\tif (!found) {\n"
                "\t\tmutex_unlock(&file_priv->fbs_lock);\n"
                "\t\treturn -ENOENT;\n"
                "\t}\n"
                "\n"
                "\tlist_del_init(&fb->filp_head);\n"
                "\tmutex_unlock(&file_priv->fbs_lock);\n"
                "\n"
                "\tdrm_framebuffer_put(fb);\n",
                "\tmutex_lock(&file_priv->fbs_lock);\n"
                "\tlist_for_each_entry(fbl, &file_priv->fbs, filp_head)\n"
                "\t\tif (fb == fbl)\n"
                "\t\t\tfound = 1;\n"
                "\tif (!found) {\n"
                "\t\tmutex_unlock(&file_priv->fbs_lock);\n"
                "\t\tdrm_framebuffer_put(fb);\n"
                "\t\treturn -ENOENT;\n"
                "\t}\n"
                "\n"
                "\tlist_del_init(&fb->filp_head);\n"
                "\tmutex_unlock(&file_priv->fbs_lock);\n"
                "\n"
                "\t/* drop lookup ref and file_priv list ref */\n"
                "\tdrm_framebuffer_put(fb);\n"
                "\tdrm_framebuffer_put(fb);\n",
            ),
            (
                "\t\tif (power_ctrl->enable)\n"
                "\t\t\trc = pm_runtime_get_sync(dev->dev);\n"
                "\t\telse\n"
                "\t\t\tpm_runtime_put_sync(dev->dev);\n"
                "\n"
                "\t\tif (rc < 0)\n"
                "\t\t\tctx->enable_refcnt = old_cnt;\n",
                "\t\tif (power_ctrl->enable)\n"
                "\t\t\trc = pm_runtime_get_sync(dev->dev);\n"
                "\t\telse\n"
                "\t\t\tpm_runtime_put_sync(dev->dev);\n"
                "\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tif (power_ctrl->enable)\n"
                "\t\t\t\tpm_runtime_put_noidle(dev->dev);\n"
                "\t\t\tctx->enable_refcnt = old_cnt;\n"
                "\t\t}\n",
            ),
            (
                '\t\t\tnode = of_parse_phandle(np, "connectors", i);\n'
                "\t\t\tif (!node)\n"
                "\t\t\t\tbreak;\n"
                "\n"
                "\t\t\tcomponent_match_add(dev, matchptr, compare_of, node);\n",
                '\t\t\tnode = of_parse_phandle(np, "connectors", i);\n'
                "\t\t\tif (!node)\n"
                "\t\t\t\tbreak;\n"
                "\n"
                "\t\t\tdrm_of_component_match_add(dev, matchptr, compare_of, node);\n"
                "\t\t\tof_node_put(node);\n",
            ),
        ],
    )

    # [W2-38] sde_encoder.c: clear dangling input_handler on register error & unregister before free
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_encoder.c",
        "/* COS17_R2_SDE_ENC_INPUT_FIX */",
        "sde_encoder.c clear dangling input_handler on failure and unregister before kfree",
        [
            (
                "\tkfree(sde_enc->input_handler);\n"
                "\tsde_enc->input_handler = NULL;\n"
                "\n"
                "\tkfree(sde_enc);\n",
                "\tif (sde_enc->input_handler) { /* COS17_R2_SDE_ENC_INPUT_FIX */\n"
                "\t\tif (sde_enc->input_handler->private)\n"
                "\t\t\tinput_unregister_handler(sde_enc->input_handler);\n"
                "\t\tkfree(sde_enc->input_handler);\n"
                "\t\tsde_enc->input_handler = NULL;\n"
                "\t}\n"
                "\n"
                "\tkfree(sde_enc);\n",
            ),
            (
                "\t\tif (rc) {\n"
                '\t\t\tSDE_ERROR("input_handler_register failed, rc= %d\\n",\n'
                "\t\t\t\t\t\t rc);\n"
                "\t\t\tkfree(sde_enc->input_handler);\n"
                "\t\t}\n",
                "\t\tif (rc) {\n"
                '\t\t\tSDE_ERROR("input_handler_register failed, rc= %d\\n",\n'
                "\t\t\t\t\t\t rc);\n"
                "\t\t\tkfree(sde_enc->input_handler);\n"
                "\t\t\tsde_enc->input_handler = NULL;\n"
                "\t\t}\n",
            ),
        ],
    )

    # [W2-39] sde_hdcp_2x.c: serialize hdcp->stream_handles with stream_lock & clear *data->hdcp_data on error
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_hdcp_2x.c",
        "/* COS17_R2_HDCP_STREAM_LOCK_FIX */",
        "sde_hdcp_2x.c protect stream_handles with stream_lock and clear hdcp_data on register error",
        [
            (
                "\tstruct list_head stream_handles;\n"
                "\tu8 stream_count;\n",
                "\tstruct mutex stream_lock; /* COS17_R2_HDCP_STREAM_LOCK_FIX */\n"
                "\tstruct list_head stream_handles;\n"
                "\tu8 stream_count;\n",
            ),
            (
                "\twhile (!list_empty(&hdcp->stream_handles)) {\n"
                "\t\telement = hdcp->stream_handles.next;\n"
                "\t\tlist_del(element);\n"
                "\n"
                "\t\tstream_entry = list_entry(element, struct sde_hdcp_stream,\n"
                "\t\t\tlist);\n"
                "\t\thdcp2_close_stream(hdcp->hdcp2_ctx,\n"
                "\t\t\tstream_entry->stream_handle);\n"
                "\t\tkzfree(stream_entry);\n"
                "\t\thdcp->stream_count--;\n"
                "\t}\n",
                "\tmutex_lock(&hdcp->stream_lock);\n"
                "\twhile (!list_empty(&hdcp->stream_handles)) {\n"
                "\t\telement = hdcp->stream_handles.next;\n"
                "\t\tlist_del(element);\n"
                "\n"
                "\t\tstream_entry = list_entry(element, struct sde_hdcp_stream,\n"
                "\t\t\tlist);\n"
                "\t\thdcp2_close_stream(hdcp->hdcp2_ctx,\n"
                "\t\t\tstream_entry->stream_handle);\n"
                "\t\tkzfree(stream_entry);\n"
                "\t\thdcp->stream_count--;\n"
                "\t}\n"
                "\tmutex_unlock(&hdcp->stream_lock);\n",
            ),
            (
                "\tentry = hdcp->stream_handles.next;\n"
                "\twhile (entry != &hdcp->stream_handles) {\n"
                "\t\tstream_entry = list_entry(entry, struct sde_hdcp_stream, list);\n"
                "\t\telement = entry;\n"
                "\t\tentry = entry->next;\n"
                "\n"
                "\t\tif (!stream_entry->active) {\n"
                "\t\t\thdcp2_close_stream(hdcp->hdcp2_ctx,\n"
                "\t\t\t\tstream_entry->stream_handle);\n"
                "\t\t\thdcp->stream_count--;\n"
                "\t\t\tlist_del(element);\n"
                "\t\t\tkzfree(stream_entry);\n"
                "\t\t\tquery_streams = true;\n"
                "\t\t} else if (!stream_entry->stream_handle) {\n"
                "\t\t\tif (hdcp2_open_stream(hdcp->hdcp2_ctx,\n"
                "\t\t\t\t\tstream_entry->virtual_channel,\n"
                "\t\t\t\t\tstream_entry->stream_id,\n"
                "\t\t\t\t\t&stream_entry->stream_handle))\n"
                '\t\t\t\tpr_err("Unable to open stream %d, virtual channel %d\\n",\n'
                "\t\t\t\t\tstream_entry->stream_id,\n"
                "\t\t\t\t\tstream_entry->virtual_channel);\n"
                "\t\t\telse\n"
                "\t\t\t\tquery_streams = true;\n"
                "\t\t}\n"
                "\t}\n",
                "\tmutex_lock(&hdcp->stream_lock);\n"
                "\tentry = hdcp->stream_handles.next;\n"
                "\twhile (entry != &hdcp->stream_handles) {\n"
                "\t\tstream_entry = list_entry(entry, struct sde_hdcp_stream, list);\n"
                "\t\telement = entry;\n"
                "\t\tentry = entry->next;\n"
                "\n"
                "\t\tif (!stream_entry->active) {\n"
                "\t\t\thdcp2_close_stream(hdcp->hdcp2_ctx,\n"
                "\t\t\t\tstream_entry->stream_handle);\n"
                "\t\t\thdcp->stream_count--;\n"
                "\t\t\tlist_del(element);\n"
                "\t\t\tkzfree(stream_entry);\n"
                "\t\t\tquery_streams = true;\n"
                "\t\t} else if (!stream_entry->stream_handle) {\n"
                "\t\t\tif (hdcp2_open_stream(hdcp->hdcp2_ctx,\n"
                "\t\t\t\t\tstream_entry->virtual_channel,\n"
                "\t\t\t\t\tstream_entry->stream_id,\n"
                "\t\t\t\t\t&stream_entry->stream_handle))\n"
                '\t\t\t\tpr_err("Unable to open stream %d, virtual channel %d\\n",\n'
                "\t\t\t\t\tstream_entry->stream_id,\n"
                "\t\t\t\t\tstream_entry->virtual_channel);\n"
                "\t\t\telse\n"
                "\t\t\t\tquery_streams = true;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&hdcp->stream_lock);\n",
            ),
            (
                "\tfor (i = 0 ; i < num_streams; i++) {\n"
                "\t\tstream_id = streams[i].stream_id;\n"
                "\t\tvirtual_channel = streams[i].virtual_channel;\n"
                "\t\tentry = sde_hdcp_2x_stream_present(hdcp, stream_id,\n"
                "\t\t\tvirtual_channel);\n"
                "\t\tif (!entry)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tstream_entry = list_entry(entry, struct sde_hdcp_stream,\n"
                "\t\t\tlist);\n"
                "\n"
                "\t\tif (!stream_entry->stream_handle) {\n"
                "\t\t\t/* Stream wasn't fully initialized so remove it */\n"
                "\t\t\thdcp->stream_count--;\n"
                "\t\t\tlist_del(entry);\n"
                "\t\t\tkzfree(stream_entry);\n"
                "\t\t} else {\n"
                "\t\t\tstream_entry->active = false;\n"
                "\t\t}\n"
                "\t\tchanged = true;\n"
                "\t}\n"
                "\n"
                "\treturn changed;\n",
                "\tmutex_lock(&hdcp->stream_lock);\n"
                "\tfor (i = 0 ; i < num_streams; i++) {\n"
                "\t\tstream_id = streams[i].stream_id;\n"
                "\t\tvirtual_channel = streams[i].virtual_channel;\n"
                "\t\tentry = sde_hdcp_2x_stream_present(hdcp, stream_id,\n"
                "\t\t\tvirtual_channel);\n"
                "\t\tif (!entry)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tstream_entry = list_entry(entry, struct sde_hdcp_stream,\n"
                "\t\t\tlist);\n"
                "\n"
                "\t\tif (!stream_entry->stream_handle) {\n"
                "\t\t\t/* Stream wasn't fully initialized so remove it */\n"
                "\t\t\thdcp->stream_count--;\n"
                "\t\t\tlist_del(entry);\n"
                "\t\t\tkzfree(stream_entry);\n"
                "\t\t} else {\n"
                "\t\t\tstream_entry->active = false;\n"
                "\t\t}\n"
                "\t\tchanged = true;\n"
                "\t}\n"
                "\tmutex_unlock(&hdcp->stream_lock);\n"
                "\n"
                "\treturn changed;\n",
            ),
            (
                "\tfor (i = 0 ; i < num_streams; i++) {\n"
                "\t\tstream_id = streams[i].stream_id;\n"
                "\t\tvirtual_channel = streams[i].virtual_channel;\n"
                "\n"
                "\t\tif (sde_hdcp_2x_stream_present(hdcp, stream_id,\n"
                "\t\t\t\tvirtual_channel))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tstream = kzalloc(sizeof(struct sde_hdcp_stream), GFP_KERNEL);\n"
                "\t\tif (!stream)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tINIT_LIST_HEAD(&stream->list);\n"
                "\t\tstream->stream_handle = 0;\n"
                "\t\tstream->stream_id = stream_id;\n"
                "\t\tstream->virtual_channel = virtual_channel;\n"
                "\t\tstream->active = true;\n"
                "\n"
                "\t\tlist_add(&stream->list, &hdcp->stream_handles);\n"
                "\t\thdcp->stream_count++;\n"
                "\t\tchanged = true;\n"
                "\t}\n"
                "\n"
                "\treturn changed;\n",
                "\tmutex_lock(&hdcp->stream_lock);\n"
                "\tfor (i = 0 ; i < num_streams; i++) {\n"
                "\t\tstream_id = streams[i].stream_id;\n"
                "\t\tvirtual_channel = streams[i].virtual_channel;\n"
                "\n"
                "\t\tif (sde_hdcp_2x_stream_present(hdcp, stream_id,\n"
                "\t\t\t\tvirtual_channel))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tstream = kzalloc(sizeof(struct sde_hdcp_stream), GFP_KERNEL);\n"
                "\t\tif (!stream)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tINIT_LIST_HEAD(&stream->list);\n"
                "\t\tstream->stream_handle = 0;\n"
                "\t\tstream->stream_id = stream_id;\n"
                "\t\tstream->virtual_channel = virtual_channel;\n"
                "\t\tstream->active = true;\n"
                "\n"
                "\t\tlist_add(&stream->list, &hdcp->stream_handles);\n"
                "\t\thdcp->stream_count++;\n"
                "\t\tchanged = true;\n"
                "\t}\n"
                "\tmutex_unlock(&hdcp->stream_lock);\n"
                "\n"
                "\treturn changed;\n",
            ),
            (
                "\tINIT_LIST_HEAD(&hdcp->stream_handles);\n",
                "\tmutex_init(&hdcp->stream_lock);\n"
                "\tINIT_LIST_HEAD(&hdcp->stream_handles);\n",
            ),
            (
                "error:\n"
                "\tkzfree(hdcp);\n"
                "\thdcp = NULL;\n",
                "error:\n"
                "\t*data->hdcp_data = NULL;\n"
                "\tmutex_destroy(&hdcp->stream_lock);\n"
                "\tkzfree(hdcp);\n"
                "\thdcp = NULL;\n",
            ),
        ],
    )

    # [W2-40] sde_power_handle.c:
    # - Put supply_root_node & supply_node DT refs on all exits.
    # - Check of_property_read_string_index return before strlcpy(clock_name).
    # - Fix broken bus rollback loop condition.
    # - Serialize event->active check under phandle_lock & use list_del_init in deinit.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_power_handle.c",
        "/* COS17_R2_SDE_POWER_HANDLE_FIX */",
        "sde_power_handle.c fix of_node leaks, uninit clock_name, bus rollback loop, and event_list race",
        [
            (
                "\tif (mp->num_vreg == 0) {\n"
                '\t\tpr_debug("no vreg\\n");\n'
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                '\tpr_debug("vreg found. count=%d\\n", mp->num_vreg);\n'
                "\tmp->vreg_config = devm_kzalloc(&pdev->dev, sizeof(struct dss_vreg) *\n"
                "\t\t\t\t\t\tmp->num_vreg, GFP_KERNEL);\n"
                "\tif (!mp->vreg_config) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tfor_each_child_of_node(supply_root_node, supply_node) {\n"
                "\n"
                "\t\tconst char *st = NULL;\n"
                "\n"
                "\t\trc = of_property_read_string(supply_node,\n"
                '\t\t\t\t\t\t"qcom,supply-name", &st);\n'
                "\t\tif (rc) {\n"
                '\t\t\tpr_err("error reading name. rc=%d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\n"
                "\t\tstrlcpy(mp->vreg_config[i].vreg_name, st,\n"
                "\t\t\t\t\tsizeof(mp->vreg_config[i].vreg_name));\n"
                "\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                '\t\t\t\t\t"qcom,supply-min-voltage", &tmp);\n'
                "\t\tif (rc) {\n"
                '\t\t\tpr_err("error reading min volt. rc=%d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].min_voltage = tmp;\n"
                "\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                '\t\t\t\t\t"qcom,supply-max-voltage", &tmp);\n'
                "\t\tif (rc) {\n"
                '\t\t\tpr_err("error reading max volt. rc=%d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].max_voltage = tmp;\n"
                "\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                '\t\t\t\t\t"qcom,supply-enable-load", &tmp);\n'
                "\t\tif (rc) {\n"
                '\t\t\tpr_err("error reading enable load. rc=%d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].enable_load = tmp;\n"
                "\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                '\t\t\t\t\t"qcom,supply-disable-load", &tmp);\n'
                "\t\tif (rc) {\n"
                '\t\t\tpr_err("error reading disable load. rc=%d\\n", rc);\n'
                "\t\t\tgoto error;\n"
                "\t\t}\n",
                "\tif (mp->num_vreg == 0) { /* COS17_R2_SDE_POWER_HANDLE_FIX */\n"
                '\t\tpr_debug("no vreg\\n");\n'
                "\t\tof_node_put(supply_root_node);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                '\tpr_debug("vreg found. count=%d\\n", mp->num_vreg);\n'
                "\tmp->vreg_config = devm_kzalloc(&pdev->dev, sizeof(struct dss_vreg) *\n"
                "\t\t\t\t\t\tmp->num_vreg, GFP_KERNEL);\n"
                "\tif (!mp->vreg_config) {\n"
                "\t\tof_node_put(supply_root_node);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tfor_each_child_of_node(supply_root_node, supply_node) {\n"
                "\n"
                "\t\tconst char *st = NULL;\n"
                "\n"
                "\t\trc = of_property_read_string(supply_node,\n"
                '\t\t\t\t\t\t"qcom,supply-name", &st);\n'
                "\t\tif (rc) {\n"
                '\t\t\tpr_err("error reading name. rc=%d\\n", rc);\n'
                "\t\t\tof_node_put(supply_node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\n"
                "\t\tstrlcpy(mp->vreg_config[i].vreg_name, st,\n"
                "\t\t\t\t\tsizeof(mp->vreg_config[i].vreg_name));\n"
                "\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                '\t\t\t\t\t"qcom,supply-min-voltage", &tmp);\n'
                "\t\tif (rc) {\n"
                '\t\t\tpr_err("error reading min volt. rc=%d\\n", rc);\n'
                "\t\t\tof_node_put(supply_node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].min_voltage = tmp;\n"
                "\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                '\t\t\t\t\t"qcom,supply-max-voltage", &tmp);\n'
                "\t\tif (rc) {\n"
                '\t\t\tpr_err("error reading max volt. rc=%d\\n", rc);\n'
                "\t\t\tof_node_put(supply_node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].max_voltage = tmp;\n"
                "\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                '\t\t\t\t\t"qcom,supply-enable-load", &tmp);\n'
                "\t\tif (rc) {\n"
                '\t\t\tpr_err("error reading enable load. rc=%d\\n", rc);\n'
                "\t\t\tof_node_put(supply_node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].enable_load = tmp;\n"
                "\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                '\t\t\t\t\t"qcom,supply-disable-load", &tmp);\n'
                "\t\tif (rc) {\n"
                '\t\t\tpr_err("error reading disable load. rc=%d\\n", rc);\n'
                "\t\t\tof_node_put(supply_node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n",
            ),
            (
                "\treturn rc;\n"
                "\n"
                "error:\n"
                "\tif (mp->vreg_config) {\n"
                "\t\tdevm_kfree(&pdev->dev, mp->vreg_config);\n"
                "\t\tmp->vreg_config = NULL;\n"
                "\t\tmp->num_vreg = 0;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "}\n",
                "\tof_node_put(supply_root_node);\n"
                "\treturn rc;\n"
                "\n"
                "error:\n"
                "\tof_node_put(supply_root_node);\n"
                "\tif (mp->vreg_config) {\n"
                "\t\tdevm_kfree(&pdev->dev, mp->vreg_config);\n"
                "\t\tmp->vreg_config = NULL;\n"
                "\t\tmp->num_vreg = 0;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "}\n",
            ),
            (
                "\tconst char *clock_name;\n",
                "\tconst char *clock_name = NULL;\n",
            ),
            (
                "\tfor (i = 0; i < num_clk; i++) {\n"
                '\t\tof_property_read_string_index(pdev->dev.of_node, "clock-names",\n'
                "\t\t\t\t\t\t\ti, &clock_name);\n"
                "\t\tstrlcpy(mp->clk_config[i].clk_name, clock_name,\n"
                "\t\t\t\tsizeof(mp->clk_config[i].clk_name));\n",
                "\tfor (i = 0; i < num_clk; i++) {\n"
                '\t\trc = of_property_read_string_index(pdev->dev.of_node, "clock-names",\n'
                "\t\t\t\t\t\t\ti, &clock_name);\n"
                "\t\tif (rc || !clock_name) {\n"
                "\t\t\tdevm_kfree(&pdev->dev, mp->clk_config);\n"
                "\t\t\tmp->clk_config = NULL;\n"
                "\t\t\tmp->num_clk = 0;\n"
                "\t\t\tgoto clk_err;\n"
                "\t\t}\n"
                "\t\tstrlcpy(mp->clk_config[i].clk_name, clock_name,\n"
                "\t\t\t\tsizeof(mp->clk_config[i].clk_name));\n",
            ),
            (
                "\t\tcurr_event->active = false;\n"
                "\t\tlist_del(&curr_event->list);\n",
                "\t\tcurr_event->active = false;\n"
                "\t\tlist_del_init(&curr_event->list);\n",
            ),
            (
                "\tfor (i-- ; i >= 0 && phandle->data_bus_handle[i].data_paths_cnt > 0; i--)\n"
                "\t\t_sde_power_data_bus_set_quota(\n"
                "\t\t\t&phandle->data_bus_handle[i],\n"
                "\t\t\tSDE_POWER_HANDLE_DISABLE_BUS_AB_QUOTA,\n"
                "\t\t\tSDE_POWER_HANDLE_DISABLE_BUS_IB_QUOTA);\n",
                "\tfor (i-- ; i >= 0; i--) {\n"
                "\t\tif (phandle->data_bus_handle[i].data_paths_cnt > 0)\n"
                "\t\t\t_sde_power_data_bus_set_quota(\n"
                "\t\t\t\t&phandle->data_bus_handle[i],\n"
                "\t\t\t\tSDE_POWER_HANDLE_DISABLE_BUS_AB_QUOTA,\n"
                "\t\t\t\tSDE_POWER_HANDLE_DISABLE_BUS_IB_QUOTA);\n"
                "\t}\n",
            ),
            (
                "\tif (!phandle || !event) {\n"
                '\t\tpr_err("invalid phandle or event\\n");\n'
                "\t} else if (!event->active) {\n"
                '\t\tpr_err("power handle deinit already done\\n");\n'
                "\t\tkfree(event);\n"
                "\t} else {\n"
                "\t\tmutex_lock(&phandle->phandle_lock);\n"
                "\t\tlist_del_init(&event->list);\n"
                "\t\tmutex_unlock(&phandle->phandle_lock);\n"
                "\t\tkfree(event);\n"
                "\t}\n",
                "\tif (!phandle || !event) {\n"
                '\t\tpr_err("invalid phandle or event\\n");\n'
                "\t\treturn;\n"
                "\t}\n"
                "\tmutex_lock(&phandle->phandle_lock);\n"
                "\tif (event->active) {\n"
                "\t\tevent->active = false;\n"
                "\t\tlist_del_init(&event->list);\n"
                "\t} else {\n"
                '\t\tpr_err("power handle deinit already done\\n");\n'
                "\t}\n"
                "\tmutex_unlock(&phandle->phandle_lock);\n"
                "\tkfree(event);\n",
            ),
        ],
    )
