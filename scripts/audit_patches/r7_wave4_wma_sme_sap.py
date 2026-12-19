"""Round 7 Wave 4 deep semantic audit fixes — qcacld-3.0 CDS/DP/PLD/SAP/WMA/SME (38 files fixed)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 7 Wave 4 fixes across qcacld-3.0 CDS/DP/PLD/SAP/WMA/SME."""

    # 1. core/cds/src/cds_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/cds/src/cds_api.c",
        "COS17_R7_W4_CDS_API_FIX",
        "cds_api.c: guard NULL soc in cds_get_cdp_vdev_stats",
        [
            (
                """\tvoid *soc = cds_get_context(QDF_MODULE_ID_SOC);

\tif (!vdev_stats)
\t\treturn false;

\tif (cdp_host_get_vdev_stats(soc, vdev_id, vdev_stats, true))""",
                """\tvoid *soc = cds_get_context(QDF_MODULE_ID_SOC);

\t/* COS17_R7_W4_CDS_API_FIX */
\tif (!soc || !vdev_stats)
\t\treturn false;

\tif (cdp_host_get_vdev_stats(soc, vdev_id, vdev_stats, true))""",
            ),
        ],
    )

    # 2. core/cds/src/cds_sched.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/cds/src/cds_sched.c",
        "COS17_R7_W4_CDS_SCHED_FIX",
        "cds_sched.c: fix old_mask_str zeroing typo and bounded cpumask formatting",
        [
            (
                """\tqdf_mem_zero(new_mask_str, sizeof(new_mask_str));
\tqdf_mem_zero(new_mask_str, sizeof(old_mask_str));

\tcpumap_print_to_pagebuf(false, old_mask_str, old_mask);
\tcpumap_print_to_pagebuf(false, new_mask_str, new_mask);""",
                """\t/* COS17_R7_W4_CDS_SCHED_FIX */
\tqdf_mem_zero(new_mask_str, sizeof(new_mask_str));
\tqdf_mem_zero(old_mask_str, sizeof(old_mask_str));

\tscnprintf(old_mask_str, sizeof(old_mask_str), "%*pb",
\t\t  cpumask_pr_args(old_mask));
\tscnprintf(new_mask_str, sizeof(new_mask_str), "%*pb",
\t\t  cpumask_pr_args(new_mask));""",
            ),
        ],
    )

    # 3. core/dp/txrx/ol_txrx_event.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/dp/txrx/ol_txrx_event.c",
        "COS17_R7_W4_OL_TXRX_EVENT_FIX",
        "ol_txrx_event.c: validate WDI event bounds and wdi_event_list NULL in handler/unsub",
        [
            (
                """\t/*
\t * Input validation
\t */
\tif (!event) {
\t\tol_txrx_err("Invalid WDI event");
\t\treturn;
\t}
\tif (!soc) {
\t\tol_txrx_err("Invalid soc");
\t\treturn;
\t}

\ttxrx_pdev = ol_txrx_get_pdev_from_pdev_id(soc, pdev_id);
\tif (!txrx_pdev) {
\t\tol_txrx_err("Invalid pdev");
\t\treturn;
\t}""",
                """\t/* COS17_R7_W4_OL_TXRX_EVENT_FIX */
\t/*
\t * Input validation
\t */
\tif (event < WDI_EVENT_BASE || event >= WDI_EVENT_LAST) {
\t\tol_txrx_err("Invalid WDI event");
\t\treturn;
\t}
\tif (!soc) {
\t\tol_txrx_err("Invalid soc");
\t\treturn;
\t}

\ttxrx_pdev = ol_txrx_get_pdev_from_pdev_id(soc, pdev_id);
\tif (!txrx_pdev || !txrx_pdev->wdi_event_list) {
\t\tol_txrx_err("Invalid pdev");
\t\treturn;
\t}""",
            ),
            (
                """int
wdi_event_unsub(struct cdp_soc_t *soc_hdl, uint8_t pdev_id,
\t\twdi_event_subscribe *pevent_cb_sub, uint32_t event)
{
\tuint32_t event_index = event - WDI_EVENT_BASE;
\tstruct ol_txrx_soc_t *soc = cdp_soc_t_to_ol_txrx_soc_t(soc_hdl);
\tol_txrx_pdev_handle txrx_pdev = ol_txrx_get_pdev_from_pdev_id(soc,
\t\t\t\t\t\t\t\t      pdev_id);

\twdi_event_subscribe *event_cb_sub = pevent_cb_sub;

\t/* Input validation */
\tif (!txrx_pdev) {
\t\tQDF_TRACE(QDF_MODULE_ID_TXRX, QDF_TRACE_LEVEL_ERROR,
\t\t\t  "Invalid txrx_pdev in %s", __func__);
\t\treturn -EINVAL;
\t}

\t/* Input validation */
\tif (!event_cb_sub) {
\t\tQDF_TRACE(QDF_MODULE_ID_TXRX, QDF_TRACE_LEVEL_ERROR,
\t\t\t  "Invalid callback in %s", __func__);
\t\treturn -EINVAL;
\t}""",
                """int
wdi_event_unsub(struct cdp_soc_t *soc_hdl, uint8_t pdev_id,
\t\twdi_event_subscribe *pevent_cb_sub, uint32_t event)
{
\tuint32_t event_index;
\tstruct ol_txrx_soc_t *soc = cdp_soc_t_to_ol_txrx_soc_t(soc_hdl);
\tol_txrx_pdev_handle txrx_pdev = ol_txrx_get_pdev_from_pdev_id(soc,
\t\t\t\t\t\t\t\t      pdev_id);

\twdi_event_subscribe *event_cb_sub = pevent_cb_sub;

\t/* Input validation */
\tif (!txrx_pdev || !txrx_pdev->wdi_event_list) {
\t\tQDF_TRACE(QDF_MODULE_ID_TXRX, QDF_TRACE_LEVEL_ERROR,
\t\t\t  "Invalid txrx_pdev in %s", __func__);
\t\treturn -EINVAL;
\t}

\tif (event < (uint32_t)WDI_EVENT_BASE ||
\t    event >= (uint32_t)WDI_EVENT_LAST) {
\t\tQDF_TRACE(QDF_MODULE_ID_TXRX, QDF_TRACE_LEVEL_ERROR,
\t\t\t  "Invalid event %u in %s", event, __func__);
\t\treturn -EINVAL;
\t}

\t/* Input validation */
\tif (!event_cb_sub) {
\t\tQDF_TRACE(QDF_MODULE_ID_TXRX, QDF_TRACE_LEVEL_ERROR,
\t\t\t  "Invalid callback in %s", __func__);
\t\treturn -EINVAL;
\t}

\tevent_index = event - WDI_EVENT_BASE;""",
            ),
        ],
    )

    # 4. core/dp/txrx3.0/dp_swlm.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/dp/txrx3.0/dp_swlm.c",
        "COS17_R7_W4_DP_SWLM_FIX",
        "dp_swlm.c: guard uninitialized/double detach in dp_soc_swlm_detach",
        [
            (
                """QDF_STATUS dp_soc_swlm_detach(struct dp_soc *soc)
{
\tstruct dp_swlm *swlm = &soc->swlm;
\tQDF_STATUS ret;

\tswlm->is_enabled = false;

\tret = dp_soc_swlm_tcl_detach(soc);
\tif (QDF_IS_STATUS_ERROR(ret))
\t\treturn ret;

\tswlm->ops = NULL;

\treturn QDF_STATUS_SUCCESS;
}""",
                """QDF_STATUS dp_soc_swlm_detach(struct dp_soc *soc)
{
\tstruct dp_swlm *swlm = &soc->swlm;
\tQDF_STATUS ret;

\t/* COS17_R7_W4_DP_SWLM_FIX */
\tif (!swlm->is_init)
\t\treturn QDF_STATUS_SUCCESS;

\tswlm->is_enabled = false;

\tret = dp_soc_swlm_tcl_detach(soc);
\tif (QDF_IS_STATUS_ERROR(ret))
\t\treturn ret;

\tswlm->ops = NULL;
\tswlm->is_init = false;

\treturn QDF_STATUS_SUCCESS;
}""",
            ),
        ],
    )

    # 5. core/dp/txrx3.0/dp_rx_fst.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/dp/txrx3.0/dp_rx_fst.c",
        "COS17_R7_W4_DP_RX_FST_FIX",
        "dp_rx_fst.c: guard NULL fst and invalid CMEM num_entries without hanging waiter",
        [
            (
                """void dp_rx_dump_fisa_table(struct dp_soc *soc)
{
\thal_soc_handle_t hal_soc_hdl = soc->hal_soc;
\tstruct dp_rx_fst *fst = soc->rx_fst;
\tstruct dp_fisa_rx_sw_ft *sw_ft_entry;
\tint i;

\tif (!fst->fst_in_cmem)""",
                """void dp_rx_dump_fisa_table(struct dp_soc *soc)
{
\thal_soc_handle_t hal_soc_hdl = soc->hal_soc;
\tstruct dp_rx_fst *fst = soc->rx_fst;
\tstruct dp_fisa_rx_sw_ft *sw_ft_entry;
\tint i;

\t/* COS17_R7_W4_DP_RX_FST_FIX */
\tif (!fst)
\t\treturn;

\tif (!fst->fst_in_cmem)""",
            ),
            (
                """\tstruct dp_rx_fst *fst = soc->rx_fst;
\tstruct wlan_cfg_dp_soc_ctxt *cfg = soc->wlan_cfg_ctx;
\tQDF_STATUS status;

\t/* check if FW has support to place FST in CMEM */
\tdp_rx_fst_check_cmem_support(soc);""",
                """\tstruct dp_rx_fst *fst = soc->rx_fst;
\tstruct wlan_cfg_dp_soc_ctxt *cfg = soc->wlan_cfg_ctx;
\tQDF_STATUS status;

\tif (!fst)
\t\treturn QDF_STATUS_E_INVAL;

\t/* check if FW has support to place FST in CMEM */
\tdp_rx_fst_check_cmem_support(soc);""",
            ),
            (
                """void dp_rx_fst_update_cmem_params(struct dp_soc *soc, uint16_t num_entries,
\t\t\t\t  uint32_t cmem_ba_lo, uint32_t cmem_ba_hi)
{
\tstruct dp_rx_fst *fst = soc->rx_fst;

\tfst->max_entries = num_entries;
\tfst->hash_mask = fst->max_entries - 1;
\tfst->cmem_ba = cmem_ba_lo;

\tqdf_event_set(&fst->cmem_resp_event);
}""",
                """void dp_rx_fst_update_cmem_params(struct dp_soc *soc, uint16_t num_entries,
\t\t\t\t  uint32_t cmem_ba_lo, uint32_t cmem_ba_hi)
{
\tstruct dp_rx_fst *fst = soc->rx_fst;

\tif (!fst)
\t\treturn;

\tif (!num_entries || num_entries > fst->max_entries) {
\t\tdp_err("Invalid CMEM FST num_entries %u (max %u)",
\t\t       num_entries, fst->max_entries);
\t\tqdf_event_set(&fst->cmem_resp_event);
\t\treturn;
\t}

\tfst->max_entries = num_entries;
\tfst->hash_mask = fst->max_entries - 1;
\tfst->cmem_ba = cmem_ba_lo;

\tqdf_event_set(&fst->cmem_resp_event);
}""",
            ),
        ],
    )

    # 6. core/dp/txrx3.0/dp_txrx.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/dp/txrx3.0/dp_txrx.c",
        "COS17_R7_W4_DP_TXRX_FIX",
        "dp_txrx.c: fix init error return/unwind, deinit UAF ordering, and NULL rx_thread guard",
        [
            (
                """\tif (qdf_unlikely(!soc)) {
\t\tdp_err("soc is NULL");
\t\treturn 0;
\t}

\tpdev = dp_get_pdev_from_soc_pdev_id_wifi3(cdp_soc_t_to_dp_soc(soc),
\t\t\t\t\t\t  pdev_id);
\tif (!pdev) {
\t\tdp_err("pdev is NULL");
\t\treturn 0;
\t}""",
                """\t/* COS17_R7_W4_DP_TXRX_FIX */
\tif (qdf_unlikely(!soc)) {
\t\tdp_err("soc is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tpdev = dp_get_pdev_from_soc_pdev_id_wifi3(cdp_soc_t_to_dp_soc(soc),
\t\t\t\t\t\t  pdev_id);
\tif (!pdev) {
\t\tdp_err("pdev is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            (
                """\t\tif (qdf_status != QDF_STATUS_SUCCESS) {
\t\t\tdp_err("Failed to initialize RX refill thread status:%d",
\t\t\t       qdf_status);
\t\t\treturn qdf_status;
\t\t}
\t\tcdp_register_rx_refill_thread_sched_handler(soc,
\t\t\t\t\t\tdp_rx_refill_thread_schedule);
\t}

\tnum_dp_rx_threads = cdp_get_num_rx_contexts(soc);

\tif (dp_ext_hdl->config.enable_rx_threads) {
\t\tqdf_status = dp_rx_tm_init(&dp_ext_hdl->rx_tm_hdl,
\t\t\t\t\t   num_dp_rx_threads);
\t}

\treturn qdf_status;""",
                """\t\tif (qdf_status != QDF_STATUS_SUCCESS) {
\t\t\tdp_err("Failed to initialize RX refill thread status:%d",
\t\t\t       qdf_status);
\t\t\tdp_ext_hdl->refill_thread.soc = NULL;
\t\t\tdp_ext_hdl->refill_thread.enabled = false;
\t\t\tcdp_soc_set_dp_txrx_handle(soc, NULL);
\t\t\tqdf_mem_free(dp_ext_hdl);
\t\t\treturn qdf_status;
\t\t}
\t\tcdp_register_rx_refill_thread_sched_handler(soc,
\t\t\t\t\t\tdp_rx_refill_thread_schedule);
\t}

\tnum_dp_rx_threads = cdp_get_num_rx_contexts(soc);

\tif (dp_ext_hdl->config.enable_rx_threads) {
\t\tqdf_status = dp_rx_tm_init(&dp_ext_hdl->rx_tm_hdl,
\t\t\t\t\t   num_dp_rx_threads);
\t\tif (qdf_status != QDF_STATUS_SUCCESS) {
\t\t\tif (dp_ext_hdl->refill_thread.enabled) {
\t\t\t\tdp_rx_refill_thread_deinit(
\t\t\t\t\t\t&dp_ext_hdl->refill_thread);
\t\t\t\tdp_ext_hdl->refill_thread.soc = NULL;
\t\t\t\tdp_ext_hdl->refill_thread.enabled = false;
\t\t\t}
\t\t\tcdp_soc_set_dp_txrx_handle(soc, NULL);
\t\t\tqdf_mem_free(dp_ext_hdl);
\t\t\treturn qdf_status;
\t\t}
\t}

\treturn qdf_status;""",
            ),
            (
                """\tqdf_mem_free(dp_ext_hdl);
\tdp_info("dp_txrx_handle_t de-allocated");

\tcdp_soc_set_dp_txrx_handle(soc, NULL);""",
                """\tcdp_soc_set_dp_txrx_handle(soc, NULL);

\tqdf_mem_free(dp_ext_hdl);
\tdp_info("dp_txrx_handle_t de-allocated");""",
            ),
            (
                """\trx_tm_hdl = &dp_ext_hdl->rx_tm_hdl;

\tfor (i = 0; i < rx_tm_hdl->num_dp_rx_threads; i++) {""",
                """\trx_tm_hdl = &dp_ext_hdl->rx_tm_hdl;
\tif (!rx_tm_hdl->rx_thread)
\t\treturn 0;

\tfor (i = 0; i < rx_tm_hdl->num_dp_rx_threads; i++) {""",
            ),
        ],
    )

    # 7. core/dp/txrx3.0/dp_rx_thread.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/dp/txrx3.0/dp_rx_thread.c",
        "COS17_R7_W4_DP_RX_THREAD_FIX",
        "dp_rx_thread.c: free nbuf_list on bad ring, skip NULL task on shutdown, reset num_dp_rx_threads",
        [
            (
                """\tif (reo_ring_num >= DP_RX_TM_MAX_REO_RINGS) {
\t\tdp_alert("incorrect ring %u", reo_ring_num);
\t\tQDF_BUG(0);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\t/* COS17_R7_W4_DP_RX_THREAD_FIX */
\tif (reo_ring_num >= DP_RX_TM_MAX_REO_RINGS) {
\t\tdp_alert("incorrect ring %u", reo_ring_num);
\t\tqdf_nbuf_list_free(nbuf_list);
\t\tQDF_BUG(0);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            (
                """\tfor (i = 0; i < rx_tm_hdl->num_dp_rx_threads; i++) {
\t\tif (!rx_tm_hdl->rx_thread[i])
\t\t\tcontinue;
\t\tqdf_set_bit(RX_SHUTDOWN_EVENT,
\t\t\t    &rx_tm_hdl->rx_thread[i]->event_flag);
\t\tqdf_set_bit(RX_POST_EVENT,
\t\t\t    &rx_tm_hdl->rx_thread[i]->event_flag);
\t\tqdf_wake_up_interruptible(&rx_tm_hdl->rx_thread[i]->wait_q);
\t}


\tfor (i = 0; i < rx_tm_hdl->num_dp_rx_threads; i++) {
\t\tif (!rx_tm_hdl->rx_thread[i])
\t\t\tcontinue;
\t\tdp_debug("waiting for shutdown of thread %d", i);
\t\tqdf_wait_single_event(&rx_tm_hdl->rx_thread[i]->shutdown_event,
\t\t\t\t      0);
\t}""",
                """\tfor (i = 0; i < rx_tm_hdl->num_dp_rx_threads; i++) {
\t\tif (!rx_tm_hdl->rx_thread[i] ||
\t\t    !rx_tm_hdl->rx_thread[i]->task)
\t\t\tcontinue;
\t\tqdf_set_bit(RX_SHUTDOWN_EVENT,
\t\t\t    &rx_tm_hdl->rx_thread[i]->event_flag);
\t\tqdf_set_bit(RX_POST_EVENT,
\t\t\t    &rx_tm_hdl->rx_thread[i]->event_flag);
\t\tqdf_wake_up_interruptible(&rx_tm_hdl->rx_thread[i]->wait_q);
\t}


\tfor (i = 0; i < rx_tm_hdl->num_dp_rx_threads; i++) {
\t\tif (!rx_tm_hdl->rx_thread[i] ||
\t\t    !rx_tm_hdl->rx_thread[i]->task)
\t\t\tcontinue;
\t\tdp_debug("waiting for shutdown of thread %d", i);
\t\tqdf_wait_single_event(&rx_tm_hdl->rx_thread[i]->shutdown_event,
\t\t\t\t      0);
\t}""",
            ),
            (
                """\t/* free the array of RX thread pointers*/
\tqdf_mem_free(rx_tm_hdl->rx_thread);
\trx_tm_hdl->rx_thread = NULL;

\treturn QDF_STATUS_SUCCESS;""",
                """\t/* free the array of RX thread pointers*/
\tqdf_mem_free(rx_tm_hdl->rx_thread);
\trx_tm_hdl->rx_thread = NULL;
\trx_tm_hdl->num_dp_rx_threads = 0;

\treturn QDF_STATUS_SUCCESS;""",
            ),
        ],
    )

    # 8. core/dp/txrx3.0/dp_fisa_rx.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/dp/txrx3.0/dp_fisa_rx.c",
        "COS17_R7_W4_DP_FISA_RX_FIX",
        "dp_fisa_rx.c: guard FISA reo/napi bounds, UDP header underflow, NULL fisa_hdl/rx_fst, div-by-zero",
        [
            (
                """\tsw_ft_entry = &(((struct dp_fisa_rx_sw_ft *)
\t\t\t\tfisa_hdl->base)[hashed_flow_idx]);
\treo_id = sw_ft_entry->napi_id;

\tdp_rx_fisa_acquire_ft_lock(fisa_hdl, reo_id);""",
                """\t/* COS17_R7_W4_DP_FISA_RX_FIX */
\tsw_ft_entry = &(((struct dp_fisa_rx_sw_ft *)
\t\t\t\tfisa_hdl->base)[hashed_flow_idx]);
\treo_id = sw_ft_entry->napi_id;
\tif (reo_id >= MAX_REO_DEST_RINGS) {
\t\tdp_err("Invalid reo_id %u", reo_id);
\t\treturn;
\t}

\tdp_rx_fisa_acquire_ft_lock(fisa_hdl, reo_id);""",
            ),
            (
                """\tudp_len = qdf_ntohs(udp_hdr->len);

\t/**
\t * Incoming nbuf is of size greater than ongoing aggregation""",
                """\tudp_len = qdf_ntohs(udp_hdr->len);
\tif (qdf_unlikely(udp_len < sizeof(struct udphdr))) {
\t\tif (head_skb && fisa_flow->cur_aggr)
\t\t\tfisa_flow->cur_aggr--;
\t\tqdf_nbuf_free(nbuf);
\t\treturn FISA_AGGR_DONE;
\t}

\t/**
\t * Incoming nbuf is of size greater than ongoing aggregation""",
            ),
            (
                """static
QDF_STATUS dp_rx_fisa_flush_by_vdev_ctx_id(struct dp_soc *soc,
\t\t\t\t\t   struct dp_vdev *vdev,
\t\t\t\t\t   uint8_t rx_ctx_id)
{
\tstruct dp_rx_fst *fisa_hdl = soc->rx_fst;
\tstruct dp_fisa_rx_sw_ft *sw_ft_entry =
\t\t(struct dp_fisa_rx_sw_ft *)fisa_hdl->base;
\tint ft_size = fisa_hdl->max_entries;
\tint i;

\tdp_rx_fisa_acquire_ft_lock(fisa_hdl, rx_ctx_id);""",
                """static
QDF_STATUS dp_rx_fisa_flush_by_vdev_ctx_id(struct dp_soc *soc,
\t\t\t\t\t   struct dp_vdev *vdev,
\t\t\t\t\t   uint8_t rx_ctx_id)
{
\tstruct dp_rx_fst *fisa_hdl = soc->rx_fst;
\tstruct dp_fisa_rx_sw_ft *sw_ft_entry;
\tint ft_size;
\tint i;

\tif (!fisa_hdl || rx_ctx_id >= MAX_REO_DEST_RINGS)
\t\treturn QDF_STATUS_E_INVAL;

\tsw_ft_entry = (struct dp_fisa_rx_sw_ft *)fisa_hdl->base;
\tft_size = fisa_hdl->max_entries;

\tdp_rx_fisa_acquire_ft_lock(fisa_hdl, rx_ctx_id);""",
            ),
            (
                """\t\tif (qdf_unlikely(qdf_nbuf_get_ext_list(head_nbuf))) {
\t\t\tdp_fisa_debug("Fragmented skb, will not be FISAed");
\t\t\tif (fisa_flow) {
\t\t\t\tdp_rx_fisa_acquire_ft_lock(dp_fisa_rx_hdl,
\t\t\t\t\t\t\t   fisa_flow->napi_id);""",
                """\t\tif (qdf_unlikely(qdf_nbuf_get_ext_list(head_nbuf))) {
\t\t\tdp_fisa_debug("Fragmented skb, will not be FISAed");
\t\t\tif (fisa_flow &&
\t\t\t    fisa_flow->napi_id < MAX_REO_DEST_RINGS) {
\t\t\t\tdp_rx_fisa_acquire_ft_lock(dp_fisa_rx_hdl,
\t\t\t\t\t\t\t   fisa_flow->napi_id);""",
            ),
            (
                """QDF_STATUS dp_rx_dump_fisa_stats(struct dp_soc *soc)
{
\tint i;
\tchar tuple_str[DP_TUPLE_STR_LEN] = {'\\0'};
\tstruct dp_rx_fst *rx_fst = soc->rx_fst;
\tstruct dp_fisa_rx_sw_ft *sw_ft_entry =
\t\t&((struct dp_fisa_rx_sw_ft *)rx_fst->base)[0];
\tint ft_size = rx_fst->max_entries;

\tdp_info("#flows added %d evicted %d hash collision %d",""",
                """QDF_STATUS dp_rx_dump_fisa_stats(struct dp_soc *soc)
{
\tint i;
\tchar tuple_str[DP_TUPLE_STR_LEN] = {'\\0'};
\tstruct dp_rx_fst *rx_fst = soc->rx_fst;
\tstruct dp_fisa_rx_sw_ft *sw_ft_entry;
\tint ft_size;

\tif (!rx_fst)
\t\treturn QDF_STATUS_E_INVAL;

\tsw_ft_entry = &((struct dp_fisa_rx_sw_ft *)rx_fst->base)[0];
\tft_size = rx_fst->max_entries;

\tdp_info("#flows added %d evicted %d hash collision %d",""",
            ),
            (
                """\t\t\tsw_ft_entry->bytes_aggregated,
\t\t\tqdf_do_div(sw_ft_entry->bytes_aggregated,
\t\t\t\t   sw_ft_entry->flush_count));""",
                """\t\t\tsw_ft_entry->bytes_aggregated,
\t\t\tsw_ft_entry->flush_count ?
\t\t\t\tqdf_do_div(sw_ft_entry->bytes_aggregated,
\t\t\t\t\t   sw_ft_entry->flush_count) :
\t\t\t\t(uint64_t)0);""",
            ),
            (
                """QDF_STATUS dp_rx_fisa_flush_by_ctx_id(struct dp_soc *soc, int napi_id)
{
\tstruct dp_rx_fst *fisa_hdl = soc->rx_fst;
\tstruct dp_fisa_rx_sw_ft *sw_ft_entry =
\t\t(struct dp_fisa_rx_sw_ft *)fisa_hdl->base;
\tint ft_size = fisa_hdl->max_entries;
\tint i;

\tdp_rx_fisa_acquire_ft_lock(fisa_hdl, napi_id);""",
                """QDF_STATUS dp_rx_fisa_flush_by_ctx_id(struct dp_soc *soc, int napi_id)
{
\tstruct dp_rx_fst *fisa_hdl = soc->rx_fst;
\tstruct dp_fisa_rx_sw_ft *sw_ft_entry;
\tint ft_size;
\tint i;

\tif (!fisa_hdl || napi_id < 0 || napi_id >= MAX_REO_DEST_RINGS)
\t\treturn QDF_STATUS_E_INVAL;

\tsw_ft_entry = (struct dp_fisa_rx_sw_ft *)fisa_hdl->base;
\tft_size = fisa_hdl->max_entries;

\tdp_rx_fisa_acquire_ft_lock(fisa_hdl, napi_id);""",
            ),
            (
                """QDF_STATUS dp_rx_fisa_flush_by_vdev_id(struct dp_soc *soc, uint8_t vdev_id)
{
\tstruct dp_rx_fst *fisa_hdl = soc->rx_fst;
\tstruct dp_fisa_rx_sw_ft *sw_ft_entry =
\t\t(struct dp_fisa_rx_sw_ft *)fisa_hdl->base;
\tint ft_size = fisa_hdl->max_entries;
\tint i;
\tstruct dp_vdev *vdev;
\tuint8_t reo_id;

\tvdev = dp_vdev_get_ref_by_id(soc, vdev_id, DP_MOD_ID_RX);""",
                """QDF_STATUS dp_rx_fisa_flush_by_vdev_id(struct dp_soc *soc, uint8_t vdev_id)
{
\tstruct dp_rx_fst *fisa_hdl = soc->rx_fst;
\tstruct dp_fisa_rx_sw_ft *sw_ft_entry;
\tint ft_size;
\tint i;
\tstruct dp_vdev *vdev;
\tuint8_t reo_id;

\tif (!fisa_hdl)
\t\treturn QDF_STATUS_E_INVAL;

\tsw_ft_entry = (struct dp_fisa_rx_sw_ft *)fisa_hdl->base;
\tft_size = fisa_hdl->max_entries;

\tvdev = dp_vdev_get_ref_by_id(soc, vdev_id, DP_MOD_ID_RX);""",
            ),
        ],
    )

    # 9. core/pld/src/pld_common.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/pld/src/pld_common.c",
        "COS17_R7_W4_PLD_COMMON_FIX",
        "pld_common.c: clear pld_ctx before kfree and guard NULL info in pld_get_soc_info",
        [
            (
                """\tkfree(pld_context);

\tpld_ctx = NULL;
}""",
                """\t/* COS17_R7_W4_PLD_COMMON_FIX */
\tpld_ctx = NULL;

\tkfree(pld_context);
}""",
            ),
            (
                """int pld_get_soc_info(struct device *dev, struct pld_soc_info *info)
{
\tint ret = 0;
\tmemset(info, 0, sizeof(*info));""",
                """int pld_get_soc_info(struct device *dev, struct pld_soc_info *info)
{
\tint ret = 0;

\tif (!info)
\t\treturn -EINVAL;

\tmemset(info, 0, sizeof(*info));""",
            ),
        ],
    )

    # 10. core/pld/src/pld_ipci.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/pld/src/pld_ipci.c",
        "COS17_R7_W4_PLD_IPCI_FIX",
        "pld_ipci.c: guard pld_context/ops/config NULLs, probe rollback, and idle_shutdown callback check",
        [
            (
                """\tpld_context = pld_get_global_context();
\tif (!pld_context) {
\t\tret = -ENODEV;
\t\tgoto out;
\t}

\tret = pld_add_dev(pld_context, dev, NULL, PLD_BUS_TYPE_IPCI);
\tif (ret)
\t\tgoto out;

\treturn pld_context->ops->probe(dev, PLD_BUS_TYPE_IPCI,
\t\t\t\t       NULL, NULL);

out:
\treturn ret;""",
                """\t/* COS17_R7_W4_PLD_IPCI_FIX */
\tpld_context = pld_get_global_context();
\tif (!pld_context || !pld_context->ops || !pld_context->ops->probe) {
\t\tret = -ENODEV;
\t\tgoto out;
\t}

\tret = pld_add_dev(pld_context, dev, NULL, PLD_BUS_TYPE_IPCI);
\tif (ret)
\t\tgoto out;

\tret = pld_context->ops->probe(dev, PLD_BUS_TYPE_IPCI,
\t\t\t\t      NULL, NULL);
\tif (ret)
\t\tpld_del_dev(pld_context, dev);

out:
\treturn ret;""",
            ),
            (
                """static int pld_ipci_reinit(struct device *dev)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();
\tif (pld_context->ops->reinit)
\t\treturn pld_context->ops->reinit(dev, PLD_BUS_TYPE_IPCI,
\t\t\t\t\t\tNULL, NULL);

\treturn -ENODEV;
}""",
                """static int pld_ipci_reinit(struct device *dev)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();
\tif (pld_context && pld_context->ops && pld_context->ops->reinit)
\t\treturn pld_context->ops->reinit(dev, PLD_BUS_TYPE_IPCI,
\t\t\t\t\t\tNULL, NULL);

\treturn -ENODEV;
}""",
            ),
            (
                """static void pld_ipci_shutdown(struct device *dev)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();
\tif (pld_context->ops->shutdown)
\t\tpld_context->ops->shutdown(dev, PLD_BUS_TYPE_IPCI);
}""",
                """static void pld_ipci_shutdown(struct device *dev)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();
\tif (pld_context && pld_context->ops && pld_context->ops->shutdown)
\t\tpld_context->ops->shutdown(dev, PLD_BUS_TYPE_IPCI);
}""",
            ),
            (
                """static void pld_ipci_crash_shutdown(void *dev)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();
\tif (pld_context->ops->crash_shutdown)
\t\tpld_context->ops->crash_shutdown(dev, PLD_BUS_TYPE_IPCI);
}""",
                """static void pld_ipci_crash_shutdown(void *dev)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();
\tif (pld_context && pld_context->ops &&
\t    pld_context->ops->crash_shutdown)
\t\tpld_context->ops->crash_shutdown(dev, PLD_BUS_TYPE_IPCI);
}""",
            ),
            (
                """static int pld_ipci_pm_suspend(struct device *dev)
{
\tstruct pld_context *pld_context;
\tpm_message_t state;

\tstate.event = PM_EVENT_SUSPEND;
\tpld_context = pld_get_global_context();
\treturn pld_context->ops->suspend(dev, PLD_BUS_TYPE_IPCI, state);
}""",
                """static int pld_ipci_pm_suspend(struct device *dev)
{
\tstruct pld_context *pld_context;
\tpm_message_t state;

\tstate.event = PM_EVENT_SUSPEND;
\tpld_context = pld_get_global_context();
\tif (!pld_context || !pld_context->ops || !pld_context->ops->suspend)
\t\treturn -ENODEV;
\treturn pld_context->ops->suspend(dev, PLD_BUS_TYPE_IPCI, state);
}""",
            ),
            (
                """static int pld_ipci_pm_resume(struct device *dev)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();
\treturn pld_context->ops->resume(dev, PLD_BUS_TYPE_IPCI);
}""",
                """static int pld_ipci_pm_resume(struct device *dev)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();
\tif (!pld_context || !pld_context->ops || !pld_context->ops->resume)
\t\treturn -ENODEV;
\treturn pld_context->ops->resume(dev, PLD_BUS_TYPE_IPCI);
}""",
            ),
            (
                """static int pld_ipci_idle_shutdown_cb(struct device *dev)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();

\tif (!pld_context)
\t\treturn -EINVAL;

\tif (pld_context->ops->shutdown)
\t\treturn pld_context->ops->idle_shutdown(dev,
\t\t\t\t\t\t       PLD_BUS_TYPE_IPCI);

\treturn -ENODEV;
}""",
                """static int pld_ipci_idle_shutdown_cb(struct device *dev)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();

\tif (!pld_context || !pld_context->ops)
\t\treturn -EINVAL;

\tif (pld_context->ops->idle_shutdown)
\t\treturn pld_context->ops->idle_shutdown(dev,
\t\t\t\t\t\t       PLD_BUS_TYPE_IPCI);

\treturn -ENODEV;
}""",
            ),
            (
                """static int pld_ipci_set_thermal_state(struct device *dev,
\t\t\t\t      unsigned long thermal_state,
\t\t\t\t      int mon_id)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();
\tif (!pld_context)
\t\treturn -EINVAL;""",
                """static int pld_ipci_set_thermal_state(struct device *dev,
\t\t\t\t      unsigned long thermal_state,
\t\t\t\t      int mon_id)
{
\tstruct pld_context *pld_context;

\tpld_context = pld_get_global_context();
\tif (!pld_context || !pld_context->ops)
\t\treturn -EINVAL;""",
            ),
            (
                """\tif (!dev)
\t\treturn -ENODEV;

\tcfg.num_ce_tgt_cfg = config->num_ce_tgt_cfg;""",
                """\tif (!dev)
\t\treturn -ENODEV;

\tif (!config)
\t\treturn -EINVAL;

\tcfg.num_ce_tgt_cfg = config->num_ce_tgt_cfg;""",
            ),
        ],
    )

    # 11. core/sap/src/sap_api_link_cntl.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sap/src/sap_api_link_cntl.c",
        "COS17_R7_W4_SAP_LINK_CNTL_FIX",
        "sap_api_link_cntl.c: clamp RSN IE copy and check prsnIE/sap_ctx->vdev NULL",
        [
            (
                """\tsap_ctx->nStaWPARSnReqIeLength = csr_roam_info->rsnIELen;
\tif (sap_ctx->nStaWPARSnReqIeLength)
\t\tqdf_mem_copy(sap_ctx->pStaWpaRsnReqIE, csr_roam_info->prsnIE,
\t\t\t     sap_ctx->nStaWPARSnReqIeLength);""",
                """\t/* COS17_R7_W4_SAP_LINK_CNTL_FIX */
\tif (csr_roam_info->rsnIELen && csr_roam_info->prsnIE) {
\t\tsap_ctx->nStaWPARSnReqIeLength =
\t\t\t(uint32_t)QDF_MIN((size_t)csr_roam_info->rsnIELen,
\t\t\t\t\t  sizeof(sap_ctx->pStaWpaRsnReqIE));
\t\tqdf_mem_copy(sap_ctx->pStaWpaRsnReqIE, csr_roam_info->prsnIE,
\t\t\t     sap_ctx->nStaWPARSnReqIeLength);
\t} else {
\t\tsap_ctx->nStaWPARSnReqIeLength = 0;
\t}""",
            ),
            (
                """\t\tsap_ctx->nStaWPARSnReqIeLength = csr_roam_info->rsnIELen;
\t\tif (sap_ctx->nStaWPARSnReqIeLength)
\t\t\tqdf_mem_copy(sap_ctx->pStaWpaRsnReqIE,
\t\t\t\t     csr_roam_info->prsnIE,
\t\t\t\t     sap_ctx->nStaWPARSnReqIeLength);""",
                """\t\tif (csr_roam_info->rsnIELen && csr_roam_info->prsnIE) {
\t\t\tsap_ctx->nStaWPARSnReqIeLength =
\t\t\t\t(uint32_t)QDF_MIN(
\t\t\t\t\t(size_t)csr_roam_info->rsnIELen,
\t\t\t\t\tsizeof(sap_ctx->pStaWpaRsnReqIE));
\t\t\tqdf_mem_copy(sap_ctx->pStaWpaRsnReqIE,
\t\t\t\t     csr_roam_info->prsnIE,
\t\t\t\t     sap_ctx->nStaWPARSnReqIeLength);
\t\t} else {
\t\t\tsap_ctx->nStaWPARSnReqIeLength = 0;
\t\t}""",
            ),
            (
                """\t\t\tif (sap_ctx->vdev->vdev_mlme.vdev_opmode ==
\t\t\t    QDF_P2P_GO_MODE &&""",
                """\t\t\tif (sap_ctx->vdev &&
\t\t\t    sap_ctx->vdev->vdev_mlme.vdev_opmode ==
\t\t\t    QDF_P2P_GO_MODE &&""",
            ),
        ],
    )

    # 12. core/sap/src/sap_ch_select.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sap/src/sap_ch_select.c",
        "COS17_R7_W4_SAP_CH_SELECT_FIX",
        "sap_ch_select.c: fix avoid IE len check, spectrum OOB indices, and best_chan_freq typo",
        [
            (
                """\t\tif (temp_ptr) {
\t\t\tavoid_ch_ie = (struct sAvoidChannelIE *)temp_ptr;
\t\t\tif (avoid_ch_ie->type !=
\t\t\t\t\tQCOM_VENDOR_IE_MCC_AVOID_CH) {""",
                """\t\t/* COS17_R7_W4_SAP_CH_SELECT_FIX */
\t\tif (temp_ptr) {
\t\t\tavoid_ch_ie = (struct sAvoidChannelIE *)temp_ptr;
\t\t\tif (temp_ptr[1] <
\t\t\t    (sizeof(struct sAvoidChannelIE) - 2) ||
\t\t\t    avoid_ch_ie->type !=
\t\t\t\t\tQCOM_VENDOR_IE_MCC_AVOID_CH) {""",
            ),
            (
                """\t\t/* no other freq left for 80 Mhz operation in spectrum */
\t\tif (j + 3 > pSpectInfoParams->numSpectChans)
\t\t\tcontinue;""",
                """\t\t/* no other freq left for 80 Mhz operation in spectrum */
\t\tif (j + 3 >= pSpectInfoParams->numSpectChans)
\t\t\tcontinue;""",
            ),
            (
                """\t\t/* no other freq left for 160 Mhz operation in spectrum */
\t\tif (j + 7 > pSpectInfoParams->numSpectChans)
\t\t\tcontinue;""",
                """\t\t/* no other freq left for 160 Mhz operation in spectrum */
\t\tif (j + 7 >= pSpectInfoParams->numSpectChans)
\t\t\tcontinue;""",
            ),
            (
                """\t\tif (j == pSpectInfoParams->numSpectChans)
\t\t\tcontinue;

\t\tif (!((pSpectInfo[j].chan_freq + 20) ==
\t\t       pSpectInfo[j + 4].chan_freq)) {
\t\t\tpSpectInfo[j].weight = SAP_ACS_WEIGHT_MAX * 2;
\t\t\tcontinue;
\t\t}
\t\t/*
\t\t * check if there is another channel combination possiblity
\t\t * e.g., {1, 5} & {5, 9}
\t\t */
\t\tif ((pSpectInfo[j + 4].chan_freq + 20) ==
\t\t     pSpectInfo[j + 8].chan_freq) {""",
                """\t\tif (j + 4 >= pSpectInfoParams->numSpectChans) {
\t\t\tif (j < pSpectInfoParams->numSpectChans)
\t\t\t\tpSpectInfo[j].weight = SAP_ACS_WEIGHT_MAX * 2;
\t\t\tcontinue;
\t\t}

\t\tif (!((pSpectInfo[j].chan_freq + 20) ==
\t\t       pSpectInfo[j + 4].chan_freq)) {
\t\t\tpSpectInfo[j].weight = SAP_ACS_WEIGHT_MAX * 2;
\t\t\tcontinue;
\t\t}
\t\t/*
\t\t * check if there is another channel combination possiblity
\t\t * e.g., {1, 5} & {5, 9}
\t\t */
\t\tif (j + 8 < pSpectInfoParams->numSpectChans &&
\t\t    (pSpectInfo[j + 4].chan_freq + 20) ==
\t\t     pSpectInfo[j + 8].chan_freq) {""",
            ),
            (
                """\tfor (i = HT40MINUS_2G_CH_START; i <= ht40plus2gendch; i++) {
\t\tchan_freq = wlan_reg_legacy_chan_to_freq(mac_ctx->pdev, i);
\t\tfor (j = 0; j < pSpectInfoParams->numSpectChans; j++) {
\t\t\tif (pSpectInfo[j].chan_freq == chan_freq &&
\t\t\t\t((pSpectInfo[j].chan_freq + 20) !=
\t\t\t\t\tpSpectInfo[j + 4].chan_freq) &&
\t\t\t\t((pSpectInfo[j].chan_freq - 20) !=
\t\t\t\t\tpSpectInfo[j - 4].chan_freq))
\t\t\t\tpSpectInfo[j].weight = SAP_ACS_WEIGHT_MAX * 2;
\t\t}
\t}
\tfor (i = ht40plus2gendch + 1; i <= HT40MINUS_2G_CH_END; i++) {
\t\tchan_freq = wlan_reg_legacy_chan_to_freq(mac_ctx->pdev, i);
\t\tfor (j = 0; j < pSpectInfoParams->numSpectChans; j++) {
\t\t\tif (pSpectInfo[j].chan_freq == chan_freq &&
\t\t\t\t(pSpectInfo[j].chan_freq - 20) !=
\t\t\t\t\tpSpectInfo[j - 4].chan_freq)
\t\t\t\tpSpectInfo[j].weight = SAP_ACS_WEIGHT_MAX * 2;
\t\t}
\t}""",
                """\tfor (i = HT40MINUS_2G_CH_START; i <= ht40plus2gendch; i++) {
\t\tchan_freq = wlan_reg_legacy_chan_to_freq(mac_ctx->pdev, i);
\t\tfor (j = 0; j < pSpectInfoParams->numSpectChans; j++) {
\t\t\tif (pSpectInfo[j].chan_freq == chan_freq &&
\t\t\t    (j + 4 >= pSpectInfoParams->numSpectChans ||
\t\t\t     (pSpectInfo[j].chan_freq + 20) !=
\t\t\t\t\tpSpectInfo[j + 4].chan_freq) &&
\t\t\t    (j < 4 ||
\t\t\t     (pSpectInfo[j].chan_freq - 20) !=
\t\t\t\t\tpSpectInfo[j - 4].chan_freq))
\t\t\t\tpSpectInfo[j].weight = SAP_ACS_WEIGHT_MAX * 2;
\t\t}
\t}
\tfor (i = ht40plus2gendch + 1; i <= HT40MINUS_2G_CH_END; i++) {
\t\tchan_freq = wlan_reg_legacy_chan_to_freq(mac_ctx->pdev, i);
\t\tfor (j = 0; j < pSpectInfoParams->numSpectChans; j++) {
\t\t\tif (pSpectInfo[j].chan_freq == chan_freq &&
\t\t\t    (j < 4 ||
\t\t\t     (pSpectInfo[j].chan_freq - 20) !=
\t\t\t\t\tpSpectInfo[j - 4].chan_freq))
\t\t\t\tpSpectInfo[j].weight = SAP_ACS_WEIGHT_MAX * 2;
\t\t}
\t}""",
            ),
            (
                """\t\t/* no other freq left for 40 Mhz operation in spectrum */
\t\tif (j + 1 > pSpectInfoParams->numSpectChans)
\t\t\tcontinue;""",
                """\t\t/* no other freq left for 40 Mhz operation in spectrum */
\t\tif (j + 1 >= pSpectInfoParams->numSpectChans)
\t\t\tcontinue;""",
            ),
            (
                """\t\t\tif (pspect_info[i].chan_freq == (best_chan_freq - 20))
\t\t\t\tweight_below = pspect_info[i].weight;
\t\t\tif (pspect_info[i].chan_freq == (best_ch_num + 20))
\t\t\t\tweight_above = pspect_info[i].weight;""",
                """\t\t\tif (pspect_info[i].chan_freq == (best_chan_freq - 20))
\t\t\t\tweight_below = pspect_info[i].weight;
\t\t\tif (pspect_info[i].chan_freq == (best_chan_freq + 20))
\t\t\t\tweight_above = pspect_info[i].weight;""",
            ),
        ],
    )

    # 13. core/sap/src/sap_fsm.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sap/src/sap_fsm.c",
        "COS17_R7_W4_SAP_FSM_FIX",
        "sap_fsm.c: guard sap_ctx/session_id/ACL/rates bounds and OWE IE leak",
        [
            (
                """\tfor (i = 0; i < SAP_MAX_NUM_SESSION; i++) {
\t\tsap_ctx = mac_ctx->sap.sapCtxList[i].sap_context;
\t\tif (QDF_P2P_GO_MODE == mac_ctx->sap.sapCtxList[i].sapPersona &&
\t\t    sap_ctx->sessionId == vdev_id) {""",
                """\t/* COS17_R7_W4_SAP_FSM_FIX */
\tfor (i = 0; i < SAP_MAX_NUM_SESSION; i++) {
\t\tsap_ctx = mac_ctx->sap.sapCtxList[i].sap_context;
\t\tif (sap_ctx &&
\t\t    QDF_P2P_GO_MODE == mac_ctx->sap.sapCtxList[i].sapPersona &&
\t\t    sap_ctx->sessionId == vdev_id) {""",
            ),
            (
                """QDF_STATUS sap_set_session_param(mac_handle_t mac_handle,
\t\t\t\t struct sap_context *sapctx,
\t\t\t\t uint32_t session_id)
{
\tstruct mac_context *mac_ctx = MAC_CONTEXT(mac_handle);
\tint i;

\tsapctx->sessionId = session_id;""",
                """QDF_STATUS sap_set_session_param(mac_handle_t mac_handle,
\t\t\t\t struct sap_context *sapctx,
\t\t\t\t uint32_t session_id)
{
\tstruct mac_context *mac_ctx = MAC_CONTEXT(mac_handle);
\tint i;

\tif (!sapctx || session_id >= SAP_MAX_NUM_SESSION) {
\t\tsap_err("Invalid sapctx or session_id %u", session_id);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tsapctx->sessionId = session_id;""",
            ),
            (
                """\t\t\tif (!sap_save_owe_pending_assoc_ind(sap_ctx,
\t\t\t\t\t csr_roaminfo->owe_pending_assoc_ind)) {
\t\t\t\tsap_err("Failed to save assoc ind");
\t\t\t\tqdf_mem_free(csr_roaminfo->
\t\t\t\t\t     owe_pending_assoc_ind);
\t\t\t\tcsr_roaminfo->owe_pending_assoc_ind = NULL;
\t\t\t\treturn QDF_STATUS_E_INVAL;
\t\t\t}""",
                """\t\t\tif (!sap_save_owe_pending_assoc_ind(sap_ctx,
\t\t\t\t\t csr_roaminfo->owe_pending_assoc_ind)) {
\t\t\t\tsap_err("Failed to save assoc ind");
\t\t\t\tqdf_mem_free(assoc_ind->owe_ie);
\t\t\t\tassoc_ind->owe_ie = NULL;
\t\t\t\tassoc_ind->owe_ie_len = 0;
\t\t\t\tqdf_mem_free(csr_roaminfo->
\t\t\t\t\t     owe_pending_assoc_ind);
\t\t\t\tcsr_roaminfo->owe_pending_assoc_ind = NULL;
\t\t\t\treturn QDF_STATUS_E_INVAL;
\t\t\t}""",
            ),
            (
                """\tif (config->supported_rates.numRates) {
\t\tqdf_mem_copy(profile->supported_rates.rate,
\t\t\t\tconfig->supported_rates.rate,
\t\t\t\tconfig->supported_rates.numRates);
\t\tprofile->supported_rates.numRates =
\t\t\tconfig->supported_rates.numRates;
\t}

\tif (config->extended_rates.numRates) {
\t\tqdf_mem_copy(profile->extended_rates.rate,
\t\t\t\tconfig->extended_rates.rate,
\t\t\t\tconfig->extended_rates.numRates);
\t\tprofile->extended_rates.numRates =
\t\t\tconfig->extended_rates.numRates;
\t}""",
                """\tif (config->supported_rates.numRates) {
\t\tprofile->supported_rates.numRates =
\t\t\tQDF_MIN(config->supported_rates.numRates,
\t\t\t\t(uint8_t)sizeof(profile->supported_rates.rate));
\t\tqdf_mem_copy(profile->supported_rates.rate,
\t\t\t     config->supported_rates.rate,
\t\t\t     profile->supported_rates.numRates);
\t}

\tif (config->extended_rates.numRates) {
\t\tprofile->extended_rates.numRates =
\t\t\tQDF_MIN(config->extended_rates.numRates,
\t\t\t\t(uint8_t)sizeof(profile->extended_rates.rate));
\t\tqdf_mem_copy(profile->extended_rates.rate,
\t\t\t     config->extended_rates.rate,
\t\t\t     profile->extended_rates.numRates);
\t}""",
            ),
            (
                """\tif (!macList || *size > MAX_ACL_MAC_ADDRESS) {
\t\tsap_debug("either buffer is NULL or size = %d is incorrect",
\t\t\t  *size);
\t\treturn;
\t}""",
                """\tif (!macList || !size || !peerMac || *size >= MAX_ACL_MAC_ADDRESS) {
\t\tsap_debug("either buffer is NULL or size = %d is incorrect",
\t\t\t  size ? *size : -1);
\t\treturn;
\t}""",
            ),
            (
                """\tif ((!macList) || (*size == 0) ||
\t\t\t\t\t(*size > MAX_ACL_MAC_ADDRESS)) {
\t\tsap_err("either buffer is NULL or size %d is incorrect",
\t\t\t *size);
\t\treturn;
\t}""",
                """\tif (!macList || !size || *size == 0 ||
\t    *size > MAX_ACL_MAC_ADDRESS || index >= *size) {
\t\tsap_err("either buffer is NULL or size %d is incorrect",
\t\t\tsize ? *size : -1);
\t\treturn;
\t}""",
            ),
        ],
    )

    # 14. core/sap/src/sap_module.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sap/src/sap_module.c",
        "COS17_R7_W4_SAP_MODULE_FIX",
        "sap_module.c: validate sessionId in wlansap_start_bss and fix wlansap_clear_acl off-by-one/OOB",
        [
            (
                """\tpmac->sap.SapDfsInfo.sap_ch_switch_mode = sap_chanswitch_mode;
\tpmac->sap.sapCtxList[sap_ctx->sessionId].sap_context = sap_ctx;
\tpmac->sap.sapCtxList[sap_ctx->sessionId].sapPersona =
\t\tsap_ctx->csr_roamProfile.csrPersona;""",
                """\t/* COS17_R7_W4_SAP_MODULE_FIX */
\tpmac->sap.SapDfsInfo.sap_ch_switch_mode = sap_chanswitch_mode;
\tif (sap_ctx->sessionId >= SAP_MAX_NUM_SESSION) {
\t\tsap_err("Invalid sessionId %u", sap_ctx->sessionId);
\t\tqdf_status = QDF_STATUS_E_INVAL;
\t\tgoto fail;
\t}
\tpmac->sap.sapCtxList[sap_ctx->sessionId].sap_context = sap_ctx;
\tpmac->sap.sapCtxList[sap_ctx->sessionId].sapPersona =
\t\tsap_ctx->csr_roamProfile.csrPersona;""",
            ),
            (
                """\tfor (i = 0; i < (sap_ctx->nDenyMac - 1); i++) {
\t\tqdf_mem_zero((sap_ctx->denyMacList + i)->bytes,
\t\t\t     QDF_MAC_ADDR_SIZE);
\t}

\tsap_print_acl(sap_ctx->denyMacList, sap_ctx->nDenyMac);
\tsap_ctx->nDenyMac = 0;

\tfor (i = 0; i < (sap_ctx->nAcceptMac - 1); i++) {
\t\tqdf_mem_zero((sap_ctx->acceptMacList + i)->bytes,
\t\t\t     QDF_MAC_ADDR_SIZE);
\t}""",
                """\tfor (i = 0; i < sap_ctx->nDenyMac && i < MAX_ACL_MAC_ADDRESS; i++) {
\t\tqdf_mem_zero((sap_ctx->denyMacList + i)->bytes,
\t\t\t     QDF_MAC_ADDR_SIZE);
\t}

\tsap_print_acl(sap_ctx->denyMacList, sap_ctx->nDenyMac);
\tsap_ctx->nDenyMac = 0;

\tfor (i = 0; i < sap_ctx->nAcceptMac && i < MAX_ACL_MAC_ADDRESS; i++) {
\t\tqdf_mem_zero((sap_ctx->acceptMacList + i)->bytes,
\t\t\t     QDF_MAC_ADDR_SIZE);
\t}""",
            ),
        ],
    )

    # 15. core/wma/src/wma_fips_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_fips_api.c",
        "COS17_R7_W4_WMA_FIPS_FIX",
        "wma_fips_api.c: zero-init wmi_host_fips_event_param on stack",
        [
            (
                """\twmi_unified_t wmi_handle;
\tstruct wmi_host_fips_event_param param;
\twma_fips_cb callback;""",
                """\twmi_unified_t wmi_handle;
\t/* COS17_R7_W4_WMA_FIPS_FIX */
\tstruct wmi_host_fips_event_param param = {0};
\twma_fips_cb callback;""",
            ),
        ],
    )

    # 16. core/wma/src/wma_nan_datapath.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_nan_datapath.c",
        "COS17_R7_W4_WMA_NAN_DP_FIX",
        "wma_nan_datapath.c: validate soc and smesessionId in wma_add_sta_ndi_mode",
        [
            (
                """\tQDF_STATUS status;
\tstruct wma_txrx_node *iface;

\tiface = &wma->interfaces[add_sta->smesessionId];""",
                """\tQDF_STATUS status;
\tstruct wma_txrx_node *iface;

\t/* COS17_R7_W4_WMA_NAN_DP_FIX */
\tif (!soc || add_sta->smesessionId >= wma->max_bssid) {
\t\twma_err("Invalid soc or vdev_id %d", add_sta->smesessionId);
\t\tadd_sta->status = QDF_STATUS_E_INVAL;
\t\tgoto send_rsp;
\t}

\tiface = &wma->interfaces[add_sta->smesessionId];""",
            ),
        ],
    )

    # 17. core/wma/src/wma_twt.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_twt.c",
        "COS17_R7_W4_WMA_TWT_FIX",
        "wma_twt.c: zero-init enable param, check extract errors, and free param on TWT error paths",
        [
            (
                """int wma_twt_en_complete_event_handler(void *handle,
\t\t\t\t      uint8_t *event, uint32_t len)
{
\tstruct wmi_twt_enable_complete_event_param param;""",
                """int wma_twt_en_complete_event_handler(void *handle,
\t\t\t\t      uint8_t *event, uint32_t len)
{
\t/* COS17_R7_W4_WMA_TWT_FIX */
\tstruct wmi_twt_enable_complete_event_param param = {0};""",
            ),
            (
                """\twma_debug("TWT: Received TWT enable comp event, status:%d", status);

\tif (mac->sme.twt_enable_cb)
\t\tmac->sme.twt_enable_cb(mac->hdd_handle, &param);""",
                """\twma_debug("TWT: Received TWT enable comp event, status:%d", status);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn -EINVAL;

\tif (mac->sme.twt_enable_cb)
\t\tmac->sme.twt_enable_cb(mac->hdd_handle, &param);""",
            ),
            (
                """\tstatus = wmi_extract_twt_del_dialog_comp_event(wmi_handle, event,
\t\t\t\t\t\t       param);
\twma_debug("TWT: Extract TWT del dlg comp event, status:%d", status);

\tsme_msg.type = eWNI_SME_TWT_DEL_DIALOG_EVENT;
\tsme_msg.bodyptr = param;
\tsme_msg.bodyval = 0;
\tstatus = scheduler_post_message(QDF_MODULE_ID_WMA,
\t\t\t\t\tQDF_MODULE_ID_SME,
\t\t\t\t\tQDF_MODULE_ID_SME, &sme_msg);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn -EINVAL;""",
                """\tstatus = wmi_extract_twt_del_dialog_comp_event(wmi_handle, event,
\t\t\t\t\t\t       param);
\twma_debug("TWT: Extract TWT del dlg comp event, status:%d", status);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(param);
\t\treturn -EINVAL;
\t}

\tsme_msg.type = eWNI_SME_TWT_DEL_DIALOG_EVENT;
\tsme_msg.bodyptr = param;
\tsme_msg.bodyval = 0;
\tstatus = scheduler_post_message(QDF_MODULE_ID_WMA,
\t\t\t\t\tQDF_MODULE_ID_SME,
\t\t\t\t\tQDF_MODULE_ID_SME, &sme_msg);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(param);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\twma_debug("TWT: Extract pause dialog comp event status:%d", status);

\tsme_msg.type = eWNI_SME_TWT_PAUSE_DIALOG_EVENT;
\tsme_msg.bodyptr = param;
\tsme_msg.bodyval = 0;
\tstatus = scheduler_post_message(QDF_MODULE_ID_WMA,
\t\t\t\t\tQDF_MODULE_ID_SME,
\t\t\t\t\tQDF_MODULE_ID_SME, &sme_msg);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn -EINVAL;""",
                """\twma_debug("TWT: Extract pause dialog comp event status:%d", status);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(param);
\t\treturn -EINVAL;
\t}

\tsme_msg.type = eWNI_SME_TWT_PAUSE_DIALOG_EVENT;
\tsme_msg.bodyptr = param;
\tsme_msg.bodyval = 0;
\tstatus = scheduler_post_message(QDF_MODULE_ID_WMA,
\t\t\t\t\tQDF_MODULE_ID_SME,
\t\t\t\t\tQDF_MODULE_ID_SME, &sme_msg);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(param);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\twma_debug("TWT: Extract nudge dialog comp event status:%d", status);

\tsme_msg.type = eWNI_SME_TWT_NUDGE_DIALOG_EVENT;
\tsme_msg.bodyptr = param;
\tsme_msg.bodyval = 0;
\tstatus = scheduler_post_message(QDF_MODULE_ID_WMA,
\t\t\t\t\tQDF_MODULE_ID_SME,
\t\t\t\t\tQDF_MODULE_ID_SME, &sme_msg);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn -EINVAL;""",
                """\twma_debug("TWT: Extract nudge dialog comp event status:%d", status);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(param);
\t\treturn -EINVAL;
\t}

\tsme_msg.type = eWNI_SME_TWT_NUDGE_DIALOG_EVENT;
\tsme_msg.bodyptr = param;
\tsme_msg.bodyval = 0;
\tstatus = scheduler_post_message(QDF_MODULE_ID_WMA,
\t\t\t\t\tQDF_MODULE_ID_SME,
\t\t\t\t\tQDF_MODULE_ID_SME, &sme_msg);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(param);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\twma_debug("Extract Notify event status:%d", status);

\tsme_msg.type = eWNI_SME_TWT_NOTIFY_EVENT;
\tsme_msg.bodyptr = param;
\tsme_msg.bodyval = 0;
\tstatus = scheduler_post_message(QDF_MODULE_ID_WMA,
\t\t\t\t\tQDF_MODULE_ID_SME,
\t\t\t\t\tQDF_MODULE_ID_SME, &sme_msg);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn -EINVAL;""",
                """\twma_debug("Extract Notify event status:%d", status);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(param);
\t\treturn -EINVAL;
\t}

\tsme_msg.type = eWNI_SME_TWT_NOTIFY_EVENT;
\tsme_msg.bodyptr = param;
\tsme_msg.bodyval = 0;
\tstatus = scheduler_post_message(QDF_MODULE_ID_WMA,
\t\t\t\t\tQDF_MODULE_ID_SME,
\t\t\t\t\tQDF_MODULE_ID_SME, &sme_msg);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(param);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\twma_debug("TWT: Extract resume dialog comp event status:%d", status);

\tsme_msg.type = eWNI_SME_TWT_RESUME_DIALOG_EVENT;
\tsme_msg.bodyptr = param;
\tsme_msg.bodyval = 0;
\tstatus = scheduler_post_message(QDF_MODULE_ID_WMA,
\t\t\t\t\tQDF_MODULE_ID_SME,
\t\t\t\t\tQDF_MODULE_ID_SME, &sme_msg);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn -EINVAL;""",
                """\twma_debug("TWT: Extract resume dialog comp event status:%d", status);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(param);
\t\treturn -EINVAL;
\t}

\tsme_msg.type = eWNI_SME_TWT_RESUME_DIALOG_EVENT;
\tsme_msg.bodyptr = param;
\tsme_msg.bodyval = 0;
\tstatus = scheduler_post_message(QDF_MODULE_ID_WMA,
\t\t\t\t\tQDF_MODULE_ID_SME,
\t\t\t\t\tQDF_MODULE_ID_SME, &sme_msg);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(param);
\t\treturn -EINVAL;
\t}""",
            ),
        ],
    )

    # 18. core/wma/src/wma_he.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_he.c",
        "COS17_R7_W4_WMA_HE_FIX",
        "wma_he.c: guard NULL he_cap and copy full byte sizes of phy_cap and ppet16_ppet8_ru3_ru0",
        [
            (
                """QDF_STATUS wma_get_he_capabilities(struct he_capability *he_cap)
{
\ttp_wma_handle wma_handle;

\twma_handle = cds_get_context(QDF_MODULE_ID_WMA);
\tif (!wma_handle) {
\t\twma_err("Invalid WMA handle");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tqdf_mem_copy(he_cap->phy_cap,
\t\t     &wma_handle->he_cap.phy_cap,
\t\t     WMI_MAX_HECAP_PHY_SIZE);
\the_cap->mac_cap = wma_handle->he_cap.mac_cap;
\the_cap->mcs = wma_handle->he_cap.mcs;

\the_cap->ppet.numss_m1 = wma_handle->he_cap.ppet.numss_m1;
\the_cap->ppet.ru_bit_mask = wma_handle->he_cap.ppet.ru_bit_mask;
\tqdf_mem_copy(&he_cap->ppet.ppet16_ppet8_ru3_ru0,
\t\t     &wma_handle->he_cap.ppet.ppet16_ppet8_ru3_ru0,
\t\t     WMI_MAX_NUM_SS);""",
                """QDF_STATUS wma_get_he_capabilities(struct he_capability *he_cap)
{
\ttp_wma_handle wma_handle;

\t/* COS17_R7_W4_WMA_HE_FIX */
\tif (!he_cap) {
\t\twma_err("Invalid he_cap");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\twma_handle = cds_get_context(QDF_MODULE_ID_WMA);
\tif (!wma_handle) {
\t\twma_err("Invalid WMA handle");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tqdf_mem_copy(he_cap->phy_cap,
\t\t     &wma_handle->he_cap.phy_cap,
\t\t     sizeof(he_cap->phy_cap));
\the_cap->mac_cap = wma_handle->he_cap.mac_cap;
\the_cap->mcs = wma_handle->he_cap.mcs;

\the_cap->ppet.numss_m1 = wma_handle->he_cap.ppet.numss_m1;
\the_cap->ppet.ru_bit_mask = wma_handle->he_cap.ppet.ru_bit_mask;
\tqdf_mem_copy(&he_cap->ppet.ppet16_ppet8_ru3_ru0,
\t\t     &wma_handle->he_cap.ppet.ppet16_ppet8_ru3_ru0,
\t\t     sizeof(he_cap->ppet.ppet16_ppet8_ru3_ru0));""",
            ),
        ],
    )

    # 19. core/wma/src/wma_power.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_power.c",
        "COS17_R7_W4_WMA_POWER_FIX",
        "wma_power.c: validate vdev_id bounds, temperature fixed_param NULL, and clamp NOA descriptor count",
        [
            (
                """void wma_enable_sta_ps_mode(tpEnablePsParams ps_req)
{
\tuint32_t vdev_id = ps_req->sessionid;
\tQDF_STATUS ret;
\tenum powersave_mode power_config;
\tstruct wma_txrx_node *iface;
\tt_wma_handle *wma_handle;

\twma_handle = cds_get_context(QDF_MODULE_ID_WMA);
\tif (!wma_handle) {
\t\twma_err("wma handle is null");
\t\treturn;
\t}

\tiface = &wma_handle->interfaces[vdev_id];""",
                """void wma_enable_sta_ps_mode(tpEnablePsParams ps_req)
{
\tuint32_t vdev_id = ps_req->sessionid;
\tQDF_STATUS ret;
\tenum powersave_mode power_config;
\tstruct wma_txrx_node *iface;
\tt_wma_handle *wma_handle;

\t/* COS17_R7_W4_WMA_POWER_FIX */
\twma_handle = cds_get_context(QDF_MODULE_ID_WMA);
\tif (!wma_handle) {
\t\twma_err("wma handle is null");
\t\treturn;
\t}

\tif (vdev_id >= wma_handle->max_bssid) {
\t\twma_err("Invalid vdev_id %u", vdev_id);
\t\treturn;
\t}

\tiface = &wma_handle->interfaces[vdev_id];""",
            ),
            (
                """void wma_disable_sta_ps_mode(tpDisablePsParams ps_req)
{
\tQDF_STATUS ret;
\tuint32_t vdev_id = ps_req->sessionid;
\tstruct wma_txrx_node *iface;
\tt_wma_handle *wma_handle;

\twma_handle = cds_get_context(QDF_MODULE_ID_WMA);
\tif (!wma_handle) {
\t\twma_err("wma handle is null");
\t\treturn;
\t}

\tiface = &wma_handle->interfaces[vdev_id];""",
                """void wma_disable_sta_ps_mode(tpDisablePsParams ps_req)
{
\tQDF_STATUS ret;
\tuint32_t vdev_id = ps_req->sessionid;
\tstruct wma_txrx_node *iface;
\tt_wma_handle *wma_handle;

\twma_handle = cds_get_context(QDF_MODULE_ID_WMA);
\tif (!wma_handle) {
\t\twma_err("wma handle is null");
\t\treturn;
\t}

\tif (vdev_id >= wma_handle->max_bssid) {
\t\twma_err("Invalid vdev_id %u", vdev_id);
\t\treturn;
\t}

\tiface = &wma_handle->interfaces[vdev_id];""",
            ),
            (
                """void wma_enable_uapsd_mode(tp_wma_handle wma, tpEnableUapsdParams ps_req)
{
\tQDF_STATUS ret;
\tuint32_t vdev_id = ps_req->sessionid;
\tuint32_t uapsd_val = 0;
\tenum powersave_mode power_config = wma_get_power_config(wma);
\tstruct wma_txrx_node *iface = &wma->interfaces[vdev_id];""",
                """void wma_enable_uapsd_mode(tp_wma_handle wma, tpEnableUapsdParams ps_req)
{
\tQDF_STATUS ret;
\tuint32_t vdev_id = ps_req->sessionid;
\tuint32_t uapsd_val = 0;
\tenum powersave_mode power_config = wma_get_power_config(wma);
\tstruct wma_txrx_node *iface;

\tif (vdev_id >= wma->max_bssid) {
\t\twma_err("Invalid vdev_id %u", vdev_id);
\t\treturn;
\t}
\tiface = &wma->interfaces[vdev_id];""",
            ),
            (
                """\tuapsd_trigger_param.delay_interval =
\t\ttrigger_uapsd_params->delay_interval;

\tbssid = wma_get_vdev_bssid(wma_handle->interfaces[vdev_id].vdev);""",
                """\tuapsd_trigger_param.delay_interval =
\t\ttrigger_uapsd_params->delay_interval;

\tif (vdev_id >= wma_handle->max_bssid) {
\t\twma_err("Invalid vdev_id %u", vdev_id);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tbssid = wma_get_vdev_bssid(wma_handle->interfaces[vdev_id].vdev);""",
            ),
            (
                """QDF_STATUS wma_disable_uapsd_per_ac(tp_wma_handle wma_handle,
\t\t\t\t    uint32_t vdev_id, enum uapsd_ac ac)
{
\tQDF_STATUS ret;
\tuint8_t *bssid;
\tstruct wma_txrx_node *iface = &wma_handle->interfaces[vdev_id];
\tstruct sta_uapsd_params uapsd_trigger_param;
\tenum uapsd_up user_priority;""",
                """QDF_STATUS wma_disable_uapsd_per_ac(tp_wma_handle wma_handle,
\t\t\t\t    uint32_t vdev_id, enum uapsd_ac ac)
{
\tQDF_STATUS ret;
\tuint8_t *bssid;
\tstruct wma_txrx_node *iface;
\tstruct sta_uapsd_params uapsd_trigger_param;
\tenum uapsd_up user_priority;

\tif (vdev_id >= wma_handle->max_bssid) {
\t\twma_err("Invalid vdev_id %u", vdev_id);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tiface = &wma_handle->interfaces[vdev_id];""",
            ),
            (
                """\twmi_event = param_buf->fixed_param;
\twma_info("temperature: %d", wmi_event->value);""",
                """\twmi_event = param_buf->fixed_param;
\tif (!wmi_event) {
\t\twma_err("Invalid pdev_temperature fixed param");
\t\treturn -EINVAL;
\t}
\twma_info("temperature: %d", wmi_event->value);""",
            ),
            (
                """\tuint8_t tmp_octet = 0;
\tint i;
\tuint8_t *buf_start = buf;

\t*buf++ = WMA_P2P_SUB_ELEMENT_NOA;       /* sub-element id */
\tASSERT(noa->num_descriptors <= WMA_MAX_NOA_DESCRIPTORS);

\t/*
\t * Length = (2 octets for Index and CTWin/Opp PS) and
\t * (13 octets for each NOA Descriptors)
\t */
\tP2PIE_PUT_LE16(buf, WMA_NOA_IE_SIZE(noa->num_descriptors));
\tbuf += 2;

\t*buf++ = noa->index;    /* Instance Index */

\ttmp_octet = noa->ctwindow & WMA_P2P_NOA_IE_CTWIN_MASK;
\tif (noa->oppPS)
\t\ttmp_octet |= WMA_P2P_NOA_IE_OPP_PS_SET;
\t*buf++ = tmp_octet;     /* Opp Ps and CTWin capabilities */

\tfor (i = 0; i < noa->num_descriptors; i++) {""",
                """\tuint8_t tmp_octet = 0;
\tuint8_t num_desc;
\tint i;
\tuint8_t *buf_start = buf;

\t*buf++ = WMA_P2P_SUB_ELEMENT_NOA;       /* sub-element id */
\tASSERT(noa->num_descriptors <= WMA_MAX_NOA_DESCRIPTORS);
\tnum_desc = QDF_MIN(noa->num_descriptors,
\t\t\t   (uint8_t)WMA_MAX_NOA_DESCRIPTORS);

\t/*
\t * Length = (2 octets for Index and CTWin/Opp PS) and
\t * (13 octets for each NOA Descriptors)
\t */
\tP2PIE_PUT_LE16(buf, WMA_NOA_IE_SIZE(num_desc));
\tbuf += 2;

\t*buf++ = noa->index;    /* Instance Index */

\ttmp_octet = noa->ctwindow & WMA_P2P_NOA_IE_CTWIN_MASK;
\tif (noa->oppPS)
\t\ttmp_octet |= WMA_P2P_NOA_IE_OPP_PS_SET;
\t*buf++ = tmp_octet;     /* Opp Ps and CTWin capabilities */

\tfor (i = 0; i < num_desc; i++) {""",
            ),
        ],
    )

    # 20. core/wma/src/wma_utils.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_utils.c",
        "COS17_R7_W4_WMA_UTILS_FIX",
        "wma_utils.c: fix peer_stats OOB, CCA stride/bounds, NULL/vdev_id/datalen guards, chan stats overflow",
        [
            (
                """\tstats_ext_info = param_buf->fixed_param;

\talloc_len = sizeof(tSirStatsExtEvent);
\tpr_info("%s: %d: alloc_len: %u", __func__, __LINE__, alloc_len);""",
                """\t/* COS17_R7_W4_WMA_UTILS_FIX */
\tstats_ext_info = param_buf->fixed_param;
\tif (!stats_ext_info) {
\t\tpr_err("%s: Invalid stats ext fixed param", __func__);
\t\treturn -EINVAL;
\t}

\talloc_len = sizeof(tSirStatsExtEvent);
\tpr_info("%s: %d: alloc_len: %u", __func__, __LINE__, alloc_len);""",
            ),
            (
                """\tif (stats_ext_info->data_len > (WMI_SVC_MSG_MAX_SIZE -
\t    WMI_TLV_HDR_SIZE - sizeof(*stats_ext_info)) ||
\t    stats_ext_info->data_len > param_buf->num_data) {
\t\tpr_err("%s: Excess data_len:%d, num_data:%d",""",
                """\tif (stats_ext_info->data_len > (WMI_SVC_MSG_MAX_SIZE -
\t    WMI_TLV_HDR_SIZE - sizeof(*stats_ext_info)) ||
\t    stats_ext_info->data_len > param_buf->num_data ||
\t    (stats_ext_info->data_len && !param_buf->data)) {
\t\tpr_err("%s: Excess data_len:%d, num_data:%d",""",
            ),
            (
                """\tstats_ext_info = param_buf->fixed_param;

\talloc_len = sizeof(tSirStatsExtEvent);
\talloc_len += stats_ext_info->data_len;

\tif (stats_ext_info->data_len > (WMI_SVC_MSG_MAX_SIZE -
\t    WMI_TLV_HDR_SIZE - sizeof(*stats_ext_info)) ||
\t    stats_ext_info->data_len > param_buf->num_data) {
\t\twma_err("Excess data_len:%d, num_data:%d",""",
                """\tstats_ext_info = param_buf->fixed_param;
\tif (!stats_ext_info) {
\t\twma_err("Invalid stats ext fixed param");
\t\treturn -EINVAL;
\t}

\talloc_len = sizeof(tSirStatsExtEvent);
\talloc_len += stats_ext_info->data_len;

\tif (stats_ext_info->data_len > (WMI_SVC_MSG_MAX_SIZE -
\t    WMI_TLV_HDR_SIZE - sizeof(*stats_ext_info)) ||
\t    stats_ext_info->data_len > param_buf->num_data ||
\t    (stats_ext_info->data_len && !param_buf->data)) {
\t\twma_err("Excess data_len:%d, num_data:%d",""",
            ),
            (
                """\tprofile_ctx = param_buf->profile_ctx;
\tentries = profile_ctx->bin_count;""",
                """\tprofile_ctx = param_buf->profile_ctx;
\tif (!profile_ctx) {
\t\twma_err("Invalid profile_ctx in event buf");
\t\treturn -EINVAL;
\t}
\tentries = profile_ctx->bin_count;""",
            ),
            (
                """\t\tfor (j = 0; j < ll_stats->peer_num; j++) {
\t\t\tpeer_stats += j;
\t\t\tif (peer_stats->peer_id == WIFI_INVALID_PEER_ID ||
\t\t\t    peer_stats->peer_id == peer_id)
\t\t\t\tbreak;
\t\t}""",
                """\t\tfor (j = 0; j < ll_stats->peer_num; j++) {
\t\t\tpeer_stats = &ll_stats->peer_stats[j];
\t\t\tif (peer_stats->peer_id == WIFI_INVALID_PEER_ID ||
\t\t\t    peer_stats->peer_id == peer_id)
\t\t\t\tbreak;
\t\t}""",
            ),
            (
                """\t/* per peer rx stats */
\tpeer_stats = ll_stats->peer_stats;
\tif (!wmi_peer_rx || !wmi_rx || !peer_stats) {
\t\twma_err("Invalid arg, peer_rx %pK, wmi_rx %pK stats %pK",
\t\t\t wmi_peer_rx, wmi_rx, peer_stats);
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tfor (i = 0; i < fix_param->num_peer_ac_rx_stats; i++) {
\t\tuint32_t peer_id = wmi_peer_rx[i].peer_id;
\t\tstruct sir_wifi_rx *ac;
\t\twmi_rx_stats *wmi_rx_stats;

\t\tfor (j = 0; j < ll_stats->peer_num; j++) {
\t\t\tpeer_stats += j;
\t\t\tif ((peer_stats->peer_id == WIFI_INVALID_PEER_ID) ||
\t\t\t    (peer_stats->peer_id == peer_id))
\t\t\t\tbreak;
\t\t}""",
                """\t/* per peer rx stats */
\tpeer_stats = ll_stats->peer_stats;
\tif (!wmi_peer_rx || !wmi_rx || !peer_stats) {
\t\twma_err("Invalid arg, peer_rx %pK, wmi_rx %pK stats %pK",
\t\t\t wmi_peer_rx, wmi_rx, peer_stats);
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tif (fix_param->num_peer_ac_rx_stats >
\t    param_buf->num_rx_stats / WLAN_MAX_AC) {
\t\twma_err("rx stats invalid arg, %u",
\t\t\tfix_param->num_peer_ac_rx_stats);
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tfor (i = 0; i < fix_param->num_peer_ac_rx_stats; i++) {
\t\tuint32_t peer_id = wmi_peer_rx[i].peer_id;
\t\tstruct sir_wifi_rx *ac;
\t\twmi_rx_stats *wmi_rx_stats;

\t\tfor (j = 0; j < ll_stats->peer_num; j++) {
\t\t\tpeer_stats = &ll_stats->peer_stats[j];
\t\t\tif ((peer_stats->peer_id == WIFI_INVALID_PEER_ID) ||
\t\t\t    (peer_stats->peer_id == peer_id))
\t\t\t\tbreak;
\t\t}""",
            ),
            (
                """\tif (fixed_param->num_peer_signal_stats >
\t\tparam_buf->num_peer_signal_stats ||
\t\tfixed_param->num_peer_ac_tx_stats >
\t\tparam_buf->num_peer_ac_tx_stats ||
\t\tfixed_param->num_peer_ac_rx_stats >
\t\tparam_buf->num_peer_ac_rx_stats) {""",
                """\tif (fixed_param->num_chan_cca_stats >
\t\tparam_buf->num_chan_cca_stats ||
\t\tfixed_param->num_peer_signal_stats >
\t\tparam_buf->num_peer_signal_stats ||
\t\tfixed_param->num_peer_ac_tx_stats >
\t\tparam_buf->num_peer_ac_tx_stats ||
\t\tfixed_param->num_peer_ac_rx_stats >
\t\tparam_buf->num_peer_ac_rx_stats) {""",
            ),
            (
                """\t\t} else {
\t\t\twma_err("Invalid length of CCA");
\t\t}
\t\tcca_stats++;
\t}""",
                """\t\t} else {
\t\t\twma_err("Invalid length of CCA");
\t\t}
\t\tcca_stats++;
\t\twmi_cca_stats++;
\t}""",
            ),
            (
                """\tif (!fixed_param || !peer_stats ||
\t    (peer_stats->num_rates && !rate_stats)) {
\t\twma_err("Invalid param_tlvs for Peer Stats");
\t\treturn -EINVAL;
\t}""",
                """\tif (!fixed_param || !dp_soc ||
\t    (fixed_param->num_peers && !peer_stats)) {
\t\twma_err("Invalid param_tlvs for Peer Stats");
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\t\t\t\ttotal_num_rates += temp_peer_stats->num_rates;
\t\t\t\tif (total_num_rates >
\t\t\t\t    WMI_SVC_MSG_MAX_SIZE /
\t\t\t\t    sizeof(wmi_rate_stats) || total_num_rates >
\t\t\t\t    param_tlvs->num_peer_rate_stats) {
\t\t\t\t\texcess_data = true;
\t\t\t\t\tbreak;
\t\t\t\t}""",
                """\t\t\t\ttotal_num_rates += temp_peer_stats->num_rates;
\t\t\t\tif ((total_num_rates && !rate_stats) ||
\t\t\t\t    total_num_rates >
\t\t\t\t    WMI_SVC_MSG_MAX_SIZE /
\t\t\t\t    sizeof(wmi_rate_stats) || total_num_rates >
\t\t\t\t    param_tlvs->num_peer_rate_stats) {
\t\t\t\t\texcess_data = true;
\t\t\t\t\tbreak;
\t\t\t\t}""",
            ),
            (
                """\tif (excess_data ||
\t    (buf_len > WMI_SVC_MSG_MAX_SIZE - sizeof(*fixed_param))) {
\t\twma_err("excess wmi buffer: rates:%d, peers:%d",
\t\t\tpeer_stats->num_rates, fixed_param->num_peers);
\t\treturn -EINVAL;
\t}""",
                """\tif (excess_data ||
\t    (buf_len > WMI_SVC_MSG_MAX_SIZE - sizeof(*fixed_param))) {
\t\twma_err("excess wmi buffer: rates:%u, peers:%u",
\t\t\ttotal_num_rates, fixed_param->num_peers);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\trs_results = (struct wifi_radio_stats *) &link_stats_results->results[0] +
\t\t\t\t\t\t\t fixed_param->radio_id;
\ttx_power_level_values = (uint8_t *) param_tlvs->tx_time_per_power_level;""",
                """\trs_results = (struct wifi_radio_stats *) &link_stats_results->results[0] +
\t\t\t\t\t\t\t fixed_param->radio_id;
\ttx_power_level_values = (uint8_t *) param_tlvs->tx_time_per_power_level;
\tif (fixed_param->num_tx_power_levels && !tx_power_level_values) {
\t\twma_err("NULL tx_time_per_power_level with count %u",
\t\t\tfixed_param->num_tx_power_levels);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tif (rs_results->num_channels + num_chan > NUM_CHANNELS) {
\t\twma_err("total chan stats num unexpected %d new %d",
\t\t\trs_results->num_channels, num_chan);
\t\t/* do not add more */
\t\tqdf_mem_free(channels);
\t\treturn 0;
\t}

\trs_results->num_channels += num_chan;
\trs_results->channels = qdf_mem_malloc(rs_results->num_channels *
\t\t\t\t\t      sizeof(*channels));
\tif (!rs_results->channels) {
\t\tqdf_mem_free(channels);
\t\tqdf_mem_free(channels_in_prev_event);
\t\treturn -ENOMEM;
\t}""",
                """\tif (num_chan > NUM_CHANNELS ||
\t    rs_results->num_channels > NUM_CHANNELS - num_chan) {
\t\twma_err("total chan stats num unexpected %d new %d",
\t\t\trs_results->num_channels, num_chan);
\t\t/* do not add more */
\t\tqdf_mem_free(channels);
\t\treturn 0;
\t}

\trs_results->channels = qdf_mem_malloc((num_chan_in_prev_event + num_chan) *
\t\t\t\t\t      sizeof(*channels));
\tif (!rs_results->channels) {
\t\trs_results->num_channels = 0;
\t\tqdf_mem_free(channels);
\t\tqdf_mem_free(channels_in_prev_event);
\t\treturn -ENOMEM;
\t}
\trs_results->num_channels = num_chan_in_prev_event + num_chan;""",
            ),
            (
                """\tparam_buf = (WMI_PEER_STA_PS_STATECHG_EVENTID_param_tlvs *)event;
\tfixed_param = param_buf->fixed_param;""",
                """\tparam_buf = (WMI_PEER_STA_PS_STATECHG_EVENTID_param_tlvs *)event;
\tif (!param_buf || !param_buf->fixed_param) {
\t\twma_err("Invalid peer ps statechg event");
\t\treturn -EINVAL;
\t}
\tfixed_param = param_buf->fixed_param;""",
            ),
            (
                """\tif (!clearReq || !wma) {
\t\twma_err("input pointer is NULL");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tif (!clearReq || !wma || clearReq->staId >= wma->max_bssid) {
\t\twma_err("input pointer is NULL or invalid staId");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            (
                """\tevent = (wmi_vdev_rate_stats_event_fixed_param *)
\t\t\t\t\t\tparam_buf->fixed_param;
\tht_info = (wmi_vdev_rate_ht_info *) param_buf->ht_info;

\tif (!ht_info) {
\t\twma_err("Invalid ht_info");
\t\treturn -EINVAL;
\t}""",
                """\tevent = (wmi_vdev_rate_stats_event_fixed_param *)
\t\t\t\t\t\tparam_buf->fixed_param;
\tht_info = (wmi_vdev_rate_ht_info *) param_buf->ht_info;

\tif (!event || !ht_info) {
\t\twma_err("Invalid event or ht_info");
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tevent = param_buf->fixed_param;
\tqdf_status = wma_send_link_speed(event->est_linkspeed_kbps);""",
                """\tevent = param_buf->fixed_param;
\tif (!event) {
\t\twma_err("Invalid linkspeed fixed param");
\t\treturn -EINVAL;
\t}
\tqdf_status = wma_send_link_speed(event->est_linkspeed_kbps);""",
            ),
            (
                """\tdatalen = param_buf->num_data;
\tif (datalen > WMI_SVC_MSG_MAX_SIZE) {
\t\twma_err("Received data len %d exceeds max value %d",
\t\t\tdatalen, WMI_SVC_MSG_MAX_SIZE);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tdatalen = param_buf->num_data;
\tif (!datalen || datalen > WMI_SVC_MSG_MAX_SIZE) {
\t\twma_err("Received invalid data len %d (max %d)",
\t\t\tdatalen, WMI_SVC_MSG_MAX_SIZE);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            (
                """\tevent = param_buf->fixed_param;
\tpwr_save_fail_params.failure_reason_code =""",
                """\tevent = param_buf->fixed_param;
\tif (!event) {
\t\twma_err("Invalid pwr_save_fail_params fixed param");
\t\treturn -EINVAL;
\t}
\tpwr_save_fail_params.failure_reason_code =""",
            ),
            (
                """\tint ret = 0;
\tuint32_t vdev_id;
\tQDF_STATUS status;""",
                """\tint ret = 0;
\tuint32_t vdev_id = WLAN_INVALID_VDEV_ID;
\tQDF_STATUS status;""",
            ),
            (
                """\tstatus = wmi_extract_roam_scan_stats_res_evt(wmi_handle, event,
\t\t\t\t\t\t     &vdev_id,
\t\t\t\t\t\t     &res);

\t/* vdev_id can be invalid though status is success, hence validate */""",
                """\tstatus = wmi_extract_roam_scan_stats_res_evt(wmi_handle, event,
\t\t\t\t\t\t     &vdev_id,
\t\t\t\t\t\t     &res);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tif (vdev_id < wma_handle->max_bssid &&
\t\t    wma_handle->interfaces[vdev_id].roam_scan_stats_req) {
\t\t\tqdf_mem_free(
\t\t\t\twma_handle->interfaces[vdev_id].
\t\t\t\troam_scan_stats_req);
\t\t\twma_handle->interfaces[vdev_id].
\t\t\t\troam_scan_stats_req = NULL;
\t\t}
\t\twma_err("Failed to extract roam scan stats evt: %d", status);
\t\tret = -EINVAL;
\t\tgoto free_res;
\t}

\t/* vdev_id can be invalid though status is success, hence validate */""",
            ),
            (
                """\twma_debug("Enter");
\tiface = &wma_handle->interfaces[req->vdev_id];""",
                """\twma_debug("Enter");
\tif (!wma_handle || !req || req->vdev_id >= wma_handle->max_bssid) {
\t\twma_err("Invalid wma_handle/req/vdev_id");
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tiface = &wma_handle->interfaces[req->vdev_id];""",
            ),
            (
                """\tstruct wma_txrx_node *iface;

\tiface = &wma->interfaces[vdev_id];

\tstatus = mlme_get_vdev_bss_peer_mac_addr(iface->vdev, &bss_peer);""",
                """\tstruct wma_txrx_node *iface;

\tif (!wma || !soc || vdev_id >= wma->max_bssid) {
\t\twma_err("Invalid wma/soc or vdev_id %d", vdev_id);
\t\treturn;
\t}
\tiface = &wma->interfaces[vdev_id];
\tif (!iface->vdev) {
\t\twma_err("vdev is NULL for vdev_%d", vdev_id);
\t\treturn;
\t}

\tstatus = mlme_get_vdev_bss_peer_mac_addr(iface->vdev, &bss_peer);""",
            ),
            (
                """\tevent = param_buf->fixed_param;
\tif ((event->data_len > param_buf->num_data) ||
\t    (param_buf->num_data > HOST_LOG_MAX_COLD_BOOT_CAL_DATA_SIZE)) {""",
                """\tevent = param_buf->fixed_param;
\tif (!event) {
\t\twma_err("Invalid Cold Boot Cal fixed param");
\t\treturn -EINVAL;
\t}
\tif ((event->data_len > param_buf->num_data) ||
\t    (param_buf->num_data > HOST_LOG_MAX_COLD_BOOT_CAL_DATA_SIZE) ||
\t    (event->data_len && !param_buf->data)) {""",
            ),
            (
                """\tif (event->data_len > param_buf->num_data) {
\t\twma_err("Invalid data len %d num_data %d", event->data_len,""",
                """\tif (event->data_len > param_buf->num_data ||
\t    (event->data_len && !param_buf->data)) {
\t\twma_err("Invalid data len %d num_data %d", event->data_len,""",
            ),
        ],
    )

    # 21. core/wma/src/wma_features.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_features.c",
        "COS17_R7_W4_WMA_FEATURES_FIX",
        "wma_features.c: fix CSWRAP IE OOB/wrap, ARP stats TLV bounds, piggyback len, and NULL/vdev_id guards",
        [
            (
                """\tif (!wma_handle) {
\t\twma_err("Failed to get wma_handle");
\t\treturn QDF_STATUS_E_FAULT;
\t}

\tintr = &wma_handle->interfaces[psnr_req->sessionId];""",
                """\t/* COS17_R7_W4_WMA_FEATURES_FIX */
\tif (!wma_handle || !psnr_req ||
\t    psnr_req->sessionId >= wma_handle->max_bssid) {
\t\twma_err("Failed to get wma_handle or invalid sessionId");
\t\treturn QDF_STATUS_E_FAULT;
\t}

\tintr = &wma_handle->interfaces[psnr_req->sessionId];""",
            ),
            (
                """void wma_process_link_status_req(tp_wma_handle wma,
\t\t\t\t tAniGetLinkStatus *pGetLinkStatus)
{
\tstruct link_status_params cmd = {0};
\tstruct wma_txrx_node *iface =
\t\t&wma->interfaces[pGetLinkStatus->sessionId];""",
                """void wma_process_link_status_req(tp_wma_handle wma,
\t\t\t\t tAniGetLinkStatus *pGetLinkStatus)
{
\tstruct link_status_params cmd = {0};
\tstruct wma_txrx_node *iface;

\tif (!pGetLinkStatus)
\t\treturn;

\tif (!wma || pGetLinkStatus->sessionId >= wma->max_bssid) {
\t\twma_err("Invalid wma or sessionId %d",
\t\t\tpGetLinkStatus->sessionId);
\t\tqdf_mem_free(pGetLinkStatus);
\t\treturn;
\t}

\tiface = &wma->interfaces[pGetLinkStatus->sessionId];""",
            ),
            (
                """\tparam_buf = (WMI_VDEV_TSF_REPORT_EVENTID_param_tlvs *)data;
\ttsf_event = param_buf->fixed_param;

\tptsf->vdev_id = tsf_event->vdev_id;""",
                """\tparam_buf = (WMI_VDEV_TSF_REPORT_EVENTID_param_tlvs *)data;
\ttsf_event = param_buf->fixed_param;
\tif (!tsf_event) {
\t\twma_err("Invalid tsf_event fixed param");
\t\tqdf_mem_free(ptsf);
\t\treturn -EINVAL;
\t}

\tptsf->vdev_id = tsf_event->vdev_id;""",
            ),
            (
                """static uint8_t *
wma_parse_ch_switch_wrapper_ie(uint8_t *ch_wr_ie, uint8_t sub_ele_id)
{
\tuint8_t len = 0, sub_ele_len = 0;
\tstruct ie_header *ele;

\tele = (struct ie_header *)ch_wr_ie;
\tif (ele->ie_id != WLAN_ELEMID_CHAN_SWITCH_WRAP ||
\t    ele->ie_len == 0)
\t\treturn NULL;

\tlen = ele->ie_len;
\tele = (struct ie_header *)(ch_wr_ie + sizeof(struct ie_header));

\twhile (len > 0) {
\t\tsub_ele_len = sizeof(struct ie_header) + ele->ie_len;
\t\tlen -= sub_ele_len;
\t\tif (ele->ie_id == sub_ele_id)
\t\t\treturn (uint8_t *)ele;

\t\tele = (struct ie_header *)((uint8_t *)ele + sub_ele_len);
\t}

\treturn NULL;
}""",
                """static uint8_t *
wma_parse_ch_switch_wrapper_ie(uint8_t *ch_wr_ie, size_t max_len,
\t\t\t       uint8_t sub_ele_id, size_t min_sub_len)
{
\tsize_t len, sub_ele_len;
\tstruct ie_header *ele;

\tif (!ch_wr_ie || max_len < sizeof(struct ie_header))
\t\treturn NULL;

\tele = (struct ie_header *)ch_wr_ie;
\tif (ele->ie_id != WLAN_ELEMID_CHAN_SWITCH_WRAP ||
\t    ele->ie_len == 0)
\t\treturn NULL;

\tlen = ele->ie_len;
\tif (len > max_len - sizeof(struct ie_header))
\t\tlen = max_len - sizeof(struct ie_header);

\tele = (struct ie_header *)(ch_wr_ie + sizeof(struct ie_header));

\twhile (len >= sizeof(struct ie_header)) {
\t\tsub_ele_len = sizeof(struct ie_header) + ele->ie_len;
\t\tif (sub_ele_len > len)
\t\t\treturn NULL;
\t\tif (ele->ie_id == sub_ele_id) {
\t\t\tif (sub_ele_len < min_sub_len)
\t\t\t\treturn NULL;
\t\t\treturn (uint8_t *)ele;
\t\t}
\t\tlen -= sub_ele_len;
\t\tele = (struct ie_header *)((uint8_t *)ele + sub_ele_len);
\t}

\treturn NULL;
}""",
            ),
            (
                """\tcsa_event = param_buf->fixed_param;
\tWMI_MAC_ADDR_TO_CHAR_ARRAY(&csa_event->i_addr2, &bssid[0]);""",
                """\tcsa_event = param_buf->fixed_param;
\tif (!csa_event) {
\t\twma_err("Invalid csa fixed param");
\t\treturn -EINVAL;
\t}
\tWMI_MAC_ADDR_TO_CHAR_ARRAY(&csa_event->i_addr2, &bssid[0]);""",
            ),
            (
                """\t\twb_ie = (struct ieee80211_ie_wide_bw_switch *)
\t\t\t\twma_parse_ch_switch_wrapper_ie(
\t\t\t\t(uint8_t *)&csa_event->cswrap_ie_extended,
\t\t\t\tWLAN_ELEMID_WIDE_BAND_CHAN_SWITCH);""",
                """\t\twb_ie = (struct ieee80211_ie_wide_bw_switch *)
\t\t\t\twma_parse_ch_switch_wrapper_ie(
\t\t\t\t(uint8_t *)&csa_event->cswrap_ie_extended,
\t\t\t\tsizeof(csa_event->cswrap_ie_extended),
\t\t\t\tWLAN_ELEMID_WIDE_BAND_CHAN_SWITCH,
\t\t\t\tsizeof(*wb_ie));""",
            ),
            (
                """\troam_event = event_param->fixed_param;
\twma_alert("Beacon miss indication on vdev %d", roam_event->vdev_id);""",
                """\troam_event = event_param->fixed_param;
\tif (!roam_event) {
\t\twma_err("AP Assoc Lost fixed param is null");
\t\treturn -EINVAL;
\t}
\twma_alert("Beacon miss indication on vdev %d", roam_event->vdev_id);""",
            ),
            (
                """\t\t/* first 4 bytes are the length, followed by the buffer */
\t\tpb_event_len = *(uint32_t *)event_param->wow_packet_buffer;
\t\tif (pb_event_len > (event_param->num_wow_packet_buffer - 4)) {""",
                """\t\t/* first 4 bytes are the length, followed by the buffer */
\t\tpb_event_len = *(uint32_t *)event_param->wow_packet_buffer;
\t\tif (!pb_event_len) {
\t\t\twma_debug("Empty piggybacked event buffer");
\t\t\treturn 0;
\t\t}
\t\tif (pb_event_len < WMI_TLV_HDR_SIZE ||
\t\t    pb_event_len > (event_param->num_wow_packet_buffer - 4)) {""",
            ),
            (
                """\twake_info = event_param->fixed_param;

\tif (wake_info->vdev_id >= wma->max_bssid) {""",
                """\twake_info = event_param->fixed_param;
\tif (!wake_info) {
\t\twma_err("Wake event fixed param is null");
\t\treturn -EINVAL;
\t}

\tif (wake_info->vdev_id >= wma->max_bssid) {""",
            ),
            (
                """\tparam_buf = (WMI_BPF_CAPABILIY_INFO_EVENTID_param_tlvs *)cmd_param_info;
\tevent = param_buf->fixed_param;""",
                """\tparam_buf = (WMI_BPF_CAPABILIY_INFO_EVENTID_param_tlvs *)cmd_param_info;
\tif (!param_buf || !param_buf->fixed_param) {
\t\twma_err("Invalid apf caps event buffer");
\t\treturn -EINVAL;
\t}
\tevent = param_buf->fixed_param;""",
            ),
            (
                """\twmi_vdev_get_arp_stats_event_fixed_param *data_event;
\twmi_vdev_get_connectivity_check_stats *connect_stats_event;
\tuint8_t *buf_ptr;
\tstruct rsp_stats rsp = {0};""",
                """\twmi_vdev_get_arp_stats_event_fixed_param *data_event;
\twmi_vdev_get_connectivity_check_stats *connect_stats_event;
\tstruct rsp_stats rsp = {0};""",
            ),
            (
                """\tbuf_ptr = (uint8_t *)data_event;
\tbuf_ptr = buf_ptr + sizeof(wmi_vdev_get_arp_stats_event_fixed_param) +
\t\t  WMI_TLV_HDR_SIZE;
\tconnect_stats_event = (wmi_vdev_get_connectivity_check_stats *)buf_ptr;

\tif (((connect_stats_event->tlv_header & 0xFFFF0000) >> 16 ==
\t      WMITLV_TAG_STRUC_wmi_vdev_get_connectivity_check_stats)) {""",
                """\tif (param_buf->num_connectivity_check_stats &&
\t    param_buf->connectivity_check_stats) {
\t\tconnect_stats_event = param_buf->connectivity_check_stats;""",
            ),
            (
                """\trx_aggr_failure_info = param_buf->fixed_param;
\thole_info = param_buf->failure_info;""",
                """\trx_aggr_failure_info = param_buf->fixed_param;
\thole_info = param_buf->failure_info;
\tif (!rx_aggr_failure_info ||
\t    (rx_aggr_failure_info->num_failure_info && !hole_info)) {
\t\twma_err("Invalid rx aggr failure event");
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tif (!wma) {
\t\twma_err("Invalid WMA context");
\t\treturn;
\t}
\tiface = &wma->interfaces[session_id];""",
                """\tif (!wma || session_id >= wma->max_bssid) {
\t\twma_err("Invalid WMA context or session_id %d", session_id);
\t\treturn;
\t}
\tiface = &wma->interfaces[session_id];""",
            ),
        ],
    )

    # 22. core/wma/src/wma_mgmt.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_mgmt.c",
        "COS17_R7_W4_WMA_MGMT_FIX",
        "wma_mgmt.c: guard fixed_param/soc NULLs, TBTT/beacon/p2pIeOffset bounds, and bundle mgmt_hdr OOB",
        [
            (
                """\tparam_buf = (WMI_PEER_STA_KICKOUT_EVENTID_param_tlvs *) event;
\tkickout_event = param_buf->fixed_param;""",
                """\t/* COS17_R7_W4_WMA_MGMT_FIX */
\tparam_buf = (WMI_PEER_STA_KICKOUT_EVENTID_param_tlvs *) event;
\tif (!wma || !param_buf || !param_buf->fixed_param || !soc) {
\t\twma_err("Invalid sta kickout event");
\t\treturn -EINVAL;
\t}
\tkickout_event = param_buf->fixed_param;""",
            ),
            (
                """\tresp_event = param_buf->fixed_param;

\tif (resp_event->vdev_id >= wma->max_bssid) {""",
                """\tresp_event = param_buf->fixed_param;
\tif (!resp_event) {
\t\twma_err("Invalid bcn tx response fixed param");
\t\treturn -EINVAL;
\t}

\tif (resp_event->vdev_id >= wma->max_bssid) {""",
            ),
            (
                """\ttbtt_offset_event = param_buf->fixed_param;
\tintf = wma->interfaces;""",
                """\ttbtt_offset_event = param_buf->fixed_param;
\tif (!tbtt_offset_event) {
\t\twma_err("Invalid tbtt update fixed param");
\t\treturn -EINVAL;
\t}
\tintf = wma->interfaces;""",
            ),
            (
                """\t\t/* Save the adjusted TSF */
\t\tintf[if_id].tsfadjust = adjusted_tsf[if_id];

\t\tqdf_spin_lock_bh(&bcn->lock);
\t\tqdf_mem_zero(&bcn_info, sizeof(bcn_info));
\t\tqdf_mem_copy(bcn_info.beacon,
\t\t\t     qdf_nbuf_data(bcn->buf), bcn->len);""",
                """\t\tif (if_id >= param_buf->num_tbttoffset_list) {
\t\t\twma_err("Invalid if_id %u >= num_tbttoffset_list %u",
\t\t\t\tif_id, param_buf->num_tbttoffset_list);
\t\t\treturn -EINVAL;
\t\t}
\t\t/* Save the adjusted TSF */
\t\tintf[if_id].tsfadjust = adjusted_tsf[if_id];

\t\tqdf_spin_lock_bh(&bcn->lock);
\t\tif (bcn->len > sizeof(bcn_info.beacon)) {
\t\t\tqdf_spin_unlock_bh(&bcn->lock);
\t\t\twma_err("Invalid beacon len %u", bcn->len);
\t\t\treturn -EINVAL;
\t\t}
\t\tqdf_mem_zero(&bcn_info, sizeof(bcn_info));
\t\tqdf_mem_copy(bcn_info.beacon,
\t\t\t     qdf_nbuf_data(bcn->buf), bcn->len);""",
            ),
            (
                """\t\tif (bcn_info->p2pIeOffset) {
\t\t\tp2p_ie = bcn_info->beacon + bcn_info->p2pIeOffset;""",
                """\t\tif (bcn_info->p2pIeOffset &&
\t\t    ((uint32_t)bcn_info->p2pIeOffset + 2) <=
\t\t    sizeof(bcn_info->beacon) &&
\t\t    ((uint32_t)bcn_info->p2pIeOffset + 2) <=
\t\t    bcn_info->beaconLength) {
\t\t\tp2p_ie = bcn_info->beacon + bcn_info->p2pIeOffset;""",
            ),
            (
                """\tcmpl_params = param_buf->fixed_param;

\tif ((ucfg_pkt_capture_get_pktcap_mode(wma_handle->psoc) &""",
                """\tcmpl_params = param_buf->fixed_param;
\tif (!cmpl_params) {
\t\twma_err("Invalid mgmt Tx completion fixed param");
\t\treturn -EINVAL;
\t}

\tif ((ucfg_pkt_capture_get_pktcap_mode(wma_handle->psoc) &""",
            ),
            (
                """\tuint32_t i, buf_len;
\tbool excess_data = false;

\tparam_buf = (WMI_MGMT_TX_BUNDLE_COMPLETION_EVENTID_param_tlvs *)buf;
\tif (!param_buf || !wma_handle) {
\t\twma_err("Invalid mgmt Tx completion event");
\t\treturn -EINVAL;
\t}
\tcmpl_params = param_buf->fixed_param;
\tnum_reports = cmpl_params->num_reports;""",
                """\tuint32_t i, buf_len = 0;
\tbool excess_data = false;

\tparam_buf = (WMI_MGMT_TX_BUNDLE_COMPLETION_EVENTID_param_tlvs *)buf;
\tif (!param_buf || !wma_handle) {
\t\twma_err("Invalid mgmt Tx completion event");
\t\treturn -EINVAL;
\t}
\tcmpl_params = param_buf->fixed_param;
\tif (!cmpl_params) {
\t\twma_err("Invalid mgmt Tx bundle completion fixed param");
\t\treturn -EINVAL;
\t}
\tnum_reports = cmpl_params->num_reports;""",
            ),
            (
                """\tif ((cmpl_params->num_reports > param_buf->num_desc_ids) ||
\t    (cmpl_params->num_reports > param_buf->num_status)) {
\t\twma_err("Invalid num_reports %d, num_desc_ids %d, num_status %d",
\t\t\t cmpl_params->num_reports, param_buf->num_desc_ids,
\t\t\t param_buf->num_status);
\t\treturn -EINVAL;
\t}

\tfor (i = 0; i < num_reports; i++) {
\t\tif ((ucfg_pkt_capture_get_pktcap_mode(wma_handle->psoc) &
\t\t    PKT_CAPTURE_MODE_MGMT_ONLY) && param_buf->mgmt_hdr) {""",
                """\tif ((cmpl_params->num_reports > param_buf->num_desc_ids) ||
\t    (cmpl_params->num_reports > param_buf->num_status) ||
\t    (num_reports && (!desc_ids || !status))) {
\t\twma_err("Invalid num_reports %d, num_desc_ids %d, num_status %d",
\t\t\t cmpl_params->num_reports, param_buf->num_desc_ids,
\t\t\t param_buf->num_status);
\t\treturn -EINVAL;
\t}

\tfor (i = 0; i < num_reports; i++) {
\t\tif ((ucfg_pkt_capture_get_pktcap_mode(wma_handle->psoc) &
\t\t    PKT_CAPTURE_MODE_MGMT_ONLY) && param_buf->mgmt_hdr &&
\t\t    i < param_buf->num_mgmt_hdr) {""",
            ),
        ],
    )

    # 23. core/wma/src/wma_data.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_data.c",
        "COS17_R7_W4_WMA_DATA_FIX",
        "wma_data.c: free tx_frame on bad vdev_id, fix sizeof(QDF_MAC_ADDR_SIZE), and guard fixed_param/vdev_id",
        [
            (
                """\tevent = param_buf->fixed_param;

\tif ((cdp_get_opmode(cds_get_context(QDF_MODULE_ID_SOC),""",
                """\t/* COS17_R7_W4_WMA_DATA_FIX */
\tevent = param_buf->fixed_param;
\tif (!event) {
\t\twma_err("Received NULL fixed_param ptr from FW");
\t\treturn -EINVAL;
\t}

\tif ((cdp_get_opmode(cds_get_context(QDF_MODULE_ID_SOC),""",
            ),
            (
                """\twmi_event = param_buf->fixed_param;
\tvdev_map = wmi_event->vdev_map;""",
                """\twmi_event = param_buf->fixed_param;
\tif (!wmi_event) {
\t\twma_err("Invalid tx pause fixed param");
\t\treturn -EINVAL;
\t}
\tvdev_map = wmi_event->vdev_map;""",
            ),
            (
                """\ttm_event = param_buf->fixed_param;
\twma_debug("Thermal mgmt event received with temperature %d",""",
                """\ttm_event = param_buf->fixed_param;
\tif (!tm_event) {
\t\twma_err("Invalid thermal mgmt fixed param");
\t\treturn -EINVAL;
\t}
\twma_debug("Thermal mgmt event received with temperature %d",""",
            ),
            (
                """\tif (vdev_id >= wma_handle->max_bssid) {
\t\twma_err("tx packet with invalid vdev_id :%d", vdev_id);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tif (vdev_id >= wma_handle->max_bssid) {
\t\twma_err("tx packet with invalid vdev_id :%d", vdev_id);
\t\tcds_packet_free((void *)tx_frame);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            (
                """\twma = cds_get_context(QDF_MODULE_ID_WMA);
\tif (!wma)
\t\treturn;

\tiface = &wma->interfaces[vdev_id];""",
                """\twma = cds_get_context(QDF_MODULE_ID_WMA);
\tif (!wma || vdev_id >= wma->max_bssid)
\t\treturn;

\tiface = &wma->interfaces[vdev_id];""",
            ),
            (
                """\tif (!wma) {
\t\twma_err("wma handle is NULL");
\t\treturn;
\t}

\tiface = &wma->interfaces[vdev_id];

\tif (peer_mac_addr) {
\t\tfor (i = 0; i < INVALID_PEER_MAX_NUM; i++) {
\t\t\tif (qdf_mem_cmp
\t\t\t\t      (iface->invalid_peers[i].rx_macaddr,
\t\t\t\t      peer_mac_addr,
\t\t\t\t      QDF_MAC_ADDR_SIZE) == 0) {
\t\t\t\tqdf_mem_zero(iface->invalid_peers[i].rx_macaddr,
\t\t\t\t\t     sizeof(QDF_MAC_ADDR_SIZE));
\t\t\t\tbreak;
\t\t\t}
\t\t}""",
                """\tif (!wma || vdev_id >= wma->max_bssid) {
\t\twma_err("wma handle is NULL or invalid vdev_id %d", vdev_id);
\t\treturn;
\t}

\tiface = &wma->interfaces[vdev_id];

\tif (peer_mac_addr) {
\t\tfor (i = 0; i < INVALID_PEER_MAX_NUM; i++) {
\t\t\tif (qdf_mem_cmp
\t\t\t\t      (iface->invalid_peers[i].rx_macaddr,
\t\t\t\t      peer_mac_addr,
\t\t\t\t      QDF_MAC_ADDR_SIZE) == 0) {
\t\t\t\tqdf_mem_zero(iface->invalid_peers[i].rx_macaddr,
\t\t\t\t\t     QDF_MAC_ADDR_SIZE);
\t\t\t\tbreak;
\t\t\t}
\t\t}""",
            ),
            (
                """\tif (!wma) {
\t\twma_err("wma handle is NULL");
\t\treturn -EINVAL;
\t}

\tiface = &wma->interfaces[vdev_id];
\trx_inv_msg = qdf_mem_malloc(sizeof(struct ol_rx_inv_peer_params));""",
                """\tif (!wma || !wh_l || vdev_id >= wma->max_bssid) {
\t\twma_err("wma/wh is NULL or invalid vdev_id %d", vdev_id);
\t\treturn -EINVAL;
\t}

\tiface = &wma->interfaces[vdev_id];
\trx_inv_msg = qdf_mem_malloc(sizeof(struct ol_rx_inv_peer_params));""",
            ),
        ],
    )

    # 24. core/wma/src/wma_dev_if.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_dev_if.c",
        "COS17_R7_W4_WMA_DEV_IF_FIX",
        "wma_dev_if.c: guard peer_create_rsp NULL and validate wma_set_vdev_intrabss_fwd args/soc",
        [
            (
                """\tpeer_create_rsp = param_buf->fixed_param;

\tWMI_MAC_ADDR_TO_CHAR_ARRAY(&peer_create_rsp->peer_macaddr,""",
                """\t/* COS17_R7_W4_WMA_DEV_IF_FIX */
\tpeer_create_rsp = param_buf->fixed_param;
\tif (!peer_create_rsp) {
\t\twma_err("Invalid peer create conf fixed param");
\t\treturn -EINVAL;
\t}

\tWMI_MAC_ADDR_TO_CHAR_ARRAY(&peer_create_rsp->peer_macaddr,""",
            ),
            (
                """void wma_set_vdev_intrabss_fwd(tp_wma_handle wma_handle,
\t\t\t\t      tpDisableIntraBssFwd pdis_intra_fwd)
{
\tstruct wlan_objmgr_vdev *vdev;

\twma_debug("intra_fwd:vdev(%d) intrabss_dis=%s",
\t\t pdis_intra_fwd->sessionId,
\t\t (pdis_intra_fwd->disableintrabssfwd ? "true" : "false"));

\tvdev = wma_handle->interfaces[pdis_intra_fwd->sessionId].vdev;
\tcdp_cfg_vdev_rx_set_intrabss_fwd(cds_get_context(QDF_MODULE_ID_SOC),
\t\t\t\t\t pdis_intra_fwd->sessionId,
\t\t\t\t\t pdis_intra_fwd->disableintrabssfwd);
}""",
                """void wma_set_vdev_intrabss_fwd(tp_wma_handle wma_handle,
\t\t\t\t      tpDisableIntraBssFwd pdis_intra_fwd)
{
\tstruct wlan_objmgr_vdev *vdev;
\tvoid *soc = cds_get_context(QDF_MODULE_ID_SOC);

\tif (!wma_handle || !pdis_intra_fwd ||
\t    pdis_intra_fwd->sessionId >= wma_handle->max_bssid || !soc) {
\t\twma_err("Invalid intra_fwd args");
\t\treturn;
\t}

\twma_debug("intra_fwd:vdev(%d) intrabss_dis=%s",
\t\t pdis_intra_fwd->sessionId,
\t\t (pdis_intra_fwd->disableintrabssfwd ? "true" : "false"));

\tvdev = wma_handle->interfaces[pdis_intra_fwd->sessionId].vdev;
\tif (!vdev) {
\t\twma_err("vdev is NULL for vdev_%d", pdis_intra_fwd->sessionId);
\t\treturn;
\t}
\tcdp_cfg_vdev_rx_set_intrabss_fwd(soc,
\t\t\t\t\t pdis_intra_fwd->sessionId,
\t\t\t\t\t pdis_intra_fwd->disableintrabssfwd);
}""",
            ),
        ],
    )

    # 25. core/wma/src/wma_main.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_main.c",
        "COS17_R7_W4_WMA_MAIN_FIX",
        "wma_main.c: fix cal_fail/data_stall TLV parsing, isolation leak, and fixed_param/reg_cap NULL guards",
        [
            (
                """\tparam_buf =
\t\t(WMI_COEX_REPORT_ANTENNA_ISOLATION_EVENTID_param_tlvs *)param;
\tif (!param_buf) {
\t\twma_err("Invalid isolation event");
\t\treturn -EINVAL;
\t}""",
                """\t/* COS17_R7_W4_WMA_MAIN_FIX */
\tparam_buf =
\t\t(WMI_COEX_REPORT_ANTENNA_ISOLATION_EVENTID_param_tlvs *)param;
\tif (!param_buf || !param_buf->fixed_param) {
\t\twma_err("Invalid isolation event");
\t\tqdf_mem_free(pisolation);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """static void wma_process_cal_fail_info(uint8_t *wmi_event)
{
\tstruct mac_context *mac = cds_get_context(QDF_MODULE_ID_PE);
\tuint8_t *buf_ptr;
\twmi_debug_mesg_fw_cal_failure_param *cal_failure_event;

\tif (!mac) {
\t\twma_err("Invalid mac context");
\t\treturn;
\t}

\tif (!mac->cal_failure_event_cb) {
\t\twma_err("Callback not registered for cal failure event");
\t\treturn;
\t}

\tbuf_ptr = wmi_event;
\tbuf_ptr = buf_ptr + sizeof(wmi_debug_mesg_flush_complete_fixed_param) +
\t\t  WMI_TLV_HDR_SIZE +
\t\t  sizeof(wmi_debug_mesg_fw_data_stall_param) + WMI_TLV_HDR_SIZE;

\tcal_failure_event = (wmi_debug_mesg_fw_cal_failure_param *)buf_ptr;

\tif (((cal_failure_event->tlv_header & 0xFFFF0000) >> 16 ==
\t\t\tWMITLV_TAG_STRUC_wmi_debug_mesg_fw_cal_failure_param)) {
\t\t/**
\t\t * Log calibration failure information received from FW
\t\t */
\t\twma_debug("Calibration failure event:");
\t\twma_debug("calType: %x calFailureReasonCode: %x",
\t\t\t  cal_failure_event->cal_type,
\t\t\t  cal_failure_event->cal_failure_reason_code);
\t\tmac->cal_failure_event_cb(
\t\t\t\tcal_failure_event->cal_type,
\t\t\t\tcal_failure_event->cal_failure_reason_code);
\t} else {
\t\twma_err("Invalid TLV header in cal failure event");
\t}
}
#else
static inline void wma_process_cal_fail_info(uint8_t *wmi_event)
{
}
#endif""",
                """static void wma_process_cal_fail_info(
\tWMI_DEBUG_MESG_FLUSH_COMPLETE_EVENTID_param_tlvs *param_buf)
{
\tstruct mac_context *mac = cds_get_context(QDF_MODULE_ID_PE);
\twmi_debug_mesg_fw_cal_failure_param *cal_failure_event;

\tif (!mac) {
\t\twma_err("Invalid mac context");
\t\treturn;
\t}

\tif (!mac->cal_failure_event_cb) {
\t\twma_err("Callback not registered for cal failure event");
\t\treturn;
\t}

\tif (param_buf && param_buf->num_cal_failure &&
\t    param_buf->cal_failure) {
\t\tcal_failure_event = param_buf->cal_failure;
\t\t/**
\t\t * Log calibration failure information received from FW
\t\t */
\t\twma_debug("Calibration failure event:");
\t\twma_debug("calType: %x calFailureReasonCode: %x",
\t\t\t  cal_failure_event->cal_type,
\t\t\t  cal_failure_event->cal_failure_reason_code);
\t\tmac->cal_failure_event_cb(
\t\t\t\tcal_failure_event->cal_type,
\t\t\t\tcal_failure_event->cal_failure_reason_code);
\t} else {
\t\twma_err("Invalid TLV header in cal failure event");
\t}
}
#else
static inline void wma_process_cal_fail_info(
\tWMI_DEBUG_MESG_FLUSH_COMPLETE_EVENTID_param_tlvs *param_buf)
{
}
#endif""",
            ),
            (
                """\twmi_debug_mesg_fw_data_stall_param *data_stall_event;
\tvoid *soc = cds_get_context(QDF_MODULE_ID_SOC);
\tuint8_t *buf_ptr;
\tuint32_t reason_code;

\tparam_buf = (WMI_DEBUG_MESG_FLUSH_COMPLETE_EVENTID_param_tlvs *) event;
\tif (!param_buf) {
\t\twma_err("Invalid log flush complete event buffer");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\twmi_event = param_buf->fixed_param;
\treason_code = wmi_event->reserved0;
\twma_debug("Received reason code %d from FW", reason_code);

\tif (reason_code == WMI_DIAG_TRIGGER_DATA_STALL) {
\t\tbuf_ptr = (uint8_t *)wmi_event;
\t\tbuf_ptr = buf_ptr +
\t\t\t  sizeof(wmi_debug_mesg_flush_complete_fixed_param) +
\t\t\t  WMI_TLV_HDR_SIZE;
\t\tdata_stall_event =
\t\t\t\t(wmi_debug_mesg_fw_data_stall_param *)buf_ptr;
\t}

\tif (reason_code == WMI_DIAG_TRIGGER_DATA_STALL &&
\t    ((data_stall_event->tlv_header & 0xFFFF0000) >> 16 ==
\t      WMITLV_TAG_STRUC_wmi_debug_mesg_fw_data_stall_param)) {""",
                """\twmi_debug_mesg_fw_data_stall_param *data_stall_event;
\tvoid *soc = cds_get_context(QDF_MODULE_ID_SOC);
\tuint32_t reason_code;

\tparam_buf = (WMI_DEBUG_MESG_FLUSH_COMPLETE_EVENTID_param_tlvs *) event;
\tif (!param_buf || !param_buf->fixed_param) {
\t\twma_err("Invalid log flush complete event buffer");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\twmi_event = param_buf->fixed_param;
\treason_code = wmi_event->reserved0;
\twma_debug("Received reason code %d from FW", reason_code);

\tif (reason_code == WMI_DIAG_TRIGGER_DATA_STALL &&
\t    param_buf->num_data_stall && param_buf->data_stall) {
\t\tdata_stall_event = param_buf->data_stall;""",
            ),
            (
                """\t\tcdp_post_data_stall_event(soc,
\t\t\t\t\tDATA_STALL_LOG_INDICATOR_FIRMWARE,
\t\t\t\t\tdata_stall_event->data_stall_type,
\t\t\t\t\tOL_TXRX_PDEV_ID,
\t\t\t\t\tdata_stall_event->vdev_id_bitmap,
\t\t\t\t\tdata_stall_event->recovery_type);
\t}

\tif (reason_code == WMI_DIAG_TRIGGER_CAL_FAILURE) {
\t\twma_process_cal_fail_info((uint8_t *)wmi_event);
\t\treturn QDF_STATUS_SUCCESS;
\t}""",
                """\t\tif (soc)
\t\t\tcdp_post_data_stall_event(
\t\t\t\t\tsoc,
\t\t\t\t\tDATA_STALL_LOG_INDICATOR_FIRMWARE,
\t\t\t\t\tdata_stall_event->data_stall_type,
\t\t\t\t\tOL_TXRX_PDEV_ID,
\t\t\t\t\tdata_stall_event->vdev_id_bitmap,
\t\t\t\t\tdata_stall_event->recovery_type);
\t}

\tif (reason_code == WMI_DIAG_TRIGGER_CAL_FAILURE) {
\t\twma_process_cal_fail_info(param_buf);
\t\treturn QDF_STATUS_SUCCESS;
\t}""",
            ),
            (
                """\tparam_buf = (WMI_PDEV_SET_HW_MODE_RESP_EVENTID_param_tlvs *) event;
\tif (!param_buf) {
\t\twma_err("Invalid WMI_PDEV_SET_HW_MODE_RESP_EVENTID event");""",
                """\tparam_buf = (WMI_PDEV_SET_HW_MODE_RESP_EVENTID_param_tlvs *) event;
\tif (!param_buf || !param_buf->fixed_param) {
\t\twma_err("Invalid WMI_PDEV_SET_HW_MODE_RESP_EVENTID event");""",
            ),
            (
                """\tif (wmi_event->num_vdev_mac_entries >
\t    param_buf->num_wmi_pdev_set_hw_mode_response_vdev_mac_mapping) {
\t\twma_err("Invalid num_vdev_mac_entries: %d",
\t\t\twmi_event->num_vdev_mac_entries);
\t\tgoto fail;
\t}""",
                """\tif (wmi_event->num_vdev_mac_entries >
\t    param_buf->num_wmi_pdev_set_hw_mode_response_vdev_mac_mapping ||
\t    (wmi_event->num_vdev_mac_entries &&
\t     !param_buf->wmi_pdev_set_hw_mode_response_vdev_mac_mapping)) {
\t\twma_err("Invalid num_vdev_mac_entries: %d",
\t\t\twmi_event->num_vdev_mac_entries);
\t\tgoto fail;
\t}""",
            ),
            (
                """\tparam_buf = (WMI_PDEV_HW_MODE_TRANSITION_EVENTID_param_tlvs *) event;
\tif (!param_buf) {
\t\t/* This is an async event. So, not sending any event to LIM */
\t\twma_err("Invalid WMI_PDEV_HW_MODE_TRANSITION_EVENTID event");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tparam_buf = (WMI_PDEV_HW_MODE_TRANSITION_EVENTID_param_tlvs *) event;
\tif (!param_buf || !param_buf->fixed_param) {
\t\t/* This is an async event. So, not sending any event to LIM */
\t\twma_err("Invalid WMI_PDEV_HW_MODE_TRANSITION_EVENTID event");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            (
                """\tif (wmi_event->num_vdev_mac_entries >
\t    param_buf->num_wmi_pdev_set_hw_mode_response_vdev_mac_mapping) {
\t\twma_err("Invalid num_vdev_mac_entries: %d",
\t\t\twmi_event->num_vdev_mac_entries);
\t\tqdf_mem_free(hw_mode_trans_ind);""",
                """\tif (wmi_event->num_vdev_mac_entries >
\t    param_buf->num_wmi_pdev_set_hw_mode_response_vdev_mac_mapping ||
\t    (wmi_event->num_vdev_mac_entries && !vdev_mac_entry)) {
\t\twma_err("Invalid num_vdev_mac_entries: %d",
\t\t\twmi_event->num_vdev_mac_entries);
\t\tqdf_mem_free(hw_mode_trans_ind);""",
            ),
            (
                """\tparam_buf = (WMI_PDEV_SET_MAC_CONFIG_RESP_EVENTID_param_tlvs *)
\t\tevent;
\tif (!param_buf) {
\t\twma_err("Invalid event");
\t\tgoto fail;
\t}""",
                """\tparam_buf = (WMI_PDEV_SET_MAC_CONFIG_RESP_EVENTID_param_tlvs *)
\t\tevent;
\tif (!param_buf || !param_buf->fixed_param) {
\t\twma_err("Invalid event");
\t\tgoto fail;
\t}""",
            ),
            (
                """\tqdf_mem_copy(&wma_handle->reg_cap, param_buf->hal_reg_capabilities,
\t\t\t\t sizeof(HAL_REG_CAPABILITIES));""",
                """\tif (param_buf->hal_reg_capabilities)
\t\tqdf_mem_copy(&wma_handle->reg_cap,
\t\t\t     param_buf->hal_reg_capabilities,
\t\t\t     sizeof(HAL_REG_CAPABILITIES));""",
            ),
            (
                """\tev = param_buf->fixed_param;
\t/* Indicate to the waiting thread that the ready""",
                """\tev = param_buf->fixed_param;
\tif (!ev) {
\t\twma_err("Invalid WMI_READY_EVENTID fixed param");
\t\treturn -EINVAL;
\t}
\t/* Indicate to the waiting thread that the ready""",
            ),
        ],
    )

    # 26. core/wma/src/wma_scan_roam.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_scan_roam.c",
        "COS17_R7_W4_WMA_SCAN_ROAM_FIX",
        "wma_scan_roam.c: fix hw_mode/roam_stats/roam_synch/chan_list/deauth/pmkid bounds and NULL guards",
        [
            (
                """\tif (param_buf->hw_mode_transition_fixed_param)
\t\twma_process_pdev_hw_mode_trans_ind(wma,
\t\t    param_buf->hw_mode_transition_fixed_param,
\t\t    param_buf->wmi_pdev_set_hw_mode_response_vdev_mac_mapping,
\t\t    &roam_synch_ind_ptr->hw_mode_trans_ind);
\telse
\t\twma_debug("hw_mode transition fixed param is NULL");""",
                """\t/* COS17_R7_W4_WMA_SCAN_ROAM_FIX */
\tif (param_buf->hw_mode_transition_fixed_param) {
\t\tif (param_buf->hw_mode_transition_fixed_param->
\t\t    num_vdev_mac_entries <= MAX_VDEV_SUPPORTED &&
\t\t    param_buf->hw_mode_transition_fixed_param->
\t\t    num_vdev_mac_entries <=
\t\t    param_buf->
\t\t    num_wmi_pdev_set_hw_mode_response_vdev_mac_mapping &&
\t\t    (!param_buf->hw_mode_transition_fixed_param->
\t\t     num_vdev_mac_entries ||
\t\t     param_buf->
\t\t     wmi_pdev_set_hw_mode_response_vdev_mac_mapping)) {
\t\t\twma_process_pdev_hw_mode_trans_ind(wma,
\t\t\t    param_buf->hw_mode_transition_fixed_param,
\t\t\t    param_buf->
\t\t\t    wmi_pdev_set_hw_mode_response_vdev_mac_mapping,
\t\t\t    &roam_synch_ind_ptr->hw_mode_trans_ind);
\t\t} else {
\t\t\twma_err("Invalid hw_mode transition vdev_mac entries %u",
\t\t\t\tparam_buf->hw_mode_transition_fixed_param->
\t\t\t\tnum_vdev_mac_entries);
\t\t}
\t} else {
\t\twma_debug("hw_mode transition fixed param is NULL");
\t}""",
            ),
            (
                """\tif (synch_event->bcn_probe_rsp_len >
\t    param_buf->num_bcn_probe_rsp_frame ||
\t    synch_event->reassoc_req_len >
\t    param_buf->num_reassoc_req_frame ||
\t    synch_event->reassoc_rsp_len >
\t    param_buf->num_reassoc_rsp_frame) {""",
                """\tif (synch_event->bcn_probe_rsp_len >
\t    param_buf->num_bcn_probe_rsp_frame ||
\t    (synch_event->bcn_probe_rsp_len &&
\t     !param_buf->bcn_probe_rsp_frame) ||
\t    synch_event->reassoc_req_len >
\t    param_buf->num_reassoc_req_frame ||
\t    (synch_event->reassoc_req_len &&
\t     !param_buf->reassoc_req_frame) ||
\t    synch_event->reassoc_rsp_len >
\t    param_buf->num_reassoc_rsp_frame ||
\t    (synch_event->reassoc_rsp_len &&
\t     !param_buf->reassoc_rsp_frame)) {""",
            ),
            (
                """\t\treassoc_rsp_len = wma->interfaces[synch_event->vdev_id].
\t\t\t\t      roam_synch_frame_ind.reassoc_rsp_len;

\t\troam_synch_data_len = bcn_probe_rsp_len + reassoc_rsp_len +
\t\t\treassoc_req_len + sizeof(struct roam_offload_synch_ind);""",
                """\t\treassoc_rsp_len = wma->interfaces[synch_event->vdev_id].
\t\t\t\t      roam_synch_frame_ind.reassoc_rsp_len;

\t\tif (bcn_probe_rsp_len > WMI_SVC_MSG_MAX_SIZE ||
\t\t    reassoc_rsp_len >
\t\t    (WMI_SVC_MSG_MAX_SIZE - bcn_probe_rsp_len) ||
\t\t    reassoc_req_len >
\t\t    (WMI_SVC_MSG_MAX_SIZE - bcn_probe_rsp_len -
\t\t     reassoc_rsp_len)) {
\t\t\twma_err("Invalid cached synch payload lengths");
\t\t\tgoto cleanup_label;
\t\t}

\t\troam_synch_data_len = bcn_probe_rsp_len + reassoc_rsp_len +
\t\t\treassoc_req_len + sizeof(struct roam_offload_synch_ind);""",
            ),
            (
                """\tif (synch_frame_event->bcn_probe_rsp_len >
\t    param_buf->num_bcn_probe_rsp_frame ||
\t    synch_frame_event->reassoc_req_len >
\t    param_buf->num_reassoc_req_frame ||
\t    synch_frame_event->reassoc_rsp_len >
\t    param_buf->num_reassoc_rsp_frame) {""",
                """\tif (synch_frame_event->bcn_probe_rsp_len >
\t    param_buf->num_bcn_probe_rsp_frame ||
\t    (synch_frame_event->bcn_probe_rsp_len &&
\t     !param_buf->bcn_probe_rsp_frame) ||
\t    synch_frame_event->reassoc_req_len >
\t    param_buf->num_reassoc_req_frame ||
\t    (synch_frame_event->reassoc_req_len &&
\t     !param_buf->reassoc_req_frame) ||
\t    synch_frame_event->reassoc_rsp_len >
\t    param_buf->num_reassoc_rsp_frame ||
\t    (synch_frame_event->reassoc_rsp_len &&
\t     !param_buf->reassoc_rsp_frame)) {""",
            ),
            (
                """\tif (rso_auth_start_ev->vdev_id > wma->max_bssid) {
\t\twma_err_rl("received invalid vdev_id %d",""",
                """\tif (rso_auth_start_ev->vdev_id >= wma->max_bssid) {
\t\twma_err_rl("received invalid vdev_id %d",""",
            ),
            (
                """\tnum_ch = (param_buf->num_channel_list <
\t\tWNI_CFG_VALID_CHANNEL_LIST_LEN) ?
\t\tparam_buf->num_channel_list :
\t\tWNI_CFG_VALID_CHANNEL_LIST_LEN;

\tresp = qdf_mem_malloc(sizeof(struct roam_scan_ch_resp) +
\t\tnum_ch * sizeof(param_buf->channel_list[0]));
\tif (!resp)
\t\treturn -EINVAL;

\tresp->chan_list = (uint32_t *)(resp + 1);
\tresp->vdev_id = vdev_id;
\tresp->command_resp = fixed_param->command_response;
\tresp->num_channels = param_buf->num_channel_list;""",
                """\tnum_ch = (param_buf->num_channel_list <
\t\tWNI_CFG_VALID_CHANNEL_LIST_LEN) ?
\t\tparam_buf->num_channel_list :
\t\tWNI_CFG_VALID_CHANNEL_LIST_LEN;

\tif (num_ch && !param_buf->channel_list) {
\t\twma_err_rl("NULL channel_list with num_ch %u", num_ch);
\t\treturn -EINVAL;
\t}

\tresp = qdf_mem_malloc(sizeof(struct roam_scan_ch_resp) +
\t\tnum_ch * sizeof(param_buf->channel_list[0]));
\tif (!resp)
\t\treturn -EINVAL;

\tresp->chan_list = (uint32_t *)(resp + 1);
\tresp->vdev_id = vdev_id;
\tresp->command_resp = fixed_param->command_response;
\tresp->num_channels = num_ch;""",
            ),
            (
                """\trem_len = len - sizeof(*fixed_param);""",
                """\tif (len < sizeof(*fixed_param)) {
\t\twma_err_rl("Invalid roam stats len %u", len);
\t\tgoto err;
\t}
\trem_len = len - sizeof(*fixed_param);""",
            ),
            (
                """\trem_len -= num_tlv * sizeof(wmi_roam_neighbor_report_info);
\tif (rem_len < (param_buf->num_roam_scan_chan_info *
\t\t       sizeof(wmi_roam_scan_channel_info))) {
\t\twma_err_rl("Invalid roam chan data num_tlv:%d",
\t\t\t   param_buf->num_roam_scan_chan_info);
\t\tgoto err;
\t}

\trem_len -= param_buf->num_roam_scan_chan_info *
\t\t   sizeof(wmi_roam_scan_channel_info);

\tif (rem_len < (param_buf->num_roam_ap_info *
\t\t       sizeof(wmi_roam_ap_info))) {
\t\twma_err_rl("Invalid roam ap data num_tlv:%d",
\t\t\t   param_buf->num_roam_ap_info);
\t\tgoto err;
\t}

\trem_len -= param_buf->num_roam_ap_info * sizeof(wmi_roam_ap_info);
\tif (rem_len < (param_buf->num_roam_neighbor_report_chan_info *
\t\t       sizeof(wmi_roam_neighbor_report_channel_info))) {
\t\twma_err_rl("Invalid roam neigb rpt chan data num_tlv:%d",
\t\t\t   param_buf->num_roam_neighbor_report_chan_info);
\t\tgoto err;
\t}

\trem_len -= param_buf->num_roam_neighbor_report_chan_info *
\t\t\tsizeof(wmi_roam_neighbor_report_channel_info);
\tif (rem_len < param_buf->num_roam_btm_response_info *
\t    sizeof(wmi_roam_btm_response_info)) {
\t\twma_err_rl("Invalid btm rsp data");
\t\tgoto err;
\t}

\trem_len -= param_buf->num_roam_btm_response_info *
\t\t\tsizeof(wmi_roam_btm_response_info);
\tif (rem_len < param_buf->num_roam_initial_info *
\t    sizeof(wmi_roam_initial_info)) {
\t\twma_err_rl("Invalid Initial roam info");
\t\tgoto err;
\t}

\trem_len -= param_buf->num_roam_initial_info *
\t\t\tsizeof(wmi_roam_initial_info);
\tif (rem_len < param_buf->num_roam_msg_info *
\t    sizeof(wmi_roam_msg_info)) {
\t\twma_err_rl("Invalid roam msg info");
\t\tgoto err;
\t}""",
                """\trem_len -= num_tlv * sizeof(wmi_roam_neighbor_report_info);
\tif (param_buf->num_roam_scan_chan_info >
\t    rem_len / sizeof(wmi_roam_scan_channel_info)) {
\t\twma_err_rl("Invalid roam chan data num_tlv:%d",
\t\t\t   param_buf->num_roam_scan_chan_info);
\t\tgoto err;
\t}

\trem_len -= param_buf->num_roam_scan_chan_info *
\t\t   sizeof(wmi_roam_scan_channel_info);

\tif (param_buf->num_roam_ap_info >
\t    rem_len / sizeof(wmi_roam_ap_info)) {
\t\twma_err_rl("Invalid roam ap data num_tlv:%d",
\t\t\t   param_buf->num_roam_ap_info);
\t\tgoto err;
\t}

\trem_len -= param_buf->num_roam_ap_info * sizeof(wmi_roam_ap_info);
\tif (param_buf->num_roam_neighbor_report_chan_info >
\t    rem_len / sizeof(wmi_roam_neighbor_report_channel_info)) {
\t\twma_err_rl("Invalid roam neigb rpt chan data num_tlv:%d",
\t\t\t   param_buf->num_roam_neighbor_report_chan_info);
\t\tgoto err;
\t}

\trem_len -= param_buf->num_roam_neighbor_report_chan_info *
\t\t\tsizeof(wmi_roam_neighbor_report_channel_info);
\tif (param_buf->num_roam_btm_response_info >
\t    rem_len / sizeof(wmi_roam_btm_response_info)) {
\t\twma_err_rl("Invalid btm rsp data");
\t\tgoto err;
\t}

\trem_len -= param_buf->num_roam_btm_response_info *
\t\t\tsizeof(wmi_roam_btm_response_info);
\tif (param_buf->num_roam_initial_info >
\t    rem_len / sizeof(wmi_roam_initial_info)) {
\t\twma_err_rl("Invalid Initial roam info");
\t\tgoto err;
\t}

\trem_len -= param_buf->num_roam_initial_info *
\t\t\tsizeof(wmi_roam_initial_info);
\tif (param_buf->num_roam_msg_info >
\t    rem_len / sizeof(wmi_roam_msg_info)) {
\t\twma_err_rl("Invalid roam msg info");
\t\tgoto err;
\t}""",
            ),
            (
                """\tif (param_buf->roam_msg_info && param_buf->num_roam_msg_info &&
\t    param_buf->num_roam_msg_info - rem_tlv) {
\t\tfor (i = 0; i < (param_buf->num_roam_msg_info - rem_tlv); i++) {
\t\t\troam_info = qdf_mem_malloc(sizeof(*roam_info));
\t\t\tif (!roam_info)
\t\t\t\treturn -ENOMEM;
\t\t\tstatus = wlan_cm_roam_extract_roam_msg_info(
\t\t\t\t\twma->wmi_handle, event,
\t\t\t\t\t&roam_info->roam_msg_info, rem_tlv + i);""",
                """\tif (param_buf->roam_msg_info &&
\t    param_buf->num_roam_msg_info > rem_tlv) {
\t\tuint32_t j;

\t\tfor (j = 0; j < (param_buf->num_roam_msg_info - rem_tlv); j++) {
\t\t\troam_info = qdf_mem_malloc(sizeof(*roam_info));
\t\t\tif (!roam_info)
\t\t\t\treturn -ENOMEM;
\t\t\tstatus = wlan_cm_roam_extract_roam_msg_info(
\t\t\t\t\twma->wmi_handle, event,
\t\t\t\t\t&roam_info->roam_msg_info, rem_tlv + j);""",
            ),
            (
                """\tframe_params =
\t\t(wmi_roam_frame_event_fixed_param *)param_buf->fixed_param;

\tif (!wma_is_vdev_valid(frame_params->vdev_id)) {""",
                """\tframe_params =
\t\t(wmi_roam_frame_event_fixed_param *)param_buf->fixed_param;
\tif (!frame_params) {
\t\twma_err("Received null fixed_param from target");
\t\treturn -EINVAL;
\t}

\tif (!wma_is_vdev_valid(frame_params->vdev_id)) {""",
            ),
            (
                """\tevent = param_buf->fixed_param;

\trssi.request_id = event->request_id;""",
                """\tevent = param_buf->fixed_param;
\tif (!event) {
\t\twma_err("Invalid rssi breached fixed param");
\t\treturn -EINVAL;
\t}

\trssi.request_id = event->request_id;""",
            ),
            (
                """\tif (param->hw_mode_transition_fixed_param) {
\t\thw_mode_trans_ind = qdf_mem_malloc(sizeof(*hw_mode_trans_ind));""",
                """\tif (param->hw_mode_transition_fixed_param) {
\t\tif (param->hw_mode_transition_fixed_param->
\t\t    num_vdev_mac_entries > MAX_VDEV_SUPPORTED ||
\t\t    param->hw_mode_transition_fixed_param->
\t\t    num_vdev_mac_entries >
\t\t    param->
\t\t    num_wmi_pdev_set_hw_mode_response_vdev_mac_mapping ||
\t\t    (param->hw_mode_transition_fixed_param->
\t\t     num_vdev_mac_entries &&
\t\t     !param->wmi_pdev_set_hw_mode_response_vdev_mac_mapping)) {
\t\t\twma_err("Invalid hw_mode transition vdev_mac entries %u",
\t\t\t\tparam->hw_mode_transition_fixed_param->
\t\t\t\tnum_vdev_mac_entries);
\t\t\treturn -EINVAL;
\t\t}
\t\thw_mode_trans_ind = qdf_mem_malloc(sizeof(*hw_mode_trans_ind));""",
            ),
            (
                """\twmi_event = param_buf->fixed_param;
\tif (wmi_event->vdev_id >= wma_handle->max_bssid) {""",
                """\twmi_event = param_buf->fixed_param;
\tif (!wmi_event) {
\t\twma_err("Invalid roam event fixed param");
\t\treturn -EINVAL;
\t}
\tif (wmi_event->vdev_id >= wma_handle->max_bssid) {""",
            ),
            (
                """\t\tif (wmi_event->notif_params1)
\t\t\tframe = param_buf->deauth_disassoc_frame;""",
                """\t\tif (wmi_event->notif_params1) {
\t\t\tif (wmi_event->notif_params1 >
\t\t\t    param_buf->num_deauth_disassoc_frame ||
\t\t\t    !param_buf->deauth_disassoc_frame) {
\t\t\t\twma_err("Invalid deauth_disassoc_frame len %u (num %u)",
\t\t\t\t\twmi_event->notif_params1,
\t\t\t\t\tparam_buf->num_deauth_disassoc_frame);
\t\t\t\treturn -EINVAL;
\t\t\t}
\t\t\tframe = param_buf->deauth_disassoc_frame;
\t\t}""",
            ),
            (
                """\tsrc_list = param_buf->blacklist_with_timeout;
\tif (len < (sizeof(*resp_event) + (num_entries * sizeof(*src_list)))) {""",
                """\tsrc_list = param_buf->blacklist_with_timeout;
\tif (!src_list ||
\t    len < (sizeof(*resp_event) + (num_entries * sizeof(*src_list)))) {""",
            ),
            (
                """\tsrc_list = param_buf->pmkid_request;
\tif (len < (sizeof(*roam_pmkid_req_ev) +
\t\t(num_entries * sizeof(*src_list)))) {""",
                """\tsrc_list = param_buf->pmkid_request;
\tif ((num_entries && !src_list) ||
\t    len < (sizeof(*roam_pmkid_req_ev) +
\t\t(num_entries * sizeof(*src_list)))) {""",
            ),
            (
                """\tstatus = wma->csr_roam_pmkid_req_cb(roam_pmkid_req_ev->vdev_id,
\t\t\t\t\t    dst_list);""",
                """\tif (!wma->csr_roam_pmkid_req_cb) {
\t\twma_err("csr_roam_pmkid_req_cb is NULL");
\t\tqdf_mem_free(dst_list);
\t\treturn -EINVAL;
\t}
\tstatus = wma->csr_roam_pmkid_req_cb(roam_pmkid_req_ev->vdev_id,
\t\t\t\t\t    dst_list);""",
            ),
        ],
    )

    # 27. core/sme/src/csr/csr_cmd_process.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/csr/csr_cmd_process.c",
        "COS17_R7_W4_CSR_CMD_PROC_FIX",
        "csr_cmd_process.c: validate sme_rsp NULL and vdev_id bounds in csr_msg_processor",
        [
            (
                """\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\ttSirSmeRsp *sme_rsp = (tSirSmeRsp *) msg_buf;
\tuint8_t vdev_id = sme_rsp->vdev_id;
\tenum csr_roam_state cur_state;""",
                """\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\ttSirSmeRsp *sme_rsp = (tSirSmeRsp *) msg_buf;
\tuint8_t vdev_id;
\tenum csr_roam_state cur_state;

\t/* COS17_R7_W4_CSR_CMD_PROC_FIX */
\tif (!sme_rsp || sme_rsp->vdev_id >= WLAN_MAX_VDEVS) {
\t\tsme_err("Invalid sme_rsp or vdev_id");
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tvdev_id = sme_rsp->vdev_id;""",
            ),
        ],
    )

    # 28. core/sme/src/nan/nan_datapath_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/nan/nan_datapath_api.c",
        "COS17_R7_W4_SME_NAN_DP_FIX",
        "nan_datapath_api.c: validate session in csr_roam_start_ndi",
        [
            (
                """\tQDF_STATUS status;
\tstruct bss_config_param bss_cfg = {0};

\t/* Build BSS configuration from profile */""",
                """\tQDF_STATUS status;
\tstruct bss_config_param bss_cfg = {0};

\t/* COS17_R7_W4_SME_NAN_DP_FIX */
\tif (!CSR_IS_SESSION_VALID(mac_ctx, session)) {
\t\tsme_err("Invalid session %u", session);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\t/* Build BSS configuration from profile */""",
            ),
        ],
    )

    # 29. core/sme/src/common/sme_ft_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/common/sme_ft_api.c",
        "COS17_R7_W4_SME_FT_API_FIX",
        "sme_ft_api.c: validate ft_ies/ric_ies pointers and psavedFTPreAuthRsp NULL",
        [
            (
                """\tif (!pSession) {
\t\tsme_err("pSession is NULL");
\t\treturn;
\t}

\t*ft_ies_length = 0;

\tstatus = sme_acquire_global_lock(&mac->sme);
\tif (!(QDF_IS_STATUS_SUCCESS(status)))
\t\treturn;

\t/* All or nothing - proceed only if both BSSID and FT IE fit */""",
                """\t/* COS17_R7_W4_SME_FT_API_FIX */
\tif (!pSession || !ft_ies || !ft_ies_length) {
\t\tsme_err("pSession or ft_ies is NULL");
\t\treturn;
\t}

\t*ft_ies_length = 0;

\tstatus = sme_acquire_global_lock(&mac->sme);
\tif (!(QDF_IS_STATUS_SUCCESS(status)))
\t\treturn;

\tif (!pSession->ftSmeContext.psavedFTPreAuthRsp) {
\t\tsme_release_global_lock(&mac->sme);
\t\treturn;
\t}

\t/* All or nothing - proceed only if both BSSID and FT IE fit */""",
            ),
            (
                """\tif (!pSession) {
\t\tsme_err("pSession is NULL");
\t\treturn;
\t}

\t*ric_ies_length = 0;

\tstatus = sme_acquire_global_lock(&mac->sme);
\tif (!(QDF_IS_STATUS_SUCCESS(status)))
\t\treturn;

\t/* All or nothing */""",
                """\tif (!pSession || !ric_ies || !ric_ies_length) {
\t\tsme_err("pSession or ric_ies is NULL");
\t\treturn;
\t}

\t*ric_ies_length = 0;

\tstatus = sme_acquire_global_lock(&mac->sme);
\tif (!(QDF_IS_STATUS_SUCCESS(status)))
\t\treturn;

\tif (!pSession->ftSmeContext.psavedFTPreAuthRsp) {
\t\tsme_release_global_lock(&mac->sme);
\t\treturn;
\t}

\t/* All or nothing */""",
            ),
        ],
    )

    # 30. core/sme/src/csr/csr_link_list.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/csr/csr_link_list.c",
        "COS17_R7_W4_CSR_LINK_LIST_FIX",
        "csr_link_list.c: validate pEntry and pNewEntry NULL in csr_ll_insert_entry",
        [
            (
                """void csr_ll_insert_entry(tDblLinkList *pList, tListElem *pEntry,
\t\t\t tListElem *pNewEntry, bool fInterlocked)
{
\tif (!pList) {
\t\tQDF_TRACE(QDF_MODULE_ID_SME, QDF_TRACE_LEVEL_ERROR,
\t\t\t  "%s: Error!! pList is Null", __func__);
\t\treturn;
\t}""",
                """void csr_ll_insert_entry(tDblLinkList *pList, tListElem *pEntry,
\t\t\t tListElem *pNewEntry, bool fInterlocked)
{
\t/* COS17_R7_W4_CSR_LINK_LIST_FIX */
\tif (!pList || !pEntry || !pNewEntry) {
\t\tQDF_TRACE(QDF_MODULE_ID_SME, QDF_TRACE_LEVEL_ERROR,
\t\t\t  "%s: Error!! NULL list or entry", __func__);
\t\treturn;
\t}""",
            ),
        ],
    )

    # 31. core/sme/src/common/sme_power_save.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/common/sme_power_save.c",
        "COS17_R7_W4_SME_PS_FIX",
        "sme_power_save.c: validate session_id bounds and ts_info/request NULL guards",
        [
            (
                """void sme_set_tspec_uapsd_mask_per_session(struct mac_context *mac_ctx,
\t\t\t\t\t  struct mac_ts_info *ts_info,
\t\t\t\t\t  uint8_t session_id)
{
\tuint8_t user_prio = (uint8_t) ts_info->traffic.userPrio;
\tuint16_t direction = ts_info->traffic.direction;
\tuint8_t ac = upToAc(user_prio);
\tstruct ps_global_info *ps_global_info = &mac_ctx->sme.ps_global_info;
\tstruct ps_params *ps_param = &ps_global_info->ps_params[session_id];""",
                """void sme_set_tspec_uapsd_mask_per_session(struct mac_context *mac_ctx,
\t\t\t\t\t  struct mac_ts_info *ts_info,
\t\t\t\t\t  uint8_t session_id)
{
\t/* COS17_R7_W4_SME_PS_FIX */
\tuint8_t user_prio;
\tuint16_t direction;
\tuint8_t ac;
\tstruct ps_global_info *ps_global_info;
\tstruct ps_params *ps_param;

\tif (!mac_ctx || !ts_info || session_id >= WLAN_MAX_VDEVS) {
\t\tsme_err("Invalid params or session_id %u", session_id);
\t\treturn;
\t}

\tuser_prio = (uint8_t) ts_info->traffic.userPrio;
\tdirection = ts_info->traffic.direction;
\tac = upToAc(user_prio);
\tps_global_info = &mac_ctx->sme.ps_global_info;
\tps_param = &ps_global_info->ps_params[session_id];""",
            ),
            (
                """\tstruct mac_context *mac_ctx = MAC_CONTEXT(mac_handle);
\tstruct csr_roam_session *session = CSR_GET_SESSION(mac_ctx, session_id);

\tQDF_TRACE(QDF_MODULE_ID_SME, QDF_TRACE_LEVEL_DEBUG,
\t\t\t"%s: IP address = %d.%d.%d.%d", __func__,""",
                """\tstruct mac_context *mac_ctx = MAC_CONTEXT(mac_handle);
\tstruct csr_roam_session *session = CSR_GET_SESSION(mac_ctx, session_id);

\tif (!request) {
\t\tsme_err("request is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tQDF_TRACE(QDF_MODULE_ID_SME, QDF_TRACE_LEVEL_DEBUG,
\t\t\t"%s: IP address = %d.%d.%d.%d", __func__,""",
            ),
            (
                """\tif (!session) {
\t\tsme_err("Session not found");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tqdf_copy_macaddr(&request->bssid, &session->connectedProfile.bssid);""",
                """\tif (!session || !request) {
\t\tsme_err("Session or request not found");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tqdf_copy_macaddr(&request->bssid, &session->connectedProfile.bssid);""",
            ),
            (
                """QDF_STATUS sme_ps_enable_auto_ps_timer(mac_handle_t mac_handle,
\t\t\t\t       uint32_t session_id, uint32_t timeout)
{
\tstruct mac_context *mac_ctx = MAC_CONTEXT(mac_handle);
\tstruct ps_global_info *ps_global_info = &mac_ctx->sme.ps_global_info;
\tstruct ps_params *ps_param = &ps_global_info->ps_params[session_id];""",
                """QDF_STATUS sme_ps_enable_auto_ps_timer(mac_handle_t mac_handle,
\t\t\t\t       uint32_t session_id, uint32_t timeout)
{
\tstruct mac_context *mac_ctx = MAC_CONTEXT(mac_handle);
\tstruct ps_global_info *ps_global_info = &mac_ctx->sme.ps_global_info;
\tstruct ps_params *ps_param;""",
            ),
            (
                """\tQDF_TIMER_STATE cur_state;
\tbool usr_cfg_ps_enable;

\tusr_cfg_ps_enable =""",
                """\tQDF_TIMER_STATE cur_state;
\tbool usr_cfg_ps_enable;

\tif (session_id >= WLAN_MAX_VDEVS) {
\t\tsme_err("Invalid session_id %u", session_id);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tps_param = &ps_global_info->ps_params[session_id];

\tusr_cfg_ps_enable =""",
            ),
            (
                """QDF_STATUS sme_ps_open_per_session(mac_handle_t mac_handle, uint32_t session_id)
{
\tstruct mac_context *mac_ctx = MAC_CONTEXT(mac_handle);
\tstruct ps_global_info *ps_global_info = &mac_ctx->sme.ps_global_info;
\tstruct ps_params *ps_param = &ps_global_info->ps_params[session_id];

\tps_param->session_id = session_id;""",
                """QDF_STATUS sme_ps_open_per_session(mac_handle_t mac_handle, uint32_t session_id)
{
\tstruct mac_context *mac_ctx = MAC_CONTEXT(mac_handle);
\tstruct ps_global_info *ps_global_info = &mac_ctx->sme.ps_global_info;
\tstruct ps_params *ps_param;

\tif (session_id >= WLAN_MAX_VDEVS) {
\t\tsme_err("Invalid session_id %u", session_id);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tps_param = &ps_global_info->ps_params[session_id];

\tps_param->session_id = session_id;""",
            ),
            (
                """QDF_STATUS sme_ps_close_per_session(mac_handle_t mac_handle,
\t\t\t\t    uint32_t session_id)
{

\tstruct mac_context *mac_ctx = MAC_CONTEXT(mac_handle);
\tstruct ps_global_info *ps_global_info = &mac_ctx->sme.ps_global_info;
\tstruct ps_params *ps_param = &ps_global_info->ps_params[session_id];
\tQDF_STATUS qdf_status = QDF_STATUS_SUCCESS;""",
                """QDF_STATUS sme_ps_close_per_session(mac_handle_t mac_handle,
\t\t\t\t    uint32_t session_id)
{
\tstruct mac_context *mac_ctx = MAC_CONTEXT(mac_handle);
\tstruct ps_global_info *ps_global_info = &mac_ctx->sme.ps_global_info;
\tstruct ps_params *ps_param;
\tQDF_STATUS qdf_status = QDF_STATUS_SUCCESS;

\tif (session_id >= WLAN_MAX_VDEVS) {
\t\tsme_err("Invalid session_id %u", session_id);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tps_param = &ps_global_info->ps_params[session_id];""",
            ),
        ],
    )

    # 32. core/sme/src/csr/csr_neighbor_roam.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/csr/csr_neighbor_roam.c",
        "COS17_R7_W4_CSR_NBR_ROAM_FIX",
        "csr_neighbor_roam.c: validate session_id/NULL guards before deref and fix freq_list leak",
        [
            (
                """QDF_STATUS csr_neighbor_roam_update_config(struct mac_context *mac_ctx,
\t\tuint8_t session_id, uint8_t value, uint8_t reason)
{
\ttpCsrNeighborRoamControlInfo pNeighborRoamInfo =
\t    &mac_ctx->roam.neighborRoamInfo[session_id];
\ttpCsrNeighborRoamCfgParams cfg_params;
\tstruct cm_roam_values_copy src_cfg = {};
\teCsrNeighborRoamState state;
\tuint8_t old_value;

\tif (!pNeighborRoamInfo) {
\t\tsme_err("Invalid Session ID %d", session_id);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """QDF_STATUS csr_neighbor_roam_update_config(struct mac_context *mac_ctx,
\t\tuint8_t session_id, uint8_t value, uint8_t reason)
{
\t/* COS17_R7_W4_CSR_NBR_ROAM_FIX */
\ttpCsrNeighborRoamControlInfo pNeighborRoamInfo;
\ttpCsrNeighborRoamCfgParams cfg_params;
\tstruct cm_roam_values_copy src_cfg = {};
\teCsrNeighborRoamState state;
\tuint8_t old_value;

\tif (session_id >= WLAN_MAX_VDEVS) {
\t\tsme_err("Invalid Session ID %d", session_id);
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tpNeighborRoamInfo = &mac_ctx->roam.neighborRoamInfo[session_id];""",
            ),
            (
                """\tchan_info = &nbr_roam_info->roamChannelInfo.currentChannelListInfo;
\tnum_ch = chan_info->numOfChannels;
\tif (num_ch) {""",
                """\tchan_info = &nbr_roam_info->roamChannelInfo.currentChannelListInfo;
\tnum_ch = chan_info->numOfChannels;
\tif (num_ch && chan_info->freq_list) {""",
            ),
            (
                """\tuint8_t i = 0;
\tuint8_t numChannels = 0;
\tuint32_t curr_ap_op_chan_freq =
\t\tmac->roam.neighborRoamInfo[sessionId].curr_ap_op_chan_freq;
\t/* Check for NULL pointer */
\tif (!input_chan_freq_list)
\t\treturn QDF_STATUS_E_INVAL;""",
                """\tuint8_t i = 0;
\tuint8_t numChannels = 0;
\tuint32_t curr_ap_op_chan_freq;

\tif (sessionId >= WLAN_MAX_VDEVS || !pMergedOutputNumOfChannels)
\t\treturn QDF_STATUS_E_INVAL;

\tcurr_ap_op_chan_freq =
\t\tmac->roam.neighborRoamInfo[sessionId].curr_ap_op_chan_freq;
\t/* Check for NULL pointer */
\tif (!input_chan_freq_list)
\t\treturn QDF_STATUS_E_INVAL;""",
            ),
            (
                """\tif (MLME_IS_ROAM_SYNCH_IN_PROGRESS(mac->psoc, session_id) &&
\t    eSIR_ROAM_AUTH_STATUS_AUTHENTICATED ==
\t     session->roam_synch_data->authStatus) {""",
                """\tif (MLME_IS_ROAM_SYNCH_IN_PROGRESS(mac->psoc, session_id) &&
\t    session->roam_synch_data &&
\t    eSIR_ROAM_AUTH_STATUS_AUTHENTICATED ==
\t     session->roam_synch_data->authStatus) {""",
            ),
            (
                """\tstatus = csr_neighbor_roam_init11r_assoc_info(mac);
\tif (QDF_STATUS_SUCCESS != status) {
\t\tsme_err("LL Open of roam able AP List failed");
\t\tspecific_chan_info->freq_list = NULL;
\t\tspecific_chan_info->numOfChannels = 0;
\t\tcsr_ll_close(&pNeighborRoamInfo->roamableAPList);
\t\treturn QDF_STATUS_E_RESOURCES;
\t}""",
                """\tstatus = csr_neighbor_roam_init11r_assoc_info(mac);
\tif (QDF_STATUS_SUCCESS != status) {
\t\tsme_err("LL Open of roam able AP List failed");
\t\tqdf_mem_free(specific_chan_info->freq_list);
\t\tspecific_chan_info->freq_list = NULL;
\t\tspecific_chan_info->numOfChannels = 0;
\t\tcsr_ll_close(&pNeighborRoamInfo->roamableAPList);
\t\treturn QDF_STATUS_E_RESOURCES;
\t}""",
            ),
            (
                """\ttAniHandoffReq *handoff_req = (tAniHandoffReq *) msg;
\tuint32_t session_id = handoff_req->sessionId;
\ttpCsrNeighborRoamControlInfo roam_ctrl_info =
\t\t&mac_ctx->roam.neighborRoamInfo[session_id];
\tQDF_STATUS status = QDF_STATUS_SUCCESS;

\t/* we must be in connected state, if not ignore it */
\tif (eCSR_NEIGHBOR_ROAM_STATE_CONNECTED !=
\t\troam_ctrl_info->neighborRoamState) {
\t\tsme_err("Received in not CONNECTED state. Ignore it");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\t/* save the handoff info came from HDD as part of the reassoc req */
\thandoff_req = (tAniHandoffReq *) msg;
\tif (!handoff_req) {
\t\tsme_err("Received msg is NULL");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\ttAniHandoffReq *handoff_req = (tAniHandoffReq *) msg;
\tuint32_t session_id;
\ttpCsrNeighborRoamControlInfo roam_ctrl_info;
\tQDF_STATUS status = QDF_STATUS_SUCCESS;

\tif (!handoff_req) {
\t\tsme_err("Received msg is NULL");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tsession_id = handoff_req->sessionId;
\tif (session_id >= WLAN_MAX_VDEVS) {
\t\tsme_err("Invalid session_id %u", session_id);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\troam_ctrl_info = &mac_ctx->roam.neighborRoamInfo[session_id];

\t/* we must be in connected state, if not ignore it */
\tif (eCSR_NEIGHBOR_ROAM_STATE_CONNECTED !=
\t\troam_ctrl_info->neighborRoamState) {
\t\tsme_err("Received in not CONNECTED state. Ignore it");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
        ],
    )

    # 33. core/sme/src/rrm/sme_rrm.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/rrm/sme_rrm.c",
        "COS17_R7_W4_SME_RRM_FIX",
        "sme_rrm.c: guard measurement_idx/SSID/chan/beacon_rpt bounds, num_scan_results wrap, and req/vdev leak",
        [
            (
                """\tQDF_STATUS status = QDF_STATUS_E_FAILURE;
\ttpRrmSMEContext rrm_ctx =
\t\t\t&mac_ctx->rrm.rrmSmeContext[measurement_index];
\tstruct bss_description *tmp_bss_desc[SIR_BCN_REPORT_MAX_BSS_DESC] = {0};

\tif (!result_arr && !msrmnt_status) {""",
                """\t/* COS17_R7_W4_SME_RRM_FIX */
\tQDF_STATUS status = QDF_STATUS_E_FAILURE;
\ttpRrmSMEContext rrm_ctx;
\tstruct bss_description *tmp_bss_desc[SIR_BCN_REPORT_MAX_BSS_DESC] = {0};

\tif (measurement_index >= MAX_MEASUREMENT_REQUEST) {
\t\tsme_err("Invalid measurement_index %u", measurement_index);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\trrm_ctx = &mac_ctx->rrm.rrmSmeContext[measurement_index];

\tif (!result_arr && !msrmnt_status) {""",
            ),
            (
                """\tQDF_STATUS status;
\tuint8_t num_scan_results, counter = 0;""",
                """\tQDF_STATUS status;
\tuint32_t num_scan_results;
\tuint8_t counter = 0;""",
            ),
            (
                """\tnum_scan_results = csr_ll_count(&result_list->List);
\tif (!num_scan_results) {
\t\tsme_err("num_scan_results is %d", num_scan_results);
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto rrm_send_scan_results_done;
\t}

\tsme_debug("num_scan_results %d", num_scan_results);""",
                """\tnum_scan_results = csr_ll_count(&result_list->List);
\tif (!num_scan_results) {
\t\tsme_err("num_scan_results is %u", num_scan_results);
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto rrm_send_scan_results_done;
\t}
\tif (num_scan_results > 0xFFU)
\t\tnum_scan_results = 0xFFU;

\tsme_debug("num_scan_results %u", num_scan_results);""",
            ),
            (
                """\t\tif (sme_rrm_ctx->ssId.length) {
\t\t\treq->scan_req.num_ssids = 1;
\t\t\tqdf_mem_copy(&req->scan_req.ssid[0].ssid,
\t\t\t\t\tsme_rrm_ctx->ssId.ssId,
\t\t\t\t\tsme_rrm_ctx->ssId.length);
\t\t\treq->scan_req.ssid[0].length = sme_rrm_ctx->ssId.length;
\t\t}""",
                """\t\tif (sme_rrm_ctx->ssId.length) {
\t\t\tuint8_t ssid_len =
\t\t\t\tQDF_MIN(sme_rrm_ctx->ssId.length,
\t\t\t\t\t(uint8_t)WLAN_SSID_MAX_LEN);

\t\t\treq->scan_req.num_ssids = 1;
\t\t\tqdf_mem_copy(&req->scan_req.ssid[0].ssid,
\t\t\t\t     sme_rrm_ctx->ssId.ssId,
\t\t\t\t     ssid_len);
\t\t\treq->scan_req.ssid[0].length = ssid_len;
\t\t}""",
            ),
            (
                """\t\t/* set requestType to full scan */
\t\treq->scan_req.chan_list.num_chan =
\t\t\tsme_rrm_ctx->channelList.numOfChannels;
\t\tbuff_len = (QDF_MIN(req->scan_req.chan_list.num_chan,
\t\t\t    RRM_MAX_CHAN_TO_PRINT) * RRM_CHAN_WEIGHT_CHAR_LEN)
\t\t\t    + 1;
\t\tchan_buff = qdf_mem_malloc(buff_len);
\t\tif (!chan_buff) {
\t\t\tstatus = QDF_STATUS_E_NOMEM;
\t\t\tgoto send_ind;
\t\t}""",
                """\t\t/* set requestType to full scan */
\t\treq->scan_req.chan_list.num_chan =
\t\t\tQDF_MIN((uint32_t)sme_rrm_ctx->channelList.numOfChannels,
\t\t\t\t(uint32_t)NUM_CHANNELS);
\t\tbuff_len = (QDF_MIN(req->scan_req.chan_list.num_chan,
\t\t\t    RRM_MAX_CHAN_TO_PRINT) * RRM_CHAN_WEIGHT_CHAR_LEN)
\t\t\t    + 1;
\t\tchan_buff = qdf_mem_malloc(buff_len);
\t\tif (!chan_buff) {
\t\t\tqdf_mem_free(req);
\t\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_LEGACY_SME_ID);
\t\t\tstatus = QDF_STATUS_E_NOMEM;
\t\t\tgoto send_ind;
\t\t}""",
            ),
            (
                """\tsme_rrm_ctx = &mac->rrm.rrmSmeContext[beacon_req->measurement_idx];
\trrm_context = mac->rrm.rrmPEContext;""",
                """\tif (!beacon_req ||
\t    beacon_req->measurement_idx >= MAX_MEASUREMENT_REQUEST) {
\t\tsme_err("Invalid beacon_req or measurement_idx");
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tsme_rrm_ctx = &mac->rrm.rrmSmeContext[beacon_req->measurement_idx];
\trrm_context = mac->rrm.rrmPEContext;""",
            ),
            (
                """\t\t/* Add all the channel in the regulatory domain. */
\t\tlen = mac->mlme_cfg->reg.valid_channel_list_num;
\t\tif (sme_rrm_ctx->channelList.freq_list) {""",
                """\t\t/* Add all the channel in the regulatory domain. */
\t\tlen = mac->mlme_cfg->reg.valid_channel_list_num;
\t\tif (!len) {
\t\t\tstatus = QDF_STATUS_E_INVAL;
\t\t\tsme_rrm_ctx->channelList.numOfChannels = 0;
\t\t\tgoto cleanup;
\t\t}
\t\tif (sme_rrm_ctx->channelList.freq_list) {""",
            ),
            (
                """\t\tif (chan_valid) {
\t\t\trrm_context.
\t\t\tbeacon_rpt_chan_list[rrm_context.beacon_rpt_chan_num] =
\t\t\t\t\t\t\tlocal_bcn_chan_freq;
\t\t\trrm_context.beacon_rpt_chan_num++;

\t\t\tif (rrm_context.beacon_rpt_chan_num >=
\t\t\t    MAX_NUM_CHANNELS) {
\t\t\t    /* this should never happen */
\t\t\t\tsme_err("Reset beacon_rpt_chan_num : %d",
\t\t\t\t\trrm_context.beacon_rpt_chan_num);
\t\t\t\trrm_context.beacon_rpt_chan_num = 0;
\t\t\t}
\t\t\tlocal_rrm_freq_list[local_num_channel] =
\t\t\t\t\t\t\tlocal_bcn_chan_freq;
\t\t\tlocal_num_channel++;
\t\t}""",
                """\t\tif (chan_valid) {
\t\t\tif (rrm_context.beacon_rpt_chan_num >=
\t\t\t    MAX_NUM_CHANNELS) {
\t\t\t\t/* this should never happen */
\t\t\t\tsme_err("Reset beacon_rpt_chan_num : %d",
\t\t\t\t\trrm_context.beacon_rpt_chan_num);
\t\t\t\trrm_context.beacon_rpt_chan_num = 0;
\t\t\t}
\t\t\trrm_context.
\t\t\tbeacon_rpt_chan_list[rrm_context.beacon_rpt_chan_num] =
\t\t\t\t\t\t\tlocal_bcn_chan_freq;
\t\t\trrm_context.beacon_rpt_chan_num++;
\t\t\tlocal_rrm_freq_list[local_num_channel] =
\t\t\t\t\t\t\tlocal_bcn_chan_freq;
\t\t\tlocal_num_channel++;
\t\t}""",
            ),
            (
                """\tsme_debug("Request to send Neighbor report request received ");
\tif (!CSR_IS_SESSION_VALID(mac, sessionId)) {""",
                """\tsme_debug("Request to send Neighbor report request received ");
\tif (!pNeighborReq || !callbackInfo) {
\t\tsme_err("Invalid pNeighborReq or callbackInfo");
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tif (!CSR_IS_SESSION_VALID(mac, sessionId)) {""",
            ),
            (
                """\t/* Purge the cache on reception of unsolicited neighbor report */
\tif (!mac->rrm.rrmSmeContext[neighbor_rpt->measurement_idx].""",
                """\tif (!neighbor_rpt ||
\t    neighbor_rpt->measurement_idx >= MAX_MEASUREMENT_REQUEST) {
\t\tsme_err("Invalid neighbor_rpt or measurement_idx");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\t/* Purge the cache on reception of unsolicited neighbor report */
\tif (!mac->rrm.rrmSmeContext[neighbor_rpt->measurement_idx].""",
            ),
        ],
    )

    # 34. core/sme/src/csr/csr_api_scan.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/csr/csr_api_scan.c",
        "COS17_R7_W4_CSR_API_SCAN_FIX",
        "csr_api_scan.c: remove NULL memcpy & bss_list double-frees, guard vdev/hdr/len/SSID/chan bounds",
        [
            (
                """\t/* pvIes is unsued in success/failure */
\ttemp->Result.pvIes = NULL;

\tqdf_mem_copy(temp->Result.pvIes,
\t\t\tscan_result->Result.pvIes,
\t\t\tsizeof(*scan_result->Result.pvIes));""",
                """\t/* COS17_R7_W4_CSR_API_SCAN_FIX */
\t/* pvIes is unused in success/failure */
\ttemp->Result.pvIes = NULL;""",
            ),
            (
                """\tvdev = wlan_objmgr_get_vdev_by_macaddr_from_psoc(mac_ctx->psoc,
\t\t\t\tpdev_id,
\t\t\t\tsession->self_mac_addr.bytes,
\t\t\t\tWLAN_LEGACY_SME_ID);
\tucfg_scan_init_default_params(vdev, req);""",
                """\tvdev = wlan_objmgr_get_vdev_by_macaddr_from_psoc(mac_ctx->psoc,
\t\t\t\tpdev_id,
\t\t\t\tsession->self_mac_addr.bytes,
\t\t\t\tWLAN_LEGACY_SME_ID);
\tif (!vdev) {
\t\tsme_err("vdev is NULL");
\t\tqdf_mem_free(req);
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto error;
\t}
\tucfg_scan_init_default_params(vdev, req);""",
            ),
            (
                """\tif (profile->ChannelInfo.numOfChannels) {
\t\tfor (i = 0; i < profile->ChannelInfo.numOfChannels; i++) {""",
                """\tif (profile->ChannelInfo.numOfChannels &&
\t    profile->ChannelInfo.freq_list) {
\t\tfor (i = 0; i < profile->ChannelInfo.numOfChannels &&
\t\t     num_chan < NUM_CHANNELS; i++) {""",
            ),
            (
                """\t\tif (profile->SSIDs.SSIDList[0].SSID.length > WLAN_SSID_MAX_LEN) {
\t\t\tsme_debug("wrong ssid length = %d",
\t\t\t\t\tprofile->SSIDs.SSIDList[0].SSID.length);
\t\t\tstatus = QDF_STATUS_E_INVAL;
\t\t\tgoto error;
\t\t}""",
                """\t\tif (profile->SSIDs.SSIDList[0].SSID.length > WLAN_SSID_MAX_LEN) {
\t\t\tsme_debug("wrong ssid length = %d",
\t\t\t\t\tprofile->SSIDs.SSIDList[0].SSID.length);
\t\t\tif (req->scan_req.extraie.ptr)
\t\t\t\tqdf_mem_free(req->scan_req.extraie.ptr);
\t\t\tqdf_mem_free(req);
\t\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_LEGACY_SME_ID);
\t\t\tstatus = QDF_STATUS_E_INVAL;
\t\t\tgoto error;
\t\t}""",
            ),
            (
                """\tQDF_TRACE_HEX_DUMP(QDF_MODULE_ID_SME, QDF_TRACE_LEVEL_DEBUG,
\t\t\t   pchan_freq_list, NumChannels);
\tfor (i = 0; i < NumChannels; i++) {""",
                """\tif (NumChannels > CFG_VALID_CHANNEL_LIST_LEN) {
\t\tsme_err("NumChannels %u exceeds max %u",
\t\t\tNumChannels, CFG_VALID_CHANNEL_LIST_LEN);
\t\tNumChannels = CFG_VALID_CHANNEL_LIST_LEN;
\t}
\tQDF_TRACE_HEX_DUMP(QDF_MODULE_ID_SME, QDF_TRACE_LEVEL_DEBUG,
\t\t\t   pchan_freq_list, NumChannels);
\tfor (i = 0; i < NumChannels; i++) {""",
            ),
            (
                """\tif (!pSession) {
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tsme_debug("Current bssid::"QDF_MAC_ADDR_FMT,""",
                """\tif (!pSession || !pSession->pConnectBssDesc) {
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tsme_debug("Current bssid::"QDF_MAC_ADDR_FMT,""",
            ),
            (
                """\tlength = roam_sync_ind_ptr->beaconProbeRespLength -
\t\t(SIR_MAC_HDR_LEN_3A + SIR_MAC_B_PR_SSID_OFFSET);""",
                """\tif (roam_sync_ind_ptr->beaconProbeRespLength <
\t    (SIR_MAC_HDR_LEN_3A + SIR_MAC_B_PR_SSID_OFFSET)) {
\t\tsme_err("Invalid beaconProbeRespLength %u",
\t\t\troam_sync_ind_ptr->beaconProbeRespLength);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tlength = roam_sync_ind_ptr->beaconProbeRespLength -
\t\t(SIR_MAC_HDR_LEN_3A + SIR_MAC_B_PR_SSID_OFFSET);""",
            ),
            (
                """\tif (csr_ll_is_list_empty(&bss_list->List, LL_ACCESS_NOLOCK)) {
\t\tQDF_TRACE(QDF_MODULE_ID_SME, QDF_TRACE_LEVEL_ERROR,
\t\t\t\tFL("bss_list->List is empty"));
\t\tqdf_mem_free(bss_list);
\t\treturn NULL;
\t}""",
                """\tif (csr_ll_is_list_empty(&bss_list->List, LL_ACCESS_NOLOCK)) {
\t\tQDF_TRACE(QDF_MODULE_ID_SME, QDF_TRACE_LEVEL_ERROR,
\t\t\t\tFL("bss_list->List is empty"));
\t\treturn NULL;
\t}""",
            ),
            (
                """\tif (csr_ll_is_list_empty(&bss_list->List, LL_ACCESS_NOLOCK)) {
\t\tQDF_TRACE(QDF_MODULE_ID_SME, QDF_TRACE_LEVEL_ERROR,
\t\t\t  FL("bss_list->List is empty"));
\t\tqdf_mem_free(bss_list);
\t\tgoto end;
\t}""",
                """\tif (csr_ll_is_list_empty(&bss_list->List, LL_ACCESS_NOLOCK)) {
\t\tQDF_TRACE(QDF_MODULE_ID_SME, QDF_TRACE_LEVEL_ERROR,
\t\t\t  FL("bss_list->List is empty"));
\t\tgoto end;
\t}""",
            ),
            (
                """\thdr = (tpSirMacMgmtHdr)scan_entry->raw_frame.ptr;

\tbss_len = (uint16_t)(offsetof(struct bss_description,
\t\t\t   ieFields[0]) + ie_len);""",
                """\thdr = (tpSirMacMgmtHdr)scan_entry->raw_frame.ptr;
\tif (!hdr) {
\t\tsme_err("raw_frame ptr is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tif (ie_len > (0xFFFFU - offsetof(struct bss_description,
\t\t\t\t\t ieFields[0]))) {
\t\tsme_err("Invalid ie_len %u", ie_len);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tbss_len = (uint16_t)(offsetof(struct bss_description,
\t\t\t   ieFields[0]) + ie_len);""",
            ),
            (
                """\tresult_info = &bss->Result;
\tresult_info->ssId.length = scan_entry->ssid.length;
\tqdf_mem_copy(result_info->ssId.ssId,
\t\tscan_entry->ssid.ssid,
\t\tresult_info->ssId.length);""",
                """\tresult_info = &bss->Result;
\tresult_info->ssId.length =
\t\tQDF_MIN(scan_entry->ssid.length,
\t\t\t(uint8_t)sizeof(result_info->ssId.ssId));
\tqdf_mem_copy(result_info->ssId.ssId,
\t\tscan_entry->ssid.ssid,
\t\tresult_info->ssId.length);""",
            ),
            (
                """\tfilter->num_of_ssid = 1;
\tfilter->ssid_list[0].length = profile->SSID.length;
\tqdf_mem_copy(filter->ssid_list[0].ssid, profile->SSID.ssId,
\t\t     profile->SSID.length);""",
                """\tfilter->num_of_ssid = 1;
\tfilter->ssid_list[0].length =
\t\tQDF_MIN(profile->SSID.length,
\t\t\t(uint8_t)sizeof(filter->ssid_list[0].ssid));
\tqdf_mem_copy(filter->ssid_list[0].ssid, profile->SSID.ssId,
\t\t     filter->ssid_list[0].length);""",
            ),
            (
                """\tuint32_t len = sizeof(mac_ctx->roam.valid_ch_freq_list);""",
                """\tuint32_t len = QDF_ARRAY_SIZE(mac_ctx->roam.valid_ch_freq_list);""",
            ),
        ],
    )

    # 35. core/sme/src/csr/csr_util.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/csr/csr_util.c",
        "COS17_R7_W4_CSR_UTIL_FIX",
        "csr_util.c: fix local_ap_ie UAF, 11ac brace bug, countryCode init, session/NULL guards, return 0",
        [
            (
                """bool csr_is_conn_state_disconnected(struct mac_context *mac, uint32_t sessionId)
{
\treturn eCSR_ASSOC_STATE_TYPE_NOT_CONNECTED ==
\t       mac->roam.roamSession[sessionId].connectState;
}""",
                """bool csr_is_conn_state_disconnected(struct mac_context *mac, uint32_t sessionId)
{
\t/* COS17_R7_W4_CSR_UTIL_FIX */
\tif (!CSR_IS_SESSION_VALID(mac, sessionId))
\t\treturn true;

\treturn eCSR_ASSOC_STATE_TYPE_NOT_CONNECTED ==
\t       mac->roam.roamSession[sessionId].connectState;
}""",
            ),
            (
                """\t} else if (eCSR_DOT11_MODE_11ac & phyMode) {
\t\tif (IS_FEATURE_SUPPORTED_BY_FW(DOT11AC)) {
\t\t\tcfgDot11ModeToUse = eCSR_CFG_DOT11_MODE_11AC;
\t\t} else {
\t\t\t/* Default to 11N mode if user has configured 11ac mode
\t\t\t * and FW doesn't supports 11ac mode .
\t\t\t */
\t\t}\tcfgDot11ModeToUse = eCSR_CFG_DOT11_MODE_11N;
\t} else {""",
                """\t} else if (eCSR_DOT11_MODE_11ac & phyMode) {
\t\tif (IS_FEATURE_SUPPORTED_BY_FW(DOT11AC)) {
\t\t\tcfgDot11ModeToUse = eCSR_CFG_DOT11_MODE_11AC;
\t\t} else {
\t\t\t/* Default to 11N mode if user has configured 11ac mode
\t\t\t * and FW doesn't supports 11ac mode .
\t\t\t */
\t\t\tcfgDot11ModeToUse = eCSR_CFG_DOT11_MODE_11N;
\t\t}
\t} else {""",
            ),
            (
                """\tstruct wlan_crypto_pmksa pmksa, *pmksa_peer;
\tstruct csr_roam_session *session = &mac->roam.roamSession[sessionId];

\tif (!local_ap_ie &&
\t    (!QDF_IS_STATUS_SUCCESS(csr_get_parsed_bss_description_ies
\t     (mac, pSirBssDesc, &local_ap_ie))))
\t\treturn ie_len;

\t/* get AP RSN cap */
\tqdf_mem_copy(&rsn_cap, local_ap_ie->RSN.RSN_Cap, sizeof(rsn_cap));
\tif (!ap_ie && local_ap_ie)
\t\t/* locally allocated */
\t\tqdf_mem_free(local_ap_ie);

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(mac->psoc, sessionId,
\t\t\t\t\t\t    WLAN_LEGACY_SME_ID);
\tif (!vdev) {
\t\tsme_err("Invalid vdev");
\t\treturn ie_len;
\t}

\trsn_val = wlan_crypto_get_param(vdev, WLAN_CRYPTO_PARAM_RSN_CAP);
\tif (rsn_val < 0) {
\t\tsme_err("Invalid mgmt cipher");
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_LEGACY_SME_ID);
\t\treturn ie_len;
\t}""",
                """\tstruct wlan_crypto_pmksa pmksa, *pmksa_peer;
\tstruct csr_roam_session *session;

\tif (!CSR_IS_SESSION_VALID(mac, sessionId))
\t\treturn ie_len;
\tsession = &mac->roam.roamSession[sessionId];

\tif (!local_ap_ie &&
\t    (!QDF_IS_STATUS_SUCCESS(csr_get_parsed_bss_description_ies
\t     (mac, pSirBssDesc, &local_ap_ie))))
\t\treturn ie_len;

\t/* get AP RSN cap */
\tqdf_mem_copy(&rsn_cap, local_ap_ie->RSN.RSN_Cap, sizeof(rsn_cap));

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(mac->psoc, sessionId,
\t\t\t\t\t\t    WLAN_LEGACY_SME_ID);
\tif (!vdev) {
\t\tsme_err("Invalid vdev");
\t\tif (!ap_ie && local_ap_ie)
\t\t\tqdf_mem_free(local_ap_ie);
\t\treturn ie_len;
\t}

\trsn_val = wlan_crypto_get_param(vdev, WLAN_CRYPTO_PARAM_RSN_CAP);
\tif (rsn_val < 0) {
\t\tsme_err("Invalid mgmt cipher");
\t\tif (!ap_ie && local_ap_ie)
\t\t\tqdf_mem_free(local_ap_ie);
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_LEGACY_SME_ID);
\t\treturn ie_len;
\t}""",
            ),
            (
                """\torig_rsn_val = wlan_crypto_get_param(vdev, WLAN_CRYPTO_PARAM_ORIG_RSN_CAP);
\tif (orig_rsn_val < 0) {
\t\tsme_err("Invalid mgmt cipher");
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_LEGACY_SME_ID);
\t\treturn ie_len;
\t}""",
                """\torig_rsn_val = wlan_crypto_get_param(vdev, WLAN_CRYPTO_PARAM_ORIG_RSN_CAP);
\tif (orig_rsn_val < 0) {
\t\tsme_err("Invalid mgmt cipher");
\t\tif (!ap_ie && local_ap_ie)
\t\t\tqdf_mem_free(local_ap_ie);
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_LEGACY_SME_ID);
\t\treturn ie_len;
\t}""",
            ),
            (
                """\tcsr_update_key_mgmt_crypto_param(vdev, local_ap_ie->RSN);
\tcsr_update_ucast_cipher_crypto_param(vdev, local_ap_ie->RSN);

\tqdf_mem_zero(&pmksa, sizeof(pmksa));
\tif (pSirBssDesc->fils_info_element.is_cache_id_present) {
\t\tpmksa.ssid_len =
\t\t\tpProfile->SSIDs.SSIDList[0].SSID.length;
\t\tqdf_mem_copy(pmksa.ssid,
\t\t\t     pProfile->SSIDs.SSIDList[0].SSID.ssId,
\t\t\t     pProfile->SSIDs.SSIDList[0].SSID.length);
\t\tqdf_mem_copy(pmksa.cache_id,
\t\t\t     pSirBssDesc->fils_info_element.cache_id,
\t\t\t     CACHE_ID_LEN);
\t\tqdf_mem_copy(&pmksa.bssid,
\t\t\t     pSirBssDesc->bssId, QDF_MAC_ADDR_SIZE);
\t} else {""",
                """\tcsr_update_key_mgmt_crypto_param(vdev, local_ap_ie->RSN);
\tcsr_update_ucast_cipher_crypto_param(vdev, local_ap_ie->RSN);
\tif (!ap_ie && local_ap_ie)
\t\tqdf_mem_free(local_ap_ie);

\tqdf_mem_zero(&pmksa, sizeof(pmksa));
\tif (pSirBssDesc->fils_info_element.is_cache_id_present &&
\t    pProfile->SSIDs.numOfSSIDs && pProfile->SSIDs.SSIDList) {
\t\tpmksa.ssid_len =
\t\t\tQDF_MIN(pProfile->SSIDs.SSIDList[0].SSID.length,
\t\t\t\t(uint8_t)WLAN_SSID_MAX_LEN);
\t\tqdf_mem_copy(pmksa.ssid,
\t\t\t     pProfile->SSIDs.SSIDList[0].SSID.ssId,
\t\t\t     pmksa.ssid_len);
\t\tqdf_mem_copy(pmksa.cache_id,
\t\t\t     pSirBssDesc->fils_info_element.cache_id,
\t\t\t     CACHE_ID_LEN);
\t\tqdf_mem_copy(&pmksa.bssid,
\t\t\t     pSirBssDesc->bssId, QDF_MAC_ADDR_SIZE);
\t} else {""",
            ),
            (
                """void csr_free_roam_profile(struct mac_context *mac, uint32_t sessionId)
{
\tstruct csr_roam_session *pSession = &mac->roam.roamSession[sessionId];""",
                """void csr_free_roam_profile(struct mac_context *mac, uint32_t sessionId)
{
\tstruct csr_roam_session *pSession;

\tif (!CSR_IS_SESSION_VALID(mac, sessionId))
\t\treturn;
\tpSession = &mac->roam.roamSession[sessionId];""",
            ),
            (
                """void csr_free_connect_bss_desc(struct mac_context *mac, uint32_t sessionId)
{
\tstruct csr_roam_session *pSession = &mac->roam.roamSession[sessionId];""",
                """void csr_free_connect_bss_desc(struct mac_context *mac, uint32_t sessionId)
{
\tstruct csr_roam_session *pSession;

\tif (!CSR_IS_SESSION_VALID(mac, sessionId))
\t\treturn;
\tpSession = &mac->roam.roamSession[sessionId];""",
            ),
            (
                """\tuint8_t countryCode[CDS_COUNTRY_CODE_LEN + 1];""",
                """\tuint8_t countryCode[CDS_COUNTRY_CODE_LEN + 1] = {0};""",
            ),
            (
                """QDF_STATUS csr_get_modify_profile_fields(struct mac_context *mac,
\t\t\t\t\tuint32_t sessionId,
\t\t\t\t\t tCsrRoamModifyProfileFields *
\t\t\t\t\t pModifyProfileFields)
{
\tif (!pModifyProfileFields)
\t\treturn QDF_STATUS_E_FAILURE;""",
                """QDF_STATUS csr_get_modify_profile_fields(struct mac_context *mac,
\t\t\t\t\tuint32_t sessionId,
\t\t\t\t\t tCsrRoamModifyProfileFields *
\t\t\t\t\t pModifyProfileFields)
{
\tif (!pModifyProfileFields || !CSR_IS_SESSION_VALID(mac, sessionId))
\t\treturn QDF_STATUS_E_FAILURE;""",
            ),
            (
                """\tstruct csr_roam_session *pSession = CSR_GET_SESSION(mac, sessionId);

\tif (!pSession) {
\t\tsme_err("Session_id invalid %d", sessionId);
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """\tstruct csr_roam_session *pSession = CSR_GET_SESSION(mac, sessionId);

\tif (!pSession || !pModifyProfileFields) {
\t\tsme_err("Session_id invalid %d", sessionId);
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            (
                """\t/* Check for NULL pointer */
\tif (!pChannelList)
\t\treturn QDF_STATUS_E_NULL_VALUE;""",
                """\t/* Check for NULL pointer */
\tif (!pChannelList || numChannels < 0)
\t\treturn QDF_STATUS_E_NULL_VALUE;""",
            ),
            (
                """qdf_freq_t csr_mlme_get_concurrent_operation_freq(void)
{
\tstruct mac_context *mac_ctx = cds_get_context(QDF_MODULE_ID_SME);

\tif (!mac_ctx)
\t\treturn QDF_STATUS_E_FAILURE;""",
                """qdf_freq_t csr_mlme_get_concurrent_operation_freq(void)
{
\tstruct mac_context *mac_ctx = cds_get_context(QDF_MODULE_ID_SME);

\tif (!mac_ctx)
\t\treturn 0;""",
            ),
        ],
    )

    # 36. core/sme/src/qos/sme_qos.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/qos/sme_qos.c",
        "COS17_R7_W4_SME_QOS_FIX",
        "sme_qos.c: fix tclasInfo copy size and validate session_id/sessionInfo/bss_desc",
        [
            (
                """\tqdf_mem_copy(msg->aggrInfo.aggrAddTsInfo[ac_id].tclasInfo,
\t\t     session->ac_info[ac_id].addTsRsp[ts_id].rsp.tclasInfo,
\t\t     SIR_MAC_TCLASIE_MAXNUM);""",
                """\t/* COS17_R7_W4_SME_QOS_FIX */
\tqdf_mem_copy(msg->aggrInfo.aggrAddTsInfo[ac_id].tclasInfo,
\t\t     session->ac_info[ac_id].addTsRsp[ts_id].rsp.tclasInfo,
\t\t     sizeof(msg->aggrInfo.aggrAddTsInfo[ac_id].tclasInfo));""",
            ),
            (
                """\tsession = &sme_qos_cb.sessionInfo[session_id];

\taggr_req = qdf_mem_malloc(sizeof(tSirAggrQosReq));""",
                """\tif (session_id >= WLAN_MAX_VDEVS || !sme_qos_cb.sessionInfo)
\t\treturn QDF_STATUS_E_INVAL;

\tsession = &sme_qos_cb.sessionInfo[session_id];
\tif (!session->assocInfo.bss_desc)
\t\treturn QDF_STATUS_E_INVAL;

\taggr_req = qdf_mem_malloc(sizeof(tSirAggrQosReq));""",
            ),
            (
                """\tqos_session = &sme_qos_cb.sessionInfo[vdev_id];
\tif (!qos_session) {
\t\tsme_debug("qos_session is NULL");
\t\treturn;
\t}""",
                """\tif (vdev_id >= WLAN_MAX_VDEVS || !sme_qos_cb.sessionInfo) {
\t\tsme_debug("qos_session is NULL or invalid vdev_id %u", vdev_id);
\t\treturn;
\t}
\tqos_session = &sme_qos_cb.sessionInfo[vdev_id];""",
            ),
        ],
    )

    # 37. core/sme/src/common/sme_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/common/sme_api.c",
        "COS17_R7_W4_SME_API_FIX",
        "sme_api.c: fix PLM byte lengths/OOB, mgmt_tx bounds/leak, EDCA lock leak, PMK clamps, session/NULL checks",
        [
            (
                """\tif (!body->enable)
\t\tgoto send_plm_start;
\t/* validating channel numbers */
\tfor (count = 0; count < body->plm_num_ch; count++) {""",
                """\t/* COS17_R7_W4_SME_API_FIX */
\tif (!body->enable)
\t\tgoto send_plm_start;
\tif (body->plm_num_ch > CFG_VALID_CHANNEL_LIST_LEN) {
\t\tsme_err("Invalid plm_num_ch %u", body->plm_num_ch);
\t\tsme_release_global_lock(&mac->sme);
\t\tqdf_mem_free(body);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\t/* validating channel numbers */
\tfor (count = 0; count < body->plm_num_ch; count++) {""",
            ),
            (
                """\t/* Copying back the valid channel list to plm struct */
\tqdf_mem_zero(body->plm_ch_freq_list, body->plm_num_ch);
\tif (valid_count)
\t\tqdf_mem_copy(body->plm_ch_freq_list, ch_freq_list, valid_count);""",
                """\t/* Copying back the valid channel list to plm struct */
\tqdf_mem_zero(body->plm_ch_freq_list, sizeof(body->plm_ch_freq_list));
\tif (valid_count)
\t\tqdf_mem_copy(body->plm_ch_freq_list, ch_freq_list,
\t\t\t     valid_count * sizeof(ch_freq_list[0]));""",
            ),
            (
                """\tsme_debug("prepares auth frame");

\tmsg_len = sizeof(*msg) + len;
\tmsg = qdf_mem_malloc(msg_len);
\tif (!msg) {
\t\tstatus = QDF_STATUS_E_NOMEM;
\t} else {
\t\tmsg->type = eWNI_SME_SEND_MGMT_FRAME_TX;
\t\tmsg->msg_len = msg_len;
\t\tmsg->vdev_id = vdev_id;
\t\tmsg->data = (uint8_t *)msg + sizeof(*msg);
\t\tqdf_mem_copy(msg->data, buf, len);

\t\tsch_msg.type = eWNI_SME_SEND_MGMT_FRAME_TX;
\t\tsch_msg.bodyptr = msg;
\t\tstatus = scheduler_post_message(QDF_MODULE_ID_SME,
\t\t\t\t\t\tQDF_MODULE_ID_PE,
\t\t\t\t\t\tQDF_MODULE_ID_PE, &sch_msg);
\t}""",
                """\tsme_debug("prepares auth frame");

\tif ((!buf && len) || len > (0xFFFFU - sizeof(*msg))) {
\t\tsme_err("Invalid mgmt tx buf or len %u", len);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tmsg_len = sizeof(*msg) + len;
\tmsg = qdf_mem_malloc(msg_len);
\tif (!msg) {
\t\tstatus = QDF_STATUS_E_NOMEM;
\t} else {
\t\tmsg->type = eWNI_SME_SEND_MGMT_FRAME_TX;
\t\tmsg->msg_len = msg_len;
\t\tmsg->vdev_id = vdev_id;
\t\tmsg->data = (uint8_t *)msg + sizeof(*msg);
\t\tif (len)
\t\t\tqdf_mem_copy(msg->data, buf, len);

\t\tsch_msg.type = eWNI_SME_SEND_MGMT_FRAME_TX;
\t\tsch_msg.bodyptr = msg;
\t\tstatus = scheduler_post_message(QDF_MODULE_ID_SME,
\t\t\t\t\t\tQDF_MODULE_ID_PE,
\t\t\t\t\t\tQDF_MODULE_ID_PE, &sch_msg);
\t\tif (QDF_IS_STATUS_ERROR(status))
\t\t\tqdf_mem_free(msg);
\t}""",
            ),
            (
                """uint32_t sme_get_current_roam_state(mac_handle_t mac_handle, uint8_t sessionId)
{
\tstruct mac_context *mac = MAC_CONTEXT(mac_handle);

\treturn mac->roam.curState[sessionId];
}""",
                """uint32_t sme_get_current_roam_state(mac_handle_t mac_handle, uint8_t sessionId)
{
\tstruct mac_context *mac = MAC_CONTEXT(mac_handle);

\tif (sessionId >= WLAN_MAX_VDEVS) {
\t\tsme_err("Invalid sme session id: %d", sessionId);
\t\treturn 0;
\t}

\treturn mac->roam.curState[sessionId];
}""",
            ),
            (
                """uint32_t sme_get_current_roam_sub_state(mac_handle_t mac_handle,
\t\t\t\t\tuint8_t sessionId)
{
\tstruct mac_context *mac = MAC_CONTEXT(mac_handle);

\treturn mac->roam.curSubState[sessionId];
}""",
                """uint32_t sme_get_current_roam_sub_state(mac_handle_t mac_handle,
\t\t\t\t\tuint8_t sessionId)
{
\tstruct mac_context *mac = MAC_CONTEXT(mac_handle);

\tif (sessionId >= WLAN_MAX_VDEVS) {
\t\tsme_err("Invalid sme session id: %d", sessionId);
\t\treturn 0;
\t}

\treturn mac->roam.curSubState[sessionId];
}""",
            ),
            (
                """\tstatus = sme_acquire_global_lock(&mac_ctx->sme);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn QDF_STATUS_E_AGAIN;

\tmsg = qdf_mem_malloc(sizeof(*msg));
\tif (!msg)
\t\treturn QDF_STATUS_E_NOMEM;""",
                """\tif (!mac_ctx || !txq_edca_params)
\t\treturn QDF_STATUS_E_INVAL;

\tstatus = sme_acquire_global_lock(&mac_ctx->sme);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn QDF_STATUS_E_AGAIN;

\tmsg = qdf_mem_malloc(sizeof(*msg));
\tif (!msg) {
\t\tsme_release_global_lock(&mac_ctx->sme);
\t\treturn QDF_STATUS_E_NOMEM;
\t}""",
            ),
            (
                """\tstruct wlan_objmgr_vdev *vdev;
\ttPmkidCacheInfo pmk_to_del;""",
                """\tstruct wlan_objmgr_vdev *vdev;
\ttPmkidCacheInfo pmk_to_del = {0};""",
            ),
            (
                """\tqdf_mem_copy(&pmk_to_del.pmk, pmksa->pmk, pmksa->pmk_len);
\tpmk_to_del.pmk_len = pmksa->pmk_len;""",
                """\tpmk_to_del.pmk_len = QDF_MIN(pmksa->pmk_len,
\t\t\t\t     (uint8_t)sizeof(pmk_to_del.pmk));
\tqdf_mem_copy(&pmk_to_del.pmk, pmksa->pmk, pmk_to_del.pmk_len);""",
            ),
            (
                """\t\tpmk_cache->ssid.length = pmk_cache_info->ssid_len;
\t\tqdf_mem_copy(pmk_cache->ssid.ssid,
\t\t\t     pmk_cache_info->ssid,
\t\t\t     pmk_cache->ssid.length);""",
                """\t\tpmk_cache->ssid.length =
\t\t\tQDF_MIN(pmk_cache_info->ssid_len,
\t\t\t\t(uint8_t)sizeof(pmk_cache->ssid.ssid));
\t\tqdf_mem_copy(pmk_cache->ssid.ssid,
\t\t\t     pmk_cache_info->ssid,
\t\t\t     pmk_cache->ssid.length);""",
            ),
            (
                """\tpmk_cache->pmk_len = pmk_cache_info->pmk_len;
\tqdf_mem_copy(pmk_cache->pmk, pmk_cache_info->pmk,
\t\t     pmk_cache->pmk_len);""",
                """\tpmk_cache->pmk_len =
\t\t(uint32_t)QDF_MIN((size_t)pmk_cache_info->pmk_len,
\t\t\t\t  sizeof(pmk_cache->pmk));
\tqdf_mem_copy(pmk_cache->pmk, pmk_cache_info->pmk,
\t\t     pmk_cache->pmk_len);""",
            ),
            (
                """\tuint8_t *beacon_ie;

\tif (!mac_handle) {
\t\tsme_err("mac_handle is not valid");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """\tuint8_t *beacon_ie;

\tif (!mac_handle || !ies || !ie_len) {
\t\tsme_err("mac_handle/ies/ie_len is not valid");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            (
                """\tlen = session->prev_assoc_ap_info.nBeaconLength;
\tif (!len) {""",
                """\tlen = session->prev_assoc_ap_info.nBeaconLength;
\tif (!len || !session->prev_assoc_ap_info.pbFrames) {""",
            ),
        ],
    )

    # 38. core/sme/src/csr/csr_api_roam.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/sme/src/csr/csr_api_roam.c",
        "COS17_R7_W4_CSR_API_ROAM_FIX",
        "csr_api_roam.c: fix 11d/MAC/PMK/assoc_IE/roam_sync sizes, OOM leaks, reassoc underflow, bool return",
        [
            (
                """\t\tqdf_mem_copy(mac->scan.base_channels.channel_freq_list,
\t\t\t     ps11dinfo->Channels.channel_freq_list,
\t\t\t     ps11dinfo->Channels.numChannels);""",
                """\t\t/* COS17_R7_W4_CSR_API_ROAM_FIX */
\t\tqdf_mem_copy(mac->scan.base_channels.channel_freq_list,
\t\t\t     ps11dinfo->Channels.channel_freq_list,
\t\t\t     ps11dinfo->Channels.numChannels *
\t\t\t     sizeof(mac->scan.base_channels.
\t\t\t\t    channel_freq_list[0]));""",
            ),
            (
                """\t\t\t(!qdf_mem_cmp(dup_cmd->u.roamCmd.peerMac,
\t\t\t\tcommand->u.roamCmd.peerMac,
\t\t\t\t\tsizeof(QDF_MAC_ADDR_SIZE))) &&""",
                """\t\t\t(!qdf_mem_cmp(dup_cmd->u.roamCmd.peerMac,
\t\t\t\tcommand->u.roamCmd.peerMac,
\t\t\t\t\tQDF_MAC_ADDR_SIZE)) &&""",
            ),
            (
                """\tpSession->pmk_len = pmksa->pmk_len;
\tqdf_mem_copy(pSession->psk_pmk, pmksa->pmk, pSession->pmk_len);""",
                """\tpSession->pmk_len = QDF_MIN((size_t)pmksa->pmk_len,
\t\t\t\t    sizeof(pSession->psk_pmk));
\tqdf_mem_copy(pSession->psk_pmk, pmksa->pmk, pSession->pmk_len);""",
            ),
            (
                """\tuint32_t curr_length = rso_mode_cfg->assoc_ie_length;

\tif ((SIR_MAC_MAX_ADD_IE_LENGTH - curr_length) < ie_len) {
\t\tsme_err("Appending IE id: %d failed", ie_id);
\t\treturn;
\t}""",
                """\tuint32_t curr_length = rso_mode_cfg->assoc_ie_length;

\tif (curr_length >= sizeof(rso_mode_cfg->assoc_ie) ||
\t    (sizeof(rso_mode_cfg->assoc_ie) - curr_length) <
\t    ((size_t)ie_len + 2)) {
\t\tsme_err("Appending IE id: %d failed", ie_id);
\t\treturn;
\t}""",
            ),
            (
                """\t/* Re-Assoc IE TLV parameters */
\trso_mode_cfg->assoc_ie_length = session->nAddIEAssocLength;
\tqdf_mem_copy(rso_mode_cfg->assoc_ie, session->pAddIEAssoc,
\t\t     rso_mode_cfg->assoc_ie_length);""",
                """\t/* Re-Assoc IE TLV parameters */
\tif (session->pAddIEAssoc && session->nAddIEAssocLength) {
\t\trso_mode_cfg->assoc_ie_length =
\t\t\t(uint32_t)QDF_MIN((size_t)session->nAddIEAssocLength,
\t\t\t\t\t  sizeof(rso_mode_cfg->assoc_ie));
\t\tqdf_mem_copy(rso_mode_cfg->assoc_ie, session->pAddIEAssoc,
\t\t\t     rso_mode_cfg->assoc_ie_length);
\t} else {
\t\trso_mode_cfg->assoc_ie_length = 0;
\t}""",
            ),
            (
                """\t\tif (j < sizeof(ch_cache_str))
\t\t\tj += snprintf(ch_cache_str + j,
\t\t\t\t      sizeof(ch_cache_str) - j, " %d",
\t\t\t\t      rso_chan_info->chan_freq_list[i]);""",
                """\t\tif (j < sizeof(ch_cache_str))
\t\t\tj += qdf_scnprintf(ch_cache_str + j,
\t\t\t\t\t   sizeof(ch_cache_str) - j, " %d",
\t\t\t\t\t   rso_chan_info->chan_freq_list[i]);""",
            ),
            (
                """\tif (!vdev) {
\t\tsme_err("vdev is NULL");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\twlan_mlme_get_sae_single_pmk_info(vdev, &single_pmk);

\tif (single_pmk.pmk_info.pmk_len && single_pmk.sae_single_pmk_ap &&
\t    mac_ctx->mlme_cfg->lfr.sae_single_pmk_feature_enabled) {

\t\trso_11i_info->pmk_len = single_pmk.pmk_info.pmk_len;""",
                """\tif (!vdev) {
\t\tsme_err("vdev is NULL");
\t\treturn false;
\t}

\twlan_mlme_get_sae_single_pmk_info(vdev, &single_pmk);

\tif (single_pmk.pmk_info.pmk_len && single_pmk.sae_single_pmk_ap &&
\t    mac_ctx->mlme_cfg->lfr.sae_single_pmk_feature_enabled) {

\t\trso_11i_info->pmk_len =
\t\t\t(uint32_t)QDF_MIN((size_t)single_pmk.pmk_info.pmk_len,
\t\t\t\t\t  sizeof(rso_11i_info->psk_pmk));""",
            ),
            (
                """\t\tpmkid_cache = qdf_mem_malloc(sizeof(*pmkid_cache));
\t\tif (!pmkid_cache) {
\t\t\tstatus = QDF_STATUS_E_NOMEM;
\t\t\tgoto end;
\t\t}""",
                """\t\tpmkid_cache = qdf_mem_malloc(sizeof(*pmkid_cache));
\t\tif (!pmkid_cache) {
\t\t\tqdf_mem_free(roam_info);
\t\t\tqdf_mem_free(ies_local);
\t\t\tstatus = QDF_STATUS_E_NOMEM;
\t\t\tgoto end;
\t\t}""",
            ),
            (
                """\t\t\tif (roam_synch_data->pmk_len) {
\t\t\t\tpmksa = qdf_mem_malloc(sizeof(*pmksa));
\t\t\t\tif (!pmksa) {
\t\t\t\t\tqdf_mem_zero(pmkid_cache,
\t\t\t\t\t\t     sizeof(pmkid_cache));
\t\t\t\t\tqdf_mem_free(pmkid_cache);
\t\t\t\t\tstatus = QDF_STATUS_E_NOMEM;
\t\t\t\t\tgoto end;
\t\t\t\t}""",
                """\t\t\tif (roam_synch_data->pmk_len) {
\t\t\t\tpmksa = qdf_mem_malloc(sizeof(*pmksa));
\t\t\t\tif (!pmksa) {
\t\t\t\t\tqdf_mem_zero(pmkid_cache,
\t\t\t\t\t\t     sizeof(*pmkid_cache));
\t\t\t\t\tqdf_mem_free(pmkid_cache);
\t\t\t\t\tqdf_mem_free(roam_info);
\t\t\t\t\tqdf_mem_free(ies_local);
\t\t\t\t\tstatus = QDF_STATUS_E_NOMEM;
\t\t\t\t\tgoto end;
\t\t\t\t}""",
            ),
            (
                """\t\t\tif (!csr_is_auth_type11r(mac_ctx, akm_type,
\t\t\t\t\t\t mdie_present) &&
\t\t\t    roam_synch_data->pmk_len) {
\t\t\t\tpmksa = qdf_mem_malloc(sizeof(*pmksa));
\t\t\t\tif (!pmksa) {
\t\t\t\t\tqdf_mem_zero(pmkid_cache,
\t\t\t\t\t\t     sizeof(pmkid_cache));
\t\t\t\t\tqdf_mem_free(pmkid_cache);
\t\t\t\t\tstatus = QDF_STATUS_E_NOMEM;
\t\t\t\t\tgoto end;
\t\t\t\t}""",
                """\t\t\tif (!csr_is_auth_type11r(mac_ctx, akm_type,
\t\t\t\t\t\t mdie_present) &&
\t\t\t    roam_synch_data->pmk_len) {
\t\t\t\tpmksa = qdf_mem_malloc(sizeof(*pmksa));
\t\t\t\tif (!pmksa) {
\t\t\t\t\tqdf_mem_zero(pmkid_cache,
\t\t\t\t\t\t     sizeof(*pmkid_cache));
\t\t\t\t\tqdf_mem_free(pmkid_cache);
\t\t\t\t\tqdf_mem_free(roam_info);
\t\t\t\t\tqdf_mem_free(ies_local);
\t\t\t\t\tstatus = QDF_STATUS_E_NOMEM;
\t\t\t\t\tgoto end;
\t\t\t\t}""",
            ),
            (
                """\t\tqdf_mem_zero(pmkid_cache, sizeof(pmkid_cache));
\t\tqdf_mem_free(pmkid_cache);""",
                """\t\tqdf_mem_zero(pmkid_cache, sizeof(*pmkid_cache));
\t\tqdf_mem_free(pmkid_cache);""",
            ),
            (
                """\thdr = (struct wlan_frame_hdr *)((uint8_t *)roam_synch_data +
\t\t\t\t\troam_synch_data->reassoc_req_offset);
\tif (WLAN_FC0_GET_TYPE(hdr->i_fc[0]) == WLAN_FC0_TYPE_MGMT &&
\t    WLAN_FC0_GET_STYPE(hdr->i_fc[0]) == WLAN_FC0_STYPE_ASSOC_REQ) {
\t\tssid_offset = SIR_MAC_ASSOC_REQ_SSID_OFFSET;
\t} else {
\t\tssid_offset = SIR_MAC_REASSOC_REQ_SSID_OFFSET;
\t}

\troam_info->nBeaconLength = 0;
\troam_info->nAssocReqLength = 0;
\troam_info->nAssocRspLength = 0;
\tif (roam_synch_data->reassoc_req_length >
\t    (SIR_MAC_HDR_LEN_3A + ssid_offset)) {
\t\troam_info->nAssocReqLength =
\t\t\troam_synch_data->reassoc_req_length -
\t\t\tSIR_MAC_HDR_LEN_3A - ssid_offset;
\t} else {
\t\tsme_err("Invalid reassoc length:%d",
\t\t\troam_synch_data->reassoc_req_length);
\t}

\troam_info->nAssocRspLength = roam_synch_data->reassocRespLength -
\t\tSIR_MAC_HDR_LEN_3A;
\troam_info->pbFrames = qdf_mem_malloc(roam_info->nBeaconLength +
\t\troam_info->nAssocReqLength + roam_info->nAssocRspLength);
\tif (!roam_info->pbFrames) {
\t\tif (roam_info)
\t\t\tqdf_mem_free(roam_info);
\t\tqdf_mem_free(ies_local);
\t\tstatus = QDF_STATUS_E_NOMEM;
\t\tgoto end;
\t}
\tqdf_mem_copy(roam_info->pbFrames,
\t\t\t(uint8_t *)roam_synch_data +
\t\t\troam_synch_data->reassoc_req_offset +
\t\t\tSIR_MAC_HDR_LEN_3A + ssid_offset,
\t\t\troam_info->nAssocReqLength);

\tqdf_mem_copy(roam_info->pbFrames + roam_info->nAssocReqLength,
\t\t\t(uint8_t *)roam_synch_data +
\t\t\troam_synch_data->reassocRespOffset +
\t\t\tSIR_MAC_HDR_LEN_3A,
\t\t\troam_info->nAssocRspLength);""",
                """\tssid_offset = SIR_MAC_REASSOC_REQ_SSID_OFFSET;
\tif (roam_synch_data->reassoc_req_length >= sizeof(*hdr)) {
\t\thdr = (struct wlan_frame_hdr *)((uint8_t *)roam_synch_data +
\t\t\t\t\t\troam_synch_data->reassoc_req_offset);
\t\tif (WLAN_FC0_GET_TYPE(hdr->i_fc[0]) == WLAN_FC0_TYPE_MGMT &&
\t\t    WLAN_FC0_GET_STYPE(hdr->i_fc[0]) == WLAN_FC0_STYPE_ASSOC_REQ)
\t\t\tssid_offset = SIR_MAC_ASSOC_REQ_SSID_OFFSET;
\t}

\troam_info->nBeaconLength = 0;
\troam_info->nAssocReqLength = 0;
\troam_info->nAssocRspLength = 0;
\tif (roam_synch_data->reassoc_req_length >
\t    (SIR_MAC_HDR_LEN_3A + ssid_offset)) {
\t\troam_info->nAssocReqLength =
\t\t\troam_synch_data->reassoc_req_length -
\t\t\tSIR_MAC_HDR_LEN_3A - ssid_offset;
\t} else {
\t\tsme_err("Invalid reassoc length:%d",
\t\t\troam_synch_data->reassoc_req_length);
\t}

\tif (roam_synch_data->reassocRespLength > SIR_MAC_HDR_LEN_3A) {
\t\troam_info->nAssocRspLength =
\t\t\troam_synch_data->reassocRespLength -
\t\t\tSIR_MAC_HDR_LEN_3A;
\t} else {
\t\tsme_err("Invalid reassoc rsp length:%d",
\t\t\troam_synch_data->reassocRespLength);
\t}
\troam_info->pbFrames = qdf_mem_malloc(roam_info->nBeaconLength +
\t\troam_info->nAssocReqLength + roam_info->nAssocRspLength);
\tif (!roam_info->pbFrames) {
\t\tif (roam_info)
\t\t\tqdf_mem_free(roam_info);
\t\tqdf_mem_free(ies_local);
\t\tstatus = QDF_STATUS_E_NOMEM;
\t\tgoto end;
\t}
\tif (roam_info->nAssocReqLength)
\t\tqdf_mem_copy(roam_info->pbFrames,
\t\t\t\t(uint8_t *)roam_synch_data +
\t\t\t\troam_synch_data->reassoc_req_offset +
\t\t\t\tSIR_MAC_HDR_LEN_3A + ssid_offset,
\t\t\t\troam_info->nAssocReqLength);

\tif (roam_info->nAssocRspLength)
\t\tqdf_mem_copy(roam_info->pbFrames + roam_info->nAssocReqLength,
\t\t\t\t(uint8_t *)roam_synch_data +
\t\t\t\troam_synch_data->reassocRespOffset +
\t\t\t\tSIR_MAC_HDR_LEN_3A,
\t\t\t\troam_info->nAssocRspLength);""",
            ),
        ],
    )
