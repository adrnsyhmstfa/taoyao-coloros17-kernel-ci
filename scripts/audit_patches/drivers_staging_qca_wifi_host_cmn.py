"""Per-folder kernel audit patches for drivers/staging/qca-wifi-host-cmn."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/staging/qca-wifi-host-cmn."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qca-wifi-host-cmn/dp/wifi3.0/dp_rx_mon_status.c",
        "/* COS17_QCA_CMN_OOB_FIX */",
        "dp_rx_mon_status.c fix off-by-one > OFDMA_NUM_USERS OOB array bounds",
        [
            (
                "\tnum_users = ppdu_info->com_info.num_users;\n"
                "\tfor (i = 0; i < num_users; i++) {\n"
                "\t\tif (i > OFDMA_NUM_USERS)\n"
                "\t\t\treturn;\n",
                "\tnum_users = ppdu_info->com_info.num_users;\n"
                "\tfor (i = 0; i < num_users; i++) {\n"
                "\t\tif (i >= OFDMA_NUM_USERS) /* COS17_QCA_CMN_OOB_FIX */\n"
                "\t\t\treturn;\n",
            ),
            (
                "\tnum_users = ppdu_info->com_info.num_users;\n"
                "\tfor (user_id = 0; user_id < num_users; user_id++) {\n"
                "\t\tif (user_id > OFDMA_NUM_USERS) {\n"
                "\t\t\tqdf_spin_unlock_bh(&soc->ast_lock);\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
                "\tnum_users = ppdu_info->com_info.num_users;\n"
                "\tfor (user_id = 0; user_id < num_users; user_id++) {\n"
                "\t\tif (user_id >= OFDMA_NUM_USERS) {\n"
                "\t\t\tqdf_spin_unlock_bh(&soc->ast_lock);\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qca-wifi-host-cmn/dp/wifi3.0/dp_rx_err.c",
        "/* COS17_DP_RX_ERR_SA_IDX_FIX */",
        "dp_rx_err.c return false on out-of-range sa_idx to prevent OOB read and double spin_unlock",
        [
            (
                "\t\tif ((sa_idx < 0) ||\n"
                "\t\t    (sa_idx >= wlan_cfg_get_max_ast_idx(soc->wlan_cfg_ctx))) {\n"
                "\t\t\tqdf_spin_unlock_bh(&soc->ast_lock);\n"
                "\t\t\tQDF_TRACE(QDF_MODULE_ID_TXRX, QDF_TRACE_LEVEL_ERROR,\n"
                "\t\t\t\t\t\"invalid sa_idx: %d\", sa_idx);\n"
                "\t\t\tqdf_assert_always(0);\n"
                "\t\t}\n",
                "\t\tif (sa_idx >= wlan_cfg_get_max_ast_idx(soc->wlan_cfg_ctx)) {\n"
                "\t\t\tqdf_spin_unlock_bh(&soc->ast_lock);\n"
                "\t\t\tQDF_TRACE(QDF_MODULE_ID_TXRX, QDF_TRACE_LEVEL_ERROR,\n"
                "\t\t\t\t\t\"invalid sa_idx: %d\", sa_idx);\n"
                "\t\t\tqdf_assert_always(0);\n"
                "\t\t\treturn false; /* COS17_DP_RX_ERR_SA_IDX_FIX */\n"
                "\t\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qca-wifi-host-cmn/hif/src/ce/ce_main.c",
        "/* COS17_CE_INIT_NULL_ATTR_FIX */",
        "ce_main.c guard NULL attr before allocating CE_state and dereferencing attr->flags in ce_init",
        [
            (
                "\tif (!CE_state) {\n"
                "\t\tCE_state =\n"
                "\t\t    (struct CE_state *)qdf_mem_malloc(sizeof(*CE_state));\n",
                "\tif (!CE_state) {\n"
                "\t\tif (!attr) /* COS17_CE_INIT_NULL_ATTR_FIX */\n"
                "\t\t\treturn NULL;\n"
                "\t\tCE_state =\n"
                "\t\t    (struct CE_state *)qdf_mem_malloc(sizeof(*CE_state));\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qca-wifi-host-cmn/hif/src/ce/ce_service.c",
        "/* COS17_CE_SERVICE_HEXDUMP_OOB_FIX */",
        "ce_service.c fix hif_dump_desc_data_buf heap OOB read and bound PAGE_SIZE scnprintf writes",
        [
            (
                "static uint32_t hif_dump_desc_data_buf(uint8_t *buf, ssize_t pos,\n"
                "\t\t\t\t\tuint8_t *data, uint32_t data_len)\n"
                "{\n"
                "\tpos += snprintf(buf + pos, PAGE_SIZE - pos, \"Data:(Max%dBytes)\\n\",\n"
                "\t\t\tCE_DEBUG_MAX_DATA_BUF_SIZE);\n"
                "\n"
                "\tif ((data_len > 0) && data) {\n"
                "\t\tif (data_len < 16) {\n"
                "\t\t\thex_dump_to_buffer(data,\n"
                "\t\t\t\t\t\tCE_DEBUG_DATA_PER_ROW,\n"
                "\t\t\t\t\t\t16, 1, buf + pos,\n"
                "\t\t\t\t\t\t(ssize_t)PAGE_SIZE - pos,\n"
                "\t\t\t\t\t\tfalse);\n"
                "\t\t\tpos += CE_DEBUG_PRINT_BUF_SIZE(data_len);\n"
                "\t\t\tpos += snprintf(buf + pos, PAGE_SIZE - pos, \"\\n\");\n"
                "\t\t} else {\n"
                "\t\t\tuint32_t rows = (data_len / 16) + 1;\n"
                "\t\t\tuint32_t row = 0;\n"
                "\n"
                "\t\t\tfor (row = 0; row < rows; row++) {\n"
                "\t\t\t\thex_dump_to_buffer(data + (row * 16),\n"
                "\t\t\t\t\t\t\tCE_DEBUG_DATA_PER_ROW,\n"
                "\t\t\t\t\t\t\t16, 1, buf + pos,\n"
                "\t\t\t\t\t\t\t(ssize_t)PAGE_SIZE\n"
                "\t\t\t\t\t\t\t- pos, false);\n"
                "\t\t\t\tpos +=\n"
                "\t\t\t\tCE_DEBUG_PRINT_BUF_SIZE(CE_DEBUG_DATA_PER_ROW);\n"
                "\t\t\t\tpos += snprintf(buf + pos, PAGE_SIZE - pos,\n"
                "\t\t\t\t\t\t\"\\n\");\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn pos;\n"
                "}\n",
                "static uint32_t hif_dump_desc_data_buf(uint8_t *buf, ssize_t pos,\n"
                "\t\t\t\t\tuint8_t *data, uint32_t data_len)\n"
                "{\n"
                "\tuint32_t offset; /* COS17_CE_SERVICE_HEXDUMP_OOB_FIX */\n"
                "\n"
                "\tif (pos >= PAGE_SIZE)\n"
                "\t\treturn pos;\n"
                "\n"
                "\tpos += scnprintf(buf + pos, PAGE_SIZE - pos, \"Data:(Max%dBytes)\\n\",\n"
                "\t\t\t CE_DEBUG_MAX_DATA_BUF_SIZE);\n"
                "\n"
                "\tif ((data_len > 0) && data) {\n"
                "\t\tfor (offset = 0; offset < data_len && pos < PAGE_SIZE;\n"
                "\t\t     offset += CE_DEBUG_DATA_PER_ROW) {\n"
                "\t\t\tuint32_t row_len = min_t(uint32_t,\n"
                "\t\t\t\t\t\t CE_DEBUG_DATA_PER_ROW,\n"
                "\t\t\t\t\t\t data_len - offset);\n"
                "\t\t\tint dumped = hex_dump_to_buffer(data + offset,\n"
                "\t\t\t\t\t\t\trow_len, 16, 1,\n"
                "\t\t\t\t\t\t\tbuf + pos,\n"
                "\t\t\t\t\t\t\tPAGE_SIZE - pos,\n"
                "\t\t\t\t\t\t\tfalse);\n"
                "\n"
                "\t\t\tpos += min_t(ssize_t, dumped,\n"
                "\t\t\t\t     (ssize_t)(PAGE_SIZE - pos - 1));\n"
                "\t\t\tpos += scnprintf(buf + pos, PAGE_SIZE - pos, \"\\n\");\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn pos;\n"
                "}\n",
            ),
            (
                "\tlen += snprintf(buf, PAGE_SIZE - len,\n"
                "\t\t\t\"\\nTime:%lld.%06lld, CE:%d, EventType: %s, EventIndex: %d\\nDataAddr=%pK\",\n"
                "\t\t\tsecs, usecs, ce_hist->hist_id,\n"
                "\t\t\tce_event_type_to_str(event->type),\n"
                "\t\t\tevent->index, event->memory);\n"
                "#ifdef HIF_CE_DEBUG_DATA_BUF\n"
                "\tlen += snprintf(buf + len, PAGE_SIZE - len, \", Data len=%zu\",\n"
                "\t\t\tevent->actual_data_len);\n"
                "#endif\n"
                "\n"
                "\tlen += snprintf(buf + len, PAGE_SIZE - len, \"\\nCE descriptor: \");\n"
                "\n"
                "\thex_dump_to_buffer(&event->descriptor, sizeof(union ce_desc),\n"
                "\t\t\t\t16, 1, buf + len,\n"
                "\t\t\t\t(ssize_t)PAGE_SIZE - len, false);\n"
                "\tlen += CE_DEBUG_PRINT_BUF_SIZE(sizeof(union ce_desc));\n"
                "\tlen += snprintf(buf + len, PAGE_SIZE - len, \"\\n\");\n"
                "\n"
                "#ifdef HIF_CE_DEBUG_DATA_BUF\n"
                "\tif (ce_hist->data_enable[ce_hist->hist_id])\n"
                "\t\tlen = hif_dump_desc_data_buf(buf, len, event->data,\n"
                "\t\t\t\t\t\t(event->actual_data_len <\n"
                "\t\t\t\t\t\t CE_DEBUG_MAX_DATA_BUF_SIZE) ?\n"
                "\t\t\t\t\t\tevent->actual_data_len :\n"
                "\t\t\t\t\t\tCE_DEBUG_MAX_DATA_BUF_SIZE);\n"
                "#endif /*HIF_CE_DEBUG_DATA_BUF*/\n"
                "\n"
                "\tlen += snprintf(buf + len, PAGE_SIZE - len, \"END\\n\");\n",
                "\tlen += scnprintf(buf, PAGE_SIZE - len,\n"
                "\t\t\t \"\\nTime:%lld.%06lld, CE:%d, EventType: %s, EventIndex: %d\\nDataAddr=%pK\",\n"
                "\t\t\t secs, usecs, ce_hist->hist_id,\n"
                "\t\t\t ce_event_type_to_str(event->type),\n"
                "\t\t\t event->index, event->memory);\n"
                "#ifdef HIF_CE_DEBUG_DATA_BUF\n"
                "\tlen += scnprintf(buf + len, PAGE_SIZE - len, \", Data len=%zu\",\n"
                "\t\t\t event->actual_data_len);\n"
                "#endif\n"
                "\n"
                "\tlen += scnprintf(buf + len, PAGE_SIZE - len, \"\\nCE descriptor: \");\n"
                "\n"
                "\tif (len < PAGE_SIZE) {\n"
                "\t\tint dumped = hex_dump_to_buffer(&event->descriptor,\n"
                "\t\t\t\t\t\tsizeof(union ce_desc),\n"
                "\t\t\t\t\t\t16, 1, buf + len,\n"
                "\t\t\t\t\t\tPAGE_SIZE - len, false);\n"
                "\t\tlen += min_t(ssize_t, dumped,\n"
                "\t\t\t     (ssize_t)(PAGE_SIZE - len - 1));\n"
                "\t}\n"
                "\tlen += scnprintf(buf + len, PAGE_SIZE - len, \"\\n\");\n"
                "\n"
                "#ifdef HIF_CE_DEBUG_DATA_BUF\n"
                "\tif (ce_hist->data_enable[ce_hist->hist_id])\n"
                "\t\tlen = hif_dump_desc_data_buf(buf, len, event->data,\n"
                "\t\t\t\t\t\t(event->actual_data_len <\n"
                "\t\t\t\t\t\t CE_DEBUG_MAX_DATA_BUF_SIZE) ?\n"
                "\t\t\t\t\t\tevent->actual_data_len :\n"
                "\t\t\t\t\t\tCE_DEBUG_MAX_DATA_BUF_SIZE);\n"
                "#endif /*HIF_CE_DEBUG_DATA_BUF*/\n"
                "\n"
                "\tlen += scnprintf(buf + len, PAGE_SIZE - len, \"END\\n\");\n",
            ),
            (
                "\tfor (ce_id = 0; ce_id < CE_COUNT_MAX; ce_id++) {\n"
                "\t\tlen += snprintf(buf + len, PAGE_SIZE - len, \" CE%d: %d\\n\",\n"
                "\t\t\t\tce_id, ce_hist->data_enable[ce_id]);\n"
                "\t}\n",
                "\tfor (ce_id = 0; ce_id < CE_COUNT_MAX; ce_id++) {\n"
                "\t\tlen += scnprintf(buf + len, PAGE_SIZE - len, \" CE%d: %d\\n\",\n"
                "\t\t\t\t ce_id, ce_hist->data_enable[ce_id]);\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qca-wifi-host-cmn/umac/cmn_services/serialization/src/wlan_serialization_non_scan.c",
        "/* COS17_SER_NON_SCAN_NULL_FIX */",
        "wlan_serialization_non_scan.c check ser_pdev_obj and ser_vdev_obj before computing queue pointers",
        [
            (
                "\tpdev_queue = &ser_pdev_obj->pdev_q[SER_PDEV_QUEUE_COMP_NON_SCAN];\n"
                "\n"
                "\tser_vdev_obj = wlan_serialization_get_vdev_obj(vdev);\n"
                "\tvdev_queue = &ser_vdev_obj->vdev_q[SER_VDEV_QUEUE_COMP_NON_SCAN];\n"
                "\n"
                "\tif (!ser_pdev_obj) {\n"
                "\t\tser_err(\"Can't find ser_pdev_obj\");\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tif (!ser_pdev_obj) { /* COS17_SER_NON_SCAN_NULL_FIX */\n"
                "\t\tser_err(\"Can't find ser_pdev_obj\");\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\tpdev_queue = &ser_pdev_obj->pdev_q[SER_PDEV_QUEUE_COMP_NON_SCAN];\n"
                "\n"
                "\tser_vdev_obj = wlan_serialization_get_vdev_obj(vdev);\n"
                "\tif (!ser_vdev_obj) {\n"
                "\t\tser_err(\"Can't find ser_vdev_obj\");\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\tvdev_queue = &ser_vdev_obj->vdev_q[SER_VDEV_QUEUE_COMP_NON_SCAN];\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qca-wifi-host-cmn/umac/cmn_services/serialization/src/wlan_serialization_scan.c",
        "/* COS17_SER_SCAN_NULL_FIX */",
        "wlan_serialization_scan.c check ser_pdev_obj before computing pdev_queue pointer",
        [
            (
                "\tpdev_queue = &ser_pdev_obj->pdev_q[SER_PDEV_QUEUE_COMP_SCAN];\n"
                "\n"
                "\tif (!ser_pdev_obj) {\n"
                "\t\tser_err(\"Can't find ser_pdev_obj\");\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tif (!ser_pdev_obj) { /* COS17_SER_SCAN_NULL_FIX */\n"
                "\t\tser_err(\"Can't find ser_pdev_obj\");\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\tpdev_queue = &ser_pdev_obj->pdev_q[SER_PDEV_QUEUE_COMP_SCAN];\n",
            ),
        ],
    )
