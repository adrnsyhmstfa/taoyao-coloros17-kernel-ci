"""Per-folder kernel audit patches for techpack/datarmnet."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in techpack/datarmnet."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_genl.c",
        "/* COS17_RMNET_GENL_DIV0_SKB_FIX */",
        "rmnet_genl.c prevent do_div div-by-zero and nlmsg skb leak",
        [
            (
                "\t\t\t/* Compute bits per second */\n"
                "\t\t\tbyte_diff = (node_p->tx_bytes -\n"
                "\t\t\t\t     node_p->tx_bytes_last_query);\n"
                "\t\t\ttime_diff_ns = (pid_bps_resp_ptr->timestamp -\n"
                "\t\t\t\t\tnode_p->timstamp_last_query);\n\n"
                "\t\t\ttmp_bits = RMNET_GENL_BYTES_TO_BITS(byte_diff);\n"
                "\t\t\t/* Note that do_div returns remainder and the */\n"
                "\t\t\t/* numerator gets assigned the quotient */\n"
                "\t\t\t/* Since do_div takes the numerator as a reference, */\n"
                "\t\t\t/* a tmp_bits is used*/\n"
                "\t\t\tdo_div(tmp_bits, RMNET_GENL_NSEC_TO_SEC(time_diff_ns));\n"
                "\t\t\tnode_p->tx_bps = tmp_bits;",
                "\t\t\t/* Compute bits per second */ /* COS17_RMNET_GENL_DIV0_SKB_FIX */\n"
                "\t\t\tbyte_diff = (node_p->tx_bytes -\n"
                "\t\t\t\t     node_p->tx_bytes_last_query);\n"
                "\t\t\tif (pid_bps_resp_ptr->timestamp >\n"
                "\t\t\t    node_p->timstamp_last_query) {\n"
                "\t\t\t\tu64 time_diff_sec;\n\n"
                "\t\t\t\ttime_diff_ns = pid_bps_resp_ptr->timestamp -\n"
                "\t\t\t\t\t       node_p->timstamp_last_query;\n"
                "\t\t\t\ttime_diff_sec =\n"
                "\t\t\t\t\tRMNET_GENL_NSEC_TO_SEC(time_diff_ns);\n"
                "\t\t\t\tif (!time_diff_sec)\n"
                "\t\t\t\t\ttime_diff_sec = 1;\n"
                "\t\t\t\ttmp_bits = RMNET_GENL_BYTES_TO_BITS(byte_diff);\n"
                "\t\t\t\tdo_div(tmp_bits, time_diff_sec);\n"
                "\t\t\t\tnode_p->tx_bps = tmp_bits;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tnode_p->tx_bps = 0;\n"
                "\t\t\t}",
            ),
            (
                "\tif (!msg_head) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\trc = nla_put(skb, RMNET_CORE_GENL_ATTR_PID_BPS,\n"
                "\t\t     sizeof(struct rmnet_core_pid_bps_resp),\n"
                "\t\t     pid_bps_resp);\n"
                "\tif (rc != 0)\n"
                "\t\tgoto out;",
                "\tif (!msg_head) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tnlmsg_free(skb);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\trc = nla_put(skb, RMNET_CORE_GENL_ATTR_PID_BPS,\n"
                "\t\t     sizeof(struct rmnet_core_pid_bps_resp),\n"
                "\t\t     pid_bps_resp);\n"
                "\tif (rc != 0) {\n"
                "\t\tnlmsg_free(skb);\n"
                "\t\tgoto out;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_descriptor.c",
        "/* COS17_RMNET_DESC_ACK_DEINIT_FIX */",
        "rmnet_descriptor.c fix frag_send_ack skb init/bounds and deinit NULL check",
        [
            (
                "static void rmnet_frag_send_ack(struct rmnet_map_header *qmap,\n"
                "\t\t\t\tunsigned char type,\n"
                "\t\t\t\tstruct rmnet_port *port)\n"
                "{\n"
                "\tstruct rmnet_map_control_command *cmd;\n"
                "\tstruct net_device *dev = port->dev;\n"
                "\tstruct sk_buff *skb;\n"
                "\tu16 alloc_len = ntohs(qmap->pkt_len) + sizeof(*qmap);\n\n"
                "\tskb = alloc_skb(alloc_len, GFP_ATOMIC);\n"
                "\tif (!skb)\n"
                "\t\treturn;\n\n"
                "\tskb->protocol = htons(ETH_P_MAP);\n"
                "\tskb->dev = dev;\n\n"
                "\tcmd = rmnet_map_get_cmd_start(skb);\n"
                "\tcmd->cmd_type = type & 0x03;",
                "static void rmnet_frag_send_ack(struct rmnet_map_header *qmap,\n"
                "\t\t\t\tstruct rmnet_map_control_command *orig_cmd,\n"
                "\t\t\t\tunsigned char type,\n"
                "\t\t\t\tstruct rmnet_port *port)\n"
                "{\n"
                "\tstruct rmnet_map_control_command *cmd; /* COS17_RMNET_DESC_ACK_DEINIT_FIX */\n"
                "\tstruct net_device *dev = port->dev;\n"
                "\tstruct sk_buff *skb;\n"
                "\tu32 alloc_len = (u32)ntohs(qmap->pkt_len) + sizeof(*qmap);\n\n"
                "\tif (alloc_len < sizeof(*qmap) + sizeof(*cmd))\n"
                "\t\treturn;\n\n"
                "\tskb = alloc_skb(alloc_len, GFP_ATOMIC);\n"
                "\tif (!skb)\n"
                "\t\treturn;\n\n"
                "\tskb_put_zero(skb, alloc_len);\n"
                "\tmemcpy(skb->data, qmap, sizeof(*qmap));\n"
                "\tskb->protocol = htons(ETH_P_MAP);\n"
                "\tskb->dev = dev;\n\n"
                "\tcmd = rmnet_map_get_cmd_start(skb);\n"
                "\tmemcpy(cmd, orig_cmd, sizeof(*cmd));\n"
                "\tcmd->cmd_type = type & 0x03;",
            ),
            (
                "\tif (rc == RMNET_MAP_COMMAND_ACK)\n"
                "\t\trmnet_frag_send_ack(qmap, rc, port);",
                "\tif (rc == RMNET_MAP_COMMAND_ACK)\n"
                "\t\trmnet_frag_send_ack(qmap, cmd, rc, port);",
            ),
            (
                "void rmnet_descriptor_deinit(struct rmnet_port *port)\n"
                "{\n"
                "\tstruct rmnet_frag_descriptor_pool *pool;\n"
                "\tstruct rmnet_frag_descriptor *frag_desc, *tmp;\n\n"
                "\tpool = port->frag_desc_pool;\n\n"
                "\tlist_for_each_entry_safe(frag_desc, tmp, &pool->free_list, list) {\n"
                "\t\tkfree(frag_desc);\n"
                "\t\tpool->pool_size--;\n"
                "\t}\n\n"
                "\tkfree(pool);\n"
                "}",
                "void rmnet_descriptor_deinit(struct rmnet_port *port)\n"
                "{\n"
                "\tstruct rmnet_frag_descriptor_pool *pool;\n"
                "\tstruct rmnet_frag_descriptor *frag_desc, *tmp;\n\n"
                "\tpool = port->frag_desc_pool;\n"
                "\tif (!pool)\n"
                "\t\treturn;\n\n"
                "\tlist_for_each_entry_safe(frag_desc, tmp, &pool->free_list, list) {\n"
                "\t\tkfree(frag_desc);\n"
                "\t\tpool->pool_size--;\n"
                "\t}\n\n"
                "\tkfree(pool);\n"
                "\tport->frag_desc_pool = NULL;\n"
                "}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_config.c",
        "/* COS17_RMNET_CONFIG_ERR_CLEANUP_FIX */",
        "rmnet_config.c release rx_handler, dev_hold, and port on descriptor init failure",
        [
            (
                "\trc = rmnet_descriptor_init(port);\n"
                "\tif (rc) {\n"
                "\t\trmnet_descriptor_deinit(port);\n"
                "\t\treturn rc;\n"
                "\t}",
                "\trc = rmnet_descriptor_init(port);\n"
                "\tif (rc) { /* COS17_RMNET_CONFIG_ERR_CLEANUP_FIX */\n"
                "\t\tnetdev_rx_handler_unregister(real_dev);\n"
                "\t\trmnet_descriptor_deinit(port);\n"
                "\t\tkfree(port);\n"
                "\t\tdev_put(real_dev);\n"
                "\t\treturn rc;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_handlers.c",
        "/* COS17_RMNET_HANDLERS_PAD_UNDERFLOW_FIX */",
        "rmnet_handlers.c guard u16 pkt_len < pad underflow in QMAP ingress",
        [
            (
                "\tmux_id = qmap->mux_id;\n"
                "\tpad = qmap->pad_len;\n"
                "\tlen = ntohs(qmap->pkt_len) - pad;",
                "\tmux_id = qmap->mux_id; /* COS17_RMNET_HANDLERS_PAD_UNDERFLOW_FIX */\n"
                "\tpad = qmap->pad_len;\n"
                "\tif (ntohs(qmap->pkt_len) < pad)\n"
                "\t\tgoto free_skb;\n"
                "\tlen = ntohs(qmap->pkt_len) - pad;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_map_data.c",
        "/* COS17_RMNET_COAL_PKTLEN_UNDERFLOW_FIX */",
        "rmnet_map_data.c guard IPv4 ihl and coal pkt_len underflow",
        [
            (
                "\tif (iph->version == 4) {\n"
                "\t\tcoal_meta.ip_proto = 4;\n"
                "\t\tcoal_meta.ip_len = iph->ihl * 4;\n"
                "\t\tcoal_meta.trans_proto = iph->protocol;\n"
                "\t\tcoal_meta.ip_header = iph;\n\n"
                "\t\t/* Don't allow coalescing of any packets with IP options */\n"
                "\t\tif (iph->ihl != 5)\n"
                "\t\t\tgro = false;\n"
                "\t} else if (iph->version == 6) {",
                "\tif (iph->version == 4) { /* COS17_RMNET_COAL_PKTLEN_UNDERFLOW_FIX */\n"
                "\t\tcoal_meta.ip_proto = 4;\n"
                "\t\tcoal_meta.ip_len = iph->ihl * 4;\n"
                "\t\tif (coal_meta.ip_len < sizeof(*iph)) {\n"
                "\t\t\tpriv->stats.coal.coal_ip_invalid++;\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tcoal_meta.trans_proto = iph->protocol;\n"
                "\t\tcoal_meta.ip_header = iph;\n\n"
                "\t\t/* Don't allow coalescing of any packets with IP options */\n"
                "\t\tif (iph->ihl != 5)\n"
                "\t\t\tgro = false;\n"
                "\t} else if (iph->version == 6) {",
            ),
            (
                "\t\tcoal_meta.data_len = ntohs(coal_hdr->nl_pairs[0].pkt_len);\n"
                "\t\tcoal_meta.data_len -= coal_meta.ip_len + coal_meta.trans_len;",
                "\t\tcoal_meta.data_len = ntohs(coal_hdr->nl_pairs[0].pkt_len);\n"
                "\t\tif (coal_meta.data_len < coal_meta.ip_len + coal_meta.trans_len)\n"
                "\t\t\treturn;\n"
                "\t\tcoal_meta.data_len -= coal_meta.ip_len + coal_meta.trans_len;",
            ),
            (
                "\tfor (nlo = 0; nlo < coal_hdr->num_nlos; nlo++) {\n"
                "\t\tpkt_len = ntohs(coal_hdr->nl_pairs[nlo].pkt_len);\n"
                "\t\tpkt_len -= coal_meta.ip_len + coal_meta.trans_len;",
                "\tfor (nlo = 0; nlo < coal_hdr->num_nlos; nlo++) {\n"
                "\t\tpkt_len = ntohs(coal_hdr->nl_pairs[nlo].pkt_len);\n"
                "\t\tif (pkt_len < coal_meta.ip_len + coal_meta.trans_len)\n"
                "\t\t\treturn;\n"
                "\t\tpkt_len -= coal_meta.ip_len + coal_meta.trans_len;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_map_command.c",
        "/* COS17_RMNET_CMD_BOUNDS_FIX */",
        "rmnet_map_command.c validate skb lengths before cmd deref and csum trim",
        [
            (
                "\tif (port->data_format & RMNET_FLAGS_INGRESS_MAP_CKSUMV4)\n"
                "\t\tpskb_trim(skb,\n"
                "\t\t\t  skb->len - sizeof(struct rmnet_map_dl_csum_trailer));",
                "\tif ((port->data_format & RMNET_FLAGS_INGRESS_MAP_CKSUMV4) &&\n"
                "\t    skb->len >= sizeof(struct rmnet_map_dl_csum_trailer)) /* COS17_RMNET_CMD_BOUNDS_FIX */\n"
                "\t\tpskb_trim(skb,\n"
                "\t\t\t  skb->len - sizeof(struct rmnet_map_dl_csum_trailer));",
            ),
            (
                "void rmnet_map_command(struct sk_buff *skb, struct rmnet_port *port)\n"
                "{\n"
                "\tstruct rmnet_map_control_command *cmd;\n"
                "\tunsigned char command_name;\n"
                "\tunsigned char rc = 0;\n\n"
                "\tcmd = rmnet_map_get_cmd_start(skb);",
                "void rmnet_map_command(struct sk_buff *skb, struct rmnet_port *port)\n"
                "{\n"
                "\tstruct rmnet_map_control_command *cmd;\n"
                "\tunsigned char command_name;\n"
                "\tunsigned char rc = 0;\n\n"
                "\tif (skb->len < sizeof(struct rmnet_map_header) + sizeof(*cmd)) {\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn;\n"
                "\t}\n\n"
                "\tcmd = rmnet_map_get_cmd_start(skb);",
            ),
        ],
    )
