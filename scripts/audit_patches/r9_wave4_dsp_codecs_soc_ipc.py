"""Round 9 Wave 4 deep semantic audit fixes: techpack/audio/{ipc,soc,dsp/codecs}.

Scope: ALL 36 compiled `.c` files under:
  - techpack/audio/ipc/ (3 files: 2 modified, 1 audited-clean)
  - techpack/audio/soc/ (6 files: 6 modified)
  - techpack/audio/dsp/codecs/ (27 files: 27 modified)

Modified (35):
  1.  techpack/audio/ipc/apr.c
  2.  techpack/audio/ipc/apr_tal_rpmsg.c
  3.  techpack/audio/soc/pinctrl-lpi.c
  4.  techpack/audio/soc/pinctrl-wcd.c
  5.  techpack/audio/soc/regmap-swr.c
  6.  techpack/audio/soc/snd_event.c
  7.  techpack/audio/soc/soundwire.c
  8.  techpack/audio/soc/swr-mstr-ctrl.c
  9.  techpack/audio/dsp/codecs/audio_utils.c
  10. techpack/audio/dsp/codecs/audio_utils_aio.c
  11. techpack/audio/dsp/codecs/audio_hwacc_effects.c
  12. techpack/audio/dsp/codecs/q6audio_v2.c
  13. techpack/audio/dsp/codecs/q6audio_v2_aio.c
  14. techpack/audio/dsp/codecs/audio_native.c
  15. techpack/audio/dsp/codecs/aac_in.c
  16. techpack/audio/dsp/codecs/amrnb_in.c
  17. techpack/audio/dsp/codecs/amrwb_in.c
  18. techpack/audio/dsp/codecs/evrc_in.c
  19. techpack/audio/dsp/codecs/g711alaw_in.c
  20. techpack/audio/dsp/codecs/g711mlaw_in.c
  21. techpack/audio/dsp/codecs/qcelp_in.c
  22. techpack/audio/dsp/codecs/audio_aac.c
  23. techpack/audio/dsp/codecs/audio_alac.c
  24. techpack/audio/dsp/codecs/audio_amrnb.c
  25. techpack/audio/dsp/codecs/audio_amrwb.c
  26. techpack/audio/dsp/codecs/audio_amrwbplus.c
  27. techpack/audio/dsp/codecs/audio_ape.c
  28. techpack/audio/dsp/codecs/audio_evrc.c
  29. techpack/audio/dsp/codecs/audio_g711alaw.c
  30. techpack/audio/dsp/codecs/audio_g711mlaw.c
  31. techpack/audio/dsp/codecs/audio_mp3.c
  32. techpack/audio/dsp/codecs/audio_multi_aac.c
  33. techpack/audio/dsp/codecs/audio_qcelp.c
  34. techpack/audio/dsp/codecs/audio_wma.c
  35. techpack/audio/dsp/codecs/audio_wmapro.c

Audited-clean (1):
  36. techpack/audio/ipc/apr_v2.c (thin wrapper helpers over apr.c/audio_notifier)
"""

from typing import Callable

from .common import apply_anchor_patch

_AIO_FAIL_CLEANUP = (
    "fail_aio:\n"
    "\tunregister_volume_listener(audio);\n"
    "\t{\n"
    "\t\tstruct audio_aio_event *e_node, *tmp;\n"
    "\t\tunsigned long flags;\n"
    "\n"
    "\t\tspin_lock_irqsave(&audio->event_queue_lock, flags);\n"
    "\t\tlist_for_each_entry_safe(e_node, tmp, &audio->event_queue, list) {\n"
    "\t\t\tlist_del(&e_node->list);\n"
    "\t\t\tkfree(e_node);\n"
    "\t\t}\n"
    "\t\tlist_for_each_entry_safe(e_node, tmp, &audio->free_event_queue,\n"
    "\t\t\t\t\t list) {\n"
    "\t\t\tlist_del(&e_node->list);\n"
    "\t\t\tkfree(e_node);\n"
    "\t\t}\n"
    "\t\tspin_unlock_irqrestore(&audio->event_queue_lock, flags);\n"
    "\t}\n"
    "\tmutex_destroy(&audio->lock);\n"
    "\tmutex_destroy(&audio->read_lock);\n"
    "\tmutex_destroy(&audio->write_lock);\n"
    "\tmutex_destroy(&audio->get_event_lock);\n"
    "\tfile->private_data = NULL;\n"
    "fail:\n"
)


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 9 Wave 4 deep semantic audit fixes."""
    # =========================================================================
    # 1. techpack/audio/ipc/apr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/ipc/apr.c",
        "/* COS17_R9_W4_APR_FIX */",
        "apr.c packet bounds/NULL/signedness, workqueue init/cleanup, and index bounds",
        [
            (
                "static ssize_t apr_debug_write(struct file *filp, const char __user *ubuf,\n"
                "\t\t\t       size_t cnt, loff_t *ppos)\n"
                "{\n"
                "\tchar cmd;\n"
                "\n"
                "\tif (copy_from_user(&cmd, ubuf, 1))\n"
                "\t\treturn -EFAULT;\n",
                "static ssize_t apr_debug_write(struct file *filp, const char __user *ubuf,\n"
                "\t\t\t       size_t cnt, loff_t *ppos)\n"
                "{\n"
                "\tchar cmd; /* COS17_R9_W4_APR_FIX */\n"
                "\n"
                "\tif (!cnt)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (copy_from_user(&cmd, ubuf, 1))\n"
                "\t\treturn -EFAULT;\n",
            ),
            (
                "static void apr_adsp_down(unsigned long opcode)\n"
                "{\n"
                "\tpr_info(\"%s: Q6 is Down\\n\", __func__);\n"
                "\tsnd_event_notify(apr_priv->dev, SND_EVENT_DOWN);\n"
                "\tapr_set_q6_state(APR_SUBSYS_DOWN);\n"
                "\tdispatch_event(opcode, APR_DEST_QDSP6);\n"
                "}\n"
                "\n"
                "static void apr_add_child_devices(struct work_struct *work)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tret = of_platform_populate(apr_priv->dev->of_node,\n"
                "\t\t\tNULL, NULL, apr_priv->dev);\n"
                "\tif (ret)\n"
                "\t\tdev_err(apr_priv->dev, \"%s: failed to add child nodes, ret=%d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "}\n"
                "\n"
                "static void apr_adsp_up(void)\n"
                "{\n"
                "\tpr_info(\"%s: Q6 is Up\\n\", __func__);\n"
                "\tplace_marker(\"M - ADSP Ready\");\n"
                "\tapr_set_q6_state(APR_SUBSYS_LOADED);\n"
                "\n"
                "\tspin_lock(&apr_priv->apr_lock);\n"
                "\tif (apr_priv->is_initial_boot)\n"
                "\t\tschedule_work(&apr_priv->add_chld_dev_work);\n"
                "\tspin_unlock(&apr_priv->apr_lock);\n"
                "\tsnd_event_notify(apr_priv->dev, SND_EVENT_UP);\n"
                "\tcancel_work_sync(&apr_cb_work);\n"
                "}\n",
                "static void apr_adsp_down(unsigned long opcode)\n"
                "{\n"
                "\tpr_info(\"%s: Q6 is Down\\n\", __func__);\n"
                "\tif (apr_priv && apr_priv->dev)\n"
                "\t\tsnd_event_notify(apr_priv->dev, SND_EVENT_DOWN);\n"
                "\tapr_set_q6_state(APR_SUBSYS_DOWN);\n"
                "\tdispatch_event(opcode, APR_DEST_QDSP6);\n"
                "}\n"
                "\n"
                "static void apr_add_child_devices(struct work_struct *work)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (!apr_priv || !apr_priv->dev)\n"
                "\t\treturn;\n"
                "\tret = of_platform_populate(apr_priv->dev->of_node,\n"
                "\t\t\tNULL, NULL, apr_priv->dev);\n"
                "\tif (ret)\n"
                "\t\tdev_err(apr_priv->dev, \"%s: failed to add child nodes, ret=%d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "}\n"
                "\n"
                "static void apr_adsp_up(void)\n"
                "{\n"
                "\tpr_info(\"%s: Q6 is Up\\n\", __func__);\n"
                "\tplace_marker(\"M - ADSP Ready\");\n"
                "\tapr_set_q6_state(APR_SUBSYS_LOADED);\n"
                "\n"
                "\tif (!apr_priv)\n"
                "\t\treturn;\n"
                "\tspin_lock(&apr_priv->apr_lock);\n"
                "\tif (apr_priv->is_initial_boot)\n"
                "\t\tschedule_work(&apr_priv->add_chld_dev_work);\n"
                "\tspin_unlock(&apr_priv->apr_lock);\n"
                "\tsnd_event_notify(apr_priv->dev, SND_EVENT_UP);\n"
                "\tcancel_work_sync(&apr_cb_work);\n"
                "}\n",
            ),
            (
                "\t\tq6.pil = subsystem_get(\"adsp\");\n"
                "\t\tif (IS_ERR(q6.pil)) {\n"
                "\t\t\trc = PTR_ERR(q6.pil);\n"
                "\t\t\tpr_err(\"APR: Unable to load q6 image, error:%d\\n\", rc);\n"
                "\t\t} else {\n",
                "\t\tq6.pil = subsystem_get(\"adsp\");\n"
                "\t\tif (IS_ERR_OR_NULL(q6.pil)) {\n"
                "\t\t\trc = q6.pil ? PTR_ERR(q6.pil) : -EINVAL;\n"
                "\t\t\tq6.pil = NULL;\n"
                "\t\t\tpr_err(\"APR: Unable to load q6 image, error:%d\\n\", rc);\n"
                "\t\t} else {\n",
            ),
            (
                "struct apr_client *apr_get_client(int dest_id, int client_id)\n"
                "{\n"
                "\treturn &client[dest_id][client_id];\n"
                "}\n",
                "struct apr_client *apr_get_client(int dest_id, int client_id)\n"
                "{\n"
                "\tif (dest_id < 0 || dest_id >= APR_DEST_MAX ||\n"
                "\t    client_id < 0 || client_id >= APR_CLIENT_MAX)\n"
                "\t\treturn NULL;\n"
                "\treturn &client[dest_id][client_id];\n"
                "}\n",
            ),
            (
                "\tspin_lock_irqsave(&svc->w_lock, flags);\n"
                "\tdest_id = svc->dest_id;\n"
                "\tclient_id = svc->client_id;\n"
                "\tclnt = &client[dest_id][client_id];\n",
                "\tspin_lock_irqsave(&svc->w_lock, flags);\n"
                "\tdest_id = svc->dest_id;\n"
                "\tclient_id = svc->client_id;\n"
                "\tif (dest_id >= APR_DEST_MAX || client_id >= APR_CLIENT_MAX) {\n"
                "\t\tspin_unlock_irqrestore(&svc->w_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tclnt = &client[dest_id][client_id];\n",
            ),
            (
                "\tif (!handle) {\n"
                "\t\tpr_err(\"%s: Invalid handle\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (svc->need_reset) {\n"
                "\t\tpr_err(\"%s: service need reset\\n\", __func__);\n"
                "\t\treturn -ENETRESET;\n"
                "\t}\n"
                "\n"
                "\tsvc->pkt_owner = cfg->pkt_owner;\n"
                "\tdest_id = svc->dest_id;\n"
                "\tclient_id = svc->client_id;\n"
                "\tclnt = &client[dest_id][client_id];\n",
                "\tif (!handle || !cfg) {\n"
                "\t\tpr_err(\"%s: Invalid handle or cfg\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (svc->need_reset) {\n"
                "\t\tpr_err(\"%s: service need reset\\n\", __func__);\n"
                "\t\treturn -ENETRESET;\n"
                "\t}\n"
                "\n"
                "\tdest_id = svc->dest_id;\n"
                "\tclient_id = svc->client_id;\n"
                "\tif (dest_id >= APR_DEST_MAX || client_id >= APR_CLIENT_MAX) {\n"
                "\t\tpr_err(\"%s: Invalid dest_id=%u or client_id=%u\\n\",\n"
                "\t\t       __func__, dest_id, client_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tsvc->pkt_owner = cfg->pkt_owner;\n"
                "\tclnt = &client[dest_id][client_id];\n",
            ),
            (
                "\t\t\trc = wait_event_interruptible_timeout(modem_wait,\n"
                "\t\t\t\t\t\t(apr_get_modem_state() == APR_SUBSYS_UP),\n"
                "\t\t\t\t\t\t(1 * HZ));\n"
                "\t\t\tif (rc == 0) {\n"
                "\t\t\t\tpr_err(\"%s: Modem is not Up\\n\", __func__);\n"
                "\t\t\t\treturn NULL;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: modem Up\\n\", __func__);\n"
                "\t}\n"
                "\n"
                "\tif (apr_get_svc(svc_name, domain_id, &client_id, &svc_idx, &svc_id)) {\n"
                "\t\tpr_err_ratelimited(\"%s: apr_get_svc failed\\n\", __func__);\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tclnt = &client[dest_id][client_id];\n",
                "\t\t\trc = wait_event_interruptible_timeout(modem_wait,\n"
                "\t\t\t\t\t\t(apr_get_modem_state() == APR_SUBSYS_UP),\n"
                "\t\t\t\t\t\t(1 * HZ));\n"
                "\t\t\tif (rc <= 0) {\n"
                "\t\t\t\tpr_err(\"%s: Modem is not Up rc=%d\\n\",\n"
                "\t\t\t\t       __func__, rc);\n"
                "\t\t\t\treturn NULL;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: modem Up\\n\", __func__);\n"
                "\t}\n"
                "\n"
                "\tif (apr_get_svc(svc_name, domain_id, &client_id, &svc_idx, &svc_id)) {\n"
                "\t\tpr_err_ratelimited(\"%s: apr_get_svc failed\\n\", __func__);\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tif (dest_id < 0 || dest_id >= APR_DEST_MAX ||\n"
                "\t    client_id < 0 || client_id >= APR_CLIENT_MAX ||\n"
                "\t    svc_idx < 0 || svc_idx >= APR_SVC_MAX) {\n"
                "\t\tpr_err_ratelimited(\"%s: Invalid ids dest=%d clnt=%d svc=%d\\n\",\n"
                "\t\t\t\t   __func__, dest_id, client_id, svc_idx);\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\tclnt = &client[dest_id][client_id];\n",
            ),
            (
                "\tpr_debug(\"APR2: len = %d\\n\", len);\n"
                "\tptr = buf;\n"
                "\tpr_debug(\"\\n*****************\\n\");\n"
                "\tfor (i = 0; i < len/4; i++)\n"
                "\t\tpr_debug(\"%x  \", ptr[i]);\n"
                "\tpr_debug(\"\\n\");\n"
                "\tpr_debug(\"\\n*****************\\n\");\n"
                "\n"
                "\tif (!buf || len <= APR_HDR_SIZE) {\n"
                "\t\tpr_err(\"APR: Improper apr pkt received:%pK %d\\n\", buf, len);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\thdr = buf;\n",
                "\tpr_debug(\"APR2: len = %d\\n\", len);\n"
                "\tif (!buf || len <= (int)APR_HDR_SIZE) {\n"
                "\t\tpr_err(\"APR: Improper apr pkt received:%pK %d\\n\", buf, len);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tptr = buf;\n"
                "\tpr_debug(\"\\n*****************\\n\");\n"
                "\tfor (i = 0; i < len/4; i++)\n"
                "\t\tpr_debug(\"%x  \", ptr[i]);\n"
                "\tpr_debug(\"\\n\");\n"
                "\tpr_debug(\"\\n*****************\\n\");\n"
                "\thdr = buf;\n",
            ),
            (
                "\tif (hdr->pkt_size < hdr_size) {\n"
                "\t\tpr_err(\"APR: Packet size less than header size\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (hdr->pkt_size < hdr_size || (int)hdr->pkt_size > len) {\n"
                "\t\tpr_err(\"APR: Invalid pkt_size:%u hdr_size:%u len:%d\\n\",\n"
                "\t\t       hdr->pkt_size, hdr_size, len);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tdata.payload_size = hdr->pkt_size - hdr_size;\n"
                "\tdata.opcode = hdr->opcode;\n"
                "\tdata.src = src;\n"
                "\tdata.src_port = hdr->src_port;\n"
                "\tdata.dest_port = hdr->dest_port;\n"
                "\tdata.token = hdr->token;\n"
                "\tdata.msg_type = msg_type;\n"
                "\tdata.payload = NULL;\n"
                "\tif (data.payload_size > 0)\n"
                "\t\tdata.payload = (char *)hdr + hdr_size;\n"
                "\n"
                "\tif (unlikely(apr_cf_debug)) {\n"
                "\t\tif (hdr->opcode == APR_BASIC_RSP_RESULT && data.payload) {\n",
                "\tmemset(&data, 0, sizeof(data));\n"
                "\tdata.payload_size = hdr->pkt_size - hdr_size;\n"
                "\tdata.opcode = hdr->opcode;\n"
                "\tdata.src = src;\n"
                "\tdata.src_port = hdr->src_port;\n"
                "\tdata.dest_port = hdr->dest_port;\n"
                "\tdata.token = hdr->token;\n"
                "\tdata.msg_type = msg_type;\n"
                "\tdata.payload = NULL;\n"
                "\tif (data.payload_size > 0)\n"
                "\t\tdata.payload = (char *)hdr + hdr_size;\n"
                "\n"
                "\tif (unlikely(apr_cf_debug)) {\n"
                "\t\tif (hdr->opcode == APR_BASIC_RSP_RESULT && data.payload &&\n"
                "\t\t    data.payload_size >= 2 * sizeof(uint32_t)) {\n",
            ),
            (
                "\tdest_id = svc->dest_id;\n"
                "\tclient_id = svc->client_id;\n"
                "\tclnt = &client[dest_id][client_id];\n"
                "\n"
                "\tif (svc->svc_cnt > 0) {\n"
                "\t\tif (svc->port_cnt)\n"
                "\t\t\tsvc->port_cnt--;\n"
                "\t\tsvc->svc_cnt--;\n"
                "\t\tif (!svc->svc_cnt) {\n"
                "\t\t\tclient[dest_id][client_id].svc_cnt--;\n"
                "\t\t\tpr_debug(\"%s: service is reset %pK\\n\", __func__, svc);\n"
                "\t\t}\n"
                "\t}\n",
                "\tdest_id = svc->dest_id;\n"
                "\tclient_id = svc->client_id;\n"
                "\tif (dest_id >= APR_DEST_MAX || client_id >= APR_CLIENT_MAX) {\n"
                "\t\tmutex_unlock(&svc->m_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tclnt = &client[dest_id][client_id];\n"
                "\n"
                "\tif (svc->svc_cnt > 0) {\n"
                "\t\tif (svc->port_cnt)\n"
                "\t\t\tsvc->port_cnt--;\n"
                "\t\tsvc->svc_cnt--;\n"
                "\t\tif (!svc->svc_cnt) {\n"
                "\t\t\tif (client[dest_id][client_id].svc_cnt)\n"
                "\t\t\t\tclient[dest_id][client_id].svc_cnt--;\n"
                "\t\t\tpr_debug(\"%s: service is reset %pK\\n\", __func__, svc);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tmemset(&data, 0, sizeof(data));\n"
                "\tdata.opcode = RESET_EVENTS;\n"
                "\tdata.reset_event = code;\n"
                "\n"
                "\t/* Service domain can be different from the processor */\n"
                "\tdata.reset_proc = apr_get_reset_domain(proc);\n",
                "\tif (proc >= APR_DEST_MAX) {\n"
                "\t\tpr_err(\"%s: invalid proc %u\\n\", __func__, proc);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tmemset(&data, 0, sizeof(data));\n"
                "\tdata.opcode = RESET_EVENTS;\n"
                "\tdata.reset_event = code;\n"
                "\n"
                "\t/* Service domain can be different from the processor */\n"
                "\tdata.reset_proc = apr_get_reset_domain(proc);\n",
            ),
            (
                "\tif (cb_data == NULL) {\n"
                "\t\tpr_err(\"%s: Callback data is NULL!\\n\", __func__);\n"
                "\t\tgoto done;\n"
                "\t}\n",
                "\tif (cb_data == NULL || apr_priv == NULL) {\n"
                "\t\tpr_err(\"%s: Callback data or apr_priv is NULL!\\n\", __func__);\n"
                "\t\tgoto done;\n"
                "\t}\n",
            ),
            (
                "static void apr_cleanup(void)\n"
                "{\n"
                "\tint i, j, k;\n"
                "\n"
                "\tof_platform_depopulate(apr_priv->dev);\n"
                "\tsubsys_notif_deregister(subsys_name);\n"
                "\tif (apr_reset_workqueue) {\n"
                "\t\tflush_workqueue(apr_reset_workqueue);\n"
                "\t\tdestroy_workqueue(apr_reset_workqueue);\n"
                "\t}\n",
                "static void apr_cleanup(void)\n"
                "{\n"
                "\tint i, j, k;\n"
                "\n"
                "\tif (subsys_name)\n"
                "\t\tsubsys_notif_deregister(subsys_name);\n"
                "\tcancel_work_sync(&apr_cb_work);\n"
                "\tif (apr_priv) {\n"
                "\t\tcancel_work_sync(&apr_priv->add_chld_dev_work);\n"
                "\t\tof_platform_depopulate(apr_priv->dev);\n"
                "\t}\n"
                "\tif (apr_reset_workqueue) {\n"
                "\t\tflush_workqueue(apr_reset_workqueue);\n"
                "\t\tdestroy_workqueue(apr_reset_workqueue);\n"
                "\t\tapr_reset_workqueue = NULL;\n"
                "\t}\n",
            ),
            (
                "\tapr_priv->dev = &pdev->dev;\n"
                "\tspin_lock_init(&apr_priv->apr_lock);\n"
                "\tINIT_WORK(&apr_priv->add_chld_dev_work, apr_add_child_devices);\n",
                "\tapr_priv->dev = &pdev->dev;\n"
                "\tspin_lock_init(&apr_priv->apr_lock);\n"
                "\tINIT_WORK(&apr_priv->add_chld_dev_work, apr_add_child_devices);\n"
                "\tINIT_WORK(&apr_cb_work, state_notify_cb);\n",
            ),
            (
                "\tret = of_property_read_string(pdev->dev.of_node,\n"
                "\t\t\t\t      \"qcom,subsys-name\",\n"
                "\t\t\t\t      (const char **)(&subsys_name));\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: missing subsys-name entry in dt node\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!strcmp(subsys_name, \"apr_adsp\")) {\n"
                "\t\tsubsys_notif_register(\"apr_adsp\",\n"
                "\t\t\t\t       AUDIO_NOTIFIER_ADSP_DOMAIN,\n"
                "\t\t\t\t       &adsp_service_nb);\n"
                "\t} else if (!strcmp(subsys_name, \"apr_modem\")) {\n"
                "\t\tsubsys_notif_register(\"apr_modem\",\n"
                "\t\t\t\t       AUDIO_NOTIFIER_MODEM_DOMAIN,\n"
                "\t\t\t\t       &modem_service_nb);\n"
                "\t} else {\n"
                "\t\tpr_err(\"%s: invalid subsys-name %s\\n\", __func__, subsys_name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tapr_tal_init();\n"
                "\n"
                "\tret = snd_event_client_register(&pdev->dev, &apr_ssr_ops, NULL);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: Registration with SND event fwk failed ret = %d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\tret = 0;\n"
                "\t}\n"
                "\tINIT_WORK(&apr_cb_work, state_notify_cb);\n"
                "\treturn apr_debug_init();\n",
                "\tret = of_property_read_string(pdev->dev.of_node,\n"
                "\t\t\t\t      \"qcom,subsys-name\",\n"
                "\t\t\t\t      (const char **)(&subsys_name));\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: missing subsys-name entry in dt node\\n\", __func__);\n"
                "\t\tdestroy_workqueue(apr_reset_workqueue);\n"
                "\t\tapr_reset_workqueue = NULL;\n"
                "\t\tapr_priv = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!strcmp(subsys_name, \"apr_adsp\")) {\n"
                "\t\tsubsys_notif_register(\"apr_adsp\",\n"
                "\t\t\t\t       AUDIO_NOTIFIER_ADSP_DOMAIN,\n"
                "\t\t\t\t       &adsp_service_nb);\n"
                "\t} else if (!strcmp(subsys_name, \"apr_modem\")) {\n"
                "\t\tsubsys_notif_register(\"apr_modem\",\n"
                "\t\t\t\t       AUDIO_NOTIFIER_MODEM_DOMAIN,\n"
                "\t\t\t\t       &modem_service_nb);\n"
                "\t} else {\n"
                "\t\tpr_err(\"%s: invalid subsys-name %s\\n\", __func__, subsys_name);\n"
                "\t\tdestroy_workqueue(apr_reset_workqueue);\n"
                "\t\tapr_reset_workqueue = NULL;\n"
                "\t\tapr_priv = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tapr_tal_init();\n"
                "\n"
                "\tret = snd_event_client_register(&pdev->dev, &apr_ssr_ops, NULL);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: Registration with SND event fwk failed ret = %d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\tret = 0;\n"
                "\t}\n"
                "\treturn apr_debug_init();\n",
            ),
        ],
    )

    # =========================================================================
    # 2. techpack/audio/ipc/apr_tal_rpmsg.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/ipc/apr_tal_rpmsg.c",
        "/* COS17_R9_W4_APR_TAL_RPMSG_FIX */",
        "apr_tal_rpmsg.c wait_event_timeout rc reset, r_lock/w_lock sync, NULL/len checks, full memset",
        [
            (
                "\tif (!apr_ch || len > APR_MAX_BUF ||\n"
                "\t    apr_ch->channel_state != APR_CH_CONNECTED)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_irqsave(&apr_ch->w_lock, flags);\n"
                "\trpdev = apr_ch->handle;\n"
                "\tif (!rpdev) {\n"
                "\t\tspin_unlock_irqrestore(&apr_ch->w_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!apr_ch || !data || len <= 0 || len > APR_MAX_BUF) /* COS17_R9_W4_APR_TAL_RPMSG_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_irqsave(&apr_ch->w_lock, flags);\n"
                "\trpdev = apr_ch->handle;\n"
                "\tif (apr_ch->channel_state != APR_CH_CONNECTED ||\n"
                "\t    !rpdev || !rpdev->ept) {\n"
                "\t\tspin_unlock_irqrestore(&apr_ch->w_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tint rc = 0;\n"
                "\tstruct apr_svc_ch_dev *apr_ch = NULL;\n"
                "\n"
                "\tif ((clnt != APR_CLIENT_AUDIO) || (dest >= APR_DEST_MAX) ||\n"
                "\t    (dl != APR_DL_SMD)) {\n"
                "\t\tpr_err(\"%s: Invalid params, clnt:%d, dest:%d, dl:%d\\n\",\n"
                "\t\t       __func__, clnt, dest, dl);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\tapr_ch = &apr_svc_ch[dl][dest][clnt];\n"
                "\tmutex_lock(&apr_ch->m_lock);\n"
                "\tif (!apr_ch->handle) {\n"
                "\t\trc = wait_event_timeout(apr_ch->wait,\n"
                "\t\t\t(apr_ch->channel_state == APR_CH_CONNECTED), 5 * HZ);\n"
                "\n"
                "\t\tif (rc == 0) {\n"
                "\t\t\tpr_err(\"%s: TIMEOUT for APR_CH_CONNECTED event\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -ETIMEDOUT;\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"%s: Channel connected, returning handle :%pK\\n\",\n"
                "\t\t\t __func__, apr_ch->handle);\n"
                "\tapr_ch->func = func;\n"
                "\tapr_ch->priv = priv;\n",
                "\tint rc = 0;\n"
                "\tunsigned long flags = 0;\n"
                "\tstruct apr_svc_ch_dev *apr_ch = NULL;\n"
                "\n"
                "\tif ((clnt != APR_CLIENT_AUDIO) || (dest >= APR_DEST_MAX) ||\n"
                "\t    (dl != APR_DL_SMD)) {\n"
                "\t\tpr_err(\"%s: Invalid params, clnt:%d, dest:%d, dl:%d\\n\",\n"
                "\t\t       __func__, clnt, dest, dl);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\tapr_ch = &apr_svc_ch[dl][dest][clnt];\n"
                "\tmutex_lock(&apr_ch->m_lock);\n"
                "\tif (!apr_ch->handle) {\n"
                "\t\trc = wait_event_timeout(apr_ch->wait,\n"
                "\t\t\t(apr_ch->channel_state == APR_CH_CONNECTED), 5 * HZ);\n"
                "\n"
                "\t\tif (rc == 0) {\n"
                "\t\t\tpr_err(\"%s: TIMEOUT for APR_CH_CONNECTED event\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -ETIMEDOUT;\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\t\trc = 0;\n"
                "\t\tif (!apr_ch->handle) {\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"%s: Channel connected, returning handle :%pK\\n\",\n"
                "\t\t\t __func__, apr_ch->handle);\n"
                "\tspin_lock_irqsave(&apr_ch->r_lock, flags);\n"
                "\tapr_ch->func = func;\n"
                "\tapr_ch->priv = priv;\n"
                "\tspin_unlock_irqrestore(&apr_ch->r_lock, flags);\n",
            ),
            (
                "int apr_tal_close(struct apr_svc_ch_dev *apr_ch)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!apr_ch || !apr_ch->handle) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&apr_ch->m_lock);\n"
                "\tapr_ch->func = NULL;\n"
                "\tapr_ch->priv = NULL;\n"
                "\tmutex_unlock(&apr_ch->m_lock);\n",
                "int apr_tal_close(struct apr_svc_ch_dev *apr_ch)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tunsigned long flags = 0;\n"
                "\n"
                "\tif (!apr_ch || !apr_ch->handle) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&apr_ch->m_lock);\n"
                "\tspin_lock_irqsave(&apr_ch->r_lock, flags);\n"
                "\tapr_ch->func = NULL;\n"
                "\tapr_ch->priv = NULL;\n"
                "\tspin_unlock_irqrestore(&apr_ch->r_lock, flags);\n"
                "\tmutex_unlock(&apr_ch->m_lock);\n",
            ),
            (
                "static int apr_tal_rpmsg_probe(struct rpmsg_device *rpdev)\n"
                "{\n"
                "\tstruct apr_svc_ch_dev *apr_ch = NULL;\n"
                "\tint ret = 0;\n"
                "\tconst char* dest;\n"
                "\n"
                "\tret = of_property_read_string(rpdev->dev.parent->of_node,\n"
                "\t\t\t\t   \"mbox-names\", &dest);\n",
                "static int apr_tal_rpmsg_probe(struct rpmsg_device *rpdev)\n"
                "{\n"
                "\tstruct apr_svc_ch_dev *apr_ch = NULL;\n"
                "\tint ret = 0;\n"
                "\tunsigned long flags = 0;\n"
                "\tconst char *dest;\n"
                "\n"
                "\tif (!rpdev->dev.parent) {\n"
                "\t\tpr_err(\"%s: rpdev parent is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tret = of_property_read_string(rpdev->dev.parent->of_node,\n"
                "\t\t\t\t   \"mbox-names\", &dest);\n",
            ),
            (
                "\tif(strstr(dest, \"adsp\")) {\n"
                "\t\tapr_ch =\n"
                "\t\t&apr_svc_ch[APR_DL_SMD][APR_DEST_QDSP6][APR_CLIENT_AUDIO];\n"
                "\t\tapr_ch->handle = rpdev;\n"
                "\t\tapr_ch->channel_state = APR_CH_CONNECTED;\n"
                "\t\tdev_set_drvdata(&rpdev->dev, apr_ch);\n"
                "\t\twake_up(&apr_ch->wait);\n"
                "\t} else if(strstr(dest, \"mpss\")) {\n"
                "\t\tapr_ch =\n"
                "\t\t&apr_svc_ch[APR_DL_SMD][APR_DEST_MODEM][APR_CLIENT_AUDIO];\n"
                "\t\tapr_ch->handle = rpdev;\n"
                "\t\tapr_ch->channel_state = APR_CH_CONNECTED;\n"
                "\t\tdev_set_drvdata(&rpdev->dev, apr_ch);\n"
                "\t\twake_up(&apr_ch->wait);\n",
                "\tif (strstr(dest, \"adsp\")) {\n"
                "\t\tapr_ch =\n"
                "\t\t&apr_svc_ch[APR_DL_SMD][APR_DEST_QDSP6][APR_CLIENT_AUDIO];\n"
                "\t\tspin_lock_irqsave(&apr_ch->w_lock, flags);\n"
                "\t\tapr_ch->handle = rpdev;\n"
                "\t\tapr_ch->channel_state = APR_CH_CONNECTED;\n"
                "\t\tspin_unlock_irqrestore(&apr_ch->w_lock, flags);\n"
                "\t\tdev_set_drvdata(&rpdev->dev, apr_ch);\n"
                "\t\twake_up(&apr_ch->wait);\n"
                "\t} else if (strstr(dest, \"mpss\")) {\n"
                "\t\tapr_ch =\n"
                "\t\t&apr_svc_ch[APR_DL_SMD][APR_DEST_MODEM][APR_CLIENT_AUDIO];\n"
                "\t\tspin_lock_irqsave(&apr_ch->w_lock, flags);\n"
                "\t\tapr_ch->handle = rpdev;\n"
                "\t\tapr_ch->channel_state = APR_CH_CONNECTED;\n"
                "\t\tspin_unlock_irqrestore(&apr_ch->w_lock, flags);\n"
                "\t\tdev_set_drvdata(&rpdev->dev, apr_ch);\n"
                "\t\twake_up(&apr_ch->wait);\n",
            ),
            (
                "static void apr_tal_rpmsg_remove(struct rpmsg_device *rpdev)\n"
                "{\n"
                "\tstruct apr_svc_ch_dev *apr_ch = dev_get_drvdata(&rpdev->dev);\n"
                "\n"
                "\tif (!apr_ch) {\n"
                "\t\tdev_err(&rpdev->dev, \"%s: Invalid apr_ch\\n\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tdev_info(&rpdev->dev, \"%s: Channel[%s] state[Down]\\n\",\n"
                "\t\t __func__, rpdev->id.name);\n"
                "\tapr_ch->handle = NULL;\n"
                "\tapr_ch->channel_state = APR_CH_DISCONNECTED;\n"
                "\tdev_set_drvdata(&rpdev->dev, NULL);\n"
                "}\n",
                "static void apr_tal_rpmsg_remove(struct rpmsg_device *rpdev)\n"
                "{\n"
                "\tstruct apr_svc_ch_dev *apr_ch = dev_get_drvdata(&rpdev->dev);\n"
                "\tunsigned long flags = 0;\n"
                "\n"
                "\tif (!apr_ch) {\n"
                "\t\tdev_err(&rpdev->dev, \"%s: Invalid apr_ch\\n\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tdev_info(&rpdev->dev, \"%s: Channel[%s] state[Down]\\n\",\n"
                "\t\t __func__, rpdev->id.name);\n"
                "\tspin_lock_irqsave(&apr_ch->w_lock, flags);\n"
                "\tapr_ch->handle = NULL;\n"
                "\tapr_ch->channel_state = APR_CH_DISCONNECTED;\n"
                "\tspin_unlock_irqrestore(&apr_ch->w_lock, flags);\n"
                "\tdev_set_drvdata(&rpdev->dev, NULL);\n"
                "}\n",
            ),
            (
                "\tmemset(apr_svc_ch, 0, sizeof(struct apr_svc_ch_dev));\n",
                "\tmemset(apr_svc_ch, 0, sizeof(apr_svc_ch));\n",
            ),
        ],
    )

    # =========================================================================
    # 3. techpack/audio/soc/pinctrl-lpi.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/soc/pinctrl-lpi.c",
        "/* COS17_R9_W4_PINCTRL_LPI_FIX */",
        "pinctrl-lpi.c slew loop counter clobber, == comparison, strength mask, npins OOB, NULL/remove hygiene",
        [
            (
                "int lpi_pinctrl_hw_vote(struct device *dev)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct lpi_gpio_state *state = dev_get_drvdata(dev);\n"
                "\tstruct clk *hw_vote = state->lpass_core_hw_vote;\n",
                "int lpi_pinctrl_hw_vote(struct device *dev)\n"
                "{\n"
                "\tint ret = 0; /* COS17_R9_W4_PINCTRL_LPI_FIX */\n"
                "\tstruct lpi_gpio_state *state;\n"
                "\tstruct clk *hw_vote;\n"
                "\n"
                "\tif (!dev)\n"
                "\t\treturn -EINVAL;\n"
                "\tstate = dev_get_drvdata(dev);\n"
                "\tif (!state)\n"
                "\t\treturn -EINVAL;\n"
                "\thw_vote = state->lpass_core_hw_vote;\n",
            ),
            (
                "int lpi_pinctrl_hw_unvote(struct device *dev)\n"
                "{\n"
                "\tstruct lpi_gpio_state *state = dev_get_drvdata(dev);\n"
                "\tstruct clk *hw_vote = state->lpass_core_hw_vote;\n",
                "int lpi_pinctrl_hw_unvote(struct device *dev)\n"
                "{\n"
                "\tstruct lpi_gpio_state *state;\n"
                "\tstruct clk *hw_vote;\n"
                "\n"
                "\tif (!dev)\n"
                "\t\treturn -EINVAL;\n"
                "\tstate = dev_get_drvdata(dev);\n"
                "\tif (!state)\n"
                "\t\treturn -EINVAL;\n"
                "\thw_vote = state->lpass_core_hw_vote;\n",
            ),
            (
                "\tif (!lpi_dev_up) {\n"
                "\t\tif (__ratelimit(&rtl))\n"
                "\t\t\tpr_err(\"%s: ADSP is down due to SSR, return\\n\",\n"
                "\t\t\t\t   __func__);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tret = lpi_pinctrl_hw_vote(lpi_dev);\n",
                "\tif (!lpi_dev_up || !lpi_dev) {\n"
                "\t\tif (__ratelimit(&rtl))\n"
                "\t\t\tpr_err(\"%s: ADSP is down due to SSR, return\\n\",\n"
                "\t\t\t\t   __func__);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (!pad || !pad->base)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = lpi_pinctrl_hw_vote(lpi_dev);\n",
            ),
            (
                "\tif (!lpi_dev_up) {\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tret = lpi_pinctrl_hw_vote(lpi_dev);\n",
                "\tif (!lpi_dev_up || !lpi_dev)\n"
                "\t\treturn 0;\n"
                "\tif (!pad || !pad->base)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = lpi_pinctrl_hw_vote(lpi_dev);\n",
            ),
            (
                "\tpad = pctldev->desc->pins[pin].drv_data;\n"
                "\n"
                "\tswitch (param) {\n"
                "\tcase PIN_CONFIG_BIAS_DISABLE:\n"
                "\t\targ = pad->pullup = LPI_GPIO_BIAS_DISABLE;\n"
                "\t\tbreak;\n"
                "\tcase PIN_CONFIG_BIAS_PULL_DOWN:\n"
                "\t\targ = pad->pullup == LPI_GPIO_PULL_DOWN;\n"
                "\t\tbreak;\n"
                "\tcase PIN_CONFIG_BIAS_BUS_HOLD:\n"
                "\t\targ = pad->pullup = LPI_GPIO_KEEPER;\n"
                "\t\tbreak;\n",
                "\tpad = pctldev->desc->pins[pin].drv_data;\n"
                "\tif (!pad)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tswitch (param) {\n"
                "\tcase PIN_CONFIG_BIAS_DISABLE:\n"
                "\t\targ = pad->pullup == LPI_GPIO_BIAS_DISABLE;\n"
                "\t\tbreak;\n"
                "\tcase PIN_CONFIG_BIAS_PULL_DOWN:\n"
                "\t\targ = pad->pullup == LPI_GPIO_PULL_DOWN;\n"
                "\t\tbreak;\n"
                "\tcase PIN_CONFIG_BIAS_BUS_HOLD:\n"
                "\t\targ = pad->pullup == LPI_GPIO_KEEPER;\n"
                "\t\tbreak;\n",
            ),
            (
                "\tunsigned int param, arg;\n"
                "\tint i, ret = 0;\n"
                "\tvolatile unsigned long val;\n"
                "\tstruct lpi_gpio_state *state = dev_get_drvdata(pctldev->dev);\n"
                "\n"
                "\tpad = pctldev->desc->pins[pin].drv_data;\n",
                "\tunsigned int param, arg;\n"
                "\tint i, j, ret = 0;\n"
                "\tvolatile unsigned long val;\n"
                "\tstruct lpi_gpio_state *state = dev_get_drvdata(pctldev->dev);\n"
                "\n"
                "\tpad = pctldev->desc->pins[pin].drv_data;\n"
                "\tif (!pad || !state)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\t\t\tval = lpi_gpio_read(pad, LPI_SLEW_REG_VAL_CTL);\n"
                "\t\t\tpad->offset = pad->slew_offset;\n"
                "\t\t\tfor (i = 0; i < LPI_SLEW_BITS_SIZE; i++) {\n"
                "\t\t\t\tif (arg & 0x01)\n"
                "\t\t\t\t\tset_bit(pad->offset, &val);\n"
                "\t\t\t\telse\n"
                "\t\t\t\t\tclear_bit(pad->offset, &val);\n"
                "\t\t\t\tpad->offset++;\n"
                "\t\t\t\targ = arg >> 1;\n"
                "\t\t\t}\n"
                "\t\t\tpad->offset = 0;\n"
                "\t\t\tlpi_gpio_write(pad, LPI_SLEW_REG_VAL_CTL, val);\n"
                "slew_exit:\n"
                "\t\t\tmutex_unlock(&state->slew_access_lock);\n"
                "\t\t\tbreak;\n",
                "\t\t\tif (pad->slew_offset > 32 - LPI_SLEW_BITS_SIZE) {\n"
                "\t\t\t\tdev_err(pctldev->dev,\n"
                "\t\t\t\t\t\"%s: invalid slew_offset %u for pin: %u\\n\",\n"
                "\t\t\t\t\t__func__, pad->slew_offset, pin);\n"
                "\t\t\t\tgoto slew_exit;\n"
                "\t\t\t}\n"
                "\t\t\tval = lpi_gpio_read(pad, LPI_SLEW_REG_VAL_CTL);\n"
                "\t\t\tpad->offset = pad->slew_offset;\n"
                "\t\t\tfor (j = 0; j < LPI_SLEW_BITS_SIZE; j++) {\n"
                "\t\t\t\tif (arg & 0x01)\n"
                "\t\t\t\t\tset_bit(pad->offset, &val);\n"
                "\t\t\t\telse\n"
                "\t\t\t\t\tclear_bit(pad->offset, &val);\n"
                "\t\t\t\tpad->offset++;\n"
                "\t\t\t\targ = arg >> 1;\n"
                "\t\t\t}\n"
                "\t\t\tpad->offset = 0;\n"
                "\t\t\tlpi_gpio_write(pad, LPI_SLEW_REG_VAL_CTL, val);\n"
                "slew_exit:\n"
                "\t\t\tpad->base = pad->gpio_base;\n"
                "\t\t\tpad->offset = pad->gpio_offset;\n"
                "\t\t\tmutex_unlock(&state->slew_access_lock);\n"
                "\t\t\tbreak;\n",
            ),
            (
                "\tval |= lpi_drive_to_regval(pad->strength) <<\n"
                "\t\tLPI_GPIO_REG_OUT_STRENGTH_SHIFT;\n",
                "\tval |= (lpi_drive_to_regval(pad->strength) <<\n"
                "\t\tLPI_GPIO_REG_OUT_STRENGTH_SHIFT) &\n"
                "\t\tLPI_GPIO_REG_OUT_STRENGTH_MASK;\n",
            ),
            (
                "\tpad = state->ctrl->desc->pins[pin].drv_data;\n"
                "\n"
                "\tvalue = lpi_gpio_read(pad, LPI_GPIO_REG_VAL_CTL);\n",
                "\tpad = state->ctrl->desc->pins[pin].drv_data;\n"
                "\tif (!pad)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tvalue = lpi_gpio_read(pad, LPI_GPIO_REG_VAL_CTL);\n",
            ),
            (
                "\tstatic bool initial_boot = true;\n"
                "\tstruct lpi_gpio_state *state = dev_get_drvdata(lpi_dev);\n"
                "\n"
                "\tpr_debug(\"%s: Service opcode 0x%lx\\n\", __func__, opcode);\n",
                "\tstatic bool initial_boot = true;\n"
                "\tstruct lpi_gpio_state *state;\n"
                "\n"
                "\tif (!lpi_dev)\n"
                "\t\treturn NOTIFY_OK;\n"
                "\tstate = dev_get_drvdata(lpi_dev);\n"
                "\tif (!state)\n"
                "\t\treturn NOTIFY_OK;\n"
                "\n"
                "\tpr_debug(\"%s: Service opcode 0x%lx\\n\", __func__, opcode);\n",
            ),
            (
                "\tWARN_ON(npins > ARRAY_SIZE(lpi_gpio_groups));\n",
                "\tif (npins <= 0 || (size_t)npins > ARRAY_SIZE(lpi_gpio_groups)) {\n"
                "\t\tdev_err(dev, \"%s: invalid gpios-count %d\\n\", __func__, npins);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\t\tslew_base = NULL;\n"
                "\t\tdev_dbg(dev, \"error in reading lpi slew register: %d\\n\",\n"
                "\t\t\t__func__, ret);\n",
                "\t\tslew_base = NULL;\n"
                "\t\tdev_dbg(dev, \"%s: error in reading lpi slew register: %d\\n\",\n"
                "\t\t\t__func__, ret);\n",
            ),
            (
                "\tstate->ctrl = devm_pinctrl_register(dev, pctrldesc, state);\n"
                "\tif (IS_ERR(state->ctrl))\n"
                "\t\treturn PTR_ERR(state->ctrl);\n",
                "\tstate->ctrl = devm_pinctrl_register(dev, pctrldesc, state);\n"
                "\tif (IS_ERR(state->ctrl)) {\n"
                "\t\tret = PTR_ERR(state->ctrl);\n"
                "\t\tgoto err_chip;\n"
                "\t}\n",
            ),
            (
                "err_range:\n"
                "\tgpiochip_remove(&state->chip);\n"
                "err_chip:\n"
                "\tmutex_destroy(&state->slew_access_lock);\n"
                "err_io:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int lpi_pinctrl_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct lpi_gpio_state *state = platform_get_drvdata(pdev);\n"
                "\n"
                "\tsnd_event_client_deregister(&pdev->dev);\n"
                "\taudio_notifier_deregister(\"lpi_tlmm\");\n"
                "\tgpiochip_remove(&state->chip);\n"
                "\tmutex_destroy(&state->slew_access_lock);\n",
                "err_range:\n"
                "\tlpi_dev_up = false;\n"
                "\tlpi_dev = NULL;\n"
                "\tgpiochip_remove(&state->chip);\n"
                "err_chip:\n"
                "\tmutex_destroy(&state->slew_access_lock);\n"
                "err_io:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int lpi_pinctrl_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct lpi_gpio_state *state = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (!state)\n"
                "\t\treturn 0;\n"
                "\tsnd_event_client_deregister(&pdev->dev);\n"
                "\taudio_notifier_deregister(\"lpi_tlmm\");\n"
                "\tlpi_dev_up = false;\n"
                "\tlpi_dev = NULL;\n"
                "\tgpiochip_remove(&state->chip);\n"
                "\tmutex_destroy(&state->slew_access_lock);\n",
            ),
        ],
    )

    # =========================================================================
    # 4. techpack/audio/soc/pinctrl-wcd.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/soc/pinctrl-wcd.c",
        "/* COS17_R9_W4_PINCTRL_WCD_FIX */",
        "pinctrl-wcd.c pindesc base-ptr free, == comparison, 1U shift, parent/npins/NULL guards",
        [
            (
                "\tret = regmap_update_bits(priv_data->map, addr, (1 << pad->offset),\n"
                "\t\t\t\t\tval << pad->offset);\n",
                "\tret = regmap_update_bits(priv_data->map, addr, (1U << pad->offset), /* COS17_R9_W4_PINCTRL_WCD_FIX */\n"
                "\t\t\t\t\tval << pad->offset);\n",
            ),
            (
                "\tpad = pctldev->desc->pins[pin].drv_data;\n"
                "\n"
                "\tswitch (param) {\n"
                "\tcase PIN_CONFIG_BIAS_PULL_DOWN:\n"
                "\t\targ = pad->pullup == WCD_GPIO_PULL_DOWN;\n"
                "\t\tbreak;\n"
                "\tcase PIN_CONFIG_BIAS_DISABLE:\n"
                "\t\targ = pad->pullup = WCD_GPIO_BIAS_DISABLE;\n"
                "\t\tbreak;\n",
                "\tpad = pctldev->desc->pins[pin].drv_data;\n"
                "\tif (!pad)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tswitch (param) {\n"
                "\tcase PIN_CONFIG_BIAS_PULL_DOWN:\n"
                "\t\targ = pad->pullup == WCD_GPIO_PULL_DOWN;\n"
                "\t\tbreak;\n"
                "\tcase PIN_CONFIG_BIAS_DISABLE:\n"
                "\t\targ = pad->pullup == WCD_GPIO_BIAS_DISABLE;\n"
                "\t\tbreak;\n",
            ),
            (
                "\tunsigned int param, arg;\n"
                "\tint i, ret;\n"
                "\n"
                "\tpad = pctldev->desc->pins[pin].drv_data;\n",
                "\tunsigned int param, arg;\n"
                "\tint i, ret = 0;\n"
                "\n"
                "\tpad = pctldev->desc->pins[pin].drv_data;\n"
                "\tif (!pad)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tpad = priv_data->ctrl->desc->pins[pin].drv_data;\n"
                "\n"
                "\tif (!pad->is_valid)\n"
                "\t\treturn -EINVAL;\n",
                "\tpad = priv_data->ctrl->desc->pins[pin].drv_data;\n"
                "\n"
                "\tif (!pad || !pad->is_valid)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (!npins) {\n"
                "\t\tdev_err(dev, \"%s: no.of pins are 0\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_priv_alloc;\n"
                "\t}\n"
                "\n"
                "\tpriv_data = devm_kzalloc(dev, sizeof(*priv_data), GFP_KERNEL);\n"
                "\tif (!priv_data) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_priv_alloc;\n"
                "\t}\n"
                "\n"
                "\tpriv_data->dev = dev;\n"
                "\tpriv_data->map = dev_get_regmap(dev->parent, NULL);\n",
                "\tif (!npins || npins > 32) {\n"
                "\t\tdev_err(dev, \"%s: invalid no.of pins %u\\n\", __func__, npins);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_priv_alloc;\n"
                "\t}\n"
                "\n"
                "\tpriv_data = devm_kzalloc(dev, sizeof(*priv_data), GFP_KERNEL);\n"
                "\tif (!priv_data) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_priv_alloc;\n"
                "\t}\n"
                "\n"
                "\tpriv_data->dev = dev;\n"
                "\tif (!dev->parent) {\n"
                "\t\tdev_err(dev, \"%s: parent device is NULL\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_regmap;\n"
                "\t}\n"
                "\tpriv_data->map = dev_get_regmap(dev->parent, NULL);\n",
            ),
            (
                "\tfor (i = 0; i < npins; i++, pindesc++) {\n"
                "\t\tname[i] = devm_kzalloc(dev, sizeof(char) * WCD_GPIO_STRING_LEN,\n"
                "\t\t\t\t       GFP_KERNEL);\n"
                "\t\tif (!name[i]) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto err_pin;\n"
                "\t\t}\n"
                "\t\tpad = &pads[i];\n"
                "\t\tpindesc->drv_data = pad;\n"
                "\t\tpindesc->number = i;\n"
                "\t\tsnprintf(name[i], (WCD_GPIO_STRING_LEN - 1), \"gpio%d\", (i+1));\n"
                "\t\tpindesc->name = name[i];\n"
                "\t\tpad->offset = i;\n"
                "\t\tpad->is_valid  = true;\n"
                "\t}\n",
                "\tfor (i = 0; i < npins; i++) {\n"
                "\t\tname[i] = devm_kzalloc(dev, sizeof(char) * WCD_GPIO_STRING_LEN,\n"
                "\t\t\t\t       GFP_KERNEL);\n"
                "\t\tif (!name[i]) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto err_pin;\n"
                "\t\t}\n"
                "\t\tpad = &pads[i];\n"
                "\t\tpindesc[i].drv_data = pad;\n"
                "\t\tpindesc[i].number = i;\n"
                "\t\tscnprintf(name[i], WCD_GPIO_STRING_LEN, \"gpio%d\", (i + 1));\n"
                "\t\tpindesc[i].name = name[i];\n"
                "\t\tpad->offset = i;\n"
                "\t\tpad->is_valid  = true;\n"
                "\t}\n",
            ),
            (
                "static int wcd_pinctrl_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct wcd_gpio_priv *priv_data = platform_get_drvdata(pdev);\n"
                "\n"
                "\tgpiochip_remove(&priv_data->chip);\n",
                "static int wcd_pinctrl_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct wcd_gpio_priv *priv_data = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (!priv_data)\n"
                "\t\treturn 0;\n"
                "\tgpiochip_remove(&priv_data->chip);\n",
            ),
        ],
    )

    # =========================================================================
    # 5. techpack/audio/soc/regmap-swr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/soc/regmap-swr.c",
        "/* COS17_R9_W4_REGMAP_SWR_FIX */",
        "regmap-swr.c count<addr_bytes underflow, div-by-zero, reg_size<u16 OOB, and NULL context guards",
        [
            (
                "static int regmap_swr_gather_write(void *context,\n"
                "\t\t\t\tconst void *reg, size_t reg_size,\n"
                "\t\t\t\tconst void *val, size_t val_len)\n"
                "{\n"
                "\tstruct device *dev = context;\n"
                "\tstruct swr_device *swr = to_swr_device(dev);\n"
                "\tstruct regmap *map = dev_get_regmap(dev, NULL);\n"
                "\tsize_t addr_bytes;\n"
                "\tsize_t val_bytes;\n"
                "\tint i, ret = 0;\n"
                "\tu16 reg_addr = 0;\n"
                "\tu8 *value;\n"
                "\n"
                "\tif (map == NULL) {\n"
                "\t\tdev_err(dev, \"%s: regmap is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\taddr_bytes = map->format.reg_bytes;\n"
                "\tif (swr == NULL) {\n"
                "\t\tdev_err(dev, \"%s: swr device is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (reg_size != addr_bytes) {\n"
                "\t\tdev_err(dev, \"%s: reg size %zd bytes not supported\\n\",\n"
                "\t\t\t__func__, reg_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\treg_addr = *(u16 *)reg;\n"
                "\tval_bytes = map->format.val_bytes;\n",
                "static int regmap_swr_gather_write(void *context,\n"
                "\t\t\t\tconst void *reg, size_t reg_size,\n"
                "\t\t\t\tconst void *val, size_t val_len)\n"
                "{\n"
                "\tstruct device *dev = context; /* COS17_R9_W4_REGMAP_SWR_FIX */\n"
                "\tstruct swr_device *swr;\n"
                "\tstruct regmap *map;\n"
                "\tsize_t addr_bytes;\n"
                "\tsize_t val_bytes;\n"
                "\tint i, ret = 0;\n"
                "\tu16 reg_addr = 0;\n"
                "\tu8 *value;\n"
                "\n"
                "\tif (!dev || !reg || (val_len && !val))\n"
                "\t\treturn -EINVAL;\n"
                "\tswr = to_swr_device(dev);\n"
                "\tmap = dev_get_regmap(dev, NULL);\n"
                "\tif (map == NULL) {\n"
                "\t\tdev_err(dev, \"%s: regmap is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\taddr_bytes = map->format.reg_bytes;\n"
                "\tif (swr == NULL) {\n"
                "\t\tdev_err(dev, \"%s: swr device is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (reg_size != addr_bytes || reg_size < sizeof(u16)) {\n"
                "\t\tdev_err(dev, \"%s: reg size %zd bytes not supported\\n\",\n"
                "\t\t\t__func__, reg_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\treg_addr = *(u16 *)reg;\n"
                "\tval_bytes = map->format.val_bytes;\n"
                "\tif (!val_bytes)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "static int regmap_swr_raw_multi_reg_write(void *context, const void *data,\n"
                "\t\t\t\t\t  size_t count)\n"
                "{\n"
                "\tstruct device *dev = context;\n"
                "\tstruct swr_device *swr = to_swr_device(dev);\n"
                "\tstruct regmap *map = dev_get_regmap(dev, NULL);\n"
                "\tsize_t addr_bytes;\n"
                "\tsize_t val_bytes;\n"
                "\tsize_t pad_bytes;\n"
                "\tsize_t num_regs;\n"
                "\tint i = 0;\n"
                "\tint ret = 0;\n"
                "\tu16 *reg;\n"
                "\tu8 *val;\n"
                "\tu8 *buf;\n"
                "\n"
                "\tif (swr == NULL) {\n"
                "\t\tdev_err(dev, \"%s: swr device is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (map == NULL) {\n"
                "\t\tdev_err(dev, \"%s: regmap is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\taddr_bytes = map->format.reg_bytes;\n"
                "\tval_bytes = map->format.val_bytes;\n"
                "\tpad_bytes = map->format.pad_bytes;\n"
                "\n"
                "\tif (addr_bytes + val_bytes + pad_bytes == 0) {\n"
                "\t\tdev_err(dev, \"%s: sum of addr, value and pad is 0\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tnum_regs = count / (addr_bytes + val_bytes + pad_bytes);\n",
                "static int regmap_swr_raw_multi_reg_write(void *context, const void *data,\n"
                "\t\t\t\t\t  size_t count)\n"
                "{\n"
                "\tstruct device *dev = context;\n"
                "\tstruct swr_device *swr;\n"
                "\tstruct regmap *map;\n"
                "\tsize_t addr_bytes;\n"
                "\tsize_t val_bytes;\n"
                "\tsize_t pad_bytes;\n"
                "\tsize_t num_regs;\n"
                "\tint i = 0;\n"
                "\tint ret = 0;\n"
                "\tu16 *reg;\n"
                "\tu8 *val;\n"
                "\tu8 *buf;\n"
                "\n"
                "\tif (!dev || !data)\n"
                "\t\treturn -EINVAL;\n"
                "\tswr = to_swr_device(dev);\n"
                "\tmap = dev_get_regmap(dev, NULL);\n"
                "\tif (swr == NULL) {\n"
                "\t\tdev_err(dev, \"%s: swr device is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (map == NULL) {\n"
                "\t\tdev_err(dev, \"%s: regmap is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\taddr_bytes = map->format.reg_bytes;\n"
                "\tval_bytes = map->format.val_bytes;\n"
                "\tpad_bytes = map->format.pad_bytes;\n"
                "\n"
                "\tif (addr_bytes < sizeof(u16) || !val_bytes) {\n"
                "\t\tdev_err(dev, \"%s: invalid addr_bytes %zu or val_bytes %zu\\n\",\n"
                "\t\t\t__func__, addr_bytes, val_bytes);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tnum_regs = count / (addr_bytes + val_bytes + pad_bytes);\n"
                "\tif (!num_regs)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "static int regmap_swr_write(void *context, const void *data, size_t count)\n"
                "{\n"
                "\tstruct device *dev = context;\n"
                "\tstruct regmap *map = dev_get_regmap(dev, NULL);\n"
                "\tsize_t addr_bytes;\n"
                "\tsize_t val_bytes;\n"
                "\tsize_t pad_bytes;\n"
                "\n"
                "\tif (map == NULL) {\n"
                "\t\tdev_err(dev, \"%s: regmap is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\taddr_bytes = map->format.reg_bytes;\n"
                "\tval_bytes = map->format.val_bytes;\n"
                "\tpad_bytes = map->format.pad_bytes;\n"
                "\n"
                "\tWARN_ON(count < addr_bytes);\n",
                "static int regmap_swr_write(void *context, const void *data, size_t count)\n"
                "{\n"
                "\tstruct device *dev = context;\n"
                "\tstruct regmap *map;\n"
                "\tsize_t addr_bytes;\n"
                "\tsize_t val_bytes;\n"
                "\tsize_t pad_bytes;\n"
                "\n"
                "\tif (!dev || !data)\n"
                "\t\treturn -EINVAL;\n"
                "\tmap = dev_get_regmap(dev, NULL);\n"
                "\tif (map == NULL) {\n"
                "\t\tdev_err(dev, \"%s: regmap is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\taddr_bytes = map->format.reg_bytes;\n"
                "\tval_bytes = map->format.val_bytes;\n"
                "\tpad_bytes = map->format.pad_bytes;\n"
                "\n"
                "\tif (WARN_ON(count < addr_bytes))\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "static int regmap_swr_read(void *context,\n"
                "\t\t\tconst void *reg, size_t reg_size,\n"
                "\t\t\tvoid *val, size_t val_size)\n"
                "{\n"
                "\tstruct device *dev = context;\n"
                "\tstruct swr_device *swr = to_swr_device(dev);\n"
                "\tstruct regmap *map = dev_get_regmap(dev, NULL);\n"
                "\tsize_t addr_bytes;\n"
                "\tint ret = 0;\n"
                "\tu16 reg_addr = 0;\n"
                "\n"
                "\tif (map == NULL) {\n"
                "\t\tdev_err(dev, \"%s: regmap is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\taddr_bytes = map->format.reg_bytes;\n"
                "\tif (swr == NULL) {\n"
                "\t\tdev_err(dev, \"%s: swr is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (reg_size != addr_bytes) {\n",
                "static int regmap_swr_read(void *context,\n"
                "\t\t\tconst void *reg, size_t reg_size,\n"
                "\t\t\tvoid *val, size_t val_size)\n"
                "{\n"
                "\tstruct device *dev = context;\n"
                "\tstruct swr_device *swr;\n"
                "\tstruct regmap *map;\n"
                "\tsize_t addr_bytes;\n"
                "\tint ret = 0;\n"
                "\tu16 reg_addr = 0;\n"
                "\n"
                "\tif (!dev || !reg || !val)\n"
                "\t\treturn -EINVAL;\n"
                "\tswr = to_swr_device(dev);\n"
                "\tmap = dev_get_regmap(dev, NULL);\n"
                "\tif (map == NULL) {\n"
                "\t\tdev_err(dev, \"%s: regmap is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\taddr_bytes = map->format.reg_bytes;\n"
                "\tif (swr == NULL) {\n"
                "\t\tdev_err(dev, \"%s: swr is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (reg_size != addr_bytes || reg_size < sizeof(u16)) {\n",
            ),
        ],
    )

    # =========================================================================
    # 6. techpack/audio/soc/snd_event.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/soc/snd_event.c",
        "/* COS17_R9_W4_SND_EVENT_FIX */",
        "snd_event.c NULL deref & UAF on client deregister, krealloc leak, master race, attached reset",
        [
            (
                "\tfor (i = 0; i < master->clients->num_clients; i++) {\n"
                "\t\tc = master->clients->cl_arr[i].clnt;\n"
                "\t\tnew_fwk_state &= c->state;\n"
                "\t}\n"
                "\tnew_fwk_state &= master->state;\n"
                "\n"
                "\tif (master->fwk_state ^ new_fwk_state) {\n"
                "\t\tif (new_fwk_state) {\n"
                "\t\t\tfor (i = 0; i < master->clients->num_clients; i++) {\n"
                "\t\t\t\tc = master->clients->cl_arr[i].clnt;\n"
                "\t\t\t\tif (c->ops->enable) {\n"
                "\t\t\t\t\tret = c->ops->enable(c->dev, c->data);\n"
                "\t\t\t\t\tif (ret) {\n"
                "\t\t\t\t\t\tdev_err(c->dev,\n"
                "\t\t\t\t\t\t\t\"%s: enable failed\\n\",\n"
                "\t\t\t\t\t\t\t__func__);\n"
                "\t\t\t\t\t\tgoto dev_en_failed;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tif (master->ops->enable) {\n"
                "\t\t\t\tret = master->ops->enable(master->dev,\n"
                "\t\t\t\t\t\t\t  master->data);\n"
                "\t\t\t\tif (ret) {\n"
                "\t\t\t\t\tdev_err(master->dev,\n"
                "\t\t\t\t\t\t\"%s: enable failed\\n\",\n"
                "\t\t\t\t\t\t__func__);\n"
                "\t\t\t\t\tgoto mstr_en_failed;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tif (master->ops->disable)\n"
                "\t\t\t\tmaster->ops->disable(master->dev,\n"
                "\t\t\t\t\t\t     master->data);\n"
                "\t\t\tfor (i = 0; i < master->clients->num_clients; i++) {\n"
                "\t\t\t\tc = master->clients->cl_arr[i].clnt;\n"
                "\t\t\t\tif (c->ops->disable)\n"
                "\t\t\t\t\tc->ops->disable(c->dev, c->data);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tmaster->fwk_state = new_fwk_state;\n"
                "\t}\n"
                "\tgoto exit;\n"
                "\n"
                "mstr_en_failed:\n"
                "\ti = master->clients->num_clients;\n"
                "dev_en_failed:\n"
                "\tfor (; i > 0; i--) {\n"
                "\t\tc = master->clients->cl_arr[i - 1].clnt;\n"
                "\t\tif (c->ops->disable)\n"
                "\t\t\tc->ops->disable(c->dev, c->data);\n"
                "\t}\n",
                "\tif (!master || !master->clients || !master->clients->cl_arr) /* COS17_R9_W4_SND_EVENT_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\tfor (i = 0; i < master->clients->num_clients; i++) {\n"
                "\t\tc = master->clients->cl_arr[i].clnt;\n"
                "\t\tif (!c) {\n"
                "\t\t\tnew_fwk_state = false;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tnew_fwk_state &= c->state;\n"
                "\t}\n"
                "\tnew_fwk_state &= master->state;\n"
                "\n"
                "\tif (master->fwk_state ^ new_fwk_state) {\n"
                "\t\tif (new_fwk_state) {\n"
                "\t\t\tfor (i = 0; i < master->clients->num_clients; i++) {\n"
                "\t\t\t\tc = master->clients->cl_arr[i].clnt;\n"
                "\t\t\t\tif (c && c->ops && c->ops->enable) {\n"
                "\t\t\t\t\tret = c->ops->enable(c->dev, c->data);\n"
                "\t\t\t\t\tif (ret) {\n"
                "\t\t\t\t\t\tdev_err(c->dev,\n"
                "\t\t\t\t\t\t\t\"%s: enable failed\\n\",\n"
                "\t\t\t\t\t\t\t__func__);\n"
                "\t\t\t\t\t\tgoto dev_en_failed;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tif (master->ops && master->ops->enable) {\n"
                "\t\t\t\tret = master->ops->enable(master->dev,\n"
                "\t\t\t\t\t\t\t  master->data);\n"
                "\t\t\t\tif (ret) {\n"
                "\t\t\t\t\tdev_err(master->dev,\n"
                "\t\t\t\t\t\t\"%s: enable failed\\n\",\n"
                "\t\t\t\t\t\t__func__);\n"
                "\t\t\t\t\tgoto mstr_en_failed;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tif (master->ops && master->ops->disable)\n"
                "\t\t\t\tmaster->ops->disable(master->dev,\n"
                "\t\t\t\t\t\t     master->data);\n"
                "\t\t\tfor (i = 0; i < master->clients->num_clients; i++) {\n"
                "\t\t\t\tc = master->clients->cl_arr[i].clnt;\n"
                "\t\t\t\tif (c && c->ops && c->ops->disable)\n"
                "\t\t\t\t\tc->ops->disable(c->dev, c->data);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tmaster->fwk_state = new_fwk_state;\n"
                "\t}\n"
                "\tgoto exit;\n"
                "\n"
                "mstr_en_failed:\n"
                "\ti = master->clients->num_clients;\n"
                "dev_en_failed:\n"
                "\tfor (; i > 0; i--) {\n"
                "\t\tc = master->clients->cl_arr[i - 1].clnt;\n"
                "\t\tif (c && c->ops && c->ops->disable)\n"
                "\t\t\tc->ops->disable(c->dev, c->data);\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 0; i < clients->num_clients; i++) {\n"
                "\t\tstruct snd_event_client_array *c_arr = &clients->cl_arr[i];\n"
                "\t\tstruct snd_event_client *c;\n"
                "\n"
                "\t\tif (c_arr->dev) {\n"
                "\t\t\tpr_err(\"%s: client already present dev=%pK\\n\",\n"
                "\t\t\t\t __func__, c_arr->dev);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tlist_for_each_entry(c, &snd_event_client_list, node) {\n"
                "\t\t\tif (c->attached)\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\tif (c_arr->compare(c->dev, c_arr->data)) {\n",
                "\tif (!clients || !clients->cl_arr)\n"
                "\t\treturn -EINVAL;\n"
                "\tfor (i = 0; i < clients->num_clients; i++) {\n"
                "\t\tstruct snd_event_client_array *c_arr = &clients->cl_arr[i];\n"
                "\t\tstruct snd_event_client *c;\n"
                "\n"
                "\t\tif (c_arr->dev) {\n"
                "\t\t\tpr_err(\"%s: client already present dev=%pK\\n\",\n"
                "\t\t\t\t __func__, c_arr->dev);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tlist_for_each_entry(c, &snd_event_client_list, node) {\n"
                "\t\t\tif (c->attached)\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\tif (c_arr->compare && c_arr->compare(c->dev, c_arr->data)) {\n",
            ),
            (
                "\tif (master) {\n"
                "\t\tstruct snd_event_client *d;\n"
                "\t\tbool dev_found = false;\n"
                "\n"
                "\t\tfor (i = 0; i < master->clients->num_clients; i++) {\n"
                "\t\t\td = master->clients->cl_arr[i].clnt;\n"
                "\t\t\tif (c->dev == d->dev) {\n"
                "\t\t\t\tdev_found = true;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (dev_found ) {\n"
                "\t\t\tif(master->clients_found) {\n"
                "\t\t\t\tret = check_and_update_fwk_state();\n"
                "\t\t\t\tmaster->clients_found = false;\n"
                "\t\t\t}\n"
                "\t\t\tmaster->clients->cl_arr[i].dev = NULL;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (master && master->clients && master->clients->cl_arr) {\n"
                "\t\tstruct snd_event_client *d;\n"
                "\t\tbool dev_found = false;\n"
                "\n"
                "\t\tfor (i = 0; i < master->clients->num_clients; i++) {\n"
                "\t\t\td = master->clients->cl_arr[i].clnt;\n"
                "\t\t\tif (d && c->dev == d->dev) {\n"
                "\t\t\t\tdev_found = true;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (dev_found) {\n"
                "\t\t\tif (master->clients_found) {\n"
                "\t\t\t\tret = check_and_update_fwk_state();\n"
                "\t\t\t\tmaster->clients_found = false;\n"
                "\t\t\t}\n"
                "\t\t\tmaster->clients->cl_arr[i].dev = NULL;\n"
                "\t\t\tmaster->clients->cl_arr[i].clnt = NULL;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "void snd_event_mstr_add_client(struct snd_event_clients **snd_clients,\n"
                "\t\t\t       int (*compare)(struct device *, void *),\n"
                "\t\t\t       void *data)\n"
                "{\n"
                "\tstruct snd_event_clients *client = *snd_clients;\n",
                "void snd_event_mstr_add_client(struct snd_event_clients **snd_clients,\n"
                "\t\t\t       int (*compare)(struct device *, void *),\n"
                "\t\t\t       void *data)\n"
                "{\n"
                "\tstruct snd_event_clients *client;\n"
                "\n"
                "\tif (!snd_clients)\n"
                "\t\treturn;\n"
                "\tclient = *snd_clients;\n",
            ),
            (
                "\t\tnew = krealloc(client->cl_arr,\n"
                "\t\t\t       (client->num_clients + 1) * sizeof(*new),\n"
                "\t\t\t       GFP_KERNEL | __GFP_ZERO);\n"
                "\t\tif (!new) {\n"
                "\t\t\t*snd_clients = ERR_PTR(-ENOMEM);\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
                "\t\tnew = krealloc(client->cl_arr,\n"
                "\t\t\t       (client->num_clients + 1) * sizeof(*new),\n"
                "\t\t\t       GFP_KERNEL | __GFP_ZERO);\n"
                "\t\tif (!new) {\n"
                "\t\t\tkfree(client->cl_arr);\n"
                "\t\t\tkfree(client);\n"
                "\t\t\t*snd_clients = ERR_PTR(-ENOMEM);\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
            ),
            (
                "\tmutex_lock(&snd_event_mutex);\n"
                "\n"
                "\tmaster = new_master;\n",
                "\tmutex_lock(&snd_event_mutex);\n"
                "\tif (master) {\n"
                "\t\tdev_err(dev, \"%s: master already allocated with %pK\\n\",\n"
                "\t\t\t__func__, master->dev);\n"
                "\t\tkfree(new_master);\n"
                "\t\tret = -EALREADY;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tmaster = new_master;\n",
            ),
            (
                "int snd_event_master_deregister(struct device *dev)\n"
                "{\n"
                "\tint ret = 0;\n",
                "int snd_event_master_deregister(struct device *dev)\n"
                "{\n"
                "\tstruct snd_event_client *c;\n"
                "\tint ret = 0;\n",
            ),
            (
                "\tkfree(master->clients->cl_arr);\n"
                "\tkfree(master->clients);\n"
                "\tkfree(master);\n"
                "\tmaster = NULL;\n",
                "\tlist_for_each_entry(c, &snd_event_client_list, node)\n"
                "\t\tc->attached = false;\n"
                "\tif (master->clients) {\n"
                "\t\tkfree(master->clients->cl_arr);\n"
                "\t\tkfree(master->clients);\n"
                "\t}\n"
                "\tkfree(master);\n"
                "\tmaster = NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 7. techpack/audio/soc/soundwire.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/soc/soundwire.c",
        "/* COS17_R9_W4_SOUNDWIRE_FIX */",
        "soundwire.c put_device on register fail, swr_port_response mlock/bounds, NULL/match/init fixes",
        [
            (
                "void swr_remove_device(struct swr_device *swr_dev)\n"
                "{\n"
                "\tstruct swr_device *swr_dev_loop, *safe;\n"
                "\n"
                "\t/*\n"
                "\t * master still has reference to all nodes and deletes\n"
                "\t * at platform_unregister, so need to init the deleted\n"
                "\t * entry\n"
                "\t */\n"
                "\tlist_for_each_entry_safe(swr_dev_loop, safe,\n"
                "\t\t\t\t &swr_dev->master->devices,\n"
                "\t\t\t\t dev_list) {\n"
                "\t\tif (swr_dev == swr_dev_loop)\n"
                "\t\t\tlist_del_init(&swr_dev_loop->dev_list);\n"
                "\t}\n"
                "}\n",
                "void swr_remove_device(struct swr_device *swr_dev)\n"
                "{\n"
                "\tstruct swr_device *swr_dev_loop, *safe; /* COS17_R9_W4_SOUNDWIRE_FIX */\n"
                "\n"
                "\tif (!swr_dev || !swr_dev->master)\n"
                "\t\treturn;\n"
                "\t/*\n"
                "\t * master still has reference to all nodes and deletes\n"
                "\t * at platform_unregister, so need to init the deleted\n"
                "\t * entry\n"
                "\t */\n"
                "\tmutex_lock(&swr_dev->master->mlock);\n"
                "\tlist_for_each_entry_safe(swr_dev_loop, safe,\n"
                "\t\t\t\t &swr_dev->master->devices,\n"
                "\t\t\t\t dev_list) {\n"
                "\t\tif (swr_dev == swr_dev_loop)\n"
                "\t\t\tlist_del_init(&swr_dev_loop->dev_list);\n"
                "\t}\n"
                "\tmutex_unlock(&swr_dev->master->mlock);\n"
                "}\n",
            ),
            (
                "\tif (!master || !swr_master_get(master)) {\n"
                "\t\tpr_err(\"%s: master is NULL\\n\", __func__);\n"
                "\t\treturn NULL;\n"
                "\t}\n",
                "\tif (!master || !info || !swr_master_get(master)) {\n"
                "\t\tpr_err(\"%s: master or info is NULL\\n\", __func__);\n"
                "\t\treturn NULL;\n"
                "\t}\n",
            ),
            (
                "err_out:\n"
                "\tdev_dbg(&master->dev, \"Failed to register swr device %s at 0x%lx %d\\n\",\n"
                "\t\tswr->name, swr->addr, result);\n"
                "\tswr_master_put(master);\n"
                "\tkfree(swr);\n"
                "\treturn NULL;\n",
                "err_out:\n"
                "\tdev_dbg(&master->dev, \"Failed to register swr device %s at 0x%lx %d\\n\",\n"
                "\t\tswr->name, swr->addr, result);\n"
                "\tput_device(&swr->dev);\n"
                "\treturn NULL;\n",
            ),
            (
                "void swr_port_response(struct swr_master *mstr, u8 tid)\n"
                "{\n"
                "\tstruct swr_params *txn;\n"
                "\n"
                "\ttxn = mstr->port_txn[tid];\n"
                "\n"
                "\tif (txn == NULL) {\n"
                "\t\tdev_err(&mstr->dev, \"%s: transaction is already NULL\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tmstr->port_txn[tid] = NULL;\n"
                "\tkfree(txn);\n"
                "}\n",
                "void swr_port_response(struct swr_master *mstr, u8 tid)\n"
                "{\n"
                "\tstruct swr_params *txn;\n"
                "\n"
                "\tif (!mstr)\n"
                "\t\treturn;\n"
                "\tmutex_lock(&mstr->mlock);\n"
                "\tif (!mstr->port_txn || tid >= mstr->last_tid) {\n"
                "\t\tdev_err(&mstr->dev, \"%s: invalid tid %u (last_tid %u)\\n\",\n"
                "\t\t\t__func__, tid, mstr->last_tid);\n"
                "\t\tmutex_unlock(&mstr->mlock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\ttxn = mstr->port_txn[tid];\n"
                "\tmstr->port_txn[tid] = NULL;\n"
                "\tmutex_unlock(&mstr->mlock);\n"
                "\n"
                "\tif (txn == NULL) {\n"
                "\t\tdev_err(&mstr->dev, \"%s: transaction is already NULL\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tkfree(txn);\n"
                "}\n",
            ),
            (
                "\tstruct swr_params *txn = NULL;\n"
                "\tstruct swr_params **temp_txn = NULL;\n"
                "\tstruct swr_master *master = dev->master;\n"
                "\n"
                "\tif (!master) {\n"
                "\t\tpr_err(\"%s: Master is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (num_port > SWR_MAX_DEV_PORT_NUM) {\n"
                "\t\tdev_err(&master->dev, \"%s: num_port %d exceeds max port %d\\n\",\n"
                "\t\t\t__func__, num_port, SWR_MAX_DEV_PORT_NUM);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tstruct swr_params *txn = NULL;\n"
                "\tstruct swr_params **temp_txn = NULL;\n"
                "\tstruct swr_master *master;\n"
                "\n"
                "\tif (!dev || !dev->master || !port_id || !ch_mask ||\n"
                "\t    !ch_rate || !num_ch || !port_type) {\n"
                "\t\tpr_err(\"%s: Invalid arguments\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmaster = dev->master;\n"
                "\tif (!master->connect_port)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (num_port > SWR_MAX_DEV_PORT_NUM) {\n"
                "\t\tdev_err(&master->dev, \"%s: num_port %d exceeds max port %d\\n\",\n"
                "\t\t\t__func__, num_port, SWR_MAX_DEV_PORT_NUM);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tstruct swr_params *txn = NULL;\n"
                "\tstruct swr_params **temp_txn = NULL;\n"
                "\tstruct swr_master *master = dev->master;\n"
                "\n"
                "\tif (!master) {\n"
                "\t\tpr_err(\"%s: Master is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (num_port > SWR_MAX_DEV_PORT_NUM) {\n",
                "\tstruct swr_params *txn = NULL;\n"
                "\tstruct swr_params **temp_txn = NULL;\n"
                "\tstruct swr_master *master;\n"
                "\n"
                "\tif (!dev || !dev->master || !port_id || !ch_mask || !port_type) {\n"
                "\t\tpr_err(\"%s: Invalid arguments\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmaster = dev->master;\n"
                "\tif (!master->disconnect_port)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (num_port > SWR_MAX_DEV_PORT_NUM) {\n",
            ),
            (
                "int swr_get_logical_dev_num(struct swr_device *dev, u64 dev_id,\n"
                "\t\t\tu8 *dev_num)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct swr_master *master = dev->master;\n"
                "\n"
                "\tif (!master) {\n"
                "\t\tpr_err(\"%s: Master is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_lock(&master->mlock);\n"
                "\tret = master->get_logical_dev_num(master, dev_id, dev_num);\n"
                "\tmutex_unlock(&master->mlock);\n"
                "\treturn ret;\n"
                "}\n",
                "int swr_get_logical_dev_num(struct swr_device *dev, u64 dev_id,\n"
                "\t\t\tu8 *dev_num)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct swr_master *master;\n"
                "\n"
                "\tif (!dev || !dev->master || !dev_num) {\n"
                "\t\tpr_err(\"%s: Invalid arguments\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmaster = dev->master;\n"
                "\tif (!master->get_logical_dev_num)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&master->mlock);\n"
                "\tret = master->get_logical_dev_num(master, dev_id, dev_num);\n"
                "\tmutex_unlock(&master->mlock);\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "int swr_device_wakeup_vote(struct swr_device *dev)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct swr_master *master = dev->master;\n"
                "\n"
                "\tif (!master) {\n"
                "\t\tpr_err(\"%s: Master is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "int swr_device_wakeup_vote(struct swr_device *dev)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct swr_master *master;\n"
                "\n"
                "\tif (!dev || !dev->master) {\n"
                "\t\tpr_err(\"%s: dev or master is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmaster = dev->master;\n",
            ),
            (
                "int swr_device_wakeup_unvote(struct swr_device *dev)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct swr_master *master = dev->master;\n"
                "\n"
                "\tif (!master) {\n"
                "\t\tpr_err(\"%s: Master is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "int swr_device_wakeup_unvote(struct swr_device *dev)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct swr_master *master;\n"
                "\n"
                "\tif (!dev || !dev->master) {\n"
                "\t\tpr_err(\"%s: dev or master is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmaster = dev->master;\n",
            ),
            (
                "int swr_read(struct swr_device *dev, u8 dev_num, u16 reg_addr,\n"
                "\t     void *buf, u32 len)\n"
                "{\n"
                "\tstruct swr_master *master = dev->master;\n"
                "\n"
                "\tif (!master)\n"
                "\t\treturn -EINVAL;\n"
                "\treturn master->read(master, dev_num, reg_addr, buf, len);\n"
                "}\n",
                "int swr_read(struct swr_device *dev, u8 dev_num, u16 reg_addr,\n"
                "\t     void *buf, u32 len)\n"
                "{\n"
                "\tstruct swr_master *master;\n"
                "\n"
                "\tif (!dev || !dev->master || !dev->master->read)\n"
                "\t\treturn -EINVAL;\n"
                "\tmaster = dev->master;\n"
                "\treturn master->read(master, dev_num, reg_addr, buf, len);\n"
                "}\n",
            ),
            (
                "int swr_write(struct swr_device *dev, u8 dev_num, u16 reg_addr,\n"
                "\t      const void *buf)\n"
                "{\n"
                "\tstruct swr_master *master = dev->master;\n"
                "\n"
                "\tif (!master)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (dev->group_id) {\n"
                "\t\tif (master->gr_sid != dev_num) {\n"
                "\t\t\tif (!master->gr_sid)\n"
                "\t\t\t\tmaster->gr_sid = dev_num;\n"
                "\t\t\telse\n"
                "\t\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tdev_num = dev->group_id;\n"
                "\t}\n"
                "\treturn master->write(master, dev_num, reg_addr, buf);\n"
                "}\n",
                "int swr_write(struct swr_device *dev, u8 dev_num, u16 reg_addr,\n"
                "\t      const void *buf)\n"
                "{\n"
                "\tstruct swr_master *master;\n"
                "\n"
                "\tif (!dev || !dev->master || !dev->master->write)\n"
                "\t\treturn -EINVAL;\n"
                "\tmaster = dev->master;\n"
                "\n"
                "\tif (dev->group_id) {\n"
                "\t\tif (master->gr_sid != dev_num) {\n"
                "\t\t\tif (!master->gr_sid)\n"
                "\t\t\t\tmaster->gr_sid = dev_num;\n"
                "\t\t\telse\n"
                "\t\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tdev_num = dev->group_id;\n"
                "\t}\n"
                "\treturn master->write(master, dev_num, reg_addr, buf);\n"
                "}\n",
            ),
            (
                "\tswr = swr_new_device(master, bi);\n"
                "\tif (!swr)\n"
                "\t\tdev_err(&master->dev, \"can't create new device for %s\\n\",\n"
                "\t\t\tbi->swr_slave->name);\n",
                "\tswr = swr_new_device(master, bi);\n"
                "\tif (!swr)\n"
                "\t\tdev_err(&master->dev, \"can't create new device for %s\\n\",\n"
                "\t\t\tbi->name);\n",
            ),
            (
                "void swr_unregister_master(struct swr_master *master)\n"
                "{\n"
                "\tint dummy;\n"
                "\tstruct swr_master *m_ctrl;\n"
                "\n"
                "\tmutex_lock(&swr_lock);\n"
                "\tm_ctrl = idr_find(&master_idr, master->bus_num);\n"
                "\tmutex_unlock(&swr_lock);\n"
                "\tif (m_ctrl != master)\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&board_lock);\n"
                "\tlist_del(&master->list);\n"
                "\tmutex_unlock(&board_lock);\n"
                "\n"
                "\t/* free bus id */\n"
                "\tmutex_lock(&swr_lock);\n"
                "\tidr_remove(&master_idr, master->bus_num);\n"
                "\tmutex_unlock(&swr_lock);\n"
                "\n"
                "\tdummy = device_for_each_child(&master->dev, NULL, __unregister);\n"
                "\tdevice_unregister(&master->dev);\n"
                "}\n",
                "void swr_unregister_master(struct swr_master *master)\n"
                "{\n"
                "\tint dummy, i;\n"
                "\tstruct swr_master *m_ctrl;\n"
                "\n"
                "\tif (!master)\n"
                "\t\treturn;\n"
                "\tmutex_lock(&swr_lock);\n"
                "\tm_ctrl = idr_find(&master_idr, master->bus_num);\n"
                "\tmutex_unlock(&swr_lock);\n"
                "\tif (m_ctrl != master)\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&board_lock);\n"
                "\tlist_del_init(&master->list);\n"
                "\tmutex_unlock(&board_lock);\n"
                "\n"
                "\t/* free bus id */\n"
                "\tmutex_lock(&swr_lock);\n"
                "\tidr_remove(&master_idr, master->bus_num);\n"
                "\tmutex_unlock(&swr_lock);\n"
                "\n"
                "\tdummy = device_for_each_child(&master->dev, NULL, __unregister);\n"
                "\tmutex_lock(&master->mlock);\n"
                "\tif (master->port_txn) {\n"
                "\t\tfor (i = 0; i < master->last_tid; i++)\n"
                "\t\t\tkfree(master->port_txn[i]);\n"
                "\t\tkfree(master->port_txn);\n"
                "\t\tmaster->port_txn = NULL;\n"
                "\t\tmaster->last_tid = 0;\n"
                "\t}\n"
                "\tmutex_unlock(&master->mlock);\n"
                "\tdevice_unregister(&master->dev);\n"
                "}\n",
            ),
            (
                "int swr_register_master(struct swr_master *master)\n"
                "{\n"
                "\tint id;\n"
                "\tint status = 0;\n"
                "\n"
                "\tmutex_lock(&swr_lock);\n",
                "int swr_register_master(struct swr_master *master)\n"
                "{\n"
                "\tint id;\n"
                "\tint status = 0;\n"
                "\n"
                "\tif (!master)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&swr_lock);\n",
            ),
            (
                "\tmutex_init(&master->mlock);\n"
                "\tstatus = device_register(&master->dev);\n"
                "\tif (status < 0)\n"
                "\t\tgoto done;\n"
                "\n"
                "\tINIT_LIST_HEAD(&master->devices);\n"
                "\tpr_debug(\"%s: SWR master registered successfully %s\\n\",\n"
                "\t\t__func__, dev_name(&master->dev));\n"
                "\treturn 0;\n"
                "\n"
                "done:\n"
                "\tidr_remove(&master_idr, master->bus_num);\n"
                "\treturn status;\n",
                "\tmutex_init(&master->mlock);\n"
                "\tINIT_LIST_HEAD(&master->devices);\n"
                "\tINIT_LIST_HEAD(&master->list);\n"
                "\tstatus = device_register(&master->dev);\n"
                "\tif (status < 0) {\n"
                "\t\tput_device(&master->dev);\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"%s: SWR master registered successfully %s\\n\",\n"
                "\t\t__func__, dev_name(&master->dev));\n"
                "\treturn 0;\n"
                "\n"
                "done:\n"
                "\tmutex_lock(&swr_lock);\n"
                "\tidr_remove(&master_idr, master->bus_num);\n"
                "\tmutex_unlock(&swr_lock);\n"
                "\treturn status;\n",
            ),
            (
                "\tif (!drv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (dev->type == &swr_dev_type) {\n"
                "\t\tswr_dev = to_swr_device(dev);\n"
                "\t\tif (!swr_dev)\n"
                "\t\t\treturn -EINVAL;\n",
                "\tif (!drv)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (dev->type == &swr_dev_type) {\n"
                "\t\tswr_dev = to_swr_device(dev);\n"
                "\t\tif (!swr_dev)\n"
                "\t\t\treturn 0;\n",
            ),
            (
                "\tretval = bus_register(&soundwire_type);\n"
                "\tif (!retval)\n"
                "\t\tretval = device_register(&soundwire_dev);\n"
                "\n"
                "\tif (retval)\n"
                "\t\tbus_unregister(&soundwire_type);\n",
                "\tretval = bus_register(&soundwire_type);\n"
                "\tif (retval)\n"
                "\t\treturn retval;\n"
                "\n"
                "\tretval = device_register(&soundwire_dev);\n"
                "\tif (retval) {\n"
                "\t\tput_device(&soundwire_dev);\n"
                "\t\tbus_unregister(&soundwire_type);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 8. techpack/audio/soc/swr-mstr-ctrl.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/soc/swr-mstr-ctrl.c",
        "/* COS17_R9_W4_SWR_MSTR_CTRL_FIX */",
        "swr-mstr-ctrl.c live port_mapping OOB, IRQ/PM/lock-order fixes, stack flush, port_param & probe/remove cleanup",
        [
            (
                "static u8 swrm_get_device_id(struct swr_mstr_ctrl *swrm, u8 devnum)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tfor (i = 1; i < (swrm->num_dev + 1); i++) {\n"
                "\t\tif (swrm->logical_dev[devnum] == swrm->phy_dev[i])\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (i == (swrm->num_dev + 1)) {\n"
                "\t\tpr_info(\"%s: could not find the slave\\n\", __func__);\n"
                "\t\ti = devnum;\n"
                "\t}\n"
                "\n"
                "\treturn i;\n"
                "}\n",
                "static u8 swrm_get_device_id(struct swr_mstr_ctrl *swrm, u8 devnum)\n"
                "{\n"
                "\tint i; /* COS17_R9_W4_SWR_MSTR_CTRL_FIX */\n"
                "\n"
                "\tif (devnum >= ARRAY_SIZE(swrm->logical_dev))\n"
                "\t\treturn devnum;\n"
                "\tfor (i = 1; i < (swrm->num_dev + 1) &&\n"
                "\t     i < ARRAY_SIZE(swrm->phy_dev); i++) {\n"
                "\t\tif (swrm->logical_dev[devnum] == swrm->phy_dev[i])\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (i >= (swrm->num_dev + 1) || i >= ARRAY_SIZE(swrm->phy_dev)) {\n"
                "\t\tpr_info(\"%s: could not find the slave\\n\", __func__);\n"
                "\t\ti = devnum;\n"
                "\t}\n"
                "\n"
                "\treturn i;\n"
                "}\n",
            ),
            (
                "\t\tif (token) {\n"
                "\t\t\tif ((token[1] == 'x') || (token[1] == 'X'))\n",
                "\t\tif (token) {\n"
                "\t\t\tif (token[0] == '\\0')\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tif ((token[1] == 'x') || (token[1] == 'X'))\n",
            ),
            (
                "\tif (!ubuf || !ppos)\n"
                "\t\treturn 0;\n"
                "\n"
                "\ti = ((int) *ppos + SWRM_BASE);\n"
                "\n"
                "\tfor (; i <= SWRM_MAX_REGISTER; i += 4) {\n"
                "\t\tusleep_range(100, 150);\n"
                "\t\treg_val = swr_master_read(swrm, i);\n"
                "\t\tlen = snprintf(tmp_buf, 25, \"0x%.3x: 0x%.2x\\n\", i, reg_val);\n"
                "\t\tif (len < 0) {\n",
                "\tif (!ubuf || !ppos || count <= 1)\n"
                "\t\treturn 0;\n"
                "\n"
                "\ti = ((int) *ppos + SWRM_BASE);\n"
                "\n"
                "\tfor (; i <= SWRM_MAX_REGISTER; i += 4) {\n"
                "\t\tusleep_range(100, 150);\n"
                "\t\treg_val = swr_master_read(swrm, i);\n"
                "\t\tlen = scnprintf(tmp_buf, sizeof(tmp_buf),\n"
                "\t\t\t\t\"0x%.3x: 0x%.2x\\n\", i, reg_val);\n"
                "\t\tif (len <= 0) {\n",
            ),
            (
                "\tsnprintf(lbuf, sizeof(lbuf), \"0x%x\\n\", swrm->read_data);\n"
                "\n"
                "\treturn simple_read_from_buffer(ubuf, count, ppos, lbuf,\n"
                "\t\t\t\t\t       strnlen(lbuf, 7));\n",
                "\tscnprintf(lbuf, sizeof(lbuf), \"0x%x\\n\", swrm->read_data);\n"
                "\n"
                "\treturn simple_read_from_buffer(ubuf, count, ppos, lbuf,\n"
                "\t\t\t\t\t       strnlen(lbuf, sizeof(lbuf)));\n",
            ),
            (
                "\trc = get_parameters(lbuf, param, 1);\n"
                "\tif ((param[0] <= SWRM_MAX_REGISTER) && (rc == 0))\n",
                "\trc = get_parameters(lbuf, param, 1);\n"
                "\tif ((rc == 0) && (param[0] <= SWRM_MAX_REGISTER))\n",
            ),
            (
                "\tif (!file || !ppos || !ubuf)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tswrm = file->private_data;\n"
                "\tif (!swrm)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (count > sizeof(lbuf) - 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = copy_from_user(lbuf, ubuf, count);\n"
                "\tif (rc)\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tlbuf[count] = '\\0';\n"
                "\trc = get_parameters(lbuf, param, 2);\n"
                "\tif ((param[0] <= SWRM_MAX_REGISTER) &&\n"
                "\t\t(param[1] <= 0xFFFFFFFF) &&\n"
                "\t\t(rc == 0))\n",
                "\tif (!count || !file || !ppos || !ubuf)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tswrm = file->private_data;\n"
                "\tif (!swrm)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (count > sizeof(lbuf) - 1)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = copy_from_user(lbuf, ubuf, count);\n"
                "\tif (rc)\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tlbuf[count] = '\\0';\n"
                "\trc = get_parameters(lbuf, param, 2);\n"
                "\tif ((rc == 0) && (param[0] <= SWRM_MAX_REGISTER))\n",
            ),
            (
                "\tparams = swrm->port_param[usecase];\n"
                "\tcopy_port_tables(swrm, params);\n",
                "\tif (!swrm->port_param || usecase >= SWR_UC_MAX ||\n"
                "\t    !swrm->port_param[usecase]) {\n"
                "\t\tdev_err(swrm->dev, \"%s: port_param unavailable for uc %u\\n\",\n"
                "\t\t\t__func__, usecase);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tparams = swrm->port_param[usecase];\n"
                "\tcopy_port_tables(swrm, params);\n",
            ),
            (
                "\tfor (i = 1; i <= swrm->num_ports; i++) {\n"
                "\t\tfor (j = 0; j < SWR_MAX_CH_PER_PORT; j++) {\n"
                "\t\t\tif (swrm->port_mapping[i][j].port_type == mstr_prt_type)\n"
                "\t\t\t\tgoto found;\n"
                "\t\t}\n"
                "\t}\n"
                "found:\n"
                "\tif (i > swrm->num_ports || j == SWR_MAX_CH_PER_PORT)  {\n"
                "\t\tdev_err(swrm->dev, \"%s: port type not supported by master\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\t/* id 0 corresponds to master port 1 */\n"
                "\t*mstr_port_id = i - 1;\n"
                "\t*mstr_ch_mask = swrm->port_mapping[i][j].ch_mask;\n",
                "\tfor (i = 0; i < swrm->num_ports && i < SWR_MSTR_PORT_LEN; i++) {\n"
                "\t\tfor (j = 0; j < SWR_MAX_CH_PER_PORT; j++) {\n"
                "\t\t\tif (swrm->port_mapping[i][j].port_type == mstr_prt_type)\n"
                "\t\t\t\tgoto found;\n"
                "\t\t}\n"
                "\t}\n"
                "found:\n"
                "\tif (i >= swrm->num_ports || i >= SWR_MSTR_PORT_LEN ||\n"
                "\t    j == SWR_MAX_CH_PER_PORT) {\n"
                "\t\tdev_err(swrm->dev, \"%s: port type not supported by master\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\t/* id 0 corresponds to master port 1 */\n"
                "\t*mstr_port_id = i;\n"
                "\t*mstr_ch_mask = swrm->port_mapping[i][j].ch_mask;\n",
            ),
            (
                "\tif (!swrm) {\n"
                "\t\tdev_err(&master->dev, \"%s: swrm is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (!dev_num) {\n"
                "\t\tdev_err(&master->dev, \"%s: invalid slave dev num\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_lock(&swrm->devlock);\n"
                "\tif (!swrm->dev_up) {\n"
                "\t\tmutex_unlock(&swrm->devlock);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tmutex_unlock(&swrm->devlock);\n"
                "\n"
                "\tpm_runtime_get_sync(swrm->dev);\n"
                "\tif (swrm->req_clk_switch)\n"
                "\t\tswrm_runtime_resume(swrm->dev);\n"
                "\tret = swrm_cmd_fifo_rd_cmd(swrm, &val, dev_num, 0, reg_addr, len);\n",
                "\tif (!swrm || !buf || !len) {\n"
                "\t\tdev_err(&master->dev, \"%s: invalid swrm/buf/len\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (!dev_num) {\n"
                "\t\tdev_err(&master->dev, \"%s: invalid slave dev num\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_lock(&swrm->devlock);\n"
                "\tif (!swrm->dev_up) {\n"
                "\t\tmutex_unlock(&swrm->devlock);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tmutex_unlock(&swrm->devlock);\n"
                "\n"
                "\tpm_runtime_get_sync(swrm->dev);\n"
                "\tif (swrm->req_clk_switch)\n"
                "\t\tswrm_runtime_resume(swrm->dev);\n"
                "\tret = swrm_cmd_fifo_rd_cmd(swrm, &val, dev_num, 0, reg_addr, len);\n",
            ),
            (
                "static int swrm_write(struct swr_master *master, u8 dev_num, u16 reg_addr,\n"
                "\t\t      const void *buf)\n"
                "{\n"
                "\tstruct swr_mstr_ctrl *swrm = swr_get_ctrl_data(master);\n"
                "\tint ret = 0;\n"
                "\tu8 reg_val = *(u8 *)buf;\n"
                "\n"
                "\tif (!swrm) {\n"
                "\t\tdev_err(&master->dev, \"%s: swrm is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "static int swrm_write(struct swr_master *master, u8 dev_num, u16 reg_addr,\n"
                "\t\t      const void *buf)\n"
                "{\n"
                "\tstruct swr_mstr_ctrl *swrm = swr_get_ctrl_data(master);\n"
                "\tint ret = 0;\n"
                "\tu8 reg_val;\n"
                "\n"
                "\tif (!swrm || !buf) {\n"
                "\t\tdev_err(&master->dev, \"%s: swrm or buf is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\treg_val = *(const u8 *)buf;\n",
            ),
            (
                "\tif (!swrm || !swrm->handle) {\n"
                "\t\tdev_err(&master->dev, \"%s: swrm is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (len <= 0)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!swrm || !swrm->handle || !reg || !buf) {\n"
                "\t\tdev_err(&master->dev, \"%s: invalid swrm/reg/buf\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (!len)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\t\tif (!(mport->ch_en)) {\n"
                "\t\t\tmport->port_en = false;\n"
                "\t\t\tmaster->port_en_mask &= ~i;\n"
                "\t\t}\n",
                "\t\tif (!(mport->ch_en)) {\n"
                "\t\t\tmport->port_en = false;\n"
                "\t\t\tmaster->port_en_mask &= ~(1U << i);\n"
                "\t\t}\n",
            ),
            (
                "\t\tdev_num = swrm_get_device_id(swrm, port_req->dev_num);\n"
                "\t\tport_id = port_req->slave_port_id;\n"
                "\t\tif ((swrm->bus_clk == SWR_CLK_RATE_12P288MHZ) ||\n"
                "\t\t    (swrm->bus_clk == SWR_CLK_RATE_9P6MHZ))\n"
                "\t\t\tpp_dev = swrdev_frame_params_9p6MHz[dev_num].pp;\n"
                "\t\telse if (swrm->bus_clk == SWR_CLK_RATE_0P6MHZ)\n"
                "\t\t\tpp_dev = swrdev_frame_params_0p6MHz[dev_num].pp;\n"
                "\t\telse\n"
                "\t\t\tpp_dev = swrdev_frame_params_4p8MHz[dev_num].pp;\n"
                "\t\tpp_port = &pp_dev[port_id];\n"
                "\t\tport_req->sinterval = pp_port->si;\n"
                "\t\tport_req->offset1 = pp_port->off1;\n"
                "\t\tport_req->offset2 = pp_port->off2;\n"
                "\t\tport_req->hstart = pp_port->hstart;\n"
                "\t\tport_req->hstop = pp_port->hstop;\n"
                "\t\tport_req->word_length = pp_port->wd_len;\n"
                "\t\tport_req->blk_pack_mode = pp_port->bp_mode;\n"
                "\t\tport_req->blk_grp_count = pp_port->bgp_ctrl;\n"
                "\t\tport_req->lane_ctrl = pp_port->lane_ctrl;\n"
                "\t} else {\n"
                "\t\t/* copy master port config to slave */\n"
                "\t\tport_req->sinterval = mport->sinterval;\n"
                "\t\tport_req->offset1 = mport->offset1;\n"
                "\t\tport_req->offset2 = mport->offset2;\n"
                "\t\tport_req->hstart = mport->hstart;\n"
                "\t\tport_req->hstop = mport->hstop;\n"
                "\t\tport_req->word_length = mport->word_length;\n"
                "\t\tport_req->blk_pack_mode = mport->blk_pack_mode;\n"
                "\t\tport_req->blk_grp_count = mport->blk_grp_count;\n"
                "\t\tport_req->lane_ctrl = mport->lane_ctrl;\n"
                "\t}\n",
                "\t\tdev_num = swrm_get_device_id(swrm, port_req->dev_num);\n"
                "\t\tport_id = port_req->slave_port_id;\n"
                "\t\tpp_dev = NULL;\n"
                "\t\tif (((swrm->bus_clk == SWR_CLK_RATE_12P288MHZ) ||\n"
                "\t\t     (swrm->bus_clk == SWR_CLK_RATE_9P6MHZ)) &&\n"
                "\t\t    dev_num < ARRAY_SIZE(swrdev_frame_params_9p6MHz))\n"
                "\t\t\tpp_dev = swrdev_frame_params_9p6MHz[dev_num].pp;\n"
                "\t\telse if (swrm->bus_clk == SWR_CLK_RATE_0P6MHZ &&\n"
                "\t\t\t dev_num < ARRAY_SIZE(swrdev_frame_params_0p6MHz))\n"
                "\t\t\tpp_dev = swrdev_frame_params_0p6MHz[dev_num].pp;\n"
                "\t\telse if (dev_num < ARRAY_SIZE(swrdev_frame_params_4p8MHz))\n"
                "\t\t\tpp_dev = swrdev_frame_params_4p8MHz[dev_num].pp;\n"
                "\t\tif (pp_dev && port_id < SWR_MSTR_PORT_LEN) {\n"
                "\t\t\tpp_port = &pp_dev[port_id];\n"
                "\t\t\tport_req->sinterval = pp_port->si;\n"
                "\t\t\tport_req->offset1 = pp_port->off1;\n"
                "\t\t\tport_req->offset2 = pp_port->off2;\n"
                "\t\t\tport_req->hstart = pp_port->hstart;\n"
                "\t\t\tport_req->hstop = pp_port->hstop;\n"
                "\t\t\tport_req->word_length = pp_port->wd_len;\n"
                "\t\t\tport_req->blk_pack_mode = pp_port->bp_mode;\n"
                "\t\t\tport_req->blk_grp_count = pp_port->bgp_ctrl;\n"
                "\t\t\tport_req->lane_ctrl = pp_port->lane_ctrl;\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t}\n"
                "\t/* copy master port config to slave */\n"
                "\tport_req->sinterval = mport->sinterval;\n"
                "\tport_req->offset1 = mport->offset1;\n"
                "\tport_req->offset2 = mport->offset2;\n"
                "\tport_req->hstart = mport->hstart;\n"
                "\tport_req->hstop = mport->hstop;\n"
                "\tport_req->word_length = mport->word_length;\n"
                "\tport_req->blk_pack_mode = mport->blk_pack_mode;\n"
                "\tport_req->blk_grp_count = mport->blk_grp_count;\n"
                "\tport_req->lane_ctrl = mport->lane_ctrl;\n",
            ),
            (
                "\t\tlist_for_each_entry(port_req, &mport->port_req_list, list) {\n"
                "\t\t\tslv_id = port_req->slave_port_id;\n",
                "\t\tlist_for_each_entry(port_req, &mport->port_req_list, list) {\n"
                "\t\t\tif (len > SWRM_MAX_PORT_REG - 10) {\n"
                "\t\t\t\tswrm_reg_dump(swrm, reg, val, len, __func__);\n"
                "\t\t\t\tswr_master_bulk_write(swrm, reg, val, len);\n"
                "\t\t\t\tlen = 0;\n"
                "\t\t\t}\n"
                "\t\t\tslv_id = port_req->slave_port_id;\n",
            ),
            (
                "\t\tvalue |= (mport->sinterval & 0xFF);\n"
                "\n"
                "\t\treg[len] = SWRM_DP_PORT_CTRL_BANK((i + 1), bank);\n",
                "\t\tvalue |= (mport->sinterval & 0xFF);\n"
                "\n"
                "\t\tif (len > SWRM_MAX_PORT_REG - 8) {\n"
                "\t\t\tswrm_reg_dump(swrm, reg, val, len, __func__);\n"
                "\t\t\tswr_master_bulk_write(swrm, reg, val, len);\n"
                "\t\t\tlen = 0;\n"
                "\t\t}\n"
                "\t\treg[len] = SWRM_DP_PORT_CTRL_BANK((i + 1), bank);\n",
            ),
            (
                "\tswrm_reg_dump(swrm, reg, val, len, __func__);\n"
                "\tswr_master_bulk_write(swrm, reg, val, len);\n"
                "}\n",
                "\tif (len > 0) {\n"
                "\t\tswrm_reg_dump(swrm, reg, val, len, __func__);\n"
                "\t\tswr_master_bulk_write(swrm, reg, val, len);\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\tstruct swr_mstr_ctrl *swrm = swr_get_ctrl_data(master);\n"
                "\tstruct swrm_mports *mport;\n"
                "\tu8 mstr_port_id, mstr_ch_msk;\n"
                "\n"
                "\tdev_dbg(&master->dev, \"%s: enter\\n\", __func__);\n"
                "\tif (!portinfo)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!swrm) {\n"
                "\t\tdev_err(&master->dev,\n"
                "\t\t\t\"%s: Invalid handle to swr controller\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&swrm->mlock);\n"
                "\tmutex_lock(&swrm->devlock);\n"
                "\tif (!swrm->dev_up) {\n"
                "\t\tswr_port_response(master, portinfo->tid);\n"
                "\t\tmutex_unlock(&swrm->devlock);\n"
                "\t\tmutex_unlock(&swrm->mlock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_unlock(&swrm->devlock);\n"
                "\tif (!swrm_is_port_en(master))\n"
                "\t\tpm_runtime_get_sync(swrm->dev);\n",
                "\tstruct swr_mstr_ctrl *swrm = swr_get_ctrl_data(master);\n"
                "\tstruct swrm_mports *mport;\n"
                "\tu8 mstr_port_id, mstr_ch_msk, tid;\n"
                "\tbool pm_get = false;\n"
                "\n"
                "\tdev_dbg(&master->dev, \"%s: enter\\n\", __func__);\n"
                "\tif (!portinfo)\n"
                "\t\treturn -EINVAL;\n"
                "\ttid = portinfo->tid;\n"
                "\n"
                "\tif (!swrm || portinfo->num_port > SWR_MAX_DEV_PORT_NUM) {\n"
                "\t\tdev_err(&master->dev,\n"
                "\t\t\t\"%s: Invalid swr controller or num_port %u\\n\",\n"
                "\t\t\t__func__, portinfo->num_port);\n"
                "\t\tswr_port_response(master, tid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&swrm->mlock);\n"
                "\tmutex_lock(&swrm->devlock);\n"
                "\tif (!swrm->dev_up) {\n"
                "\t\tmutex_unlock(&swrm->devlock);\n"
                "\t\tmutex_unlock(&swrm->mlock);\n"
                "\t\tswr_port_response(master, tid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_unlock(&swrm->devlock);\n"
                "\tif (!swrm_is_port_en(master)) {\n"
                "\t\tpm_runtime_get_sync(swrm->dev);\n"
                "\t\tpm_get = true;\n"
                "\t}\n",
            ),
            (
                "\t\tmaster->port_en_mask |= (1 << mstr_port_id);\n",
                "\t\tmaster->port_en_mask |= (1U << mstr_port_id);\n",
            ),
            (
                "\tmaster->num_port += portinfo->num_port;\n"
                "\tset_bit(ENABLE_PENDING, &swrm->port_req_pending);\n"
                "\tswr_port_response(master, portinfo->tid);\n"
                "\n"
                "\tmutex_unlock(&swrm->mlock);\n"
                "\treturn 0;\n"
                "\n"
                "port_fail:\n"
                "mem_fail:\n"
                "\tswr_port_response(master, portinfo->tid);\n"
                "\t/* cleanup  port reqs in error condition */\n"
                "\tswrm_cleanup_disabled_port_reqs(master);\n"
                "\tmutex_unlock(&swrm->mlock);\n"
                "\treturn ret;\n",
                "\tmaster->num_port += portinfo->num_port;\n"
                "\tset_bit(ENABLE_PENDING, &swrm->port_req_pending);\n"
                "\tmutex_unlock(&swrm->mlock);\n"
                "\tswr_port_response(master, tid);\n"
                "\treturn 0;\n"
                "\n"
                "port_fail:\n"
                "mem_fail:\n"
                "\t/* cleanup  port reqs in error condition */\n"
                "\tswrm_cleanup_disabled_port_reqs(master);\n"
                "\tif (pm_get && !swrm_is_port_en(master)) {\n"
                "\t\tpm_runtime_mark_last_busy(swrm->dev);\n"
                "\t\tpm_runtime_put_autosuspend(swrm->dev);\n"
                "\t}\n"
                "\tmutex_unlock(&swrm->mlock);\n"
                "\tswr_port_response(master, tid);\n"
                "\treturn ret;\n",
            ),
            (
                "\tstruct swr_mstr_ctrl *swrm = swr_get_ctrl_data(master);\n"
                "\tu8 mstr_port_id, mstr_ch_mask;\n"
                "\n"
                "\tif (!swrm) {\n"
                "\t\tdev_err(&master->dev,\n"
                "\t\t\t\"%s: Invalid handle to swr controller\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!portinfo) {\n"
                "\t\tdev_err(&master->dev, \"%s: portinfo is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_lock(&swrm->mlock);\n",
                "\tstruct swr_mstr_ctrl *swrm = swr_get_ctrl_data(master);\n"
                "\tu8 mstr_port_id, mstr_ch_mask, tid;\n"
                "\n"
                "\tif (!portinfo) {\n"
                "\t\tdev_err(&master->dev, \"%s: portinfo is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\ttid = portinfo->tid;\n"
                "\tif (!swrm || portinfo->num_port > SWR_MAX_DEV_PORT_NUM) {\n"
                "\t\tdev_err(&master->dev,\n"
                "\t\t\t\"%s: Invalid swr controller or num_port %u\\n\",\n"
                "\t\t\t__func__, portinfo->num_port);\n"
                "\t\tswr_port_response(master, tid);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_lock(&swrm->mlock);\n",
            ),
            (
                "\tmaster->num_port -= portinfo->num_port;\n"
                "\tset_bit(DISABLE_PENDING, &swrm->port_req_pending);\n"
                "\tswr_port_response(master, portinfo->tid);\n"
                "\tmutex_unlock(&swrm->mlock);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err:\n"
                "\tswr_port_response(master, portinfo->tid);\n"
                "\tmutex_unlock(&swrm->mlock);\n"
                "\treturn -EINVAL;\n",
                "\tif (master->num_port >= portinfo->num_port)\n"
                "\t\tmaster->num_port -= portinfo->num_port;\n"
                "\telse\n"
                "\t\tmaster->num_port = 0;\n"
                "\tset_bit(DISABLE_PENDING, &swrm->port_req_pending);\n"
                "\tmutex_unlock(&swrm->mlock);\n"
                "\tswr_port_response(master, tid);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err:\n"
                "\tmutex_unlock(&swrm->mlock);\n"
                "\tswr_port_response(master, tid);\n"
                "\treturn -EINVAL;\n",
            ),
            (
                "\tstruct swr_device *swr_dev;\n"
                "\tstruct swr_master *mstr = &swrm->master;\n"
                "\tint retry = 5;\n"
                "\n"
                "\tif (unlikely(swrm_lock_sleep(swrm) == false)) {\n"
                "\t\tdev_err(swrm->dev, \"%s Failed to hold suspend\\n\", __func__);\n"
                "\t\treturn IRQ_NONE;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&swrm->reslock);\n"
                "\tif (swrm_request_hw_vote(swrm, LPASS_HW_CORE, true)) {\n"
                "\t\tret = IRQ_NONE;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tif (swrm_request_hw_vote(swrm, LPASS_AUDIO_CORE, true)) {\n"
                "\t\tret = IRQ_NONE;\n"
                "\t\tgoto err_audio_hw_vote;\n"
                "\t}\n"
                "\tret = swrm_clk_request(swrm, true);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"%s: swrm clk failed\\n\", __func__);\n"
                "\t\tret = IRQ_NONE;\n"
                "\t\tgoto err_audio_core_vote;\n"
                "\t}\n"
                "\tmutex_unlock(&swrm->reslock);\n"
                "\n"
                "\tintr_sts = swr_master_read(swrm, SWRM_INTERRUPT_STATUS);\n"
                "\tintr_sts_masked = intr_sts & swrm->intr_mask;\n"
                "\n"
                "\tdev_dbg(swrm->dev, \"%s: status: 0x%x \\n\", __func__, intr_sts_masked);\n"
                "handle_irq:\n"
                "\tfor (i = 0; i < SWRM_INTERRUPT_MAX; i++) {\n"
                "\t\tvalue = intr_sts_masked & (1 << i);\n",
                "\tstruct swr_device *swr_dev;\n"
                "\tstruct swr_master *mstr;\n"
                "\tint retry = 5;\n"
                "\n"
                "\tif (!swrm || !swrm->dev)\n"
                "\t\treturn IRQ_NONE;\n"
                "\tmstr = &swrm->master;\n"
                "\tif (unlikely(swrm_lock_sleep(swrm) == false)) {\n"
                "\t\tdev_err(swrm->dev, \"%s Failed to hold suspend\\n\", __func__);\n"
                "\t\treturn IRQ_NONE;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&swrm->reslock);\n"
                "\tif (swrm_request_hw_vote(swrm, LPASS_HW_CORE, true)) {\n"
                "\t\tret = IRQ_NONE;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tif (swrm_request_hw_vote(swrm, LPASS_AUDIO_CORE, true)) {\n"
                "\t\tret = IRQ_NONE;\n"
                "\t\tgoto err_audio_hw_vote;\n"
                "\t}\n"
                "\tret = swrm_clk_request(swrm, true);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(swrm->dev, \"%s: swrm clk failed\\n\", __func__);\n"
                "\t\tret = IRQ_NONE;\n"
                "\t\tgoto err_audio_core_vote;\n"
                "\t}\n"
                "\tmutex_unlock(&swrm->reslock);\n"
                "\n"
                "\tintr_sts = swr_master_read(swrm, SWRM_INTERRUPT_STATUS);\n"
                "\tintr_sts_masked = intr_sts & swrm->intr_mask;\n"
                "\n"
                "\tdev_dbg(swrm->dev, \"%s: status: 0x%x \\n\", __func__, intr_sts_masked);\n"
                "handle_irq:\n"
                "\tfor (i = 0; i < SWRM_INTERRUPT_MAX; i++) {\n"
                "\t\tvalue = intr_sts_masked & (1U << i);\n",
            ),
            (
                "\tif (swrm->wake_irq > 0) {\n"
                "\t\tif (unlikely(!irq_get_irq_data(swrm->wake_irq))) {\n"
                "\t\t\tpr_err(\"%s: irq data is NULL\\n\", __func__);\n"
                "\t\t\treturn IRQ_NONE;\n"
                "\t\t}\n",
                "\tif (swrm->wake_irq > 0) {\n"
                "\t\tif (unlikely(!irq_get_irq_data(swrm->wake_irq))) {\n"
                "\t\t\tpr_err(\"%s: irq data is NULL\\n\", __func__);\n"
                "\t\t\tswrm_unlock_sleep(swrm);\n"
                "\t\t\treturn IRQ_NONE;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!swrm) {\n"
                "\t\tpr_err(\"%s: Invalid handle to swr controller\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tif (swrm->num_dev)\n"
                "\t\tnum_dev = swrm->num_dev;\n"
                "\telse\n"
                "\t\tnum_dev = mstr->num_dev;\n",
                "\tif (!swrm || !dev_num) {\n"
                "\t\tpr_err(\"%s: Invalid handle or dev_num\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tif (swrm->num_dev)\n"
                "\t\tnum_dev = swrm->num_dev;\n"
                "\telse\n"
                "\t\tnum_dev = mstr->num_dev;\n"
                "\tif (num_dev > SWRM_NUM_AUTO_ENUM_SLAVES)\n"
                "\t\tnum_dev = SWRM_NUM_AUTO_ENUM_SLAVES;\n",
            ),
            (
                "\tstruct clk *lpass_core_hw_vote = NULL;\n"
                "\tstruct clk *lpass_core_audio = NULL;\n"
                "\tu32 swrm_hw_ver = 0;\n",
                "\tstruct clk *lpass_core_hw_vote = NULL;\n"
                "\tstruct clk *lpass_core_audio = NULL;\n"
                "\tu32 swrm_hw_ver = 0;\n"
                "\tbool audio_hw_voted = false, clk_requested = false;\n",
            ),
            (
                "\t} else {\n"
                "\t\tswrm->swrm_dig_base = devm_ioremap(&pdev->dev,\n"
                "\t\t\t\t\tswrm->swrm_base_reg, SWRM_MAX_REGISTER);\n"
                "\t}\n",
                "\t} else {\n"
                "\t\tswrm->swrm_dig_base = devm_ioremap(&pdev->dev,\n"
                "\t\t\t\t\tswrm->swrm_base_reg, SWRM_MAX_REGISTER);\n"
                "\t\tif (!swrm->swrm_dig_base) {\n"
                "\t\t\tdev_err(&pdev->dev, \"%s: devm_ioremap failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto err_pdata_fail;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (of_find_property(pdev->dev.of_node, \"qcom,swr-phy-dev-addr\",\n"
                "\t\t\t\t&map_size)) {\n"
                "\t\tmap_length = map_size / (SWRM_PHY_ADDR_MAP_COUNT * sizeof(u32));\n"
                "\t\tif (map_length > SWRM_NUM_AUTO_ENUM_SLAVES) {\n"
                "\t\t\tmap_length = SWRM_NUM_AUTO_ENUM_SLAVES;\n"
                "\t\t\tmap_size = map_length *\n"
                "\t\t\t\t\t(SWRM_PHY_ADDR_MAP_COUNT * sizeof(u32));\n"
                "\t\t}\n"
                "\n"
                "\t\ttemp = devm_kzalloc(&pdev->dev, map_size, GFP_KERNEL);\n",
                "\tif (of_find_property(pdev->dev.of_node, \"qcom,swr-phy-dev-addr\",\n"
                "\t\t\t\t&map_size) &&\n"
                "\t    (map_size >= SWRM_PHY_ADDR_MAP_COUNT * sizeof(u32))) {\n"
                "\t\tmap_length = map_size / (SWRM_PHY_ADDR_MAP_COUNT * sizeof(u32));\n"
                "\t\tif (map_length > SWRM_NUM_AUTO_ENUM_SLAVES) {\n"
                "\t\t\tmap_length = SWRM_NUM_AUTO_ENUM_SLAVES;\n"
                "\t\t\tmap_size = map_length *\n"
                "\t\t\t\t\t(SWRM_PHY_ADDR_MAP_COUNT * sizeof(u32));\n"
                "\t\t}\n"
                "\n"
                "\t\ttemp = devm_kzalloc(&pdev->dev, map_size, GFP_KERNEL);\n",
            ),
            (
                "\tif (!of_find_property(pdev->dev.of_node, \"qcom,swr-port-mapping\",\n"
                "\t\t\t\t&map_size)) {\n"
                "\t\tdev_err(swrm->dev, \"missing port mapping\\n\");\n"
                "\t\tgoto err_pdata_fail;\n"
                "\t}\n"
                "\n"
                "\tmap_length = map_size / (3 * sizeof(u32));\n"
                "\tif (num_ports > SWR_MSTR_PORT_LEN) {\n"
                "\t\tdev_err(&pdev->dev, \"%s:invalid number of swr ports\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_pdata_fail;\n"
                "\t}\n"
                "\ttemp = devm_kzalloc(&pdev->dev, map_size, GFP_KERNEL);\n"
                "\n"
                "\tif (!temp) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_pdata_fail;\n"
                "\t}\n"
                "\tret = of_property_read_u32_array(pdev->dev.of_node,\n"
                "\t\t\t\t\"qcom,swr-port-mapping\", temp, 3 * map_length);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(swrm->dev, \"%s: Failed to read port mapping\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\tgoto err_pdata_fail;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < map_length; i++) {\n"
                "\t\tport_num = temp[3 * i];\n"
                "\t\tport_type = temp[3 * i + 1];\n"
                "\t\tch_mask = temp[3 * i + 2];\n"
                "\n"
                "\t\tif (port_num != old_port_num)\n"
                "\t\t\tch_iter = 0;\n"
                "\t\tswrm->port_mapping[port_num][ch_iter].port_type = port_type;\n"
                "\t\tswrm->port_mapping[port_num][ch_iter++].ch_mask = ch_mask;\n"
                "\t\told_port_num = port_num;\n"
                "\t}\n",
                "\tif (!of_find_property(pdev->dev.of_node, \"qcom,swr-port-mapping\",\n"
                "\t\t\t\t&map_size)) {\n"
                "\t\tdev_err(swrm->dev, \"missing port mapping\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_pdata_fail;\n"
                "\t}\n"
                "\n"
                "\tmap_length = map_size / (3 * sizeof(u32));\n"
                "\tif (!map_length || num_ports > SWR_MSTR_PORT_LEN) {\n"
                "\t\tdev_err(&pdev->dev, \"%s:invalid number of swr ports\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_pdata_fail;\n"
                "\t}\n"
                "\ttemp = devm_kzalloc(&pdev->dev, map_size, GFP_KERNEL);\n"
                "\n"
                "\tif (!temp) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_pdata_fail;\n"
                "\t}\n"
                "\tret = of_property_read_u32_array(pdev->dev.of_node,\n"
                "\t\t\t\t\"qcom,swr-port-mapping\", temp, 3 * map_length);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(swrm->dev, \"%s: Failed to read port mapping\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\tdevm_kfree(&pdev->dev, temp);\n"
                "\t\tgoto err_pdata_fail;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < map_length; i++) {\n"
                "\t\tport_num = temp[3 * i];\n"
                "\t\tport_type = temp[3 * i + 1];\n"
                "\t\tch_mask = temp[3 * i + 2];\n"
                "\n"
                "\t\tif (port_num == 0 || port_num > SWR_MSTR_PORT_LEN) {\n"
                "\t\t\tdev_err(&pdev->dev, \"%s: invalid port_num %u\\n\",\n"
                "\t\t\t\t__func__, port_num);\n"
                "\t\t\tdevm_kfree(&pdev->dev, temp);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err_pdata_fail;\n"
                "\t\t}\n"
                "\t\tif (port_num != old_port_num)\n"
                "\t\t\tch_iter = 0;\n"
                "\t\tif (ch_iter >= SWR_MAX_CH_PER_PORT) {\n"
                "\t\t\tdev_err(&pdev->dev, \"%s: ch_iter %u exceeds max\\n\",\n"
                "\t\t\t\t__func__, ch_iter);\n"
                "\t\t\tdevm_kfree(&pdev->dev, temp);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err_pdata_fail;\n"
                "\t\t}\n"
                "\t\tswrm->port_mapping[port_num - 1][ch_iter].port_type = port_type;\n"
                "\t\tswrm->port_mapping[port_num - 1][ch_iter++].ch_mask = ch_mask;\n"
                "\t\told_port_num = port_num;\n"
                "\t}\n",
            ),
            (
                "\t\tswrm->irq = platform_get_irq_byname(pdev, \"swr_master_irq\");\n"
                "\t\tif (swrm->irq < 0) {\n"
                "\t\t\tdev_err(swrm->dev, \"%s() error getting irq hdle: %d\\n\",\n"
                "\t\t\t\t\t__func__, swrm->irq);\n"
                "\t\t\tgoto err_irq_fail;\n"
                "\t\t}\n",
                "\t\tswrm->irq = platform_get_irq_byname(pdev, \"swr_master_irq\");\n"
                "\t\tif (swrm->irq < 0) {\n"
                "\t\t\tret = swrm->irq;\n"
                "\t\t\tdev_err(swrm->dev, \"%s() error getting irq hdle: %d\\n\",\n"
                "\t\t\t\t\t__func__, swrm->irq);\n"
                "\t\t\tgoto err_irq_fail;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!swrm->is_always_on && swrm_request_hw_vote(swrm, LPASS_AUDIO_CORE, true))\n"
                "\t\tdev_dbg(&pdev->dev, \"%s: Audio HW Vote is failed\\n\", __func__);\n"
                "\tmutex_lock(&swrm->mlock);\n"
                "\tswrm_clk_request(swrm, true);\n",
                "\tif (!swrm->is_always_on) {\n"
                "\t\tif (swrm_request_hw_vote(swrm, LPASS_AUDIO_CORE, true))\n"
                "\t\t\tdev_dbg(&pdev->dev, \"%s: Audio HW Vote is failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\telse\n"
                "\t\t\taudio_hw_voted = true;\n"
                "\t}\n"
                "\tmutex_lock(&swrm->mlock);\n"
                "\tif (!swrm_clk_request(swrm, true))\n"
                "\t\tclk_requested = true;\n",
            ),
            (
                "err_mstr_init_fail:\n"
                "\tswr_unregister_master(&swrm->master);\n"
                "\tdevice_init_wakeup(swrm->dev, false);\n"
                "err_mstr_fail:\n"
                "\tif (swrm->reg_irq) {\n"
                "\t\tswrm->reg_irq(swrm->handle, swr_mstr_interrupt,\n"
                "\t\t\t\tswrm, SWR_IRQ_FREE);\n"
                "\t} else if (swrm->irq) {\n"
                "\t\tif (irq_get_irq_data(swrm->irq) != NULL)\n"
                "\t\t\tirqd_set_trigger_type(\n"
                "\t\t\t\tirq_get_irq_data(swrm->irq),\n"
                "\t\t\t\tIRQ_TYPE_NONE);\n"
                "\t\tif (swrm->swr_irq_wakeup_capable)\n"
                "\t\t\tirq_set_irq_wake(swrm->irq, 0);\n"
                "\t\tfree_irq(swrm->irq, swrm);\n"
                "\t}\n"
                "err_irq_fail:\n"
                "\tmutex_destroy(&swrm->irq_lock);\n"
                "\tmutex_destroy(&swrm->mlock);\n"
                "\tmutex_destroy(&swrm->reslock);\n"
                "\tmutex_destroy(&swrm->force_down_lock);\n"
                "\tmutex_destroy(&swrm->iolock);\n"
                "\tmutex_destroy(&swrm->clklock);\n"
                "\tmutex_destroy(&swrm->pm_lock);\n"
                "\tpm_qos_remove_request(&swrm->pm_qos_req);\n"
                "\tmutex_destroy(&swrm->runtime_lock);\n"
                "\n"
                "err_pdata_fail:\n"
                "err_memory_fail:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int swrm_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct swr_mstr_ctrl *swrm = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (swrm->reg_irq) {\n"
                "\t\tswrm->reg_irq(swrm->handle, swr_mstr_interrupt,\n"
                "\t\t\t\tswrm, SWR_IRQ_FREE);\n"
                "\t} else if (swrm->irq) {\n"
                "\t\tif (irq_get_irq_data(swrm->irq) != NULL)\n"
                "\t\t\tirqd_set_trigger_type(\n"
                "\t\t\t\tirq_get_irq_data(swrm->irq),\n"
                "\t\t\t\tIRQ_TYPE_NONE);\n"
                "\t\tif (swrm->swr_irq_wakeup_capable) {\n"
                "\t\t\tirq_set_irq_wake(swrm->irq, 0);\n"
                "\t\t\tdevice_init_wakeup(swrm->dev, false);\n"
                "\t\t}\n"
                "\t\tfree_irq(swrm->irq, swrm);\n"
                "\t} else if (swrm->wake_irq > 0) {\n"
                "\t\tfree_irq(swrm->wake_irq, swrm);\n"
                "\t}\n"
                "\tcancel_work_sync(&swrm->wakeup_work);\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\tpm_runtime_set_suspended(&pdev->dev);\n"
                "\tswr_unregister_master(&swrm->master);\n"
                "\tmsm_aud_evt_unregister_client(&swrm->event_notifier);\n"
                "\tmutex_destroy(&swrm->irq_lock);\n"
                "\tmutex_destroy(&swrm->mlock);\n"
                "\tmutex_destroy(&swrm->reslock);\n"
                "\tmutex_destroy(&swrm->iolock);\n"
                "\tmutex_destroy(&swrm->clklock);\n"
                "\tmutex_destroy(&swrm->force_down_lock);\n"
                "\tmutex_destroy(&swrm->pm_lock);\n"
                "\tpm_qos_remove_request(&swrm->pm_qos_req);\n"
                "\tmutex_destroy(&swrm->runtime_lock);\n"
                "\tdevm_kfree(&pdev->dev, swrm);\n"
                "\treturn 0;\n"
                "}\n",
                "err_mstr_init_fail:\n"
                "\tif (clk_requested)\n"
                "\t\tswrm_clk_request(swrm, false);\n"
                "\tif (audio_hw_voted)\n"
                "\t\tswrm_request_hw_vote(swrm, LPASS_AUDIO_CORE, false);\n"
                "\tswr_unregister_master(&swrm->master);\n"
                "\tdevice_init_wakeup(swrm->dev, false);\n"
                "err_mstr_fail:\n"
                "\tif (swrm->reg_irq) {\n"
                "\t\tswrm->reg_irq(swrm->handle, swr_mstr_interrupt,\n"
                "\t\t\t\tswrm, SWR_IRQ_FREE);\n"
                "\t} else if (swrm->irq) {\n"
                "\t\tif (irq_get_irq_data(swrm->irq) != NULL)\n"
                "\t\t\tirqd_set_trigger_type(\n"
                "\t\t\t\tirq_get_irq_data(swrm->irq),\n"
                "\t\t\t\tIRQ_TYPE_NONE);\n"
                "\t\tif (swrm->swr_irq_wakeup_capable)\n"
                "\t\t\tirq_set_irq_wake(swrm->irq, 0);\n"
                "\t\tfree_irq(swrm->irq, swrm);\n"
                "\t}\n"
                "err_irq_fail:\n"
                "\tmutex_destroy(&swrm->irq_lock);\n"
                "\tmutex_destroy(&swrm->mlock);\n"
                "\tmutex_destroy(&swrm->reslock);\n"
                "\tmutex_destroy(&swrm->force_down_lock);\n"
                "\tmutex_destroy(&swrm->iolock);\n"
                "\tmutex_destroy(&swrm->clklock);\n"
                "\tmutex_destroy(&swrm->devlock);\n"
                "\tmutex_destroy(&swrm->pm_lock);\n"
                "\tpm_qos_remove_request(&swrm->pm_qos_req);\n"
                "\tmutex_destroy(&swrm->runtime_lock);\n"
                "\n"
                "err_pdata_fail:\n"
                "err_memory_fail:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int swrm_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct swr_mstr_ctrl *swrm = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (!swrm)\n"
                "\t\treturn 0;\n"
                "\tmsm_aud_evt_unregister_client(&swrm->event_notifier);\n"
                "\tif (swrm->reg_irq) {\n"
                "\t\tswrm->reg_irq(swrm->handle, swr_mstr_interrupt,\n"
                "\t\t\t\tswrm, SWR_IRQ_FREE);\n"
                "\t} else if (swrm->irq) {\n"
                "\t\tif (irq_get_irq_data(swrm->irq) != NULL)\n"
                "\t\t\tirqd_set_trigger_type(\n"
                "\t\t\t\tirq_get_irq_data(swrm->irq),\n"
                "\t\t\t\tIRQ_TYPE_NONE);\n"
                "\t\tif (swrm->swr_irq_wakeup_capable) {\n"
                "\t\t\tirq_set_irq_wake(swrm->irq, 0);\n"
                "\t\t\tdevice_init_wakeup(swrm->dev, false);\n"
                "\t\t}\n"
                "\t\tfree_irq(swrm->irq, swrm);\n"
                "\t}\n"
                "\tif (swrm->wake_irq > 0)\n"
                "\t\tfree_irq(swrm->wake_irq, swrm);\n"
                "\tcancel_work_sync(&swrm->wakeup_work);\n"
                "\tcancel_work_sync(&swrm->dc_presence_work);\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\tpm_runtime_set_suspended(&pdev->dev);\n"
                "\tswr_unregister_master(&swrm->master);\n"
                "#ifdef CONFIG_DEBUG_FS\n"
                "\tdebugfs_remove_recursive(swrm->debugfs_swrm_dent);\n"
                "#endif\n"
                "\tmutex_destroy(&swrm->irq_lock);\n"
                "\tmutex_destroy(&swrm->mlock);\n"
                "\tmutex_destroy(&swrm->reslock);\n"
                "\tmutex_destroy(&swrm->iolock);\n"
                "\tmutex_destroy(&swrm->clklock);\n"
                "\tmutex_destroy(&swrm->devlock);\n"
                "\tmutex_destroy(&swrm->force_down_lock);\n"
                "\tmutex_destroy(&swrm->pm_lock);\n"
                "\tpm_qos_remove_request(&swrm->pm_qos_req);\n"
                "\tmutex_destroy(&swrm->runtime_lock);\n"
                "\tdevm_kfree(&pdev->dev, swrm);\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\t\t\t\tif (unlikely(!irq_get_irq_data\n"
                "\t\t\t\t    (swrm->wake_irq))) {\n"
                "\t\t\t\t\tpr_err(\"%s: irq data is NULL\\n\",\n"
                "\t\t\t\t\t\t__func__);\n"
                "\t\t\t\t\tmutex_unlock(&swrm->reslock);\n"
                "\t\t\t\t\tmutex_unlock(&swrm->runtime_lock);\n"
                "\t\t\t\t\treturn IRQ_NONE;\n"
                "\t\t\t\t}\n",
                "\t\t\t\tif (unlikely(!irq_get_irq_data\n"
                "\t\t\t\t    (swrm->wake_irq))) {\n"
                "\t\t\t\t\tpr_err(\"%s: irq data is NULL\\n\",\n"
                "\t\t\t\t\t\t__func__);\n"
                "\t\t\t\t\tif (!swrm->is_always_on && !aud_core_err)\n"
                "\t\t\t\t\t\tswrm_request_hw_vote(swrm,\n"
                "\t\t\t\t\t\t\tLPASS_AUDIO_CORE, false);\n"
                "\t\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\t\tgoto exit;\n"
                "\t\t\t\t}\n",
            ),
            (
                "static int swrm_alloc_port_mem(struct device *dev, struct swr_mstr_ctrl *swrm,\n"
                "\t\t\t\tu32 uc, u32 size)\n"
                "{\n"
                "\tif (!swrm->port_param) {\n"
                "\t\tswrm->port_param = devm_kzalloc(dev,\n"
                "\t\t\t\t\tsizeof(swrm->port_param) * SWR_UC_MAX,\n"
                "\t\t\t\t\tGFP_KERNEL);\n"
                "\t\tif (!swrm->port_param)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\tif (!swrm->port_param[uc]) {\n"
                "\t\tswrm->port_param[uc] = devm_kcalloc(dev, size,\n"
                "\t\t\t\t\tsizeof(struct port_params),\n"
                "\t\t\t\t\tGFP_KERNEL);\n"
                "\t\tif (!swrm->port_param[uc])\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t} else {\n"
                "\t\tdev_err_ratelimited(swrm->dev, \"%s: called more than once\\n\",\n"
                "\t\t\t\t    __func__);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int swrm_copy_port_config(struct swr_mstr_ctrl *swrm,\n"
                "\t\t\t\tstruct swrm_port_config *port_cfg,\n"
                "\t\t\t\tu32 size)\n"
                "{\n"
                "\tint idx;\n"
                "\tstruct port_params *params;\n"
                "\tint uc = port_cfg->uc;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tfor (idx = 0; idx < size; idx++) {\n"
                "\t\tparams = &((struct port_params *)port_cfg->params)[idx];\n"
                "\t\tif (!params) {\n"
                "\t\t\tdev_err(swrm->dev, \"%s: Invalid params\\n\", __func__);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tmemcpy(&swrm->port_param[uc][idx], params,\n"
                "\t\t\t\t\tsizeof(struct port_params));\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n",
                "static int swrm_alloc_port_mem(struct device *dev, struct swr_mstr_ctrl *swrm,\n"
                "\t\t\t\tu32 uc, u32 size)\n"
                "{\n"
                "\tif (uc >= SWR_UC_MAX || !size || size > SWR_MSTR_PORT_LEN)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!swrm->port_param) {\n"
                "\t\tswrm->port_param = devm_kzalloc(dev,\n"
                "\t\t\t\t\tsizeof(*swrm->port_param) * SWR_UC_MAX,\n"
                "\t\t\t\t\tGFP_KERNEL);\n"
                "\t\tif (!swrm->port_param)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\tif (!swrm->port_param[uc]) {\n"
                "\t\tswrm->port_param[uc] = devm_kcalloc(dev, SWR_MSTR_PORT_LEN,\n"
                "\t\t\t\t\tsizeof(struct port_params),\n"
                "\t\t\t\t\tGFP_KERNEL);\n"
                "\t\tif (!swrm->port_param[uc])\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t} else {\n"
                "\t\tdev_err_ratelimited(swrm->dev, \"%s: called more than once\\n\",\n"
                "\t\t\t\t    __func__);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int swrm_copy_port_config(struct swr_mstr_ctrl *swrm,\n"
                "\t\t\t\tstruct swrm_port_config *port_cfg,\n"
                "\t\t\t\tu32 size)\n"
                "{\n"
                "\tu32 idx;\n"
                "\tstruct port_params *params;\n"
                "\tu32 uc;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!port_cfg || !port_cfg->params || !swrm->port_param) {\n"
                "\t\tdev_err(swrm->dev, \"%s: Invalid params\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tuc = port_cfg->uc;\n"
                "\tif (uc >= SWR_UC_MAX || size > SWR_MSTR_PORT_LEN ||\n"
                "\t    !swrm->port_param[uc]) {\n"
                "\t\tdev_err(swrm->dev, \"%s: Invalid uc %u or size %u\\n\",\n"
                "\t\t\t__func__, uc, size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tparams = (struct port_params *)port_cfg->params;\n"
                "\tfor (idx = 0; idx < size; idx++) {\n"
                "\t\tmemcpy(&swrm->port_param[uc][idx], &params[idx],\n"
                "\t\t\t\t\tsizeof(struct port_params));\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "\t\t\tport_cfg = (struct swrm_port_config *)data;\n"
                "\t\t\tif (!port_cfg->size) {\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto done;\n"
                "\t\t\t}\n"
                "\t\t\tret = swrm_alloc_port_mem(&pdev->dev, swrm,\n"
                "\t\t\t\t\t\tport_cfg->uc, port_cfg->size);\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\tswrm_copy_port_config(swrm, port_cfg,\n"
                "\t\t\t\t\t\t      port_cfg->size);\n",
                "\t\t\tport_cfg = (struct swrm_port_config *)data;\n"
                "\t\t\tif (!port_cfg->size ||\n"
                "\t\t\t    port_cfg->size > SWR_MSTR_PORT_LEN ||\n"
                "\t\t\t    port_cfg->uc >= SWR_UC_MAX || !port_cfg->params) {\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto done;\n"
                "\t\t\t}\n"
                "\t\t\tret = swrm_alloc_port_mem(&pdev->dev, swrm,\n"
                "\t\t\t\t\t\tport_cfg->uc, port_cfg->size);\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\tret = swrm_copy_port_config(swrm, port_cfg,\n"
                "\t\t\t\t\t\t\t    port_cfg->size);\n",
            ),
        ],
    )

    # =========================================================================
    # 9. techpack/audio/dsp/codecs/audio_utils.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_utils.c",
        "/* COS17_R9_W4_AUDIO_UTILS_FIX */",
        "audio_utils.c read/write underflow & OOB bounds, compat MAX_BUFFER_SIZE, buf_alloc state, NULL/mutex hygiene",
        [
            (
                "\tif ((cfg->buffer_count > PCM_BUF_COUNT) ||\n"
                "\t\t(cfg->buffer_count == 1))\n"
                "\t\tcfg->buffer_count = PCM_BUF_COUNT;\n"
                "\n"
                "\taudio->pcm_cfg.buffer_count = cfg->buffer_count;\n"
                "\taudio->pcm_cfg.buffer_size  = cfg->buffer_size;\n"
                "\taudio->pcm_cfg.channel_count = cfg->channel_count;\n"
                "\taudio->pcm_cfg.sample_rate = cfg->sample_rate;\n"
                "\tif (audio->opened && audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\trc = q6asm_audio_client_buf_alloc(IN, audio->ac,\n"
                "\t\t\tALIGN_BUF_SIZE(audio->pcm_cfg.buffer_size),\n"
                "\t\t\taudio->pcm_cfg.buffer_count);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s:session id %d: Buffer Alloc failed\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto ret;\n"
                "\t\t}\n"
                "\t}\n"
                "\taudio->buf_alloc |= BUF_ALLOC_IN;\n",
                "\tif (!cfg->buffer_size || cfg->buffer_size > (1024 * 1024)) { /* COS17_R9_W4_AUDIO_UTILS_FIX */\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto ret;\n"
                "\t}\n"
                "\tif (!cfg->buffer_count || (cfg->buffer_count > PCM_BUF_COUNT) ||\n"
                "\t\t(cfg->buffer_count == 1))\n"
                "\t\tcfg->buffer_count = PCM_BUF_COUNT;\n"
                "\n"
                "\taudio->pcm_cfg.buffer_count = cfg->buffer_count;\n"
                "\taudio->pcm_cfg.buffer_size  = cfg->buffer_size;\n"
                "\taudio->pcm_cfg.channel_count = cfg->channel_count;\n"
                "\taudio->pcm_cfg.sample_rate = cfg->sample_rate;\n"
                "\tif (audio->opened && audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\trc = q6asm_audio_client_buf_alloc(IN, audio->ac,\n"
                "\t\t\tALIGN_BUF_SIZE(audio->pcm_cfg.buffer_size),\n"
                "\t\t\taudio->pcm_cfg.buffer_count);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s:session id %d: Buffer Alloc failed\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto ret;\n"
                "\t\t}\n"
                "\t\taudio->buf_alloc |= BUF_ALLOC_IN;\n"
                "\t}\n",
            ),
            (
                "\t\tif ((cfg.buffer_size < (audio->min_frame_size +\n"
                "\t\t\tsizeof(struct meta_out_dsp))) ||\n"
                "\t\t\t(cfg.buffer_count < FRAME_NUM)) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (cfg.buffer_size > MAX_BUFFER_SIZE) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\taudio->str_cfg.buffer_size = cfg.buffer_size;\n"
                "\t\taudio->str_cfg.buffer_count = cfg.buffer_count;\n"
                "\t\tif (audio->opened) {\n"
                "\t\t\trc = q6asm_audio_client_buf_alloc(OUT, audio->ac,\n"
                "\t\t\t\tALIGN_BUF_SIZE(audio->str_cfg.buffer_size),\n"
                "\t\t\t\taudio->str_cfg.buffer_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"%s: session id %d: Buffer Alloc failed rc=%d\\n\",\n"
                "\t\t\t\t\t__func__, audio->ac->session, rc);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\taudio->buf_alloc |= BUF_ALLOC_OUT;\n",
                "\t\tif ((cfg.buffer_size < (audio->min_frame_size +\n"
                "\t\t\tsizeof(struct meta_out_dsp))) ||\n"
                "\t\t\t(cfg.buffer_count < FRAME_NUM) ||\n"
                "\t\t\t(cfg.buffer_count > FRAME_NUM)) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (cfg.buffer_size > MAX_BUFFER_SIZE) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\taudio->str_cfg.buffer_size = cfg.buffer_size;\n"
                "\t\taudio->str_cfg.buffer_count = cfg.buffer_count;\n"
                "\t\tif (audio->opened) {\n"
                "\t\t\trc = q6asm_audio_client_buf_alloc(OUT, audio->ac,\n"
                "\t\t\t\tALIGN_BUF_SIZE(audio->str_cfg.buffer_size),\n"
                "\t\t\t\taudio->str_cfg.buffer_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"%s: session id %d: Buffer Alloc failed rc=%d\\n\",\n"
                "\t\t\t\t\t__func__, audio->ac->session, rc);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\taudio->buf_alloc |= BUF_ALLOC_OUT;\n"
                "\t\t}\n",
            ),
            (
                "\tdefault:\n"
                "\t\t/* call codec specific ioctl */\n"
                "\t\trc = audio->enc_ioctl(file, cmd, arg);\n",
                "\tdefault:\n"
                "\t\t/* call codec specific ioctl */\n"
                "\t\tif (audio->enc_ioctl)\n"
                "\t\t\trc = audio->enc_ioctl(file, cmd, arg);\n"
                "\t\telse\n"
                "\t\t\trc = -EINVAL;\n",
            ),
            (
                "\t\tif ((cfg.buffer_size < (audio->min_frame_size +\n"
                "\t\t\tsizeof(struct meta_out_dsp))) ||\n"
                "\t\t\t(cfg.buffer_count < FRAME_NUM)) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\taudio->str_cfg.buffer_size = cfg.buffer_size;\n"
                "\t\taudio->str_cfg.buffer_count = cfg.buffer_count;\n"
                "\t\tif (audio->opened) {\n"
                "\t\t\trc = q6asm_audio_client_buf_alloc(OUT, audio->ac,\n"
                "\t\t\t\tALIGN_BUF_SIZE(audio->str_cfg.buffer_size),\n"
                "\t\t\t\taudio->str_cfg.buffer_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"%s: session id %d:\\n\",\n"
                "\t\t\t\t\t__func__, audio->ac->session);\n"
                "\t\t\t\tpr_err(\"Buffer Alloc failed rc=%d\\n\", rc);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\taudio->buf_alloc |= BUF_ALLOC_OUT;\n",
                "\t\tif ((cfg.buffer_size < (audio->min_frame_size +\n"
                "\t\t\tsizeof(struct meta_out_dsp))) ||\n"
                "\t\t\t(cfg.buffer_count < FRAME_NUM) ||\n"
                "\t\t\t(cfg.buffer_count > FRAME_NUM) ||\n"
                "\t\t\t(cfg.buffer_size > MAX_BUFFER_SIZE)) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\taudio->str_cfg.buffer_size = cfg.buffer_size;\n"
                "\t\taudio->str_cfg.buffer_count = cfg.buffer_count;\n"
                "\t\tif (audio->opened) {\n"
                "\t\t\trc = q6asm_audio_client_buf_alloc(OUT, audio->ac,\n"
                "\t\t\t\tALIGN_BUF_SIZE(audio->str_cfg.buffer_size),\n"
                "\t\t\t\taudio->str_cfg.buffer_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"%s: session id %d:\\n\",\n"
                "\t\t\t\t\t__func__, audio->ac->session);\n"
                "\t\t\t\tpr_err(\"Buffer Alloc failed rc=%d\\n\", rc);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\taudio->buf_alloc |= BUF_ALLOC_OUT;\n"
                "\t\t}\n",
            ),
            (
                "\tdefault:\n"
                "\t\t  /* call codec specific ioctl */\n"
                "\t\t  rc = audio->enc_compat_ioctl(file, cmd, arg);\n",
                "\tdefault:\n"
                "\t\t/* call codec specific ioctl */\n"
                "\t\tif (audio->enc_compat_ioctl)\n"
                "\t\t\trc = audio->enc_compat_ioctl(file, cmd, arg);\n"
                "\t\telse\n"
                "\t\t\trc = -EINVAL;\n",
            ),
            (
                "\t\tdata = (unsigned char *)q6asm_is_cpu_buf_avail(OUT, audio->ac,\n"
                "\t\t\t\t\t\t&size, &idx);\n"
                "\t\tif ((count >= (size + mfield_size)) && data) {\n"
                "\t\t\tif (audio->buf_cfg.meta_info_enable) {\n"
                "\t\t\t\tif (copy_to_user(buf,\n"
                "\t\t\t\t\t&audio->out_frame_info[idx][0],\n"
                "\t\t\t\t\tsizeof(unsigned char))) {\n"
                "\t\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tbytes_to_copy =\n"
                "\t\t\t\t\t(size + audio->out_frame_info[idx][1]);\n"
                "\t\t\t\tif (bytes_to_copy == 0) {\n"
                "\t\t\t\t\trc = 0;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t\t/* Number of frames information copied */\n"
                "\t\t\t\tbuf += sizeof(unsigned char);\n"
                "\t\t\t\tcount -= sizeof(unsigned char);\n"
                "\t\t\t} else {\n"
                "\t\t\t\toffset = audio->out_frame_info[idx][1];\n"
                "\t\t\t\tbytes_to_copy = size;\n"
                "\t\t\t}\n",
                "\t\tdata = (unsigned char *)q6asm_is_cpu_buf_avail(OUT, audio->ac,\n"
                "\t\t\t\t\t\t&size, &idx);\n"
                "\t\tif (data && idx < FRAME_NUM &&\n"
                "\t\t    (count >= ((size_t)size + mfield_size))) {\n"
                "\t\t\tsize_t max_buf_sz =\n"
                "\t\t\t\tALIGN_BUF_SIZE(audio->str_cfg.buffer_size);\n"
                "\n"
                "\t\t\tif (audio->buf_cfg.meta_info_enable) {\n"
                "\t\t\t\tif ((u64)size + audio->out_frame_info[idx][1] >\n"
                "\t\t\t\t    max_buf_sz ||\n"
                "\t\t\t\t    (u64)size + audio->out_frame_info[idx][1] >\n"
                "\t\t\t\t    count - sizeof(unsigned char)) {\n"
                "\t\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tif (copy_to_user(buf,\n"
                "\t\t\t\t\t&audio->out_frame_info[idx][0],\n"
                "\t\t\t\t\tsizeof(unsigned char))) {\n"
                "\t\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tbytes_to_copy =\n"
                "\t\t\t\t\t(size + audio->out_frame_info[idx][1]);\n"
                "\t\t\t\tif (bytes_to_copy == 0) {\n"
                "\t\t\t\t\trc = 0;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t\t/* Number of frames information copied */\n"
                "\t\t\t\tbuf += sizeof(unsigned char);\n"
                "\t\t\t\tcount -= sizeof(unsigned char);\n"
                "\t\t\t} else {\n"
                "\t\t\t\toffset = audio->out_frame_info[idx][1];\n"
                "\t\t\t\tbytes_to_copy = size;\n"
                "\t\t\t\tif ((u64)offset + bytes_to_copy > max_buf_sz ||\n"
                "\t\t\t\t    bytes_to_copy > count) {\n"
                "\t\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (!audio->enabled)\n"
                "\t\treturn -EFAULT;\n"
                "\tmutex_lock(&audio->write_lock);\n",
                "\tif (!audio->enabled)\n"
                "\t\treturn -EFAULT;\n"
                "\tif (audio->buf_cfg.meta_info_enable && count < mfield_size)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&audio->write_lock);\n",
            ),
            (
                "\t\tif (audio->buf_cfg.meta_info_enable) {\n"
                "\t\t\tif (buf == start) {\n"
                "\t\t\t\t/* Processing beginning of user buffer */\n"
                "\t\t\t\tif (copy_from_user(cpy_ptr, buf, mfield_size)) {\n",
                "\t\tif (audio->buf_cfg.meta_info_enable) {\n"
                "\t\t\tif (buf == start) {\n"
                "\t\t\t\tif (size < mfield_size) {\n"
                "\t\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t\t/* Processing beginning of user buffer */\n"
                "\t\t\t\tif (copy_from_user(cpy_ptr, buf, mfield_size)) {\n",
            ),
            (
                "int audio_in_release(struct inode *inode, struct file *file)\n"
                "{\n"
                "\tunsigned long flags = 0;\n"
                "\tstruct q6audio_in  *audio = file->private_data;\n"
                "\n"
                "\tpr_info(\"%s: session id %d\\n\", __func__, audio->ac->session);\n"
                "\tmutex_lock(&audio->lock);\n"
                "\taudio_in_disable(audio);\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tmutex_unlock(&audio->lock);\n"
                "\tspin_lock_irqsave(&enc_dec_lock, flags);\n",
                "int audio_in_release(struct inode *inode, struct file *file)\n"
                "{\n"
                "\tunsigned long flags = 0;\n"
                "\tstruct q6audio_in  *audio = file->private_data;\n"
                "\n"
                "\tif (!audio)\n"
                "\t\treturn -EINVAL;\n"
                "\tpr_info(\"%s: session id %d\\n\", __func__, audio->ac->session);\n"
                "\tmutex_lock(&audio->lock);\n"
                "\taudio_in_disable(audio);\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tmutex_unlock(&audio->lock);\n"
                "\tmutex_destroy(&audio->lock);\n"
                "\tmutex_destroy(&audio->read_lock);\n"
                "\tmutex_destroy(&audio->write_lock);\n"
                "\tspin_lock_irqsave(&enc_dec_lock, flags);\n",
            ),
        ],
    )

    # =========================================================================
    # 10. techpack/audio/dsp/codecs/audio_utils_aio.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_utils_aio.c",
        "/* COS17_R9_W4_AUDIO_UTILS_AIO_FIX */",
        "audio_utils_aio.c data_len underflow/OOB, kvaddr/buf_len checks, ION wrap/ref_cnt, release UAF, open cleanup",
        [
            (
                "int insert_eos_buf(struct q6audio_aio *audio,\n"
                "\t\tstruct audio_aio_buffer_node *buf_node)\n"
                "{\n"
                "\tstruct dec_meta_out *eos_buf = buf_node->kvaddr;\n"
                "\n"
                "\tpr_debug(\"%s[%pK]:insert_eos_buf\\n\", __func__, audio);\n",
                "int insert_eos_buf(struct q6audio_aio *audio,\n"
                "\t\tstruct audio_aio_buffer_node *buf_node)\n"
                "{\n"
                "\tstruct dec_meta_out *eos_buf; /* COS17_R9_W4_AUDIO_UTILS_AIO_FIX */\n"
                "\n"
                "\tif (!buf_node || !buf_node->kvaddr ||\n"
                "\t    buf_node->buf.buf_len < sizeof(struct dec_meta_out) +\n"
                "\t\t\t\t    sizeof(eos_buf->meta_out_dsp[0]))\n"
                "\t\treturn 0;\n"
                "\teos_buf = buf_node->kvaddr;\n"
                "\tpr_debug(\"%s[%pK]:insert_eos_buf\\n\", __func__, audio);\n",
            ),
            (
                "static int insert_meta_data_flush(struct q6audio_aio *audio,\n"
                "\tstruct audio_aio_buffer_node *buf_node)\n"
                "{\n"
                "\tstruct dec_meta_out *meta_data = buf_node->kvaddr;\n"
                "\n"
                "\tmeta_data->num_of_frames = 0x0;\n",
                "static int insert_meta_data_flush(struct q6audio_aio *audio,\n"
                "\tstruct audio_aio_buffer_node *buf_node)\n"
                "{\n"
                "\tstruct dec_meta_out *meta_data;\n"
                "\n"
                "\tif (!buf_node || !buf_node->kvaddr ||\n"
                "\t    buf_node->buf.buf_len < sizeof(struct dec_meta_out) +\n"
                "\t\t\t\t    sizeof(meta_data->meta_out_dsp[0]))\n"
                "\t\treturn 0;\n"
                "\tmeta_data = buf_node->kvaddr;\n"
                "\tmeta_data->num_of_frames = 0x0;\n",
            ),
            (
                "\tif (ref_up)\n"
                "\t\tregion->ref_cnt++;\n"
                "\telse\n"
                "\t\tregion->ref_cnt--;\n",
                "\tif (ref_up)\n"
                "\t\tregion->ref_cnt++;\n"
                "\telse if (region->ref_cnt > 0)\n"
                "\t\tregion->ref_cnt--;\n",
            ),
            (
                "\tunion msm_audio_event_payload event_payload = {}; /* COS17_R2_AUDIO_AIO_FIX */\n"
                "\tstruct audio_aio_buffer_node *used_buf;\n"
                "\n"
                "\tspin_lock_irqsave(&audio->dsp_lock, flags);\n"
                "\t/* No active flush in progress */\n"
                "\tif (audio->wflush) {\n"
                "\t\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tif (list_empty(&audio->out_queue)) {\n"
                "\t\tpr_warn(\"%s: ignore unexpected event from dsp\\n\", __func__);\n"
                "\t\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tused_buf = list_first_entry(&audio->out_queue,\n"
                "\t\t\t\t\tstruct audio_aio_buffer_node, list);\n"
                "\tif (token == used_buf->token) {\n"
                "\t\tlist_del(&used_buf->list);\n"
                "\t\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\t\tpr_debug(\"%s[%pK]:consumed buffer\\n\", __func__, audio);\n"
                "\t\tevent_payload.aio_buf = used_buf->buf;\n"
                "\t\taudio_aio_post_event(audio, AUDIO_EVENT_WRITE_DONE,\n"
                "\t\t\t\t\tevent_payload);\n"
                "\t\tkfree(used_buf);\n"
                "\t\tif (list_empty(&audio->out_queue) &&\n"
                "\t\t\t(audio->drv_status & ADRV_STATUS_FSYNC)) {\n",
                "\tunion msm_audio_event_payload event_payload = {}; /* COS17_R2_AUDIO_AIO_FIX */\n"
                "\tstruct audio_aio_buffer_node *used_buf;\n"
                "\tbool queue_empty;\n"
                "\n"
                "\tspin_lock_irqsave(&audio->dsp_lock, flags);\n"
                "\t/* No active flush in progress */\n"
                "\tif (audio->wflush) {\n"
                "\t\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tif (list_empty(&audio->out_queue)) {\n"
                "\t\tpr_warn(\"%s: ignore unexpected event from dsp\\n\", __func__);\n"
                "\t\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tused_buf = list_first_entry(&audio->out_queue,\n"
                "\t\t\t\t\tstruct audio_aio_buffer_node, list);\n"
                "\tif (token == used_buf->token) {\n"
                "\t\tlist_del(&used_buf->list);\n"
                "\t\tqueue_empty = list_empty(&audio->out_queue);\n"
                "\t\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\t\tpr_debug(\"%s[%pK]:consumed buffer\\n\", __func__, audio);\n"
                "\t\tevent_payload.aio_buf = used_buf->buf;\n"
                "\t\taudio_aio_post_event(audio, AUDIO_EVENT_WRITE_DONE,\n"
                "\t\t\t\t\tevent_payload);\n"
                "\t\tkfree(used_buf);\n"
                "\t\tif (queue_empty &&\n"
                "\t\t\t(audio->drv_status & ADRV_STATUS_FSYNC)) {\n",
            ),
            (
                "int audio_aio_release(struct inode *inode, struct file *file)\n"
                "{\n"
                "\tunsigned long flags = 0;\n"
                "\tstruct q6audio_aio *audio = file->private_data;\n"
                "\n"
                "\tpr_debug(\"%s[%pK]\\n\", __func__, audio);\n"
                "\tmutex_lock(&lock);\n",
                "int audio_aio_release(struct inode *inode, struct file *file)\n"
                "{\n"
                "\tunsigned long flags = 0;\n"
                "\tstruct q6audio_aio *audio = file->private_data;\n"
                "\n"
                "\tif (!audio)\n"
                "\t\treturn -EINVAL;\n"
                "\tpr_debug(\"%s[%pK]\\n\", __func__, audio);\n"
                "\tmutex_lock(&lock);\n",
            ),
            (
                "\taudio_aio_reset_event_queue(audio);\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tmutex_unlock(&audio->write_lock);\n"
                "\tmutex_unlock(&audio->read_lock);\n"
                "\tmutex_unlock(&audio->lock);\n"
                "\tmutex_destroy(&audio->lock);\n"
                "\tmutex_destroy(&audio->read_lock);\n"
                "\tmutex_destroy(&audio->write_lock);\n"
                "\tmutex_destroy(&audio->get_event_lock);\n"
                "\tunregister_volume_listener(audio);\n",
                "\taudio_aio_reset_event_queue(audio);\n"
                "\tunregister_volume_listener(audio);\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tmutex_unlock(&audio->write_lock);\n"
                "\tmutex_unlock(&audio->read_lock);\n"
                "\tmutex_unlock(&audio->lock);\n"
                "\tmutex_destroy(&audio->lock);\n"
                "\tmutex_destroy(&audio->read_lock);\n"
                "\tmutex_destroy(&audio->write_lock);\n"
                "\tmutex_destroy(&audio->get_event_lock);\n",
            ),
            (
                "\tif (!audio->enabled || audio->feedback)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!audio || !audio->enabled || audio->feedback)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\trc = audio_aio_process_event_req_common(audio, &usr_evt);\n"
                "\n"
                "\tif (copy_to_user(arg, &usr_evt, sizeof(usr_evt))) {\n"
                "\t\tpr_err(\"%s: copy_to_user failed\\n\", __func__);\n"
                "\t\trc = -EFAULT;\n"
                "\t}\n"
                "\treturn rc;\n",
                "\trc = audio_aio_process_event_req_common(audio, &usr_evt);\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;\n"
                "\n"
                "\tif (copy_to_user(arg, &usr_evt, sizeof(usr_evt))) {\n"
                "\t\tpr_err(\"%s: copy_to_user failed\\n\", __func__);\n"
                "\t\trc = -EFAULT;\n"
                "\t}\n"
                "\treturn rc;\n",
            ),
            (
                "\tusr_evt_32.event_type = usr_evt.event_type;\n"
                "\tswitch (usr_evt_32.event_type) {\n",
                "\tmemset(&usr_evt_32.event_payload, 0,\n"
                "\t       sizeof(usr_evt_32.event_payload));\n"
                "\tusr_evt_32.event_type = usr_evt.event_type;\n"
                "\tswitch (usr_evt_32.event_type) {\n",
            ),
            (
                "\tstruct audio_aio_ion_region *region_elt;\n"
                "\tstruct audio_aio_ion_region t = {.vaddr = vaddr, .len = len };\n"
                "\n"
                "\tlist_for_each_entry(region_elt, &audio->ion_region_queue, list) {\n",
                "\tstruct audio_aio_ion_region *region_elt;\n"
                "\tstruct audio_aio_ion_region t = {.vaddr = vaddr, .len = len };\n"
                "\n"
                "\tif (!len || ((unsigned long)vaddr + len < (unsigned long)vaddr))\n"
                "\t\treturn -EINVAL;\n"
                "\tlist_for_each_entry(region_elt, &audio->ion_region_queue, list) {\n",
            ),
            (
                "\tif (audio->feedback) {\n"
                "\t\t/* Non Tunnel mode */\n"
                "\t\tparam.paddr = buf_node->paddr + sizeof(struct dec_meta_in);\n"
                "\t\tparam.len = buf_node->buf.data_len - sizeof(struct dec_meta_in);\n",
                "\tif (audio->feedback) {\n"
                "\t\t/* Non Tunnel mode */\n"
                "\t\tif (buf_node->buf.data_len < sizeof(struct dec_meta_in))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tparam.paddr = buf_node->paddr + sizeof(struct dec_meta_in);\n"
                "\t\tparam.len = buf_node->buf.data_len - sizeof(struct dec_meta_in);\n",
            ),
            (
                "\tif (dir) {\n"
                "\t\t/* write */\n"
                "\t\tif (!buf_node->paddr ||\n"
                "\t\t\t(buf_node->paddr & 0x1) ||\n"
                "\t\t\t(!audio->feedback && !buf_node->buf.data_len)) {\n"
                "\t\t\tif (buf_node->paddr)\n"
                "\t\t\t\taudio_aio_ion_fixup(audio,\n"
                "\t\t\t\t\tbuf_node->buf.buf_addr,\n"
                "\t\t\t\t\tbuf_node->buf.buf_len, 0, 0);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tret = extract_meta_out_info(audio, buf_node, 1);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_debug(\"%s: extract meta failed with %d\\n\",\n"
                "\t\t\t\t  __func__, ret);\n"
                "\t\t\taudio_aio_ion_fixup(audio, buf_node->buf.buf_addr,\n"
                "\t\t\t\tbuf_node->buf.buf_len, 0, 0);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\t/* Not a EOS buffer */\n"
                "\t\tif (!(buf_node->meta_info.meta_in.nflags & AUDIO_DEC_EOS_SET)) {\n"
                "\t\t\tspin_lock_irqsave(&audio->dsp_lock, flags);\n",
                "\tif (dir) {\n"
                "\t\t/* write */\n"
                "\t\tif (!buf_node->paddr ||\n"
                "\t\t\t(buf_node->paddr & 0x1) ||\n"
                "\t\t\t(buf_node->buf.data_len > buf_node->buf.buf_len) ||\n"
                "\t\t\t(!audio->feedback && !buf_node->buf.data_len)) {\n"
                "\t\t\tif (buf_node->paddr)\n"
                "\t\t\t\taudio_aio_ion_fixup(audio,\n"
                "\t\t\t\t\tbuf_node->buf.buf_addr,\n"
                "\t\t\t\t\tbuf_node->buf.buf_len, 0, 0);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tret = extract_meta_out_info(audio, buf_node, 1);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_debug(\"%s: extract meta failed with %d\\n\",\n"
                "\t\t\t\t  __func__, ret);\n"
                "\t\t\taudio_aio_ion_fixup(audio, buf_node->buf.buf_addr,\n"
                "\t\t\t\tbuf_node->buf.buf_len, 0, 0);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\t/* Not a EOS buffer */\n"
                "\t\tif (!(buf_node->meta_info.meta_in.nflags & AUDIO_DEC_EOS_SET)) {\n"
                "\t\t\tif (audio->feedback &&\n"
                "\t\t\t    buf_node->buf.data_len < sizeof(struct dec_meta_in)) {\n"
                "\t\t\t\taudio_aio_ion_fixup(audio,\n"
                "\t\t\t\t\tbuf_node->buf.buf_addr,\n"
                "\t\t\t\t\tbuf_node->buf.buf_len, 0, 0);\n"
                "\t\t\t\tkfree(buf_node);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tspin_lock_irqsave(&audio->dsp_lock, flags);\n",
            ),
            (
                "cleanup:\n"
                "\tlist_for_each_safe(ptr, next, &audio->free_event_queue) {\n"
                "\t\te_node = list_first_entry(&audio->free_event_queue,\n"
                "\t\t\t\t   struct audio_aio_event, list);\n"
                "\t\tlist_del(&e_node->list);\n"
                "\t\tkfree(e_node);\n"
                "\t}\n"
                "fail:\n",
                "cleanup:\n"
                "\tlist_for_each_safe(ptr, next, &audio->free_event_queue) {\n"
                "\t\te_node = list_first_entry(&audio->free_event_queue,\n"
                "\t\t\t\t   struct audio_aio_event, list);\n"
                "\t\tlist_del(&e_node->list);\n"
                "\t\tkfree(e_node);\n"
                "\t}\n"
                "\taudio->opened = 0;\n"
                "\tfile->private_data = NULL;\n"
                "\tmutex_destroy(&audio->lock);\n"
                "\tmutex_destroy(&audio->read_lock);\n"
                "\tmutex_destroy(&audio->write_lock);\n"
                "\tmutex_destroy(&audio->get_event_lock);\n"
                "fail:\n",
            ),
        ],
    )

    # =========================================================================
    # 11. techpack/audio/dsp/codecs/audio_hwacc_effects.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_hwacc_effects.c",
        "/* COS17_R9_W4_AUDIO_HWACC_EFFECTS_FIX */",
        "audio_hwacc_effects.c wait_event_timeout rc reset, double AUDIO_START & CMD_CLOSE cleanup, compat_ptr, NULL/memset",
        [
            (
                "\tstruct q6audio_effects *effects = file->private_data;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tswitch (cmd) {\n"
                "\tcase AUDIO_START: {\n"
                "\t\tpr_debug(\"%s: AUDIO_START\\n\", __func__);\n"
                "\n"
                "\t\tmutex_lock(&effects->lock);\n"
                "\n"
                "\t\trc = q6asm_open_read_write_v2(effects->ac,\n",
                "\tstruct q6audio_effects *effects = file->private_data; /* COS17_R9_W4_AUDIO_HWACC_EFFECTS_FIX */\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!effects)\n"
                "\t\treturn -EINVAL;\n"
                "\tswitch (cmd) {\n"
                "\tcase AUDIO_START: {\n"
                "\t\tpr_debug(\"%s: AUDIO_START\\n\", __func__);\n"
                "\n"
                "\t\tmutex_lock(&effects->lock);\n"
                "\t\tif (effects->opened) {\n"
                "\t\t\trc = -EBUSY;\n"
                "\t\t\tmutex_unlock(&effects->lock);\n"
                "\t\t\tgoto ioctl_fail;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = q6asm_open_read_write_v2(effects->ac,\n",
            ),
            (
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s: Write buffer Allocation failed rc = %d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tmutex_unlock(&effects->lock);\n"
                "\t\t\tgoto ioctl_fail;\n"
                "\t\t}\n",
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s: Write buffer Allocation failed rc = %d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\t\tq6asm_cmd(effects->ac, CMD_CLOSE);\n"
                "\t\t\teffects->opened = 0;\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tmutex_unlock(&effects->lock);\n"
                "\t\t\tgoto ioctl_fail;\n"
                "\t\t}\n",
            ),
            (
                "\t\trc = wait_event_timeout(effects->write_wait,\n"
                "\t\t\t\t\tatomic_read(&effects->out_count),\n"
                "\t\t\t\t\tWAIT_TIMEDOUT_DURATION_SECS * HZ);\n"
                "\t\tif (!rc) {\n"
                "\t\t\tpr_err(\"%s: write wait_event_timeout\\n\", __func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\t mutex_unlock(&effects->lock);\n"
                "\t\t\tgoto ioctl_fail;\n"
                "\t\t}\n",
                "\t\trc = wait_event_timeout(effects->write_wait,\n"
                "\t\t\t\t\tatomic_read(&effects->out_count),\n"
                "\t\t\t\t\tWAIT_TIMEDOUT_DURATION_SECS * HZ);\n"
                "\t\tif (!rc) {\n"
                "\t\t\tpr_err(\"%s: write wait_event_timeout\\n\", __func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tmutex_unlock(&effects->lock);\n"
                "\t\t\tgoto ioctl_fail;\n"
                "\t\t}\n"
                "\t\trc = 0;\n",
            ),
            (
                "\t\trc = wait_event_timeout(effects->read_wait,\n"
                "\t\t\t\t\tatomic_read(&effects->in_count),\n"
                "\t\t\t\t\tWAIT_TIMEDOUT_DURATION_SECS * HZ);\n"
                "\t\tif (!rc) {\n"
                "\t\t\tpr_err(\"%s: read wait_event_timeout\\n\", __func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tmutex_unlock(&effects->lock);\n"
                "\t\t\tgoto ioctl_fail;\n"
                "\t\t}\n",
                "\t\trc = wait_event_timeout(effects->read_wait,\n"
                "\t\t\t\t\tatomic_read(&effects->in_count),\n"
                "\t\t\t\t\tWAIT_TIMEDOUT_DURATION_SECS * HZ);\n"
                "\t\tif (!rc) {\n"
                "\t\t\tpr_err(\"%s: read wait_event_timeout\\n\", __func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tmutex_unlock(&effects->lock);\n"
                "\t\t\tgoto ioctl_fail;\n"
                "\t\t}\n"
                "\t\trc = 0;\n",
            ),
            (
                "readbuf_fail:\n"
                "\tq6asm_audio_client_buf_free_contiguous(IN,\n"
                "\t\t\t\t\teffects->ac);\n"
                "\tmutex_unlock(&effects->lock);\n"
                "\treturn rc;\n"
                "cfg_fail:\n"
                "\tq6asm_audio_client_buf_free_contiguous(IN,\n"
                "\t\t\t\t\teffects->ac);\n"
                "\tq6asm_audio_client_buf_free_contiguous(OUT,\n"
                "\t\t\t\t\teffects->ac);\n"
                "\teffects->buf_alloc = 0;\n"
                "\tmutex_unlock(&effects->lock);\n"
                "\treturn rc;\n",
                "readbuf_fail:\n"
                "\tq6asm_audio_client_buf_free_contiguous(IN,\n"
                "\t\t\t\t\teffects->ac);\n"
                "\tq6asm_cmd(effects->ac, CMD_CLOSE);\n"
                "\teffects->opened = 0;\n"
                "\tmutex_unlock(&effects->lock);\n"
                "\treturn rc;\n"
                "cfg_fail:\n"
                "\tq6asm_audio_client_buf_free_contiguous(IN,\n"
                "\t\t\t\t\teffects->ac);\n"
                "\tq6asm_audio_client_buf_free_contiguous(OUT,\n"
                "\t\t\t\t\teffects->ac);\n"
                "\teffects->buf_alloc = 0;\n"
                "\tq6asm_cmd(effects->ac, CMD_CLOSE);\n"
                "\teffects->opened = 0;\n"
                "\tmutex_unlock(&effects->lock);\n"
                "\treturn rc;\n",
            ),
            (
                "\tstruct q6audio_effects *effects = file->private_data;\n"
                "\tint rc = 0;\n"
                "\tlong argvalues[MAX_PP_PARAMS_SZ] = {0};\n"
                "\n"
                "\tswitch (cmd) {\n",
                "\tstruct q6audio_effects *effects = file->private_data;\n"
                "\tint rc = 0;\n"
                "\tlong argvalues[MAX_PP_PARAMS_SZ] = {0};\n"
                "\n"
                "\tif (!effects)\n"
                "\t\treturn -EINVAL;\n"
                "\tswitch (cmd) {\n",
            ),
            (
                "\tcase AUDIO_EFFECTS_GET_BUF_AVAIL: {\n"
                "\t\tstruct msm_hwacc_buf_avail buf_avail;\n"
                "\n"
                "\t\tbuf_avail.input_num_avail = atomic_read(&effects->in_count);\n",
                "\tcase AUDIO_EFFECTS_GET_BUF_AVAIL: {\n"
                "\t\tstruct msm_hwacc_buf_avail buf_avail;\n"
                "\n"
                "\t\tmemset(&buf_avail, 0, sizeof(buf_avail));\n"
                "\t\tbuf_avail.input_num_avail = atomic_read(&effects->in_count);\n",
            ),
            (
                "\tstruct q6audio_effects *effects = file->private_data;\n"
                "\tint rc = 0, i;\n"
                "\n"
                "\tswitch (cmd) {\n",
                "\tstruct q6audio_effects *effects = file->private_data;\n"
                "\tint rc = 0, i;\n"
                "\n"
                "\tif (!effects)\n"
                "\t\treturn -EINVAL;\n"
                "\tswitch (cmd) {\n",
            ),
            (
                "\tcase AUDIO_EFFECTS_WRITE32: {\n"
                "\t\trc = audio_effects_shared_ioctl(file, AUDIO_EFFECTS_WRITE, arg);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_EFFECTS_READ32: {\n"
                "\t\trc = audio_effects_shared_ioctl(file, AUDIO_EFFECTS_READ, arg);\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_EFFECTS_WRITE32: {\n"
                "\t\trc = audio_effects_shared_ioctl(file, AUDIO_EFFECTS_WRITE,\n"
                "\t\t\t\t\t\t(unsigned long)compat_ptr(arg));\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_EFFECTS_READ32: {\n"
                "\t\trc = audio_effects_shared_ioctl(file, AUDIO_EFFECTS_READ,\n"
                "\t\t\t\t\t\t(unsigned long)compat_ptr(arg));\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\tmutex_destroy(&effects->lock);\n"
                "\tkfree(effects);\n",
                "\tmutex_destroy(&effects->lock);\n"
                "\tfile->private_data = NULL;\n"
                "\tkfree(effects);\n",
            ),
        ],
    )

    # =========================================================================
    # 12. techpack/audio/dsp/codecs/q6audio_v2.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/q6audio_v2.c",
        "/* COS17_R9_W4_Q6AUDIO_V2_FIX */",
        "q6audio_v2.c NULL checks for audio->ac and payload in q6asm_in_cb/audio_in_get_dsp_frames",
        [
            (
                "\tif (audio == NULL) {\n"
                "\t\tpr_err(\"%s: failed to get q6audio value\\n\", __func__);\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tif (audio == NULL || audio->ac == NULL) { /* COS17_R9_W4_Q6AUDIO_V2_FIX */\n"
                "\t\tpr_err(\"%s: failed to get q6audio value\\n\", __func__);\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\tstruct q6audio_in *audio = (struct q6audio_in *)priv;\n"
                "\tuint32_t index;\n"
                "\n"
                "\tindex = q6asm_get_buf_index_from_token(token);\n",
                "\tstruct q6audio_in *audio = (struct q6audio_in *)priv;\n"
                "\tuint32_t index;\n"
                "\n"
                "\tif (!audio || !audio->ac || !payload) {\n"
                "\t\tpr_err(\"%s: invalid audio or payload\\n\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tindex = q6asm_get_buf_index_from_token(token);\n",
            ),
        ],
    )

    # =========================================================================
    # 13. techpack/audio/dsp/codecs/q6audio_v2_aio.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/q6audio_v2_aio.c",
        "/* COS17_R9_W4_Q6AUDIO_V2_AIO_FIX */",
        "q6audio_v2_aio.c payload NULL guards and extract_meta_out_info kvaddr/output buf_len check",
        [
            (
                "\tcase ASM_DATA_CMD_MEDIA_FMT_UPDATE_V2:\n"
                "\tcase ASM_STREAM_CMD_SET_ENCDEC_PARAM:\n"
                "\t\tpr_debug(\"%s[%pK]:payload0[%x] payloa1d[%x]opcode= 0x%x\\n\",\n"
                "\t\t\t__func__, audio, payload[0], payload[1], opcode);\n"
                "\t\tbreak;\n"
                "\tcase ASM_DATA_EVENT_SR_CM_CHANGE_NOTIFY:\n"
                "\tcase ASM_DATA_EVENT_ENC_SR_CM_CHANGE_NOTIFY:\n"
                "\t\tpr_debug(\"%s[%pK]: ASM_DATA_EVENT_SR_CM_CHANGE_NOTIFY, payload[0]-sr = %d, payload[1]-chl = %d, payload[2] = %d, payload[3] = %d\\n\",\n",
                "\tcase ASM_DATA_CMD_MEDIA_FMT_UPDATE_V2: /* COS17_R9_W4_Q6AUDIO_V2_AIO_FIX */\n"
                "\tcase ASM_STREAM_CMD_SET_ENCDEC_PARAM:\n"
                "\t\tif (payload)\n"
                "\t\t\tpr_debug(\"%s[%pK]:payload0[%x] payloa1d[%x]opcode= 0x%x\\n\",\n"
                "\t\t\t\t__func__, audio, payload[0], payload[1], opcode);\n"
                "\t\tbreak;\n"
                "\tcase ASM_DATA_EVENT_SR_CM_CHANGE_NOTIFY:\n"
                "\tcase ASM_DATA_EVENT_ENC_SR_CM_CHANGE_NOTIFY:\n"
                "\t\tif (!payload)\n"
                "\t\t\tbreak;\n"
                "\t\tpr_debug(\"%s[%pK]: ASM_DATA_EVENT_SR_CM_CHANGE_NOTIFY, payload[0]-sr = %d, payload[1]-chl = %d, payload[2] = %d, payload[3] = %d\\n\",\n",
            ),
            (
                "int extract_meta_out_info(struct q6audio_aio *audio,\n"
                "\t\tstruct audio_aio_buffer_node *buf_node, int dir)\n"
                "{\n"
                "\tstruct dec_meta_out *meta_data = buf_node->kvaddr;\n"
                "\tuint32_t temp;\n",
                "int extract_meta_out_info(struct q6audio_aio *audio,\n"
                "\t\tstruct audio_aio_buffer_node *buf_node, int dir)\n"
                "{\n"
                "\tstruct dec_meta_out *meta_data;\n"
                "\tuint32_t temp;\n"
                "\n"
                "\tif (!audio || !buf_node || !buf_node->kvaddr)\n"
                "\t\treturn -EINVAL;\n"
                "\tmeta_data = buf_node->kvaddr;\n",
            ),
            (
                "\t} else { /* output buffer - Read */\n"
                "\t\tmemcpy((char *)buf_node->kvaddr,\n"
                "\t\t\t&buf_node->meta_info.meta_out,\n"
                "\t\t\tsizeof(struct dec_meta_out));\n",
                "\t} else { /* output buffer - Read */\n"
                "\t\tif (buf_node->buf.buf_len < sizeof(struct dec_meta_out) +\n"
                "\t\t\t\t\t    sizeof(struct meta_out_dsp)) {\n"
                "\t\t\tpr_err(\"%s: invalid output buf len %u\\n\",\n"
                "\t\t\t       __func__, buf_node->buf.buf_len);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tmemcpy((char *)buf_node->kvaddr,\n"
                "\t\t\t&buf_node->meta_info.meta_out,\n"
                "\t\t\tsizeof(struct dec_meta_out));\n",
            ),
            (
                "\t/* No active flush in progress */\n"
                "\tif (audio->rflush) {\n"
                "\t\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* Statistics of read */\n",
                "\t/* No active flush in progress */\n"
                "\tif (audio->rflush || !payload) {\n"
                "\t\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* Statistics of read */\n",
            ),
        ],
    )

    # =========================================================================
    # 14. techpack/audio/dsp/codecs/audio_native.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_native.c",
        "/* COS17_R9_W4_AUDIO_NATIVE_FIX */",
        "audio_native.c initialize enc_dec_lock before registering codec misc devices",
        [
            (
                "static int __init audio_native_init(void)\n"
                "{\n"
                "\taac_in_init();\n",
                "static int __init audio_native_init(void)\n"
                "{\n"
                "\tspin_lock_init(&enc_dec_lock); /* COS17_R9_W4_AUDIO_NATIVE_FIX */\n"
                "\taac_in_init();\n",
            ),
            (
                "\tqcelp_in_init();\n"
                "\tspin_lock_init(&enc_dec_lock);\n"
                "\treturn 0;\n",
                "\tqcelp_in_init();\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 15. techpack/audio/dsp/codecs/aac_in.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/aac_in.c",
        "/* COS17_R9_W4_AAC_IN_FIX */",
        "aac_in.c reopen audio->opened/buf_alloc, inner switch break, pre-mutate SBR check, CMD_CLOSE on open fail",
        [
            (
                "\t\t\taudio->stopped = 0;\n"
                "\t\t}\n",
                "\t\t\taudio->opened = 1; /* COS17_R9_W4_AAC_IN_FIX */\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t\trc = audio_in_buf_alloc(audio);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"%s:session id %d: buffer allocation failed\\n\",\n"
                "\t\t\t\t       __func__, audio->ac->session);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "\t\tdefault:\n"
                "\t\t\tpr_err(\"%s:session id %d: unsupported AAC format %d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session,\n"
                "\t\t\t\tcfg->stream_format);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (cfg->channels == 1) {\n",
                "\t\tdefault:\n"
                "\t\t\tpr_err(\"%s:session id %d: unsupported AAC format %d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session,\n"
                "\t\t\t\tcfg->stream_format);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (rc < 0)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (cfg->channels == 1) {\n",
            ),
            (
                "\t\taudio_aac_cfg->sbr_on_flag = aac_cfg->sbr_on_flag;\n"
                "\t\taudio_aac_cfg->sbr_ps_on_flag = aac_cfg->sbr_ps_on_flag;\n"
                "\t\tif ((audio_aac_cfg->sbr_on_flag == 1) ||\n"
                "\t\t\t (audio_aac_cfg->sbr_ps_on_flag == 1)) {\n"
                "\t\t\tif (enc_cfg->sample_rate < 24000) {\n"
                "\t\t\t\tpr_err(\"%s: ERROR in setting samplerate = %d\\n\",\n"
                "\t\t\t\t\t__func__, enc_cfg->sample_rate);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n",
                "\t\tif ((aac_cfg->sbr_on_flag == 1) ||\n"
                "\t\t    (aac_cfg->sbr_ps_on_flag == 1)) {\n"
                "\t\t\tif (enc_cfg->sample_rate < 24000) {\n"
                "\t\t\t\tpr_err(\"%s: ERROR in setting samplerate = %d\\n\",\n"
                "\t\t\t\t\t__func__, enc_cfg->sample_rate);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\taudio_aac_cfg->sbr_on_flag = aac_cfg->sbr_on_flag;\n"
                "\t\taudio_aac_cfg->sbr_ps_on_flag = aac_cfg->sbr_ps_on_flag;\n",
            ),
            (
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__,\n"
                "\t\t\t\taudio->ac->session, rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__,\n"
                "\t\t\t\taudio->ac->session, rc);\n"
                "\t\t\tq6asm_cmd(audio->ac, CMD_CLOSE);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tmutex_destroy(&audio->lock);\n"
                "\tmutex_destroy(&audio->read_lock);\n"
                "\tmutex_destroy(&audio->write_lock);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 16. techpack/audio/dsp/codecs/amrnb_in.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/amrnb_in.c",
        "/* COS17_R9_W4_AMRNB_IN_FIX */",
        "amrnb_in.c CMD_CLOSE on q6asm_reg_tx_overflow failure and mutex cleanup in fail path",
        [
            (
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session,\n"
                "\t\t\t\trc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) { /* COS17_R9_W4_AMRNB_IN_FIX */\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session,\n"
                "\t\t\t\trc);\n"
                "\t\t\tq6asm_cmd(audio->ac, CMD_CLOSE);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tmutex_destroy(&audio->lock);\n"
                "\tmutex_destroy(&audio->read_lock);\n"
                "\tmutex_destroy(&audio->write_lock);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 17. techpack/audio/dsp/codecs/amrwb_in.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/amrwb_in.c",
        "/* COS17_R9_W4_AMRWB_IN_FIX */",
        "amrwb_in.c missing braces causing unconditional -EFAULT, CMD_CLOSE on open fail, mutex cleanup",
        [
            (
                "\tcase AUDIO_GET_AMRWB_ENC_CONFIG: {\n"
                "\t\tif (copy_to_user((void *)arg, audio->enc_cfg,\n"
                "\t\t\t\tsizeof(struct msm_audio_amrwb_enc_config)))\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_AMRWB_ENC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_GET_AMRWB_ENC_CONFIG: {\n"
                "\t\tif (copy_to_user((void *)arg, audio->enc_cfg, /* COS17_R9_W4_AMRWB_IN_FIX */\n"
                "\t\t\t\tsizeof(struct msm_audio_amrwb_enc_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_AMRWB_ENC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session,\n"
                "\t\t\t\trc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session,\n"
                "\t\t\t\trc);\n"
                "\t\t\tq6asm_cmd(audio->ac, CMD_CLOSE);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tmutex_destroy(&audio->lock);\n"
                "\tmutex_destroy(&audio->read_lock);\n"
                "\tmutex_destroy(&audio->write_lock);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 18. techpack/audio/dsp/codecs/evrc_in.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/evrc_in.c",
        "/* COS17_R9_W4_EVRC_IN_FIX */",
        "evrc_in.c CMD_CLOSE on q6asm_reg_tx_overflow failure and mutex cleanup in fail path",
        [
            (
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__,\n"
                "\t\t\t\taudio->ac->session, rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) { /* COS17_R9_W4_EVRC_IN_FIX */\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__,\n"
                "\t\t\t\taudio->ac->session, rc);\n"
                "\t\t\tq6asm_cmd(audio->ac, CMD_CLOSE);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tmutex_destroy(&audio->lock);\n"
                "\tmutex_destroy(&audio->read_lock);\n"
                "\tmutex_destroy(&audio->write_lock);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 19. techpack/audio/dsp/codecs/g711alaw_in.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/g711alaw_in.c",
        "/* COS17_R9_W4_G711ALAW_IN_FIX */",
        "g711alaw_in.c CMD_CLOSE on q6asm_reg_tx_overflow failure and mutex cleanup in fail path",
        [
            (
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session, rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) { /* COS17_R9_W4_G711ALAW_IN_FIX */\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session, rc);\n"
                "\t\t\tq6asm_cmd(audio->ac, CMD_CLOSE);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tmutex_destroy(&audio->lock);\n"
                "\tmutex_destroy(&audio->read_lock);\n"
                "\tmutex_destroy(&audio->write_lock);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 20. techpack/audio/dsp/codecs/g711mlaw_in.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/g711mlaw_in.c",
        "/* COS17_R9_W4_G711MLAW_IN_FIX */",
        "g711mlaw_in.c CMD_CLOSE on q6asm_reg_tx_overflow failure and mutex cleanup in fail path",
        [
            (
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session, rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) { /* COS17_R9_W4_G711MLAW_IN_FIX */\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session, rc);\n"
                "\t\t\tq6asm_cmd(audio->ac, CMD_CLOSE);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tmutex_destroy(&audio->lock);\n"
                "\tmutex_destroy(&audio->read_lock);\n"
                "\tmutex_destroy(&audio->write_lock);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 21. techpack/audio/dsp/codecs/qcelp_in.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/qcelp_in.c",
        "/* COS17_R9_W4_QCELP_IN_FIX */",
        "qcelp_in.c CMD_CLOSE on q6asm_reg_tx_overflow failure and mutex cleanup in fail path",
        [
            (
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session, rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
                "\t\t/* register for tx overflow (valid for tunnel mode only) */\n"
                "\t\trc = q6asm_reg_tx_overflow(audio->ac, 0x01);\n"
                "\t\tif (rc < 0) { /* COS17_R9_W4_QCELP_IN_FIX */\n"
                "\t\t\tpr_err(\"%s:session id %d: TX Overflow registration failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, audio->ac->session, rc);\n"
                "\t\t\tq6asm_cmd(audio->ac, CMD_CLOSE);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tmutex_destroy(&audio->lock);\n"
                "\tmutex_destroy(&audio->read_lock);\n"
                "\tmutex_destroy(&audio->write_lock);\n"
                "\tkfree(audio->enc_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 22. techpack/audio/dsp/codecs/audio_aac.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_aac.c",
        "/* COS17_R9_W4_AUDIO_AAC_FIX */",
        "audio_aac.c zero-init aac_cfg, audio->lock in start/cfg, default -EINVAL, fail_aio cleanup, ws_lock init/exit order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_aac_cfg aac_cfg;\n"
                "\t\tstruct msm_audio_aac_config *aac_config;\n"
                "\t\tuint32_t sbr_ps = 0x00;\n"
                "\n"
                "\t\tpr_debug(\"%s: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\t\taudio->ac->session);\n",
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_aac_cfg aac_cfg; /* COS17_R9_W4_AUDIO_AAC_FIX */\n"
                "\t\tstruct msm_audio_aac_config *aac_config;\n"
                "\t\tuint32_t sbr_ps = 0x00;\n"
                "\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tdo {\n"
                "\t\tmemset(&aac_cfg, 0, sizeof(aac_cfg));\n"
                "\t\tpr_debug(\"%s: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\t\taudio->ac->session);\n",
            ),
            (
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_AAC_CONFIG: {\n"
                "\t\tstruct msm_audio_aac_config *aac_config;\n"
                "\t\tuint16_t sce_left = 1, sce_right = 2;\n"
                "\n"
                "\t\tpr_debug(\"%s: AUDIO_SET_AAC_CONFIG\\n\", __func__);\n"
                "\t\taac_config = (struct msm_audio_aac_config *)arg;\n"
                "\t\tif (aac_config == NULL) {\n"
                "\t\t\tpr_err(\"%s: Invalid config pointer\\n\", __func__);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tmemcpy(audio->codec_cfg, aac_config,\n"
                "\t\t\t\tsizeof(struct msm_audio_aac_config));\n",
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_AAC_CONFIG: {\n"
                "\t\tstruct msm_audio_aac_config *aac_config;\n"
                "\t\tuint16_t sce_left = 1, sce_right = 2;\n"
                "\n"
                "\t\tpr_debug(\"%s: AUDIO_SET_AAC_CONFIG\\n\", __func__);\n"
                "\t\taac_config = (struct msm_audio_aac_config *)arg;\n"
                "\t\tif (aac_config == NULL) {\n"
                "\t\t\tpr_err(\"%s: Invalid config pointer\\n\", __func__);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tmemcpy(audio->codec_cfg, aac_config,\n"
                "\t\t\t\tsizeof(struct msm_audio_aac_config));\n",
            ),
            (
                "\t\t\tif (rc < 0)\n"
                "\t\t\t\tpr_err(\"%s:asm cmd dualmono failed rc=%d\\n\",\n"
                "\t\t\t\t\t __func__, rc);\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_err(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\tbreak;\n",
                "\t\t\tif (rc < 0)\n"
                "\t\t\t\tpr_err(\"%s:asm cmd dualmono failed rc=%d\\n\",\n"
                "\t\t\t\t\t __func__, rc);\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_err(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tbreak;\n",
            ),
            (
                "\tcase AUDIO_GET_AAC_CONFIG: {\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_aac_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_AAC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_GET_AAC_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_aac_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_AAC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\tcase AUDIO_GET_AAC_CONFIG_32: {\n"
                "\t\tstruct msm_audio_aac_config *aac_config;\n"
                "\t\tstruct msm_audio_aac_config32 aac_config_32;\n"
                "\n"
                "\t\taac_config = (struct msm_audio_aac_config *)audio->codec_cfg;\n",
                "\tcase AUDIO_GET_AAC_CONFIG_32: {\n"
                "\t\tstruct msm_audio_aac_config *aac_config;\n"
                "\t\tstruct msm_audio_aac_config32 aac_config_32;\n"
                "\n"
                "\t\tmemset(&aac_config_32, 0, sizeof(aac_config_32));\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\taac_config = (struct msm_audio_aac_config *)audio->codec_cfg;\n",
            ),
            (
                "\t\tif (copy_to_user((void *)arg, &aac_config_32,\n"
                "\t\t\tsizeof(aac_config_32))) {\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_AAC_CONFIG_32 failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tbreak;\n",
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tif (copy_to_user((void *)arg, &aac_config_32,\n"
                "\t\t\tsizeof(aac_config_32))) {\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_AAC_CONFIG_32 failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_MPEG4_AAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open AAC decoder, expected frames is always 1\n"
                "\t\t * audio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\t */\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_MPEG4_AAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_MPEG4_AAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open AAC decoder, expected frames is always 1\n"
                "\t\t * audio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\t */\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_MPEG4_AAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_aac_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_aac_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_aac_misc.this_device, true);\n"
                "\taudio_aac_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_aac_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_aac_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_aac_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_aac_misc);\n"
                "}\n",
                "int __init audio_aac_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_aac_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_aac_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_aac_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_aac_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_aac_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_aac_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_aac_misc);\n"
                "\tmutex_destroy(&audio_aac_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 23. techpack/audio/dsp/codecs/audio_alac.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_alac.c",
        "/* COS17_R9_W4_AUDIO_ALAC_FIX */",
        "audio_alac.c zero-init alac_cfg, audio->lock in start/cfg, default -EINVAL, fail_aio cleanup, ws_lock order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_alac_cfg alac_cfg;\n"
                "\t\tstruct msm_audio_alac_config *alac_config;\n"
                "\t\tu8 channel_mapping[PCM_FORMAT_MAX_NUM_CHANNEL];\n"
                "\n"
                "\t\tmemset(channel_mapping, 0, PCM_FORMAT_MAX_NUM_CHANNEL);\n",
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_alac_cfg alac_cfg; /* COS17_R9_W4_AUDIO_ALAC_FIX */\n"
                "\t\tstruct msm_audio_alac_config *alac_config;\n"
                "\t\tu8 channel_mapping[PCM_FORMAT_MAX_NUM_CHANNEL];\n"
                "\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tdo {\n"
                "\t\tmemset(&alac_cfg, 0, sizeof(alac_cfg));\n"
                "\t\tmemset(channel_mapping, 0, PCM_FORMAT_MAX_NUM_CHANNEL);\n",
            ),
            (
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_err(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\tbreak;\n",
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_err(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tbreak;\n",
            ),
            (
                "\tcase AUDIO_GET_ALAC_CONFIG: {\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_alac_config))) {\n"
                "\t\t\tpr_err(\"%s:copy_to_user for AUDIO_GET_ALAC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_ALAC_CONFIG: {\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_alac_config))) {\n"
                "\t\t\tpr_err(\"%s:copy_from_user for AUDIO_SET_ALAC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_GET_ALAC_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_alac_config))) {\n"
                "\t\t\tpr_err(\"%s:copy_to_user for AUDIO_GET_ALAC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_ALAC_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_alac_config))) {\n"
                "\t\t\tpr_err(\"%s:copy_from_user for AUDIO_SET_ALAC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t\tmemset(&alac_config_32, 0, sizeof(alac_config_32));\n"
                "\n"
                "\t\talac_config = (struct msm_audio_alac_config *)audio->codec_cfg;\n",
                "\t\tmemset(&alac_config_32, 0, sizeof(alac_config_32));\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\talac_config = (struct msm_audio_alac_config *)audio->codec_cfg;\n",
            ),
            (
                "\t\talac_config_32.channelLayout = alac_config->channelLayout;\n"
                "\n"
                "\t\tif (copy_to_user((void *)arg, &alac_config_32,\n",
                "\t\talac_config_32.channelLayout = alac_config->channelLayout;\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\n"
                "\t\tif (copy_to_user((void *)arg, &alac_config_32,\n",
            ),
            (
                "\t\talac_config = (struct msm_audio_alac_config *)audio->codec_cfg;\n"
                "\t\talac_config->frameLength = alac_config_32.frameLength;\n",
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\talac_config = (struct msm_audio_alac_config *)audio->codec_cfg;\n"
                "\t\talac_config->frameLength = alac_config_32.frameLength;\n",
            ),
            (
                "\t\talac_config->channelLayout = alac_config_32.channelLayout;\n"
                "\n"
                "\t\tbreak;\n",
                "\t\talac_config->channelLayout = alac_config_32.channelLayout;\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\n"
                "\t\tbreak;\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_ALAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open ALAC decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_ALAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_ALAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open ALAC decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_ALAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_alac_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_alac_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_alac_misc.this_device, true);\n"
                "\taudio_alac_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_alac_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_alac_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_alac_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_alac_misc);\n"
                "}\n",
                "int __init audio_alac_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_alac_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_alac_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_alac_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_alac_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_alac_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_alac_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_alac_misc);\n"
                "\tmutex_destroy(&audio_alac_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 24. techpack/audio/dsp/codecs/audio_amrnb.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_amrnb.c",
        "/* COS17_R9_W4_AUDIO_AMRNB_FIX */",
        "audio_amrnb.c audio->lock in AUDIO_START, fail_aio cleanup, ws_lock init/exit order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"pcm output block config failed\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"Audio Start procedure failed rc=%d\\n\", rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"AUDIO_START success enable[%d]\\n\", audio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_START: {\n"
                "\t\tmutex_lock(&audio->lock); /* COS17_R9_W4_AUDIO_AMRNB_FIX */\n"
                "\t\tdo {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"pcm output block config failed\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"Audio Start procedure failed rc=%d\\n\", rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"AUDIO_START success enable[%d]\\n\", audio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\tcase AUDIO_START: {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"%s: pcm output block config failed rc=%d\\n\",\n"
                "\t\t\t\t\t__func__, rc);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"%s: Audio Start procedure failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"AUDIO_START success enable[%d]\\n\", audio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_START: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tdo {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"%s: pcm output block config failed rc=%d\\n\",\n"
                "\t\t\t\t\t__func__, rc);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"%s: Audio Start procedure failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"AUDIO_START success enable[%d]\\n\", audio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_AMRNB);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_AMRNB);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_AMRNB);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_AMRNB);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_amrnb_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_amrnb_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_amrnb_misc.this_device, true);\n"
                "\taudio_amrnb_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_amrnb_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_amrnb_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_amrnb_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_amrnb_misc);\n"
                "}\n",
                "int __init audio_amrnb_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_amrnb_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_amrnb_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_amrnb_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_amrnb_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_amrnb_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_amrnb_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_amrnb_misc);\n"
                "\tmutex_destroy(&audio_amrnb_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 25. techpack/audio/dsp/codecs/audio_amrwb.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_amrwb.c",
        "/* COS17_R9_W4_AUDIO_AMRWB_FIX */",
        "audio_amrwb.c audio->lock in AUDIO_START, fail_aio cleanup, ws_lock init/exit order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"pcm output block config failed\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"Audio Start procedure failed rc=%d\\n\", rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: AUDIO_START sessionid[%d]enable[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio->ac->session,\n"
                "\t\t\t\t\t\taudio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_START: {\n"
                "\t\tmutex_lock(&audio->lock); /* COS17_R9_W4_AUDIO_AMRWB_FIX */\n"
                "\t\tdo {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"pcm output block config failed\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"Audio Start procedure failed rc=%d\\n\", rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: AUDIO_START sessionid[%d]enable[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio->ac->session,\n"
                "\t\t\t\t\t\taudio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\tcase AUDIO_START: {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"%s: pcm output block config failed rc=%d\\n\",\n"
                "\t\t\t\t\t__func__, rc);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"%s: Audio Start procedure failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: AUDIO_START sessionid[%d]enable[%d]\\n\", __func__,\n"
                "\t\t\t\taudio->ac->session,\n"
                "\t\t\t\taudio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_START: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tdo {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"%s: pcm output block config failed rc=%d\\n\",\n"
                "\t\t\t\t\t__func__, rc);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"%s: Audio Start procedure failed rc=%d\\n\",\n"
                "\t\t\t\t__func__, rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: AUDIO_START sessionid[%d]enable[%d]\\n\", __func__,\n"
                "\t\t\t\taudio->ac->session,\n"
                "\t\t\t\taudio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_AMRWB);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_AMRWB);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_AMRWB);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_AMRWB);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_amrwb_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_amrwb_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_amrwb_misc.this_device, true);\n"
                "\taudio_amrwb_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_amrwb_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_amrwb_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_amrwb_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_amrwb_misc);\n"
                "}\n",
                "int __init audio_amrwb_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_amrwb_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_amrwb_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_amrwb_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_amrwb_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_amrwb_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_amrwb_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_amrwb_misc);\n"
                "\tmutex_destroy(&audio_amrwb_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 26. techpack/audio/dsp/codecs/audio_amrwbplus.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_amrwbplus.c",
        "/* COS17_R9_W4_AUDIO_AMRWBPLUS_FIX */",
        "audio_amrwbplus.c zero-init q6_amrwbplus_cfg, audio->lock in start/cfg, fail_aio cleanup, ws_lock order",
        [
            (
                "\tswitch (cmd) {\n"
                "\tcase AUDIO_START:\n"
                "\t\tpr_err(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\taudio, audio->ac->session);\n",
                "\tswitch (cmd) {\n"
                "\tcase AUDIO_START:\n"
                "\t\tmutex_lock(&audio->lock); /* COS17_R9_W4_AUDIO_AMRWBPLUS_FIX */\n"
                "\t\tdo {\n"
                "\t\tmemset(&q6_amrwbplus_cfg, 0, sizeof(q6_amrwbplus_cfg));\n"
                "\t\tpr_err(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\taudio, audio->ac->session);\n",
            ),
            (
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\n"
                "\t\tbreak;\n"
                "\tdefault:\n",
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\tdefault:\n",
            ),
            (
                "\tcase AUDIO_GET_AMRWBPLUS_CONFIG_V2: {\n"
                "\t\tif ((audio) && (arg) && (audio->codec_cfg)) {\n"
                "\t\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\t\tsizeof(struct msm_audio_amrwbplus_config_v2))) {\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_AMRWBPLUS_CONFIG_V2 failed\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tpr_err(\"%s: wb+ config v2 invalid parameters\\n\"\n"
                "\t\t\t\t\t, __func__);\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_AMRWBPLUS_CONFIG_V2: {\n"
                "\t\tif ((audio) && (arg) && (audio->codec_cfg)) {\n"
                "\t\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\t\tsizeof(struct msm_audio_amrwbplus_config_v2))) {\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tpr_err(\"%s: copy_from_user for AUDIO_SET_AMRWBPLUS_CONFIG_V2 failed\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tpr_err(\"%s: wb+ config invalid parameters\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_GET_AMRWBPLUS_CONFIG_V2: {\n"
                "\t\tif ((audio) && (arg) && (audio->codec_cfg)) {\n"
                "\t\t\tmutex_lock(&audio->lock);\n"
                "\t\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\t\tsizeof(struct msm_audio_amrwbplus_config_v2))) {\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_AMRWBPLUS_CONFIG_V2 failed\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t}\n"
                "\t\t\tmutex_unlock(&audio->lock);\n"
                "\t\t} else {\n"
                "\t\t\tpr_err(\"%s: wb+ config v2 invalid parameters\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_AMRWBPLUS_CONFIG_V2: {\n"
                "\t\tif ((audio) && (arg) && (audio->codec_cfg)) {\n"
                "\t\t\tmutex_lock(&audio->lock);\n"
                "\t\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\t\tsizeof(struct msm_audio_amrwbplus_config_v2))) {\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tpr_err(\"%s: copy_from_user for AUDIO_SET_AMRWBPLUS_CONFIG_V2 failed\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t}\n"
                "\t\t\tmutex_unlock(&audio->lock);\n"
                "\t\t} else {\n"
                "\t\t\tpr_err(\"%s: wb+ config invalid parameters\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t\t\tmemset(&amrwbplus_config_32, 0,\n"
                "\t\t\t\t\tsizeof(amrwbplus_config_32));\n"
                "\n"
                "\t\t\tamrwbplus_config =\n",
                "\t\t\tmemset(&amrwbplus_config_32, 0,\n"
                "\t\t\t\t\tsizeof(amrwbplus_config_32));\n"
                "\t\t\tmutex_lock(&audio->lock);\n"
                "\t\t\tamrwbplus_config =\n",
            ),
            (
                "\t\t\tamrwbplus_config_32.amr_lsf_idx =\n"
                "\t\t\t\t\tamrwbplus_config->amr_lsf_idx;\n"
                "\n"
                "\t\t\tif (copy_to_user((void *)arg, &amrwbplus_config_32,\n",
                "\t\t\tamrwbplus_config_32.amr_lsf_idx =\n"
                "\t\t\t\t\tamrwbplus_config->amr_lsf_idx;\n"
                "\t\t\tmutex_unlock(&audio->lock);\n"
                "\n"
                "\t\t\tif (copy_to_user((void *)arg, &amrwbplus_config_32,\n",
            ),
            (
                "\t\t\tamrwbplus_config =\n"
                "\t\t\t (struct msm_audio_amrwbplus_config_v2 *)\n"
                "\t\t\t\t\t\taudio->codec_cfg;\n",
                "\t\t\tmutex_lock(&audio->lock);\n"
                "\t\t\tamrwbplus_config =\n"
                "\t\t\t (struct msm_audio_amrwbplus_config_v2 *)\n"
                "\t\t\t\t\t\taudio->codec_cfg;\n",
            ),
            (
                "\t\t\tamrwbplus_config->amr_lsf_idx =\n"
                "\t\t\t\t\tamrwbplus_config_32.amr_lsf_idx;\n"
                "\t\t} else {\n",
                "\t\t\tamrwbplus_config->amr_lsf_idx =\n"
                "\t\t\t\t\tamrwbplus_config_32.amr_lsf_idx;\n"
                "\t\t\tmutex_unlock(&audio->lock);\n"
                "\t\t} else {\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\tFORMAT_AMR_WB_PLUS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"amrwbplus NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_AMR_WB_PLUS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"wb+ T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"audio_amrwbplus Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\tFORMAT_AMR_WB_PLUS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"amrwbplus NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_AMR_WB_PLUS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"wb+ T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"audio_amrwbplus Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_amrwbplus_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_amrwbplus_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_amrwbplus_misc.this_device, true);\n"
                "\taudio_amrwbplus_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_amrwbplus_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_amrwbplus_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_amrwbplus_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_amrwbplus_misc);\n"
                "}\n",
                "int __init audio_amrwbplus_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_amrwbplus_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_amrwbplus_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_amrwbplus_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_amrwbplus_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_amrwbplus_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_amrwbplus_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_amrwbplus_misc);\n"
                "\tmutex_destroy(&audio_amrwbplus_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 27. techpack/audio/dsp/codecs/audio_ape.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_ape.c",
        "/* COS17_R9_W4_AUDIO_APE_FIX */",
        "audio_ape.c zero-init ape_cfg, audio->lock in start/cfg, default -EINVAL, fail_aio cleanup, ws_lock order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_ape_cfg ape_cfg;\n"
                "\t\tstruct msm_audio_ape_config *ape_config;\n"
                "\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n",
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_ape_cfg ape_cfg; /* COS17_R9_W4_AUDIO_APE_FIX */\n"
                "\t\tstruct msm_audio_ape_config *ape_config;\n"
                "\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tdo {\n"
                "\t\tmemset(&ape_cfg, 0, sizeof(ape_cfg));\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n",
            ),
            (
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_err(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\tbreak;\n",
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_err(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tbreak;\n",
            ),
            (
                "\tcase AUDIO_GET_APE_CONFIG: {\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_ape_config))) {\n"
                "\t\t\tpr_err(\"%s:copy_to_user for AUDIO_GET_APE_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_APE_CONFIG: {\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_ape_config))) {\n"
                "\t\t\tpr_err(\"%s:copy_from_user for AUDIO_SET_APE_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_GET_APE_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_ape_config))) {\n"
                "\t\t\tpr_err(\"%s:copy_to_user for AUDIO_GET_APE_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_APE_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_ape_config))) {\n"
                "\t\t\tpr_err(\"%s:copy_from_user for AUDIO_SET_APE_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t\tmemset(&ape_config_32, 0, sizeof(ape_config_32));\n"
                "\n"
                "\t\tape_config = (struct msm_audio_ape_config *)audio->codec_cfg;\n",
                "\t\tmemset(&ape_config_32, 0, sizeof(ape_config_32));\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tape_config = (struct msm_audio_ape_config *)audio->codec_cfg;\n",
            ),
            (
                "\t\tape_config_32.seekTablePresent = ape_config->seekTablePresent;\n"
                "\n"
                "\t\tif (copy_to_user((void *)arg, &ape_config_32,\n",
                "\t\tape_config_32.seekTablePresent = ape_config->seekTablePresent;\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\n"
                "\t\tif (copy_to_user((void *)arg, &ape_config_32,\n",
            ),
            (
                "\t\tape_config = (struct msm_audio_ape_config *)audio->codec_cfg;\n"
                "\t\tape_config->compatibleVersion = ape_config_32.compatibleVersion;\n",
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tape_config = (struct msm_audio_ape_config *)audio->codec_cfg;\n"
                "\t\tape_config->compatibleVersion = ape_config_32.compatibleVersion;\n",
            ),
            (
                "\t\tape_config->seekTablePresent = ape_config_32.seekTablePresent;\n"
                "\n"
                "\t\tbreak;\n",
                "\t\tape_config->seekTablePresent = ape_config_32.seekTablePresent;\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\n"
                "\t\tbreak;\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_APE);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open APE decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_APE);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_APE);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open APE decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_APE);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_ape_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_ape_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_ape_misc.this_device, true);\n"
                "\taudio_ape_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_ape_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_ape_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_ape_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_ape_misc);\n"
                "}\n",
                "int __init audio_ape_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_ape_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_ape_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_ape_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_ape_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_ape_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_ape_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_ape_misc);\n"
                "\tmutex_destroy(&audio_ape_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 28. techpack/audio/dsp/codecs/audio_evrc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_evrc.c",
        "/* COS17_R9_W4_AUDIO_EVRC_FIX */",
        "audio_evrc.c audio->lock in AUDIO_START, fail_aio cleanup, ws_lock init/exit order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"pcm output block config failed\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"Audio Start procedure failed rc=%d\\n\", rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: AUDIO_START sessionid[%d]enable[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio->ac->session,\n"
                "\t\t\t\t\t\taudio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_START: {\n"
                "\t\tmutex_lock(&audio->lock); /* COS17_R9_W4_AUDIO_EVRC_FIX */\n"
                "\t\tdo {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"pcm output block config failed\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"Audio Start procedure failed rc=%d\\n\", rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: AUDIO_START sessionid[%d]enable[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio->ac->session,\n"
                "\t\t\t\t\t\taudio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_EVRC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_EVRC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_EVRC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_EVRC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_evrc_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_evrc_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_evrc_misc.this_device, true);\n"
                "\taudio_evrc_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_evrc_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_evrc_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_evrc_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_evrc_misc);\n"
                "}\n",
                "int __init audio_evrc_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_evrc_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_evrc_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_evrc_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_evrc_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_evrc_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_evrc_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_evrc_misc);\n"
                "\tmutex_destroy(&audio_evrc_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 29. techpack/audio/dsp/codecs/audio_g711alaw.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_g711alaw.c",
        "/* COS17_R9_W4_AUDIO_G711ALAW_FIX */",
        "audio_g711alaw.c audio->lock in start/cfg, default -EINVAL, fail_aio cleanup, ws_lock init/exit order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_g711_dec_cfg g711_dec_cfg;\n"
                "\t\tstruct msm_audio_g711_dec_config *g711_dec_config;\n"
                "\t\tu8 channel_mapping[PCM_FORMAT_MAX_NUM_CHANNEL];\n"
                "\n"
                "\t\tmemset(channel_mapping, 0, PCM_FORMAT_MAX_NUM_CHANNEL);\n",
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_g711_dec_cfg g711_dec_cfg; /* COS17_R9_W4_AUDIO_G711ALAW_FIX */\n"
                "\t\tstruct msm_audio_g711_dec_config *g711_dec_config;\n"
                "\t\tu8 channel_mapping[PCM_FORMAT_MAX_NUM_CHANNEL];\n"
                "\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tdo {\n"
                "\t\tmemset(channel_mapping, 0, PCM_FORMAT_MAX_NUM_CHANNEL);\n",
            ),
            (
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_debug(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\tbreak;\n",
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_debug(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tbreak;\n",
            ),
            (
                "\tcase AUDIO_GET_G711_DEC_CONFIG: {\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_g711_dec_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_G711_DEC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_G711_DEC_CONFIG: {\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_g711_dec_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_from_user for AUDIO_SET_G711_DEC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_GET_G711_DEC_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_g711_dec_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_G711_DEC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_G711_DEC_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_g711_dec_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_from_user for AUDIO_SET_G711_DEC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t\tmemset(&g711_dec_config_32, 0, sizeof(g711_dec_config_32));\n"
                "\n"
                "\t\tg711_dec_config =\n"
                "\t\t\t(struct msm_audio_g711_dec_config *)audio->codec_cfg;\n"
                "\t\tg711_dec_config_32.sample_rate = g711_dec_config->sample_rate;\n",
                "\t\tmemset(&g711_dec_config_32, 0, sizeof(g711_dec_config_32));\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tg711_dec_config =\n"
                "\t\t\t(struct msm_audio_g711_dec_config *)audio->codec_cfg;\n"
                "\t\tg711_dec_config_32.sample_rate = g711_dec_config->sample_rate;\n"
                "\t\tmutex_unlock(&audio->lock);\n",
            ),
            (
                "\t\tg711_dec_config =\n"
                "\t\t\t(struct msm_audio_g711_dec_config *)audio->codec_cfg;\n"
                "\t\tg711_dec_config->sample_rate = g711_dec_config_32.sample_rate;\n"
                "\n"
                "\t\tbreak;\n",
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tg711_dec_config =\n"
                "\t\t\t(struct msm_audio_g711_dec_config *)audio->codec_cfg;\n"
                "\t\tg711_dec_config->sample_rate = g711_dec_config_32.sample_rate;\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\n"
                "\t\tbreak;\n",
            ),
            (
                "\t/* open in T/NT mode */ /*foramt:G711_ALAW*/\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_G711_ALAW_FS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s: NT mode Open failed rc=%d\\n\", __func__, rc);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open G711 decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_G711_ALAW_FS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s: T mode Open failed rc=%d\\n\", __func__, rc);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"%s: %d mode is not supported mode\\n\",\n"
                "\t\t\t\t__func__, file->f_mode);\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */ /*foramt:G711_ALAW*/\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_G711_ALAW_FS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s: NT mode Open failed rc=%d\\n\", __func__, rc);\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open G711 decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_G711_ALAW_FS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s: T mode Open failed rc=%d\\n\", __func__, rc);\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"%s: %d mode is not supported mode\\n\",\n"
                "\t\t\t\t__func__, file->f_mode);\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_g711alaw_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_g711alaw_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_g711alaw_misc.this_device, true);\n"
                "\taudio_g711_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_g711_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_g711alaw_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_g711_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_g711alaw_misc);\n"
                "}\n",
                "int __init audio_g711alaw_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_g711_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_g711_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_g711alaw_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_g711alaw_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_g711_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_g711alaw_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_g711alaw_misc);\n"
                "\tmutex_destroy(&audio_g711_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 30. techpack/audio/dsp/codecs/audio_g711mlaw.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_g711mlaw.c",
        "/* COS17_R9_W4_AUDIO_G711MLAW_FIX */",
        "audio_g711mlaw.c audio->lock in start/cfg, default -EINVAL, fail_aio cleanup, ws_lock init/exit order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_g711_dec_cfg g711_dec_cfg;\n"
                "\t\tstruct msm_audio_g711_dec_config *g711_dec_config;\n"
                "\t\tu8 channel_mapping[PCM_FORMAT_MAX_NUM_CHANNEL];\n"
                "\n"
                "\t\tmemset(channel_mapping, 0, PCM_FORMAT_MAX_NUM_CHANNEL);\n",
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_g711_dec_cfg g711_dec_cfg; /* COS17_R9_W4_AUDIO_G711MLAW_FIX */\n"
                "\t\tstruct msm_audio_g711_dec_config *g711_dec_config;\n"
                "\t\tu8 channel_mapping[PCM_FORMAT_MAX_NUM_CHANNEL];\n"
                "\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tdo {\n"
                "\t\tmemset(channel_mapping, 0, PCM_FORMAT_MAX_NUM_CHANNEL);\n",
            ),
            (
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_debug(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\tbreak;\n",
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_debug(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tbreak;\n",
            ),
            (
                "\tcase AUDIO_GET_G711_DEC_CONFIG: {\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_g711_dec_config))) {\n"
                "\t\t\tpr_err(\"%s: AUDIO_GET_G711_DEC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_G711_DEC_CONFIG: {\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_g711_dec_config))) {\n"
                "\t\t\tpr_err(\"%s: AUDIO_SET_G711_DEC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_GET_G711_DEC_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_g711_dec_config))) {\n"
                "\t\t\tpr_err(\"%s: AUDIO_GET_G711_DEC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_G711_DEC_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_g711_dec_config))) {\n"
                "\t\t\tpr_err(\"%s: AUDIO_SET_G711_DEC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t\tmemset(&g711_dec_config_32, 0, sizeof(g711_dec_config_32));\n"
                "\n"
                "\t\tg711_dec_config =\n"
                "\t\t\t(struct msm_audio_g711_dec_config *)audio->codec_cfg;\n"
                "\t\tg711_dec_config_32.sample_rate = g711_dec_config->sample_rate;\n",
                "\t\tmemset(&g711_dec_config_32, 0, sizeof(g711_dec_config_32));\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tg711_dec_config =\n"
                "\t\t\t(struct msm_audio_g711_dec_config *)audio->codec_cfg;\n"
                "\t\tg711_dec_config_32.sample_rate = g711_dec_config->sample_rate;\n"
                "\t\tmutex_unlock(&audio->lock);\n",
            ),
            (
                "\t\tg711_dec_config =\n"
                "\t\t\t(struct msm_audio_g711_dec_config *)audio->codec_cfg;\n"
                "\t\tg711_dec_config->sample_rate = g711_dec_config_32.sample_rate;\n"
                "\n"
                "\t\tbreak;\n",
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tg711_dec_config =\n"
                "\t\t\t(struct msm_audio_g711_dec_config *)audio->codec_cfg;\n"
                "\t\tg711_dec_config->sample_rate = g711_dec_config_32.sample_rate;\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\n"
                "\t\tbreak;\n",
            ),
            (
                "\t/* open in T/NT mode */ /*foramt:G711_ALAW*/\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_G711_MLAW_FS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s: NT mode Open failed rc=%d\\n\", __func__, rc);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open G711 decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_G711_MLAW_FS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s: T mode Open failed rc=%d\\n\", __func__, rc);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"%s: %d mode is not supported\\n\", __func__,\n"
                "\t\t\t\t\tfile->f_mode);\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */ /*foramt:G711_ALAW*/\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_G711_MLAW_FS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s: NT mode Open failed rc=%d\\n\", __func__, rc);\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open G711 decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_G711_MLAW_FS);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"%s: T mode Open failed rc=%d\\n\", __func__, rc);\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"%s: %d mode is not supported\\n\", __func__,\n"
                "\t\t\t\t\tfile->f_mode);\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_g711mlaw_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_g711mlaw_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_g711mlaw_misc.this_device, true);\n"
                "\taudio_g711_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_g711_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_g711mlaw_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_g711_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_g711mlaw_misc);\n"
                "}\n",
                "int __init audio_g711mlaw_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_g711_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_g711_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_g711mlaw_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_g711mlaw_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_g711_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_g711mlaw_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_g711mlaw_misc);\n"
                "\tmutex_destroy(&audio_g711_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 31. techpack/audio/dsp/codecs/audio_mp3.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_mp3.c",
        "/* COS17_R9_W4_AUDIO_MP3_FIX */",
        "audio_mp3.c audio->lock in AUDIO_START, fail_aio cleanup, ws_lock init/exit order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"pcm output block config failed\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\trc = enable_volume_ramp(audio);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"%s: Failed to enable volume ramp\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t}\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"Audio Start procedure failed rc=%d\\n\", rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_info(\"%s: AUDIO_START sessionid[%d]enable[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio->ac->session,\n"
                "\t\t\t\t\t\taudio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_START: {\n"
                "\t\tmutex_lock(&audio->lock); /* COS17_R9_W4_AUDIO_MP3_FIX */\n"
                "\t\tdo {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"pcm output block config failed\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\trc = enable_volume_ramp(audio);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"%s: Failed to enable volume ramp\\n\",\n"
                "\t\t\t\t\t__func__);\n"
                "\t\t\t}\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"Audio Start procedure failed rc=%d\\n\", rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_info(\"%s: AUDIO_START sessionid[%d]enable[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio->ac->session,\n"
                "\t\t\t\t\t\taudio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_MP3);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open MP3 decoder, expected frames is always 1\n"
                "\t\t * audio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\t */\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_MP3);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_MP3);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open MP3 decoder, expected frames is always 1\n"
                "\t\t * audio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\t */\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_MP3);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_mp3_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_mp3_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_mp3_misc.this_device, true);\n"
                "\taudio_mp3_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_mp3_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_mp3_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_mp3_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_mp3_misc);\n"
                "}\n",
                "int __init audio_mp3_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_mp3_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_mp3_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_mp3_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_mp3_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_mp3_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_mp3_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_mp3_misc);\n"
                "\tmutex_destroy(&audio_mp3_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 32. techpack/audio/dsp/codecs/audio_multi_aac.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_multi_aac.c",
        "/* COS17_R9_W4_AUDIO_MULTI_AAC_FIX */",
        "audio_multi_aac.c zero-init aac_cfg, audio->lock in start/cfg, fail_aio cleanup, ws_lock init/exit order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_aac_cfg aac_cfg;\n"
                "\t\tstruct msm_audio_aac_config *aac_config;\n"
                "\t\tuint32_t sbr_ps = 0x00;\n"
                "\n"
                "\t\taac_config = (struct msm_audio_aac_config *)audio->codec_cfg;\n",
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_aac_cfg aac_cfg; /* COS17_R9_W4_AUDIO_MULTI_AAC_FIX */\n"
                "\t\tstruct msm_audio_aac_config *aac_config;\n"
                "\t\tuint32_t sbr_ps = 0x00;\n"
                "\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tdo {\n"
                "\t\tmemset(&aac_cfg, 0, sizeof(aac_cfg));\n"
                "\t\taac_config = (struct msm_audio_aac_config *)audio->codec_cfg;\n",
            ),
            (
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_AAC_CONFIG: {\n"
                "\t\tstruct msm_audio_aac_config *aac_config;\n"
                "\t\tuint16_t sce_left = 1, sce_right = 2;\n"
                "\n"
                "\t\tif (arg == NULL) {\n"
                "\t\t\tpr_err(\"%s: NULL config pointer\\n\", __func__);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tmemcpy(audio->codec_cfg, arg,\n"
                "\t\t\t\tsizeof(struct msm_audio_aac_config));\n",
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_AAC_CONFIG: {\n"
                "\t\tstruct msm_audio_aac_config *aac_config;\n"
                "\t\tuint16_t sce_left = 1, sce_right = 2;\n"
                "\n"
                "\t\tif (arg == NULL) {\n"
                "\t\t\tpr_err(\"%s: NULL config pointer\\n\", __func__);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tmemcpy(audio->codec_cfg, arg,\n"
                "\t\t\t\tsizeof(struct msm_audio_aac_config));\n",
            ),
            (
                "\t\t\tif (rc < 0)\n"
                "\t\t\t\tpr_err(\"%s: asm cmd dualmono failed rc=%d\\n\",\n"
                "\t\t\t\t\t\t\t __func__, rc);\n"
                "\t\t}\t\t\tbreak;\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\t\t\tif (rc < 0)\n"
                "\t\t\t\tpr_err(\"%s: asm cmd dualmono failed rc=%d\\n\",\n"
                "\t\t\t\t\t\t\t __func__, rc);\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\tcase AUDIO_GET_AAC_CONFIG: {\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_aac_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_AAC_CONFIG failed\\n\"\n"
                "\t\t\t\t, __func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_GET_AAC_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_aac_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_AAC_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t\tmemset(&aac_config_32, 0, sizeof(aac_config_32));\n"
                "\n"
                "\t\taac_config = (struct msm_audio_aac_config *)audio->codec_cfg;\n",
                "\t\tmemset(&aac_config_32, 0, sizeof(aac_config_32));\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\taac_config = (struct msm_audio_aac_config *)audio->codec_cfg;\n",
            ),
            (
                "\t\taac_config_32.sample_rate = aac_config->sample_rate;\n"
                "\n"
                "\t\tif (copy_to_user((void *)arg, &aac_config_32,\n",
                "\t\taac_config_32.sample_rate = aac_config->sample_rate;\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\n"
                "\t\tif (copy_to_user((void *)arg, &aac_config_32,\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_MPEG4_MULTI_AAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open AAC decoder, expected frames is always 1\n"
                "\t\t * audio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\t */\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_MPEG4_MULTI_AAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_MPEG4_MULTI_AAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open AAC decoder, expected frames is always 1\n"
                "\t\t * audio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\t */\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_MPEG4_MULTI_AAC);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_multiaac_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_multiaac_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_multiaac_misc.this_device, true);\n"
                "\taudio_multiaac_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_multiaac_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_multiaac_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_multiaac_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_multiaac_misc);\n"
                "}\n",
                "int __init audio_multiaac_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_multiaac_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_multiaac_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_multiaac_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_multiaac_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_multiaac_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_multiaac_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_multiaac_misc);\n"
                "\tmutex_destroy(&audio_multiaac_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 33. techpack/audio/dsp/codecs/audio_qcelp.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_qcelp.c",
        "/* COS17_R9_W4_AUDIO_QCELP_FIX */",
        "audio_qcelp.c audio->lock in AUDIO_START, fail_aio cleanup, ws_lock init/exit order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"pcm output block config failed\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"Audio Start procedure failed rc=%d\\n\", rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: AUDIO_START sessionid[%d]enable[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio->ac->session,\n"
                "\t\t\t\t\t\taudio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_START: {\n"
                "\t\tmutex_lock(&audio->lock); /* COS17_R9_W4_AUDIO_QCELP_FIX */\n"
                "\t\tdo {\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n"
                "\t\tif (audio->feedback == NON_TUNNEL_MODE) {\n"
                "\t\t\t/* Configure PCM output block */\n"
                "\t\t\trc = q6asm_enc_cfg_blk_pcm(audio->ac,\n"
                "\t\t\t\t\taudio->pcm_cfg.sample_rate,\n"
                "\t\t\t\t\taudio->pcm_cfg.channel_count);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tpr_err(\"pcm output block config failed\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\trc = audio_aio_enable(audio);\n"
                "\t\taudio->eos_rsp = 0;\n"
                "\t\taudio->eos_flag = 0;\n"
                "\t\tif (!rc) {\n"
                "\t\t\taudio->enabled = 1;\n"
                "\t\t} else {\n"
                "\t\t\taudio->enabled = 0;\n"
                "\t\t\tpr_err(\"Audio Start procedure failed rc=%d\\n\", rc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpr_debug(\"%s: AUDIO_START sessionid[%d]enable[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio->ac->session,\n"
                "\t\t\t\t\t\taudio->enabled);\n"
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_V13K);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_V13K);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_V13K);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_V13K);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int audio_qcelp_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_qcelp_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_qcelp_misc.this_device, true);\n"
                "\taudio_qcelp_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_qcelp_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_qcelp_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_qcelp_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_qcelp_misc);\n"
                "}\n",
                "int audio_qcelp_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_qcelp_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_qcelp_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_qcelp_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_qcelp_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_qcelp_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_qcelp_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_qcelp_misc);\n"
                "\tmutex_destroy(&audio_qcelp_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 34. techpack/audio/dsp/codecs/audio_wma.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_wma.c",
        "/* COS17_R9_W4_AUDIO_WMA_FIX */",
        "audio_wma.c zero-init wma_cfg (22B uninit stack), audio->lock in start/cfg, default -EINVAL, fail_aio cleanup, ws_lock order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_wma_cfg wma_cfg;\n"
                "\t\tstruct msm_audio_wma_config_v2 *wma_config;\n"
                "\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n",
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_wma_cfg wma_cfg; /* COS17_R9_W4_AUDIO_WMA_FIX */\n"
                "\t\tstruct msm_audio_wma_config_v2 *wma_config;\n"
                "\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tdo {\n"
                "\t\tmemset(&wma_cfg, 0, sizeof(wma_cfg));\n"
                "\t\tpr_debug(\"%s[%pK]: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio, audio->ac->session);\n",
            ),
            (
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_err(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\tbreak;\n",
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n"
                "\t\tpr_err(\"%s: Unknown ioctl cmd = %d\", __func__, cmd);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tbreak;\n",
            ),
            (
                "\tcase AUDIO_GET_WMA_CONFIG_V2: {\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_wma_config_v2))) {\n"
                "\t\t\tpr_err(\"%s:copy_to_user for AUDIO_SET_WMA_CONFIG_V2 failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_WMA_CONFIG_V2: {\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_wma_config_v2))) {\n"
                "\t\t\tpr_err(\"%s:copy_from_user for AUDIO_SET_WMA_CONFIG_V2 failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_GET_WMA_CONFIG_V2: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\tsizeof(struct msm_audio_wma_config_v2))) {\n"
                "\t\t\tpr_err(\"%s:copy_to_user for AUDIO_SET_WMA_CONFIG_V2 failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_WMA_CONFIG_V2: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_wma_config_v2))) {\n"
                "\t\t\tpr_err(\"%s:copy_from_user for AUDIO_SET_WMA_CONFIG_V2 failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t\tmemset(&wma_config_32, 0, sizeof(wma_config_32));\n"
                "\n"
                "\t\twma_config = (struct msm_audio_wma_config_v2 *)audio->codec_cfg;\n",
                "\t\tmemset(&wma_config_32, 0, sizeof(wma_config_32));\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\twma_config = (struct msm_audio_wma_config_v2 *)audio->codec_cfg;\n",
            ),
            (
                "\t\twma_config_32.encodeopt = wma_config->encodeopt;\n"
                "\t\tif (copy_to_user((void *)arg, &wma_config_32,\n",
                "\t\twma_config_32.encodeopt = wma_config->encodeopt;\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tif (copy_to_user((void *)arg, &wma_config_32,\n",
            ),
            (
                "\t\twma_config = (struct msm_audio_wma_config_v2 *)audio->codec_cfg;\n"
                "\t\twma_config->format_tag = wma_config_32.format_tag;\n",
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\twma_config = (struct msm_audio_wma_config_v2 *)audio->codec_cfg;\n"
                "\t\twma_config->format_tag = wma_config_32.format_tag;\n",
            ),
            (
                "\t\twma_config->encodeopt = wma_config_32.encodeopt;\n"
                "\t\tbreak;\n",
                "\t\twma_config->encodeopt = wma_config_32.encodeopt;\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_WMA_V9);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open WMA decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_WMA_V9);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_WMA_V9);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open WMA decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_WMA_V9);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_wma_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_wma_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_wma_misc.this_device, true);\n"
                "\taudio_wma_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_wma_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_wma_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_wma_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_wma_misc);\n"
                "}\n",
                "int __init audio_wma_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_wma_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_wma_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_wma_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_wma_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_wma_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_wma_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_wma_misc);\n"
                "\tmutex_destroy(&audio_wma_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 35. techpack/audio/dsp/codecs/audio_wmapro.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_wmapro.c",
        "/* COS17_R9_W4_AUDIO_WMAPRO_FIX */",
        "audio_wmapro.c zero-init wmapro_cfg (16B uninit stack), audio->lock in start/cfg, fail_aio cleanup, ws_lock order",
        [
            (
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_wmapro_cfg wmapro_cfg;\n"
                "\t\tstruct msm_audio_wmapro_config *wmapro_config;\n"
                "\n"
                "\t\tpr_debug(\"%s: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio->ac->session);\n",
                "\tcase AUDIO_START: {\n"
                "\t\tstruct asm_wmapro_cfg wmapro_cfg; /* COS17_R9_W4_AUDIO_WMAPRO_FIX */\n"
                "\t\tstruct msm_audio_wmapro_config *wmapro_config;\n"
                "\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tdo {\n"
                "\t\tmemset(&wmapro_cfg, 0, sizeof(wmapro_cfg));\n"
                "\t\tpr_debug(\"%s: AUDIO_START session_id[%d]\\n\", __func__,\n"
                "\t\t\t\t\t\taudio->ac->session);\n",
            ),
            (
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n",
                "\t\tif (audio->stopped == 1)\n"
                "\t\t\taudio->stopped = 0;\n"
                "\t\t} while (0);\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tdefault:\n",
            ),
            (
                "\tcase AUDIO_GET_WMAPRO_CONFIG: {\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\t sizeof(struct msm_audio_wmapro_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_WMAPRO_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_WMAPRO_CONFIG: {\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_wmapro_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_from_user for AUDIO_SET_WMAPRO_CONFIG_V2 failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase AUDIO_GET_WMAPRO_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_to_user((void *)arg, audio->codec_cfg,\n"
                "\t\t\t sizeof(struct msm_audio_wmapro_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_to_user for AUDIO_GET_WMAPRO_CONFIG failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tcase AUDIO_SET_WMAPRO_CONFIG: {\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\tif (copy_from_user(audio->codec_cfg, (void *)arg,\n"
                "\t\t\tsizeof(struct msm_audio_wmapro_config))) {\n"
                "\t\t\tpr_err(\"%s: copy_from_user for AUDIO_SET_WMAPRO_CONFIG_V2 failed\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\t\tmemset(&wmapro_config_32, 0, sizeof(wmapro_config_32));\n"
                "\n"
                "\t\twmapro_config =\n",
                "\t\tmemset(&wmapro_config_32, 0, sizeof(wmapro_config_32));\n"
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\twmapro_config =\n",
            ),
            (
                "\t\twmapro_config_32.advancedencodeopt2 =\n"
                "\t\t\t\t\twmapro_config->advancedencodeopt2;\n"
                "\n"
                "\t\tif (copy_to_user((void *)arg, &wmapro_config_32,\n",
                "\t\twmapro_config_32.advancedencodeopt2 =\n"
                "\t\t\t\t\twmapro_config->advancedencodeopt2;\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\n"
                "\t\tif (copy_to_user((void *)arg, &wmapro_config_32,\n",
            ),
            (
                "\t\twmapro_config =\n"
                "\t\t\t(struct msm_audio_wmapro_config *)audio->codec_cfg;\n"
                "\t\twmapro_config->armdatareqthr = wmapro_config_32.armdatareqthr;\n",
                "\t\tmutex_lock(&audio->lock);\n"
                "\t\twmapro_config =\n"
                "\t\t\t(struct msm_audio_wmapro_config *)audio->codec_cfg;\n"
                "\t\twmapro_config->armdatareqthr = wmapro_config_32.armdatareqthr;\n",
            ),
            (
                "\t\twmapro_config->advancedencodeopt2 =\n"
                "\t\t\t\t\twmapro_config_32.advancedencodeopt2;\n"
                "\t\tbreak;\n",
                "\t\twmapro_config->advancedencodeopt2 =\n"
                "\t\t\t\t\twmapro_config_32.advancedencodeopt2;\n"
                "\t\tmutex_unlock(&audio->lock);\n"
                "\t\tbreak;\n",
            ),
            (
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_WMA_V10PRO);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open WMA decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_WMA_V10PRO);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\t/* open in T/NT mode */\n"
                "\tif ((file->f_mode & FMODE_WRITE) && (file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_read_write(audio->ac, FORMAT_LINEAR_PCM,\n"
                "\t\t\t\t\t   FORMAT_WMA_V10PRO);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"NT mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = NON_TUNNEL_MODE;\n"
                "\t\t/* open WMA decoder, expected frames is always 1*/\n"
                "\t\taudio->buf_cfg.frames_per_buf = 0x01;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x01;\n"
                "\t} else if ((file->f_mode & FMODE_WRITE) &&\n"
                "\t\t\t!(file->f_mode & FMODE_READ)) {\n"
                "\t\trc = q6asm_open_write(audio->ac, FORMAT_WMA_V10PRO);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"T mode Open failed rc=%d\\n\", rc);\n"
                "\t\t\trc = -ENODEV;\n"
                "\t\t\tgoto fail_aio;\n"
                "\t\t}\n"
                "\t\taudio->feedback = TUNNEL_MODE;\n"
                "\t\taudio->buf_cfg.meta_info_enable = 0x00;\n"
                "\t} else {\n"
                "\t\tpr_err(\"Not supported mode\\n\");\n"
                "\t\trc = -EACCES;\n"
                "\t\tgoto fail_aio;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
                _AIO_FAIL_CLEANUP +
                "\tq6asm_audio_client_free(audio->ac);\n"
                "\tkfree(audio->codec_cfg);\n"
                "\tkfree(audio);\n"
                "\treturn rc;\n",
            ),
            (
                "int __init audio_wmapro_init(void)\n"
                "{\n"
                "\tint ret = misc_register(&audio_wmapro_misc);\n"
                "\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_wmapro_misc.this_device, true);\n"
                "\taudio_wmapro_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_wmapro_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_wmapro_exit(void)\n"
                "{\n"
                "\tmutex_destroy(&audio_wmapro_ws_mgr.ws_lock);\n"
                "\tmisc_deregister(&audio_wmapro_misc);\n"
                "}\n",
                "int __init audio_wmapro_init(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\taudio_wmapro_ws_mgr.ref_cnt = 0;\n"
                "\tmutex_init(&audio_wmapro_ws_mgr.ws_lock);\n"
                "\tret = misc_register(&audio_wmapro_misc);\n"
                "\tif (ret == 0)\n"
                "\t\tdevice_init_wakeup(audio_wmapro_misc.this_device, true);\n"
                "\telse\n"
                "\t\tmutex_destroy(&audio_wmapro_ws_mgr.ws_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void audio_wmapro_exit(void)\n"
                "{\n"
                "\tmisc_deregister(&audio_wmapro_misc);\n"
                "\tmutex_destroy(&audio_wmapro_ws_mgr.ws_lock);\n"
                "}\n",
            ),
        ],
    )

    # Declare unregister_volume_listener() for fail_aio cleanup in all 14 AIO decoders
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_utils_aio.h",
        "/* COS17_R9_W4_AUDIO_UTILS_AIO_H_FIX */",
        "audio_utils_aio.h declare unregister_volume_listener for AIO fail_aio cleanup",
        [
            (
                "int enable_volume_ramp(struct q6audio_aio *audio);\n",
                "int enable_volume_ramp(struct q6audio_aio *audio);\n"
                "void unregister_volume_listener(struct q6audio_aio *audio); /* COS17_R9_W4_AUDIO_UTILS_AIO_H_FIX */\n",
            ),
        ],
    )

