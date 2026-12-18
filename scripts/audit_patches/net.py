"""Per-folder kernel audit patches for net."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in net."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/ipv4/arp_scan.c",
        "/* COS17_ARP_SCAN_SAFETY_FIX */",
        "arp_scan.c fix OOM NULL derefs, missing user_pid return, unbounded nl_data_ready log, and double netlink release",
        [
            (
                "\tif (found) {\n"
                "\t\tarp_scan_list_update_map(tmp, nexthop);\n"
                "\t} else {\n"
                "\t\ttmp = arp_scan_list_entry_kmalloc(uid);\n"
                "\t\tlist_add(&tmp->list, &arp_scan_list_head);\n"
                "\t}\n",
                "\t/* COS17_ARP_SCAN_SAFETY_FIX */\n"
                "\tif (found) {\n"
                "\t\tarp_scan_list_update_map(tmp, nexthop);\n"
                "\t} else {\n"
                "\t\ttmp = arp_scan_list_entry_kmalloc(uid);\n"
                "\t\tif (tmp)\n"
                "\t\t\tlist_add(&tmp->list, &arp_scan_list_head);\n"
                "\t}\n",
            ),
            (
                "\t\tuid_tmp = kmalloc(sizeof(arp_scan_uid_list_t), GFP_ATOMIC);\n"
                "\t\tuid_tmp->arp_scan_uid = entry->arp_scan_uid;\n"
                "\t\tlist_add(&uid_tmp->list, &arp_scan_uid_list_head);\n"
                "\n"
                "\t\tmsg = kmalloc(sizeof(milink_wlan_message_t), GFP_ATOMIC);\n"
                "\t\tmsg->type = EVENT_MILINK_CONN_ARP_SCAN;\n",
                "\t\tuid_tmp = kmalloc(sizeof(arp_scan_uid_list_t), GFP_ATOMIC);\n"
                "\t\tmsg = kzalloc(sizeof(milink_wlan_message_t), GFP_ATOMIC);\n"
                "\t\tif (!uid_tmp || !msg) {\n"
                "\t\t\tkfree(uid_tmp);\n"
                "\t\t\tkfree(msg);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tuid_tmp->arp_scan_uid = entry->arp_scan_uid;\n"
                "\t\tlist_add(&uid_tmp->list, &arp_scan_uid_list_head);\n"
                "\n"
                "\t\tmsg->type = EVENT_MILINK_CONN_ARP_SCAN;\n",
            ),
            (
                "\tpr_info(\"Sending skb.\\n\");\n"
                "\tif (user_pid < 0)\n"
                "\t\tpr_err(\"daemon not started, return!\\n\");\n",
                "\tpr_info(\"Sending skb.\\n\");\n"
                "\tif (user_pid < 0) {\n"
                "\t\tpr_err(\"daemon not started, return!\\n\");\n"
                "\t\tnlmsg_free(skb);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tstruct nlmsghdr *nlh = NULL;\n"
                "\tchar *umsg = NULL;\n"
                "\n"
                "\tif (skb->len >= nlmsg_total_size(0)) {\n"
                "\t\tnlh = nlmsg_hdr(skb);\n"
                "\t\tumsg = NLMSG_DATA(nlh);\n"
                "\t\tif (umsg) {\n"
                "\t\t\tpr_info(\"%s: %s\\n\", __func__, umsg);\n"
                "\t\t\tuser_pid = nlh->nlmsg_pid;\n"
                "\t\t}\n"
                "\t}\n",
                "\tstruct nlmsghdr *nlh = NULL;\n"
                "\n"
                "\tif (skb->len >= nlmsg_total_size(0)) {\n"
                "\t\tnlh = nlmsg_hdr(skb);\n"
                "\t\tif (nlh->nlmsg_len >= NLMSG_HDRLEN && skb->len >= nlh->nlmsg_len) {\n"
                "\t\t\tpr_info(\"%s: pid=%u len=%d\\n\", __func__,\n"
                "\t\t\t\tnlh->nlmsg_pid, nlmsg_len(nlh));\n"
                "\t\t\tuser_pid = nlh->nlmsg_pid;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "void milink_srv_exit(void)\n"
                "{\n"
                "\tpr_info(\"entering: %s\\n\", __func__);\n"
                "\tsock_release(nl_sk->sk_socket);\n"
                "\tnetlink_kernel_release(nl_sk);\n"
                "}\n",
                "void milink_srv_exit(void)\n"
                "{\n"
                "\tpr_info(\"entering: %s\\n\", __func__);\n"
                "\tif (nl_sk) {\n"
                "\t\tnetlink_kernel_release(nl_sk);\n"
                "\t\tnl_sk = NULL;\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/ipv4/tcp_cong.c",
        "/* COS17_TCP_CONG_SCNPRINTF_FIX */",
        "tcp_cong.c use scnprintf in available/allowed congestion control builders to prevent maxlen underflow",
        [
            (
                "\tlist_for_each_entry_rcu(ca, &tcp_cong_list, list) {\n"
                "\t\toffs += snprintf(buf + offs, maxlen - offs,\n"
                "\t\t\t\t \"%s%s\",\n"
                "\t\t\t\t offs == 0 ? \"\" : \" \", ca->name);\n"
                "\t}\n",
                "\t/* COS17_TCP_CONG_SCNPRINTF_FIX */\n"
                "\tlist_for_each_entry_rcu(ca, &tcp_cong_list, list) {\n"
                "\t\toffs += scnprintf(buf + offs, maxlen - offs,\n"
                "\t\t\t\t  \"%s%s\",\n"
                "\t\t\t\t  offs == 0 ? \"\" : \" \", ca->name);\n"
                "\t}\n",
            ),
            (
                "\tlist_for_each_entry_rcu(ca, &tcp_cong_list, list) {\n"
                "\t\tif (!(ca->flags & TCP_CONG_NON_RESTRICTED))\n"
                "\t\t\tcontinue;\n"
                "\t\toffs += snprintf(buf + offs, maxlen - offs,\n"
                "\t\t\t\t \"%s%s\",\n"
                "\t\t\t\t offs == 0 ? \"\" : \" \", ca->name);\n"
                "\t}\n",
                "\tlist_for_each_entry_rcu(ca, &tcp_cong_list, list) {\n"
                "\t\tif (!(ca->flags & TCP_CONG_NON_RESTRICTED))\n"
                "\t\t\tcontinue;\n"
                "\t\toffs += scnprintf(buf + offs, maxlen - offs,\n"
                "\t\t\t\t  \"%s%s\",\n"
                "\t\t\t\t  offs == 0 ? \"\" : \" \", ca->name);\n"
                "\t}\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/ipv4/tcp_ulp.c",
        "/* COS17_TCP_ULP_SCNPRINTF_FIX */",
        "tcp_ulp.c use scnprintf in tcp_get_available_ulp to prevent maxlen underflow",
        [
            (
                "\tlist_for_each_entry_rcu(ulp_ops, &tcp_ulp_list, list) {\n"
                "\t\toffs += snprintf(buf + offs, maxlen - offs,\n"
                "\t\t\t\t \"%s%s\",\n"
                "\t\t\t\t offs == 0 ? \"\" : \" \", ulp_ops->name);\n"
                "\t}\n",
                "\t/* COS17_TCP_ULP_SCNPRINTF_FIX */\n"
                "\tlist_for_each_entry_rcu(ulp_ops, &tcp_ulp_list, list) {\n"
                "\t\toffs += scnprintf(buf + offs, maxlen - offs,\n"
                "\t\t\t\t  \"%s%s\",\n"
                "\t\t\t\t  offs == 0 ? \"\" : \" \", ulp_ops->name);\n"
                "\t}\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/protocol_bus.c",
        "/* COS17_NEURON_PROTO_BUS_FIX */",
        "neuron/protocol_bus.c guard NULL refs in protocol_dev_release and return -ENOMEM on processes OOM",
        [
            (
                "static void protocol_dev_release(struct device *dev)\n"
                "{\n"
                "\tint i;\n"
                "\tstruct neuron_protocol *protocol_dev = to_neuron_protocol(dev);\n"
                "\n"
                "\tfor (i = 0; i < protocol_dev->channel_count; i++)\n"
                "\t\tput_device(&protocol_dev->channels[i]->dev);\n"
                "\n"
                "\tkfree(protocol_dev->processes);\n"
                "\tkfree(protocol_dev);\n"
                "}\n",
                "static void protocol_dev_release(struct device *dev)\n"
                "{\n"
                "\tint i;\n"
                "\tstruct neuron_protocol *protocol_dev = to_neuron_protocol(dev);\n"
                "\n"
                "\t/* COS17_NEURON_PROTO_BUS_FIX */\n"
                "\tfor (i = 0; i < protocol_dev->channel_count; i++)\n"
                "\t\tif (protocol_dev->channels[i])\n"
                "\t\t\tput_device(&protocol_dev->channels[i]->dev);\n"
                "\tif (protocol_dev->application)\n"
                "\t\tput_device(&protocol_dev->application->dev);\n"
                "\n"
                "\tkfree(protocol_dev->processes);\n"
                "\tkfree(protocol_dev);\n"
                "}\n",
            ),
            (
                "\tprotocol_dev->processes = kcalloc(protocol_dev->process_count,\n"
                "\t\t\t\t\t  sizeof(const char *),\n"
                "\t\t\t\t\t  GFP_KERNEL);\n"
                "\tif (!protocol_dev->processes)\n"
                "\t\tgoto fail_properties;\n",
                "\tprotocol_dev->processes = kcalloc(protocol_dev->process_count,\n"
                "\t\t\t\t\t  sizeof(const char *),\n"
                "\t\t\t\t\t  GFP_KERNEL);\n"
                "\tif (!protocol_dev->processes) {\n"
                "\t\terr = -ENOMEM;\n"
                "\t\tgoto fail_properties;\n"
                "\t}\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/application_bus.c",
        "/* COS17_NEURON_APP_RELEASE_FIX */",
        "neuron/application_bus.c guard app_dev->protocol in app_dev_release",
        [
            (
                "static void app_dev_release(struct device *dev)\n"
                "{\n"
                "\tstruct neuron_application *app_dev = to_neuron_application(dev);\n"
                "\n"
                "\tput_device(&app_dev->protocol->dev);\n"
                "\tkfree(app_dev);\n"
                "}\n",
                "static void app_dev_release(struct device *dev)\n"
                "{\n"
                "\tstruct neuron_application *app_dev = to_neuron_application(dev);\n"
                "\n"
                "\t/* COS17_NEURON_APP_RELEASE_FIX */\n"
                "\tif (app_dev->protocol)\n"
                "\t\tput_device(&app_dev->protocol->dev);\n"
                "\tkfree(app_dev);\n"
                "}\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/channel_bus.c",
        "/* COS17_NEURON_CHAN_BUS_FIX */",
        "neuron/channel_bus.c guard channel_dev->protocol in release and remove double kfree in neuron_channel_add",
        [
            (
                "static void channel_dev_release(struct device *dev)\n"
                "{\n"
                "\tstruct neuron_channel *channel_dev = to_neuron_channel(dev);\n"
                "\n"
                "\tput_device(&channel_dev->protocol->dev);\n"
                "\tkfree(channel_dev);\n"
                "}\n",
                "static void channel_dev_release(struct device *dev)\n"
                "{\n"
                "\tstruct neuron_channel *channel_dev = to_neuron_channel(dev);\n"
                "\n"
                "\t/* COS17_NEURON_CHAN_BUS_FIX */\n"
                "\tif (channel_dev->protocol)\n"
                "\t\tput_device(&channel_dev->protocol->dev);\n"
                "\tkfree(channel_dev);\n"
                "}\n",
            ),
            (
                "fail_device_add:\n"
                "fail_properties:\n"
                "\tput_device(&channel_dev->dev);\n"
                "\tkfree(channel_dev);\n"
                "\treturn ERR_PTR(err);\n",
                "fail_device_add:\n"
                "fail_properties:\n"
                "\tput_device(&channel_dev->dev);\n"
                "\treturn ERR_PTR(err);\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/neuron_service.c",
        "/* COS17_NEURON_SVC_UNWIND_FIX */",
        "neuron/neuron_service.c fix probe error unwind ordering, channel loop bound, and DT node refcounts",
        [
            (
                "\t\t\tif (IS_ERR(neuron_serv->channels[i])) {\n"
                "\t\t\t\terr = PTR_ERR(neuron_serv->channels[i]);\n"
                "\t\t\t\tgoto fail_add_channel;\n"
                "\t\t\t}\n",
                "\t\t\tif (IS_ERR(neuron_serv->channels[i])) {\n"
                "\t\t\t\terr = PTR_ERR(neuron_serv->channels[i]);\n"
                "\t\t\t\tof_node_put(node);\n"
                "\t\t\t\tgoto fail_add_channel;\n"
                "\t\t\t}\n",
            ),
            (
                "fail_add_application:\n"
                "fail_find_application:\n"
                "\tdevice_unregister(&neuron_serv->protocol->dev);\n"
                "\tput_device(&neuron_serv->protocol->dev);\n"
                "fail_add_protocol:\n"
                "fail_find_protocol:\n"
                "\tfor (i = 0; i < (neuron_serv->channel_count); i++) {\n"
                "\t\tdevice_unregister(&neuron_serv->channels[i]->dev);\n"
                "\t\tput_device(&neuron_serv->channels[i]->dev);\n"
                "\t}\n"
                "fail_add_channel:\n"
                "\tdev_set_drvdata(&pdev->dev, NULL);\n"
                "\tkfree(neuron_serv);\n",
                "/* COS17_NEURON_SVC_UNWIND_FIX */\n"
                "fail_add_protocol:\n"
                "\tof_node_put(node);\n"
                "fail_find_protocol:\n"
                "\tdevice_unregister(&neuron_serv->application->dev);\n"
                "\tgoto fail_unwind_channels;\n"
                "fail_add_application:\n"
                "\tof_node_put(node);\n"
                "fail_find_application:\n"
                "fail_unwind_channels:\n"
                "\ti = neuron_serv->channel_count;\n"
                "fail_add_channel:\n"
                "\twhile (--i >= 0)\n"
                "\t\tdevice_unregister(&neuron_serv->channels[i]->dev);\n"
                "\tdev_set_drvdata(&pdev->dev, NULL);\n"
                "\tkfree(neuron_serv);\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/protocol/prot_block_server.c",
        "/* COS17_NEURON_BLK_SRV_FIX */",
        "neuron/prot_block_server.c fix 0-byte alloc_skb, skb_put overrun/truncation, -EPROTO leak, and kthread_run check",
        [
            (
                "\tsize = sizeof(*ad) + strlen(param->label);\n"
                "\n"
                "\tskb_ad = alloc_skb(ret, GFP_KERNEL);\n"
                "\tad = (struct neuron_block_advertise *)skb_put(skb_ad, sizeof(*ad));\n"
                "\tmemset(ad, 0, sizeof(*ad));\n"
                "\tad->logical_block_size = param->logical_block_size;\n"
                "\tad->physical_block_size = param->physical_block_size;\n"
                "\tad->num_device_sectors = param->num_device_sectors;\n"
                "\tad->discard_max_hw_sectors = param->discard_max_hw_sectors;\n"
                "\tad->discard_max_sectors = param->discard_max_sectors;\n"
                "\tad->discard_granularity = param->discard_granularity;\n"
                "\tad->alignment_offset = param->alignment_offset;\n"
                "\tad->wc_flag = param->wc_flag;\n"
                "\tad->fua_flag = param->fua_flag;\n"
                "\tmemcpy(ad->uuid, param->uuid.b, sizeof(param->uuid.b));\n"
                "\tstrlcpy(ad->label, param->label, strlen(param->label));\n"
                "\tif (param->read_only)\n"
                "\t\tad->flags |= NEURON_BLOCK_READONLY;\n"
                "\tif (param->discard_zeroes_data)\n"
                "\t\tad->flags |= NEURON_BLOCK_DISCARD_ZEROES;\n"
                "\tif (param->logical_block_size > c_in->max_size)\n"
                "\t\treturn -EPROTO;\n"
                "\tif (param->logical_block_size > c_out->max_size)\n"
                "\t\treturn -EPROTO;\n"
                "\tkfree(param);\n",
                "\t/* COS17_NEURON_BLK_SRV_FIX */\n"
                "\tif (param->logical_block_size > c_in->max_size ||\n"
                "\t    param->logical_block_size > c_out->max_size) {\n"
                "\t\tkfree(param);\n"
                "\t\treturn -EPROTO;\n"
                "\t}\n"
                "\n"
                "\tsize = sizeof(*ad) + strlen(param->label) + 1;\n"
                "\n"
                "\tskb_ad = alloc_skb(size, GFP_KERNEL);\n"
                "\tif (!skb_ad) {\n"
                "\t\tkfree(param);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\tad = (struct neuron_block_advertise *)skb_put_zero(skb_ad, size);\n"
                "\tad->logical_block_size = param->logical_block_size;\n"
                "\tad->physical_block_size = param->physical_block_size;\n"
                "\tad->num_device_sectors = param->num_device_sectors;\n"
                "\tad->discard_max_hw_sectors = param->discard_max_hw_sectors;\n"
                "\tad->discard_max_sectors = param->discard_max_sectors;\n"
                "\tad->discard_granularity = param->discard_granularity;\n"
                "\tad->alignment_offset = param->alignment_offset;\n"
                "\tad->wc_flag = param->wc_flag;\n"
                "\tad->fua_flag = param->fua_flag;\n"
                "\tmemcpy(ad->uuid, param->uuid.b, sizeof(param->uuid.b));\n"
                "\tstrlcpy(ad->label, param->label, strlen(param->label) + 1);\n"
                "\tif (param->read_only)\n"
                "\t\tad->flags |= NEURON_BLOCK_READONLY;\n"
                "\tif (param->discard_zeroes_data)\n"
                "\t\tad->flags |= NEURON_BLOCK_DISCARD_ZEROES;\n"
                "\tkfree(param);\n",
            ),
            (
                "\tkdata->thread = kthread_run(protocol_block_server_thread, protocol_dev,\n"
                "\t\t\t\t    \"%s\", dev_name(&protocol_dev->dev));\n"
                "\n"
                "\treturn 0;\n",
                "\tkdata->thread = kthread_run(protocol_block_server_thread, protocol_dev,\n"
                "\t\t\t\t    \"%s\", dev_name(&protocol_dev->dev));\n"
                "\tif (IS_ERR(kdata->thread)) {\n"
                "\t\tint ret = PTR_ERR(kdata->thread);\n"
                "\n"
                "\t\tdev_set_drvdata(&protocol_dev->dev, NULL);\n"
                "\t\tkfree(kdata);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/channel/ch_haven_recv.c",
        "/* COS17_NEURON_HH_RECV_FIX */",
        "neuron/ch_haven_recv.c check kthread_run failure and unregister rm_nb cleanly",
        [
            (
                "\t/* Start the thread for syncing with the sender. */\n"
                "\tpriv->sync_thread = kthread_run(channel_sync_thread, priv,\n"
                "\t\t\t\t\t\"recv_sync_thread\");\n"
                "\n"
                "\tdev_set_drvdata(&cdev->dev, priv);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "fail_rx_dbl:\n"
                "\thh_dbl_tx_unregister(priv->tx_dbl);\n"
                "fail_tx_dbl:\n"
                "\tiounmap(priv->base);\n"
                "\treturn ret;\n",
                "\t/* COS17_NEURON_HH_RECV_FIX */\n"
                "\tdev_set_drvdata(&cdev->dev, priv);\n"
                "\n"
                "\t/* Start the thread for syncing with the sender. */\n"
                "\tpriv->sync_thread = kthread_run(channel_sync_thread, priv,\n"
                "\t\t\t\t\t\"recv_sync_thread\");\n"
                "\tif (IS_ERR(priv->sync_thread)) {\n"
                "\t\tret = PTR_ERR(priv->sync_thread);\n"
                "\t\tdev_err(dev, \"failed to create sync thread %d\\n\", ret);\n"
                "\t\tgoto fail_sync_thread;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "fail_sync_thread:\n"
                "\thh_dbl_rx_unregister(priv->rx_dbl);\n"
                "fail_rx_dbl:\n"
                "\thh_dbl_tx_unregister(priv->tx_dbl);\n"
                "fail_tx_dbl:\n"
                "\tif (priv->rm_nb.notifier_call)\n"
                "\t\thh_rm_unregister_notifier(&priv->rm_nb);\n"
                "\tiounmap(priv->base);\n"
                "\treturn ret;\n",
            ),
            (
                "\t/* Stop it anyway. */\n"
                "\tkthread_stop(priv->sync_thread);\n"
                "\tiounmap(priv->base);\n",
                "\t/* Stop it anyway. */\n"
                "\tif (!IS_ERR_OR_NULL(priv->sync_thread))\n"
                "\t\tkthread_stop(priv->sync_thread);\n"
                "\tif (priv->rm_nb.notifier_call)\n"
                "\t\thh_rm_unregister_notifier(&priv->rm_nb);\n"
                "\tiounmap(priv->base);\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/channel/ch_haven_send.c",
        "/* COS17_NEURON_HH_SEND_FIX */",
        "neuron/ch_haven_send.c check kthread_run failure and unregister rm_nb cleanly",
        [
            (
                "\t/* Start the thread for syncing with the receiver. */\n"
                "\tpriv->sync_thread = kthread_run(channel_sync_thread, priv,\n"
                "\t\t\t\t\t\"send_sync_thread\");\n"
                "\n"
                "\tdev_set_drvdata(dev, priv);\n"
                "\treturn 0;\n"
                "\n"
                "fail_rx_dbl:\n"
                "\thh_dbl_tx_unregister(priv->tx_dbl);\n"
                "fail_tx_dbl:\n"
                "\tiounmap(priv->base);\n"
                "\treturn ret;\n",
                "\t/* COS17_NEURON_HH_SEND_FIX */\n"
                "\tdev_set_drvdata(dev, priv);\n"
                "\n"
                "\t/* Start the thread for syncing with the receiver. */\n"
                "\tpriv->sync_thread = kthread_run(channel_sync_thread, priv,\n"
                "\t\t\t\t\t\"send_sync_thread\");\n"
                "\tif (IS_ERR(priv->sync_thread)) {\n"
                "\t\tret = PTR_ERR(priv->sync_thread);\n"
                "\t\tdev_err(dev, \"failed to create sync thread %d\\n\", ret);\n"
                "\t\tgoto fail_sync_thread;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "fail_sync_thread:\n"
                "\thh_dbl_rx_unregister(priv->rx_dbl);\n"
                "fail_rx_dbl:\n"
                "\thh_dbl_tx_unregister(priv->tx_dbl);\n"
                "fail_tx_dbl:\n"
                "\tif (priv->rm_nb.notifier_call)\n"
                "\t\thh_rm_unregister_notifier(&priv->rm_nb);\n"
                "\tiounmap(priv->base);\n"
                "\treturn ret;\n",
            ),
            (
                "\t/* Stop it anyway. */\n"
                "\tkthread_stop(priv->sync_thread);\n"
                "\tiounmap(priv->base);\n",
                "\t/* Stop it anyway. */\n"
                "\tif (!IS_ERR_OR_NULL(priv->sync_thread))\n"
                "\t\tkthread_stop(priv->sync_thread);\n"
                "\tif (priv->rm_nb.notifier_call)\n"
                "\t\thh_rm_unregister_notifier(&priv->rm_nb);\n"
                "\tiounmap(priv->base);\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/qrtr/mhi.c",
        "/* COS17_QRTR_MHI_QDEV_NULL_FIX */",
        "qrtr/mhi.c guard NULL qdev in qcom_mhi_qrtr_status_callback",
        [
            (
                "\tif (mhi_cb != MHI_CB_FATAL_ERROR)\n"
                "\t\treturn;\n",
                "\t/* COS17_QRTR_MHI_QDEV_NULL_FIX */\n"
                "\tif (!qdev || mhi_cb != MHI_CB_FATAL_ERROR)\n"
                "\t\treturn;\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/qrtr/haven.c",
        "/* COS17_QRTR_HAVEN_CLEANUP_FIX */",
        "qrtr/haven.c unregister rm_nb and qrtr_endpoint cleanly on probe failure/remove",
        [
            (
                "\tqdev->tx_dbl = hh_dbl_tx_register(dbl_label);\n"
                "\tif (IS_ERR_OR_NULL(qdev->tx_dbl)) {\n"
                "\t\tret = PTR_ERR(qdev->tx_dbl);\n"
                "\t\tdev_err(qdev->dev, \"failed to get haven tx dbl %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\t/* COS17_QRTR_HAVEN_CLEANUP_FIX */\n"
                "\tqdev->tx_dbl = hh_dbl_tx_register(dbl_label);\n"
                "\tif (IS_ERR_OR_NULL(qdev->tx_dbl)) {\n"
                "\t\tret = PTR_ERR(qdev->tx_dbl);\n"
                "\t\tdev_err(qdev->dev, \"failed to get haven tx dbl %d\\n\", ret);\n"
                "\t\tgoto fail_tx_dbl;\n"
                "\t}\n",
            ),
            (
                "register_fail:\n"
                "\tcancel_work_sync(&qdev->work);\n"
                "\thh_dbl_tx_unregister(qdev->tx_dbl);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int qrtr_haven_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qrtr_haven_dev *qdev = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tcancel_work_sync(&qdev->work);\n"
                "\thh_dbl_tx_unregister(qdev->tx_dbl);\n"
                "\thh_dbl_rx_unregister(qdev->rx_dbl);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "register_fail:\n"
                "\tcancel_work_sync(&qdev->work);\n"
                "\thh_dbl_tx_unregister(qdev->tx_dbl);\n"
                "fail_tx_dbl:\n"
                "\tif (qdev->master)\n"
                "\t\thh_rm_unregister_notifier(&qdev->rm_nb);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int qrtr_haven_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qrtr_haven_dev *qdev = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tqrtr_endpoint_unregister(&qdev->ep);\n"
                "\tcancel_work_sync(&qdev->work);\n"
                "\thh_dbl_tx_unregister(qdev->tx_dbl);\n"
                "\thh_dbl_rx_unregister(qdev->rx_dbl);\n"
                "\tif (qdev->master)\n"
                "\t\thh_rm_unregister_notifier(&qdev->rm_nb);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )
