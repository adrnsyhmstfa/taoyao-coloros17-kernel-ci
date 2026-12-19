"""Round 7 Wave 2 deep semantic audit fixes — qcacld-3.0 core/hdd/ Part 2 (43 .o, 16 files fixed)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 7 Wave 2 fixes across qcacld-3.0 core/hdd/ Part 2."""

    # 1. wlan_hdd_stats.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_stats.c",
        "COS17_R7_W2_HDD_STATS_FIX",
        "wlan_hdd_stats.c: fix peer stride OOB, WMA double-free, NULL derefs, roam SKB UAF/OOB, MCS OOB, adapter UAF",
        [
            # 1A: info->ssid OOB write
            (
                """\t\tif (eConnectionState_Associated ==
\t\t    sta_ctx->conn_info.conn_state) {
\t\t\tinfo->state = WIFI_ASSOCIATED;
\t\t\tqdf_copy_macaddr(&info->bssid,
\t\t\t\t\t &sta_ctx->conn_info.bssid);
\t\t\tqdf_mem_copy(info->ssid,
\t\t\t\t     sta_ctx->conn_info.ssid.SSID.ssId,
\t\t\t\t     sta_ctx->conn_info.ssid.SSID.length);
\t\t\t/*
\t\t\t * NULL Terminate the string
\t\t\t */
\t\t\tinfo->ssid[sta_ctx->conn_info.ssid.SSID.length] = 0;
\t\t}""",
                """\t\t/* COS17_R7_W2_HDD_STATS_FIX */
\t\tif (eConnectionState_Associated ==
\t\t    sta_ctx->conn_info.conn_state) {
\t\t\tuint32_t ssid_len = QDF_MIN(
\t\t\t\t(uint32_t)sta_ctx->conn_info.ssid.SSID.length,
\t\t\t\t(uint32_t)(sizeof(info->ssid) - 1));

\t\t\tinfo->state = WIFI_ASSOCIATED;
\t\t\tqdf_copy_macaddr(&info->bssid,
\t\t\t\t\t &sta_ctx->conn_info.bssid);
\t\t\tqdf_mem_copy(info->ssid,
\t\t\t\t     sta_ctx->conn_info.ssid.SSID.ssId,
\t\t\t\t     ssid_len);
\t\t\t/*
\t\t\t * NULL Terminate the string
\t\t\t */
\t\t\tinfo->ssid[ssid_len] = 0;
\t\t}""",
            ),
            # 1B: hdd_link_layer_process_peer_stats wrong stride OOB read
            (
                """\t\t\tpeer_info = (struct wifi_peer_info *)
\t\t\t\t((uint8_t *)peer_stat->peer_info +
\t\t\t\t (i * sizeof(struct wifi_peer_info)) +
\t\t\t\t (num_rate * sizeof(struct wifi_rate_stat)));
\t\t\tnla_nest_end(vendor_event, peers);""",
                """\t\t\tpeer_info = (struct wifi_peer_info *)
\t\t\t\t((uint8_t *)peer_info +
\t\t\t\t sizeof(struct wifi_peer_info) +
\t\t\t\t (num_rate * sizeof(struct wifi_rate_stat)));
\t\t\tnla_nest_end(vendor_event, peers);""",
            ),
            # 1C: hdd_process_ll_stats double-free of WMA ptrs & NULL derefs
            (
                """\tif (results->paramId & WMI_LINK_STATS_RADIO) {
\t\tstruct wifi_radio_stats *rs_results, *stat_result;
\t\tu64 channel_size = 0, pwr_lvl_size = 0;
\t\tint i;
\t\tstats = qdf_mem_malloc(sizeof(*stats));
\t\tif (!stats)
\t\t\tgoto exit;

\t\tstat_size = sizeof(struct wifi_radio_stats) *
\t\t\t    results->num_radio;
\t\tstats->result_param_id = WMI_LINK_STATS_RADIO;
\t\tstat_result = qdf_mem_malloc(stat_size);
\t\tif (!stat_result) {
\t\t\tqdf_mem_free(stats);
\t\t\tgoto exit;
\t\t}
\t\tstats->result = stat_result;
\t\trs_results = (struct wifi_radio_stats *)results->results;
\t\tqdf_mem_copy(stats->result, results->results, stat_size);
\t\tfor (i = 0; i < results->num_radio; i++) {
\t\t\tchannel_size = rs_results->num_channels *
\t\t\t\t       sizeof(struct wifi_channel_stats);
\t\t\tpwr_lvl_size = sizeof(uint32_t) *
\t\t\t\t       rs_results->total_num_tx_power_levels;

\t\t\tif (rs_results->total_num_tx_power_levels &&
\t\t\t    rs_results->tx_time_per_power_level) {
\t\t\t\tstat_result->tx_time_per_power_level =
\t\t\t\t\t\tqdf_mem_malloc(pwr_lvl_size);
\t\t\t\tif (!stat_result->tx_time_per_power_level) {
\t\t\t\t\twhile (i-- > 0) {
\t\t\t\t\t\tstat_result--;
\t\t\t\t\t\tqdf_mem_free(stat_result->
\t\t\t\t\t\t    tx_time_per_power_level);
\t\t\t\t\t\tqdf_mem_free(stat_result->
\t\t\t\t\t\t\t     channels);
\t\t\t\t\t}
\t\t\t\t\tqdf_mem_free(stat_result);
\t\t\t\t\tqdf_mem_free(stats);
\t\t\t\t\tgoto exit;
\t\t\t\t}
\t\t\t      qdf_mem_copy(stat_result->tx_time_per_power_level,
\t\t\t\t\t   rs_results->tx_time_per_power_level,
\t\t\t\t\t   pwr_lvl_size);
\t\t\t}
\t\t\tif (channel_size) {
\t\t\t\tstat_result->channels =
\t\t\t\t\t\tqdf_mem_malloc(channel_size);
\t\t\t\tif (!stat_result->channels) {
\t\t\t\t\tqdf_mem_free(stat_result->
\t\t\t\t\t\t     tx_time_per_power_level);
\t\t\t\t\twhile (i-- > 0) {
\t\t\t\t\t\tstat_result--;
\t\t\t\t\t\tqdf_mem_free(stat_result->
\t\t\t\t\t\t    tx_time_per_power_level);
\t\t\t\t\t\tqdf_mem_free(stat_result->
\t\t\t\t\t\t\t     channels);
\t\t\t\t\t}
\t\t\t\t\tqdf_mem_free(stats->result);
\t\t\t\t\tqdf_mem_free(stats);
\t\t\t\t\tgoto exit;
\t\t\t\t}
\t\t\t\tqdf_mem_copy(stat_result->channels,
\t\t\t\t\t     rs_results->channels,
\t\t\t\t\t     channel_size);
\t\t\t}
\t\t\trs_results++;
\t\t\tstat_result++;
\t\t}""",
                """\tif (results->paramId & WMI_LINK_STATS_RADIO) {
\t\tstruct wifi_radio_stats *rs_results, *stat_result;
\t\tu64 channel_size = 0, pwr_lvl_size = 0;
\t\tint i;

\t\tif (!results->num_radio)
\t\t\tgoto exit;

\t\tstats = qdf_mem_malloc(sizeof(*stats));
\t\tif (!stats)
\t\t\tgoto exit;

\t\tstat_size = sizeof(struct wifi_radio_stats) *
\t\t\t    results->num_radio;
\t\tstats->result_param_id = WMI_LINK_STATS_RADIO;
\t\tstat_result = qdf_mem_malloc(stat_size);
\t\tif (!stat_result) {
\t\t\tqdf_mem_free(stats);
\t\t\tgoto exit;
\t\t}
\t\tstats->result = stat_result;
\t\trs_results = (struct wifi_radio_stats *)results->results;
\t\tqdf_mem_copy(stats->result, results->results, stat_size);
\t\tfor (i = 0; i < results->num_radio; i++) {
\t\t\tstat_result->tx_time_per_power_level = NULL;
\t\t\tstat_result->channels = NULL;
\t\t\tchannel_size = rs_results->num_channels *
\t\t\t\t       sizeof(struct wifi_channel_stats);
\t\t\tpwr_lvl_size = sizeof(uint32_t) *
\t\t\t\t       rs_results->total_num_tx_power_levels;

\t\t\tif (rs_results->total_num_tx_power_levels &&
\t\t\t    rs_results->tx_time_per_power_level) {
\t\t\t\tstat_result->tx_time_per_power_level =
\t\t\t\t\t\tqdf_mem_malloc(pwr_lvl_size);
\t\t\t\tif (!stat_result->tx_time_per_power_level) {
\t\t\t\t\twhile (i-- > 0) {
\t\t\t\t\t\tstat_result--;
\t\t\t\t\t\tqdf_mem_free(stat_result->
\t\t\t\t\t\t    tx_time_per_power_level);
\t\t\t\t\t\tqdf_mem_free(stat_result->
\t\t\t\t\t\t\t     channels);
\t\t\t\t\t}
\t\t\t\t\tqdf_mem_free(stats->result);
\t\t\t\t\tqdf_mem_free(stats);
\t\t\t\t\tgoto exit;
\t\t\t\t}
\t\t\t      qdf_mem_copy(stat_result->tx_time_per_power_level,
\t\t\t\t\t   rs_results->tx_time_per_power_level,
\t\t\t\t\t   pwr_lvl_size);
\t\t\t} else {
\t\t\t\tstat_result->total_num_tx_power_levels = 0;
\t\t\t}
\t\t\tif (channel_size && rs_results->channels) {
\t\t\t\tstat_result->channels =
\t\t\t\t\t\tqdf_mem_malloc(channel_size);
\t\t\t\tif (!stat_result->channels) {
\t\t\t\t\tqdf_mem_free(stat_result->
\t\t\t\t\t\t     tx_time_per_power_level);
\t\t\t\t\twhile (i-- > 0) {
\t\t\t\t\t\tstat_result--;
\t\t\t\t\t\tqdf_mem_free(stat_result->
\t\t\t\t\t\t    tx_time_per_power_level);
\t\t\t\t\t\tqdf_mem_free(stat_result->
\t\t\t\t\t\t\t     channels);
\t\t\t\t\t}
\t\t\t\t\tqdf_mem_free(stats->result);
\t\t\t\t\tqdf_mem_free(stats);
\t\t\t\t\tgoto exit;
\t\t\t\t}
\t\t\t\tqdf_mem_copy(stat_result->channels,
\t\t\t\t\t     rs_results->channels,
\t\t\t\t\t     channel_size);
\t\t\t} else {
\t\t\t\tstat_result->num_channels = 0;
\t\t\t}
\t\t\trs_results++;
\t\t\tstat_result++;
\t\t}""",
            ),
            # 1D: osif_request refcount leak
            (
                """\t\tadapter = hdd_get_adapter_by_vdev(hdd_ctx, priv->vdev_id);
\t\tif (!adapter) {
\t\t\thdd_err("invalid vdev %d", priv->vdev_id);
\t\t\treturn;
\t\t}""",
                """\t\tadapter = hdd_get_adapter_by_vdev(hdd_ctx, priv->vdev_id);
\t\tif (!adapter) {
\t\t\thdd_err("invalid vdev %d", priv->vdev_id);
\t\t\tosif_request_put(request);
\t\t\treturn;
\t\t}""",
            ),
            # 1E: copy_station_stats_to_adapter NULL derefs (part 1)
            (
                """\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (!vdev)
\t\treturn -EINVAL;

\t/* save summary stats to legacy location */
\tqdf_mem_copy(adapter->hdd_stats.summary_stat.retry_cnt,
\t\t     stats->vdev_summary_stats[0].stats.retry_cnt,
\t\t     sizeof(adapter->hdd_stats.summary_stat.retry_cnt));
\tqdf_mem_copy(
\t\tadapter->hdd_stats.summary_stat.multiple_retry_cnt,
\t\tstats->vdev_summary_stats[0].stats.multiple_retry_cnt,
\t\tsizeof(adapter->hdd_stats.summary_stat.multiple_retry_cnt));
\tqdf_mem_copy(adapter->hdd_stats.summary_stat.tx_frm_cnt,
\t\t     stats->vdev_summary_stats[0].stats.tx_frm_cnt,
\t\t     sizeof(adapter->hdd_stats.summary_stat.tx_frm_cnt));
\tqdf_mem_copy(adapter->hdd_stats.summary_stat.fail_cnt,
\t\t     stats->vdev_summary_stats[0].stats.fail_cnt,
\t\t     sizeof(adapter->hdd_stats.summary_stat.fail_cnt));
\tadapter->hdd_stats.summary_stat.snr =
\t\t\tstats->vdev_summary_stats[0].stats.snr;
\tadapter->hdd_stats.summary_stat.rssi =
\t\t\tstats->vdev_summary_stats[0].stats.rssi;
\tadapter->hdd_stats.summary_stat.rx_frm_cnt =
\t\t\tstats->vdev_summary_stats[0].stats.rx_frm_cnt;
\tadapter->hdd_stats.summary_stat.frm_dup_cnt =
\t\t\tstats->vdev_summary_stats[0].stats.frm_dup_cnt;
\tadapter->hdd_stats.summary_stat.rts_fail_cnt =
\t\t\tstats->vdev_summary_stats[0].stats.rts_fail_cnt;
\tadapter->hdd_stats.summary_stat.ack_fail_cnt =
\t\t\tstats->vdev_summary_stats[0].stats.ack_fail_cnt;
\tadapter->hdd_stats.summary_stat.rts_succ_cnt =
\t\t\tstats->vdev_summary_stats[0].stats.rts_succ_cnt;
\tadapter->hdd_stats.summary_stat.rx_discard_cnt =
\t\t\tstats->vdev_summary_stats[0].stats.rx_discard_cnt;
\tadapter->hdd_stats.summary_stat.rx_error_cnt =
\t\t\tstats->vdev_summary_stats[0].stats.rx_error_cnt;
\tadapter->hdd_stats.peer_stats.rx_count =
\t\t\tstats->peer_adv_stats->rx_count;
\tadapter->hdd_stats.peer_stats.rx_bytes =
\t\t\tstats->peer_adv_stats->rx_bytes;
\tadapter->hdd_stats.peer_stats.fcs_count =
\t\t\tstats->peer_adv_stats->fcs_count;""",
                """\tif (!stats)
\t\treturn -EINVAL;

\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (!vdev)
\t\treturn -EINVAL;

\t/* save summary stats to legacy location */
\tif (stats->vdev_summary_stats && stats->num_summary_stats) {
\t\tqdf_mem_copy(adapter->hdd_stats.summary_stat.retry_cnt,
\t\t\t     stats->vdev_summary_stats[0].stats.retry_cnt,
\t\t\t     sizeof(adapter->hdd_stats.summary_stat.retry_cnt));
\t\tqdf_mem_copy(
\t\t\tadapter->hdd_stats.summary_stat.multiple_retry_cnt,
\t\t\tstats->vdev_summary_stats[0].stats.multiple_retry_cnt,
\t\t\tsizeof(adapter->hdd_stats.summary_stat.multiple_retry_cnt));
\t\tqdf_mem_copy(adapter->hdd_stats.summary_stat.tx_frm_cnt,
\t\t\t     stats->vdev_summary_stats[0].stats.tx_frm_cnt,
\t\t\t     sizeof(adapter->hdd_stats.summary_stat.tx_frm_cnt));
\t\tqdf_mem_copy(adapter->hdd_stats.summary_stat.fail_cnt,
\t\t\t     stats->vdev_summary_stats[0].stats.fail_cnt,
\t\t\t     sizeof(adapter->hdd_stats.summary_stat.fail_cnt));
\t\tadapter->hdd_stats.summary_stat.snr =
\t\t\t\tstats->vdev_summary_stats[0].stats.snr;
\t\tadapter->hdd_stats.summary_stat.rssi =
\t\t\t\tstats->vdev_summary_stats[0].stats.rssi;
\t\tadapter->hdd_stats.summary_stat.rx_frm_cnt =
\t\t\t\tstats->vdev_summary_stats[0].stats.rx_frm_cnt;
\t\tadapter->hdd_stats.summary_stat.frm_dup_cnt =
\t\t\t\tstats->vdev_summary_stats[0].stats.frm_dup_cnt;
\t\tadapter->hdd_stats.summary_stat.rts_fail_cnt =
\t\t\t\tstats->vdev_summary_stats[0].stats.rts_fail_cnt;
\t\tadapter->hdd_stats.summary_stat.ack_fail_cnt =
\t\t\t\tstats->vdev_summary_stats[0].stats.ack_fail_cnt;
\t\tadapter->hdd_stats.summary_stat.rts_succ_cnt =
\t\t\t\tstats->vdev_summary_stats[0].stats.rts_succ_cnt;
\t\tadapter->hdd_stats.summary_stat.rx_discard_cnt =
\t\t\t\tstats->vdev_summary_stats[0].stats.rx_discard_cnt;
\t\tadapter->hdd_stats.summary_stat.rx_error_cnt =
\t\t\t\tstats->vdev_summary_stats[0].stats.rx_error_cnt;
\t}
\tif (stats->peer_adv_stats && stats->num_peer_adv_stats) {
\t\tadapter->hdd_stats.peer_stats.rx_count =
\t\t\t\tstats->peer_adv_stats->rx_count;
\t\tadapter->hdd_stats.peer_stats.rx_bytes =
\t\t\t\tstats->peer_adv_stats->rx_bytes;
\t\tadapter->hdd_stats.peer_stats.fcs_count =
\t\t\t\tstats->peer_adv_stats->fcs_count;
\t}""",
            ),
            # 1E (part 2): vdev_chain_rssi NULL deref
            (
                """\t/* save per chain rssi to legacy location */
\tqdf_mem_copy(adapter->hdd_stats.per_chain_rssi_stats.rssi,
\t\t     stats->vdev_chain_rssi[0].chain_rssi,
\t\t     sizeof(stats->vdev_chain_rssi[0].chain_rssi));
\tadapter->hdd_stats.bcn_protect_stats = stats->bcn_protect_stats;""",
                """\t/* save per chain rssi to legacy location */
\tif (stats->vdev_chain_rssi && stats->num_chain_rssi_stats)
\t\tqdf_mem_copy(adapter->hdd_stats.per_chain_rssi_stats.rssi,
\t\t\t     stats->vdev_chain_rssi[0].chain_rssi,
\t\t\t     sizeof(stats->vdev_chain_rssi[0].chain_rssi));
\tadapter->hdd_stats.bcn_protect_stats = stats->bcn_protect_stats;""",
            ),
            # 1F: premature qdf_list_destroy before osif_request_put
            (
                """\t\tqdf_spin_lock(&priv->ll_stats_lock);
\t\tstatus = qdf_list_remove_front(&priv->ll_stats_q, &ll_node);
\t\tqdf_spin_unlock(&priv->ll_stats_lock);
\t}
\tqdf_list_destroy(&priv->ll_stats_q);
exit:
\twlan_hdd_reset_station_stats_request_pending(hdd_ctx->psoc, adapter);""",
                """\t\tqdf_spin_lock(&priv->ll_stats_lock);
\t\tstatus = qdf_list_remove_front(&priv->ll_stats_q, &ll_node);
\t\tqdf_spin_unlock(&priv->ll_stats_lock);
\t}
exit:
\twlan_hdd_reset_station_stats_request_pending(hdd_ctx->psoc, adapter);""",
            ),
            # 1G: stats_ext_callback !data & !adapter->dev
            (
                """\tstatus = wlan_hdd_validate_context(hdd_ctx);
\tif (status)
\t\treturn;

\tadapter = hdd_get_adapter_by_vdev(hdd_ctx, data->vdev_id);
\tif (!adapter) {
\t\thdd_err("vdev_id %d does not exist with host", data->vdev_id);
\t\treturn;
\t}""",
                """\tstatus = wlan_hdd_validate_context(hdd_ctx);
\tif (status)
\t\treturn;

\tif (!data)
\t\treturn;

\tadapter = hdd_get_adapter_by_vdev(hdd_ctx, data->vdev_id);
\tif (!adapter || !adapter->dev) {
\t\thdd_err("vdev_id %d does not exist with host", data->vdev_id);
\t\treturn;
\t}""",
            ),
            # 1H (part 1): hdd_get_roam_rt_stats_event_len
            (
                """static uint32_t
hdd_get_roam_rt_stats_event_len(struct mlme_roam_debug_info *roam_stats)
{
\tuint32_t len = 0;
\tuint8_t i = 0, num_cand = 0;

\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_TRIGGER_REASON  */
\tif (roam_stats->trigger.present)
\t\tlen += nla_total_size(sizeof(uint32_t));

\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_INVOKE_FAIL_REASON */
\tif (roam_stats->roam_event_param.roam_invoke_fail_reason)
\t\tlen += nla_total_size(sizeof(uint32_t));

\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_ROAM_SCAN_STATE */
\tif (roam_stats->roam_event_param.roam_scan_state)
\t\tlen += nla_total_size(sizeof(uint8_t));

\tif (roam_stats->scan.present) {
\t\tif (roam_stats->scan.num_chan && !roam_stats->scan.type)
\t\t\tfor (i = 0; i < roam_stats->scan.num_chan;)
\t\t\t\ti++;

\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_ROAM_SCAN_FREQ_LIST */
\t\tlen += (nla_total_size(sizeof(uint32_t)) * i);

\t\tif (roam_stats->result.present &&
\t\t    roam_stats->result.fail_reason) {
\t\t\tnum_cand++;
\t\t} else if (roam_stats->trigger.present) {
\t\t\tfor (i = 0; i < roam_stats->scan.num_ap; i++) {
\t\t\t\tif (roam_stats->scan.ap[i].type == 2)
\t\t\t\t\tnum_cand++;
\t\t\t}
\t\t}
\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_CANDIDATE_INFO */
\t\tlen += NLA_HDRLEN;
\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_CANDIDATE_INFO_BSSID */
\t\tlen += (nla_total_size(QDF_MAC_ADDR_SIZE) * num_cand);
\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_CANDIDATE_INFO_RSSI */
\t\tlen += (nla_total_size(sizeof(int32_t)) * num_cand);
\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_CANDIDATE_INFO_FREQ */
\t\tlen += (nla_total_size(sizeof(uint32_t)) * num_cand);
\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_CANDIDATE_INFO_FAIL_REASON */
\t\tlen += (nla_total_size(sizeof(uint32_t)) * num_cand);
\t}""",
                """static uint32_t
hdd_get_roam_rt_stats_event_len(struct mlme_roam_debug_info *roam_stats)
{
\tuint32_t len = 0;
\tuint16_t i = 0, num_cand = 0, num_chan = 0, num_ap;

\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_TRIGGER_REASON  */
\tif (roam_stats->trigger.present)
\t\tlen += nla_total_size(sizeof(uint32_t));

\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_INVOKE_FAIL_REASON */
\tif (roam_stats->roam_event_param.roam_invoke_fail_reason)
\t\tlen += nla_total_size(sizeof(uint32_t));

\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_ROAM_SCAN_STATE */
\tif (roam_stats->roam_event_param.roam_scan_state)
\t\tlen += nla_total_size(sizeof(uint8_t));

\tif (roam_stats->scan.present) {
\t\tif (roam_stats->scan.num_chan && !roam_stats->scan.type)
\t\t\tnum_chan = QDF_MIN(
\t\t\t\t(uint16_t)roam_stats->scan.num_chan,
\t\t\t\t(uint16_t)QDF_ARRAY_SIZE(roam_stats->scan.chan_freq));

\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_ROAM_SCAN_FREQ_LIST */
\t\tlen += NLA_HDRLEN + (nla_total_size(sizeof(uint32_t)) * num_chan);

\t\tnum_ap = QDF_MIN((uint16_t)roam_stats->scan.num_ap,
\t\t\t\t (uint16_t)QDF_ARRAY_SIZE(roam_stats->scan.ap));
\t\tif (roam_stats->result.present &&
\t\t    roam_stats->result.fail_reason) {
\t\t\tnum_cand++;
\t\t} else if (roam_stats->trigger.present) {
\t\t\tfor (i = 0; i < num_ap; i++) {
\t\t\t\tif (roam_stats->scan.ap[i].type == 2)
\t\t\t\t\tnum_cand++;
\t\t\t}
\t\t}
\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_CANDIDATE_INFO */
\t\tlen += NLA_HDRLEN + (NLA_HDRLEN * num_cand);
\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_CANDIDATE_INFO_BSSID */
\t\tlen += (nla_total_size(QDF_MAC_ADDR_SIZE) * num_cand);
\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_CANDIDATE_INFO_RSSI */
\t\tlen += (nla_total_size(sizeof(int32_t)) * num_cand);
\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_CANDIDATE_INFO_FREQ */
\t\tlen += (nla_total_size(sizeof(uint32_t)) * num_cand);
\t\t/* QCA_WLAN_VENDOR_ATTR_ROAM_EVENTS_CANDIDATE_INFO_FAIL_REASON */
\t\tlen += (nla_total_size(sizeof(uint32_t)) * num_cand);
\t}""",
            ),
            # 1H (part 2): roam_rt_stats_fill_scan_freq & cand_info
            (
                """static void
roam_rt_stats_fill_scan_freq(struct sk_buff *vendor_event,
\t\t\t     struct mlme_roam_debug_info *roam_stats)
{
\tstruct nlattr *nl_attr;
\tuint8_t i;

\tnl_attr = nla_nest_start(vendor_event, ROAM_SCAN_FREQ_LIST);
\tif (!nl_attr) {
\t\thdd_err("nla nest start fail");
\t\tkfree_skb(vendor_event);
\t\treturn;
\t}
\tif (roam_stats->scan.num_chan && !roam_stats->scan.type) {
\t\tfor (i = 0; i < roam_stats->scan.num_chan; i++) {
\t\t\tif (nla_put_u32(vendor_event, i,
\t\t\t\t\troam_stats->scan.chan_freq[i])) {
\t\t\t\thdd_err("failed to put freq at index %d", i);
\t\t\t\tkfree_skb(vendor_event);
\t\t\t\treturn;
\t\t\t}
\t\t}
\t}
\tnla_nest_end(vendor_event, nl_attr);
}

/**
 * roam_rt_stats_fill_cand_info() - Fill the roamed/failed AP info from the
 * roam stats event.
 * @vendor_event: pointer to sk_buff structure
 * @roam_stats:   pointer to mlme_roam_debug_info structure
 *
 * Return: none
 */
static void
roam_rt_stats_fill_cand_info(struct sk_buff *vendor_event,
\t\t\t     struct mlme_roam_debug_info *roam_stats)
{
\tstruct nlattr *nl_attr, *nl_array;
\tstruct roam_ap cand_ap = {0};
\tuint8_t i, num_cand = 0;

\tif (roam_stats->result.present && roam_stats->result.fail_reason) {
\t\tnum_cand++;
\t\tfor (i = 0; i < roam_stats->scan.num_ap; i++) {
\t\t\tif (roam_stats->scan.ap[i].type == 0 &&
\t\t\t    qdf_is_macaddr_equal(&roam_stats->result.fail_bssid,
\t\t\t\t\t\t &roam_stats->
\t\t\t\t\t\t scan.ap[i].bssid)) {
\t\t\t\tqdf_copy_macaddr(&cand_ap.bssid,
\t\t\t\t\t\t &roam_stats->scan.ap[i].bssid);
\t\t\t\tcand_ap.rssi = roam_stats->scan.ap[i].rssi;
\t\t\t\tcand_ap.freq = roam_stats->scan.ap[i].freq;
\t\t\t}
\t\t}
\t} else if (roam_stats->trigger.present) {
\t\tfor (i = 0; i < roam_stats->scan.num_ap; i++) {
\t\t\tif (roam_stats->scan.ap[i].type == 2) {
\t\t\t\tnum_cand++;
\t\t\t\tqdf_copy_macaddr(&cand_ap.bssid,
\t\t\t\t\t\t &roam_stats->scan.ap[i].bssid);
\t\t\t\tcand_ap.rssi = roam_stats->scan.ap[i].rssi;
\t\t\t\tcand_ap.freq = roam_stats->scan.ap[i].freq;
\t\t\t}
\t\t}
\t}

\tnl_array = nla_nest_start(vendor_event, ROAM_EVENTS_CANDIDATE);
\tif (!nl_array) {
\t\thdd_err("nl array nest start fail");
\t\tkfree_skb(vendor_event);
\t\treturn;
\t}
\tfor (i = 0; i < num_cand; i++) {
\t\tnl_attr = nla_nest_start(vendor_event, i);
\t\tif (!nl_attr) {
\t\t\thdd_err("nl attr nest start fail");
\t\t\tkfree_skb(vendor_event);
\t\t\treturn;
\t\t}
\t\tif (nla_put(vendor_event, CANDIDATE_BSSID,
\t\t\t    sizeof(cand_ap.bssid), cand_ap.bssid.bytes)) {
\t\t\thdd_err("%s put fail",
\t\t\t\t"ROAM_EVENTS_CANDIDATE_INFO_BSSID");
\t\t\tkfree_skb(vendor_event);
\t\t\treturn;
\t\t}
\t\tif (nla_put_s32(vendor_event, CANDIDATE_RSSI, cand_ap.rssi)) {
\t\t\thdd_err("%s put fail",
\t\t\t\t"ROAM_EVENTS_CANDIDATE_INFO_RSSI");
\t\t\tkfree_skb(vendor_event);
\t\t\treturn;
\t\t}
\t\tif (nla_put_u32(vendor_event, CANDIDATE_FREQ, cand_ap.freq)) {
\t\t\thdd_err("%s put fail",
\t\t\t\t"ROAM_EVENTS_CANDIDATE_INFO_FREQ");
\t\t\tkfree_skb(vendor_event);
\t\t\treturn;
\t\t}
\t\tif (roam_stats->result.present &&
\t\t    roam_stats->result.fail_reason) {
\t\t\tif (nla_put_u32(vendor_event, ROAM_FAIL_REASON,
\t\t\t\t\troam_stats->result.fail_reason)) {
\t\t\t\thdd_err("%s put fail",
\t\t\t\t\t"ROAM_EVENTS_CANDIDATE_FAIL_REASON");
\t\t\t\tkfree_skb(vendor_event);
\t\t\t\treturn;
\t\t\t}
\t\t}
\t\tnla_nest_end(vendor_event, nl_attr);
\t}
\tnla_nest_end(vendor_event, nl_array);
}""",
                """static int
roam_rt_stats_fill_scan_freq(struct sk_buff *vendor_event,
\t\t\t     struct mlme_roam_debug_info *roam_stats)
{
\tstruct nlattr *nl_attr;
\tuint16_t i, num_chan;

\tnl_attr = nla_nest_start(vendor_event, ROAM_SCAN_FREQ_LIST);
\tif (!nl_attr) {
\t\thdd_err("nla nest start fail");
\t\treturn -EINVAL;
\t}
\tif (roam_stats->scan.num_chan && !roam_stats->scan.type) {
\t\tnum_chan = QDF_MIN(
\t\t\t(uint16_t)roam_stats->scan.num_chan,
\t\t\t(uint16_t)QDF_ARRAY_SIZE(roam_stats->scan.chan_freq));
\t\tfor (i = 0; i < num_chan; i++) {
\t\t\tif (nla_put_u32(vendor_event, i,
\t\t\t\t\troam_stats->scan.chan_freq[i])) {
\t\t\t\thdd_err("failed to put freq at index %u", i);
\t\t\t\treturn -EINVAL;
\t\t\t}
\t\t}
\t}
\tnla_nest_end(vendor_event, nl_attr);
\treturn 0;
}

/**
 * roam_rt_stats_fill_cand_info() - Fill the roamed/failed AP info from the
 * roam stats event.
 * @vendor_event: pointer to sk_buff structure
 * @roam_stats:   pointer to mlme_roam_debug_info structure
 *
 * Return: 0 on success, negative errno on failure
 */
static int
roam_rt_stats_fill_cand_info(struct sk_buff *vendor_event,
\t\t\t     struct mlme_roam_debug_info *roam_stats)
{
\tstruct nlattr *nl_attr, *nl_array;
\tstruct roam_ap cand_ap = {0};
\tuint16_t i, num_cand = 0, num_ap;

\tnum_ap = QDF_MIN((uint16_t)roam_stats->scan.num_ap,
\t\t\t (uint16_t)QDF_ARRAY_SIZE(roam_stats->scan.ap));

\tif (roam_stats->result.present && roam_stats->result.fail_reason) {
\t\tnum_cand++;
\t\tfor (i = 0; i < num_ap; i++) {
\t\t\tif (roam_stats->scan.ap[i].type == 0 &&
\t\t\t    qdf_is_macaddr_equal(&roam_stats->result.fail_bssid,
\t\t\t\t\t\t &roam_stats->
\t\t\t\t\t\t scan.ap[i].bssid)) {
\t\t\t\tqdf_copy_macaddr(&cand_ap.bssid,
\t\t\t\t\t\t &roam_stats->scan.ap[i].bssid);
\t\t\t\tcand_ap.rssi = roam_stats->scan.ap[i].rssi;
\t\t\t\tcand_ap.freq = roam_stats->scan.ap[i].freq;
\t\t\t}
\t\t}
\t} else if (roam_stats->trigger.present) {
\t\tfor (i = 0; i < num_ap; i++) {
\t\t\tif (roam_stats->scan.ap[i].type == 2) {
\t\t\t\tnum_cand++;
\t\t\t\tqdf_copy_macaddr(&cand_ap.bssid,
\t\t\t\t\t\t &roam_stats->scan.ap[i].bssid);
\t\t\t\tcand_ap.rssi = roam_stats->scan.ap[i].rssi;
\t\t\t\tcand_ap.freq = roam_stats->scan.ap[i].freq;
\t\t\t}
\t\t}
\t}

\tnl_array = nla_nest_start(vendor_event, ROAM_EVENTS_CANDIDATE);
\tif (!nl_array) {
\t\thdd_err("nl array nest start fail");
\t\treturn -EINVAL;
\t}
\tfor (i = 0; i < num_cand; i++) {
\t\tnl_attr = nla_nest_start(vendor_event, i);
\t\tif (!nl_attr) {
\t\t\thdd_err("nl attr nest start fail");
\t\t\treturn -EINVAL;
\t\t}
\t\tif (nla_put(vendor_event, CANDIDATE_BSSID,
\t\t\t    sizeof(cand_ap.bssid), cand_ap.bssid.bytes)) {
\t\t\thdd_err("%s put fail",
\t\t\t\t"ROAM_EVENTS_CANDIDATE_INFO_BSSID");
\t\t\treturn -EINVAL;
\t\t}
\t\tif (nla_put_s32(vendor_event, CANDIDATE_RSSI, cand_ap.rssi)) {
\t\t\thdd_err("%s put fail",
\t\t\t\t"ROAM_EVENTS_CANDIDATE_INFO_RSSI");
\t\t\treturn -EINVAL;
\t\t}
\t\tif (nla_put_u32(vendor_event, CANDIDATE_FREQ, cand_ap.freq)) {
\t\t\thdd_err("%s put fail",
\t\t\t\t"ROAM_EVENTS_CANDIDATE_INFO_FREQ");
\t\t\treturn -EINVAL;
\t\t}
\t\tif (roam_stats->result.present &&
\t\t    roam_stats->result.fail_reason) {
\t\t\tif (nla_put_u32(vendor_event, ROAM_FAIL_REASON,
\t\t\t\t\troam_stats->result.fail_reason)) {
\t\t\t\thdd_err("%s put fail",
\t\t\t\t\t"ROAM_EVENTS_CANDIDATE_FAIL_REASON");
\t\t\t\treturn -EINVAL;
\t\t\t}
\t\t}
\t\tnla_nest_end(vendor_event, nl_attr);
\t}
\tnla_nest_end(vendor_event, nl_array);
\treturn 0;
}""",
            ),
            # 1H (part 3): check return of fill helpers
            (
                """\tif (roam_stats->scan.present && roam_stats->trigger.present) {
\t\troam_rt_stats_fill_scan_freq(vendor_event, roam_stats);
\t\troam_rt_stats_fill_cand_info(vendor_event, roam_stats);
\t}""",
                """\tif (roam_stats->scan.present && roam_stats->trigger.present) {
\t\tif (roam_rt_stats_fill_scan_freq(vendor_event, roam_stats) ||
\t\t    roam_rt_stats_fill_cand_info(vendor_event, roam_stats)) {
\t\t\tkfree_skb(vendor_event);
\t\t\treturn;
\t\t}
\t}""",
            ),
            # 1I (part 1): hdd_get_max_rate_vht MCS OOB
            (
                """\t\t} else {
\t\t\thdd_err("invalid vht_max_mcs");
\t\t\t/* report real mcs idx */
\t\t\tmcsidx = stats->tx_rate.mcs;
\t\t}

\t\tif (!report_max) {
\t\t\tfor (i = 0; i <= mcsidx; i++) {
\t\t\t\tif (rssi <= rssi_mcs_tbl[mode][i]) {
\t\t\t\t\tmcsidx = i;
\t\t\t\t\tbreak;
\t\t\t\t}
\t\t\t}
\t\t\tif (mcsidx < stats->tx_rate.mcs)
\t\t\t\tmcsidx = stats->tx_rate.mcs;
\t\t}

\t\tif (rate_flags & TX_RATE_VHT80)""",
                """\t\t} else {
\t\t\thdd_err("invalid vht_max_mcs");
\t\t\t/* report real mcs idx */
\t\t\tmcsidx = stats->tx_rate.mcs;
\t\t}

\t\tif (mcsidx >= QDF_ARRAY_SIZE(supported_vht_mcs_rate_nss1))
\t\t\tmcsidx = QDF_ARRAY_SIZE(supported_vht_mcs_rate_nss1) - 1;

\t\tif (!report_max) {
\t\t\tfor (i = 0; i <= mcsidx; i++) {
\t\t\t\tif (rssi <= rssi_mcs_tbl[mode][i]) {
\t\t\t\t\tmcsidx = i;
\t\t\t\t\tbreak;
\t\t\t\t}
\t\t\t}
\t\t\tif (mcsidx < stats->tx_rate.mcs &&
\t\t\t    stats->tx_rate.mcs <
\t\t\t    QDF_ARRAY_SIZE(supported_vht_mcs_rate_nss1))
\t\t\t\tmcsidx = stats->tx_rate.mcs;
\t\t}

\t\tif (rate_flags & TX_RATE_VHT80)""",
            ),
            # 1I (part 2): hdd_get_rate_flags_ht MCS OOB
            (
                """\tmcs_rate = (struct index_data_rate_type *)
\t\t((nss == 1) ? &supported_mcs_rate_nss1 :
\t\t &supported_mcs_rate_nss2);

\tif (rate == mcs_rate[mcs].supported_rate[0]) {""",
                """\tif (mcs >= QDF_ARRAY_SIZE(supported_mcs_rate_nss1)) {
\t\thdd_err("invalid params rate %d nss %d mcs %d",
\t\t\trate, nss, mcs);
\t\treturn 0;
\t}

\tmcs_rate = (struct index_data_rate_type *)
\t\t((nss == 1) ? &supported_mcs_rate_nss1 :
\t\t &supported_mcs_rate_nss2);

\tif (rate == mcs_rate[mcs].supported_rate[0]) {""",
            ),
            # 1I (part 3): hdd_get_rate_flags_vht MCS OOB
            (
                """\tmcs_rate = (struct index_vht_data_rate_type *)
\t\t((nss == 1) ?
\t\t &supported_vht_mcs_rate_nss1 :
\t\t &supported_vht_mcs_rate_nss2);

\tif (rate == mcs_rate[mcs].supported_VHT80_rate[0]) {""",
                """\tif (mcs >= QDF_ARRAY_SIZE(supported_vht_mcs_rate_nss1)) {
\t\thdd_err("invalid params rate %d nss %d mcs %d",
\t\t\trate, nss, mcs);
\t\treturn 0;
\t}

\tmcs_rate = (struct index_vht_data_rate_type *)
\t\t((nss == 1) ?
\t\t &supported_vht_mcs_rate_nss1 :
\t\t &supported_vht_mcs_rate_nss2);

\tif (rate == mcs_rate[mcs].supported_VHT80_rate[0]) {""",
            ),
            # 1J: wlan_hdd_get_station_remote raw adapter->vdev
            (
                """\tstruct hdd_adapter *adapter = WLAN_HDD_GET_PRIV_PTR(dev);
\tstruct hdd_context *hddctx = wiphy_priv(wiphy);
\tstruct hdd_station_info *stainfo = NULL;
\tstruct stats_event *stats;
\tstruct hdd_fw_txrx_stats txrx_stats;
\tint i, status;

\tstatus = wlan_hdd_validate_context(hddctx);
\tif (status != 0)
\t\treturn status;

\thdd_debug("Peer "QDF_MAC_ADDR_FMT, QDF_MAC_ADDR_REF(mac));

\tstainfo = hdd_get_sta_info_by_mac(&adapter->sta_info_list, mac,
\t\t\t\t\t  STA_INFO_WLAN_HDD_GET_STATION_REMOTE);
\tif (!stainfo) {
\t\thdd_err("peer "QDF_MAC_ADDR_FMT" not found",
\t\t\tQDF_MAC_ADDR_REF(mac));
\t\treturn -EINVAL;
\t}

\tstats = wlan_cfg80211_mc_cp_stats_get_peer_stats(adapter->vdev,
\t\t\t\t\t\t\t mac, &status);
\tif (status || !stats) {""",
                """\tstruct hdd_adapter *adapter = WLAN_HDD_GET_PRIV_PTR(dev);
\tstruct hdd_context *hddctx = wiphy_priv(wiphy);
\tstruct hdd_station_info *stainfo = NULL;
\tstruct stats_event *stats;
\tstruct hdd_fw_txrx_stats txrx_stats;
\tstruct wlan_objmgr_vdev *vdev;
\tint i, status;

\tstatus = wlan_hdd_validate_context(hddctx);
\tif (status != 0)
\t\treturn status;

\thdd_debug("Peer "QDF_MAC_ADDR_FMT, QDF_MAC_ADDR_REF(mac));

\tstainfo = hdd_get_sta_info_by_mac(&adapter->sta_info_list, mac,
\t\t\t\t\t  STA_INFO_WLAN_HDD_GET_STATION_REMOTE);
\tif (!stainfo) {
\t\thdd_err("peer "QDF_MAC_ADDR_FMT" not found",
\t\t\tQDF_MAC_ADDR_REF(mac));
\t\treturn -EINVAL;
\t}

\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (!vdev) {
\t\thdd_put_sta_info_ref(&adapter->sta_info_list, &stainfo, true,
\t\t\t\t     STA_INFO_WLAN_HDD_GET_STATION_REMOTE);
\t\treturn -EINVAL;
\t}

\tstats = wlan_cfg80211_mc_cp_stats_get_peer_stats(vdev, mac, &status);
\thdd_objmgr_put_vdev(vdev);
\tif (status || !stats) {""",
            ),
            # 1K: hdd_report_max_rate uninit vht_mcs_map
            (
                """\tuint16_t max_rate = 0;
\tuint32_t vht_mcs_map;
\tbool is_vht20_mcs9 = false;""",
                """\tuint16_t max_rate = 0;
\tuint32_t vht_mcs_map = 0;
\tbool is_vht20_mcs9 = false;""",
            ),
            # 1L: _wlan_hdd_cfg80211_get_station QMI resume/suspend balance
            (
                """\tint errno;
\tQDF_STATUS status;

\terrno = wlan_hdd_validate_context(hdd_ctx);
\tif (errno)
\t\treturn errno;

\tstatus = wlan_hdd_stats_request_needed(adapter);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tif (status == QDF_STATUS_E_ALREADY)
\t\t\tget_station_fw_request_needed = false;
\t\telse
\t\t\treturn -EINVAL;
\t}

\tif (get_station_fw_request_needed) {
\t\terrno = wlan_hdd_qmi_get_sync_resume();
\t\tif (errno) {
\t\t\thdd_err("qmi sync resume failed: %d", errno);
\t\t\treturn errno;
\t\t}
\t}

\terrno = __wlan_hdd_cfg80211_get_station(wiphy, dev, mac, sinfo);

\tif (get_station_fw_request_needed)
\t\twlan_hdd_qmi_put_suspend();

\tget_station_fw_request_needed = true;""",
                """\tint errno;
\tQDF_STATUS status;
\tbool qmi_resumed = false;

\terrno = wlan_hdd_validate_context(hdd_ctx);
\tif (errno)
\t\treturn errno;

\tstatus = wlan_hdd_stats_request_needed(adapter);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tif (status == QDF_STATUS_E_ALREADY)
\t\t\tget_station_fw_request_needed = false;
\t\telse
\t\t\treturn -EINVAL;
\t} else {
\t\tget_station_fw_request_needed = true;
\t}

\tif (get_station_fw_request_needed) {
\t\terrno = wlan_hdd_qmi_get_sync_resume();
\t\tif (errno) {
\t\t\thdd_err("qmi sync resume failed: %d", errno);
\t\t\treturn errno;
\t\t}
\t\tqmi_resumed = true;
\t}

\terrno = __wlan_hdd_cfg80211_get_station(wiphy, dev, mac, sinfo);

\tif (qmi_resumed)
\t\twlan_hdd_qmi_put_suspend();

\tget_station_fw_request_needed = true;""",
            ),
            # 1M (part 1): wlan_hdd_get_rcpi
            (
                """\thdd_enter();

\t/* initialize the rcpi value to zero, useful in error cases */
\t*rcpi_value = 0;""",
                """\thdd_enter();

\tif (!rcpi_value)
\t\treturn -EINVAL;

\t/* initialize the rcpi value to zero, useful in error cases */
\t*rcpi_value = 0;""",
            ),
            # 1M (part 2): wlan_hdd_get_rssi NULL check
            (
                """\tstruct stats_event *rssi_info;
\tstruct wlan_objmgr_vdev *vdev;

\tif (!adapter) {
\t\thdd_err("Invalid context, adapter");
\t\treturn QDF_STATUS_E_FAULT;
\t}""",
                """\tstruct stats_event *rssi_info;
\tstruct wlan_objmgr_vdev *vdev;

\tif (!adapter || !rssi_value) {
\t\thdd_err("Invalid context, adapter");
\t\treturn QDF_STATUS_E_FAULT;
\t}""",
            ),
            # 1M (part 3): wlan_hdd_get_rssi NULL peer_stats
            (
                """\thdd_objmgr_put_vdev(vdev);
\tif (ret || !rssi_info) {
\t\twlan_cfg80211_mc_cp_stats_free_stats_event(rssi_info);
\t\treturn ret;
\t}""",
                """\thdd_objmgr_put_vdev(vdev);
\tif (ret || !rssi_info || !rssi_info->peer_stats) {
\t\twlan_cfg80211_mc_cp_stats_free_stats_event(rssi_info);
\t\treturn QDF_STATUS_E_FAULT;
\t}""",
            ),
            # 1M (part 4): wlan_hdd_get_station_stats
            (
                """\tstats = wlan_cfg80211_mc_cp_stats_get_station_stats(vdev, &ret);
\tif (ret || !stats) {
\t\twlan_cfg80211_mc_cp_stats_free_stats_event(stats);
\t\tgoto out;
\t}""",
                """\tstats = wlan_cfg80211_mc_cp_stats_get_station_stats(vdev, &ret);
\tif (ret || !stats) {
\t\twlan_cfg80211_mc_cp_stats_free_stats_event(stats);
\t\tif (!ret)
\t\t\tret = -EINVAL;
\t\tgoto out;
\t}""",
            ),
            # 1M (part 5): wlan_hdd_get_big_data_station_stats
            (
                """\tbig_data_stats = wlan_cfg80211_mc_cp_get_big_data_stats(vdev,
\t\t\t\t\t\t\t\t&ret);
\tif (ret || !big_data_stats)
\t\tgoto out;""",
                """\tbig_data_stats = wlan_cfg80211_mc_cp_get_big_data_stats(vdev,
\t\t\t\t\t\t\t\t&ret);
\tif (ret || !big_data_stats) {
\t\tif (!ret)
\t\t\tret = -EINVAL;
\t\tgoto out;
\t}""",
            ),
            # 1N: wlan_hdd_display_txrx_stats adapter UAF
            (
                """\t\t/* dev_put has to be done here */
\t\thdd_adapter_dev_put_debug(adapter, dbgid);

\t\thdd_debug("TX - called %u, dropped %u orphan %u",
\t\t\t  stats->tx_called, stats->tx_dropped,
\t\t\t  stats->tx_orphaned);

\t\tfor (i = 0; i < NUM_CPUS; i++) {
\t\t\tif (stats->rx_packets[i] == 0)
\t\t\t\tcontinue;
\t\t\thdd_debug("Rx CPU[%d]: packets %u, dropped %u, delivered %u, refused %u",
\t\t\t\t  i, stats->rx_packets[i], stats->rx_dropped[i],
\t\t\t\t  stats->rx_delivered[i], stats->rx_refused[i]);
\t\t}
\t\thdd_debug("RX - packets %u, dropped %u, unsolict_arp_n_mcast_drp %u, delivered %u, refused %u GRO - agg %u drop %u non-agg %u flush_skip %u low_tput_flush %u disabled(conc %u low-tput %u)",
\t\t\t  total_rx_pkt, total_rx_dropped,
\t\t\t  qdf_atomic_read(&stats->rx_usolict_arp_n_mcast_drp),
\t\t\t  total_rx_delv,
\t\t\t  total_rx_refused, stats->rx_aggregated,
\t\t\t  stats->rx_gro_dropped, stats->rx_non_aggregated,
\t\t\t  stats->rx_gro_flush_skip,
\t\t\t  stats->rx_gro_low_tput_flush,
\t\t\t  qdf_atomic_read(&ctx->disable_rx_ol_in_concurrency),
\t\t\t  qdf_atomic_read(&ctx->disable_rx_ol_in_low_tput));
\t}""",
                """\t\thdd_debug("TX - called %u, dropped %u orphan %u",
\t\t\t  stats->tx_called, stats->tx_dropped,
\t\t\t  stats->tx_orphaned);

\t\tfor (i = 0; i < NUM_CPUS; i++) {
\t\t\tif (stats->rx_packets[i] == 0)
\t\t\t\tcontinue;
\t\t\thdd_debug("Rx CPU[%d]: packets %u, dropped %u, delivered %u, refused %u",
\t\t\t\t  i, stats->rx_packets[i], stats->rx_dropped[i],
\t\t\t\t  stats->rx_delivered[i], stats->rx_refused[i]);
\t\t}
\t\thdd_debug("RX - packets %u, dropped %u, unsolict_arp_n_mcast_drp %u, delivered %u, refused %u GRO - agg %u drop %u non-agg %u flush_skip %u low_tput_flush %u disabled(conc %u low-tput %u)",
\t\t\t  total_rx_pkt, total_rx_dropped,
\t\t\t  qdf_atomic_read(&stats->rx_usolict_arp_n_mcast_drp),
\t\t\t  total_rx_delv,
\t\t\t  total_rx_refused, stats->rx_aggregated,
\t\t\t  stats->rx_gro_dropped, stats->rx_non_aggregated,
\t\t\t  stats->rx_gro_flush_skip,
\t\t\t  stats->rx_gro_low_tput_flush,
\t\t\t  qdf_atomic_read(&ctx->disable_rx_ol_in_concurrency),
\t\t\t  qdf_atomic_read(&ctx->disable_rx_ol_in_low_tput));

\t\t/* dev_put has to be done after reading adapter stats */
\t\thdd_adapter_dev_put_debug(adapter, dbgid);
\t}""",
            ),
            # 1O: hdd_lost_link_cp_stats_info_cb NULL ev check
            (
                """\tif (wlan_hdd_validate_context(hdd_ctx))
\t\treturn;

\tfor (i = 0; i < ev->num_summary_stats; i++) {""",
                """\tif (wlan_hdd_validate_context(hdd_ctx))
\t\treturn;

\tif (!ev || !ev->vdev_summary_stats)
\t\treturn;

\tfor (i = 0; i < ev->num_summary_stats; i++) {""",
            ),
        ],
    )

    # 2. wlan_hdd_sysfs.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_sysfs.c",
        "COS17_R7_W2_HDD_SYSFS_FIX",
        "wlan_hdd_sysfs.c: fix sysfs buffer underflow/uninit read and version interface stack overflow",
        [
            (
                """int
hdd_sysfs_validate_and_copy_buf(char *dest_buf, size_t dest_buf_size,
\t\t\t\tchar const *source_buf, size_t source_buf_size)
{
\tif (source_buf_size > (dest_buf_size - 1)) {
\t\thdd_err_rl("Command length is larger than %zu bytes",
\t\t\t   dest_buf_size);
\t\treturn -EINVAL;
\t}

\t/* sysfs already provides kernel space buffer so copy from user
\t * is not needed. Doing this extra copy operation just to ensure
\t * the local buf is properly null-terminated.
\t */
\tstrlcpy(dest_buf, source_buf, dest_buf_size);
\t/* default 'echo' cmd takes new line character to here */
\tif (dest_buf[source_buf_size - 1] == '\\n')
\t\tdest_buf[source_buf_size - 1] = '\\0';

\treturn 0;
}""",
                """/* COS17_R7_W2_HDD_SYSFS_FIX */
int
hdd_sysfs_validate_and_copy_buf(char *dest_buf, size_t dest_buf_size,
\t\t\t\tchar const *source_buf, size_t source_buf_size)
{
\tif (!dest_buf || !source_buf || !dest_buf_size || !source_buf_size)
\t\treturn -EINVAL;

\tif (source_buf_size > (dest_buf_size - 1)) {
\t\thdd_err_rl("Command length is larger than %zu bytes",
\t\t\t   dest_buf_size);
\t\treturn -EINVAL;
\t}

\t/* sysfs already provides kernel space buffer so copy from user
\t * is not needed. Doing this extra copy operation just to ensure
\t * the local buf is properly null-terminated.
\t */
\tqdf_mem_copy(dest_buf, source_buf, source_buf_size);
\tdest_buf[source_buf_size] = '\\0';
\t/* default 'echo' cmd takes new line character to here */
\tif (dest_buf[source_buf_size - 1] == '\\n')
\t\tdest_buf[source_buf_size - 1] = '\\0';

\treturn 0;
}""",
            ),
            (
                """\tint error = 0;
\tuint32_t psoc_id;
\tchar buf[MAX_PSOC_ID_SIZE];""",
                """\tint error = 0;
\tuint32_t psoc_id;
\tchar buf[12];""",
            ),
            (
                """\tpsoc_id = wlan_psoc_get_nif_phy_version(psoc);
\tscnprintf(buf, PAGE_SIZE, "%d", psoc_id);""",
                """\tpsoc_id = wlan_psoc_get_nif_phy_version(psoc);
\tscnprintf(buf, sizeof(buf), "%u", psoc_id);""",
            ),
        ],
    )

    # 3. wlan_hdd_sysfs_pktlog.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_sysfs_pktlog.c",
        "COS17_R7_W2_SYSFS_PKTLOG_FIX",
        "wlan_hdd_sysfs_pktlog.c: stop resetting sptr before val2 and propagate error return",
        [
            (
                """\tsptr = buf_local;
\t/* Get val2 */
\ttoken = strsep(&sptr, " ");
\tif (!token)
\t\treturn -EINVAL;
\tif (kstrtou32(token, 0, &val2))
\t\treturn -EINVAL;

\tret = hdd_process_pktlog_command(hdd_ctx, val1, val2);

\thdd_exit();
\treturn count;""",
                """\t/* COS17_R7_W2_SYSFS_PKTLOG_FIX */
\t/* Get val2 */
\ttoken = strsep(&sptr, " ");
\tif (!token)
\t\treturn -EINVAL;
\tif (kstrtou32(token, 0, &val2))
\t\treturn -EINVAL;

\tret = hdd_process_pktlog_command(hdd_ctx, val1, val2);

\thdd_exit();
\treturn ret ? ret : count;""",
            ),
        ],
    )

    # 4. wlan_hdd_sysfs_policy_mgr.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_sysfs_policy_mgr.c",
        "COS17_R7_W2_SYSFS_PM_FIX",
        "wlan_hdd_sysfs_policy_mgr.c: index conn_info[i] cleanly instead of skipped conn_info++",
        [
            (
                """\tconn_info = policy_mgr_get_conn_info(&len);
\tpr_info("+--------------------------+\\n");
\tfor (i = 0; i < len; i++) {
\t\tif (!conn_info->in_use)
\t\t\tcontinue;

\t\tpr_info("|table_index[%d]\\t\\t\\n", i);
\t\tpr_info("|\\t|vdev_id - %-10d|\\n", conn_info->vdev_id);
\t\tpr_info("|\\t|freq    - %-10d|\\n", conn_info->freq);
\t\tpr_info("|\\t|bw      - %-10d|\\n", conn_info->bw);
\t\tpr_info("|\\t|mode    - %-10d|\\n", conn_info->mode);
\t\tpr_info("|\\t|mac_id  - %-10d|\\n", conn_info->mac);
\t\tpr_info("|\\t|in_use  - %-10d|\\n", conn_info->in_use);
\t\tpr_info("+--------------------------+\\n");
\t\tconn_info++;
\t}""",
                """\t/* COS17_R7_W2_SYSFS_PM_FIX */
\tconn_info = policy_mgr_get_conn_info(&len);
\tif (!conn_info)
\t\treturn -EINVAL;
\tpr_info("+--------------------------+\\n");
\tfor (i = 0; i < len; i++) {
\t\tif (!conn_info[i].in_use)
\t\t\tcontinue;

\t\tpr_info("|table_index[%d]\\t\\t\\n", i);
\t\tpr_info("|\\t|vdev_id - %-10d|\\n", conn_info[i].vdev_id);
\t\tpr_info("|\\t|freq    - %-10d|\\n", conn_info[i].freq);
\t\tpr_info("|\\t|bw      - %-10d|\\n", conn_info[i].bw);
\t\tpr_info("|\\t|mode    - %-10d|\\n", conn_info[i].mode);
\t\tpr_info("|\\t|mac_id  - %-10d|\\n", conn_info[i].mac);
\t\tpr_info("|\\t|in_use  - %-10d|\\n", conn_info[i].in_use);
\t\tpr_info("+--------------------------+\\n");
\t}""",
            ),
        ],
    )

    # 5. wlan_hdd_sysfs_reassoc.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_sysfs_reassoc.c",
        "COS17_R7_W2_SYSFS_REASSOC_FIX",
        "wlan_hdd_sysfs_reassoc.c: zero-init mod_fields and validate STA mode/mac_handle/SME return",
        [
            (
                """\tstruct hdd_adapter *adapter = netdev_priv(net_dev);
\ttCsrRoamModifyProfileFields mod_fields;
\tuint32_t roam_id = INVALID_ROAM_ID;""",
                """\t/* COS17_R7_W2_SYSFS_REASSOC_FIX */
\tstruct hdd_adapter *adapter = netdev_priv(net_dev);
\ttCsrRoamModifyProfileFields mod_fields = {0};
\tuint32_t roam_id = INVALID_ROAM_ID;""",
            ),
            (
                """\tif (!wlan_hdd_validate_modules_state(hdd_ctx))
\t\treturn -EINVAL;

\tmac_handle = hdd_ctx->mac_handle;
\toperating_ch = wlan_reg_freq_to_chan(hdd_ctx->pdev,
\t\t\t\tadapter->session.station.conn_info.chan_freq);

\thdd_debug("reassoc: net_devname %s", net_dev->name);

\tsme_get_modify_profile_fields(mac_handle, adapter->vdev_id,
\t\t\t\t      &mod_fields);""",
                """\tif (!wlan_hdd_validate_modules_state(hdd_ctx))
\t\treturn -EINVAL;

\tif (adapter->device_mode != QDF_STA_MODE &&
\t    adapter->device_mode != QDF_P2P_CLIENT_MODE)
\t\treturn -EINVAL;

\tmac_handle = hdd_ctx->mac_handle;
\tif (!mac_handle)
\t\treturn -EINVAL;
\toperating_ch = wlan_reg_freq_to_chan(hdd_ctx->pdev,
\t\t\t\tadapter->session.station.conn_info.chan_freq);

\thdd_debug("reassoc: net_devname %s", net_dev->name);

\tif (QDF_IS_STATUS_ERROR(sme_get_modify_profile_fields(mac_handle,
\t\t\t\t\t\t\t      adapter->vdev_id,
\t\t\t\t\t\t\t      &mod_fields)))
\t\treturn -EINVAL;""",
            ),
        ],
    )

    # 6. wlan_hdd_sysfs_tdls_peers.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_sysfs_tdls_peers.c",
        "COS17_R7_W2_SYSFS_TDLS_PEERS_FIX",
        "wlan_hdd_sysfs_tdls_peers.c: guard negative tdls_get_all_peers return against buf underflow",
        [
            (
                """\tret_val += wlan_cfg80211_tdls_get_all_peers(vdev, buf + ret_val,
\t\t\t\t\t\t    PAGE_SIZE - ret_val);
\thdd_objmgr_put_vdev(vdev);

exit:
\tif ((PAGE_SIZE - ret_val) > 0)
\t\tret_val += scnprintf(buf + ret_val, PAGE_SIZE - ret_val, "\\n");

\thdd_exit();
\treturn ret_val;""",
                """\t/* COS17_R7_W2_SYSFS_TDLS_PEERS_FIX */
\t{
\t\tint peer_len;

\t\tpeer_len = wlan_cfg80211_tdls_get_all_peers(vdev, buf + ret_val,
\t\t\t\t\t\t\t    PAGE_SIZE - ret_val);
\t\thdd_objmgr_put_vdev(vdev);
\t\tif (peer_len < 0) {
\t\t\thdd_exit();
\t\t\treturn peer_len;
\t\t}
\t\tret_val += peer_len;
\t}

exit:
\tif (ret_val >= 0 && ret_val < PAGE_SIZE)
\t\tret_val += scnprintf(buf + ret_val, PAGE_SIZE - ret_val, "\\n");

\thdd_exit();
\treturn ret_val;""",
            ),
        ],
    )

    # 7. wlan_hdd_sysfs_thermal_cfg.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_sysfs_thermal_cfg.c",
        "COS17_R7_W2_SYSFS_THERMAL_CFG_FIX",
        "wlan_hdd_sysfs_thermal_cfg.c: zero-init therm_cfg_params, set num_thermal_conf, return errno",
        [
            (
                """\tstruct thermal_mitigation_params therm_cfg_params;
\tstruct wlan_fwol_thermal_temp thermal_temp = {0};

\tstatus = ucfg_fwol_get_thermal_temp(hdd_ctx->psoc, &thermal_temp);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err_rl("Failed to get fwol thermal obj");
\t\treturn status;
\t}

\tif (!wlan_hdd_validate_modules_state(hdd_ctx))
\t\treturn -EINVAL;""",
                """\t/* COS17_R7_W2_SYSFS_THERMAL_CFG_FIX */
\tstruct thermal_mitigation_params therm_cfg_params = {0};
\tstruct wlan_fwol_thermal_temp thermal_temp = {0};

\tif (!wlan_hdd_validate_modules_state(hdd_ctx))
\t\treturn -EINVAL;

\tstatus = ucfg_fwol_get_thermal_temp(hdd_ctx->psoc, &thermal_temp);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err_rl("Failed to get fwol thermal obj");
\t\treturn qdf_status_to_os_return(status);
\t}""",
            ),
            (
                """\thdd_thermal_fill_clientid_priority(THERMAL_MONITOR_APPS,
\t\t\t\t\t   thermal_temp.priority_apps,
\t\t\t\t\t   thermal_temp.priority_wpps,
\t\t\t\t\t   &therm_cfg_params);

\tstatus = sme_set_thermal_throttle_cfg(hdd_ctx->mac_handle,
\t\t\t\t\t      &therm_cfg_params);""",
                """\thdd_thermal_fill_clientid_priority(THERMAL_MONITOR_APPS,
\t\t\t\t\t   thermal_temp.priority_apps,
\t\t\t\t\t   thermal_temp.priority_wpps,
\t\t\t\t\t   &therm_cfg_params);
\ttherm_cfg_params.num_thermal_conf = 1;

\tstatus = sme_set_thermal_throttle_cfg(hdd_ctx->mac_handle,
\t\t\t\t\t      &therm_cfg_params);""",
            ),
        ],
    )

    # 8. wlan_hdd_sysfs_unit_test.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_sysfs_unit_test.c",
        "COS17_R7_W2_SYSFS_UNIT_TEST_FIX",
        "wlan_hdd_sysfs_unit_test.c: zero-init apps_args and use unsigned kstrtou32 targets",
        [
            (
                """\tuint32_t apps_args[WMA_MAX_NUM_ARGS];
\tint module_id, args_num, ret, i;""",
                """\t/* COS17_R7_W2_SYSFS_UNIT_TEST_FIX */
\tuint32_t apps_args[WMA_MAX_NUM_ARGS] = {0};
\tuint32_t module_id, args_num, i;
\tint ret;""",
            ),
            (
                """\tif (module_id < WLAN_MODULE_ID_MIN ||
\t    module_id >= WLAN_MODULE_ID_MAX) {
\t\thdd_err_rl("Invalid MODULE ID %d", module_id);
\t\treturn -EINVAL;
\t}
\tif (args_num > WMA_MAX_NUM_ARGS) {
\t\thdd_err_rl("Too many args %d", args_num);
\t\treturn -EINVAL;
\t}

\tfor (i = 0; i < args_num; i++) {
\t\ttoken = strsep(&sptr, " ");
\t\tif (!token) {
\t\t\thdd_err_rl("not enough args(%d), expected args_num:%d",
\t\t\t\t   i, args_num);
\t\t\treturn -EINVAL;
\t\t}""",
                """\tif (module_id >= WLAN_MODULE_ID_MAX) {
\t\thdd_err_rl("Invalid MODULE ID %u", module_id);
\t\treturn -EINVAL;
\t}
\tif (args_num > WMA_MAX_NUM_ARGS) {
\t\thdd_err_rl("Too many args %u", args_num);
\t\treturn -EINVAL;
\t}

\tfor (i = 0; i < args_num; i++) {
\t\ttoken = strsep(&sptr, " ");
\t\tif (!token) {
\t\t\thdd_err_rl("not enough args(%u), expected args_num:%u",
\t\t\t\t   i, args_num);
\t\t\treturn -EINVAL;
\t\t}""",
            ),
        ],
    )

    # 9. wlan_hdd_tdls.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_tdls.c",
        "COS17_R7_W2_HDD_TDLS_FIX",
        "wlan_hdd_tdls.c: validate hdd_ctx before dereferencing hdd_ctx->psoc in tdls_oper",
        [
            (
                """\tif (wlan_hdd_validate_vdev_id(adapter->vdev_id))
\t\treturn -EINVAL;

\tcfg_tdls_get_support_enable(hdd_ctx->psoc, &tdls_support);
\tif (!tdls_support) {
\t\thdd_debug("TDLS Disabled in INI OR not enabled in FW. "
\t\t\t"Cannot process TDLS commands");
\t\treturn -ENOTSUPP;
\t}

\tqdf_mtrace(QDF_MODULE_ID_HDD, QDF_MODULE_ID_HDD,
\t\t   TRACE_CODE_HDD_CFG80211_TDLS_OPER,
\t\t   adapter->vdev_id, oper);

\tif (!peer) {
\t\thdd_err("Invalid arguments");
\t\treturn -EINVAL;
\t}

\tstatus = wlan_hdd_validate_context(hdd_ctx);

\tif (0 != status)
\t\treturn status;""",
                """\t/* COS17_R7_W2_HDD_TDLS_FIX */
\tstatus = wlan_hdd_validate_context(hdd_ctx);
\tif (0 != status)
\t\treturn status;

\tif (wlan_hdd_validate_vdev_id(adapter->vdev_id))
\t\treturn -EINVAL;

\tcfg_tdls_get_support_enable(hdd_ctx->psoc, &tdls_support);
\tif (!tdls_support) {
\t\thdd_debug("TDLS Disabled in INI OR not enabled in FW. "
\t\t\t"Cannot process TDLS commands");
\t\treturn -ENOTSUPP;
\t}

\tqdf_mtrace(QDF_MODULE_ID_HDD, QDF_MODULE_ID_HDD,
\t\t   TRACE_CODE_HDD_CFG80211_TDLS_OPER,
\t\t   adapter->vdev_id, oper);

\tif (!peer) {
\t\thdd_err("Invalid arguments");
\t\treturn -EINVAL;
\t}""",
            ),
        ],
    )

    # 10. wlan_hdd_thermal.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_thermal.c",
        "COS17_R7_W2_HDD_THERMAL_FIX",
        "wlan_hdd_thermal.c: fix SKB UAF/double-free, SKB leaks, and level_info OOB read",
        [
            (
                """\tskb_len = NLMSG_HDRLEN + (get_tt_stats->therm_throt_levels) *
\t\t  (NLA_HDRLEN + (NLA_HDRLEN +
\t\t     sizeof(get_tt_stats->level_info[i].start_temp_level) +
\t\t     NLA_HDRLEN +
\t\t     sizeof(get_tt_stats->level_info[i].end_temp_level) +
\t\t     NLA_HDRLEN +
\t\t     sizeof(get_tt_stats->level_info[i].total_time_ms_lo) +
\t\t     NLA_HDRLEN +
\t\t     sizeof(get_tt_stats->level_info[i].num_entry)));

\tskb = wlan_cfg80211_vendor_cmd_alloc_reply_skb(wiphy,
\t\t\t\t\t\t       skb_len);
\tif (!skb) {
\t\thdd_err_rl("cfg80211_vendor_cmd_alloc_reply_skb failed");
\t\tret = -ENOMEM;
\t\tgoto completed;
\t}

\ttherm_attr = nla_nest_start(skb, QCA_WLAN_VENDOR_ATTR_THERMAL_STATS);
\tif (!therm_attr) {
\t\thdd_err_rl("nla_nest_start failed for attr failed");
\t\tret = -EINVAL;
\t\tgoto completed;
\t}

\tfor (i = 0; i < get_tt_stats->therm_throt_levels; i++) {
\t\ttt_levels = nla_nest_start(skb, i);
\t\tif (!tt_levels) {
\t\t\thdd_err_rl("nla_nest_start failed for thermal level %d",
\t\t\t\t   i);
\t\t\tret = -EINVAL;
\t\t\tgoto completed;
\t\t}

\t\thdd_debug("level %d, Temp Range: %d - %d, Dwell time %d, Counter %d",
\t\t\t  i, get_tt_stats->level_info[i].start_temp_level,
\t\t\t  get_tt_stats->level_info[i].end_temp_level,
\t\t\t  get_tt_stats->level_info[i].total_time_ms_lo,
\t\t\t  get_tt_stats->level_info[i].num_entry);

\t\tif (nla_put_u32(skb, THERMAL_MIN_TEMP,
\t\t\t\tget_tt_stats->level_info[i].start_temp_level) ||
\t\t    nla_put_u32(skb, THERMAL_MAX_TEMP,
\t\t\t\tget_tt_stats->level_info[i].end_temp_level) ||
\t\t    nla_put_u32(skb, THERMAL_DWELL_TIME,
\t\t\t\t(get_tt_stats->level_info[i].total_time_ms_lo)) ||
\t\t    nla_put_u32(skb, THERMAL_LVL_COUNT,
\t\t\t\tget_tt_stats->level_info[i].num_entry)) {
\t\t\thdd_err("nla put failure");
\t\t\tkfree_skb(skb);
\t\t\tret =  -EINVAL;
\t\t\thdd_ctx->is_therm_stats_in_progress = false;
\t\t\tbreak;
\t\t}
\t\tnla_nest_end(skb, tt_levels);
\t}
\tnla_nest_end(skb, therm_attr);
\twlan_cfg80211_vendor_cmd_reply(skb);""",
                """\t/* COS17_R7_W2_HDD_THERMAL_FIX */
\t{
\t\tuint32_t num_levels = QDF_MIN(
\t\t\t(uint32_t)get_tt_stats->therm_throt_levels,
\t\t\t(uint32_t)QDF_ARRAY_SIZE(get_tt_stats->level_info));

\t\tskb_len = NLMSG_HDRLEN + NLA_HDRLEN + num_levels *
\t\t\t  (NLA_HDRLEN + (NLA_HDRLEN +
\t\t\t     sizeof(get_tt_stats->level_info[0].start_temp_level) +
\t\t\t     NLA_HDRLEN +
\t\t\t     sizeof(get_tt_stats->level_info[0].end_temp_level) +
\t\t\t     NLA_HDRLEN +
\t\t\t     sizeof(get_tt_stats->level_info[0].total_time_ms_lo) +
\t\t\t     NLA_HDRLEN +
\t\t\t     sizeof(get_tt_stats->level_info[0].num_entry)));

\t\tskb = wlan_cfg80211_vendor_cmd_alloc_reply_skb(wiphy,
\t\t\t\t\t\t\t       skb_len);
\t\tif (!skb) {
\t\t\thdd_err_rl("cfg80211_vendor_cmd_alloc_reply_skb failed");
\t\t\tret = -ENOMEM;
\t\t\tgoto completed;
\t\t}

\t\ttherm_attr = nla_nest_start(skb,
\t\t\t\t\t    QCA_WLAN_VENDOR_ATTR_THERMAL_STATS);
\t\tif (!therm_attr) {
\t\t\thdd_err_rl("nla_nest_start failed for attr failed");
\t\t\tkfree_skb(skb);
\t\t\tret = -EINVAL;
\t\t\tgoto completed;
\t\t}

\t\tfor (i = 0; i < num_levels; i++) {
\t\t\ttt_levels = nla_nest_start(skb, i);
\t\t\tif (!tt_levels) {
\t\t\t\thdd_err_rl("nla_nest_start failed for thermal level %d",
\t\t\t\t\t   i);
\t\t\t\tkfree_skb(skb);
\t\t\t\tret = -EINVAL;
\t\t\t\tgoto completed;
\t\t\t}

\t\t\thdd_debug("level %d, Temp Range: %d - %d, Dwell time %d, Counter %d",
\t\t\t\t  i, get_tt_stats->level_info[i].start_temp_level,
\t\t\t\t  get_tt_stats->level_info[i].end_temp_level,
\t\t\t\t  get_tt_stats->level_info[i].total_time_ms_lo,
\t\t\t\t  get_tt_stats->level_info[i].num_entry);

\t\t\tif (nla_put_u32(skb, THERMAL_MIN_TEMP,
\t\t\t\t\tget_tt_stats->level_info[i].start_temp_level) ||
\t\t\t    nla_put_u32(skb, THERMAL_MAX_TEMP,
\t\t\t\t\tget_tt_stats->level_info[i].end_temp_level) ||
\t\t\t    nla_put_u32(skb, THERMAL_DWELL_TIME,
\t\t\t\t\t(get_tt_stats->level_info[i].total_time_ms_lo)) ||
\t\t\t    nla_put_u32(skb, THERMAL_LVL_COUNT,
\t\t\t\t\tget_tt_stats->level_info[i].num_entry)) {
\t\t\t\thdd_err("nla put failure");
\t\t\t\tkfree_skb(skb);
\t\t\t\tret = -EINVAL;
\t\t\t\tgoto completed;
\t\t\t}
\t\t\tnla_nest_end(skb, tt_levels);
\t\t}
\t\tnla_nest_end(skb, therm_attr);
\t\tret = wlan_cfg80211_vendor_cmd_reply(skb);
\t}""",
            ),
        ],
    )

    # 11. wlan_hdd_tsf.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_tsf.c",
        "COS17_R7_W2_HDD_TSF_FIX",
        "wlan_hdd_tsf.c: fix uninit completion, cap_tsf_flag leak, unreachable QCA_TSF_GET, and reply skb alloc",
        [
            (
                """static struct completion tsf_sync_get_completion_evt;
#define WLAN_TSF_SYNC_GET_TIMEOUT 2000""",
                """/* COS17_R7_W2_HDD_TSF_FIX */
static DECLARE_COMPLETION(tsf_sync_get_completion_evt);
#define WLAN_TSF_SYNC_GET_TIMEOUT 2000""",
            ),
            (
                """\tif (qdf_atomic_inc_return(&hddctx->cap_tsf_flag) > 1) {
\t\thdd_err("current in capture state");
\t\tbuf[0] = TSF_CURRENT_IN_CAP_STATE;
\t\treturn HDD_TSF_OP_SUCC;
\t}""",
                """\tif (qdf_atomic_inc_return(&hddctx->cap_tsf_flag) > 1) {
\t\tqdf_atomic_dec(&hddctx->cap_tsf_flag);
\t\thdd_err("current in capture state");
\t\tbuf[0] = TSF_CURRENT_IN_CAP_STATE;
\t\treturn HDD_TSF_OP_SUCC;
\t}""",
            ),
            (
                """\tbuf[0] = TSF_RETURN;
\tinit_completion(&tsf_sync_get_completion_evt);""",
                """\tbuf[0] = TSF_RETURN;
\treinit_completion(&tsf_sync_get_completion_evt);""",
            ),
            (
                """\t\tdefault:
\t\tcase TSF_CAPTURE_FAIL:
\t\t\tstatus = -EINVAL;
\t\t\tbreak;
\t\t}
\t}
\tif (status < 0)
\t\tgoto end;""",
                """\t\tdefault:
\t\tcase TSF_CAPTURE_FAIL:
\t\t\tstatus = -EINVAL;
\t\t\tbreak;
\t\t}
\t\tif (status < 0)
\t\t\tgoto end;
\t}""",
            ),
            (
                """\t\treply_skb = cfg80211_vendor_event_alloc(hdd_ctx->wiphy, NULL,
\t\t\t\t\tsizeof(uint64_t) * 2 + NLMSG_HDRLEN,
\t\t\t\t\tQCA_NL80211_VENDOR_SUBCMD_TSF_INDEX,
\t\t\t\t\tGFP_KERNEL);
\t\tif (!reply_skb) {""",
                """\t\treply_skb = wlan_cfg80211_vendor_cmd_alloc_reply_skb(
\t\t\t\thdd_ctx->wiphy,
\t\t\t\t2 * nla_total_size_64bit(sizeof(uint64_t)) +
\t\t\t\tNLMSG_HDRLEN);
\t\tif (!reply_skb) {""",
            ),
        ],
    )

    # 12. wlan_hdd_twt.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_twt.c",
        "COS17_R7_W2_HDD_TWT_FIX",
        "wlan_hdd_twt.c: fix SKB UAF/double-frees, integer overflows, ack status clobber, and stats heap leak",
        [
            # 12-include: wlan_hdd_object_manager.h for hdd_objmgr_get_vdev/put_vdev
            (
                """#include "wlan_hdd_main.h"
#include "wlan_hdd_cfg.h\"""",
                """#include "wlan_hdd_main.h"
#include "wlan_hdd_object_manager.h"
#include "wlan_hdd_cfg.h\"""",
            ),
            # 12A (part 1)
            (
                """\tparams->wake_dura_us = TWT_WAKE_DURATION_MULTIPLICATION_FACTOR *
\t\t\t       nla_get_u32(tb[cmd_id]);
\tif (params->wake_dura_us > TWT_SETUP_WAKE_DURATION_MAX) {
\t\thdd_err_rl("Invalid wake_dura_us %u",
\t\t\t   params->wake_dura_us);
\t\treturn -EINVAL;
\t}""",
                """\t/* COS17_R7_W2_HDD_TWT_FIX */
\t{
\t\tuint32_t wake_dura = nla_get_u32(tb[cmd_id]);

\t\tif (wake_dura >
\t\t    (TWT_SETUP_WAKE_DURATION_MAX /
\t\t     TWT_WAKE_DURATION_MULTIPLICATION_FACTOR)) {
\t\t\thdd_err_rl("Invalid wake_dura %u", wake_dura);
\t\t\treturn -EINVAL;
\t\t}
\t\tparams->wake_dura_us =
\t\t\tTWT_WAKE_DURATION_MULTIPLICATION_FACTOR * wake_dura;
\t}""",
            ),
            # 12A (part 2)
            (
                """\tif (wake_intvl_exp && params->wake_intvl_mantis) {
\t\tresult = 2 << (wake_intvl_exp - 1);
\t\tif (result >""",
                """\tif (wake_intvl_exp && params->wake_intvl_mantis) {
\t\tresult = 2U << (wake_intvl_exp - 1);
\t\tif (result >""",
            ),
            # 12A (part 3)
            (
                """\tif (params->min_wake_intvl_us > params->max_wake_intvl_us) {
\t\thdd_err_rl("Invalid wake intvl range min:%d max:%d. Reset to zero",
\t\t\t   params->min_wake_intvl_us,
\t\t\t   params->max_wake_intvl_us);
\t\tparams->min_wake_dura_us = 0;
\t\tparams->max_wake_dura_us = 0;
\t}""",
                """\tif (params->min_wake_intvl_us > params->max_wake_intvl_us) {
\t\thdd_err_rl("Invalid wake intvl range min:%d max:%d. Reset to zero",
\t\t\t   params->min_wake_intvl_us,
\t\t\t   params->max_wake_intvl_us);
\t\tparams->min_wake_intvl_us = 0;
\t\tparams->max_wake_intvl_us = 0;
\t}""",
            ),
            # 12B (part 1): hdd_twt_pack_get_params_resp
            (
                """\tif (cfg80211_vendor_cmd_reply(reply_skb))
\t\tqdf_status = QDF_STATUS_E_INVAL;
fail:
\tif (QDF_IS_STATUS_ERROR(qdf_status) && reply_skb)
\t\tkfree_skb(reply_skb);

\treturn qdf_status;""",
                """\tif (cfg80211_vendor_cmd_reply(reply_skb))
\t\treturn QDF_STATUS_E_INVAL;

\treturn qdf_status;
fail:
\tif (reply_skb)
\t\tkfree_skb(reply_skb);

\treturn qdf_status;""",
            ),
            # 12C: hdd_sap_twt_get_session_params
            (
                """\tmax_num_peer = hdd_ctx->wiphy->max_ap_assoc_sta;
\tparams = qdf_mem_malloc(TWT_PEER_MAX_SESSIONS * max_num_peer *
\t\t\t\tsizeof(*params));

\tif (!params)
\t\treturn -ENOMEM;""",
                """\tmax_num_peer = hdd_ctx->wiphy->max_ap_assoc_sta;
\tif (max_num_peer <= 0)
\t\treturn -EINVAL;

\tparams = qdf_mem_malloc(TWT_PEER_MAX_SESSIONS * max_num_peer *
\t\t\t\tsizeof(*params));

\tif (!params)
\t\treturn -ENOMEM;""",
            ),
            # 12D: hdd_twt_ack_comp_cb refcount leak
            (
                """\tstatus_priv = osif_request_priv(request);
\tif (!status_priv) {
\t\thdd_err("obsolete status_priv");
\t\treturn;
\t}""",
                """\tstatus_priv = osif_request_priv(request);
\tif (!status_priv) {
\t\thdd_err("obsolete status_priv");
\t\tosif_request_put(request);
\t\treturn;
\t}""",
            ),
            # 12E (site 1: add_dialog)
            (
                """\t\t\tret = -ENOMEM;
\t\t\tbreak;
\t\tdefault:
\t\t\tret = -EINVAL;
\t\t\tbreak;
\t\t}
\t}

\tret = qdf_status_to_os_return(status);
cleanup:""",
                """\t\t\tret = -ENOMEM;
\t\t\tbreak;
\t\tdefault:
\t\t\tret = -EINVAL;
\t\t\tbreak;
\t\t}
\t} else {
\t\tret = qdf_status_to_os_return(status);
\t}
cleanup:""",
            ),
            # 12G (part 1): hdd_get_twt_get_stats_event_len
            (
                """static uint32_t hdd_get_twt_get_stats_event_len(void)
{
\tuint32_t len = 0;

\tlen += NLMSG_HDRLEN;
\t/* QCA_WLAN_VENDOR_ATTR_TWT_SETUP_FLOW_ID */
\tlen += nla_total_size(sizeof(u8));
\t/* QCA_WLAN_VENDOR_ATTR_TWT_SETUP_STATUS */
\tlen += nla_total_size(sizeof(u8));

\treturn len;
}""",
                """static uint32_t hdd_get_twt_get_stats_event_len(uint32_t num_session_stats)
{
\tuint32_t len = NLMSG_HDRLEN + NLA_HDRLEN;
\tuint32_t per_session_len = NLA_HDRLEN +
\t\t\t\t   nla_total_size(QDF_MAC_ADDR_SIZE) +
\t\t\t\t   nla_total_size(sizeof(u8)) +
\t\t\t\t   (10 * nla_total_size(sizeof(u32)));

\tif (num_session_stats > (INT_MAX - len) / per_session_len)
\t\treturn 0;

\treturn len + (num_session_stats * per_session_len);
}""",
            ),
            # 12E (site 2: del_dialog)
            (
                """\t\t\tret = -EAGAIN;
\t\t\tbreak;
\t\tdefault:
\t\t\tret = -EINVAL;
\t\t\tbreak;
\t\t}
\t}

\tret = qdf_status_to_os_return(status);
cleanup:""",
                """\t\t\tret = -EAGAIN;
\t\t\tbreak;
\t\tdefault:
\t\t\tret = -EINVAL;
\t\t\tbreak;
\t\t}
\t} else {
\t\tret = qdf_status_to_os_return(status);
\t}
cleanup:""",
            ),
            # 12F (nudge validate_context + skb UAF)
            (
                """\thdd_ctx = WLAN_HDD_GET_CTX(adapter);

\twdev = adapter->dev->ieee80211_ptr;""",
                """\thdd_ctx = WLAN_HDD_GET_CTX(adapter);
\tif (wlan_hdd_validate_context(hdd_ctx))
\t\treturn;

\twdev = adapter->dev->ieee80211_ptr;""",
            ),
            (
                """\tstatus = hdd_twt_nudge_pack_resp_nlmsg(twt_vendor_event, params);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to pack nl nudge dialog response %d", status);
\t\twlan_cfg80211_vendor_free_skb(twt_vendor_event);
\t}

\twlan_cfg80211_vendor_event(twt_vendor_event, GFP_KERNEL);""",
                """\tstatus = hdd_twt_nudge_pack_resp_nlmsg(twt_vendor_event, params);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to pack nl nudge dialog response %d", status);
\t\twlan_cfg80211_vendor_free_skb(twt_vendor_event);
\t\treturn;
\t}

\twlan_cfg80211_vendor_event(twt_vendor_event, GFP_KERNEL);""",
            ),
            # 12F (pause skb UAF)
            (
                """\tstatus = hdd_twt_pause_pack_resp_nlmsg(twt_vendor_event, params);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to pack nl pause dialog response");
\t\twlan_cfg80211_vendor_free_skb(twt_vendor_event);
\t}

\twlan_cfg80211_vendor_event(twt_vendor_event, GFP_KERNEL);""",
                """\tstatus = hdd_twt_pause_pack_resp_nlmsg(twt_vendor_event, params);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to pack nl pause dialog response");
\t\twlan_cfg80211_vendor_free_skb(twt_vendor_event);
\t\treturn;
\t}

\twlan_cfg80211_vendor_event(twt_vendor_event, GFP_KERNEL);""",
            ),
            # 12E (site 3: pause_dialog)
            (
                """\t\tcase WMI_HOST_PAUSE_TWT_STATUS_CHAN_SW_IN_PROGRESS:
\t\tcase WMI_HOST_PAUSE_TWT_STATUS_ROAM_IN_PROGRESS:
\t\tcase WMI_HOST_PAUSE_TWT_STATUS_SCAN_IN_PROGRESS:
\t\t\tret = -EBUSY;
\t\t\tbreak;
\t\tdefault:
\t\t\tret = -EINVAL;
\t\t\tbreak;
\t\t}
\t}

\tret = qdf_status_to_os_return(status);
cleanup:""",
                """\t\tcase WMI_HOST_PAUSE_TWT_STATUS_CHAN_SW_IN_PROGRESS:
\t\tcase WMI_HOST_PAUSE_TWT_STATUS_ROAM_IN_PROGRESS:
\t\tcase WMI_HOST_PAUSE_TWT_STATUS_SCAN_IN_PROGRESS:
\t\t\tret = -EBUSY;
\t\t\tbreak;
\t\tdefault:
\t\t\tret = -EINVAL;
\t\t\tbreak;
\t\t}
\t} else {
\t\tret = qdf_status_to_os_return(status);
\t}
cleanup:""",
            ),
            # 12E (site 4: nudge_dialog)
            (
                """\t\tcase WMI_HOST_NUDGE_TWT_STATUS_CHAN_SW_IN_PROGRESS:
\t\tcase WMI_HOST_NUDGE_TWT_STATUS_ROAM_IN_PROGRESS:
\t\tcase WMI_HOST_NUDGE_TWT_STATUS_SCAN_IN_PROGRESS:
\t\t\tret = -EBUSY;
\t\t\tbreak;
\t\tdefault:
\t\t\tret = -EINVAL;
\t\t\tbreak;
\t\t}
\t}

\tret = qdf_status_to_os_return(status);
cleanup:""",
                """\t\tcase WMI_HOST_NUDGE_TWT_STATUS_CHAN_SW_IN_PROGRESS:
\t\tcase WMI_HOST_NUDGE_TWT_STATUS_ROAM_IN_PROGRESS:
\t\tcase WMI_HOST_NUDGE_TWT_STATUS_SCAN_IN_PROGRESS:
\t\t\tret = -EBUSY;
\t\t\tbreak;
\t\tdefault:
\t\t\tret = -EINVAL;
\t\t\tbreak;
\t\t}
\t} else {
\t\tret = qdf_status_to_os_return(status);
\t}
cleanup:""",
            ),
            # 12F (resume skb error handling)
            (
                """\tstatus = hdd_twt_resume_pack_resp_nlmsg(twt_vendor_event, params);
\tif (QDF_IS_STATUS_ERROR(status))
\t\thdd_err("Failed to pack nl resume dialog response");

\twlan_cfg80211_vendor_event(twt_vendor_event, GFP_KERNEL);""",
                """\tstatus = hdd_twt_resume_pack_resp_nlmsg(twt_vendor_event, params);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to pack nl resume dialog response");
\t\twlan_cfg80211_vendor_free_skb(twt_vendor_event);
\t\treturn;
\t}

\twlan_cfg80211_vendor_event(twt_vendor_event, GFP_KERNEL);""",
            ),
            # 12E (site 5: resume_dialog)
            (
                """\t\tcase WMI_HOST_RESUME_TWT_STATUS_CHAN_SW_IN_PROGRESS:
\t\tcase WMI_HOST_RESUME_TWT_STATUS_ROAM_IN_PROGRESS:
\t\tcase WMI_HOST_RESUME_TWT_STATUS_SCAN_IN_PROGRESS:
\t\t\tret = -EBUSY;
\t\t\tbreak;
\t\tdefault:
\t\t\tret = -EINVAL;
\t\t\tbreak;
\t\t}
\t}

\tret = qdf_status_to_os_return(status);
cleanup:""",
                """\t\tcase WMI_HOST_RESUME_TWT_STATUS_CHAN_SW_IN_PROGRESS:
\t\tcase WMI_HOST_RESUME_TWT_STATUS_ROAM_IN_PROGRESS:
\t\tcase WMI_HOST_RESUME_TWT_STATUS_SCAN_IN_PROGRESS:
\t\t\tret = -EBUSY;
\t\t\tbreak;
\t\tdefault:
\t\t\tret = -EINVAL;
\t\t\tbreak;
\t\t}
\t} else {
\t\tret = qdf_status_to_os_return(status);
\t}
cleanup:""",
            ),
            # 12B (part 2): hdd_twt_pack_get_capabilities_resp
            (
                """\tif (cfg80211_vendor_cmd_reply(reply_skb))
\t\tqdf_status = QDF_STATUS_E_INVAL;

free_skb:
\tif (QDF_IS_STATUS_ERROR(qdf_status) && reply_skb)
\t\tkfree_skb(reply_skb);

\treturn qdf_status;""",
                """\tif (cfg80211_vendor_cmd_reply(reply_skb))
\t\treturn QDF_STATUS_E_INVAL;

\treturn qdf_status;

free_skb:
\tif (reply_skb)
\t\tkfree_skb(reply_skb);

\treturn qdf_status;""",
            ),
            # 12G (part 2): clear_session_traffic_stats
            (
                """\tbool is_stats_tgt_cap_enabled;
\tQDF_STATUS status;

\tret = wlan_cfg80211_nla_parse_nested(""",
                """\tbool is_stats_tgt_cap_enabled;
\tQDF_STATUS status;
\tstruct wlan_objmgr_vdev *vdev;

\tif (adapter->device_mode != QDF_STA_MODE &&
\t    adapter->device_mode != QDF_P2P_CLIENT_MODE)
\t\treturn -EOPNOTSUPP;

\tret = wlan_cfg80211_nla_parse_nested(""",
            ),
            (
                """\tret = wlan_cfg80211_mc_twt_clear_infra_cp_stats(adapter->vdev,
\t\t\t\t\t\t\tdialog_id, peer_mac);

\treturn ret;""",
                """\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (!vdev)
\t\treturn -EINVAL;

\tret = wlan_cfg80211_mc_twt_clear_infra_cp_stats(vdev,
\t\t\t\t\t\t\tdialog_id, peer_mac);
\thdd_objmgr_put_vdev(vdev);

\treturn ret;""",
            ),
            # 12G (part 3): request_session_traffic_stats
            (
                """static QDF_STATUS
hdd_twt_request_session_traffic_stats(struct hdd_adapter *adapter,
\t\t\t\t      uint32_t dialog_id, uint8_t *peer_mac)
{
\tint errno;
\tint skb_len;
\tstruct sk_buff *reply_skb;
\tQDF_STATUS status = QDF_STATUS_E_INVAL;
\tstruct infra_cp_stats_event *event;

\tif (!adapter || !peer_mac)
\t\treturn status;

\tevent = wlan_cfg80211_mc_twt_get_infra_cp_stats(adapter->vdev,
\t\t\t\t\t\t\tdialog_id,
\t\t\t\t\t\t\tpeer_mac,
\t\t\t\t\t\t\t&errno);
\tif (!event)
\t\treturn errno;

\tskb_len = hdd_get_twt_get_stats_event_len();
\treply_skb = wlan_cfg80211_vendor_cmd_alloc_reply_skb(
\t\t\t\t\t\tadapter->hdd_ctx->wiphy,
\t\t\t\t\t\tskb_len);
\tif (!reply_skb) {
\t\thdd_err("Get stats - alloc reply_skb failed");
\t\treturn -ENOMEM;
\t}

\tstatus = hdd_twt_pack_get_stats_resp_nlmsg(
\t\t\t\t\t\tadapter->hdd_ctx,
\t\t\t\t\t\treply_skb,
\t\t\t\t\t\tevent->twt_infra_cp_stats,
\t\t\t\t\t\tevent->num_twt_infra_cp_stats);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Get stats - Failed to pack nl response");
\t\twlan_cfg80211_vendor_free_skb(reply_skb);
\t\treturn qdf_status_to_os_return(status);
\t}

\tqdf_mem_free(event->twt_infra_cp_stats);
\tqdf_mem_free(event);

\treturn wlan_cfg80211_vendor_cmd_reply(reply_skb);
}""",
                """static int
hdd_twt_request_session_traffic_stats(struct hdd_adapter *adapter,
\t\t\t\t      uint32_t dialog_id, uint8_t *peer_mac)
{
\tint errno = 0;
\tuint32_t skb_len;
\tstruct sk_buff *reply_skb;
\tQDF_STATUS status;
\tstruct infra_cp_stats_event *event;
\tstruct wlan_objmgr_vdev *vdev;

\tif (!adapter || !peer_mac)
\t\treturn -EINVAL;

\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (!vdev)
\t\treturn -EINVAL;

\tevent = wlan_cfg80211_mc_twt_get_infra_cp_stats(vdev,
\t\t\t\t\t\t\tdialog_id,
\t\t\t\t\t\t\tpeer_mac,
\t\t\t\t\t\t\t&errno);
\thdd_objmgr_put_vdev(vdev);
\tif (!event)
\t\treturn errno ? errno : -EINVAL;

\tif (event->num_twt_infra_cp_stats && !event->twt_infra_cp_stats) {
\t\tqdf_mem_free(event);
\t\treturn -EINVAL;
\t}

\tskb_len = hdd_get_twt_get_stats_event_len(
\t\t\t\t\tevent->num_twt_infra_cp_stats);
\tif (!skb_len) {
\t\tqdf_mem_free(event->twt_infra_cp_stats);
\t\tqdf_mem_free(event);
\t\treturn -EINVAL;
\t}

\treply_skb = wlan_cfg80211_vendor_cmd_alloc_reply_skb(
\t\t\t\t\t\tadapter->hdd_ctx->wiphy,
\t\t\t\t\t\tskb_len);
\tif (!reply_skb) {
\t\thdd_err("Get stats - alloc reply_skb failed");
\t\tqdf_mem_free(event->twt_infra_cp_stats);
\t\tqdf_mem_free(event);
\t\treturn -ENOMEM;
\t}

\tstatus = hdd_twt_pack_get_stats_resp_nlmsg(
\t\t\t\t\t\tadapter->hdd_ctx,
\t\t\t\t\t\treply_skb,
\t\t\t\t\t\tevent->twt_infra_cp_stats,
\t\t\t\t\t\tevent->num_twt_infra_cp_stats);
\tqdf_mem_free(event->twt_infra_cp_stats);
\tqdf_mem_free(event);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Get stats - Failed to pack nl response");
\t\twlan_cfg80211_vendor_free_skb(reply_skb);
\t\treturn qdf_status_to_os_return(status);
\t}

\treturn wlan_cfg80211_vendor_cmd_reply(reply_skb);
}""",
            ),
            # 12G (part 4): get_session_traffic_stats
            (
                """\tint ret, id;
\tQDF_STATUS qdf_status;
\tuint32_t dialog_id;
\tuint8_t peer_mac[QDF_MAC_ADDR_SIZE];
\tbool is_stats_tgt_cap_enabled;

\tret = wlan_cfg80211_nla_parse_nested(""",
                """\tint ret, id;
\tuint32_t dialog_id;
\tuint8_t peer_mac[QDF_MAC_ADDR_SIZE];
\tbool is_stats_tgt_cap_enabled;

\tif (adapter->device_mode != QDF_STA_MODE &&
\t    adapter->device_mode != QDF_P2P_CLIENT_MODE)
\t\treturn -EOPNOTSUPP;

\tret = wlan_cfg80211_nla_parse_nested(""",
            ),
            (
                """\tqdf_status = hdd_twt_request_session_traffic_stats(adapter,
\t\t\t\t\t\t\t   dialog_id, peer_mac);
\tucfg_mlme_set_twt_command_in_progress(adapter->hdd_ctx->psoc,
\t\t\t\t\t      &hdd_sta_ctx->conn_info.bssid,
\t\t\t\t\t      dialog_id,
\t\t\t\t\t      WLAN_TWT_NONE);

\treturn qdf_status_to_os_return(qdf_status);""",
                """\tret = hdd_twt_request_session_traffic_stats(adapter,
\t\t\t\t\t\t    dialog_id, peer_mac);
\tucfg_mlme_set_twt_command_in_progress(adapter->hdd_ctx->psoc,
\t\t\t\t\t      &hdd_sta_ctx->conn_info.bssid,
\t\t\t\t\t      dialog_id,
\t\t\t\t\t      WLAN_TWT_NONE);

\treturn ret;""",
            ),
        ],
    )

    # 13. wlan_hdd_tx_rx.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_tx_rx.c",
        "COS17_R7_W2_HDD_TX_RX_FIX",
        "wlan_hdd_tx_rx.c: guard skb headlen, queue_mapping, rx_ctx_id, netif reason OOB, and uninit rps_data",
        [
            (
                """\tif (adapter->track_dns_domain_len == 0)
\t\treturn false;

\t/* check OOB , is strncmp accessing data more than skb->len */
\tif ((adapter->track_dns_domain_len +
\t    QDF_NBUF_PKT_DNS_NAME_OVER_UDP_OFFSET) > qdf_nbuf_len(skb))
\t\treturn false;""",
                """\t/* COS17_R7_W2_HDD_TX_RX_FIX */
\tif (adapter->track_dns_domain_len == 0 ||
\t    adapter->track_dns_domain_len > sizeof(adapter->dns_payload))
\t\treturn false;

\t/* check OOB , is strncmp accessing data more than linear skb headlen */
\tif ((adapter->track_dns_domain_len +
\t    QDF_NBUF_PKT_DNS_NAME_OVER_UDP_OFFSET) > skb_headlen(skb))
\t\treturn false;""",
            ),
            (
                """\t++adapter->hdd_stats.tx_rx_stats.tx_called;
\tadapter->hdd_stats.tx_rx_stats.cont_txtimeout_cnt = 0;
\tqdf_mem_copy(mac_addr.bytes, skb->data, sizeof(mac_addr.bytes));""",
                """\t++adapter->hdd_stats.tx_rx_stats.tx_called;
\tadapter->hdd_stats.tx_rx_stats.cont_txtimeout_cnt = 0;
\tif (qdf_unlikely(skb->len < ETH_HLEN || !pskb_may_pull(skb, ETH_HLEN)))
\t\tgoto drop_pkt;
\tqdf_mem_copy(mac_addr.bytes, skb->data, sizeof(mac_addr.bytes));""",
            ),
            (
                """\t/* Get TL AC corresponding to Qdisc queue index/AC. */
\tac = hdd_qdisc_ac_to_tl_ac[skb->queue_mapping];""",
                """\t/* Get TL AC corresponding to Qdisc queue index/AC. */
\tac = (skb->queue_mapping < QDF_ARRAY_SIZE(hdd_qdisc_ac_to_tl_ac)) ?
\t     hdd_qdisc_ac_to_tl_ac[skb->queue_mapping] : SME_AC_BE;""",
            ),
            (
                """\thdd_ctx = WLAN_HDD_GET_CTX(adapter);

\tif (hdd_ctx->hdd_wlan_suspended) {""",
                """\thdd_ctx = WLAN_HDD_GET_CTX(adapter);
\tif (wlan_hdd_validate_context(hdd_ctx))
\t\treturn;

\tif (hdd_ctx->hdd_wlan_suspended) {""",
            ),
            (
                """\t\tif (!rx_aggregation)
\t\t\thdd_ctx->dp_agg_param.gro_force_flush[rx_ctx_id] = 1;
\t\tif (gro_disallowed)
\t\t\tadapter->gro_flushed[rx_ctx_id] = 1;""",
                """\t\tif (rx_ctx_id < QDF_ARRAY_SIZE(adapter->gro_flushed)) {
\t\t\tif (!rx_aggregation)
\t\t\t\thdd_ctx->dp_agg_param.gro_force_flush[rx_ctx_id] = 1;
\t\t\tif (gro_disallowed)
\t\t\t\tadapter->gro_flushed[rx_ctx_id] = 1;
\t\t}""",
            ),
            (
                """\tif (qdf_atomic_read(&adapter->gro_disallowed) == 0 &&
\t    adapter->gro_flushed[rx_ctx_id] != 0) {
\t\tif (qdf_likely(soc))
\t\t\thdd_set_fisa_disallowed_for_vdev(soc, adapter->vdev_id,
\t\t\t\t\t\t\t rx_ctx_id, 0);
\t\tadapter->gro_flushed[rx_ctx_id] = 0;
\t} else if (qdf_atomic_read(&adapter->gro_disallowed) &&
\t\t   adapter->gro_flushed[rx_ctx_id] == 0) {
\t\tif (qdf_likely(soc))
\t\t\thdd_set_fisa_disallowed_for_vdev(soc, adapter->vdev_id,
\t\t\t\t\t\t\t rx_ctx_id, 1);
\t}

\tif (skb_receive_offload_ok && hdd_ctx->receive_offload_cb &&
\t    !hdd_ctx->dp_agg_param.gro_force_flush[rx_ctx_id] &&
\t    !adapter->gro_flushed[rx_ctx_id] &&
\t    !adapter->runtime_disable_rx_thread) {
\t\tstatus = hdd_ctx->receive_offload_cb(adapter, skb);

\t\tif (QDF_IS_STATUS_SUCCESS(status)) {
\t\t\tadapter->hdd_stats.tx_rx_stats.rx_aggregated++;
\t\t\treturn status;
\t\t}

\t\tif (status == QDF_STATUS_E_GRO_DROP) {
\t\t\tadapter->hdd_stats.tx_rx_stats.rx_gro_dropped++;
\t\t\treturn status;
\t\t}
\t}

\t/*
\t * The below case handles the scenario when rx_aggregation is
\t * re-enabled dynamically, in which case gro_force_flush needs
\t * to be reset to 0 to allow GRO.
\t */
\tif (qdf_atomic_read(&hdd_ctx->dp_agg_param.rx_aggregation) &&
\t    hdd_ctx->dp_agg_param.gro_force_flush[rx_ctx_id])
\t\thdd_ctx->dp_agg_param.gro_force_flush[rx_ctx_id] = 0;""",
                """\tif (qdf_likely(rx_ctx_id < QDF_ARRAY_SIZE(adapter->gro_flushed))) {
\t\tif (qdf_atomic_read(&adapter->gro_disallowed) == 0 &&
\t\t    adapter->gro_flushed[rx_ctx_id] != 0) {
\t\t\tif (qdf_likely(soc))
\t\t\t\thdd_set_fisa_disallowed_for_vdev(
\t\t\t\t\tsoc, adapter->vdev_id, rx_ctx_id, 0);
\t\t\tadapter->gro_flushed[rx_ctx_id] = 0;
\t\t} else if (qdf_atomic_read(&adapter->gro_disallowed) &&
\t\t\t   adapter->gro_flushed[rx_ctx_id] == 0) {
\t\t\tif (qdf_likely(soc))
\t\t\t\thdd_set_fisa_disallowed_for_vdev(
\t\t\t\t\tsoc, adapter->vdev_id, rx_ctx_id, 1);
\t\t}

\t\tif (skb_receive_offload_ok && hdd_ctx->receive_offload_cb &&
\t\t    !hdd_ctx->dp_agg_param.gro_force_flush[rx_ctx_id] &&
\t\t    !adapter->gro_flushed[rx_ctx_id] &&
\t\t    !adapter->runtime_disable_rx_thread) {
\t\t\tstatus = hdd_ctx->receive_offload_cb(adapter, skb);

\t\t\tif (QDF_IS_STATUS_SUCCESS(status)) {
\t\t\t\tadapter->hdd_stats.tx_rx_stats.rx_aggregated++;
\t\t\t\treturn status;
\t\t\t}

\t\t\tif (status == QDF_STATUS_E_GRO_DROP) {
\t\t\t\tadapter->hdd_stats.tx_rx_stats.rx_gro_dropped++;
\t\t\t\treturn status;
\t\t\t}
\t\t}

\t\t/*
\t\t * The below case handles the scenario when rx_aggregation is
\t\t * re-enabled dynamically, in which case gro_force_flush needs
\t\t * to be reset to 0 to allow GRO.
\t\t */
\t\tif (qdf_atomic_read(&hdd_ctx->dp_agg_param.rx_aggregation) &&
\t\t    hdd_ctx->dp_agg_param.gro_force_flush[rx_ctx_id])
\t\t\thdd_ctx->dp_agg_param.gro_force_flush[rx_ctx_id] = 0;
\t}""",
            ),
            (
                """\twhile (next) {
\t\tskb = next;
\t\tnext = skb->next;
\t\tskb->next = NULL;
\t\tis_eapol = false;
\t\tis_dhcp = false;""",
                """\twhile (next) {
\t\tskb = next;
\t\tnext = skb->next;
\t\tskb->next = NULL;
\t\tis_eapol = false;
\t\tis_dhcp = false;
\t\ttrack_arp = false;
\t\tpkt_type = 0;""",
            ),
            (
                """\t\tdest_mac_addr = (struct qdf_mac_addr *)(skb->data);
\t\tmac_addr = (struct qdf_mac_addr *)(skb->data+QDF_MAC_ADDR_SIZE);""",
                """\t\tif (qdf_unlikely(!pskb_may_pull(skb, ETH_HLEN))) {
\t\t\tqdf_nbuf_free(skb);
\t\t\tcontinue;
\t\t}
\t\tdest_mac_addr = (struct qdf_mac_addr *)(skb->data);
\t\tmac_addr = (struct qdf_mac_addr *)(skb->data+QDF_MAC_ADDR_SIZE);""",
            ),
            (
                """\tenum netif_action_type action, enum netif_reason_type reason)
{
\tswitch (action) {""",
                """\tenum netif_action_type action, enum netif_reason_type reason)
{
\tif ((unsigned int)reason >= WLAN_REASON_TYPE_MAX)
\t\treturn;

\tswitch (action) {""",
            ),
            (
                """\tif ((!adapter) || (WLAN_HDD_ADAPTER_MAGIC != adapter->magic) ||
\t\t (!adapter->dev)) {
\t\thdd_err("adapter is invalid");
\t\treturn;
\t}

\tswitch (action) {""",
                """\tif ((!adapter) || (WLAN_HDD_ADAPTER_MAGIC != adapter->magic) ||
\t\t (!adapter->dev)) {
\t\thdd_err("adapter is invalid");
\t\treturn;
\t}

\tif ((unsigned int)reason >= WLAN_REASON_TYPE_MAX) {
\t\thdd_err("invalid netif queue reason %u", reason);
\t\treturn;
\t}

\tswitch (action) {""",
            ),
            (
                """void hdd_send_rps_ind(struct hdd_adapter *adapter)
{
\tint i;
\tuint8_t cpu_map_list_len = 0;
\tstruct hdd_context *hdd_ctxt = NULL;
\tstruct wlan_rps_data rps_data;
\tstruct cds_config_info *cds_cfg;

\tcds_cfg = cds_get_ini_config();

\tif (!adapter) {
\t\thdd_err("adapter is NULL");
\t\treturn;
\t}""",
                """void hdd_send_rps_ind(struct hdd_adapter *adapter)
{
\tint i;
\tuint8_t cpu_map_list_len = 0;
\tstruct hdd_context *hdd_ctxt = NULL;
\tstruct wlan_rps_data rps_data = {0};
\tstruct cds_config_info *cds_cfg;

\tcds_cfg = cds_get_ini_config();

\tif (!adapter || !adapter->dev) {
\t\thdd_err("adapter is NULL");
\t\treturn;
\t}""",
            ),
            (
                """void hdd_send_rps_disable_ind(struct hdd_adapter *adapter)
{
\tstruct hdd_context *hdd_ctxt = NULL;
\tstruct wlan_rps_data rps_data;
\tstruct cds_config_info *cds_cfg;

\tcds_cfg = cds_get_ini_config();

\tif (!adapter) {
\t\thdd_err("adapter is NULL");
\t\treturn;
\t}""",
                """void hdd_send_rps_disable_ind(struct hdd_adapter *adapter)
{
\tstruct hdd_context *hdd_ctxt = NULL;
\tstruct wlan_rps_data rps_data = {0};
\tstruct cds_config_info *cds_cfg;

\tcds_cfg = cds_get_ini_config();

\tif (!adapter || !adapter->dev) {
\t\thdd_err("adapter is NULL");
\t\treturn;
\t}""",
            ),
        ],
    )

    # 14. wlan_hdd_wext.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_wext.c",
        "COS17_R7_W2_HDD_WEXT_FIX",
        "wlan_hdd_wext.c: fix PNO SSID OOB read, WE_GET_11W_INFO NULL/mode, arg bounds, uninit stack, filter shift UB",
        [
            # 14A
            (
                """static int wlan_hdd_write_suspend_resume_stats(struct hdd_context *hdd_ctx,
\t\t\t\t\t       char *buffer, uint16_t max_len)
{
\tint ret;
\tQDF_STATUS status;""",
                """/* COS17_R7_W2_HDD_WEXT_FIX */
static int wlan_hdd_write_suspend_resume_stats(struct hdd_context *hdd_ctx,
\t\t\t\t\t       char *buffer, uint16_t max_len)
{
\tint ret, wow_len = 0;
\tQDF_STATUS status;""",
            ),
            (
                """\tstatus = ucfg_mc_cp_stats_write_wow_stats(hdd_ctx->psoc,
\t\t\t\t\t\t  &buffer[ret], max_len - ret,
\t\t\t\t\t\t  &ret);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to get WoW stats");
\t\treturn qdf_status_to_os_return(status);
\t}

\treturn ret;""",
                """\tstatus = ucfg_mc_cp_stats_write_wow_stats(hdd_ctx->psoc,
\t\t\t\t\t\t  &buffer[ret], max_len - ret,
\t\t\t\t\t\t  &wow_len);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\thdd_err("Failed to get WoW stats");
\t\treturn qdf_status_to_os_return(status);
\t}

\treturn ret + wow_len;""",
            ),
            # 14B
            (
                """\tcase WE_NEIGHBOR_REPORT_REQUEST:
\t{
\t\ttRrmNeighborReq request;
\t\ttRrmNeighborRspCallbackInfo callback;""",
                """\tcase WE_NEIGHBOR_REPORT_REQUEST:
\t{
\t\ttRrmNeighborReq request = {0};
\t\ttRrmNeighborRspCallbackInfo callback = {0};""",
            ),
            # 14C
            (
                """\tQDF_STATUS status;
\tuint8_t value;""",
                """\tQDF_STATUS status;
\tuint8_t value = 0;""",
            ),
            (
                """\t\tuint32_t i;
\t\tenum qca_wlan_ac_type duration[QCA_WLAN_AC_ALL];""",
                """\t\tuint32_t i;
\t\tenum qca_wlan_ac_type duration[QCA_WLAN_AC_ALL] = {0};""",
            ),
            (
                """#ifdef FEATURE_WLAN_TDLS
\tcase WE_GET_TDLS_PEERS:
\t{
\t\twrqu->data.length =
\t\t\twlan_hdd_tdls_get_all_peers(adapter, extra,
\t\t\t\t\t\t    WE_MAX_STR_LEN) + 1;
\t\tbreak;
\t}
#endif
#ifdef WLAN_FEATURE_11W
\tcase WE_GET_11W_INFO:
\t{
\t\tstruct csr_roam_profile *roam_profile =
\t\t\thdd_roam_profile(adapter);

\t\thdd_debug("WE_GET_11W_ENABLED = %d",
\t\t       roam_profile->MFPEnabled);

\t\tsnprintf(extra, WE_MAX_STR_LEN,
\t\t\t "\\n BSSID %02X:%02X:%02X:%02X:%02X:%02X, Is PMF Assoc? %d"
\t\t\t "\\n Number of Unprotected Disassocs %d"
\t\t\t "\\n Number of Unprotected Deauths %d",
\t\t\t roam_profile->BSSIDs.bssid->bytes[0],
\t\t\t roam_profile->BSSIDs.bssid->bytes[1],
\t\t\t roam_profile->BSSIDs.bssid->bytes[2],
\t\t\t roam_profile->BSSIDs.bssid->bytes[3],
\t\t\t roam_profile->BSSIDs.bssid->bytes[4],
\t\t\t roam_profile->BSSIDs.bssid->bytes[5],
\t\t\t roam_profile->MFPEnabled,
\t\t\t adapter->hdd_stats.hdd_pmf_stats.
\t\t\t num_unprot_disassoc_rx,
\t\t\t adapter->hdd_stats.hdd_pmf_stats.
\t\t\t num_unprot_deauth_rx);

\t\twrqu->data.length = strlen(extra) + 1;
\t\tbreak;
\t}
#endif""",
                """#ifdef FEATURE_WLAN_TDLS
\tcase WE_GET_TDLS_PEERS:
\t{
\t\tint peer_len = wlan_hdd_tdls_get_all_peers(adapter, extra,
\t\t\t\t\t\t\t   WE_MAX_STR_LEN);
\t\tif (peer_len < 0)
\t\t\treturn peer_len;
\t\twrqu->data.length = peer_len + 1;
\t\tbreak;
\t}
#endif
#ifdef WLAN_FEATURE_11W
\tcase WE_GET_11W_INFO:
\t{
\t\tstruct csr_roam_profile *roam_profile;
\t\tuint8_t zero_bssid[QDF_MAC_ADDR_SIZE] = {0};
\t\tconst uint8_t *bssid_bytes = zero_bssid;

\t\tif (adapter->device_mode != QDF_STA_MODE &&
\t\t    adapter->device_mode != QDF_P2P_CLIENT_MODE)
\t\t\treturn -EOPNOTSUPP;

\t\troam_profile = hdd_roam_profile(adapter);
\t\tif (roam_profile->BSSIDs.numOfBSSIDs &&
\t\t    roam_profile->BSSIDs.bssid)
\t\t\tbssid_bytes = roam_profile->BSSIDs.bssid->bytes;

\t\thdd_debug("WE_GET_11W_ENABLED = %d",
\t\t       roam_profile->MFPEnabled);

\t\tscnprintf(extra, WE_MAX_STR_LEN,
\t\t\t "\\n BSSID %02X:%02X:%02X:%02X:%02X:%02X, Is PMF Assoc? %d"
\t\t\t "\\n Number of Unprotected Disassocs %d"
\t\t\t "\\n Number of Unprotected Deauths %d",
\t\t\t bssid_bytes[0], bssid_bytes[1], bssid_bytes[2],
\t\t\t bssid_bytes[3], bssid_bytes[4], bssid_bytes[5],
\t\t\t roam_profile->MFPEnabled,
\t\t\t adapter->hdd_stats.hdd_pmf_stats.
\t\t\t num_unprot_disassoc_rx,
\t\t\t adapter->hdd_stats.hdd_pmf_stats.
\t\t\t num_unprot_deauth_rx);

\t\twrqu->data.length = strlen(extra) + 1;
\t\tbreak;
\t}
#endif""",
            ),
            # 14D
            (
                """\tcase WE_SET_REASSOC_TRIGGER:
\t{
\t\tstruct hdd_adapter *adapter = WLAN_HDD_GET_PRIV_PTR(dev);
\t\ttSirMacAddr bssid;
\t\tuint32_t roam_id = INVALID_ROAM_ID;
\t\tuint8_t operating_ch =
\t\t\twlan_reg_freq_to_chan(
\t\t\t\thdd_ctx->pdev,
\t\t\t\tadapter->session.station.conn_info.chan_freq);
\t\ttCsrRoamModifyProfileFields mod_fields;

\t\tsme_get_modify_profile_fields(mac_handle, adapter->vdev_id,
\t\t\t\t\t      &mod_fields);
\t\tif (roaming_offload_enabled(hdd_ctx)) {""",
                """\tcase WE_SET_REASSOC_TRIGGER:
\t{
\t\tstruct hdd_adapter *adapter = WLAN_HDD_GET_PRIV_PTR(dev);
\t\ttSirMacAddr bssid;
\t\tuint32_t roam_id = INVALID_ROAM_ID;
\t\tuint8_t operating_ch;
\t\ttCsrRoamModifyProfileFields mod_fields = {0};

\t\tif ((adapter->device_mode != QDF_STA_MODE &&
\t\t     adapter->device_mode != QDF_P2P_CLIENT_MODE) ||
\t\t    !mac_handle)
\t\t\treturn -EINVAL;

\t\toperating_ch = wlan_reg_freq_to_chan(
\t\t\t\thdd_ctx->pdev,
\t\t\t\tadapter->session.station.conn_info.chan_freq);

\t\tif (QDF_IS_STATUS_ERROR(sme_get_modify_profile_fields(
\t\t\t\t\tmac_handle, adapter->vdev_id,
\t\t\t\t\t&mod_fields)))
\t\t\treturn -EINVAL;
\t\tif (roaming_offload_enabled(hdd_ctx)) {""",
            ),
            # 14E (part 1: WE_P2P_NOA_CMD)
            (
                """\tcase WE_P2P_NOA_CMD:
\t{
\t\tstruct p2p_app_set_ps p2p_noa;

\t\tif (adapter->device_mode != QDF_P2P_GO_MODE) {
\t\t\thdd_err("Setting NoA is not allowed in Device mode %s(%d)",
\t\t\t\tqdf_opmode_str(adapter->device_mode),
\t\t\t\tadapter->device_mode);
\t\t\treturn -EINVAL;
\t\t}

\t\tp2p_noa.opp_ps = apps_args[0];""",
                """\tcase WE_P2P_NOA_CMD:
\t{
\t\tstruct p2p_app_set_ps p2p_noa = {0};

\t\tif (num_args < 7)
\t\t\treturn -EINVAL;

\t\tif (adapter->device_mode != QDF_P2P_GO_MODE) {
\t\t\thdd_err("Setting NoA is not allowed in Device mode %s(%d)",
\t\t\t\tqdf_opmode_str(adapter->device_mode),
\t\t\t\tadapter->device_mode);
\t\t\treturn -EINVAL;
\t\t}

\t\tp2p_noa.opp_ps = apps_args[0];""",
            ),
            # 14E (part 2: MTRACE, POLICY_MANAGER_CINFO, UNIT_TEST)
            (
                """\tcase WE_MTRACE_SELECTIVE_MODULE_LOG_ENABLE_CMD:
\t{
\t\thdd_debug("SELECTIVE_MODULE_LOG %d arg1 %d arg2",
\t\t\t   apps_args[0], apps_args[1]);
\t\tqdf_trace_enable(apps_args[0], apps_args[1]);
\t}
\tbreak;

\tcase WE_MTRACE_DUMP_CMD:
\t{
\t\thdd_debug("MTRACE_DUMP code %d session %d count %d bitmask_of_module %d ",
\t\t\t   apps_args[0], apps_args[1],
\t\t\t   apps_args[2], apps_args[3]);
\t\tqdf_trace_dump_all((void *)mac_handle, apps_args[0],
\t\t\t\t   apps_args[1], apps_args[2],
\t\t\t\t   apps_args[3]);

\t}
\tbreak;

\tcase WE_POLICY_MANAGER_CINFO_CMD:
\t{
\t\tstruct policy_mgr_conc_connection_info *conn_info;
\t\tuint32_t i = 0, len = 0;

\t\thdd_info("<iwpriv wlan0 pm_cinfo> is called");
\t\tconn_info = policy_mgr_get_conn_info(&len);
\t\tpr_info("+--------------------------+\\n");
\t\tfor (i = 0; i < len; i++) {
\t\t\tif (!conn_info->in_use)
\t\t\t\tcontinue;

\t\t\tpr_info("|table_index[%d]\\t\\t\\n", i);
\t\t\tpr_info("|\\t|vdev_id - %-10d|\\n", conn_info->vdev_id);
\t\t\tpr_info("|\\t|freq    - %-10d|\\n", conn_info->freq);
\t\t\tpr_info("|\\t|bw      - %-10d|\\n", conn_info->bw);
\t\t\tpr_info("|\\t|mode    - %-10d|\\n", conn_info->mode);
\t\t\tpr_info("|\\t|mac_id  - %-10d|\\n", conn_info->mac);
\t\t\tpr_info("|\\t|in_use  - %-10d|\\n", conn_info->in_use);
\t\t\tpr_info("+--------------------------+\\n");
\t\t\tconn_info++;
\t\t}

\t\tpr_info("|\\t|current state dbs - %-10d|\\n",
\t\t\tpolicy_mgr_is_current_hwmode_dbs(hdd_ctx->psoc));
\t}
\tbreak;

\tcase WE_UNIT_TEST_CMD:
\t{
\t\tQDF_STATUS status;
\t\tuint8_t vdev_id = 0;

\t\tif ((apps_args[0] < WLAN_MODULE_ID_MIN) ||
\t\t    (apps_args[0] >= WLAN_MODULE_ID_MAX)) {
\t\t\thdd_err_rl("Invalid MODULE ID %d", apps_args[0]);
\t\t\treturn -EINVAL;
\t\t}
\t\tif ((apps_args[1] > (WMA_MAX_NUM_ARGS)) ||
\t\t    (apps_args[1] < 0)) {
\t\t\thdd_err_rl("Too Many/Few args %d", apps_args[1]);
\t\t\treturn -EINVAL;
\t\t}""",
                """\tcase WE_MTRACE_SELECTIVE_MODULE_LOG_ENABLE_CMD:
\t{
\t\tif (num_args < 2)
\t\t\treturn -EINVAL;
\t\thdd_debug("SELECTIVE_MODULE_LOG %d arg1 %d arg2",
\t\t\t   apps_args[0], apps_args[1]);
\t\tqdf_trace_enable(apps_args[0], apps_args[1]);
\t}
\tbreak;

\tcase WE_MTRACE_DUMP_CMD:
\t{
\t\tif (num_args < 4)
\t\t\treturn -EINVAL;
\t\thdd_debug("MTRACE_DUMP code %d session %d count %d bitmask_of_module %d ",
\t\t\t   apps_args[0], apps_args[1],
\t\t\t   apps_args[2], apps_args[3]);
\t\tqdf_trace_dump_all((void *)mac_handle, apps_args[0],
\t\t\t\t   apps_args[1], apps_args[2],
\t\t\t\t   apps_args[3]);

\t}
\tbreak;

\tcase WE_POLICY_MANAGER_CINFO_CMD:
\t{
\t\tstruct policy_mgr_conc_connection_info *conn_info;
\t\tuint32_t i = 0, len = 0;

\t\thdd_info("<iwpriv wlan0 pm_cinfo> is called");
\t\tconn_info = policy_mgr_get_conn_info(&len);
\t\tif (!conn_info)
\t\t\treturn -EINVAL;
\t\tpr_info("+--------------------------+\\n");
\t\tfor (i = 0; i < len; i++) {
\t\t\tif (!conn_info[i].in_use)
\t\t\t\tcontinue;

\t\t\tpr_info("|table_index[%d]\\t\\t\\n", i);
\t\t\tpr_info("|\\t|vdev_id - %-10d|\\n", conn_info[i].vdev_id);
\t\t\tpr_info("|\\t|freq    - %-10d|\\n", conn_info[i].freq);
\t\t\tpr_info("|\\t|bw      - %-10d|\\n", conn_info[i].bw);
\t\t\tpr_info("|\\t|mode    - %-10d|\\n", conn_info[i].mode);
\t\t\tpr_info("|\\t|mac_id  - %-10d|\\n", conn_info[i].mac);
\t\t\tpr_info("|\\t|in_use  - %-10d|\\n", conn_info[i].in_use);
\t\t\tpr_info("+--------------------------+\\n");
\t\t}

\t\tpr_info("|\\t|current state dbs - %-10d|\\n",
\t\t\tpolicy_mgr_is_current_hwmode_dbs(hdd_ctx->psoc));
\t}
\tbreak;

\tcase WE_UNIT_TEST_CMD:
\t{
\t\tQDF_STATUS status;
\t\tuint8_t vdev_id = 0;

\t\tif (num_args < 2)
\t\t\treturn -EINVAL;
\t\tif ((apps_args[0] < WLAN_MODULE_ID_MIN) ||
\t\t    (apps_args[0] >= WLAN_MODULE_ID_MAX)) {
\t\t\thdd_err_rl("Invalid MODULE ID %d", apps_args[0]);
\t\t\treturn -EINVAL;
\t\t}
\t\tif ((apps_args[1] > (WMA_MAX_NUM_ARGS)) ||
\t\t    (apps_args[1] < 0) || (num_args - 2 < apps_args[1])) {
\t\t\thdd_err_rl("Too Many/Few args %d", apps_args[1]);
\t\t\treturn -EINVAL;
\t\t}""",
            ),
            # 14E (part 3: WE_SET_PKTLOG & WE_MAC_PWR_DEBUG_CMD)
            (
                """\t\tif (num_args < 1 || num_args > 2) {
\t\t\thdd_err("pktlog: either 1 or 2 parameters are required");
\t\t\treturn -EINVAL;
\t\t}

\t\tret = hdd_process_pktlog_command(hdd_ctx, apps_args[0],
\t\t\t\t\t\t   apps_args[1]);
\t\tif (ret)
\t\t\treturn ret;
\t\tbreak;
\t}
\tcase WE_MAC_PWR_DEBUG_CMD:
\t{
\t\tstruct sir_mac_pwr_dbg_cmd mac_pwr_dbg_args;""",
                """\t\tif (num_args < 1 || num_args > 2) {
\t\t\thdd_err("pktlog: either 1 or 2 parameters are required");
\t\t\treturn -EINVAL;
\t\t}

\t\tret = hdd_process_pktlog_command(hdd_ctx, apps_args[0],
\t\t\t\t\t\t (num_args == 2) ?
\t\t\t\t\t\t apps_args[1] : 0);
\t\tif (ret)
\t\t\treturn ret;
\t\tbreak;
\t}
\tcase WE_MAC_PWR_DEBUG_CMD:
\t{
\t\tstruct sir_mac_pwr_dbg_cmd mac_pwr_dbg_args = {0};""",
            ),
            # 14E (part 4: WE_SET_TXRX_STATS)
            (
                """\tcase WE_SET_TXRX_STATS:
\t{
\t\treq.stats = apps_args[0];
\t\t/* default value of secondary parameter is 0(mac_id) */
\t\treq.mac_id = apps_args[1];

\t\thdd_debug("WE_SET_TXRX_STATS stats cmd: %d mac_id: %d",
\t\t\t\treq.stats, req.mac_id);
\t\tif (qdf_unlikely(!soc)) {
\t\t\thdd_err("soc is NULL");
\t\t\treturn -EINVAL;
\t\t}

\t\tif (apps_args[0] == CDP_TXRX_STATS_28) {
\t\t\tif (sta_ctx->conn_info.is_authenticated) {""",
                """\tcase WE_SET_TXRX_STATS:
\t{
\t\tif (num_args < 1)
\t\t\treturn -EINVAL;
\t\treq.stats = apps_args[0];
\t\t/* default value of secondary parameter is 0(mac_id) */
\t\treq.mac_id = (num_args >= 2) ? apps_args[1] : 0;

\t\thdd_debug("WE_SET_TXRX_STATS stats cmd: %d mac_id: %d",
\t\t\t\treq.stats, req.mac_id);
\t\tif (qdf_unlikely(!soc)) {
\t\t\thdd_err("soc is NULL");
\t\t\treturn -EINVAL;
\t\t}

\t\tif (apps_args[0] == CDP_TXRX_STATS_28 &&
\t\t    (adapter->device_mode == QDF_STA_MODE ||
\t\t     adapter->device_mode == QDF_P2P_CLIENT_MODE)) {
\t\t\tif (sta_ctx->conn_info.is_authenticated) {""",
            ),
            # 14E (part 5: WE_SET_THERMAL_THROTTLE_CFG)
            (
                """\t\tQDF_STATUS status;
\t\tstruct thermal_mitigation_params therm_cfg_params;
\t\tstruct wlan_fwol_thermal_temp thermal_temp = {0};""",
                """\t\tQDF_STATUS status;
\t\tstruct thermal_mitigation_params therm_cfg_params = {0};
\t\tstruct wlan_fwol_thermal_temp thermal_temp = {0};""",
            ),
            # 14E (part 6: iw_hdd_set_var_ints_getnone clamp)
            (
                """\tnum_args = u_priv_wrqu.data.length;
\tif (num_args > MAX_VAR_ARGS)
\t\tnum_args = MAX_VAR_ARGS;""",
                """\tnum_args = u_priv_wrqu.data.length;
\tif (num_args > MAX_VAR_ARGS) {
\t\tnum_args = MAX_VAR_ARGS;
\t\tu_priv_wrqu.data.length = num_args;
\t}""",
            ),
            # 14F: __iw_add_tspec
            (
                """\t/* we must be associated in order to add a tspec */
\tif (eConnectionState_Associated != sta_ctx->conn_info.conn_state) {""",
                """\tif (adapter->device_mode != QDF_STA_MODE &&
\t    adapter->device_mode != QDF_P2P_CLIENT_MODE)
\t\treturn -EOPNOTSUPP;

\t/* we must be associated in order to add a tspec */
\tif (eConnectionState_Associated != sta_ctx->conn_info.conn_state) {""",
            ),
            (
                """\t/* validate the TID */
\tif (params[HDD_WLAN_WMM_PARAM_TID] > 7) {
\t\t/* out of range */
\t\t*wmm_status = HDD_WLAN_WMM_STATUS_SETUP_FAILED_BAD_PARAM;
\t\treturn 0;
\t}""",
                """\t/* validate the TID */
\tif (params[HDD_WLAN_WMM_PARAM_TID] < 0 ||
\t    params[HDD_WLAN_WMM_PARAM_TID] > 7) {
\t\t/* out of range */
\t\t*wmm_status = HDD_WLAN_WMM_STATUS_SETUP_FAILED_BAD_PARAM;
\t\treturn 0;
\t}""",
            ),
            (
                """\t/* validate the user priority */
\tif (params[HDD_WLAN_WMM_PARAM_USER_PRIORITY] >= SME_QOS_WMM_UP_MAX) {
\t\t/* out of range */
\t\t*wmm_status = HDD_WLAN_WMM_STATUS_SETUP_FAILED_BAD_PARAM;
\t\treturn 0;
\t}
\ttspec.ts_info.up = params[HDD_WLAN_WMM_PARAM_USER_PRIORITY];""",
                """\t/* validate the user priority */
\tif (params[HDD_WLAN_WMM_PARAM_USER_PRIORITY] < 0 ||
\t    params[HDD_WLAN_WMM_PARAM_USER_PRIORITY] >= SME_QOS_WMM_UP_MAX) {
\t\t/* out of range */
\t\t*wmm_status = HDD_WLAN_WMM_STATUS_SETUP_FAILED_BAD_PARAM;
\t\treturn 0;
\t}
\ttspec.ts_info.up = params[HDD_WLAN_WMM_PARAM_USER_PRIORITY];""",
            ),
            # 14G: __iw_set_host_offload
            (
                """\tret = hdd_check_private_wext_control(hdd_ctx, info);
\tif (0 != ret)
\t\treturn ret;

\tif (!hdd_conn_is_connected(WLAN_HDD_GET_STATION_CTX_PTR(adapter))) {
\t\thdd_err("dev is not in CONNECTED state, ignore!!!");
\t\treturn -EINVAL;
\t}""",
                """\tret = hdd_check_private_wext_control(hdd_ctx, info);
\tif (0 != ret)
\t\treturn ret;

\tif (wrqu->data.length != sizeof(*user_request)) {
\t\thdd_err("Invalid length %d", wrqu->data.length);
\t\treturn -EINVAL;
\t}

\tif (adapter->device_mode != QDF_STA_MODE &&
\t    adapter->device_mode != QDF_P2P_CLIENT_MODE)
\t\treturn -EOPNOTSUPP;

\tif (!hdd_conn_is_connected(WLAN_HDD_GET_STATION_CTX_PTR(adapter))) {
\t\thdd_err("dev is not in CONNECTED state, ignore!!!");
\t\treturn -EINVAL;
\t}""",
            ),
            # 14H: packet_filter_params
            (
                """\tmax_params_size = HDD_MAX_CMP_PER_PACKET_FILTER *
\t\t\t\t\tsizeof(struct pkt_filter_param_cfg);

\tif (length < sizeof(struct pkt_filter_cfg) - max_params_size) {
\t\thdd_err("Less than minimum number of arguments needed");
\t\treturn false;
\t}

\trcvd_params_size = request->num_params *
\t\t\t\t\tsizeof(struct pkt_filter_param_cfg);""",
                """\tmax_params_size = HDD_MAX_CMP_PER_PACKET_FILTER *
\t\t\t\t\tsizeof(struct pkt_filter_param_cfg);

\tif (length < sizeof(struct pkt_filter_cfg) - max_params_size) {
\t\thdd_err("Less than minimum number of arguments needed");
\t\treturn false;
\t}

\tif (request->num_params > HDD_MAX_CMP_PER_PACKET_FILTER) {
\t\thdd_err("Invalid num_params %u", request->num_params);
\t\treturn false;
\t}

\trcvd_params_size = request->num_params *
\t\t\t\t\tsizeof(struct pkt_filter_param_cfg);""",
            ),
            (
                """\tif (!validate_packet_filter_params_size(request, priv_data.length)) {
\t\thdd_err("Invalid priv data length %d", priv_data.length);
\t\tqdf_mem_free(request);
\t\treturn -EINVAL;
\t}

\tif (request->filter_action == HDD_RCV_FILTER_SET)
\t\thdd_ctx->user_configured_pkt_filter_rules |=
\t\t\t\t\t1 << request->filter_id;
\telse if (request->filter_action == HDD_RCV_FILTER_CLEAR)
\t\thdd_ctx->user_configured_pkt_filter_rules &=
\t\t\t\t\t~(1 << request->filter_id);

\tret = wlan_hdd_set_filter(hdd_ctx, request, adapter->vdev_id);

\tqdf_mem_free(request);
\thdd_exit();
\treturn ret;""",
                """\tif (!validate_packet_filter_params_size(request, priv_data.length) ||
\t    request->filter_id >=
\t    BITS_PER_TYPE(hdd_ctx->user_configured_pkt_filter_rules)) {
\t\thdd_err("Invalid priv data length %d or filter_id %u",
\t\t\tpriv_data.length, request->filter_id);
\t\tqdf_mem_free(request);
\t\treturn -EINVAL;
\t}

\tret = wlan_hdd_set_filter(hdd_ctx, request, adapter->vdev_id);
\tif (!ret) {
\t\tif (request->filter_action == HDD_RCV_FILTER_SET)
\t\t\thdd_ctx->user_configured_pkt_filter_rules |=
\t\t\t\t(int)(1U << request->filter_id);
\t\telse if (request->filter_action == HDD_RCV_FILTER_CLEAR)
\t\t\thdd_ctx->user_configured_pkt_filter_rules &=
\t\t\t\t~(int)(1U << request->filter_id);
\t}

\tqdf_mem_free(request);
\thdd_exit();
\treturn ret;""",
            ),
            # 14I: found_pref_network_cb & __iw_set_pno
            (
                """\twdev = osif_priv->wdev;
\tif (!wdev) {
\t\thdd_err("wdev is null");
\t\treturn;
\t}""",
                """\twdev = osif_priv->wdev;
\tif (!wdev || !wdev->netdev) {
\t\thdd_err("wdev is null");
\t\treturn;
\t}""",
            ),
            (
                """\tint ret = 0;
\tint offset;
\tchar *ptr, *data;""",
                """\tint ret = 0;
\tint offset = 0;
\tchar *ptr, *data;""",
            ),
            (
                """\tptr += offset;

\tif (1 != sscanf(ptr, " %hhu %n", &value, &offset)) {
\t\thdd_err("PNO count input not valid %s", ptr);
\t\tret = -EINVAL;
\t\tgoto exit;
\t}
\treq.networks_cnt = value;""",
                """\tptr += offset;

\tif (1 != sscanf(ptr, " %hhu %n", &value, &offset)) {
\t\thdd_err("PNO count input not valid %s", ptr);
\t\tret = -EINVAL;
\t\tgoto exit;
\t}
\tqdf_mem_zero(&req, sizeof(req));
\treq.networks_cnt = value;""",
            ),
            (
                """\t\t/* Advance to SSID */
\t\tptr += offset;

\t\tmemcpy(req.networks_list[i].ssid.ssid, ptr,
\t\t       req.networks_list[i].ssid.length);
\t\tptr += req.networks_list[i].ssid.length;""",
                """\t\t/* Advance to SSID */
\t\tptr += offset;

\t\tif (ptr > data + wrqu->data.length ||
\t\t    (size_t)(data + wrqu->data.length - ptr) <
\t\t    req.networks_list[i].ssid.length) {
\t\t\thdd_err("PNO SSID len %u exceeds input buffer",
\t\t\t\treq.networks_list[i].ssid.length);
\t\t\tret = -EINVAL;
\t\t\tgoto exit;
\t\t}

\t\tmemcpy(req.networks_list[i].ssid.ssid, ptr,
\t\t       req.networks_list[i].ssid.length);
\t\tptr += req.networks_list[i].ssid.length;""",
            ),
            (
                """\twlan_pdev_obj_lock(hdd_ctx->pdev);
\tpsoc = wlan_pdev_get_psoc(hdd_ctx->pdev);
\twlan_pdev_obj_unlock(hdd_ctx->pdev);
\tucfg_scan_register_pno_cb(psoc,
\t\tfound_pref_network_cb, NULL);""",
                """\twlan_pdev_obj_lock(hdd_ctx->pdev);
\tpsoc = wlan_pdev_get_psoc(hdd_ctx->pdev);
\twlan_pdev_obj_unlock(hdd_ctx->pdev);
\tif (!psoc) {
\t\tret = -EINVAL;
\t\tgoto exit;
\t}
\tucfg_scan_register_pno_cb(psoc,
\t\tfound_pref_network_cb, NULL);""",
            ),
            # 14J: __iw_set_band_config & __iw_set_two_ints_getnone
            (
                """\tif (!capable(CAP_NET_ADMIN)) {
\t\thdd_err("permission check failed");
\t\treturn -EPERM;
\t}

\thdd_ctx = WLAN_HDD_GET_CTX(adapter);
\tret = hdd_check_private_wext_control(hdd_ctx, info);
\tif (0 != ret)
\t\treturn ret;

\treturn hdd_reg_set_band(dev, value[0]);""",
                """\tif (!capable(CAP_NET_ADMIN)) {
\t\thdd_err("permission check failed");
\t\treturn -EPERM;
\t}

\thdd_ctx = WLAN_HDD_GET_CTX(adapter);
\tret = wlan_hdd_validate_context(hdd_ctx);
\tif (0 != ret)
\t\treturn ret;

\tret = hdd_check_private_wext_control(hdd_ctx, info);
\tif (0 != ret)
\t\treturn ret;

\treturn hdd_reg_set_band(dev, value[0]);""",
            ),
            (
                """\t\tret = wma_cli_set_command(adapter->vdev_id,
\t\t\t\t\t  WMI_STA_SMPS_PARAM_CMDID,
\t\t\t\t\t  value[1] << WMA_SMPS_PARAM_VALUE_S
\t\t\t\t\t      | value[2],
\t\t\t\t\t  VDEV_CMD);""",
                """\t\tret = wma_cli_set_command(
\t\t\tadapter->vdev_id,
\t\t\tWMI_STA_SMPS_PARAM_CMDID,
\t\t\t((uint32_t)value[1] << WMA_SMPS_PARAM_VALUE_S) |
\t\t\t(uint32_t)value[2],
\t\t\tVDEV_CMD);""",
            ),
            (
                """\tcase WE_SET_MON_MODE_CHAN:
\t\tif (value[1] > 256)
\t\t\tret = wlan_hdd_set_mon_chan(adapter, value[1],
\t\t\t\t\t\t    value[2]);
\t\telse
\t\t\tret = wlan_hdd_set_mon_chan(
\t\t\t\t\t\tadapter,
\t\t\t\t\t\twlan_reg_legacy_chan_to_freq(
\t\t\t\t\t\thdd_ctx->pdev, value[1]),
\t\t\t\t\t\tvalue[2]);
\t\tbreak;""",
                """\tcase WE_SET_MON_MODE_CHAN:
\t\tif (value[1] < 0)
\t\t\treturn -EINVAL;
\t\tif (value[1] > 256)
\t\t\tret = wlan_hdd_set_mon_chan(adapter, value[1],
\t\t\t\t\t\t    value[2]);
\t\telse
\t\t\tret = wlan_hdd_set_mon_chan(
\t\t\t\t\t\tadapter,
\t\t\t\t\t\twlan_reg_legacy_chan_to_freq(
\t\t\t\t\t\thdd_ctx->pdev, value[1]),
\t\t\t\t\t\tvalue[2]);
\t\tbreak;""",
            ),
        ],
    )

    # 15. wlan_hdd_wmm.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_wmm.c",
        "COS17_R7_W2_HDD_WMM_FIX",
        "wlan_hdd_wmm.c: fix qos_context UAF/double-free/leaks, ptr[9] OOB read, and TX classify_pkt skb OOB",
        [
            # 15A (part 1): hdd_wmm_free_context + helper
            (
                """\tif (unlikely((!qos_context) ||
\t\t     (HDD_WMM_CTX_MAGIC != qos_context->magic))) {
\t\t/* must have been freed in another thread */
\t\treturn;
\t}
\t/* get pointer to the adapter context */
\tadapter = qos_context->adapter;

\t/* take the mutex since we're manipulating the context list */
\tmutex_lock(&adapter->hdd_wmm_status.mutex);

\t/* make sure nobody thinks this is a valid context */
\tqos_context->magic = 0;

\t/* unlink the context */
\tlist_del(&qos_context->node);

\t/* done manipulating the list */
\tmutex_unlock(&adapter->hdd_wmm_status.mutex);

\t/* reclaim memory */
\tqdf_mem_free(qos_context);

}""",
                """\t/* COS17_R7_W2_HDD_WMM_FIX */
\tif (unlikely((!qos_context) ||
\t\t     (HDD_WMM_CTX_MAGIC != qos_context->magic))) {
\t\t/* must have been freed in another thread */
\t\treturn;
\t}
\t/* get pointer to the adapter context */
\tadapter = qos_context->adapter;

\t/* take the mutex since we're manipulating the context list */
\tmutex_lock(&adapter->hdd_wmm_status.mutex);

\tif (unlikely(HDD_WMM_CTX_MAGIC != qos_context->magic)) {
\t\tmutex_unlock(&adapter->hdd_wmm_status.mutex);
\t\treturn;
\t}

\t/* make sure nobody thinks this is a valid context */
\tqos_context->magic = 0;

\t/* unlink the context */
\tlist_del(&qos_context->node);

\t/* done manipulating the list */
\tmutex_unlock(&adapter->hdd_wmm_status.mutex);

\t/* reclaim memory */
\tqdf_mem_free(qos_context);
}

static void hdd_wmm_set_context_status(struct hdd_adapter *adapter,
\t\t\t\t       struct hdd_wmm_qos_context *target,
\t\t\t\t       hdd_wlan_wmm_status_e status)
{
\tstruct hdd_wmm_qos_context *qos_context;

\tmutex_lock(&adapter->hdd_wmm_status.mutex);
\tlist_for_each_entry(qos_context,
\t\t\t    &adapter->hdd_wmm_status.context_list, node) {
\t\tif (qos_context == target &&
\t\t    qos_context->magic == HDD_WMM_CTX_MAGIC) {
\t\t\tqos_context->status = status;
\t\t\tbreak;
\t\t}
\t}
\tmutex_unlock(&adapter->hdd_wmm_status.mutex);
}""",
            ),
            # 15B: hdd_wmmps_helper OOB read
            (
                """\tif (!ptr) {
\t\thdd_err("ptr is NULL");
\t\treturn -EINVAL;
\t}
\t/* convert ASCII to integer */
\tadapter->configured_psb = ptr[9] - '0';""",
                """\tif (!ptr || strlen(ptr) < 10) {
\t\thdd_err("ptr is NULL or too short");
\t\treturn -EINVAL;
\t}
\t/* convert ASCII to integer */
\tadapter->configured_psb = ptr[9] - '0';""",
            ),
            # 15C (part 1): __hdd_wmm_do_implicit_qos
            (
                """\thdd_ctx = WLAN_HDD_GET_CTX(adapter);
\tif (wlan_hdd_validate_context(hdd_ctx))
\t\treturn;""",
                """\thdd_ctx = WLAN_HDD_GET_CTX(adapter);
\tif (wlan_hdd_validate_context(hdd_ctx)) {
\t\tqos_context->magic = 0;
\t\tqdf_mem_free(qos_context);
\t\treturn;
\t}""",
            ),
            # 15C (part 2): hdd_wmm_do_implicit_qos
            (
                """\tif (osif_vdev_sync_op_start(qos_ctx->adapter->dev, &vdev_sync))
\t\treturn;""",
                """\tif (osif_vdev_sync_op_start(qos_ctx->adapter->dev, &vdev_sync)) {
\t\tqos_ctx->magic = 0;
\t\tqdf_mem_free(qos_ctx);
\t\treturn;
\t}""",
            ),
            # 15A (part 2): hdd_wmm_adapter_close
            (
                """\t/* free any context records that we still have linked */
\twhile (!list_empty(&adapter->hdd_wmm_status.context_list)) {
\t\tqos_context =
\t\t\tlist_first_entry(&adapter->hdd_wmm_status.context_list,
\t\t\t\t\t struct hdd_wmm_qos_context, node);

\t\thdd_wmm_disable_inactivity_timer(qos_context);

\t\tif (qos_context->handle == HDD_WMM_HANDLE_IMPLICIT
\t\t\t&& qos_context->magic == HDD_WMM_CTX_MAGIC)
\t\t\tcds_flush_work(&qos_context->implicit_qos_work);

\t\thdd_wmm_free_context(qos_context);
\t}""",
                """\t/* free any context records that we still have linked */
\twhile (1) {
\t\tmutex_lock(&adapter->hdd_wmm_status.mutex);
\t\tif (list_empty(&adapter->hdd_wmm_status.context_list)) {
\t\t\tmutex_unlock(&adapter->hdd_wmm_status.mutex);
\t\t\tbreak;
\t\t}
\t\tqos_context =
\t\t\tlist_first_entry(&adapter->hdd_wmm_status.context_list,
\t\t\t\t\t struct hdd_wmm_qos_context, node);
\t\tqos_context->magic = 0;
\t\tlist_del(&qos_context->node);
\t\tmutex_unlock(&adapter->hdd_wmm_status.mutex);

\t\thdd_wmm_disable_inactivity_timer(qos_context);

\t\tif (qos_context->handle == HDD_WMM_HANDLE_IMPLICIT)
\t\t\tcds_flush_work(&qos_context->implicit_qos_work);

\t\tqdf_mem_free(qos_context);
\t}""",
            ),
            # 15D: hdd_wmm_classify_pkt skb_headlen bounds
            (
                """\tunsigned char dscp;
\tunsigned char tos;
\tunion generic_ethhdr *eth_hdr;
\tstruct iphdr *ip_hdr;
\tstruct ipv6hdr *ipv6hdr;
\tunsigned char *pkt;

\t/* this code is executed for every packet therefore
\t * all debug code is kept conditional
\t */

#ifdef HDD_WMM_DEBUG
\thdd_enter();
#endif /* HDD_WMM_DEBUG */

\tpkt = skb->data;
\teth_hdr = (union generic_ethhdr *)pkt;

#ifdef HDD_WMM_DEBUG
\thdd_debug("proto is 0x%04x", skb->protocol);
#endif /* HDD_WMM_DEBUG */

\tif (eth_hdr->eth_II.h_proto == htons(ETH_P_IP)) {
\t\t/* case 1: Ethernet II IP packet */
\t\tip_hdr = (struct iphdr *)&pkt[sizeof(eth_hdr->eth_II)];
\t\ttos = ip_hdr->tos;
#ifdef HDD_WMM_DEBUG
\t\thdd_debug("Ethernet II IP Packet, tos is %d", tos);
#endif /* HDD_WMM_DEBUG */

\t} else if (eth_hdr->eth_II.h_proto == htons(ETH_P_IPV6)) {
\t\tipv6hdr = ipv6_hdr(skb);
\t\ttos = ntohs(*(const __be16 *)ipv6hdr) >> 4;
#ifdef HDD_WMM_DEBUG
\t\thdd_debug("Ethernet II IPv6 Packet, tos is %d", tos);
#endif /* HDD_WMM_DEBUG */
\t} else if ((ntohs(eth_hdr->eth_II.h_proto) < WLAN_MIN_PROTO) &&
\t\t  (eth_hdr->eth_8023.h_snap.dsap == WLAN_SNAP_DSAP) &&
\t\t  (eth_hdr->eth_8023.h_snap.ssap == WLAN_SNAP_SSAP) &&
\t\t  (eth_hdr->eth_8023.h_snap.ctrl == WLAN_SNAP_CTRL) &&
\t\t  (eth_hdr->eth_8023.h_proto == htons(ETH_P_IP))) {
\t\t/* case 2: 802.3 LLC/SNAP IP packet */
\t\tip_hdr = (struct iphdr *)&pkt[sizeof(eth_hdr->eth_8023)];
\t\ttos = ip_hdr->tos;
#ifdef HDD_WMM_DEBUG
\t\thdd_debug("802.3 LLC/SNAP IP Packet, tos is %d", tos);
#endif /* HDD_WMM_DEBUG */
\t} else if (eth_hdr->eth_II.h_proto == htons(ETH_P_8021Q)) {
\t\t/* VLAN tagged */

\t\tif (eth_hdr->eth_IIv.h_vlan_encapsulated_proto ==
\t\t\thtons(ETH_P_IP)) {
\t\t\t/* case 3: Ethernet II vlan-tagged IP packet */
\t\t\tip_hdr =
\t\t\t\t(struct iphdr *)
\t\t\t\t&pkt[sizeof(eth_hdr->eth_IIv)];
\t\t\ttos = ip_hdr->tos;
#ifdef HDD_WMM_DEBUG
\t\t\thdd_debug("Ether II VLAN tagged IP Packet, tos is %d",
\t\t\t\t tos);
#endif /* HDD_WMM_DEBUG */
\t\t} else if ((ntohs(eth_hdr->eth_IIv.h_vlan_encapsulated_proto)
\t\t\t< WLAN_MIN_PROTO) &&
\t\t\t(eth_hdr->eth_8023v.h_snap.dsap ==
\t\t\tWLAN_SNAP_DSAP)
\t\t\t&& (eth_hdr->eth_8023v.h_snap.ssap ==
\t\t\tWLAN_SNAP_SSAP)
\t\t\t&& (eth_hdr->eth_8023v.h_snap.ctrl ==
\t\t\tWLAN_SNAP_CTRL)
\t\t\t&& (eth_hdr->eth_8023v.h_proto ==
\t\t\thtons(ETH_P_IP))) {
\t\t\t/* case 4: 802.3 LLC/SNAP vlan-tagged IP packet */
\t\t\tip_hdr =
\t\t\t\t(struct iphdr *)
\t\t\t\t&pkt[sizeof(eth_hdr->eth_8023v)];
\t\t\ttos = ip_hdr->tos;
#ifdef HDD_WMM_DEBUG
\t\t\thdd_debug("802.3 LLC/SNAP VLAN tagged IP Packet, tos is %d",
\t\t\t\t tos);
#endif /* HDD_WMM_DEBUG */
\t\t} else {
\t\t\t/* default */
#ifdef HDD_WMM_DEBUG
\t\t\thdd_warn("VLAN tagged Unhandled Protocol, using default tos");
#endif /* HDD_WMM_DEBUG */
\t\t\ttos = 0;
\t\t}
\t} else {
\t\t/* default */
#ifdef HDD_WMM_DEBUG
\t\thdd_warn("Unhandled Protocol, using default tos");
#endif /* HDD_WMM_DEBUG */
\t\t/* Give the highest priority to 802.1x packet */
\t\tif (eth_hdr->eth_II.h_proto ==
\t\t\thtons(HDD_ETHERTYPE_802_1_X)) {
\t\t\ttos = 0xC0;
\t\t\t*is_eapol = true;
\t\t} else
\t\t\ttos = 0;
\t}""",
                """\tunsigned char dscp;
\tunsigned char tos = 0;
\tunion generic_ethhdr *eth_hdr;
\tstruct iphdr *ip_hdr;
\tstruct ipv6hdr *ipv6hdr;
\tunsigned char *pkt;
\tsize_t headlen;

\t/* this code is executed for every packet therefore
\t * all debug code is kept conditional
\t */

#ifdef HDD_WMM_DEBUG
\thdd_enter();
#endif /* HDD_WMM_DEBUG */

\tpkt = skb->data;
\theadlen = skb_headlen(skb);
\teth_hdr = (union generic_ethhdr *)pkt;

#ifdef HDD_WMM_DEBUG
\thdd_debug("proto is 0x%04x", skb->protocol);
#endif /* HDD_WMM_DEBUG */

\tif (headlen < sizeof(eth_hdr->eth_II)) {
\t\ttos = 0;
\t} else if (eth_hdr->eth_II.h_proto == htons(ETH_P_IP)) {
\t\t/* case 1: Ethernet II IP packet */
\t\tif (headlen >= sizeof(eth_hdr->eth_II) + sizeof(*ip_hdr)) {
\t\t\tip_hdr = (struct iphdr *)&pkt[sizeof(eth_hdr->eth_II)];
\t\t\ttos = ip_hdr->tos;
\t\t}
#ifdef HDD_WMM_DEBUG
\t\thdd_debug("Ethernet II IP Packet, tos is %d", tos);
#endif /* HDD_WMM_DEBUG */

\t} else if (eth_hdr->eth_II.h_proto == htons(ETH_P_IPV6)) {
\t\tif (headlen >= sizeof(eth_hdr->eth_II) + sizeof(*ipv6hdr)) {
\t\t\tipv6hdr =
\t\t\t\t(struct ipv6hdr *)&pkt[sizeof(eth_hdr->eth_II)];
\t\t\ttos = ntohs(*(const __be16 *)ipv6hdr) >> 4;
\t\t}
#ifdef HDD_WMM_DEBUG
\t\thdd_debug("Ethernet II IPv6 Packet, tos is %d", tos);
#endif /* HDD_WMM_DEBUG */
\t} else if ((ntohs(eth_hdr->eth_II.h_proto) < WLAN_MIN_PROTO) &&
\t\t  (headlen >= sizeof(eth_hdr->eth_8023) + sizeof(*ip_hdr)) &&
\t\t  (eth_hdr->eth_8023.h_snap.dsap == WLAN_SNAP_DSAP) &&
\t\t  (eth_hdr->eth_8023.h_snap.ssap == WLAN_SNAP_SSAP) &&
\t\t  (eth_hdr->eth_8023.h_snap.ctrl == WLAN_SNAP_CTRL) &&
\t\t  (eth_hdr->eth_8023.h_proto == htons(ETH_P_IP))) {
\t\t/* case 2: 802.3 LLC/SNAP IP packet */
\t\tip_hdr = (struct iphdr *)&pkt[sizeof(eth_hdr->eth_8023)];
\t\ttos = ip_hdr->tos;
#ifdef HDD_WMM_DEBUG
\t\thdd_debug("802.3 LLC/SNAP IP Packet, tos is %d", tos);
#endif /* HDD_WMM_DEBUG */
\t} else if (eth_hdr->eth_II.h_proto == htons(ETH_P_8021Q)) {
\t\t/* VLAN tagged */

\t\tif (headlen >= sizeof(eth_hdr->eth_IIv) + sizeof(*ip_hdr) &&
\t\t    eth_hdr->eth_IIv.h_vlan_encapsulated_proto ==
\t\t\thtons(ETH_P_IP)) {
\t\t\t/* case 3: Ethernet II vlan-tagged IP packet */
\t\t\tip_hdr =
\t\t\t\t(struct iphdr *)
\t\t\t\t&pkt[sizeof(eth_hdr->eth_IIv)];
\t\t\ttos = ip_hdr->tos;
#ifdef HDD_WMM_DEBUG
\t\t\thdd_debug("Ether II VLAN tagged IP Packet, tos is %d",
\t\t\t\t tos);
#endif /* HDD_WMM_DEBUG */
\t\t} else if (headlen >=
\t\t\t   sizeof(eth_hdr->eth_8023v) + sizeof(*ip_hdr) &&
\t\t\t   (ntohs(eth_hdr->eth_IIv.h_vlan_encapsulated_proto)
\t\t\t< WLAN_MIN_PROTO) &&
\t\t\t(eth_hdr->eth_8023v.h_snap.dsap ==
\t\t\tWLAN_SNAP_DSAP)
\t\t\t&& (eth_hdr->eth_8023v.h_snap.ssap ==
\t\t\tWLAN_SNAP_SSAP)
\t\t\t&& (eth_hdr->eth_8023v.h_snap.ctrl ==
\t\t\tWLAN_SNAP_CTRL)
\t\t\t&& (eth_hdr->eth_8023v.h_proto ==
\t\t\thtons(ETH_P_IP))) {
\t\t\t/* case 4: 802.3 LLC/SNAP vlan-tagged IP packet */
\t\t\tip_hdr =
\t\t\t\t(struct iphdr *)
\t\t\t\t&pkt[sizeof(eth_hdr->eth_8023v)];
\t\t\ttos = ip_hdr->tos;
#ifdef HDD_WMM_DEBUG
\t\t\thdd_debug("802.3 LLC/SNAP VLAN tagged IP Packet, tos is %d",
\t\t\t\t tos);
#endif /* HDD_WMM_DEBUG */
\t\t} else {
\t\t\t/* default */
#ifdef HDD_WMM_DEBUG
\t\t\thdd_warn("VLAN tagged Unhandled Protocol, using default tos");
#endif /* HDD_WMM_DEBUG */
\t\t\ttos = 0;
\t\t}
\t} else {
\t\t/* default */
#ifdef HDD_WMM_DEBUG
\t\thdd_warn("Unhandled Protocol, using default tos");
#endif /* HDD_WMM_DEBUG */
\t\t/* Give the highest priority to 802.1x packet */
\t\tif (eth_hdr->eth_II.h_proto ==
\t\t\thtons(HDD_ETHERTYPE_802_1_X)) {
\t\t\ttos = 0xC0;
\t\t\t*is_eapol = true;
\t\t} else
\t\t\ttos = 0;
\t}""",
            ),
            # 15A (3 sites of post-SME qos_context->magic UAF)
            (
                """\t\t/* we were successful, save the status */
\t\tmutex_lock(&adapter->hdd_wmm_status.mutex);
\t\tif (qos_context->magic == HDD_WMM_CTX_MAGIC)
\t\t\tqos_context->status = status;
\t\tmutex_unlock(&adapter->hdd_wmm_status.mutex);

\t\treturn status;""",
                """\t\t/* we were successful, save the status */
\t\thdd_wmm_set_context_status(adapter, qos_context, status);

\t\treturn status;""",
            ),
            (
                """\t/* we were successful, save the status */
\tmutex_lock(&adapter->hdd_wmm_status.mutex);
\tif (qos_context->magic == HDD_WMM_CTX_MAGIC)
\t\tqos_context->status = status;
\tmutex_unlock(&adapter->hdd_wmm_status.mutex);

\treturn status;""",
                """\t/* we were successful, save the status */
\thdd_wmm_set_context_status(adapter, qos_context, status);

\treturn status;""",
            ),
            (
                """#endif
\tmutex_lock(&adapter->hdd_wmm_status.mutex);
\tif (qos_context->magic == HDD_WMM_CTX_MAGIC)
\t\tqos_context->status = status;
\tmutex_unlock(&adapter->hdd_wmm_status.mutex);

\treturn status;""",
                """#endif
\thdd_wmm_set_context_status(adapter, qos_context, status);

\treturn status;""",
            ),
        ],
    )

    # 16. wlan_hdd_wowl.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_wowl.c",
        "COS17_R7_W2_HDD_WOWL_FIX",
        "wlan_hdd_wowl.c: serialize global WoW pattern table, zero-init wow_pattern, validate hex_to_bin, clamp num_filters",
        [
            (
                """static char *g_hdd_wowl_ptrns[WOWL_MAX_PTRNS_ALLOWED];
static bool g_hdd_wowl_ptrns_debugfs[WOWL_MAX_PTRNS_ALLOWED] = { 0 };

static uint8_t g_hdd_wowl_ptrns_count;""",
                """/* COS17_R7_W2_HDD_WOWL_FIX */
static DEFINE_MUTEX(g_hdd_wowl_ptrns_lock);
static char *g_hdd_wowl_ptrns[WOWL_MAX_PTRNS_ALLOWED];
static bool g_hdd_wowl_ptrns_debugfs[WOWL_MAX_PTRNS_ALLOWED] = { 0 };

static uint8_t g_hdd_wowl_ptrns_count;

static bool hdd_wowl_parse_hex_byte(const char *s, uint8_t *out)
{
\tint hi = hex_to_bin(s[0]);
\tint lo = hex_to_bin(s[1]);

\tif (hi < 0 || lo < 0)
\t\treturn false;
\t*out = (uint8_t)((hi << 4) | lo);
\treturn true;
}""",
            ),
            (
                """\tstatus = hdd_get_num_wow_filters(hdd_ctx, &num_filters);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn false;

\t/* There has to have at least 1 byte for each field (pattern
\t * size, mask size, pattern, mask) e.g. PP:QQ:RR:SS ==> 11
\t * chars
\t */
\tlen = find_ptrn_len(ptrn);
\twhile (len >= 11) {
\t\tempty_slot = -1;""",
                """\tstatus = hdd_get_num_wow_filters(hdd_ctx, &num_filters);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn false;

\tif (num_filters > WOWL_MAX_PTRNS_ALLOWED)
\t\tnum_filters = WOWL_MAX_PTRNS_ALLOWED;

\tmutex_lock(&g_hdd_wowl_ptrns_lock);
\t/* There has to have at least 1 byte for each field (pattern
\t * size, mask size, pattern, mask) e.g. PP:QQ:RR:SS ==> 11
\t * chars
\t */
\tlen = find_ptrn_len(ptrn);
\twhile (len >= 11) {
\t\tqdf_mem_zero(&wow_pattern, sizeof(wow_pattern));
\t\tempty_slot = -1;""",
            ),
            (
                """\t\t/* Maximum number of patterns have been configured already */
\t\tif (empty_slot == -1) {
\t\t\thdd_err("Max WoW patterns (%u) reached", num_filters);
\t\t\treturn false;
\t\t}

\t\t/* Validate the pattern */
\t\tif (ptrn[2] != WOWL_INTRA_PTRN_TOKENIZER ||
\t\t    ptrn[5] != WOWL_INTRA_PTRN_TOKENIZER) {
\t\t\thdd_err("Malformed pattern string. Skip!");
\t\t\tinvalid_ptrn = true;
\t\t\tptrn += len;
\t\t\tgoto next_ptrn;
\t\t}

\t\t/* Extract the pattern size */
\t\twow_pattern.pattern_size =
\t\t\t(hex_to_bin(ptrn[0]) * 0x10) + hex_to_bin(ptrn[1]);

\t\t/* Extract the pattern mask size */
\t\twow_pattern.pattern_mask_size =
\t\t\t(hex_to_bin(ptrn[3]) * 0x10) + hex_to_bin(ptrn[4]);""",
                """\t\t/* Maximum number of patterns have been configured already */
\t\tif (empty_slot == -1) {
\t\t\thdd_err("Max WoW patterns (%u) reached", num_filters);
\t\t\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
\t\t\treturn false;
\t\t}

\t\t/* Validate the pattern */
\t\tif (ptrn[2] != WOWL_INTRA_PTRN_TOKENIZER ||
\t\t    ptrn[5] != WOWL_INTRA_PTRN_TOKENIZER) {
\t\t\thdd_err("Malformed pattern string. Skip!");
\t\t\tinvalid_ptrn = true;
\t\t\tptrn += len;
\t\t\tgoto next_ptrn;
\t\t}

\t\t/* Extract the pattern size and mask size */
\t\t{
\t\t\tuint8_t psize, msize;

\t\t\tif (!hdd_wowl_parse_hex_byte(&ptrn[0], &psize) ||
\t\t\t    !hdd_wowl_parse_hex_byte(&ptrn[3], &msize)) {
\t\t\t\thdd_err("Malformed hex size. Skip!");
\t\t\t\tinvalid_ptrn = true;
\t\t\t\tptrn += len;
\t\t\t\tgoto next_ptrn;
\t\t\t}
\t\t\twow_pattern.pattern_size = psize;
\t\t\twow_pattern.pattern_mask_size = msize;
\t\t}""",
            ),
            (
                """\t\t/* Extract the pattern */
\t\tfor (i = 0; i < wow_pattern.pattern_size; i++) {
\t\t\twow_pattern.pattern[i] =
\t\t\t\t(hex_to_bin(ptrn[0]) * 0x10) +
\t\t\t\thex_to_bin(ptrn[1]);
\t\t\tptrn += 2;      /* skip to next byte */
\t\t}

\t\t/* Skip over the ':' separator after the pattern */
\t\tptrn++;

\t\t/* Extract the pattern Mask */
\t\tfor (i = 0; i < wow_pattern.pattern_mask_size; i++) {
\t\t\twow_pattern.pattern_mask[i] =
\t\t\t\t(hex_to_bin(ptrn[0]) * 0x10) +
\t\t\t\thex_to_bin(ptrn[1]);
\t\t\tptrn += 2;      /* skip to next byte */
\t\t}

\t\t/* All is good. Store the pattern locally */
\t\tg_hdd_wowl_ptrns[empty_slot] = qdf_mem_malloc(len + 1);
\t\tif (!g_hdd_wowl_ptrns[empty_slot])
\t\t\treturn false;

\t\tmemcpy(g_hdd_wowl_ptrns[empty_slot], temp, len);
\t\tg_hdd_wowl_ptrns[empty_slot][len] = '\\0';
\t\twow_pattern.pattern_id = empty_slot;
\t\twow_pattern.pattern_byte_offset = 0;

\t\tvdev = hdd_objmgr_get_vdev(adapter);
\t\tif (!vdev) {
\t\t\thdd_err("vdev is null");
\t\t\tqdf_mem_free(g_hdd_wowl_ptrns[empty_slot]);
\t\t\tg_hdd_wowl_ptrns[empty_slot] = NULL;
\t\t\treturn false;
\t\t}""",
                """\t\t/* Extract the pattern */
\t\tfor (i = 0; i < wow_pattern.pattern_size; i++) {
\t\t\tif (!hdd_wowl_parse_hex_byte(
\t\t\t\t    ptrn, &wow_pattern.pattern[i])) {
\t\t\t\thdd_err("Malformed hex pattern byte. Skip!");
\t\t\t\tinvalid_ptrn = true;
\t\t\t\tptrn = temp + len;
\t\t\t\tgoto next_ptrn;
\t\t\t}
\t\t\tptrn += 2;      /* skip to next byte */
\t\t}

\t\t/* Skip over the ':' separator after the pattern */
\t\tptrn++;

\t\t/* Extract the pattern Mask */
\t\tfor (i = 0; i < wow_pattern.pattern_mask_size; i++) {
\t\t\tif (!hdd_wowl_parse_hex_byte(
\t\t\t\t    ptrn, &wow_pattern.pattern_mask[i])) {
\t\t\t\thdd_err("Malformed hex mask byte. Skip!");
\t\t\t\tinvalid_ptrn = true;
\t\t\t\tptrn = temp + len;
\t\t\t\tgoto next_ptrn;
\t\t\t}
\t\t\tptrn += 2;      /* skip to next byte */
\t\t}

\t\t/* All is good. Store the pattern locally */
\t\tg_hdd_wowl_ptrns[empty_slot] = qdf_mem_malloc(len + 1);
\t\tif (!g_hdd_wowl_ptrns[empty_slot]) {
\t\t\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
\t\t\treturn false;
\t\t}

\t\tmemcpy(g_hdd_wowl_ptrns[empty_slot], temp, len);
\t\tg_hdd_wowl_ptrns[empty_slot][len] = '\\0';
\t\twow_pattern.pattern_id = empty_slot;
\t\twow_pattern.pattern_byte_offset = 0;

\t\tvdev = hdd_objmgr_get_vdev(adapter);
\t\tif (!vdev) {
\t\t\thdd_err("vdev is null");
\t\t\tqdf_mem_free(g_hdd_wowl_ptrns[empty_slot]);
\t\t\tg_hdd_wowl_ptrns[empty_slot] = NULL;
\t\t\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
\t\t\treturn false;
\t\t}""",
            ),
            (
                """\tif (invalid_ptrn)
\t\treturn false;

\treturn true;
}""",
                """\tmutex_unlock(&g_hdd_wowl_ptrns_lock);

\tif (invalid_ptrn)
\t\treturn false;

\treturn true;
}""",
            ),
            (
                """\tstatus = hdd_get_num_wow_filters(hdd_ctx, &num_filters);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn false;

\t/* lookup pattern */
\tfor (id = 0; id < num_filters; id++) {
\t\tif (!g_hdd_wowl_ptrns[id])
\t\t\tcontinue;

\t\tif (qdf_str_eq(ptrn, g_hdd_wowl_ptrns[id])) {
\t\t\tpatternFound = true;
\t\t\tbreak;
\t\t}
\t}

\t/* If pattern present, remove it from downstream */
\tif (!patternFound)
\t\treturn false;

\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (!vdev)
\t\treturn false;

\tstatus = ucfg_pmo_del_wow_user_pattern(vdev, id);
\thdd_objmgr_put_vdev(vdev);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn false;

\t/* Remove from local storage as well */
\thdd_err("Deleted pattern with id %d [%s]", id, g_hdd_wowl_ptrns[id]);

\tqdf_mem_free(g_hdd_wowl_ptrns[id]);
\tg_hdd_wowl_ptrns[id] = NULL;

\treturn true;""",
                """\tstatus = hdd_get_num_wow_filters(hdd_ctx, &num_filters);
\tif (QDF_IS_STATUS_ERROR(status))
\t\treturn false;

\tif (num_filters > WOWL_MAX_PTRNS_ALLOWED)
\t\tnum_filters = WOWL_MAX_PTRNS_ALLOWED;

\tmutex_lock(&g_hdd_wowl_ptrns_lock);
\t/* lookup pattern */
\tfor (id = 0; id < num_filters; id++) {
\t\tif (!g_hdd_wowl_ptrns[id])
\t\t\tcontinue;

\t\tif (qdf_str_eq(ptrn, g_hdd_wowl_ptrns[id])) {
\t\t\tpatternFound = true;
\t\t\tbreak;
\t\t}
\t}

\t/* If pattern present, remove it from downstream */
\tif (!patternFound) {
\t\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
\t\treturn false;
\t}

\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (!vdev) {
\t\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
\t\treturn false;
\t}

\tstatus = ucfg_pmo_del_wow_user_pattern(vdev, id);
\thdd_objmgr_put_vdev(vdev);
\tif (QDF_IS_STATUS_ERROR(status)) {
\t\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
\t\treturn false;
\t}

\t/* Remove from local storage as well */
\thdd_err("Deleted pattern with id %d [%s]", id, g_hdd_wowl_ptrns[id]);

\tqdf_mem_free(g_hdd_wowl_ptrns[id]);
\tg_hdd_wowl_ptrns[id] = NULL;
\tmutex_unlock(&g_hdd_wowl_ptrns_lock);

\treturn true;""",
            ),
            (
                """bool hdd_add_wowl_ptrn_debugfs(struct hdd_adapter *adapter, uint8_t pattern_idx,
\t\t\t       uint8_t pattern_offset, char *pattern_buf,
\t\t\t       char *pattern_mask)
{
\tstruct pmo_wow_add_pattern wow_pattern;""",
                """bool hdd_add_wowl_ptrn_debugfs(struct hdd_adapter *adapter, uint8_t pattern_idx,
\t\t\t       uint8_t pattern_offset, char *pattern_buf,
\t\t\t       char *pattern_mask)
{
\tstruct pmo_wow_add_pattern wow_pattern = {0};""",
            ),
            (
                """\t/* Extract the pattern */
\tfor (i = 0; i < wow_pattern.pattern_size; i++) {
\t\twow_pattern.pattern[i] =
\t\t\t(hex_to_bin(pattern_buf[0]) << 4) +
\t\t\thex_to_bin(pattern_buf[1]);

\t\t/* Skip to next byte */
\t\tpattern_buf += 2;
\t}""",
                """\t/* Extract the pattern */
\tfor (i = 0; i < wow_pattern.pattern_size; i++) {
\t\tif (!hdd_wowl_parse_hex_byte(pattern_buf,
\t\t\t\t\t     &wow_pattern.pattern[i])) {
\t\t\thdd_err("Malformed hex WoW pattern!");
\t\t\treturn false;
\t\t}

\t\t/* Skip to next byte */
\t\tpattern_buf += 2;
\t}""",
            ),
            (
                """\t/* Extract the pattern mask */
\tfor (i = 0; i < wow_pattern.pattern_mask_size; i++) {
\t\twow_pattern.pattern_mask[i] =
\t\t\t(hex_to_bin(pattern_mask[0]) << 4) +
\t\t\thex_to_bin(pattern_mask[1]);

\t\t/* Skip to next byte */
\t\tpattern_mask += 2;
\t}

\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (!vdev)
\t\treturn false;

\t/* Register the pattern downstream */
\tqdf_ret_status = ucfg_pmo_add_wow_user_pattern(vdev, &wow_pattern);
\thdd_objmgr_put_vdev(vdev);
\tif (!QDF_IS_STATUS_SUCCESS(qdf_ret_status)) {
\t\thdd_err("pmo_wow_user_pattern failed with error code (%d).",
\t\t\t  qdf_ret_status);

\t\treturn false;
\t}

\t/* All is good. */
\tif (!g_hdd_wowl_ptrns_debugfs[pattern_idx]) {
\t\tg_hdd_wowl_ptrns_debugfs[pattern_idx] = 1;
\t\tg_hdd_wowl_ptrns_count++;
\t}

\tdump_hdd_wowl_ptrn(&wow_pattern);

\treturn true;""",
                """\t/* Extract the pattern mask */
\tfor (i = 0; i < wow_pattern.pattern_mask_size; i++) {
\t\tif (!hdd_wowl_parse_hex_byte(pattern_mask,
\t\t\t\t\t     &wow_pattern.pattern_mask[i])) {
\t\t\thdd_err("Malformed hex WoW pattern mask!");
\t\t\treturn false;
\t\t}

\t\t/* Skip to next byte */
\t\tpattern_mask += 2;
\t}

\tmutex_lock(&g_hdd_wowl_ptrns_lock);
\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (!vdev) {
\t\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
\t\treturn false;
\t}

\t/* Register the pattern downstream */
\tqdf_ret_status = ucfg_pmo_add_wow_user_pattern(vdev, &wow_pattern);
\thdd_objmgr_put_vdev(vdev);
\tif (!QDF_IS_STATUS_SUCCESS(qdf_ret_status)) {
\t\thdd_err("pmo_wow_user_pattern failed with error code (%d).",
\t\t\t  qdf_ret_status);
\t\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
\t\treturn false;
\t}

\t/* All is good. */
\tif (!g_hdd_wowl_ptrns_debugfs[pattern_idx]) {
\t\tg_hdd_wowl_ptrns_debugfs[pattern_idx] = 1;
\t\tg_hdd_wowl_ptrns_count++;
\t}
\tmutex_unlock(&g_hdd_wowl_ptrns_lock);

\tdump_hdd_wowl_ptrn(&wow_pattern);

\treturn true;""",
            ),
            (
                """\tif (!g_hdd_wowl_ptrns_debugfs[pattern_idx]) {
\t\thdd_err("WoW pattern %d is not in the table.",
\t\t\tpattern_idx);

\t\treturn false;
\t}

\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (!vdev)
\t\treturn false;

\tqdf_ret_status = ucfg_pmo_del_wow_user_pattern(vdev, pattern_idx);
\thdd_objmgr_put_vdev(vdev);
\tif (!QDF_IS_STATUS_SUCCESS(qdf_ret_status)) {
\t\thdd_err("sme_wowl_del_bcast_pattern failed with error code (%d).",
\t\t\t qdf_ret_status);

\t\treturn false;
\t}

\tg_hdd_wowl_ptrns_debugfs[pattern_idx] = 0;
\tg_hdd_wowl_ptrns_count--;

\treturn true;""",
                """\tmutex_lock(&g_hdd_wowl_ptrns_lock);
\tif (!g_hdd_wowl_ptrns_debugfs[pattern_idx]) {
\t\thdd_err("WoW pattern %d is not in the table.",
\t\t\tpattern_idx);
\t\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
\t\treturn false;
\t}

\tvdev = hdd_objmgr_get_vdev(adapter);
\tif (!vdev) {
\t\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
\t\treturn false;
\t}

\tqdf_ret_status = ucfg_pmo_del_wow_user_pattern(vdev, pattern_idx);
\thdd_objmgr_put_vdev(vdev);
\tif (!QDF_IS_STATUS_SUCCESS(qdf_ret_status)) {
\t\thdd_err("sme_wowl_del_bcast_pattern failed with error code (%d).",
\t\t\t qdf_ret_status);
\t\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
\t\treturn false;
\t}

\tg_hdd_wowl_ptrns_debugfs[pattern_idx] = 0;
\tif (g_hdd_wowl_ptrns_count)
\t\tg_hdd_wowl_ptrns_count--;
\tmutex_unlock(&g_hdd_wowl_ptrns_lock);

\treturn true;""",
            ),
            (
                """void hdd_free_user_wowl_ptrns(void)
{
\tint i;

\tfor (i = 0; i < WOWL_MAX_PTRNS_ALLOWED; ++i) {
\t\tif (g_hdd_wowl_ptrns[i]) {
\t\t\tqdf_mem_free(g_hdd_wowl_ptrns[i]);
\t\t\tg_hdd_wowl_ptrns[i] = NULL;
\t\t}
\t}
}""",
                """void hdd_free_user_wowl_ptrns(void)
{
\tint i;

\tmutex_lock(&g_hdd_wowl_ptrns_lock);
\tfor (i = 0; i < WOWL_MAX_PTRNS_ALLOWED; ++i) {
\t\tif (g_hdd_wowl_ptrns[i]) {
\t\t\tqdf_mem_free(g_hdd_wowl_ptrns[i]);
\t\t\tg_hdd_wowl_ptrns[i] = NULL;
\t\t}
\t}
\tmutex_unlock(&g_hdd_wowl_ptrns_lock);
}""",
            ),
        ],
    )
