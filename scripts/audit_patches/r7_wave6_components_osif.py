"""Round 7 Wave 6 deep semantic audit fixes — qcacld-3.0 components/ & os_if/ (40 files fixed)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 7 Wave 6 fixes across qcacld-3.0 components/ and os_if/."""

    # 1. components/action_oui/core/src/wlan_action_oui_main.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/action_oui/core/src/wlan_action_oui_main.c",
        "COS17_R7_W6_ACTION_OUI_MAIN_FIX",
        "wlan_action_oui_main.c: free oui_priv in allocation rollback",
        [
            (
                """\t\tqdf_list_destroy(&oui_priv->extension_list);
\t\tqdf_mutex_destroy(&oui_priv->extension_lock);
\t\tpsoc_priv->oui_priv[j] = NULL;""",
                """\t\t/* COS17_R7_W6_ACTION_OUI_MAIN_FIX */
\t\tqdf_list_destroy(&oui_priv->extension_list);
\t\tqdf_mutex_destroy(&oui_priv->extension_lock);
\t\tqdf_mem_free(oui_priv);
\t\tpsoc_priv->oui_priv[j] = NULL;""",
            ),
        ],
    )

    # 2. components/action_oui/core/src/wlan_action_oui_parse.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/action_oui/core/src/wlan_action_oui_parse.c",
        "COS17_R7_W6_ACTION_OUI_PARSE_FIX",
        "wlan_action_oui_parse.c: fix vendor OUI data OOB, NULL mac_addr, and NSS shift UB",
        [
            (
                """\tdata = &oui_ptr[2 + extension->oui_length];
\tfor (i = 0, j = 0;
\t     (i < data_len && j < extension->data_mask_length);
\t     i++) {""",
                """\t/* COS17_R7_W6_ACTION_OUI_PARSE_FIX */
\tdata = &oui_ptr[2 + extension->oui_length];
\tfor (i = 0, j = 0;
\t     (i < extension->data_length && j < extension->data_mask_length);
\t     i++) {""",
            ),
            (
                """\tuint8_t mac_mask = 0x80;
\tuint8_t *mac_addr = attr->mac_addr;

\tfor (i = 0; i < QDF_MAC_ADDR_SIZE; i++) {""",
                """\tuint8_t mac_mask = 0x80;
\tuint8_t *mac_addr = attr->mac_addr;

\tif (!mac_addr)
\t\treturn false;

\tfor (i = 0; i < QDF_MAC_ADDR_SIZE; i++) {""",
            ),
            (
                """\tif (extension->info_mask & ACTION_OUI_INFO_AP_CAPABILITY_NSS) {
\t\tnss_mask = 1 << (attr->nss - 1);""",
                """\tif (extension->info_mask & ACTION_OUI_INFO_AP_CAPABILITY_NSS) {
\t\tif (!attr->nss || attr->nss > 8)
\t\t\treturn false;
\t\tnss_mask = 1 << (attr->nss - 1);""",
            ),
        ],
    )

    # 3. components/action_oui/dispatcher/src/wlan_action_oui_ucfg_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/action_oui/dispatcher/src/wlan_action_oui_ucfg_api.c",
        "COS17_R7_W6_ACTION_OUI_UCFG_FIX",
        "wlan_action_oui_ucfg_api.c: check NULL in_str before qdf_str_len",
        [
            (
                """\tpsoc_priv = action_oui_psoc_get_priv(psoc);
\tif (!psoc_priv) {
\t\taction_oui_err("psoc priv is NULL");
\t\tgoto exit;
\t}

\tlen = qdf_str_len(in_str);""",
                """\t/* COS17_R7_W6_ACTION_OUI_UCFG_FIX */
\tif (!in_str) {
\t\taction_oui_err("in_str is NULL");
\t\tgoto exit;
\t}

\tpsoc_priv = action_oui_psoc_get_priv(psoc);
\tif (!psoc_priv) {
\t\taction_oui_err("psoc priv is NULL");
\t\tgoto exit;
\t}

\tlen = qdf_str_len(in_str);""",
            ),
        ],
    )

    # 4. components/cp_stats/dispatcher/src/wlan_cp_stats_mc_tgt_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/cp_stats/dispatcher/src/wlan_cp_stats_mc_tgt_api.c",
        "COS17_R7_W6_CP_STATS_MC_TGT_FIX",
        "wlan_cp_stats_mc_tgt_api.c: fix peer_rssi TOCTOU OOB, NULL derefs, uint8_t loop wrap, and tx_ops NULL check",
        [
            (
                """static void peer_rssi_iterator(struct wlan_objmgr_pdev *pdev,
\t\t\t       void *peer, void *arg)
{
\tstruct stats_event *ev;
\tstruct peer_mc_cp_stats *peer_mc_stats;
\tstruct peer_cp_stats *peer_cp_stats_priv;
\tstruct peer_extd_stats *peer_extd_mc_stats;

\tif (WLAN_PEER_SELF == wlan_peer_get_peer_type(peer)) {
\t\tcp_stats_debug("ignore self peer: "QDF_MAC_ADDR_FMT,
\t\t\t       QDF_MAC_ADDR_REF(wlan_peer_get_macaddr(peer)));
\t\treturn;
\t}

\tpeer_cp_stats_priv = wlan_cp_stats_get_peer_stats_obj(peer);
\tif (!peer_cp_stats_priv) {
\t\tcp_stats_err("peer cp stats object is null");
\t\treturn;
\t}

\twlan_cp_stats_peer_obj_lock(peer_cp_stats_priv);
\tpeer_mc_stats = peer_cp_stats_priv->peer_stats;
\tev = arg;
\tev->peer_stats[ev->num_peer_stats] = *peer_mc_stats;
\tev->num_peer_stats++;

\tpeer_extd_mc_stats = peer_mc_stats->extd_stats;
\tev->peer_extended_stats[ev->num_peer_extd_stats] = *peer_extd_mc_stats;
\tev->num_peer_extd_stats++;
\twlan_cp_stats_peer_obj_unlock(peer_cp_stats_priv);
}

static void
tgt_mc_cp_stats_prepare_raw_peer_rssi(struct wlan_objmgr_psoc *psoc,
\t\t\t\t      struct request_info *last_req)
{
\tuint8_t *mac_addr;
\tuint16_t peer_count;
\tstruct stats_event ev = {0};
\tstruct wlan_objmgr_pdev *pdev;
\tstruct wlan_objmgr_vdev *vdev;
\tstruct wlan_objmgr_peer *peer = NULL;
\tstruct peer_mc_cp_stats *peer_mc_stats;
\tstruct peer_extd_stats *peer_mc_extd_stats;
\tstruct peer_cp_stats *peer_cp_stats_priv;
\tvoid (*get_peer_rssi_cb)(struct stats_event *ev, void *cookie);

\tget_peer_rssi_cb = last_req->u.get_peer_rssi_cb;
\tif (!get_peer_rssi_cb) {
\t\tcp_stats_debug("get_peer_rssi_cb is null");
\t\treturn;
\t}

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, last_req->vdev_id,
\t\t\t\t\t\t    WLAN_CP_STATS_ID);
\tif (!vdev) {
\t\tcp_stats_err("vdev is null");
\t\tgoto end;
\t}

\tmac_addr = last_req->peer_mac_addr;
\tif (QDF_IS_ADDR_BROADCAST(mac_addr)) {
\t\tpdev = wlan_vdev_get_pdev(vdev);
\t\tpeer_count = wlan_pdev_get_peer_count(pdev);
\t\tev.peer_stats = qdf_mem_malloc(sizeof(*ev.peer_stats) *
\t\t\t\t\t\t\t\tpeer_count);
\t\tif (!ev.peer_stats)
\t\t\tgoto end;

\t\tev.peer_extended_stats =
\t\t\tqdf_mem_malloc(sizeof(*ev.peer_extended_stats) *
\t\t\t\t       peer_count);
\t\tif (!ev.peer_extended_stats)
\t\t\tgoto end;

\t\twlan_objmgr_pdev_iterate_obj_list(pdev, WLAN_PEER_OP,
\t\t\t\t\t\t  peer_rssi_iterator, &ev,
\t\t\t\t\t\t  true, WLAN_CP_STATS_ID);
\t} else {
\t\tpeer = wlan_objmgr_get_peer(psoc, last_req->pdev_id,
\t\t\t\t\t    mac_addr, WLAN_CP_STATS_ID);
\t\tif (!peer) {
\t\t\tcp_stats_debug("peer[" QDF_MAC_ADDR_FMT "] is null",
\t\t\t\t       QDF_MAC_ADDR_REF(mac_addr));
\t\t\tgoto end;
\t\t}

\t\tpeer_cp_stats_priv = wlan_cp_stats_get_peer_stats_obj(peer);
\t\tif (!peer_cp_stats_priv) {
\t\t\tcp_stats_err("peer cp stats object is null");
\t\t\tgoto end;
\t\t}

\t\tev.peer_stats = qdf_mem_malloc(sizeof(*ev.peer_stats));
\t\tif (!ev.peer_stats)
\t\t\tgoto end;

\t\tev.num_peer_stats = 1;

\t\tev.peer_extended_stats =
\t\t\tqdf_mem_malloc(sizeof(*ev.peer_extended_stats));
\t\tif (!ev.peer_extended_stats)
\t\t\tgoto end;

\t\tev.num_peer_extd_stats = 1;

\t\twlan_cp_stats_peer_obj_lock(peer_cp_stats_priv);
\t\tpeer_mc_stats = peer_cp_stats_priv->peer_stats;
\t\t*ev.peer_stats = *peer_mc_stats;

\t\tpeer_mc_extd_stats = peer_mc_stats->extd_stats;
\t\t*ev.peer_extended_stats = *peer_mc_extd_stats;
\t\twlan_cp_stats_peer_obj_unlock(peer_cp_stats_priv);
\t}""",
                """/* COS17_R7_W6_CP_STATS_MC_TGT_FIX */
struct peer_rssi_iter_ctx {
\tstruct stats_event *ev;
\tuint16_t max_peers;
};

static void peer_rssi_iterator(struct wlan_objmgr_pdev *pdev,
\t\t\t       void *peer, void *arg)
{
\tstruct peer_rssi_iter_ctx *ctx = arg;
\tstruct stats_event *ev;
\tstruct peer_mc_cp_stats *peer_mc_stats;
\tstruct peer_cp_stats *peer_cp_stats_priv;
\tstruct peer_extd_stats *peer_extd_mc_stats;

\tif (!ctx || !ctx->ev)
\t\treturn;

\tif (WLAN_PEER_SELF == wlan_peer_get_peer_type(peer)) {
\t\tcp_stats_debug("ignore self peer: "QDF_MAC_ADDR_FMT,
\t\t\t       QDF_MAC_ADDR_REF(wlan_peer_get_macaddr(peer)));
\t\treturn;
\t}

\tpeer_cp_stats_priv = wlan_cp_stats_get_peer_stats_obj(peer);
\tif (!peer_cp_stats_priv) {
\t\tcp_stats_err("peer cp stats object is null");
\t\treturn;
\t}

\twlan_cp_stats_peer_obj_lock(peer_cp_stats_priv);
\tpeer_mc_stats = peer_cp_stats_priv->peer_stats;
\tev = ctx->ev;
\tif (!peer_mc_stats || !peer_mc_stats->extd_stats ||
\t    ev->num_peer_stats >= ctx->max_peers ||
\t    ev->num_peer_extd_stats >= ctx->max_peers) {
\t\twlan_cp_stats_peer_obj_unlock(peer_cp_stats_priv);
\t\treturn;
\t}
\tev->peer_stats[ev->num_peer_stats] = *peer_mc_stats;
\tev->num_peer_stats++;

\tpeer_extd_mc_stats = peer_mc_stats->extd_stats;
\tev->peer_extended_stats[ev->num_peer_extd_stats] = *peer_extd_mc_stats;
\tev->num_peer_extd_stats++;
\twlan_cp_stats_peer_obj_unlock(peer_cp_stats_priv);
}

static void
tgt_mc_cp_stats_prepare_raw_peer_rssi(struct wlan_objmgr_psoc *psoc,
\t\t\t\t      struct request_info *last_req)
{
\tuint8_t *mac_addr;
\tuint16_t peer_count;
\tstruct stats_event ev = {0};
\tstruct wlan_objmgr_pdev *pdev;
\tstruct wlan_objmgr_vdev *vdev;
\tstruct wlan_objmgr_peer *peer = NULL;
\tstruct peer_mc_cp_stats *peer_mc_stats;
\tstruct peer_extd_stats *peer_mc_extd_stats;
\tstruct peer_cp_stats *peer_cp_stats_priv;
\tvoid (*get_peer_rssi_cb)(struct stats_event *ev, void *cookie);

\tget_peer_rssi_cb = last_req->u.get_peer_rssi_cb;
\tif (!get_peer_rssi_cb) {
\t\tcp_stats_debug("get_peer_rssi_cb is null");
\t\treturn;
\t}

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, last_req->vdev_id,
\t\t\t\t\t\t    WLAN_CP_STATS_ID);
\tif (!vdev) {
\t\tcp_stats_err("vdev is null");
\t\tgoto end;
\t}

\tmac_addr = last_req->peer_mac_addr;
\tif (QDF_IS_ADDR_BROADCAST(mac_addr)) {
\t\tstruct peer_rssi_iter_ctx iter_ctx;

\t\tpdev = wlan_vdev_get_pdev(vdev);
\t\tif (!pdev)
\t\t\tgoto end;
\t\tpeer_count = wlan_pdev_get_peer_count(pdev);
\t\tif (!peer_count)
\t\t\tgoto end;
\t\tev.peer_stats = qdf_mem_malloc(sizeof(*ev.peer_stats) *
\t\t\t\t\t\t\t\tpeer_count);
\t\tif (!ev.peer_stats)
\t\t\tgoto end;

\t\tev.peer_extended_stats =
\t\t\tqdf_mem_malloc(sizeof(*ev.peer_extended_stats) *
\t\t\t\t       peer_count);
\t\tif (!ev.peer_extended_stats)
\t\t\tgoto end;

\t\titer_ctx.ev = &ev;
\t\titer_ctx.max_peers = peer_count;
\t\twlan_objmgr_pdev_iterate_obj_list(pdev, WLAN_PEER_OP,
\t\t\t\t\t\t  peer_rssi_iterator, &iter_ctx,
\t\t\t\t\t\t  true, WLAN_CP_STATS_ID);
\t} else {
\t\tpeer = wlan_objmgr_get_peer(psoc, last_req->pdev_id,
\t\t\t\t\t    mac_addr, WLAN_CP_STATS_ID);
\t\tif (!peer) {
\t\t\tcp_stats_debug("peer[" QDF_MAC_ADDR_FMT "] is null",
\t\t\t\t       QDF_MAC_ADDR_REF(mac_addr));
\t\t\tgoto end;
\t\t}

\t\tpeer_cp_stats_priv = wlan_cp_stats_get_peer_stats_obj(peer);
\t\tif (!peer_cp_stats_priv) {
\t\t\tcp_stats_err("peer cp stats object is null");
\t\t\tgoto end;
\t\t}

\t\tev.peer_stats = qdf_mem_malloc(sizeof(*ev.peer_stats));
\t\tif (!ev.peer_stats)
\t\t\tgoto end;

\t\tev.peer_extended_stats =
\t\t\tqdf_mem_malloc(sizeof(*ev.peer_extended_stats));
\t\tif (!ev.peer_extended_stats)
\t\t\tgoto end;

\t\twlan_cp_stats_peer_obj_lock(peer_cp_stats_priv);
\t\tpeer_mc_stats = peer_cp_stats_priv->peer_stats;
\t\tif (!peer_mc_stats || !peer_mc_stats->extd_stats) {
\t\t\twlan_cp_stats_peer_obj_unlock(peer_cp_stats_priv);
\t\t\tgoto end;
\t\t}
\t\t*ev.peer_stats = *peer_mc_stats;
\t\tev.num_peer_stats = 1;

\t\tpeer_mc_extd_stats = peer_mc_stats->extd_stats;
\t\t*ev.peer_extended_stats = *peer_mc_extd_stats;
\t\tev.num_peer_extd_stats = 1;
\t\twlan_cp_stats_peer_obj_unlock(peer_cp_stats_priv);
\t}""",
            ),
            (
                """\twlan_cp_stats_peer_obj_lock(peer_cp_stats_priv);
\tpeer_mc_stats = peer_cp_stats_priv->peer_stats;
\tpeer_adv_mc_stats = peer_mc_stats->adv_stats;""",
                """\twlan_cp_stats_peer_obj_lock(peer_cp_stats_priv);
\tpeer_mc_stats = peer_cp_stats_priv->peer_stats;
\tif (!peer_mc_stats || !peer_mc_stats->adv_stats) {
\t\twlan_cp_stats_peer_obj_unlock(peer_cp_stats_priv);
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto end;
\t}
\tpeer_adv_mc_stats = peer_mc_stats->adv_stats;""",
            ),
            (
                """\twlan_cp_stats_peer_obj_lock(peer_cp_stats_priv);
\tpeer_mc_stats = peer_cp_stats_priv->peer_stats;
\tpeer_extd_mc_stats = peer_mc_stats->extd_stats;
\tif (!peer_extd_mc_stats) {
\t\twlan_cp_stats_peer_obj_unlock(peer_cp_stats_priv);
\t\tcp_stats_err("No peer_extd_mc_stats");
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto end;
\t}""",
                """\twlan_cp_stats_peer_obj_lock(peer_cp_stats_priv);
\tpeer_mc_stats = peer_cp_stats_priv->peer_stats;
\tif (!peer_mc_stats || !peer_mc_stats->extd_stats) {
\t\twlan_cp_stats_peer_obj_unlock(peer_cp_stats_priv);
\t\tcp_stats_err("No peer_extd_mc_stats");
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto end;
\t}
\tpeer_extd_mc_stats = peer_mc_stats->extd_stats;""",
            ),
            (
                """\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tcp_stats_err("ucfg_mc_cp_stats_get_pending_req failed");
\t\treturn;
\t}

\tselected = ev->num_peer_extd_stats;""",
                """\tif (!ev->peer_extended_stats || !ev->num_peer_extd_stats)
\t\treturn;

\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tcp_stats_err("ucfg_mc_cp_stats_get_pending_req failed");
\t\treturn;
\t}

\tselected = ev->num_peer_extd_stats;""",
            ),
            (
                """static void tgt_mc_cp_stats_extract_vdev_summary_stats(
\t\t\t\t\tstruct wlan_objmgr_psoc *psoc,
\t\t\t\t\tstruct stats_event *ev)
{
\tuint8_t i;""",
                """static void tgt_mc_cp_stats_extract_vdev_summary_stats(
\t\t\t\t\tstruct wlan_objmgr_psoc *psoc,
\t\t\t\t\tstruct stats_event *ev)
{
\tuint32_t i;""",
            ),
            (
                """static void tgt_mc_cp_stats_extract_vdev_chain_rssi_stats(
\t\t\t\t\tstruct wlan_objmgr_psoc *psoc,
\t\t\t\t\tstruct stats_event *ev)
{
\tuint8_t i, j;""",
                """static void tgt_mc_cp_stats_extract_vdev_chain_rssi_stats(
\t\t\t\t\tstruct wlan_objmgr_psoc *psoc,
\t\t\t\t\tstruct stats_event *ev)
{
\tuint32_t i;
\tuint8_t j;""",
            ),
            (
                """\ttx_ops = target_if_cp_stats_get_tx_ops(psoc);
\tif (!tx_ops)
\t\treturn QDF_STATUS_E_NULL_VALUE;

\ttx_ops->inc_wake_lock_stats(reason, stats, unspecified_wake_count);""",
                """\ttx_ops = target_if_cp_stats_get_tx_ops(psoc);
\tif (!tx_ops || !tx_ops->inc_wake_lock_stats)
\t\treturn QDF_STATUS_E_NULL_VALUE;

\ttx_ops->inc_wake_lock_stats(reason, stats, unspecified_wake_count);""",
            ),
        ],
    )

    # 5. components/cp_stats/dispatcher/src/wlan_cp_stats_mc_ucfg_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/cp_stats/dispatcher/src/wlan_cp_stats_mc_ucfg_api.c",
        "COS17_R7_W6_CP_STATS_MC_UCFG_FIX",
        "wlan_cp_stats_mc_ucfg_api.c: fix 3 lock deadlocks, TWT buffer bounds, sap_max_peer init, and NULL/bounds checks",
        [
            (
                """static QDF_STATUS
ucfg_twt_get_peer_session_param(struct peer_mc_cp_stats *mc_cp_stats,
\t\t\t\tstruct wmi_host_twt_session_stats_info *params,
\t\t\t\tint *num_twt_session)
{
\tstruct wmi_host_twt_session_stats_info *twt_params;
\tQDF_STATUS qdf_status = QDF_STATUS_E_INVAL;
\tuint32_t event_type;
\tint i;

\tif (!mc_cp_stats || !params)
\t\treturn qdf_status;

\tfor (i = 0; i < TWT_PEER_MAX_SESSIONS; i++) {
\t\ttwt_params = &mc_cp_stats->twt_param[i];
\t\tevent_type = mc_cp_stats->twt_param[i].event_type;

\t\t/* Check twt session is established */
\t\tif ((event_type == HOST_TWT_SESSION_SETUP) ||
\t\t    (event_type == HOST_TWT_SESSION_UPDATE)) {
\t\t\tqdf_mem_copy(&params[*num_twt_session], twt_params,
\t\t\t\t     sizeof(*twt_params));
\t\t\tqdf_status = QDF_STATUS_SUCCESS;
\t\t\t*num_twt_session += 1;
\t\t}
\t}
\treturn qdf_status;
}

/**
 * ucfg_twt_get_all_peer_session_params()- Retrieves twt session parameters
 * of all peers with valid twt session
 * @psoc_obj: psoc object
 * @vdvev_id: vdev_id
 * @params: array of pointer to store peer twt session parameters
 *
 * Return: total number of valid twt sessions
 */
static int
ucfg_twt_get_all_peer_session_params(struct wlan_objmgr_psoc *psoc_obj,
\t\t\t\t     uint8_t vdev_id,
\t\t\t\t     struct wmi_host_twt_session_stats_info
\t\t\t\t     *params)
{
\tqdf_list_t *peer_list;
\tstruct wlan_objmgr_peer *peer, *peer_next;
\tstruct wlan_objmgr_vdev *vdev;
\tstruct peer_cp_stats *cp_stats_peer_obj, *peer_cp_stat_prv;
\tstruct peer_mc_cp_stats *mc_cp_stats;
\tint num_twt_session = 0;
\tenum QDF_OPMODE opmode;
\tint sap_max_peer;

\tif (!psoc_obj) {
\t\tcp_stats_err("psoc is NULL");
\t\treturn num_twt_session;
\t}

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc_obj, vdev_id,
\t\t\t\t\t\t    WLAN_CP_STATS_ID);

\tif (!vdev) {
\t\tcp_stats_err("vdev is NULL, vdev_id: %d", vdev_id);
\t\treturn num_twt_session;
\t}

\twlan_mlme_get_sap_max_peers(psoc_obj, &sap_max_peer);
\topmode = wlan_vdev_mlme_get_opmode(vdev);

\tpeer_list = &vdev->vdev_objmgr.wlan_peer_list;
\tif (!peer_list) {
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_CP_STATS_ID);
\t\tcp_stats_err("Peer list for vdev obj is NULL");
\t\treturn num_twt_session;
\t}

\tpeer = wlan_vdev_peer_list_peek_active_head(vdev, peer_list,
\t\t\t\t\t\t    WLAN_CP_STATS_ID);

\twhile (peer) {
\t\tcp_stats_peer_obj = wlan_objmgr_peer_get_comp_private_obj(
\t\t\t\t\t\tpeer, WLAN_UMAC_COMP_CP_STATS);

\t\tmc_cp_stats = NULL;
\t\tif (cp_stats_peer_obj)
\t\t\tmc_cp_stats = cp_stats_peer_obj->peer_stats;

\t\tpeer_cp_stat_prv =
\t\t\twlan_cp_stats_get_peer_stats_obj(peer);

\t\tif (peer_cp_stat_prv && mc_cp_stats) {
\t\t\twlan_cp_stats_peer_obj_lock(peer_cp_stat_prv);
\t\t\tucfg_twt_get_peer_session_param(mc_cp_stats,
\t\t\t\t\t\t\tparams,
\t\t\t\t\t\t\t&num_twt_session);
\t\t\twlan_cp_stats_peer_obj_unlock(peer_cp_stat_prv);
\t\t}""",
                """/* COS17_R7_W6_CP_STATS_MC_UCFG_FIX */
static QDF_STATUS
ucfg_twt_get_peer_session_param(struct peer_mc_cp_stats *mc_cp_stats,
\t\t\t\tstruct wmi_host_twt_session_stats_info *params,
\t\t\t\tint *num_twt_session, int max_sessions)
{
\tstruct wmi_host_twt_session_stats_info *twt_params;
\tQDF_STATUS qdf_status = QDF_STATUS_E_INVAL;
\tuint32_t event_type;
\tint i;

\tif (!mc_cp_stats || !params)
\t\treturn qdf_status;

\tfor (i = 0; i < TWT_PEER_MAX_SESSIONS; i++) {
\t\tif (*num_twt_session >= max_sessions)
\t\t\tbreak;

\t\ttwt_params = &mc_cp_stats->twt_param[i];
\t\tevent_type = mc_cp_stats->twt_param[i].event_type;

\t\t/* Check twt session is established */
\t\tif ((event_type == HOST_TWT_SESSION_SETUP) ||
\t\t    (event_type == HOST_TWT_SESSION_UPDATE)) {
\t\t\tqdf_mem_copy(&params[*num_twt_session], twt_params,
\t\t\t\t     sizeof(*twt_params));
\t\t\tqdf_status = QDF_STATUS_SUCCESS;
\t\t\t*num_twt_session += 1;
\t\t}
\t}
\treturn qdf_status;
}

/**
 * ucfg_twt_get_all_peer_session_params()- Retrieves twt session parameters
 * of all peers with valid twt session
 * @psoc_obj: psoc object
 * @vdvev_id: vdev_id
 * @params: array of pointer to store peer twt session parameters
 *
 * Return: total number of valid twt sessions
 */
static int
ucfg_twt_get_all_peer_session_params(struct wlan_objmgr_psoc *psoc_obj,
\t\t\t\t     uint8_t vdev_id,
\t\t\t\t     struct wmi_host_twt_session_stats_info
\t\t\t\t     *params)
{
\tqdf_list_t *peer_list;
\tstruct wlan_objmgr_peer *peer, *peer_next;
\tstruct wlan_objmgr_vdev *vdev;
\tstruct peer_cp_stats *cp_stats_peer_obj, *peer_cp_stat_prv;
\tstruct peer_mc_cp_stats *mc_cp_stats;
\tint num_twt_session = 0;
\tenum QDF_OPMODE opmode;
\tint sap_max_peer = 0;
\tint max_sessions;

\tif (!psoc_obj) {
\t\tcp_stats_err("psoc is NULL");
\t\treturn num_twt_session;
\t}

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc_obj, vdev_id,
\t\t\t\t\t\t    WLAN_CP_STATS_ID);

\tif (!vdev) {
\t\tcp_stats_err("vdev is NULL, vdev_id: %d", vdev_id);
\t\treturn num_twt_session;
\t}

\twlan_mlme_get_sap_max_peers(psoc_obj, &sap_max_peer);
\topmode = wlan_vdev_mlme_get_opmode(vdev);
\tif (opmode == QDF_SAP_MODE)
\t\tmax_sessions = sap_max_peer * TWT_PEER_MAX_SESSIONS;
\telse
\t\tmax_sessions = TWT_PEER_MAX_SESSIONS;

\tpeer_list = &vdev->vdev_objmgr.wlan_peer_list;
\tif (!peer_list) {
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_CP_STATS_ID);
\t\tcp_stats_err("Peer list for vdev obj is NULL");
\t\treturn num_twt_session;
\t}

\tpeer = wlan_vdev_peer_list_peek_active_head(vdev, peer_list,
\t\t\t\t\t\t    WLAN_CP_STATS_ID);

\twhile (peer) {
\t\tcp_stats_peer_obj = wlan_objmgr_peer_get_comp_private_obj(
\t\t\t\t\t\tpeer, WLAN_UMAC_COMP_CP_STATS);

\t\tmc_cp_stats = NULL;
\t\tif (cp_stats_peer_obj)
\t\t\tmc_cp_stats = cp_stats_peer_obj->peer_stats;

\t\tpeer_cp_stat_prv =
\t\t\twlan_cp_stats_get_peer_stats_obj(peer);

\t\tif (peer_cp_stat_prv && mc_cp_stats) {
\t\t\twlan_cp_stats_peer_obj_lock(peer_cp_stat_prv);
\t\t\tucfg_twt_get_peer_session_param(mc_cp_stats,
\t\t\t\t\t\t\tparams,
\t\t\t\t\t\t\t&num_twt_session,
\t\t\t\t\t\t\tmax_sessions);
\t\t\twlan_cp_stats_peer_obj_unlock(peer_cp_stat_prv);
\t\t}""",
            ),
            (
                """QDF_STATUS wlan_cp_stats_peer_cs_deinit(struct peer_cp_stats *peer_cs)
{
\tstruct peer_mc_cp_stats *peer_mc_stats = peer_cs->peer_stats;

\tqdf_mem_free(peer_mc_stats->adv_stats);""",
                """QDF_STATUS wlan_cp_stats_peer_cs_deinit(struct peer_cp_stats *peer_cs)
{
\tstruct peer_mc_cp_stats *peer_mc_stats = peer_cs->peer_stats;

\tif (!peer_mc_stats)
\t\treturn QDF_STATUS_SUCCESS;

\tqdf_mem_free(peer_mc_stats->adv_stats);""",
            ),
            (
                """\twlan_cp_stats_psoc_obj_lock(psoc_cp_stats_priv);
\tpsoc_mc_stats = psoc_cp_stats_priv->obj_stats;

\tif (!psoc_mc_stats) {
\t\tcp_stats_err("psoc mc stats is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\tstats = &psoc_mc_stats->wow_stats;
\tswitch (protocol) {""",
                """\twlan_cp_stats_psoc_obj_lock(psoc_cp_stats_priv);
\tpsoc_mc_stats = psoc_cp_stats_priv->obj_stats;

\tif (!psoc_mc_stats) {
\t\twlan_cp_stats_psoc_obj_unlock(psoc_cp_stats_priv);
\t\tcp_stats_err("psoc mc stats is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\tstats = &psoc_mc_stats->wow_stats;
\tswitch (protocol) {""",
            ),
            (
                """\tpsoc_cp_stats_priv = wlan_cp_stats_get_psoc_stats_obj(psoc);
\tif (!psoc_cp_stats_priv) {
\t\tcp_stats_err("psoc cp stats object is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\twlan_cp_stats_psoc_obj_lock(psoc_cp_stats_priv);
\tpsoc_mc_stats = psoc_cp_stats_priv->obj_stats;
\tif (!psoc_mc_stats) {
\t\tcp_stats_err("psoc mc stats is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\tstats = &psoc_mc_stats->wow_stats;

\tswitch (*dest_mac) {""",
                """\tif (!dest_mac)
\t\treturn QDF_STATUS_E_NULL_VALUE;

\tpsoc_cp_stats_priv = wlan_cp_stats_get_psoc_stats_obj(psoc);
\tif (!psoc_cp_stats_priv) {
\t\tcp_stats_err("psoc cp stats object is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\twlan_cp_stats_psoc_obj_lock(psoc_cp_stats_priv);
\tpsoc_mc_stats = psoc_cp_stats_priv->obj_stats;
\tif (!psoc_mc_stats) {
\t\twlan_cp_stats_psoc_obj_unlock(psoc_cp_stats_priv);
\t\tcp_stats_err("psoc mc stats is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\tstats = &psoc_mc_stats->wow_stats;

\tswitch (*dest_mac) {""",
            ),
            (
                """\twlan_cp_stats_psoc_obj_lock(psoc_cp_stats_priv);
\tpsoc_mc_stats = psoc_cp_stats_priv->obj_stats;

\tif (!psoc_mc_stats) {
\t\tcp_stats_err("psoc mc stats is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\tqdf_mem_copy(stats, &psoc_mc_stats->wow_stats, sizeof(*stats));""",
                """\twlan_cp_stats_psoc_obj_lock(psoc_cp_stats_priv);
\tpsoc_mc_stats = psoc_cp_stats_priv->obj_stats;

\tif (!psoc_mc_stats) {
\t\twlan_cp_stats_psoc_obj_unlock(psoc_cp_stats_priv);
\t\tcp_stats_err("psoc mc stats is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\tqdf_mem_copy(stats, &psoc_mc_stats->wow_stats, sizeof(*stats));""",
            ),
            (
                """\twlan_cp_stats_psoc_obj_lock(psoc_cp_stats_priv);
\tpsoc_mc_stats = psoc_cp_stats_priv->obj_stats;
\tunspecified_wake_count = psoc_mc_stats->wow_unspecified_wake_up_count;
\twlan_cp_stats_psoc_obj_unlock(psoc_cp_stats_priv);""",
                """\twlan_cp_stats_psoc_obj_lock(psoc_cp_stats_priv);
\tpsoc_mc_stats = psoc_cp_stats_priv->obj_stats;
\tif (!psoc_mc_stats) {
\t\twlan_cp_stats_psoc_obj_unlock(psoc_cp_stats_priv);
\t\tcp_stats_err("psoc mc stats is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}
\tunspecified_wake_count = psoc_mc_stats->wow_unspecified_wake_up_count;
\twlan_cp_stats_psoc_obj_unlock(psoc_cp_stats_priv);""",
            ),
            (
                """\twlan_cp_stats_pdev_obj_lock(pdev_cp_stats_priv);
\tpdev_mc_stats = pdev_cp_stats_priv->pdev_stats;
\t*dbm = pdev_mc_stats->max_pwr;
\twlan_cp_stats_pdev_obj_unlock(pdev_cp_stats_priv);""",
                """\twlan_cp_stats_pdev_obj_lock(pdev_cp_stats_priv);
\tpdev_mc_stats = pdev_cp_stats_priv->pdev_stats;
\tif (!pdev_mc_stats) {
\t\twlan_cp_stats_pdev_obj_unlock(pdev_cp_stats_priv);
\t\tcp_stats_err("pdev mc stats is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}
\t*dbm = pdev_mc_stats->max_pwr;
\twlan_cp_stats_pdev_obj_unlock(pdev_cp_stats_priv);""",
            ),
            (
                """\tpsoc_cp_stats_priv = wlan_cp_stats_get_psoc_stats_obj(psoc);
\tif (!psoc_cp_stats_priv) {
\t\tcp_stats_err("psoc cp stats object is null");
\t\treturn false;
\t}

\twlan_cp_stats_psoc_obj_lock(psoc_cp_stats_priv);
\tpsoc_mc_stats = psoc_cp_stats_priv->obj_stats;
\tpending_req_map = psoc_mc_stats->pending.type_map;
\twlan_cp_stats_psoc_obj_unlock(psoc_cp_stats_priv);""",
                """\tif (type >= TYPE_MAX) {
\t\tcp_stats_err("Invalid type index: %d", type);
\t\treturn false;
\t}

\tpsoc_cp_stats_priv = wlan_cp_stats_get_psoc_stats_obj(psoc);
\tif (!psoc_cp_stats_priv) {
\t\tcp_stats_err("psoc cp stats object is null");
\t\treturn false;
\t}

\twlan_cp_stats_psoc_obj_lock(psoc_cp_stats_priv);
\tpsoc_mc_stats = psoc_cp_stats_priv->obj_stats;
\tif (!psoc_mc_stats) {
\t\twlan_cp_stats_psoc_obj_unlock(psoc_cp_stats_priv);
\t\tcp_stats_err("psoc mc stats is null");
\t\treturn false;
\t}
\tpending_req_map = psoc_mc_stats->pending.type_map;
\twlan_cp_stats_psoc_obj_unlock(psoc_cp_stats_priv);""",
            ),
        ],
    )

    # 6. components/disa/core/src/wlan_disa_main.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/disa/core/src/wlan_disa_main.c",
        "COS17_R7_W6_DISA_MAIN_FIX",
        "wlan_disa_main.c: reset request_active and callbacks on error paths",
        [
            (
                """\tstatus = disa_psoc_get_ref(psoc);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tdisa_err("DISA cannot get the reference out of psoc");
\t\treturn status;
\t}

\tstatus = tgt_disa_encrypt_decrypt_req(psoc, req);
\tdisa_psoc_put_ref(psoc);""",
                """\t/* COS17_R7_W6_DISA_MAIN_FIX */
\tstatus = disa_psoc_get_ref(psoc);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tdisa_err("DISA cannot get the reference out of psoc");
\t\tqdf_spin_lock_bh(&disa_ctx->lock);
\t\tdisa_ctx->callback = NULL;
\t\tdisa_ctx->callback_context = NULL;
\t\tdisa_ctx->request_active = false;
\t\tqdf_spin_unlock_bh(&disa_ctx->lock);
\t\treturn status;
\t}

\tstatus = tgt_disa_encrypt_decrypt_req(psoc, req);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tqdf_spin_lock_bh(&disa_ctx->lock);
\t\tdisa_ctx->callback = NULL;
\t\tdisa_ctx->callback_context = NULL;
\t\tdisa_ctx->request_active = false;
\t\tqdf_spin_unlock_bh(&disa_ctx->lock);
\t}
\tdisa_psoc_put_ref(psoc);""",
            ),
        ],
    )

    # 7. components/disa/dispatcher/src/wlan_disa_obj_mgmt_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/disa/dispatcher/src/wlan_disa_obj_mgmt_api.c",
        "COS17_R7_W6_DISA_OBJ_MGMT_FIX",
        "wlan_disa_obj_mgmt_api.c: check NULL disa_priv in psoc destroy handler",
        [
            (
                """\tdisa_priv = disa_psoc_get_priv(psoc);

\tstatus = wlan_objmgr_psoc_component_obj_detach(psoc,""",
                """\t/* COS17_R7_W6_DISA_OBJ_MGMT_FIX */
\tdisa_priv = disa_psoc_get_priv(psoc);
\tif (!disa_priv) {
\t\tdisa_err("disa_priv is NULL");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tstatus = wlan_objmgr_psoc_component_obj_detach(psoc,""",
            ),
        ],
    )

    # 8. components/fw_offload/core/src/wlan_fw_offload_main.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/fw_offload/core/src/wlan_fw_offload_main.c",
        "COS17_R7_W6_FW_OFFLOAD_MAIN_FIX",
        "wlan_fw_offload_main.c: zero-initialize FW module log level count outputs",
        [
            (
                """\tqdf_size_t enable_fw_module_log_level_num;
\tqdf_size_t enable_fw_wow_mod_log_level_num;""",
                """\t/* COS17_R7_W6_FW_OFFLOAD_MAIN_FIX */
\tqdf_size_t enable_fw_module_log_level_num = 0;
\tqdf_size_t enable_fw_wow_mod_log_level_num = 0;""",
            ),
        ],
    )

    # 9. components/interop_issues_ap/core/src/wlan_interop_issues_ap_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/interop_issues_ap/core/src/wlan_interop_issues_ap_api.c",
        "COS17_R7_W6_INTEROP_AP_API_FIX",
        "wlan_interop_issues_ap_api.c: preserve error status during init rollback",
        [
            (
                """\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tinterop_issues_ap_err("register destroy handler failed");
\t\tstatus = wlan_objmgr_unregister_psoc_create_handler(
\t\t\t\tWLAN_UMAC_COMP_INTEROP_ISSUES_AP,
\t\t\t\tinterop_issues_ap_psoc_obj_created_notification,
\t\t\t\tNULL);
\t}""",
                """\t/* COS17_R7_W6_INTEROP_AP_API_FIX */
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tinterop_issues_ap_err("register destroy handler failed");
\t\twlan_objmgr_unregister_psoc_create_handler(
\t\t\t\tWLAN_UMAC_COMP_INTEROP_ISSUES_AP,
\t\t\t\tinterop_issues_ap_psoc_obj_created_notification,
\t\t\t\tNULL);
\t}""",
            ),
        ],
    )

    # 10. components/interop_issues_ap/dispatcher/src/wlan_interop_issues_ap_tgt_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/interop_issues_ap/dispatcher/src/wlan_interop_issues_ap_tgt_api.c",
        "COS17_R7_W6_INTEROP_AP_TGT_FIX",
        "wlan_interop_issues_ap_tgt_api.c: hold psoc ref across async msg and validate msg/bodyptr",
        [
            (
                """static QDF_STATUS wlan_interop_issues_ap_flush_cbk(struct scheduler_msg *msg)
{
\tif (msg->bodyptr) {
\t\tqdf_mem_free(msg->bodyptr);
\t\tmsg->bodyptr = NULL;
\t}

\treturn QDF_STATUS_SUCCESS;
}

static QDF_STATUS wlan_interop_issues_ap_info_cbk(struct scheduler_msg *msg)
{
\tstruct wlan_interop_issues_ap_event *data;
\tstruct wlan_interop_issues_ap_callbacks *cbs;
\tQDF_STATUS status = QDF_STATUS_SUCCESS;

\tdata = msg->bodyptr;
\tdata->pdev = wlan_objmgr_get_pdev_by_id(data->psoc,
\t\t\t\t\t\tdata->pdev_id,
\t\t\t\t\t\tWLAN_INTEROP_ISSUES_AP_ID);
\tif (!data->pdev) {
\t\tinterop_issues_ap_err("pdev is null.");
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto err;
\t}

\tcbs = interop_issues_ap_psoc_get_cbs(data->psoc);
\tif (cbs && cbs->os_if_interop_issues_ap_event_handler)
\t\tcbs->os_if_interop_issues_ap_event_handler(msg->bodyptr);

\twlan_objmgr_pdev_release_ref(data->pdev, WLAN_INTEROP_ISSUES_AP_ID);
err:
\tqdf_mem_free(data);
\tmsg->bodyptr = NULL;
\treturn status;
}

QDF_STATUS tgt_interop_issues_ap_info_callback(struct wlan_objmgr_psoc *psoc,
\t\t\t\t      struct wlan_interop_issues_ap_event *rap)
{
\tstruct scheduler_msg msg = {0};
\tQDF_STATUS status;
\tstruct wlan_interop_issues_ap_event *data;

\tdata = qdf_mem_malloc(sizeof(*data));
\tif (!data)
\t\treturn QDF_STATUS_E_NOMEM;

\tqdf_mem_copy(data, rap, sizeof(*data));

\tmsg.bodyptr = data;
\tmsg.callback = wlan_interop_issues_ap_info_cbk;
\tmsg.flush_callback = wlan_interop_issues_ap_flush_cbk;

\tstatus = scheduler_post_message(QDF_MODULE_ID_INTEROP_ISSUES_AP,
\t\t\t\t\tQDF_MODULE_ID_INTEROP_ISSUES_AP,
\t\t\t\t\tQDF_MODULE_ID_TARGET_IF, &msg);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tinterop_issues_ap_err("scheduler msg posting failed");
\t\tqdf_mem_free(msg.bodyptr);
\t\tmsg.bodyptr = NULL;
\t}

\treturn status;
}""",
                """/* COS17_R7_W6_INTEROP_AP_TGT_FIX */
static QDF_STATUS wlan_interop_issues_ap_flush_cbk(struct scheduler_msg *msg)
{
\tstruct wlan_interop_issues_ap_event *data;

\tif (!msg || !msg->bodyptr)
\t\treturn QDF_STATUS_E_INVAL;

\tdata = msg->bodyptr;
\tif (data->psoc)
\t\twlan_objmgr_psoc_release_ref(data->psoc,
\t\t\t\t\t     WLAN_INTEROP_ISSUES_AP_ID);
\tqdf_mem_free(msg->bodyptr);
\tmsg->bodyptr = NULL;

\treturn QDF_STATUS_SUCCESS;
}

static QDF_STATUS wlan_interop_issues_ap_info_cbk(struct scheduler_msg *msg)
{
\tstruct wlan_interop_issues_ap_event *data;
\tstruct wlan_interop_issues_ap_callbacks *cbs;
\tQDF_STATUS status = QDF_STATUS_SUCCESS;

\tif (!msg || !msg->bodyptr)
\t\treturn QDF_STATUS_E_INVAL;

\tdata = msg->bodyptr;
\tdata->pdev = wlan_objmgr_get_pdev_by_id(data->psoc,
\t\t\t\t\t\tdata->pdev_id,
\t\t\t\t\t\tWLAN_INTEROP_ISSUES_AP_ID);
\tif (!data->pdev) {
\t\tinterop_issues_ap_err("pdev is null.");
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto err;
\t}

\tcbs = interop_issues_ap_psoc_get_cbs(data->psoc);
\tif (cbs && cbs->os_if_interop_issues_ap_event_handler)
\t\tcbs->os_if_interop_issues_ap_event_handler(msg->bodyptr);

\twlan_objmgr_pdev_release_ref(data->pdev, WLAN_INTEROP_ISSUES_AP_ID);
err:
\tif (data->psoc)
\t\twlan_objmgr_psoc_release_ref(data->psoc,
\t\t\t\t\t     WLAN_INTEROP_ISSUES_AP_ID);
\tqdf_mem_free(data);
\tmsg->bodyptr = NULL;
\treturn status;
}

QDF_STATUS tgt_interop_issues_ap_info_callback(struct wlan_objmgr_psoc *psoc,
\t\t\t\t      struct wlan_interop_issues_ap_event *rap)
{
\tstruct scheduler_msg msg = {0};
\tQDF_STATUS status;
\tstruct wlan_interop_issues_ap_event *data;

\tif (!psoc || !rap)
\t\treturn QDF_STATUS_E_INVAL;

\tstatus = wlan_objmgr_psoc_try_get_ref(psoc, WLAN_INTEROP_ISSUES_AP_ID);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn status;

\tdata = qdf_mem_malloc(sizeof(*data));
\tif (!data) {
\t\twlan_objmgr_psoc_release_ref(psoc, WLAN_INTEROP_ISSUES_AP_ID);
\t\treturn QDF_STATUS_E_NOMEM;
\t}

\tqdf_mem_copy(data, rap, sizeof(*data));
\tdata->psoc = psoc;

\tmsg.bodyptr = data;
\tmsg.callback = wlan_interop_issues_ap_info_cbk;
\tmsg.flush_callback = wlan_interop_issues_ap_flush_cbk;

\tstatus = scheduler_post_message(QDF_MODULE_ID_INTEROP_ISSUES_AP,
\t\t\t\t\tQDF_MODULE_ID_INTEROP_ISSUES_AP,
\t\t\t\t\tQDF_MODULE_ID_TARGET_IF, &msg);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tinterop_issues_ap_err("scheduler msg posting failed");
\t\twlan_objmgr_psoc_release_ref(psoc, WLAN_INTEROP_ISSUES_AP_ID);
\t\tqdf_mem_free(msg.bodyptr);
\t\tmsg.bodyptr = NULL;
\t}

\treturn status;
}""",
            ),
        ],
    )

    # 11. components/ipa/core/src/wlan_ipa_core.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/ipa/core/src/wlan_ipa_core.c",
        "COS17_R7_W6_IPA_CORE_FIX",
        "wlan_ipa_core.c: fix NULL msg_ex->name derefs, TX refcnt race, session/iface OOB, tx_desc lock/bounds, setup/cleanup & disconn_pipes",
        [
            (
                """\tif (wlan_ipa_uc_sta_is_enabled(ipa_ctx->config)) {
\t\tqdf_nbuf_mapped_paddr_set(skb,
\t\t\t\t\t  paddr +
\t\t\t\t\t  WLAN_IPA_WLAN_FRAG_HEADER +
\t\t\t\t\t  WLAN_IPA_WLAN_IPA_HEADER);
\t\tQDF_IPA_RX_DATA_SKB_LEN(ipa_tx_desc) -=
\t\t\tWLAN_IPA_WLAN_FRAG_HEADER + WLAN_IPA_WLAN_IPA_HEADER;
\t} else {""",
                """\t/* COS17_R7_W6_IPA_CORE_FIX */
\tif (wlan_ipa_uc_sta_is_enabled(ipa_ctx->config)) {
\t\tif (QDF_IPA_RX_DATA_SKB_LEN(ipa_tx_desc) <
\t\t    (WLAN_IPA_WLAN_FRAG_HEADER + WLAN_IPA_WLAN_IPA_HEADER)) {
\t\t\tif (qdf_mem_smmu_s1_enabled(osdev))
\t\t\t\tqdf_nbuf_unmap(osdev, skb, QDF_DMA_TO_DEVICE);
\t\t\tqdf_ipa_free_skb(ipa_tx_desc);
\t\t\tiface_context->stats.num_tx_drop++;
\t\t\twlan_ipa_wdi_rm_try_release(ipa_ctx);
\t\t\treturn;
\t\t}
\t\tqdf_nbuf_mapped_paddr_set(skb,
\t\t\t\t\t  paddr +
\t\t\t\t\t  WLAN_IPA_WLAN_FRAG_HEADER +
\t\t\t\t\t  WLAN_IPA_WLAN_IPA_HEADER);
\t\tQDF_IPA_RX_DATA_SKB_LEN(ipa_tx_desc) -=
\t\t\tWLAN_IPA_WLAN_FRAG_HEADER + WLAN_IPA_WLAN_IPA_HEADER;
\t} else {""",
            ),
            (
                """\tskb = cdp_ipa_tx_send_data_frame(cds_get_context(QDF_MODULE_ID_SOC),
\t\t\t\t\t iface_context->session_id,
\t\t\t\t\t QDF_IPA_RX_DATA_SKB(ipa_tx_desc));
\tif (skb) {
\t\tqdf_nbuf_free(skb);
\t\tiface_context->stats.num_tx_err++;
\t\treturn;
\t}

\tatomic_inc(&ipa_ctx->tx_ref_cnt);

\tiface_context->stats.num_tx++;""",
                """\tqdf_atomic_inc(&ipa_ctx->tx_ref_cnt);

\tskb = cdp_ipa_tx_send_data_frame(cds_get_context(QDF_MODULE_ID_SOC),
\t\t\t\t\t iface_context->session_id,
\t\t\t\t\t QDF_IPA_RX_DATA_SKB(ipa_tx_desc));
\tif (skb) {
\t\tqdf_atomic_dec(&ipa_ctx->tx_ref_cnt);
\t\tqdf_nbuf_free(skb);
\t\tiface_context->stats.num_tx_err++;
\t\treturn;
\t}

\tiface_context->stats.num_tx++;""",
            ),
            (
                """\thdd_ctx = cds_get_context(QDF_MODULE_ID_HDD);
\tif (!hdd_ctx) {
\t\tipa_err_rl("Invalid hdd_context");
\t\treturn -EINVAL;
\t}

\teh = (struct ethhdr *)qdf_nbuf_data(skb);""",
                """\tif (!ipa_ctx || !skb)
\t\treturn -EINVAL;

\thdd_ctx = cds_get_context(QDF_MODULE_ID_HDD);
\tif (!hdd_ctx) {
\t\tipa_err_rl("Invalid hdd_context");
\t\treturn -EINVAL;
\t}

\teh = (struct ethhdr *)qdf_nbuf_data(skb);""",
            ),
            (
                """\tskb->destructor = wlan_ipa_uc_rt_debug_destructor;

\tif (ipa_ctx->send_to_nw)
\t\tipa_ctx->send_to_nw(skb, adapter->dev);

\tipa_ctx->ipa_rx_net_send_count++;
\tipa_ctx->stats.num_rx_no_iface_eapol++;""",
                """\tif (!ipa_ctx->send_to_nw)
\t\treturn -EINVAL;

\tskb->destructor = wlan_ipa_uc_rt_debug_destructor;
\tipa_ctx->send_to_nw(skb, adapter->dev);

\tipa_ctx->ipa_rx_net_send_count++;
\tipa_ctx->stats.num_rx_no_iface_eapol++;""",
            ),
            (
                """\tstruct wlan_ipa_priv *ipa_ctx = gp_ipa;

\tif (!iface_ctx->dev) {
\t\tipa_debug_rl("Invalid interface");
\t\tipa_ctx->ipa_rx_internal_drop_count++;
\t\tdev_kfree_skb_any(skb);
\t\treturn;
\t}

\tskb->destructor = wlan_ipa_uc_rt_debug_destructor;

\tif (ipa_ctx->send_to_nw)
\t\tipa_ctx->send_to_nw(skb, iface_ctx->dev);

\tipa_ctx->ipa_rx_net_send_count++;""",
                """\tstruct wlan_ipa_priv *ipa_ctx = gp_ipa;

\tif (!ipa_ctx || !iface_ctx || !iface_ctx->dev) {
\t\tipa_debug_rl("Invalid interface");
\t\tif (ipa_ctx)
\t\t\tipa_ctx->ipa_rx_internal_drop_count++;
\t\tif (skb)
\t\t\tdev_kfree_skb_any(skb);
\t\treturn;
\t}

\tif (!ipa_ctx->send_to_nw) {
\t\tipa_ctx->ipa_rx_internal_drop_count++;
\t\tdev_kfree_skb_any(skb);
\t\treturn;
\t}

\tskb->destructor = wlan_ipa_uc_rt_debug_destructor;
\tipa_ctx->send_to_nw(skb, iface_ctx->dev);

\tipa_ctx->ipa_rx_net_send_count++;""",
            ),
            (
                """\tcase IPA_RECEIVE:
\t\tskb = (qdf_nbuf_t) data;
\t\tif (wlan_ipa_uc_is_enabled(ipa_ctx->config)) {
\t\t\tsession_id = (uint8_t)skb->cb[0];
\t\t\tiface_id = ipa_ctx->vdev_to_iface[session_id];
\t\t\tipa_ctx->stats.num_rx_excep++;
\t\t\tqdf_nbuf_pull_head(skb, WLAN_IPA_UC_WLAN_CLD_HDR_LEN);
\t\t} else {""",
                """\tcase IPA_RECEIVE:
\t\tskb = (qdf_nbuf_t) data;
\t\tif (!skb)
\t\t\treturn;
\t\tif (wlan_ipa_uc_is_enabled(ipa_ctx->config)) {
\t\t\tsession_id = (uint8_t)skb->cb[0];
\t\t\tif (session_id >= WLAN_IPA_MAX_SESSION) {
\t\t\t\tipa_err_rl("Invalid session_id %u", session_id);
\t\t\t\tipa_ctx->ipa_rx_internal_drop_count++;
\t\t\t\tdev_kfree_skb_any(skb);
\t\t\t\treturn;
\t\t\t}
\t\t\tiface_id = ipa_ctx->vdev_to_iface[session_id];
\t\t\tipa_ctx->stats.num_rx_excep++;
\t\t\tqdf_nbuf_pull_head(skb, WLAN_IPA_UC_WLAN_CLD_HDR_LEN);
\t\t} else {""",
            ),
            (
                """\t\tiface_context = &ipa_ctx->iface_context[iface_id];
\t\tif (iface_context->session_id == WLAN_IPA_MAX_SESSION) {""",
                """\t\tiface_context = &ipa_ctx->iface_context[iface_id];
\t\tif (iface_context->session_id >= WLAN_IPA_MAX_SESSION) {""",
            ),
            (
                """\t\tif (!ipa_ctx->disable_intrabss_fwd[session_id]) {
\t\t\t/*
\t\t\t * When INTRA_BSS_FWD_OFFLOAD is enabled, FW will send
\t\t\t * all Rx packets to IPA uC, which need to be forwarded
\t\t\t * to other interface.
\t\t\t * And, IPA driver will send back to WLAN host driver
\t\t\t * through exception pipe with fw_desc field set by FW.
\t\t\t * Here we are checking fw_desc field for FORWARD bit
\t\t\t * set, and forward to Tx. Then copy to kernel stack
\t\t\t * only when DISCARD bit is not set.
\t\t\t */
\t\t\tif (WLAN_IPA_FORWARD_PKT_DISCARD ==
\t\t\t    wlan_ipa_rx_intrabss_fwd(ipa_ctx, iface_context,
\t\t\t\t\t\t     skb))
\t\t\t\tbreak;
\t\t} else {
\t\t\tipa_debug_rl("Intra-BSS fwd disabled for session_id %u",
\t\t\t\t     session_id);
\t\t}""",
                """\t\tif (!ipa_ctx->disable_intrabss_fwd[iface_context->session_id]) {
\t\t\t/*
\t\t\t * When INTRA_BSS_FWD_OFFLOAD is enabled, FW will send
\t\t\t * all Rx packets to IPA uC, which need to be forwarded
\t\t\t * to other interface.
\t\t\t * And, IPA driver will send back to WLAN host driver
\t\t\t * through exception pipe with fw_desc field set by FW.
\t\t\t * Here we are checking fw_desc field for FORWARD bit
\t\t\t * set, and forward to Tx. Then copy to kernel stack
\t\t\t * only when DISCARD bit is not set.
\t\t\t */
\t\t\tif (WLAN_IPA_FORWARD_PKT_DISCARD ==
\t\t\t    wlan_ipa_rx_intrabss_fwd(ipa_ctx, iface_context,
\t\t\t\t\t\t     skb))
\t\t\t\tbreak;
\t\t} else {
\t\t\tipa_debug_rl("Intra-BSS fwd disabled for session_id %u",
\t\t\t\t     iface_context->session_id);
\t\t}""",
            ),
            (
                """\tif (qdf_op_protect(&op_sync)) {
\t\tif (evt == IPA_RECEIVE) {
\t\t\tstruct wlan_ipa_priv *ipa_ctx = priv;
\t\t\tqdf_nbuf_t skb = (qdf_nbuf_t)data;

\t\t\tipa_ctx->ipa_rx_internal_drop_count++;
\t\t\tdev_kfree_skb_any(skb);
\t\t}

\t\treturn;
\t}""",
                """\tif (qdf_op_protect(&op_sync)) {
\t\tif (evt == IPA_RECEIVE) {
\t\t\tstruct wlan_ipa_priv *ipa_ctx = priv;
\t\t\tqdf_nbuf_t skb = (qdf_nbuf_t)data;

\t\t\tif (ipa_ctx)
\t\t\t\tipa_ctx->ipa_rx_internal_drop_count++;
\t\t\tif (skb)
\t\t\t\tdev_kfree_skb_any(skb);
\t\t}

\t\treturn;
\t}""",
            ),
            (
                """\tiface_context = (struct wlan_ipa_iface_context *)priv;
\tipa_tx_desc = (qdf_ipa_rx_data_t *)data;
\tipa_ctx = iface_context->ipa_ctx;""",
                """\tiface_context = (struct wlan_ipa_iface_context *)priv;
\tipa_tx_desc = (qdf_ipa_rx_data_t *)data;
\tif (!iface_context || !ipa_tx_desc) {
\t\tif (ipa_tx_desc)
\t\t\tipa_free_skb(ipa_tx_desc);
\t\treturn;
\t}
\tipa_ctx = iface_context->ipa_ctx;
\tif (!ipa_ctx) {
\t\tipa_free_skb(ipa_tx_desc);
\t\tiface_context->stats.num_tx_drop++;
\t\treturn;
\t}""",
            ),
            (
                """\tif (qdf_op_protect(&op_sync)) {
\t\tqdf_ipa_rx_data_t *ipa_tx_desc = (qdf_ipa_rx_data_t *)data;
\t\tstruct wlan_ipa_iface_context *iface_context = priv;

\t\tipa_free_skb(ipa_tx_desc);
\t\tiface_context->stats.num_tx_drop++;

\t\treturn;
\t}""",
                """\tif (qdf_op_protect(&op_sync)) {
\t\tqdf_ipa_rx_data_t *ipa_tx_desc = (qdf_ipa_rx_data_t *)data;
\t\tstruct wlan_ipa_iface_context *iface_context = priv;

\t\tif (ipa_tx_desc)
\t\t\tipa_free_skb(ipa_tx_desc);
\t\tif (iface_context)
\t\t\tiface_context->stats.num_tx_drop++;

\t\treturn;
\t}""",
            ),
            (
                """\tipa_debug("enter");
\tipa_err("net:%pK mode:%d MAC:"QDF_MAC_ADDR_FMT" id:%d",
\t\tiface_context->dev, iface_context->device_mode,
\t\tQDF_MAC_ADDR_REF(mac_addr), iface_context->session_id);

\tif (iface_context->session_id == WLAN_IPA_MAX_SESSION)
\t\treturn;

\tif (mac_addr && qdf_mem_cmp(iface_context->mac_addr,
\t\t\t\t    mac_addr, QDF_MAC_ADDR_SIZE)) {
\t\tipa_err("MAC mismatch "QDF_MAC_ADDR_FMT":"QDF_MAC_ADDR_FMT"",
\t\t\tQDF_MAC_ADDR_REF(mac_addr),
\t\t\tQDF_MAC_ADDR_REF(iface_context->mac_addr));
\t}

\tif (cdp_ipa_cleanup_iface(ipa_ctx->dp_soc,
\t\t\t\t  iface_context->dev->name,
\t\t\t\t  wlan_ipa_is_ipv6_enabled(ipa_ctx->config))) {
\t\tipa_err("ipa_cleanup_iface failed");
\t}

\tif (iface_context->device_mode == QDF_SAP_MODE)
\t\tipa_ctx->num_sap_connected--;""",
                """\tipa_debug("enter");
\tif (mac_addr)
\t\tipa_err("net:%pK mode:%d MAC:"QDF_MAC_ADDR_FMT" id:%d",
\t\t\tiface_context->dev, iface_context->device_mode,
\t\t\tQDF_MAC_ADDR_REF(mac_addr), iface_context->session_id);
\telse
\t\tipa_err("net:%pK mode:%d id:%d",
\t\t\tiface_context->dev, iface_context->device_mode,
\t\t\tiface_context->session_id);

\tif (iface_context->session_id == WLAN_IPA_MAX_SESSION)
\t\treturn;

\tif (mac_addr && qdf_mem_cmp(iface_context->mac_addr,
\t\t\t\t    mac_addr, QDF_MAC_ADDR_SIZE)) {
\t\tipa_err("MAC mismatch "QDF_MAC_ADDR_FMT":"QDF_MAC_ADDR_FMT"",
\t\t\tQDF_MAC_ADDR_REF(mac_addr),
\t\t\tQDF_MAC_ADDR_REF(iface_context->mac_addr));
\t}

\tif (iface_context->dev &&
\t    cdp_ipa_cleanup_iface(ipa_ctx->dp_soc,
\t\t\t\t  iface_context->dev->name,
\t\t\t\t  wlan_ipa_is_ipv6_enabled(ipa_ctx->config))) {
\t\tipa_err("ipa_cleanup_iface failed");
\t}

\tif (iface_context->device_mode == QDF_SAP_MODE &&
\t    ipa_ctx->num_sap_connected)
\t\tipa_ctx->num_sap_connected--;""",
            ),
            (
                """\tif (!iface_context->ipa_ctx->num_iface) {
\t\tipa_err("NUM INTF 0, Invalid");
\t\tQDF_ASSERT(0);
\t}
\tiface_context->ipa_ctx->num_iface--;""",
                """\tif (!iface_context->ipa_ctx->num_iface) {
\t\tipa_err("NUM INTF 0, Invalid");
\t\tQDF_ASSERT(0);
\t} else {
\t\tiface_context->ipa_ctx->num_iface--;
\t}""",
            ),
            (
                """\t/* Get Tx desc pointer from SKB CB */
\tid = QDF_NBUF_CB_TX_IPA_PRIV(skb);
\ttx_desc = &ipa_ctx->tx_desc_pool[id];
\tipa_tx_desc = tx_desc->ipa_tx_desc_ptr;

\t/* Return Tx Desc to IPA */
\tqdf_ipa_free_skb(ipa_tx_desc);

\t/* Return to free tx desc list */
\tqdf_spin_lock_bh(&ipa_ctx->q_lock);
\ttx_desc->ipa_tx_desc_ptr = NULL;
\tqdf_list_insert_back(&ipa_ctx->tx_desc_free_list, &tx_desc->node);
\tipa_ctx->stats.num_tx_desc_q_cnt--;
\tqdf_spin_unlock_bh(&ipa_ctx->q_lock);""",
                """\t/* Get Tx desc pointer from SKB CB */
\tid = QDF_NBUF_CB_TX_IPA_PRIV(skb);
\tqdf_spin_lock_bh(&ipa_ctx->q_lock);
\tif (!ipa_ctx->tx_desc_pool ||
\t    id >= ipa_ctx->tx_desc_free_list.max_size) {
\t\tqdf_spin_unlock_bh(&ipa_ctx->q_lock);
\t\tipa_err_rl("Invalid tx_desc id %u", id);
\t\treturn;
\t}
\ttx_desc = &ipa_ctx->tx_desc_pool[id];
\tipa_tx_desc = tx_desc->ipa_tx_desc_ptr;
\tif (!ipa_tx_desc) {
\t\tqdf_spin_unlock_bh(&ipa_ctx->q_lock);
\t\treturn;
\t}
\ttx_desc->ipa_tx_desc_ptr = NULL;
\tqdf_list_insert_back(&ipa_ctx->tx_desc_free_list, &tx_desc->node);
\tif (ipa_ctx->stats.num_tx_desc_q_cnt)
\t\tipa_ctx->stats.num_tx_desc_q_cnt--;
\tqdf_spin_unlock_bh(&ipa_ctx->q_lock);

\t/* Return Tx Desc to IPA */
\tqdf_ipa_free_skb(ipa_tx_desc);""",
            ),
            (
                """\tif (WLAN_IPA_MAX_IFACE == ipa_ctx->num_iface) {
\t\tipa_err("Max interface reached %d", WLAN_IPA_MAX_IFACE);
\t\tstatus = QDF_STATUS_E_NOMEM;
\t\tQDF_ASSERT(0);
\t\tgoto end;
\t}

\tfor (i = 0; i < WLAN_IPA_MAX_IFACE; i++) {
\t\tif (ipa_ctx->iface_context[i].session_id ==
\t\t\t\t\t\tWLAN_IPA_MAX_SESSION) {
\t\t\tiface_context = &(ipa_ctx->iface_context[i]);
\t\t\tbreak;
\t\t}
\t}

\tif (!iface_context) {
\t\tipa_err("All the IPA interfaces are in use");
\t\tstatus = QDF_STATUS_E_NOMEM;
\t\tQDF_ASSERT(0);
\t\tgoto end;
\t}

\tqdf_spin_lock_bh(&iface_context->interface_lock);
\tif (qdf_atomic_read(&iface_context->conn_count) ==
\t\t\tqdf_atomic_read(&iface_context->disconn_count)) {
\t\tqdf_atomic_inc(&iface_context->conn_count);
\t} else {
\t\tipa_err("connect/disconnect out of sync");
\t\tQDF_BUG(0);
\t}

\tiface_context->dev = net_dev;
\tiface_context->device_mode = device_mode;
\tiface_context->session_id = session_id;
\tqdf_mem_copy(iface_context->mac_addr, mac_addr, QDF_MAC_ADDR_SIZE);
\tqdf_spin_unlock_bh(&iface_context->interface_lock);

\tstatus = cdp_ipa_setup_iface(ipa_ctx->dp_soc, net_dev->name,
\t\t\t\t     net_dev->dev_addr,
\t\t\t\t     iface_context->prod_client,
\t\t\t\t     iface_context->cons_client,
\t\t\t\t     session_id,
\t\t\t\t     wlan_ipa_is_ipv6_enabled(ipa_ctx->config));
\tif (status != QDF_STATUS_SUCCESS)
\t\tgoto end;

\t/* Register IPA Tx desc free callback */
\tqdf_nbuf_reg_free_cb(wlan_ipa_nbuf_cb);

\tipa_ctx->num_iface++;

\tif (device_mode == QDF_SAP_MODE)
\t\tipa_ctx->num_sap_connected++;""",
                """\tiface_context = NULL;
\tif (WLAN_IPA_MAX_IFACE == ipa_ctx->num_iface) {
\t\tipa_err("Max interface reached %d", WLAN_IPA_MAX_IFACE);
\t\tstatus = QDF_STATUS_E_NOMEM;
\t\tQDF_ASSERT(0);
\t\tgoto end;
\t}

\tfor (i = 0; i < WLAN_IPA_MAX_IFACE; i++) {
\t\tif (ipa_ctx->iface_context[i].session_id ==
\t\t\t\t\t\tWLAN_IPA_MAX_SESSION) {
\t\t\tiface_context = &(ipa_ctx->iface_context[i]);
\t\t\tbreak;
\t\t}
\t}

\tif (!iface_context) {
\t\tipa_err("All the IPA interfaces are in use");
\t\tstatus = QDF_STATUS_E_NOMEM;
\t\tQDF_ASSERT(0);
\t\tgoto end;
\t}

\tqdf_spin_lock_bh(&iface_context->interface_lock);
\tif (qdf_atomic_read(&iface_context->conn_count) ==
\t\t\tqdf_atomic_read(&iface_context->disconn_count)) {
\t\tqdf_atomic_inc(&iface_context->conn_count);
\t} else {
\t\tipa_err("connect/disconnect out of sync");
\t\tQDF_BUG(0);
\t}

\tiface_context->dev = net_dev;
\tiface_context->device_mode = device_mode;
\tiface_context->session_id = session_id;
\tqdf_mem_copy(iface_context->mac_addr, mac_addr, QDF_MAC_ADDR_SIZE);
\tqdf_spin_unlock_bh(&iface_context->interface_lock);

\tipa_ctx->num_iface++;
\tif (device_mode == QDF_SAP_MODE)
\t\tipa_ctx->num_sap_connected++;

\tstatus = cdp_ipa_setup_iface(ipa_ctx->dp_soc, net_dev->name,
\t\t\t\t     net_dev->dev_addr,
\t\t\t\t     iface_context->prod_client,
\t\t\t\t     iface_context->cons_client,
\t\t\t\t     session_id,
\t\t\t\t     wlan_ipa_is_ipv6_enabled(ipa_ctx->config));
\tif (status != QDF_STATUS_SUCCESS)
\t\tgoto end;

\t/* Register IPA Tx desc free callback */
\tqdf_nbuf_reg_free_cb(wlan_ipa_nbuf_cb);""",
            ),
            (
                """\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, session_id,
\t\t\t\t\t\t    WLAN_IPA_ID);
\tQDF_BUG(session_id < WLAN_IPA_MAX_SESSION);

\tif (vdev)
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_IPA_ID);
\telse
\t\tipa_err("vdev is NULL, session_id: %u", session_id);""",
                """\tif (session_id >= WLAN_IPA_MAX_SESSION) {
\t\tipa_err("Invalid session_id: %u", session_id);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, session_id,
\t\t\t\t\t\t    WLAN_IPA_ID);
\tif (vdev)
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_IPA_ID);
\telse
\t\tipa_err("vdev is NULL, session_id: %u", session_id);""",
            ),
            (
                """\t\tipa_ctx->vdev_to_iface[session_id] =
\t\t\t\twlan_ipa_get_ifaceid(ipa_ctx, session_id);

\t\twlan_ipa_save_bssid_iface_ctx(ipa_ctx,
\t\t\t\t\t     ipa_ctx->vdev_to_iface[session_id],
\t\t\t\t\t     mac_addr);""",
                """\t\tipa_ctx->vdev_to_iface[session_id] =
\t\t\t\twlan_ipa_get_ifaceid(ipa_ctx, session_id);
\t\tif (ipa_ctx->vdev_to_iface[session_id] >= WLAN_IPA_MAX_IFACE) {
\t\t\tipa_err("Invalid iface_id %u for session_id %u",
\t\t\t\tipa_ctx->vdev_to_iface[session_id], session_id);
\t\t\tqdf_mutex_release(&ipa_ctx->event_lock);
\t\t\tstatus = QDF_STATUS_E_FAILURE;
\t\t\tgoto end;
\t\t}

\t\twlan_ipa_save_bssid_iface_ctx(ipa_ctx,
\t\t\t\t\t     ipa_ctx->vdev_to_iface[session_id],
\t\t\t\t\t     mac_addr);""",
            ),
            (
                """\t\tif (status != QDF_STATUS_SUCCESS) {
\t\t\tqdf_mutex_release(&ipa_ctx->event_lock);
\t\t\tipa_err("%s: Evt: %d, Interface setup failed",
\t\t\t\tmsg_ex->name, QDF_IPA_MSG_META_MSG_TYPE(&meta));
\t\t\tgoto end;
\t\t}""",
                """\t\tif (status != QDF_STATUS_SUCCESS) {
\t\t\tqdf_mutex_release(&ipa_ctx->event_lock);
\t\t\tipa_err("%s: Evt: %d, Interface setup failed",
\t\t\t\tnet_dev->name, QDF_IPA_MSG_META_MSG_TYPE(&meta));
\t\t\tgoto end;
\t\t}""",
            ),
            (
                """\t\tif (!ipa_ctx->sta_connected) {
\t\t\tstruct wlan_ipa_iface_context *iface;

\t\t\tqdf_mutex_release(&ipa_ctx->event_lock);
\t\t\tipa_info("%s: Evt: %d, STA already disconnected",
\t\t\t\t msg_ex->name,
\t\t\t\t QDF_IPA_MSG_META_MSG_TYPE(&meta));""",
                """\t\tif (!ipa_ctx->sta_connected) {
\t\t\tstruct wlan_ipa_iface_context *iface;

\t\t\tqdf_mutex_release(&ipa_ctx->event_lock);
\t\t\tipa_info("%s: Evt: %d, STA already disconnected",
\t\t\t\t net_dev->name,
\t\t\t\t QDF_IPA_MSG_META_MSG_TYPE(&meta));""",
            ),
            (
                """\t\tif (!wlan_ipa_uc_is_enabled(ipa_ctx->config)) {
\t\t\tipa_debug("%s: IPA UC OFFLOAD NOT ENABLED",
\t\t\t\t  msg_ex->name);
\t\t} else {""",
                """\t\tif (!wlan_ipa_uc_is_enabled(ipa_ctx->config)) {
\t\t\tipa_debug("%s: IPA UC OFFLOAD NOT ENABLED",
\t\t\t\t  net_dev->name);
\t\t} else {""",
            ),
            (
                """\tcase WLAN_CLIENT_DISCONNECT:
\t\tif (!wlan_ipa_uc_is_enabled(ipa_ctx->config)) {
\t\t\tipa_debug("%s: IPA UC OFFLOAD NOT ENABLED",
\t\t\t\t  msg_ex->name);
\t\t\treturn QDF_STATUS_SUCCESS;
\t\t}

\t\tqdf_mutex_acquire(&ipa_ctx->event_lock);
\t\tif (!ipa_ctx->sap_num_connected_sta) {
\t\t\tqdf_mutex_release(&ipa_ctx->event_lock);
\t\t\tipa_debug("%s: Evt: %d, Client already disconnected",
\t\t\t\t  msg_ex->name,
\t\t\t\t  QDF_IPA_MSG_META_MSG_TYPE(&meta));

\t\t\treturn QDF_STATUS_SUCCESS;
\t\t}
\t\tif (!wlan_ipa_uc_find_add_assoc_sta(ipa_ctx, false,
\t\t\t\t\t\t    mac_addr)) {
\t\t\tqdf_mutex_release(&ipa_ctx->event_lock);
\t\t\tipa_debug("%s: STA NOT found, not valid: "
\t\t\t\tQDF_MAC_ADDR_FMT,
\t\t\t\tmsg_ex->name, QDF_MAC_ADDR_REF(mac_addr));""",
                """\tcase WLAN_CLIENT_DISCONNECT:
\t\tif (!wlan_ipa_uc_is_enabled(ipa_ctx->config)) {
\t\t\tipa_debug("%s: IPA UC OFFLOAD NOT ENABLED",
\t\t\t\t  net_dev->name);
\t\t\treturn QDF_STATUS_SUCCESS;
\t\t}

\t\tqdf_mutex_acquire(&ipa_ctx->event_lock);
\t\tif (!ipa_ctx->sap_num_connected_sta) {
\t\t\tqdf_mutex_release(&ipa_ctx->event_lock);
\t\t\tipa_debug("%s: Evt: %d, Client already disconnected",
\t\t\t\t  net_dev->name,
\t\t\t\t  QDF_IPA_MSG_META_MSG_TYPE(&meta));

\t\t\treturn QDF_STATUS_SUCCESS;
\t\t}
\t\tif (!wlan_ipa_uc_find_add_assoc_sta(ipa_ctx, false,
\t\t\t\t\t\t    mac_addr)) {
\t\t\tqdf_mutex_release(&ipa_ctx->event_lock);
\t\t\tipa_debug("%s: STA NOT found, not valid: "
\t\t\t\tQDF_MAC_ADDR_FMT,
\t\t\t\tnet_dev->name, QDF_MAC_ADDR_REF(mac_addr));""",
            ),
            (
                """\t\tif (status == QDF_STATUS_SUCCESS) {
\t\t\t/* Setup IPA system pipes */
\t\t\tif (wlan_ipa_uc_sta_is_enabled(ipa_ctx->config)) {
\t\t\t\tret = wlan_ipa_setup_sys_pipe(ipa_ctx);
\t\t\t\tif (ret)
\t\t\t\t\tgoto ipa_wdi_destroy;

\t\t\t\tqdf_create_work(0, &ipa_ctx->mcc_work,
\t\t\t\t\t\twlan_ipa_mcc_work_handler,
\t\t\t\t\t\tipa_ctx);
\t\t\t}
\t\t} else if (status == QDF_STATUS_E_BUSY) {
\t\t\tret = wlan_ipa_uc_send_wdi_control_msg(false);
\t\t\tif (ret) {
\t\t\t\tipa_err("IPA WDI msg send failed: ret=%d", ret);
\t\t\t\tgoto ipa_wdi_destroy;
\t\t\t}
\t\t}""",
                """\t\tif (status == QDF_STATUS_SUCCESS) {
\t\t\t/* Setup IPA system pipes */
\t\t\tif (wlan_ipa_uc_sta_is_enabled(ipa_ctx->config)) {
\t\t\t\tret = wlan_ipa_setup_sys_pipe(ipa_ctx);
\t\t\t\tif (ret) {
\t\t\t\t\twlan_ipa_wdi_cleanup();
\t\t\t\t\tgoto ipa_wdi_destroy;
\t\t\t\t}

\t\t\t\tqdf_create_work(0, &ipa_ctx->mcc_work,
\t\t\t\t\t\twlan_ipa_mcc_work_handler,
\t\t\t\t\t\tipa_ctx);
\t\t\t}
\t\t} else if (status == QDF_STATUS_E_BUSY) {
\t\t\tret = wlan_ipa_uc_send_wdi_control_msg(false);
\t\t\tif (ret) {
\t\t\t\tipa_err("IPA WDI msg send failed: ret=%d", ret);
\t\t\t\twlan_ipa_wdi_cleanup();
\t\t\t\tgoto ipa_wdi_destroy;
\t\t\t}
\t\t}""",
            ),
            (
                """\tif (wlan_ipa_uc_is_enabled(ipa_ctx->config)) {
\t\twlan_ipa_wdi_cleanup();
\t\tqdf_mutex_destroy(&ipa_ctx->event_lock);
\t\tqdf_mutex_destroy(&ipa_ctx->ipa_lock);
\t\tqdf_list_destroy(&ipa_ctx->pending_event);

\t}""",
                """\tif (wlan_ipa_uc_is_enabled(ipa_ctx->config))
\t\twlan_ipa_wdi_cleanup();

\tqdf_event_destroy(&ipa_ctx->ipa_resource_comp);
\tqdf_mutex_destroy(&ipa_ctx->event_lock);
\tqdf_mutex_destroy(&ipa_ctx->ipa_lock);
\tqdf_list_destroy(&ipa_ctx->pending_event);""",
            ),
            (
                """\t\tipa_ctx->activated_fw_pipe--;
\t\tif (!ipa_ctx->activated_fw_pipe) {""",
                """\t\tif (ipa_ctx->activated_fw_pipe)
\t\t\tipa_ctx->activated_fw_pipe--;
\t\tif (!ipa_ctx->activated_fw_pipe) {""",
            ),
            (
                """\tmsg = uc_op_work->msg;
\tuc_op_work->msg = NULL;
\tipa_debug("posted msg %d", msg->op_code);""",
                """\tif (!uc_op_work)
\t\treturn;
\tmsg = uc_op_work->msg;
\tuc_op_work->msg = NULL;
\tif (!msg)
\t\treturn;
\tipa_debug("posted msg %d", msg->op_code);""",
            ),
            (
                """\tif (!ipa_ctx)
\t\tgoto end;

\tmsg = (struct op_msg_type *)op_msg;""",
                """\tif (!ipa_ctx || !op_msg)
\t\tgoto end;

\tmsg = (struct op_msg_type *)op_msg;""",
            ),
            (
                """\t\t/* Setup the Tx buffer SMMU mapings */
\t\tstatus = cdp_ipa_tx_buf_smmu_mapping(ipa_ctx->dp_soc,
\t\t\t\t\t\t     ipa_ctx->dp_pdev_id);
\t\tif (status) {
\t\t\tipa_err("Failure to map Tx buffers for IPA(status=%d)",
\t\t\t\tstatus);
\t\t\treturn status;
\t\t}""",
                """\t\t/* Setup the Tx buffer SMMU mapings */
\t\tstatus = cdp_ipa_tx_buf_smmu_mapping(ipa_ctx->dp_soc,
\t\t\t\t\t\t     ipa_ctx->dp_pdev_id);
\t\tif (status) {
\t\t\tipa_err("Failure to map Tx buffers for IPA(status=%d)",
\t\t\t\tstatus);
\t\t\tqdf_ipa_wdi_disconn_pipes();
\t\t\tif (wlan_ipa_uc_sta_is_enabled(ipa_ctx->config)) {
\t\t\t\tqdf_cancel_work(&ipa_ctx->mcc_work);
\t\t\t\twlan_ipa_teardown_sys_pipe(ipa_ctx);
\t\t\t}
\t\t\tipa_ctx->uc_loaded = false;
\t\t\tgoto fail_return;
\t\t}""",
            ),
        ],
    )

    # 12. components/ipa/core/src/wlan_ipa_main.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/ipa/core/src/wlan_ipa_main.c",
        "COS17_R7_W6_IPA_MAIN_FIX",
        "wlan_ipa_main.c: check NULL ipa_obj in ipa_is_tx_pending",
        [
            (
                """\tipa_obj = ipa_pdev_get_priv_obj(pdev);

\treturn wlan_ipa_is_tx_pending(ipa_obj);""",
                """\t/* COS17_R7_W6_IPA_MAIN_FIX */
\tipa_obj = ipa_pdev_get_priv_obj(pdev);
\tif (!ipa_obj) {
\t\tipa_err("IPA object is NULL");
\t\treturn false;
\t}

\treturn wlan_ipa_is_tx_pending(ipa_obj);""",
            ),
        ],
    )

    # 13. components/ipa/core/src/wlan_ipa_stats.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/ipa/core/src/wlan_ipa_stats.c",
        "COS17_R7_W6_IPA_STATS_FIX",
        "wlan_ipa_stats.c: destroy rt_debug_lock after stopping timers, guard session_id/pending_event lock, check NULL meter cb args",
        [
            (
                """void wlan_ipa_uc_rt_debug_deinit(struct wlan_ipa_priv *ipa_ctx)
{
\tqdf_mutex_destroy(&ipa_ctx->rt_debug_lock);

\tif (!wlan_ipa_is_rt_debugging_enabled(ipa_ctx->config)) {
\t\tipa_debug("IPA RT debug is not enabled");
\t\treturn;
\t}

\tif (QDF_TIMER_STATE_STOPPED !=
\t\tqdf_mc_timer_get_current_state(&ipa_ctx->rt_debug_fill_timer)) {
\t\tqdf_mc_timer_stop(&ipa_ctx->rt_debug_fill_timer);
\t}
\tqdf_mc_timer_destroy(&ipa_ctx->rt_debug_fill_timer);

\tif (QDF_TIMER_STATE_STOPPED !=
\t\tqdf_mc_timer_get_current_state(&ipa_ctx->rt_debug_timer)) {
\t\tqdf_mc_timer_stop(&ipa_ctx->rt_debug_timer);
\t}
\tqdf_mc_timer_destroy(&ipa_ctx->rt_debug_timer);
}""",
                """void wlan_ipa_uc_rt_debug_deinit(struct wlan_ipa_priv *ipa_ctx)
{
\t/* COS17_R7_W6_IPA_STATS_FIX */
\tif (!wlan_ipa_is_rt_debugging_enabled(ipa_ctx->config)) {
\t\tipa_debug("IPA RT debug is not enabled");
\t\tqdf_mutex_destroy(&ipa_ctx->rt_debug_lock);
\t\treturn;
\t}

\tif (QDF_TIMER_STATE_STOPPED !=
\t\tqdf_mc_timer_get_current_state(&ipa_ctx->rt_debug_fill_timer)) {
\t\tqdf_mc_timer_stop(&ipa_ctx->rt_debug_fill_timer);
\t}
\tqdf_mc_timer_destroy(&ipa_ctx->rt_debug_fill_timer);

\tif (QDF_TIMER_STATE_STOPPED !=
\t\tqdf_mc_timer_get_current_state(&ipa_ctx->rt_debug_timer)) {
\t\tqdf_mc_timer_stop(&ipa_ctx->rt_debug_timer);
\t}
\tqdf_mc_timer_destroy(&ipa_ctx->rt_debug_timer);
\tqdf_mutex_destroy(&ipa_ctx->rt_debug_lock);
}""",
            ),
            (
                """\tfor (i = 0; i < WLAN_IPA_MAX_IFACE; i++) {
\t\tiface_context = &ipa_ctx->iface_context[i];

\t\tif (iface_context->session_id == WLAN_IPA_MAX_SESSION)
\t\t\tcontinue;

\t\tipa_info("\\nIFACE[%d]: mode:%d, offload:%d",
\t\t\t i, iface_context->device_mode,
\t\t\t ipa_ctx->vdev_offload_enabled[iface_context->
\t\t\t\t\t\t       session_id]);
\t}

\tfor (i = 0; i < QDF_IPA_WLAN_EVENT_MAX; i++)
\t\tipa_info("\\nEVENT[%d]=%d",
\t\t\t i, ipa_ctx->stats.event[i]);

\ti = 0;
\tqdf_list_peek_front(&ipa_ctx->pending_event,
\t\t\t(qdf_list_node_t **)&event);
\twhile (event) {
\t\tipa_info("PENDING EVENT[%d]: EVT:%s, MAC:"QDF_MAC_ADDR_FMT,
\t\t\t i, wlan_ipa_wlan_event_to_str(event->type),
\t\t\t QDF_MAC_ADDR_REF(event->mac_addr));

\t\tqdf_list_peek_next(&ipa_ctx->pending_event,
\t\t\t\t   (qdf_list_node_t *)event,
\t\t\t\t   (qdf_list_node_t **)&next);
\t\tevent = next;
\t\tnext = NULL;
\t\ti++;
\t}""",
                """\tfor (i = 0; i < WLAN_IPA_MAX_IFACE; i++) {
\t\tiface_context = &ipa_ctx->iface_context[i];

\t\tif (iface_context->session_id >= WLAN_IPA_MAX_SESSION)
\t\t\tcontinue;

\t\tipa_info("\\nIFACE[%d]: mode:%d, offload:%d",
\t\t\t i, iface_context->device_mode,
\t\t\t ipa_ctx->vdev_offload_enabled[iface_context->
\t\t\t\t\t\t       session_id]);
\t}

\tfor (i = 0; i < QDF_IPA_WLAN_EVENT_MAX; i++)
\t\tipa_info("\\nEVENT[%d]=%d",
\t\t\t i, ipa_ctx->stats.event[i]);

\ti = 0;
\tqdf_mutex_acquire(&ipa_ctx->ipa_lock);
\tqdf_list_peek_front(&ipa_ctx->pending_event,
\t\t\t(qdf_list_node_t **)&event);
\twhile (event) {
\t\tipa_info("PENDING EVENT[%d]: EVT:%s, MAC:"QDF_MAC_ADDR_FMT,
\t\t\t i, wlan_ipa_wlan_event_to_str(event->type),
\t\t\t QDF_MAC_ADDR_REF(event->mac_addr));

\t\tqdf_list_peek_next(&ipa_ctx->pending_event,
\t\t\t\t   (qdf_list_node_t *)event,
\t\t\t\t   (qdf_list_node_t **)&next);
\t\tevent = next;
\t\tnext = NULL;
\t\ti++;
\t}
\tqdf_mutex_release(&ipa_ctx->ipa_lock);""",
            ),
            (
                """\tif (evt != IPA_INFORM_WLAN_BW)
\t\treturn;

\tbw_info = data;""",
                """\tif (evt != IPA_INFORM_WLAN_BW || !ipa_ctx || !data)
\t\treturn;

\tbw_info = data;""",
            ),
        ],
    )

    # 14. components/ipa/dispatcher/src/wlan_ipa_obj_mgmt_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/ipa/dispatcher/src/wlan_ipa_obj_mgmt_api.c",
        "COS17_R7_W6_IPA_OBJ_MGMT_FIX",
        "wlan_ipa_obj_mgmt_api.c: set g_ipa_is_ready after ipa_obj_setup succeeds and clean up mutex/handlers in ipa_deinit",
        [
            (
                """\tg_ipa_is_ready = true;
\tipa_info("IPA ready callback invoked: ipa_register_ready_cb");
\tstatus = ipa_obj_setup(ipa_obj);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tipa_err("Failed to setup ipa component");
\t\twlan_objmgr_pdev_component_obj_detach(pdev,
\t\t\t\t\t\t      WLAN_UMAC_COMP_IPA,
\t\t\t\t\t\t      ipa_obj);
\t\tqdf_mem_free(ipa_obj);
\t\tgoto out;
\t}
\tif (ucfg_ipa_uc_ol_init(pdev, qdf_dev)) {""",
                """\t/* COS17_R7_W6_IPA_OBJ_MGMT_FIX */
\tipa_info("IPA ready callback invoked: ipa_register_ready_cb");
\tstatus = ipa_obj_setup(ipa_obj);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tipa_err("Failed to setup ipa component");
\t\twlan_objmgr_pdev_component_obj_detach(pdev,
\t\t\t\t\t\t      WLAN_UMAC_COMP_IPA,
\t\t\t\t\t\t      ipa_obj);
\t\tqdf_mem_free(ipa_obj);
\t\tgoto out;
\t}
\tg_ipa_is_ready = true;
\tif (ucfg_ipa_uc_ol_init(pdev, qdf_dev)) {""",
            ),
            (
                """\tif (!ipa_is_hw_support()) {
\t\tipa_info("ipa hw is not present");
\t\treturn status;
\t}

\tif (!ipa_config_is_enabled()) {
\t\tipa_info("ipa is disabled");
\t\treturn status;
\t}

\tqdf_mutex_destroy(&g_init_deinit_lock);""",
                """\tif (!ipa_is_hw_support()) {
\t\tipa_info("ipa hw is not present");
\t\treturn status;
\t}

\tqdf_mutex_destroy(&g_init_deinit_lock);""",
            ),
        ],
    )

    # 15. components/ipa/dispatcher/src/wlan_ipa_tgt_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/ipa/dispatcher/src/wlan_ipa_tgt_api.c",
        "COS17_R7_W6_IPA_TGT_API_FIX",
        "wlan_ipa_tgt_api.c: check ipa_obj and psoc before calling ipa_tx_op",
        [
            (
                """\tipa_obj = ipa_pdev_get_priv_obj(pdev);
\tpsoc = wlan_pdev_get_psoc(pdev);

\tif (ipa_obj->ipa_tx_op)
\t\tstatus = ipa_obj->ipa_tx_op(psoc, req);""",
                """\t/* COS17_R7_W6_IPA_TGT_API_FIX */
\tipa_obj = ipa_pdev_get_priv_obj(pdev);
\tpsoc = wlan_pdev_get_psoc(pdev);

\tif (ipa_obj && psoc && ipa_obj->ipa_tx_op)
\t\tstatus = ipa_obj->ipa_tx_op(psoc, req);""",
            ),
        ],
    )

    # 16. components/mlme/core/src/wlan_mlme_main.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/mlme/core/src/wlan_mlme_main.c",
        "COS17_R7_W6_MLME_MAIN_FIX",
        "wlan_mlme_main.c: fix vdev/peer_priv UAF, ACS string copy/NULL checks, RRM len init, and fw_scan_channels bounds",
        [
            (
                """bool mlme_is_roam_invoke_in_progress(struct wlan_objmgr_psoc *psoc,
\t\t\t\t     uint8_t vdev_id)
{
\tstruct mlme_roam_after_data_stall *vdev_roam_params;
\tstruct wlan_objmgr_vdev *vdev;

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, vdev_id,
\t\t\t\t\t\t    WLAN_MLME_NB_ID);
\tif (!vdev)
\t\treturn false;

\tvdev_roam_params = mlme_get_roam_invoke_params(vdev);
\tif (!vdev_roam_params) {
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_MLME_NB_ID);
\t\treturn false;
\t}

\twlan_objmgr_vdev_release_ref(vdev, WLAN_MLME_NB_ID);

\treturn vdev_roam_params->roam_invoke_in_progress;
}""",
                """/* COS17_R7_W6_MLME_MAIN_FIX */
bool mlme_is_roam_invoke_in_progress(struct wlan_objmgr_psoc *psoc,
\t\t\t\t     uint8_t vdev_id)
{
\tstruct mlme_roam_after_data_stall *vdev_roam_params;
\tstruct wlan_objmgr_vdev *vdev;
\tbool roam_invoke_in_progress;

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, vdev_id,
\t\t\t\t\t\t    WLAN_MLME_NB_ID);
\tif (!vdev)
\t\treturn false;

\tvdev_roam_params = mlme_get_roam_invoke_params(vdev);
\tif (!vdev_roam_params) {
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_MLME_NB_ID);
\t\treturn false;
\t}

\troam_invoke_in_progress = vdev_roam_params->roam_invoke_in_progress;
\twlan_objmgr_vdev_release_ref(vdev, WLAN_MLME_NB_ID);

\treturn roam_invoke_in_progress;
}""",
            ),
            (
                """\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tmlme_legacy_err("unable to attach peer_priv obj to peer obj");
\t\tqdf_mem_free(peer_priv);
\t}""",
                """\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tmlme_legacy_err("unable to attach peer_priv obj to peer obj");
\t\tqdf_mem_free(peer_priv);
\t\treturn status;
\t}""",
            ),
            (
                """\tchar *acs_weight, *str1, *str2 = NULL, *acs_weight_temp, is_range = '-';
\tint freq1, freq2, normalize_factor;
\tuint8_t num_acs_weight = 0, num_acs_weight_range = 0, index = 0;
\tstruct acs_weight *weight_list = acs->normalize_weight_chan;
\tstruct acs_weight_range *range_list = acs->normalize_weight_range;

\tif (!qdf_str_len(cfg_get(psoc, CFG_NORMALIZE_ACS_WEIGHT)))
\t\treturn;

\tacs_weight = qdf_mem_malloc(ACS_WEIGHT_MAX_STR_LEN);
\tif (!acs_weight)
\t\treturn;

\tqdf_mem_copy(acs_weight, cfg_get(psoc, CFG_NORMALIZE_ACS_WEIGHT),
\t\t     ACS_WEIGHT_MAX_STR_LEN);
\tacs_weight_temp = acs_weight;

\twhile(acs_weight_temp) {
\t\tstr1 = strsep(&acs_weight_temp, ",");
\t\tif (!str1)
\t\t\tgoto end;
\t\tfreq1 = 0;
\t\tfreq2 = 0;
\t\tif (strchr(str1, is_range)) {
\t\t\tstr2 = strsep(&str1, "-");
\t\t\tsscanf(str2, "%d", &freq1);
\t\t\tsscanf(str1, "%d", &freq2);""",
                """\tchar *acs_weight, *str1, *str2 = NULL, *acs_weight_temp, is_range = '-';
\tint freq1, freq2, normalize_factor = 0;
\tuint8_t num_acs_weight = 0, num_acs_weight_range = 0, index = 0;
\tstruct acs_weight *weight_list = acs->normalize_weight_chan;
\tstruct acs_weight_range *range_list = acs->normalize_weight_range;

\tif (!qdf_str_len(cfg_get(psoc, CFG_NORMALIZE_ACS_WEIGHT)))
\t\treturn;

\tacs_weight = qdf_mem_malloc(ACS_WEIGHT_MAX_STR_LEN);
\tif (!acs_weight)
\t\treturn;

\tqdf_str_lcopy(acs_weight, cfg_get(psoc, CFG_NORMALIZE_ACS_WEIGHT),
\t\t      ACS_WEIGHT_MAX_STR_LEN);
\tacs_weight_temp = acs_weight;

\twhile(acs_weight_temp) {
\t\tstr1 = strsep(&acs_weight_temp, ",");
\t\tif (!str1)
\t\t\tgoto end;
\t\tfreq1 = 0;
\t\tfreq2 = 0;
\t\tif (strchr(str1, is_range)) {
\t\t\tstr2 = strsep(&str1, "-");
\t\t\tif (!str2 || !str1 || !range_list)
\t\t\t\tgoto end;
\t\t\tsscanf(str2, "%d", &freq1);
\t\t\tsscanf(str1, "%d", &freq2);""",
            ),
            (
                """static void mlme_init_fe_rrm_in_cfg(struct wlan_objmgr_psoc *psoc,
\t\t\t\t    struct wlan_mlme_fe_rrm *rrm_config)
{
\tqdf_size_t len;""",
                """static void mlme_init_fe_rrm_in_cfg(struct wlan_objmgr_psoc *psoc,
\t\t\t\t    struct wlan_mlme_fe_rrm *rrm_config)
{
\tqdf_size_t len = 0;""",
            ),
            (
                """\tlfr = &mlme_obj->cfg.lfr;
\tqdf_mem_zero(&lfr->saved_freq_list, sizeof(lfr->saved_freq_list));
\tlfr->saved_freq_list.num_channels = chan_list->numChan;
\tfor (i = 0; i < chan_list->numChan; i++)
\t\tlfr->saved_freq_list.freq[i] = chan_list->chanParam[i].freq;

\tmlme_legacy_debug("ROAM: save %d channels",
\t\t\t  chan_list->numChan);

\treturn QDF_STATUS_SUCCESS;
}

QDF_STATUS mlme_get_fw_scan_channels(struct wlan_objmgr_psoc *psoc,
\t\t\t\t     uint32_t *freq_list,
\t\t\t\t     uint8_t *saved_num_chan)
{
\tstruct wlan_mlme_psoc_ext_obj *mlme_obj;
\tstruct wlan_mlme_lfr_cfg *lfr;
\tuint16_t i;

\tif (!freq_list) {
\t\tmlme_legacy_err("ROAM: Freq list is NULL");
\t\t*saved_num_chan = 0;
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tmlme_obj = mlme_get_psoc_ext_obj(psoc);
\tif (!mlme_obj) {
\t\tmlme_legacy_err("Failed to get MLME Obj");
\t\t*saved_num_chan = 0;
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tlfr = &mlme_obj->cfg.lfr;
\t*saved_num_chan = lfr->saved_freq_list.num_channels;

\tfor (i = 0; i < lfr->saved_freq_list.num_channels; i++)
\t\tfreq_list[i] = lfr->saved_freq_list.freq[i];""",
                """\tif (!chan_list)
\t\treturn QDF_STATUS_E_INVAL;

\tlfr = &mlme_obj->cfg.lfr;
\tqdf_mem_zero(&lfr->saved_freq_list, sizeof(lfr->saved_freq_list));
\tlfr->saved_freq_list.num_channels =
\t\tchan_list->numChan > QDF_ARRAY_SIZE(lfr->saved_freq_list.freq) ?
\t\tQDF_ARRAY_SIZE(lfr->saved_freq_list.freq) : chan_list->numChan;
\tfor (i = 0; i < lfr->saved_freq_list.num_channels; i++)
\t\tlfr->saved_freq_list.freq[i] = chan_list->chanParam[i].freq;

\tmlme_legacy_debug("ROAM: save %d channels",
\t\t\t  lfr->saved_freq_list.num_channels);

\treturn QDF_STATUS_SUCCESS;
}

QDF_STATUS mlme_get_fw_scan_channels(struct wlan_objmgr_psoc *psoc,
\t\t\t\t     uint32_t *freq_list,
\t\t\t\t     uint8_t *saved_num_chan)
{
\tstruct wlan_mlme_psoc_ext_obj *mlme_obj;
\tstruct wlan_mlme_lfr_cfg *lfr;
\tuint16_t i;

\tif (!saved_num_chan)
\t\treturn QDF_STATUS_E_INVAL;

\tif (!freq_list) {
\t\tmlme_legacy_err("ROAM: Freq list is NULL");
\t\t*saved_num_chan = 0;
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tmlme_obj = mlme_get_psoc_ext_obj(psoc);
\tif (!mlme_obj) {
\t\tmlme_legacy_err("Failed to get MLME Obj");
\t\t*saved_num_chan = 0;
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tlfr = &mlme_obj->cfg.lfr;
\t*saved_num_chan =
\t\tlfr->saved_freq_list.num_channels >
\t\tQDF_ARRAY_SIZE(lfr->saved_freq_list.freq) ?
\t\tQDF_ARRAY_SIZE(lfr->saved_freq_list.freq) :
\t\tlfr->saved_freq_list.num_channels;

\tfor (i = 0; i < *saved_num_chan; i++)
\t\tfreq_list[i] = lfr->saved_freq_list.freq[i];""",
            ),
        ],
    )

    # 17. components/mlme/core/src/wlan_mlme_twt_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/mlme/core/src/wlan_mlme_twt_api.c",
        "COS17_R7_W6_MLME_TWT_API_FIX",
        "wlan_mlme_twt_api.c: read peer TWT state/capability before releasing peer ref and bound session_info loop",
        [
            (
                """enum wlan_twt_session_state
mlme_get_twt_session_state(struct wlan_objmgr_psoc *psoc,
\t\t\t   struct qdf_mac_addr *peer_mac, uint8_t dialog_id)
{
\tstruct wlan_objmgr_peer *peer;
\tstruct peer_mlme_priv_obj *peer_priv;
\tuint8_t i;

\tpeer = wlan_objmgr_get_peer_by_mac(psoc, peer_mac->bytes,
\t\t\t\t\t   WLAN_MLME_NB_ID);
\tif (!peer) {
\t\tmlme_legacy_err("Peer object not found");
\t\treturn WLAN_TWT_SETUP_STATE_NOT_ESTABLISHED;
\t}

\tpeer_priv = wlan_objmgr_peer_get_comp_private_obj(peer,
\t\t\t\t\t\t\t  WLAN_UMAC_COMP_MLME);
\tif (!peer_priv) {
\t\twlan_objmgr_peer_release_ref(peer, WLAN_MLME_NB_ID);
\t\tmlme_legacy_err(" peer mlme object is NULL");
\t\treturn WLAN_TWT_SETUP_STATE_NOT_ESTABLISHED;
\t}

\tfor (i = 0; i < peer_priv->twt_ctx.num_twt_sessions; i++) {
\t\tif (peer_priv->twt_ctx.session_info[i].dialog_id == dialog_id &&
\t\t    dialog_id != WLAN_ALL_SESSIONS_DIALOG_ID) {
\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_MLME_NB_ID);
\t\t\treturn peer_priv->twt_ctx.session_info[i].state;
\t\t}
\t}

\twlan_objmgr_peer_release_ref(peer, WLAN_MLME_NB_ID);

\treturn WLAN_TWT_SETUP_STATE_NOT_ESTABLISHED;
}

uint8_t mlme_get_twt_peer_capabilities(struct wlan_objmgr_psoc *psoc,
\t\t\t\t       struct qdf_mac_addr *peer_mac)
{
\tstruct peer_mlme_priv_obj *peer_priv;
\tstruct wlan_objmgr_peer *peer;

\tpeer = wlan_objmgr_get_peer_by_mac(psoc, peer_mac->bytes,
\t\t\t\t\t   WLAN_MLME_NB_ID);
\tif (!peer) {
\t\tmlme_legacy_err("Peer object not found");
\t\treturn false;
\t}

\tpeer_priv = wlan_objmgr_peer_get_comp_private_obj(peer,
\t\t\t\t\t\t\t  WLAN_UMAC_COMP_MLME);
\twlan_objmgr_peer_release_ref(peer, WLAN_MLME_NB_ID);
\tif (!peer_priv) {
\t\tmlme_legacy_err("peer mlme object is NULL");
\t\treturn 0;
\t}

\treturn peer_priv->twt_ctx.peer_capability;
}""",
                """/* COS17_R7_W6_MLME_TWT_API_FIX */
enum wlan_twt_session_state
mlme_get_twt_session_state(struct wlan_objmgr_psoc *psoc,
\t\t\t   struct qdf_mac_addr *peer_mac, uint8_t dialog_id)
{
\tstruct wlan_objmgr_peer *peer;
\tstruct peer_mlme_priv_obj *peer_priv;
\tenum wlan_twt_session_state state;
\tuint8_t i;

\tpeer = wlan_objmgr_get_peer_by_mac(psoc, peer_mac->bytes,
\t\t\t\t\t   WLAN_MLME_NB_ID);
\tif (!peer) {
\t\tmlme_legacy_err("Peer object not found");
\t\treturn WLAN_TWT_SETUP_STATE_NOT_ESTABLISHED;
\t}

\tpeer_priv = wlan_objmgr_peer_get_comp_private_obj(peer,
\t\t\t\t\t\t\t  WLAN_UMAC_COMP_MLME);
\tif (!peer_priv) {
\t\twlan_objmgr_peer_release_ref(peer, WLAN_MLME_NB_ID);
\t\tmlme_legacy_err(" peer mlme object is NULL");
\t\treturn WLAN_TWT_SETUP_STATE_NOT_ESTABLISHED;
\t}

\tfor (i = 0; i < peer_priv->twt_ctx.num_twt_sessions &&
\t     i < QDF_ARRAY_SIZE(peer_priv->twt_ctx.session_info); i++) {
\t\tif (peer_priv->twt_ctx.session_info[i].dialog_id == dialog_id &&
\t\t    dialog_id != WLAN_ALL_SESSIONS_DIALOG_ID) {
\t\t\tstate = peer_priv->twt_ctx.session_info[i].state;
\t\t\twlan_objmgr_peer_release_ref(peer, WLAN_MLME_NB_ID);
\t\t\treturn state;
\t\t}
\t}

\twlan_objmgr_peer_release_ref(peer, WLAN_MLME_NB_ID);

\treturn WLAN_TWT_SETUP_STATE_NOT_ESTABLISHED;
}

uint8_t mlme_get_twt_peer_capabilities(struct wlan_objmgr_psoc *psoc,
\t\t\t\t       struct qdf_mac_addr *peer_mac)
{
\tstruct peer_mlme_priv_obj *peer_priv;
\tstruct wlan_objmgr_peer *peer;
\tuint8_t caps;

\tpeer = wlan_objmgr_get_peer_by_mac(psoc, peer_mac->bytes,
\t\t\t\t\t   WLAN_MLME_NB_ID);
\tif (!peer) {
\t\tmlme_legacy_err("Peer object not found");
\t\treturn 0;
\t}

\tpeer_priv = wlan_objmgr_peer_get_comp_private_obj(peer,
\t\t\t\t\t\t\t  WLAN_UMAC_COMP_MLME);
\tif (!peer_priv) {
\t\twlan_objmgr_peer_release_ref(peer, WLAN_MLME_NB_ID);
\t\tmlme_legacy_err("peer mlme object is NULL");
\t\treturn 0;
\t}

\tcaps = peer_priv->twt_ctx.peer_capability;
\twlan_objmgr_peer_release_ref(peer, WLAN_MLME_NB_ID);

\treturn caps;
}""",
            ),
        ],
    )

    # 18. components/mlme/core/src/wlan_mlme_vdev_mgr_interface.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/mlme/core/src/wlan_mlme_vdev_mgr_interface.c",
        "COS17_R7_W6_MLME_VDEV_MGR_FIX",
        "wlan_mlme_vdev_mgr_interface.c: clear ext_vdev_ptr after free and zero-init vdev_delete_response",
        [
            (
                """\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tmlme_err("Get vdev type failed; status:%d", status);
\t\tqdf_mem_free(vdev_mlme->ext_vdev_ptr);
\t\treturn status;
\t}

\tstatus = vdev_mgr_create_send(vdev_mlme);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tmlme_err("Failed to create vdev for vdev id %d",
\t\t\t wlan_vdev_get_id(vdev_mlme->vdev));
\t\tqdf_mem_free(vdev_mlme->ext_vdev_ptr);
\t\treturn status;
\t}""",
                """\t/* COS17_R7_W6_MLME_VDEV_MGR_FIX */
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tmlme_err("Get vdev type failed; status:%d", status);
\t\tqdf_mem_free(vdev_mlme->ext_vdev_ptr);
\t\tvdev_mlme->ext_vdev_ptr = NULL;
\t\treturn status;
\t}

\tstatus = vdev_mgr_create_send(vdev_mlme);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tmlme_err("Failed to create vdev for vdev id %d",
\t\t\t wlan_vdev_get_id(vdev_mlme->vdev));
\t\tqdf_mem_free(vdev_mlme->ext_vdev_ptr);
\t\tvdev_mlme->ext_vdev_ptr = NULL;
\t\treturn status;
\t}""",
            ),
            (
                """\tQDF_STATUS status = QDF_STATUS_E_FAILURE;
\tstruct vdev_delete_response rsp;""",
                """\tQDF_STATUS status = QDF_STATUS_E_FAILURE;
\tstruct vdev_delete_response rsp = {0};""",
            ),
        ],
    )

    # 19. components/mlme/dispatcher/src/wlan_mlme_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/mlme/dispatcher/src/wlan_mlme_api.c",
        "COS17_R7_W6_MLME_API_FIX",
        "wlan_mlme_api.c: init dual_mac_feature, fix sizeof(*pmk) 1-byte zeroing bug, and clamp pmk_len",
        [
            (
                """\tbool as_enabled, enable_bt_chain_sep, enable2x2;
\tuint8_t dual_mac_feature;""",
                """\t/* COS17_R7_W6_MLME_API_FIX */
\tbool as_enabled, enable_bt_chain_sep, enable2x2;
\tuint8_t dual_mac_feature = 0;""",
            ),
            (
                """\tif (pmk_info->pmk_len) {
\t\tqdf_mem_copy(pmksa->pmk_info.pmk, pmk_info->pmk,
\t\t\t     pmk_info->pmk_len);
\t\tpmksa->pmk_info.pmk_len = pmk_info->pmk_len;
\t\treturn;
\t}

\tqdf_mem_zero(pmksa->pmk_info.pmk, sizeof(*pmksa->pmk_info.pmk));
\tpmksa->pmk_info.pmk_len = 0;""",
                """\tif (pmk_info->pmk_len) {
\t\tuint32_t copy_len = pmk_info->pmk_len > sizeof(pmksa->pmk_info.pmk) ?
\t\t\t\t    sizeof(pmksa->pmk_info.pmk) :
\t\t\t\t    pmk_info->pmk_len;

\t\tqdf_mem_copy(pmksa->pmk_info.pmk, pmk_info->pmk, copy_len);
\t\tpmksa->pmk_info.pmk_len = copy_len;
\t\treturn;
\t}

\tqdf_mem_zero(pmksa->pmk_info.pmk, sizeof(pmksa->pmk_info.pmk));
\tpmksa->pmk_info.pmk_len = 0;""",
            ),
            (
                """\t} else if (pmk_recv->pmk_len != sae_single_pmk->pmk_info.pmk_len) {
\t\tmlme_legacy_debug("Invalid pmk len");
\t\treturn;""",
                """\t} else if (pmk_recv->pmk_len != sae_single_pmk->pmk_info.pmk_len ||
\t\t   pmk_recv->pmk_len > sizeof(sae_single_pmk->pmk_info.pmk)) {
\t\tmlme_legacy_debug("Invalid pmk len");
\t\treturn;""",
            ),
        ],
    )

    # 20. components/mlme/dispatcher/src/wlan_mlme_ucfg_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/mlme/dispatcher/src/wlan_mlme_ucfg_api.c",
        "COS17_R7_W6_MLME_UCFG_API_FIX",
        "wlan_mlme_ucfg_api.c: rollback peer create handler, guard max_length underflow, latency_level bounds, and avoid_acs_freq_list clamp",
        [
            (
                """\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tmlme_legacy_err("peer destroy register notification failed");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\t/* COS17_R7_W6_MLME_UCFG_API_FIX */
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tmlme_legacy_err("peer destroy register notification failed");
\t\twlan_objmgr_unregister_peer_create_handler(
\t\t\tWLAN_UMAC_COMP_MLME,
\t\t\tmlme_peer_object_created_notification,
\t\t\tNULL);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            (
                """\tpwr_cfg_data = qdf_mem_malloc(max_length);
\tif (!pwr_cfg_data)
\t\treturn 0;""",
                """\tif (max_length < sizeof(tSirMacChanInfo))
\t\treturn 0;

\tpwr_cfg_data = qdf_mem_malloc(max_length);
\tif (!pwr_cfg_data)
\t\treturn 0;""",
            ),
            (
                """\tmlme_obj = mlme_get_psoc_ext_obj(psoc);
\tif (!mlme_obj) {
\t\tmlme_legacy_err("mlme obj null");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\t*value = mlme_obj->cfg.wlm_config.latency_host_flags[latency_level];""",
                """\tmlme_obj = mlme_get_psoc_ext_obj(psoc);
\tif (!mlme_obj) {
\t\tmlme_legacy_err("mlme obj null");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tif (latency_level >=
\t    QDF_ARRAY_SIZE(mlme_obj->cfg.wlm_config.latency_host_flags)) {
\t\tmlme_legacy_err("invalid latency_level %u", latency_level);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\t*value = mlme_obj->cfg.wlm_config.latency_host_flags[latency_level];""",
            ),
            (
                """\tstruct wlan_mlme_psoc_ext_obj *mlme_obj;
\tqdf_size_t avoid_acs_freq_list_num;

\tmlme_obj = mlme_get_psoc_ext_obj(psoc);
\tif (!mlme_obj) {
\t\tqdf_uint16_array_parse(
\t\t\t\tcfg_default(CFG_SAP_AVOID_ACS_FREQ_LIST),
\t\t\t\tfreq_list, CFG_VALID_CHANNEL_LIST_LEN,
\t\t\t\t&avoid_acs_freq_list_num);
\t\t*freq_list_num = avoid_acs_freq_list_num;

\t\tmlme_legacy_err("Failed to get MLME Obj");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\t*freq_list_num = mlme_obj->cfg.reg.avoid_acs_freq_list_num;
\tqdf_mem_copy(freq_list, mlme_obj->cfg.reg.avoid_acs_freq_list,
\t\t     *freq_list_num * sizeof(uint16_t));""",
                """\tstruct wlan_mlme_psoc_ext_obj *mlme_obj;
\tqdf_size_t avoid_acs_freq_list_num = 0;

\tmlme_obj = mlme_get_psoc_ext_obj(psoc);
\tif (!mlme_obj) {
\t\tqdf_uint16_array_parse(
\t\t\t\tcfg_default(CFG_SAP_AVOID_ACS_FREQ_LIST),
\t\t\t\tfreq_list, CFG_VALID_CHANNEL_LIST_LEN,
\t\t\t\t&avoid_acs_freq_list_num);
\t\tif (avoid_acs_freq_list_num > CFG_VALID_CHANNEL_LIST_LEN)
\t\t\tavoid_acs_freq_list_num = CFG_VALID_CHANNEL_LIST_LEN;
\t\t*freq_list_num = avoid_acs_freq_list_num;

\t\tmlme_legacy_err("Failed to get MLME Obj");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\t*freq_list_num = mlme_obj->cfg.reg.avoid_acs_freq_list_num >
\t\t\t CFG_VALID_CHANNEL_LIST_LEN ?
\t\t\t CFG_VALID_CHANNEL_LIST_LEN :
\t\t\t mlme_obj->cfg.reg.avoid_acs_freq_list_num;
\tqdf_mem_copy(freq_list, mlme_obj->cfg.reg.avoid_acs_freq_list,
\t\t     *freq_list_num * sizeof(uint16_t));""",
            ),
        ],
    )

    # 21. components/nan/core/src/nan_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/nan/core/src/nan_api.c",
        "COS17_R7_W6_NAN_API_FIX",
        "nan_api.c: check wlan_reg_get_6g_ap_master_chan_list status before reading stack chan_list",
        [
            (
                """\tstatus = wlan_reg_get_6g_ap_master_chan_list(pdev,
\t\t\t\t\t\t     REG_VERY_LOW_POWER_AP,
\t\t\t\t\t\t     chan_list);

\tfor (i = 0; i < NUM_6GHZ_CHANNELS; i++) {""",
                """\t/* COS17_R7_W6_NAN_API_FIX */
\tstatus = wlan_reg_get_6g_ap_master_chan_list(pdev,
\t\t\t\t\t\t     REG_VERY_LOW_POWER_AP,
\t\t\t\t\t\t     chan_list);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn false;

\tfor (i = 0; i < NUM_6GHZ_CHANNELS; i++) {""",
            ),
        ],
    )

    # 22. components/nan/core/src/nan_main.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/nan/core/src/nan_main.c",
        "COS17_R7_W6_NAN_MAIN_FIX",
        "nan_main.c: check nan_datapath_req_tx fn pointer, free bodyptr on serialization failure, guard NULL peer release",
        [
            (
                """\ttx_ops = &psoc_nan_obj->tx_ops;
\tif (!tx_ops) {
\t\tnan_alert("tx_ops is null");
\t\treturn;
\t}

\t/* send ndp_intiator_req/responder_req/end_req to FW */
\ttx_ops->nan_datapath_req_tx(in_req, req_type);""",
                """\t/* COS17_R7_W6_NAN_MAIN_FIX */
\ttx_ops = &psoc_nan_obj->tx_ops;
\tif (!tx_ops->nan_datapath_req_tx) {
\t\tnan_alert("nan_datapath_req_tx is null");
\t\treturn;
\t}

\t/* send ndp_intiator_req/responder_req/end_req to FW */
\ttx_ops->nan_datapath_req_tx(in_req, req_type);""",
            ),
            (
                """\tif (status != WLAN_SER_CMD_ACTIVE && status != WLAN_SER_CMD_PENDING) {
\t\tnan_err("unable to serialize command");
\t\twlan_objmgr_vdev_release_ref(cmd.vdev, WLAN_NAN_ID);
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """\tif (status != WLAN_SER_CMD_ACTIVE && status != WLAN_SER_CMD_PENDING) {
\t\tnan_err("unable to serialize command");
\t\twlan_objmgr_vdev_release_ref(cmd.vdev, WLAN_NAN_ID);
\t\tqdf_mem_free(msg->bodyptr);
\t\tmsg->bodyptr = NULL;
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            (
                """\tif (!peer && NDI_CONCURRENCY_SUPPORTED(psoc)) {
\t\tpolicy_mgr_decr_session_set_pcl(psoc, QDF_NDI_MODE,
\t\t\t\t\t\twlan_vdev_get_id(vdev));
\t\tvdev_nan_obj->ndp_init_done = false;
\t\treturn QDF_STATUS_SUCCESS;
\t}""",
                """\tif (!peer) {
\t\tif (NDI_CONCURRENCY_SUPPORTED(psoc)) {
\t\t\tpolicy_mgr_decr_session_set_pcl(psoc, QDF_NDI_MODE,
\t\t\t\t\t\t\twlan_vdev_get_id(vdev));
\t\t\tvdev_nan_obj->ndp_init_done = false;
\t\t}
\t\treturn QDF_STATUS_SUCCESS;
\t}""",
            ),
        ],
    )

    # 23. components/nan/dispatcher/src/nan_ucfg_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/nan/dispatcher/src/nan_ucfg_api.c",
        "COS17_R7_W6_NAN_UCFG_API_FIX",
        "nan_ucfg_api.c: fix mc_list bounds & double-unlock, discovery post-fail cleanup, ndi vdev refcount UAF/leak, and QDF_STATUS return",
        [
            (
                """inline void ucfg_nan_set_peer_mc_list(struct wlan_objmgr_vdev *vdev,
\t\t\t\t      struct qdf_mac_addr peer_mac_addr)
{
\tstruct nan_vdev_priv_obj *priv_obj = nan_get_vdev_priv_obj(vdev);
\tuint32_t max_ndp_sessions = 0;
\tstruct wlan_objmgr_psoc *psoc = wlan_vdev_get_psoc(vdev);
\tint i, list_idx = 0;

\tif (!priv_obj) {
\t\tnan_err("priv_obj is null");
\t\treturn;
\t}

\tif (!psoc) {
\t\tnan_err("psoc is null");
\t\treturn;
\t}

\tcfg_nan_get_ndp_max_sessions(psoc, &max_ndp_sessions);

\tqdf_spin_lock_bh(&priv_obj->lock);
\tfor (i = 0; i < max_ndp_sessions; i++) {
\t\tif (qdf_is_macaddr_zero(&priv_obj->peer_mc_addr_list[i])) {
\t\t\tlist_idx = i;
\t\t\tbreak;
\t\t}
\t}
\tif (list_idx == max_ndp_sessions) {
\t\tnan_err("Peer multicast address list is full");
\t\tqdf_spin_unlock_bh(&priv_obj->lock);
\t}
\t/* Derive peer multicast addr */
\tpeer_mac_addr.bytes[0] = 0x33;
\tpeer_mac_addr.bytes[1] = 0x33;
\tpeer_mac_addr.bytes[2] = 0xff;
\tpriv_obj->peer_mc_addr_list[list_idx] = peer_mac_addr;

\tqdf_spin_unlock_bh(&priv_obj->lock);

\tucfg_nan_update_mc_list(vdev);
}""",
                """/* COS17_R7_W6_NAN_UCFG_API_FIX */
inline void ucfg_nan_set_peer_mc_list(struct wlan_objmgr_vdev *vdev,
\t\t\t\t      struct qdf_mac_addr peer_mac_addr)
{
\tstruct nan_vdev_priv_obj *priv_obj = nan_get_vdev_priv_obj(vdev);
\tuint32_t max_ndp_sessions = 0;
\tstruct wlan_objmgr_psoc *psoc = wlan_vdev_get_psoc(vdev);
\tuint32_t i, list_idx;

\tif (!priv_obj) {
\t\tnan_err("priv_obj is null");
\t\treturn;
\t}

\tif (!psoc) {
\t\tnan_err("psoc is null");
\t\treturn;
\t}

\tcfg_nan_get_ndp_max_sessions(psoc, &max_ndp_sessions);
\tif (max_ndp_sessions > QDF_ARRAY_SIZE(priv_obj->peer_mc_addr_list))
\t\tmax_ndp_sessions = QDF_ARRAY_SIZE(priv_obj->peer_mc_addr_list);
\tlist_idx = max_ndp_sessions;

\tqdf_spin_lock_bh(&priv_obj->lock);
\tfor (i = 0; i < max_ndp_sessions; i++) {
\t\tif (qdf_is_macaddr_zero(&priv_obj->peer_mc_addr_list[i])) {
\t\t\tlist_idx = i;
\t\t\tbreak;
\t\t}
\t}
\tif (list_idx == max_ndp_sessions) {
\t\tnan_err("Peer multicast address list is full");
\t\tqdf_spin_unlock_bh(&priv_obj->lock);
\t\treturn;
\t}
\t/* Derive peer multicast addr */
\tpeer_mac_addr.bytes[0] = 0x33;
\tpeer_mac_addr.bytes[1] = 0x33;
\tpeer_mac_addr.bytes[2] = 0xff;
\tpriv_obj->peer_mc_addr_list[list_idx] = peer_mac_addr;

\tqdf_spin_unlock_bh(&priv_obj->lock);

\tucfg_nan_update_mc_list(vdev);
}""",
            ),
            (
                """\tstruct nan_vdev_priv_obj *priv_obj = nan_get_vdev_priv_obj(vdev);
\tint i;
\tuint32_t max_ndp_sessions = 0;
\tstruct qdf_mac_addr derived_peer_mc_addr;

\tif (!priv_obj) {
\t\tnan_err("priv_obj is null");
\t\treturn;
\t}

\t/* Derive peer multicast addr */
\tderived_peer_mc_addr = *peer_mac_addr;
\tderived_peer_mc_addr.bytes[0] = 0x33;
\tderived_peer_mc_addr.bytes[1] = 0x33;
\tderived_peer_mc_addr.bytes[2] = 0xff;
\tqdf_spin_lock_bh(&priv_obj->lock);
\tcfg_nan_get_ndp_max_sessions(psoc, &max_ndp_sessions);
\tfor (i = 0; i < max_ndp_sessions; i++) {""",
                """\tstruct nan_vdev_priv_obj *priv_obj = nan_get_vdev_priv_obj(vdev);
\tuint32_t i;
\tuint32_t max_ndp_sessions = 0;
\tstruct qdf_mac_addr derived_peer_mc_addr;

\tif (!priv_obj || !peer_mac_addr) {
\t\tnan_err("priv_obj or peer_mac_addr is null");
\t\treturn;
\t}

\t/* Derive peer multicast addr */
\tderived_peer_mc_addr = *peer_mac_addr;
\tderived_peer_mc_addr.bytes[0] = 0x33;
\tderived_peer_mc_addr.bytes[1] = 0x33;
\tderived_peer_mc_addr.bytes[2] = 0xff;
\tqdf_spin_lock_bh(&priv_obj->lock);
\tcfg_nan_get_ndp_max_sessions(psoc, &max_ndp_sessions);
\tif (max_ndp_sessions > QDF_ARRAY_SIZE(priv_obj->peer_mc_addr_list))
\t\tmax_ndp_sessions = QDF_ARRAY_SIZE(priv_obj->peer_mc_addr_list);
\tfor (i = 0; i < max_ndp_sessions; i++) {""",
            ),
            (
                """\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tnan_err("failed to post msg to NAN component, status: %d",
\t\t\tstatus);
\t\tnan_discovery_flush_callback(&msg);
\t}""",
                """\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tnan_err("failed to post msg to NAN component, status: %d",
\t\t\tstatus);
\t\tif (req_type == NAN_ENABLE_REQ) {
\t\t\tnan_set_discovery_state(psoc, NAN_DISC_DISABLED);
\t\t\tif (ucfg_is_nan_dbs_supported(psoc))
\t\t\t\tpolicy_mgr_check_n_start_opportunistic_timer(psoc);
\t\t\tucfg_tdls_notify_connect_failure(psoc);
\t\t} else if (req_type == NAN_DISABLE_REQ) {
\t\t\tnan_disable_cleanup(psoc);
\t\t\tpsoc_priv->is_explicit_disable = false;
\t\t}
\t\tif (req_type != NAN_GENERIC_REQ) {
\t\t\tpsoc_priv->nan_disc_request_ctx = NULL;
\t\t\tosif_request_put(request);
\t\t}
\t\tnan_discovery_flush_callback(&msg);
\t\treturn status;
\t}""",
            ),
            (
                """\treq.vdev = ndi_vdev;
\tstatus = ucfg_nan_req_processor(NULL, &req, NDP_END_ALL);

\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tnan_err("Unable to disable NDP's on NDI");
\t\twlan_objmgr_vdev_release_ref(ndi_vdev, WLAN_NAN_ID);
\t\tgoto cleanup;
\t}""",
                """\tstatus = wlan_objmgr_vdev_try_get_ref(ndi_vdev, WLAN_NAN_ID);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tnan_err("Unable to obtain vdev ref for NDP_END_ALL");
\t\tgoto cleanup;
\t}

\treq.vdev = ndi_vdev;
\tstatus = ucfg_nan_req_processor(NULL, &req, NDP_END_ALL);

\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tnan_err("Unable to disable NDP's on NDI");
\t\twlan_objmgr_vdev_release_ref(ndi_vdev, WLAN_NAN_ID);
\t\tgoto cleanup;
\t}""",
            ),
            (
                """\tif (request)
\t\tosif_request_put(request);

\treturn status;
}""",
                """\tif (request)
\t\tosif_request_put(request);

\twlan_objmgr_vdev_release_ref(ndi_vdev, WLAN_NAN_ID);

\treturn status;
}""",
            ),
            (
                """\tnan_req = qdf_mem_malloc(sizeof(*nan_req) + data_len);
\tif (!nan_req)
\t\treturn -ENOMEM;""",
                """\tnan_req = qdf_mem_malloc(sizeof(*nan_req) + data_len);
\tif (!nan_req)
\t\treturn QDF_STATUS_E_NOMEM;""",
            ),
        ],
    )

    # 24. components/p2p/core/src/wlan_p2p_main.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/p2p/core/src/wlan_p2p_main.c",
        "COS17_R7_W6_P2P_MAIN_FIX",
        "wlan_p2p_main.c: guard non_p2p_peer_count underflow, unregister peer handlers, remove IDR on flush, fix P2P IE attr loop bounds, check NULL in p2p_process_noa",
        [
            (
                """\tif ((peer_type == WLAN_PEER_STA) && (mode == QDF_P2P_GO_MODE)) {

\t\tp2p_vdev_obj->non_p2p_peer_count--;""",
                """\t/* COS17_R7_W6_P2P_MAIN_FIX */
\tif ((peer_type == WLAN_PEER_STA) && (mode == QDF_P2P_GO_MODE)) {

\t\tif (p2p_vdev_obj->non_p2p_peer_count)
\t\t\tp2p_vdev_obj->non_p2p_peer_count--;""",
            ),
            (
                """QDF_STATUS p2p_component_deinit(void)
{
\tQDF_STATUS status;
\tQDF_STATUS ret_status = QDF_STATUS_SUCCESS;

\tstatus = wlan_objmgr_unregister_vdev_create_handler(""",
                """QDF_STATUS p2p_component_deinit(void)
{
\tQDF_STATUS status;
\tQDF_STATUS ret_status = QDF_STATUS_SUCCESS;

\tstatus = wlan_objmgr_unregister_peer_destroy_handler(
\t\t\t\tWLAN_UMAC_COMP_P2P,
\t\t\t\tp2p_peer_obj_destroy_notification,
\t\t\t\tNULL);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tp2p_err("Failed to unregister p2p peer delete handler, %d",
\t\t\tstatus);
\t\tret_status = status;
\t}

\tstatus = wlan_objmgr_unregister_peer_create_handler(
\t\t\t\tWLAN_UMAC_COMP_P2P,
\t\t\t\tp2p_peer_obj_create_notification,
\t\t\t\tNULL);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tp2p_err("Failed to unregister p2p peer create handler, %d",
\t\t\tstatus);
\t\tret_status = status;
\t}

\tstatus = wlan_objmgr_unregister_vdev_create_handler(""",
            ),
            (
                """QDF_STATUS p2p_msg_flush_callback(struct scheduler_msg *msg)
{
\tstruct tx_action_context *tx_action;

\tif (!msg || !(msg->bodyptr)) {
\t\tp2p_err("invalid msg");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tp2p_debug("flush msg, type:%d", msg->type);
\tswitch (msg->type) {
\tcase P2P_MGMT_TX:
\t\ttx_action = (struct tx_action_context *)msg->bodyptr;
\t\tqdf_mem_free(tx_action->buf);
\t\tqdf_mem_free(tx_action);
\t\tbreak;
\tdefault:
\t\tqdf_mem_free(msg->bodyptr);
\t\tbreak;
\t}""",
                """QDF_STATUS p2p_msg_flush_callback(struct scheduler_msg *msg)
{
\tstruct tx_action_context *tx_action;
\tstruct p2p_roc_context *roc_ctx;

\tif (!msg || !(msg->bodyptr)) {
\t\tp2p_err("invalid msg");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tp2p_debug("flush msg, type:%d", msg->type);
\tswitch (msg->type) {
\tcase P2P_MGMT_TX:
\t\ttx_action = (struct tx_action_context *)msg->bodyptr;
\t\tif (tx_action->p2p_soc_obj && tx_action->id)
\t\t\tqdf_idr_remove(&tx_action->p2p_soc_obj->p2p_idr,
\t\t\t\t       tx_action->id);
\t\tqdf_mem_free(tx_action->buf);
\t\tqdf_mem_free(tx_action);
\t\tbreak;
\tcase P2P_ROC_REQ:
\t\troc_ctx = (struct p2p_roc_context *)msg->bodyptr;
\t\tif (roc_ctx->p2p_soc_obj)
\t\t\tqdf_idr_remove(&roc_ctx->p2p_soc_obj->p2p_idr,
\t\t\t\t       roc_ctx->id);
\t\tqdf_mem_free(roc_ctx);
\t\tbreak;
\tdefault:
\t\tqdf_mem_free(msg->bodyptr);
\t\tbreak;
\t}""",
            ),
            (
                """\twhile (rem_len) {
\t\tattr = p2p_ie[0];
\t\tattr_len = LE_READ_2(&p2p_ie[1]);
\t\tif (attr_len > rem_len)  {
\t\t\tp2p_err("Invalid len %d for elem:%d", attr_len, attr);
\t\t\treturn false;
\t\t}""",
                """\twhile (rem_len >= 3) {
\t\tattr = p2p_ie[0];
\t\tattr_len = LE_READ_2(&p2p_ie[1]);
\t\tif (attr_len > rem_len - 3) {
\t\t\tp2p_err("Invalid len %d for elem:%d", attr_len, attr);
\t\t\treturn false;
\t\t}""",
            ),
            (
                """\tnoa_info = noa_event->noa_info;
\tp2p_soc_obj = noa_event->p2p_soc_obj;
\tpsoc = p2p_soc_obj->soc;""",
                """\tnoa_info = noa_event->noa_info;
\tp2p_soc_obj = noa_event->p2p_soc_obj;
\tif (!noa_info || !p2p_soc_obj || !p2p_soc_obj->soc) {
\t\tp2p_err("invalid noa_info or p2p_soc_obj");
\t\tqdf_mem_free(noa_info);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tpsoc = p2p_soc_obj->soc;""",
            ),
            (
                """\tp2p_vdev_obj = wlan_objmgr_vdev_get_comp_private_obj(vdev,
\t\t\tWLAN_UMAC_COMP_P2P);
\tif (!(p2p_vdev_obj->noa_info)) {""",
                """\tp2p_vdev_obj = wlan_objmgr_vdev_get_comp_private_obj(vdev,
\t\t\tWLAN_UMAC_COMP_P2P);
\tif (!p2p_vdev_obj) {
\t\tp2p_err("p2p vdev obj is NULL");
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto fail;
\t}
\tif (!(p2p_vdev_obj->noa_info)) {""",
            ),
        ],
    )

    # 25. components/p2p/core/src/wlan_p2p_off_chan_tx.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/p2p/core/src/wlan_p2p_off_chan_tx.c",
        "COS17_R7_W6_P2P_OFF_CHAN_TX_FIX",
        "wlan_p2p_off_chan_tx.c: fix probe_rsp P2P IE OOB, vdev noa_info UAF, old_noa_len clobber/underflow, IDR leaks, action frame NoA copy math, and rx_mgmt bounds",
        [
            (
                """\twhile ((p2p_ie) &&
\t\t(WLAN_MAX_IE_LEN == p2p_ie[1])) {
\t\tie_len = tx_ctx->buf_len - (p2p_ie - tx_ctx->buf);
\t\tif (ie_len > 2) {
\t\t\tie = p2p_ie + WLAN_MAX_IE_LEN + 2;
\t\t\ttmp_p2p_ie = p2p_get_p2pie_ptr(ie, ie_len);
\t\t}""",
                """\t/* COS17_R7_W6_P2P_OFF_CHAN_TX_FIX */
\twhile ((p2p_ie) &&
\t\t(WLAN_MAX_IE_LEN == p2p_ie[1])) {
\t\tie_len = tx_ctx->buf_len - (p2p_ie - tx_ctx->buf);
\t\tif (ie_len > WLAN_MAX_IE_LEN + 2) {
\t\t\tie = p2p_ie + WLAN_MAX_IE_LEN + 2;
\t\t\tie_len -= (WLAN_MAX_IE_LEN + 2);
\t\t\ttmp_p2p_ie = p2p_get_p2pie_ptr(ie, ie_len);
\t\t}""",
            ),
            (
                """static struct p2p_noa_info *p2p_get_vdev_noa_info(
\tstruct tx_action_context *tx_ctx)
{
\tstruct p2p_vdev_priv_obj *p2p_vdev_obj;
\tstruct p2p_soc_priv_obj *p2p_soc_obj;
\tstruct wlan_objmgr_vdev *vdev;
\tstruct wlan_objmgr_psoc *psoc;
\tenum QDF_OPMODE mode;
\tstruct p2p_noa_info *noa_info = NULL;

\tp2p_soc_obj = tx_ctx->p2p_soc_obj;
\tpsoc = p2p_soc_obj->soc;
\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc,
\t\t\ttx_ctx->vdev_id, WLAN_P2P_ID);
\tif (!vdev) {
\t\tp2p_err("vdev obj is NULL");
\t\treturn NULL;
\t}

\tmode = wlan_vdev_mlme_get_opmode(vdev);
\tp2p_debug("vdev mode:%d", mode);
\tif (mode != QDF_P2P_GO_MODE) {
\t\tp2p_debug("invalid p2p vdev mode:%d", mode);
\t\tgoto fail;
\t}

\tp2p_vdev_obj = wlan_objmgr_vdev_get_comp_private_obj(vdev,
\t\t\tWLAN_UMAC_COMP_P2P);

\tif (!p2p_vdev_obj || !(p2p_vdev_obj->noa_info)) {
\t\tp2p_debug("null noa info");
\t\tgoto fail;
\t}

\tnoa_info = p2p_vdev_obj->noa_info;

fail:
\twlan_objmgr_vdev_release_ref(vdev, WLAN_P2P_ID);

\treturn noa_info;
}

/**
 * p2p_get_noa_attr_stream() - get noa stream from p2p vdev object
 * @tx_ctx:         tx context
 * @pnoa_stream:    pointer to noa stream
 *
 * This function finds out noa stream from p2p vdev object
 *
 * Return: noa stream length
 */
static uint8_t p2p_get_noa_attr_stream(
\tstruct tx_action_context *tx_ctx, uint8_t *pnoa_stream)
{
\tstruct p2p_noa_info *noa_info;
\tstruct noa_descriptor *noa_desc_0;
\tstruct noa_descriptor *noa_desc_1;
\tuint8_t *pbody = pnoa_stream;
\tuint8_t len = 0;

\tnoa_info = p2p_get_vdev_noa_info(tx_ctx);
\tif (!noa_info) {
\t\tp2p_debug("not valid noa information");
\t\treturn 0;
\t}""",
                """static bool p2p_get_vdev_noa_info(
\tstruct tx_action_context *tx_ctx, struct p2p_noa_info *noa_info)
{
\tstruct p2p_vdev_priv_obj *p2p_vdev_obj;
\tstruct p2p_soc_priv_obj *p2p_soc_obj;
\tstruct wlan_objmgr_vdev *vdev;
\tstruct wlan_objmgr_psoc *psoc;
\tenum QDF_OPMODE mode;
\tbool found = false;

\tp2p_soc_obj = tx_ctx->p2p_soc_obj;
\tpsoc = p2p_soc_obj->soc;
\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc,
\t\t\ttx_ctx->vdev_id, WLAN_P2P_ID);
\tif (!vdev) {
\t\tp2p_err("vdev obj is NULL");
\t\treturn false;
\t}

\tmode = wlan_vdev_mlme_get_opmode(vdev);
\tp2p_debug("vdev mode:%d", mode);
\tif (mode != QDF_P2P_GO_MODE) {
\t\tp2p_debug("invalid p2p vdev mode:%d", mode);
\t\tgoto fail;
\t}

\tp2p_vdev_obj = wlan_objmgr_vdev_get_comp_private_obj(vdev,
\t\t\tWLAN_UMAC_COMP_P2P);

\tif (!p2p_vdev_obj || !(p2p_vdev_obj->noa_info)) {
\t\tp2p_debug("null noa info");
\t\tgoto fail;
\t}

\t*noa_info = *(p2p_vdev_obj->noa_info);
\tfound = true;

fail:
\twlan_objmgr_vdev_release_ref(vdev, WLAN_P2P_ID);

\treturn found;
}

/**
 * p2p_get_noa_attr_stream() - get noa stream from p2p vdev object
 * @tx_ctx:         tx context
 * @pnoa_stream:    pointer to noa stream
 *
 * This function finds out noa stream from p2p vdev object
 *
 * Return: noa stream length
 */
static uint8_t p2p_get_noa_attr_stream(
\tstruct tx_action_context *tx_ctx, uint8_t *pnoa_stream)
{
\tstruct p2p_noa_info noa_info_buf;
\tstruct p2p_noa_info *noa_info = &noa_info_buf;
\tstruct noa_descriptor *noa_desc_0;
\tstruct noa_descriptor *noa_desc_1;
\tuint8_t *pbody = pnoa_stream;
\tuint8_t len = 0;

\tif (!p2p_get_vdev_noa_info(tx_ctx, noa_info)) {
\t\tp2p_debug("not valid noa information");
\t\treturn 0;
\t}""",
            ),
            (
                """\tuint16_t noa_len;
\tuint16_t overflow_len;
\tuint8_t orig_len;
\tuint32_t nbytes_copy;
\tuint32_t buf_len = *total_len;

\tnoa_len = p2p_get_noa_attr_stream(tx_ctx, noa_stream);
\tif (noa_len <= 0) {
\t\tp2p_debug("do not find out noa attr");
\t\treturn 0;
\t}

\torig_len = p2p_ie[1];
\tif (noa_attr) {
\t\tnoa_len = noa_attr[1] | (noa_attr[2] << 8);
\t\torig_len -= (noa_len + 1 + 2);
\t\tbuf_len -= (noa_len + 1 + 2);
\t\tp2p_ie[1] = orig_len;
\t}""",
                """\tuint16_t noa_len;
\tuint16_t old_noa_len;
\tuint16_t overflow_len;
\tuint8_t orig_len;
\tuint32_t nbytes_copy;
\tuint32_t buf_len = *total_len;

\tnoa_len = p2p_get_noa_attr_stream(tx_ctx, noa_stream);
\tif (!noa_len) {
\t\tp2p_debug("do not find out noa attr");
\t\treturn 0;
\t}

\torig_len = p2p_ie[1];
\tif (noa_attr) {
\t\told_noa_len = noa_attr[1] | (noa_attr[2] << 8);
\t\tif ((uint32_t)old_noa_len + 3 > orig_len ||
\t\t    (uint32_t)old_noa_len + 3 > buf_len) {
\t\t\tp2p_err("invalid old noa len %u orig %u buf %u",
\t\t\t\told_noa_len, orig_len, buf_len);
\t\t\treturn 0;
\t\t}
\t\torig_len -= (old_noa_len + 1 + 2);
\t\tbuf_len -= (old_noa_len + 1 + 2);
\t\tp2p_ie[1] = orig_len;
\t}""",
            ),
            (
                """\t\t\tif (ret == QDF_STATUS_SUCCESS) {
\t\t\t\tqdf_mc_timer_destroy(&tx_ctx->tx_timer);
\t\t\t\tp2p_send_tx_conf(tx_ctx, false);
\t\t\t\tqdf_mem_free(tx_ctx->buf);
\t\t\t\tqdf_mem_free(tx_ctx);
\t\t\t} else""",
                """\t\t\tif (ret == QDF_STATUS_SUCCESS) {
\t\t\t\tqdf_mc_timer_destroy(&tx_ctx->tx_timer);
\t\t\t\tp2p_send_tx_conf(tx_ctx, false);
\t\t\t\tif (tx_ctx->id)
\t\t\t\t\tqdf_idr_remove(&p2p_soc_obj->p2p_idr,
\t\t\t\t\t\t       tx_ctx->id);
\t\t\t\tqdf_mem_free(tx_ctx->buf);
\t\t\t\tqdf_mem_free(tx_ctx);
\t\t\t} else""",
            ),
            (
                """\tuint8_t orig_len = 0;
\tconst uint8_t *ie;
\tuint8_t ie_len;
\tuint8_t *p2p_ie = NULL;
\tconst uint8_t *presence_noa_attr = NULL;
\tuint32_t nbytes_copy;
\tuint32_t buf_len = tx_ctx->buf_len;
\tstruct p2p_frame_info *frame_info;

\tframe_info = &(tx_ctx->frame_info);
\tif (frame_info->sub_type == P2P_MGMT_PROBE_RSP) {
\t\tp2p_ie = (uint8_t *)p2p_get_p2pie_from_probe_rsp(tx_ctx);
\t} else if (frame_info->action_type ==
\t\t\tP2P_ACTION_PRESENCE_RSP) {
\t\tie = tx_ctx->buf +
\t\t\tP2P_PUBLIC_ACTION_FRAME_TYPE_OFFSET;
\t\tie_len = tx_ctx->buf_len -
\t\t\tP2P_PUBLIC_ACTION_FRAME_TYPE_OFFSET;
\t\tp2p_ie = (uint8_t *)p2p_get_p2pie_ptr(ie, ie_len);
\t\tif (p2p_ie) {
\t\t\t/* extract the presence of NoA attribute inside
\t\t\t * P2P IE */
\t\t\tie = p2p_ie + P2P_IE_HEADER_LEN;
\t\t\tie_len = p2p_ie[1];
\t\t\tpresence_noa_attr = p2p_get_presence_noa_attr(
\t\t\t\t\t\tie, ie_len);
\t\t}
\t}

\tif ((frame_info->sub_type != P2P_MGMT_NOT_SUPPORT) &&
\t\tp2p_ie) {
\t\torig_len = p2p_ie[1];
\t\tnoa_len = p2p_update_noa_stream(tx_ctx, p2p_ie,
\t\t\t\tpresence_noa_attr, &buf_len,
\t\t\t\tnoa_stream);
\t\tbuf_len += noa_len;
\t}

\tif (frame_info->sub_type == P2P_MGMT_PROBE_RSP)
\t\tp2p_set_ht_caps(tx_ctx, buf_len);

\t\t/* Ok-- try to allocate some memory: */
\tstatus = p2p_packet_alloc((uint16_t) buf_len, (void **)&frame,
\t\t\t&packet);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tp2p_err("Failed to allocate %d bytes for a Probe Request.",
\t\t\tbuf_len);
\t\treturn status;
\t}

\t/*
\t * Add sequence number to action frames
\t * Frames are handed over in .11 format by supplicant already
\t */
\tp2p_populate_mac_header(tx_ctx);

\tif ((noa_len > 0) && p2p_ie
\t\t&& (noa_len < (P2P_MAX_NOA_ATTR_LEN +
\t\t\t\tP2P_IE_HEADER_LEN))) {
\t\t/* Add 2 bytes for length and Arribute field */
\t\tnbytes_copy = (p2p_ie + orig_len + 2) - tx_ctx->buf;
\t\tqdf_mem_copy(frame, tx_ctx->buf, nbytes_copy);
\t\tqdf_mem_copy((frame + nbytes_copy), noa_stream,
\t\t\t\tnoa_len);
\t\tqdf_mem_copy((frame + nbytes_copy + noa_len),
\t\t\ttx_ctx->buf + nbytes_copy,
\t\t\tbuf_len - nbytes_copy - noa_len);
\t} else {
\t\tqdf_mem_copy(frame, tx_ctx->buf, buf_len);
\t}""",
                """\tuint8_t orig_len = 0;
\tconst uint8_t *ie;
\tuint32_t ie_len;
\tuint8_t *p2p_ie = NULL;
\tconst uint8_t *presence_noa_attr = NULL;
\tuint32_t nbytes_copy;
\tuint32_t buf_len;
\tuint32_t orig_buf_len;
\tuint32_t orig_tail_off = 0;
\tuint32_t removed = 0;
\tstruct p2p_frame_info *frame_info;

\tif (!tx_ctx->buf || tx_ctx->buf_len <= 0)
\t\treturn QDF_STATUS_E_INVAL;
\tbuf_len = tx_ctx->buf_len;
\torig_buf_len = buf_len;

\tframe_info = &(tx_ctx->frame_info);
\tif (frame_info->sub_type == P2P_MGMT_PROBE_RSP) {
\t\tp2p_ie = (uint8_t *)p2p_get_p2pie_from_probe_rsp(tx_ctx);
\t} else if (frame_info->action_type ==
\t\t\tP2P_ACTION_PRESENCE_RSP &&
\t\t   tx_ctx->buf_len > P2P_PUBLIC_ACTION_FRAME_TYPE_OFFSET) {
\t\tie = tx_ctx->buf +
\t\t\tP2P_PUBLIC_ACTION_FRAME_TYPE_OFFSET;
\t\tie_len = tx_ctx->buf_len -
\t\t\tP2P_PUBLIC_ACTION_FRAME_TYPE_OFFSET;
\t\tp2p_ie = (uint8_t *)p2p_get_p2pie_ptr(ie, ie_len);
\t\tif (p2p_ie && p2p_ie[1] >= P2P_OUI_SIZE) {
\t\t\t/* extract the presence of NoA attribute inside
\t\t\t * P2P IE */
\t\t\tie = p2p_ie + P2P_IE_HEADER_LEN;
\t\t\tie_len = p2p_ie[1] - P2P_OUI_SIZE;
\t\t\tpresence_noa_attr = p2p_get_presence_noa_attr(
\t\t\t\t\t\tie, ie_len);
\t\t}
\t}

\tif ((frame_info->sub_type != P2P_MGMT_NOT_SUPPORT) &&
\t\tp2p_ie) {
\t\torig_len = p2p_ie[1];
\t\torig_tail_off = (p2p_ie + orig_len + 2) - tx_ctx->buf;
\t\tnoa_len = p2p_update_noa_stream(tx_ctx, p2p_ie,
\t\t\t\tpresence_noa_attr, &buf_len,
\t\t\t\tnoa_stream);
\t\tremoved = orig_buf_len - buf_len;
\t\tbuf_len += noa_len;
\t}

\tif (frame_info->sub_type == P2P_MGMT_PROBE_RSP)
\t\tp2p_set_ht_caps(tx_ctx, buf_len);

\t\t/* Ok-- try to allocate some memory: */
\tstatus = p2p_packet_alloc((uint16_t) buf_len, (void **)&frame,
\t\t\t&packet);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tp2p_err("Failed to allocate %d bytes for a Probe Request.",
\t\t\tbuf_len);
\t\treturn status;
\t}

\t/*
\t * Add sequence number to action frames
\t * Frames are handed over in .11 format by supplicant already
\t */
\tp2p_populate_mac_header(tx_ctx);

\tif ((noa_len > 0) && p2p_ie &&
\t    (noa_len <= (P2P_MAX_NOA_ATTR_LEN + P2P_IE_HEADER_LEN)) &&
\t    orig_tail_off >= removed && orig_tail_off <= orig_buf_len) {
\t\tuint32_t tail_len = orig_buf_len - orig_tail_off;

\t\t/* Add 2 bytes for length and Attribute field */
\t\tnbytes_copy = orig_tail_off - removed;
\t\tqdf_mem_copy(frame, tx_ctx->buf, nbytes_copy);
\t\tqdf_mem_copy((frame + nbytes_copy), noa_stream,
\t\t\t\tnoa_len);
\t\tif (tail_len)
\t\t\tqdf_mem_copy((frame + nbytes_copy + noa_len),
\t\t\t\ttx_ctx->buf + orig_tail_off,
\t\t\t\ttail_len);
\t} else {
\t\tqdf_mem_copy(frame, tx_ctx->buf,
\t\t\t     buf_len < orig_buf_len ? buf_len : orig_buf_len);
\t}""",
            ),
            (
                """\t\t\tif (ret == QDF_STATUS_SUCCESS) {
\t\t\t\tp2p_send_tx_conf(curr_tx_ctx, false);
\t\t\t\tqdf_mem_free(curr_tx_ctx->buf);
\t\t\t\tqdf_mem_free(curr_tx_ctx);
\t\t\t} else""",
                """\t\t\tif (ret == QDF_STATUS_SUCCESS) {
\t\t\t\tp2p_send_tx_conf(curr_tx_ctx, false);
\t\t\t\tif (curr_tx_ctx->id)
\t\t\t\t\tqdf_idr_remove(&p2p_soc_obj->p2p_idr,
\t\t\t\t\t\t       curr_tx_ctx->id);
\t\t\t\tqdf_mem_free(curr_tx_ctx->buf);
\t\t\t\tqdf_mem_free(curr_tx_ctx);
\t\t\t} else""",
            ),
            (
                """\t\t\tif (ret == QDF_STATUS_SUCCESS) {
\t\t\t\tp2p_disable_tx_timer(curr_tx_ctx);
\t\t\t\tp2p_send_tx_conf(curr_tx_ctx, false);
\t\t\t\tqdf_mem_free(curr_tx_ctx->buf);
\t\t\t\tqdf_mem_free(curr_tx_ctx);
\t\t\t} else""",
                """\t\t\tif (ret == QDF_STATUS_SUCCESS) {
\t\t\t\tp2p_disable_tx_timer(curr_tx_ctx);
\t\t\t\tp2p_send_tx_conf(curr_tx_ctx, false);
\t\t\t\tif (curr_tx_ctx->id)
\t\t\t\t\tqdf_idr_remove(&p2p_soc_obj->p2p_idr,
\t\t\t\t\t\t       curr_tx_ctx->id);
\t\t\t\tqdf_mem_free(curr_tx_ctx->buf);
\t\t\t\tqdf_mem_free(curr_tx_ctx);
\t\t\t} else""",
            ),
            (
                """\tp2p_soc_obj = rx_mgmt_event->p2p_soc_obj;
\trx_mgmt = rx_mgmt_event->rx_mgmt;

\tif (!p2p_soc_obj || !(p2p_soc_obj->start_param)) {
\t\tp2p_err("Invalid psoc object or start parameters");
\t\tqdf_mem_free(rx_mgmt);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tp2p_debug("soc:%pK, frame_len:%d, rx_freq:%d, vdev_id:%d, frm_type:%d, rx_rssi:%d, buf:%pK",
\t\t  p2p_soc_obj->soc, rx_mgmt->frame_len,
\t\t  rx_mgmt->rx_freq, rx_mgmt->vdev_id, rx_mgmt->frm_type,
\t\t  rx_mgmt->rx_rssi, rx_mgmt->buf);

\tif (rx_mgmt->frm_type == MGMT_ACTION_VENDOR_SPECIFIC) {
\t\tp2p_get_frame_info(rx_mgmt->buf, rx_mgmt->frame_len,
\t\t\t\t&frame_info);""",
                """\tif (!rx_mgmt_event)
\t\treturn QDF_STATUS_E_INVAL;

\tp2p_soc_obj = rx_mgmt_event->p2p_soc_obj;
\trx_mgmt = rx_mgmt_event->rx_mgmt;

\tif (!rx_mgmt || !p2p_soc_obj || !(p2p_soc_obj->start_param)) {
\t\tp2p_err("Invalid psoc object or start parameters");
\t\tqdf_mem_free(rx_mgmt);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tp2p_debug("soc:%pK, frame_len:%d, rx_freq:%d, vdev_id:%d, frm_type:%d, rx_rssi:%d, buf:%pK",
\t\t  p2p_soc_obj->soc, rx_mgmt->frame_len,
\t\t  rx_mgmt->rx_freq, rx_mgmt->vdev_id, rx_mgmt->frm_type,
\t\t  rx_mgmt->rx_rssi, rx_mgmt->buf);

\tif (rx_mgmt->frm_type == MGMT_ACTION_VENDOR_SPECIFIC) {
\t\tif (rx_mgmt->frame_len <
\t\t    SRC_MAC_ADDR_OFFSET + QDF_MAC_ADDR_SIZE ||
\t\t    QDF_IS_STATUS_ERROR(p2p_get_frame_info(rx_mgmt->buf,
\t\t\t\t\t\t\t   rx_mgmt->frame_len,
\t\t\t\t\t\t\t   &frame_info))) {
\t\t\tp2p_debug("invalid p2p rx mgmt frame len %u",
\t\t\t\t  rx_mgmt->frame_len);
\t\t\tqdf_mem_free(rx_mgmt);
\t\t\treturn QDF_STATUS_E_INVAL;
\t\t}""",
            ),
        ],
    )

    # 26. components/p2p/core/src/wlan_p2p_roc.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/p2p/core/src/wlan_p2p_roc.c",
        "COS17_R7_W6_P2P_ROC_FIX",
        "wlan_p2p_roc.c: release runtime PM & reset cur_roc_vdev_id on scan abort fail, remove IDR before freeing idle roc_ctx",
        [
            (
                """\tstatus = p2p_scan_abort(roc_ctx);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tp2p_err("Failed to abort scan, status:%d, destroy roc %pK",
\t\t\tstatus, roc_ctx);
\t\tqdf_mc_timer_destroy(&roc_ctx->roc_timer);
\t\tp2p_mgmt_rx_ops(p2p_soc_obj->soc, false);
\t\tp2p_destroy_roc_ctx(roc_ctx, true, true);
\t\treturn status;
\t}""",
                """\t/* COS17_R7_W6_P2P_ROC_FIX */
\tstatus = p2p_scan_abort(roc_ctx);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tp2p_err("Failed to abort scan, status:%d, destroy roc %pK",
\t\t\tstatus, roc_ctx);
\t\tqdf_mc_timer_destroy(&roc_ctx->roc_timer);
\t\tp2p_mgmt_rx_ops(p2p_soc_obj->soc, false);
\t\tp2p_soc_obj->cur_roc_vdev_id = P2P_INVALID_VDEV_ID;
\t\tqdf_runtime_pm_allow_suspend(&p2p_soc_obj->roc_runtime_lock);
\t\tp2p_destroy_roc_ctx(roc_ctx, true, true);
\t\treturn status;
\t}""",
            ),
            (
                """\t\t\tif (ret == QDF_STATUS_SUCCESS)
\t\t\t\tqdf_mem_free(roc_ctx);
\t\t\telse""",
                """\t\t\tif (ret == QDF_STATUS_SUCCESS) {
\t\t\t\tqdf_idr_remove(&p2p_soc_obj->p2p_idr,
\t\t\t\t\t       roc_ctx->id);
\t\t\t\tqdf_mem_free(roc_ctx);
\t\t\t} else""",
            ),
        ],
    )

    # 27. components/p2p/dispatcher/src/wlan_p2p_tgt_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/p2p/dispatcher/src/wlan_p2p_tgt_api.c",
        "COS17_R7_W6_P2P_TGT_API_FIX",
        "wlan_p2p_tgt_api.c: set flush_callback, check NULL buf & buf_len bounds, free rx_mgmt_event on OOM",
        [
            (
                """\tmsg.type = P2P_EVENT_ADD_MAC_RSP;
\tmsg.bodyptr = mac_filter_rsp;
\tmsg.callback = p2p_process_evt;
\tstatus = scheduler_post_message(QDF_MODULE_ID_P2P, QDF_MODULE_ID_P2P,""",
                """\t/* COS17_R7_W6_P2P_TGT_API_FIX */
\tmsg.type = P2P_EVENT_ADD_MAC_RSP;
\tmsg.bodyptr = mac_filter_rsp;
\tmsg.callback = p2p_process_evt;
\tmsg.flush_callback = p2p_event_flush_callback;
\tstatus = scheduler_post_message(QDF_MODULE_ID_P2P, QDF_MODULE_ID_P2P,""",
            ),
            (
                """QDF_STATUS tgt_p2p_mgmt_download_comp_cb(void *context,
\tqdf_nbuf_t buf, bool free)
{
\tp2p_debug("conext:%pK, buf:%pK, free:%d", context,
\t\tqdf_nbuf_data(buf), free);""",
                """QDF_STATUS tgt_p2p_mgmt_download_comp_cb(void *context,
\tqdf_nbuf_t buf, bool free)
{
\tif (!buf)
\t\treturn QDF_STATUS_E_INVAL;

\tp2p_debug("conext:%pK, buf:%pK, free:%d", context,
\t\tqdf_nbuf_data(buf), free);""",
            ),
            (
                """\tif (!mgmt_rx_params) {
\t\tp2p_err("mgmt rx params is NULL");
\t\tqdf_nbuf_free(buf);
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """\tif (!buf || !mgmt_rx_params ||
\t    mgmt_rx_params->buf_len > qdf_nbuf_len(buf)) {
\t\tp2p_err("invalid mgmt rx buf or params");
\t\tif (buf)
\t\t\tqdf_nbuf_free(buf);
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            (
                """\trx_mgmt = qdf_mem_malloc_atomic(sizeof(*rx_mgmt) +
\t\t\tmgmt_rx_params->buf_len);
\tif (!rx_mgmt) {
\t\tp2p_debug_rl("Failed to allocate rx mgmt frame");
\t\tqdf_nbuf_free(buf);
\t\treturn QDF_STATUS_E_NOMEM;
\t}""",
                """\trx_mgmt = qdf_mem_malloc_atomic(sizeof(*rx_mgmt) +
\t\t\tmgmt_rx_params->buf_len);
\tif (!rx_mgmt) {
\t\tp2p_debug_rl("Failed to allocate rx mgmt frame");
\t\tqdf_mem_free(rx_mgmt_event);
\t\tqdf_nbuf_free(buf);
\t\treturn QDF_STATUS_E_NOMEM;
\t}""",
            ),
        ],
    )

    # 28. components/p2p/dispatcher/src/wlan_p2p_ucfg_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/p2p/dispatcher/src/wlan_p2p_ucfg_api.c",
        "COS17_R7_W6_P2P_UCFG_API_FIX",
        "wlan_p2p_ucfg_api.c: guard tx_ops/args before debug logs, remove IDR on OOM, check cookie range & set flush_callback",
        [
            (
                """static inline struct wlan_lmac_if_p2p_tx_ops *
ucfg_p2p_psoc_get_tx_ops(struct wlan_objmgr_psoc *psoc)
{
\treturn &(psoc->soc_cb.tx_ops->p2p);
}""",
                """/* COS17_R7_W6_P2P_UCFG_API_FIX */
static inline struct wlan_lmac_if_p2p_tx_ops *
ucfg_p2p_psoc_get_tx_ops(struct wlan_objmgr_psoc *psoc)
{
\tif (!psoc || !psoc->soc_cb.tx_ops)
\t\treturn NULL;

\treturn &(psoc->soc_cb.tx_ops->p2p);
}""",
            ),
            (
                """\tp2p_debug("soc:%pK, vdev_id:%d, chanfreq:%d, phy_mode:%d, duration:%d",
\t\t  soc, roc_req->vdev_id, roc_req->chan_freq,
\t\t  roc_req->phy_mode, roc_req->duration);

\tif (!soc) {
\t\tp2p_err("psoc context passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """\tif (!soc || !roc_req || !cookie) {
\t\tp2p_err("psoc, roc_req or cookie is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tp2p_debug("soc:%pK, vdev_id:%d, chanfreq:%d, phy_mode:%d, duration:%d",
\t\t  soc, roc_req->vdev_id, roc_req->chan_freq,
\t\t  roc_req->phy_mode, roc_req->duration);""",
            ),
            (
                """\tmsg.type = P2P_ROC_REQ;
\tmsg.bodyptr = roc_ctx;
\tmsg.callback = p2p_process_cmd;
\tstatus = scheduler_post_message(QDF_MODULE_ID_HDD,""",
                """\tmsg.type = P2P_ROC_REQ;
\tmsg.bodyptr = roc_ctx;
\tmsg.callback = p2p_process_cmd;
\tmsg.flush_callback = p2p_msg_flush_callback;
\tstatus = scheduler_post_message(QDF_MODULE_ID_HDD,""",
            ),
            (
                """\tstatus = qdf_idr_find(&p2p_soc_obj->p2p_idr,
\t\t\t      cookie, &roc_ctx);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tp2p_debug("invalid id for cookie 0x%llx", cookie);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tcancel_roc = qdf_mem_malloc(sizeof(*cancel_roc));
\tif (!cancel_roc)
\t\treturn QDF_STATUS_E_NOMEM;


\tcancel_roc->p2p_soc_obj = p2p_soc_obj;
\tcancel_roc->cookie = (uintptr_t)roc_ctx;
\tmsg.type = P2P_CANCEL_ROC_REQ;
\tmsg.bodyptr = cancel_roc;
\tmsg.callback = p2p_process_cmd;""",
                """\tif (cookie > INT_MAX) {
\t\tp2p_debug("invalid id for cookie 0x%llx", cookie);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tstatus = qdf_idr_find(&p2p_soc_obj->p2p_idr,
\t\t\t      (int32_t)cookie, &roc_ctx);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tp2p_debug("invalid id for cookie 0x%llx", cookie);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tcancel_roc = qdf_mem_malloc(sizeof(*cancel_roc));
\tif (!cancel_roc)
\t\treturn QDF_STATUS_E_NOMEM;


\tcancel_roc->p2p_soc_obj = p2p_soc_obj;
\tcancel_roc->cookie = (uintptr_t)roc_ctx;
\tmsg.type = P2P_CANCEL_ROC_REQ;
\tmsg.bodyptr = cancel_roc;
\tmsg.callback = p2p_process_cmd;
\tmsg.flush_callback = p2p_msg_flush_callback;""",
            ),
            (
                """\tp2p_debug("soc:%pK, vdev_id:%d, freq:%d, wait:%d, buf_len:%d,"
\t\t  " cck:%d, no ack:%d, off chan:%d",
\t\t  soc, mgmt_frm->vdev_id, mgmt_frm->chan_freq,
\t\t  mgmt_frm->wait, mgmt_frm->len, mgmt_frm->no_cck,
\t\t  mgmt_frm->dont_wait_for_ack, mgmt_frm->off_chan);

\tif (!soc) {
\t\tp2p_err("psoc context passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """\tif (!soc || !mgmt_frm || !cookie || !mgmt_frm->buf ||
\t    !mgmt_frm->len) {
\t\tp2p_err("invalid mgmt_tx args");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tp2p_debug("soc:%pK, vdev_id:%d, freq:%d, wait:%d, buf_len:%d,"
\t\t  " cck:%d, no ack:%d, off chan:%d",
\t\t  soc, mgmt_frm->vdev_id, mgmt_frm->chan_freq,
\t\t  mgmt_frm->wait, mgmt_frm->len, mgmt_frm->no_cck,
\t\t  mgmt_frm->dont_wait_for_ack, mgmt_frm->off_chan);""",
            ),
            (
                """\ttx_action->buf = qdf_mem_malloc(tx_action->buf_len);
\tif (!(tx_action->buf)) {
\t\tqdf_mem_free(tx_action);
\t\treturn QDF_STATUS_E_NOMEM;
\t}""",
                """\ttx_action->buf = qdf_mem_malloc(tx_action->buf_len);
\tif (!(tx_action->buf)) {
\t\tif (id)
\t\t\tqdf_idr_remove(&p2p_soc_obj->p2p_idr, id);
\t\tqdf_mem_free(tx_action);
\t\treturn QDF_STATUS_E_NOMEM;
\t}""",
            ),
            (
                """\tif (!soc) {
\t\tp2p_err("psoc context passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tp2p_soc_obj = wlan_objmgr_psoc_get_comp_private_obj(soc,
\t\t\tWLAN_UMAC_COMP_P2P);
\tif (!p2p_soc_obj) {
\t\tp2p_err("p2p soc context is NULL");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tstatus = qdf_idr_find(&p2p_soc_obj->p2p_idr,
\t\t\t      (int32_t)cookie, &tx_ctx);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tp2p_debug("invalid id for cookie 0x%llx", cookie);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tp2p_del_random_mac(soc, wlan_vdev_get_id(vdev), cookie);

\tcancel_tx = qdf_mem_malloc(sizeof(*cancel_tx));
\tif (!cancel_tx)
\t\treturn QDF_STATUS_E_NOMEM;

\tcancel_tx->p2p_soc_obj = p2p_soc_obj;
\tcancel_tx->cookie = (uintptr_t)tx_ctx;
\tmsg.type = P2P_MGMT_TX_CANCEL;
\tmsg.bodyptr = cancel_tx;
\tmsg.callback = p2p_process_cmd;""",
                """\tif (!soc || !vdev) {
\t\tp2p_err("psoc or vdev context passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tp2p_soc_obj = wlan_objmgr_psoc_get_comp_private_obj(soc,
\t\t\tWLAN_UMAC_COMP_P2P);
\tif (!p2p_soc_obj) {
\t\tp2p_err("p2p soc context is NULL");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tif (cookie > INT_MAX) {
\t\tp2p_debug("invalid id for cookie 0x%llx", cookie);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tstatus = qdf_idr_find(&p2p_soc_obj->p2p_idr,
\t\t\t      (int32_t)cookie, &tx_ctx);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tp2p_debug("invalid id for cookie 0x%llx", cookie);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tp2p_del_random_mac(soc, wlan_vdev_get_id(vdev), cookie);

\tcancel_tx = qdf_mem_malloc(sizeof(*cancel_tx));
\tif (!cancel_tx)
\t\treturn QDF_STATUS_E_NOMEM;

\tcancel_tx->p2p_soc_obj = p2p_soc_obj;
\tcancel_tx->cookie = (uintptr_t)tx_ctx;
\tmsg.type = P2P_MGMT_TX_CANCEL;
\tmsg.bodyptr = cancel_tx;
\tmsg.callback = p2p_process_cmd;
\tmsg.flush_callback = p2p_msg_flush_callback;""",
            ),
            (
                """\tp2p_debug("soc:%pK, vdev_id:%d, opp_ps:%d, ct_window:%d, count:%d, duration:%d, duration:%d, ps_selection:%d",
\t\tsoc, ps_config->vdev_id, ps_config->opp_ps,
\t\tps_config->ct_window, ps_config->count,
\t\tps_config->duration, ps_config->single_noa_duration,
\t\tps_config->ps_selection);

\tif (!soc) {
\t\tp2p_err("psoc context passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """\tif (!soc || !ps_config) {
\t\tp2p_err("psoc or ps_config passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tp2p_debug("soc:%pK, vdev_id:%d, opp_ps:%d, ct_window:%d, count:%d, duration:%d, duration:%d, ps_selection:%d",
\t\tsoc, ps_config->vdev_id, ps_config->opp_ps,
\t\tps_config->ct_window, ps_config->count,
\t\tps_config->duration, ps_config->single_noa_duration,
\t\tps_config->ps_selection);""",
            ),
            (
                """\tp2p_ops = ucfg_p2p_psoc_get_tx_ops(soc);
\tif (p2p_ops->set_ps) {""",
                """\tp2p_ops = ucfg_p2p_psoc_get_tx_ops(soc);
\tif (p2p_ops && p2p_ops->set_ps) {""",
            ),
            (
                """\tp2p_debug("soc:%pK, vdev_id:%d, ctl_flags:%d, freq:%d, period:%d, interval:%d, count:%d, dev_types_len:%d, probe_resp_len:%d, device_types:%pK, probe_resp_tmplt:%pK",
\t\tsoc, p2p_lo_start->vdev_id, p2p_lo_start->ctl_flags,
\t\tp2p_lo_start->freq, p2p_lo_start->period,
\t\tp2p_lo_start->interval, p2p_lo_start->count,
\t\tp2p_lo_start->dev_types_len, p2p_lo_start->probe_resp_len,
\t\tp2p_lo_start->device_types, p2p_lo_start->probe_resp_tmplt);

\tif (!soc) {
\t\tp2p_err("psoc context passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tp2p_ops = ucfg_p2p_psoc_get_tx_ops(soc);
\tif (p2p_ops->lo_start) {""",
                """\tif (!soc || !p2p_lo_start) {
\t\tp2p_err("psoc or p2p_lo_start passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tp2p_debug("soc:%pK, vdev_id:%d, ctl_flags:%d, freq:%d, period:%d, interval:%d, count:%d, dev_types_len:%d, probe_resp_len:%d, device_types:%pK, probe_resp_tmplt:%pK",
\t\tsoc, p2p_lo_start->vdev_id, p2p_lo_start->ctl_flags,
\t\tp2p_lo_start->freq, p2p_lo_start->period,
\t\tp2p_lo_start->interval, p2p_lo_start->count,
\t\tp2p_lo_start->dev_types_len, p2p_lo_start->probe_resp_len,
\t\tp2p_lo_start->device_types, p2p_lo_start->probe_resp_tmplt);

\tp2p_ops = ucfg_p2p_psoc_get_tx_ops(soc);
\tif (p2p_ops && p2p_ops->lo_start) {""",
            ),
            (
                """\tp2p_ops = ucfg_p2p_psoc_get_tx_ops(soc);
\tif (p2p_ops->lo_stop) {""",
                """\tp2p_ops = ucfg_p2p_psoc_get_tx_ops(soc);
\tif (p2p_ops && p2p_ops->lo_stop) {""",
            ),
            (
                """\tp2p_ops = ucfg_p2p_psoc_get_tx_ops(soc);
\tif (p2p_ops->set_noa) {""",
                """\tp2p_ops = ucfg_p2p_psoc_get_tx_ops(soc);
\tif (p2p_ops && p2p_ops->set_noa) {""",
            ),
        ],
    )

    # 29. components/umac/mlme/connection_mgr/core/src/wlan_cm_roam_offload.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/umac/mlme/connection_mgr/core/src/wlan_cm_roam_offload.c",
        "COS17_R7_W6_CM_ROAM_OFFLOAD_FIX",
        "wlan_cm_roam_offload.c: zero-init temp/usr_disabled_roaming and validate FILS lengths & create_fils_rik status",
        [
            (
                """QDF_STATUS
cm_roam_fill_rssi_change_params(struct wlan_objmgr_psoc *psoc, uint8_t vdev_id,
\t\t\t\tstruct wlan_roam_rssi_change_params *params)
{
\tstruct cm_roam_values_copy temp;""",
                """/* COS17_R7_W6_CM_ROAM_OFFLOAD_FIX */
QDF_STATUS
cm_roam_fill_rssi_change_params(struct wlan_objmgr_psoc *psoc, uint8_t vdev_id,
\t\t\t\tstruct wlan_roam_rssi_change_params *params)
{
\tstruct cm_roam_values_copy temp = {0};""",
            ),
            (
                """\tfils_roam_config->realm_len = fils_info->key_nai_length -
\t\t\t\tfils_roam_config->username_length - 1;
\tqdf_mem_copy(fils_roam_config->realm,
\t\t     (fils_info->keyname_nai +
\t\t     fils_roam_config->username_length + 1),
\t\t     fils_roam_config->realm_len);""",
                """\tfils_roam_config->realm_len = fils_info->key_nai_length -
\t\t\t\tfils_roam_config->username_length - 1;
\tif (fils_roam_config->realm_len > sizeof(fils_roam_config->realm)) {
\t\tmlme_err("Fils info len error: realm len %u",
\t\t\t fils_roam_config->realm_len);
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tqdf_mem_copy(fils_roam_config->realm,
\t\t     (fils_info->keyname_nai +
\t\t     fils_roam_config->username_length + 1),
\t\t     fils_roam_config->realm_len);""",
            ),
            (
                """\tstatus = wlan_crypto_create_fils_rik(fils_info->r_rk,
\t\t\t\t\t     fils_info->r_rk_length,
\t\t\t\t\t     fils_info->rik,
\t\t\t\t\t     &fils_info->rik_length);
\tqdf_mem_copy(fils_roam_config->rik, fils_info->rik,
\t\t     fils_info->rik_length);
\tfils_roam_config->rik_length = fils_info->rik_length;

\tfils_roam_config->fils_ft_len = fils_info->fils_ft_len;
\tqdf_mem_copy(fils_roam_config->fils_ft, fils_info->fils_ft,
\t\t     fils_info->fils_ft_len);""",
                """\tstatus = wlan_crypto_create_fils_rik(fils_info->r_rk,
\t\t\t\t\t     fils_info->r_rk_length,
\t\t\t\t\t     fils_info->rik,
\t\t\t\t\t     &fils_info->rik_length);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn status;

\tif (fils_info->rik_length > sizeof(fils_roam_config->rik) ||
\t    fils_info->fils_ft_len > sizeof(fils_roam_config->fils_ft)) {
\t\tmlme_err("Fils info len error: rik len %u fils_ft len %u",
\t\t\t fils_info->rik_length, fils_info->fils_ft_len);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tqdf_mem_copy(fils_roam_config->rik, fils_info->rik,
\t\t     fils_info->rik_length);
\tfils_roam_config->rik_length = fils_info->rik_length;

\tfils_roam_config->fils_ft_len = fils_info->fils_ft_len;
\tqdf_mem_copy(fils_roam_config->fils_ft, fils_info->fils_ft,
\t\t     fils_info->fils_ft_len);""",
            ),
            (
                """\tstruct wlan_roam_start_config *start_req;
\tQDF_STATUS status;
\tstruct cm_roam_values_copy temp;""",
                """\tstruct wlan_roam_start_config *start_req;
\tQDF_STATUS status;
\tstruct cm_roam_values_copy temp = {0};""",
            ),
            (
                """\tstruct wlan_roam_update_config *update_req;
\tQDF_STATUS status;
\tstruct cm_roam_values_copy temp;""",
                """\tstruct wlan_roam_update_config *update_req;
\tQDF_STATUS status;
\tstruct cm_roam_values_copy temp = {0};""",
            ),
            (
                """\tbool dual_sta_roam_active, usr_disabled_roaming;""",
                """\tbool dual_sta_roam_active, usr_disabled_roaming = false;""",
            ),
        ],
    )

    # 30. components/umac/mlme/connection_mgr/dispatcher/src/wlan_cm_roam_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/umac/mlme/connection_mgr/dispatcher/src/wlan_cm_roam_api.c",
        "COS17_R7_W6_CM_ROAM_API_FIX",
        "wlan_cm_roam_api.c: fix swapped disable_rso args, pcl_vdev_cmd_active UAF, channel list/fils_ft bounds, and rt_stats return",
        [
            (
                """\twlan_cm_disable_rso(pdev, vdev_id, REASON_DRIVER_DISABLED,
\t\t\t    RSO_INVALID_REQUESTOR);""",
                """\t/* COS17_R7_W6_CM_ROAM_API_FIX */
\twlan_cm_disable_rso(pdev, vdev_id, RSO_INVALID_REQUESTOR,
\t\t\t    REASON_DRIVER_DISABLED);""",
            ),
            (
                """\twlan_objmgr_vdev_release_ref(vdev, WLAN_MLME_NB_ID);

\t/* value - true (vdev pcl) false - pdev pcl */
\tmlme_priv->cm_roam.pcl_vdev_cmd_active = pcl_per_vdev;""",
                """\t/* value - true (vdev pcl) false - pdev pcl */
\tmlme_priv->cm_roam.pcl_vdev_cmd_active = pcl_per_vdev;

\twlan_objmgr_vdev_release_ref(vdev, WLAN_MLME_NB_ID);""",
            ),
            (
                """bool wlan_cm_roam_is_pcl_per_vdev_active(struct wlan_objmgr_psoc *psoc,
\t\t\t\t\t uint8_t vdev_id)
{
\tstruct wlan_objmgr_vdev *vdev;
\tstruct mlme_legacy_priv *mlme_priv;

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, vdev_id,
\t\t\t\t\t\t    WLAN_MLME_NB_ID);
\tif (!vdev) {
\t\tmlme_err("vdev object is NULL");
\t\treturn false;
\t}

\tmlme_priv = wlan_vdev_mlme_get_ext_hdl(vdev);
\tif (!mlme_priv) {
\t\tmlme_err("vdev legacy private object is NULL");
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_MLME_NB_ID);
\t\treturn false;
\t}

\twlan_objmgr_vdev_release_ref(vdev, WLAN_MLME_NB_ID);

\treturn mlme_priv->cm_roam.pcl_vdev_cmd_active;
}""",
                """bool wlan_cm_roam_is_pcl_per_vdev_active(struct wlan_objmgr_psoc *psoc,
\t\t\t\t\t uint8_t vdev_id)
{
\tstruct wlan_objmgr_vdev *vdev;
\tstruct mlme_legacy_priv *mlme_priv;
\tbool pcl_vdev_cmd_active;

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, vdev_id,
\t\t\t\t\t\t    WLAN_MLME_NB_ID);
\tif (!vdev) {
\t\tmlme_err("vdev object is NULL");
\t\treturn false;
\t}

\tmlme_priv = wlan_vdev_mlme_get_ext_hdl(vdev);
\tif (!mlme_priv) {
\t\tmlme_err("vdev legacy private object is NULL");
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_MLME_NB_ID);
\t\treturn false;
\t}

\tpcl_vdev_cmd_active = mlme_priv->cm_roam.pcl_vdev_cmd_active;
\twlan_objmgr_vdev_release_ref(vdev, WLAN_MLME_NB_ID);

\treturn pcl_vdev_cmd_active;
}""",
            ),
            (
                """\tnum_channels = mlme_cfg->reg.valid_channel_list_num;
\tchannel_list = mlme_cfg->reg.valid_channel_freq_list;

\t/*
\t * Buffer of (num channl * 5) + 1  to consider the 4 char freq,
\t * 1 space after it for each channel and 1 to end the string
\t * with NULL.
\t */
\tbuff_len = (num_channels * 5) + 1;
\tchan_buff = qdf_mem_malloc(buff_len);
\tif (!chan_buff)
\t\treturn;

\tfilter->num_of_channels = 0;
\tfor (i = 0; i < num_channels; i++) {
\t\tis_ch_allowed =
\t\t\twlan_cm_dual_sta_is_freq_allowed(psoc, channel_list[i],
\t\t\t\t\t\t\t QDF_STA_MODE);
\t\tif (!is_ch_allowed)
\t\t\tcontinue;

\t\tfilter->chan_freq_list[filter->num_of_channels] =
\t\t\t\t\tchannel_list[i];""",
                """\tnum_channels = mlme_cfg->reg.valid_channel_list_num;
\tif (num_channels > QDF_ARRAY_SIZE(mlme_cfg->reg.valid_channel_freq_list))
\t\tnum_channels = QDF_ARRAY_SIZE(mlme_cfg->reg.valid_channel_freq_list);
\tchannel_list = mlme_cfg->reg.valid_channel_freq_list;

\t/*
\t * Buffer of (num channl * 5) + 1  to consider the 4 char freq,
\t * 1 space after it for each channel and 1 to end the string
\t * with NULL.
\t */
\tbuff_len = (num_channels * 5) + 1;
\tchan_buff = qdf_mem_malloc(buff_len);
\tif (!chan_buff)
\t\treturn;

\tfilter->num_of_channels = 0;
\tfor (i = 0; i < num_channels; i++) {
\t\tis_ch_allowed =
\t\t\twlan_cm_dual_sta_is_freq_allowed(psoc, channel_list[i],
\t\t\t\t\t\t\t QDF_STA_MODE);
\t\tif (!is_ch_allowed)
\t\t\tcontinue;

\t\tif (filter->num_of_channels >=
\t\t    QDF_ARRAY_SIZE(filter->chan_freq_list))
\t\t\tbreak;

\t\tfilter->chan_freq_list[filter->num_of_channels] =
\t\t\t\t\tchannel_list[i];""",
            ),
            (
                """\tif (!mlme_priv->fils_con_info || !fils_ft || !fils_ft_len ||
\t    !mlme_priv->fils_con_info->is_fils_connection) {""",
                """\tif (!mlme_priv->fils_con_info || !fils_ft || !fils_ft_len ||
\t    fils_ft_len > sizeof(mlme_priv->fils_con_info->fils_ft) ||
\t    !mlme_priv->fils_con_info->is_fils_connection) {""",
            ),
            (
                """\tmlme_obj = mlme_get_psoc_ext_obj(psoc);
\tif (!mlme_obj) {
\t\tmlme_legacy_err("Failed to get MLME Obj");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\troam_rt_stats = &mlme_obj->cfg.lfr.roam_rt_stats;
\tswitch (stats) {
\tcase ROAM_RT_STATS_ENABLE:
\t\trstats_value = roam_rt_stats->roam_stats_enabled;""",
                """\tmlme_obj = mlme_get_psoc_ext_obj(psoc);
\tif (!mlme_obj) {
\t\tmlme_legacy_err("Failed to get MLME Obj");
\t\treturn 0;
\t}

\troam_rt_stats = &mlme_obj->cfg.lfr.roam_rt_stats;
\tswitch (stats) {
\tcase ROAM_RT_STATS_ENABLE:
\t\trstats_value = roam_rt_stats->roam_stats_enabled;""",
            ),
        ],
    )

    # 31. components/umac/mlme/connection_mgr/dispatcher/src/wlan_cm_tgt_if_tx_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/umac/mlme/connection_mgr/dispatcher/src/wlan_cm_tgt_if_tx_api.c",
        "COS17_R7_W6_CM_TGT_TX_API_FIX",
        "wlan_cm_tgt_if_tx_api.c: fix vdev ref leak on !pdev, clamp PCL channel counts, remove spurious vdev ref release",
        [
            (
                """\tpdev = wlan_vdev_get_pdev(vdev);
\tif (!pdev) {
\t\tmlme_err("pdev object is NULL");
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\treturn status;
\t}""",
                """\t/* COS17_R7_W6_CM_TGT_TX_API_FIX */
\tpdev = wlan_vdev_get_pdev(vdev);
\tif (!pdev) {
\t\tmlme_err("pdev object is NULL");
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto end;
\t}""",
            ),
            (
                """\tweights = &pcl_req->chan_weights;
\tfor (i = 0; i < freq_list->num_channels; i++)
\t\tweights->saved_chan_list[i] = freq_list->freq[i];

\tweights->saved_num_chan = freq_list->num_channels;
\tif (pcl_req->clear_vdev_pcl)
\t\tweights->saved_num_chan = 0;

\tstatus = policy_mgr_get_valid_chan_weights(
\t\t\tpsoc, (struct policy_mgr_pcl_chan_weights *)weights,
\t\t\tPM_STA_MODE);

\tqdf_mem_free(freq_list);

\tfor (i = 0; i < weights->saved_num_chan; i++) {""",
                """\tweights = &pcl_req->chan_weights;
\tif (freq_list->num_channels > QDF_ARRAY_SIZE(weights->saved_chan_list))
\t\tfreq_list->num_channels =
\t\t\tQDF_ARRAY_SIZE(weights->saved_chan_list);
\tfor (i = 0; i < freq_list->num_channels; i++)
\t\tweights->saved_chan_list[i] = freq_list->freq[i];

\tweights->saved_num_chan = freq_list->num_channels;
\tif (pcl_req->clear_vdev_pcl)
\t\tweights->saved_num_chan = 0;

\tstatus = policy_mgr_get_valid_chan_weights(
\t\t\tpsoc, (struct policy_mgr_pcl_chan_weights *)weights,
\t\t\tPM_STA_MODE);

\tqdf_mem_free(freq_list);

\tif (weights->saved_num_chan > QDF_ARRAY_SIZE(weights->weighed_valid_list))
\t\tweights->saved_num_chan =
\t\t\tQDF_ARRAY_SIZE(weights->weighed_valid_list);
\tfor (i = 0; i < weights->saved_num_chan; i++) {""",
            ),
            (
                """\troam_tx_ops = wlan_cm_roam_get_tx_ops_from_vdev(vdev);
\tif (!roam_tx_ops || !roam_tx_ops->send_roam_scan_offload_rssi_params) {
\t\tmlme_err("vdev %d send_roam_scan_offload_rssi_params is NULL",
\t\t\t vdev_id);
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_MLME_NB_ID);
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """\troam_tx_ops = wlan_cm_roam_get_tx_ops_from_vdev(vdev);
\tif (!roam_tx_ops || !roam_tx_ops->send_roam_scan_offload_rssi_params) {
\t\tmlme_err("vdev %d send_roam_scan_offload_rssi_params is NULL",
\t\t\t vdev_id);
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
        ],
    )

    # 32. components/wmi/src/wmi_unified_mc_cp_stats_tlv.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/wmi/src/wmi_unified_mc_cp_stats_tlv.c",
        "COS17_R7_W6_WMI_MC_CP_STATS_TLV_FIX",
        "wmi_unified_mc_cp_stats_tlv.c: validate TLV pointers & array bounds and drop unused data pointer",
        [
            (
                """\tuint8_t *data;
\twmi_rssi_stats *fw_rssi_stats;
\twmi_per_chain_rssi_stats *rssi_event;
\tWMI_UPDATE_STATS_EVENTID_param_tlvs *param_buf;

\tif (!evt_buf) {
\t\twmi_err("evt_buf is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\tparam_buf = (WMI_UPDATE_STATS_EVENTID_param_tlvs *) evt_buf;
\trssi_event = param_buf->chain_stats;

\tif (index >= rssi_event->num_per_chain_rssi_stats) {
\t\twmi_err("Invalid index: %u", index);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tdata = ((uint8_t *)(&rssi_event[1])) + WMI_TLV_HDR_SIZE;
\tfw_rssi_stats = &((wmi_rssi_stats *)data)[index];""",
                """\t/* COS17_R7_W6_WMI_MC_CP_STATS_TLV_FIX */
\twmi_rssi_stats *fw_rssi_stats;
\twmi_per_chain_rssi_stats *rssi_event;
\tWMI_UPDATE_STATS_EVENTID_param_tlvs *param_buf;

\tif (!evt_buf || !rssi_stats) {
\t\twmi_err("evt_buf or rssi_stats is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\tparam_buf = (WMI_UPDATE_STATS_EVENTID_param_tlvs *) evt_buf;
\trssi_event = param_buf->chain_stats;
\tif (!rssi_event || !param_buf->rssi_stats) {
\t\twmi_err("rssi_event or rssi_stats TLV is null");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tif (index >= rssi_event->num_per_chain_rssi_stats ||
\t    index >= param_buf->num_rssi_stats) {
\t\twmi_err("Invalid index: %u", index);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tfw_rssi_stats = &param_buf->rssi_stats[index];""",
            ),
            (
                """\tWMI_UPDATE_STATS_EVENTID_param_tlvs *param_buf;
\twmi_peer_extd2_stats *adv_stats;
\tint i;

\tparam_buf = (WMI_UPDATE_STATS_EVENTID_param_tlvs *)evt_buf;""",
                """\tWMI_UPDATE_STATS_EVENTID_param_tlvs *param_buf;
\twmi_peer_extd2_stats *adv_stats;
\tuint32_t i;

\tif (!evt_buf || !peer_adv_stats)
\t\treturn QDF_STATUS_E_INVAL;

\tparam_buf = (WMI_UPDATE_STATS_EVENTID_param_tlvs *)evt_buf;""",
            ),
            (
                """\tparam_buf = (WMI_PEER_STATS_INFO_EVENTID_param_tlvs *)evt_buf;
\tev_param = param_buf->fixed_param;

\tif (index < ev_param->num_peers) {""",
                """\tif (!evt_buf || !peer_stats_info)
\t\treturn QDF_STATUS_E_INVAL;

\tparam_buf = (WMI_PEER_STATS_INFO_EVENTID_param_tlvs *)evt_buf;
\tev_param = param_buf->fixed_param;
\tif (!ev_param || !param_buf->peer_stats_info)
\t\treturn QDF_STATUS_E_INVAL;

\tif (index < ev_param->num_peers &&
\t    index < param_buf->num_peer_stats_info) {""",
            ),
        ],
    )

    # 33. components/wmi/src/wmi_unified_roam_tlv.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/wmi/src/wmi_unified_roam_tlv.c",
        "COS17_R7_W6_WMI_ROAM_TLV_FIX",
        "wmi_unified_roam_tlv.c: clamp PMK/FILS/r0kh/SSID/chan lengths and widen roam_invoke TLV length",
        [
            (
                """\tfor (i = 0; i < roam_req->num_ssid_white_list; i++) {
\t\tqdf_mem_copy(&ssid_ptr->ssid,
\t\t\t&roam_req->ssid_allowed_list[i].ssid,
\t\t\troam_req->ssid_allowed_list[i].length);
\t\tssid_ptr->ssid_len = roam_req->ssid_allowed_list[i].length;
\t\tssid_ptr++;
\t}""",
                """\t/* COS17_R7_W6_WMI_ROAM_TLV_FIX */
\tfor (i = 0; i < roam_req->num_ssid_white_list; i++) {
\t\tuint32_t ssid_len = roam_req->ssid_allowed_list[i].length;

\t\tif (ssid_len > sizeof(ssid_ptr->ssid))
\t\t\tssid_len = sizeof(ssid_ptr->ssid);
\t\tqdf_mem_copy(&ssid_ptr->ssid,
\t\t\t&roam_req->ssid_allowed_list[i].ssid,
\t\t\tssid_len);
\t\tssid_ptr->ssid_len = ssid_len;
\t\tssid_ptr++;
\t}""",
            ),
            (
                """\tu_int8_t *buf_ptr;
\tu_int16_t len, args_tlv_len;
\tuint32_t *channel_list;
\twmi_mac_addr *bssid_list;
\twmi_tlv_buf_len_param *buf_len_tlv;

\targs_tlv_len = (4 * WMI_TLV_HDR_SIZE) + sizeof(uint32_t) +""",
                """\tu_int8_t *buf_ptr;
\tuint32_t len, args_tlv_len;
\tuint32_t *channel_list;
\twmi_mac_addr *bssid_list;
\twmi_tlv_buf_len_param *buf_len_tlv;

\tif ((roaminvoke->frame_len && !roaminvoke->frame_buf) ||
\t    roaminvoke->frame_len > U32_MAX - 1024)
\t\treturn QDF_STATUS_E_INVAL;

\targs_tlv_len = (4 * WMI_TLV_HDR_SIZE) + sizeof(uint32_t) +""",
            ),
            (
                """\t/* copy frame after the header */
\tqdf_mem_copy(buf_ptr + WMI_TLV_HDR_SIZE,
\t\t     roaminvoke->frame_buf,
\t\t     roaminvoke->frame_len);""",
                """\t/* copy frame after the header */
\tif (roaminvoke->frame_len && roaminvoke->frame_buf)
\t\tqdf_mem_copy(buf_ptr + WMI_TLV_HDR_SIZE,
\t\t\t     roaminvoke->frame_buf,
\t\t\t     roaminvoke->frame_len);""",
            ),
            (
                """\tchan_len = params->weights->saved_num_chan;
\tlen = sizeof(*cmd) + WMI_TLV_HDR_SIZE + (chan_len * sizeof(uint32_t));""",
                """\tchan_len = params->weights->saved_num_chan;
\tif (chan_len > QDF_ARRAY_SIZE(params->weights->weighed_valid_list))
\t\tchan_len = QDF_ARRAY_SIZE(params->weights->weighed_valid_list);
\tlen = sizeof(*cmd) + WMI_TLV_HDR_SIZE + (chan_len * sizeof(uint32_t));""",
            ),
            (
                """\tstruct wlan_rso_11r_params *src_11r_params;
\tuint8_t *psk_msk, len;

\tsrc_11r_params = &roam_req->rso_11r_info;

\tif (akm == WMI_AUTH_FT_RSNA_FILS_SHA256 ||
\t    akm == WMI_AUTH_FT_RSNA_FILS_SHA384) {
\t\tpsk_msk = roam_req->fils_roam_config.fils_ft;
\t\tlen = roam_req->fils_roam_config.fils_ft_len;
\t} else {
\t\tpsk_msk = src_11r_params->psk_pmk;
\t\tlen = src_11r_params->pmk_len;
\t}

\t/*
\t * For SHA384 based akm, the pmk length is 48 bytes. So fill
\t * first 32 bytes in roam_offload_11r->psk_msk and the remaining
\t * bytes in roam_offload_11r->psk_msk_ext buffer
\t */
\troam_offload_11r->psk_msk_len = len > ROAM_OFFLOAD_PSK_MSK_BYTES ?
\t\t\t\t\tROAM_OFFLOAD_PSK_MSK_BYTES : len;
\tqdf_mem_copy(roam_offload_11r->psk_msk, psk_msk,
\t\t     roam_offload_11r->psk_msk_len);
\troam_offload_11r->psk_msk_ext_len = 0;

\tif (len > ROAM_OFFLOAD_PSK_MSK_BYTES) {
\t\troam_offload_11r->psk_msk_ext_len =
\t\t\t\t\tlen - roam_offload_11r->psk_msk_len;
\t\tqdf_mem_copy(roam_offload_11r->psk_msk_ext,
\t\t\t     &psk_msk[roam_offload_11r->psk_msk_len],
\t\t\t     roam_offload_11r->psk_msk_ext_len);
\t}""",
                """\tstruct wlan_rso_11r_params *src_11r_params;
\tuint8_t *psk_msk;
\tuint32_t len;

\tsrc_11r_params = &roam_req->rso_11r_info;

\tif (akm == WMI_AUTH_FT_RSNA_FILS_SHA256 ||
\t    akm == WMI_AUTH_FT_RSNA_FILS_SHA384) {
\t\tpsk_msk = roam_req->fils_roam_config.fils_ft;
\t\tlen = roam_req->fils_roam_config.fils_ft_len;
\t\tif (len > sizeof(roam_req->fils_roam_config.fils_ft))
\t\t\tlen = sizeof(roam_req->fils_roam_config.fils_ft);
\t} else {
\t\tpsk_msk = src_11r_params->psk_pmk;
\t\tlen = src_11r_params->pmk_len;
\t\tif (len > sizeof(src_11r_params->psk_pmk))
\t\t\tlen = sizeof(src_11r_params->psk_pmk);
\t}

\t/*
\t * For SHA384 based akm, the pmk length is 48 bytes. So fill
\t * first 32 bytes in roam_offload_11r->psk_msk and the remaining
\t * bytes in roam_offload_11r->psk_msk_ext buffer
\t */
\troam_offload_11r->psk_msk_len = len > ROAM_OFFLOAD_PSK_MSK_BYTES ?
\t\t\t\t\tROAM_OFFLOAD_PSK_MSK_BYTES : len;
\tqdf_mem_copy(roam_offload_11r->psk_msk, psk_msk,
\t\t     roam_offload_11r->psk_msk_len);
\troam_offload_11r->psk_msk_ext_len = 0;

\tif (len > ROAM_OFFLOAD_PSK_MSK_BYTES) {
\t\troam_offload_11r->psk_msk_ext_len =
\t\t\t\t\tlen - roam_offload_11r->psk_msk_len;
\t\tif (roam_offload_11r->psk_msk_ext_len >
\t\t    sizeof(roam_offload_11r->psk_msk_ext))
\t\t\troam_offload_11r->psk_msk_ext_len =
\t\t\t\tsizeof(roam_offload_11r->psk_msk_ext);
\t\tqdf_mem_copy(roam_offload_11r->psk_msk_ext,
\t\t\t     &psk_msk[roam_offload_11r->psk_msk_len],
\t\t\t     roam_offload_11r->psk_msk_ext_len);
\t}""",
            ),
            (
                """\terp_info->username_length = roam_fils_params->username_length;
\tqdf_mem_copy(erp_info->username, roam_fils_params->username,
\t\t     erp_info->username_length);

\terp_info->next_erp_seq_num = roam_fils_params->next_erp_seq_num;

\terp_info->rRk_length = roam_fils_params->rrk_length;
\tqdf_mem_copy(erp_info->rRk, roam_fils_params->rrk,
\t\t     erp_info->rRk_length);

\terp_info->rIk_length = roam_fils_params->rik_length;
\tqdf_mem_copy(erp_info->rIk, roam_fils_params->rik,
\t\t     erp_info->rIk_length);

\terp_info->realm_len = roam_fils_params->realm_len;
\tqdf_mem_copy(erp_info->realm, roam_fils_params->realm,
\t\t     erp_info->realm_len);""",
                """\terp_info->username_length = roam_fils_params->username_length;
\tif (erp_info->username_length > sizeof(erp_info->username))
\t\terp_info->username_length = sizeof(erp_info->username);
\tif (erp_info->username_length > sizeof(roam_fils_params->username))
\t\terp_info->username_length = sizeof(roam_fils_params->username);
\tqdf_mem_copy(erp_info->username, roam_fils_params->username,
\t\t     erp_info->username_length);

\terp_info->next_erp_seq_num = roam_fils_params->next_erp_seq_num;

\terp_info->rRk_length = roam_fils_params->rrk_length;
\tif (erp_info->rRk_length > sizeof(erp_info->rRk))
\t\terp_info->rRk_length = sizeof(erp_info->rRk);
\tif (erp_info->rRk_length > sizeof(roam_fils_params->rrk))
\t\terp_info->rRk_length = sizeof(roam_fils_params->rrk);
\tqdf_mem_copy(erp_info->rRk, roam_fils_params->rrk,
\t\t     erp_info->rRk_length);

\terp_info->rIk_length = roam_fils_params->rik_length;
\tif (erp_info->rIk_length > sizeof(erp_info->rIk))
\t\terp_info->rIk_length = sizeof(erp_info->rIk);
\tif (erp_info->rIk_length > sizeof(roam_fils_params->rik))
\t\terp_info->rIk_length = sizeof(roam_fils_params->rik);
\tqdf_mem_copy(erp_info->rIk, roam_fils_params->rik,
\t\t     erp_info->rIk_length);

\terp_info->realm_len = roam_fils_params->realm_len;
\tif (erp_info->realm_len > sizeof(erp_info->realm))
\t\terp_info->realm_len = sizeof(erp_info->realm);
\tif (erp_info->realm_len > sizeof(roam_fils_params->realm))
\t\terp_info->realm_len = sizeof(roam_fils_params->realm);
\tqdf_mem_copy(erp_info->realm, roam_fils_params->realm,
\t\t     erp_info->realm_len);""",
            ),
            (
                """\t\t\troam_offload_11r->r0kh_id_len =
\t\t\t\tsrc_11r_info->r0kh_id_length;
\t\t\tqdf_mem_copy(roam_offload_11r->r0kh_id,
\t\t\t\t     src_11r_info->r0kh_id,
\t\t\t\t     src_11r_info->r0kh_id_length);""",
                """\t\t\troam_offload_11r->r0kh_id_len =
\t\t\t\tsrc_11r_info->r0kh_id_length;
\t\t\tif (roam_offload_11r->r0kh_id_len >
\t\t\t    sizeof(roam_offload_11r->r0kh_id))
\t\t\t\troam_offload_11r->r0kh_id_len =
\t\t\t\t\tsizeof(roam_offload_11r->r0kh_id);
\t\t\tif (roam_offload_11r->r0kh_id_len >
\t\t\t    sizeof(src_11r_info->r0kh_id))
\t\t\t\troam_offload_11r->r0kh_id_len =
\t\t\t\t\tsizeof(src_11r_info->r0kh_id);
\t\t\tqdf_mem_copy(roam_offload_11r->r0kh_id,
\t\t\t\t     src_11r_info->r0kh_id,
\t\t\t\t     roam_offload_11r->r0kh_id_len);""",
            ),
            (
                """\t\t\troam_offload_11i->pmk_ext_len =
\t\t\t    src_11i_info->pmk_len > ROAM_OFFLOAD_PMK_BYTES ?
\t\t\t    ROAM_OFFLOAD_PMK_EXT_BYTES : 0;
\t\t\tqdf_mem_copy(
\t\t\t\troam_offload_11i->pmk_ext,
\t\t\t\t&src_11i_info->psk_pmk[ROAM_OFFLOAD_PMK_BYTES],
\t\t\t\troam_offload_11i->pmk_ext_len);""",
                """\t\t\tif (src_11i_info->pmk_len > ROAM_OFFLOAD_PMK_BYTES) {
\t\t\t\troam_offload_11i->pmk_ext_len =
\t\t\t\t\tsrc_11i_info->pmk_len -
\t\t\t\t\tROAM_OFFLOAD_PMK_BYTES;
\t\t\t\tif (roam_offload_11i->pmk_ext_len >
\t\t\t\t    sizeof(roam_offload_11i->pmk_ext))
\t\t\t\t\troam_offload_11i->pmk_ext_len =
\t\t\t\t\t\tsizeof(roam_offload_11i->pmk_ext);
\t\t\t\tif (roam_offload_11i->pmk_ext_len >
\t\t\t\t    sizeof(src_11i_info->psk_pmk) -
\t\t\t\t    ROAM_OFFLOAD_PMK_BYTES)
\t\t\t\t\troam_offload_11i->pmk_ext_len =
\t\t\t\t\t\tsizeof(src_11i_info->psk_pmk) -
\t\t\t\t\t\tROAM_OFFLOAD_PMK_BYTES;
\t\t\t\tqdf_mem_copy(
\t\t\t\t\troam_offload_11i->pmk_ext,
\t\t\t\t\t&src_11i_info->psk_pmk[
\t\t\t\t\t\tROAM_OFFLOAD_PMK_BYTES],
\t\t\t\t\troam_offload_11i->pmk_ext_len);
\t\t\t} else {
\t\t\t\troam_offload_11i->pmk_ext_len = 0;
\t\t\t}""",
            ),
            (
                """\tprofile->ssid.ssid_len = ap_profile->profile.ssid.length;
\tqdf_mem_copy(profile->ssid.ssid, ap_profile->profile.ssid.ssid,
\t\t     profile->ssid.ssid_len);""",
                """\tprofile->ssid.ssid_len = ap_profile->profile.ssid.length;
\tif (profile->ssid.ssid_len > sizeof(profile->ssid.ssid))
\t\tprofile->ssid.ssid_len = sizeof(profile->ssid.ssid);
\tqdf_mem_copy(profile->ssid.ssid, ap_profile->profile.ssid.ssid,
\t\t     profile->ssid.ssid_len);""",
            ),
            (
                """\tuint8_t chan_count = rso_ch_info->chan_count;
\tuint32_t *chan_list = rso_ch_info->chan_freq_list;

\t/* Channel list is a table of 2 TLV's */""",
                """\tuint8_t chan_count = rso_ch_info->chan_count;
\tuint32_t *chan_list = rso_ch_info->chan_freq_list;

\tif (chan_count > QDF_ARRAY_SIZE(rso_ch_info->chan_freq_list))
\t\tchan_count = QDF_ARRAY_SIZE(rso_ch_info->chan_freq_list);
\tif (chan_count > WMI_ROAM_MAX_CHANNELS)
\t\tchan_count = WMI_ROAM_MAX_CHANNELS;

\t/* Channel list is a table of 2 TLV's */""",
            ),
            (
                """\t\tneighbor_report_offload->ssid.ssid_len =
\t\t\tparams->neighbor_report_params.ssid.length;
\t\tqdf_mem_copy(neighbor_report_offload->ssid.ssid,
\t\t\t     &params->neighbor_report_params.ssid.ssid,
\t\t\t     neighbor_report_offload->ssid.ssid_len);""",
                """\t\tneighbor_report_offload->ssid.ssid_len =
\t\t\tparams->neighbor_report_params.ssid.length;
\t\tif (neighbor_report_offload->ssid.ssid_len >
\t\t    sizeof(neighbor_report_offload->ssid.ssid))
\t\t\tneighbor_report_offload->ssid.ssid_len =
\t\t\t\tsizeof(neighbor_report_offload->ssid.ssid);
\t\tqdf_mem_copy(neighbor_report_offload->ssid.ssid,
\t\t\t     &params->neighbor_report_params.ssid.ssid,
\t\t\t     neighbor_report_offload->ssid.ssid_len);""",
            ),
            (
                """\tcmd->ssid.ssid_len = params->ssid.length;
\tqdf_mem_copy(cmd->ssid.ssid, &params->ssid.ssid, cmd->ssid.ssid_len);""",
                """\tcmd->ssid.ssid_len = params->ssid.length;
\tif (cmd->ssid.ssid_len > sizeof(cmd->ssid.ssid))
\t\tcmd->ssid.ssid_len = sizeof(cmd->ssid.ssid);
\tqdf_mem_copy(cmd->ssid.ssid, &params->ssid.ssid, cmd->ssid.ssid_len);""",
            ),
        ],
    )

    # 34. os_if/cp_stats/src/wlan_cfg80211_mc_cp_stats.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/os_if/cp_stats/src/wlan_cfg80211_mc_cp_stats.c",
        "COS17_R7_W6_OSIF_MC_CP_STATS_FIX",
        "wlan_cfg80211_mc_cp_stats.c: fix 3 TWT OOM leaks, NULL & U32_MAX overflow checks in callbacks, and set *errno on big_data early returns",
        [
            (
                """\tif (!ev->peer_stats) {
\t\tosif_err("no peer stats");
\t\tgoto get_peer_rssi_cb_fail;
\t}

\tpriv = osif_request_priv(request);
\trssi_size = sizeof(*ev->peer_stats) * ev->num_peer_stats;""",
                """\t/* COS17_R7_W6_OSIF_MC_CP_STATS_FIX */
\tif (!ev || !ev->peer_stats || !ev->num_peer_stats ||
\t    ev->num_peer_stats > U32_MAX / sizeof(*ev->peer_stats)) {
\t\tosif_err("no peer stats");
\t\tgoto get_peer_rssi_cb_fail;
\t}

\tpriv = osif_request_priv(request);
\trssi_size = sizeof(*ev->peer_stats) * ev->num_peer_stats;""",
            ),
            (
                """\tpriv = osif_request_priv(request);
\tsummary_size = sizeof(*ev->vdev_summary_stats) * ev->num_summary_stats;
\trssi_size = sizeof(*ev->vdev_chain_rssi) * ev->num_chain_rssi_stats;
\tpeer_adv_size = sizeof(*ev->peer_adv_stats) * ev->num_peer_adv_stats;

\tif (summary_size == 0 || rssi_size == 0) {
\t\tosif_err("Invalid stats, summary %d rssi %d",
\t\t\t summary_size, rssi_size);
\t\tgoto station_stats_cb_fail;
\t}
\tif (priv->vdev_summary_stats || priv->vdev_chain_rssi ||
\t    priv->peer_adv_stats) {
\t\tosif_err("invalid context cookie %pK request %pK",
\t\t\t cookie, request);
\t\tgoto station_stats_cb_fail;
\t}

\tpriv->vdev_summary_stats = qdf_mem_malloc(summary_size);
\tif (!priv->vdev_summary_stats)
\t\tgoto station_stats_cb_fail;

\tpriv->vdev_chain_rssi = qdf_mem_malloc(rssi_size);
\tif (!priv->vdev_chain_rssi)
\t\tgoto station_stats_cb_fail;

\tif (peer_adv_size) {
\t\tpriv->peer_adv_stats = qdf_mem_malloc(peer_adv_size);
\t\tif (!priv->peer_adv_stats)
\t\t\tgoto station_stats_cb_fail;

\t\tqdf_mem_copy(priv->peer_adv_stats, ev->peer_adv_stats,
\t\t\t     peer_adv_size);
\t}

\tpriv->num_summary_stats = ev->num_summary_stats;
\tpriv->num_chain_rssi_stats = ev->num_chain_rssi_stats;
\tpriv->tx_rate = ev->tx_rate;
\tpriv->rx_rate = ev->rx_rate;
\tpriv->tx_rate_flags = ev->tx_rate_flags;
\tpriv->num_peer_adv_stats = ev->num_peer_adv_stats;""",
                """\tif (!ev || !ev->vdev_summary_stats || !ev->num_summary_stats ||
\t    !ev->vdev_chain_rssi || !ev->num_chain_rssi_stats ||
\t    ev->num_summary_stats > U32_MAX / sizeof(*ev->vdev_summary_stats) ||
\t    ev->num_chain_rssi_stats > U32_MAX / sizeof(*ev->vdev_chain_rssi) ||
\t    ev->num_peer_adv_stats > U32_MAX / sizeof(*ev->peer_adv_stats)) {
\t\tosif_err("Invalid station stats event");
\t\tgoto station_stats_cb_fail;
\t}

\tpriv = osif_request_priv(request);
\tsummary_size = sizeof(*ev->vdev_summary_stats) * ev->num_summary_stats;
\trssi_size = sizeof(*ev->vdev_chain_rssi) * ev->num_chain_rssi_stats;
\tpeer_adv_size = ev->peer_adv_stats ?
\t\tsizeof(*ev->peer_adv_stats) * ev->num_peer_adv_stats : 0;

\tif (summary_size == 0 || rssi_size == 0) {
\t\tosif_err("Invalid stats, summary %d rssi %d",
\t\t\t summary_size, rssi_size);
\t\tgoto station_stats_cb_fail;
\t}
\tif (priv->vdev_summary_stats || priv->vdev_chain_rssi ||
\t    priv->peer_adv_stats) {
\t\tosif_err("invalid context cookie %pK request %pK",
\t\t\t cookie, request);
\t\tgoto station_stats_cb_fail;
\t}

\tpriv->vdev_summary_stats = qdf_mem_malloc(summary_size);
\tif (!priv->vdev_summary_stats)
\t\tgoto station_stats_cb_fail;

\tpriv->vdev_chain_rssi = qdf_mem_malloc(rssi_size);
\tif (!priv->vdev_chain_rssi)
\t\tgoto station_stats_cb_fail;

\tif (peer_adv_size) {
\t\tpriv->peer_adv_stats = qdf_mem_malloc(peer_adv_size);
\t\tif (!priv->peer_adv_stats)
\t\t\tgoto station_stats_cb_fail;

\t\tqdf_mem_copy(priv->peer_adv_stats, ev->peer_adv_stats,
\t\t\t     peer_adv_size);
\t}

\tpriv->num_summary_stats = ev->num_summary_stats;
\tpriv->num_chain_rssi_stats = ev->num_chain_rssi_stats;
\tpriv->tx_rate = ev->tx_rate;
\tpriv->rx_rate = ev->rx_rate;
\tpriv->tx_rate_flags = ev->tx_rate_flags;
\tpriv->num_peer_adv_stats = peer_adv_size ? ev->num_peer_adv_stats : 0;""",
            ),
            (
                """static void get_twt_infra_cp_stats(struct infra_cp_stats_event *ev,
\t\t\t\t   struct infra_cp_stats_event *priv)

{
\tpriv->num_twt_infra_cp_stats = ev->num_twt_infra_cp_stats;""",
                """static void get_twt_infra_cp_stats(struct infra_cp_stats_event *ev,
\t\t\t\t   struct infra_cp_stats_event *priv)

{
\tif (!ev || !priv || !ev->twt_infra_cp_stats ||
\t    !priv->twt_infra_cp_stats)
\t\treturn;

\tpriv->num_twt_infra_cp_stats = ev->num_twt_infra_cp_stats;""",
            ),
            (
                """\tpriv = osif_request_priv(request);

\tpriv->action = ev->action;
\tpriv->request_id = ev->request_id;
\tpriv->status = ev->status;
\tget_twt_infra_cp_stats(ev, priv);""",
                """\tif (!ev) {
\t\tosif_err("infra cp stats event is null");
\t\tosif_request_complete(request);
\t\tosif_request_put(request);
\t\treturn;
\t}

\tpriv = osif_request_priv(request);

\tpriv->action = ev->action;
\tpriv->request_id = ev->request_id;
\tpriv->status = ev->status;
\tget_twt_infra_cp_stats(ev, priv);""",
            ),
            (
                """\tout->twt_infra_cp_stats =
\t\t\tqdf_mem_malloc(sizeof(*out->twt_infra_cp_stats));
\tif (!out->twt_infra_cp_stats) {
\t\t*errno = -ENOMEM;
\t\treturn NULL;
\t}

\trequest = osif_request_alloc(&params);
\tif (!request) {
\t\tqdf_mem_free(out);
\t\t*errno = -ENOMEM;
\t\treturn NULL;
\t}

\tcookie = osif_request_cookie(request);
\tpriv = osif_request_priv(request);

\tpriv->twt_infra_cp_stats =
\t\t\tqdf_mem_malloc(sizeof(*priv->twt_infra_cp_stats));
\tif (!priv->twt_infra_cp_stats) {
\t\t*errno = -ENOMEM;
\t\treturn NULL;
\t}""",
                """\tout->twt_infra_cp_stats =
\t\t\tqdf_mem_malloc(sizeof(*out->twt_infra_cp_stats));
\tif (!out->twt_infra_cp_stats) {
\t\tqdf_mem_free(out);
\t\t*errno = -ENOMEM;
\t\treturn NULL;
\t}

\trequest = osif_request_alloc(&params);
\tif (!request) {
\t\twlan_cfg80211_mc_infra_cp_stats_free_stats_event(out);
\t\t*errno = -ENOMEM;
\t\treturn NULL;
\t}

\tcookie = osif_request_cookie(request);
\tpriv = osif_request_priv(request);

\tpriv->twt_infra_cp_stats =
\t\t\tqdf_mem_malloc(sizeof(*priv->twt_infra_cp_stats));
\tif (!priv->twt_infra_cp_stats) {
\t\t*errno = -ENOMEM;
\t\tgoto get_twt_stats_fail;
\t}""",
            ),
            (
                """\thdd_ctx = cds_get_context(QDF_MODULE_ID_HDD);
\tif (wlan_hdd_validate_context(hdd_ctx))
\t\treturn NULL;

\tout = qdf_mem_malloc(sizeof(*out));
\tif (!out)
\t\treturn NULL;

\trequest = osif_request_alloc(&params);
\tif (!request) {
\t\tqdf_mem_free(out);
\t\treturn NULL;
\t}""",
                """\thdd_ctx = cds_get_context(QDF_MODULE_ID_HDD);
\tif (wlan_hdd_validate_context(hdd_ctx)) {
\t\t*errno = -EINVAL;
\t\treturn NULL;
\t}

\tout = qdf_mem_malloc(sizeof(*out));
\tif (!out) {
\t\t*errno = -ENOMEM;
\t\treturn NULL;
\t}

\trequest = osif_request_alloc(&params);
\tif (!request) {
\t\tqdf_mem_free(out);
\t\t*errno = -ENOMEM;
\t\treturn NULL;
\t}""",
            ),
            (
                """\tpriv = osif_request_priv(request);
\tpeer_stats_info_size = sizeof(*ev->peer_stats_info_ext) *
\t\t\t       ev->num_peer_stats_info_ext;

\tif (priv->peer_stats_info_ext) {""",
                """\tif (!ev || !ev->peer_stats_info_ext || !ev->num_peer_stats_info_ext ||
\t    ev->num_peer_stats_info_ext >
\t    U32_MAX / sizeof(*ev->peer_stats_info_ext)) {
\t\tosif_err("Invalid peer stats info event");
\t\tgoto peer_stats_cb_fail;
\t}

\tpriv = osif_request_priv(request);
\tpeer_stats_info_size = sizeof(*ev->peer_stats_info_ext) *
\t\t\t       ev->num_peer_stats_info_ext;

\tif (priv->peer_stats_info_ext) {""",
            ),
            (
                """\tpriv = osif_request_priv(request);
\tpeer_adv_size = sizeof(*ev->peer_adv_stats) * ev->num_peer_adv_stats;

\tif (peer_adv_size) {
\t\tpriv->peer_adv_stats = qdf_mem_malloc(peer_adv_size);
\t\tif (!priv->peer_adv_stats)
\t\t\tgoto station_adv_stats_cb_fail;

\t\tqdf_mem_copy(priv->peer_adv_stats, ev->peer_adv_stats,
\t\t\t     peer_adv_size);
\t}
\tpriv->num_peer_adv_stats = ev->num_peer_adv_stats;""",
                """\tif (!ev ||
\t    ev->num_peer_adv_stats > U32_MAX / sizeof(*ev->peer_adv_stats))
\t\tgoto station_adv_stats_cb_fail;

\tpriv = osif_request_priv(request);
\tpeer_adv_size = ev->peer_adv_stats ?
\t\tsizeof(*ev->peer_adv_stats) * ev->num_peer_adv_stats : 0;

\tif (peer_adv_size) {
\t\tpriv->peer_adv_stats = qdf_mem_malloc(peer_adv_size);
\t\tif (!priv->peer_adv_stats)
\t\t\tgoto station_adv_stats_cb_fail;

\t\tqdf_mem_copy(priv->peer_adv_stats, ev->peer_adv_stats,
\t\t\t     peer_adv_size);
\t\tpriv->num_peer_adv_stats = ev->num_peer_adv_stats;
\t}""",
            ),
        ],
    )

    # 35. os_if/interop_issues_ap/src/wlan_cfg80211_interop_issues_ap.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/os_if/interop_issues_ap/src/wlan_cfg80211_interop_issues_ap.c",
        "COS17_R7_W6_OSIF_INTEROP_AP_FIX",
        "wlan_cfg80211_interop_issues_ap.c: check FTM mode before hdd_objmgr_get_vdev to avoid vdev ref leak",
        [
            (
                """\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (QDF_GLOBAL_FTM_MODE == hdd_get_conparam()) {
\t\thdd_err("Command not allowed in FTM mode");
\t\treturn -EPERM;
\t}""",
                """\t/* COS17_R7_W6_OSIF_INTEROP_AP_FIX */
\tif (QDF_GLOBAL_FTM_MODE == hdd_get_conparam()) {
\t\thdd_err("Command not allowed in FTM mode");
\t\treturn -EPERM;
\t}

\tvdev = hdd_objmgr_get_vdev(adapter);""",
            ),
        ],
    )

    # 36. os_if/nan/src/os_if_nan.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/os_if/nan/src/os_if_nan.c",
        "COS17_R7_W6_OSIF_NAN_FIX",
        "os_if_nan.c: guard wdev->netdev NULL, read ifname under lock, clamp channel/ndp arrays, fix sch_update len & skb leak, init fine_time_meas_cap",
        [
            (
                """\tif (!osif_priv->wdev) {
\t\twlan_vdev_obj_unlock(vdev);
\t\treturn;
\t}

\tif (!qdf_str_cmp(osif_priv->wdev->netdev->name, filter->ifname))""",
                """\t/* COS17_R7_W6_OSIF_NAN_FIX */
\tif (!osif_priv->wdev || !osif_priv->wdev->netdev) {
\t\twlan_vdev_obj_unlock(vdev);
\t\treturn;
\t}

\tif (!qdf_str_cmp(osif_priv->wdev->netdev->name, filter->ifname))""",
            ),
            (
                """static const uint8_t *os_if_ndi_get_if_name(struct wlan_objmgr_vdev *vdev)
{
\tstruct vdev_osif_priv *osif_priv;

\twlan_vdev_obj_lock(vdev);

\tosif_priv = wlan_vdev_get_ospriv(vdev);
\tif (!osif_priv) {
\t\twlan_vdev_obj_unlock(vdev);
\t\treturn NULL;
\t}

\tif (!osif_priv->wdev) {
\t\twlan_vdev_obj_unlock(vdev);
\t\treturn NULL;
\t}

\twlan_vdev_obj_unlock(vdev);

\treturn osif_priv->wdev->netdev->name;
}""",
                """static const uint8_t *os_if_ndi_get_if_name(struct wlan_objmgr_vdev *vdev)
{
\tstruct vdev_osif_priv *osif_priv;
\tconst uint8_t *ifname;

\twlan_vdev_obj_lock(vdev);

\tosif_priv = wlan_vdev_get_ospriv(vdev);
\tif (!osif_priv) {
\t\twlan_vdev_obj_unlock(vdev);
\t\treturn NULL;
\t}

\tif (!osif_priv->wdev || !osif_priv->wdev->netdev) {
\t\twlan_vdev_obj_unlock(vdev);
\t\treturn NULL;
\t}

\tifname = osif_priv->wdev->netdev->name;
\twlan_vdev_obj_unlock(vdev);

\treturn ifname;
}""",
            ),
            (
                """static int os_if_nan_process_ndp_responder_req(struct wlan_objmgr_psoc *psoc,
\t\t\t\t\t       struct nlattr **tb,
\t\t\t\t\t       struct wireless_dev *wdev)
{
\tstruct osif_vdev_sync *vdev_sync;
\tint errno;

\terrno = osif_vdev_sync_op_start(wdev->netdev, &vdev_sync);""",
                """static int os_if_nan_process_ndp_responder_req(struct wlan_objmgr_psoc *psoc,
\t\t\t\t\t       struct nlattr **tb,
\t\t\t\t\t       struct wireless_dev *wdev)
{
\tstruct osif_vdev_sync *vdev_sync;
\tint errno;

\tif (!wdev || !wdev->netdev)
\t\treturn -EINVAL;

\terrno = osif_vdev_sync_op_start(wdev->netdev, &vdev_sync);""",
            ),
            (
                """\tif (ndp_confirm->num_channels)
\t\tdata_len += ndp_confirm->num_channels *
\t\t\t\tnla_total_size(ch_info_len);

\treturn data_len;
}

static QDF_STATUS os_if_ndp_confirm_pack_ch_info(struct sk_buff *event,
\t\t\t\tstruct nan_datapath_confirm_event *ndp_confirm)
{
\tint idx = 0;
\tstruct nlattr *ch_array, *ch_element;

\tif (!ndp_confirm->num_channels)
\t\treturn QDF_STATUS_SUCCESS;

\tch_array = nla_nest_start(event, QCA_WLAN_VENDOR_ATTR_NDP_CHANNEL_INFO);
\tif (!ch_array)
\t\treturn QDF_STATUS_E_FAULT;

\tfor (idx = 0; idx < ndp_confirm->num_channels; idx++) {""",
                """\tif (ndp_confirm->num_channels) {
\t\tuint32_t num_ch = ndp_confirm->num_channels;

\t\tif (num_ch > QDF_ARRAY_SIZE(ndp_confirm->ch))
\t\t\tnum_ch = QDF_ARRAY_SIZE(ndp_confirm->ch);
\t\tdata_len += nla_total_size(num_ch *
\t\t\t\t\t   nla_total_size(ch_info_len));
\t}

\treturn data_len;
}

static QDF_STATUS os_if_ndp_confirm_pack_ch_info(struct sk_buff *event,
\t\t\t\tstruct nan_datapath_confirm_event *ndp_confirm)
{
\tuint32_t idx = 0;
\tuint32_t num_channels;
\tstruct nlattr *ch_array, *ch_element;

\tnum_channels = ndp_confirm->num_channels;
\tif (num_channels > QDF_ARRAY_SIZE(ndp_confirm->ch))
\t\tnum_channels = QDF_ARRAY_SIZE(ndp_confirm->ch);
\tif (!num_channels)
\t\treturn QDF_STATUS_SUCCESS;

\tch_array = nla_nest_start(event, QCA_WLAN_VENDOR_ATTR_NDP_CHANNEL_INFO);
\tif (!ch_array)
\t\treturn QDF_STATUS_E_FAULT;

\tfor (idx = 0; idx < num_channels; idx++) {""",
            ),
            (
                """\tif (!end_ind) {
\t\tosif_err("Invalid ndp end indication");
\t\treturn;
\t}

\tndp_instance_array = qdf_mem_malloc(end_ind->num_ndp_ids *""",
                """\tif (!end_ind || !os_priv || !end_ind->num_ndp_ids ||
\t    end_ind->num_ndp_ids > U32_MAX / sizeof(*ndp_instance_array)) {
\t\tosif_err("Invalid ndp end indication");
\t\treturn;
\t}

\tndp_instance_array = qdf_mem_malloc(end_ind->num_ndp_ids *""",
            ),
            (
                """\tactive_peers--;
\tucfg_nan_set_active_peers(vdev, active_peers);""",
                """\tif (active_peers)
\t\tactive_peers--;
\tucfg_nan_set_active_peers(vdev, active_peers);""",
            ),
            (
                """\tif (sch_update->num_ndp_instances)
\t\tdata_len += nla_total_size(sch_update->num_ndp_instances *
\t\t\t\t\t   sizeof(uint32_t));
\tdata_len += nla_total_size(vendor_attr_policy[
\t\t\tQCA_WLAN_VENDOR_ATTR_NDP_SCHEDULE_UPDATE_REASON].len);
\tdata_len += nla_total_size(vendor_attr_policy[
\t\t\tQCA_WLAN_VENDOR_ATTR_NDP_NUM_CHANNELS].len);
\t/* ch_info is a nested array of following attributes */
\tch_info_len += nla_total_size(
\t\tvendor_attr_policy[QCA_WLAN_VENDOR_ATTR_NDP_CHANNEL].len);
\tch_info_len += nla_total_size(
\t\tvendor_attr_policy[QCA_WLAN_VENDOR_ATTR_NDP_CHANNEL_WIDTH].len);
\tch_info_len += nla_total_size(
\t\tvendor_attr_policy[QCA_WLAN_VENDOR_ATTR_NDP_NSS].len);

\tif (sch_update->num_ndp_instances)
\t\tdata_len += sch_update->num_ndp_instances *
\t\t\t\t\t\tnla_total_size(ch_info_len);

\treturn data_len;
}

static QDF_STATUS os_if_ndp_sch_update_pack_ch_info(struct sk_buff *event,
\t\t\tstruct nan_datapath_sch_update_event *sch_update)
{
\tint idx = 0;
\tstruct nlattr *ch_array, *ch_element;

\tosif_debug("num_ch: %d", sch_update->num_channels);
\tif (!sch_update->num_channels)
\t\treturn QDF_STATUS_SUCCESS;

\tch_array = nla_nest_start(event, QCA_WLAN_VENDOR_ATTR_NDP_CHANNEL_INFO);
\tif (!ch_array)
\t\treturn QDF_STATUS_E_FAULT;

\tfor (idx = 0; idx < sch_update->num_channels; idx++) {""",
                """\tif (sch_update->num_ndp_instances) {
\t\tuint32_t num_inst = sch_update->num_ndp_instances;

\t\tif (num_inst > QDF_ARRAY_SIZE(sch_update->ndp_instances))
\t\t\tnum_inst = QDF_ARRAY_SIZE(sch_update->ndp_instances);
\t\tdata_len += nla_total_size(num_inst * sizeof(uint32_t));
\t}
\tdata_len += nla_total_size(vendor_attr_policy[
\t\t\tQCA_WLAN_VENDOR_ATTR_NDP_SCHEDULE_UPDATE_REASON].len);
\tdata_len += nla_total_size(vendor_attr_policy[
\t\t\tQCA_WLAN_VENDOR_ATTR_NDP_NUM_CHANNELS].len);
\t/* ch_info is a nested array of following attributes */
\tch_info_len += nla_total_size(
\t\tvendor_attr_policy[QCA_WLAN_VENDOR_ATTR_NDP_CHANNEL].len);
\tch_info_len += nla_total_size(
\t\tvendor_attr_policy[QCA_WLAN_VENDOR_ATTR_NDP_CHANNEL_WIDTH].len);
\tch_info_len += nla_total_size(
\t\tvendor_attr_policy[QCA_WLAN_VENDOR_ATTR_NDP_NSS].len);

\tif (sch_update->num_channels) {
\t\tuint32_t num_ch = sch_update->num_channels;

\t\tif (num_ch > QDF_ARRAY_SIZE(sch_update->ch))
\t\t\tnum_ch = QDF_ARRAY_SIZE(sch_update->ch);
\t\tdata_len += nla_total_size(num_ch *
\t\t\t\t\t   nla_total_size(ch_info_len));
\t}

\treturn data_len;
}

static QDF_STATUS os_if_ndp_sch_update_pack_ch_info(struct sk_buff *event,
\t\t\tstruct nan_datapath_sch_update_event *sch_update)
{
\tuint32_t idx = 0;
\tuint32_t num_channels;
\tstruct nlattr *ch_array, *ch_element;

\tnum_channels = sch_update->num_channels;
\tif (num_channels > QDF_ARRAY_SIZE(sch_update->ch))
\t\tnum_channels = QDF_ARRAY_SIZE(sch_update->ch);
\tosif_debug("num_ch: %u", num_channels);
\tif (!num_channels)
\t\treturn QDF_STATUS_SUCCESS;

\tch_array = nla_nest_start(event, QCA_WLAN_VENDOR_ATTR_NDP_CHANNEL_INFO);
\tif (!ch_array)
\t\treturn QDF_STATUS_E_FAULT;

\tfor (idx = 0; idx < num_channels; idx++) {""",
            ),
            (
                """\tint idx = 0;
\tconst uint8_t *ifname;
\tQDF_STATUS status;
\tuint32_t data_len;
\tuint8_t ifname_len;
\tstruct sk_buff *vendor_event;
\tstruct nan_datapath_sch_update_event *sch_update = ind;
\tstruct wlan_objmgr_pdev *pdev = wlan_vdev_get_pdev(vdev);
\tstruct pdev_osif_priv *os_priv = wlan_pdev_get_ospriv(pdev);

\tif (!sch_update) {
\t\tosif_err("Invalid sch update params");
\t\treturn;
\t}""",
                """\tuint32_t idx = 0;
\tuint32_t num_ndp_instances, num_channels;
\tconst uint8_t *ifname;
\tQDF_STATUS status;
\tuint32_t data_len;
\tuint8_t ifname_len;
\tstruct sk_buff *vendor_event;
\tstruct nan_datapath_sch_update_event *sch_update = ind;
\tstruct wlan_objmgr_pdev *pdev = wlan_vdev_get_pdev(vdev);
\tstruct pdev_osif_priv *os_priv = wlan_pdev_get_ospriv(pdev);

\tif (!sch_update || !os_priv) {
\t\tosif_err("Invalid sch update params");
\t\treturn;
\t}

\tnum_ndp_instances = sch_update->num_ndp_instances;
\tif (num_ndp_instances > QDF_ARRAY_SIZE(sch_update->ndp_instances))
\t\tnum_ndp_instances = QDF_ARRAY_SIZE(sch_update->ndp_instances);
\tnum_channels = sch_update->num_channels;
\tif (num_channels > QDF_ARRAY_SIZE(sch_update->ch))
\t\tnum_channels = QDF_ARRAY_SIZE(sch_update->ch);""",
            ),
            (
                """\tif (nla_put(vendor_event, QCA_WLAN_VENDOR_ATTR_NDP_INSTANCE_ID_ARRAY,
\t\t    sch_update->num_ndp_instances * sizeof(uint32_t),
\t\t    sch_update->ndp_instances))
\t\tgoto ndp_sch_ind_nla_failed;

\tif (nla_put_u32(vendor_event,
\t\t\tQCA_WLAN_VENDOR_ATTR_NDP_SCHEDULE_UPDATE_REASON,
\t\t\tsch_update->flags))
\t\tgoto ndp_sch_ind_nla_failed;

\tif (nla_put_u32(vendor_event, QCA_WLAN_VENDOR_ATTR_NDP_NUM_CHANNELS,
\t\t\tsch_update->num_channels))
\t\tgoto ndp_sch_ind_nla_failed;

\tstatus = os_if_ndp_sch_update_pack_ch_info(vendor_event, sch_update);
\tif (QDF_IS_STATUS_ERROR(status))
\t\tgoto ndp_sch_ind_nla_failed;

\tosif_debug("Flags: %d, num_instance_id: %d", sch_update->flags,
\t\t   sch_update->num_ndp_instances);

\tfor (idx = 0; idx < sch_update->num_ndp_instances; idx++)""",
                """\tif (nla_put(vendor_event, QCA_WLAN_VENDOR_ATTR_NDP_INSTANCE_ID_ARRAY,
\t\t    num_ndp_instances * sizeof(uint32_t),
\t\t    sch_update->ndp_instances))
\t\tgoto ndp_sch_ind_nla_failed;

\tif (nla_put_u32(vendor_event,
\t\t\tQCA_WLAN_VENDOR_ATTR_NDP_SCHEDULE_UPDATE_REASON,
\t\t\tsch_update->flags))
\t\tgoto ndp_sch_ind_nla_failed;

\tif (nla_put_u32(vendor_event, QCA_WLAN_VENDOR_ATTR_NDP_NUM_CHANNELS,
\t\t\tnum_channels))
\t\tgoto ndp_sch_ind_nla_failed;

\tstatus = os_if_ndp_sch_update_pack_ch_info(vendor_event, sch_update);
\tif (QDF_IS_STATUS_ERROR(status))
\t\tgoto ndp_sch_ind_nla_failed;

\tosif_debug("Flags: %d, num_instance_id: %u", sch_update->flags,
\t\t   num_ndp_instances);

\tfor (idx = 0; idx < num_ndp_instances; idx++)""",
            ),
            (
                """\tpdev = wlan_objmgr_get_pdev_by_id(nan_evt->psoc, 0, WLAN_NAN_ID);
\tif (!pdev) {
\t\tosif_err("null pdev");
\t\treturn;
\t}
\tos_priv = wlan_pdev_get_ospriv(pdev);

\tvendor_event =
\t\tcfg80211_vendor_event_alloc(os_priv->wiphy, NULL,
\t\t\t\t\t    nan_evt->buf_len + NLMSG_HDRLEN,
\t\t\t\t\t    QCA_NL80211_VENDOR_SUBCMD_NAN_INDEX,
\t\t\t\t\t    GFP_KERNEL);

\tif (!vendor_event) {
\t\tosif_err("cfg80211_vendor_event_alloc failed");
\t\tgoto fail;
\t}

\tif (nla_put(vendor_event, QCA_WLAN_VENDOR_ATTR_NAN, nan_evt->buf_len,
\t\t    nan_evt->buf)) {
\t\tosif_err("QCA_WLAN_VENDOR_ATTR_NAN put failed");
\t\tgoto fail;
\t}""",
                """\tif (!nan_evt)
\t\treturn;

\tpdev = wlan_objmgr_get_pdev_by_id(nan_evt->psoc, 0, WLAN_NAN_ID);
\tif (!pdev) {
\t\tosif_err("null pdev");
\t\treturn;
\t}
\tos_priv = wlan_pdev_get_ospriv(pdev);
\tif (!os_priv) {
\t\tosif_err("null os_priv");
\t\tgoto fail;
\t}

\tvendor_event =
\t\tcfg80211_vendor_event_alloc(os_priv->wiphy, NULL,
\t\t\t\t\t    nla_total_size(nan_evt->buf_len) +
\t\t\t\t\t    NLMSG_HDRLEN,
\t\t\t\t\t    QCA_NL80211_VENDOR_SUBCMD_NAN_INDEX,
\t\t\t\t\t    GFP_KERNEL);

\tif (!vendor_event) {
\t\tosif_err("cfg80211_vendor_event_alloc failed");
\t\tgoto fail;
\t}

\tif (nla_put(vendor_event, QCA_WLAN_VENDOR_ATTR_NAN, nan_evt->buf_len,
\t\t    nan_evt->buf)) {
\t\tosif_err("QCA_WLAN_VENDOR_ATTR_NAN put failed");
\t\tkfree_skb(vendor_event);
\t\tgoto fail;
\t}""",
            ),
            (
                """\tuint32_t fine_time_meas_cap;""",
                """\tuint32_t fine_time_meas_cap = 0;""",
            ),
        ],
    )

    # 37. os_if/p2p/src/wlan_cfg80211_p2p.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/os_if/p2p/src/wlan_cfg80211_p2p.c",
        "COS17_R7_W6_OSIF_P2P_FIX",
        "wlan_cfg80211_p2p.c: guard NULL rx_frame/wdev->netdev/p2p_lo_event/p2p_event and use nla_total_size",
        [
            (
                """\tpsoc = user_data;
\tif (!psoc) {
\t\tosif_err("psoc is null");
\t\treturn;
\t}

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc,
\t\trx_frame->vdev_id, WLAN_P2P_ID);""",
                """\t/* COS17_R7_W6_OSIF_P2P_FIX */
\tpsoc = user_data;
\tif (!psoc || !rx_frame) {
\t\tosif_err("psoc or rx_frame is null");
\t\treturn;
\t}

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc,
\t\trx_frame->vdev_id, WLAN_P2P_ID);""",
            ),
            (
                """\tosif_debug("Indicate frame over nl80211, idx:%d",
\t\t   wdev->netdev->ifindex);""",
                """\tosif_debug("Indicate frame over nl80211, idx:%d",
\t\t   wdev->netdev ? wdev->netdev->ifindex : -1);""",
            ),
            (
                """\tosif_debug("user data:%pK, vdev id:%d, reason code:%d",
\t\t   user_data, p2p_lo_event->vdev_id,
\t\t   p2p_lo_event->reason_code);

\tpsoc = user_data;
\tif (!psoc) {
\t\tosif_err("psoc is null");
\t\treturn;
\t}""",
                """\tpsoc = user_data;
\tif (!psoc || !p2p_lo_event) {
\t\tosif_err("psoc or p2p_lo_event is null");
\t\treturn;
\t}

\tosif_debug("user data:%pK, vdev id:%d, reason code:%d",
\t\t   user_data, p2p_lo_event->vdev_id,
\t\t   p2p_lo_event->reason_code);""",
            ),
            (
                """\tvendor_event = cfg80211_vendor_event_alloc(wdev->wiphy, NULL,
\t\t\tsizeof(uint32_t) + NLMSG_HDRLEN,
\t\t\tQCA_NL80211_VENDOR_SUBCMD_P2P_LO_EVENT_INDEX,""",
                """\tvendor_event = cfg80211_vendor_event_alloc(wdev->wiphy, NULL,
\t\t\tnla_total_size(sizeof(uint32_t)) + NLMSG_HDRLEN,
\t\t\tQCA_NL80211_VENDOR_SUBCMD_P2P_LO_EVENT_INDEX,""",
            ),
            (
                """\tosif_debug("user data:%pK, vdev id:%d, event type:%d",
\t\t   user_data, p2p_event->vdev_id, p2p_event->roc_event);

\tpsoc = user_data;
\tif (!psoc) {
\t\tosif_err("psoc is null");
\t\treturn;
\t}""",
                """\tpsoc = user_data;
\tif (!psoc || !p2p_event) {
\t\tosif_err("psoc or p2p_event is null");
\t\treturn;
\t}

\tosif_debug("user data:%pK, vdev id:%d, event type:%d",
\t\t   user_data, p2p_event->vdev_id, p2p_event->roc_event);""",
            ),
        ],
    )

    # 38. os_if/sync/src/osif_psoc_sync.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/os_if/sync/src/osif_psoc_sync.c",
        "COS17_R7_W6_OSIF_PSOC_SYNC_FIX",
        "osif_psoc_sync.c: guard NULL dev in osif_psoc_sync_lookup",
        [
            (
                """static struct osif_psoc_sync *osif_psoc_sync_lookup(struct device *dev)
{
\tint i;

\tosif_psoc_sync_lock_assert();""",
                """/* COS17_R7_W6_OSIF_PSOC_SYNC_FIX */
static struct osif_psoc_sync *osif_psoc_sync_lookup(struct device *dev)
{
\tint i;

\tosif_psoc_sync_lock_assert();

\tif (!dev)
\t\treturn NULL;""",
            ),
        ],
    )

    # 39. os_if/sync/src/osif_vdev_sync.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/os_if/sync/src/osif_vdev_sync.c",
        "COS17_R7_W6_OSIF_VDEV_SYNC_FIX",
        "osif_vdev_sync.c: guard NULL net_dev in osif_vdev_sync_lookup",
        [
            (
                """static struct osif_vdev_sync *osif_vdev_sync_lookup(struct net_device *net_dev)
{
\tint i;

\tosif_vdev_sync_lock_assert();""",
                """/* COS17_R7_W6_OSIF_VDEV_SYNC_FIX */
static struct osif_vdev_sync *osif_vdev_sync_lookup(struct net_device *net_dev)
{
\tint i;

\tosif_vdev_sync_lock_assert();

\tif (!net_dev)
\t\treturn NULL;""",
            ),
        ],
    )

    # 40. os_if/tdls/src/wlan_cfg80211_tdls.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/os_if/tdls/src/wlan_cfg80211_tdls.c",
        "COS17_R7_W6_OSIF_TDLS_FIX",
        "wlan_cfg80211_tdls.c: fix he_6ghz_capa sizeof ptr overflow, ext_capab/channel/NULL guards, req_info leak, QDF_STATUS conversion, and zero-init structs",
        [
            (
                """static int wlan_cfg80211_tdls_validate_mac_addr(const uint8_t *mac)
{
\tstatic const uint8_t temp_mac[QDF_MAC_ADDR_SIZE] = {0};

\tif (!qdf_mem_cmp(mac, temp_mac, QDF_MAC_ADDR_SIZE)) {""",
                """/* COS17_R7_W6_OSIF_TDLS_FIX */
static int wlan_cfg80211_tdls_validate_mac_addr(const uint8_t *mac)
{
\tstatic const uint8_t temp_mac[QDF_MAC_ADDR_SIZE] = {0};

\tif (!mac)
\t\treturn -EINVAL;

\tif (!qdf_mem_cmp(mac, temp_mac, QDF_MAC_ADDR_SIZE)) {""",
            ),
            (
                """\tdest_chans = req_info->supported_channels;
\tsrc_chans = params->supported_channels;

\t/* Convert (first channel , number of channels) tuple to
\t * the total list of channels. This goes with the assumption
\t * that if the first channel is < 14, then the next channels
\t * are an incremental of 1 else an incremental of 4 till the number
\t * of channels.
\t */
\tfor (i = 0; i < params->supported_channels_len &&
\t     j < WLAN_MAC_MAX_SUPP_CHANNELS; i += 2) {""",
                """\tdest_chans = req_info->supported_channels;
\tsrc_chans = params->supported_channels;
\tif (!src_chans || params->supported_channels_len < 2)
\t\treturn;

\t/* Convert (first channel , number of channels) tuple to
\t * the total list of channels. This goes with the assumption
\t * that if the first channel is < 14, then the next channels
\t * are an incremental of 1 else an incremental of 4 till the number
\t * of channels.
\t */
\tfor (i = 0; i + 1 < params->supported_channels_len &&
\t     j < WLAN_MAC_MAX_SUPP_CHANNELS; i += 2) {""",
            ),
            (
                """\tnum_unique_channels = j + 1;
\tosif_debug("Unique Channel List: supported_channels ");
\tfor (i = 0; i < num_unique_channels; i++)
\t\tosif_debug("[%d]: %d,", i, dest_chans[i]);

\tif (num_unique_channels > NUM_CHANNELS)
\t\tnum_unique_channels = NUM_CHANNELS;""",
                """\tnum_unique_channels = j + 1;
\tif (num_unique_channels > WLAN_MAC_MAX_SUPP_CHANNELS)
\t\tnum_unique_channels = WLAN_MAC_MAX_SUPP_CHANNELS;
\tosif_debug("Unique Channel List: supported_channels ");
\tfor (i = 0; i < num_unique_channels; i++)
\t\tosif_debug("[%d]: %d,", i, dest_chans[i]);

\tif (num_unique_channels > NUM_CHANNELS)
\t\tnum_unique_channels = NUM_CHANNELS;""",
            ),
            (
                """\tqdf_mem_copy(&req_info->he_6ghz_cap, params->he_6ghz_capa,
\t\t     sizeof(params->he_6ghz_capa));""",
                """\tqdf_mem_copy(&req_info->he_6ghz_cap, params->he_6ghz_capa,
\t\t     sizeof(req_info->he_6ghz_cap) <
\t\t     sizeof(*params->he_6ghz_capa) ?
\t\t     sizeof(req_info->he_6ghz_cap) :
\t\t     sizeof(*params->he_6ghz_capa));""",
            ),
            (
                """\tqdf_mem_copy(req_info->supported_oper_classes,
\t\t     params->supported_oper_classes,
\t\t     params->supported_oper_classes_len);
\treq_info->supported_oper_classes_len =
\t\tparams->supported_oper_classes_len;

\tif (params->ext_capab_len)
\t\tqdf_mem_copy(req_info->extn_capability, params->ext_capab,
\t\t\t     sizeof(req_info->extn_capability));""",
                """\tif (params->supported_oper_classes &&
\t    params->supported_oper_classes_len) {
\t\tqdf_mem_copy(req_info->supported_oper_classes,
\t\t\t     params->supported_oper_classes,
\t\t\t     params->supported_oper_classes_len);
\t\treq_info->supported_oper_classes_len =
\t\t\tparams->supported_oper_classes_len;
\t}

\tif (params->ext_capab && params->ext_capab_len) {
\t\tuint32_t ext_len = params->ext_capab_len;

\t\tif (ext_len > sizeof(req_info->extn_capability))
\t\t\text_len = sizeof(req_info->extn_capability);
\t\tqdf_mem_copy(req_info->extn_capability, params->ext_capab,
\t\t\t     ext_len);
\t}""",
            ),
            (
                """\tif (req_info->supported_rates_len) {
\t\tqdf_mem_copy(req_info->supported_rates,""",
                """\tif (!params->supported_rates)
\t\treq_info->supported_rates_len = 0;

\tif (req_info->supported_rates_len) {
\t\tqdf_mem_copy(req_info->supported_rates,""",
            ),
            (
                """\tpsoc = wlan_vdev_get_psoc(vdev);
\tif (!psoc) {
\t\tosif_err("Invalid psoc");
\t\treturn -EINVAL;
\t}""",
                """\tpsoc = wlan_vdev_get_psoc(vdev);
\tif (!psoc) {
\t\tosif_err("Invalid psoc");
\t\tstatus = -EINVAL;
\t\tgoto error;
\t}""",
            ),
            (
                """\tenum tdls_feature_mode tdls_mode;
\tstruct tdls_set_mode_params set_mode_params;
\tint status;""",
                """\tenum tdls_feature_mode tdls_mode;
\tstruct tdls_set_mode_params set_mode_params;
\tQDF_STATUS status;""",
            ),
            (
                """\tstatus = ucfg_tdls_set_operating_mode(&set_mode_params);
\treturn status;""",
                """\tstatus = ucfg_tdls_set_operating_mode(&set_mode_params);
\treturn qdf_status_to_os_return(status);""",
            ),
            (
                """\tpsoc = user_data;
\tif (!psoc) {
\t\tosif_err("psoc is null");
\t\treturn;
\t}

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc,
\t\trx_frame->vdev_id, WLAN_TDLS_NB_ID);""",
                """\tpsoc = user_data;
\tif (!psoc || !rx_frame) {
\t\tosif_err("psoc or rx_frame is null");
\t\treturn;
\t}

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc,
\t\trx_frame->vdev_id, WLAN_TDLS_NB_ID);""",
            ),
            (
                """\tosif_notice("Indicate frame over nl80211, vdev id:%d, idx:%d",
\t\t    rx_frame->vdev_id, wdev->netdev->ifindex);""",
                """\tosif_notice("Indicate frame over nl80211, vdev id:%d, idx:%d",
\t\t    rx_frame->vdev_id,
\t\t    wdev->netdev ? wdev->netdev->ifindex : -1);""",
            ),
            (
                """\tstruct tdls_action_frame_request mgmt_req;
\tstruct vdev_osif_priv *osif_priv;
\tstruct osif_tdls_vdev *tdls_priv;
\tint status;
\tunsigned long rc;
\tstruct tdls_set_responder_req set_responder;""",
                """\tstruct tdls_action_frame_request mgmt_req = {0};
\tstruct vdev_osif_priv *osif_priv;
\tstruct osif_tdls_vdev *tdls_priv;
\tint status;
\tunsigned long rc;
\tstruct tdls_set_responder_req set_responder = {0};""",
            ),
            (
                """static void
wlan_cfg80211_tdls_indicate_discovery(struct tdls_osif_indication *ind)
{
\tstruct vdev_osif_priv *osif_vdev;

\tosif_vdev = wlan_vdev_get_ospriv(ind->vdev);

\tcfg80211_tdls_oper_request(osif_vdev->wdev->netdev,
\t\t\t\t   ind->peer_mac, NL80211_TDLS_DISCOVERY_REQ,
\t\t\t\t   false, GFP_KERNEL);
}

static void
wlan_cfg80211_tdls_indicate_setup(struct tdls_osif_indication *ind)
{
\tstruct vdev_osif_priv *osif_vdev;

\tosif_vdev = wlan_vdev_get_ospriv(ind->vdev);

\tosif_debug("Indication to request TDLS setup");
\tcfg80211_tdls_oper_request(osif_vdev->wdev->netdev,
\t\t\t\t   ind->peer_mac, NL80211_TDLS_SETUP, false,
\t\t\t\t   GFP_KERNEL);
}

static void
wlan_cfg80211_tdls_indicate_teardown(struct tdls_osif_indication *ind)
{
\tstruct vdev_osif_priv *osif_vdev;

\tosif_vdev = wlan_vdev_get_ospriv(ind->vdev);

\tosif_debug("Teardown reason %d", ind->reason);
\tcfg80211_tdls_oper_request(osif_vdev->wdev->netdev,
\t\t\t\t   ind->peer_mac, NL80211_TDLS_TEARDOWN,
\t\t\t\t   ind->reason, GFP_KERNEL);
}""",
                """static void
wlan_cfg80211_tdls_indicate_discovery(struct tdls_osif_indication *ind)
{
\tstruct vdev_osif_priv *osif_vdev;

\tosif_vdev = wlan_vdev_get_ospriv(ind->vdev);
\tif (!osif_vdev || !osif_vdev->wdev || !osif_vdev->wdev->netdev)
\t\treturn;

\tcfg80211_tdls_oper_request(osif_vdev->wdev->netdev,
\t\t\t\t   ind->peer_mac, NL80211_TDLS_DISCOVERY_REQ,
\t\t\t\t   false, GFP_KERNEL);
}

static void
wlan_cfg80211_tdls_indicate_setup(struct tdls_osif_indication *ind)
{
\tstruct vdev_osif_priv *osif_vdev;

\tosif_vdev = wlan_vdev_get_ospriv(ind->vdev);
\tif (!osif_vdev || !osif_vdev->wdev || !osif_vdev->wdev->netdev)
\t\treturn;

\tosif_debug("Indication to request TDLS setup");
\tcfg80211_tdls_oper_request(osif_vdev->wdev->netdev,
\t\t\t\t   ind->peer_mac, NL80211_TDLS_SETUP, false,
\t\t\t\t   GFP_KERNEL);
}

static void
wlan_cfg80211_tdls_indicate_teardown(struct tdls_osif_indication *ind)
{
\tstruct vdev_osif_priv *osif_vdev;

\tosif_vdev = wlan_vdev_get_ospriv(ind->vdev);
\tif (!osif_vdev || !osif_vdev->wdev || !osif_vdev->wdev->netdev)
\t\treturn;

\tosif_debug("Teardown reason %d", ind->reason);
\tcfg80211_tdls_oper_request(osif_vdev->wdev->netdev,
\t\t\t\t   ind->peer_mac, NL80211_TDLS_TEARDOWN,
\t\t\t\t   ind->reason, GFP_KERNEL);
}""",
            ),
        ],
    )
