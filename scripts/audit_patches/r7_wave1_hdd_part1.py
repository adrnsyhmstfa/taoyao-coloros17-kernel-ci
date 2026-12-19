"""Round 7 Wave 1 deep semantic audit fixes — qcacld-3.0 core/hdd/ Part 1 (43 .o, 33 files fixed)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 7 Wave 1 fixes across qcacld-3.0 core/hdd/ Part 1."""

    # 1. wlan_hdd_active_tos.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_active_tos.c",
        "COS17_R7_W1_ACTIVE_TOS_FIX",
        "wlan_hdd_active_tos.c: return -EINVAL on validation failures instead of 0",
        [
            (
                """\tif (!tb[QCA_WLAN_VENDOR_ATTR_ACTIVE_TOS]) {
\t\thdd_err("attr tos failed");
\t\tgoto fail;
\t}

\ttos = nla_get_u8(tb[QCA_WLAN_VENDOR_ATTR_ACTIVE_TOS]);
\tif (tos >= QCA_WLAN_AC_ALL) {
\t\thdd_err("tos value %d exceeded Max value %d",
\t\t\ttos, QCA_WLAN_AC_ALL);
\t\tgoto fail;
\t}
\thdd_debug("tos %d", tos);

\tif (!tb[QCA_WLAN_VENDOR_ATTR_ACTIVE_TOS_START]) {
\t\thdd_err("attr tos active failed");
\t\tgoto fail;
\t}""",
                """\t/* COS17_R7_W1_ACTIVE_TOS_FIX */
\tif (!tb[QCA_WLAN_VENDOR_ATTR_ACTIVE_TOS]) {
\t\thdd_err("attr tos failed");
\t\tret = -EINVAL;
\t\tgoto fail;
\t}

\ttos = nla_get_u8(tb[QCA_WLAN_VENDOR_ATTR_ACTIVE_TOS]);
\tif (tos >= QCA_WLAN_AC_ALL) {
\t\thdd_err("tos value %d exceeded Max value %d",
\t\t\ttos, QCA_WLAN_AC_ALL);
\t\tret = -EINVAL;
\t\tgoto fail;
\t}
\thdd_debug("tos %d", tos);

\tif (!tb[QCA_WLAN_VENDOR_ATTR_ACTIVE_TOS_START]) {
\t\thdd_err("attr tos active failed");
\t\tret = -EINVAL;
\t\tgoto fail;
\t}""",
            ),
        ],
    )

    # 2. wlan_hdd_apf.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_apf.c",
        "COS17_R7_W1_HDD_APF_FIX",
        "wlan_hdd_apf.c: fix APF read_memory timeout UAF via context->lock, cap read length, guard NULL data",
        [
            (
                """\tif (!request) {
\t\thdd_err("Obsolete request");
\t\treturn;
\t}

\tpriv = osif_request_priv(request);
\tpriv->apf_get_offload = *data;
\tosif_request_complete(request);""",
                """\t/* COS17_R7_W1_HDD_APF_FIX */
\tif (!request) {
\t\thdd_err("Obsolete request");
\t\treturn;
\t}

\tif (!data) {
\t\thdd_err("APF capabilities data is NULL");
\t\tosif_request_put(request);
\t\treturn;
\t}

\tpriv = osif_request_priv(request);
\tpriv->apf_get_offload = *data;
\tosif_request_complete(request);""",
            ),
            (
                """\tcontext = &adapter->apf_context;

\tif (context->magic != APF_CONTEXT_MAGIC) {
\t\t/* The caller presumably timed out, nothing to do */
\t\thdd_err("Caller timed out or corrupt magic, simply return");
\t\treturn;
\t}

\tif (evt->offset <  context->offset) {
\t\thdd_err("Offset in read event(%d) smaller than offset in request(%d)!",
\t\t\t\t\tevt->offset, context->offset);
\t\treturn;
\t}

\t/*
\t * offset in the event is relative to the APF work memory.
\t * Calculate the packet offset, which gives us the relative
\t * location in the buffer to start copy into.
\t */
\tpkt_offset = evt->offset - context->offset;

\tif ((pkt_offset > context->buf_len) ||
\t    (context->buf_len - pkt_offset < evt->length)) {
\t\thdd_err("Read chunk exceeding allocated space");
\t\treturn;
\t}
\tbuf_ptr = context->buf + pkt_offset;

\tqdf_mem_copy(buf_ptr, evt->data, evt->length);

\tif (!evt->more_data) {
\t\t/* Release the caller after last event, clear magic */
\t\tcontext->magic = 0;
\t\tqdf_event_set(&context->qdf_apf_event);
\t}""",
                """\tcontext = &adapter->apf_context;

\tqdf_spin_lock(&context->lock);
\tif (context->magic != APF_CONTEXT_MAGIC || !context->buf) {
\t\t/* The caller presumably timed out, nothing to do */
\t\tqdf_spin_unlock(&context->lock);
\t\thdd_err("Caller timed out or corrupt magic, simply return");
\t\treturn;
\t}

\tif (evt->offset <  context->offset) {
\t\tqdf_spin_unlock(&context->lock);
\t\thdd_err("Offset in read event(%d) smaller than offset in request(%d)!",
\t\t\t\t\tevt->offset, context->offset);
\t\treturn;
\t}

\t/*
\t * offset in the event is relative to the APF work memory.
\t * Calculate the packet offset, which gives us the relative
\t * location in the buffer to start copy into.
\t */
\tpkt_offset = evt->offset - context->offset;

\tif ((pkt_offset > context->buf_len) ||
\t    (context->buf_len - pkt_offset < evt->length) ||
\t    (evt->length && !evt->data)) {
\t\tqdf_spin_unlock(&context->lock);
\t\thdd_err("Read chunk exceeding allocated space");
\t\treturn;
\t}
\tbuf_ptr = context->buf + pkt_offset;

\tif (evt->length)
\t\tqdf_mem_copy(buf_ptr, evt->data, evt->length);

\tif (!evt->more_data) {
\t\t/* Release the caller after last event, clear magic */
\t\tcontext->magic = 0;
\t\tqdf_event_set(&context->qdf_apf_event);
\t}
\tqdf_spin_unlock(&context->lock);""",
            ),
            (
                """\tread_mem_params.length = nla_get_u32(tb[APF_PACKET_SIZE]);
\tif (!read_mem_params.length) {
\t\thdd_err("apf read length cannot be zero!");
\t\treturn -EINVAL;
\t}
\tbufptr = qdf_mem_malloc(read_mem_params.length);
\tif (!bufptr)
\t\treturn -ENOMEM;

\tqdf_event_reset(&context->qdf_apf_event);
\tcontext->offset = read_mem_params.addr_offset;

\tcontext->buf = bufptr;
\tcontext->buf_len = read_mem_params.length;
\tcontext->magic = APF_CONTEXT_MAGIC;

\tstatus = sme_apf_read_work_memory(mac_handle, &read_mem_params,
\t\t\t\t\t  hdd_apf_read_memory_callback);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Unable to post sme APF read memory message (status-%d)",
\t\t\t\tstatus);
\t\tret = -EINVAL;
\t\tgoto fail;
\t}

\t/* request was sent -- wait for the response */
\tstatus = qdf_wait_for_event_completion(&context->qdf_apf_event,
\t\t\t\t\t       WLAN_WAIT_TIME_APF_READ_MEM);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Target response timed out");
\t\tcontext->magic = 0;
\t\tret = -ETIMEDOUT;
\t\tgoto fail;
\t}""",
                """\tread_mem_params.length = nla_get_u32(tb[APF_PACKET_SIZE]);
\tif (!read_mem_params.length ||
\t    read_mem_params.length > MAX_APF_MEMORY_LEN - read_mem_params.addr_offset) {
\t\thdd_err("Invalid apf read length %u (offset %u)",
\t\t\tread_mem_params.length, read_mem_params.addr_offset);
\t\treturn -EINVAL;
\t}
\tbufptr = qdf_mem_malloc(read_mem_params.length);
\tif (!bufptr)
\t\treturn -ENOMEM;

\tqdf_event_reset(&context->qdf_apf_event);
\tqdf_spin_lock(&context->lock);
\tcontext->offset = read_mem_params.addr_offset;

\tcontext->buf = bufptr;
\tcontext->buf_len = read_mem_params.length;
\tcontext->magic = APF_CONTEXT_MAGIC;
\tqdf_spin_unlock(&context->lock);

\tstatus = sme_apf_read_work_memory(mac_handle, &read_mem_params,
\t\t\t\t\t  hdd_apf_read_memory_callback);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Unable to post sme APF read memory message (status-%d)",
\t\t\t\tstatus);
\t\tret = -EINVAL;
\t\tgoto fail;
\t}

\t/* request was sent -- wait for the response */
\tstatus = qdf_wait_for_event_completion(&context->qdf_apf_event,
\t\t\t\t\t       WLAN_WAIT_TIME_APF_READ_MEM);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Target response timed out");
\t\tret = -ETIMEDOUT;
\t\tgoto fail;
\t}""",
            ),
            (
                """fail:
\tif (context->buf) {
\t\tqdf_mem_free(context->buf);
\t\tcontext->buf = NULL;
\t}

\treturn ret;""",
                """fail:
\tqdf_spin_lock(&context->lock);
\tcontext->magic = 0;
\tbufptr = context->buf;
\tcontext->buf = NULL;
\tcontext->buf_len = 0;
\tqdf_spin_unlock(&context->lock);
\tif (bufptr)
\t\tqdf_mem_free(bufptr);

\treturn ret;""",
            ),
        ],
    )

    # 3. wlan_hdd_assoc.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_assoc.c",
        "COS17_R7_W1_HDD_ASSOC_FIX",
        "wlan_hdd_assoc.c: fix assoc/reassoc heap overflow, beacon IE underflow, ESE stack overflow & infinite loop",
        [
            (
                """\tif (roam_info->nAssocRspLength < ASSOC_RSP_IES_OFFSET) {
\t\thdd_debug("Invalid assoc rsp length %d",
\t\t\t  roam_info->nAssocRspLength);
\t\treturn;
\t}

\tassoc_rsp =
\t\t(u8 *) (roam_info->pbFrames + roam_info->nBeaconLength +
\t\t\troam_info->nAssocReqLength);
\tif (!assoc_rsp) {
\t\thdd_debug("AssocReq or AssocRsp is NULL");
\t\treturn;
\t}""",
                """\t/* COS17_R7_W1_HDD_ASSOC_FIX */
\tif (!roam_info->pbFrames ||
\t    roam_info->nAssocRspLength < ASSOC_RSP_IES_OFFSET) {
\t\thdd_debug("Invalid assoc rsp length %d",
\t\t\t  roam_info->nAssocRspLength);
\t\treturn;
\t}

\tassoc_rsp =
\t\t(u8 *) (roam_info->pbFrames + roam_info->nBeaconLength +
\t\t\troam_info->nAssocReqLength);""",
            ),
            (
                """\tif (0 == roam_info->nBeaconLength) {
\t\thdd_debug("beacon frame length is 0");
\t\treturn;
\t}
\tbeacon_ies = (u8 *) (roam_info->pbFrames + BEACON_FRAME_IES_OFFSET);
\tif (!beacon_ies) {
\t\thdd_warn("Beacon IEs is NULL");
\t\treturn;
\t}""",
                """\tif (!roam_info->pbFrames ||
\t    roam_info->nBeaconLength <= BEACON_FRAME_IES_OFFSET) {
\t\thdd_debug("Invalid beacon frame length %d",
\t\t\t  roam_info->nBeaconLength);
\t\treturn;
\t}
\tbeacon_ies = (u8 *) (roam_info->pbFrames + BEACON_FRAME_IES_OFFSET);""",
            ),
            (
                """\tuint8_t *rsp_rsn_ie = qdf_mem_malloc(IW_GENERIC_IE_MAX);
\tuint8_t *assoc_req_ies = qdf_mem_malloc(IW_GENERIC_IE_MAX);""",
                """\tuint8_t *rsp_rsn_ie = qdf_mem_malloc(IW_GENERIC_IE_MAX);
\tuint8_t *assoc_req_ies = NULL;""",
            ),
            (
                """\tif (!rsp_rsn_ie) {
\t\thdd_err("Unable to allocate RSN IE");
\t\tgoto done;
\t}

\tif (!assoc_req_ies) {
\t\thdd_err("Unable to allocate Assoc Req IE");
\t\tgoto done;
\t}

\tif (!roam_info || !roam_info->bss_desc) {
\t\thdd_err("Invalid CSR roam info");
\t\tgoto done;
\t}

\tif (roam_info->nAssocRspLength < ASSOC_RSP_IES_OFFSET) {
\t\thdd_err("Invalid assoc rsp length %d",
\t\t\troam_info->nAssocRspLength);
\t\tgoto done;
\t}

\tassoc_rsp =
\t\t(u8 *) (roam_info->pbFrames + roam_info->nBeaconLength +
\t\t\troam_info->nAssocReqLength);
\tif (!assoc_rsp)
\t\tgoto done;""",
                """\tif (!rsp_rsn_ie) {
\t\thdd_err("Unable to allocate RSN IE");
\t\tgoto done;
\t}

\tif (!roam_info || !roam_info->bss_desc || !roam_info->pbFrames) {
\t\thdd_err("Invalid CSR roam info");
\t\tgoto done;
\t}

\tassoc_req_ies = qdf_mem_malloc(QDF_MAX(roam_info->nAssocReqLength,
\t\t\t\t\t       (uint32_t)IW_GENERIC_IE_MAX));
\tif (!assoc_req_ies) {
\t\thdd_err("Unable to allocate Assoc Req IE");
\t\tgoto done;
\t}

\tif (roam_info->nAssocRspLength < ASSOC_RSP_IES_OFFSET) {
\t\thdd_err("Invalid assoc rsp length %d",
\t\t\troam_info->nAssocRspLength);
\t\tgoto done;
\t}

\tassoc_rsp =
\t\t(u8 *) (roam_info->pbFrames + roam_info->nBeaconLength +
\t\t\troam_info->nAssocReqLength);""",
            ),
            (
                """\tbuf_ptr = buf_ssid_ie;
\t*buf_ptr = WLAN_ELEMID_SSID;
\tbuf_ptr++;
\t*buf_ptr = roam_profile.SSID.length; /*len of ssid*/
\tbuf_ptr++;
\tqdf_mem_copy(buf_ptr, &roam_profile.SSID.ssId[0],
\t\t\troam_profile.SSID.length);
\tssid_ie_len = 2 + roam_profile.SSID.length;
\tfinal_req_ie = qdf_mem_malloc(IW_GENERIC_IE_MAX);
\tif (!final_req_ie) {
\t\tif (bss)
\t\t\tcfg80211_put_bss(adapter->wdev.wiphy, bss);
\t\tgoto done;
\t}
\tbuf_ptr = final_req_ie;
\tqdf_mem_copy(buf_ptr, buf_ssid_ie, ssid_ie_len);
\tbuf_ptr += ssid_ie_len;
\tqdf_mem_copy(buf_ptr, reqRsnIe, reqRsnLength);
\tqdf_mem_copy(rsp_rsn_ie, assoc_rsp, len);
\tqdf_mem_zero(final_req_ie + (ssid_ie_len + reqRsnLength),
\t\tIW_GENERIC_IE_MAX - (ssid_ie_len + reqRsnLength));
\thdd_debug("Req RSN IE:");
\tQDF_TRACE_HEX_DUMP(QDF_MODULE_ID_HDD, QDF_TRACE_LEVEL_DEBUG,
\t\t\t   final_req_ie, (ssid_ie_len + reqRsnLength));
\twlan_rec_conn_info(adapter->vdev_id,
\t\t\t   DEBUG_CONN_ROAMED_IND,
\t\t\t   bss ? bss->bssid : NULL,
\t\t\t   roam_info->u.pConnectedProfile->AuthType,
\t\t\t   0);

\thdd_send_roamed_ind(dev, bss, final_req_ie,
\t\t\t    (ssid_ie_len + reqRsnLength), rsp_rsn_ie,
\t\t\t    rsp_rsn_lemgth);

\tqdf_mem_copy(assoc_req_ies,
\t\t(u8 *)roam_info->pbFrames + roam_info->nBeaconLength,
\t\troam_info->nAssocReqLength);""",
                """\tif (roam_profile.SSID.length > WLAN_SSID_MAX_LEN) {
\t\thdd_err("Invalid SSID length %u", roam_profile.SSID.length);
\t\tif (bss)
\t\t\tcfg80211_put_bss(adapter->wdev.wiphy, bss);
\t\tgoto done;
\t}
\tbuf_ptr = buf_ssid_ie;
\t*buf_ptr = WLAN_ELEMID_SSID;
\tbuf_ptr++;
\t*buf_ptr = roam_profile.SSID.length; /*len of ssid*/
\tbuf_ptr++;
\tqdf_mem_copy(buf_ptr, &roam_profile.SSID.ssId[0],
\t\t\troam_profile.SSID.length);
\tssid_ie_len = 2 + roam_profile.SSID.length;
\tif (!reqRsnIe)
\t\treqRsnLength = 0;
\tif (reqRsnLength > IW_GENERIC_IE_MAX - ssid_ie_len) {
\t\thdd_err("Invalid reqRsnLength %u", reqRsnLength);
\t\tif (bss)
\t\t\tcfg80211_put_bss(adapter->wdev.wiphy, bss);
\t\tgoto done;
\t}
\tfinal_req_ie = qdf_mem_malloc(IW_GENERIC_IE_MAX);
\tif (!final_req_ie) {
\t\tif (bss)
\t\t\tcfg80211_put_bss(adapter->wdev.wiphy, bss);
\t\tgoto done;
\t}
\tbuf_ptr = final_req_ie;
\tqdf_mem_copy(buf_ptr, buf_ssid_ie, ssid_ie_len);
\tbuf_ptr += ssid_ie_len;
\tif (reqRsnLength)
\t\tqdf_mem_copy(buf_ptr, reqRsnIe, reqRsnLength);
\tqdf_mem_copy(rsp_rsn_ie, assoc_rsp, len);
\tqdf_mem_zero(final_req_ie + (ssid_ie_len + reqRsnLength),
\t\tIW_GENERIC_IE_MAX - (ssid_ie_len + reqRsnLength));
\thdd_debug("Req RSN IE:");
\tQDF_TRACE_HEX_DUMP(QDF_MODULE_ID_HDD, QDF_TRACE_LEVEL_DEBUG,
\t\t\t   final_req_ie, (ssid_ie_len + reqRsnLength));
\twlan_rec_conn_info(adapter->vdev_id,
\t\t\t   DEBUG_CONN_ROAMED_IND,
\t\t\t   bss ? bss->bssid : NULL,
\t\t\t   roam_info->u.pConnectedProfile->AuthType,
\t\t\t   0);

\thdd_send_roamed_ind(dev, bss, final_req_ie,
\t\t\t    (ssid_ie_len + reqRsnLength), rsp_rsn_ie,
\t\t\t    rsp_rsn_lemgth);

\tif (roam_info->nAssocReqLength)
\t\tqdf_mem_copy(assoc_req_ies,
\t\t\t(u8 *)roam_info->pbFrames + roam_info->nBeaconLength,
\t\t\troam_info->nAssocReqLength);""",
            ),
            (
                """#define ESEBCNREPHEADER_LEN  (18)

\tif ((!adapter) || (!roam_info))
\t\treturn;""",
                """#define ESEBCNREPHEADER_LEN  (18)

\tif (!adapter || !roam_info || !roam_info->pEseBcnReportRsp)
\t\treturn;""",
            ),
            (
                """\t\t\tfor (i = lastSent;
\t\t\t     i < roam_info->pEseBcnReportRsp->numBss; i++) {
\t\t\t\tlen =
\t\t\t\t\tbcnRepFieldSize + ieLenByte +
\t\t\t\t\troam_info->pEseBcnReportRsp->
\t\t\t\t\tbcnRepBssInfo[i].ieLen;
\t\t\t\tif ((len + tot_bcn_ieLen) >
\t\t\t\t    (IW_CUSTOM_MAX - ESEBCNREPHEADER_LEN)) {
\t\t\t\t\tbreak;
\t\t\t\t}
\t\t\t\ttot_bcn_ieLen += len;
\t\t\t\tsendBss++;
\t\t\t\thdd_debug("i(%d) sizeof bcnReportFields(%d) IeLength(%d) Length of Ie(%d) totLen(%d)",
\t\t\t\t\t i, bcnRepFieldSize, 1,
\t\t\t\t\t roam_info->pEseBcnReportRsp->
\t\t\t\t\t bcnRepBssInfo[i].ieLen, tot_bcn_ieLen);
\t\t\t}

\t\t\thdd_debug("Sending %d BSS Info", sendBss);
\t\t\thdd_debug("CCXBCNREP=%d %d %d %d",
\t\t\t\t roam_info->pEseBcnReportRsp->measurementToken,
\t\t\t\t roam_info->pEseBcnReportRsp->flag, sendBss,
\t\t\t\t tot_bcn_ieLen);

\t\t\tnBytes = snprintf(pos, freeBytes, "CCXBCNREP=%d %d %d ",
\t\t\t\t\t  roam_info->pEseBcnReportRsp->
\t\t\t\t\t  measurementToken,
\t\t\t\t\t  roam_info->pEseBcnReportRsp->flag,
\t\t\t\t\t  sendBss);
\t\t\tpos += nBytes;
\t\t\tfreeBytes -= nBytes;

\t\t\t/* Copy total Beacon report data length */
\t\t\tqdf_mem_copy(pos, (char *)&tot_bcn_ieLen,
\t\t\t\t     sizeof(tot_bcn_ieLen));
\t\t\tpos += sizeof(tot_bcn_ieLen);
\t\t\tfreeBytes -= sizeof(tot_bcn_ieLen);""",
                """\t\t\tfor (i = lastSent;
\t\t\t     i < roam_info->pEseBcnReportRsp->numBss; i++) {
\t\t\t\tint entry_len =
\t\t\t\t\tbcnRepFieldSize + ieLenByte +
\t\t\t\t\troam_info->pEseBcnReportRsp->
\t\t\t\t\tbcnRepBssInfo[i].ieLen;
\t\t\t\tif (entry_len + tot_bcn_ieLen >
\t\t\t\t    (IW_CUSTOM_MAX - ESEBCNREPHEADER_LEN)) {
\t\t\t\t\tbreak;
\t\t\t\t}
\t\t\t\ttot_bcn_ieLen += entry_len;
\t\t\t\tsendBss++;
\t\t\t\thdd_debug("i(%d) sizeof bcnReportFields(%d) IeLength(%d) Length of Ie(%d) totLen(%d)",
\t\t\t\t\t i, bcnRepFieldSize, 1,
\t\t\t\t\t roam_info->pEseBcnReportRsp->
\t\t\t\t\t bcnRepBssInfo[i].ieLen, tot_bcn_ieLen);
\t\t\t}

\t\t\tif (!sendBss) {
\t\t\t\thdd_warn("ESE beacon report entry %u too large, skipping",
\t\t\t\t\t lastSent);
\t\t\t\tlastSent++;
\t\t\t\tcontinue;
\t\t\t}

\t\t\thdd_debug("Sending %d BSS Info", sendBss);
\t\t\thdd_debug("CCXBCNREP=%d %d %d %d",
\t\t\t\t roam_info->pEseBcnReportRsp->measurementToken,
\t\t\t\t roam_info->pEseBcnReportRsp->flag, sendBss,
\t\t\t\t tot_bcn_ieLen);

\t\t\tnBytes = scnprintf(pos, freeBytes, "CCXBCNREP=%d %d %d ",
\t\t\t\t\t   roam_info->pEseBcnReportRsp->
\t\t\t\t\t   measurementToken,
\t\t\t\t\t   roam_info->pEseBcnReportRsp->flag,
\t\t\t\t\t   sendBss);
\t\t\tpos += nBytes;
\t\t\tfreeBytes -= nBytes;

\t\t\tif (freeBytes < (int)(sizeof(tot_bcn_ieLen) + tot_bcn_ieLen)) {
\t\t\t\thdd_err("ESE beacon report buffer overflow prevented");
\t\t\t\tbreak;
\t\t\t}

\t\t\t/* Copy total Beacon report data length */
\t\t\tqdf_mem_copy(pos, (char *)&tot_bcn_ieLen,
\t\t\t\t     sizeof(tot_bcn_ieLen));
\t\t\tpos += sizeof(tot_bcn_ieLen);
\t\t\tfreeBytes -= sizeof(tot_bcn_ieLen);""",
            ),
            (
                """\t\t\t\t/* copy IE from scan results */
\t\t\t\tqdf_mem_copy(pos,
\t\t\t\t\t     (char *)roam_info->
\t\t\t\t\t     pEseBcnReportRsp->bcnRepBssInfo[i +
\t\t\t\t\t\t\t\t\t     lastSent].
\t\t\t\t\t     pBuf, len);
\t\t\t\tpos += len;
\t\t\t\tfreeBytes -= len;""",
                """\t\t\t\t/* copy IE from scan results */
\t\t\t\tif (len && roam_info->pEseBcnReportRsp->
\t\t\t\t    bcnRepBssInfo[i + lastSent].pBuf)
\t\t\t\t\tqdf_mem_copy(pos,
\t\t\t\t\t\t     (char *)roam_info->
\t\t\t\t\t\t     pEseBcnReportRsp->bcnRepBssInfo[i +
\t\t\t\t\t\t\t\t\t     lastSent].
\t\t\t\t\t\t     pBuf, len);
\t\t\t\tpos += len;
\t\t\t\tfreeBytes -= len;""",
            ),
        ],
    )

    # 4. wlan_hdd_bcn_recv.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_bcn_recv.c",
        "COS17_R7_W1_BCN_RECV_FIX",
        "wlan_hdd_bcn_recv.c: fix SET_BIT shift UB, NULL beacon_report, callback leak, default errno",
        [
            (
                """#define SET_BIT(value, mask) ((value) |= (1 << (mask)))""",
                """/* COS17_R7_W1_BCN_RECV_FIX */
#define SET_BIT(value, mask) ((value) |= (1U << (mask)))""",
            ),
            (
                """\tif (wlan_hdd_validate_context(hdd_ctx))
\t\treturn QDF_STATUS_E_FAILURE;

\tdata_len = get_beacon_report_data_len(beacon_report);""",
                """\tif (wlan_hdd_validate_context(hdd_ctx) || !beacon_report)
\t\treturn QDF_STATUS_E_FAILURE;

\tdata_len = get_beacon_report_data_len(beacon_report);""",
            ),
            (
                """\t\tif (QDF_IS_STATUS_ERROR(qdf_status)) {
\t\t\thdd_err("pause_ind_cb reg failed = %d", qdf_status);
\t\t\terrno = qdf_status_to_os_return(qdf_status);
\t\t\treturn errno;
\t\t}""",
                """\t\tif (QDF_IS_STATUS_ERROR(qdf_status)) {
\t\t\thdd_err("pause_ind_cb reg failed = %d", qdf_status);
\t\t\tsme_register_bcn_report_pe_cb(hdd_ctx->mac_handle,
\t\t\t\t\t\t      NULL);
\t\t\terrno = qdf_status_to_os_return(qdf_status);
\t\t\treturn errno;
\t\t}""",
            ),
            (
                """\tdefault:
\t\thdd_debug("Invalid bcn report type %d", bcn_report);
\t}""",
                """\tdefault:
\t\thdd_debug("Invalid bcn report type %d", bcn_report);
\t\terrno = -EINVAL;
\t}""",
            ),
        ],
    )

    # 5. wlan_hdd_bss_transition.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_bss_transition.c",
        "COS17_R7_W1_BSS_TRANS_FIX",
        "wlan_hdd_bss_transition.c: fix BSSID nla_len OOB read, zero-init candidate_info, fix reply_skb size",
        [
            (
                """const struct nla_policy
btm_cand_list_policy[QCA_WLAN_VENDOR_ATTR_BTM_CANDIDATE_INFO_MAX + 1]
\t= {[QCA_WLAN_VENDOR_ATTR_BTM_CANDIDATE_INFO_BSSID] = {
\t\t\t\t\t.len = QDF_MAC_ADDR_SIZE},""",
                """/* COS17_R7_W1_BSS_TRANS_FIX */
const struct nla_policy
btm_cand_list_policy[QCA_WLAN_VENDOR_ATTR_BTM_CANDIDATE_INFO_MAX + 1]
\t= {[QCA_WLAN_VENDOR_ATTR_BTM_CANDIDATE_INFO_BSSID] =
\t\t\t\t\tVENDOR_NLA_POLICY_MAC_ADDR,""",
            ),
            (
                """\tstruct bss_candidate_info candidate_info[MAX_CANDIDATE_INFO];""",
                """\tstruct bss_candidate_info candidate_info[MAX_CANDIDATE_INFO] = {0};""",
            ),
            (
                """\t\tif (!tb_msg[QCA_WLAN_VENDOR_ATTR_BTM_CANDIDATE_INFO_BSSID]) {
\t\t\thdd_err("Missing BSSID attribute");
\t\t\treturn -EINVAL;
\t\t}""",
                """\t\tif (!tb_msg[QCA_WLAN_VENDOR_ATTR_BTM_CANDIDATE_INFO_BSSID] ||
\t\t    nla_len(tb_msg[QCA_WLAN_VENDOR_ATTR_BTM_CANDIDATE_INFO_BSSID]) !=
\t\t    QDF_MAC_ADDR_SIZE) {
\t\t\thdd_err("Missing or invalid BSSID attribute");
\t\t\treturn -EINVAL;
\t\t}""",
            ),
            (
                """\treply_skb = cfg80211_vendor_cmd_alloc_reply_skb(wiphy,
\t\t\t((QDF_MAC_ADDR_SIZE + sizeof(uint32_t)) *
\t\t\t nof_candidates) + NLMSG_HDRLEN);""",
                """\treply_skb = cfg80211_vendor_cmd_alloc_reply_skb(wiphy,
\t\t\t((nla_total_size(QDF_MAC_ADDR_SIZE) +
\t\t\t  nla_total_size(sizeof(uint32_t)) + NLA_HDRLEN) *
\t\t\t nof_candidates) + NLA_HDRLEN + NLMSG_HDRLEN);""",
            ),
        ],
    )

    # 6. wlan_hdd_cfg.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_cfg.c",
        "COS17_R7_W1_HDD_CFG_FIX",
        "wlan_hdd_cfg.c: guard NULL 5G ieee_band, fix inverted vht_tx_stbc check, init stack/out params",
        [
            (
                """\tbool roam_scan_enabled;
\tbool enable_dfs_scan = true;
\tuint32_t channel_bonding_mode;

#ifdef FEATURE_WLAN_ESE
\tbool ese_enabled;
#endif""",
                """\t/* COS17_R7_W1_HDD_CFG_FIX */
\tbool roam_scan_enabled = false;
\tbool enable_dfs_scan = true;
\tuint32_t channel_bonding_mode = 0;

#ifdef FEATURE_WLAN_ESE
\tbool ese_enabled = false;
#endif""",
            ),
            (
                """void hdd_get_pmkid_modes(struct hdd_context *hdd_ctx,
\t\t\t struct pmkid_mode_bits *pmkid_modes)
{
\tuint32_t cur_pmkid_modes;""",
                """void hdd_get_pmkid_modes(struct hdd_context *hdd_ctx,
\t\t\t struct pmkid_mode_bits *pmkid_modes)
{
\tuint32_t cur_pmkid_modes = 0;""",
            ),
            (
                """\t\tqdf_status =
\t\t\tucfg_mlme_cfg_get_vht_tx_stbc(hdd_ctx->psoc, &bval);
\t\tif (!QDF_IS_STATUS_SUCCESS(qdf_status)) {
\t\t\thdd_err("Failed to get vht_tx_stbc");
\t\t\tht_cap_info.tx_stbc = bval;
\t\t}""",
                """\t\tqdf_status =
\t\t\tucfg_mlme_cfg_get_vht_tx_stbc(hdd_ctx->psoc, &bval);
\t\tif (QDF_IS_STATUS_SUCCESS(qdf_status))
\t\t\tht_cap_info.tx_stbc = bval;
\t\telse
\t\t\thdd_err("Failed to get vht_tx_stbc");""",
            ),
            (
                """\t\tdefault:
\t\t\thdd_debug("Band %d Not 2G or 5G", operating_band);
\t\t\tbreak;
\t\t}
\t} else {
\t\t*tx_nss = vdev_nss;
\t}""",
                """\t\tdefault:
\t\t\thdd_debug("Band %d Not 2G or 5G", operating_band);
\t\t\t*tx_nss = vdev_nss;
\t\t\tbreak;
\t\t}
\t} else {
\t\t*tx_nss = vdev_nss;
\t}""",
            ),
            (
                """\t\tdefault:
\t\t\thdd_debug("Band %d Not 2G or 5G", operating_band);
\t\t\tbreak;
\t\t}
\t\tif (*tx_nss > proto_generic_nss)
\t\t\t*tx_nss = proto_generic_nss;""",
                """\t\tdefault:
\t\t\thdd_debug("Band %d Not 2G or 5G", operating_band);
\t\t\t*tx_nss = proto_generic_nss;
\t\t\tbreak;
\t\t}
\t\tif (*tx_nss > proto_generic_nss)
\t\t\t*tx_nss = proto_generic_nss;""",
            ),
            (
                """\t\tdefault:
\t\t\thdd_debug("Band %d Not 2G or 5G", operating_band);
\t\t\tbreak;
\t\t}
\t} else {
\t\t*rx_nss = vdev_nss;
\t}""",
                """\t\tdefault:
\t\t\thdd_debug("Band %d Not 2G or 5G", operating_band);
\t\t\t*rx_nss = vdev_nss;
\t\t\tbreak;
\t\t}
\t} else {
\t\t*rx_nss = vdev_nss;
\t}""",
            ),
            (
                """\t\tdefault:
\t\t\thdd_debug("Band %d Not 2G or 5G", operating_band);
\t\t\tbreak;
\t\t}
\t\tif (*rx_nss > proto_generic_nss)
\t\t\t*rx_nss = proto_generic_nss;""",
                """\t\tdefault:
\t\t\thdd_debug("Band %d Not 2G or 5G", operating_band);
\t\t\t*rx_nss = proto_generic_nss;
\t\t\tbreak;
\t\t}
\t\tif (*rx_nss > proto_generic_nss)
\t\t\t*rx_nss = proto_generic_nss;""",
            ),
            (
                """\tif (supported_band & BIT(REG_BAND_5G)) {
\t\tstruct ieee80211_supported_band *ieee_band;
\t\tuint32_t channel_bonding_mode;

\t\tucfg_mlme_get_channel_bonding_5ghz(hdd_ctx->psoc,
\t\t\t\t\t\t   &channel_bonding_mode);
\t\tieee_band = hdd_ctx->wiphy->bands[HDD_NL80211_BAND_5GHZ];
\t\tif (channel_bonding_mode)
\t\t\tieee_band->ht_cap.cap |=
\t\t\t\t\tIEEE80211_HT_CAP_SUP_WIDTH_20_40;
\t\telse
\t\t\tieee_band->ht_cap.cap &=
\t\t\t\t\t~IEEE80211_HT_CAP_SUP_WIDTH_20_40;
\t}""",
                """\tif (supported_band & BIT(REG_BAND_5G)) {
\t\tstruct ieee80211_supported_band *ieee_band;
\t\tuint32_t channel_bonding_mode = 0;

\t\tucfg_mlme_get_channel_bonding_5ghz(hdd_ctx->psoc,
\t\t\t\t\t\t   &channel_bonding_mode);
\t\tieee_band = hdd_ctx->wiphy->bands[HDD_NL80211_BAND_5GHZ];
\t\tif (ieee_band) {
\t\t\tif (channel_bonding_mode)
\t\t\t\tieee_band->ht_cap.cap |=
\t\t\t\t\tIEEE80211_HT_CAP_SUP_WIDTH_20_40;
\t\t\telse
\t\t\t\tieee_band->ht_cap.cap &=
\t\t\t\t\t~IEEE80211_HT_CAP_SUP_WIDTH_20_40;
\t\t}
\t}""",
            ),
        ],
    )

    # 7. wlan_hdd_cfg80211.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_cfg80211.c",
        "COS17_R7_W1_CFG80211_FIX",
        "wlan_hdd_cfg80211.c: fix uninit stack leaks, ext IE/WAPI OOB, NULL soc/wdev->netdev, pattern leak, test cfg err",
        [
            (
                """\tuint32_t channel_bonding_mode_2g;""",
                """\t/* COS17_R7_W1_CFG80211_FIX */
\tuint32_t channel_bonding_mode_2g = 0;""",
            ),
            (
                """\t\t\tif (tb2[PARAM_SET_BSSID_HINT]) {
\t\t\t\tstruct reject_ap_info ap_info;

\t\t\t\tnla_memcpy(ap_info.bssid.bytes,""",
                """\t\t\tif (tb2[PARAM_SET_BSSID_HINT]) {
\t\t\t\tstruct reject_ap_info ap_info = {0};

\t\t\t\tnla_memcpy(ap_info.bssid.bytes,""",
            ),
            (
                """\tif (QDF_IS_STATUS_SUCCESS(status) || !wisa_mode)
\t\tcdp_set_wisa_mode(soc, adapter->vdev_id, wisa_mode);""",
                """\tif (soc && (QDF_IS_STATUS_SUCCESS(status) || !wisa_mode))
\t\tcdp_set_wisa_mode(soc, adapter->vdev_id, wisa_mode);""",
            ),
            (
                """\tuint32_t access_policy;
\tuint8_t ie[WLAN_MAX_IE_LEN + 2];
\tQDF_STATUS status;""",
                """\tuint32_t access_policy;
\tuint8_t ie[WLAN_MAX_IE_LEN + 2] = {0};
\tQDF_STATUS status;""",
            ),
            (
                """\t\tif (wlan_cfg80211_nla_parse_nested(
\t\t\t\ttb2, QCA_WLAN_VENDOR_ATTR_OCI_OVERRIDE_MAX,
\t\t\t\ttb[cmd_id], wlan_oci_override_policy)) {
\t\t\thdd_debug("Failed to parse OCI override");
\t\t\tgoto send_err;
\t\t}

\t\tif (!(tb2[QCA_WLAN_VENDOR_ATTR_OCI_OVERRIDE_FRAME_TYPE] &&
\t\t      tb2[QCA_WLAN_VENDOR_ATTR_OCI_OVERRIDE_FREQUENCY])) {
\t\t\thdd_debug("Invalid ATTR FRAME_TYPE/FREQUENCY");
\t\t\tgoto send_err;
\t\t}

\t\twfa_param.ocv_param = qdf_mem_malloc(
\t\t\t\tsizeof(struct ocv_wfatest_params));
\t\tif (!wfa_param.ocv_param) {
\t\t\thdd_err("Failed to alloc memory for ocv param");
\t\t\tgoto send_err;
\t\t}""",
                """\t\tif (wlan_cfg80211_nla_parse_nested(
\t\t\t\ttb2, QCA_WLAN_VENDOR_ATTR_OCI_OVERRIDE_MAX,
\t\t\t\ttb[cmd_id], wlan_oci_override_policy)) {
\t\t\thdd_debug("Failed to parse OCI override");
\t\t\tret_val = -EINVAL;
\t\t\tgoto send_err;
\t\t}

\t\tif (!(tb2[QCA_WLAN_VENDOR_ATTR_OCI_OVERRIDE_FRAME_TYPE] &&
\t\t      tb2[QCA_WLAN_VENDOR_ATTR_OCI_OVERRIDE_FREQUENCY])) {
\t\t\thdd_debug("Invalid ATTR FRAME_TYPE/FREQUENCY");
\t\t\tret_val = -EINVAL;
\t\t\tgoto send_err;
\t\t}

\t\twfa_param.ocv_param = qdf_mem_malloc(
\t\t\t\tsizeof(struct ocv_wfatest_params));
\t\tif (!wfa_param.ocv_param) {
\t\t\thdd_err("Failed to alloc memory for ocv param");
\t\t\tret_val = -ENOMEM;
\t\t\tgoto send_err;
\t\t}""",
            ),
            (
                """\t\tdefault:
\t\t\thdd_debug("Invalid frame type for ocv test config %d",
\t\t\t\t  nla_get_u8(tb2[cmd_id]));
\t\t\tqdf_mem_free(wfa_param.ocv_param);
\t\t\t\tgoto send_err;
\t\t}

\t\tcmd_id = QCA_WLAN_VENDOR_ATTR_OCI_OVERRIDE_FREQUENCY;
\t\twfa_param.ocv_param->freq = nla_get_u32(tb2[cmd_id]);

\t\tif (!WLAN_REG_IS_24GHZ_CH_FREQ(wfa_param.ocv_param->freq) &&
\t\t    !WLAN_REG_IS_5GHZ_CH_FREQ(wfa_param.ocv_param->freq) &&
\t\t    !WLAN_REG_IS_6GHZ_CHAN_FREQ(wfa_param.ocv_param->freq)) {
\t\t\thdd_debug("Invalid Freq %d", wfa_param.ocv_param->freq);
\t\t\tqdf_mem_free(wfa_param.ocv_param);
\t\t\tgoto send_err;
\t\t}""",
                """\t\tdefault:
\t\t\thdd_debug("Invalid frame type for ocv test config %d",
\t\t\t\t  nla_get_u8(tb2[cmd_id]));
\t\t\tqdf_mem_free(wfa_param.ocv_param);
\t\t\tret_val = -EINVAL;
\t\t\tgoto send_err;
\t\t}

\t\tcmd_id = QCA_WLAN_VENDOR_ATTR_OCI_OVERRIDE_FREQUENCY;
\t\twfa_param.ocv_param->freq = nla_get_u32(tb2[cmd_id]);

\t\tif (!WLAN_REG_IS_24GHZ_CH_FREQ(wfa_param.ocv_param->freq) &&
\t\t    !WLAN_REG_IS_5GHZ_CH_FREQ(wfa_param.ocv_param->freq) &&
\t\t    !WLAN_REG_IS_6GHZ_CHAN_FREQ(wfa_param.ocv_param->freq)) {
\t\t\thdd_debug("Invalid Freq %d", wfa_param.ocv_param->freq);
\t\t\tqdf_mem_free(wfa_param.ocv_param);
\t\t\tret_val = -EINVAL;
\t\t\tgoto send_err;
\t\t}""",
            ),
            (
                """\t\tif (wfa_param.value != SA_QUERY_TIMEOUT_DEFAULT &&
\t\t    wfa_param.value != SA_QUERY_TIMEOUT_IGNORE) {
\t\t\thdd_debug("Invalid SA query timeout config %d",
\t\t\t\t  wfa_param.value);
\t\t\tgoto send_err;
\t\t}""",
                """\t\tif (wfa_param.value != SA_QUERY_TIMEOUT_DEFAULT &&
\t\t    wfa_param.value != SA_QUERY_TIMEOUT_IGNORE) {
\t\t\thdd_debug("Invalid SA query timeout config %d",
\t\t\t\t  wfa_param.value);
\t\t\tret_val = -EINVAL;
\t\t\tgoto send_err;
\t\t}""",
            ),
            (
                """\tif (!tb[PARAM_SRC_MAC_ADDR]) {
\t\thdd_err("attr source mac address failed");
\t\tret = -EINVAL;
\t\tgoto fail;
\t}
\tnla_memcpy(add_req->mac_address.bytes, tb[PARAM_SRC_MAC_ADDR],
\t\t\tQDF_MAC_ADDR_SIZE);
\thdd_debug("input src mac address: "QDF_MAC_ADDR_FMT,
\t\t\tQDF_MAC_ADDR_REF(add_req->mac_address.bytes));

\tif (!qdf_is_macaddr_equal(&add_req->mac_address,
\t\t\t\t  &adapter->mac_addr)) {
\t\thdd_err("input src mac address and connected ap bssid are different");
\t\tret = -EINVAL;
\t\tgoto fail;
\t}

\tif (!tb[PARAM_DST_MAC_ADDR]) {
\t\thdd_err("attr dst mac address failed");
\t\tret = -EINVAL;
\t\tgoto fail;
\t}
\tnla_memcpy(dst_addr.bytes, tb[PARAM_DST_MAC_ADDR], QDF_MAC_ADDR_SIZE);""",
                """\tif (!tb[PARAM_SRC_MAC_ADDR] ||
\t    nla_len(tb[PARAM_SRC_MAC_ADDR]) != QDF_MAC_ADDR_SIZE) {
\t\thdd_err("attr source mac address failed");
\t\tret = -EINVAL;
\t\tgoto fail;
\t}
\tnla_memcpy(add_req->mac_address.bytes, tb[PARAM_SRC_MAC_ADDR],
\t\t\tQDF_MAC_ADDR_SIZE);
\thdd_debug("input src mac address: "QDF_MAC_ADDR_FMT,
\t\t\tQDF_MAC_ADDR_REF(add_req->mac_address.bytes));

\tif (!qdf_is_macaddr_equal(&add_req->mac_address,
\t\t\t\t  &adapter->mac_addr)) {
\t\thdd_err("input src mac address and connected ap bssid are different");
\t\tret = -EINVAL;
\t\tgoto fail;
\t}

\tif (!tb[PARAM_DST_MAC_ADDR] ||
\t    nla_len(tb[PARAM_DST_MAC_ADDR]) != QDF_MAC_ADDR_SIZE) {
\t\thdd_err("attr dst mac address failed");
\t\tret = -EINVAL;
\t\tgoto fail;
\t}
\tnla_memcpy(dst_addr.bytes, tb[PARAM_DST_MAC_ADDR], QDF_MAC_ADDR_SIZE);""",
            ),
            (
                """\tstatus = sme_add_periodic_tx_ptrn(mac_handle, add_req);
\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\thdd_err("sme_add_periodic_tx_ptrn failed (err=%d)", status);
\t\tret = qdf_status_to_os_return(status);
\t\tgoto fail;
\t}""",
                """\tstatus = sme_add_periodic_tx_ptrn(mac_handle, add_req);
\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\thdd_err("sme_add_periodic_tx_ptrn failed (err=%d)", status);
\t\thdd_unmap_req_id_to_pattern_id(hdd_ctx, request_id,
\t\t\t\t\t       &pattern_id);
\t\tret = qdf_status_to_os_return(status);
\t\tgoto fail;
\t}""",
            ),
            (
                """\t/* send NUD failure event only when ARP tracking is enabled. */
\tif (cdp_cfg_get(soc, cfg_dp_enable_data_stall) &&""",
                """\t/* send NUD failure event only when ARP tracking is enabled. */
\tif (soc && cdp_cfg_get(soc, cfg_dp_enable_data_stall) &&""",
            ),
            (
                """\t\t\takmlist = (uint32_t *)(tmp);
\t\t\tif (akmsuiteCount <= MAX_NUM_AKM_SUITES) {
\t\t\t\tqdf_mem_copy(akmsuite, akmlist,
\t\t\t\t\t     sizeof(uint32_t) * akmsuiteCount);
\t\t\t} else {""",
                """\t\t\takmlist = (uint32_t *)(tmp);
\t\t\tif (akmsuiteCount && akmsuiteCount <= MAX_NUM_AKM_SUITES) {
\t\t\t\tqdf_mem_copy(akmsuite, akmlist,
\t\t\t\t\t     sizeof(uint32_t) * akmsuiteCount);
\t\t\t} else {""",
            ),
            (
                """\t\tcase WLAN_REQUEST_IE_MAX_LEN:
\t\t\t{
\t\t\t\tif (genie[0] == SIR_FILS_HLP_EXT_EID) {""",
                """\t\tcase WLAN_REQUEST_IE_MAX_LEN:
\t\t\t{
\t\t\t\tif (eLen < 1) {
\t\t\t\t\thdd_err("Invalid ext IE len %u", eLen);
\t\t\t\t\treturn -EINVAL;
\t\t\t\t}
\t\t\t\tif (genie[0] == SIR_FILS_HLP_EXT_EID) {""",
            ),
            (
                """static int wlan_hdd_cfg80211_get_channel(struct wiphy *wiphy,
\t\t\t\t\t struct wireless_dev *wdev,
\t\t\t\t\t struct cfg80211_chan_def *chandef)
{
\tint errno;
\tstruct osif_vdev_sync *vdev_sync;

\terrno = osif_vdev_sync_op_start(wdev->netdev, &vdev_sync);""",
                """static int wlan_hdd_cfg80211_get_channel(struct wiphy *wiphy,
\t\t\t\t\t struct wireless_dev *wdev,
\t\t\t\t\t struct cfg80211_chan_def *chandef)
{
\tint errno;
\tstruct osif_vdev_sync *vdev_sync;

\tif (!wdev || !wdev->netdev)
\t\treturn -EINVAL;

\terrno = osif_vdev_sync_op_start(wdev->netdev, &vdev_sync);""",
            ),
        ],
    )

    # 8. wlan_hdd_cfr.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_cfr.c",
        "COS17_R7_W1_HDD_CFR_FIX",
        "wlan_hdd_cfr.c: fix vdev refcount underflow in hdd_stop_enh_cfr, ul_mu_user_mask_upper typo, return ret",
        [
            (
                """\tif (ul_mu_user_mask) {
\t\tparams.ul_mu_user_mask_lower =
\t\t\t\t(uint32_t)(ul_mu_user_mask & 0xffffffff);
\t\tparams.ul_mu_user_mask_lower =
\t\t\t\t(uint32_t)(ul_mu_user_mask >> 32);
\t\thdd_debug("set ul mu user maks");""",
                """\t/* COS17_R7_W1_HDD_CFR_FIX */
\tif (ul_mu_user_mask) {
\t\tparams.ul_mu_user_mask_lower =
\t\t\t\t(uint32_t)(ul_mu_user_mask & 0xffffffff);
\t\tparams.ul_mu_user_mask_upper =
\t\t\t\t(uint32_t)(ul_mu_user_mask >> 32);
\t\thdd_debug("set ul mu user maks");""",
            ),
            (
                """\thdd_debug("cleanup rcc mode");
\twlan_objmgr_vdev_try_get_ref(vdev, WLAN_CFR_ID);
\tucfg_cfr_set_rcc_mode(vdev, RCC_DIS_ALL_MODE, 0);
\tucfg_cfr_subscribe_ppdu_desc(wlan_vdev_get_pdev(vdev),
\t\t\t\t     false);
\tucfg_cfr_committed_rcc_config(vdev);
\tucfg_cfr_stop_indication(vdev);
\tucfg_cfr_suspend(wlan_vdev_get_pdev(vdev));
\thdd_debug("stop indication done");
\twlan_objmgr_vdev_release_ref(vdev, WLAN_CFR_ID);""",
                """\thdd_debug("cleanup rcc mode");
\tif (QDF_IS_STATUS_ERROR(wlan_objmgr_vdev_try_get_ref(vdev,
\t\t\t\t\t\t\t     WLAN_CFR_ID)))
\t\treturn QDF_STATUS_E_FAILURE;
\tucfg_cfr_set_rcc_mode(vdev, RCC_DIS_ALL_MODE, 0);
\tif (wlan_vdev_get_pdev(vdev))
\t\tucfg_cfr_subscribe_ppdu_desc(wlan_vdev_get_pdev(vdev),
\t\t\t\t\t     false);
\tucfg_cfr_committed_rcc_config(vdev);
\tucfg_cfr_stop_indication(vdev);
\tif (wlan_vdev_get_pdev(vdev))
\t\tucfg_cfr_suspend(wlan_vdev_get_pdev(vdev));
\thdd_debug("stop indication done");
\twlan_objmgr_vdev_release_ref(vdev, WLAN_CFR_ID);""",
            ),
            (
                """\twlan_cfg80211_peer_cfr_capture_cfg(wiphy, adapter,
\t\t\t\t\t   data, data_len);

\thdd_exit();

\treturn ret;""",
                """\tret = wlan_cfg80211_peer_cfr_capture_cfg(wiphy, adapter,
\t\t\t\t\t\t data, data_len);

\thdd_exit();

\treturn ret;""",
            ),
        ],
    )

    # 9. wlan_hdd_concurrency_matrix.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_concurrency_matrix.c",
        "COS17_R7_W1_CONC_MATRIX_FIX",
        "wlan_hdd_concurrency_matrix.c: avoid uint8_t truncation of max_feature_sets",
        [
            (
                """\tuint8_t i, feature_sets, max_feature_sets;""",
                """\t/* COS17_R7_W1_CONC_MATRIX_FIX */
\tuint8_t i, feature_sets;
\tuint32_t max_feature_sets;""",
            ),
        ],
    )

    # 10. wlan_hdd_disa.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_disa.c",
        "COS17_R7_W1_HDD_DISA_FIX",
        "wlan_hdd_disa.c: guard resp->data NULL, widen len to uint16_t, init is_bmps_enabled",
        [
            (
                """\tprint_hex_dump(KERN_INFO, "Data in hdd_encrypt_decrypt_msg_cb: ",
\t\tDUMP_PREFIX_NONE, 16, 1,
\t\tresp->data,
\t\tresp->data_len, 0);

\thdd_debug("vdev_id: %d status:%d data_length: %d",
\t\tresp->vdev_id,
\t\tresp->status,
\t\tresp->data_len);

\tcontext = osif_request_priv(request);
\tcontext->response = *resp;
\tcontext->status = 0;
\tif (resp->data_len) {""",
                """\t/* COS17_R7_W1_HDD_DISA_FIX */
\tif (resp->data && resp->data_len)
\t\tprint_hex_dump(KERN_INFO, "Data in hdd_encrypt_decrypt_msg_cb: ",
\t\t\tDUMP_PREFIX_NONE, 16, 1,
\t\t\tresp->data,
\t\t\tresp->data_len, 0);

\thdd_debug("vdev_id: %d status:%d data_length: %d",
\t\tresp->vdev_id,
\t\tresp->status,
\t\tresp->data_len);

\tcontext = osif_request_priv(request);
\tcontext->response = *resp;
\tcontext->status = 0;
\tif (resp->data && resp->data_len) {""",
            ),
            (
                """\tuint8_t len, mac_hdr_len;""",
                """\tuint16_t len;
\tuint8_t mac_hdr_len;""",
            ),
            (
                """\tint ret;
\tbool is_bmps_enabled;""",
                """\tint ret;
\tbool is_bmps_enabled = false;""",
            ),
        ],
    )

    # 11. wlan_hdd_driver_ops.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_driver_ops.c",
        "COS17_R7_W1_DRIVER_OPS_FIX",
        "wlan_hdd_driver_ops.c: fix PM -EBUSY return, hif_open error/disable unwind, NULL hang_event_data",
        [
            (
                """\tstatus = hdd_hif_register_shutdown_notifier(hif_ctx);
\tif (status != QDF_STATUS_SUCCESS) {
\t\thdd_err("Shutdown notifier register failed: %d", status);
\t\tgoto err_deinit_hif_context;
\t}""",
                """\t/* COS17_R7_W1_DRIVER_OPS_FIX */
\tstatus = hdd_hif_register_shutdown_notifier(hif_ctx);
\tif (status != QDF_STATUS_SUCCESS) {
\t\thdd_err("Shutdown notifier register failed: %d", status);
\t\tret = qdf_status_to_os_return(status);
\t\tgoto err_deinit_hif_context;
\t}""",
            ),
            (
                """mark_target_not_ready:
\tcds_set_target_ready(false);

err_deinit_hif_context:""",
                """mark_target_not_ready:
\tcds_set_target_ready(false);
\thif_disable(hif_ctx, HIF_DISABLE_TYPE_REMOVE);

err_deinit_hif_context:""",
            ),
            (
                """\tif (hif_try_prevent_ep_vote_access(hif_ctx)) {
\t\thdd_debug("Prevent suspend, ep work pending");
\t\terr = QDF_STATUS_E_BUSY;
\t\tgoto resume_txrx;
\t}""",
                """\tif (hif_try_prevent_ep_vote_access(hif_ctx)) {
\t\thdd_debug("Prevent suspend, ep work pending");
\t\terr = -EBUSY;
\t\tgoto resume_txrx;
\t}""",
            ),
            (
                """\t\tif (event_data->hang_data.hang_event_data_len)
\t\t\tqdf_mem_copy((hang_evt_data.hang_data +""",
                """\t\tif (event_data->hang_data.hang_event_data &&
\t\t    event_data->hang_data.hang_event_data_len)
\t\t\tqdf_mem_copy((hang_evt_data.hang_data +""",
            ),
        ],
    )

    # 12. wlan_hdd_ftm.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_ftm.c",
        "COS17_R7_W1_HDD_FTM_FIX",
        "wlan_hdd_ftm.c: fix cds_cfg leak and return -EFAULT on get_user failure",
        [
            (
                """\tstatus = ucfg_mlme_get_self_recovery(hdd_ctx->psoc, &self_recovery);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to get self recovery ini config");
\t\treturn -EIO;
\t}""",
                """\t/* COS17_R7_W1_HDD_FTM_FIX */
\tstatus = ucfg_mlme_get_self_recovery(hdd_ctx->psoc, &self_recovery);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to get self recovery ini config");
\t\tqdf_mem_free(cds_cfg);
\t\treturn -EIO;
\t}""",
            ),
            (
                """\tif (get_user(cmd, (int *)ifr->ifr_data) != 0)
\t\treturn QDF_STATUS_E_FAILURE;""",
                """\tif (get_user(cmd, (int *)ifr->ifr_data) != 0)
\t\treturn -EFAULT;""",
            ),
        ],
    )

    # 13. wlan_hdd_green_ap.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_green_ap.c",
        "COS17_R7_W1_GREEN_AP_FIX",
        "wlan_hdd_green_ap.c: widen ret from uint8_t to int to preserve negative errno",
        [
            (
                """\tuint8_t num_sap_sessions = 0, num_p2p_go_sessions = 0, ret = 0;""",
                """\t/* COS17_R7_W1_GREEN_AP_FIX */
\tuint8_t num_sap_sessions = 0, num_p2p_go_sessions = 0;
\tint ret = 0;""",
            ),
        ],
    )

    # 14. wlan_hdd_he.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_he.c",
        "COS17_R7_W1_HDD_HE_FIX",
        "wlan_hdd_he.c: zero-init he_cap to prevent kernel stack leak to userspace",
        [
            (
                """\tuint32_t nl_buf_len;
\tstruct he_capability he_cap;
\tuint8_t he_supported = 0;""",
                """\t/* COS17_R7_W1_HDD_HE_FIX */
\tuint32_t nl_buf_len;
\tstruct he_capability he_cap = {0};
\tuint8_t he_supported = 0;""",
            ),
        ],
    )

    # 15. wlan_hdd_hostapd.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_hostapd.c",
        "COS17_R7_W1_HOSTAPD_FIX",
        "wlan_hdd_hostapd.c: fix sap_context ref leak, HT cap IE OOB, assoc_req_ies NULL hazard, errno/uninit",
        [
            (
                """\t\tqdf_mem_copy(cache_sta_info, stainfo, sizeof(*cache_sta_info));
\t\tcache_sta_info->is_attached = 0;
\t\tcache_sta_info->assoc_req_ies.data =
\t\t\t\tqdf_mem_malloc(event->ies_len);
\t\tif (cache_sta_info->assoc_req_ies.data) {
\t\t\tqdf_mem_copy(cache_sta_info->assoc_req_ies.data,
\t\t\t\t     event->ies, event->ies_len);
\t\t\tcache_sta_info->assoc_req_ies.len = event->ies_len;
\t\t}""",
                """\t\t/* COS17_R7_W1_HOSTAPD_FIX */
\t\tqdf_mem_copy(cache_sta_info, stainfo, sizeof(*cache_sta_info));
\t\tcache_sta_info->is_attached = 0;
\t\tcache_sta_info->assoc_req_ies.data = NULL;
\t\tcache_sta_info->assoc_req_ies.len = 0;
\t\tif (event->ies_len && event->ies) {
\t\t\tcache_sta_info->assoc_req_ies.data =
\t\t\t\t\tqdf_mem_malloc(event->ies_len);
\t\t\tif (cache_sta_info->assoc_req_ies.data) {
\t\t\t\tqdf_mem_copy(cache_sta_info->assoc_req_ies.data,
\t\t\t\t\t     event->ies, event->ies_len);
\t\t\t\tcache_sta_info->assoc_req_ies.len =
\t\t\t\t\t\tevent->ies_len;
\t\t\t}
\t\t}""",
            ),
            (
                """\tstatus = policy_mgr_get_sta_sap_scc_on_dfs_chnl(
\t\t\t\thdd_ctx->psoc, &sta_sap_scc_on_dfs_chnl);
\tif (QDF_STATUS_SUCCESS != status) {
\t\treturn status;
\t}""",
                """\tstatus = policy_mgr_get_sta_sap_scc_on_dfs_chnl(
\t\t\t\thdd_ctx->psoc, &sta_sap_scc_on_dfs_chnl);
\tif (QDF_STATUS_SUCCESS != status) {
\t\treturn qdf_status_to_os_return(status);
\t}""",
            ),
            (
                """\tkeymgmt = wlan_crypto_get_param(vdev, WLAN_CRYPTO_PARAM_KEY_MGMT);
\tif (keymgmt < 0) {
\t\thdd_err("Invalid mgmt cipher");
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_HDD_ID_OBJ_MGR);
\t\treturn 0;
\t}""",
                """\tkeymgmt = wlan_crypto_get_param(vdev, WLAN_CRYPTO_PARAM_KEY_MGMT);
\tif (keymgmt < 0) {
\t\thdd_err("Invalid mgmt cipher");
\t\twlansap_context_put(sap_context);
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_HDD_ID_OBJ_MGR);
\t\treturn 0;
\t}""",
            ),
            (
                """\tmac_handle = hdd_ctx->mac_handle;
\tie = wlan_get_ie_ptr_from_eid(WLAN_EID_HT_CAPABILITY,
\t\t\t\t      beacon->tail, beacon->tail_len);
\tif (ie && ie[1]) {
\t\tqdf_mem_copy(ht_cap_ie, &ie[2], DOT11F_IE_HTCAPS_MAX_LEN);
\t\tret = dot11f_unpack_ie_ht_caps(MAC_CONTEXT(mac_handle),
\t\t\t\t\t       ht_cap_ie, ie[1],
\t\t\t\t\t       &dot11_ht_cap_ie, false);""",
                """\tif (!beacon)
\t\treturn false;

\tmac_handle = hdd_ctx->mac_handle;
\tie = wlan_get_ie_ptr_from_eid(WLAN_EID_HT_CAPABILITY,
\t\t\t\t      beacon->tail, beacon->tail_len);
\tif (ie && ie[1] && ie[1] <= DOT11F_IE_HTCAPS_MAX_LEN) {
\t\tqdf_mem_zero(ht_cap_ie, sizeof(ht_cap_ie));
\t\tqdf_mem_copy(ht_cap_ie, &ie[2], ie[1]);
\t\tret = dot11f_unpack_ie_ht_caps(MAC_CONTEXT(mac_handle),
\t\t\t\t\t       ht_cap_ie, ie[1],
\t\t\t\t\t       &dot11_ht_cap_ie, false);""",
            ),
            (
                """\tif (ssid) {
\t\tqdf_mem_copy(config->SSIDinfo.ssid.ssId, ssid, ssid_len);
\t\tconfig->SSIDinfo.ssid.length = ssid_len;""",
                """\tif (ssid) {
\t\tif (ssid_len > sizeof(config->SSIDinfo.ssid.ssId)) {
\t\t\thdd_err("Invalid SSID len %zu", ssid_len);
\t\t\tret = -EINVAL;
\t\t\tgoto error;
\t\t}
\t\tqdf_mem_copy(config->SSIDinfo.ssid.ssId, ssid, ssid_len);
\t\tconfig->SSIDinfo.ssid.length = ssid_len;""",
            ),
            (
                """\tbool val;
\tstruct wireless_dev *wdev = dev->ieee80211_ptr;
\tstruct cfg80211_chan_def new_chandef;
\tstruct cfg80211_chan_def *chandef;
\tuint16_t sap_ch;
\tbool srd_channel_allowed, disable_nan = true;""",
                """\tbool val = false;
\tstruct wireless_dev *wdev = dev->ieee80211_ptr;
\tstruct cfg80211_chan_def new_chandef;
\tstruct cfg80211_chan_def *chandef;
\tuint16_t sap_ch;
\tbool srd_channel_allowed = false, disable_nan = true;""",
            ),
            (
                """\t\tif (wdev->chandef.chan->center_freq !=
\t\t\t\tparams->chandef.chan->center_freq)
\t\t\tparams->chandef = wdev->chandef;
\t\t/*
\t\t * If Do_Not_Break_Stream enabled send avoid channel list
\t\t * to application.
\t\t */
\t\tsap_ch = wlan_reg_freq_to_chan(hdd_ctx->pdev,
\t\t\t\t\t       sap_config->chan_freq);
\t\tif (sap_ch && policy_mgr_is_dnsc_set(adapter->vdev))
\t\t\twlan_hdd_send_avoid_freq_for_dnbs(hdd_ctx, sap_ch);

\t\tucfg_mlme_get_sap_inactivity_override(hdd_ctx->psoc, &val);
\t\tif (val) {
\t\t\tsta_inactivity_timer = qdf_mem_malloc(
\t\t\t\t\tsizeof(*sta_inactivity_timer));
\t\t\tif (!sta_inactivity_timer) {
\t\t\t\tstatus = QDF_STATUS_E_FAILURE;
\t\t\t\tgoto err_start_bss;
\t\t\t}""",
                """\t\tif (wdev->chandef.chan &&
\t\t    wdev->chandef.chan->center_freq !=
\t\t\t\tparams->chandef.chan->center_freq)
\t\t\tparams->chandef = wdev->chandef;
\t\t/*
\t\t * If Do_Not_Break_Stream enabled send avoid channel list
\t\t * to application.
\t\t */
\t\tsap_ch = wlan_reg_freq_to_chan(hdd_ctx->pdev,
\t\t\t\t\t       sap_config->chan_freq);
\t\tif (sap_ch && policy_mgr_is_dnsc_set(adapter->vdev))
\t\t\twlan_hdd_send_avoid_freq_for_dnbs(hdd_ctx, sap_ch);

\t\tucfg_mlme_get_sap_inactivity_override(hdd_ctx->psoc, &val);
\t\tif (val) {
\t\t\tsta_inactivity_timer = qdf_mem_malloc(
\t\t\t\t\tsizeof(*sta_inactivity_timer));
\t\t\tif (!sta_inactivity_timer) {
\t\t\t\tstatus = -ENOMEM;
\t\t\t\tgoto err_start_bss;
\t\t\t}""",
            ),
        ],
    )

    # 16. wlan_hdd_hostapd_wext.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_hostapd_wext.c",
        "COS17_R7_W1_HOSTAPD_WEXT_FIX",
        "wlan_hdd_hostapd_wext.c: fix getassoc_stamacaddr heap OOB, len wrap, linkspeed over-read, uninit leaks",
        [
            (
                """\tdefault:
\t\thdd_err("Invalid IOCTL command: %d", sub_cmd);
\t\tbreak;""",
                """\t/* COS17_R7_W1_HOSTAPD_WEXT_FIX */
\tdefault:
\t\thdd_err("Invalid IOCTL command: %d", sub_cmd);
\t\tret = -EINVAL;
\t\tbreak;""",
            ),
            (
                """\thdd_ctx = WLAN_HDD_GET_CTX(adapter);
\tret = hdd_check_private_wext_control(hdd_ctx, info);
\tif (0 != ret)
\t\treturn ret;

\tif (wrqu->data.length < 1 || wrqu->data.length > 2) {
\t\thdd_err("pktlog: either 1 or 2 parameters are required");
\t\treturn -EINVAL;
\t}

\treturn hdd_process_pktlog_command(hdd_ctx, value[0], value[1]);""",
                """\thdd_ctx = WLAN_HDD_GET_CTX(adapter);
\tret = wlan_hdd_validate_context(hdd_ctx);
\tif (0 != ret)
\t\treturn ret;

\tret = hdd_check_private_wext_control(hdd_ctx, info);
\tif (0 != ret)
\t\treturn ret;

\tif (wrqu->data.length < 1 || wrqu->data.length > 2) {
\t\thdd_err("pktlog: either 1 or 2 parameters are required");
\t\treturn -EINVAL;
\t}

\treturn hdd_process_pktlog_command(hdd_ctx, value[0],
\t\t\t\t\t  (wrqu->data.length == 2) ?
\t\t\t\t\t  value[1] : 0);""",
            ),
            (
                """\thdd_for_each_sta_ref(adapter->sta_info_list, sta_info,
\t\t\t     STA_INFO_SAP_GETASSOC_STAMACADDR) {
\t\tif (!qdf_is_macaddr_broadcast(&sta_info->sta_mac)) {
\t\t\tmemcpy(&buf[maclist_index], &sta_info->sta_mac,
\t\t\t       QDF_MAC_ADDR_SIZE);
\t\t\tmaclist_index += QDF_MAC_ADDR_SIZE;
\t\t\tleft -= QDF_MAC_ADDR_SIZE;
\t\t}
\t\thdd_put_sta_info_ref(&adapter->sta_info_list, &sta_info, true,
\t\t\t\t     STA_INFO_SAP_GETASSOC_STAMACADDR);
\t}""",
                """\thdd_for_each_sta_ref(adapter->sta_info_list, sta_info,
\t\t\t     STA_INFO_SAP_GETASSOC_STAMACADDR) {
\t\tif (!qdf_is_macaddr_broadcast(&sta_info->sta_mac)) {
\t\t\tif (left < QDF_MAC_ADDR_SIZE) {
\t\t\t\thdd_put_sta_info_ref(
\t\t\t\t\t&adapter->sta_info_list, &sta_info,
\t\t\t\t\ttrue, STA_INFO_SAP_GETASSOC_STAMACADDR);
\t\t\t\tbreak;
\t\t\t}
\t\t\tmemcpy(&buf[maclist_index], &sta_info->sta_mac,
\t\t\t       QDF_MAC_ADDR_SIZE);
\t\t\tmaclist_index += QDF_MAC_ADDR_SIZE;
\t\t\tleft -= QDF_MAC_ADDR_SIZE;
\t\t}
\t\thdd_put_sta_info_ref(&adapter->sta_info_list, &sta_info, true,
\t\t\t\t     STA_INFO_SAP_GETASSOC_STAMACADDR);
\t}""",
            ),
            (
                """\tuint8_t i, len;""",
                """\tuint8_t i;
\tsize_t len;""",
            ),
            (
                """\tuint32_t i;
\tenum qca_wlan_ac_type duration[QCA_WLAN_AC_ALL];
\tvoid *soc = cds_get_context(QDF_MODULE_ID_SOC);
\tstruct hdd_adapter *adapter;
\tstruct hdd_context *hdd_ctx;

\thdd_enter_dev(dev);

\tadapter = netdev_priv(dev);
\terrno = hdd_validate_adapter(adapter);
\tif (errno)
\t\treturn errno;

\thdd_ctx = WLAN_HDD_GET_CTX(adapter);
\terrno = wlan_hdd_validate_context(hdd_ctx);
\tif (errno)
\t\treturn errno;

\tif (!soc) {""",
                """\tuint32_t i;
\tenum qca_wlan_ac_type duration[QCA_WLAN_AC_ALL] = {0};
\tvoid *soc = cds_get_context(QDF_MODULE_ID_SOC);
\tstruct hdd_adapter *adapter;
\tstruct hdd_context *hdd_ctx;

\thdd_enter_dev(dev);

\tadapter = netdev_priv(dev);
\terrno = hdd_validate_adapter(adapter);
\tif (errno)
\t\treturn errno;

\thdd_ctx = WLAN_HDD_GET_CTX(adapter);
\terrno = wlan_hdd_validate_context(hdd_ctx);
\tif (errno)
\t\treturn errno;

\terrno = hdd_check_private_wext_control(hdd_ctx, info);
\tif (errno)
\t\treturn errno;

\tif (!soc) {""",
            ),
            (
                """\tif (wrqu->data.length >= MAC_ADDRESS_STR_LEN - 1) {
\t\tif (copy_from_user(macaddr_string,
\t\t\t\t   wrqu->data.pointer, MAC_ADDRESS_STR_LEN)) {
\t\t\thdd_err("failed to copy data to user buffer");
\t\t\treturn -EFAULT;
\t\t}
\t\tmacaddr_string[MAC_ADDRESS_STR_LEN - 1] = '\\0';

\t\tif (!mac_pton(macaddr_string, mac_address.bytes)) {
\t\t\thdd_err("String to Hex conversion Failed");
\t\t\treturn -EINVAL;
\t\t}
\t}""",
                """\tif (wrqu->data.length >= MAC_ADDRESS_STR_LEN - 1) {
\t\tif (copy_from_user(macaddr_string,
\t\t\t\t   wrqu->data.pointer,
\t\t\t\t   MAC_ADDRESS_STR_LEN - 1)) {
\t\t\thdd_err("failed to copy data to user buffer");
\t\t\treturn -EFAULT;
\t\t}
\t\tmacaddr_string[MAC_ADDRESS_STR_LEN - 1] = '\\0';

\t\tif (!mac_pton(macaddr_string, mac_address.bytes)) {
\t\t\thdd_err("String to Hex conversion Failed");
\t\t\treturn -EINVAL;
\t\t}
\t\tstatus = QDF_STATUS_SUCCESS;
\t}""",
            ),
            (
                """\tif (ret || !rssi_info) {
\t\twlan_cfg80211_mc_cp_stats_free_stats_event(rssi_info);
\t\treturn ret;
\t}""",
                """\tif (ret || !rssi_info) {
\t\twlan_cfg80211_mc_cp_stats_free_stats_event(rssi_info);
\t\treturn ret ? ret : -EINVAL;
\t}""",
            ),
        ],
    )

    # 17. wlan_hdd_ioctl.c (preserves COS17_HDD_ROAM_REFRESH_MS_FIX)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_ioctl.c",
        "COS17_R7_W1_HDD_IOCTL_FIX",
        "wlan_hdd_ioctl.c: fix cache_channel_lock deadlock, roam_ch OOB, and cckm_ie_len wraparound",
        [
            (
                """\t/* find the length of data */
\tend_ptr = in_ptr;
\twhile (('\\0' != *end_ptr)) {
\t\tend_ptr++;
\t\t++(*cckm_ie_len);
\t}
\tif (*cckm_ie_len <= 0)
\t\treturn -EINVAL;
\t/*
\t * Allocate the number of bytes based on the number of input characters
\t * whether it is even or odd.
\t * if the number of input characters are even, then we need N / 2 byte.
\t * if the number of input characters are odd, then we need do
\t * (N + 1) / 2 to compensate rounding off.
\t * For example, if N = 18, then (18 + 1) / 2 = 9 bytes are enough.
\t * If N = 19, then we need 10 bytes, hence (19 + 1) / 2 = 10 bytes
\t */
\t*cckm_ie = qdf_mem_malloc((*cckm_ie_len + 1) / 2);
\tif (!*cckm_ie)
\t\treturn -ENOMEM;

\t/*
\t * the buffer received from the upper layer is character buffer,
\t * we need to prepare the buffer taking 2 characters in to a U8 hex
\t * decimal number for example 7f0000f0...form a buffer to contain
\t * 7f in 0th location, 00 in 1st and f0 in 3rd location
\t */
\tfor (i = 0, j = 0; j < *cckm_ie_len; j += 2) {
\t\ttemp_u8 = (hex_to_bin(in_ptr[j]) << 4) |
\t\t\t   (hex_to_bin(in_ptr[j + 1]));
\t\t(*cckm_ie)[i++] = temp_u8;
\t}
\t*cckm_ie_len = i;""",
                """\t/* COS17_R7_W1_HDD_IOCTL_FIX */
\t/* find the length of data */
\tend_ptr = in_ptr;
\twhile (('\\0' != *end_ptr))
\t\tend_ptr++;

\tif (end_ptr <= in_ptr || (end_ptr - in_ptr) > 510)
\t\treturn -EINVAL;

\t*cckm_ie = qdf_mem_malloc(((end_ptr - in_ptr) + 1) / 2);
\tif (!*cckm_ie)
\t\treturn -ENOMEM;

\tfor (i = 0, j = 0; j < (end_ptr - in_ptr); j += 2) {
\t\tif (j + 1 == (end_ptr - in_ptr))
\t\t\ttemp_u8 = hex_to_bin(in_ptr[j]);
\t\telse
\t\t\ttemp_u8 = (hex_to_bin(in_ptr[j]) << 4) |
\t\t\t\t  (hex_to_bin(in_ptr[j + 1]));
\t\t(*cckm_ie)[i++] = temp_u8;
\t}
\t*cckm_ie_len = i;""",
            ),
            (
                """\thdd_debug("roam scan ch list event received : vdev_id:%d command resp: %d",
\t\t  roam_ch->vdev_id, roam_ch->command_resp);
\t/**
\t * If command response is set in the response message, then it is
\t * getroamscanchannels command response else this event is asyncronous
\t * event raised by firmware.
\t */
\tif (!roam_ch->command_resp) {
\t\tlen = roam_ch->num_channels * sizeof(roam_ch->chan_list[0]);
\t\tif (!len) {
\t\t\thdd_err("Invalid len");
\t\t\treturn;
\t\t}
\t\tevent = (uint8_t *)qdf_mem_malloc(len);
\t\tif (!event)
\t\t\treturn;

\t\tfreq = (uint32_t *)event;
\t\tfor (i = 0; i < roam_ch->num_channels &&
\t\t     i < WNI_CFG_VALID_CHANNEL_LIST_LEN; i++) {
\t\t\tfreq[i] = roam_ch->chan_list[i];
\t\t}

\t\thdd_send_roam_scan_ch_list_event(hdd_ctx, roam_ch->vdev_id,
\t\t\t\t\t\t len, event);
\t\tqdf_mem_free(event);
\t\treturn;
\t}

\trequest = osif_request_get(context);
\tif (!request) {
\t\thdd_err("Obsolete request");
\t\treturn;
\t}
\tpriv = osif_request_priv(request);

\tpriv->roam_ch.num_channels = roam_ch->num_channels;
\tfor (i = 0; i < priv->roam_ch.num_channels &&
\t     i < WNI_CFG_VALID_CHANNEL_LIST_LEN; i++)
\t\tpriv->roam_ch.chan_list[i] = roam_ch->chan_list[i];""",
                """\tif (!roam_ch) {
\t\thdd_err("roam_ch is NULL");
\t\treturn;
\t}

\thdd_debug("roam scan ch list event received : vdev_id:%d command resp: %d",
\t\t  roam_ch->vdev_id, roam_ch->command_resp);
\t/**
\t * If command response is set in the response message, then it is
\t * getroamscanchannels command response else this event is asyncronous
\t * event raised by firmware.
\t */
\tif (!roam_ch->command_resp) {
\t\tuint32_t num_ch = QDF_MIN((uint32_t)roam_ch->num_channels,
\t\t\t\t\t  (uint32_t)WNI_CFG_VALID_CHANNEL_LIST_LEN);

\t\tlen = num_ch * sizeof(roam_ch->chan_list[0]);
\t\tif (!len) {
\t\t\thdd_err("Invalid len");
\t\t\treturn;
\t\t}
\t\tevent = (uint8_t *)qdf_mem_malloc(len);
\t\tif (!event)
\t\t\treturn;

\t\tfreq = (uint32_t *)event;
\t\tfor (i = 0; i < num_ch; i++) {
\t\t\tfreq[i] = roam_ch->chan_list[i];
\t\t}

\t\thdd_send_roam_scan_ch_list_event(hdd_ctx, roam_ch->vdev_id,
\t\t\t\t\t\t len, event);
\t\tqdf_mem_free(event);
\t\treturn;
\t}

\trequest = osif_request_get(context);
\tif (!request) {
\t\thdd_err("Obsolete request");
\t\treturn;
\t}
\tpriv = osif_request_priv(request);

\tpriv->roam_ch.num_channels = QDF_MIN((uint32_t)roam_ch->num_channels,
\t\t\t\t\t     (uint32_t)WNI_CFG_VALID_CHANNEL_LIST_LEN);
\tfor (i = 0; i < priv->roam_ch.num_channels; i++)
\t\tpriv->roam_ch.chan_list[i] = roam_ch->chan_list[i];""",
            ),
            (
                """\tchan_freq_list = qdf_mem_malloc(num_channels * sizeof(qdf_freq_t));
\tif (!chan_freq_list)
\t\treturn -ENOMEM;""",
                """\tchan_freq_list = qdf_mem_malloc(num_channels * sizeof(qdf_freq_t));
\tif (!chan_freq_list) {
\t\tret = -ENOMEM;
\t\tgoto parse_failed;
\t}""",
            ),
        ],
    )

    # 18. wlan_hdd_lpass.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_lpass.c",
        "COS17_R7_W1_HDD_LPASS_FIX",
        "wlan_hdd_lpass.c: fix 6GHz chan_freq_list heap overflow (157 vs 128) and NULL chip_name deref",
        [
            (
                """\tchan_freq_list =
\t\tqdf_mem_malloc(sizeof(uint32_t) * WLAN_SVC_MAX_NUM_CHAN);
\tif (!chan_freq_list)
\t\treturn -ENOMEM;

\tchan_freq_len = WLAN_SVC_MAX_NUM_CHAN;
\tsme_get_cfg_valid_channels(chan_freq_list, &chan_freq_len);

\tdata->numChannels = 0;
\tfor (i = 0; i < chan_freq_len; i++) {
\t\tif (!wls_6ghz_capable &&
\t\t    wlan_reg_is_6ghz_chan_freq(chan_freq_list[i]))
\t\t\tcontinue;

\t\tchan_id = wlan_reg_freq_to_chan(hdd_ctx->pdev,
\t\t\t\t\t\tchan_freq_list[i]);
\t\tif (!chan_id)
\t\t\tcontinue;

\t\tchan_info = &data->channel_info[data->numChannels];
\t\tdata->channel_list[data->numChannels] = chan_id;
\t\tchan_info->chan_id = chan_id;
\t\twlan_hdd_get_channel_info(hdd_ctx,
\t\t\t\t\t  chan_info,
\t\t\t\t\t  chan_freq_list[i]);
\t\tdata->numChannels++;
\t}""",
                """\t/* COS17_R7_W1_HDD_LPASS_FIX */
\tchan_freq_list =
\t\tqdf_mem_malloc(sizeof(uint32_t) * CFG_VALID_CHANNEL_LIST_LEN);
\tif (!chan_freq_list)
\t\treturn -ENOMEM;

\tchan_freq_len = CFG_VALID_CHANNEL_LIST_LEN;
\tstatus = sme_get_cfg_valid_channels(chan_freq_list, &chan_freq_len);
\tif (QDF_IS_STATUS_ERROR(status))
\t\tchan_freq_len = 0;
\telse if (chan_freq_len > CFG_VALID_CHANNEL_LIST_LEN)
\t\tchan_freq_len = CFG_VALID_CHANNEL_LIST_LEN;

\tdata->numChannels = 0;
\tfor (i = 0; i < chan_freq_len &&
\t     data->numChannels < WLAN_SVC_MAX_NUM_CHAN; i++) {
\t\tif (!wls_6ghz_capable &&
\t\t    wlan_reg_is_6ghz_chan_freq(chan_freq_list[i]))
\t\t\tcontinue;

\t\tchan_id = wlan_reg_freq_to_chan(hdd_ctx->pdev,
\t\t\t\t\t\tchan_freq_list[i]);
\t\tif (!chan_id)
\t\t\tcontinue;

\t\tchan_info = &data->channel_info[data->numChannels];
\t\tdata->channel_list[data->numChannels] = chan_id;
\t\tchan_info->chan_id = chan_id;
\t\twlan_hdd_get_channel_info(hdd_ctx,
\t\t\t\t\t  chan_info,
\t\t\t\t\t  chan_freq_list[i]);
\t\tdata->numChannels++;
\t}""",
            ),
            (
                """\tif (!data) {
\t\thdd_err("invalid data pointer");
\t\treturn -EINVAL;
\t}

\tdata->chip_id = chip_id;
\tstrlcpy(data->chip_name, chip_name, WLAN_SVC_MAX_STR_LEN);
\tif (strncmp(chip_name, "Unknown", 7))""",
                """\tif (!data) {
\t\thdd_err("invalid data pointer");
\t\treturn -EINVAL;
\t}

\tif (!chip_name)
\t\tchip_name = "Unknown";

\tdata->chip_id = chip_id;
\tstrlcpy(data->chip_name, chip_name, WLAN_SVC_MAX_STR_LEN);
\tif (strncmp(chip_name, "Unknown", 7))""",
            ),
        ],
    )

    # 19. wlan_hdd_main.c (preserves COS17_R2_WLAN_HDD_CTRL_FIX)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_main.c",
        "COS17_R7_W1_HDD_MAIN_FIX",
        "wlan_hdd_main.c: fix NULL hdd_ctx/soc/frameBuf, mgmt_frame OOB/stack overflow, vdev_create/features_init errno",
        [
            (
                """\tstruct hdd_context *hdd_ctx = cds_get_context(QDF_MODULE_ID_HDD);
\twlan_net_dev_ref_dbgid dbgid =
\t\t\t\tNET_DEV_HOLD_IS_CHAN_SWITCH_IN_PROGRESS;

\thdd_for_each_adapter_dev_held_safe(hdd_ctx, adapter, next_adapter,""",
                """\t/* COS17_R7_W1_HDD_MAIN_FIX */
\tstruct hdd_context *hdd_ctx = cds_get_context(QDF_MODULE_ID_HDD);
\twlan_net_dev_ref_dbgid dbgid =
\t\t\t\tNET_DEV_HOLD_IS_CHAN_SWITCH_IN_PROGRESS;

\tif (!hdd_ctx)
\t\treturn false;

\thdd_for_each_adapter_dev_held_safe(hdd_ctx, adapter, next_adapter,""",
            ),
            (
                """\t\tvdev = hdd_objmgr_get_vdev(adapter);
\t\tif (!vdev)
\t\t\tgoto hdd_vdev_destroy_procedure;""",
                """\t\tvdev = hdd_objmgr_get_vdev(adapter);
\t\tif (!vdev) {
\t\t\terrno = -EINVAL;
\t\t\tgoto hdd_vdev_destroy_procedure;
\t\t}""",
            ),
            (
                """\tstruct hdd_adapter *adapter, *next_adapter = NULL;
\twlan_net_dev_ref_dbgid dbgid = NET_DEV_HOLD_GET_ADAPTER_BY_VDEV;

\thdd_for_each_adapter_dev_held_safe(hdd_ctx, adapter, next_adapter,""",
                """\tstruct hdd_adapter *adapter, *next_adapter = NULL;
\twlan_net_dev_ref_dbgid dbgid = NET_DEV_HOLD_GET_ADAPTER_BY_VDEV;

\tif (!hdd_ctx)
\t\treturn NULL;

\thdd_for_each_adapter_dev_held_safe(hdd_ctx, adapter, next_adapter,""",
            ),
            (
                """\t\tif (qdf_atomic_read(&hdd_ctx->low_tput_gro_enable) &&
\t\t    hdd_ctx->enable_dp_rx_threads) {
\t\t\t/* flush pending rx pkts when LOW->IDLE */
\t\t\thdd_debug("flush queued GRO pkts");
\t\t\tfor (i = 0; i < cdp_get_num_rx_contexts(soc); i++) {""",
                """\t\tif (soc && qdf_atomic_read(&hdd_ctx->low_tput_gro_enable) &&
\t\t    hdd_ctx->enable_dp_rx_threads) {
\t\t\t/* flush pending rx pkts when LOW->IDLE */
\t\t\thdd_debug("flush queued GRO pkts");
\t\t\tfor (i = 0; i < cdp_get_num_rx_contexts(soc); i++) {""",
            ),
            (
                """\tstruct ieee80211_mgmt *mgmt =
\t\t(struct ieee80211_mgmt *)frame_ind->frameBuf;
\tQDF_STATUS status;
\tstruct wlan_objmgr_vdev *vdev;
\twlan_net_dev_ref_dbgid dbgid = NET_DEV_HOLD_INDICATE_MGMT_FRAME;

\thdd_ctx = cds_get_context(QDF_MODULE_ID_HDD);
\tif (wlan_hdd_validate_context(hdd_ctx))
\t\treturn;

\tif (frame_ind->frame_len < ieee80211_hdrlen(mgmt->frame_control)) {
\t\thdd_err(" Invalid frame length");
\t\treturn;
\t}

\tif (SME_SESSION_ID_ANY == frame_ind->sessionId) {
\t\tfor (i = 0; i < WLAN_MAX_VDEVS; i++) {
\t\t\tadapter =
\t\t\t\thdd_get_adapter_by_vdev(hdd_ctx, i);
\t\t\tif (adapter)
\t\t\t\tbreak;
\t\t}
\t} else if (SME_SESSION_ID_BROADCAST == frame_ind->sessionId) {
\t\tnum_adapters = 0;
\t\thdd_for_each_adapter_dev_held_safe(hdd_ctx, adapter,
\t\t\t\t\t\t   next_adapter, dbgid) {
\t\t\tvdev_id[num_adapters] = adapter->vdev_id;
\t\t\tnum_adapters++;
\t\t\t/* dev_put has to be done here */
\t\t\thdd_adapter_dev_put_debug(adapter, dbgid);
\t\t}""",
                """\tstruct ieee80211_mgmt *mgmt;
\tQDF_STATUS status;
\tstruct wlan_objmgr_vdev *vdev;
\twlan_net_dev_ref_dbgid dbgid = NET_DEV_HOLD_INDICATE_MGMT_FRAME;

\thdd_ctx = cds_get_context(QDF_MODULE_ID_HDD);
\tif (wlan_hdd_validate_context(hdd_ctx))
\t\treturn;

\tif (!frame_ind || frame_ind->frame_len < sizeof(__le16)) {
\t\thdd_err("Invalid frame_ind");
\t\treturn;
\t}
\tmgmt = (struct ieee80211_mgmt *)frame_ind->frameBuf;

\tif (frame_ind->frame_len < ieee80211_hdrlen(mgmt->frame_control)) {
\t\thdd_err(" Invalid frame length");
\t\treturn;
\t}

\tif (SME_SESSION_ID_ANY == frame_ind->sessionId) {
\t\tfor (i = 0; i < WLAN_MAX_VDEVS; i++) {
\t\t\tadapter =
\t\t\t\thdd_get_adapter_by_vdev(hdd_ctx, i);
\t\t\tif (adapter)
\t\t\t\tbreak;
\t\t}
\t} else if (SME_SESSION_ID_BROADCAST == frame_ind->sessionId) {
\t\tnum_adapters = 0;
\t\thdd_for_each_adapter_dev_held_safe(hdd_ctx, adapter,
\t\t\t\t\t\t   next_adapter, dbgid) {
\t\t\tif (num_adapters < WLAN_MAX_VDEVS) {
\t\t\t\tvdev_id[num_adapters] = adapter->vdev_id;
\t\t\t\tnum_adapters++;
\t\t\t}
\t\t\t/* dev_put has to be done here */
\t\t\thdd_adapter_dev_put_debug(adapter, dbgid);
\t\t}""",
            ),
            (
                """\tstatus = ucfg_mlme_is_rf_test_mode_enabled(hdd_ctx->psoc,
\t\t\t\t\t\t   &rf_test_mode);
\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\thdd_err("Get rf test mode failed");
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tif (!rf_test_mode) {
\t\twlan_cm_set_check_6ghz_security(hdd_ctx->psoc, true);
\t\twlan_cm_set_6ghz_key_mgmt_mask(hdd_ctx->psoc,
\t\t\t\t\t       ALLOWED_KEYMGMT_6G_MASK);
\t}

\tstatus = ucfg_mlme_is_standard_6ghz_conn_policy_enabled(hdd_ctx->psoc,
\t\t\t\t\t\t\t&std_6ghz_conn_policy);

\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\thdd_err("Get 6ghz standard connection policy failed");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tstatus = ucfg_mlme_is_rf_test_mode_enabled(hdd_ctx->psoc,
\t\t\t\t\t\t   &rf_test_mode);
\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\thdd_err("Get rf test mode failed");
\t\treturn -EINVAL;
\t}
\tif (!rf_test_mode) {
\t\twlan_cm_set_check_6ghz_security(hdd_ctx->psoc, true);
\t\twlan_cm_set_6ghz_key_mgmt_mask(hdd_ctx->psoc,
\t\t\t\t\t       ALLOWED_KEYMGMT_6G_MASK);
\t}

\tstatus = ucfg_mlme_is_standard_6ghz_conn_policy_enabled(hdd_ctx->psoc,
\t\t\t\t\t\t\t&std_6ghz_conn_policy);

\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\thdd_err("Get 6ghz standard connection policy failed");
\t\treturn -EINVAL;
\t}""",
            ),
        ],
    )

    # 20. wlan_hdd_nan_datapath.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_nan_datapath.c",
        "COS17_R7_W1_HDD_NDP_FIX",
        "wlan_hdd_nan_datapath.c: fix XOR self-swap zeroing, NULL checks, peer leak, and raw adapter->vdev",
        [
            (
                """static void hdd_swap_frequencies(uint32_t *a, uint32_t *b)
{
\t*b ^= *a;
\t*a ^= *b;
\t*b ^= *a;
}""",
                """/* COS17_R7_W1_HDD_NDP_FIX */
static void hdd_swap_frequencies(uint32_t *a, uint32_t *b)
{
\tif (a == b)
\t\treturn;
\t*b ^= *a;
\t*a ^= *b;
\t*b ^= *a;
}""",
            ),
            (
                """\tif (roam_status == eCSR_ROAM_NDP_STATUS_UPDATE) {
\t\tswitch (roam_result) {
\t\tcase eCSR_ROAM_RESULT_NDI_CREATE_RSP:""",
                """\tif (!roam_info) {
\t\thdd_err("roam_info is NULL");
\t\treturn;
\t}

\tif (roam_status == eCSR_ROAM_NDP_STATUS_UPDATE) {
\t\tswitch (roam_result) {
\t\tcase eCSR_ROAM_RESULT_NDI_CREATE_RSP:""",
            ),
            (
                """\troam_info = qdf_mem_malloc(sizeof(*roam_info));
\tif (!roam_info)
\t\treturn;

\tif (ndi_rsp->status == QDF_STATUS_SUCCESS) {""",
                """\tif (!ndi_rsp) {
\t\thdd_err("ndi_rsp is NULL");
\t\treturn;
\t}

\troam_info = qdf_mem_malloc(sizeof(*roam_info));
\tif (!roam_info)
\t\treturn;

\tif (ndi_rsp->status == QDF_STATUS_SUCCESS) {""",
            ),
            (
                """\troam_info = qdf_mem_malloc(sizeof(*roam_info));
\tif (!roam_info)
\t\treturn -ENOMEM;""",
                """\troam_info = qdf_mem_malloc(sizeof(*roam_info));
\tif (!roam_info) {
\t\thdd_delete_peer(sta_ctx, peer_mac_addr);
\t\treturn -ENOMEM;
\t}""",
            ),
            (
                """\thdd_delete_peer(sta_ctx, peer_mac_addr);

\tucfg_nan_clear_peer_mc_list(hdd_ctx->psoc, adapter->vdev,
\t\t\t\t    peer_mac_addr);""",
                """\thdd_delete_peer(sta_ctx, peer_mac_addr);

\t{
\t\tstruct wlan_objmgr_vdev *vdev = hdd_objmgr_get_vdev(adapter);

\t\tif (vdev) {
\t\t\tucfg_nan_clear_peer_mc_list(hdd_ctx->psoc, vdev,
\t\t\t\t\t\t    peer_mac_addr);
\t\t\thdd_objmgr_put_vdev(vdev);
\t\t}
\t}""",
            ),
        ],
    )

    # 21. wlan_hdd_napi.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_napi.c",
        "COS17_R7_W1_HDD_NAPI_FIX",
        "wlan_hdd_napi.c: guard NULL napid->napis[i] in hdd_clear_napi_stats",
        [
            (
                """\tfor (i = 0; i < CE_COUNT_MAX; i++)
\t\tif (napid->ce_map & (0x01 << i)) {
\t\t\tnapii = napid->napis[i];
\t\t\tfor (j = 0; j < NR_CPUS; j++) {""",
                """\t/* COS17_R7_W1_HDD_NAPI_FIX */
\tfor (i = 0; i < CE_COUNT_MAX; i++)
\t\tif (napid->ce_map & (0x01 << i)) {
\t\t\tnapii = napid->napis[i];
\t\t\tif (!napii)
\t\t\t\tcontinue;
\t\t\tfor (j = 0; j < NR_CPUS; j++) {""",
            ),
        ],
    )

    # 22. wlan_hdd_object_manager.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_object_manager.c",
        "COS17_R7_W1_OBJMGR_FIX",
        "wlan_hdd_object_manager.c: fix pdev ref leak / dangling ospriv and pass peer_state",
        [
            (
                """\tstatus = target_if_alloc_pdev_tgt_info(pdev);
\tif (status != QDF_STATUS_SUCCESS) {
\t\thdd_err("pdev tgt info alloc failed");
\t\tgoto pdev_destroy;
\t}

\thdd_ctx->pdev = pdev;
\tsme_store_pdev(hdd_ctx->mac_handle, hdd_ctx->pdev);
\thdd_init_pdev_os_priv(hdd_ctx, priv);
\treturn 0;

pdev_destroy:
\twlan_objmgr_pdev_obj_delete(pdev);
free_priv:
\tqdf_mem_free(priv);""",
                """\t/* COS17_R7_W1_OBJMGR_FIX */
\tstatus = target_if_alloc_pdev_tgt_info(pdev);
\tif (status != QDF_STATUS_SUCCESS) {
\t\thdd_err("pdev tgt info alloc failed");
\t\twlan_objmgr_pdev_release_ref(pdev, WLAN_HDD_ID_OBJ_MGR);
\t\tgoto pdev_destroy;
\t}

\thdd_ctx->pdev = pdev;
\tsme_store_pdev(hdd_ctx->mac_handle, hdd_ctx->pdev);
\thdd_init_pdev_os_priv(hdd_ctx, priv);
\treturn 0;

pdev_destroy:
\twlan_pdev_reset_ospriv(pdev);
\twlan_objmgr_pdev_obj_delete(pdev);
free_priv:
\tqdf_mem_free(priv);""",
            ),
            (
                """\twlan_peer_obj_lock(peer);
\twlan_peer_mlme_set_state(peer, WLAN_ASSOC_STATE);
\twlan_peer_obj_unlock(peer);""",
                """\twlan_peer_obj_lock(peer);
\twlan_peer_mlme_set_state(peer, peer_state);
\twlan_peer_obj_unlock(peer);""",
            ),
        ],
    )

    # 23. wlan_hdd_oemdata.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_oemdata.c",
        "COS17_R7_W1_OEMDATA_FIX",
        "wlan_hdd_oemdata.c: validate hdd_ctx before adapter lookup and put osif_request on OOM",
        [
            (
                """\tstruct hdd_context *hdd_ctx = cds_get_context(QDF_MODULE_ID_HDD);
\tstruct hdd_adapter *hdd_adapter = hdd_get_adapter_by_vdev(hdd_ctx,
\t\t\t\t\t\t\t\t  vdev_id);
\thdd_enter();

\tret = wlan_hdd_validate_context(hdd_ctx);
\tif (ret)
\t\treturn;

\tif (hdd_validate_adapter(hdd_adapter))""",
                """\t/* COS17_R7_W1_OEMDATA_FIX */
\tstruct hdd_context *hdd_ctx = cds_get_context(QDF_MODULE_ID_HDD);
\tstruct hdd_adapter *hdd_adapter;

\thdd_enter();

\tret = wlan_hdd_validate_context(hdd_ctx);
\tif (ret)
\t\treturn;

\thdd_adapter = hdd_get_adapter_by_vdev(hdd_ctx, vdev_id);
\tif (hdd_validate_adapter(hdd_adapter))""",
            ),
            (
                """\t\toem_data = osif_request_priv(request);
\t\toem_data->data_len = oem_event_data->data_len;
\t\toem_data->data = qdf_mem_malloc(oem_data->data_len);
\t\tif (!oem_data->data)
\t\t\treturn;""",
                """\t\toem_data = osif_request_priv(request);
\t\toem_data->data = qdf_mem_malloc(oem_event_data->data_len);
\t\tif (!oem_data->data) {
\t\t\toem_data->data_len = 0;
\t\t\tosif_request_put(request);
\t\t\treturn;
\t\t}
\t\toem_data->data_len = oem_event_data->data_len;""",
            ),
        ],
    )

    # 24. wlan_hdd_p2p.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_p2p.c",
        "COS17_R7_W1_HDD_P2P_FIX",
        "wlan_hdd_p2p.c: fix mgmt frame DA OOB read, NULL adapter->dev, MAC pool leak, MCC error sentinel",
        [
            (
                """\tstruct hdd_adapter *adapter = NULL;
\tbool p2p_dev_addr_admin = false;
\tenum QDF_OPMODE mode;
\tQDF_STATUS status;
\tstruct wlan_objmgr_vdev *vdev;
\tint ret;""",
                """\t/* COS17_R7_W1_HDD_P2P_FIX */
\tstruct hdd_adapter *adapter = NULL;
\tbool p2p_dev_addr_admin = false;
\tenum QDF_OPMODE mode;
\tQDF_STATUS status;
\tstruct wlan_objmgr_vdev *vdev;
\tuint8_t *device_address = NULL;
\tint ret;""",
            ),
            (
                """\t} else {
\t\tuint8_t *device_address;
\t\tif (strnstr(name, "p2p", 3) && mode == QDF_STA_MODE) {""",
                """\t} else {
\t\tif (strnstr(name, "p2p", 3) && mode == QDF_STA_MODE) {""",
            ),
            (
                """close_adapter:
\thdd_close_adapter(hdd_ctx, adapter, true);

\treturn ERR_PTR(-EINVAL);""",
                """close_adapter:
\thdd_close_adapter(hdd_ctx, adapter, true);
\tif (device_address)
\t\twlan_hdd_release_intf_addr(hdd_ctx, device_address);

\treturn ERR_PTR(-EINVAL);""",
            ),
            (
                """\tif (!frm_len) {
\t\thdd_err("Frame Length is Invalid ZERO");
\t\treturn;
\t}

\tif (!pb_frames) {
\t\thdd_err("pbFrames is NULL");
\t\treturn;
\t}""",
                """\tif (frm_len < WLAN_HDD_80211_FRM_DA_OFFSET + QDF_MAC_ADDR_SIZE) {
\t\thdd_err("Frame Length %u is too short", frm_len);
\t\treturn;
\t}

\tif (!pb_frames) {
\t\thdd_err("pbFrames is NULL");
\t\treturn;
\t}""",
            ),
            (
                """void hdd_indicate_mgmt_frame_to_user(struct hdd_adapter *adapter,
\t\t\t\t     uint32_t frm_len, uint8_t *pb_frames,
\t\t\t\t     uint8_t frame_type, uint32_t rx_freq,
\t\t\t\t     int8_t rx_rssi, enum rxmgmt_flags rx_flags)
{
\tint errno;
\tstruct osif_vdev_sync *vdev_sync;

\terrno = osif_vdev_sync_op_start(adapter->dev, &vdev_sync);""",
                """void hdd_indicate_mgmt_frame_to_user(struct hdd_adapter *adapter,
\t\t\t\t     uint32_t frm_len, uint8_t *pb_frames,
\t\t\t\t     uint8_t frame_type, uint32_t rx_freq,
\t\t\t\t     int8_t rx_rssi, enum rxmgmt_flags rx_flags)
{
\tint errno;
\tstruct osif_vdev_sync *vdev_sync;

\tif (!adapter || !adapter->dev)
\t\treturn;

\terrno = osif_vdev_sync_op_start(adapter->dev, &vdev_sync);""",
            ),
            (
                """\t\tset_value = set_first_connection_operating_channel(
\t\t\thdd_ctx, set_value, adapter->device_mode);

\t\tset_value = set_second_connection_operating_channel(
\t\t\thdd_ctx, set_value, adapter->vdev_id);


\t\tret = wlan_hdd_send_p2p_quota(adapter, set_value);""",
                """\t\tset_value = set_first_connection_operating_channel(
\t\t\thdd_ctx, set_value, adapter->device_mode);
\t\tif (set_value == (uint32_t)-EINVAL)
\t\t\treturn -EINVAL;

\t\tset_value = set_second_connection_operating_channel(
\t\t\thdd_ctx, set_value, adapter->vdev_id);
\t\tif (set_value == (uint32_t)-EINVAL)
\t\t\treturn -EINVAL;

\t\tret = wlan_hdd_send_p2p_quota(adapter, set_value);""",
            ),
            (
                """\t\tset_value = set_first_connection_operating_channel(
\t\t\thdd_ctx, set_value, adapter->device_mode);

\t\twlan_hdd_send_mcc_latency(adapter, set_value);""",
                """\t\tset_value = set_first_connection_operating_channel(
\t\t\thdd_ctx, set_value, adapter->device_mode);
\t\tif (set_value == -EINVAL)
\t\t\treturn;

\t\twlan_hdd_send_mcc_latency(adapter, set_value);""",
            ),
        ],
    )

    # 25. wlan_hdd_packet_filter.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_packet_filter.c",
        "COS17_R7_W1_PKT_FILTER_FIX",
        "wlan_hdd_packet_filter.c: cap packet_filter_default_rules index at MAX_NUM_PACKET_FILTERS",
        [
            (
                """\twhile (filters != 0) {
\t\tif (filters & 0x1) {
\t\t\thdd_err("setting filter[%d], of id = %d",
\t\t\t\ti+1, filter_id);
\t\t\tpacket_filter_default_rules[i].filter_id = filter_id;""",
                """\t/* COS17_R7_W1_PKT_FILTER_FIX */
\twhile (filters != 0 && i < MAX_NUM_PACKET_FILTERS) {
\t\tif (filters & 0x1) {
\t\t\thdd_err("setting filter[%d], of id = %d",
\t\t\t\ti+1, filter_id);
\t\t\tpacket_filter_default_rules[i].filter_id = filter_id;""",
            ),
            (
                """\twhile (filters != 0) {
\t\tif (filters & 0x1) {
\t\t\thdd_err("Clearing filter[%d], of id = %d",""",
                """\twhile (filters != 0 && i < MAX_NUM_PACKET_FILTERS) {
\t\tif (filters & 0x1) {
\t\t\thdd_err("Clearing filter[%d], of id = %d",""",
            ),
        ],
    )

    # 26. wlan_hdd_power.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_power.c",
        "COS17_R7_W1_HDD_POWER_FIX",
        "wlan_hdd_power.c: fix NULL adapter/wdev->netdev/ani derefs, ANI copy OOB, and uninit stack vars",
        [
            (
                """\tbool bug_on_reinit_failure = CFG_BUG_ON_REINIT_FAILURE_DEFAULT;
\tbool value;""",
                """\t/* COS17_R7_W1_HDD_POWER_FIX */
\tbool bug_on_reinit_failure = CFG_BUG_ON_REINIT_FAILURE_DEFAULT;
\tbool value = false;""",
            ),
            (
                """\thdd_init_scan_reject_params(hdd_ctx);

\tcomplete(&adapter->roaming_comp_var);
\thdd_ctx->bt_coex_mode_set = false;""",
                """\thdd_init_scan_reject_params(hdd_ctx);

\tif (adapter)
\t\tcomplete(&adapter->roaming_comp_var);
\thdd_ctx->bt_coex_mode_set = false;""",
            ),
            (
                """\tbool is_bmps_enabled;""",
                """\tbool is_bmps_enabled = false;""",
            ),
            (
                """\tif (!wdev) {
\t\thdd_err("wdev is null, set tx power failed");
\t\treturn -EIO;
\t}

\tadapter = WLAN_HDD_GET_PRIV_PTR(wdev->netdev);""",
                """\tif (!wdev || !wdev->netdev) {
\t\thdd_err("wdev or netdev is null, set tx power failed");
\t\treturn -EIO;
\t}

\tadapter = WLAN_HDD_GET_PRIV_PTR(wdev->netdev);""",
            ),
            (
                """\t/* propagate response back to requesting thread */
\tpriv = osif_request_priv(request);
\tpriv->ani = qdf_mem_malloc(min_recv_freqs *
\t\t\t\t   sizeof(struct wmi_host_ani_level_event));
\tif (!priv->ani)
\t\tgoto complete;

\tpriv->num_freq = min_recv_freqs;
\tqdf_mem_copy(priv->ani, ani,
\t\t     min_recv_freqs * sizeof(struct wmi_host_ani_level_event));""",
                """\t/* propagate response back to requesting thread */
\tpriv = osif_request_priv(request);
\tif (!ani || !min_recv_freqs)
\t\tgoto complete;

\tpriv->ani = qdf_mem_malloc(min_recv_freqs *
\t\t\t\t   sizeof(struct wmi_host_ani_level_event));
\tif (!priv->ani)
\t\tgoto complete;

\tpriv->num_freq = min_recv_freqs;
\tqdf_mem_copy(priv->ani, ani,
\t\t     min_recv_freqs * sizeof(struct wmi_host_ani_level_event));""",
            ),
            (
                """\tpriv = osif_request_priv(request);

\tqdf_mem_copy(ani, priv->ani, sizeof(struct wmi_host_ani_level_event) *
\t\t     priv->num_freq);""",
                """\tpriv = osif_request_priv(request);
\tif (!priv->ani || !priv->num_freq) {
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto complete;
\t}

\tqdf_mem_copy(ani, priv->ani, sizeof(struct wmi_host_ani_level_event) *
\t\t     QDF_MIN(priv->num_freq, num_freqs));""",
            ),
            (
                """\tstruct hdd_context *hdd_ctx = (struct hdd_context *) wiphy_priv(wiphy);
\tstruct net_device *ndev = wdev->netdev;
\tstruct hdd_adapter *adapter = WLAN_HDD_GET_PRIV_PTR(ndev);
\tint status;
\tstruct hdd_station_ctx *sta_ctx;
\tstatic bool is_rate_limited;
\tstruct wlan_objmgr_vdev *vdev;

\thdd_enter_dev(ndev);""",
                """\tstruct hdd_context *hdd_ctx = (struct hdd_context *) wiphy_priv(wiphy);
\tstruct net_device *ndev;
\tstruct hdd_adapter *adapter;
\tint status;
\tstruct hdd_station_ctx *sta_ctx;
\tstatic bool is_rate_limited;
\tstruct wlan_objmgr_vdev *vdev;

\tif (!wdev || !wdev->netdev)
\t\treturn -EINVAL;

\tndev = wdev->netdev;
\tadapter = WLAN_HDD_GET_PRIV_PTR(ndev);
\thdd_enter_dev(ndev);""",
            ),
        ],
    )

    # 27. wlan_hdd_regulatory.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_regulatory.c",
        "COS17_R7_W1_REGULATORY_FIX",
        "wlan_hdd_regulatory.c: fix unsafe_channel_list OOB, MAX_REG_RULES cap, NULL derefs, event leak, uninit vars",
        [
            (
                """\tuint8_t enable_srd_chan;
\tbool enable_5dot9_ghz_chan;""",
                """\t/* COS17_R7_W1_REGULATORY_FIX */
\tuint8_t enable_srd_chan = 0;
\tbool enable_5dot9_ghz_chan = false;""",
            ),
            (
                """\tbool indoor_support;""",
                """\tbool indoor_support = false;""",
            ),
            (
                """\tstruct hdd_context *hdd_ctx = wiphy_priv(wiphy);
\tchar country[REG_ALPHA2_LEN + 1] = {0};

\thdd_debug("country: %c%c, initiator %d, dfs_region: %d",""",
                """\tstruct hdd_context *hdd_ctx = wiphy_priv(wiphy);
\tchar country[REG_ALPHA2_LEN + 1] = {0};

\tif (!request || wlan_hdd_validate_context(hdd_ctx))
\t\treturn;

\thdd_debug("country: %c%c, initiator %d, dfs_region: %d",""",
            ),
            (
                """\tuint8_t i;

\t/* Basic sanity */
\tif (!hdd_ctxt) {
\t\thdd_err("Invalid arguments");
\t\treturn;
\t}

\tmutex_lock(&hdd_ctxt->avoid_freq_lock);
\tqdf_mem_copy(&hdd_ctxt->coex_avoid_freq_list, avoid_freq_list,
\t\t\tsizeof(struct ch_avoid_ind_type));
\tmutex_unlock(&hdd_ctxt->avoid_freq_lock);

\tif (hdd_clone_local_unsafe_chan(hdd_ctxt,
\t\t\t\t\t&local_unsafe_list,
\t\t\t\t\t&local_unsafe_list_count) != 0) {
\t\thdd_err("failed to clone cur unsafe chan list");
\t\treturn;
\t}

\t/* clear existing unsafe channel cache */
\thdd_ctxt->unsafe_channel_count = 0;
\tqdf_mem_zero(hdd_ctxt->unsafe_channel_list,
\t\t\t\t\tsizeof(hdd_ctxt->unsafe_channel_list));

\thdd_ctxt->unsafe_channel_count = unsafe_chan_list->chan_cnt;

\tfor (i = 0; i < unsafe_chan_list->chan_cnt; i++) {
\t\thdd_ctxt->unsafe_channel_list[i] =
\t\t\t\tunsafe_chan_list->chan_freq_list[i];
\t}""",
                """\tuint16_t i, chan_cnt;

\t/* Basic sanity */
\tif (!hdd_ctxt || !unsafe_chan_list || !avoid_freq_list) {
\t\thdd_err("Invalid arguments");
\t\treturn;
\t}

\tmutex_lock(&hdd_ctxt->avoid_freq_lock);
\tqdf_mem_copy(&hdd_ctxt->coex_avoid_freq_list, avoid_freq_list,
\t\t\tsizeof(struct ch_avoid_ind_type));
\tmutex_unlock(&hdd_ctxt->avoid_freq_lock);

\tif (hdd_clone_local_unsafe_chan(hdd_ctxt,
\t\t\t\t\t&local_unsafe_list,
\t\t\t\t\t&local_unsafe_list_count) != 0) {
\t\thdd_err("failed to clone cur unsafe chan list");
\t\treturn;
\t}

\t/* clear existing unsafe channel cache */
\thdd_ctxt->unsafe_channel_count = 0;
\tqdf_mem_zero(hdd_ctxt->unsafe_channel_list,
\t\t\t\t\tsizeof(hdd_ctxt->unsafe_channel_list));

\tchan_cnt = QDF_MIN((uint16_t)unsafe_chan_list->chan_cnt,
\t\t\t   (uint16_t)NUM_CHANNELS);
\thdd_ctxt->unsafe_channel_count = chan_cnt;

\tfor (i = 0; i < chan_cnt; i++) {
\t\thdd_ctxt->unsafe_channel_list[i] =
\t\t\t\tunsafe_chan_list->chan_freq_list[i];
\t}""",
            ),
            (
                """\tif (!reg_rules->num_of_reg_rules) {
\t\thdd_err("no reg rules %d", reg_rules->num_of_reg_rules);
\t\treturn;
\t}""",
                """\tif (!reg_rules->num_of_reg_rules ||
\t    reg_rules->num_of_reg_rules > MAX_REG_RULES) {
\t\thdd_err("invalid reg rules %d", reg_rules->num_of_reg_rules);
\t\treturn;
\t}""",
            ),
            (
                """\tpdev_priv = wlan_pdev_get_ospriv(pdev);
\twiphy = pdev_priv->wiphy;
\thdd_ctx = wiphy_priv(wiphy);""",
                """\tpdev_priv = wlan_pdev_get_ospriv(pdev);
\tif (!pdev_priv || !pdev_priv->wiphy)
\t\treturn;
\twiphy = pdev_priv->wiphy;
\thdd_ctx = wiphy_priv(wiphy);
\tif (!hdd_ctx)
\t\treturn;""",
            ),
            (
                """int hdd_update_regulatory_config(struct hdd_context *hdd_ctx)
{
\tstruct reg_config_vars config_vars;

\treg_program_config_vars(hdd_ctx, &config_vars);
\tucfg_reg_set_config_vars(hdd_ctx->psoc, config_vars);
\treturn 0;
}

int hdd_init_regulatory_update_event(struct hdd_context *hdd_ctx)
{
\tQDF_STATUS status;

\tstatus = qdf_event_create(&hdd_ctx->regulatory_update_event);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to create regulatory update event");
\t\tgoto failure;
\t}
\tstatus = qdf_mutex_create(&hdd_ctx->regulatory_status_lock);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to create regulatory status mutex");
\t\tgoto failure;
\t}""",
                """int hdd_update_regulatory_config(struct hdd_context *hdd_ctx)
{
\tstruct reg_config_vars config_vars = {0};

\treg_program_config_vars(hdd_ctx, &config_vars);
\tucfg_reg_set_config_vars(hdd_ctx->psoc, config_vars);
\treturn 0;
}

int hdd_init_regulatory_update_event(struct hdd_context *hdd_ctx)
{
\tQDF_STATUS status;

\tstatus = qdf_event_create(&hdd_ctx->regulatory_update_event);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to create regulatory update event");
\t\tgoto failure;
\t}
\tstatus = qdf_mutex_create(&hdd_ctx->regulatory_status_lock);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to create regulatory status mutex");
\t\tqdf_event_destroy(&hdd_ctx->regulatory_update_event);
\t\tgoto failure;
\t}""",
            ),
        ],
    )

    # 28. wlan_hdd_rssi_monitor.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_rssi_monitor.c",
        "COS17_R7_W1_RSSI_MON_FIX",
        "wlan_hdd_rssi_monitor.c: zero-init rssi_monitor_param req",
        [
            (
                """\tstruct nlattr *tb[PARAM_MAX + 1];
\tstruct rssi_monitor_param req;""",
                """\t/* COS17_R7_W1_RSSI_MON_FIX */
\tstruct nlattr *tb[PARAM_MAX + 1];
\tstruct rssi_monitor_param req = {0};""",
            ),
        ],
    )

    # 29. wlan_hdd_sap_cond_chan_switch.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_sap_cond_chan_switch.c",
        "COS17_R7_W1_SAP_COND_CS_FIX",
        "wlan_hdd_sap_cond_chan_switch.c: fix freq_len==0 OOB read, NULL beacon deref, and pre_cac cleanup leak",
        [
            (
                """\tpre_cac_adapter->session.ap.beacon = qdf_mem_malloc(
\t\t\tsizeof(*ap_adapter->session.ap.beacon));
\tif (!pre_cac_adapter->session.ap.beacon)
\t\tgoto stop_close_pre_cac_adapter;

\tqdf_mem_copy(pre_cac_adapter->session.ap.beacon,
\t\t     ap_adapter->session.ap.beacon,
\t\t     sizeof(*pre_cac_adapter->session.ap.beacon));""",
                """\t/* COS17_R7_W1_SAP_COND_CS_FIX */
\tif (!ap_adapter->session.ap.beacon)
\t\tgoto stop_close_pre_cac_adapter;

\tpre_cac_adapter->session.ap.beacon = qdf_mem_malloc(
\t\t\tsizeof(*ap_adapter->session.ap.beacon));
\tif (!pre_cac_adapter->session.ap.beacon)
\t\tgoto stop_close_pre_cac_adapter;

\tqdf_mem_copy(pre_cac_adapter->session.ap.beacon,
\t\t     ap_adapter->session.ap.beacon,
\t\t     sizeof(*pre_cac_adapter->session.ap.beacon));""",
            ),
            (
                """\tif (wlan_set_def_pre_cac_chan(hdd_ctx, pre_cac_chan_freq,
\t\t\t\t      &chandef, &channel_type,
\t\t\t\t      &cac_ch_width)) {
\t\thdd_err("error set pre_cac channel %d", pre_cac_chan_freq);
\t\tgoto close_pre_cac_adapter;
\t}""",
                """\tif (wlan_set_def_pre_cac_chan(hdd_ctx, pre_cac_chan_freq,
\t\t\t\t      &chandef, &channel_type,
\t\t\t\t      &cac_ch_width)) {
\t\thdd_err("error set pre_cac channel %d", pre_cac_chan_freq);
\t\tgoto stop_close_pre_cac_adapter;
\t}""",
            ),
            (
                """\tif (freq_len > NUM_CHANNELS) {
\t\thdd_err("insufficient space to hold channels");
\t\treturn -ENOMEM;
\t}""",
                """\tif (!freq_len || freq_len > NUM_CHANNELS) {
\t\thdd_err("invalid freq_len %u", freq_len);
\t\treturn !freq_len ? -EINVAL : -ENOMEM;
\t}""",
            ),
        ],
    )

    # 30. wlan_hdd_sar_limits.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_sar_limits.c",
        "COS17_R7_W1_SAR_LIMITS_FIX",
        "wlan_hdd_sar_limits.c: fix concurrent sar_cmd_params double-free via xchg and error-path returns",
        [
            (
                """void hdd_store_sar_config(struct hdd_context *hdd_ctx,
\t\t\t  struct sar_limit_cmd_params *sar_limit_cmd)
{
\t/* Free the previously stored sar_limit_cmd */
\twlan_hdd_free_sar_config(hdd_ctx);

\thdd_ctx->sar_cmd_params = sar_limit_cmd;
}

void wlan_hdd_free_sar_config(struct hdd_context *hdd_ctx)
{
\tstruct sar_limit_cmd_params *sar_limit_cmd;

\tif (!hdd_ctx->sar_cmd_params)
\t\treturn;

\tsar_limit_cmd = hdd_ctx->sar_cmd_params;
\thdd_ctx->sar_cmd_params = NULL;
\tqdf_mem_free(sar_limit_cmd->sar_limit_row_list);
\tqdf_mem_free(sar_limit_cmd);
}""",
                """/* COS17_R7_W1_SAR_LIMITS_FIX */
void hdd_store_sar_config(struct hdd_context *hdd_ctx,
\t\t\t  struct sar_limit_cmd_params *sar_limit_cmd)
{
\tstruct sar_limit_cmd_params *old;

\told = xchg(&hdd_ctx->sar_cmd_params, sar_limit_cmd);
\tif (old) {
\t\tqdf_mem_free(old->sar_limit_row_list);
\t\tqdf_mem_free(old);
\t}
}

void wlan_hdd_free_sar_config(struct hdd_context *hdd_ctx)
{
\tstruct sar_limit_cmd_params *sar_limit_cmd;

\tsar_limit_cmd = xchg(&hdd_ctx->sar_cmd_params, NULL);
\tif (!sar_limit_cmd)
\t\treturn;

\tqdf_mem_free(sar_limit_cmd->sar_limit_row_list);
\tqdf_mem_free(sar_limit_cmd);
}""",
            ),
            (
                """\tif (num_limit_rows > MAX_SAR_LIMIT_ROWS_SUPPORTED) {
\t\thdd_err("SAR Spec list exceed supported size");
\t\tgoto fail;
\t}

\tif (num_limit_rows == 0)
\t\tgoto send_sar_limits;

\trow = qdf_mem_malloc(sizeof(*row) * num_limit_rows);
\tif (!row)
\t\tgoto fail;

\tsar_limit_cmd->num_limit_rows = num_limit_rows;
\tsar_limit_cmd->sar_limit_row_list = row;

\tif (!tb[SAR_LIMITS_SPEC]) {
\t\thdd_err("Invalid SAR specification list");
\t\tgoto fail;
\t}

\tnla_for_each_nested(spec_list, tb[SAR_LIMITS_SPEC], rem) {
\t\tif (i == num_limit_rows) {
\t\t\thdd_warn("SAR Cmd has excess SPECs in list");
\t\t\tbreak;
\t\t}

\t\tif (wlan_cfg80211_nla_parse(spec,
\t\t\t\t\t    SAR_LIMITS_MAX,
\t\t\t\t\t    nla_data(spec_list),
\t\t\t\t\t    nla_len(spec_list),
\t\t\t\t\t    wlan_hdd_sar_limits_policy)) {
\t\t\thdd_err("nla_parse failed for SAR Spec list");
\t\t\tgoto fail;
\t\t}""",
                """\tif (num_limit_rows > MAX_SAR_LIMIT_ROWS_SUPPORTED) {
\t\thdd_err("SAR Spec list exceed supported size");
\t\tret = -EINVAL;
\t\tgoto fail;
\t}

\tif (num_limit_rows == 0)
\t\tgoto send_sar_limits;

\trow = qdf_mem_malloc(sizeof(*row) * num_limit_rows);
\tif (!row) {
\t\tret = -ENOMEM;
\t\tgoto fail;
\t}

\tsar_limit_cmd->num_limit_rows = num_limit_rows;
\tsar_limit_cmd->sar_limit_row_list = row;

\tif (!tb[SAR_LIMITS_SPEC]) {
\t\thdd_err("Invalid SAR specification list");
\t\tret = -EINVAL;
\t\tgoto fail;
\t}

\tnla_for_each_nested(spec_list, tb[SAR_LIMITS_SPEC], rem) {
\t\tif (i == num_limit_rows) {
\t\t\thdd_warn("SAR Cmd has excess SPECs in list");
\t\t\tbreak;
\t\t}

\t\tif (wlan_cfg80211_nla_parse(spec,
\t\t\t\t\t    SAR_LIMITS_MAX,
\t\t\t\t\t    nla_data(spec_list),
\t\t\t\t\t    nla_len(spec_list),
\t\t\t\t\t    wlan_hdd_sar_limits_policy)) {
\t\t\thdd_err("nla_parse failed for SAR Spec list");
\t\t\tret = -EINVAL;
\t\t\tgoto fail;
\t\t}""",
            ),
            (
                """\tstatus = sme_set_sar_power_limits(hdd_ctx->mac_handle, sar_limit_cmd);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to set sar power limits");
\t\tgoto fail;
\t}""",
                """\tstatus = sme_set_sar_power_limits(hdd_ctx->mac_handle, sar_limit_cmd);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to set sar power limits");
\t\tret = qdf_status_to_os_return(status);
\t\tgoto fail;
\t}""",
            ),
        ],
    )

    # 31. wlan_hdd_scan.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_scan.c",
        "COS17_R7_W1_HDD_SCAN_FIX",
        "wlan_hdd_scan.c: guard vendor IE elem_len before OUI compare and fix off-by-2 scan_ie_len check",
        [
            (
                """\t\tcase WLAN_ELEMID_VENDOR:
\t\t\t/* Donot add MBO IE if its already present */
\t\t\tif ((!mbo_ie &&
\t\t\t     0 == qdf_mem_cmp(&temp_ie[0], MBO_OUI_TYPE,
\t\t\t\t\t      MBO_OUI_TYPE_SIZE)) ||
\t\t\t    (0 == qdf_mem_cmp(&temp_ie[0], QCN_OUI_TYPE,
\t\t\t\t\t      QCN_OUI_TYPE_SIZE)))
\t\t\t\tadd_ie = true;
\t\t\tbreak;
\t\t}

\t\tif (add_ie && (((*scan_ie_len) + elem_len) >
\t\t\t\t\tSIR_MAC_MAX_ADD_IE_LENGTH)){""",
                """\t\t/* COS17_R7_W1_HDD_SCAN_FIX */
\t\tcase WLAN_ELEMID_VENDOR:
\t\t\t/* Donot add MBO IE if its already present */
\t\t\tif ((!mbo_ie &&
\t\t\t     elem_len >= MBO_OUI_TYPE_SIZE &&
\t\t\t     0 == qdf_mem_cmp(&temp_ie[0], MBO_OUI_TYPE,
\t\t\t\t\t      MBO_OUI_TYPE_SIZE)) ||
\t\t\t    (elem_len >= QCN_OUI_TYPE_SIZE &&
\t\t\t     0 == qdf_mem_cmp(&temp_ie[0], QCN_OUI_TYPE,
\t\t\t\t\t      QCN_OUI_TYPE_SIZE)))
\t\t\t\tadd_ie = true;
\t\t\tbreak;
\t\t}

\t\tif (add_ie && (((*scan_ie_len) + elem_len + 2) >
\t\t\t\t\tSIR_MAC_MAX_ADD_IE_LENGTH)) {""",
            ),
        ],
    )

    # 32. wlan_hdd_softap_tx_rx.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_softap_tx_rx.c",
        "COS17_R7_W1_SOFTAP_TXRX_FIX",
        "wlan_hdd_softap_tx_rx.c: guard skb_headlen for DHCP/EAPOL/MAC reads, NULL sta_info, latency counter leak",
        [
            (
                """\tif (qdf_likely(QDF_NBUF_CB_GET_PACKET_TYPE(skb) !=
\t    QDF_NBUF_CB_PACKET_TYPE_EAPOL) || skb->len < (EAP_CODE_OFFSET + 1))
\t\treturn;""",
                """\t/* COS17_R7_W1_SOFTAP_TXRX_FIX */
\tif (qdf_likely(QDF_NBUF_CB_GET_PACKET_TYPE(skb) !=
\t    QDF_NBUF_CB_PACKET_TYPE_EAPOL) ||
\t    skb_headlen(skb) < (EAP_CODE_OFFSET + 1))
\t\treturn;""",
            ),
            (
                """\tif (!hdd_ap_ctx) {
\t\thdd_err("HDD sap context is NULL");
\t\treturn;
\t}

\tdest_mac_addr = netbuf->data + DHCP_CLIENT_MAC_ADDR_OFFSET;

\thdd_post_dhcp_ind(adapter, dest_mac_addr, WMA_DHCP_STOP_IND);
}

void hdd_ipa_update_rx_mcbc_stats(struct hdd_adapter *adapter,
\t\t\t\t  struct sk_buff *skb)
{
\tstruct hdd_station_info *hdd_sta_info;
\tstruct qdf_mac_addr *src_mac;
\tqdf_ether_header_t *eh;

\tsrc_mac = (struct qdf_mac_addr *)(skb->data +
\t\t\t\t\t  QDF_NBUF_SRC_MAC_OFFSET);""",
                """\tif (!hdd_ap_ctx) {
\t\thdd_err("HDD sap context is NULL");
\t\treturn;
\t}

\tif (skb_headlen(netbuf) <
\t    DHCP_CLIENT_MAC_ADDR_OFFSET + QDF_MAC_ADDR_SIZE)
\t\treturn;

\tdest_mac_addr = netbuf->data + DHCP_CLIENT_MAC_ADDR_OFFSET;

\thdd_post_dhcp_ind(adapter, dest_mac_addr, WMA_DHCP_STOP_IND);
}

void hdd_ipa_update_rx_mcbc_stats(struct hdd_adapter *adapter,
\t\t\t\t  struct sk_buff *skb)
{
\tstruct hdd_station_info *hdd_sta_info;
\tstruct qdf_mac_addr *src_mac;
\tqdf_ether_header_t *eh;

\tif (skb_headlen(skb) < sizeof(qdf_ether_header_t))
\t\treturn;

\tsrc_mac = (struct qdf_mac_addr *)(skb->data +
\t\t\t\t\t  QDF_NBUF_SRC_MAC_OFFSET);""",
            ),
            (
                """\t     (dir == QDF_RX && qdf_nbuf_is_ipv4_dhcp_pkt(skb) == true))) {

\t\tsrc_mac = (struct qdf_mac_addr *)(skb->data +
\t\t\t\t\t\t  DHCP_CLIENT_MAC_ADDR_OFFSET);""",
                """\t     (dir == QDF_RX && qdf_nbuf_is_ipv4_dhcp_pkt(skb) == true))) {

\t\tif (skb_headlen(skb) <
\t\t    DHCP_CLIENT_MAC_ADDR_OFFSET + QDF_MAC_ADDR_SIZE)
\t\t\treturn -EINVAL;

\t\tsrc_mac = (struct qdf_mac_addr *)(skb->data +
\t\t\t\t\t\t  DHCP_CLIENT_MAC_ADDR_OFFSET);""",
            ),
            (
                """\t\t/* Send DHCP Indication to FW */
\t\tsrc_mac = (struct qdf_mac_addr *)(skb->data +
\t\t\t\t\t\t  QDF_NBUF_SRC_MAC_OFFSET);
\t\tsta_info = hdd_get_sta_info_by_mac(
\t\t\t\t\t&adapter->sta_info_list,
\t\t\t\t\t(uint8_t *)src_mac,
\t\t\t\t\tSTA_INFO_SOFTAP_RX_PACKET_CBK);""",
                """\t\t/* Send DHCP Indication to FW */
\t\tsta_info = NULL;
\t\tif (skb_headlen(skb) >=
\t\t    QDF_NBUF_SRC_MAC_OFFSET + QDF_MAC_ADDR_SIZE) {
\t\t\tsrc_mac = (struct qdf_mac_addr *)(skb->data +
\t\t\t\t\t\t  QDF_NBUF_SRC_MAC_OFFSET);
\t\t\tsta_info = hdd_get_sta_info_by_mac(
\t\t\t\t\t&adapter->sta_info_list,
\t\t\t\t\t(uint8_t *)src_mac,
\t\t\t\t\tSTA_INFO_SOFTAP_RX_PACKET_CBK);
\t\t}""",
            ),
            (
                """\tstruct hdd_context *hdd_ctx;
\tstruct qdf_mac_addr *mac_addr;
\tstruct hdd_station_info *sta = *sta_info;

\tif (!adapter) {
\t\thdd_err("NULL adapter");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """\tstruct hdd_context *hdd_ctx;
\tstruct qdf_mac_addr *mac_addr;
\tstruct hdd_station_info *sta;

\tif (!adapter || !sta_info) {
\t\thdd_err("NULL adapter or sta_info");
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tsta = *sta_info;""",
            ),
            (
                """\tqdf_status = cdp_peer_register(soc, OL_TXRX_PDEV_ID, &txrx_desc);
\tif (!QDF_IS_STATUS_SUCCESS(qdf_status)) {
\t\thdd_debug("cdp_peer_register() failed to register.  Status = %d [0x%08X]",
\t\t\t  qdf_status, qdf_status);
\t\thdd_put_sta_info_ref(&adapter->sta_info_list, &sta_info, true,
\t\t\t\t     STA_INFO_SOFTAP_REGISTER_STA);
\t\treturn qdf_status;
\t}""",
                """\tqdf_status = cdp_peer_register(soc, OL_TXRX_PDEV_ID, &txrx_desc);
\tif (!QDF_IS_STATUS_SUCCESS(qdf_status)) {
\t\thdd_debug("cdp_peer_register() failed to register.  Status = %d [0x%08X]",
\t\t\t  qdf_status, qdf_status);
\t\thdd_del_latency_critical_client(adapter, dot11mode);
\t\thdd_put_sta_info_ref(&adapter->sta_info_list, &sta_info, true,
\t\t\t\t     STA_INFO_SOFTAP_REGISTER_STA);
\t\treturn qdf_status;
\t}""",
            ),
        ],
    )

    # 33. wlan_hdd_station_info.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_station_info.c",
        "COS17_R7_W1_STA_INFO_FIX",
        "wlan_hdd_station_info.c: fix he_operation OOB read, ies/skb leaks, NULL peer_stats, raw vdev, MAC nla_len",
        [
            (
                """#define HDD_STATION_INFO_RX_MC_BC_COUNT (1 << 31)""",
                """/* COS17_R7_W1_STA_INFO_FIX */
#define HDD_STATION_INFO_RX_MC_BC_COUNT (1U << 31)""",
            ),
            (
                """\t\tqdf_trace_hex_dump(QDF_MODULE_ID_HDD, QDF_TRACE_LEVEL_DEBUG,
\t\t\t\t   (uint8_t *)&conn_info->he_operation,
\t\t\t\t   conn_info->he_oper_len);""",
                """\t\tqdf_trace_hex_dump(QDF_MODULE_ID_HDD, QDF_TRACE_LEVEL_DEBUG,
\t\t\t\t   (uint8_t *)conn_info->he_operation,
\t\t\t\t   conn_info->he_oper_len);""",
            ),
            (
                """\tskb = cfg80211_vendor_cmd_alloc_reply_skb(hdd_ctx->wiphy, nl_buf_len);
\tif (!skb) {
\t\thdd_err("cfg80211_vendor_cmd_alloc_reply_skb failed");
\t\treturn -ENOMEM;
\t}""",
                """\tskb = cfg80211_vendor_cmd_alloc_reply_skb(hdd_ctx->wiphy, nl_buf_len);
\tif (!skb) {
\t\thdd_err("cfg80211_vendor_cmd_alloc_reply_skb failed");
\t\tqdf_mem_free(ies);
\t\treturn -ENOMEM;
\t}""",
            ),
            (
                """\tstruct stats_event *stats;
\tbool txrx_rate = false;
\tbool value;
\tQDF_STATUS status;
\tint ret;

\tnl_buf_len = NLMSG_HDRLEN;
\tnl_buf_len += (sizeof(stainfo->max_phy_rate) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->tx_packets) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->tx_bytes) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->rx_packets) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->rx_bytes) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->is_qos_enabled) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->mode) + NLA_HDRLEN);

\tstatus = ucfg_mlme_get_sap_get_peer_info(hdd_ctx->psoc, &value);
\tif (status != QDF_STATUS_SUCCESS)
\t\thdd_err("Unable to fetch sap ger peer info");
\tif (value) {
\t\tstats = wlan_cfg80211_mc_cp_stats_get_peer_stats(adapter->vdev,
\t\t\t\t\t\t\t\t mac_addr.bytes,
\t\t\t\t\t\t\t\t &ret);
\t\tif (ret || !stats) {
\t\t\thdd_err("fail to get tx/rx rate");
\t\t\twlan_cfg80211_mc_cp_stats_free_stats_event(stats);
\t\t} else {
\t\t\ttxrx_rate = true;
\t\t}
\t}

\tif (txrx_rate) {
\t\tstainfo->tx_rate = stats->peer_stats_info_ext->tx_rate;
\t\tstainfo->rx_rate = stats->peer_stats_info_ext->rx_rate;
\t\tnl_buf_len += (sizeof(stainfo->tx_rate) + NLA_HDRLEN) +
\t\t\t(sizeof(stainfo->rx_rate) + NLA_HDRLEN);
\t\twlan_cfg80211_mc_cp_stats_free_stats_event(stats);
\t}""",
                """\tstruct stats_event *stats = NULL;
\tstruct wlan_objmgr_vdev *vdev;
\tbool txrx_rate = false;
\tbool value = false;
\tQDF_STATUS status;
\tint ret;

\tnl_buf_len = NLMSG_HDRLEN;
\tnl_buf_len += (sizeof(stainfo->max_phy_rate) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->tx_packets) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->tx_bytes) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->rx_packets) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->rx_bytes) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->is_qos_enabled) + NLA_HDRLEN) +
\t\t(sizeof(stainfo->mode) + NLA_HDRLEN);

\tstatus = ucfg_mlme_get_sap_get_peer_info(hdd_ctx->psoc, &value);
\tif (status != QDF_STATUS_SUCCESS)
\t\thdd_err("Unable to fetch sap ger peer info");
\tif (value) {
\t\tvdev = hdd_objmgr_get_vdev(adapter);
\t\tif (vdev) {
\t\t\tstats = wlan_cfg80211_mc_cp_stats_get_peer_stats(
\t\t\t\t\t\t\t\tvdev,
\t\t\t\t\t\t\t\tmac_addr.bytes,
\t\t\t\t\t\t\t\t&ret);
\t\t\thdd_objmgr_put_vdev(vdev);
\t\t\tif (ret || !stats || !stats->peer_stats_info_ext) {
\t\t\t\thdd_err("fail to get tx/rx rate");
\t\t\t\twlan_cfg80211_mc_cp_stats_free_stats_event(stats);
\t\t\t} else {
\t\t\t\ttxrx_rate = true;
\t\t\t}
\t\t}
\t}

\tif (txrx_rate) {
\t\tstainfo->tx_rate = stats->peer_stats_info_ext->tx_rate;
\t\tstainfo->rx_rate = stats->peer_stats_info_ext->rx_rate;
\t\tnl_buf_len += (sizeof(stainfo->tx_rate) + NLA_HDRLEN) +
\t\t\t(sizeof(stainfo->rx_rate) + NLA_HDRLEN);
\t\twlan_cfg80211_mc_cp_stats_free_stats_event(stats);
\t}""",
            ),
            (
                """\t\tnla_memcpy(mac_addr.bytes, tb[STATION_REMOTE],
\t\t\t   QDF_MAC_ADDR_SIZE);""",
                """\t\tif (nla_len(tb[STATION_REMOTE]) != QDF_MAC_ADDR_SIZE) {
\t\t\thdd_err("invalid STATION_REMOTE length");
\t\t\tstatus = -EINVAL;
\t\t\tgoto out;
\t\t}
\t\tnla_memcpy(mac_addr.bytes, tb[STATION_REMOTE],
\t\t\t   QDF_MAC_ADDR_SIZE);""",
            ),
            (
                """\tstats = wlan_cfg80211_mc_cp_stats_get_peer_stats(adapter->vdev,
\t\t\t\t\t\t\t stainfo->sta_mac.bytes,
\t\t\t\t\t\t\t &ret);
\tif (ret || !stats) {
\t\twlan_cfg80211_mc_cp_stats_free_stats_event(stats);
\t\thdd_err("Failed to get peer stats info");
\t\treturn -EINVAL;
\t}

\tstainfo->tx_retry_succeed = stats->peer_stats_info_ext->tx_retries -
\t\t\t\t    stats->peer_stats_info_ext->tx_failed;
\t/* This host counter is not supported
\t * since currently tx retry is not done in host side
\t */
\tstainfo->tx_retry_exhaust = 0;
\tstainfo->tx_total_fw = stats->peer_stats_info_ext->tx_packets;
\tstainfo->tx_retry_fw = stats->peer_stats_info_ext->tx_retries;
\tstainfo->tx_retry_exhaust_fw = stats->peer_stats_info_ext->tx_failed;

\t/* Optional, just print logs here */
\tif (!stats->num_peer_adv_stats) {
\t\thdd_debug("Failed to get peer adv stats info");
\t\tstainfo->rx_fcs_count = 0;
\t}

\tfor (i = 0; i < stats->num_peer_adv_stats; i++) {
\t\tif (!qdf_mem_cmp(stainfo->sta_mac.bytes,
\t\t\t\t stats->peer_adv_stats[i].peer_macaddr,
\t\t\t\t QDF_MAC_ADDR_SIZE)) {
\t\t\tstainfo->rx_fcs_count = stats->peer_adv_stats[i].
\t\t\t\t\t\t\t\t      fcs_count;
\t\t\tbreak;
\t\t}
\t}""",
                """\t{
\t\tstruct wlan_objmgr_vdev *vdev = hdd_objmgr_get_vdev(adapter);

\t\tif (!vdev)
\t\t\treturn -EINVAL;
\t\tstats = wlan_cfg80211_mc_cp_stats_get_peer_stats(
\t\t\t\t\t\t\tvdev,
\t\t\t\t\t\t\tstainfo->sta_mac.bytes,
\t\t\t\t\t\t\t&ret);
\t\thdd_objmgr_put_vdev(vdev);
\t}
\tif (ret || !stats || !stats->peer_stats_info_ext) {
\t\twlan_cfg80211_mc_cp_stats_free_stats_event(stats);
\t\thdd_err("Failed to get peer stats info");
\t\treturn -EINVAL;
\t}

\tstainfo->tx_retry_succeed = stats->peer_stats_info_ext->tx_retries -
\t\t\t\t    stats->peer_stats_info_ext->tx_failed;
\t/* This host counter is not supported
\t * since currently tx retry is not done in host side
\t */
\tstainfo->tx_retry_exhaust = 0;
\tstainfo->tx_total_fw = stats->peer_stats_info_ext->tx_packets;
\tstainfo->tx_retry_fw = stats->peer_stats_info_ext->tx_retries;
\tstainfo->tx_retry_exhaust_fw = stats->peer_stats_info_ext->tx_failed;

\t/* Optional, just print logs here */
\tif (!stats->num_peer_adv_stats || !stats->peer_adv_stats) {
\t\thdd_debug("Failed to get peer adv stats info");
\t\tstainfo->rx_fcs_count = 0;
\t} else {
\t\tfor (i = 0; i < stats->num_peer_adv_stats; i++) {
\t\t\tif (!qdf_mem_cmp(stainfo->sta_mac.bytes,
\t\t\t\t\t stats->peer_adv_stats[i].peer_macaddr,
\t\t\t\t\t QDF_MAC_ADDR_SIZE)) {
\t\t\t\tstainfo->rx_fcs_count = stats->peer_adv_stats[i].
\t\t\t\t\t\t\t\t\t      fcs_count;
\t\t\t\tbreak;
\t\t\t}
\t\t}
\t}""",
            ),
            (
                """\tbool sap_get_peer_info;""",
                """\tbool sap_get_peer_info = false;""",
            ),
            (
                """\tif (connect_fail_rsn_len) {
\t\tif (hdd_add_connect_fail_reason_code(skb, adapter)) {
\t\t\thdd_err_rl("hdd_add_connect_fail_reason_code fail");
\t\t\treturn -ENOMEM;
\t\t}
\t}""",
                """\tif (connect_fail_rsn_len) {
\t\tif (hdd_add_connect_fail_reason_code(skb, adapter)) {
\t\t\thdd_err_rl("hdd_add_connect_fail_reason_code fail");
\t\t\tkfree_skb(skb);
\t\t\treturn -ENOMEM;
\t\t}
\t}""",
            ),
            (
                """\t\tif (!tb[QCA_WLAN_VENDOR_ATTR_GET_STA_INFO_MAC]) {
\t\t\thdd_err_rl("MAC address is not present");
\t\t\tstatus = -EINVAL;
\t\t\tgoto out;
\t\t}

\t\tnla_memcpy(mac_addr.bytes,
\t\t\t   tb[QCA_WLAN_VENDOR_ATTR_GET_STA_INFO_MAC],
\t\t\t   QDF_MAC_ADDR_SIZE);""",
                """\t\tif (!tb[QCA_WLAN_VENDOR_ATTR_GET_STA_INFO_MAC] ||
\t\t    nla_len(tb[QCA_WLAN_VENDOR_ATTR_GET_STA_INFO_MAC]) !=
\t\t    QDF_MAC_ADDR_SIZE) {
\t\t\thdd_err_rl("MAC address is not present or invalid");
\t\t\tstatus = -EINVAL;
\t\t\tgoto out;
\t\t}

\t\tnla_memcpy(mac_addr.bytes,
\t\t\t   tb[QCA_WLAN_VENDOR_ATTR_GET_STA_INFO_MAC],
\t\t\t   QDF_MAC_ADDR_SIZE);""",
            ),
        ],
    )
