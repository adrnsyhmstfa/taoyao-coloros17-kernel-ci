"""Round 3 Wave 4 kernel audit fixes: qca-wifi-host-cmn UMAC / target_if / os_if / spectral."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 3 Wave 4 qca-wifi-host-cmn fixes (os_if, spectral, target_if, umac)."""
    base = "drivers/staging/qca-wifi-host-cmn"

    # =========================================================================
    # os_if/
    # =========================================================================

    # [R3-W4-1] os_if/linux/wifi_pos/src/os_if_wifi_pos.c:
    # - Validate CLD80211_ATTR_CMD length >= sizeof(uint32_t) before nla_get_u32 (NULL policy).
    # - Prevent 32-bit integer overflow in (field_info->count - 1) * sizeof(struct wifi_pos_field).
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/os_if/linux/wifi_pos/src/os_if_wifi_pos.c",
        "/* COS17_R3_OSIF_WIFI_POS_FIX */",
        "os_if_wifi_pos.c validate CLD80211_ATTR_CMD nla_len and prevent 32-bit wrap in field_info count",
        [
            (
                "\treq->pid = pid;\n"
                "\treq->msg_type = map_cld_vendor_sub_cmd_to_wifi_pos_cmd(\n"
                "\t\t\t\tnla_get_u32(tb[CLD80211_ATTR_CMD]));\n",
                "\tif (!tb[CLD80211_ATTR_CMD] || /* COS17_R3_OSIF_WIFI_POS_FIX */\n"
                "\t    nla_len(tb[CLD80211_ATTR_CMD]) < sizeof(uint32_t)) {\n"
                "\t\tosif_err(\"Invalid CLD80211_ATTR_CMD attribute\");\n"
                "\t\treturn OEM_ERR_INVALID_MESSAGE_LENGTH;\n"
                "\t}\n"
                "\treq->pid = pid;\n"
                "\treq->msg_type = map_cld_vendor_sub_cmd_to_wifi_pos_cmd(\n"
                "\t\t\t\tnla_get_u32(tb[CLD80211_ATTR_CMD]));\n",
            ),
            (
                "\texpected_field_info_size = sizeof(*field_info) +\n"
                "\t\t(field_info->count - 1) * sizeof(struct wifi_pos_field);\n"
                "\n"
                "\tif (nl_field_info_size < expected_field_info_size) {\n"
                "\t\tosif_err(\"Insufficient len for total no.of %u fields\",\n"
                "\t\t\t field_info->count);\n"
                "\t\treturn OEM_ERR_INVALID_MESSAGE_LENGTH;\n"
                "\t}\n",
                "\tif ((field_info->count - 1) >\n"
                "\t    (nl_field_info_size - sizeof(*field_info)) /\n"
                "\t    sizeof(struct wifi_pos_field)) {\n"
                "\t\tosif_err(\"Insufficient len for total no.of %u fields\",\n"
                "\t\t\t field_info->count);\n"
                "\t\treturn OEM_ERR_INVALID_MESSAGE_LENGTH;\n"
                "\t}\n"
                "\texpected_field_info_size = sizeof(*field_info) +\n"
                "\t\t(field_info->count - 1) * sizeof(struct wifi_pos_field);\n"
                "\tif (nl_field_info_size < expected_field_info_size)\n"
                "\t\treturn OEM_ERR_INVALID_MESSAGE_LENGTH;\n",
            ),
        ],
    )

    # [R3-W4-2] os_if/linux/spectral/src/wlan_cfg80211_spectral.c:
    # - Zero-init stack struct spectral_cp_request sscan_req across all handlers (prevents ~92B stack infoleak).
    # - Check QDF_IS_STATUS_ERROR(status) after ucfg_spectral_control() before serializing reply attributes.
    # - Validate nla_len >= sizeof(uint32_t) in get_status() where nla_parse uses NULL policy.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/os_if/linux/spectral/src/wlan_cfg80211_spectral.c",
        "/* COS17_R3_OSIF_SPECTRAL_FIX */",
        "wlan_cfg80211_spectral.c zero-init sscan_req, check ucfg_spectral_control status, and check nla_len",
        [
            (
                "\tstruct spectral_cp_request sscan_req;\n"
                "\tenum spectral_scan_mode sscan_mode = SPECTRAL_SCAN_MODE_NORMAL;\n"
                "\tQDF_STATUS status;\n"
                "\n"
                "\tif (wlan_cfg80211_nla_parse(\n"
                "\t\t\ttb,\n"
                "\t\t\tQCA_WLAN_VENDOR_ATTR_SPECTRAL_SCAN_CONFIG_MAX,\n"
                "\t\t\tdata,\n"
                "\t\t\tdata_len,\n"
                "\t\t\tspectral_scan_policy)) {\n"
                "\t\tosif_err(\"Invalid Spectral Scan config ATTR\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tb[QCA_WLAN_VENDOR_ATTR_SPECTRAL_SCAN_MODE]) {\n",
                "\tstruct spectral_cp_request sscan_req = { 0 }; /* COS17_R3_OSIF_SPECTRAL_FIX */\n"
                "\tenum spectral_scan_mode sscan_mode = SPECTRAL_SCAN_MODE_NORMAL;\n"
                "\tQDF_STATUS status;\n"
                "\n"
                "\tif (wlan_cfg80211_nla_parse(\n"
                "\t\t\ttb,\n"
                "\t\t\tQCA_WLAN_VENDOR_ATTR_SPECTRAL_SCAN_CONFIG_MAX,\n"
                "\t\t\tdata,\n"
                "\t\t\tdata_len,\n"
                "\t\t\tspectral_scan_policy)) {\n"
                "\t\tosif_err(\"Invalid Spectral Scan config ATTR\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tb[QCA_WLAN_VENDOR_ATTR_SPECTRAL_SCAN_MODE]) {\n",
            ),
            (
                "\tsscan_req.ss_mode = sscan_mode;\n"
                "\tsscan_req.req_id = SPECTRAL_GET_CONFIG;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tsconfig = &sscan_req.config_req.sscan_config;\n",
                "\tsscan_req.ss_mode = sscan_mode;\n"
                "\tsscan_req.req_id = SPECTRAL_GET_CONFIG;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\tgoto fail;\n"
                "\tsconfig = &sscan_req.config_req.sscan_config;\n",
            ),
            (
                "\tsscan_req.ss_mode = sscan_mode;\n"
                "\tsscan_req.req_id = SPECTRAL_GET_DEBUG_LEVEL;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tspectral_dbg_level = sscan_req.debug_req.spectral_dbg_level;\n",
                "\tsscan_req.ss_mode = sscan_mode;\n"
                "\tsscan_req.req_id = SPECTRAL_GET_DEBUG_LEVEL;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\tgoto fail;\n"
                "\tspectral_dbg_level = sscan_req.debug_req.spectral_dbg_level;\n",
            ),
            (
                "\tstruct spectral_caps *scaps;\n"
                "\tstruct sk_buff *skb;\n"
                "\tstruct spectral_cp_request sscan_req;\n"
                "\tQDF_STATUS status;\n"
                "\n"
                "\tsscan_req.req_id = SPECTRAL_GET_CAPABILITY_INFO;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tscaps = &sscan_req.caps_req.sscan_caps;\n",
                "\tstruct spectral_caps *scaps;\n"
                "\tstruct sk_buff *skb;\n"
                "\tstruct spectral_cp_request sscan_req = { 0 };\n"
                "\tQDF_STATUS status;\n"
                "\n"
                "\tsscan_req.req_id = SPECTRAL_GET_CAPABILITY_INFO;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\treturn qdf_status_to_os_return(status);\n"
                "\tscaps = &sscan_req.caps_req.sscan_caps;\n",
            ),
            (
                "\tstruct spectral_diag_stats *spetcral_diag;\n"
                "\tstruct sk_buff *skb;\n"
                "\tstruct spectral_cp_request sscan_req;\n"
                "\tQDF_STATUS status;\n"
                "\n"
                "\tsscan_req.req_id = SPECTRAL_GET_DIAG_STATS;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tspetcral_diag = &sscan_req.diag_req.sscan_diag;\n",
                "\tstruct spectral_diag_stats *spetcral_diag;\n"
                "\tstruct sk_buff *skb;\n"
                "\tstruct spectral_cp_request sscan_req = { 0 };\n"
                "\tQDF_STATUS status;\n"
                "\n"
                "\tsscan_req.req_id = SPECTRAL_GET_DIAG_STATS;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\treturn qdf_status_to_os_return(status);\n"
                "\tspetcral_diag = &sscan_req.diag_req.sscan_diag;\n",
            ),
            (
                "\tstruct spectral_scan_state sscan_state = { 0 };\n"
                "\tstruct sk_buff *skb;\n"
                "\tstruct spectral_cp_request sscan_req;\n"
                "\tenum spectral_scan_mode sscan_mode = SPECTRAL_SCAN_MODE_NORMAL;\n"
                "\tQDF_STATUS status;\n"
                "\n"
                "\tif (wlan_cfg80211_nla_parse(\n"
                "\t\t\ttb,\n"
                "\t\t\tQCA_WLAN_VENDOR_ATTR_SPECTRAL_SCAN_STATUS_MAX,\n"
                "\t\t\tdata,\n"
                "\t\t\tdata_len,\n"
                "\t\t\tNULL)) {\n"
                "\t\tosif_err(\"Invalid Spectral Scan config ATTR\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tb[QCA_WLAN_VENDOR_ATTR_SPECTRAL_SCAN_STATUS_MODE]) {\n"
                "\t\tstatus = convert_spectral_mode_nl_to_internal(nla_get_u32(tb\n"
                "\t\t[QCA_WLAN_VENDOR_ATTR_SPECTRAL_SCAN_STATUS_MODE]), &sscan_mode);\n"
                "\n"
                "\t\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* Sending a request and extracting response from it has to be atomic */\n"
                "\tsscan_req.ss_mode = sscan_mode;\n"
                "\tsscan_req.req_id = SPECTRAL_IS_ACTIVE;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tsscan_state.is_active = sscan_req.status_req.is_active;\n"
                "\n"
                "\tsscan_req.ss_mode = sscan_mode;\n"
                "\tsscan_req.req_id = SPECTRAL_IS_ENABLED;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tsscan_state.is_enabled = sscan_req.status_req.is_enabled;\n",
                "\tstruct spectral_scan_state sscan_state = { 0 };\n"
                "\tstruct sk_buff *skb;\n"
                "\tstruct spectral_cp_request sscan_req = { 0 };\n"
                "\tenum spectral_scan_mode sscan_mode = SPECTRAL_SCAN_MODE_NORMAL;\n"
                "\tQDF_STATUS status;\n"
                "\n"
                "\tif (wlan_cfg80211_nla_parse(\n"
                "\t\t\ttb,\n"
                "\t\t\tQCA_WLAN_VENDOR_ATTR_SPECTRAL_SCAN_STATUS_MAX,\n"
                "\t\t\tdata,\n"
                "\t\t\tdata_len,\n"
                "\t\t\tNULL)) {\n"
                "\t\tosif_err(\"Invalid Spectral Scan config ATTR\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tb[QCA_WLAN_VENDOR_ATTR_SPECTRAL_SCAN_STATUS_MODE]) {\n"
                "\t\tif (nla_len(tb[QCA_WLAN_VENDOR_ATTR_SPECTRAL_SCAN_STATUS_MODE]) <\n"
                "\t\t    sizeof(uint32_t))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tstatus = convert_spectral_mode_nl_to_internal(nla_get_u32(tb\n"
                "\t\t[QCA_WLAN_VENDOR_ATTR_SPECTRAL_SCAN_STATUS_MODE]), &sscan_mode);\n"
                "\n"
                "\t\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* Sending a request and extracting response from it has to be atomic */\n"
                "\tsscan_req.ss_mode = sscan_mode;\n"
                "\tsscan_req.req_id = SPECTRAL_IS_ACTIVE;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\treturn qdf_status_to_os_return(status);\n"
                "\tsscan_state.is_active = sscan_req.status_req.is_active;\n"
                "\n"
                "\tsscan_req.ss_mode = sscan_mode;\n"
                "\tsscan_req.req_id = SPECTRAL_IS_ENABLED;\n"
                "\tstatus = ucfg_spectral_control(pdev, &sscan_req);\n"
                "\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\treturn qdf_status_to_os_return(status);\n"
                "\tsscan_state.is_enabled = sscan_req.status_req.is_enabled;\n",
            ),
        ],
    )

    # [R3-W4-3] os_if/linux/spectral/src/os_if_spectral_netlink.c:
    # - Guard NULL ps->skb[smsg_type] before dereferencing ->data in SPECTRAL_MSG_BUF_SAVED path.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/os_if/linux/spectral/src/os_if_spectral_netlink.c",
        "/* COS17_R3_SPECTRAL_NL_NULL_FIX */",
        "os_if_spectral_netlink.c guard NULL ps->skb[smsg_type] before dereferencing data",
        [
            (
                "\t} else if (buf_type == SPECTRAL_MSG_BUF_SAVED) {\n"
                "\t\tQDF_ASSERT(ps->skb[smsg_type]);\n"
                "\t\tspectral_nlh = (struct nlmsghdr *)ps->skb[smsg_type]->data;\n"
                "\t\tbuf = NLMSG_DATA(spectral_nlh);\n",
                "\t} else if (buf_type == SPECTRAL_MSG_BUF_SAVED) { /* COS17_R3_SPECTRAL_NL_NULL_FIX */\n"
                "\t\tQDF_ASSERT(ps->skb[smsg_type]);\n"
                "\t\tif (!ps->skb[smsg_type])\n"
                "\t\t\treturn NULL;\n"
                "\t\tspectral_nlh = (struct nlmsghdr *)ps->skb[smsg_type]->data;\n"
                "\t\tbuf = NLMSG_DATA(spectral_nlh);\n",
            ),
        ],
    )

    # [R3-W4-4] os_if/linux/ftm/src/wlan_ioctl_ftm.c:
    # - Reject negative/zero length before qdf_mem_malloc(length).
    # - Return QDF_STATUS_E_FAULT instead of raw copy_to_user byte count.
    # - Convert QDF_STATUS_E_FAILURE via qdf_status_to_os_return in int ioctl entrypoint.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/os_if/linux/ftm/src/wlan_ioctl_ftm.c",
        "/* COS17_R3_OSIF_FTM_IOCTL_FIX */",
        "wlan_ioctl_ftm.c validate length > 0, map copy_to_user failure, and return negative errno",
        [
            (
                "\tif (length > WLAN_FTM_DATA_MAX_LEN)\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n",
                "\tif (length <= 0 || length > WLAN_FTM_DATA_MAX_LEN) /* COS17_R3_OSIF_FTM_IOCTL_FIX */\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n",
            ),
            (
                "\tif (!error)\n"
                "\t\terror = copy_to_user((userdata - sizeof(int)), buffer, length);\n"
                "\telse\n",
                "\tif (!error) {\n"
                "\t\tif (copy_to_user((userdata - sizeof(int)), buffer, length))\n"
                "\t\t\terror = QDF_STATUS_E_FAULT;\n"
                "\t} else\n",
            ),
            (
                "\tif (!ftm_pdev_obj) {\n"
                "\t\tftm_err(\"Failed to get ftm pdev component\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
                "\tif (!ftm_pdev_obj) {\n"
                "\t\tftm_err(\"Failed to get ftm pdev component\");\n"
                "\t\treturn qdf_status_to_os_return(QDF_STATUS_E_FAILURE);\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W4-5] os_if/linux/scan/src/wlan_cfg80211_scan.c:
    # - Free dequeued vendor scan req on !netdev or vdev_try_get_ref failure paths.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/os_if/linux/scan/src/wlan_cfg80211_scan.c",
        "/* COS17_R3_OSIF_SCAN_REQ_LEAK_FIX */",
        "wlan_cfg80211_scan.c free vendor scan req on !netdev and vdev_try_get_ref failure",
        [
            (
                "\tif (!netdev) {\n"
                "\t\tosif_err(\"net dev is NULL,Drop scan event Id: %d\", scan_id);\n"
                "\t\tgoto allow_suspend;\n"
                "\t}\n"
                "\n"
                "\t/* Make sure vdev is active */\n"
                "\tstatus = wlan_objmgr_vdev_try_get_ref(vdev, WLAN_OSIF_ID);\n"
                "\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\tosif_err(\"Failed to get vdev reference: scan Id: %d\", scan_id);\n"
                "\t\tgoto allow_suspend;\n"
                "\t}\n",
                "\tif (!netdev) { /* COS17_R3_OSIF_SCAN_REQ_LEAK_FIX */\n"
                "\t\tosif_err(\"net dev is NULL,Drop scan event Id: %d\", scan_id);\n"
                "\t\tif (NL_SCAN != source)\n"
                "\t\t\tqdf_mem_free(req);\n"
                "\t\tgoto allow_suspend;\n"
                "\t}\n"
                "\n"
                "\t/* Make sure vdev is active */\n"
                "\tstatus = wlan_objmgr_vdev_try_get_ref(vdev, WLAN_OSIF_ID);\n"
                "\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\tosif_err(\"Failed to get vdev reference: scan Id: %d\", scan_id);\n"
                "\t\tif (NL_SCAN != source)\n"
                "\t\t\tqdf_mem_free(req);\n"
                "\t\tgoto allow_suspend;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # spectral/
    # =========================================================================

    # [R3-W4-6] spectral/core/spectral_common.c:
    # - Zero-init sp_out and check sptrlc_get_* return values before copying out.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/spectral/core/spectral_common.c",
        "/* COS17_R3_SPECTRAL_COMMON_FIX */",
        "spectral_common.c zero-init sp_out and check sptrlc_get_* return status",
        [
            (
                "\tstruct spectral_config sp_out;\n",
                "\tstruct spectral_config sp_out = { 0 }; /* COS17_R3_SPECTRAL_COMMON_FIX */\n",
            ),
            (
                "\tcase SPECTRAL_GET_CONFIG:\n"
                "\t\tsc->sptrlc_get_spectral_config(pdev, &sp_out, smode);\n",
                "\tcase SPECTRAL_GET_CONFIG:\n"
                "\t\tret = sc->sptrlc_get_spectral_config(pdev, &sp_out, smode);\n"
                "\t\tif (QDF_IS_STATUS_ERROR(ret))\n"
                "\t\t\tgoto bad;\n",
            ),
            (
                "\t\t\tcaps  = &sscan_req->caps_req.sscan_caps;\n"
                "\t\t\tsc->sptrlc_get_spectral_capinfo(pdev, caps);\n",
                "\t\t\tcaps  = &sscan_req->caps_req.sscan_caps;\n"
                "\t\t\tret = sc->sptrlc_get_spectral_capinfo(pdev, caps);\n"
                "\t\t\tif (QDF_IS_STATUS_ERROR(ret))\n"
                "\t\t\t\tgoto bad;\n",
            ),
            (
                "\t\t\tdiag  = &sscan_req->diag_req.sscan_diag;\n"
                "\t\t\tsc->sptrlc_get_spectral_diagstats(pdev, diag);\n",
                "\t\t\tdiag  = &sscan_req->diag_req.sscan_diag;\n"
                "\t\t\tret = sc->sptrlc_get_spectral_diagstats(pdev, diag);\n"
                "\t\t\tif (QDF_IS_STATUS_ERROR(ret))\n"
                "\t\t\t\tgoto bad;\n",
            ),
        ],
    )

    # [R3-W4-7] spectral/dispatcher/src/{wlan_spectral_ucfg_api,wlan_spectral_tgt_api,wlan_spectral_utils_api}.c:
    # - Return QDF_STATUS_E_PERM / CH_WIDTH_INVALID instead of negative Linux errnos.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/spectral/dispatcher/src/wlan_spectral_ucfg_api.c",
        "/* COS17_R3_SPECTRAL_UCFG_RET_FIX */",
        "wlan_spectral_ucfg_api.c return QDF_STATUS_E_PERM instead of -EPERM",
        [
            (
                "\tif (!pdev) {\n"
                "\t\tspectral_err(\"PDEV is NULL!\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tif (wlan_spectral_is_feature_disabled(wlan_pdev_get_psoc(pdev))) {\n"
                "\t\tspectral_info(\"Spectral is disabled\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tsc = spectral_get_spectral_ctx_from_pdev(pdev);\n"
                "\tif (!sc) {\n"
                "\t\tspectral_err(\"spectral context is NULL!\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n",
                "\tif (!pdev) { /* COS17_R3_SPECTRAL_UCFG_RET_FIX */\n"
                "\t\tspectral_err(\"PDEV is NULL!\");\n"
                "\t\treturn QDF_STATUS_E_PERM;\n"
                "\t}\n"
                "\n"
                "\tif (wlan_spectral_is_feature_disabled(wlan_pdev_get_psoc(pdev))) {\n"
                "\t\tspectral_info(\"Spectral is disabled\");\n"
                "\t\treturn QDF_STATUS_E_PERM;\n"
                "\t}\n"
                "\n"
                "\tsc = spectral_get_spectral_ctx_from_pdev(pdev);\n"
                "\tif (!sc) {\n"
                "\t\tspectral_err(\"spectral context is NULL!\");\n"
                "\t\treturn QDF_STATUS_E_PERM;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/spectral/dispatcher/src/wlan_spectral_tgt_api.c",
        "/* COS17_R3_SPECTRAL_TGT_RET_FIX */",
        "wlan_spectral_tgt_api.c return QDF_STATUS_E_PERM instead of -EPERM",
        [
            (
                "\tif (!pdev) {\n"
                "\t\tspectral_err(\"PDEV is NULL!\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\tsc = spectral_get_spectral_ctx_from_pdev(pdev);\n"
                "\tif (!sc) {\n"
                "\t\tspectral_err(\"spectral context is NULL!\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n",
                "\tif (!pdev) { /* COS17_R3_SPECTRAL_TGT_RET_FIX */\n"
                "\t\tspectral_err(\"PDEV is NULL!\");\n"
                "\t\treturn QDF_STATUS_E_PERM;\n"
                "\t}\n"
                "\tsc = spectral_get_spectral_ctx_from_pdev(pdev);\n"
                "\tif (!sc) {\n"
                "\t\tspectral_err(\"spectral context is NULL!\");\n"
                "\t\treturn QDF_STATUS_E_PERM;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/spectral/dispatcher/src/wlan_spectral_utils_api.c",
        "/* COS17_R3_SPECTRAL_UTILS_RET_FIX */",
        "wlan_spectral_utils_api.c return CH_WIDTH_INVALID instead of -ENOTSUPP",
        [
            (
                "\tif (!sc->legacy_cbacks.vdev_get_ch_width) {\n"
                "\t\tspectral_err(\"vdev_get_ch_width is not supported\");\n"
                "\t\treturn -ENOTSUPP;\n"
                "\t}\n",
                "\tif (!sc->legacy_cbacks.vdev_get_ch_width) { /* COS17_R3_SPECTRAL_UTILS_RET_FIX */\n"
                "\t\tspectral_err(\"vdev_get_ch_width is not supported\");\n"
                "\t\treturn CH_WIDTH_INVALID;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # target_if/
    # =========================================================================

    # [R3-W4-8] target_if/cfr/src/target_if_cfr_enh.c:
    # - Check offset < 0 / !pcfr->lut in get_lut_entry().
    # - Fix pointer arithmetic ul_mu_user_info++ instead of += sizeof(...).
    # - Create lut_lock BEFORE registering DBR / WMI tx completion handlers.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/cfr/src/target_if_cfr_enh.c",
        "/* COS17_R3_TGT_CFR_ENH_FIX */",
        "target_if_cfr_enh.c fix get_lut_entry bounds, ul_mu_user_info++, and lut_lock init order",
        [
            (
                "\tif (offset >= pcfr->lut_num) {\n"
                "\t\tcfr_err(\"Invalid offset %d, lut_num %d\",\n"
                "\t\t\toffset, pcfr->lut_num);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\treturn pcfr->lut[offset];\n",
                "\tif (!pcfr->lut || offset < 0 || /* COS17_R3_TGT_CFR_ENH_FIX */\n"
                "\t    (uint32_t)offset >= pcfr->lut_num) {\n"
                "\t\tcfr_err(\"Invalid offset %d, lut_num %d\",\n"
                "\t\t\toffset, pcfr->lut_num);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\treturn pcfr->lut[offset];\n",
            ),
            (
                "\t\tul_mu_user_info += sizeof(struct uplink_user_setup_info);\n",
                "\t\tul_mu_user_info++;\n",
            ),
            (
                "\ttarget_type = target_if_cfr_get_target_type(psoc);\n"
                "\n"
                "#if DIRECT_BUF_RX_ENABLE\n"
                "\tstatus = target_if_register_to_dbr_enh(pdev);\n",
                "\tqdf_spinlock_create(&pcfr->lut_lock);\n"
                "\ttarget_type = target_if_cfr_get_target_type(psoc);\n"
                "\n"
                "#if DIRECT_BUF_RX_ENABLE\n"
                "\tstatus = target_if_register_to_dbr_enh(pdev);\n",
            ),
            (
                "\tif (!pcfr->lut_timer_init) {\n"
                "\t\tqdf_timer_init(NULL,\n"
                "\t\t\t       &(pcfr->lut_age_timer),\n"
                "\t\t\t       lut_ageout_timer_task, (void *)pcfr,\n"
                "\t\t\t       QDF_TIMER_TYPE_WAKE_APPS);\n"
                "\t\tpcfr->lut_timer_init = 1;\n"
                "\t}\n"
                "\n"
                "\tqdf_spinlock_create(&pcfr->lut_lock);\n"
                "\n"
                "\treturn status;\n",
                "\tif (!pcfr->lut_timer_init) {\n"
                "\t\tqdf_timer_init(NULL,\n"
                "\t\t\t       &(pcfr->lut_age_timer),\n"
                "\t\t\t       lut_ageout_timer_task, (void *)pcfr,\n"
                "\t\t\t       QDF_TIMER_TYPE_WAKE_APPS);\n"
                "\t\tpcfr->lut_timer_init = 1;\n"
                "\t}\n"
                "\n"
                "\treturn status;\n",
            ),
        ],
    )

    # [R3-W4-9] target_if/cp_stats/src/target_if_cp_stats.c:
    # - Propagate wmi_unified_extract_infra_cp_stats status instead of always returning SUCCESS.
    # - Check rx_ops->process_infra_stats_event instead of wrong callback process_stats_event.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/cp_stats/src/target_if_cp_stats.c",
        "/* COS17_R3_TGT_CP_STATS_FIX */",
        "target_if_cp_stats.c return extract status and check process_infra_stats_event callback",
        [
            (
                "\tstatus = wmi_unified_extract_infra_cp_stats(wmi_hdl, data,\n"
                "\t\t\t\t\t\t    data_len, ev);\n"
                "\n"
                "\tcp_stats_debug(\"request_id %d\", ev->request_id);\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
                "\tstatus = wmi_unified_extract_infra_cp_stats(wmi_hdl, data, /* COS17_R3_TGT_CP_STATS_FIX */\n"
                "\t\t\t\t\t\t    data_len, ev);\n"
                "\n"
                "\tcp_stats_debug(\"request_id %d\", ev->request_id);\n"
                "\n"
                "\treturn status;\n",
            ),
            (
                "\trx_ops = target_if_cp_stats_get_rx_ops(psoc);\n"
                "\tif (!rx_ops || !rx_ops->process_stats_event) {\n"
                "\t\tcp_stats_err(\"callback not registered\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\twmi_handle = get_wmi_unified_hdl_from_psoc(psoc);\n"
                "\tif (!wmi_handle) {\n"
                "\t\tcp_stats_err(\"wmi_handle is null\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tstatus = target_if_infra_cp_stats_twt_event_alloc(&ev);\n",
                "\trx_ops = target_if_cp_stats_get_rx_ops(psoc);\n"
                "\tif (!rx_ops || !rx_ops->process_infra_stats_event) {\n"
                "\t\tcp_stats_err(\"callback not registered\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\twmi_handle = get_wmi_unified_hdl_from_psoc(psoc);\n"
                "\tif (!wmi_handle) {\n"
                "\t\tcp_stats_err(\"wmi_handle is null\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tstatus = target_if_infra_cp_stats_twt_event_alloc(&ev);\n",
            ),
        ],
    )

    # [R3-W4-10] target_if/crypto/src/target_if_crypto.c:
    # - Copy sizeof(params.key_rsc_ctr) (8B) instead of sizeof(pn) (16B) to avoid 8B struct OOB read.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/crypto/src/target_if_crypto.c",
        "/* COS17_R3_TGT_CRYPTO_PN_FIX */",
        "target_if_crypto.c copy sizeof(params.key_rsc_ctr) instead of sizeof(pn) to avoid OOB read",
        [
            (
                "\t/* Set PN check & security type in data path */\n"
                "\tqdf_mem_copy(&pn[0], &params.key_rsc_ctr, sizeof(pn));\n",
                "\t/* Set PN check & security type in data path */ /* COS17_R3_TGT_CRYPTO_PN_FIX */\n"
                "\tqdf_mem_copy(&pn[0], &params.key_rsc_ctr, sizeof(params.key_rsc_ctr));\n",
            ),
        ],
    )

    # [R3-W4-11] target_if/dp/src/target_if_dp.c:
    # - Free q_params when pdev lookup returns NULL.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/dp/src/target_if_dp.c",
        "/* COS17_R3_TGT_DP_LEAK_FIX */",
        "target_if_dp.c free q_params when pdev is NULL",
        [
            (
                "\tif (!pdev) {\n"
                "\t\ttarget_if_err(\"pdev with id %d is NULL\", q_params->pdev_id);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n",
                "\tif (!pdev) { /* COS17_R3_TGT_DP_LEAK_FIX */\n"
                "\t\ttarget_if_err(\"pdev with id %d is NULL\", q_params->pdev_id);\n"
                "\t\tqdf_mem_free(q_params);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W4-12] target_if/ftm/src/target_if_ftm.c:
    # - Release pdev and psoc refs when ftm_rx_ops is NULL.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/ftm/src/target_if_ftm.c",
        "/* COS17_R3_TGT_FTM_REF_FIX */",
        "target_if_ftm.c release pdev and psoc refs on NULL ftm_rx_ops",
        [
            (
                "\tftm_rx_ops = target_if_ftm_get_rx_ops(psoc);\n"
                "\tif (!ftm_rx_ops) {\n"
                "\t\tftm_err(\"ftm_rx_ops is NULL\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n",
                "\tftm_rx_ops = target_if_ftm_get_rx_ops(psoc);\n"
                "\tif (!ftm_rx_ops) { /* COS17_R3_TGT_FTM_REF_FIX */\n"
                "\t\tftm_err(\"ftm_rx_ops is NULL\");\n"
                "\t\twlan_objmgr_pdev_release_ref(pdev, WLAN_FTM_ID);\n"
                "\t\twlan_objmgr_psoc_release_ref(psoc, WLAN_FTM_ID);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W4-13] target_if/direct_buf_rx/src/target_if_direct_buf_rx_main.c:
    # - End srng access and return error when !ring_entry instead of dereferencing NULL.
    # - Clear freed pointers on fill/init error to prevent double-free on teardown.
    # - Bounds-check mod_id/srng_id and num_ptr > 0 before indexing dbr_mod_param/dbr_buf_pool.
    # - Widen loop index uint8_t i -> uint32_t i and release pdev ref / free dbr_entries on error.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/direct_buf_rx/src/target_if_direct_buf_rx_main.c",
        "/* COS17_R3_TGT_DBR_FIX */",
        "target_if_direct_buf_rx_main.c fix NULL ring_entry, double-free ptrs, bounds, and loop index",
        [
            (
                "\tif (!ring_entry) {\n"
                "\t\ttarget_if_dbr_qdf_show_ring_debug(pdev, mod_param->mod_id,\n"
                "\t\t\t\t\t\t  mod_param->srng_id);\n"
                "\t\tQDF_BUG(0);\n"
                "\t}\n",
                "\tif (!ring_entry) { /* COS17_R3_TGT_DBR_FIX */\n"
                "\t\ttarget_if_dbr_qdf_show_ring_debug(pdev, mod_param->mod_id,\n"
                "\t\t\t\t\t\t  mod_param->srng_id);\n"
                "\t\thal_srng_access_end(hal_soc, srng);\n"
                "\t\tQDF_BUG(0);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
            ),
            (
                "\t\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\t\tdirect_buf_rx_err(\"replenish failed with status : %d\",\n"
                "\t\t\t\t\t  status);\n"
                "\t\t\tqdf_mem_free(buf_vaddr_unaligned);\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n",
                "\t\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\t\tdirect_buf_rx_err(\"replenish failed with status : %d\",\n"
                "\t\t\t\t\t  status);\n"
                "\t\t\tdbr_buf_pool[idx].vaddr = NULL;\n"
                "\t\t\tdbr_buf_pool[idx].paddr = 0;\n"
                "\t\t\tqdf_mem_free(buf_vaddr_unaligned);\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!mod_param->dbr_ring_cfg) {\n"
                "\t\tqdf_mem_free(mod_param->dbr_ring_cap);\n"
                "\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t}\n"
                "\n"
                "\tstatus = target_if_dbr_init_ring(pdev, mod_param);\n"
                "\n"
                "\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\tdirect_buf_rx_err(\"DBR ring init failed\");\n"
                "\t\tqdf_mem_free(mod_param->dbr_ring_cfg);\n"
                "\t\tqdf_mem_free(mod_param->dbr_ring_cap);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
                "\tif (!mod_param->dbr_ring_cfg) {\n"
                "\t\tqdf_mem_free(mod_param->dbr_ring_cap);\n"
                "\t\tmod_param->dbr_ring_cap = NULL;\n"
                "\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t}\n"
                "\n"
                "\tstatus = target_if_dbr_init_ring(pdev, mod_param);\n"
                "\n"
                "\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\tdirect_buf_rx_err(\"DBR ring init failed\");\n"
                "\t\tqdf_mem_free(mod_param->dbr_ring_cfg);\n"
                "\t\tmod_param->dbr_ring_cfg = NULL;\n"
                "\t\tqdf_mem_free(mod_param->dbr_ring_cap);\n"
                "\t\tmod_param->dbr_ring_cap = NULL;\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
            ),
            (
                "\tmod_param = &dbr_pdev_obj->dbr_mod_param[mod_id][srng_id];\n"
                "\tif (!mod_param) {\n"
                "\t\tdirect_buf_rx_err(\"dir buf rx module param is null\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tdbr_ring_cfg = mod_param->dbr_ring_cfg;\n"
                "\tdbr_buf_pool = mod_param->dbr_buf_pool;\n"
                "\n"
                "\tfor (idx = 0; idx < dbr_ring_cfg->num_ptr - 1; idx++) {\n",
                "\tif (mod_id >= dbr_pdev_obj->num_modules || srng_id >= DBR_SRNG_NUM) {\n"
                "\t\tdirect_buf_rx_err(\"invalid mod_id %u or srng_id %u\",\n"
                "\t\t\t\t  mod_id, srng_id);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tmod_param = &dbr_pdev_obj->dbr_mod_param[mod_id][srng_id];\n"
                "\tdbr_ring_cfg = mod_param->dbr_ring_cfg;\n"
                "\tdbr_buf_pool = mod_param->dbr_buf_pool;\n"
                "\tif (!dbr_ring_cfg || !dbr_buf_pool || !dbr_ring_cfg->num_ptr)\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\n"
                "\tfor (idx = 0; idx < dbr_ring_cfg->num_ptr - 1; idx++) {\n",
            ),
            (
                "\tmod_param = &dbr_pdev_obj->dbr_mod_param[mod_id][srng_id];\n"
                "\tif (!mod_param) {\n"
                "\t\tdirect_buf_rx_err(\"dir buf rx module param is null\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tvaddr = target_if_dbr_vaddr_lookup(mod_param, paddr, cookie);\n",
                "\tif (mod_id >= dbr_pdev_obj->num_modules || srng_id >= DBR_SRNG_NUM) {\n"
                "\t\tdirect_buf_rx_err(\"invalid mod_id %u or srng_id %u\",\n"
                "\t\t\t\t  mod_id, srng_id);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tmod_param = &dbr_pdev_obj->dbr_mod_param[mod_id][srng_id];\n"
                "\n"
                "\tvaddr = target_if_dbr_vaddr_lookup(mod_param, paddr, cookie);\n",
            ),
            (
                "\tint ret = 0;\n"
                "\tuint8_t i = 0;\n"
                "\tQDF_STATUS status;\n"
                "\tuint32_t cookie = 0;\n"
                "\tstruct direct_buf_rx_rsp dbr_rsp = {0};\n",
                "\tint ret = 0;\n"
                "\tuint32_t i = 0;\n"
                "\tQDF_STATUS status;\n"
                "\tuint32_t cookie = 0;\n"
                "\tstruct direct_buf_rx_rsp dbr_rsp = {0};\n",
            ),
            (
                "\tif (!pdev || (srng_id >= DBR_SRNG_NUM)) {\n"
                "\t\tdirect_buf_rx_err(\"invalid pdev or srng, pdev %pK, srng %d\",\n"
                "\t\t\t\t  pdev, srng_id);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n",
                "\tif (!pdev || (srng_id >= DBR_SRNG_NUM)) {\n"
                "\t\tdirect_buf_rx_err(\"invalid pdev or srng, pdev %pK, srng %d\",\n"
                "\t\t\t\t  pdev, srng_id);\n"
                "\t\tif (pdev)\n"
                "\t\t\twlan_objmgr_pdev_release_ref(pdev, dbr_mod_id);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (dbr_rsp.num_meta_data_entry > dbr_rsp.num_buf_release_entry) {\n"
                "\t\tdirect_buf_rx_err(\"More than expected number of metadata\");\n"
                "\t\twlan_objmgr_pdev_release_ref(pdev, dbr_mod_id);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
                "\tif (dbr_rsp.num_meta_data_entry > dbr_rsp.num_buf_release_entry) {\n"
                "\t\tdirect_buf_rx_err(\"More than expected number of metadata\");\n"
                "\t\tqdf_mem_free(dbr_rsp.dbr_entries);\n"
                "\t\twlan_objmgr_pdev_release_ref(pdev, dbr_mod_id);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W4-14] target_if/init_deinit/src/service_ready_util.c:
    # - Check mac_phy_count < PSOC_MAX_MAC_PHY_CAP before indexing and index mac_phy_caps_ext2[mac_phy_count].
    # - Change bool valid = false -> QDF_STATUS valid = QDF_STATUS_E_FAILURE and fix vhtcap_80p80_160mhz check.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/init_deinit/src/service_ready_util.c",
        "/* COS17_R3_SERVICE_READY_UTIL_FIX */",
        "service_ready_util.c fix mac_phy_count OOB/index and 160/80p80 validation QDF_STATUS bug",
        [
            (
                "\t\tphy_id = info->mac_phy_cap[mac_phy_count].phy_id;\n"
                "\t\twhile (phy_bit_map) {\n"
                "\t\t\tif (mac_phy_count >= info->total_mac_phy_cnt) {\n"
                "\t\t\t\ttarget_if_err(\"total MAC PHY count exceeds max limit %d, mac_phy_count = %d\",\n"
                "\t\t\t\t\t      info->total_mac_phy_cnt,\n"
                "\t\t\t\t\t      mac_phy_count);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tmac_phy_cap = &info->mac_phy_cap[mac_phy_count];\n"
                "\t\t\tstatus = wmi_extract_mac_phy_cap_service_ready_ext2(\n"
                "\t\t\t\t\twmi_handle, event, hw_mode_id, phy_id,\n"
                "\t\t\t\t\tmac_phy_cap->phy_idx,\n"
                "\t\t\t\t\t&mac_phy_caps_ext2[mac_phy_count]);\n"
                "\n"
                "\t\t\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\t\t\ttarget_if_err(\"failed to parse mac phy capability ext2\");\n"
                "\t\t\t\treturn qdf_status_to_os_return(status);\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tmac_phy_cap->reg_cap_ext.wireless_modes |=\n"
                "\t\t\t\tmac_phy_caps_ext2[phy_id].wireless_modes_ext;\n",
                "\t\tif (!phy_bit_map) /* COS17_R3_SERVICE_READY_UTIL_FIX */\n"
                "\t\t\tcontinue;\n"
                "\t\tif (mac_phy_count >= info->total_mac_phy_cnt ||\n"
                "\t\t    mac_phy_count >= PSOC_MAX_MAC_PHY_CAP) {\n"
                "\t\t\ttarget_if_err(\"total MAC PHY count exceeds max limit %d, mac_phy_count = %d\",\n"
                "\t\t\t\t      info->total_mac_phy_cnt, mac_phy_count);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tphy_id = info->mac_phy_cap[mac_phy_count].phy_id;\n"
                "\t\twhile (phy_bit_map) {\n"
                "\t\t\tif (mac_phy_count >= info->total_mac_phy_cnt ||\n"
                "\t\t\t    mac_phy_count >= PSOC_MAX_MAC_PHY_CAP) {\n"
                "\t\t\t\ttarget_if_err(\"total MAC PHY count exceeds max limit %d, mac_phy_count = %d\",\n"
                "\t\t\t\t\t      info->total_mac_phy_cnt,\n"
                "\t\t\t\t\t      mac_phy_count);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tmac_phy_cap = &info->mac_phy_cap[mac_phy_count];\n"
                "\t\t\tstatus = wmi_extract_mac_phy_cap_service_ready_ext2(\n"
                "\t\t\t\t\twmi_handle, event, hw_mode_id, phy_id,\n"
                "\t\t\t\t\tmac_phy_cap->phy_idx,\n"
                "\t\t\t\t\t&mac_phy_caps_ext2[mac_phy_count]);\n"
                "\n"
                "\t\t\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\t\t\ttarget_if_err(\"failed to parse mac phy capability ext2\");\n"
                "\t\t\t\treturn qdf_status_to_os_return(status);\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tmac_phy_cap->reg_cap_ext.wireless_modes |=\n"
                "\t\t\t\tmac_phy_caps_ext2[mac_phy_count].wireless_modes_ext;\n",
            ),
            (
                "\tbool vhtcap_160mhz_sgi = false;\n"
                "\tbool valid = false;\n",
                "\tbool vhtcap_160mhz_sgi = false;\n"
                "\tQDF_STATUS valid = QDF_STATUS_E_FAILURE;\n",
            ),
            (
                "\t} else if (wireless_mode_160mhz && wireless_mode_80p80mhz &&\n"
                "\t\t   !vhtcap_160mhz && vhtcap_160mhz_sgi) {\n"
                "\t\tvalid = QDF_STATUS_SUCCESS;\n"
                "\t}\n",
                "\t} else if (wireless_mode_160mhz && wireless_mode_80p80mhz &&\n"
                "\t\t   !vhtcap_160mhz && vhtcap_80p80_160mhz) {\n"
                "\t\tvalid = QDF_STATUS_SUCCESS;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W4-15] target_if/init_deinit/src/init_cmd_api.c:
    # - Zero-init mem_reqs and check extraction status before allocating host mem.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/init_deinit/src/init_cmd_api.c",
        "/* COS17_R3_INIT_CMD_API_FIX */",
        "init_cmd_api.c zero-init mem_reqs and check wmi_extract_host_mem_req status",
        [
            (
                "\thost_mem_req mem_reqs;\n",
                "\thost_mem_req mem_reqs = { 0 }; /* COS17_R3_INIT_CMD_API_FIX */\n",
            ),
            (
                "\t\t\tstatus = wmi_extract_host_mem_req_from_service_ready(\n"
                "\t\t\t\t\twmi_handle, event, &mem_reqs,\n"
                "\t\t\t\t\tinfo->wlan_res_cfg.num_active_peers,\n"
                "\t\t\t\t\tinfo->wlan_res_cfg.num_peers, i, idx);\n"
                "\t\t\tif (mem_reqs.tgt_num_units) {\n",
                "\t\t\tqdf_mem_zero(&mem_reqs, sizeof(mem_reqs));\n"
                "\t\t\tstatus = wmi_extract_host_mem_req_from_service_ready(\n"
                "\t\t\t\t\twmi_handle, event, &mem_reqs,\n"
                "\t\t\t\t\tinfo->wlan_res_cfg.num_active_peers,\n"
                "\t\t\t\t\tinfo->wlan_res_cfg.num_peers, i, idx);\n"
                "\t\t\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\t\t\treturn status;\n"
                "\t\t\tif (mem_reqs.tgt_num_units) {\n",
            ),
        ],
    )

    # [R3-W4-16] target_if/init_deinit/src/init_event_handler.c:
    # - Set err_code = -ENOMEM when chainmask table alloc fails.
    # - Assign info->version.abi_ver instead of overwriting wlan_ver.
    # - Guard num_radios == 0 against division by zero.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/init_deinit/src/init_event_handler.c",
        "/* COS17_R3_INIT_EVENT_HANDLER_FIX */",
        "init_event_handler.c set err_code on chainmask fail, fix abi_ver assignment, and guard num_radios == 0",
        [
            (
                "\t} else if (status != QDF_STATUS_E_NOSUPPORT) {\n"
                "\t\ttarget_if_err(\"Failed to init chainmask table\");\n"
                "\t\tgoto exit;\n"
                "\t}\n",
                "\t} else if (status != QDF_STATUS_E_NOSUPPORT) { /* COS17_R3_INIT_EVENT_HANDLER_FIX */\n"
                "\t\ttarget_if_err(\"Failed to init chainmask table\");\n"
                "\t\terr_code = -ENOMEM;\n"
                "\t\tgoto exit;\n"
                "\t}\n",
            ),
            (
                "\t\tinfo->version.wlan_ver = fw_ver.sw_version;\n"
                "\t\tinfo->version.wlan_ver = fw_ver.abi_version;\n",
                "\t\tinfo->version.wlan_ver = fw_ver.sw_version;\n"
                "\t\tinfo->version.abi_ver = fw_ver.abi_version;\n",
            ),
            (
                "\t\tinfo->wlan_res_cfg.num_peers = ready_ev.num_total_peer;\n"
                "\t\tnum_peers = info->wlan_res_cfg.num_peers / num_radios;\n",
                "\t\tif (!num_radios) {\n"
                "\t\t\ttarget_if_err(\"num_radios is 0\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tinfo->wlan_res_cfg.num_peers = ready_ev.num_total_peer;\n"
                "\t\tnum_peers = info->wlan_res_cfg.num_peers / num_radios;\n",
            ),
        ],
    )

    # [R3-W4-17] target_if/mlme/vdev_mgr/src/target_if_vdev_mgr_{tx,rx}_ops.c:
    # - Use wlan_vdev_get_id(tvdev) and release tvdev ref + continue when !vdev_rsp.
    # - Unregister wmi_pdev_csa_switch_count_status_event_id in target_if_vdev_mgr_wmi_event_unregister.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/mlme/vdev_mgr/src/target_if_vdev_mgr_tx_ops.c",
        "/* COS17_R3_VDEV_MGR_TX_OPS_FIX */",
        "target_if_vdev_mgr_tx_ops.c use wlan_vdev_get_id(tvdev) and avoid leaking vdev refs on !vdev_rsp",
        [
            (
                "\tfor (vdev_idx = 0; vdev_idx <= last_vdev_idx; vdev_idx++) {\n"
                "\t\ttvdev = vdev_list[vdev_idx];\n"
                "\t\tvdev_rsp = rx_ops->psoc_get_vdev_response_timer_info(psoc,\n"
                "\t\t\t\t\t\t\t\t     vdev_idx);\n"
                "\t\tif (!vdev_rsp) {\n"
                "\t\t\tmlme_err(\"VDEV_%d: PSOC_%d No vdev rsp timer\",\n"
                "\t\t\t\t vdev_idx, wlan_psoc_get_id(psoc));\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
                "\tfor (vdev_idx = 0; vdev_idx <= last_vdev_idx; vdev_idx++) { /* COS17_R3_VDEV_MGR_TX_OPS_FIX */\n"
                "\t\ttvdev = vdev_list[vdev_idx];\n"
                "\t\tvdev_rsp = rx_ops->psoc_get_vdev_response_timer_info(\n"
                "\t\t\t\t\tpsoc, wlan_vdev_get_id(tvdev));\n"
                "\t\tif (!vdev_rsp) {\n"
                "\t\t\tmlme_err(\"VDEV_%d: PSOC_%d No vdev rsp timer\",\n"
                "\t\t\t\t wlan_vdev_get_id(tvdev),\n"
                "\t\t\t\t wlan_psoc_get_id(psoc));\n"
                "\t\t\twlan_objmgr_vdev_release_ref(tvdev,\n"
                "\t\t\t\t\t\t     WLAN_VDEV_TARGET_IF_ID);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/mlme/vdev_mgr/src/target_if_vdev_mgr_rx_ops.c",
        "/* COS17_R3_VDEV_MGR_RX_OPS_UNREG_FIX */",
        "target_if_vdev_mgr_rx_ops.c unregister CSA switch count status event handler",
        [
            (
                "\twmi_unified_unregister_event_handler(wmi_handle,\n"
                "\t\t\t\t\t     wmi_vdev_stopped_event_id);\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
                "\tif (wmi_service_enabled(wmi_handle, wmi_service_beacon_offload)) /* COS17_R3_VDEV_MGR_RX_OPS_UNREG_FIX */\n"
                "\t\twmi_unified_unregister_event_handler(\n"
                "\t\t\twmi_handle,\n"
                "\t\t\twmi_pdev_csa_switch_count_status_event_id);\n"
                "\n"
                "\twmi_unified_unregister_event_handler(wmi_handle,\n"
                "\t\t\t\t\t     wmi_vdev_stopped_event_id);\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
            ),
        ],
    )

    # [R3-W4-18] target_if/scan/src/target_if_scan.c:
    # - Free event_info on !scan_rx_ops across all 3 event handlers.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/scan/src/target_if_scan.c",
        "/* COS17_R3_TGT_SCAN_LEAK_FIX */",
        "target_if_scan.c free event_info when scan_rx_ops is NULL",
        [
            (
                "\tif (wmi_extract_vdev_scan_ev_param(wmi_handle, data,\n"
                "\t   &(event_info->event))) {\n"
                "\t\ttarget_if_err(\"Failed to extract wmi scan event\");\n"
                "\t\tqdf_mem_free(event_info);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tscan_rx_ops = target_if_scan_get_rx_ops(psoc);\n"
                "\tif (!scan_rx_ops) {\n"
                "\t\ttarget_if_err(\"scan_rx_ops is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (wmi_extract_vdev_scan_ev_param(wmi_handle, data,\n"
                "\t   &(event_info->event))) {\n"
                "\t\ttarget_if_err(\"Failed to extract wmi scan event\");\n"
                "\t\tqdf_mem_free(event_info);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tscan_rx_ops = target_if_scan_get_rx_ops(psoc);\n"
                "\tif (!scan_rx_ops) { /* COS17_R3_TGT_SCAN_LEAK_FIX */\n"
                "\t\ttarget_if_err(\"scan_rx_ops is NULL\");\n"
                "\t\tqdf_mem_free(event_info);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\ttarget_if_debug(\"PNO complete event received for vdev %d\",\n"
                "\t\t\tevent_info->event.vdev_id);\n"
                "\n"
                "\tscan_rx_ops = target_if_scan_get_rx_ops(psoc);\n"
                "\tif (!scan_rx_ops) {\n"
                "\t\ttarget_if_err(\"scan_rx_ops is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\ttarget_if_debug(\"PNO complete event received for vdev %d\",\n"
                "\t\t\tevent_info->event.vdev_id);\n"
                "\n"
                "\tscan_rx_ops = target_if_scan_get_rx_ops(psoc);\n"
                "\tif (!scan_rx_ops) {\n"
                "\t\ttarget_if_err(\"scan_rx_ops is NULL\");\n"
                "\t\tqdf_mem_free(event_info);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\ttarget_if_debug(\"PNO match event received for vdev %d\",\n"
                "\t\t\tevent_info->event.vdev_id);\n"
                "\n"
                "\tscan_rx_ops = target_if_scan_get_rx_ops(psoc);\n"
                "\tif (!scan_rx_ops) {\n"
                "\t\ttarget_if_err(\"scan_rx_ops is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\ttarget_if_debug(\"PNO match event received for vdev %d\",\n"
                "\t\t\tevent_info->event.vdev_id);\n"
                "\n"
                "\tscan_rx_ops = target_if_scan_get_rx_ops(psoc);\n"
                "\tif (!scan_rx_ops) {\n"
                "\t\ttarget_if_err(\"scan_rx_ops is NULL\");\n"
                "\t\tqdf_mem_free(event_info);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W4-19] target_if/wifi_pos/src/target_if_wifi_pos.c:
    # - Check wmi_extract_oem_response_param() return value before consuming oem_resp_param.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/wifi_pos/src/target_if_wifi_pos.c",
        "/* COS17_R3_TGT_WIFI_POS_FIX */",
        "target_if_wifi_pos.c check wmi_extract_oem_response_param status",
        [
            (
                "\tret = wmi_extract_oem_response_param(wmi_handle,\n"
                "\t\t\t\t\t     data_buf,\n"
                "\t\t\t\t\t     &oem_resp_param);\n"
                "\n"
                "\toem_rsp.rsp_len_1 = oem_resp_param.num_data1;\n",
                "\tret = wmi_extract_oem_response_param(wmi_handle, /* COS17_R3_TGT_WIFI_POS_FIX */\n"
                "\t\t\t\t\t     data_buf,\n"
                "\t\t\t\t\t     &oem_resp_param);\n"
                "\tif (QDF_IS_STATUS_ERROR(ret)) {\n"
                "\t\twlan_objmgr_psoc_release_ref(psoc, WLAN_WIFI_POS_TGT_IF_ID);\n"
                "\t\ttarget_if_err(\"Failed to extract oem response param\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\toem_rsp.rsp_len_1 = oem_resp_param.num_data1;\n",
            ),
        ],
    )

    # [R3-W4-20] target_if/spectral/target_if_spectral.c:
    # - [P0] Use qdf_spin_lock_bh/unlock_bh for spectral->spectral_lock in start/stop (deadlock vs softirq).
    # - Convert QDF_STATUS returns in target_if_send_vdev_spectral_{configure,enable}_cmd to Linux errnos.
    # - Return false (not QDF_STATUS_E_FAILURE) in bool helpers target_if_is_spectral_{active,enabled}.
    # - Bounds-check table_id < PSOC_MAX_CHAINMASK_TABLES and !table->cap_list.
    # - Zero-init ch_params in target_if_spectral_is_valid_80p80_freq and unwind locks/mem on init fail.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/spectral/target_if_spectral.c",
        "/* COS17_R3_TGT_SPECTRAL_FIX */",
        "target_if_spectral.c fix spectral_lock BH deadlock, return codes, table_id bounds, and init unwind",
        [
            (
                "\tvdev = target_if_spectral_get_vdev(spectral, smode);\n"
                "\tif (!vdev)\n"
                "\t\treturn QDF_STATUS_E_NOENT;\n"
                "\n"
                "\tqdf_mem_zero(&sparam, sizeof(sparam));\n",
                "\tvdev = target_if_spectral_get_vdev(spectral, smode);\n"
                "\tif (!vdev) /* COS17_R3_TGT_SPECTRAL_FIX */\n"
                "\t\treturn qdf_status_to_os_return(QDF_STATUS_E_NOENT);\n"
                "\n"
                "\tqdf_mem_zero(&sparam, sizeof(sparam));\n",
            ),
            (
                "\treturn psoc_spectral->wmi_ops.wmi_spectral_configure_cmd_send(\n"
                "\t\t\t\tGET_WMI_HDL_FROM_PDEV(pdev), &sparam);\n",
                "\treturn qdf_status_to_os_return(\n"
                "\t\tpsoc_spectral->wmi_ops.wmi_spectral_configure_cmd_send(\n"
                "\t\t\tGET_WMI_HDL_FROM_PDEV(pdev), &sparam));\n",
            ),
            (
                "\tvdev = target_if_spectral_get_vdev(spectral, smode);\n"
                "\tif (!vdev)\n"
                "\t\treturn QDF_STATUS_E_NOENT;\n"
                "\n"
                "\tqdf_mem_zero(&param, sizeof(param));\n",
                "\tvdev = target_if_spectral_get_vdev(spectral, smode);\n"
                "\tif (!vdev)\n"
                "\t\treturn qdf_status_to_os_return(QDF_STATUS_E_NOENT);\n"
                "\n"
                "\tqdf_mem_zero(&param, sizeof(param));\n",
            ),
            (
                "\treturn psoc_spectral->wmi_ops.wmi_spectral_enable_cmd_send(\n"
                "\t\t\t\tGET_WMI_HDL_FROM_PDEV(pdev), &param);\n",
                "\treturn qdf_status_to_os_return(\n"
                "\t\tpsoc_spectral->wmi_ops.wmi_spectral_enable_cmd_send(\n"
                "\t\t\tGET_WMI_HDL_FROM_PDEV(pdev), &param));\n",
            ),
            (
                "\t\ttable_id = mac_phy_cap->chainmask_table_id;\n"
                "\t\ttable =  &ext_svc_param->chainmask_table[table_id];\n"
                "\t\tif (!table) {\n"
                "\t\t\tspectral_err(\"chainmask table not found\");\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n"
                "\n"
                "\t\tfor (j = 0; j < table->num_valid_chainmasks; j++) {\n"
                "\t\t\tpcap->agile_spectral_cap |=\n"
                "\t\t\t\ttable->cap_list[j].supports_aSpectral;\n"
                "\t\t\tpcap->agile_spectral_cap_160 |=\n"
                "\t\t\t\ttable->cap_list[j].supports_aSpectral_160;\n"
                "\t\t}\n",
                "\t\tif (ext_svc_param->num_chainmask_tables) {\n"
                "\t\t\ttable_id = mac_phy_cap->chainmask_table_id;\n"
                "\t\t\tif (table_id >= PSOC_MAX_CHAINMASK_TABLES) {\n"
                "\t\t\t\tspectral_err(\"invalid chainmask table_id %u\",\n"
                "\t\t\t\t\t     table_id);\n"
                "\t\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t\t}\n"
                "\t\t\ttable = &ext_svc_param->chainmask_table[table_id];\n"
                "\t\t\tif (table->num_valid_chainmasks && !table->cap_list) {\n"
                "\t\t\t\tspectral_err(\"chainmask table cap_list is null\");\n"
                "\t\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tfor (j = 0; j < table->num_valid_chainmasks; j++) {\n"
                "\t\t\t\tpcap->agile_spectral_cap |=\n"
                "\t\t\t\t\ttable->cap_list[j].supports_aSpectral;\n"
                "\t\t\t\tpcap->agile_spectral_cap_160 |=\n"
                "\t\t\t\t\ttable->cap_list[j].supports_aSpectral_160;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "\tif (target_if_init_spectral_capability(spectral, target_type) !=\n"
                "\t\t\t\t\tQDF_STATUS_SUCCESS) {\n"
                "\t\tqdf_mem_free(spectral);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\tif (target_if_spectral_attach_simulation(spectral) < 0)\n"
                "\t\treturn NULL;\n",
                "\tif (target_if_init_spectral_capability(spectral, target_type) !=\n"
                "\t\t\t\t\tQDF_STATUS_SUCCESS) {\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\tif (target_if_spectral_attach_simulation(spectral) < 0)\n"
                "\t\tgoto fail;\n",
            ),
            (
                "\tstruct ch_params ch_params;\n"
                "\tenum channel_state chan_state1;\n",
                "\tstruct ch_params ch_params = { 0 };\n"
                "\tenum channel_state chan_state1;\n",
            ),
            (
                "\ttable_id = mac_phy_cap->chainmask_table_id;\n"
                "\ttable =  &ext_svc_param->chainmask_table[table_id];\n"
                "\tif (!table) {\n"
                "\t\tspectral_err(\"chainmask table not found\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
                "\ttable_id = mac_phy_cap->chainmask_table_id;\n"
                "\tif (table_id >= PSOC_MAX_CHAINMASK_TABLES) {\n"
                "\t\tspectral_err(\"invalid chainmask table_id %u\", table_id);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\ttable = &ext_svc_param->chainmask_table[table_id];\n"
                "\tif (table->num_valid_chainmasks && !table->cap_list) {\n"
                "\t\tspectral_err(\"chainmask table cap_list is null\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
            ),
            (
                "\tqdf_spin_lock(&spectral->spectral_lock);\n"
                "\tif (smode == SPECTRAL_SCAN_MODE_AGILE) {\n",
                "\tqdf_spin_lock_bh(&spectral->spectral_lock);\n"
                "\tif (smode == SPECTRAL_SCAN_MODE_AGILE) {\n",
            ),
            (
                "\t\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\t\tqdf_spin_unlock(&spectral->spectral_lock);\n"
                "\t\t\tspectral_err(\"Failed to populate channel width\");\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n",
                "\t\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\t\tqdf_spin_unlock_bh(&spectral->spectral_lock);\n"
                "\t\t\tspectral_err(\"Failed to populate channel width\");\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\t*err = SPECTRAL_SCAN_ERR_PARAM_NOT_INITIALIZED;\n"
                "\t\t\tqdf_spin_unlock(&spectral->spectral_lock);\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n"
                "\n"
                "\t\tstatus = target_if_is_agile_span_overlap_with_operating_span\n"
                "\t\t\t\t(spectral, ch_width,\n"
                "\t\t\t\t &spectral->params[smode].ss_frequency,\n"
                "\t\t\t\t &is_overlapping);\n"
                "\t\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\t\tqdf_spin_unlock(&spectral->spectral_lock);\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (is_overlapping) {\n"
                "\t\t\t*err = SPECTRAL_SCAN_ERR_PARAM_INVALID_VALUE;\n"
                "\t\t\tqdf_spin_unlock(&spectral->spectral_lock);\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\ttarget_if_spectral_scan_enable_params(spectral,\n"
                "\t\t\t\t\t      &spectral->params[smode], smode,\n"
                "\t\t\t\t\t      err);\n"
                "\tqdf_spin_unlock(&spectral->spectral_lock);\n",
                "\t\t\t*err = SPECTRAL_SCAN_ERR_PARAM_NOT_INITIALIZED;\n"
                "\t\t\tqdf_spin_unlock_bh(&spectral->spectral_lock);\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n"
                "\n"
                "\t\tstatus = target_if_is_agile_span_overlap_with_operating_span\n"
                "\t\t\t\t(spectral, ch_width,\n"
                "\t\t\t\t &spectral->params[smode].ss_frequency,\n"
                "\t\t\t\t &is_overlapping);\n"
                "\t\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\t\tqdf_spin_unlock_bh(&spectral->spectral_lock);\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (is_overlapping) {\n"
                "\t\t\t*err = SPECTRAL_SCAN_ERR_PARAM_INVALID_VALUE;\n"
                "\t\t\tqdf_spin_unlock_bh(&spectral->spectral_lock);\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\ttarget_if_spectral_scan_enable_params(spectral,\n"
                "\t\t\t\t\t      &spectral->params[smode], smode,\n"
                "\t\t\t\t\t      err);\n"
                "\tqdf_spin_unlock_bh(&spectral->spectral_lock);\n",
            ),
            (
                "\tqdf_spin_lock(&spectral->spectral_lock);\n"
                "\tp_sops->stop_spectral_scan(spectral, smode);\n",
                "\tqdf_spin_lock_bh(&spectral->spectral_lock);\n"
                "\tp_sops->stop_spectral_scan(spectral, smode);\n",
            ),
            (
                "\tspectral->send_single_packet = 0;\n"
                "\tspectral->sc_spectral_scan = 0;\n"
                "\n"
                "\tqdf_spin_unlock(&spectral->spectral_lock);\n",
                "\tspectral->send_single_packet = 0;\n"
                "\tspectral->sc_spectral_scan = 0;\n"
                "\n"
                "\tqdf_spin_unlock_bh(&spectral->spectral_lock);\n",
            ),
            (
                "bool\n"
                "target_if_is_spectral_active(struct wlan_objmgr_pdev *pdev,\n"
                "\t\t\t     const enum spectral_scan_mode smode)\n"
                "{\n"
                "\tstruct target_if_spectral *spectral = NULL;\n"
                "\tstruct target_if_spectral_ops *p_sops = NULL;\n"
                "\n"
                "\tspectral = get_target_if_spectral_handle_from_pdev(pdev);\n"
                "\n"
                "\tif (!spectral) {\n"
                "\t\tspectral_err(\"SPECTRAL : Module doesn't exist\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tp_sops = GET_TARGET_IF_SPECTRAL_OPS(spectral);\n"
                "\n"
                "\tif (!p_sops) {\n"
                "\t\tspectral_err(\"p_sops is null\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tif (smode >= SPECTRAL_SCAN_MODE_MAX) {\n"
                "\t\tspectral_err(\"Invalid Spectral mode %u\", smode);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
                "bool\n"
                "target_if_is_spectral_active(struct wlan_objmgr_pdev *pdev,\n"
                "\t\t\t     const enum spectral_scan_mode smode)\n"
                "{\n"
                "\tstruct target_if_spectral *spectral = NULL;\n"
                "\tstruct target_if_spectral_ops *p_sops = NULL;\n"
                "\n"
                "\tspectral = get_target_if_spectral_handle_from_pdev(pdev);\n"
                "\n"
                "\tif (!spectral) {\n"
                "\t\tspectral_err(\"SPECTRAL : Module doesn't exist\");\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tp_sops = GET_TARGET_IF_SPECTRAL_OPS(spectral);\n"
                "\n"
                "\tif (!p_sops) {\n"
                "\t\tspectral_err(\"p_sops is null\");\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tif (smode >= SPECTRAL_SCAN_MODE_MAX) {\n"
                "\t\tspectral_err(\"Invalid Spectral mode %u\", smode);\n"
                "\t\treturn false;\n"
                "\t}\n",
            ),
            (
                "bool\n"
                "target_if_is_spectral_enabled(struct wlan_objmgr_pdev *pdev,\n"
                "\t\t\t      enum spectral_scan_mode smode)\n"
                "{\n"
                "\tstruct target_if_spectral *spectral = NULL;\n"
                "\tstruct target_if_spectral_ops *p_sops = NULL;\n"
                "\n"
                "\tspectral = get_target_if_spectral_handle_from_pdev(pdev);\n"
                "\n"
                "\tif (!spectral) {\n"
                "\t\tspectral_err(\"SPECTRAL : Module doesn't exist\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tp_sops = GET_TARGET_IF_SPECTRAL_OPS(spectral);\n"
                "\n"
                "\tif (!p_sops) {\n"
                "\t\tspectral_err(\"p_sops is null\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tif (smode >= SPECTRAL_SCAN_MODE_MAX) {\n"
                "\t\tspectral_err(\"Invalid Spectral mode %u\", smode);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
                "bool\n"
                "target_if_is_spectral_enabled(struct wlan_objmgr_pdev *pdev,\n"
                "\t\t\t      enum spectral_scan_mode smode)\n"
                "{\n"
                "\tstruct target_if_spectral *spectral = NULL;\n"
                "\tstruct target_if_spectral_ops *p_sops = NULL;\n"
                "\n"
                "\tspectral = get_target_if_spectral_handle_from_pdev(pdev);\n"
                "\n"
                "\tif (!spectral) {\n"
                "\t\tspectral_err(\"SPECTRAL : Module doesn't exist\");\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tp_sops = GET_TARGET_IF_SPECTRAL_OPS(spectral);\n"
                "\n"
                "\tif (!p_sops) {\n"
                "\t\tspectral_err(\"p_sops is null\");\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tif (smode >= SPECTRAL_SCAN_MODE_MAX) {\n"
                "\t\tspectral_err(\"Invalid Spectral mode %u\", smode);\n"
                "\t\treturn false;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W4-21] target_if/spectral/target_if_spectral_phyerr.c:
    # - Fix pointer arithmetic (uint8_t *)ptlv + 4 instead of ptlv + 4 (+16B).
    # - Validate datalen / ptlv->length / ptlv_sec80->length before reading Gen2 headers and subtracting.
    # - Guard fft_hdr_length < fft_report_hdr_len underflow and clamp fft_bin_count <= MAX_NUM_BINS.
    # - Validate payload / payload->vaddr and bound debug hexdump to payload->dbr_len.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/target_if/spectral/target_if_spectral_phyerr.c",
        "/* COS17_R3_TGT_SPECTRAL_PHYERR_FIX */",
        "target_if_spectral_phyerr.c fix ptlv+4 ptr arithmetic, TLV/bin_count bounds, and dbr_len hexdump",
        [
            (
                "\tqdf_mem_copy(&adc_summary, (uint8_t *)(ptlv + 4), sizeof(int));\n",
                "\tqdf_mem_copy(&adc_summary, (uint8_t *)ptlv + 4, sizeof(int)); /* COS17_R3_TGT_SPECTRAL_PHYERR_FIX */\n",
            ),
            (
                "\t\tspectral_debug_level = DEBUG_SPECTRAL;\n"
                "\t}\n"
                "\n"
                "\tif (ptlv->signature != SPECTRAL_PHYERR_SIGNATURE_GEN2) {\n",
                "\t\tspectral_debug_level = DEBUG_SPECTRAL;\n"
                "\t}\n"
                "\n"
                "\tif (datalen < sizeof(struct spectral_phyerr_tlv_gen2))\n"
                "\t\treturn -EPERM;\n"
                "\n"
                "\tif (ptlv->signature != SPECTRAL_PHYERR_SIGNATURE_GEN2) {\n",
            ),
            (
                "\tif (ptlv->tag == TLV_TAG_SEARCH_FFT_REPORT_GEN2) {\n"
                "\t\tif (spectral->is_160_format) {\n",
                "\tif (ptlv->tag == TLV_TAG_SEARCH_FFT_REPORT_GEN2) {\n"
                "\t\tif (ptlv->length < sizeof(struct spectral_phyerr_hdr_gen2) + segid_skiplen ||\n"
                "\t\t    sizeof(struct spectral_phyerr_tlv_gen2) + ptlv->length > datalen)\n"
                "\t\t\treturn -EPERM;\n"
                "\t\tif (spectral->is_160_format) {\n",
            ),
            (
                "\t\t\tparams.datalen_sec80 = ptlv_sec80->length;\n"
                "\t\t\tparams.pwr_count_sec80 =\n"
                "\t\t\t    ptlv_sec80->length -\n"
                "\t\t\t    sizeof(struct spectral_phyerr_hdr_gen2) -\n"
                "\t\t\t    segid_skiplen;\n",
                "\t\t\tif (ptlv_sec80->length < sizeof(struct spectral_phyerr_hdr_gen2) + segid_skiplen)\n"
                "\t\t\t\treturn -EPERM;\n"
                "\t\t\tparams.datalen_sec80 = ptlv_sec80->length;\n"
                "\t\t\tparams.pwr_count_sec80 =\n"
                "\t\t\t    ptlv_sec80->length -\n"
                "\t\t\t    sizeof(struct spectral_phyerr_hdr_gen2) -\n"
                "\t\t\t    segid_skiplen;\n",
            ),
            (
                "\tfft_bin_len = fft_hdr_length - spectral->rparams.fft_report_hdr_len;\n"
                "\tfft_bin_count = target_if_spectral_get_bin_count_after_len_adj(\n",
                "\tif (fft_hdr_length < spectral->rparams.fft_report_hdr_len)\n"
                "\t\treturn;\n"
                "\tfft_bin_len = fft_hdr_length - spectral->rparams.fft_report_hdr_len;\n"
                "\tfft_bin_count = target_if_spectral_get_bin_count_after_len_adj(\n",
            ),
            (
                "\tif (fft_bin_count > 0) {\n"
                "\t\tint idx;\n"
                "\n"
                "\t\tspectral_debug(\"FFT bins:\");\n",
                "\tif (fft_bin_count > MAX_NUM_BINS)\n"
                "\t\tfft_bin_count = MAX_NUM_BINS;\n"
                "\tif (fft_bin_count > 0) {\n"
                "\t\tint idx;\n"
                "\n"
                "\t\tspectral_debug(\"FFT bins:\");\n",
            ),
            (
                "\tif (fft_hdr_length < 16) {\n"
                "\t\t\tspectral_err(\"Wrong TLV length %u, detector id = %d\",\n"
                "\t\t\t\t     fft_hdr_length, detector_id);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
                "\tif (fft_hdr_length < 16 ||\n"
                "\t\t    fft_hdr_length < spectral->rparams.fft_report_hdr_len) {\n"
                "\t\t\tspectral_err(\"Wrong TLV length %u, detector id = %d\",\n"
                "\t\t\t\t     fft_hdr_length, detector_id);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
            ),
            (
                "\treport.data = payload->vaddr;\n",
                "\tif (!payload || !payload->vaddr || !payload->dbr_len)\n"
                "\t\treturn -EINVAL;\n"
                "\treport.data = payload->vaddr;\n",
            ),
            (
                "\t\ttarget_if_spectral_hexdump((unsigned char *)payload->vaddr,\n"
                "\t\t\t\t\t   1024);\n",
                "\t\ttarget_if_spectral_hexdump((unsigned char *)payload->vaddr,\n"
                "\t\t\t\t\t   qdf_min(payload->dbr_len, (size_t)1024));\n",
            ),
        ],
    )

    # =========================================================================
    # umac/
    # =========================================================================

    # [R3-W4-22] umac/wifi_pos/src/wifi_pos_main.c & wifi_pos_api.c:
    # - [P0] Widen uint8_t idx -> uint32_t idx; bounds-check req->buf & offset + sizeof(uint32_t) <= req->buf_len.
    # - [P0] Check tx_ops && tx_ops->data_req_tx before calling.
    # - [P0] Validate req->buf && req->buf_len >= sizeof(*caps) in wifi_pos_process_set_cap_req.
    # - [P0] Validate channels != NULL and loop i < num_ch instead of NUM_CHANNELS in ch_info_req.
    # - [P1] Guard req->buf != NULL in app_reg_req and bound vdev_idx < WLAN_UMAC_PSOC_MAX_VDEVS.
    # - [P2] Fix wifi_pos_set_current_dwell_time_min writing current_dwell_time_min instead of max.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/wifi_pos/src/wifi_pos_main.c",
        "/* COS17_R3_UMAC_WIFI_POS_FIX */",
        "wifi_pos_main.c fix OOB offset/channel reads, NULL req->buf/tx_ops deref, and vdev_idx bounds",
        [
            (
                "static QDF_STATUS wifi_pos_process_data_req(struct wlan_objmgr_psoc *psoc,\n"
                "\t\t\t\t\tstruct wifi_pos_req_msg *req)\n"
                "{\n"
                "\tuint8_t idx;\n",
                "static QDF_STATUS wifi_pos_process_data_req(struct wlan_objmgr_psoc *psoc,\n"
                "\t\t\t\t\tstruct wifi_pos_req_msg *req)\n"
                "{\n"
                "\tuint32_t idx; /* COS17_R3_UMAC_WIFI_POS_FIX */\n",
            ),
            (
                "\t/* look for fields */\n"
                "\tif (req->field_info_buf)\n"
                "\t\tfor (idx = 0; idx < req->field_info_buf->count; idx++) {\n"
                "\t\t\toffset = req->field_info_buf->fields[idx].offset;\n"
                "\t\t\t/*\n"
                "\t\t\t * replace following reads with read_api based on\n"
                "\t\t\t * length\n"
                "\t\t\t */\n"
                "\t\t\tif (req->field_info_buf->fields[idx].id ==\n"
                "\t\t\t\t\tMETA_DATA_SUB_TYPE) {\n"
                "\t\t\t\tsub_type = *((uint32_t *)&req->buf[offset]);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (req->field_info_buf->fields[idx].id ==\n"
                "\t\t\t\t\tMETA_DATA_CHANNEL_MHZ) {\n"
                "\t\t\t\tchannel_mhz = *((uint32_t *)&req->buf[offset]);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (req->field_info_buf->fields[idx].id ==\n"
                "\t\t\t\t\tMETA_DATA_PDEV) {\n"
                "\t\t\t\ttgt_pdev_id = *((uint32_t *)&req->buf[offset]);\n",
                "\t/* look for fields */\n"
                "\tif (req->field_info_buf)\n"
                "\t\tfor (idx = 0; idx < req->field_info_buf->count; idx++) {\n"
                "\t\t\toffset = req->field_info_buf->fields[idx].offset;\n"
                "\t\t\tif (!req->buf || offset > req->buf_len ||\n"
                "\t\t\t    req->buf_len - offset < sizeof(uint32_t)) {\n"
                "\t\t\t\twifi_pos_err(\"invalid field offset %u buf_len %u\",\n"
                "\t\t\t\t\t     offset, req->buf_len);\n"
                "\t\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t\t}\n"
                "\t\t\t/*\n"
                "\t\t\t * replace following reads with read_api based on\n"
                "\t\t\t * length\n"
                "\t\t\t */\n"
                "\t\t\tif (req->field_info_buf->fields[idx].id ==\n"
                "\t\t\t\t\tMETA_DATA_SUB_TYPE) {\n"
                "\t\t\t\tsub_type = *((uint32_t *)&req->buf[offset]);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (req->field_info_buf->fields[idx].id ==\n"
                "\t\t\t\t\tMETA_DATA_CHANNEL_MHZ) {\n"
                "\t\t\t\tchannel_mhz = *((uint32_t *)&req->buf[offset]);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (req->field_info_buf->fields[idx].id ==\n"
                "\t\t\t\t\tMETA_DATA_PDEV) {\n"
                "\t\t\t\ttgt_pdev_id = *((uint32_t *)&req->buf[offset]);\n",
            ),
            (
                "\t\tdata_req.data_len = req->buf_len;\n"
                "\t\tdata_req.data = req->buf;\n"
                "\t\ttx_ops->data_req_tx(pdev, &data_req);\n"
                "\t\twlan_objmgr_pdev_release_ref(pdev,\n"
                "\t\t\t\t\t     WLAN_WIFI_POS_CORE_ID);\n",
                "\t\tdata_req.data_len = req->buf_len;\n"
                "\t\tdata_req.data = req->buf;\n"
                "\t\tif (tx_ops->data_req_tx)\n"
                "\t\t\ttx_ops->data_req_tx(pdev, &data_req);\n"
                "\t\twlan_objmgr_pdev_release_ref(pdev,\n"
                "\t\t\t\t\t     WLAN_WIFI_POS_CORE_ID);\n",
            ),
            (
                "\tif (!wifi_pos_obj) {\n"
                "\t\twifi_pos_err(\"wifi_pos priv obj is null\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\n"
                "\twifi_pos_debug(\"Received set cap req pid(%d), len(%d)\",\n"
                "\t\t\treq->pid, req->buf_len);\n"
                "\n"
                "\twifi_pos_obj->ftm_rr = caps->ftm_rr;\n",
                "\tif (!wifi_pos_obj) {\n"
                "\t\twifi_pos_err(\"wifi_pos priv obj is null\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tif (!caps || req->buf_len < sizeof(*caps)) {\n"
                "\t\twifi_pos_err(\"invalid set cap req buf_len %u\", req->buf_len);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\n"
                "\twifi_pos_debug(\"Received set cap req pid(%d), len(%d)\",\n"
                "\t\t\treq->pid, req->buf_len);\n"
                "\n"
                "\twifi_pos_obj->ftm_rr = caps->ftm_rr;\n",
            ),
            (
                "\t} else {\n"
                "\t\tfor (i = 0; i < NUM_CHANNELS; i++)\n"
                "\t\t\tchan_freqs[i] =\n"
                "\t\t\t    wlan_reg_chan_band_to_freq(pdev, channels[i],\n"
                "\t\t\t\t\t\t       BIT(REG_BAND_5G) |\n"
                "\t\t\t\t\t\t       BIT(REG_BAND_2G));\n",
                "\t} else {\n"
                "\t\tif (!channels && num_ch) {\n"
                "\t\t\tret_val = QDF_STATUS_E_INVAL;\n"
                "\t\t\tgoto cleanup;\n"
                "\t\t}\n"
                "\t\tfor (i = 0; i < num_ch; i++)\n"
                "\t\t\tchan_freqs[i] =\n"
                "\t\t\t    wlan_reg_chan_band_to_freq(pdev, channels[i],\n"
                "\t\t\t\t\t\t       BIT(REG_BAND_5G) |\n"
                "\t\t\t\t\t\t       BIT(REG_BAND_2G));\n",
            ),
            (
                "static void wifi_pos_vdev_iterator(struct wlan_objmgr_psoc *psoc,\n"
                "\t\t\t\t   void *vdev, void *arg)\n"
                "{\n"
                "\tstruct app_reg_rsp_vdev_info *vdev_info = arg;\n"
                "\n"
                "\tvdev_info[vdev_idx].dev_mode = wlan_vdev_mlme_get_opmode(vdev);\n"
                "\tvdev_info[vdev_idx].vdev_id = wlan_vdev_get_id(vdev);\n"
                "\tvdev_idx++;\n"
                "}\n",
                "static void wifi_pos_vdev_iterator(struct wlan_objmgr_psoc *psoc,\n"
                "\t\t\t\t   void *vdev, void *arg)\n"
                "{\n"
                "\tstruct app_reg_rsp_vdev_info *vdev_info = arg;\n"
                "\n"
                "\tif (vdev_idx >= WLAN_UMAC_PSOC_MAX_VDEVS)\n"
                "\t\treturn;\n"
                "\tvdev_info[vdev_idx].dev_mode = wlan_vdev_mlme_get_opmode(vdev);\n"
                "\tvdev_info[vdev_idx].vdev_id = wlan_vdev_get_id(vdev);\n"
                "\tvdev_idx++;\n"
                "}\n",
            ),
            (
                "\tsign_str = (char *)req->buf;\n"
                "\t/* Registration request is only allowed for QTI Application */\n"
                "\tif ((OEM_APP_SIGNATURE_LEN != req->buf_len) ||\n"
                "\t\t(strncmp(sign_str, OEM_APP_SIGNATURE_STR,\n"
                "\t\t\t OEM_APP_SIGNATURE_LEN))) {\n",
                "\tsign_str = (char *)req->buf;\n"
                "\t/* Registration request is only allowed for QTI Application */\n"
                "\tif (!sign_str || (OEM_APP_SIGNATURE_LEN != req->buf_len) ||\n"
                "\t\t(strncmp(sign_str, OEM_APP_SIGNATURE_STR,\n"
                "\t\t\t OEM_APP_SIGNATURE_LEN))) {\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/wifi_pos/src/wifi_pos_api.c",
        "/* COS17_R3_WIFI_POS_DWELL_MIN_FIX */",
        "wifi_pos_api.c write current_dwell_time_min in wifi_pos_set_current_dwell_time_min",
        [
            (
                "void wifi_pos_set_current_dwell_time_min(struct wlan_objmgr_psoc *psoc,\n"
                "\t\t\t\t\t uint16_t val)\n"
                "{\n"
                "\tstruct wifi_pos_psoc_priv_obj *wifi_pos_psoc =\n"
                "\t\t\twifi_pos_get_psoc_priv_obj(psoc);\n"
                "\n"
                "\tif (!wifi_pos_psoc) {\n"
                "\t\twifi_pos_err(\"wifi_pos priv obj is null\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tqdf_spin_lock_bh(&wifi_pos_psoc->wifi_pos_lock);\n"
                "\twifi_pos_psoc->current_dwell_time_max = val;\n"
                "\tqdf_spin_unlock_bh(&wifi_pos_psoc->wifi_pos_lock);\n"
                "}\n",
                "void wifi_pos_set_current_dwell_time_min(struct wlan_objmgr_psoc *psoc,\n"
                "\t\t\t\t\t uint16_t val)\n"
                "{\n"
                "\tstruct wifi_pos_psoc_priv_obj *wifi_pos_psoc =\n"
                "\t\t\twifi_pos_get_psoc_priv_obj(psoc);\n"
                "\n"
                "\tif (!wifi_pos_psoc) {\n"
                "\t\twifi_pos_err(\"wifi_pos priv obj is null\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tqdf_spin_lock_bh(&wifi_pos_psoc->wifi_pos_lock);\n"
                "\twifi_pos_psoc->current_dwell_time_min = val; /* COS17_R3_WIFI_POS_DWELL_MIN_FIX */\n"
                "\tqdf_spin_unlock_bh(&wifi_pos_psoc->wifi_pos_lock);\n"
                "}\n",
            ),
        ],
    )

    # [R3-W4-23] umac/regulatory/core/src/reg_build_chan_list.c:
    # - [P0] Bound appended 6GHz reg rules against MAX_REG_RULES before qdf_mem_copy.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/regulatory/core/src/reg_build_chan_list.c",
        "/* COS17_R3_REG_6G_RULES_OOB_FIX */",
        "reg_build_chan_list.c bound 6GHz reg rules copy against MAX_REG_RULES",
        [
            (
                "\tnum_reg_rules = pdev_reg_rules->num_of_reg_rules;\n"
                "\tpdev_reg_rules->num_of_reg_rules +=\n"
                "\t\tpdev_reg_rules->num_of_6g_client_reg_rules[cur_pwr_type];\n"
                "\n"
                "\tqdf_mem_copy(&pdev_reg_rules->reg_rules[num_reg_rules],\n"
                "\t\t     pdev_reg_rules->reg_rules_6g_client[cur_pwr_type],\n"
                "\t\t     pdev_reg_rules->num_of_6g_client_reg_rules[cur_pwr_type] *\n"
                "\t\t     sizeof(struct cur_reg_rule));\n",
                "\tnum_reg_rules = pdev_reg_rules->num_of_reg_rules; /* COS17_R3_REG_6G_RULES_OOB_FIX */\n"
                "\tif (num_reg_rules >= MAX_REG_RULES)\n"
                "\t\treturn;\n"
                "\t{\n"
                "\t\tuint8_t num_6g = pdev_reg_rules->num_of_6g_client_reg_rules[cur_pwr_type];\n"
                "\t\tif (num_6g > MAX_REG_RULES - num_reg_rules)\n"
                "\t\t\tnum_6g = MAX_REG_RULES - num_reg_rules;\n"
                "\t\tpdev_reg_rules->num_of_reg_rules += num_6g;\n"
                "\t\tqdf_mem_copy(&pdev_reg_rules->reg_rules[num_reg_rules],\n"
                "\t\t\t     pdev_reg_rules->reg_rules_6g_client[cur_pwr_type],\n"
                "\t\t\t     num_6g * sizeof(struct cur_reg_rule));\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W4-24] umac/regulatory/core/src/reg_utils.c:
    # - Bounds-check 6GHz ap/client power type indices and cache_disable_chan_list num_channels.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/regulatory/core/src/reg_utils.c",
        "/* COS17_R3_REG_UTILS_BOUNDS_FIX */",
        "reg_utils.c bounds-check 6GHz power/client types and cache_disable_chan_list count",
        [
            (
                "\tif (QDF_IS_STATUS_ERROR(reg_get_cur_6g_client_type(pdev, &client_type)))\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\n"
                "\tch_info = &pdev_priv_obj->mas_chan_list_6g_client[pwr_type][client_type][ch_idx_6g];\n",
                "\tif (pwr_type >= REG_CURRENT_MAX_AP_TYPE) /* COS17_R3_REG_UTILS_BOUNDS_FIX */\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\tif (QDF_IS_STATUS_ERROR(reg_get_cur_6g_client_type(pdev, &client_type)) ||\n"
                "\t    client_type >= REG_MAX_CLIENT_TYPE)\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\n"
                "\tch_info = &pdev_priv_obj->mas_chan_list_6g_client[pwr_type][client_type][ch_idx_6g];\n",
            ),
            (
                "\tif (pdev_priv_obj->reg_rules.num_of_6g_client_reg_rules[ap_pwr_type] &&\n",
                "\tif (ap_pwr_type >= REG_CURRENT_MAX_AP_TYPE)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\tif (pdev_priv_obj->reg_rules.num_of_6g_client_reg_rules[ap_pwr_type] &&\n",
            ),
            (
                "\tif (pdev_priv_obj->num_cache_channels > 0) {\n"
                "\t\tpdev_priv_obj->num_cache_channels = 0;\n"
                "\t\tqdf_mem_zero(&pdev_priv_obj->cache_disable_chan_list,\n"
                "\t\t\t     sizeof(pdev_priv_obj->cache_disable_chan_list));\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < num_channels; i++) {\n",
                "\tif ((num_channels && !channel_list) || num_channels > NUM_CHANNELS) {\n"
                "\t\treg_err(\"invalid channel_list or num_channels %u\", num_channels);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tif (pdev_priv_obj->num_cache_channels > 0) {\n"
                "\t\tpdev_priv_obj->num_cache_channels = 0;\n"
                "\t\tqdf_mem_zero(&pdev_priv_obj->cache_disable_chan_list,\n"
                "\t\t\t     sizeof(pdev_priv_obj->cache_disable_chan_list));\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < num_channels; i++) {\n",
            ),
        ],
    )

    # [R3-W4-25] umac/regulatory/core/src/reg_services_common.c:
    # - Return 0 instead of QDF_STATUS_E_FAILURE / CHANNEL_STATE_INVALID from power/freq getters.
    # - Free reg_info on !psoc and handle all QDF_IS_STATUS_ERROR(err) from reg_get_cur_reginfo.
    # - Bounds-check phy_id, avoid_freq_range count, 6GHz ap_type/client_type, and capture SRD status.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/regulatory/core/src/reg_services_common.c",
        "/* COS17_R3_REG_SERVICES_CMN_FIX */",
        "reg_services_common.c fix return values, leaks, SRD status capture, and array bounds",
        [
            (
                "\tif (chan_enum == INVALID_CHANNEL) {\n"
                "\t\treg_err(\"channel is invalid\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tpdev_priv_obj = reg_get_pdev_obj(pdev);\n"
                "\n"
                "\tif (!IS_VALID_PDEV_REG_OBJ(pdev_priv_obj)) {\n"
                "\t\treg_err(\"reg pdev priv obj is NULL\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\treg_channels = pdev_priv_obj->cur_chan_list;\n"
                "\n"
                "\treturn reg_channels[chan_enum].tx_power;\n",
                "\tif (chan_enum == INVALID_CHANNEL) { /* COS17_R3_REG_SERVICES_CMN_FIX */\n"
                "\t\treg_err(\"channel is invalid\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tpdev_priv_obj = reg_get_pdev_obj(pdev);\n"
                "\n"
                "\tif (!IS_VALID_PDEV_REG_OBJ(pdev_priv_obj)) {\n"
                "\t\treg_err(\"reg pdev priv obj is NULL\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\treg_channels = pdev_priv_obj->cur_chan_list;\n"
                "\n"
                "\treturn reg_channels[chan_enum].tx_power;\n",
            ),
            (
                "\tif (chan_enum == INVALID_CHANNEL)\n"
                "\t\treturn CHANNEL_STATE_INVALID;\n"
                "\n"
                "\tpdev_priv_obj = reg_get_pdev_obj(pdev);\n"
                "\n"
                "\tif (!IS_VALID_PDEV_REG_OBJ(pdev_priv_obj)) {\n"
                "\t\treg_err(\"reg pdev priv obj is NULL\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\treg_channels = pdev_priv_obj->cur_chan_list;\n"
                "\n"
                "\treturn reg_channels[chan_enum].center_freq;\n",
                "\tif (chan_enum == INVALID_CHANNEL)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tpdev_priv_obj = reg_get_pdev_obj(pdev);\n"
                "\n"
                "\tif (!IS_VALID_PDEV_REG_OBJ(pdev_priv_obj)) {\n"
                "\t\treg_err(\"reg pdev priv obj is NULL\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\treg_channels = pdev_priv_obj->cur_chan_list;\n"
                "\n"
                "\treturn reg_channels[chan_enum].center_freq;\n",
            ),
            (
                "\tpsoc = wlan_pdev_get_psoc(pdev);\n"
                "\tif (!psoc) {\n"
                "\t\treg_err(\"psoc is NULL\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\n"
                "\treg_info->psoc = psoc;\n",
                "\tpsoc = wlan_pdev_get_psoc(pdev);\n"
                "\tif (!psoc) {\n"
                "\t\treg_err(\"psoc is NULL\");\n"
                "\t\tqdf_mem_free(reg_info);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\n"
                "\treg_info->psoc = psoc;\n",
            ),
            (
                "\t\terr = reg_get_cur_reginfo(reg_info, country_index, regdmn_pair);\n"
                "\t\tif (err == QDF_STATUS_E_FAILURE) {\n"
                "\t\t\treg_err(\"Unable to set country code\\n\");\n"
                "\t\t\tqdf_mem_free(reg_info->reg_rules_2g_ptr);\n"
                "\t\t\tqdf_mem_free(reg_info->reg_rules_5g_ptr);\n"
                "\t\t\tqdf_mem_free(reg_info);\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n"
                "\n"
                "\t\tpdev_priv_obj->ctry_code = cc;\n"
                "\n"
                "\t} else {\n"
                "\t\treg_get_rdpair_from_regdmn_id(regdmn, &regdmn_pair);\n"
                "\n"
                "\t\terr = reg_get_cur_reginfo(reg_info, country_index, regdmn_pair);\n"
                "\t\tif (err == QDF_STATUS_E_FAILURE) {\n",
                "\t\terr = reg_get_cur_reginfo(reg_info, country_index, regdmn_pair);\n"
                "\t\tif (QDF_IS_STATUS_ERROR(err)) {\n"
                "\t\t\treg_err(\"Unable to set country code\\n\");\n"
                "\t\t\tqdf_mem_free(reg_info->reg_rules_2g_ptr);\n"
                "\t\t\tqdf_mem_free(reg_info->reg_rules_5g_ptr);\n"
                "\t\t\tqdf_mem_free(reg_info);\n"
                "\t\t\treturn err;\n"
                "\t\t}\n"
                "\n"
                "\t\tpdev_priv_obj->ctry_code = cc;\n"
                "\n"
                "\t} else {\n"
                "\t\treg_get_rdpair_from_regdmn_id(regdmn, &regdmn_pair);\n"
                "\n"
                "\t\terr = reg_get_cur_reginfo(reg_info, country_index, regdmn_pair);\n"
                "\t\tif (QDF_IS_STATUS_ERROR(err)) {\n",
            ),
            (
                "\terr = reg_get_cur_reginfo(reg_info, country_index, regdmn_pair);\n"
                "\tif (err == QDF_STATUS_E_FAILURE) {\n"
                "\t\treg_err(\"Unable to set country code\\n\");\n"
                "\t\tqdf_mem_free(reg_info->reg_rules_2g_ptr);\n"
                "\t\tqdf_mem_free(reg_info->reg_rules_5g_ptr);\n"
                "\t\tqdf_mem_free(reg_info);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\treg_info->offload_enabled = false;\n",
                "\terr = reg_get_cur_reginfo(reg_info, country_index, regdmn_pair);\n"
                "\tif (QDF_IS_STATUS_ERROR(err)) {\n"
                "\t\treg_err(\"Unable to set country code\\n\");\n"
                "\t\tqdf_mem_free(reg_info->reg_rules_2g_ptr);\n"
                "\t\tqdf_mem_free(reg_info->reg_rules_5g_ptr);\n"
                "\t\tqdf_mem_free(reg_info);\n"
                "\t\treturn err;\n"
                "\t}\n"
                "\n"
                "\treg_info->offload_enabled = false;\n",
            ),
            (
                "\tpsoc_priv_obj->reg_cap[phy_id].wireless_modes |= wireless_modes;\n",
                "\tif (phy_id >= PSOC_MAX_PHY_REG_CAP)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\tpsoc_priv_obj->reg_cap[phy_id].wireless_modes |= wireless_modes;\n",
            ),
            (
                "\tucfg_mlme_get_etsi_srd_chan_in_master_mode(psoc,\n"
                "\t\t\t\t\t\t   &enable_srd_chan);\n"
                "\tif (QDF_IS_STATUS_ERROR(status)) {\n",
                "\tstatus = ucfg_mlme_get_etsi_srd_chan_in_master_mode(psoc,\n"
                "\t\t\t\t\t\t\t    &enable_srd_chan);\n"
                "\tif (QDF_IS_STATUS_ERROR(status)) {\n",
            ),
            (
                "\tfor (chan_enum = 0; chan_enum < *count; chan_enum++) {\n"
                "\t\tfor (i = 0; i <\n"
                "\t\t    psoc_priv_obj->avoid_freq_list.ch_avoid_range_cnt; i++) {\n",
                "\tfor (chan_enum = 0; chan_enum < *count; chan_enum++) {\n"
                "\t\tfor (i = 0;\n"
                "\t\t     i < psoc_priv_obj->avoid_freq_list.ch_avoid_range_cnt &&\n"
                "\t\t     i < CH_AVOID_MAX_RANGE; i++) {\n",
            ),
            (
                "\tif (!IS_VALID_PDEV_REG_OBJ(pdev_priv_obj)) {\n"
                "\t\treg_err(\"reg pdev private obj is NULL\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tcur_chan_list = pdev_priv_obj->cur_chan_list;\n"
                "\n"
                "\tfor (i = 0; i < NUM_CHANNELS; i++) {\n"
                "\t\tif (cur_chan_list[i].state != CHANNEL_STATE_DISABLE &&\n"
                "\t\t    cur_chan_list[i].chan_flags != REGULATORY_CHAN_DISABLED) {\n"
                "\t\t\tif (cur_chan_list[i].tx_power > max_tx_power)\n",
                "\tif (!IS_VALID_PDEV_REG_OBJ(pdev_priv_obj)) {\n"
                "\t\treg_err(\"reg pdev private obj is NULL\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tcur_chan_list = pdev_priv_obj->cur_chan_list;\n"
                "\n"
                "\tfor (i = 0; i < NUM_CHANNELS; i++) {\n"
                "\t\tif (cur_chan_list[i].state != CHANNEL_STATE_DISABLE &&\n"
                "\t\t    cur_chan_list[i].chan_flags != REGULATORY_CHAN_DISABLED) {\n"
                "\t\t\tif (cur_chan_list[i].tx_power > max_tx_power)\n",
            ),
            (
                "\treg_get_cur_6g_client_type(pdev, &client_type);\n"
                "\n"
                "\tmaster_chan_list =\n"
                "\t\tpdev_priv_obj->mas_chan_list_6g_client[ap_type][client_type];\n",
                "\tif (ap_type >= REG_CURRENT_MAX_AP_TYPE)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\treg_get_cur_6g_client_type(pdev, &client_type);\n"
                "\tif (client_type >= REG_MAX_CLIENT_TYPE)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\tmaster_chan_list =\n"
                "\t\tpdev_priv_obj->mas_chan_list_6g_client[ap_type][client_type];\n",
            ),
            (
                "\tif (ap_pwr_type >= REG_CURRENT_MAX_AP_TYPE)\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\n"
                "\tmaster_chan_list = pdev_priv_obj->\n"
                "\t\t\tmas_chan_list_6g_client[ap_pwr_type][client_type];\n",
                "\tif (ap_pwr_type >= REG_CURRENT_MAX_AP_TYPE ||\n"
                "\t    client_type >= REG_MAX_CLIENT_TYPE)\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\n"
                "\tmaster_chan_list = pdev_priv_obj->\n"
                "\t\t\tmas_chan_list_6g_client[ap_pwr_type][client_type];\n",
            ),
        ],
    )

    # [R3-W4-26] umac/regulatory/core/src/{reg_opclass,reg_db_parser,reg_offload_11d_scan,reg_priv_objs}.c
    # + umac/regulatory/dispatcher/src/wlan_reg_services_api.c:
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/regulatory/core/src/reg_opclass.c",
        "/* COS17_R3_REG_OPCLASS_INIT_FIX */",
        "reg_opclass.c zero-init stack ch_params",
        [
            (
                "\tstruct regulatory_channel *cur_chan_list;\n"
                "\tstruct wlan_regulatory_pdev_priv_obj *pdev_priv_obj;\n"
                "\tstruct ch_params chan_params;\n",
                "\tstruct regulatory_channel *cur_chan_list;\n"
                "\tstruct wlan_regulatory_pdev_priv_obj *pdev_priv_obj;\n"
                "\tstruct ch_params chan_params = { 0 }; /* COS17_R3_REG_OPCLASS_INIT_FIX */\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/regulatory/core/src/reg_db_parser.c",
        "/* COS17_R3_REG_DB_PARSER_ALLOC_FIX */",
        "reg_db_parser.c check NULL allocations for reg_rules_{2g,5g}_ptr",
        [
            (
                "\t\treg_info->reg_rules_2g_ptr = (struct cur_reg_rule *)\n"
                "\t\t\tqdf_mem_malloc((reg_info->num_2g_reg_rules) *\n"
                "\t\t\t\t\tsizeof(struct cur_reg_rule));\n"
                "\t\treg_info->reg_rules_5g_ptr = (struct cur_reg_rule *)\n"
                "\t\t\tqdf_mem_malloc((reg_info->num_5g_reg_rules) *\n"
                "\t\t\t\t\tsizeof(struct cur_reg_rule));\n"
                "\n"
                "\t\terr = reg_regrules_assign(dmn_id_2g, dmn_id_5g,\n"
                "\t\t\t\tant_gain_2g, ant_gain_5g, reg_info);\n",
                "\t\treg_info->reg_rules_2g_ptr = (struct cur_reg_rule *) /* COS17_R3_REG_DB_PARSER_ALLOC_FIX */\n"
                "\t\t\tqdf_mem_malloc((reg_info->num_2g_reg_rules) *\n"
                "\t\t\t\t\tsizeof(struct cur_reg_rule));\n"
                "\t\tif (reg_info->num_2g_reg_rules && !reg_info->reg_rules_2g_ptr)\n"
                "\t\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t\treg_info->reg_rules_5g_ptr = (struct cur_reg_rule *)\n"
                "\t\t\tqdf_mem_malloc((reg_info->num_5g_reg_rules) *\n"
                "\t\t\t\t\tsizeof(struct cur_reg_rule));\n"
                "\t\tif (reg_info->num_5g_reg_rules && !reg_info->reg_rules_5g_ptr) {\n"
                "\t\t\tqdf_mem_free(reg_info->reg_rules_2g_ptr);\n"
                "\t\t\treg_info->reg_rules_2g_ptr = NULL;\n"
                "\t\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t\t}\n"
                "\n"
                "\t\terr = reg_regrules_assign(dmn_id_2g, dmn_id_5g,\n"
                "\t\t\t\tant_gain_2g, ant_gain_5g, reg_info);\n",
            ),
            (
                "\t\treg_info->reg_rules_2g_ptr = (struct cur_reg_rule *)\n"
                "\t\t\tqdf_mem_malloc((reg_info->num_2g_reg_rules) *\n"
                "\t\t\t\t\tsizeof(struct cur_reg_rule));\n"
                "\t\treg_info->reg_rules_5g_ptr = (struct cur_reg_rule *)\n"
                "\t\t\tqdf_mem_malloc((reg_info->num_5g_reg_rules) *\n"
                "\t\t\t\t\tsizeof(struct cur_reg_rule));\n"
                "\n"
                "\t\terr = reg_regrules_assign(dmn_id_2g, dmn_id_5g,\n"
                "\t\t\tant_gain_2g, ant_gain_5g, reg_info);\n",
                "\t\treg_info->reg_rules_2g_ptr = (struct cur_reg_rule *)\n"
                "\t\t\tqdf_mem_malloc((reg_info->num_2g_reg_rules) *\n"
                "\t\t\t\t\tsizeof(struct cur_reg_rule));\n"
                "\t\tif (reg_info->num_2g_reg_rules && !reg_info->reg_rules_2g_ptr)\n"
                "\t\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t\treg_info->reg_rules_5g_ptr = (struct cur_reg_rule *)\n"
                "\t\t\tqdf_mem_malloc((reg_info->num_5g_reg_rules) *\n"
                "\t\t\t\t\tsizeof(struct cur_reg_rule));\n"
                "\t\tif (reg_info->num_5g_reg_rules && !reg_info->reg_rules_5g_ptr) {\n"
                "\t\t\tqdf_mem_free(reg_info->reg_rules_2g_ptr);\n"
                "\t\t\treg_info->reg_rules_2g_ptr = NULL;\n"
                "\t\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t\t}\n"
                "\n"
                "\t\terr = reg_regrules_assign(dmn_id_2g, dmn_id_5g,\n"
                "\t\t\tant_gain_2g, ant_gain_5g, reg_info);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/regulatory/core/src/reg_offload_11d_scan.c",
        "/* COS17_R3_REG_11D_BOOL_FIX */",
        "reg_offload_11d_scan.c return false instead of QDF_STATUS_E_FAILURE in bool helper",
        [
            (
                "bool reg_11d_enabled_on_host(struct wlan_objmgr_psoc *psoc)\n"
                "{\n"
                "\tstruct wlan_regulatory_psoc_priv_obj *psoc_priv_obj;\n"
                "\n"
                "\tpsoc_priv_obj = reg_get_psoc_obj(psoc);\n"
                "\tif (!psoc_priv_obj) {\n"
                "\t\treg_err(\"NULL reg psoc private obj\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
                "bool reg_11d_enabled_on_host(struct wlan_objmgr_psoc *psoc)\n"
                "{\n"
                "\tstruct wlan_regulatory_psoc_priv_obj *psoc_priv_obj;\n"
                "\n"
                "\tpsoc_priv_obj = reg_get_psoc_obj(psoc);\n"
                "\tif (!psoc_priv_obj) { /* COS17_R3_REG_11D_BOOL_FIX */\n"
                "\t\treg_err(\"NULL reg psoc private obj\");\n"
                "\t\treturn false;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/regulatory/core/src/reg_priv_objs.c",
        "/* COS17_R3_REG_PRIV_OBJS_FIX */",
        "reg_priv_objs.c destroy reg_rules_lock on error paths and validate phy_id bounds",
        [
            (
                "\tfor (cnt = 0; cnt < PSOC_MAX_PHY_REG_CAP; cnt++) {\n"
                "\t\tif (!reg_cap_ptr) {\n"
                "\t\t\tqdf_mem_free(pdev_priv_obj);\n"
                "\t\t\treg_err(\"reg cap ptr is NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_FAULT;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (reg_cap_ptr->phy_id == phy_id)\n"
                "\t\t\tbreak;\n"
                "\t\treg_cap_ptr++;\n"
                "\t}\n"
                "\n"
                "\tif (cnt == PSOC_MAX_PHY_REG_CAP) {\n"
                "\t\tqdf_mem_free(pdev_priv_obj);\n"
                "\t\treg_err(\"extended capabilities not found for pdev\");\n"
                "\t\treturn QDF_STATUS_E_FAULT;\n"
                "\t}\n",
                "\tif (phy_id >= PSOC_MAX_PHY_REG_CAP) { /* COS17_R3_REG_PRIV_OBJS_FIX */\n"
                "\t\tqdf_spinlock_destroy(&pdev_priv_obj->reg_rules_lock);\n"
                "\t\tqdf_mem_free(pdev_priv_obj);\n"
                "\t\treg_err(\"invalid phy_id %u\", phy_id);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tfor (cnt = 0; cnt < PSOC_MAX_PHY_REG_CAP; cnt++) {\n"
                "\t\tif (!reg_cap_ptr) {\n"
                "\t\t\tqdf_spinlock_destroy(&pdev_priv_obj->reg_rules_lock);\n"
                "\t\t\tqdf_mem_free(pdev_priv_obj);\n"
                "\t\t\treg_err(\"reg cap ptr is NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_FAULT;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (reg_cap_ptr->phy_id == phy_id)\n"
                "\t\t\tbreak;\n"
                "\t\treg_cap_ptr++;\n"
                "\t}\n"
                "\n"
                "\tif (cnt == PSOC_MAX_PHY_REG_CAP) {\n"
                "\t\tqdf_spinlock_destroy(&pdev_priv_obj->reg_rules_lock);\n"
                "\t\tqdf_mem_free(pdev_priv_obj);\n"
                "\t\treg_err(\"extended capabilities not found for pdev\");\n"
                "\t\treturn QDF_STATUS_E_FAULT;\n"
                "\t}\n",
            ),
            (
                "\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\treg_err(\"Obj attach failed\");\n"
                "\t\tqdf_mem_free(pdev_priv_obj);\n"
                "\t\treturn status;\n"
                "\t}\n",
                "\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\treg_err(\"Obj attach failed\");\n"
                "\t\tqdf_spinlock_destroy(&pdev_priv_obj->reg_rules_lock);\n"
                "\t\tqdf_mem_free(pdev_priv_obj);\n"
                "\t\treturn status;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/regulatory/dispatcher/src/wlan_reg_services_api.c",
        "/* COS17_R3_REG_DFS_REGION_RET_FIX */",
        "wlan_reg_services_api.c validate pdev/dfs_reg and initialize *dfs_reg before reg_get_current_dfs_region",
        [
            (
                "\treg_get_current_dfs_region(pdev, dfs_reg);\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
                "\tif (!pdev || !dfs_reg) /* COS17_R3_REG_DFS_REGION_RET_FIX */\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t*dfs_reg = DFS_UNINIT_REGION;\n"
                "\treg_get_current_dfs_region(pdev, dfs_reg);\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
            ),
        ],
    )

    # [R3-W4-27] umac/scan/dispatcher/src/wlan_scan_utils_api.c:
    # - [P0] Verify tmp_old[1]/tmp[1]/tmp_rem_len bounds before vendor IE qdf_mem_cmp in util_gen_new_ie.
    # - [P1] Require ie_len > OUI_LENGTH for adaptive 11r, widen extn_rem_len to int16_t, and validate max_bssid <= 8.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/scan/dispatcher/src/wlan_scan_utils_api.c",
        "/* COS17_R3_SCAN_UTILS_IE_FIX */",
        "wlan_scan_utils_api.c fix vendor IE OOB cmp, int16_t extn_rem_len, adaptive 11r len, and max_bssid shift",
        [
            (
                "\t} else if (is_adaptive_11r_oui((uint8_t *)ie)) {\n"
                "\t\tif ((ie->ie_len < OUI_LENGTH) ||\n"
                "\t\t    (ie->ie_len > MAX_ADAPTIVE_11R_IE_LEN))\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n",
                "\t} else if (is_adaptive_11r_oui((uint8_t *)ie)) { /* COS17_R3_SCAN_UTILS_IE_FIX */\n"
                "\t\tif ((ie->ie_len <= OUI_LENGTH) ||\n"
                "\t\t    (ie->ie_len > MAX_ADAPTIVE_11R_IE_LEN))\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n",
            ),
            (
                "\tfor (i = 0; i < QDF_MAC_ADDR_SIZE; i++)\n"
                "\t\tnew_bssid_addr[i] = bssid[i];\n"
                "\n"
                "\tlsb_n = new_bssid_addr[5] & ((1 << max_bssid) - 1);\n",
                "\tfor (i = 0; i < QDF_MAC_ADDR_SIZE; i++)\n"
                "\t\tnew_bssid_addr[i] = bssid[i];\n"
                "\n"
                "\tif (!max_bssid || max_bssid > 8)\n"
                "\t\treturn;\n"
                "\tlsb_n = new_bssid_addr[5] & ((1 << max_bssid) - 1);\n",
            ),
            (
                "\tint8_t extn_rem_len = 0;\n",
                "\tint16_t extn_rem_len = 0;\n",
            ),
            (
                "\t\t\ttmp_rem_len = subie_len - (tmp - sub_copy);\n"
                "\t\t\tif (tmp_old[0] == WLAN_ELEMID_VENDOR &&\n"
                "\t\t\t    tmp_rem_len >= MIN_VENDOR_TAG_LEN) {\n"
                "\t\t\t\tif (!qdf_mem_cmp(tmp_old + PAYLOAD_START_POS,\n"
                "\t\t\t\t\t\t tmp + PAYLOAD_START_POS,\n"
                "\t\t\t\t\t\t util_oui_header_len(tmp +\n"
                "\t\t\t\t\t\t\t\t     PAYLOAD_START_POS))) {\n",
                "\t\t\ttmp_rem_len = subie_len - (tmp - sub_copy);\n"
                "\t\t\tif (tmp_old[0] == WLAN_ELEMID_VENDOR &&\n"
                "\t\t\t    tmp_rem_len >= MIN_VENDOR_TAG_LEN &&\n"
                "\t\t\t    tmp[1] >= OUI_LENGTH && tmp_old[1] >= OUI_LENGTH) {\n"
                "\t\t\t\tsize_t oui_hdr_len = util_oui_header_len(tmp + PAYLOAD_START_POS);\n"
                "\t\t\t\tif (tmp[1] >= oui_hdr_len && tmp_old[1] >= oui_hdr_len &&\n"
                "\t\t\t\t    tmp_rem_len >= MIN_IE_LEN + oui_hdr_len &&\n"
                "\t\t\t\t    !qdf_mem_cmp(tmp_old + PAYLOAD_START_POS,\n"
                "\t\t\t\t\t\t tmp + PAYLOAD_START_POS,\n"
                "\t\t\t\t\t\t oui_hdr_len)) {\n",
            ),
            (
                "\t\tif (!mbssid_elem[TAG_LEN_POS]) {\n"
                "\t\t\tscm_debug_rl(\"MBSSID IE is of length zero\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tmbssid_info.profile_count =\n"
                "\t\t\t(1 << mbssid_elem[MBSSID_INDICATOR_POS]);\n",
                "\t\tif (!mbssid_elem[TAG_LEN_POS] ||\n"
                "\t\t    mbssid_elem[MBSSID_INDICATOR_POS] > 8) {\n"
                "\t\t\tscm_debug_rl(\"MBSSID IE invalid len/indicator\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tmbssid_info.profile_count =\n"
                "\t\t\t(1 << mbssid_elem[MBSSID_INDICATOR_POS]);\n",
            ),
            (
                "\t\t\tif (mbssid_ie[TAG_LEN_POS] < 1) {\n"
                "\t\t\t\tscm_debug(\"MBSSID IE length is wrong %d\",\n"
                "\t\t\t\t\t  mbssid_ie[TAG_LEN_POS]);\n"
                "\t\t\t\treturn status;\n"
                "\t\t\t}\n"
                "\t\t\tqdf_mem_copy(&mbssid_info.trans_bssid,\n"
                "\t\t\t\t     hdr->i_addr3, QDF_MAC_ADDR_SIZE);\n"
                "\t\t\tmbssid_info.profile_count = 1 << mbssid_ie[2];\n",
                "\t\t\tif (mbssid_ie[TAG_LEN_POS] < 1 || mbssid_ie[2] > 8) {\n"
                "\t\t\t\tscm_debug(\"MBSSID IE length/indicator wrong %d/%u\",\n"
                "\t\t\t\t\t  mbssid_ie[TAG_LEN_POS], mbssid_ie[2]);\n"
                "\t\t\t\treturn status;\n"
                "\t\t\t}\n"
                "\t\t\tqdf_mem_copy(&mbssid_info.trans_bssid,\n"
                "\t\t\t\t     hdr->i_addr3, QDF_MAC_ADDR_SIZE);\n"
                "\t\t\tmbssid_info.profile_count = 1 << mbssid_ie[2];\n",
            ),
        ],
    )

    # [R3-W4-28] umac/scan/core/src/{wlan_scan_cache_db,wlan_scan_manager_6ghz,wlan_scan_main,wlan_scan_11d}.c
    # + umac/scan/dispatcher/src/{wlan_scan_ucfg_api,wlan_scan_tgt_api}.c:
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/scan/core/src/wlan_scan_cache_db.c",
        "/* COS17_R3_SCAN_CACHE_6G_LEAK_FIX */",
        "wlan_scan_cache_db.c free dropped 6GHz beacon scan_entry and scan_node",
        [
            (
                "\t\t\t\tscm_info(\"Drop frame from \"QDF_MAC_ADDR_FMT\n"
                "\t\t\t\t\t \": Invalid sec type %0X for 6GHz AP\",\n"
                "\t\t\t\t\t QDF_MAC_ADDR_REF(\n"
                "\t\t\t\t\t\t scan_entry->bssid.bytes),\n"
                "\t\t\t\t\t sec_params.ucastcipherset);\n"
                "\t\t\t\tcontinue;\n",
                "\t\t\t\tscm_info(\"Drop frame from \"QDF_MAC_ADDR_FMT\n"
                "\t\t\t\t\t \": Invalid sec type %0X for 6GHz AP\",\n"
                "\t\t\t\t\t QDF_MAC_ADDR_REF(\n"
                "\t\t\t\t\t\t scan_entry->bssid.bytes),\n"
                "\t\t\t\t\t sec_params.ucastcipherset);\n"
                "\t\t\t\tutil_scan_free_cache_entry(scan_entry); /* COS17_R3_SCAN_CACHE_6G_LEAK_FIX */\n"
                "\t\t\t\tqdf_mem_free(scan_node);\n"
                "\t\t\t\tcontinue;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/scan/core/src/wlan_scan_manager_6ghz.c",
        "/* COS17_R3_SCAN_MGR_6GHZ_FIX */",
        "wlan_scan_manager_6ghz.c fix temp_list/rnr_chan_info/hint/chan_list bounds",
        [
            (
                "\tfor (i = 0; i < chan_list->num_chan; i++)\n"
                "\t\tif (WLAN_REG_IS_6GHZ_CHAN_FREQ(chan_list->chan[i].freq))\n"
                "\t\t\ttemp_list[j++] = chan_list->chan[i];\n",
                "\tfor (i = 0; i < chan_list->num_chan && j < MAX_6GHZ_CHANNEL; i++) /* COS17_R3_SCAN_MGR_6GHZ_FIX */\n"
                "\t\tif (WLAN_REG_IS_6GHZ_CHAN_FREQ(chan_list->chan[i].freq))\n"
                "\t\t\ttemp_list[j++] = chan_list->chan[i];\n",
            ),
            (
                "\t/* Sort the channel using selection sort - descending order */\n"
                "\tfor (i = 0; i < tmp_list_count - 1; i++) {\n",
                "\ttmp_list_count = j;\n"
                "\tif (tmp_list_count <= 1) {\n"
                "\t\tqdf_mem_free(rnr_chan_info);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\t/* Sort the channel using selection sort - descending order */\n"
                "\tfor (i = 0; i < tmp_list_count - 1; i++) {\n",
            ),
            (
                "\t/* update the 6g list based on the weightage */\n"
                "\tfor (i = 0, j = 0; (i < NUM_CHANNELS && j < tmp_list_count); i++)\n",
                "\t/* update the 6g list based on the weightage */\n"
                "\tfor (i = 0, j = 0; (i < chan_list->num_chan && j < tmp_list_count); i++)\n",
            ),
            (
                "\t\t\tif (!qdf_is_macaddr_zero(&rnr_node->entry.bssid) &&\n"
                "\t\t\t    req->scan_req.num_hint_bssid <\n"
                "\t\t\t    WLAN_SCAN_MAX_HINT_BSSID) {\n",
                "\t\t\tif (!qdf_is_macaddr_zero(&rnr_node->entry.bssid) &&\n"
                "\t\t\t    num_bssid < WLAN_SCAN_MAX_HINT_BSSID &&\n"
                "\t\t\t    req->scan_req.num_hint_bssid <\n"
                "\t\t\t    WLAN_SCAN_MAX_HINT_BSSID) {\n",
            ),
            (
                "\t\t\t} else if (rnr_node->entry.short_ssid &&\n"
                "\t\t\t\t   req->scan_req.num_hint_s_ssid <\n"
                "\t\t\t\t   WLAN_SCAN_MAX_HINT_S_SSID) {\n",
                "\t\t\t} else if (rnr_node->entry.short_ssid &&\n"
                "\t\t\t\t   num_ssid < WLAN_SCAN_MAX_HINT_S_SSID &&\n"
                "\t\t\t\t   req->scan_req.num_hint_s_ssid <\n"
                "\t\t\t\t   WLAN_SCAN_MAX_HINT_S_SSID) {\n",
            ),
            (
                "\t\tif (!found && cur_chan_list[i].state != CHANNEL_STATE_DISABLE &&\n"
                "\t\t    cur_chan_list[i].state != CHANNEL_STATE_INVALID) {\n"
                "\t\t\tchan_list->chan[chan_list->num_chan].freq =\n",
                "\t\tif (!found && cur_chan_list[i].state != CHANNEL_STATE_DISABLE &&\n"
                "\t\t    cur_chan_list[i].state != CHANNEL_STATE_INVALID) {\n"
                "\t\t\tif (chan_list->num_chan >= NUM_CHANNELS)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tchan_list->chan[chan_list->num_chan].freq =\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/scan/core/src/wlan_scan_main.c",
        "/* COS17_R3_SCAN_MAIN_LEAK_FIX */",
        "wlan_scan_main.c free scan_obj if psoc component attach fails",
        [
            (
                "\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\tscm_err(\"Failed to attach psoc scan component\");\n"
                "\telse\n"
                "\t\tscm_debug(\"Scan object attach to psoc successful\");\n",
                "\tif (QDF_IS_STATUS_ERROR(status)) { /* COS17_R3_SCAN_MAIN_LEAK_FIX */\n"
                "\t\tscm_err(\"Failed to attach psoc scan component\");\n"
                "\t\tqdf_mem_free(scan_obj);\n"
                "\t} else\n"
                "\t\tscm_debug(\"Scan object attach to psoc successful\");\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/scan/core/src/wlan_scan_11d.c",
        "/* COS17_R3_SCAN_11D_FIX */",
        "wlan_scan_11d.c fix off-by-one pdev_id bound and NULL cc_db after free",
        [
            (
                "\tif (pdev_id > WLAN_UMAC_MAX_PDEVS) {\n"
                "\t\tscm_err(\"invalid pdev_id %d\", pdev_id);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tscan_obj = wlan_psoc_get_scan_obj(psoc);\n"
                "\tif (!scan_obj)\n"
                "\t\treturn NULL;\n",
                "\tif (pdev_id >= WLAN_UMAC_MAX_PDEVS) { /* COS17_R3_SCAN_11D_FIX */\n"
                "\t\tscm_err(\"invalid pdev_id %d\", pdev_id);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tscan_obj = wlan_psoc_get_scan_obj(psoc);\n"
                "\tif (!scan_obj || !scan_obj->cc_db)\n"
                "\t\treturn NULL;\n",
            ),
            (
                "\tqdf_mem_free(scan_obj->cc_db);\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
                "\tqdf_mem_free(scan_obj->cc_db);\n"
                "\tscan_obj->cc_db = NULL;\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/scan/dispatcher/src/wlan_scan_ucfg_api.c",
        "/* COS17_R3_SCAN_UCFG_API_FIX */",
        "wlan_scan_ucfg_api.c fix PNO list_idx/mawc overwrite, scan_obj/pdev_id checks, bool return, and chanlist status",
        [
            (
                "\tstruct chan_list *pno_chan_list =\n"
                "\t\t\t\t    &req->networks_list[list_idx].pno_chan_list;\n"
                "\n"
                "\t/* Add RNR flags to channels based on scan_mode_6g ini */\n"
                "\tscm_add_channel_flags(vdev, pno_chan_list, num_chan,\n"
                "\t\t\t      req->scan_policy_colocated_6ghz, true);\n"
                "\t/* Filter RNR flags in pno channel list based on short ssid entry in\n"
                "\t * RNR db cache.\n"
                "\t */\n"
                "\tscm_filter_rnr_flag_pno(vdev, short_ssid,\n"
                "\t\t\t\t&req->networks_list[0].pno_chan_list);\n",
                "\tstruct chan_list *pno_chan_list; /* COS17_R3_SCAN_UCFG_API_FIX */\n"
                "\n"
                "\tif (!req || list_idx < 0 || list_idx >= SCAN_PNO_MAX_SUPP_NETWORKS)\n"
                "\t\treturn;\n"
                "\tpno_chan_list = &req->networks_list[list_idx].pno_chan_list;\n"
                "\n"
                "\t/* Add RNR flags to channels based on scan_mode_6g ini */\n"
                "\tscm_add_channel_flags(vdev, pno_chan_list, num_chan,\n"
                "\t\t\t      req->scan_policy_colocated_6ghz, true);\n"
                "\t/* Filter RNR flags in pno channel list based on short ssid entry in\n"
                "\t * RNR db cache.\n"
                "\t */\n"
                "\tscm_filter_rnr_flag_pno(vdev, short_ssid, pno_chan_list);\n",
            ),
            (
                "\treq->mawc_params.vdev_id = wlan_vdev_get_id(vdev);\n"
                "\tqdf_mem_copy(&req->mawc_params, &pno_def->mawc_params,\n"
                "\t\t\tsizeof(req->mawc_params));\n",
                "\tqdf_mem_copy(&req->mawc_params, &pno_def->mawc_params,\n"
                "\t\t\tsizeof(req->mawc_params));\n"
                "\treq->mawc_params.vdev_id = wlan_vdev_get_id(vdev);\n",
            ),
            (
                "\tpdev_id = wlan_objmgr_pdev_get_pdev_id(pdev);\n"
                "\tscan_obj = wlan_pdev_get_scan_obj(pdev);\n"
                "\n"
                "\tqdf_mem_copy(&scan_obj->pdev_info[pdev_id].custom_chan_list,\n",
                "\tpdev_id = wlan_objmgr_pdev_get_pdev_id(pdev);\n"
                "\tscan_obj = wlan_pdev_get_scan_obj(pdev);\n"
                "\tif (!scan_obj || pdev_id >= WLAN_UMAC_MAX_PDEVS)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\tqdf_mem_copy(&scan_obj->pdev_info[pdev_id].custom_chan_list,\n",
            ),
            (
                "bool ucfg_scan_get_wide_band_scan(struct wlan_objmgr_pdev *pdev)\n"
                "{\n"
                "\tuint8_t pdev_id;\n"
                "\tstruct wlan_scan_obj *scan_obj;\n"
                "\n"
                "\tif (!pdev) {\n"
                "\t\tscm_warn(\"null vdev\");\n"
                "\t\treturn QDF_STATUS_E_NULL_VALUE;\n"
                "\t}\n"
                "\tpdev_id = wlan_objmgr_pdev_get_pdev_id(pdev);\n"
                "\tscan_obj = wlan_pdev_get_scan_obj(pdev);\n"
                "\tif (!scan_obj)\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n",
                "bool ucfg_scan_get_wide_band_scan(struct wlan_objmgr_pdev *pdev)\n"
                "{\n"
                "\tuint8_t pdev_id;\n"
                "\tstruct wlan_scan_obj *scan_obj;\n"
                "\n"
                "\tif (!pdev) {\n"
                "\t\tscm_warn(\"null pdev\");\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\tpdev_id = wlan_objmgr_pdev_get_pdev_id(pdev);\n"
                "\tscan_obj = wlan_pdev_get_scan_obj(pdev);\n"
                "\tif (!scan_obj || pdev_id >= WLAN_UMAC_MAX_PDEVS)\n"
                "\t\treturn false;\n",
            ),
            (
                "\tuint32_t idx;\n"
                "\tQDF_STATUS status;\n"
                "\tstruct regulatory_channel *reg_chan_list = NULL;\n",
                "\tuint32_t idx;\n"
                "\tQDF_STATUS status = QDF_STATUS_SUCCESS;\n"
                "\tstruct regulatory_channel *reg_chan_list = NULL;\n",
            ),
            (
                "end:\n"
                "\tif (scan_freqs)\n"
                "\t\tqdf_mem_free(scan_freqs);\n"
                "\n"
                "\tif (reg_chan_list)\n"
                "\t\tqdf_mem_free(reg_chan_list);\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
                "end:\n"
                "\tif (scan_freqs)\n"
                "\t\tqdf_mem_free(scan_freqs);\n"
                "\n"
                "\tif (reg_chan_list)\n"
                "\t\tqdf_mem_free(reg_chan_list);\n"
                "\n"
                "\treturn status;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/scan/dispatcher/src/wlan_scan_tgt_api.c",
        "/* COS17_R3_SCAN_TGT_NULL_DEREF_FIX */",
        "wlan_scan_tgt_api.c check event_info != NULL before dereferencing event->vdev_id",
        [
            (
                "\tstruct scheduler_msg msg = {0};\n"
                "\tstruct scan_event *event = &event_info->event;\n"
                "\tuint8_t vdev_id = event->vdev_id;\n"
                "\tQDF_STATUS status;\n"
                "\n"
                "\tif (!psoc || !event_info) {\n"
                "\t\tscm_err(\"psoc: 0x%pK, event_info: 0x%pK\", psoc, event_info);\n"
                "\t\treturn QDF_STATUS_E_NULL_VALUE;\n"
                "\t}\n",
                "\tstruct scheduler_msg msg = {0}; /* COS17_R3_SCAN_TGT_NULL_DEREF_FIX */\n"
                "\tstruct scan_event *event;\n"
                "\tuint8_t vdev_id;\n"
                "\tQDF_STATUS status;\n"
                "\n"
                "\tif (!psoc || !event_info) {\n"
                "\t\tscm_err(\"psoc: 0x%pK, event_info: 0x%pK\", psoc, event_info);\n"
                "\t\treturn QDF_STATUS_E_NULL_VALUE;\n"
                "\t}\n"
                "\tevent = &event_info->event;\n"
                "\tvdev_id = event->vdev_id;\n",
            ),
        ],
    )

    # [R3-W4-29] umac/cmn_services/crypto/src/wlan_crypto_global_api.c:
    # - [P0] Bounds-check req_key->type < WLAN_CRYPTO_CIPHER_MAX before indexing wlan_crypto_cipher_ops.
    # - [P0] Guard broadcast req_key->keyix >= WLAN_CRYPTO_MAXKEYIDX and only NULL matching igtk/bigtk slot.
    # - [P0] Hold peer reference across crypto_priv/key usage in setkey/getkey/delkey/default_key/encap/decap/enmic/demic.
    # - [P0] Require efrm - frm >= hdrlen + mmie_len in wlan_crypto_is_mmie_valid (buffer underflow).
    # - [P0] Check w < 0 before SET_MGMT_CIPHER and len < n*4+4 in WAPI IE parser.
    # - [P1] Bounds-check keyid < WLAN_CRYPTO_MAXKEYIDX in demic, free leaked key on !tx_ops in delkey,
    #        guard psoc before wlan_psoc_get_lmac_if_txops, and free existing sta_key before overwrite.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/cmn_services/crypto/src/wlan_crypto_global_api.c",
        "/* COS17_R3_UMAC_CRYPTO_FIX */",
        "wlan_crypto_global_api.c fix peer ref UAFs, OOB keyix/cipher/mmie/wapi/keyid, and leaks",
        [
            # 1) setkey: initialize peer = NULL, validate req_key->type < WLAN_CRYPTO_CIPHER_MAX
            (
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tstruct wlan_objmgr_peer *peer;\n"
                "\tstruct wlan_crypto_key *key = NULL;\n",
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tstruct wlan_objmgr_peer *peer = NULL; /* COS17_R3_UMAC_CRYPTO_FIX */\n"
                "\tstruct wlan_crypto_key *key = NULL;\n",
            ),
            (
                "\tcipher = wlan_crypto_cipher_ops[req_key->type];\n",
                "\tif (req_key->type >= WLAN_CRYPTO_CIPHER_MAX) {\n"
                "\t\tcrypto_err(\"invalid cipher type %d\", req_key->type);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tcipher = wlan_crypto_cipher_ops[req_key->type];\n",
            ),
            # 2) setkey broadcast branch: validate keyix and fix igtk/bigtk NULLing OOB
            (
                "\t\t\tif (!HAS_MCAST_CIPHER(crypto_params, req_key->type)\n"
                "\t\t\t\t&& (req_key->type != WLAN_CRYPTO_CIPHER_WEP)) {\n"
                "\t\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t\t}\n"
                "\t\t\tif (!crypto_priv->key[req_key->keyix]) {\n",
                "\t\t\tif (!HAS_MCAST_CIPHER(crypto_params, req_key->type)\n"
                "\t\t\t\t&& (req_key->type != WLAN_CRYPTO_CIPHER_WEP)) {\n"
                "\t\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t\t}\n"
                "\t\t\tif (req_key->keyix >= WLAN_CRYPTO_MAXKEYIDX) {\n"
                "\t\t\t\tcrypto_err(\"invalid bcast keyid %d\", req_key->keyix);\n"
                "\t\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t\t}\n"
                "\t\t\tif (!crypto_priv->key[req_key->keyix]) {\n",
            ),
            (
                "\t\t\t\tif (IS_MGMT_CIPHER(req_key->type)) {\n"
                "\t\t\t\t\tcrypto_priv->igtk_key[igtk_idx] = NULL;\n"
                "\t\t\t\t\tcrypto_priv->bigtk_key[bigtk_idx]\n"
                "\t\t\t\t\t\t= NULL;\n"
                "\t\t\t\t\tcrypto_priv->igtk_key_type\n"
                "\t\t\t\t\t\t= WLAN_CRYPTO_CIPHER_NONE;\n"
                "\t\t\t\t} else\n"
                "\t\t\t\t\tcrypto_priv->key[req_key->keyix] = NULL;\n",
                "\t\t\t\tif (IS_MGMT_CIPHER(req_key->type)) {\n"
                "\t\t\t\t\tif (is_igtk(req_key->keyix)) {\n"
                "\t\t\t\t\t\tcrypto_priv->igtk_key[igtk_idx] = NULL;\n"
                "\t\t\t\t\t\tcrypto_priv->igtk_key_type =\n"
                "\t\t\t\t\t\t\tWLAN_CRYPTO_CIPHER_NONE;\n"
                "\t\t\t\t\t} else if (is_bigtk(req_key->keyix)) {\n"
                "\t\t\t\t\t\tcrypto_priv->bigtk_key[bigtk_idx] = NULL;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t} else\n"
                "\t\t\t\t\tcrypto_priv->key[req_key->keyix] = NULL;\n",
            ),
            (
                "\t\t\tqdf_mem_copy(macaddr, wlan_peer_get_macaddr(peer),\n"
                "\t\t\t\t    QDF_MAC_ADDR_SIZE);\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t}\n"
                "\t} else {\n",
                "\t\t\tqdf_mem_copy(macaddr, wlan_peer_get_macaddr(peer),\n"
                "\t\t\t\t    QDF_MAC_ADDR_SIZE);\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\tpeer = NULL;\n"
                "\t\t}\n"
                "\t} else {\n",
            ),
            # 3) setkey unicast branch: keep peer ref until exit
            (
                "\t\tqdf_mem_copy(macaddr, req_key->macaddr, QDF_MAC_ADDR_SIZE);\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t\tif (IS_MGMT_CIPHER(req_key->type)) {\n"
                "\t\t\tstruct wlan_crypto_key *crypto_key = NULL;\n"
                "\n"
                "\t\t\tigtk_idx = req_key->keyix - WLAN_CRYPTO_MAXKEYIDX;\n"
                "\t\t\tbigtk_idx = igtk_idx - WLAN_CRYPTO_MAXIGTKKEYIDX;\n"
                "\t\t\tif (!is_igtk(req_key->keyix) &&\n"
                "\t\t\t    !(is_bigtk(req_key->keyix))) {\n"
                "\t\t\t\tcrypto_err(\"igtk/bigtk key invalid keyid %d\",\n"
                "\t\t\t\t\t   req_key->keyix);\n"
                "\t\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t\t}\n"
                "\t\t\tkey = qdf_mem_malloc(sizeof(struct wlan_crypto_key));\n"
                "\t\t\tif (!key)\n"
                "\t\t\t\treturn QDF_STATUS_E_NOMEM;\n",
                "\t\tqdf_mem_copy(macaddr, req_key->macaddr, QDF_MAC_ADDR_SIZE);\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\tstatus = QDF_STATUS_E_INVAL;\n"
                "\t\t\tgoto setkey_out;\n"
                "\t\t}\n"
                "\t\tif (IS_MGMT_CIPHER(req_key->type)) {\n"
                "\t\t\tstruct wlan_crypto_key *crypto_key = NULL;\n"
                "\n"
                "\t\t\tigtk_idx = req_key->keyix - WLAN_CRYPTO_MAXKEYIDX;\n"
                "\t\t\tbigtk_idx = igtk_idx - WLAN_CRYPTO_MAXIGTKKEYIDX;\n"
                "\t\t\tif (!is_igtk(req_key->keyix) &&\n"
                "\t\t\t    !(is_bigtk(req_key->keyix))) {\n"
                "\t\t\t\tcrypto_err(\"igtk/bigtk key invalid keyid %d\",\n"
                "\t\t\t\t\t   req_key->keyix);\n"
                "\t\t\t\tstatus = QDF_STATUS_E_INVAL;\n"
                "\t\t\t\tgoto setkey_out;\n"
                "\t\t\t}\n"
                "\t\t\tkey = qdf_mem_malloc(sizeof(struct wlan_crypto_key));\n"
                "\t\t\tif (!key) {\n"
                "\t\t\t\tstatus = QDF_STATUS_E_NOMEM;\n"
                "\t\t\t\tgoto setkey_out;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t\tif (kid >= WLAN_CRYPTO_MAX_VLANKEYIX) {\n"
                "\t\t\t\tcrypto_err(\"invalid keyid %d\", kid);\n"
                "\t\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t\t}\n"
                "\t\t\tif (!crypto_priv->key[kid]) {\n"
                "\t\t\t\tcrypto_priv->key[kid]\n"
                "\t\t\t\t\t= qdf_mem_malloc(\n"
                "\t\t\t\t\t\tsizeof(struct wlan_crypto_key));\n"
                "\t\t\t\tif (!crypto_priv->key[kid])\n"
                "\t\t\t\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t\t\t}\n",
                "\t\t\tif (kid >= WLAN_CRYPTO_MAX_VLANKEYIX) {\n"
                "\t\t\t\tcrypto_err(\"invalid keyid %d\", kid);\n"
                "\t\t\t\tstatus = QDF_STATUS_E_INVAL;\n"
                "\t\t\t\tgoto setkey_out;\n"
                "\t\t\t}\n"
                "\t\t\tif (!crypto_priv->key[kid]) {\n"
                "\t\t\t\tcrypto_priv->key[kid]\n"
                "\t\t\t\t\t= qdf_mem_malloc(\n"
                "\t\t\t\t\t\tsizeof(struct wlan_crypto_key));\n"
                "\t\t\t\tif (!crypto_priv->key[kid]) {\n"
                "\t\t\t\t\tstatus = QDF_STATUS_E_NOMEM;\n"
                "\t\t\t\t\tgoto setkey_out;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
            ),
            (
                "\ttx_ops = wlan_psoc_get_lmac_if_txops(psoc);\n"
                "\tif (!tx_ops) {\n"
                "\t\tcrypto_err(\"tx_ops is NULL\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\n"
                "\tqdf_mem_copy(key->keyval, req_key->keydata, sizeof(key->keyval));\n"
                "\tkey->valid = 1;\n"
                "\tif ((IS_MGMT_CIPHER(req_key->type))) {\n"
                "\t\tif (HAS_CIPHER_CAP(crypto_params,\n"
                "\t\t\t\t\tWLAN_CRYPTO_CAP_PMF_OFFLOAD) ||\n"
                "\t\t\t\t\tis_bigtk(req_key->keyix)) {\n"
                "\t\t\tif (WLAN_CRYPTO_TX_OPS_SETKEY(tx_ops)) {\n"
                "\t\t\t\tWLAN_CRYPTO_TX_OPS_SETKEY(tx_ops)(vdev,\n"
                "\t\t\t\t\t\tkey, macaddr, req_key->type);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\twlan_crypto_set_mgmtcipher(crypto_params, req_key->type);\n"
                "\t\tstatus = wlan_crypto_set_igtk_key(key);\n"
                "\t\treturn status;\n"
                "\t} else if (IS_FILS_CIPHER(req_key->type)) {\n"
                "\t\t/* Take request key object to FILS setkey */\n"
                "\t\tkey->private = req_key;\n"
                "\t} else {\n"
                "\t\tif (WLAN_CRYPTO_TX_OPS_SETKEY(tx_ops)) {\n"
                "\t\t\tWLAN_CRYPTO_TX_OPS_SETKEY(tx_ops)(vdev, key, macaddr,\n"
                "\t\t\t\t\t\t\t  req_key->type);\n"
                "\t\t}\n"
                "\t}\n"
                "\tstatus = cipher->setkey(key);\n"
                "\n"
                "\tif ((req_key->flags & WLAN_CRYPTO_KEY_DEFAULT) &&\n"
                "\t    (req_key->keyix != WLAN_CRYPTO_KEYIX_NONE) &&\n"
                "\t    (!IS_MGMT_CIPHER(req_key->type))) {\n"
                "\t\t/* default xmit key */\n"
                "\t\twlan_crypto_default_key(vdev,\n"
                "\t\t\t\t\treq_key->macaddr,\n"
                "\t\t\t\t\treq_key->keyix,\n"
                "\t\t\t\t\t!isbcast);\n"
                "\t\t}\n"
                "\n"
                "\treturn status;\n",
                "\ttx_ops = wlan_psoc_get_lmac_if_txops(psoc);\n"
                "\tif (!tx_ops) {\n"
                "\t\tcrypto_err(\"tx_ops is NULL\");\n"
                "\t\tstatus = QDF_STATUS_E_INVAL;\n"
                "\t\tgoto setkey_out;\n"
                "\t}\n"
                "\n"
                "\tqdf_mem_copy(key->keyval, req_key->keydata, sizeof(key->keyval));\n"
                "\tkey->valid = 1;\n"
                "\tif ((IS_MGMT_CIPHER(req_key->type))) {\n"
                "\t\tif (HAS_CIPHER_CAP(crypto_params,\n"
                "\t\t\t\t\tWLAN_CRYPTO_CAP_PMF_OFFLOAD) ||\n"
                "\t\t\t\t\tis_bigtk(req_key->keyix)) {\n"
                "\t\t\tif (WLAN_CRYPTO_TX_OPS_SETKEY(tx_ops)) {\n"
                "\t\t\t\tWLAN_CRYPTO_TX_OPS_SETKEY(tx_ops)(vdev,\n"
                "\t\t\t\t\t\tkey, macaddr, req_key->type);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\twlan_crypto_set_mgmtcipher(crypto_params, req_key->type);\n"
                "\t\tstatus = wlan_crypto_set_igtk_key(key);\n"
                "\t\tgoto setkey_out;\n"
                "\t} else if (IS_FILS_CIPHER(req_key->type)) {\n"
                "\t\t/* Take request key object to FILS setkey */\n"
                "\t\tkey->private = req_key;\n"
                "\t} else {\n"
                "\t\tif (WLAN_CRYPTO_TX_OPS_SETKEY(tx_ops)) {\n"
                "\t\t\tWLAN_CRYPTO_TX_OPS_SETKEY(tx_ops)(vdev, key, macaddr,\n"
                "\t\t\t\t\t\t\t  req_key->type);\n"
                "\t\t}\n"
                "\t}\n"
                "\tstatus = cipher->setkey(key);\n"
                "\n"
                "\tif ((req_key->flags & WLAN_CRYPTO_KEY_DEFAULT) &&\n"
                "\t    (req_key->keyix != WLAN_CRYPTO_KEYIX_NONE) &&\n"
                "\t    (!IS_MGMT_CIPHER(req_key->type))) {\n"
                "\t\t/* default xmit key */\n"
                "\t\twlan_crypto_default_key(vdev,\n"
                "\t\t\t\t\treq_key->macaddr,\n"
                "\t\t\t\t\treq_key->keyix,\n"
                "\t\t\t\t\t!isbcast);\n"
                "\t}\n"
                "\n"
                "setkey_out:\n"
                "\tif (peer)\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\treturn status;\n",
            ),
            # 4) getkey: hold peer ref across key read and fix !tx_ops peer leak
            (
                "\tstruct wlan_crypto_key *key;\n"
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tstruct wlan_lmac_if_tx_ops *tx_ops;\n"
                "\tuint8_t macaddr[QDF_MAC_ADDR_SIZE] =\n"
                "\t\t\t{0xff, 0xff, 0xff, 0xff, 0xff, 0xff};\n",
                "\tstruct wlan_crypto_key *key;\n"
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tstruct wlan_objmgr_peer *peer = NULL;\n"
                "\tstruct wlan_lmac_if_tx_ops *tx_ops;\n"
                "\tuint8_t macaddr[QDF_MAC_ADDR_SIZE] =\n"
                "\t\t\t{0xff, 0xff, 0xff, 0xff, 0xff, 0xff};\n",
            ),
            (
                "\t} else {\n"
                "\t\tstruct wlan_objmgr_peer *peer;\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\t\tpsoc,\n"
                "\t\t\t\t\tpdev_id,\n"
                "\t\t\t\t\tmacaddr,\n"
                "\t\t\t\t\tmac_addr,\n"
                "\t\t\t\t\tWLAN_CRYPTO_ID);\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"peer NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_NOENT;\n"
                "\t\t}\n"
                "\t\tkey = wlan_crypto_peer_getkey(peer, req_key->keyix);\n"
                "\n"
                "\t\ttx_ops = wlan_psoc_get_lmac_if_txops(psoc);\n"
                "\t\tif (!tx_ops) {\n"
                "\t\t\tcrypto_err(\"tx_ops is NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (WLAN_CRYPTO_TX_OPS_GETPN(tx_ops) &&\n"
                "\t\t    (req_key->flags & WLAN_CRYPTO_KEY_GET_PN))\n"
                "\t\t\tWLAN_CRYPTO_TX_OPS_GETPN(tx_ops)(vdev, mac_addr,\n"
                "\t\t\t\t\t\t\t req_key->type);\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\tif (!key)\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n",
                "\t} else {\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\t\tpsoc,\n"
                "\t\t\t\t\tpdev_id,\n"
                "\t\t\t\t\tmacaddr,\n"
                "\t\t\t\t\tmac_addr,\n"
                "\t\t\t\t\tWLAN_CRYPTO_ID);\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"peer NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_NOENT;\n"
                "\t\t}\n"
                "\t\tkey = wlan_crypto_peer_getkey(peer, req_key->keyix);\n"
                "\n"
                "\t\ttx_ops = wlan_psoc_get_lmac_if_txops(psoc);\n"
                "\t\tif (!tx_ops) {\n"
                "\t\t\tcrypto_err(\"tx_ops is NULL\");\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (WLAN_CRYPTO_TX_OPS_GETPN(tx_ops) &&\n"
                "\t\t    (req_key->flags & WLAN_CRYPTO_KEY_GET_PN))\n"
                "\t\t\tWLAN_CRYPTO_TX_OPS_GETPN(tx_ops)(vdev, mac_addr,\n"
                "\t\t\t\t\t\t\t req_key->type);\n"
                "\t\tif (!key) {\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\tif (!cipher_table)\n"
                "\t\t\treturn QDF_STATUS_SUCCESS;\n"
                "\n"
                "\t\treq_key->type = cipher_table->cipher;\n"
                "\t\tif (req_key->type == WLAN_CRYPTO_CIPHER_WAPI_SMS4) {\n"
                "\t\t\tqdf_mem_copy((uint8_t *)(&req_key->txiv),\n"
                "\t\t\t\t\t(uint8_t *)(key->txiv),\n"
                "\t\t\t\t\tsizeof(req_key->txiv));\n"
                "\t\t\tqdf_mem_copy((uint8_t *)(&req_key->recviv),\n"
                "\t\t\t\t\t(uint8_t *)(key->recviv),\n"
                "\t\t\t\t\tsizeof(req_key->recviv));\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
                "\t\tif (!cipher_table) {\n"
                "\t\t\tif (peer)\n"
                "\t\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_SUCCESS;\n"
                "\t\t}\n"
                "\n"
                "\t\treq_key->type = cipher_table->cipher;\n"
                "\t\tif (req_key->type == WLAN_CRYPTO_CIPHER_WAPI_SMS4) {\n"
                "\t\t\tqdf_mem_copy((uint8_t *)(&req_key->txiv),\n"
                "\t\t\t\t\t(uint8_t *)(key->txiv),\n"
                "\t\t\t\t\tsizeof(req_key->txiv));\n"
                "\t\t\tqdf_mem_copy((uint8_t *)(&req_key->recviv),\n"
                "\t\t\t\t\t(uint8_t *)(key->recviv),\n"
                "\t\t\t\t\tsizeof(req_key->recviv));\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (peer)\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
            ),
            # 5) delkey: hold peer ref until key detached and free key even when !tx_ops
            (
                "QDF_STATUS wlan_crypto_delkey(struct wlan_objmgr_vdev *vdev,\n"
                "\t\t\t\tuint8_t *macaddr,\n"
                "\t\t\t\tuint8_t key_idx){\n"
                "\tstruct wlan_crypto_comp_priv *crypto_priv;\n"
                "\tstruct wlan_crypto_params *crypto_params;\n"
                "\tstruct wlan_crypto_key *key;\n"
                "\tstruct wlan_crypto_cipher *cipher_table;\n"
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tstruct wlan_lmac_if_tx_ops *tx_ops;\n"
                "\tuint8_t bssid_mac[QDF_MAC_ADDR_SIZE];\n",
                "QDF_STATUS wlan_crypto_delkey(struct wlan_objmgr_vdev *vdev,\n"
                "\t\t\t\tuint8_t *macaddr,\n"
                "\t\t\t\tuint8_t key_idx){\n"
                "\tstruct wlan_crypto_comp_priv *crypto_priv;\n"
                "\tstruct wlan_crypto_params *crypto_params;\n"
                "\tstruct wlan_crypto_key *key;\n"
                "\tstruct wlan_crypto_cipher *cipher_table;\n"
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tstruct wlan_objmgr_peer *peer = NULL;\n"
                "\tstruct wlan_lmac_if_tx_ops *tx_ops;\n"
                "\tuint8_t bssid_mac[QDF_MAC_ADDR_SIZE];\n",
            ),
            (
                "\t} else {\n"
                "\t\tstruct wlan_objmgr_peer *peer;\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\tpsoc, pdev_id,\n"
                "\t\t\t\tbssid_mac,\n"
                "\t\t\t\tmacaddr,\n"
                "\t\t\t\tWLAN_CRYPTO_ID);\n"
                "\t\tif (!peer) {\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (key_idx >= WLAN_CRYPTO_MAXKEYIDX) {\n"
                "\t\tuint8_t igtk_idx = key_idx - WLAN_CRYPTO_MAXKEYIDX;\n"
                "\t\tuint8_t bigtk_idx = igtk_idx - WLAN_CRYPTO_MAXIGTKKEYIDX;\n"
                "\n"
                "\t\tif (!is_igtk(key_idx) && !(is_bigtk(key_idx))) {\n"
                "\t\t\tcrypto_err(\"igtk/bigtk key invalid keyid %d\", key_idx);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t\tif (is_igtk(key_idx)) {\n"
                "\t\t\tkey = crypto_priv->igtk_key[igtk_idx];\n"
                "\t\t\tcrypto_priv->igtk_key[igtk_idx] = NULL;\n"
                "\t\t} else {\n"
                "\t\t\tkey = crypto_priv->bigtk_key[bigtk_idx];\n"
                "\t\t\tcrypto_priv->bigtk_key[bigtk_idx] = NULL;\n"
                "\t\t}\n"
                "\t\tif (key)\n"
                "\t\t\tkey->valid = 0;\n"
                "\t} else {\n"
                "\t\tkey = crypto_priv->key[key_idx];\n"
                "\t\tcrypto_priv->key[key_idx] = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (!key)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\tif (key->valid) {\n"
                "\t\tcipher_table = (struct wlan_crypto_cipher *)key->cipher_table;\n"
                "\t\tqdf_mem_zero(key->keyval, sizeof(key->keyval));\n"
                "\n"
                "\t\ttx_ops = wlan_psoc_get_lmac_if_txops(psoc);\n"
                "\t\tif (!tx_ops) {\n"
                "\t\t\tcrypto_err(\"tx_ops is NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n",
                "\t} else {\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\tpsoc, pdev_id,\n"
                "\t\t\t\tbssid_mac,\n"
                "\t\t\t\tmacaddr,\n"
                "\t\t\t\tWLAN_CRYPTO_ID);\n"
                "\t\tif (!peer) {\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (key_idx >= WLAN_CRYPTO_MAXKEYIDX) {\n"
                "\t\tuint8_t igtk_idx = key_idx - WLAN_CRYPTO_MAXKEYIDX;\n"
                "\t\tuint8_t bigtk_idx = igtk_idx - WLAN_CRYPTO_MAXIGTKKEYIDX;\n"
                "\n"
                "\t\tif (!is_igtk(key_idx) && !(is_bigtk(key_idx))) {\n"
                "\t\t\tcrypto_err(\"igtk/bigtk key invalid keyid %d\", key_idx);\n"
                "\t\t\tif (peer)\n"
                "\t\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t\tif (is_igtk(key_idx)) {\n"
                "\t\t\tkey = crypto_priv->igtk_key[igtk_idx];\n"
                "\t\t\tcrypto_priv->igtk_key[igtk_idx] = NULL;\n"
                "\t\t} else {\n"
                "\t\t\tkey = crypto_priv->bigtk_key[bigtk_idx];\n"
                "\t\t\tcrypto_priv->bigtk_key[bigtk_idx] = NULL;\n"
                "\t\t}\n"
                "\t\tif (key)\n"
                "\t\t\tkey->valid = 0;\n"
                "\t} else {\n"
                "\t\tkey = crypto_priv->key[key_idx];\n"
                "\t\tcrypto_priv->key[key_idx] = NULL;\n"
                "\t}\n"
                "\tif (peer)\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\tif (!key)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\tif (key->valid) {\n"
                "\t\tcipher_table = (struct wlan_crypto_cipher *)key->cipher_table;\n"
                "\t\tqdf_mem_zero(key->keyval, sizeof(key->keyval));\n"
                "\n"
                "\t\ttx_ops = wlan_psoc_get_lmac_if_txops(psoc);\n"
                "\t\tif (!tx_ops) {\n"
                "\t\t\tcrypto_err(\"tx_ops is NULL\");\n"
                "\t\t\tqdf_mem_zero(key, sizeof(struct wlan_crypto_key));\n"
                "\t\t\tqdf_mem_free(key);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n",
            ),
            # 6) default_key: hold peer ref across key access & def_tx_keyid update
            (
                "QDF_STATUS wlan_crypto_default_key(struct wlan_objmgr_vdev *vdev,\n"
                "\t\t\t\t\tuint8_t *macaddr,\n"
                "\t\t\t\t\tuint8_t key_idx,\n"
                "\t\t\t\t\tbool unicast){\n"
                "\tstruct wlan_crypto_comp_priv *crypto_priv;\n"
                "\tstruct wlan_crypto_params *crypto_params;\n"
                "\tstruct wlan_crypto_key *key;\n"
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tuint8_t bssid_mac[QDF_MAC_ADDR_SIZE];\n",
                "QDF_STATUS wlan_crypto_default_key(struct wlan_objmgr_vdev *vdev,\n"
                "\t\t\t\t\tuint8_t *macaddr,\n"
                "\t\t\t\t\tuint8_t key_idx,\n"
                "\t\t\t\t\tbool unicast){\n"
                "\tstruct wlan_crypto_comp_priv *crypto_priv;\n"
                "\tstruct wlan_crypto_params *crypto_params;\n"
                "\tstruct wlan_crypto_key *key;\n"
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tstruct wlan_objmgr_peer *peer = NULL;\n"
                "\tuint8_t bssid_mac[QDF_MAC_ADDR_SIZE];\n",
            ),
            (
                "\t} else {\n"
                "\t\tstruct wlan_objmgr_peer *peer;\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\tpsoc, pdev_id,\n"
                "\t\t\t\tbssid_mac,\n"
                "\t\t\t\tmacaddr,\n"
                "\t\t\t\tWLAN_CRYPTO_ID);\n"
                "\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"peer NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[key_idx];\n"
                "\t\tif (!key)\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tif (!key->valid)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\tif (wlan_crypto_set_default_key(vdev, key_idx, macaddr) !=\n"
                "\t\t\tQDF_STATUS_SUCCESS)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\tcrypto_priv->def_tx_keyid = key_idx;\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
                "\t} else {\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\tpsoc, pdev_id,\n"
                "\t\t\t\tbssid_mac,\n"
                "\t\t\t\tmacaddr,\n"
                "\t\t\t\tWLAN_CRYPTO_ID);\n"
                "\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"peer NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[key_idx];\n"
                "\t\tif (!key) {\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (!key->valid) {\n"
                "\t\tif (peer)\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\n"
                "\tif (wlan_crypto_set_default_key(vdev, key_idx, macaddr) !=\n"
                "\t\t\tQDF_STATUS_SUCCESS) {\n"
                "\t\tif (peer)\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tcrypto_priv->def_tx_keyid = key_idx;\n"
                "\tif (peer)\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
            ),
            # 7) encap: hold peer ref across cipher_table->encap
            (
                "\tif (peer)\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\tif (qdf_is_macaddr_group((struct qdf_mac_addr *)mac_addr)) {\n"
                "\t\tcrypto_params = wlan_crypto_vdev_get_comp_params(vdev,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[crypto_priv->def_tx_keyid];\n"
                "\t\tif (!key)\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\t} else {\n"
                "\t\tstruct wlan_objmgr_peer *peer;\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(psoc, pdev_id,\n"
                "\t\t\t\t\t\t\t  bssid_mac, mac_addr,\n"
                "\t\t\t\t\t\t\t  WLAN_CRYPTO_ID);\n"
                "\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[crypto_priv->def_tx_keyid];\n"
                "\t\tif (!key)\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tif (opmode == QDF_MONITOR_MODE)\n"
                "\t\thdrlen = ieee80211_hdrsize((uint8_t *)qdf_nbuf_data(wbuf));\n"
                "\telse\n"
                "\t\thdrlen = ieee80211_hdrspace(wlan_vdev_get_pdev(vdev),\n"
                "\t\t\t\t\t    (uint8_t *)qdf_nbuf_data(wbuf));\n"
                "\n"
                "\t/* if tkip, is counter measures enabled, then drop the frame */\n"
                "\tcipher_table = (struct wlan_crypto_cipher *)key->cipher_table;\n"
                "\tstatus = cipher_table->encap(key, wbuf, encapdone,\n"
                "\t\t\t\t     hdrlen);\n"
                "\n"
                "\treturn status;\n",
                "\tif (peer) {\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\tpeer = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (qdf_is_macaddr_group((struct qdf_mac_addr *)mac_addr)) {\n"
                "\t\tcrypto_params = wlan_crypto_vdev_get_comp_params(vdev,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[crypto_priv->def_tx_keyid];\n"
                "\t\tif (!key)\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\t} else {\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(psoc, pdev_id,\n"
                "\t\t\t\t\t\t\t  bssid_mac, mac_addr,\n"
                "\t\t\t\t\t\t\t  WLAN_CRYPTO_ID);\n"
                "\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[crypto_priv->def_tx_keyid];\n"
                "\t\tif (!key) {\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (opmode == QDF_MONITOR_MODE)\n"
                "\t\thdrlen = ieee80211_hdrsize((uint8_t *)qdf_nbuf_data(wbuf));\n"
                "\telse\n"
                "\t\thdrlen = ieee80211_hdrspace(wlan_vdev_get_pdev(vdev),\n"
                "\t\t\t\t\t    (uint8_t *)qdf_nbuf_data(wbuf));\n"
                "\n"
                "\t/* if tkip, is counter measures enabled, then drop the frame */\n"
                "\tcipher_table = (struct wlan_crypto_cipher *)key->cipher_table;\n"
                "\tstatus = cipher_table->encap(key, wbuf, encapdone,\n"
                "\t\t\t\t     hdrlen);\n"
                "\tif (peer)\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\treturn status;\n",
            ),
            # 8) decap: hold peer ref across cipher_table->decap
            (
                "\tif (peer)\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\tif (qdf_is_macaddr_group((struct qdf_mac_addr *)mac_addr)) {\n"
                "\t\tcrypto_params = wlan_crypto_vdev_get_comp_params(vdev,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[keyid];\n"
                "\t\tif (!key)\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\t} else {\n"
                "\t\tstruct wlan_objmgr_peer *peer;\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\t\tpsoc, pdev_id, bssid_mac,\n"
                "\t\t\t\t\tmac_addr, WLAN_CRYPTO_ID);\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"peer NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[keyid];\n"
                "\t\tif (!key)\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\t/* if tkip, is counter measures enabled, then drop the frame */\n"
                "\tcipher_table = (struct wlan_crypto_cipher *)key->cipher_table;\n"
                "\tstatus = cipher_table->decap(key, wbuf, tid, hdrlen);\n"
                "\n"
                "\treturn status;\n",
                "\tif (peer) {\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\tpeer = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (qdf_is_macaddr_group((struct qdf_mac_addr *)mac_addr)) {\n"
                "\t\tcrypto_params = wlan_crypto_vdev_get_comp_params(vdev,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[keyid];\n"
                "\t\tif (!key)\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\t} else {\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\t\tpsoc, pdev_id, bssid_mac,\n"
                "\t\t\t\t\tmac_addr, WLAN_CRYPTO_ID);\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"peer NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[keyid];\n"
                "\t\tif (!key) {\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\t/* if tkip, is counter measures enabled, then drop the frame */\n"
                "\tcipher_table = (struct wlan_crypto_cipher *)key->cipher_table;\n"
                "\tstatus = cipher_table->decap(key, wbuf, tid, hdrlen);\n"
                "\tif (peer)\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\treturn status;\n",
            ),
            # 9) enmic: hold peer ref across cipher_table->enmic
            (
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tuint8_t bssid_mac[QDF_MAC_ADDR_SIZE];\n"
                "\tuint8_t hdrlen;\n"
                "\tenum QDF_OPMODE opmode;\n"
                "\n"
                "\topmode = wlan_vdev_mlme_get_opmode(vdev);\n"
                "\n"
                "\n"
                "\twlan_vdev_obj_lock(vdev);\n",
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tstruct wlan_objmgr_peer *peer = NULL;\n"
                "\tuint8_t bssid_mac[QDF_MAC_ADDR_SIZE];\n"
                "\tuint8_t hdrlen;\n"
                "\tenum QDF_OPMODE opmode;\n"
                "\n"
                "\topmode = wlan_vdev_mlme_get_opmode(vdev);\n"
                "\n"
                "\n"
                "\twlan_vdev_obj_lock(vdev);\n",
            ),
            (
                "\t} else {\n"
                "\t\tstruct wlan_objmgr_peer *peer;\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\t\tpsoc, pdev_id, bssid_mac,\n"
                "\t\t\t\t\tmac_addr, WLAN_CRYPTO_ID);\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[crypto_priv->def_tx_keyid];\n"
                "\t\tif (!key)\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tif (opmode == QDF_MONITOR_MODE)\n"
                "\t\thdrlen = ieee80211_hdrsize((uint8_t *)qdf_nbuf_data(wbuf));\n"
                "\telse\n"
                "\t\thdrlen = ieee80211_hdrspace(wlan_vdev_get_pdev(vdev),\n"
                "\t\t\t\t\t    (uint8_t *)qdf_nbuf_data(wbuf));\n"
                "\n"
                "\t/* if tkip, is counter measures enabled, then drop the frame */\n"
                "\tcipher_table = (struct wlan_crypto_cipher *)key->cipher_table;\n"
                "\tstatus = cipher_table->enmic(key, wbuf, encapdone, hdrlen);\n"
                "\n"
                "\treturn status;\n",
                "\t} else {\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\t\tpsoc, pdev_id, bssid_mac,\n"
                "\t\t\t\t\tmac_addr, WLAN_CRYPTO_ID);\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[crypto_priv->def_tx_keyid];\n"
                "\t\tif (!key) {\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (opmode == QDF_MONITOR_MODE)\n"
                "\t\thdrlen = ieee80211_hdrsize((uint8_t *)qdf_nbuf_data(wbuf));\n"
                "\telse\n"
                "\t\thdrlen = ieee80211_hdrspace(wlan_vdev_get_pdev(vdev),\n"
                "\t\t\t\t\t    (uint8_t *)qdf_nbuf_data(wbuf));\n"
                "\n"
                "\t/* if tkip, is counter measures enabled, then drop the frame */\n"
                "\tcipher_table = (struct wlan_crypto_cipher *)key->cipher_table;\n"
                "\tstatus = cipher_table->enmic(key, wbuf, encapdone, hdrlen);\n"
                "\tif (peer)\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\treturn status;\n",
            ),
            # 10) demic: validate keyid < WLAN_CRYPTO_MAXKEYIDX and hold peer ref across demic
            (
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tuint8_t bssid_mac[QDF_MAC_ADDR_SIZE];\n"
                "\tuint8_t hdrlen;\n"
                "\tenum QDF_OPMODE opmode;\n"
                "\n"
                "\topmode = wlan_vdev_mlme_get_opmode(vdev);\n"
                "\n"
                "\tif (opmode == QDF_MONITOR_MODE)\n",
                "\tstruct wlan_objmgr_psoc *psoc;\n"
                "\tstruct wlan_objmgr_peer *peer = NULL;\n"
                "\tuint8_t bssid_mac[QDF_MAC_ADDR_SIZE];\n"
                "\tuint8_t hdrlen;\n"
                "\tenum QDF_OPMODE opmode;\n"
                "\n"
                "\tif (keyid >= WLAN_CRYPTO_MAXKEYIDX)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\topmode = wlan_vdev_mlme_get_opmode(vdev);\n"
                "\n"
                "\tif (opmode == QDF_MONITOR_MODE)\n",
            ),
            (
                "\t} else {\n"
                "\t\tstruct wlan_objmgr_peer *peer;\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\t\tpsoc, pdev_id, bssid_mac,\n"
                "\t\t\t\t\tmac_addr, WLAN_CRYPTO_ID);\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"peer NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[keyid];\n"
                "\t\tif (!key)\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\t/* if tkip, is counter measures enabled, then drop the frame */\n"
                "\tcipher_table = (struct wlan_crypto_cipher *)key->cipher_table;\n"
                "\tstatus = cipher_table->demic(key, wbuf, tid, hdrlen);\n"
                "\n"
                "\treturn status;\n",
                "\t} else {\n"
                "\t\tuint8_t pdev_id;\n"
                "\n"
                "\t\tpdev_id = wlan_objmgr_pdev_get_pdev_id(\n"
                "\t\t\t\twlan_vdev_get_pdev(vdev));\n"
                "\t\tpeer = wlan_objmgr_get_peer_by_mac_n_vdev(\n"
                "\t\t\t\t\tpsoc, pdev_id, bssid_mac,\n"
                "\t\t\t\t\tmac_addr, WLAN_CRYPTO_ID);\n"
                "\t\tif (!peer) {\n"
                "\t\t\tcrypto_err(\"peer NULL\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tcrypto_params = wlan_crypto_peer_get_comp_params(peer,\n"
                "\t\t\t\t\t\t\t\t&crypto_priv);\n"
                "\n"
                "\t\tif (!crypto_priv) {\n"
                "\t\t\tcrypto_err(\"crypto_priv NULL\");\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tkey = crypto_priv->key[keyid];\n"
                "\t\tif (!key) {\n"
                "\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\t/* if tkip, is counter measures enabled, then drop the frame */\n"
                "\tcipher_table = (struct wlan_crypto_cipher *)key->cipher_table;\n"
                "\tstatus = cipher_table->demic(key, wbuf, tid, hdrlen);\n"
                "\tif (peer)\n"
                "\t\twlan_objmgr_peer_release_ref(peer, WLAN_CRYPTO_ID);\n"
                "\n"
                "\treturn status;\n",
            ),
            # 11) wlan_crypto_is_mmie_valid: prevent buffer underflow before frm
            (
                "\tif (mic_len == 8)\n"
                "\t\tmmie = (struct wlan_crypto_mmie *)(efrm - sizeof(*mmie) + 8);\n"
                "\telse\n"
                "\t\tmmie = (struct wlan_crypto_mmie *)(efrm - sizeof(*mmie));\n",
                "\tif (len < hdrlen + (mic_len == 8 ? (sizeof(*mmie) - 8) : sizeof(*mmie))) {\n"
                "\t\tcrypto_err(\"Frame too short for MMIE: %zu\", len);\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\tif (mic_len == 8)\n"
                "\t\tmmie = (struct wlan_crypto_mmie *)(efrm - sizeof(*mmie) + 8);\n"
                "\telse\n"
                "\t\tmmie = (struct wlan_crypto_mmie *)(efrm - sizeof(*mmie));\n",
            ),
            # 12) RSN mgmt cipher: check w < 0 before bitshift
            (
                "\tw = wlan_crypto_rsn_suite_to_cipher(frm);\n"
                "\tfrm += 4, len -= 4;\n"
                "\tSET_MGMT_CIPHER(crypto_params, w);\n",
                "\tw = wlan_crypto_rsn_suite_to_cipher(frm);\n"
                "\tif (w < 0)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\tfrm += 4, len -= 4;\n"
                "\tSET_MGMT_CIPHER(crypto_params, w);\n",
            ),
            # 13) WAPI IE: require 4 bytes for multicast cipher after unicast ciphers
            (
                "\t/* unicast ciphers */\n"
                "\tn = LE_READ_2(frm);\n"
                "\tfrm += 2, len -= 2;\n"
                "\tif (len < n*4+2)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\tfor (; n > 0; n--) {\n"
                "\t\tw = wlan_crypto_wapi_suite_to_cipher(frm);\n",
                "\t/* unicast ciphers */\n"
                "\tn = LE_READ_2(frm);\n"
                "\tfrm += 2, len -= 2;\n"
                "\tif (len < n * 4 + 4)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\n"
                "\tfor (; n > 0; n--) {\n"
                "\t\tw = wlan_crypto_wapi_suite_to_cipher(frm);\n",
            ),
            # 14) WEP peer key copy: avoid peer ref leak on !tx_ops and free old sta_key
            (
                "\t\t\tif (cipher_table->cipher == WLAN_CRYPTO_CIPHER_WEP) {\n"
                "\t\t\t\ttx_ops = wlan_psoc_get_lmac_if_txops(psoc);\n"
                "\t\t\t\tif (!tx_ops) {\n"
                "\t\t\t\t\tcrypto_err(\"tx_ops is NULL\");\n"
                "\t\t\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t\t\t}\n"
                "\n"
                "\t\t\t\tsta_key = qdf_mem_malloc(\n"
                "\t\t\t\t\t\tsizeof(struct wlan_crypto_key));\n"
                "\t\t\t\tif (!sta_key) {\n"
                "\t\t\t\t\tstatus = QDF_STATUS_E_NOMEM;\n"
                "\t\t\t\t\tgoto exit;\n"
                "\t\t\t\t}\n"
                "\n"
                "\t\t\t\tsta_crypto_priv->key[i] = sta_key;\n",
                "\t\t\tif (cipher_table->cipher == WLAN_CRYPTO_CIPHER_WEP) {\n"
                "\t\t\t\ttx_ops = wlan_psoc_get_lmac_if_txops(psoc);\n"
                "\t\t\t\tif (!tx_ops) {\n"
                "\t\t\t\t\tcrypto_err(\"tx_ops is NULL\");\n"
                "\t\t\t\t\tstatus = QDF_STATUS_E_INVAL;\n"
                "\t\t\t\t\tgoto exit;\n"
                "\t\t\t\t}\n"
                "\n"
                "\t\t\t\tsta_key = qdf_mem_malloc(\n"
                "\t\t\t\t\t\tsizeof(struct wlan_crypto_key));\n"
                "\t\t\t\tif (!sta_key) {\n"
                "\t\t\t\t\tstatus = QDF_STATUS_E_NOMEM;\n"
                "\t\t\t\t\tgoto exit;\n"
                "\t\t\t\t}\n"
                "\n"
                "\t\t\t\tif (sta_crypto_priv->key[i])\n"
                "\t\t\t\t\tqdf_mem_free(sta_crypto_priv->key[i]);\n"
                "\t\t\t\tsta_crypto_priv->key[i] = sta_key;\n",
            ),
            # 15) set_key_req: check !psoc before wlan_psoc_get_lmac_if_txops and propagate return status
            (
                "\tpsoc = wlan_vdev_get_psoc(vdev);\n"
                "\n"
                "\ttx_ops = wlan_psoc_get_lmac_if_txops(psoc);\n"
                "\tif (!tx_ops) {\n"
                "\t\tcrypto_err(\"tx_ops is NULL\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tif (psoc && WLAN_CRYPTO_TX_OPS_SET_KEY(tx_ops))\n"
                "\t\tWLAN_CRYPTO_TX_OPS_SET_KEY(tx_ops)(vdev, req, key_type);\n"
                "\telse\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
                "\tpsoc = wlan_vdev_get_psoc(vdev);\n"
                "\tif (!psoc) {\n"
                "\t\tcrypto_err(\"psoc is NULL\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\ttx_ops = wlan_psoc_get_lmac_if_txops(psoc);\n"
                "\tif (!tx_ops || !WLAN_CRYPTO_TX_OPS_SET_KEY(tx_ops)) {\n"
                "\t\tcrypto_err(\"tx_ops is NULL\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\treturn WLAN_CRYPTO_TX_OPS_SET_KEY(tx_ops)(vdev, req, key_type);\n",
            ),
        ],
    )

    # [R3-W4-30] umac/cmn_services/mgmt_txrx/dispatcher/src/wlan_mgmt_txrx_tgt_api.c:
    # - [P0] Validate buflen >= sizeof(struct ieee80211_frame), account for HT-ctrl len in IV checks,
    #        validate action frame category/code bounds, and NULL-check mgmt_txrx_psoc_ctx.
    # - [P1] Bounds-check desc_id < MGMT_DESC_POOL_MAX in tgt_mgmt_txrx_get_peer_from_desc_id.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/cmn_services/mgmt_txrx/dispatcher/src/wlan_mgmt_txrx_tgt_api.c",
        "/* COS17_R3_MGMT_TXRX_RX_BOUNDS_FIX */",
        "wlan_mgmt_txrx_tgt_api.c validate mgmt frame buflen, HT-ctrl IV/action bounds, psoc_ctx, and desc_id",
        [
            (
                "\tdata = (uint8_t *)qdf_nbuf_data(buf);\n"
                "\twh = (struct ieee80211_frame *)data;\n"
                "\tbuflen = qdf_nbuf_len(buf);\n"
                "\n"
                "\t/**\n",
                "\tdata = (uint8_t *)qdf_nbuf_data(buf); /* COS17_R3_MGMT_TXRX_RX_BOUNDS_FIX */\n"
                "\twh = (struct ieee80211_frame *)data;\n"
                "\tbuflen = qdf_nbuf_len(buf);\n"
                "\tif (buflen < sizeof(struct ieee80211_frame)) {\n"
                "\t\tmgmt_txrx_err(\"Short mgmt/ctrl packet len %u\", buflen);\n"
                "\t\tqdf_nbuf_free(buf);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\t/**\n",
            ),
            (
                "\tif (wh->i_fc[1] & IEEE80211_FC1_ORDER) {\n"
                "\t\t/* Adjust the offset taking into consideration HT control field\n"
                "\t\t * length, in the case when peer sends a frame with HT/VHT/HE\n"
                "\t\t * ctrl field in the header(when frame is transmitted in TB\n"
                "\t\t * PPDU format).\n"
                "\t\t */\n"
                "\t\tmpdu_data_ptr += IEEE80211_HT_CTRL_LEN;\n"
                "\t\tlen = IEEE80211_HT_CTRL_LEN;\n"
                "\t\tmgmt_txrx_debug_rl(\"HT control field present!\");\n"
                "\t}\n"
                "\n"
                "\tif ((wh->i_fc[1] & IEEE80211_FC1_WEP) &&\n"
                "\t    !qdf_is_macaddr_group((struct qdf_mac_addr *)wh->i_addr1) &&\n"
                "\t    !qdf_is_macaddr_broadcast((struct qdf_mac_addr *)wh->i_addr1)) {\n"
                "\n"
                "\t\tif (buflen > (sizeof(struct ieee80211_frame) +\n"
                "\t\t\tWLAN_HDR_EXT_IV_LEN))\n"
                "\t\t\tivp = data + sizeof(struct ieee80211_frame) + len;\n"
                "\n"
                "\t\t/* Set mpdu_data_ptr based on EXT IV bit\n"
                "\t\t * if EXT IV bit set, CCMP using PMF 8 bytes of IV is present\n"
                "\t\t * else for WEP using PMF, 4 bytes of IV is present\n"
                "\t\t */\n"
                "\t\tif (ivp && (ivp[WLAN_HDR_IV_LEN] & WLAN_HDR_EXT_IV_BIT)) {\n"
                "\t\t\tif (buflen <= (sizeof(struct ieee80211_frame)\n"
                "\t\t\t\t\t+ IEEE80211_CCMP_HEADERLEN)) {\n"
                "\t\t\t\tqdf_nbuf_free(buf);\n"
                "\t\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t\t}\n"
                "\t\t\tmpdu_data_ptr += IEEE80211_CCMP_HEADERLEN;\n"
                "\t\t} else {\n"
                "\t\t\tif (buflen <= (sizeof(struct ieee80211_frame)\n"
                "\t\t\t\t\t+ WLAN_HDR_EXT_IV_LEN)) {\n"
                "\t\t\t\tqdf_nbuf_free(buf);\n"
                "\t\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t\t}\n"
                "\t\t\tmpdu_data_ptr += WLAN_HDR_EXT_IV_LEN;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (mgmt_type == IEEE80211_FC0_TYPE_MGT) {\n"
                "\t\tfrm_type = mgmt_txrx_get_frm_type(mgmt_subtype, mpdu_data_ptr);\n",
                "\tif (wh->i_fc[1] & IEEE80211_FC1_ORDER) {\n"
                "\t\t/* Adjust the offset taking into consideration HT control field\n"
                "\t\t * length, in the case when peer sends a frame with HT/VHT/HE\n"
                "\t\t * ctrl field in the header(when frame is transmitted in TB\n"
                "\t\t * PPDU format).\n"
                "\t\t */\n"
                "\t\tif (buflen < sizeof(struct ieee80211_frame) +\n"
                "\t\t\t     IEEE80211_HT_CTRL_LEN) {\n"
                "\t\t\tqdf_nbuf_free(buf);\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n"
                "\t\tmpdu_data_ptr += IEEE80211_HT_CTRL_LEN;\n"
                "\t\tlen = IEEE80211_HT_CTRL_LEN;\n"
                "\t\tmgmt_txrx_debug_rl(\"HT control field present!\");\n"
                "\t}\n"
                "\n"
                "\tif ((wh->i_fc[1] & IEEE80211_FC1_WEP) &&\n"
                "\t    !qdf_is_macaddr_group((struct qdf_mac_addr *)wh->i_addr1) &&\n"
                "\t    !qdf_is_macaddr_broadcast((struct qdf_mac_addr *)wh->i_addr1)) {\n"
                "\n"
                "\t\tif (buflen > (sizeof(struct ieee80211_frame) + len +\n"
                "\t\t\tWLAN_HDR_EXT_IV_LEN))\n"
                "\t\t\tivp = data + sizeof(struct ieee80211_frame) + len;\n"
                "\n"
                "\t\t/* Set mpdu_data_ptr based on EXT IV bit\n"
                "\t\t * if EXT IV bit set, CCMP using PMF 8 bytes of IV is present\n"
                "\t\t * else for WEP using PMF, 4 bytes of IV is present\n"
                "\t\t */\n"
                "\t\tif (ivp && (ivp[WLAN_HDR_IV_LEN] & WLAN_HDR_EXT_IV_BIT)) {\n"
                "\t\t\tif (buflen <= (sizeof(struct ieee80211_frame) + len\n"
                "\t\t\t\t\t+ IEEE80211_CCMP_HEADERLEN)) {\n"
                "\t\t\t\tqdf_nbuf_free(buf);\n"
                "\t\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t\t}\n"
                "\t\t\tmpdu_data_ptr += IEEE80211_CCMP_HEADERLEN;\n"
                "\t\t} else {\n"
                "\t\t\tif (buflen <= (sizeof(struct ieee80211_frame) + len\n"
                "\t\t\t\t\t+ WLAN_HDR_EXT_IV_LEN)) {\n"
                "\t\t\t\tqdf_nbuf_free(buf);\n"
                "\t\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t\t}\n"
                "\t\t\tmpdu_data_ptr += WLAN_HDR_EXT_IV_LEN;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (mgmt_type == IEEE80211_FC0_TYPE_MGT) {\n"
                "\t\tif ((mgmt_subtype == MGMT_SUBTYPE_ACTION ||\n"
                "\t\t     mgmt_subtype == MGMT_SUBTYPE_ACTION_NO_ACK) &&\n"
                "\t\t    (size_t)(mpdu_data_ptr - data) + 2 > buflen) {\n"
                "\t\t\tqdf_nbuf_free(buf);\n"
                "\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t}\n"
                "\t\tfrm_type = mgmt_txrx_get_frm_type(mgmt_subtype, mpdu_data_ptr);\n",
            ),
            (
                "\tmgmt_txrx_psoc_ctx = (struct mgmt_txrx_priv_psoc_context *)\n"
                "\t\t\twlan_objmgr_psoc_get_comp_private_obj(psoc,\n"
                "\t\t\t\tWLAN_UMAC_COMP_MGMT_TXRX);\n"
                "\n"
                "\tqdf_spin_lock_bh(&mgmt_txrx_psoc_ctx->mgmt_txrx_psoc_ctx_lock);\n",
                "\tmgmt_txrx_psoc_ctx = (struct mgmt_txrx_priv_psoc_context *)\n"
                "\t\t\twlan_objmgr_psoc_get_comp_private_obj(psoc,\n"
                "\t\t\t\tWLAN_UMAC_COMP_MGMT_TXRX);\n"
                "\tif (!mgmt_txrx_psoc_ctx) {\n"
                "\t\tmgmt_txrx_err(\"mgmt_txrx_psoc_ctx is NULL\");\n"
                "\t\tqdf_nbuf_free(buf);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tqdf_spin_lock_bh(&mgmt_txrx_psoc_ctx->mgmt_txrx_psoc_ctx_lock);\n",
            ),
            (
                "\tmgmt_desc = &mgmt_txrx_pdev_ctx->mgmt_desc_pool.pool[desc_id];\n"
                "\tif (!mgmt_desc || !mgmt_desc->in_use) {\n"
                "\t\tmgmt_txrx_err(\"Mgmt descriptor unavailable for id %d pdev %pK\",\n"
                "\t\t\t\tdesc_id, pdev);\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tpeer = mgmt_desc->peer;\n",
                "\tif (desc_id >= MGMT_DESC_POOL_MAX) {\n"
                "\t\tmgmt_txrx_err(\"Invalid desc_id %u pdev %pK\", desc_id, pdev);\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\tmgmt_desc = &mgmt_txrx_pdev_ctx->mgmt_desc_pool.pool[desc_id];\n"
                "\tif (!mgmt_desc->in_use) {\n"
                "\t\tmgmt_txrx_err(\"Mgmt descriptor unavailable for id %d pdev %pK\",\n"
                "\t\t\t\tdesc_id, pdev);\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tpeer = mgmt_desc->peer;\n",
            ),
        ],
    )

    # [R3-W4-31] umac/cmn_services/serialization/src/wlan_serialization_main.c:
    # - [P0] Fix error_free OOB pdev_q[2] access (free_index < index) and free ser_pdev_obj.
    # - [P1] Init timer_lock BEFORE psoc component attach (destroy on fail) and unregister vdev handlers on deinit.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/cmn_services/serialization/src/wlan_serialization_main.c",
        "/* COS17_R3_SERIALIZATION_MAIN_FIX */",
        "wlan_serialization_main.c fix error_free OOB/leak, timer_lock order, and vdev deinit unregister",
        [
            (
                "\tstatus = wlan_objmgr_psoc_component_obj_attach(\n"
                "\t\t\t\t\tpsoc,\n"
                "\t\t\t\t\tWLAN_UMAC_COMP_SERIALIZATION,\n"
                "\t\t\t\t\tsoc_ser_obj,\n"
                "\t\t\t\t\tQDF_STATUS_SUCCESS);\n"
                "\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\tqdf_mem_free(soc_ser_obj);\n"
                "\t\tser_err(\"Obj attach failed\");\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\twlan_serialization_create_lock(&soc_ser_obj->timer_lock);\n",
                "\twlan_serialization_create_lock(&soc_ser_obj->timer_lock); /* COS17_R3_SERIALIZATION_MAIN_FIX */\n"
                "\tstatus = wlan_objmgr_psoc_component_obj_attach(\n"
                "\t\t\t\t\tpsoc,\n"
                "\t\t\t\t\tWLAN_UMAC_COMP_SERIALIZATION,\n"
                "\t\t\t\t\tsoc_ser_obj,\n"
                "\t\t\t\t\tQDF_STATUS_SUCCESS);\n"
                "\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\twlan_serialization_destroy_lock(&soc_ser_obj->timer_lock);\n"
                "\t\tqdf_mem_free(soc_ser_obj);\n"
                "\t\tser_err(\"Obj attach failed\");\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "error_free:\n"
                "\tfor (free_index = 0; free_index <= index; free_index++) {\n"
                "\t\tpdev_queue = &ser_pdev_obj->pdev_q[free_index];\n"
                "\n"
                "\t\twlan_serialization_destroy_cmd_pool(pdev_queue);\n"
                "\t\tqdf_list_destroy(&pdev_queue->pending_list);\n"
                "\t\tqdf_list_destroy(&pdev_queue->active_list);\n"
                "\t\twlan_serialization_destroy_lock(&pdev_queue->pdev_queue_lock);\n"
                "\t}\n"
                "error:\n",
                "error_free:\n"
                "\tfor (free_index = 0;\n"
                "\t     free_index <= index && free_index < SER_PDEV_QUEUE_COMP_MAX;\n"
                "\t     free_index++) {\n"
                "\t\tpdev_queue = &ser_pdev_obj->pdev_q[free_index];\n"
                "\n"
                "\t\twlan_serialization_destroy_cmd_pool(pdev_queue);\n"
                "\t\tqdf_list_destroy(&pdev_queue->pending_list);\n"
                "\t\tqdf_list_destroy(&pdev_queue->active_list);\n"
                "\t\twlan_serialization_destroy_lock(&pdev_queue->pdev_queue_lock);\n"
                "\t}\n"
                "\tqdf_mem_free(ser_pdev_obj);\n"
                "error:\n",
            ),
            (
                "\tstatus = wlan_objmgr_unregister_pdev_destroy_handler(\n"
                "\t\t\tWLAN_UMAC_COMP_SERIALIZATION,\n"
                "\t\t\twlan_serialization_pdev_destroy_handler,\n"
                "\t\t\tNULL);\n"
                "\n"
                "\tif (status != QDF_STATUS_SUCCESS) {\n"
                "\t\tser_err(\"unreg fail for pdev ser destroy notf:%d\", status);\n"
                "\t\tret_status = QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tser_debug(\"deregistered callbacks with obj mgr successfully\");\n",
                "\tstatus = wlan_objmgr_unregister_pdev_destroy_handler(\n"
                "\t\t\tWLAN_UMAC_COMP_SERIALIZATION,\n"
                "\t\t\twlan_serialization_pdev_destroy_handler,\n"
                "\t\t\tNULL);\n"
                "\n"
                "\tif (status != QDF_STATUS_SUCCESS) {\n"
                "\t\tser_err(\"unreg fail for pdev ser destroy notf:%d\", status);\n"
                "\t\tret_status = QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tstatus = wlan_objmgr_unregister_vdev_create_handler(\n"
                "\t\t\tWLAN_UMAC_COMP_SERIALIZATION,\n"
                "\t\t\twlan_serialization_vdev_create_handler,\n"
                "\t\t\tNULL);\n"
                "\tif (status != QDF_STATUS_SUCCESS) {\n"
                "\t\tser_err(\"unreg fail for vdev ser create notf:%d\", status);\n"
                "\t\tret_status = QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tstatus = wlan_objmgr_unregister_vdev_destroy_handler(\n"
                "\t\t\tWLAN_UMAC_COMP_SERIALIZATION,\n"
                "\t\t\twlan_serialization_vdev_destroy_handler,\n"
                "\t\t\tNULL);\n"
                "\tif (status != QDF_STATUS_SUCCESS) {\n"
                "\t\tser_err(\"unreg fail for vdev ser destroy notf:%d\", status);\n"
                "\t\tret_status = QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tser_debug(\"deregistered callbacks with obj mgr successfully\");\n",
            ),
        ],
    )

    # [R3-W4-32] umac/cmn_services/sm_engine/src/wlan_sm_engine.c:
    # - [P0] Validate target state BEFORE setting in_state_transition = 1 (prevents permanent lockup + QDF_BUG).
    # - [P0] Validate next_state < num_states && next_state < WLAN_SM_ENGINE_MAX_STATES before indexing state_info.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/cmn_services/sm_engine/src/wlan_sm_engine.c",
        "/* COS17_R3_SM_ENGINE_FIX */",
        "wlan_sm_engine.c validate state before in_state_transition=1 and bounds-check parent next_state",
        [
            (
                "\tqdf_atomic_set(&sm->in_state_transition, 1);\n"
                "\n"
                "\twlan_sm_save_history(sm, SM_EVENT_STATE_TRANSITION, sm->cur_state,\n"
                "\t\t\t     state, 0xFF);\n"
                "\n"
                "\tif ((state == WLAN_SM_ENGINE_STATE_NONE) ||\n"
                "\t    (state >= WLAN_SM_ENGINE_MAX_STATES) ||\n"
                "\t    (state >= sm->num_states)) {\n"
                "\t\tsm_engine_err(\n"
                "\t\t\t\"%s: to state %d needs to be a valid state current_state=%d\",\n"
                "\t\t\t\t\tsm->name, cur_state, state);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif ((state == WLAN_SM_ENGINE_STATE_NONE) || /* COS17_R3_SM_ENGINE_FIX */\n"
                "\t    (state >= WLAN_SM_ENGINE_MAX_STATES) ||\n"
                "\t    (state >= sm->num_states)) {\n"
                "\t\tsm_engine_err(\n"
                "\t\t\t\"%s: to state %d needs to be a valid state current_state=%d\",\n"
                "\t\t\t\t\tsm->name, state, cur_state);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tqdf_atomic_set(&sm->in_state_transition, 1);\n"
                "\n"
                "\twlan_sm_save_history(sm, SM_EVENT_STATE_TRANSITION, sm->cur_state,\n"
                "\t\t\t     state, 0xFF);\n",
            ),
            (
                "static QDF_STATUS wlan_sm_validate_state_info(const char *name,\n"
                "\t\t\t\tconst struct wlan_sm_state_info *state_info,\n"
                "\t\t\t\tuint8_t i)\n",
                "static QDF_STATUS wlan_sm_validate_state_info(const char *name,\n"
                "\t\t\t\tconst struct wlan_sm_state_info *state_info,\n"
                "\t\t\t\tuint8_t i, uint8_t num_states)\n",
            ),
            (
                "\t\tnext_state = state_info[state].parent_state;\n"
                "\t\tif (next_state != WLAN_SM_ENGINE_STATE_NONE) {\n"
                "\t\t\tif (!state_info[next_state].has_substates) {\n",
                "\t\tnext_state = state_info[state].parent_state;\n"
                "\t\tif (next_state != WLAN_SM_ENGINE_STATE_NONE) {\n"
                "\t\t\tif (next_state >= num_states ||\n"
                "\t\t\t    next_state >= WLAN_SM_ENGINE_MAX_STATES) {\n"
                "\t\t\t\tsm_engine_err(\"%s: invalid parent state %d of %d\",\n"
                "\t\t\t\t\t      name, next_state, state);\n"
                "\t\t\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t\t\t}\n"
                "\t\t\tif (!state_info[next_state].has_substates) {\n",
            ),
            (
                "\t\tif (wlan_sm_validate_state_info(name, state_info, i) !=\n",
                "\t\tif (wlan_sm_validate_state_info(name, state_info, i, num_states) !=\n",
            ),
        ],
    )

    # [R3-W4-33] umac/cmn_services/utils/src/wlan_utility.c:
    # - Check oui_size > elem_len in addition to oui_size > left so OUI match doesn't cross IE boundary.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/cmn_services/utils/src/wlan_utility.c",
        "/* COS17_R3_WLAN_UTILITY_OUI_FIX */",
        "wlan_utility.c require oui_size <= elem_len before comparing OUI",
        [
            (
                "\t\t\tif (oui_size > left)\n"
                "\t\t\t\treturn NULL;\n"
                "\n"
                "\t\t\tif (qdf_mem_cmp(&ptr[2], oui, oui_size) == 0)\n",
                "\t\t\tif (oui_size > left) /* COS17_R3_WLAN_UTILITY_OUI_FIX */\n"
                "\t\t\t\treturn NULL;\n"
                "\n"
                "\t\t\tif (oui_size <= elem_len &&\n"
                "\t\t\t    qdf_mem_cmp(&ptr[2], oui, oui_size) == 0)\n",
            ),
        ],
    )

    # [R3-W4-34] umac/cfr/{core/src/cfr_common.c, dispatcher/src/wlan_cfr_ucfg_api.c}:
    # - Check dbr_ring_cap != NULL, free pa on !lut_num, unwind lut/pa on OOM or attach failure.
    # - Check cfr_is_rcc_enabled BEFORE incrementing cfr_current_sta_count, only increment on success,
    #   and return negative errno (-EOPNOTSUPP) in int timer getters/setters.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/cfr/core/src/cfr_common.c",
        "/* COS17_R3_CFR_COMMON_FIX */",
        "cfr_common.c guard NULL dbr_ring_cap and unwind pdev_cfr/lut allocations on failure",
        [
            (
                "\tnum_dbr_ring_caps = target_psoc_get_num_dbr_ring_caps(tgt_psoc_info);\n"
                "\tdbr_ring_cap = target_psoc_get_dbr_ring_caps(tgt_psoc_info);\n"
                "\tpdev_id = wlan_objmgr_pdev_get_pdev_id(pdev);\n"
                "\n"
                "\tfor (cap_idx = 0; cap_idx < num_dbr_ring_caps; cap_idx++) {\n",
                "\tnum_dbr_ring_caps = target_psoc_get_num_dbr_ring_caps(tgt_psoc_info); /* COS17_R3_CFR_COMMON_FIX */\n"
                "\tdbr_ring_cap = target_psoc_get_dbr_ring_caps(tgt_psoc_info);\n"
                "\tif (!dbr_ring_cap)\n"
                "\t\treturn num_entries;\n"
                "\tpdev_id = wlan_objmgr_pdev_get_pdev_id(pdev);\n"
                "\n"
                "\tfor (cap_idx = 0; cap_idx < num_dbr_ring_caps; cap_idx++) {\n",
            ),
            (
                "\tif (!pa->lut_num) {\n"
                "\t\tcfr_err(\"lut num is 0\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tpa->lut = (struct look_up_table **)qdf_mem_malloc(pa->lut_num *\n"
                "\t\t\tsizeof(struct look_up_table *));\n"
                "\tif (!pa->lut) {\n"
                "\t\tcfr_err(\"Failed to allocate lut, lut num %d\", pa->lut_num);\n"
                "\t\tqdf_mem_free(pa);\n"
                "\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t}\n"
                "\tfor (idx = 0; idx < pa->lut_num; idx++)\n"
                "\t\tpa->lut[idx] = (struct look_up_table *)qdf_mem_malloc(\n"
                "\t\t\tsizeof(struct look_up_table));\n"
                "\n"
                "\tcfr_wakelock_init(pa);\n"
                "\twlan_objmgr_pdev_component_obj_attach(pdev, WLAN_UMAC_COMP_CFR,\n"
                "\t\t\t\t\t      (void *)pa, QDF_STATUS_SUCCESS);\n",
                "\tif (!pa->lut_num) {\n"
                "\t\tcfr_err(\"lut num is 0\");\n"
                "\t\tqdf_mem_free(pa);\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tpa->lut = (struct look_up_table **)qdf_mem_malloc(pa->lut_num *\n"
                "\t\t\tsizeof(struct look_up_table *));\n"
                "\tif (!pa->lut) {\n"
                "\t\tcfr_err(\"Failed to allocate lut, lut num %d\", pa->lut_num);\n"
                "\t\tqdf_mem_free(pa);\n"
                "\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t}\n"
                "\tfor (idx = 0; idx < pa->lut_num; idx++) {\n"
                "\t\tpa->lut[idx] = (struct look_up_table *)qdf_mem_malloc(\n"
                "\t\t\tsizeof(struct look_up_table));\n"
                "\t\tif (!pa->lut[idx]) {\n"
                "\t\t\twhile (idx--)\n"
                "\t\t\t\tqdf_mem_free(pa->lut[idx]);\n"
                "\t\t\tqdf_mem_free(pa->lut);\n"
                "\t\t\tqdf_mem_free(pa);\n"
                "\t\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tcfr_wakelock_init(pa);\n"
                "\tif (QDF_IS_STATUS_ERROR(\n"
                "\t\t    wlan_objmgr_pdev_component_obj_attach(pdev,\n"
                "\t\t\t\t\t\t\t  WLAN_UMAC_COMP_CFR,\n"
                "\t\t\t\t\t\t\t  (void *)pa,\n"
                "\t\t\t\t\t\t\t  QDF_STATUS_SUCCESS))) {\n"
                "\t\tfor (idx = 0; idx < pa->lut_num; idx++)\n"
                "\t\t\tqdf_mem_free(pa->lut[idx]);\n"
                "\t\tqdf_mem_free(pa->lut);\n"
                "\t\tqdf_mem_free(pa);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/cfr/dispatcher/src/wlan_cfr_ucfg_api.c",
        "/* COS17_R3_CFR_UCFG_FIX */",
        "wlan_cfr_ucfg_api.c fix cfr_current_sta_count accounting/underflow and negative errno returns",
        [
            (
                "\tif (params->period) {\n"
                "\t\tif (pa->cfr_current_sta_count == pa->cfr_max_sta_count) {\n"
                "\t\t\tcfr_err(\"max periodic cfr clients reached\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tif (!(pe->request))\n"
                "\t\t\tpa->cfr_current_sta_count++;\n"
                "\t}\n"
                "\n"
                "\tif (cfr_is_rcc_enabled(pa)) {\n"
                "\t\tcfr_err(\"This is not allowed since RCC is enabled\");\n"
                "\t\tpa->cfr_timer_enable = 0;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tstatus = tgt_cfr_start_capture(pdev, peer, params);\n"
                "\n"
                "\tif (status == 0) {\n"
                "\t\tpe->bandwidth = params->bandwidth;\n"
                "\t\tpe->period = params->period;\n"
                "\t\tpe->capture_method = params->method;\n"
                "\t\tpe->request = PEER_CFR_CAPTURE_ENABLE;\n"
                "\t} else\n"
                "\t\tpa->cfr_current_sta_count--;\n",
                "\tif (cfr_is_rcc_enabled(pa)) { /* COS17_R3_CFR_UCFG_FIX */\n"
                "\t\tcfr_err(\"This is not allowed since RCC is enabled\");\n"
                "\t\tpa->cfr_timer_enable = 0;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (params->period && !pe->request &&\n"
                "\t    pa->cfr_current_sta_count >= pa->cfr_max_sta_count) {\n"
                "\t\tcfr_err(\"max periodic cfr clients reached\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tstatus = tgt_cfr_start_capture(pdev, peer, params);\n"
                "\n"
                "\tif (status == 0) {\n"
                "\t\tif (params->period && !pe->request)\n"
                "\t\t\tpa->cfr_current_sta_count++;\n"
                "\t\tpe->bandwidth = params->bandwidth;\n"
                "\t\tpe->period = params->period;\n"
                "\t\tpe->capture_method = params->method;\n"
                "\t\tpe->request = PEER_CFR_CAPTURE_ENABLE;\n"
                "\t}\n",
            ),
            (
                "int ucfg_cfr_set_timer(struct wlan_objmgr_pdev *pdev, uint32_t value)\n"
                "{\n"
                "\tstruct pdev_cfr *pa;\n"
                "\n"
                "\tif (wlan_cfr_is_feature_disabled(pdev)) {\n"
                "\t\tcfr_err(\"cfr is disabled\");\n"
                "\t\treturn QDF_STATUS_E_NOSUPPORT;\n"
                "\t}\n",
                "int ucfg_cfr_set_timer(struct wlan_objmgr_pdev *pdev, uint32_t value)\n"
                "{\n"
                "\tstruct pdev_cfr *pa;\n"
                "\n"
                "\tif (wlan_cfr_is_feature_disabled(pdev)) {\n"
                "\t\tcfr_err(\"cfr is disabled\");\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\t}\n",
            ),
            (
                "int ucfg_cfr_get_timer(struct wlan_objmgr_pdev *pdev)\n"
                "{\n"
                "\tstruct pdev_cfr *pa;\n"
                "\n"
                "\tif (wlan_cfr_is_feature_disabled(pdev)) {\n"
                "\t\tcfr_err(\"cfr is disabled\");\n"
                "\t\treturn QDF_STATUS_E_NOSUPPORT;\n"
                "\t}\n",
                "int ucfg_cfr_get_timer(struct wlan_objmgr_pdev *pdev)\n"
                "{\n"
                "\tstruct pdev_cfr *pa;\n"
                "\n"
                "\tif (wlan_cfr_is_feature_disabled(pdev)) {\n"
                "\t\tcfr_err(\"cfr is disabled\");\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W4-35] umac/cp_stats/core/src/wlan_cp_stats_obj_mgr_handler.c:
    # - Guard NULL csc->cp_stats_ctx_init when dev_type != WLAN_DEV_OL.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/cp_stats/core/src/wlan_cp_stats_obj_mgr_handler.c",
        "/* COS17_R3_CP_STATS_INIT_NULL_FIX */",
        "wlan_cp_stats_obj_mgr_handler.c guard NULL cp_stats_ctx_init callback",
        [
            (
                "\tif (QDF_STATUS_SUCCESS != csc->cp_stats_ctx_init(csc)) {\n"
                "\t\tcp_stats_err(\"Failed to init global ctx call back handlers\");\n"
                "\t\tgoto wlan_cp_stats_psoc_obj_create_handler_return;\n"
                "\t}\n",
                "\tif (!csc->cp_stats_ctx_init || /* COS17_R3_CP_STATS_INIT_NULL_FIX */\n"
                "\t    QDF_STATUS_SUCCESS != csc->cp_stats_ctx_init(csc)) {\n"
                "\t\tcp_stats_err(\"Failed to init global ctx call back handlers\");\n"
                "\t\tgoto wlan_cp_stats_psoc_obj_create_handler_return;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W4-36] umac/green_ap/{core/src/wlan_green_ap_main.c, dispatcher/src/wlan_green_ap_api.c}:
    # - Return false (not non-zero QDF_STATUS_E_*) in bool predicates.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/green_ap/core/src/wlan_green_ap_main.c",
        "/* COS17_R3_GREEN_AP_BOOL_FIX */",
        "wlan_green_ap_main.c return false instead of QDF_STATUS_E_INVAL in wlan_is_egap_enabled",
        [
            (
                "\tif (!green_ap_ctx) {\n"
                "\t\tgreen_ap_err(\"green ap context passed is NULL\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n",
                "\tif (!green_ap_ctx) { /* COS17_R3_GREEN_AP_BOOL_FIX */\n"
                "\t\tgreen_ap_err(\"green ap context passed is NULL\");\n"
                "\t\treturn false;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/green_ap/dispatcher/src/wlan_green_ap_api.c",
        "/* COS17_R3_GREEN_AP_PS_BOOL_FIX */",
        "wlan_green_ap_api.c return false instead of QDF_STATUS_E_* in wlan_green_ap_is_ps_enabled",
        [
            (
                "bool wlan_green_ap_is_ps_enabled(struct wlan_objmgr_pdev *pdev)\n"
                "{\n"
                "\tstruct wlan_pdev_green_ap_ctx *green_ap_ctx;\n"
                "\n"
                "\tif (!pdev) {\n"
                "\t\tgreen_ap_err(\"pdev context passed is NULL\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\n"
                "\tgreen_ap_ctx = wlan_objmgr_pdev_get_comp_private_obj(\n"
                "\t\t\tpdev, WLAN_UMAC_COMP_GREEN_AP);\n"
                "\tif (!green_ap_ctx) {\n"
                "\t\tgreen_ap_err(\"green ap context obtained is NULL\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n",
                "bool wlan_green_ap_is_ps_enabled(struct wlan_objmgr_pdev *pdev)\n"
                "{\n"
                "\tstruct wlan_pdev_green_ap_ctx *green_ap_ctx;\n"
                "\n"
                "\tif (!pdev) { /* COS17_R3_GREEN_AP_PS_BOOL_FIX */\n"
                "\t\tgreen_ap_err(\"pdev context passed is NULL\");\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tgreen_ap_ctx = wlan_objmgr_pdev_get_comp_private_obj(\n"
                "\t\t\tpdev, WLAN_UMAC_COMP_GREEN_AP);\n"
                "\tif (!green_ap_ctx) {\n"
                "\t\tgreen_ap_err(\"green ap context obtained is NULL\");\n"
                "\t\treturn false;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W4-37] umac/dfs/core/src/misc/{dfs_nol.c, dfs.c, dfs_process_radar_found_ind.c}:
    # - [P0] Cap dfs_get_nol at DFS_CHAN_MAX, allocate >= DFS_CHAN_MAX in dfs_nol_update,
    #        bounds-check pdev_id < WLAN_UMAC_MAX_PDEVS and num_chans/j < DFS_CHAN_MAX,
    #        and guard nol_completed_ms >= nol_timeout_ms unsigned underflow.
    # - [P1] Return QDF_STATUS_E_INVAL in dfs_check_bangradar_sanity, set error = -EINVAL on !dfs,
    #        validate indata/insize for DFS_SET_PRI_MULTIPILER, NULL radar_params after free,
    #        and free previous radar_params before overwriting.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/dfs/core/src/misc/dfs_nol.c",
        "/* COS17_R3_DFS_NOL_BOUNDS_FIX */",
        "dfs_nol.c bound NOL array writes to DFS_CHAN_MAX, validate pdev_id, and guard timeout underflow",
        [
            (
                "\tnol = dfs->dfs_nol;\n"
                "\twhile (nol) {\n"
                "\t\tdfs_nol[*nchan].nol_freq = nol->nol_freq;\n",
                "\tnol = dfs->dfs_nol; /* COS17_R3_DFS_NOL_BOUNDS_FIX */\n"
                "\twhile (nol && *nchan < DFS_CHAN_MAX) {\n"
                "\t\tdfs_nol[*nchan].nol_freq = nol->nol_freq;\n",
            ),
            (
                "\tdfs_nol = (struct dfsreq_nolelem *)qdf_mem_malloc(\n"
                "\t\tsizeof(struct dfsreq_nolelem) * dfs->dfs_nol_count);\n",
                "\tdfs_nol = (struct dfsreq_nolelem *)qdf_mem_malloc(\n"
                "\t\tsizeof(struct dfsreq_nolelem) * DFS_CHAN_MAX);\n",
            ),
            (
                "\tif (!dfs_soc_obj->dfs_psoc_nolinfo)\n"
                "\t\treturn;\n"
                "\n"
                "\tnolinfo = &dfs_soc_obj->dfs_psoc_nolinfo[pdev_id];\n"
                "\t/* Fetch the NOL entries for the DFS object. */\n"
                "\tdfs_getnol(dfs, &tmp_nolinfo);\n"
                "\n"
                "\t/* nolinfo might already have some data. Do not overwrite it */\n"
                "\tnum_chans = nolinfo->dfs_ch_nchans;\n"
                "\tfor (i = 0; i < tmp_nolinfo.dfs_ch_nchans; i++) {\n"
                "\t\t/* Figure out the completed duration of each NOL. */\n"
                "\t\tuint32_t nol_completed_ms = qdf_do_div(\n"
                "\t\t\tqdf_get_monotonic_boottime() -\n"
                "\t\t\ttmp_nolinfo.dfs_nol[i].nol_start_us, 1000);\n"
                "\n"
                "\t\tnolinfo->dfs_nol[num_chans] = tmp_nolinfo.dfs_nol[i];\n"
                "\t\t/* Remember the remaining NOL time in the timeout\n"
                "\t\t * variable.\n"
                "\t\t */\n"
                "\t\tnolinfo->dfs_nol[num_chans++].nol_timeout_ms -=\n"
                "\t\t\tnol_completed_ms;\n"
                "\t}\n",
                "\tif (!dfs_soc_obj->dfs_psoc_nolinfo || pdev_id >= WLAN_UMAC_MAX_PDEVS)\n"
                "\t\treturn;\n"
                "\n"
                "\tnolinfo = &dfs_soc_obj->dfs_psoc_nolinfo[pdev_id];\n"
                "\t/* Fetch the NOL entries for the DFS object. */\n"
                "\tdfs_getnol(dfs, &tmp_nolinfo);\n"
                "\n"
                "\t/* nolinfo might already have some data. Do not overwrite it */\n"
                "\tnum_chans = nolinfo->dfs_ch_nchans;\n"
                "\tfor (i = 0;\n"
                "\t     i < tmp_nolinfo.dfs_ch_nchans && i < DFS_CHAN_MAX &&\n"
                "\t     num_chans < DFS_CHAN_MAX; i++) {\n"
                "\t\t/* Figure out the completed duration of each NOL. */\n"
                "\t\tuint32_t nol_completed_ms = qdf_do_div(\n"
                "\t\t\tqdf_get_monotonic_boottime() -\n"
                "\t\t\ttmp_nolinfo.dfs_nol[i].nol_start_us, 1000);\n"
                "\n"
                "\t\tif (nol_completed_ms >= tmp_nolinfo.dfs_nol[i].nol_timeout_ms)\n"
                "\t\t\tcontinue;\n"
                "\t\tnolinfo->dfs_nol[num_chans] = tmp_nolinfo.dfs_nol[i];\n"
                "\t\t/* Remember the remaining NOL time in the timeout\n"
                "\t\t * variable.\n"
                "\t\t */\n"
                "\t\tnolinfo->dfs_nol[num_chans++].nol_timeout_ms -=\n"
                "\t\t\tnol_completed_ms;\n"
                "\t}\n",
            ),
            (
                "\tif (!dfs_soc_obj->dfs_psoc_nolinfo)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!dfs_soc_obj->dfs_psoc_nolinfo[pdev_id].dfs_ch_nchans)\n"
                "\t\treturn;\n"
                "\n"
                "\tnol = &dfs_soc_obj->dfs_psoc_nolinfo[pdev_id];\n"
                "\n"
                "\tfor (i = 0; i < nol->dfs_ch_nchans; i++) {\n",
                "\tif (!dfs_soc_obj->dfs_psoc_nolinfo || pdev_id >= WLAN_UMAC_MAX_PDEVS)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!dfs_soc_obj->dfs_psoc_nolinfo[pdev_id].dfs_ch_nchans)\n"
                "\t\treturn;\n"
                "\n"
                "\tnol = &dfs_soc_obj->dfs_psoc_nolinfo[pdev_id];\n"
                "\n"
                "\tfor (i = 0; i < nol->dfs_ch_nchans && i < DFS_CHAN_MAX && j < DFS_CHAN_MAX; i++) {\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/dfs/core/src/misc/dfs.c",
        "/* COS17_R3_DFS_MISC_FIX */",
        "dfs.c fix bangradar QDF_STATUS returns, !dfs error code, PRI indata check, and NULL radar_params",
        [
            (
                "\tif (!bangradar_params) {\n"
                "\t\tdfs_debug(dfs, WLAN_DEBUG_DFS_ALWAYS,\n"
                "\t\t\t  \"bangradar params is NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (dfs_is_true_160mhz_supported(dfs)) {\n"
                "\t\tif (abs(bangradar_params->freq_offset) >\n"
                "\t\t    FREQ_OFFSET_BOUNDARY_FOR_160MHZ) {\n"
                "\t\t\tdfs_debug(dfs, WLAN_DEBUG_DFS_ALWAYS,\n"
                "\t\t\t\t  \"Frequency Offset out of bound\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t} else if (abs(bangradar_params->freq_offset) >\n"
                "\t\t   FREQ_OFFSET_BOUNDARY_FOR_80MHZ) {\n"
                "\t\tdfs_debug(dfs, WLAN_DEBUG_DFS_ALWAYS,\n"
                "\t\t\t  \"Frequency Offset out of bound\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (bangradar_params->seg_id > SEG_ID_SECONDARY) {\n"
                "\t\tdfs_debug(dfs, WLAN_DEBUG_DFS_ALWAYS, \"Invalid segment ID\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif ((bangradar_params->detector_id > dfs_get_agile_detector_id(dfs)) ||\n"
                "\t    ((bangradar_params->detector_id ==\n"
                "\t      dfs_get_agile_detector_id(dfs)) &&\n"
                "\t      !dfs->dfs_is_offload_enabled)) {\n"
                "\t\tdfs_debug(dfs, WLAN_DEBUG_DFS_ALWAYS, \"Invalid detector ID\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!bangradar_params) { /* COS17_R3_DFS_MISC_FIX */\n"
                "\t\tdfs_debug(dfs, WLAN_DEBUG_DFS_ALWAYS,\n"
                "\t\t\t  \"bangradar params is NULL\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tif (dfs_is_true_160mhz_supported(dfs)) {\n"
                "\t\tif (abs(bangradar_params->freq_offset) >\n"
                "\t\t    FREQ_OFFSET_BOUNDARY_FOR_160MHZ) {\n"
                "\t\t\tdfs_debug(dfs, WLAN_DEBUG_DFS_ALWAYS,\n"
                "\t\t\t\t  \"Frequency Offset out of bound\");\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t} else if (abs(bangradar_params->freq_offset) >\n"
                "\t\t   FREQ_OFFSET_BOUNDARY_FOR_80MHZ) {\n"
                "\t\tdfs_debug(dfs, WLAN_DEBUG_DFS_ALWAYS,\n"
                "\t\t\t  \"Frequency Offset out of bound\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tif (bangradar_params->seg_id > SEG_ID_SECONDARY) {\n"
                "\t\tdfs_debug(dfs, WLAN_DEBUG_DFS_ALWAYS, \"Invalid segment ID\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\tif ((bangradar_params->detector_id > dfs_get_agile_detector_id(dfs)) ||\n"
                "\t    ((bangradar_params->detector_id ==\n"
                "\t      dfs_get_agile_detector_id(dfs)) &&\n"
                "\t      !dfs->dfs_is_offload_enabled)) {\n"
                "\t\tdfs_debug(dfs, WLAN_DEBUG_DFS_ALWAYS, \"Invalid detector ID\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (!dfs) {\n"
                "\t\tdfs_err(NULL, WLAN_DEBUG_DFS_ALWAYS,  \"dfs is NULL\");\n"
                "\t\tgoto bad;\n"
                "\t}\n",
                "\tif (!dfs) {\n"
                "\t\tdfs_err(NULL, WLAN_DEBUG_DFS_ALWAYS,  \"dfs is NULL\");\n"
                "\t\terror = -EINVAL;\n"
                "\t\tgoto bad;\n"
                "\t}\n",
            ),
            (
                "\tcase DFS_SET_PRI_MULTIPILER:\n"
                "\t\tdfs->dfs_pri_multiplier = *(int *)indata;\n",
                "\tcase DFS_SET_PRI_MULTIPILER:\n"
                "\t\tif (insize < sizeof(int) || !indata) {\n"
                "\t\t\terror = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tdfs->dfs_pri_multiplier = *(int *)indata;\n",
            ),
            (
                "\t\tdfs_process_radar_ind(dfs, dfs->dfs_defer_params.radar_params);\n"
                "\t\tqdf_mem_free(dfs->dfs_defer_params.radar_params);\n"
                "\t\tdfs->dfs_defer_params.is_radar_detected = false;\n",
                "\t\tdfs_process_radar_ind(dfs, dfs->dfs_defer_params.radar_params);\n"
                "\t\tqdf_mem_free(dfs->dfs_defer_params.radar_params);\n"
                "\t\tdfs->dfs_defer_params.radar_params = NULL;\n"
                "\t\tdfs->dfs_defer_params.is_radar_detected = false;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/dfs/core/src/misc/dfs_process_radar_found_ind.c",
        "/* COS17_R3_DFS_RADAR_LEAK_FIX */",
        "dfs_process_radar_found_ind.c free prior deferred radar_params before overwrite",
        [
            (
                "\tqdf_mem_copy(radar_params, radar_found, sizeof(*radar_params));\n"
                "\tdfs->dfs_defer_params.radar_params = radar_params;\n",
                "\tqdf_mem_copy(radar_params, radar_found, sizeof(*radar_params)); /* COS17_R3_DFS_RADAR_LEAK_FIX */\n"
                "\tif (dfs->dfs_defer_params.radar_params)\n"
                "\t\tqdf_mem_free(dfs->dfs_defer_params.radar_params);\n"
                "\tdfs->dfs_defer_params.radar_params = radar_params;\n",
            ),
        ],
    )

    # [R3-W4-38] umac/mlme/vdev_mgr/{core/src/vdev_mgr_ops.c, dispatcher/src/wlan_vdev_mgr_tgt_if_tx_api.c}:
    # - Zero-init stack dfs_reg before wlan_reg_get_dfs_region.
    # - Propagate peer_flush_tids_send return status instead of returning QDF_STATUS_SUCCESS.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/mlme/vdev_mgr/core/src/vdev_mgr_ops.c",
        "/* COS17_R3_VDEV_MGR_DFS_REG_INIT_FIX */",
        "vdev_mgr_ops.c zero-init stack dfs_reg",
        [
            (
                "\tstruct wlan_channel *des_chan;\n"
                "\tuint32_t dfs_reg;\n",
                "\tstruct wlan_channel *des_chan;\n"
                "\tuint32_t dfs_reg = 0; /* COS17_R3_VDEV_MGR_DFS_REG_INIT_FIX */\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/umac/mlme/vdev_mgr/dispatcher/src/wlan_vdev_mgr_tgt_if_tx_api.c",
        "/* COS17_R3_VDEV_MGR_FLUSH_TIDS_RET_FIX */",
        "wlan_vdev_mgr_tgt_if_tx_api.c return peer_flush_tids_send status instead of hardcoded SUCCESS",
        [
            (
                "\tstatus = txops->peer_flush_tids_send(vdev, param);\n"
                "\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\tmlme_err(\"VDEV_%d: Tx Ops Error : %d\", vdev_id, status);\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n",
                "\tstatus = txops->peer_flush_tids_send(vdev, param); /* COS17_R3_VDEV_MGR_FLUSH_TIDS_RET_FIX */\n"
                "\tif (QDF_IS_STATUS_ERROR(status))\n"
                "\t\tmlme_err(\"VDEV_%d: Tx Ops Error : %d\", vdev_id, status);\n"
                "\n"
                "\treturn status;\n",
            ),
        ],
    )
