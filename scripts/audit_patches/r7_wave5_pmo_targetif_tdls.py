"""Round 7 Wave 5 deep semantic audit fixes — qcacld-3.0 cmn_services, pmo, target_if, tdls (39 files: 38 .c + 1 .h)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 7 Wave 5 fixes across qcacld-3.0 cmn_services, pmo, target_if, and tdls."""

    # =========================================================================
    # GROUP 1: cmn_services/ (8 .c + 1 .h)
    # =========================================================================

    # 1. wlan_if_mgr_roam.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/cmn_services/interface_mgr/src/wlan_if_mgr_roam.c",
        "COS17_R7_W5_IF_MGR_ROAM_FIX",
        "wlan_if_mgr_roam.c: widen num_beacons to uint16_t and zero-init stack outputs",
        [
            # 1A: L197 widen num_beacons to uint16_t
            (
                """static uint16_t if_mgr_calculate_mcc_beacon_interval(uint16_t sta_bi,
\t\t\t\t\t\t     uint16_t go_given_bi)
{
\tuint8_t num_beacons, is_multiple;
\tuint16_t go_calculated_bi, go_final_bi, sta_calculated_bi;""",
                """/* COS17_R7_W5_IF_MGR_ROAM_FIX */
static uint16_t if_mgr_calculate_mcc_beacon_interval(uint16_t sta_bi,
\t\t\t\t\t\t     uint16_t go_given_bi)
{
\tuint16_t num_beacons;
\tuint8_t is_multiple;
\tuint16_t go_calculated_bi, go_final_bi, sta_calculated_bi;""",
            ),
            # 1B: L298 init allow_mcc_go_diff_bi = 0
            (
                """static void if_mgr_update_beacon_interval(struct wlan_objmgr_pdev *pdev,
\t\t\t\t\t  void *object, void *arg)
{
\tstruct wlan_objmgr_psoc *psoc;
\tuint8_t allow_mcc_go_diff_bi;""",
                """static void if_mgr_update_beacon_interval(struct wlan_objmgr_pdev *pdev,
\t\t\t\t\t  void *object, void *arg)
{
\tstruct wlan_objmgr_psoc *psoc;
\tuint8_t allow_mcc_go_diff_bi = 0;""",
            ),
            # 1C: L353 init enable_mcc_mode = 0
            (
                """static QDF_STATUS
if_mgr_update_mcc_p2p_beacon_interval(struct wlan_objmgr_vdev *vdev,
\t\t\t\t      struct beacon_interval_arg *bss_arg)
{
\tstruct wlan_objmgr_psoc *psoc;
\tstruct wlan_objmgr_pdev *pdev;
\tuint8_t enable_mcc_mode;""",
                """static QDF_STATUS
if_mgr_update_mcc_p2p_beacon_interval(struct wlan_objmgr_vdev *vdev,
\t\t\t\t      struct beacon_interval_arg *bss_arg)
{
\tstruct wlan_objmgr_psoc *psoc;
\tstruct wlan_objmgr_pdev *pdev;
\tuint8_t enable_mcc_mode = 0;""",
            ),
            # 1D: L380-388 init beacon_interval = 0 and allow_mcc_go_diff_bi = 0
            (
                """static bool if_mgr_validate_sta_bcn_intrvl(struct wlan_objmgr_vdev *vdev,
\t\t\t\t\t   struct beacon_interval_arg *bss_arg)
{
\tstruct wlan_objmgr_psoc *psoc;
\tstruct vdev_mlme_obj *vdev_mlme;
\tstruct wlan_objmgr_peer *peer;
\tuint16_t new_bcn_interval;
\tuint32_t beacon_interval;
\tstruct wlan_channel *chan;
\tenum QDF_OPMODE curr_persona;
\tenum wlan_peer_type bss_persona;
\tuint8_t allow_mcc_go_diff_bi;""",
                """static bool if_mgr_validate_sta_bcn_intrvl(struct wlan_objmgr_vdev *vdev,
\t\t\t\t\t   struct beacon_interval_arg *bss_arg)
{
\tstruct wlan_objmgr_psoc *psoc;
\tstruct vdev_mlme_obj *vdev_mlme;
\tstruct wlan_objmgr_peer *peer;
\tuint16_t new_bcn_interval;
\tuint32_t beacon_interval = 0;
\tstruct wlan_channel *chan;
\tenum QDF_OPMODE curr_persona;
\tenum wlan_peer_type bss_persona;
\tuint8_t allow_mcc_go_diff_bi = 0;""",
            ),
            # 1E: L493 init beacon_interval = 0 in p2pcli
            (
                """static bool if_mgr_validate_p2pcli_bcn_intrvl(struct wlan_objmgr_vdev *vdev,
\t\t\t\t       struct beacon_interval_arg *bss_arg)
{
\tenum QDF_OPMODE curr_persona;
\tenum wlan_peer_type bss_persona;
\tuint32_t beacon_interval;""",
                """static bool if_mgr_validate_p2pcli_bcn_intrvl(struct wlan_objmgr_vdev *vdev,
\t\t\t\t       struct beacon_interval_arg *bss_arg)
{
\tenum QDF_OPMODE curr_persona;
\tenum wlan_peer_type bss_persona;
\tuint32_t beacon_interval = 0;""",
            ),
            # 1F: L547 init beacon_interval = 0 in p2pgo
            (
                """static bool
if_mgr_validate_p2pgo_bcn_intrvl(struct wlan_objmgr_vdev *vdev,
\t\t\t\t struct beacon_interval_arg *bss_arg)
{
\tstruct wlan_objmgr_psoc *psoc;
\tstruct vdev_mlme_obj *vdev_mlme;
\tenum QDF_OPMODE curr_persona;
\tuint32_t beacon_interval;""",
                """static bool
if_mgr_validate_p2pgo_bcn_intrvl(struct wlan_objmgr_vdev *vdev,
\t\t\t\t struct beacon_interval_arg *bss_arg)
{
\tstruct wlan_objmgr_psoc *psoc;
\tstruct vdev_mlme_obj *vdev_mlme;
\tenum QDF_OPMODE curr_persona;
\tuint32_t beacon_interval = 0;""",
            ),
            # 1G: L651 init bss_arg = {0} and enable_mcc_mode = 0
            (
                """bool if_mgr_is_beacon_interval_valid(struct wlan_objmgr_pdev *pdev,
\t\t\t\t     uint8_t vdev_id,
\t\t\t\t     struct validate_bss_data *candidate)
{
\tstruct wlan_objmgr_psoc *psoc;
\tstruct beacon_interval_arg bss_arg;
\tuint8_t enable_mcc_mode;
\tstruct wlan_objmgr_vdev *vdev;""",
                """bool if_mgr_is_beacon_interval_valid(struct wlan_objmgr_pdev *pdev,
\t\t\t\t     uint8_t vdev_id,
\t\t\t\t     struct validate_bss_data *candidate)
{
\tstruct wlan_objmgr_psoc *psoc;
\tstruct beacon_interval_arg bss_arg = {0};
\tuint8_t enable_mcc_mode = 0;
\tstruct wlan_objmgr_vdev *vdev;""",
            ),
        ],
    )

    # 2. wlan_if_mgr_sta.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/cmn_services/interface_mgr/src/wlan_if_mgr_sta.c",
        "COS17_R7_W5_IF_MGR_STA_FIX",
        "wlan_if_mgr_sta.c: widen vdev_id_list to 2*MAX_NUMBER_OF_CONC_CONNECTIONS and guard NULL event_data",
        [
            # 2A: L37 widen vdev_id_list and bound loop
            (
                """\tenum QDF_OPMODE op_mode;
\tuint8_t vdev_id_list[MAX_NUMBER_OF_CONC_CONNECTIONS], i;
\tbool disable_nan = true;

\tpdev = wlan_vdev_get_pdev(vdev);
\tif (!pdev)
\t\treturn QDF_STATUS_E_FAILURE;

\tpsoc = wlan_pdev_get_psoc(pdev);
\tif (!psoc)
\t\treturn QDF_STATUS_E_FAILURE;

\t/*
\t * Disable NAN Discovery if incoming connection is P2P or if a STA
\t * connection already exists and if this is a case of STA+STA
\t * or SAP+STA concurrency
\t */
\tsta_cnt = policy_mgr_get_mode_specific_conn_info(psoc, NULL,
\t\t\t\t\t\t\t vdev_id_list,
\t\t\t\t\t\t\t PM_STA_MODE);
\tsap_cnt = policy_mgr_get_mode_specific_conn_info(psoc, NULL,
\t\t\t\t\t\t\t &vdev_id_list[sta_cnt],
\t\t\t\t\t\t\t PM_SAP_MODE);
\top_mode = wlan_vdev_mlme_get_opmode(vdev);
\tif (op_mode == QDF_P2P_CLIENT_MODE || sap_cnt || sta_cnt) {
\t\tfor (i = 0; i < sta_cnt + sap_cnt; i++)""",
                """\t/* COS17_R7_W5_IF_MGR_STA_FIX */
\tenum QDF_OPMODE op_mode;
\tuint8_t vdev_id_list[2 * MAX_NUMBER_OF_CONC_CONNECTIONS], i;
\tbool disable_nan = true;

\tpdev = wlan_vdev_get_pdev(vdev);
\tif (!pdev)
\t\treturn QDF_STATUS_E_FAILURE;

\tpsoc = wlan_pdev_get_psoc(pdev);
\tif (!psoc)
\t\treturn QDF_STATUS_E_FAILURE;

\t/*
\t * Disable NAN Discovery if incoming connection is P2P or if a STA
\t * connection already exists and if this is a case of STA+STA
\t * or SAP+STA concurrency
\t */
\tsta_cnt = policy_mgr_get_mode_specific_conn_info(psoc, NULL,
\t\t\t\t\t\t\t vdev_id_list,
\t\t\t\t\t\t\t PM_STA_MODE);
\tif (sta_cnt > MAX_NUMBER_OF_CONC_CONNECTIONS)
\t\tsta_cnt = MAX_NUMBER_OF_CONC_CONNECTIONS;
\tsap_cnt = policy_mgr_get_mode_specific_conn_info(psoc, NULL,
\t\t\t\t\t\t\t &vdev_id_list[sta_cnt],
\t\t\t\t\t\t\t PM_SAP_MODE);
\top_mode = wlan_vdev_mlme_get_opmode(vdev);
\tif (op_mode == QDF_P2P_CLIENT_MODE || sap_cnt || sta_cnt) {
\t\tfor (i = 0; i < sta_cnt + sap_cnt &&
\t\t     i < (uint8_t)QDF_ARRAY_SIZE(vdev_id_list); i++)""",
            ),
            # 2B: L94 guard !event_data
            (
                """QDF_STATUS if_mgr_connect_complete(struct wlan_objmgr_vdev *vdev,
\t\t\t\t   struct if_mgr_event_data *event_data)
{
\tstruct wlan_objmgr_psoc *psoc;
\tstruct wlan_objmgr_pdev *pdev;
\tQDF_STATUS status = event_data->status;

\tpdev = wlan_vdev_get_pdev(vdev);""",
                """QDF_STATUS if_mgr_connect_complete(struct wlan_objmgr_vdev *vdev,
\t\t\t\t   struct if_mgr_event_data *event_data)
{
\tstruct wlan_objmgr_psoc *psoc;
\tstruct wlan_objmgr_pdev *pdev;
\tQDF_STATUS status;

\tif (!event_data) {
\t\tifmgr_err("event_data is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tstatus = event_data->status;

\tpdev = wlan_vdev_get_pdev(vdev);""",
            ),
        ],
    )

    # 3. wlan_policy_mgr_action.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/cmn_services/policy_mgr/src/wlan_policy_mgr_action.c",
        "COS17_R7_W5_POLICY_MGR_ACTION_FIX",
        "wlan_policy_mgr_action.c: NULL callback/table checks, bounds guards, nan_disable_work export, sap_info lock snapshot",
        [
            # 3A: L192 check sme_pdev_set_hw_mode
            (
                """\tpolicy_mgr_debug("set hw mode to sme: hw_mode_index: %d session:%d reason:%d action %d request_id %d",
\t\t\t msg.hw_mode_index, msg.session_id, msg.reason, action,
\t\t\t msg.request_id);

\tstatus = pm_ctx->sme_cbacks.sme_pdev_set_hw_mode(msg);""",
                """\t/* COS17_R7_W5_POLICY_MGR_ACTION_FIX */
\tpolicy_mgr_debug("set hw mode to sme: hw_mode_index: %d session:%d reason:%d action %d request_id %d",
\t\t\t msg.hw_mode_index, msg.session_id, msg.reason, action,
\t\t\t msg.request_id);

\tif (!pm_ctx->sme_cbacks.sme_pdev_set_hw_mode) {
\t\tpolicy_mgr_err("sme_pdev_set_hw_mode is NULL");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tstatus = pm_ctx->sme_cbacks.sme_pdev_set_hw_mode(msg);""",
            ),
            # 3B: L860 check second_conn_table / third_conn_table
            (
                """\t\tsecond_conn_table = policy_mgr_get_second_conn_action_table(
\t\t\tpsoc, session_id, ch_freq, reason);
\t\t*next_action = (*second_conn_table)[second_index][band];
\t\tbreak;
\tcase 2:
\t\tthird_index =
\t\t\tpolicy_mgr_get_third_connection_pcl_table_index(psoc);
\t\tif (PM_MAX_TWO_CONNECTION_MODE == third_index) {
\t\t\tpolicy_mgr_err(
\t\t\t"couldn't find index for 3rd connection next action table");
\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t}
\t\tthird_conn_table = policy_mgr_get_third_conn_action_table(
\t\t\tpsoc, session_id, ch_freq, reason);
\t\t*next_action = (*third_conn_table)[third_index][band];""",
                """\t\tsecond_conn_table = policy_mgr_get_second_conn_action_table(
\t\t\tpsoc, session_id, ch_freq, reason);
\t\tif (!second_conn_table) {
\t\t\tpolicy_mgr_err("second_conn_table is NULL");
\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t}
\t\t*next_action = (*second_conn_table)[second_index][band];
\t\tbreak;
\tcase 2:
\t\tthird_index =
\t\t\tpolicy_mgr_get_third_connection_pcl_table_index(psoc);
\t\tif (PM_MAX_TWO_CONNECTION_MODE == third_index) {
\t\t\tpolicy_mgr_err(
\t\t\t"couldn't find index for 3rd connection next action table");
\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t}
\t\tthird_conn_table = policy_mgr_get_third_conn_action_table(
\t\t\tpsoc, session_id, ch_freq, reason);
\t\tif (!third_conn_table) {
\t\t\tpolicy_mgr_err("third_conn_table is NULL");
\t\t\treturn QDF_STATUS_E_FAILURE;
\t\t}
\t\t*next_action = (*third_conn_table)[third_index][band];""",
            ),
            # 3C: L1465 widen j to uint16_t & cap < NUM_CHANNELS
            (
                """bool policy_mgr_is_safe_channel(struct wlan_objmgr_psoc *psoc,
\t\t\t\tuint32_t ch_freq)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tbool is_safe = true;
\tuint8_t j;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid context");
\t\treturn is_safe;
\t}


\tif (pm_ctx->unsafe_channel_count == 0)
\t\treturn is_safe;

\tfor (j = 0; j < pm_ctx->unsafe_channel_count; j++) {""",
                """bool policy_mgr_is_safe_channel(struct wlan_objmgr_psoc *psoc,
\t\t\t\tuint32_t ch_freq)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tbool is_safe = true;
\tuint16_t j;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid context");
\t\treturn is_safe;
\t}


\tif (pm_ctx->unsafe_channel_count == 0)
\t\treturn is_safe;

\tfor (j = 0; j < pm_ctx->unsafe_channel_count && j < NUM_CHANNELS; j++) {""",
            ),
            # 3D: L1523 widen op_ch_freq_list/vdev_id & cap pcl_len
            (
                """\tuint32_t cc_count, i, go_index_start, pcl_len = 0;
\tuint32_t op_ch_freq_list[MAX_NUMBER_OF_CONC_CONNECTIONS];
\tuint8_t vdev_id[MAX_NUMBER_OF_CONC_CONNECTIONS];""",
                """\tuint32_t cc_count, i, go_index_start, pcl_len = 0;
\tuint32_t op_ch_freq_list[2 * MAX_NUMBER_OF_CONC_CONNECTIONS];
\tuint8_t vdev_id[2 * MAX_NUMBER_OF_CONC_CONNECTIONS];""",
            ),
            (
                """\tfor (i = 0 ; i < cc_count; i++) {
\t\tif (sap_vdev_id != INVALID_VDEV_ID &&
\t\t    sap_vdev_id != vdev_id[i])""",
                """\tfor (i = 0; i < cc_count && i < (uint32_t)QDF_ARRAY_SIZE(vdev_id); i++) {
\t\tif (sap_vdev_id != INVALID_VDEV_ID &&
\t\t    sap_vdev_id != vdev_id[i])""",
            ),
            (
                """\tstatus = policy_mgr_get_pcl(psoc, mode, &pcl_channels[1], &pcl_len,
\t\t\t\t    &pcl_weight[1],
\t\t\t\t    QDF_ARRAY_SIZE(pcl_weight) - 1);
\tif (status == QDF_STATUS_SUCCESS)
\t\tpcl_len++;
\telse
\t\tpcl_len = 1;""",
                """\tstatus = policy_mgr_get_pcl(psoc, mode, &pcl_channels[1], &pcl_len,
\t\t\t\t    &pcl_weight[1],
\t\t\t\t    QDF_ARRAY_SIZE(pcl_weight) - 1);
\tif (status == QDF_STATUS_SUCCESS) {
\t\tif (pcl_len > NUM_CHANNELS)
\t\t\tpcl_len = NUM_CHANNELS;
\t\tpcl_len++;
\t} else {
\t\tpcl_len = 1;
\t}""",
            ),
            # 3E: L1663 export policy_mgr_nan_disable_work & L1709 remove repeated qdf_create_work
            (
                """static void policy_mgr_nan_disable_work(void *data)
{
\tstruct wlan_objmgr_psoc *psoc = data;

\tucfg_nan_disable_concurrency(psoc);
}""",
                """void policy_mgr_nan_disable_work(void *data)
{
\tstruct wlan_objmgr_psoc *psoc = data;

\tucfg_nan_disable_concurrency(psoc);
}""",
            ),
            (
                """\tpolicy_mgr_info("NAN+SAP unsafe ch SCC not allowed. Disabling NAN");
\t/* change context to worker since this is executed in sched thread ctx*/
\tqdf_create_work(0, &pm_ctx->nan_sap_conc_work,
\t\t\tpolicy_mgr_nan_disable_work, psoc);
\tqdf_sched_work(0, &pm_ctx->nan_sap_conc_work);""",
                """\tpolicy_mgr_info("NAN+SAP unsafe ch SCC not allowed. Disabling NAN");
\t/* change context to worker since this is executed in sched thread ctx*/
\tqdf_sched_work(0, &pm_ctx->nan_sap_conc_work);""",
            ),
            # 3F: L1815-1933 snapshot sap_info by value under qdf_conc_list_lock
            (
                """void policy_mgr_nan_sap_post_enable_conc_check(struct wlan_objmgr_psoc *psoc)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tstruct policy_mgr_conc_connection_info *sap_info = NULL;
\tuint8_t i;
\tqdf_freq_t nan_freq_2g, nan_freq_5g;
\tQDF_STATUS status;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid pm context");
\t\treturn;
\t}

\tfor (i = 0; i < MAX_NUMBER_OF_CONC_CONNECTIONS; i++) {
\t\tif (pm_conc_connection_list[i].mode == PM_SAP_MODE &&
\t\t    pm_conc_connection_list[i].in_use) {
\t\t\tsap_info = &pm_conc_connection_list[i];
\t\t\tbreak;
\t\t}
\t}
\tif (!sap_info)
\t\treturn;
\tif (sap_info->freq == 0)
\t\treturn;
\tnan_freq_2g = policy_mgr_mode_specific_get_channel(psoc,
\t\t\t\t\t\t\t   PM_NAN_DISC_MODE);
\tnan_freq_5g = wlan_nan_get_disc_5g_ch_freq(psoc);
\tif (sap_info->freq == nan_freq_2g || sap_info->freq == nan_freq_5g) {
\t\tpolicy_mgr_debug("NAN and SAP already in SCC");
\t\treturn;
\t}
\tif (nan_freq_2g == 0)
\t\treturn;

\tif (pm_ctx->hdd_cbacks.hdd_is_chan_switch_in_progress &&
\t    pm_ctx->hdd_cbacks.hdd_is_chan_switch_in_progress()) {
\t\tpolicy_mgr_debug("wait as channel switch is already in progress");
\t\tstatus = qdf_wait_single_event(
\t\t\t\t\t&pm_ctx->channel_switch_complete_evt,
\t\t\t\t\tCHANNEL_SWITCH_COMPLETE_TIMEOUT);
\t\tif (QDF_IS_STATUS_ERROR(status))
\t\t\tpolicy_mgr_err("wait for event failed, still continue with channel switch");
\t}

\tif (pm_ctx->hdd_cbacks.wlan_hdd_set_sap_csa_reason)
\t\tpm_ctx->hdd_cbacks.wlan_hdd_set_sap_csa_reason(psoc,
\t\t\t\t\tsap_info->vdev_id,
\t\t\t\t\tCSA_REASON_CONCURRENT_NAN_EVENT);

\t/* SAP should be moved to 2g NAN channel on non-DBS platforms */
\tif (!ucfg_is_nan_dbs_supported(pm_ctx->psoc) ||
\t    WLAN_REG_IS_24GHZ_CH_FREQ(sap_info->freq)) {
\t\tpolicy_mgr_debug("Force SCC for NAN+SAP Ch freq: %d",
\t\t\t\t nan_freq_2g);
\t\tpolicy_mgr_change_sap_channel_with_csa(psoc, sap_info->vdev_id,
\t\t\t\t\t\t       nan_freq_2g,
\t\t\t\t\t\t       policy_mgr_get_ch_width(
\t\t\t\t\t\t       sap_info->bw),
\t\t\t\t\t\t       true);
\t} else if (nan_freq_5g && WLAN_REG_IS_5GHZ_CH_FREQ(sap_info->freq)) {
\t\tpolicy_mgr_debug("Force SCC for NAN+SAP Ch freq: %d",
\t\t\t\t nan_freq_5g);
\t\tpolicy_mgr_change_sap_channel_with_csa(psoc, sap_info->vdev_id,
\t\t\t\t\t\t       nan_freq_5g,
\t\t\t\t\t\t       policy_mgr_get_ch_width(
\t\t\t\t\t\t       sap_info->bw),
\t\t\t\t\t\t       true);
\t}
}

void policy_mgr_nan_sap_post_disable_conc_check(struct wlan_objmgr_psoc *psoc)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tstruct policy_mgr_conc_connection_info *sap_info = NULL;
\tuint32_t sap_freq = 0, i;
\tQDF_STATUS status;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid pm context");
\t\treturn;
\t}

\tfor (i = 0; i < MAX_NUMBER_OF_CONC_CONNECTIONS; i++) {
\t\tif (pm_conc_connection_list[i].mode == PM_SAP_MODE &&
\t\t    pm_conc_connection_list[i].in_use) {
\t\t\tsap_info = &pm_conc_connection_list[i];
\t\t\tsap_freq = sap_info->freq;
\t\t\tbreak;
\t\t}
\t}
\tif (sap_freq == 0 || policy_mgr_is_safe_channel(psoc, sap_freq))
\t\treturn;

\tsap_freq = policy_mgr_get_nondfs_preferred_channel(psoc, PM_SAP_MODE,
\t\t\t\t\t\t\t   false);
\tpolicy_mgr_debug("User/ACS orig Freq: %d New SAP Freq: %d",
\t\t\t pm_ctx->user_config_sap_ch_freq, sap_freq);
\tif (pm_ctx->hdd_cbacks.hdd_is_chan_switch_in_progress &&
\t    pm_ctx->hdd_cbacks.hdd_is_chan_switch_in_progress()) {
\t\tpolicy_mgr_debug("wait as channel switch is already in progress");
\t\tstatus = qdf_wait_single_event(
\t\t\t\t\t&pm_ctx->channel_switch_complete_evt,
\t\t\t\t\tCHANNEL_SWITCH_COMPLETE_TIMEOUT);
\t\tif (QDF_IS_STATUS_ERROR(status))
\t\t\tpolicy_mgr_err("wait for event failed, still continue with channel switch");
\t}

\tif (pm_ctx->hdd_cbacks.wlan_hdd_set_sap_csa_reason)
\t\tpm_ctx->hdd_cbacks.wlan_hdd_set_sap_csa_reason(
\t\t\t\tpsoc, sap_info->vdev_id,
\t\t\t\tCSA_REASON_CONCURRENT_NAN_EVENT);

\tpolicy_mgr_change_sap_channel_with_csa(psoc, sap_info->vdev_id,
\t\t\t\t\t       sap_freq,
\t\t\t\t\t       policy_mgr_get_ch_width(
\t\t\t\t\t       sap_info->bw), true);
}""",
                """void policy_mgr_nan_sap_post_enable_conc_check(struct wlan_objmgr_psoc *psoc)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tstruct policy_mgr_conc_connection_info sap_info = {0};
\tbool sap_found = false;
\tuint8_t i;
\tqdf_freq_t nan_freq_2g, nan_freq_5g;
\tQDF_STATUS status;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid pm context");
\t\treturn;
\t}

\tqdf_mutex_acquire(&pm_ctx->qdf_conc_list_lock);
\tfor (i = 0; i < MAX_NUMBER_OF_CONC_CONNECTIONS; i++) {
\t\tif (pm_conc_connection_list[i].mode == PM_SAP_MODE &&
\t\t    pm_conc_connection_list[i].in_use) {
\t\t\tsap_info = pm_conc_connection_list[i];
\t\t\tsap_found = true;
\t\t\tbreak;
\t\t}
\t}
\tqdf_mutex_release(&pm_ctx->qdf_conc_list_lock);
\tif (!sap_found || sap_info.freq == 0)
\t\treturn;
\tnan_freq_2g = policy_mgr_mode_specific_get_channel(psoc,
\t\t\t\t\t\t\t   PM_NAN_DISC_MODE);
\tnan_freq_5g = wlan_nan_get_disc_5g_ch_freq(psoc);
\tif (sap_info.freq == nan_freq_2g || sap_info.freq == nan_freq_5g) {
\t\tpolicy_mgr_debug("NAN and SAP already in SCC");
\t\treturn;
\t}
\tif (nan_freq_2g == 0)
\t\treturn;

\tif (pm_ctx->hdd_cbacks.hdd_is_chan_switch_in_progress &&
\t    pm_ctx->hdd_cbacks.hdd_is_chan_switch_in_progress()) {
\t\tpolicy_mgr_debug("wait as channel switch is already in progress");
\t\tstatus = qdf_wait_single_event(
\t\t\t\t\t&pm_ctx->channel_switch_complete_evt,
\t\t\t\t\tCHANNEL_SWITCH_COMPLETE_TIMEOUT);
\t\tif (QDF_IS_STATUS_ERROR(status))
\t\t\tpolicy_mgr_err("wait for event failed, still continue with channel switch");
\t}

\tif (pm_ctx->hdd_cbacks.wlan_hdd_set_sap_csa_reason)
\t\tpm_ctx->hdd_cbacks.wlan_hdd_set_sap_csa_reason(psoc,
\t\t\t\t\tsap_info.vdev_id,
\t\t\t\t\tCSA_REASON_CONCURRENT_NAN_EVENT);

\t/* SAP should be moved to 2g NAN channel on non-DBS platforms */
\tif (!ucfg_is_nan_dbs_supported(pm_ctx->psoc) ||
\t    WLAN_REG_IS_24GHZ_CH_FREQ(sap_info.freq)) {
\t\tpolicy_mgr_debug("Force SCC for NAN+SAP Ch freq: %d",
\t\t\t\t nan_freq_2g);
\t\tpolicy_mgr_change_sap_channel_with_csa(psoc, sap_info.vdev_id,
\t\t\t\t\t\t       nan_freq_2g,
\t\t\t\t\t\t       policy_mgr_get_ch_width(
\t\t\t\t\t\t       sap_info.bw),
\t\t\t\t\t\t       true);
\t} else if (nan_freq_5g && WLAN_REG_IS_5GHZ_CH_FREQ(sap_info.freq)) {
\t\tpolicy_mgr_debug("Force SCC for NAN+SAP Ch freq: %d",
\t\t\t\t nan_freq_5g);
\t\tpolicy_mgr_change_sap_channel_with_csa(psoc, sap_info.vdev_id,
\t\t\t\t\t\t       nan_freq_5g,
\t\t\t\t\t\t       policy_mgr_get_ch_width(
\t\t\t\t\t\t       sap_info.bw),
\t\t\t\t\t\t       true);
\t}
}

void policy_mgr_nan_sap_post_disable_conc_check(struct wlan_objmgr_psoc *psoc)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tstruct policy_mgr_conc_connection_info sap_info = {0};
\tbool sap_found = false;
\tuint32_t sap_freq = 0, i;
\tQDF_STATUS status;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid pm context");
\t\treturn;
\t}

\tqdf_mutex_acquire(&pm_ctx->qdf_conc_list_lock);
\tfor (i = 0; i < MAX_NUMBER_OF_CONC_CONNECTIONS; i++) {
\t\tif (pm_conc_connection_list[i].mode == PM_SAP_MODE &&
\t\t    pm_conc_connection_list[i].in_use) {
\t\t\tsap_info = pm_conc_connection_list[i];
\t\t\tsap_freq = sap_info.freq;
\t\t\tsap_found = true;
\t\t\tbreak;
\t\t}
\t}
\tqdf_mutex_release(&pm_ctx->qdf_conc_list_lock);
\tif (!sap_found || sap_freq == 0 ||
\t    policy_mgr_is_safe_channel(psoc, sap_freq))
\t\treturn;

\tsap_freq = policy_mgr_get_nondfs_preferred_channel(psoc, PM_SAP_MODE,
\t\t\t\t\t\t\t   false);
\tpolicy_mgr_debug("User/ACS orig Freq: %d New SAP Freq: %d",
\t\t\t pm_ctx->user_config_sap_ch_freq, sap_freq);
\tif (pm_ctx->hdd_cbacks.hdd_is_chan_switch_in_progress &&
\t    pm_ctx->hdd_cbacks.hdd_is_chan_switch_in_progress()) {
\t\tpolicy_mgr_debug("wait as channel switch is already in progress");
\t\tstatus = qdf_wait_single_event(
\t\t\t\t\t&pm_ctx->channel_switch_complete_evt,
\t\t\t\t\tCHANNEL_SWITCH_COMPLETE_TIMEOUT);
\t\tif (QDF_IS_STATUS_ERROR(status))
\t\t\tpolicy_mgr_err("wait for event failed, still continue with channel switch");
\t}

\tif (pm_ctx->hdd_cbacks.wlan_hdd_set_sap_csa_reason)
\t\tpm_ctx->hdd_cbacks.wlan_hdd_set_sap_csa_reason(
\t\t\t\tpsoc, sap_info.vdev_id,
\t\t\t\tCSA_REASON_CONCURRENT_NAN_EVENT);

\tpolicy_mgr_change_sap_channel_with_csa(psoc, sap_info.vdev_id,
\t\t\t\t\t       sap_freq,
\t\t\t\t\t       policy_mgr_get_ch_width(
\t\t\t\t\t       sap_info.bw), true);
}""",
            ),
            # 3G: L1983 widen arrays, check !sta_ap_intf_check_work_info, check cc_count <= QDF_ARRAY_SIZE(vdev_id)
            (
                """\tuint32_t mcc_to_scc_switch, cc_count = 0, i;
\tQDF_STATUS status;
\tuint32_t ch_freq;
\tuint32_t op_ch_freq_list[MAX_NUMBER_OF_CONC_CONNECTIONS];
\tuint8_t vdev_id[MAX_NUMBER_OF_CONC_CONNECTIONS];

\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid context");
\t\treturn;
\t}""",
                """\tuint32_t mcc_to_scc_switch, cc_count = 0, i;
\tQDF_STATUS status;
\tuint32_t ch_freq;
\tuint32_t op_ch_freq_list[2 * MAX_NUMBER_OF_CONC_CONNECTIONS];
\tuint8_t vdev_id[2 * MAX_NUMBER_OF_CONC_CONNECTIONS];

\tif (!pm_ctx || !pm_ctx->sta_ap_intf_check_work_info) {
\t\tpolicy_mgr_err("Invalid context");
\t\treturn;
\t}""",
            ),
            (
                """\tif (cc_count <= MAX_NUMBER_OF_CONC_CONNECTIONS)
\t\tfor (i = 0; i < cc_count; i++) {
\t\t\tstatus = pm_ctx->hdd_cbacks.
\t\t\t\twlan_hdd_get_channel_for_sap_restart""",
                """\tif (cc_count <= (uint32_t)QDF_ARRAY_SIZE(vdev_id))
\t\tfor (i = 0; i < cc_count; i++) {
\t\t\tstatus = pm_ctx->hdd_cbacks.
\t\t\t\twlan_hdd_get_channel_for_sap_restart""",
            ),
            # 3H: L2121 widen count, i to uint32_t & cap loops
            (
                """static uint32_t policy_mgr_select_2g_chan(struct wlan_objmgr_psoc *psoc)
{
\tuint8_t count, i;
\tstruct connection_info info[MAX_NUMBER_OF_CONC_CONNECTIONS];
\tstruct regulatory_channel band_2g_list[NUM_24GHZ_CHANNELS];
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid context");
\t\treturn 0;
\t}

\tcount = policy_mgr_get_connection_info(psoc, info);
\tfor (i = 0; i  < count; i++) {
\t\tif (WLAN_REG_IS_24GHZ_CH_FREQ(info[i].ch_freq))
\t\t\treturn info[i].ch_freq;
\t}

\tcount = wlan_reg_get_band_channel_list(pm_ctx->pdev, BIT(REG_BAND_2G),
\t\t\t\t\t       band_2g_list);
\tfor (i = 0; i  < count; i++) {""",
                """static uint32_t policy_mgr_select_2g_chan(struct wlan_objmgr_psoc *psoc)
{
\tuint32_t count, i;
\tstruct connection_info info[MAX_NUMBER_OF_CONC_CONNECTIONS];
\tstruct regulatory_channel band_2g_list[NUM_24GHZ_CHANNELS];
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid context");
\t\treturn 0;
\t}

\tcount = policy_mgr_get_connection_info(psoc, info);
\tfor (i = 0; i < count && i < (uint32_t)QDF_ARRAY_SIZE(info); i++) {
\t\tif (WLAN_REG_IS_24GHZ_CH_FREQ(info[i].ch_freq))
\t\t\treturn info[i].ch_freq;
\t}

\tcount = wlan_reg_get_band_channel_list(pm_ctx->pdev, BIT(REG_BAND_2G),
\t\t\t\t\t       band_2g_list);
\tfor (i = 0; i < count &&
\t     i < (uint32_t)QDF_ARRAY_SIZE(band_2g_list); i++) {""",
            ),
            # 3I: L2231 check !con_ch_freq || !ch_params & init enable_srd_channel = false
            (
                """QDF_STATUS policy_mgr_valid_sap_conc_channel_check(
\tstruct wlan_objmgr_psoc *psoc, uint32_t *con_ch_freq,
\tuint32_t sap_ch_freq, uint8_t sap_vdev_id,
\tstruct ch_params *ch_params)
{
\tuint32_t ch_freq = *con_ch_freq;
\tuint32_t temp_ch_freq = 0;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tbool sta_sap_scc_on_dfs_chan;
\tbool is_dfs;
\tstruct wlan_objmgr_vdev *vdev;
\tenum QDF_OPMODE vdev_opmode;
\tbool enable_srd_channel;
\tenum phy_ch_width old_ch_width;

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, sap_vdev_id,""",
                """QDF_STATUS policy_mgr_valid_sap_conc_channel_check(
\tstruct wlan_objmgr_psoc *psoc, uint32_t *con_ch_freq,
\tuint32_t sap_ch_freq, uint8_t sap_vdev_id,
\tstruct ch_params *ch_params)
{
\tuint32_t ch_freq;
\tuint32_t temp_ch_freq = 0;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tbool sta_sap_scc_on_dfs_chan;
\tbool is_dfs;
\tstruct wlan_objmgr_vdev *vdev;
\tenum QDF_OPMODE vdev_opmode;
\tbool enable_srd_channel = false;
\tenum phy_ch_width old_ch_width;

\tif (!con_ch_freq || !ch_params) {
\t\tpolicy_mgr_err("con_ch_freq or ch_params is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tch_freq = *con_ch_freq;

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, sap_vdev_id,""",
            ),
            # 3J: L2775 check policy_mgr_get_current_pref_hw_mode_ptr
            (
                """\tif (!policy_mgr_is_hw_dbs_capable(psoc)) {
\t\tpolicy_mgr_rl_debug("PM/DBS is disabled");
\t\treturn status;
\t}

\taction = (*policy_mgr_get_current_pref_hw_mode_ptr)(psoc);""",
                """\tif (!policy_mgr_is_hw_dbs_capable(psoc)) {
\t\tpolicy_mgr_rl_debug("PM/DBS is disabled");
\t\treturn status;
\t}

\tif (!policy_mgr_get_current_pref_hw_mode_ptr) {
\t\tpolicy_mgr_err("policy_mgr_get_current_pref_hw_mode_ptr is NULL");
\t\treturn status;
\t}

\taction = (*policy_mgr_get_current_pref_hw_mode_ptr)(psoc);""",
            ),
        ],
    )

    # 4. wlan_policy_mgr_i.h
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/cmn_services/policy_mgr/src/wlan_policy_mgr_i.h",
        "COS17_R7_W5_POLICY_MGR_I_H_FIX",
        "wlan_policy_mgr_i.h: declare policy_mgr_nan_disable_work under FEATURE_WLAN_MCC_TO_SCC_SWITCH",
        [
            (
                """void policy_mgr_reg_chan_change_callback(struct wlan_objmgr_psoc *psoc,
\t\tstruct wlan_objmgr_pdev *pdev,
\t\tstruct regulatory_channel *chan_list,
\t\tstruct avoid_freq_ind_data *avoid_freq_ind,
\t\tvoid *arg);""",
                """/* COS17_R7_W5_POLICY_MGR_I_H_FIX */
void policy_mgr_reg_chan_change_callback(struct wlan_objmgr_psoc *psoc,
\t\tstruct wlan_objmgr_pdev *pdev,
\t\tstruct regulatory_channel *chan_list,
\t\tstruct avoid_freq_ind_data *avoid_freq_ind,
\t\tvoid *arg);

#ifdef FEATURE_WLAN_MCC_TO_SCC_SWITCH
void policy_mgr_nan_disable_work(void *data);
#endif""",
            ),
        ],
    )

    # 5. wlan_policy_mgr_init_deinit.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/cmn_services/policy_mgr/src/wlan_policy_mgr_init_deinit.c",
        "COS17_R7_W5_POLICY_MGR_INIT_DEINIT_FIX",
        "wlan_policy_mgr_init_deinit.c: check attach/destroy, init/destroy nan_sap_conc_work safely before mutex, unwind enable, clear ndp cb",
        [
            # 5A: L51 attach check & destroy NULL check
            (
                """static QDF_STATUS policy_mgr_psoc_obj_create_cb(struct wlan_objmgr_psoc *psoc,
\t\tvoid *data)
{
\tstruct policy_mgr_psoc_priv_obj *policy_mgr_ctx;

\tpolicy_mgr_ctx = qdf_mem_malloc(
\t\tsizeof(struct policy_mgr_psoc_priv_obj));
\tif (!policy_mgr_ctx)
\t\treturn QDF_STATUS_E_FAILURE;

\tpolicy_mgr_ctx->psoc = psoc;
\tpolicy_mgr_ctx->old_hw_mode_index = POLICY_MGR_DEFAULT_HW_MODE_INDEX;
\tpolicy_mgr_ctx->new_hw_mode_index = POLICY_MGR_DEFAULT_HW_MODE_INDEX;

\twlan_objmgr_psoc_component_obj_attach(psoc,
\t\t\tWLAN_UMAC_COMP_POLICY_MGR,
\t\t\tpolicy_mgr_ctx,
\t\t\tQDF_STATUS_SUCCESS);

\treturn QDF_STATUS_SUCCESS;
}

static QDF_STATUS policy_mgr_psoc_obj_destroy_cb(struct wlan_objmgr_psoc *psoc,
\t\tvoid *data)
{
\tstruct policy_mgr_psoc_priv_obj *policy_mgr_ctx;

\tpolicy_mgr_ctx = policy_mgr_get_context(psoc);
\twlan_objmgr_psoc_component_obj_detach(psoc,
\t\t\t\t\tWLAN_UMAC_COMP_POLICY_MGR,
\t\t\t\t\tpolicy_mgr_ctx);
\tqdf_mem_free(policy_mgr_ctx);

\treturn QDF_STATUS_SUCCESS;
}""",
                """/* COS17_R7_W5_POLICY_MGR_INIT_DEINIT_FIX */
static QDF_STATUS policy_mgr_psoc_obj_create_cb(struct wlan_objmgr_psoc *psoc,
\t\tvoid *data)
{
\tstruct policy_mgr_psoc_priv_obj *policy_mgr_ctx;
\tQDF_STATUS status;

\tpolicy_mgr_ctx = qdf_mem_malloc(
\t\tsizeof(struct policy_mgr_psoc_priv_obj));
\tif (!policy_mgr_ctx)
\t\treturn QDF_STATUS_E_FAILURE;

\tpolicy_mgr_ctx->psoc = psoc;
\tpolicy_mgr_ctx->old_hw_mode_index = POLICY_MGR_DEFAULT_HW_MODE_INDEX;
\tpolicy_mgr_ctx->new_hw_mode_index = POLICY_MGR_DEFAULT_HW_MODE_INDEX;

\tstatus = wlan_objmgr_psoc_component_obj_attach(psoc,
\t\t\tWLAN_UMAC_COMP_POLICY_MGR,
\t\t\tpolicy_mgr_ctx,
\t\t\tQDF_STATUS_SUCCESS);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tpolicy_mgr_err("Failed to attach policy_mgr ctx");
\t\tqdf_mem_free(policy_mgr_ctx);
\t\treturn status;
\t}

\treturn QDF_STATUS_SUCCESS;
}

static QDF_STATUS policy_mgr_psoc_obj_destroy_cb(struct wlan_objmgr_psoc *psoc,
\t\tvoid *data)
{
\tstruct policy_mgr_psoc_priv_obj *policy_mgr_ctx;

\tpolicy_mgr_ctx = policy_mgr_get_context(psoc);
\tif (!policy_mgr_ctx) {
\t\tpolicy_mgr_err("invalid context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\twlan_objmgr_psoc_component_obj_detach(psoc,
\t\t\t\t\tWLAN_UMAC_COMP_POLICY_MGR,
\t\t\t\t\tpolicy_mgr_ctx);
\tqdf_mem_free(policy_mgr_ctx);

\treturn QDF_STATUS_SUCCESS;
}""",
            ),
            # 5B: L344-387 open/close work & mutex destroy ordering
            (
                """\tif (QDF_IS_STATUS_ERROR(qdf_delayed_work_create(
\t\t\t\t&pm_ctx->sta_ap_intf_check_work,
\t\t\t\tpolicy_mgr_check_sta_ap_concurrent_ch_intf,
\t\t\t\tpm_ctx))) {
\t\tpolicy_mgr_err("Failed to create dealyed work queue");
\t\tqdf_mutex_destroy(&pm_ctx->qdf_conc_list_lock);
\t\tqdf_mem_free(pm_ctx->sta_ap_intf_check_work_info);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\treturn QDF_STATUS_SUCCESS;
}

QDF_STATUS policy_mgr_psoc_close(struct wlan_objmgr_psoc *psoc)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tif (!QDF_IS_STATUS_SUCCESS(qdf_mutex_destroy(
\t\t&pm_ctx->qdf_conc_list_lock))) {
\t\tpolicy_mgr_err("Failed to destroy qdf_conc_list_lock");
\t\tQDF_ASSERT(0);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tif (pm_ctx->hw_mode.hw_mode_list) {
\t\tqdf_mem_free(pm_ctx->hw_mode.hw_mode_list);
\t\tpm_ctx->hw_mode.hw_mode_list = NULL;
\t\tpolicy_mgr_debug("HW list is freed");
\t}

\tif (pm_ctx->sta_ap_intf_check_work_info) {
\t\tqdf_delayed_work_destroy(&pm_ctx->sta_ap_intf_check_work);
\t\tqdf_mem_free(pm_ctx->sta_ap_intf_check_work_info);
\t\tpm_ctx->sta_ap_intf_check_work_info = NULL;
\t}

\treturn QDF_STATUS_SUCCESS;
}""",
                """\tif (QDF_IS_STATUS_ERROR(qdf_delayed_work_create(
\t\t\t\t&pm_ctx->sta_ap_intf_check_work,
\t\t\t\tpolicy_mgr_check_sta_ap_concurrent_ch_intf,
\t\t\t\tpm_ctx))) {
\t\tpolicy_mgr_err("Failed to create dealyed work queue");
\t\tqdf_mutex_destroy(&pm_ctx->qdf_conc_list_lock);
\t\tqdf_mem_free(pm_ctx->sta_ap_intf_check_work_info);
\t\tpm_ctx->sta_ap_intf_check_work_info = NULL;
\t\treturn QDF_STATUS_E_FAILURE;
\t}

#ifdef FEATURE_WLAN_MCC_TO_SCC_SWITCH
\tqdf_create_work(0, &pm_ctx->nan_sap_conc_work,
\t\t\tpolicy_mgr_nan_disable_work, psoc);
#endif

\treturn QDF_STATUS_SUCCESS;
}

QDF_STATUS policy_mgr_psoc_close(struct wlan_objmgr_psoc *psoc)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

#ifdef FEATURE_WLAN_MCC_TO_SCC_SWITCH
\tqdf_destroy_work(0, &pm_ctx->nan_sap_conc_work);
#endif

\tif (pm_ctx->sta_ap_intf_check_work_info) {
\t\tqdf_delayed_work_destroy(&pm_ctx->sta_ap_intf_check_work);
\t\tqdf_mem_free(pm_ctx->sta_ap_intf_check_work_info);
\t\tpm_ctx->sta_ap_intf_check_work_info = NULL;
\t}

\tif (pm_ctx->hw_mode.hw_mode_list) {
\t\tqdf_mem_free(pm_ctx->hw_mode.hw_mode_list);
\t\tpm_ctx->hw_mode.hw_mode_list = NULL;
\t\tpm_ctx->num_dbs_hw_modes = 0;
\t\tpolicy_mgr_debug("HW list is freed");
\t}

\tif (!QDF_IS_STATUS_SUCCESS(qdf_mutex_destroy(
\t\t&pm_ctx->qdf_conc_list_lock))) {
\t\tpolicy_mgr_err("Failed to destroy qdf_conc_list_lock");
\t\tQDF_ASSERT(0);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\treturn QDF_STATUS_SUCCESS;
}""",
            ),
            # 5C: L479-506 unwind timer/events on error in policy_mgr_psoc_enable
            (
                """\t/* init connection_update_done_evt */
\tstatus = policy_mgr_init_connection_update(pm_ctx);
\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\tpolicy_mgr_err("connection_update_done_evt init failed");
\t\treturn status;
\t}

\tstatus = qdf_event_create(&pm_ctx->opportunistic_update_done_evt);
\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\tpolicy_mgr_err("opportunistic_update_done_evt init failed");
\t\treturn status;
\t}

\tstatus = qdf_event_create(&pm_ctx->channel_switch_complete_evt);
\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\tpolicy_mgr_err("channel_switch_complete_evt init failed");
\t\treturn status;
\t}
\tpolicy_mgr_get_mcc_adaptive_sch(psoc, &enable_mcc_adaptive_sch);
\tpolicy_mgr_set_dynamic_mcc_adaptive_sch(psoc, enable_mcc_adaptive_sch);
\tpm_ctx->hw_mode_change_in_progress = POLICY_MGR_HW_MODE_NOT_IN_PROGRESS;
\t/* reset sap mandatory channels */
\tstatus = policy_mgr_reset_sap_mandatory_channels(pm_ctx);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tpolicy_mgr_err("failed to reset mandatory channels");
\t\treturn status;
\t}""",
                """\t/* init connection_update_done_evt */
\tstatus = policy_mgr_init_connection_update(pm_ctx);
\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\tpolicy_mgr_err("connection_update_done_evt init failed");
\t\tqdf_mc_timer_destroy(&pm_ctx->dbs_opportunistic_timer);
\t\treturn status;
\t}

\tstatus = qdf_event_create(&pm_ctx->opportunistic_update_done_evt);
\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\tpolicy_mgr_err("opportunistic_update_done_evt init failed");
\t\tqdf_event_destroy(&pm_ctx->connection_update_done_evt);
\t\tqdf_mc_timer_destroy(&pm_ctx->dbs_opportunistic_timer);
\t\treturn status;
\t}

\tstatus = qdf_event_create(&pm_ctx->channel_switch_complete_evt);
\tif (!QDF_IS_STATUS_SUCCESS(status)) {
\t\tpolicy_mgr_err("channel_switch_complete_evt init failed");
\t\tqdf_event_destroy(&pm_ctx->opportunistic_update_done_evt);
\t\tqdf_event_destroy(&pm_ctx->connection_update_done_evt);
\t\tqdf_mc_timer_destroy(&pm_ctx->dbs_opportunistic_timer);
\t\treturn status;
\t}
\tpolicy_mgr_get_mcc_adaptive_sch(psoc, &enable_mcc_adaptive_sch);
\tpolicy_mgr_set_dynamic_mcc_adaptive_sch(psoc, enable_mcc_adaptive_sch);
\tpm_ctx->hw_mode_change_in_progress = POLICY_MGR_HW_MODE_NOT_IN_PROGRESS;
\t/* reset sap mandatory channels */
\tstatus = policy_mgr_reset_sap_mandatory_channels(pm_ctx);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tpolicy_mgr_err("failed to reset mandatory channels");
\t\tqdf_event_destroy(&pm_ctx->channel_switch_complete_evt);
\t\tqdf_event_destroy(&pm_ctx->opportunistic_update_done_evt);
\t\tqdf_event_destroy(&pm_ctx->connection_update_done_evt);
\t\tqdf_mc_timer_destroy(&pm_ctx->dbs_opportunistic_timer);
\t\treturn status;
\t}""",
            ),
            # 5D: L752 clear wlan_hdd_indicate_active_ndp_cnt
            (
                """\tpm_ctx->hdd_cbacks.hdd_get_ap_6ghz_capable = NULL;
\tpm_ctx->hdd_cbacks.wlan_get_ap_prefer_conc_ch_params = NULL;""",
                """\tpm_ctx->hdd_cbacks.hdd_get_ap_6ghz_capable = NULL;
\tpm_ctx->hdd_cbacks.wlan_hdd_indicate_active_ndp_cnt = NULL;
\tpm_ctx->hdd_cbacks.wlan_get_ap_prefer_conc_ch_params = NULL;""",
            ),
        ],
    )

    # 6. wlan_policy_mgr_ucfg.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/cmn_services/policy_mgr/src/wlan_policy_mgr_ucfg.c",
        "COS17_R7_W5_POLICY_MGR_UCFG_FIX",
        "wlan_policy_mgr_ucfg.c: call policy_mgr_deinit_cfg instead of double-destroying policy_mgr_psoc_close on open failure",
        [
            (
                """\tstatus = policy_mgr_psoc_open(psoc);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tpolicy_mgr_err("psoc open fail");
\t\tpolicy_mgr_psoc_close(psoc);
\t\treturn status;
\t}""",
                """\t/* COS17_R7_W5_POLICY_MGR_UCFG_FIX */
\tstatus = policy_mgr_psoc_open(psoc);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tpolicy_mgr_err("psoc open fail");
\t\tpolicy_mgr_deinit_cfg(psoc);
\t\treturn status;
\t}""",
            ),
        ],
    )

    # 7. wlan_policy_mgr_core.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/cmn_services/policy_mgr/src/wlan_policy_mgr_core.c",
        "COS17_R7_W5_POLICY_MGR_CORE_FIX",
        "wlan_policy_mgr_core.c: hw_mode_list/NULL checks, restore_deleted_conn_info/PCL/SBS bounds, add_24g index fix, sme_nss_update check",
        [
            # 7A: L345 check hw_mode_list in policy_mgr_get_matching_hw_mode_index
            (
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn found;
\t}

\tfor (i = 0; i < pm_ctx->num_dbs_hw_modes; i++) {
\t\tt_mac0_tx_ss = POLICY_MGR_HW_MODE_MAC0_TX_STREAMS_GET(""",
                """\t/* COS17_R7_W5_POLICY_MGR_CORE_FIX */
\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || !pm_ctx->hw_mode.hw_mode_list) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn found;
\t}

\tfor (i = 0; i < pm_ctx->num_dbs_hw_modes; i++) {
\t\tt_mac0_tx_ss = POLICY_MGR_HW_MODE_MAC0_TX_STREAMS_GET(""",
            ),
            # 7B: L494 check hw_mode and hw_mode_list in policy_mgr_get_hw_mode_from_idx
            (
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tif (!pm_ctx->num_dbs_hw_modes) {
\t\tpolicy_mgr_err("No dbs hw modes available");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || !hw_mode) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tif (!pm_ctx->num_dbs_hw_modes || !pm_ctx->hw_mode.hw_mode_list) {
\t\tpolicy_mgr_err("No dbs hw modes available");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            # 7C: L828 restore_deleted_conn_info bounds and NULL check
            (
                """\tif (MAX_NUMBER_OF_CONC_CONNECTIONS <= num_cxn_del || 0 == num_cxn_del) {
\t\tpolicy_mgr_err("Failed to restore %d/%d deleted information",
\t\t\t\tnum_cxn_del, MAX_NUMBER_OF_CONC_CONNECTIONS);
\t\treturn;
\t}
\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}

\tqdf_mutex_acquire(&pm_ctx->qdf_conc_list_lock);
\tconn_index = policy_mgr_get_connection_count(psoc);
\tif (MAX_NUMBER_OF_CONC_CONNECTIONS <= conn_index) {
\t\tqdf_mutex_release(&pm_ctx->qdf_conc_list_lock);
\t\tpolicy_mgr_err("Failed to restore the deleted information %d/%d",
\t\t\tconn_index, MAX_NUMBER_OF_CONC_CONNECTIONS);
\t\treturn;
\t}

\tqdf_mem_copy(&pm_conc_connection_list[conn_index], info,
\t\t\tnum_cxn_del * sizeof(*info));
\tpm_ctx->no_of_active_sessions[info->mode] += num_cxn_del;""",
                """\tif (!info || MAX_NUMBER_OF_CONC_CONNECTIONS <= num_cxn_del ||
\t    0 == num_cxn_del) {
\t\tpolicy_mgr_err("Failed to restore %d/%d deleted information",
\t\t\t\tnum_cxn_del, MAX_NUMBER_OF_CONC_CONNECTIONS);
\t\treturn;
\t}
\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}

\tqdf_mutex_acquire(&pm_ctx->qdf_conc_list_lock);
\tconn_index = policy_mgr_get_connection_count(psoc);
\tif (MAX_NUMBER_OF_CONC_CONNECTIONS <= conn_index ||
\t    num_cxn_del > MAX_NUMBER_OF_CONC_CONNECTIONS - conn_index) {
\t\tqdf_mutex_release(&pm_ctx->qdf_conc_list_lock);
\t\tpolicy_mgr_err("Failed to restore the deleted information %d/%d",
\t\t\tconn_index, MAX_NUMBER_OF_CONC_CONNECTIONS);
\t\treturn;
\t}

\tqdf_mem_copy(&pm_conc_connection_list[conn_index], info,
\t\t\tnum_cxn_del * sizeof(*info));
\tif ((uint32_t)info->mode < QDF_MAX_NO_OF_MODE)
\t\tpm_ctx->no_of_active_sessions[info->mode] += num_cxn_del;""",
            ),
            # 7D: L876 guard !vdev_mac_map in policy_mgr_update_hw_mode_conn_info
            (
                """void policy_mgr_update_hw_mode_conn_info(struct wlan_objmgr_psoc *psoc,
\t\t\t\tuint32_t num_vdev_mac_entries,
\t\t\t\tstruct policy_mgr_vdev_mac_map *vdev_mac_map,
\t\t\t\tstruct policy_mgr_hw_mode_params hw_mode)
{
\tuint32_t i, conn_index, found;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}""",
                """void policy_mgr_update_hw_mode_conn_info(struct wlan_objmgr_psoc *psoc,
\t\t\t\tuint32_t num_vdev_mac_entries,
\t\t\t\tstruct policy_mgr_vdev_mac_map *vdev_mac_map,
\t\t\t\tstruct policy_mgr_hw_mode_params hw_mode)
{
\tuint32_t i, conn_index, found;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tif (!vdev_mac_map) {
\t\tpolicy_mgr_debug("vdev_mac_map is NULL");
\t\treturn;
\t}

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}""",
            ),
            # 7E: L951 guard vdev_mac_map in policy_mgr_pdev_set_hw_mode_cb
            (
                """\tpolicy_mgr_debug("cfgd_hw_mode_index=%d", cfgd_hw_mode_index);

\tfor (i = 0; i < num_vdev_mac_entries; i++)
\t\tpolicy_mgr_debug("vdev_id:%d mac_id:%d",
\t\t\t\tvdev_mac_map[i].vdev_id,
\t\t\t\tvdev_mac_map[i].mac_id);""",
                """\tpolicy_mgr_debug("cfgd_hw_mode_index=%d", cfgd_hw_mode_index);

\tif (vdev_mac_map) {
\t\tfor (i = 0; i < num_vdev_mac_entries; i++)
\t\t\tpolicy_mgr_debug("vdev_id:%d mac_id:%d",
\t\t\t\t\tvdev_mac_map[i].vdev_id,
\t\t\t\t\tvdev_mac_map[i].mac_id);
\t}""",
            ),
            # 7F: L1520 check msg->pcl_len > NUM_CHANNELS
            (
                """\tif (!msg) {
\t\tpolicy_mgr_err("msg is NULL");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tif (!msg || msg->pcl_len > NUM_CHANNELS) {
\t\tpolicy_mgr_err("msg is NULL or invalid pcl_len");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            # 7G: L1616 check !psoc BEFORE policy_mgr_get_context & check !pm_ctx & init reason = 0
            (
                """void pm_dbs_opportunistic_timer_handler(void *data)
{
\tenum policy_mgr_conc_next_action action = PM_NOP;
\tuint32_t session_id;
\tstruct wlan_objmgr_psoc *psoc = (struct wlan_objmgr_psoc *)data;
\tenum policy_mgr_conn_update_reason reason;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx = policy_mgr_get_context(psoc);

\tif (!psoc) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}""",
                """void pm_dbs_opportunistic_timer_handler(void *data)
{
\tenum policy_mgr_conc_next_action action = PM_NOP;
\tuint32_t session_id;
\tstruct wlan_objmgr_psoc *psoc = (struct wlan_objmgr_psoc *)data;
\tenum policy_mgr_conn_update_reason reason = 0;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tif (!psoc) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid pm_ctx");
\t\treturn;
\t}""",
            ),
            # 7H: L1895-1934 policy_mgr_get_sbs_channels bounds & idx < pcl_sz guard
            (
                """\t\t/* fix duplicate issue later */
\t\tif (add_5g_channels)
\t\t\tfor (j = 0; j < available_5g_channels_len; j++)
\t\t\t\tremaining_5g_ch_freqs[
\t\t\t\tremaining_channel_index++] =
\t\t\t\tavailable_5g_ch_freqs[j];
\t} else {
\t\t/* Get list of valid sbs channels for the current
\t\t * connected channel
\t\t */
\t\tfor (j = 0; (j < available_5g_channels_len) &&
\t\t     (j < NUM_CHANNELS) && idx < pcl_sz; j++) {
\t\t\tif (WLAN_REG_IS_FREQUENCY_VALID_5G_SBS(
\t\t\t    cur_5g_ch_freq, available_5g_ch_freqs[j])) {
\t\t\t\tpcl_freqs[idx] = available_5g_ch_freqs[j];
\t\t\t\tpcl_weights[idx] = weight1;
\t\t\t\tidx++;
\t\t\t} else {
\t\t\t\tremaining_5g_ch_freqs[
\t\t\t\t\t\tremaining_channel_index++] =
\t\t\t\t\tavailable_5g_ch_freqs[j];
\t\t\t\tcontinue;
\t\t\t}
\t\t}
\t}

\tif (add_5g_channels) {
\t\tremaining_channel_index =
\t\t\tQDF_MIN(idx + remaining_channel_index, pcl_sz) - idx;""",
                """\t\t/* fix duplicate issue later */
\t\tif (add_5g_channels)
\t\t\tfor (j = 0; j < available_5g_channels_len &&
\t\t\t     j < NUM_CHANNELS &&
\t\t\t     remaining_channel_index < NUM_CHANNELS; j++)
\t\t\t\tremaining_5g_ch_freqs[
\t\t\t\tremaining_channel_index++] =
\t\t\t\tavailable_5g_ch_freqs[j];
\t} else {
\t\t/* Get list of valid sbs channels for the current
\t\t * connected channel
\t\t */
\t\tfor (j = 0; (j < available_5g_channels_len) &&
\t\t     (j < NUM_CHANNELS) && idx < pcl_sz; j++) {
\t\t\tif (WLAN_REG_IS_FREQUENCY_VALID_5G_SBS(
\t\t\t    cur_5g_ch_freq, available_5g_ch_freqs[j])) {
\t\t\t\tpcl_freqs[idx] = available_5g_ch_freqs[j];
\t\t\t\tpcl_weights[idx] = weight1;
\t\t\t\tidx++;
\t\t\t} else {
\t\t\t\tif (remaining_channel_index < NUM_CHANNELS)
\t\t\t\t\tremaining_5g_ch_freqs[
\t\t\t\t\t\tremaining_channel_index++] =
\t\t\t\t\t\tavailable_5g_ch_freqs[j];
\t\t\t\tcontinue;
\t\t\t}
\t\t}
\t}

\tif (add_5g_channels && idx < pcl_sz) {
\t\tremaining_channel_index =
\t\t\tQDF_MIN(idx + remaining_channel_index, pcl_sz) - idx;""",
            ),
            # 7I: L2147 respect weight_len & check !pcl_channels || !weight_list
            (
                """void policy_mgr_set_weight_of_dfs_passive_channels_to_zero(
\t\tstruct wlan_objmgr_psoc *psoc, uint32_t *pcl_channels,
\t\tuint32_t *len, uint8_t *weight_list, uint32_t weight_len)
{
\tuint8_t i;
\tuint32_t orig_channel_count = 0;
\tbool sta_sap_scc_on_dfs_chan;
\tuint32_t sap_count;
\tenum channel_state channel_state;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}

\tsta_sap_scc_on_dfs_chan =
\t\tpolicy_mgr_is_sta_sap_scc_allowed_on_dfs_chan(psoc);
\tsap_count = policy_mgr_mode_specific_connection_count(psoc,
\t\t\tPM_SAP_MODE, NULL);
\tpolicy_mgr_debug("sta_sap_scc_on_dfs_chan %u, sap_count %u",
\t\t\t sta_sap_scc_on_dfs_chan, sap_count);

\tif (!sta_sap_scc_on_dfs_chan || !sap_count)
\t\treturn;

\tif (len)
\t\torig_channel_count = QDF_MIN(*len, NUM_CHANNELS);
\telse {
\t\tpolicy_mgr_err("invalid number of channel length");
\t\treturn;
\t}""",
                """void policy_mgr_set_weight_of_dfs_passive_channels_to_zero(
\t\tstruct wlan_objmgr_psoc *psoc, uint32_t *pcl_channels,
\t\tuint32_t *len, uint8_t *weight_list, uint32_t weight_len)
{
\tuint32_t i;
\tuint32_t orig_channel_count = 0;
\tbool sta_sap_scc_on_dfs_chan;
\tuint32_t sap_count;
\tenum channel_state channel_state;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}

\tif (!pcl_channels || !weight_list || !len) {
\t\tpolicy_mgr_err("Invalid pcl_channels, weight_list or len");
\t\treturn;
\t}

\tsta_sap_scc_on_dfs_chan =
\t\tpolicy_mgr_is_sta_sap_scc_allowed_on_dfs_chan(psoc);
\tsap_count = policy_mgr_mode_specific_connection_count(psoc,
\t\t\tPM_SAP_MODE, NULL);
\tpolicy_mgr_debug("sta_sap_scc_on_dfs_chan %u, sap_count %u",
\t\t\t sta_sap_scc_on_dfs_chan, sap_count);

\tif (!sta_sap_scc_on_dfs_chan || !sap_count)
\t\treturn;

\torig_channel_count = QDF_MIN(*len, (uint32_t)NUM_CHANNELS);
\torig_channel_count = QDF_MIN(orig_channel_count, weight_len);""",
            ),
            # 7J: L2337 *index = i -> *index += i
            (
                """\t\tpcl_weights[i + *index] = weight;
\t\tpcl_freqs[i + *index] = chlist_24g[i];
\t}

\t*index = i;
\tpolicy_mgr_debug("Add 24g chlist len %d len %d index %d",""",
                """\t\tpcl_weights[i + *index] = weight;
\t\tpcl_freqs[i + *index] = chlist_24g[i];
\t}

\t*index += i;
\tpolicy_mgr_debug("Add 24g chlist len %d len %d index %d",""",
            ),
            # 7K: L2381 check !pcl_weights & L2423 cap i < NUM_CHANNELS
            (
                """\tif ((!pcl_channels) || (!len)) {
\t\tpolicy_mgr_err("pcl_channels or len is NULL");
\t\treturn status;
\t}""",
                """\tif ((!pcl_channels) || (!pcl_weights) || (!len)) {
\t\tpolicy_mgr_err("pcl_channels, pcl_weights or len is NULL");
\t\treturn status;
\t}""",
            ),
            (
                """\t/* Let's divide the list in 2.4 & 5 Ghz lists */
\tfor (i = 0; i < num_channels; i++) {""",
                """\t/* Let's divide the list in 2.4 & 5 Ghz lists */
\tfor (i = 0; i < num_channels && i < NUM_CHANNELS; i++) {""",
            ),
            # 7L: L3046 check sme_nss_update_request
            (
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn status;
\t}
\tif (next_action == PM_DBS2 && band == POLICY_MGR_BAND_5)""",
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn status;
\t}
\tif (!pm_ctx->sme_cbacks.sme_nss_update_request) {
\t\tpolicy_mgr_err("sme_nss_update_request is NULL");
\t\treturn status;
\t}
\tif (next_action == PM_DBS2 && band == POLICY_MGR_BAND_5)""",
            ),
        ],
    )

    # 8. wlan_policy_mgr_get_set_utils.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/cmn_services/policy_mgr/src/wlan_policy_mgr_get_set_utils.c",
        "COS17_R7_W5_POLICY_MGR_UTILS_FIX",
        "wlan_policy_mgr_get_set_utils.c: fix hw_mode_list/mac_phy_cap/mode bounds, callbacks, deadlock in is_restart_sap_required, return value",
        [
            # 8A: L688-796 policy_mgr_update_hw_mode_list, policy_mgr_init_dbs_hw_mode, policy_mgr_dump_dbs_hw_mode
            (
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tinfo = &tgt_hdl->info;
\tif (!info->service_ext_param.num_hw_modes) {
\t\tpolicy_mgr_err("Number of HW modes: %d",
\t\t\t       info->service_ext_param.num_hw_modes);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\t/*
\t * This list was updated as part of service ready event. Re-populate
\t * HW mode list from the device capabilities.
\t */
\tif (pm_ctx->hw_mode.hw_mode_list) {
\t\tqdf_mem_free(pm_ctx->hw_mode.hw_mode_list);
\t\tpm_ctx->hw_mode.hw_mode_list = NULL;
\t\tpolicy_mgr_debug("DBS list is freed");
\t}

\tpm_ctx->num_dbs_hw_modes = info->service_ext_param.num_hw_modes;
\tpm_ctx->hw_mode.hw_mode_list =
\t\tqdf_mem_malloc(sizeof(*pm_ctx->hw_mode.hw_mode_list) *
\t\tpm_ctx->num_dbs_hw_modes);
\tif (!pm_ctx->hw_mode.hw_mode_list) {
\t\tpm_ctx->num_dbs_hw_modes = 0;
\t\treturn QDF_STATUS_E_NOMEM;
\t}

\tpolicy_mgr_debug("Updated HW mode list: Num modes:%d",
\t\tpm_ctx->num_dbs_hw_modes);

\tfor (i = 0; i < pm_ctx->num_dbs_hw_modes; i++) {
\t\t/* Update for MAC0 */
\t\ttmp = &info->mac_phy_cap[j++];
\t\tpolicy_mgr_get_hw_mode_params(tmp, &mac0_ss_bw_info);
\t\thw_config_type = tmp->hw_mode_config_type;
\t\tdbs_mode = HW_MODE_DBS_NONE;
\t\tsbs_mode = HW_MODE_SBS_NONE;
\t\tmac1_ss_bw_info.mac_tx_stream = 0;
\t\tmac1_ss_bw_info.mac_rx_stream = 0;
\t\tmac1_ss_bw_info.mac_bw = 0;

\t\t/* SBS and DBS have dual MAC. Upto 2 MACs are considered. */
\t\tif ((hw_config_type == WMI_HW_MODE_DBS) ||
\t\t\t(hw_config_type == WMI_HW_MODE_SBS_PASSIVE) ||
\t\t\t(hw_config_type == WMI_HW_MODE_SBS)) {
\t\t\t/* Update for MAC1 */
\t\t\ttmp = &info->mac_phy_cap[j++];
\t\t\tpolicy_mgr_get_hw_mode_params(tmp, &mac1_ss_bw_info);
\t\t\tif (hw_config_type == WMI_HW_MODE_DBS)
\t\t\t\tdbs_mode = HW_MODE_DBS;
\t\t\tif ((hw_config_type == WMI_HW_MODE_SBS_PASSIVE) ||
\t\t\t\t(hw_config_type == WMI_HW_MODE_SBS))
\t\t\t\tsbs_mode = HW_MODE_SBS;
\t\t}

\t\t/* Updating HW mode list */
\t\tpolicy_mgr_set_hw_mode_params(psoc, mac0_ss_bw_info,
\t\t\tmac1_ss_bw_info, i, tmp->hw_mode_id, dbs_mode,
\t\t\tsbs_mode);
\t}
\treturn QDF_STATUS_SUCCESS;
}

void policy_mgr_init_dbs_hw_mode(struct wlan_objmgr_psoc *psoc,
\t\tuint32_t num_dbs_hw_modes,
\t\tuint32_t *ev_wlan_dbs_hw_mode_list)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}

\tpm_ctx->num_dbs_hw_modes = num_dbs_hw_modes;
\tpm_ctx->hw_mode.hw_mode_list =
\t\tqdf_mem_malloc(sizeof(*pm_ctx->hw_mode.hw_mode_list) *
\t\tpm_ctx->num_dbs_hw_modes);
\tif (!pm_ctx->hw_mode.hw_mode_list) {
\t\tpm_ctx->num_dbs_hw_modes = 0;
\t\treturn;
\t}

\tqdf_mem_copy(pm_ctx->hw_mode.hw_mode_list,
\t\tev_wlan_dbs_hw_mode_list,
\t\t(sizeof(*pm_ctx->hw_mode.hw_mode_list) *
\t\tpm_ctx->num_dbs_hw_modes));
}

void policy_mgr_dump_dbs_hw_mode(struct wlan_objmgr_psoc *psoc)
{
\tuint32_t i, param;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}""",
                """\t/* COS17_R7_W5_POLICY_MGR_UTILS_FIX */
\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || !tgt_hdl) {
\t\tpolicy_mgr_err("Invalid Context or tgt_hdl");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tinfo = &tgt_hdl->info;
\tif (!info->service_ext_param.num_hw_modes ||
\t    info->service_ext_param.num_hw_modes >
\t    (U32_MAX / sizeof(*pm_ctx->hw_mode.hw_mode_list))) {
\t\tpolicy_mgr_err("Number of HW modes: %d",
\t\t\t       info->service_ext_param.num_hw_modes);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\t/*
\t * This list was updated as part of service ready event. Re-populate
\t * HW mode list from the device capabilities.
\t */
\tif (pm_ctx->hw_mode.hw_mode_list) {
\t\tqdf_mem_free(pm_ctx->hw_mode.hw_mode_list);
\t\tpm_ctx->hw_mode.hw_mode_list = NULL;
\t\tpm_ctx->num_dbs_hw_modes = 0;
\t\tpolicy_mgr_debug("DBS list is freed");
\t}

\tpm_ctx->num_dbs_hw_modes = info->service_ext_param.num_hw_modes;
\tpm_ctx->hw_mode.hw_mode_list =
\t\tqdf_mem_malloc(sizeof(*pm_ctx->hw_mode.hw_mode_list) *
\t\tpm_ctx->num_dbs_hw_modes);
\tif (!pm_ctx->hw_mode.hw_mode_list) {
\t\tpm_ctx->num_dbs_hw_modes = 0;
\t\treturn QDF_STATUS_E_NOMEM;
\t}

\tpolicy_mgr_debug("Updated HW mode list: Num modes:%d",
\t\tpm_ctx->num_dbs_hw_modes);

\tfor (i = 0; i < pm_ctx->num_dbs_hw_modes; i++) {
\t\tif (j >= PSOC_MAX_MAC_PHY_CAP) {
\t\t\tpolicy_mgr_err("mac_phy_cap index %u exceeds max %u",
\t\t\t\t       j, PSOC_MAX_MAC_PHY_CAP);
\t\t\tpm_ctx->num_dbs_hw_modes = i;
\t\t\tbreak;
\t\t}
\t\t/* Update for MAC0 */
\t\ttmp = &info->mac_phy_cap[j++];
\t\tpolicy_mgr_get_hw_mode_params(tmp, &mac0_ss_bw_info);
\t\thw_config_type = tmp->hw_mode_config_type;
\t\tdbs_mode = HW_MODE_DBS_NONE;
\t\tsbs_mode = HW_MODE_SBS_NONE;
\t\tmac1_ss_bw_info.mac_tx_stream = 0;
\t\tmac1_ss_bw_info.mac_rx_stream = 0;
\t\tmac1_ss_bw_info.mac_bw = 0;

\t\t/* SBS and DBS have dual MAC. Upto 2 MACs are considered. */
\t\tif ((hw_config_type == WMI_HW_MODE_DBS) ||
\t\t\t(hw_config_type == WMI_HW_MODE_SBS_PASSIVE) ||
\t\t\t(hw_config_type == WMI_HW_MODE_SBS)) {
\t\t\tif (j >= PSOC_MAX_MAC_PHY_CAP) {
\t\t\t\tpolicy_mgr_err("mac_phy_cap MAC1 index %u exceeds max %u",
\t\t\t\t\t       j, PSOC_MAX_MAC_PHY_CAP);
\t\t\t\tpm_ctx->num_dbs_hw_modes = i;
\t\t\t\tbreak;
\t\t\t}
\t\t\t/* Update for MAC1 */
\t\t\ttmp = &info->mac_phy_cap[j++];
\t\t\tpolicy_mgr_get_hw_mode_params(tmp, &mac1_ss_bw_info);
\t\t\tif (hw_config_type == WMI_HW_MODE_DBS)
\t\t\t\tdbs_mode = HW_MODE_DBS;
\t\t\tif ((hw_config_type == WMI_HW_MODE_SBS_PASSIVE) ||
\t\t\t\t(hw_config_type == WMI_HW_MODE_SBS))
\t\t\t\tsbs_mode = HW_MODE_SBS;
\t\t}

\t\t/* Updating HW mode list */
\t\tpolicy_mgr_set_hw_mode_params(psoc, mac0_ss_bw_info,
\t\t\tmac1_ss_bw_info, i, tmp->hw_mode_id, dbs_mode,
\t\t\tsbs_mode);
\t}
\treturn QDF_STATUS_SUCCESS;
}

void policy_mgr_init_dbs_hw_mode(struct wlan_objmgr_psoc *psoc,
\t\tuint32_t num_dbs_hw_modes,
\t\tuint32_t *ev_wlan_dbs_hw_mode_list)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}

\tif (pm_ctx->hw_mode.hw_mode_list) {
\t\tqdf_mem_free(pm_ctx->hw_mode.hw_mode_list);
\t\tpm_ctx->hw_mode.hw_mode_list = NULL;
\t\tpm_ctx->num_dbs_hw_modes = 0;
\t}

\tif (!num_dbs_hw_modes || !ev_wlan_dbs_hw_mode_list ||
\t    num_dbs_hw_modes >
\t    (U32_MAX / sizeof(*pm_ctx->hw_mode.hw_mode_list))) {
\t\tpolicy_mgr_err("Invalid dbs hw mode list params %u",
\t\t\t       num_dbs_hw_modes);
\t\treturn;
\t}

\tpm_ctx->num_dbs_hw_modes = num_dbs_hw_modes;
\tpm_ctx->hw_mode.hw_mode_list =
\t\tqdf_mem_malloc(sizeof(*pm_ctx->hw_mode.hw_mode_list) *
\t\tpm_ctx->num_dbs_hw_modes);
\tif (!pm_ctx->hw_mode.hw_mode_list) {
\t\tpm_ctx->num_dbs_hw_modes = 0;
\t\treturn;
\t}

\tqdf_mem_copy(pm_ctx->hw_mode.hw_mode_list,
\t\tev_wlan_dbs_hw_mode_list,
\t\t(sizeof(*pm_ctx->hw_mode.hw_mode_list) *
\t\tpm_ctx->num_dbs_hw_modes));
}

void policy_mgr_dump_dbs_hw_mode(struct wlan_objmgr_psoc *psoc)
{
\tuint32_t i, param;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || !pm_ctx->hw_mode.hw_mode_list) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}""",
            ),
            # 8B: L1012 & L1044 check hw_mode_list
            (
                """bool policy_mgr_find_if_hwlist_has_dbs(struct wlan_objmgr_psoc *psoc)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tuint32_t param, i, found = 0;

\tpm_ctx = policy_mgr_get_context(psoc);

\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn false;
\t}""",
                """bool policy_mgr_find_if_hwlist_has_dbs(struct wlan_objmgr_psoc *psoc)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tuint32_t param, i, found = 0;

\tpm_ctx = policy_mgr_get_context(psoc);

\tif (!pm_ctx || !pm_ctx->hw_mode.hw_mode_list) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn false;
\t}""",
            ),
            (
                """static bool policy_mgr_find_if_hwlist_has_sbs(struct wlan_objmgr_psoc *psoc)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tuint32_t param, i, found = 0;

\tpm_ctx = policy_mgr_get_context(psoc);

\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn false;
\t}""",
                """static bool policy_mgr_find_if_hwlist_has_sbs(struct wlan_objmgr_psoc *psoc)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tuint32_t param, i, found = 0;

\tpm_ctx = policy_mgr_get_context(psoc);

\tif (!pm_ctx || !pm_ctx->hw_mode.hw_mode_list) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn false;
\t}""",
            ),
            # 8C: L1156 check hw_mode_list in policy_mgr_get_dbs_hw_modes
            (
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\t/* To check 1x1 capability */""",
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || !pm_ctx->hw_mode.hw_mode_list) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\t/* To check 1x1 capability */""",
            ),
            # 8D: L1550 & L1597 check sme_soc_set_dual_mac_config
            (
                """\tcfg.set_dual_mac_cb = policy_mgr_soc_set_dual_mac_cfg_cb;

\tpolicy_mgr_debug("scan_config:%x fw_mode_config:%x",
\t\t\tcfg.scan_config, cfg.fw_mode_config);

\tstatus = pm_ctx->sme_cbacks.sme_soc_set_dual_mac_config(cfg);
\tif (status != QDF_STATUS_SUCCESS)
\t\tpolicy_mgr_err("sme_soc_set_dual_mac_config failed %d", status);
}

void policy_mgr_set_dual_mac_fw_mode_config(struct wlan_objmgr_psoc *psoc,
\t\t\tuint8_t dbs, uint8_t dfs)
{
\tstruct policy_mgr_dual_mac_config cfg;
\tQDF_STATUS status;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}

\t/* Any non-zero positive value is treated as 1 */
\tif (dbs != 0)
\t\tdbs = 1;
\tif (dfs != 0)
\t\tdfs = 1;

\tstatus = policy_mgr_get_updated_scan_config(psoc, &cfg.scan_config,
\t\t\tpolicy_mgr_get_dbs_scan_config(psoc),
\t\t\tpolicy_mgr_get_dbs_plus_agile_scan_config(psoc),
\t\t\tpolicy_mgr_get_single_mac_scan_with_dfs_config(psoc));
\tif (status != QDF_STATUS_SUCCESS) {
\t\tpolicy_mgr_err("policy_mgr_get_updated_scan_config failed %d",
\t\t\tstatus);
\t\treturn;
\t}

\tstatus = policy_mgr_get_updated_fw_mode_config(psoc,
\t\t\t\t&cfg.fw_mode_config, dbs, dfs);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tpolicy_mgr_err("policy_mgr_get_updated_fw_mode_config failed %d",
\t\t\tstatus);
\t\treturn;
\t}

\tcfg.set_dual_mac_cb = policy_mgr_soc_set_dual_mac_cfg_cb;

\tpolicy_mgr_debug("scan_config:%x fw_mode_config:%x",
\t\t\tcfg.scan_config, cfg.fw_mode_config);

\tstatus = pm_ctx->sme_cbacks.sme_soc_set_dual_mac_config(cfg);""",
                """\tcfg.set_dual_mac_cb = policy_mgr_soc_set_dual_mac_cfg_cb;

\tpolicy_mgr_debug("scan_config:%x fw_mode_config:%x",
\t\t\tcfg.scan_config, cfg.fw_mode_config);

\tif (!pm_ctx->sme_cbacks.sme_soc_set_dual_mac_config) {
\t\tpolicy_mgr_err("sme_soc_set_dual_mac_config is NULL");
\t\treturn;
\t}
\tstatus = pm_ctx->sme_cbacks.sme_soc_set_dual_mac_config(cfg);
\tif (status != QDF_STATUS_SUCCESS)
\t\tpolicy_mgr_err("sme_soc_set_dual_mac_config failed %d", status);
}

void policy_mgr_set_dual_mac_fw_mode_config(struct wlan_objmgr_psoc *psoc,
\t\t\tuint8_t dbs, uint8_t dfs)
{
\tstruct policy_mgr_dual_mac_config cfg;
\tQDF_STATUS status;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}

\t/* Any non-zero positive value is treated as 1 */
\tif (dbs != 0)
\t\tdbs = 1;
\tif (dfs != 0)
\t\tdfs = 1;

\tstatus = policy_mgr_get_updated_scan_config(psoc, &cfg.scan_config,
\t\t\tpolicy_mgr_get_dbs_scan_config(psoc),
\t\t\tpolicy_mgr_get_dbs_plus_agile_scan_config(psoc),
\t\t\tpolicy_mgr_get_single_mac_scan_with_dfs_config(psoc));
\tif (status != QDF_STATUS_SUCCESS) {
\t\tpolicy_mgr_err("policy_mgr_get_updated_scan_config failed %d",
\t\t\tstatus);
\t\treturn;
\t}

\tstatus = policy_mgr_get_updated_fw_mode_config(psoc,
\t\t\t\t&cfg.fw_mode_config, dbs, dfs);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tpolicy_mgr_err("policy_mgr_get_updated_fw_mode_config failed %d",
\t\t\tstatus);
\t\treturn;
\t}

\tcfg.set_dual_mac_cb = policy_mgr_soc_set_dual_mac_cfg_cb;

\tpolicy_mgr_debug("scan_config:%x fw_mode_config:%x",
\t\t\tcfg.scan_config, cfg.fw_mode_config);

\tif (!pm_ctx->sme_cbacks.sme_soc_set_dual_mac_config) {
\t\tpolicy_mgr_err("sme_soc_set_dual_mac_config is NULL");
\t\treturn;
\t}
\tstatus = pm_ctx->sme_cbacks.sme_soc_set_dual_mac_config(cfg);""",
            ),
            # 8E: L1796-1856 mode bounds & guard no_of_open_sessions[mode]--
            (
                """void policy_mgr_set_concurrency_mode(struct wlan_objmgr_psoc *psoc,
\t\t\t\t     enum QDF_OPMODE mode)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid context");
\t\treturn;
\t}""",
                """void policy_mgr_set_concurrency_mode(struct wlan_objmgr_psoc *psoc,
\t\t\t\t     enum QDF_OPMODE mode)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || (uint32_t)mode >= QDF_MAX_NO_OF_MODE) {
\t\tpolicy_mgr_err("Invalid context or mode %d", mode);
\t\treturn;
\t}""",
            ),
            (
                """void policy_mgr_clear_concurrency_mode(struct wlan_objmgr_psoc *psoc,
\t\t\t\t       enum QDF_OPMODE mode)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid context");
\t\treturn;
\t}

\tswitch (mode) {
\tcase QDF_STA_MODE:
\tcase QDF_P2P_CLIENT_MODE:
\tcase QDF_P2P_GO_MODE:
\tcase QDF_SAP_MODE:
\tcase QDF_MONITOR_MODE:
\t\tpm_ctx->no_of_open_sessions[mode]--;""",
                """void policy_mgr_clear_concurrency_mode(struct wlan_objmgr_psoc *psoc,
\t\t\t\t       enum QDF_OPMODE mode)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || (uint32_t)mode >= QDF_MAX_NO_OF_MODE) {
\t\tpolicy_mgr_err("Invalid context or mode %d", mode);
\t\treturn;
\t}

\tswitch (mode) {
\tcase QDF_STA_MODE:
\tcase QDF_P2P_CLIENT_MODE:
\tcase QDF_P2P_GO_MODE:
\tcase QDF_SAP_MODE:
\tcase QDF_MONITOR_MODE:
\t\tif (pm_ctx->no_of_open_sessions[mode])
\t\t\tpm_ctx->no_of_open_sessions[mode]--;""",
            ),
            # 8F: L1926-1996 mode bounds & sme_rso_stop_cb/start_cb checks
            (
                """void policy_mgr_incr_active_session(struct wlan_objmgr_psoc *psoc,
\t\t\t\tenum QDF_OPMODE mode,
\t\t\t\tuint8_t session_id)
{
\tmac_handle_t mac_handle = cds_get_context(QDF_MODULE_ID_SME);
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tuint32_t conn_6ghz_flag = 0, conn_idx = 0;
\tuint8_t vdev_id = WLAN_INVALID_VDEV_ID;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}""",
                """void policy_mgr_incr_active_session(struct wlan_objmgr_psoc *psoc,
\t\t\t\tenum QDF_OPMODE mode,
\t\t\t\tuint8_t session_id)
{
\tmac_handle_t mac_handle = cds_get_context(QDF_MODULE_ID_SME);
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tuint32_t conn_6ghz_flag = 0, conn_idx = 0;
\tuint8_t vdev_id = WLAN_INVALID_VDEV_ID;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || (uint32_t)mode >= QDF_MAX_NO_OF_MODE) {
\t\tpolicy_mgr_err("Invalid Context or mode %d", mode);
\t\treturn;
\t}""",
            ),
            (
                """\t\t\tpm_ctx->sme_cbacks.sme_rso_stop_cb(
\t\t\t\t\tmac_handle, vdev_id,
\t\t\t\t\tREASON_DRIVER_DISABLED,
\t\t\t\t\tRSO_SET_PCL);

\t\t\tpolicy_mgr_set_pcl_for_existing_combo(psoc, PM_STA_MODE,
\t\t\t\t\t\t\t      vdev_id);
\t\t\tpm_ctx->sme_cbacks.sme_rso_start_cb(
\t\t\t\t\tmac_handle, vdev_id,
\t\t\t\t\tREASON_DRIVER_ENABLED,
\t\t\t\t\tRSO_SET_PCL);""",
                """\t\t\tif (pm_ctx->sme_cbacks.sme_rso_stop_cb)
\t\t\t\tpm_ctx->sme_cbacks.sme_rso_stop_cb(
\t\t\t\t\t\tmac_handle, vdev_id,
\t\t\t\t\t\tREASON_DRIVER_DISABLED,
\t\t\t\t\t\tRSO_SET_PCL);

\t\t\tpolicy_mgr_set_pcl_for_existing_combo(psoc, PM_STA_MODE,
\t\t\t\t\t\t\t      vdev_id);
\t\t\tif (pm_ctx->sme_cbacks.sme_rso_start_cb)
\t\t\t\tpm_ctx->sme_cbacks.sme_rso_start_cb(
\t\t\t\t\t\tmac_handle, vdev_id,
\t\t\t\t\t\tREASON_DRIVER_ENABLED,
\t\t\t\t\t\tRSO_SET_PCL);""",
            ),
            # 8G: L2044 mode bounds in policy_mgr_decr_active_session
            (
                """QDF_STATUS policy_mgr_decr_active_session(struct wlan_objmgr_psoc *psoc,
\t\t\t\tenum QDF_OPMODE mode,
\t\t\t\tuint8_t session_id)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tQDF_STATUS qdf_status;
\tbool mcc_mode;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("context is NULL");
\t\treturn QDF_STATUS_E_EMPTY;
\t}""",
                """QDF_STATUS policy_mgr_decr_active_session(struct wlan_objmgr_psoc *psoc,
\t\t\t\tenum QDF_OPMODE mode,
\t\t\t\tuint8_t session_id)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tQDF_STATUS qdf_status;
\tbool mcc_mode;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || (uint32_t)mode >= QDF_MAX_NO_OF_MODE) {
\t\tpolicy_mgr_err("context is NULL or invalid mode %d", mode);
\t\treturn QDF_STATUS_E_EMPTY;
\t}""",
            ),
            # 8H: L2172 off-by-one conn_index check
            (
                """\tconn_index = policy_mgr_get_connection_count(psoc);
\tif (pm_ctx->cfg.max_conc_cxns < conn_index) {""",
                """\tconn_index = policy_mgr_get_connection_count(psoc);
\tif (pm_ctx->cfg.max_conc_cxns <= conn_index ||
\t    MAX_NUMBER_OF_CONC_CONNECTIONS <= conn_index) {""",
            ),
            # 8I: L3242 mode bounds in num_open_sessions & num_active_sessions
            (
                """QDF_STATUS policy_mgr_mode_specific_num_open_sessions(
\t\tstruct wlan_objmgr_psoc *psoc, enum QDF_OPMODE mode,
\t\tuint8_t *num_sessions)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\t*num_sessions = pm_ctx->no_of_open_sessions[mode];
\treturn QDF_STATUS_SUCCESS;
}

QDF_STATUS policy_mgr_mode_specific_num_active_sessions(
\t\tstruct wlan_objmgr_psoc *psoc, enum QDF_OPMODE mode,
\t\tuint8_t *num_sessions)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\t*num_sessions = pm_ctx->no_of_active_sessions[mode];""",
                """QDF_STATUS policy_mgr_mode_specific_num_open_sessions(
\t\tstruct wlan_objmgr_psoc *psoc, enum QDF_OPMODE mode,
\t\tuint8_t *num_sessions)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || !num_sessions || (uint32_t)mode >= QDF_MAX_NO_OF_MODE) {
\t\tpolicy_mgr_err("Invalid context, num_sessions or mode %d", mode);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\t*num_sessions = pm_ctx->no_of_open_sessions[mode];
\treturn QDF_STATUS_SUCCESS;
}

QDF_STATUS policy_mgr_mode_specific_num_active_sessions(
\t\tstruct wlan_objmgr_psoc *psoc, enum QDF_OPMODE mode,
\t\tuint8_t *num_sessions)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || !num_sessions || (uint32_t)mode >= QDF_MAX_NO_OF_MODE) {
\t\tpolicy_mgr_err("Invalid context, num_sessions or mode %d", mode);
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\t*num_sessions = pm_ctx->no_of_active_sessions[mode];""",
            ),
            # 8J: L3895 widen op_ch_freq_list/vdev_id & L3995 check hw_mode_list & nss_dbs
            (
                """QDF_STATUS policy_mgr_is_chan_ok_for_dnbs(struct wlan_objmgr_psoc *psoc,
\t\t\t\t\t  uint32_t ch_freq, bool *ok)
{
\tuint32_t cc_count = 0, i;
\tuint32_t op_ch_freq_list[MAX_NUMBER_OF_CONC_CONNECTIONS];
\tuint8_t vdev_id[MAX_NUMBER_OF_CONC_CONNECTIONS];""",
                """QDF_STATUS policy_mgr_is_chan_ok_for_dnbs(struct wlan_objmgr_psoc *psoc,
\t\t\t\t\t  uint32_t ch_freq, bool *ok)
{
\tuint32_t cc_count = 0, i;
\tuint32_t op_ch_freq_list[2 * MAX_NUMBER_OF_CONC_CONNECTIONS];
\tuint8_t vdev_id[2 * MAX_NUMBER_OF_CONC_CONNECTIONS];""",
            ),
            (
                """\tif (cc_count <= MAX_NUMBER_OF_CONC_CONNECTIONS) {
\t\tfor (i = 0; i < cc_count; i++) {
\t\t\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(""",
                """\tif (cc_count <= (uint32_t)QDF_ARRAY_SIZE(vdev_id)) {
\t\tfor (i = 0; i < cc_count; i++) {
\t\t\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(""",
            ),
            (
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn final_max_rf_chains;
\t}

\tnss_dbs->single_mac0_band_cap = 0;""",
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || !nss_dbs || !pm_ctx->hw_mode.hw_mode_list) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn final_max_rf_chains;
\t}

\tnss_dbs->single_mac0_band_cap = 0;""",
            ),
            # 8K: L4737 mode bounds in policy_mgr_get_5g_scc_prefer
            (
                """bool policy_mgr_get_5g_scc_prefer(
\tstruct wlan_objmgr_psoc *psoc, enum policy_mgr_con_mode mode)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn false;
\t}

\treturn pm_ctx->cfg.prefer_5g_scc_to_dbs & (1 << mode);
}""",
                """bool policy_mgr_get_5g_scc_prefer(
\tstruct wlan_objmgr_psoc *psoc, enum policy_mgr_con_mode mode)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || (uint32_t)mode >= PM_MAX_NUM_OF_MODE) {
\t\tpolicy_mgr_err("Invalid Context or mode %d", mode);
\t\treturn false;
\t}

\treturn !!(pm_ctx->cfg.prefer_5g_scc_to_dbs & (1U << mode));
}""",
            ),
            # 8L: L4784 release qdf_conc_list_lock before return false (DEADLOCK!)
            (
                """\tif (i == MAX_NUMBER_OF_CONC_CONNECTIONS) {
\t\tpolicy_mgr_err("Invalid vdev id: %d", vdev_id);
\t\treturn false;
\t}""",
                """\tif (i == MAX_NUMBER_OF_CONC_CONNECTIONS) {
\t\tqdf_mutex_release(&pm_ctx->qdf_conc_list_lock);
\t\tpolicy_mgr_err("Invalid vdev id: %d", vdev_id);
\t\treturn false;
\t}""",
            ),
            # 8M: L4824 return WLAN_UMAC_VDEV_ID_MAX (not false/0!)
            (
                """uint8_t policy_mgr_get_roam_enabled_sta_session_id(
\t\t\t\t\tstruct wlan_objmgr_psoc *psoc,
\t\t\t\t\tuint8_t vdev_id)
{
\tuint32_t list[MAX_NUMBER_OF_CONC_CONNECTIONS];
\tuint32_t index, count;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn false;
\t}""",
                """uint8_t policy_mgr_get_roam_enabled_sta_session_id(
\t\t\t\t\tstruct wlan_objmgr_psoc *psoc,
\t\t\t\t\tuint8_t vdev_id)
{
\tuint32_t list[MAX_NUMBER_OF_CONC_CONNECTIONS];
\tuint32_t index, count;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn WLAN_UMAC_VDEV_ID_MAX;
\t}""",
            ),
        ],
    )

    # 9. wlan_policy_mgr_pcl.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/cmn_services/policy_mgr/src/wlan_policy_mgr_pcl.c",
        "COS17_R7_W5_POLICY_MGR_PCL_FIX",
        "wlan_policy_mgr_pcl.c: guard RSO callbacks, NULL pointers, PCL tables, channel/weight bounds, and mode enum",
        [
            # 9A: L205 guard sme_rso_stop_cb / sme_rso_start_cb
            (
                """\t\t\t/* Send RSO stop before sending set pcl command */
\t\t\tpm_ctx->sme_cbacks.sme_rso_stop_cb(
\t\t\t\t\t\tmac_handle, vdev_id,
\t\t\t\t\t\tREASON_DRIVER_DISABLED,
\t\t\t\t\t\tRSO_SET_PCL);

\t\t\tpolicy_mgr_set_pcl_for_existing_combo(psoc, PM_STA_MODE,
\t\t\t\t\t\t\t      vdev_id);

\t\t\tpm_ctx->sme_cbacks.sme_rso_start_cb(
\t\t\t\t\tmac_handle, vdev_id,
\t\t\t\t\tREASON_DRIVER_ENABLED,
\t\t\t\t\tRSO_SET_PCL);""",
                """\t\t\t/* COS17_R7_W5_POLICY_MGR_PCL_FIX */
\t\t\t/* Send RSO stop before sending set pcl command */
\t\t\tif (pm_ctx->sme_cbacks.sme_rso_stop_cb)
\t\t\t\tpm_ctx->sme_cbacks.sme_rso_stop_cb(
\t\t\t\t\t\t\tmac_handle, vdev_id,
\t\t\t\t\t\t\tREASON_DRIVER_DISABLED,
\t\t\t\t\t\t\tRSO_SET_PCL);

\t\t\tpolicy_mgr_set_pcl_for_existing_combo(psoc, PM_STA_MODE,
\t\t\t\t\t\t\t      vdev_id);

\t\t\tif (pm_ctx->sme_cbacks.sme_rso_start_cb)
\t\t\t\tpm_ctx->sme_cbacks.sme_rso_start_cb(
\t\t\t\t\t\tmac_handle, vdev_id,
\t\t\t\t\t\tREASON_DRIVER_ENABLED,
\t\t\t\t\t\tRSO_SET_PCL);""",
            ),
            # 9B: L282 check chan_list
            (
                """\twlan_reg_decide_6g_ap_pwr_type(pdev);
\tpolicy_mgr_update_valid_ch_freq_list(pm_ctx, chan_list, false);""",
                """\twlan_reg_decide_6g_ap_pwr_type(pdev);
\tif (chan_list)
\t\tpolicy_mgr_update_valid_ch_freq_list(pm_ctx, chan_list, false);""",
            ),
            # 9C: L319 check chan_cnt && !chan_freq_list
            (
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tpm_ctx->unsafe_channel_count = chan_cnt >= NUM_CHANNELS ?""",
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tif (chan_cnt && !chan_freq_list) {
\t\tpolicy_mgr_err("chan_freq_list is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tpm_ctx->unsafe_channel_count = chan_cnt >= NUM_CHANNELS ?""",
            ),
            # 9D: L338-378 copy QDF_MIN(weight_len, NUM_CHANNELS), check !pcl_channels || !weight_list, cap j < NUM_CHANNELS
            (
                """\tuint32_t current_channel_list[NUM_CHANNELS];
\tuint8_t org_weight_list[NUM_CHANNELS];
\tuint8_t is_unsafe = 1;
\tuint8_t i, j;
\tuint32_t safe_channel_count = 0, current_channel_count = 0;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tuint8_t scc_on_lte_coex = 0;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}

\tif (len) {
\t\tcurrent_channel_count = QDF_MIN(*len, NUM_CHANNELS);
\t} else {
\t\tpolicy_mgr_err("invalid number of channel length");
\t\treturn;
\t}

\tif (pm_ctx->unsafe_channel_count == 0) {
\t\tpolicy_mgr_debug("There are no unsafe channels");
\t\treturn;
\t}

\tqdf_mem_copy(current_channel_list, pcl_channels,
\t\t     current_channel_count * sizeof(*current_channel_list));
\tqdf_mem_zero(pcl_channels,
\t\t     current_channel_count * sizeof(*pcl_channels));

\tqdf_mem_copy(org_weight_list, weight_list, NUM_CHANNELS);
\tqdf_mem_zero(weight_list, weight_len);

\tpolicy_mgr_get_sta_sap_scc_lte_coex_chnl(psoc, &scc_on_lte_coex);
\tfor (i = 0; i < current_channel_count; i++) {
\t\tis_unsafe = 0;
\t\tfor (j = 0; j < pm_ctx->unsafe_channel_count; j++) {""",
                """\tuint32_t current_channel_list[NUM_CHANNELS];
\tuint8_t org_weight_list[NUM_CHANNELS] = {0};
\tuint8_t is_unsafe = 1;
\tuint32_t i, j;
\tuint32_t safe_channel_count = 0, current_channel_count = 0;
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tuint8_t scc_on_lte_coex = 0;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn;
\t}

\tif (!pcl_channels || !weight_list || !len) {
\t\tpolicy_mgr_err("invalid pcl_channels, weight_list or len");
\t\treturn;
\t}

\tcurrent_channel_count = QDF_MIN(*len, (uint32_t)NUM_CHANNELS);

\tif (pm_ctx->unsafe_channel_count == 0) {
\t\tpolicy_mgr_debug("There are no unsafe channels");
\t\treturn;
\t}

\tqdf_mem_copy(current_channel_list, pcl_channels,
\t\t     current_channel_count * sizeof(*current_channel_list));
\tqdf_mem_zero(pcl_channels,
\t\t     current_channel_count * sizeof(*pcl_channels));

\tqdf_mem_copy(org_weight_list, weight_list,
\t\t     QDF_MIN(weight_len, (uint32_t)NUM_CHANNELS));
\tqdf_mem_zero(weight_list, weight_len);

\tpolicy_mgr_get_sta_sap_scc_lte_coex_chnl(psoc, &scc_on_lte_coex);
\tfor (i = 0; i < current_channel_count; i++) {
\t\tis_unsafe = 0;
\t\tfor (j = 0; j < pm_ctx->unsafe_channel_count &&
\t\t     j < NUM_CHANNELS; j++) {""",
            ),
            # 9E: L1093 check NULL PCL table pointers
            (
                """\t\tif (policy_mgr_is_hw_dbs_capable(psoc) == true &&
\t\t    policy_mgr_is_dbs_allowed_for_concurrency(
\t\t\t\t\t\t\tpsoc, qdf_mode)) {
\t\t\tpcl = (*second_connection_pcl_dbs_table)
\t\t\t\t[second_index][mode][conc_system_pref];
\t\t} else {
\t\t\tpcl = (*second_connection_pcl_non_dbs_table)
\t\t\t\t[second_index][mode][conc_system_pref];
\t\t}

\t\tbreak;
\tcase 2:
\t\tthird_index =
\t\t\tpolicy_mgr_get_third_connection_pcl_table_index(psoc);
\t\tif (PM_MAX_TWO_CONNECTION_MODE == third_index) {
\t\t\tpolicy_mgr_err(
\t\t\t\t"couldn't find index for 3rd connection pcl table");
\t\t\treturn status;
\t\t}
\t\tif (policy_mgr_is_hw_dbs_capable(psoc) == true) {
\t\t\tpcl = (*third_connection_pcl_dbs_table)
\t\t\t\t[third_index][mode][conc_system_pref];
\t\t} else {
\t\t\tpcl = (*third_connection_pcl_non_dbs_table)
\t\t\t\t[third_index][mode][conc_system_pref];
\t\t}""",
                """\t\tif (policy_mgr_is_hw_dbs_capable(psoc) == true &&
\t\t    policy_mgr_is_dbs_allowed_for_concurrency(
\t\t\t\t\t\t\tpsoc, qdf_mode)) {
\t\t\tif (!second_connection_pcl_dbs_table) {
\t\t\t\tpolicy_mgr_err("second_connection_pcl_dbs_table is NULL");
\t\t\t\treturn status;
\t\t\t}
\t\t\tpcl = (*second_connection_pcl_dbs_table)
\t\t\t\t[second_index][mode][conc_system_pref];
\t\t} else {
\t\t\tif (!second_connection_pcl_non_dbs_table) {
\t\t\t\tpolicy_mgr_err("second_connection_pcl_non_dbs_table is NULL");
\t\t\t\treturn status;
\t\t\t}
\t\t\tpcl = (*second_connection_pcl_non_dbs_table)
\t\t\t\t[second_index][mode][conc_system_pref];
\t\t}

\t\tbreak;
\tcase 2:
\t\tthird_index =
\t\t\tpolicy_mgr_get_third_connection_pcl_table_index(psoc);
\t\tif (PM_MAX_TWO_CONNECTION_MODE == third_index) {
\t\t\tpolicy_mgr_err(
\t\t\t\t"couldn't find index for 3rd connection pcl table");
\t\t\treturn status;
\t\t}
\t\tif (policy_mgr_is_hw_dbs_capable(psoc) == true) {
\t\t\tif (!third_connection_pcl_dbs_table) {
\t\t\t\tpolicy_mgr_err("third_connection_pcl_dbs_table is NULL");
\t\t\t\treturn status;
\t\t\t}
\t\t\tpcl = (*third_connection_pcl_dbs_table)
\t\t\t\t[third_index][mode][conc_system_pref];
\t\t} else {
\t\t\tif (!third_connection_pcl_non_dbs_table) {
\t\t\t\tpolicy_mgr_err("third_connection_pcl_non_dbs_table is NULL");
\t\t\t\treturn status;
\t\t\t}
\t\t\tpcl = (*third_connection_pcl_non_dbs_table)
\t\t\t\t[third_index][mode][conc_system_pref];
\t\t}""",
            ),
            # 9F: L2538 check *ch_cnt > NUM_CHANNELS
            (
                """\tif (!ch_freq_list || !ch_cnt) {
\t\tpolicy_mgr_err("NULL parameters");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tif (!ch_freq_list || !ch_cnt || *ch_cnt > NUM_CHANNELS) {
\t\tpolicy_mgr_err("NULL or out-of-range parameters");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            # 9G: L2579 check !ch_freq_list || !list_len & clamp valid_ch_freq_list_count
            (
                """QDF_STATUS policy_mgr_get_valid_chans(struct wlan_objmgr_psoc *psoc,
\t\t\t\t      uint32_t *ch_freq_list,
\t\t\t\t      uint32_t *list_len)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;

\t*list_len = 0;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tif (!pm_ctx->valid_ch_freq_list_count) {
\t\tpolicy_mgr_err("Invalid PM valid channel list");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\t*list_len = pm_ctx->valid_ch_freq_list_count;
\tqdf_mem_copy(ch_freq_list, pm_ctx->valid_ch_freq_list,
\t\t     pm_ctx->valid_ch_freq_list_count *
\t\t     sizeof(pm_ctx->valid_ch_freq_list[0]));""",
                """QDF_STATUS policy_mgr_get_valid_chans(struct wlan_objmgr_psoc *psoc,
\t\t\t\t      uint32_t *ch_freq_list,
\t\t\t\t      uint32_t *list_len)
{
\tstruct policy_mgr_psoc_priv_obj *pm_ctx;
\tuint32_t valid_cnt;

\tif (!ch_freq_list || !list_len) {
\t\tpolicy_mgr_err("ch_freq_list or list_len is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\t*list_len = 0;

\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tif (!pm_ctx->valid_ch_freq_list_count) {
\t\tpolicy_mgr_err("Invalid PM valid channel list");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tvalid_cnt = QDF_MIN(pm_ctx->valid_ch_freq_list_count,
\t\t\t    (uint32_t)NUM_CHANNELS);
\t*list_len = valid_cnt;
\tqdf_mem_copy(ch_freq_list, pm_ctx->valid_ch_freq_list,
\t\t     valid_cnt * sizeof(pm_ctx->valid_ch_freq_list[0]));""",
            ),
            # 9H: L2627 check !ch_freq_list || !len || len > NUM_CHANNELS
            (
                """\tif (!len) {
\t\tpolicy_mgr_err("No mandatory freq/chan configured");
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tif (!ch_freq_list || !len || len > NUM_CHANNELS) {
\t\tpolicy_mgr_err("Invalid mandatory freq/chan list or len %u",
\t\t\t       len);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            # 9I: L2725 check !intf_ch_freq & L2774 cap i < NUM_CHANNELS
            (
                """\tuint32_t sap_new_freq;

\tqdf_mem_zero(&pcl, sizeof(pcl));""",
                """\tuint32_t sap_new_freq;

\tif (!intf_ch_freq) {
\t\tpolicy_mgr_err("intf_ch_freq is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tqdf_mem_zero(&pcl, sizeof(pcl));""",
            ),
            (
                """\tif (WLAN_REG_IS_6GHZ_CHAN_FREQ(sap_ch_freq) ||
\t    (WLAN_REG_IS_5GHZ_CH_FREQ(sap_ch_freq) &&
\t     WLAN_REG_IS_5GHZ_CH_FREQ(*intf_ch_freq))) {
\t\tfor (i = 0; i < pcl.pcl_len; i++) {""",
                """\tif (WLAN_REG_IS_6GHZ_CHAN_FREQ(sap_ch_freq) ||
\t    (WLAN_REG_IS_5GHZ_CH_FREQ(sap_ch_freq) &&
\t     WLAN_REG_IS_5GHZ_CH_FREQ(*intf_ch_freq))) {
\t\tfor (i = 0; i < pcl.pcl_len && i < NUM_CHANNELS; i++) {""",
            ),
            # 9J: L2800 check !weight || saved_num_chan > NUM_CHANNELS || pcl_len > NUM_CHANNELS
            (
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tqdf_mem_set(weight->weighed_valid_list, NUM_CHANNELS,""",
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("Invalid Context");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tif (!weight || weight->saved_num_chan > NUM_CHANNELS ||
\t    weight->pcl_len > NUM_CHANNELS) {
\t\tpolicy_mgr_err("Invalid weight parameters");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tqdf_mem_set(weight->weighed_valid_list, NUM_CHANNELS,""",
            ),
            # 9K: L2951 check !pcl_channels || !pcl_weight
            (
                """bool policy_mgr_dump_channel_list(uint32_t len, uint32_t *pcl_channels,
\t\t\t\t  uint8_t *pcl_weight)
{
\tuint32_t idx, buff_len, num = 0, count = 0, count_6G = 0;
\tchar *chan_buff = NULL;

\tbuff_len = (QDF_MIN(len, MAX_CHAN_TO_PRINT) * CHAN_WEIGHT_CHAR_LEN) + 1;""",
                """bool policy_mgr_dump_channel_list(uint32_t len, uint32_t *pcl_channels,
\t\t\t\t  uint8_t *pcl_weight)
{
\tuint32_t idx, buff_len, num = 0, count = 0, count_6G = 0;
\tchar *chan_buff = NULL;

\tif (!pcl_channels || !pcl_weight)
\t\treturn false;

\tbuff_len = (QDF_MIN(len, MAX_CHAN_TO_PRINT) * CHAN_WEIGHT_CHAR_LEN) + 1;""",
            ),
            # 9L: L3073 check mode >= PM_MAX_NUM_OF_MODE & NULL PCL table pointers
            (
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx) {
\t\tpolicy_mgr_err("context is NULL");
\t\t\treturn false;
\t}""",
                """\tpm_ctx = policy_mgr_get_context(psoc);
\tif (!pm_ctx || (uint32_t)mode >= PM_MAX_NUM_OF_MODE) {
\t\tpolicy_mgr_err("context is NULL or invalid mode %d", mode);
\t\treturn false;
\t}""",
            ),
            (
                """\tif (policy_mgr_is_hw_dbs_capable(psoc) == true) {
\t\tpcl = (*third_connection_pcl_dbs_table)
\t\t\t[third_index][mode][conc_system_pref];
\t} else {
\t\tpcl = (*third_connection_pcl_non_dbs_table)
\t\t\t[third_index][mode][conc_system_pref];
\t}""",
                """\tif (policy_mgr_is_hw_dbs_capable(psoc) == true) {
\t\tif (!third_connection_pcl_dbs_table) {
\t\t\tpolicy_mgr_err("third_connection_pcl_dbs_table is NULL");
\t\t\treturn false;
\t\t}
\t\tpcl = (*third_connection_pcl_dbs_table)
\t\t\t[third_index][mode][conc_system_pref];
\t} else {
\t\tif (!third_connection_pcl_non_dbs_table) {
\t\t\tpolicy_mgr_err("third_connection_pcl_non_dbs_table is NULL");
\t\t\treturn false;
\t\t}
\t\tpcl = (*third_connection_pcl_non_dbs_table)
\t\t\t[third_index][mode][conc_system_pref];
\t}""",
            ),
        ],
    )

    # =========================================================================
    # GROUP 2: pmo/ (14 .c)
    # =========================================================================

    # 10. wlan_pmo_arp.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/core/src/wlan_pmo_arp.c",
        "COS17_R7_W5_PMO_ARP_FIX",
        "wlan_pmo_arp.c: check vdev_ctx->pmo_psoc_ctx and release vdev ref on error",
        [
            (
                """\tvdev_ctx = pmo_vdev_get_priv(vdev);
\tif (!vdev_ctx->pmo_psoc_ctx->psoc_cfg.arp_offload_enable) {""",
                """\t/* COS17_R7_W5_PMO_ARP_FIX */
\tvdev_ctx = pmo_vdev_get_priv(vdev);
\tif (!vdev_ctx || !vdev_ctx->pmo_psoc_ctx) {
\t\tpmo_err("vdev_ctx or pmo_psoc_ctx is NULL");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}
\tif (!vdev_ctx->pmo_psoc_ctx->psoc_cfg.arp_offload_enable) {""",
            ),
            (
                """\tvdev_ctx = pmo_vdev_get_priv(vdev);
\tpsoc_ctx = vdev_ctx->pmo_psoc_ctx;

\tif (trigger == pmo_apps_suspend || trigger == pmo_apps_resume) {""",
                """\tvdev_ctx = pmo_vdev_get_priv(vdev);
\tif (!vdev_ctx || !vdev_ctx->pmo_psoc_ctx) {
\t\tpmo_err("vdev_ctx or pmo_psoc_ctx is NULL");
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_PMO_ID);
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}
\tpsoc_ctx = vdev_ctx->pmo_psoc_ctx;

\tif (trigger == pmo_apps_suspend || trigger == pmo_apps_resume) {""",
            ),
        ],
    )

    # 11. wlan_pmo_hw_filter.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/core/src/wlan_pmo_hw_filter.c",
        "COS17_R7_W5_PMO_HW_FILTER_FIX",
        "wlan_pmo_hw_filter.c: use locked copy mode_bitmap instead of unlocked psoc_priv read",
        [
            (
                """\treq.vdev_id = pmo_vdev_get_id(vdev);
\treq.mode_bitmap = psoc_priv->psoc_cfg.hw_filter_mode_bitmap;
\treq.enable = true;""",
                """\t/* COS17_R7_W5_PMO_HW_FILTER_FIX */
\treq.vdev_id = pmo_vdev_get_id(vdev);
\treq.mode_bitmap = mode_bitmap;
\treq.enable = true;""",
            ),
        ],
    )

    # 12. wlan_pmo_lphb.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/core/src/wlan_pmo_lphb.c",
        "COS17_R7_W5_PMO_LPHB_FIX",
        "wlan_pmo_lphb.c: bound ts_lphb_enable->item against lphb_cache array size",
        [
            (
                """\t/* target already configured, now cache command status */
\tif (ts_lphb_enable->enable && ts_lphb_enable->item > 0) {
\t\ti = ts_lphb_enable->item - 1;""",
                """\t/* COS17_R7_W5_PMO_LPHB_FIX */
\t/* target already configured, now cache command status */
\tif (ts_lphb_enable->enable && ts_lphb_enable->item > 0) {
\t\tif (ts_lphb_enable->item >
\t\t    (uint8_t)QDF_ARRAY_SIZE(psoc_ctx->wow.lphb_cache)) {
\t\t\tpmo_err("Invalid LPHB item %u", ts_lphb_enable->item);
\t\t\tqdf_status = QDF_STATUS_E_INVAL;
\t\t\tgoto out;
\t\t}
\t\ti = ts_lphb_enable->item - 1;""",
            ),
        ],
    )

    # 13. wlan_pmo_mc_addr_filtering.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/core/src/wlan_pmo_mc_addr_filtering.c",
        "COS17_R7_W5_PMO_MC_ADDR_FIX",
        "wlan_pmo_mc_addr_filtering.c: bound mc_addr counts to PMO_MAX_MC_ADDR_LIST, fix log index j, NULL check mc_list_config",
        [
            # 13A: L44 check ip->count > PMO_MAX_MC_ADDR_LIST & L74 use j
            (
                """\tqdf_spin_lock_bh(&temp_ctx->pmo_vdev_lock);
\top_list->mc_cnt = ip->count;
\tqdf_spin_unlock_bh(&temp_ctx->pmo_vdev_lock);""",
                """\t/* COS17_R7_W5_PMO_MC_ADDR_FIX */
\tif (ip->count > PMO_MAX_MC_ADDR_LIST) {
\t\tpmo_err("Invalid MC count %u exceeds max %u",
\t\t\tip->count, PMO_MAX_MC_ADDR_LIST);
\t\treturn;
\t}

\tqdf_spin_lock_bh(&temp_ctx->pmo_vdev_lock);
\top_list->mc_cnt = ip->count;
\tqdf_spin_unlock_bh(&temp_ctx->pmo_vdev_lock);""",
            ),
            (
                """\t\tpmo_debug("Index = %d, mac["QDF_MAC_ADDR_FMT"]", j,
\t\t\t  QDF_MAC_ADDR_REF(op_list->mc_addr[i].bytes));
\t\tj++;""",
                """\t\tpmo_debug("Index = %d, mac["QDF_MAC_ADDR_FMT"]", j,
\t\t\t  QDF_MAC_ADDR_REF(op_list->mc_addr[j].bytes));
\t\tj++;""",
            ),
            # 13B: L153 & L170 cap loop < PMO_MAX_MC_ADDR_LIST
            (
                """\t\tpmo_debug("FW does not support multiple mcast filter");
\t\tfor (i = 0; i < mc_list->mc_cnt; i++)
\t\t\tpmo_tgt_set_mc_filter_req(vdev, mc_list->mc_addr[i]);""",
                """\t\tpmo_debug("FW does not support multiple mcast filter");
\t\tfor (i = 0; i < mc_list->mc_cnt &&
\t\t     i < PMO_MAX_MC_ADDR_LIST; i++)
\t\t\tpmo_tgt_set_mc_filter_req(vdev, mc_list->mc_addr[i]);""",
            ),
            (
                """\t\tpmo_debug("FW does not support multiple mcast filter");
\t\tfor (i = 0; i < mc_list->mc_cnt; i++)
\t\t\tpmo_tgt_clear_mc_filter_req(vdev, mc_list->mc_addr[i]);""",
                """\t\tpmo_debug("FW does not support multiple mcast filter");
\t\tfor (i = 0; i < mc_list->mc_cnt &&
\t\t     i < PMO_MAX_MC_ADDR_LIST; i++)
\t\t\tpmo_tgt_clear_mc_filter_req(vdev, mc_list->mc_addr[i]);""",
            ),
            # 13C: L285 clamp count
            (
                """\tvdev_ctx = pmo_vdev_get_priv(vdev);
\tqdf_spin_lock_bh(&vdev_ctx->pmo_vdev_lock);
\tvdev_ctx->vdev_mc_list_req.mc_cnt = count;
\tqdf_spin_unlock_bh(&vdev_ctx->pmo_vdev_lock);""",
                """\tvdev_ctx = pmo_vdev_get_priv(vdev);
\tqdf_spin_lock_bh(&vdev_ctx->pmo_vdev_lock);
\tvdev_ctx->vdev_mc_list_req.mc_cnt =
\t\tQDF_MIN(count, (uint8_t)PMO_MAX_MC_ADDR_LIST);
\tqdf_spin_unlock_bh(&vdev_ctx->pmo_vdev_lock);""",
            ),
            # 13D: L328 check !mc_list_config || !mc_list_config->psoc & count > PMO_MAX_MC_ADDR_LIST
            (
                """\tif (!mc_list_config->psoc) {
\t\tpmo_err("psoc is NULL");
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto out;
\t}""",
                """\tif (!mc_list_config || !mc_list_config->psoc) {
\t\tpmo_err("mc_list_config or psoc is NULL");
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto out;
\t}

\tif (mc_list_config->count > PMO_MAX_MC_ADDR_LIST) {
\t\tpmo_err("Invalid mc count %u exceeds max %u",
\t\t\tmc_list_config->count, PMO_MAX_MC_ADDR_LIST);
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto out;
\t}""",
            ),
        ],
    )

    # 14. wlan_pmo_ns.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/core/src/wlan_pmo_ns.c",
        "COS17_R7_W5_PMO_NS_FIX",
        "wlan_pmo_ns.c: cap/reject ns_req->count > PMO_MAC_NUM_TARGET_IPV6_NS_OFFLOAD_NA",
        [
            (
                """static void pmo_core_fill_ns_addr(struct pmo_ns_offload_params *request,
\t\t\t\t  struct pmo_ns_req *ns_req)
{
\tint i;

\tfor (i = 0; i < ns_req->count; i++) {""",
                """/* COS17_R7_W5_PMO_NS_FIX */
static void pmo_core_fill_ns_addr(struct pmo_ns_offload_params *request,
\t\t\t\t  struct pmo_ns_req *ns_req)
{
\tuint32_t i;

\tfor (i = 0; i < ns_req->count &&
\t     i < PMO_MAC_NUM_TARGET_IPV6_NS_OFFLOAD_NA; i++) {""",
            ),
            (
                """\tif (ns_req->count == 0) {
\t\tpmo_debug("skip ns offload caching as ns count is 0");
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto dec_ref;
\t}""",
                """\tif (ns_req->count == 0 ||
\t    ns_req->count > PMO_MAC_NUM_TARGET_IPV6_NS_OFFLOAD_NA) {
\t\tpmo_debug("skip ns offload caching as ns count %u is invalid",
\t\t\t  ns_req->count);
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto dec_ref;
\t}""",
            ),
        ],
    )

    # 15. wlan_pmo_static_config.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/core/src/wlan_pmo_static_config.c",
        "COS17_R7_W5_PMO_STATIC_CFG_FIX",
        "wlan_pmo_static_config.c: fix off-by-one vdev_id >= WLAN_UMAC_PSOC_MAX_VDEVS",
        [
            (
                """\tvdev_id = pmo_vdev_get_id(vdev);
\tif (vdev_id > WLAN_UMAC_PSOC_MAX_VDEVS) {
\t\tpmo_err("Invalid vdev id %d", vdev_id);
\t\treturn;
\t}""",
                """\t/* COS17_R7_W5_PMO_STATIC_CFG_FIX */
\tvdev_id = pmo_vdev_get_id(vdev);
\tif (vdev_id >= WLAN_UMAC_PSOC_MAX_VDEVS) {
\t\tpmo_err("Invalid vdev id %d", vdev_id);
\t\treturn;
\t}""",
            ),
        ],
    )

    # 16. wlan_pmo_suspend_resume.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/core/src/wlan_pmo_suspend_resume.c",
        "COS17_R7_W5_PMO_SUSPEND_RESUME_FIX",
        "wlan_pmo_suspend_resume.c: guard wow_inactivity_time div-by-zero, defer psoc/dp lookups after ref checks, guard IGMP args",
        [
            # 16A: L204 guard wow_inactivity_time div-by-zero
            (
                """\t/*
\t * To keep ito repeat count same in wow mode as in non wow mode,
\t * modulating ito repeat count value.
\t */
\tito_repeat_count_value = (non_wow_inactivity_time /
\t\t\t\t  wow_inactivity_time) *
\t\t\t\t\tpsoc_cfg->ito_repeat_count;""",
                """\t/* COS17_R7_W5_PMO_SUSPEND_RESUME_FIX */
\t/*
\t * To keep ito repeat count same in wow mode as in non wow mode,
\t * modulating ito repeat count value.
\t */
\tif (wow_inactivity_time)
\t\tito_repeat_count_value = (non_wow_inactivity_time /
\t\t\t\t\t  wow_inactivity_time) *
\t\t\t\t\t\tpsoc_cfg->ito_repeat_count;""",
            ),
            # 16B: L1529 defer pmo_core_psoc_get_dp_handle(psoc) after !psoc & get_ref
            (
                """\tstruct pmo_psoc_priv_obj *psoc_ctx;
\tstruct wlan_objmgr_psoc *psoc = (struct wlan_objmgr_psoc *)context;
\tvoid *dp_soc = pmo_core_psoc_get_dp_handle(psoc);
\tQDF_STATUS status;

\tpmo_enter();
\tif (!psoc) {
\t\tpmo_err("psoc is null");
\t\tgoto out;
\t}

\tstatus = pmo_psoc_get_ref(psoc);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tpmo_err("Failed to get psoc reference");
\t\tgoto out;
\t}

\tpsoc_ctx = pmo_psoc_get_priv(psoc);""",
                """\tstruct pmo_psoc_priv_obj *psoc_ctx;
\tstruct wlan_objmgr_psoc *psoc = (struct wlan_objmgr_psoc *)context;
\tvoid *dp_soc;
\tQDF_STATUS status;

\tpmo_enter();
\tif (!psoc) {
\t\tpmo_err("psoc is null");
\t\tgoto out;
\t}

\tstatus = pmo_psoc_get_ref(psoc);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tpmo_err("Failed to get psoc reference");
\t\tgoto out;
\t}

\tdp_soc = pmo_core_psoc_get_dp_handle(psoc);
\tpsoc_ctx = pmo_psoc_get_priv(psoc);""",
            ),
            # 16C: L1667 defer wlan_vdev_get_psoc(vdev) after pmo_vdev_get_ref
            (
                """\tstruct pmo_vdev_priv_obj *vdev_ctx;
\tstruct pmo_psoc_priv_obj *psoc_ctx;
\tstruct wlan_objmgr_psoc *psoc = wlan_vdev_get_psoc(vdev);

\tpmo_enter();

\tstatus = pmo_vdev_get_ref(vdev);
\tif (QDF_IS_STATUS_ERROR(status))
\t\tgoto out;

\tvdev_ctx = pmo_vdev_get_priv(vdev);""",
                """\tstruct pmo_vdev_priv_obj *vdev_ctx;
\tstruct pmo_psoc_priv_obj *psoc_ctx;
\tstruct wlan_objmgr_psoc *psoc;

\tpmo_enter();

\tstatus = pmo_vdev_get_ref(vdev);
\tif (QDF_IS_STATUS_ERROR(status))
\t\tgoto out;

\tpsoc = wlan_vdev_get_psoc(vdev);
\tvdev_ctx = pmo_vdev_get_priv(vdev);""",
            ),
            # 16D: L1745 check !vdev || !pmo_igmp_req
            (
                """\tstruct pmo_vdev_priv_obj *vdev_ctx;
\tuint32_t version_support;

\tif (wlan_vdev_is_up(vdev) != QDF_STATUS_SUCCESS)
\t\treturn QDF_STATUS_E_INVAL;""",
                """\tstruct pmo_vdev_priv_obj *vdev_ctx;
\tuint32_t version_support;

\tif (!vdev || !pmo_igmp_req) {
\t\tpmo_err("vdev or pmo_igmp_req is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tif (wlan_vdev_is_up(vdev) != QDF_STATUS_SUCCESS)
\t\treturn QDF_STATUS_E_INVAL;""",
            ),
        ],
    )

    # 17. wlan_pmo_wow.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/core/src/wlan_pmo_wow.c",
        "COS17_R7_W5_PMO_WOW_FIX",
        "wlan_pmo_wow.c: guard wow bitmap idx/bit_idx bounds with unsigned shift, check user pattern pointer & size",
        [
            (
                """\tpmo_get_event_bitmap_idx(event, wow_bitmap_size, &bit_idx, &idx);
\tbitmask[idx] |= 1 << bit_idx;""",
                """\t/* COS17_R7_W5_PMO_WOW_FIX */
\tpmo_get_event_bitmap_idx(event, wow_bitmap_size, &bit_idx, &idx);
\tif (idx >= wow_bitmap_size || bit_idx >= 32) {
\t\tpmo_err("Invalid wow bitmap idx %u bit_idx %u (size %u)",
\t\t\tidx, bit_idx, wow_bitmap_size);
\t\treturn;
\t}
\tbitmask[idx] |= 1U << bit_idx;""",
            ),
            (
                """\tuint8_t new_mask[PMO_WOWL_BCAST_PATTERN_MAX_SIZE];
\tstruct pmo_vdev_priv_obj *vdev_ctx;

\tstatus = pmo_vdev_get_ref(vdev);""",
                """\tuint8_t new_mask[PMO_WOWL_BCAST_PATTERN_MAX_SIZE];
\tstruct pmo_vdev_priv_obj *vdev_ctx;

\tif (!ptrn || ptrn->pattern_size > PMO_WOWL_BCAST_PATTERN_MAX_SIZE) {
\t\tpmo_err("Invalid wow user pattern");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tstatus = pmo_vdev_get_ref(vdev);""",
            ),
        ],
    )

    # 18. wlan_pmo_obj_mgmt_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/dispatcher/src/wlan_pmo_obj_mgmt_api.c",
        "COS17_R7_W5_PMO_OBJ_MGMT_FIX",
        "wlan_pmo_obj_mgmt_api.c: unwind psoc_ctx resources on event_create failure and return status in vdev create cb",
        [
            (
                """\tqdf_spinlock_create(&psoc_ctx->lock);
\tqdf_wake_lock_create(&psoc_ctx->wow.wow_wake_lock, "pmo_wow_wl");
\tstatus = qdf_event_create(&psoc_ctx->wow.target_suspend);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tpmo_err("target suspend event initialization failed");
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto out;
\t}
\tstatus = qdf_event_create(&psoc_ctx->wow.target_resume);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tpmo_err("target resume event initialization failed");
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto out;
\t}""",
                """\t/* COS17_R7_W5_PMO_OBJ_MGMT_FIX */
\tqdf_spinlock_create(&psoc_ctx->lock);
\tqdf_wake_lock_create(&psoc_ctx->wow.wow_wake_lock, "pmo_wow_wl");
\tstatus = qdf_event_create(&psoc_ctx->wow.target_suspend);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tpmo_err("target suspend event initialization failed");
\t\tqdf_wake_lock_destroy(&psoc_ctx->wow.wow_wake_lock);
\t\tqdf_spinlock_destroy(&psoc_ctx->lock);
\t\twlan_objmgr_psoc_component_obj_detach(psoc,
\t\t\t\tWLAN_UMAC_COMP_PMO, psoc_ctx);
\t\tqdf_mem_free(psoc_ctx);
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto out;
\t}
\tstatus = qdf_event_create(&psoc_ctx->wow.target_resume);
\tif (status != QDF_STATUS_SUCCESS) {
\t\tpmo_err("target resume event initialization failed");
\t\tqdf_event_destroy(&psoc_ctx->wow.target_suspend);
\t\tqdf_wake_lock_destroy(&psoc_ctx->wow.wow_wake_lock);
\t\tqdf_spinlock_destroy(&psoc_ctx->lock);
\t\twlan_objmgr_psoc_component_obj_detach(psoc,
\t\t\t\tWLAN_UMAC_COMP_PMO, psoc_ctx);
\t\tqdf_mem_free(psoc_ctx);
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto out;
\t}""",
            ),
            (
                """\tpmo_vdev_dynamic_arp_ns_offload_init(vdev_ctx);

out:
\tpmo_exit();

\treturn QDF_STATUS_SUCCESS;
}""",
                """\tpmo_vdev_dynamic_arp_ns_offload_init(vdev_ctx);

out:
\tpmo_exit();

\treturn status;
}""",
            ),
        ],
    )

    # 19. wlan_pmo_tgt_gtk.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/dispatcher/src/wlan_pmo_tgt_gtk.c",
        "COS17_R7_W5_PMO_TGT_GTK_FIX",
        "wlan_pmo_tgt_gtk.c: check !gtk_req and bound gtk_req->kck_len against sizeof(op_gtk_req->kck)",
        [
            (
                """\tstruct pmo_vdev_priv_obj *vdev_ctx;
\tstruct wlan_pmo_tx_ops pmo_tx_ops;

\tpmo_enter();
\tpsoc = wlan_vdev_get_psoc(vdev);
\tif (!psoc) {""",
                """\tstruct pmo_vdev_priv_obj *vdev_ctx;
\tstruct wlan_pmo_tx_ops pmo_tx_ops;

\t/* COS17_R7_W5_PMO_TGT_GTK_FIX */
\tpmo_enter();
\tif (!gtk_req) {
\t\tpmo_err("gtk_req is null");
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto out;
\t}
\tpsoc = wlan_vdev_get_psoc(vdev);
\tif (!psoc) {""",
            ),
            (
                """\tif (gtk_req->flags == PMO_GTK_OFFLOAD_ENABLE) {
\t\tqdf_atomic_set(&vdev_ctx->gtk_err_enable, true);
\t\tqdf_mem_copy(op_gtk_req->kck, gtk_req->kck,
\t\t\t     gtk_req->kck_len);""",
                """\tif (gtk_req->flags == PMO_GTK_OFFLOAD_ENABLE) {
\t\tif (gtk_req->kck_len > (uint8_t)sizeof(op_gtk_req->kck)) {
\t\t\tpmo_err("Invalid kck_len %u", gtk_req->kck_len);
\t\t\tstatus = QDF_STATUS_E_INVAL;
\t\t\tgoto out;
\t\t}
\t\tqdf_atomic_set(&vdev_ctx->gtk_err_enable, true);
\t\tqdf_mem_copy(op_gtk_req->kck, gtk_req->kck,
\t\t\t     gtk_req->kck_len);""",
            ),
        ],
    )

    # 20. wlan_pmo_tgt_mc_addr_filtering.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/dispatcher/src/wlan_pmo_tgt_mc_addr_filtering.c",
        "COS17_R7_W5_PMO_TGT_MC_ADDR_FIX",
        "wlan_pmo_tgt_mc_addr_filtering.c: return false (not non-zero QDF_STATUS_E_NULL_VALUE) from bool helper",
        [
            (
                """\tif (!pmo_tx_ops.get_multiple_mc_filter_support) {
\t\tpmo_err("get_multiple_mc_filter_support is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}""",
                """\t/* COS17_R7_W5_PMO_TGT_MC_ADDR_FIX */
\tif (!pmo_tx_ops.get_multiple_mc_filter_support) {
\t\tpmo_err("get_multiple_mc_filter_support is null");
\t\treturn false;
\t}""",
            ),
        ],
    )

    # 21. wlan_pmo_tgt_pkt_filter.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/dispatcher/src/wlan_pmo_tgt_pkt_filter.c",
        "COS17_R7_W5_PMO_TGT_PKT_FILTER_FIX",
        "wlan_pmo_tgt_pkt_filter.c: check NULL filter params and populate request_buf->bssid",
        [
            (
                """\tpmo_enter();

\tpsoc = wlan_vdev_get_psoc(vdev);
\tif (!psoc) {
\t\tpmo_err("psoc unavailable for vdev %pK", vdev);
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto out;
\t}

\tpmo_debug("filter_type=%d, filter_id = %d",""",
                """\t/* COS17_R7_W5_PMO_TGT_PKT_FILTER_FIX */
\tpmo_enter();

\tif (!pmo_set_pkt_fltr_req) {
\t\tpmo_err("pmo_set_pkt_fltr_req is null");
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto out;
\t}

\tpsoc = wlan_vdev_get_psoc(vdev);
\tif (!psoc) {
\t\tpmo_err("psoc unavailable for vdev %pK", vdev);
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto out;
\t}

\tpmo_debug("filter_type=%d, filter_id = %d",""",
            ),
            (
                """\tqdf_copy_macaddr(&pmo_set_pkt_fltr_req->bssid,
\t\t\t\t&peer_bssid);""",
                """\tqdf_copy_macaddr(&pmo_set_pkt_fltr_req->bssid,
\t\t\t\t&peer_bssid);
\tqdf_copy_macaddr(&request_buf->bssid, &peer_bssid);""",
            ),
            (
                """\tpmo_enter();

\tpsoc = wlan_vdev_get_psoc(vdev);
\tif (!psoc) {
\t\tpmo_err("psoc unavailable for vdev %pK", vdev);
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto out;
\t}

\tpmo_debug("filter_id = %d", pmo_clr_pkt_fltr_param->filter_id);""",
                """\tpmo_enter();

\tif (!pmo_clr_pkt_fltr_param) {
\t\tpmo_err("pmo_clr_pkt_fltr_param is null");
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto out;
\t}

\tpsoc = wlan_vdev_get_psoc(vdev);
\tif (!psoc) {
\t\tpmo_err("psoc unavailable for vdev %pK", vdev);
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto out;
\t}

\tpmo_debug("filter_id = %d", pmo_clr_pkt_fltr_param->filter_id);""",
            ),
            (
                """\tqdf_copy_macaddr(&pmo_clr_pkt_fltr_param->bssid,
\t\t\t &peer_bssid);""",
                """\tqdf_copy_macaddr(&pmo_clr_pkt_fltr_param->bssid,
\t\t\t &peer_bssid);
\tqdf_copy_macaddr(&request_buf->bssid, &peer_bssid);""",
            ),
        ],
    )

    # 22. wlan_pmo_tgt_static_config.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/dispatcher/src/wlan_pmo_tgt_static_config.c",
        "COS17_R7_W5_PMO_TGT_STATIC_CFG_FIX",
        "wlan_pmo_tgt_static_config.c: increment wow default pattern count only after send_ra_filter_req check",
        [
            (
                """\tdefault_pattern = pmo_get_and_increment_wow_default_ptrn(vdev_ctx);
\tpmo_tx_ops = GET_PMO_TX_OPS_FROM_PSOC(psoc);
\tif (!pmo_tx_ops.send_ra_filter_req) {
\t\tpmo_err("send_ra_filter_cmd is null");
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto out;
\t}""",
                """\t/* COS17_R7_W5_PMO_TGT_STATIC_CFG_FIX */
\tpmo_tx_ops = GET_PMO_TX_OPS_FROM_PSOC(psoc);
\tif (!pmo_tx_ops.send_ra_filter_req) {
\t\tpmo_err("send_ra_filter_cmd is null");
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto out;
\t}
\tdefault_pattern = pmo_get_and_increment_wow_default_ptrn(vdev_ctx);""",
            ),
        ],
    )

    # 23. wlan_pmo_tgt_suspend_resume.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/pmo/dispatcher/src/wlan_pmo_tgt_suspend_resume.c",
        "COS17_R7_W5_PMO_TGT_SUSPEND_RESUME_FIX",
        "wlan_pmo_tgt_suspend_resume.c: return false (not non-zero QDF_STATUS_E_NULL_VALUE) from bool helper",
        [
            (
                """\tif (!pmo_tx_ops.psoc_get_runtime_pm_in_progress) {
\t\tpmo_err("psoc_get_runtime_pm_in_progress is null");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}""",
                """\t/* COS17_R7_W5_PMO_TGT_SUSPEND_RESUME_FIX */
\tif (!pmo_tx_ops.psoc_get_runtime_pm_in_progress) {
\t\tpmo_err("psoc_get_runtime_pm_in_progress is null");
\t\treturn false;
\t}""",
            ),
        ],
    )

    # =========================================================================
    # GROUP 3: target_if/ (8 .c)
    # =========================================================================

    # 24. target_if_cm_roam_offload.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/target_if/connection_mgr/src/target_if_cm_roam_offload.c",
        "COS17_R7_W5_TARGET_IF_CM_ROAM_FIX",
        "target_if_cm_roam_offload.c: widen target_if_is_vdev_valid param, zero boost_threshold_5g and stack bools",
        [
            (
                """static bool target_if_is_vdev_valid(uint8_t vdev_id)
{
\treturn (vdev_id < WLAN_MAX_VDEVS ? true : false);
}""",
                """/* COS17_R7_W5_TARGET_IF_CM_ROAM_FIX */
static bool target_if_is_vdev_valid(uint32_t vdev_id)
{
\treturn (vdev_id < WLAN_MAX_VDEVS ? true : false);
}""",
            ),
            (
                """static uint32_t
target_if_cm_roam_scan_get_cckm_mode(struct wlan_objmgr_vdev *vdev,
\t\t\t\t     uint32_t auth_mode)
{
\tstruct wlan_objmgr_psoc *psoc;
\tbool roam_offload_enable;""",
                """static uint32_t
target_if_cm_roam_scan_get_cckm_mode(struct wlan_objmgr_vdev *vdev,
\t\t\t\t     uint32_t auth_mode)
{
\tstruct wlan_objmgr_psoc *psoc;
\tbool roam_offload_enable = false;""",
            ),
            (
                """\tif (req->raise_rssi_thresh_5g < NOISE_FLOOR_DBM_DEFAULT) {
\t\tif (db2dbm_enabled) {
\t\t\treq->penalty_threshold_5g = RSSI_MIN_VALUE;
\t\t\treq->boost_threshold_5g = RSSI_MAX_VALUE;
\t\t} else {
\t\t\treq->penalty_threshold_5g = 0;
\t\t}""",
                """\tif (req->raise_rssi_thresh_5g < NOISE_FLOOR_DBM_DEFAULT) {
\t\tif (db2dbm_enabled) {
\t\t\treq->penalty_threshold_5g = RSSI_MIN_VALUE;
\t\t\treq->boost_threshold_5g = RSSI_MAX_VALUE;
\t\t} else {
\t\t\treq->penalty_threshold_5g = 0;
\t\t\treq->boost_threshold_5g = 0;
\t\t}""",
            ),
            (
                """static QDF_STATUS
target_if_cm_roam_send_start(struct wlan_objmgr_vdev *vdev,
\t\t\t     struct wlan_roam_start_config *req)
{
\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\twmi_unified_t wmi_handle;
\tstruct wlan_objmgr_psoc *psoc;
\tuint8_t vdev_id;
\tbool bss_load_enabled;""",
                """static QDF_STATUS
target_if_cm_roam_send_start(struct wlan_objmgr_vdev *vdev,
\t\t\t     struct wlan_roam_start_config *req)
{
\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\twmi_unified_t wmi_handle;
\tstruct wlan_objmgr_psoc *psoc;
\tuint8_t vdev_id;
\tbool bss_load_enabled = false;""",
            ),
        ],
    )

    # 25. target_if_mc_cp_stats.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/target_if/cp_stats/src/target_if_mc_cp_stats.c",
        "COS17_R7_W5_TARGET_IF_CP_STATS_FIX",
        "target_if_mc_cp_stats.c: fix peer ref leak, peer_adv_stats double-free, NULL soc/vdev_mlme guards, mul overflow",
        [
            # 25A: L208 release peer_obj ref before continue
            (
                """\t\tpeer_cp_stats_priv = wlan_cp_stats_get_peer_stats_obj(peer_obj);
\t\tif (!peer_cp_stats_priv) {
\t\t\ttarget_if_err("peer_cp_stats_priv is null");
\t\t\tcontinue;
\t\t}""",
                """\t\t/* COS17_R7_W5_TARGET_IF_CP_STATS_FIX */
\t\tpeer_cp_stats_priv = wlan_cp_stats_get_peer_stats_obj(peer_obj);
\t\tif (!peer_cp_stats_priv) {
\t\t\ttarget_if_err("peer_cp_stats_priv is null");
\t\t\twlan_objmgr_peer_release_ref(peer_obj,
\t\t\t\t\t\t     WLAN_CP_STATS_ID);
\t\t\tcontinue;
\t\t}""",
            ),
            # 25B: L375 guard if (soc)
            (
                """\t\tval.cdp_pdev_param_chn_noise_flr = pdev_stats.chan_nf;
\t\tcdp_txrx_set_pdev_param(soc, 0, CDP_CHAN_NOISE_FLOOR, val);""",
                """\t\tval.cdp_pdev_param_chn_noise_flr = pdev_stats.chan_nf;
\t\tif (soc)
\t\t\tcdp_txrx_set_pdev_param(soc, 0, CDP_CHAN_NOISE_FLOOR,
\t\t\t\t\t\tval);""",
            ),
            # 25C: L453 guard if (soc)
            (
                """\t\tpeer_stats = qdf_mem_malloc(sizeof(*peer_stats));
\t\tif (!peer_stats)
\t\t\tcontinue;

\t\tstatus = cdp_host_get_peer_stats(soc, VDEV_ALL,
\t\t\t\t\tev->peer_extended_stats[i].peer_macaddr,
\t\t\t\t\tpeer_stats);""",
                """\t\tif (!soc)
\t\t\tcontinue;

\t\tpeer_stats = qdf_mem_malloc(sizeof(*peer_stats));
\t\tif (!peer_stats)
\t\t\tcontinue;

\t\tstatus = cdp_host_get_peer_stats(soc, VDEV_ALL,
\t\t\t\t\tev->peer_extended_stats[i].peer_macaddr,
\t\t\t\t\tpeer_stats);""",
            ),
            # 25D: L524 NULL ev->peer_adv_stats & zero ev->num_peer_adv_stats (double-free!)
            (
                """\tev->peer_adv_stats = qdf_mem_malloc(sizeof(*ev->peer_adv_stats) *
\t\t\t\t\t    ev->num_peer_adv_stats);
\tif (!ev->peer_adv_stats)
\t\treturn QDF_STATUS_E_NOMEM;

\tpeer_adv_stats = qdf_mem_malloc(sizeof(*peer_adv_stats) *
\t\t\t\t\tev->num_peer_adv_stats);
\tif (!peer_adv_stats) {
\t\tqdf_mem_free(ev->peer_adv_stats);
\t\treturn QDF_STATUS_E_NOMEM;
\t}

\tstatus = wmi_extract_peer_adv_stats(wmi_hdl, data, peer_adv_stats);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tcp_stats_err("wmi_extract_peer_stats failed");
\t\tqdf_mem_free(peer_adv_stats);
\t\tqdf_mem_free(ev->peer_adv_stats);
\t\tev->peer_adv_stats = NULL;
\t\treturn QDF_STATUS_SUCCESS;
\t}""",
                """\tev->peer_adv_stats = qdf_mem_malloc(sizeof(*ev->peer_adv_stats) *
\t\t\t\t\t    ev->num_peer_adv_stats);
\tif (!ev->peer_adv_stats) {
\t\tev->num_peer_adv_stats = 0;
\t\treturn QDF_STATUS_E_NOMEM;
\t}

\tpeer_adv_stats = qdf_mem_malloc(sizeof(*peer_adv_stats) *
\t\t\t\t\tev->num_peer_adv_stats);
\tif (!peer_adv_stats) {
\t\tqdf_mem_free(ev->peer_adv_stats);
\t\tev->peer_adv_stats = NULL;
\t\tev->num_peer_adv_stats = 0;
\t\treturn QDF_STATUS_E_NOMEM;
\t}

\tstatus = wmi_extract_peer_adv_stats(wmi_hdl, data, peer_adv_stats);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tcp_stats_err("wmi_extract_peer_stats failed");
\t\tqdf_mem_free(peer_adv_stats);
\t\tqdf_mem_free(ev->peer_adv_stats);
\t\tev->peer_adv_stats = NULL;
\t\tev->num_peer_adv_stats = 0;
\t\treturn QDF_STATUS_SUCCESS;
\t}""",
            ),
            # 25E: L808 guard !vdev_mlme || !vdev_mlme->vdev || !des_chan
            (
                """uint8_t target_if_mc_cp_get_mac_id(struct vdev_mlme_obj *vdev_mlme)
{
\tuint8_t mac_id = 0;

\tif (wlan_reg_is_24ghz_ch_freq(vdev_mlme->vdev->vdev_mlme.des_chan->ch_freq))""",
                """uint8_t target_if_mc_cp_get_mac_id(struct vdev_mlme_obj *vdev_mlme)
{
\tuint8_t mac_id = 0;

\tif (!vdev_mlme || !vdev_mlme->vdev ||
\t    !vdev_mlme->vdev->vdev_mlme.des_chan)
\t\treturn mac_id;

\tif (wlan_reg_is_24ghz_ch_freq(vdev_mlme->vdev->vdev_mlme.des_chan->ch_freq))""",
            ),
            # 25F: L956 guard num_peer_stats_info_ext mul overflow & widen size_t/uint32_t
            (
                """\twmi_host_peer_stats_info stats_info;
\tuint32_t peer_stats_info_size;
\tint i, j;

\tstatus = wmi_extract_peer_stats_param(wmi_hdl, data, &stats_param);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tcp_stats_err("peer stats param extract failed: %d", status);
\t\treturn status;
\t}

\tif (stats_param.num_peer_stats_info_ext == 0) {
\t\tcp_stats_err("num_peer_stats_info_ext is 0");
\t\treturn status;
\t}""",
                """\twmi_host_peer_stats_info stats_info;
\tsize_t peer_stats_info_size;
\tuint32_t i, j;

\tstatus = wmi_extract_peer_stats_param(wmi_hdl, data, &stats_param);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tcp_stats_err("peer stats param extract failed: %d", status);
\t\treturn status;
\t}

\tif (stats_param.num_peer_stats_info_ext == 0) {
\t\tcp_stats_err("num_peer_stats_info_ext is 0");
\t\treturn status;
\t}

\tif (stats_param.num_peer_stats_info_ext >
\t    (U32_MAX / sizeof(*ev->peer_stats_info_ext))) {
\t\tcp_stats_err("Invalid num_peer_stats_info_ext %u",
\t\t\t     stats_param.num_peer_stats_info_ext);
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
        ],
    )

    # 26. target_if_interop_issues_ap.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/target_if/interop_issues_ap/src/target_if_interop_issues_ap.c",
        "COS17_R7_W5_TARGET_IF_INTEROP_AP_FIX",
        "target_if_interop_issues_ap.c: guard !sc || !event in event handler",
        [
            (
                """\tTARGET_IF_ENTER();

\tpsoc = target_if_get_psoc_from_scn_hdl(sc);""",
                """\t/* COS17_R7_W5_TARGET_IF_INTEROP_AP_FIX */
\tTARGET_IF_ENTER();

\tif (!sc || !event) {
\t\ttarget_if_err("sc or event is NULL");
\t\treturn -EINVAL;
\t}

\tpsoc = target_if_get_psoc_from_scn_hdl(sc);""",
            ),
        ],
    )

    # 27. target_if_nan.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/target_if/nan/src/target_if_nan.c",
        "COS17_R7_W5_TARGET_IF_NAN_FIX",
        "target_if_nan.c: NULL checks, free nan_rsp on try_get_ref fail, deregister wmi_nan_event_id, zero-init stack vars",
        [
            # 27A: L56, L73, L116, L172, L191 NULL checks
            (
                """static QDF_STATUS target_if_nan_event_dispatcher(struct scheduler_msg *msg)
{
\tstruct wlan_nan_rx_ops *nan_rx_ops;
\tstruct nan_event_params *nan_rsp;
\tstruct wlan_objmgr_psoc *psoc;
\tQDF_STATUS status;

\tnan_rsp = msg->bodyptr;
\tpsoc = nan_rsp->psoc;

\tnan_rx_ops = nan_psoc_get_rx_ops(psoc);
\tif (!nan_rx_ops) {
\t\ttarget_if_err("nan_rx_ops is null");
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t} else {
\t\tstatus = nan_rx_ops->nan_discovery_event_rx(msg);
\t}

\ttarget_if_nan_event_flush_cb(msg);
\treturn status;
}

static QDF_STATUS target_if_ndp_event_flush_cb(struct scheduler_msg *msg)
{
\tvoid *ptr = msg->bodyptr;
\tstruct wlan_objmgr_vdev *vdev = NULL;""",
                """/* COS17_R7_W5_TARGET_IF_NAN_FIX */
static QDF_STATUS target_if_nan_event_dispatcher(struct scheduler_msg *msg)
{
\tstruct wlan_nan_rx_ops *nan_rx_ops;
\tstruct nan_event_params *nan_rsp;
\tstruct wlan_objmgr_psoc *psoc;
\tQDF_STATUS status;

\tif (!msg || !msg->bodyptr) {
\t\ttarget_if_err("msg or bodyptr is null");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tnan_rsp = msg->bodyptr;
\tpsoc = nan_rsp->psoc;

\tnan_rx_ops = nan_psoc_get_rx_ops(psoc);
\tif (!nan_rx_ops || !nan_rx_ops->nan_discovery_event_rx) {
\t\ttarget_if_err("nan_rx_ops is null");
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t} else {
\t\tstatus = nan_rx_ops->nan_discovery_event_rx(msg);
\t}

\ttarget_if_nan_event_flush_cb(msg);
\treturn status;
}

static QDF_STATUS target_if_ndp_event_flush_cb(struct scheduler_msg *msg)
{
\tvoid *ptr;
\tstruct wlan_objmgr_vdev *vdev = NULL;

\tif (!msg || !msg->bodyptr) {
\t\ttarget_if_err("msg or bodyptr is null");
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tptr = msg->bodyptr;""",
            ),
            (
                """static QDF_STATUS target_if_ndp_event_dispatcher(struct scheduler_msg *msg)
{
\tQDF_STATUS status;
\tvoid *ptr = msg->bodyptr;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct wlan_objmgr_vdev *vdev = NULL;
\tstruct wlan_nan_rx_ops *nan_rx_ops;""",
                """static QDF_STATUS target_if_ndp_event_dispatcher(struct scheduler_msg *msg)
{
\tQDF_STATUS status;
\tvoid *ptr;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct wlan_objmgr_vdev *vdev = NULL;
\tstruct wlan_nan_rx_ops *nan_rx_ops;

\tif (!msg || !msg->bodyptr) {
\t\ttarget_if_err("msg or bodyptr is null");
\t\treturn QDF_STATUS_E_INVAL;
\t}
\tptr = msg->bodyptr;""",
            ),
            (
                """\tnan_rx_ops = nan_psoc_get_rx_ops(psoc);
\tif (!nan_rx_ops) {
\t\ttarget_if_err("nan_rx_ops is null");
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto free_res;
\t}

\tstatus = nan_rx_ops->nan_datapath_event_rx(msg);""",
                """\tnan_rx_ops = nan_psoc_get_rx_ops(psoc);
\tif (!nan_rx_ops || !nan_rx_ops->nan_datapath_event_rx) {
\t\ttarget_if_err("nan_rx_ops is null");
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto free_res;
\t}

\tstatus = nan_rx_ops->nan_datapath_event_rx(msg);""",
            ),
            (
                """\tif (!ndp_req) {
\t\ttarget_if_err("ndp_req is null.");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """\tif (!ndp_req || !ndp_req->vdev) {
\t\ttarget_if_err("ndp_req or vdev is null.");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            # 27B: L420, L516, L710 NULL checks
            (
                """static QDF_STATUS target_if_nan_ndp_responder_req(
\t\t\t\tstruct nan_datapath_responder_req *req)
{
\tQDF_STATUS status;
\tstruct wmi_unified *wmi_handle;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct scheduler_msg pe_msg = {0};
\tstruct wlan_nan_rx_ops *nan_rx_ops;
\tstruct nan_datapath_responder_rsp rsp = {0};

\tif (!req) {
\t\ttarget_if_err("Invalid req.");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """static QDF_STATUS target_if_nan_ndp_responder_req(
\t\t\t\tstruct nan_datapath_responder_req *req)
{
\tQDF_STATUS status;
\tstruct wmi_unified *wmi_handle;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct scheduler_msg pe_msg = {0};
\tstruct wlan_nan_rx_ops *nan_rx_ops;
\tstruct nan_datapath_responder_rsp rsp = {0};

\tif (!req || !req->vdev) {
\t\ttarget_if_err("Invalid req or vdev.");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            (
                """static QDF_STATUS target_if_nan_ndp_end_req(struct nan_datapath_end_req *req)
{
\tQDF_STATUS status;
\tstruct wmi_unified *wmi_handle;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct scheduler_msg msg = {0};
\tstruct wlan_nan_rx_ops *nan_rx_ops;
\tstruct nan_datapath_end_rsp_event end_rsp = {0};

\tif (!req) {
\t\ttarget_if_err("req is null");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """static QDF_STATUS target_if_nan_ndp_end_req(struct nan_datapath_end_req *req)
{
\tQDF_STATUS status;
\tstruct wmi_unified *wmi_handle;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct scheduler_msg msg = {0};
\tstruct wlan_nan_rx_ops *nan_rx_ops;
\tstruct nan_datapath_end_rsp_event end_rsp = {0};

\tif (!req || !req->vdev) {
\t\ttarget_if_err("req or vdev is null");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            (
                """static QDF_STATUS target_if_nan_end_all_ndps_req(void *req)
{
\tstruct wlan_objmgr_vdev *vdev;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct wmi_unified *wmi_handle;
\tuint8_t vdev_id;

\tvdev = ((struct nan_datapath_end_all_ndps *)req)->vdev;""",
                """static QDF_STATUS target_if_nan_end_all_ndps_req(void *req)
{
\tstruct wlan_objmgr_vdev *vdev;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct wmi_unified *wmi_handle;
\tuint8_t vdev_id;

\tif (!req) {
\t\ttarget_if_err("req is NULL!");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tvdev = ((struct nan_datapath_end_all_ndps *)req)->vdev;""",
            ),
            # 27C: L942 free nan_rsp on try_get_ref fail
            (
                """\tstatus = wlan_objmgr_psoc_try_get_ref(psoc, WLAN_NAN_ID);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\ttarget_if_err("Failed to obtain psoc ref");
\t\treturn -EACCES;
\t}""",
                """\tstatus = wlan_objmgr_psoc_try_get_ref(psoc, WLAN_NAN_ID);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\ttarget_if_err("Failed to obtain psoc ref");
\t\tqdf_mem_free(nan_rsp);
\t\treturn -EACCES;
\t}""",
            ),
            # 27D: L990 unwind on fail
            (
                """\tret = wmi_unified_register_event_handler(handle,
\t\twmi_ndp_initiator_rsp_event_id,
\t\ttarget_if_ndp_initiator_rsp_handler,
\t\tWMI_RX_UMAC_CTX);
\tif (ret) {
\t\ttarget_if_err("wmi event registration failed, ret: %d", ret);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
                """\tret = wmi_unified_register_event_handler(handle,
\t\twmi_ndp_initiator_rsp_event_id,
\t\ttarget_if_ndp_initiator_rsp_handler,
\t\tWMI_RX_UMAC_CTX);
\tif (ret) {
\t\ttarget_if_err("wmi event registration failed, ret: %d", ret);
\t\ttarget_if_nan_deregister_events(psoc);
\t\treturn QDF_STATUS_E_FAILURE;
\t}""",
            ),
            # 27E: L1145 unregister wmi_nan_event_id & L1157 init nan_features/param
            (
                """\tret = wmi_unified_unregister_event_handler(handle, wmi_ndp_event_id);
\tif (ret) {
\t\ttarget_if_err("wmi event deregistration failed, ret: %d", ret);
\t\tstatus = ret;
\t}

\tif (status)
\t\treturn QDF_STATUS_E_FAILURE;
\telse
\t\treturn QDF_STATUS_SUCCESS;
}

void target_if_nan_set_vdev_feature_config(struct wlan_objmgr_psoc *psoc,
\t\t\t\t\t   uint8_t vdev_id)
{
\tQDF_STATUS status;
\tuint32_t nan_features;
\tstruct vdev_set_params param;""",
                """\tret = wmi_unified_unregister_event_handler(handle, wmi_ndp_event_id);
\tif (ret) {
\t\ttarget_if_err("wmi event deregistration failed, ret: %d", ret);
\t\tstatus = ret;
\t}

\tret = wmi_unified_unregister_event_handler(handle, wmi_nan_event_id);
\tif (ret) {
\t\ttarget_if_err("wmi nan event deregistration failed, ret: %d", ret);
\t\tstatus = ret;
\t}

\tif (status)
\t\treturn QDF_STATUS_E_FAILURE;
\telse
\t\treturn QDF_STATUS_SUCCESS;
}

void target_if_nan_set_vdev_feature_config(struct wlan_objmgr_psoc *psoc,
\t\t\t\t\t   uint8_t vdev_id)
{
\tQDF_STATUS status;
\tuint32_t nan_features = 0;
\tstruct vdev_set_params param = {0};""",
            ),
        ],
    )

    # 28. target_if_pmo_gtk.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/target_if/pmo/src/target_if_pmo_gtk.c",
        "COS17_R7_W5_TARGET_IF_PMO_GTK_FIX",
        "target_if_pmo_gtk.c: check !gtk_req and !event",
        [
            (
                """QDF_STATUS target_if_pmo_send_gtk_offload_req(struct wlan_objmgr_vdev *vdev,
\t\tstruct pmo_gtk_req *gtk_req)
{
\tuint8_t vdev_id;
\tQDF_STATUS status;
\tuint32_t gtk_offload_opcode;
\tstruct wlan_objmgr_psoc *psoc;
\twmi_unified_t wmi_handle;

\tif (!vdev) {
\t\ttarget_if_err("vdev ptr passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """/* COS17_R7_W5_TARGET_IF_PMO_GTK_FIX */
QDF_STATUS target_if_pmo_send_gtk_offload_req(struct wlan_objmgr_vdev *vdev,
\t\tstruct pmo_gtk_req *gtk_req)
{
\tuint8_t vdev_id;
\tQDF_STATUS status;
\tuint32_t gtk_offload_opcode;
\tstruct wlan_objmgr_psoc *psoc;
\twmi_unified_t wmi_handle;

\tif (!vdev || !gtk_req) {
\t\ttarget_if_err("vdev or gtk_req ptr passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            (
                """\tTARGET_IF_ENTER();
\tpsoc = target_if_get_psoc_from_scn_hdl(scn_handle);""",
                """\tTARGET_IF_ENTER();
\tif (!event) {
\t\ttarget_if_err("event ptr is NULL");
\t\tret = -EINVAL;
\t\tgoto out;
\t}
\tpsoc = target_if_get_psoc_from_scn_hdl(scn_handle);""",
            ),
        ],
    )

    # 29. target_if_pmo_mc_addr_filtering.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/target_if/pmo/src/target_if_pmo_mc_addr_filtering.c",
        "COS17_R7_W5_TARGET_IF_PMO_MC_ADDR_FIX",
        "target_if_pmo_mc_addr_filtering.c: check !vdev || !mc_list || mc_list->mc_cnt > PMO_MAX_MC_ADDR_LIST",
        [
            (
                """QDF_STATUS target_if_pmo_set_multiple_mc_filter_req(
\t\tstruct wlan_objmgr_vdev *vdev,
\t\tstruct pmo_mc_addr_list *mc_list)
{
\tuint8_t vdev_id;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct pmo_mcast_filter_params filter_params;
\tQDF_STATUS status;
\twmi_unified_t wmi_handle;

\tif (!vdev) {
\t\ttarget_if_err("vdev ptr passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """/* COS17_R7_W5_TARGET_IF_PMO_MC_ADDR_FIX */
QDF_STATUS target_if_pmo_set_multiple_mc_filter_req(
\t\tstruct wlan_objmgr_vdev *vdev,
\t\tstruct pmo_mc_addr_list *mc_list)
{
\tuint8_t vdev_id;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct pmo_mcast_filter_params filter_params;
\tQDF_STATUS status;
\twmi_unified_t wmi_handle;

\tif (!vdev || !mc_list || mc_list->mc_cnt > PMO_MAX_MC_ADDR_LIST) {
\t\ttarget_if_err("Invalid vdev or mc_list");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            (
                """QDF_STATUS target_if_pmo_clear_multiple_mc_filter_req(
\t\tstruct wlan_objmgr_vdev *vdev,
\t\tstruct pmo_mc_addr_list *mc_list)
{
\tuint8_t vdev_id;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct pmo_mcast_filter_params filter_params;
\tQDF_STATUS status;
\twmi_unified_t wmi_handle;

\tif (!vdev) {
\t\ttarget_if_err("vdev ptr passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """QDF_STATUS target_if_pmo_clear_multiple_mc_filter_req(
\t\tstruct wlan_objmgr_vdev *vdev,
\t\tstruct pmo_mc_addr_list *mc_list)
{
\tuint8_t vdev_id;
\tstruct wlan_objmgr_psoc *psoc;
\tstruct pmo_mcast_filter_params filter_params;
\tQDF_STATUS status;
\twmi_unified_t wmi_handle;

\tif (!vdev || !mc_list || mc_list->mc_cnt > PMO_MAX_MC_ADDR_LIST) {
\t\ttarget_if_err("Invalid vdev or mc_list");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
        ],
    )

    # 30. target_if_pmo_pkt_filter.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/target_if/pmo/src/target_if_pmo_pkt_filter.c",
        "COS17_R7_W5_TARGET_IF_PMO_PKT_FILTER_FIX",
        "target_if_pmo_pkt_filter.c: check !rcv_filter_param and !rcv_clear_param",
        [
            (
                """QDF_STATUS target_if_pmo_send_pkt_filter_req(struct wlan_objmgr_vdev *vdev,
\t\t\tstruct pmo_rcv_pkt_fltr_cfg *rcv_filter_param)
{
\tuint8_t vdev_id;
\tstruct wlan_objmgr_psoc *psoc;
\tQDF_STATUS status;
\twmi_unified_t wmi_handle;

\tif (!vdev) {
\t\ttarget_if_err("vdev ptr passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """/* COS17_R7_W5_TARGET_IF_PMO_PKT_FILTER_FIX */
QDF_STATUS target_if_pmo_send_pkt_filter_req(struct wlan_objmgr_vdev *vdev,
\t\t\tstruct pmo_rcv_pkt_fltr_cfg *rcv_filter_param)
{
\tuint8_t vdev_id;
\tstruct wlan_objmgr_psoc *psoc;
\tQDF_STATUS status;
\twmi_unified_t wmi_handle;

\tif (!vdev || !rcv_filter_param) {
\t\ttarget_if_err("vdev or rcv_filter_param ptr passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            (
                """QDF_STATUS target_if_pmo_clear_pkt_filter_req(struct wlan_objmgr_vdev *vdev,
\t\t\tstruct pmo_rcv_pkt_fltr_clear_param *rcv_clear_param)
{
\tuint8_t vdev_id;
\tstruct wlan_objmgr_psoc *psoc;
\tQDF_STATUS status;
\twmi_unified_t wmi_handle;

\tif (!vdev) {
\t\ttarget_if_err("vdev ptr passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """QDF_STATUS target_if_pmo_clear_pkt_filter_req(struct wlan_objmgr_vdev *vdev,
\t\t\tstruct pmo_rcv_pkt_fltr_clear_param *rcv_clear_param)
{
\tuint8_t vdev_id;
\tstruct wlan_objmgr_psoc *psoc;
\tQDF_STATUS status;
\twmi_unified_t wmi_handle;

\tif (!vdev || !rcv_clear_param) {
\t\ttarget_if_err("vdev or rcv_clear_param ptr passed is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
        ],
    )

    # 31. target_if_tdls.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/target_if/tdls/src/target_if_tdls.c",
        "COS17_R7_W5_TARGET_IF_TDLS_FIX",
        "target_if_tdls.c: zero-init tdls_event_info, check !param and !tx_ops",
        [
            (
                """\tstruct wlan_lmac_if_tdls_rx_ops *tdls_rx_ops;
\tstruct tdls_event_info info;
\tQDF_STATUS status;""",
                """\t/* COS17_R7_W5_TARGET_IF_TDLS_FIX */
\tstruct wlan_lmac_if_tdls_rx_ops *tdls_rx_ops;
\tstruct tdls_event_info info = {0};
\tQDF_STATUS status;""",
            ),
            (
                """QDF_STATUS
target_if_tdls_update_fw_state(struct wlan_objmgr_psoc *psoc,
\t\t\t       struct tdls_info *param)
{
\tQDF_STATUS status;
\tenum wmi_tdls_state tdls_state;
\tstruct wmi_unified *wmi_handle;

\twmi_handle = get_wmi_unified_hdl_from_psoc(psoc);""",
                """QDF_STATUS
target_if_tdls_update_fw_state(struct wlan_objmgr_psoc *psoc,
\t\t\t       struct tdls_info *param)
{
\tQDF_STATUS status;
\tenum wmi_tdls_state tdls_state;
\tstruct wmi_unified *wmi_handle;

\tif (!param) {
\t\ttarget_if_err("param is NULL");
\t\treturn QDF_STATUS_E_INVAL;
\t}

\twmi_handle = get_wmi_unified_hdl_from_psoc(psoc);""",
            ),
            (
                """QDF_STATUS
target_if_tdls_register_tx_ops(struct wlan_lmac_if_tx_ops *tx_ops)
{
\tstruct wlan_lmac_if_tdls_tx_ops *tdls_txops;

\ttdls_txops = &tx_ops->tdls_tx_ops;""",
                """QDF_STATUS
target_if_tdls_register_tx_ops(struct wlan_lmac_if_tx_ops *tx_ops)
{
\tstruct wlan_lmac_if_tdls_tx_ops *tdls_txops;

\tif (!tx_ops) {
\t\ttarget_if_err("tx_ops is NULL");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\ttdls_txops = &tx_ops->tdls_tx_ops;""",
            ),
        ],
    )

    # =========================================================================
    # GROUP 4: tdls/ (8 .c)
    # =========================================================================

    # 32. wlan_tdls_cmds_process.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/tdls/core/src/wlan_tdls_cmds_process.c",
        "COS17_R7_W5_TDLS_CMDS_FIX",
        "wlan_tdls_cmds_process.c: fix refcount underflow, vdev UAF across tdls_event_cb, rsp leaks, rates clamp, NULL cb checks, error status preservation",
        [
            # 32A: L332 clamp supported_rates_len
            (
                """\taddstareq->supported_rates_length = update_peer->supported_rates_len;
\taddstareq->is_pmf = update_peer->is_pmf;
\tqdf_mem_copy(&addstareq->supported_rates,
\t\t     update_peer->supported_rates,
\t\t     update_peer->supported_rates_len);""",
                """\t/* COS17_R7_W5_TDLS_CMDS_FIX */
\taddstareq->supported_rates_length =
\t\tQDF_MIN(update_peer->supported_rates_len,
\t\t\t(uint8_t)sizeof(addstareq->supported_rates));
\taddstareq->is_pmf = update_peer->is_pmf;
\tqdf_mem_copy(&addstareq->supported_rates,
\t\t     update_peer->supported_rates,
\t\t     addstareq->supported_rates_length);""",
            ),
            # 32B: L755 check tdls_wmm_cb
            (
                """\t/*  call hdd_wmm_is_acm_allowed() */
\tvdev_id = wlan_vdev_get_id(vdev);
\tif (!tdls_soc->tdls_wmm_cb(vdev_id)) {""",
                """\t/*  call hdd_wmm_is_acm_allowed() */
\tvdev_id = wlan_vdev_get_id(vdev);
\tif (tdls_soc->tdls_wmm_cb && !tdls_soc->tdls_wmm_cb(vdev_id)) {""",
            ),
            # 32C: L885 preserve failure status in tdls_process_add_peer
            (
                """\tdefault:
\t\tgoto error;
\t}

\treturn status;
error:
\t/* notify os interface about internal error*/
\tstatus = tdls_internal_add_peer_rsp(req, QDF_STATUS_E_FAILURE);
\twlan_objmgr_vdev_release_ref(req->vdev, WLAN_TDLS_NB_ID);""",
                """\tdefault:
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto error;
\t}

\treturn status;
error:
\t/* notify os interface about internal error*/
\ttdls_internal_add_peer_rsp(req, QDF_STATUS_E_FAILURE);
\twlan_objmgr_vdev_release_ref(req->vdev, WLAN_TDLS_NB_ID);""",
            ),
            # 32D: L1090 preserve failure status in tdls_process_update_peer
            (
                """\tdefault:
\t\tgoto error;
\t}

\treturn status;
error:
\t/* notify os interface about internal error*/
\tstatus = tdls_internal_update_peer_rsp(req, QDF_STATUS_E_FAILURE);
\twlan_objmgr_vdev_release_ref(req->vdev, WLAN_TDLS_NB_ID);""",
                """\tdefault:
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto error;
\t}

\treturn status;
error:
\t/* notify os interface about internal error*/
\ttdls_internal_update_peer_rsp(req, QDF_STATUS_E_FAILURE);
\twlan_objmgr_vdev_release_ref(req->vdev, WLAN_TDLS_NB_ID);""",
            ),
            # 32E: L1238 preserve failure status in tdls_process_del_peer
            (
                """\tdefault:
\t\tgoto error;
\t}

\treturn status;
error:
\t/* notify os interface about internal error*/
\tstatus = tdls_internal_del_peer_rsp(req);
\twlan_objmgr_vdev_release_ref(req->vdev, WLAN_TDLS_NB_ID);""",
                """\tdefault:
\t\tstatus = QDF_STATUS_E_FAILURE;
\t\tgoto error;
\t}

\treturn status;
error:
\t/* notify os interface about internal error*/
\ttdls_internal_del_peer_rsp(req);
\twlan_objmgr_vdev_release_ref(req->vdev, WLAN_TDLS_NB_ID);""",
            ),
            # 32F: L1258 hold vdev ref across tdls_event_cb & free rsp on !psoc
            (
                """\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\tstruct tdls_osif_indication ind;

\tpsoc = rsp->psoc;
\tif (!psoc) {
\t\ttdls_err("psoc is NULL");
\t\tQDF_ASSERT(0);
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, rsp->session_id,
\t\t\t\t\t\t    WLAN_TDLS_SB_ID);
\tif (!vdev) {
\t\ttdls_err("invalid vdev: %d", rsp->session_id);
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto error;
\t}

\ttdls_release_serialization_command(vdev, WLAN_SER_CMD_TDLS_ADD_PEER);
\twlan_objmgr_vdev_release_ref(vdev, WLAN_TDLS_SB_ID);
error:
\tsoc_obj = wlan_psoc_get_tdls_soc_obj(psoc);
\tif (soc_obj && soc_obj->tdls_event_cb) {
\t\tind.status = rsp->status_code;
\t\tind.vdev = vdev;
\t\tsoc_obj->tdls_event_cb(soc_obj->tdls_evt_cb_data,
\t\t\t\t       TDLS_EVENT_ADD_PEER, &ind);
\t}
\tqdf_mem_free(rsp);""",
                """\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\tstruct tdls_osif_indication ind = {0};

\tpsoc = rsp->psoc;
\tif (!psoc) {
\t\ttdls_err("psoc is NULL");
\t\tQDF_ASSERT(0);
\t\tqdf_mem_free(rsp);
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, rsp->session_id,
\t\t\t\t\t\t    WLAN_TDLS_SB_ID);
\tif (!vdev) {
\t\ttdls_err("invalid vdev: %d", rsp->session_id);
\t\tstatus = QDF_STATUS_E_INVAL;
\t\tgoto error;
\t}

\ttdls_release_serialization_command(vdev, WLAN_SER_CMD_TDLS_ADD_PEER);
error:
\tsoc_obj = wlan_psoc_get_tdls_soc_obj(psoc);
\tif (soc_obj && soc_obj->tdls_event_cb) {
\t\tind.status = rsp->status_code;
\t\tind.vdev = vdev;
\t\tsoc_obj->tdls_event_cb(soc_obj->tdls_evt_cb_data,
\t\t\t\t       TDLS_EVENT_ADD_PEER, &ind);
\t}
\tif (vdev)
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_TDLS_SB_ID);
\tqdf_mem_free(rsp);""",
            ),
            # 32G: L1404 & L1477 hold vdev ref across tdls_event_cb, check !psoc, free rsp on unknown tdls_oper
            (
                """\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\tstruct tdls_osif_indication ind;

\tpsoc = rsp->psoc;
\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, rsp->session_id,
\t\t\t\t\t\t    WLAN_TDLS_SB_ID);""",
                """\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\tstruct tdls_osif_indication ind = {0};

\tpsoc = rsp->psoc;
\tif (!psoc) {
\t\ttdls_err("psoc is NULL");
\t\tqdf_mem_free(rsp);
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, rsp->session_id,
\t\t\t\t\t\t    WLAN_TDLS_SB_ID);""",
            ),
            (
                """cmddone:
\ttdls_release_serialization_command(vdev, WLAN_SER_CMD_TDLS_ADD_PEER);
\twlan_objmgr_vdev_release_ref(vdev, WLAN_TDLS_SB_ID);
error:
\tif (soc_obj && soc_obj->tdls_event_cb) {
\t\tind.vdev = vdev;
\t\tind.status = rsp->status_code;
\t\tsoc_obj->tdls_event_cb(soc_obj->tdls_evt_cb_data,
\t\t\t\t       TDLS_EVENT_ADD_PEER, &ind);
\t}
\tqdf_mem_free(rsp);

\treturn status;
}

QDF_STATUS tdls_process_add_peer_rsp(struct tdls_add_sta_rsp *rsp)
{
\ttdls_debug("peer oper %d", rsp->tdls_oper);

\tif (rsp->tdls_oper == TDLS_OPER_ADD)
\t\treturn tdls_add_peer_rsp(rsp);
\telse if (rsp->tdls_oper == TDLS_OPER_UPDATE)
\t\treturn tdls_update_peer_rsp(rsp);

\treturn QDF_STATUS_E_INVAL;
}""",
                """cmddone:
\ttdls_release_serialization_command(vdev, WLAN_SER_CMD_TDLS_ADD_PEER);
error:
\tif (soc_obj && soc_obj->tdls_event_cb) {
\t\tind.vdev = vdev;
\t\tind.status = rsp->status_code;
\t\tsoc_obj->tdls_event_cb(soc_obj->tdls_evt_cb_data,
\t\t\t\t       TDLS_EVENT_ADD_PEER, &ind);
\t}
\tif (vdev)
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_TDLS_SB_ID);
\tqdf_mem_free(rsp);

\treturn status;
}

QDF_STATUS tdls_process_add_peer_rsp(struct tdls_add_sta_rsp *rsp)
{
\ttdls_debug("peer oper %d", rsp->tdls_oper);

\tif (rsp->tdls_oper == TDLS_OPER_ADD)
\t\treturn tdls_add_peer_rsp(rsp);
\telse if (rsp->tdls_oper == TDLS_OPER_UPDATE)
\t\treturn tdls_update_peer_rsp(rsp);

\tqdf_mem_free(rsp);
\treturn QDF_STATUS_E_INVAL;
}""",
            ),
            # 32H: L1491 hold vdev ref across tdls_event_cb & check !psoc in tdls_process_del_peer_rsp
            (
                """\tstruct tdls_osif_indication ind;

\ttdls_debug("del peer rsp: vdev %d  peer " QDF_MAC_ADDR_FMT,
\t\t   rsp->session_id, QDF_MAC_ADDR_REF(rsp->peermac.bytes));
\tpsoc = rsp->psoc;
\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, rsp->session_id,
\t\t\t\t\t\t    WLAN_TDLS_SB_ID);""",
                """\tstruct tdls_osif_indication ind = {0};

\ttdls_debug("del peer rsp: vdev %d  peer " QDF_MAC_ADDR_FMT,
\t\t   rsp->session_id, QDF_MAC_ADDR_REF(rsp->peermac.bytes));
\tpsoc = rsp->psoc;
\tif (!psoc) {
\t\ttdls_err("psoc is NULL");
\t\tqdf_mem_free(rsp);
\t\treturn QDF_STATUS_E_FAILURE;
\t}
\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(psoc, rsp->session_id,
\t\t\t\t\t\t    WLAN_TDLS_SB_ID);""",
            ),
            (
                """cmddone:
\ttdls_release_serialization_command(vdev, WLAN_SER_CMD_TDLS_DEL_PEER);
\twlan_objmgr_vdev_release_ref(vdev, WLAN_TDLS_SB_ID);
error:

\tif (soc_obj && soc_obj->tdls_event_cb) {
\t\tind.vdev = vdev;
\t\tsoc_obj->tdls_event_cb(soc_obj->tdls_evt_cb_data,
\t\t\t\t       TDLS_EVENT_DEL_PEER, &ind);
\t}
\tqdf_mem_free(rsp);""",
                """cmddone:
\ttdls_release_serialization_command(vdev, WLAN_SER_CMD_TDLS_DEL_PEER);
error:

\tif (soc_obj && soc_obj->tdls_event_cb) {
\t\tind.vdev = vdev;
\t\tsoc_obj->tdls_event_cb(soc_obj->tdls_evt_cb_data,
\t\t\t\t       TDLS_EVENT_DEL_PEER, &ind);
\t}
\tif (vdev)
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_TDLS_SB_ID);
\tqdf_mem_free(rsp);""",
            ),
            # 32I: L1647 check tdls_reg_peer
            (
                """\tid = wlan_vdev_get_id(vdev);
\tstatus = soc_obj->tdls_reg_peer(soc_obj->tdls_peer_context,
\t\t\t\t\tid, mac, peer->qos);""",
                """\tid = wlan_vdev_get_id(vdev);
\tif (!soc_obj->tdls_reg_peer) {
\t\ttdls_err("tdls_reg_peer callback is NULL");
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto error;
\t}
\tstatus = soc_obj->tdls_reg_peer(soc_obj->tdls_peer_context,
\t\t\t\t\tid, mac, peer->qos);""",
            ),
            # 32J: L2146 goto free_req (not error: refcount underflow!) + drop unused error label
            (
                """\tstatus = wlan_objmgr_vdev_try_get_ref(set_req->vdev, WLAN_TDLS_NB_ID);
\tif (QDF_STATUS_SUCCESS != status) {
\t\ttdls_err("vdev object is deleted");
\t\tstatus = -EINVAL;
\t\tgoto error;
\t}

\tstatus = tdls_process_set_responder(set_req);

error:
\twlan_objmgr_vdev_release_ref(set_req->vdev, WLAN_TDLS_NB_ID);""",
                """\tstatus = wlan_objmgr_vdev_try_get_ref(set_req->vdev, WLAN_TDLS_NB_ID);
\tif (QDF_STATUS_SUCCESS != status) {
\t\ttdls_err("vdev object is deleted");
\t\tstatus = -EINVAL;
\t\tgoto free_req;
\t}

\tstatus = tdls_process_set_responder(set_req);

\twlan_objmgr_vdev_release_ref(set_req->vdev, WLAN_TDLS_NB_ID);""",
            ),
        ],
    )

    # 33. wlan_tdls_ct.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/tdls/core/src/wlan_tdls_ct.c",
        "COS17_R7_W5_TDLS_CT_FIX",
        "wlan_tdls_ct.c: fix NULL tdls_vdev/tdls_info/event_cb, always advance list iterator, locked CT table bounds/rescan",
        [
            # 33A: L98 check !tdls_vdev & always advance qdf_list_peek_next
            (
                """\tvdev = tdls_get_vdev(user_data, WLAN_TDLS_NB_ID);
\tif (!vdev)
\t\treturn;
\ttdls_vdev = wlan_vdev_get_tdls_vdev_obj(vdev);

\tfor (i = 0; i < WLAN_TDLS_PEER_LIST_SIZE; i++) {
\t\thead = &tdls_vdev->peer_list[i];
\t\tstatus = qdf_list_peek_front(head, &p_node);
\t\twhile (QDF_IS_STATUS_SUCCESS(status)) {
\t\t\tpeer = qdf_container_of(p_node, struct tdls_peer,
\t\t\t\t\t\tnode);
\t\t\tif (TDLS_LINK_DISCOVERING != peer->link_status) {
\t\t\t\tstatus = qdf_list_peek_next(head, p_node,
\t\t\t\t\t\t\t    &p_node);
\t\t\t\tcontinue;
\t\t\t}
\t\t\ttdls_debug(QDF_MAC_ADDR_FMT " to idle state",
\t\t\t\t   QDF_MAC_ADDR_REF(peer->peer_mac.bytes));
\t\t\ttdls_set_peer_link_status(peer,
\t\t\t\t\t\t  TDLS_LINK_IDLE,
\t\t\t\t\t\t  TDLS_LINK_NOT_SUPPORTED);
\t\t}
\t}""",
                """\t/* COS17_R7_W5_TDLS_CT_FIX */
\tvdev = tdls_get_vdev(user_data, WLAN_TDLS_NB_ID);
\tif (!vdev)
\t\treturn;
\ttdls_vdev = wlan_vdev_get_tdls_vdev_obj(vdev);
\tif (!tdls_vdev) {
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_TDLS_NB_ID);
\t\treturn;
\t}

\tfor (i = 0; i < WLAN_TDLS_PEER_LIST_SIZE; i++) {
\t\thead = &tdls_vdev->peer_list[i];
\t\tstatus = qdf_list_peek_front(head, &p_node);
\t\twhile (QDF_IS_STATUS_SUCCESS(status)) {
\t\t\tpeer = qdf_container_of(p_node, struct tdls_peer,
\t\t\t\t\t\tnode);
\t\t\tif (TDLS_LINK_DISCOVERING == peer->link_status) {
\t\t\t\ttdls_debug(QDF_MAC_ADDR_FMT " to idle state",
\t\t\t\t\t   QDF_MAC_ADDR_REF(
\t\t\t\t\t\t   peer->peer_mac.bytes));
\t\t\t\ttdls_set_peer_link_status(
\t\t\t\t\tpeer, TDLS_LINK_IDLE,
\t\t\t\t\tTDLS_LINK_NOT_SUPPORTED);
\t\t\t}
\t\t\tstatus = qdf_list_peek_next(head, p_node, &p_node);
\t\t}
\t}""",
            ),
            # 33B: L259-311 clamp & re-scan/append under tdls_ct_spinlock (RX)
            (
                """\tvalid_mac_entries = tdls_vdev_obj->valid_mac_entries;
\tmac_table = tdls_vdev_obj->ct_peer_table;

\tfor (mac_cnt = 0; mac_cnt < valid_mac_entries; mac_cnt++) {
\t\tif (qdf_mem_cmp(mac_table[mac_cnt].mac_address.bytes,
\t\t    mac_addr, QDF_MAC_ADDR_SIZE) == 0) {
\t\t\tmac_table[mac_cnt].rx_packet_cnt++;
\t\t\treturn;
\t\t}
\t}""",
                """\tvalid_mac_entries = QDF_MIN(tdls_vdev_obj->valid_mac_entries,
\t\t\t\t    (uint8_t)WLAN_TDLS_CT_TABLE_SIZE);
\tmac_table = tdls_vdev_obj->ct_peer_table;

\tfor (mac_cnt = 0; mac_cnt < valid_mac_entries; mac_cnt++) {
\t\tif (qdf_mem_cmp(mac_table[mac_cnt].mac_address.bytes,
\t\t    mac_addr, QDF_MAC_ADDR_SIZE) == 0) {
\t\t\tmac_table[mac_cnt].rx_packet_cnt++;
\t\t\treturn;
\t\t}
\t}""",
            ),
            (
                """\tvalid_mac_entries = tdls_vdev_obj->valid_mac_entries;
\tif (!valid_mac_entries)
\t\tmac_cnt = 0;

\t/* If we have more than 8 peers within 30 mins. we will
\t *  stop tracking till the old entries are removed
\t */
\tif (mac_cnt < WLAN_TDLS_CT_TABLE_SIZE) {
\t\tqdf_mem_copy(mac_table[mac_cnt].mac_address.bytes,
\t\t       mac_addr, QDF_MAC_ADDR_SIZE);
\t\ttdls_vdev_obj->valid_mac_entries = mac_cnt+1;
\t\tmac_table[mac_cnt].rx_packet_cnt = 1;
\t}""",
                """\tvalid_mac_entries = QDF_MIN(tdls_vdev_obj->valid_mac_entries,
\t\t\t\t    (uint8_t)WLAN_TDLS_CT_TABLE_SIZE);
\tfor (mac_cnt = 0; mac_cnt < valid_mac_entries; mac_cnt++) {
\t\tif (qdf_mem_cmp(mac_table[mac_cnt].mac_address.bytes,
\t\t    mac_addr, QDF_MAC_ADDR_SIZE) == 0) {
\t\t\tmac_table[mac_cnt].rx_packet_cnt++;
\t\t\tqdf_spin_unlock_bh(&tdls_soc_obj->tdls_ct_spinlock);
\t\t\treturn;
\t\t}
\t}

\t/* If we have more than 8 peers within 30 mins. we will
\t *  stop tracking till the old entries are removed
\t */
\tif (valid_mac_entries < WLAN_TDLS_CT_TABLE_SIZE) {
\t\tqdf_mem_copy(mac_table[valid_mac_entries].mac_address.bytes,
\t\t       mac_addr, QDF_MAC_ADDR_SIZE);
\t\tmac_table[valid_mac_entries].rx_packet_cnt = 1;
\t\ttdls_vdev_obj->valid_mac_entries = valid_mac_entries + 1;
\t}""",
            ),
            # 33C: L338-386 clamp & re-scan/append under tdls_ct_spinlock (TX)
            (
                """\tmac_table = tdls_vdev_obj->ct_peer_table;
\tvalid_mac_entries = tdls_vdev_obj->valid_mac_entries;

\tfor (mac_cnt = 0; mac_cnt < valid_mac_entries; mac_cnt++) {
\t\tif (qdf_mem_cmp(mac_table[mac_cnt].mac_address.bytes,
\t\t    mac_addr, QDF_MAC_ADDR_SIZE) == 0) {
\t\t\tmac_table[mac_cnt].tx_packet_cnt++;
\t\t\treturn;
\t\t}
\t}""",
                """\tmac_table = tdls_vdev_obj->ct_peer_table;
\tvalid_mac_entries = QDF_MIN(tdls_vdev_obj->valid_mac_entries,
\t\t\t\t    (uint8_t)WLAN_TDLS_CT_TABLE_SIZE);

\tfor (mac_cnt = 0; mac_cnt < valid_mac_entries; mac_cnt++) {
\t\tif (qdf_mem_cmp(mac_table[mac_cnt].mac_address.bytes,
\t\t    mac_addr, QDF_MAC_ADDR_SIZE) == 0) {
\t\t\tmac_table[mac_cnt].tx_packet_cnt++;
\t\t\treturn;
\t\t}
\t}""",
            ),
            (
                """\tvalid_mac_entries = tdls_vdev_obj->valid_mac_entries;
\tif (!valid_mac_entries)
\t\tmac_cnt = 0;

\t/* If we have more than 8 peers within 30 mins. we will
\t *  stop tracking till the old entries are removed
\t */
\tif (mac_cnt < WLAN_TDLS_CT_TABLE_SIZE) {
\t\tqdf_mem_copy(mac_table[mac_cnt].mac_address.bytes,
\t\t\tmac_addr, QDF_MAC_ADDR_SIZE);
\t\tmac_table[mac_cnt].tx_packet_cnt = 1;
\t\ttdls_vdev_obj->valid_mac_entries++;
\t}""",
                """\tvalid_mac_entries = QDF_MIN(tdls_vdev_obj->valid_mac_entries,
\t\t\t\t    (uint8_t)WLAN_TDLS_CT_TABLE_SIZE);
\tfor (mac_cnt = 0; mac_cnt < valid_mac_entries; mac_cnt++) {
\t\tif (qdf_mem_cmp(mac_table[mac_cnt].mac_address.bytes,
\t\t    mac_addr, QDF_MAC_ADDR_SIZE) == 0) {
\t\t\tmac_table[mac_cnt].tx_packet_cnt++;
\t\t\tqdf_spin_unlock_bh(&tdls_soc_obj->tdls_ct_spinlock);
\t\t\treturn;
\t\t}
\t}

\t/* If we have more than 8 peers within 30 mins. we will
\t *  stop tracking till the old entries are removed
\t */
\tif (valid_mac_entries < WLAN_TDLS_CT_TABLE_SIZE) {
\t\tqdf_mem_copy(mac_table[valid_mac_entries].mac_address.bytes,
\t\t\tmac_addr, QDF_MAC_ADDR_SIZE);
\t\tmac_table[valid_mac_entries].tx_packet_cnt = 1;
\t\ttdls_vdev_obj->valid_mac_entries = valid_mac_entries + 1;
\t}""",
            ),
            # 33D: L436 check tdls_event_cb
            (
                """\ttdls_debug("Implicit TDLS, Send Discovery request event");

\ttdls_psoc->tdls_event_cb(tdls_psoc->tdls_evt_cb_data,
\t\t\t\t TDLS_EVENT_DISCOVERY_REQ, &tdls_ind);""",
                """\ttdls_debug("Implicit TDLS, Send Discovery request event");

\tif (tdls_psoc->tdls_event_cb)
\t\ttdls_psoc->tdls_event_cb(tdls_psoc->tdls_evt_cb_data,
\t\t\t\t\t TDLS_EVENT_DISCOVERY_REQ, &tdls_ind);""",
            ),
            # 33E: L513 check tdls_event_cb
            (
                """\t\t\tindication.vdev = tdls_vdev->vdev;

\t\t\ttdls_soc->tdls_event_cb(tdls_soc->tdls_evt_cb_data,
\t\t\t\t\t\tTDLS_EVENT_SETUP_REQ,
\t\t\t\t\t\t&indication);""",
                """\t\t\tindication.vdev = tdls_vdev->vdev;

\t\t\tif (tdls_soc->tdls_event_cb)
\t\t\t\ttdls_soc->tdls_event_cb(
\t\t\t\t\t\ttdls_soc->tdls_evt_cb_data,
\t\t\t\t\t\tTDLS_EVENT_SETUP_REQ,
\t\t\t\t\t\t&indication);""",
            ),
            # 33F: L766 check !tdls_info
            (
                """\t\tif (!curr_peer->is_peer_idle_timer_initialised) {
\t\t\tstruct tdls_conn_info *tdls_info;
\t\t\ttdls_info = tdls_get_conn_info(tdls_soc,
\t\t\t\t\t\t       &curr_peer->peer_mac);
\t\t\tqdf_mc_timer_init(&curr_peer->peer_idle_timer,
\t\t\t\t\t  QDF_TIMER_TYPE_SW,
\t\t\t\t\t  tdls_ct_idle_handler,
\t\t\t\t\t  (void *)tdls_info);
\t\t\tcurr_peer->is_peer_idle_timer_initialised = true;
\t\t}""",
                """\t\tif (!curr_peer->is_peer_idle_timer_initialised) {
\t\t\tstruct tdls_conn_info *tdls_info;

\t\t\ttdls_info = tdls_get_conn_info(tdls_soc,
\t\t\t\t\t\t       &curr_peer->peer_mac);
\t\t\tif (!tdls_info) {
\t\t\t\ttdls_err("tdls_info is NULL");
\t\t\t\treturn;
\t\t\t}
\t\t\tqdf_mc_timer_init(&curr_peer->peer_idle_timer,
\t\t\t\t\t  QDF_TIMER_TYPE_SW,
\t\t\t\t\t  tdls_ct_idle_handler,
\t\t\t\t\t  (void *)tdls_info);
\t\t\tcurr_peer->is_peer_idle_timer_initialised = true;
\t\t}""",
            ),
        ],
    )

    # 34. wlan_tdls_main.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/tdls/core/src/wlan_tdls_main.c",
        "COS17_R7_W5_TDLS_MAIN_FIX",
        "wlan_tdls_main.c: clear tdls_soc_global, unregister scan cb & reorder deinit, guard pdev/buf/psoc/msg/tdls_soc",
        [
            # 34A: L182 clear tdls_soc_global = NULL
            (
                """\tif (QDF_IS_STATUS_ERROR(status))
\t\ttdls_err("Failed to detach psoc tdls component");
\tqdf_mem_free(tdls_soc_obj);""",
                """\t/* COS17_R7_W5_TDLS_MAIN_FIX */
\tif (QDF_IS_STATUS_ERROR(status))
\t\ttdls_err("Failed to detach psoc tdls component");
\tif (tdls_soc_global == tdls_soc_obj)
\t\ttdls_soc_global = NULL;
\tqdf_mem_free(tdls_soc_obj);""",
            ),
            # 34B: L294 check !pdev
            (
                """\tpdev = wlan_vdev_get_pdev(vdev);

\tstatus = ucfg_scan_register_event_handler(pdev,""",
                """\tpdev = wlan_vdev_get_pdev(vdev);
\tif (!pdev) {
\t\ttdls_err("pdev is NULL");
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto err_register;
\t}

\tstatus = ucfg_scan_register_event_handler(pdev,""",
            ),
            # 34C: L360 unregister scan event handler & reorder tdls_vdev_deinit before qdf_event_destroy
            (
                """QDF_STATUS tdls_vdev_obj_destroy_notification(struct wlan_objmgr_vdev *vdev,
\t\t\t\t\t      void *arg)
{
\tQDF_STATUS status;
\tstruct tdls_vdev_priv_obj *tdls_vdev_obj;
\tstruct tdls_soc_priv_obj *tdls_soc_obj;
\tuint32_t tdls_feature_flags;""",
                """QDF_STATUS tdls_vdev_obj_destroy_notification(struct wlan_objmgr_vdev *vdev,
\t\t\t\t\t      void *arg)
{
\tQDF_STATUS status;
\tstruct tdls_vdev_priv_obj *tdls_vdev_obj;
\tstruct tdls_soc_priv_obj *tdls_soc_obj;
\tstruct wlan_objmgr_pdev *pdev;
\tuint32_t tdls_feature_flags;""",
            ),
            (
                """\tqdf_event_destroy(&tdls_vdev_obj->tdls_teardown_comp);
\ttdls_vdev_deinit(tdls_vdev_obj);""",
                """\tpdev = wlan_vdev_get_pdev(vdev);
\tif (pdev)
\t\tucfg_scan_unregister_event_handler(pdev,
\t\t\t\t\ttdls_scan_complete_event_handler,
\t\t\t\t\ttdls_soc_obj);
\ttdls_vdev_deinit(tdls_vdev_obj);
\tqdf_event_destroy(&tdls_vdev_obj->tdls_teardown_comp);""",
            ),
            # 34D: L396 check !buf || buf_len <= 0
            (
                """\tbuf = get_tdls_peers->buf;
\tbuf_len = get_tdls_peers->buf_len;

\tif (wlan_vdev_is_up(get_tdls_peers->vdev) != QDF_STATUS_SUCCESS) {""",
                """\tbuf = get_tdls_peers->buf;
\tbuf_len = get_tdls_peers->buf_len;
\tif (!buf || buf_len <= 0)
\t\treturn 0;

\tif (wlan_vdev_is_up(get_tdls_peers->vdev) != QDF_STATUS_SUCCESS) {""",
            ),
            # 34E: L1004 check !psoc & L1026 check !msg || !msg->bodyptr & if (vdev)
            (
                """struct wlan_objmgr_vdev *tdls_get_vdev(struct wlan_objmgr_psoc *psoc,
\t\t\t\t\t  wlan_objmgr_ref_dbgid dbg_id)
{
\tuint32_t vdev_id;

\tif (policy_mgr_get_connection_count(psoc) > 1)""",
                """struct wlan_objmgr_vdev *tdls_get_vdev(struct wlan_objmgr_psoc *psoc,
\t\t\t\t\t  wlan_objmgr_ref_dbgid dbg_id)
{
\tuint32_t vdev_id;

\tif (!psoc)
\t\treturn NULL;

\tif (policy_mgr_get_connection_count(psoc) > 1)""",
            ),
            (
                """static QDF_STATUS tdls_post_msg_flush_cb(struct scheduler_msg *msg)
{
\tvoid *ptr = msg->bodyptr;
\tstruct wlan_objmgr_vdev *vdev = NULL;

\tswitch (msg->type) {
\tcase TDLS_NOTIFY_STA_DISCONNECTION:
\t\tvdev = ((struct tdls_sta_notify_params *)ptr)->vdev;
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_TDLS_NB_ID);
\t\tqdf_mem_free(ptr);
\t\tbreak;

\tcase TDLS_DELETE_ALL_PEERS_INDICATION:
\t\tvdev = ((struct tdls_delete_all_peers_params *)ptr)->vdev;
\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_TDLS_SB_ID);
\t\tqdf_mem_free(ptr);
\t\tbreak;""",
                """static QDF_STATUS tdls_post_msg_flush_cb(struct scheduler_msg *msg)
{
\tvoid *ptr;
\tstruct wlan_objmgr_vdev *vdev = NULL;

\tif (!msg || !msg->bodyptr)
\t\treturn QDF_STATUS_E_INVAL;
\tptr = msg->bodyptr;

\tswitch (msg->type) {
\tcase TDLS_NOTIFY_STA_DISCONNECTION:
\t\tvdev = ((struct tdls_sta_notify_params *)ptr)->vdev;
\t\tif (vdev)
\t\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_TDLS_NB_ID);
\t\tqdf_mem_free(ptr);
\t\tbreak;

\tcase TDLS_DELETE_ALL_PEERS_INDICATION:
\t\tvdev = ((struct tdls_delete_all_peers_params *)ptr)->vdev;
\t\tif (vdev)
\t\t\twlan_objmgr_vdev_release_ref(vdev, WLAN_TDLS_SB_ID);
\t\tqdf_mem_free(ptr);
\t\tbreak;""",
            ),
            # 34F: L1849 check !tdls_soc
            (
                """\ttdls_soc = tdls_soc_global;
\tcomp_info->scan_info.is_tdls_in_progress = false;
\tstatus = tdls_scan_callback(tdls_soc);""",
                """\ttdls_soc = tdls_soc_global;
\tcomp_info->scan_info.is_tdls_in_progress = false;
\tif (!tdls_soc)
\t\treturn;
\tstatus = tdls_scan_callback(tdls_soc);""",
            ),
        ],
    )

    # 35. wlan_tdls_mgmt.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/tdls/core/src/wlan_tdls_mgmt.c",
        "COS17_R7_W5_TDLS_MGMT_FIX",
        "wlan_tdls_mgmt.c: check rx frame_len bounds, NULL tdls_soc_obj/rx_mgmt/tdls_mgmt_req/vdev, fix !peer serialization deadlock",
        [
            # 35A: L111 check rx_mgmt->frame_len <= TDLS_PUBLIC_ACTION_FRAME_OFFSET + 1
            (
                """\ttdls_debug("soc:%pK, frame_len:%d, rx_freq:%d, vdev_id:%d, frm_type:%d, rx_rssi:%d, buf:%pK",
\t\t   tdls_soc_obj->soc, rx_mgmt->frame_len,
\t\t   rx_mgmt->rx_freq, rx_mgmt->vdev_id, rx_mgmt->frm_type,
\t\t   rx_mgmt->rx_rssi, rx_mgmt->buf);

\tif (rx_mgmt->buf[TDLS_PUBLIC_ACTION_FRAME_OFFSET + 1] ==""",
                """\t/* COS17_R7_W5_TDLS_MGMT_FIX */
\ttdls_debug("soc:%pK, frame_len:%d, rx_freq:%d, vdev_id:%d, frm_type:%d, rx_rssi:%d, buf:%pK",
\t\t   tdls_soc_obj->soc, rx_mgmt->frame_len,
\t\t   rx_mgmt->rx_freq, rx_mgmt->vdev_id, rx_mgmt->frm_type,
\t\t   rx_mgmt->rx_rssi, rx_mgmt->buf);

\tif (rx_mgmt->frame_len <= TDLS_PUBLIC_ACTION_FRAME_OFFSET + 1) {
\t\ttdls_err("rx_mgmt frame_len %u too short", rx_mgmt->frame_len);
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tif (rx_mgmt->buf[TDLS_PUBLIC_ACTION_FRAME_OFFSET + 1] ==""",
            ),
            # 35B: L156 check !tdls_soc_obj || !rx_mgmt
            (
                """\ttdls_rx = (struct tdls_rx_mgmt_event *) msg->bodyptr;

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(tdls_rx->tdls_soc_obj->soc,
\t\t\t\ttdls_rx->rx_mgmt->vdev_id, WLAN_TDLS_NB_ID);""",
                """\ttdls_rx = (struct tdls_rx_mgmt_event *) msg->bodyptr;

\tif (!tdls_rx->tdls_soc_obj || !tdls_rx->rx_mgmt) {
\t\ttdls_err("invalid tdls_soc_obj or rx_mgmt");
\t\tif (tdls_rx->rx_mgmt)
\t\t\tqdf_mem_free(tdls_rx->rx_mgmt);
\t\tqdf_mem_free(msg->bodyptr);
\t\tmsg->bodyptr = NULL;
\t\treturn QDF_STATUS_E_INVAL;
\t}

\tvdev = wlan_objmgr_get_vdev_by_id_from_psoc(tdls_rx->tdls_soc_obj->soc,
\t\t\t\ttdls_rx->rx_mgmt->vdev_id, WLAN_TDLS_NB_ID);""",
            ),
            # 35C: L280 set status = QDF_STATUS_E_NULL_VALUE on !peer (serialization deadlock!)
            (
                """\tpeer = wlan_objmgr_vdev_try_get_bsspeer(action_req->vdev,
\t\t\t\t\t\tWLAN_TDLS_SB_ID);
\tif (!peer) {
\t\ttdls_err("bss peer is null");
\t\tqdf_mem_free(tdls_mgmt_req);
\t\tgoto release_cmd;
\t}""",
                """\tpeer = wlan_objmgr_vdev_try_get_bsspeer(action_req->vdev,
\t\t\t\t\t\tWLAN_TDLS_SB_ID);
\tif (!peer) {
\t\ttdls_err("bss peer is null");
\t\tqdf_mem_free(tdls_mgmt_req);
\t\tstatus = QDF_STATUS_E_NULL_VALUE;
\t\tgoto release_cmd;
\t}""",
            ),
            # 35D: L389 check !tdls_mgmt_req || !vdev
            (
                """\t/* If connected and in Infra. Only then allow this */
\tstatus = tdls_validate_mgmt_request(tdls_mgmt_req);""",
                """\tif (!tdls_mgmt_req) {
\t\ttdls_err("tdls_mgmt_req is NULL");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}
\tif (!tdls_mgmt_req->vdev) {
\t\ttdls_err("tdls_mgmt_req->vdev is NULL");
\t\tqdf_mem_free(tdls_mgmt_req);
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\t/* If connected and in Infra. Only then allow this */
\tstatus = tdls_validate_mgmt_request(tdls_mgmt_req);""",
            ),
        ],
    )

    # 36. wlan_tdls_peer.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/tdls/core/src/wlan_tdls_peer.c",
        "COS17_R7_W5_TDLS_PEER_FIX",
        "wlan_tdls_peer.c: free peer on !soc_obj, clamp supported_channels/oper_classes lengths, stop_sync & reset idle timer flag",
        [
            # 36A: L171 free peer on !soc_obj
            (
                """\tsoc_obj = wlan_vdev_get_tdls_soc_obj(vdev_obj->vdev);
\tif (!soc_obj) {
\t\ttdls_err("NULL tdls soc object");
\t\treturn NULL;
\t}""",
                """\t/* COS17_R7_W5_TDLS_PEER_FIX */
\tsoc_obj = wlan_vdev_get_tdls_soc_obj(vdev_obj->vdev);
\tif (!soc_obj) {
\t\ttdls_err("NULL tdls soc object");
\t\tqdf_mem_free(peer);
\t\treturn NULL;
\t}""",
            ),
            # 36B: L530 clamp supported_channels_len & supported_oper_classes_len
            (
                """\tnum = 0;
\tfor (i = 0; i < peer->supported_channels_len; i++) {
\t\tchan_id = peer->supported_channels[i];
\t\tch_freq = wlan_reg_legacy_chan_to_freq(pdev, chan_id);
\t\tch_state = wlan_reg_get_channel_state_for_freq(pdev, ch_freq);

\t\tif (CHANNEL_STATE_INVALID != ch_state &&
\t\t    CHANNEL_STATE_DFS != ch_state &&
\t\t    !wlan_reg_is_dsrc_chan(pdev, chan_id)) {
\t\t\tpeer_param->peer_cap.peer_chan[num].chan_id = chan_id;
\t\t\tpeer_param->peer_cap.peer_chan[num].pwr =
\t\t\t\twlan_reg_get_channel_reg_power(pdev, chan_id);
\t\t\tpeer_param->peer_cap.peer_chan[num].dfs_set = false;
\t\t\tpeer_param->peer_cap.peer_chanlen++;
\t\t\tnum++;
\t\t}
\t}

\tpeer_param->peer_cap.peer_oper_classlen =
\t\tpeer->supported_oper_classes_len;
\tfor (i = 0; i < peer->supported_oper_classes_len; i++)
\t\tpeer_param->peer_cap.peer_oper_class[i] =
\t\t\tpeer->supported_oper_classes[i];""",
                """\tnum = 0;
\tfor (i = 0; i < peer->supported_channels_len &&
\t     i < (uint16_t)QDF_ARRAY_SIZE(peer->supported_channels) &&
\t     num < (uint16_t)QDF_ARRAY_SIZE(peer_param->peer_cap.peer_chan);
\t     i++) {
\t\tchan_id = peer->supported_channels[i];
\t\tch_freq = wlan_reg_legacy_chan_to_freq(pdev, chan_id);
\t\tch_state = wlan_reg_get_channel_state_for_freq(pdev, ch_freq);

\t\tif (CHANNEL_STATE_INVALID != ch_state &&
\t\t    CHANNEL_STATE_DFS != ch_state &&
\t\t    !wlan_reg_is_dsrc_chan(pdev, chan_id)) {
\t\t\tpeer_param->peer_cap.peer_chan[num].chan_id = chan_id;
\t\t\tpeer_param->peer_cap.peer_chan[num].pwr =
\t\t\t\twlan_reg_get_channel_reg_power(pdev, chan_id);
\t\t\tpeer_param->peer_cap.peer_chan[num].dfs_set = false;
\t\t\tpeer_param->peer_cap.peer_chanlen++;
\t\t\tnum++;
\t\t}
\t}

\tpeer_param->peer_cap.peer_oper_classlen =
\t\tQDF_MIN(peer->supported_oper_classes_len,
\t\t\t(uint8_t)QDF_ARRAY_SIZE(
\t\t\t\tpeer_param->peer_cap.peer_oper_class));
\tfor (i = 0; i < peer_param->peer_cap.peer_oper_classlen &&
\t     i < (uint16_t)QDF_ARRAY_SIZE(peer->supported_oper_classes); i++)
\t\tpeer_param->peer_cap.peer_oper_class[i] =
\t\t\tpeer->supported_oper_classes[i];""",
            ),
            # 36C: L766 clamp supported_channels_len & supported_oper_classes_len
            (
                """\tqdf_mem_copy(curr_peer->supported_channels,
\t\t     req_info->supported_channels,
\t\t     req_info->supported_channels_len);

\tcurr_peer->supported_channels_len = req_info->supported_channels_len;

\tqdf_mem_copy(curr_peer->supported_oper_classes,
\t\t     req_info->supported_oper_classes,
\t\t     req_info->supported_oper_classes_len);

\tcurr_peer->supported_oper_classes_len =
\t\treq_info->supported_oper_classes_len;""",
                """\tcurr_peer->supported_channels_len =
\t\tQDF_MIN(req_info->supported_channels_len,
\t\t\t(uint8_t)sizeof(curr_peer->supported_channels));
\tqdf_mem_copy(curr_peer->supported_channels,
\t\t     req_info->supported_channels,
\t\t     curr_peer->supported_channels_len);

\tcurr_peer->supported_oper_classes_len =
\t\tQDF_MIN(req_info->supported_oper_classes_len,
\t\t\t(uint8_t)sizeof(curr_peer->supported_oper_classes));
\tqdf_mem_copy(curr_peer->supported_oper_classes,
\t\t     req_info->supported_oper_classes,
\t\t     curr_peer->supported_oper_classes_len);""",
            ),
            # 36D: L908 qdf_mc_timer_stop_sync & reset is_peer_idle_timer_initialised
            (
                """\t\t\t\tqdf_mc_timer_stop(&peer->peer_idle_timer);
\t\t\t\tqdf_mc_timer_destroy(&peer->peer_idle_timer);
\t\t\t}""",
                """\t\t\t\tqdf_mc_timer_stop_sync(&peer->peer_idle_timer);
\t\t\t\tqdf_mc_timer_destroy(&peer->peer_idle_timer);
\t\t\t\tpeer->is_peer_idle_timer_initialised = false;
\t\t\t}""",
            ),
        ],
    )

    # 37. wlan_tdls_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/tdls/dispatcher/src/wlan_tdls_api.c",
        "COS17_R7_W5_TDLS_API_FIX",
        "wlan_tdls_api.c: guard flush_cb msg/bodyptr/psoc, check !psoc and use try_get_ref with cleanup",
        [
            (
                """static QDF_STATUS tdls_teardown_flush_cb(struct scheduler_msg *msg)
{
\tstruct tdls_link_teardown *tdls_teardown = msg->bodyptr;
\tstruct wlan_objmgr_psoc *psoc = tdls_teardown->psoc;

\twlan_objmgr_psoc_release_ref(psoc, WLAN_TDLS_SB_ID);
\tqdf_mem_free(tdls_teardown);

\treturn QDF_STATUS_SUCCESS;
}

QDF_STATUS wlan_tdls_teardown_links(struct wlan_objmgr_psoc *psoc)
{
\tQDF_STATUS status;
\tstruct scheduler_msg msg = {0, };
\tstruct tdls_link_teardown *link_teardown;

\tlink_teardown = qdf_mem_malloc(sizeof(*link_teardown));
\tif (!link_teardown)
\t\treturn QDF_STATUS_E_NOMEM;

\twlan_objmgr_psoc_get_ref(psoc, WLAN_TDLS_SB_ID);""",
                """/* COS17_R7_W5_TDLS_API_FIX */
static QDF_STATUS tdls_teardown_flush_cb(struct scheduler_msg *msg)
{
\tstruct tdls_link_teardown *tdls_teardown;
\tstruct wlan_objmgr_psoc *psoc;

\tif (!msg || !msg->bodyptr)
\t\treturn QDF_STATUS_E_INVAL;

\ttdls_teardown = msg->bodyptr;
\tpsoc = tdls_teardown->psoc;

\tif (psoc)
\t\twlan_objmgr_psoc_release_ref(psoc, WLAN_TDLS_SB_ID);
\tqdf_mem_free(tdls_teardown);

\treturn QDF_STATUS_SUCCESS;
}

QDF_STATUS wlan_tdls_teardown_links(struct wlan_objmgr_psoc *psoc)
{
\tQDF_STATUS status;
\tstruct scheduler_msg msg = {0, };
\tstruct tdls_link_teardown *link_teardown;

\tif (!psoc)
\t\treturn QDF_STATUS_E_NULL_VALUE;

\tlink_teardown = qdf_mem_malloc(sizeof(*link_teardown));
\tif (!link_teardown)
\t\treturn QDF_STATUS_E_NOMEM;

\tstatus = wlan_objmgr_psoc_try_get_ref(psoc, WLAN_TDLS_SB_ID);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(link_teardown);
\t\treturn status;
\t}""",
            ),
        ],
    )

    # 38. wlan_tdls_tgt_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/tdls/dispatcher/src/wlan_tdls_tgt_api.c",
        "COS17_R7_W5_TDLS_TGT_API_FIX",
        "wlan_tdls_tgt_api.c: fix SKB double-free, buf_len OOB read, notify leak, tx_ops/tdls_ops/msg NULL guards",
        [
            # 38A: L32 guard !psoc || !tx_ops (and rx_ops)
            (
                """static inline struct wlan_lmac_if_tdls_tx_ops *
wlan_psoc_get_tdls_txops(struct wlan_objmgr_psoc *psoc)
{
\treturn &psoc->soc_cb.tx_ops->tdls_tx_ops;
}

static inline struct wlan_lmac_if_tdls_rx_ops *
wlan_psoc_get_tdls_rxops(struct wlan_objmgr_psoc *psoc)
{
\treturn &psoc->soc_cb.rx_ops->tdls_rx_ops;
}""",
                """/* COS17_R7_W5_TDLS_TGT_API_FIX */
static inline struct wlan_lmac_if_tdls_tx_ops *
wlan_psoc_get_tdls_txops(struct wlan_objmgr_psoc *psoc)
{
\tif (!psoc || !psoc->soc_cb.tx_ops)
\t\treturn NULL;
\treturn &psoc->soc_cb.tx_ops->tdls_tx_ops;
}

static inline struct wlan_lmac_if_tdls_rx_ops *
wlan_psoc_get_tdls_rxops(struct wlan_objmgr_psoc *psoc)
{
\tif (!psoc || !psoc->soc_cb.rx_ops)
\t\treturn NULL;
\treturn &psoc->soc_cb.rx_ops->tdls_rx_ops;
}""",
            ),
            # 38B: L155 check tdls_ops & L165 check !msg || !bodyptr & always free notify
            (
                """\ttdls_ops = wlan_psoc_get_tdls_txops(psoc);
\tif (tdls_ops->tdls_unreg_ev_handler)
\t\treturn tdls_ops->tdls_unreg_ev_handler(psoc, NULL);
\telse
\t\treturn QDF_STATUS_SUCCESS;
}

static QDF_STATUS tgt_tdls_event_flush_cb(struct scheduler_msg *msg)
{
\tstruct tdls_event_notify *notify;

\tnotify = msg->bodyptr;
\tif (notify && notify->vdev) {
\t\twlan_objmgr_vdev_release_ref(notify->vdev, WLAN_TDLS_SB_ID);
\t\tqdf_mem_free(notify);
\t}

\treturn QDF_STATUS_SUCCESS;
}""",
                """\ttdls_ops = wlan_psoc_get_tdls_txops(psoc);
\tif (tdls_ops && tdls_ops->tdls_unreg_ev_handler)
\t\treturn tdls_ops->tdls_unreg_ev_handler(psoc, NULL);
\telse
\t\treturn QDF_STATUS_SUCCESS;
}

static QDF_STATUS tgt_tdls_event_flush_cb(struct scheduler_msg *msg)
{
\tstruct tdls_event_notify *notify;

\tif (!msg || !msg->bodyptr)
\t\treturn QDF_STATUS_E_INVAL;

\tnotify = msg->bodyptr;
\tif (notify->vdev)
\t\twlan_objmgr_vdev_release_ref(notify->vdev, WLAN_TDLS_SB_ID);
\tqdf_mem_free(notify);
\tmsg->bodyptr = NULL;

\treturn QDF_STATUS_SUCCESS;
}""",
            ),
            # 38C: L198 free notify on !notify->vdev
            (
                """\tif (!notify->vdev) {
\t\ttdls_err("null vdev, vdev_id: %d, psoc: 0x%pK", vdev_id, psoc);
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
                """\tif (!notify->vdev) {
\t\ttdls_err("null vdev, vdev_id: %d, psoc: 0x%pK", vdev_id, psoc);
\t\tqdf_mem_free(notify);
\t\treturn QDF_STATUS_E_INVAL;
\t}""",
            ),
            # 38D: L282 check buf_len > qdf_nbuf_len(buf) & L312/L350 fix SKB double-free
            (
                """\trx_mgmt_event = qdf_mem_malloc_atomic(sizeof(*rx_mgmt_event));
\tif (!rx_mgmt_event)
\t\treturn QDF_STATUS_E_NOMEM;

\trx_mgmt = qdf_mem_malloc_atomic(sizeof(*rx_mgmt) +
\t\t\tmgmt_rx_params->buf_len);""",
                """\tif (mgmt_rx_params->buf_len > qdf_nbuf_len(buf)) {
\t\ttdls_err("buf_len %u exceeds nbuf len %zu",
\t\t\t mgmt_rx_params->buf_len, qdf_nbuf_len(buf));
\t\treturn QDF_STATUS_E_INVAL;
\t}

\trx_mgmt_event = qdf_mem_malloc_atomic(sizeof(*rx_mgmt_event));
\tif (!rx_mgmt_event)
\t\treturn QDF_STATUS_E_NOMEM;

\trx_mgmt = qdf_mem_malloc_atomic(sizeof(*rx_mgmt) +
\t\t\tmgmt_rx_params->buf_len);""",
            ),
            (
                """\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(rx_mgmt);
\t\tqdf_mem_free(rx_mgmt_event);
\t}

\tqdf_nbuf_free(buf);

\treturn status;
}""",
                """\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tqdf_mem_free(rx_mgmt);
\t\tqdf_mem_free(rx_mgmt_event);
\t}

\treturn status;
}""",
            ),
            (
                """\twlan_objmgr_peer_release_ref(peer, WLAN_TDLS_SB_ID);

\tif (QDF_STATUS_SUCCESS != status)
release_nbuf:
\t\tqdf_nbuf_free(buf);
\treturn status;""",
                """\twlan_objmgr_peer_release_ref(peer, WLAN_TDLS_SB_ID);

release_nbuf:
\tqdf_nbuf_free(buf);
\treturn status;""",
            ),
        ],
    )

    # 39. wlan_tdls_ucfg_api.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/components/tdls/dispatcher/src/wlan_tdls_ucfg_api.c",
        "COS17_R7_W5_TDLS_UCFG_API_FIX",
        "wlan_tdls_ucfg_api.c: fix set_mode_params->vdev NULL ref bug, serialization cb deregister/unwind, max_num_tdls_sta cap, flush_cb & !vdev checks",
        [
            # 39A: L424 cap max_num_tdls_sta <= WLAN_TDLS_STA_MAX_NUM
            (
                """\tfor (sta_idx = 0; sta_idx < soc_obj->max_num_tdls_sta; sta_idx++) {
\t\tsoc_obj->tdls_conn_info[sta_idx].valid_entry = false;""",
                """\t/* COS17_R7_W5_TDLS_UCFG_API_FIX */
\tif (soc_obj->max_num_tdls_sta > WLAN_TDLS_STA_MAX_NUM)
\t\tsoc_obj->max_num_tdls_sta = WLAN_TDLS_STA_MAX_NUM;

\tfor (sta_idx = 0; sta_idx < soc_obj->max_num_tdls_sta; sta_idx++) {
\t\tsoc_obj->tdls_conn_info[sta_idx].valid_entry = false;""",
            ),
            # 39B: L450-487 unwind in enable & deregister WLAN_SER_CMD_SCAN comp info cb in disable
            (
                """\tstatus = wlan_serialization_register_comp_info_cb(psoc,
\t\t\t\t\tWLAN_UMAC_COMP_TDLS,
\t\t\t\t\tWLAN_SER_CMD_SCAN,
\t\t\t\t\ttdls_scan_serialization_comp_info_cb);
\tif (QDF_STATUS_SUCCESS != status) {
\t\ttdls_err("Serialize scan cmd register failed ");
\t\treturn status;
\t}

\t/* register callbacks with tx/rx mgmt */
\tstatus = tdls_mgmt_rx_ops(psoc, true);
\tif (status != QDF_STATUS_SUCCESS)
\t\ttdls_err("Failed to register mgmt rx callback, status:%d",
\t\t\tstatus);
\treturn status;
}

QDF_STATUS ucfg_tdls_psoc_disable(struct wlan_objmgr_psoc *psoc)
{
\tQDF_STATUS status;
\tstruct tdls_soc_priv_obj *soc_obj = NULL;

\ttdls_debug("psoc tdls disable: 0x%pK", psoc);
\tif (!psoc) {
\t\ttdls_err("NULL psoc");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tstatus = tgt_tdls_unregister_ev_handler(psoc);
\tif (QDF_IS_STATUS_ERROR(status))
\t\ttdls_err("Failed to unregister tdls event handler");

\tstatus = tdls_mgmt_rx_ops(psoc, false);
\tif (QDF_IS_STATUS_ERROR(status))
\t\ttdls_err("Failed to unregister mgmt rx callback");""",
                """\tstatus = wlan_serialization_register_comp_info_cb(psoc,
\t\t\t\t\tWLAN_UMAC_COMP_TDLS,
\t\t\t\t\tWLAN_SER_CMD_SCAN,
\t\t\t\t\ttdls_scan_serialization_comp_info_cb);
\tif (QDF_STATUS_SUCCESS != status) {
\t\ttdls_err("Serialize scan cmd register failed ");
\t\ttgt_tdls_unregister_ev_handler(psoc);
\t\treturn status;
\t}

\t/* register callbacks with tx/rx mgmt */
\tstatus = tdls_mgmt_rx_ops(psoc, true);
\tif (status != QDF_STATUS_SUCCESS) {
\t\ttdls_err("Failed to register mgmt rx callback, status:%d",
\t\t\tstatus);
\t\twlan_serialization_deregister_comp_info_cb(psoc,
\t\t\t\t\tWLAN_UMAC_COMP_TDLS,
\t\t\t\t\tWLAN_SER_CMD_SCAN);
\t\ttgt_tdls_unregister_ev_handler(psoc);
\t}
\treturn status;
}

QDF_STATUS ucfg_tdls_psoc_disable(struct wlan_objmgr_psoc *psoc)
{
\tQDF_STATUS status;
\tstruct tdls_soc_priv_obj *soc_obj = NULL;

\ttdls_debug("psoc tdls disable: 0x%pK", psoc);
\tif (!psoc) {
\t\ttdls_err("NULL psoc");
\t\treturn QDF_STATUS_E_FAILURE;
\t}

\tstatus = tgt_tdls_unregister_ev_handler(psoc);
\tif (QDF_IS_STATUS_ERROR(status))
\t\ttdls_err("Failed to unregister tdls event handler");

\tstatus = wlan_serialization_deregister_comp_info_cb(psoc,
\t\t\t\t\tWLAN_UMAC_COMP_TDLS,
\t\t\t\t\tWLAN_SER_CMD_SCAN);
\tif (QDF_IS_STATUS_ERROR(status))
\t\ttdls_err("Failed to deregister scan comp info cb");

\tstatus = tdls_mgmt_rx_ops(psoc, false);
\tif (QDF_IS_STATUS_ERROR(status))
\t\ttdls_err("Failed to unregister mgmt rx callback");""",
            ),
            # 39C: L517 check !msg || !bodyptr
            (
                """static QDF_STATUS ucfg_tdls_post_msg_flush_cb(struct scheduler_msg *msg)
{
\tvoid *ptr = msg->bodyptr;
\tstruct wlan_objmgr_vdev *vdev = NULL;""",
                """static QDF_STATUS ucfg_tdls_post_msg_flush_cb(struct scheduler_msg *msg)
{
\tvoid *ptr;
\tstruct wlan_objmgr_vdev *vdev = NULL;

\tif (!msg || !msg->bodyptr)
\t\treturn QDF_STATUS_E_INVAL;
\tptr = msg->bodyptr;""",
            ),
            # 39D: L744 set msg.flush_callback & return status
            (
                """\tmsg.bodyptr = tdls_peers;
\tmsg.callback = tdls_process_cmd;
\tmsg.type = TDLS_CMD_GET_ALL_PEERS;
\tstatus = scheduler_post_message(QDF_MODULE_ID_HDD,
\t\t\t\t\tQDF_MODULE_ID_TDLS,
\t\t\t\t\tQDF_MODULE_ID_OS_IF, &msg);

\tif (status != QDF_STATUS_SUCCESS)
\t\tqdf_mem_free(tdls_peers);

\treturn QDF_STATUS_SUCCESS;""",
                """\tmsg.bodyptr = tdls_peers;
\tmsg.callback = tdls_process_cmd;
\tmsg.flush_callback = ucfg_tdls_post_msg_flush_cb;
\tmsg.type = TDLS_CMD_GET_ALL_PEERS;
\tstatus = scheduler_post_message(QDF_MODULE_ID_HDD,
\t\t\t\t\tQDF_MODULE_ID_TDLS,
\t\t\t\t\tQDF_MODULE_ID_OS_IF, &msg);

\tif (status != QDF_STATUS_SUCCESS)
\t\tqdf_mem_free(tdls_peers);

\treturn status;""",
            ),
            # 39E: L986 pass set_mode_params->vdev & return status
            (
                """\tstatus = wlan_objmgr_vdev_try_get_ref(set_mode->vdev, WLAN_TDLS_NB_ID);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\ttdls_err("failed to get vdev ref");
\t\tqdf_mem_free(set_mode);
\t\treturn status;
\t}

\tset_mode->source = set_mode_params->source;
\tset_mode->tdls_mode = set_mode_params->tdls_mode;
\tset_mode->update_last = set_mode_params->update_last;
\tset_mode->vdev = set_mode_params->vdev;

\tmsg.bodyptr = set_mode;
\tmsg.callback = tdls_process_cmd;
\tmsg.type = TDLS_CMD_SET_TDLS_MODE;
\tmsg.flush_callback = ucfg_tdls_post_msg_flush_cb;
\tstatus = scheduler_post_message(QDF_MODULE_ID_HDD,
\t\t\t\t\tQDF_MODULE_ID_TDLS,
\t\t\t\t\tQDF_MODULE_ID_OS_IF, &msg);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\twlan_objmgr_vdev_release_ref(set_mode->vdev, WLAN_TDLS_NB_ID);
\t\tqdf_mem_free(set_mode);
\t}

\ttdls_debug("Exit ");

\treturn QDF_STATUS_SUCCESS;""",
                """\tstatus = wlan_objmgr_vdev_try_get_ref(set_mode_params->vdev,
\t\t\t\t\t      WLAN_TDLS_NB_ID);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\ttdls_err("failed to get vdev ref");
\t\tqdf_mem_free(set_mode);
\t\treturn status;
\t}

\tset_mode->source = set_mode_params->source;
\tset_mode->tdls_mode = set_mode_params->tdls_mode;
\tset_mode->update_last = set_mode_params->update_last;
\tset_mode->vdev = set_mode_params->vdev;

\tmsg.bodyptr = set_mode;
\tmsg.callback = tdls_process_cmd;
\tmsg.type = TDLS_CMD_SET_TDLS_MODE;
\tmsg.flush_callback = ucfg_tdls_post_msg_flush_cb;
\tstatus = scheduler_post_message(QDF_MODULE_ID_HDD,
\t\t\t\t\tQDF_MODULE_ID_TDLS,
\t\t\t\t\tQDF_MODULE_ID_OS_IF, &msg);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\twlan_objmgr_vdev_release_ref(set_mode->vdev, WLAN_TDLS_NB_ID);
\t\tqdf_mem_free(set_mode);
\t}

\ttdls_debug("Exit ");

\treturn status;""",
            ),
            # 39F: L1035, L1076, L1117, L1158 check !vdev
            (
                """QDF_STATUS ucfg_tdls_antenna_switch(struct wlan_objmgr_vdev *vdev,
\t\t\t\t    uint32_t mode)
{
\tQDF_STATUS status;
\tstruct tdls_antenna_switch_request *req;
\tstruct scheduler_msg msg = {0, };

\treq = qdf_mem_malloc(sizeof(*req));""",
                """QDF_STATUS ucfg_tdls_antenna_switch(struct wlan_objmgr_vdev *vdev,
\t\t\t\t    uint32_t mode)
{
\tQDF_STATUS status;
\tstruct tdls_antenna_switch_request *req;
\tstruct scheduler_msg msg = {0, };

\tif (!vdev) {
\t\ttdls_err("vdev is NULL");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\treq = qdf_mem_malloc(sizeof(*req));""",
            ),
            (
                """QDF_STATUS ucfg_set_tdls_offchannel(struct wlan_objmgr_vdev *vdev,
\t\t\t\t    int offchannel)
{
\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\tstruct scheduler_msg msg = {0, };
\tstruct tdls_set_offchannel *req;

\treq = qdf_mem_malloc(sizeof(*req));""",
                """QDF_STATUS ucfg_set_tdls_offchannel(struct wlan_objmgr_vdev *vdev,
\t\t\t\t    int offchannel)
{
\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\tstruct scheduler_msg msg = {0, };
\tstruct tdls_set_offchannel *req;

\tif (!vdev) {
\t\ttdls_err("vdev is NULL");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\treq = qdf_mem_malloc(sizeof(*req));""",
            ),
            (
                """QDF_STATUS ucfg_set_tdls_offchan_mode(struct wlan_objmgr_vdev *vdev,
\t\t\t\t      int offchanmode)
{
\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\tstruct scheduler_msg msg = {0, };
\tstruct tdls_set_offchanmode *req;

\treq = qdf_mem_malloc(sizeof(*req));""",
                """QDF_STATUS ucfg_set_tdls_offchan_mode(struct wlan_objmgr_vdev *vdev,
\t\t\t\t      int offchanmode)
{
\tQDF_STATUS status = QDF_STATUS_SUCCESS;
\tstruct scheduler_msg msg = {0, };
\tstruct tdls_set_offchanmode *req;

\tif (!vdev) {
\t\ttdls_err("vdev is NULL");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\treq = qdf_mem_malloc(sizeof(*req));""",
            ),
            (
                """QDF_STATUS ucfg_set_tdls_secoffchanneloffset(struct wlan_objmgr_vdev *vdev,
\t\t\t\t\t     int offchanoffset)
{
\tint status = QDF_STATUS_SUCCESS;
\tstruct scheduler_msg msg = {0, };
\tstruct tdls_set_secoffchanneloffset *req;

\treq = qdf_mem_malloc(sizeof(*req));""",
                """QDF_STATUS ucfg_set_tdls_secoffchanneloffset(struct wlan_objmgr_vdev *vdev,
\t\t\t\t\t     int offchanoffset)
{
\tint status = QDF_STATUS_SUCCESS;
\tstruct scheduler_msg msg = {0, };
\tstruct tdls_set_secoffchanneloffset *req;

\tif (!vdev) {
\t\ttdls_err("vdev is NULL");
\t\treturn QDF_STATUS_E_NULL_VALUE;
\t}

\treq = qdf_mem_malloc(sizeof(*req));""",
            ),
        ],
    )
