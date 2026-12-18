"""Round 4 Wave 2 (Part 2): Qualcomm DataIPA deep semantic audit fixes (20 files).

Covers the remaining 20 buggy files in techpack/dataipa/ (paired with
r4_wave2_dataipa_part1.py for 44 patched + 5 clean = 49/49 compiled .o):
  1. ipa_clients/ipa_gsb.c
  2. ipa_clients/ipa_wigig.c
  3. ipa_clients/rndis_ipa.c
  4. ipa_rm.c
  5. ipa_v3/dump/ipa_reg_dump.c
  6. ipa_v3/ipa_dp.c
  7. ipa_v3/ipa_utils.c
  8. ipa_v3/ipa_flt.c
  9. ipa_v3/ipa_hw_stats.c
 10. ipa_v3/ipa_mhi.c
 11. ipa_v3/ipa_pm.c
 12. ipa_v3/ipa_rt.c
 13. ipa_v3/ipa_uc_holb_monitor.c
 14. ipa_v3/ipa_uc_mhi.c
 15. ipa_v3/ipa_uc_wdi.c
 16. ipa_v3/ipa_wdi3_i.c
 17. ipa_v3/ipa_wigig_i.c
 18. ipa_v3/ipahal/ipahal_fltrt.c
 19. ipa_v3/ipahal/ipahal_hw_stats.c
 20. ipa_v3/rmnet_ctl_ipa.c

Strictly adheres to C90 declarations-before-statements, Clang 20 zero-warning
rules (no < 0 on unsigned enums/types), preserves all Rounds 1-3 COS17_*
markers, and keeps SM7325 IPAv4.11 ABI/runtime semantics intact.
"""

from pathlib import Path
from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: Path, patch_file: Callable) -> None:
    # =========================================================================
    # 1. IPA GSB (techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_gsb.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_gsb.c",
        "/* COS17_R4_IPA_GSB_FIX */",
        "ipa_gsb.c fix debugfs NULL/lock, GFP_ATOMIC RX, skb bounds, PM unwind, unbalanced mutex_unlock, tx_dp OOB/stats",
        [
            (
                "\tfor (i = 0; i < MAX_SUPPORTED_IFACE; i++) {\n"
                "\t\tiface = ipa_gsb_ctx->iface[i];\n",
                "\tif (!ipa_gsb_ctx) /* COS17_R4_IPA_GSB_FIX */\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmutex_lock(&ipa_gsb_ctx->lock);\n"
                "\tfor (i = 0; i < MAX_SUPPORTED_IFACE; i++) {\n"
                "\t\tiface = ipa_gsb_ctx->iface[i];\n",
            ),
            (
                "\t\t\tnbytes += scnprintf(&dbg_buff[nbytes],\n"
                "\t\t\t\tIPA_GSB_MAX_MSG_LEN - nbytes,\n"
                "\t\t\t\t\"packets with insufficient headroom: %lld\\n\",\n"
                "\t\t\t\tiface_stats.num_insufficient_headroom_packets);\n"
                "\t\t}\n"
                "\t}\n",
                "\t\t\tnbytes += scnprintf(&dbg_buff[nbytes],\n"
                "\t\t\t\tIPA_GSB_MAX_MSG_LEN - nbytes,\n"
                "\t\t\t\t\"packets with insufficient headroom: %lld\\n\",\n"
                "\t\t\t\tiface_stats.num_insufficient_headroom_packets);\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&ipa_gsb_ctx->lock);\n",
            ),
            (
                "\t\t/* remove 4 byte mux header AND dummy header*/\n"
                "\t\tskb_pull(skb, sizeof(*mux_hdr) + IPA_GSB_SKB_DUMMY_HEADER);\n"
                "\n"
                "\t\tskb2 = skb_clone(skb, GFP_KERNEL);\n"
                "\t\tif (!skb2) {\n"
                "\t\t\tIPA_GSB_ERR(\"skb_clone failed\\n\");\n"
                "\t\t\tWARN_ON(1);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tskb_trim(skb2, pkt_size + ETH_HLEN);\n"
                "\t\tspin_lock_bh(&ipa_gsb_ctx->iface_spinlock[hdl]);\n"
                "\t\tif (ipa_gsb_ctx->iface[hdl] != NULL) {\n"
                "\t\t\tipa_gsb_ctx->iface[hdl]->send_dl_skb(\n"
                "\t\t\t\tipa_gsb_ctx->iface[hdl]->priv, skb2);\n"
                "\t\t\tipa_gsb_ctx->iface[hdl]->iface_stats.num_dl_packets++;\n"
                "\t\t\tspin_unlock_bh(&ipa_gsb_ctx->iface_spinlock[hdl]);\n"
                "\t\t\tskb_pull(skb, pkt_size + ETH_HLEN + pad_byte);\n",
                "\t\t/* remove 4 byte mux header AND dummy header*/\n"
                "\t\tif (skb->len < sizeof(*mux_hdr) + IPA_GSB_SKB_DUMMY_HEADER)\n"
                "\t\t\tbreak;\n"
                "\t\tskb_pull(skb, sizeof(*mux_hdr) + IPA_GSB_SKB_DUMMY_HEADER);\n"
                "\t\tif (skb->len < pkt_size + ETH_HLEN)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tskb2 = skb_clone(skb, GFP_ATOMIC);\n"
                "\t\tif (!skb2) {\n"
                "\t\t\tIPA_GSB_ERR(\"skb_clone failed\\n\");\n"
                "\t\t\tWARN_ON(1);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tskb_trim(skb2, pkt_size + ETH_HLEN);\n"
                "\t\tspin_lock_bh(&ipa_gsb_ctx->iface_spinlock[hdl]);\n"
                "\t\tif (ipa_gsb_ctx->iface[hdl] != NULL) {\n"
                "\t\t\tipa_gsb_ctx->iface[hdl]->send_dl_skb(\n"
                "\t\t\t\tipa_gsb_ctx->iface[hdl]->priv, skb2);\n"
                "\t\t\tipa_gsb_ctx->iface[hdl]->iface_stats.num_dl_packets++;\n"
                "\t\t\tspin_unlock_bh(&ipa_gsb_ctx->iface_spinlock[hdl]);\n"
                "\t\t\tif (skb->len < pkt_size + ETH_HLEN + pad_byte)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tskb_pull(skb, pkt_size + ETH_HLEN + pad_byte);\n",
            ),
            (
                "\t\tret = ipa_gsb_connect_sys_pipe();\n"
                "\t\tif (ret) {\n"
                "\t\t\tIPA_GSB_ERR(\"fail to connect pipe\\n\");\n"
                "\t\t\tmutex_unlock(&ipa_gsb_ctx->lock);\n"
                "\t\t\tmutex_unlock(&ipa_gsb_ctx->iface_lock[hdl]);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
                "\t\tret = ipa_gsb_connect_sys_pipe();\n"
                "\t\tif (ret) {\n"
                "\t\t\tIPA_GSB_ERR(\"fail to connect pipe\\n\");\n"
                "\t\t\tipa_pm_deactivate_sync(ipa_gsb_ctx->pm_hdl);\n"
                "\t\t\tmutex_unlock(&ipa_gsb_ctx->lock);\n"
                "\t\t\tmutex_unlock(&ipa_gsb_ctx->iface_lock[hdl]);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!ipa_gsb_ctx->iface[hdl]) {\n"
                "\t\tIPA_GSB_ERR(\"fail to find interface, hdl: %d\\n\", hdl);\n"
                "\t\tret = -EFAULT;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tif (!ipa_gsb_ctx->iface[hdl]->is_connected) {\n"
                "\t\tIPA_GSB_DBG(\"iface was not connected\\n\");\n"
                "\t\tret = 0;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\tif (!ipa_gsb_ctx->iface[hdl]) {\n"
                "\t\tIPA_GSB_ERR(\"fail to find interface, hdl: %d\\n\", hdl);\n"
                "\t\tret = -EFAULT;\n"
                "\t\tgoto fail_unlocked;\n"
                "\t}\n"
                "\n"
                "\tif (!ipa_gsb_ctx->iface[hdl]->is_connected) {\n"
                "\t\tIPA_GSB_DBG(\"iface was not connected\\n\");\n"
                "\t\tret = 0;\n"
                "\t\tgoto fail_unlocked;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tmutex_unlock(&ipa_gsb_ctx->lock);\n"
                "\tatomic_set(&ipa_gsb_ctx->disconnect_in_progress, 0);\n"
                "\tmutex_unlock(&ipa_gsb_ctx->iface_lock[hdl]);\n"
                "\treturn ret;\n",
                "fail:\n"
                "\tmutex_unlock(&ipa_gsb_ctx->lock);\n"
                "fail_unlocked:\n"
                "\tatomic_set(&ipa_gsb_ctx->disconnect_in_progress, 0);\n"
                "\tmutex_unlock(&ipa_gsb_ctx->iface_lock[hdl]);\n"
                "\treturn ret;\n",
            ),
            (
                "\t\tret = ipa3_start_gsi_channel(\n"
                "\t\t\tipa_gsb_ctx->cons_hdl);\n"
                "\t\tif (ret) {\n"
                "\t\t\tIPA_GSB_ERR(\n"
                "\t\t\t\t\"fail to start con ep %d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\t\tmutex_unlock(&ipa_gsb_ctx->lock);\n"
                "\t\t\tmutex_unlock(&ipa_gsb_ctx->iface_lock[hdl]);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
                "\t\tret = ipa3_start_gsi_channel(\n"
                "\t\t\tipa_gsb_ctx->cons_hdl);\n"
                "\t\tif (ret) {\n"
                "\t\t\tIPA_GSB_ERR(\n"
                "\t\t\t\t\"fail to start con ep %d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\t\tipa_pm_deactivate_sync(ipa_gsb_ctx->pm_hdl);\n"
                "\t\t\tmutex_unlock(&ipa_gsb_ctx->lock);\n"
                "\t\t\tmutex_unlock(&ipa_gsb_ctx->iface_lock[hdl]);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
            (
                "static int ipa_bridge_tx_dp_internal(u32 hdl, struct sk_buff *skb,\n"
                "\tstruct ipa_tx_meta *metadata)\n"
                "{\n"
                "\tstruct ipa_gsb_mux_hdr *mux_hdr;\n"
                "\tstruct sk_buff *skb2;\n"
                "\tstruct stats iface_stats;\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_GSB_DBG_LOW(\"client hdl: %d\\n\", hdl);\n"
                "\n"
                "\tiface_stats = ipa_gsb_ctx->iface[hdl]->iface_stats;\n"
                "\tif (!ipa_gsb_ctx->iface[hdl]) {\n"
                "\t\tIPA_GSB_ERR(\"fail to find interface, hdl: %d\\n\", hdl);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "static int ipa_bridge_tx_dp_internal(u32 hdl, struct sk_buff *skb,\n"
                "\tstruct ipa_tx_meta *metadata)\n"
                "{\n"
                "\tstruct ipa_gsb_mux_hdr *mux_hdr;\n"
                "\tstruct sk_buff *skb2 = NULL;\n"
                "\tstruct stats *iface_stats;\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_GSB_DBG_LOW(\"client hdl: %d\\n\", hdl);\n"
                "\n"
                "\tif (!ipa_gsb_ctx || !skb || hdl >= MAX_SUPPORTED_IFACE ||\n"
                "\t    !ipa_gsb_ctx->iface[hdl]) {\n"
                "\t\tIPA_GSB_ERR(\"fail to find interface, hdl: %d\\n\", hdl);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\tiface_stats = &ipa_gsb_ctx->iface[hdl]->iface_stats;\n",
            ),
            (
                "\t\tskb = skb2;\n"
                "\t\tiface_stats.num_insufficient_headroom_packets++;\n"
                "\t}\n"
                "\n"
                "\t/* add 4 byte header for mux */\n"
                "\tmux_hdr = (struct ipa_gsb_mux_hdr *)skb_push(skb,\n"
                "\t\tsizeof(struct ipa_gsb_mux_hdr));\n"
                "\tmemset(mux_hdr, 0, sizeof(struct ipa_gsb_mux_hdr));\n"
                "\tmux_hdr->iface_hdl = (u8)hdl;\n"
                "\tmux_hdr->qmap_id = (u8)ipa3_get_qmap_id(ipa_gsb_ctx->prod_hdl);\n"
                "\n"
                "\tret = ipa_tx_dp(IPA_CLIENT_ODU_PROD, skb, metadata);\n"
                "\tif (ret) {\n"
                "\t\tIPA_GSB_ERR(\"tx dp failed %d\\n\", ret);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\t\tskb = skb2;\n"
                "\t\tiface_stats->num_insufficient_headroom_packets++;\n"
                "\t}\n"
                "\n"
                "\t/* add 4 byte header for mux */\n"
                "\tmux_hdr = (struct ipa_gsb_mux_hdr *)skb_push(skb,\n"
                "\t\tsizeof(struct ipa_gsb_mux_hdr));\n"
                "\tmemset(mux_hdr, 0, sizeof(struct ipa_gsb_mux_hdr));\n"
                "\tmux_hdr->iface_hdl = (u8)hdl;\n"
                "\tmux_hdr->qmap_id = (u8)ipa3_get_qmap_id(ipa_gsb_ctx->prod_hdl);\n"
                "\n"
                "\tret = ipa_tx_dp(IPA_CLIENT_ODU_PROD, skb, metadata);\n"
                "\tif (ret) {\n"
                "\t\tIPA_GSB_ERR(\"tx dp failed %d\\n\", ret);\n"
                "\t\tif (skb2)\n"
                "\t\t\tdev_kfree_skb_any(skb2);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. IPA WiGig (techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_wigig.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_wigig.c",
        "/* COS17_R4_IPA_WIGIG_FIX */",
        "ipa_wigig.c fix debugfs-before-mutex_destroy, uninit out, hdr_len OOB, pipe_to_bit, sg_set_page, clean idx & NULL ctx",
        [
            (
                "\tmutex_destroy(&ipa_wigig_ctx->lock);\n"
                "\n"
                "\tipa_wigig_deinit_debugfs();\n",
                "\tipa_wigig_deinit_debugfs(); /* COS17_R4_IPA_WIGIG_FIX */\n"
                "\n"
                "\tmutex_destroy(&ipa_wigig_ctx->lock);\n",
            ),
            (
                "\tstruct ipa_smmu_in_params in;\n"
                "\tstruct ipa_smmu_out_params out;\n"
                "\n"
                "\tIPA_WIGIG_DBG(\"\\n\");\n"
                "\n"
                "\tin.smmu_client = IPA_SMMU_WIGIG_CLIENT;\n"
                "\tipa3_get_smmu_params(&in, &out);\n",
                "\tstruct ipa_smmu_in_params in;\n"
                "\tstruct ipa_smmu_out_params out;\n"
                "\n"
                "\tIPA_WIGIG_DBG(\"\\n\");\n"
                "\n"
                "\tmemset(&out, 0, sizeof(out));\n"
                "\tin.smmu_client = IPA_SMMU_WIGIG_CLIENT;\n"
                "\tif (ipa3_get_smmu_params(&in, &out))\n"
                "\t\treturn false;\n",
            ),
            (
                "\tif (!netdev_name) {\n"
                "\t\tIPA_WIGIG_ERR(\"Invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!netdev_name || !hdr || !hdr_info) {\n"
                "\t\tIPA_WIGIG_ERR(\"Invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = IPA_IP_v4; i < IPA_IP_MAX; i++) {\n"
                "\t\thdr->hdr[i].hdr_len = hdr_info[i].hdr_len;\n"
                "\t\tmemcpy(hdr->hdr[i].hdr, hdr_info[i].hdr, hdr->hdr[i].hdr_len);\n",
                "\tfor (i = IPA_IP_v4; i < IPA_IP_MAX; i++) {\n"
                "\t\tif (hdr_info[i].hdr_len > IPA_HDR_MAX_SIZE) {\n"
                "\t\t\tIPA_WIGIG_ERR(\"hdr_len %u exceeds max\\n\",\n"
                "\t\t\t\thdr_info[i].hdr_len);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\thdr->hdr[i].hdr_len = hdr_info[i].hdr_len;\n"
                "\t\tmemcpy(hdr->hdr[i].hdr, hdr_info[i].hdr, hdr->hdr[i].hdr_len);\n",
            ),
            (
                "\tdefault:\n"
                "\t\tIPA_WIGIG_ERR(\"invalid pipe %d\\n\", client);\n"
                "\t\treturn 1;\n",
                "\tdefault:\n"
                "\t\tIPA_WIGIG_ERR(\"invalid pipe %d\\n\", client);\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tipa_wigig_store_pipe_info(ipa_wigig_ctx->pipes.flat,\n"
                "\t\tIPA_CLIENT_WIGIG_PROD_IDX);\n",
                "\tipa_wigig_store_pipe_info(&in->pipe,\n"
                "\t\tIPA_CLIENT_WIGIG_PROD_IDX);\n",
            ),
            (
                "\tfor_each_sg(sglist, s, nents, i) {\n"
                "\t\t*next = *s;\n"
                "\t\tnext = sg_next(next);\n"
                "\t}\n",
                "\tfor_each_sg(sglist, s, nents, i) {\n"
                "\t\tsg_set_page(next, sg_page(s), s->length, s->offset);\n"
                "\t\tsg_dma_address(next) = sg_dma_address(s);\n"
                "\t\tsg_dma_len(next) = sg_dma_len(s);\n"
                "\t\tnext = sg_next(next);\n"
                "\t}\n",
            ),
            (
                "fail_buff:\n"
                "\tipa_wigig_clean_pipe_info(IPA_CLIENT_WIGIG_PROD_IDX);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int ipa_wigig_get_rx_smmu_info(\n",
                "fail_buff:\n"
                "\tipa_wigig_clean_pipe_info(idx);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int ipa_wigig_get_rx_smmu_info(\n",
            ),
            (
                "fail_smmu_store:\n"
                "\tipa3_disconn_wigig_pipe_i(IPA_CLIENT_WIGIG_PROD,\n",
                "fail_smmu_store:\n"
                "\tipa_wigig_deinit_debugfs();\n"
                "\tipa3_disconn_wigig_pipe_i(IPA_CLIENT_WIGIG_PROD,\n",
            ),
            (
                "static int ipa_wigig_disconn_pipe_internal(enum ipa_client_type client)\n"
                "{\n"
                "\tint ret;\n"
                "\tchar dev_name[IPA_RESOURCE_NAME_MAX];\n"
                "\tchar client_mac[IPA_MAC_ADDR_SIZE];\n"
                "\n"
                "\tIPA_WIGIG_DBG(\"\\n\");\n",
                "static int ipa_wigig_disconn_pipe_internal(enum ipa_client_type client)\n"
                "{\n"
                "\tint ret;\n"
                "\tchar dev_name[IPA_RESOURCE_NAME_MAX];\n"
                "\tchar client_mac[IPA_MAC_ADDR_SIZE];\n"
                "\n"
                "\tIPA_WIGIG_DBG(\"\\n\");\n"
                "\tif (!ipa_wigig_ctx)\n"
                "\t\treturn -EFAULT;\n",
            ),
            (
                "static int ipa_wigig_enable_pipe_internal(enum ipa_client_type client)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_WIGIG_DBG(\"\\n\");\n",
                "static int ipa_wigig_enable_pipe_internal(enum ipa_client_type client)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_WIGIG_DBG(\"\\n\");\n"
                "\tif (!ipa_wigig_ctx)\n"
                "\t\treturn -EFAULT;\n",
            ),
            (
                "static int ipa_wigig_disable_pipe_internal(enum ipa_client_type client)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_WIGIG_DBG(\"\\n\");\n",
                "static int ipa_wigig_disable_pipe_internal(enum ipa_client_type client)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_WIGIG_DBG(\"\\n\");\n"
                "\tif (!ipa_wigig_ctx)\n"
                "\t\treturn -EFAULT;\n",
            ),
        ],
    )

    # =========================================================================
    # 3. RNDIS IPA (techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/rndis_ipa.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/rndis_ipa.c",
        "/* COS17_R4_RNDIS_IPA_FIX */",
        "rndis_ipa.c fix vlan rc=0, connect unwind, PM deactivate, encapsulate OOM panic, RX pull bounds, aggr underflow/hdl & debugfs",
        [
            (
                "\tif (ipa_is_vlan_mode(IPA_VLAN_IF_RNDIS,\n"
                "\t\t&rndis_ipa_ctx->is_vlan_mode)) {\n"
                "\t\tRNDIS_IPA_ERROR_RL(\"couldn't acquire vlan mode, is ipa ready?\\n\");\n"
                "\t\tgoto fail_get_vlan_mode;\n"
                "\t}\n",
                "\tresult = ipa_is_vlan_mode(IPA_VLAN_IF_RNDIS, /* COS17_R4_RNDIS_IPA_FIX */\n"
                "\t\t&rndis_ipa_ctx->is_vlan_mode);\n"
                "\tif (result) {\n"
                "\t\tRNDIS_IPA_ERROR_RL(\"couldn't acquire vlan mode, is ipa ready?\\n\");\n"
                "\t\tgoto fail_get_vlan_mode;\n"
                "\t}\n",
            ),
            (
                "\tif (next_state == RNDIS_IPA_INVALID) {\n"
                "\t\tspin_unlock_irqrestore(&rndis_ipa_ctx->state_lock, flags);\n"
                "\t\tRNDIS_IPA_ERROR_RL(\"use init()/disconnect() before connect()\\n\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n",
                "\tif (next_state == RNDIS_IPA_INVALID) {\n"
                "\t\tspin_unlock_irqrestore(&rndis_ipa_ctx->state_lock, flags);\n"
                "\t\tRNDIS_IPA_ERROR_RL(\"use init()/disconnect() before connect()\\n\");\n"
                "\t\tresult = -EPERM;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
            ),
            (
                "\tif (unlikely(netif_queue_stopped(net))) {\n"
                "\t\tRNDIS_IPA_ERROR_RL(\"interface queue is stopped\\n\");\n"
                "\t\tgoto out;\n"
                "\t}\n",
                "\tif (unlikely(netif_queue_stopped(net))) {\n"
                "\t\tRNDIS_IPA_ERROR_RL(\"interface queue is stopped\\n\");\n"
                "\t\tgoto fail_pm_activate;\n"
                "\t}\n",
            ),
            (
                "\tskb = rndis_encapsulate_skb(skb, rndis_ipa_ctx);\n"
                "\ttrace_rndis_tx_dp(skb->protocol);\n",
                "\tskb = rndis_encapsulate_skb(skb, rndis_ipa_ctx);\n"
                "\tif (unlikely(!skb)) {\n"
                "\t\trndis_ipa_ctx->tx_dropped++;\n"
                "\t\tstatus = NETDEV_TX_OK;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\ttrace_rndis_tx_dp(skb->protocol);\n",
            ),
            (
                "\tNULL_CHECK_RETVAL(private);\n"
                "\tif (ret)\n"
                "\t\treturn;\n"
                "\n"
                "\ttrace_rndis_status_rcvd(skb->protocol);\n",
                "\tNULL_CHECK_RETVAL(private);\n"
                "\tif (ret || !skb)\n"
                "\t\treturn;\n"
                "\n"
                "\ttrace_rndis_status_rcvd(skb->protocol);\n",
            ),
            (
                "\tstruct sk_buff *skb = (struct sk_buff *)data;\n"
                "\tstruct rndis_ipa_dev *rndis_ipa_ctx = private;\n"
                "\tunsigned int packet_len = skb->len;\n"
                "\n"
                "\tRNDIS_IPA_DEBUG\n"
                "\t\t(\"packet Rx, len=%d\\n\",\n"
                "\t\tskb->len);\n",
                "\tstruct sk_buff *skb = (struct sk_buff *)data;\n"
                "\tstruct rndis_ipa_dev *rndis_ipa_ctx = private;\n"
                "\tunsigned int packet_len;\n"
                "\n"
                "\tif (unlikely(!skb))\n"
                "\t\treturn;\n"
                "\tpacket_len = skb->len;\n"
                "\n"
                "\tRNDIS_IPA_DEBUG\n"
                "\t\t(\"packet Rx, len=%d\\n\",\n"
                "\t\tskb->len);\n",
            ),
            (
                "\tif (!rndis_ipa_ctx->deaggregation_enable)\n"
                "\t\tskb_pull(skb, sizeof(struct rndis_pkt_hdr));\n",
                "\tif (!rndis_ipa_ctx->deaggregation_enable) {\n"
                "\t\tif (unlikely(skb->len < sizeof(struct rndis_pkt_hdr))) {\n"
                "\t\t\tRNDIS_IPA_ERROR_RL(\"short RX skb len %u\\n\", skb->len);\n"
                "\t\t\trndis_ipa_ctx->rx_dropped++;\n"
                "\t\t\tdev_kfree_skb_any(skb);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tskb_pull(skb, sizeof(struct rndis_pkt_hdr));\n"
                "\t}\n",
            ),
            (
                "\tspin_lock_irqsave(&rndis_ipa_ctx->state_lock, flags);\n"
                "\tnext_state = rndis_ipa_next_state(rndis_ipa_ctx->state,\n"
                "\t\t\t\t\t  RNDIS_IPA_CLEANUP);\n"
                "\tif (next_state == RNDIS_IPA_INVALID) {\n"
                "\t\tspin_unlock_irqrestore(&rndis_ipa_ctx->state_lock, flags);\n"
                "\t\tRNDIS_IPA_ERROR_RL(\"use disconnect()before clean()\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\trndis_ipa_ctx->state = next_state;\n"
                "\tspin_unlock_irqrestore(&rndis_ipa_ctx->state_lock, flags);\n"
                "\tfree_netdev(rndis_ipa_ctx->net);\n",
                "\tspin_lock_irqsave(&rndis_ipa_ctx->state_lock, flags);\n"
                "\tnext_state = rndis_ipa_next_state(rndis_ipa_ctx->state,\n"
                "\t\t\t\t\t  RNDIS_IPA_CLEANUP);\n"
                "\tif (next_state == RNDIS_IPA_INVALID)\n"
                "\t\tRNDIS_IPA_ERROR_RL(\"use disconnect()before clean()\\n\");\n"
                "\telse\n"
                "\t\trndis_ipa_ctx->state = next_state;\n"
                "\tspin_unlock_irqrestore(&rndis_ipa_ctx->state_lock, flags);\n"
                "\tfree_netdev(rndis_ipa_ctx->net);\n",
            ),
            (
                "\t\tif (!new_skb) {\n"
                "\t\t\tRNDIS_IPA_ERROR_RL(\"no memory for skb expand\\n\");\n"
                "\t\t\treturn skb;\n"
                "\t\t}\n",
                "\t\tif (!new_skb) {\n"
                "\t\t\tRNDIS_IPA_ERROR_RL(\"no memory for skb expand\\n\");\n"
                "\t\t\tdev_kfree_skb_any(skb);\n"
                "\t\t\treturn NULL;\n"
                "\t\t}\n",
            ),
            (
                "\tipa_to_usb_ep_cfg.aggr.aggr_byte_limit =\n"
                "\t\t(max_xfer_size_bytes_to_host - mtu) / 1024;\n",
                "\tipa_to_usb_ep_cfg.aggr.aggr_byte_limit =\n"
                "\t\t(max_xfer_size_bytes_to_host > mtu) ?\n"
                "\t\t(max_xfer_size_bytes_to_host - mtu) / 1024 : 0;\n",
            ),
            (
                "\trndis_ipa_ctx->directory = debugfs_create_dir(DEBUGFS_DIR_NAME, NULL);\n"
                "\tif (!rndis_ipa_ctx->directory) {\n"
                "\t\tRNDIS_IPA_ERROR(\"could not create debugfs directory entry\\n\");\n"
                "\t\tgoto fail_directory;\n"
                "\t}\n",
                "\trndis_ipa_ctx->directory = debugfs_create_dir(DEBUGFS_DIR_NAME, NULL);\n"
                "\tif (IS_ERR_OR_NULL(rndis_ipa_ctx->directory)) {\n"
                "\t\trndis_ipa_ctx->directory = NULL;\n"
                "\t\tRNDIS_IPA_ERROR(\"could not create debugfs directory entry\\n\");\n"
                "\t\tgoto fail_directory;\n"
                "\t}\n",
            ),
            (
                "\tif (!aggr_directory) {\n"
                "\t\tRNDIS_IPA_ERROR(\"could not create debugfs aggr entry\\n\");\n"
                "\t\tgoto fail_directory;\n"
                "\t}\n",
                "\tif (IS_ERR_OR_NULL(aggr_directory)) {\n"
                "\t\tRNDIS_IPA_ERROR(\"could not create debugfs aggr entry\\n\");\n"
                "\t\tgoto fail_file;\n"
                "\t}\n",
            ),
            (
                "\tif (file == NULL)\n"
                "\t\treturn -EFAULT;\n"
                "\trndis_ipa_ctx = file->private_data;\n"
                "\n"
                "\tresult = ipa3_cfg_ep(rndis_ipa_ctx->usb_to_ipa_hdl, &ipa_to_usb_ep_cfg);\n",
                "\tif (file == NULL || file->private_data == NULL)\n"
                "\t\treturn -EFAULT;\n"
                "\trndis_ipa_ctx = file->private_data;\n"
                "\n"
                "\tresult = ipa3_cfg_ep(rndis_ipa_ctx->ipa_to_usb_hdl, &ipa_to_usb_ep_cfg);\n",
            ),
        ],
    )

    # =========================================================================
    # 4. IPA RM (techpack/dataipa/drivers/platform/msm/ipa/ipa_rm.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_rm.c",
        "/* COS17_R4_IPA_RM_FIX */",
        "ipa_rm.c fix consumer lookup lock/NULL, work leaks, queue_work fail leak, EINVAL sign, destroy order & NULL ctx",
        [
            (
                "\tstruct ipa_rm_resource *consumer;\n"
                "\tunsigned long time;\n"
                "\tunsigned long flags;\n",
                "\tstruct ipa_rm_resource *consumer = NULL; /* COS17_R4_IPA_RM_FIX */\n"
                "\tunsigned long time;\n"
                "\tunsigned long flags;\n",
            ),
            (
                "\tif (result == -EINPROGRESS) {\n"
                "\t\tipa_rm_dep_graph_get_resource(ipa_rm_ctx->dep_graph,\n"
                "\t\t\t\tdepends_on_name,\n"
                "\t\t\t\t&consumer);\n"
                "\t\tIPA_RM_DBG(\"%s waits for GRANT of %s.\\n\",\n",
                "\tif (result == -EINPROGRESS) {\n"
                "\t\tspin_lock_irqsave(&ipa_rm_ctx->ipa_rm_lock, flags);\n"
                "\t\tresult = ipa_rm_dep_graph_get_resource(ipa_rm_ctx->dep_graph,\n"
                "\t\t\t\tdepends_on_name,\n"
                "\t\t\t\t&consumer);\n"
                "\t\tspin_unlock_irqrestore(&ipa_rm_ctx->ipa_rm_lock, flags);\n"
                "\t\tif (result || !consumer) {\n"
                "\t\t\tIPA_RM_ERR(\"failed to get consumer %s\\n\",\n"
                "\t\t\t\tipa_rm_resource_str(depends_on_name));\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tIPA_RM_DBG(\"%s waits for GRANT of %s.\\n\",\n",
            ),
            (
                "\tif (!IPA_RM_RESORCE_IS_CONS(resource_name)) {\n"
                "\t\tIPA_RM_ERR(\"can be called on CONS only\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&ipa_rm_ctx->ipa_rm_lock, flags);\n",
                "\tif (unlikely(!ipa_rm_ctx)) {\n"
                "\t\tIPA_RM_ERR(\"IPA RM was not initialized\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!IPA_RM_RESORCE_IS_CONS(resource_name)) {\n"
                "\t\tIPA_RM_ERR(\"can be called on CONS only\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&ipa_rm_ctx->ipa_rm_lock, flags);\n",
            ),
            (
                "\trelease_work = kzalloc(sizeof(*release_work), GFP_ATOMIC);\n"
                "\tif (!release_work) {\n"
                "\t\tresult = -ENOMEM;\n"
                "\t\tgoto bail;\n"
                "\t}\n",
                "\trelease_work = kzalloc(sizeof(*release_work), GFP_ATOMIC);\n"
                "\tif (!release_work) {\n"
                "\t\tipa_rm_resource_consumer_release(\n"
                "\t\t\t(struct ipa_rm_resource_cons *)resource, 0, false);\n"
                "\t\tresult = -ENOMEM;\n"
                "\t\tgoto bail;\n"
                "\t}\n",
            ),
            (
                "\tif (!IPA_RM_RESORCE_IS_CONS(ipa_rm_work->resource_name)) {\n"
                "\t\tIPA_RM_ERR(\"resource is not CONS\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tIPA_ACTIVE_CLIENTS_INC_RESOURCE(ipa_rm_resource_str(\n",
                "\tif (!IPA_RM_RESORCE_IS_CONS(ipa_rm_work->resource_name)) {\n"
                "\t\tIPA_RM_ERR(\"resource is not CONS\\n\");\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tIPA_ACTIVE_CLIENTS_INC_RESOURCE(ipa_rm_resource_str(\n",
            ),
            (
                "\tif (!IPA_RM_RESORCE_IS_CONS(ipa_rm_work->resource_name)) {\n"
                "\t\tIPA_RM_ERR(\"resource is not CONS\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tipa3_suspend_resource_sync(ipa_rm_work->resource_name);\n"
                "\tspin_lock_irqsave(&ipa_rm_ctx->ipa_rm_lock, flags);\n"
                "\tif (ipa_rm_dep_graph_get_resource(ipa_rm_ctx->dep_graph,\n"
                "\t\t\t\t\tipa_rm_work->resource_name,\n"
                "\t\t\t\t\t&resource) != 0){\n"
                "\t\tIPA_RM_ERR(\"resource does not exists\\n\");\n"
                "\t\tspin_unlock_irqrestore(&ipa_rm_ctx->ipa_rm_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (!IPA_RM_RESORCE_IS_CONS(ipa_rm_work->resource_name)) {\n"
                "\t\tIPA_RM_ERR(\"resource is not CONS\\n\");\n"
                "\t\tkfree(ipa_rm_work);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tipa3_suspend_resource_sync(ipa_rm_work->resource_name);\n"
                "\tspin_lock_irqsave(&ipa_rm_ctx->ipa_rm_lock, flags);\n"
                "\tif (ipa_rm_dep_graph_get_resource(ipa_rm_ctx->dep_graph,\n"
                "\t\t\t\t\tipa_rm_work->resource_name,\n"
                "\t\t\t\t\t&resource) != 0){\n"
                "\t\tIPA_RM_ERR(\"resource does not exists\\n\");\n"
                "\t\tspin_unlock_irqrestore(&ipa_rm_ctx->ipa_rm_lock, flags);\n"
                "\t\tkfree(ipa_rm_work);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\t\tresult = queue_work(ipa_rm_ctx->ipa_rm_wq,\n"
                "\t\t\t\t(struct work_struct *)work);\n"
                "\t}\n"
                "\n"
                "\treturn result;\n"
                "}\n"
                "\n"
                "int ipa_rm_wq_send_suspend_cmd",
                "\t\tif (!ipa_rm_ctx || !ipa_rm_ctx->ipa_rm_wq ||\n"
                "\t\t    !queue_work(ipa_rm_ctx->ipa_rm_wq,\n"
                "\t\t\t\t(struct work_struct *)work)) {\n"
                "\t\t\tkfree(work);\n"
                "\t\t\tresult = 0;\n"
                "\t\t} else {\n"
                "\t\t\tresult = 1;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn result;\n"
                "}\n"
                "\n"
                "int ipa_rm_wq_send_suspend_cmd",
            ),
            (
                "\t\twork->needed_bw = needed_bw;\n"
                "\t\tresult = queue_work(ipa_rm_ctx->ipa_rm_wq,\n"
                "\t\t\t\t(struct work_struct *)work);\n"
                "\t}\n",
                "\t\twork->needed_bw = needed_bw;\n"
                "\t\tif (!ipa_rm_ctx || !ipa_rm_ctx->ipa_rm_wq ||\n"
                "\t\t    !queue_work(ipa_rm_ctx->ipa_rm_wq,\n"
                "\t\t\t\t(struct work_struct *)work)) {\n"
                "\t\t\tkfree(work);\n"
                "\t\t\tresult = 0;\n"
                "\t\t} else {\n"
                "\t\t\tresult = 1;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\twork->inc_usage_count = inc_usage_count;\n"
                "\t\tresult = queue_work(ipa_rm_ctx->ipa_rm_wq,\n"
                "\t\t\t\t(struct work_struct *)work);\n",
                "\t\twork->inc_usage_count = inc_usage_count;\n"
                "\t\tif (!ipa_rm_ctx || !ipa_rm_ctx->ipa_rm_wq ||\n"
                "\t\t    !queue_work(ipa_rm_ctx->ipa_rm_wq,\n"
                "\t\t\t\t(struct work_struct *)work)) {\n"
                "\t\t\tkfree(work);\n"
                "\t\t\tresult = 0;\n"
                "\t\t} else {\n"
                "\t\t\tresult = 1;\n"
                "\t\t}\n",
            ),
            (
                "create_wq_fail:\n"
                "\tkfree(ipa_rm_ctx);\n"
                "bail:\n",
                "create_wq_fail:\n"
                "\tkfree(ipa_rm_ctx);\n"
                "\tipa_rm_ctx = NULL;\n"
                "bail:\n",
            ),
            (
                "\tint i, cnt = 0, result = EINVAL;\n"
                "\tstruct ipa_rm_resource *resource = NULL;\n"
                "\tu32 sum_bw_prod = 0;\n"
                "\tu32 sum_bw_cons = 0;\n"
                "\n"
                "\tif (!buf || size < 0)\n"
                "\t\treturn result;\n",
                "\tint i, cnt = 0, result = -EINVAL;\n"
                "\tstruct ipa_rm_resource *resource = NULL;\n"
                "\tu32 sum_bw_prod = 0;\n"
                "\tu32 sum_bw_cons = 0;\n"
                "\n"
                "\tif (!buf || size < 0 || !ipa_rm_ctx)\n"
                "\t\treturn result;\n",
            ),
            (
                "\twork->volt = volt;\n"
                "\twork->bandwidth_mbps = bandwidth;\n"
                "\tqueue_work(ipa_rm_ctx->ipa_rm_wq, &work->work);\n",
                "\twork->volt = volt;\n"
                "\twork->bandwidth_mbps = bandwidth;\n"
                "\tif (!ipa_rm_ctx || !ipa_rm_ctx->ipa_rm_wq ||\n"
                "\t    !queue_work(ipa_rm_ctx->ipa_rm_wq, &work->work))\n"
                "\t\tkfree(work);\n",
            ),
            (
                "void ipa_rm_exit(void)\n"
                "{\n"
                "\tIPA_RM_DBG(\"ENTER\\n\");\n"
                "\tipa_rm_dep_graph_delete(ipa_rm_ctx->dep_graph);\n"
                "\tdestroy_workqueue(ipa_rm_ctx->ipa_rm_wq);\n"
                "\tkfree(ipa_rm_ctx);\n"
                "\tipa_rm_ctx = NULL;\n"
                "\tIPA_RM_DBG(\"EXIT\\n\");\n"
                "}\n",
                "void ipa_rm_exit(void)\n"
                "{\n"
                "\tIPA_RM_DBG(\"ENTER\\n\");\n"
                "\tif (!ipa_rm_ctx)\n"
                "\t\treturn;\n"
                "\tif (ipa_rm_ctx->ipa_rm_wq)\n"
                "\t\tdestroy_workqueue(ipa_rm_ctx->ipa_rm_wq);\n"
                "\tipa_rm_dep_graph_delete(ipa_rm_ctx->dep_graph);\n"
                "\tkfree(ipa_rm_ctx);\n"
                "\tipa_rm_ctx = NULL;\n"
                "\tIPA_RM_DBG(\"EXIT\\n\");\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 5. IPA Reg Dump (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/dump/ipa_reg_dump.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/dump/ipa_reg_dump.c",
        "/* COS17_R4_IPA_REG_DUMP_FIX */",
        "ipa_reg_dump.c fix access[asub] OOB, NULL ctx/ram ptrs, SHRAM bounds, memcpy_fromio & double iounmap",
        [
            (
                "\tu32 i, asub = ipa3_ctx->sd_state;\n"
                "\n"
                "\tfor (i = 0; i < ARRAY_SIZE(mem_access_map); i++) {\n"
                "\t\tif (addr >= mem_access_map[i].addr_range_begin &&\n"
                "\t\t\taddr <  mem_access_map[i].addr_range_end) {\n"
                "\t\t\treturn mem_access_map[i].access[asub];\n"
                "\t\t}\n"
                "\t}\n",
                "\tu32 i, asub = ipa3_ctx->sd_state; /* COS17_R4_IPA_REG_DUMP_FIX */\n"
                "\n"
                "\tif (asub >= ARRAY_SIZE(mem_access_map[0].access))\n"
                "\t\treturn &io_matrix[AA_COMBO];\n"
                "\n"
                "\tfor (i = 0; i < ARRAY_SIZE(mem_access_map); i++) {\n"
                "\t\tif (addr >= mem_access_map[i].addr_range_begin &&\n"
                "\t\t\taddr <  mem_access_map[i].addr_range_end) {\n"
                "\t\t\treturn mem_access_map[i].access[asub];\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "void ipa_save_gsi_ver(void)\n"
                "{\n"
                "\tif (!ipa3_ctx->do_register_collection_on_crash)\n"
                "\t\treturn;\n",
                "void ipa_save_gsi_ver(void)\n"
                "{\n"
                "\tif (!ipa3_ctx || !ipa3_ctx->do_register_collection_on_crash ||\n"
                "\t    !ipa3_ctx->reg_collection_base)\n"
                "\t\treturn;\n",
            ),
            (
                "\tif (!ipa3_ctx->do_register_collection_on_crash)\n"
                "\t\treturn;\n"
                "\n"
                "\tIPAERR(\"Commencing\\n\");\n",
                "\tif (!ipa3_ctx || !ipa3_ctx->do_register_collection_on_crash ||\n"
                "\t    !ipa3_ctx->reg_collection_base)\n"
                "\t\treturn;\n"
                "\n"
                "\tIPAERR(\"Commencing\\n\");\n",
            ),
            (
                "\t\tif (!ipa_reg_save.gsi.ch_cntxt.a7[\n"
                "\t\t\t\ti].gsi_map_ee_n_ch_k_vp_table.valid)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tipa_reg_save.gsi.ch_cntxt.a7[\n"
                "\t\t\ti].mcs_channel_scratch.scratch4.shram =\n",
                "\t\tif (!ipa_reg_save.gsi.ch_cntxt.a7[\n"
                "\t\t\t\ti].gsi_map_ee_n_ch_k_vp_table.valid)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (n + IPA_GSI_OFFSET_WORDS_SCRATCH5 > HWIO_GSI_SHRAM_n_MAXn)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tipa_reg_save.gsi.ch_cntxt.a7[\n"
                "\t\t\ti].mcs_channel_scratch.scratch4.shram =\n",
            ),
            (
                "\t\tif (io->read == act_read) {\n"
                "\t\t\tmemcpy((void *)ipa_reg_save.pkt_ctntx,\n"
                "\t\t\t\t   (const void *)\n"
                "\t\t\t\t   (ipa3_ctx->reg_collection_base + ofst),\n"
                "\t\t\t\t   sizeof(ipa_reg_save.pkt_ctntx));\n",
                "\t\tif (io->read == act_read) {\n"
                "\t\t\tmemcpy_fromio((void *)ipa_reg_save.pkt_ctntx,\n"
                "\t\t\t\t      ipa3_ctx->reg_collection_base + ofst,\n"
                "\t\t\t\t      sizeof(ipa_reg_save.pkt_ctntx));\n",
            ),
            (
                "\tif (ipa3_ctx->do_ram_collection_on_crash) {\n"
                "\t\tfor (i = 0; i < IPA_IU_SIZE / sizeof(u32); i++) {\n",
                "\tif (ipa3_ctx->do_ram_collection_on_crash &&\n"
                "\t    ipa_reg_save.ipa.ipa_iu_ptr && ipa_reg_save.ipa.ipa_sram_ptr &&\n"
                "\t    ipa_reg_save.ipa.ipa_mbox_ptr && ipa_reg_save.ipa.ipa_hram_ptr &&\n"
                "\t    ipa_reg_save.ipa.ipa_seq_ptr && ipa_reg_save.ipa.ipa_gsi_ptr) {\n"
                "\t\tfor (i = 0; i < IPA_IU_SIZE / sizeof(u32); i++) {\n",
            ),
            (
                "alloc_fail2:\n"
                "\tkfree(ipa_reg_save.ipa.ipa_seq_ptr);\n"
                "\tkfree(ipa_reg_save.ipa.ipa_hram_ptr);\n"
                "\tkfree(ipa_reg_save.ipa.ipa_mbox_ptr);\n"
                "\tkfree(ipa_reg_save.ipa.ipa_sram_ptr);\n"
                "\tkfree(ipa_reg_save.ipa.ipa_iu_ptr);\n"
                "\tiounmap(ipa3_ctx->reg_collection_base);\n",
                "alloc_fail2:\n"
                "\tkfree(ipa_reg_save.ipa.ipa_seq_ptr);\n"
                "\tipa_reg_save.ipa.ipa_seq_ptr = NULL;\n"
                "\tkfree(ipa_reg_save.ipa.ipa_hram_ptr);\n"
                "\tipa_reg_save.ipa.ipa_hram_ptr = NULL;\n"
                "\tkfree(ipa_reg_save.ipa.ipa_mbox_ptr);\n"
                "\tipa_reg_save.ipa.ipa_mbox_ptr = NULL;\n"
                "\tkfree(ipa_reg_save.ipa.ipa_sram_ptr);\n"
                "\tipa_reg_save.ipa.ipa_sram_ptr = NULL;\n"
                "\tkfree(ipa_reg_save.ipa.ipa_iu_ptr);\n"
                "\tipa_reg_save.ipa.ipa_iu_ptr = NULL;\n"
                "\tiounmap(ipa3_ctx->reg_collection_base);\n"
                "\tipa3_ctx->reg_collection_base = NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 6. IPA DP (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_dp.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_dp.c",
        "/* COS17_R4_IPA_DP_FIX */",
        "ipa_dp.c fix pipe OOB, max_desc underflow, setup/teardown unwinds, WLAN double list_del, neg modulo, NAPI GFP_ATOMIC, div-by-0 & ring DMA",
        [
            (
                "\tWARN_ON(src_pipe >= ipa3_ctx->ipa_num_pipes);\n"
                "\n"
                "\tif (!ipa3_ctx->ep[src_pipe].status.status_en)\n"
                "\t\treturn;\n",
                "\tif (WARN_ON(src_pipe < 0 || /* COS17_R4_IPA_DP_FIX */\n"
                "\t\t    src_pipe >= ipa3_ctx->ipa_num_pipes))\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!ipa3_ctx->ep[src_pipe].status.status_en)\n"
                "\t\treturn;\n",
            ),
            (
                "\tif (unlikely(num_desc > IPA_SEND_MAX_DESC)) {\n"
                "\t\tIPAERR(\"max descriptors reached need=%d max=%d\\n\",\n"
                "\t\t\tnum_desc, IPA_SEND_MAX_DESC);\n"
                "\t\tWARN_ON(1);\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tmax_desc = gsi_ep_cfg->ipa_if_tlv;\n"
                "\tif (gsi_ep_cfg->prefetch_mode == GSI_SMART_PRE_FETCH ||\n"
                "\t\tgsi_ep_cfg->prefetch_mode == GSI_FREE_PRE_FETCH)\n"
                "\t\tmax_desc -= gsi_ep_cfg->prefetch_threshold;\n",
                "\tif (unlikely(!num_desc || num_desc > IPA_SEND_MAX_DESC)) {\n"
                "\t\tIPAERR(\"invalid descriptors need=%d max=%d\\n\",\n"
                "\t\t\tnum_desc, IPA_SEND_MAX_DESC);\n"
                "\t\tWARN_ON(1);\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tmax_desc = gsi_ep_cfg->ipa_if_tlv;\n"
                "\tif (gsi_ep_cfg->prefetch_mode == GSI_SMART_PRE_FETCH ||\n"
                "\t\tgsi_ep_cfg->prefetch_mode == GSI_FREE_PRE_FETCH)\n"
                "\t\tmax_desc = (max_desc > gsi_ep_cfg->prefetch_threshold) ?\n"
                "\t\t\t(max_desc - gsi_ep_cfg->prefetch_threshold) : 0;\n",
            ),
            (
                "\tfor (j = 0; j < i; j++) {\n"
                "\t\tnext_pkt = list_next_entry(tx_pkt, link);\n"
                "\t\tlist_del(&tx_pkt->link);\n",
                "\tfor (j = 0; j < i; j++) {\n"
                "\t\tnext_pkt = list_next_entry(tx_pkt, link);\n"
                "\t\tlist_del(&tx_pkt->link);\n"
                "\t\tsys->len--;\n",
            ),
            (
                "\tchar buff[IPA_RESOURCE_NAME_MAX];\n"
                "\tstruct ipa_ep_cfg ep_cfg_copy;\n"
                "\n"
                "\tif (sys_in == NULL || clnt_hdl == NULL) {\n",
                "\tchar buff[IPA_RESOURCE_NAME_MAX];\n"
                "\tstruct ipa_ep_cfg ep_cfg_copy;\n"
                "\tenum ipa_client_type orig_client;\n"
                "\tbool own_pm_hdl = false;\n"
                "\n"
                "\tif (sys_in == NULL || clnt_hdl == NULL) {\n",
            ),
            (
                "\tIPA_ACTIVE_CLIENTS_INC_EP(sys_in->client);\n"
                "\tmemset(ep, 0, offsetof(struct ipa3_ep_context, sys));\n",
                "\torig_client = sys_in->client;\n"
                "\tIPA_ACTIVE_CLIENTS_INC_EP(orig_client);\n"
                "\tmemset(ep, 0, offsetof(struct ipa3_ep_context, sys));\n",
            ),
            (
                "\t\t\tresult = ipa_pm_register(&pm_reg, &ep->sys->pm_hdl);\n"
                "\t\t\tif (result) {\n"
                "\t\t\t\tIPAERR(\"failed to create IPA PM client %d\\n\",\n"
                "\t\t\t\t\tresult);\n"
                "\t\t\t\tgoto fail_pm;\n"
                "\t\t\t}\n",
                "\t\t\tresult = ipa_pm_register(&pm_reg, &ep->sys->pm_hdl);\n"
                "\t\t\tif (result) {\n"
                "\t\t\t\tIPAERR(\"failed to create IPA PM client %d\\n\",\n"
                "\t\t\t\t\tresult);\n"
                "\t\t\t\tgoto fail_pm;\n"
                "\t\t\t}\n"
                "\t\t\town_pm_hdl = true;\n",
            ),
            (
                "\t\t\tep->sys->repl->cache = kcalloc(ep->sys->repl->capacity,\n"
                "\t\t\t\t\tsizeof(void *), GFP_KERNEL);\n"
                "\t\t\tatomic_set(&ep->sys->repl->head_idx, 0);\n",
                "\t\t\tep->sys->repl->cache = kcalloc(ep->sys->repl->capacity,\n"
                "\t\t\t\t\tsizeof(void *), GFP_KERNEL);\n"
                "\t\t\tif (!ep->sys->repl->cache) {\n"
                "\t\t\t\tresult = -ENOMEM;\n"
                "\t\t\t\tgoto fail_repl;\n"
                "\t\t\t}\n"
                "\t\t\tatomic_set(&ep->sys->repl->head_idx, 0);\n",
            ),
            (
                "\t\tresult = ipa3_setup_sys_pipe(sys_in, &wan_handle);\n"
                "\t\tif (result) {\n"
                "\t\t\tIPAERR(\"failed to setup default coalescing pipe\\n\");\n"
                "\t\t\tgoto fail_repl;\n"
                "\t\t}\n",
                "\t\tresult = ipa3_setup_sys_pipe(sys_in, &wan_handle);\n"
                "\t\tif (result) {\n"
                "\t\t\tIPAERR(\"failed to setup default coalescing pipe\\n\");\n"
                "\t\t\tsys_in->client = orig_client;\n"
                "\t\t\tipa3_stop_gsi_channel(ipa_ep_idx);\n"
                "\t\t\tgoto fail_gen3;\n"
                "\t\t}\n",
            ),
            (
                "fail_napi:\n"
                "\t/* Delete NAPI TX object. */\n"
                "\tif (ipa3_ctx->tx_napi_enable &&\n"
                "\t\t(IPA_CLIENT_IS_PROD(sys_in->client)))\n"
                "\t\tnetif_napi_del(&ep->sys->napi_tx);\n"
                "fail_gen2:\n"
                "\tipa_pm_deregister(ep->sys->pm_hdl);\n"
                "fail_pm:\n"
                "\tif (ep->sys->freepage_wq)\n"
                "\t\tdestroy_workqueue(ep->sys->freepage_wq);\n"
                "fail_wq3:\n"
                "\tdestroy_workqueue(ep->sys->repl_wq);\n"
                "fail_wq2:\n"
                "\tdestroy_workqueue(ep->sys->wq);\n"
                "fail_wq:\n"
                "\tkfree(ep->sys);\n"
                "\tmemset(&ipa3_ctx->ep[ipa_ep_idx], 0, sizeof(struct ipa3_ep_context));\n"
                "fail_and_disable_clocks:\n"
                "\tIPA_ACTIVE_CLIENTS_DEC_EP(sys_in->client);\n",
                "fail_napi:\n"
                "\t/* Delete NAPI TX object. */\n"
                "\tif (ipa3_ctx->tx_napi_enable &&\n"
                "\t\tIPA_CLIENT_IS_PROD(orig_client) &&\n"
                "\t\torig_client != IPA_CLIENT_APPS_WAN_PROD)\n"
                "\t\tnetif_napi_del(&ep->sys->napi_tx);\n"
                "fail_gen2:\n"
                "\tif (own_pm_hdl)\n"
                "\t\tipa_pm_deregister(ep->sys->pm_hdl);\n"
                "fail_pm:\n"
                "\tif (ep->sys->freepage_wq)\n"
                "\t\tdestroy_workqueue(ep->sys->freepage_wq);\n"
                "fail_wq3:\n"
                "\tdestroy_workqueue(ep->sys->repl_wq);\n"
                "fail_wq2:\n"
                "\tdestroy_workqueue(ep->sys->wq);\n"
                "fail_wq:\n"
                "\tkfree(ep->sys);\n"
                "\tmemset(&ipa3_ctx->ep[ipa_ep_idx], 0, sizeof(struct ipa3_ep_context));\n"
                "fail_and_disable_clocks:\n"
                "\tIPA_ACTIVE_CLIENTS_DEC_EP(orig_client);\n",
            ),
            (
                "\tif (result != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"GSI stop chan err: %d.\\n\", result);\n"
                "\t\tipa_assert();\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\t/* Wait untill end point moving to interrupt mode before teardown */\n",
                "\tif (result != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"GSI stop chan err: %d.\\n\", result);\n"
                "\t\tipa_assert();\n"
                "\t\tif (!ep->keep_ipa_awake)\n"
                "\t\t\tIPA_ACTIVE_CLIENTS_DEC_EP(ipa3_get_client_mapping(clnt_hdl));\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\t/* Wait untill end point moving to interrupt mode before teardown */\n",
            ),
            (
                "\t\tif (i == IPA_EP_NOT_ALLOCATED) {\n"
                "\t\t\tIPAERR(\"failed to get idx\");\n"
                "\t\t\treturn i;\n"
                "\t\t}\n"
                "\n"
                "\t\tresult = ipa3_teardown_coal_def_pipe(i);\n"
                "\t\tif (result) {\n"
                "\t\t\tIPAERR(\"failed to teardown default coal pipe\\n\");\n"
                "\t\t\treturn result;\n"
                "\t\t}\n",
                "\t\tif (i == IPA_EP_NOT_ALLOCATED) {\n"
                "\t\t\tIPAERR(\"failed to get idx\");\n"
                "\t\t\tif (!ep->keep_ipa_awake)\n"
                "\t\t\t\tIPA_ACTIVE_CLIENTS_DEC_EP(ipa3_get_client_mapping(clnt_hdl));\n"
                "\t\t\treturn i;\n"
                "\t\t}\n"
                "\n"
                "\t\tresult = ipa3_teardown_coal_def_pipe(i);\n"
                "\t\tif (result) {\n"
                "\t\t\tIPAERR(\"failed to teardown default coal pipe\\n\");\n"
                "\t\t\tif (!ep->keep_ipa_awake)\n"
                "\t\t\t\tIPA_ACTIVE_CLIENTS_DEC_EP(ipa3_get_client_mapping(clnt_hdl));\n"
                "\t\t\treturn result;\n"
                "\t\t}\n",
            ),
            (
                "\tif (result != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"Failed to reset chan: %d.\\n\", result);\n"
                "\t\tipa_assert();\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\tdma_free_coherent(ipa3_ctx->pdev,\n"
                "\t\tep->gsi_mem_info.chan_ring_len,\n"
                "\t\tep->gsi_mem_info.chan_ring_base_vaddr,\n"
                "\t\tep->gsi_mem_info.chan_ring_base_addr);\n"
                "\tresult = gsi_dealloc_channel(ep->gsi_chan_hdl);\n"
                "\tif (result != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"Failed to dealloc chan: %d.\\n\", result);\n"
                "\t\tipa_assert();\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\t/* free event ring only when it is present */\n",
                "\tif (result != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"Failed to reset chan: %d.\\n\", result);\n"
                "\t\tipa_assert();\n"
                "\t\tif (!ep->keep_ipa_awake)\n"
                "\t\t\tIPA_ACTIVE_CLIENTS_DEC_EP(ipa3_get_client_mapping(clnt_hdl));\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\tdma_free_coherent(ipa3_ctx->pdev,\n"
                "\t\tep->gsi_mem_info.chan_ring_len,\n"
                "\t\tep->gsi_mem_info.chan_ring_base_vaddr,\n"
                "\t\tep->gsi_mem_info.chan_ring_base_addr);\n"
                "\tresult = gsi_dealloc_channel(ep->gsi_chan_hdl);\n"
                "\tif (result != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"Failed to dealloc chan: %d.\\n\", result);\n"
                "\t\tipa_assert();\n"
                "\t\tif (!ep->keep_ipa_awake)\n"
                "\t\t\tIPA_ACTIVE_CLIENTS_DEC_EP(ipa3_get_client_mapping(clnt_hdl));\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\t/* free event ring only when it is present */\n",
            ),
            (
                "\t\tresult = gsi_reset_evt_ring(ep->gsi_evt_ring_hdl);\n"
                "\t\tif (WARN(result != GSI_STATUS_SUCCESS, \"reset evt %d\", result))\n"
                "\t\t\treturn result;\n",
                "\t\tresult = gsi_reset_evt_ring(ep->gsi_evt_ring_hdl);\n"
                "\t\tif (WARN(result != GSI_STATUS_SUCCESS, \"reset evt %d\", result)) {\n"
                "\t\t\tif (!ep->keep_ipa_awake)\n"
                "\t\t\t\tIPA_ACTIVE_CLIENTS_DEC_EP(ipa3_get_client_mapping(clnt_hdl));\n"
                "\t\t\treturn result;\n"
                "\t\t}\n",
            ),
            (
                "\t\tresult = gsi_dealloc_evt_ring(ep->gsi_evt_ring_hdl);\n"
                "\t\tif (WARN(result != GSI_STATUS_SUCCESS, \"deall evt %d\", result))\n"
                "\t\t\treturn result;\n",
                "\t\tresult = gsi_dealloc_evt_ring(ep->gsi_evt_ring_hdl);\n"
                "\t\tif (WARN(result != GSI_STATUS_SUCCESS, \"deall evt %d\", result)) {\n"
                "\t\t\tif (!ep->keep_ipa_awake)\n"
                "\t\t\t\tIPA_ACTIVE_CLIENTS_DEC_EP(ipa3_get_client_mapping(clnt_hdl));\n"
                "\t\t\treturn result;\n"
                "\t\t}\n",
            ),
            (
                "\tif (skb->len == 0) {\n"
                "\t\tIPAERR(\"packet size is 0\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (unlikely(!skb || skb->len == 0)) {\n"
                "\t\tIPAERR(\"packet is NULL or size is 0\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tmax_desc =  gsi_ep->ipa_if_tlv;\n"
                "\tif (gsi_ep->prefetch_mode == GSI_SMART_PRE_FETCH ||\n"
                "\t\tgsi_ep->prefetch_mode == GSI_FREE_PRE_FETCH)\n"
                "\t\tmax_desc -= gsi_ep->prefetch_threshold;\n",
                "\tif (dst_ep_idx != -1 &&\n"
                "\t    (dst_ep_idx < 0 || dst_ep_idx >= ipa3_ctx->ipa_num_pipes)) {\n"
                "\t\tIPAERR(\"invalid dst_ep_idx %d\\n\", dst_ep_idx);\n"
                "\t\tgoto fail_gen;\n"
                "\t}\n"
                "\tmax_desc =  gsi_ep->ipa_if_tlv;\n"
                "\tif (gsi_ep->prefetch_mode == GSI_SMART_PRE_FETCH ||\n"
                "\t\tgsi_ep->prefetch_mode == GSI_FREE_PRE_FETCH)\n"
                "\t\tmax_desc = (max_desc > gsi_ep->prefetch_threshold) ?\n"
                "\t\t\t(max_desc - gsi_ep->prefetch_threshold) : 0;\n",
            ),
            (
                "\ttail = atomic_read(&sys->repl->tail_idx);\n"
                "\thead = atomic_read(&sys->repl->head_idx);\n"
                "\tavail = (tail - head) % sys->repl->capacity;\n",
                "\tif (!sys->repl->capacity)\n"
                "\t\treturn;\n"
                "\ttail = atomic_read(&sys->repl->tail_idx);\n"
                "\thead = atomic_read(&sys->repl->head_idx);\n"
                "\tavail = (tail - head + sys->repl->capacity) % sys->repl->capacity;\n",
            ),
            (
                "fail_provide_rx_buffer:\n"
                "\tlist_del(&rx_pkt->link);\n"
                "\tspin_unlock_bh(&ipa3_ctx->wc_memb.wlan_spinlock);\n",
                "fail_provide_rx_buffer:\n"
                "\tlist_add(&rx_pkt->link, &ipa3_ctx->wc_memb.wlan_comm_desc_list);\n"
                "\tipa3_ctx->wc_memb.wlan_comm_free_cnt++;\n"
                "\tspin_unlock_bh(&ipa3_ctx->wc_memb.wlan_spinlock);\n",
            ),
            (
                "\twhile (rx_len_cached < sys->rx_pool_sz) {\n"
                "\t\tif (list_empty(&sys->rcycl_list)) {\n"
                "\t\t\trx_pkt = kmem_cache_zalloc(\n"
                "\t\t\t\tipa3_ctx->rx_pkt_wrapper_cache, flag);\n"
                "\t\t\tif (!rx_pkt)\n"
                "\t\t\t\tgoto fail_kmem_cache_alloc;\n"
                "\n"
                "\t\t\tINIT_WORK(&rx_pkt->work, ipa3_wq_rx_avail);\n"
                "\t\t\trx_pkt->sys = sys;\n"
                "\n"
                "\t\t\trx_pkt->data.skb = sys->get_skb(sys->rx_buff_sz, flag);\n"
                "\t\t\tif (rx_pkt->data.skb == NULL) {\n"
                "\t\t\t\tIPAERR(\"failed to alloc skb\\n\");\n"
                "\t\t\t\tkmem_cache_free(ipa3_ctx->rx_pkt_wrapper_cache,\n"
                "\t\t\t\t\trx_pkt);\n"
                "\t\t\t\tgoto fail_kmem_cache_alloc;\n"
                "\t\t\t}\n"
                "\t\t\tptr = skb_put(rx_pkt->data.skb, sys->rx_buff_sz);\n"
                "\t\t\trx_pkt->data.dma_addr = dma_map_single(ipa3_ctx->pdev,\n"
                "\t\t\t\tptr, sys->rx_buff_sz, DMA_FROM_DEVICE);\n"
                "\t\t\tif (dma_mapping_error(ipa3_ctx->pdev,\n"
                "\t\t\t\trx_pkt->data.dma_addr)) {\n"
                "\t\t\t\tIPAERR(\"dma_map_single failure %pK for %pK\\n\",\n"
                "\t\t\t\t\t(void *)rx_pkt->data.dma_addr, ptr);\n"
                "\t\t\t\tgoto fail_dma_mapping;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tspin_lock_bh(&sys->spinlock);\n"
                "\t\t\trx_pkt = list_first_entry(&sys->rcycl_list,\n"
                "\t\t\t\tstruct ipa3_rx_pkt_wrapper, link);\n"
                "\t\t\tlist_del_init(&rx_pkt->link);\n"
                "\t\t\tspin_unlock_bh(&sys->spinlock);\n"
                "\t\t\tptr = skb_put(rx_pkt->data.skb, sys->rx_buff_sz);\n"
                "\t\t\trx_pkt->data.dma_addr = dma_map_single(ipa3_ctx->pdev,\n"
                "\t\t\t\tptr, sys->rx_buff_sz, DMA_FROM_DEVICE);\n"
                "\t\t\tif (dma_mapping_error(ipa3_ctx->pdev,\n"
                "\t\t\t\trx_pkt->data.dma_addr)) {\n"
                "\t\t\t\tIPAERR(\"dma_map_single failure %pK for %pK\\n\",\n"
                "\t\t\t\t\t(void *)rx_pkt->data.dma_addr, ptr);\n"
                "\t\t\t\tgoto fail_dma_mapping;\n"
                "\t\t\t}\n"
                "\t\t}\n",
                "\twhile (rx_len_cached < sys->rx_pool_sz) {\n"
                "\t\tspin_lock_bh(&sys->spinlock);\n"
                "\t\tif (!list_empty(&sys->rcycl_list)) {\n"
                "\t\t\trx_pkt = list_first_entry(&sys->rcycl_list,\n"
                "\t\t\t\tstruct ipa3_rx_pkt_wrapper, link);\n"
                "\t\t\tlist_del_init(&rx_pkt->link);\n"
                "\t\t} else {\n"
                "\t\t\trx_pkt = NULL;\n"
                "\t\t}\n"
                "\t\tspin_unlock_bh(&sys->spinlock);\n"
                "\t\tif (!rx_pkt) {\n"
                "\t\t\trx_pkt = kmem_cache_zalloc(\n"
                "\t\t\t\tipa3_ctx->rx_pkt_wrapper_cache, flag);\n"
                "\t\t\tif (!rx_pkt)\n"
                "\t\t\t\tgoto fail_kmem_cache_alloc;\n"
                "\n"
                "\t\t\tINIT_WORK(&rx_pkt->work, ipa3_wq_rx_avail);\n"
                "\t\t\trx_pkt->sys = sys;\n"
                "\n"
                "\t\t\trx_pkt->data.skb = sys->get_skb(sys->rx_buff_sz, flag);\n"
                "\t\t\tif (rx_pkt->data.skb == NULL) {\n"
                "\t\t\t\tIPAERR(\"failed to alloc skb\\n\");\n"
                "\t\t\t\tkmem_cache_free(ipa3_ctx->rx_pkt_wrapper_cache,\n"
                "\t\t\t\t\trx_pkt);\n"
                "\t\t\t\tgoto fail_kmem_cache_alloc;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tptr = skb_put(rx_pkt->data.skb, sys->rx_buff_sz);\n"
                "\t\trx_pkt->data.dma_addr = dma_map_single(ipa3_ctx->pdev,\n"
                "\t\t\tptr, sys->rx_buff_sz, DMA_FROM_DEVICE);\n"
                "\t\tif (dma_mapping_error(ipa3_ctx->pdev,\n"
                "\t\t\trx_pkt->data.dma_addr)) {\n"
                "\t\t\tIPAERR(\"dma_map_single failure %pK for %pK\\n\",\n"
                "\t\t\t\t(void *)rx_pkt->data.dma_addr, ptr);\n"
                "\t\t\trx_pkt->data.dma_addr = 0;\n"
                "\t\t\tgoto fail_dma_mapping;\n"
                "\t\t}\n",
            ),
            (
                "\tif (sys->len_partial) {\n"
                "\t\tIPADBG_LOW(\"len_partial %d\\n\", sys->len_partial);\n"
                "\t\tbuf = skb_push(skb, sys->len_partial);\n"
                "\t\tmemcpy(buf, sys->prev_skb->data, sys->len_partial);\n"
                "\t\tsys->len_partial = 0;\n"
                "\t\tsys->free_skb(sys->prev_skb);\n"
                "\t\tsys->prev_skb = NULL;\n"
                "\t\tgoto begin;\n"
                "\t}\n",
                "\tif (sys->len_partial) {\n"
                "\t\tIPADBG_LOW(\"len_partial %d\\n\", sys->len_partial);\n"
                "\t\tif (sys->prev_skb && skb_headroom(skb) >= sys->len_partial) {\n"
                "\t\t\tbuf = skb_push(skb, sys->len_partial);\n"
                "\t\t\tmemcpy(buf, sys->prev_skb->data, sys->len_partial);\n"
                "\t\t}\n"
                "\t\tsys->len_partial = 0;\n"
                "\t\tif (sys->prev_skb) {\n"
                "\t\t\tsys->free_skb(sys->prev_skb);\n"
                "\t\t\tsys->prev_skb = NULL;\n"
                "\t\t}\n"
                "\t\tgoto begin;\n"
                "\t}\n",
            ),
            (
                "\t\t\t\t\t\t/* Unexpected HW status */\n"
                "\t\t\t\t\t\tipa_assert();\n"
                "\t\t\t\t\t} else {\n"
                "\t\t\t\t\t\tskb2->truesize = skb2->len +\n"
                "\t\t\t\t\t\tsizeof(struct sk_buff) +\n"
                "\t\t\t\t\t\t(ALIGN(len +\n"
                "\t\t\t\t\t\tpkt_status_sz, 32) *\n"
                "\t\t\t\t\t\tunused / used_align);\n"
                "\t\t\t\t\t\tsys->ep->client_notify(\n"
                "\t\t\t\t\t\t\tsys->ep->priv,\n"
                "\t\t\t\t\t\t\tIPA_RECEIVE,\n"
                "\t\t\t\t\t\t\t(unsigned long)(skb2));\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tskb_pull(skb, len + pkt_status_sz);\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tIPAERR(\"fail to alloc skb\\n\");\n"
                "\t\t\t\tif (skb->len < len) {\n"
                "\t\t\t\t\tsys->prev_skb = NULL;\n"
                "\t\t\t\t\tsys->len_rem = len - skb->len +\n"
                "\t\t\t\t\t\tpkt_status_sz;\n"
                "\t\t\t\t\tsys->len_pad = pad_len_byte;\n"
                "\t\t\t\t\tskb_pull(skb, skb->len);\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\tskb_pull(skb, len + pkt_status_sz);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
                "\t\t\t\t\t\t/* Unexpected HW status */\n"
                "\t\t\t\t\t\tdev_kfree_skb_any(skb2);\n"
                "\t\t\t\t\t\tipa_assert();\n"
                "\t\t\t\t\t\tgoto out;\n"
                "\t\t\t\t\t} else {\n"
                "\t\t\t\t\t\tskb2->truesize = skb2->len +\n"
                "\t\t\t\t\t\tsizeof(struct sk_buff) +\n"
                "\t\t\t\t\t\t(used_align ? (ALIGN(len +\n"
                "\t\t\t\t\t\tpkt_status_sz, 32) *\n"
                "\t\t\t\t\t\tunused / used_align) : 0);\n"
                "\t\t\t\t\t\tsys->ep->client_notify(\n"
                "\t\t\t\t\t\t\tsys->ep->priv,\n"
                "\t\t\t\t\t\t\tIPA_RECEIVE,\n"
                "\t\t\t\t\t\t\t(unsigned long)(skb2));\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tskb_pull(skb, len + pkt_status_sz);\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tIPAERR(\"fail to alloc skb\\n\");\n"
                "\t\t\t\tif (skb->len < len + pkt_status_sz) {\n"
                "\t\t\t\t\tsys->prev_skb = NULL;\n"
                "\t\t\t\t\tsys->len_rem = len - skb->len +\n"
                "\t\t\t\t\t\tpkt_status_sz;\n"
                "\t\t\t\t\tsys->len_pad = pad_len_byte;\n"
                "\t\t\t\t\tskb_pull(skb, skb->len);\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\tskb_pull(skb, len + pkt_status_sz);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
            ),
            (
                "\tskb2 = skb_copy_expand(prev_skb, 0,\n"
                "\t\t\tlen, GFP_KERNEL);\n",
                "\tskb2 = skb_copy_expand(prev_skb, 0,\n"
                "\t\t\tlen, GFP_ATOMIC);\n",
            ),
            (
                "\t\t/* RX data */\n"
                "\t\tif (skb->len == pkt_status_sz) {\n"
                "\t\t\tIPAERR(\"Ins header in next buffer\\n\");\n"
                "\t\t\tWARN_ON(1);\n"
                "\t\t\tgoto bail;\n"
                "\t\t}\n",
                "\t\t/* RX data */\n"
                "\t\tif (skb->len < pkt_status_sz + IPA_QMAP_HEADER_LENGTH) {\n"
                "\t\t\tIPAERR(\"Ins header in next buffer (len=%u)\\n\", skb->len);\n"
                "\t\t\tWARN_ON(1);\n"
                "\t\t\tgoto bail;\n"
                "\t\t}\n",
            ),
            (
                "\t\tskb2 = skb_clone(skb, GFP_KERNEL);\n",
                "\t\tskb2 = skb_clone(skb, GFP_ATOMIC);\n",
            ),
            (
                "\t\t\t\tskb2->truesize = skb2->len +\n"
                "\t\t\t\t\tsizeof(struct sk_buff) +\n"
                "\t\t\t\t\t(ALIGN(frame_len, 32) *\n"
                "\t\t\t\t\t unused / used_align);\n",
                "\t\t\t\tskb2->truesize = skb2->len +\n"
                "\t\t\t\t\tsizeof(struct sk_buff) +\n"
                "\t\t\t\t\t(used_align ? (ALIGN(frame_len, 32) *\n"
                "\t\t\t\t\t unused / used_align) : 0);\n",
            ),
            (
                "\tif (!ep->skip_ep_cfg) {\n"
                "\t\tif (ipa3_cfg_ep(ipa_ep_idx, &sys_in->ipa_ep_cfg)) {\n"
                "\t\t\tIPAERR(\"fail to configure EP.\\n\");\n"
                "\t\t\tgoto fail_gen2;\n"
                "\t\t}\n"
                "\t\tif (ipa3_cfg_ep_status(ipa_ep_idx, &ep->status)) {\n"
                "\t\t\tIPAERR(\"fail to configure status of EP.\\n\");\n"
                "\t\t\tgoto fail_gen2;\n"
                "\t\t}\n"
                "\t\tIPADBG(\"ep configuration successful\\n\");\n"
                "\t} else {\n"
                "\t\tIPADBG(\"skipping ep configuration\\n\");\n"
                "\t}\n",
                "\tif (!ep->skip_ep_cfg) {\n"
                "\t\tif (ipa3_cfg_ep(ipa_ep_idx, &sys_in->ipa_ep_cfg)) {\n"
                "\t\t\tIPAERR(\"fail to configure EP.\\n\");\n"
                "\t\t\tresult = -EFAULT;\n"
                "\t\t\tgoto fail_gen2;\n"
                "\t\t}\n"
                "\t\tif (ipa3_cfg_ep_status(ipa_ep_idx, &ep->status)) {\n"
                "\t\t\tIPAERR(\"fail to configure status of EP.\\n\");\n"
                "\t\t\tresult = -EFAULT;\n"
                "\t\t\tgoto fail_gen2;\n"
                "\t\t}\n"
                "\t\tIPADBG(\"ep configuration successful\\n\");\n"
                "\t} else {\n"
                "\t\tIPADBG(\"skipping ep configuration\\n\");\n"
                "\t}\n",
            ),
            (
                "fail_gen2:\n"
                "fail_and_disable_clocks:\n"
                "\tIPA_ACTIVE_CLIENTS_DEC_EP(sys_in->client);\n"
                "fail_gen:\n"
                "\treturn result;\n",
                "fail_gen2:\n"
                "\tep->valid = 0;\n"
                "fail_and_disable_clocks:\n"
                "\tIPA_ACTIVE_CLIENTS_DEC_EP(sys_in->client);\n"
                "fail_gen:\n"
                "\treturn result;\n",
            ),
            (
                "\tgsi_channel_props.ring_base_vaddr =\n"
                "\t\tipa3_ring_alloc(ipa3_ctx->pdev, gsi_channel_props.ring_len,\n"
                "\t\t\t&dma_addr, mem_flag);\n"
                "\tgsi_channel_props.ring_base_addr = dma_addr;\n",
                "\tgsi_channel_props.ring_base_vaddr =\n"
                "\t\tipa3_ring_alloc(ipa3_ctx->pdev, gsi_channel_props.ring_len,\n"
                "\t\t\t&dma_addr, mem_flag);\n"
                "\tif (!gsi_channel_props.ring_base_vaddr) {\n"
                "\t\tIPAERR(\"Failed to alloc GSI chan ring.\\n\");\n"
                "\t\tresult = -ENOMEM;\n"
                "\t\tgoto fail_get_gsi_ep_info;\n"
                "\t}\n"
                "\tgsi_channel_props.ring_base_addr = dma_addr;\n",
            ),
            (
                "fail_alloc_channel:\n"
                "\tdma_free_coherent(ipa3_ctx->pdev, ep->gsi_mem_info.chan_ring_len,\n"
                "\t\t\tep->gsi_mem_info.chan_ring_base_vaddr,\n"
                "\t\t\tep->gsi_mem_info.chan_ring_base_addr);\n"
                "fail_get_gsi_ep_info:\n"
                "\tif (ep->gsi_evt_ring_hdl != ~0) {\n"
                "\t\tgsi_dealloc_evt_ring(ep->gsi_evt_ring_hdl);\n"
                "\t\tep->gsi_evt_ring_hdl = ~0;\n"
                "\t}\n",
                "fail_alloc_channel:\n"
                "\tdma_free_coherent(ipa3_ctx->pdev, ep->gsi_mem_info.chan_ring_len,\n"
                "\t\t\tep->gsi_mem_info.chan_ring_base_vaddr,\n"
                "\t\t\tep->gsi_mem_info.chan_ring_base_addr);\n"
                "\tep->gsi_mem_info.chan_ring_base_vaddr = NULL;\n"
                "fail_get_gsi_ep_info:\n"
                "\tif (ep->gsi_evt_ring_hdl != ~0 && ep->gsi_mem_info.evt_ring_base_vaddr) {\n"
                "\t\tgsi_dealloc_evt_ring(ep->gsi_evt_ring_hdl);\n"
                "\t\tep->gsi_evt_ring_hdl = ~0;\n"
                "\t}\n",
            ),
            (
                "\tif (result) {\n"
                "\t\tif (ep->gsi_mem_info.evt_ring_base_vaddr)\n"
                "\t\t\tdma_free_coherent(ipa3_ctx->pdev,\n"
                "\t\t\t\t\tep->gsi_mem_info.chan_ring_len,\n"
                "\t\t\t\t\tep->gsi_mem_info.chan_ring_base_vaddr,\n"
                "\t\t\t\t\tep->gsi_mem_info.chan_ring_base_addr);\n"
                "\t\tIPAERR(\"Destroying WAN_COAL_CONS evt_ring\");\n"
                "\t\tif (ep->gsi_evt_ring_hdl != ~0) {\n"
                "\t\t\tgsi_dealloc_evt_ring(ep->gsi_evt_ring_hdl);\n"
                "\t\t\tep->gsi_evt_ring_hdl = ~0;\n"
                "\t\t}\n"
                "\t\tIPAERR(\"Return with err: %d\\n\", result);\n"
                "\t\treturn result;\n"
                "\t}\n",
                "\tif (result) {\n"
                "\t\tep->gsi_evt_ring_hdl = ~0;\n"
                "\t\tIPAERR(\"Return with err: %d\\n\", result);\n"
                "\t\treturn result;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 7. IPA Utils (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_utils.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_utils.c",
        "/* COS17_R4_IPA_UTILS_FIX */",
        "ipa_utils.c fix 12x OOB ep[clnt_hdl] print, HOLB v4.5+ DIS & DEC_EP, FnR counter alloc/remove, tag_process double-free/OOB, SRC_RSRC_GRP_23, memset_io & NULL guards",
        [
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0) {\n"
                "\t\tIPAERR(\"bad param, clnt_hdl = %d\", clnt_hdl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes || /* COS17_R4_IPA_UTILS_FIX */\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || !seq_cfg) {\n"
                "\t\tIPAERR(\"bad param, clnt_hdl = %d\", clnt_hdl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_nat == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t\tipa3_ctx->ep[clnt_hdl].valid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_nat == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t\tipa3_ctx->ep[clnt_hdl].valid == 0 || ep_conn_track == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\tclnt_hdl,\n"
                "\t\t\tipa3_ctx->ep[clnt_hdl].valid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t\tipa3_ctx->ep[clnt_hdl].valid == 0 || ep_conn_track == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\tclnt_hdl,\n"
                "\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_status == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t\tipa3_ctx->ep[clnt_hdl].valid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_status == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || cfg == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t\tipa3_ctx->ep[clnt_hdl].valid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || cfg == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || metadata_mask == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t\tipa3_ctx->ep[clnt_hdl].valid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || metadata_mask == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_hdr == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\tclnt_hdl, ipa3_ctx->ep[clnt_hdl].valid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_hdr == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_hdr_ext == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\tclnt_hdl, ipa3_ctx->ep[clnt_hdl].valid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_hdr_ext == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_mode == NULL) {\n"
                "\t\tIPAERR(\"bad params clnt_hdl=%d , ep_valid=%d ep_mode=%pK\\n\",\n"
                "\t\t\t\tclnt_hdl, ipa3_ctx->ep[clnt_hdl].valid,\n"
                "\t\t\t\tep_mode);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_mode == NULL) {\n"
                "\t\tIPAERR(\"bad params clnt_hdl=%d , ep_valid=%d ep_mode=%pK\\n\",\n"
                "\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1,\n"
                "\t\t\t\tep_mode);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_aggr == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\tclnt_hdl, ipa3_ctx->ep[clnt_hdl].valid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_aggr == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\tclnt_hdl,\n"
                "\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_route == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\tclnt_hdl, ipa3_ctx->ep[clnt_hdl].valid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_route == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\tclnt_hdl,\n"
                "\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\t/* Follow HPG sequence to DIS_HOLB, Configure Timer, and HOLB_EN */\n"
                "\tif (ipa3_ctx->ipa_hw_type >= IPA_HW_v4_5) {\n"
                "\t\tipa3_ctx->ep[clnt_hdl].holb.en = IPA_HOLB_TMR_DIS;\n"
                "\t\tipahal_write_reg_n_fields(IPA_ENDP_INIT_HOL_BLOCK_EN_n,\n"
                "\t\t\tclnt_hdl, ep_holb);\n"
                "\t}\n",
                "\t/* Follow HPG sequence to DIS_HOLB, Configure Timer, and HOLB_EN */\n"
                "\tif (ipa3_ctx->ipa_hw_type >= IPA_HW_v4_5) {\n"
                "\t\tipa3_ctx->ep[clnt_hdl].holb.en = IPA_HOLB_TMR_DIS;\n"
                "\t\tipahal_write_reg_n_fields(IPA_ENDP_INIT_HOL_BLOCK_EN_n,\n"
                "\t\t\tclnt_hdl, &ipa3_ctx->ep[clnt_hdl].holb);\n"
                "\t}\n",
            ),
            (
                "\t\tif (res) {\n"
                "\t\t\tIPAERR(\"failed to process HOLB timer tmr=%u\\n\",\n"
                "\t\t\t\tep_holb->tmr_val);\n"
                "\t\t\tipa_assert();\n"
                "\t\t\treturn res;\n"
                "\t\t}\n",
                "\t\tif (res) {\n"
                "\t\t\tIPAERR(\"failed to process HOLB timer tmr=%u\\n\",\n"
                "\t\t\t\tep_holb->tmr_val);\n"
                "\t\t\tipa_assert();\n"
                "\t\t\tIPA_ACTIVE_CLIENTS_DEC_EP(ipa3_get_client_mapping(clnt_hdl));\n"
                "\t\t\treturn res;\n"
                "\t\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_deaggr == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\tclnt_hdl, ipa3_ctx->ep[clnt_hdl].valid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t    ipa3_ctx->ep[clnt_hdl].valid == 0 || ep_deaggr == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t\tipa3_ctx->ep[clnt_hdl].valid == 0 || ep_md == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\t\tclnt_hdl, ipa3_ctx->ep[clnt_hdl].valid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t\tipa3_ctx->ep[clnt_hdl].valid == 0 || ep_md == NULL) {\n"
                "\t\tIPAERR(\"bad parm, clnt_hdl = %d , ep_valid = %d\\n\",\n"
                "\t\t\t\t\tclnt_hdl,\n"
                "\t\t\t\t\t(clnt_hdl < ipa3_ctx->ipa_num_pipes) ?\n"
                "\t\t\t\t\tipa3_ctx->ep[clnt_hdl].valid : -1);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (param_in->client  >= IPA_CLIENT_MAX) {\n",
                "\tif (!param_in || param_in->client >= IPA_CLIENT_MAX) {\n",
            ),
            (
                "int ipa3_alloc_counter_id(struct ipa_ioc_flt_rt_counter_alloc *header)\n"
                "{\n"
                "\tint i, unused_cnt, unused_max, unused_start_id;\n"
                "\tstruct ipa_ioc_flt_rt_counter_alloc *counter;\n"
                "\tcounter = kmem_cache_zalloc(ipa3_ctx->fnr_stats_cache, GFP_KERNEL);\n",
                "int ipa3_alloc_counter_id(struct ipa_ioc_flt_rt_counter_alloc *header)\n"
                "{\n"
                "\tint i, unused_cnt, unused_max, unused_start_id;\n"
                "\tstruct ipa_ioc_flt_rt_counter_alloc *counter;\n"
                "\tbool hw_marked = false, sw_marked = false;\n"
                "\n"
                "\tif (!header)\n"
                "\t\treturn -EINVAL;\n"
                "\tcounter = kmem_cache_zalloc(ipa3_ctx->fnr_stats_cache, GFP_KERNEL);\n",
            ),
            (
                "\t\telse {\n"
                "\t\t\t/* tracking max unused block in case allow less */\n"
                "\t\t\tif (unused_cnt > unused_max) {\n"
                "\t\t\t\tunused_start_id = i - unused_cnt + 2;\n"
                "\t\t\t\tunused_max = unused_cnt;\n"
                "\t\t\t}\n"
                "\t\t\tunused_cnt = 0;\n"
                "\t\t}\n"
                "\t\t/* find it, break and use this 1st possible block */\n"
                "\t\tif (unused_cnt == counter->hw_counter.num_counters) {\n"
                "\t\t\tcounter->hw_counter.start_id = i - unused_cnt + 2;\n"
                "\t\t\tcounter->hw_counter.end_id = i + 1;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (counter->hw_counter.start_id == 0) {\n",
                "\t\telse {\n"
                "\t\t\t/* tracking max unused block in case allow less */\n"
                "\t\t\tif (unused_cnt > unused_max) {\n"
                "\t\t\t\tunused_start_id = i - unused_cnt + 1;\n"
                "\t\t\t\tunused_max = unused_cnt;\n"
                "\t\t\t}\n"
                "\t\t\tunused_cnt = 0;\n"
                "\t\t}\n"
                "\t\t/* find it, break and use this 1st possible block */\n"
                "\t\tif (unused_cnt == counter->hw_counter.num_counters) {\n"
                "\t\t\tcounter->hw_counter.start_id = i - unused_cnt + 2;\n"
                "\t\t\tcounter->hw_counter.end_id = i + 1;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (counter->hw_counter.start_id == 0) {\n"
                "\t\tif (unused_cnt > unused_max) {\n"
                "\t\t\tunused_start_id = i - unused_cnt + 1;\n"
                "\t\t\tunused_max = unused_cnt;\n"
                "\t\t}\n",
            ),
            (
                "\t\telse {\n"
                "\t\t\t/* tracking max unused block in case allow less */\n"
                "\t\t\tif (unused_cnt > unused_max) {\n"
                "\t\t\t\tunused_start_id = i - unused_cnt +\n"
                "\t\t\t\t\t2 + IPA_FLT_RT_HW_COUNTER;\n"
                "\t\t\t\tunused_max = unused_cnt;\n"
                "\t\t\t}\n"
                "\t\t\tunused_cnt = 0;\n"
                "\t\t}\n"
                "\t\t/* find it, break and use this 1st possible block */\n"
                "\t\tif (unused_cnt == counter->sw_counter.num_counters) {\n"
                "\t\t\tcounter->sw_counter.start_id = i - unused_cnt +\n"
                "\t\t\t\t2 + IPA_FLT_RT_HW_COUNTER;\n"
                "\t\t\tcounter->sw_counter.end_id =\n"
                "\t\t\t\ti + 1 + IPA_FLT_RT_HW_COUNTER;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (counter->sw_counter.start_id == 0) {\n",
                "\t\telse {\n"
                "\t\t\t/* tracking max unused block in case allow less */\n"
                "\t\t\tif (unused_cnt > unused_max) {\n"
                "\t\t\t\tunused_start_id = i - unused_cnt +\n"
                "\t\t\t\t\t1 + IPA_FLT_RT_HW_COUNTER;\n"
                "\t\t\t\tunused_max = unused_cnt;\n"
                "\t\t\t}\n"
                "\t\t\tunused_cnt = 0;\n"
                "\t\t}\n"
                "\t\t/* find it, break and use this 1st possible block */\n"
                "\t\tif (unused_cnt == counter->sw_counter.num_counters) {\n"
                "\t\t\tcounter->sw_counter.start_id = i - unused_cnt +\n"
                "\t\t\t\t2 + IPA_FLT_RT_HW_COUNTER;\n"
                "\t\t\tcounter->sw_counter.end_id =\n"
                "\t\t\t\ti + 1 + IPA_FLT_RT_HW_COUNTER;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (counter->sw_counter.start_id == 0) {\n"
                "\t\tif (unused_cnt > unused_max) {\n"
                "\t\t\tunused_start_id = i - unused_cnt + 1 + IPA_FLT_RT_HW_COUNTER;\n"
                "\t\t\tunused_max = unused_cnt;\n"
                "\t\t}\n",
            ),
            (
                "\tif (unused_start_id < 1 ||\n"
                "\t\tunused_start_id > IPA_FLT_RT_HW_COUNTER) {\n"
                "\t\tIPAERR_RL(\"unexpected hw_counter start id %d\\n\",\n"
                "\t\t\t   unused_start_id);\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tfor (i = 0; i < counter->hw_counter.num_counters; i++)\n"
                "\t\tipa3_ctx->flt_rt_counters.used_hw[unused_start_id + i - 1]\n"
                "\t\t\t= true;\n"
                "mark_sw_cnt:\n",
                "\tif (unused_start_id < 1 ||\n"
                "\t\tunused_start_id > IPA_FLT_RT_HW_COUNTER ||\n"
                "\t\tcounter->hw_counter.num_counters >\n"
                "\t\t\tIPA_FLT_RT_HW_COUNTER - (unused_start_id - 1)) {\n"
                "\t\tIPAERR_RL(\"unexpected hw_counter start id %d\\n\",\n"
                "\t\t\t   unused_start_id);\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tfor (i = 0; i < counter->hw_counter.num_counters; i++)\n"
                "\t\tipa3_ctx->flt_rt_counters.used_hw[unused_start_id + i - 1]\n"
                "\t\t\t= true;\n"
                "\thw_marked = true;\n"
                "mark_sw_cnt:\n",
            ),
            (
                "\tif (unused_start_id < 1 ||\n"
                "\t\tunused_start_id > IPA_FLT_RT_SW_COUNTER) {\n"
                "\t\tIPAERR_RL(\"unexpected sw_counter start id %d\\n\",\n"
                "\t\t\t   unused_start_id);\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tfor (i = 0; i < counter->sw_counter.num_counters; i++)\n"
                "\t\tipa3_ctx->flt_rt_counters.used_sw[unused_start_id + i - 1]\n"
                "\t\t\t= true;\n"
                "done:\n"
                "\t/* get a handle from idr for dealloc */\n"
                "\tcounter->hdl = __ipa3_alloc_counter_hdl(counter);\n"
                "\tmemcpy(header, counter, sizeof(struct ipa_ioc_flt_rt_counter_alloc));\n"
                "\tspin_unlock(&ipa3_ctx->flt_rt_counters.hdl_lock);\n"
                "\tidr_preload_end();\n"
                "\treturn 0;\n"
                "\n"
                "err:\n"
                "\tcounter->hdl = -1;\n",
                "\tif (unused_start_id < 1 ||\n"
                "\t\tunused_start_id > IPA_FLT_RT_SW_COUNTER ||\n"
                "\t\tcounter->sw_counter.num_counters >\n"
                "\t\t\tIPA_FLT_RT_SW_COUNTER - (unused_start_id - 1)) {\n"
                "\t\tIPAERR_RL(\"unexpected sw_counter start id %d\\n\",\n"
                "\t\t\t   unused_start_id);\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tfor (i = 0; i < counter->sw_counter.num_counters; i++)\n"
                "\t\tipa3_ctx->flt_rt_counters.used_sw[unused_start_id + i - 1]\n"
                "\t\t\t= true;\n"
                "\tsw_marked = true;\n"
                "done:\n"
                "\t/* get a handle from idr for dealloc */\n"
                "\tcounter->hdl = __ipa3_alloc_counter_hdl(counter);\n"
                "\tif (counter->hdl < 0)\n"
                "\t\tgoto err;\n"
                "\tmemcpy(header, counter, sizeof(struct ipa_ioc_flt_rt_counter_alloc));\n"
                "\tspin_unlock(&ipa3_ctx->flt_rt_counters.hdl_lock);\n"
                "\tidr_preload_end();\n"
                "\treturn 0;\n"
                "\n"
                "err:\n"
                "\tif (hw_marked && counter->hw_counter.start_id >= 1) {\n"
                "\t\tfor (i = 0; i < counter->hw_counter.num_counters; i++)\n"
                "\t\t\tipa3_ctx->flt_rt_counters.used_hw[\n"
                "\t\t\t\tcounter->hw_counter.start_id + i - 1] = false;\n"
                "\t}\n"
                "\tif (sw_marked &&\n"
                "\t    counter->sw_counter.start_id > IPA_FLT_RT_HW_COUNTER) {\n"
                "\t\tfor (i = 0; i < counter->sw_counter.num_counters; i++)\n"
                "\t\t\tipa3_ctx->flt_rt_counters.used_sw[\n"
                "\t\t\t\tcounter->sw_counter.start_id -\n"
                "\t\t\t\tIPA_FLT_RT_HW_COUNTER + i - 1] = false;\n"
                "\t}\n"
                "\tcounter->hdl = -1;\n",
            ),
            (
                "\t/* remove counters belong to this hdl, set used back to 0 */\n"
                "\toffset = counter->hw_counter.start_id - 1;\n"
                "\tif (offset >= 0 && (offset + counter->hw_counter.num_counters)\n"
                "\t\t< IPA_FLT_RT_HW_COUNTER) {\n"
                "\t\tmemset(&ipa3_ctx->flt_rt_counters.used_hw[offset],\n"
                "\t\t\t   0, counter->hw_counter.num_counters * sizeof(bool));\n"
                "\t} else {\n"
                "\t\tIPAERR_RL(\"unexpected hdl %d\\n\", hdl);\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\toffset = counter->sw_counter.start_id - 1 - IPA_FLT_RT_HW_COUNTER;\n"
                "\tif (offset >= 0 && (offset + counter->sw_counter.num_counters)\n"
                "\t\t< IPA_FLT_RT_SW_COUNTER) {\n"
                "\t\tmemset(&ipa3_ctx->flt_rt_counters.used_sw[offset],\n"
                "\t\t   0, counter->sw_counter.num_counters * sizeof(bool));\n"
                "\t} else {\n"
                "\t\tIPAERR_RL(\"unexpected hdl %d\\n\", hdl);\n"
                "\t\tgoto err;\n"
                "\t}\n",
                "\t/* remove counters belong to this hdl, set used back to 0 */\n"
                "\tif (counter->hw_counter.num_counters > 0) {\n"
                "\t\toffset = counter->hw_counter.start_id - 1;\n"
                "\t\tif (offset >= 0 && (offset + counter->hw_counter.num_counters)\n"
                "\t\t\t<= IPA_FLT_RT_HW_COUNTER) {\n"
                "\t\t\tmemset(&ipa3_ctx->flt_rt_counters.used_hw[offset],\n"
                "\t\t\t\t0, counter->hw_counter.num_counters * sizeof(bool));\n"
                "\t\t} else {\n"
                "\t\t\tIPAERR_RL(\"unexpected hdl %d\\n\", hdl);\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (counter->sw_counter.num_counters > 0) {\n"
                "\t\toffset = counter->sw_counter.start_id - 1 - IPA_FLT_RT_HW_COUNTER;\n"
                "\t\tif (offset >= 0 && (offset + counter->sw_counter.num_counters)\n"
                "\t\t\t<= IPA_FLT_RT_SW_COUNTER) {\n"
                "\t\t\tmemset(&ipa3_ctx->flt_rt_counters.used_sw[offset],\n"
                "\t\t\t\t0, counter->sw_counter.num_counters * sizeof(bool));\n"
                "\t\t} else {\n"
                "\t\t\tIPAERR_RL(\"unexpected hdl %d\\n\", hdl);\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (IPA_TAG_MAX_DESC - descs_num < req_num_tag_desc) {\n",
                "\tif (descs_num > IPA_TAG_MAX_DESC - req_num_tag_desc) {\n",
            ),
            (
                "\t\tIPAERR(\"failed to send TAG packets %d\\n\", res);\n"
                "\t\tres = -ENOMEM;\n"
                "\t\tgoto fail_free_skb;\n",
                "\t\tIPAERR(\"failed to send TAG packets %d\\n\", res);\n"
                "\t\tres = -ENOMEM;\n"
                "\t\tgoto fail_free_comp;\n",
            ),
            (
                "\tfor (i = descs_num;\n"
                "\t\ti < min(req_num_tag_desc, desc_idx); i++)\n",
                "\tfor (i = descs_num;\n"
                "\t\ti < min(descs_num + req_num_tag_desc, desc_idx); i++)\n",
            ),
            (
                "\t\tif (desc_idx + 1 > desc_size) {\n"
                "\t\t\tIPAERR(\"Internal error - no descriptors\\n\");\n"
                "\t\t\tres = -EFAULT;\n"
                "\t\t\tgoto fail_no_desc;\n"
                "\t\t}\n",
                "\t\tif (desc_idx + 1 > desc_size) {\n"
                "\t\t\tIPAERR(\"Internal error - no descriptors\\n\");\n"
                "\t\t\tres = -EFAULT;\n"
                "\t\t\tgoto fail_alloc_reg_write_agg_close;\n"
                "\t\t}\n",
            ),
            (
                "fail_alloc_reg_write_agg_close:\n"
                "\tfor (i = 0; i < desc_idx; ++i)\n"
                "\t\tif (desc[desc_idx].callback)\n"
                "\t\t\tdesc[desc_idx].callback(desc[desc_idx].user1,\n"
                "\t\t\t\tdesc[desc_idx].user2);\n"
                "fail_no_desc:\n"
                "\treturn res;\n",
                "fail_alloc_reg_write_agg_close:\n"
                "\tfor (i = 0; i < desc_idx; ++i)\n"
                "\t\tif (desc[i].callback)\n"
                "\t\t\tdesc[i].callback(desc[i].user1, desc[i].user2);\n"
                "\treturn res;\n",
            ),
            (
                "bool ipa3_is_client_handle_valid(u32 clnt_hdl)\n"
                "{\n"
                "\tif (clnt_hdl >= 0 && clnt_hdl < ipa3_ctx->ipa_num_pipes)\n"
                "\t\treturn true;\n"
                "\treturn false;\n"
                "}\n",
                "bool ipa3_is_client_handle_valid(u32 clnt_hdl)\n"
                "{\n"
                "\tif (ipa3_ctx && clnt_hdl < ipa3_ctx->ipa_num_pipes)\n"
                "\t\treturn true;\n"
                "\treturn false;\n"
                "}\n",
            ),
            (
                "void ipa3_get_holb(int ep_idx, struct ipa_ep_cfg_holb *holb)\n"
                "{\n"
                "\t*holb = ipa3_ctx->ep[ep_idx].holb;\n"
                "}\n",
                "void ipa3_get_holb(int ep_idx, struct ipa_ep_cfg_holb *holb)\n"
                "{\n"
                "\tif (!ipa3_ctx || !holb || ep_idx < 0 ||\n"
                "\t    ep_idx >= ipa3_ctx->ipa_num_pipes)\n"
                "\t\treturn;\n"
                "\t*holb = ipa3_ctx->ep[ep_idx].holb;\n"
                "}\n",
            ),
            (
                "\t\t\tcase IPA_v4_9_GROUP_UC_RX:\n"
                "\t\t\t\tipahal_write_reg_n_fields(\n"
                "\t\t\t\t\tIPA_DST_RSRC_GRP_23_RSRC_TYPE_n,\n"
                "\t\t\t\t\tn, val);\n"
                "\t\t\t\tbreak;\n",
                "\t\t\tcase IPA_v4_9_GROUP_UC_RX:\n"
                "\t\t\t\tipahal_write_reg_n_fields(\n"
                "\t\t\t\t\tIPA_SRC_RSRC_GRP_23_RSRC_TYPE_n,\n"
                "\t\t\t\t\tn, val);\n"
                "\t\t\t\tbreak;\n",
            ),
            (
                "int ipa3_stop_gsi_channel(u32 clnt_hdl)\n"
                "{\n"
                "\tint res;\n"
                "\n"
                "\tIPA_ACTIVE_CLIENTS_INC_EP(ipa3_get_client_mapping(clnt_hdl));\n",
                "int ipa3_stop_gsi_channel(u32 clnt_hdl)\n"
                "{\n"
                "\tint res;\n"
                "\n"
                "\tif (!ipa3_ctx || clnt_hdl >= ipa3_ctx->ipa_num_pipes)\n"
                "\t\treturn -EINVAL;\n"
                "\tIPA_ACTIVE_CLIENTS_INC_EP(ipa3_get_client_mapping(clnt_hdl));\n",
            ),
            (
                "\tif (ep_idx == IPA_EP_NOT_ALLOCATED || (!ipa3_ctx->ep[ep_idx].valid))\n"
                "\t\treturn;\n"
                "\n"
                "\tipa3_init_imm_cmd_desc(&desc, ipa3_ctx->coal_cmd_pyld);\n",
                "\tif (ep_idx == IPA_EP_NOT_ALLOCATED || (!ipa3_ctx->ep[ep_idx].valid) ||\n"
                "\t    !ipa3_ctx->coal_cmd_pyld)\n"
                "\t\treturn;\n"
                "\n"
                "\tipa3_init_imm_cmd_desc(&desc, ipa3_ctx->coal_cmd_pyld);\n",
            ),
            (
                "void ipa3_free_coal_close_frame(void)\n"
                "{\n"
                "\tif (ipa3_ctx->coal_cmd_pyld)\n"
                "\t\tipahal_destroy_imm_cmd(ipa3_ctx->coal_cmd_pyld);\n"
                "}\n",
                "void ipa3_free_coal_close_frame(void)\n"
                "{\n"
                "\tif (ipa3_ctx->coal_cmd_pyld) {\n"
                "\t\tipahal_destroy_imm_cmd(ipa3_ctx->coal_cmd_pyld);\n"
                "\t\tipa3_ctx->coal_cmd_pyld = NULL;\n"
                "\t}\n"
                "}\n",
            ),
            (
                "int ipa3_inject_dma_task_for_gsi(void)\n"
                "{\n"
                "\tstruct ipa3_desc desc;\n"
                "\n"
                "\tipa3_init_imm_cmd_desc(&desc, ipa3_ctx->dma_task_info.cmd_pyld);\n",
                "int ipa3_inject_dma_task_for_gsi(void)\n"
                "{\n"
                "\tstruct ipa3_desc desc;\n"
                "\n"
                "\tif (!ipa3_ctx || !ipa3_ctx->dma_task_info.cmd_pyld)\n"
                "\t\treturn -EFAULT;\n"
                "\tipa3_init_imm_cmd_desc(&desc, ipa3_ctx->dma_task_info.cmd_pyld);\n",
            ),
            (
                "\t/* Set the entire region to 0s */\n"
                "\tmemset(fw_mem_base, 0, phdr->p_memsz);\n",
                "\t/* Set the entire region to 0s */\n"
                "\tmemset_io(fw_mem_base, 0, phdr->p_memsz);\n",
            ),
            (
                "\tif (ipa3_ctx->fnr_info.valid) {\n",
                "\tif (!ipa3_ctx || !fnr_info)\n"
                "\t\treturn false;\n"
                "\tif (ipa3_ctx->fnr_info.valid) {\n",
            ),
            (
                "void ipa3_get_gsi_stats(int prot_id,\n"
                "\tstruct ipa_uc_dbg_ring_stats *stats)\n"
                "{\n"
                "\tswitch (prot_id) {\n",
                "void ipa3_get_gsi_stats(int prot_id,\n"
                "\tstruct ipa_uc_dbg_ring_stats *stats)\n"
                "{\n"
                "\tif (!ipa3_ctx || !stats)\n"
                "\t\treturn;\n"
                "\tswitch (prot_id) {\n",
            ),
        ],
    )

    # =========================================================================
    # 8. IPA Flt (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_flt.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_flt.c",
        "/* COS17_R4_IPA_FLT_FIX */",
        "ipa_flt.c fix local tbl double-free goto, dangling *desc, v2 NULL rules, dflt_flt OOB & read_tbl NULL/rc",
        [
            (
                "\t\t\t/* update the hdr at the right index */\n"
                "\t\t\tif (ipahal_fltrt_write_addr_to_hdr(offset, hdr,\n"
                "\t\t\t\thdr_idx, true)) {\n"
                "\t\t\t\tIPAERR(\"fail to wrt lcl tbl ofst to hdr\\n\");\n"
                "\t\t\t\tgoto hdr_update_fail;\n"
                "\t\t\t}\n",
                "\t\t\t/* update the hdr at the right index */ /* COS17_R4_IPA_FLT_FIX */\n"
                "\t\t\tif (ipahal_fltrt_write_addr_to_hdr(offset, hdr,\n"
                "\t\t\t\thdr_idx, true)) {\n"
                "\t\t\t\tIPAERR(\"fail to wrt lcl tbl ofst to hdr\\n\");\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\t}\n",
            ),
            (
                "fail_cmd_alloc:\n"
                "\tkfree(*desc);\n"
                "fail_desc_alloc:\n",
                "fail_cmd_alloc:\n"
                "\tkfree(*desc);\n"
                "\t*desc = NULL;\n"
                "fail_desc_alloc:\n",
            ),
            (
                "int ipa3_add_flt_rule_usr_v2(struct ipa_ioc_add_flt_rule_v2\n"
                "\t*rules, bool user_only)\n"
                "{\n"
                "\tint i;\n"
                "\tint result;\n"
                "\n"
                "\tif (rules == NULL || rules->num_rules == 0 ||\n"
                "\t\t\trules->ip >= IPA_IP_MAX) {\n",
                "int ipa3_add_flt_rule_usr_v2(struct ipa_ioc_add_flt_rule_v2\n"
                "\t*rules, bool user_only)\n"
                "{\n"
                "\tint i;\n"
                "\tint result;\n"
                "\n"
                "\tif (rules == NULL || rules->num_rules == 0 ||\n"
                "\t\t\t!rules->rules || rules->ip >= IPA_IP_MAX) {\n",
            ),
            (
                "int ipa3_add_flt_rule_after_v2(struct ipa_ioc_add_flt_rule_after_v2\n"
                "\t*rules)\n"
                "{\n"
                "\tint i;\n"
                "\tint result;\n"
                "\tstruct ipa3_flt_tbl *tbl;\n"
                "\tint ipa_ep_idx;\n"
                "\tstruct ipa3_flt_entry *entry;\n"
                "\n"
                "\tif (rules == NULL || rules->num_rules == 0 ||\n"
                "\t\t\trules->ip >= IPA_IP_MAX) {\n",
                "int ipa3_add_flt_rule_after_v2(struct ipa_ioc_add_flt_rule_after_v2\n"
                "\t*rules)\n"
                "{\n"
                "\tint i;\n"
                "\tint result;\n"
                "\tstruct ipa3_flt_tbl *tbl;\n"
                "\tint ipa_ep_idx;\n"
                "\tstruct ipa3_flt_entry *entry;\n"
                "\n"
                "\tif (rules == NULL || rules->num_rules == 0 ||\n"
                "\t\t\t!rules->rules || rules->ip >= IPA_IP_MAX) {\n",
            ),
            (
                "int ipa3_mdfy_flt_rule_v2(struct ipa_ioc_mdfy_flt_rule_v2 *hdls)\n"
                "{\n"
                "\tint i;\n"
                "\tint result;\n"
                "\n"
                "\tif (hdls == NULL || hdls->num_rules == 0 || hdls->ip >= IPA_IP_MAX) {\n",
                "int ipa3_mdfy_flt_rule_v2(struct ipa_ioc_mdfy_flt_rule_v2 *hdls)\n"
                "{\n"
                "\tint i;\n"
                "\tint result;\n"
                "\n"
                "\tif (hdls == NULL || hdls->num_rules == 0 ||\n"
                "\t    !hdls->rules || hdls->ip >= IPA_IP_MAX) {\n",
            ),
            (
                "void ipa3_delete_dflt_flt_rules(u32 ipa_ep_idx)\n"
                "{\n"
                "\tstruct ipa3_ep_context *ep = &ipa3_ctx->ep[ipa_ep_idx];\n"
                "\tstruct ipa3_flt_tbl *tbl;\n",
                "void ipa3_delete_dflt_flt_rules(u32 ipa_ep_idx)\n"
                "{\n"
                "\tstruct ipa3_ep_context *ep;\n"
                "\tstruct ipa3_flt_tbl *tbl;\n"
                "\n"
                "\tif (ipa_ep_idx >= IPA3_MAX_NUM_PIPES)\n"
                "\t\treturn;\n"
                "\tep = &ipa3_ctx->ep[ipa_ep_idx];\n",
            ),
            (
                "\tif (hashable && ipa3_ctx->ipa_fltrt_not_hashable) {\n"
                "\t\tIPAERR_RL(\"Reading hashable rules not supported\\n\");\n"
                "\t\t*num_entry = 0;\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (!entry || !num_entry) {\n"
                "\t\tIPAERR_RL(\"Invalid entry or num_entry\\n\");\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\n"
                "\tif (hashable && ipa3_ctx->ipa_fltrt_not_hashable) {\n"
                "\t\tIPAERR_RL(\"Reading hashable rules not supported\\n\");\n"
                "\t\t*num_entry = 0;\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\t*num_entry = rule_idx;\n"
                "bail:\n"
                "\tiounmap(ipa_sram_mmio);\n"
                "\treturn 0;\n",
                "\t*num_entry = rule_idx;\n"
                "bail:\n"
                "\tiounmap(ipa_sram_mmio);\n"
                "\treturn res;\n",
            ),
        ],
    )

    # =========================================================================
    # 9. IPA HW Stats (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_hw_stats.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_hw_stats.c",
        "/* COS17_R4_IPA_HW_STATS_FIX */",
        "ipa_hw_stats.c fix 5x DMA OOM rc=0, quota coal IC leak, NULL out, debugfs drop rc & shift UB",
        [
            (
                "\tif (!mem.base) {\n"
                "\t\tIPAERR(\"fail to alloc DMA memory\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tif (!mem.base) { /* COS17_R4_IPA_HW_STATS_FIX */\n"
                "\t\tIPAERR(\"fail to alloc DMA memory\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\tIPAERR(\"failed to construct dma_shared_mem imm cmd\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto free_dma_mem;\n"
                "\t}\n",
                "\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\tIPAERR(\"failed to construct dma_shared_mem imm cmd\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto destroy_imm;\n"
                "\t}\n",
            ),
            (
                "\tget_offset.init = ipa3_ctx->hw_stats.teth.init;\n"
                "\tret = ipahal_stats_get_offset(IPAHAL_HW_STATS_TETHERING, &get_offset,\n"
                "\t\t&offset);\n"
                "\tif (ret) {\n"
                "\t\tIPAERR(\"failed to get offset from hal %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tIPADBG_LOW(\"offset = %d size = %d\\n\", offset.offset, offset.size);\n"
                "\n"
                "\tif (offset.size == 0)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmem.size = offset.size;\n"
                "\tmem.base = dma_alloc_coherent(ipa3_ctx->pdev,\n"
                "\t\tmem.size,\n"
                "\t\t&mem.phys_base,\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!mem.base) {\n"
                "\t\tIPAERR(\"fail to alloc DMA memory\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tget_offset.init = ipa3_ctx->hw_stats.teth.init;\n"
                "\tret = ipahal_stats_get_offset(IPAHAL_HW_STATS_TETHERING, &get_offset,\n"
                "\t\t&offset);\n"
                "\tif (ret) {\n"
                "\t\tIPAERR(\"failed to get offset from hal %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tIPADBG_LOW(\"offset = %d size = %d\\n\", offset.offset, offset.size);\n"
                "\n"
                "\tif (offset.size == 0)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmem.size = offset.size;\n"
                "\tmem.base = dma_alloc_coherent(ipa3_ctx->pdev,\n"
                "\t\tmem.size,\n"
                "\t\t&mem.phys_base,\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!mem.base) {\n"
                "\t\tIPAERR(\"fail to alloc DMA memory\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "int ipa_query_teth_stats(enum ipa_client_type prod,\n"
                "\tstruct ipa_quota_stats_all *out, bool reset)\n"
                "{\n"
                "\tif (!IPA_CLIENT_IS_PROD(prod) || ipa3_get_ep_mapping(prod) == -1) {\n",
                "int ipa_query_teth_stats(enum ipa_client_type prod,\n"
                "\tstruct ipa_quota_stats_all *out, bool reset)\n"
                "{\n"
                "\tif (!out || !IPA_CLIENT_IS_PROD(prod) || ipa3_get_ep_mapping(prod) == -1) {\n",
            ),
            (
                "\tif (!mem.base) {\n"
                "\t\tIPAERR(\"fail to alloc DMA memory\\n\");\n"
                "\t\tgoto free_offset;\n"
                "\t}\n"
                "\n"
                "\t/* IC to close the coal frame before HPS Clear if coal is enabled */\n",
                "\tif (!mem.base) {\n"
                "\t\tIPAERR(\"fail to alloc DMA memory\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto free_offset;\n"
                "\t}\n"
                "\n"
                "\t/* IC to close the coal frame before HPS Clear if coal is enabled */\n",
            ),
            (
                "\tif (!mem.base) {\n"
                "\t\tIPAERR(\"fail to alloc DMA memory\\n\");\n"
                "\t\tgoto free_offset;\n"
                "\t}\n"
                "\tipahal_set_flt_rt_sw_stats(mem.base, stats);\n",
                "\tif (!mem.base) {\n"
                "\t\tIPAERR(\"fail to alloc DMA memory\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto free_offset;\n"
                "\t}\n"
                "\tipahal_set_flt_rt_sw_stats(mem.base, stats);\n",
            ),
            (
                "\tret = count;\n"
                "bail:\n"
                "\tmutex_unlock(&ipa3_ctx->lock);\n"
                "\treturn count;\n"
                "}\n"
                "\n"
                "static ssize_t ipa_debugfs_print_drop_stats",
                "\tret = count;\n"
                "bail:\n"
                "\tmutex_unlock(&ipa3_ctx->lock);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static ssize_t ipa_debugfs_print_drop_stats",
            ),
            (
                "\t\tif (dbg_buff[i] == seprator) {\n"
                "\t\t\tif (pipe_num < ipa3_ctx->ipa_num_pipes\n"
                "\t\t\t\t&& ipa3_get_client_by_pipe(pipe_num) <\n"
                "\t\t\t\tIPA_CLIENT_MAX) {\n"
                "\t\t\t\tIPADBG(\"pipe number %u\\n\", pipe_num);\n"
                "\t\t\t\tif (enable_pipe)\n"
                "\t\t\t\t\tpipe_bitmask = pipe_bitmask |\n"
                "\t\t\t\t\t\t\t(1 << pipe_num);\n"
                "\t\t\t\telse\n"
                "\t\t\t\t\tpipe_bitmask = pipe_bitmask &\n"
                "\t\t\t\t\t\t\t(~(1 << pipe_num));\n"
                "\t\t\t}\n"
                "\t\t\tpipe_num = 0;\n"
                "\t\t\tis_pipe = false;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (is_pipe && pipe_num < ipa3_ctx->ipa_num_pipes &&\n"
                "\t\tipa3_get_client_by_pipe(pipe_num) < IPA_CLIENT_MAX) {\n"
                "\t\tIPADBG(\"pipe number %u\\n\", pipe_num);\n"
                "\t\tif (enable_pipe)\n"
                "\t\t\tpipe_bitmask = pipe_bitmask | (1 << pipe_num);\n"
                "\t\telse\n"
                "\t\t\tpipe_bitmask = pipe_bitmask & (~(1 << pipe_num));\n",
                "\t\tif (dbg_buff[i] == seprator) {\n"
                "\t\t\tif (pipe_num < ipa3_ctx->ipa_num_pipes && pipe_num < 32\n"
                "\t\t\t\t&& ipa3_get_client_by_pipe(pipe_num) <\n"
                "\t\t\t\tIPA_CLIENT_MAX) {\n"
                "\t\t\t\tIPADBG(\"pipe number %u\\n\", pipe_num);\n"
                "\t\t\t\tif (enable_pipe)\n"
                "\t\t\t\t\tpipe_bitmask = pipe_bitmask |\n"
                "\t\t\t\t\t\t\t(1U << pipe_num);\n"
                "\t\t\t\telse\n"
                "\t\t\t\t\tpipe_bitmask = pipe_bitmask &\n"
                "\t\t\t\t\t\t\t(~(1U << pipe_num));\n"
                "\t\t\t}\n"
                "\t\t\tpipe_num = 0;\n"
                "\t\t\tis_pipe = false;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (is_pipe && pipe_num < ipa3_ctx->ipa_num_pipes && pipe_num < 32 &&\n"
                "\t\tipa3_get_client_by_pipe(pipe_num) < IPA_CLIENT_MAX) {\n"
                "\t\tIPADBG(\"pipe number %u\\n\", pipe_num);\n"
                "\t\tif (enable_pipe)\n"
                "\t\t\tpipe_bitmask = pipe_bitmask | (1U << pipe_num);\n"
                "\t\telse\n"
                "\t\t\tpipe_bitmask = pipe_bitmask & (~(1U << pipe_num));\n",
            ),
        ],
    )

    # Second DMA OOM in ipa_hw_stats.c (ipa_get_drop_stats at L1731 — identical pattern to L827 so needs second call with unique context)
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_hw_stats.c",
        "/* COS17_R4_IPA_HW_STATS_DROP_OOM_FIX */",
        "ipa_hw_stats.c fix ipa_get_drop_stats DMA OOM rc=0",
        [
            (
                "\tget_offset.init = ipa3_ctx->hw_stats.drop.init;\n"
                "\tret = ipahal_stats_get_offset(IPAHAL_HW_STATS_DROP, &get_offset,\n"
                "\t\t&offset);\n"
                "\tif (ret) {\n"
                "\t\tIPAERR(\"failed to get offset from hal %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tIPADBG_LOW(\"offset = %d size = %d\\n\", offset.offset, offset.size);\n"
                "\n"
                "\tif (offset.size == 0)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmem.size = offset.size;\n"
                "\tmem.base = dma_alloc_coherent(ipa3_ctx->pdev,\n"
                "\t\tmem.size,\n"
                "\t\t&mem.phys_base,\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!mem.base) {\n"
                "\t\tIPAERR(\"fail to alloc DMA memory\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tget_offset.init = ipa3_ctx->hw_stats.drop.init;\n"
                "\tret = ipahal_stats_get_offset(IPAHAL_HW_STATS_DROP, &get_offset,\n"
                "\t\t&offset);\n"
                "\tif (ret) {\n"
                "\t\tIPAERR(\"failed to get offset from hal %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tIPADBG_LOW(\"offset = %d size = %d\\n\", offset.offset, offset.size);\n"
                "\n"
                "\tif (offset.size == 0)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmem.size = offset.size;\n"
                "\tmem.base = dma_alloc_coherent(ipa3_ctx->pdev,\n"
                "\t\tmem.size,\n"
                "\t\t&mem.phys_base,\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!mem.base) { /* COS17_R4_IPA_HW_STATS_DROP_OOM_FIX */\n"
                "\t\tIPAERR(\"fail to alloc DMA memory\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 10. IPA MHI (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_mhi.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_mhi.c",
        "/* COS17_R4_IPA_MHI_FIX */",
        "ipa_mhi.c fix bool -EINVAL return, cached evt_ring unwind, ep_cfg rc=0, gsi_ep_info NULL, in->sys NULL, ch_info NULL & shift UB",
        [
            (
                "bool ipa3_mhi_stop_gsi_channel(enum ipa_client_type client)\n"
                "{\n"
                "\tint res;\n"
                "\tint ipa_ep_idx;\n"
                "\tstruct ipa3_ep_context *ep;\n"
                "\n"
                "\tIPA_MHI_FUNC_ENTRY();\n"
                "\tipa_ep_idx = ipa3_get_ep_mapping(client);\n"
                "\tif (ipa_ep_idx == -1) {\n"
                "\t\tIPA_MHI_ERR(\"Invalid client.\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "bool ipa3_mhi_stop_gsi_channel(enum ipa_client_type client)\n"
                "{\n"
                "\tint res;\n"
                "\tint ipa_ep_idx;\n"
                "\tstruct ipa3_ep_context *ep;\n"
                "\n"
                "\tIPA_MHI_FUNC_ENTRY();\n"
                "\tipa_ep_idx = ipa3_get_ep_mapping(client); /* COS17_R4_IPA_MHI_FIX */\n"
                "\tif (ipa_ep_idx == -1) {\n"
                "\t\tIPA_MHI_ERR(\"Invalid client.\\n\");\n"
                "\t\treturn false;\n"
                "\t}\n",
            ),
            (
                "\t\t*params->cached_gsi_evt_ring_hdl =\n"
                "\t\t\tep->gsi_evt_ring_hdl;\n"
                "\n"
                "\t} else {\n"
                "\t\tIPA_MHI_DBG(\"event ring already exists: evt_ring_hdl=%lu\\n\",\n"
                "\t\t\t*params->cached_gsi_evt_ring_hdl);\n"
                "\t\tep->gsi_evt_ring_hdl = *params->cached_gsi_evt_ring_hdl;\n"
                "\t}\n"
                "\n"
                "\tif (params->ev_ctx_host->wp == params->ev_ctx_host->rbase) {\n"
                "\t\tIPA_MHI_ERR(\"event ring wp is not updated. base=wp=0x%llx\\n\",\n"
                "\t\t\tparams->ev_ctx_host->wp);\n"
                "\t\tgoto fail_alloc_ch;\n"
                "\t}\n",
                "\t\t*params->cached_gsi_evt_ring_hdl =\n"
                "\t\t\tep->gsi_evt_ring_hdl;\n"
                "\n"
                "\t} else {\n"
                "\t\tIPA_MHI_DBG(\"event ring already exists: evt_ring_hdl=%lu\\n\",\n"
                "\t\t\t*params->cached_gsi_evt_ring_hdl);\n"
                "\t\tep->gsi_evt_ring_hdl = *params->cached_gsi_evt_ring_hdl;\n"
                "\t}\n"
                "\n"
                "\tif (params->ev_ctx_host->wp == params->ev_ctx_host->rbase) {\n"
                "\t\tIPA_MHI_ERR(\"event ring wp is not updated. base=wp=0x%llx\\n\",\n"
                "\t\t\tparams->ev_ctx_host->wp);\n"
                "\t\tres = -EINVAL;\n"
                "\t\tgoto fail_alloc_ch;\n"
                "\t}\n",
            ),
            (
                "\tif (!ep->skip_ep_cfg) {\n"
                "\t\tif (ipa3_cfg_ep(ipa_ep_idx, ipa_ep_cfg)) {\n"
                "\t\t\tIPAERR(\"fail to configure EP.\\n\");\n"
                "\t\t\tgoto fail_ep_cfg;\n"
                "\t\t}\n"
                "\t\tif (ipa3_cfg_ep_status(ipa_ep_idx, &ep->status)) {\n"
                "\t\t\tIPAERR(\"fail to configure status of EP.\\n\");\n"
                "\t\t\tgoto fail_ep_cfg;\n"
                "\t\t}\n"
                "\t\tIPA_MHI_DBG(\"ep configuration successful\\n\");\n"
                "\t} else {\n"
                "\t\tIPA_MHI_DBG(\"skipping ep configuration\\n\");\n"
                "\t\tif (IPA_CLIENT_IS_PROD(ipa3_ctx->ep[ipa_ep_idx].client) &&\n"
                "\t\t\tipa3_ctx->ep[ipa_ep_idx].client == IPA_CLIENT_MHI_PROD\n"
                "\t\t\t\t&& !ipa3_is_mhip_offload_enabled()) {\n"
                "\t\t\tif (ipa3_cfg_ep_seq(ipa_ep_idx,\n"
                "\t\t\t\t\t\t&ipa_ep_cfg->seq)) {\n"
                "\t\t\t\tIPA_MHI_ERR(\"fail to configure USB pipe seq\\n\");\n"
                "\t\t\t\tgoto fail_ep_cfg;\n"
                "\t\t\t}\n"
                "\t\t}\n",
                "\tif (!ep->skip_ep_cfg) {\n"
                "\t\tif (ipa3_cfg_ep(ipa_ep_idx, ipa_ep_cfg)) {\n"
                "\t\t\tIPAERR(\"fail to configure EP.\\n\");\n"
                "\t\t\tres = -EFAULT;\n"
                "\t\t\tgoto fail_ep_cfg;\n"
                "\t\t}\n"
                "\t\tif (ipa3_cfg_ep_status(ipa_ep_idx, &ep->status)) {\n"
                "\t\t\tIPAERR(\"fail to configure status of EP.\\n\");\n"
                "\t\t\tres = -EFAULT;\n"
                "\t\t\tgoto fail_ep_cfg;\n"
                "\t\t}\n"
                "\t\tIPA_MHI_DBG(\"ep configuration successful\\n\");\n"
                "\t} else {\n"
                "\t\tIPA_MHI_DBG(\"skipping ep configuration\\n\");\n"
                "\t\tif (IPA_CLIENT_IS_PROD(ipa3_ctx->ep[ipa_ep_idx].client) &&\n"
                "\t\t\tipa3_ctx->ep[ipa_ep_idx].client == IPA_CLIENT_MHI_PROD\n"
                "\t\t\t\t&& !ipa3_is_mhip_offload_enabled()) {\n"
                "\t\t\tif (ipa3_cfg_ep_seq(ipa_ep_idx,\n"
                "\t\t\t\t\t\t&ipa_ep_cfg->seq)) {\n"
                "\t\t\t\tIPA_MHI_ERR(\"fail to configure USB pipe seq\\n\");\n"
                "\t\t\t\tres = -EFAULT;\n"
                "\t\t\t\tgoto fail_ep_cfg;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "fail_ep_cfg:\n"
                "\tipa3_disable_data_path(ipa_ep_idx);\n"
                "fail_ch_start:\n"
                "fail_ch_scratch:\n"
                "\tgsi_dealloc_channel(ep->gsi_chan_hdl);\n"
                "fail_alloc_ch:\n"
                "\tgsi_dealloc_evt_ring(ep->gsi_evt_ring_hdl);\n"
                "\tep->gsi_evt_ring_hdl = ~0;\n",
                "fail_ch_start:\n"
                "\tif (!ep->skip_ep_cfg && IPA_CLIENT_IS_PROD(client))\n"
                "\t\tipa3_delete_dflt_flt_rules(ipa_ep_idx);\n"
                "fail_ep_cfg:\n"
                "\tipa3_disable_data_path(ipa_ep_idx);\n"
                "fail_ch_scratch:\n"
                "\tgsi_dealloc_channel(ep->gsi_chan_hdl);\n"
                "fail_alloc_ch:\n"
                "\tgsi_dealloc_evt_ring(ep->gsi_evt_ring_hdl);\n"
                "\tep->gsi_evt_ring_hdl = ~0;\n"
                "\tif (params->cached_gsi_evt_ring_hdl)\n"
                "\t\t*params->cached_gsi_evt_ring_hdl = ~0;\n",
            ),
            (
                "\tif (!gsi_ep_info) {\n"
                "\t\tIPAERR(\"MHI PROD has no ep allocated\\n\");\n"
                "\t\tipa_assert();\n"
                "\t}\n",
                "\tif (!gsi_ep_info) {\n"
                "\t\tIPAERR(\"MHI PROD has no ep allocated\\n\");\n"
                "\t\tipa_assert();\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (!in || !clnt_hdl) {\n"
                "\t\tIPA_MHI_ERR(\"NULL args\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!in || !in->sys || !clnt_hdl) {\n"
                "\t\tIPA_MHI_ERR(\"NULL args\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tipa_ep_idx = ipa3_get_ep_mapping(client);\n"
                "\tif (ipa_ep_idx < 0) {\n"
                "\t\tIPA_MHI_ERR(\"Invalid client %d\\n\", client);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tep = &ipa3_ctx->ep[ipa_ep_idx];\n"
                "\tres = gsi_query_channel_info(ep->gsi_chan_hdl, ch_info);\n",
                "\tif (!ch_info)\n"
                "\t\treturn -EINVAL;\n"
                "\tipa_ep_idx = ipa3_get_ep_mapping(client);\n"
                "\tif (ipa_ep_idx < 0) {\n"
                "\t\tIPA_MHI_ERR(\"Invalid client %d\\n\", client);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tep = &ipa3_ctx->ep[ipa_ep_idx];\n"
                "\tres = gsi_query_channel_info(ep->gsi_chan_hdl, ch_info);\n",
            ),
            (
                "\tipa_ep_idx = ipa_get_ep_mapping(client);\n"
                "\tif (ipa_ep_idx == -1) {\n"
                "\t\tipa_assert();\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tif ((1 << ipa_ep_idx) & aggr_state_active)\n",
                "\tipa_ep_idx = ipa_get_ep_mapping(client);\n"
                "\tif (ipa_ep_idx < 0 || ipa_ep_idx >= 32) {\n"
                "\t\tipa_assert();\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tif ((1U << ipa_ep_idx) & aggr_state_active)\n",
            ),
        ],
    )

    # =========================================================================
    # 11. IPA PM (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_pm.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_pm.c",
        "/* COS17_R4_IPA_PM_FIX */",
        "ipa_pm.c fix init bounds, register off-by-one/completion order, handle_suspend shift/OOB, set_throughput UAF/group OOB & stat NULL ctx",
        [
            (
                "\tclk_scaling = &ipa_pm_ctx->clk_scaling;\n"
                "\tspin_lock_init(&clk_scaling->lock);\n"
                "\tclk_scaling->threshold_size = params->threshold_size;\n"
                "\tclk_scaling->exception_size = params->exception_size;\n",
                "\tclk_scaling = &ipa_pm_ctx->clk_scaling; /* COS17_R4_IPA_PM_FIX */\n"
                "\tspin_lock_init(&clk_scaling->lock);\n"
                "\tclk_scaling->threshold_size = min_t(int, params->threshold_size,\n"
                "\t\tARRAY_SIZE(clk_scaling->default_threshold));\n"
                "\tclk_scaling->exception_size = min_t(int, params->exception_size,\n"
                "\t\tARRAY_SIZE(clk_scaling->exception_list));\n",
            ),
            (
                "\tfor (i = 0; i < params->threshold_size; i++)\n"
                "\t\tclk_scaling->default_threshold[i] =\n"
                "\t\t\tparams->default_threshold[i];\n"
                "\n"
                "\t/* Populate exception list*/\n"
                "\tfor (i = 0; i < params->exception_size; i++) {\n",
                "\tfor (i = 0; i < clk_scaling->threshold_size; i++)\n"
                "\t\tclk_scaling->default_threshold[i] =\n"
                "\t\t\tparams->default_threshold[i];\n"
                "\n"
                "\t/* Populate exception list*/\n"
                "\tfor (i = 0; i < clk_scaling->exception_size; i++) {\n",
            ),
            (
                "\t\t/* populate the threshold */\n"
                "\t\tfor (j = 0; j < params->threshold_size; j++) {\n",
                "\t\t/* populate the threshold */\n"
                "\t\tfor (j = 0; j < clk_scaling->threshold_size; j++) {\n",
            ),
            (
                "\telem = find_next_open_array_element(params->name);\n"
                "\t*hdl = elem;\n"
                "\tif (elem < 0 || elem > IPA_PM_MAX_CLIENTS) {\n"
                "\t\tmutex_unlock(&ipa_pm_ctx->client_mutex);\n"
                "\t\tIPA_PM_ERR(\"client already registered or full array elem=%d\\n\",\n"
                "\t\t\telem);\n"
                "\t\treturn elem;\n"
                "\t}\n",
                "\telem = find_next_open_array_element(params->name);\n"
                "\tif (elem < 0 || elem >= IPA_PM_MAX_CLIENTS) {\n"
                "\t\tmutex_unlock(&ipa_pm_ctx->client_mutex);\n"
                "\t\tIPA_PM_ERR(\"client already registered or full array elem=%d\\n\",\n"
                "\t\t\telem);\n"
                "\t\treturn (elem < 0) ? elem : -ENOSPC;\n"
                "\t}\n"
                "\t*hdl = elem;\n",
            ),
            (
                "\tclient->wlock = wakeup_source_register(NULL, client->name);\n"
                "\tif (!client->wlock) {\n"
                "\t\tIPA_PM_ERR(\"IPA wakeup source register failed %s\\n\",\n"
                "\t\t\tclient->name);\n"
                "\t\tipa_pm_deregister(*hdl);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tinit_completion(&client->complete);\n",
                "\tinit_completion(&client->complete);\n"
                "\tclient->wlock = wakeup_source_register(NULL, client->name);\n"
                "\tif (!client->wlock) {\n"
                "\t\tIPA_PM_ERR(\"IPA wakeup source register failed %s\\n\",\n"
                "\t\t\tclient->name);\n"
                "\t\tipa_pm_deregister(*hdl);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\twakeup_source_unregister(client->wlock);\n",
                "\tif (client->wlock)\n"
                "\t\twakeup_source_unregister(client->wlock);\n",
            ),
            (
                "\tfor (i = 0; i < IPA3_MAX_NUM_PIPES; i++) {\n"
                "\t\tif (pipe_bitmask & (1 << i)) {\n"
                "\t\t\tclient = ipa_pm_ctx->clients_by_pipe[i];\n"
                "\t\t\tif (client && !client_notified[client->hdl]) {\n",
                "\tfor (i = 0; i < IPA3_MAX_NUM_PIPES && i < 32; i++) {\n"
                "\t\tif (pipe_bitmask & (1U << i)) {\n"
                "\t\t\tclient = ipa_pm_ctx->clients_by_pipe[i];\n"
                "\t\t\tif (client && client->hdl < IPA_PM_MAX_CLIENTS &&\n"
                "\t\t\t    !client_notified[client->hdl]) {\n",
            ),
            (
                "int ipa_pm_set_throughput(u32 hdl, int throughput)\n"
                "{\n"
                "\tstruct ipa_pm_client *client;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (ipa_pm_ctx == NULL) {\n"
                "\t\tIPA_PM_ERR(\"PM_ctx is null\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ipa_pm_ctx->client_mutex);\n"
                "\tif (hdl >= IPA_PM_MAX_CLIENTS || ipa_pm_ctx->clients[hdl] == NULL\n"
                "\t\t|| throughput < 0) {\n"
                "\t\tIPA_PM_ERR(\"Invalid Params\\n\");\n"
                "\t\tmutex_unlock(&ipa_pm_ctx->client_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tclient = ipa_pm_ctx->clients[hdl];\n"
                "\n"
                "\tif (client->group == IPA_PM_GROUP_DEFAULT)\n"
                "\t\tIPA_PM_DBG_LOW(\"Old throughput: %d\\n\",  client->throughput);\n"
                "\telse\n"
                "\t\tIPA_PM_DBG_LOW(\"old Group %d throughput: %d\\n\",\n"
                "\t\t\tclient->group, ipa_pm_ctx->group_tput[client->group]);\n"
                "\n"
                "\tif (client->group == IPA_PM_GROUP_DEFAULT)\n"
                "\t\tclient->throughput = throughput;\n"
                "\telse\n"
                "\t\tipa_pm_ctx->group_tput[client->group] = throughput;\n"
                "\n"
                "\tif (client->group == IPA_PM_GROUP_DEFAULT)\n"
                "\t\tIPA_PM_DBG_LOW(\"New throughput: %d\\n\",  client->throughput);\n"
                "\telse\n"
                "\t\tIPA_PM_DBG_LOW(\"New Group %d throughput: %d\\n\",\n"
                "\t\t\tclient->group, ipa_pm_ctx->group_tput[client->group]);\n"
                "\tmutex_unlock(&ipa_pm_ctx->client_mutex);\n"
                "\n"
                "\tif (ipa_pm_ctx->clients[hdl]) {\n"
                "\t\tspin_lock_irqsave(&client->state_lock, flags);\n"
                "\t\tif (IPA_PM_STATE_ACTIVE(client->state) || (client->group !=\n"
                "\t\t\tIPA_PM_GROUP_DEFAULT)) {\n"
                "\t\t\tspin_unlock_irqrestore(&client->state_lock, flags);\n"
                "\t\t\tdo_clk_scaling();\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tspin_unlock_irqrestore(&client->state_lock, flags);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "int ipa_pm_set_throughput(u32 hdl, int throughput)\n"
                "{\n"
                "\tstruct ipa_pm_client *client;\n"
                "\tunsigned long flags;\n"
                "\tbool need_scale = false;\n"
                "\n"
                "\tif (ipa_pm_ctx == NULL) {\n"
                "\t\tIPA_PM_ERR(\"PM_ctx is null\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ipa_pm_ctx->client_mutex);\n"
                "\tif (hdl >= IPA_PM_MAX_CLIENTS || ipa_pm_ctx->clients[hdl] == NULL\n"
                "\t\t|| throughput < 0) {\n"
                "\t\tIPA_PM_ERR(\"Invalid Params\\n\");\n"
                "\t\tmutex_unlock(&ipa_pm_ctx->client_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tclient = ipa_pm_ctx->clients[hdl];\n"
                "\tif (client->group >= IPA_PM_GROUP_MAX) {\n"
                "\t\tmutex_unlock(&ipa_pm_ctx->client_mutex);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (client->group == IPA_PM_GROUP_DEFAULT)\n"
                "\t\tIPA_PM_DBG_LOW(\"Old throughput: %d\\n\",  client->throughput);\n"
                "\telse\n"
                "\t\tIPA_PM_DBG_LOW(\"old Group %d throughput: %d\\n\",\n"
                "\t\t\tclient->group, ipa_pm_ctx->group_tput[client->group]);\n"
                "\n"
                "\tif (client->group == IPA_PM_GROUP_DEFAULT)\n"
                "\t\tclient->throughput = throughput;\n"
                "\telse\n"
                "\t\tipa_pm_ctx->group_tput[client->group] = throughput;\n"
                "\n"
                "\tif (client->group == IPA_PM_GROUP_DEFAULT)\n"
                "\t\tIPA_PM_DBG_LOW(\"New throughput: %d\\n\",  client->throughput);\n"
                "\telse\n"
                "\t\tIPA_PM_DBG_LOW(\"New Group %d throughput: %d\\n\",\n"
                "\t\t\tclient->group, ipa_pm_ctx->group_tput[client->group]);\n"
                "\n"
                "\tspin_lock_irqsave(&client->state_lock, flags);\n"
                "\tif (IPA_PM_STATE_ACTIVE(client->state) || (client->group !=\n"
                "\t\tIPA_PM_GROUP_DEFAULT))\n"
                "\t\tneed_scale = true;\n"
                "\tspin_unlock_irqrestore(&client->state_lock, flags);\n"
                "\tmutex_unlock(&ipa_pm_ctx->client_mutex);\n"
                "\n"
                "\tif (need_scale)\n"
                "\t\tdo_clk_scaling();\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "int ipa_pm_stat(char *buf, int size)\n"
                "{\n"
                "\tstruct ipa_pm_client *client;\n"
                "\tstruct clk_scaling_db *clk = &ipa_pm_ctx->clk_scaling;\n"
                "\tint i, j, tput, cnt = 0, result = 0;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (!buf || size < 0)\n"
                "\t\treturn -EINVAL;\n",
                "int ipa_pm_stat(char *buf, int size)\n"
                "{\n"
                "\tstruct ipa_pm_client *client;\n"
                "\tstruct clk_scaling_db *clk;\n"
                "\tint i, j, tput, cnt = 0, result = 0;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (!ipa_pm_ctx || !buf || size < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tclk = &ipa_pm_ctx->clk_scaling;\n",
            ),
            (
                "int ipa_pm_exceptions_stat(char *buf, int size)\n"
                "{\n"
                "\tint i, j, cnt = 0, result = 0;\n"
                "\tstruct ipa_pm_exception_list *exception;\n"
                "\n"
                "\tif (!buf || size < 0)\n"
                "\t\treturn -EINVAL;\n",
                "int ipa_pm_exceptions_stat(char *buf, int size)\n"
                "{\n"
                "\tint i, j, cnt = 0, result = 0;\n"
                "\tstruct ipa_pm_exception_list *exception;\n"
                "\n"
                "\tif (!ipa_pm_ctx || !buf || size < 0)\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 12. IPA RT (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_rt.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_rt.c",
        "/* COS17_R4_IPA_RT_FIX */",
        "ipa_rt.c fix local tbl double-free goto, 6x commit_rt OOM rc=0, query NULL, rule_cnt rollback, v2 NULL rules & read_tbl NULL/ip_type",
        [
            (
                "\t\t\t/* update the hdr at the right index */\n"
                "\t\t\tif (ipahal_fltrt_write_addr_to_hdr(offset, hdr,\n"
                "\t\t\t\ttbl->idx - apps_start_idx, true)) {\n"
                "\t\t\t\tIPAERR_RL(\"fail to wrt lcl tbl ofst to hdr\\n\");\n"
                "\t\t\t\tgoto hdr_update_fail;\n"
                "\t\t\t}\n",
                "\t\t\t/* update the hdr at the right index */ /* COS17_R4_IPA_RT_FIX */\n"
                "\t\t\tif (ipahal_fltrt_write_addr_to_hdr(offset, hdr,\n"
                "\t\t\t\ttbl->idx - apps_start_idx, true)) {\n"
                "\t\t\t\tIPAERR_RL(\"fail to wrt lcl tbl ofst to hdr\\n\");\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\t\tIPAERR(\"failed to construct coal close IC\\n\");\n"
                "\t\t\tgoto fail_size_valid;\n"
                "\t\t}\n",
                "\t\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\t\tIPAERR(\"failed to construct coal close IC\\n\");\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto fail_size_valid;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\t\tIPAERR(\n"
                "\t\t\t\"fail construct register_write imm cmd. IP %d\\n\", ip);\n"
                "\t\t\tgoto fail_imm_cmd_construct;\n"
                "\t\t}\n",
                "\t\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\t\tIPAERR(\n"
                "\t\t\t\"fail construct register_write imm cmd. IP %d\\n\", ip);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto fail_imm_cmd_construct;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\tIPAERR(\"fail construct dma_shared_mem imm cmd. IP %d\\n\", ip);\n"
                "\t\tgoto fail_imm_cmd_construct;\n"
                "\t}\n",
                "\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\tIPAERR(\"fail construct dma_shared_mem imm cmd. IP %d\\n\", ip);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto fail_imm_cmd_construct;\n"
                "\t}\n",
            ),
            (
                "\t\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\t\tIPAERR(\n"
                "\t\t\t\"fail construct dma_shared_mem imm cmd. IP %d\\n\", ip);\n"
                "\t\t\tgoto fail_imm_cmd_construct;\n"
                "\t\t}\n",
                "\t\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\t\tIPAERR(\n"
                "\t\t\t\"fail construct dma_shared_mem imm cmd. IP %d\\n\", ip);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto fail_imm_cmd_construct;\n"
                "\t\t}\n",
            ),
            (
                "\t\tmem_cmd.size = alloc_params.nhash_bdy.size;\n"
                "\t\tmem_cmd.system_addr = alloc_params.nhash_bdy.phys_base;\n"
                "\t\tmem_cmd.local_addr = lcl_nhash_bdy;\n"
                "\t\tcmd_pyld[num_cmd] = ipahal_construct_imm_cmd(\n"
                "\t\t\tIPA_IMM_CMD_DMA_SHARED_MEM, &mem_cmd, false);\n"
                "\t\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\t\tIPAERR(\"fail construct dma_shared_mem cmd. IP %d\\n\",\n"
                "\t\t\t\tip);\n"
                "\t\t\tgoto fail_imm_cmd_construct;\n"
                "\t\t}\n",
                "\t\tmem_cmd.size = alloc_params.nhash_bdy.size;\n"
                "\t\tmem_cmd.system_addr = alloc_params.nhash_bdy.phys_base;\n"
                "\t\tmem_cmd.local_addr = lcl_nhash_bdy;\n"
                "\t\tcmd_pyld[num_cmd] = ipahal_construct_imm_cmd(\n"
                "\t\t\tIPA_IMM_CMD_DMA_SHARED_MEM, &mem_cmd, false);\n"
                "\t\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\t\tIPAERR(\"fail construct dma_shared_mem cmd. IP %d\\n\",\n"
                "\t\t\t\tip);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto fail_imm_cmd_construct;\n"
                "\t\t}\n",
            ),
            (
                "\t\tmem_cmd.size = alloc_params.hash_bdy.size;\n"
                "\t\tmem_cmd.system_addr = alloc_params.hash_bdy.phys_base;\n"
                "\t\tmem_cmd.local_addr = lcl_hash_bdy;\n"
                "\t\tcmd_pyld[num_cmd] = ipahal_construct_imm_cmd(\n"
                "\t\t\tIPA_IMM_CMD_DMA_SHARED_MEM, &mem_cmd, false);\n"
                "\t\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\t\tIPAERR(\"fail construct dma_shared_mem cmd. IP %d\\n\",\n"
                "\t\t\t\tip);\n"
                "\t\t\tgoto fail_imm_cmd_construct;\n"
                "\t\t}\n",
                "\t\tmem_cmd.size = alloc_params.hash_bdy.size;\n"
                "\t\tmem_cmd.system_addr = alloc_params.hash_bdy.phys_base;\n"
                "\t\tmem_cmd.local_addr = lcl_hash_bdy;\n"
                "\t\tcmd_pyld[num_cmd] = ipahal_construct_imm_cmd(\n"
                "\t\t\tIPA_IMM_CMD_DMA_SHARED_MEM, &mem_cmd, false);\n"
                "\t\tif (!cmd_pyld[num_cmd]) {\n"
                "\t\t\tIPAERR(\"fail construct dma_shared_mem cmd. IP %d\\n\",\n"
                "\t\t\t\tip);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto fail_imm_cmd_construct;\n"
                "\t\t}\n",
            ),
            (
                "int ipa3_query_rt_index(struct ipa_ioc_get_rt_tbl_indx *in)\n"
                "{\n"
                "\tstruct ipa3_rt_tbl *entry;\n"
                "\n"
                "\tif (in->ip >= IPA_IP_MAX) {\n",
                "int ipa3_query_rt_index(struct ipa_ioc_get_rt_tbl_indx *in)\n"
                "{\n"
                "\tstruct ipa3_rt_tbl *entry;\n"
                "\n"
                "\tif (!in || in->ip >= IPA_IP_MAX) {\n",
            ),
            (
                "ipa_insert_failed:\n"
                "\tif (entry->hdr)\n"
                "\t\tentry->hdr->ref_cnt--;\n"
                "\telse if (entry->proc_ctx)\n"
                "\t\tentry->proc_ctx->ref_cnt--;\n"
                "failed:\n",
                "ipa_insert_failed:\n"
                "\ttbl->rule_cnt--;\n"
                "\tif (entry->hdr)\n"
                "\t\tentry->hdr->ref_cnt--;\n"
                "\telse if (entry->proc_ctx)\n"
                "\t\tentry->proc_ctx->ref_cnt--;\n"
                "failed:\n",
            ),
            (
                "int ipa3_add_rt_rule_usr_v2(struct ipa_ioc_add_rt_rule_v2 *rules,\n"
                "\tbool user_only)\n"
                "{\n"
                "\tint i;\n"
                "\tint ret;\n"
                "\n"
                "\tif (rules == NULL || rules->num_rules == 0 || rules->ip >= IPA_IP_MAX) {\n",
                "int ipa3_add_rt_rule_usr_v2(struct ipa_ioc_add_rt_rule_v2 *rules,\n"
                "\tbool user_only)\n"
                "{\n"
                "\tint i;\n"
                "\tint ret;\n"
                "\n"
                "\tif (rules == NULL || rules->num_rules == 0 ||\n"
                "\t    !rules->rules || rules->ip >= IPA_IP_MAX) {\n",
            ),
            (
                "int ipa3_add_rt_rule_ext_v2(struct ipa_ioc_add_rt_rule_ext_v2 *rules)\n"
                "{\n"
                "\tint i;\n"
                "\tint ret;\n"
                "\n"
                "\tif (rules == NULL || rules->num_rules == 0 || rules->ip >= IPA_IP_MAX) {\n",
                "int ipa3_add_rt_rule_ext_v2(struct ipa_ioc_add_rt_rule_ext_v2 *rules)\n"
                "{\n"
                "\tint i;\n"
                "\tint ret;\n"
                "\n"
                "\tif (rules == NULL || rules->num_rules == 0 ||\n"
                "\t    !rules->rules || rules->ip >= IPA_IP_MAX) {\n",
            ),
            (
                "int ipa3_add_rt_rule_after_v2(struct ipa_ioc_add_rt_rule_after_v2\n"
                "\t*rules)\n"
                "{\n"
                "\tint i;\n"
                "\tint ret = 0;\n"
                "\tstruct ipa3_rt_tbl *tbl = NULL;\n"
                "\tstruct ipa3_rt_entry *entry = NULL;\n"
                "\n"
                "\tif (rules == NULL || rules->num_rules == 0 || rules->ip >= IPA_IP_MAX) {\n",
                "int ipa3_add_rt_rule_after_v2(struct ipa_ioc_add_rt_rule_after_v2\n"
                "\t*rules)\n"
                "{\n"
                "\tint i;\n"
                "\tint ret = 0;\n"
                "\tstruct ipa3_rt_tbl *tbl = NULL;\n"
                "\tstruct ipa3_rt_entry *entry = NULL;\n"
                "\n"
                "\tif (rules == NULL || rules->num_rules == 0 ||\n"
                "\t    !rules->rules || rules->ip >= IPA_IP_MAX) {\n",
            ),
            (
                "int ipa3_mdfy_rt_rule_v2(struct ipa_ioc_mdfy_rt_rule_v2 *hdls)\n"
                "{\n"
                "\tint i;\n"
                "\tint result;\n"
                "\n"
                "\tif (hdls == NULL || hdls->num_rules == 0 || hdls->ip >= IPA_IP_MAX) {\n",
                "int ipa3_mdfy_rt_rule_v2(struct ipa_ioc_mdfy_rt_rule_v2 *hdls)\n"
                "{\n"
                "\tint i;\n"
                "\tint result;\n"
                "\n"
                "\tif (hdls == NULL || hdls->num_rules == 0 ||\n"
                "\t    !hdls->rules || hdls->ip >= IPA_IP_MAX) {\n",
            ),
            (
                "\tif (hashable && ipa3_ctx->ipa_fltrt_not_hashable) {\n"
                "\t\tIPADBG(\"Reading hashable rules not supported\\n\");\n"
                "\t\t*num_entry = 0;\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (!entry || !num_entry || ip_type >= IPA_IP_MAX) {\n"
                "\t\tIPAERR_RL(\"Invalid params\\n\");\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\n"
                "\tif (hashable && ipa3_ctx->ipa_fltrt_not_hashable) {\n"
                "\t\tIPADBG(\"Reading hashable rules not supported\\n\");\n"
                "\t\t*num_entry = 0;\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 13. IPA uC HOLB Monitor (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_uc_holb_monitor.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_uc_holb_monitor.c",
        "/* COS17_R4_IPA_HOLB_MON_FIX */",
        "ipa_uc_holb_monitor.c fix client[] OOB write on max clients and event log index bounds",
        [
            (
                "\tif (client_idx != -EINVAL) {\n"
                "\t\tholb_client =\n"
                "\t\t\t&(ipa3_ctx->uc_ctx.holb_monitor.client[client_idx]);\n"
                "\t} else {\n"
                "\t\tnum_clients = ipa3_ctx->uc_ctx.holb_monitor.num_holb_clients;\n"
                "\t\tholb_client =\n"
                "\t\t\t&(ipa3_ctx->uc_ctx.holb_monitor.client[num_clients]);\n"
                "\t\tipa3_ctx->uc_ctx.holb_monitor.num_holb_clients = ++num_clients;\n"
                "\t\tholb_client->gsi_chan_hdl = gsi_ch;\n"
                "\t}\n",
                "\tif (client_idx >= 0 && /* COS17_R4_IPA_HOLB_MON_FIX */\n"
                "\t    client_idx < ARRAY_SIZE(ipa3_ctx->uc_ctx.holb_monitor.client)) {\n"
                "\t\tholb_client =\n"
                "\t\t\t&(ipa3_ctx->uc_ctx.holb_monitor.client[client_idx]);\n"
                "\t} else {\n"
                "\t\tnum_clients = ipa3_ctx->uc_ctx.holb_monitor.num_holb_clients;\n"
                "\t\tif (num_clients < 0 ||\n"
                "\t\t    num_clients >= ARRAY_SIZE(ipa3_ctx->uc_ctx.holb_monitor.client)) {\n"
                "\t\t\tIPAERR(\"HOLB client table full (%d)\\n\", num_clients);\n"
                "\t\t\tmutex_unlock(&ipa3_ctx->uc_ctx.holb_monitor.uc_holb_lock);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tholb_client =\n"
                "\t\t\t&(ipa3_ctx->uc_ctx.holb_monitor.client[num_clients]);\n"
                "\t\tipa3_ctx->uc_ctx.holb_monitor.num_holb_clients = ++num_clients;\n"
                "\t\tholb_client->gsi_chan_hdl = gsi_ch;\n"
                "\t}\n",
            ),
            (
                "\tclient_idx = ipa3_get_holb_client_idx_by_ch(gsi_ch);\n"
                "\tif (client_idx != -EINVAL) {\n"
                "\t\tholb_client =\n"
                "\t\t\t&(ipa3_ctx->uc_ctx.holb_monitor.client[client_idx]);\n"
                "\t} else {\n"
                "\t\tnum_clients = ipa3_ctx->uc_ctx.holb_monitor.num_holb_clients;\n"
                "\t\tholb_client =\n"
                "\t\t\t&(ipa3_ctx->uc_ctx.holb_monitor.client[num_clients]);\n"
                "\t\tipa3_ctx->uc_ctx.holb_monitor.num_holb_clients = ++num_clients;\n"
                "\t}\n",
                "\tclient_idx = ipa3_get_holb_client_idx_by_ch(gsi_ch);\n"
                "\tif (client_idx >= 0 &&\n"
                "\t    client_idx < ARRAY_SIZE(ipa3_ctx->uc_ctx.holb_monitor.client)) {\n"
                "\t\tholb_client =\n"
                "\t\t\t&(ipa3_ctx->uc_ctx.holb_monitor.client[client_idx]);\n"
                "\t} else {\n"
                "\t\tnum_clients = ipa3_ctx->uc_ctx.holb_monitor.num_holb_clients;\n"
                "\t\tif (num_clients < 0 ||\n"
                "\t\t    num_clients >= ARRAY_SIZE(ipa3_ctx->uc_ctx.holb_monitor.client)) {\n"
                "\t\t\tIPAERR(\"HOLB client table full (%d)\\n\", num_clients);\n"
                "\t\t\tmutex_unlock(&ipa3_ctx->uc_ctx.holb_monitor.uc_holb_lock);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t\tholb_client =\n"
                "\t\t\t&(ipa3_ctx->uc_ctx.holb_monitor.client[num_clients]);\n"
                "\t\tipa3_ctx->uc_ctx.holb_monitor.num_holb_clients = ++num_clients;\n"
                "\t}\n",
            ),
            (
                "\tholb_client = &(ipa3_ctx->uc_ctx.holb_monitor.client[client_idx]);\n"
                "\tcurrent_idx = holb_client->current_idx;\n",
                "\tholb_client = &(ipa3_ctx->uc_ctx.holb_monitor.client[client_idx]);\n"
                "\tcurrent_idx = holb_client->current_idx % IPA_HOLB_EVENT_LOG_MAX;\n",
            ),
        ],
    )

    # =========================================================================
    # 14. IPA uC MHI (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_uc_mhi.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_uc_mhi.c",
        "/* COS17_R4_IPA_UC_MHI_FIX */",
        "ipa_uc_mhi.c fix NULL ctx/cb/args, ioremap SSR/cleanup leak & print_stats NULL check",
        [
            (
                "\tIPADBG(\"responseOp=%d\\n\", uc_sram_mmio->responseOp);\n"
                "\tif (uc_sram_mmio->responseOp == ipa3_uc_mhi_ctx->expected_responseOp &&\n",
                "\tif (!ipa3_uc_mhi_ctx || !uc_sram_mmio || !uc_status) /* COS17_R4_IPA_UC_MHI_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\tIPADBG(\"responseOp=%d\\n\", uc_sram_mmio->responseOp);\n"
                "\tif (uc_sram_mmio->responseOp == ipa3_uc_mhi_ctx->expected_responseOp &&\n",
            ),
            (
                "\t\tIPADBG(\"channelHandle=%d reserved=%d\\n\",\n"
                "\t\t\tevt.params.channelHandle, evt.params.reserved);\n"
                "\t\tipa3_uc_mhi_ctx->wakeup_request_cb();\n",
                "\t\tIPADBG(\"channelHandle=%d reserved=%d\\n\",\n"
                "\t\t\tevt.params.channelHandle, evt.params.reserved);\n"
                "\t\tif (ipa3_uc_mhi_ctx && ipa3_uc_mhi_ctx->wakeup_request_cb)\n"
                "\t\t\tipa3_uc_mhi_ctx->wakeup_request_cb();\n",
            ),
            (
                "\tipa3_uc_mhi_ctx->mhi_uc_stats_mmio =\n"
                "\t\tioremap(ipa3_ctx->ipa_wrapper_base +\n",
                "\tif (!ipa3_uc_mhi_ctx)\n"
                "\t\treturn;\n"
                "\tif (ipa3_uc_mhi_ctx->mhi_uc_stats_mmio)\n"
                "\t\tiounmap(ipa3_uc_mhi_ctx->mhi_uc_stats_mmio);\n"
                "\tipa3_uc_mhi_ctx->mhi_uc_stats_mmio =\n"
                "\t\tioremap(ipa3_ctx->ipa_wrapper_base +\n",
            ),
            (
                "\tipa3_uc_register_handlers(IPA_HW_FEATURE_MHI, &null_hdlrs);\n"
                "\tkfree(ipa3_uc_mhi_ctx);\n",
                "\tipa3_uc_register_handlers(IPA_HW_FEATURE_MHI, &null_hdlrs);\n"
                "\tif (ipa3_uc_mhi_ctx->mhi_uc_stats_mmio)\n"
                "\t\tiounmap(ipa3_uc_mhi_ctx->mhi_uc_stats_mmio);\n"
                "\tkfree(ipa3_uc_mhi_ctx);\n",
            ),
            (
                "int ipa3_uc_mhi_init_engine(struct ipa_mhi_msi_info *msi, u32 mmio_addr,\n"
                "\tu32 host_ctrl_addr, u32 host_data_addr, u32 first_ch_idx,\n"
                "\tu32 first_evt_idx)\n"
                "{\n"
                "\tint res;\n"
                "\tstruct ipa_mem_buffer mem;\n"
                "\tstruct IpaHwMhiInitCmdData_t *init_cmd_data;\n"
                "\tstruct IpaHwMhiMsiCmdData_t *msi_cmd;\n"
                "\n"
                "\tif (!ipa3_uc_mhi_ctx) {\n",
                "int ipa3_uc_mhi_init_engine(struct ipa_mhi_msi_info *msi, u32 mmio_addr,\n"
                "\tu32 host_ctrl_addr, u32 host_data_addr, u32 first_ch_idx,\n"
                "\tu32 first_evt_idx)\n"
                "{\n"
                "\tint res;\n"
                "\tstruct ipa_mem_buffer mem;\n"
                "\tstruct IpaHwMhiInitCmdData_t *init_cmd_data;\n"
                "\tstruct IpaHwMhiMsiCmdData_t *msi_cmd;\n"
                "\n"
                "\tif (!ipa3_uc_mhi_ctx || !msi) {\n",
            ),
            (
                "int ipa3_uc_mhi_send_dl_ul_sync_info(union IpaHwMhiDlUlSyncCmdData_t *cmd)\n"
                "{\n"
                "\tint res;\n"
                "\n"
                "\tif (!ipa3_uc_mhi_ctx) {\n",
                "int ipa3_uc_mhi_send_dl_ul_sync_info(union IpaHwMhiDlUlSyncCmdData_t *cmd)\n"
                "{\n"
                "\tint res;\n"
                "\n"
                "\tif (!ipa3_uc_mhi_ctx || !cmd) {\n",
            ),
            (
                "\tif (!ipa3_uc_mhi_ctx->mhi_uc_stats_mmio) {\n"
                "\t\tIPAERR(\"MHI uc stats is not valid\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (!ipa3_uc_mhi_ctx || !ipa3_uc_mhi_ctx->mhi_uc_stats_mmio ||\n"
                "\t    !dbg_buff || size <= 0) {\n"
                "\t\tIPAERR(\"MHI uc stats is not valid\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 15. IPA uC WDI (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_uc_wdi.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_uc_wdi.c",
        "/* COS17_R4_IPA_UC_WDI_FIX */",
        "ipa_uc_wdi.c fix ioremap leak, SMMU bad_mapping PA-as-IOVA unwind, wdi_res OOB/leak, disconnect client type bug, shift UB & DEC_EP leak",
        [
            (
                "\tipa3_ctx->uc_wdi_ctx.wdi_uc_stats_mmio =\n"
                "\t\tioremap(ipa3_ctx->ipa_wrapper_base +\n",
                "\tif (ipa3_ctx->uc_wdi_ctx.wdi_uc_stats_mmio) /* COS17_R4_IPA_UC_WDI_FIX */\n"
                "\t\tiounmap(ipa3_ctx->uc_wdi_ctx.wdi_uc_stats_mmio);\n"
                "\tipa3_ctx->uc_wdi_ctx.wdi_uc_stats_mmio =\n"
                "\t\tioremap(ipa3_ctx->ipa_wrapper_base +\n",
            ),
            (
                "\tif (!ipa3_ctx->wdi2_ctx.dbg_stats.uc_dbg_stats_mmio) {\n"
                "\t\tIPAERR(\"bad NULL parms for wdi_gsi_stats\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!stats || !ipa3_ctx->wdi2_ctx.dbg_stats.uc_dbg_stats_mmio) {\n"
                "\t\tIPAERR(\"bad NULL parms for wdi_gsi_stats\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "bad_mapping:\n"
                "\tfor_each_sg(sgt->sgl, sg, count, i)\n"
                "\t\tiommu_unmap(cb->iommu_domain, sg_dma_address(sg),\n"
                "\t\t\t\tsg_dma_len(sg));\n"
                "\treturn -EINVAL;\n"
                "}\n"
                "\n"
                "\n"
                "static int ipa_create_uc_smmu_mapping_sgt",
                "bad_mapping:\n"
                "\tva = start_iova;\n"
                "\tfor_each_sg(sgt->sgl, sg, count, i) {\n"
                "\t\tlen = PAGE_ALIGN(sg->offset + sg->length);\n"
                "\t\tiommu_unmap(cb->iommu_domain, va, len);\n"
                "\t\tva += len;\n"
                "\t\tif (ipa3_ctx->wdi_map_cnt > 0)\n"
                "\t\t\tipa3_ctx->wdi_map_cnt--;\n"
                "\t}\n"
                "\treturn -EINVAL;\n"
                "}\n"
                "\n"
                "\n"
                "static int ipa_create_uc_smmu_mapping_sgt",
            ),
            (
                "bad_mapping:\n"
                "\tfor_each_sg(sgt->sgl, sg, count, i)\n"
                "\t\tiommu_unmap(cb->iommu_domain, sg_dma_address(sg),\n"
                "\t\t\t\tsg_dma_len(sg));\n"
                "\treturn -EINVAL;\n"
                "}\n"
                "\n"
                "static void ipa_release_ap_smmu_mappings",
                "bad_mapping:\n"
                "\tva = start_iova;\n"
                "\tfor_each_sg(sgt->sgl, sg, count, i) {\n"
                "\t\tlen = PAGE_ALIGN(sg->offset + sg->length);\n"
                "\t\tiommu_unmap(cb->iommu_domain, va, len);\n"
                "\t\tva += len;\n"
                "\t\tif (ipa3_ctx->wdi_map_cnt > 0)\n"
                "\t\t\tipa3_ctx->wdi_map_cnt--;\n"
                "\t}\n"
                "\treturn -EINVAL;\n"
                "}\n"
                "\n"
                "static void ipa_release_ap_smmu_mappings",
            ),
            (
                "static void ipa_save_uc_smmu_mapping_pa(int res_idx, phys_addr_t pa,\n"
                "\t\tunsigned long iova, size_t len)\n"
                "{\n"
                "\tIPADBG(\"--res_idx=%d pa=0x%pa iova=0x%lx sz=0x%zx\\n\", res_idx,\n"
                "\t\t&pa, iova, len);\n"
                "\twdi_res[res_idx].res = kzalloc(sizeof(*wdi_res[res_idx].res),\n",
                "static void ipa_save_uc_smmu_mapping_pa(int res_idx, phys_addr_t pa,\n"
                "\t\tunsigned long iova, size_t len)\n"
                "{\n"
                "\tif (res_idx < 0 || res_idx >= ARRAY_SIZE(wdi_res))\n"
                "\t\treturn;\n"
                "\tIPADBG(\"--res_idx=%d pa=0x%pa iova=0x%lx sz=0x%zx\\n\", res_idx,\n"
                "\t\t&pa, iova, len);\n"
                "\tkfree(wdi_res[res_idx].res);\n"
                "\twdi_res[res_idx].res = kzalloc(sizeof(*wdi_res[res_idx].res),\n",
            ),
            (
                "\tif (!sgt) {\n"
                "\t\tIPAERR(\"Bad parameters, scatter / gather list is NULL\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\twdi_res[res_idx].res = kcalloc(sgt->nents,\n",
                "\tif (!sgt || res_idx < 0 || res_idx >= ARRAY_SIZE(wdi_res)) {\n"
                "\t\tIPAERR(\"Bad parameters, scatter / gather list is NULL\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tkfree(wdi_res[res_idx].res);\n"
                "\twdi_res[res_idx].res = kcalloc(sgt->nents,\n",
            ),
            (
                "\tu32 gsi_db_reg_phs_addr_lsb;\n"
                "\tu32 gsi_db_reg_phs_addr_msb;\n"
                "\n"
                "\tipa_ep_idx = ipa3_get_ep_mapping(in->sys.client);\n"
                "\tif (ipa_ep_idx == -1) {\n"
                "\t\tIPAERR(\"fail to alloc EP.\\n\");\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\tu32 gsi_db_reg_phs_addr_lsb;\n"
                "\tu32 gsi_db_reg_phs_addr_msb;\n"
                "\n"
                "\tif (!in || !out) {\n"
                "\t\tIPAERR(\"NULL args\\n\");\n"
                "\t\tresult = -EINVAL;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\tipa_ep_idx = ipa3_get_ep_mapping(in->sys.client);\n"
                "\tif (ipa_ep_idx == -1) {\n"
                "\t\tIPAERR(\"fail to alloc EP.\\n\");\n"
                "\t\tgoto fail;\n"
                "\t}\n",
            ),
            (
                "int ipa3_disconnect_gsi_wdi_pipe(u32 clnt_hdl)\n"
                "{\n"
                "\tint result = 0;\n"
                "\tstruct ipa3_ep_context *ep;\n"
                "\n"
                "\tep = &ipa3_ctx->ep[clnt_hdl];\n",
                "int ipa3_disconnect_gsi_wdi_pipe(u32 clnt_hdl)\n"
                "{\n"
                "\tint result = 0;\n"
                "\tstruct ipa3_ep_context *ep;\n"
                "\n"
                "\tif (clnt_hdl >= ipa3_ctx->ipa_num_pipes)\n"
                "\t\treturn -EINVAL;\n"
                "\tep = &ipa3_ctx->ep[clnt_hdl];\n",
            ),
            (
                "\tipa_release_ap_smmu_mappings(clnt_hdl);\n",
                "\tipa_release_ap_smmu_mappings(ep->client);\n",
            ),
            (
                "\t\tcons_hdl = ipa3_get_ep_mapping(IPA_CLIENT_WLAN1_CONS);\n"
                "\t\tif (cons_hdl == IPA_EP_NOT_ALLOCATED) {\n"
                "\t\t\tIPAERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\t\tIPA_CLIENT_WLAN1_CONS);\n"
                "\t\t\tgoto gsi_timeout;\n"
                "\t\t}\n",
                "\t\tcons_hdl = ipa3_get_ep_mapping(IPA_CLIENT_WLAN1_CONS);\n"
                "\t\tif (cons_hdl == IPA_EP_NOT_ALLOCATED) {\n"
                "\t\t\tIPAERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\t\tIPA_CLIENT_WLAN1_CONS);\n"
                "\t\t\tresult = -EINVAL;\n"
                "\t\t\tgoto gsi_timeout;\n"
                "\t\t}\n",
            ),
            (
                "\t\tcons_hdl = ipa3_get_ep_mapping(IPA_CLIENT_WLAN1_CONS);\n"
                "\t\tif (cons_hdl == IPA_EP_NOT_ALLOCATED) {\n"
                "\t\t\tIPAERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\t\tIPA_CLIENT_WLAN1_CONS);\n"
                "\t\t\tgoto uc_timeout;\n"
                "\t\t}\n",
                "\t\tcons_hdl = ipa3_get_ep_mapping(IPA_CLIENT_WLAN1_CONS);\n"
                "\t\tif (cons_hdl == IPA_EP_NOT_ALLOCATED) {\n"
                "\t\t\tIPAERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\t\tIPA_CLIENT_WLAN1_CONS);\n"
                "\t\t\tresult = -EINVAL;\n"
                "\t\t\tgoto uc_timeout;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (IPA_CLIENT_IS_PROD(ep->client)) {\n"
                "\t\t\tsource_pipe_bitmask = 1 <<\n"
                "\t\t\t\tipa3_get_ep_mapping(ep->client);\n",
                "\t\tif (IPA_CLIENT_IS_PROD(ep->client)) {\n"
                "\t\t\tint src_ep = ipa3_get_ep_mapping(ep->client);\n"
                "\n"
                "\t\t\tif (src_ep >= 0 && src_ep < 32)\n"
                "\t\t\t\tsource_pipe_bitmask = 1U << src_ep;\n",
            ),
            (
                "\t\tif (ipa3_ctx->ipa_wdi2) {\n"
                "\t\t\tsource_pipe_bitmask = 1 <<\n"
                "\t\t\t\t\tipa3_get_ep_mapping(ep->client);\n",
                "\t\tif (ipa3_ctx->ipa_wdi2) {\n"
                "\t\t\tint src_ep = ipa3_get_ep_mapping(ep->client);\n"
                "\n"
                "\t\t\tif (src_ep >= 0 && src_ep < 32)\n"
                "\t\t\t\tsource_pipe_bitmask = 1U << src_ep;\n",
            ),
            (
                "fail_write_channel_scratch:\n"
                "\tipa_assert();\n"
                "\treturn result;\n",
                "fail_write_channel_scratch:\n"
                "\tipa_assert();\n"
                "\tIPA_ACTIVE_CLIENTS_DEC_EP(ipa3_get_client_mapping(clnt_hdl));\n"
                "\treturn result;\n",
            ),
        ],
    )

    # =========================================================================
    # 16. IPA WDI3 internal (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_wdi3_i.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_wdi3_i.c",
        "/* COS17_R4_IPA_WDI3_I_FIX */",
        "ipa_wdi3_i.c fix doorbell double-free, active-client leak, ep_rx->valid leak, enable/disable bounds, shift UB & stats NULL",
        [
            (
                "\tif (dma_mapping_error(ipa3_ctx->pdev, mem.phys_base)) {\n"
                "\t\tIPAERR(\"failed to do dma mapping\\n\");\n"
                "\t\tkfree(mem.base);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\tif (dma_mapping_error(ipa3_ctx->pdev, mem.phys_base)) { /* COS17_R4_IPA_WDI3_I_FIX */\n"
                "\t\tIPAERR(\"failed to do dma mapping\\n\");\n"
                "\t\tep_ctx->tr_doorbel_va = NULL;\n"
                "\t\tep_ctx->tr_doorbel_phy = 0;\n"
                "\t\tkfree(mem.base);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\tif (result != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"gsi_write_channel_scratch failed %d\\n\",\n"
                "\t\tresult);\n"
                "\t\tdma_unmap_single(ipa3_ctx->pdev, ep_ctx->tr_doorbel_phy, sizeof(int), DMA_BIDIRECTIONAL);\n"
                "\t\tkfree(mem.base);\n"
                "\t\treturn result;\n"
                "\t}\n",
                "\tif (result != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"gsi_write_channel_scratch failed %d\\n\",\n"
                "\t\tresult);\n"
                "\t\tdma_unmap_single(ipa3_ctx->pdev, ep_ctx->tr_doorbel_phy, sizeof(int), DMA_BIDIRECTIONAL);\n"
                "\t\tep_ctx->tr_doorbel_va = NULL;\n"
                "\t\tep_ctx->tr_doorbel_phy = 0;\n"
                "\t\tkfree(mem.base);\n"
                "\t\treturn result;\n"
                "\t}\n",
            ),
            (
                "\t\t\tif (ipa3_uc_setup_event_ring())\t{\n"
                "\t\t\t\tIPAERR(\"failed to set uc_event ring\\n\");\n"
                "\t\t\t\treturn -EFAULT;\n"
                "\t\t\t}\n",
                "\t\t\tif (ipa3_uc_setup_event_ring())\t{\n"
                "\t\t\t\tIPAERR(\"failed to set uc_event ring\\n\");\n"
                "\t\t\t\tresult = -EFAULT;\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (result) {\n"
                "\t\tIPAERR(\"disable data path failed res=%d clnt=%d.\\n\", result,\n"
                "\t\t\tipa_ep_idx_rx);\n"
                "\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\tif (result) {\n"
                "\t\tIPAERR(\"disable data path failed res=%d clnt=%d.\\n\", result,\n"
                "\t\t\tipa_ep_idx_rx);\n"
                "\t\tep_rx->valid = 0;\n"
                "\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\tif (ipa3_ctx->gsi_wdi_db_polling) {\n"
                "\t\tIPADBG(\"gsi_wdi_db_polling enabled, free and unmap ddr addr\\n\");\n"
                "\t\tdma_unmap_single(ipa3_ctx->pdev, ep_tx->tr_doorbel_phy, sizeof(int), DMA_BIDIRECTIONAL);\n"
                "\t\tdma_unmap_single(ipa3_ctx->pdev, ep_rx->tr_doorbel_phy, sizeof(int), DMA_BIDIRECTIONAL);\n"
                "\t\tkfree(ep_tx->tr_doorbel_va);\n"
                "\t\tkfree(ep_rx->tr_doorbel_va);\n"
                "\t}\n",
                "\tif (ipa3_ctx->gsi_wdi_db_polling) {\n"
                "\t\tIPADBG(\"gsi_wdi_db_polling enabled, free and unmap ddr addr\\n\");\n"
                "\t\tif (ep_tx->tr_doorbel_va) {\n"
                "\t\t\tdma_unmap_single(ipa3_ctx->pdev, ep_tx->tr_doorbel_phy, sizeof(int), DMA_BIDIRECTIONAL);\n"
                "\t\t\tkfree(ep_tx->tr_doorbel_va);\n"
                "\t\t\tep_tx->tr_doorbel_va = NULL;\n"
                "\t\t\tep_tx->tr_doorbel_phy = 0;\n"
                "\t\t}\n"
                "\t\tif (ep_rx->tr_doorbel_va) {\n"
                "\t\t\tdma_unmap_single(ipa3_ctx->pdev, ep_rx->tr_doorbel_phy, sizeof(int), DMA_BIDIRECTIONAL);\n"
                "\t\t\tkfree(ep_rx->tr_doorbel_va);\n"
                "\t\t\tep_rx->tr_doorbel_va = NULL;\n"
                "\t\t\tep_rx->tr_doorbel_phy = 0;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tIPADBG(\"ep_tx = %d\\n\", ipa_ep_idx_tx);\n"
                "\tIPADBG(\"ep_rx = %d\\n\", ipa_ep_idx_rx);\n"
                "\n"
                "\tep_tx = &ipa3_ctx->ep[ipa_ep_idx_tx];\n"
                "\tep_rx = &ipa3_ctx->ep[ipa_ep_idx_rx];\n",
                "\tIPADBG(\"ep_tx = %d\\n\", ipa_ep_idx_tx);\n"
                "\tIPADBG(\"ep_rx = %d\\n\", ipa_ep_idx_rx);\n"
                "\n"
                "\tif (ipa_ep_idx_tx < 0 || ipa_ep_idx_tx >= IPA3_MAX_NUM_PIPES ||\n"
                "\t    ipa_ep_idx_rx < 0 || ipa_ep_idx_rx >= IPA3_MAX_NUM_PIPES) {\n"
                "\t\tIPAERR(\"invalid ipa ep index\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tep_tx = &ipa3_ctx->ep[ipa_ep_idx_tx];\n"
                "\tep_rx = &ipa3_ctx->ep[ipa_ep_idx_rx];\n",
            ),
            (
                "\t/* wdi3 only support over gsi */\n"
                "\tif (!ipa3_ctx->ipa_wdi3_over_gsi) {\n"
                "\t\tIPAERR(\"wdi3 over uc offload not supported\");\n"
                "\t\tWARN_ON(1);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\n"
                "\tIPA_ACTIVE_CLIENTS_INC_SIMPLE();\n",
                "\t/* wdi3 only support over gsi */\n"
                "\tif (!ipa3_ctx->ipa_wdi3_over_gsi) {\n"
                "\t\tIPAERR(\"wdi3 over uc offload not supported\");\n"
                "\t\tWARN_ON(1);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\n"
                "\tif (ipa_ep_idx_tx < 0 || ipa_ep_idx_tx >= IPA3_MAX_NUM_PIPES ||\n"
                "\t    ipa_ep_idx_rx < 0 || ipa_ep_idx_rx >= IPA3_MAX_NUM_PIPES) {\n"
                "\t\tIPAERR(\"invalid ipa ep index\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tIPA_ACTIVE_CLIENTS_INC_SIMPLE();\n",
            ),
            (
                "\tep = &ipa3_ctx->ep[ipa_ep_idx_rx];\n"
                "\tif (IPA_CLIENT_IS_PROD(ep->client)) {\n"
                "\t\tsource_pipe_bitmask = 1 <<\n"
                "\t\t\tipa3_get_ep_mapping(ep->client);\n",
                "\tep = &ipa3_ctx->ep[ipa_ep_idx_rx];\n"
                "\tif (IPA_CLIENT_IS_PROD(ep->client)) {\n"
                "\t\tint src_ep = ipa3_get_ep_mapping(ep->client);\n"
                "\n"
                "\t\tif (src_ep >= 0 && src_ep < 32)\n"
                "\t\t\tsource_pipe_bitmask = 1U << src_ep;\n",
            ),
            (
                "\tif (!ipa3_ctx->wdi3_ctx.dbg_stats.uc_dbg_stats_mmio) {\n"
                "\t\tIPAERR(\"bad NULL parms for wdi3_gsi_stats\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!stats || !ipa3_ctx->wdi3_ctx.dbg_stats.uc_dbg_stats_mmio) {\n"
                "\t\tIPAERR(\"bad NULL parms for wdi3_gsi_stats\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 17. IPA WiGig internal (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_wigig_i.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_wigig_i.c",
        "/* COS17_R4_IPA_WIGIG_I_FIX */",
        "ipa_wigig_i.c fix SMMU rollback rc overwrite, unmap-not-found, ilog2(0), ep->valid leak, MSI unwind bypass, shift UB & msg leak",
        [
            (
                "\t\t\t\tfor (i--; i >= 0; i--) {\n"
                "\t\t\t\t\tresult = ipa3_smmu_map_peer_buff(\n",
                "\t\t\t\tfor (i--; i >= 0; i--) { /* COS17_R4_IPA_WIGIG_I_FIX */\n"
                "\t\t\t\t\tipa3_smmu_map_peer_buff(\n",
            ),
            (
                "\tIPADBG(\"new page found %pa, map and add to list CB %d\\n\", &phys_addr,\n"
                "\t\tcb_type);\n",
                "\tif (!map) {\n"
                "\t\tIPAERR(\"page %pa not found for unmap CB %d\\n\", &phys_addr, cb_type);\n"
                "\t\tresult = -EINVAL;\n"
                "\t\tgoto finish;\n"
                "\t}\n"
                "\tIPADBG(\"new page found %pa, map and add to list CB %d\\n\", &phys_addr,\n"
                "\t\tcb_type);\n",
            ),
            (
                "\tIPADBG(\"new page found 0x%llX, map and add to list\\n\", iova);\n",
                "\tif (!map) {\n"
                "\t\tIPAERR(\"ring 0x%llX not found for unmap\\n\", iova);\n"
                "\t\tresult = -EINVAL;\n"
                "\t\tgoto finish;\n"
                "\t}\n"
                "\tIPADBG(\"new page found 0x%llX, map and add to list\\n\", iova);\n",
            ),
            (
                "\t\t\tgsi_scratch.rx_11ad.fixed_data_buffer_size_pow_2 =\n"
                "\t\t\t\tilog2(rx_dbuff_smmu->data_buffer_size);\n",
                "\t\t\tgsi_scratch.rx_11ad.fixed_data_buffer_size_pow_2 =\n"
                "\t\t\t\trx_dbuff_smmu->data_buffer_size ?\n"
                "\t\t\t\tilog2(rx_dbuff_smmu->data_buffer_size) : 0;\n",
            ),
            (
                "\t\t\tgsi_scratch.rx_11ad.fixed_data_buffer_size_pow_2 =\n"
                "\t\t\t\tilog2(rx_dbuff->data_buffer_size);\n",
                "\t\t\tgsi_scratch.rx_11ad.fixed_data_buffer_size_pow_2 =\n"
                "\t\t\t\trx_dbuff->data_buffer_size ?\n"
                "\t\t\t\tilog2(rx_dbuff->data_buffer_size) : 0;\n",
            ),
            (
                "\t*parent = wigig_dent;\n"
                "\n"
                "\tipa_ep_idx = ipa_get_ep_mapping(rx_client);\n",
                "\tif (!in || !parent)\n"
                "\t\treturn -EINVAL;\n"
                "\t*parent = wigig_dent;\n"
                "\n"
                "\tipa_ep_idx = ipa_get_ep_mapping(rx_client);\n",
            ),
            (
                "\tif (result) {\n"
                "\t\tIPAERR(\"disable data path failed res=%d clnt=%d.\\n\", result,\n"
                "\t\t\tipa_ep_idx);\n"
                "\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\tif (result) {\n"
                "\t\tIPAERR(\"disable data path failed res=%d clnt=%d.\\n\", result,\n"
                "\t\t\tipa_ep_idx);\n"
                "\t\tep->valid = 0;\n"
                "\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\t\t\tIPAERR(\n"
                "\t\t\t\"data_buffers_base_address_msb is over the 8 bit limit (0x%llX)\\n\",\n"
                "\t\t\t(unsigned long long)dbuff_smmu->data_buffer_base_iova);\n"
                "\t\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tif (dbuff_smmu->data_buffer_size >> 16) {\n"
                "\t\t\tIPAERR(\n"
                "\t\t\t\t\"data_buffer_size is over the 16 bit limit (%d)\\n\"\n"
                "\t\t\t\t, dbuff_smmu->data_buffer_size);\n"
                "\t\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
                "\t\t\tIPAERR(\n"
                "\t\t\t\"data_buffers_base_address_msb is over the 8 bit limit (0x%llX)\\n\",\n"
                "\t\t\t(unsigned long long)dbuff_smmu->data_buffer_base_iova);\n"
                "\t\t\tep->valid = 0;\n"
                "\t\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tif (dbuff_smmu->data_buffer_size >> 16) {\n"
                "\t\t\tIPAERR(\n"
                "\t\t\t\t\"data_buffer_size is over the 16 bit limit (%d)\\n\"\n"
                "\t\t\t\t, dbuff_smmu->data_buffer_size);\n"
                "\t\t\tep->valid = 0;\n"
                "\t\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\tIPAERR(\n"
                "\t\t\t\t\"data_buffers_base_address_msb is over the 8 bit limit (0x%pa)\\n\"\n"
                "\t\t\t\t, &input->dbuff.data_buffer_base_pa);\n"
                "\t\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\t\treturn -EFAULT;\n",
                "\t\t\tIPAERR(\n"
                "\t\t\t\t\"data_buffers_base_address_msb is over the 8 bit limit (0x%pa)\\n\"\n"
                "\t\t\t\t, &input->dbuff.data_buffer_base_pa);\n"
                "\t\t\tep->valid = 0;\n"
                "\t\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\t\treturn -EFAULT;\n",
            ),
            (
                "fail_command:\n"
                "\tdma_free_coherent(ipa3_ctx->uc_pdev,\n"
                "\t\tcmd.size,\n"
                "\t\tcmd.base, cmd.phys_base);\n"
                "\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "fail_alloc:\n",
                "fail_command:\n"
                "\tdma_free_coherent(ipa3_ctx->uc_pdev,\n"
                "\t\tcmd.size,\n"
                "\t\tcmd.base, cmd.phys_base);\n"
                "\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\tif (ipa3_ctx->s1_bypass_arr[IPA_SMMU_CB_UC])\n"
                "\t\tgoto fail;\n"
                "fail_alloc:\n",
            ),
            (
                "\tif (IPA_CLIENT_IS_PROD(ep->client)) {\n"
                "\t\tsource_pipe_bitmask = 1 << ipa_ep_idx;\n",
                "\tif (IPA_CLIENT_IS_PROD(ep->client) && ipa_ep_idx < 32) {\n"
                "\t\tsource_pipe_bitmask = 1U << ipa_ep_idx;\n",
            ),
            (
                "\twlan_msg = kzalloc(sizeof(*wlan_msg), GFP_KERNEL);\n"
                "\tif (wlan_msg == NULL)\n"
                "\t\treturn -ENOMEM;\n"
                "\tstrlcpy(wlan_msg->name, netdev_name, IPA_RESOURCE_NAME_MAX);\n"
                "\tmemcpy(wlan_msg->mac_addr, mac, IPA_MAC_ADDR_SIZE);\n"
                "\tmsg_meta.msg_len = sizeof(struct ipa_wlan_msg);\n"
                "\tmsg_meta.msg_type = msg_type;\n"
                "\n"
                "\tIPADBG(\"send msg type:%d, len:%d, buff %pK\", msg_meta.msg_type,\n"
                "\t\tmsg_meta.msg_len, wlan_msg);\n"
                "\tret = ipa_send_msg(&msg_meta, wlan_msg, ipa_wigig_free_msg);\n",
                "\tif (!netdev_name || !mac)\n"
                "\t\treturn -EINVAL;\n"
                "\twlan_msg = kzalloc(sizeof(*wlan_msg), GFP_KERNEL);\n"
                "\tif (wlan_msg == NULL)\n"
                "\t\treturn -ENOMEM;\n"
                "\tstrlcpy(wlan_msg->name, netdev_name, IPA_RESOURCE_NAME_MAX);\n"
                "\tmemcpy(wlan_msg->mac_addr, mac, IPA_MAC_ADDR_SIZE);\n"
                "\tmsg_meta.msg_len = sizeof(struct ipa_wlan_msg);\n"
                "\tmsg_meta.msg_type = msg_type;\n"
                "\n"
                "\tIPADBG(\"send msg type:%d, len:%d, buff %pK\", msg_meta.msg_type,\n"
                "\t\tmsg_meta.msg_len, wlan_msg);\n"
                "\tret = ipa_send_msg(&msg_meta, wlan_msg, ipa_wigig_free_msg);\n"
                "\tif (ret)\n"
                "\t\tkfree(wlan_msg);\n",
            ),
            (
                "\twigig_msg = kzalloc(sizeof(struct ipa_wigig_msg), GFP_KERNEL);\n"
                "\tif (wigig_msg == NULL)\n"
                "\t\treturn -ENOMEM;\n"
                "\tstrlcpy(wigig_msg->name, netdev_name, IPA_RESOURCE_NAME_MAX);\n"
                "\tmemcpy(wigig_msg->client_mac_addr, mac, IPA_MAC_ADDR_SIZE);\n"
                "\tif (msg_type == WIGIG_CLIENT_CONNECT)\n"
                "\t\twigig_msg->u.ipa_client = client;\n"
                "\telse\n"
                "\t\twigig_msg->u.to_wigig = to_wigig;\n"
                "\n"
                "\tmsg_meta.msg_type = msg_type;\n"
                "\tmsg_meta.msg_len = sizeof(struct ipa_wigig_msg);\n"
                "\n"
                "\tIPADBG(\"send msg type:%d, len:%d, buff %pK\", msg_meta.msg_type,\n"
                "\t\tmsg_meta.msg_len, wigig_msg);\n"
                "\tret = ipa_send_msg(&msg_meta, wigig_msg, ipa_wigig_free_msg);\n",
                "\tif (!netdev_name || !mac)\n"
                "\t\treturn -EINVAL;\n"
                "\twigig_msg = kzalloc(sizeof(struct ipa_wigig_msg), GFP_KERNEL);\n"
                "\tif (wigig_msg == NULL)\n"
                "\t\treturn -ENOMEM;\n"
                "\tstrlcpy(wigig_msg->name, netdev_name, IPA_RESOURCE_NAME_MAX);\n"
                "\tmemcpy(wigig_msg->client_mac_addr, mac, IPA_MAC_ADDR_SIZE);\n"
                "\tif (msg_type == WIGIG_CLIENT_CONNECT)\n"
                "\t\twigig_msg->u.ipa_client = client;\n"
                "\telse\n"
                "\t\twigig_msg->u.to_wigig = to_wigig;\n"
                "\n"
                "\tmsg_meta.msg_type = msg_type;\n"
                "\tmsg_meta.msg_len = sizeof(struct ipa_wigig_msg);\n"
                "\n"
                "\tIPADBG(\"send msg type:%d, len:%d, buff %pK\", msg_meta.msg_type,\n"
                "\t\tmsg_meta.msg_len, wigig_msg);\n"
                "\tret = ipa_send_msg(&msg_meta, wigig_msg, ipa_wigig_free_msg);\n"
                "\tif (ret)\n"
                "\t\tkfree(wigig_msg);\n",
            ),
        ],
    )

    # =========================================================================
    # 18. IPAHAL Flt/RT (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipahal/ipahal_fltrt.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipahal/ipahal_fltrt.c",
        "/* COS17_R4_IPAHAL_FLTRT_FIX */",
        "ipahal_fltrt.c fix TCP_SYN_L2TP ihl_meq32 slot overwrite, duplicate TCP_SYN_L2TP rng16 block, empty_fltrt_tbl dangling ptr & u8 < 0",
        [
            (
                "\t\t/* populate TCP SYN eq */\n"
                "\t\tif (attrib->ether_type == 0x0800) {\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32].offset = 54;\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32].mask =\n"
                "\t\t\t\t0x20000;\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32].value =\n"
                "\t\t\t\t0x20000;\n"
                "\t\t} else {\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32].offset = 74;\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32].mask =\n"
                "\t\t\t\t0x20000;\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32].value =\n"
                "\t\t\t\t0x20000;\n"
                "\t\t}\n"
                "\t\tihl_ofst_meq32 += 2;\n",
                "\t\t/* populate TCP SYN eq */ /* COS17_R4_IPAHAL_FLTRT_FIX */\n"
                "\t\tif (attrib->ether_type == 0x0800) {\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32 + 1].offset = 54;\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32 + 1].mask =\n"
                "\t\t\t\t0x20000;\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32 + 1].value =\n"
                "\t\t\t\t0x20000;\n"
                "\t\t} else {\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32 + 1].offset = 74;\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32 + 1].mask =\n"
                "\t\t\t\t0x20000;\n"
                "\t\t\teq_atrb->ihl_offset_meq_32[ihl_ofst_meq32 + 1].value =\n"
                "\t\t\t\t0x20000;\n"
                "\t\t}\n"
                "\t\tihl_ofst_meq32 += 2;\n",
            ),
            (
                "\tif (attrib->attrib_mask & IPA_FLT_TCP_SYN_L2TP) {\n"
                "\t\tif (IPA_IS_RAN_OUT_OF_EQ(ipa3_0_ihl_ofst_rng16,\n"
                "\t\t\t\tihl_ofst_rng16)) {\n"
                "\t\t\tIPAHAL_ERR(\"ran out of ihl_rng16 eq\\n\");\n"
                "\t\t\treturn -EPERM;\n"
                "\t\t}\n"
                "\t\t*en_rule |= IPA_GET_RULE_EQ_BIT_PTRN(\n"
                "\t\t\tipa3_0_ihl_ofst_rng16[ihl_ofst_rng16]);\n"
                "\t\tif (attrib->ether_type == 0x0800) {\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].offset\n"
                "\t\t\t\t= 21;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_low\n"
                "\t\t\t\t= 0x0045;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_high\n"
                "\t\t\t\t= 0x0045;\n"
                "\t\t} else {\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].offset =\n"
                "\t\t\t\t20;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_low\n"
                "\t\t\t\t= attrib->ether_type;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_high\n"
                "\t\t\t\t= attrib->ether_type;\n"
                "\t\t}\n"
                "\t\tihl_ofst_rng16++;\n"
                "\t}\n"
                "\n"
                "\tif (attrib->attrib_mask & IPA_FLT_TCP_SYN_L2TP) {\n"
                "\t\tif (IPA_IS_RAN_OUT_OF_EQ(ipa3_0_ihl_ofst_rng16,\n"
                "\t\t\t\tihl_ofst_rng16)) {\n"
                "\t\t\tIPAHAL_ERR_RL(\"ran out of ihl_rng16 eq\\n\");\n"
                "\t\t\treturn -EPERM;\n"
                "\t\t}\n"
                "\t\t*en_rule |= IPA_GET_RULE_EQ_BIT_PTRN(\n"
                "\t\t\tipa3_0_ihl_ofst_rng16[ihl_ofst_rng16]);\n"
                "\t\tif (attrib->ether_type == 0x0800) {\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].offset\n"
                "\t\t\t\t= 21;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_low\n"
                "\t\t\t\t= 0x0045;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_high\n"
                "\t\t\t\t= 0x0045;\n"
                "\t\t} else {\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].offset =\n"
                "\t\t\t\t20;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_low\n"
                "\t\t\t\t= attrib->ether_type;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_high\n"
                "\t\t\t\t= attrib->ether_type;\n"
                "\t\t}\n"
                "\t\tihl_ofst_rng16++;\n"
                "\t}\n",
                "\tif (attrib->attrib_mask & IPA_FLT_TCP_SYN_L2TP) {\n"
                "\t\tif (IPA_IS_RAN_OUT_OF_EQ(ipa3_0_ihl_ofst_rng16,\n"
                "\t\t\t\tihl_ofst_rng16)) {\n"
                "\t\t\tIPAHAL_ERR_RL(\"ran out of ihl_rng16 eq\\n\");\n"
                "\t\t\treturn -EPERM;\n"
                "\t\t}\n"
                "\t\t*en_rule |= IPA_GET_RULE_EQ_BIT_PTRN(\n"
                "\t\t\tipa3_0_ihl_ofst_rng16[ihl_ofst_rng16]);\n"
                "\t\tif (attrib->ether_type == 0x0800) {\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].offset\n"
                "\t\t\t\t= 21;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_low\n"
                "\t\t\t\t= 0x0045;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_high\n"
                "\t\t\t\t= 0x0045;\n"
                "\t\t} else {\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].offset =\n"
                "\t\t\t\t20;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_low\n"
                "\t\t\t\t= attrib->ether_type;\n"
                "\t\t\teq_atrb->ihl_offset_range_16[ihl_ofst_rng16].range_high\n"
                "\t\t\t\t= attrib->ether_type;\n"
                "\t\t}\n"
                "\t\tihl_ofst_rng16++;\n"
                "\t}\n",
            ),
            (
                "clear_empty_tbl:\n"
                "\tdma_free_coherent(ipahal_ctx->ipa_pdev, mem->size, mem->base,\n"
                "\t\tmem->phys_base);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "void ipahal_fltrt_destroy(void)\n"
                "{\n"
                "\tIPAHAL_DBG(\"Entry\\n\");\n"
                "\n"
                "\tif (ipahal_ctx && ipahal_ctx->empty_fltrt_tbl.base)\n"
                "\t\tdma_free_coherent(ipahal_ctx->ipa_pdev,\n"
                "\t\t\tipahal_ctx->empty_fltrt_tbl.size,\n"
                "\t\t\tipahal_ctx->empty_fltrt_tbl.base,\n"
                "\t\t\tipahal_ctx->empty_fltrt_tbl.phys_base);\n"
                "}\n",
                "clear_empty_tbl:\n"
                "\tdma_free_coherent(ipahal_ctx->ipa_pdev, mem->size, mem->base,\n"
                "\t\tmem->phys_base);\n"
                "\tmem->base = NULL;\n"
                "\tmem->phys_base = 0;\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "void ipahal_fltrt_destroy(void)\n"
                "{\n"
                "\tIPAHAL_DBG(\"Entry\\n\");\n"
                "\n"
                "\tif (ipahal_ctx && ipahal_ctx->empty_fltrt_tbl.base) {\n"
                "\t\tdma_free_coherent(ipahal_ctx->ipa_pdev,\n"
                "\t\t\tipahal_ctx->empty_fltrt_tbl.size,\n"
                "\t\t\tipahal_ctx->empty_fltrt_tbl.base,\n"
                "\t\t\tipahal_ctx->empty_fltrt_tbl.phys_base);\n"
                "\t\tipahal_ctx->empty_fltrt_tbl.base = NULL;\n"
                "\t\tipahal_ctx->empty_fltrt_tbl.phys_base = 0;\n"
                "\t}\n"
                "}\n",
            ),
            (
                "bool ipahal_is_rule_cnt_id_valid(u8 cnt_id)\n"
                "{\n"
                "\tif (cnt_id < 0 || cnt_id > IPA_FLT_RT_HW_COUNTER)\n"
                "\t\treturn false;\n"
                "\treturn true;\n"
                "}\n",
                "bool ipahal_is_rule_cnt_id_valid(u8 cnt_id)\n"
                "{\n"
                "\tif (cnt_id > IPA_FLT_RT_HW_COUNTER)\n"
                "\t\treturn false;\n"
                "\treturn true;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 19. IPAHAL HW Stats (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipahal/ipahal_hw_stats.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipahal/ipahal_hw_stats.c",
        "/* COS17_R4_IPAHAL_HW_STATS_FIX */",
        "ipahal_hw_stats.c fix flt_rt header loop bound (start_entry + hdr_entries), rule_idx bounds & NULL callback/ctx guards",
        [
            (
                "\tfor (i = start_entry; i < hdr_entries; i++) {\n",
                "\tfor (i = start_entry; i < start_entry + hdr_entries; i++) { /* COS17_R4_IPAHAL_HW_STATS_FIX */\n",
            ),
            (
                "\tif (rule_idx >= IPAHAL_MAX_RULE_ID_32) {\n"
                "\t\tIPAHAL_ERR(\"invalid rule_id %d\\n\", in->rule_id);\n"
                "\t\treturn -EPERM;\n"
                "\t}\n",
                "\tif (rule_idx < 0 || rule_idx >= IPAHAL_MAX_RULE_ID_32) {\n"
                "\t\tIPAHAL_ERR(\"invalid rule_id %d\\n\", in->rule_id);\n"
                "\t\treturn -EPERM;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = IPAHAL_MAX_RULE_ID_32 - 1; i >= 0; i--) {\n",
                "\tfor (i = IPAHAL_MAX_RULE_ID_32 - 1; i >= start_entry; i--) {\n",
            ),
            (
                "\treturn ipahal_hw_stats_objs[ipahal_ctx->hw_type][type].get_offset(\n"
                "\t\tparams, out);\n",
                "\tif (!ipahal_ctx ||\n"
                "\t    !ipahal_hw_stats_objs[ipahal_ctx->hw_type][type].get_offset)\n"
                "\t\treturn -EFAULT;\n"
                "\treturn ipahal_hw_stats_objs[ipahal_ctx->hw_type][type].get_offset(\n"
                "\t\tparams, out);\n",
            ),
            (
                "\thw_obj_ptr = &ipahal_hw_stats_objs[ipahal_ctx->hw_type][type];\n"
                "\treturn hw_obj_ptr->generate_init_pyld(params, is_atomic_ctx);\n",
                "\tif (!ipahal_ctx || !params)\n"
                "\t\treturn NULL;\n"
                "\thw_obj_ptr = &ipahal_hw_stats_objs[ipahal_ctx->hw_type][type];\n"
                "\tif (!hw_obj_ptr->generate_init_pyld)\n"
                "\t\treturn NULL;\n"
                "\treturn hw_obj_ptr->generate_init_pyld(params, is_atomic_ctx);\n",
            ),
            (
                "\treturn ipahal_hw_stats_objs[ipahal_ctx->hw_type][type].parse_stats(\n"
                "\t\tinit_params, raw_stats, parsed_stats);\n",
                "\tif (!ipahal_ctx ||\n"
                "\t    !ipahal_hw_stats_objs[ipahal_ctx->hw_type][type].parse_stats)\n"
                "\t\treturn -EFAULT;\n"
                "\treturn ipahal_hw_stats_objs[ipahal_ctx->hw_type][type].parse_stats(\n"
                "\t\tinit_params, raw_stats, parsed_stats);\n",
            ),
        ],
    )

    # =========================================================================
    # 20. RMNET CTL IPA (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/rmnet_ctl_ipa.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/rmnet_ctl_ipa.c",
        "/* COS17_R4_RMNET_CTL_IPA_FIX */",
        "rmnet_ctl_ipa.c fix NULL ready_cb/ctx/skb, teardown PIPE_READY stop_cb abort & dead IPAERR, and EPIPE PM deactivate",
        [
            (
                "\tif (rmnet_ctl_ipa3_ctx->state == IPA_RMNET_CTL_NOT_REG) {\n"
                "\t\trmnet_ctl_ipa3_ctx->state = IPA_RMNET_CTL_REGD;\n"
                "\t} else {\n"
                "\t\t(*ipa_rmnet_ctl_ready_cb)(user_data1);\n"
                "\t\trmnet_ctl_ipa3_ctx->state = IPA_RMNET_CTL_START;\n"
                "\t}\n",
                "\tif (rmnet_ctl_ipa3_ctx->state == IPA_RMNET_CTL_NOT_REG) { /* COS17_R4_RMNET_CTL_IPA_FIX */\n"
                "\t\trmnet_ctl_ipa3_ctx->state = IPA_RMNET_CTL_REGD;\n"
                "\t} else {\n"
                "\t\tif (ipa_rmnet_ctl_ready_cb)\n"
                "\t\t\t(*ipa_rmnet_ctl_ready_cb)(user_data1);\n"
                "\t\trmnet_ctl_ipa3_ctx->state = IPA_RMNET_CTL_START;\n"
                "\t}\n",
            ),
            (
                "int ipa3_setup_apps_low_lat_cons_pipe(void)\n"
                "{\n"
                "\tstruct ipa_sys_connect_params *ipa_low_lat_ep_cfg;\n"
                "\tint ret = 0;\n"
                "\tint ep_idx;\n"
                "\n"
                "\tif (!ipa3_ctx->rmnet_ctl_enable) {\n",
                "int ipa3_setup_apps_low_lat_cons_pipe(void)\n"
                "{\n"
                "\tstruct ipa_sys_connect_params *ipa_low_lat_ep_cfg;\n"
                "\tint ret = 0;\n"
                "\tint ep_idx;\n"
                "\n"
                "\tif (!ipa3_ctx || !rmnet_ctl_ipa3_ctx || !ipa3_ctx->rmnet_ctl_enable) {\n",
            ),
            (
                "int ipa3_setup_apps_low_lat_prod_pipe(void)\n"
                "{\n"
                "\tstruct ipa_sys_connect_params *ipa_low_lat_ep_cfg;\n"
                "\tint ret = 0;\n"
                "\tint ep_idx;\n"
                "\n"
                "\tif (!ipa3_ctx->rmnet_ctl_enable) {\n",
                "int ipa3_setup_apps_low_lat_prod_pipe(void)\n"
                "{\n"
                "\tstruct ipa_sys_connect_params *ipa_low_lat_ep_cfg;\n"
                "\tint ret = 0;\n"
                "\tint ep_idx;\n"
                "\n"
                "\tif (!ipa3_ctx || !rmnet_ctl_ipa3_ctx || !ipa3_ctx->rmnet_ctl_enable) {\n",
            ),
            (
                "int ipa3_teardown_apps_low_lat_pipes(void)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (rmnet_ctl_ipa3_ctx->state != IPA_RMNET_CTL_PIPE_READY &&\n"
                "\t\trmnet_ctl_ipa3_ctx->state != IPA_RMNET_CTL_START &&\n"
                "\t\trmnet_ctl_ipa3_ctx->pipe_state == IPA_RMNET_CTL_PIPE_NOT_READY) {\n"
                "\t\tIPAERR(\"rmnet_ctl in bad state %d\\n\",\n"
                "\t\t\trmnet_ctl_ipa3_ctx->state);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\tif (rmnet_ctl_ipa3_ctx->pipe_state == IPA_RMNET_CTL_PIPE_READY ||\n"
                "\t\trmnet_ctl_ipa3_ctx->state == IPA_RMNET_CTL_START) {\n"
                "\t\tif (rmnet_ctl_ipa3_ctx->cb_info.stop_cb) {\n"
                "\t\t\t(*(rmnet_ctl_ipa3_ctx->cb_info.stop_cb))\n"
                "\t\t\t\t(rmnet_ctl_ipa3_ctx->cb_info.stop_cb_user_data);\n"
                "\t\t} else {\n"
                "\t\t\tIPAERR(\"Invalid stop_cb\\n\");\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tif (rmnet_ctl_ipa3_ctx->state == IPA_RMNET_CTL_PIPE_READY)\n"
                "\t\t\trmnet_ctl_ipa3_ctx->state = IPA_RMNET_CTL_NOT_REG;\n"
                "\t\telse\n"
                "\t\t\trmnet_ctl_ipa3_ctx->state = IPA_RMNET_CTL_REGD;\n"
                "\t}\n",
                "int ipa3_teardown_apps_low_lat_pipes(void)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!rmnet_ctl_ipa3_ctx)\n"
                "\t\treturn -EFAULT;\n"
                "\tif (rmnet_ctl_ipa3_ctx->state != IPA_RMNET_CTL_PIPE_READY &&\n"
                "\t\trmnet_ctl_ipa3_ctx->state != IPA_RMNET_CTL_START &&\n"
                "\t\trmnet_ctl_ipa3_ctx->pipe_state == IPA_RMNET_CTL_PIPE_NOT_READY) {\n"
                "\t\tIPAERR(\"rmnet_ctl in bad state %d\\n\",\n"
                "\t\t\trmnet_ctl_ipa3_ctx->state);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\tif (rmnet_ctl_ipa3_ctx->state == IPA_RMNET_CTL_PIPE_READY ||\n"
                "\t\trmnet_ctl_ipa3_ctx->state == IPA_RMNET_CTL_START) {\n"
                "\t\tif (rmnet_ctl_ipa3_ctx->cb_info.stop_cb) {\n"
                "\t\t\t(*(rmnet_ctl_ipa3_ctx->cb_info.stop_cb))\n"
                "\t\t\t\t(rmnet_ctl_ipa3_ctx->cb_info.stop_cb_user_data);\n"
                "\t\t} else if (rmnet_ctl_ipa3_ctx->state == IPA_RMNET_CTL_START) {\n"
                "\t\t\tIPAERR(\"Invalid stop_cb\\n\");\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tif (rmnet_ctl_ipa3_ctx->state == IPA_RMNET_CTL_PIPE_READY)\n"
                "\t\t\trmnet_ctl_ipa3_ctx->state = IPA_RMNET_CTL_NOT_REG;\n"
                "\t\telse\n"
                "\t\t\trmnet_ctl_ipa3_ctx->state = IPA_RMNET_CTL_REGD;\n"
                "\t}\n",
            ),
            (
                "\t\tif (ret < 0) {\n"
                "\t\t\treturn ret;\n"
                "\t\t\tIPAERR(\"Failed to teardown APPS->IPA low lat pipe\\n\");\n"
                "\t\t}\n",
                "\t\tif (ret < 0) {\n"
                "\t\t\tIPAERR(\"Failed to teardown APPS->IPA low lat pipe\\n\");\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!ipa3_ctx->rmnet_ctl_enable) {\n"
                "\t\tIPAERR(\"low lat pipe not supported\\n\");\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (!skb)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ipa3_ctx || !rmnet_ctl_ipa3_ctx || !ipa3_ctx->rmnet_ctl_enable) {\n"
                "\t\tIPAERR(\"low lat pipe not supported\\n\");\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\t\t\trmnet_ctl_ipa3_ctx->stats.tx_byte_dropped +=\n"
                "\t\t\t\tskb->len;\n"
                "\t\t\tspin_unlock_irqrestore(&rmnet_ctl_ipa3_ctx->tx_lock,\n"
                "\t\t\t\tflags);\n"
                "\t\t\tkfree_skb(skb);\n"
                "\t\t\treturn 0;\n",
                "\t\t\trmnet_ctl_ipa3_ctx->stats.tx_byte_dropped +=\n"
                "\t\t\t\tskb->len;\n"
                "\t\t\tif (atomic_read(&rmnet_ctl_ipa3_ctx->stats.outstanding_pkts) == 0)\n"
                "\t\t\t\tipa_pm_deferred_deactivate(rmnet_ctl_ipa3_ctx->rmnet_ctl_pm_hdl);\n"
                "\t\t\tspin_unlock_irqrestore(&rmnet_ctl_ipa3_ctx->tx_lock,\n"
                "\t\t\t\tflags);\n"
                "\t\t\tkfree_skb(skb);\n"
                "\t\t\treturn 0;\n",
            ),
        ],
    )
