"""Round 11 Wave 4A deep semantic audit fixes: Goodix 9916, FocalTech 3680, Xiaomi Touch.

Covers all 22 compiled touchscreen driver sources (22/22 FIXED, 0 CLEAN):
  1. drivers/input/touchscreen/goodix_9916/goodix_brl_fwupdate.c
  2. drivers/input/touchscreen/goodix_9916/goodix_brl_hw.c
  3. drivers/input/touchscreen/goodix_9916/goodix_brl_i2c.c
  4. drivers/input/touchscreen/goodix_9916/goodix_brl_spi.c
  5. drivers/input/touchscreen/goodix_9916/goodix_cfg_bin.c
  6. drivers/input/touchscreen/goodix_9916/goodix_ts_core.c
  7. drivers/input/touchscreen/goodix_9916/goodix_ts_gesture.c
  8. drivers/input/touchscreen/goodix_9916/goodix_ts_inspect.c
  9. drivers/input/touchscreen/goodix_9916/goodix_ts_tools.c
 10. drivers/input/touchscreen/goodix_9916/goodix_ts_utils.c
 11. drivers/input/touchscreen/focaltech_3680/focaltech_core.c
 12. drivers/input/touchscreen/focaltech_3680/focaltech_esdcheck.c
 13. drivers/input/touchscreen/focaltech_3680/focaltech_ex_fun.c
 14. drivers/input/touchscreen/focaltech_3680/focaltech_ex_mode.c
 15. drivers/input/touchscreen/focaltech_3680/focaltech_flash.c
 16. drivers/input/touchscreen/focaltech_3680/focaltech_gesture.c
 17. drivers/input/touchscreen/focaltech_3680/focaltech_point_report_check.c
 18. drivers/input/touchscreen/focaltech_3680/focaltech_spi.c
 19. drivers/input/touchscreen/focaltech_3680/focaltech_test/focaltech_test.c
 20. drivers/input/touchscreen/focaltech_3680/focaltech_test/focaltech_test_ini.c
 21. drivers/input/touchscreen/focaltech_3680/focaltech_test/supported_ic/focaltech_test_ft5662.c
 22. drivers/input/touchscreen/xiaomi/xiaomi_touch.c

Note: focaltech_test_ini.c contains 2 GBK bytes (0xa3 0xac) in line 2 header
comment, so it is patched via a local latin-1 helper to avoid UnicodeDecodeError
in the default UTF-8 patch_file wrapper while preserving exact raw bytes.
"""

import os
from typing import Callable, Iterable, Tuple

from .common import apply_anchor_patch


def _apply_anchor_patch_with_bulk(
    kroot: str,
    patch_file: Callable,
    rel_path: str,
    marker: str,
    desc: str,
    pairs: Iterable[Tuple[str, str]],
    bulk_replaces: Iterable[Tuple[str, str, int]],
) -> None:
    """Apply unique anchors plus exact-count bulk replacements idempotently."""
    full_path = os.path.join(kroot, rel_path)
    if not os.path.exists(full_path):
        return

    def _xform(txt: str) -> str:
        if marker in txt:
            return txt
        for idx, (old, new) in enumerate(pairs, 1):
            cnt = txt.count(old)
            assert cnt == 1, f"{rel_path} ({desc}) pair {idx} count={cnt}"
            txt = txt.replace(old, new, 1)
        for idx, (old, new, expected) in enumerate(bulk_replaces, 1):
            cnt = txt.count(old)
            assert cnt == expected, (
                f"{rel_path} ({desc}) bulk {idx} count={cnt} != {expected}"
            )
            txt = txt.replace(old, new)
        return txt

    patch_file(full_path, desc, _xform)


def _apply_anchor_patch_latin1(
    kroot: str,
    rel_path: str,
    marker: str,
    desc: str,
    pairs: Iterable[Tuple[str, str]],
) -> None:
    """Apply unique anchors to non-UTF-8 files (e.g. GBK comments) verbatim."""
    full_path = os.path.join(kroot, rel_path)
    if not os.path.exists(full_path):
        return

    with open(full_path, "r", encoding="latin-1", newline="") as f:
        orig = f.read()

    if marker in orig:
        return

    txt = orig
    for idx, (old, new) in enumerate(pairs, 1):
        cnt = txt.count(old)
        assert cnt == 1, f"{rel_path} ({desc}) pair {idx} count={cnt}"
        txt = txt.replace(old, new, 1)

    if txt != orig:
        with open(full_path, "w", encoding="latin-1", newline="") as f:
            f.write(txt)
        print(f"[OK] {rel_path}: {desc}")


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 11 Wave 4A touchscreen audit fixes."""

    # =========================================================================
    # 1. drivers/input/touchscreen/goodix_9916/goodix_brl_fwupdate.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_brl_fwupdate.c",
        "/* COS17_R11_W4A_GOODIX_FWUPDATE_FIX */",
        "goodix_brl_fwupdate.c parse bounds, interior vfree, ISP check, update race, error preserve",
        [
            (
                "\t/* copy firmware head info */\n"
                "\tfirmware = fw_data->firmware;\n"
                "\tif (firmware->size < subsys_info_offset) {\n"
                "\t\tts_err(\"Invalid firmware size:%zu\", firmware->size);\n"
                "\t\tr = -EINVAL;\n"
                "\t\tgoto err_size;\n"
                "\t}\n"
                "\tmemcpy(fw_summary, firmware->data, sizeof(*fw_summary));\n"
                "\n"
                "\t/* check firmware size */\n"
                "\tfw_summary->size = le32_to_cpu(fw_summary->size);\n"
                "\tif (firmware->size != fw_summary->size + FW_FILE_CHECKSUM_OFFSET) {\n"
                "\t\tts_err(\"Bad firmware, size not match, %zu != %d\",\n"
                "\t\t\tfirmware->size, fw_summary->size + 6);\n"
                "\t\tr = -EINVAL;\n"
                "\t\tgoto err_size;\n"
                "\t}\n"
                "\n"
                "\tfor (i = FW_FILE_CHECKSUM_OFFSET, checksum = 0;\n"
                "\t     i < firmware->size; i += 2)\n"
                "\t\tchecksum += firmware->data[i] + (firmware->data[i+1] << 8);",
                "\t/* copy firmware head info */ /* COS17_R11_W4A_GOODIX_FWUPDATE_FIX */\n"
                "\tfirmware = fw_data->firmware;\n"
                "\tif (!firmware || !firmware->data || header_size < 0 ||\n"
                "\t    subsys_info_offset < 0 ||\n"
                "\t    firmware->size < (size_t)header_size ||\n"
                "\t    firmware->size < (size_t)subsys_info_offset ||\n"
                "\t    firmware->size < offsetof(struct firmware_summary, subsys) ||\n"
                "\t    firmware->size < FW_FILE_CHECKSUM_OFFSET ||\n"
                "\t    ((firmware->size - FW_FILE_CHECKSUM_OFFSET) & 1)) {\n"
                "\t\tts_err(\"Invalid firmware size:%zu\", firmware ? firmware->size : (size_t)0);\n"
                "\t\tr = -EINVAL;\n"
                "\t\tgoto err_size;\n"
                "\t}\n"
                "\tmemset(fw_summary, 0, sizeof(*fw_summary));\n"
                "\tmemcpy(fw_summary, firmware->data,\n"
                "\t       offsetof(struct firmware_summary, subsys));\n"
                "\n"
                "\t/* check firmware size */\n"
                "\tfw_summary->size = le32_to_cpu(fw_summary->size);\n"
                "\tif (firmware->size != (size_t)fw_summary->size + FW_FILE_CHECKSUM_OFFSET) {\n"
                "\t\tts_err(\"Bad firmware, size not match, %zu != %zu\",\n"
                "\t\t\tfirmware->size,\n"
                "\t\t\t(size_t)fw_summary->size + FW_FILE_CHECKSUM_OFFSET);\n"
                "\t\tr = -EINVAL;\n"
                "\t\tgoto err_size;\n"
                "\t}\n"
                "\n"
                "\tfor (i = FW_FILE_CHECKSUM_OFFSET, checksum = 0;\n"
                "\t     i + 1 < firmware->size; i += 2)\n"
                "\t\tchecksum += firmware->data[i] + (firmware->data[i + 1] << 8);",
            ),
            (
                "\tfor (i = 0; i < fw_summary->subsys_num; i++) {\n"
                "\t\tinfo_offset = subsys_info_offset +\n"
                "\t\t\t\t\ti * FW_SUBSYS_INFO_SIZE;\n"
                "\n"
                "\t\tfw_summary->subsys[i].type = firmware->data[info_offset];\n"
                "\t\tfw_summary->subsys[i].size =\n"
                "\t\t    le32_to_cpup((__le32 *)&firmware->data[info_offset + 1]);\n"
                "\n"
                "\t\tfw_summary->subsys[i].flash_addr =\n"
                "\t\t    le32_to_cpup((__le32 *)&firmware->data[info_offset + 5]);\n"
                "\t\tif (fw_offset > firmware->size) {\n"
                "\t\t\tts_err(\"Sybsys offset exceed Firmware size\");\n"
                "\t\t\tgoto err_size;\n"
                "\t\t}\n"
                "\n"
                "\t\tfw_summary->subsys[i].data = firmware->data + fw_offset;\n"
                "\t\tfw_offset += fw_summary->subsys[i].size;\n"
                "\t}",
                "\tfor (i = 0; i < fw_summary->subsys_num; i++) {\n"
                "\t\tinfo_offset = subsys_info_offset +\n"
                "\t\t\t\t\ti * FW_SUBSYS_INFO_SIZE;\n"
                "\t\tif (info_offset > firmware->size ||\n"
                "\t\t    FW_SUBSYS_INFO_SIZE > firmware->size - info_offset) {\n"
                "\t\t\tts_err(\"Subsys info offset exceed Firmware size\");\n"
                "\t\t\tr = -EINVAL;\n"
                "\t\t\tgoto err_size;\n"
                "\t\t}\n"
                "\n"
                "\t\tfw_summary->subsys[i].type = firmware->data[info_offset];\n"
                "\t\tfw_summary->subsys[i].size =\n"
                "\t\t    le32_to_cpup((__le32 *)&firmware->data[info_offset + 1]);\n"
                "\n"
                "\t\tfw_summary->subsys[i].flash_addr =\n"
                "\t\t    le32_to_cpup((__le32 *)&firmware->data[info_offset + 5]);\n"
                "\t\tif (fw_offset > firmware->size ||\n"
                "\t\t    fw_summary->subsys[i].size > firmware->size - fw_offset) {\n"
                "\t\t\tts_err(\"Subsys offset/size exceed Firmware size\");\n"
                "\t\t\tr = -EINVAL;\n"
                "\t\t\tgoto err_size;\n"
                "\t\t}\n"
                "\n"
                "\t\tfw_summary->subsys[i].data = firmware->data + fw_offset;\n"
                "\t\tfw_offset += fw_summary->subsys[i].size;\n"
                "\t}",
            ),
            (
                "\t/* compare config id */\n"
                "\tif (fwu_ctrl->ic_config && fwu_ctrl->ic_config->len > 0) {\n"
                "\t\tfile_cfg_id =\n"
                "\t\t\tgoodix_get_file_config_id(fwu_ctrl->ic_config->data);\n"
                "\t\tgoodix_reg_read(config_id_reg,\n"
                "\t\t\t(u8 *)&ic_cfg_id, sizeof(ic_cfg_id));",
                "\t/* compare config id */\n"
                "\tif (fwu_ctrl->ic_config && fwu_ctrl->ic_config->len > 0) {\n"
                "\t\tic_cfg_id = 0;\n"
                "\t\tfile_cfg_id =\n"
                "\t\t\tgoodix_get_file_config_id(fwu_ctrl->ic_config->data);\n"
                "\t\tif (goodix_reg_read(config_id_reg,\n"
                "\t\t\t(u8 *)&ic_cfg_id, sizeof(ic_cfg_id))) {\n"
                "\t\t\tts_err(\"failed read ic config id\");\n"
                "\t\t\treturn COMPARE_CFG_NOTEQUAL;\n"
                "\t\t}",
            ),
            (
                "\tmemset(&isp_fw_version, 0, sizeof(isp_fw_version));\n"
                "\tfw_isp = &fw_data->fw_summary.subsys[0];\n"
                "\n"
                "\tts_info(\"Loading ISP start\");",
                "\tmemset(&isp_fw_version, 0, sizeof(isp_fw_version));\n"
                "\tif (fw_data->fw_summary.subsys_num == 0) {\n"
                "\t\tts_err(\"No ISP subsystem in firmware\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tfw_isp = &fw_data->fw_summary.subsys[0];\n"
                "\tif (!fw_isp->data || !fw_isp->size) {\n"
                "\t\tts_err(\"Invalid ISP subsystem data/size\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tts_info(\"Loading ISP start\");",
            ),
            (
                "err_fw_prepare:\n"
                "\tret = goodix_update_finish(fwu_ctrl);\n"
                "\tif (!ret)\n"
                "\t\tts_info(\"Firmware update successfully\");\n"
                "\telse\n"
                "\t\tts_err(\"Firmware update failed, ret:%d\", ret);\n"
                "\n"
                "\treturn ret;",
                "err_fw_prepare:\n"
                "\t{\n"
                "\t\tint finish_ret = goodix_update_finish(fwu_ctrl);\n"
                "\n"
                "\t\tif (!ret)\n"
                "\t\t\tret = finish_ret;\n"
                "\t}\n"
                "\tif (!ret)\n"
                "\t\tts_info(\"Firmware update successfully\");\n"
                "\telse\n"
                "\t\tts_err(\"Firmware update failed, ret:%d\", ret);\n"
                "\n"
                "\treturn ret;",
            ),
            (
                "\t\tkobject_put(fw_ctrl->kobj);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfw_ctrl->attr_fwimage.attr.name = \"fwimage\";",
                "\t\tkobject_put(fw_ctrl->kobj);\n"
                "\t\tfw_ctrl->kobj = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfw_ctrl->attr_fwimage.attr.name = \"fwimage\";",
            ),
            (
                "\t\tfor (i = 0; i < ARRAY_SIZE(goodix_fwu_attrs); i++)\n"
                "\t\t\tsysfs_remove_file(fw_ctrl->kobj, goodix_fwu_attrs[i]);\n"
                "\t\tkobject_put(fw_ctrl->kobj);\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void goodix_fw_sysfs_remove(void)\n"
                "{\n"
                "\tstruct fw_update_ctrl *fw_ctrl = &goodix_fw_update_ctrl;\n"
                "\tint i;\n"
                "\n"
                "\tsysfs_remove_bin_file(fw_ctrl->kobj, &fw_ctrl->attr_fwimage);\n"
                "\n"
                "\tfor (i = 0; i < ARRAY_SIZE(goodix_fwu_attrs); i++)\n"
                "\t\tsysfs_remove_file(fw_ctrl->kobj,\n"
                "\t\t\t\tgoodix_fwu_attrs[i]);\n"
                "\n"
                "\tkobject_put(fw_ctrl->kobj);\n"
                "}",
                "\t\tfor (i = 0; i < ARRAY_SIZE(goodix_fwu_attrs); i++)\n"
                "\t\t\tsysfs_remove_file(fw_ctrl->kobj, goodix_fwu_attrs[i]);\n"
                "\t\tkobject_put(fw_ctrl->kobj);\n"
                "\t\tfw_ctrl->kobj = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void goodix_fw_sysfs_remove(void)\n"
                "{\n"
                "\tstruct fw_update_ctrl *fw_ctrl = &goodix_fw_update_ctrl;\n"
                "\tint i;\n"
                "\n"
                "\tif (!fw_ctrl->kobj)\n"
                "\t\treturn;\n"
                "\n"
                "\tsysfs_remove_bin_file(fw_ctrl->kobj, &fw_ctrl->attr_fwimage);\n"
                "\n"
                "\tfor (i = 0; i < ARRAY_SIZE(goodix_fwu_attrs); i++)\n"
                "\t\tsysfs_remove_file(fw_ctrl->kobj,\n"
                "\t\t\t\tgoodix_fwu_attrs[i]);\n"
                "\n"
                "\tkobject_put(fw_ctrl->kobj);\n"
                "\tfw_ctrl->kobj = NULL;\n"
                "}",
            ),
            (
                "int goodix_do_fw_update(struct goodix_ic_config *ic_config, int mode)\n"
                "{\n"
                "\tstruct task_struct *fwu_thrd;\n"
                "\tstruct fw_update_ctrl *fwu_ctrl = &goodix_fw_update_ctrl;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!fwu_ctrl->initialized) {\n"
                "\t\tts_err(\"fw mode uninit\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfwu_ctrl->mode = mode;\n"
                "\tfwu_ctrl->ic_config = ic_config;\n"
                "\tts_debug(\"fw update mode 0x%x\", mode);\n"
                "\tif (fwu_ctrl->mode & UPDATE_MODE_BLOCK) {\n"
                "\t\tret = goodix_fw_update_thread(fwu_ctrl);\n"
                "\t\tts_info(\"fw update return %d\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\t/* create and run update thread */\n"
                "\tfwu_thrd = kthread_run(goodix_fw_update_thread,\n"
                "\t\t\tfwu_ctrl, \"goodix-fwu\");\n"
                "\tif (IS_ERR_OR_NULL(fwu_thrd)) {\n"
                "\t\tts_err(\"Failed to create update thread:%ld\",\n"
                "\t\t\t\tPTR_ERR(fwu_thrd));\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\tts_info(\"success create fw update thread\");\n"
                "\treturn 0;\n"
                "}",
                "int goodix_do_fw_update(struct goodix_ic_config *ic_config, int mode)\n"
                "{\n"
                "\tstruct task_struct *fwu_thrd;\n"
                "\tstruct fw_update_ctrl *fwu_ctrl = &goodix_fw_update_ctrl;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!fwu_ctrl->initialized) {\n"
                "\t\tts_err(\"fw mode uninit\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (atomic_cmpxchg(&g_fw_updating, 0, 1) != 0) {\n"
                "\t\tts_err(\"fw update already in progress\");\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&fwu_ctrl->mutex);\n"
                "\tfwu_ctrl->mode = mode;\n"
                "\tfwu_ctrl->ic_config = ic_config;\n"
                "\tmutex_unlock(&fwu_ctrl->mutex);\n"
                "\tts_debug(\"fw update mode 0x%x\", mode);\n"
                "\tif (mode & UPDATE_MODE_BLOCK) {\n"
                "\t\tret = goodix_fw_update_thread(fwu_ctrl);\n"
                "\t\tts_info(\"fw update return %d\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\t/* create and run update thread */\n"
                "\tfwu_thrd = kthread_run(goodix_fw_update_thread,\n"
                "\t\t\tfwu_ctrl, \"goodix-fwu\");\n"
                "\tif (IS_ERR_OR_NULL(fwu_thrd)) {\n"
                "\t\tatomic_set(&g_fw_updating, 0);\n"
                "\t\tts_err(\"Failed to create update thread:%ld\",\n"
                "\t\t\t\tPTR_ERR(fwu_thrd));\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\tts_info(\"success create fw update thread\");\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "static int goodix_fw_update_thread(void *data)\n",
                "static atomic_t g_fw_updating = ATOMIC_INIT(0);\n"
                "\n"
                "static int goodix_fw_update_thread(void *data)\n",
            ),
            (
                "\tend = ktime_get();\n"
                "\tfwu_ctrl->spend_time = ktime_to_ms(ktime_sub(end, start));\n"
                "\n"
                "\treturn r;",
                "\tend = ktime_get();\n"
                "\tfwu_ctrl->spend_time = ktime_to_ms(ktime_sub(end, start));\n"
                "\tatomic_set(&g_fw_updating, 0);\n"
                "\n"
                "\treturn r;",
            ),
            (
                "\t\tif (goodix_fw_update_ctrl.fw_data.firmware == goodix_sysfs_fw)\n"
                "\t\t\tgoodix_fw_update_ctrl.fw_data.firmware = NULL;\n"
                "\t\tvfree(goodix_sysfs_fw->data);\n"
                "\t\tvfree(goodix_sysfs_fw);\n"
                "\t\tgoodix_sysfs_fw = NULL;",
                "\t\tif (goodix_fw_update_ctrl.fw_data.firmware == goodix_sysfs_fw)\n"
                "\t\t\tgoodix_fw_update_ctrl.fw_data.firmware = NULL;\n"
                "\t\t/* fw->data points inside the single vzalloc(sizeof(*fw) + size) block */\n"
                "\t\tvfree(goodix_sysfs_fw);\n"
                "\t\tgoodix_sysfs_fw = NULL;",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/input/touchscreen/goodix_9916/goodix_brl_hw.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_brl_hw.c",
        "/* COS17_R11_W4A_GOODIX_BRL_HW_FIX */",
        "goodix_brl_hw.c cmd/cfg/frame/cap bounds, stack zero-init, power_on rollback",
        [
            (
                "static int brl_select_spi_mode(struct goodix_ts_core *cd)\n"
                "{\n"
                "\tint ret;\n"
                "\tint i;\n"
                "\tu8 w_value = GOODIX_SPI_NORMAL_MODE_0;\n"
                "\tu8 r_value;",
                "static int brl_select_spi_mode(struct goodix_ts_core *cd) /* COS17_R11_W4A_GOODIX_BRL_HW_FIX */\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tint i;\n"
                "\tu8 w_value = GOODIX_SPI_NORMAL_MODE_0;\n"
                "\tu8 r_value = 0;",
            ),
            (
                "\t\tif (ret < 0) {\n"
                "\t\t\tts_err(\"reset_after process failed,ret=%d\", ret);\n"
                "\t\t\tgpio_direction_output(reset_gpio, 0);\n"
                "\t\t\treturn ret;\n"
                "\t\t}",
                "\t\tif (ret < 0) {\n"
                "\t\t\tts_err(\"reset_after process failed,ret=%d\", ret);\n"
                "\t\t\tgpio_direction_output(reset_gpio, 0);\n"
                "\t\t\tregulator_disable(cd->avdd);\n"
                "\t\t\tregulator_disable(cd->iovdd);\n"
                "\t\t\treturn ret;\n"
                "\t\t}",
            ),
            (
                "int brl_suspend(struct goodix_ts_core *cd)\n"
                "{\n"
                "\tstruct goodix_ts_cmd sleep_cmd;",
                "int brl_suspend(struct goodix_ts_core *cd)\n"
                "{\n"
                "\tstruct goodix_ts_cmd sleep_cmd = {0};",
            ),
            (
                "\tstruct goodix_ts_cmd cmd_ack;\n"
                "\tstruct goodix_ic_info_misc *misc = &cd->ic_info.misc;\n"
                "\tstruct goodix_ts_hw_ops *hw_ops = cd->hw_ops;\n"
                "\n"
                "\tcmd->state = 0;\n"
                "\tcmd->ack = 0;\n"
                "\tgoodix_append_checksum(&(cmd->buf[2]), cmd->len - 2,",
                "\tstruct goodix_ts_cmd cmd_ack = {0};\n"
                "\tstruct goodix_ic_info_misc *misc = &cd->ic_info.misc;\n"
                "\tstruct goodix_ts_hw_ops *hw_ops = cd->hw_ops;\n"
                "\n"
                "\tif (!cmd || cmd->len < 2 || cmd->len > MAX_CMD_BUF_LEN - 2) {\n"
                "\t\tts_err(\"invalid cmd or len:%u\", cmd ? cmd->len : 0);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tcmd->state = 0;\n"
                "\tcmd->ack = 0;\n"
                "\tgoodix_append_checksum(&(cmd->buf[2]), cmd->len - 2,",
            ),
            (
                "\tstruct goodix_ts_cmd cmd_ack;\n"
                "\tstruct goodix_ic_info_misc *misc = &cd->ic_info.misc;\n"
                "\tstruct goodix_ts_hw_ops *hw_ops = cd->hw_ops;\n"
                "\tint i, ret;",
                "\tstruct goodix_ts_cmd cmd_ack = {0};\n"
                "\tstruct goodix_ic_info_misc *misc = &cd->ic_info.misc;\n"
                "\tstruct goodix_ts_hw_ops *hw_ops = cd->hw_ops;\n"
                "\tint i, ret = -EINVAL;",
            ),
            (
                "static int brl_send_config(struct goodix_ts_core *cd, u8 *cfg, int len)\n"
                "{\n"
                "\tint ret;\n"
                "\tu8 *tmp_buf;\n"
                "\tstruct goodix_ts_cmd cfg_cmd;\n"
                "\tstruct goodix_ic_info_misc *misc = &cd->ic_info.misc;\n"
                "\tstruct goodix_ts_hw_ops *hw_ops = cd->hw_ops;\n"
                "\n"
                "\tif (len > misc->fw_buffer_max_len) {",
                "static int brl_send_config(struct goodix_ts_core *cd, u8 *cfg, int len)\n"
                "{\n"
                "\tint ret;\n"
                "\tu8 *tmp_buf;\n"
                "\tstruct goodix_ts_cmd cfg_cmd = {0};\n"
                "\tstruct goodix_ic_info_misc *misc = &cd->ic_info.misc;\n"
                "\tstruct goodix_ts_hw_ops *hw_ops = cd->hw_ops;\n"
                "\n"
                "\tif (!cfg || len <= 0 || len > misc->fw_buffer_max_len) {",
            ),
            (
                "static int brl_read_config(struct goodix_ts_core *cd, u8 *cfg, int size)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct goodix_ts_cmd cfg_cmd;",
                "static int brl_read_config(struct goodix_ts_core *cd, u8 *cfg, int size)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct goodix_ts_cmd cfg_cmd = {0};",
            ),
            (
                "\tts_info(\"pid:%s\", version->patch_pid);",
                "\tts_info(\"pid:%.8s\", version->patch_pid);",
            ),
            (
                "\t\tlength = le16_to_cpu(length);\n"
                "\t\tif (length >= GOODIX_IC_INFO_MAX_LEN) {",
                "\t\tlength = le16_to_cpu(length);\n"
                "\t\tif (length < 2 || length >= GOODIX_IC_INFO_MAX_LEN) {",
            ),
            (
                "\tint pre_read_len;\n"
                "\tu8 pre_buf[32];",
                "\tint pre_read_len;\n"
                "\tu8 pre_buf[32] = {0};",
            ),
            (
                "\tif (checksum_cmp(frame_buf, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\tts_err(\"frame head checksum error\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tframe_head = (struct frame_head *)frame_buf;\n"
                "\tif (checksum_cmp(frame_buf, frame_head->cur_frame_len, CHECKSUM_MODE_U16_LE)) {\n"
                "\t\tts_err(\"frame body checksum error\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tcur_ptr = frame_buf;\n"
                "\tcur_ptr += cd->ic_info.misc.frame_data_head_len;\n"
                "\tcur_ptr += cd->ic_info.misc.fw_attr_len;\n"
                "\tcur_ptr += cd->ic_info.misc.fw_log_len;\n"
                "\tmemcpy((u8 *)(info->buff + info->used_size), cur_ptr + 8,\n"
                "\t\t\tcd->ic_info.misc.mutual_struct_len - 8);",
                "\tif (!cd->ic_info.misc.frame_data_head_len ||\n"
                "\t    cd->ic_info.misc.frame_data_head_len > FRAME_DATA_MAX_LEN) {\n"
                "\t\tts_err(\"invalid frame head len:%u\", cd->ic_info.misc.frame_data_head_len);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tif (checksum_cmp(frame_buf, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\tts_err(\"frame head checksum error\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tframe_head = (struct frame_head *)frame_buf;\n"
                "\tif (le16_to_cpu(frame_head->cur_frame_len) < cd->ic_info.misc.frame_data_head_len ||\n"
                "\t    le16_to_cpu(frame_head->cur_frame_len) > FRAME_DATA_MAX_LEN) {\n"
                "\t\tts_err(\"invalid cur_frame_len:%u\", le16_to_cpu(frame_head->cur_frame_len));\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tif (checksum_cmp(frame_buf, le16_to_cpu(frame_head->cur_frame_len), CHECKSUM_MODE_U16_LE)) {\n"
                "\t\tts_err(\"frame body checksum error\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\t{\n"
                "\t\tsize_t off = (size_t)cd->ic_info.misc.frame_data_head_len +\n"
                "\t\t\t     cd->ic_info.misc.fw_attr_len +\n"
                "\t\t\t     cd->ic_info.misc.fw_log_len;\n"
                "\t\tsize_t mlen = cd->ic_info.misc.mutual_struct_len;\n"
                "\t\tif (mlen < 8 || off > FRAME_DATA_MAX_LEN ||\n"
                "\t\t    mlen > FRAME_DATA_MAX_LEN - off ||\n"
                "\t\t    info->used_size < 0 || info->used_size > TS_RAWDATA_BUFF_MAX ||\n"
                "\t\t    (mlen - 8) > (size_t)(TS_RAWDATA_BUFF_MAX - info->used_size) * sizeof(s16)) {\n"
                "\t\t\tts_err(\"frame mutual bounds error off:%zu mlen:%zu used:%d\",\n"
                "\t\t\t       off, mlen, info->used_size);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto exit;\n"
                "\t\t}\n"
                "\t\tcur_ptr = frame_buf + off;\n"
                "\t\tmemcpy((u8 *)(info->buff + info->used_size), cur_ptr + 8, mlen - 8);\n"
                "\t}",
            ),
            (
                "static int brld_get_cap_data(struct goodix_ts_core *cd,\n"
                "\t\tstruct ts_rawdata_info *info)\n"
                "{\n"
                "\tstruct goodix_ts_cmd temp_cmd;\n"
                "\tint tx = cd->ic_info.parm.drv_num;\n"
                "\tint rx = cd->ic_info.parm.sen_num;\n"
                "\tint size = tx * rx;\n"
                "\tint ret;\n"
                "\n"
                "\t/* disable irq & close esd */",
                "static int brld_get_cap_data(struct goodix_ts_core *cd,\n"
                "\t\tstruct ts_rawdata_info *info)\n"
                "{\n"
                "\tstruct goodix_ts_cmd temp_cmd = {0};\n"
                "\tint tx = cd->ic_info.parm.drv_num;\n"
                "\tint rx = cd->ic_info.parm.sen_num;\n"
                "\tint size = tx * rx;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!info || tx <= 0 || rx <= 0 ||\n"
                "\t    (size_t)tx * rx > (TS_RAWDATA_BUFF_MAX - 2) / 2) {\n"
                "\t\tts_err(\"invalid cap info/geometry tx:%d rx:%d\", tx, rx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* disable irq & close esd */",
            ),
            (
                "\tstruct goodix_ts_cmd temp_cmd;\n"
                "\tu32 flag_addr = cd->ic_info.misc.touch_data_addr;\n"
                "\tu32 raw_addr = cd->ic_info.misc.mutual_rawdata_addr;\n"
                "\tu32 diff_addr = cd->ic_info.misc.mutual_diffdata_addr;\n"
                "\tint tx = cd->ic_info.parm.drv_num;\n"
                "\tint rx = cd->ic_info.parm.sen_num;\n"
                "\tint size = tx * rx;\n"
                "\tu8 val;\n"
                "\n"
                "\tif (!info) {\n"
                "\t\tts_err(\"input null ptr\");\n"
                "\t\treturn -EIO;\n"
                "\t}\n"
                "\n"
                "\tif (cd->bus->ic_type == IC_TYPE_BERLIN_D)\n"
                "\t\treturn brld_get_cap_data(cd, info);",
                "\tstruct goodix_ts_cmd temp_cmd = {0};\n"
                "\tu32 flag_addr = cd->ic_info.misc.touch_data_addr;\n"
                "\tu32 raw_addr = cd->ic_info.misc.mutual_rawdata_addr;\n"
                "\tu32 diff_addr = cd->ic_info.misc.mutual_diffdata_addr;\n"
                "\tint tx = cd->ic_info.parm.drv_num;\n"
                "\tint rx = cd->ic_info.parm.sen_num;\n"
                "\tint size = tx * rx;\n"
                "\tu8 val = 0;\n"
                "\n"
                "\tif (!info) {\n"
                "\t\tts_err(\"input null ptr\");\n"
                "\t\treturn -EIO;\n"
                "\t}\n"
                "\n"
                "\tif (cd->bus->ic_type == IC_TYPE_BERLIN_D)\n"
                "\t\treturn brld_get_cap_data(cd, info);\n"
                "\n"
                "\tif (tx <= 0 || rx <= 0 ||\n"
                "\t    (size_t)tx * rx > (TS_RAWDATA_BUFF_MAX - 2) / 2) {\n"
                "\t\tts_err(\"invalid rawdata geometry tx:%d rx:%d\", tx, rx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\tif (retry < 0) {\n"
                "\t\tts_err(\"rawdata is not ready val:0x%02x, exit!\", val);\n"
                "\t\tgoto exit;\n"
                "\t}",
                "\tif (retry < 0) {\n"
                "\t\tts_err(\"rawdata is not ready val:0x%02x, exit!\", val);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}",
            ),
            (
                "static int brl_charger_on(struct goodix_ts_core *cd, bool on)\n"
                "{\n"
                "\tstruct goodix_ts_cmd cmd;",
                "static int brl_charger_on(struct goodix_ts_core *cd, bool on)\n"
                "{\n"
                "\tstruct goodix_ts_cmd cmd = {0};",
            ),
            (
                "static int brl_palm_on(struct goodix_ts_core *cd, bool on)\n"
                "{\n"
                "\tstruct goodix_ts_cmd cmd;",
                "static int brl_palm_on(struct goodix_ts_core *cd, bool on)\n"
                "{\n"
                "\tstruct goodix_ts_cmd cmd = {0};",
            ),
            (
                "static int brl_game(struct goodix_ts_core *cd, u8 data0, u8 data1, bool on)\n"
                "{\n"
                "\tstruct goodix_ts_cmd cmd;",
                "static int brl_game(struct goodix_ts_core *cd, u8 data0, u8 data1, bool on)\n"
                "{\n"
                "\tstruct goodix_ts_cmd cmd = {0};",
            ),
            (
                "static int brl_get_frame_data(struct goodix_ts_core *cd, struct ts_framedata *info)\n"
                "{\n"
                "\tstruct goodix_ts_cmd temp_cmd;\n"
                "\tu32 flag_addr = cd->ic_info.misc.frame_data_addr;\n"
                "\tstruct frame_head *frame_head;\n"
                "\tint retry = 20;\n"
                "\tint ret;\n"
                "\tu8 val;",
                "static int brl_get_frame_data(struct goodix_ts_core *cd, struct ts_framedata *info)\n"
                "{\n"
                "\tstruct goodix_ts_cmd temp_cmd = {0};\n"
                "\tu32 flag_addr = cd->ic_info.misc.frame_data_addr;\n"
                "\tstruct frame_head *frame_head;\n"
                "\tint retry = 20;\n"
                "\tint ret;\n"
                "\tu8 val = 0;",
            ),
            (
                "\tif (checksum_cmp(info->buff, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\tts_err(\"frame head checksum error\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tframe_head = (struct frame_head *)info->buff;\n"
                "\tif (checksum_cmp(info->buff, frame_head->cur_frame_len, CHECKSUM_MODE_U16_LE)) {\n"
                "\t\tts_err(\"frame body checksum error\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tinfo->used_size = frame_head->cur_frame_len;",
                "\tif (!cd->ic_info.misc.frame_data_head_len ||\n"
                "\t    cd->ic_info.misc.frame_data_head_len > FRAME_DATA_MAX_LEN) {\n"
                "\t\tts_err(\"invalid frame head len:%u\", cd->ic_info.misc.frame_data_head_len);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tif (checksum_cmp(info->buff, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\tts_err(\"frame head checksum error\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tframe_head = (struct frame_head *)info->buff;\n"
                "\tif (le16_to_cpu(frame_head->cur_frame_len) < cd->ic_info.misc.frame_data_head_len ||\n"
                "\t    le16_to_cpu(frame_head->cur_frame_len) > FRAME_DATA_MAX_LEN) {\n"
                "\t\tts_err(\"invalid cur_frame_len:%u\", le16_to_cpu(frame_head->cur_frame_len));\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tif (checksum_cmp(info->buff, le16_to_cpu(frame_head->cur_frame_len), CHECKSUM_MODE_U16_LE)) {\n"
                "\t\tts_err(\"frame body checksum error\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tinfo->used_size = le16_to_cpu(frame_head->cur_frame_len);",
            ),
            (
                "static int brl_switch_report_rate(struct goodix_ts_core *cd, bool on)\n"
                "{\n"
                "\tstruct goodix_ts_cmd cmd;",
                "static int brl_switch_report_rate(struct goodix_ts_core *cd, bool on)\n"
                "{\n"
                "\tstruct goodix_ts_cmd cmd = {0};",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/input/touchscreen/goodix_9916/goodix_brl_i2c.c (CRLF)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_brl_i2c.c",
        "/* COS17_R11_W4A_GOODIX_BRL_I2C_FIX */",
        "goodix_brl_i2c.c NULL/overflow checks and safe pdev release/remove",
        [
            (
                "\tif (likely(len < sizeof(get_buf))) {",
                "\tif (!data) /* COS17_R11_W4A_GOODIX_BRL_I2C_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (likely(len < sizeof(get_buf))) {",
            ),
            (
                "\tif (likely(len + GOODIX_REG_ADDR_SIZE < sizeof(put_buf))) {",
                "\tif (!data || len > UINT_MAX - GOODIX_REG_ADDR_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (likely(len + GOODIX_REG_ADDR_SIZE < sizeof(put_buf))) {",
            ),
            (
                "static void goodix_pdev_release(struct device *dev)\n"
                "{\n"
                "\tts_info(\"goodix pdev released\");\n"
                "\tkfree(goodix_pdev);\n"
                "}",
                "static void goodix_pdev_release(struct device *dev)\n"
                "{\n"
                "\tts_info(\"goodix pdev released\");\n"
                "\tkfree(to_platform_device(dev));\n"
                "}",
            ),
            (
                "static int goodix_i2c_remove(struct i2c_client *client)\n"
                "{\n"
                "\tplatform_device_unregister(goodix_pdev);\n"
                "\treturn 0;\n"
                "}",
                "static int goodix_i2c_remove(struct i2c_client *client)\n"
                "{\n"
                "\tif (goodix_pdev) {\n"
                "\t\tplatform_device_unregister(goodix_pdev);\n"
                "\t\tgoodix_pdev = NULL;\n"
                "\t}\n"
                "\treturn 0;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/input/touchscreen/goodix_9916/goodix_brl_spi.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_brl_spi.c",
        "/* COS17_R11_W4A_GOODIX_BRL_SPI_FIX */",
        "goodix_brl_spi.c NULL/overflow checks, panel init, safe pdev release/remove",
        [
            (
                "\trx_buf = kzalloc(SPI_READ_PREFIX_LEN + len, GFP_KERNEL); /* COS17_R2_GOODIX_SPI_OOM_FIX */",
                "\tif (!data || len > UINT_MAX - SPI_READ_PREFIX_LEN) /* COS17_R11_W4A_GOODIX_BRL_SPI_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trx_buf = kzalloc(SPI_READ_PREFIX_LEN + len, GFP_KERNEL); /* COS17_R2_GOODIX_SPI_OOM_FIX */",
            ),
            (
                "\trx_buf = kzalloc(SPI_READ_PREFIX_LEN - 1 + len, GFP_KERNEL);",
                "\tif (!data || len > UINT_MAX - (SPI_READ_PREFIX_LEN - 1))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trx_buf = kzalloc(SPI_READ_PREFIX_LEN - 1 + len, GFP_KERNEL);",
            ),
            (
                "\ttx_buf = kzalloc(SPI_WRITE_PREFIX_LEN + len, GFP_KERNEL);",
                "\tif (!data || len > UINT_MAX - SPI_WRITE_PREFIX_LEN)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttx_buf = kzalloc(SPI_WRITE_PREFIX_LEN + len, GFP_KERNEL);",
            ),
            (
                "\tstruct drm_panel *panel;",
                "\tstruct drm_panel *panel = ERR_PTR(-ENODEV);",
            ),
            (
                "static void goodix_pdev_release(struct device *dev)\n"
                "{\n"
                "\tts_info(\"goodix pdev released\");\n"
                "\tkfree(goodix_pdev);\n"
                "}",
                "static void goodix_pdev_release(struct device *dev)\n"
                "{\n"
                "\tts_info(\"goodix pdev released\");\n"
                "\tkfree(to_platform_device(dev));\n"
                "}",
            ),
            (
                "static int goodix_spi_remove(struct spi_device *spi)\n"
                "{\n"
                "\tplatform_device_unregister(goodix_pdev);\n"
                "\treturn 0;\n"
                "}",
                "static int goodix_spi_remove(struct spi_device *spi)\n"
                "{\n"
                "\tif (goodix_pdev) {\n"
                "\t\tplatform_device_unregister(goodix_pdev);\n"
                "\t\tgoodix_pdev = NULL;\n"
                "\t}\n"
                "\treturn 0;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/input/touchscreen/goodix_9916/goodix_cfg_bin.c (CRLF)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_cfg_bin.c",
        "/* COS17_R11_W4A_GOODIX_CFG_BIN_FIX */",
        "goodix_cfg_bin.c pkg offset/underflow bounds, bin_version format, NULL checks",
        [
            (
                "\t/*allocate memory for cfg packages*/\n"
                "\tcfg_bin->cfg_pkgs = kzalloc(sizeof(struct goodix_cfg_package) *\n"
                "\t\t\t\t    cfg_bin->head.pkg_num, GFP_KERNEL);\n"
                "\tif (!cfg_bin->cfg_pkgs) {\n"
                "\t\tts_err(\"cfg_pkgs, allocate memory ERROR\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\t/*get cfg_pkg's info*/\n"
                "\tfor (i = 0; i < cfg_bin->head.pkg_num; i++) {\n"
                "\t\t/*get cfg pkg length*/\n"
                "\t\tif (i == cfg_bin->head.pkg_num - 1) {\n"
                "\t\t\toffset1 = cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN] +\n"
                "\t\t\t\t(cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN + 1] << 8);\n"
                "\n"
                "\t\t\tcfg_bin->cfg_pkgs[i].pkg_len = cfg_bin->bin_data_len - offset1;\n"
                "\t\t} else {\n"
                "\t\t\toffset1 = cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN] +\n"
                "\t\t\t\t(cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN + 1] << 8);\n"
                "\n"
                "\t\t\toffset2 = cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN + 2] +\n"
                "\t\t\t\t(cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN + 3] << 8);\n"
                "\n"
                "\t\t\tif (offset2 <= offset1) {\n"
                "\t\t\t\tts_err(\"offset error,pkg:%d, offset1:%d, offset2:%d\", i, offset1, offset2);\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tcfg_bin->cfg_pkgs[i].pkg_len = offset2 - offset1;\n"
                "\t\t}",
                "\t/*allocate memory for cfg packages*/ /* COS17_R11_W4A_GOODIX_CFG_BIN_FIX */\n"
                "\tif (!cfg_bin->head.pkg_num ||\n"
                "\t    TS_CFG_BIN_HEAD_LEN + (size_t)cfg_bin->head.pkg_num * TS_CFG_OFFSET_LEN >\n"
                "\t    cfg_bin->bin_data_len) {\n"
                "\t\tts_err(\"invalid cfg pkg_num:%d len:%d\",\n"
                "\t\t       cfg_bin->head.pkg_num, cfg_bin->bin_data_len);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tcfg_bin->cfg_pkgs = kcalloc(cfg_bin->head.pkg_num,\n"
                "\t\t\t\t    sizeof(struct goodix_cfg_package), GFP_KERNEL);\n"
                "\tif (!cfg_bin->cfg_pkgs) {\n"
                "\t\tts_err(\"cfg_pkgs, allocate memory ERROR\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\t/*get cfg_pkg's info*/\n"
                "\tfor (i = 0; i < cfg_bin->head.pkg_num; i++) {\n"
                "\t\t/*get cfg pkg length*/\n"
                "\t\tif (i == cfg_bin->head.pkg_num - 1) {\n"
                "\t\t\toffset1 = cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN] +\n"
                "\t\t\t\t(cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN + 1] << 8);\n"
                "\t\t\tif (offset1 >= cfg_bin->bin_data_len ||\n"
                "\t\t\t    cfg_bin->bin_data_len - offset1 < TS_PKG_HEAD_LEN) {\n"
                "\t\t\t\tts_err(\"offset1 error,pkg:%d, offset1:%d, len:%d\",\n"
                "\t\t\t\t       i, offset1, cfg_bin->bin_data_len);\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tcfg_bin->cfg_pkgs[i].pkg_len = cfg_bin->bin_data_len - offset1;\n"
                "\t\t} else {\n"
                "\t\t\toffset1 = cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN] +\n"
                "\t\t\t\t(cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN + 1] << 8);\n"
                "\n"
                "\t\t\toffset2 = cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN + 2] +\n"
                "\t\t\t\t(cfg_bin->bin_data[TS_CFG_BIN_HEAD_LEN + i * TS_CFG_OFFSET_LEN + 3] << 8);\n"
                "\n"
                "\t\t\tif (offset2 <= offset1 || offset2 > cfg_bin->bin_data_len ||\n"
                "\t\t\t    offset2 - offset1 < TS_PKG_HEAD_LEN) {\n"
                "\t\t\t\tts_err(\"offset error,pkg:%d, offset1:%d, offset2:%d\", i, offset1, offset2);\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tcfg_bin->cfg_pkgs[i].pkg_len = offset2 - offset1;\n"
                "\t\t}",
            ),
            (
                "\tts_info(\"Driver bin info: ver %s, len %d, pkgs %d\", cfg_bin->head.bin_version,\n"
                "\t\tcfg_bin->head.bin_len, cfg_bin->head.pkg_num);\n"
                "\n"
                "\treturn 0;\n"
                "exit:\n"
                "\tkfree(cfg_bin->cfg_pkgs);\n"
                "\treturn -EINVAL;",
                "\tts_info(\"Driver bin info: ver %*ph, len %d, pkgs %d\",\n"
                "\t\t(int)sizeof(cfg_bin->head.bin_version), cfg_bin->head.bin_version,\n"
                "\t\tcfg_bin->head.bin_len, cfg_bin->head.pkg_num);\n"
                "\n"
                "\treturn 0;\n"
                "exit:\n"
                "\tkfree(cfg_bin->cfg_pkgs);\n"
                "\tcfg_bin->cfg_pkgs = NULL;\n"
                "\treturn -EINVAL;",
            ),
            (
                "\t\tcfg_len = cfg_pkg->pkg_len - TS_PKG_CONST_INFO_LEN -\n"
                "\t\t\t    TS_PKG_REG_INFO_LEN;",
                "\t\tif (cfg_pkg->pkg_len < TS_PKG_HEAD_LEN) {\n"
                "\t\t\tts_err(\"invalid cfg pkg_len:%u\", cfg_pkg->pkg_len);\n"
                "\t\t\tgoto err_out;\n"
                "\t\t}\n"
                "\t\tcfg_len = cfg_pkg->pkg_len - TS_PKG_HEAD_LEN;",
            ),
            (
                "int goodix_get_config_proc(struct goodix_ts_core *cd)\n"
                "{\n"
                "\tif (cd->hw_ops->read_version(cd, &cd->fw_version)) {",
                "int goodix_get_config_proc(struct goodix_ts_core *cd)\n"
                "{\n"
                "\tif (!cd || !cd->hw_ops || !cd->hw_ops->read_version)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (cd->hw_ops->read_version(cd, &cd->fw_version)) {",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/input/touchscreen/goodix_9916/goodix_ts_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_ts_core.c",
        "/* COS17_R11_W4A_GOODIX_CORE_FIX */",
        "goodix_ts_core.c bounds/NULL/PTR_ERR/scnprintf/debugfs/remove/probe fixes",
        [
            (
                "\t\t\tcnt += scnprintf(&buf[cnt], PAGE_SIZE - cnt,\n"
                "\t\t\t\t\"patch_pid:%s\\npatch_vid:%02x%02x%02x%02x\\n\",",
                "\t\t\tcnt += scnprintf(&buf[cnt], PAGE_SIZE - cnt, /* COS17_R11_W4A_GOODIX_CORE_FIX */\n"
                "\t\t\t\t\"patch_pid:%.8s\\npatch_vid:%02x%02x%02x%02x\\n\",",
            ),
            (
                "\tif (ret > 0) {\n"
                "\t\toffset = 0;\n"
                "\t\tfor (i = 0; i < 200; i++) { // only print 200 bytes\n"
                "\t\t\toffset += snprintf(&buf[offset], PAGE_SIZE - offset,\n"
                "\t\t\t\t\t\"%02x,\", cfg_buf[i]);\n"
                "\t\t\tif ((i + 1) % 20 == 0)\n"
                "\t\t\t\tbuf[offset++] = '\\n';\n"
                "\t\t}\n"
                "\t}",
                "\tif (ret > 0) {\n"
                "\t\tint show_len = min(ret, 200);\n"
                "\n"
                "\t\toffset = 0;\n"
                "\t\tfor (i = 0; i < show_len; i++) { /* only print up to 200 bytes */\n"
                "\t\t\toffset += scnprintf(&buf[offset], PAGE_SIZE - offset,\n"
                "\t\t\t\t\t\"%02x,\", cfg_buf[i]);\n"
                "\t\t\tif ((i + 1) % 20 == 0 && offset < PAGE_SIZE - 1)\n"
                "\t\t\t\tbuf[offset++] = '\\n';\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tif (m_size <= 1) {\n"
                "\t\tts_err(\"cfg file ERROR, valid data count:%d\", m_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\t*out_buf_len = m_size;\n"
                "\n"
                "\tfor (i = 0; i < buf_size; i++) {\n"
                "\t\tif (buf[i] != 'x' && buf[i] != 'X')\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (temp_index >= m_size) {\n"
                "\t\t\tts_err(\"exchange cfg data error, overflow,\"\n"
                "\t\t\t       \"temp_index:%d,m_size:%d\",\n"
                "\t\t\t       temp_index, m_size);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\thigh = ascii2hex(buf[i + 1]);\n"
                "\t\tlow = ascii2hex(buf[i + 2]);",
                "\tif (m_size <= 1 || m_size > GOODIX_CFG_MAX_SIZE) {\n"
                "\t\tts_err(\"cfg file ERROR, valid data count:%d\", m_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\t*out_buf_len = m_size;\n"
                "\n"
                "\tfor (i = 0; i < buf_size; i++) {\n"
                "\t\tif (buf[i] != 'x' && buf[i] != 'X')\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (i + 2 >= buf_size) {\n"
                "\t\t\tts_err(\"truncated hex byte in cfg at %d\", i);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tif (temp_index >= m_size) {\n"
                "\t\t\tts_err(\"exchange cfg data error, overflow,\"\n"
                "\t\t\t       \"temp_index:%d,m_size:%d\",\n"
                "\t\t\t       temp_index, m_size);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\thigh = ascii2hex(buf[i + 1]);\n"
                "\t\tlow = ascii2hex(buf[i + 2]);",
            ),
            (
                "\tkbuf = kstrndup(buf, count, GFP_KERNEL);\n"
                "\tif (!kbuf)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\t/* get addr */\n"
                "\tpos = kbuf + 2;",
                "\tkbuf = kstrndup(buf, count, GFP_KERNEL);\n"
                "\tif (!kbuf)\n"
                "\t\treturn -ENOMEM;\n"
                "\tif (strlen(kbuf) < 3) {\n"
                "\t\tkfree(kbuf);\n"
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\t/* get addr */\n"
                "\tpos = kbuf + 2;",
            ),
            (
                "\toffset += r;\n"
                "\tr = snprintf(&buf[offset], PAGE_SIZE - offset, \"state:%s\\n\",\n"
                "\t\t     atomic_read(&core_data->irq_enabled) ?\n"
                "\t\t     \"enabled\" : \"disabled\");\n"
                "\tif (r < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdesc = irq_to_desc(core_data->irq);\n"
                "\toffset += r;\n"
                "\tr = snprintf(&buf[offset], PAGE_SIZE - offset, \"disable-depth:%d\\n\",\n"
                "\t\t     desc->depth);\n"
                "\tif (r < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\toffset += r;\n"
                "\tr = snprintf(&buf[offset], PAGE_SIZE - offset, \"trigger-count:%zu\\n\",\n"
                "\t\tcore_data->irq_trig_cnt);\n"
                "\tif (r < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\toffset += r;\n"
                "\tr = snprintf(&buf[offset], PAGE_SIZE - offset,\n"
                "\t\t     \"echo 0/1 > irq_info to disable/enable irq\\n\");",
                "\toffset += r;\n"
                "\tr = scnprintf(&buf[offset], PAGE_SIZE - offset, \"state:%s\\n\",\n"
                "\t\t     atomic_read(&core_data->irq_enabled) ?\n"
                "\t\t     \"enabled\" : \"disabled\");\n"
                "\n"
                "\tdesc = irq_to_desc(core_data->irq);\n"
                "\toffset += r;\n"
                "\tr = scnprintf(&buf[offset], PAGE_SIZE - offset, \"disable-depth:%d\\n\",\n"
                "\t\t     desc ? desc->depth : -1);\n"
                "\n"
                "\toffset += r;\n"
                "\tr = scnprintf(&buf[offset], PAGE_SIZE - offset, \"trigger-count:%zu\\n\",\n"
                "\t\tcore_data->irq_trig_cnt);\n"
                "\n"
                "\toffset += r;\n"
                "\tr = scnprintf(&buf[offset], PAGE_SIZE - offset,\n"
                "\t\t     \"echo 0/1 > irq_info to disable/enable irq\\n\");",
            ),
            (
                "\tr = snprintf(buf, PAGE_SIZE, \"state:%s\\n\",\n"
                "\t\t\tgoodix_core_data->double_wakeup ?\n"
                "\t\t\t\"enabled\" : \"disabled\");",
                "\tif (!goodix_core_data)\n"
                "\t\treturn -ENODEV;\n"
                "\tr = scnprintf(buf, PAGE_SIZE, \"state:%s\\n\",\n"
                "\t\t\tgoodix_core_data->double_wakeup ?\n"
                "\t\t\t\"enabled\" : \"disabled\");",
            ),
            (
                "\tif (!buf || count <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (buf[0] != '0') {\n"
                "\t\tgoodix_core_data->double_wakeup = 1;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t}\n"
                "\telse {\n"
                "\t\tgoodix_core_data->double_wakeup = 0;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t}",
                "\tif (!buf || count <= 0 || !goodix_core_data || !goodix_core_data->gesture_wq)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (buf[0] != '0') {\n"
                "\t\tgoodix_core_data->double_wakeup = 1;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t} else {\n"
                "\t\tgoodix_core_data->double_wakeup = 0;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t}",
            ),
            (
                "\tr = snprintf(buf, PAGE_SIZE, \"state:%s\\n\",\n"
                "\t\t\tgoodix_core_data->aod_status ?\n"
                "\t\t\t\"enabled\" : \"disabled\");",
                "\tif (!goodix_core_data)\n"
                "\t\treturn -ENODEV;\n"
                "\tr = scnprintf(buf, PAGE_SIZE, \"state:%s\\n\",\n"
                "\t\t\tgoodix_core_data->aod_status ?\n"
                "\t\t\t\"enabled\" : \"disabled\");",
            ),
            (
                "\tif (!buf || count <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (buf[0] != '0') {\n"
                "\t\tgoodix_core_data->aod_status = 1;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t}\n"
                "\telse {\n"
                "\t\tgoodix_core_data->aod_status = 0;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t}",
                "\tif (!buf || count <= 0 || !goodix_core_data || !goodix_core_data->gesture_wq)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (buf[0] != '0') {\n"
                "\t\tgoodix_core_data->aod_status = 1;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t} else {\n"
                "\t\tgoodix_core_data->aod_status = 0;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t}",
            ),
            (
                "\tr = snprintf(buf, PAGE_SIZE, \"state:%s\\n\",\n"
                "\t\t\tgoodix_core_data->fod_status ?\n"
                "\t\t\t\"enabled\" : \"disabled\");",
                "\tif (!goodix_core_data)\n"
                "\t\treturn -ENODEV;\n"
                "\tr = scnprintf(buf, PAGE_SIZE, \"state:%s\\n\",\n"
                "\t\t\tgoodix_core_data->fod_status ?\n"
                "\t\t\t\"enabled\" : \"disabled\");",
            ),
            (
                "\tif (!buf || count <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (buf[0] != '0') {\n"
                "\t\tgoodix_core_data->fod_status = 1;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t}\n"
                "\telse {\n"
                "\t\tgoodix_core_data->fod_status = 0;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t}",
                "\tif (!buf || count <= 0 || !goodix_core_data || !goodix_core_data->gesture_wq)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (buf[0] != '0') {\n"
                "\t\tgoodix_core_data->fod_status = 1;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t} else {\n"
                "\t\tgoodix_core_data->fod_status = 0;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t}",
            ),
            (
                "\tr = snprintf(buf, PAGE_SIZE, \"touch report rate::%s\\n\",\n"
                "\t\t\tgoodix_core_data->report_rate == 240 ?\n"
                "\t\t\t\"240HZ\" : \"480HZ\");",
                "\tif (!goodix_core_data)\n"
                "\t\treturn -ENODEV;\n"
                "\tr = scnprintf(buf, PAGE_SIZE, \"touch report rate::%s\\n\",\n"
                "\t\t\tgoodix_core_data->report_rate == 240 ?\n"
                "\t\t\t\"240HZ\" : \"480HZ\");",
            ),
            (
                "\tif (!buf || count <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (buf[0] != '0') {\n"
                "\t\tgoodix_core_data->report_rate = 480;\n"
                "\t\tcore_data->hw_ops->switch_report_rate(core_data, true);\n"
                "\t} else {\n"
                "\t\tgoodix_core_data->report_rate = 240;\n"
                "\t\tcore_data->hw_ops->switch_report_rate(core_data, false);\n"
                "\t}",
                "\tif (!buf || count <= 0 || !core_data || !goodix_core_data ||\n"
                "\t    !core_data->hw_ops || !core_data->hw_ops->switch_report_rate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (buf[0] != '0') {\n"
                "\t\tgoodix_core_data->report_rate = 480;\n"
                "\t\tcore_data->hw_ops->switch_report_rate(core_data, true);\n"
                "\t} else {\n"
                "\t\tgoodix_core_data->report_rate = 240;\n"
                "\t\tcore_data->hw_ops->switch_report_rate(core_data, false);\n"
                "\t}",
            ),
            (
                "\t\tif (strlen(name_tmp) < sizeof(board_data->avdd_name))\n"
                "\t\t\tstrncpy(board_data->avdd_name,\n"
                "\t\t\t\tname_tmp, sizeof(board_data->avdd_name));\n"
                "\t\telse\n"
                "\t\t\tts_info(\"invalied avdd name length: %ld > %ld\",",
                "\t\tif (strlen(name_tmp) < sizeof(board_data->avdd_name))\n"
                "\t\t\tstrlcpy(board_data->avdd_name,\n"
                "\t\t\t\tname_tmp, sizeof(board_data->avdd_name));\n"
                "\t\telse\n"
                "\t\t\tts_info(\"invalied avdd name length: %zu > %zu\",",
            ),
            (
                "\t\tif (strlen(name_tmp) < sizeof(board_data->iovdd_name))\n"
                "\t\t\tstrncpy(board_data->iovdd_name,\n"
                "\t\t\t\tname_tmp, sizeof(board_data->iovdd_name));\n"
                "\t\telse\n"
                "\t\t\tts_info(\"invalied iovdd name length: %ld > %ld\",",
                "\t\tif (strlen(name_tmp) < sizeof(board_data->iovdd_name))\n"
                "\t\t\tstrlcpy(board_data->iovdd_name,\n"
                "\t\t\t\tname_tmp, sizeof(board_data->iovdd_name));\n"
                "\t\telse\n"
                "\t\t\tts_info(\"invalied iovdd name length: %zu > %zu\",",
            ),
            (
                "\t\tstrncpy(board_data->fw_name, name_tmp, sizeof(board_data->fw_name));\n"
                "\t} else {\n"
                "\t\tts_info(\"can't find firmware name, use default: %s\", TS_DEFAULT_FIRMWARE);\n"
                "\t\tstrncpy(board_data->fw_name, TS_DEFAULT_FIRMWARE, sizeof(board_data->fw_name));",
                "\t\tstrlcpy(board_data->fw_name, name_tmp, sizeof(board_data->fw_name));\n"
                "\t} else {\n"
                "\t\tts_info(\"can't find firmware name, use default: %s\", TS_DEFAULT_FIRMWARE);\n"
                "\t\tstrlcpy(board_data->fw_name, TS_DEFAULT_FIRMWARE, sizeof(board_data->fw_name));",
            ),
            (
                "\t\tstrncpy(board_data->cfg_bin_name, name_tmp, sizeof(board_data->cfg_bin_name));\n"
                "\t} else {\n"
                "\t\tts_info(\"can't find config name, use default: %s\", TS_DEFAULT_CFG_BIN);\n"
                "\t\tstrncpy(board_data->cfg_bin_name, TS_DEFAULT_CFG_BIN, sizeof(board_data->cfg_bin_name));",
                "\t\tstrlcpy(board_data->cfg_bin_name, name_tmp, sizeof(board_data->cfg_bin_name));\n"
                "\t} else {\n"
                "\t\tts_info(\"can't find config name, use default: %s\", TS_DEFAULT_CFG_BIN);\n"
                "\t\tstrlcpy(board_data->cfg_bin_name, TS_DEFAULT_CFG_BIN, sizeof(board_data->cfg_bin_name));",
            ),
            (
                "\t\t\tif (cd->ic_info.other.screen_max_x > cd->board_data.panel_max_x) {\n"
                "\t\t\t\t//if supported\n"
                "\t\t\t\tresolution_factor = cd->ic_info.other.screen_max_x / cd->board_data.panel_max_x;\n"
                "\t\t\t\treport_x = touch_data->coords[i].x / resolution_factor;\n"
                "\t\t\t\treport_y = touch_data->coords[i].y / resolution_factor;\n"
                "\t\t\t} else {\n"
                "\t\t\t\t//if not supported\n"
                "\t\t\t\tresolution_factor = cd->board_data.panel_max_x / cd->ic_info.other.screen_max_x;\n"
                "\t\t\t\treport_x = touch_data->coords[i].x * resolution_factor;\n"
                "\t\t\t\treport_y = touch_data->coords[i].y * resolution_factor;\n"
                "\t\t\t}",
                "\t\t\tif (!cd->board_data.panel_max_x || !cd->ic_info.other.screen_max_x) {\n"
                "\t\t\t\treport_x = touch_data->coords[i].x;\n"
                "\t\t\t\treport_y = touch_data->coords[i].y;\n"
                "\t\t\t} else if (cd->ic_info.other.screen_max_x > cd->board_data.panel_max_x) {\n"
                "\t\t\t\tresolution_factor = cd->ic_info.other.screen_max_x / cd->board_data.panel_max_x;\n"
                "\t\t\t\tif (resolution_factor <= 0)\n"
                "\t\t\t\t\tresolution_factor = 1;\n"
                "\t\t\t\treport_x = touch_data->coords[i].x / resolution_factor;\n"
                "\t\t\t\treport_y = touch_data->coords[i].y / resolution_factor;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tresolution_factor = cd->board_data.panel_max_x / cd->ic_info.other.screen_max_x;\n"
                "\t\t\t\tif (resolution_factor <= 0)\n"
                "\t\t\t\t\tresolution_factor = 1;\n"
                "\t\t\t\treport_x = touch_data->coords[i].x * resolution_factor;\n"
                "\t\t\t\treport_y = touch_data->coords[i].y * resolution_factor;\n"
                "\t\t\t}",
            ),
            (
                "\t\tif (!ext_module->funcs->irq_event)",
                "\t\tif (!ext_module->funcs || !ext_module->funcs->irq_event)",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(core_data->avdd)) {\n"
                "\t\t\tret = PTR_ERR(core_data->avdd);",
                "\t\tif (IS_ERR_OR_NULL(core_data->avdd)) {\n"
                "\t\t\tret = core_data->avdd ? PTR_ERR(core_data->avdd) : -ENODEV;",
            ),
            (
                "\tif (IS_ERR_OR_NULL(core_data->pin_sta_active)) {\n"
                "\t\tr = PTR_ERR(core_data->pin_sta_active);",
                "\tif (IS_ERR_OR_NULL(core_data->pin_sta_active)) {\n"
                "\t\tr = core_data->pin_sta_active ? PTR_ERR(core_data->pin_sta_active) : -ENODEV;",
            ),
            (
                "\tif (IS_ERR_OR_NULL(core_data->pin_sta_suspend)) {\n"
                "\t\tr = PTR_ERR(core_data->pin_sta_suspend);",
                "\tif (IS_ERR_OR_NULL(core_data->pin_sta_suspend)) {\n"
                "\t\tr = core_data->pin_sta_suspend ? PTR_ERR(core_data->pin_sta_suspend) : -ENODEV;",
            ),
            (
                " \tinput_set_abs_params(input_dev, ABS_MT_WIDTH_MAJOR,\n"
                "\t\t\t     0, 100, 0, 0);\n"
                "\tinput_set_abs_params(input_dev, ABS_MT_WIDTH_MAJOR,\n"
                "\t\t\t     0, 100, 0, 0);",
                "\tinput_set_abs_params(input_dev, ABS_MT_WIDTH_MAJOR,\n"
                "\t\t\t     0, 100, 0, 0);\n"
                "\tinput_set_abs_params(input_dev, ABS_MT_WIDTH_MINOR,\n"
                "\t\t\t     0, 100, 0, 0);",
            ),
            (
                "\tif (r < 0) {\n"
                "\t\tts_err(\"Unable to register input device\");\n"
                "\t\tinput_free_device(input_dev);\n"
                "\t\treturn r;\n"
                "\t}",
                "\tif (r < 0) {\n"
                "\t\tts_err(\"Unable to register input device\");\n"
                "\t\tinput_free_device(input_dev);\n"
                "\t\tcore_data->input_dev = NULL;\n"
                "\t\treturn r;\n"
                "\t}",
            ),
            (
                "\tif (r < 0) {\n"
                "\t\tts_err(\"Unable to register pen device\");\n"
                "\t\tinput_free_device(pen_dev);\n"
                "\t\treturn r;\n"
                "\t}",
                "\tif (r < 0) {\n"
                "\t\tts_err(\"Unable to register pen device\");\n"
                "\t\tinput_free_device(pen_dev);\n"
                "\t\tcore_data->pen_dev = NULL;\n"
                "\t\treturn r;\n"
                "\t}",
            ),
            (
                "\t\t\tif (!ext_module->funcs->before_suspend)",
                "\t\t\tif (!ext_module->funcs || !ext_module->funcs->before_suspend)",
            ),
            (
                "\t\t\tif (!ext_module->funcs->after_suspend)",
                "\t\t\tif (!ext_module->funcs || !ext_module->funcs->after_suspend)",
            ),
            (
                "\t\t\tif (!ext_module->funcs->before_resume)",
                "\t\t\tif (!ext_module->funcs || !ext_module->funcs->before_resume)",
            ),
            (
                "\t\t\tif (!ext_module->funcs->after_resume)",
                "\t\t\tif (!ext_module->funcs || !ext_module->funcs->after_resume)",
            ),
            (
                "exit:\n"
                "\tgoodix_ts_pen_dev_remove(cd);\n"
                "err_finger:\n"
                "\tgoodix_ts_input_dev_remove(cd);\n"
                "\treturn ret;",
                "exit:\n"
                "\tif (cd->event_wq) {\n"
                "\t\tdestroy_workqueue(cd->event_wq);\n"
                "\t\tcd->event_wq = NULL;\n"
                "\t}\n"
                "\tgoodix_ts_pen_dev_remove(cd);\n"
                "err_finger:\n"
                "\tgoodix_ts_input_dev_remove(cd);\n"
                "\treturn ret;",
            ),
            (
                "\tif (type >= GOODIX_MAX_CONFIG_GROUP) {",
                "\tif (type < 0 || type >= GOODIX_MAX_CONFIG_GROUP) {",
            ),
            (
                "\t\t\tcnt = scnprintf(&k_buf[0], sizeof(k_buf),\n"
                "\t\t\t\t\t\"patch_pid:%s\\n\",\n"
                "\t\t\t\t\tchip_ver.patch_pid);",
                "\t\t\tcnt = scnprintf(&k_buf[0], sizeof(k_buf),\n"
                "\t\t\t\t\t\"patch_pid:%.8s\\n\",\n"
                "\t\t\t\t\tchip_ver.patch_pid);",
            ),
            (
                "\tif (goodix_get_rawdata(&goodix_core_data->pdev->dev, info)) {",
                "\tif (!goodix_core_data || !goodix_core_data->pdev ||\n"
                "\t    goodix_get_rawdata(&goodix_core_data->pdev->dev, info)) {",
            ),
            (
                "static ssize_t goodix_selftest_write(struct file *file, const char __user *buf,\n"
                "\t\tsize_t count, loff_t *pos)\n"
                "{\n"
                "\tstruct goodix_fw_version chip_ver;",
                "static ssize_t goodix_selftest_write(struct file *file, const char __user *buf,\n"
                "\t\tsize_t count, loff_t *pos)\n"
                "{\n"
                "\tstruct goodix_fw_version chip_ver = {0};",
            ),
            (
                "\t} else if (!strncmp(\"i2c\", tmp, 3)) {\n"
                "\t\thw_ops->read_version(goodix_core_data, &chip_ver);\n"
                "\t\tif (chip_ver.sensor_id == 255)",
                "\t} else if (!strncmp(\"i2c\", tmp, 3)) {\n"
                "\t\tif (!hw_ops || !hw_ops->read_version ||\n"
                "\t\t    hw_ops->read_version(goodix_core_data, &chip_ver))\n"
                "\t\t\tretval = GTP_RESULT_FAIL;\n"
                "\t\telse if (chip_ver.sensor_id == 255)",
            ),
            (
                "    ts_info(\"%s,buf:%s,count:%u\\n\",__func__, buf, count);\n"
                "    sscanf(buf, \"%u\", &value);",
                "    if (!info || !info->input_dev || !buf)\n"
                "        return -EINVAL;\n"
                "    ts_info(\"%s,buf:%s,count:%zu\\n\", __func__, buf, count);\n"
                "    if (sscanf(buf, \"%d\", &value) != 1)\n"
                "        return -EINVAL;",
            ),
            (
                "static void goodix_set_game_work(struct work_struct *work)\n"
                "{\n"
                "\tstruct goodix_ts_hw_ops *hw_ops = goodix_core_data->hw_ops;\n"
                "\tu8 data0 = 0;\n"
                "\tu8 data1 = 0;\n"
                "\tbool on = false;\n"
                "\tu8 temp_value = 0;\n"
                "\tint ret = 0;\n"
                "\tint i = 0;\n"
                "\n"
                "\tif (goodix_core_data->work_status == TP_SLEEP) {",
                "static void goodix_set_game_work(struct work_struct *work)\n"
                "{\n"
                "\tstruct goodix_ts_hw_ops *hw_ops;\n"
                "\tu8 data0 = 0;\n"
                "\tu8 data1 = 0;\n"
                "\tbool on = false;\n"
                "\tu8 temp_value = 0;\n"
                "\tint ret = 0;\n"
                "\tint i = 0;\n"
                "\n"
                "\tif (!goodix_core_data || !goodix_core_data->hw_ops ||\n"
                "\t    !goodix_core_data->hw_ops->game)\n"
                "\t\treturn;\n"
                "\thw_ops = goodix_core_data->hw_ops;\n"
                "\tif (goodix_core_data->work_status == TP_SLEEP) {",
            ),
            (
                "\t\tcase Touch_Edge_Filter:\n"
                "\t\t\ttemp_value = xiaomi_touch_interfaces.touch_mode[Touch_Edge_Filter][SET_CUR_VALUE];\n"
                "\t\t\tdata1 &= 0x3F;\n"
                "\t\t\tdata1 |= (temp_value << 6);\n"
                "\t\tcase Touch_Expert_Mode:",
                "\t\tcase Touch_Edge_Filter:\n"
                "\t\t\ttemp_value = xiaomi_touch_interfaces.touch_mode[Touch_Edge_Filter][SET_CUR_VALUE];\n"
                "\t\t\tdata1 &= 0x3F;\n"
                "\t\t\tdata1 |= (temp_value << 6);\n"
                "\t\t\tbreak;\n"
                "\t\tcase Touch_Expert_Mode:",
            ),
            (
                "\tif (gtp_mode == Touch_Doubletap_Mode && goodix_core_data && gtp_value >= 0) {\n"
                "\t\tgoodix_core_data->double_wakeup = gtp_value;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (gtp_mode == Touch_Aod_Enable && goodix_core_data && gtp_value >= 0) {\n"
                "\t\tgoodix_core_data->aod_status = gtp_value;\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (gtp_mode ==  Touch_Fod_Enable && goodix_core_data && gtp_value >= 0) {\n"
                "\t\tgoodix_core_data->fod_status = gtp_value;\n"
                "\t\tts_info(\"Touch_Fod_Enable value [%d]\\n\",gtp_value );\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (gtp_mode ==  Touch_FodIcon_Enable && goodix_core_data && gtp_value >= 0) {\n"
                "\t\tgoodix_core_data->fod_icon_status = gtp_value;\n"
                "\t\tts_info(\"Touch_FodIcon_Enable value [%d]\\n\",gtp_value );\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (gtp_mode ==  Touch_Nonui_Mode && goodix_core_data && gtp_value >= 0) {\n"
                "\t\tgoodix_core_data->nonui_status = gtp_value;\n"
                "\t\tts_info(\"Touch_Nonui_Mode value [%d]\\n\",gtp_value );\n"
                "\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t\treturn 0;\n"
                "\t}",
                "\tif (gtp_mode == Touch_Doubletap_Mode && goodix_core_data && gtp_value >= 0) {\n"
                "\t\tgoodix_core_data->double_wakeup = gtp_value;\n"
                "\t\tif (goodix_core_data->gesture_wq)\n"
                "\t\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (gtp_mode == Touch_Aod_Enable && goodix_core_data && gtp_value >= 0) {\n"
                "\t\tgoodix_core_data->aod_status = gtp_value;\n"
                "\t\tif (goodix_core_data->gesture_wq)\n"
                "\t\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (gtp_mode ==  Touch_Fod_Enable && goodix_core_data && gtp_value >= 0) {\n"
                "\t\tgoodix_core_data->fod_status = gtp_value;\n"
                "\t\tts_info(\"Touch_Fod_Enable value [%d]\\n\",gtp_value );\n"
                "\t\tif (goodix_core_data->gesture_wq)\n"
                "\t\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (gtp_mode ==  Touch_FodIcon_Enable && goodix_core_data && gtp_value >= 0) {\n"
                "\t\tgoodix_core_data->fod_icon_status = gtp_value;\n"
                "\t\tts_info(\"Touch_FodIcon_Enable value [%d]\\n\",gtp_value );\n"
                "\t\tif (goodix_core_data->gesture_wq)\n"
                "\t\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (gtp_mode ==  Touch_Nonui_Mode && goodix_core_data && gtp_value >= 0) {\n"
                "\t\tgoodix_core_data->nonui_status = gtp_value;\n"
                "\t\tts_info(\"Touch_Nonui_Mode value [%d]\\n\",gtp_value );\n"
                "\t\tif (goodix_core_data->gesture_wq)\n"
                "\t\t\tqueue_work(goodix_core_data->gesture_wq, &goodix_core_data->gesture_work);\n"
                "\t\treturn 0;\n"
                "\t}",
            ),
            (
                "\tif (gtp_mode <= Touch_Panel_Orientation)/*power state no need call game work*/\n"
                "\t\tqueue_work(goodix_core_data->game_wq, &goodix_core_data->game_work);",
                "\tif (gtp_mode <= Touch_Panel_Orientation && goodix_core_data &&\n"
                "\t    goodix_core_data->game_wq)/*power state no need call game work*/\n"
                "\t\tqueue_work(goodix_core_data->game_wq, &goodix_core_data->game_work);",
            ),
            (
                "\tif (mode < Touch_Mode_NUM && mode >= 0)\n"
                "\t\tvalue = xiaomi_touch_interfaces.touch_mode[mode][value_type];",
                "\tif (mode < Touch_Mode_NUM && mode >= 0 &&\n"
                "\t    value_type >= 0 && value_type < VALUE_TYPE_SIZE)\n"
                "\t\tvalue = xiaomi_touch_interfaces.touch_mode[mode][value_type];",
            ),
            (
                "static int goodix_get_mode_all(int mode, int *value)\n"
                "{\n"
                "\tif (mode < Touch_Mode_NUM && mode >= 0) {",
                "static int goodix_get_mode_all(int mode, int *value)\n"
                "{\n"
                "\tif (!value)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (mode < Touch_Mode_NUM && mode >= 0) {",
            ),
            (
                "\tif (mode < Touch_Mode_NUM && mode > 0) {\n"
                "\t\txiaomi_touch_interfaces.touch_mode[mode][SET_CUR_VALUE] =\n"
                "\t\t\txiaomi_touch_interfaces.touch_mode[mode][GET_DEF_VALUE];\n"
                "\t\tqueue_work(goodix_core_data->game_wq, &goodix_core_data->game_work);\n"
                "\t} else if (mode == 0) {\n"
                "\t\tfor (i = 0; i <= Touch_Panel_Orientation; i++) {\n"
                "\t\t\tif (i == Touch_Panel_Orientation)\n"
                "\t\t\t\txiaomi_touch_interfaces.touch_mode[i][SET_CUR_VALUE] =\n"
                "\t\t\t\t\txiaomi_touch_interfaces.touch_mode[i][SET_CUR_VALUE];\n"
                "\t\t\telse {\n"
                "\t\t\t\txiaomi_touch_interfaces.touch_mode[i][SET_CUR_VALUE] =\n"
                "\t\t\t\t\txiaomi_touch_interfaces.touch_mode[i][GET_DEF_VALUE];\n"
                "\t\t\t\txiaomi_touch_interfaces.touch_mode[i][GET_CUR_VALUE] =\n"
                "\t\t\t\t\txiaomi_touch_interfaces.touch_mode[i][SET_CUR_VALUE];\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tqueue_work(goodix_core_data->game_wq, &goodix_core_data->game_work);",
                "\tif (mode < Touch_Mode_NUM && mode > 0) {\n"
                "\t\txiaomi_touch_interfaces.touch_mode[mode][SET_CUR_VALUE] =\n"
                "\t\t\txiaomi_touch_interfaces.touch_mode[mode][GET_DEF_VALUE];\n"
                "\t\tif (goodix_core_data && goodix_core_data->game_wq)\n"
                "\t\t\tqueue_work(goodix_core_data->game_wq, &goodix_core_data->game_work);\n"
                "\t} else if (mode == 0) {\n"
                "\t\tfor (i = 0; i <= Touch_Panel_Orientation; i++) {\n"
                "\t\t\tif (i != Touch_Panel_Orientation) {\n"
                "\t\t\t\txiaomi_touch_interfaces.touch_mode[i][SET_CUR_VALUE] =\n"
                "\t\t\t\t\txiaomi_touch_interfaces.touch_mode[i][GET_DEF_VALUE];\n"
                "\t\t\t\txiaomi_touch_interfaces.touch_mode[i][GET_CUR_VALUE] =\n"
                "\t\t\t\t\txiaomi_touch_interfaces.touch_mode[i][SET_CUR_VALUE];\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (goodix_core_data && goodix_core_data->game_wq)\n"
                "\t\t\tqueue_work(goodix_core_data->game_wq, &goodix_core_data->game_work);",
            ),
            (
                "\tif (ret) {\n"
                "\t\t\tts_err(\"failed parse device info form dts, %d\", ret);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tts_err(\"no valid device tree node found\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tcore_data->hw_ops = goodix_get_hw_ops();\n"
                "\tif (!core_data->hw_ops) {\n"
                "\t\tts_err(\"hw ops is NULL\");\n"
                "\t\tcore_module_prob_sate = CORE_MODULE_PROB_FAILED;\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (ret) {\n"
                "\t\t\tts_err(\"failed parse device info form dts, %d\", ret);\n"
                "\t\t\tgoodix_core_data = NULL;\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tts_err(\"no valid device tree node found\");\n"
                "\t\tgoodix_core_data = NULL;\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tcore_data->hw_ops = goodix_get_hw_ops();\n"
                "\tif (!core_data->hw_ops) {\n"
                "\t\tts_err(\"hw ops is NULL\");\n"
                "\t\tcore_module_prob_sate = CORE_MODULE_PROB_FAILED;\n"
                "\t\tgoodix_core_data = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\tcore_data->debugfs = debugfs_create_dir(\"tp_debug\", NULL);\n"
                "\tif (core_data->debugfs) {",
                "\tcore_data->debugfs = debugfs_create_dir(\"tp_debug\", NULL);\n"
                "\tif (!IS_ERR_OR_NULL(core_data->debugfs)) {",
            ),
            (
                "            if (IS_ERR(core_data->goodix_touch_dev)) {\n"
                "                ts_err(\"Failed to create device !\\n\");\n"
                "                goto err_class_create;\n"
                "            }",
                "            if (IS_ERR(core_data->goodix_touch_dev)) {\n"
                "                ts_err(\"Failed to create device !\\n\");\n"
                "                core_data->goodix_touch_dev = NULL;\n"
                "                goto err_class_create;\n"
                "            }",
            ),
            (
                "\tcore_data->pinctrl = NULL;\n"
                "\tts_err(\"goodix_ts_core failed, ret:%d\", ret);\n"
                "\treturn ret;",
                "\tcore_data->pinctrl = NULL;\n"
                "\tgoodix_core_data = NULL;\n"
                "\tts_err(\"goodix_ts_core failed, ret:%d\", ret);\n"
                "\treturn ret;",
            ),
            (
                "static int goodix_ts_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct goodix_ts_core *core_data = platform_get_drvdata(pdev);\n"
                "\tstruct goodix_ts_hw_ops *hw_ops = core_data->hw_ops;\n"
                "\tstruct goodix_ts_esd *ts_esd = &core_data->ts_esd;\n"
                "\n"
                "\tgoodix_ts_unregister_notifier(&core_data->ts_notifier);\n"
                "\tgoodix_tools_exit();\n"
                "\n"
                "\tif (core_data->init_stage >= CORE_INIT_STAGE2) {\n"
                "\t\tgesture_module_exit();\n"
                "\t\tinspect_module_exit();\n"
                "\t\thw_ops->irq_enable(core_data, false);\n"
                "\t#ifdef CONFIG_FB\n"
                "\t\tfb_unregister_client(&core_data->fb_notifier);\n"
                "\t#endif\n"
                "\t\tcore_module_prob_sate = CORE_MODULE_REMOVED;\n"
                "\t\tif (atomic_read(&core_data->ts_esd.esd_on))\n"
                "\t\t\tgoodix_ts_esd_off(core_data);\n"
                "\t\tgoodix_ts_unregister_notifier(&ts_esd->esd_notifier);\n"
                "\n"
                "\t\tgoodix_fw_update_uninit();\n"
                "\t\tgoodix_ts_input_dev_remove(core_data);\n"
                "\t\tgoodix_ts_pen_dev_remove(core_data);\n"
                "\t\tgoodix_ts_sysfs_exit(core_data);\n"
                "\t\tgoodix_ts_procfs_exit(core_data);\n"
                "\t\tgoodix_ts_power_off(core_data);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "static int goodix_ts_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct goodix_ts_core *core_data = platform_get_drvdata(pdev);\n"
                "\tstruct goodix_ts_hw_ops *hw_ops;\n"
                "\tstruct goodix_ts_esd *ts_esd;\n"
                "\n"
                "\tif (!core_data)\n"
                "\t\treturn 0;\n"
                "\thw_ops = core_data->hw_ops;\n"
                "\tts_esd = &core_data->ts_esd;\n"
                "\n"
                "\tgoodix_ts_unregister_notifier(&core_data->ts_notifier);\n"
                "\tgoodix_tools_exit();\n"
                "\n"
                "\tif (core_data->tp_lockdown_info_proc) {\n"
                "\t\tproc_remove(core_data->tp_lockdown_info_proc);\n"
                "\t\tcore_data->tp_lockdown_info_proc = NULL;\n"
                "\t}\n"
                "\tif (core_data->tp_fw_version_proc) {\n"
                "\t\tproc_remove(core_data->tp_fw_version_proc);\n"
                "\t\tcore_data->tp_fw_version_proc = NULL;\n"
                "\t}\n"
                "\tif (core_data->tp_selftest_proc) {\n"
                "\t\tproc_remove(core_data->tp_selftest_proc);\n"
                "\t\tcore_data->tp_selftest_proc = NULL;\n"
                "\t}\n"
                "#ifdef GOODIX_DEBUGFS_ENABLE\n"
                "\tif (!IS_ERR_OR_NULL(core_data->debugfs)) {\n"
                "\t\tdebugfs_remove_recursive(core_data->debugfs);\n"
                "\t\tcore_data->debugfs = NULL;\n"
                "\t}\n"
                "#endif\n"
                "\tif (core_data->goodix_touch_dev) {\n"
                "\t\tsysfs_remove_file(&core_data->goodix_touch_dev->kobj, &dev_attr_fod_test.attr);\n"
                "\t\tif (core_data->goodix_tp_class)\n"
                "\t\t\tdevice_destroy(core_data->goodix_tp_class, 0x38);\n"
                "\t\tcore_data->goodix_touch_dev = NULL;\n"
                "\t}\n"
                "#ifndef GOODIX_XIAOMI_TOUCHFEATURE\n"
                "\tif (core_data->goodix_tp_class) {\n"
                "\t\tclass_destroy(core_data->goodix_tp_class);\n"
                "\t\tcore_data->goodix_tp_class = NULL;\n"
                "\t}\n"
                "#endif\n"
                "\n"
                "\tif (core_data->init_stage >= CORE_INIT_STAGE2) {\n"
                "\t\tgesture_module_exit();\n"
                "\t\tinspect_module_exit();\n"
                "\t\tif (hw_ops && hw_ops->irq_enable)\n"
                "\t\t\thw_ops->irq_enable(core_data, false);\n"
                "\t#ifdef CONFIG_FB\n"
                "\t\tfb_unregister_client(&core_data->fb_notifier);\n"
                "\t#else\n"
                "\t\tmi_disp_unregister_client(&core_data->notifier);\n"
                "\t#endif\n"
                "\t\tpower_supply_unreg_notifier(&core_data->charger_notifier);\n"
                "\t\tcore_module_prob_sate = CORE_MODULE_REMOVED;\n"
                "\t\tif (atomic_read(&core_data->ts_esd.esd_on))\n"
                "\t\t\tgoodix_ts_esd_off(core_data);\n"
                "\t\tgoodix_ts_unregister_notifier(&ts_esd->esd_notifier);\n"
                "\n"
                "\t\tgoodix_fw_update_uninit();\n"
                "\t\tif (core_data->event_wq) {\n"
                "\t\t\tdestroy_workqueue(core_data->event_wq);\n"
                "\t\t\tcore_data->event_wq = NULL;\n"
                "\t\t}\n"
                "\t\tif (core_data->gesture_wq) {\n"
                "\t\t\tdestroy_workqueue(core_data->gesture_wq);\n"
                "\t\t\tcore_data->gesture_wq = NULL;\n"
                "\t\t}\n"
                "#ifdef GOODIX_XIAOMI_TOUCHFEATURE\n"
                "\t\tif (core_data->game_wq) {\n"
                "\t\t\tdestroy_workqueue(core_data->game_wq);\n"
                "\t\t\tcore_data->game_wq = NULL;\n"
                "\t\t}\n"
                "#endif\n"
                "\t\tgoodix_ts_input_dev_remove(core_data);\n"
                "\t\tgoodix_ts_pen_dev_remove(core_data);\n"
                "\t\tgoodix_ts_sysfs_exit(core_data);\n"
                "\t\tgoodix_ts_procfs_exit(core_data);\n"
                "\t\tgoodix_ts_power_off(core_data);\n"
                "\t}\n"
                "\tif (core_data->event_wq) {\n"
                "\t\tdestroy_workqueue(core_data->event_wq);\n"
                "\t\tcore_data->event_wq = NULL;\n"
                "\t}\n"
                "\tif (core_data->gesture_wq) {\n"
                "\t\tdestroy_workqueue(core_data->gesture_wq);\n"
                "\t\tcore_data->gesture_wq = NULL;\n"
                "\t}\n"
                "#ifdef GOODIX_XIAOMI_TOUCHFEATURE\n"
                "\tif (core_data->game_wq) {\n"
                "\t\tdestroy_workqueue(core_data->game_wq);\n"
                "\t\tcore_data->game_wq = NULL;\n"
                "\t}\n"
                "#endif\n"
                "\tgoodix_core_data = NULL;\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/input/touchscreen/goodix_9916/goodix_ts_gesture.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_ts_gesture.c",
        "/* COS17_R11_W4A_GOODIX_GESTURE_FIX */",
        "goodix_ts_gesture.c scnprintf/u8 index/rwlock/lifecycle/log fixes",
        [
            (
                "\t\tif (QUERYBIT(gsx_gesture->gesture_type, i)) {\n"
                "\t\t\tcount += scnprintf(type + count,\n"
                "\t\t\t\t\t   PAGE_SIZE, \"%02x,\", i);\n"
                "\t\t}",
                "\t\tif (QUERYBIT(gsx_gesture->gesture_type, i)) { /* COS17_R11_W4A_GOODIX_GESTURE_FIX */\n"
                "\t\t\tcount += scnprintf(type + count,\n"
                "\t\t\t\t\t   PAGE_SIZE - count, \"%02x,\", i);\n"
                "\t\t}",
            ),
            (
                "\tfor (i = 0; i < count; i++)\n"
                "\t\tgsx_gesture->gesture_type[buf[i]/8] |= (0x1 << buf[i]%8);",
                "\tfor (i = 0; i < count; i++) {\n"
                "\t\tu8 g = (u8)buf[i];\n"
                "\n"
                "\t\tgsx_gesture->gesture_type[g / 8] |= (0x1 << (g % 8));\n"
                "\t}",
            ),
            (
                "\t/* set all bit to 1 to enable all gesture wakeup */\n"
                "\tmemset(gsx_gesture->gesture_type, 0xff, GSX_GESTURE_TYPE_LEN);\n"
                "\tatomic_set(&gsx_gesture->registered, 1);",
                "\t/* set all bit to 1 to enable all gesture wakeup */\n"
                "\twrite_lock(&gsx_gesture->rwlock);\n"
                "\tmemset(gsx_gesture->gesture_type, 0xff, GSX_GESTURE_TYPE_LEN);\n"
                "\twrite_unlock(&gsx_gesture->rwlock);\n"
                "\tatomic_set(&gsx_gesture->registered, 1);",
            ),
            (
                "\tmemset(gsx_gesture->gesture_type, 0x00, GSX_GESTURE_TYPE_LEN);\n"
                "\tatomic_set(&gsx_gesture->registered, 0);",
                "\twrite_lock(&gsx_gesture->rwlock);\n"
                "\tmemset(gsx_gesture->gesture_type, 0x00, GSX_GESTURE_TYPE_LEN);\n"
                "\twrite_unlock(&gsx_gesture->rwlock);\n"
                "\tatomic_set(&gsx_gesture->registered, 0);",
            ),
            (
                "\tif (!(gs_event.event_type & EVENT_GESTURE)) {\n"
                "\t\tts_err(\"invalid event type: 0x%x\",\n"
                "\t\t\tcd->ts_event.event_type);\n"
                "\t\tgoto re_send_ges_cmd;\n"
                "\t}",
                "\tif (!(gs_event.event_type & EVENT_GESTURE)) {\n"
                "\t\tts_err(\"invalid event type: 0x%x\",\n"
                "\t\t\tgs_event.event_type);\n"
                "\t\tgoto re_send_ges_cmd;\n"
                "\t}",
            ),
            (
                "\t\t\tinput_mt_slot(cd->input_dev, gsx_gesture->fod_slot);\n"
                "\t\t\tts_info(\"fod id:%d\",fod_id);",
                "\t\t\tinput_mt_slot(cd->input_dev, gsx_gesture->fod_slot);\n"
                "\t\t\tts_info(\"fod id:%d\", gsx_gesture->fod_slot);",
            ),
            (
                "\tif (QUERYBIT(gsx_gesture->gesture_type, gs_event.gesture_type)) {\n"
                "\t\tgsx_gesture->gesture_data = gs_event.gesture_type;",
                "\t{\n"
                "\t\tbool matched;\n"
                "\n"
                "\t\tread_lock(&gsx_gesture->rwlock);\n"
                "\t\tmatched = QUERYBIT(gsx_gesture->gesture_type, gs_event.gesture_type);\n"
                "\t\tread_unlock(&gsx_gesture->rwlock);\n"
                "\t\tif (matched) {\n"
                "\t\t\twrite_lock(&gsx_gesture->rwlock);\n"
                "\t\t\tgsx_gesture->gesture_data = gs_event.gesture_type;\n"
                "\t\t\twrite_unlock(&gsx_gesture->rwlock);",
            ),
            (
                "err_out:\n"
                "\tts_err(\"gesture module init failed!\");\n"
                "\tkfree(gsx_gesture);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void gesture_module_exit(void)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tts_info(\"gesture module exit\");\n"
                "\tif (!module_initialized)\n"
                "\t\treturn;\n"
                "\n"
                "\tgoodix_gesture_enable(0);\n"
                "\n"
                "\t/* deinit sysfs */\n"
                "\tfor (i = 0; i < ARRAY_SIZE(gesture_attrs); i++)\n"
                "\t\tsysfs_remove_file(&gsx_gesture->module.kobj,\n"
                "\t\t\t\t\t&gesture_attrs[i].attr);\n"
                "\n"
                "\tkobject_put(&gsx_gesture->module.kobj);\n"
                "\tkfree(gsx_gesture);\n"
                "\tmodule_initialized = false;\n"
                "}",
                "err_out:\n"
                "\tts_err(\"gesture module init failed!\");\n"
                "\tkfree(gsx_gesture);\n"
                "\tgsx_gesture = NULL;\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void gesture_module_exit(void)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tts_info(\"gesture module exit\");\n"
                "\tif (!module_initialized || !gsx_gesture)\n"
                "\t\treturn;\n"
                "\n"
                "\tgoodix_gesture_enable(0);\n"
                "\tmodule_initialized = false;\n"
                "\n"
                "\t/* deinit sysfs */\n"
                "\tfor (i = 0; i < ARRAY_SIZE(gesture_attrs); i++)\n"
                "\t\tsysfs_remove_file(&gsx_gesture->module.kobj,\n"
                "\t\t\t\t\t&gesture_attrs[i].attr);\n"
                "\n"
                "\tkobject_put(&gsx_gesture->module.kobj);\n"
                "\tkfree(gsx_gesture);\n"
                "\tgsx_gesture = NULL;\n"
                "}",
            ),
            # Note: close the brace we opened around QUERYBIT(gsx_gesture->gesture_type, ...)
            (
                "\t\tgoto re_send_ges_cmd;\n"
                "\t} else {\n"
                "\t\tts_info(\"unsupported gesture:%x\", gs_event.gesture_type);\n"
                "\t}",
                "\t\tgoto re_send_ges_cmd;\n"
                "\t\t} else {\n"
                "\t\t\tts_info(\"unsupported gesture:%x\", gs_event.gesture_type);\n"
                "\t\t}\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/input/touchscreen/goodix_9916/goodix_ts_inspect.c
    # =========================================================================
    _apply_anchor_patch_with_bulk(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_ts_inspect.c",
        "/* COS17_R11_W4A_GOODIX_INSPECT_FIX */",
        "goodix_ts_inspect.c div-by-zero, CSV/frame/XML/strncat bounds, 113 scnprintf conversions",
        [
            (
                "static int cal_cha_to_cha_res(struct goodix_ts_test *ts_test, int v1, int v2)\n"
                "{\n"
                "\tif (ts_test->ts->bus->ic_type == IC_TYPE_BERLIN_A)",
                "static int cal_cha_to_cha_res(struct goodix_ts_test *ts_test, int v1, int v2) /* COS17_R11_W4A_GOODIX_INSPECT_FIX */\n"
                "{\n"
                "\tif (!v2)\n"
                "\t\treturn 0;\n"
                "\tif (ts_test->ts->bus->ic_type == IC_TYPE_BERLIN_A)",
            ),
            (
                "static int cal_cha_to_avdd_res(struct goodix_ts_test *ts_test, int v1, int v2)\n"
                "{\n"
                "\tif (ts_test->ts->bus->ic_type == IC_TYPE_BERLIN_A)",
                "static int cal_cha_to_avdd_res(struct goodix_ts_test *ts_test, int v1, int v2)\n"
                "{\n"
                "\tif (!v1)\n"
                "\t\treturn 0;\n"
                "\tif (ts_test->ts->bus->ic_type == IC_TYPE_BERLIN_A)",
            ),
            (
                "static int cal_cha_to_gnd_res(struct goodix_ts_test *ts_test, int v)\n"
                "{\n"
                "\tif (ts_test->ts->bus->ic_type == IC_TYPE_BERLIN_A)",
                "static int cal_cha_to_gnd_res(struct goodix_ts_test *ts_test, int v)\n"
                "{\n"
                "\tif (!v)\n"
                "\t\treturn 0;\n"
                "\tif (ts_test->ts->bus->ic_type == IC_TYPE_BERLIN_A)",
            ),
            (
                "\tif (type >= GOODIX_MAX_CONFIG_GROUP) {",
                "\tif (type < 0 || type >= GOODIX_MAX_CONFIG_GROUP) {",
            ),
            (
                "static void copy_this_line(char *dest, char *src)\n"
                "{\n"
                "\tchar *copy_from;\n"
                "\tchar *copy_to;\n"
                "\n"
                "\tcopy_from = src;\n"
                "\tcopy_to = dest;\n"
                "\tdo {\n"
                "\t\t*copy_to = *copy_from;\n"
                "\t\tcopy_from++;\n"
                "\t\tcopy_to++;\n"
                "\t} while((*copy_from != '\\n') && (*copy_from != '\\r') && (*copy_from != '\\0'));\n"
                "\t*copy_to = '\\0';\n"
                "}\n"
                "\n"
                "static int getrid_space(s8* data, s32 len)\n"
                "{\n"
                "\tu8* buf = NULL;\n"
                "\ts32 i;\n"
                "\tu32 count = 0;\n"
                "\n"
                "\tbuf = vzalloc(len + 5); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */",
                "static void copy_this_line(char *dest, char *src, size_t max_len)\n"
                "{\n"
                "\tchar *copy_from;\n"
                "\tchar *copy_to;\n"
                "\tsize_t n = 0;\n"
                "\n"
                "\tif (!dest || !src || max_len == 0)\n"
                "\t\treturn;\n"
                "\tcopy_from = src;\n"
                "\tcopy_to = dest;\n"
                "\twhile (n + 1 < max_len && *copy_from != '\\n' &&\n"
                "\t       *copy_from != '\\r' && *copy_from != '\\0') {\n"
                "\t\t*copy_to++ = *copy_from++;\n"
                "\t\tn++;\n"
                "\t}\n"
                "\t*copy_to = '\\0';\n"
                "}\n"
                "\n"
                "static int getrid_space(s8* data, s32 len)\n"
                "{\n"
                "\tu8* buf = NULL;\n"
                "\ts32 i;\n"
                "\tu32 count = 0;\n"
                "\n"
                "\tif (!data || len < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbuf = vzalloc(len + 5); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */",
            ),
            (
                "static int parse_valid_data(char *buf_start, loff_t buf_size,\n"
                "\t\tchar *ptr, s32 *data, s32 rows)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tint j = 0;\n"
                "\tchar *token = NULL;\n"
                "\tchar *tok_ptr = NULL;\n"
                "\tchar *row_data = NULL;\n"
                "\tlong temp_val;\n"
                "\n"
                "\tif (!ptr) {\n"
                "\t\tts_err(\"ptr is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (!data) {\n"
                "\t\tts_err(\"data is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trow_data = vzalloc(MAX_LINE_LEN); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */\n"
                "\tif (!row_data) {\n"
                "\t\tts_err(\"alloc bytes %d failed.\", MAX_LINE_LEN);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < rows; i++) {\n"
                "\t\tmemset(row_data, 0, MAX_LINE_LEN);\n"
                "\t\tcopy_this_line(row_data, ptr);\n"
                "\t\tgetrid_space(row_data, strlen(row_data));\n"
                "\t\ttok_ptr = row_data;\n"
                "\t\twhile ((token = strsep(&tok_ptr,\",\"))) {\n"
                "\t\t\tif (strlen(token) == 0)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tif (kstrtol(token, 0, &temp_val)) {\n"
                "\t\t\t\tvfree(row_data);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tdata[j++] = (s32)temp_val;\n"
                "\t\t}\n"
                "\t\tif (i == rows - 1)\n"
                "\t\t\tbreak;\n"
                "\t\tgoto_next_line(&ptr);\t\t\t\t//next row\n"
                "\t\tif(!ptr || (0 == strlen(ptr)) || (ptr >= (buf_start + buf_size))) {\n"
                "\t\t\tts_info(\"invalid ptr, return\");\n"
                "\t\t\tvfree(row_data);\n"
                "\t\t\trow_data = NULL;\n"
                "\t\t\treturn -EPERM;\n"
                "\t\t}        \n"
                "\t}\n"
                "\tvfree(row_data);\n"
                "\treturn j;\n"
                "}\n"
                "\n"
                "static int parse_csvfile(char *buf, size_t size, char *target_name,\n"
                "\t\ts32 *data, s32 rows, s32 col)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tchar *ptr = NULL;\n"
                "\tint read_ret;\n"
                "\n"
                "\tread_ret = size;\n"
                "\tif (read_ret > 0) {\n"
                "\t\tptr = buf;\n"
                "\t\tptr = strstr(ptr, target_name);\n"
                "\t\tif (!ptr) {\n"
                "\t\t\tts_info(\"load %s failed 1, maybe not this item\", target_name);\n"
                "\t\t\treturn -EINTR;\n"
                "\t\t}\n"
                "\n"
                "\t\tgoto_next_line(&ptr);\n"
                "\t\tif (!ptr || (0 == strlen(ptr))) {\n"
                "\t\t\tts_err(\"load %s failed 2!\", target_name);\n"
                "\t\t\treturn -EIO;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (data) {\n"
                "\t\t\tret = parse_valid_data(buf, size, ptr, data, rows);",
                "static int parse_valid_data(char *buf_start, loff_t buf_size,\n"
                "\t\tchar *ptr, s32 *data, s32 rows, s32 max_data)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tint j = 0;\n"
                "\tchar *token = NULL;\n"
                "\tchar *tok_ptr = NULL;\n"
                "\tchar *row_data = NULL;\n"
                "\tlong temp_val;\n"
                "\n"
                "\tif (!ptr || !data || rows <= 0 || max_data <= 0) {\n"
                "\t\tts_err(\"invalid parse_valid_data args\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trow_data = vzalloc(MAX_LINE_LEN); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */\n"
                "\tif (!row_data) {\n"
                "\t\tts_err(\"alloc bytes %d failed.\", MAX_LINE_LEN);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < rows && j < max_data; i++) {\n"
                "\t\tmemset(row_data, 0, MAX_LINE_LEN);\n"
                "\t\tcopy_this_line(row_data, ptr, MAX_LINE_LEN);\n"
                "\t\tif (getrid_space(row_data, strlen(row_data)) < 0) {\n"
                "\t\t\tvfree(row_data);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t\ttok_ptr = row_data;\n"
                "\t\twhile ((token = strsep(&tok_ptr, \",\"))) {\n"
                "\t\t\tif (strlen(token) == 0)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tif (j >= max_data)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tif (kstrtol(token, 0, &temp_val)) {\n"
                "\t\t\t\tvfree(row_data);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tdata[j++] = (s32)temp_val;\n"
                "\t\t}\n"
                "\t\tif (i == rows - 1 || j >= max_data)\n"
                "\t\t\tbreak;\n"
                "\t\tgoto_next_line(&ptr);\t\t\t\t//next row\n"
                "\t\tif (!ptr || (0 == strlen(ptr)) || (ptr >= (buf_start + buf_size))) {\n"
                "\t\t\tts_info(\"invalid ptr, return\");\n"
                "\t\t\tvfree(row_data);\n"
                "\t\t\trow_data = NULL;\n"
                "\t\t\treturn -EPERM;\n"
                "\t\t}\n"
                "\t}\n"
                "\tvfree(row_data);\n"
                "\treturn j;\n"
                "}\n"
                "\n"
                "static int parse_csvfile(char *buf, size_t size, char *target_name,\n"
                "\t\ts32 *data, s32 rows, s32 col)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tchar *ptr = NULL;\n"
                "\tint read_ret;\n"
                "\ts32 max_data = 0;\n"
                "\n"
                "\tif (!buf || !target_name || rows <= 0 || col <= 0 ||\n"
                "\t    check_mul_overflow(rows, col, &max_data))\n"
                "\t\treturn -EINVAL;\n"
                "\tread_ret = size;\n"
                "\tif (read_ret > 0) {\n"
                "\t\tptr = buf;\n"
                "\t\tptr = strstr(ptr, target_name);\n"
                "\t\tif (!ptr) {\n"
                "\t\t\tts_info(\"load %s failed 1, maybe not this item\", target_name);\n"
                "\t\t\treturn -EINTR;\n"
                "\t\t}\n"
                "\n"
                "\t\tgoto_next_line(&ptr);\n"
                "\t\tif (!ptr || (0 == strlen(ptr))) {\n"
                "\t\t\tts_err(\"load %s failed 2!\", target_name);\n"
                "\t\t\treturn -EIO;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (data) {\n"
                "\t\t\tret = parse_valid_data(buf, size, ptr, data, rows, max_data);",
            ),
            (
                "\tsprintf(limit_file, \"%s_test_limits_%d.csv\", GOODIX_TEST_FILE_NAME,\n"
                "\t\t\tts_core->fw_version.sensor_id);",
                "\tif (tx == 0 || rx == 0 || tx > MAX_DRV_NUM || rx > MAX_SEN_NUM) {\n"
                "\t\tts_err(\"invalid drv/sen num tx:%u rx:%u\", tx, rx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tscnprintf(limit_file, sizeof(limit_file), \"%s_test_limits_%d.csv\",\n"
                "\t\t  GOODIX_TEST_FILE_NAME, ts_core->fw_version.sensor_id);",
            ),
            (
                "\t/* obtain short_params */\n"
                "\tret = parse_csvfile(temp_buf, firmware->size, CSV_TP_SHORT_THRESHOLD,\n"
                "\t\t\t(s32 *)data_buf, 1, 7);\n"
                "\tif (ret < 0) {",
                "\t/* obtain short_params */\n"
                "\tret = parse_csvfile(temp_buf, firmware->size, CSV_TP_SHORT_THRESHOLD,\n"
                "\t\t\t(s32 *)data_buf, 1, 7);\n"
                "\tif (ret < 7) {",
            ),
            (
                "\tif (cfg->len > 0) {\n"
                "\t\tts_info(\"Test config exists and send it\");\n"
                "\t\tret = ts_test->ts->hw_ops->send_config(ts_test->ts, cfg->data, cfg->len);",
                "\tif (cfg->len > 0 && ts_test->ts->hw_ops && ts_test->ts->hw_ops->send_config) {\n"
                "\t\tts_info(\"Test config exists and send it\");\n"
                "\t\tret = ts_test->ts->hw_ops->send_config(ts_test->ts, cfg->data, cfg->len);",
            ),
            (
                "\tstruct goodix_ts_cmd tmp_cmd;\n"
                "\tstruct goodix_fw_version fw_ver;\n"
                "\tint ret;\n"
                "\tint retry = 3;\n"
                "\tint resend = 3;\n"
                "\tu8 status;",
                "\tstruct goodix_ts_cmd tmp_cmd = {0};\n"
                "\tstruct goodix_fw_version fw_ver = {0};\n"
                "\tint ret;\n"
                "\tint retry = 3;\n"
                "\tint resend = 3;\n"
                "\tu8 status = 0;",
            ),
            (
                "\t\t\t\tts_info(\"patch ID dismatch %s != %s\", fw_ver.patch_pid, TEST_FW_PID);",
                "\t\t\t\tts_info(\"patch ID dismatch %.8s != %s\", fw_ver.patch_pid, TEST_FW_PID);",
            ),
            (
                "\tcmd->state = 0;\n"
                "\tcmd->ack = 0;\n"
                "\tgoodix_append_checksum(&(cmd->buf[2]), cmd->len - 2,\n"
                "\t\t\tCHECKSUM_MODE_U8_LE);",
                "\tif (!cmd || cmd->len < 2 || cmd->len > MAX_CMD_BUF_LEN - 2)\n"
                "\t\treturn -EINVAL;\n"
                "\tcmd->state = 0;\n"
                "\tcmd->ack = 0;\n"
                "\tgoodix_append_checksum(&(cmd->buf[2]), cmd->len - 2,\n"
                "\t\t\tCHECKSUM_MODE_U8_LE);",
            ),
            (
                "\tu8 status;\n"
                "\tint ic_type = ts_test->ts->bus->ic_type;\n"
                "\tstruct goodix_ts_cmd test_parm_cmd;",
                "\tu8 status = 0;\n"
                "\tint ic_type = ts_test->ts->bus->ic_type;\n"
                "\tstruct goodix_ts_cmd test_parm_cmd = {0};",
            ),
            (
                "static int goodix_cap_test_prepare(struct goodix_ts_test *ts_test)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct goodix_ts_cmd temp_cmd;",
                "static int goodix_cap_test_prepare(struct goodix_ts_test *ts_test)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct goodix_ts_cmd temp_cmd = {0};",
            ),
            (
                "\tu32 data_size = sen_num * drv_num;\n"
                "\tu32 data_addr = ts_test->test_params.rawdata_addr;\n"
                "\tu32 flag_addr = ts_test->ts->ic_info.misc.touch_data_addr;\n"
                "\n"
                "\tif (ts_test->ts->bus->ic_type == IC_TYPE_BERLIN_D)\n"
                "\t\tflag_addr = ts_test->ts->ic_info.misc.frame_data_addr;",
                "\tu32 data_size = sen_num * drv_num;\n"
                "\tu32 data_addr = ts_test->test_params.rawdata_addr;\n"
                "\tu32 flag_addr = ts_test->ts->ic_info.misc.touch_data_addr;\n"
                "\n"
                "\tif (!sen_num || !drv_num || data_size > ARRAY_SIZE(ts_test->rawdata[0].data))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (ts_test->ts->bus->ic_type == IC_TYPE_BERLIN_D)\n"
                "\t\tflag_addr = ts_test->ts->ic_info.misc.frame_data_addr;",
            ),
            (
                "\t\t\tif (checksum_cmp(frame_buf, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\t\t\tts_err(\"frame head checksum error\");\n"
                "\t\t\t\treturn -EINVAL; \n"
                "\t\t\t}\n"
                "\t\t\tframe_head = (struct frame_head *)frame_buf;\n"
                "\t\t\tif (checksum_cmp(frame_buf, frame_head->cur_frame_len, CHECKSUM_MODE_U16_LE)) {\n"
                "\t\t\t\tts_err(\"frame body checksum error\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tcur_ptr = frame_buf;\n"
                "\t\t\tcur_ptr += cd->ic_info.misc.frame_data_head_len;\n"
                "\t\t\tcur_ptr += cd->ic_info.misc.fw_attr_len;\n"
                "\t\t\tcur_ptr += cd->ic_info.misc.fw_log_len;\n"
                "\t\t\tmemcpy((u8 *)ts_test->rawdata[i].data, cur_ptr + 8,\n"
                "\t\t\t\t\tdata_size * 2);",
                "\t\t\tif (!cd->ic_info.misc.frame_data_head_len ||\n"
                "\t\t\t    cd->ic_info.misc.frame_data_head_len > FRAME_DATA_MAX_LEN ||\n"
                "\t\t\t    checksum_cmp(frame_buf, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\t\t\tts_err(\"frame head checksum error\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tframe_head = (struct frame_head *)frame_buf;\n"
                "\t\t\tif (le16_to_cpu(frame_head->cur_frame_len) < cd->ic_info.misc.frame_data_head_len ||\n"
                "\t\t\t    le16_to_cpu(frame_head->cur_frame_len) > FRAME_DATA_MAX_LEN ||\n"
                "\t\t\t    checksum_cmp(frame_buf, le16_to_cpu(frame_head->cur_frame_len), CHECKSUM_MODE_U16_LE)) {\n"
                "\t\t\t\tts_err(\"frame body checksum error\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\t{\n"
                "\t\t\t\tsize_t off = (size_t)cd->ic_info.misc.frame_data_head_len +\n"
                "\t\t\t\t\t     cd->ic_info.misc.fw_attr_len +\n"
                "\t\t\t\t\t     cd->ic_info.misc.fw_log_len + 8;\n"
                "\t\t\t\tif (off > FRAME_DATA_MAX_LEN || (size_t)data_size * 2 > FRAME_DATA_MAX_LEN - off)\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\tcur_ptr = frame_buf + off;\n"
                "\t\t\t\tmemcpy((u8 *)ts_test->rawdata[i].data, cur_ptr, data_size * 2);\n"
                "\t\t\t}",
            ),
            (
                "\tfor (i = 0; i < TOTAL_FRAME_NUM; i++) {\n"
                "\t\tdata_size = ts_test->rawdata[i].size;\n"
                "\t\tif (data_size == 0)\n"
                "\t\t\tcontinue;\n"
                "\t\tfor (j = 0; j < data_size; j++) {",
                "\tif (tx <= 0)\n"
                "\t\treturn;\n"
                "\tfor (i = 0; i < TOTAL_FRAME_NUM; i++) {\n"
                "\t\tdata_size = ts_test->rawdata[i].size;\n"
                "\t\tif (data_size == 0 || data_size > ARRAY_SIZE(ts_test->rawdata[i].data) ||\n"
                "\t\t    data_size > ARRAY_SIZE(ts_test->accord_arr[i].data))\n"
                "\t\t\tcontinue;\n"
                "\t\tfor (j = 0; j < data_size; j++) {",
            ),
            (
                "\t\t\tts_test->accord_arr[i].data[j] = max_val * 1000 / raw;",
                "\t\t\tts_test->accord_arr[i].data[j] = raw ? (max_val * 1000 / raw) : 0;",
            ),
            (
                "\tif (cd->bus->ic_type == IC_TYPE_BERLIN_D) {\n"
                "\t\tret = ts_test_read(ts_test, flag_addr, frame_buf, FRAME_DATA_MAX_LEN);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n"
                "\t\tif (checksum_cmp(frame_buf, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\t\tts_err(\"frame head checksum error\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tframe_head = (struct frame_head *)frame_buf;\n"
                "\t\tif (checksum_cmp(frame_buf, frame_head->cur_frame_len, CHECKSUM_MODE_U16_LE)) {\n"
                "\t\t\tts_err(\"frame body checksum error\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tcur_ptr = frame_buf;\n"
                "\t\tcur_ptr += cd->ic_info.misc.frame_data_head_len;\n"
                "\t\tcur_ptr += cd->ic_info.misc.fw_attr_len;\n"
                "\t\tcur_ptr += cd->ic_info.misc.fw_log_len;\n"
                "\t\tcur_ptr += cd->ic_info.misc.mutual_struct_len;\n"
                "\t\tmemcpy((u8 *)ts_test->self_rawdata.data, cur_ptr + 10,\n"
                "\t\t\t\tdata_size * 2);",
                "\tif (data_size > ARRAY_SIZE(ts_test->self_rawdata.data))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (cd->bus->ic_type == IC_TYPE_BERLIN_D) {\n"
                "\t\tret = ts_test_read(ts_test, flag_addr, frame_buf, FRAME_DATA_MAX_LEN);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n"
                "\t\tif (!cd->ic_info.misc.frame_data_head_len ||\n"
                "\t\t    cd->ic_info.misc.frame_data_head_len > FRAME_DATA_MAX_LEN ||\n"
                "\t\t    checksum_cmp(frame_buf, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\t\tts_err(\"frame head checksum error\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tframe_head = (struct frame_head *)frame_buf;\n"
                "\t\tif (le16_to_cpu(frame_head->cur_frame_len) < cd->ic_info.misc.frame_data_head_len ||\n"
                "\t\t    le16_to_cpu(frame_head->cur_frame_len) > FRAME_DATA_MAX_LEN ||\n"
                "\t\t    checksum_cmp(frame_buf, le16_to_cpu(frame_head->cur_frame_len), CHECKSUM_MODE_U16_LE)) {\n"
                "\t\t\tts_err(\"frame body checksum error\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\t{\n"
                "\t\t\tsize_t off = (size_t)cd->ic_info.misc.frame_data_head_len +\n"
                "\t\t\t\t     cd->ic_info.misc.fw_attr_len +\n"
                "\t\t\t\t     cd->ic_info.misc.fw_log_len +\n"
                "\t\t\t\t     cd->ic_info.misc.mutual_struct_len + 10;\n"
                "\t\t\tif (off > FRAME_DATA_MAX_LEN || (size_t)data_size * 2 > FRAME_DATA_MAX_LEN - off)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tcur_ptr = frame_buf + off;\n"
                "\t\t\tmemcpy((u8 *)ts_test->self_rawdata.data, cur_ptr, data_size * 2);\n"
                "\t\t}",
            ),
            (
                "\tstruct goodix_ts_cmd temp_cmd;\n"
                "\tstruct goodix_ts_core *cd = ts_test->ts;\n"
                "\tu32 sen_num = ts_test->test_params.sen_num;\n"
                "\tu32 drv_num = ts_test->test_params.drv_num;\n"
                "\tu32 data_size = sen_num * drv_num;\n"
                "\tu32 data_addr = ts_test->test_params.noisedata_addr;\n"
                "\tu32 flag_addr = ts_test->ts->ic_info.misc.touch_data_addr;\n"
                "\n"
                "\tif (cd->bus->ic_type == IC_TYPE_BERLIN_D) {",
                "\tstruct goodix_ts_cmd temp_cmd = {0};\n"
                "\tstruct goodix_ts_core *cd = ts_test->ts;\n"
                "\tu32 sen_num = ts_test->test_params.sen_num;\n"
                "\tu32 drv_num = ts_test->test_params.drv_num;\n"
                "\tu32 data_size = sen_num * drv_num;\n"
                "\tu32 data_addr = ts_test->test_params.noisedata_addr;\n"
                "\tu32 flag_addr = ts_test->ts->ic_info.misc.touch_data_addr;\n"
                "\n"
                "\tif (!sen_num || !drv_num || data_size > ARRAY_SIZE(ts_test->noisedata[0].data))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (cd->bus->ic_type == IC_TYPE_BERLIN_D) {",
            ),
            (
                "\t\t\tif (checksum_cmp(frame_buf, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\t\t\tts_err(\"frame head checksum error\");\n"
                "\t\t\t\treturn -EINVAL; \n"
                "\t\t\t}\n"
                "\t\t\tframe_head = (struct frame_head *)frame_buf;\n"
                "\t\t\tif (checksum_cmp(frame_buf, frame_head->cur_frame_len, CHECKSUM_MODE_U16_LE)) {\n"
                "\t\t\t\tts_err(\"frame body checksum error\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tcur_ptr = frame_buf;\n"
                "\t\t\tcur_ptr += cd->ic_info.misc.frame_data_head_len;\n"
                "\t\t\tcur_ptr += cd->ic_info.misc.fw_attr_len;\n"
                "\t\t\tcur_ptr += cd->ic_info.misc.fw_log_len;\n"
                "\t\t\tmemcpy((u8 *)ts_test->noisedata[cnt].data, cur_ptr + 8,\n"
                "\t\t\t\t\tdata_size * 2);",
                "\t\t\tif (!cd->ic_info.misc.frame_data_head_len ||\n"
                "\t\t\t    cd->ic_info.misc.frame_data_head_len > FRAME_DATA_MAX_LEN ||\n"
                "\t\t\t    checksum_cmp(frame_buf, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\t\t\tts_err(\"frame head checksum error\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tframe_head = (struct frame_head *)frame_buf;\n"
                "\t\t\tif (le16_to_cpu(frame_head->cur_frame_len) < cd->ic_info.misc.frame_data_head_len ||\n"
                "\t\t\t    le16_to_cpu(frame_head->cur_frame_len) > FRAME_DATA_MAX_LEN ||\n"
                "\t\t\t    checksum_cmp(frame_buf, le16_to_cpu(frame_head->cur_frame_len), CHECKSUM_MODE_U16_LE)) {\n"
                "\t\t\t\tts_err(\"frame body checksum error\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\t{\n"
                "\t\t\t\tsize_t off = (size_t)cd->ic_info.misc.frame_data_head_len +\n"
                "\t\t\t\t\t     cd->ic_info.misc.fw_attr_len +\n"
                "\t\t\t\t\t     cd->ic_info.misc.fw_log_len + 8;\n"
                "\t\t\t\tif (off > FRAME_DATA_MAX_LEN || (size_t)data_size * 2 > FRAME_DATA_MAX_LEN - off)\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\tcur_ptr = frame_buf + off;\n"
                "\t\t\t\tmemcpy((u8 *)ts_test->noisedata[cnt].data, cur_ptr, data_size * 2);\n"
                "\t\t\t}",
            ),
            (
                "\tif (cd->bus->ic_type == IC_TYPE_BERLIN_D) {\n"
                "\t\tret = ts_test_read(ts_test, flag_addr, frame_buf, FRAME_DATA_MAX_LEN);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n"
                "\t\tif (checksum_cmp(frame_buf, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\t\tts_err(\"frame head checksum error\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tframe_head = (struct frame_head *)frame_buf;\n"
                "\t\tif (checksum_cmp(frame_buf, frame_head->cur_frame_len, CHECKSUM_MODE_U16_LE)) {\n"
                "\t\t\tts_err(\"frame body checksum error\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tcur_ptr = frame_buf;\n"
                "\t\tcur_ptr += cd->ic_info.misc.frame_data_head_len;\n"
                "\t\tcur_ptr += cd->ic_info.misc.fw_attr_len;\n"
                "\t\tcur_ptr += cd->ic_info.misc.fw_log_len;\n"
                "\t\tcur_ptr += cd->ic_info.misc.mutual_struct_len;\n"
                "\t\tmemcpy((u8 *)ts_test->self_noisedata.data, cur_ptr + 10,\n"
                "\t\t\t\tdata_size * 2);",
                "\tif (data_size > ARRAY_SIZE(ts_test->self_noisedata.data))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (cd->bus->ic_type == IC_TYPE_BERLIN_D) {\n"
                "\t\tret = ts_test_read(ts_test, flag_addr, frame_buf, FRAME_DATA_MAX_LEN);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n"
                "\t\tif (!cd->ic_info.misc.frame_data_head_len ||\n"
                "\t\t    cd->ic_info.misc.frame_data_head_len > FRAME_DATA_MAX_LEN ||\n"
                "\t\t    checksum_cmp(frame_buf, cd->ic_info.misc.frame_data_head_len, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\t\tts_err(\"frame head checksum error\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tframe_head = (struct frame_head *)frame_buf;\n"
                "\t\tif (le16_to_cpu(frame_head->cur_frame_len) < cd->ic_info.misc.frame_data_head_len ||\n"
                "\t\t    le16_to_cpu(frame_head->cur_frame_len) > FRAME_DATA_MAX_LEN ||\n"
                "\t\t    checksum_cmp(frame_buf, le16_to_cpu(frame_head->cur_frame_len), CHECKSUM_MODE_U16_LE)) {\n"
                "\t\t\tts_err(\"frame body checksum error\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\t{\n"
                "\t\t\tsize_t off = (size_t)cd->ic_info.misc.frame_data_head_len +\n"
                "\t\t\t\t     cd->ic_info.misc.fw_attr_len +\n"
                "\t\t\t\t     cd->ic_info.misc.fw_log_len +\n"
                "\t\t\t\t     cd->ic_info.misc.mutual_struct_len + 10;\n"
                "\t\t\tif (off > FRAME_DATA_MAX_LEN || (size_t)data_size * 2 > FRAME_DATA_MAX_LEN - off)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tcur_ptr = frame_buf + off;\n"
                "\t\t\tmemcpy((u8 *)ts_test->self_noisedata.data, cur_ptr, data_size * 2);\n"
                "\t\t}",
            ),
            (
                "char *goodix_strncat(char *dest, char *src, size_t dest_size)\n"
                "{\n"
                "\tsize_t dest_len = 0;\n"
                "\n"
                "\tdest_len = strnlen(dest, dest_size);\n"
                "\treturn strncat(&dest[dest_len], src, dest_size - dest_len - 1);\n"
                "}",
                "char *goodix_strncat(char *dest, char *src, size_t dest_size)\n"
                "{\n"
                "\tsize_t dest_len = 0;\n"
                "\n"
                "\tif (!dest || !src || dest_size == 0)\n"
                "\t\treturn dest;\n"
                "\tdest_len = strnlen(dest, dest_size);\n"
                "\tif (dest_len >= dest_size - 1)\n"
                "\t\treturn dest;\n"
                "\treturn strncat(&dest[dest_len], src, dest_size - dest_len - 1);\n"
                "}",
            ),
            (
                "\tmin = data[0];\n"
                "\tmax = data[0];\n"
                "\tfor (i = 0; i < data_size; i++) {",
                "\tif (!data || !stat_result || data_size == 0)\n"
                "\t\treturn;\n"
                "\tmin = data[0];\n"
                "\tmax = data[0];\n"
                "\tfor (i = 0; i < data_size; i++) {",
            ),
            (
                "\t\tts_err(\"input parameter is illegva:data_size=%ld, res_size=%ld\",",
                "\t\tts_err(\"input parameter is illegva:data_size=%zu, res_size=%zu\",",
            ),
            (
                "\tif (cfg->len <= 0) {",
                "\tif (cfg->len <= 0 || cfg->len > GOODIX_CFG_MAX_SIZE) {",
            ),
            (
                "\tbytes += sprintf(&data[bytes], \"<DeviceType>GT%s</DeviceType>\\n\",\n"
                "\t\t\tts->fw_version.patch_pid);",
                "\tbytes += scnprintf(&data[bytes], MAX_DATA_BUFFER - bytes, \"<DeviceType>GT%.8s</DeviceType>\\n\",\n"
                "\t\t\tts->fw_version.patch_pid);",
            ),
            (
                "static int goodix_save_limits(struct goodix_ts_test *ts_test,\n"
                "\t\tstruct file *fp)\n"
                "{\n"
                "\tint ret;\n"
                "\tint i;\n"
                "\tint bytes = 0;\n"
                "\tchar *data = NULL;\n"
                "\tint tx = ts_test->test_params.drv_num;\n"
                "\tint rx = ts_test->test_params.sen_num;\n"
                "\tint chn1;\n"
                "\tint chn2;\n"
                "\tint r;\n"
                "\n"
                "\tdata = vzalloc(MAX_DATA_BUFFER); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */",
                "static int goodix_save_limits(struct goodix_ts_test *ts_test,\n"
                "\t\tstruct file *fp)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tint i;\n"
                "\tint bytes = 0;\n"
                "\tchar *data = NULL;\n"
                "\tint tx = ts_test->test_params.drv_num;\n"
                "\tint rx = ts_test->test_params.sen_num;\n"
                "\tint chn1;\n"
                "\tint chn2;\n"
                "\tint r;\n"
                "\n"
                "\tif (tx <= 0 || rx <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdata = vzalloc(MAX_DATA_BUFFER); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */",
            ),
            (
                "static int goodix_save_rawdata(struct goodix_ts_test *ts_test,\n"
                "\t\tstruct file *fp)\n"
                "{\n"
                "\tint i;\n"
                "\tint j;\n"
                "\tint ret;\n"
                "\tint bytes = 0;\n"
                "\ts16 stat_result[3];\n"
                "\tchar *data = NULL;\n"
                "\tint tx = ts_test->test_params.drv_num;\n"
                "\tint rx = ts_test->test_params.sen_num;\n"
                "\tint len = tx * rx;\n"
                "\n"
                "\tdata = vzalloc(MAX_DATA_BUFFER); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */",
                "static int goodix_save_rawdata(struct goodix_ts_test *ts_test,\n"
                "\t\tstruct file *fp)\n"
                "{\n"
                "\tint i;\n"
                "\tint j;\n"
                "\tint ret = 0;\n"
                "\tint bytes = 0;\n"
                "\ts16 stat_result[3] = {0};\n"
                "\tchar *data = NULL;\n"
                "\tint tx = ts_test->test_params.drv_num;\n"
                "\tint rx = ts_test->test_params.sen_num;\n"
                "\tint len = tx * rx;\n"
                "\n"
                "\tif (tx <= 0 || rx <= 0 || len <= 0 || len > ARRAY_SIZE(ts_test->rawdata[0].data))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdata = vzalloc(MAX_DATA_BUFFER); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */",
            ),
            (
                "\tint tx = ts_test->test_params.drv_num;\n"
                "\tint rx = ts_test->test_params.sen_num;\n"
                "\tint len = tx * rx;\n"
                "\n"
                "\tdata = vzalloc(MAX_DATA_BUFFER); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */\n"
                "\tif (!data) {\n"
                "\t\tts_err(\"alloc memory failed for \");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tbytes += sprintf(&data[bytes], \"<DiffDataRecord>\\n\");",
                "\tint tx = ts_test->test_params.drv_num;\n"
                "\tint rx = ts_test->test_params.sen_num;\n"
                "\tint len = tx * rx;\n"
                "\n"
                "\tif (tx <= 0 || rx <= 0 || len <= 0 || len > ARRAY_SIZE(ts_test->noisedata[0].data))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdata = vzalloc(MAX_DATA_BUFFER); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */\n"
                "\tif (!data) {\n"
                "\t\tts_err(\"alloc memory failed for \");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tbytes += scnprintf(&data[bytes], MAX_DATA_BUFFER - bytes, \"<DiffDataRecord>\\n\");",
            ),
            (
                "\tint tx = ts_test->test_params.drv_num;\n"
                "\n"
                "\tdata = vzalloc(MAX_DATA_BUFFER); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */",
                "\tint tx = ts_test->test_params.drv_num;\n"
                "\n"
                "\tif (!src_data || !title || tx <= 0 || len <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdata = vzalloc(MAX_DATA_BUFFER); /* COS17_GOODIX_VZALLOC_FIX */ /* COS17_GOODIX_VZALLOC_ALL_FIX */",
            ),
            (
                "\t/* save rawdata to info->buff, only one frame */\n"
                "\tif (ts_test->rawdata[0].size) {\n"
                "\t\tfor (i = 0; i < ts_test->rawdata[0].size; i++)\n"
                "\t\t\tinfo->buff[info->used_size + i] = ts_test->rawdata[0].data[i];\n"
                "\t\tinfo->used_size += ts_test->rawdata[0].size;\n"
                "\t}\n"
                "\n"
                "\t/* save noisedata to info->buff */\n"
                "\tif (ts_test->noisedata[0].size) {\n"
                "\t\tfor (i = 0; i < ts_test->noisedata[0].size; i++)\n"
                "\t\t\tinfo->buff[info->used_size + i] = ts_test->noisedata[0].data[i];\n"
                "\t\tinfo->used_size += ts_test->noisedata[0].size;\n"
                "\t}\n"
                "\n"
                "\t/* save self_noisedata to info->buff */\n"
                "\tif (ts_test->self_noisedata.size) {\n"
                "\t\tfor (i = 0; i < ts_test->self_noisedata.size; i++)\n"
                "\t\t\tinfo->buff[info->used_size + i] = ts_test->self_noisedata.data[i];\n"
                "\t\tinfo->used_size += ts_test->self_noisedata.size;\n"
                "\t}\n"
                "\n"
                "\t/* save self_rawdata to info->buff */\n"
                "\tif (ts_test->self_rawdata.size) {\n"
                "\t\tfor (i = 0; i < ts_test->self_rawdata.size; i++)\n"
                "\t\t\tinfo->buff[info->used_size + i] = ts_test->self_rawdata.data[i];\n"
                "\t\tinfo->used_size += ts_test->self_rawdata.size;\n"
                "\t}",
                "\t/* save rawdata to info->buff, only one frame */\n"
                "\tif (ts_test->rawdata[0].size > 0 &&\n"
                "\t    ts_test->rawdata[0].size <= ARRAY_SIZE(ts_test->rawdata[0].data)) {\n"
                "\t\tint n = min_t(int, ts_test->rawdata[0].size, TS_RAWDATA_BUFF_MAX - info->used_size);\n"
                "\n"
                "\t\tfor (i = 0; i < n; i++)\n"
                "\t\t\tinfo->buff[info->used_size + i] = ts_test->rawdata[0].data[i];\n"
                "\t\tinfo->used_size += n;\n"
                "\t}\n"
                "\n"
                "\t/* save noisedata to info->buff */\n"
                "\tif (ts_test->noisedata[0].size > 0 &&\n"
                "\t    ts_test->noisedata[0].size <= ARRAY_SIZE(ts_test->noisedata[0].data)) {\n"
                "\t\tint n = min_t(int, ts_test->noisedata[0].size, TS_RAWDATA_BUFF_MAX - info->used_size);\n"
                "\n"
                "\t\tfor (i = 0; i < n; i++)\n"
                "\t\t\tinfo->buff[info->used_size + i] = ts_test->noisedata[0].data[i];\n"
                "\t\tinfo->used_size += n;\n"
                "\t}\n"
                "\n"
                "\t/* save self_noisedata to info->buff */\n"
                "\tif (ts_test->self_noisedata.size > 0 &&\n"
                "\t    ts_test->self_noisedata.size <= ARRAY_SIZE(ts_test->self_noisedata.data)) {\n"
                "\t\tint n = min_t(int, ts_test->self_noisedata.size, TS_RAWDATA_BUFF_MAX - info->used_size);\n"
                "\n"
                "\t\tfor (i = 0; i < n; i++)\n"
                "\t\t\tinfo->buff[info->used_size + i] = ts_test->self_noisedata.data[i];\n"
                "\t\tinfo->used_size += n;\n"
                "\t}\n"
                "\n"
                "\t/* save self_rawdata to info->buff */\n"
                "\tif (ts_test->self_rawdata.size > 0 &&\n"
                "\t    ts_test->self_rawdata.size <= ARRAY_SIZE(ts_test->self_rawdata.data)) {\n"
                "\t\tint n = min_t(int, ts_test->self_rawdata.size, TS_RAWDATA_BUFF_MAX - info->used_size);\n"
                "\n"
                "\t\tfor (i = 0; i < n; i++)\n"
                "\t\t\tinfo->buff[info->used_size + i] = ts_test->self_rawdata.data[i];\n"
                "\t\tinfo->used_size += n;\n"
                "\t}",
            ),
            (
                "\tgoodix_strncat(ts_test->test_info, ts->fw_version.patch_pid,\n"
                "\t\tTS_RAWDATA_RESULT_MAX);",
                "\t{\n"
                "\t\tchar pid_str[9] = {0};\n"
                "\n"
                "\t\tmemcpy(pid_str, ts->fw_version.patch_pid, min(sizeof(pid_str) - 1, sizeof(ts->fw_version.patch_pid)));\n"
                "\t\tgoodix_strncat(ts_test->test_info, pid_str,\n"
                "\t\t\tTS_RAWDATA_RESULT_MAX);\n"
                "\t}",
            ),
            (
                "\tts_test->ts = dev_get_drvdata(dev);\n"
                "\tret = goodix_tptest_prepare(ts_test);",
                "\tts_test->ts = dev_get_drvdata(dev);\n"
                "\tif (!ts_test->ts) {\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto exit_finish;\n"
                "\t}\n"
                "\tret = goodix_tptest_prepare(ts_test);",
            ),
            (
                "\tstruct kobject *def_kobj = goodix_get_default_kobj();\n"
                "\n"
                "\t/* create sysfs */",
                "\tstruct kobject *def_kobj = goodix_get_default_kobj();\n"
                "\n"
                "\tif (!def_kobj)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\t/* create sysfs */",
            ),
            (
                "\tif (!module_initialized)\n"
                "\t\treturn;\n"
                "\n"
                "\tsysfs_remove_file(def_kobj, &dev_attr_get_rawdata.attr);",
                "\tif (!module_initialized || !def_kobj)\n"
                "\t\treturn;\n"
                "\n"
                "\tsysfs_remove_file(def_kobj, &dev_attr_get_rawdata.attr);",
            ),
        ],
        [
            # 113 total in file; 2 were already replaced in anchors above (DeviceType + DiffDataRecord)
            ("sprintf(&data[bytes],", "scnprintf(&data[bytes], MAX_DATA_BUFFER - bytes,", 111),
        ],
    )

    # =========================================================================
    # 9. drivers/input/touchscreen/goodix_9916/goodix_ts_tools.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_ts_tools.c",
        "/* COS17_R11_W4A_GOODIX_TOOLS_FIX */",
        "goodix_ts_tools.c NULL checks, misc_register leak, log size fix",
        [
            (
                "\tif (!length || length > GOODIX_CFG_MAX_SIZE) { /* COS17_GOODIX_TOOLS_ZERO_FIX */\n"
                "\t\tts_err(\"buffer too long:%d > %d\", length, MAX_BUF_LENGTH);",
                "\tif (!length || length > GOODIX_CFG_MAX_SIZE) { /* COS17_GOODIX_TOOLS_ZERO_FIX */ /* COS17_R11_W4A_GOODIX_TOOLS_FIX */\n"
                "\t\tts_err(\"buffer too long:%d > %d\", length, GOODIX_CFG_MAX_SIZE);",
            ),
            (
                "\tif (dev->ts_core == NULL) {\n"
                "\t\tts_err(\"Tools module not register\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (!dev || !dev->ts_core || !dev->ts_core->hw_ops) {\n"
                "\t\tts_err(\"Tools module not register\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\tts_info(\"try open tool\");\n"
                "\t/* Only the first time open device need to register module */",
                "\tif (!goodix_tools_dev)\n"
                "\t\treturn -ENODEV;\n"
                "\tts_info(\"try open tool\");\n"
                "\t/* Only the first time open device need to register module */",
            ),
            (
                "\t/* when the last close this dev node unregister the module */\n"
                "\tgoodix_tools_dev->ts_core->tools_ctrl_sync = false;",
                "\tif (!goodix_tools_dev)\n"
                "\t\treturn -ENODEV;\n"
                "\t/* when the last close this dev node unregister the module */\n"
                "\tif (goodix_tools_dev->ts_core)\n"
                "\t\tgoodix_tools_dev->ts_core->tools_ctrl_sync = false;",
            ),
            (
                "\tret = misc_register(&goodix_tools_miscdev);\n"
                "\tif (ret)\n"
                "\t\tts_err(\"Debug tools miscdev register failed\");\n"
                "\telse\n"
                "\t\tts_info(\"Debug tools miscdev register success\");\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void goodix_tools_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&goodix_tools_miscdev);\n"
                "\tkfree(goodix_tools_dev);\n"
                "\tts_info(\"Debug tools miscdev exit\");\n"
                "}",
                "\tret = misc_register(&goodix_tools_miscdev);\n"
                "\tif (ret) {\n"
                "\t\tts_err(\"Debug tools miscdev register failed\");\n"
                "\t\tkfree(goodix_tools_dev);\n"
                "\t\tgoodix_tools_dev = NULL;\n"
                "\t} else {\n"
                "\t\tts_info(\"Debug tools miscdev register success\");\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void goodix_tools_exit(void)\n"
                "{\n"
                "\tif (!goodix_tools_dev)\n"
                "\t\treturn;\n"
                "\tmisc_deregister(&goodix_tools_miscdev);\n"
                "\tkfree(goodix_tools_dev);\n"
                "\tgoodix_tools_dev = NULL;\n"
                "\tts_info(\"Debug tools miscdev exit\");\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/input/touchscreen/goodix_9916/goodix_ts_utils.c (CRLF)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_ts_utils.c",
        "/* COS17_R11_W4A_GOODIX_UTILS_FIX */",
        "goodix_ts_utils.c NULL/odd-len/mul-overflow guards",
        [
            (
                "\tchecksum = 0;\n"
                "\tif (mode == CHECKSUM_MODE_U8_LE) {\n"
                "\t\tfor (i = 0; i < len; i++)\n"
                "\t\t\tchecksum += data[i];\n"
                "\t} else {\n"
                "\t\tfor (i = 0; i < len; i+=2)\n"
                "\t\t\tchecksum += (data[i] + (data[i+1] << 8));\n"
                "\t}",
                "\tif (!data || len <= 0) /* COS17_R11_W4A_GOODIX_UTILS_FIX */\n"
                "\t\treturn 0;\n"
                "\tchecksum = 0;\n"
                "\tif (mode == CHECKSUM_MODE_U8_LE) {\n"
                "\t\tfor (i = 0; i < len; i++)\n"
                "\t\t\tchecksum += data[i];\n"
                "\t} else {\n"
                "\t\tfor (i = 0; i + 1 < len; i += 2)\n"
                "\t\t\tchecksum += (data[i] + (data[i + 1] << 8));\n"
                "\t}",
            ),
            (
                "\tif (mode == CHECKSUM_MODE_U8_LE) {\n"
                "\t\tif (size < 2)",
                "\tif (!data || size <= 0)\n"
                "\t\treturn 1;\n"
                "\tif (mode == CHECKSUM_MODE_U8_LE) {\n"
                "\t\tif (size < 2)",
            ),
            (
                "\tfor (i = 0; i < size - 4; i += 2)\n"
                "\t\tcal_checksum += data[i] + (data[i + 1] << 8);",
                "\tfor (i = 0; i + 1 < (u32)(size - 4); i += 2)\n"
                "\t\tcal_checksum += data[i] + (data[i + 1] << 8);",
            ),
            (
                "\tfor (i = 0; i < size; i++) {\n"
                "\t\tif (data[i] == 0)",
                "\tif (!data || size <= 0)\n"
                "\t\treturn 1;\n"
                "\tfor (i = 0; i < size; i++) {\n"
                "\t\tif (data[i] == 0)",
            ),
            (
                "void goodix_rotate_abcd2cbad(int tx, int rx, s16 *data)\n"
                "{\n"
                "\ts16 *temp_buf = NULL;\n"
                "\tint size = tx * rx;\n"
                "\tint i;\n"
                "\tint j;\n"
                "\tint col;\n"
                "\n"
                "\ttemp_buf = kcalloc(size, sizeof(s16), GFP_KERNEL);",
                "void goodix_rotate_abcd2cbad(int tx, int rx, s16 *data)\n"
                "{\n"
                "\ts16 *temp_buf = NULL;\n"
                "\tint size;\n"
                "\tint i;\n"
                "\tint j;\n"
                "\tint col;\n"
                "\n"
                "\tif (!data || tx <= 0 || rx <= 0 || check_mul_overflow(tx, rx, &size))\n"
                "\t\treturn;\n"
                "\n"
                "\ttemp_buf = kcalloc(size, sizeof(s16), GFP_KERNEL);",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/input/touchscreen/focaltech_3680/focaltech_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_core.c",
        "/* COS17_R11_W4A_FTS_CORE_FIX */",
        "focaltech_core.c FOD slot bounds, key_number clamp, regulator UAF, probe/remove/mode guards",
        [
            (
                "    FTS_INFO(\"lockdown information:%s\", ts_data->lockdown_info);",
                "    FTS_INFO(\"lockdown information:%*ph\", 8, ts_data->lockdown_info); /* COS17_R11_W4A_FTS_CORE_FIX */",
            ),
            (
                "    for (i = 0; i < datalen; i++) {\n"
                "        count += snprintf(tmpbuf + count, 1024 - count, \"%02X,\", data[i]);",
                "    for (i = 0; i < datalen; i++) {\n"
                "        count += scnprintf(tmpbuf + count, 1024 - count, \"%02X,\", data[i]);",
            ),
            (
                "                if (!data->fod_finger_skip && data->finger_in_fod) {\n"
                "                    input_mt_slot(data->input_dev, buf[0]);",
                "                if (!data->fod_finger_skip && data->finger_in_fod &&\n"
                "                    data->input_dev && data->pdata &&\n"
                "                    buf[0] < data->pdata->max_touch_number) {\n"
                "                    input_mt_slot(data->input_dev, buf[0]);",
            ),
            (
                "                mutex_lock(&data->report_mutex);\n"
                "                input_mt_slot(data->input_dev, buf[0]);",
                "                if (!data->input_dev || !data->pdata ||\n"
                "                    buf[0] >= data->pdata->max_touch_number)\n"
                "                    return 0;\n"
                "                mutex_lock(&data->report_mutex);\n"
                "                input_mt_slot(data->input_dev, buf[0]);",
            ),
            (
                "    ts_data->touch_addr = 0x01;\n"
                "    ret = fts_read(&ts_data->touch_addr, 1, buf, ts_data->touch_size);",
                "    if (ts_data->touch_size > FTS_MAX_TOUCH_BUF)\n"
                "        return -EINVAL;\n"
                "    ts_data->touch_addr = 0x01;\n"
                "    ret = fts_read(&ts_data->touch_addr, 1, buf, ts_data->touch_size);",
            ),
            (
                "        if (ts_data->ta_buf && ts_data->ta_size)\n"
                "            memcpy(ts_data->ta_buf, ts_data->touch_buf, ts_data->ta_size);",
                "        if (ts_data->ta_buf && ts_data->ta_size &&\n"
                "            ts_data->ta_size <= FTS_MAX_TOUCH_BUF)\n"
                "            memcpy(ts_data->ta_buf, ts_data->touch_buf, ts_data->ta_size);",
            ),
            (
                "        FTS_ERROR(\"Input-pen device registration failed\");\n"
                "        input_set_drvdata(input_dev, NULL);\n"
                "        input_free_device(input_dev);",
                "        FTS_ERROR(\"Input-pen device registration failed\");\n"
                "        input_set_drvdata(input_dev, NULL);\n"
                "        input_unregister_device(input_dev);",
            ),
            (
                "    ts->pinctrl = devm_pinctrl_get(ts->dev);\n"
                "    if (IS_ERR_OR_NULL(ts->pinctrl)) {\n"
                "        FTS_ERROR(\"Failed to get pinctrl, please check dts\");\n"
                "        ret = PTR_ERR(ts->pinctrl);",
                "    ts->pinctrl = devm_pinctrl_get(ts->dev);\n"
                "    if (IS_ERR_OR_NULL(ts->pinctrl)) {\n"
                "        FTS_ERROR(\"Failed to get pinctrl, please check dts\");\n"
                "        ret = ts->pinctrl ? PTR_ERR(ts->pinctrl) : -ENODEV;",
            ),
            (
                "    ts->pins_active = pinctrl_lookup_state(ts->pinctrl, \"pmx_ts_active\");\n"
                "    if (IS_ERR_OR_NULL(ts->pins_active)) {\n"
                "        FTS_ERROR(\"Pin state[active] not found\");\n"
                "        ret = PTR_ERR(ts->pins_active);",
                "    ts->pins_active = pinctrl_lookup_state(ts->pinctrl, \"pmx_ts_active\");\n"
                "    if (IS_ERR_OR_NULL(ts->pins_active)) {\n"
                "        FTS_ERROR(\"Pin state[active] not found\");\n"
                "        ret = ts->pins_active ? PTR_ERR(ts->pins_active) : -ENODEV;",
            ),
            (
                "    ts->pins_suspend = pinctrl_lookup_state(ts->pinctrl, \"pmx_ts_suspend\");\n"
                "    if (IS_ERR_OR_NULL(ts->pins_suspend)) {\n"
                "        FTS_ERROR(\"Pin state[suspend] not found\");\n"
                "        ret = PTR_ERR(ts->pins_suspend);",
                "    ts->pins_suspend = pinctrl_lookup_state(ts->pinctrl, \"pmx_ts_suspend\");\n"
                "    if (IS_ERR_OR_NULL(ts->pins_suspend)) {\n"
                "        FTS_ERROR(\"Pin state[suspend] not found\");\n"
                "        ret = ts->pins_suspend ? PTR_ERR(ts->pins_suspend) : -ENODEV;",
            ),
            (
                "    ts->pins_release = pinctrl_lookup_state(ts->pinctrl, \"pmx_ts_release\");\n"
                "    if (IS_ERR_OR_NULL(ts->pins_release)) {\n"
                "        FTS_ERROR(\"Pin state[release] not found\");\n"
                "        ret = PTR_ERR(ts->pins_release);",
                "    ts->pins_release = pinctrl_lookup_state(ts->pinctrl, \"pmx_ts_release\");\n"
                "    if (IS_ERR_OR_NULL(ts->pins_release)) {\n"
                "        FTS_ERROR(\"Pin state[release] not found\");\n"
                "        ret = ts->pins_release ? PTR_ERR(ts->pins_release) : -ENODEV;",
            ),
            (
                "    if (IS_ERR_OR_NULL(ts_data->vdd)) {\n"
                "        ret = PTR_ERR(ts_data->vdd);\n"
                "        FTS_ERROR(\"get vdd regulator failed,ret=%d\", ret);\n"
                "        return ret;\n"
                "    }\n"
                "\n"
                "    if (regulator_count_voltages(ts_data->vdd) > 0) {\n"
                "        ret = regulator_set_voltage(ts_data->vdd, FTS_VTG_MIN_UV,\n"
                "                                    FTS_VTG_MAX_UV);\n"
                "        if (ret) {\n"
                "            FTS_ERROR(\"vdd regulator set_vtg failed ret=%d\", ret);\n"
                "            regulator_put(ts_data->vdd);\n"
                "            return ret;\n"
                "        }\n"
                "    }\n"
                "\n"
                "    ts_data->vcc_i2c = regulator_get(ts_data->dev, \"iovdd\");\n"
                "    if (!IS_ERR_OR_NULL(ts_data->vcc_i2c)) {\n"
                "        if (regulator_count_voltages(ts_data->vcc_i2c) > 0) {\n"
                "            ret = regulator_set_voltage(ts_data->vcc_i2c,\n"
                "                                        FTS_I2C_VTG_MIN_UV,\n"
                "                                        FTS_I2C_VTG_MAX_UV);\n"
                "            if (ret) {\n"
                "                FTS_ERROR(\"vcc_i2c regulator set_vtg failed,ret=%d\", ret);\n"
                "                regulator_put(ts_data->vcc_i2c);\n"
                "            }\n"
                "        }\n"
                "    }",
                "    if (IS_ERR_OR_NULL(ts_data->vdd)) {\n"
                "        ret = ts_data->vdd ? PTR_ERR(ts_data->vdd) : -ENODEV;\n"
                "        ts_data->vdd = NULL;\n"
                "        FTS_ERROR(\"get vdd regulator failed,ret=%d\", ret);\n"
                "        return ret;\n"
                "    }\n"
                "\n"
                "    if (regulator_count_voltages(ts_data->vdd) > 0) {\n"
                "        ret = regulator_set_voltage(ts_data->vdd, FTS_VTG_MIN_UV,\n"
                "                                    FTS_VTG_MAX_UV);\n"
                "        if (ret) {\n"
                "            FTS_ERROR(\"vdd regulator set_vtg failed ret=%d\", ret);\n"
                "            regulator_put(ts_data->vdd);\n"
                "            ts_data->vdd = NULL;\n"
                "            return ret;\n"
                "        }\n"
                "    }\n"
                "\n"
                "    ts_data->vcc_i2c = regulator_get(ts_data->dev, \"iovdd\");\n"
                "    if (!IS_ERR_OR_NULL(ts_data->vcc_i2c)) {\n"
                "        if (regulator_count_voltages(ts_data->vcc_i2c) > 0) {\n"
                "            ret = regulator_set_voltage(ts_data->vcc_i2c,\n"
                "                                        FTS_I2C_VTG_MIN_UV,\n"
                "                                        FTS_I2C_VTG_MAX_UV);\n"
                "            if (ret) {\n"
                "                FTS_ERROR(\"vcc_i2c regulator set_vtg failed,ret=%d\", ret);\n"
                "                regulator_put(ts_data->vcc_i2c);\n"
                "                ts_data->vcc_i2c = NULL;\n"
                "            }\n"
                "        }\n"
                "    }",
            ),
            (
                "        ret = of_property_read_u32(np, \"focaltech,key-number\", &pdata->key_number);\n"
                "        if (ret < 0)\n"
                "            FTS_ERROR(\"Key number undefined!\");\n"
                "\n"
                "        ret = of_property_read_u32_array(np, \"focaltech,keys\",\n"
                "                                         pdata->keys, pdata->key_number);\n"
                "        if (ret < 0)\n"
                "            FTS_ERROR(\"Keys undefined!\");\n"
                "        else if (pdata->key_number > FTS_MAX_KEYS)\n"
                "            pdata->key_number = FTS_MAX_KEYS;",
                "        ret = of_property_read_u32(np, \"focaltech,key-number\", &pdata->key_number);\n"
                "        if (ret < 0)\n"
                "            FTS_ERROR(\"Key number undefined!\");\n"
                "        if (pdata->key_number > FTS_MAX_KEYS)\n"
                "            pdata->key_number = FTS_MAX_KEYS;\n"
                "\n"
                "        ret = of_property_read_u32_array(np, \"focaltech,keys\",\n"
                "                                         pdata->keys, pdata->key_number);\n"
                "        if (ret < 0)\n"
                "            FTS_ERROR(\"Keys undefined!\");",
            ),
            (
                "        FTS_INFO(\"notifier tp event:%d, code:%d.\", event, blank);\n"
                "        flush_workqueue(fts_data->ts_workqueue);",
                "        FTS_INFO(\"notifier tp event:%lu, code:%d.\", event, blank);\n"
                "        if (!fts_data->ts_workqueue)\n"
                "            return NOTIFY_DONE;\n"
                "        flush_workqueue(fts_data->ts_workqueue);",
            ),
            (
                "    FTS_INFO(\"%s,buf:%s,count:%u\\n\",__func__, buf, count);\n"
                "    sscanf(buf, \"%u\", &value);",
                "    if (!info || !info->input_dev || !buf)\n"
                "        return -EINVAL;\n"
                "    FTS_INFO(\"%s,buf:%s,count:%zu\\n\", __func__, buf, count);\n"
                "    if (sscanf(buf, \"%d\", &value) != 1)\n"
                "        return -EINVAL;",
            ),
            (
                "#if defined(CONFIG_PM) && FTS_PATCH_COMERR_PM\n"
                "    if (ts_data && ts_data->pm_suspend) {\n"
                "        FTS_ERROR(\"SYSTEM is in suspend mode, don't set touch mode data\");\n"
                "        return;\n"
                "    }\n"
                "#endif\n"
                "    pm_stay_awake(ts_data->dev);",
                "    if (!ts_data)\n"
                "        return;\n"
                "#if defined(CONFIG_PM) && FTS_PATCH_COMERR_PM\n"
                "    if (ts_data->pm_suspend) {\n"
                "        FTS_ERROR(\"SYSTEM is in suspend mode, don't set touch mode data\");\n"
                "        return;\n"
                "    }\n"
                "#endif\n"
                "    pm_stay_awake(ts_data->dev);",
            ),
            (
                "static int fts_reset_mode(int mode)\n"
                "{\n"
                "    if (mode == Touch_Game_Mode) {",
                "static int fts_reset_mode(int mode)\n"
                "{\n"
                "    if (!fts_data)\n"
                "        return -ENODEV;\n"
                "    if (mode == Touch_Game_Mode) {",
            ),
            (
                "    if (mode < Touch_Mode_NUM && mode >= 0) {\n"
                "        value = xiaomi_touch_interfaces.touch_mode[mode][value_type];",
                "    if (mode < Touch_Mode_NUM && mode >= 0 &&\n"
                "        value_type >= 0 && value_type < VALUE_TYPE_SIZE) {\n"
                "        value = xiaomi_touch_interfaces.touch_mode[mode][value_type];",
            ),
            (
                "static int fts_get_mode_all(int mode, int *value)\n"
                "{\n"
                "    if (mode < Touch_Mode_NUM && mode >= 0) {",
                "static int fts_get_mode_all(int mode, int *value)\n"
                "{\n"
                "    if (!value)\n"
                "        return -EINVAL;\n"
                "    if (mode < Touch_Mode_NUM && mode >= 0) {",
            ),
            (
                "        } else {\n"
                "            FTS_ERROR(\"platform_data is null\");\n"
                "            return -ENODEV;\n"
                "        }",
                "        } else {\n"
                "            FTS_ERROR(\"platform_data is null\");\n"
                "            kfree_safe(ts_data->pdata);\n"
                "            return -ENODEV;\n"
                "        }",
            ),
            (
                "            if (IS_ERR(ts_data->fts_touch_dev)) {\n"
                "                FTS_ERROR(\"Failed to create device !\\n\");\n"
                "                goto err_class_create;\n"
                "            }\n"
                "            dev_set_drvdata(ts_data->fts_touch_dev, ts_data);\n"
                "            if (sysfs_create_file(&ts_data->fts_touch_dev->kobj, &dev_attr_fod_test.attr)) {\n"
                "                FTS_ERROR(\"Failed to create fod_test sysfs group!\\n\");\n"
                "                goto err_class_create;\n"
                "            }",
                "            if (IS_ERR(ts_data->fts_touch_dev)) {\n"
                "                FTS_ERROR(\"Failed to create device !\\n\");\n"
                "                ret = PTR_ERR(ts_data->fts_touch_dev);\n"
                "                ts_data->fts_touch_dev = NULL;\n"
                "                goto err_class_create;\n"
                "            }\n"
                "            dev_set_drvdata(ts_data->fts_touch_dev, ts_data);\n"
                "            ret = sysfs_create_file(&ts_data->fts_touch_dev->kobj, &dev_attr_fod_test.attr);\n"
                "            if (ret) {\n"
                "                FTS_ERROR(\"Failed to create fod_test sysfs group!\\n\");\n"
                "                device_destroy(ts_data->fts_tp_class, 0x38);\n"
                "                ts_data->fts_touch_dev = NULL;\n"
                "                goto err_class_create;\n"
                "            }",
            ),
            (
                "err_class_create:\n"
                "    ts_data->fts_tp_class = NULL;\n"
                "\n"
                "err_irq_req:",
                "err_class_create:\n"
                "    if (ts_data->irq > 0)\n"
                "        free_irq(ts_data->irq, ts_data);\n"
                "#ifndef FTS_XIAOMI_TOUCHFEATURE\n"
                "    if (ts_data->fts_tp_class)\n"
                "        class_destroy(ts_data->fts_tp_class);\n"
                "#endif\n"
                "    ts_data->fts_tp_class = NULL;\n"
                "\n"
                "err_irq_req:",
            ),
            (
                "static int fts_ts_remove_entry(struct fts_ts_data *ts_data)\n"
                "{\n"
                "    FTS_FUNC_ENTER();\n"
                "\n"
                "    power_supply_unreg_notifier(&ts_data->power_supply_notifier);\n"
                "#if defined(CONFIG_DRM)\n"
                "    mi_disp_unregister_client(&ts_data->fb_notif);\n"
                "#endif\n"
                "    cancel_work_sync(&ts_data->power_supply_work);\n"
                "    cancel_work_sync(&fts_data->resume_work);\n"
                "    cancel_work_sync(&fts_data->suspend_work);",
                "static int fts_ts_remove_entry(struct fts_ts_data *ts_data)\n"
                "{\n"
                "    FTS_FUNC_ENTER();\n"
                "\n"
                "    if (!ts_data)\n"
                "        return 0;\n"
                "    power_supply_unreg_notifier(&ts_data->power_supply_notifier);\n"
                "#if defined(CONFIG_DRM)\n"
                "    mi_disp_unregister_client(&ts_data->fb_notif);\n"
                "#endif\n"
                "    cancel_work_sync(&ts_data->power_supply_work);\n"
                "    cancel_work_sync(&ts_data->resume_work);\n"
                "    cancel_work_sync(&ts_data->suspend_work);\n"
                "    if (ts_data->fts_touch_dev) {\n"
                "#ifdef FTS_TOUCHSCREEN_FOD\n"
                "        sysfs_remove_file(&ts_data->fts_touch_dev->kobj, &dev_attr_fod_test.attr);\n"
                "#endif\n"
                "        if (ts_data->fts_tp_class)\n"
                "            device_destroy(ts_data->fts_tp_class, 0x38);\n"
                "        ts_data->fts_touch_dev = NULL;\n"
                "    }\n"
                "#ifndef FTS_XIAOMI_TOUCHFEATURE\n"
                "    if (ts_data->fts_tp_class) {\n"
                "        class_destroy(ts_data->fts_tp_class);\n"
                "        ts_data->fts_tp_class = NULL;\n"
                "    }\n"
                "#endif",
            ),
            (
                "    kfree_safe(ts_data->touch_buf);\n"
                "    kfree_safe(ts_data->pdata);\n"
                "    kfree_safe(ts_data);",
                "    kfree_safe(ts_data->touch_buf);\n"
                "    kfree_safe(ts_data->pdata);\n"
                "    if (fts_data == ts_data)\n"
                "        fts_data = NULL;\n"
                "    kfree_safe(ts_data);",
            ),
            (
                "        fts_gesture_reg_write(FTS_REG_GESTURE_DOUBLETAP_ON, true);\n"
                "        if (ret < 0){\n"
                "            FTS_ERROR(\"%s fts_fod_reg_write failed\\n\", __func__);\n"
                "        }",
                "        ret = fts_gesture_reg_write(FTS_REG_GESTURE_DOUBLETAP_ON, true);\n"
                "        if (ret < 0) {\n"
                "            FTS_ERROR(\"%s fts_gesture_reg_write failed\\n\", __func__);\n"
                "        }",
            ),
            (
                "    ret = fts_ts_probe_entry(ts_data);\n"
                "    if (ret) {\n"
                "        FTS_ERROR(\"Touch Screen(SPI BUS) driver probe fail\");\n"
                "        kfree_safe(ts_data);\n"
                "        return ret;\n"
                "    }",
                "    ret = fts_ts_probe_entry(ts_data);\n"
                "    if (ret) {\n"
                "        FTS_ERROR(\"Touch Screen(SPI BUS) driver probe fail\");\n"
                "        spi_set_drvdata(spi, NULL);\n"
                "        fts_data = NULL;\n"
                "        kfree_safe(ts_data);\n"
                "        return ret;\n"
                "    }",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/input/touchscreen/focaltech_3680/focaltech_esdcheck.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_esdcheck.c",
        "/* COS17_R11_W4A_FTS_ESDCHECK_FIX */",
        "focaltech_esdcheck.c workqueue/NULL guards and resume ordering fix",
        [
            (
                "        esdcheck_algorithm(ts_data);\n"
                "        queue_delayed_work(ts_data->ts_workqueue, &ts_data->esdcheck_work,",
                "        esdcheck_algorithm(ts_data); /* COS17_R11_W4A_FTS_ESDCHECK_FIX */\n"
                "        if (ts_data->ts_workqueue)\n"
                "            queue_delayed_work(ts_data->ts_workqueue, &ts_data->esdcheck_work,",
            ),
            (
                "                queue_delayed_work(ts_data->ts_workqueue,\n"
                "                                   &ts_data->esdcheck_work,",
                "                if (ts_data->ts_workqueue)\n"
                "                    queue_delayed_work(ts_data->ts_workqueue,\n"
                "                                       &ts_data->esdcheck_work,",
            ),
            (
                "        fts_esdcheck_switch(ts_data, ENABLE);\n"
                "        fts_esdcheck_data.suspend = 0;",
                "        fts_esdcheck_data.suspend = 0;\n"
                "        fts_esdcheck_switch(ts_data, ENABLE);",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev;\n"
                "\n"
                "    if (!ts_data || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    count = snprintf(buf, PAGE_SIZE, \"Esd check: %s\\n\", \\",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev;\n"
                "\n"
                "    if (!ts_data || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    count = scnprintf(buf, PAGE_SIZE, \"Esd check: %s\\n\", \\",
            ),
            (
                "int fts_esdcheck_exit(struct fts_ts_data *ts_data)\n"
                "{\n"
                "    fts_esdcheck_data.mode = DISABLE;\n"
                "    ts_data->esd_support = DISABLE;\n"
                "    cancel_delayed_work_sync(&ts_data->esdcheck_work);\n"
                "    sysfs_remove_group(&ts_data->dev->kobj, &fts_esd_group);\n"
                "    return 0;\n"
                "}",
                "int fts_esdcheck_exit(struct fts_ts_data *ts_data)\n"
                "{\n"
                "    if (!ts_data)\n"
                "        return 0;\n"
                "    fts_esdcheck_data.mode = DISABLE;\n"
                "    ts_data->esd_support = DISABLE;\n"
                "    cancel_delayed_work_sync(&ts_data->esdcheck_work);\n"
                "    if (ts_data->dev)\n"
                "        sysfs_remove_group(&ts_data->dev->kobj, &fts_esd_group);\n"
                "    return 0;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/input/touchscreen/focaltech_3680/focaltech_ex_fun.c
    # =========================================================================
    _apply_anchor_patch_with_bulk(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_ex_fun.c",
        "/* COS17_R11_W4A_FTS_EX_FUN_FIX */",
        "focaltech_ex_fun.c NULL/bounds/unaligned/proc-cleanup/memcpy/sscanf fixes",
        [
            (
                "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp));\n"
                "    struct ftxxxx_proc *proc = &ts_data->proc;\n"
                "\n"
                "    if (!count || count > (64 * 1024)) {\n"
                "        FTS_ERROR(\"apk proc count(%zu) fail\", count);",
                "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp)); /* COS17_R11_W4A_FTS_EX_FUN_FIX */\n"
                "    struct ftxxxx_proc *proc;\n"
                "\n"
                "    if (!ts_data)\n"
                "        return -ENODEV;\n"
                "    proc = &ts_data->proc;\n"
                "    if (!count || count > (64 * 1024)) {\n"
                "        FTS_ERROR(\"apk proc count(%zu) fail\", count);",
            ),
            (
                "        if (buflen < 8) {\n"
                "            ret = -EINVAL;\n"
                "            goto proc_write_err;\n"
                "        }\n"
                "        ts_data->spi->mode = writebuf[1];\n"
                "        ts_data->spi->bits_per_word = writebuf[2];\n"
                "        ts_data->spi->max_speed_hz = *(u32 *)(writebuf + 4);",
                "        if (buflen < 8 || !ts_data->spi) {\n"
                "            ret = -EINVAL;\n"
                "            goto proc_write_err;\n"
                "        }\n"
                "        ts_data->spi->mode = writebuf[1];\n"
                "        ts_data->spi->bits_per_word = writebuf[2];\n"
                "        memcpy(&ts_data->spi->max_speed_hz, writebuf + 4, sizeof(u32));",
            ),
            (
                "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp));\n"
                "    struct ftxxxx_proc *proc = &ts_data->proc;\n"
                "\n"
                "    if (!count || count > (64 * 1024)) {\n"
                "        FTS_ERROR(\"apk proc read count(%zu) fail\", count);",
                "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp));\n"
                "    struct ftxxxx_proc *proc;\n"
                "\n"
                "    if (!ts_data)\n"
                "        return -ENODEV;\n"
                "    proc = &ts_data->proc;\n"
                "    if (!count || count > (64 * 1024)) {\n"
                "        FTS_ERROR(\"apk proc read count(%zu) fail\", count);",
            ),
            (
                "static int fts_ta_open(struct inode *inode, struct file *file)\n"
                "{\n"
                "    struct fts_ts_data *ts_data = PDE_DATA(inode);\n"
                "\n"
                "    mutex_lock(&fts_ta_lock);",
                "static int fts_ta_open(struct inode *inode, struct file *file)\n"
                "{\n"
                "    struct fts_ts_data *ts_data = PDE_DATA(inode);\n"
                "\n"
                "    if (!ts_data)\n"
                "        return -ENODEV;\n"
                "    mutex_lock(&fts_ta_lock);",
            ),
            (
                "static int fts_ta_release(struct inode *inode, struct file *file)\n"
                "{\n"
                "    struct fts_ts_data *ts_data = PDE_DATA(inode);\n"
                "\n"
                "    mutex_lock(&fts_ta_lock);",
                "static int fts_ta_release(struct inode *inode, struct file *file)\n"
                "{\n"
                "    struct fts_ts_data *ts_data = PDE_DATA(inode);\n"
                "\n"
                "    if (!ts_data)\n"
                "        return -ENODEV;\n"
                "    mutex_lock(&fts_ta_lock);",
            ),
            (
                "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp));\n"
                "    size_t avail, rlen;\n"
                "\n"
                "    mutex_lock(&fts_ta_lock);",
                "    struct fts_ts_data *ts_data = PDE_DATA(file_inode(filp));\n"
                "    size_t avail, rlen;\n"
                "\n"
                "    if (!ts_data)\n"
                "        return -ENODEV;\n"
                "    mutex_lock(&fts_ta_lock);",
            ),
            (
                "    if (!ts_data->proc_ta.proc_entry) {\n"
                "        FTS_ERROR(\"create proc_ta entry fail\");\n"
                "        return -ENOMEM;\n"
                "    }",
                "    if (!ts_data->proc_ta.proc_entry) {\n"
                "        FTS_ERROR(\"create proc_ta entry fail\");\n"
                "        if (proc->proc_entry) {\n"
                "            proc_remove(proc->proc_entry);\n"
                "            proc->proc_entry = NULL;\n"
                "        }\n"
                "        return -ENOMEM;\n"
                "    }",
            ),
            (
                "    if (*pos != 0)\n"
                "        return 0;\n"
                "\n"
                "    mutex_lock(&ts_data->input_dev->mutex);",
                "    if (!ts_data || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    if (*pos < 0 || *pos != 0)\n"
                "        return 0;\n"
                "\n"
                "    mutex_lock(&ts_data->input_dev->mutex);",
            ),
            (
                "    cnt = snprintf(tmp, PROC_BUF_SIZE,\n"
                "            \"0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x\\n\",",
                "    if (!ts_data || !pos || *pos < 0)\n"
                "        return -EINVAL;\n"
                "    cnt = scnprintf(tmp, PROC_BUF_SIZE,\n"
                "            \"0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x,0x%02x\\n\",",
            ),
            (
                "    if (proc->tp_fw_version_proc == NULL) {\n"
                "        FTS_ERROR(\"tp_fw_version proc create failed\");\n"
                "        return -ENOMEM;\n"
                "    }",
                "    if (proc->tp_fw_version_proc == NULL) {\n"
                "        FTS_ERROR(\"tp_fw_version proc create failed\");\n"
                "        proc_remove(proc->tp_lockdown_info_proc);\n"
                "        proc->tp_lockdown_info_proc = NULL;\n"
                "        return -ENOMEM;\n"
                "    }",
            ),
            (
                "    rw_op.reg = shex_to_u8(buf + 1, 2);\n"
                "    length = shex_to_int(buf + 3, 2);\n"
                "\n"
                "    if (buf[0] == '1') {\n"
                "        rw_op.len = length;\n"
                "        rw_op.type = RWREG_OP_READ;\n"
                "        FTS_DEBUG(\"read %02X, %d bytes\", rw_op.reg, rw_op.len);\n"
                "    } else {\n"
                "        if (cmd_len < (length * 2 + 5)) {\n"
                "            pr_err(\"data invalided!\\n\");\n"
                "            return -EINVAL;\n"
                "        }",
                "    if (!buf || cmd_len < 5 || (buf[0] != '0' && buf[0] != '1'))\n"
                "        return -EINVAL;\n"
                "    if (shex_to_int(buf + 1, 2) < 0)\n"
                "        return -EINVAL;\n"
                "    rw_op.reg = shex_to_u8(buf + 1, 2);\n"
                "    length = shex_to_int(buf + 3, 2);\n"
                "    if (length < 0)\n"
                "        return -EINVAL;\n"
                "\n"
                "    if (buf[0] == '1') {\n"
                "        rw_op.len = length;\n"
                "        rw_op.type = RWREG_OP_READ;\n"
                "        FTS_DEBUG(\"read %02X, %d bytes\", rw_op.reg, rw_op.len);\n"
                "    } else {\n"
                "        if (cmd_len < (length * 2 + 5)) {\n"
                "            pr_err(\"data invalided!\\n\");\n"
                "            return -EINVAL;\n"
                "        }",
            ),
            (
                "    struct input_dev *input_dev = ts_data->input_dev;\n"
                "    ssize_t cmd_length = 0;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    cmd_length = count - 1;",
                "    struct input_dev *input_dev;\n"
                "    ssize_t cmd_length = 0;\n"
                "\n"
                "    if (!ts_data || !ts_data->input_dev || !count)\n"
                "        return -EINVAL;\n"
                "    input_dev = ts_data->input_dev;\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    cmd_length = count - 1;",
            ),
            (
                "    if ((count <= 1) || (count >= FILE_NAME_LENGTH - 32)) {\n"
                "        FTS_ERROR(\"fw bin name's length(%d) fail\", (int)count);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    memset(fwname, 0, sizeof(fwname));\n"
                "    snprintf(fwname, FILE_NAME_LENGTH, \"%s\", buf);\n"
                "    fwname[count - 1] = '\\0';\n"
                "\n"
                "    FTS_INFO(\"upgrade with bin file through sysfs node\");",
                "    if (!ts_data || !ts_data->input_dev || !buf)\n"
                "        return -ENODEV;\n"
                "    if ((count <= 1) || (count >= FILE_NAME_LENGTH - 32)) {\n"
                "        FTS_ERROR(\"fw bin name's length(%d) fail\", (int)count);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    memset(fwname, 0, sizeof(fwname));\n"
                "    memcpy(fwname, buf, count - 1);\n"
                "    fwname[count - 1] = '\\0';\n"
                "\n"
                "    FTS_INFO(\"upgrade with bin file through sysfs node\");",
            ),
            (
                "    if ((count <= 1) || (count >= FILE_NAME_LENGTH - 32)) {\n"
                "        FTS_ERROR(\"fw bin name's length(%d) fail\", (int)count);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    memset(fwname, 0, sizeof(fwname));\n"
                "    snprintf(fwname, FILE_NAME_LENGTH, \"%s\", buf);\n"
                "    fwname[count - 1] = '\\0';\n"
                "\n"
                "    FTS_INFO(\"force upgrade through sysfs node\");",
                "    if (!ts_data || !ts_data->input_dev || !buf)\n"
                "        return -ENODEV;\n"
                "    if ((count <= 1) || (count >= FILE_NAME_LENGTH - 32)) {\n"
                "        FTS_ERROR(\"fw bin name's length(%d) fail\", (int)count);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    memset(fwname, 0, sizeof(fwname));\n"
                "    memcpy(fwname, buf, count - 1);\n"
                "    fwname[count - 1] = '\\0';\n"
                "\n"
                "    FTS_INFO(\"force upgrade through sysfs node\");",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct fts_ts_platform_data *pdata = ts_data->pdata;\n"
                "    struct input_dev *input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct fts_ts_platform_data *pdata;\n"
                "    struct input_dev *input_dev;\n"
                "\n"
                "    if (!ts_data || !ts_data->pdata || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    pdata = ts_data->pdata;\n"
                "    input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);",
            ),
            (
                "    if (ts_data->bus_type == BUS_TYPE_I2C) {\n"
                "        count += scnprintf(buf + count, PAGE_SIZE - count, \"BUS:%s,addr:0x%x\\n\",\n"
                "                          \"I2C\", ts_data->client->addr);\n"
                "    } else {\n"
                "        count += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "                          \"BUS:%s,mode:%d,max_freq:%d\\n\", \"SPI\",\n"
                "                          ts_data->spi->mode, ts_data->spi->max_speed_hz);\n"
                "    }",
                "    if (ts_data->bus_type == BUS_TYPE_I2C && ts_data->client) {\n"
                "        count += scnprintf(buf + count, PAGE_SIZE - count, \"BUS:%s,addr:0x%x\\n\",\n"
                "                          \"I2C\", ts_data->client->addr);\n"
                "    } else if (ts_data->spi) {\n"
                "        count += scnprintf(buf + count, PAGE_SIZE - count,\n"
                "                          \"BUS:%s,mode:%d,max_freq:%d\\n\", \"SPI\",\n"
                "                          ts_data->spi->mode, ts_data->spi->max_speed_hz);\n"
                "    }",
            ),
            (
                "    sscanf(buf, \"%d\", &value);\n"
                "    FTS_DEBUG(\"log level:%d->%d\", ts_data->log_level, value);",
                "    if (sscanf(buf, \"%d\", &value) != 1) {\n"
                "        mutex_unlock(&input_dev->mutex);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    FTS_DEBUG(\"log level:%d->%d\", ts_data->log_level, value);",
            ),
            (
                "    sscanf(buf, \"%d\", &value);\n"
                "    FTS_DEBUG(\"pen event:%d->%d\", ts_data->pen_etype, value);",
                "    if (sscanf(buf, \"%d\", &value) != 1) {\n"
                "        mutex_unlock(&input_dev->mutex);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    FTS_DEBUG(\"pen event:%d->%d\", ts_data->pen_etype, value);",
            ),
            (
                "    sscanf(buf, \"%d\", &value);\n"
                "    if ((value > 2) && (value < FTS_MAX_TOUCH_BUF)) {",
                "    if (sscanf(buf, \"%d\", &value) != 1) {\n"
                "        mutex_unlock(&input_dev->mutex);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    if ((value > 2) && (value < FTS_MAX_TOUCH_BUF)) {",
            ),
            (
                "    sscanf(buf, \"%d\", &value);\n"
                "    ts_data->touch_analysis_support = !!value;",
                "    if (sscanf(buf, \"%d\", &value) != 1) {\n"
                "        mutex_unlock(&input_dev->mutex);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    ts_data->touch_analysis_support = !!value;",
            ),
        ],
        [
            (
                "        if (writelen >= FTS_MAX_COMMMAND_LENGTH) {\n"
                "            FTS_ERROR(\"cmd(PROC_READ_DATA) length(%d) fail\", writelen);\n"
                "            goto proc_write_err;\n"
                "        }",
                "        if (writelen >= FTS_MAX_COMMMAND_LENGTH) {\n"
                "            FTS_ERROR(\"cmd(PROC_READ_DATA) length(%d) fail\", writelen);\n"
                "            ret = -EINVAL;\n"
                "            goto proc_write_err;\n"
                "        }",
                2,
            ),
            (
                "        if (buflen < PROC_BUF_SIZE) {\n"
                "            snprintf(tmp, PROC_BUF_SIZE, \"%s\", writebuf + 1);\n"
                "            tmp[buflen - 1] = '\\0';",
                "        if (buflen >= 1 && buflen < PROC_BUF_SIZE) {\n"
                "            memcpy(tmp, writebuf + 1, buflen - 1);\n"
                "            tmp[buflen - 1] = '\\0';",
                2,
            ),
            (
                "        if (writelen >= FTS_MAX_COMMMAND_LENGTH) {\n"
                "            FTS_ERROR(\"cmd(PROC_READ_DATA_DIRECT) length(%d) fail\", writelen);\n"
                "            goto proc_write_err;\n"
                "        }",
                "        if (writelen >= FTS_MAX_COMMMAND_LENGTH) {\n"
                "            FTS_ERROR(\"cmd(PROC_READ_DATA_DIRECT) length(%d) fail\", writelen);\n"
                "            ret = -EINVAL;\n"
                "            goto proc_write_err;\n"
                "        }",
                2,
            ),
        ],
    )

    # =========================================================================
    # 14. drivers/input/touchscreen/focaltech_3680/focaltech_ex_mode.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_ex_mode.c",
        "/* COS17_R11_W4A_FTS_EX_MODE_FIX */",
        "focaltech_ex_mode.c NULL guards and charger_mode log typo fix",
        [
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    fts_read_reg(FTS_REG_GLOVE_MODE_EN, &val);",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev); /* COS17_R11_W4A_FTS_EX_MODE_FIX */\n"
                "    struct input_dev *input_dev;\n"
                "\n"
                "    if (!ts_data || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    fts_read_reg(FTS_REG_GLOVE_MODE_EN, &val);",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {\n"
                "        if (!ts_data->glove_mode) {",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "\n"
                "    if (!ts_data)\n"
                "        return -ENODEV;\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {\n"
                "        if (!ts_data->glove_mode) {",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    fts_read_reg(FTS_REG_COVER_MODE_EN, &val);",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev;\n"
                "\n"
                "    if (!ts_data || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    fts_read_reg(FTS_REG_COVER_MODE_EN, &val);",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {\n"
                "        if (!ts_data->cover_mode) {",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "\n"
                "    if (!ts_data)\n"
                "        return -ENODEV;\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {\n"
                "        if (!ts_data->cover_mode) {",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    fts_read_reg(FTS_REG_CHARGER_MODE_EN, &val);",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev;\n"
                "\n"
                "    if (!ts_data || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    fts_read_reg(FTS_REG_CHARGER_MODE_EN, &val);",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {\n"
                "        if (!ts_data->charger_mode) {",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "\n"
                "    if (!ts_data)\n"
                "        return -ENODEV;\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {\n"
                "        if (!ts_data->charger_mode) {",
            ),
            (
                "    FTS_DEBUG(\"charger mode:%d\", ts_data->glove_mode);",
                "    FTS_DEBUG(\"charger mode:%d\", ts_data->charger_mode);",
            ),
        ],
    )

    # =========================================================================
    # 15. drivers/input/touchscreen/focaltech_3680/focaltech_flash.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_flash.c",
        "/* COS17_R11_W4A_FTS_FLASH_FIX */",
        "focaltech_flash.c ECC/pram/dram/app_offset/file/fwupg_exit bounds & safety fixes",
        [
            (
                "    for (i = 0; i < data_len; i += 2 ) {\n"
                "        ecc ^= ((data[i] << 8) | (data[i + 1]));",
                "    for (i = 0; i + 1 < data_len; i += 2) { /* COS17_R11_W4A_FTS_FLASH_FIX */\n"
                "        ecc ^= ((data[i] << 8) | (data[i + 1]));",
            ),
            (
                "    if (!upg || !upg->setting_nf) {\n"
                "        FTS_ERROR(\"upgrade/setting_nf is null\");\n"
                "        return -EINVAL;\n"
                "    }\n"
                "\n"
                "    /* get pram app length */",
                "    if (!upg || !upg->setting_nf || !buf || len < FTS_APP_INFO_OFFSET + 4) {\n"
                "        FTS_ERROR(\"upgrade/setting_nf/buf/len invalid\");\n"
                "        return -EINVAL;\n"
                "    }\n"
                "\n"
                "    /* get pram app length */",
            ),
            (
                "    pram_app_size = ((u32)code_len) * upg->setting_nf->length_coefficient;\n"
                "    FTS_INFO(\"pram app length in fact:%d\", pram_app_size);",
                "    pram_app_size = ((u32)code_len) * upg->setting_nf->length_coefficient;\n"
                "    if (pram_app_size < FTS_MIN_LEN || pram_app_size > len) {\n"
                "        FTS_ERROR(\"pram app size(%u) out of range(len:%u)\", pram_app_size, len);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    FTS_INFO(\"pram app length in fact:%d\", pram_app_size);",
            ),
            (
                "    if (!upg || !upg->setting_nf) {\n"
                "        FTS_ERROR(\"upgrade/setting_nf is null\");\n"
                "        return -EINVAL;\n"
                "    }\n"
                "\n"
                "    /* get dram data length */",
                "    if (!upg || !upg->setting_nf || !buf || len < FTS_APP_INFO_OFFSET + 0x0C) {\n"
                "        FTS_ERROR(\"upgrade/setting_nf/buf/len invalid\");\n"
                "        return -EINVAL;\n"
                "    }\n"
                "\n"
                "    /* get dram data length */",
            ),
            (
                "    dram_buf = buf + pram_app_size;\n"
                "    FTS_INFO(\"dram buf length in fact:%d,offset:%d\", dram_size, pram_app_size);",
                "    if (pram_app_size >= len || dram_size > len - pram_app_size) {\n"
                "        FTS_ERROR(\"dram size(%u)/offset(%u) out of range(len:%u)\",\n"
                "                  dram_size, pram_app_size, len);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    dram_buf = buf + pram_app_size;\n"
                "    FTS_INFO(\"dram buf length in fact:%d,offset:%d\", dram_size, pram_app_size);",
            ),
            (
                "    file_len = inode->i_size;\n"
                "    *file_buf = (u8 *)vmalloc(file_len);\n"
                "    if (NULL == *file_buf) {\n"
                "        FTS_ERROR(\"file buf malloc fail\");\n"
                "        filp_close(filp, NULL);\n"
                "        return -ENOMEM;\n"
                "    }\n"
                "    old_fs = get_fs();\n"
                "    set_fs(KERNEL_DS);\n"
                "    pos = 0;\n"
                "    ret = kernel_read(filp, *file_buf, file_len , &pos);\n"
                "    if (ret < 0)\n"
                "        FTS_ERROR(\"read file fail\");",
                "    file_len = inode->i_size;\n"
                "    if (file_len <= 0 || file_len > (16 * 1024 * 1024)) {\n"
                "        FTS_ERROR(\"invalid fw file len:%lld\", (long long)file_len);\n"
                "        filp_close(filp, NULL);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    *file_buf = (u8 *)vmalloc(file_len);\n"
                "    if (NULL == *file_buf) {\n"
                "        FTS_ERROR(\"file buf malloc fail\");\n"
                "        filp_close(filp, NULL);\n"
                "        return -ENOMEM;\n"
                "    }\n"
                "    old_fs = get_fs();\n"
                "    set_fs(KERNEL_DS);\n"
                "    pos = 0;\n"
                "    ret = kernel_read(filp, *file_buf, file_len, &pos);\n"
                "    if (ret < 0) {\n"
                "        FTS_ERROR(\"read file fail\");\n"
                "        vfree(*file_buf);\n"
                "        *file_buf = NULL;\n"
                "    }",
            ),
            (
                "    if (0 == ret) {\n"
                "        FTS_INFO(\"firmware(%s) request successfully\", fwname);\n"
                "        *file_buf = vmalloc(fw->size);",
                "    if (0 == ret) {\n"
                "        FTS_INFO(\"firmware(%s) request successfully\", fwname);\n"
                "        if (!fw->size) {\n"
                "            release_firmware(fw);\n"
                "            return -EINVAL;\n"
                "        }\n"
                "        *file_buf = vmalloc(fw->size);",
            ),
            (
                "        ret = fts_fw_write_start(upg->fw + app_offset, upg->fw_length, true);",
                "        if (app_offset >= upg->fw_length) {\n"
                "            FTS_ERROR(\"invalid app_offset:0x%x fw_len:0x%x\", app_offset, upg->fw_length);\n"
                "            upg->ts_data->fw_loading = 0;\n"
                "            return -EINVAL;\n"
                "        }\n"
                "        ret = fts_fw_write_start(upg->fw + app_offset, upg->fw_length - app_offset, true);",
            ),
            (
                "    if (!upg || !upg->fw) {\n"
                "        FTS_ERROR(\"upg/fw is null\");\n"
                "        return -EINVAL;\n"
                "    }",
                "    if (!upg || !upg->fw || !upg->ts_data || !upg->module_info) {\n"
                "        FTS_ERROR(\"upg/fw/ts_data/module_info is null\");\n"
                "        return -EINVAL;\n"
                "    }",
            ),
            (
                "    snprintf(fwname, FILE_NAME_LENGTH, \"%s%s.bin\", \\\n"
                "             FTS_FW_NAME_PREX_WITH_REQUEST, \\\n"
                "             upg->module_info->vendor_name);\n"
                "\n"
                "    ret = request_firmware(&fw, fwname, upg->ts_data->dev);\n"
                "    if (0 == ret) {\n"
                "        FTS_INFO(\"firmware(%s) request successfully\", fwname);\n"
                "        tmpbuf = vmalloc(fw->size);",
                "    if (!upg || !upg->ts_data || !upg->module_info)\n"
                "        return -EINVAL;\n"
                "    snprintf(fwname, FILE_NAME_LENGTH, \"%s%s.bin\", \\\n"
                "             FTS_FW_NAME_PREX_WITH_REQUEST, \\\n"
                "             upg->module_info->vendor_name);\n"
                "\n"
                "    ret = request_firmware(&fw, fwname, upg->ts_data->dev);\n"
                "    if (0 == ret) {\n"
                "        FTS_INFO(\"firmware(%s) request successfully\", fwname);\n"
                "        if (!fw->size) {\n"
                "            release_firmware(fw);\n"
                "            return -EINVAL;\n"
                "        }\n"
                "        tmpbuf = vmalloc(fw->size);",
            ),
            (
                "    cancel_work_sync(&ts_data->fwupg_work);\n"
                "\n"
                "    if (fwupgrade) {",
                "    if (fwupgrade) {\n"
                "        if (ts_data)\n"
                "            cancel_work_sync(&ts_data->fwupg_work);",
            ),
        ],
    )

    # =========================================================================
    # 16. drivers/input/touchscreen/focaltech_3680/focaltech_gesture.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_gesture.c",
        "/* COS17_R11_W4A_FTS_GESTURE_FIX */",
        "focaltech_gesture.c uninit reg_value/state fix, NULL & touch_size bounds",
        [
            (
                "    mutex_lock(&ts_data->input_dev->mutex);\n"
                "    fts_read_reg(FTS_REG_GESTURE_EN, &val);",
                "    if (!ts_data || !ts_data->input_dev) /* COS17_R11_W4A_FTS_GESTURE_FIX */\n"
                "        return -ENODEV;\n"
                "    mutex_lock(&ts_data->input_dev->mutex);\n"
                "    fts_read_reg(FTS_REG_GESTURE_EN, &val);",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "\n"
                "    mutex_lock(&ts_data->input_dev->mutex);\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "\n"
                "    if (!ts_data || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    mutex_lock(&ts_data->input_dev->mutex);\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev = ts_data->input_dev;\n"
                "    struct fts_gesture_st *gesture = &fts_gesture_data;",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev;\n"
                "    struct fts_gesture_st *gesture = &fts_gesture_data;\n"
                "\n"
                "    if (!ts_data || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    input_dev = ts_data->input_dev;",
            ),
            (
                "    mutex_lock(&ts_data->input_dev->mutex);\n"
                "    count = scnprintf(buf, PAGE_SIZE, \"gesture bmode:%d\\n\",",
                "    if (!ts_data || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    mutex_lock(&ts_data->input_dev->mutex);\n"
                "    count = scnprintf(buf, PAGE_SIZE, \"gesture bmode:%d\\n\",",
            ),
            (
                "    struct input_dev *input_dev = ts_data->input_dev;\n"
                "    struct fts_gesture_st *gesture = &fts_gesture_data;\n"
                "\n"
                "    if (!ts_data->gesture_support) {",
                "    struct input_dev *input_dev;\n"
                "    struct fts_gesture_st *gesture = &fts_gesture_data;\n"
                "\n"
                "    if (!ts_data || !ts_data->input_dev || !touch_buf)\n"
                "        return -EINVAL;\n"
                "    input_dev = ts_data->input_dev;\n"
                "\n"
                "    if (!ts_data->gesture_support) {",
            ),
            (
                "void fts_fod_recovery()\n"
                "{\n"
                "    FTS_FUNC_ENTER();\n"
                "    if (fts_data->suspended) {",
                "void fts_fod_recovery(void)\n"
                "{\n"
                "    FTS_FUNC_ENTER();\n"
                "    if (!fts_data)\n"
                "        return;\n"
                "    if (fts_data->suspended) {",
            ),
            (
                "int fts_fod_reg_write(u8 mask, bool enable)\n"
                "{\n"
                "    int i;\n"
                "    u8 state;\n"
                "    u8 reg_value;\n"
                "    u8 reg_value_last_time;\n"
                "\n"
                "\n"
                "    for (i = 0; i < 5; i++) {\n"
                "        fts_read_reg(FTS_REG_GESTURE_SUPPORT, &reg_value);",
                "int fts_fod_reg_write(u8 mask, bool enable)\n"
                "{\n"
                "    int i;\n"
                "    u8 state = 0;\n"
                "    u8 reg_value = 0;\n"
                "    u8 reg_value_last_time = 0;\n"
                "\n"
                "    for (i = 0; i < 5; i++) {\n"
                "        if (fts_read_reg(FTS_REG_GESTURE_SUPPORT, &reg_value) < 0)\n"
                "            continue;",
            ),
            (
                "        fts_read_reg(FTS_REG_GESTURE_SUPPORT, &state);\n"
                "        if (state == reg_value)\n"
                "            break;",
                "        if (fts_read_reg(FTS_REG_GESTURE_SUPPORT, &state) < 0)\n"
                "            continue;\n"
                "        if (state == reg_value)\n"
                "            break;",
            ),
            (
                "int fts_gesture_reg_write(u8 mask, bool enable)\n"
                "{\n"
                "    int i;\n"
                "    u8 state;\n"
                "    u8 reg_value;\n"
                "\n"
                "    for (i = 0; i < 5; i++) {\n"
                "        fts_read_reg(FTS_REG_GESTURE_EN, &reg_value);",
                "int fts_gesture_reg_write(u8 mask, bool enable)\n"
                "{\n"
                "    int i;\n"
                "    u8 state = 0;\n"
                "    u8 reg_value = 0;\n"
                "\n"
                "    for (i = 0; i < 5; i++) {\n"
                "        if (fts_read_reg(FTS_REG_GESTURE_EN, &reg_value) < 0)\n"
                "            continue;",
            ),
            (
                "        fts_read_reg(FTS_REG_GESTURE_EN, &state);\n"
                "        if (state == reg_value)\n"
                "            break;",
                "        if (fts_read_reg(FTS_REG_GESTURE_EN, &state) < 0)\n"
                "            continue;\n"
                "        if (state == reg_value)\n"
                "            break;",
            ),
            (
                "        FTS_INFO(\"ic type:0x%02x,GESTURE_BM_TOUCH\", ts_data->ic_info.ids.type);\n"
                "        ts_data->touch_size += FTS_GESTURE_DATA_LEN;\n"
                "        ts_data->gesture_bmode = GESTURE_BM_TOUCH;",
                "        FTS_INFO(\"ic type:0x%02x,GESTURE_BM_TOUCH\", ts_data->ic_info.ids.type);\n"
                "        if (ts_data->touch_size + FTS_GESTURE_DATA_LEN <= FTS_MAX_TOUCH_BUF) {\n"
                "            ts_data->touch_size += FTS_GESTURE_DATA_LEN;\n"
                "            ts_data->gesture_bmode = GESTURE_BM_TOUCH;\n"
                "        }",
            ),
            (
                "int fts_gesture_exit(struct fts_ts_data *ts_data)\n"
                "{\n"
                "    FTS_FUNC_ENTER();\n"
                "    sysfs_remove_group(&ts_data->dev->kobj, &fts_gesture_group);",
                "int fts_gesture_exit(struct fts_ts_data *ts_data)\n"
                "{\n"
                "    FTS_FUNC_ENTER();\n"
                "    if (ts_data && ts_data->dev)\n"
                "        sysfs_remove_group(&ts_data->dev->kobj, &fts_gesture_group);",
            ),
        ],
    )

    # =========================================================================
    # 17. drivers/input/touchscreen/focaltech_3680/focaltech_point_report_check.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_point_report_check.c",
        "/* COS17_R11_W4A_FTS_PRC_FIX */",
        "focaltech_point_report_check.c workqueue and NULL guards",
        [
            (
                "        } else {\n"
                "            queue_delayed_work(ts_data->ts_workqueue, &ts_data->prc_work,",
                "        } else if (ts_data->ts_workqueue) { /* COS17_R11_W4A_FTS_PRC_FIX */\n"
                "            queue_delayed_work(ts_data->ts_workqueue, &ts_data->prc_work,",
            ),
            (
                "    if (ts_data->prc_support && !ts_data->prc_mode && !ts_data->suspended) {\n"
                "        queue_delayed_work(ts_data->ts_workqueue, &ts_data->prc_work,",
                "    if (ts_data && ts_data->ts_workqueue && ts_data->prc_support &&\n"
                "        !ts_data->prc_mode && !ts_data->suspended) {\n"
                "        queue_delayed_work(ts_data->ts_workqueue, &ts_data->prc_work,",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {\n"
                "        FTS_DEBUG(\"enable prc\");",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev;\n"
                "\n"
                "    if (!ts_data || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    if (FTS_SYSFS_ECHO_ON(buf)) {\n"
                "        FTS_DEBUG(\"enable prc\");",
            ),
            (
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    count = snprintf(buf, PAGE_SIZE, \"PRC: %s\\n\", \\",
                "    struct fts_ts_data *ts_data = dev_get_drvdata(dev);\n"
                "    struct input_dev *input_dev;\n"
                "\n"
                "    if (!ts_data || !ts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    input_dev = ts_data->input_dev;\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    count = scnprintf(buf, PAGE_SIZE, \"PRC: %s\\n\", \\",
            ),
            (
                "int fts_point_report_check_exit(struct fts_ts_data *ts_data)\n"
                "{\n"
                "    FTS_FUNC_ENTER();\n"
                "    cancel_delayed_work_sync(&ts_data->prc_work);\n"
                "    sysfs_remove_file(&ts_data->dev->kobj, &dev_attr_fts_prc.attr);",
                "int fts_point_report_check_exit(struct fts_ts_data *ts_data)\n"
                "{\n"
                "    FTS_FUNC_ENTER();\n"
                "    if (!ts_data)\n"
                "        return 0;\n"
                "    cancel_delayed_work_sync(&ts_data->prc_work);\n"
                "    if (ts_data->dev)\n"
                "        sysfs_remove_file(&ts_data->dev->kobj, &dev_attr_fts_prc.attr);",
            ),
        ],
    )

    # =========================================================================
    # 18. drivers/input/touchscreen/focaltech_3680/focaltech_spi.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_spi.c",
        "/* COS17_R11_W4A_FTS_SPI_FIX */",
        "focaltech_spi.c direct txlen overflow, u32 wrap, rdata underflow, NULL & leak fixes",
        [
            (
                "    int ret = 0;\n"
                "    struct spi_device *spi = fts_data->spi;\n"
                "    struct spi_message msg;\n"
                "    struct spi_transfer xfer = {\n"
                "        .tx_buf = tx_buf,\n"
                "        .rx_buf = rx_buf,\n"
                "        .len    = len,\n"
                "    };",
                "    int ret = 0; /* COS17_R11_W4A_FTS_SPI_FIX */\n"
                "    struct spi_device *spi;\n"
                "    struct spi_message msg;\n"
                "    struct spi_transfer xfer = {\n"
                "        .tx_buf = tx_buf,\n"
                "        .rx_buf = rx_buf,\n"
                "        .len    = len,\n"
                "    };\n"
                "\n"
                "    if (!fts_data || !fts_data->spi)\n"
                "        return -ENODEV;\n"
                "    spi = fts_data->spi;",
            ),
            (
                "    for (i = 0; i < size; i++)\n"
                "        count += snprintf(tmpbuf + count, 1024 - count, \"%02X \", data[i]);",
                "    for (i = 0; i < size; i++)\n"
                "        count += scnprintf(tmpbuf + count, 1024 - count, \"%02X \", data[i]);",
            ),
            (
                "static int rdata_check(u8 *rdata, u32 rlen)\n"
                "{\n"
                "    u16 crc_calc = 0;\n"
                "    u16 crc_read = 0;\n"
                "\n"
                "    crckermit(rdata, rlen - 2, &crc_calc);",
                "static int rdata_check(u8 *rdata, u32 rlen)\n"
                "{\n"
                "    u16 crc_calc = 0;\n"
                "    u16 crc_read = 0;\n"
                "\n"
                "    if (!rdata || rlen < 2)\n"
                "        return -EINVAL;\n"
                "    crckermit(rdata, rlen - 2, &crc_calc);",
            ),
            (
                "    u32 txlen = 0;\n"
                "    u32 txlen_need = writelen + SPI_HEADER_LENGTH + ts_data->dummy_byte;\n"
                "    u32 datalen = writelen - 1;\n"
                "\n"
                "    if (!writebuf || !writelen) {\n"
                "        FTS_ERROR(\"writebuf/len is invalid\");\n"
                "        return -EINVAL;\n"
                "    }",
                "    u32 txlen = 0;\n"
                "    u32 txlen_need;\n"
                "    u32 datalen;\n"
                "\n"
                "    if (!ts_data || !ts_data->bus_tx_buf || !ts_data->bus_rx_buf)\n"
                "        return -ENODEV;\n"
                "    if (!writebuf || !writelen ||\n"
                "        writelen > UINT_MAX - SPI_HEADER_LENGTH - ts_data->dummy_byte) {\n"
                "        FTS_ERROR(\"writebuf/len is invalid\");\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    txlen_need = writelen + SPI_HEADER_LENGTH + ts_data->dummy_byte;\n"
                "    datalen = writelen - 1;",
            ),
            (
                "    u32 txlen = 0;\n"
                "    u32 txlen_need = datalen + SPI_HEADER_LENGTH + ts_data->dummy_byte;\n"
                "    u8 ctrl = READ_CMD;\n"
                "    u32 dp = 0;\n"
                "\n"
                "    if (!cmd || !cmdlen || !data || !datalen) {\n"
                "        FTS_ERROR(\"cmd/cmdlen/data/datalen is invalid\");\n"
                "        return -EINVAL;\n"
                "    }",
                "    u32 txlen = 0;\n"
                "    u32 txlen_need;\n"
                "    u8 ctrl = READ_CMD;\n"
                "    u32 dp = 0;\n"
                "\n"
                "    if (!ts_data || !ts_data->bus_tx_buf || !ts_data->bus_rx_buf)\n"
                "        return -ENODEV;\n"
                "    if (!cmd || !cmdlen || !data || !datalen ||\n"
                "        datalen > UINT_MAX - SPI_HEADER_LENGTH - ts_data->dummy_byte) {\n"
                "        FTS_ERROR(\"cmd/cmdlen/data/datalen is invalid\");\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    txlen_need = datalen + SPI_HEADER_LENGTH + ts_data->dummy_byte;",
            ),
            (
                "    bool read_cmd = (readbuf && readlen) ? 1 : 0;\n"
                "    u32 txlen = (read_cmd) ? readlen : writelen;\n"
                "\n"
                "    if (!writebuf || !writelen) {\n"
                "        FTS_ERROR(\"writebuf/len is invalid\");\n"
                "        return -EINVAL;\n"
                "    }",
                "    bool read_cmd = (readbuf && readlen) ? 1 : 0;\n"
                "    u32 txlen = max_t(u32, writelen, read_cmd ? readlen : 0);\n"
                "\n"
                "    if (!ts_data || !ts_data->bus_tx_buf || !ts_data->bus_rx_buf)\n"
                "        return -ENODEV;\n"
                "    if (!writebuf || !writelen) {\n"
                "        FTS_ERROR(\"writebuf/len is invalid\");\n"
                "        return -EINVAL;\n"
                "    }",
            ),
            (
                "    if (ret < 0) {\n"
                "        FTS_ERROR(\"data read(addr:%x) fail,status:%x,ret:%d\", txbuf[0], rxbuf[3], ret);\n"
                "        goto err_spi_dir;\n"
                "    }\n"
                "\n"
                "    if (read_cmd) {\n"
                "        memcpy(readbuf, rxbuf, txlen);\n"
                "    }",
                "    if (ret < 0) {\n"
                "        FTS_ERROR(\"data read(addr:%x) fail,status:%x,ret:%d\",\n"
                "                  txbuf[0], txlen >= 4 ? rxbuf[3] : 0, ret);\n"
                "        goto err_spi_dir;\n"
                "    }\n"
                "\n"
                "    if (read_cmd) {\n"
                "        memcpy(readbuf, rxbuf, readlen);\n"
                "    }",
            ),
            (
                "    ts_data->bus_rx_buf = kzalloc(SPI_BUF_LENGTH, GFP_KERNEL);\n"
                "    if (NULL == ts_data->bus_rx_buf) {\n"
                "        FTS_ERROR(\"failed to allocate memory for bus_rx_buf\");\n"
                "        return -ENOMEM;\n"
                "    }",
                "    ts_data->bus_rx_buf = kzalloc(SPI_BUF_LENGTH, GFP_KERNEL);\n"
                "    if (NULL == ts_data->bus_rx_buf) {\n"
                "        FTS_ERROR(\"failed to allocate memory for bus_rx_buf\");\n"
                "        kfree(ts_data->bus_tx_buf);\n"
                "        ts_data->bus_tx_buf = NULL;\n"
                "        return -ENOMEM;\n"
                "    }",
            ),
        ],
    )

    # =========================================================================
    # 19. drivers/input/touchscreen/focaltech_3680/focaltech_test/focaltech_test.c
    # =========================================================================
    _apply_anchor_patch_with_bulk(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_test/focaltech_test.c",
        "/* COS17_R11_W4A_FTS_TEST_FIX */",
        "focaltech_test.c datadump/fwname/item_count/div0/scnprintf/leak fixes",
        [
            (
                "    tmpline = line_num ? line_num : length;",
                "    tmpline = (line_num > 0) ? line_num : length; /* COS17_R11_W4A_FTS_TEST_FIX */",
            ),
            (
                "        for (j = 0; j < tmpline; j++) {\n"
                "            cnt += snprintf(tmpbuf + cnt, tmplen - cnt, \"%5d \", buffer[i + j]);",
                "        for (j = 0; j < tmpline; j++) {\n"
                "            cnt += scnprintf(tmpbuf + cnt, tmplen - cnt, \"%5d \", buffer[i + j]);",
            ),
            (
                "    int byte_num = readlen;\n"
                "\n"
                "    packet_num = byte_num / BYTES_PER_TIME;",
                "    int byte_num = readlen;\n"
                "\n"
                "    if (!readbuf || readlen <= 0)\n"
                "        return -EINVAL;\n"
                "    packet_num = byte_num / BYTES_PER_TIME;",
            ),
            (
                "    int byte_num = writelen;\n"
                "\n"
                "    data = fts_malloc(BYTES_PER_TIME + 1);",
                "    int byte_num = writelen;\n"
                "\n"
                "    if (!writebuf || writelen <= 0)\n"
                "        return -EINVAL;\n"
                "    data = fts_malloc(BYTES_PER_TIME + 1);",
            ),
            (
                "int read_mass_data(u8 addr, int byte_num, int *buf)\n"
                "{\n"
                "    int ret = 0;\n"
                "    int i = 0;\n"
                "    u8 *data = NULL;\n"
                "\n"
                "    data = (u8 *)fts_malloc(byte_num * sizeof(u8));",
                "int read_mass_data(u8 addr, int byte_num, int *buf)\n"
                "{\n"
                "    int ret = 0;\n"
                "    int i = 0;\n"
                "    u8 *data = NULL;\n"
                "\n"
                "    if (!buf || byte_num <= 0 || (byte_num & 1))\n"
                "        return -EINVAL;\n"
                "    data = (u8 *)fts_malloc(byte_num * sizeof(u8));",
            ),
            (
                "int read_mass_data_u16(u8 addr, int byte_num, int *buf)\n"
                "{\n"
                "    int ret = 0;\n"
                "    int i = 0;\n"
                "    u8 *data = NULL;\n"
                "\n"
                "    data = (u8 *)fts_malloc(byte_num * sizeof(u8));",
                "int read_mass_data_u16(u8 addr, int byte_num, int *buf)\n"
                "{\n"
                "    int ret = 0;\n"
                "    int i = 0;\n"
                "    u8 *data = NULL;\n"
                "\n"
                "    if (!buf || byte_num <= 0 || (byte_num & 1))\n"
                "        return -EINVAL;\n"
                "    data = (u8 *)fts_malloc(byte_num * sizeof(u8));",
            ),
            (
                "    data = (u8 *)fts_malloc(byte_num * sizeof(u8));\n"
                "    if (NULL == data) {\n"
                "        FTS_TEST_SAVE_ERR(\"cb buffer malloc fail\\n\");",
                "    if (!cb_buf || byte_num <= 0)\n"
                "        return -EINVAL;\n"
                "    data = (u8 *)fts_malloc(byte_num * sizeof(u8));\n"
                "    if (NULL == data) {\n"
                "        FTS_TEST_SAVE_ERR(\"cb buffer malloc fail\\n\");",
            ),
            (
                "    cb = (u8 *)fts_malloc(byte_num * sizeof(u8));\n"
                "    if (NULL == cb) {\n"
                "        FTS_TEST_SAVE_ERR(\"malloc memory for cb buffer fail\\n\");",
                "    if (!cb_buf || byte_num <= 0 || (mode == DATA_TWO_BYTE && (byte_num & 1)))\n"
                "        return -EINVAL;\n"
                "    cb = (u8 *)fts_malloc(byte_num * sizeof(u8));\n"
                "    if (NULL == cb) {\n"
                "        FTS_TEST_SAVE_ERR(\"malloc memory for cb buffer fail\\n\");",
            ),
            (
                "    if (!data || !tdata->node_valid) {\n"
                "        FTS_TEST_SAVE_ERR(\"data/node_valid is null\\n\");\n"
                "        return false;\n"
                "    }",
                "    if (!data || !tdata->node_valid || rx <= 0 || node_va < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"data/node_valid/rx invalid\\n\");\n"
                "        return false;\n"
                "    }",
            ),
            (
                "    if (!data || !min || !max || !tdata->node_valid) {\n"
                "        FTS_TEST_SAVE_ERR(\"data/min/max/node_valid is null\\n\");\n"
                "        return false;\n"
                "    }",
                "    if (!data || !min || !max || !tdata->node_valid || rx <= 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"data/min/max/node_valid/rx invalid\\n\");\n"
                "        return false;\n"
                "    }",
            ),
            (
                "    FTS_TEST_FUNC_ENTER();\n"
                "    memset(filepath, 0, sizeof(filepath));\n"
                "    snprintf(filepath, FILE_NAME_LENGTH, \"%s%s\", FTS_INI_FILE_PATH, file_name);",
                "    FTS_TEST_FUNC_ENTER();\n"
                "    if (!file_name || !data_buf || len <= 0)\n"
                "        return -EINVAL;\n"
                "    memset(filepath, 0, sizeof(filepath));\n"
                "    snprintf(filepath, FILE_NAME_LENGTH, \"%s%s\", FTS_INI_FILE_PATH, file_name);",
            ),
            (
                "        if (info->datalen > node_num) {\n"
                "            data_count = (info->datalen - 1 ) / node_num + 1;\n"
                "            tx = (node_num - 1 ) / rx + 1;\n"
                "        } else {\n"
                "            data_count = 1;\n"
                "            tx = ((info->datalen - 1) / rx) + 1;\n"
                "        }",
                "        if (rx <= 0 || node_num <= 0 || info->datalen <= 0)\n"
                "            continue;\n"
                "        if (info->datalen > node_num) {\n"
                "            data_count = (info->datalen - 1) / node_num + 1;\n"
                "            tx = (node_num - 1) / rx + 1;\n"
                "        } else {\n"
                "            data_count = 1;\n"
                "            tx = ((info->datalen - 1) / rx) + 1;\n"
                "        }",
            ),
            (
                "                if (((j + 1) % tdata->node.rx_num) == 0) {\n"
                "                    csv_length += snprintf(csv_buffer + csv_length, \\",
                "                if (tdata->node.rx_num > 0 &&\n"
                "                    ((j + 1) % tdata->node.rx_num) == 0) {\n"
                "                    csv_length += scnprintf(csv_buffer + csv_length, \\",
            ),
            (
                "    struct fts_test_data *td = &tdata->testdata;\n"
                "    struct item_info *info = &td->info[td->item_count];\n"
                "\n"
                "    if (!name || !data) {\n"
                "        FTS_TEST_ERROR(\"name/data is null\");\n"
                "        return ;\n"
                "    }",
                "    struct fts_test_data *td = &tdata->testdata;\n"
                "    struct item_info *info;\n"
                "\n"
                "    if (!name || !data || td->item_count < 0 ||\n"
                "        td->item_count >= TEST_ITEM_COUNT_MAX) {\n"
                "        FTS_TEST_ERROR(\"name/data/item_count invalid\");\n"
                "        return;\n"
                "    }\n"
                "    info = &td->info[td->item_count];",
            ),
            (
                "    FTS_TEST_DBG(\"name:%s,len:%d\", name, datalen);\n"
                "    info->data = fts_malloc(datalen * sizeof(int));",
                "    if (datalen <= 0) {\n"
                "        FTS_TEST_ERROR(\"invalid datalen:%d for %s\", datalen, name);\n"
                "        return;\n"
                "    }\n"
                "    FTS_TEST_DBG(\"name:%s,len:%d\", name, datalen);\n"
                "    info->data = fts_malloc(datalen * sizeof(int));",
            ),
            (
                "    if (ts_data->suspended) {\n"
                "        FTS_INFO(\"In suspend, no test, return now\");\n"
                "        return -EINVAL;\n"
                "    }\n"
                "\n"
                "    memset(fwname, 0, sizeof(fwname));\n"
                "    snprintf(fwname, FILE_NAME_LENGTH, \"%s\", buf);\n"
                "    fwname[count - 1] = '\\0';",
                "    if (!ts_data || !ts_data->input_dev || !buf ||\n"
                "        !count || count >= FILE_NAME_LENGTH)\n"
                "        return -EINVAL;\n"
                "    if (ts_data->suspended) {\n"
                "        FTS_INFO(\"In suspend, no test, return now\");\n"
                "        return -EINVAL;\n"
                "    }\n"
                "\n"
                "    memset(fwname, 0, sizeof(fwname));\n"
                "    memcpy(fwname, buf, count);\n"
                "    fwname[count - 1] = '\\0';",
            ),
            (
                "    input_dev = ts_data->input_dev;\n"
                "\n"
                "    if (!tdata || !tdata->func || !count || count > 6) {\n"
                "        ret = -EINVAL;\n"
                "        goto out;\n"
                "    }\n"
                "\n"
                "    if (copy_from_user(tmp, buf, count)) {\n"
                "        ret = -EFAULT;\n"
                "        goto out;\n"
                "    }\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    fts_irq_disable();\n"
                "    /* test initialize */\n"
                "    ret = fts_test_main_init();\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_ERROR(\"fts_test_main_init error.\");\n"
                "        goto test_err;\n"
                "    }\n"
                "\n"
                "    ret = fts_test_get_testparams(ini_file_name);\n"
                "\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_ERROR(\"get testparam fail\");\n"
                "        goto test_err;\n"
                "    }\n"
                "\n"
                "    if (!strncmp(tmp, \"short\", 5) && tdata->func->short_test)\n"
                "        tp_selftest_result = tdata->func->short_test();\n"
                "    else if (!strncmp(tmp, \"open\", 4) && tdata->func->open_test)\n"
                "        tp_selftest_result = tdata->func->open_test();\n"
                "    else if (!strncmp(tmp, \"i2c\", 3))\n"
                "        tp_selftest_result = tdata->func->spi_test();",
                "    input_dev = ts_data->input_dev;\n"
                "\n"
                "    if (!input_dev || !tdata || !tdata->func || !count || count > 6) {\n"
                "        ret = -EINVAL;\n"
                "        goto out;\n"
                "    }\n"
                "\n"
                "    if (copy_from_user(tmp, buf, count)) {\n"
                "        ret = -EFAULT;\n"
                "        goto out;\n"
                "    }\n"
                "\n"
                "    mutex_lock(&input_dev->mutex);\n"
                "    fts_irq_disable();\n"
                "    /* test initialize */\n"
                "    ret = fts_test_main_init();\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_ERROR(\"fts_test_main_init error.\");\n"
                "        fts_free_test_memory();\n"
                "        goto test_err;\n"
                "    }\n"
                "\n"
                "    ret = fts_test_get_testparams(ini_file_name);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_ERROR(\"get testparam fail\");\n"
                "        fts_free_test_memory();\n"
                "        enter_work_mode();\n"
                "        goto test_err;\n"
                "    }\n"
                "\n"
                "    if (!strncmp(tmp, \"short\", 5) && tdata->func->short_test)\n"
                "        tp_selftest_result = tdata->func->short_test();\n"
                "    else if (!strncmp(tmp, \"open\", 4) && tdata->func->open_test)\n"
                "        tp_selftest_result = tdata->func->open_test();\n"
                "    else if (!strncmp(tmp, \"i2c\", 3) && tdata->func->spi_test)\n"
                "        tp_selftest_result = tdata->func->spi_test();",
            ),
            (
                "    input_dev = ts_data->input_dev;\n"
                "    FTS_TEST_FUNC_ENTER();\n"
                "    if (ts_data->suspended) { /* COS17_R2_FTS_TEST_LOCK_FIX */",
                "    if (!tdata || !tdata->func || !ts_data || !ts_data->input_dev) {\n"
                "        ret = -ENODEV;\n"
                "        goto out_free;\n"
                "    }\n"
                "    input_dev = ts_data->input_dev;\n"
                "    FTS_TEST_FUNC_ENTER();\n"
                "    if (ts_data->suspended) { /* COS17_R2_FTS_TEST_LOCK_FIX */",
            ),
            (
                "    /*********************GET RAWDATA*********************/\n"
                "    if (tdata->func->data_dump) {",
                "    if (tdata->node.tx_num <= 0 || tdata->node.rx_num <= 0 ||\n"
                "        (size_t)tdata->node.tx_num * tdata->node.rx_num > (PAGE_SIZE * 2) / sizeof(int)) {\n"
                "        FTS_TEST_ERROR(\"node size exceeds datadump buffer: %d x %d\",\n"
                "                       tdata->node.tx_num, tdata->node.rx_num);\n"
                "        ret = -EINVAL;\n"
                "        goto out;\n"
                "    }\n"
                "\n"
                "    /*********************GET RAWDATA*********************/\n"
                "    if (tdata->func->data_dump) {",
            ),
            (
                "    if (NULL == fts_ftest->func) {\n"
                "        FTS_TEST_ERROR(\"no test function match, can't test\");\n"
                "        return -ENODATA;\n"
                "    }",
                "    if (NULL == fts_ftest->func) {\n"
                "        FTS_TEST_ERROR(\"no test function match, can't test\");\n"
                "        kfree(fts_ftest);\n"
                "        fts_ftest = NULL;\n"
                "        return -ENODATA;\n"
                "    }",
            ),
        ],
        [
            ("snprintf(csv_buffer + csv_length,", "scnprintf(csv_buffer + csv_length,", 8),
            ("snprintf(line2_buffer + line2_length,", "scnprintf(line2_buffer + line2_length,", 1),
        ],
    )

    # =========================================================================
    # 20. drivers/input/touchscreen/focaltech_3680/focaltech_test/focaltech_test_ini.c
    #     (Non-UTF-8 GBK bytes 0xa3 0xac in line 2 header comment!)
    # =========================================================================
    _apply_anchor_patch_latin1(
        kroot,
        "drivers/input/touchscreen/focaltech_3680/focaltech_test/focaltech_test_ini.c",
        "/* COS17_R11_W4A_FTS_TEST_INI_FIX */",
        "focaltech_test_ini.c line/keyword/detail_thr/ic_name/div0/size bounds",
        [
            (
                "    fsize = inode->i_size;\n"
                "    old_fs = get_fs();\n"
                "    set_fs(KERNEL_DS);\n"
                "    pos = 0;\n"
                "    kernel_read(pfile, config_buf, fsize, &pos);\n"
                "    filp_close(pfile, NULL);\n"
                "    set_fs(old_fs);\n"
                "\n"
                "    FTS_TEST_FUNC_EXIT();\n"
                "    return 0;",
                "    fsize = inode->i_size; /* COS17_R11_W4A_FTS_TEST_INI_FIX */\n"
                "    if (fsize <= 0 || fsize > (4 * 1024 * 1024)) {\n"
                "        filp_close(pfile, NULL);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    old_fs = get_fs();\n"
                "    set_fs(KERNEL_DS);\n"
                "    pos = 0;\n"
                "    if (kernel_read(pfile, config_buf, fsize, &pos) < 0) {\n"
                "        filp_close(pfile, NULL);\n"
                "        set_fs(old_fs);\n"
                "        return -EIO;\n"
                "    }\n"
                "    filp_close(pfile, NULL);\n"
                "    set_fs(old_fs);\n"
                "\n"
                "    FTS_TEST_FUNC_EXIT();\n"
                "    return 0;",
            ),
            (
                "    if (inisize <= 0) {\n"
                "        FTS_TEST_ERROR(\"get ini file size fail\");\n"
                "        return -ENODATA;\n"
                "    }",
                "    if (inisize <= 0 || inisize > (4 * 1024 * 1024)) {\n"
                "        FTS_TEST_ERROR(\"get ini file size fail\");\n"
                "        return -ENODATA;\n"
                "    }",
            ),
            (
                "    ret = fts_test_read_ini_data(fwname, ini->data);\n"
                "    if (ret) {\n"
                "        FTS_TEST_ERROR(\"read ini file fail\");\n"
                "        return -ENODATA;\n"
                "    }",
                "    ret = fts_test_read_ini_data(fwname, ini->data);\n"
                "    if (ret) {\n"
                "        FTS_TEST_ERROR(\"read ini file fail\");\n"
                "        vfree(ini->data);\n"
                "        ini->data = NULL;\n"
                "        ini->length = 0;\n"
                "        return -ENODATA;\n"
                "    }",
            ),
            (
                "    struct device *dev = &fts_data->input_dev->dev;\n"
                "\n"
                "#if !FTS_INI_REQUEST_SUPPORT\n"
                "    return -EINVAL;\n"
                "#endif\n"
                "\n"
                "    ret = request_firmware(&fw, fwname, dev);\n"
                "    if (0 == ret) {\n"
                "        FTS_TEST_INFO(\"firmware request(%s) success\", fwname);\n"
                "        ini->data = vmalloc(fw->size + 1);",
                "    struct device *dev;\n"
                "\n"
                "#if !FTS_INI_REQUEST_SUPPORT\n"
                "    return -EINVAL;\n"
                "#endif\n"
                "    if (!fts_data || !fts_data->input_dev)\n"
                "        return -ENODEV;\n"
                "    dev = &fts_data->input_dev->dev;\n"
                "\n"
                "    ret = request_firmware(&fw, fwname, dev);\n"
                "    if (0 == ret) {\n"
                "        FTS_TEST_INFO(\"firmware request(%s) success\", fwname);\n"
                "        if (!fw->size) {\n"
                "            release_firmware(fw);\n"
                "            return -EINVAL;\n"
                "        }\n"
                "        ini->data = vmalloc(fw->size + 1);",
            ),
            (
                "static int ini_get_line(char *filedata, char *line_data, int *line_len)\n"
                "{\n"
                "    int i = 0;\n"
                "    int line_length = 0;\n"
                "    int type;\n"
                "\n"
                "    /* get a line data */\n"
                "    for (i = 0; i < MAX_INI_LINE_LEN; i++) {\n"
                "        if (('\\n' == filedata[i]) || ('\\r' == filedata[i])) {\n"
                "            line_data[line_length++] = '\\0';\n"
                "            if (('\\n' == filedata[i + 1]) || ('\\r' == filedata[i + 1])) {\n"
                "                line_length++;\n"
                "            }\n"
                "            break;\n"
                "        } else {\n"
                "            line_data[line_length++] = filedata[i];\n"
                "        }\n"
                "    }\n"
                "\n"
                "    if (i >= MAX_INI_LINE_LEN) {",
                "static int ini_get_line(char *filedata, int max_len, char *line_data, int *line_len)\n"
                "{\n"
                "    int i = 0;\n"
                "    int line_length = 0;\n"
                "    int type;\n"
                "\n"
                "    if (!filedata || !line_data || !line_len || max_len <= 0)\n"
                "        return -EINVAL;\n"
                "    /* get a line data */\n"
                "    for (i = 0; i < MAX_INI_LINE_LEN - 1 && i < max_len; i++) {\n"
                "        if (('\\n' == filedata[i]) || ('\\r' == filedata[i])) {\n"
                "            line_data[line_length++] = '\\0';\n"
                "            if (i + 1 < max_len &&\n"
                "                (('\\n' == filedata[i + 1]) || ('\\r' == filedata[i + 1]))) {\n"
                "                line_length++;\n"
                "            }\n"
                "            break;\n"
                "        } else {\n"
                "            line_data[line_length++] = filedata[i];\n"
                "        }\n"
                "    }\n"
                "\n"
                "    if (line_length == i && i >= max_len)\n"
                "        line_data[line_length] = '\\0';\n"
                "    else if (i >= MAX_INI_LINE_LEN - 1 && line_length == i)\n"
                "        line_data[line_length] = '\\0';\n"
                "    if (i >= MAX_INI_LINE_LEN - 1) {",
            ),
            (
                "        ret = ini_get_line(ini->data + pos, line_buffer, &line_len);",
                "        ret = ini_get_line(ini->data + pos, ini->length - pos, line_buffer, &line_len);\n"
                "        if (ret >= 0 && line_len <= 0)\n"
                "            break;",
            ),
            (
                "    if ((ini->section_num > 0) && (ini->section_num < MAX_INI_SECTION_NUM)) {\n"
                "        section = &ini->section[ini->section_num - 1];\n"
                "    }\n"
                "\n"
                "    if (NULL == section) {\n"
                "        FTS_TEST_ERROR(\"section is null\");\n"
                "        return -ENODATA;\n"
                "    }\n"
                "\n"
                "    offset = ini->keyword_num_total;\n"
                "    if (offset > MAX_KEYWORD_NUM) {\n"
                "        FTS_TEST_ERROR(\"keyword num(%d)>max(%d),please check MAX_KEYWORD_NUM\",\n"
                "                       ini->keyword_num_total, MAX_KEYWORD_NUM);\n"
                "        return -ENODATA;\n"
                "    }\n"
                "    memcpy(ini->tmp[offset].name, &line_buffer[0], i);\n"
                "    ini->tmp[offset].name[i] = '\\0';\n"
                "    memcpy(ini->tmp[offset].value, &line_buffer[i + 1], length - i - 1);\n"
                "    ini->tmp[offset].value[length - i - 1] = '\\0';",
                "    if ((ini->section_num > 0) && (ini->section_num <= MAX_INI_SECTION_NUM)) {\n"
                "        section = &ini->section[ini->section_num - 1];\n"
                "    }\n"
                "\n"
                "    if (NULL == section) {\n"
                "        FTS_TEST_ERROR(\"section is null\");\n"
                "        return -ENODATA;\n"
                "    }\n"
                "\n"
                "    offset = ini->keyword_num_total;\n"
                "    if (offset >= MAX_KEYWORD_NUM) {\n"
                "        FTS_TEST_ERROR(\"keyword num(%d)>=max(%d),please check MAX_KEYWORD_NUM\",\n"
                "                       ini->keyword_num_total, MAX_KEYWORD_NUM);\n"
                "        return -ENODATA;\n"
                "    }\n"
                "    if (i >= MAX_KEYWORD_NAME_LEN || (length - i - 1) >= MAX_KEYWORD_VALUE_LEN) {\n"
                "        FTS_TEST_ERROR(\"keyword name(%d) or value(%d) too long\",\n"
                "                       i, length - i - 1);\n"
                "        return -EINVAL;\n"
                "    }\n"
                "    memcpy(ini->tmp[offset].name, &line_buffer[0], i);\n"
                "    ini->tmp[offset].name[i] = '\\0';\n"
                "    memcpy(ini->tmp[offset].value, &line_buffer[i + 1], length - i - 1);\n"
                "    ini->tmp[offset].value[length - i - 1] = '\\0';",
            ),
            (
                "                    key_len = strlen(keyword->value);\n"
                "                    memcpy(value, keyword->value, key_len);",
                "                    key_len = strlen(keyword->value);\n"
                "                    if (key_len >= MAX_KEYWORD_VALUE_LEN)\n"
                "                        key_len = MAX_KEYWORD_VALUE_LEN - 1;\n"
                "                    memcpy(value, keyword->value, key_len);\n"
                "                    value[key_len] = '\\0';",
            ),
            (
                "        divider_pos = ini_get_string_value(\"SpecialSet\", str_temp, str);\n"
                "        if (divider_pos <= 0)\n"
                "            continue;",
                "        divider_pos = ini_get_string_value(\"SpecialSet\", str_temp, str);\n"
                "        if (divider_pos <= 0 || divider_pos >= MAX_KEYWORD_VALUE_LEN)\n"
                "            continue;",
            ),
            (
                "                str_tmp[index] = str[j];\n"
                "                index++;",
                "                if (index < MAX_KEYWORD_VALUE_ONE_LEN - 1) {\n"
                "                    str_tmp[index] = str[j];\n"
                "                    index++;\n"
                "                }",
            ),
            (
                "    if ((tdata->func->hwtype == IC_HW_INCELL) || (tdata->func->hwtype == IC_HW_MC_SC)) {\n"
                "        for (cnt = 0; cnt < node_num; cnt++) {",
                "    if (chy > 0 && ((tdata->func->hwtype == IC_HW_INCELL) || (tdata->func->hwtype == IC_HW_MC_SC))) {\n"
                "        for (cnt = 0; cnt < node_num; cnt++) {",
            ),
            (
                "    for (i = 0; i < type_size; i++) {\n"
                "        ic_types_len = strlen(ic_name);",
                "    for (i = 0; i < type_size; i++) {\n"
                "        ic_types_len = strlen(ic_types[i].ic_name);",
            ),
        ],
    )

    # =========================================================================
    # 21. drivers/input/touchscreen/focaltech_3680/focaltech_test/supported_ic/focaltech_test_ft5662.c
    # =========================================================================
    _apply_anchor_patch_with_bulk(
        kroot,
        patch_file,
        "drivers/input/touchscreen/focaltech_3680/focaltech_test/supported_ic/focaltech_test_ft5662.c",
        "/* COS17_R11_W4A_FTS_FT5662_FIX */",
        "focaltech_test_ft5662.c stack/heap snprintf, ft3658 leak/uninit, malloc/div0/restore_ret fixes",
        [
            (
                "    for (i = 0; i < ch_num; i++) {\n"
                "        if (res[i] < min_cc) {\n"
                "            ab_ch_num++;\n"
                "            ab_ch[ab_ch_num] = i;\n"
                "            *result = false;\n"
                "        }\n"
                "    }",
                "    for (i = 0; i < ch_num && ab_ch_num < SC_NUM_MAX; i++) { /* COS17_R11_W4A_FTS_FT5662_FIX */\n"
                "        if (res[i] < min_cc) {\n"
                "            ab_ch_num++;\n"
                "            ab_ch[ab_ch_num] = i;\n"
                "            *result = false;\n"
                "        }\n"
                "    }",
            ),
            (
                "    ab_ch_num = ab_ch[0];\n"
                "    ret = fts_test_write(FACTROY_REG_SHORT2_AB_CH, ab_ch, ab_ch_num + 1);",
                "    ab_ch_num = ab_ch[0];\n"
                "    if (ab_ch_num == 0) {\n"
                "        *result = true;\n"
                "        return 0;\n"
                "    }\n"
                "    if (ab_ch_num >= SC_NUM_MAX)\n"
                "        return -EINVAL;\n"
                "    ret = fts_test_write(FACTROY_REG_SHORT2_AB_CH, ab_ch, ab_ch_num + 1);",
            ),
            (
                "    ab_ch_num = ab_ch[0];\n"
                "    if (ab_ch_num < 2) {",
                "    ab_ch_num = ab_ch[0];\n"
                "    if (ab_ch_num >= SC_NUM_MAX)\n"
                "        return -EINVAL;\n"
                "    if (ab_ch_num < 2) {",
            ),
            (
                "    if (byte_num > SC_NUM_MAX) {",
                "    if (byte_num <= 0 || byte_num > SC_NUM_MAX) {",
            ),
            (
                "    if (!thr->scap_cb_on_min || !thr->scap_cb_on_max\n"
                "        || !thr->scap_cb_off_min || !thr->scap_cb_off_max\n"
                "        || !thr->scap_cb_hi_min || !thr->scap_cb_hi_max\n"
                "        || !thr->scap_cb_on_cf_min",
                "    if (!scap_cb || !result || !tdata->node_valid_sc ||\n"
                "        byte_num <= 0 || byte_num > SC_NUM_MAX ||\n"
                "        !thr->scap_cb_on_min || !thr->scap_cb_on_max\n"
                "        || !thr->scap_cb_off_min || !thr->scap_cb_off_max\n"
                "        || !thr->scap_cb_hi_min || !thr->scap_cb_hi_max\n"
                "        || !thr->scap_cb_on_cf_min",
            ),
            (
                "    if (!thr->scap_cb_on_min || !thr->scap_cb_on_max\n"
                "        || !thr->scap_cb_off_min || !thr->scap_cb_off_max\n"
                "        || !thr->scap_cb_hi_min || !thr->scap_cb_hi_max) {",
                "    if (!scap_cb || !result || !tdata->node_valid_sc ||\n"
                "        byte_num <= 0 || byte_num > SC_NUM_MAX ||\n"
                "        tdata->sc_node.rx_num < 0 || tdata->sc_node.rx_num >= byte_num ||\n"
                "        !thr->scap_cb_on_min || !thr->scap_cb_on_max\n"
                "        || !thr->scap_cb_off_min || !thr->scap_cb_off_max\n"
                "        || !thr->scap_cb_hi_min || !thr->scap_cb_hi_max) {",
            ),
            (
                "    /*show noise*/\n"
                "    FTS_TEST_INFO(\"null noise:%d\", null_noise[0]);\n"
                "    FTS_TEST_SAVE_INFO(\"null noise:%d\\n\", null_noise[0]);\n"
                "    for (i = 0; i < tdata->fre_num; i++) {\n"
                "        for (j = 0; j < tdata->node.rx_num; j++) {\n"
                "            cnt += snprintf(tmpbuf + cnt, 512 - cnt, \"%5d,\", \\",
                "    /*show noise*/\n"
                "    if (!tdata || !null_noise || tdata->node.rx_num <= 0)\n"
                "        return;\n"
                "    FTS_TEST_INFO(\"null noise:%d\", null_noise[0]);\n"
                "    FTS_TEST_SAVE_INFO(\"null noise:%d\\n\", null_noise[0]);\n"
                "    for (i = 0; i < tdata->fre_num; i++) {\n"
                "        for (j = 0; j < tdata->node.rx_num; j++) {\n"
                "            cnt += scnprintf(tmpbuf + cnt, sizeof(tmpbuf) - cnt, \"%5d,\", \\",
            ),
            (
                "    null_byte_num = tdata->node.rx_num * tdata->fre_num + 1;\n"
                "    FTS_TEST_INFO(\"null noise num:%d\", null_byte_num);\n"
                "    null_noise = kzalloc(null_byte_num * sizeof(int), GFP_KERNEL);",
                "    if (!tdata || tdata->node.rx_num <= 0 || tdata->node.rx_num > RX_NUM_MAX)\n"
                "        return -EINVAL;\n"
                "    null_byte_num = tdata->node.rx_num * tdata->fre_num + 1;\n"
                "    FTS_TEST_INFO(\"null noise num:%d\", null_byte_num);\n"
                "    null_noise = kcalloc(null_byte_num, sizeof(int), GFP_KERNEL);",
            ),
            (
                "restore_reg:\n"
                "    /* set the origin value */\n"
                "    ret = fts_test_write_reg(FACTORY_REG_FRE_LIST, fre);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"restore reg0A fail,ret=%d\\n\", ret);\n"
                "    }\n"
                "\n"
                "    /* wait fw state update */\n"
                "    ret = wait_state_update(TEST_RETVAL_AA);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"wait state update fail\\n\");\n"
                "    }\n"
                "\n"
                "    ret = fts_test_write_reg(FACTORY_REG_DATA_TYPE, data_type);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"set raw type fail,ret=%d\\n\", ret);\n"
                "    }",
                "restore_reg:\n"
                "    /* set the origin value without clobbering test error */\n"
                "    if (fts_test_write_reg(FACTORY_REG_FRE_LIST, fre) < 0)\n"
                "        FTS_TEST_SAVE_ERR(\"restore reg0A fail\\n\");\n"
                "\n"
                "    if (wait_state_update(TEST_RETVAL_AA) < 0)\n"
                "        FTS_TEST_SAVE_ERR(\"wait state update fail\\n\");\n"
                "\n"
                "    if (fts_test_write_reg(FACTORY_REG_DATA_TYPE, data_type) < 0)\n"
                "        FTS_TEST_SAVE_ERR(\"set raw type fail\\n\");",
            ),
            (
                "    struct mc_sc_threshold *thr = &fts_ftest->ic.mc_sc.thr;\n"
                "    bool result = false;\n"
                "    bool result2 = false;\n"
                "    bool result3 = false;\n"
                "\n"
                "    FTS_TEST_FUNC_ENTER();\n"
                "    FTS_TEST_SAVE_INFO(\"\\n============ Test Item: rawdata unfiormity test\\n\");\n"
                "    memset(tdata->buffer, 0, tdata->buffer_length);",
                "    struct mc_sc_threshold *thr = &tdata->ic.mc_sc.thr;\n"
                "    bool result = false;\n"
                "    bool result2 = false;\n"
                "    bool result3 = false;\n"
                "\n"
                "    FTS_TEST_FUNC_ENTER();\n"
                "    FTS_TEST_SAVE_INFO(\"\\n============ Test Item: rawdata unfiormity test\\n\");\n"
                "    if (!tdata->buffer || tdata->node.tx_num <= 0 || tdata->node.rx_num <= 0 ||\n"
                "        (size_t)tdata->node.node_num * sizeof(int) > tdata->buffer_length) {\n"
                "        ret = -EINVAL;\n"
                "        goto test_err;\n"
                "    }\n"
                "    memset(tdata->buffer, 0, tdata->buffer_length);",
            ),
            (
                "    if (!thr->tx_linearity_max || !thr->rx_linearity_max\n"
                "        || !tdata->node_valid) {",
                "    if (!thr->tx_linearity_min || !thr->tx_linearity_max\n"
                "        || !thr->rx_linearity_min || !thr->rx_linearity_max\n"
                "        || !tdata->node_valid) {",
            ),
            (
                "restore_reg:\n"
                "    /* set the origin value */\n"
                "    ret = fts_test_write_reg(FACTORY_REG_DATA_TYPE, data_type);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"set raw type fail,ret=%d\\n\", ret);\n"
                "    }\n"
                "\n"
                "    ret = fts_test_write_reg(FACTORY_REG_FRE_LIST, fre);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"restore 0x0A fail,ret=%d\\n\", ret);\n"
                "    }\n"
                "\n"
                "    /* wait fw state update */\n"
                "    ret = wait_state_update(TEST_RETVAL_AA);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"wait state update fail\\n\");\n"
                "    }",
                "restore_reg:\n"
                "    if (fts_test_write_reg(FACTORY_REG_DATA_TYPE, data_type) < 0)\n"
                "        FTS_TEST_SAVE_ERR(\"set raw type fail\\n\");\n"
                "\n"
                "    if (fts_test_write_reg(FACTORY_REG_FRE_LIST, fre) < 0)\n"
                "        FTS_TEST_SAVE_ERR(\"restore 0x0A fail\\n\");\n"
                "\n"
                "    if (wait_state_update(TEST_RETVAL_AA) < 0)\n"
                "        FTS_TEST_SAVE_ERR(\"wait state update fail\\n\");",
            ),
            (
                "restore_reg:\n"
                "    ret = fts_test_write_reg(FACTORY_REG_DATA_TYPE, data_type);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"set raw type fail,ret=%d\\n\", ret);\n"
                "    }\n"
                "\n"
                "test_err:\n"
                "    if (tmp_result && tmp2_result && tmp3_result) {",
                "restore_reg:\n"
                "    if (fts_test_write_reg(FACTORY_REG_DATA_TYPE, data_type) < 0)\n"
                "        FTS_TEST_SAVE_ERR(\"set raw type fail\\n\");\n"
                "\n"
                "test_err:\n"
                "    if (tmp_result && tmp2_result && tmp3_result) {",
            ),
            (
                "    if (ch_num >= SC_NUM_MAX) {\n"
                "        FTS_TEST_SAVE_ERR(\"sc_node ch_num(%d)>max(%d)\", ch_num, SC_NUM_MAX);\n"
                "        goto test_err;\n"
                "    }",
                "    if (ch_num <= 0 || ch_num >= SC_NUM_MAX) {\n"
                "        FTS_TEST_SAVE_ERR(\"sc_node ch_num(%d) invalid(max %d)\", ch_num, SC_NUM_MAX);\n"
                "        ret = -EINVAL;\n"
                "        goto test_err;\n"
                "    }",
            ),
            (
                "static int malloc_item_data(struct fts_test *tdata)\n"
                "{\n"
                "    tdata->item1_data = fts_malloc(tdata->node.node_num * sizeof(int));\n"
                "    if (!tdata->item1_data) {\n"
                "        FTS_TEST_SAVE_ERR(\"memory malloc fails\");\n"
                "        return -ENOMEM;\n"
                "    }\n"
                "\n"
                "    tdata->item2_data = fts_malloc(tdata->node.node_num * sizeof(int) * 2);\n"
                "    if (!tdata->item2_data) {\n"
                "        FTS_TEST_SAVE_ERR(\"memory malloc fails\");\n"
                "        return -ENOMEM;\n"
                "    }\n"
                "\n"
                "    tdata->item3_data = fts_malloc(tdata->sc_node.node_num * sizeof(int) * 6);\n"
                "    if (!tdata->item3_data) {\n"
                "        FTS_TEST_SAVE_ERR(\"memory malloc fails\");\n"
                "        return -ENOMEM;\n"
                "    }\n"
                "\n"
                "    tdata->item4_data = fts_malloc(tdata->sc_node.node_num * sizeof(int) * 3);\n"
                "    if (!tdata->item4_data) {\n"
                "        FTS_TEST_SAVE_ERR(\"memory malloc fails\");\n"
                "        return -ENOMEM;\n"
                "    }\n"
                "\n"
                "    tdata->item5_data = fts_malloc(tdata->node.node_num * sizeof(int));\n"
                "    if (!tdata->item5_data) {\n"
                "        FTS_TEST_SAVE_ERR(\"memory malloc fails\");\n"
                "        return -ENOMEM;\n"
                "    }\n"
                "\n"
                "    tdata->item6_data = fts_malloc(tdata->node.node_num * sizeof(int) * tdata->fre_num);\n"
                "    if (!tdata->item6_data) {\n"
                "        FTS_TEST_SAVE_ERR(\"memory malloc fails\");\n"
                "        return -ENOMEM;\n"
                "    }\n"
                "\n"
                "    return 0;\n"
                "}",
                "static void free_item_data(struct fts_test *tdata);\n"
                "\n"
                "static int malloc_item_data(struct fts_test *tdata)\n"
                "{\n"
                "    if (!tdata || tdata->node.node_num <= 0 ||\n"
                "        tdata->node.node_num > TX_NUM_MAX * RX_NUM_MAX ||\n"
                "        tdata->sc_node.node_num <= 0 ||\n"
                "        tdata->sc_node.node_num > SC_NUM_MAX ||\n"
                "        !tdata->fre_num)\n"
                "        return -EINVAL;\n"
                "\n"
                "    tdata->item1_data = fts_malloc(tdata->node.node_num * sizeof(int));\n"
                "    if (!tdata->item1_data)\n"
                "        goto err_alloc;\n"
                "\n"
                "    tdata->item2_data = fts_malloc(tdata->node.node_num * sizeof(int) * 2);\n"
                "    if (!tdata->item2_data)\n"
                "        goto err_alloc;\n"
                "\n"
                "    tdata->item3_data = fts_malloc(tdata->sc_node.node_num * sizeof(int) * 6);\n"
                "    if (!tdata->item3_data)\n"
                "        goto err_alloc;\n"
                "\n"
                "    tdata->item4_data = fts_malloc(tdata->sc_node.node_num * sizeof(int) * 3);\n"
                "    if (!tdata->item4_data)\n"
                "        goto err_alloc;\n"
                "\n"
                "    tdata->item5_data = fts_malloc(tdata->node.node_num * sizeof(int));\n"
                "    if (!tdata->item5_data)\n"
                "        goto err_alloc;\n"
                "\n"
                "    tdata->item6_data = fts_malloc(tdata->node.node_num * sizeof(int) * tdata->fre_num);\n"
                "    if (!tdata->item6_data)\n"
                "        goto err_alloc;\n"
                "\n"
                "    return 0;\n"
                "\n"
                "err_alloc:\n"
                "    FTS_TEST_SAVE_ERR(\"memory malloc fails\");\n"
                "    free_item_data(tdata);\n"
                "    return -ENOMEM;\n"
                "}",
            ),
            (
                "    struct fts_test *tdata = fts_ftest;\n"
                "    struct mc_sc_testitem *test_item = &tdata->ic.mc_sc.u.item;\n"
                "    struct mc_sc_threshold *thr = &fts_ftest->ic.mc_sc.thr;\n"
                "    u32 cnt = 0;\n"
                "    u32 tmp_cnt = 0;\n"
                "    int *tmp_data = NULL;\n"
                "    int line_num = 11;\n"
                "    int i = 0;\n"
                "    int j = 0;\n"
                "    u8 tx = tdata->node.tx_num;\n"
                "    u8 rx = tdata->node.rx_num;\n"
                "    u8 sc_rx = (tdata->sc_node.tx_num > tdata->sc_node.rx_num) ? tdata->sc_node.tx_num : tdata->sc_node.rx_num;\n"
                "    u8 tmp_rx = 0;\n"
                "    u8 scap_cfg = 0xFF;\n"
                "    bool cc_en = false;\n"
                "\n"
                "    fts_test_read_reg(FACTROY_REG_SCAP_CFG, &scap_cfg);\n"
                "    cc_en = !(scap_cfg & 0x80);\n"
                "    FTS_TEST_INFO(\"cc_en:%d\", cc_en);",
                "    struct fts_test *tdata = fts_ftest;\n"
                "    struct mc_sc_testitem *test_item;\n"
                "    struct mc_sc_threshold *thr;\n"
                "    u32 cnt = 0;\n"
                "    u32 tmp_cnt = 0;\n"
                "    int *tmp_data = NULL;\n"
                "    int line_num = 11;\n"
                "    int i = 0;\n"
                "    int j = 0;\n"
                "    u8 tx;\n"
                "    u8 rx;\n"
                "    u8 sc_rx;\n"
                "    u8 tmp_rx = 0;\n"
                "    u8 scap_cfg = 0xFF;\n"
                "    bool cc_en = false;\n"
                "\n"
                "    if (!tdata || !buf || !data_length ||\n"
                "        tdata->sc_node.rx_num < 0 ||\n"
                "        tdata->sc_node.rx_num >= tdata->sc_node.node_num ||\n"
                "        !tdata->node.rx_num || !tdata->node.tx_num ||\n"
                "        !tdata->item1_data || !tdata->item2_data ||\n"
                "        !tdata->item3_data || !tdata->item4_data ||\n"
                "        !tdata->item5_data || !tdata->item6_data) {\n"
                "        if (data_length)\n"
                "            *data_length = 0;\n"
                "        if (tdata)\n"
                "            free_item_data(tdata);\n"
                "        return;\n"
                "    }\n"
                "    test_item = &tdata->ic.mc_sc.u.item;\n"
                "    thr = &tdata->ic.mc_sc.thr;\n"
                "    tx = tdata->node.tx_num;\n"
                "    rx = tdata->node.rx_num;\n"
                "    sc_rx = (tdata->sc_node.tx_num > tdata->sc_node.rx_num) ? tdata->sc_node.tx_num : tdata->sc_node.rx_num;\n"
                "    fts_test_read_reg(FACTROY_REG_SCAP_CFG, &scap_cfg);\n"
                "    cc_en = !(scap_cfg & 0x80);\n"
                "    FTS_TEST_INFO(\"cc_en:%d\", cc_en);",
            ),
            (
                "static int ft3658_get_rawdata(bool is_raw, int *data_buffer, int byte_num)\n"
                "{\n"
                "    int ret = 0;\n"
                "    int i = 0;\n"
                "    u8 data_type = 0;\n"
                "    u8 data_sel = 0;\n"
                "    u8 fre = 0;\n"
                "    u8 *data = NULL;\n"
                "\n"
                "    data = (u8 *)fts_malloc(byte_num * sizeof(u8));\n"
                "    if (data == NULL) {\n"
                "        FTS_TEST_SAVE_ERR(\"raw/diff data buffer malloc fail\\n\");\n"
                "        return -ENOMEM;\n"
                "    }\n"
                "\n"
                "    /* select rawdata */\n"
                "    ret = fts_test_write_reg(FACTORY_REG_DATA_SELECT, is_raw ? 0x00 : 0x01);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"set fir fail,ret=%d\\n\", ret);\n"
                "        goto restore_reg;\n"
                "    }\n"
                "\n"
                "    ret = start_scan();\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"scan fail\\n\");\n"
                "        goto restore_reg;\n"
                "    }\n"
                "\n"
                "    ret = fts_test_write_reg(FACTORY_REG_LINE_ADDR, 0xAA);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"write line addr fail\\n\");\n"
                "    }\n"
                "\n"
                "    ret = fts_test_read(FACTORY_REG_RAWDATA_ADDR_MC_SC, data, byte_num);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"read mass data fail\\n\");\n"
                "        goto restore_reg;\n"
                "    }\n"
                "\n"
                "    for (i = 0; i < byte_num; i = i + 2) {\n"
                "        data_buffer[i >> 1] = (int)(short)((data[i] << 8) + data[i + 1]);\n"
                "    }\n"
                "    ret = 0;\n"
                "restore_reg:\n"
                "    ret = fts_test_write_reg(FACTORY_REG_FRE_LIST, fre);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"restore 0x0A fail,ret=%d\\n\", ret);\n"
                "    }\n"
                "\n"
                "    ret = fts_test_write_reg(FACTORY_REG_DATA_TYPE, data_type);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"restore 0x5B fail,ret=%d\\n\", ret);\n"
                "    }\n"
                "\n"
                "    ret = fts_test_write_reg(FACTORY_REG_DATA_SELECT, data_sel);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"restore 0x06 fail,ret=%d\\n\", ret);\n"
                "    }\n"
                "    return ret;\n"
                "}",
                "static int ft3658_get_rawdata(bool is_raw, int *data_buffer, int byte_num)\n"
                "{\n"
                "    int ret = 0;\n"
                "    int i = 0;\n"
                "    u8 data_type = 0;\n"
                "    u8 data_sel = 0;\n"
                "    u8 fre = 0;\n"
                "    bool fre_ok = false;\n"
                "    bool type_ok = false;\n"
                "    bool sel_ok = false;\n"
                "    u8 *data = NULL;\n"
                "\n"
                "    if (!data_buffer || byte_num <= 0 || (byte_num & 1))\n"
                "        return -EINVAL;\n"
                "\n"
                "    data = (u8 *)fts_malloc(byte_num * sizeof(u8));\n"
                "    if (data == NULL) {\n"
                "        FTS_TEST_SAVE_ERR(\"raw/diff data buffer malloc fail\\n\");\n"
                "        return -ENOMEM;\n"
                "    }\n"
                "\n"
                "    fre_ok = (fts_test_read_reg(FACTORY_REG_FRE_LIST, &fre) >= 0);\n"
                "    type_ok = (fts_test_read_reg(FACTORY_REG_DATA_TYPE, &data_type) >= 0);\n"
                "    sel_ok = (fts_test_read_reg(FACTORY_REG_DATA_SELECT, &data_sel) >= 0);\n"
                "\n"
                "    /* select rawdata */\n"
                "    ret = fts_test_write_reg(FACTORY_REG_DATA_SELECT, is_raw ? 0x00 : 0x01);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"set fir fail,ret=%d\\n\", ret);\n"
                "        goto restore_reg;\n"
                "    }\n"
                "\n"
                "    ret = start_scan();\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"scan fail\\n\");\n"
                "        goto restore_reg;\n"
                "    }\n"
                "\n"
                "    ret = fts_test_write_reg(FACTORY_REG_LINE_ADDR, 0xAA);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"write line addr fail\\n\");\n"
                "    }\n"
                "\n"
                "    ret = fts_test_read(FACTORY_REG_RAWDATA_ADDR_MC_SC, data, byte_num);\n"
                "    if (ret < 0) {\n"
                "        FTS_TEST_SAVE_ERR(\"read mass data fail\\n\");\n"
                "        goto restore_reg;\n"
                "    }\n"
                "\n"
                "    for (i = 0; i < byte_num; i = i + 2) {\n"
                "        data_buffer[i >> 1] = (int)(short)((data[i] << 8) + data[i + 1]);\n"
                "    }\n"
                "    ret = 0;\n"
                "restore_reg:\n"
                "    if (fre_ok && fts_test_write_reg(FACTORY_REG_FRE_LIST, fre) < 0)\n"
                "        FTS_TEST_SAVE_ERR(\"restore 0x0A fail\\n\");\n"
                "\n"
                "    if (type_ok && fts_test_write_reg(FACTORY_REG_DATA_TYPE, data_type) < 0)\n"
                "        FTS_TEST_SAVE_ERR(\"restore 0x5B fail\\n\");\n"
                "\n"
                "    if (sel_ok && fts_test_write_reg(FACTORY_REG_DATA_SELECT, data_sel) < 0)\n"
                "        FTS_TEST_SAVE_ERR(\"restore 0x06 fail\\n\");\n"
                "    fts_free(data);\n"
                "    return ret;\n"
                "}",
            ),
            (
                "    FTS_TEST_FUNC_ENTER();\n"
                "    ret = ft3658_get_rawdata(true, rawdata, tdata->node.node_num * 2);",
                "    FTS_TEST_FUNC_ENTER();\n"
                "    if (!tdata || !rawdata || !differ_data || tdata->node.node_num <= 0)\n"
                "        return -EINVAL;\n"
                "    ret = ft3658_get_rawdata(true, rawdata, tdata->node.node_num * 2);",
            ),
        ],
        [
            ("snprintf(buf + cnt, CSV_BUFFER_LEN - cnt,", "scnprintf(buf + cnt, CSV_BUFFER_LEN - cnt,", 74),
        ],
    )

    # =========================================================================
    # 22. drivers/input/touchscreen/xiaomi/xiaomi_touch.c
    # =========================================================================
    _apply_anchor_patch_with_bulk(
        kroot,
        patch_file,
        "drivers/input/touchscreen/xiaomi/xiaomi_touch.c",
        "/* COS17_R11_W4A_XIAOMI_TOUCH_FIX */",
        "xiaomi_touch.c ioctl/sysfs NULL, copy_to_user, probe/remove UAF, ring-buffer spinlock",
        [
            (
                "static struct xiaomi_touch_pdata *touch_pdata;\n"
                "static struct xiaomi_touch *xiaomi_touch_device;",
                "static struct xiaomi_touch_pdata *touch_pdata; /* COS17_R11_W4A_XIAOMI_TOUCH_FIX */\n"
                "static struct xiaomi_touch *xiaomi_touch_device;\n"
                "static DEFINE_SPINLOCK(last_touch_lock);",
            ),
            (
                "\tdev = xiaomi_touch_dev_get(i);\n"
                "\tif (!dev) {\n"
                "\t\tpr_err(\"%s cant get dev\\n\", __func__);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_pdata = dev_get_drvdata(dev->dev);",
                "\tdev = xiaomi_touch_dev_get(i);\n"
                "\tif (!dev || !dev->dev) {\n"
                "\t\tpr_err(\"%s cant get dev\\n\", __func__);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\ttouch_pdata = dev_get_drvdata(dev->dev);",
            ),
            (
                "\t\tsysfs_notify(&xiaomi_touch_device->dev->kobj, NULL,\n"
                "\t\t     \"touch_thp_cmd\");\n"
                "\t} else if (user_cmd == SET_LONG_VALUE && ret >= 0 &&\n"
                "\t\t   buf[2] >= 0 && buf[2] <= MAX_BUF_SIZE - 4) {\n"
                "\t\ttouch_data->thp_cmd_buf[0] = user_cmd;\n"
                "\t\ttouch_data->thp_cmd_buf[1] = buf[0];\n"
                "\t\ttouch_data->thp_cmd_buf[2] = buf[1];\n"
                "\t\ttouch_data->thp_cmd_buf[3] = buf[2];\n"
                "\t\tmemcpy(&(touch_data->thp_cmd_buf[4]), &buf[3], sizeof(int) * buf[2]);\n"
                "\t\ttouch_data->thp_cmd_size = 4 + buf[2];\n"
                "\t\tsysfs_notify(&xiaomi_touch_device->dev->kobj, NULL,\n"
                "\t\t     \"touch_thp_cmd\");\n"
                "\t} else if (user_cmd == RESET_MODE) {\n"
                "\t\ttouch_data->thp_cmd_buf[0] = user_cmd;\n"
                "\t\ttouch_data->thp_cmd_buf[1] = buf[0];\n"
                "\t\ttouch_data->thp_cmd_buf[2] = buf[1];\n"
                "\t\ttouch_data->thp_cmd_size = 3;\n"
                "\t\tsysfs_notify(&xiaomi_touch_device->dev->kobj, NULL,\n"
                "\t\t     \"touch_thp_cmd\");\n"
                "\t}\n"
                "\n"
                "\tif (ret >= 0)\n"
                "\t\tret = copy_to_user((int __user *)argp, &buf, sizeof(buf));",
                "\t\tif (dev->dev)\n"
                "\t\t\tsysfs_notify(&dev->dev->kobj, NULL,\n"
                "\t\t\t     \"touch_thp_cmd\");\n"
                "\t} else if (user_cmd == SET_LONG_VALUE && ret >= 0 &&\n"
                "\t\t   buf[2] >= 0 && buf[2] <= MAX_BUF_SIZE - 4) {\n"
                "\t\ttouch_data->thp_cmd_buf[0] = user_cmd;\n"
                "\t\ttouch_data->thp_cmd_buf[1] = buf[0];\n"
                "\t\ttouch_data->thp_cmd_buf[2] = buf[1];\n"
                "\t\ttouch_data->thp_cmd_buf[3] = buf[2];\n"
                "\t\tmemcpy(&(touch_data->thp_cmd_buf[4]), &buf[3], sizeof(int) * buf[2]);\n"
                "\t\ttouch_data->thp_cmd_size = 4 + buf[2];\n"
                "\t\tif (dev->dev)\n"
                "\t\t\tsysfs_notify(&dev->dev->kobj, NULL,\n"
                "\t\t\t     \"touch_thp_cmd\");\n"
                "\t} else if (user_cmd == RESET_MODE) {\n"
                "\t\ttouch_data->thp_cmd_buf[0] = user_cmd;\n"
                "\t\ttouch_data->thp_cmd_buf[1] = buf[0];\n"
                "\t\ttouch_data->thp_cmd_buf[2] = buf[1];\n"
                "\t\ttouch_data->thp_cmd_size = 3;\n"
                "\t\tif (dev->dev)\n"
                "\t\t\tsysfs_notify(&dev->dev->kobj, NULL,\n"
                "\t\t\t     \"touch_thp_cmd\");\n"
                "\t}\n"
                "\n"
                "\tif (ret >= 0) {\n"
                "\t\tif (copy_to_user((int __user *)argp, &buf, sizeof(buf)))\n"
                "\t\t\tret = -EFAULT;\n"
                "\t}",
            ),
            (
                "\tif (!touch_pdata || !data || touchId < 0 || touchId > 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttouch_data = touch_pdata->touch_data[touchId];\n"
                "\tif (!touch_data)\n"
                "\t\treturn -ENOMEM;\n"
                "\tpr_info(\"%s\\n\", __func__);\n"
                "\n"
                "\tmutex_lock(&xiaomi_touch_dev.mutex);",
                "\tif (!data || touchId < 0 || touchId > 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&xiaomi_touch_dev.mutex);\n"
                "\tif (!touch_pdata) {\n"
                "\t\tmutex_unlock(&xiaomi_touch_dev.mutex);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[touchId];\n"
                "\tif (!touch_data) {\n"
                "\t\tmutex_unlock(&xiaomi_touch_dev.mutex);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\tpr_info(\"%s\\n\", __func__);",
            ),
            (
                "\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,\n"
                "\t\t     \"palm_sensor\");",
                "\t\tif (xiaomi_touch_dev.dev)\n"
                "\t\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,\n"
                "\t\t\t     \"palm_sensor\");",
            ),
            (
                "\tunsigned int input;\n"
                "\tstruct xiaomi_touch_pdata *pdata = dev_get_drvdata(dev);\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tif (pdata->touch_data[0]->palm_sensor_write)",
                "\tint input;\n"
                "\tstruct xiaomi_touch_pdata *pdata = dev_get_drvdata(dev);\n"
                "\n"
                "\tif (!pdata || !pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (pdata->touch_data[0]->palm_sensor_write)",
            ),
            (
                "\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,\n"
                "\t\t     \"prox_sensor\");",
                "\t\tif (xiaomi_touch_dev.dev)\n"
                "\t\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,\n"
                "\t\t\t     \"prox_sensor\");",
            ),
            (
                "\tunsigned int input;\n"
                "\tstruct xiaomi_touch_pdata *pdata = dev_get_drvdata(dev);\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tif (pdata->touch_data[0]->prox_sensor_write)",
                "\tint input;\n"
                "\tstruct xiaomi_touch_pdata *pdata = dev_get_drvdata(dev);\n"
                "\n"
                "\tif (!pdata || !pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (pdata->touch_data[0]->prox_sensor_write)",
            ),
            (
                "\tif (touch_pdata->raw_data) {\n"
                "\t\tmemcpy((unsigned char *)touch_pdata->raw_data,  (unsigned char *)raw_base,  len);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(copy_touch_rawdata);\n"
                "\n"
                "int update_touch_rawdata()\n"
                "{\n"
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"update_rawdata\");",
                "\tif (!touch_pdata->raw_data)\n"
                "\t\treturn -ENODEV;\n"
                "\tmemcpy((unsigned char *)touch_pdata->raw_data, (unsigned char *)raw_base, len);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(copy_touch_rawdata);\n"
                "\n"
                "int update_touch_rawdata(void)\n"
                "{\n"
                "\tif (!xiaomi_touch_dev.dev)\n"
                "\t\treturn -ENODEV;\n"
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"update_rawdata\");",
            ),
            (
                "\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,\n"
                "\t\t\t     \"fod_press_status\");",
                "\t\tif (xiaomi_touch_dev.dev)\n"
                "\t\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,\n"
                "\t\t\t     \"fod_press_status\");",
            ),
            (
                "\tpr_info(\"%s size:%d, cmd:%d, %d, %d, %d\\n\", __func__, para_cnt, input[0], input[1], input[2], input[3]);",
                "\tpr_info(\"%s size:%d, cmd:%u, %u, %u, %u\\n\", __func__, para_cnt, input[0], input[1], input[2], input[3]);",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_downthreshold = input;\n"
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_downthd\");",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_downthreshold = input;\n"
                "\tif (xiaomi_touch_dev.dev)\n"
                "\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_downthd\");",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_upthreshold = input;\n"
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_upthd\");",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_upthreshold = input;\n"
                "\tif (xiaomi_touch_dev.dev)\n"
                "\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_upthd\");",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_movethreshold = input;\n"
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_movethd\");",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_movethreshold = input;\n"
                "\tif (xiaomi_touch_dev.dev)\n"
                "\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_movethd\");",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_islandthreshold = input;\n"
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_islandthd\");",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_islandthreshold = input;\n"
                "\tif (xiaomi_touch_dev.dev)\n"
                "\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_islandthd\");",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_noisefilter = input;\n"
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_noisefilter\");",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_noisefilter = input;\n"
                "\tif (xiaomi_touch_dev.dev)\n"
                "\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_noisefilter\");",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_smooth = input;\n"
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_smooth\");",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_smooth = input;\n"
                "\tif (xiaomi_touch_dev.dev)\n"
                "\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_smooth\");",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_dump_raw = input;\n"
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_dump\");",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\ttouch_data->thp_dump_raw = input;\n"
                "\tif (xiaomi_touch_dev.dev)\n"
                "\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"touch_thp_dump\");",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\tif (touch_data->enable_clicktouch_raw)",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\tif (touch_data->enable_clicktouch_raw)",
            ),
            (
                "int update_clicktouch_raw(void)\n"
                "{\n"
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"clicktouch_raw\");",
                "int update_clicktouch_raw(void)\n"
                "{\n"
                "\tif (!xiaomi_touch_dev.dev)\n"
                "\t\treturn -ENODEV;\n"
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"clicktouch_raw\");",
            ),
            (
                "\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"suspend_state\");",
                "\tif (xiaomi_touch_dev.dev)\n"
                "\t\tsysfs_notify(&xiaomi_touch_dev.dev->kobj, NULL,  \"suspend_state\");",
            ),
            (
                "\tif (*p >= LAST_TOUCH_EVENTS_MAX)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tpos = (event->head + *p) & (LAST_TOUCH_EVENTS_MAX - 1);\n"
                "\treturn event->touch_event_buf + pos;\n"
                "}\n"
                "\n"
                "static void *event_next(struct seq_file *m, void *v, loff_t *p)\n"
                "{\n"
                "\tint pos = 0;\n"
                "\tstruct last_touch_event *event;\n"
                "\tif (!touch_pdata || !touch_pdata->last_touch_events)\n"
                "\t\treturn NULL;\n"
                "\tevent = touch_pdata->last_touch_events;\n"
                "\tif (++*p >= LAST_TOUCH_EVENTS_MAX)\n"
                "\t\treturn NULL;\n"
                "\tpos = (event->head + *p) & (LAST_TOUCH_EVENTS_MAX - 1);",
                "\tif (*p < 0 || *p >= LAST_TOUCH_EVENTS_MAX)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tpos = (READ_ONCE(event->head) + *p) & (LAST_TOUCH_EVENTS_MAX - 1);\n"
                "\treturn event->touch_event_buf + pos;\n"
                "}\n"
                "\n"
                "static void *event_next(struct seq_file *m, void *v, loff_t *p)\n"
                "{\n"
                "\tint pos = 0;\n"
                "\tstruct last_touch_event *event;\n"
                "\tif (!touch_pdata || !touch_pdata->last_touch_events)\n"
                "\t\treturn NULL;\n"
                "\tevent = touch_pdata->last_touch_events;\n"
                "\tif (++*p < 0 || *p >= LAST_TOUCH_EVENTS_MAX)\n"
                "\t\treturn NULL;\n"
                "\tpos = (READ_ONCE(event->head) + *p) & (LAST_TOUCH_EVENTS_MAX - 1);",
            ),
            (
                "void last_touch_events_collect(int slot, int state)\n"
                "{\n"
                "\tstruct touch_event *event_info;\n"
                "\tstruct last_touch_event *event;\n"
                "\tstatic int event_state[MAX_TOUCH_ID] = {0};\n"
                "\n"
                "\tif (!touch_pdata || !touch_pdata->last_touch_events || slot < 0 || slot >= MAX_TOUCH_ID || event_state[slot] == state)\n"
                "\t\treturn;\n"
                "\tevent_state[slot] = state;\n"
                "\tevent = touch_pdata->last_touch_events;\n"
                "\n"
                "\tevent_info = &event->touch_event_buf[event->head];\n"
                "\tevent_info->state = !!state ? EVENT_DOWN : EVENT_UP;\n"
                "\tevent_info->slot = slot;\n"
                "\tgetnstimeofday(&event_info->touch_time);\n"
                "\tevent->head++;\n"
                "\tevent->head &= LAST_TOUCH_EVENTS_MAX - 1;\n"
                "}",
                "void last_touch_events_collect(int slot, int state)\n"
                "{\n"
                "\tstruct touch_event *event_info;\n"
                "\tstruct last_touch_event *event;\n"
                "\tunsigned long flags;\n"
                "\tunsigned int head;\n"
                "\tstatic int event_state[MAX_TOUCH_ID] = {0};\n"
                "\n"
                "\tif (slot < 0 || slot >= MAX_TOUCH_ID)\n"
                "\t\treturn;\n"
                "\tspin_lock_irqsave(&last_touch_lock, flags);\n"
                "\tif (!touch_pdata || !touch_pdata->last_touch_events || event_state[slot] == state) {\n"
                "\t\tspin_unlock_irqrestore(&last_touch_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tevent_state[slot] = state;\n"
                "\tevent = touch_pdata->last_touch_events;\n"
                "\thead = READ_ONCE(event->head) & (LAST_TOUCH_EVENTS_MAX - 1);\n"
                "\tevent_info = &event->touch_event_buf[head];\n"
                "\tevent_info->state = !!state ? EVENT_DOWN : EVENT_UP;\n"
                "\tevent_info->slot = slot;\n"
                "\tgetnstimeofday(&event_info->touch_time);\n"
                "\tWRITE_ONCE(event->head, (head + 1) & (LAST_TOUCH_EVENTS_MAX - 1));\n"
                "\tspin_unlock_irqrestore(&last_touch_lock, flags);\n"
                "}",
            ),
            (
                "sys_group_err:\n"
                "\tif (pdata->touch_data[0]) {\n"
                "\t\tkfree(pdata->touch_data[0]);\n"
                "\t\tpdata->touch_data[0] = NULL;\n"
                "\t}\n"
                "\tif (pdata->touch_data[1]) {\n"
                "\t\tkfree(pdata->touch_data[1]);\n"
                "\t\tpdata->touch_data[1] = NULL;\n"
                "\t}\n"
                "\tif (pdata->last_touch_events) {\n"
                "\t\tkfree(pdata->last_touch_events);\n"
                "\t\tpdata->last_touch_events = NULL;\n"
                "\t}\n"
                "data_mem_err:\n"
                "\tdevice_destroy(xiaomi_touch_dev.class, 'T');\n"
                "device_create_err:\n"
                "\tclass_destroy(xiaomi_touch_dev.class);\n"
                "\txiaomi_touch_dev.class = NULL;\n"
                "class_create_err:\n"
                "\tmisc_deregister(&xiaomi_touch_dev.misc_dev);",
                "sys_group_err:\n"
                "\ttouch_pdata = NULL;\n"
                "\tif (pdata->touch_data[0]) {\n"
                "\t\tkfree(pdata->touch_data[0]);\n"
                "\t\tpdata->touch_data[0] = NULL;\n"
                "\t}\n"
                "\tif (pdata->touch_data[1]) {\n"
                "\t\tkfree(pdata->touch_data[1]);\n"
                "\t\tpdata->touch_data[1] = NULL;\n"
                "\t}\n"
                "\tif (pdata->last_touch_events) {\n"
                "\t\tkfree(pdata->last_touch_events);\n"
                "\t\tpdata->last_touch_events = NULL;\n"
                "\t}\n"
                "data_mem_err:\n"
                "\tdevice_destroy(xiaomi_touch_dev.class, 'T');\n"
                "\txiaomi_touch_dev.dev = NULL;\n"
                "device_create_err:\n"
                "\tclass_destroy(xiaomi_touch_dev.class);\n"
                "\txiaomi_touch_dev.class = NULL;\n"
                "class_create_err:\n"
                "\txiaomi_touch_device = NULL;\n"
                "\tmisc_deregister(&xiaomi_touch_dev.misc_dev);",
            ),
            (
                "static int xiaomi_touch_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tsysfs_remove_group(&xiaomi_touch_dev.dev->kobj, &xiaomi_touch_dev.attrs);\n"
                "\tdevice_destroy(xiaomi_touch_dev.class, 'T');\n"
                "\tclass_destroy(xiaomi_touch_dev.class);\n"
                "\txiaomi_touch_dev.class = NULL;\n"
                "\tmisc_deregister(&xiaomi_touch_dev.misc_dev);\n"
                "\tif (touch_pdata->raw_data) {\n"
                "\t\tkfree(touch_pdata->raw_data);\n"
                "\t\ttouch_pdata->raw_data = NULL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < RAW_BUF_NUM; i++) {\n"
                "\t\tif (touch_pdata->raw_buf[i]) {\n"
                "\t\t\tkfree(touch_pdata->raw_buf[i]);\n"
                "\t\t\ttouch_pdata->raw_buf[i] = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (touch_pdata->last_touch_events_proc != NULL) {\n"
                "\t\tremove_proc_entry(\"last_touch_events\", NULL);\n"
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
                "\treturn 0;\n"
                "}",
                "static int xiaomi_touch_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct xiaomi_touch_pdata *pdata;\n"
                "\tunsigned long flags;\n"
                "\tint i;\n"
                "\n"
                "\tif (xiaomi_touch_dev.dev) {\n"
                "\t\tsysfs_remove_group(&xiaomi_touch_dev.dev->kobj, &xiaomi_touch_dev.attrs);\n"
                "\t\tif (xiaomi_touch_dev.class)\n"
                "\t\t\tdevice_destroy(xiaomi_touch_dev.class, 'T');\n"
                "\t\txiaomi_touch_dev.dev = NULL;\n"
                "\t}\n"
                "\tif (xiaomi_touch_dev.class) {\n"
                "\t\tclass_destroy(xiaomi_touch_dev.class);\n"
                "\t\txiaomi_touch_dev.class = NULL;\n"
                "\t}\n"
                "\txiaomi_touch_device = NULL;\n"
                "\tmisc_deregister(&xiaomi_touch_dev.misc_dev);\n"
                "\n"
                "\tmutex_lock(&xiaomi_touch_dev.mutex);\n"
                "\tpdata = touch_pdata;\n"
                "\tif (pdata && pdata->last_touch_events_proc != NULL) {\n"
                "\t\tremove_proc_entry(\"last_touch_events\", NULL);\n"
                "\t\tpdata->last_touch_events_proc = NULL;\n"
                "\t}\n"
                "\tspin_lock_irqsave(&last_touch_lock, flags);\n"
                "\ttouch_pdata = NULL;\n"
                "\tspin_unlock_irqrestore(&last_touch_lock, flags);\n"
                "\tmutex_unlock(&xiaomi_touch_dev.mutex);\n"
                "\n"
                "\tif (!pdata)\n"
                "\t\treturn 0;\n"
                "\tif (pdata->raw_data) {\n"
                "\t\tkfree(pdata->raw_data);\n"
                "\t\tpdata->raw_data = NULL;\n"
                "\t}\n"
                "\tfor (i = 0; i < RAW_BUF_NUM; i++) {\n"
                "\t\tif (pdata->raw_buf[i]) {\n"
                "\t\t\tkfree(pdata->raw_buf[i]);\n"
                "\t\t\tpdata->raw_buf[i] = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (pdata->last_touch_events) {\n"
                "\t\tkfree(pdata->last_touch_events);\n"
                "\t\tpdata->last_touch_events = NULL;\n"
                "\t}\n"
                "\tif (pdata->touch_data[0]) {\n"
                "\t\tkfree(pdata->touch_data[0]);\n"
                "\t\tpdata->touch_data[0] = NULL;\n"
                "\t}\n"
                "\tif (pdata->touch_data[1]) {\n"
                "\t\tkfree(pdata->touch_data[1]);\n"
                "\t\tpdata->touch_data[1] = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\tif (touch_data->enable_touch_raw)",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\tif (touch_data->enable_touch_raw)",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\n"
                "\treturn snprintf(buf, PAGE_SIZE, \"%d\\n\", touch_data->is_enable_touchraw);",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", touch_data->is_enable_touchraw);",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\tif (touch_data->enable_touch_delta)",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\tif (sscanf(buf, \"%d\", &input) != 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_info(\"%s,%d\\n\", __func__, input);\n"
                "\tif (touch_data->enable_touch_delta)",
            ),
            (
                "\tif (!touch_pdata) {\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\n"
                "\treturn snprintf(buf, PAGE_SIZE, \"%d\\n\", touch_data->is_enable_touchdelta);",
                "\tif (!touch_pdata || !touch_pdata->touch_data[0])\n"
                "\t\treturn -ENODEV;\n"
                "\ttouch_data = touch_pdata->touch_data[0];\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", touch_data->is_enable_touchdelta);",
            ),
        ],
        [
            ("\tunsigned int input;\n", "\tint input;\n", 10),
        ],
    )
