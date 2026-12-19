"""Round 8 Wave 4 deep semantic audit fixes: techpack/display/msm/dp/ (all 23 compiled .c files)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 8 Wave 4 DisplayPort driver audit fixes."""
    # =========================================================================
    # 1. techpack/display/msm/dp/dp_altmode.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_altmode.c",
        "/* COS17_R8_W4_DP_ALTMODE_FIX */",
        "dp_altmode.c fix GLINK stack padding leak, payload bounds, ERR_PTR deregister, and NULL guards",
        [
            (
                "\tint rc;\n"
                "\tstruct altmode_pan_ack_msg ack;\n"
                "\n"
                "\tack.cmd_type = ALTMODE_PAN_ACK;\n"
                "\tack.port_index = port_index;\n"
                "\n"
                "\trc = altmode_send_data(amclient, &ack, sizeof(ack));\n",
                "\tint rc; /* COS17_R8_W4_DP_ALTMODE_FIX */\n"
                "\tstruct altmode_pan_ack_msg ack = { 0 };\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(amclient))\n"
                "\t\treturn;\n"
                "\n"
                "\tack.cmd_type = ALTMODE_PAN_ACK;\n"
                "\tack.port_index = port_index;\n"
                "\n"
                "\trc = altmode_send_data(amclient, &ack, sizeof(ack));\n",
            ),
            (
                "\tu8 pin, hpd_state, hpd_irq;\n"
                "\tbool force_multi_func = altmode->dp_altmode.base.force_multi_func;\n"
                "\n"
                "\tport_index = payload[0];\n"
                "\torientation = payload[1];\n"
                "\tdp_data = payload[8];\n",
                "\tu8 pin, hpd_state, hpd_irq;\n"
                "\tbool force_multi_func;\n"
                "\n"
                "\tif (!altmode || !payload || len < 9) {\n"
                "\t\tDP_ERR(\"invalid altmode notify payload len=%zu\\n\", len);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tforce_multi_func = altmode->dp_altmode.base.force_multi_func;\n"
                "\tport_index = payload[0];\n"
                "\torientation = payload[1];\n"
                "\tdp_data = payload[8];\n",
            ),
            (
                "\taltmode->amclient = altmode_register_client(altmode->dev, &cd);\n"
                "\tif (IS_ERR_OR_NULL(altmode->amclient))\n"
                "\t\tDP_ERR(\"failed to register as client: %d\\n\",\n"
                "\t\t\t\tPTR_ERR(altmode->amclient));\n"
                "\telse\n"
                "\t\tDP_DEBUG(\"success\\n\");\n",
                "\taltmode->amclient = altmode_register_client(altmode->dev, &cd);\n"
                "\tif (IS_ERR_OR_NULL(altmode->amclient)) {\n"
                "\t\tDP_ERR(\"failed to register as client: %d\\n\",\n"
                "\t\t\t\tPTR_ERR(altmode->amclient));\n"
                "\t\taltmode->amclient = NULL;\n"
                "\t} else {\n"
                "\t\tDP_DEBUG(\"success\\n\");\n"
                "\t}\n",
            ),
            (
                "\tstruct dp_altmode *dp_altmode;\n"
                "\tstruct dp_altmode_private *altmode;\n"
                "\n"
                "\tdp_altmode = container_of(dp_hpd, struct dp_altmode, base);\n"
                "\taltmode = container_of(dp_altmode, struct dp_altmode_private,\n"
                "\t\t\tdp_altmode);\n"
                "\n"
                "\tdp_altmode->base.hpd_high = hpd;\n"
                "\taltmode->forced_disconnect = !hpd;\n"
                "\taltmode->dp_altmode.base.alt_mode_cfg_done = hpd;\n"
                "\n"
                "\tif (hpd)\n"
                "\t\taltmode->dp_cb->configure(altmode->dev);\n"
                "\telse\n"
                "\t\taltmode->dp_cb->disconnect(altmode->dev);\n",
                "\tstruct dp_altmode *dp_altmode;\n"
                "\tstruct dp_altmode_private *altmode;\n"
                "\n"
                "\tif (!dp_hpd)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdp_altmode = container_of(dp_hpd, struct dp_altmode, base);\n"
                "\taltmode = container_of(dp_altmode, struct dp_altmode_private,\n"
                "\t\t\tdp_altmode);\n"
                "\n"
                "\tdp_altmode->base.hpd_high = hpd;\n"
                "\taltmode->forced_disconnect = !hpd;\n"
                "\taltmode->dp_altmode.base.alt_mode_cfg_done = hpd;\n"
                "\n"
                "\tif (hpd) {\n"
                "\t\tif (altmode->dp_cb && altmode->dp_cb->configure)\n"
                "\t\t\taltmode->dp_cb->configure(altmode->dev);\n"
                "\t} else {\n"
                "\t\tif (altmode->dp_cb && altmode->dp_cb->disconnect)\n"
                "\t\t\taltmode->dp_cb->disconnect(altmode->dev);\n"
                "\t}\n",
            ),
            (
                "\tstruct dp_altmode *dp_altmode;\n"
                "\tstruct dp_altmode_private *altmode;\n"
                "\tstruct dp_altmode *status;\n"
                "\n"
                "\tdp_altmode = container_of(dp_hpd, struct dp_altmode, base);\n",
                "\tstruct dp_altmode *dp_altmode;\n"
                "\tstruct dp_altmode_private *altmode;\n"
                "\tstruct dp_altmode *status;\n"
                "\n"
                "\tif (!dp_hpd)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdp_altmode = container_of(dp_hpd, struct dp_altmode, base);\n",
            ),
            (
                "\tdp_altmode = container_of(dp_hpd, struct dp_altmode, base);\n"
                "\tif (!dp_altmode)\n"
                "\t\treturn;\n"
                "\n"
                "\taltmode = container_of(dp_altmode, struct dp_altmode_private,\n"
                "\t\t\tdp_altmode);\n"
                "\n"
                "\taltmode_deregister_client(altmode->amclient);\n"
                "\taltmode_deregister_notifier(altmode->dev, altmode);\n"
                "\n"
                "\tkfree(altmode);\n",
                "\tif (!dp_hpd)\n"
                "\t\treturn;\n"
                "\n"
                "\tdp_altmode = container_of(dp_hpd, struct dp_altmode, base);\n"
                "\taltmode = container_of(dp_altmode, struct dp_altmode_private,\n"
                "\t\t\tdp_altmode);\n"
                "\n"
                "\taltmode_deregister_notifier(altmode->dev, altmode);\n"
                "\tif (!IS_ERR_OR_NULL(altmode->amclient)) {\n"
                "\t\taltmode_deregister_client(altmode->amclient);\n"
                "\t\taltmode->amclient = NULL;\n"
                "\t}\n"
                "\n"
                "\tkfree(altmode);\n",
            ),
        ],
    )

    # =========================================================================
    # 2. techpack/display/msm/dp/dp_audio.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_audio.c",
        "/* COS17_R8_W4_DP_AUDIO_FIX */",
        "dp_audio.c fix channels underflow, ext_pdev refcount leak, notify return value, and teardown UAF",
        [
            (
                "\tnew_value = audio->channels - 1;\n",
                "\tnew_value = audio->channels ? (audio->channels - 1) : 0; /* COS17_R8_W4_DP_AUDIO_FIX */\n",
            ),
            (
                "\taudio = dp_audio_get_data(pdev);\n"
                "\tif (IS_ERR(audio)) {\n"
                "\t\trc = PTR_ERR(audio);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tif (audio->dp_audio.tui_active) {\n"
                "\t\tDP_DEBUG(\"TUI session active\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&audio->ops_lock);\n"
                "\n"
                "\taudio->channels = params->num_of_channels;\n"
                "\n"
                "\tif (audio->panel->stream_id >= DP_STREAM_MAX) {\n",
                "\tif (!params)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\taudio = dp_audio_get_data(pdev);\n"
                "\tif (IS_ERR(audio)) {\n"
                "\t\trc = PTR_ERR(audio);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tif (audio->dp_audio.tui_active) {\n"
                "\t\tDP_DEBUG(\"TUI session active\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&audio->ops_lock);\n"
                "\n"
                "\taudio->channels = params->num_of_channels;\n"
                "\n"
                "\tif (!audio->panel || audio->panel->stream_id >= DP_STREAM_MAX) {\n",
            ),
            (
                "\taudio->ext_pdev = of_find_device_by_node(pd);\n"
                "\tif (!audio->ext_pdev) {\n"
                "\t\tDP_ERR(\"cannot find %s pdev\\n\", phandle);\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "#if defined(CONFIG_MSM_EXT_DISPLAY)\n"
                "\trc = msm_ext_disp_register_intf(audio->ext_pdev, ext);\n"
                "\tif (rc)\n"
                "\t\tDP_ERR(\"failed to register disp\\n\");\n"
                "#endif\n",
                "\tif (audio->ext_pdev) {\n"
                "\t\tplatform_device_put(audio->ext_pdev);\n"
                "\t\taudio->ext_pdev = NULL;\n"
                "\t}\n"
                "\n"
                "\taudio->ext_pdev = of_find_device_by_node(pd);\n"
                "\tif (!audio->ext_pdev) {\n"
                "\t\tDP_ERR(\"cannot find %s pdev\\n\", phandle);\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "#if defined(CONFIG_MSM_EXT_DISPLAY)\n"
                "\trc = msm_ext_disp_register_intf(audio->ext_pdev, ext);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"failed to register disp\\n\");\n"
                "\t\tplatform_device_put(audio->ext_pdev);\n"
                "\t\taudio->ext_pdev = NULL;\n"
                "\t}\n"
                "#endif\n",
            ),
            (
                "static int dp_audio_deregister_ext_disp(struct dp_audio_private *audio)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct device_node *pd = NULL;\n"
                "\tconst char *phandle = \"qcom,ext-disp\";\n"
                "\tstruct msm_ext_disp_init_data *ext;\n"
                "\n"
                "\text = &audio->ext_audio_data;\n"
                "\n"
                "\tif (!audio->pdev->dev.of_node) {\n"
                "\t\tDP_ERR(\"cannot find audio dev.of_node\\n\");\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tpd = of_parse_phandle(audio->pdev->dev.of_node, phandle, 0);\n"
                "\tif (!pd) {\n"
                "\t\tDP_ERR(\"cannot parse %s handle\\n\", phandle);\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\taudio->ext_pdev = of_find_device_by_node(pd);\n"
                "\tif (!audio->ext_pdev) {\n"
                "\t\tDP_ERR(\"cannot find %s pdev\\n\", phandle);\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "#if defined(CONFIG_MSM_EXT_DISPLAY)\n"
                "\trc = msm_ext_disp_deregister_intf(audio->ext_pdev, ext);\n"
                "\tif (rc)\n"
                "\t\tDP_ERR(\"failed to deregister disp\\n\");\n"
                "#endif\n"
                "\n"
                "end: /* COS17_DP_AUDIO_OF_NODE_PUT_FIX */\n"
                "\tof_node_put(pd);\n"
                "\treturn rc;\n"
                "}\n",
                "static int dp_audio_deregister_ext_disp(struct dp_audio_private *audio)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct device_node *pd = NULL;\n"
                "\tstruct platform_device *ext_pdev = NULL;\n"
                "\tconst char *phandle = \"qcom,ext-disp\";\n"
                "\tstruct msm_ext_disp_init_data *ext;\n"
                "\n"
                "\text = &audio->ext_audio_data;\n"
                "\n"
                "\tif (!audio->pdev->dev.of_node) {\n"
                "\t\tDP_ERR(\"cannot find audio dev.of_node\\n\");\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tpd = of_parse_phandle(audio->pdev->dev.of_node, phandle, 0);\n"
                "\tif (!pd) {\n"
                "\t\tDP_ERR(\"cannot parse %s handle\\n\", phandle);\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\text_pdev = of_find_device_by_node(pd);\n"
                "\tif (!ext_pdev) {\n"
                "\t\tDP_ERR(\"cannot find %s pdev\\n\", phandle);\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "#if defined(CONFIG_MSM_EXT_DISPLAY)\n"
                "\trc = msm_ext_disp_deregister_intf(ext_pdev, ext);\n"
                "\tif (rc)\n"
                "\t\tDP_ERR(\"failed to deregister disp\\n\");\n"
                "#endif\n"
                "\n"
                "end: /* COS17_DP_AUDIO_OF_NODE_PUT_FIX */\n"
                "\tif (ext_pdev)\n"
                "\t\tplatform_device_put(ext_pdev);\n"
                "\tif (audio->ext_pdev) {\n"
                "\t\tplatform_device_put(audio->ext_pdev);\n"
                "\t\taudio->ext_pdev = NULL;\n"
                "\t}\n"
                "\tof_node_put(pd);\n"
                "\treturn rc;\n"
                "}\n",
            ),
            (
                "\trc = wait_for_completion_timeout(&audio->hpd_comp, HZ * 4);\n"
                "\tif (!rc) {\n"
                "\t\tDP_ERR(\"timeout. state=%d err=%d\\n\", state, rc);\n"
                "\t\trc = -ETIMEDOUT;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tDP_DEBUG(\"success\\n\");\n",
                "\trc = wait_for_completion_timeout(&audio->hpd_comp, HZ * 4);\n"
                "\tif (!rc) {\n"
                "\t\tDP_ERR(\"timeout. state=%d err=%d\\n\", state, rc);\n"
                "\t\trc = -ETIMEDOUT;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\trc = 0;\n"
                "\tDP_DEBUG(\"success\\n\");\n",
            ),
            (
                "\tmutex_destroy(&audio->ops_lock);\n"
                "\n"
                "\tdp_audio_destroy_notify_workqueue(audio);\n"
                "\n"
                "\tdevm_kfree(&audio->pdev->dev, audio);\n",
                "\tcancel_delayed_work_sync(&audio->notify_delayed_work);\n"
                "\tdp_audio_destroy_notify_workqueue(audio);\n"
                "\tif (audio->ext_pdev) {\n"
                "\t\tplatform_device_put(audio->ext_pdev);\n"
                "\t\taudio->ext_pdev = NULL;\n"
                "\t}\n"
                "\n"
                "\tmutex_destroy(&audio->ops_lock);\n"
                "\n"
                "\tdevm_kfree(&audio->pdev->dev, audio);\n",
            ),
        ],
    )

    # =========================================================================
    # 3. techpack/display/msm/dp/dp_aux.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_aux.c",
        "/* COS17_R8_W4_DP_AUX_FIX */",
        "dp_aux.c fix debug transfer cmd_busy/offset underflow, deregister guard, and dev NULL check",
        [
            (
                "\tret = dp_aux_transfer_ready(aux, msg, false);\n"
                "\tif (ret)\n"
                "\t\tgoto end;\n"
                "\n"
                "\taux->aux_error_num = DP_AUX_ERR_NONE;\n"
                "\n"
                "\tif (!aux->dpcd || !aux->edid) {\n"
                "\t\tDP_ERR(\"invalid aux/dpcd structure\\n\");\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif ((msg->address + msg->size) > SZ_4K) {\n",
                "\tret = dp_aux_transfer_ready(aux, msg, false); /* COS17_R8_W4_DP_AUX_FIX */\n"
                "\tif (ret)\n"
                "\t\tgoto end;\n"
                "\n"
                "\tif (!aux->cmd_busy) {\n"
                "\t\tret = msg->size;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\taux->aux_error_num = DP_AUX_ERR_NONE;\n"
                "\n"
                "\tif (!aux->dpcd || !aux->edid || !aux->dp_aux.access_lock) {\n"
                "\t\tDP_ERR(\"invalid aux/dpcd structure\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (msg->address > SZ_4K || msg->size > SZ_4K - msg->address) {\n",
            ),
            (
                "\t\tif (aux->read && msg->address == 0x50) {\n"
                "\t\t\tmemcpy(msg->buffer,\n"
                "\t\t\t\taux->edid + aux->offset - 16,\n"
                "\t\t\t\tmsg->size);\n"
                "\t\t}\n",
                "\t\tif (aux->read && msg->address == 0x50) {\n"
                "\t\t\tif (aux->offset >= 16)\n"
                "\t\t\t\tmemcpy(msg->buffer,\n"
                "\t\t\t\t\taux->edid + aux->offset - 16,\n"
                "\t\t\t\t\tmsg->size);\n"
                "\t\t\telse\n"
                "\t\t\t\tmemset(msg->buffer, 0, msg->size);\n"
                "\t\t}\n",
            ),
            (
                "\taux->dp_aux.reg = 0xFFFF;\n"
                "\taux->dp_aux.read = true;\n"
                "\taux->dp_aux.size = 0;\n"
                "\n"
                "\tmutex_unlock(&aux->mutex);\n",
                "\taux->dp_aux.reg = 0xFFFF;\n"
                "\taux->dp_aux.read = true;\n"
                "\taux->dp_aux.size = 0;\n"
                "\taux->cmd_busy = false;\n"
                "\n"
                "\tmutex_unlock(&aux->mutex);\n",
            ),
            (
                "\taux = container_of(dp_aux, struct dp_aux_private, dp_aux);\n"
                "\tdrm_dp_aux_unregister(&aux->drm_aux);\n",
                "\taux = container_of(dp_aux, struct dp_aux_private, dp_aux);\n"
                "\tif (dp_aux->drm_aux) {\n"
                "\t\tdrm_dp_aux_unregister(&aux->drm_aux);\n"
                "\t\tdp_aux->drm_aux = NULL;\n"
                "\t}\n",
            ),
            (
                "\tif (!catalog || !parser ||\n"
                "\t\t\t(!parser->no_aux_switch &&\n",
                "\tif (!dev || !catalog || !parser ||\n"
                "\t\t\t(!parser->no_aux_switch &&\n",
            ),
        ],
    )

    # =========================================================================
    # 4. techpack/display/msm/dp/dp_catalog.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_catalog.c",
        "/* COS17_R8_W4_DP_CATALOG_FIX */",
        "dp_catalog.c fix OOB/NULL/div0, HDR/SDP reg typos, channel_dealloc off-by-one, and pattern timeout",
        [
            (
                "static u32 dp_read_sw(struct dp_catalog_private *catalog,\n"
                "\t\tstruct dp_io_data *io_data, u32 offset)\n"
                "{\n"
                "\tu32 data = 0;\n"
                "\n"
                "\tif (io_data->buf)\n"
                "\t\tmemcpy(&data, io_data->buf + offset, sizeof(offset));\n"
                "\n"
                "\treturn data;\n"
                "}\n"
                "\n"
                "static void dp_write_sw(struct dp_catalog_private *catalog,\n"
                "\tstruct dp_io_data *io_data, u32 offset, u32 data)\n"
                "{\n"
                "\tif (io_data->buf)\n"
                "\t\tmemcpy(io_data->buf + offset, &data, sizeof(data));\n"
                "}\n"
                "\n"
                "static u32 dp_read_hw(struct dp_catalog_private *catalog,\n"
                "\tstruct dp_io_data *io_data, u32 offset)\n"
                "{\n"
                "\tu32 data = 0;\n"
                "\n"
                "\tdata = readl_relaxed(io_data->io.base + offset);\n"
                "\n"
                "\treturn data;\n"
                "}\n"
                "\n"
                "static void dp_write_hw(struct dp_catalog_private *catalog,\n"
                "\tstruct dp_io_data *io_data, u32 offset, u32 data)\n"
                "{\n"
                "\twritel_relaxed(data, io_data->io.base + offset);\n"
                "}\n",
                "static u32 dp_read_sw(struct dp_catalog_private *catalog,\n"
                "\t\tstruct dp_io_data *io_data, u32 offset)\n"
                "{\n"
                "\tu32 data = 0; /* COS17_R8_W4_DP_CATALOG_FIX */\n"
                "\n"
                "\tif (io_data && io_data->buf && io_data->io.len >= sizeof(data) &&\n"
                "\t\t\toffset <= io_data->io.len - sizeof(data))\n"
                "\t\tmemcpy(&data, io_data->buf + offset, sizeof(data));\n"
                "\n"
                "\treturn data;\n"
                "}\n"
                "\n"
                "static void dp_write_sw(struct dp_catalog_private *catalog,\n"
                "\tstruct dp_io_data *io_data, u32 offset, u32 data)\n"
                "{\n"
                "\tif (io_data && io_data->buf && io_data->io.len >= sizeof(data) &&\n"
                "\t\t\toffset <= io_data->io.len - sizeof(data))\n"
                "\t\tmemcpy(io_data->buf + offset, &data, sizeof(data));\n"
                "}\n"
                "\n"
                "static u32 dp_read_hw(struct dp_catalog_private *catalog,\n"
                "\tstruct dp_io_data *io_data, u32 offset)\n"
                "{\n"
                "\tu32 data = 0;\n"
                "\n"
                "\tif (!io_data || !io_data->io.base)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tdata = readl_relaxed(io_data->io.base + offset);\n"
                "\n"
                "\treturn data;\n"
                "}\n"
                "\n"
                "static void dp_write_hw(struct dp_catalog_private *catalog,\n"
                "\tstruct dp_io_data *io_data, u32 offset, u32 data)\n"
                "{\n"
                "\tif (!io_data || !io_data->io.base)\n"
                "\t\treturn;\n"
                "\n"
                "\twritel_relaxed(data, io_data->io.base + offset);\n"
                "}\n",
            ),
            (
                "\tcurrent_index = cfg[type].current_index;\n"
                "\tnew_index = (current_index + 1) % cfg[type].cfg_cnt;\n",
                "\tif (!cfg[type].cfg_cnt || cfg[type].cfg_cnt > DP_AUX_CFG_MAX_VALUE_CNT ||\n"
                "\t\t\tcfg[type].current_index >= DP_AUX_CFG_MAX_VALUE_CNT) {\n"
                "\t\tDP_ERR(\"invalid aux cfg count/index\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcurrent_index = cfg[type].current_index;\n"
                "\tnew_index = (current_index + 1) % cfg[type].cfg_cnt;\n",
            ),
            (
                "\tu32 reg = DP_PHY_STATUS, state;\n"
                "\tvoid __iomem *base = catalog->io.dp_phy->io.base;\n"
                "\tbool success = true;\n"
                "\tu32 const poll_sleep_us = 500;\n"
                "\tu32 const pll_timeout_us = 10000;\n"
                "\n"
                "\tif (readl_poll_timeout_atomic((base + reg), state,\n",
                "\tu32 reg = DP_PHY_STATUS, state;\n"
                "\tvoid __iomem *base;\n"
                "\tbool success = true;\n"
                "\tu32 const poll_sleep_us = 500;\n"
                "\tu32 const pll_timeout_us = 10000;\n"
                "\n"
                "\tif (!catalog->io.dp_phy || !catalog->io.dp_phy->io.base)\n"
                "\t\treturn false;\n"
                "\tbase = catalog->io.dp_phy->io.base;\n"
                "\n"
                "\tif (readl_poll_timeout_atomic((base + reg), state,\n",
            ),
            (
                "static void dp_catalog_panel_sdp_update(struct dp_catalog_panel *panel)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu32 sdp_cfg3_off = 0;\n"
                "\n"
                "\tif (panel->stream_id >= DP_STREAM_MAX) {\n",
                "static void dp_catalog_panel_sdp_update(struct dp_catalog_panel *panel)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu32 sdp_cfg3_off = 0;\n"
                "\n"
                "\tif (!panel || panel->stream_id >= DP_STREAM_MAX) {\n",
            ),
            (
                "\tu32 header, parity, data, mst_offset = 0;\n"
                "\tu8 buf[SZ_64], off = 0;\n"
                "\n"
                "\tif (panel->stream_id >= DP_STREAM_MAX) {\n"
                "\t\tDP_ERR(\"invalid stream_id:%d\\n\", panel->stream_id);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (panel->stream_id == DP_STREAM_1)\n"
                "\t\tmst_offset = MMSS_DP1_VSCEXT_0 - MMSS_DP_VSCEXT_0;\n",
                "\tu32 header, parity, data, mst_offset = 0;\n"
                "\tu8 buf[SZ_64], off = 0;\n"
                "\n"
                "\tif (!panel || panel->stream_id >= DP_STREAM_MAX) {\n"
                "\t\tDP_ERR(\"invalid stream_id\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (panel->stream_id == DP_STREAM_1)\n"
                "\t\tmst_offset = MMSS_DP1_VSCEXT_0 - MMSS_DP_VSCEXT_0;\n",
            ),
            (
                "\tu32 const version = 0x01;\n"
                "\tu32 const length = 0x1a;\n"
                "\n"
                "\tif (panel->stream_id >= DP_STREAM_MAX) {\n"
                "\t\tDP_ERR(\"invalid stream_id:%d\\n\", panel->stream_id);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tu32 const version = 0x01;\n"
                "\tu32 const length = 0x1a;\n"
                "\n"
                "\tif (!panel || panel->stream_id >= DP_STREAM_MAX) {\n"
                "\t\tDP_ERR(\"invalid stream_id\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\t/* HEADER BYTE 3 */\n"
                "\theader = panel->shdr_if_sdp.HB3;\n"
                "\tparity = dp_header_get_parity(header);\n"
                "\tdata   = ((header << HEADER_BYTE_3_BIT)\n"
                "\t\t\t| (parity << PARITY_BYTE_3_BIT));\n"
                "\tdata |= dp_read(MMSS_DP_VSCEXT_1 + mst_offset);\n"
                "\tdp_write(MMSS_DP_GENERIC2_1 + mst_offset,\n"
                "\t\t\tdata);\n",
                "\t/* HEADER BYTE 3 */\n"
                "\theader = panel->shdr_if_sdp.HB3;\n"
                "\tparity = dp_header_get_parity(header);\n"
                "\tdata   = ((header << HEADER_BYTE_3_BIT)\n"
                "\t\t\t| (parity << PARITY_BYTE_3_BIT));\n"
                "\tdata |= dp_read(MMSS_DP_GENERIC2_1 + mst_offset);\n"
                "\tdp_write(MMSS_DP_GENERIC2_1 + mst_offset,\n"
                "\t\t\tdata);\n",
            ),
            (
                "\tu32 sdp_cfg_off = 0;\n"
                "\tu32 sdp_cfg2_off = 0;\n"
                "\n"
                "\tif (panel->stream_id >= DP_STREAM_MAX) {\n"
                "\t\tDP_ERR(\"invalid stream_id:%d\\n\", panel->stream_id);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tu32 sdp_cfg_off = 0;\n"
                "\tu32 sdp_cfg2_off = 0;\n"
                "\n"
                "\tif (!panel || panel->stream_id >= DP_STREAM_MAX) {\n"
                "\t\tDP_ERR(\"invalid stream_id\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tcfg = dp_read(DP_CONFIGURATION_CTRL);\n"
                "\tcfg &= ~(BIT(4) | BIT(5));\n"
                "\tcfg |= (ln_cnt - 1) << 4;\n",
                "\tif (!ln_cnt || ln_cnt > 4) {\n"
                "\t\tDP_ERR(\"invalid lane count:%u\\n\", ln_cnt);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcfg = dp_read(DP_CONFIGURATION_CTRL);\n"
                "\tcfg &= ~(BIT(4) | BIT(5));\n"
                "\tcfg |= (ln_cnt - 1) << 4;\n",
            ),
            (
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu32 cfg0, cfg1;\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(ctrl);\n"
                "\n"
                "\tcfg0 = 0x0a;\n",
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu32 cfg0, cfg1;\n"
                "\n"
                "\tif (!ctrl)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(ctrl);\n"
                "\n"
                "\tcfg0 = 0x0a;\n",
            ),
            (
                "\tmvid = (pixel_m & 0xFFFF) * 5;\n"
                "\tnvid = (0xFFFF & (~pixel_n)) + (pixel_m & 0xFFFF);\n"
                "\n"
                "\tif (nvid < nvid_fixed) {\n",
                "\tmvid = (pixel_m & 0xFFFF) * 5;\n"
                "\tnvid = (0xFFFF & (~pixel_n)) + (pixel_m & 0xFFFF);\n"
                "\n"
                "\tif (nvid && nvid < nvid_fixed) {\n",
            ),
            (
                "\tif (cnt == 0)\n"
                "\t\tDP_ERR(\"set link_train=%d failed\\n\", pattern);\n",
                "\tif (cnt < 0)\n"
                "\t\tDP_ERR(\"set link_train=%d failed\\n\", pattern);\n",
            ),
            (
                "static void dp_catalog_panel_dsc_cfg(struct dp_catalog_panel *panel)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu32 reg, offset;\n"
                "\tint i;\n",
                "static void dp_catalog_panel_dsc_cfg(struct dp_catalog_panel *panel)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu32 reg, offset, i;\n",
            ),
            (
                "\tfor (i = 0; i < panel->dsc.parity_word_len; i++)\n"
                "\t\tdp_write(DP_PPS_PB_4_7 + (i << 2) + offset,\n"
                "\t\t\t\tpanel->dsc.parity_word[i]);\n"
                "\n"
                "\tfor (i = 0; i < panel->dsc.pps_word_len; i++)\n"
                "\t\tdp_write(DP_PPS_PPS_0_3 + (i << 2) + offset,\n"
                "\t\t\t\tpanel->dsc.pps_word[i]);\n",
                "\tfor (i = 0; i < min_t(u32, panel->dsc.parity_word_len,\n"
                "\t\t\tARRAY_SIZE(panel->dsc.parity_word)); i++)\n"
                "\t\tdp_write(DP_PPS_PB_4_7 + (i << 2) + offset,\n"
                "\t\t\t\tpanel->dsc.parity_word[i]);\n"
                "\n"
                "\tfor (i = 0; i < min_t(u32, panel->dsc.pps_word_len,\n"
                "\t\t\tARRAY_SIZE(panel->dsc.pps_word)); i++)\n"
                "\t\tdp_write(DP_PPS_PPS_0_3 + (i << 2) + offset,\n"
                "\t\t\t\tpanel->dsc.pps_word[i]);\n",
            ),
            (
                "static bool dp_catalog_panel_dhdr_busy(struct dp_catalog_panel *panel)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu32 dp_flush, offset;\n"
                "\n"
                "\tif (panel->stream_id >= DP_STREAM_MAX) {\n",
                "static bool dp_catalog_panel_dhdr_busy(struct dp_catalog_panel *panel)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu32 dp_flush, offset;\n"
                "\n"
                "\tif (!panel || panel->stream_id >= DP_STREAM_MAX) {\n",
            ),
            (
                "static void dp_catalog_ctrl_update_vx_px(struct dp_catalog_ctrl *ctrl,\n"
                "\t\tu8 v_level, u8 p_level, bool high)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu8 value0, value1;\n"
                "\tu32 version;\n"
                "\n"
                "\tif (!ctrl) {\n",
                "static void dp_catalog_ctrl_update_vx_px(struct dp_catalog_ctrl *ctrl,\n"
                "\t\tu8 v_level, u8 p_level, bool high)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu8 value0, value1;\n"
                "\tu32 version;\n"
                "\n"
                "\tif (!ctrl || v_level >= 4 || p_level >= 4) {\n",
            ),
            (
                "\tif (!dp_catalog) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcatalog = container_of(dp_catalog, struct dp_catalog_private,\n"
                "\t\tdp_catalog);\n"
                "\n"
                "\tparser = catalog->parser;\n",
                "\tif (!dp_catalog || !name || !out_buf || !out_buf_len) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcatalog = container_of(dp_catalog, struct dp_catalog_private,\n"
                "\t\tdp_catalog);\n"
                "\n"
                "\tparser = catalog->parser;\n",
            ),
            (
                "\tif (ch_start_slot > DP_MAX_TIME_SLOTS ||\n"
                "\t\t\t(ch_start_slot + tot_slot_cnt > DP_MAX_TIME_SLOTS)) {\n"
                "\t\tDP_ERR(\"invalid slots start %d, tot %d\\n\",\n"
                "\t\t\tch_start_slot, tot_slot_cnt);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(ctrl);\n"
                "\n"
                "\tio_data = catalog->io.dp_link;\n"
                "\n"
                "\tDP_DEBUG(\"ch %d, start_slot %d, tot_slot %d\\n\",\n",
                "\tif (ch_start_slot > DP_MAX_TIME_SLOTS ||\n"
                "\t\t\ttot_slot_cnt > DP_MAX_TIME_SLOTS - ch_start_slot) {\n"
                "\t\tDP_ERR(\"invalid slots start %d, tot %d\\n\",\n"
                "\t\t\tch_start_slot, tot_slot_cnt);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(ctrl);\n"
                "\n"
                "\tio_data = catalog->io.dp_link;\n"
                "\n"
                "\tDP_DEBUG(\"ch %d, start_slot %d, tot_slot %d\\n\",\n",
            ),
            (
                "\tif (ch_start_slot > DP_MAX_TIME_SLOTS ||\n"
                "\t\t\t(ch_start_slot + tot_slot_cnt > DP_MAX_TIME_SLOTS)) {\n"
                "\t\tDP_ERR(\"invalid slots start %d, tot %d\\n\",\n"
                "\t\t\tch_start_slot, tot_slot_cnt);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(ctrl);\n"
                "\n"
                "\tio_data = catalog->io.dp_link;\n"
                "\n"
                "\tDP_DEBUG(\"dealloc ch %d, start_slot %d, tot_slot %d\\n\",\n"
                "\t\t\tch, ch_start_slot, tot_slot_cnt);\n"
                "\n"
                "\tif (ch == DP_STREAM_1)\n"
                "\t\treg_off = DP_DP1_TIMESLOT_1_32 - DP_DP0_TIMESLOT_1_32;\n"
                "\n"
                "\tslot_reg_1 = dp_read(DP_DP0_TIMESLOT_1_32 + reg_off);\n"
                "\tslot_reg_2 = dp_read(DP_DP0_TIMESLOT_33_63 + reg_off);\n"
                "\n"
                "\tch_start_slot = ch_start_slot - 1;\n"
                "\tfor (i = 0; i < tot_slot_cnt; i++) {\n"
                "\t\tif (ch_start_slot < 33) {\n"
                "\t\t\tslot_reg_1 &= ~BIT(ch_start_slot);\n"
                "\t\t} else {\n"
                "\t\t\tslot = ch_start_slot - 33;\n"
                "\t\t\tslot_reg_2 &= ~BIT(slot);\n"
                "\t\t}\n"
                "\t\tch_start_slot++;\n"
                "\t}\n",
                "\tif (ch_start_slot > DP_MAX_TIME_SLOTS ||\n"
                "\t\t\ttot_slot_cnt > DP_MAX_TIME_SLOTS - ch_start_slot) {\n"
                "\t\tDP_ERR(\"invalid slots start %d, tot %d\\n\",\n"
                "\t\t\tch_start_slot, tot_slot_cnt);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(ctrl);\n"
                "\n"
                "\tio_data = catalog->io.dp_link;\n"
                "\n"
                "\tDP_DEBUG(\"dealloc ch %d, start_slot %d, tot_slot %d\\n\",\n"
                "\t\t\tch, ch_start_slot, tot_slot_cnt);\n"
                "\n"
                "\tif (ch == DP_STREAM_1)\n"
                "\t\treg_off = DP_DP1_TIMESLOT_1_32 - DP_DP0_TIMESLOT_1_32;\n"
                "\n"
                "\tslot_reg_1 = dp_read(DP_DP0_TIMESLOT_1_32 + reg_off);\n"
                "\tslot_reg_2 = dp_read(DP_DP0_TIMESLOT_33_63 + reg_off);\n"
                "\n"
                "\tif (ch_start_slot && tot_slot_cnt) {\n"
                "\t\tch_start_slot = ch_start_slot - 1;\n"
                "\t\tfor (i = 0; i < tot_slot_cnt; i++) {\n"
                "\t\t\tif (ch_start_slot < 32) {\n"
                "\t\t\t\tslot_reg_1 &= ~BIT(ch_start_slot);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tslot = ch_start_slot - 32;\n"
                "\t\t\t\tslot_reg_2 &= ~BIT(slot);\n"
                "\t\t\t}\n"
                "\t\t\tch_start_slot++;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tu32 mainlink_levels, safe_to_exit_level = 14;\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(ctrl);\n",
                "\tu32 mainlink_levels, safe_to_exit_level = 14;\n"
                "\n"
                "\tif (!ctrl)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(ctrl);\n",
            ),
            (
                "\tcatalog = dp_catalog_get_priv(hpd);\n"
                "\n"
                "\tbase = catalog->io.dp_aux->io.base;\n",
                "\tif (!hpd)\n"
                "\t\treturn false;\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(hpd);\n"
                "\n"
                "\tif (!catalog->io.dp_aux || !catalog->io.dp_aux->io.base)\n"
                "\t\treturn false;\n"
                "\n"
                "\tbase = catalog->io.dp_aux->io.base;\n",
            ),
            (
                "\tsdp_cfg2 = dp_read(MMSS_DP_SDP_CFG2 + sdp_cfg_off);\n"
                "\t/* IFRM_REGSRC -> Do not use reg values */\n"
                "\tsdp_cfg2 &= ~BIT(0);\n"
                "\t/* AUDIO_STREAM_HB3_REGSRC-> Do not use reg values */\n"
                "\tsdp_cfg2 &= ~BIT(1);\n"
                "\n"
                "\tDP_DEBUG(\"sdp_cfg2 = 0x%x\\n\", sdp_cfg2);\n"
                "\tdp_write(MMSS_DP_SDP_CFG2 + sdp_cfg_off, sdp_cfg2);\n",
                "\tsdp_cfg2 = dp_read(MMSS_DP_SDP_CFG2 + sdp_cfg2_off);\n"
                "\t/* IFRM_REGSRC -> Do not use reg values */\n"
                "\tsdp_cfg2 &= ~BIT(0);\n"
                "\t/* AUDIO_STREAM_HB3_REGSRC-> Do not use reg values */\n"
                "\tsdp_cfg2 &= ~BIT(1);\n"
                "\n"
                "\tDP_DEBUG(\"sdp_cfg2 = 0x%x\\n\", sdp_cfg2);\n"
                "\tdp_write(MMSS_DP_SDP_CFG2 + sdp_cfg2_off, sdp_cfg2);\n",
            ),
            (
                "\tio_data    = catalog->io.dp_link;\n"
                "\tsdp_map = catalog->audio_map;\n"
                "\tsdp     = audio->sdp_type;\n"
                "\theader  = audio->sdp_header;\n"
                "\n"
                "\taudio->data = dp_read(sdp_map[sdp][header]);\n",
                "\tio_data    = catalog->io.dp_link;\n"
                "\tsdp_map = catalog->audio_map;\n"
                "\tsdp     = audio->sdp_type;\n"
                "\theader  = audio->sdp_header;\n"
                "\n"
                "\tif (!sdp_map || sdp >= DP_AUDIO_SDP_MAX ||\n"
                "\t\t\theader >= DP_AUDIO_SDP_HEADER_MAX)\n"
                "\t\treturn;\n"
                "\n"
                "\taudio->data = dp_read(sdp_map[sdp][header]);\n",
            ),
            (
                "\tio_data    = catalog->io.dp_link;\n"
                "\tsdp_map = catalog->audio_map;\n"
                "\tsdp     = audio->sdp_type;\n"
                "\theader  = audio->sdp_header;\n"
                "\tdata    = audio->data;\n"
                "\n"
                "\tdp_write(sdp_map[sdp][header], data);\n",
                "\tio_data    = catalog->io.dp_link;\n"
                "\tsdp_map = catalog->audio_map;\n"
                "\tsdp     = audio->sdp_type;\n"
                "\theader  = audio->sdp_header;\n"
                "\tdata    = audio->data;\n"
                "\n"
                "\tif (!sdp_map || sdp >= DP_AUDIO_SDP_MAX ||\n"
                "\t\t\theader >= DP_AUDIO_SDP_HEADER_MAX)\n"
                "\t\treturn;\n"
                "\n"
                "\tdp_write(sdp_map[sdp][header], data);\n",
            ),
            (
                "static void dp_catalog_audio_config_acr(struct dp_catalog_audio *audio)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu32 acr_ctrl, select;\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(audio);\n",
                "static void dp_catalog_audio_config_acr(struct dp_catalog_audio *audio)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tu32 acr_ctrl, select;\n"
                "\n"
                "\tif (!audio)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(audio);\n",
            ),
            (
                "static void dp_catalog_audio_enable(struct dp_catalog_audio *audio)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tbool enable;\n"
                "\tu32 audio_ctrl;\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(audio);\n",
                "static void dp_catalog_audio_enable(struct dp_catalog_audio *audio)\n"
                "{\n"
                "\tstruct dp_catalog_private *catalog;\n"
                "\tstruct dp_io_data *io_data;\n"
                "\tbool enable;\n"
                "\tu32 audio_ctrl;\n"
                "\n"
                "\tif (!audio)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv(audio);\n",
            ),
            (
                "\tvendor = panel->spd_vendor_name;\n"
                "\tproduct = panel->spd_product_description;\n"
                "\n"
                "\tdp_write(MMSS_DP_GENERIC1_2 + offset,\n",
                "\tvendor = panel->spd_vendor_name;\n"
                "\tproduct = panel->spd_product_description;\n"
                "\tif (!vendor || !product)\n"
                "\t\treturn;\n"
                "\n"
                "\tdp_write(MMSS_DP_GENERIC1_2 + offset,\n",
            ),
            (
                "\tif (!dp_catalog) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcatalog = container_of(dp_catalog, struct dp_catalog_private,\n"
                "\t\tdp_catalog);\n"
                "\n"
                "\tstrlcpy(catalog->exe_mode, mode, sizeof(catalog->exe_mode));\n"
                "\n"
                "\tif (!strcmp(catalog->exe_mode, \"hw\"))\n"
                "\t\tcatalog->parser->clear_io_buf(catalog->parser);\n"
                "\telse\n"
                "\t\tdp_catalog_get_io_buf(catalog);\n"
                "\n"
                "\tif (!strcmp(catalog->exe_mode, \"hw\") ||\n"
                "\t\t!strcmp(catalog->exe_mode, \"all\")) {\n"
                "\t\tcatalog->read = dp_read_hw;\n"
                "\t\tcatalog->write = dp_write_hw;\n"
                "\n"
                "\t\tdp_catalog->sub->read = dp_read_sub_hw;\n"
                "\t\tdp_catalog->sub->write = dp_write_sub_hw;\n"
                "\t} else {\n"
                "\t\tcatalog->read = dp_read_sw;\n"
                "\t\tcatalog->write = dp_write_sw;\n"
                "\n"
                "\t\tdp_catalog->sub->read = dp_read_sub_sw;\n"
                "\t\tdp_catalog->sub->write = dp_write_sub_sw;\n"
                "\t}\n",
                "\tif (!dp_catalog || !mode) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcatalog = container_of(dp_catalog, struct dp_catalog_private,\n"
                "\t\tdp_catalog);\n"
                "\n"
                "\tstrlcpy(catalog->exe_mode, mode, sizeof(catalog->exe_mode));\n"
                "\n"
                "\tif (!strcmp(catalog->exe_mode, \"hw\"))\n"
                "\t\tcatalog->parser->clear_io_buf(catalog->parser);\n"
                "\telse\n"
                "\t\tdp_catalog_get_io_buf(catalog);\n"
                "\n"
                "\tif (!strcmp(catalog->exe_mode, \"hw\") ||\n"
                "\t\t!strcmp(catalog->exe_mode, \"all\")) {\n"
                "\t\tcatalog->read = dp_read_hw;\n"
                "\t\tcatalog->write = dp_write_hw;\n"
                "\n"
                "\t\tif (dp_catalog->sub) {\n"
                "\t\t\tdp_catalog->sub->read = dp_read_sub_hw;\n"
                "\t\t\tdp_catalog->sub->write = dp_write_sub_hw;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tcatalog->read = dp_read_sw;\n"
                "\t\tcatalog->write = dp_write_sw;\n"
                "\n"
                "\t\tif (dp_catalog->sub) {\n"
                "\t\t\tdp_catalog->sub->read = dp_read_sub_sw;\n"
                "\t\t\tdp_catalog->sub->write = dp_write_sub_sw;\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 5. techpack/display/msm/dp/dp_catalog_v200.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_catalog_v200.c",
        "/* COS17_R8_W4_DP_CATALOG_V200_FIX */",
        "dp_catalog_v200.c fix AUX LUT bounds, nvid divide-by-zero, and NULL checks",
        [
            (
                "\tfor (i = 0; i < PHY_AUX_CFG_MAX; i++)\n"
                "\t\tdp_write(cfg[i].offset, cfg[i].lut[cfg[i].current_index]);\n",
                "\tfor (i = 0; i < PHY_AUX_CFG_MAX; i++) { /* COS17_R8_W4_DP_CATALOG_V200_FIX */\n"
                "\t\tif (cfg[i].current_index >= DP_AUX_CFG_MAX_VALUE_CNT)\n"
                "\t\t\tcontinue;\n"
                "\t\tdp_write(cfg[i].offset, cfg[i].lut[cfg[i].current_index]);\n"
                "\t}\n",
            ),
            (
                "\tif (nvid < nvid_fixed) {\n",
                "\tif (nvid && nvid < nvid_fixed) {\n",
            ),
            (
                "\tif (!ctrl) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv_v200(ctrl);\n"
                "\tio_data = catalog->io->dp_link;\n",
                "\tif (!ctrl || !lane_map) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv_v200(ctrl);\n"
                "\tio_data = catalog->io->dp_link;\n",
            ),
            (
                "\tif (!catalog)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog_priv = container_of(catalog->sub,\n",
                "\tif (!catalog || !catalog->sub)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog_priv = container_of(catalog->sub,\n",
            ),
            (
                "\tif (!dev || !catalog) {\n",
                "\tif (!dev || !catalog || !io) {\n",
            ),
        ],
    )

    # =========================================================================
    # 6. techpack/display/msm/dp/dp_catalog_v420.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_catalog_v420.c",
        "/* COS17_R8_W4_DP_CATALOG_V420_FIX */",
        "dp_catalog_v420.c fix AUX LUT bounds, nvid divide-by-zero, and NULL checks",
        [
            (
                "\tfor (i = 0; i < PHY_AUX_CFG_MAX; i++) {\n"
                "\t\tDP_DEBUG(\"%s: offset=0x%08x, value=0x%08x\\n\",\n"
                "\t\t\tdp_phy_aux_config_type_to_string(i),\n"
                "\t\t\tcfg[i].offset, cfg[i].lut[cfg[i].current_index]);\n"
                "\t\tdp_write(cfg[i].offset, cfg[i].lut[cfg[i].current_index]);\n"
                "\t}\n",
                "\tfor (i = 0; i < PHY_AUX_CFG_MAX; i++) { /* COS17_R8_W4_DP_CATALOG_V420_FIX */\n"
                "\t\tif (cfg[i].current_index >= DP_AUX_CFG_MAX_VALUE_CNT)\n"
                "\t\t\tcontinue;\n"
                "\t\tDP_DEBUG(\"%s: offset=0x%08x, value=0x%08x\\n\",\n"
                "\t\t\tdp_phy_aux_config_type_to_string(i),\n"
                "\t\t\tcfg[i].offset, cfg[i].lut[cfg[i].current_index]);\n"
                "\t\tdp_write(cfg[i].offset, cfg[i].lut[cfg[i].current_index]);\n"
                "\t}\n",
            ),
            (
                "\tif (nvid < nvid_fixed) {\n",
                "\tif (nvid && nvid < nvid_fixed) {\n",
            ),
            (
                "\tcatalog = dp_catalog_get_priv_v420(ctrl);\n"
                "\n"
                "\tcfg0 = 0x0a;\n",
                "\tif (!ctrl)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv_v420(ctrl);\n"
                "\n"
                "\tcfg0 = 0x0a;\n",
            ),
            (
                "\tif (!catalog)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog_priv = container_of(catalog->sub,\n",
                "\tif (!catalog || !catalog->sub)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog_priv = container_of(catalog->sub,\n",
            ),
            (
                "\tif (!dev || !catalog) {\n",
                "\tif (!dev || !catalog || !io) {\n",
            ),
        ],
    )

    # =========================================================================
    # 7. techpack/display/msm/dp/dp_catalog_v500.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_catalog_v500.c",
        "/* COS17_R8_W4_DP_CATALOG_V500_FIX */",
        "dp_catalog_v500.c fix AUX LUT bounds, nvid divide-by-zero, NULL checks, and missing kfree",
        [
            (
                "\tfor (i = 0; i < PHY_AUX_CFG_MAX; i++) {\n"
                "\t\tDP_DEBUG(\"%s: offset=0x%08x, value=0x%08x\\n\",\n"
                "\t\t\tdp_phy_aux_config_type_to_string(i),\n"
                "\t\t\tcfg[i].offset, cfg[i].lut[cfg[i].current_index]);\n"
                "\t\tdp_write(cfg[i].offset,\n"
                "\t\t\tcfg[i].lut[cfg[i].current_index]);\n"
                "\t}\n",
                "\tfor (i = 0; i < PHY_AUX_CFG_MAX; i++) { /* COS17_R8_W4_DP_CATALOG_V500_FIX */\n"
                "\t\tif (cfg[i].current_index >= DP_AUX_CFG_MAX_VALUE_CNT)\n"
                "\t\t\tcontinue;\n"
                "\t\tDP_DEBUG(\"%s: offset=0x%08x, value=0x%08x\\n\",\n"
                "\t\t\tdp_phy_aux_config_type_to_string(i),\n"
                "\t\t\tcfg[i].offset, cfg[i].lut[cfg[i].current_index]);\n"
                "\t\tdp_write(cfg[i].offset,\n"
                "\t\t\tcfg[i].lut[cfg[i].current_index]);\n"
                "\t}\n",
            ),
            (
                "\tif (nvid < nvid_fixed) {\n",
                "\tif (nvid && nvid < nvid_fixed) {\n",
            ),
            (
                "\tcatalog = dp_catalog_get_priv_v500(ctrl);\n"
                "\n"
                "\tcfg0 = 0x00;\n",
                "\tif (!ctrl)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog = dp_catalog_get_priv_v500(ctrl);\n"
                "\n"
                "\tcfg0 = 0x00;\n",
            ),
            (
                "\tif (!catalog)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog_priv = container_of(catalog->sub,\n"
                "\t\t\tstruct dp_catalog_private_v500, sub);\n"
                "}\n",
                "\tif (!catalog || !catalog->sub)\n"
                "\t\treturn;\n"
                "\n"
                "\tcatalog_priv = container_of(catalog->sub,\n"
                "\t\t\tstruct dp_catalog_private_v500, sub);\n"
                "\tdevm_kfree(catalog_priv->dev, catalog_priv);\n"
                "}\n",
            ),
            (
                "\tif (!dev || !catalog) {\n",
                "\tif (!dev || !catalog || !io) {\n",
            ),
        ],
    )

    # =========================================================================
    # 8. techpack/display/msm/dp/dp_ctrl.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_ctrl.c",
        "/* COS17_R8_W4_DP_CTRL_FIX */",
        "dp_ctrl.c fix lane bitmask bug, uninit stack vars, clk/pll unwind leaks, div0, and underflow",
        [
            (
                "\t\tif (len != DP_LINK_STATUS_SIZE) {\n"
                "\t\t\tDP_ERR(\"DP link status read failed, err: %d\\n\", len);\n"
                "\t\t\tret = len;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tif (len != DP_LINK_STATUS_SIZE) { /* COS17_R8_W4_DP_CTRL_FIX */\n"
                "\t\t\tDP_ERR(\"DP link status read failed, err: %d\\n\", len);\n"
                "\t\t\tret = (len < 0) ? len : -EIO;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\tu8 lane, count = 0;\n"
                "\n"
                "\tfor (lane = 0; lane < ctrl->link->link_params.lane_count; lane++) {\n"
                "\t\tif (link_status[lane / 2] & (1 << (lane * 4)))\n",
                "\tu8 lane, count = 0;\n"
                "\tu32 max_lanes = min_t(u32, ctrl->link->link_params.lane_count, 4);\n"
                "\n"
                "\tfor (lane = 0; lane < max_lanes; lane++) {\n"
                "\t\tif (link_status[lane / 2] & (1 << ((lane % 2) * 4)))\n",
            ),
            (
                "\tint tries, old_v_level, ret = -EINVAL;\n"
                "\tu8 link_status[DP_LINK_STATUS_SIZE];\n",
                "\tint tries, old_v_level, ret = -EINVAL;\n"
                "\tu8 link_status[DP_LINK_STATUS_SIZE] = { 0 };\n",
            ),
            (
                "\tint const maximum_retries = 5;\n"
                "\tu8 link_status[DP_LINK_STATUS_SIZE];\n",
                "\tint const maximum_retries = 5;\n"
                "\tu8 link_status[DP_LINK_STATUS_SIZE] = { 0 };\n",
            ),
            (
                "\tu32 num = ctrl->parser->mp[clk_type].num_clk;\n"
                "\tstruct dss_clk *cfg = ctrl->parser->mp[clk_type].clk_config;\n"
                "\tstruct dp_catalog *catalog;\n"
                "\n"
                "\tcatalog = container_of(ctrl->catalog, struct dp_catalog, ctrl);\n",
                "\tu32 num;\n"
                "\tstruct dss_clk *cfg;\n"
                "\tstruct dp_catalog *catalog;\n"
                "\n"
                "\tif (clk_type >= DP_MAX_PM || !ctrl->parser->mp[clk_type].clk_config)\n"
                "\t\treturn;\n"
                "\n"
                "\tnum = ctrl->parser->mp[clk_type].num_clk;\n"
                "\tcfg = ctrl->parser->mp[clk_type].clk_config;\n"
                "\tcatalog = container_of(ctrl->catalog, struct dp_catalog, ctrl);\n",
            ),
            (
                "\tret = ctrl->power->clk_enable(ctrl->power, type, true);\n"
                "\tif (ret) {\n"
                "\t\tDP_ERR(\"Unabled to start link clocks\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t}\n",
                "\tret = ctrl->power->clk_enable(ctrl->power, type, true);\n"
                "\tif (ret) {\n"
                "\t\tDP_ERR(\"Unabled to start link clocks\\n\");\n"
                "\t\tif (ctrl->pll->pll_unprepare)\n"
                "\t\t\tctrl->pll->pll_unprepare(ctrl->pll);\n"
                "\t\tret = -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tlclk = drm_dp_bw_code_to_link_rate(ctrl->link->link_params.bw_code);\n"
                "\tif (panel->pinfo.comp_info.comp_ratio > 1)\n",
                "\tlclk = drm_dp_bw_code_to_link_rate(ctrl->link->link_params.bw_code);\n"
                "\tif (!lclk || !lanes) {\n"
                "\t\t*p_x_int = 0;\n"
                "\t\t*p_y_frac_enum = 0;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tif (panel->pinfo.comp_info.comp_ratio > 1)\n",
            ),
            (
                "static int dp_ctrl_mst_send_act(struct dp_ctrl_private *ctrl)\n"
                "{\n"
                "\tbool act_complete;\n",
                "static int dp_ctrl_mst_send_act(struct dp_ctrl_private *ctrl)\n"
                "{\n"
                "\tbool act_complete = false;\n",
            ),
            (
                "\t/*Skip panel config when cont. splash is enabled*/\n"
                "\tif (!skip_op) {\n"
                "\t\trc = panel->hw_cfg(panel, true);\n"
                "\t\tif (rc)\n"
                "\t\t\treturn rc;\n"
                "\t}\n",
                "\t/*Skip panel config when cont. splash is enabled*/\n"
                "\tif (!skip_op) {\n"
                "\t\trc = panel->hw_cfg(panel, true);\n"
                "\t\tif (rc) {\n"
                "\t\t\tdp_ctrl_disable_stream_clocks(ctrl, panel);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "static void dp_ctrl_mst_stream_pre_off(struct dp_ctrl *dp_ctrl,\n"
                "\t\tstruct dp_panel *panel)\n"
                "{\n"
                "\tstruct dp_ctrl_private *ctrl;\n"
                "\tbool act_complete;\n"
                "\tint i;\n"
                "\n"
                "\tctrl = container_of(dp_ctrl, struct dp_ctrl_private, dp_ctrl);\n",
                "static void dp_ctrl_mst_stream_pre_off(struct dp_ctrl *dp_ctrl,\n"
                "\t\tstruct dp_panel *panel)\n"
                "{\n"
                "\tstruct dp_ctrl_private *ctrl;\n"
                "\tbool act_complete = false;\n"
                "\tint i;\n"
                "\n"
                "\tif (!dp_ctrl || !panel)\n"
                "\t\treturn;\n"
                "\n"
                "\tctrl = container_of(dp_ctrl, struct dp_ctrl_private, dp_ctrl);\n",
            ),
            (
                "\tdp_ctrl_disable_stream_clocks(ctrl, panel);\n"
                "\tctrl->stream_count--;\n",
                "\tdp_ctrl_disable_stream_clocks(ctrl, panel);\n"
                "\tif (ctrl->stream_count)\n"
                "\t\tctrl->stream_count--;\n",
            ),
            (
                "\tif (!in->dev || !in->panel || !in->aux ||\n"
                "\t    !in->link || !in->catalog) {\n",
                "\tif (!in || !in->dev || !in->panel || !in->aux ||\n"
                "\t    !in->link || !in->catalog || !in->parser ||\n"
                "\t    !in->power || !in->pll) {\n",
            ),
        ],
    )

    # =========================================================================
    # 9. techpack/display/msm/dp/dp_debug.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_debug.c",
        "/* COS17_R8_W4_DP_DEBUG_FIX */",
        "dp_debug.c fix EDID realloc UAF, HDR u32 error overflow, CONFIG_DEBUG_FS=n defaults, and NULL guards",
        [
            (
                "\tedid_size = size / char_to_nib;\n"
                "\tbuf_t = buf;\n"
                "\n"
                "\tif (dp_debug_get_edid_buf(debug))\n"
                "\t\tgoto bail;\n"
                "\n"
                "\tif (edid_size != debug->edid_size) {\n"
                "\t\tDP_DEBUG(\"realloc debug edid\\n\");\n"
                "\n"
                "\t\tif (debug->edid) {\n"
                "\t\t\tdevm_kfree(debug->dev, debug->edid);\n"
                "\n"
                "\t\t\tdebug->edid = devm_kzalloc(debug->dev,\n"
                "\t\t\t\t\t\tedid_size, GFP_KERNEL);\n"
                "\t\t\tif (!debug->edid) {\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\t}\n",
                "\tedid_size = size / char_to_nib; /* COS17_R8_W4_DP_DEBUG_FIX */\n"
                "\tif (!edid_size) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tbuf_t = buf;\n"
                "\n"
                "\tif (dp_debug_get_edid_buf(debug))\n"
                "\t\tgoto bail;\n"
                "\n"
                "\tif (edid_size != debug->edid_size) {\n"
                "\t\tDP_DEBUG(\"realloc debug edid\\n\");\n"
                "\n"
                "\t\tif (debug->edid) {\n"
                "\t\t\tdevm_kfree(debug->dev, debug->edid);\n"
                "\n"
                "\t\t\tdebug->edid = devm_kzalloc(debug->dev,\n"
                "\t\t\t\t\t\tedid_size, GFP_KERNEL);\n"
                "\t\t\tif (!debug->edid) {\n"
                "\t\t\t\tdebug->edid_size = 0;\n"
                "\t\t\t\tdebug->aux->set_sim_mode(debug->aux,\n"
                "\t\t\t\t\tdebug->dp_debug.sim_mode,\n"
                "\t\t\t\t\tNULL, debug->dpcd);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\t}\n",
            ),
            (
                "\tchar offset_ch[5];\n"
                "\tu32 offset, data_len;\n",
                "\tchar offset_ch[5];\n"
                "\tu32 offset = 0, data_len;\n",
            ),
            (
                "\tif (kstrtoint(offset_ch, 16, &offset)) {\n",
                "\tif (kstrtou32(offset_ch, 16, &offset)) {\n",
            ),
            (
                "static ssize_t dp_debug_mst_mode_read(struct file *file,\n"
                "\tchar __user *user_buff, size_t count, loff_t *ppos)\n"
                "{\n"
                "\tstruct dp_debug_private *debug = file->private_data;\n"
                "\tchar buf[64];\n"
                "\tssize_t len;\n"
                "\n"
                "\tlen = scnprintf(buf, sizeof(buf),\n",
                "static ssize_t dp_debug_mst_mode_read(struct file *file,\n"
                "\tchar __user *user_buff, size_t count, loff_t *ppos)\n"
                "{\n"
                "\tstruct dp_debug_private *debug = file->private_data;\n"
                "\tchar buf[64];\n"
                "\tssize_t len;\n"
                "\n"
                "\tif (!debug)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tlen = scnprintf(buf, sizeof(buf),\n",
            ),
            (
                "static int dp_debug_check_buffer_overflow(int rc, int *max_size, int *len)\n"
                "{\n"
                "\tif (rc >= *max_size) {\n"
                "\t\tDP_ERR(\"buffer overflow\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\t*len += rc;\n"
                "\t*max_size = SZ_4K - *len;\n",
                "static int dp_debug_check_buffer_overflow(int rc, int *max_size, int *len)\n"
                "{\n"
                "\tif (rc < 0 || rc >= *max_size) {\n"
                "\t\tDP_ERR(\"buffer overflow\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\t*len += rc;\n"
                "\t*max_size -= rc;\n",
            ),
            (
                "\tif (!debug) {\n"
                "\t\tDP_ERR(\"invalid data\\n\");\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tconnector = *debug->connector;\n",
                "\tif (!debug || !debug->connector) {\n"
                "\t\tDP_ERR(\"invalid data\\n\");\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tconnector = *debug->connector;\n",
            ),
            (
                "\tc_conn = to_sde_connector(connector);\n"
                "\tc_state = to_sde_connector_state(connector->state);\n",
                "\tif (!connector->state)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tc_conn = to_sde_connector(connector);\n"
                "\tc_state = to_sde_connector_state(connector->state);\n",
            ),
            (
                "\tchar *buf = NULL;\n"
                "\tu32 len = 0;\n"
                "\tu32 max_size = SZ_4K;\n"
                "\tstruct drm_connector *connector;\n"
                "\n"
                "\tif (!debug) {\n"
                "\t\tDP_ERR(\"invalid data\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tconnector = *debug->connector;\n",
                "\tchar *buf = NULL;\n"
                "\tint len = 0;\n"
                "\tu32 max_size = SZ_4K;\n"
                "\tstruct drm_connector *connector;\n"
                "\n"
                "\tif (!debug || !debug->connector) {\n"
                "\t\tDP_ERR(\"invalid data\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tconnector = *debug->connector;\n",
            ),
            (
                "\tlen = dp_debug_print_hdr_params_to_buf(connector, buf, max_size);\n"
                "\tif (len == -EOVERFLOW) {\n"
                "\t\tkfree(buf);\n"
                "\t\treturn len;\n"
                "\t}\n"
                "\n"
                "\tlen = min_t(size_t, count, len);\n"
                "\tif (copy_to_user(user_buff, buf, len)) {\n"
                "\t\tkfree(buf);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\n"
                "\t*ppos += len;\n"
                "\tkfree(buf);\n"
                "\treturn len;\n"
                "}\n"
                "\n"
                "static ssize_t dp_debug_read_hdr_mst(struct file *file,\n"
                "\t\tchar __user *user_buff, size_t count, loff_t *ppos)\n"
                "{\n"
                "\tstruct dp_debug_private *debug = file->private_data;\n"
                "\tchar *buf = NULL;\n"
                "\tu32 len = 0, max_size = SZ_4K;\n",
                "\tlen = dp_debug_print_hdr_params_to_buf(connector, buf, max_size);\n"
                "\tif (len < 0) {\n"
                "\t\tkfree(buf);\n"
                "\t\treturn len;\n"
                "\t}\n"
                "\n"
                "\tlen = min_t(size_t, count, len);\n"
                "\tif (copy_to_user(user_buff, buf, len)) {\n"
                "\t\tkfree(buf);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\n"
                "\t*ppos += len;\n"
                "\tkfree(buf);\n"
                "\treturn len;\n"
                "}\n"
                "\n"
                "static ssize_t dp_debug_read_hdr_mst(struct file *file,\n"
                "\t\tchar __user *user_buff, size_t count, loff_t *ppos)\n"
                "{\n"
                "\tstruct dp_debug_private *debug = file->private_data;\n"
                "\tchar *buf = NULL;\n"
                "\tint len = 0;\n"
                "\tu32 max_size = SZ_4K;\n",
            ),
            (
                "\tlen = dp_debug_print_hdr_params_to_buf(connector, buf, max_size);\n"
                "\tif (len == -EOVERFLOW) {\n"
                "\t\tkfree(buf);\n"
                "\t\treturn len;\n"
                "\t}\n",
                "\tlen = dp_debug_print_hdr_params_to_buf(connector, buf, max_size);\n"
                "\tif (len < 0) {\n"
                "\t\tkfree(buf);\n"
                "\t\treturn len;\n"
                "\t}\n",
            ),
            (
                "\tif (!IS_ENABLED(CONFIG_DEBUG_FS)) {\n"
                "\t\tDP_WARN(\"Not creating debug root dir.\");\n"
                "\t\tdebug->root = NULL;\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tdebug->dp_debug.connect_notification_delay_ms =\n"
                "\t\tDEFAULT_CONNECT_NOTIFICATION_DELAY_MS;\n"
                "\tdebug->dp_debug.disconnect_delay_ms =\n"
                "\t\tDEFAULT_DISCONNECT_DELAY_MS;\n"
                "\n"
                "\tif (!IS_ENABLED(CONFIG_DEBUG_FS)) {\n"
                "\t\tDP_WARN(\"Not creating debug root dir.\");\n"
                "\t\tdebug->root = NULL;\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "error_remove_dir:\n"
                "\tdebugfs_remove_recursive(dir);\n"
                "error:\n"
                "\treturn rc;\n",
                "error_remove_dir:\n"
                "\tdebugfs_remove_recursive(dir);\n"
                "\tdebug->root = NULL;\n"
                "error:\n"
                "\treturn rc;\n",
            ),
            (
                "\tif (!in->dev || !in->panel || !in->hpd || !in->link ||\n"
                "\t    !in->catalog || !in->ctrl || !in->pll) {\n",
                "\tif (!in || !in->dev || !in->panel || !in->hpd || !in->link ||\n"
                "\t    !in->catalog || !in->ctrl || !in->pll || !in->aux || !in->parser) {\n",
            ),
            (
                "\trc = dp_debug_init(dp_debug);\n"
                "\tif (rc) {\n"
                "\t\tdevm_kfree(in->dev, debug);\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\trc = dp_debug_init(dp_debug);\n"
                "\tif (rc) {\n"
                "\t\tmutex_destroy(&debug->lock);\n"
                "\t\tdevm_kfree(in->dev, debug);\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 10. techpack/display/msm/dp/dp_display.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_display.c",
        "/* COS17_R8_W4_DP_DISPLAY_FIX */",
        "dp_display.c fix uninit panel_in, HDCP/sub-module teardown & leaks, irq==0, session_lock lifecycle, and NULL guards",
        [
            (
                "static void dp_display_hdcp_deregister_stream(struct dp_display_private *dp,\n"
                "\t\tenum dp_stream_id stream_id)\n"
                "{\n"
                "\tif (dp->hdcp.ops->deregister_streams) {\n",
                "static void dp_display_hdcp_deregister_stream(struct dp_display_private *dp,\n"
                "\t\tenum dp_stream_id stream_id)\n"
                "{\n"
                "\tif (stream_id >= DP_STREAM_MAX || !dp->active_panels[stream_id] || /* COS17_R8_W4_DP_DISPLAY_FIX */\n"
                "\t\t\t!dp->hdcp.ops)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (dp->hdcp.ops->deregister_streams) {\n",
            ),
            (
                "\tsde_hdcp_1x_deinit(dp->hdcp.dev[HDCP_VERSION_1X].fd);\n"
                "\tsde_dp_hdcp2p2_deinit(dp->hdcp.dev[HDCP_VERSION_2P2].fd);\n"
                "}\n"
                "\n"
                "static int dp_display_initialize_hdcp(struct dp_display_private *dp)\n"
                "{\n"
                "\tstruct sde_hdcp_init_data hdcp_init_data;\n"
                "\tstruct dp_parser *parser;\n"
                "\tvoid *fd;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!dp) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tparser = dp->parser;\n"
                "\n"
                "\thdcp_init_data.client_id     = HDCP_CLIENT_DP;\n"
                "\thdcp_init_data.drm_aux       = dp->aux->drm_aux;\n"
                "\thdcp_init_data.cb_data       = (void *)dp;\n"
                "\thdcp_init_data.workq         = dp->wq;\n"
                "\thdcp_init_data.sec_access    = true;\n"
                "\thdcp_init_data.notify_status = dp_display_notify_hdcp_status_cb;\n"
                "\thdcp_init_data.dp_ahb        = &parser->get_io(parser, \"dp_ahb\")->io;\n"
                "\thdcp_init_data.dp_aux        = &parser->get_io(parser, \"dp_aux\")->io;\n"
                "\thdcp_init_data.dp_link       = &parser->get_io(parser, \"dp_link\")->io;\n"
                "\thdcp_init_data.dp_p0         = &parser->get_io(parser, \"dp_p0\")->io;\n"
                "\thdcp_init_data.hdcp_io       = &parser->get_io(parser,\n"
                "\t\t\t\t\t\t\"hdcp_physical\")->io;\n",
                "\tsde_hdcp_1x_deinit(dp->hdcp.dev[HDCP_VERSION_1X].fd);\n"
                "\tdp->hdcp.dev[HDCP_VERSION_1X].fd = NULL;\n"
                "\tdp->hdcp.dev[HDCP_VERSION_1X].ops = NULL;\n"
                "\tsde_dp_hdcp2p2_deinit(dp->hdcp.dev[HDCP_VERSION_2P2].fd);\n"
                "\tdp->hdcp.dev[HDCP_VERSION_2P2].fd = NULL;\n"
                "\tdp->hdcp.dev[HDCP_VERSION_2P2].ops = NULL;\n"
                "}\n"
                "\n"
                "static int dp_display_initialize_hdcp(struct dp_display_private *dp)\n"
                "{\n"
                "\tstruct sde_hdcp_init_data hdcp_init_data = { 0 };\n"
                "\tstruct dp_parser *parser;\n"
                "\tstruct dp_io_data *dp_ahb, *dp_aux, *dp_link, *dp_p0, *hdcp_io;\n"
                "\tvoid *fd;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!dp) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tparser = dp->parser;\n"
                "\tdp_ahb = parser->get_io(parser, \"dp_ahb\");\n"
                "\tdp_aux = parser->get_io(parser, \"dp_aux\");\n"
                "\tdp_link = parser->get_io(parser, \"dp_link\");\n"
                "\tdp_p0 = parser->get_io(parser, \"dp_p0\");\n"
                "\thdcp_io = parser->get_io(parser, \"hdcp_physical\");\n"
                "\tif (!dp_ahb || !dp_aux || !dp_link || !dp_p0 || !hdcp_io) {\n"
                "\t\tDP_ERR(\"missing IO resource for HDCP\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\thdcp_init_data.client_id     = HDCP_CLIENT_DP;\n"
                "\thdcp_init_data.drm_aux       = dp->aux->drm_aux;\n"
                "\thdcp_init_data.cb_data       = (void *)dp;\n"
                "\thdcp_init_data.workq         = dp->wq;\n"
                "\thdcp_init_data.sec_access    = true;\n"
                "\thdcp_init_data.notify_status = dp_display_notify_hdcp_status_cb;\n"
                "\thdcp_init_data.dp_ahb        = &dp_ahb->io;\n"
                "\thdcp_init_data.dp_aux        = &dp_aux->io;\n"
                "\thdcp_init_data.dp_link       = &dp_link->io;\n"
                "\thdcp_init_data.dp_p0         = &dp_p0->io;\n"
                "\thdcp_init_data.hdcp_io       = &hdcp_io->io;\n",
            ),
            (
                "error:\n"
                "\tsde_hdcp_1x_deinit(dp->hdcp.dev[HDCP_VERSION_1X].fd);\n"
                "\n"
                "\treturn rc;\n",
                "error:\n"
                "\tsde_hdcp_1x_deinit(dp->hdcp.dev[HDCP_VERSION_1X].fd);\n"
                "\tdp->hdcp.dev[HDCP_VERSION_1X].fd = NULL;\n"
                "\tdp->hdcp.dev[HDCP_VERSION_1X].ops = NULL;\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\tconst unsigned long clear_mstm_ctrl_timeout_us = 100000;\n"
                "\tu8 old_mstm_ctrl;\n",
                "\tconst unsigned long clear_mstm_ctrl_timeout_us = 100000;\n"
                "\tu8 old_mstm_ctrl = 0;\n",
            ),
            (
                "\tdp->aux_switch_node = of_parse_phandle(dp->pdev->dev.of_node,\n"
                "\t\t\tphandle, 0);\n",
                "\tif (!dp->aux_switch_node)\n"
                "\t\tdp->aux_switch_node = of_parse_phandle(dp->pdev->dev.of_node,\n"
                "\t\t\t\tphandle, 0);\n",
            ),
            (
                "static void dp_display_deinit_sub_modules(struct dp_display_private *dp)\n"
                "{\n"
                "\tdp_debug_put(dp->debug);\n"
                "\tdp_hpd_put(dp->hpd);\n"
                "\tif (dp->panel)\n"
                "\t\tdp_audio_put(dp->panel->audio);\n"
                "\tdp_ctrl_put(dp->ctrl);\n"
                "\tdp_panel_put(dp->panel);\n"
                "\tdp_link_put(dp->link);\n"
                "\tdp_power_put(dp->power);\n"
                "\tdp_pll_put(dp->pll);\n"
                "\tdp_aux_put(dp->aux);\n"
                "\tdp_catalog_put(dp->catalog);\n"
                "\tdp_parser_put(dp->parser);\n"
                "\tmutex_destroy(&dp->session_lock);\n"
                "}\n",
                "static void dp_display_deinit_sub_modules(struct dp_display_private *dp)\n"
                "{\n"
                "\tdp_debug_put(dp->debug);\n"
                "\tdp->debug = NULL;\n"
                "\tdp_display_deinitialize_hdcp(dp);\n"
                "\tdp_hpd_put(dp->hpd);\n"
                "\tdp->hpd = NULL;\n"
                "\tif (dp->panel) {\n"
                "\t\tdp_audio_put(dp->panel->audio);\n"
                "\t\tdp->panel->audio = NULL;\n"
                "\t}\n"
                "\tdp_ctrl_put(dp->ctrl);\n"
                "\tdp->ctrl = NULL;\n"
                "\tdp_panel_put(dp->panel);\n"
                "\tdp->panel = NULL;\n"
                "\tdp_link_put(dp->link);\n"
                "\tdp->link = NULL;\n"
                "\tdp_power_put(dp->power);\n"
                "\tdp->power = NULL;\n"
                "\tdp_pll_put(dp->pll);\n"
                "\tdp->pll = NULL;\n"
                "\tif (dp->aux)\n"
                "\t\tdp->aux->drm_aux_deregister(dp->aux);\n"
                "\tdp_aux_put(dp->aux);\n"
                "\tdp->aux = NULL;\n"
                "\tof_node_put(dp->aux_switch_node);\n"
                "\tdp->aux_switch_node = NULL;\n"
                "\tdp_catalog_put(dp->catalog);\n"
                "\tdp->catalog = NULL;\n"
                "\tdp_parser_put(dp->parser);\n"
                "\tdp->parser = NULL;\n"
                "}\n",
            ),
            (
                "\tstruct dp_pll_in pll_in = {\n"
                "\t\t.pdev = dp->pdev,\n"
                "\t};\n"
                "\n"
                "\tmutex_init(&dp->session_lock);\n"
                "\n"
                "\tdp->parser = dp_parser_get(dp->pdev);\n",
                "\tstruct dp_pll_in pll_in = {\n"
                "\t\t.pdev = dp->pdev,\n"
                "\t};\n"
                "\n"
                "\tdp->parser = dp_parser_get(dp->pdev);\n",
            ),
            (
                "\tdp->pll = dp_pll_get(&pll_in);\n"
                "\tif (IS_ERR(dp->pll)) {\n"
                "\t\trc = PTR_ERR(dp->pll);\n"
                "\t\tDP_ERR(\"failed to initialize pll, rc = %d\\n\", rc);\n"
                "\t\tdp->pll = NULL;\n"
                "\t\tgoto error_pll;\n"
                "\t}\n",
                "\tdp->pll = dp_pll_get(&pll_in);\n"
                "\tif (IS_ERR(dp->pll)) {\n"
                "\t\trc = PTR_ERR(dp->pll);\n"
                "\t\tDP_ERR(\"failed to initialize pll, rc = %d\\n\", rc);\n"
                "\t\tdp->pll = NULL;\n"
                "\t\tgoto error_drm_aux;\n"
                "\t}\n",
            ),
            (
                "\tdp->link = dp_link_get(dev, dp->aux);\n"
                "\tif (IS_ERR(dp->link)) {\n"
                "\t\trc = PTR_ERR(dp->link);\n"
                "\t\tDP_ERR(\"failed to initialize link, rc = %d\\n\", rc);\n"
                "\t\tdp->link = NULL;\n"
                "\t\tgoto error_link;\n"
                "\t}\n",
                "\tdp->link = dp_link_get(dev, dp->aux);\n"
                "\tif (IS_ERR(dp->link)) {\n"
                "\t\trc = PTR_ERR(dp->link);\n"
                "\t\tDP_ERR(\"failed to initialize link, rc = %d\\n\", rc);\n"
                "\t\tdp->link = NULL;\n"
                "\t\tgoto error_power_client;\n"
                "\t}\n",
            ),
            (
                "error_hpd_reg:\n"
                "\tdp_debug_put(dp->debug);\n"
                "error_debug:\n"
                "\tdp_hpd_put(dp->hpd);\n"
                "error_hpd:\n"
                "\tdp_audio_put(dp->panel->audio);\n"
                "error_audio:\n"
                "\tdp_ctrl_put(dp->ctrl);\n"
                "error_ctrl:\n"
                "\tdp_panel_put(dp->panel);\n"
                "error_panel:\n"
                "\tdp_link_put(dp->link);\n"
                "error_link:\n"
                "\tdp_power_put(dp->power);\n"
                "error_power:\n"
                "\tdp_pll_put(dp->pll);\n"
                "error_pll:\n"
                "\tdp_aux_put(dp->aux);\n"
                "error_aux:\n"
                "\tdp_catalog_put(dp->catalog);\n"
                "error_catalog:\n"
                "\tdp_parser_put(dp->parser);\n"
                "error:\n"
                "\tmutex_destroy(&dp->session_lock);\n"
                "\treturn rc;\n",
                "error_hpd_reg:\n"
                "\tdp_debug_put(dp->debug);\n"
                "\tdp->debug = NULL;\n"
                "error_debug:\n"
                "\tdp_display_deinitialize_hdcp(dp);\n"
                "\tdp_hpd_put(dp->hpd);\n"
                "\tdp->hpd = NULL;\n"
                "error_hpd:\n"
                "\tdp_audio_put(dp->panel->audio);\n"
                "\tdp->panel->audio = NULL;\n"
                "error_audio:\n"
                "\tdp_ctrl_put(dp->ctrl);\n"
                "\tdp->ctrl = NULL;\n"
                "error_ctrl:\n"
                "\tdp_panel_put(dp->panel);\n"
                "\tdp->panel = NULL;\n"
                "error_panel:\n"
                "\tdp_link_put(dp->link);\n"
                "\tdp->link = NULL;\n"
                "error_power_client:\n"
                "\tdp->power->power_client_deinit(dp->power);\n"
                "error_link:\n"
                "\tdp_power_put(dp->power);\n"
                "\tdp->power = NULL;\n"
                "error_power:\n"
                "\tdp_pll_put(dp->pll);\n"
                "\tdp->pll = NULL;\n"
                "error_drm_aux:\n"
                "\tdp->aux->drm_aux_deregister(dp->aux);\n"
                "error_pll:\n"
                "\tdp_aux_put(dp->aux);\n"
                "\tdp->aux = NULL;\n"
                "error_aux:\n"
                "\tof_node_put(dp->aux_switch_node);\n"
                "\tdp->aux_switch_node = NULL;\n"
                "\tdp_catalog_put(dp->catalog);\n"
                "\tdp->catalog = NULL;\n"
                "error_catalog:\n"
                "\tdp_parser_put(dp->parser);\n"
                "\tdp->parser = NULL;\n"
                "error:\n"
                "\treturn rc;\n",
            ),
            (
                "static int dp_display_set_mode(struct dp_display *dp_display, void *panel,\n"
                "\t\tstruct dp_display_mode *mode)\n"
                "{\n"
                "\tconst u32 num_components = 3, default_bpp = 24;\n"
                "\tstruct dp_display_private *dp;\n"
                "\tstruct dp_panel *dp_panel;\n"
                "\n"
                "\tif (!dp_display || !panel) {\n",
                "static int dp_display_set_mode(struct dp_display *dp_display, void *panel,\n"
                "\t\tstruct dp_display_mode *mode)\n"
                "{\n"
                "\tconst u32 num_components = 3, default_bpp = 24;\n"
                "\tstruct dp_display_private *dp;\n"
                "\tstruct dp_panel *dp_panel;\n"
                "\n"
                "\tif (!dp_display || !panel || !mode) {\n",
            ),
            (
                "\tif (start_slot + num_slots > max_slots) {\n",
                "\tif (start_slot > max_slots || num_slots > max_slots - start_slot) {\n",
            ),
            (
                "\t\tconnector = dp_display->base_connector;\n"
                "\t\tsde_conn = to_sde_connector(connector);\n"
                "\n"
                "\t\tsde_conn->allow_bl_update = true;\n"
                "\t\tif (sde_conn->bl_device) {\n"
                "\t\t\tbl_device = sde_conn->bl_device;\n"
                "\t\t\tbl_device->props.power = FB_BLANK_UNBLANK;\n"
                "\t\t\tbl_device->props.state &= ~BL_CORE_FBBLANK;\n"
                "\t\t}\n",
                "\t\tconnector = dp_display->base_connector;\n"
                "\t\tif (connector) {\n"
                "\t\t\tsde_conn = to_sde_connector(connector);\n"
                "\t\t\tsde_conn->allow_bl_update = true;\n"
                "\t\t\tif (sde_conn->bl_device) {\n"
                "\t\t\t\tbl_device = sde_conn->bl_device;\n"
                "\t\t\t\tbl_device->props.power = FB_BLANK_UNBLANK;\n"
                "\t\t\t\tbl_device->props.state &= ~BL_CORE_FBBLANK;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "\tconnector = dp_display->base_connector;\n"
                "\tsde_conn = to_sde_connector(connector);\n"
                "\tsde_conn->color_enc_fmt = 0;\n",
                "\tconnector = dp_display->base_connector;\n"
                "\tif (!connector)\n"
                "\t\treturn;\n"
                "\tsde_conn = to_sde_connector(connector);\n"
                "\tsde_conn->color_enc_fmt = 0;\n",
            ),
            (
                "\tdp->irq = irq_of_parse_and_map(dp->pdev->dev.of_node, 0);\n"
                "\tif (dp->irq < 0) {\n"
                "\t\trc = dp->irq;\n"
                "\t\tDP_ERR(\"failed to get irq: %d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tdp->irq = irq_of_parse_and_map(dp->pdev->dev.of_node, 0);\n"
                "\tif (dp->irq <= 0) {\n"
                "\t\trc = dp->irq ? dp->irq : -EINVAL;\n"
                "\t\tDP_ERR(\"failed to get irq: %d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "static int dp_display_get_modes(struct dp_display *dp, void *panel,\n"
                "\tstruct dp_display_mode *dp_mode)\n"
                "{\n"
                "\tstruct dp_display_private *dp_display;\n"
                "\tstruct dp_panel *dp_panel;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!dp || !panel) {\n",
                "static int dp_display_get_modes(struct dp_display *dp, void *panel,\n"
                "\tstruct dp_display_mode *dp_mode)\n"
                "{\n"
                "\tstruct dp_display_private *dp_display;\n"
                "\tstruct dp_panel *dp_panel;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!dp || !panel || !dp_mode) {\n",
            ),
            (
                "\tdp_panel = panel;\n"
                "\tdp = container_of(dp_display, struct dp_display_private, dp_display);\n"
                "\tsde_conn =  to_sde_connector(dp_panel->connector);\n",
                "\tdp_panel = panel;\n"
                "\tif (!dp_panel->connector) {\n"
                "\t\tDP_ERR(\"invalid connector\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tdp = container_of(dp_display, struct dp_display_private, dp_display);\n"
                "\tsde_conn =  to_sde_connector(dp_panel->connector);\n",
            ),
            (
                "\tif (!mst_install_info->cbs->hpd || !mst_install_info->cbs->hpd_irq) {\n",
                "\tif (!mst_install_info->cbs || !mst_install_info->cbs->hpd ||\n"
                "\t\t\t!mst_install_info->cbs->hpd_irq) {\n",
            ),
            (
                "\tint rc = 0;\n"
                "\tstruct dp_panel_in panel_in;\n",
                "\tint rc = 0;\n"
                "\tstruct dp_panel_in panel_in = { 0 };\n",
            ),
            (
                "\tdp_panel->audio = dp_audio_get(dp->pdev, dp_panel, &dp->catalog->audio);\n"
                "\tif (IS_ERR(dp_panel->audio)) {\n"
                "\t\trc = PTR_ERR(dp_panel->audio);\n"
                "\t\tDP_ERR(\"[mst] failed to initialize audio, rc = %d\\n\", rc);\n"
                "\t\tdp_panel->audio = NULL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tDP_MST_DEBUG(\"dp mst connector installed. conn:%d\\n\",\n"
                "\t\t\tconnector->base.id);\n"
                "\n"
                "\tmutex_lock(&dp->debug->dp_mst_connector_list.lock);\n"
                "\n"
                "\tmst_connector = kmalloc(sizeof(struct dp_mst_connector),\n"
                "\t\t\tGFP_KERNEL);\n"
                "\tif (!mst_connector) {\n"
                "\t\tmutex_unlock(&dp->debug->dp_mst_connector_list.lock);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tdp_panel->audio = dp_audio_get(dp->pdev, dp_panel, &dp->catalog->audio);\n"
                "\tif (IS_ERR(dp_panel->audio)) {\n"
                "\t\trc = PTR_ERR(dp_panel->audio);\n"
                "\t\tDP_ERR(\"[mst] failed to initialize audio, rc = %d\\n\", rc);\n"
                "\t\tdp_panel->audio = NULL;\n"
                "\t\tdp_panel_put(dp_panel);\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tDP_MST_DEBUG(\"dp mst connector installed. conn:%d\\n\",\n"
                "\t\t\tconnector->base.id);\n"
                "\n"
                "\tmutex_lock(&dp->debug->dp_mst_connector_list.lock);\n"
                "\n"
                "\tmst_connector = kmalloc(sizeof(struct dp_mst_connector),\n"
                "\t\t\tGFP_KERNEL);\n"
                "\tif (!mst_connector) {\n"
                "\t\tmutex_unlock(&dp->debug->dp_mst_connector_list.lock);\n"
                "\t\tdp_audio_put(dp_panel->audio);\n"
                "\t\tdp_panel->audio = NULL;\n"
                "\t\tdp_panel_put(dp_panel);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "\tif (!connector || !mst_conn) {\n",
                "\tif (!dp_display || !connector || !mst_conn) {\n",
            ),
            (
                "static int dp_display_update_pps(struct dp_display *dp_display,\n"
                "\t\tstruct drm_connector *connector, char *pps_cmd)\n"
                "{\n"
                "\tstruct sde_connector *sde_conn;\n"
                "\tstruct dp_panel *dp_panel;\n"
                "\tstruct dp_display_private *dp;\n"
                "\n"
                "\tdp = container_of(dp_display, struct dp_display_private, dp_display);\n",
                "static int dp_display_update_pps(struct dp_display *dp_display,\n"
                "\t\tstruct drm_connector *connector, char *pps_cmd)\n"
                "{\n"
                "\tstruct sde_connector *sde_conn;\n"
                "\tstruct dp_panel *dp_panel;\n"
                "\tstruct dp_display_private *dp;\n"
                "\n"
                "\tif (!dp_display || !connector) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdp = container_of(dp_display, struct dp_display_private, dp_display);\n",
            ),
            (
                "static int dp_display_edp_detect(struct dp_display *dp_display)\n"
                "{\n"
                "\tstruct device *dev;\n"
                "\tstruct dp_display_private *dp;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tdp = container_of(dp_display, struct dp_display_private, dp_display);\n",
                "static int dp_display_edp_detect(struct dp_display *dp_display)\n"
                "{\n"
                "\tstruct device *dev;\n"
                "\tstruct dp_display_private *dp;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!dp_display)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdp = container_of(dp_display, struct dp_display_private, dp_display);\n",
            ),
            (
                "\tinit_completion(&dp->notification_comp);\n"
                "\tinit_completion(&dp->attention_comp);\n"
                "\tinit_completion(&dp->res_init_comp);\n",
                "\tinit_completion(&dp->notification_comp);\n"
                "\tinit_completion(&dp->attention_comp);\n"
                "\tinit_completion(&dp->res_init_comp);\n"
                "\tmutex_init(&dp->session_lock);\n",
            ),
            (
                "\trc = component_add(&pdev->dev, &dp_display_comp_ops);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"component add failed, rc=%d\\n\", rc);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "error:\n"
                "\tdevm_kfree(&pdev->dev, dp);\n",
                "\trc = component_add(&pdev->dev, &dp_display_comp_ops);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"component add failed, rc=%d\\n\", rc);\n"
                "\t\tg_dp_display[index] = NULL;\n"
                "\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t\tif (dp->wq)\n"
                "\t\t\tdestroy_workqueue(dp->wq);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "error:\n"
                "\tmutex_destroy(&dp->session_lock);\n"
                "\tdevm_kfree(&pdev->dev, dp);\n",
            ),
            (
                "\tif (!dp_display) {\n"
                "\t\tDP_DEBUG(\"dp display not initialized\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdp = container_of(dp_display, struct dp_display_private, dp_display);\n"
                "\n"
                "\tdp_info->cell_idx = dp->cell_idx;\n"
                "\tdp_info->intf_idx[0] = dp->intf_idx[0];\n"
                "\tfor (i = 1; i < dp->stream_cnt; i++)\n"
                "\t\tdp_info->intf_idx[i] = dp->intf_idx[i];\n",
                "\tif (!dp_display || !dp_info) {\n"
                "\t\tDP_DEBUG(\"dp display not initialized\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdp = container_of(dp_display, struct dp_display_private, dp_display);\n"
                "\n"
                "\tdp_info->cell_idx = dp->cell_idx;\n"
                "\tdp_info->intf_idx[0] = dp->intf_idx[0];\n"
                "\tfor (i = 1; i < min_t(u32, dp->stream_cnt, DP_STREAM_MAX); i++)\n"
                "\t\tdp_info->intf_idx[i] = dp->intf_idx[i];\n",
            ),
            (
                "static int dp_display_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct dp_display_private *dp;\n"
                "\n"
                "\tif (!pdev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdp = platform_get_drvdata(pdev);\n"
                "\n"
                "\tdp_display_deinit_sub_modules(dp);\n"
                "\n"
                "\tif (dp->wq)\n"
                "\t\tdestroy_workqueue(dp->wq);\n"
                "\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tdevm_kfree(&pdev->dev, dp);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "static int dp_display_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct dp_display_private *dp;\n"
                "\tint i;\n"
                "\n"
                "\tif (!pdev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdp = platform_get_drvdata(pdev);\n"
                "\tif (!dp)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (i = 0; i < MAX_DP_ACTIVE_DISPLAY; i++) {\n"
                "\t\tif (g_dp_display[i] == &dp->dp_display)\n"
                "\t\t\tg_dp_display[i] = NULL;\n"
                "\t}\n"
                "\n"
                "\tdp_debug_put(dp->debug);\n"
                "\tdp->debug = NULL;\n"
                "\tdp_hpd_put(dp->hpd);\n"
                "\tdp->hpd = NULL;\n"
                "\n"
                "\tif (dp->wq) {\n"
                "\t\tdestroy_workqueue(dp->wq);\n"
                "\t\tdp->wq = NULL;\n"
                "\t}\n"
                "\n"
                "\tdp_display_deinit_sub_modules(dp);\n"
                "\tmutex_destroy(&dp->session_lock);\n"
                "\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tdevm_kfree(&pdev->dev, dp);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\tdp = dev_get_drvdata(dev);\n"
                "\n"
                "\tSDE_EVT32_EXTERNAL(SDE_EVTLOG_FUNC_ENTRY);\n"
                "\tmutex_lock(&dp->session_lock);\n"
                "\tdp_display_set_mst_state(&dp->dp_display, PM_SUSPEND);\n"
                "\n"
                "\t/*\n"
                "\t * There are a few instances where the DP is hotplugged when the device\n"
                "\t * is in PM suspend state. After hotplug, it is observed the device\n"
                "\t * enters and exits the PM suspend multiple times while aux transactions\n"
                "\t * are taking place. This may sometimes cause an unclocked register\n"
                "\t * access error. So, abort aux transactions when such a situation\n"
                "\t * arises i.e. when DP is connected but display not enabled yet.\n"
                "\t */\n"
                "\tif (dp_display_state_is(DP_STATE_CONNECTED) &&\n"
                "\t\t\t!dp_display_state_is(DP_STATE_ENABLED)) {\n"
                "\t\tdp->aux->abort(dp->aux, true);\n"
                "\t\tdp->ctrl->abort(dp->ctrl, true);\n"
                "\t}\n",
                "\tdp = dev_get_drvdata(dev);\n"
                "\tif (!dp)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tSDE_EVT32_EXTERNAL(SDE_EVTLOG_FUNC_ENTRY);\n"
                "\tmutex_lock(&dp->session_lock);\n"
                "\tdp_display_set_mst_state(&dp->dp_display, PM_SUSPEND);\n"
                "\n"
                "\t/*\n"
                "\t * There are a few instances where the DP is hotplugged when the device\n"
                "\t * is in PM suspend state. After hotplug, it is observed the device\n"
                "\t * enters and exits the PM suspend multiple times while aux transactions\n"
                "\t * are taking place. This may sometimes cause an unclocked register\n"
                "\t * access error. So, abort aux transactions when such a situation\n"
                "\t * arises i.e. when DP is connected but display not enabled yet.\n"
                "\t */\n"
                "\tif (dp_display_state_is(DP_STATE_CONNECTED) &&\n"
                "\t\t\t!dp_display_state_is(DP_STATE_ENABLED)) {\n"
                "\t\tif (dp->aux)\n"
                "\t\t\tdp->aux->abort(dp->aux, true);\n"
                "\t\tif (dp->ctrl)\n"
                "\t\t\tdp->ctrl->abort(dp->ctrl, true);\n"
                "\t}\n",
            ),
            (
                "\tdp = dev_get_drvdata(dev);\n"
                "\n"
                "\tSDE_EVT32_EXTERNAL(SDE_EVTLOG_FUNC_ENTRY);\n"
                "\tmutex_lock(&dp->session_lock);\n"
                "\tdp_display_set_mst_state(&dp->dp_display, PM_DEFAULT);\n"
                "\n"
                "\t/*\n"
                "\t * There are multiple PM suspend entry and exits observed before\n"
                "\t * the connect uevent is issued to userspace. The aux transactions are\n"
                "\t * aborted during PM suspend entry in dp_pm_prepare to prevent unclocked\n"
                "\t * register access. On PM suspend exit, there will be no host_init call\n"
                "\t * to reset the abort flags for ctrl and aux incase DP is connected\n"
                "\t * but display not enabled. So, resetting abort flags for aux and ctrl.\n"
                "\t */\n"
                "\tif (dp_display_state_is(DP_STATE_CONNECTED) &&\n"
                "\t\t\t!dp_display_state_is(DP_STATE_ENABLED)) {\n"
                "\t\tdp->aux->abort(dp->aux, false);\n"
                "\t\tdp->ctrl->abort(dp->ctrl, false);\n"
                "\t}\n",
                "\tdp = dev_get_drvdata(dev);\n"
                "\tif (!dp)\n"
                "\t\treturn;\n"
                "\n"
                "\tSDE_EVT32_EXTERNAL(SDE_EVTLOG_FUNC_ENTRY);\n"
                "\tmutex_lock(&dp->session_lock);\n"
                "\tdp_display_set_mst_state(&dp->dp_display, PM_DEFAULT);\n"
                "\n"
                "\t/*\n"
                "\t * There are multiple PM suspend entry and exits observed before\n"
                "\t * the connect uevent is issued to userspace. The aux transactions are\n"
                "\t * aborted during PM suspend entry in dp_pm_prepare to prevent unclocked\n"
                "\t * register access. On PM suspend exit, there will be no host_init call\n"
                "\t * to reset the abort flags for ctrl and aux incase DP is connected\n"
                "\t * but display not enabled. So, resetting abort flags for aux and ctrl.\n"
                "\t */\n"
                "\tif (dp_display_state_is(DP_STATE_CONNECTED) &&\n"
                "\t\t\t!dp_display_state_is(DP_STATE_ENABLED)) {\n"
                "\t\tif (dp->aux)\n"
                "\t\t\tdp->aux->abort(dp->aux, false);\n"
                "\t\tif (dp->ctrl)\n"
                "\t\t\tdp->ctrl->abort(dp->ctrl, false);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 11. techpack/display/msm/dp/dp_drm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_drm.c",
        "/* COS17_R8_W4_DP_DRM_FIX */",
        "dp_drm.c fix bridge leak/OOB, NULL dp/panel/state checks, and MODE_ERROR int return",
        [
            (
                "\tif (!bridge->dp_panel) {\n"
                "\t\tDP_ERR(\"Invalid dp_panel\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* By this point mode should have been validated through mode_fixup */\n"
                "\trc = dp->set_mode(dp, bridge->dp_panel, &bridge->dp_mode);\n",
                "\tif (!dp || !bridge->dp_panel) { /* COS17_R8_W4_DP_DRM_FIX */\n"
                "\t\tDP_ERR(\"Invalid dp or dp_panel\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* By this point mode should have been validated through mode_fixup */\n"
                "\trc = dp->set_mode(dp, bridge->dp_panel, &bridge->dp_mode);\n",
            ),
            (
                "\tdp = bridge->display;\n"
                "\n"
                "\trc = dp->post_enable(dp, bridge->dp_panel);\n",
                "\tdp = bridge->display;\n"
                "\tif (!dp) {\n"
                "\t\tDP_ERR(\"Invalid dp_display\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\trc = dp->post_enable(dp, bridge->dp_panel);\n",
            ),
            (
                "\tdp = bridge->display;\n"
                "\n"
                "\trc = dp->disable(dp, bridge->dp_panel);\n",
                "\tdp = bridge->display;\n"
                "\tif (!dp) {\n"
                "\t\tDP_ERR(\"Invalid dp_display\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\trc = dp->disable(dp, bridge->dp_panel);\n",
            ),
            (
                "\tdp = bridge->display;\n"
                "\n"
                "\tdp->convert_to_dp_mode(dp, bridge->dp_panel, adjusted_mode,\n",
                "\tdp = bridge->display;\n"
                "\tif (!dp) {\n"
                "\t\tDP_ERR(\"Invalid dp_display\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tdp->convert_to_dp_mode(dp, bridge->dp_panel, adjusted_mode,\n",
            ),
            (
                "\tdp = bridge->display;\n"
                "\n"
                "\tdp->convert_to_dp_mode(dp, bridge->dp_panel, mode, &dp_mode);\n",
                "\tdp = bridge->display;\n"
                "\tif (!dp) {\n"
                "\t\tDP_ERR(\"Invalid dp_display\\n\");\n"
                "\t\tret = false;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tdp->convert_to_dp_mode(dp, bridge->dp_panel, mode, &dp_mode);\n",
            ),
            (
                "\tif (!sde_conn->drv_panel) {\n"
                "\t\tDP_ERR(\"invalid dp panel\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn dp_display->set_colorspace(dp_display,\n"
                "\t\tsde_conn->drv_panel, connector->state->colorspace);\n",
                "\tif (!sde_conn->drv_panel || !connector->state) {\n"
                "\t\tDP_ERR(\"invalid dp panel or state\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn dp_display->set_colorspace(dp_display,\n"
                "\t\tsde_conn->drv_panel, connector->state->colorspace);\n",
            ),
            (
                "\tif (!dp_display || !connector)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdp_display->base_connector = connector;\n"
                "\tdp_display->bridge->connector = connector;\n",
                "\tif (!dp_display || !connector || !dp_display->bridge)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdp_display->base_connector = connector;\n"
                "\tdp_display->bridge->connector = connector;\n",
            ),
            (
                "\tsde_conn = to_sde_connector(connector);\n"
                "\tdp_panel = sde_conn->drv_panel;\n"
                "\tpriv = connector->dev->dev_private;\n",
                "\tsde_conn = to_sde_connector(connector);\n"
                "\tdp_panel = sde_conn->drv_panel;\n"
                "\tif (!dp_panel) {\n"
                "\t\tDP_ERR(\"invalid dp panel\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tpriv = connector->dev->dev_private;\n",
            ),
            (
                "\tstruct dp_display *dp_display = display;\n"
                "\tconst char *display_type = NULL;\n"
                "\n"
                "\tdp_display->get_display_type(dp_display, &display_type);\n"
                "\tsde_kms_info_add_keystr(info, \"display type\", display_type);\n",
                "\tstruct dp_display *dp_display = display;\n"
                "\tconst char *display_type = NULL;\n"
                "\n"
                "\tif (!dp_display || !info)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdp_display->get_display_type(dp_display, &display_type);\n"
                "\tif (display_type)\n"
                "\t\tsde_kms_info_add_keystr(info, \"display type\", display_type);\n",
            ),
            (
                "\tbridge = kzalloc(sizeof(*bridge), GFP_KERNEL);\n"
                "\tif (!bridge) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdev = display->drm_dev;\n"
                "\tbridge->display = display;\n"
                "\tbridge->base.funcs = &dp_bridge_ops;\n"
                "\tbridge->base.encoder = encoder;\n"
                "\n"
                "\tpriv = dev->dev_private;\n"
                "\n"
                "\trc = drm_bridge_attach(encoder, &bridge->base, NULL);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"failed to attach bridge, rc=%d\\n\", rc);\n"
                "\t\tgoto error_free_bridge;\n"
                "\t}\n"
                "\n"
                "\trc = display->request_irq(display);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"request_irq failed, rc=%d\\n\", rc);\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tif (!display || !encoder || !display->drm_dev ||\n"
                "\t\t\t!display->drm_dev->dev_private) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdev = display->drm_dev;\n"
                "\tpriv = dev->dev_private;\n"
                "\tif (priv->num_bridges >= ARRAY_SIZE(priv->bridges)) {\n"
                "\t\tDP_ERR(\"max bridges reached\\n\");\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tbridge = kzalloc(sizeof(*bridge), GFP_KERNEL);\n"
                "\tif (!bridge) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tbridge->display = display;\n"
                "\tbridge->base.funcs = &dp_bridge_ops;\n"
                "\tbridge->base.encoder = encoder;\n"
                "\n"
                "\trc = drm_bridge_attach(encoder, &bridge->base, NULL);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"failed to attach bridge, rc=%d\\n\", rc);\n"
                "\t\tgoto error_free_bridge;\n"
                "\t}\n"
                "\n"
                "\trc = display->request_irq(display);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"request_irq failed, rc=%d\\n\", rc);\n"
                "\t\tbridge->base.dev = NULL;\n"
                "\t\tbridge->base.encoder = NULL;\n"
                "\t\tencoder->bridge = NULL;\n"
                "\t\tgoto error_free_bridge;\n"
                "\t}\n",
            ),
            (
                "void dp_drm_bridge_deinit(void *data)\n"
                "{\n"
                "\tstruct dp_display *display = data;\n"
                "\tstruct dp_bridge *bridge = display->bridge;\n"
                "\n"
                "\tif (bridge && bridge->base.encoder)\n"
                "\t\tbridge->base.encoder->bridge = NULL;\n"
                "\n"
                "\tkfree(bridge);\n"
                "}\n",
                "void dp_drm_bridge_deinit(void *data)\n"
                "{\n"
                "\tstruct dp_display *display = data;\n"
                "\tstruct dp_bridge *bridge;\n"
                "\n"
                "\tif (!display)\n"
                "\t\treturn;\n"
                "\n"
                "\tbridge = display->bridge;\n"
                "\tif (bridge && bridge->base.encoder)\n"
                "\t\tbridge->base.encoder->bridge = NULL;\n"
                "\n"
                "\tkfree(bridge);\n"
                "\tdisplay->bridge = NULL;\n"
                "}\n",
            ),
            (
                "\tsde_conn = to_sde_connector(connector);\n"
                "\tif (!sde_conn->drv_panel) {\n"
                "\t\tDP_ERR(\"invalid dp panel\\n\");\n"
                "\t\treturn MODE_ERROR;\n"
                "\t}\n"
                "\n"
                "\tdp_disp = display;\n"
                "\treturn dp_disp->update_pps(dp_disp, connector, pps_cmd);\n",
                "\tsde_conn = to_sde_connector(connector);\n"
                "\tif (!sde_conn->drv_panel) {\n"
                "\t\tDP_ERR(\"invalid dp panel\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdp_disp = display;\n"
                "\treturn dp_disp->update_pps(dp_disp, connector, pps_cmd);\n",
            ),
            (
                "\tbase_conn = dp_display->base_connector;\n"
                "\n"
                "\t/*\n"
                "\t * Create the property on the base connector during probe time and then\n",
                "\tbase_conn = dp_display->base_connector;\n"
                "\tif (!base_conn) {\n"
                "\t\tDP_ERR(\"invalid base connector\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * Create the property on the base connector during probe time and then\n",
            ),
        ],
    )

    # =========================================================================
    # 12. techpack/display/msm/dp/dp_gpio_hpd.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_gpio_hpd.c",
        "/* COS17_R8_W4_DP_GPIO_HPD_FIX */",
        "dp_gpio_hpd.c cancel pending delayed work before freeing gpio_hpd",
        [
            (
                "\tgpio_hpd = container_of(dp_hpd, struct dp_gpio_hpd_private, base);\n"
                "\n"
                "\tgpio_free(gpio_hpd->gpio_cfg.gpio);\n"
                "\tdevm_kfree(gpio_hpd->dev, gpio_hpd);\n",
                "\tgpio_hpd = container_of(dp_hpd, struct dp_gpio_hpd_private, base); /* COS17_R8_W4_DP_GPIO_HPD_FIX */\n"
                "\n"
                "\tcancel_delayed_work_sync(&gpio_hpd->work);\n"
                "\tgpio_free(gpio_hpd->gpio_cfg.gpio);\n"
                "\tdevm_kfree(gpio_hpd->dev, gpio_hpd);\n",
            ),
        ],
    )

    # =========================================================================
    # 13. techpack/display/msm/dp/dp_hdcp2p2.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_hdcp2p2.c",
        "/* COS17_R8_W4_DP_HDCP2P2_FIX */",
        "dp_hdcp2p2.c fix message array OOB, negative AUX size overflow, callback/thread UAF, and NULL guards",
        [
            (
                "\tnum_messages = data->message_data->num_messages;\n"
                "\tctrl->total_message_length = 0; /* Total length of all messages */\n",
                "\tnum_messages = data->message_data->num_messages; /* COS17_R8_W4_DP_HDCP2P2_FIX */\n"
                "\tif (num_messages > ARRAY_SIZE(data->message_data->messages)) {\n"
                "\t\tDP_ERR(\"invalid num_messages:%u\\n\", num_messages);\n"
                "\t\tmutex_unlock(&ctrl->msg_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tctrl->total_message_length = 0; /* Total length of all messages */\n",
            ),
            (
                "static void dp_hdcp2p2_set_interrupts(struct dp_hdcp2p2_ctrl *ctrl, bool enable)\n"
                "{\n"
                "\tvoid __iomem *base = ctrl->init_data.dp_ahb->base;\n"
                "\tstruct dp_hdcp2p2_interrupts *intr = ctrl->intr;\n"
                "\n"
                "\tif (atomic_read(&ctrl->abort))\n"
                "\t\treturn;\n",
                "static void dp_hdcp2p2_set_interrupts(struct dp_hdcp2p2_ctrl *ctrl, bool enable)\n"
                "{\n"
                "\tvoid __iomem *base;\n"
                "\tstruct dp_hdcp2p2_interrupts *intr;\n"
                "\n"
                "\tif (!ctrl || !ctrl->init_data.dp_ahb || !ctrl->init_data.dp_ahb->base)\n"
                "\t\treturn;\n"
                "\n"
                "\tbase = ctrl->init_data.dp_ahb->base;\n"
                "\tintr = ctrl->intr;\n"
                "\n"
                "\tif (atomic_read(&ctrl->abort))\n"
                "\t\treturn;\n",
            ),
            (
                "\tif (!buf) {\n"
                "\t\tDP_ERR(\"invalid request buffer\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n",
                "\tif (!buf || size <= 0) {\n"
                "\t\tDP_ERR(\"invalid request buffer/size\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n",
            ),
            (
                "\tint const max_size = 16;\n"
                "\tint rc = 0, write_size = 0, bytes_written = 0;\n"
                "\n"
                "\tDP_DEBUG(\"offset(0x%x), size(%d)\\n\", offset, size);\n",
                "\tint const max_size = 16;\n"
                "\tint rc = 0, write_size = 0, bytes_written = 0;\n"
                "\n"
                "\tif (!buf || size <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tDP_DEBUG(\"offset(0x%x), size(%d)\\n\", offset, size);\n",
            ),
            (
                "\tif (bytes_read != bytes_to_read) {\n"
                "\t\tDP_ERR(\"cp irq read failed\\n\");\n"
                "\t\trc = bytes_read;\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tif (bytes_read != bytes_to_read) {\n"
                "\t\tDP_ERR(\"cp irq read failed\\n\");\n"
                "\t\trc = (bytes_read < 0) ? bytes_read : -EIO;\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\t\tif (bytes_read != bytes_to_read) {\n"
                "\t\t\tDP_ERR(\"rxstatus read failed\\n\");\n"
                "\t\t\trc = bytes_read;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n",
                "\t\tif (bytes_read != bytes_to_read) {\n"
                "\t\t\tDP_ERR(\"rxstatus read failed\\n\");\n"
                "\t\t\trc = (bytes_read < 0) ? bytes_read : -EIO;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n",
            ),
            (
                "\tDP_DEBUG(\"Checking sink capability\\n\");\n"
                "\n"
                "\tbytes_read = drm_dp_dpcd_read(ctrl->init_data.drm_aux,\n",
                "\tif (!ctrl)\n"
                "\t\treturn false;\n"
                "\n"
                "\tDP_DEBUG(\"Checking sink capability\\n\");\n"
                "\n"
                "\tbytes_read = drm_dp_dpcd_read(ctrl->init_data.drm_aux,\n",
            ),
            (
                "\tsde_hdcp_2x_deregister(ctrl->lib_ctx);\n"
                "\n"
                "\tkthread_stop(ctrl->thread);\n"
                "\n"
                "\tmutex_destroy(&ctrl->mutex);\n",
                "\tif (IS_ENABLED(CONFIG_HDCP_QSEECOM))\n"
                "\t\tmsm_hdcp_register_cb(ctrl->init_data.msm_hdcp_dev, NULL, NULL);\n"
                "\n"
                "\tif (ctrl->thread)\n"
                "\t\tkthread_stop(ctrl->thread);\n"
                "\n"
                "\tsde_hdcp_2x_deregister(ctrl->lib_ctx);\n"
                "\n"
                "\tmutex_destroy(&ctrl->mutex);\n",
            ),
            (
                "static void dp_hdcp2p2_abort(void *input, bool abort)\n"
                "{\n"
                "\tstruct dp_hdcp2p2_ctrl *ctrl = input;\n"
                "\n"
                "\tatomic_set(&ctrl->abort, abort);\n"
                "}\n",
                "static void dp_hdcp2p2_abort(void *input, bool abort)\n"
                "{\n"
                "\tstruct dp_hdcp2p2_ctrl *ctrl = input;\n"
                "\n"
                "\tif (!ctrl)\n"
                "\t\treturn;\n"
                "\n"
                "\tatomic_set(&ctrl->abort, abort);\n"
                "}\n",
            ),
            (
                "\tif (IS_ERR(ctrl->thread)) {\n"
                "\t\tDP_ERR(\"unable to start DP hdcp2p2 thread\\n\");\n"
                "\t\trc = PTR_ERR(ctrl->thread);\n"
                "\t\tctrl->thread = NULL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\treturn ctrl;\n"
                "error:\n"
                "\tkfree(ctrl);\n"
                "\treturn ERR_PTR(rc);\n"
                "}\n"
                "\n"
                "struct sde_hdcp_ops *sde_dp_hdcp2p2_get(void *input)\n"
                "{\n"
                "\treturn ((struct dp_hdcp2p2_ctrl *)input)->ops;\n"
                "}\n",
                "\tif (IS_ERR(ctrl->thread)) {\n"
                "\t\tDP_ERR(\"unable to start DP hdcp2p2 thread\\n\");\n"
                "\t\trc = PTR_ERR(ctrl->thread);\n"
                "\t\tctrl->thread = NULL;\n"
                "\t\tif (IS_ENABLED(CONFIG_HDCP_QSEECOM))\n"
                "\t\t\tmsm_hdcp_register_cb(init_data->msm_hdcp_dev, NULL, NULL);\n"
                "\t\tsde_hdcp_2x_deregister(ctrl->lib_ctx);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\treturn ctrl;\n"
                "error:\n"
                "\tmutex_destroy(&ctrl->mutex);\n"
                "\tmutex_destroy(&ctrl->msg_lock);\n"
                "\tkfree(ctrl);\n"
                "\treturn ERR_PTR(rc);\n"
                "}\n"
                "\n"
                "struct sde_hdcp_ops *sde_dp_hdcp2p2_get(void *input)\n"
                "{\n"
                "\tif (!input)\n"
                "\t\treturn NULL;\n"
                "\treturn ((struct dp_hdcp2p2_ctrl *)input)->ops;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 14. techpack/display/msm/dp/dp_hpd.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_hpd.c",
        "/* COS17_R8_W4_DP_HPD_FIX */",
        "dp_hpd.c validate dev/parser/cb before dereferencing parser",
        [
            (
                "\tstruct dp_hpd *dp_hpd;\n"
                "\n"
                "\tif (parser->no_aux_switch && parser->lphw_hpd) {\n",
                "\tstruct dp_hpd *dp_hpd; /* COS17_R8_W4_DP_HPD_FIX */\n"
                "\n"
                "\tif (!dev || !parser || !cb) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n"
                "\n"
                "\tif (parser->no_aux_switch && parser->lphw_hpd) {\n",
            ),
        ],
    )

    # =========================================================================
    # 15. techpack/display/msm/dp/dp_link.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_link.c",
        "/* COS17_R8_W4_DP_LINK_FIX */",
        "dp_link.c fix signed/unsigned AUX error check, audio period return, stack len bounds, and lane bounds",
        [
            (
                "\treq->test_audio_period_ch_8 = ret;\n"
                "\tDP_DEBUG(\"test_audio_period_ch_8 = 0x%x\\n\", ret);\n"
                "exit:\n"
                "\treturn ret;\n",
                "\treq->test_audio_period_ch_8 = ret; /* COS17_R8_W4_DP_LINK_FIX */\n"
                "\tDP_DEBUG(\"test_audio_period_ch_8 = 0x%x\\n\", ret);\n"
                "\tret = 0;\n"
                "exit:\n"
                "\treturn ret;\n",
            ),
            (
                "static int dp_link_parse_timing_params1(struct dp_link_private *link,\n"
                "\tint const addr, int const len, u32 *val)\n"
                "{\n"
                "\tu8 bp[2];\n"
                "\tint rlen;\n"
                "\n"
                "\tif (len < 2)\n"
                "\t\treturn -EINVAL;\n",
                "static int dp_link_parse_timing_params1(struct dp_link_private *link,\n"
                "\tint const addr, int const len, u32 *val)\n"
                "{\n"
                "\tu8 bp[2];\n"
                "\tint rlen;\n"
                "\n"
                "\tif (len != sizeof(bp))\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "static int dp_link_parse_timing_params2(struct dp_link_private *link,\n"
                "\tint const addr, int const len, u32 *val1, u32 *val2)\n"
                "{\n"
                "\tu8 bp[2];\n"
                "\tint rlen;\n"
                "\n"
                "\tif (len < 2)\n"
                "\t\treturn -EINVAL;\n",
                "static int dp_link_parse_timing_params2(struct dp_link_private *link,\n"
                "\tint const addr, int const len, u32 *val1, u32 *val2)\n"
                "{\n"
                "\tu8 bp[2];\n"
                "\tint rlen;\n"
                "\n"
                "\tif (len != sizeof(bp))\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tint rlen;\n"
                "\tu32 const param_len = 0x1;\n",
                "\tint rlen;\n"
                "\tint const param_len = 0x1;\n",
            ),
            (
                "\tif (!dp_link) {\n"
                "\t\tDP_ERR(\"invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tlink = container_of(dp_link, struct dp_link_private, dp_link);\n"
                "\n"
                "\tif (enable)\n"
                "\t\tret = drm_dp_link_power_down(link->aux->drm_aux, link_info);\n",
                "\tif (!dp_link || !link_info) {\n"
                "\t\tDP_ERR(\"invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tlink = container_of(dp_link, struct dp_link_private, dp_link);\n"
                "\n"
                "\tif (enable)\n"
                "\t\tret = drm_dp_link_power_down(link->aux->drm_aux, link_info);\n",
            ),
            (
                "static int dp_link_process_link_status_update(struct dp_link_private *link)\n"
                "{\n"
                "\tbool channel_eq_done = drm_dp_channel_eq_ok(link->link_status,\n"
                "\t\t\tlink->dp_link.link_params.lane_count);\n"
                "\tbool clock_recovery_done = drm_dp_clock_recovery_ok(link->link_status,\n"
                "\t\t\tlink->dp_link.link_params.lane_count);\n",
                "static int dp_link_process_link_status_update(struct dp_link_private *link)\n"
                "{\n"
                "\tu32 lane_count = min_t(u32, link->dp_link.link_params.lane_count, 4);\n"
                "\tbool channel_eq_done = drm_dp_channel_eq_ok(link->link_status,\n"
                "\t\t\tlane_count);\n"
                "\tbool clock_recovery_done = drm_dp_clock_recovery_ok(link->link_status,\n"
                "\t\t\tlane_count);\n",
            ),
            (
                "\tint i;\n"
                "\tint max = 0;\n"
                "\tu8 data;\n"
                "\tstruct dp_link_private *link;\n"
                "\tu8 buf[8] = {0}, offset = 0;\n"
                "\n"
                "\tif (!dp_link) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tlink = container_of(dp_link, struct dp_link_private, dp_link);\n"
                "\n"
                "\t/* use the max level across lanes */\n"
                "\tfor (i = 0; i < dp_link->link_params.lane_count; i++) {\n",
                "\tint i;\n"
                "\tint max = 0;\n"
                "\tu32 lane_count;\n"
                "\tu8 data;\n"
                "\tstruct dp_link_private *link;\n"
                "\tu8 buf[8] = {0}, offset = 0;\n"
                "\n"
                "\tif (!dp_link || !link_status) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tlink = container_of(dp_link, struct dp_link_private, dp_link);\n"
                "\tlane_count = min_t(u32, dp_link->link_params.lane_count, 4);\n"
                "\n"
                "\t/* use the max level across lanes */\n"
                "\tfor (i = 0; i < lane_count; i++) {\n",
            ),
            (
                "\t/* use the max level across lanes */\n"
                "\tmax = 0;\n"
                "\tfor (i = 0; i < dp_link->link_params.lane_count; i++) {\n",
                "\t/* use the max level across lanes */\n"
                "\tmax = 0;\n"
                "\tfor (i = 0; i < lane_count; i++) {\n",
            ),
        ],
    )

    # =========================================================================
    # 16. techpack/display/msm/dp/dp_lphw_hpd.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_lphw_hpd.c",
        "/* COS17_R8_W4_DP_LPHW_HPD_FIX */",
        "dp_lphw_hpd.c check catalog, unwind gpio_request on WQ error, and destroy workqueue in put",
        [
            (
                "\tif (!dev || !parser || !cb) {\n"
                "\t\tDP_ERR(\"invalid device\\n\");\n",
                "\tif (!dev || !parser || !catalog || !cb) { /* COS17_R8_W4_DP_LPHW_HPD_FIX */\n"
                "\t\tDP_ERR(\"invalid device\\n\");\n",
            ),
            (
                "\trc = dp_lphw_hpd_create_workqueue(lphw_hpd);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"Failed to create a dp_hpd workqueue\\n\");\n"
                "\t\tgoto gpio_error;\n"
                "\t}\n",
                "\trc = dp_lphw_hpd_create_workqueue(lphw_hpd);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"Failed to create a dp_hpd workqueue\\n\");\n"
                "\t\tgoto wq_error;\n"
                "\t}\n",
            ),
            (
                "gpio_error:\n"
                "\tdevm_kfree(dev, lphw_hpd);\n"
                "error:\n"
                "\treturn ERR_PTR(rc);\n"
                "}\n"
                "\n"
                "void dp_lphw_hpd_put(struct dp_hpd *dp_hpd)\n"
                "{\n"
                "\tstruct dp_lphw_hpd_private *lphw_hpd;\n"
                "\n"
                "\tif (!dp_hpd)\n"
                "\t\treturn;\n"
                "\n"
                "\tlphw_hpd = container_of(dp_hpd, struct dp_lphw_hpd_private, base);\n"
                "\n"
                "\tdp_lphw_hpd_deinit(lphw_hpd);\n"
                "\tgpio_free(lphw_hpd->gpio_cfg.gpio);\n"
                "\tdevm_kfree(lphw_hpd->dev, lphw_hpd);\n"
                "}\n",
                "wq_error:\n"
                "\tgpio_free(lphw_hpd->gpio_cfg.gpio);\n"
                "gpio_error:\n"
                "\tdevm_kfree(dev, lphw_hpd);\n"
                "error:\n"
                "\treturn ERR_PTR(rc);\n"
                "}\n"
                "\n"
                "void dp_lphw_hpd_put(struct dp_hpd *dp_hpd)\n"
                "{\n"
                "\tstruct dp_lphw_hpd_private *lphw_hpd;\n"
                "\n"
                "\tif (!dp_hpd)\n"
                "\t\treturn;\n"
                "\n"
                "\tlphw_hpd = container_of(dp_hpd, struct dp_lphw_hpd_private, base);\n"
                "\n"
                "\tdp_lphw_hpd_deinit(lphw_hpd);\n"
                "\tif (lphw_hpd->connect_wq) {\n"
                "\t\tdestroy_workqueue(lphw_hpd->connect_wq);\n"
                "\t\tlphw_hpd->connect_wq = NULL;\n"
                "\t}\n"
                "\tgpio_free(lphw_hpd->gpio_cfg.gpio);\n"
                "\tdevm_kfree(lphw_hpd->dev, lphw_hpd);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 17. techpack/display/msm/dp/dp_mst_drm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_mst_drm.c",
        "/* COS17_R8_W4_DP_MST_DRM_FIX */",
        "dp_mst_drm.c fix sim port double-put, privobj UAF, EDID leak/NULL, IS_ERR deref, and atomic NULL guards",
        [
            (
                "\t\t\tsim->port_edids[i].port_number = port_data.port_number;\n"
                "\t\t\tmemcpy(sim->port_edids[i].edid, sim->edid, SZ_256);\n",
                "\t\t\tsim->port_edids[i].port_number = port_data.port_number; /* COS17_R8_W4_DP_MST_DRM_FIX */\n"
                "\t\t\tif (sim->edid)\n"
                "\t\t\t\tmemcpy(sim->port_edids[i].edid, sim->edid, SZ_256);\n",
            ),
            (
                "\t\t\tmst->simulator.port_edids[i].port_number = i;\n"
                "\t\t\tmemcpy(mst->simulator.port_edids[i].edid, info->edid,\n"
                "\t\t\t\t\tSZ_256);\n",
                "\t\t\tmst->simulator.port_edids[i].port_number = i;\n"
                "\t\t\tif (info->edid)\n"
                "\t\t\t\tmemcpy(mst->simulator.port_edids[i].edid, info->edid,\n"
                "\t\t\t\t\t\tSZ_256);\n",
            ),
            (
                "\t} else if (info->mst_sim_remove_con) {\n"
                "\t\tmstb = mst->mst_mgr.mst_primary;\n"
                "\t\tin_list = false;\n"
                "\n"
                "\t\tmutex_lock(&mst->mst_mgr.lock);\n"
                "\t\tlist_for_each_entry(port,\n"
                "\t\t\t\t&mstb->ports, next) {\n"
                "\t\t\tif (port->connector && port->connector->base.id ==\n"
                "\t\t\t\t\tinfo->mst_sim_remove_con_id) {\n"
                "\t\t\t\tin_list = true;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&mst->mst_mgr.lock);\n"
                "\n"
                "\t\tif (!in_list) {\n"
                "\t\t\tDRM_ERROR(\"invalid connector id %d\\n\",\n"
                "\t\t\t\t\tinfo->mst_sim_remove_con_id);\n"
                "\t\t\treturn;\n"
                "\t\t} else {\n"
                "\t\t\tdp_mst_sim_remove_port(mst, port);\n"
                "\t\t}\n"
                "\n"
                "\t\tdp_mst_sim_topology_put_port(port);\n"
                "\t}\n",
                "\t} else if (info->mst_sim_remove_con) {\n"
                "\t\tmstb = mst->mst_mgr.mst_primary;\n"
                "\t\tif (!mstb)\n"
                "\t\t\treturn;\n"
                "\t\tin_list = false;\n"
                "\n"
                "\t\tmutex_lock(&mst->mst_mgr.lock);\n"
                "\t\tlist_for_each_entry(port,\n"
                "\t\t\t\t&mstb->ports, next) {\n"
                "\t\t\tif (port->connector && port->connector->base.id ==\n"
                "\t\t\t\t\tinfo->mst_sim_remove_con_id) {\n"
                "\t\t\t\tin_list = true;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&mst->mst_mgr.lock);\n"
                "\n"
                "\t\tif (!in_list) {\n"
                "\t\t\tDRM_ERROR(\"invalid connector id %d\\n\",\n"
                "\t\t\t\t\tinfo->mst_sim_remove_con_id);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tdp_mst_sim_remove_port(mst, port);\n"
                "\t}\n",
            ),
            (
                "\tstruct msm_drm_private *priv = NULL;\n"
                "\tstruct dp_mst_private *mst = display->dp_mst_prv_info;\n"
                "\tint i;\n"
                "\n"
                "\tfor (i = 0; i < MAX_DP_MST_DRM_BRIDGES; i++) {\n",
                "\tstruct msm_drm_private *priv = NULL;\n"
                "\tstruct dp_mst_private *mst;\n"
                "\tint i;\n"
                "\n"
                "\tif (!display || !encoder || !display->dp_mst_prv_info ||\n"
                "\t\t\t!display->drm_dev || !display->drm_dev->dev_private) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tmst = display->dp_mst_prv_info;\n"
                "\tdev = display->drm_dev;\n"
                "\tpriv = dev->dev_private;\n"
                "\tif (priv->num_bridges >= ARRAY_SIZE(priv->bridges)) {\n"
                "\t\tDP_ERR(\"max bridges reached\\n\");\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < MAX_DP_MST_DRM_BRIDGES; i++) {\n",
            ),
            (
                "\t\tif (bridge->fixed_connector == NULL) {\n"
                "\t\t\tDP_ERR(\"failed to create fixed connector\\n\");\n"
                "\t\t\tkfree(state);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
                "\t\tif (bridge->fixed_connector == NULL) {\n"
                "\t\t\tDP_ERR(\"failed to create fixed connector\\n\");\n"
                "\t\t\tdrm_atomic_private_obj_fini(&bridge->obj);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n",
            ),
            (
                "\tmutex_lock(&mst->edid_lock);\n"
                "\tc_conn->cached_edid = edid;\n"
                "\n"
                "duplicate_edid:\n"
                "\n"
                "\tedid = drm_edid_duplicate(c_conn->cached_edid);\n"
                "\n"
                "\tmutex_unlock(&mst->edid_lock);\n"
                "\n"
                "\tif (IS_ERR(edid)) {\n"
                "\t\trc = PTR_ERR(edid);\n"
                "\t\tDP_MST_DEBUG(\"edid duplication failed. id: %d\\n\",\n"
                "\t\t\t\tconnector->base.id);\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tmutex_lock(&mst->edid_lock);\n"
                "\tif (c_conn->cached_edid)\n"
                "\t\tkfree(edid);\n"
                "\telse\n"
                "\t\tc_conn->cached_edid = edid;\n"
                "\n"
                "duplicate_edid:\n"
                "\n"
                "\tedid = drm_edid_duplicate(c_conn->cached_edid);\n"
                "\n"
                "\tmutex_unlock(&mst->edid_lock);\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(edid)) {\n"
                "\t\trc = edid ? PTR_ERR(edid) : -ENOMEM;\n"
                "\t\tDP_MST_DEBUG(\"edid duplication failed. id: %d\\n\",\n"
                "\t\t\t\tconnector->base.id);\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "\tif (!connector || !mode || !display) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tmst = dp_display->dp_mst_prv_info;\n"
                "\tc_conn = to_sde_connector(connector);\n"
                "\tmst_port = c_conn->mst_port;\n"
                "\n"
                "\t/* dp bridge state is protected by drm_mode_config.connection_mutex */\n"
                "\tfor (i = 0; i < MAX_DP_MST_DRM_BRIDGES; i++) {\n"
                "\t\tdp_bridge_state = to_dp_mst_bridge_state(&mst->mst_bridge[i]);\n",
                "\tif (!connector || !mode || !display) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn MODE_ERROR;\n"
                "\t}\n"
                "\n"
                "\tmst = dp_display->dp_mst_prv_info;\n"
                "\tc_conn = to_sde_connector(connector);\n"
                "\tmst_port = c_conn->mst_port;\n"
                "\tif (!mst || !mst_port)\n"
                "\t\treturn MODE_ERROR;\n"
                "\n"
                "\t/* dp bridge state is protected by drm_mode_config.connection_mutex */\n"
                "\tfor (i = 0; i < MAX_DP_MST_DRM_BRIDGES; i++) {\n"
                "\t\tif (!mst->mst_bridge[i].obj.state)\n"
                "\t\t\tcontinue;\n"
                "\t\tdp_bridge_state = to_dp_mst_bridge_state(&mst->mst_bridge[i]);\n",
            ),
            (
                "\tif (required_pbn > available_pbn || required_slots > available_slots) {\n",
                "\tif (required_slots < 0 || required_pbn > available_pbn ||\n"
                "\t\t\trequired_slots > available_slots) {\n",
            ),
            (
                "\t\tbridge_state = dp_mst_get_bridge_atomic_state(\n"
                "\t\t\t\tstate->state, &mst->mst_bridge[i]);\n"
                "\n"
                "\t\tif (!bridge_state->connector) {\n",
                "\t\tbridge_state = dp_mst_get_bridge_atomic_state(\n"
                "\t\t\t\tstate->state, &mst->mst_bridge[i]);\n"
                "\t\tif (IS_ERR(bridge_state))\n"
                "\t\t\tgoto end;\n"
                "\n"
                "\t\tif (!bridge_state->connector) {\n",
            ),
            (
                "\tif (drm_atomic_crtc_needs_modeset(crtc_state)) {\n"
                "\t\tif (WARN_ON(!old_conn_state->best_encoder)) {\n",
                "\tif (crtc_state && drm_atomic_crtc_needs_modeset(crtc_state)) {\n"
                "\t\tif (WARN_ON(!old_conn_state->best_encoder ||\n"
                "\t\t\t\t!old_conn_state->best_encoder->bridge)) {\n",
            ),
            (
                "\tif (drm_atomic_crtc_needs_modeset(crtc_state) && crtc_state->active) {\n"
                "\t\tc_conn = to_sde_connector(connector);\n"
                "\n"
                "\t\tif (WARN_ON(!new_conn_state->best_encoder)) {\n",
                "\tif (crtc_state && drm_atomic_crtc_needs_modeset(crtc_state) &&\n"
                "\t\t\tcrtc_state->active) {\n"
                "\t\tc_conn = to_sde_connector(connector);\n"
                "\n"
                "\t\tif (WARN_ON(!new_conn_state->best_encoder ||\n"
                "\t\t\t\t!new_conn_state->best_encoder->bridge)) {\n",
            ),
            (
                "\tdrm_dp_mst_put_port_malloc(c_conn->mst_port);\n",
                "\tif (c_conn->mst_port) {\n"
                "\t\tdrm_dp_mst_put_port_malloc(c_conn->mst_port);\n"
                "\t\tc_conn->mst_port = NULL;\n"
                "\t}\n",
            ),
            (
                "\tmutex_lock(&port->mgr->lock);\n"
                "\tport_num = dp_mst_find_fixed_port_num(port->mgr->mst_primary, port);\n"
                "\tmutex_unlock(&port->mgr->lock);\n"
                "\n"
                "\tif (!port_num)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tfor (i = 0; i < MAX_DP_MST_DRM_BRIDGES; i++) {\n"
                "\t\tif (dp_mst->mst_bridge[i].fixed_port_num == port_num) {\n"
                "\t\t\tconnector = dp_mst->mst_bridge[i].fixed_connector;\n"
                "\t\t\tc_conn = to_sde_connector(connector);\n",
                "\tmutex_lock(&port->mgr->lock);\n"
                "\tport_num = port->mgr->mst_primary ?\n"
                "\t\tdp_mst_find_fixed_port_num(port->mgr->mst_primary, port) : 0;\n"
                "\tmutex_unlock(&port->mgr->lock);\n"
                "\n"
                "\tif (!port_num)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tfor (i = 0; i < MAX_DP_MST_DRM_BRIDGES; i++) {\n"
                "\t\tif (dp_mst->mst_bridge[i].fixed_port_num == port_num) {\n"
                "\t\t\tconnector = dp_mst->mst_bridge[i].fixed_connector;\n"
                "\t\t\tif (!connector)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tc_conn = to_sde_connector(connector);\n",
            ),
            (
                "\tstruct dp_display *dp = dp_display;\n"
                "\tstruct dp_mst_private *mst = dp->dp_mst_prv_info;\n"
                "\tu8 esi[14];\n"
                "\tunsigned int esi_res = DP_SINK_COUNT_ESI + 1;\n"
                "\tbool handled;\n"
                "\tstruct drm_connector_list_iter conn_iter;\n"
                "\tstruct drm_connector *conn;\n"
                "\tstruct sde_connector *c_conn;\n"
                "\n"
                "\tif (info->mst_hpd_sim) {\n",
                "\tstruct dp_display *dp = dp_display;\n"
                "\tstruct dp_mst_private *mst;\n"
                "\tu8 esi[14];\n"
                "\tunsigned int esi_res = DP_SINK_COUNT_ESI + 1;\n"
                "\tbool handled;\n"
                "\tstruct drm_connector_list_iter conn_iter;\n"
                "\tstruct drm_connector *conn;\n"
                "\tstruct sde_connector *c_conn;\n"
                "\n"
                "\tif (!dp || !dp->dp_mst_prv_info || !info)\n"
                "\t\treturn;\n"
                "\n"
                "\tmst = dp->dp_mst_prv_info;\n"
                "\n"
                "\tif (info->mst_hpd_sim) {\n",
            ),
            (
                "error:\n"
                "\tmutex_destroy(&dp_mst->mst_lock);\n"
                "\tmutex_destroy(&dp_mst->edid_lock);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void dp_mst_deinit(struct dp_display *dp_display)\n"
                "{\n"
                "\tstruct dp_mst_private *mst;\n"
                "\n"
                "\tif (!dp_display) {\n"
                "\t\tDP_ERR(\"invalid params\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmst = dp_display->dp_mst_prv_info;\n"
                "\n"
                "\tif (!mst->mst_initialized)\n"
                "\t\treturn;\n"
                "\n"
                "\tdp_display->mst_uninstall(dp_display);\n",
                "error:\n"
                "\tmutex_destroy(&dp_mst->mst_lock);\n"
                "\tmutex_destroy(&dp_mst->edid_lock);\n"
                "\tdp_display->mst_uninstall(dp_display);\n"
                "\tdp_display->dp_mst_prv_info = NULL;\n"
                "\tdevm_kfree(dev->dev, dp_mst);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "void dp_mst_deinit(struct dp_display *dp_display)\n"
                "{\n"
                "\tstruct dp_mst_private *mst;\n"
                "\n"
                "\tif (!dp_display) {\n"
                "\t\tDP_ERR(\"invalid params\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmst = dp_display->dp_mst_prv_info;\n"
                "\n"
                "\tif (!mst || !mst->mst_initialized)\n"
                "\t\treturn;\n"
                "\n"
                "\tcancel_work_sync(&mst->simulator.probe_work);\n"
                "\tdp_display->mst_uninstall(dp_display);\n",
            ),
        ],
    )

    # =========================================================================
    # 18. techpack/display/msm/dp/dp_panel.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_panel.c",
        "/* COS17_R8_W4_DP_PANEL_FIX */",
        "dp_panel.c fix DSC parity OOB, MST DHDR div0, TU/DTO div0/hang, PWM ERR_PTR/overflow, and EDID/panel leaks",
        [
            (
                "\t\ttu->hbp_relative_to_pclk_fp =\n"
                "\t\t\t\tdrm_fixp_div(tu->hbp_relative_to_pclk_fp, 2);\n",
                "\t\ttu->hbp_relative_to_pclk_fp = /* COS17_R8_W4_DP_PANEL_FIX */\n"
                "\t\t\t\tdrm_fixp_div(tu->hbp_relative_to_pclk_fp, temp1_fp);\n",
            ),
            (
                "\tif (!in->dsc_en)\n"
                "\t\tgoto fec_check;\n"
                "\n"
                "\ttemp1_fp = drm_fixp_from_fraction(in->compress_ratio, 100);\n",
                "\tif (!in->dsc_en || !dsc_num_slices || !nlanes || !in->compress_ratio)\n"
                "\t\tgoto fec_check;\n"
                "\n"
                "\ttemp1_fp = drm_fixp_from_fraction(in->compress_ratio, 100);\n",
            ),
            (
                "\tdwidth_dsc_bytes = (tot_num_hor_bytes +\n"
                "\t\t\t\ttot_num_eoc_symbols +\n"
                "\t\t\t\t(eoc_bytes == 0 ? 0 : tot_num_dummy_bytes));\n"
                "\toverhead_dsc     = dwidth_dsc_bytes / tot_num_hor_bytes;\n",
                "\tdwidth_dsc_bytes = (tot_num_hor_bytes +\n"
                "\t\t\t\ttot_num_eoc_symbols +\n"
                "\t\t\t\t(eoc_bytes == 0 ? 0 : tot_num_dummy_bytes));\n"
                "\tif (!tot_num_hor_bytes || !tu->lwidth_fp || !tu->pclk_fp)\n"
                "\t\tgoto fec_check;\n"
                "\toverhead_dsc     = dwidth_dsc_bytes / tot_num_hor_bytes;\n",
            ),
            (
                "\tmemset(&tu, 0, sizeof(tu));\n"
                "\n"
                "\tdp_panel_update_tu_timings(in, &tu);\n",
                "\tif (!in || !tu_table || !in->lclk || !in->pclk_khz ||\n"
                "\t\t\t!in->nlanes || !in->bpp)\n"
                "\t\treturn;\n"
                "\n"
                "\tmemset(&tu, 0, sizeof(tu));\n"
                "\n"
                "\tdp_panel_update_tu_timings(in, &tu);\n",
            ),
            (
                "\tstruct dp_tu_calc_input in;\n",
                "\tstruct dp_tu_calc_input in = { 0 };\n",
            ),
            (
                "\tstruct dp_vc_tu_mapping_table tu_calc_table;\n",
                "\tstruct dp_vc_tu_mapping_table tu_calc_table = { 0 };\n",
            ),
            (
                "\tdsc->pps_word_len = dsc->pps_len >> 2;\n"
                "\tdsc->parity_len = dsc->pps_word_len;\n"
                "\tdsc->parity_word_len = (dsc->parity_len >> 2) + 1;\n",
                "\tdsc->pps_word_len = min_t(u32, dsc->pps_len >> 2,\n"
                "\t\t\tARRAY_SIZE(dsc->pps_word));\n"
                "\tdsc->parity_len = min_t(u32, dsc->pps_word_len,\n"
                "\t\t\tARRAY_SIZE(dsc->parity));\n"
                "\tdsc->parity_word_len = min_t(u32, DIV_ROUND_UP(dsc->parity_len, 4),\n"
                "\t\t\tARRAY_SIZE(dsc->parity_word));\n",
            ),
            (
                "\tdp_panel_get_dto_params(ratio, &dto_n, &dto_d,\n"
                "\t\t\tdsc->config.bits_per_component * 3);\n"
                "\n"
                "\tack_required = dsc->pclk_per_line;\n",
                "\tdp_panel_get_dto_params(ratio, &dto_n, &dto_d,\n"
                "\t\t\tdsc->config.bits_per_component * 3);\n"
                "\tif (!dto_n || !dto_d) {\n"
                "\t\tdsc->extra_width = 0;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tack_required = dsc->pclk_per_line;\n",
            ),
            (
                "\tnum_lanes = panel->link->link_params.lane_count;\n"
                "\tnum_slices = dsc->slice_per_pkt;\n"
                "\n"
                "\teoc_bytes = dsc_byte_cnt % num_lanes;\n",
                "\tnum_lanes = panel->link->link_params.lane_count;\n"
                "\tnum_slices = dsc->slice_per_pkt;\n"
                "\tif (!num_lanes || !num_slices || !dsc_byte_cnt)\n"
                "\t\treturn;\n"
                "\n"
                "\teoc_bytes = dsc_byte_cnt % num_lanes;\n",
            ),
            (
                "\tcomp_info->dsc_info.config.slice_count =\n"
                "\t\tDIV_ROUND_UP(dp_mode->timing.h_active, slice_width);\n",
                "\tif (!slice_width)\n"
                "\t\treturn -EINVAL;\n"
                "\tcomp_info->dsc_info.config.slice_count =\n"
                "\t\tDIV_ROUND_UP(dp_mode->timing.h_active, slice_width);\n",
            ),
            (
                "\tif (edid && dp_panel_validate_edid((struct edid *)edid, edid_size)) {\n"
                "\t\tdp_panel->edid_ctrl->edid = (struct edid *)edid;\n"
                "\t\tpanel->custom_edid = true;\n"
                "\t} else {\n"
                "\t\tpanel->custom_edid = false;\n"
                "\t\tdp_panel->edid_ctrl->edid = NULL;\n"
                "\t}\n",
                "\tif (!dp_panel->edid_ctrl)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (edid && dp_panel_validate_edid((struct edid *)edid, edid_size)) {\n"
                "\t\tdp_panel->edid_ctrl->edid = (struct edid *)edid;\n"
                "\t\tpanel->custom_edid = true;\n"
                "\t} else {\n"
                "\t\tpanel->custom_edid = false;\n"
                "\t\tdp_panel->edid_ctrl->edid = NULL;\n"
                "\t}\n",
            ),
            (
                "\tsde_get_edid(connector, &panel->aux->drm_aux->ddc,\n"
                "\t\t(void **)&dp_panel->edid_ctrl);\n"
                "\tif (!dp_panel->edid_ctrl->edid) {\n"
                "\t\tDP_ERR(\"EDID read failed\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "end:\n"
                "\tedid = dp_panel->edid_ctrl->edid;\n"
                "\tdp_panel->audio_supported = drm_detect_monitor_audio(edid);\n",
                "\tsde_get_edid(connector, &panel->aux->drm_aux->ddc,\n"
                "\t\t(void **)&dp_panel->edid_ctrl);\n"
                "\tif (!dp_panel->edid_ctrl || !dp_panel->edid_ctrl->edid) {\n"
                "\t\tDP_ERR(\"EDID read failed\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "end:\n"
                "\tedid = dp_panel->edid_ctrl ? dp_panel->edid_ctrl->edid : NULL;\n"
                "\tdp_panel->audio_supported = edid ? drm_detect_monitor_audio(edid) : false;\n",
            ),
            (
                "\tint rc = 0, rlen, count, downstream_ports;\n",
                "\tint rc = 0, rlen, downstream_ports;\n"
                "\tu8 count = 0;\n",
            ),
            (
                "\t} else if (dp_panel->edid_ctrl->edid) {\n"
                "\t\treturn _sde_edid_update_modes(connector, dp_panel->edid_ctrl);\n",
                "\t} else if (dp_panel->edid_ctrl && dp_panel->edid_ctrl->edid) {\n"
                "\t\treturn _sde_edid_update_modes(connector, dp_panel->edid_ctrl);\n",
            ),
            (
                "\t\tif (dp_panel->edid_ctrl->edid)\n"
                "\t\t\tchecksum = sde_get_edid_checksum(dp_panel->edid_ctrl);\n",
                "\t\tif (dp_panel->edid_ctrl && dp_panel->edid_ctrl->edid)\n"
                "\t\t\tchecksum = sde_get_edid_checksum(dp_panel->edid_ctrl);\n",
            ),
            (
                "\t\tdsc->slice_per_pkt = comp_info->dsc_info.slice_per_pkt - 1;\n"
                "\t\tdsc->bytes_per_pkt = comp_info->dsc_info.bytes_per_pkt;\n"
                "\t\tdsc->bytes_per_pkt /= comp_info->dsc_info.slice_per_pkt;\n",
                "\t\tif (!comp_info->dsc_info.slice_per_pkt) {\n"
                "\t\t\tDP_ERR(\"invalid slice_per_pkt\\n\");\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tdsc->slice_per_pkt = comp_info->dsc_info.slice_per_pkt - 1;\n"
                "\t\tdsc->bytes_per_pkt = comp_info->dsc_info.bytes_per_pkt;\n"
                "\t\tdsc->bytes_per_pkt /= comp_info->dsc_info.slice_per_pkt;\n",
            ),
            (
                "\tbl->pwm_bl = devm_of_pwm_get(dev, dev->of_node, NULL);\n"
                "\tif (IS_ERR_OR_NULL(bl->pwm_bl)) {\n"
                "\t\trc = PTR_ERR(bl->pwm_bl);\n"
                "\t\tDP_ERR(\"failed to request pwm, rc=%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void dp_panel_pwm_unregister(struct dp_panel *dp_panel)\n"
                "{\n"
                "\tstruct dp_backlight_config *bl = &dp_panel->bl_config;\n"
                "\tstruct platform_device *pdev;\n"
                "\tstruct dp_panel_private *panel;\n"
                "\n"
                "\tpanel = container_of(dp_panel, struct dp_panel_private, dp_panel);\n"
                "\tpdev = panel->parser->pdev;\n"
                "\n"
                "\tif (bl->pwm_bl)\n"
                "\t\tdevm_pwm_put(&pdev->dev, bl->pwm_bl);\n"
                "}\n",
                "\tbl->pwm_bl = devm_of_pwm_get(dev, dev->of_node, NULL);\n"
                "\tif (IS_ERR_OR_NULL(bl->pwm_bl)) {\n"
                "\t\trc = bl->pwm_bl ? PTR_ERR(bl->pwm_bl) : -ENODEV;\n"
                "\t\tbl->pwm_bl = NULL;\n"
                "\t\tDP_ERR(\"failed to request pwm, rc=%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void dp_panel_pwm_unregister(struct dp_panel *dp_panel)\n"
                "{\n"
                "\tstruct dp_backlight_config *bl = &dp_panel->bl_config;\n"
                "\tstruct platform_device *pdev;\n"
                "\tstruct dp_panel_private *panel;\n"
                "\n"
                "\tpanel = container_of(dp_panel, struct dp_panel_private, dp_panel);\n"
                "\tpdev = panel->parser->pdev;\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(bl->pwm_bl)) {\n"
                "\t\tdevm_pwm_put(&pdev->dev, bl->pwm_bl);\n"
                "\t\tbl->pwm_bl = NULL;\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\tperiod_ns = bl->pwm_period_usecs * NSEC_PER_USEC;\n"
                "\tduty = bl_lvl * period_ns;\n"
                "\tduty /= bl->bl_max_level;\n"
                "\n"
                "\trc = pwm_config(bl->pwm_bl, duty, period_ns);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"failed to change pwm config, rc=\\n\", rc);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tif (bl_lvl == 0 && bl->pwm_enabled) {\n"
                "\t\tpwm_disable(bl->pwm_bl);\n"
                "\t\tbl->pwm_enabled = false;\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (bl_lvl != 0 && !bl->pwm_enabled) {\n"
                "\t\trc = pwm_enable(bl->pwm_bl);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"failed to enable pwm, rc=\\n\", rc);\n",
                "\tif (!bl->bl_max_level) {\n"
                "\t\tDP_ERR(\"invalid bl_max_level\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tperiod_ns = bl->pwm_period_usecs * NSEC_PER_USEC;\n"
                "\tduty = div_u64((u64)bl_lvl * period_ns, bl->bl_max_level);\n"
                "\n"
                "\trc = pwm_config(bl->pwm_bl, duty, period_ns);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"failed to change pwm config, rc=%d\\n\", rc);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tif (bl_lvl == 0 && bl->pwm_enabled) {\n"
                "\t\tpwm_disable(bl->pwm_bl);\n"
                "\t\tbl->pwm_enabled = false;\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (bl_lvl != 0 && !bl->pwm_enabled) {\n"
                "\t\trc = pwm_enable(bl->pwm_bl);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"failed to enable pwm, rc=%d\\n\", rc);\n",
            ),
            (
                "\tif (flags & DP_PANEL_SRC_INITIATED_POWER_DOWN) {\n"
                "\t\tDP_DEBUG(\"retain states in src initiated power down request\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tpanel = container_of(dp_panel, struct dp_panel_private, dp_panel);\n"
                "\thdr_meta = &panel->catalog->hdr_meta;\n"
                "\tdhdr_vsif_sdp = &panel->catalog->dhdr_vsif_sdp;\n"
                "\tshdr_if_sdp = &panel->catalog->shdr_if_sdp;\n"
                "\tvsc_colorimetry = &panel->catalog->vsc_colorimetry;\n"
                "\n"
                "\tif (!panel->custom_edid && dp_panel->edid_ctrl->edid)\n"
                "\t\tsde_free_edid((void **)&dp_panel->edid_ctrl);\n",
                "\tif (!dp_panel)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (flags & DP_PANEL_SRC_INITIATED_POWER_DOWN) {\n"
                "\t\tDP_DEBUG(\"retain states in src initiated power down request\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tpanel = container_of(dp_panel, struct dp_panel_private, dp_panel);\n"
                "\thdr_meta = &panel->catalog->hdr_meta;\n"
                "\tdhdr_vsif_sdp = &panel->catalog->dhdr_vsif_sdp;\n"
                "\tshdr_if_sdp = &panel->catalog->shdr_if_sdp;\n"
                "\tvsc_colorimetry = &panel->catalog->vsc_colorimetry;\n"
                "\n"
                "\tif (!panel->custom_edid && dp_panel->edid_ctrl && dp_panel->edid_ctrl->edid)\n"
                "\t\tsde_free_edid((void **)&dp_panel->edid_ctrl);\n",
            ),
            (
                "\tconnector = dp_panel->connector;\n"
                "\tsde_conn = to_sde_connector(connector);\n"
                "\tc_state = to_sde_connector_state(connector->state);\n"
                "\n"
                "\tsde_conn->hdr_eotf = 0;\n"
                "\tsde_conn->hdr_metadata_type_one = 0;\n"
                "\tsde_conn->hdr_max_luminance = 0;\n"
                "\tsde_conn->hdr_avg_luminance = 0;\n"
                "\tsde_conn->hdr_min_luminance = 0;\n"
                "\tsde_conn->hdr_supported = false;\n"
                "\tsde_conn->hdr_plus_app_ver = 0;\n"
                "\n"
                "\tsde_conn->colorspace_updated = false;\n"
                "\n"
                "\tmemset(&c_state->hdr_meta, 0, sizeof(c_state->hdr_meta));\n"
                "\tmemset(&c_state->dyn_hdr_meta, 0, sizeof(c_state->dyn_hdr_meta));\n",
                "\tconnector = dp_panel->connector;\n"
                "\tif (connector) {\n"
                "\t\tsde_conn = to_sde_connector(connector);\n"
                "\t\tsde_conn->hdr_eotf = 0;\n"
                "\t\tsde_conn->hdr_metadata_type_one = 0;\n"
                "\t\tsde_conn->hdr_max_luminance = 0;\n"
                "\t\tsde_conn->hdr_avg_luminance = 0;\n"
                "\t\tsde_conn->hdr_min_luminance = 0;\n"
                "\t\tsde_conn->hdr_supported = false;\n"
                "\t\tsde_conn->hdr_plus_app_ver = 0;\n"
                "\t\tsde_conn->colorspace_updated = false;\n"
                "\n"
                "\t\tif (connector->state) {\n"
                "\t\t\tc_state = to_sde_connector_state(connector->state);\n"
                "\t\t\tmemset(&c_state->hdr_meta, 0, sizeof(c_state->hdr_meta));\n"
                "\t\t\tmemset(&c_state->dyn_hdr_meta, 0, sizeof(c_state->dyn_hdr_meta));\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "static u32 dp_panel_calc_dhdr_pkt_limit(struct dp_panel *dp_panel,\n"
                "\t\tstruct dp_dhdr_maxpkt_calc_input *input)\n"
                "{\n"
                "\ts64 mdpclk_fp = drm_fixp_from_fraction(input->mdp_clk, 1000000);\n"
                "\ts64 lclk_fp = drm_fixp_from_fraction(input->lclk, 1000);\n"
                "\ts64 pclk_fp = drm_fixp_from_fraction(input->pclk, 1000);\n"
                "\ts64 nlanes_fp = drm_int2fixp(input->nlanes);\n"
                "\ts64 target_sc = input->mst_target_sc;\n"
                "\ts64 hactive_fp = drm_int2fixp(input->h_active);\n"
                "\tconst s64 i1_fp = DRM_FIXED_ONE;\n"
                "\tconst s64 i2_fp = drm_int2fixp(2);\n"
                "\tconst s64 i10_fp = drm_int2fixp(10);\n"
                "\tconst s64 i56_fp = drm_int2fixp(56);\n"
                "\tconst s64 i64_fp = drm_int2fixp(64);\n"
                "\ts64 mst_bw_fp = i1_fp;\n"
                "\ts64 fec_factor_fp = i1_fp;\n"
                "\ts64 mst_bw64_fp, mst_bw64_ceil_fp, nlanes56_fp;\n"
                "\tu32 f1, f2, f3, f4, f5, deploy_period, target_period;\n"
                "\ts64 f3_f5_slot_fp;\n"
                "\tu32 calc_pkt_limit;\n"
                "\tconst u32 max_pkt_limit = 64;\n"
                "\n"
                "\tif (input->fec_en && input->mst_en)\n"
                "\t\tfec_factor_fp = drm_fixp_from_fraction(64000, 65537);\n"
                "\n"
                "\tif (input->mst_en)\n"
                "\t\tmst_bw_fp = drm_fixp_div(target_sc, i64_fp);\n"
                "\n"
                "\tf1 = drm_fixp2int_ceil(drm_fixp_div(drm_fixp_mul(i10_fp, lclk_fp),\n"
                "\t\t\tmdpclk_fp));\n"
                "\tf2 = drm_fixp2int_ceil(drm_fixp_div(drm_fixp_mul(i2_fp, lclk_fp),\n"
                "\t\t\tmdpclk_fp)) + drm_fixp2int_ceil(drm_fixp_div(\n"
                "\t\t\tdrm_fixp_mul(i1_fp, lclk_fp), mdpclk_fp));\n"
                "\n"
                "\tmst_bw64_fp = drm_fixp_mul(mst_bw_fp, i64_fp);\n"
                "\tif (drm_fixp2int(mst_bw64_fp) == 0)\n"
                "\t\tf3_f5_slot_fp = drm_fixp_div(i1_fp, drm_int2fixp(\n"
                "\t\t\t\tdrm_fixp2int_ceil(drm_fixp_div(\n"
                "\t\t\t\ti1_fp, mst_bw64_fp))));\n"
                "\telse\n"
                "\t\tf3_f5_slot_fp = drm_int2fixp(drm_fixp2int(mst_bw_fp));\n"
                "\n"
                "\tmst_bw64_ceil_fp = drm_int2fixp(drm_fixp2int_ceil(mst_bw64_fp));\n"
                "\tf3 = drm_fixp2int(drm_fixp_mul(drm_int2fixp(drm_fixp2int(\n"
                "\t\t\t\tdrm_fixp_div(i2_fp, f3_f5_slot_fp)) + 1),\n"
                "\t\t\t\t(i64_fp - mst_bw64_ceil_fp))) + 2;\n"
                "\n"
                "\tif (!input->mst_en) {\n"
                "\t\tf4 = 1 + drm_fixp2int(drm_fixp_div(drm_int2fixp(50),\n"
                "\t\t\t\tnlanes_fp)) + drm_fixp2int(drm_fixp_div(\n"
                "\t\t\t\tnlanes_fp, i2_fp));\n"
                "\t\tf5 = 0;\n"
                "\t} else {\n"
                "\t\tf4 = 0;\n"
                "\t\tnlanes56_fp = drm_fixp_div(i56_fp, nlanes_fp);\n"
                "\t\tf5 = drm_fixp2int(drm_fixp_mul(drm_int2fixp(drm_fixp2int(\n"
                "\t\t\t\tdrm_fixp_div(i1_fp + nlanes56_fp,\n"
                "\t\t\t\tf3_f5_slot_fp)) + 1), (i64_fp -\n"
                "\t\t\t\tmst_bw64_ceil_fp + i1_fp + nlanes56_fp)));\n"
                "\t}\n"
                "\n"
                "\tdeploy_period = f1 + f2 + f3 + f4 + f5 + 19;\n"
                "\ttarget_period = drm_fixp2int(drm_fixp_mul(fec_factor_fp, drm_fixp_mul(\n"
                "\t\t\thactive_fp, drm_fixp_div(lclk_fp, pclk_fp))));\n"
                "\n"
                "\tcalc_pkt_limit = target_period / deploy_period;\n",
                "static u32 dp_panel_calc_dhdr_pkt_limit(struct dp_panel *dp_panel,\n"
                "\t\tstruct dp_dhdr_maxpkt_calc_input *input)\n"
                "{\n"
                "\ts64 mdpclk_fp, lclk_fp, pclk_fp, nlanes_fp, target_sc, hactive_fp;\n"
                "\tconst s64 i1_fp = DRM_FIXED_ONE;\n"
                "\tconst s64 i2_fp = drm_int2fixp(2);\n"
                "\tconst s64 i10_fp = drm_int2fixp(10);\n"
                "\tconst s64 i56_fp = drm_int2fixp(56);\n"
                "\tconst s64 i64_fp = drm_int2fixp(64);\n"
                "\ts64 mst_bw_fp = i1_fp;\n"
                "\ts64 fec_factor_fp = i1_fp;\n"
                "\ts64 mst_bw64_fp, mst_bw64_ceil_fp, nlanes56_fp;\n"
                "\tu32 f1, f2, f3, f4, f5, deploy_period, target_period;\n"
                "\ts64 f3_f5_slot_fp;\n"
                "\tu32 calc_pkt_limit;\n"
                "\tconst u32 max_pkt_limit = 64;\n"
                "\n"
                "\tif (!input || !input->mdp_clk || !input->nlanes ||\n"
                "\t\t\t!input->pclk || !input->lclk)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmdpclk_fp = drm_fixp_from_fraction(input->mdp_clk, 1000000);\n"
                "\tlclk_fp = drm_fixp_from_fraction(input->lclk, 1000);\n"
                "\tpclk_fp = drm_fixp_from_fraction(input->pclk, 1000);\n"
                "\tnlanes_fp = drm_int2fixp(input->nlanes);\n"
                "\ttarget_sc = input->mst_target_sc;\n"
                "\thactive_fp = drm_int2fixp(input->h_active);\n"
                "\n"
                "\tif (input->fec_en && input->mst_en)\n"
                "\t\tfec_factor_fp = drm_fixp_from_fraction(64000, 65537);\n"
                "\n"
                "\tif (input->mst_en)\n"
                "\t\tmst_bw_fp = drm_fixp_div(target_sc, i64_fp);\n"
                "\n"
                "\tf1 = drm_fixp2int_ceil(drm_fixp_div(drm_fixp_mul(i10_fp, lclk_fp),\n"
                "\t\t\tmdpclk_fp));\n"
                "\tf2 = drm_fixp2int_ceil(drm_fixp_div(drm_fixp_mul(i2_fp, lclk_fp),\n"
                "\t\t\tmdpclk_fp)) + drm_fixp2int_ceil(drm_fixp_div(\n"
                "\t\t\tdrm_fixp_mul(i1_fp, lclk_fp), mdpclk_fp));\n"
                "\n"
                "\tmst_bw64_fp = drm_fixp_mul(mst_bw_fp, i64_fp);\n"
                "\tif (mst_bw64_fp <= 0)\n"
                "\t\treturn 0;\n"
                "\tif (drm_fixp2int(mst_bw64_fp) == 0)\n"
                "\t\tf3_f5_slot_fp = drm_fixp_div(i1_fp, drm_int2fixp(\n"
                "\t\t\t\tdrm_fixp2int_ceil(drm_fixp_div(\n"
                "\t\t\t\ti1_fp, mst_bw64_fp))));\n"
                "\telse\n"
                "\t\tf3_f5_slot_fp = drm_int2fixp(drm_fixp2int(mst_bw64_fp));\n"
                "\tif (!f3_f5_slot_fp)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmst_bw64_ceil_fp = drm_int2fixp(drm_fixp2int_ceil(mst_bw64_fp));\n"
                "\tf3 = drm_fixp2int(drm_fixp_mul(drm_int2fixp(drm_fixp2int(\n"
                "\t\t\t\tdrm_fixp_div(i2_fp, f3_f5_slot_fp)) + 1),\n"
                "\t\t\t\t(i64_fp - mst_bw64_ceil_fp))) + 2;\n"
                "\n"
                "\tif (!input->mst_en) {\n"
                "\t\tf4 = 1 + drm_fixp2int(drm_fixp_div(drm_int2fixp(50),\n"
                "\t\t\t\tnlanes_fp)) + drm_fixp2int(drm_fixp_div(\n"
                "\t\t\t\tnlanes_fp, i2_fp));\n"
                "\t\tf5 = 0;\n"
                "\t} else {\n"
                "\t\tf4 = 0;\n"
                "\t\tnlanes56_fp = drm_fixp_div(i56_fp, nlanes_fp);\n"
                "\t\tf5 = drm_fixp2int(drm_fixp_mul(drm_int2fixp(drm_fixp2int(\n"
                "\t\t\t\tdrm_fixp_div(i1_fp + nlanes56_fp,\n"
                "\t\t\t\tf3_f5_slot_fp)) + 1), (i64_fp -\n"
                "\t\t\t\tmst_bw64_ceil_fp + i1_fp + nlanes56_fp)));\n"
                "\t}\n"
                "\n"
                "\tdeploy_period = f1 + f2 + f3 + f4 + f5 + 19;\n"
                "\tif (!deploy_period)\n"
                "\t\treturn 0;\n"
                "\ttarget_period = drm_fixp2int(drm_fixp_mul(fec_factor_fp, drm_fixp_mul(\n"
                "\t\t\thactive_fp, drm_fixp_div(lclk_fp, pclk_fp))));\n"
                "\n"
                "\tcalc_pkt_limit = target_period / deploy_period;\n",
            ),
            (
                "\t/* Num of Lanes */\n"
                "\tconfig |= ((panel->link->link_params.lane_count - 1) << 4);\n",
                "\t/* Num of Lanes */\n"
                "\tif (panel->link->link_params.lane_count)\n"
                "\t\tconfig |= ((panel->link->link_params.lane_count - 1) << 4);\n",
            ),
            (
                "\ttb = panel->link->get_test_bits_depth(panel->link, dp_panel->pinfo.bpp);\n"
                "\tcolorspace = connector->state->colorspace;\n",
                "\ttb = panel->link->get_test_bits_depth(panel->link, dp_panel->pinfo.bpp);\n"
                "\tcolorspace = (connector && connector->state) ?\n"
                "\t\tconnector->state->colorspace : DRM_MODE_COLORIMETRY_DEFAULT;\n",
            ),
            (
                "\t\tif (panel->vsc_supported) {\n"
                "\t\t\tdp_panel_setup_colorimetry_sdp(dp_panel,\n"
                "\t\t\t\tconnector->state->colorspace);\n"
                "\t\t\tdp_panel_config_sdp(dp_panel, true);\n"
                "\t\t}\n",
                "\t\tif (panel->vsc_supported && connector && connector->state) {\n"
                "\t\t\tdp_panel_setup_colorimetry_sdp(dp_panel,\n"
                "\t\t\t\tconnector->state->colorspace);\n"
                "\t\t\tdp_panel_config_sdp(dp_panel, true);\n"
                "\t\t}\n",
            ),
            (
                "static int dp_panel_update_edid(struct dp_panel *dp_panel, struct edid *edid)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tdp_panel->edid_ctrl->edid = edid;\n"
                "\tsde_parse_edid(dp_panel->edid_ctrl);\n"
                "\n"
                "\trc = _sde_edid_update_modes(dp_panel->connector, dp_panel->edid_ctrl);\n"
                "\tdp_panel->audio_supported = drm_detect_monitor_audio(edid);\n",
                "static int dp_panel_update_edid(struct dp_panel *dp_panel, struct edid *edid)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!dp_panel || !dp_panel->edid_ctrl)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdp_panel->edid_ctrl->edid = edid;\n"
                "\tsde_parse_edid(dp_panel->edid_ctrl);\n"
                "\n"
                "\trc = _sde_edid_update_modes(dp_panel->connector, dp_panel->edid_ctrl);\n"
                "\tdp_panel->audio_supported = edid ? drm_detect_monitor_audio(edid) : false;\n",
            ),
            (
                "\tif (!in->dev || !in->catalog || !in->aux ||\n"
                "\t\t\t!in->link || !in->connector) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tpanel = devm_kzalloc(in->dev, sizeof(*panel), GFP_KERNEL);\n"
                "\tif (!panel) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdev = devm_kzalloc(in->dev, sizeof(*dev), GFP_KERNEL);\n"
                "\tif (!dev) {\n"
                "\t\tDP_ERR(\"failed to allocate dev\\n\");\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tif (!in || !in->dev || !in->catalog || !in->aux ||\n"
                "\t\t\t!in->link || !in->connector || !in->parser) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tpanel = devm_kzalloc(in->dev, sizeof(*panel), GFP_KERNEL);\n"
                "\tif (!panel) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\tdp_panel_edid_register(panel);\n"
                "\n"
                "\tif (in->is_edp && in->panel_notifier_support) {\n"
                "\t\tof_node = of_parse_phandle(in->dev->of_node, \"qcom,edp-default-panel\", 0);\n"
                "\t\tif (!of_node) {\n"
                "\t\t\tDP_ERR(\"phandle for default panel not found\\n\");\n"
                "\t\t} else {\n"
                "\t\t\tdrm_panel_init(&dp_panel->drm_panel);\n"
                "\t\t\tdp_panel->drm_panel.dev = dev;\n"
                "\t\t\tdev->of_node = of_node;\n"
                "\n"
                "\t\t\trc = drm_panel_add(&dp_panel->drm_panel);\n"
                "\t\t\tif (rc)\n"
                "\t\t\t\tDP_ERR(\"Failed to add drm_panel\\n\");\n"
                "\n"
                "\t\t\tdp_panel->connector->panel = &dp_panel->drm_panel;\n"
                "\t\t}\n"
                "\t}\n",
                "\trc = dp_panel_edid_register(panel);\n"
                "\tif (rc) {\n"
                "\t\tsde_conn->drv_panel = NULL;\n"
                "\t\tdevm_kfree(in->dev, panel);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tif (in->is_edp && in->panel_notifier_support) {\n"
                "\t\tof_node = of_parse_phandle(in->dev->of_node, \"qcom,edp-default-panel\", 0);\n"
                "\t\tif (!of_node) {\n"
                "\t\t\tDP_ERR(\"phandle for default panel not found\\n\");\n"
                "\t\t} else {\n"
                "\t\t\tdev = devm_kzalloc(in->dev, sizeof(*dev), GFP_KERNEL);\n"
                "\t\t\tif (!dev) {\n"
                "\t\t\t\tDP_ERR(\"failed to allocate dev\\n\");\n"
                "\t\t\t\tof_node_put(of_node);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tdrm_panel_init(&dp_panel->drm_panel);\n"
                "\t\t\t\tdp_panel->drm_panel.dev = dev;\n"
                "\t\t\t\tdev->of_node = of_node;\n"
                "\n"
                "\t\t\t\trc = drm_panel_add(&dp_panel->drm_panel);\n"
                "\t\t\t\tif (rc) {\n"
                "\t\t\t\t\tDP_ERR(\"Failed to add drm_panel\\n\");\n"
                "\t\t\t\t\tdp_panel->drm_panel.dev = NULL;\n"
                "\t\t\t\t\tof_node_put(of_node);\n"
                "\t\t\t\t\tdevm_kfree(in->dev, dev);\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\tdp_panel->connector->panel = &dp_panel->drm_panel;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tdp_panel_edid_deregister(panel);\n"
                "\tsde_conn = to_sde_connector(dp_panel->connector);\n"
                "\n"
                "\tdp_panel_pwm_unregister(dp_panel);\n"
                "\n"
                "\tif (sde_conn)\n"
                "\t\tsde_conn->drv_panel = NULL;\n"
                "\n"
                "\tdevm_kfree(panel->dev, panel);\n",
                "\tdp_panel_edid_deregister(panel);\n"
                "\tif (dp_panel->drm_panel.dev) {\n"
                "\t\tdrm_panel_remove(&dp_panel->drm_panel);\n"
                "\t\tof_node_put(dp_panel->drm_panel.dev->of_node);\n"
                "\t\tdevm_kfree(panel->dev, dp_panel->drm_panel.dev);\n"
                "\t\tdp_panel->drm_panel.dev = NULL;\n"
                "\t\tif (dp_panel->connector)\n"
                "\t\t\tdp_panel->connector->panel = NULL;\n"
                "\t}\n"
                "\n"
                "\tdp_panel_pwm_unregister(dp_panel);\n"
                "\n"
                "\tif (dp_panel->connector) {\n"
                "\t\tsde_conn = to_sde_connector(dp_panel->connector);\n"
                "\t\tsde_conn->drv_panel = NULL;\n"
                "\t}\n"
                "\n"
                "\tdevm_kfree(panel->dev, panel);\n",
            ),
        ],
    )

    # =========================================================================
    # 19. techpack/display/msm/dp/dp_parser.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_parser.c",
        "/* COS17_R8_W4_DP_PARSER_FIX */",
        "dp_parser.c fix u32 reg_count bug, vreg child OOB/of_node leaks, clk/io NULL guards, and iounmap leak",
        [
            (
                "\tint i = 0;\n"
                "\tstruct dp_io *io = &parser->io;\n"
                "\n"
                "\tfor (i = 0; i < io->len; i++)\n"
                "\t\tmsm_dss_iounmap(&io->data[i].io);\n"
                "}\n"
                "\n"
                "static int dp_parser_reg(struct dp_parser *parser)\n"
                "{\n"
                "\tint rc = 0, i = 0;\n"
                "\tu32 reg_count;\n"
                "\tstruct platform_device *pdev = parser->pdev;\n"
                "\tstruct dp_io *io = &parser->io;\n"
                "\tstruct device *dev = &pdev->dev;\n"
                "\n"
                "\treg_count = of_property_count_strings(dev->of_node, \"reg-names\");\n"
                "\tif (reg_count <= 0) {\n"
                "\t\tDP_ERR(\"no reg defined\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tio->len = reg_count;\n"
                "\tio->data = devm_kzalloc(dev, sizeof(struct dp_io_data) * reg_count,\n"
                "\t\t\tGFP_KERNEL);\n"
                "\tif (!io->data)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tfor (i = 0; i < reg_count; i++) {\n"
                "\t\tof_property_read_string_index(dev->of_node,\n"
                "\t\t\t\t\"reg-names\", i,\t&io->data[i].name);\n"
                "\t\trc = msm_dss_ioremap_byname(pdev, &io->data[i].io,\n"
                "\t\t\tio->data[i].name);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"unable to remap %s resources\\n\",\n"
                "\t\t\t\tio->data[i].name);\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "err:\n"
                "\tdp_parser_unmap_io_resources(parser);\n"
                "\treturn rc;\n",
                "\tint i = 0; /* COS17_R8_W4_DP_PARSER_FIX */\n"
                "\tstruct dp_io *io = &parser->io;\n"
                "\n"
                "\tif (!io->data)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (i = 0; i < io->len; i++)\n"
                "\t\tmsm_dss_iounmap(&io->data[i].io);\n"
                "}\n"
                "\n"
                "static int dp_parser_reg(struct dp_parser *parser)\n"
                "{\n"
                "\tint rc = 0, i = 0;\n"
                "\tint reg_count;\n"
                "\tstruct platform_device *pdev = parser->pdev;\n"
                "\tstruct dp_io *io = &parser->io;\n"
                "\tstruct device *dev = &pdev->dev;\n"
                "\n"
                "\treg_count = of_property_count_strings(dev->of_node, \"reg-names\");\n"
                "\tif (reg_count <= 0) {\n"
                "\t\tDP_ERR(\"no reg defined\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tio->data = devm_kzalloc(dev, sizeof(struct dp_io_data) * reg_count,\n"
                "\t\t\tGFP_KERNEL);\n"
                "\tif (!io->data)\n"
                "\t\treturn -ENOMEM;\n"
                "\tio->len = reg_count;\n"
                "\n"
                "\tfor (i = 0; i < reg_count; i++) {\n"
                "\t\trc = of_property_read_string_index(dev->of_node,\n"
                "\t\t\t\t\"reg-names\", i,\t&io->data[i].name);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"unable to read reg-names[%d]\\n\", i);\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t\trc = msm_dss_ioremap_byname(pdev, &io->data[i].io,\n"
                "\t\t\tio->data[i].name);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"unable to remap %s resources\\n\",\n"
                "\t\t\t\tio->data[i].name);\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "err:\n"
                "\tdp_parser_unmap_io_resources(parser);\n"
                "\tdevm_kfree(dev, io->data);\n"
                "\tio->data = NULL;\n"
                "\tio->len = 0;\n"
                "\treturn rc;\n",
            ),
            (
                "\tpdev = of_find_device_by_node(node);\n"
                "\tif (!pdev) {\n"
                "\t\t// This is a non-fatal error, module initialization can proceed\n"
                "\t\tDP_WARN(\"couldn't find msm-hdcp pdev\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tparser->msm_hdcp_dev = &pdev->dev;\n",
                "\tpdev = of_find_device_by_node(node);\n"
                "\tof_node_put(node);\n"
                "\tif (!pdev) {\n"
                "\t\t// This is a non-fatal error, module initialization can proceed\n"
                "\t\tDP_WARN(\"couldn't find msm-hdcp pdev\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tparser->msm_hdcp_dev = &pdev->dev;\n",
            ),
            (
                "\tfor_each_child_of_node(supply_root_node, supply_node) {\n"
                "\t\tconst char *st = NULL;\n"
                "\t\t/* vreg-name */\n"
                "\t\trc = of_property_read_string(supply_node,\n"
                "\t\t\t\"qcom,supply-name\", &st);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"error reading name. rc=%d\\n\",\n"
                "\t\t\t\t rc);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tsnprintf(mp->vreg_config[i].vreg_name,\n"
                "\t\t\tARRAY_SIZE((mp->vreg_config[i].vreg_name)), \"%s\", st);\n"
                "\t\t/* vreg-min-voltage */\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                "\t\t\t\"qcom,supply-min-voltage\", &tmp);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"error reading min volt. rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].min_voltage = tmp;\n"
                "\n"
                "\t\t/* vreg-max-voltage */\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                "\t\t\t\"qcom,supply-max-voltage\", &tmp);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"error reading max volt. rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].max_voltage = tmp;\n"
                "\n"
                "\t\t/* enable-load */\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                "\t\t\t\"qcom,supply-enable-load\", &tmp);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"error reading enable load. rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].enable_load = tmp;\n"
                "\n"
                "\t\t/* disable-load */\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                "\t\t\t\"qcom,supply-disable-load\", &tmp);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"error reading disable load. rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].disable_load = tmp;\n"
                "\n"
                "\t\tDP_DEBUG(\"%s min=%d, max=%d, enable=%d, disable=%d\\n\",\n"
                "\t\t\tmp->vreg_config[i].vreg_name,\n"
                "\t\t\tmp->vreg_config[i].min_voltage,\n"
                "\t\t\tmp->vreg_config[i].max_voltage,\n"
                "\t\t\tmp->vreg_config[i].enable_load,\n"
                "\t\t\tmp->vreg_config[i].disable_load\n"
                "\t\t\t);\n"
                "\t\t++i;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "\n"
                "error:\n"
                "\tif (mp->vreg_config) {\n"
                "\t\tdevm_kfree(&parser->pdev->dev, mp->vreg_config);\n"
                "\t\tmp->vreg_config = NULL;\n"
                "\t}\n"
                "novreg:\n"
                "\tmp->num_vreg = 0;\n"
                "\n"
                "\treturn rc;\n",
                "\tfor_each_available_child_of_node(supply_root_node, supply_node) {\n"
                "\t\tconst char *st = NULL;\n"
                "\t\t/* vreg-name */\n"
                "\t\trc = of_property_read_string(supply_node,\n"
                "\t\t\t\"qcom,supply-name\", &st);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"error reading name. rc=%d\\n\",\n"
                "\t\t\t\t rc);\n"
                "\t\t\tof_node_put(supply_node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tsnprintf(mp->vreg_config[i].vreg_name,\n"
                "\t\t\tARRAY_SIZE((mp->vreg_config[i].vreg_name)), \"%s\", st);\n"
                "\t\t/* vreg-min-voltage */\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                "\t\t\t\"qcom,supply-min-voltage\", &tmp);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"error reading min volt. rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tof_node_put(supply_node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].min_voltage = tmp;\n"
                "\n"
                "\t\t/* vreg-max-voltage */\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                "\t\t\t\"qcom,supply-max-voltage\", &tmp);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"error reading max volt. rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tof_node_put(supply_node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].max_voltage = tmp;\n"
                "\n"
                "\t\t/* enable-load */\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                "\t\t\t\"qcom,supply-enable-load\", &tmp);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"error reading enable load. rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tof_node_put(supply_node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].enable_load = tmp;\n"
                "\n"
                "\t\t/* disable-load */\n"
                "\t\trc = of_property_read_u32(supply_node,\n"
                "\t\t\t\"qcom,supply-disable-load\", &tmp);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"error reading disable load. rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tof_node_put(supply_node);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tmp->vreg_config[i].disable_load = tmp;\n"
                "\n"
                "\t\tDP_DEBUG(\"%s min=%d, max=%d, enable=%d, disable=%d\\n\",\n"
                "\t\t\tmp->vreg_config[i].vreg_name,\n"
                "\t\t\tmp->vreg_config[i].min_voltage,\n"
                "\t\t\tmp->vreg_config[i].max_voltage,\n"
                "\t\t\tmp->vreg_config[i].enable_load,\n"
                "\t\t\tmp->vreg_config[i].disable_load\n"
                "\t\t\t);\n"
                "\t\t++i;\n"
                "\t}\n"
                "\n"
                "\tof_node_put(supply_root_node);\n"
                "\treturn rc;\n"
                "\n"
                "error:\n"
                "\tif (mp->vreg_config) {\n"
                "\t\tdevm_kfree(&parser->pdev->dev, mp->vreg_config);\n"
                "\t\tmp->vreg_config = NULL;\n"
                "\t}\n"
                "novreg:\n"
                "\tof_node_put(supply_root_node);\n"
                "\tmp->num_vreg = 0;\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\tfor (i = 0; i < num_clk; i++) {\n"
                "\t\tof_property_read_string_index(dev->of_node,\n"
                "\t\t\t\t\"clock-names\", i, &clk_name);\n"
                "\n"
                "\t\tif (dp_parser_check_prefix(core_clk, clk_name))\n",
                "\tfor (i = 0; i < num_clk; i++) {\n"
                "\t\trc = of_property_read_string_index(dev->of_node,\n"
                "\t\t\t\t\"clock-names\", i, &clk_name);\n"
                "\t\tif (rc)\n"
                "\t\t\tgoto exit;\n"
                "\n"
                "\t\tif (dp_parser_check_prefix(core_clk, clk_name))\n",
            ),
            (
                "\tif (!core_power->clk_config) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n",
                "\tif (!core_power->clk_config) {\n"
                "\t\tcore_power->num_clk = 0;\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto exit;\n"
                "\t}\n",
            ),
            (
                "\tnum_clk = of_property_count_strings(dev->of_node, \"clock-names\");\n"
                "\n"
                "\tfor (i = 0; i < num_clk; i++) {\n"
                "\t\tof_property_read_string_index(dev->of_node, \"clock-names\",\n"
                "\t\t\t\ti, &clk_name);\n",
                "\tnum_clk = of_property_count_strings(dev->of_node, \"clock-names\");\n"
                "\tif (num_clk <= 0) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < num_clk; i++) {\n"
                "\t\trc = of_property_read_string_index(dev->of_node, \"clock-names\",\n"
                "\t\t\t\ti, &clk_name);\n"
                "\t\tif (rc)\n"
                "\t\t\tgoto exit;\n",
            ),
            (
                "\tif (!dp_parser) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tio = &dp_parser->io;\n"
                "\n"
                "\tfor (i = 0; i < io->len; i++) {\n"
                "\t\tstruct dp_io_data *data = &io->data[i];\n"
                "\n"
                "\t\tif (!strcmp(data->name, name))\n"
                "\t\t\treturn data;\n"
                "\t}\n",
                "\tif (!dp_parser || !name || !dp_parser->io.data) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tio = &dp_parser->io;\n"
                "\n"
                "\tfor (i = 0; i < io->len; i++) {\n"
                "\t\tstruct dp_io_data *data = &io->data[i];\n"
                "\n"
                "\t\tif (data->name && !strcmp(data->name, name))\n"
                "\t\t\treturn data;\n"
                "\t}\n",
            ),
            (
                "\tif (!dp_parser) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tio = &dp_parser->io;\n"
                "\n"
                "\tfor (i = 0; i < io->len; i++) {\n"
                "\t\tstruct dp_io_data *data = &io->data[i];\n"
                "\n"
                "\t\tif (!strcmp(data->name, name)) {\n",
                "\tif (!dp_parser || !name || !dp_parser->io.data) {\n"
                "\t\tDP_ERR(\"invalid input\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tio = &dp_parser->io;\n"
                "\n"
                "\tfor (i = 0; i < io->len; i++) {\n"
                "\t\tstruct dp_io_data *data = &io->data[i];\n"
                "\n"
                "\t\tif (data->name && !strcmp(data->name, name)) {\n",
            ),
            (
                "struct dp_parser *dp_parser_get(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct dp_parser *parser;\n"
                "\n"
                "\tparser = devm_kzalloc(&pdev->dev, sizeof(*parser), GFP_KERNEL);\n",
                "struct dp_parser *dp_parser_get(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct dp_parser *parser;\n"
                "\n"
                "\tif (!pdev)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tparser = devm_kzalloc(&pdev->dev, sizeof(*parser), GFP_KERNEL);\n",
            ),
            (
                "\tdp_parser_clear_io_buf(parser);\n"
                "\tdevm_kfree(&parser->pdev->dev, parser->io.data);\n"
                "\tdevm_kfree(&parser->pdev->dev, parser);\n",
                "\tdp_parser_clear_io_buf(parser);\n"
                "\tdp_parser_unmap_io_resources(parser);\n"
                "\tif (parser->msm_hdcp_dev) {\n"
                "\t\tput_device(parser->msm_hdcp_dev);\n"
                "\t\tparser->msm_hdcp_dev = NULL;\n"
                "\t}\n"
                "\tdevm_kfree(&parser->pdev->dev, parser->io.data);\n"
                "\tdevm_kfree(&parser->pdev->dev, parser);\n",
            ),
        ],
    )

    # =========================================================================
    # 20. techpack/display/msm/dp/dp_pll.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_pll.c",
        "/* COS17_R8_W4_DP_PLL_FIX */",
        "dp_pll.c guard NULL pll in dp_pll_put",
        [
            (
                "void dp_pll_put(struct dp_pll *pll)\n"
                "{\n"
                "\tdp_pll_clock_unregister(pll);\n"
                "\tkfree(pll);\n"
                "}\n",
                "void dp_pll_put(struct dp_pll *pll)\n"
                "{\n"
                "\tif (!pll) /* COS17_R8_W4_DP_PLL_FIX */\n"
                "\t\treturn;\n"
                "\n"
                "\tdp_pll_clock_unregister(pll);\n"
                "\tkfree(pll);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 21. techpack/display/msm/dp/dp_pll_5nm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_pll_5nm.c",
        "/* COS17_R8_W4_DP_PLL_5NM_FIX */",
        "dp_pll_5nm.c fix uninit mux val, vco error handling, regmap IS_ERR, and clock unregister cleanup",
        [
            (
                "\tif (is_gdsc_disabled(pll))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tauxclk_div = dp_pll_read(dp_phy, DP_PHY_VCO_DIV);\n",
                "\t*val = 0; /* COS17_R8_W4_DP_PLL_5NM_FIX */\n"
                "\tif (is_gdsc_disabled(pll))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tauxclk_div = dp_pll_read(dp_phy, DP_PHY_VCO_DIV);\n",
            ),
            (
                "\trc = dp_config_vco_rate_5nm(vco, rate);\n"
                "\tif (rc)\n"
                "\t\tDP_ERR(\"Failed to set clk rate\\n\");\n"
                "\n"
                "\tvco->rate = rate;\n"
                "\n"
                "\treturn 0;\n",
                "\trc = dp_config_vco_rate_5nm(vco, rate);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"Failed to set clk rate\\n\");\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tvco->rate = rate;\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tstruct dp_pll_vco_clk *vco;\n"
                "\tstruct dp_pll *pll;\n"
                "\n"
                "\tif (!hw) {\n"
                "\t\tDP_ERR(\"invalid input parameters\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tvco = to_dp_vco_hw(hw);\n"
                "\tpll = vco->priv;\n"
                "\n"
                "\tDP_DEBUG(\"rate=%ld\\n\", vco->rate);\n"
                "\n"
                "\t/*\n"
                "\t * Enable DP_PM_PLL regulator if the PLL revision is 5nm-V1 and the\n"
                "\t * link rate is 8.1Gbps. This will result in voting to place Mx rail in\n"
                "\t * turbo as required for V1 hardware PLL functionality.\n"
                "\t */\n"
                "\tif (pll->revision == DP_PLL_5NM_V1 &&\n"
                "\t\t\tvco->rate == DP_VCO_HSCLK_RATE_8100MHZDIV1000)\n"
                "\t\tdp_regulator_enable_5nm(pll->parser, DP_PLL_PM, true);\n"
                "\n"
                "\tif ((pll->vco_cached_rate != 0)\n"
                "\t\t&& (pll->vco_cached_rate == vco->rate)) {\n"
                "\t\trc = dp_vco_set_rate_5nm(hw, pll->vco_cached_rate,\n"
                "\t\t\t\tpll->vco_cached_rate);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"index=%d vco_set_rate failed. rc=%d\\n\",\n"
                "\t\t\t\trc, pll->index);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\trc = dp_pll_enable_5nm(hw);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"ndx=%d failed to enable dp pll\\n\", pll->index);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "error:\n"
                "\treturn rc;\n",
                "\tstruct dp_pll_vco_clk *vco;\n"
                "\tstruct dp_pll *pll;\n"
                "\tbool reg_enabled = false;\n"
                "\n"
                "\tif (!hw) {\n"
                "\t\tDP_ERR(\"invalid input parameters\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tvco = to_dp_vco_hw(hw);\n"
                "\tpll = vco->priv;\n"
                "\n"
                "\tDP_DEBUG(\"rate=%ld\\n\", vco->rate);\n"
                "\n"
                "\t/*\n"
                "\t * Enable DP_PM_PLL regulator if the PLL revision is 5nm-V1 and the\n"
                "\t * link rate is 8.1Gbps. This will result in voting to place Mx rail in\n"
                "\t * turbo as required for V1 hardware PLL functionality.\n"
                "\t */\n"
                "\tif (pll->revision == DP_PLL_5NM_V1 &&\n"
                "\t\t\tvco->rate == DP_VCO_HSCLK_RATE_8100MHZDIV1000) {\n"
                "\t\tif (!dp_regulator_enable_5nm(pll->parser, DP_PLL_PM, true))\n"
                "\t\t\treg_enabled = true;\n"
                "\t}\n"
                "\n"
                "\tif ((pll->vco_cached_rate != 0)\n"
                "\t\t&& (pll->vco_cached_rate == vco->rate)) {\n"
                "\t\trc = dp_vco_set_rate_5nm(hw, pll->vco_cached_rate,\n"
                "\t\t\t\tpll->vco_cached_rate);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDP_ERR(\"index=%d vco_set_rate failed. rc=%d\\n\",\n"
                "\t\t\t\trc, pll->index);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\trc = dp_pll_enable_5nm(hw);\n"
                "\tif (rc) {\n"
                "\t\tDP_ERR(\"ndx=%d failed to enable dp pll\\n\", pll->index);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "error:\n"
                "\tif (rc && reg_enabled)\n"
                "\t\tdp_regulator_enable_5nm(pll->parser, DP_PLL_PM, false);\n"
                "\treturn rc;\n",
            ),
            (
                "\t/* Set the new parent of mux if there is a new valid parent */\n"
                "\tif (hw->clk && req->best_parent_hw->clk)\n"
                "\t\tclk_set_parent(hw->clk, req->best_parent_hw->clk);\n",
                "\t/* Set the new parent of mux if there is a new valid parent */\n"
                "\tif (hw->clk && req->best_parent_hw && req->best_parent_hw->clk)\n"
                "\t\tclk_set_parent(hw->clk, req->best_parent_hw->clk);\n",
            ),
            (
                "\tif (!pll->clk_data->clks) {\n"
                "\t\tkfree(pll->clk_data);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tpll->clk_data->clk_num = num_clks;\n"
                "\n"
                "\tpll->priv = &dp_pdb;\n"
                "\tdp_pdb.pll = pll;\n"
                "\n"
                "\t/* Set client data for vco, mux and div clocks */\n"
                "\tregmap = regmap_init(&pdev->dev, &dp_pixel_mux_regmap_ops,\n"
                "\t\t\tpll, &dp_pll_5nm_cfg);\n"
                "\tmux_clk_ops = clk_regmap_mux_closest_ops;\n"
                "\tmux_clk_ops.determine_rate = clk_mux_determine_rate;\n"
                "\tmux_clk_ops.recalc_rate = mux_recalc_rate;\n"
                "\n"
                "\tdp_vco_clk.priv = pll;\n"
                "\tdp_phy_pll_vco_div_clk.clkr.regmap = regmap;\n",
                "\tif (!pll->clk_data->clks) {\n"
                "\t\tkfree(pll->clk_data);\n"
                "\t\tpll->clk_data = NULL;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tpll->clk_data->clk_num = num_clks;\n"
                "\n"
                "\tpll->priv = &dp_pdb;\n"
                "\tdp_pdb.pll = pll;\n"
                "\n"
                "\t/* Set client data for vco, mux and div clocks */\n"
                "\tregmap = regmap_init(&pdev->dev, &dp_pixel_mux_regmap_ops,\n"
                "\t\t\tpll, &dp_pll_5nm_cfg);\n"
                "\tif (IS_ERR(regmap)) {\n"
                "\t\tDP_ERR(\"regmap init failed: %ld\\n\", PTR_ERR(regmap));\n"
                "\t\trc = PTR_ERR(regmap);\n"
                "\t\tgoto clk_reg_fail;\n"
                "\t}\n"
                "\tmux_clk_ops = clk_regmap_mux_closest_ops;\n"
                "\tmux_clk_ops.determine_rate = clk_mux_determine_rate;\n"
                "\tmux_clk_ops.recalc_rate = mux_recalc_rate;\n"
                "\n"
                "\tdp_vco_clk.priv = pll;\n"
                "\tdp_phy_pll_vco_div_clk.clkr.regmap = regmap;\n",
            ),
            (
                "void dp_pll_clock_unregister_5nm(struct dp_pll *pll)\n"
                "{\n"
                "\tkfree(pll->clk_data->clks);\n"
                "\tkfree(pll->clk_data);\n"
                "}\n",
                "void dp_pll_clock_unregister_5nm(struct dp_pll *pll)\n"
                "{\n"
                "\tunsigned int i;\n"
                "\n"
                "\tif (!pll)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (pll->pdev && pll->pdev->dev.of_node)\n"
                "\t\tof_clk_del_provider(pll->pdev->dev.of_node);\n"
                "\n"
                "\tif (pll->clk_data) {\n"
                "\t\tif (pll->clk_data->clks) {\n"
                "\t\t\tfor (i = 0; i < pll->clk_data->clk_num; i++) {\n"
                "\t\t\t\tif (!IS_ERR_OR_NULL(pll->clk_data->clks[i]))\n"
                "\t\t\t\t\tclk_unregister(pll->clk_data->clks[i]);\n"
                "\t\t\t}\n"
                "\t\t\tkfree(pll->clk_data->clks);\n"
                "\t\t}\n"
                "\t\tkfree(pll->clk_data);\n"
                "\t\tpll->clk_data = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (pll->revision != EDP_PLL_7NM &&\n"
                "\t\t\t!IS_ERR_OR_NULL(dp_phy_pll_vco_div_clk.clkr.regmap)) {\n"
                "\t\tregmap_exit(dp_phy_pll_vco_div_clk.clkr.regmap);\n"
                "\t\tdp_phy_pll_vco_div_clk.clkr.regmap = NULL;\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 22. techpack/display/msm/dp/dp_power.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/dp_power.c",
        "/* COS17_R8_W4_DP_POWER_FIX */",
        "dp_power.c fix partial clk_init unwind, clk_enable OOB/DP_CORE_PM typo, gpio unwind/bounds, and NULL guards",
        [
            (
                "\t\t\trc = msm_dss_get_clk(dev, pm->clk_config, pm->num_clk);\n"
                "\t\t\tif (rc) {\n"
                "\t\t\t\tDP_ERR(\"failed to get %s clk. err=%d\\n\",\n"
                "\t\t\t\t\tdp_parser_pm_name(module), rc);\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n",
                "\t\t\trc = msm_dss_get_clk(dev, pm->clk_config, pm->num_clk); /* COS17_R8_W4_DP_POWER_FIX */\n"
                "\t\t\tif (rc) {\n"
                "\t\t\t\tDP_ERR(\"failed to get %s clk. err=%d\\n\",\n"
                "\t\t\t\t\tdp_parser_pm_name(module), rc);\n"
                "\t\t\t\twhile (module > DP_CORE_PM) {\n"
                "\t\t\t\t\tmodule--;\n"
                "\t\t\t\t\tpm = &power->parser->mp[module];\n"
                "\t\t\t\t\tif (pm->num_clk)\n"
                "\t\t\t\t\t\tmsm_dss_put_clk(pm->clk_config, pm->num_clk);\n"
                "\t\t\t\t}\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\tif (power->pixel1_clk_rcg)\n"
                "\t\t\tclk_put(power->pixel1_clk_rcg);\n"
                "\n"
                "\t\tif (power->pixel_parent)\n"
                "\t\t\tclk_put(power->pixel_parent);\n"
                "\n"
                "\t\tif (power->pixel_clk_rcg)\n"
                "\t\t\tclk_put(power->pixel_clk_rcg);\n"
                "\n"
                "\t\tif (power->link_parent)\n"
                "\t\t\tclk_put(power->link_parent);\n"
                "\n"
                "\t\tif (power->link_clk_rcg)\n"
                "\t\t\tclk_put(power->link_clk_rcg);\n"
                "\n"
                "\t\tdp_power_clk_put(power);\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "\n"
                "err_pixel1_clk_rcg:\n"
                "\tclk_put(power->pixel_parent);\n"
                "err_pixel_parent:\n"
                "\tclk_put(power->pixel_clk_rcg);\n",
                "\t\tif (power->pixel1_clk_rcg) {\n"
                "\t\t\tclk_put(power->pixel1_clk_rcg);\n"
                "\t\t\tpower->pixel1_clk_rcg = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (power->pixel_parent) {\n"
                "\t\t\tclk_put(power->pixel_parent);\n"
                "\t\t\tpower->pixel_parent = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (power->pixel_clk_rcg) {\n"
                "\t\t\tclk_put(power->pixel_clk_rcg);\n"
                "\t\t\tpower->pixel_clk_rcg = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (power->link_parent) {\n"
                "\t\t\tclk_put(power->link_parent);\n"
                "\t\t\tpower->link_parent = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (power->link_clk_rcg) {\n"
                "\t\t\tclk_put(power->link_clk_rcg);\n"
                "\t\t\tpower->link_clk_rcg = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tdp_power_clk_put(power);\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "\n"
                "err_pixel1_clk_rcg:\n"
                "\tclk_put(power->pixel_parent);\n"
                "\tpower->pixel_parent = NULL;\n"
                "err_pixel_parent:\n"
                "\tclk_put(power->pixel_clk_rcg);\n"
                "\tpower->pixel_clk_rcg = NULL;\n",
            ),
            (
                "static int dp_power_clk_enable(struct dp_power *dp_power,\n"
                "\t\tenum dp_pm_type pm_type, bool enable)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dss_module_power *mp;\n"
                "\tstruct dp_power_private *power;\n"
                "\n"
                "\tif (!dp_power) {\n"
                "\t\tDP_ERR(\"invalid power data\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tpower = container_of(dp_power, struct dp_power_private, dp_power);\n"
                "\n"
                "\tmp = &power->parser->mp[pm_type];\n"
                "\n"
                "\tif (pm_type >= DP_MAX_PM) {\n",
                "static int dp_power_clk_enable(struct dp_power *dp_power,\n"
                "\t\tenum dp_pm_type pm_type, bool enable)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dp_power_private *power;\n"
                "\n"
                "\tif (!dp_power) {\n"
                "\t\tDP_ERR(\"invalid power data\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tpower = container_of(dp_power, struct dp_power_private, dp_power);\n"
                "\n"
                "\tif (pm_type >= DP_MAX_PM) {\n",
            ),
            (
                "\t\tif ((pm_type == DP_CTRL_PM) && (!power->core_clks_on)) {\n"
                "\t\t\tDP_DEBUG(\"Need to enable core clks before link clks\\n\");\n"
                "\n"
                "\t\t\trc = dp_power_clk_set_rate(power, pm_type, enable);\n",
                "\t\tif ((pm_type == DP_CTRL_PM) && (!power->core_clks_on)) {\n"
                "\t\t\tDP_DEBUG(\"Need to enable core clks before link clks\\n\");\n"
                "\n"
                "\t\t\trc = dp_power_clk_set_rate(power, DP_CORE_PM, enable);\n",
            ),
            (
                "\tif (pm_type == DP_LINK_PM && enable && power->link_parent) {\n"
                "\t\trc = clk_set_parent(power->link_clk_rcg, power->link_parent);\n",
                "\tif (pm_type == DP_LINK_PM && enable &&\n"
                "\t\t\tpower->link_clk_rcg && power->link_parent) {\n"
                "\t\trc = clk_set_parent(power->link_clk_rcg, power->link_parent);\n",
            ),
            (
                "\tdev = &power->pdev->dev;\n"
                "\tmp = &power->parser->mp[DP_CORE_PM];\n"
                "\n"
                "\tfor (i = 0; i < ARRAY_SIZE(gpio_names); i++) {\n"
                "\t\tunsigned int gpio = mp->gpio_config[i].gpio;\n"
                "\n"
                "\t\tif (gpio_is_valid(gpio)) {\n"
                "\t\t\trc = gpio_request(gpio, gpio_names[i]);\n"
                "\t\t\tif (rc) {\n"
                "\t\t\t\tDP_ERR(\"request %s gpio failed, rc=%d\\n\",\n"
                "\t\t\t\t\t       gpio_names[i], rc);\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "error:\n"
                "\tfor (i = 0; i < ARRAY_SIZE(gpio_names); i++) {\n"
                "\t\tunsigned int gpio = mp->gpio_config[i].gpio;\n"
                "\n"
                "\t\tif (gpio_is_valid(gpio))\n"
                "\t\t\tgpio_free(gpio);\n"
                "\t}\n"
                "\treturn rc;\n",
                "\tdev = &power->pdev->dev;\n"
                "\tmp = &power->parser->mp[DP_CORE_PM];\n"
                "\tif (!mp->gpio_config || mp->num_gpio < ARRAY_SIZE(gpio_names))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < ARRAY_SIZE(gpio_names); i++) {\n"
                "\t\tunsigned int gpio = mp->gpio_config[i].gpio;\n"
                "\n"
                "\t\tif (gpio_is_valid(gpio)) {\n"
                "\t\t\trc = gpio_request(gpio, gpio_names[i]);\n"
                "\t\t\tif (rc) {\n"
                "\t\t\t\tDP_ERR(\"request %s gpio failed, rc=%d\\n\",\n"
                "\t\t\t\t\t       gpio_names[i], rc);\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "error:\n"
                "\twhile (--i >= 0) {\n"
                "\t\tunsigned int gpio = mp->gpio_config[i].gpio;\n"
                "\n"
                "\t\tif (gpio_is_valid(gpio))\n"
                "\t\t\tgpio_free(gpio);\n"
                "\t}\n"
                "\treturn rc;\n",
            ),
            (
                "\tstruct dss_module_power *mp = &power->parser->mp[DP_CORE_PM];\n"
                "\tstruct dss_gpio *config = mp->gpio_config;\n"
                "\n"
                "\tfor (i = 0; i <= DP_GPIO_CMN_MAX; i++) {\n",
                "\tstruct dss_module_power *mp = &power->parser->mp[DP_CORE_PM];\n"
                "\tstruct dss_gpio *config = mp->gpio_config;\n"
                "\n"
                "\tif (!config || mp->num_gpio <= DP_GPIO_CMN_MAX)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (i = 0; i <= DP_GPIO_CMN_MAX; i++) {\n",
            ),
            (
                "\tmp = &power->parser->mp[DP_CORE_PM];\n"
                "\tconfig = mp->gpio_config;\n"
                "\n"
                "\tif (enable) {\n",
                "\tmp = &power->parser->mp[DP_CORE_PM];\n"
                "\tconfig = mp->gpio_config;\n"
                "\tif (!config)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (enable) {\n",
            ),
            (
                "\tif (!drm_dev) {\n"
                "\t\tDP_ERR(\"invalid drm_dev\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!dp_power || !drm_dev) {\n"
                "\t\tDP_ERR(\"invalid power/drm_dev\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (!clk_name) {\n"
                "\t\tDP_ERR(\"invalid pointer for clk_name\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (!dp_power || !dp_power->phandle || !clk_name) {\n"
                "\t\tDP_ERR(\"invalid pointer for clk_name\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\tif ((pin_state >= DP_GPIO_EDP_MIN) && (pin_state < DP_GPIO_EDP_MAX)) {\n",
                "\tif ((pin_state >= DP_GPIO_EDP_MIN) && (pin_state < DP_GPIO_EDP_MAX) &&\n"
                "\t\t\t(pin_state < mp->num_gpio)) {\n",
            ),
        ],
    )

    # =========================================================================
    # 23. techpack/display/msm/dp/edp_pll_7nm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dp/edp_pll_7nm.c",
        "/* COS17_R8_W4_EDP_PLL_7NM_FIX */",
        "edp_pll_7nm.c fix %s format crash on rate, unsigned long recalc_rate error, NULL parent_rate, div0, and clk_data NULL",
        [
            (
                "\trc = edp_vco_set_rate_7nm(pll, rate);\n"
                "\tif (rc < 0) {\n"
                "\t\tDP_ERR(\"pll rate %s set failed\\n\", rate);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\trc = edp_vco_set_rate_7nm(pll, rate); /* COS17_R8_W4_EDP_PLL_7NM_FIX */\n"
                "\tif (rc < 0) {\n"
                "\t\tDP_ERR(\"pll rate %lu set failed\\n\", rate);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\tif (!hw) {\n"
                "\t\tDP_ERR(\"invalid input parameters\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpll_link = to_dp_vco_hw(hw);\n"
                "\tpll = pll_link->priv;\n"
                "\n"
                "\trate = pll->vco_cached_rate;\n",
                "\tif (!hw) {\n"
                "\t\tDP_ERR(\"invalid input parameters\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tpll_link = to_dp_vco_hw(hw);\n"
                "\tpll = pll_link->priv;\n"
                "\n"
                "\trate = pll->vco_cached_rate;\n",
            ),
            (
                "\tif (!hw) {\n"
                "\t\tDP_ERR(\"invalid input parameters\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpll_link = to_dp_vco_hw(hw);\n"
                "\tpll = pll_link->priv;\n"
                "\n"
                "\treturn edp_pll_vco_div_clk_get_rate(pll);\n",
                "\tif (!hw) {\n"
                "\t\tDP_ERR(\"invalid input parameters\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tpll_link = to_dp_vco_hw(hw);\n"
                "\tpll = pll_link->priv;\n"
                "\n"
                "\treturn edp_pll_vco_div_clk_get_rate(pll);\n",
            ),
            (
                "static long edp_pll_vco_div_clk_round(struct clk_hw *hw, unsigned long rate,\n"
                "\t\t\tunsigned long *parent_rate)\n"
                "{\n"
                "\treturn edp_pll_vco_div_clk_recalc_rate(hw, *parent_rate);\n"
                "}\n",
                "static long edp_pll_vco_div_clk_round(struct clk_hw *hw, unsigned long rate,\n"
                "\t\t\tunsigned long *parent_rate)\n"
                "{\n"
                "\treturn edp_pll_vco_div_clk_recalc_rate(hw,\n"
                "\t\t\tparent_rate ? *parent_rate : 0);\n"
                "}\n",
            ),
            (
                "\trate /= 1000;\n"
                "\n"
                "\trc = edp_vco_clk_set_div(pll, pll->vco_cached_rate / rate);\n",
                "\trate /= 1000;\n"
                "\tif (!rate) {\n"
                "\t\tDP_ERR(\"invalid divider rate\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc = edp_vco_clk_set_div(pll, pll->vco_cached_rate / rate);\n",
            ),
            (
                "\tif (!pll->clk_data->clks) {\n"
                "\t\tkfree(pll->clk_data);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\tif (!pll->clk_data->clks) {\n"
                "\t\tkfree(pll->clk_data);\n"
                "\t\tpll->clk_data = NULL;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
        ],
    )
