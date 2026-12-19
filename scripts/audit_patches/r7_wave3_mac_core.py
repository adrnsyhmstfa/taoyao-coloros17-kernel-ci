"""Round 7 Wave 3 deep semantic audit fixes — qcacld-3.0 core/mac/ (49 .o, 32 files fixed)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 7 Wave 3 fixes across qcacld-3.0 core/mac/."""

    # 1. dot11f.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/sys/legacy/src/utils/src/dot11f.c",
        "COS17_R7_W3_DOT11F_FIX",
        "dot11f.c: fix OTA OOB read in find_tlv_defn, uint8/uint16 len underflows in unpack_core/unpack_tlv_core, and get_container_ies_len bounds",
        [
            # 1.4: get_container_ies_len nBuf < 2 & len + 2 > nBuf
            (
                """\tpIeFirst = &(IEs[0]);

\tif (*pBufRemaining != pIeFirst->eid)
\t\treturn DOT11F_INTERNAL_ERROR;
\tlen += *(pBufRemaining+1);
\tpBufRemaining += len + 2;
\tlen += 2;""",
                """\t/* COS17_R7_W3_DOT11F_FIX */
\tpIeFirst = &(IEs[0]);

\tif (nBuf < 2 || *pBufRemaining != pIeFirst->eid)
\t\treturn DOT11F_INTERNAL_ERROR;
\tlen += *(pBufRemaining + 1);
\tif (len + 2 > nBuf)
\t\treturn DOT11F_INTERNAL_ERROR;
\tpBufRemaining += len + 2;
\tlen += 2;""",
            ),
            # 1.1: find_tlv_defn reads pBuf+6 under nBuf > 5
            (
                """\t\t\tif (nBuf > 5) {
\t\t\t\tpec = ((*(pBuf + 4)) << 16) |
\t\t\t\t      ((*(pBuf + 5)) <<  8) |
\t\t\t\t      *(pBuf + 6);""",
                """\t\t\tif (nBuf > 6) {
\t\t\t\tpec = ((*(pBuf + 4)) << 16) |
\t\t\t\t      ((*(pBuf + 5)) <<  8) |
\t\t\t\t      *(pBuf + 6);""",
            ),
            # 1.2: unpack_core extn_eid & noui len underflows
            (
                """\t\teid = *pBufRemaining++; --nBufRemaining;
\t\tlen = *pBufRemaining++; --nBufRemaining;
\t\tif (pIe && pIe->extn_eid) {
\t\t\textn_eid = *pBufRemaining++; --nBufRemaining;
\t\t\tlen--;
\t\t}

\t\tif (pIe && pIe->noui) {
\t\t\tif (pIe->noui > nBufRemaining) {""",
                """\t\teid = *pBufRemaining++; --nBufRemaining;
\t\tlen = *pBufRemaining++; --nBufRemaining;
\t\tif (pIe && pIe->extn_eid) {
\t\t\tif (len < 1 || nBufRemaining < 1) {
\t\t\t\tstatus |= DOT11F_INCOMPLETE_IE;
\t\t\t\tFRAMES_DBG_BREAK();
\t\t\t\tgoto MandatoryCheck;
\t\t\t}
\t\t\textn_eid = *pBufRemaining++; --nBufRemaining;
\t\t\tlen--;
\t\t}

\t\tif (pIe && pIe->noui) {
\t\t\tif (pIe->noui > nBufRemaining || pIe->noui > len) {""",
            ),
            # 1.3: unpack_tlv_core 3 > len underflow
            (
                """\t\tif (pTlv && pTlv->pec) {
\t\tnpec = 3U;
\t\t\tif (3 > nBufRemaining) {""",
                """\t\tif (pTlv && pTlv->pec) {
\t\tnpec = 3U;
\t\t\tif (3 > nBufRemaining || 3 > len) {""",
            ),
        ],
    )

    # 2. parser_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/sys/legacy/src/utils/src/parser_api.c",
        "COS17_R7_W3_PARSER_API_FIX",
        "parser_api.c: fix OTA OOB reads/writes, opclass/band/country/TPE overflows, find_ie_location, and FTIE SHA384 cleanup",
        [
            # 2.5: find_ie_location stale ieLen & bounds
            (
                """\t/* Save the first IE length */
\tieLen = pRsnIe->rsnIEdata[1] + 2;
\tidx = 0;
\tbytesLeft = pRsnIe->length;

\twhile (1) {
\t\tif (EID == pRsnIe->rsnIEdata[idx])
\t\t\t/* Found it */
\t\t\treturn idx;
\t\tif (EID != pRsnIe->rsnIEdata[idx] &&
\t\t    /* & if no more IE, */
\t\t    bytesLeft <= (uint16_t)(ieLen))
\t\t\treturn ret_val;

\t\tbytesLeft -= ieLen;
\t\tieLen = pRsnIe->rsnIEdata[idx + 1] + 2;
\t\tidx += ieLen;
\t}""",
                """\t/* COS17_R7_W3_PARSER_API_FIX */
\tidx = 0;
\tbytesLeft = pRsnIe->length;
\tif (bytesLeft > sizeof(pRsnIe->rsnIEdata))
\t\tbytesLeft = sizeof(pRsnIe->rsnIEdata);

\twhile (bytesLeft >= 2) {
\t\tieLen = pRsnIe->rsnIEdata[idx + 1] + 2;
\t\tif (ieLen > bytesLeft)
\t\t\treturn ret_val;
\t\tif (EID == pRsnIe->rsnIEdata[idx])
\t\t\t/* Found it */
\t\t\treturn idx;
\t\tbytesLeft -= ieLen;
\t\tidx += ieLen;
\t}""",
            ),
            # 2.7: populate_dot11_supp_operating_classes 1B OOB write
            (
                """\twlan_reg_dmn_get_curr_opclasses(&dot_11_ptr->num_classes,
\t\t\t\t\t&dot_11_ptr->classes[1]);
\tdot_11_ptr->classes[0] =
\t\tlim_op_class_from_bandwidth(mac_ptr,
\t\t\t\t\t    session_entry->curr_op_freq,
\t\t\t\t\t    session_entry->ch_width,
\t\t\t\t\t    ch_offset);
\tdot_11_ptr->num_classes++;
\tdot_11_ptr->present = 1;""",
                """\t{
\t\tuint8_t op_classes[REG_MAX_SUPP_OPER_CLASSES] = {0};
\t\tuint8_t num_op_classes = 0;

\t\twlan_reg_dmn_get_curr_opclasses(&num_op_classes, op_classes);
\t\tif (num_op_classes > sizeof(dot_11_ptr->classes) - 1)
\t\t\tnum_op_classes = sizeof(dot_11_ptr->classes) - 1;
\t\tqdf_mem_copy(&dot_11_ptr->classes[1], op_classes,
\t\t\t     num_op_classes);
\t\tdot_11_ptr->classes[0] =
\t\t\tlim_op_class_from_bandwidth(mac_ptr,
\t\t\t\t\t\t    session_entry->curr_op_freq,
\t\t\t\t\t\t    session_entry->ch_width,
\t\t\t\t\t\t    ch_offset);
\t\tdot_11_ptr->num_classes = num_op_classes + 1;
\t\tdot_11_ptr->present = 1;
\t}""",
            ),
            # 2.10: populate_dot11f_tx_power_env single-struct OOB on chan switch
            (
                """\t\t\tnum_tpe_ies++;
\t\t\ttpe_ptr++;
\t\t}

\t\twlan_reg_get_client_power_for_6ghz_ap(mac->pdev,""",
                """\t\t\tnum_tpe_ies++;
\t\t\ttpe_ptr++;
\t\t\tif (is_chan_switch) {
\t\t\t\t*num_tpe = num_tpe_ies;
\t\t\t\treturn;
\t\t\t}
\t\t}

\t\twlan_reg_get_client_power_for_6ghz_ap(mac->pdev,""",
            ),
            # 2.9a: populate_dot11f_country zero-init buffer_triplets
            (
                """\tuint8_t buffer_triplets[81][3];""",
                """\tuint8_t buffer_triplets[81][3] = {{0}};""",
            ),
            # 2.9b: populate_dot11f_country 6GHz start triplet bounds
            (
                """\t\tif (wlan_reg_is_6ghz_chan_freq(cur_chan->center_freq) &&
\t\t    !six_gig_started) {
\t\t\tbuffer_triplets[num_triplets][0] = OP_CLASS_ID_201;
\t\t\tbuffer_triplets[num_triplets][1] = OP_CLASS_131;
\t\t\tnum_triplets++;
\t\t\tsix_gig_started = true;
\t\t}""",
                """\t\tif (wlan_reg_is_6ghz_chan_freq(cur_chan->center_freq) &&
\t\t    !six_gig_started &&
\t\t    num_triplets < QDF_ARRAY_SIZE(buffer_triplets)) {
\t\t\tbuffer_triplets[num_triplets][0] = OP_CLASS_ID_201;
\t\t\tbuffer_triplets[num_triplets][1] = OP_CLASS_131;
\t\t\tnum_triplets++;
\t\t\tsix_gig_started = true;
\t\t}""",
            ),
            # 2.9c: populate_dot11f_country trailing 6GHz + final group bounds
            (
                """\t\tif ((chan_enum == NUM_CHANNELS - 1) && (six_gig_started)) {
\t\t\tbuffer_triplets[num_triplets][0] = OP_CLASS_ID_201;
\t\t\tbuffer_triplets[num_triplets][1] = OP_CLASS_132;
\t\t\tnum_triplets++;

\t\t\tbuffer_triplets[num_triplets][0] = OP_CLASS_ID_201;
\t\t\tbuffer_triplets[num_triplets][1] = OP_CLASS_133;
\t\t\tnum_triplets++;

\t\t\tbuffer_triplets[num_triplets][0] = OP_CLASS_ID_201;
\t\t\tbuffer_triplets[num_triplets][1] = OP_CLASS_134;
\t\t\tnum_triplets++;
\t\t}

\t\t/* Start new group */
\t\tstart = cur_chan;
\t\tprev = cur_chan;
\t}

\tif (start) {
\t\tbuffer_triplets[num_triplets][0] = start->chan_num;
\t\tbuffer_triplets[num_triplets][1] = cur_triplet_num_chans + 1;
\t\tbuffer_triplets[num_triplets][2] = start->tx_power;
\t\tnum_triplets++;
\t}""",
                """\t\tif ((chan_enum == NUM_CHANNELS - 1) && (six_gig_started) &&
\t\t    num_triplets + 3 <= QDF_ARRAY_SIZE(buffer_triplets)) {
\t\t\tbuffer_triplets[num_triplets][0] = OP_CLASS_ID_201;
\t\t\tbuffer_triplets[num_triplets][1] = OP_CLASS_132;
\t\t\tnum_triplets++;

\t\t\tbuffer_triplets[num_triplets][0] = OP_CLASS_ID_201;
\t\t\tbuffer_triplets[num_triplets][1] = OP_CLASS_133;
\t\t\tnum_triplets++;

\t\t\tbuffer_triplets[num_triplets][0] = OP_CLASS_ID_201;
\t\t\tbuffer_triplets[num_triplets][1] = OP_CLASS_134;
\t\t\tnum_triplets++;
\t\t}

\t\t/* Start new group */
\t\tstart = cur_chan;
\t\tprev = cur_chan;
\t}

\tif (start && num_triplets < QDF_ARRAY_SIZE(buffer_triplets)) {
\t\tbuffer_triplets[num_triplets][0] = start->chan_num;
\t\tbuffer_triplets[num_triplets][1] = cur_triplet_num_chans + 1;
\t\tbuffer_triplets[num_triplets][2] = start->tx_power;
\t\tnum_triplets++;
\t}""",
            ),
            # 2.6a: populate_dot11f_rsn_opaque (2B overflow)
            (
                """\t\tidx = find_ie_location(mac, pRsnIe, DOT11F_EID_RSN);
\t\tif (0 <= idx) {
\t\t\tpDot11f->present = 1;
\t\t\tpDot11f->num_data = pRsnIe->rsnIEdata[idx + 1];
\t\t\tqdf_mem_copy(pDot11f->data, pRsnIe->rsnIEdata + idx + 2,        /* EID, len */
\t\t\t\t     pRsnIe->rsnIEdata[idx + 1]);
\t\t}""",
                """\t\tidx = find_ie_location(mac, pRsnIe, DOT11F_EID_RSN);
\t\tif (0 <= idx &&
\t\t    pRsnIe->rsnIEdata[idx + 1] <= sizeof(pDot11f->data)) {
\t\t\tpDot11f->present = 1;
\t\t\tpDot11f->num_data = pRsnIe->rsnIEdata[idx + 1];
\t\t\tqdf_mem_copy(pDot11f->data, pRsnIe->rsnIEdata + idx + 2,        /* EID, len */
\t\t\t\t     pRsnIe->rsnIEdata[idx + 1]);
\t\t}""",
            ),
            # 2.6b: populate_dot11f_wapi_opaque (2B overflow)
            (
                """\t\tidx = find_ie_location(mac, pRsnIe, DOT11F_EID_WAPI);
\t\tif (0 <= idx) {
\t\t\tpDot11f->present = 1;
\t\t\tpDot11f->num_data = pRsnIe->rsnIEdata[idx + 1];
\t\t\tqdf_mem_copy(pDot11f->data, pRsnIe->rsnIEdata + idx + 2,        /* EID, len */
\t\t\t\t     pRsnIe->rsnIEdata[idx + 1]);
\t\t}""",
                """\t\tidx = find_ie_location(mac, pRsnIe, DOT11F_EID_WAPI);
\t\tif (0 <= idx &&
\t\t    pRsnIe->rsnIEdata[idx + 1] <= sizeof(pDot11f->data)) {
\t\t\tpDot11f->present = 1;
\t\t\tpDot11f->num_data = pRsnIe->rsnIEdata[idx + 1];
\t\t\tqdf_mem_copy(pDot11f->data, pRsnIe->rsnIEdata + idx + 2,        /* EID, len */
\t\t\t\t     pRsnIe->rsnIEdata[idx + 1]);
\t\t}""",
            ),
            # 2.8: populate_dot11f_supp_channels OOB write
            (
                """\t} else {
\t\tp = (uint8_t *)pe_session->lim_join_req->supportedChannels.
\t\t    channelList;
\t\tpDot11f->num_bands =
\t\t\tpe_session->lim_join_req->supportedChannels.numChnl;
\t}
\tfor (i = 0U; i < pDot11f->num_bands; ++i, ++p) {""",
                """\t} else {
\t\tp = (uint8_t *)pe_session->lim_join_req->supportedChannels.
\t\t    channelList;
\t\tpDot11f->num_bands =
\t\t\tpe_session->lim_join_req->supportedChannels.numChnl;
\t}
\tif (pDot11f->num_bands > QDF_ARRAY_SIZE(pDot11f->bands))
\t\tpDot11f->num_bands = QDF_ARRAY_SIZE(pDot11f->bands);
\tfor (i = 0U; i < pDot11f->num_bands; ++i, ++p) {""",
            ),
            # 2.6c: populate_dot11f_wpa_opaque underflow/overflow
            (
                """\t\tif (0 <= idx) {
\t\t\tpDot11f->present = 1;
\t\t\tpDot11f->num_data = pRsnIe->rsnIEdata[idx + 1] - 4;
\t\t\tqdf_mem_copy(pDot11f->data, pRsnIe->rsnIEdata + idx + 2 + 4,    /* EID, len, OUI */
\t\t\t\t     pRsnIe->rsnIEdata[idx + 1] - 4);   /* OUI */
\t\t}""",
                """\t\tif (0 <= idx && pRsnIe->rsnIEdata[idx + 1] >= 4 &&
\t\t    (pRsnIe->rsnIEdata[idx + 1] - 4) <= sizeof(pDot11f->data)) {
\t\t\tpDot11f->present = 1;
\t\t\tpDot11f->num_data = pRsnIe->rsnIEdata[idx + 1] - 4;
\t\t\tqdf_mem_copy(pDot11f->data, pRsnIe->rsnIEdata + idx + 2 + 4,    /* EID, len, OUI */
\t\t\t\t     pRsnIe->rsnIEdata[idx + 1] - 4);   /* OUI */
\t\t}""",
            ),
            # 2.4: sir_validate_and_rectify_ies 1B OOB read
            (
                """\t\twhile (length < frame_bytes) {
\t\t\t/* ref frame points to next IE */
\t\t\tref_frame = mgmt_frame + length;
\t\t\tlength += (uint32_t)(SIZE_OF_TAG_PARAM_NUM +
\t\t\t\t\tSIZE_OF_TAG_PARAM_LEN +
\t\t\t\t\t(*(ref_frame + SIZE_OF_TAG_PARAM_NUM)));
\t\t}""",
                """\t\twhile (length + SIZE_OF_TAG_PARAM_NUM + SIZE_OF_TAG_PARAM_LEN <=
\t\t       frame_bytes) {
\t\t\t/* ref frame points to next IE */
\t\t\tref_frame = mgmt_frame + length;
\t\t\tlength += (uint32_t)(SIZE_OF_TAG_PARAM_NUM +
\t\t\t\t\tSIZE_OF_TAG_PARAM_LEN +
\t\t\t\t\t(*(ref_frame + SIZE_OF_TAG_PARAM_NUM)));
\t\t}""",
            ),
            # 2.11: wlan_parse_ftie_sha384 off-by-2 ie_end & subelem leak
            (
                """\tie_end = ie + ie_len;
\tpos += sizeof(struct wlan_sha384_ftinfo);
\tremaining_ie_len -= sizeof(struct wlan_sha384_ftinfo);
\tft_subelem = &assoc_rsp->sha384_ft_subelem;
\tqdf_mem_zero(ft_subelem, sizeof(*ft_subelem));
\twhile (ie_end - pos >= 2) {
\t\tuint8_t id, len;

\t\tid = *pos++;
\t\tlen = *pos++;
\t\t/* Subtract data length(len) + 1 bytes for
\t\t * Subelement ID + 1 bytes for length from
\t\t * remaining FTIE buffer len (ie_len).
\t\t * Subelement Parameter(s) field :
\t\t *         Subelement ID  Length     Data
\t\t * Octets:      1            1     variable
\t\t */
\t\tif (len < 1 || remaining_ie_len < (len + 2)) {
\t\t\tpe_err("Invalid FT subelem length");
\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t}""",
                """\tie_end = ie + 2 + ie_len;
\tpos += sizeof(struct wlan_sha384_ftinfo);
\tremaining_ie_len -= sizeof(struct wlan_sha384_ftinfo);
\tft_subelem = &assoc_rsp->sha384_ft_subelem;
\tqdf_mem_zero(ft_subelem, sizeof(*ft_subelem));
\twhile (ie_end - pos >= 2) {
\t\tuint8_t id, len;

\t\tid = *pos++;
\t\tlen = *pos++;
\t\t/* Subtract data length(len) + 1 bytes for
\t\t * Subelement ID + 1 bytes for length from
\t\t * remaining FTIE buffer len (ie_len).
\t\t * Subelement Parameter(s) field :
\t\t *         Subelement ID  Length     Data
\t\t * Octets:      1            1     variable
\t\t */
\t\tif (len < 1 || remaining_ie_len < (len + 2)) {
\t\t\tpe_err("Invalid FT subelem length");
\t\t\tqdf_mem_free(ft_subelem->gtk);
\t\t\tft_subelem->gtk = NULL;
\t\t\tqdf_mem_free(ft_subelem->igtk);
\t\t\tft_subelem->igtk = NULL;
\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t}""",
            ),
            # 2.1: sir_convert_assoc_resp_frame2_struct frame_len check
            (
                """\tar = qdf_mem_malloc(sizeof(*ar));
\tif (!ar)
\t\treturn QDF_STATUS_E_FAILURE;

\tstatus_code = sir_read_u16(frame +
\t\t\t\t   SIR_MAC_ASSOC_RSP_STATUS_CODE_OFFSET);""",
                """\tif (frame_len < FIXED_PARAM_OFFSET_ASSOC_RSP) {
\t\tpe_err("Invalid assoc rsp frame len %u", frame_len);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tar = qdf_mem_malloc(sizeof(*ar));
\tif (!ar)
\t\treturn QDF_STATUS_E_FAILURE;

\tstatus_code = sir_read_u16(frame +
\t\t\t\t   SIR_MAC_ASSOC_RSP_STATUS_CODE_OFFSET);""",
            ),
            # 2.2a: sir_convert_addts_rsp2_struct frame bounds
            (
                """\tuint32_t status;

\tif (QOS_ADD_TS_RSP != *(pFrame + 1)) {""",
                """\tuint32_t status;

\tif (!pFrame || nFrame < 2) {
\t\tpe_err("Invalid ADDTS RSP frame len %u", nFrame);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tif (QOS_ADD_TS_RSP != *(pFrame + 1)) {""",
            ),
            # 2.3: sir_convert_addts_rsp2_struct WMMTCLAS index OOB
            (
                """\t\tif (addts.num_WMMTCLAS) {
\t\t\tj = (uint8_t) (pAddTs->numTclas + addts.num_WMMTCLAS);
\t\t\tif (SIR_MAC_TCLASIE_MAXNUM < j)
\t\t\t\tj = SIR_MAC_TCLASIE_MAXNUM;

\t\t\tfor (i = pAddTs->numTclas; i < j; ++i) {
\t\t\t\tif (QDF_STATUS_SUCCESS !=
\t\t\t\t    convert_wmmtclas(mac,
\t\t\t\t\t\t     &(pAddTs->tclasInfo[i]),
\t\t\t\t\t\t     &(addts.WMMTCLAS[i]))) {
\t\t\t\t\tpe_err("Failed to convert a TCLAS IE");
\t\t\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t\t\t}
\t\t\t}
\t\t}""",
                """\t\tif (addts.num_WMMTCLAS) {
\t\t\tuint8_t k = 0;

\t\t\tj = (uint8_t) (pAddTs->numTclas + addts.num_WMMTCLAS);
\t\t\tif (SIR_MAC_TCLASIE_MAXNUM < j)
\t\t\t\tj = SIR_MAC_TCLASIE_MAXNUM;

\t\t\tfor (i = pAddTs->numTclas; i < j && k < addts.num_WMMTCLAS;
\t\t\t     ++i, ++k) {
\t\t\t\tif (QDF_STATUS_SUCCESS !=
\t\t\t\t    convert_wmmtclas(mac,
\t\t\t\t\t\t     &(pAddTs->tclasInfo[i]),
\t\t\t\t\t\t     &(addts.WMMTCLAS[k]))) {
\t\t\t\t\tpe_err("Failed to convert a TCLAS IE");
\t\t\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t\t\t}
\t\t\t}
\t\t\tpAddTs->numTclas = i;
\t\t}""",
            ),
            # 2.2b: sir_convert_delts_req2_struct frame bounds
            (
                """\tuint32_t status;

\tif (QOS_DEL_TS_REQ != *(pFrame + 1)) {""",
                """\tuint32_t status;

\tif (!pFrame || nFrame < 2) {
\t\tpe_err("Invalid DELTS REQ frame len %u", nFrame);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tif (QOS_DEL_TS_REQ != *(pFrame + 1)) {""",
            ),
            # 2.6d: populate_dot11f_ese_cckm_opaque underflow/overflow
            (
                """\t\tif (0 <= idx) {
\t\t\tpDot11f->present = 1;
\t\t\t/* Dont include OUI */
\t\t\tpDot11f->num_data = pCCKMie->cckmIEdata[idx + 1] - 4;
\t\t\tqdf_mem_copy(pDot11f->data, pCCKMie->cckmIEdata + idx + 2 + 4,  /* EID,len,OUI */
\t\t\t\t     pCCKMie->cckmIEdata[idx + 1] - 4); /* Skip OUI */
\t\t}""",
                """\t\tif (0 <= idx && pCCKMie->cckmIEdata[idx + 1] >= 4 &&
\t\t    (pCCKMie->cckmIEdata[idx + 1] - 4) <= sizeof(pDot11f->data)) {
\t\t\tpDot11f->present = 1;
\t\t\t/* Dont include OUI */
\t\t\tpDot11f->num_data = pCCKMie->cckmIEdata[idx + 1] - 4;
\t\t\tqdf_mem_copy(pDot11f->data, pCCKMie->cckmIEdata + idx + 2 + 4,  /* EID,len,OUI */
\t\t\t\t     pCCKMie->cckmIEdata[idx + 1] - 4); /* Skip OUI */
\t\t}""",
            ),
        ],
    )

    # 3. utils_parser.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/sys/legacy/src/utils/src/utils_parser.c",
        "COS17_R7_W3_UTILS_PARSER_FIX",
        "utils_parser.c: guard written < 2 underflow in convert_wpa and convert_rsn",
        [
            (
                """\tif (DOT11F_FAILED(status)) {
\t\tpe_err("Failed to re-pack the WPA IE (0x%0x8)", status);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tpOld->length = (uint8_t) written - 2;
\tqdf_mem_copy(pOld->info, buffer + 2, pOld->length);""",
                """\t/* COS17_R7_W3_UTILS_PARSER_FIX */
\tif (DOT11F_FAILED(status) || written < 2 || written > sizeof(buffer)) {
\t\tpe_err("Failed to re-pack the WPA IE (0x%08x, len %u)",
\t\t       status, written);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tpOld->length = (uint8_t)(written - 2);
\tqdf_mem_copy(pOld->info, buffer + 2, pOld->length);""",
            ),
            (
                """\tif (DOT11F_FAILED(status)) {
\t\tpe_err("Failed to re-pack the RSN IE (0x%0x8)", status);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tpOld->length = (uint8_t) written - 2;
\tqdf_mem_copy(pOld->info, buffer + 2, pOld->length);""",
                """\tif (DOT11F_FAILED(status) || written < 2 || written > sizeof(buffer)) {
\t\tpe_err("Failed to re-pack the RSN IE (0x%08x, len %u)",
\t\t       status, written);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tpOld->length = (uint8_t)(written - 2);
\tqdf_mem_copy(pOld->info, buffer + 2, pOld->length);""",
            ),
        ],
    )

    # 4. rrm_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/rrm/rrm_api.c",
        "COS17_R7_W3_RRM_API_FIX",
        "rrm_api.c: fix OTA stack overflow in ch_buf formatting, heap OOB/leak in rrm_process_beacon_req, report leaks, NULL derefs, and rrm_cleanup bounds",
        [
            # 4.4a: rrm_set_max_tx_power_rsp NULL check
            (
                """\ttpMaxTxPowerParams pMaxTxParams = (tpMaxTxPowerParams) limMsgQ->bodyptr;
\tstruct pe_session *pe_session;
\tuint8_t sessionId, i;

\tif (qdf_is_macaddr_broadcast(&pMaxTxParams->bssId)) {""",
                """\t/* COS17_R7_W3_RRM_API_FIX */
\ttpMaxTxPowerParams pMaxTxParams = (tpMaxTxPowerParams) limMsgQ->bodyptr;
\tstruct pe_session *pe_session;
\tuint8_t sessionId, i;

\tif (!pMaxTxParams) {
\t\tpe_err("pMaxTxParams is NULL");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\tif (qdf_is_macaddr_broadcast(&pMaxTxParams->bssId)) {""",
            ),
            # 4.4b: rrm_process_link_measurement_request tx_ops NULL check
            (
                """\t\t\ttx_ops = wlan_reg_get_tx_ops(mac->psoc);

\t\t\tif (tx_ops->set_tpc_power)""",
                """\t\t\ttx_ops = wlan_reg_get_tx_ops(mac->psoc);

\t\t\tif (tx_ops && tx_ops->set_tpc_power)""",
            ),
            # 4.1a: ch_buf int buf_left/buf_cons
            (
                """\tuint8_t tmp_idx, buf_left, buf_cons;""",
                """\tuint8_t tmp_idx;
\tint buf_left, buf_cons;""",
            ),
            # 4.1b: ch_buf snprintf overflow guard
            (
                """\tbuf_left = sizeof(ch_buf);
\ttmp_buf = ch_buf;
\tfor (idx_rpt = 0; idx_rpt < ch_ctr; idx_rpt++) {
\t\tbuf_cons = qdf_snprint(tmp_buf, buf_left, "%d ",
\t\t\t\tpsbrr->channel_list.chan_freq_lst[idx_rpt]);
\t\tbuf_left -= buf_cons;
\t\ttmp_buf += buf_cons;
\t}""",
                """\tbuf_left = sizeof(ch_buf);
\ttmp_buf = ch_buf;
\tch_buf[0] = '\\0';
\tfor (idx_rpt = 0; idx_rpt < ch_ctr && buf_left > 1; idx_rpt++) {
\t\tbuf_cons = qdf_snprint(tmp_buf, buf_left, "%d ",
\t\t\t\tpsbrr->channel_list.chan_freq_lst[idx_rpt]);
\t\tif (buf_cons <= 0 || buf_cons >= buf_left)
\t\t\tbreak;
\t\tbuf_left -= buf_cons;
\t\ttmp_buf += buf_cons;
\t}""",
            ),
            # 4.2: rrm_process_beacon_req pass radiomes_report instead of NULL local report
            (
                """\ttRrmRetStatus rrm_status = eRRM_SUCCESS;
\ttpSirMacRadioMeasureReport report = NULL;
\ttpRRMReq curr_req;
\tQDF_STATUS status = QDF_STATUS_SUCCESS;

\tif (index  >= MAX_MEASUREMENT_REQUEST) {
\t\tstatus = rrm_reject_req(&report, rrm_req, num_report, index,
\t\t\t       rrm_req->MeasurementRequest[0].
\t\t\t\t\t\t\tmeasurement_type);
\t\treturn status;
\t}""",
                """\ttRrmRetStatus rrm_status = eRRM_SUCCESS;
\ttpRRMReq curr_req;
\tQDF_STATUS status = QDF_STATUS_SUCCESS;

\tif (index >= MAX_MEASUREMENT_REQUEST) {
\t\tstatus = rrm_reject_req(radiomes_report, rrm_req, num_report,
\t\t\t\t\tindex,
\t\t\t\t\trrm_req->MeasurementRequest[index].
\t\t\t\t\t\t\tmeasurement_type);
\t\treturn status;
\t}""",
            ),
            # 4.3a: rrm_process_radio_measurement_request leak on reject error
            (
                """\t\t\tif (QDF_IS_STATUS_ERROR(status)) {
\t\t\t\tpe_debug("Fail to Reject rrm req for index: %d",
\t\t\t\t\t i);
\t\t\t\treturn status;
\t\t\t}""",
                """\t\t\tif (QDF_IS_STATUS_ERROR(status)) {
\t\t\t\tpe_debug("Fail to Reject rrm req for index: %d",
\t\t\t\t\t i);
\t\t\t\tqdf_mem_free(report);
\t\t\t\treturn status;
\t\t\t}""",
            ),
            # 4.3b: rrm_process_radio_measurement_request leaks on beacon/default errors
            (
                """\t\t\tif (QDF_IS_STATUS_ERROR(status))
\t\t\t\treturn status;
\t\t\tbreak;
\t\tcase SIR_MAC_RRM_LCI_TYPE:
\t\tcase SIR_MAC_RRM_LOCATION_CIVIC_TYPE:
\t\tcase SIR_MAC_RRM_FINE_TIME_MEAS_TYPE:
\t\t\tpe_debug("RRM with type: %d sent to userspace",
\t\t\t    rrm_req->MeasurementRequest[i].measurement_type);
\t\t\tbreak;
\t\tdefault:
\t\t\t/* Send a report with incapabale bit set. */
\t\t\tstatus = update_rrm_report(mac_ctx, &report, rrm_req,
\t\t\t\t\t\t   &num_report, i);
\t\t\tif (QDF_STATUS_SUCCESS != status)
\t\t\t\treturn status;""",
                """\t\t\tif (QDF_IS_STATUS_ERROR(status)) {
\t\t\t\tqdf_mem_free(report);
\t\t\t\treturn status;
\t\t\t}
\t\t\tbreak;
\t\tcase SIR_MAC_RRM_LCI_TYPE:
\t\tcase SIR_MAC_RRM_LOCATION_CIVIC_TYPE:
\t\tcase SIR_MAC_RRM_FINE_TIME_MEAS_TYPE:
\t\t\tpe_debug("RRM with type: %d sent to userspace",
\t\t\t    rrm_req->MeasurementRequest[i].measurement_type);
\t\t\tbreak;
\t\tdefault:
\t\t\t/* Send a report with incapabale bit set. */
\t\t\tstatus = update_rrm_report(mac_ctx, &report, rrm_req,
\t\t\t\t\t\t   &num_report, i);
\t\t\tif (QDF_STATUS_SUCCESS != status) {
\t\t\t\tqdf_mem_free(report);
\t\t\t\treturn status;
\t\t\t}""",
            ),
            # 4.4c: rrm_cleanup bounds & underflow
            (
                """void rrm_cleanup(struct mac_context *mac, uint8_t idx)
{
\ttpRRMReq cur_rrm_req = NULL;

\tmac->rrm.rrmPEContext.num_active_request--;
\tpe_debug("Beacon report cleanup idx:%d, num_active_request:%d",
\t\t idx, mac->rrm.rrmPEContext.num_active_request);
\tcur_rrm_req = mac->rrm.rrmPEContext.pCurrentReq[idx];""",
                """void rrm_cleanup(struct mac_context *mac, uint8_t idx)
{
\ttpRRMReq cur_rrm_req = NULL;

\tif (idx >= MAX_MEASUREMENT_REQUEST) {
\t\tpe_err("Invalid RRM index %d", idx);
\t\treturn;
\t}
\tif (mac->rrm.rrmPEContext.num_active_request)
\t\tmac->rrm.rrmPEContext.num_active_request--;
\tpe_debug("Beacon report cleanup idx:%d, num_active_request:%d",
\t\t idx, mac->rrm.rrmPEContext.num_active_request);
\tcur_rrm_req = mac->rrm.rrmPEContext.pCurrentReq[idx];""",
            ),
        ],
    )

    # 5. lim_process_fils.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_fils.c",
        "COS17_R7_W3_LIM_FILS_FIX",
        "lim_process_fils.c: fix OTA stack OOB/underflow, KDE GTK/IGTK heap overflow, EAP TLV OOB/leaks, PMKR1 RSN bounds, and AEAD/config cleanup",
        [
            # 5.3: lim_process_fils_eap_tlv OOB read & duplicate TLV leaks
            (
                """\t\tcase SIR_FILS_EAP_TLV_KEYNAME_NAI:
\t\t\tauth_info->keyname = qdf_mem_malloc(tlv->length);
\t\t\tif (!auth_info->keyname)
\t\t\t\treturn 0;

\t\t\tqdf_mem_copy(auth_info->keyname,
\t\t\t\t     tlv->data, tlv->length);
\t\t\tauth_info->keylength = tlv->length;
\t\t\tdata_len -= (tlv->length + 2);
\t\t\twrapped_data += (tlv->length + 2);
\t\t\tbreak;
\t\tcase SIR_FILS_EAP_TLV_R_RK_LIFETIME:
\t\t\t/* TODO check this */
\t\t\tauth_info->r_rk_lifetime = lim_get_u32(tlv->data);
\t\t\tdata_len -= (tlv->length + 2);
\t\t\twrapped_data += (tlv->length + 2);
\t\t\tbreak;
\t\tcase SIR_FILS_EAP_TLV_R_MSK_LIFETIME:
\t\t\t/* TODO check this */
\t\t\tauth_info->r_msk_lifetime = lim_get_u32(tlv->data);
\t\t\tdata_len -= (tlv->length + 2);
\t\t\twrapped_data += (tlv->length + 2);
\t\t\tbreak;
\t\tcase SIR_FILS_EAP_TLV_DOMAIN_NAME:
\t\t\tauth_info->domain_name = qdf_mem_malloc(tlv->length);""",
                """\t\t/* COS17_R7_W3_LIM_FILS_FIX */
\t\tcase SIR_FILS_EAP_TLV_KEYNAME_NAI:
\t\t\tif (!tlv->length)
\t\t\t\treturn 0;
\t\t\tqdf_mem_free(auth_info->keyname);
\t\t\tauth_info->keyname = qdf_mem_malloc(tlv->length);
\t\t\tif (!auth_info->keyname)
\t\t\t\treturn 0;

\t\t\tqdf_mem_copy(auth_info->keyname,
\t\t\t\t     tlv->data, tlv->length);
\t\t\tauth_info->keylength = tlv->length;
\t\t\tdata_len -= (tlv->length + 2);
\t\t\twrapped_data += (tlv->length + 2);
\t\t\tbreak;
\t\tcase SIR_FILS_EAP_TLV_R_RK_LIFETIME:
\t\t\tif (tlv->length < sizeof(uint32_t))
\t\t\t\treturn 0;
\t\t\t/* TODO check this */
\t\t\tauth_info->r_rk_lifetime = lim_get_u32(tlv->data);
\t\t\tdata_len -= (tlv->length + 2);
\t\t\twrapped_data += (tlv->length + 2);
\t\t\tbreak;
\t\tcase SIR_FILS_EAP_TLV_R_MSK_LIFETIME:
\t\t\tif (tlv->length < sizeof(uint32_t))
\t\t\t\treturn 0;
\t\t\t/* TODO check this */
\t\t\tauth_info->r_msk_lifetime = lim_get_u32(tlv->data);
\t\t\tdata_len -= (tlv->length + 2);
\t\t\twrapped_data += (tlv->length + 2);
\t\t\tbreak;
\t\tcase SIR_FILS_EAP_TLV_DOMAIN_NAME:
\t\t\tif (!tlv->length)
\t\t\t\treturn 0;
\t\t\tqdf_mem_free(auth_info->domain_name);
\t\t\tauth_info->domain_name = qdf_mem_malloc(tlv->length);""",
            ),
            # 5.1a: lim_process_auth_wrapped_data signed auth_tag_len & data_len >= 8
            (
                """\tuint8_t auth_tag_len;

\tfils_info = pe_session->fils_info;
\tinput_data[0] = wrapped_data;
\tinput_len[0] = data_len;

\tif (!fils_info)
\t\treturn QDF_STATUS_E_FAILURE;

\tpe_debug("trying to process the wrappped data");""",
                """\tint auth_tag_len;

\tfils_info = pe_session->fils_info;
\tinput_data[0] = wrapped_data;
\tinput_len[0] = data_len;

\tif (!fils_info || !wrapped_data || data_len < 8)
\t\treturn QDF_STATUS_E_FAILURE;

\tpe_debug("trying to process the wrappped data");""",
            ),
            # 5.1b: lim_process_auth_wrapped_data new_len / auth_tag_len / hash bounds
            (
                """\t/* Parse attached TLVs */
\tnew_len = lim_process_fils_eap_tlv(pe_session,
\t\t\t\twrapped_data, remaining_len);

\twrapped_data += remaining_len - new_len;
\tremaining_len = new_len;
\t/* Remove cryptosuite */
\tcrypto = *wrapped_data;
\twrapped_data++;
\tremaining_len--;

\tauth_tag_len = lim_get_auth_tag_len(crypto);
\tinput_len[0] -= auth_tag_len;
\t/* if we have auth tag remaining */
\tif (remaining_len == auth_tag_len) {
\t\tqdf_get_hmac_hash(HMAC_SHA256_CRYPTO_TYPE,
\t\t\t\tfils_info->fils_rik,
\t\t\t\tfils_info->fils_rik_len,
\t\t\t\tSINGLE_ELEMENT_HASH_CNT,
\t\t\t\tinput_data, input_len, hash);
\t} else {
\t\tpe_err("invalid remaining len %d",
\t\t\tremaining_len);
\t}
\tif (qdf_mem_cmp(wrapped_data, hash, auth_tag_len)) {""",
                """\t/* Parse attached TLVs */
\tnew_len = lim_process_fils_eap_tlv(pe_session,
\t\t\t\twrapped_data, remaining_len);
\tif (!new_len || new_len > remaining_len) {
\t\tpe_err("invalid wrapped data remaining len %u", new_len);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\twrapped_data += remaining_len - new_len;
\tremaining_len = new_len;
\t/* Remove cryptosuite */
\tcrypto = *wrapped_data;
\twrapped_data++;
\tremaining_len--;

\tauth_tag_len = lim_get_auth_tag_len(crypto);
\tif (auth_tag_len <= 0 || auth_tag_len > (int)sizeof(hash) ||
\t    remaining_len != (uint32_t)auth_tag_len ||
\t    input_len[0] < (uint32_t)auth_tag_len) {
\t\tpe_err("invalid auth_tag_len %d remaining %u",
\t\t       auth_tag_len, remaining_len);
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tinput_len[0] -= (uint32_t)auth_tag_len;
\tqdf_get_hmac_hash(HMAC_SHA256_CRYPTO_TYPE,
\t\t\t  fils_info->fils_rik,
\t\t\t  fils_info->fils_rik_len,
\t\t\t  SINGLE_ELEMENT_HASH_CNT,
\t\t\t  input_data, input_len, hash);
\tif (qdf_mem_cmp(wrapped_data, hash, auth_tag_len)) {""",
            ),
            # 5.4: lim_generate_fils_pmkr1_name rsn_ie underflow/overflow
            (
                """\tif (fils_info->rsn_ie_len) {
\t\tif (fils_info->group_mgmt_cipher_present) {
\t\t\t/*
\t\t\t * If 802.11w is enabled, group management cipher
\t\t\t * suite is added at the end of RSN IE after
\t\t\t * PMKID. Since the driver has opaque RSN IE
\t\t\t * saved in fils_session, strip the last 4 bytes
\t\t\t * of the RSN IE to get group mgmt cipher suite.
\t\t\t * Then copy the PMKID followed by the grp mgmt cipher
\t\t\t * suite.
\t\t\t */
\t\t\tbuf = fils_info->rsn_ie + fils_info->rsn_ie_len - 4;
\t\t\tqdf_mem_copy(gp_mgmt_cipher_suite, buf, 4);
\t\t\tbuf -= 2;
\t\t} else {
\t\t\tbuf = fils_info->rsn_ie + fils_info->rsn_ie_len;
\t\t}""",
                """\tif (fils_info->rsn_ie_len) {
\t\tuint16_t extra = fils_info->group_mgmt_cipher_present ?
\t\t\t\t FILS_PMK_NAME_LEN : (2 + FILS_PMK_NAME_LEN);

\t\tif ((fils_info->group_mgmt_cipher_present &&
\t\t     fils_info->rsn_ie_len < 6) ||
\t\t    fils_info->rsn_ie_len + extra > sizeof(fils_info->rsn_ie) ||
\t\t    (uint16_t)fils_info->rsn_ie[1] + extra > WLAN_MAX_IE_LEN) {
\t\t\tpe_err("FT-FILS: Invalid RSN IE len %d",
\t\t\t       fils_info->rsn_ie_len);
\t\t\tqdf_mem_zero(hash, SHA384_DIGEST_SIZE);
\t\t\tqdf_mem_free(hash);
\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t}
\t\tif (fils_info->group_mgmt_cipher_present) {
\t\t\t/*
\t\t\t * If 802.11w is enabled, group management cipher
\t\t\t * suite is added at the end of RSN IE after
\t\t\t * PMKID. Since the driver has opaque RSN IE
\t\t\t * saved in fils_session, strip the last 4 bytes
\t\t\t * of the RSN IE to get group mgmt cipher suite.
\t\t\t * Then copy the PMKID followed by the grp mgmt cipher
\t\t\t * suite.
\t\t\t */
\t\t\tbuf = fils_info->rsn_ie + fils_info->rsn_ie_len - 4;
\t\t\tqdf_mem_copy(gp_mgmt_cipher_suite, buf, 4);
\t\t\tbuf -= 2;
\t\t} else {
\t\t\tbuf = fils_info->rsn_ie + fils_info->rsn_ie_len;
\t\t}""",
            ),
            # 5.5a: lim_update_fils_config clamp before assign
            (
                """\tpe_fils_info->is_fils_connection = fils_info->is_fils_connection;
\tpe_fils_info->keyname_nai_length = fils_info->key_nai_length;
\tpe_fils_info->fils_rrk_len = fils_info->r_rk_length;
\tpe_fils_info->akm = fils_info->akm_type;
\tpe_fils_info->auth = fils_info->auth_type;
\tpe_fils_info->sequence_number = fils_info->erp_sequence_number;

\tif (fils_info->key_nai_length > FILS_MAX_KEYNAME_NAI_LENGTH) {
\t\tpe_err("Restricting the key_nai_length of %d to max %d",
\t\t       fils_info->key_nai_length,
\t\t       FILS_MAX_KEYNAME_NAI_LENGTH);
\t\tfils_info->key_nai_length = FILS_MAX_KEYNAME_NAI_LENGTH;
\t}""",
                """\tif (fils_info->key_nai_length > FILS_MAX_KEYNAME_NAI_LENGTH) {
\t\tpe_err("Restricting the key_nai_length of %d to max %d",
\t\t       fils_info->key_nai_length,
\t\t       FILS_MAX_KEYNAME_NAI_LENGTH);
\t\tfils_info->key_nai_length = FILS_MAX_KEYNAME_NAI_LENGTH;
\t}

\tpe_fils_info->is_fils_connection = fils_info->is_fils_connection;
\tpe_fils_info->keyname_nai_length = fils_info->key_nai_length;
\tpe_fils_info->fils_rrk_len = fils_info->r_rk_length;
\tpe_fils_info->akm = fils_info->akm_type;
\tpe_fils_info->auth = fils_info->auth_type;
\tpe_fils_info->sequence_number = fils_info->erp_sequence_number;""",
            ),
            # 5.5b: lim_update_fils_config NULL keyname_nai_data on rrk OOM
            (
                """\t\tif (!pe_fils_info->fils_rrk) {
\t\t\tqdf_mem_free(pe_fils_info->keyname_nai_data);
\t\t\treturn;
\t\t}""",
                """\t\tif (!pe_fils_info->fils_rrk) {
\t\t\tqdf_mem_free(pe_fils_info->keyname_nai_data);
\t\t\tpe_fils_info->keyname_nai_data = NULL;
\t\t\treturn;
\t\t}""",
            ),
            # 5.5c: lim_update_fils_config clamp rsn_ie_len
            (
                """\tpe_fils_info->rsn_ie_len = sme_join_req->rsnIE.length;
\tqdf_mem_copy(pe_fils_info->rsn_ie,
\t\t     sme_join_req->rsnIE.rsnIEdata,
\t\t     sme_join_req->rsnIE.length);""",
                """\tpe_fils_info->rsn_ie_len = QDF_MIN((size_t)sme_join_req->rsnIE.length,
\t\t\t\t\t   sizeof(pe_fils_info->rsn_ie));
\tqdf_mem_copy(pe_fils_info->rsn_ie,
\t\t     sme_join_req->rsnIE.rsnIEdata,
\t\t     pe_fils_info->rsn_ie_len);""",
            ),
            # 5.5d: populate_fils_connect_params NULL dangling fils_join_rsp on OOM
            (
                """\tfils_join_rsp->fils_pmk = qdf_mem_malloc(fils_info->fils_pmk_len);
\tif (!fils_join_rsp->fils_pmk) {
\t\tqdf_mem_free(fils_join_rsp);
\t\tpe_delete_fils_info(session);
\t\treturn;
\t}""",
                """\tfils_join_rsp->fils_pmk = qdf_mem_malloc(fils_info->fils_pmk_len);
\tif (!fils_join_rsp->fils_pmk) {
\t\tqdf_mem_free(fils_join_rsp);
\t\tsme_join_rsp->fils_join_rsp = NULL;
\t\tpe_delete_fils_info(session);
\t\treturn;
\t}""",
            ),
            # 5.2: lim_process_fils_kde_list GTK/IGTK heap overflow
            (
                """\t\t\tcase DATA_TYPE_GTK:
\t\t\t\tif (data_len < GTK_OFFSET) {
\t\t\t\t\tpe_err("Invalid KDE data_len %d",
\t\t\t\t\t\tdata_len);
\t\t\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t\t\t}
\t\t\t\tqdf_mem_copy(fils_info->gtk, (ie_data +
\t\t\t\t\t     GTK_OFFSET), (data_len -
\t\t\t\t\t     GTK_OFFSET));
\t\t\t\tfils_info->gtk_len = (data_len - GTK_OFFSET);
\t\t\t\tbreak;

\t\t\tcase DATA_TYPE_IGTK:
\t\t\t\tif (data_len < IGTK_OFFSET) {
\t\t\t\t\tpe_err("Invalid KDE data_len %d",
\t\t\t\t\t\tdata_len);
\t\t\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t\t\t}
\t\t\t\tfils_info->igtk_len = (data_len - IGTK_OFFSET);
\t\t\t\tqdf_mem_copy(fils_info->igtk, (ie_data +
\t\t\t\t\t     IGTK_OFFSET), (data_len -
\t\t\t\t\t     IGTK_OFFSET));""",
                """\t\t\tcase DATA_TYPE_GTK:
\t\t\t\tif (data_len < GTK_OFFSET ||
\t\t\t\t    (data_len - GTK_OFFSET) >
\t\t\t\t    sizeof(fils_info->gtk)) {
\t\t\t\t\tpe_err("Invalid KDE data_len %d",
\t\t\t\t\t\tdata_len);
\t\t\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t\t\t}
\t\t\t\tqdf_mem_copy(fils_info->gtk, (ie_data +
\t\t\t\t\t     GTK_OFFSET), (data_len -
\t\t\t\t\t     GTK_OFFSET));
\t\t\t\tfils_info->gtk_len = (data_len - GTK_OFFSET);
\t\t\t\tbreak;

\t\t\tcase DATA_TYPE_IGTK:
\t\t\t\tif (data_len < IGTK_OFFSET ||
\t\t\t\t    (data_len - IGTK_OFFSET) >
\t\t\t\t    sizeof(fils_info->igtk)) {
\t\t\t\t\tpe_err("Invalid KDE data_len %d",
\t\t\t\t\t\tdata_len);
\t\t\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t\t\t}
\t\t\t\tfils_info->igtk_len = (data_len - IGTK_OFFSET);
\t\t\t\tqdf_mem_copy(fils_info->igtk, (ie_data +
\t\t\t\t\t     IGTK_OFFSET), (data_len -
\t\t\t\t\t     IGTK_OFFSET));""",
            ),
            # 5.5e: lim_update_fils_hlp_data zero hlp_data_len before alloc
            (
                """\tif (frm_hlp_data && frm_hlp_len) {
\t\tqdf_mem_free(pe_fils_info->hlp_data);
\t\tpe_fils_info->hlp_data = qdf_mem_malloc(frm_hlp_len);
\t\tif (!pe_fils_info->hlp_data)
\t\t\treturn;""",
                """\tif (frm_hlp_data && frm_hlp_len) {
\t\tqdf_mem_free(pe_fils_info->hlp_data);
\t\tpe_fils_info->hlp_data_len = 0;
\t\tpe_fils_info->hlp_data = qdf_mem_malloc(frm_hlp_len);
\t\tif (!pe_fils_info->hlp_data)
\t\t\treturn;""",
            ),
            # 5.5f: aead_encrypt_assoc_req frm_len underflow
            (
                """\tdata = frm + sizeof(tSirMacMgmtHdr);

\t/*
\t * plain_text is the packet data after FILS session IE
\t * which needs to be encrypted. Get plain_text ptr and
\t * plain_text_len values using find_ptr_aft_fils_session_ie()
\t */
\tstatus = find_ie_data_after_fils_session_ie(mac_ctx, data +""",
                """\tif (*frm_len < FIXED_PARAM_OFFSET_ASSOC_REQ) {
\t\tpe_err("Invalid assoc req payload len %u", *frm_len);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tdata = frm + sizeof(tSirMacMgmtHdr);

\t/*
\t * plain_text is the packet data after FILS session IE
\t * which needs to be encrypted. Get plain_text ptr and
\t * plain_text_len values using find_ptr_aft_fils_session_ie()
\t */
\tstatus = find_ie_data_after_fils_session_ie(mac_ctx, data +""",
            ),
            # 5.5g: aead_decrypt_assoc_rsp NULL fils_info check
            (
                """\tif (*n_frame < FIXED_PARAM_OFFSET_ASSOC_RSP) {
\t\tpe_debug("payload len is less than ASSOC RES offset");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tif (!fils_info || *n_frame < FIXED_PARAM_OFFSET_ASSOC_RSP) {
\t\tpe_debug("invalid fils_info or payload len");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            # 5.5h: aead_decrypt_assoc_rsp fils_ies_len < AES_BLOCK_SIZE
            (
                """\tdata_len = (*n_frame) - fils_ies_len;

\tif (fils_aead_decrypt(fils_info->kek, fils_info->kek_len,""",
                """\tif (fils_ies_len < AES_BLOCK_SIZE) {
\t\tpe_err("Invalid FILS encrypted IE len %u", fils_ies_len);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tdata_len = (*n_frame) - fils_ies_len;

\tif (fils_aead_decrypt(fils_info->kek, fils_info->kek_len,""",
            ),
        ],
    )

    # 6. lim_process_sme_req_messages.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_sme_req_messages.c",
        "COS17_R7_W3_LIM_SME_REQ_FIX",
        "lim_process_sme_req_messages.c: fix OTA TPE heap overflow, 6G vdev ref leak, RSNXE off-by-2, join/roam/add_ie leaks, and NULL/bounds checks",
        [
            # 6.2: lim_is_6g_allowed_sec vdev refcount leak on all 5 return paths
            (
                """\tif (wlan_crypto_check_open_none(mac->psoc, session->vdev_id)) {
\t\tpe_err("open mode sec not allowed for 6G conn");
\t\treturn false;
\t}

\tif (!session->limRmfEnabled) {
\t\tpe_err("rmf enabled is false");
\t\treturn false;
\t}

\tkeymgmt = wlan_crypto_get_param(vdev, WLAN_CRYPTO_PARAM_KEY_MGMT);
\tif (!keymgmt ||
\t    (keymgmt & (1 << WLAN_CRYPTO_KEY_MGMT_NONE |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_SAE |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_FT_SAE |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_FILS_SHA256 |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_FILS_SHA384 |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_FT_FILS_SHA256 |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_FT_FILS_SHA384 |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_IEEE8021X_SUITE_B |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_IEEE8021X_SUITE_B_192 |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_OWE)))
\t\tstatus = true;
\telse
\t\tpe_err("Invalid key_mgmt %0X for 6G connection, vdev %d",
\t\t       keymgmt, session->vdev_id);

\tif (!(keymgmt & (1 << WLAN_CRYPTO_KEY_MGMT_SAE |
\t\t\t 1 << WLAN_CRYPTO_KEY_MGMT_FT_SAE)))
\t\treturn status;

\tie_len = lim_get_ielen_from_bss_description(
\t\t\t&session->lim_join_req->bssDescription);
\tif (!wlan_get_ie_ptr_from_eid(WLAN_ELEMID_RSNXE,
\t\t(uint8_t *)session->lim_join_req->bssDescription.ieFields,
\t\tie_len)) {
\t\tpe_err("RSNXE IE not present in beacon for 6G conn");
\t\treturn false;
\t}

\tif (!wlan_get_ie_ptr_from_eid(WLAN_ELEMID_RSNXE,
\t\t\t\tsession->lim_join_req->addIEAssoc.addIEdata,
\t\t\t\tsession->lim_join_req->addIEAssoc.length)) {
\t\tpe_err("RSNXE IE not present in assoc add IE data for 6G conn");
\t\treturn false;
\t}

\treturn status;""",
                """\t/* COS17_R7_W3_LIM_SME_REQ_FIX */
\tif (wlan_crypto_check_open_none(mac->psoc, session->vdev_id)) {
\t\tpe_err("open mode sec not allowed for 6G conn");
\t\tgoto out;
\t}

\tif (!session->limRmfEnabled) {
\t\tpe_err("rmf enabled is false");
\t\tgoto out;
\t}

\tkeymgmt = wlan_crypto_get_param(vdev, WLAN_CRYPTO_PARAM_KEY_MGMT);
\tif (!keymgmt ||
\t    (keymgmt & (1 << WLAN_CRYPTO_KEY_MGMT_NONE |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_SAE |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_FT_SAE |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_FILS_SHA256 |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_FILS_SHA384 |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_FT_FILS_SHA256 |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_FT_FILS_SHA384 |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_IEEE8021X_SUITE_B |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_IEEE8021X_SUITE_B_192 |
\t\t\t1 << WLAN_CRYPTO_KEY_MGMT_OWE)))
\t\tstatus = true;
\telse
\t\tpe_err("Invalid key_mgmt %0X for 6G connection, vdev %d",
\t\t       keymgmt, session->vdev_id);

\tif (!(keymgmt & (1 << WLAN_CRYPTO_KEY_MGMT_SAE |
\t\t\t 1 << WLAN_CRYPTO_KEY_MGMT_FT_SAE)))
\t\tgoto out;

\tie_len = lim_get_ielen_from_bss_description(
\t\t\t&session->lim_join_req->bssDescription);
\tif (!wlan_get_ie_ptr_from_eid(WLAN_ELEMID_RSNXE,
\t\t(uint8_t *)session->lim_join_req->bssDescription.ieFields,
\t\tie_len)) {
\t\tpe_err("RSNXE IE not present in beacon for 6G conn");
\t\tstatus = false;
\t\tgoto out;
\t}

\tif (!wlan_get_ie_ptr_from_eid(WLAN_ELEMID_RSNXE,
\t\t\t\tsession->lim_join_req->addIEAssoc.addIEdata,
\t\t\t\tsession->lim_join_req->addIEAssoc.length)) {
\t\tpe_err("RSNXE IE not present in assoc add IE data for 6G conn");
\t\tstatus = false;
\t\tgoto out;
\t}

out:
\twlan_objmgr_vdev_release_ref(vdev, WLAN_LEGACY_SME_ID);
\treturn status;""",
            ),
            # 6.3a: lim_rebuild_rsnxe_cap cap_len < length
            (
                """\trsnxe_cap = wlan_crypto_parse_rsnxe_ie(rsnx_ie, &cap_len);
\tif (!rsnxe_cap)
\t\treturn NULL;""",
                """\trsnxe_cap = wlan_crypto_parse_rsnxe_ie(rsnx_ie, &cap_len);
\tif (!rsnxe_cap || cap_len < length)
\t\treturn NULL;""",
            ),
            # 6.3b: lim_strip_rsnx_ie off-by-2 overflow
            (
                """\t/* Append the new RSNXE to the assoc ie */
\tif (add_ie_len + new_rsnxe[1] >= SIR_MAC_MAX_ADD_IE_LENGTH) {""",
                """\t/* Append the new RSNXE to the assoc ie */
\tif (add_ie_len + new_rsnxe[1] + 2 > SIR_MAC_MAX_ADD_IE_LENGTH) {""",
            ),
            # 6.4a: __lim_process_sme_join_req init mlm_join_req = NULL
            (
                """\ttLimMlmJoinReq *mlm_join_req;""",
                """\ttLimMlmJoinReq *mlm_join_req = NULL;""",
            ),
            # 6.4b: __lim_process_sme_join_req !mlme_obj leak & stall
            (
                """\t\tmlme_obj = wlan_vdev_mlme_get_cmpt_obj(session->vdev);
\t\tif (!mlme_obj)
\t\t\treturn;""",
                """\t\tmlme_obj = wlan_vdev_mlme_get_cmpt_obj(session->vdev);
\t\tif (!mlme_obj) {
\t\t\tret_code = eSIR_SME_RESOURCES_UNAVAILABLE;
\t\t\tgoto end;
\t\t}""",
            ),
            # 6.4c: __lim_process_sme_join_req avoid double-free before goto end
            (
                """\t\tstatus = lim_send_join_req(session, mlm_join_req);
\t\tif (QDF_IS_STATUS_ERROR(status)) {
\t\t\tqdf_mem_free(mlm_join_req);
\t\t\tret_code = eSIR_SME_REFUSED;
\t\t\tgoto end;
\t\t}
\t\treturn;""",
                """\t\tstatus = lim_send_join_req(session, mlm_join_req);
\t\tif (QDF_IS_STATUS_ERROR(status)) {
\t\t\tret_code = eSIR_SME_REFUSED;
\t\t\tgoto end;
\t\t}
\t\treturn;""",
            ),
            # 6.4d: __lim_process_sme_join_req free mlm_join_req at end:
            (
                """end:
\tvdev_id = in_req->vdev_id;

\tif (sme_join_req) {""",
                """end:
\tvdev_id = in_req->vdev_id;

\tif (mlm_join_req) {
\t\tqdf_mem_free(mlm_join_req);
\t\tmlm_join_req = NULL;
\t}
\tif (sme_join_req) {""",
            ),
            # 6.1a: lim_parse_tpe_ie OTA heap overflow & get_next_higher_bw OOB
            (
                """\tif (non_psd_set && !psd_set) {
\t\tsingle_tpe = tpe_ies[non_psd_index];
\t\tvdev_mlme->reg_tpc_obj.is_psd_power = false;
\t\tvdev_mlme->reg_tpc_obj.eirp_power = 0;
\t\tvdev_mlme->reg_tpc_obj.num_pwr_levels =
\t\t\t\t\tsingle_tpe.max_tx_pwr_count + 1;

\t\tch_params.ch_width = CH_WIDTH_20MHZ;

\t\tfor (i = 0; i < single_tpe.max_tx_pwr_count + 1; i++) {
\t\t\twlan_reg_set_channel_params_for_freq(mac->pdev,
\t\t\t\t\t\t\t     curr_op_freq, 0,
\t\t\t\t\t\t\t     &ch_params);
\t\t\tif (vdev_mlme->reg_tpc_obj.tpe[i] !=
\t\t\t    single_tpe.tx_power[i] ||
\t\t\t    vdev_mlme->reg_tpc_obj.frequency[i] !=
\t\t\t    ch_params.mhz_freq_seg0)
\t\t\t\t*has_tpe_updated = true;
\t\t\tvdev_mlme->reg_tpc_obj.frequency[i] =
\t\t\t\t\t\t\tch_params.mhz_freq_seg0;
\t\t\tvdev_mlme->reg_tpc_obj.tpe[i] = single_tpe.tx_power[i];
\t\t\tch_params.ch_width =
\t\t\t\tget_next_higher_bw[ch_params.ch_width];
\t\t}
\t}

\tif (psd_set) {
\t\tsingle_tpe = tpe_ies[psd_index];
\t\tvdev_mlme->reg_tpc_obj.is_psd_power = true;
\t\tnum_octets =
\t\t\tlim_get_num_tpe_octets(single_tpe.max_tx_pwr_count);
\t\tvdev_mlme->reg_tpc_obj.num_pwr_levels = num_octets;

\t\tch_params.ch_width = session->ch_width;
\t\twlan_reg_set_channel_params_for_freq(mac->pdev, curr_op_freq, 0,
\t\t\t\t\t\t     &ch_params);

\t\tif (ch_params.mhz_freq_seg1)
\t\t\tcurr_freq = ch_params.mhz_freq_seg1 - bw_val / 2 + 10;
\t\telse
\t\t\tcurr_freq = ch_params.mhz_freq_seg0 - bw_val / 2 + 10;

\t\tif (!num_octets) {
\t\t\tif (!he_op->oper_info_6g_present)
\t\t\t\tch_width = session->ch_width;
\t\t\telse
\t\t\t\tch_width = he_op->oper_info_6g.info.ch_width;
\t\t\tnum_octets = lim_get_num_pwr_levels(true,
\t\t\t\t\t\t\t    session->ch_width);
\t\t\tvdev_mlme->reg_tpc_obj.num_pwr_levels = num_octets;
\t\t\tfor (i = 0; i < num_octets; i++) {
\t\t\t\tif (vdev_mlme->reg_tpc_obj.tpe[i] !=
\t\t\t\t    single_tpe.tx_power[0] ||
\t\t\t\t    vdev_mlme->reg_tpc_obj.frequency[i] !=
\t\t\t\t    curr_freq)
\t\t\t\t\t*has_tpe_updated = true;
\t\t\t\tvdev_mlme->reg_tpc_obj.frequency[i] = curr_freq;
\t\t\t\tcurr_freq += 20;
\t\t\t\tvdev_mlme->reg_tpc_obj.tpe[i] =
\t\t\t\t\t\t\tsingle_tpe.tx_power[0];
\t\t\t}
\t\t} else {
\t\t\tfor (i = 0; i < num_octets; i++) {
\t\t\t\tif (vdev_mlme->reg_tpc_obj.tpe[i] !=
\t\t\t\t    single_tpe.tx_power[i] ||
\t\t\t\t    vdev_mlme->reg_tpc_obj.frequency[i] !=
\t\t\t\t    curr_freq)
\t\t\t\t\t*has_tpe_updated = true;
\t\t\t\tvdev_mlme->reg_tpc_obj.frequency[i] = curr_freq;
\t\t\t\tcurr_freq += 20;
\t\t\t\tvdev_mlme->reg_tpc_obj.tpe[i] =
\t\t\t\t\t\t\tsingle_tpe.tx_power[i];
\t\t\t}
\t\t}
\t}

\tif (non_psd_set) {
\t\tsingle_tpe = tpe_ies[non_psd_index];
\t\tvdev_mlme->reg_tpc_obj.eirp_power =
\t\t\tsingle_tpe.tx_power[single_tpe.max_tx_pwr_count];
\t\tpe_debug("eirp_power %d", vdev_mlme->reg_tpc_obj.eirp_power);
\t\tif (!psd_set)
\t\t\tvdev_mlme->reg_tpc_obj.is_psd_power = false;
\t}""",
                """\tif (non_psd_set && !psd_set) {
\t\tuint8_t max_levels;

\t\tsingle_tpe = tpe_ies[non_psd_index];
\t\tvdev_mlme->reg_tpc_obj.is_psd_power = false;
\t\tvdev_mlme->reg_tpc_obj.eirp_power = 0;
\t\tmax_levels = QDF_MIN((uint8_t)(single_tpe.max_tx_pwr_count + 1),
\t\t\t\t     single_tpe.num_tx_power);
\t\tmax_levels = QDF_MIN(max_levels,
\t\t\t\t     (uint8_t)QDF_ARRAY_SIZE(single_tpe.tx_power));
\t\tmax_levels = QDF_MIN(max_levels, (uint8_t)MAX_NUM_PWR_LEVEL);

\t\tch_params.ch_width = CH_WIDTH_20MHZ;

\t\tfor (i = 0; i < max_levels; i++) {
\t\t\tif (ch_params.ch_width >=
\t\t\t    QDF_ARRAY_SIZE(get_next_higher_bw))
\t\t\t\tbreak;
\t\t\twlan_reg_set_channel_params_for_freq(mac->pdev,
\t\t\t\t\t\t\t     curr_op_freq, 0,
\t\t\t\t\t\t\t     &ch_params);
\t\t\tif (vdev_mlme->reg_tpc_obj.tpe[i] !=
\t\t\t    single_tpe.tx_power[i] ||
\t\t\t    vdev_mlme->reg_tpc_obj.frequency[i] !=
\t\t\t    ch_params.mhz_freq_seg0)
\t\t\t\t*has_tpe_updated = true;
\t\t\tvdev_mlme->reg_tpc_obj.frequency[i] =
\t\t\t\t\t\t\tch_params.mhz_freq_seg0;
\t\t\tvdev_mlme->reg_tpc_obj.tpe[i] = single_tpe.tx_power[i];
\t\t\tch_params.ch_width =
\t\t\t\tget_next_higher_bw[ch_params.ch_width];
\t\t}
\t\tvdev_mlme->reg_tpc_obj.num_pwr_levels = i;
\t}

\tif (psd_set) {
\t\tsingle_tpe = tpe_ies[psd_index];
\t\tvdev_mlme->reg_tpc_obj.is_psd_power = true;
\t\tnum_octets =
\t\t\tlim_get_num_tpe_octets(single_tpe.max_tx_pwr_count);

\t\tch_params.ch_width = session->ch_width;
\t\twlan_reg_set_channel_params_for_freq(mac->pdev, curr_op_freq, 0,
\t\t\t\t\t\t     &ch_params);

\t\tif (ch_params.mhz_freq_seg1)
\t\t\tcurr_freq = ch_params.mhz_freq_seg1 - bw_val / 2 + 10;
\t\telse
\t\t\tcurr_freq = ch_params.mhz_freq_seg0 - bw_val / 2 + 10;

\t\tif (!num_octets) {
\t\t\tif (!he_op->oper_info_6g_present)
\t\t\t\tch_width = session->ch_width;
\t\t\telse
\t\t\t\tch_width = he_op->oper_info_6g.info.ch_width;
\t\t\tnum_octets = lim_get_num_pwr_levels(true,
\t\t\t\t\t\t\t    session->ch_width);
\t\t\tif (num_octets > MAX_NUM_PWR_LEVEL)
\t\t\t\tnum_octets = MAX_NUM_PWR_LEVEL;
\t\t\tif (!single_tpe.num_tx_power)
\t\t\t\tnum_octets = 0;
\t\t\tvdev_mlme->reg_tpc_obj.num_pwr_levels = num_octets;
\t\t\tfor (i = 0; i < num_octets; i++) {
\t\t\t\tif (vdev_mlme->reg_tpc_obj.tpe[i] !=
\t\t\t\t    single_tpe.tx_power[0] ||
\t\t\t\t    vdev_mlme->reg_tpc_obj.frequency[i] !=
\t\t\t\t    curr_freq)
\t\t\t\t\t*has_tpe_updated = true;
\t\t\t\tvdev_mlme->reg_tpc_obj.frequency[i] = curr_freq;
\t\t\t\tcurr_freq += 20;
\t\t\t\tvdev_mlme->reg_tpc_obj.tpe[i] =
\t\t\t\t\t\t\tsingle_tpe.tx_power[0];
\t\t\t}
\t\t} else {
\t\t\tnum_octets = QDF_MIN(num_octets,
\t\t\t\t\t     single_tpe.num_tx_power);
\t\t\tnum_octets = QDF_MIN(num_octets,
\t\t\t\t\t     (uint8_t)QDF_ARRAY_SIZE(single_tpe.tx_power));
\t\t\tnum_octets = QDF_MIN(num_octets,
\t\t\t\t\t     (uint8_t)MAX_NUM_PWR_LEVEL);
\t\t\tvdev_mlme->reg_tpc_obj.num_pwr_levels = num_octets;
\t\t\tfor (i = 0; i < num_octets; i++) {
\t\t\t\tif (vdev_mlme->reg_tpc_obj.tpe[i] !=
\t\t\t\t    single_tpe.tx_power[i] ||
\t\t\t\t    vdev_mlme->reg_tpc_obj.frequency[i] !=
\t\t\t\t    curr_freq)
\t\t\t\t\t*has_tpe_updated = true;
\t\t\t\tvdev_mlme->reg_tpc_obj.frequency[i] = curr_freq;
\t\t\t\tcurr_freq += 20;
\t\t\t\tvdev_mlme->reg_tpc_obj.tpe[i] =
\t\t\t\t\t\t\tsingle_tpe.tx_power[i];
\t\t\t}
\t\t}
\t}

\tif (non_psd_set) {
\t\tuint8_t pwr_idx;

\t\tsingle_tpe = tpe_ies[non_psd_index];
\t\tif (single_tpe.num_tx_power) {
\t\t\tpwr_idx = QDF_MIN((uint8_t)single_tpe.max_tx_pwr_count,
\t\t\t\t\t  (uint8_t)(single_tpe.num_tx_power - 1));
\t\t\tif (pwr_idx >= QDF_ARRAY_SIZE(single_tpe.tx_power))
\t\t\t\tpwr_idx = QDF_ARRAY_SIZE(single_tpe.tx_power) - 1;
\t\t\tvdev_mlme->reg_tpc_obj.eirp_power =
\t\t\t\tsingle_tpe.tx_power[pwr_idx];
\t\t}
\t\tpe_debug("eirp_power %d", vdev_mlme->reg_tpc_obj.eirp_power);
\t\tif (!psd_set)
\t\t\tvdev_mlme->reg_tpc_obj.is_psd_power = false;
\t}""",
            ),
            # 6.1b: lim_calculate_tpc get_next_higher_bw bounds
            (
                """\t\t\t\tif (ch_params.ch_width != CH_WIDTH_INVALID)
\t\t\t\t\tch_params.ch_width =
\t\t\t\t\t\tget_next_higher_bw[ch_params.ch_width];""",
                """\t\t\t\tif (ch_params.ch_width <
\t\t\t\t    QDF_ARRAY_SIZE(get_next_higher_bw))
\t\t\t\t\tch_params.ch_width =
\t\t\t\t\t\tget_next_higher_bw[ch_params.ch_width];""",
            ),
            # 6.5c: __lim_process_sme_assoc_cnf_new parsedAssocReq bounds
            (
                """\tif (((session_entry) && (sta_ds)) &&
\t\t(session_entry->parsedAssocReq[sta_ds->assocId]) &&
\t\t!assoc_cnf.need_assoc_rsp_tx_cb) {""",
                """\tif (session_entry && sta_ds && session_entry->parsedAssocReq &&
\t    sta_ds->assocId < session_entry->dph.dphHashTable.size &&
\t    session_entry->parsedAssocReq[sta_ds->assocId] &&
\t    !assoc_cnf.need_assoc_rsp_tx_cb) {""",
            ),
            # 6.5d: __lim_process_sme_delts_req NULL check
            (
                """\tuint8_t smesessionId;

\tsmesessionId = pDeltsReq->sessionId;""",
                """\tuint8_t smesessionId;

\tif (!pDeltsReq) {
\t\tpe_err("pDeltsReq is NULL");
\t\treturn;
\t}

\tsmesessionId = pDeltsReq->sessionId;""",
            ),
            # 6.4e: lim_process_roam_invoke msg_buf leak on post failure
            (
                """\tstatus = wma_post_ctrl_msg(mac_ctx, &msg);
\tif (QDF_STATUS_SUCCESS != status)
\t\tpe_err("Not able to post SIR_HAL_ROAM_INVOKE to WMA");""",
                """\tstatus = wma_post_ctrl_msg(mac_ctx, &msg);
\tif (QDF_STATUS_SUCCESS != status) {
\t\tpe_err("Not able to post SIR_HAL_ROAM_INVOKE to WMA");
\t\tqdf_mem_free(msg_buf);
\t}""",
            ),
            # 6.5e: lim_sta_mlme_vdev_disconnect_bss NULL msg check
            (
                """\tif (!mac_ctx) {
\t\tpe_err("mac_ctx is NULL");
\t\tif (data)
\t\t\tqdf_mem_free(data);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tpe_debug("VDEV Manager disconnect bss callback type:(%d)", msg->type);""",
                """\tif (!mac_ctx || !msg) {
\t\tpe_err("mac_ctx or msg is NULL");
\t\tif (data)
\t\t\tqdf_mem_free(data);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tpe_debug("VDEV Manager disconnect bss callback type:(%d)", msg->type);""",
            ),
            # 6.5a: lim_start_bss_update_add_ie_buffer zero dst len on OOM
            (
                """\tif (srcDataLen > 0 && pSrcData_buff) {
\t\t*pDstDataLen = srcDataLen;

\t\t*pDstData_buff = qdf_mem_malloc(*pDstDataLen);
\t\tif (!*pDstData_buff)
\t\t\treturn;
\t\tqdf_mem_copy(*pDstData_buff, pSrcData_buff, *pDstDataLen);""",
                """\tif (srcDataLen > 0 && pSrcData_buff) {
\t\t*pDstData_buff = qdf_mem_malloc(srcDataLen);
\t\tif (!*pDstData_buff) {
\t\t\t*pDstDataLen = 0;
\t\t\treturn;
\t\t}
\t\t*pDstDataLen = srcDataLen;
\t\tqdf_mem_copy(*pDstData_buff, pSrcData_buff, *pDstDataLen);""",
            ),
            # 6.5b: lim_update_add_ie_buffer NULL/0-len guard
            (
                """\tif (srcDataLen > *pDstDataLen) {
\t\t*pDstDataLen = srcDataLen;
\t\t/* free old buffer */
\t\tqdf_mem_free(*pDstData_buff);
\t\t/* allocate a new */
\t\t*pDstData_buff = qdf_mem_malloc(*pDstDataLen);
\t\tif (!*pDstData_buff) {
\t\t\t*pDstDataLen = 0;
\t\t\treturn;
\t\t}
\t}

\t/* copy the content of buffer into dst buffer
\t */
\t*pDstDataLen = srcDataLen;
\tqdf_mem_copy(*pDstData_buff, pSrcData_buff, *pDstDataLen);""",
                """\tif (!srcDataLen) {
\t\t*pDstDataLen = 0;
\t\treturn;
\t}

\tif (srcDataLen > *pDstDataLen || !*pDstData_buff) {
\t\t/* free old buffer */
\t\tqdf_mem_free(*pDstData_buff);
\t\t/* allocate a new */
\t\t*pDstData_buff = qdf_mem_malloc(srcDataLen);
\t\tif (!*pDstData_buff) {
\t\t\t*pDstDataLen = 0;
\t\t\treturn;
\t\t}
\t}

\t/* copy the content of buffer into dst buffer
\t */
\t*pDstDataLen = srcDataLen;
\tqdf_mem_copy(*pDstData_buff, pSrcData_buff, *pDstDataLen);""",
            ),
            # 6.4f: lim_process_update_add_ies goto end instead of return
            (
                """\t\tdefault:
\t\t\tbreak;
\t\t}
\t\treturn;
\t}
\tswitch (update_add_ies->updateType) {""",
                """\t\tdefault:
\t\t\tbreak;
\t\t}
\t\tgoto end;
\t}
\tswitch (update_add_ies->updateType) {""",
            ),
        ],
    )

    # 7. lim_send_management_frames.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_send_management_frames.c",
        "COS17_R7_W3_LIM_SEND_MGMT_FIX",
        "lim_send_management_frames.c: fix 18B MSCS heap overflow, RRM num_report underflow, ADDBA/DELBA OOB & leak, auth/mgmt bounds, uint8 IE wrap, and parsedAssocReq bounds",
        [
            # 7.5a: lim_send_probe_req_mgmt_frame leak pr
            (
                """\tif (DOT11F_FAILED(status)) {
\t\tpe_err("Failed to pack a Probe Request (0x%08x)", status);
\t\tcds_packet_free((void *)packet);
\t\treturn QDF_STATUS_E_FAILURE;    /* allocated! */""",
                """\t/* COS17_R7_W3_LIM_SEND_MGMT_FIX */
\tif (DOT11F_FAILED(status)) {
\t\tpe_err("Failed to pack a Probe Request (0x%08x)", status);
\t\tcds_packet_free((void *)packet);
\t\tqdf_mem_free(pr);
\t\treturn QDF_STATUS_E_FAILURE;    /* allocated! */""",
            ),
            # 7.5f: lim_get_addn_ie_for_probe_resp elem_len >= P2P_OUI_SIZE
            (
                """\t\t\tif (!((WLAN_ELEMID_VENDOR == elem_id) &&
\t\t\t      (memcmp
\t\t\t\t       (&ptr[2], SIR_MAC_P2P_OUI,
\t\t\t\t       SIR_MAC_P2P_OUI_SIZE) == 0))) {""",
                """\t\t\tif (!((WLAN_ELEMID_VENDOR == elem_id) &&
\t\t\t      (elem_len >= SIR_MAC_P2P_OUI_SIZE) &&
\t\t\t      (memcmp
\t\t\t\t       (&ptr[2], SIR_MAC_P2P_OUI,
\t\t\t\t       SIR_MAC_P2P_OUI_SIZE) == 0))) {""",
            ),
            # 7.5c: lim_add_additional_ie p2p_ie + 2 bounds
            (
                """\t\tif (!p2p_ie || (p2p_ie < add_ie) ||
\t\t    (p2p_ie > (add_ie + add_ie_len))) {""",
                """\t\tif (!p2p_ie || (p2p_ie < add_ie) ||
\t\t    (p2p_ie + 2 > (add_ie + add_ie_len))) {""",
            ),
            # 7.1: lim_send_mscs_req_action_frame 18B heap overflow
            (
                """\tbytes = payload + sizeof(struct qdf_mac_addr);

\tqdf_status = cds_packet_alloc((uint16_t) bytes, (void **)&frame,""",
                """\tbytes = payload + sizeof(tSirMacMgmtHdr);

\tqdf_status = cds_packet_alloc((uint16_t) bytes, (void **)&frame,""",
            ),
            # 7.5e1: lim_assoc_rsp_tx_complete parsedAssocReq bounds
            (
                """\t/* Get a copy of the already parsed Assoc Request */
\tassoc_req =
\t\t(tpSirAssocReq)session_entry->parsedAssocReq[sta_ds->assocId];""",
                """\tif (!session_entry->parsedAssocReq ||
\t    sta_ds->assocId >= session_entry->dph.dphHashTable.size) {
\t\tpe_err("Invalid parsedAssocReq or assoc_id:%d", sta_ds->assocId);
\t\tgoto end;
\t}
\t/* Get a copy of the already parsed Assoc Request */
\tassoc_req =
\t\t(tpSirAssocReq)session_entry->parsedAssocReq[sta_ds->assocId];""",
            ),
            # 7.5e2: lim_send_assoc_rsp_mgmt_frame parsedAssocReq bounds
            (
                """\tif (LIM_IS_AP_ROLE(pe_session) && sta &&
\t    QDF_STATUS_SUCCESS == status_code) {
\t\tassoc_req = (tpSirAssocReq)
\t\t\tpe_session->parsedAssocReq[sta->assocId];""",
                """\tif (LIM_IS_AP_ROLE(pe_session) && sta &&
\t    pe_session->parsedAssocReq &&
\t    sta->assocId < pe_session->dph.dphHashTable.size &&
\t    QDF_STATUS_SUCCESS == status_code) {
\t\tassoc_req = (tpSirAssocReq)
\t\t\tpe_session->parsedAssocReq[sta->assocId];""",
            ),
            # 7.5b: lim_send_assoc_req_mgmt_frame assoc_cnf zero-init & uint16_t IE lens
            (
                """\ttLimMlmAssocCnf assoc_cnf;
\tuint32_t bytes = 0, payload, status;""",
                """\ttLimMlmAssocCnf assoc_cnf = {0};
\tuint32_t bytes = 0, payload, status;""",
            ),
            (
                """\tuint8_t mbo_ie_len = 0, adaptive_11r_ie_len = 0, rsnx_ie_len = 0;
\tuint8_t mscs_ext_ie_len = 0;""",
                """\tuint8_t adaptive_11r_ie_len = 0;
\tuint16_t mbo_ie_len = 0, rsnx_ie_len = 0;
\tuint16_t mscs_ext_ie_len = 0;""",
            ),
            # 7.3a: lim_addba_rsp_tx_complete_cnf OOB read, nbuf leak & NULL checks
            (
                """\tdata = qdf_nbuf_data(buf);

\tif (!data) {
\t\tpe_err("Addba response frame is NULL");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tmac_hdr = (tSirMacMgmtHdr *)data;
\tqdf_mem_zero((void *)&rsp, sizeof(tDot11faddba_rsp));
\tframe_len = sizeof(rsp);
\tstatus = dot11f_unpack_addba_rsp(mac_ctx, (uint8_t *)data +
\t\t\t\t\t sizeof(*mac_hdr), frame_len,
\t\t\t\t\t &rsp, false);

\tif (DOT11F_FAILED(status)) {
\t\tpe_err("Failed to unpack and parse (0x%08x, %d bytes)",
\t\t\tstatus, frame_len);
\t\tgoto error;
\t}

\tcdp_addba_resp_tx_completion(soc, mac_hdr->da, mgmt_params->vdev_id,
\t\t\t\t     rsp.addba_param_set.tid, tx_complete);""",
                """\tdata = qdf_nbuf_data(buf);

\tif (!data || !soc || !mgmt_params ||
\t    qdf_nbuf_len(buf) <= sizeof(*mac_hdr)) {
\t\tpe_err("Addba response frame or params invalid");
\t\tgoto error;
\t}

\tmac_hdr = (tSirMacMgmtHdr *)data;
\tqdf_mem_zero((void *)&rsp, sizeof(tDot11faddba_rsp));
\tframe_len = qdf_nbuf_len(buf) - sizeof(*mac_hdr);
\tstatus = dot11f_unpack_addba_rsp(mac_ctx, (uint8_t *)data +
\t\t\t\t\t sizeof(*mac_hdr), frame_len,
\t\t\t\t\t &rsp, false);

\tif (DOT11F_FAILED(status)) {
\t\tpe_err("Failed to unpack and parse (0x%08x, %d bytes)",
\t\t\tstatus, frame_len);
\t\tgoto error;
\t}

\tcdp_addba_resp_tx_completion(soc, mac_hdr->da, mgmt_params->vdev_id,
\t\t\t\t     rsp.addba_param_set.tid, tx_complete);""",
            ),
            # 7.2: lim_send_radio_measure_report_action_frame num_report underflow & NULL check
            (
                """\ttDot11fRadioMeasurementReport *frm =
\t\tqdf_mem_malloc(sizeof(tDot11fRadioMeasurementReport) +
\t\t(sizeof(tDot11fIEMeasurementReport) * (num_report - 1)));
\tif (!frm)
\t\treturn QDF_STATUS_E_NOMEM;""",
                """\ttDot11fRadioMeasurementReport *frm;

\tif (!num_report || !pRRMReport) {
\t\tpe_err("Invalid RRM report params: num_report %u", num_report);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tfrm = qdf_mem_malloc(sizeof(tDot11fRadioMeasurementReport) +
\t\t\t     (sizeof(tDot11fIEMeasurementReport) *
\t\t\t      (num_report - 1)));
\tif (!frm)
\t\treturn QDF_STATUS_E_NOMEM;""",
            ),
            # 7.5d: lim_send_addba_response_frame zero-init & NULL guards
            (
                """\tuint16_t buff_size, status_code, batimeout;
\tuint8_t dialog_token;
\tvoid *soc = cds_get_context(QDF_MODULE_ID_SOC);
\tuint8_t he_frag = 0;
\ttpDphHashNode sta_ds = NULL;
\tuint16_t aid;
\tbool he_cap = false;
\tstruct wlan_mlme_qos *qos_aggr;

\tvdev_id = session->vdev_id;""",
                """\tuint16_t buff_size = 0, status_code = 0, batimeout = 0;
\tuint8_t dialog_token = 0;
\tvoid *soc = cds_get_context(QDF_MODULE_ID_SOC);
\tuint8_t he_frag = 0;
\ttpDphHashNode sta_ds = NULL;
\tuint16_t aid;
\tbool he_cap = false;
\tstruct wlan_mlme_qos *qos_aggr;

\tif (!session || !soc) {
\t\tpe_err("Invalid session or soc");
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tvdev_id = session->vdev_id;""",
            ),
            # 7.3b: lim_delba_tx_complete_cnf OOB read
            (
                """\tdata = qdf_nbuf_data(buf);
\tif (!data) {
\t\tpe_err("Delba frame is NULL");
\t\tgoto error;
\t}

\tmac_hdr = (tSirMacMgmtHdr *)data;
\tqdf_mem_zero((void *)&frm, sizeof(struct sDot11fdelba_req));
\tframe_len = sizeof(frm);
\tstatus = dot11f_unpack_delba_req(mac_ctx, (uint8_t *)data +
\t\t\t\t\t sizeof(*mac_hdr), frame_len,
\t\t\t\t\t &frm, false);""",
                """\tdata = qdf_nbuf_data(buf);
\tif (!data || qdf_nbuf_len(buf) <= sizeof(*mac_hdr)) {
\t\tpe_err("Delba frame is NULL or too short");
\t\tgoto error;
\t}

\tmac_hdr = (tSirMacMgmtHdr *)data;
\tqdf_mem_zero((void *)&frm, sizeof(struct sDot11fdelba_req));
\tframe_len = qdf_nbuf_len(buf) - sizeof(*mac_hdr);
\tstatus = dot11f_unpack_delba_req(mac_ctx, (uint8_t *)data +
\t\t\t\t\t sizeof(*mac_hdr), frame_len,
\t\t\t\t\t &frm, false);""",
            ),
            # 7.4c: lim_tx_mgmt_frame NULL & underflow check
            (
                """\tstruct sir_mgmt_msg *mb_msg = (struct sir_mgmt_msg *)msg->bodyptr;
\tuint32_t msg_len;
\ttpSirMacFrameCtl fc = (tpSirMacFrameCtl)mb_msg->data;
\tuint8_t vdev_id;
\tuint16_t auth_algo;

\tmsg_len = mb_msg->msg_len - sizeof(*mb_msg);
\tvdev_id = mb_msg->vdev_id;

\tif (fc->subType == SIR_MAC_MGMT_AUTH) {
\t\tauth_algo = *(uint16_t *)(mb_msg->data +
\t\t\t\t\tsizeof(tSirMacMgmtHdr));""",
                """\tstruct sir_mgmt_msg *mb_msg = (struct sir_mgmt_msg *)msg->bodyptr;
\tuint32_t msg_len;
\ttpSirMacFrameCtl fc;
\tuint8_t vdev_id;
\tuint16_t auth_algo;

\tif (!mb_msg ||
\t    mb_msg->msg_len < sizeof(*mb_msg) + sizeof(tSirMacMgmtHdr)) {
\t\tpe_err("Invalid mgmt tx message");
\t\treturn;
\t}
\tfc = (tpSirMacFrameCtl)mb_msg->data;
\tmsg_len = mb_msg->msg_len - sizeof(*mb_msg);
\tvdev_id = mb_msg->vdev_id;

\tif (fc->subType == SIR_MAC_MGMT_AUTH &&
\t    msg_len >= sizeof(tSirMacMgmtHdr) + sizeof(uint16_t)) {
\t\tauth_algo = *(uint16_t *)(mb_msg->data +
\t\t\t\t\tsizeof(tSirMacMgmtHdr));""",
            ),
            # 7.4b: lim_send_frame buf_len check
            (
                """\ttpSirMacFrameCtl fc = (tpSirMacFrameCtl)buf;
\ttpSirMacMgmtHdr mac_hdr = (tpSirMacMgmtHdr)buf;

\tpe_debug("sending fc->type: %d fc->subType: %d",""",
                """\ttpSirMacFrameCtl fc = (tpSirMacFrameCtl)buf;
\ttpSirMacMgmtHdr mac_hdr = (tpSirMacMgmtHdr)buf;

\tif (!buf || buf_len < sizeof(tSirMacMgmtHdr)) {
\t\tpe_err("Invalid mgmt frame buf_len %u", buf_len);
\t\treturn;
\t}

\tpe_debug("sending fc->type: %d fc->subType: %d",""",
            ),
            # 7.4a: lim_tx_mgmt_frame auth_algo OOB read
            (
                """\tif (opmode != QDF_NAN_DISC_MODE && fc->subType == SIR_MAC_MGMT_AUTH) {
\t\ttpSirFTPreAuthReq pre_auth_req;
\t\tuint16_t auth_algo = *(uint16_t *)(frame +
\t\t\t\t\t\t   sizeof(tSirMacMgmtHdr));""",
                """\tif (opmode != QDF_NAN_DISC_MODE && fc->subType == SIR_MAC_MGMT_AUTH &&
\t    msg_len >= sizeof(tSirMacMgmtHdr) + sizeof(uint16_t)) {
\t\ttpSirFTPreAuthReq pre_auth_req;
\t\tuint16_t auth_algo = *(uint16_t *)(frame +
\t\t\t\t\t\t   sizeof(tSirMacMgmtHdr));""",
            ),
        ],
    )

    # 8. lim_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_api.c",
        "COS17_R7_W3_LIM_API_FIX",
        "lim_api.c: fix LFR3 roam beacon 12B OOB read/leaks, RMF disconnect NULL/OOB/underflow, and crypto/FILS/TWT/roam bounds",
        [
            # 8.3h: zero-init apNewCaps (both sites)
            (
                """\tuint8_t len;
\tstruct ap_new_caps apNewCaps;""",
                """\t/* COS17_R7_W3_LIM_API_FIX */
\tuint8_t len;
\tstruct ap_new_caps apNewCaps = {0};""",
            ),
            (
                """\tstruct ap_new_caps apNewCaps;
\tuint32_t nShortSlot;""",
                """\tstruct ap_new_caps apNewCaps = {0};
\tuint32_t nShortSlot;""",
            ),
            # 8.3d: lim_ps_offload_handle_missed_beacon_ind NULL check
            (
                """\tstruct missed_beacon_ind *missed_beacon_ind = msg->bodyptr;
\tstruct pe_session *pe_session =
\t\tpe_find_session_by_vdev_id(mac, missed_beacon_ind->bss_idx);""",
                """\tstruct missed_beacon_ind *missed_beacon_ind = msg->bodyptr;
\tstruct pe_session *pe_session;

\tif (!missed_beacon_ind) {
\t\tpe_err("missed_beacon_ind is NULL");
\t\treturn;
\t}
\tpe_session =
\t\tpe_find_session_by_vdev_id(mac, missed_beacon_ind->bss_idx);""",
            ),
            # 8.3a: pe_update_crypto_params reassoc_req_length bounds
            (
                """\thdr = (tpSirMacMgmtHdr)((uint8_t *)roam_synch +
\t\troam_synch->reassoc_req_offset);
\tif (hdr->fc.type == SIR_MAC_MGMT_FRAME &&
\t    hdr->fc.subType == SIR_MAC_MGMT_ASSOC_REQ) {""",
                """\tif (roam_synch->reassoc_req_length < sizeof(tSirMacMgmtHdr)) {
\t\tpe_err("invalid reassoc req len %d",
\t\t       roam_synch->reassoc_req_length);
\t\treturn;
\t}
\thdr = (tpSirMacMgmtHdr)((uint8_t *)roam_synch +
\t\troam_synch->reassoc_req_offset);
\tif (hdr->fc.type == SIR_MAC_MGMT_FRAME &&
\t    hdr->fc.subType == SIR_MAC_MGMT_ASSOC_REQ) {""",
            ),
            # 8.1a: lim_roam_gen_mbssid_beacon init rx_param & rem_status
            (
                """\tqdf_list_t *scan_list;
\tstruct mgmt_rx_event_params rx_param;
\tuint8_t list_count = 0, i;
\tQDF_STATUS status = QDF_STATUS_E_FAILURE;""",
                """\tqdf_list_t *scan_list;
\tstruct mgmt_rx_event_params rx_param = {0};
\tuint8_t list_count = 0, i;
\tQDF_STATUS status = QDF_STATUS_E_FAILURE, rem_status;""",
            ),
            # 8.1b: lim_roam_gen_mbssid_beacon 12B OOB read, leak & status clobber
            (
                """\tif (roam_ind->isBeacon) {
\t\toffset = SIR_MAC_HDR_LEN_3A + SIR_MAC_B_PR_SSID_OFFSET;
\t\tlength = nontx_bcn_prbrsp_len - SIR_MAC_HDR_LEN_3A;
\t\tif (sir_parse_beacon_ie(mac, parsed_frm,
\t\t\t\t\t&nontx_bcn_prbrsp[offset],
\t\t\t\t\tlength) != QDF_STATUS_SUCCESS ||
\t\t\t!parsed_frm->ssidPresent) {
\t\t\tpe_err("Parse error Beacon, length: %d",
\t\t\t       roam_ind->beaconProbeRespLength);
\t\t\tstatus =  QDF_STATUS_E_FAILURE;
\t\t\tgoto error;
\t\t}
\t} else {
\t\toffset = SIR_MAC_HDR_LEN_3A;
\t\tlength = nontx_bcn_prbrsp_len - SIR_MAC_HDR_LEN_3A;
\t\tif (sir_convert_probe_frame2_struct(mac,
\t\t\t\t\t    &nontx_bcn_prbrsp[offset],
\t\t\t\t\t    length,
\t\t\t\t\t    parsed_frm) != QDF_STATUS_SUCCESS ||
\t\t\t!parsed_frm->ssidPresent) {
\t\t\tpe_err("Parse error ProbeResponse, length: %d",
\t\t\t       roam_ind->beaconProbeRespLength);
\t\t\tstatus = QDF_STATUS_E_FAILURE;
\t\t\tgoto error;
\t\t}
\t}

\t*ie_len = nontx_bcn_prbrsp_len - ie_offset;
\tif (*ie_len) {
\t\t*ie = qdf_mem_malloc(*ie_len);
\t\tif (!*ie)
\t\t\treturn QDF_STATUS_E_NOMEM;
\t\tqdf_mem_copy(*ie, nontx_bcn_prbrsp + ie_offset, *ie_len);
\t\tpe_debug("beacon/probe Ie length: %d", *ie_len);
\t}
error:
\tfor (i = 0; i < list_count; i++) {
\t\tstatus = qdf_list_remove_front(scan_list, &next_node);
\t\tif (QDF_IS_STATUS_ERROR(status) || !next_node) {
\t\t\tpe_debug("list remove failure i:%d, lsize:%d",
\t\t\t\t i, list_count);
\t\t\tbreak;
\t\t}""",
                """\tif (nontx_bcn_prbrsp_len <= ie_offset) {
\t\tpe_err("Invalid nontx bcn/probe len: %u", nontx_bcn_prbrsp_len);
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto error;
\t}

\tif (roam_ind->isBeacon) {
\t\toffset = ie_offset;
\t\tlength = nontx_bcn_prbrsp_len - ie_offset;
\t\tif (sir_parse_beacon_ie(mac, parsed_frm,
\t\t\t\t\t&nontx_bcn_prbrsp[offset],
\t\t\t\t\tlength) != QDF_STATUS_SUCCESS ||
\t\t\t!parsed_frm->ssidPresent) {
\t\t\tpe_err("Parse error Beacon, length: %d",
\t\t\t       roam_ind->beaconProbeRespLength);
\t\t\tstatus =  QDF_STATUS_E_FAILURE;
\t\t\tgoto error;
\t\t}
\t} else {
\t\toffset = SIR_MAC_HDR_LEN_3A;
\t\tlength = nontx_bcn_prbrsp_len - SIR_MAC_HDR_LEN_3A;
\t\tif (sir_convert_probe_frame2_struct(mac,
\t\t\t\t\t    &nontx_bcn_prbrsp[offset],
\t\t\t\t\t    length,
\t\t\t\t\t    parsed_frm) != QDF_STATUS_SUCCESS ||
\t\t\t!parsed_frm->ssidPresent) {
\t\t\tpe_err("Parse error ProbeResponse, length: %d",
\t\t\t       roam_ind->beaconProbeRespLength);
\t\t\tstatus = QDF_STATUS_E_FAILURE;
\t\t\tgoto error;
\t\t}
\t}

\t*ie_len = nontx_bcn_prbrsp_len - ie_offset;
\tif (*ie_len) {
\t\t*ie = qdf_mem_malloc(*ie_len);
\t\tif (!*ie) {
\t\t\tstatus = QDF_STATUS_E_NOMEM;
\t\t\tgoto error;
\t\t}
\t\tqdf_mem_copy(*ie, nontx_bcn_prbrsp + ie_offset, *ie_len);
\t\tpe_debug("beacon/probe Ie length: %d", *ie_len);
\t}
\tstatus = QDF_STATUS_SUCCESS;
error:
\tfor (i = 0; i < list_count; i++) {
\t\trem_status = qdf_list_remove_front(scan_list, &next_node);
\t\tif (QDF_IS_STATUS_ERROR(rem_status) || !next_node) {
\t\t\tpe_debug("list remove failure i:%d, lsize:%d",
\t\t\t\t i, list_count);
\t\t\tbreak;
\t\t}""",
            ),
            # 8.1c: lim_roam_gen_beacon_descr 12B OOB read
            (
                """\t\tif (roam_ind->isBeacon) {
\t\t\tif (sir_parse_beacon_ie(mac, parsed_frm,
\t\t\t\t&bcn_prb_ptr[SIR_MAC_HDR_LEN_3A +
\t\t\t\tSIR_MAC_B_PR_SSID_OFFSET],
\t\t\t\troam_ind->beaconProbeRespLength -
\t\t\t\tSIR_MAC_HDR_LEN_3A) != QDF_STATUS_SUCCESS ||
\t\t\t\t!parsed_frm->ssidPresent) {""",
                """\t\tif (roam_ind->isBeacon) {
\t\t\tif (roam_ind->beaconProbeRespLength <= ie_offset ||
\t\t\t    sir_parse_beacon_ie(mac, parsed_frm,
\t\t\t\t&bcn_prb_ptr[ie_offset],
\t\t\t\troam_ind->beaconProbeRespLength -
\t\t\t\tie_offset) != QDF_STATUS_SUCCESS ||
\t\t\t\t!parsed_frm->ssidPresent) {""",
            ),
            # 8.1d: lim_roam_fill_bss_descr underflow check
            (
                """\tif (roam_synch_ind_ptr->beaconProbeRespLength <=
\t\t\tSIR_MAC_HDR_LEN_3A) {""",
                """\tif (roam_synch_ind_ptr->beaconProbeRespLength <=
\t\t\t(SIR_MAC_HDR_LEN_3A + SIR_MAC_B_PR_SSID_OFFSET)) {""",
            ),
            # 8.3e: lim_copy_and_free_hlp_data_from_session NULL fils_info
            (
                """\tif (session_ptr->fils_info->hlp_data &&
\t    session_ptr->fils_info->hlp_data_len) {""",
                """\tif (session_ptr->fils_info &&
\t    session_ptr->fils_info->hlp_data &&
\t    session_ptr->fils_info->hlp_data_len) {""",
            ),
            # 8.2a: lim_process_rmf_disconnect_frame unicast reason code len
            (
                """\t\tif (deauth_disassoc_frame_len <
\t\t    (sizeof(*mac_hdr) + hdr_len + mic_len)) {""",
                """\t\tif (deauth_disassoc_frame_len <
\t\t    (sizeof(*mac_hdr) + hdr_len + mic_len + sizeof(uint16_t))) {""",
            ),
            # 8.2b: lim_process_rmf_disconnect_frame mmie_len underflow
            (
                """\tmmie_len = (mgmtcipherset & (1 << WLAN_CRYPTO_CIPHER_AES_CMAC) ?
\t\t    cds_get_mmie_size() : cds_get_gmac_mmie_size());

\tefrm = orig_ptr + deauth_disassoc_frame_len;""",
                """\tmmie_len = (mgmtcipherset & (1 << WLAN_CRYPTO_CIPHER_AES_CMAC) ?
\t\t    cds_get_mmie_size() : cds_get_gmac_mmie_size());

\tif (deauth_disassoc_frame_len <
\t    (sizeof(*mac_hdr) + sizeof(uint16_t) + mmie_len)) {
\t\tpe_err("Frame len less than expected %d",
\t\t       deauth_disassoc_frame_len);
\t\t*extracted_length = 0;
\t\treturn NULL;
\t}

\tefrm = orig_ptr + deauth_disassoc_frame_len;""",
            ),
            # 8.2c: pe_disconnect_callback De Morgan fix & reason code bounds
            (
                """\tif (!(deauth_disassoc_frame ||
\t      deauth_disassoc_frame_len > SIR_MAC_MIN_IE_LEN))
\t\tgoto end;""",
                """\tif (!deauth_disassoc_frame ||
\t    deauth_disassoc_frame_len <
\t    (sizeof(struct wlan_frame_hdr) + sizeof(uint16_t)))
\t\tgoto end;""",
            ),
            # 8.3f: lim_fill_fils_ft NULL dst fils_info & clamp len
            (
                """      if (src_session->fils_info &&
          src_session->fils_info->fils_ft_len) {
              dst_session->fils_info->fils_ft_len =
                      src_session->fils_info->fils_ft_len;
              qdf_mem_copy(dst_session->fils_info->fils_ft,
                           src_session->fils_info->fils_ft,
                           src_session->fils_info->fils_ft_len);
      }""",
                """\tif (src_session->fils_info && dst_session->fils_info &&
\t    src_session->fils_info->fils_ft_len) {
\t\tuint8_t ft_len = QDF_MIN((size_t)src_session->fils_info->fils_ft_len,
\t\t\t\t\t sizeof(dst_session->fils_info->fils_ft));

\t\tdst_session->fils_info->fils_ft_len = ft_len;
\t\tqdf_mem_copy(dst_session->fils_info->fils_ft,
\t\t\t     src_session->fils_info->fils_ft, ft_len);
\t}""",
            ),
            # 8.3b: lim_fill_roamed_peer_twt_caps reassocRespLength underflow
            (
                """\treassoc_rsp = qdf_mem_malloc(sizeof(*reassoc_rsp));
\tif (!reassoc_rsp)
\t\treturn;

\tlen = roam_synch->reassocRespLength - sizeof(tSirMacMgmtHdr);""",
                """\tif (roam_synch->reassocRespLength <= sizeof(tSirMacMgmtHdr)) {
\t\tpe_err("Invalid reassoc resp len %u",
\t\t       roam_synch->reassocRespLength);
\t\treturn;
\t}

\treassoc_rsp = qdf_mem_malloc(sizeof(*reassoc_rsp));
\tif (!reassoc_rsp)
\t\treturn;

\tlen = roam_synch->reassocRespLength - sizeof(tSirMacMgmtHdr);""",
            ),
            # 8.3c: lim_check_ft_initial_im_association reassoc_req_length bounds
            (
                """\tassoc_req_ptr = (uint8_t *) roam_synch + roam_synch->reassoc_req_offset;
\thdr = (tpSirMacMgmtHdr) assoc_req_ptr;""",
                """\tif (roam_synch->reassoc_req_length < sizeof(tSirMacMgmtHdr))
\t\treturn;

\tassoc_req_ptr = (uint8_t *) roam_synch + roam_synch->reassoc_req_offset;
\thdr = (tpSirMacMgmtHdr) assoc_req_ptr;""",
            ),
            # 8.3g: pe_roam_synch_callback avoid logging NULL add_bss_params
            (
                """\tif (!curr_sta_ds) {
\t\tpe_err("LFR3:failed to add hash entry for "QDF_MAC_ADDR_FMT,
\t\t       QDF_MAC_ADDR_REF(add_bss_params->staContext.staMac));""",
                """\tif (!curr_sta_ds) {
\t\tpe_err("LFR3:failed to add hash entry for "QDF_MAC_ADDR_FMT,
\t\t       QDF_MAC_ADDR_REF(roam_sync_ind_ptr->bssid.bytes));""",
            ),
        ],
    )

    # 9. lim_assoc_utils.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_assoc_utils.c",
        "COS17_R7_W3_LIM_ASSOC_UTILS_FIX",
        "lim_assoc_utils.c: fix unprot mgmt uint16 overflow, HT/VHT STBC type-pun OOB, parsedAssocReq/timer bounds, NULL join_req, and pAddBssParams leak",
        [
            # 9.3d: lim_reject_association parsedAssocReq bounds
            (
                """\tif (session_entry->parsedAssocReq[sta_ds->assocId]) {
\t\tuint8_t *assoc_req_frame;""",
                """\t/* COS17_R7_W3_LIM_ASSOC_UTILS_FIX */
\tif (session_entry->parsedAssocReq &&
\t    sta_ds->assocId < session_entry->dph.dphHashTable.size &&
\t    session_entry->parsedAssocReq[sta_ds->assocId]) {
\t\tuint8_t *assoc_req_frame;""",
            ),
            # 9.2: lim_add_sta HT/VHT RX STBC wrong-struct cast
            (
                """\tif (add_sta_params->htCapable && session_entry->ht_config.ht_tx_stbc) {
\t\tstruct sDot11fIEHTCaps *ht_caps = (struct sDot11fIEHTCaps *)
\t\t\t&add_sta_params->ht_caps;
\t\tif (ht_caps->rxSTBC)
\t\t\tadd_sta_params->stbc_capable = 1;
\t\telse
\t\t\tadd_sta_params->stbc_capable = 0;
\t}

\tif (add_sta_params->vhtCapable && add_sta_params->stbc_capable) {
\t\tstruct sDot11fIEVHTCaps *vht_caps = (struct sDot11fIEVHTCaps *)
\t\t\t&add_sta_params->vht_caps;
\t\tif (vht_caps->rxSTBC)
\t\t\tadd_sta_params->stbc_capable = 1;
\t\telse
\t\t\tadd_sta_params->stbc_capable = 0;
\t}""",
                """\tif (add_sta_params->htCapable && session_entry->ht_config.ht_tx_stbc) {
\t\tif ((add_sta_params->ht_caps >> SIR_MAC_HT_CAP_RXSTBC_S) & 0x3)
\t\t\tadd_sta_params->stbc_capable = 1;
\t\telse
\t\t\tadd_sta_params->stbc_capable = 0;
\t}

\tif (add_sta_params->vhtCapable && add_sta_params->stbc_capable) {
\t\tif ((add_sta_params->vht_caps >> SIR_MAC_VHT_CAP_RXSTBC) & 0x7)
\t\t\tadd_sta_params->stbc_capable = 1;
\t\telse
\t\t\tadd_sta_params->stbc_capable = 0;
\t}""",
            ),
            # 9.3e: lim_del_sta ht_client_cnt underflow
            (
                """\t\tpe_session->ht_client_cnt--;
\t\tif (pe_session->ht_client_cnt == 0) {""",
                """\t\tif (pe_session->ht_client_cnt) {
\t\t\tpe_session->ht_client_cnt--;
\t\t\tif (pe_session->ht_client_cnt == 0) {""",
            ),
            (
                """\t\t\twma_cli_set_command(pe_session->smeSessionId,
\t\t\t\t(int)WMI_VDEV_PARAM_SMPS_INTOLERANT,
\t\t\t\t0, VDEV_CMD);
\t\t}""",
                """\t\t\t\twma_cli_set_command(pe_session->smeSessionId,
\t\t\t\t\t(int)WMI_VDEV_PARAM_SMPS_INTOLERANT,
\t\t\t\t\t0, VDEV_CMD);
\t\t\t}
\t\t}""",
            ),
            # 9.3b: lim_set_mbssid_info NULL vdev/lim_join_req
            (
                """\tstruct scan_mbssid_info *mbssid_info;

\tmbssid_info = &pe_session->lim_join_req->bssDescription.mbssid_info;""",
                """\tstruct scan_mbssid_info *mbssid_info;

\tif (!pe_session || !pe_session->vdev || !pe_session->lim_join_req)
\t\treturn;
\tmbssid_info = &pe_session->lim_join_req->bssDescription.mbssid_info;""",
            ),
            # 9.3c: lim_handle_cnf_wait_timeout staId bounds
            (
                """\ttpDphHashNode sta;
\tstruct pe_session *pe_session = NULL;

\tpe_session = pe_find_session_by_session_id(mac,
\t\t\tmac->lim.lim_timers.gpLimCnfWaitTimer[staId].sessionId);""",
                """\ttpDphHashNode sta;
\tstruct pe_session *pe_session = NULL;

\tif (!mac->lim.lim_timers.gpLimCnfWaitTimer ||
\t    staId > mac->lim.maxStation) {
\t\tpe_err("Invalid staId %u or cnf wait timer array", staId);
\t\treturn;
\t}

\tpe_session = pe_find_session_by_session_id(mac,
\t\t\tmac->lim.lim_timers.gpLimCnfWaitTimer[staId].sessionId);""",
            ),
            # 9.3a: lim_sta_send_add_bss leak pAddBssParams on !sta
            (
                """\tif (!sta) {
\t\tpe_err("Couldn't get assoc id for " "MAC ADDR: "
\t\t\tQDF_MAC_ADDR_FMT,
\t\t\tQDF_MAC_ADDR_REF(
\t\t\t\tpAddBssParams->staContext.staMac));
\t\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tif (!sta) {
\t\tpe_err("Couldn't get assoc id for " "MAC ADDR: "
\t\t\tQDF_MAC_ADDR_FMT,
\t\t\tQDF_MAC_ADDR_REF(
\t\t\t\tpAddBssParams->staContext.staMac));
\t\tqdf_mem_free(pAddBssParams);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            # 9.1: lim_send_sme_unprotected_mgmt_frame_ind uint16 overflow
            (
                """\ttSirSmeUnprotMgmtFrameInd *pSirSmeMgmtFrame = NULL;
\tuint16_t length;

\tlength = sizeof(tSirSmeUnprotMgmtFrameInd) + frameLen;

\tpSirSmeMgmtFrame = qdf_mem_malloc(length);""",
                """\ttSirSmeUnprotMgmtFrameInd *pSirSmeMgmtFrame = NULL;
\tuint32_t length;

\tif (!frame || frameLen > (UINT_MAX - sizeof(tSirSmeUnprotMgmtFrameInd)))
\t\treturn;

\tlength = sizeof(tSirSmeUnprotMgmtFrameInd) + frameLen;

\tpSirSmeMgmtFrame = qdf_mem_malloc(length);""",
            ),
        ],
    )

    # 10. lim_utils.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_utils.c",
        "COS17_R7_W3_LIM_UTILS_FIX",
        "lim_utils.c: fix sme mgmt uint16 overflow/OOB, chan_freq uint8 truncation, strip_ie/vendor_oui/ext_cap OOB, and lim_init_mlm error return",
        [
            # 10.3d: lim_init_mlm return failure on lim_create_timers error
            (
                """\tretVal = lim_create_timers(mac);
\tif (retVal != TX_SUCCESS) {
\t\tpe_err("lim_create_timers Failed");
\t\treturn QDF_STATUS_SUCCESS;
\t}""",
                """\t/* COS17_R7_W3_LIM_UTILS_FIX */
\tretVal = lim_create_timers(mac);
\tif (retVal != TX_SUCCESS) {
\t\tpe_err("lim_create_timers Failed");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            # 10.2: lim_get_channel_from_beacon uint8_t chan_freq truncation
            (
                """uint32_t lim_get_channel_from_beacon(struct mac_context *mac, tpSchBeaconStruct pBeacon)
{
\tuint8_t chan_freq = 0;""",
                """uint32_t lim_get_channel_from_beacon(struct mac_context *mac, tpSchBeaconStruct pBeacon)
{
\tuint32_t chan_freq = 0;""",
            ),
            # 10.3c: lim_send_ext_cap_ie num_bytes clamp
            (
                """\tif (merge && extra_extcap && extra_extcap->num_bytes > 0) {
\t\tif (extra_extcap->num_bytes > ext_cap_data.num_bytes)
\t\t\tnum_bytes = extra_extcap->num_bytes;
\t\tlim_merge_extcap_struct(&ext_cap_data, extra_extcap, true);
\t}""",
                """\tif (merge && extra_extcap && extra_extcap->num_bytes > 0) {
\t\tif (extra_extcap->num_bytes > ext_cap_data.num_bytes)
\t\t\tnum_bytes = QDF_MIN((size_t)extra_extcap->num_bytes,
\t\t\t\t\t    sizeof(ext_cap_data.bytes));
\t\tlim_merge_extcap_struct(&ext_cap_data, extra_extcap, true);
\t}""",
            ),
            # 10.3a: lim_strip_ie TWO_BYTE & oui_length bounds
            (
                """\twhile (left >= 2) {
\t\telem_id  = ptr[0];
\t\tleft -= 1;
\t\tif (size_of_len_field == TWO_BYTE) {
\t\t\telem_len = *((uint16_t *)&ptr[1]);
\t\t\tleft -= 2;
\t\t} else {
\t\t\telem_len = ptr[1];
\t\t\tleft -= 1;
\t\t}
\t\tif (elem_len > left) {
\t\t\tpe_err("Invalid IEs eid: %d elem_len: %d left: %d",
\t\t\t\telem_id, elem_len, left);
\t\t\tqdf_mem_free(tempbuf);
\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t}

\t\tif (eid != elem_id ||
\t\t\t\t(oui && qdf_mem_cmp(oui,
\t\t\t\t\t\t&ptr[size_of_len_field + 1],
\t\t\t\t\t\toui_length))) {""",
                """\twhile (left >= (size_of_len_field + 1)) {
\t\telem_id  = ptr[0];
\t\tleft -= 1;
\t\tif (size_of_len_field == TWO_BYTE) {
\t\t\telem_len = *((uint16_t *)&ptr[1]);
\t\t\tleft -= 2;
\t\t} else {
\t\t\telem_len = ptr[1];
\t\t\tleft -= 1;
\t\t}
\t\tif (elem_len > left) {
\t\t\tpe_err("Invalid IEs eid: %d elem_len: %d left: %d",
\t\t\t\telem_id, elem_len, left);
\t\t\tqdf_mem_free(tempbuf);
\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t}

\t\tif (eid != elem_id ||
\t\t    (oui && (elem_len < oui_length ||
\t\t\t     qdf_mem_cmp(oui, &ptr[size_of_len_field + 1],
\t\t\t\t\t oui_length)))) {""",
            ),
            # 10.3b: lim_check_if_vendor_oui_match OOB read
            (
                """\tif (!ie || 0 == ie_len) {
\t\tpe_err("IE Null or ie len zero %d", ie_len);
\t\treturn false;
\t}

\telem_id = *ie;

\tif (elem_id == WLAN_ELEMID_VENDOR &&
\t\t!qdf_mem_cmp(&ptr[2], oui, oui_len))""",
                """\tif (!ie || !oui || ie_len < (uint16_t)oui_len + 2) {
\t\tpe_err("IE/OUI Null or ie_len %d < %d", ie_len, oui_len + 2);
\t\treturn false;
\t}

\telem_id = *ie;

\tif (elem_id == WLAN_ELEMID_VENDOR &&
\t\t!qdf_mem_cmp(&ptr[2], oui, oui_len))""",
            ),
            # 10.1: lim_send_sme_mgmt_frame_ind uint16 overflow & frame+4 OOB
            (
                """\ttpSirSmeMgmtFrameInd sme_mgmt_frame = NULL;
\tuint16_t length;

\tlength = sizeof(tSirSmeMgmtFrameInd) + frame_len;

\tsme_mgmt_frame = qdf_mem_malloc(length);
\tif (!sme_mgmt_frame)
\t\treturn;

\tif (qdf_is_macaddr_broadcast(
\t\t(struct qdf_mac_addr *)(frame + 4)) &&
\t\t!session_id) {""",
                """\ttpSirSmeMgmtFrameInd sme_mgmt_frame = NULL;
\tuint32_t length;

\tif (!frame || frame_len > (UINT_MAX - sizeof(tSirSmeMgmtFrameInd)))
\t\treturn;

\tlength = sizeof(tSirSmeMgmtFrameInd) + frame_len;

\tsme_mgmt_frame = qdf_mem_malloc(length);
\tif (!sme_mgmt_frame)
\t\treturn;

\tif (frame_len >= (4 + QDF_MAC_ADDR_SIZE) &&
\t    qdf_is_macaddr_broadcast(
\t\t(struct qdf_mac_addr *)(frame + 4)) &&
\t\t!session_id) {""",
            ),
        ],
    )

    # 11. lim_process_assoc_req_frame.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_assoc_req_frame.c",
        "COS17_R7_W3_LIM_ASSOC_REQ_FIX",
        "lim_process_assoc_req_frame.c: fix parsedAssocReq UAF/double-free, PMF timer failure peer_idx/DPH leak, and lim_update_sta_ctx caller double-free",
        [
            (
                """\tif (session->parsedAssocReq) {
\t\ttmp_assoc_req = session->parsedAssocReq[sta_ds->assocId];""",
                """\t/* COS17_R7_W3_LIM_ASSOC_REQ_FIX */
\tif (session->parsedAssocReq &&
\t    sta_ds->assocId < session->dph.dphHashTable.size) {
\t\ttmp_assoc_req = session->parsedAssocReq[sta_ds->assocId];""",
            ),
            (
                """\t\t/* Release AID */
\t\tlim_release_peer_idx(mac_ctx, peer_idx, session);

\t\tlim_reject_association(mac_ctx, hdr->sa,
\t\t\tsub_type, true, auth_type, peer_idx, false,
\t\t\tSTATUS_UNSPECIFIED_FAILURE,
\t\t\tsession);
\t\tpe_err("Delete dph hash entry");
\t\tif (dph_delete_hash_entry(mac_ctx, hdr->sa, sta_ds->assocId,
\t\t\t &session->dph.dphHashTable) != QDF_STATUS_SUCCESS)
\t\t\tpe_err("error deleting hash entry");
\t\treturn false;""",
                """\t\tif (session->parsedAssocReq &&
\t\t    sta_ds->assocId < session->dph.dphHashTable.size &&
\t\t    session->parsedAssocReq[sta_ds->assocId] == assoc_req)
\t\t\tsession->parsedAssocReq[sta_ds->assocId] = NULL;
\t\t*assoc_req_copied = false;

\t\t/* Release AID */
\t\tlim_release_peer_idx(mac_ctx, peer_idx, session);

\t\tlim_reject_association(mac_ctx, hdr->sa,
\t\t\tsub_type, true, auth_type, peer_idx, false,
\t\t\tSTATUS_UNSPECIFIED_FAILURE,
\t\t\tsession);
\t\tpe_err("Delete dph hash entry");
\t\tif (dph_delete_hash_entry(mac_ctx, hdr->sa, sta_ds->assocId,
\t\t\t &session->dph.dphHashTable) != QDF_STATUS_SUCCESS)
\t\t\tpe_err("error deleting hash entry");
\t\treturn false;""",
            ),
            (
                """\t\t\tpe_err("could not create PMF SA Query timer");
\t\t\tlim_reject_association(mac_ctx, hdr->sa, sub_type,
\t\t\t\t\t       true, auth_type, peer_idx, false,
\t\t\t\t\t       STATUS_UNSPECIFIED_FAILURE,
\t\t\t\t\t       session);
\t\t\treturn false;""",
                """\t\t\tpe_err("could not create PMF SA Query timer");
\t\t\tif (session->parsedAssocReq &&
\t\t\t    sta_ds->assocId < session->dph.dphHashTable.size &&
\t\t\t    session->parsedAssocReq[sta_ds->assocId] == assoc_req)
\t\t\t\tsession->parsedAssocReq[sta_ds->assocId] = NULL;
\t\t\t*assoc_req_copied = false;
\t\t\tlim_release_peer_idx(mac_ctx, peer_idx, session);
\t\t\tlim_reject_association(mac_ctx, hdr->sa, sub_type,
\t\t\t\t\t       true, auth_type, peer_idx, false,
\t\t\t\t\t       STATUS_UNSPECIFIED_FAILURE,
\t\t\t\t\t       session);
\t\t\tdph_delete_hash_entry(mac_ctx, hdr->sa, sta_ds->assocId,
\t\t\t\t\t      &session->dph.dphHashTable);
\t\t\treturn false;""",
            ),
            (
                """\t/* If it is duplicate entry wait till the peer is deleted */
\tif (!dup_entry) {
\t\tif (!lim_update_sta_ctx(mac_ctx, session, assoc_req,
\t\t\t\t\tsub_type, sta_ds, update_ctx))
\t\t\treturn false;
\t}""",
                """\t/* If it is duplicate entry wait till the peer is deleted */
\tif (!dup_entry) {
\t\tif (!lim_update_sta_ctx(mac_ctx, session, assoc_req,
\t\t\t\t\tsub_type, sta_ds, update_ctx))
\t\t\t/*
\t\t\t * lim_reject_association(..., delete_sta = true)
\t\t\t * already freed assoc_req and cleared parsedAssocReq;
\t\t\t * return true so callers do not double-free it.
\t\t\t */
\t\t\treturn true;
\t}""",
            ),
        ],
    )

    # 12. lim_process_assoc_rsp_frame.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_assoc_rsp_frame.c",
        "COS17_R7_W3_LIM_ASSOC_RSP_FIX",
        "lim_process_assoc_rsp_frame.c: fix limAssocResponseData UAF/double-free, LFR3 reassoc_frame_len underflow, and wrong RSSI cast",
        [
            (
                """\tif (lim_is_roam_synch_in_progress(mac_ctx->psoc, session_entry)) {
\t\thdr = (tpSirMacMgmtHdr)rx_pkt_info;
\t\tframe_len = reassoc_frame_len - SIR_MAC_HDR_LEN_3A;
\t\trssi = 0;
\t} else {""",
                """\t/* COS17_R7_W3_LIM_ASSOC_RSP_FIX */
\tif (lim_is_roam_synch_in_progress(mac_ctx->psoc, session_entry)) {
\t\tif (reassoc_frame_len < SIR_MAC_HDR_LEN_3A) {
\t\t\tpe_err("LFR3: Invalid reassoc rsp len %u",
\t\t\t       reassoc_frame_len);
\t\t\treturn;
\t\t}
\t\thdr = (tpSirMacMgmtHdr)rx_pkt_info;
\t\tframe_len = reassoc_frame_len - SIR_MAC_HDR_LEN_3A;
\t\trssi = 0;
\t} else {""",
            ),
            (
                """\t\tif (!assoc_rsp->rssi_assoc_rej.retry_delay)
\t\t\tap_info.expected_rssi = assoc_rsp->rssi_assoc_rej.delta_rssi +
\t\t\t\tWMA_GET_RX_RSSI_NORMALIZED(rx_pkt_info) +
\t\t\t\twlan_blm_get_rssi_blacklist_threshold(mac_ctx->pdev);
\t\telse
\t\t\tap_info.expected_rssi = assoc_rsp->rssi_assoc_rej.delta_rssi +
\t\t\t\tWMA_GET_RX_RSSI_NORMALIZED(rx_pkt_info);""",
                """\t\tif (!assoc_rsp->rssi_assoc_rej.retry_delay)
\t\t\tap_info.expected_rssi = assoc_rsp->rssi_assoc_rej.delta_rssi +
\t\t\t\trssi +
\t\t\t\twlan_blm_get_rssi_blacklist_threshold(mac_ctx->pdev);
\t\telse
\t\t\tap_info.expected_rssi = assoc_rsp->rssi_assoc_rej.delta_rssi +
\t\t\t\trssi;""",
            ),
            (
                """\t\tsession_entry->limAssocResponseData = (void *)assoc_rsp;""",
                """\t\tif (session_entry->limAssocResponseData)
\t\t\tqdf_mem_free(session_entry->limAssocResponseData);
\t\tsession_entry->limAssocResponseData = (void *)assoc_rsp;""",
            ),
            (
                """\tqdf_mem_free(beacon);
\tqdf_mem_free(assoc_rsp->sha384_ft_subelem.gtk);
\tqdf_mem_free(assoc_rsp->sha384_ft_subelem.igtk);
\tqdf_mem_free(assoc_rsp);
\treturn;""",
                """\tqdf_mem_free(beacon);
\tif (session_entry->limAssocResponseData == (void *)assoc_rsp)
\t\tsession_entry->limAssocResponseData = NULL;
\tqdf_mem_free(assoc_rsp->sha384_ft_subelem.gtk);
\tqdf_mem_free(assoc_rsp->sha384_ft_subelem.igtk);
\tqdf_mem_free(assoc_rsp);
\treturn;""",
            ),
        ],
    )

    # 13. lim_admit_control.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_admit_control.c",
        "COS17_R7_W3_LIM_ADMIT_CTRL_FIX",
        "lim_admit_control.c: fix OTA divide-by-zero in lim_calculate_svc_int and TSPEC update pointer bug in lim_tspec_add",
        [
            (
                """\t*pSvcInt =
\t\tLIM_CONVERT_SIZE_BITS(msduSz) / LIM_CONVERT_RATE_MBPS(dataRate);
\treturn QDF_STATUS_E_FAILURE;""",
                """\t/* COS17_R7_W3_LIM_ADMIT_CTRL_FIX */
\tif (!LIM_CONVERT_RATE_MBPS(dataRate)) {
\t\tpe_err("DataRate too small: %u", dataRate);
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\t*pSvcInt =
\t\tLIM_CONVERT_SIZE_BITS(msduSz) / LIM_CONVERT_RATE_MBPS(dataRate);
\treturn QDF_STATUS_E_FAILURE;""",
            ),
            (
                """\t\tif (QDF_STATUS_SUCCESS ==
\t\t    lim_find_tspec(mac, assocId, &pTspec->tsinfo, pTspecList,
\t\t\t\t   ppInfo)) {
\t\t\t/* update this entry. */
\t\t\tpe_debug("updating TSPEC table entry: %d",
\t\t\t\t(*ppInfo)->idx);
\t\t} else {""",
                """\t\tif (QDF_STATUS_SUCCESS ==
\t\t    lim_find_tspec(mac, assocId, &pTspec->tsinfo, pTspecList,
\t\t\t\t   ppInfo)) {
\t\t\t/* update this entry. */
\t\t\tpTspecList = *ppInfo;
\t\t\tpe_debug("updating TSPEC table entry: %d",
\t\t\t\t(*ppInfo)->idx);
\t\t} else {""",
            ),
        ],
    )

    # 14. lim_process_auth_frame.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_auth_frame.c",
        "COS17_R7_W3_LIM_AUTH_FRAME_FIX",
        "lim_process_auth_frame.c: fix auth_node UAF, NULL gpLimMlmAuthReq derefs, and unchecked AP WEP key errors",
        [
            (
                """\t\t\tlim_send_deauth_mgmt_frame(mac_ctx,
\t\t\t\tREASON_UNSPEC_FAILURE,
\t\t\t\t(uint8_t *)auth_node->peerMacAddr,
\t\t\t\tpe_session, false);""",
                """\t\t\t/* COS17_R7_W3_LIM_AUTH_FRAME_FIX */
\t\t\tlim_send_deauth_mgmt_frame(mac_ctx,
\t\t\t\tREASON_UNSPEC_FAILURE,
\t\t\t\t(uint8_t *)sta_ds_ptr->staAddr,
\t\t\t\tpe_session, false);""",
            ),
            (
                """\tif (qdf_mem_cmp((uint8_t *) mac_hdr->sa,
\t\t\t(uint8_t *) &mac_ctx->lim.gpLimMlmAuthReq->peerMacAddr,
\t\t\tsizeof(tSirMacAddr))) {
\t\t/*
\t\t * Received Authentication frame from an entity
\t\t * other than one request was initiated.
\t\t * Wait until Authentication Failure Timeout.
\t\t */""",
                """\tif (!mac_ctx->lim.gpLimMlmAuthReq ||
\t    qdf_mem_cmp((uint8_t *) mac_hdr->sa,
\t\t\t(uint8_t *) &mac_ctx->lim.gpLimMlmAuthReq->peerMacAddr,
\t\t\tsizeof(tSirMacAddr))) {
\t\t/*
\t\t * Received Authentication frame from an entity
\t\t * other than one request was initiated.
\t\t * Wait until Authentication Failure Timeout.
\t\t */""",
            ),
            (
                """\t\tif (LIM_IS_AP_ROLE(pe_session)) {
\t\t\tqdf_status = lim_get_wep_key_sap(pe_session,
\t\t\t\t\t\t\t wep_params,
\t\t\t\t\t\t\t key_id,
\t\t\t\t\t\t\t defaultkey,
\t\t\t\t\t\t\t &val);
\t\t} else {
\t\t\tqdf_status = mlme_get_wep_key(pe_session->vdev,
\t\t\t\t\t\t      wep_params,
\t\t\t\t\t\t      (MLME_WEP_DEFAULT_KEY_1 +
\t\t\t\t\t\t       key_id), defaultkey,""",
                """\t\tif (LIM_IS_AP_ROLE(pe_session)) {
\t\t\tqdf_status = lim_get_wep_key_sap(pe_session,
\t\t\t\t\t\t\t wep_params,
\t\t\t\t\t\t\t key_id,
\t\t\t\t\t\t\t defaultkey,
\t\t\t\t\t\t\t &val);
\t\t\tif (QDF_IS_STATUS_ERROR(qdf_status)) {
\t\t\t\tpe_warn("could not retrieve AP Default key");
\t\t\t\treturn;
\t\t\t}
\t\t} else {
\t\t\tqdf_status = mlme_get_wep_key(pe_session->vdev,
\t\t\t\t\t\t      wep_params,
\t\t\t\t\t\t      (MLME_WEP_DEFAULT_KEY_1 +
\t\t\t\t\t\t       key_id), defaultkey,""",
            ),
            (
                """\tif (qdf_mem_cmp((uint8_t *) mac_hdr->sa,
\t\t\t(uint8_t *) &mac_ctx->lim.gpLimMlmAuthReq->peerMacAddr,
\t\t\tsizeof(tSirMacAddr))) {
\t\t/*
\t\t * Received Authentication frame from an entity
\t\t * other than one to which request was initiated.
\t\t * Wait until Authentication Failure Timeout.
\t\t */""",
                """\tif (!mac_ctx->lim.gpLimMlmAuthReq ||
\t    qdf_mem_cmp((uint8_t *) mac_hdr->sa,
\t\t\t(uint8_t *) &mac_ctx->lim.gpLimMlmAuthReq->peerMacAddr,
\t\t\tsizeof(tSirMacAddr))) {
\t\t/*
\t\t * Received Authentication frame from an entity
\t\t * other than one to which request was initiated.
\t\t * Wait until Authentication Failure Timeout.
\t\t */""",
            ),
            (
                """\t\tif (LIM_IS_AP_ROLE(pe_session)) {
\t\t\tqdf_status = lim_get_wep_key_sap(pe_session,
\t\t\t\t\t\t\t wep_params,
\t\t\t\t\t\t\t key_id,
\t\t\t\t\t\t\t defaultkey,
\t\t\t\t\t\t\t &val);
\t\t} else {
\t\t\tqdf_status = mlme_get_wep_key(pe_session->vdev,
\t\t\t\t\t\t      wep_params,
\t\t\t\t\t\t      (MLME_WEP_DEFAULT_KEY_1 +
\t\t\t\t\t\t      key_id), defaultkey,
\t\t\t\t\t\t      &val);
\t\t\tif (QDF_IS_STATUS_ERROR(qdf_status)) {
\t\t\t\tpe_warn("could not retrieve Default key");""",
                """\t\tif (LIM_IS_AP_ROLE(pe_session)) {
\t\t\tqdf_status = lim_get_wep_key_sap(pe_session,
\t\t\t\t\t\t\t wep_params,
\t\t\t\t\t\t\t key_id,
\t\t\t\t\t\t\t defaultkey,
\t\t\t\t\t\t\t &val);
\t\t\tif (QDF_IS_STATUS_ERROR(qdf_status)) {
\t\t\t\tpe_warn("could not retrieve AP Default key");
\t\t\t\tgoto free;
\t\t\t}
\t\t} else {
\t\t\tqdf_status = mlme_get_wep_key(pe_session->vdev,
\t\t\t\t\t\t      wep_params,
\t\t\t\t\t\t      (MLME_WEP_DEFAULT_KEY_1 +
\t\t\t\t\t\t      key_id), defaultkey,
\t\t\t\t\t\t      &val);
\t\t\tif (QDF_IS_STATUS_ERROR(qdf_status)) {
\t\t\t\tpe_warn("could not retrieve Default key");""",
            ),
        ],
    )

    # 15. lim_process_beacon_frame.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_beacon_frame.c",
        "COS17_R7_W3_LIM_BCN_FRAME_FIX",
        "lim_process_beacon_frame.c: reset session->bcnLen to 0 on beacon OOM",
        [
            (
                """\t\tsession->bcnLen = WMA_GET_RX_PAYLOAD_LEN(rx_pkt_info);
\t\tsession->beacon = qdf_mem_malloc(session->bcnLen);
\t\tif (session->beacon)
\t\t\t/*
\t\t\t * Store the Beacon/ProbeRsp. This is sent to
\t\t\t * csr/hdd in join cnf response.
\t\t\t */
\t\t\tqdf_mem_copy(session->beacon,
\t\t\t\tWMA_GET_RX_MPDU_DATA(rx_pkt_info),
\t\t\t\tsession->bcnLen);""",
                """\t\t/* COS17_R7_W3_LIM_BCN_FRAME_FIX */
\t\tsession->bcnLen = WMA_GET_RX_PAYLOAD_LEN(rx_pkt_info);
\t\tsession->beacon = qdf_mem_malloc(session->bcnLen);
\t\tif (session->beacon) {
\t\t\t/*
\t\t\t * Store the Beacon/ProbeRsp. This is sent to
\t\t\t * csr/hdd in join cnf response.
\t\t\t */
\t\t\tqdf_mem_copy(session->beacon,
\t\t\t\tWMA_GET_RX_MPDU_DATA(rx_pkt_info),
\t\t\t\tsession->bcnLen);
\t\t} else {
\t\t\tsession->bcnLen = 0;
\t\t}""",
            ),
        ],
    )

    # 16. lim_process_probe_rsp_frame.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_probe_rsp_frame.c",
        "COS17_R7_W3_LIM_PROBE_RSP_FIX",
        "lim_process_probe_rsp_frame.c: reset session_entry->bcnLen to 0 on beacon OOM",
        [
            (
                """\t\tif (!session_entry->beacon) {
\t\t\tpe_err("No Memory to store beacon");
\t\t} else {""",
                """\t\t/* COS17_R7_W3_LIM_PROBE_RSP_FIX */
\t\tif (!session_entry->beacon) {
\t\t\tpe_err("No Memory to store beacon");
\t\t\tsession_entry->bcnLen = 0;
\t\t} else {""",
            ),
        ],
    )

    # 17. lim_process_probe_req_frame.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_probe_req_frame.c",
        "COS17_R7_W3_LIM_PROBE_REQ_FIX",
        "lim_process_probe_req_frame.c: clear dangling pAPWPSPBCSession in lim_wpspbc_close",
        [
            (
                """void lim_wpspbc_close(struct mac_context *mac, struct pe_session *pe_session)
{

\tlim_remove_timeout_pbc_sessions(mac, pe_session->pAPWPSPBCSession);

}""",
                """/* COS17_R7_W3_LIM_PROBE_REQ_FIX */
void lim_wpspbc_close(struct mac_context *mac, struct pe_session *pe_session)
{

\tlim_remove_timeout_pbc_sessions(mac, pe_session->pAPWPSPBCSession);
\tpe_session->pAPWPSPBCSession = NULL;
}""",
            ),
        ],
    )

    # 18. lim_process_message_queue.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_message_queue.c",
        "COS17_R7_W3_LIM_MSG_QUEUE_FIX",
        "lim_process_message_queue.c: clamp vdev_mac_map copies, guard mpdu_len underflow, NULL bodyptr checks, and init assoc_req_copied",
        [
            (
                """\t\tbool assoc_req_copied;""",
                """\t\t/* COS17_R7_W3_LIM_MSG_QUEUE_FIX */
\t\tbool assoc_req_copied = false;""",
            ),
            (
                """\t\tparam->num_vdev_mac_entries = resp->num_vdev_mac_entries;

\t\tfor (i = 0; i < resp->num_vdev_mac_entries; i++) {
\t\t\tparam->vdev_mac_map[i].vdev_id =
\t\t\t\tresp->vdev_mac_map[i].vdev_id;
\t\t\tparam->vdev_mac_map[i].mac_id =
\t\t\t\tresp->vdev_mac_map[i].mac_id;
\t\t}""",
                """\t\tparam->num_vdev_mac_entries =
\t\t\tQDF_MIN((uint32_t)resp->num_vdev_mac_entries,
\t\t\t\t(uint32_t)QDF_ARRAY_SIZE(param->vdev_mac_map));

\t\tfor (i = 0; i < param->num_vdev_mac_entries; i++) {
\t\t\tparam->vdev_mac_map[i].vdev_id =
\t\t\t\tresp->vdev_mac_map[i].vdev_id;
\t\t\tparam->vdev_mac_map[i].mac_id =
\t\t\t\tresp->vdev_mac_map[i].mac_id;
\t\t}""",
            ),
            (
                """\tparam->num_vdev_mac_entries = ind->num_vdev_mac_entries;

\tfor (i = 0; i < ind->num_vdev_mac_entries; i++) {
\t\tparam->vdev_mac_map[i].vdev_id =
\t\t\tind->vdev_mac_map[i].vdev_id;
\t\tparam->vdev_mac_map[i].mac_id =
\t\t\tind->vdev_mac_map[i].mac_id;
\t}""",
                """\tparam->num_vdev_mac_entries =
\t\tQDF_MIN((uint32_t)ind->num_vdev_mac_entries,
\t\t\t(uint32_t)QDF_ARRAY_SIZE(param->vdev_mac_map));

\tfor (i = 0; i < param->num_vdev_mac_entries; i++) {
\t\tparam->vdev_mac_map[i].vdev_id =
\t\t\tind->vdev_mac_map[i].vdev_id;
\t\tparam->vdev_mac_map[i].mac_id =
\t\t\tind->vdev_mac_map[i].mac_id;
\t}""",
            ),
            (
                """\trx_pkt->pkt_meta.mpdu_hdr_len = sizeof(struct ieee80211_frame);
\trx_pkt->pkt_meta.mpdu_len = scan_entry->raw_frame.len;
\trx_pkt->pkt_meta.mpdu_data_len = rx_pkt->pkt_meta.mpdu_len -
\t\t\t\t\trx_pkt->pkt_meta.mpdu_hdr_len;""",
                """\trx_pkt->pkt_meta.mpdu_hdr_len = sizeof(struct ieee80211_frame);
\trx_pkt->pkt_meta.mpdu_len = scan_entry->raw_frame.len;
\tif (rx_pkt->pkt_meta.mpdu_len >= rx_pkt->pkt_meta.mpdu_hdr_len)
\t\trx_pkt->pkt_meta.mpdu_data_len = rx_pkt->pkt_meta.mpdu_len -
\t\t\t\t\t\trx_pkt->pkt_meta.mpdu_hdr_len;
\telse
\t\trx_pkt->pkt_meta.mpdu_data_len = 0;""",
            ),
            (
                """\tht40_scanind = (struct sme_obss_ht40_scanind_msg *)msg->bodyptr;
\tsession = pe_find_session_by_bssid(mac_ctx,
\t\t\tht40_scanind->mac_addr.bytes, &session_id);""",
                """\tht40_scanind = (struct sme_obss_ht40_scanind_msg *)msg->bodyptr;
\tif (!ht40_scanind) {
\t\tpe_err("ht40_scanind is NULL");
\t\treturn;
\t}
\tsession = pe_find_session_by_bssid(mac_ctx,
\t\t\tht40_scanind->mac_addr.bytes, &session_id);""",
            ),
            (
                """\tcase WMA_UPDATE_Q2Q_IE_IND:
\t\tqdf_mem_zero(&beacon_params, sizeof(tUpdateBeaconParams));
\t\tbeacon_params.paramChangeBitmap = 0;
\t\tfor (i = 0; i < mac_ctx->lim.maxBssId; i++) {
\t\t\tvdev_id = ((uint8_t *)msg->bodyptr)[i];""",
                """\tcase WMA_UPDATE_Q2Q_IE_IND:
\t\tif (!msg->bodyptr) {
\t\t\tpe_err("WMA_UPDATE_Q2Q_IE_IND bodyptr is NULL");
\t\t\tbreak;
\t\t}
\t\tqdf_mem_zero(&beacon_params, sizeof(tUpdateBeaconParams));
\t\tbeacon_params.paramChangeBitmap = 0;
\t\tfor (i = 0; i < mac_ctx->lim.maxBssId; i++) {
\t\t\tvdev_id = ((uint8_t *)msg->bodyptr)[i];""",
            ),
        ],
    )

    # 19. lim_process_mlm_req_messages.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_mlm_req_messages.c",
        "COS17_R7_W3_LIM_MLM_REQ_FIX",
        "lim_process_mlm_req_messages.c: fix join/auth req memory leaks and NULL join_req deref in periodic probe timer",
        [
            (
                """\t\tsession->pLimMlmJoinReq = mlm_join_req;
\t\tlim_process_mlm_post_join_suspend_link(mac_ctx, session);""",
                """\t\t/* COS17_R7_W3_LIM_MLM_REQ_FIX */
\t\tif (session->pLimMlmJoinReq &&
\t\t    session->pLimMlmJoinReq != mlm_join_req)
\t\t\tqdf_mem_free(session->pLimMlmJoinReq);
\t\tsession->pLimMlmJoinReq = mlm_join_req;
\t\tlim_process_mlm_post_join_suspend_link(mac_ctx, session);""",
            ),
            (
                """\tmac_ctx->lim.gpLimMlmAuthReq = (tLimMlmAuthReq *) msg;
\tsession_id = mac_ctx->lim.gpLimMlmAuthReq->sessionId;""",
                """\tif (mac_ctx->lim.gpLimMlmAuthReq &&
\t    mac_ctx->lim.gpLimMlmAuthReq != (tLimMlmAuthReq *)msg)
\t\tqdf_mem_free(mac_ctx->lim.gpLimMlmAuthReq);
\tmac_ctx->lim.gpLimMlmAuthReq = (tLimMlmAuthReq *) msg;
\tsession_id = mac_ctx->lim.gpLimMlmAuthReq->sessionId;""",
            ),
            (
                """\tauth_frame_body = qdf_mem_malloc(sizeof(*auth_frame_body));
\tif (!auth_frame_body)
\t\treturn;""",
                """\tauth_frame_body = qdf_mem_malloc(sizeof(*auth_frame_body));
\tif (!auth_frame_body) {
\t\tqdf_mem_free(mac_ctx->lim.gpLimMlmAuthReq);
\t\tmac_ctx->lim.gpLimMlmAuthReq = NULL;
\t\treturn;
\t}""",
            ),
            (
                """\tif ((true ==
\t    tx_timer_running(&mac_ctx->lim.lim_timers.gLimJoinFailureTimer))
\t\t&& (session->limMlmState == eLIM_MLM_WT_JOIN_BEACON_STATE)) {
\t\tqdf_mem_copy(ssid.ssId, session->ssId.ssId,
\t\t\t     session->ssId.length);
\t\tssid.length = session->ssId.length;
\t\tlim_send_probe_req_mgmt_frame(mac_ctx, &ssid,
\t\t\tsession->pLimMlmJoinReq->bssDescription.bssId,""",
                """\tif ((true ==
\t    tx_timer_running(&mac_ctx->lim.lim_timers.gLimJoinFailureTimer))
\t\t&& (session->limMlmState == eLIM_MLM_WT_JOIN_BEACON_STATE)
\t\t&& session->pLimMlmJoinReq && session->lim_join_req) {
\t\tqdf_mem_copy(ssid.ssId, session->ssId.ssId,
\t\t\t     session->ssId.length);
\t\tssid.length = session->ssId.length;
\t\tlim_send_probe_req_mgmt_frame(mac_ctx, &ssid,
\t\t\tsession->pLimMlmJoinReq->bssDescription.bssId,""",
            ),
        ],
    )

    # 20. lim_process_mlm_rsp_messages.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_mlm_rsp_messages.c",
        "COS17_R7_W3_LIM_MLM_RSP_FIX",
        "lim_process_mlm_rsp_messages.c: fix assocReqPtr OOM NULL deref, set_sta_key full zeroize, tx_ops NULL checks, and uninit mlm_assoc_cnf",
        [
            (
                """\tif (assoc_req_alloc && assoc_ind->assocReqLength) {
\t\tsme_assoc_ind->assocReqPtr = qdf_mem_malloc(
\t\t\t\t\t     assoc_ind->assocReqLength);
\t\tqdf_mem_copy(sme_assoc_ind->assocReqPtr, assoc_ind->assocReqPtr,
\t\t\t     assoc_ind->assocReqLength);
\t} else {""",
                """\t/* COS17_R7_W3_LIM_MLM_RSP_FIX */
\tif (assoc_req_alloc && assoc_ind->assocReqLength) {
\t\tsme_assoc_ind->assocReqPtr = qdf_mem_malloc(
\t\t\t\t\t     assoc_ind->assocReqLength);
\t\tif (!sme_assoc_ind->assocReqPtr) {
\t\t\tsme_assoc_ind->assocReqLength = 0;
\t\t} else {
\t\t\tqdf_mem_copy(sme_assoc_ind->assocReqPtr,
\t\t\t\t     assoc_ind->assocReqPtr,
\t\t\t\t     assoc_ind->assocReqLength);
\t\t}
\t} else {""",
            ),
            (
                """\ttLimMlmAssocCnf mlm_assoc_cnf;
\ttpDphHashNode sta_ds;""",
                """\ttLimMlmAssocCnf mlm_assoc_cnf = {0};
\ttpDphHashNode sta_ds;""",
            ),
            (
                """\ttLimMlmAssocCnf mlm_assoc_cnf;
\tuint32_t msg_type = LIM_MLM_ASSOC_CNF;""",
                """\ttLimMlmAssocCnf mlm_assoc_cnf = {0};
\tuint32_t msg_type = LIM_MLM_ASSOC_CNF;""",
            ),
            (
                """\t\t\tlim_calculate_tpc(mac_ctx, session_entry);

\t\t\tif (tx_ops->set_tpc_power)""",
                """\t\t\tlim_calculate_tpc(mac_ctx, session_entry);

\t\t\tif (tx_ops && tx_ops->set_tpc_power)""",
            ),
            (
                """\t\t\tqdf_mem_zero(mac_ctx->lim.gpLimMlmSetKeysReq,
\t\t\t\t     sizeof(tpLimMlmSetKeysReq));""",
                """\t\t\tqdf_mem_zero(mac_ctx->lim.gpLimMlmSetKeysReq,
\t\t\t\t     sizeof(*mac_ctx->lim.gpLimMlmSetKeysReq));""",
            ),
            (
                """\t\tlim_calculate_tpc(mac_ctx, session_entry);

\t\tif (tx_ops->set_tpc_power)""",
                """\t\tlim_calculate_tpc(mac_ctx, session_entry);

\t\tif (tx_ops && tx_ops->set_tpc_power)""",
            ),
        ],
    )

    # 21. lim_send_sme_rsp_messages.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_send_sme_rsp_messages.c",
        "COS17_R7_W3_LIM_SME_RSP_FIX",
        "lim_send_sme_rsp_messages.c: fix start_bss_rsp ieLen underflow/overflow and NULL session_entry derefs in disassoc/deauth/CSA",
        [
            (
                """\t\tif (!LIM_IS_NDI_ROLE(pe_session)) {
\t\t\tcurLen = pe_session->schBeaconOffsetBegin - ieOffset;""",
                """\t\t/* COS17_R7_W3_LIM_SME_RSP_FIX */
\t\tif (!LIM_IS_NDI_ROLE(pe_session) && ieLen &&
\t\t    pe_session->schBeaconOffsetBegin >= ieOffset &&
\t\t    pe_session->pSchBeaconFrameBegin &&
\t\t    pe_session->pSchBeaconFrameEnd) {
\t\t\tcurLen = pe_session->schBeaconOffsetBegin - ieOffset;""",
            ),
            (
                """\t\tqdf_mem_copy(pSirSmeDisassocInd->bssid.bytes,
\t\t\t     pe_session->bssId, sizeof(tSirMacAddr));""",
                """\t\tif (pe_session)
\t\t\tqdf_mem_copy(pSirSmeDisassocInd->bssid.bytes,
\t\t\t\t     pe_session->bssId, sizeof(tSirMacAddr));""",
            ),
            (
                """\t\tqdf_mem_copy(pSirSmeDeauthInd->bssid.bytes, pe_session->bssId,
\t\t\t     sizeof(tSirMacAddr));""",
                """\t\tif (pe_session)
\t\t\tqdf_mem_copy(pSirSmeDeauthInd->bssid.bytes,
\t\t\t\t     pe_session->bssId, sizeof(tSirMacAddr));""",
            ),
            (
                """err:
\tqdf_mem_free(csa_params);
\tsession_entry->cal_tpc_post_csa = true;
}""",
                """err:
\tqdf_mem_free(csa_params);
\tif (session_entry)
\t\tsession_entry->cal_tpc_post_csa = true;
}""",
            ),
        ],
    )

    # 22. lim_process_tdls.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_process_tdls.c",
        "COS17_R7_W3_LIM_TDLS_FIX",
        "lim_process_tdls.c: fix oper_classes 1B OOB, teardown QoS 2B overflow, VHT txbf type-pun, AID/DPH leaks, and mgmt send req underflow",
        [
            (
                """\tfor (i = 0; i < numClasses; i++)
\t\tsuppOperClasses->classes[i + 1] = classes[i];

\t/* add one for present operating class, added in the beginning */
\tsuppOperClasses->num_classes = numClasses + 1;""",
                """\t/* COS17_R7_W3_LIM_TDLS_FIX */
\tif (numClasses > sizeof(suppOperClasses->classes) - 1)
\t\tnumClasses = sizeof(suppOperClasses->classes) - 1;
\tfor (i = 0; i < numClasses; i++)
\t\tsuppOperClasses->classes[i + 1] = classes[i];

\t/* add one for present operating class, added in the beginning */
\tsuppOperClasses->num_classes = numClasses + 1;""",
            ),
            (
                """\ttDot11fIEVHTCaps *pVhtCaps = NULL;
\ttDot11fIEVHTCaps *pVhtCaps_txbf = NULL;""",
                """\ttDot11fIEVHTCaps *pVhtCaps = NULL;""",
            ),
            (
                """\t\tpVhtCaps_txbf = (tDot11fIEVHTCaps *) (&add_sta_req->vht_cap);
\t\tpVhtCaps_txbf->suBeamformeeCap = 0;
\t\tpVhtCaps_txbf->suBeamFormerCap = 0;
\t\tpVhtCaps_txbf->muBeamformerCap = 0;
\t\tpVhtCaps_txbf->muBeamformeeCap = 0;
\t\tsta->vht_caps = add_sta_req->vht_cap.vht_capinfo;""",
                """\t\t{
\t\t\ttSirMacVHTCapabilityInfo *vht_cap_txbf =
\t\t\t\t(tSirMacVHTCapabilityInfo *)
\t\t\t\t&add_sta_req->vht_cap.vht_capinfo;

\t\t\tvht_cap_txbf->suBeamformeeCap = 0;
\t\t\tvht_cap_txbf->suBeamFormerCap = 0;
\t\t\tvht_cap_txbf->muBeamformerCap = 0;
\t\t\tvht_cap_txbf->muBeamformeeCap = 0;
\t\t\tsta->vht_caps = add_sta_req->vht_cap.vht_capinfo;
\t\t}""",
            ),
            (
                """\t\tif (!sta) {
\t\t\tpe_err("add hash entry failed");
\t\t\tQDF_ASSERT(0);
\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t}""",
                """\t\tif (!sta) {
\t\t\tpe_err("add hash entry failed");
\t\t\tlim_release_peer_idx(mac, aid, pe_session);
\t\t\tQDF_ASSERT(0);
\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t}""",
            ),
            (
                """\tif (QDF_STATUS_SUCCESS != status) {
\t\t/* should not fail */
\t\tQDF_ASSERT(0);
\t}
\treturn status;""",
                """\tif (QDF_STATUS_SUCCESS != status) {
\t\tif (pAddStaReq->tdls_oper != TDLS_OPER_UPDATE) {
\t\t\tlim_release_peer_idx(mac, sta->assocId, pe_session);
\t\t\tlim_delete_dph_hash_entry(mac, sta->staAddr,
\t\t\t\t\t\t  sta->assocId, pe_session);
\t\t}
\t\tQDF_ASSERT(0);
\t}
\treturn status;""",
            ),
            (
                """\tie_len = send_req->length - sizeof(*send_req);""",
                """\tif (send_req->length < sizeof(*send_req)) {
\t\tpe_err("Invalid TDLS mgmt send req len %u", send_req->length);
\t\tgoto lim_tdls_send_mgmt_error;
\t}
\tie_len = send_req->length - sizeof(*send_req);""",
            ),
        ],
    )

    # 23. lim_ft.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_ft.c",
        "COS17_R7_W3_LIM_FT_FIX",
        "lim_ft.c: fix pAddBssReq and pAggrQosRspMsg memory leaks",
        [
            (
                """\tft_session->ftPEContext.pAddBssReq = pAddBssParams;""",
                """\t/* COS17_R7_W3_LIM_FT_FIX */
\tif (ft_session->ftPEContext.pAddBssReq)
\t\tqdf_mem_free(ft_session->ftPEContext.pAddBssReq);
\tft_session->ftPEContext.pAddBssReq = pAddBssParams;""",
            ),
            (
                """\tif (!LIM_IS_STA_ROLE(pe_session)) {
\t\tpe_err("pe_session is not in STA mode");
\t\treturn;
\t}""",
                """\tif (!LIM_IS_STA_ROLE(pe_session)) {
\t\tpe_err("pe_session is not in STA mode");
\t\tqdf_mem_free(pAggrQosRspMsg);
\t\treturn;
\t}""",
            ),
        ],
    )

    # 24. lim_prop_exts_utils.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_prop_exts_utils.c",
        "COS17_R7_W3_LIM_PROP_EXTS_FIX",
        "lim_prop_exts_utils.c: free beacon_struct on invalid session_id",
        [
            (
                """\tif (session_id >= WLAN_MAX_VDEVS) {
\t\tpe_err("Invalid session_id %d", session_id);
\t\treturn;
\t}""",
                """\t/* COS17_R7_W3_LIM_PROP_EXTS_FIX */
\tif (session_id >= WLAN_MAX_VDEVS) {
\t\tpe_err("Invalid session_id %d", session_id);
\t\tqdf_mem_free(beacon_struct);
\t\treturn;
\t}""",
            ),
        ],
    )

    # 25. lim_security_utils.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_security_utils.c",
        "COS17_R7_W3_LIM_SEC_UTILS_FIX",
        "lim_security_utils.c: fix NULL assoc/gpLimMlmAuthReq derefs and WEP keyLength/frameLen stack overflow & underflow",
        [
            (
                """\t\tif (assoc->assocReqFrameLength)
\t\t\tqdf_mem_free(assoc->assocReqFrame);
\t\tqdf_mem_free(assoc);""",
                """\t\t/* COS17_R7_W3_LIM_SEC_UTILS_FIX */
\t\tif (assoc) {
\t\t\tif (assoc->assocReqFrameLength)
\t\t\t\tqdf_mem_free(assoc->assocReqFrame);
\t\t\tqdf_mem_free(assoc);
\t\t}""",
            ),
            (
                """\tqdf_mem_copy((uint8_t *) &mlmAuthCnf.peerMacAddr,
\t\t     (uint8_t *) &mac->lim.gpLimMlmAuthReq->peerMacAddr,
\t\t     sizeof(tSirMacAddr));
\tmlmAuthCnf.authType = mac->lim.gpLimMlmAuthReq->authType;""",
                """\tif (!mac->lim.gpLimMlmAuthReq) {
\t\tpe_err("gpLimMlmAuthReq is NULL");
\t\treturn;
\t}
\tqdf_mem_copy((uint8_t *) &mlmAuthCnf.peerMacAddr,
\t\t     (uint8_t *) &mac->lim.gpLimMlmAuthReq->peerMacAddr,
\t\t     sizeof(tSirMacAddr));
\tmlmAuthCnf.authType = mac->lim.gpLimMlmAuthReq->authType;""",
            ),
            (
                """\tframe_len = ((tpSirMacAuthFrameBody)pPlainText)->length +
\t\t\tSIR_MAC_AUTH_FRAME_INFO_LEN + SIR_MAC_CHALLENGE_ID_LEN;
\tkeyLength += 3;""",
                """\tif (keyLength > (LIM_SEED_LENGTH - 3)) {
\t\tpe_err("Invalid WEP key length %u", keyLength);
\t\treturn;
\t}
\tframe_len = ((tpSirMacAuthFrameBody)pPlainText)->length +
\t\t\tSIR_MAC_AUTH_FRAME_INFO_LEN + SIR_MAC_CHALLENGE_ID_LEN;
\tkeyLength += 3;""",
            ),
            (
                """\tkeyLength += 3;

\t/* Bytes 0-2 of seed is received IV */""",
                """\tif (keyLength > (LIM_SEED_LENGTH - 3) ||
\t    frameLen < SIR_MAC_WEP_ICV_LENGTH) {
\t\tpe_err("Invalid WEP keylen %u or frameLen %u",
\t\t       keyLength, frameLen);
\t\treturn LIM_DECRYPT_ICV_FAIL;
\t}
\tkeyLength += 3;

\t/* Bytes 0-2 of seed is received IV */""",
            ),
        ],
    )

    # 26. lim_sme_req_utils.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_sme_req_utils.c",
        "COS17_R7_W3_LIM_SME_REQ_UTILS_FIX",
        "lim_sme_req_utils.c: fix RSN/WPA IE wrap/OOB/underflow and numKeys OOB read",
        [
            (
                """\tuint8_t start = 0, privacy;""",
                """\t/* COS17_R7_W3_LIM_SME_REQ_UTILS_FIX */
\tuint16_t start = 0;
\tuint8_t privacy;""",
            ),
            (
                """\tlen = rsn_ie->length;
\tstart = 0;
\twhile (len > 0) {
\t\tswitch (rsn_ie->rsnIEdata[start]) {""",
                """\tlen = rsn_ie->length;
\tif (len > sizeof(rsn_ie->rsnIEdata))
\t\treturn false;
\tstart = 0;
\twhile (len >= 2) {
\t\tuint16_t ie_total = 2 + rsn_ie->rsnIEdata[start + 1];

\t\tif (ie_total > (uint16_t)len)
\t\t\treturn false;
\t\tswitch (rsn_ie->rsnIEdata[start]) {""",
            ),
            (
                """\t\t/* EID + length field + length */
\t\tstart += 2 + rsn_ie->rsnIEdata[start + 1];
\t\tlen -= start;
\t} /* end while loop */
\treturn true;""",
                """\t\t/* EID + length field + length */
\t\tstart += ie_total;
\t\tlen -= ie_total;
\t} /* end while loop */
\treturn (len == 0);""",
            ),
            (
                """\t} else if ((rsn_ie->length == rsn_ie->rsnIEdata[1] + 2)
\t\t   && (rsn_ie->rsnIEdata[0] == SIR_MAC_WPA_EID)) {
\t\tpe_debug("Only WPA IE is present");
\t\tret = dot11f_unpack_ie_wpa(mac_ctx, &rsn_ie->rsnIEdata[6],
\t\t\t\t\t   rsn_ie->rsnIEdata[1] - 4,""",
                """\t} else if ((rsn_ie->length == rsn_ie->rsnIEdata[1] + 2)
\t\t   && (rsn_ie->rsnIEdata[0] == SIR_MAC_WPA_EID)) {
\t\tif (rsn_ie->rsnIEdata[1] < 4)
\t\t\treturn false;
\t\tpe_debug("Only WPA IE is present");
\t\tret = dot11f_unpack_ie_wpa(mac_ctx, &rsn_ie->rsnIEdata[6],
\t\t\t\t\t   rsn_ie->rsnIEdata[1] - 4,""",
            ),
            (
                """\t/* Check validity of WPA IE */
\tif (wpa_idx + 6 >= WLAN_MAX_IE_LEN)
\t\treturn false;

\tval = sir_read_u32((uint8_t *)&rsn_ie->rsnIEdata[wpa_idx + 2]);
\tif ((rsn_ie->rsnIEdata[wpa_idx] == SIR_MAC_WPA_EID)
\t    && ((rsn_ie->rsnIEdata[wpa_idx + 1] < SIR_MAC_WPA_IE_MIN_LENGTH)
\t     || (SIR_MAC_WPA_OUI != val))) {""",
                """\t/* Check validity of WPA IE */
\tif (wpa_idx + 6 > rsn_ie->length ||
\t    wpa_idx + 6 >= sizeof(rsn_ie->rsnIEdata) ||
\t    rsn_ie->rsnIEdata[wpa_idx] != SIR_MAC_WPA_EID ||
\t    wpa_idx + 2 + rsn_ie->rsnIEdata[wpa_idx + 1] > rsn_ie->length)
\t\treturn false;

\tval = sir_read_u32((uint8_t *)&rsn_ie->rsnIEdata[wpa_idx + 2]);
\tif ((rsn_ie->rsnIEdata[wpa_idx + 1] < SIR_MAC_WPA_IE_MIN_LENGTH) ||
\t    (SIR_MAC_WPA_OUI != val)) {""",
            ),
            (
                """\tfor (i = 0; i < set_context_req->keyMaterial.numKeys; i++) {""",
                """\tif (set_context_req->keyMaterial.numKeys >
\t    SIR_MAC_MAX_NUM_OF_DEFAULT_KEYS) {
\t\tpe_warn("Invalid numKeys %d in SME_SETCONTEXT_REQ",
\t\t\tset_context_req->keyMaterial.numKeys);
\t\treturn false;
\t}

\tfor (i = 0; i < set_context_req->keyMaterial.numKeys; i++) {""",
            ),
        ],
    )

    # 27. lim_timer_utils.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/lim/lim_timer_utils.c",
        "COS17_R7_W3_LIM_TIMER_UTILS_FIX",
        "lim_timer_utils.c: fix gpLimCnfWaitTimer OOB delete and preAuth pTable leaks on lim_create_timers error",
        [
            (
                """uint32_t lim_create_timers(struct mac_context *mac)
{
\tuint32_t cfgValue, i = 0;""",
                """/* COS17_R7_W3_LIM_TIMER_UTILS_FIX */
uint32_t lim_create_timers(struct mac_context *mac)
{
\tuint32_t cfgValue, i = 0, cnf_timers_created = 0;""",
            ),
            (
                """\tfor (i = 0; i < (mac->lim.maxStation + 1); i++) {
\t\tif (tx_timer_create(mac,
\t\t\t\t    &mac->lim.lim_timers.gpLimCnfWaitTimer[i],
\t\t\t\t    "CNF_MISS_TIMEOUT",
\t\t\t\t    lim_cnf_wait_tmer_handler,
\t\t\t\t    (uint32_t) i, cfgValue,
\t\t\t\t    0, TX_NO_ACTIVATE) != TX_SUCCESS) {
\t\t\tpe_err("Cannot create CNF wait timer");
\t\t\tgoto err_timer;
\t\t}
\t}""",
                """\tfor (i = 0; i < (mac->lim.maxStation + 1); i++) {
\t\tif (tx_timer_create(mac,
\t\t\t\t    &mac->lim.lim_timers.gpLimCnfWaitTimer[i],
\t\t\t\t    "CNF_MISS_TIMEOUT",
\t\t\t\t    lim_cnf_wait_tmer_handler,
\t\t\t\t    (uint32_t) i, cfgValue,
\t\t\t\t    0, TX_NO_ACTIVATE) != TX_SUCCESS) {
\t\t\tpe_err("Cannot create CNF wait timer");
\t\t\tgoto err_timer;
\t\t}
\t\tcnf_timers_created++;
\t}""",
            ),
            (
                """\tfor (i = 0; i < cfgValue; i++) {
\t\tmac->lim.gLimPreAuthTimerTable.pTable[i] =
\t\t\t\t\tqdf_mem_malloc(sizeof(tLimPreAuthNode));
\t\tif (!mac->lim.gLimPreAuthTimerTable.pTable[i]) {
\t\t\tmac->lim.gLimPreAuthTimerTable.numEntry = 0;
\t\t\tgoto err_timer;
\t\t}
\t}""",
                """\tfor (i = 0; i < cfgValue; i++) {
\t\tmac->lim.gLimPreAuthTimerTable.pTable[i] =
\t\t\t\t\tqdf_mem_malloc(sizeof(tLimPreAuthNode));
\t\tif (!mac->lim.gLimPreAuthTimerTable.pTable[i]) {
\t\t\tmac->lim.gLimPreAuthTimerTable.numEntry = i;
\t\t\tgoto err_timer;
\t\t}
\t}""",
            ),
            (
                """\twhile (((int32_t)-- i) >= 0) {
\t\ttx_timer_delete(&mac->lim.lim_timers.gpLimCnfWaitTimer[i]);
\t}""",
                """\tif (mac->lim.lim_timers.gpLimCnfWaitTimer) {
\t\tfor (i = 0; i < cnf_timers_created; i++)
\t\t\ttx_timer_delete(&mac->lim.lim_timers.gpLimCnfWaitTimer[i]);
\t}""",
            ),
        ],
    )

    # 28. nan_datapath.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/nan/nan_datapath.c",
        "COS17_R7_W3_NAN_DATAPATH_FIX",
        "nan_datapath.c: fix peer_idx leaks and invalid peer_idx return code",
        [
            (
                """\tpeer_idx = lim_assign_peer_idx(mac_ctx, session);
\tif (!peer_idx) {
\t\tpe_err("Invalid peer_idx: %d", peer_idx);
\t\treturn QDF_STATUS_SUCCESS;
\t}

\tsta_ds = dph_add_hash_entry(mac_ctx, peer_mac_addr.bytes, peer_idx,
\t\t\t&session->dph.dphHashTable);
\tif (!sta_ds) {
\t\tpe_err("Couldn't add dph entry");
\t\t/* couldn't add dph entry */
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\t/* COS17_R7_W3_NAN_DATAPATH_FIX */
\tpeer_idx = lim_assign_peer_idx(mac_ctx, session);
\tif (!peer_idx) {
\t\tpe_err("Invalid peer_idx: %d", peer_idx);
\t\treturn QDF_STATUS_E_RESOURCES;
\t}

\tsta_ds = dph_add_hash_entry(mac_ctx, peer_mac_addr.bytes, peer_idx,
\t\t\t&session->dph.dphHashTable);
\tif (!sta_ds) {
\t\tpe_err("Couldn't add dph entry");
\t\tlim_release_peer_idx(mac_ctx, peer_idx, session);
\t\t/* couldn't add dph entry */
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            (
                """\t\t/* delete the sta_ds allocated during ADD STA */
\t\tlim_delete_dph_hash_entry(mac_ctx, add_sta_rsp->staMac,
\t\t\t\t      peer_idx, session);""",
                """\t\t/* delete the sta_ds allocated during ADD STA */
\t\tlim_release_peer_idx(mac_ctx, peer_idx, session);
\t\tlim_delete_dph_hash_entry(mac_ctx, add_sta_rsp->staMac,
\t\t\t\t      peer_idx, session);""",
            ),
        ],
    )

    # 29. sch_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/sch/sch_api.c",
        "COS17_R7_W3_SCH_API_FIX",
        "sch_api.c: fix sch_send_beacon_req leak on post error and P2P OUI elem_len check",
        [
            (
                """\tretCode = wma_post_ctrl_msg(mac, &msgQ);
\tif (QDF_STATUS_SUCCESS != retCode)
\t\tpe_err("Posting SEND_BEACON_REQ to HAL failed, reason=%X",
\t\t\tretCode);""",
                """\t/* COS17_R7_W3_SCH_API_FIX */
\tretCode = wma_post_ctrl_msg(mac, &msgQ);
\tif (QDF_STATUS_SUCCESS != retCode) {
\t\tpe_err("Posting SEND_BEACON_REQ to HAL failed, reason=%X",
\t\t\tretCode);
\t\tqdf_mem_free(msgQ.bodyptr);
\t}""",
            ),
            (
                """\t\t\tif ((elem_id == eid) &&
\t\t\t\t(!qdf_mem_cmp(&ptr[2],
\t\t\t\t\t"\\x50\\x6f\\x9a\\x09", 4))) {""",
                """\t\t\tif ((elem_id == eid) && (elem_len >= 4) &&
\t\t\t\t(!qdf_mem_cmp(&ptr[2],
\t\t\t\t\t"\\x50\\x6f\\x9a\\x09", 4))) {""",
            ),
        ],
    )

    # 30. sch_beacon_gen.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/sch/sch_beacon_gen.c",
        "COS17_R7_W3_SCH_BCN_GEN_FIX",
        "sch_beacon_gen.c: fix add_ie stack/beacon overflow, bcn_size_left underflow, and NULL pMsg deref",
        [
            (
                """\tif (status == QDF_STATUS_SUCCESS &&
\t    ext_p2p_ie[0] == WLAN_ELEMID_VENDOR &&
\t    !qdf_mem_cmp(&ext_p2p_ie[2], SIR_MAC_P2P_OUI,
\t\t\t SIR_MAC_P2P_OUI_SIZE)) {
\t\tqdf_mem_copy(&add_ie[addn_ielen], ext_p2p_ie,
\t\t\t     ext_p2p_ie[1] + 2);
\t\taddn_ielen += ext_p2p_ie[1] + 2;
\t}

\tp2p_ie = (uint8_t *)limGetP2pIEPtr(mac_ctx, &add_ie[0], addn_ielen);
\tif ((p2p_ie) && !mac_ctx->beacon_offload) {
\t\t/* get NoA attribute stream P2P IE */
\t\tnoa_len = lim_get_noa_attr_stream(mac_ctx, noa_strm, session);
\t\tif (noa_len) {
\t\t\tif ((noa_len + addn_ielen) <=
\t\t\t    WNI_CFG_PROBE_RSP_BCN_ADDNIE_DATA_LEN) {
\t\t\t\tqdf_mem_copy(&add_ie[addn_ielen], noa_strm,
\t\t\t\t\t     noa_len);
\t\t\t\taddn_ielen += noa_len;
\t\t\t\tp2p_ie[1] += noa_len;
\t\t\t} else {
\t\t\t\tpe_err("Not able to insert NoA because of length constraint");
\t\t\t}
\t\t}
\t}
\tif (addn_ielen <= WNI_CFG_PROBE_RSP_BCN_ADDNIE_DATA_LEN) {
\t\tqdf_mem_copy(frm, &add_ie[0], addn_ielen);
\t\t*num_bytes = *num_bytes + addn_ielen;
\t} else {""",
                """\t/* COS17_R7_W3_SCH_BCN_GEN_FIX */
\tif (status == QDF_STATUS_SUCCESS &&
\t    ext_p2p_ie[0] == WLAN_ELEMID_VENDOR &&
\t    ext_p2p_ie[1] >= SIR_MAC_P2P_OUI_SIZE &&
\t    !qdf_mem_cmp(&ext_p2p_ie[2], SIR_MAC_P2P_OUI,
\t\t\t SIR_MAC_P2P_OUI_SIZE) &&
\t    (uint32_t)addn_ielen + ext_p2p_ie[1] + 2 <= sizeof(add_ie)) {
\t\tqdf_mem_copy(&add_ie[addn_ielen], ext_p2p_ie,
\t\t\t     ext_p2p_ie[1] + 2);
\t\taddn_ielen += ext_p2p_ie[1] + 2;
\t}

\tp2p_ie = (uint8_t *)limGetP2pIEPtr(mac_ctx, &add_ie[0], addn_ielen);
\tif ((p2p_ie) && !mac_ctx->beacon_offload) {
\t\t/* get NoA attribute stream P2P IE */
\t\tnoa_len = lim_get_noa_attr_stream(mac_ctx, noa_strm, session);
\t\tif (noa_len) {
\t\t\tif ((uint32_t)noa_len + addn_ielen <=
\t\t\t    WNI_CFG_PROBE_RSP_BCN_ADDNIE_DATA_LEN &&
\t\t\t    (uint32_t)noa_len + addn_ielen <= bcn_size_left &&
\t\t\t    (uint16_t)p2p_ie[1] + noa_len <= WLAN_MAX_IE_LEN) {
\t\t\t\tqdf_mem_copy(&add_ie[addn_ielen], noa_strm,
\t\t\t\t\t     noa_len);
\t\t\t\taddn_ielen += noa_len;
\t\t\t\tp2p_ie[1] += noa_len;
\t\t\t} else {
\t\t\t\tpe_err("Not able to insert NoA because of length constraint");
\t\t\t}
\t\t}
\t}
\tif (addn_ielen <= WNI_CFG_PROBE_RSP_BCN_ADDNIE_DATA_LEN &&
\t    addn_ielen <= bcn_size_left) {
\t\tqdf_mem_copy(frm, &add_ie[0], addn_ielen);
\t\t*num_bytes = *num_bytes + addn_ielen;
\t} else {""",
            ),
            (
                """\tbcn_size_left = SIR_MAX_BEACON_SIZE - TIM_IE_SIZE -
\t\t\t\tsession->schBeaconOffsetBegin -
\t\t\t\t(uint16_t)n_bytes;""",
                """\tif (SIR_MAX_BEACON_SIZE >
\t    (uint32_t)TIM_IE_SIZE + session->schBeaconOffsetBegin + n_bytes)
\t\tbcn_size_left = SIR_MAX_BEACON_SIZE - TIM_IE_SIZE -
\t\t\t\tsession->schBeaconOffsetBegin - n_bytes;
\telse
\t\tbcn_size_left = 0;""",
            ),
            (
                """\tpe_session = pe_find_session_by_bssid(mac, pMsg->bssid, &sessionId);""",
                """\tif (!pMsg) {
\t\tpe_err("pre beacon ind pMsg is NULL");
\t\treturn status;
\t}
\tpe_session = pe_find_session_by_bssid(mac, pMsg->bssid, &sessionId);""",
            ),
        ],
    )

    # 31. sch_beacon_process.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/pe/sch/sch_beacon_process.c",
        "COS17_R7_W3_SCH_BCN_PROC_FIX",
        "sch_beacon_process.c: fix NULL sta/tx_ops derefs and zero-init beacon_report",
        [
            (
                """\t\tif (bcn->edcaParams.qosInfo.count !=
\t\t    session->gLimEdcaParamSetCount) {
\t\t\tqdf_mem_copy(&sta->qos.peer_edca_params,
\t\t\t\t     &bcn->edcaParams,
\t\t\t\t     sizeof(bcn->edcaParams));""",
                """\t\t/* COS17_R7_W3_SCH_BCN_PROC_FIX */
\t\tif (bcn->edcaParams.qosInfo.count !=
\t\t    session->gLimEdcaParamSetCount) {
\t\t\tif (sta)
\t\t\t\tqdf_mem_copy(&sta->qos.peer_edca_params,
\t\t\t\t\t     &bcn->edcaParams,
\t\t\t\t\t     sizeof(bcn->edcaParams));""",
            ),
            (
                """\t\t\tif (tx_ops->set_tpc_power)
\t\t\t\ttx_ops->set_tpc_power(mac_ctx->psoc,""",
                """\t\t\tif (tx_ops && tx_ops->set_tpc_power)
\t\t\t\ttx_ops->set_tpc_power(mac_ctx->psoc,""",
            ),
            (
                """\tstruct wlan_beacon_report beacon_report;""",
                """\tstruct wlan_beacon_report beacon_report = {0};""",
            ),
        ],
    )

    # 32. wlan_qct_sys.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/mac/src/sys/common/src/wlan_qct_sys.c",
        "COS17_R7_W3_WLAN_QCT_SYS_FIX",
        "wlan_qct_sys.c: avoid umac_stop timeout hang on post error or NULL mac_handle",
        [
            (
                """\tif (!QDF_IS_STATUS_SUCCESS(qdf_status))
\t\tqdf_status = QDF_STATUS_E_BADMSG;

\tqdf_status = qdf_wait_single_event(&g_stop_evt, SYS_STOP_TIMEOUT);
\tQDF_ASSERT(QDF_IS_STATUS_SUCCESS(qdf_status));

\tqdf_status = qdf_event_destroy(&g_stop_evt);
\tQDF_ASSERT(QDF_IS_STATUS_SUCCESS(qdf_status));

\treturn qdf_status;""",
                """\t/* COS17_R7_W3_WLAN_QCT_SYS_FIX */
\tif (!QDF_IS_STATUS_SUCCESS(qdf_status)) {
\t\tqdf_event_destroy(&g_stop_evt);
\t\treturn QDF_STATUS_E_BADMSG;
\t}

\tqdf_status = qdf_wait_single_event(&g_stop_evt, SYS_STOP_TIMEOUT);
\tQDF_ASSERT(QDF_IS_STATUS_SUCCESS(qdf_status));

\tqdf_status = qdf_event_destroy(&g_stop_evt);
\tQDF_ASSERT(QDF_IS_STATUS_SUCCESS(qdf_status));

\treturn qdf_status;""",
            ),
            (
                """\t\t\tif (!mac_handle) {
\t\t\t\tQDF_TRACE(QDF_MODULE_ID_SYS,
\t\t\t\t\tQDF_TRACE_LEVEL_ERROR,
\t\t\t\t\t"%s: Invalid mac_handle", __func__);
\t\t\t\tbreak;
\t\t\t}""",
                """\t\t\tif (!mac_handle) {
\t\t\t\tQDF_TRACE(QDF_MODULE_ID_SYS,
\t\t\t\t\tQDF_TRACE_LEVEL_ERROR,
\t\t\t\t\t"%s: Invalid mac_handle", __func__);
\t\t\t\tif (pMsg->callback)
\t\t\t\t\tpMsg->callback(pMsg);
\t\t\t\tbreak;
\t\t\t}""",
            ),
        ],
    )
