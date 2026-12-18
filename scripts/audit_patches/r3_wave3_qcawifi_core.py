"""Round 3 deep semantic kernel audit patches — Wave 3 (qca-wifi-host-cmn Part A: DP/WMI/HIF/HTC/HAL/QDF/WBUFF)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 3 Wave 3 qca-wifi-host-cmn Part A fixes (120 compiled .o audited)."""
    base = "drivers/staging/qca-wifi-host-cmn"

    # =========================================================================
    # 1. WBUFF, HTC, HIF, HAL, QDF, SCHEDULER, PKTLOG
    # =========================================================================

    # [R3-W3-1] wbuff/src/wbuff.c:
    # - wbuff_module_deinit(): clear wbuff.initialized AFTER deregistering modules.
    # - wbuff_module_deregister(): clear mod->pool[pslot] = NULL after freeing skbs (prevents UAF/double-free).
    # - wbuff_buff_put(): return buffer (not NULL) on invalid slot so caller can free it.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/wbuff/src/wbuff.c",
        "/* COS17_R3_WBUFF_FIX */",
        "wbuff.c fix pool UAF/double-free on deregister, deinit order, and invalid slot skb leak",
        [
            (
                "\twbuff.initialized = false;\n"
                "\tfor (mslot = 0; mslot < WBUFF_MAX_MODULES; mslot++) {\n"
                "\t\tmod = &wbuff.mod[mslot];\n"
                "\t\tif (mod->registered)\n"
                "\t\t\twbuff_module_deregister((struct wbuff_mod_handle *)\n"
                "\t\t\t\t\t\t&mod->handle);\n"
                "\t\tqdf_spinlock_destroy(&mod->lock);\n"
                "\t}\n",
                "\tfor (mslot = 0; mslot < WBUFF_MAX_MODULES; mslot++) { /* COS17_R3_WBUFF_FIX */\n"
                "\t\tmod = &wbuff.mod[mslot];\n"
                "\t\tif (mod->registered)\n"
                "\t\t\twbuff_module_deregister((struct wbuff_mod_handle *)\n"
                "\t\t\t\t\t\t&mod->handle);\n"
                "\t\tqdf_spinlock_destroy(&mod->lock);\n"
                "\t}\n"
                "\twbuff.initialized = false;\n",
            ),
            (
                "\tfor (pslot = 0; pslot < WBUFF_MAX_POOLS; pslot++) {\n"
                "\t\tfirst = mod->pool[pslot];\n"
                "\t\twhile (first) {\n"
                "\t\t\tbuf = first;\n"
                "\t\t\tfirst = qdf_nbuf_next(buf);\n"
                "\t\t\tqdf_nbuf_free(buf);\n"
                "\t\t}\n"
                "\t}\n",
                "\tfor (pslot = 0; pslot < WBUFF_MAX_POOLS; pslot++) {\n"
                "\t\tfirst = mod->pool[pslot];\n"
                "\t\tmod->pool[pslot] = NULL;\n"
                "\t\twhile (first) {\n"
                "\t\t\tbuf = first;\n"
                "\t\t\tfirst = qdf_nbuf_next(buf);\n"
                "\t\t\tqdf_nbuf_free(buf);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (mslot >= WBUFF_MAX_MODULES || pslot >= WBUFF_MAX_POOLS)\n"
                "\t\treturn NULL;\n",
                "\tif (mslot >= WBUFF_MAX_MODULES || pslot >= WBUFF_MAX_POOLS)\n"
                "\t\treturn buffer;\n",
            ),
        ],
    )

    # [R3-W3-2] htc/htc_send.c:
    # - Always re-enqueue sys_pm_queue onto head of pEndpoint->TxQueue on early break exits.
    # - Always initialize sys_pm_queue so unconditional post-loop check is safe.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/htc/htc_send.c",
        "/* COS17_R3_HTC_SEND_FIX */",
        "htc_send.c re-enqueue sys_pm_queue packets on early loop break exits",
        [
            (
                "\tINIT_HTC_PACKET_QUEUE(&pm_queue);\n"
                "\textract_htc_pm_packets(pEndpoint, &pm_queue);\n"
                "\tif (HTC_QUEUE_EMPTY(&pm_queue)) {\n"
                "\t\tdo_pm_get = true;\n"
                "\n"
                "\t\tINIT_HTC_PACKET_QUEUE(&sys_pm_queue);\n",
                "\tINIT_HTC_PACKET_QUEUE(&pm_queue); /* COS17_R3_HTC_SEND_FIX */\n"
                "\tINIT_HTC_PACKET_QUEUE(&sys_pm_queue);\n"
                "\textract_htc_pm_packets(pEndpoint, &pm_queue);\n"
                "\tif (HTC_QUEUE_EMPTY(&pm_queue)) {\n"
                "\t\tdo_pm_get = true;\n"
                "\n",
            ),
            (
                "\tif (!HTC_QUEUE_EMPTY(&pm_queue))\n"
                "\t\tqueue_htc_pm_packets(pEndpoint, &pm_queue);\n"
                "\n"
                "\tAR_DEBUG_PRINTF(ATH_DEBUG_SEND,\n"
                "\t\t\t(\"-get_htc_send_packets_credit_based\\n\"));\n",
                "\tif (!HTC_QUEUE_EMPTY(&sys_pm_queue))\n"
                "\t\tHTC_PACKET_QUEUE_TRANSFER_TO_HEAD(&pEndpoint->TxQueue,\n"
                "\t\t\t\t\t\t  &sys_pm_queue);\n"
                "\tif (!HTC_QUEUE_EMPTY(&pm_queue))\n"
                "\t\tqueue_htc_pm_packets(pEndpoint, &pm_queue);\n"
                "\n"
                "\tAR_DEBUG_PRINTF(ATH_DEBUG_SEND,\n"
                "\t\t\t(\"-get_htc_send_packets_credit_based\\n\"));\n",
            ),
        ],
    )

    # [R3-W3-3] htc/htc_recv.c: validate netlen >= HTC_HDR_LENGTH and sizeof(HTC_UNKNOWN_MSG) before reading
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/htc/htc_recv.c",
        "/* COS17_R3_HTC_RECV_BOUNDS_FIX */",
        "htc_recv.c validate HTC header and EP0 message lengths before reading",
        [
            (
                "\tnetdata = qdf_nbuf_data(netbuf);\n"
                "\tnetlen = qdf_nbuf_len(netbuf);\n"
                "\n"
                "\tHtcHdr = (HTC_FRAME_HDR *) netdata;\n"
                "\n"
                "\tdo {\n"
                "\n"
                "\t\thtc_ep_id = HTC_GET_FIELD(HtcHdr, HTC_FRAME_HDR, ENDPOINTID);\n",
                "\tnetdata = qdf_nbuf_data(netbuf);\n"
                "\tnetlen = qdf_nbuf_len(netbuf);\n"
                "\n"
                "\tHtcHdr = (HTC_FRAME_HDR *) netdata;\n"
                "\n"
                "\tdo {\n"
                "\t\tif (netlen < HTC_HDR_LENGTH) { /* COS17_R3_HTC_RECV_BOUNDS_FIX */\n"
                "\t\t\tstatus = QDF_STATUS_E_FAILURE;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\thtc_ep_id = HTC_GET_FIELD(HtcHdr, HTC_FRAME_HDR, ENDPOINTID);\n",
            ),
            (
                "\t\t\t/* remove HTC header */\n"
                "\t\t\tqdf_nbuf_pull_head(netbuf, HTC_HDR_LENGTH);\n"
                "\t\t\tnetdata = qdf_nbuf_data(netbuf);\n"
                "\t\t\tnetlen = qdf_nbuf_len(netbuf);\n"
                "\n"
                "\t\t\thtc_msg = (HTC_UNKNOWN_MSG *) netdata;\n",
                "\t\t\t/* remove HTC header */\n"
                "\t\t\tqdf_nbuf_pull_head(netbuf, HTC_HDR_LENGTH);\n"
                "\t\t\tnetdata = qdf_nbuf_data(netbuf);\n"
                "\t\t\tnetlen = qdf_nbuf_len(netbuf);\n"
                "\n"
                "\t\t\tif (netlen < sizeof(HTC_UNKNOWN_MSG)) {\n"
                "\t\t\t\tstatus = QDF_STATUS_E_FAILURE;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\thtc_msg = (HTC_UNKNOWN_MSG *) netdata;\n",
            ),
        ],
    )

    # [R3-W3-4] hif/src/ce/ce_service_srng.c: release SRNG lock via hal_srng_access_end_reap on !src_desc
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/hif/src/ce/ce_service_srng.c",
        "/* COS17_R3_CE_SRNG_UNLOCK_FIX */",
        "ce_service_srng.c call hal_srng_access_end_reap when src_desc is NULL",
        [
            (
                "\t\tsrc_desc = hal_srng_src_get_next_reaped(scn->hal_soc,\n"
                "\t\t\t\tsrc_ring->srng_ctx);\n"
                "\t\tif (!src_desc) {\n"
                "\t\t\tQ_TARGET_ACCESS_END(scn);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n",
                "\t\tsrc_desc = hal_srng_src_get_next_reaped(scn->hal_soc,\n"
                "\t\t\t\tsrc_ring->srng_ctx);\n"
                "\t\tif (!src_desc) { /* COS17_R3_CE_SRNG_UNLOCK_FIX */\n"
                "\t\t\thal_srng_access_end_reap(scn->hal_soc,\n"
                "\t\t\t\t\t\t src_ring->srng_ctx);\n"
                "\t\t\tQ_TARGET_ACCESS_END(scn);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n",
            ),
        ],
    )

    # [R3-W3-5] hif/src/ce/ce_main.c: restore pipe_info->num_sends_allowed on !ce_hdl or send error
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/hif/src/ce/ce_main.c",
        "/* COS17_R3_HIF_SEND_HEAD_FIX */",
        "ce_main.c restore num_sends_allowed when ce_hdl is NULL or ce_sendlist_send fails",
        [
            (
                "\tif (qdf_unlikely(!ce_hdl)) {\n"
                "\t\thif_err(\"CE handle is null\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tQDF_NBUF_UPDATE_TX_PKT_COUNT(nbuf, QDF_NBUF_TX_PKT_HIF);\n"
                "\tDPTRACE(qdf_dp_trace(nbuf, QDF_DP_TRACE_HIF_PACKET_PTR_RECORD,\n"
                "\t\tQDF_TRACE_DEFAULT_PDEV_ID, qdf_nbuf_data_addr(nbuf),\n"
                "\t\tsizeof(qdf_nbuf_data(nbuf)), QDF_TX));\n"
                "\tstatus = ce_sendlist_send(ce_hdl, nbuf, &sendlist, transfer_id);\n"
                "\tQDF_ASSERT(status == QDF_STATUS_SUCCESS);\n"
                "\n"
                "\treturn status;\n",
                "\tif (qdf_unlikely(!ce_hdl)) { /* COS17_R3_HIF_SEND_HEAD_FIX */\n"
                "\t\thif_err(\"CE handle is null\");\n"
                "\t\tqdf_spin_lock_bh(&pipe_info->completion_freeq_lock);\n"
                "\t\tpipe_info->num_sends_allowed += nfrags;\n"
                "\t\tqdf_spin_unlock_bh(&pipe_info->completion_freeq_lock);\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\n"
                "\tQDF_NBUF_UPDATE_TX_PKT_COUNT(nbuf, QDF_NBUF_TX_PKT_HIF);\n"
                "\tDPTRACE(qdf_dp_trace(nbuf, QDF_DP_TRACE_HIF_PACKET_PTR_RECORD,\n"
                "\t\tQDF_TRACE_DEFAULT_PDEV_ID, qdf_nbuf_data_addr(nbuf),\n"
                "\t\tsizeof(qdf_nbuf_data(nbuf)), QDF_TX));\n"
                "\tstatus = ce_sendlist_send(ce_hdl, nbuf, &sendlist, transfer_id);\n"
                "\tif (QDF_IS_STATUS_ERROR(status)) {\n"
                "\t\tqdf_spin_lock_bh(&pipe_info->completion_freeq_lock);\n"
                "\t\tpipe_info->num_sends_allowed += nfrags;\n"
                "\t\tqdf_spin_unlock_bh(&pipe_info->completion_freeq_lock);\n"
                "\t}\n"
                "\tQDF_ASSERT(status == QDF_STATUS_SUCCESS);\n"
                "\n"
                "\treturn status;\n",
            ),
        ],
    )

    # [R3-W3-6] hal/wifi3.0/hal_internal.h + hal_reo.c + hal_srng.c:
    # - Widen reo_res_bitmap from uint8_t to unsigned long (fixes 7B OOB atomic RMW).
    # - Use HAL_OFFSET_DW in hal_reo_flush_queue_status().
    # - Check !shadow_rdptr_mem_vaddr and hal_delayed_reg_write_init() errors in hal_srng.c.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/hal/wifi3.0/hal_internal.h",
        "/* COS17_R3_HAL_REO_BITMAP_FIX */",
        "hal_internal.h widen reo_res_bitmap to unsigned long for atomic bitops",
        [
            (
                "\tuint8_t reo_res_bitmap;\n",
                "\tunsigned long reo_res_bitmap; /* COS17_R3_HAL_REO_BITMAP_FIX */\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/hal/wifi3.0/hal_reo.c",
        "/* COS17_R3_HAL_REO_DW_FIX */",
        "hal_reo.c use HAL_OFFSET_DW for REO_FLUSH_QUEUE_STATUS_2",
        [
            (
                "\tval = reo_desc[HAL_OFFSET(REO_FLUSH_QUEUE_STATUS_2,\n"
                "\t\t\t\t\t ERROR_DETECTED)];\n",
                "\tval = reo_desc[HAL_OFFSET_DW(REO_FLUSH_QUEUE_STATUS_2, /* COS17_R3_HAL_REO_DW_FIX */\n"
                "\t\t\t\t\t ERROR_DETECTED)];\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/hal/wifi3.0/hal_srng.c",
        "/* COS17_R3_HAL_SRNG_ATTACH_FIX */",
        "hal_srng.c check shadow_rdptr_mem_vaddr and reg_write_wq allocation",
        [
            (
                "\thal->reg_write_wq =\n"
                "\t\tqdf_alloc_power_efficient_ordered_workqueue(\"hal_register_write_wq\");\n"
                "\tqdf_create_work(0, &hal->reg_write_work, hal_reg_write_work, hal);\n"
                "\thal->reg_write_queue = qdf_mem_malloc(HAL_REG_WRITE_QUEUE_LEN *\n"
                "\t\t\t\t\t      sizeof(*hal->reg_write_queue));\n"
                "\tif (!hal->reg_write_queue) {\n"
                "\t\thal_err(\"unable to allocate memory\");\n"
                "\t\tQDF_BUG(0);\n"
                "\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t}\n",
                "\thal->reg_write_wq = /* COS17_R3_HAL_SRNG_ATTACH_FIX */\n"
                "\t\tqdf_alloc_power_efficient_ordered_workqueue(\"hal_register_write_wq\");\n"
                "\tif (!hal->reg_write_wq)\n"
                "\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\tqdf_create_work(0, &hal->reg_write_work, hal_reg_write_work, hal);\n"
                "\thal->reg_write_queue = qdf_mem_malloc(HAL_REG_WRITE_QUEUE_LEN *\n"
                "\t\t\t\t\t      sizeof(*hal->reg_write_queue));\n"
                "\tif (!hal->reg_write_queue) {\n"
                "\t\thal_err(\"unable to allocate memory\");\n"
                "\t\tqdf_destroy_workqueue(0, hal->reg_write_wq);\n"
                "\t\thal->reg_write_wq = NULL;\n"
                "\t\tQDF_BUG(0);\n"
                "\t\treturn QDF_STATUS_E_NOMEM;\n"
                "\t}\n",
            ),
            (
                "\tif (!hal->shadow_rdptr_mem_paddr) {\n",
                "\tif (!hal->shadow_rdptr_mem_vaddr || !hal->shadow_rdptr_mem_paddr) {\n",
            ),
            (
                "\tqdf_atomic_init(&hal->active_work_cnt);\n"
                "\thal_delayed_reg_write_init(hal);\n",
                "\tqdf_atomic_init(&hal->active_work_cnt);\n"
                "\tif (QDF_IS_STATUS_ERROR(hal_delayed_reg_write_init(hal)))\n"
                "\t\tgoto fail2;\n",
            ),
        ],
    )

    # [R3-W3-7] qdf/linux/src/qdf_crypto.c: xor padded buf instead of unpadded short s[i]
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/qdf/linux/src/qdf_crypto.c",
        "/* COS17_R3_QDF_CRYPTO_S2V_FIX */",
        "qdf_crypto.c xor padded buf in qdf_aes_s2v instead of over-reading short s[i]",
        [
            (
                "\t\tqdf_mem_zero(buf, AES_BLOCK_SIZE);\n"
                "\t\tqdf_mem_copy(buf, s[i], s_len[i]);\n"
                "\t\tbuf[s_len[i]] = 0x80;\n"
                "\t\txor(d, s[i], AES_BLOCK_SIZE);\n",
                "\t\tqdf_mem_zero(buf, AES_BLOCK_SIZE); /* COS17_R3_QDF_CRYPTO_S2V_FIX */\n"
                "\t\tqdf_mem_copy(buf, s[i], s_len[i]);\n"
                "\t\tbuf[s_len[i]] = 0x80;\n"
                "\t\txor(d, buf, AES_BLOCK_SIZE);\n",
            ),
        ],
    )

    # [R3-W3-8] qdf/src/qdf_flex_mem.c: use ptr >= high_addr to avoid index==64 UB
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/qdf/src/qdf_flex_mem.c",
        "/* COS17_R3_QDF_FLEX_MEM_FIX */",
        "qdf_flex_mem.c fix off-by-one high_addr boundary check in __qdf_flex_mem_free",
        [
            (
                "\t\tif (ptr < low_addr || ptr > high_addr)\n"
                "\t\t\tcontinue;\n",
                "\t\tif (ptr < low_addr || ptr >= high_addr) /* COS17_R3_QDF_FLEX_MEM_FIX */\n"
                "\t\t\tcontinue;\n",
            ),
        ],
    )

    # [R3-W3-9] scheduler/src/scheduler_api.c: fix qid vs qidx indexing and add bounds checks
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/scheduler/src/scheduler_api.c",
        "/* COS17_R3_SCHEDULER_DEREG_FIX */",
        "scheduler_api.c fix OOB queue map clear [qid] vs [qidx] and validate bounds",
        [
            (
                "\tctx = &sched_ctx->queue_ctx;\n"
                "\tqidx = ctx->scheduler_msg_qid_to_qidx[qid];\n"
                "\tctx->scheduler_msg_process_fn[qidx] = NULL;\n"
                "\tsched_ctx->sch_last_qidx--;\n"
                "\tctx->scheduler_msg_qid_to_qidx[qidx] = SCHEDULER_NUMBER_OF_MSG_QUEUE;\n",
                "\tif (qid >= QDF_MODULE_ID_MAX) /* COS17_R3_SCHEDULER_DEREG_FIX */\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\tctx = &sched_ctx->queue_ctx;\n"
                "\tqidx = ctx->scheduler_msg_qid_to_qidx[qid];\n"
                "\tif (qidx >= SCHEDULER_NUMBER_OF_MSG_QUEUE)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\tctx->scheduler_msg_process_fn[qidx] = NULL;\n"
                "\tsched_ctx->sch_last_qidx--;\n"
                "\tctx->scheduler_msg_qid_to_qidx[qid] = SCHEDULER_NUMBER_OF_MSG_QUEUE;\n",
            ),
        ],
    )

    # [R3-W3-10] utils/pktlog/linux_ac.c: zero-init stack enable to stop kernel stack infoleak
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/utils/pktlog/linux_ac.c",
        "/* COS17_R3_PKTLOG_UNINIT_FIX */",
        "pktlog/linux_ac.c initialize stack variable enable to prevent sysctl infoleak",
        [
            (
                "\tint ret, enable;\n"
                "\tol_ath_generic_softc_handle scn;\n",
                "\tint ret, enable = 0; /* COS17_R3_PKTLOG_UNINIT_FIX */\n"
                "\tol_ath_generic_softc_handle scn;\n",
            ),
        ],
    )

    # =========================================================================
    # 2. WMI (wmi/src/)
    # =========================================================================

    # [R3-W3-11] wmi/src/wmi_unified.c:
    # - Compact wmi_handle->ctx[idx] alongside event_handler/event_id in both unregister helpers.
    # - Drain diag_event_queue, cancel rx_diag_event_work, and destroy wmi_rx_diag_work_queue in wmi_unified_detach().
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/wmi/src/wmi_unified.c",
        "/* COS17_R3_WMI_UNIFIED_FIX */",
        "wmi_unified.c fix event ctx compaction mismatch and diag workqueue UAF/leak on detach",
        [
            (
                "\twmi_handle->event_handler[idx] = NULL;\n"
                "\twmi_handle->event_id[idx] = 0;\n"
                "\t--soc->max_event_idx;\n"
                "\twmi_handle->event_handler[idx] =\n"
                "\t\twmi_handle->event_handler[soc->max_event_idx];\n"
                "\twmi_handle->event_id[idx] =\n"
                "\t\twmi_handle->event_id[soc->max_event_idx];\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n"
                "}\n"
                "\n"
                "QDF_STATUS wmi_unified_unregister_event_handler(",
                "\tqdf_spin_lock_bh(&soc->ctx_lock); /* COS17_R3_WMI_UNIFIED_FIX */\n"
                "\twmi_handle->event_handler[idx] = NULL;\n"
                "\twmi_handle->event_id[idx] = 0;\n"
                "\t--soc->max_event_idx;\n"
                "\twmi_handle->event_handler[idx] =\n"
                "\t\twmi_handle->event_handler[soc->max_event_idx];\n"
                "\twmi_handle->event_id[idx] =\n"
                "\t\twmi_handle->event_id[soc->max_event_idx];\n"
                "\twmi_handle->ctx[idx] = wmi_handle->ctx[soc->max_event_idx];\n"
                "\tqdf_spin_unlock_bh(&soc->ctx_lock);\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n"
                "}\n"
                "\n"
                "QDF_STATUS wmi_unified_unregister_event_handler(",
            ),
            (
                "\twmi_handle->event_handler[idx] = NULL;\n"
                "\twmi_handle->event_id[idx] = 0;\n"
                "\t--soc->max_event_idx;\n"
                "\twmi_handle->event_handler[idx] =\n"
                "\t\twmi_handle->event_handler[soc->max_event_idx];\n"
                "\twmi_handle->event_id[idx] =\n"
                "\t\twmi_handle->event_id[soc->max_event_idx];\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n"
                "}\n"
                "qdf_export_symbol(wmi_unified_unregister_event_handler);",
                "\tqdf_spin_lock_bh(&soc->ctx_lock);\n"
                "\twmi_handle->event_handler[idx] = NULL;\n"
                "\twmi_handle->event_id[idx] = 0;\n"
                "\t--soc->max_event_idx;\n"
                "\twmi_handle->event_handler[idx] =\n"
                "\t\twmi_handle->event_handler[soc->max_event_idx];\n"
                "\twmi_handle->event_id[idx] =\n"
                "\t\twmi_handle->event_id[soc->max_event_idx];\n"
                "\twmi_handle->ctx[idx] = wmi_handle->ctx[soc->max_event_idx];\n"
                "\tqdf_spin_unlock_bh(&soc->ctx_lock);\n"
                "\n"
                "\treturn QDF_STATUS_SUCCESS;\n"
                "}\n"
                "qdf_export_symbol(wmi_unified_unregister_event_handler);",
            ),
            (
                "\t\t\tqdf_flush_work(&soc->wmi_pdev[i]->rx_diag_event_work);\n"
                "\t\t\tbuf = qdf_nbuf_queue_remove(\n"
                "\t\t\t\t\t&soc->wmi_pdev[i]->diag_event_queue);\n"
                "\t\t\twhile (buf) {\n"
                "\t\t\t\tqdf_nbuf_free(buf);\n"
                "\t\t\t\tbuf = qdf_nbuf_queue_remove(\n"
                "\t\t\t\t\t&soc->wmi_pdev[i]->diag_event_queue);\n"
                "\t\t\t}\n",
                "\t\t\tqdf_spin_lock_bh(&soc->wmi_pdev[i]->diag_eventq_lock);\n"
                "\t\t\tbuf = qdf_nbuf_queue_remove(\n"
                "\t\t\t\t\t&soc->wmi_pdev[i]->diag_event_queue);\n"
                "\t\t\twhile (buf) {\n"
                "\t\t\t\tqdf_nbuf_free(buf);\n"
                "\t\t\t\tbuf = qdf_nbuf_queue_remove(\n"
                "\t\t\t\t\t&soc->wmi_pdev[i]->diag_event_queue);\n"
                "\t\t\t}\n"
                "\t\t\tqdf_spin_unlock_bh(&soc->wmi_pdev[i]->diag_eventq_lock);\n"
                "\t\t\tqdf_cancel_work(&soc->wmi_pdev[i]->rx_diag_event_work);\n"
                "\t\t\tif (soc->wmi_pdev[i]->wmi_rx_diag_work_queue) {\n"
                "\t\t\t\tqdf_flush_workqueue(0,\n"
                "\t\t\t\t\tsoc->wmi_pdev[i]->wmi_rx_diag_work_queue);\n"
                "\t\t\t\tqdf_destroy_workqueue(0,\n"
                "\t\t\t\t\tsoc->wmi_pdev[i]->wmi_rx_diag_work_queue);\n"
                "\t\t\t\tsoc->wmi_pdev[i]->wmi_rx_diag_work_queue = NULL;\n"
                "\t\t\t}\n",
            ),
        ],
    )

    # [R3-W3-12] wmi/src/wmi_unified_cp_stats_tlv.c: bounds-check TLV walk and TWT stats pointer
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/wmi/src/wmi_unified_cp_stats_tlv.c",
        "/* COS17_R3_WMI_CP_STATS_TLV_FIX */",
        "wmi_unified_cp_stats_tlv.c harden TLV length bounds and NULL check in wmi_stats_handler",
        [
            (
                "\tstruct twt_infra_cp_stats_event *twt_params;\n"
                "\n"
                "\ttwt_params = params->twt_infra_cp_stats +\n"
                "\t\t     params->num_twt_infra_cp_stats;\n",
                "\tstruct twt_infra_cp_stats_event *twt_params;\n"
                "\n"
                "\tif (!params || !params->twt_infra_cp_stats) /* COS17_R3_WMI_CP_STATS_TLV_FIX */\n"
                "\t\treturn;\n"
                "\n"
                "\ttwt_params = params->twt_infra_cp_stats +\n"
                "\t\t     params->num_twt_infra_cp_stats;\n",
            ),
            (
                "\tparam_buf = (WMI_CTRL_PATH_STATS_EVENTID_param_tlvs *)buff;\n"
                "\tif (!param_buf) {\n"
                "\t\twmi_err_rl(\"param_buf is NULL\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\tev = (wmi_ctrl_path_stats_event_fixed_param *)param_buf->fixed_param;\n"
                "\n"
                "\tcurr_tlv_tag = WMITLV_GET_TLVTAG(ev->tlv_header);\n"
                "\tcurr_tlv_len = WMITLV_GET_TLVLEN(ev->tlv_header);\n"
                "\tbuf_ptr = (uint8_t *)param_buf->fixed_param;\n"
                "\twmi_debug(\"Fixed param more %d req_id %d status %d\", ev->more,\n"
                "\t\t  ev->request_id, ev->status);\n"
                "\tparams->request_id = ev->request_id;\n"
                "\tparams->status = ev->status;\n"
                "\n"
                "\t/* buffer should point to next TLV in event */\n"
                "\tbuf_ptr += (curr_tlv_len + WMI_TLV_HDR_SIZE);\n"
                "\tlen -= (curr_tlv_len + WMI_TLV_HDR_SIZE);\n"
                "\n"
                "\tcurr_tlv_tag = WMITLV_GET_TLVTAG(WMITLV_GET_HDR(buf_ptr));\n"
                "\tcurr_tlv_len = WMITLV_GET_TLVLEN(WMITLV_GET_HDR(buf_ptr));\n"
                "\n"
                "\twmi_debug(\"curr_tlv_len %d curr_tlv_tag %d rem_len %d\", len,\n"
                "\t\t  curr_tlv_len, curr_tlv_tag);\n"
                "\n"
                "\twhile ((len >= curr_tlv_len) &&\n"
                "\t       (curr_tlv_tag >= WMITLV_TAG_FIRST_ARRAY_ENUM)) {\n"
                "\t\tif (curr_tlv_tag == WMITLV_TAG_ARRAY_STRUC) {\n"
                "\t\t\t/* Move to next WMITLV_TAG_ARRAY_STRUC */\n"
                "\t\t\tbuf_ptr += WMI_TLV_HDR_SIZE;\n"
                "\t\t\tlen -= WMI_TLV_HDR_SIZE;\n"
                "\t\t\tif (len <= 0)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tcurr_tlv_tag = WMITLV_GET_TLVTAG(WMITLV_GET_HDR(buf_ptr));\n"
                "\t\tcurr_tlv_len = WMITLV_GET_TLVLEN(WMITLV_GET_HDR(buf_ptr));\n"
                "\n"
                "\t\twmi_debug(\"curr_tlv_len %d curr_tlv_tag %d rem_len %d\",\n"
                "\t\t\t  len, curr_tlv_len, curr_tlv_tag);\n"
                "\t\tif (curr_tlv_len) {\n"
                "\t\t\t/* point to the tag inside WMITLV_TAG_ARRAY_STRUC */\n"
                "\t\t\ttag_start_ptr = buf_ptr + WMI_TLV_HDR_SIZE;\n"
                "\t\t\tcurr_tlv_tag = WMITLV_GET_TLVTAG(\n"
                "\t\t\t\t\t\tWMITLV_GET_HDR(tag_start_ptr));\n"
                "\t\t\twmi_stats_extract_tag_struct(curr_tlv_tag,\n"
                "\t\t\t\t\t\t     (void *)tag_start_ptr,\n"
                "\t\t\t\t\t\t     params);\n"
                "\t\t}\n"
                "\t\t/* Move to next tag */\n"
                "\t\tbuf_ptr += curr_tlv_len + WMI_TLV_HDR_SIZE;\n"
                "\t\tlen -= (curr_tlv_len + WMI_TLV_HDR_SIZE);\n"
                "\n"
                "\t\tif (len <= 0)\n"
                "\t\t\tbreak;\n"
                "\t}\n",
                "\tparam_buf = (WMI_CTRL_PATH_STATS_EVENTID_param_tlvs *)buff;\n"
                "\tif (!param_buf || !param_buf->fixed_param ||\n"
                "\t    len < (int32_t)sizeof(*ev)) {\n"
                "\t\twmi_err_rl(\"param_buf is NULL or short\");\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n"
                "\t}\n"
                "\tev = (wmi_ctrl_path_stats_event_fixed_param *)param_buf->fixed_param;\n"
                "\n"
                "\tcurr_tlv_tag = WMITLV_GET_TLVTAG(ev->tlv_header);\n"
                "\tcurr_tlv_len = WMITLV_GET_TLVLEN(ev->tlv_header);\n"
                "\tbuf_ptr = (uint8_t *)param_buf->fixed_param;\n"
                "\twmi_debug(\"Fixed param more %d req_id %d status %d\", ev->more,\n"
                "\t\t  ev->request_id, ev->status);\n"
                "\tparams->request_id = ev->request_id;\n"
                "\tparams->status = ev->status;\n"
                "\n"
                "\tif ((uint32_t)len < WMI_TLV_HDR_SIZE ||\n"
                "\t    curr_tlv_len > (uint32_t)len - WMI_TLV_HDR_SIZE)\n"
                "\t\treturn QDF_STATUS_SUCCESS;\n"
                "\n"
                "\t/* buffer should point to next TLV in event */\n"
                "\tbuf_ptr += (curr_tlv_len + WMI_TLV_HDR_SIZE);\n"
                "\tlen -= (curr_tlv_len + WMI_TLV_HDR_SIZE);\n"
                "\tif (len < (int32_t)WMI_TLV_HDR_SIZE)\n"
                "\t\treturn QDF_STATUS_SUCCESS;\n"
                "\n"
                "\tcurr_tlv_tag = WMITLV_GET_TLVTAG(WMITLV_GET_HDR(buf_ptr));\n"
                "\tcurr_tlv_len = WMITLV_GET_TLVLEN(WMITLV_GET_HDR(buf_ptr));\n"
                "\n"
                "\twmi_debug(\"curr_tlv_len %d curr_tlv_tag %d rem_len %d\", len,\n"
                "\t\t  curr_tlv_len, curr_tlv_tag);\n"
                "\n"
                "\twhile ((len >= (int32_t)WMI_TLV_HDR_SIZE) &&\n"
                "\t       (curr_tlv_len <= (uint32_t)len - WMI_TLV_HDR_SIZE) &&\n"
                "\t       (curr_tlv_tag >= WMITLV_TAG_FIRST_ARRAY_ENUM)) {\n"
                "\t\tif (curr_tlv_tag == WMITLV_TAG_ARRAY_STRUC) {\n"
                "\t\t\t/* Move to next WMITLV_TAG_ARRAY_STRUC */\n"
                "\t\t\tbuf_ptr += WMI_TLV_HDR_SIZE;\n"
                "\t\t\tlen -= WMI_TLV_HDR_SIZE;\n"
                "\t\t\tif (len < (int32_t)WMI_TLV_HDR_SIZE)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tcurr_tlv_tag = WMITLV_GET_TLVTAG(WMITLV_GET_HDR(buf_ptr));\n"
                "\t\tcurr_tlv_len = WMITLV_GET_TLVLEN(WMITLV_GET_HDR(buf_ptr));\n"
                "\t\tif (curr_tlv_len > (uint32_t)len - WMI_TLV_HDR_SIZE)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\twmi_debug(\"curr_tlv_len %d curr_tlv_tag %d rem_len %d\",\n"
                "\t\t\t  len, curr_tlv_len, curr_tlv_tag);\n"
                "\t\tif (curr_tlv_len >= WMI_TLV_HDR_SIZE) {\n"
                "\t\t\t/* point to the tag inside WMITLV_TAG_ARRAY_STRUC */\n"
                "\t\t\ttag_start_ptr = buf_ptr + WMI_TLV_HDR_SIZE;\n"
                "\t\t\tcurr_tlv_tag = WMITLV_GET_TLVTAG(\n"
                "\t\t\t\t\t\tWMITLV_GET_HDR(tag_start_ptr));\n"
                "\t\t\twmi_stats_extract_tag_struct(curr_tlv_tag,\n"
                "\t\t\t\t\t\t     (void *)tag_start_ptr,\n"
                "\t\t\t\t\t\t     params);\n"
                "\t\t}\n"
                "\t\t/* Move to next tag */\n"
                "\t\tbuf_ptr += curr_tlv_len + WMI_TLV_HDR_SIZE;\n"
                "\t\tlen -= (curr_tlv_len + WMI_TLV_HDR_SIZE);\n"
                "\n"
                "\t\tif (len < (int32_t)WMI_TLV_HDR_SIZE)\n"
                "\t\t\tbreak;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W3-13] wmi/src/wmi_unified_tlv.c: bounds-check idx < param_buf->num_roam_trigger_reason
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/wmi/src/wmi_unified_tlv.c",
        "/* COS17_R3_WMI_ROAM_TRIG_BOUNDS_FIX */",
        "wmi_unified_tlv.c bounds-check idx against num_roam_trigger_reason",
        [
            (
                "\tparam_buf = (WMI_ROAM_STATS_EVENTID_param_tlvs *)evt_buf;\n"
                "\tif (!param_buf || !param_buf->roam_trigger_reason)\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n",
                "\tparam_buf = (WMI_ROAM_STATS_EVENTID_param_tlvs *)evt_buf;\n"
                "\tif (!param_buf || !param_buf->roam_trigger_reason || /* COS17_R3_WMI_ROAM_TRIG_BOUNDS_FIX */\n"
                "\t    idx >= param_buf->num_roam_trigger_reason)\n"
                "\t\treturn QDF_STATUS_E_FAILURE;\n",
            ),
        ],
    )

    # [R3-W3-14] wmi/src/wmi_unified_vdev_tlv.c: bounds-check tbttoffset_list & tbtt_offset_info
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/wmi/src/wmi_unified_vdev_tlv.c",
        "/* COS17_R3_WMI_VDEV_TBTT_BOUNDS_FIX */",
        "wmi_unified_vdev_tlv.c validate tbttoffset_list and tbtt_offset_info array bounds",
        [
            (
                "\tif (tbtt_param->vdev_id == WLAN_INVALID_VDEV_ID)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\ttbtt_param->tbttoffset =\n"
                "\t\tparam_buf->tbttoffset_list[tbtt_param->vdev_id];\n"
                "\tif (param_buf->tbtt_qtime_low_us_list)\n"
                "\t\ttbtt_param->vdev_tbtt_qtime_lo =\n"
                "\t\t    param_buf->tbtt_qtime_low_us_list[tbtt_param->vdev_id];\n"
                "\tif (param_buf->tbtt_qtime_high_us_list)\n"
                "\t\ttbtt_param->vdev_tbtt_qtime_hi =\n"
                "\t\t    param_buf->tbtt_qtime_high_us_list[tbtt_param->vdev_id];\n",
                "\tif (tbtt_param->vdev_id == WLAN_INVALID_VDEV_ID || /* COS17_R3_WMI_VDEV_TBTT_BOUNDS_FIX */\n"
                "\t    !param_buf->tbttoffset_list ||\n"
                "\t    tbtt_param->vdev_id >= param_buf->num_tbttoffset_list)\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\ttbtt_param->tbttoffset =\n"
                "\t\tparam_buf->tbttoffset_list[tbtt_param->vdev_id];\n"
                "\tif (param_buf->tbtt_qtime_low_us_list &&\n"
                "\t    tbtt_param->vdev_id < param_buf->num_tbtt_qtime_low_us_list)\n"
                "\t\ttbtt_param->vdev_tbtt_qtime_lo =\n"
                "\t\t    param_buf->tbtt_qtime_low_us_list[tbtt_param->vdev_id];\n"
                "\tif (param_buf->tbtt_qtime_high_us_list &&\n"
                "\t    tbtt_param->vdev_id < param_buf->num_tbtt_qtime_high_us_list)\n"
                "\t\ttbtt_param->vdev_tbtt_qtime_hi =\n"
                "\t\t    param_buf->tbtt_qtime_high_us_list[tbtt_param->vdev_id];\n",
            ),
            (
                "\tif (!param_buf) {\n"
                "\t\twmi_err(\"Invalid tbtt update event buffer\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\ttbtt_offset_info = &param_buf->tbtt_offset_info[idx];\n",
                "\tif (!param_buf || !param_buf->tbtt_offset_info ||\n"
                "\t    idx >= param_buf->num_tbtt_offset_info) {\n"
                "\t\twmi_err(\"Invalid tbtt update event buffer\");\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t}\n"
                "\ttbtt_offset_info = &param_buf->tbtt_offset_info[idx];\n",
            ),
        ],
    )

    # [R3-W3-15] wmi/src/wmi_tlv_helper.c: require curr_tlv_len >= WMI_TLV_HDR_SIZE before WMITLV_GET_HDR
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/wmi/src/wmi_tlv_helper.c",
        "/* COS17_R3_WMI_TLV_ARRAY_HDR_FIX */",
        "wmi_tlv_helper.c guard short WMITLV_TAG_ARRAY_STRUC < WMI_TLV_HDR_SIZE",
        [
            (
                "\t\t\t\tif (curr_tlv_len != 0) {\n"
                "\t\t\t\t\tin_tlv_len =\n"
                "\t\t\t\t\t\tWMITLV_GET_TLVLEN(WMITLV_GET_HDR\n"
                "\t\t\t\t\t\t\t\t\t  (buf_ptr));\n",
                "\t\t\t\tif (curr_tlv_len != 0) { /* COS17_R3_WMI_TLV_ARRAY_HDR_FIX */\n"
                "\t\t\t\t\tif (curr_tlv_len < WMI_TLV_HDR_SIZE) {\n"
                "\t\t\t\t\t\twmi_tlv_print_error(\"%s: Truncated array tlv_len=%u\",\n"
                "\t\t\t\t\t\t\t\t    __func__, curr_tlv_len);\n"
                "\t\t\t\t\t\tgoto Error_wmitlv_check_and_pad_tlvs;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tin_tlv_len =\n"
                "\t\t\t\t\t\tWMITLV_GET_TLVLEN(WMITLV_GET_HDR\n"
                "\t\t\t\t\t\t\t\t\t  (buf_ptr));\n",
            ),
        ],
    )

    # =========================================================================
    # 3. DATA PATH (dp/wifi3.0/)
    # =========================================================================

    # [R3-W3-16] dp/wifi3.0/dp_tx_desc.c: fix count++ / tx_ext_desc[count] in both error-unwind loops
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_tx_desc.c",
        "/* COS17_R3_DP_TX_EXT_UNWIND_FIX */",
        "dp_tx_desc.c fix infinite OOB unwind loops in dp_tx_ext_desc_pool_alloc",
        [
            (
                "free_ext_desc_page:\n"
                "\tfor (count = 0; count < pool_id; pool_id++) {\n"
                "\t\tdp_tx_ext_desc_pool = &((soc)->tx_ext_desc[pool_id]);\n"
                "\t\tdp_desc_multi_pages_mem_free(\n"
                "\t\t\t\t\tsoc, DP_TX_EXT_DESC_LINK_TYPE,\n"
                "\t\t\t\t\t&dp_tx_ext_desc_pool->desc_link_pages,\n"
                "\t\t\t\t\t0, true);\n"
                "\t}\n"
                "\tpool_id = num_pool;\n"
                "\n"
                "fail_exit:\n"
                "\tfor (count = 0; count < pool_id; pool_id++) {\n"
                "\t\tdp_tx_ext_desc_pool = &((soc)->tx_ext_desc[pool_id]);\n",
                "free_ext_desc_page: /* COS17_R3_DP_TX_EXT_UNWIND_FIX */\n"
                "\tfor (count = 0; count < pool_id; count++) {\n"
                "\t\tdp_tx_ext_desc_pool = &((soc)->tx_ext_desc[count]);\n"
                "\t\tdp_desc_multi_pages_mem_free(\n"
                "\t\t\t\t\tsoc, DP_TX_EXT_DESC_LINK_TYPE,\n"
                "\t\t\t\t\t&dp_tx_ext_desc_pool->desc_link_pages,\n"
                "\t\t\t\t\t0, true);\n"
                "\t}\n"
                "\tpool_id = num_pool;\n"
                "\n"
                "fail_exit:\n"
                "\tfor (count = 0; count < pool_id; count++) {\n"
                "\t\tdp_tx_ext_desc_pool = &((soc)->tx_ext_desc[count]);\n",
            ),
        ],
    )

    # [R3-W3-17] dp/wifi3.0/dp_stats.c:
    # - Convert ALL 123 accumulating qdf_snprint() calls to qdf_scnprintf() to eliminate heap/stack overflows.
    # - Widen uint8_t i -> uint32_t i in dp_print_stats_string_tlv & dp_print_sfm_client_user_tlv_v.
    # - Widen uint8_t index -> uint32_t index in dp_print_soc_rx_stats.
    # - Clamp copy length to qdf_min(size, size_expected) in dp_htt_stats_copy_tag().
    def _patch_dp_stats(txt: str) -> str:
        marker = "/* COS17_R3_DP_STATS_ALL_SCNPRINTF_FIX */"
        if marker in txt:
            return txt
        pairs = [
            (
                "static inline void dp_print_stats_string_tlv(uint32_t *tag_buf)\n"
                "{\n"
                "\thtt_stats_string_tlv *dp_stats_buf =\n"
                "\t\t(htt_stats_string_tlv *)tag_buf;\n"
                "\tuint8_t i;\n",
                "static inline void dp_print_stats_string_tlv(uint32_t *tag_buf)\n"
                "{ /* COS17_R3_DP_STATS_ALL_SCNPRINTF_FIX */\n"
                "\thtt_stats_string_tlv *dp_stats_buf =\n"
                "\t\t(htt_stats_string_tlv *)tag_buf;\n"
                "\tuint32_t i;\n",
            ),
            (
                "static inline void dp_print_sfm_client_user_tlv_v(uint32_t *tag_buf)\n"
                "{\n"
                "\thtt_sfm_client_user_tlv_v *dp_stats_buf =\n"
                "\t\t(htt_sfm_client_user_tlv_v *)tag_buf;\n"
                "\tuint8_t i;\n",
                "static inline void dp_print_sfm_client_user_tlv_v(uint32_t *tag_buf)\n"
                "{\n"
                "\thtt_sfm_client_user_tlv_v *dp_stats_buf =\n"
                "\t\t(htt_sfm_client_user_tlv_v *)tag_buf;\n"
                "\tuint32_t i;\n",
            ),
            (
                "\tif (dest_ptr)\n"
                "\t\tqdf_mem_copy(dest_ptr, tag_buf, size_expected);\n",
                "\tif (dest_ptr)\n"
                "\t\tqdf_mem_copy(dest_ptr, tag_buf, qdf_min(size, size_expected));\n",
            ),
            (
                "\tchar reo_error[DP_REO_ERR_LENGTH];\n"
                "\tchar rxdma_error[DP_RXDMA_ERR_LENGTH];\n"
                "\tuint8_t index = 0;\n",
                "\tchar reo_error[DP_REO_ERR_LENGTH];\n"
                "\tchar rxdma_error[DP_RXDMA_ERR_LENGTH];\n"
                "\tuint32_t index = 0;\n",
            ),
        ]
        for idx, (old, new) in enumerate(pairs, 1):
            cnt = txt.count(old)
            assert cnt == 1, f"dp_stats.c pair {idx} count={cnt}"
            txt = txt.replace(old, new, 1)
        assert txt.count("qdf_snprint(") >= 100, "Expected >=100 qdf_snprint sites in dp_stats.c"
        txt = txt.replace("qdf_snprint(", "qdf_scnprintf(")
        return txt

    import os
    dp_stats_path = os.path.join(kroot, f"{base}/dp/wifi3.0/dp_stats.c")
    if os.path.exists(dp_stats_path):
        patch_file(
            dp_stats_path,
            "dp_stats.c convert all 123 qdf_snprint sites to qdf_scnprintf and fix loop/copy bounds",
            _patch_dp_stats,
        )

    # [R3-W3-18] dp/wifi3.0/dp_htt.c:
    # - dp_process_htt_stat_msg(): validate nbuf len, pdev_id < MAX_PDEV_CNT && pdev != NULL,
    #   break out of split-TLV Case 2/3 after consuming msg_remain_len, and free tlv_buf_head on error.
    # - dp_htt_bkp_event_alert(): check pdev != NULL and ring_id < DP_BKP_MAX_RINGS (ARRAY_SIZE(umac_ttt)).
    # - dp_htt_t2h_msg_handler(): validate peer_id < dpsoc->max_peers before peer_id_to_obj_map[peer_id].
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_htt.c",
        "/* COS17_R3_DP_HTT_FIX */",
        "dp_htt.c fix split-TLV infinite loop, pdev_id/ring_id/peer_id OOB, and tlv_buf_head leak",
        [
            (
                "\t\tmsg_word = (uint32_t *) qdf_nbuf_data(htt_msg);\n"
                "\t\tcookie_val = *(msg_word + 1);\n",
                "\t\tif (qdf_nbuf_len(htt_msg) < 4 * sizeof(uint32_t)) { /* COS17_R3_DP_HTT_FIX */\n"
                "\t\t\tqdf_nbuf_free(htt_msg);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tmsg_word = (uint32_t *) qdf_nbuf_data(htt_msg);\n"
                "\t\tcookie_val = *(msg_word + 1);\n",
            ),
            (
                "\t\tpdev_id = *(msg_word + 2) & HTT_PID_BIT_MASK;\n"
                "\t\tpdev = soc->pdev_list[pdev_id];\n",
                "\t\tpdev_id = *(msg_word + 2) & HTT_PID_BIT_MASK;\n"
                "\t\tif (pdev_id >= MAX_PDEV_CNT || !soc->pdev_list[pdev_id]) {\n"
                "\t\t\tqdf_nbuf_free(htt_msg);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tpdev = soc->pdev_list[pdev_id];\n",
            ),
            (
                "\t\tmsg_remain_len = qdf_min(htt_stats->msg_len,\n"
                "\t\t\t\t(uint32_t) DP_EXT_MSG_LENGTH);\n",
                "\t\tmsg_remain_len = qdf_min(htt_stats->msg_len,\n"
                "\t\t\t\t(uint32_t) DP_EXT_MSG_LENGTH);\n"
                "\t\tmsg_remain_len = qdf_min(msg_remain_len,\n"
                "\t\t\t\t(uint32_t)(qdf_nbuf_len(htt_msg) - 4 * sizeof(uint32_t)));\n",
            ),
            (
                "\t\t\t\tqdf_mem_copy(tlv_buf_tail, (uint8_t *)msg_word,\n"
                "\t\t\t\t\t\tmsg_remain_len);\n"
                "\t\t\t\ttlv_remain_len -= msg_remain_len;\n"
                "\t\t\t\ttlv_buf_tail += msg_remain_len;\n"
                "\t\t\t}\n",
                "\t\t\t\tqdf_mem_copy(tlv_buf_tail, (uint8_t *)msg_word,\n"
                "\t\t\t\t\t\tmsg_remain_len);\n"
                "\t\t\t\ttlv_remain_len -= msg_remain_len;\n"
                "\t\t\t\ttlv_buf_tail += msg_remain_len;\n"
                "\t\t\t\tmsg_remain_len = 0;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n",
            ),
            (
                "error:\n"
                "\tqdf_nbuf_free(htt_msg);\n",
                "error:\n"
                "\tif (tlv_buf_head) {\n"
                "\t\tqdf_mem_free(tlv_buf_head);\n"
                "\t\ttlv_buf_head = NULL;\n"
                "\t\ttlv_buf_tail = NULL;\n"
                "\t}\n"
                "\tqdf_nbuf_free(htt_msg);\n",
            ),
            (
                "\tpdev = (struct dp_pdev *)dpsoc->pdev_list[pdev_id];\n"
                "\tring_id = HTT_T2H_RX_BKPRESSURE_RINGID_GET(*msg_word);\n"
                "\thp_idx = HTT_T2H_RX_BKPRESSURE_HEAD_IDX_GET(*(msg_word + 1));\n"
                "\ttp_idx = HTT_T2H_RX_BKPRESSURE_TAIL_IDX_GET(*(msg_word + 1));\n"
                "\tbkp_time = HTT_T2H_RX_BKPRESSURE_TIME_MS_GET(*(msg_word + 2));\n"
                "\tradio_tt = &soc->pdevid_tt[pdev_id];\n"
                "\n"
                "\tswitch (ring_type) {\n"
                "\tcase HTT_SW_RING_TYPE_UMAC:\n"
                "\t\tif (!time_allow_print(radio_tt->umac_ttt, ring_id))\n"
                "\t\t\treturn;\n"
                "\t\tdp_htt_alert_print(msg_type, pdev_id, ring_id, hp_idx, tp_idx,\n"
                "\t\t\t\t   bkp_time, \"HTT_SW_RING_TYPE_UMAC\");\n"
                "\tbreak;\n"
                "\tcase HTT_SW_RING_TYPE_LMAC:\n"
                "\t\tif (!time_allow_print(radio_tt->lmac_ttt, ring_id))\n",
                "\tpdev = (struct dp_pdev *)dpsoc->pdev_list[pdev_id];\n"
                "\tif (!pdev)\n"
                "\t\treturn;\n"
                "\tring_id = HTT_T2H_RX_BKPRESSURE_RINGID_GET(*msg_word);\n"
                "\thp_idx = HTT_T2H_RX_BKPRESSURE_HEAD_IDX_GET(*(msg_word + 1));\n"
                "\ttp_idx = HTT_T2H_RX_BKPRESSURE_TAIL_IDX_GET(*(msg_word + 1));\n"
                "\tbkp_time = HTT_T2H_RX_BKPRESSURE_TIME_MS_GET(*(msg_word + 2));\n"
                "\tradio_tt = &soc->pdevid_tt[pdev_id];\n"
                "\n"
                "\tswitch (ring_type) {\n"
                "\tcase HTT_SW_RING_TYPE_UMAC:\n"
                "\t\tif (ring_id >= HTT_SW_UMAC_RING_IDX_MAX ||\n"
                "\t\t    !time_allow_print(radio_tt->umac_ttt, ring_id))\n"
                "\t\t\treturn;\n"
                "\t\tdp_htt_alert_print(msg_type, pdev_id, ring_id, hp_idx, tp_idx,\n"
                "\t\t\t\t   bkp_time, \"HTT_SW_RING_TYPE_UMAC\");\n"
                "\tbreak;\n"
                "\tcase HTT_SW_RING_TYPE_LMAC:\n"
                "\t\tif (ring_id >= HTT_SW_UMAC_RING_IDX_MAX ||\n"
                "\t\t    !time_allow_print(radio_tt->lmac_ttt, ring_id))\n",
            ),
            (
                "\t\t\tis_wds = !!(dpsoc->peer_id_to_obj_map[peer_id]);\n",
                "\t\t\tif (peer_id >= dpsoc->max_peers)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tis_wds = !!(dpsoc->peer_id_to_obj_map[peer_id]);\n",
            ),
        ],
    )

    # [R3-W3-19] dp/wifi3.0/dp_rx_mon_status.c:
    # - dp_rx_mon_status_buffers_replenish(): fix off-by-one while (count < num_req_buffers && *desc_list).
    # - dp_rx_mon_populate_cfr_ppdu_info(): guard peer->vdev and call dp_peer_unref_delete(peer).
    # - Fix qdf_mem_zero(pdev->msdu_list, sizeof(pdev->msdu_list)).
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_rx_mon_status.c",
        "/* COS17_R3_DP_MON_STATUS_FIX */",
        "dp_rx_mon_status.c fix replenish off-by-one NULL deref, CFR peer ref leak, and msdu_list zero size",
        [
            (
                "\tcdp_rx_ppdu->peer_id = peer->peer_id;\n"
                "\tcdp_rx_ppdu->vdev_id = peer->vdev->vdev_id;\n"
                "\tcdp_rx_ppdu->num_users = ppdu_info->com_info.num_users;\n"
                "}\n",
                "\tcdp_rx_ppdu->peer_id = peer->peer_id; /* COS17_R3_DP_MON_STATUS_FIX */\n"
                "\tif (peer->vdev) {\n"
                "\t\tcdp_rx_ppdu->vdev_id = peer->vdev->vdev_id;\n"
                "\t\tcdp_rx_ppdu->num_users = ppdu_info->com_info.num_users;\n"
                "\t} else {\n"
                "\t\tcdp_rx_ppdu->num_users = 0;\n"
                "\t}\n"
                "\tdp_peer_unref_delete(peer, DP_MOD_ID_RX_PPDU_STATS);\n"
                "}\n",
            ),
            (
                "\tqdf_mem_zero(pdev->msdu_list, sizeof(pdev->msdu_list[MAX_MU_USERS]));\n",
                "\tqdf_mem_zero(pdev->msdu_list, sizeof(pdev->msdu_list));\n",
            ),
            (
                "\twhile (count <= num_req_buffers) {\n",
                "\twhile (count < num_req_buffers && *desc_list) {\n",
            ),
        ],
    )

    # [R3-W3-20] dp/wifi3.0/dp_rx_mon_dest.c: free mon_mpdu on post-restitch error paths
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_rx_mon_dest.c",
        "/* COS17_R3_DP_MON_DEST_LEAK_FIX */",
        "dp_rx_mon_dest.c free mon_mpdu instead of stale head_msdu on post-restitch failure",
        [
            (
                "\t\tif (!qdf_nbuf_update_radiotap(&pdev->ppdu_info.rx_status,\n"
                "\t\t\t\t\t      mon_mpdu,\n"
                "\t\t\t\t\t      qdf_nbuf_headroom(mon_mpdu))) {\n"
                "\t\t\tDP_STATS_INC(pdev, dropped.mon_radiotap_update_err, 1);\n"
                "\t\t\tgoto mon_deliver_fail;\n"
                "\t\t}\n",
                "\t\tif (!qdf_nbuf_update_radiotap(&pdev->ppdu_info.rx_status,\n"
                "\t\t\t\t\t      mon_mpdu,\n"
                "\t\t\t\t\t      qdf_nbuf_headroom(mon_mpdu))) { /* COS17_R3_DP_MON_DEST_LEAK_FIX */\n"
                "\t\t\tDP_STATS_INC(pdev, dropped.mon_radiotap_update_err, 1);\n"
                "\t\t\tqdf_nbuf_free(mon_mpdu);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n",
            ),
            (
                "\t\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_DEBUG,\n"
                "\t\t\t  \"[%s][%d] mon_mpdu=%pK monitor_vdev %pK osif_vdev %pK\"\n"
                "\t\t\t  , __func__, __LINE__, mon_mpdu, pdev->monitor_vdev,\n"
                "\t\t\t  (pdev->monitor_vdev ? pdev->monitor_vdev->osif_vdev\n"
                "\t\t\t   : NULL));\n"
                "\t\tgoto mon_deliver_fail;\n",
                "\t\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_DEBUG,\n"
                "\t\t\t  \"[%s][%d] mon_mpdu=%pK monitor_vdev %pK osif_vdev %pK\"\n"
                "\t\t\t  , __func__, __LINE__, mon_mpdu, pdev->monitor_vdev,\n"
                "\t\t\t  (pdev->monitor_vdev ? pdev->monitor_vdev->osif_vdev\n"
                "\t\t\t   : NULL));\n"
                "\t\tif (mon_mpdu) {\n"
                "\t\t\tqdf_nbuf_free(mon_mpdu);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t\tgoto mon_deliver_fail;\n",
            ),
        ],
    )

    # [R3-W3-21] dp/wifi3.0/dp_rx_defrag.c:
    # - dp_rx_defrag_waitlist_flush(): take peer ref under defrag_lock BEFORE moving rx_reorder to temp_list.
    # - dp_rx_defrag_store_fragment(): unlink frag before discard_frag on ring_desc save failure;
    #   unlock rx_tid->tid_lock BEFORE dp_peer_unref_delete(); keep tid_lock held across head/tail clear & cleanup.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_rx_defrag.c",
        "/* COS17_R3_DP_RX_DEFRAG_FIX */",
        "dp_rx_defrag.c fix waitlist_flush peer UAF, store_fragment dangling frag, unlock-after-unref, and cleanup race",
        [
            (
                "\t\tTAILQ_REMOVE(&soc->rx.defrag.waitlist, rx_reorder,\n"
                "\t\t\t     defrag_waitlist_elem);\n"
                "\t\tDP_STATS_DEC(soc, rx.rx_frag_wait, 1);\n"
                "\n"
                "\t\t/* Move to temp list and clean-up later */\n"
                "\t\tTAILQ_INSERT_TAIL(&temp_list, rx_reorder,\n"
                "\t\t\t\t  defrag_waitlist_elem);\n"
                "\t}\n"
                "\tif (rx_reorder) {\n"
                "\t\tsoc->rx.defrag.next_flush_ms =\n"
                "\t\t\trx_reorder->defrag_timeout_ms;\n"
                "\t} else {\n"
                "\t\tsoc->rx.defrag.next_flush_ms =\n"
                "\t\t\tnow_ms + soc->rx.defrag.timeout_ms;\n"
                "\t}\n"
                "\n"
                "\tqdf_spin_unlock_bh(&soc->rx.defrag.defrag_lock);\n"
                "\n"
                "\tTAILQ_FOREACH_SAFE(rx_reorder, &temp_list,\n"
                "\t\t\t   defrag_waitlist_elem, tmp) {\n"
                "\t\tstruct dp_peer *peer, *temp_peer = NULL;\n"
                "\n"
                "\t\tqdf_spin_lock_bh(&rx_reorder->tid_lock);\n"
                "\t\tTAILQ_REMOVE(&temp_list, rx_reorder,\n"
                "\t\t\t     defrag_waitlist_elem);\n"
                "\t\t/* get address of current peer */\n"
                "\t\tpeer =\n"
                "\t\t\tcontainer_of(rx_reorder, struct dp_peer,\n"
                "\t\t\t\t     rx_tid[rx_reorder->tid]);\n"
                "\t\tqdf_spin_unlock_bh(&rx_reorder->tid_lock);\n"
                "\n"
                "\t\ttemp_peer = dp_peer_get_ref_by_id(soc, peer->peer_id,\n"
                "\t\t\t\t\t\t  DP_MOD_ID_RX_ERR);\n"
                "\t\tif (temp_peer == peer) {\n"
                "\t\t\tqdf_spin_lock_bh(&rx_reorder->tid_lock);\n"
                "\t\t\tdp_rx_reorder_flush_frag(peer, rx_reorder->tid);\n"
                "\t\t\tqdf_spin_unlock_bh(&rx_reorder->tid_lock);\n"
                "\t\t}\n"
                "\n"
                "\t\tif (temp_peer)\n"
                "\t\t\tdp_peer_unref_delete(temp_peer, DP_MOD_ID_RX_ERR);\n"
                "\n"
                "\t}\n",
                "\t\tTAILQ_REMOVE(&soc->rx.defrag.waitlist, rx_reorder, /* COS17_R3_DP_RX_DEFRAG_FIX */\n"
                "\t\t\t     defrag_waitlist_elem);\n"
                "\t\tDP_STATS_DEC(soc, rx.rx_frag_wait, 1);\n"
                "\n"
                "\t\t/* Acquire peer ref under defrag_lock before moving to temp_list */\n"
                "\t\tif (dp_peer_get_ref(soc,\n"
                "\t\t\t\t    container_of(rx_reorder, struct dp_peer,\n"
                "\t\t\t\t\t\t rx_tid[tid]),\n"
                "\t\t\t\t    DP_MOD_ID_RX_ERR) == QDF_STATUS_SUCCESS) {\n"
                "\t\t\tTAILQ_INSERT_TAIL(&temp_list, rx_reorder,\n"
                "\t\t\t\t\t  defrag_waitlist_elem);\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (rx_reorder) {\n"
                "\t\tsoc->rx.defrag.next_flush_ms =\n"
                "\t\t\trx_reorder->defrag_timeout_ms;\n"
                "\t} else {\n"
                "\t\tsoc->rx.defrag.next_flush_ms =\n"
                "\t\t\tnow_ms + soc->rx.defrag.timeout_ms;\n"
                "\t}\n"
                "\n"
                "\tqdf_spin_unlock_bh(&soc->rx.defrag.defrag_lock);\n"
                "\n"
                "\tTAILQ_FOREACH_SAFE(rx_reorder, &temp_list,\n"
                "\t\t\t   defrag_waitlist_elem, tmp) {\n"
                "\t\tstruct dp_peer *peer;\n"
                "\n"
                "\t\tTAILQ_REMOVE(&temp_list, rx_reorder,\n"
                "\t\t\t     defrag_waitlist_elem);\n"
                "\t\tpeer = container_of(rx_reorder, struct dp_peer,\n"
                "\t\t\t\t    rx_tid[rx_reorder->tid]);\n"
                "\t\tqdf_spin_lock_bh(&rx_reorder->tid_lock);\n"
                "\t\tdp_rx_reorder_flush_frag(peer, rx_reorder->tid);\n"
                "\t\tqdf_spin_unlock_bh(&rx_reorder->tid_lock);\n"
                "\t\tdp_peer_unref_delete(peer, DP_MOD_ID_RX_ERR);\n"
                "\t}\n",
            ),
            (
                "\t\tif (status != QDF_STATUS_SUCCESS) {\n"
                "\t\t\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_ERROR,\n"
                "\t\t\t\t\"%s: Unable to store ring desc !\", __func__);\n"
                "\t\t\tqdf_spin_unlock_bh(&rx_tid->tid_lock);\n"
                "\t\t\tgoto discard_frag;\n"
                "\t\t}\n",
                "\t\tif (status != QDF_STATUS_SUCCESS) {\n"
                "\t\t\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_ERROR,\n"
                "\t\t\t\t\"%s: Unable to store ring desc !\", __func__);\n"
                "\t\t\trx_reorder_array_elem->head = qdf_nbuf_next(frag);\n"
                "\t\t\tif (!rx_reorder_array_elem->head)\n"
                "\t\t\t\trx_reorder_array_elem->tail = NULL;\n"
                "\t\t\tqdf_nbuf_set_next(frag, NULL);\n"
                "\t\t\tqdf_spin_unlock_bh(&rx_tid->tid_lock);\n"
                "\t\t\tgoto discard_frag;\n"
                "\t\t}\n",
            ),
            (
                "\t\tdp_rx_defrag_waitlist_add(peer, tid);\n"
                "\t\tdp_peer_unref_delete(peer, DP_MOD_ID_RX_ERR);\n"
                "\t\tqdf_spin_unlock_bh(&rx_tid->tid_lock);\n",
                "\t\tdp_rx_defrag_waitlist_add(peer, tid);\n"
                "\t\tqdf_spin_unlock_bh(&rx_tid->tid_lock);\n"
                "\t\tdp_peer_unref_delete(peer, DP_MOD_ID_RX_ERR);\n",
            ),
            (
                "\t/* Re-inject the fragments back to REO for further processing */\n"
                "\tstatus = dp_rx_defrag_reo_reinject(peer, tid,\n"
                "\t\t\trx_reorder_array_elem->head);\n"
                "\tqdf_spin_unlock_bh(&rx_tid->tid_lock);\n"
                "\tif (QDF_IS_STATUS_SUCCESS(status)) {\n"
                "\t\trx_reorder_array_elem->head = NULL;\n"
                "\t\trx_reorder_array_elem->tail = NULL;\n"
                "\t\tQDF_TRACE(QDF_MODULE_ID_TXRX, QDF_TRACE_LEVEL_DEBUG,\n"
                "\t\t\t  \"Fragmented sequence successfully reinjected\");\n"
                "\t} else {\n"
                "\t\tQDF_TRACE(QDF_MODULE_ID_TXRX, QDF_TRACE_LEVEL_ERROR,\n"
                "\t\t\"Fragmented sequence reinjection failed\");\n"
                "\t\tdp_rx_return_head_frag_desc(peer, tid);\n"
                "\t}\n"
                "\n"
                "\tdp_rx_defrag_cleanup(peer, tid);\n",
                "\t/* Re-inject the fragments back to REO for further processing */\n"
                "\tstatus = dp_rx_defrag_reo_reinject(peer, tid,\n"
                "\t\t\trx_reorder_array_elem->head);\n"
                "\tif (QDF_IS_STATUS_SUCCESS(status)) {\n"
                "\t\trx_reorder_array_elem->head = NULL;\n"
                "\t\trx_reorder_array_elem->tail = NULL;\n"
                "\t\tQDF_TRACE(QDF_MODULE_ID_TXRX, QDF_TRACE_LEVEL_DEBUG,\n"
                "\t\t\t  \"Fragmented sequence successfully reinjected\");\n"
                "\t} else {\n"
                "\t\tQDF_TRACE(QDF_MODULE_ID_TXRX, QDF_TRACE_LEVEL_ERROR,\n"
                "\t\t\"Fragmented sequence reinjection failed\");\n"
                "\t\tdp_rx_return_head_frag_desc(peer, tid);\n"
                "\t}\n"
                "\n"
                "\tdp_rx_defrag_cleanup(peer, tid);\n"
                "\tqdf_spin_unlock_bh(&rx_tid->tid_lock);\n",
            ),
        ],
    )

    # [R3-W3-22] dp/wifi3.0/dp_rx_err.c:
    # - dp_rx_process_mic_error(): validate tid < DP_MAX_TIDS and hold rx_tid->tid_lock around dp_rx_defrag_add_last_frag().
    # - dp_rx_wbm_err_process(): add continue after !rx_desc->in_use assert, and bounds-check reo_err_code < HAL_REO_ERR_MAX.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_rx_err.c",
        "/* COS17_R3_DP_RX_ERR_FIX */",
        "dp_rx_err.c lock tid_lock in mic_error defrag, continue on dup rx_desc, and guard reo_err_code",
        [
            (
                "\t\t\tstatus = dp_rx_defrag_add_last_frag(soc, peer,\n"
                "\t\t\t\t\t\t\t    tid, rx_seq, nbuf);\n",
                "\t\t\tif (tid >= DP_MAX_TIDS) /* COS17_R3_DP_RX_ERR_FIX */\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\tqdf_spin_lock_bh(&peer->rx_tid[tid].tid_lock);\n"
                "\t\t\tstatus = dp_rx_defrag_add_last_frag(soc, peer,\n"
                "\t\t\t\t\t\t\t    tid, rx_seq, nbuf);\n"
                "\t\t\tqdf_spin_unlock_bh(&peer->rx_tid[tid].tid_lock);\n",
            ),
            (
                "\t\tif (qdf_unlikely(!rx_desc->in_use)) {\n"
                "\t\t\tDP_STATS_INC(soc, rx.err.hal_wbm_rel_dup, 1);\n"
                "\t\t\tdp_rx_dump_info_and_assert(soc, hal_ring_hdl,\n"
                "\t\t\t\t\t\t   ring_desc, rx_desc);\n"
                "\t\t}\n",
                "\t\tif (qdf_unlikely(!rx_desc->in_use)) {\n"
                "\t\t\tDP_STATS_INC(soc, rx.err.hal_wbm_rel_dup, 1);\n"
                "\t\t\tdp_rx_dump_info_and_assert(soc, hal_ring_hdl,\n"
                "\t\t\t\t\t\t   ring_desc, rx_desc);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\t\tDP_STATS_INC(soc,\n"
                "\t\t\t\t\trx.err.reo_error\n"
                "\t\t\t\t\t[wbm_err_info.reo_err_code], 1);\n",
                "\t\t\t\tif (wbm_err_info.reo_err_code < HAL_REO_ERR_MAX)\n"
                "\t\t\t\t\tDP_STATS_INC(soc,\n"
                "\t\t\t\t\t\trx.err.reo_error\n"
                "\t\t\t\t\t\t[wbm_err_info.reo_err_code], 1);\n",
            ),
        ],
    )

    # [R3-W3-23] dp/wifi3.0/dp_rx.c:
    # - __dp_rx_buffers_replenish(): break instead of infinite tight loop on QDF_STATUS_E_FAULT.
    # - dp_rx_intrabss_fwd(): read da_peer isolation BEFORE dp_peer_unref_delete(); free unshared nbuf on TX fail.
    # - dp_rx_sg_create(): guard !nbuf in do-while loop.
    # - dp_rx_deliver_to_stack(): guard if (peer) before DP_STATS_DEC when !vdev->osif_rx.
    # - is_sa_da_idx_valid(): fix off-by-one > -> >= max_ast_idx.
    # - dp_rx_process(): reset tid = CDP_MAX_DATA_TIDS - 1 on invalid chfrag_start tid.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_rx.c",
        "/* COS17_R3_DP_RX_FIX */",
        "dp_rx.c fix intrabss da_peer UAF & unshare double-free, sa/da_idx OOB, invalid tid OOB, and replenish loop",
        [
            (
                "\t\tif (qdf_unlikely(QDF_IS_STATUS_ERROR(ret))) {\n"
                "\t\t\tif (qdf_unlikely(ret  == QDF_STATUS_E_FAULT))\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tif (qdf_unlikely(QDF_IS_STATUS_ERROR(ret))) { /* COS17_R3_DP_RX_FIX */\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\t\tis_da_bss_peer = da_peer->bss_peer;\n"
                "\t\tdp_peer_unref_delete(da_peer, DP_MOD_ID_RX);\n"
                "\n"
                "\t\tif (!is_da_bss_peer) {\n"
                "\t\t\tlen = QDF_NBUF_CB_RX_PKT_LEN(nbuf);\n"
                "\t\t\tis_frag = qdf_nbuf_is_frag(nbuf);\n"
                "\t\t\tmemset(nbuf->cb, 0x0, sizeof(nbuf->cb));\n"
                "\n"
                "\t\t\t/* If the source or destination peer in the isolation\n"
                "\t\t\t * list then dont forward instead push to bridge stack.\n"
                "\t\t\t */\n"
                "\t\t\tif (dp_get_peer_isolation(ta_peer) ||\n"
                "\t\t\t    dp_get_peer_isolation(da_peer))\n"
                "\t\t\t\treturn false;\n",
                "\t\tis_da_bss_peer = da_peer->bss_peer;\n"
                "\t\tif (!is_da_bss_peer && dp_get_peer_isolation(da_peer)) {\n"
                "\t\t\tdp_peer_unref_delete(da_peer, DP_MOD_ID_RX);\n"
                "\t\t\treturn false;\n"
                "\t\t}\n"
                "\t\tdp_peer_unref_delete(da_peer, DP_MOD_ID_RX);\n"
                "\n"
                "\t\tif (!is_da_bss_peer) {\n"
                "\t\t\tlen = QDF_NBUF_CB_RX_PKT_LEN(nbuf);\n"
                "\t\t\tis_frag = qdf_nbuf_is_frag(nbuf);\n"
                "\t\t\tmemset(nbuf->cb, 0x0, sizeof(nbuf->cb));\n"
                "\n"
                "\t\t\t/* If the source or destination peer in the isolation\n"
                "\t\t\t * list then dont forward instead push to bridge stack.\n"
                "\t\t\t */\n"
                "\t\t\tif (dp_get_peer_isolation(ta_peer))\n"
                "\t\t\t\treturn false;\n",
            ),
            (
                "\t\t\t} else {\n"
                "\t\t\t\tDP_STATS_INC_PKT(ta_peer, rx.intra_bss.fail, 1,\n"
                "\t\t\t\t\t\tlen);\n"
                "\t\t\t\ttid_stats->fail_cnt[INTRABSS_DROP]++;\n"
                "\t\t\t\treturn false;\n"
                "\t\t\t}\n",
                "\t\t\t} else {\n"
                "\t\t\t\tDP_STATS_INC_PKT(ta_peer, rx.intra_bss.fail, 1,\n"
                "\t\t\t\t\t\tlen);\n"
                "\t\t\t\ttid_stats->fail_cnt[INTRABSS_DROP]++;\n"
                "\t\t\t\tif (is_frag) {\n"
                "\t\t\t\t\tqdf_nbuf_free(nbuf);\n"
                "\t\t\t\t\treturn true;\n"
                "\t\t\t\t}\n"
                "\t\t\t\treturn false;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\tnbuf = nbuf->next;\n"
                "\t} while (!last_nbuf);\n"
                "\n"
                "\tqdf_nbuf_set_rx_chfrag_start(nbuf, 0);\n",
                "\t\tnbuf = nbuf->next;\n"
                "\t} while (!last_nbuf && nbuf);\n"
                "\n"
                "\tif (nbuf)\n"
                "\t\tqdf_nbuf_set_rx_chfrag_start(nbuf, 0);\n",
            ),
            (
                "\t\t} else {\n"
                "\t\t\tnum_nbuf = dp_rx_drop_nbuf_list(vdev->pdev,\n"
                "\t\t\t\t\t\t\tnbuf_head);\n"
                "\t\t\tDP_STATS_DEC(peer, rx.to_stack.num, num_nbuf);\n"
                "\t\t}\n",
                "\t\t} else {\n"
                "\t\t\tnum_nbuf = dp_rx_drop_nbuf_list(vdev->pdev,\n"
                "\t\t\t\t\t\t\tnbuf_head);\n"
                "\t\t\tif (peer)\n"
                "\t\t\t\tDP_STATS_DEC(peer, rx.to_stack.num, num_nbuf);\n"
                "\t\t}\n",
            ),
            (
                "\tif ((qdf_nbuf_is_sa_valid(nbuf) &&\n"
                "\t    (msdu_info.sa_idx > wlan_cfg_get_max_ast_idx(soc->wlan_cfg_ctx))) ||\n"
                "\t    (!qdf_nbuf_is_da_mcbc(nbuf) &&\n"
                "\t     qdf_nbuf_is_da_valid(nbuf) &&\n"
                "\t     (msdu_info.da_idx > wlan_cfg_get_max_ast_idx(soc->wlan_cfg_ctx))))\n",
                "\tif ((qdf_nbuf_is_sa_valid(nbuf) &&\n"
                "\t    (msdu_info.sa_idx >= wlan_cfg_get_max_ast_idx(soc->wlan_cfg_ctx))) ||\n"
                "\t    (!qdf_nbuf_is_da_mcbc(nbuf) &&\n"
                "\t     qdf_nbuf_is_da_valid(nbuf) &&\n"
                "\t     (msdu_info.da_idx >= wlan_cfg_get_max_ast_idx(soc->wlan_cfg_ctx))))\n",
            ),
            (
                "\t\t\tif (tid >= CDP_MAX_DATA_TIDS) {\n"
                "\t\t\t\tDP_STATS_INC(soc, rx.err.rx_invalid_tid_err, 1);\n"
                "\t\t\t\tqdf_nbuf_free(nbuf);\n"
                "\t\t\t\tnbuf = next;\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n",
                "\t\t\tif (tid >= CDP_MAX_DATA_TIDS) {\n"
                "\t\t\t\ttid = CDP_MAX_DATA_TIDS - 1;\n"
                "\t\t\t\tDP_STATS_INC(soc, rx.err.rx_invalid_tid_err, 1);\n"
                "\t\t\t\tqdf_nbuf_free(nbuf);\n"
                "\t\t\t\tnbuf = next;\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n",
            ),
        ],
    )

    # [R3-W3-24] dp/wifi3.0/dp_peer.c:
    # - dp_peer_find_id_to_obj_add/remove(): return on peer_id >= soc->max_peers, unref on duplicate/guard NULL.
    # - dp_peer_map_ast() & dp_rx_peer_map_handler(): return error on hw_peer_id >= max_ast_idx.
    # - dp_clear_peer(): unref peer when !peer->valid.
    # - dp_vdev_bss_peer_ref_n_get() & dp_sta_vdev_self_peer_ref_n_get(): return NULL when dp_peer_get_ref fails!
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_peer.c",
        "/* COS17_R3_DP_PEER_FIX */",
        "dp_peer.c fix bss/self peer ref_n_get UAF, peer_id/ast_idx OOB, and clear_peer ref leak",
        [
            (
                "\tQDF_ASSERT(peer_id <= soc->max_peers);\n"
                "\n"
                "\tqdf_spin_lock_bh(&soc->peer_map_lock);\n"
                "\n"
                "\tif (QDF_IS_STATUS_ERROR(dp_peer_get_ref(soc, peer, DP_MOD_ID_CONFIG))) {\n"
                "\t\tdp_err(\"unable to get peer ref at MAP mac: \"QDF_MAC_ADDR_FMT\" peer_id %u\",\n"
                "\t\t       QDF_MAC_ADDR_REF(peer->mac_addr.raw), peer_id);\n"
                "\t\tqdf_spin_unlock_bh(&soc->peer_map_lock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!soc->peer_id_to_obj_map[peer_id]) {\n"
                "\t\tsoc->peer_id_to_obj_map[peer_id] = peer;\n"
                "\t} else {\n"
                "\t\t/* Peer map event came for peer_id which\n"
                "\t\t * is already mapped, this is not expected\n"
                "\t\t */\n"
                "\t\tQDF_ASSERT(0);\n"
                "\t}\n"
                "\tqdf_spin_unlock_bh(&soc->peer_map_lock);\n",
                "\tif (peer_id >= soc->max_peers) { /* COS17_R3_DP_PEER_FIX */\n"
                "\t\tQDF_ASSERT(0);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tqdf_spin_lock_bh(&soc->peer_map_lock);\n"
                "\n"
                "\tif (QDF_IS_STATUS_ERROR(dp_peer_get_ref(soc, peer, DP_MOD_ID_CONFIG))) {\n"
                "\t\tdp_err(\"unable to get peer ref at MAP mac: \"QDF_MAC_ADDR_FMT\" peer_id %u\",\n"
                "\t\t       QDF_MAC_ADDR_REF(peer->mac_addr.raw), peer_id);\n"
                "\t\tqdf_spin_unlock_bh(&soc->peer_map_lock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!soc->peer_id_to_obj_map[peer_id]) {\n"
                "\t\tsoc->peer_id_to_obj_map[peer_id] = peer;\n"
                "\t} else {\n"
                "\t\t/* Peer map event came for peer_id which\n"
                "\t\t * is already mapped, this is not expected\n"
                "\t\t */\n"
                "\t\tQDF_ASSERT(0);\n"
                "\t\tdp_peer_unref_delete(peer, DP_MOD_ID_CONFIG);\n"
                "\t}\n"
                "\tqdf_spin_unlock_bh(&soc->peer_map_lock);\n",
            ),
            (
                "\tstruct dp_peer *peer = NULL;\n"
                "\tQDF_ASSERT(peer_id <= soc->max_peers);\n"
                "\n"
                "\tqdf_spin_lock_bh(&soc->peer_map_lock);\n"
                "\tpeer = soc->peer_id_to_obj_map[peer_id];\n"
                "\tsoc->peer_id_to_obj_map[peer_id] = NULL;\n"
                "\tdp_peer_unref_delete(peer, DP_MOD_ID_CONFIG);\n"
                "\tqdf_spin_unlock_bh(&soc->peer_map_lock);\n",
                "\tstruct dp_peer *peer = NULL;\n"
                "\tif (peer_id >= soc->max_peers) {\n"
                "\t\tQDF_ASSERT(0);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tqdf_spin_lock_bh(&soc->peer_map_lock);\n"
                "\tpeer = soc->peer_id_to_obj_map[peer_id];\n"
                "\tsoc->peer_id_to_obj_map[peer_id] = NULL;\n"
                "\tif (peer)\n"
                "\t\tdp_peer_unref_delete(peer, DP_MOD_ID_CONFIG);\n"
                "\tqdf_spin_unlock_bh(&soc->peer_map_lock);\n",
            ),
            (
                "\tif (ast_entry) {\n"
                "\t\tast_entry->ast_idx = hw_peer_id;\n"
                "\t\tsoc->ast_table[hw_peer_id] = ast_entry;\n",
                "\tif (ast_entry) {\n"
                "\t\tif (hw_peer_id >= wlan_cfg_get_max_ast_idx(soc->wlan_cfg_ctx)) {\n"
                "\t\t\tqdf_spin_unlock_bh(&soc->ast_lock);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n"
                "\t\tast_entry->ast_idx = hw_peer_id;\n"
                "\t\tsoc->ast_table[hw_peer_id] = ast_entry;\n",
            ),
            (
                "\t\tif ((hw_peer_id < 0) ||\n"
                "\t\t    (hw_peer_id >=\n"
                "\t\t     wlan_cfg_get_max_ast_idx(soc->wlan_cfg_ctx))) {\n"
                "\t\t\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_ERROR,\n"
                "\t\t\t\t  \"invalid hw_peer_id: %d\", hw_peer_id);\n"
                "\t\t\tqdf_assert_always(0);\n"
                "\t\t}\n",
                "\t\tif ((hw_peer_id < 0) ||\n"
                "\t\t    (hw_peer_id >=\n"
                "\t\t     wlan_cfg_get_max_ast_idx(soc->wlan_cfg_ctx))) {\n"
                "\t\t\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_ERROR,\n"
                "\t\t\t\t  \"invalid hw_peer_id: %d\", hw_peer_id);\n"
                "\t\t\tqdf_assert_always(0);\n"
                "\t\t\treturn QDF_STATUS_E_INVAL;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!peer || !peer->valid)\n"
                "\t\treturn QDF_STATUS_E_FAULT;\n",
                "\tif (!peer)\n"
                "\t\treturn QDF_STATUS_E_FAULT;\n"
                "\tif (!peer->valid) {\n"
                "\t\tdp_peer_unref_delete(peer, DP_MOD_ID_CDP);\n"
                "\t\treturn QDF_STATUS_E_FAULT;\n"
                "\t}\n",
            ),
            (
                "\tif (dp_peer_get_ref(soc, peer, mod_id) == QDF_STATUS_SUCCESS) {\n"
                "\t\tqdf_spin_unlock_bh(&vdev->peer_list_lock);\n"
                "\t\treturn peer;\n"
                "\t}\n"
                "\n"
                "\tqdf_spin_unlock_bh(&vdev->peer_list_lock);\n"
                "\treturn peer;\n"
                "}\n"
                "\n"
                "/**\n"
                " * dp_sta_vdev_self_peer_ref_n_get:",
                "\tif (dp_peer_get_ref(soc, peer, mod_id) == QDF_STATUS_SUCCESS) {\n"
                "\t\tqdf_spin_unlock_bh(&vdev->peer_list_lock);\n"
                "\t\treturn peer;\n"
                "\t}\n"
                "\n"
                "\tqdf_spin_unlock_bh(&vdev->peer_list_lock);\n"
                "\treturn NULL;\n"
                "}\n"
                "\n"
                "/**\n"
                " * dp_sta_vdev_self_peer_ref_n_get:",
            ),
            (
                "\tif (dp_peer_get_ref(soc, peer, mod_id) == QDF_STATUS_SUCCESS) {\n"
                "\t\tqdf_spin_unlock_bh(&vdev->peer_list_lock);\n"
                "\t\treturn peer;\n"
                "\t}\n"
                "\n"
                "\tqdf_spin_unlock_bh(&vdev->peer_list_lock);\n"
                "\treturn peer;\n"
                "}\n"
                "\n"
                "#ifdef DUMP_REO_QUEUE_INFO_IN_DDR",
                "\tif (dp_peer_get_ref(soc, peer, mod_id) == QDF_STATUS_SUCCESS) {\n"
                "\t\tqdf_spin_unlock_bh(&vdev->peer_list_lock);\n"
                "\t\treturn peer;\n"
                "\t}\n"
                "\n"
                "\tqdf_spin_unlock_bh(&vdev->peer_list_lock);\n"
                "\treturn NULL;\n"
                "}\n"
                "\n"
                "#ifdef DUMP_REO_QUEUE_INFO_IN_DDR",
            ),
        ],
    )

    # [R3-W3-25] dp/wifi3.0/dp_tx.c:
    # - dp_tx_prepare_htt_metadata(): use pskb_expand_head() so failed expand doesn't free nbuf (fixes UAF/double-free).
    # - dp_tx_prepare_desc() + dp_tx_send_msdu_multiple(): clear tso_desc/tso_num_desc before release on ext_desc fail,
    #   and save next_seg + free TSO seg & num_seg safely in dp_tx_send_msdu_multiple().
    # - dp_tx_send_msdu_single(): refresh & clamp tid after dp_tx_get_tid() before indexing tid_tx_stats.
    # - dp_tx_prepare_sg(): linearize/reject SG skbs with nr_frags + 1 > DP_TX_MAX_NUM_FRAGS (fixes stack overflow).
    # - dp_tx_send_exception(): call dp_tx_get_queue() before TSO/SG and unref vdev on all error exits.
    # - dp_tx_comp_process_desc_list(): guard netbuf != NULL before QDF_NBUF_CB_TX_EXTRA_FRAG_FLAGS_NOTIFY_COMP.
    # - dp_tx_process_htt_completion(): release tx_desc/buf on !vdev and unknown tx_status.
    # - dp_tx_comp_handler(): bounds-check pool_id/page_id/offset and continue on mismatch asserts.
    # - dp_tx_non_std(): return msdu_list (not NULL) when !vdev to prevent skb leak.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_tx.c",
        "/* COS17_R3_DP_TX_FIX */",
        "dp_tx.c fix tid OOB, TSO UAF, SG stack overflow, headroom UAF, vdev ref leaks, and comp bounds",
        [
            (
                "\t\tif (qdf_unlikely(qdf_nbuf_headroom(nbuf) <\n"
                "\t\t\t\t htt_desc_size_aligned)) {\n"
                "\t\t\tnbuf = qdf_nbuf_realloc_headroom(nbuf,\n"
                "\t\t\t\t\t\t\t htt_desc_size_aligned);\n"
                "\t\t\tif (!nbuf) {\n"
                "\t\t\t\t/*\n"
                "\t\t\t\t * qdf_nbuf_realloc_headroom won't do skb_clone\n"
                "\t\t\t\t * as skb_realloc_headroom does. so, no free is\n"
                "\t\t\t\t * needed here.\n"
                "\t\t\t\t */\n"
                "\t\t\t\tDP_STATS_INC(vdev,\n"
                "\t\t\t\t\t     tx_i.dropped.headroom_insufficient,\n"
                "\t\t\t\t\t     1);\n"
                "\t\t\t\tqdf_print(\" %s[%d] skb_realloc_headroom failed\",\n"
                "\t\t\t\t\t  __func__, __LINE__);\n"
                "\t\t\t\treturn 0;\n"
                "\t\t\t}\n"
                "\t\t}\n",
                "\t\tif (qdf_unlikely(qdf_nbuf_headroom(nbuf) < /* COS17_R3_DP_TX_FIX */\n"
                "\t\t\t\t htt_desc_size_aligned)) {\n"
                "\t\t\tif (pskb_expand_head(nbuf, htt_desc_size_aligned, 0,\n"
                "\t\t\t\t\t     GFP_ATOMIC)) {\n"
                "\t\t\t\tDP_STATS_INC(vdev,\n"
                "\t\t\t\t\t     tx_i.dropped.headroom_insufficient,\n"
                "\t\t\t\t\t     1);\n"
                "\t\t\t\tqdf_print(\" %s[%d] pskb_expand_head failed\",\n"
                "\t\t\t\t\t  __func__, __LINE__);\n"
                "\t\t\t\treturn 0;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "failure:\n"
                "\tdp_tx_desc_release(tx_desc, desc_pool_id);\n"
                "\treturn NULL;\n"
                "}\n"
                "\n"
                "/**\n"
                " * dp_tx_prepare_raw()",
                "failure:\n"
                "\ttx_desc->tso_desc = NULL;\n"
                "\ttx_desc->tso_num_desc = NULL;\n"
                "\tdp_tx_desc_release(tx_desc, desc_pool_id);\n"
                "\treturn NULL;\n"
                "}\n"
                "\n"
                "/**\n"
                " * dp_tx_prepare_raw()",
            ),
            (
                "fail_return:\n"
                "\tdp_tx_get_tid(vdev, nbuf, msdu_info);\n"
                "\ttid_stats = &pdev->stats.tid_stats.\n"
                "\t\t    tid_tx_stats[tx_q->ring_id][tid];\n",
                "fail_return:\n"
                "\tdp_tx_get_tid(vdev, nbuf, msdu_info);\n"
                "\ttid = msdu_info->tid;\n"
                "\tif (tid >= CDP_MAX_DATA_TIDS)\n"
                "\t\ttid = CDP_MAX_DATA_TIDS - 1;\n"
                "\ttid_stats = &pdev->stats.tid_stats.\n"
                "\t\t    tid_tx_stats[tx_q->ring_id][tid];\n",
            ),
            (
                "\t\t\tif (msdu_info->frm_type == dp_tx_frm_tso) {\n"
                "\t\t\t\tdp_tx_tso_seg_history_add(\n"
                "\t\t\t\t\t\tsoc,\n"
                "\t\t\t\t\t\tmsdu_info->u.tso_info.curr_seg,\n"
                "\t\t\t\t\t\tnbuf, 0, DP_TX_DESC_UNMAP);\n"
                "\t\t\t\tdp_tx_tso_unmap_segment(soc,\n"
                "\t\t\t\t\t\t\tmsdu_info->u.tso_info.\n"
                "\t\t\t\t\t\t\tcurr_seg,\n"
                "\t\t\t\t\t\t\tmsdu_info->u.tso_info.\n"
                "\t\t\t\t\t\t\ttso_num_seg_list);\n"
                "\n"
                "\t\t\t\tif (msdu_info->u.tso_info.curr_seg->next) {\n"
                "\t\t\t\t\tmsdu_info->u.tso_info.curr_seg =\n"
                "\t\t\t\t\tmsdu_info->u.tso_info.curr_seg->next;\n"
                "\t\t\t\t\ti++;\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
                "\t\t\tif (msdu_info->frm_type == dp_tx_frm_tso) {\n"
                "\t\t\t\tstruct qdf_tso_seg_elem_t *curr_seg =\n"
                "\t\t\t\t\tmsdu_info->u.tso_info.curr_seg;\n"
                "\t\t\t\tstruct qdf_tso_seg_elem_t *next_seg =\n"
                "\t\t\t\t\tcurr_seg ? curr_seg->next : NULL;\n"
                "\t\t\t\tstruct qdf_tso_num_seg_elem_t *tso_num_seg =\n"
                "\t\t\t\t\tmsdu_info->u.tso_info.tso_num_seg_list;\n"
                "\n"
                "\t\t\t\tdp_tx_tso_seg_history_add(\n"
                "\t\t\t\t\t\tsoc, curr_seg, nbuf, 0,\n"
                "\t\t\t\t\t\tDP_TX_DESC_UNMAP);\n"
                "\t\t\t\tdp_tx_tso_unmap_segment(soc, curr_seg,\n"
                "\t\t\t\t\t\t\ttso_num_seg);\n"
                "\t\t\t\tif (tso_num_seg &&\n"
                "\t\t\t\t    tso_num_seg->num_seg.tso_cmn_num_seg == 0) {\n"
                "\t\t\t\t\tdp_tso_num_seg_free(soc, tx_q->desc_pool_id,\n"
                "\t\t\t\t\t\t\t    tso_num_seg);\n"
                "\t\t\t\t\tmsdu_info->u.tso_info.tso_num_seg_list = NULL;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tif (curr_seg)\n"
                "\t\t\t\t\tdp_tx_tso_desc_free(soc, tx_q->desc_pool_id,\n"
                "\t\t\t\t\t\t\t    curr_seg);\n"
                "\t\t\t\tif (next_seg) {\n"
                "\t\t\t\t\tmsdu_info->u.tso_info.curr_seg = next_seg;\n"
                "\t\t\t\t\ti++;\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
            ),
            (
                "\tsg_info = &msdu_info->u.sg_info;\n"
                "\tnr_frags = qdf_nbuf_get_nr_frags(nbuf);\n",
                "\tsg_info = &msdu_info->u.sg_info;\n"
                "\tnr_frags = qdf_nbuf_get_nr_frags(nbuf);\n"
                "\tif (nr_frags + 1 > DP_TX_MAX_NUM_FRAGS) {\n"
                "\t\tif (qdf_nbuf_linearize(nbuf)) {\n"
                "\t\t\tqdf_nbuf_free(nbuf);\n"
                "\t\t\treturn NULL;\n"
                "\t\t}\n"
                "\t\tnr_frags = qdf_nbuf_get_nr_frags(nbuf);\n"
                "\t\tif (nr_frags + 1 > DP_TX_MAX_NUM_FRAGS) {\n"
                "\t\t\tqdf_nbuf_free(nbuf);\n"
                "\t\t\treturn NULL;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (qdf_nbuf_is_tso(nbuf)) {\n"
                "\t\tdp_verbose_debug(\"TSO frame %pK\", vdev);\n"
                "\t\tDP_STATS_INC_PKT(vdev->pdev, tso_stats.num_tso_pkts, 1,\n"
                "\t\t\t\t qdf_nbuf_len(nbuf));\n"
                "\n"
                "\t\tif (dp_tx_prepare_tso(vdev, nbuf, &msdu_info)) {\n"
                "\t\t\tDP_STATS_INC_PKT(vdev->pdev, tso_stats.dropped_host, 1,\n"
                "\t\t\t\t\t qdf_nbuf_len(nbuf));\n"
                "\t\t\treturn nbuf;\n"
                "\t\t}\n"
                "\n"
                "\t\tgoto send_multiple;\n"
                "\t}\n"
                "\n"
                "\t/* SG */\n"
                "\tif (qdf_unlikely(qdf_nbuf_is_nonlinear(nbuf))) {\n"
                "\t\tstruct dp_tx_seg_info_s seg_info = {0};\n"
                "\n"
                "\t\tnbuf = dp_tx_prepare_sg(vdev, nbuf, &seg_info, &msdu_info);\n"
                "\t\tif (!nbuf)\n"
                "\t\t\treturn NULL;\n"
                "\n"
                "\t\tdp_verbose_debug(\"non-TSO SG frame %pK\", vdev);\n"
                "\n"
                "\t\tDP_STATS_INC_PKT(vdev, tx_i.sg.sg_pkt, 1,\n"
                "\t\t\t\t qdf_nbuf_len(nbuf));\n"
                "\n"
                "\t\tgoto send_multiple;\n"
                "\t}\n"
                "\n"
                "\tif (qdf_unlikely(!dp_tx_mcast_enhance(vdev, nbuf)))\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tif (qdf_likely(tx_exc_metadata->is_tx_sniffer)) {\n"
                "\t\tDP_STATS_INC_PKT(vdev, tx_i.sniffer_rcvd, 1,\n"
                "\t\t\t\t qdf_nbuf_len(nbuf));\n"
                "\n"
                "\t\tdp_tx_add_tx_sniffer_meta_data(vdev, &msdu_info,\n"
                "\t\t\t\t\t       tx_exc_metadata->ppdu_cookie);\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * Get HW Queue to use for this frame.\n"
                "\t * TCL supports upto 4 DMA rings, out of which 3 rings are\n"
                "\t * dedicated for data and 1 for command.\n"
                "\t * \"queue_id\" maps to one hardware ring.\n"
                "\t *  With each ring, we also associate a unique Tx descriptor pool\n"
                "\t *  to minimize lock contention for these resources.\n"
                "\t */\n"
                "\tdp_tx_get_queue(vdev, nbuf, &msdu_info.tx_queue);\n",
                "\tdp_tx_get_queue(vdev, nbuf, &msdu_info.tx_queue);\n"
                "\n"
                "\tif (qdf_nbuf_is_tso(nbuf)) {\n"
                "\t\tdp_verbose_debug(\"TSO frame %pK\", vdev);\n"
                "\t\tDP_STATS_INC_PKT(vdev->pdev, tso_stats.num_tso_pkts, 1,\n"
                "\t\t\t\t qdf_nbuf_len(nbuf));\n"
                "\n"
                "\t\tif (dp_tx_prepare_tso(vdev, nbuf, &msdu_info)) {\n"
                "\t\t\tDP_STATS_INC_PKT(vdev->pdev, tso_stats.dropped_host, 1,\n"
                "\t\t\t\t\t qdf_nbuf_len(nbuf));\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\n"
                "\t\tgoto send_multiple;\n"
                "\t}\n"
                "\n"
                "\t/* SG */\n"
                "\tif (qdf_unlikely(qdf_nbuf_is_nonlinear(nbuf))) {\n"
                "\t\tstruct dp_tx_seg_info_s seg_info = {0};\n"
                "\n"
                "\t\tnbuf = dp_tx_prepare_sg(vdev, nbuf, &seg_info, &msdu_info);\n"
                "\t\tif (!nbuf)\n"
                "\t\t\tgoto fail;\n"
                "\n"
                "\t\tdp_verbose_debug(\"non-TSO SG frame %pK\", vdev);\n"
                "\n"
                "\t\tDP_STATS_INC_PKT(vdev, tx_i.sg.sg_pkt, 1,\n"
                "\t\t\t\t qdf_nbuf_len(nbuf));\n"
                "\n"
                "\t\tgoto send_multiple;\n"
                "\t}\n"
                "\n"
                "\tif (qdf_unlikely(!dp_tx_mcast_enhance(vdev, nbuf))) {\n"
                "\t\tnbuf = NULL;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tif (qdf_likely(tx_exc_metadata->is_tx_sniffer)) {\n"
                "\t\tDP_STATS_INC_PKT(vdev, tx_i.sniffer_rcvd, 1,\n"
                "\t\t\t\t qdf_nbuf_len(nbuf));\n"
                "\n"
                "\t\tdp_tx_add_tx_sniffer_meta_data(vdev, &msdu_info,\n"
                "\t\t\t\t\t       tx_exc_metadata->ppdu_cookie);\n"
                "\t}\n",
            ),
            (
                "\t\tif (peer &&\n"
                "\t\t    QDF_NBUF_CB_TX_EXTRA_FRAG_FLAGS_NOTIFY_COMP(netbuf))\n",
                "\t\tif (peer && netbuf &&\n"
                "\t\t    QDF_NBUF_CB_TX_EXTRA_FRAG_FLAGS_NOTIFY_COMP(netbuf))\n",
            ),
            (
                "\tif (!vdev)\n"
                "\t\treturn;\n",
                "\tif (!vdev) {\n"
                "\t\tdp_tx_comp_free_buf(soc, tx_desc);\n"
                "\t\tdp_tx_desc_release(tx_desc, tx_desc->pool_id);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tdefault:\n"
                "\t\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_DEBUG,\n"
                "\t\t\t  \"%s Invalid HTT tx_status %d\\n\",\n"
                "\t\t\t  __func__, tx_status);\n"
                "\t\tbreak;\n",
                "\tdefault:\n"
                "\t\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_DEBUG,\n"
                "\t\t\t  \"%s Invalid HTT tx_status %d\\n\",\n"
                "\t\t\t  __func__, tx_status);\n"
                "\t\tdp_tx_comp_free_buf(soc, tx_desc);\n"
                "\t\tdp_tx_desc_release(tx_desc, tx_desc->pool_id);\n"
                "\t\tbreak;\n",
            ),
            (
                "\t\ttx_desc_id = hal_tx_comp_get_desc_id(tx_comp_hal_desc);\n"
                "\t\tpool_id = (tx_desc_id & DP_TX_DESC_ID_POOL_MASK) >>\n"
                "\t\t\tDP_TX_DESC_ID_POOL_OS;\n"
                "\n"
                "\t\t/* Find Tx descriptor */\n"
                "\t\ttx_desc = dp_tx_desc_find(soc, pool_id,\n"
                "\t\t\t\t(tx_desc_id & DP_TX_DESC_ID_PAGE_MASK) >>\n"
                "\t\t\t\tDP_TX_DESC_ID_PAGE_OS,\n"
                "\t\t\t\t(tx_desc_id & DP_TX_DESC_ID_OFFSET_MASK) >>\n"
                "\t\t\t\tDP_TX_DESC_ID_OFFSET_OS);\n",
                "\t\ttx_desc_id = hal_tx_comp_get_desc_id(tx_comp_hal_desc);\n"
                "\t\tpool_id = (tx_desc_id & DP_TX_DESC_ID_POOL_MASK) >>\n"
                "\t\t\tDP_TX_DESC_ID_POOL_OS;\n"
                "\t\tif (qdf_unlikely(pool_id >= MAX_TXDESC_POOLS ||\n"
                "\t\t    (((tx_desc_id & DP_TX_DESC_ID_PAGE_MASK) >>\n"
                "\t\t      DP_TX_DESC_ID_PAGE_OS) >=\n"
                "\t\t     soc->tx_desc[pool_id].desc_pages.num_pages) ||\n"
                "\t\t    (((tx_desc_id & DP_TX_DESC_ID_OFFSET_MASK) >>\n"
                "\t\t      DP_TX_DESC_ID_OFFSET_OS) >=\n"
                "\t\t     soc->tx_desc[pool_id].desc_pages.num_element_per_page)))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/* Find Tx descriptor */\n"
                "\t\ttx_desc = dp_tx_desc_find(soc, pool_id,\n"
                "\t\t\t\t(tx_desc_id & DP_TX_DESC_ID_PAGE_MASK) >>\n"
                "\t\t\t\tDP_TX_DESC_ID_PAGE_OS,\n"
                "\t\t\t\t(tx_desc_id & DP_TX_DESC_ID_OFFSET_MASK) >>\n"
                "\t\t\t\tDP_TX_DESC_ID_OFFSET_OS);\n",
            ),
            (
                "\t\t\t\tqdf_assert_always(0);\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (!(tx_desc->flags & DP_TX_DESC_FLAG_ALLOCATED) ||\n"
                "\t\t\t\t!(tx_desc->flags & DP_TX_DESC_FLAG_QUEUED_TX)) {\n"
                "\t\t\t\tQDF_TRACE(QDF_MODULE_ID_DP,\n"
                "\t\t\t\t\t  QDF_TRACE_LEVEL_FATAL,\n"
                "\t\t\t\t\t  \"Txdesc invalid, flgs = %x,id = %d\",\n"
                "\t\t\t\t\t  tx_desc->flags, tx_desc_id);\n"
                "\t\t\t\tqdf_assert_always(0);\n"
                "\t\t\t}\n",
                "\t\t\t\tqdf_assert_always(0);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (!(tx_desc->flags & DP_TX_DESC_FLAG_ALLOCATED) ||\n"
                "\t\t\t\t!(tx_desc->flags & DP_TX_DESC_FLAG_QUEUED_TX)) {\n"
                "\t\t\t\tQDF_TRACE(QDF_MODULE_ID_DP,\n"
                "\t\t\t\t\t  QDF_TRACE_LEVEL_FATAL,\n"
                "\t\t\t\t\t  \"Txdesc invalid, flgs = %x,id = %d\",\n"
                "\t\t\t\t\t  tx_desc->flags, tx_desc_id);\n"
                "\t\t\t\tqdf_assert_always(0);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (!vdev) {\n"
                "\t\tdp_err(\"vdev handle for id %d is NULL\", vdev_id);\n"
                "\t\treturn NULL;\n"
                "\t}\n",
                "\tif (!vdev) {\n"
                "\t\tdp_err(\"vdev handle for id %d is NULL\", vdev_id);\n"
                "\t\treturn msdu_list;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W3-26] dp/wifi3.0/dp_rx_buffer_pool.c: break out on alloc/DMA failure instead of infinite loop
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_rx_buffer_pool.c",
        "/* COS17_R3_DP_RX_BUFPOOL_LOOP_FIX */",
        "dp_rx_buffer_pool.c avoid infinite busy loop on OOM or DMA map failure",
        [
            (
                "\t\tif (count) {\n"
                "\t\t\tbuff_pool->head = head;\n"
                "\t\t\ttotal_num_refill -= count;\n"
                "\t\t\ttotal_count += count;\n"
                "\t\t}\n",
                "\t\tif (count) { /* COS17_R3_DP_RX_BUFPOOL_LOOP_FIX */\n"
                "\t\t\tbuff_pool->head = head;\n"
                "\t\t\ttotal_num_refill -= count;\n"
                "\t\t\ttotal_count += count;\n"
                "\t\t} else {\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
        ],
    )

    # [R3-W3-27] dp/wifi3.0/dp_tx_flow_control.c: check !pdev before pdev->soc and guard flow_pool_id
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_tx_flow_control.c",
        "/* COS17_R3_DP_TX_FLOW_CTRL_FIX */",
        "dp_tx_flow_control.c check NULL pdev before dereference and bounds-check flow_pool_id",
        [
            (
                "\tstruct dp_soc *soc = pdev->soc;\n"
                "\tstruct dp_tx_desc_pool_s *pool;\n"
                "\tenum htt_flow_type type = flow_type;\n"
                "\n"
                "\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_DEBUG,\n"
                "\t\t  \"%s: flow_id %d flow_type %d flow_pool_id %d\",\n"
                "\t\t  __func__, flow_id, flow_type, flow_pool_id);\n"
                "\n"
                "\tif (qdf_unlikely(!pdev)) {\n"
                "\t\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_ERROR,\n"
                "\t\t\t\"%s: pdev is NULL\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tsoc->pool_stats.pool_unmap_count++;\n"
                "\n"
                "\tpool = &soc->tx_desc[flow_pool_id];\n",
                "\tstruct dp_soc *soc; /* COS17_R3_DP_TX_FLOW_CTRL_FIX */\n"
                "\tstruct dp_tx_desc_pool_s *pool;\n"
                "\tenum htt_flow_type type = flow_type;\n"
                "\n"
                "\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_DEBUG,\n"
                "\t\t  \"%s: flow_id %d flow_type %d flow_pool_id %d\",\n"
                "\t\t  __func__, flow_id, flow_type, flow_pool_id);\n"
                "\n"
                "\tif (qdf_unlikely(!pdev || flow_pool_id >= MAX_TXDESC_POOLS)) {\n"
                "\t\tQDF_TRACE(QDF_MODULE_ID_DP, QDF_TRACE_LEVEL_ERROR,\n"
                "\t\t\t\"%s: invalid pdev/flow_pool_id %u\", __func__,\n"
                "\t\t\tflow_pool_id);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tsoc = pdev->soc;\n"
                "\tsoc->pool_stats.pool_unmap_count++;\n"
                "\n"
                "\tpool = &soc->tx_desc[flow_pool_id];\n",
            ),
        ],
    )

    # [R3-W3-28] dp/wifi3.0/dp_main.c:
    # - dp_hw_link_desc_ring_free(): clear soc->wbm_idle_scatter_buf_base_vaddr[i] = NULL.
    # - dp_pdev_attach_wifi3(): clear pdev_list/pdev_count, remove minidump, use dp_context_free_mem on error.
    # - dp_vdev_flush_peers(): avoid recursive peer_list_lock self-deadlock by releasing lock around dp_peer_delete_wifi3().
    # - dp_vdev_detach_wifi3(): skip pdev->vdev_count-- for monitor vdev (fixes underflow).
    # - dp_peer_create_wifi3(): move wlan_minidump_log() after if (!peer) check.
    # - dp_flush_monitor_rings(): bounds-check dp_intr_id < WLAN_CFG_INT_NUM_CONTEXTS.
    # - dp_get_htt_stats(): validate data && data_len >= sizeof(struct httstats_cmd_req).
    # - dp_get_vdev_param(): add missing break in case CDP_ENABLE_MCAST_EN.
    # - dp_soc_init(): clear soc->htt_handle = NULL after htt_soc_detach() in fail1.
    apply_anchor_patch(
        kroot,
        patch_file,
        f"{base}/dp/wifi3.0/dp_main.c",
        "/* COS17_R3_DP_MAIN_FIX */",
        "dp_main.c fix vdev_flush_peers deadlock, monitor intr_ctx OOB, pdev_attach SLUB crash, and double-free",
        [
            (
                "\t\t\t\t\t\t\tvaddr,\n"
                "\t\t\t\t\t\t\tpaddr,\n"
                "\t\t\t\t\t\t\t0);\n"
                "\t\t\t\tvaddr = NULL;\n"
                "\t\t\t}\n",
                "\t\t\t\t\t\t\tvaddr,\n"
                "\t\t\t\t\t\t\tpaddr,\n"
                "\t\t\t\t\t\t\t0);\n"
                "\t\t\t\tsoc->wbm_idle_scatter_buf_base_vaddr[i] = NULL; /* COS17_R3_DP_MAIN_FIX */\n"
                "\t\t\t}\n",
            ),
            (
                "fail4:\n"
                "\tdp_rx_pdev_desc_pool_free(pdev);\n"
                "fail3:\n"
                "\tdp_pdev_srng_free(pdev);\n"
                "fail2:\n"
                "\twlan_cfg_pdev_detach(pdev->wlan_cfg_ctx);\n"
                "fail1:\n"
                "\tqdf_mem_free(pdev);\n"
                "fail0:\n",
                "fail4:\n"
                "\tdp_rx_pdev_desc_pool_free(pdev);\n"
                "fail3:\n"
                "\tdp_pdev_srng_free(pdev);\n"
                "fail2:\n"
                "\tsoc->pdev_list[pdev_id] = NULL;\n"
                "\tsoc->pdev_count--;\n"
                "\twlan_cfg_pdev_detach(pdev->wlan_cfg_ctx);\n"
                "fail1:\n"
                "\twlan_minidump_remove(pdev);\n"
                "\tdp_context_free_mem(soc, DP_PDEV_TYPE, pdev);\n"
                "fail0:\n",
            ),
            (
                "static void\n"
                "dp_peer_delete(struct dp_soc *soc,\n"
                "\t       struct dp_peer *peer,\n"
                "\t       void *arg)\n"
                "{\n"
                "\tif (!peer->valid)\n"
                "\t\treturn;\n"
                "\n"
                "\tdp_peer_delete_wifi3((struct cdp_soc_t *)soc,\n"
                "\t\t\t     peer->vdev->vdev_id,\n"
                "\t\t\t     peer->mac_addr.raw, 0);\n"
                "}\n"
                "\n"
                "/**\n"
                " * dp_vdev_flush_peers() - Forcibily Flush peers of vdev\n"
                " * @vdev: Datapath VDEV handle\n"
                " * @unmap_only: Flag to indicate \"only unmap\"\n"
                " *\n"
                " * Return: void\n"
                " */\n"
                "static void dp_vdev_flush_peers(struct cdp_vdev *vdev_handle, bool unmap_only)\n"
                "{\n"
                "\tstruct dp_vdev *vdev = (struct dp_vdev *)vdev_handle;\n"
                "\tstruct dp_pdev *pdev = vdev->pdev;\n"
                "\tstruct dp_soc *soc = pdev->soc;\n"
                "\tstruct dp_peer *peer;\n"
                "\tuint32_t i = 0;\n"
                "\n"
                "\n"
                "\tif (!unmap_only)\n"
                "\t\tdp_vdev_iterate_peer(vdev, dp_peer_delete, NULL,\n"
                "\t\t\t\t     DP_MOD_ID_CDP);\n",
                "/**\n"
                " * dp_vdev_flush_peers() - Forcibily Flush peers of vdev\n"
                " * @vdev: Datapath VDEV handle\n"
                " * @unmap_only: Flag to indicate \"only unmap\"\n"
                " *\n"
                " * Return: void\n"
                " */\n"
                "static void dp_vdev_flush_peers(struct cdp_vdev *vdev_handle, bool unmap_only)\n"
                "{\n"
                "\tstruct dp_vdev *vdev = (struct dp_vdev *)vdev_handle;\n"
                "\tstruct dp_pdev *pdev = vdev->pdev;\n"
                "\tstruct dp_soc *soc = pdev->soc;\n"
                "\tstruct dp_peer *peer;\n"
                "\tuint32_t i = 0;\n"
                "\n"
                "\tif (!unmap_only) {\n"
                "\t\tuint32_t skip = 0;\n"
                "\t\tuint32_t iter;\n"
                "\n"
                "\t\tqdf_spin_lock_bh(&vdev->peer_list_lock);\n"
                "\t\tfor (iter = 0; iter < soc->max_peers; iter++) {\n"
                "\t\t\tuint8_t mac[QDF_MAC_ADDR_SIZE];\n"
                "\t\t\tstruct dp_peer *target = NULL;\n"
                "\t\t\tuint32_t seen = 0;\n"
                "\t\t\tQDF_STATUS del_status;\n"
                "\n"
                "\t\t\tTAILQ_FOREACH(peer, &vdev->peer_list, peer_list_elem) {\n"
                "\t\t\t\tif (!peer->valid)\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\tif (seen++ < skip)\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\tif (dp_peer_get_ref(soc, peer,\n"
                "\t\t\t\t\t\t    DP_MOD_ID_CDP) ==\n"
                "\t\t\t\t    QDF_STATUS_SUCCESS) {\n"
                "\t\t\t\t\ttarget = peer;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tif (!target)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tqdf_mem_copy(mac, target->mac_addr.raw, sizeof(mac));\n"
                "\t\t\tqdf_spin_unlock_bh(&vdev->peer_list_lock);\n"
                "\t\t\tdel_status = dp_peer_delete_wifi3(\n"
                "\t\t\t\t\t(struct cdp_soc_t *)soc,\n"
                "\t\t\t\t\tvdev->vdev_id, mac, 0);\n"
                "\t\t\tif (del_status != QDF_STATUS_SUCCESS &&\n"
                "\t\t\t    del_status != QDF_STATUS_E_ALREADY)\n"
                "\t\t\t\tskip++;\n"
                "\t\t\tdp_peer_unref_delete(target, DP_MOD_ID_CDP);\n"
                "\t\t\tqdf_spin_lock_bh(&vdev->peer_list_lock);\n"
                "\t\t}\n"
                "\t\tqdf_spin_unlock_bh(&vdev->peer_list_lock);\n"
                "\t}\n",
            ),
            (
                "\tif (vdev->opmode != wlan_op_mode_monitor)\n"
                "\t\tdp_vdev_pdev_list_remove(soc, pdev, vdev);\n"
                "\n"
                "\tpdev->vdev_count--;\n",
                "\tif (vdev->opmode != wlan_op_mode_monitor) {\n"
                "\t\tdp_vdev_pdev_list_remove(soc, pdev, vdev);\n"
                "\t\tpdev->vdev_count--;\n"
                "\t}\n",
            ),
            (
                "\twlan_minidump_log(peer,\n"
                "\t\t\t  sizeof(*peer),\n"
                "\t\t\t  soc->ctrl_psoc,\n"
                "\t\t\t  WLAN_MD_DP_PEER, \"dp_peer\");\n"
                "\tif (!peer) {\n"
                "\t\tdp_vdev_unref_delete(soc, vdev, DP_MOD_ID_CDP);\n"
                "\t\treturn QDF_STATUS_E_FAILURE; /* failure */\n"
                "\t}\n",
                "\tif (!peer) {\n"
                "\t\tdp_vdev_unref_delete(soc, vdev, DP_MOD_ID_CDP);\n"
                "\t\treturn QDF_STATUS_E_FAILURE; /* failure */\n"
                "\t}\n"
                "\twlan_minidump_log(peer,\n"
                "\t\t\t  sizeof(*peer),\n"
                "\t\t\t  soc->ctrl_psoc,\n"
                "\t\t\t  WLAN_MD_DP_PEER, \"dp_peer\");\n",
            ),
            (
                "\tdp_intr_id = soc->mon_intr_id_lmac_map[lmac_id];\n"
                "\tmon_dst_srng = dp_rxdma_get_mon_dst_ring(pdev, lmac_id);\n",
                "\tdp_intr_id = soc->mon_intr_id_lmac_map[lmac_id];\n"
                "\tif (dp_intr_id >= WLAN_CFG_INT_NUM_CONTEXTS)\n"
                "\t\treturn;\n"
                "\tmon_dst_srng = dp_rxdma_get_mon_dst_ring(pdev, lmac_id);\n",
            ),
            (
                "\tQDF_ASSERT(data_len == sizeof(struct httstats_cmd_req));\n"
                "\tdp_h2t_ext_stats_msg_send(pdev, req->stats_id,\n",
                "\tif (!data || data_len < sizeof(struct httstats_cmd_req))\n"
                "\t\treturn QDF_STATUS_E_INVAL;\n"
                "\tdp_h2t_ext_stats_msg_send(pdev, req->stats_id,\n",
            ),
            (
                "\tcase CDP_ENABLE_MCAST_EN:\n"
                "\t\tval->cdp_vdev_param_mcast_en = vdev->mcast_enhancement_en;\n"
                "\tcase CDP_ENABLE_HLOS_TID_OVERRIDE:\n",
                "\tcase CDP_ENABLE_MCAST_EN:\n"
                "\t\tval->cdp_vdev_param_mcast_en = vdev->mcast_enhancement_en;\n"
                "\t\tbreak;\n"
                "\tcase CDP_ENABLE_HLOS_TID_OVERRIDE:\n",
            ),
            (
                "fail1:\n"
                "\thtt_soc_detach(htt_soc);\n"
                "fail0:\n",
                "fail1:\n"
                "\thtt_soc_detach(htt_soc);\n"
                "\tsoc->htt_handle = NULL;\n"
                "fail0:\n",
            ),
        ],
    )
