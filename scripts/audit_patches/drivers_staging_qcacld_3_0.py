"""Per-folder kernel audit patches for drivers/staging/qcacld-3.0."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/staging/qcacld-3.0."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sap/src/sap_module.c",
        "/* COS17_QCACLD_SAP_OWE_FIX */",
        "sap_module.c widen OWE IE length to prevent uint8_t wraparound and guard DH IE 3-byte read",
        [
            (
                "static int wlansap_validate_owe_ie(const uint8_t *ie, uint32_t remaining_ie_len)\n"
                "{\n"
                "\tuint8_t ie_id, ie_len, ie_ext_id = 0;\n",
                "static int wlansap_validate_owe_ie(const uint8_t *ie, uint32_t remaining_ie_len)\n"
                "{\n"
                "\tuint8_t ie_id, ie_ext_id = 0;\n"
                "\tuint32_t ie_len; /* COS17_QCACLD_SAP_OWE_FIX */\n",
            ),
            (
                "\tcase DOT11F_EID_DH_PARAMETER_ELEMENT:\n"
                "\t\tie_ext_id = ie[2];\n",
                "\tcase DOT11F_EID_DH_PARAMETER_ELEMENT:\n"
                "\t\tif (remaining_ie_len < 3) {\n"
                "\t\t\tsap_err(\"DH IE too short\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tie_ext_id = ie[2];\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sap/src/sap_fsm.c",
        "/* COS17_SAP_FSM_NULL_CTX_FIX */",
        "sap_fsm.c defer taking sap_ctx->ch_params address until after NULL check",
        [
            (
                "\tstruct ch_params *ch_params = &sap_ctx->ch_params;\n"
                "\tstruct mac_context *mac;\n"
                "\n"
                "\tif (!sap_ctx) {\n"
                "\t\tsap_err(\"null sap_ctx\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tstruct ch_params *ch_params; /* COS17_SAP_FSM_NULL_CTX_FIX */\n"
                "\tstruct mac_context *mac;\n"
                "\n"
                "\tif (!sap_ctx) {\n"
                "\t\tsap_err(\"null sap_ctx\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tch_params = &sap_ctx->ch_params;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_ioctl.c",
        "/* COS17_HDD_ROAM_REFRESH_MS_FIX */",
        "wlan_hdd_ioctl.c validate neighbor scan refresh period in milliseconds",
        [
            (
                "\tuint8_t roam_scan_refresh_period = 0;\n"
                "\tuint16_t neighbor_scan_refresh_period =\n"
                "\t\tcfg_default(CFG_LFR_NEIGHBOR_SCAN_RESULTS_REFRESH_PERIOD);\n",
                "\tuint8_t roam_scan_refresh_period = 0;\n"
                "\tuint32_t refresh_period_ms; /* COS17_HDD_ROAM_REFRESH_MS_FIX */\n"
                "\tuint16_t neighbor_scan_refresh_period =\n"
                "\t\tcfg_default(CFG_LFR_NEIGHBOR_SCAN_RESULTS_REFRESH_PERIOD);\n",
            ),
            (
                "\tif (!cfg_in_range(CFG_LFR_NEIGHBOR_SCAN_RESULTS_REFRESH_PERIOD,\n"
                "\t\t\t  roam_scan_refresh_period)) {\n"
                "\t\thdd_err(\"Neighbor scan results refresh period value %d is out of range (Min: %d Max: %d)\",\n"
                "\t\t\troam_scan_refresh_period,\n"
                "\t\t\t(cfg_min(CFG_LFR_NEIGHBOR_SCAN_RESULTS_REFRESH_PERIOD)\n"
                "\t\t\t / 1000),\n"
                "\t\t\t(cfg_max(CFG_LFR_NEIGHBOR_SCAN_RESULTS_REFRESH_PERIOD)\n"
                "\t\t\t / 1000));\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tneighbor_scan_refresh_period = roam_scan_refresh_period * 1000;\n",
                "\trefresh_period_ms = (uint32_t)roam_scan_refresh_period * 1000;\n"
                "\tif (!cfg_in_range(CFG_LFR_NEIGHBOR_SCAN_RESULTS_REFRESH_PERIOD,\n"
                "\t\t\t  refresh_period_ms)) {\n"
                "\t\thdd_err(\"Neighbor scan results refresh period value %d is out of range (Min: %d Max: %d)\",\n"
                "\t\t\troam_scan_refresh_period,\n"
                "\t\t\t(cfg_min(CFG_LFR_NEIGHBOR_SCAN_RESULTS_REFRESH_PERIOD)\n"
                "\t\t\t / 1000),\n"
                "\t\t\t(cfg_max(CFG_LFR_NEIGHBOR_SCAN_RESULTS_REFRESH_PERIOD)\n"
                "\t\t\t / 1000));\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tneighbor_scan_refresh_period = (uint16_t)refresh_period_ms;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_stats.c",
        "/* COS17_HDD_STATS_VDEV_LOOP_FIX */",
        "wlan_hdd_stats.c compare uint8_t vdev_id against WLAN_INVALID_VDEV_ID and reset CPU loop index",
        [
            (
                "\t\tif (adapter->vdev_id == INVAL_VDEV_ID) {\n"
                "\t\t\thdd_adapter_dev_put_debug(adapter, dbgid);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\thdd_debug(\"adapter: %u\", adapter->vdev_id);\n"
                "\t\tfor (; i < NUM_CPUS; i++) {\n",
                "\t\tif (adapter->vdev_id == WLAN_INVALID_VDEV_ID) { /* COS17_HDD_STATS_VDEV_LOOP_FIX */\n"
                "\t\t\thdd_adapter_dev_put_debug(adapter, dbgid);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\thdd_debug(\"adapter: %u\", adapter->vdev_id);\n"
                "\t\tfor (i = 0; i < NUM_CPUS; i++) {\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/csr/csr_api_roam.c",
        "/* COS17_CSR_OPR_FREQ_U32_FIX */",
        "csr_api_roam.c widen opr_freq to uint32_t to prevent MHz frequency truncation",
        [
            (
                "\tenum reg_wifi_band band = REG_BAND_2G;\n"
                "\tuint8_t opr_freq = 0;\n",
                "\tenum reg_wifi_band band = REG_BAND_2G;\n"
                "\tuint32_t opr_freq = 0; /* COS17_CSR_OPR_FREQ_U32_FIX */\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_dev_if.c",
        "/* COS17_WMA_INVALID_TXPOWER_U8_FIX */",
        "wma_dev_if.c use uint8_t maxTxPower so REG_INVALID_TXPOWER (255) matches INVALID_TXPOWER",
        [
            (
                "\t\t\tuint8_t dtimPeriod, uint8_t shortSlotTimeSupported,\n"
                "\t\t\tuint8_t llbCoexist, int8_t maxTxPower)\n",
                "\t\t\tuint8_t dtimPeriod, uint8_t shortSlotTimeSupported,\n"
                "\t\t\tuint8_t llbCoexist, uint8_t maxTxPower) /* COS17_WMA_INVALID_TXPOWER_U8_FIX */\n",
            ),
            (
                "\t\t\telse\n"
                "\t\t\t\tmlme_set_max_reg_power(intr[vdev_id].vdev,\n"
                "\t\t\t\t\t\t       maxTxPower);\n",
                "\t\t\telse\n"
                "\t\t\t\tmlme_set_max_reg_power(intr[vdev_id].vdev,\n"
                "\t\t\t\t\t\t       (int8_t)maxTxPower);\n",
            ),
        ],
    )
