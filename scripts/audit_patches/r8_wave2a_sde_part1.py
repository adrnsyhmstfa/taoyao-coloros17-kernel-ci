"""Round 8 Wave 2A deep semantic kernel audit fixes: techpack/display/msm/sde/ Part 1 (21/25 files)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 8 Wave 2A SDE display driver fixes (Part 1)."""
    # =========================================================================
    # 1. techpack/display/msm/sde/sde_color_processing.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_color_processing.c",
        "/* COS17_R8_W2A_SDE_COLOR_PROCESSING_FIX */",
        "sde_color_processing.c bounds, NULL, div-by-zero, list_empty, and LTM error cleanup fixes",
        [
            (
                "static void update_pu_feature_enable(struct sde_crtc *sde_crtc,\n"
                "\t\tu32 feature, bool enable)\n"
                "{\n"
                "\tif (!sde_crtc || feature > SDE_CP_CRTC_MAX_PU_FEATURES) {\n",
                "static void update_pu_feature_enable(struct sde_crtc *sde_crtc,\n"
                "\t\tu32 feature, bool enable)\n"
                "{\n"
                "\tif (!sde_crtc || feature >= SDE_CP_CRTC_MAX_PU_FEATURES) { /* COS17_R8_W2A_SDE_COLOR_PROCESSING_FIX */\n",
            ),
            (
                "static int set_lm_gc_feature(struct sde_hw_dspp *hw_dspp,\n"
                "\t\t\t     struct sde_hw_cp_cfg *hw_cfg,\n"
                "\t\t\t     struct sde_crtc *hw_crtc)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct sde_hw_mixer *hw_lm = (struct sde_hw_mixer *)hw_cfg->mixer_info;\n"
                "\n"
                "\tif (!hw_lm->ops.setup_gc)\n",
                "static int set_lm_gc_feature(struct sde_hw_dspp *hw_dspp,\n"
                "\t\t\t     struct sde_hw_cp_cfg *hw_cfg,\n"
                "\t\t\t     struct sde_crtc *hw_crtc)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct sde_hw_mixer *hw_lm;\n"
                "\n"
                "\tif (!hw_cfg || !hw_cfg->mixer_info)\n"
                "\t\treturn -EINVAL;\n"
                "\thw_lm = (struct sde_hw_mixer *)hw_cfg->mixer_info;\n"
                "\n"
                "\tif (!hw_lm->ops.setup_gc)\n",
            ),
            (
                "\t/* rc data should be programmed once if dspp are in multi-pipe mode */\n"
                "\tif (hw_dspp->cap->sblk->rc.idx % hw_cfg->num_of_mixers == 0) {\n",
                "\t/* rc data should be programmed once if dspp are in multi-pipe mode */\n"
                "\tif (!hw_cfg->num_of_mixers) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tif (hw_dspp->cap->sblk->rc.idx % hw_cfg->num_of_mixers == 0) {\n",
            ),
            (
                "\tif (!hw_cfg || hw_cfg->len != sizeof(struct sde_drm_roi_v1)) {\n"
                "\t\tSDE_ERROR(\"invalid payload\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\troi_list = hw_cfg->payload;\n"
                "\tif (roi_list->num_rects > 1) {\n",
                "\tif (!hw_cfg || !hw_cfg->payload ||\n"
                "\t\t\thw_cfg->len != sizeof(struct sde_drm_roi_v1)) {\n"
                "\t\tSDE_ERROR(\"invalid payload\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\troi_list = hw_cfg->payload;\n"
                "\tif (!roi_list->num_rects)\n"
                "\t\treturn 0;\n"
                "\tif (roi_list->num_rects > 1) {\n",
            ),
            (
                "\tif (!found || !(prop_node->prop_flags & DRM_MODE_PROP_RANGE)) {\n"
                "\t\tDRM_ERROR(\"local blob create failed prop found %d flags %d\\n\",\n"
                "\t\t       found, prop_node->prop_flags);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tblob_ptr = drm_property_create_blob(crtc->dev, len, NULL);\n"
                "\tret = (IS_ERR_OR_NULL(blob_ptr)) ? PTR_ERR(blob_ptr) : 0;\n",
                "\tif (!found || !(prop_node->prop_flags & DRM_MODE_PROP_RANGE)) {\n"
                "\t\tDRM_ERROR(\"local blob create failed prop found %d flags %d\\n\",\n"
                "\t\t       found, found ? prop_node->prop_flags : 0);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tblob_ptr = drm_property_create_blob(crtc->dev, len, NULL);\n"
                "\tret = IS_ERR_OR_NULL(blob_ptr) ?\n"
                "\t\t\t(blob_ptr ? PTR_ERR(blob_ptr) : -ENOMEM) : 0;\n",
            ),
            (
                "\tstruct sde_hw_reg_dma_ops *dma_ops = sde_reg_dma_get_ops();\n"
                "\n"
                "\tfor (j = 0; j < list_size; j++) {\n",
                "\tstruct sde_hw_reg_dma_ops *dma_ops = sde_reg_dma_get_ops();\n"
                "\n"
                "\tif (!dma_ops || !dma_ops->last_command_sb)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (j = 0; j < list_size; j++) {\n",
            ),
            (
                "\tfor (i = 0; i < num_mixers; i++) {\n"
                "\t\tctl = sde_crtc->mixers[i].hw_ctl;\n"
                "\t\tdspp = sde_crtc->mixers[i].hw_dspp;\n"
                "\t\tif (ctl && ctl->ops.update_bitmask_dspp_subblk) {\n",
                "\tfor (i = 0; i < num_mixers && i < ARRAY_SIZE(sde_crtc->mixers); i++) {\n"
                "\t\tctl = sde_crtc->mixers[i].hw_ctl;\n"
                "\t\tdspp = sde_crtc->mixers[i].hw_dspp;\n"
                "\t\tif (!dspp)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (ctl && ctl->ops.update_bitmask_dspp_subblk) {\n",
            ),
            (
                "\tmemset(&hw_cfg, 0, sizeof(hw_cfg));\n"
                "\thw_cfg.num_of_mixers = sde_crtc->num_mixers;\n"
                "\thw_cfg.payload = &sde_crtc_state->user_roi_list;\n"
                "\thw_cfg.len = sizeof(sde_crtc_state->user_roi_list);\n"
                "\tfor (i = 0; i < hw_cfg.num_of_mixers; i++)\n"
                "\t\thw_cfg.dspp[i] = sde_crtc->mixers[i].hw_dspp;\n",
                "\tmemset(&hw_cfg, 0, sizeof(hw_cfg));\n"
                "\thw_cfg.num_of_mixers = min_t(u32, sde_crtc->num_mixers,\n"
                "\t\t\tmin_t(u32, ARRAY_SIZE(hw_cfg.dspp),\n"
                "\t\t\t      ARRAY_SIZE(sde_crtc->mixers)));\n"
                "\thw_cfg.payload = &sde_crtc_state->user_roi_list;\n"
                "\thw_cfg.len = sizeof(sde_crtc_state->user_roi_list);\n"
                "\tfor (i = 0; i < hw_cfg.num_of_mixers; i++)\n"
                "\t\thw_cfg.dspp[i] = sde_crtc->mixers[i].hw_dspp;\n",
            ),
            (
                "\tmemset(&hw_cfg, 0, sizeof(hw_cfg));\n"
                "\thw_cfg.num_of_mixers = sde_crtc->num_mixers;\n"
                "\thw_cfg.broadcast_disabled = catalog->dma_cfg.broadcast_disabled;\n"
                "\thw_cfg.payload = &sde_crtc_state->user_roi_list;\n"
                "\thw_cfg.len = sizeof(sde_crtc_state->user_roi_list);\n"
                "\tfor (i = 0; i < hw_cfg.num_of_mixers; i++)\n"
                "\t\thw_cfg.dspp[i] = sde_crtc->mixers[i].hw_dspp;\n",
                "\tmemset(&hw_cfg, 0, sizeof(hw_cfg));\n"
                "\thw_cfg.num_of_mixers = min_t(u32, sde_crtc->num_mixers,\n"
                "\t\t\tmin_t(u32, ARRAY_SIZE(hw_cfg.dspp),\n"
                "\t\t\t      ARRAY_SIZE(sde_crtc->mixers)));\n"
                "\thw_cfg.broadcast_disabled = catalog->dma_cfg.broadcast_disabled;\n"
                "\thw_cfg.payload = &sde_crtc_state->user_roi_list;\n"
                "\thw_cfg.len = sizeof(sde_crtc_state->user_roi_list);\n"
                "\tfor (i = 0; i < hw_cfg.num_of_mixers; i++)\n"
                "\t\thw_cfg.dspp[i] = sde_crtc->mixers[i].hw_dspp;\n",
            ),
            (
                "static void sde_cp_ad_interrupt_cb(void *arg, int irq_idx)\n"
                "{\n"
                "\tstruct sde_crtc *crtc = arg;\n"
                "\n"
                "\tsde_crtc_event_queue(&crtc->base, sde_cp_notify_ad_event,\n"
                "\t\t\t\t\t\t\tNULL, true);\n"
                "}\n",
                "static void sde_cp_ad_interrupt_cb(void *arg, int irq_idx)\n"
                "{\n"
                "\tstruct sde_crtc *crtc = arg;\n"
                "\n"
                "\tif (!crtc)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_crtc_event_queue(&crtc->base, sde_cp_notify_ad_event,\n"
                "\t\t\t\t\t\t\tNULL, true);\n"
                "}\n",
            ),
            (
                "\tfor (i = 0; i < num_mixers; i++) {\n"
                "\t\thw_lm = crtc->mixers[i].hw_lm;\n"
                "\t\thw_dspp = crtc->mixers[i].hw_dspp;\n"
                "\t\tif (!hw_lm->cfg.right_mixer)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (!hw_dspp)\n"
                "\t\treturn;\n",
                "\tfor (i = 0; i < num_mixers && i < ARRAY_SIZE(crtc->mixers); i++) {\n"
                "\t\thw_lm = crtc->mixers[i].hw_lm;\n"
                "\t\thw_dspp = crtc->mixers[i].hw_dspp;\n"
                "\t\tif (hw_lm && !hw_lm->cfg.right_mixer)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (!hw_dspp || !hw_dspp->ops.ad_read_intr_resp)\n"
                "\t\treturn;\n",
            ),
            (
                "\tfor (i = 0; i < num_mixers; i++) {\n"
                "\t\thw_lm = crtc->mixers[i].hw_lm;\n"
                "\t\thw_dspp = crtc->mixers[i].hw_dspp;\n"
                "\t\tif (!hw_lm->cfg.right_mixer)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (!hw_dspp) {\n"
                "\t\tDRM_ERROR(\"invalid dspp\\n\");\n"
                "\t\tret = -EINVAL;\n",
                "\tfor (i = 0; i < num_mixers && i < ARRAY_SIZE(crtc->mixers); i++) {\n"
                "\t\thw_lm = crtc->mixers[i].hw_lm;\n"
                "\t\thw_dspp = crtc->mixers[i].hw_dspp;\n"
                "\t\tif (hw_lm && !hw_lm->cfg.right_mixer)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (!hw_dspp) {\n"
                "\t\tDRM_ERROR(\"invalid dspp\\n\");\n"
                "\t\tret = -EINVAL;\n",
            ),
            (
                "static void sde_cp_ad_set_prop(struct sde_crtc *sde_crtc,\n"
                "\t\tenum ad_property ad_prop)\n"
                "{\n"
                "\tstruct sde_ad_hw_cfg ad_cfg;\n"
                "\tstruct sde_hw_cp_cfg hw_cfg;\n",
                "static void sde_cp_ad_set_prop(struct sde_crtc *sde_crtc,\n"
                "\t\tenum ad_property ad_prop)\n"
                "{\n"
                "\tstruct sde_ad_hw_cfg ad_cfg;\n"
                "\tstruct sde_hw_cp_cfg hw_cfg = { 0 };\n",
            ),
            (
                "static void sde_cp_hist_interrupt_cb(void *arg, int irq_idx)\n"
                "{\n"
                "\tstruct sde_crtc *crtc = arg;\n"
                "\tstruct drm_crtc *crtc_drm = &crtc->base;\n"
                "\tstruct sde_hw_dspp *hw_dspp;\n"
                "\tu32 lock_hist = 1;\n"
                "\tu32 i;\n"
                "\n"
                "\t/* lock histogram buffer */\n",
                "static void sde_cp_hist_interrupt_cb(void *arg, int irq_idx)\n"
                "{\n"
                "\tstruct sde_crtc *crtc = arg;\n"
                "\tstruct drm_crtc *crtc_drm;\n"
                "\tstruct sde_hw_dspp *hw_dspp;\n"
                "\tu32 lock_hist = 1;\n"
                "\tu32 i;\n"
                "\n"
                "\tif (!crtc)\n"
                "\t\treturn;\n"
                "\tcrtc_drm = &crtc->base;\n"
                "\n"
                "\t/* lock histogram buffer */\n",
            ),
            (
                "\tfor (i = 0; i < num_mixers; i++) {\n"
                "\t\thw_lm = crtc->mixers[i].hw_lm;\n"
                "\t\thw_dspp = crtc->mixers[i].hw_dspp;\n"
                "\t\tif (!hw_lm->cfg.right_mixer)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (!hw_dspp) {\n"
                "\t\tDRM_ERROR(\"invalid dspp\\n\");\n"
                "\t\tret = -EPERM;\n",
                "\tfor (i = 0; i < num_mixers && i < ARRAY_SIZE(crtc->mixers); i++) {\n"
                "\t\thw_lm = crtc->mixers[i].hw_lm;\n"
                "\t\thw_dspp = crtc->mixers[i].hw_dspp;\n"
                "\t\tif (hw_lm && !hw_lm->cfg.right_mixer)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (!hw_dspp) {\n"
                "\t\tDRM_ERROR(\"invalid dspp\\n\");\n"
                "\t\tret = -EPERM;\n",
            ),
            (
                "\tbuf_cfg = hw_cfg->payload;\n"
                "\tnum = buf_cfg->num_of_buffers;\n"
                "\tif (num == 0 || num > LTM_BUFFER_SIZE) {\n",
                "\tif (!hw_cfg->payload || hw_cfg->len != sizeof(*buf_cfg)) {\n"
                "\t\tDRM_ERROR(\"invalid ltm buffer payload %pK len %u\\n\",\n"
                "\t\t\t\thw_cfg->payload, hw_cfg->len);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tbuf_cfg = hw_cfg->payload;\n"
                "\tnum = buf_cfg->num_of_buffers;\n"
                "\tif (num == 0 || num > LTM_BUFFER_SIZE) {\n",
            ),
            (
                "exit:\n"
                "\tfor (j = 0; j < i; j++) {\n"
                "\t\tif (sde_crtc->ltm_buffers[i]->aspace)\n"
                "\t\t\tmsm_gem_put_iova(sde_crtc->ltm_buffers[i]->gem,\n"
                "\t\t\t\tsde_crtc->ltm_buffers[i]->aspace);\n"
                "\t\tif (sde_crtc->ltm_buffers[i]->gem)\n"
                "\t\t\tmsm_gem_put_vaddr(sde_crtc->ltm_buffers[i]->gem);\n"
                "\t\tif (sde_crtc->ltm_buffers[i]->fb)\n"
                "\t\t\tdrm_framebuffer_put(sde_crtc->ltm_buffers[i]->fb);\n"
                "\t\tkfree(sde_crtc->ltm_buffers[i]);\n"
                "\t\tsde_crtc->ltm_buffers[i] = NULL;\n"
                "\t}\n",
                "exit:\n"
                "\tfor (j = 0; j <= i && j < num; j++) {\n"
                "\t\tif (!sde_crtc->ltm_buffers[j])\n"
                "\t\t\tcontinue;\n"
                "\t\tif (sde_crtc->ltm_buffers[j]->gem &&\n"
                "\t\t\t\tsde_crtc->ltm_buffers[j]->iova)\n"
                "\t\t\tmsm_gem_put_iova(sde_crtc->ltm_buffers[j]->gem,\n"
                "\t\t\t\tsde_crtc->ltm_buffers[j]->aspace);\n"
                "\t\tif (sde_crtc->ltm_buffers[j]->gem &&\n"
                "\t\t\t\t!IS_ERR_OR_NULL(sde_crtc->ltm_buffers[j]->kva))\n"
                "\t\t\tmsm_gem_put_vaddr(sde_crtc->ltm_buffers[j]->gem);\n"
                "\t\tif (sde_crtc->ltm_buffers[j]->fb)\n"
                "\t\t\tdrm_framebuffer_put(sde_crtc->ltm_buffers[j]->fb);\n"
                "\t\tkfree(sde_crtc->ltm_buffers[j]);\n"
                "\t\tsde_crtc->ltm_buffers[j] = NULL;\n"
                "\t}\n",
            ),
            (
                "\tbuf = list_first_entry(&sde_crtc->ltm_buf_free, struct sde_ltm_buffer,\n"
                "\t\t\t\tnode);\n",
                "\tif (list_empty(&sde_crtc->ltm_buf_free))\n"
                "\t\treturn -ENOENT;\n"
                "\n"
                "\tbuf = list_first_entry(&sde_crtc->ltm_buf_free, struct sde_ltm_buffer,\n"
                "\t\t\t\tnode);\n",
            ),
            (
                "\tif (!hw_lm->cfg.right_mixer && sde_crtc->ltm_hist_en) {\n"
                "\t\t/* histogram is already enabled */\n"
                "\t\tspin_unlock_irqrestore(&sde_crtc->ltm_lock, irq_flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tret = _sde_cp_crtc_get_ltm_buffer(sde_crtc, &addr);\n"
                "\tif (!ret) {\n"
                "\t\tif (!hw_lm->cfg.right_mixer)\n"
                "\t\t\tsde_crtc->ltm_hist_en = true;\n"
                "\t\thw_dspp->ops.setup_ltm_hist_ctrl(hw_dspp, hw_cfg,\n"
                "\t\t\ttrue, addr);\n"
                "\t\tSDE_EVT32(SDE_EVTLOG_FUNC_ENTRY);\n"
                "\t}\n",
                "\tif (!hw_lm || !hw_dspp || !hw_dspp->ops.setup_ltm_hist_ctrl) {\n"
                "\t\tspin_unlock_irqrestore(&sde_crtc->ltm_lock, irq_flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!hw_lm->cfg.right_mixer && sde_crtc->ltm_hist_en) {\n"
                "\t\t/* histogram is already enabled */\n"
                "\t\tspin_unlock_irqrestore(&sde_crtc->ltm_lock, irq_flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tret = _sde_cp_crtc_get_ltm_buffer(sde_crtc, &addr);\n"
                "\tif (!ret) {\n"
                "\t\tif (!hw_lm->cfg.right_mixer)\n"
                "\t\t\tsde_crtc->ltm_hist_en = true;\n"
                "\t\thw_dspp->ops.setup_ltm_hist_ctrl(hw_dspp, hw_cfg,\n"
                "\t\t\ttrue, addr);\n"
                "\t\tSDE_EVT32(SDE_EVTLOG_FUNC_ENTRY);\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 0; i < num_mixers; i++) {\n"
                "\t\thw_dspp = sde_crtc->mixers[i].hw_dspp;\n"
                "\t\tif (!hw_dspp) {\n"
                "\t\t\tDRM_ERROR(\"invalid dspp for mixer %d\\n\", i);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\thw_dspp->ops.ltm_read_intr_status(hw_dspp, &status);\n",
                "\tfor (i = 0; i < num_mixers && i < ARRAY_SIZE(sde_crtc->mixers); i++) {\n"
                "\t\thw_dspp = sde_crtc->mixers[i].hw_dspp;\n"
                "\t\tif (!hw_dspp || !hw_dspp->ops.ltm_read_intr_status) {\n"
                "\t\t\tDRM_ERROR(\"invalid dspp for mixer %d\\n\", i);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\thw_dspp->ops.ltm_read_intr_status(hw_dspp, &status);\n",
            ),
            (
                "\t\tfor (i = 0; i < sde_crtc->num_mixers; i++) {\n"
                "\t\t\thw_dspp = sde_crtc->mixers[i].hw_dspp;\n"
                "\t\t\tif (!hw_dspp || i >= DSPP_MAX)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\thw_dspp->ops.setup_ltm_hist_ctrl(hw_dspp, NULL, false,\n"
                "\t\t\t\t0);\n"
                "\t\t}\n",
                "\t\tfor (i = 0; i < sde_crtc->num_mixers && i < ARRAY_SIZE(sde_crtc->mixers); i++) {\n"
                "\t\t\thw_dspp = sde_crtc->mixers[i].hw_dspp;\n"
                "\t\t\tif (!hw_dspp || i >= DSPP_MAX || !hw_dspp->ops.setup_ltm_hist_ctrl)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\thw_dspp->ops.setup_ltm_hist_ctrl(hw_dspp, NULL, false,\n"
                "\t\t\t\t0);\n"
                "\t\t}\n",
            ),
            (
                "\t/* if no free buffer available, the same buffer is used by HW */\n"
                "\tif (list_empty(&sde_crtc->ltm_buf_free)) {\n"
                "\t\tspin_unlock_irqrestore(&sde_crtc->ltm_lock, irq_flags);\n"
                "\t\tDRM_DEBUG_DRIVER(\"no free buffer available\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\t/* if no free or busy buffer available, the same buffer is used by HW */\n"
                "\tif (list_empty(&sde_crtc->ltm_buf_free) ||\n"
                "\t\t\tlist_empty(&sde_crtc->ltm_buf_busy)) {\n"
                "\t\tspin_unlock_irqrestore(&sde_crtc->ltm_lock, irq_flags);\n"
                "\t\tDRM_DEBUG_DRIVER(\"no free or busy buffer available\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 0; i < num_mixers; i++) {\n"
                "\t\thw_dspp = sde_crtc->mixers[i].hw_dspp;\n"
                "\t\tif (!hw_dspp) {\n"
                "\t\t\tspin_unlock_irqrestore(&sde_crtc->ltm_lock, irq_flags);\n"
                "\t\t\tDRM_ERROR(\"invalid dspp for mixer %d\\n\", i);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\thw_dspp->ops.setup_ltm_hist_buffer(hw_dspp, addr);\n"
                "\t}\n",
                "\tfor (i = 0; i < num_mixers && i < ARRAY_SIZE(sde_crtc->mixers); i++) {\n"
                "\t\thw_dspp = sde_crtc->mixers[i].hw_dspp;\n"
                "\t\tif (!hw_dspp || !hw_dspp->ops.setup_ltm_hist_buffer) {\n"
                "\t\t\tspin_unlock_irqrestore(&sde_crtc->ltm_lock, irq_flags);\n"
                "\t\t\tDRM_ERROR(\"invalid dspp for mixer %d\\n\", i);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\thw_dspp->ops.setup_ltm_hist_buffer(hw_dspp, addr);\n"
                "\t}\n",
            ),
            (
                "\thw_cfg.num_of_mixers = num_mixers;\n"
                "\thw_cfg.displayh = num_mixers * hw_lm->cfg.out_width;\n"
                "\thw_cfg.displayv = hw_lm->cfg.out_height;\n"
                "\n"
                "\tsde_ltm_get_phase_info(&hw_cfg, &phase);\n",
                "\thw_cfg.num_of_mixers = num_mixers;\n"
                "\thw_cfg.displayh = num_mixers * hw_lm->cfg.out_width;\n"
                "\thw_cfg.displayv = hw_lm->cfg.out_height;\n"
                "\n"
                "\tif (hw_cfg.displayh > 1 && hw_cfg.displayv > 1)\n"
                "\t\tsde_ltm_get_phase_info(&hw_cfg, &phase);\n",
            ),
            (
                "static void sde_cp_ltm_wb_pb_interrupt_cb(void *arg, int irq_idx)\n"
                "{\n"
                "\tstruct sde_crtc *sde_crtc = arg;\n"
                "\n"
                "\tsde_crtc_event_queue(&sde_crtc->base, sde_cp_notify_ltm_wb_pb, NULL,\n"
                "\t\t\t\ttrue);\n"
                "}\n",
                "static void sde_cp_ltm_wb_pb_interrupt_cb(void *arg, int irq_idx)\n"
                "{\n"
                "\tstruct sde_crtc *sde_crtc = arg;\n"
                "\n"
                "\tif (!sde_crtc)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_crtc_event_queue(&sde_crtc->base, sde_cp_notify_ltm_wb_pb, NULL,\n"
                "\t\t\t\ttrue);\n"
                "}\n",
            ),
            (
                "\tlist_for_each_entry(prop_node, &sde_crtc->feature_list, feature_list) {\n"
                "\t\tif (!feature_handoff_mask[prop_node->feature])\n"
                "\t\t\tcontinue;\n",
                "\tlist_for_each_entry(prop_node, &sde_crtc->feature_list, feature_list) {\n"
                "\t\tif (prop_node->feature >= ARRAY_SIZE(feature_handoff_mask) ||\n"
                "\t\t\t\t!feature_handoff_mask[prop_node->feature])\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "\tif (info) {\n"
                "\t\tfor (i = 0; i < ARRAY_SIZE(dspp_cap_update_func); i++)\n"
                "\t\t\tdspp_cap_update_func[i](crtc, info);\n",
                "\tif (info) {\n"
                "\t\tfor (i = 0; i < ARRAY_SIZE(dspp_cap_update_func); i++) {\n"
                "\t\t\tif (dspp_cap_update_func[i])\n"
                "\t\t\t\tdspp_cap_update_func[i](crtc, info);\n"
                "\t\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. techpack/display/msm/sde/sde_connector.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_connector.c",
        "/* COS17_R8_W2A_SDE_CONNECTOR_FIX */",
        "sde_connector.c NULL, non-DSI cast, div-by-zero, locking, debugfs, and teardown fixes",
        [
            (
                "\tint brightness;\n"
                "\tstruct dsi_display *dsi_display;\n"
                "\tstruct dp_panel *dp_panel;\n",
                "\tint brightness; /* COS17_R8_W2A_SDE_CONNECTOR_FIX */\n"
                "\tstruct dsi_display *dsi_display = NULL;\n"
                "\tstruct dp_panel *dp_panel;\n",
            ),
            (
                "\tif (c_conn->connector_type == DRM_MODE_CONNECTOR_DSI) {\n"
                "\t\tdsi_display = (struct dsi_display *) c_conn->display;\n"
                "\t\tbl_min_level = dsi_display->panel->bl_config.bl_min_level;\n"
                "\t\tbl_max_level = dsi_display->panel->bl_config.bl_max_level;\n"
                "\t\tbrightness_max_level =\n"
                "\t\t\tdsi_display->panel->bl_config.brightness_max_level;\n"
                "\t} else if (c_conn->connector_type == DRM_MODE_CONNECTOR_eDP) {\n",
                "\tif (c_conn->connector_type == DRM_MODE_CONNECTOR_DSI) {\n"
                "\t\tdsi_display = (struct dsi_display *) c_conn->display;\n"
                "\t\tif (dsi_display && dsi_display->panel) {\n"
                "\t\t\tbl_min_level = dsi_display->panel->bl_config.bl_min_level;\n"
                "\t\t\tbl_max_level = dsi_display->panel->bl_config.bl_max_level;\n"
                "\t\t\tbrightness_max_level =\n"
                "\t\t\t\tdsi_display->panel->bl_config.brightness_max_level;\n"
                "\t\t}\n"
                "\t} else if (c_conn->connector_type == DRM_MODE_CONNECTOR_eDP) {\n",
            ),
            (
                "\tif (brightness) {\n"
                "\t\tint bl_min = bl_min_level ? bl_min_level : 1;\n"
                "\t\tint bl_range = bl_max_level - bl_min;\n"
                "\n"
                "\t\t/* map UI brightness into driver backlight level rounding it */\n"
                "\t\tbl_lvl = bl_min + DIV_ROUND_CLOSEST((brightness - 1) * bl_range,\n"
                "\t\t\tbrightness_max_level - 1);\n"
                "\t} else {\n",
                "\tif (brightness) {\n"
                "\t\tint bl_min = bl_min_level ? bl_min_level : 1;\n"
                "\t\tint bl_range = bl_max_level - bl_min;\n"
                "\n"
                "\t\t/* map UI brightness into driver backlight level rounding it */\n"
                "\t\tif (brightness_max_level > 1)\n"
                "\t\t\tbl_lvl = bl_min + DIV_ROUND_CLOSEST((brightness - 1) * bl_range,\n"
                "\t\t\t\tbrightness_max_level - 1);\n"
                "\t\telse\n"
                "\t\t\tbl_lvl = bl_min;\n"
                "\t} else {\n",
            ),
            (
                "\t\td_event.disp_id = mi_get_disp_id(dsi_display);\n"
                "\t\td_event.type = MI_DISP_EVENT_BACKLIGHT;\n"
                "\t\td_event.length = sizeof(brightness);\n"
                "\t\tmi_disp_feature_event_notify(&d_event, (u8 *)&brightness);\n",
                "\t\tif (dsi_display) {\n"
                "\t\t\td_event.disp_id = mi_get_disp_id(dsi_display);\n"
                "\t\t\td_event.type = MI_DISP_EVENT_BACKLIGHT;\n"
                "\t\t\td_event.length = sizeof(brightness);\n"
                "\t\t\tmi_disp_feature_event_notify(&d_event, (u8 *)&brightness);\n"
                "\t\t}\n",
            ),
            (
                "\tif (IS_ERR_OR_NULL(c_conn->cdev)) {\n"
                "\t\tSDE_ERROR(\"Failed to register backlight cdev: %ld\\n\",\n"
                "\t\t\t\t    PTR_ERR(c_conn->cdev));\n"
                "\t\tbacklight_device_unregister(c_conn->bl_device);\n"
                "\t\tc_conn->bl_device = NULL;\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\trc = mi_sde_backlight_setup(c_conn, dev->dev, c_conn->bl_device);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"Failed to register backlight mi_cdev: %ld\\n\",\n"
                "\t\t\t\t    PTR_ERR(c_conn->mi_cdev));\n"
                "\t\tbacklight_cdev_unregister(c_conn->cdev);\n"
                "\t\tbacklight_device_unregister(c_conn->bl_device);\n"
                "\t\tc_conn->bl_device = NULL;\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n",
                "\tif (IS_ERR_OR_NULL(c_conn->cdev)) {\n"
                "\t\tSDE_ERROR(\"Failed to register backlight cdev: %ld\\n\",\n"
                "\t\t\t\t    PTR_ERR(c_conn->cdev));\n"
                "\t\tc_conn->cdev = NULL;\n"
                "\t\tbacklight_device_unregister(c_conn->bl_device);\n"
                "\t\tc_conn->bl_device = NULL;\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\trc = mi_sde_backlight_setup(c_conn, dev->dev, c_conn->bl_device);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"Failed to register backlight mi_cdev: %ld\\n\",\n"
                "\t\t\t\t    PTR_ERR(c_conn->mi_cdev));\n"
                "\t\tc_conn->mi_cdev = NULL;\n"
                "\t\tbacklight_cdev_unregister(c_conn->cdev);\n"
                "\t\tc_conn->cdev = NULL;\n"
                "\t\tbacklight_device_unregister(c_conn->bl_device);\n"
                "\t\tc_conn->bl_device = NULL;\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n",
            ),
            (
                "\tcatalog = sde_kms->catalog;\n"
                "\tversion = SDE_COLOR_PROCESS_MAJOR(\n"
                "\t\t\tcatalog->pingpong[0].sblk->dither.version);\n",
                "\tcatalog = sde_kms->catalog;\n"
                "\tif (!catalog || !catalog->pingpong_count || !catalog->pingpong[0].sblk)\n"
                "\t\treturn;\n"
                "\tversion = SDE_COLOR_PROCESS_MAJOR(\n"
                "\t\t\tcatalog->pingpong[0].sblk->dither.version);\n",
            ),
            (
                "\tif (!conn || !state || !p) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!conn || !state || !p || !len) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tmemset(&avail_res, 0, sizeof(avail_res));\n"
                "\n"
                "\tsde_conn = to_sde_connector(conn);\n"
                "\n"
                "\tif (!sde_conn)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsde_connector_get_avail_res_info(conn, &avail_res);\n"
                "\n"
                "\treturn sde_conn->ops.get_mode_info(conn, drm_mode,\n"
                "\t\t\tmode_info, sde_conn->display, &avail_res);\n",
                "\tif (!conn || !mode_info)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmemset(&avail_res, 0, sizeof(avail_res));\n"
                "\n"
                "\tsde_conn = to_sde_connector(conn);\n"
                "\n"
                "\tif (!sde_conn || !sde_conn->ops.get_mode_info)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsde_connector_get_avail_res_info(conn, &avail_res);\n"
                "\n"
                "\treturn sde_conn->ops.get_mode_info(conn, drm_mode,\n"
                "\t\t\tmode_info, sde_conn->display, &avail_res);\n",
            ),
            (
                "void sde_connector_schedule_status_work(struct drm_connector *connector,\n"
                "\t\tbool en)\n"
                "{\n"
                "\tstruct sde_connector *c_conn;\n"
                "\tstruct msm_display_info info;\n"
                "\tstruct dsi_display *display;\n"
                "\tstruct mi_dsi_panel_cfg *mi_cfg;\n"
                "\n"
                "\tc_conn = to_sde_connector(connector);\n"
                "\tif (!c_conn || !c_conn->display)\n"
                "\t\treturn;\n"
                "\n"
                "\tdisplay = c_conn->display;\n"
                "\tif (!display->panel)\n"
                "\t\treturn;\n"
                "\n"
                "\tmi_cfg = &display->panel->mi_cfg;\n"
                "\n"
                "\t/* Return if there is no change in ESD status check condition */\n"
                "\tif (en == c_conn->esd_status_check)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_connector_get_info(connector, &info);\n"
                "\tif (c_conn->ops.check_status &&\n"
                "\t\t(info.capabilities & MSM_DISPLAY_ESD_ENABLED)) {\n"
                "\t\tif (en) {\n"
                "\t\t\tu32 interval;\n"
                "\n"
                "\t\t\t/*\n"
                "\t\t\t * If debugfs property is not set then take\n"
                "\t\t\t * default value\n"
                "\t\t\t */\n"
                "\t\t\tif (mi_cfg->panel_id != 0x4B394400420d00) {\n",
                "void sde_connector_schedule_status_work(struct drm_connector *connector,\n"
                "\t\tbool en)\n"
                "{\n"
                "\tstruct sde_connector *c_conn;\n"
                "\tstruct msm_display_info info = { 0 };\n"
                "\tstruct dsi_display *display = NULL;\n"
                "\tstruct mi_dsi_panel_cfg *mi_cfg = NULL;\n"
                "\n"
                "\tif (!connector)\n"
                "\t\treturn;\n"
                "\n"
                "\tc_conn = to_sde_connector(connector);\n"
                "\tif (!c_conn || !c_conn->display)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (c_conn->connector_type == DRM_MODE_CONNECTOR_DSI) {\n"
                "\t\tdisplay = c_conn->display;\n"
                "\t\tif (!display->panel)\n"
                "\t\t\treturn;\n"
                "\t\tmi_cfg = &display->panel->mi_cfg;\n"
                "\t}\n"
                "\n"
                "\t/* Return if there is no change in ESD status check condition */\n"
                "\tif (en == c_conn->esd_status_check)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (sde_connector_get_info(connector, &info))\n"
                "\t\treturn;\n"
                "\tif (c_conn->ops.check_status &&\n"
                "\t\t(info.capabilities & MSM_DISPLAY_ESD_ENABLED)) {\n"
                "\t\tif (en) {\n"
                "\t\t\tu32 interval;\n"
                "\n"
                "\t\t\t/*\n"
                "\t\t\t * If debugfs property is not set then take\n"
                "\t\t\t * default value\n"
                "\t\t\t */\n"
                "\t\t\tif (!mi_cfg || mi_cfg->panel_id != 0x4B394400420d00) {\n",
            ),
            (
                "\tstruct msm_display_kickoff_params params;\n"
                "\tstruct dsi_display *display;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!connector) {\n"
                "\t\tSDE_ERROR(\"invalid argument\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tc_conn = to_sde_connector(connector);\n"
                "\tc_state = to_sde_connector_state(connector->state);\n"
                "\tif (!c_conn->display) {\n"
                "\t\tSDE_ERROR(\"invalid connector display\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * During pre kickoff DCS commands have to have an\n"
                "\t * asynchronous wait to avoid an unnecessary stall\n"
                "\t * in pre-kickoff. This flag must be reset at the\n"
                "\t * end of display pre-kickoff.\n"
                "\t */\n"
                "\tif (c_conn->connector_type == DRM_MODE_CONNECTOR_DSI) {\n"
                "\t\tdisplay = (struct dsi_display *)c_conn->display;\n"
                "\t\tdisplay->queue_cmd_waits = true;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_connector_update_dirty_properties(connector);\n"
                "\tif (rc) {\n"
                "\t\tSDE_EVT32(connector->base.id, SDE_EVTLOG_ERROR);\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (!c_conn->ops.pre_kickoff)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tparams.rois = &c_state->rois;\n"
                "\tparams.hdr_meta = &c_state->hdr_meta;\n"
                "\n"
                "\tSDE_EVT32_VERBOSE(connector->base.id);\n"
                "\n"
                "\tmi_sde_connector_gir_fence(connector);\n"
                "\n"
                "\tmi_sde_connector_dc_fence(connector);\n"
                "\n"
                "\tmi_sde_connector_fod_hbm_fence(connector);\n"
                "\n"
                "\trc = c_conn->ops.pre_kickoff(connector, c_conn->display, &params);\n"
                "\n"
                "\tif (c_conn->connector_type == DRM_MODE_CONNECTOR_DSI)\n"
                "\t\tdisplay->queue_cmd_waits = false;\n"
                "end:\n"
                "\treturn rc;\n",
                "\tstruct msm_display_kickoff_params params;\n"
                "\tstruct dsi_display *display = NULL;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!connector || !connector->state) {\n"
                "\t\tSDE_ERROR(\"invalid argument\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tc_conn = to_sde_connector(connector);\n"
                "\tc_state = to_sde_connector_state(connector->state);\n"
                "\tif (!c_conn->display) {\n"
                "\t\tSDE_ERROR(\"invalid connector display\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * During pre kickoff DCS commands have to have an\n"
                "\t * asynchronous wait to avoid an unnecessary stall\n"
                "\t * in pre-kickoff. This flag must be reset at the\n"
                "\t * end of display pre-kickoff.\n"
                "\t */\n"
                "\tif (c_conn->connector_type == DRM_MODE_CONNECTOR_DSI) {\n"
                "\t\tdisplay = (struct dsi_display *)c_conn->display;\n"
                "\t\tdisplay->queue_cmd_waits = true;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_connector_update_dirty_properties(connector);\n"
                "\tif (rc) {\n"
                "\t\tSDE_EVT32(connector->base.id, SDE_EVTLOG_ERROR);\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (!c_conn->ops.pre_kickoff) {\n"
                "\t\trc = 0;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tparams.rois = &c_state->rois;\n"
                "\tparams.hdr_meta = &c_state->hdr_meta;\n"
                "\n"
                "\tSDE_EVT32_VERBOSE(connector->base.id);\n"
                "\n"
                "\tmi_sde_connector_gir_fence(connector);\n"
                "\n"
                "\tmi_sde_connector_dc_fence(connector);\n"
                "\n"
                "\tmi_sde_connector_fod_hbm_fence(connector);\n"
                "\n"
                "\trc = c_conn->ops.pre_kickoff(connector, c_conn->display, &params);\n"
                "end:\n"
                "\tif (display)\n"
                "\t\tdisplay->queue_cmd_waits = false;\n"
                "\treturn rc;\n",
            ),
            (
                "\tif (c_conn->connector_type == DRM_MODE_CONNECTOR_DSI) {\n"
                "\t\tdisplay = (struct dsi_display *) c_conn->display;\n"
                "\t\tpoms_pending = display->poms_pending;\n"
                "\t}\n",
                "\tif (c_conn->connector_type == DRM_MODE_CONNECTOR_DSI) {\n"
                "\t\tdisplay = (struct dsi_display *) c_conn->display;\n"
                "\t\tif (display)\n"
                "\t\t\tpoms_pending = display->poms_pending;\n"
                "\t}\n",
            ),
            (
                "\tc_conn->allow_bl_update = false;\n"
                "\tdisplay->panel->bl_config.allow_bl_update = false;\n"
                "}\n",
                "\tc_conn->allow_bl_update = false;\n"
                "\tif (display && display->panel)\n"
                "\t\tdisplay->panel->bl_config.allow_bl_update = false;\n"
                "}\n",
            ),
            (
                "\tc_conn = to_sde_connector(connector);\n"
                "\n"
                "\tdisplay = (struct dsi_display *) c_conn->display;\n"
                "\n"
                "\t/*\n"
                "\t\t* Special handling for some panels which need atleast\n"
                "\t\t* one frame to be transferred to GRAM before enabling\n"
                "\t\t* backlight.\n"
                "\t\t* So delay backlight update to these panels until the\n"
                "\t\t* first frame commit is received from the HW.\n"
                "\t\t*/\n"
                "\tif (display->panel->bl_config.bl_update ==\n"
                "\t\t\t\tBL_UPDATE_DELAY_UNTIL_FIRST_FRAME)\n"
                "\t\tif (!c_conn->allow_bl_update) {\n"
                "\t\t\tsde_encoder_wait_for_event(c_conn->encoder,\n"
                "\t\t\t\t\tMSM_ENC_TX_COMPLETE);\n"
                "\t\t\tSDE_INFO(\"[%s]show first frame done, bl:%d\\n\",\n"
                "\t\t\t\tdisplay->panel->name, c_conn->unset_bl_level);\n"
                "\t\t}\n"
                "\n"
                "\tc_conn->allow_bl_update = true;\n"
                "\n"
                "\t/* wake up pending work to set doze brightness*/\n"
                "\tmi_dsi_display_wakeup_pending_doze_work(display);\n"
                "\n"
                "\tif (display->panel->mi_cfg.pending_lhbm_state) {\n"
                "\t\tmi_disp_set_fod_queue_work(1, false);\n"
                "\t}\n"
                "\n"
                "\tif (!sde_in_trusted_vm(sde_kms) && c_conn->bl_device) {\n"
                "\t\tc_conn->bl_device->props.power = FB_BLANK_UNBLANK;\n"
                "\t\tc_conn->bl_device->props.state &= ~BL_CORE_FBBLANK;\n"
                "\n"
                "\t\t/*\n"
                "\t\t *In DOZE mode, bl_device brightness should be 0.\n"
                "\t\t *We need switch fps to 120hz and enter normal mode\n"
                "\t\t *when gxzw_anim shows and set brightness to non-zero.\n"
                "\t\t *So Skip update bl_device brightness in AOD when fps switch.\n"
                "\t\t */\n"
                "\t\tif (!(display->panel->cur_mode->dsi_mode_flags & DSI_MODE_FLAG_DMS)\n"
                "\t\t\t&& !(display->panel->cur_mode->dsi_mode_flags & DSI_MODE_FLAG_DMS_FPS))\n"
                "\t\t\tbacklight_update_status(c_conn->bl_device);\n"
                "\t}\n",
                "\tc_conn = to_sde_connector(connector);\n"
                "\n"
                "\tif (c_conn->connector_type == DRM_MODE_CONNECTOR_DSI)\n"
                "\t\tdisplay = (struct dsi_display *) c_conn->display;\n"
                "\telse\n"
                "\t\tdisplay = NULL;\n"
                "\n"
                "\t/*\n"
                "\t\t* Special handling for some panels which need atleast\n"
                "\t\t* one frame to be transferred to GRAM before enabling\n"
                "\t\t* backlight.\n"
                "\t\t* So delay backlight update to these panels until the\n"
                "\t\t* first frame commit is received from the HW.\n"
                "\t\t*/\n"
                "\tif (display && display->panel &&\n"
                "\t\t\tdisplay->panel->bl_config.bl_update ==\n"
                "\t\t\t\tBL_UPDATE_DELAY_UNTIL_FIRST_FRAME)\n"
                "\t\tif (!c_conn->allow_bl_update) {\n"
                "\t\t\tsde_encoder_wait_for_event(c_conn->encoder,\n"
                "\t\t\t\t\tMSM_ENC_TX_COMPLETE);\n"
                "\t\t\tSDE_INFO(\"[%s]show first frame done, bl:%d\\n\",\n"
                "\t\t\t\tdisplay->panel->name, c_conn->unset_bl_level);\n"
                "\t\t}\n"
                "\n"
                "\tc_conn->allow_bl_update = true;\n"
                "\n"
                "\t/* wake up pending work to set doze brightness*/\n"
                "\tif (display) {\n"
                "\t\tmi_dsi_display_wakeup_pending_doze_work(display);\n"
                "\n"
                "\t\tif (display->panel && display->panel->mi_cfg.pending_lhbm_state)\n"
                "\t\t\tmi_disp_set_fod_queue_work(1, false);\n"
                "\t}\n"
                "\n"
                "\tif (!sde_in_trusted_vm(sde_kms) && c_conn->bl_device) {\n"
                "\t\tc_conn->bl_device->props.power = FB_BLANK_UNBLANK;\n"
                "\t\tc_conn->bl_device->props.state &= ~BL_CORE_FBBLANK;\n"
                "\n"
                "\t\t/*\n"
                "\t\t *In DOZE mode, bl_device brightness should be 0.\n"
                "\t\t *We need switch fps to 120hz and enter normal mode\n"
                "\t\t *when gxzw_anim shows and set brightness to non-zero.\n"
                "\t\t *So Skip update bl_device brightness in AOD when fps switch.\n"
                "\t\t */\n"
                "\t\tif (!display || !display->panel || !display->panel->cur_mode ||\n"
                "\t\t\t(!(display->panel->cur_mode->dsi_mode_flags & DSI_MODE_FLAG_DMS)\n"
                "\t\t\t&& !(display->panel->cur_mode->dsi_mode_flags & DSI_MODE_FLAG_DMS_FPS)))\n"
                "\t\t\tbacklight_update_status(c_conn->bl_device);\n"
                "\t}\n",
            ),
            (
                "\tif (c_conn->blob_ext_hdr)\n"
                "\t\tdrm_property_blob_put(c_conn->blob_ext_hdr);\n"
                "\n"
                "\tif (c_conn->cdev)\n",
                "\tif (c_conn->blob_ext_hdr)\n"
                "\t\tdrm_property_blob_put(c_conn->blob_ext_hdr);\n"
                "\tif (c_conn->blob_panel_id)\n"
                "\t\tdrm_property_blob_put(c_conn->blob_panel_id);\n"
                "\n"
                "\tif (c_conn->cdev)\n",
            ),
            (
                "\tif (c_state->rois.num_rects > mode_info.roi_caps.num_roi) {\n"
                "\t\tSDE_ERROR_CONN(c_conn, \"too many rects specified: %d > %d\\n\",\n"
                "\t\t\t\tc_state->rois.num_rects,\n"
                "\t\t\t\tmode_info.roi_caps.num_roi);\n"
                "\t\treturn -E2BIG;\n"
                "\t}\n",
                "\tif (c_state->rois.num_rects > mode_info.roi_caps.num_roi ||\n"
                "\t\t\tc_state->rois.num_rects > SDE_MAX_ROI_V1) {\n"
                "\t\tSDE_ERROR_CONN(c_conn, \"too many rects specified: %d > %d\\n\",\n"
                "\t\t\t\tc_state->rois.num_rects,\n"
                "\t\t\t\tmode_info.roi_caps.num_roi);\n"
                "\t\treturn -E2BIG;\n"
                "\t}\n",
            ),
            (
                "\t\tif (w < align->min_width || w % align->width_pix_align) {\n"
                "\t\t\tSDE_ERROR_CONN(c_conn,\n"
                "\t\t\t\t\t\"invalid conn roi width %d min %d align %d\\n\",\n"
                "\t\t\t\t\tw, align->min_width,\n"
                "\t\t\t\t\talign->width_pix_align);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (h < align->min_height || h % align->height_pix_align) {\n"
                "\t\t\tSDE_ERROR_CONN(c_conn,\n"
                "\t\t\t\t\t\"invalid conn roi height %d min %d align %d\\n\",\n"
                "\t\t\t\t\th, align->min_height,\n"
                "\t\t\t\t\talign->height_pix_align);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (roi_conn->x1 % align->xstart_pix_align) {\n"
                "\t\t\tSDE_ERROR_CONN(c_conn,\n"
                "\t\t\t\t\t\"invalid conn roi x1 %d align %d\\n\",\n"
                "\t\t\t\t\troi_conn->x1, align->xstart_pix_align);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (roi_conn->y1 % align->ystart_pix_align) {\n",
                "\t\tif (w < align->min_width ||\n"
                "\t\t\t\t(align->width_pix_align && w % align->width_pix_align)) {\n"
                "\t\t\tSDE_ERROR_CONN(c_conn,\n"
                "\t\t\t\t\t\"invalid conn roi width %d min %d align %d\\n\",\n"
                "\t\t\t\t\tw, align->min_width,\n"
                "\t\t\t\t\talign->width_pix_align);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (h < align->min_height ||\n"
                "\t\t\t\t(align->height_pix_align && h % align->height_pix_align)) {\n"
                "\t\t\tSDE_ERROR_CONN(c_conn,\n"
                "\t\t\t\t\t\"invalid conn roi height %d min %d align %d\\n\",\n"
                "\t\t\t\t\th, align->min_height,\n"
                "\t\t\t\t\talign->height_pix_align);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (align->xstart_pix_align && roi_conn->x1 % align->xstart_pix_align) {\n"
                "\t\t\tSDE_ERROR_CONN(c_conn,\n"
                "\t\t\t\t\t\"invalid conn roi x1 %d align %d\\n\",\n"
                "\t\t\t\t\troi_conn->x1, align->xstart_pix_align);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (align->ystart_pix_align && roi_conn->y1 % align->ystart_pix_align) {\n",
            ),
            (
                "\tif (!connector || !state) {\n"
                "\t\tSDE_ERROR(\"invalid argument(s), conn %pK, state %pK\\n\",\n"
                "\t\t\t\tconnector, state);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!connector || !state || !property || !val) {\n"
                "\t\tSDE_ERROR(\"invalid argument(s), conn %pK, state %pK\\n\",\n"
                "\t\t\t\tconnector, state);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (!c_conn->ops.cmd_transfer) {\n"
                "\t\tSDE_ERROR(\"no cmd transfer support for connector name %s\\n\",\n"
                "\t\t\t\tc_conn->name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tinput = kzalloc(count + 1, GFP_KERNEL);\n",
                "\tif (!c_conn->ops.cmd_transfer) {\n"
                "\t\tSDE_ERROR(\"no cmd transfer support for connector name %s\\n\",\n"
                "\t\t\t\tc_conn->name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!count || count > PAGE_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tinput = kzalloc(count + 1, GFP_KERNEL);\n",
            ),
            (
                "\tc_conn = to_sde_connector(connector);\n"
                "\tif (c_conn->rx_len <= 0 || c_conn->rx_len > MAX_CMD_RECEIVE_SIZE) {\n"
                "\t\tSDE_ERROR(\"no valid data from panel\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * Rx data was stored as HEX value in rx buffer,\n"
                "\t * convert 1 HEX value to strings for display, need 5 bytes.\n"
                "\t * for example: HEX value 0xFF, converted to strings, should be '0',\n"
                "\t * 'x','F','F' and 1 space.\n"
                "\t */\n"
                "\tleft_size = c_conn->rx_len * 5 + 1;\n"
                "\tstrs = kzalloc(left_size, GFP_KERNEL);\n"
                "\tif (!strs)\n"
                "\t\treturn -ENOMEM;\n"
                "\tstrs_temp = strs;\n"
                "\n"
                "\tmutex_lock(&c_conn->lock);\n"
                "\tfor (i = 0; i < c_conn->rx_len; i++) {\n"
                "\t\tn = scnprintf(strs_temp, left_size, \"0x%.2x \",\n"
                "\t\t\t     c_conn->cmd_rx_buf[i]);\n"
                "\t\tstrs_temp += n;\n"
                "\t\tleft_size -= n;\n"
                "\t}\n"
                "\tmutex_unlock(&c_conn->lock);\n"
                "\n"
                "\tblen = strlen(strs);\n"
                "\tif (blen <= 0) {\n"
                "\t\tSDE_ERROR(\"snprintf failed, blen %d\\n\", blen);\n"
                "\t\tblen = -EFAULT;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tif (copy_to_user(buf, strs, blen)) {\n",
                "\tc_conn = to_sde_connector(connector);\n"
                "\tmutex_lock(&c_conn->lock);\n"
                "\tif (c_conn->rx_len <= 0 || c_conn->rx_len > MAX_CMD_RECEIVE_SIZE) {\n"
                "\t\tmutex_unlock(&c_conn->lock);\n"
                "\t\tSDE_ERROR(\"no valid data from panel\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * Rx data was stored as HEX value in rx buffer,\n"
                "\t * convert 1 HEX value to strings for display, need 5 bytes.\n"
                "\t * for example: HEX value 0xFF, converted to strings, should be '0',\n"
                "\t * 'x','F','F' and 1 space.\n"
                "\t */\n"
                "\tleft_size = c_conn->rx_len * 5 + 1;\n"
                "\tstrs = kzalloc(left_size, GFP_KERNEL);\n"
                "\tif (!strs) {\n"
                "\t\tmutex_unlock(&c_conn->lock);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\tstrs_temp = strs;\n"
                "\n"
                "\tfor (i = 0; i < c_conn->rx_len; i++) {\n"
                "\t\tn = scnprintf(strs_temp, left_size, \"0x%.2x \",\n"
                "\t\t\t     c_conn->cmd_rx_buf[i]);\n"
                "\t\tstrs_temp += n;\n"
                "\t\tleft_size -= n;\n"
                "\t}\n"
                "\tmutex_unlock(&c_conn->lock);\n"
                "\n"
                "\tblen = strlen(strs);\n"
                "\tif (blen <= 0) {\n"
                "\t\tSDE_ERROR(\"snprintf failed, blen %d\\n\", blen);\n"
                "\t\tblen = -EFAULT;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tif (blen > count)\n"
                "\t\tblen = count;\n"
                "\n"
                "\tif (copy_to_user(buf, strs, blen)) {\n",
            ),
            (
                "\tint rc = 0, strtoint = 0;\n"
                "\tu32 buf_size = 0;\n"
                "\n"
                "\tif (*ppos || !connector) {\n"
                "\t\tSDE_ERROR(\"invalid argument(s), conn %d\\n\", connector != NULL);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tc_conn = to_sde_connector(connector);\n"
                "\tif (!c_conn->ops.cmd_receive) {\n"
                "\t\tSDE_ERROR(\"no cmd receive support for connector name %s\\n\",\n"
                "\t\t\t\tc_conn->name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmemset(c_conn->cmd_rx_buf, 0x0, MAX_CMD_RECEIVE_SIZE);\n"
                "\tc_conn->rx_len = 0;\n"
                "\n"
                "\tinput = kzalloc(count + 1, GFP_KERNEL);\n",
                "\tint rc = 0, strtoint = 0, rx_len = 0;\n"
                "\tu32 buf_size = 0;\n"
                "\n"
                "\tif (*ppos || !connector || !count || count > PAGE_SIZE) {\n"
                "\t\tSDE_ERROR(\"invalid argument(s), conn %d\\n\", connector != NULL);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tc_conn = to_sde_connector(connector);\n"
                "\tif (!c_conn->ops.cmd_receive) {\n"
                "\t\tSDE_ERROR(\"no cmd receive support for connector name %s\\n\",\n"
                "\t\t\t\tc_conn->name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&c_conn->lock);\n"
                "\tmemset(c_conn->cmd_rx_buf, 0x0, MAX_CMD_RECEIVE_SIZE);\n"
                "\tc_conn->rx_len = 0;\n"
                "\tmutex_unlock(&c_conn->lock);\n"
                "\n"
                "\tinput = kzalloc(count + 1, GFP_KERNEL);\n",
            ),
            (
                "\tmutex_lock(&c_conn->lock);\n"
                "\tc_conn->rx_len = c_conn->ops.cmd_receive(c_conn->display, buffer + 1,\n"
                "\t\t\tbuf_size - 1, c_conn->cmd_rx_buf, buffer[0]);\n"
                "\tmutex_unlock(&c_conn->lock);\n"
                "\n"
                "\tif (c_conn->rx_len <= 0)\n",
                "\tmutex_lock(&c_conn->lock);\n"
                "\trx_len = c_conn->ops.cmd_receive(c_conn->display, buffer + 1,\n"
                "\t\t\tbuf_size - 1, c_conn->cmd_rx_buf, buffer[0]);\n"
                "\tc_conn->rx_len = rx_len;\n"
                "\tmutex_unlock(&c_conn->lock);\n"
                "\n"
                "\tif (rx_len <= 0)\n",
            ),
            (
                "static int sde_connector_init_debugfs(struct drm_connector *connector)\n"
                "{\n"
                "\tstruct sde_connector *sde_connector;\n"
                "\tstruct msm_display_info info;\n",
                "static int sde_connector_init_debugfs(struct drm_connector *connector)\n"
                "{\n"
                "\tstruct sde_connector *sde_connector;\n"
                "\tstruct msm_display_info info = { 0 };\n",
            ),
            (
                "\t/* protect this call with ESD status check call */\n"
                "\tmutex_lock(&sde_conn->lock);\n"
                "\tif (atomic_read(&(display->panel->esd_recovery_pending))) {\n",
                "\t/* protect this call with ESD status check call */\n"
                "\tmutex_lock(&sde_conn->lock);\n"
                "\tif (sde_conn->connector_type == DRM_MODE_CONNECTOR_DSI &&\n"
                "\t\t\tdisplay && display->panel &&\n"
                "\t\t\tatomic_read(&(display->panel->esd_recovery_pending))) {\n",
            ),
            (
                "\t\tSDE_DEBUG(\"esd check status success conn_id: %d enc_id: %d\\n\",\n"
                "\t\t\t\tconn->base.base.id, conn->encoder->base.id);\n",
                "\t\tSDE_DEBUG(\"esd check status success conn_id: %d enc_id: %d\\n\",\n"
                "\t\t\t\tconn->base.base.id,\n"
                "\t\t\t\tconn->encoder ? (int)conn->encoder->base.id : -1);\n",
            ),
            (
                "\t\ttopology_idx = (int)sde_rm_get_topology_name(&sde_kms->rm,\n"
                "\t\t\t\t\tmode_info.topology);\n"
                "\t\tif (topology_idx < SDE_RM_TOPOLOGY_MAX) {\n",
                "\t\ttopology_idx = (int)sde_rm_get_topology_name(&sde_kms->rm,\n"
                "\t\t\t\t\tmode_info.topology);\n"
                "\t\tif (topology_idx >= 0 && topology_idx < SDE_RM_TOPOLOGY_MAX) {\n",
            ),
            (
                "\tconn = dev_get_drvdata(device);\n"
                "\tsde_conn = to_sde_connector(conn);\n"
                "\tdsi_display = (struct dsi_display *) sde_conn->display;\n"
                "\trc = kstrtoint(buf, 10, &data);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"kstrtoint failed, rc = %d\\n\", rc);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tsde_conn->twm_en = data ? true : false;\n"
                "\tdsi_display->panel->is_twm_en = sde_conn->twm_en;\n",
                "\tconn = dev_get_drvdata(device);\n"
                "\tif (!conn)\n"
                "\t\treturn -EINVAL;\n"
                "\tsde_conn = to_sde_connector(conn);\n"
                "\tdsi_display = (struct dsi_display *) sde_conn->display;\n"
                "\tif (!dsi_display || !dsi_display->panel)\n"
                "\t\treturn -EINVAL;\n"
                "\trc = kstrtoint(buf, 10, &data);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"kstrtoint failed, rc = %d\\n\", rc);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tsde_conn->twm_en = data ? true : false;\n"
                "\tdsi_display->panel->is_twm_en = sde_conn->twm_en;\n",
            ),
            (
                "\tconn = dev_get_drvdata(device);\n"
                "\tsde_conn = to_sde_connector(conn);\n"
                "\n"
                "\tSDE_DEBUG(\"TWM: %s\\n\", sde_conn->twm_en ? \"ENABLED\" : \"DISABLED\");\n",
                "\tconn = dev_get_drvdata(device);\n"
                "\tif (!conn)\n"
                "\t\treturn -EINVAL;\n"
                "\tsde_conn = to_sde_connector(conn);\n"
                "\n"
                "\tSDE_DEBUG(\"TWM: %s\\n\", sde_conn->twm_en ? \"ENABLED\" : \"DISABLED\");\n",
            ),
            (
                "\tif (IS_ERR_OR_NULL(c_conn->sysfs_dev)) {\n"
                "\t\tSDE_ERROR(\"connector:%d sysfs create failed rc:%ld\\n\", &c_conn->base.index,\n"
                "\t\t\tPTR_ERR(c_conn->sysfs_dev));\n"
                "\t\tif (!c_conn->sysfs_dev)\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\telse\n"
                "\t\t\trc = PTR_ERR(c_conn->sysfs_dev);\n"
                "\t}\n",
                "\tif (IS_ERR_OR_NULL(c_conn->sysfs_dev)) {\n"
                "\t\tSDE_ERROR(\"connector:%u sysfs create failed rc:%ld\\n\", c_conn->base.index,\n"
                "\t\t\tPTR_ERR(c_conn->sysfs_dev));\n"
                "\t\tif (!c_conn->sysfs_dev)\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\telse\n"
                "\t\t\trc = PTR_ERR(c_conn->sysfs_dev);\n"
                "\t\tc_conn->sysfs_dev = NULL;\n"
                "\t}\n",
            ),
            (
                "\tif (c_conn->ops.post_init) {\n"
                "\t\trc = c_conn->ops.post_init(&c_conn->base, display);\n"
                "\t\tif (rc) {\n"
                "\t\t\tSDE_ERROR(\"post-init failed, %d\\n\", rc);\n"
                "\t\t\tgoto error_cleanup_fence;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (c_conn->ops.post_init) {\n"
                "\t\trc = c_conn->ops.post_init(&c_conn->base, display);\n"
                "\t\tif (rc) {\n"
                "\t\t\tSDE_ERROR(\"post-init failed, %d\\n\", rc);\n"
                "\t\t\tgoto error_destroy_property;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\trc = _sde_connector_install_properties(dev, sde_kms, c_conn,\n"
                "\t\tconnector_type, display, &display_info);\n"
                "\tif (rc)\n"
                "\t\tgoto error_cleanup_fence;\n",
                "\trc = _sde_connector_install_properties(dev, sde_kms, c_conn,\n"
                "\t\tconnector_type, display, &display_info);\n"
                "\tif (rc)\n"
                "\t\tgoto error_destroy_property;\n",
            ),
            (
                "\tif (c_conn->blob_ext_hdr)\n"
                "\t\tdrm_property_blob_put(c_conn->blob_ext_hdr);\n"
                "\n"
                "\tmsm_property_destroy(&c_conn->property_info);\n"
                "error_cleanup_fence:\n",
                "\tif (c_conn->blob_ext_hdr)\n"
                "\t\tdrm_property_blob_put(c_conn->blob_ext_hdr);\n"
                "\tif (c_conn->blob_panel_id)\n"
                "\t\tdrm_property_blob_put(c_conn->blob_panel_id);\n"
                "\n"
                "\tmsm_property_destroy(&c_conn->property_info);\n"
                "\tif (c_conn->cdev)\n"
                "\t\tbacklight_cdev_unregister(c_conn->cdev);\n"
                "\tif (c_conn->mi_cdev)\n"
                "\t\tmi_backlight_cdev_unregister(&c_conn->mi_cdev->sde_cdev);\n"
                "\tif (c_conn->bl_device)\n"
                "\t\tbacklight_device_unregister(c_conn->bl_device);\n"
                "error_cleanup_fence:\n",
            ),
        ],
    )

    # =========================================================================
    # 3. techpack/display/msm/sde/sde_core_irq.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_core_irq.c",
        "/* COS17_R8_W2A_SDE_CORE_IRQ_FIX */",
        "sde_core_irq.c bounds, NULL, refcount underflow, op check, and OOM cleanup fixes",
        [
            (
                "static void sde_core_irq_callback_handler(void *arg, int irq_idx)\n"
                "{\n"
                "\tstruct sde_kms *sde_kms = arg;\n"
                "\tstruct sde_irq *irq_obj = &sde_kms->irq_obj;\n"
                "\tstruct sde_irq_callback *cb;\n"
                "\tunsigned long irq_flags;\n"
                "\tbool cb_tbl_error = false;\n"
                "\tint enable_counts = 0;\n"
                "\n"
                "\tpr_debug(\"irq_idx=%d\\n\", irq_idx);\n"
                "\n"
                "\tspin_lock_irqsave(&sde_kms->irq_obj.cb_lock, irq_flags);\n",
                "static void sde_core_irq_callback_handler(void *arg, int irq_idx)\n"
                "{\n"
                "\tstruct sde_kms *sde_kms = arg; /* COS17_R8_W2A_SDE_CORE_IRQ_FIX */\n"
                "\tstruct sde_irq *irq_obj;\n"
                "\tstruct sde_irq_callback *cb;\n"
                "\tunsigned long irq_flags;\n"
                "\tbool cb_tbl_error = false;\n"
                "\tint enable_counts = 0;\n"
                "\n"
                "\tif (!sde_kms)\n"
                "\t\treturn;\n"
                "\tirq_obj = &sde_kms->irq_obj;\n"
                "\n"
                "\tpr_debug(\"irq_idx=%d\\n\", irq_idx);\n"
                "\n"
                "\tspin_lock_irqsave(&sde_kms->irq_obj.cb_lock, irq_flags);\n"
                "\tif (!irq_obj->irq_cb_tbl || !irq_obj->enable_counts ||\n"
                "\t\t\t!irq_obj->irq_counts || irq_idx < 0 ||\n"
                "\t\t\tirq_idx >= irq_obj->total_irqs) {\n"
                "\t\tspin_unlock_irqrestore(&sde_kms->irq_obj.cb_lock, irq_flags);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tif (atomic_dec_return(&sde_kms->irq_obj.enable_counts[irq_idx]) == 0) {\n"
                "\t\tret = sde_kms->hw_intr->ops.disable_irq_nolock(\n",
                "\tif (atomic_dec_if_positive(&sde_kms->irq_obj.enable_counts[irq_idx]) == 0) {\n"
                "\t\tret = sde_kms->hw_intr->ops.disable_irq_nolock(\n",
            ),
            (
                "u32 sde_core_irq_read_nolock(struct sde_kms *sde_kms, int irq_idx, bool clear)\n"
                "{\n"
                "\tif (!sde_kms || !sde_kms->hw_intr ||\n"
                "\t\t\t!sde_kms->hw_intr->ops.get_interrupt_status)\n",
                "u32 sde_core_irq_read_nolock(struct sde_kms *sde_kms, int irq_idx, bool clear)\n"
                "{\n"
                "\tif (!sde_kms || !sde_kms->hw_intr ||\n"
                "\t\t\t!sde_kms->hw_intr->ops.get_intr_status_nolock)\n",
            ),
            (
                "int sde_core_irq_register_callback(struct sde_kms *sde_kms, int irq_idx,\n"
                "\t\tstruct sde_irq_callback *register_irq_cb)\n"
                "{\n"
                "\tunsigned long irq_flags;\n"
                "\n"
                "\tif (!sde_kms || !sde_kms->irq_obj.irq_cb_tbl) {\n",
                "int sde_core_irq_register_callback(struct sde_kms *sde_kms, int irq_idx,\n"
                "\t\tstruct sde_irq_callback *register_irq_cb)\n"
                "{\n"
                "\tunsigned long irq_flags;\n"
                "\n"
                "\tif (!sde_kms || !sde_kms->hw_intr || !sde_kms->irq_obj.irq_cb_tbl) {\n",
            ),
            (
                "int sde_core_irq_unregister_callback(struct sde_kms *sde_kms, int irq_idx,\n"
                "\t\tstruct sde_irq_callback *register_irq_cb)\n"
                "{\n"
                "\tunsigned long irq_flags;\n"
                "\n"
                "\tif (!sde_kms || !sde_kms->irq_obj.irq_cb_tbl) {\n",
                "int sde_core_irq_unregister_callback(struct sde_kms *sde_kms, int irq_idx,\n"
                "\t\tstruct sde_irq_callback *register_irq_cb)\n"
                "{\n"
                "\tunsigned long irq_flags;\n"
                "\n"
                "\tif (!sde_kms || !sde_kms->hw_intr || !sde_kms->irq_obj.irq_cb_tbl ||\n"
                "\t\t\t!sde_kms->irq_obj.enable_counts) {\n",
            ),
            (
                "\t/* Create irq callbacks for all possible irq_idx */\n"
                "\tsde_kms->irq_obj.total_irqs = sde_kms->hw_intr->sde_irq_map_size;\n"
                "\tsde_kms->irq_obj.irq_cb_tbl = kcalloc(sde_kms->irq_obj.total_irqs,\n"
                "\t\t\tsizeof(struct list_head), GFP_KERNEL);\n"
                "\tsde_kms->irq_obj.enable_counts = kcalloc(sde_kms->irq_obj.total_irqs,\n"
                "\t\t\tsizeof(atomic_t), GFP_KERNEL);\n"
                "\tsde_kms->irq_obj.irq_counts = kcalloc(sde_kms->irq_obj.total_irqs,\n"
                "\t\t\tsizeof(atomic_t), GFP_KERNEL);\n"
                "\tif (!sde_kms->irq_obj.irq_cb_tbl || !sde_kms->irq_obj.enable_counts\n"
                "\t\t\t|| !sde_kms->irq_obj.irq_counts)\n"
                "\t\treturn;\n",
                "\tif (!sde_kms->hw_intr)\n"
                "\t\treturn;\n"
                "\n"
                "\t/* Create irq callbacks for all possible irq_idx */\n"
                "\tsde_kms->irq_obj.total_irqs = sde_kms->hw_intr->sde_irq_map_size;\n"
                "\tsde_kms->irq_obj.irq_cb_tbl = kcalloc(sde_kms->irq_obj.total_irqs,\n"
                "\t\t\tsizeof(struct list_head), GFP_KERNEL);\n"
                "\tsde_kms->irq_obj.enable_counts = kcalloc(sde_kms->irq_obj.total_irqs,\n"
                "\t\t\tsizeof(atomic_t), GFP_KERNEL);\n"
                "\tsde_kms->irq_obj.irq_counts = kcalloc(sde_kms->irq_obj.total_irqs,\n"
                "\t\t\tsizeof(atomic_t), GFP_KERNEL);\n"
                "\tif (!sde_kms->irq_obj.irq_cb_tbl || !sde_kms->irq_obj.enable_counts\n"
                "\t\t\t|| !sde_kms->irq_obj.irq_counts) {\n"
                "\t\tkfree(sde_kms->irq_obj.irq_cb_tbl);\n"
                "\t\tkfree(sde_kms->irq_obj.enable_counts);\n"
                "\t\tkfree(sde_kms->irq_obj.irq_counts);\n"
                "\t\tsde_kms->irq_obj.irq_cb_tbl = NULL;\n"
                "\t\tsde_kms->irq_obj.enable_counts = NULL;\n"
                "\t\tsde_kms->irq_obj.irq_counts = NULL;\n"
                "\t\tsde_kms->irq_obj.total_irqs = 0;\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 0; i < sde_kms->irq_obj.total_irqs; i++)\n"
                "\t\tif (atomic_read(&sde_kms->irq_obj.enable_counts[i]) ||\n"
                "\t\t\t\t!list_empty(&sde_kms->irq_obj.irq_cb_tbl[i]))\n"
                "\t\t\tSDE_ERROR(\"irq_idx=%d still enabled/registered\\n\", i);\n",
                "\tif (sde_kms->irq_obj.enable_counts && sde_kms->irq_obj.irq_cb_tbl) {\n"
                "\t\tfor (i = 0; i < sde_kms->irq_obj.total_irqs; i++)\n"
                "\t\t\tif (atomic_read(&sde_kms->irq_obj.enable_counts[i]) ||\n"
                "\t\t\t\t\t!list_empty(&sde_kms->irq_obj.irq_cb_tbl[i]))\n"
                "\t\t\t\tSDE_ERROR(\"irq_idx=%d still enabled/registered\\n\", i);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 4. techpack/display/msm/sde/sde_core_perf.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_core_perf.c",
        "/* COS17_R8_W2A_SDE_CORE_PERF_FIX */",
        "sde_core_perf.c LLCC slice leak/bounds, NULL state/catalog/uidle, and clk_round_rate fixes",
        [
            (
                "\tif (!kms || !kms->dev || !kms->dev->dev) {\n"
                "\t\tSDE_ERROR(\"wrong params won't activate llcc\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n",
                "\tif (!kms || !kms->dev || !kms->dev->dev ||\n"
                "\t\t\ttype >= SDE_SYS_CACHE_MAX) { /* COS17_R8_W2A_SDE_CORE_PERF_FIX */\n"
                "\t\tSDE_ERROR(\"wrong params won't activate llcc\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n",
            ),
            (
                "\tif (activate) {\n"
                "\t\tllcc_slice_activate(slice);\n"
                "\t\tkms->perf.llcc_active[type] = true;\n"
                "\t} else {\n"
                "\t\tllcc_slice_deactivate(slice);\n"
                "\t\tkms->perf.llcc_active[type] = false;\n"
                "\t}\n",
                "\tif (activate) {\n"
                "\t\tllcc_slice_activate(slice);\n"
                "\t\tkms->perf.llcc_active[type] = true;\n"
                "\t} else {\n"
                "\t\tllcc_slice_deactivate(slice);\n"
                "\t\tkms->perf.llcc_active[type] = false;\n"
                "\t}\n"
                "\tllcc_slice_putd(slice);\n",
            ),
            (
                "\tstruct sde_sc_cfg *sc_cfg = kms->perf.catalog->sc_cfg;\n"
                "\tstruct sde_core_perf_params *cur_perf;\n"
                "\tenum sde_crtc_client_type curr_client_type\n"
                "\t\t\t\t\t= sde_crtc_get_client_type(crtc);\n"
                "\tu32 llcc_active = 0;\n"
                "\n"
                "\tif (!sc_cfg[type].has_sys_cache) {\n",
                "\tstruct sde_sc_cfg *sc_cfg;\n"
                "\tstruct sde_core_perf_params *cur_perf;\n"
                "\tenum sde_crtc_client_type curr_client_type;\n"
                "\tu32 llcc_active = 0;\n"
                "\n"
                "\tif (!kms->perf.catalog || type >= SDE_SYS_CACHE_MAX)\n"
                "\t\treturn;\n"
                "\tsc_cfg = kms->perf.catalog->sc_cfg;\n"
                "\tcurr_client_type = sde_crtc_get_client_type(crtc);\n"
                "\n"
                "\tif (!sc_cfg[type].has_sys_cache) {\n",
            ),
            (
                "\tkms = _sde_crtc_get_kms(crtc);\n"
                "\tif (!kms || !kms->catalog) {\n"
                "\t\tSDE_ERROR(\"invalid kms\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\n"
                "\told = &sde_crtc->cur_perf;\n",
                "\tkms = _sde_crtc_get_kms(crtc);\n"
                "\tif (!kms || !kms->catalog || !kms->perf.catalog) {\n"
                "\t\tSDE_ERROR(\"invalid kms\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\n"
                "\told = &sde_crtc->cur_perf;\n",
            ),
            (
                "\tkms = _sde_crtc_get_kms(crtc);\n"
                "\tif (!kms || !kms->catalog) {\n"
                "\t\tSDE_ERROR(\"invalid kms\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&sde_core_perf_lock);\n"
                "\n"
                "\tif (!kms->perf.catalog->uidle_cfg.uidle_rev ||\n",
                "\tkms = _sde_crtc_get_kms(crtc);\n"
                "\tif (!kms || !kms->catalog || !kms->perf.catalog) {\n"
                "\t\tSDE_ERROR(\"invalid kms\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&sde_core_perf_lock);\n"
                "\n"
                "\tif (!kms->perf.catalog->uidle_cfg.uidle_rev ||\n",
            ),
            (
                "\t/* If perf counters enabled, set them up now */\n"
                "\tif (kms->catalog->uidle_cfg.debugfs_perf)\n"
                "\t\t_sde_core_perf_uidle_setup_cntr(kms, enable);\n",
                "\t/* If perf counters enabled, set them up now */\n"
                "\tif (kms->catalog->uidle_cfg.debugfs_perf && kms->hw_uidle)\n"
                "\t\t_sde_core_perf_uidle_setup_cntr(kms, enable);\n",
            ),
            (
                "\tcase RT_RSC_CLIENT:\n"
                "\t\tsde_cstate = to_sde_crtc_state(crtc->state);\n"
                "\t\tsde_rsc_client_vote(sde_cstate->rsc_client,\n"
                "\t\t\t\tbus_id, bus_ab_quota, bus_ib_quota);\n"
                "\t\tSDE_DEBUG(\"client:%s bus_id=%d ab=%llu ib=%llu\\n\", \"rt_rsc\",\n"
                "\t\t\t\tbus_id, bus_ab_quota, bus_ib_quota);\n"
                "\t\tbreak;\n",
                "\tcase RT_RSC_CLIENT:\n"
                "\t\tif (crtc->state) {\n"
                "\t\t\tsde_cstate = to_sde_crtc_state(crtc->state);\n"
                "\t\t\tif (sde_cstate->rsc_client)\n"
                "\t\t\t\tsde_rsc_client_vote(sde_cstate->rsc_client,\n"
                "\t\t\t\t\t\tbus_id, bus_ab_quota, bus_ib_quota);\n"
                "\t\t}\n"
                "\t\tSDE_DEBUG(\"client:%s bus_id=%d ab=%llu ib=%llu\\n\", \"rt_rsc\",\n"
                "\t\t\t\tbus_id, bus_ab_quota, bus_ib_quota);\n"
                "\t\tbreak;\n",
            ),
            (
                "\t\tcase APPS_RSC_MODE:\n"
                "\t\t\tsde_cstate = to_sde_crtc_state(crtc->state);\n"
                "\t\t\tif (sde_cstate->rsc_client) {\n",
                "\t\tcase APPS_RSC_MODE:\n"
                "\t\t\tsde_cstate = crtc->state ? to_sde_crtc_state(crtc->state) : NULL;\n"
                "\t\t\tif (sde_cstate && sde_cstate->rsc_client) {\n",
            ),
            (
                "\t\t\tclk_rate = max(tmp_rate, clk_rate);\n"
                "\n"
                "\t\t\tclk_rate = clk_round_rate(kms->perf.core_clk, clk_rate);\n",
                "\t\t\tclk_rate = max(tmp_rate, clk_rate);\n"
                "\n"
                "\t\t\t{\n"
                "\t\t\t\tlong rounded = clk_round_rate(kms->perf.core_clk, clk_rate);\n"
                "\n"
                "\t\t\t\tif (rounded >= 0)\n"
                "\t\t\t\t\tclk_rate = (u64)rounded;\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (!crtc) {\n"
                "\t\tSDE_ERROR(\"invalid crtc\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tkms = _sde_crtc_get_kms(crtc);\n"
                "\tif (!kms || !kms->catalog) {\n"
                "\t\tSDE_ERROR(\"invalid kms\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tpriv = kms->dev->dev_private;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tsde_cstate = to_sde_crtc_state(crtc->state);\n",
                "\tif (!crtc || !crtc->state) {\n"
                "\t\tSDE_ERROR(\"invalid crtc\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tkms = _sde_crtc_get_kms(crtc);\n"
                "\tif (!kms || !kms->catalog || !kms->dev) {\n"
                "\t\tSDE_ERROR(\"invalid kms\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tpriv = kms->dev->dev_private;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tsde_cstate = to_sde_crtc_state(crtc->state);\n",
            ),
            (
                "\tif (!perf)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (count >= sizeof(buf))\n",
                "\tif (!perf || !perf->catalog)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (count >= sizeof(buf))\n",
            ),
            (
                "\tchar buf[20] = {'\\0'};\n"
                "\n"
                "\tif (!perf)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (*ppos)\n",
                "\tchar buf[20] = {'\\0'};\n"
                "\n"
                "\tif (!perf || !perf->catalog)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (*ppos)\n",
            ),
        ],
    )

    # =========================================================================
    # 5. techpack/display/msm/sde/sde_crtc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_crtc.c",
        "/* COS17_R8_W2A_SDE_CRTC_FIX */",
        "sde_crtc.c overflow, div-by-zero, bounds, NULL, IS_ERR_OR_NULL, leak, and debugfs fixes",
        [
            (
                "\tstruct sde_crtc *sde_crtc;\n"
                "\tint res;\n"
                "\n"
                "\t/* Base of the input */\n"
                "\tint cnt = 10;\n"
                "\n"
                "\tif (!device || !buf) {\n"
                "\t\tSDE_ERROR(\"invalid input param(s)\\n\");\n"
                "\t\treturn -EAGAIN;\n"
                "\t}\n"
                "\n"
                "\tcrtc = dev_get_drvdata(device);\n"
                "\tif (!crtc)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\n"
                "\tres = kstrtou32(buf, cnt, &sde_crtc->fps_info.fps_periodic_duration);\n"
                "\tif (res < 0)\n"
                "\t\treturn res;\n"
                "\n"
                "\tif (sde_crtc->fps_info.fps_periodic_duration <= 0)\n"
                "\t\tsde_crtc->fps_info.fps_periodic_duration =\n"
                "\t\t\t\t\t\tDEFAULT_FPS_PERIOD_1_SEC;\n"
                "\telse if ((sde_crtc->fps_info.fps_periodic_duration) * MILI_TO_MICRO >\n"
                "\t\t\t\t\t\tMAX_FPS_PERIOD_5_SECONDS)\n"
                "\t\tsde_crtc->fps_info.fps_periodic_duration =\n"
                "\t\t\t\t\t\tMAX_FPS_PERIOD_5_SECONDS;\n"
                "\telse\n"
                "\t\tsde_crtc->fps_info.fps_periodic_duration *= MILI_TO_MICRO;\n",
                "\tstruct sde_crtc *sde_crtc; /* COS17_R8_W2A_SDE_CRTC_FIX */\n"
                "\tint res;\n"
                "\tu32 val;\n"
                "\n"
                "\t/* Base of the input */\n"
                "\tint cnt = 10;\n"
                "\n"
                "\tif (!device || !buf) {\n"
                "\t\tSDE_ERROR(\"invalid input param(s)\\n\");\n"
                "\t\treturn -EAGAIN;\n"
                "\t}\n"
                "\n"
                "\tcrtc = dev_get_drvdata(device);\n"
                "\tif (!crtc)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\n"
                "\tres = kstrtou32(buf, cnt, &val);\n"
                "\tif (res < 0)\n"
                "\t\treturn res;\n"
                "\n"
                "\tif (val == 0)\n"
                "\t\tsde_crtc->fps_info.fps_periodic_duration =\n"
                "\t\t\t\t\t\tDEFAULT_FPS_PERIOD_1_SEC;\n"
                "\telse if (val > MAX_FPS_PERIOD_5_SECONDS / MILI_TO_MICRO)\n"
                "\t\tsde_crtc->fps_info.fps_periodic_duration =\n"
                "\t\t\t\t\t\tMAX_FPS_PERIOD_5_SECONDS;\n"
                "\telse\n"
                "\t\tsde_crtc->fps_info.fps_periodic_duration = val * MILI_TO_MICRO;\n",
            ),
            (
                "\t\tif (diff_us >= sde_crtc->fps_info.fps_periodic_duration) {\n"
                "\n"
                "\t\t\t/* Multiplying with 10 to get fps in floating point */\n",
                "\t\tif (diff_us > 0 && diff_us >= sde_crtc->fps_info.fps_periodic_duration) {\n"
                "\n"
                "\t\t\t/* Multiplying with 10 to get fps in floating point */\n",
            ),
            (
                "\tcrtc = dev_get_drvdata(device);\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"VSYNC=%llu\\n\",\n",
                "\tcrtc = dev_get_drvdata(device);\n"
                "\tif (!crtc)\n"
                "\t\treturn -EINVAL;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"VSYNC=%llu\\n\",\n",
            ),
            (
                "\tcrtc = dev_get_drvdata(device);\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"RETIRE_FRAME_TIME=%llu\\n\",\n",
                "\tcrtc = dev_get_drvdata(device);\n"
                "\tif (!crtc)\n"
                "\t\treturn -EINVAL;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"RETIRE_FRAME_TIME=%llu\\n\",\n",
            ),
            (
                "\tdrm_crtc_cleanup(crtc);\n"
                "\tmutex_destroy(&sde_crtc->crtc_lock);\n"
                "\tkfree(sde_crtc);\n"
                "}\n",
                "\tdrm_crtc_cleanup(crtc);\n"
                "\tkfree(sde_crtc->fps_info.time_buf);\n"
                "\tmutex_destroy(&sde_crtc->crtc_lock);\n"
                "\tkfree(sde_crtc);\n"
                "}\n",
            ),
            (
                "\tlm->ops.setup_blend_config(lm, pstate->stage, fg_alpha,\n"
                "\t\t\t\t\t\tbg_alpha, blend_op);\n",
                "\tif (lm && lm->ops.setup_blend_config)\n"
                "\t\tlm->ops.setup_blend_config(lm, pstate->stage, fg_alpha,\n"
                "\t\t\t\t\t\t\tbg_alpha, blend_op);\n",
            ),
            (
                "\t\tlm = mixer[i].hw_lm;\n"
                "\t\tmixer[i].mixer_op_mode |= 1 << split_dim_layer.stage;\n"
                "\t\tlm->ops.setup_dim_layer(lm, &split_dim_layer);\n",
                "\t\tlm = mixer[i].hw_lm;\n"
                "\t\tif (!lm || !lm->ops.setup_dim_layer ||\n"
                "\t\t\t\tsplit_dim_layer.stage >= SDE_STAGE_MAX)\n"
                "\t\t\tcontinue;\n"
                "\t\tmixer[i].mixer_op_mode |= 1 << split_dim_layer.stage;\n"
                "\t\tlm->ops.setup_dim_layer(lm, &split_dim_layer);\n",
            ),
            (
                "\tif (!crtc || !state || lm_idx >= ARRAY_SIZE(crtc_state->lm_bounds))\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!crtc || !state || lm_idx < 0 ||\n"
                "\t\t\tlm_idx >= ARRAY_SIZE(crtc_state->lm_bounds))\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(pstate)) {\n"
                "\t\t\tint rc = PTR_ERR(pstate);\n"
                "\n"
                "\t\t\tSDE_ERROR(\"%s: failed to get plane%d state, %d\\n\",\n"
                "\t\t\t\t\tsde_crtc->name, plane->base.id, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "\t\tif (IS_ERR_OR_NULL(pstate)) {\n"
                "\t\t\tint rc = pstate ? PTR_ERR(pstate) : -EINVAL;\n"
                "\n"
                "\t\t\tSDE_ERROR(\"%s: failed to get plane%d state, %d\\n\",\n"
                "\t\t\t\t\tsde_crtc->name, plane->base.id, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!crtc)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n"
                "\n"
                "\tfor (lm_idx = 0; lm_idx < sde_crtc->num_mixers; lm_idx++) {\n"
                "\t\tstruct sde_hw_mixer_cfg cfg;\n"
                "\n"
                "\t\tlm_roi = &cstate->lm_roi[lm_idx];\n"
                "\t\thw_lm = sde_crtc->mixers[lm_idx].hw_lm;\n",
                "\tif (!crtc || !crtc->state)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n"
                "\n"
                "\tfor (lm_idx = 0; lm_idx < sde_crtc->num_mixers; lm_idx++) {\n"
                "\t\tstruct sde_hw_mixer_cfg cfg;\n"
                "\n"
                "\t\tlm_roi = &cstate->lm_roi[lm_idx];\n"
                "\t\thw_lm = sde_crtc->mixers[lm_idx].hw_lm;\n"
                "\t\tif (!hw_lm || !hw_lm->ops.setup_mixer_out)\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "\t\t/* stage has already been programmed or BLEND_OP_SKIP type */\n"
                "\t\tif (blend_stage[pstates[i].sde_pstate->stage] ||\n"
                "\t\t\t\tblend_type == SDE_DRM_BLEND_OP_SKIP)\n"
                "\t\t\tcontinue;\n",
                "\t\t/* stage has already been programmed or BLEND_OP_SKIP type */\n"
                "\t\tif (pstates[i].sde_pstate->stage >= SDE_STAGE_MAX ||\n"
                "\t\t\t\tblend_stage[pstates[i].sde_pstate->stage] ||\n"
                "\t\t\t\tblend_type == SDE_DRM_BLEND_OP_SKIP)\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "\t\tset_bit(sde_plane_pipe(plane), fetch_active);\n"
                "\t\tsde_plane_ctl_flush(plane, ctl, true);\n",
                "\t\tif (sde_plane_pipe(plane) < SSPP_MAX)\n"
                "\t\t\tset_bit(sde_plane_pipe(plane), fetch_active);\n"
                "\t\tsde_plane_ctl_flush(plane, ctl, true);\n",
            ),
            (
                "\t\t\tstage_cfg = &sde_crtc->stage_cfg[layout_idx];\n"
                "\t\t\tstage_idx = zpos_cnt[layout_idx][pstate->stage]++;\n"
                "\t\t\tstage_cfg->stage[pstate->stage][stage_idx] =\n"
                "\t\t\t\t\t\tsde_plane_pipe(plane);\n"
                "\t\t\tstage_cfg->multirect_index[pstate->stage][stage_idx] =\n"
                "\t\t\t\t\t\tpstate->multirect_index;\n",
                "\t\t\tif (pstate->stage >= SDE_STAGE_MAX) {\n"
                "\t\t\t\tSDE_ERROR(\"invalid stage %d\\n\", pstate->stage);\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t}\n"
                "\t\t\tstage_cfg = &sde_crtc->stage_cfg[layout_idx];\n"
                "\t\t\tstage_idx = zpos_cnt[layout_idx][pstate->stage];\n"
                "\t\t\tif (stage_idx >= PIPES_PER_STAGE) {\n"
                "\t\t\t\tSDE_ERROR(\"stage %d overflow %d\\n\", pstate->stage, stage_idx);\n"
                "\t\t\t\tgoto end;\n"
                "\t\t\t}\n"
                "\t\t\tzpos_cnt[layout_idx][pstate->stage]++;\n"
                "\t\t\tstage_cfg->stage[pstate->stage][stage_idx] =\n"
                "\t\t\t\t\t\tsde_plane_pipe(plane);\n"
                "\t\t\tstage_cfg->multirect_index[pstate->stage][stage_idx] =\n"
                "\t\t\t\t\t\tpstate->multirect_index;\n",
            ),
            (
                "\tif (ctl->ops.set_active_pipes)\n"
                "\t\tctl->ops.set_active_pipes(ctl, fetch_active);\n",
                "\tif (ctl && ctl->ops.set_active_pipes)\n"
                "\t\tctl->ops.set_active_pipes(ctl, fetch_active);\n",
            ),
            (
                "\tif (!crtc)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tsde_crtc_state = to_sde_crtc_state(crtc->state);\n",
                "\tif (!crtc || !crtc->state)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tsde_crtc_state = to_sde_crtc_state(crtc->state);\n",
            ),
            (
                "\tfor (i = 0; i < sde_crtc->num_mixers; i++) {\n"
                "\t\tif (!mixer[i].hw_lm) {\n"
                "\t\t\tSDE_ERROR(\"invalid lm or ctl assigned to mixer\\n\");\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
                "\tfor (i = 0; i < sde_crtc->num_mixers; i++) {\n"
                "\t\tif (!mixer[i].hw_lm || !mixer[i].hw_ctl) {\n"
                "\t\t\tSDE_ERROR(\"invalid lm or ctl assigned to mixer\\n\");\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
            ),
            (
                "int sde_crtc_find_plane_fb_modes(struct drm_crtc *crtc,\n"
                "\t\tuint32_t *fb_ns, uint32_t *fb_sec, uint32_t *fb_sec_dir)\n"
                "{\n"
                "\tstruct drm_plane *plane;\n"
                "\tstruct sde_plane_state *sde_pstate;\n"
                "\tuint32_t mode = 0;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!crtc) {\n"
                "\t\tSDE_ERROR(\"invalid state\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t*fb_ns = 0;\n"
                "\t*fb_sec = 0;\n"
                "\t*fb_sec_dir = 0;\n"
                "\tdrm_atomic_crtc_for_each_plane(plane, crtc) {\n"
                "\t\tif (IS_ERR_OR_NULL(plane) || IS_ERR_OR_NULL(plane->state)) {\n"
                "\t\t\trc = PTR_ERR(plane);\n"
                "\t\t\tSDE_ERROR(\"crtc%d failed to get plane%d state%d\\n\",\n"
                "\t\t\t\t\tDRMID(crtc), DRMID(plane), rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "int sde_crtc_find_plane_fb_modes(struct drm_crtc *crtc,\n"
                "\t\tuint32_t *fb_ns, uint32_t *fb_sec, uint32_t *fb_sec_dir)\n"
                "{\n"
                "\tstruct drm_plane *plane;\n"
                "\tstruct sde_plane_state *sde_pstate;\n"
                "\tuint32_t mode = 0;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!crtc || !fb_ns || !fb_sec || !fb_sec_dir) {\n"
                "\t\tSDE_ERROR(\"invalid state\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t*fb_ns = 0;\n"
                "\t*fb_sec = 0;\n"
                "\t*fb_sec_dir = 0;\n"
                "\tdrm_atomic_crtc_for_each_plane(plane, crtc) {\n"
                "\t\tif (IS_ERR_OR_NULL(plane) || IS_ERR_OR_NULL(plane->state)) {\n"
                "\t\t\trc = IS_ERR(plane) ? PTR_ERR(plane) :\n"
                "\t\t\t     (plane && IS_ERR(plane->state) ? PTR_ERR(plane->state) : -EINVAL);\n"
                "\t\t\tSDE_ERROR(\"crtc%d failed to get plane%d state%d\\n\",\n"
                "\t\t\t\t\tDRMID(crtc), IS_ERR_OR_NULL(plane) ? -1 : DRMID(plane), rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "int sde_crtc_state_find_plane_fb_modes(struct drm_crtc_state *state,\n"
                "\t\tuint32_t *fb_ns, uint32_t *fb_sec, uint32_t *fb_sec_dir)\n"
                "{\n"
                "\tstruct drm_plane *plane;\n"
                "\tconst struct drm_plane_state *pstate;\n"
                "\tstruct sde_plane_state *sde_pstate;\n"
                "\tuint32_t mode = 0;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!state) {\n"
                "\t\tSDE_ERROR(\"invalid state\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t*fb_ns = 0;\n"
                "\t*fb_sec = 0;\n"
                "\t*fb_sec_dir = 0;\n"
                "\tdrm_atomic_crtc_state_for_each_plane_state(plane, pstate, state) {\n"
                "\t\tif (IS_ERR_OR_NULL(pstate)) {\n"
                "\t\t\trc = PTR_ERR(pstate);\n"
                "\t\t\tSDE_ERROR(\"crtc%d failed to get plane%d state%d\\n\",\n"
                "\t\t\t\t\tDRMID(state->crtc), DRMID(plane), rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "int sde_crtc_state_find_plane_fb_modes(struct drm_crtc_state *state,\n"
                "\t\tuint32_t *fb_ns, uint32_t *fb_sec, uint32_t *fb_sec_dir)\n"
                "{\n"
                "\tstruct drm_plane *plane;\n"
                "\tconst struct drm_plane_state *pstate;\n"
                "\tstruct sde_plane_state *sde_pstate;\n"
                "\tuint32_t mode = 0;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!state || !fb_ns || !fb_sec || !fb_sec_dir) {\n"
                "\t\tSDE_ERROR(\"invalid state\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t*fb_ns = 0;\n"
                "\t*fb_sec = 0;\n"
                "\t*fb_sec_dir = 0;\n"
                "\tdrm_atomic_crtc_state_for_each_plane_state(plane, pstate, state) {\n"
                "\t\tif (IS_ERR_OR_NULL(pstate)) {\n"
                "\t\t\trc = pstate ? PTR_ERR(pstate) : -EINVAL;\n"
                "\t\t\tSDE_ERROR(\"crtc%d failed to get plane%d state%d\\n\",\n"
                "\t\t\t\t\tDRMID(state->crtc), DRMID(plane), rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "\tsde_kms = _sde_crtc_get_kms(crtc);\n"
                "\tif (!sde_kms)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsmmu_state = &sde_kms->smmu_state;\n",
                "\tsde_kms = _sde_crtc_get_kms(crtc);\n"
                "\tif (!sde_kms || !sde_kms->catalog)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsmmu_state = &sde_kms->smmu_state;\n",
            ),
            (
                "\tif (!crtc)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n"
                "\tkms = _sde_crtc_get_kms(crtc);\n"
                "\tnum_mixers = sde_crtc->num_mixers;\n"
                "\tcount = cstate->num_ds;\n",
                "\tif (!crtc || !crtc->state)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n"
                "\tkms = _sde_crtc_get_kms(crtc);\n"
                "\tnum_mixers = sde_crtc->num_mixers;\n"
                "\tcount = min_t(int, cstate->num_ds, SDE_MAX_DS_COUNT);\n",
            ),
            (
                "\t\t\tlm_idx = cfg->idx;\n"
                "\t\t\thw_lm  = sde_crtc->mixers[lm_idx].hw_lm;\n"
                "\t\t\thw_ctl = sde_crtc->mixers[lm_idx].hw_ctl;\n"
                "\t\t\thw_ds  = sde_crtc->mixers[lm_idx].hw_ds;\n",
                "\t\t\tlm_idx = cfg->idx;\n"
                "\t\t\tif (lm_idx >= sde_crtc->num_mixers ||\n"
                "\t\t\t\t\tlm_idx >= ARRAY_SIZE(sde_crtc->mixers))\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\thw_lm  = sde_crtc->mixers[lm_idx].hw_lm;\n"
                "\t\t\thw_ctl = sde_crtc->mixers[lm_idx].hw_ctl;\n"
                "\t\t\thw_ds  = sde_crtc->mixers[lm_idx].hw_ds;\n",
            ),
            (
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tpriv = crtc->dev->dev_private;\n"
                "\tcrtc_id = drm_crtc_index(crtc);\n"
                "\n"
                "\tSDE_DEBUG(\"crtc%d\\n\", crtc->base.id);\n",
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tpriv = crtc->dev->dev_private;\n"
                "\tcrtc_id = drm_crtc_index(crtc);\n"
                "\tif (crtc_id >= ARRAY_SIZE(priv->event_thread)) {\n"
                "\t\tSDE_ERROR(\"invalid crtc_id %u\\n\", crtc_id);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tSDE_DEBUG(\"crtc%d\\n\", crtc->base.id);\n",
            ),
            (
                "void sde_crtc_complete_flip(struct drm_crtc *crtc,\n"
                "\t\tstruct drm_file *file)\n"
                "{\n"
                "\tstruct sde_crtc *sde_crtc = to_sde_crtc(crtc);\n"
                "\tstruct drm_device *dev = crtc->dev;\n"
                "\tstruct drm_pending_vblank_event *event;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&dev->event_lock, flags);\n",
                "void sde_crtc_complete_flip(struct drm_crtc *crtc,\n"
                "\t\tstruct drm_file *file)\n"
                "{\n"
                "\tstruct sde_crtc *sde_crtc;\n"
                "\tstruct drm_device *dev;\n"
                "\tstruct drm_pending_vblank_event *event;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (!crtc || !crtc->dev)\n"
                "\t\treturn;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tdev = crtc->dev;\n"
                "\n"
                "\tspin_lock_irqsave(&dev->event_lock, flags);\n",
            ),
            (
                "u32 sde_crtc_get_dfps_maxfps(struct drm_crtc *crtc)\n"
                "{\n"
                "\tstruct drm_encoder *encoder;\n"
                "\n"
                "\tif (!crtc || !crtc->dev) {\n",
                "u32 sde_crtc_get_dfps_maxfps(struct drm_crtc *crtc)\n"
                "{\n"
                "\tstruct drm_encoder *encoder;\n"
                "\n"
                "\tif (!crtc || !crtc->dev || !crtc->state) {\n",
            ),
            (
                "static void sde_crtc_vblank_cb(void *data)\n"
                "{\n"
                "\tstruct drm_crtc *crtc = (struct drm_crtc *)data;\n"
                "\tstruct sde_crtc *sde_crtc = to_sde_crtc(crtc);\n"
                "\n"
                "\t/* keep statistics on vblank callback - with auto reset via debugfs */\n"
                "\tif (ktime_compare(sde_crtc->vblank_cb_time, ktime_set(0, 0)) == 0)\n"
                "\t\tsde_crtc->vblank_cb_time = ktime_get();\n"
                "\telse\n"
                "\t\tsde_crtc->vblank_cb_count++;\n"
                "\n"
                "\tsde_crtc->vblank_last_cb_time = ktime_get();\n"
                "\tsysfs_notify_dirent(sde_crtc->vsync_event_sf);\n",
                "static void sde_crtc_vblank_cb(void *data)\n"
                "{\n"
                "\tstruct drm_crtc *crtc = (struct drm_crtc *)data;\n"
                "\tstruct sde_crtc *sde_crtc;\n"
                "\n"
                "\tif (!crtc)\n"
                "\t\treturn;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\n"
                "\t/* keep statistics on vblank callback - with auto reset via debugfs */\n"
                "\tif (ktime_compare(sde_crtc->vblank_cb_time, ktime_set(0, 0)) == 0)\n"
                "\t\tsde_crtc->vblank_cb_time = ktime_get();\n"
                "\telse\n"
                "\t\tsde_crtc->vblank_cb_count++;\n"
                "\n"
                "\tsde_crtc->vblank_last_cb_time = ktime_get();\n"
                "\tif (sde_crtc->vsync_event_sf)\n"
                "\t\tsysfs_notify_dirent(sde_crtc->vsync_event_sf);\n",
            ),
            (
                "\tstruct sde_drm_scaler_v2 scaler_v2;\n"
                "\tvoid __user *scaler_v2_usr;\n"
                "\tint i, count;\n",
                "\tstruct sde_drm_scaler_v2 scaler_v2;\n"
                "\tvoid __user *scaler_v2_usr;\n"
                "\tint i;\n"
                "\tu32 count;\n",
            ),
            (
                "\t\thw_ds = sde_crtc->mixers[lm_idx].hw_ds;\n"
                "\n"
                "\t\tif (!max_in_width && !max_out_width) {\n",
                "\t\thw_ds = sde_crtc->mixers[lm_idx].hw_ds;\n"
                "\t\tif (!hw_ds || !hw_ds->scl || !hw_ds->scl->top) {\n"
                "\t\t\tSDE_ERROR(\"crtc%d: invalid hw_ds for lm %d\\n\",\n"
                "\t\t\t\t\tcrtc->base.id, lm_idx);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!max_in_width && !max_out_width) {\n",
            ),
            (
                "\tstruct sde_crtc *sde_crtc = to_sde_crtc(crtc);\n"
                "\tstruct sde_kms *sde_kms = _sde_crtc_get_kms(crtc);\n"
                "\tstruct sde_rm *rm = &sde_kms->rm;\n"
                "\tstruct sde_crtc_mixer *mixer;\n"
                "\tstruct sde_hw_ctl *last_valid_ctl = NULL;\n"
                "\tint i;\n"
                "\tstruct sde_rm_hw_iter lm_iter, ctl_iter, dspp_iter, ds_iter;\n"
                "\n"
                "\tsde_rm_init_hw_iter(&lm_iter, enc->base.id, SDE_HW_BLK_LM);\n",
                "\tstruct sde_crtc *sde_crtc = to_sde_crtc(crtc);\n"
                "\tstruct sde_kms *sde_kms = _sde_crtc_get_kms(crtc);\n"
                "\tstruct sde_rm *rm;\n"
                "\tstruct sde_crtc_mixer *mixer;\n"
                "\tstruct sde_hw_ctl *last_valid_ctl = NULL;\n"
                "\tint i;\n"
                "\tstruct sde_rm_hw_iter lm_iter, ctl_iter, dspp_iter, ds_iter;\n"
                "\n"
                "\tif (!sde_kms)\n"
                "\t\treturn;\n"
                "\trm = &sde_kms->rm;\n"
                "\n"
                "\tsde_rm_init_hw_iter(&lm_iter, enc->base.id, SDE_HW_BLK_LM);\n",
            ),
            (
                "\tif (!crtc) {\n"
                "\t\tSDE_ERROR(\"invalid crtc\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!crtc->state->enable) {\n"
                "\t\tSDE_DEBUG(\"crtc%d -> enable %d, skip atomic_begin\\n\",\n",
                "\tif (!crtc || !crtc->state) {\n"
                "\t\tSDE_ERROR(\"invalid crtc\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!crtc->state->enable) {\n"
                "\t\tSDE_DEBUG(\"crtc%d -> enable %d, skip atomic_begin\\n\",\n",
            ),
            (
                "\tif (crtc->state->mode_changed || sde_kms->perf.catalog->uidle_cfg.dirty)\n"
                "\t\tsde_core_perf_crtc_update_uidle(crtc, true);\n",
                "\tif (crtc->state->mode_changed ||\n"
                "\t\t\t(sde_kms->perf.catalog && sde_kms->perf.catalog->uidle_cfg.dirty))\n"
                "\t\tsde_core_perf_crtc_update_uidle(crtc, true);\n",
            ),
            (
                "\tapply_cp_prop = sde_kms->catalog->trusted_vm_env ?\n"
                "\t\t\ttrue : sde_crtc->enabled;\n",
                "\tapply_cp_prop = (sde_kms->catalog && sde_kms->catalog->trusted_vm_env) ?\n"
                "\t\t\ttrue : sde_crtc->enabled;\n",
            ),
            (
                "\tif (!crtc || !crtc->dev || !crtc->dev->dev_private) {\n"
                "\t\tSDE_ERROR(\"invalid crtc\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!crtc->state->enable) {\n"
                "\t\tSDE_DEBUG(\"crtc%d -> enable %d, skip atomic_flush\\n\",\n",
                "\tif (!crtc || !crtc->dev || !crtc->dev->dev_private || !crtc->state) {\n"
                "\t\tSDE_ERROR(\"invalid crtc\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!crtc->state->enable) {\n"
                "\t\tSDE_DEBUG(\"crtc%d -> enable %d, skip atomic_flush\\n\",\n",
            ),
            (
                "\tencoder_mask = state->encoder_mask ? state->encoder_mask :\n"
                "\t\t\t\tcrtc->state->encoder_mask;\n",
                "\tencoder_mask = state->encoder_mask ? state->encoder_mask :\n"
                "\t\t\t\t(crtc->state ? crtc->state->encoder_mask : 0);\n",
            ),
            (
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tmixer = sde_crtc->mixers;\n"
                "\tif (!mixer)\n"
                "\t\treturn;\n"
                "\tctl = mixer->hw_ctl;\n",
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tmixer = sde_crtc->mixers;\n"
                "\tif (!sde_crtc->num_mixers || !mixer->hw_ctl)\n"
                "\t\treturn;\n"
                "\tctl = mixer->hw_ctl;\n",
            ),
            (
                "\tif (!crtc) {\n"
                "\t\tSDE_ERROR(\"invalid argument\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tdev = crtc->dev;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tsde_kms = _sde_crtc_get_kms(crtc);\n",
                "\tif (!crtc || !crtc->state) {\n"
                "\t\tSDE_ERROR(\"invalid argument\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tdev = crtc->dev;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tsde_kms = _sde_crtc_get_kms(crtc);\n",
            ),
            (
                "\tSDE_EVT32(DRMID(crtc), enable, sde_crtc->enabled,\n"
                "\t\t\tcrtc->state->encoder_mask,\n"
                "\t\t\tsde_crtc->cached_encoder_mask);\n",
                "\tSDE_EVT32(DRMID(crtc), enable, sde_crtc->enabled,\n"
                "\t\t\tcrtc->state ? crtc->state->encoder_mask : 0,\n"
                "\t\t\tsde_crtc->cached_encoder_mask);\n",
            ),
            (
                "\t/* clearing lm cfg marks it dirty to force reprogramming next update */\n"
                "\tfor (lm_idx = 0; lm_idx < sde_crtc->num_mixers; lm_idx++) {\n"
                "\t\thw_lm = sde_crtc->mixers[lm_idx].hw_lm;\n"
                "\t\thw_lm->cfg.out_width = 0;\n"
                "\t\thw_lm->cfg.out_height = 0;\n"
                "\t}\n",
                "\t/* clearing lm cfg marks it dirty to force reprogramming next update */\n"
                "\tfor (lm_idx = 0; lm_idx < sde_crtc->num_mixers; lm_idx++) {\n"
                "\t\thw_lm = sde_crtc->mixers[lm_idx].hw_lm;\n"
                "\t\tif (!hw_lm)\n"
                "\t\t\tcontinue;\n"
                "\t\thw_lm->cfg.out_width = 0;\n"
                "\t\thw_lm->cfg.out_height = 0;\n"
                "\t}\n",
            ),
            (
                "void sde_crtc_reset_sw_state(struct drm_crtc *crtc)\n"
                "{\n"
                "\tstruct sde_crtc_state *cstate = to_sde_crtc_state(crtc->state);\n"
                "\tstruct drm_plane *plane;\n"
                "\tstruct sde_crtc *sde_crtc = to_sde_crtc(crtc);\n",
                "void sde_crtc_reset_sw_state(struct drm_crtc *crtc)\n"
                "{\n"
                "\tstruct sde_crtc_state *cstate;\n"
                "\tstruct drm_plane *plane;\n"
                "\tstruct sde_crtc *sde_crtc;\n"
                "\n"
                "\tif (!crtc || !crtc->state)\n"
                "\t\treturn;\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n",
            ),
            (
                "static void sde_crtc_post_ipc(struct drm_crtc *crtc)\n"
                "{\n"
                "\tstruct sde_crtc *sde_crtc;\n"
                "\tstruct sde_crtc_state *cstate;\n"
                "\tstruct drm_encoder *encoder;\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n",
                "static void sde_crtc_post_ipc(struct drm_crtc *crtc)\n"
                "{\n"
                "\tstruct sde_crtc *sde_crtc;\n"
                "\tstruct sde_crtc_state *cstate;\n"
                "\tstruct drm_encoder *encoder;\n"
                "\n"
                "\tif (!crtc || !crtc->state)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n",
            ),
            (
                "\tcase SDE_POWER_EVENT_PRE_DISABLE:\n"
                "\t\tdrm_for_each_encoder_mask(encoder, crtc->dev,\n"
                "\t\t\t\tcrtc->state->encoder_mask) {\n"
                "\t\t\t/*\n"
                "\t\t\t * disable the vsync source after updating the\n"
                "\t\t\t * rsc state. rsc state update might have vsync wait\n"
                "\t\t\t * and vsync source must be disabled after it.\n"
                "\t\t\t * It will avoid generating any vsync from this point\n"
                "\t\t\t * till mode-2 entry. It is SW workaround for HW\n"
                "\t\t\t * limitation and should not be removed without\n"
                "\t\t\t * checking the updated design.\n"
                "\t\t\t */\n"
                "\t\t\tsde_encoder_control_te(encoder, false);\n"
                "\t\t}\n",
                "\tcase SDE_POWER_EVENT_PRE_DISABLE:\n"
                "\t\tif (crtc->state) {\n"
                "\t\t\tdrm_for_each_encoder_mask(encoder, crtc->dev,\n"
                "\t\t\t\t\tcrtc->state->encoder_mask) {\n"
                "\t\t\t\t/*\n"
                "\t\t\t\t * disable the vsync source after updating the\n"
                "\t\t\t\t * rsc state. rsc state update might have vsync wait\n"
                "\t\t\t\t * and vsync source must be disabled after it.\n"
                "\t\t\t\t * It will avoid generating any vsync from this point\n"
                "\t\t\t\t * till mode-2 entry. It is SW workaround for HW\n"
                "\t\t\t\t * limitation and should not be removed without\n"
                "\t\t\t\t * checking the updated design.\n"
                "\t\t\t\t */\n"
                "\t\t\t\tsde_encoder_control_te(encoder, false);\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "static void _sde_crtc_reset(struct drm_crtc *crtc)\n"
                "{\n"
                "\tstruct sde_crtc *sde_crtc = to_sde_crtc(crtc);\n"
                "\tstruct sde_crtc_state *cstate = to_sde_crtc_state(crtc->state);\n",
                "static void _sde_crtc_reset(struct drm_crtc *crtc)\n"
                "{\n"
                "\tstruct sde_crtc *sde_crtc;\n"
                "\tstruct sde_crtc_state *cstate;\n"
                "\n"
                "\tif (!crtc || !crtc->state)\n"
                "\t\treturn;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n",
            ),
            (
                "\tmutex_unlock(&sde_crtc->crtc_lock);\n"
                "\tkthread_flush_worker(&priv->event_thread[crtc->index].worker);\n"
                "\tmutex_lock(&sde_crtc->crtc_lock);\n",
                "\tmutex_unlock(&sde_crtc->crtc_lock);\n"
                "\tif (crtc->index < ARRAY_SIZE(priv->event_thread))\n"
                "\t\tkthread_flush_worker(&priv->event_thread[crtc->index].worker);\n"
                "\tmutex_lock(&sde_crtc->crtc_lock);\n",
            ),
            (
                "\t\tif (sde_kms->catalog->has_idle_pc)\n"
                "\t\t\tsde_encoder_control_idle_pc(encoder, true);\n",
                "\t\tif (sde_kms->catalog && sde_kms->catalog->has_idle_pc)\n"
                "\t\t\tsde_encoder_control_idle_pc(encoder, true);\n",
            ),
            (
                "\tif (!crtc || !crtc->dev || !crtc->dev->dev_private) {\n"
                "\t\tSDE_ERROR(\"invalid crtc\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tpriv = crtc->dev->dev_private;\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n",
                "\tif (!crtc || !crtc->dev || !crtc->dev->dev_private || !crtc->state) {\n"
                "\t\tSDE_ERROR(\"invalid crtc\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tpriv = crtc->dev->dev_private;\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n",
            ),
            (
                "\tstruct drm_crtc_state *old_state = crtc->state;\n"
                "\tstruct sde_crtc_state *old_cstate = to_sde_crtc_state(old_state);\n",
                "\tstruct drm_crtc_state *old_state = crtc->state;\n"
                "\tstruct sde_crtc_state *old_cstate =\n"
                "\t\t\told_state ? to_sde_crtc_state(old_state) : NULL;\n",
            ),
            (
                "\t\t\tif (!old_state->plane_mask &&\n"
                "\t\t\t\t!old_cstate->num_dim_layers) {\n",
                "\t\t\tif (old_state && !old_state->plane_mask &&\n"
                "\t\t\t\t!old_cstate->num_dim_layers) {\n",
            ),
            (
                "\tif (is_video_mode && smmu_state &&\n"
                "\t\tstate->plane_mask && crtc->state->plane_mask &&\n",
                "\tif (is_video_mode && smmu_state && crtc->state &&\n"
                "\t\tstate->plane_mask && crtc->state->plane_mask &&\n",
            ),
            (
                "\tdrm_atomic_crtc_state_for_each_plane_state(plane, pstate, state) {\n"
                "\t\tif (IS_ERR_OR_NULL(pstate)) {\n"
                "\t\t\trc = PTR_ERR(pstate);\n"
                "\t\t\tSDE_ERROR(\"%s: failed to get plane%d state, %d\\n\",\n"
                "\t\t\t\t\tsde_crtc->name, plane->base.id, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
                "\tdrm_atomic_crtc_state_for_each_plane_state(plane, pstate, state) {\n"
                "\t\tif (IS_ERR_OR_NULL(pstate)) {\n"
                "\t\t\trc = pstate ? PTR_ERR(pstate) : -EINVAL;\n"
                "\t\t\tSDE_ERROR(\"%s: failed to get plane%d state, %d\\n\",\n"
                "\t\t\t\t\tsde_crtc->name, plane->base.id, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (pipe_staged[pstates[*cnt].pipe_id]) {\n"
                "\t\t\tmultirect_plane[multirect_count].r0 =\n"
                "\t\t\t\tpipe_staged[pstates[*cnt].pipe_id];\n"
                "\t\t\tmultirect_plane[multirect_count].r1 = pstate;\n"
                "\t\t\tmultirect_count++;\n"
                "\n"
                "\t\t\tpipe_staged[pstates[*cnt].pipe_id] = NULL;\n"
                "\t\t} else {\n"
                "\t\t\tpipe_staged[pstates[*cnt].pipe_id] = pstate;\n"
                "\t\t}\n",
                "\t\tif (pstates[*cnt].pipe_id >= SSPP_MAX) {\n"
                "\t\t\tSDE_ERROR(\"invalid pipe_id %d\\n\", pstates[*cnt].pipe_id);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tif (pipe_staged[pstates[*cnt].pipe_id]) {\n"
                "\t\t\tif (multirect_count >= SDE_MULTIRECT_PLANE_MAX) {\n"
                "\t\t\t\tSDE_ERROR(\"multirect_count overflow %d\\n\",\n"
                "\t\t\t\t\t\tmultirect_count);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tmultirect_plane[multirect_count].r0 =\n"
                "\t\t\t\tpipe_staged[pstates[*cnt].pipe_id];\n"
                "\t\t\tmultirect_plane[multirect_count].r1 = pstate;\n"
                "\t\t\tmultirect_count++;\n"
                "\n"
                "\t\t\tpipe_staged[pstates[*cnt].pipe_id] = NULL;\n"
                "\t\t} else {\n"
                "\t\t\tpipe_staged[pstates[*cnt].pipe_id] = pstate;\n"
                "\t\t}\n",
            ),
            (
                "\t\t/* verify z_pos setting before using it */\n"
                "\t\tif (z_pos >= SDE_STAGE_MAX - SDE_STAGE_0) {\n",
                "\t\t/* verify z_pos setting before using it */\n"
                "\t\tif (z_pos < 0 || z_pos >= SDE_STAGE_MAX - SDE_STAGE_0) {\n",
            ),
            (
                "\tif (!crtc) {\n"
                "\t\tSDE_ERROR(\"invalid crtc\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdev = crtc->dev;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(state);\n",
                "\tif (!crtc || !state) {\n"
                "\t\tSDE_ERROR(\"invalid crtc\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdev = crtc->dev;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(state);\n",
            ),
            (
                "\tif (catalog->ds[0].top) {\n",
                "\tif (!catalog->ds_count)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (catalog->ds[0].top) {\n",
            ),
            (
                "\tif (catalog->dspp_count && catalog->rc_count)\n"
                "\t\tsde_kms_info_add_keyint(info, \"rc_mem_size\",\n"
                "\t\t\t\tcatalog->dspp[0].sblk->rc.mem_total_size);\n",
                "\tif (catalog->dspp_count && catalog->rc_count && catalog->dspp[0].sblk)\n"
                "\t\tsde_kms_info_add_keyint(info, \"rc_mem_size\",\n"
                "\t\t\t\tcatalog->dspp[0].sblk->rc.mem_total_size);\n",
            ),
            (
                "\tif (!crtc || !state) {\n"
                "\t\tSDE_ERROR(\"invalid argument(s)\\n\");\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tif (!crtc || !state || !property || !val) {\n"
                "\t\tSDE_ERROR(\"invalid argument(s)\\n\");\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "\tsde_crtc = s->private;\n"
                "\tcrtc = &sde_crtc->base;\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n"
                "\n"
                "\tmutex_lock(&sde_crtc->crtc_lock);\n",
                "\tsde_crtc = s->private;\n"
                "\tcrtc = &sde_crtc->base;\n"
                "\tif (!crtc->state)\n"
                "\t\treturn -EINVAL;\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n"
                "\n"
                "\tmutex_lock(&sde_crtc->crtc_lock);\n",
            ),
            (
                "\t\tif (plane->state->fb) {\n"
                "\t\t\tfb = plane->state->fb;\n"
                "\n"
                "\t\t\tseq_printf(s, \"\\tfb:%d image format:%4.4s wxh:%ux%u \",\n",
                "\t\tif (plane->state->fb && plane->state->fb->format) {\n"
                "\t\t\tfb = plane->state->fb;\n"
                "\n"
                "\t\t\tseq_printf(s, \"\\tfb:%d image format:%4.4s wxh:%ux%u \",\n",
            ),
            (
                "\tif (vm_ops && vm_ops->vm_owns_hw && !vm_ops->vm_owns_hw(sde_kms)) {\n"
                "\t\tSDE_DEBUG(\"op not supported due to HW unavailability\\n\");\n"
                "\t\trc = -EOPNOTSUPP;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (sde_kms_is_secure_session_inprogress(sde_kms)) {\n"
                "\t\tSDE_DEBUG(\"crtc:%d misr read not allowed\\n\", DRMID(crtc));\n"
                "\t\trc = -EOPNOTSUPP;\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tif (vm_ops && vm_ops->vm_owns_hw && !vm_ops->vm_owns_hw(sde_kms)) {\n"
                "\t\tSDE_DEBUG(\"op not supported due to HW unavailability\\n\");\n"
                "\t\tlen = -EOPNOTSUPP;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (sde_kms_is_secure_session_inprogress(sde_kms)) {\n"
                "\t\tSDE_DEBUG(\"crtc:%d misr read not allowed\\n\", DRMID(crtc));\n"
                "\t\tlen = -EOPNOTSUPP;\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "static int sde_crtc_debugfs_state_show(struct seq_file *s, void *v)\n"
                "{\n"
                "\tstruct drm_crtc *crtc = (struct drm_crtc *) s->private;\n"
                "\tstruct sde_crtc *sde_crtc = to_sde_crtc(crtc);\n"
                "\tstruct sde_crtc_state *cstate = to_sde_crtc_state(crtc->state);\n"
                "\tint i;\n",
                "static int sde_crtc_debugfs_state_show(struct seq_file *s, void *v)\n"
                "{\n"
                "\tstruct drm_crtc *crtc;\n"
                "\tstruct sde_crtc *sde_crtc;\n"
                "\tstruct sde_crtc_state *cstate;\n"
                "\tint i;\n"
                "\n"
                "\tif (!s || !s->private)\n"
                "\t\treturn -EINVAL;\n"
                "\tcrtc = (struct drm_crtc *) s->private;\n"
                "\tif (!crtc->state)\n"
                "\t\treturn -EINVAL;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n",
            ),
            (
                "\tsde_crtc = s->private;\n"
                "\tcrtc = &sde_crtc->base;\n"
                "\tdev = crtc->dev;\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n",
                "\tsde_crtc = s->private;\n"
                "\tcrtc = &sde_crtc->base;\n"
                "\tdev = crtc->dev;\n"
                "\tif (!crtc->state)\n"
                "\t\treturn -EINVAL;\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n",
            ),
            (
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tpriv = crtc->dev->dev_private;\n"
                "\tcrtc_id = drm_crtc_index(crtc);\n"
                "\n"
                "\t/*\n"
                "\t * Obtain an event struct from the private cache. This event\n",
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tpriv = crtc->dev->dev_private;\n"
                "\tcrtc_id = drm_crtc_index(crtc);\n"
                "\tif (crtc_id >= ARRAY_SIZE(priv->event_thread)) {\n"
                "\t\tSDE_ERROR(\"invalid crtc_id %u\\n\", crtc_id);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * Obtain an event struct from the private cache. This event\n",
            ),
            (
                "\tif (sde_crtc->cache_state != CACHE_STATE_FRAME_WRITE)\n"
                "\t\treturn;\n"
                "\n"
                "\tdrm_for_each_encoder_mask(enc, crtc->dev, crtc->state->encoder_mask) {\n",
                "\tif (sde_crtc->cache_state != CACHE_STATE_FRAME_WRITE || !crtc->state)\n"
                "\t\treturn;\n"
                "\n"
                "\tdrm_for_each_encoder_mask(enc, crtc->dev, crtc->state->encoder_mask) {\n",
            ),
            (
                "\tstruct sde_crtc_state *cstate;\n"
                "\tu32 msecs_fps = 0;\n"
                "\n"
                "\tif (!crtc)\n"
                "\t\treturn;\n"
                "\n"
                "\tdev = crtc->dev;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n"
                "\n"
                "\tif (!dev || !dev->dev_private || !sde_crtc)\n"
                "\t\treturn;\n"
                "\n"
                "\tpriv = dev->dev_private;\n"
                "\tdisp_thread = &priv->disp_thread[crtc->index];\n"
                "\n"
                "\tif (sde_crtc->cache_state != CACHE_STATE_FRAME_WRITE)\n"
                "\t\treturn;\n"
                "\n"
                "\tmsecs_fps = DIV_ROUND_UP((1 * 1000), sde_crtc_get_fps_mode(crtc));\n",
                "\tstruct sde_crtc_state *cstate;\n"
                "\tu32 msecs_fps = 0, fps;\n"
                "\n"
                "\tif (!crtc)\n"
                "\t\treturn;\n"
                "\n"
                "\tdev = crtc->dev;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\tcstate = to_sde_crtc_state(crtc->state);\n"
                "\n"
                "\tif (!dev || !dev->dev_private || !sde_crtc)\n"
                "\t\treturn;\n"
                "\n"
                "\tpriv = dev->dev_private;\n"
                "\tif (crtc->index >= ARRAY_SIZE(priv->disp_thread))\n"
                "\t\treturn;\n"
                "\tdisp_thread = &priv->disp_thread[crtc->index];\n"
                "\n"
                "\tif (sde_crtc->cache_state != CACHE_STATE_FRAME_WRITE)\n"
                "\t\treturn;\n"
                "\n"
                "\tfps = sde_crtc_get_fps_mode(crtc);\n"
                "\tif (!fps)\n"
                "\t\treturn;\n"
                "\tmsecs_fps = DIV_ROUND_UP((1 * 1000), fps);\n",
            ),
            (
                "\tpriv = dev->dev_private;\n"
                "\tkms = to_sde_kms(priv->kms);\n"
                "\n"
                "\tsde_crtc = kzalloc(sizeof(*sde_crtc), GFP_KERNEL);\n",
                "\tif (!dev || !dev->dev_private)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tpriv = dev->dev_private;\n"
                "\tif (!priv->kms)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\tkms = to_sde_kms(priv->kms);\n"
                "\n"
                "\tsde_crtc = kzalloc(sizeof(*sde_crtc), GFP_KERNEL);\n",
            ),
            (
                "\tsde_crtc->fps_info.time_buf = kmalloc_array(MAX_FRAME_COUNT,\n"
                "\t\t\tsizeof(ktime_t), GFP_KERNEL);\n"
                "\n"
                "\tif (!sde_crtc->fps_info.time_buf)\n"
                "\t\tSDE_ERROR(\"invalid buffer\\n\");\n"
                "\telse\n"
                "\t\tmemset(sde_crtc->fps_info.time_buf, 0,\n"
                "\t\t\tsizeof(*(sde_crtc->fps_info.time_buf)));\n",
                "\tsde_crtc->fps_info.time_buf = kcalloc(MAX_FRAME_COUNT,\n"
                "\t\t\tsizeof(ktime_t), GFP_KERNEL);\n"
                "\n"
                "\tif (!sde_crtc->fps_info.time_buf)\n"
                "\t\tSDE_ERROR(\"invalid buffer\\n\");\n",
            ),
            (
                "\trc = _sde_crtc_init_events(sde_crtc);\n"
                "\tif (rc) {\n"
                "\t\tdrm_crtc_cleanup(crtc);\n"
                "\t\tkfree(sde_crtc);\n"
                "\t\treturn ERR_PTR(rc);\n"
                "\t}\n"
                "\n"
                "\t/* initialize output fence support */\n"
                "\tsde_crtc->output_fence = sde_fence_init(sde_crtc->name, crtc->base.id);\n"
                "\n"
                "\tif (IS_ERR(sde_crtc->output_fence)) {\n"
                "\t\trc = PTR_ERR(sde_crtc->output_fence);\n"
                "\t\tSDE_ERROR(\"failed to init fence, %d\\n\", rc);\n"
                "\t\tdrm_crtc_cleanup(crtc);\n"
                "\t\tkfree(sde_crtc);\n"
                "\t\treturn ERR_PTR(rc);\n"
                "\t}\n",
                "\trc = _sde_crtc_init_events(sde_crtc);\n"
                "\tif (rc) {\n"
                "\t\tdrm_crtc_cleanup(crtc);\n"
                "\t\tkfree(sde_crtc->fps_info.time_buf);\n"
                "\t\tmutex_destroy(&sde_crtc->crtc_lock);\n"
                "\t\tkfree(sde_crtc);\n"
                "\t\treturn ERR_PTR(rc);\n"
                "\t}\n"
                "\n"
                "\t/* initialize output fence support */\n"
                "\tsde_crtc->output_fence = sde_fence_init(sde_crtc->name, crtc->base.id);\n"
                "\n"
                "\tif (IS_ERR(sde_crtc->output_fence)) {\n"
                "\t\trc = PTR_ERR(sde_crtc->output_fence);\n"
                "\t\tSDE_ERROR(\"failed to init fence, %d\\n\", rc);\n"
                "\t\t_sde_crtc_deinit_events(sde_crtc);\n"
                "\t\tdrm_crtc_cleanup(crtc);\n"
                "\t\tkfree(sde_crtc->fps_info.time_buf);\n"
                "\t\tmutex_destroy(&sde_crtc->crtc_lock);\n"
                "\t\tkfree(sde_crtc);\n"
                "\t\treturn ERR_PTR(rc);\n"
                "\t}\n",
            ),
            (
                "\tif (IS_ERR_OR_NULL(sde_crtc->sysfs_dev)) {\n"
                "\t\tSDE_ERROR(\"crtc:%d sysfs create failed rc:%ld\\n\", crtc->index,\n"
                "\t\t\tPTR_ERR(sde_crtc->sysfs_dev));\n"
                "\t\tif (!sde_crtc->sysfs_dev)\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\telse\n"
                "\t\t\trc = PTR_ERR(sde_crtc->sysfs_dev);\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tif (IS_ERR_OR_NULL(sde_crtc->sysfs_dev)) {\n"
                "\t\tSDE_ERROR(\"crtc:%d sysfs create failed rc:%ld\\n\", crtc->index,\n"
                "\t\t\tPTR_ERR(sde_crtc->sysfs_dev));\n"
                "\t\tif (!sde_crtc->sysfs_dev)\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\telse\n"
                "\t\t\trc = PTR_ERR(sde_crtc->sysfs_dev);\n"
                "\t\tsde_crtc->sysfs_dev = NULL;\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "\tcrtc = to_sde_crtc(crtc_drm);\n"
                "\tif (!crtc || !kms || !kms->dev) {\n",
                "\tif (!crtc_drm || !kms || !kms->dev) {\n"
                "\t\tDRM_ERROR(\"invalid crtc_drm %pK kms %pK dev %pK\\n\", crtc_drm,\n"
                "\t\t\tkms, ((kms) ? (kms->dev) : NULL));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tcrtc = to_sde_crtc(crtc_drm);\n"
                "\tif (!crtc) {\n",
            ),
        ],
    )

    # =========================================================================
    # 6. techpack/display/msm/sde/sde_encoder.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_encoder.c",
        "/* COS17_R8_W2A_SDE_ENCODER_FIX */",
        "sde_encoder.c double-free/UAF destroy, div-by-zero, OOB, NULL, and leak fixes",
        [
            (
                "static void sde_configure_qdss(struct sde_encoder_virt *sde_enc,\n"
                "\t\t\t\tstruct sde_hw_qdss *hw_qdss,\n"
                "\t\t\t\tstruct sde_encoder_phys *phys, bool enable)\n"
                "{\n"
                "\tif (sde_enc->qdss_status == enable)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_enc->qdss_status = enable;\n"
                "\n"
                "\tphys->hw_mdptop->ops.set_mdp_hw_events(phys->hw_mdptop,\n"
                "\t\t\t\t\t\tsde_enc->qdss_status);\n"
                "\thw_qdss->ops.enable_qdss_events(hw_qdss, sde_enc->qdss_status);\n"
                "}\n",
                "static void sde_configure_qdss(struct sde_encoder_virt *sde_enc,\n"
                "\t\t\t\tstruct sde_hw_qdss *hw_qdss,\n"
                "\t\t\t\tstruct sde_encoder_phys *phys, bool enable)\n"
                "{\n"
                "\tif (!sde_enc || !hw_qdss || !phys || !phys->hw_mdptop) /* COS17_R8_W2A_SDE_ENCODER_FIX */\n"
                "\t\treturn;\n"
                "\n"
                "\tif (sde_enc->qdss_status == enable)\n"
                "\t\treturn;\n"
                "\n"
                "\tsde_enc->qdss_status = enable;\n"
                "\n"
                "\tif (phys->hw_mdptop->ops.set_mdp_hw_events)\n"
                "\t\tphys->hw_mdptop->ops.set_mdp_hw_events(phys->hw_mdptop,\n"
                "\t\t\t\t\t\t\tsde_enc->qdss_status);\n"
                "\tif (hw_qdss->ops.enable_qdss_events)\n"
                "\t\thw_qdss->ops.enable_qdss_events(hw_qdss, sde_enc->qdss_status);\n"
                "}\n",
            ),
            (
                "void sde_encoder_helper_report_irq_timeout(struct sde_encoder_phys *phys_enc,\n"
                "\t\tenum sde_intr_idx intr_idx)\n"
                "{\n"
                "\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\tphys_enc->intf_idx - INTF_0,\n"
                "\t\t\tphys_enc->hw_pp->idx - PINGPONG_0,\n"
                "\t\t\tintr_idx);\n",
                "void sde_encoder_helper_report_irq_timeout(struct sde_encoder_phys *phys_enc,\n"
                "\t\tenum sde_intr_idx intr_idx)\n"
                "{\n"
                "\tif (!phys_enc)\n"
                "\t\treturn;\n"
                "\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\tphys_enc->intf_idx - INTF_0,\n"
                "\t\t\tphys_enc->hw_pp ? phys_enc->hw_pp->idx - PINGPONG_0 : -1,\n"
                "\t\t\tintr_idx);\n",
            ),
            (
                "\tSDE_EVT32_VERBOSE(DRMID(phys_enc->parent), intr_idx, irq->hw_idx,\n"
                "\t\tirq->irq_idx, phys_enc->hw_pp->idx - PINGPONG_0,\n"
                "\t\tatomic_read(wait_info->atomic_cnt), SDE_EVTLOG_FUNC_ENTRY);\n",
                "\tSDE_EVT32_VERBOSE(DRMID(phys_enc->parent), intr_idx, irq->hw_idx,\n"
                "\t\tirq->irq_idx, phys_enc->hw_pp ? phys_enc->hw_pp->idx - PINGPONG_0 : -1,\n"
                "\t\tatomic_read(wait_info->atomic_cnt), SDE_EVTLOG_FUNC_ENTRY);\n",
            ),
            (
                "\t\t\tSDE_EVT32(DRMID(phys_enc->parent), intr_idx,\n"
                "\t\t\t\tirq->hw_idx, irq->irq_idx,\n"
                "\t\t\t\tphys_enc->hw_pp->idx - PINGPONG_0,\n"
                "\t\t\t\tatomic_read(wait_info->atomic_cnt));\n"
                "\t\t\tSDE_DEBUG_PHYS(phys_enc,\n"
                "\t\t\t\t\t\"done but irq %d not triggered\\n\",\n"
                "\t\t\t\t\tirq->irq_idx);\n"
                "\t\t\tlocal_irq_save(flags);\n"
                "\t\t\tirq->cb.func(phys_enc, irq->irq_idx);\n"
                "\t\t\tlocal_irq_restore(flags);\n"
                "\t\t\tret = 0;\n"
                "\t\t} else {\n"
                "\t\t\tret = -ETIMEDOUT;\n"
                "\t\t\tSDE_EVT32(DRMID(phys_enc->parent), intr_idx,\n"
                "\t\t\t\tirq->hw_idx, irq->irq_idx,\n"
                "\t\t\t\tphys_enc->hw_pp->idx - PINGPONG_0,\n"
                "\t\t\t\tatomic_read(wait_info->atomic_cnt), irq_status,\n"
                "\t\t\t\tSDE_EVTLOG_ERROR);\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tret = 0;\n"
                "\t\tSDE_EVT32(DRMID(phys_enc->parent), intr_idx, irq->hw_idx,\n"
                "\t\t\tirq->irq_idx, phys_enc->hw_pp->idx - PINGPONG_0,\n"
                "\t\t\tatomic_read(wait_info->atomic_cnt));\n"
                "\t}\n"
                "\n"
                "\tSDE_EVT32_VERBOSE(DRMID(phys_enc->parent), intr_idx, irq->hw_idx,\n"
                "\t\tirq->irq_idx, ret, phys_enc->hw_pp->idx - PINGPONG_0,\n",
                "\t\t\tSDE_EVT32(DRMID(phys_enc->parent), intr_idx,\n"
                "\t\t\t\tirq->hw_idx, irq->irq_idx,\n"
                "\t\t\t\tphys_enc->hw_pp ? phys_enc->hw_pp->idx - PINGPONG_0 : -1,\n"
                "\t\t\t\tatomic_read(wait_info->atomic_cnt));\n"
                "\t\t\tSDE_DEBUG_PHYS(phys_enc,\n"
                "\t\t\t\t\t\"done but irq %d not triggered\\n\",\n"
                "\t\t\t\t\tirq->irq_idx);\n"
                "\t\t\tif (irq->cb.func) {\n"
                "\t\t\t\tlocal_irq_save(flags);\n"
                "\t\t\t\tirq->cb.func(phys_enc, irq->irq_idx);\n"
                "\t\t\t\tlocal_irq_restore(flags);\n"
                "\t\t\t}\n"
                "\t\t\tret = 0;\n"
                "\t\t} else {\n"
                "\t\t\tret = -ETIMEDOUT;\n"
                "\t\t\tSDE_EVT32(DRMID(phys_enc->parent), intr_idx,\n"
                "\t\t\t\tirq->hw_idx, irq->irq_idx,\n"
                "\t\t\t\tphys_enc->hw_pp ? phys_enc->hw_pp->idx - PINGPONG_0 : -1,\n"
                "\t\t\t\tatomic_read(wait_info->atomic_cnt), irq_status,\n"
                "\t\t\t\tSDE_EVTLOG_ERROR);\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tret = 0;\n"
                "\t\tSDE_EVT32(DRMID(phys_enc->parent), intr_idx, irq->hw_idx,\n"
                "\t\t\tirq->irq_idx, phys_enc->hw_pp ? phys_enc->hw_pp->idx - PINGPONG_0 : -1,\n"
                "\t\t\tatomic_read(wait_info->atomic_cnt));\n"
                "\t}\n"
                "\n"
                "\tSDE_EVT32_VERBOSE(DRMID(phys_enc->parent), intr_idx, irq->hw_idx,\n"
                "\t\tirq->irq_idx, ret, phys_enc->hw_pp ? phys_enc->hw_pp->idx - PINGPONG_0 : -1,\n",
            ),
            (
                "int sde_encoder_helper_unregister_irq(struct sde_encoder_phys *phys_enc,\n"
                "\t\tenum sde_intr_idx intr_idx)\n"
                "{\n"
                "\tstruct sde_encoder_irq *irq;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!phys_enc) {\n",
                "int sde_encoder_helper_unregister_irq(struct sde_encoder_phys *phys_enc,\n"
                "\t\tenum sde_intr_idx intr_idx)\n"
                "{\n"
                "\tstruct sde_encoder_irq *irq;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!phys_enc || intr_idx >= INTR_IDX_MAX) {\n",
            ),
            (
                "\tnum_encs = sde_enc->num_phys_encs;\n"
                "\n"
                "\tmutex_lock(&sde_enc->enc_lock);\n"
                "\tsde_rsc_client_destroy(sde_enc->rsc_client);\n"
                "\n"
                "\tfor (i = 0; i < num_encs; i++) {\n"
                "\t\tstruct sde_encoder_phys *phys;\n"
                "\n"
                "\t\tphys = sde_enc->phys_vid_encs[i];\n"
                "\t\tif (phys && phys->ops.destroy) {\n"
                "\t\t\tphys->ops.destroy(phys);\n"
                "\t\t\t--sde_enc->num_phys_encs;\n"
                "\t\t\tsde_enc->phys_vid_encs[i] = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tphys = sde_enc->phys_cmd_encs[i];\n"
                "\t\tif (phys && phys->ops.destroy) {\n"
                "\t\t\tphys->ops.destroy(phys);\n"
                "\t\t\t--sde_enc->num_phys_encs;\n"
                "\t\t\tsde_enc->phys_cmd_encs[i] = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tphys = sde_enc->phys_encs[i];\n"
                "\t\tif (phys && phys->ops.destroy) {\n"
                "\t\t\tphys->ops.destroy(phys);\n"
                "\t\t\t--sde_enc->num_phys_encs;\n"
                "\t\t\tsde_enc->phys_encs[i] = NULL;\n"
                "\t\t}\n"
                "\t}\n",
                "\tnum_encs = min_t(unsigned int, sde_enc->num_phys_encs,\n"
                "\t\t\tARRAY_SIZE(sde_enc->phys_encs));\n"
                "\n"
                "\tmutex_lock(&sde_enc->enc_lock);\n"
                "\tsde_rsc_client_destroy(sde_enc->rsc_client);\n"
                "\n"
                "\tfor (i = 0; i < num_encs; i++) {\n"
                "\t\tstruct sde_encoder_phys *phys;\n"
                "\t\tbool destroyed = false;\n"
                "\n"
                "\t\tphys = sde_enc->phys_vid_encs[i];\n"
                "\t\tif (phys) {\n"
                "\t\t\tif (sde_enc->phys_encs[i] == phys)\n"
                "\t\t\t\tsde_enc->phys_encs[i] = NULL;\n"
                "\t\t\tif (phys->ops.destroy) {\n"
                "\t\t\t\tphys->ops.destroy(phys);\n"
                "\t\t\t\tdestroyed = true;\n"
                "\t\t\t}\n"
                "\t\t\tsde_enc->phys_vid_encs[i] = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tphys = sde_enc->phys_cmd_encs[i];\n"
                "\t\tif (phys) {\n"
                "\t\t\tif (sde_enc->phys_encs[i] == phys)\n"
                "\t\t\t\tsde_enc->phys_encs[i] = NULL;\n"
                "\t\t\tif (phys->ops.destroy) {\n"
                "\t\t\t\tphys->ops.destroy(phys);\n"
                "\t\t\t\tdestroyed = true;\n"
                "\t\t\t}\n"
                "\t\t\tsde_enc->phys_cmd_encs[i] = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tphys = sde_enc->phys_encs[i];\n"
                "\t\tif (phys) {\n"
                "\t\t\tif (phys->ops.destroy) {\n"
                "\t\t\t\tphys->ops.destroy(phys);\n"
                "\t\t\t\tdestroyed = true;\n"
                "\t\t\t}\n"
                "\t\t\tsde_enc->phys_encs[i] = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (destroyed && sde_enc->num_phys_encs)\n"
                "\t\t\t--sde_enc->num_phys_encs;\n"
                "\t}\n",
            ),
            (
                "\tif (!phys_enc || !phys_enc->hw_pp) {\n"
                "\t\tSDE_ERROR(\"invalid args, encoder %d\\n\", !phys_enc);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tsde_enc = to_sde_encoder_virt(phys_enc->parent);\n"
                "\tintf_cfg = &sde_enc->cur_master->intf_cfg_v1;\n",
                "\tif (!phys_enc || !phys_enc->hw_pp || !phys_enc->parent) {\n"
                "\t\tSDE_ERROR(\"invalid args, encoder %d\\n\", !phys_enc);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tsde_enc = to_sde_encoder_virt(phys_enc->parent);\n"
                "\tif (!sde_enc->cur_master)\n"
                "\t\treturn;\n"
                "\tintf_cfg = &sde_enc->cur_master->intf_cfg_v1;\n",
            ),
            (
                "\tif (!phys_enc || !phys_enc->hw_mdptop || !phys_enc->parent) {\n"
                "\t\tSDE_ERROR(\"invalid arg(s), encoder %d\\n\", !phys_enc);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (!phys_enc || !phys_enc->hw_mdptop || !phys_enc->parent ||\n"
                "\t\t\t!phys_enc->hw_intf) {\n"
                "\t\tSDE_ERROR(\"invalid arg(s), encoder %d\\n\", !phys_enc);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\t\tif ((!crtc_state->mode_changed && !crtc_state->active_changed &&\n"
                "\t\t\tcrtc_state->connectors_changed && (conn_state->crtc ==\n"
                "\t\t\tconn_state->connector->state->crtc)) ||\n",
                "\t\tif ((!crtc_state->mode_changed && !crtc_state->active_changed &&\n"
                "\t\t\tcrtc_state->connectors_changed && conn_state->connector &&\n"
                "\t\t\tconn_state->connector->state && (conn_state->crtc ==\n"
                "\t\t\tconn_state->connector->state->crtc)) ||\n",
            ),
            (
                "\thas_modeset = sde_crtc_atomic_check_has_modeset(conn_state->state,\n"
                "\t\t\t\tconn_state->crtc);\n"
                "\tqsync_dirty = msm_property_is_dirty(&sde_conn->property_info,\n",
                "\thas_modeset = sde_crtc_atomic_check_has_modeset(conn_state->state,\n"
                "\t\t\t\tconn_state->crtc);\n"
                "\tif (!sde_conn)\n"
                "\t\treturn -EINVAL;\n"
                "\tqsync_dirty = msm_property_is_dirty(&sde_conn->property_info,\n",
            ),
            (
                "\tif (!sde_enc || !merged_conn_roi)\n"
                "\t\treturn;\n"
                "\n"
                "\tdrm_conn = sde_enc->phys_encs[0]->connector;\n",
                "\tif (!sde_enc || !merged_conn_roi || !sde_enc->phys_encs[0])\n"
                "\t\treturn;\n"
                "\n"
                "\tdrm_conn = sde_enc->phys_encs[0]->connector;\n",
            ),
            (
                "\tstruct drm_display_mode *adj_mode;\n"
                "\tstruct sde_rect roi;\n",
                "\tstruct drm_display_mode *adj_mode;\n"
                "\tstruct sde_rect roi = { 0 };\n",
            ),
            (
                "\tsde_enc = to_sde_encoder_virt(phys_enc->parent);\n"
                "\n"
                "\tif (!sde_enc) {\n",
                "\tif (!phys_enc || !phys_enc->parent) {\n"
                "\t\tSDE_ERROR(\"invalid phys_enc\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tsde_enc = to_sde_encoder_virt(phys_enc->parent);\n"
                "\n"
                "\tif (!sde_enc) {\n",
            ),
            (
                "\tif (hw_mdptop->ops.setup_vsync_source) {\n"
                "\t\tfor (i = 0; i < sde_enc->num_phys_encs; i++)\n"
                "\t\t\tvsync_cfg.ppnumber[i] = sde_enc->hw_pp[i]->idx;\n"
                "\n"
                "\t\tvsync_cfg.pp_count = sde_enc->num_phys_encs;\n",
                "\tif (hw_mdptop->ops.setup_vsync_source) {\n"
                "\t\tfor (i = 0; i < sde_enc->num_phys_encs; i++) {\n"
                "\t\t\tif (!sde_enc->hw_pp[i])\n"
                "\t\t\t\treturn;\n"
                "\t\t\tvsync_cfg.ppnumber[i] = sde_enc->hw_pp[i]->idx;\n"
                "\t\t}\n"
                "\n"
                "\t\tvsync_cfg.pp_count = sde_enc->num_phys_encs;\n",
            ),
            (
                "\tcrtc = sde_enc->crtc;\n"
                "\n"
                "\tif (wait_vblank_crtc_id)\n"
                "\t\twait_refcount =\n"
                "\t\t\tsde_rsc_client_get_vsync_refcount(sde_enc->rsc_client);\n"
                "\tSDE_EVT32_VERBOSE(DRMID(drm_enc), wait_vblank_crtc_id, wait_refcount,\n"
                "\t\t\tSDE_EVTLOG_FUNC_ENTRY);\n"
                "\n"
                "\tif (crtc->base.id != wait_vblank_crtc_id) {\n",
                "\tcrtc = sde_enc->crtc;\n"
                "\tif (!crtc)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (wait_vblank_crtc_id)\n"
                "\t\twait_refcount =\n"
                "\t\t\tsde_rsc_client_get_vsync_refcount(sde_enc->rsc_client);\n"
                "\tSDE_EVT32_VERBOSE(DRMID(drm_enc), wait_vblank_crtc_id, wait_refcount,\n"
                "\t\t\tSDE_EVTLOG_FUNC_ENTRY);\n"
                "\n"
                "\tif (crtc->base.id != wait_vblank_crtc_id) {\n",
            ),
            (
                "\tcrtc = sde_enc->crtc;\n"
                "\n"
                "\tif (!sde_enc->crtc) {\n"
                "\t\tSDE_ERROR(\"invalid crtc parameter\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tcrtc = sde_enc->crtc;\n"
                "\n"
                "\tif (!sde_enc->crtc || !sde_enc->crtc->state) {\n"
                "\t\tSDE_ERROR(\"invalid crtc parameter\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tpriv = drm_enc->dev->dev_private;\n"
                "\tdisp_thread = &priv->disp_thread[sde_enc->crtc->index];\n",
                "\tpriv = drm_enc->dev->dev_private;\n"
                "\tif (!sde_enc->crtc || sde_enc->crtc->index >= ARRAY_SIZE(priv->disp_thread))\n"
                "\t\treturn;\n"
                "\tdisp_thread = &priv->disp_thread[sde_enc->crtc->index];\n",
            ),
            (
                "\tstruct drm_crtc *crtc = drm_enc->crtc;\n"
                "\tstruct sde_crtc *sde_crtc = to_sde_crtc(crtc);\n"
                "\n"
                "\tpriv = drm_enc->dev->dev_private;\n",
                "\tstruct drm_crtc *crtc = drm_enc->crtc;\n"
                "\tstruct sde_crtc *sde_crtc;\n"
                "\n"
                "\tif (!crtc || !sde_enc->crtc)\n"
                "\t\treturn 0;\n"
                "\tsde_crtc = to_sde_crtc(crtc);\n"
                "\n"
                "\tpriv = drm_enc->dev->dev_private;\n",
            ),
            (
                "\tnum_lm = sde_enc->mode_info.topology.num_lm;\n"
                "\tnum_intf = sde_enc->mode_info.topology.num_intf;\n"
                "\tnum_pp_per_intf = num_lm / num_intf;\n"
                "\tif (!num_pp_per_intf)\n"
                "\t\tnum_pp_per_intf = 1;\n"
                "\n"
                "\t/* perform mode_set on phys_encs */\n"
                "\tfor (i = 0; i < sde_enc->num_phys_encs; i++) {\n"
                "\t\tstruct sde_encoder_phys *phys = sde_enc->phys_encs[i];\n"
                "\n"
                "\t\tif (phys) {\n"
                "\t\t\tif (!sde_enc->hw_pp[i * num_pp_per_intf] &&\n",
                "\tnum_lm = sde_enc->mode_info.topology.num_lm;\n"
                "\tnum_intf = sde_enc->mode_info.topology.num_intf;\n"
                "\tnum_pp_per_intf = num_intf ? (num_lm / num_intf) : 1;\n"
                "\tif (!num_pp_per_intf)\n"
                "\t\tnum_pp_per_intf = 1;\n"
                "\n"
                "\t/* perform mode_set on phys_encs */\n"
                "\tfor (i = 0; i < sde_enc->num_phys_encs; i++) {\n"
                "\t\tstruct sde_encoder_phys *phys = sde_enc->phys_encs[i];\n"
                "\n"
                "\t\tif (phys) {\n"
                "\t\t\tif (i * num_pp_per_intf >= ARRAY_SIZE(sde_enc->hw_pp)) {\n"
                "\t\t\t\tSDE_ERROR_ENC(sde_enc, \"hw_pp idx %d OOB\\n\",\n"
                "\t\t\t\t\t\ti * num_pp_per_intf);\n"
                "\t\t\t\treturn;\n"
                "\t\t\t}\n"
                "\t\t\tif (!sde_enc->hw_pp[i * num_pp_per_intf] &&\n",
            ),
            (
                "\t/* skip reg writes when return values are invalid or no data */\n"
                "\tif (ret && ret == -ENODATA)\n"
                "\t\treturn;\n"
                "\n"
                "\tnum_lm = sde_rm_topology_get_num_lm(&sde_kms->rm, topology);\n"
                "\tfor (i = 0; i < num_lm; i++) {\n"
                "\t\thw_pp = sde_enc->hw_pp[i];\n"
                "\t\tphys->hw_pp->ops.setup_dither(hw_pp,\n"
                "\t\t\t\tdither_cfg, len);\n"
                "\t}\n",
                "\t/* skip reg writes when return values are invalid or no data */\n"
                "\tif (ret)\n"
                "\t\treturn;\n"
                "\n"
                "\tnum_lm = sde_rm_topology_get_num_lm(&sde_kms->rm, topology);\n"
                "\tfor (i = 0; i < num_lm && i < ARRAY_SIZE(sde_enc->hw_pp); i++) {\n"
                "\t\thw_pp = sde_enc->hw_pp[i];\n"
                "\t\tif (!hw_pp)\n"
                "\t\t\tcontinue;\n"
                "\t\tphys->hw_pp->ops.setup_dither(hw_pp,\n"
                "\t\t\t\tdither_cfg, len);\n"
                "\t}\n",
            ),
            (
                "\tif (!drm_enc || !drm_enc->crtc) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tsde_enc = to_sde_encoder_virt(drm_enc);\n",
                "\tif (!drm_enc || !drm_enc->crtc || !drm_enc->crtc->state) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tsde_enc = to_sde_encoder_virt(drm_enc);\n",
            ),
            (
                "void sde_encoder_virt_reset(struct drm_encoder *drm_enc)\n"
                "{\n"
                "\tstruct sde_encoder_virt *sde_enc = to_sde_encoder_virt(drm_enc);\n"
                "\tstruct sde_kms *sde_kms = sde_encoder_get_kms(drm_enc);\n"
                "\tint i = 0;\n"
                "\n"
                "\tfor (i = 0; i < sde_enc->num_phys_encs; i++) {\n",
                "void sde_encoder_virt_reset(struct drm_encoder *drm_enc)\n"
                "{\n"
                "\tstruct sde_encoder_virt *sde_enc;\n"
                "\tstruct sde_kms *sde_kms;\n"
                "\tint i = 0;\n"
                "\n"
                "\tif (!drm_enc)\n"
                "\t\treturn;\n"
                "\tsde_enc = to_sde_encoder_virt(drm_enc);\n"
                "\tsde_kms = sde_encoder_get_kms(drm_enc);\n"
                "\tif (!sde_kms)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (i = 0; i < sde_enc->num_phys_encs; i++) {\n",
            ),
            (
                "void sde_encoder_helper_phys_disable(struct sde_encoder_phys *phys_enc,\n"
                "\t\tstruct sde_encoder_phys_wb *wb_enc)\n"
                "{\n"
                "\tstruct sde_encoder_virt *sde_enc;\n"
                "\tstruct sde_hw_ctl *ctl = phys_enc->hw_ctl;\n"
                "\tstruct sde_ctl_flush_cfg cfg;\n"
                "\n"
                "\tsde_encoder_helper_reset_mixers(phys_enc, NULL);\n"
                "\n"
                "\tif (wb_enc) {\n"
                "\t\tif (wb_enc->hw_wb->ops.bind_pingpong_blk) {\n"
                "\t\t\twb_enc->hw_wb->ops.bind_pingpong_blk(wb_enc->hw_wb,\n"
                "\t\t\t\t\tfalse, phys_enc->hw_pp->idx);\n"
                "\n"
                "\t\t\tif (ctl->ops.update_bitmask)\n"
                "\t\t\t\tctl->ops.update_bitmask(ctl, SDE_HW_FLUSH_WB,\n"
                "\t\t\t\t\t\twb_enc->hw_wb->idx, true);\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tif (phys_enc->hw_intf->ops.bind_pingpong_blk) {\n"
                "\t\t\tphys_enc->hw_intf->ops.bind_pingpong_blk(\n"
                "\t\t\t\t\tphys_enc->hw_intf, false,\n"
                "\t\t\t\t\tphys_enc->hw_pp->idx);\n"
                "\n"
                "\t\t\tif (ctl->ops.update_bitmask)\n"
                "\t\t\t\tctl->ops.update_bitmask(ctl, SDE_HW_FLUSH_INTF,\n"
                "\t\t\t\t\t\tphys_enc->hw_intf->idx, true);\n"
                "\t\t}\n"
                "\t}\n",
                "void sde_encoder_helper_phys_disable(struct sde_encoder_phys *phys_enc,\n"
                "\t\tstruct sde_encoder_phys_wb *wb_enc)\n"
                "{\n"
                "\tstruct sde_encoder_virt *sde_enc;\n"
                "\tstruct sde_hw_ctl *ctl;\n"
                "\tstruct sde_ctl_flush_cfg cfg = { 0 };\n"
                "\n"
                "\tif (!phys_enc || !phys_enc->hw_ctl || !phys_enc->parent)\n"
                "\t\treturn;\n"
                "\tctl = phys_enc->hw_ctl;\n"
                "\n"
                "\tsde_encoder_helper_reset_mixers(phys_enc, NULL);\n"
                "\n"
                "\tif (wb_enc) {\n"
                "\t\tif (wb_enc->hw_wb && wb_enc->hw_wb->ops.bind_pingpong_blk &&\n"
                "\t\t\t\tphys_enc->hw_pp) {\n"
                "\t\t\twb_enc->hw_wb->ops.bind_pingpong_blk(wb_enc->hw_wb,\n"
                "\t\t\t\t\tfalse, phys_enc->hw_pp->idx);\n"
                "\n"
                "\t\t\tif (ctl->ops.update_bitmask)\n"
                "\t\t\t\tctl->ops.update_bitmask(ctl, SDE_HW_FLUSH_WB,\n"
                "\t\t\t\t\t\twb_enc->hw_wb->idx, true);\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tif (phys_enc->hw_intf && phys_enc->hw_intf->ops.bind_pingpong_blk &&\n"
                "\t\t\t\tphys_enc->hw_pp) {\n"
                "\t\t\tphys_enc->hw_intf->ops.bind_pingpong_blk(\n"
                "\t\t\t\t\tphys_enc->hw_intf, false,\n"
                "\t\t\t\t\tphys_enc->hw_pp->idx);\n"
                "\n"
                "\t\t\tif (ctl->ops.update_bitmask)\n"
                "\t\t\t\tctl->ops.update_bitmask(ctl, SDE_HW_FLUSH_INTF,\n"
                "\t\t\t\t\t\tphys_enc->hw_intf->idx, true);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tctl->ops.get_pending_flush(ctl, &cfg);\n"
                "\tSDE_EVT32(DRMID(phys_enc->parent), cfg.pending_flush_mask);\n"
                "\tctl->ops.trigger_flush(ctl);\n"
                "\tctl->ops.trigger_start(ctl);\n"
                "\tctl->ops.clear_pending_flush(ctl);\n",
                "\tif (ctl->ops.get_pending_flush)\n"
                "\t\tctl->ops.get_pending_flush(ctl, &cfg);\n"
                "\tSDE_EVT32(DRMID(phys_enc->parent), cfg.pending_flush_mask);\n"
                "\tif (ctl->ops.trigger_flush)\n"
                "\t\tctl->ops.trigger_flush(ctl);\n"
                "\tif (ctl->ops.trigger_start)\n"
                "\t\tctl->ops.trigger_start(ctl);\n"
                "\tif (ctl->ops.clear_pending_flush)\n"
                "\t\tctl->ops.clear_pending_flush(ctl);\n",
            ),
            (
                "\tif (!sde_kms || !crtc || !sde_kms->hw_uidle) {\n",
                "\tif (!sde_kms || !sde_kms->catalog || !crtc || !sde_kms->hw_uidle) {\n",
            ),
            (
                "\tif (phy_enc->sde_kms &&\n"
                "\t\t\tphy_enc->sde_kms->catalog->uidle_cfg.debugfs_perf)\n",
                "\tif (phy_enc->sde_kms && phy_enc->sde_kms->catalog &&\n"
                "\t\t\tphy_enc->sde_kms->catalog->uidle_cfg.debugfs_perf)\n",
            ),
            (
                "static void sde_encoder_underrun_callback(struct drm_encoder *drm_enc,\n"
                "\t\tstruct sde_encoder_phys *phy_enc)\n"
                "{\n"
                "\tstruct sde_encoder_virt *sde_enc = to_sde_encoder_virt(drm_enc);\n"
                "\tif (!phy_enc)\n"
                "\t\treturn;\n",
                "static void sde_encoder_underrun_callback(struct drm_encoder *drm_enc,\n"
                "\t\tstruct sde_encoder_phys *phy_enc)\n"
                "{\n"
                "\tstruct sde_encoder_virt *sde_enc;\n"
                "\tif (!drm_enc || !phy_enc)\n"
                "\t\treturn;\n"
                "\tsde_enc = to_sde_encoder_virt(drm_enc);\n",
            ),
            (
                "\t\t/* One of the physical encoders has become idle */\n"
                "\t\tfor (i = 0; i < sde_enc->num_phys_encs; i++) {\n"
                "\t\t\tif (sde_enc->phys_encs[i] == ready_phys) {\n",
                "\t\t/* One of the physical encoders has become idle */\n"
                "\t\tfor (i = 0; i < sde_enc->num_phys_encs; i++) {\n"
                "\t\t\tif (ready_phys && sde_enc->phys_encs[i] == ready_phys) {\n",
            ),
            (
                "\t\tif (!sde_enc->cur_master ||\n"
                "\t\t\t!(sde_enc->disp_info.capabilities &\n"
                "\t\t\t\tMSM_DISPLAY_CAP_VID_MODE)) {\n",
                "\t\tif (!sde_enc->cur_master || !sde_enc->cur_master->connector ||\n"
                "\t\t\t!(sde_enc->disp_info.capabilities &\n"
                "\t\t\t\tMSM_DISPLAY_CAP_VID_MODE)) {\n",
            ),
            (
                "\tif (phys->hw_intf && phys->hw_intf->cap->type == INTF_DP &&\n"
                "\t\t\tctl->ops.update_bitmask) {\n"
                "\t\t/* perform peripheral flush on every frame update for dp dsc */\n"
                "\t\tif (phys->comp_type == MSM_DISPLAY_COMPRESSION_DSC &&\n"
                "\t\t\t\tphys->comp_ratio && c_conn->ops.update_pps) {\n",
                "\tif (phys->hw_intf && phys->hw_intf->cap &&\n"
                "\t\t\tphys->hw_intf->cap->type == INTF_DP &&\n"
                "\t\t\tctl->ops.update_bitmask) {\n"
                "\t\t/* perform peripheral flush on every frame update for dp dsc */\n"
                "\t\tif (phys->comp_type == MSM_DISPLAY_COMPRESSION_DSC &&\n"
                "\t\t\t\tphys->comp_ratio && c_conn && c_conn->ops.update_pps) {\n",
            ),
            (
                "\tif (phys->split_role == ENC_ROLE_SKIP) {\n"
                "\t\tSDE_DEBUG_ENC(sde_enc,\n"
                "\t\t\t\t\"skip start pp%d ctl%d\\n\",\n"
                "\t\t\t\tphys->hw_pp->idx - PINGPONG_0,\n"
                "\t\t\t\tctl->idx - CTL_0);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (phys->split_role == ENC_ROLE_SKIP) {\n"
                "\t\tSDE_DEBUG_ENC(sde_enc,\n"
                "\t\t\t\t\"skip start pp%d ctl%d\\n\",\n"
                "\t\t\t\tphys->hw_pp ? phys->hw_pp->idx - PINGPONG_0 : -1,\n"
                "\t\t\t\tctl ? ctl->idx - CTL_0 : -1);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tif (pending_flush.pending_flush_mask && sde_enc->cur_master) {\n"
                "\t\tctl = sde_enc->cur_master->hw_ctl;\n"
                "\t\tif (config_changed && ctl->ops.reg_dma_flush)\n",
                "\tif (pending_flush.pending_flush_mask && sde_enc->cur_master) {\n"
                "\t\tctl = sde_enc->cur_master->hw_ctl;\n"
                "\t\tif (config_changed && ctl && ctl->ops.reg_dma_flush)\n",
            ),
            (
                "\tis_right_only = !test_bit(0, affected_displays) &&\n"
                "\t\t\ttest_bit(1, affected_displays);\n"
                "\n"
                "\tif (is_right_only && !sde_enc->intfs_swapped) {\n",
                "\tis_right_only = !test_bit(0, affected_displays) &&\n"
                "\t\t\ttest_bit(1, affected_displays);\n"
                "\n"
                "\tif (!sde_enc->phys_encs[0] || !sde_enc->phys_encs[1])\n"
                "\t\treturn;\n"
                "\n"
                "\tif (is_right_only && !sde_enc->intfs_swapped) {\n",
            ),
            (
                "\tpriv = drm_enc->dev->dev_private;\n"
                "\tsde_enc = to_sde_encoder_virt(drm_enc);\n"
                "\n"
                "\tif (!sde_encoder_check_curr_mode(drm_enc, MSM_DISPLAY_CMD_MODE)) {\n"
                "\t\tSDE_DEBUG_ENC(sde_enc,\n"
                "\t\t\t\"should only early wake up command mode display\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!sde_enc->crtc || (sde_enc->crtc->index\n"
                "\t\t\t>= ARRAY_SIZE(priv->event_thread))) {\n",
                "\tif (!drm_enc || !drm_enc->dev || !drm_enc->dev->dev_private)\n"
                "\t\treturn;\n"
                "\n"
                "\tpriv = drm_enc->dev->dev_private;\n"
                "\tsde_enc = to_sde_encoder_virt(drm_enc);\n"
                "\n"
                "\tif (!sde_encoder_check_curr_mode(drm_enc, MSM_DISPLAY_CMD_MODE)) {\n"
                "\t\tSDE_DEBUG_ENC(sde_enc,\n"
                "\t\t\t\"should only early wake up command mode display\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!sde_enc->crtc || (sde_enc->crtc->index\n"
                "\t\t\t>= ARRAY_SIZE(priv->disp_thread))) {\n",
            ),
            (
                "static int _helper_flush_qsync(struct sde_encoder_phys *phys_enc)\n"
                "{\n"
                "\tstruct drm_encoder *drm_enc;\n"
                "\tstruct sde_rm_hw_iter rm_iter;\n"
                "\tbool lm_valid = false;\n"
                "\tbool intf_valid = false;\n"
                "\n"
                "\tif (!phys_enc || !phys_enc->parent) {\n",
                "static int _helper_flush_qsync(struct sde_encoder_phys *phys_enc)\n"
                "{\n"
                "\tstruct drm_encoder *drm_enc;\n"
                "\tstruct sde_rm_hw_iter rm_iter;\n"
                "\tbool lm_valid = false;\n"
                "\tbool intf_valid = false;\n"
                "\n"
                "\tif (!phys_enc || !phys_enc->parent || !phys_enc->sde_kms) {\n",
            ),
            (
                "\tif (sde_enc->cur_master && sde_enc->cur_master->connector\n"
                "\t\t\t&& is_cmd_mode)\n",
                "\tif (sde_enc->cur_master && sde_enc->cur_master->connector &&\n"
                "\t\t\tsde_enc->cur_master->connector->state && is_cmd_mode)\n",
            ),
            (
                "\tif (!phys_enc || !phys_enc->parent) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdrm_enc = phys_enc->parent;\n"
                "\tmemset(&mixer, 0, sizeof(mixer));\n"
                "\n"
                "\t/* reset associated CTL/LMs */\n"
                "\tif (phys_enc->hw_ctl->ops.clear_all_blendstages)\n",
                "\tif (!phys_enc || !phys_enc->parent || !phys_enc->sde_kms) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdrm_enc = phys_enc->parent;\n"
                "\tmemset(&mixer, 0, sizeof(mixer));\n"
                "\n"
                "\t/* reset associated CTL/LMs */\n"
                "\tif (phys_enc->hw_ctl && phys_enc->hw_ctl->ops.clear_all_blendstages)\n",
            ),
            (
                "\tif (vm_ops && vm_ops->vm_owns_hw && !vm_ops->vm_owns_hw(sde_kms)) {\n"
                "\t\tSDE_DEBUG(\"op not supported due to HW unavailablity\\n\");\n"
                "\t\trc = -EOPNOTSUPP;\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tif (vm_ops && vm_ops->vm_owns_hw && !vm_ops->vm_owns_hw(sde_kms)) {\n"
                "\t\tSDE_DEBUG(\"op not supported due to HW unavailablity\\n\");\n"
                "\t\tlen = -EOPNOTSUPP;\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "\tmutex_lock(&sde_enc->enc_lock);\n"
                "\tfor (i = 0; i < disp_info->num_of_h_tiles && !ret; i++) {\n",
                "\tif (disp_info->num_of_h_tiles > ARRAY_SIZE(disp_info->h_tile_instance)) {\n"
                "\t\tSDE_ERROR_ENC(sde_enc, \"invalid num_of_h_tiles %u\\n\",\n"
                "\t\t\t\tdisp_info->num_of_h_tiles);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&sde_enc->enc_lock);\n"
                "\tfor (i = 0; i < disp_info->num_of_h_tiles && !ret; i++) {\n",
            ),
            (
                "\t\t\tif (enc) {\n"
                "\t\t\t\tsde_enc->phys_encs[sde_enc->num_phys_encs] =\n"
                "\t\t\t\t\tenc;\n"
                "\t\t\t\t++sde_enc->num_phys_encs;\n"
                "\t\t\t} else\n"
                "\t\t\t\tSDE_ERROR_ENC(sde_enc,\n"
                "\t\t\t\t\t\t\"failed to add phys encs\\n\");\n",
                "\t\t\tif (enc && sde_enc->num_phys_encs < ARRAY_SIZE(sde_enc->phys_encs)) {\n"
                "\t\t\t\tsde_enc->phys_encs[sde_enc->num_phys_encs] =\n"
                "\t\t\t\t\tenc;\n"
                "\t\t\t\t++sde_enc->num_phys_encs;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tif (enc && enc->ops.destroy)\n"
                "\t\t\t\t\tenc->ops.destroy(enc);\n"
                "\t\t\t\tSDE_ERROR_ENC(sde_enc,\n"
                "\t\t\t\t\t\t\"failed to add phys encs\\n\");\n"
                "\t\t\t}\n",
            ),
            (
                "struct drm_encoder *sde_encoder_init_with_ops(\n"
                "\t\tstruct drm_device *dev,\n"
                "\t\tstruct msm_display_info *disp_info,\n"
                "\t\tconst struct sde_encoder_ops *ops)\n"
                "{\n"
                "\tstruct msm_drm_private *priv = dev->dev_private;\n"
                "\tstruct sde_kms *sde_kms = to_sde_kms(priv->kms);\n"
                "\tstruct drm_encoder *drm_enc = NULL;\n"
                "\tstruct sde_encoder_virt *sde_enc = NULL;\n"
                "\tint drm_enc_mode = DRM_MODE_ENCODER_NONE;\n"
                "\tchar name[SDE_NAME_SIZE];\n"
                "\tint ret = 0, i, intf_index = INTF_MAX;\n"
                "\tstruct sde_encoder_phys *phys = NULL;\n"
                "\n"
                "\tsde_enc = kzalloc(sizeof(*sde_enc), GFP_KERNEL);\n",
                "struct drm_encoder *sde_encoder_init_with_ops(\n"
                "\t\tstruct drm_device *dev,\n"
                "\t\tstruct msm_display_info *disp_info,\n"
                "\t\tconst struct sde_encoder_ops *ops)\n"
                "{\n"
                "\tstruct msm_drm_private *priv;\n"
                "\tstruct sde_kms *sde_kms;\n"
                "\tstruct drm_encoder *drm_enc = NULL;\n"
                "\tstruct sde_encoder_virt *sde_enc = NULL;\n"
                "\tint drm_enc_mode = DRM_MODE_ENCODER_NONE;\n"
                "\tchar name[SDE_NAME_SIZE];\n"
                "\tint ret = 0, i, intf_index = INTF_MAX;\n"
                "\tstruct sde_encoder_phys *phys = NULL;\n"
                "\n"
                "\tif (!dev || !dev->dev_private || !disp_info)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\tpriv = dev->dev_private;\n"
                "\tif (!priv->kms)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\tsde_kms = to_sde_kms(priv->kms);\n"
                "\n"
                "\tsde_enc = kzalloc(sizeof(*sde_enc), GFP_KERNEL);\n",
            ),
            (
                "fail:\n"
                "\tSDE_ERROR(\"failed to create encoder\\n\");\n"
                "\tif (drm_enc)\n"
                "\t\tsde_encoder_destroy(drm_enc);\n"
                "\n"
                "\treturn ERR_PTR(ret);\n",
                "fail:\n"
                "\tSDE_ERROR(\"failed to create encoder\\n\");\n"
                "\tif (drm_enc) {\n"
                "\t\tsde_encoder_destroy(drm_enc);\n"
                "\t} else if (sde_enc) {\n"
                "\t\tunsigned int n = min_t(unsigned int, sde_enc->num_phys_encs,\n"
                "\t\t\t\tARRAY_SIZE(sde_enc->phys_encs));\n"
                "\n"
                "\t\tfor (i = 0; i < n; i++) {\n"
                "\t\t\tif (sde_enc->phys_vid_encs[i]) {\n"
                "\t\t\t\tif (sde_enc->phys_encs[i] == sde_enc->phys_vid_encs[i])\n"
                "\t\t\t\t\tsde_enc->phys_encs[i] = NULL;\n"
                "\t\t\t\tif (sde_enc->phys_vid_encs[i]->ops.destroy)\n"
                "\t\t\t\t\tsde_enc->phys_vid_encs[i]->ops.destroy(sde_enc->phys_vid_encs[i]);\n"
                "\t\t\t}\n"
                "\t\t\tif (sde_enc->phys_cmd_encs[i]) {\n"
                "\t\t\t\tif (sde_enc->phys_encs[i] == sde_enc->phys_cmd_encs[i])\n"
                "\t\t\t\t\tsde_enc->phys_encs[i] = NULL;\n"
                "\t\t\t\tif (sde_enc->phys_cmd_encs[i]->ops.destroy)\n"
                "\t\t\t\t\tsde_enc->phys_cmd_encs[i]->ops.destroy(sde_enc->phys_cmd_encs[i]);\n"
                "\t\t\t}\n"
                "\t\t\tif (sde_enc->phys_encs[i] && sde_enc->phys_encs[i]->ops.destroy)\n"
                "\t\t\t\tsde_enc->phys_encs[i]->ops.destroy(sde_enc->phys_encs[i]);\n"
                "\t\t}\n"
                "\t\tmutex_destroy(&sde_enc->enc_lock);\n"
                "\t\tkfree(sde_enc);\n"
                "\t}\n"
                "\n"
                "\treturn ERR_PTR(ret);\n",
            ),
            (
                "\tfor (i = 0; i < sde_enc->num_phys_encs; i++) {\n"
                "\t\tstruct sde_encoder_phys *phys = sde_enc->phys_encs[i];\n"
                "\n"
                "\t\tswitch (event) {\n",
                "\tfor (i = 0; i < sde_enc->num_phys_encs; i++) {\n"
                "\t\tstruct sde_encoder_phys *phys = sde_enc->phys_encs[i];\n"
                "\n"
                "\t\tif (!phys)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tswitch (event) {\n",
            ),
            (
                "\tif (!drm_enc) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tsde_enc = to_sde_encoder_virt(drm_enc);\n"
                "\tinfo = &sde_enc->mode_info;\n"
                "\n"
                "\tframetime_ns = (1 * 1000000000) / info->frame_rate;\n",
                "\tif (!drm_enc || !l_bound || !u_bound) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tsde_enc = to_sde_encoder_virt(drm_enc);\n"
                "\tinfo = &sde_enc->mode_info;\n"
                "\tif (!info->frame_rate || !info->jitter_denom)\n"
                "\t\treturn;\n"
                "\n"
                "\tframetime_ns = (1 * 1000000000) / info->frame_rate;\n",
            ),
            (
                "\tfor (idx = 0; idx < sde_enc->num_phys_encs; idx++) {\n"
                "\t\tphys_enc = sde_enc->phys_encs[idx];\n"
                "\t\tphys_enc->hw_ctl = NULL;\n",
                "\tfor (idx = 0; idx < sde_enc->num_phys_encs; idx++) {\n"
                "\t\tphys_enc = sde_enc->phys_encs[idx];\n"
                "\t\tif (!phys_enc)\n"
                "\t\t\tcontinue;\n"
                "\t\tphys_enc->hw_ctl = NULL;\n",
            ),
            (
                "\tfor (i = 0; i < sde_enc->num_phys_encs; i++) {\n"
                "\t\tstruct sde_encoder_phys *phys = sde_enc->phys_encs[i];\n"
                "\n"
                "\t\tphys->hw_intf = NULL;\n",
                "\tfor (i = 0; i < sde_enc->num_phys_encs; i++) {\n"
                "\t\tstruct sde_encoder_phys *phys = sde_enc->phys_encs[i];\n"
                "\n"
                "\t\tif (!phys)\n"
                "\t\t\tcontinue;\n"
                "\t\tphys->hw_intf = NULL;\n",
            ),
            (
                "\tif (!sde_conn->ops.get_mode_info) {\n"
                "\t\tSDE_ERROR_ENC(sde_enc, \"conn: get_mode_info ops not found\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tret = sde_connector_get_mode_info(&sde_conn->base,\n",
                "\tif (!sde_conn->ops.get_mode_info || !encoder->crtc ||\n"
                "\t\t\t!encoder->crtc->state) {\n"
                "\t\tSDE_ERROR_ENC(sde_enc, \"conn: get_mode_info ops not found\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tret = sde_connector_get_mode_info(&sde_conn->base,\n",
            ),
            (
                "\t\tif (encoder->bridge->funcs) {\n"
                "\t\t\tSDE_DEBUG_ENC(sde_enc, \"calling mode_set\\n\");\n"
                "\t\t\tencoder->bridge->funcs->mode_set(encoder->bridge,\n",
                "\t\tif (encoder->bridge->funcs && encoder->bridge->funcs->mode_set) {\n"
                "\t\t\tSDE_DEBUG_ENC(sde_enc, \"calling mode_set\\n\");\n"
                "\t\t\tencoder->bridge->funcs->mode_set(encoder->bridge,\n",
            ),
        ],
    )

    # =========================================================================
    # 7. techpack/display/msm/sde/sde_encoder_dce.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_encoder_dce.c",
        "/* COS17_R8_W2A_SDE_ENCODER_DCE_FIX */",
        "sde_encoder_dce.c div-by-zero, bounds, and NULL deref fixes for DSC and VDC",
        [
            (
                "static int _dce_dsc_update_pic_dim(struct msm_display_dsc_info *dsc,\n"
                "\t\tint pic_width, int pic_height)\n"
                "{\n"
                "\tif (!dsc || !pic_width || !pic_height) {\n",
                "static int _dce_dsc_update_pic_dim(struct msm_display_dsc_info *dsc,\n"
                "\t\tint pic_width, int pic_height)\n"
                "{\n"
                "\tif (!dsc || !pic_width || !pic_height || /* COS17_R8_W2A_SDE_ENCODER_DCE_FIX */\n"
                "\t\t\t!dsc->config.slice_width || !dsc->config.slice_height) {\n",
            ),
            (
                "static int _dce_vdc_update_pic_dim(struct msm_display_vdc_info *vdc,\n"
                "\t\tint frame_width, int frame_height)\n"
                "{\n"
                "\tif (!vdc || !frame_width || !frame_height) {\n",
                "static int _dce_vdc_update_pic_dim(struct msm_display_vdc_info *vdc,\n"
                "\t\tint frame_width, int frame_height)\n"
                "{\n"
                "\tif (!vdc || !frame_width || !frame_height ||\n"
                "\t\t\t!vdc->slice_width || !vdc->slice_height) {\n",
            ),
            (
                "\tob_data_width = (rtl_num_components == 4) ?\n"
                "\t\t\tob_data_width_4comps : ob_data_width_3comps;\n"
                "\tobuf_latency = DIV_ROUND_UP((9 * ob_data_width + mux_word_size),\n",
                "\tob_data_width = (rtl_num_components == 4) ?\n"
                "\t\t\tob_data_width_4comps : ob_data_width_3comps;\n"
                "\tif (compress_bpp_group <= 0 || container_slice_width <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tobuf_latency = DIV_ROUND_UP((9 * ob_data_width + mux_word_size),\n",
            ),
            (
                "\thw_ctl = sde_enc->cur_master->hw_ctl;\n"
                "\n"
                "\t/*\n"
                "\t * in 3d_merge or half_panel partial update, dsc should be\n",
                "\tif (!sde_enc->cur_master || !sde_enc->cur_master->hw_ctl)\n"
                "\t\treturn -EINVAL;\n"
                "\thw_ctl = sde_enc->cur_master->hw_ctl;\n"
                "\n"
                "\t/*\n"
                "\t * in 3d_merge or half_panel partial update, dsc should be\n",
            ),
            (
                "\tif (mode_3d) {\n"
                "\t\tmemset(&cfg, 0, sizeof(cfg));\n"
                "\n"
                "\t\tcfg.merge_3d[cfg.merge_3d_count++] = hw_pp->merge_3d->idx;\n",
                "\tif (mode_3d && hw_pp->merge_3d) {\n"
                "\t\tmemset(&cfg, 0, sizeof(cfg));\n"
                "\n"
                "\t\tcfg.merge_3d[cfg.merge_3d_count++] = hw_pp->merge_3d->idx;\n",
            ),
            (
                "\t_dce_dsc_update_pic_dim(dsc, dsc_pic_width, roi->h);\n"
                "\n"
                "\tthis_frame_slices = roi->w / dsc->config.slice_width;\n"
                "\tintf_ip_w = this_frame_slices * dsc->config.slice_width;\n"
                "\tenc_ip_w = intf_ip_w;\n"
                "\n"
                "\tif (!dsc->half_panel_pu)\n"
                "\t\tintf_ip_w /= num_intf;\n",
                "\trc = _dce_dsc_update_pic_dim(dsc, dsc_pic_width, roi->h);\n"
                "\tif (rc)\n"
                "\t\treturn rc;\n"
                "\tif (num_dsc > MAX_CHANNELS_PER_ENC || (!dsc->half_panel_pu && !num_intf))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tthis_frame_slices = roi->w / dsc->config.slice_width;\n"
                "\tintf_ip_w = this_frame_slices * dsc->config.slice_width;\n"
                "\tenc_ip_w = intf_ip_w;\n"
                "\n"
                "\tif (!dsc->half_panel_pu)\n"
                "\t\tintf_ip_w /= num_intf;\n",
            ),
            (
                "static int _dce_dsc_setup(struct sde_encoder_virt *sde_enc,\n"
                "\t\tstruct sde_encoder_kickoff_params *params)\n"
                "{\n"
                "\tstruct drm_connector *drm_conn;\n"
                "\tenum sde_rm_topology_name topology;\n"
                "\n"
                "\tif (!sde_enc || !params || !sde_enc->phys_encs[0] ||\n"
                "\t\t\t!sde_enc->phys_encs[0]->connector)\n"
                "\t\treturn -EINVAL;\n",
                "static int _dce_dsc_setup(struct sde_encoder_virt *sde_enc,\n"
                "\t\tstruct sde_encoder_kickoff_params *params)\n"
                "{\n"
                "\tstruct drm_connector *drm_conn;\n"
                "\tenum sde_rm_topology_name topology;\n"
                "\n"
                "\tif (!sde_enc || !params || !sde_enc->cur_master ||\n"
                "\t\t\t!sde_enc->phys_encs[0] ||\n"
                "\t\t\t!sde_enc->phys_encs[0]->connector)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (!sde_enc || !params || !sde_enc->phys_encs[0] ||\n"
                "\t\t\t!sde_enc->phys_encs[0]->connector)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdrm_conn = sde_enc->phys_encs[0]->connector;\n"
                "\n"
                "\ttopology = sde_connector_get_topology_name(drm_conn);\n"
                "\tif (topology == SDE_RM_TOPOLOGY_NONE) {\n"
                "\t\tSDE_ERROR_DCE(sde_enc, \"topology not set yet\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tSDE_DEBUG_DCE(sde_enc, \"topology:%d\\n\", topology);\n"
                "\tSDE_EVT32(DRMID(&sde_enc->base), topology,\n",
                "\tif (!sde_enc || !params || !sde_enc->cur_master ||\n"
                "\t\t\t!sde_enc->cur_master->hw_ctl ||\n"
                "\t\t\t!sde_enc->phys_encs[0] ||\n"
                "\t\t\t!sde_enc->phys_encs[0]->connector)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdrm_conn = sde_enc->phys_encs[0]->connector;\n"
                "\n"
                "\ttopology = sde_connector_get_topology_name(drm_conn);\n"
                "\tif (topology == SDE_RM_TOPOLOGY_NONE) {\n"
                "\t\tSDE_ERROR_DCE(sde_enc, \"topology not set yet\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tSDE_DEBUG_DCE(sde_enc, \"topology:%d\\n\", topology);\n"
                "\tSDE_EVT32(DRMID(&sde_enc->base), topology,\n",
            ),
            (
                "\t_dce_vdc_update_pic_dim(vdc, roi->w, roi->h);\n"
                "\tmerge_3d = (mode_3d != BLEND_3D_NONE) ? true : false;\n",
                "\tret = _dce_vdc_update_pic_dim(vdc, roi->w, roi->h);\n"
                "\tif (ret || num_vdc > MAX_CHANNELS_PER_ENC)\n"
                "\t\treturn ret ? ret : -EINVAL;\n"
                "\tmerge_3d = (mode_3d != BLEND_3D_NONE) ? true : false;\n",
            ),
            (
                "\t\tif (!hw_vdc[i]) {\n"
                "\t\t\tSDE_ERROR_DCE(sde_enc, \"invalid params for VDC\\n\");\n",
                "\t\tif (!hw_vdc[i] || !hw_pp[i]) {\n"
                "\t\t\tSDE_ERROR_DCE(sde_enc, \"invalid params for VDC\\n\");\n",
            ),
            (
                "\t\tif (mode_3d) {\n"
                "\t\t\tmemset(&cfg, 0, sizeof(cfg));\n"
                "\n"
                "\t\t\tcfg.merge_3d[cfg.merge_3d_count++] =\n"
                "\t\t\t\thw_pp[i]->merge_3d->idx;\n",
                "\t\tif (mode_3d && hw_pp[i]->merge_3d) {\n"
                "\t\t\tmemset(&cfg, 0, sizeof(cfg));\n"
                "\n"
                "\t\t\tcfg.merge_3d[cfg.merge_3d_count++] =\n"
                "\t\t\t\thw_pp[i]->merge_3d->idx;\n",
            ),
        ],
    )

    # =========================================================================
    # 8. techpack/display/msm/sde/sde_encoder_phys_cmd.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_encoder_phys_cmd.c",
        "/* COS17_R8_W2A_SDE_ENC_PHYS_CMD_FIX */",
        "sde_encoder_phys_cmd.c NULL, div-by-zero, u32 underflow, bounds, and IS_ERR_OR_NULL fixes",
        [
            (
                "\t/* Retrieve previously allocated HW Resources. Shouldn't fail */\n"
                "\tsde_rm_init_hw_iter(&iter, phys_enc->parent->base.id, SDE_HW_BLK_CTL);\n",
                "\tif (!phys_enc->parent) /* COS17_R8_W2A_SDE_ENC_PHYS_CMD_FIX */\n"
                "\t\treturn;\n"
                "\n"
                "\t/* Retrieve previously allocated HW Resources. Shouldn't fail */\n"
                "\tsde_rm_init_hw_iter(&iter, phys_enc->parent->base.id, SDE_HW_BLK_CTL);\n",
            ),
            (
                "\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\tphys_enc->hw_pp->idx - PINGPONG_0,\n"
                "\t\t\tphys_enc->hw_intf->idx - INTF_0,\n"
                "\t\t\tatomic_read(&phys_enc->pending_kickoff_cnt),\n",
                "\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\tphys_enc->hw_pp ? phys_enc->hw_pp->idx - PINGPONG_0 : -1,\n"
                "\t\t\tphys_enc->hw_intf ? phys_enc->hw_intf->idx - INTF_0 : -1,\n"
                "\t\t\tatomic_read(&phys_enc->pending_kickoff_cnt),\n",
            ),
            (
                "\tSDE_EVT32(DRMID(phys_enc->parent), phys_enc->hw_pp->idx - PINGPONG_0,\n"
                "\t\t\tenable, atomic_read(&phys_enc->vblank_refcount));\n",
                "\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\tphys_enc->hw_pp ? phys_enc->hw_pp->idx - PINGPONG_0 : -1,\n"
                "\t\t\tenable, atomic_read(&phys_enc->vblank_refcount));\n",
            ),
            (
                "\t\tdefault_line_time_ns = default_time_ns / yres;\n"
                "\n"
                "\t\tthreshold_lines = extra_time_ns / default_line_time_ns;\n"
                "\n"
                "\t\t/* round down to nearest multiple of 4 to compensate for rounding in DDIC */\n"
                "\t\tthreshold_lines &= ~(4 - 1);\n"
                "\t\t/* additional compensation for latency */\n"
                "\t\tif (threshold_lines - 2 > DEFAULT_TEARCHECK_SYNC_THRESH_START)\n"
                "\t\t\tthreshold_lines -= 2;\n",
                "\t\tdefault_line_time_ns = default_time_ns / yres;\n"
                "\t\tif (!default_line_time_ns)\n"
                "\t\t\tgoto exit;\n"
                "\n"
                "\t\tthreshold_lines = extra_time_ns / default_line_time_ns;\n"
                "\n"
                "\t\t/* round down to nearest multiple of 4 to compensate for rounding in DDIC */\n"
                "\t\tthreshold_lines &= ~(4 - 1);\n"
                "\t\t/* additional compensation for latency */\n"
                "\t\tif (threshold_lines > DEFAULT_TEARCHECK_SYNC_THRESH_START + 2)\n"
                "\t\t\tthreshold_lines -= 2;\n",
            ),
            (
                "\tif (!phys_enc) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif ((phys_enc->intf_idx - INTF_0) >= INTF_MAX) {\n",
                "\tif (!phys_enc || !hw_res) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (phys_enc->intf_idx < INTF_0 || phys_enc->intf_idx >= INTF_MAX) {\n",
            ),
            (
                "\tif (!phys_enc || !phys_enc->hw_pp) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tSDE_DEBUG_CMDENC(cmd_enc, \"pp %d\\n\", phys_enc->hw_pp->idx - PINGPONG_0);\n"
                "\n"
                "\tphys_enc->frame_trigger_mode = params->frame_trigger_mode;\n",
                "\tif (!phys_enc || !phys_enc->hw_pp || !params) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tSDE_DEBUG_CMDENC(cmd_enc, \"pp %d\\n\", phys_enc->hw_pp->idx - PINGPONG_0);\n"
                "\n"
                "\tphys_enc->frame_trigger_mode = params->frame_trigger_mode;\n",
            ),
            (
                "\t\tif (phys_enc->has_intf_te &&\n"
                "\t\t\t\tphys_enc->hw_intf->ops.update_tearcheck)\n",
                "\t\tif (phys_enc->has_intf_te && phys_enc->hw_intf &&\n"
                "\t\t\t\tphys_enc->hw_intf->ops.update_tearcheck)\n",
            ),
            (
                "\t\t\t\tspin_lock_irqsave(phys_enc->enc_spinlock,\n"
                "\t\t\t\t\tlock_flags);\n"
                "\t\t\t\tphys_enc->parent_ops.handle_frame_done(\n"
                "\t\t\t\t phys_enc->parent, phys_enc,\n"
                "\t\t\t\t SDE_ENCODER_FRAME_EVENT_SIGNAL_RETIRE_FENCE);\n"
                "\t\t\t\tspin_unlock_irqrestore(phys_enc->enc_spinlock,\n"
                "\t\t\t\t\tlock_flags);\n",
                "\t\t\t\tspin_lock_irqsave(phys_enc->enc_spinlock,\n"
                "\t\t\t\t\tlock_flags);\n"
                "\t\t\t\tif (phys_enc->parent_ops.handle_frame_done)\n"
                "\t\t\t\t\tphys_enc->parent_ops.handle_frame_done(\n"
                "\t\t\t\t\t phys_enc->parent, phys_enc,\n"
                "\t\t\t\t\t SDE_ENCODER_FRAME_EVENT_SIGNAL_RETIRE_FENCE);\n"
                "\t\t\t\tspin_unlock_irqrestore(phys_enc->enc_spinlock,\n"
                "\t\t\t\t\tlock_flags);\n",
            ),
            (
                "\t\t\tspin_lock_irqsave(phys_enc->enc_spinlock, lock_flags);\n"
                "\t\t\tphys_enc->parent_ops.handle_frame_done(\n"
                "\t\t\t\tphys_enc->parent, phys_enc,\n"
                "\t\t\t\tSDE_ENCODER_FRAME_EVENT_SIGNAL_RETIRE_FENCE);\n"
                "\t\t\tspin_unlock_irqrestore(phys_enc->enc_spinlock,\n"
                "\t\t\t\tlock_flags);\n",
                "\t\t\tspin_lock_irqsave(phys_enc->enc_spinlock, lock_flags);\n"
                "\t\t\tif (phys_enc->parent_ops.handle_frame_done)\n"
                "\t\t\t\tphys_enc->parent_ops.handle_frame_done(\n"
                "\t\t\t\t\tphys_enc->parent, phys_enc,\n"
                "\t\t\t\t\tSDE_ENCODER_FRAME_EVENT_SIGNAL_RETIRE_FENCE);\n"
                "\t\t\tspin_unlock_irqrestore(phys_enc->enc_spinlock,\n"
                "\t\t\t\tlock_flags);\n",
            ),
            (
                "\tif (rc) {\n"
                "\t\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\tphys_enc->hw_pp->idx - PINGPONG_0,\n"
                "\t\t\tphys_enc->frame_trigger_mode,\n"
                "\t\t\tatomic_read(&phys_enc->pending_kickoff_cnt),\n"
                "\t\t\tphys_enc->enable_state,\n"
                "\t\t\tcmd_enc->wr_ptr_wait_success, scheduler_status, rc);\n"
                "\t\tSDE_ERROR(\"pp:%d failed wait_for_idle: %d\\n\",\n"
                "\t\t\t\tphys_enc->hw_pp->idx - PINGPONG_0, rc);\n",
                "\tif (rc) {\n"
                "\t\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\tphys_enc->hw_pp ? phys_enc->hw_pp->idx - PINGPONG_0 : -1,\n"
                "\t\t\tphys_enc->frame_trigger_mode,\n"
                "\t\t\tatomic_read(&phys_enc->pending_kickoff_cnt),\n"
                "\t\t\tphys_enc->enable_state,\n"
                "\t\t\tcmd_enc->wr_ptr_wait_success, scheduler_status, rc);\n"
                "\t\tSDE_ERROR(\"pp:%d failed wait_for_idle: %d\\n\",\n"
                "\t\t\t\tphys_enc->hw_pp ? phys_enc->hw_pp->idx - PINGPONG_0 : -1, rc);\n",
            ),
            (
                "\tif (!hw_mdp->ops.get_autorefresh_status ||\n"
                "\t\t\t!hw_intf->ops.check_and_reset_tearcheck) {\n",
                "\tif (!hw_mdp || !hw_intf || !hw_mdp->ops.get_autorefresh_status ||\n"
                "\t\t\t!hw_intf->ops.check_and_reset_tearcheck) {\n",
            ),
            (
                "\tSDE_DEBUG(\"intf %d\\n\", p->intf_idx - INTF_0);\n"
                "\n"
                "\tcmd_enc = kzalloc(sizeof(*cmd_enc), GFP_KERNEL);\n"
                "\tif (!cmd_enc) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tSDE_ERROR(\"failed to allocate\\n\");\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\tphys_enc = &cmd_enc->base;\n"
                "\n"
                "\thw_mdp = sde_rm_get_mdp(&p->sde_kms->rm);\n"
                "\tif (IS_ERR_OR_NULL(hw_mdp)) {\n"
                "\t\tret = PTR_ERR(hw_mdp);\n",
                "\tif (!p || !p->sde_kms) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tSDE_DEBUG(\"intf %d\\n\", p->intf_idx - INTF_0);\n"
                "\n"
                "\tcmd_enc = kzalloc(sizeof(*cmd_enc), GFP_KERNEL);\n"
                "\tif (!cmd_enc) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tSDE_ERROR(\"failed to allocate\\n\");\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\tphys_enc = &cmd_enc->base;\n"
                "\n"
                "\thw_mdp = sde_rm_get_mdp(&p->sde_kms->rm);\n"
                "\tif (IS_ERR_OR_NULL(hw_mdp)) {\n"
                "\t\tret = hw_mdp ? PTR_ERR(hw_mdp) : -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 9. techpack/display/msm/sde/sde_encoder_phys_vid.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_encoder_phys_vid.c",
        "/* COS17_R8_W2A_SDE_ENC_PHYS_VID_FIX */",
        "sde_encoder_phys_vid.c infinite poll loop, div-by-zero, bounds, NULL, and IS_ERR_OR_NULL fixes",
        [
            (
                "\tif ((phys_enc->hw_intf->cap->type != INTF_DP) &&\n"
                "\t\t\t((vid_enc->base.comp_type ==\n"
                "\t\t\tMSM_DISPLAY_COMPRESSION_DSC) ||\n"
                "\t\t\t(vid_enc->base.comp_type ==\n"
                "\t\t\tMSM_DISPLAY_COMPRESSION_VDC))) {\n",
                "\tif ((phys_enc->hw_intf->cap->type != INTF_DP) && /* COS17_R8_W2A_SDE_ENC_PHYS_VID_FIX */\n"
                "\t\t\tvid_enc->base.comp_ratio &&\n"
                "\t\t\t((vid_enc->base.comp_type ==\n"
                "\t\t\tMSM_DISPLAY_COMPRESSION_DSC) ||\n"
                "\t\t\t(vid_enc->base.comp_type ==\n"
                "\t\t\tMSM_DISPLAY_COMPRESSION_VDC))) {\n",
            ),
            (
                "\tif (phys_enc->hw_intf->ops.get_status)\n"
                "\t\tphys_enc->hw_intf->ops.get_status(phys_enc->hw_intf,\n"
                "\t\t\t&intf_status);\n"
                "\n"
                "\tSDE_EVT32_IRQ(DRMID(phys_enc->parent), phys_enc->hw_intf->idx - INTF_0,\n",
                "\tif (phys_enc->hw_intf && phys_enc->hw_intf->ops.get_status)\n"
                "\t\tphys_enc->hw_intf->ops.get_status(phys_enc->hw_intf,\n"
                "\t\t\t&intf_status);\n"
                "\n"
                "\tSDE_EVT32_IRQ(DRMID(phys_enc->parent),\n"
                "\t\t\tphys_enc->hw_intf ? phys_enc->hw_intf->idx - INTF_0 : -1,\n",
            ),
            (
                "\t/* Retrieve previously allocated HW Resources. Shouldn't fail */\n"
                "\tsde_rm_init_hw_iter(&iter, phys_enc->parent->base.id, SDE_HW_BLK_CTL);\n",
                "\tif (!phys_enc->parent)\n"
                "\t\treturn;\n"
                "\n"
                "\t/* Retrieve previously allocated HW Resources. Shouldn't fail */\n"
                "\tsde_rm_init_hw_iter(&iter, phys_enc->parent->base.id, SDE_HW_BLK_CTL);\n",
            ),
            (
                "\t\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\t\tphys_enc->hw_intf->idx - INTF_0,\n"
                "\t\t\t\tenable, refcount, SDE_EVTLOG_ERROR);\n",
                "\t\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\t\tphys_enc->hw_intf ? phys_enc->hw_intf->idx - INTF_0 : -1,\n"
                "\t\t\t\tenable, refcount, SDE_EVTLOG_ERROR);\n",
            ),
            (
                "\tif ((phys_enc->intf_idx - INTF_0) >= INTF_MAX) {\n"
                "\t\tSDE_ERROR(\"invalid intf idx:%d\\n\", phys_enc->intf_idx);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (phys_enc->intf_idx < INTF_0 || phys_enc->intf_idx >= INTF_MAX) {\n"
                "\t\tSDE_ERROR(\"invalid intf idx:%d\\n\", phys_enc->intf_idx);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tpoll_time_us = DIV_ROUND_UP(1000000, timing->vrefresh) / MAX_POLL_CNT;\n"
                "\tv_inactive = timing->v_front_porch + timing->v_back_porch + timing->vsync_pulse_width;\n"
                "\n"
                "\tdo {\n"
                "\t\tusleep_range(poll_time_us, poll_time_us + 5);\n"
                "\t\tline_cnt = phys_enc->hw_intf->ops.get_line_count(phys_enc->hw_intf);\n"
                "\t\ttrial++;\n"
                "\t} while ((trial < MAX_POLL_CNT) || (line_cnt < v_inactive));\n"
                "\n"
                "\treturn (trial >= MAX_POLL_CNT) ? -ETIMEDOUT : 0;\n",
                "\tif (!timing->vrefresh)\n"
                "\t\treturn -EINVAL;\n"
                "\tpoll_time_us = DIV_ROUND_UP(1000000, timing->vrefresh) / MAX_POLL_CNT;\n"
                "\tv_inactive = timing->v_front_porch + timing->v_back_porch + timing->vsync_pulse_width;\n"
                "\n"
                "\tdo {\n"
                "\t\tusleep_range(poll_time_us, poll_time_us + 5);\n"
                "\t\tline_cnt = phys_enc->hw_intf->ops.get_line_count(phys_enc->hw_intf);\n"
                "\t\ttrial++;\n"
                "\t} while ((trial < MAX_POLL_CNT) && (line_cnt < v_inactive));\n"
                "\n"
                "\treturn (line_cnt < v_inactive) ? -ETIMEDOUT : 0;\n",
            ),
            (
                "\tif (phys_enc->enable_state == SDE_ENC_ENABLING) {\n"
                "\t\tif (sde_encoder_phys_vid_is_master(phys_enc)) {\n"
                "\t\t\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\t\tphys_enc->hw_intf->idx - INTF_0);\n"
                "\t\t\tspin_lock_irqsave(phys_enc->enc_spinlock, lock_flags);\n"
                "\t\t\tphys_enc->hw_intf->ops.enable_timing(phys_enc->hw_intf,\n"
                "\t\t\t\t1);\n"
                "\t\t\tspin_unlock_irqrestore(phys_enc->enc_spinlock,\n"
                "\t\t\t\tlock_flags);\n",
                "\tif (phys_enc->enable_state == SDE_ENC_ENABLING) {\n"
                "\t\tif (sde_encoder_phys_vid_is_master(phys_enc) && phys_enc->hw_intf &&\n"
                "\t\t\t\tphys_enc->hw_intf->ops.enable_timing) {\n"
                "\t\t\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\t\tphys_enc->hw_intf->idx - INTF_0);\n"
                "\t\t\tspin_lock_irqsave(phys_enc->enc_spinlock, lock_flags);\n"
                "\t\t\tphys_enc->hw_intf->ops.enable_timing(phys_enc->hw_intf,\n"
                "\t\t\t\t1);\n"
                "\t\t\tspin_unlock_irqrestore(phys_enc->enc_spinlock,\n"
                "\t\t\t\tlock_flags);\n",
            ),
            (
                "\tif (avr_mode && vid_enc->base.hw_intf->ops.avr_trigger) {\n",
                "\tif (avr_mode && vid_enc->base.hw_intf &&\n"
                "\t\t\tvid_enc->base.hw_intf->ops.avr_trigger) {\n",
            ),
            (
                "\tSDE_EVT32(DRMID(phys_enc->parent), phys_enc->hw_intf->idx - INTF_0,\n"
                "\t\t\tenable, atomic_read(&phys_enc->vblank_refcount));\n",
                "\tSDE_EVT32(DRMID(phys_enc->parent),\n"
                "\t\t\tphys_enc->hw_intf ? phys_enc->hw_intf->idx - INTF_0 : -1,\n"
                "\t\t\tenable, atomic_read(&phys_enc->vblank_refcount));\n",
            ),
            (
                "\tvid_enc =  to_sde_encoder_phys_vid(phys_enc);\n"
                "\n"
                "\tif (!phys_enc->hw_intf || !phys_enc->hw_intf->ops.get_line_count) {\n"
                "\t\tSDE_ERROR_VIDENC(vid_enc, \"invalid vid_enc params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmode = phys_enc->cached_mode;\n"
                "\n"
                "\t/*\n"
                "\t * calculate clk_period as pico second to maintain good\n"
                "\t * accuracy with high pclk rate and this number is in 17 bit\n"
                "\t * range.\n"
                "\t */\n"
                "\tclk_period = DIV_ROUND_UP_ULL(1000000000, mode.clock);\n",
                "\tif (!phys_enc)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tvid_enc =  to_sde_encoder_phys_vid(phys_enc);\n"
                "\n"
                "\tif (!phys_enc->hw_intf || !phys_enc->hw_intf->ops.get_line_count) {\n"
                "\t\tSDE_ERROR_VIDENC(vid_enc, \"invalid vid_enc params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmode = phys_enc->cached_mode;\n"
                "\tif (!mode.clock) {\n"
                "\t\tSDE_ERROR_VIDENC(vid_enc, \"invalid mode clock\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * calculate clk_period as pico second to maintain good\n"
                "\t * accuracy with high pclk rate and this number is in 17 bit\n"
                "\t * range.\n"
                "\t */\n"
                "\tclk_period = DIV_ROUND_UP_ULL(1000000000, mode.clock);\n",
            ),
            (
                "\tif (!p) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tvid_enc = kzalloc(sizeof(*vid_enc), GFP_KERNEL);\n"
                "\tif (!vid_enc) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tphys_enc = &vid_enc->base;\n"
                "\n"
                "\thw_mdp = sde_rm_get_mdp(&p->sde_kms->rm);\n"
                "\tif (IS_ERR_OR_NULL(hw_mdp)) {\n"
                "\t\tret = PTR_ERR(hw_mdp);\n",
                "\tif (!p || !p->sde_kms) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tvid_enc = kzalloc(sizeof(*vid_enc), GFP_KERNEL);\n"
                "\tif (!vid_enc) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tphys_enc = &vid_enc->base;\n"
                "\n"
                "\thw_mdp = sde_rm_get_mdp(&p->sde_kms->rm);\n"
                "\tif (IS_ERR_OR_NULL(hw_mdp)) {\n"
                "\t\tret = hw_mdp ? PTR_ERR(hw_mdp) : -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 10. techpack/display/msm/sde/sde_encoder_phys_wb.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_encoder_phys_wb.c",
        "/* COS17_R8_W2A_SDE_ENC_PHYS_WB_FIX */",
        "sde_encoder_phys_wb.c NULL, CWB OOB, IRQ refcount, internal FB leak, and ERR_PTR(0) fixes",
        [
            (
                "\tif (!phys_enc || !phys_enc->sde_kms || !phys_enc->sde_kms->catalog ||\n"
                "\t\t\t!phys_enc->connector) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcstate = to_sde_crtc_state(wb_enc->crtc->state);\n",
                "\tif (!phys_enc || !phys_enc->sde_kms || !phys_enc->sde_kms->catalog ||\n"
                "\t\t\t!phys_enc->connector || !phys_enc->connector->state ||\n"
                "\t\t\t!wb_enc->crtc || !wb_enc->crtc->state ||\n"
                "\t\t\t!wb_enc->hw_wb) { /* COS17_R8_W2A_SDE_ENC_PHYS_WB_FIX */\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcstate = to_sde_crtc_state(wb_enc->crtc->state);\n",
            ),
            (
                "\tstruct sde_hw_ctl *hw_ctl = phys_enc->hw_ctl;\n"
                "\tstruct sde_crtc *crtc = to_sde_crtc(wb_enc->crtc);\n"
                "\tstruct sde_hw_pingpong *hw_pp = phys_enc->hw_pp;\n"
                "\tbool need_merge = (crtc->num_mixers > 1);\n"
                "\tint i = 0;\n"
                "\n"
                "\tif (!phys_enc->in_clone_mode) {\n",
                "\tstruct sde_hw_ctl *hw_ctl = phys_enc->hw_ctl;\n"
                "\tstruct sde_crtc *crtc;\n"
                "\tstruct sde_hw_pingpong *hw_pp = phys_enc->hw_pp;\n"
                "\tbool need_merge;\n"
                "\tint i = 0;\n"
                "\n"
                "\tif (!phys_enc->in_clone_mode || !wb_enc->crtc) {\n",
            ),
            (
                "\tif (!hw_pp || !hw_ctl || !hw_wb || hw_pp->idx >= PINGPONG_MAX) {\n"
                "\t\tSDE_ERROR(\"invalid hw resources - return\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\thw_ctl = crtc->mixers[0].hw_ctl;\n"
                "\tif (hw_ctl && hw_ctl->ops.setup_intf_cfg_v1 &&\n"
                "\t\t\ttest_bit(SDE_WB_CWB_CTRL, &hw_wb->caps->features)) {\n"
                "\t\tstruct sde_hw_intf_cfg_v1 intf_cfg = { 0, };\n"
                "\n"
                "\t\tfor (i = 0; i < crtc->num_mixers; i++)\n"
                "\t\t\tintf_cfg.cwb[intf_cfg.cwb_count++] =\n"
                "\t\t\t\t(enum sde_cwb)(hw_pp->idx + i);\n",
                "\tcrtc = to_sde_crtc(wb_enc->crtc);\n"
                "\tneed_merge = (crtc->num_mixers > 1);\n"
                "\n"
                "\tif (!hw_pp || !hw_ctl || !hw_wb || hw_pp->idx >= PINGPONG_MAX) {\n"
                "\t\tSDE_ERROR(\"invalid hw resources - return\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\thw_ctl = crtc->mixers[0].hw_ctl;\n"
                "\tif (hw_ctl && hw_ctl->ops.setup_intf_cfg_v1 &&\n"
                "\t\t\ttest_bit(SDE_WB_CWB_CTRL, &hw_wb->caps->features)) {\n"
                "\t\tstruct sde_hw_intf_cfg_v1 intf_cfg = { 0, };\n"
                "\n"
                "\t\tfor (i = 0; i < crtc->num_mixers &&\n"
                "\t\t\t\tintf_cfg.cwb_count < MAX_CWB_PER_CTL_V1; i++)\n"
                "\t\t\tintf_cfg.cwb[intf_cfg.cwb_count++] =\n"
                "\t\t\t\t(enum sde_cwb)(hw_pp->idx + i);\n",
            ),
            (
                "\tif (test_bit(SDE_CTL_ACTIVE_CFG, &ctl->caps->features) &&\n"
                "\t\t(phys_enc->hw_ctl &&\n"
                "\t\t phys_enc->hw_ctl->ops.setup_intf_cfg_v1)) {\n"
                "\t\tstruct sde_hw_intf_cfg_v1 *intf_cfg_v1 = &phys_enc->intf_cfg_v1;\n"
                "\t\tstruct sde_hw_pingpong *hw_pp = phys_enc->hw_pp;\n"
                "\t\tenum sde_3d_blend_mode mode_3d;\n"
                "\n"
                "\t\tmemset(intf_cfg_v1, 0, sizeof(struct sde_hw_intf_cfg_v1));\n"
                "\n"
                "\t\tmode_3d = sde_encoder_helper_get_3d_blend_mode(phys_enc);\n"
                "\t\tintf_cfg_v1->intf_count = SDE_NONE;\n"
                "\t\tintf_cfg_v1->wb_count = num_wb;\n"
                "\t\tintf_cfg_v1->wb[0] = hw_wb->idx;\n"
                "\t\tif (SDE_FORMAT_IS_YUV(format)) {\n"
                "\t\t\tintf_cfg_v1->cdm_count = num_wb;\n"
                "\t\t\tintf_cfg_v1->cdm[0] = hw_cdm->idx;\n"
                "\t\t}\n",
                "\tif (!hw_wb || !format)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (ctl && ctl->caps && ctl->ops.setup_intf_cfg_v1 &&\n"
                "\t\ttest_bit(SDE_CTL_ACTIVE_CFG, &ctl->caps->features)) {\n"
                "\t\tstruct sde_hw_intf_cfg_v1 *intf_cfg_v1 = &phys_enc->intf_cfg_v1;\n"
                "\t\tstruct sde_hw_pingpong *hw_pp = phys_enc->hw_pp;\n"
                "\t\tenum sde_3d_blend_mode mode_3d;\n"
                "\n"
                "\t\tmemset(intf_cfg_v1, 0, sizeof(struct sde_hw_intf_cfg_v1));\n"
                "\n"
                "\t\tmode_3d = sde_encoder_helper_get_3d_blend_mode(phys_enc);\n"
                "\t\tintf_cfg_v1->intf_count = SDE_NONE;\n"
                "\t\tintf_cfg_v1->wb_count = num_wb;\n"
                "\t\tintf_cfg_v1->wb[0] = hw_wb->idx;\n"
                "\t\tif (SDE_FORMAT_IS_YUV(format) && hw_cdm) {\n"
                "\t\t\tintf_cfg_v1->cdm_count = num_wb;\n"
                "\t\t\tintf_cfg_v1->cdm[0] = hw_cdm->idx;\n"
                "\t\t}\n",
            ),
            (
                "\twb_enc = to_sde_encoder_phys_wb(phys_enc);\n"
                "\tcrtc = to_sde_crtc(wb_enc->crtc);\n"
                "\tcrtc_state = to_sde_crtc_state(wb_enc->crtc->state);\n",
                "\twb_enc = to_sde_encoder_phys_wb(phys_enc);\n"
                "\tif (!wb_enc->crtc || !wb_enc->crtc->state)\n"
                "\t\treturn;\n"
                "\tcrtc = to_sde_crtc(wb_enc->crtc);\n"
                "\tcrtc_state = to_sde_crtc_state(wb_enc->crtc->state);\n",
            ),
            (
                "\thw_ctl = crtc->mixers[0].hw_ctl;\n"
                "\tif (!hw_ctl || !hw_wb || !hw_pp) {\n"
                "\t\tSDE_ERROR(\"[wb] HW resource not available for CWB\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\thw_ctl = crtc->mixers[0].hw_ctl;\n"
                "\tif (!hw_ctl || !hw_wb || !hw_pp || !crtc->mixers[0].hw_lm) {\n"
                "\t\tSDE_ERROR(\"[wb] HW resource not available for CWB\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\t} else {\n"
                "\t\tphys_enc->hw_mdptop->ops.set_cwb_ppb_cntl(phys_enc->hw_mdptop,\n"
                "\t\t\t\tneed_merge, dspp_out);\n"
                "\t}\n",
                "\t} else if (phys_enc->hw_mdptop && phys_enc->hw_mdptop->ops.set_cwb_ppb_cntl) {\n"
                "\t\tphys_enc->hw_mdptop->ops.set_cwb_ppb_cntl(phys_enc->hw_mdptop,\n"
                "\t\t\t\tneed_merge, dspp_out);\n"
                "\t}\n",
            ),
            (
                "\tstruct sde_encoder_phys_wb *wb_enc = to_sde_encoder_phys_wb(phys);\n"
                "\tint index = 0, refcount;\n"
                "\tint ret = 0, pp = 0;\n"
                "\n"
                "\tif (!wb_enc)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (wb_enc->bypass_irqreg)\n"
                "\t\treturn;\n"
                "\n"
                "\tpp = phys->hw_pp->idx - PINGPONG_0;\n"
                "\tif ((pp + CRTC_DUAL_MIXERS_ONLY) >= PINGPONG_MAX) {\n"
                "\t\tSDE_ERROR(\"invalid pingpong index for WB or CWB\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\trefcount = atomic_read(&phys->wbirq_refcount);\n"
                "\n"
                "\tif (enable && atomic_inc_return(&phys->wbirq_refcount) == 1) {\n"
                "\t\tsde_encoder_helper_register_irq(phys, INTR_IDX_WB_DONE);\n"
                "\t\tif (ret)\n"
                "\t\t\tatomic_dec_return(&phys->wbirq_refcount);\n"
                "\n"
                "\t\tfor (index = 0; index < CRTC_DUAL_MIXERS_ONLY; index++)\n"
                "\t\t\tif (cwb_irq_tbl[index + pp] != SDE_NONE)\n"
                "\t\t\t\tsde_encoder_helper_register_irq(phys,\n"
                "\t\t\t\t\tcwb_irq_tbl[index + pp]);\n"
                "\t} else if (!enable &&\n"
                "\t\t\tatomic_dec_return(&phys->wbirq_refcount) == 0) {\n"
                "\t\tsde_encoder_helper_unregister_irq(phys, INTR_IDX_WB_DONE);\n"
                "\t\tif (ret)\n"
                "\t\t\tatomic_inc_return(&phys->wbirq_refcount);\n"
                "\n"
                "\t\tfor (index = 0; index < CRTC_DUAL_MIXERS_ONLY; index++)\n"
                "\t\t\tif (cwb_irq_tbl[index + pp] != SDE_NONE)\n"
                "\t\t\t\tsde_encoder_helper_unregister_irq(phys,\n"
                "\t\t\t\t\tcwb_irq_tbl[index + pp]);\n"
                "\t}\n",
                "\tstruct sde_encoder_phys_wb *wb_enc;\n"
                "\tint index = 0;\n"
                "\tint ret = 0, pp = 0;\n"
                "\n"
                "\tif (!phys || !phys->hw_pp || phys->hw_pp->idx < PINGPONG_0)\n"
                "\t\treturn;\n"
                "\twb_enc = to_sde_encoder_phys_wb(phys);\n"
                "\tif (wb_enc->bypass_irqreg)\n"
                "\t\treturn;\n"
                "\n"
                "\tpp = phys->hw_pp->idx - PINGPONG_0;\n"
                "\tif ((pp + CRTC_DUAL_MIXERS_ONLY) >= PINGPONG_MAX) {\n"
                "\t\tSDE_ERROR(\"invalid pingpong index for WB or CWB\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (enable && atomic_inc_return(&phys->wbirq_refcount) == 1) {\n"
                "\t\tret = sde_encoder_helper_register_irq(phys, INTR_IDX_WB_DONE);\n"
                "\t\tif (ret) {\n"
                "\t\t\tatomic_dec_return(&phys->wbirq_refcount);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tfor (index = 0; index < CRTC_DUAL_MIXERS_ONLY; index++)\n"
                "\t\t\tif (cwb_irq_tbl[index + pp] != SDE_NONE)\n"
                "\t\t\t\tsde_encoder_helper_register_irq(phys,\n"
                "\t\t\t\t\tcwb_irq_tbl[index + pp]);\n"
                "\t} else if (!enable &&\n"
                "\t\t\tatomic_dec_if_positive(&phys->wbirq_refcount) == 0) {\n"
                "\t\tret = sde_encoder_helper_unregister_irq(phys, INTR_IDX_WB_DONE);\n"
                "\t\tif (ret) {\n"
                "\t\t\tatomic_inc_return(&phys->wbirq_refcount);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tfor (index = 0; index < CRTC_DUAL_MIXERS_ONLY; index++)\n"
                "\t\t\tif (cwb_irq_tbl[index + pp] != SDE_NONE)\n"
                "\t\t\t\tsde_encoder_helper_unregister_irq(phys,\n"
                "\t\t\t\t\tcwb_irq_tbl[index + pp]);\n"
                "\t}\n",
            ),
            (
                "\t/* allocate gem tracking object */\n"
                "\tinfo = drm_get_format_info(dev, &mode_cmd);\n"
                "\tnplanes = info->num_planes;\n"
                "\tif (nplanes >= SDE_MAX_PLANES) {\n"
                "\t\tSDE_ERROR(\"requested format has too many planes\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\twb_enc->bo_disable[0] = msm_gem_new(dev, size,\n"
                "\t\t\tMSM_BO_SCANOUT | MSM_BO_WC);\n"
                "\tif (IS_ERR_OR_NULL(wb_enc->bo_disable[0])) {\n"
                "\t\tret = PTR_ERR(wb_enc->bo_disable[0]);\n"
                "\t\twb_enc->bo_disable[0] = NULL;\n"
                "\n"
                "\t\tSDE_ERROR(\"failed to create bo, %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < nplanes; ++i) {\n"
                "\t\twb_enc->bo_disable[i] = wb_enc->bo_disable[0];\n"
                "\t\tmode_cmd.pitches[i] = width * info->cpp[i];\n"
                "\t}\n"
                "\n"
                "\tfb = msm_framebuffer_init(dev, &mode_cmd, wb_enc->bo_disable);\n"
                "\tif (IS_ERR_OR_NULL(fb)) {\n"
                "\t\tret = PTR_ERR(fb);\n"
                "\t\tdrm_gem_object_put(wb_enc->bo_disable[0]);\n"
                "\t\twb_enc->bo_disable[0] = NULL;\n"
                "\n"
                "\t\tSDE_ERROR(\"failed to init fb, %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\t/* prepare the backing buffer now so that it's available later */\n"
                "\tret = msm_framebuffer_prepare(fb, aspace);\n"
                "\tif (!ret)\n"
                "\t\twb_enc->fb_disable = fb;\n"
                "\treturn ret;\n",
                "\t/* allocate gem tracking object */\n"
                "\tinfo = drm_get_format_info(dev, &mode_cmd);\n"
                "\tif (!info) {\n"
                "\t\tSDE_ERROR(\"unsupported format info\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tnplanes = info->num_planes;\n"
                "\tif (nplanes >= SDE_MAX_PLANES) {\n"
                "\t\tSDE_ERROR(\"requested format has too many planes\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\twb_enc->bo_disable[0] = msm_gem_new(dev, size,\n"
                "\t\t\tMSM_BO_SCANOUT | MSM_BO_WC);\n"
                "\tif (IS_ERR_OR_NULL(wb_enc->bo_disable[0])) {\n"
                "\t\tret = wb_enc->bo_disable[0] ? PTR_ERR(wb_enc->bo_disable[0]) : -ENOMEM;\n"
                "\t\twb_enc->bo_disable[0] = NULL;\n"
                "\n"
                "\t\tSDE_ERROR(\"failed to create bo, %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < nplanes; ++i) {\n"
                "\t\twb_enc->bo_disable[i] = wb_enc->bo_disable[0];\n"
                "\t\tmode_cmd.pitches[i] = width * info->cpp[i];\n"
                "\t}\n"
                "\n"
                "\tfb = msm_framebuffer_init(dev, &mode_cmd, wb_enc->bo_disable);\n"
                "\tif (IS_ERR_OR_NULL(fb)) {\n"
                "\t\tret = fb ? PTR_ERR(fb) : -ENOMEM;\n"
                "\t\tdrm_gem_object_put_unlocked(wb_enc->bo_disable[0]);\n"
                "\t\tfor (i = 0; i < nplanes; ++i)\n"
                "\t\t\twb_enc->bo_disable[i] = NULL;\n"
                "\n"
                "\t\tSDE_ERROR(\"failed to init fb, %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\t/* prepare the backing buffer now so that it's available later */\n"
                "\tret = msm_framebuffer_prepare(fb, aspace);\n"
                "\tif (ret) {\n"
                "\t\tSDE_ERROR(\"failed to prepare fb, %d\\n\", ret);\n"
                "\t\tdrm_framebuffer_unregister_private(fb);\n"
                "\t\tdrm_framebuffer_remove(fb);\n"
                "\t\tfor (i = 0; i < nplanes; ++i)\n"
                "\t\t\twb_enc->bo_disable[i] = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\twb_enc->fb_disable = fb;\n"
                "\treturn 0;\n",
            ),
            (
                "\tif (wb_enc->fb_disable) {\n"
                "\t\tdrm_framebuffer_unregister_private(wb_enc->fb_disable);\n"
                "\t\tdrm_framebuffer_remove(wb_enc->fb_disable);\n"
                "\t\twb_enc->fb_disable = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (wb_enc->bo_disable[0]) {\n"
                "\t\tdrm_gem_object_put(wb_enc->bo_disable[0]);\n"
                "\t\twb_enc->bo_disable[0] = NULL;\n"
                "\t}\n",
                "\tif (wb_enc->fb_disable) {\n"
                "\t\tdrm_framebuffer_unregister_private(wb_enc->fb_disable);\n"
                "\t\tdrm_framebuffer_remove(wb_enc->fb_disable);\n"
                "\t\twb_enc->fb_disable = NULL;\n"
                "\t} else if (wb_enc->bo_disable[0]) {\n"
                "\t\tdrm_gem_object_put_unlocked(wb_enc->bo_disable[0]);\n"
                "\t}\n"
                "\tmemset(wb_enc->bo_disable, 0, sizeof(wb_enc->bo_disable));\n",
            ),
            (
                "\tif (!phys_enc->in_clone_mode || !wb_enc->crtc->state->active)\n"
                "\t\t_sde_encoder_phys_wb_wait_for_commit_done(phys_enc, true);\n",
                "\tif (!phys_enc->in_clone_mode || !wb_enc->crtc ||\n"
                "\t\t\t!wb_enc->crtc->state || !wb_enc->crtc->state->active)\n"
                "\t\t_sde_encoder_phys_wb_wait_for_commit_done(phys_enc, true);\n",
            ),
            (
                "\t\tif (wb_enc->crtc->state->active) {\n"
                "\t\t\tsde_encoder_phys_wb_irq_ctrl(phys_enc, true);\n",
                "\t\tif (wb_enc->crtc && wb_enc->crtc->state && wb_enc->crtc->state->active) {\n"
                "\t\t\tsde_encoder_phys_wb_irq_ctrl(phys_enc, true);\n",
            ),
            (
                "\tif (!phys_enc) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tfb = sde_wb_connector_state_get_output_fb(conn_state);\n"
                "\tif (fb) {\n"
                "\t\tfmt = sde_get_sde_format_ext(fb->format->format, fb->modifier);\n"
                "\t\tif (!fmt) {\n"
                "\t\t\tSDE_ERROR(\"unsupported output pixel format:%d\\n\",\n"
                "\t\t\t\t\tfb->format->format);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\thw_wb = wb_enc->hw_wb;\n"
                "\thw_res->wbs[hw_wb->idx - WB_0] = phys_enc->intf_mode;\n",
                "\tif (!phys_enc || !hw_res || !wb_enc->hw_wb) {\n"
                "\t\tSDE_ERROR(\"invalid encoder\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\thw_wb = wb_enc->hw_wb;\n"
                "\tif (hw_wb->idx < WB_0 || hw_wb->idx >= WB_MAX) {\n"
                "\t\tSDE_ERROR(\"invalid wb idx %d\\n\", hw_wb->idx);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tfb = sde_wb_connector_state_get_output_fb(conn_state);\n"
                "\tif (fb && fb->format) {\n"
                "\t\tfmt = sde_get_sde_format_ext(fb->format->format, fb->modifier);\n"
                "\t\tif (!fmt) {\n"
                "\t\t\tSDE_ERROR(\"unsupported output pixel format:%d\\n\",\n"
                "\t\t\t\t\tfb->format->format);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\thw_res->wbs[hw_wb->idx - WB_0] = phys_enc->intf_mode;\n",
            ),
            (
                "static void sde_encoder_phys_wb_destroy(struct sde_encoder_phys *phys_enc)\n"
                "{\n"
                "\tstruct sde_encoder_phys_wb *wb_enc = to_sde_encoder_phys_wb(phys_enc);\n"
                "\tstruct sde_hw_wb *hw_wb = wb_enc->hw_wb;\n"
                "\n"
                "\tSDE_DEBUG(\"[wb:%d]\\n\", hw_wb->idx - WB_0);\n"
                "\n"
                "\tif (!phys_enc)\n"
                "\t\treturn;\n",
                "static void sde_encoder_phys_wb_destroy(struct sde_encoder_phys *phys_enc)\n"
                "{\n"
                "\tstruct sde_encoder_phys_wb *wb_enc;\n"
                "\tstruct sde_hw_wb *hw_wb;\n"
                "\n"
                "\tif (!phys_enc)\n"
                "\t\treturn;\n"
                "\n"
                "\twb_enc = to_sde_encoder_phys_wb(phys_enc);\n"
                "\thw_wb = wb_enc->hw_wb;\n"
                "\n"
                "\tSDE_DEBUG(\"[wb:%d]\\n\", hw_wb ? hw_wb->idx - WB_0 : -1);\n",
            ),
            (
                "\tif (!p || !p->parent) {\n"
                "\t\tSDE_ERROR(\"invalid params\\n\");\n",
                "\tif (!p || !p->parent || !p->sde_kms) {\n"
                "\t\tSDE_ERROR(\"invalid params\\n\");\n",
            ),
            (
                "\thw_mdp = sde_rm_get_mdp(&p->sde_kms->rm);\n"
                "\tif (IS_ERR_OR_NULL(hw_mdp)) {\n"
                "\t\tret = PTR_ERR(hw_mdp);\n",
                "\thw_mdp = sde_rm_get_mdp(&p->sde_kms->rm);\n"
                "\tif (IS_ERR_OR_NULL(hw_mdp)) {\n"
                "\t\tret = hw_mdp ? PTR_ERR(hw_mdp) : -EINVAL;\n",
            ),
            (
                "\t/* create internal buffer for disable logic */\n"
                "\tif (_sde_encoder_phys_wb_init_internal_fb(wb_enc,\n"
                "\t\t\t\tDRM_FORMAT_RGB888, 2, 1, 6)) {\n"
                "\t\tSDE_ERROR(\"failed to init internal fb\\n\");\n"
                "\t\tgoto fail_wb_init;\n"
                "\t}\n",
                "\t/* create internal buffer for disable logic */\n"
                "\tret = _sde_encoder_phys_wb_init_internal_fb(wb_enc,\n"
                "\t\t\t\tDRM_FORMAT_RGB888, 2, 1, 6);\n"
                "\tif (ret) {\n"
                "\t\tSDE_ERROR(\"failed to init internal fb\\n\");\n"
                "\t\tgoto fail_wb_init;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 11. techpack/display/msm/sde/sde_fence.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_fence.c",
        "/* COS17_R8_W2A_SDE_FENCE_FIX */",
        "sde_fence.c uninitialized timeline_str stack read and NULL seq_file guards",
        [
            (
                "\tstruct dma_fence *fence = fnc;\n"
                "\tint rc;\n"
                "\tchar timeline_str[TIMELINE_VAL_LENGTH];\n",
                "\tstruct dma_fence *fence = fnc; /* COS17_R8_W2A_SDE_FENCE_FIX */\n"
                "\tint rc;\n"
                "\tchar timeline_str[TIMELINE_VAL_LENGTH] = \"\";\n",
            ),
            (
                "void sde_fence_list_dump(struct dma_fence *fence, struct seq_file **s)\n"
                "{\n"
                "\tchar timeline_str[TIMELINE_VAL_LENGTH];\n"
                "\n"
                "\tif (fence->ops->timeline_value_str)\n",
                "void sde_fence_list_dump(struct dma_fence *fence, struct seq_file **s)\n"
                "{\n"
                "\tchar timeline_str[TIMELINE_VAL_LENGTH] = \"\";\n"
                "\n"
                "\tif (!fence || !s || !*s)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (fence->ops->timeline_value_str)\n",
            ),
            (
                "\tstruct dma_fence *fence;\n"
                "\n"
                "\tif (!ctx || !drm_obj) {\n"
                "\t\tSDE_ERROR(\"invalid input params\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tstruct dma_fence *fence;\n"
                "\n"
                "\tif (!ctx || !drm_obj || !s || !*s) {\n"
                "\t\tSDE_ERROR(\"invalid input params\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 12. techpack/display/msm/sde/sde_formats.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_formats.c",
        "/* COS17_R8_W2A_SDE_FORMATS_FIX */",
        "sde_formats.c NULL check, unsigned return fix, and 64-bit BO total size accumulation",
        [
            (
                "bool sde_format_is_tp10_ubwc(const struct sde_format *fmt)\n"
                "{\n"
                "\tif (SDE_FORMAT_IS_YUV(fmt) && SDE_FORMAT_IS_DX(fmt) &&\n",
                "bool sde_format_is_tp10_ubwc(const struct sde_format *fmt)\n"
                "{\n"
                "\tif (!fmt) /* COS17_R8_W2A_SDE_FORMATS_FIX */\n"
                "\t\treturn false;\n"
                "\tif (SDE_FORMAT_IS_YUV(fmt) && SDE_FORMAT_IS_DX(fmt) &&\n",
            ),
            (
                "\tif (!pitches)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!pitches)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tstruct sde_hw_fmt_layout layout;\n"
                "\tuint32_t bos_total_size = 0;\n"
                "\tint ret, i;\n",
                "\tstruct sde_hw_fmt_layout layout;\n"
                "\tu64 bos_total_size = 0;\n"
                "\tint ret, i;\n",
            ),
            (
                "\tif (bos_total_size < layout.total_size) {\n"
                "\t\tDRM_ERROR(\"buffers total size too small %u expected %u\\n\",\n"
                "\t\t\t\tbos_total_size, layout.total_size);\n",
                "\tif (bos_total_size < layout.total_size) {\n"
                "\t\tDRM_ERROR(\"buffers total size too small %llu expected %u\\n\",\n"
                "\t\t\t\tbos_total_size, layout.total_size);\n",
            ),
        ],
    )

    # =========================================================================
    # 13. techpack/display/msm/sde/sde_hw_blk.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_blk.c",
        "/* COS17_R8_W2A_SDE_HW_BLK_FIX */",
        "sde_hw_blk.c avoid calling stop on start failure and fix atomic refcount put race",
        [
            (
                "error_start:\n"
                "\tsde_hw_blk_put(hw_blk);\n"
                "\treturn ERR_PTR(rc);\n",
                "error_start: /* COS17_R8_W2A_SDE_HW_BLK_FIX */\n"
                "\tatomic_dec(&hw_blk->refcount);\n"
                "\treturn ERR_PTR(rc);\n",
            ),
            (
                "void sde_hw_blk_put(struct sde_hw_blk *hw_blk)\n"
                "{\n"
                "\tif (!hw_blk) {\n"
                "\t\tpr_err(\"invalid parameters\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"hw_blk:%d.%d refcount:%d\\n\", hw_blk->type, hw_blk->id,\n"
                "\t\t\tatomic_read(&hw_blk->refcount));\n"
                "\n"
                "\tif (!atomic_read(&hw_blk->refcount)) {\n"
                "\t\tpr_err(\"hw_blk:%d.%d invalid put\\n\", hw_blk->type, hw_blk->id);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (atomic_dec_return(&hw_blk->refcount))\n"
                "\t\treturn;\n",
                "void sde_hw_blk_put(struct sde_hw_blk *hw_blk)\n"
                "{\n"
                "\tint ref;\n"
                "\n"
                "\tif (!hw_blk) {\n"
                "\t\tpr_err(\"invalid parameters\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"hw_blk:%d.%d refcount:%d\\n\", hw_blk->type, hw_blk->id,\n"
                "\t\t\tatomic_read(&hw_blk->refcount));\n"
                "\n"
                "\tref = atomic_dec_if_positive(&hw_blk->refcount);\n"
                "\tif (ref < 0) {\n"
                "\t\tpr_err(\"hw_blk:%d.%d invalid put\\n\", hw_blk->type, hw_blk->id);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (ref > 0)\n"
                "\t\treturn;\n",
            ),
        ],
    )

    # =========================================================================
    # 14. techpack/display/msm/sde/sde_hw_catalog.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_catalog.c",
        "/* COS17_R8_W2A_SDE_HW_CATALOG_FIX */",
        "sde_hw_catalog.c DT OOB, double-free, OF refcount leaks, uninit strcmp, and dsc sblk leak fixes",
        [
            (
                "\tif (len > MAX_SDE_HW_BLK) {\n"
                "\t\tSDE_ERROR(\n"
                "\t\t\t\"prop: %s tries out of bound access for u32 array read len: %d\\n\",\n",
                "\tif (len < 0 || len > MAX_SDE_HW_BLK) { /* COS17_R8_W2A_SDE_HW_CATALOG_FIX */\n"
                "\t\tSDE_ERROR(\n"
                "\t\t\t\"prop: %s tries out of bound access for u32 array read len: %d\\n\",\n",
            ),
            (
                "\t\tcase PROP_TYPE_BIT_OFFSET_ARRAY:\n"
                "\t\t\tof_get_property(np, sde_prop[i].prop_name, &val);\n"
                "\t\t\tprop_count[i] = val / (MAX_BIT_OFFSET * sizeof(u32));\n"
                "\t\t\tbreak;\n"
                "\t\tcase PROP_TYPE_NODE:\n"
                "\t\t\tsnp = of_get_child_by_name(np,\n"
                "\t\t\t\t\tsde_prop[i].prop_name);\n"
                "\t\t\tif (!snp)\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n",
                "\t\tcase PROP_TYPE_BIT_OFFSET_ARRAY:\n"
                "\t\t\tval = 0;\n"
                "\t\t\tif (of_get_property(np, sde_prop[i].prop_name, &val) && val > 0)\n"
                "\t\t\t\tprop_count[i] = val / (MAX_BIT_OFFSET * sizeof(u32));\n"
                "\t\t\telse\n"
                "\t\t\t\tprop_count[i] = 0;\n"
                "\t\t\tbreak;\n"
                "\t\tcase PROP_TYPE_NODE:\n"
                "\t\t\tsnp = of_get_child_by_name(np,\n"
                "\t\t\t\t\tsde_prop[i].prop_name);\n"
                "\t\t\tif (!snp)\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\telse\n"
                "\t\t\t\tof_node_put(snp);\n"
                "\t\t\tbreak;\n",
            ),
            (
                "\t\t\t} else {\n"
                "\t\t\t\tif (rc)\n"
                "\t\t\t\t\tprop_exists[i] = false;\n"
                "\t\t\t\t/* only for debug purpose */\n"
                "\t\t\t\tSDE_DEBUG(\n"
                "\t\t\t\t\t\"prop id:%d prop name:%s prop type:%d\",\n"
                "\t\t\t\t\ti, sde_prop[i].prop_name,\n"
                "\t\t\t\t\tsde_prop[i].type);\n"
                "\t\t\t\tfor (j = 0; j < prop_count[i]; j++)\n"
                "\t\t\t\t\tSDE_DEBUG(\" value[%d]:0x%x \", j,\n"
                "\t\t\t\t\t\tPROP_VALUE_ACCESS(prop_value, i,\n"
                "\t\t\t\t\t\t\t\tj));\n"
                "\t\t\t\tSDE_DEBUG(\"\\n\");\n"
                "\t\t\t}\n",
                "\t\t\t} else if (rc) {\n"
                "\t\t\t\tprop_exists[i] = false;\n"
                "\t\t\t\tprop_count[i] = 0;\n"
                "\t\t\t} else {\n"
                "\t\t\t\t/* only for debug purpose */\n"
                "\t\t\t\tSDE_DEBUG(\n"
                "\t\t\t\t\t\"prop id:%d prop name:%s prop type:%d\",\n"
                "\t\t\t\t\ti, sde_prop[i].prop_name,\n"
                "\t\t\t\t\tsde_prop[i].type);\n"
                "\t\t\t\tfor (j = 0; j < prop_count[i]; j++)\n"
                "\t\t\t\t\tSDE_DEBUG(\" value[%d]:0x%x \", j,\n"
                "\t\t\t\t\t\tPROP_VALUE_ACCESS(prop_value, i,\n"
                "\t\t\t\t\t\t\t\tj));\n"
                "\t\t\t\tSDE_DEBUG(\"\\n\");\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t\t} else {\n"
                "\t\t\t\tif (rc)\n"
                "\t\t\t\t\tprop_exists[i] = false;\n"
                "\t\t\t\tSDE_DEBUG(\n"
                "\t\t\t\t\t\"prop id:%d prop name:%s prop type:%d\",\n"
                "\t\t\t\t\ti, sde_prop[i].prop_name,\n"
                "\t\t\t\t\tsde_prop[i].type);\n"
                "\t\t\t\tfor (j = 0; j < prop_count[i]; j++)\n"
                "\t\t\t\t\tSDE_DEBUG(\n"
                "\t\t\t\t\t\"count[%d]: bit:0x%x off:0x%x\\n\", j,\n",
                "\t\t\t} else if (rc) {\n"
                "\t\t\t\tprop_exists[i] = false;\n"
                "\t\t\t\tprop_count[i] = 0;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tSDE_DEBUG(\n"
                "\t\t\t\t\t\"prop id:%d prop name:%s prop type:%d\",\n"
                "\t\t\t\t\ti, sde_prop[i].prop_name,\n"
                "\t\t\t\t\tsde_prop[i].type);\n"
                "\t\t\t\tfor (j = 0; j < prop_count[i]; j++)\n"
                "\t\t\t\t\tSDE_DEBUG(\n"
                "\t\t\t\t\t\"count[%d]: bit:0x%x off:0x%x\\n\", j,\n",
            ),
            (
                "\tint vig_count = 0;\n"
                "\tconst char *type;\n"
                "\n"
                "\tsnp = of_get_child_by_name(np, sspp_prop[SSPP_VIG_BLOCKS].prop_name);\n"
                "\tif (!snp)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tprops = sde_get_dt_props(snp, VIG_PROP_MAX, vig_prop,\n"
                "\t\t\tARRAY_SIZE(vig_prop), NULL);\n"
                "\tif (IS_ERR(props))\n"
                "\t\treturn PTR_ERR(props);\n"
                "\n"
                "\tfor (i = 0; i < sde_cfg->sspp_count; ++i) {\n"
                "\t\tstruct sde_sspp_cfg *sspp = sde_cfg->sspp + i;\n"
                "\t\tstruct sde_sspp_sub_blks *sblk = sspp->sblk;\n"
                "\n"
                "\t\tof_property_read_string_index(np,\n"
                "\t\t\t\tsspp_prop[SSPP_TYPE].prop_name, i, &type);\n"
                "\t\tif (strcmp(type, \"vig\"))\n"
                "\t\t\tcontinue;\n",
                "\tint vig_count = 0;\n"
                "\tconst char *type = NULL;\n"
                "\n"
                "\tsnp = of_get_child_by_name(np, sspp_prop[SSPP_VIG_BLOCKS].prop_name);\n"
                "\tif (!snp)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tprops = sde_get_dt_props(snp, VIG_PROP_MAX, vig_prop,\n"
                "\t\t\tARRAY_SIZE(vig_prop), NULL);\n"
                "\tof_node_put(snp);\n"
                "\tif (IS_ERR(props))\n"
                "\t\treturn PTR_ERR(props);\n"
                "\n"
                "\tfor (i = 0; i < sde_cfg->sspp_count; ++i) {\n"
                "\t\tstruct sde_sspp_cfg *sspp = sde_cfg->sspp + i;\n"
                "\t\tstruct sde_sspp_sub_blks *sblk = sspp->sblk;\n"
                "\n"
                "\t\ttype = NULL;\n"
                "\t\tif (of_property_read_string_index(np,\n"
                "\t\t\t\tsspp_prop[SSPP_TYPE].prop_name, i, &type) ||\n"
                "\t\t\t\t!type || strcmp(type, \"vig\"))\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "\tint rgb_count = 0;\n"
                "\tconst char *type;\n"
                "\n"
                "\tsnp = of_get_child_by_name(np, sspp_prop[SSPP_RGB_BLOCKS].prop_name);\n"
                "\tif (!snp)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tprops = sde_get_dt_props(snp, RGB_PROP_MAX, rgb_prop,\n"
                "\t\t\tARRAY_SIZE(rgb_prop), NULL);\n"
                "\tif (IS_ERR(props))\n"
                "\t\treturn PTR_ERR(props);\n"
                "\n"
                "\tfor (i = 0; i < sde_cfg->sspp_count; ++i) {\n"
                "\t\tstruct sde_sspp_cfg *sspp = sde_cfg->sspp + i;\n"
                "\t\tstruct sde_sspp_sub_blks *sblk = sspp->sblk;\n"
                "\n"
                "\t\tof_property_read_string_index(np,\n"
                "\t\t\t\tsspp_prop[SSPP_TYPE].prop_name, i, &type);\n"
                "\t\tif (strcmp(type, \"rgb\"))\n"
                "\t\t\tcontinue;\n",
                "\tint rgb_count = 0;\n"
                "\tconst char *type = NULL;\n"
                "\n"
                "\tsnp = of_get_child_by_name(np, sspp_prop[SSPP_RGB_BLOCKS].prop_name);\n"
                "\tif (!snp)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tprops = sde_get_dt_props(snp, RGB_PROP_MAX, rgb_prop,\n"
                "\t\t\tARRAY_SIZE(rgb_prop), NULL);\n"
                "\tof_node_put(snp);\n"
                "\tif (IS_ERR(props))\n"
                "\t\treturn PTR_ERR(props);\n"
                "\n"
                "\tfor (i = 0; i < sde_cfg->sspp_count; ++i) {\n"
                "\t\tstruct sde_sspp_cfg *sspp = sde_cfg->sspp + i;\n"
                "\t\tstruct sde_sspp_sub_blks *sblk = sspp->sblk;\n"
                "\n"
                "\t\ttype = NULL;\n"
                "\t\tif (of_property_read_string_index(np,\n"
                "\t\t\t\tsspp_prop[SSPP_TYPE].prop_name, i, &type) ||\n"
                "\t\t\t\t!type || strcmp(type, \"rgb\"))\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "\tstruct device_node *snp = NULL;\n"
                "\tconst char *type;\n"
                "\n"
                "\tsnp = of_get_child_by_name(np, sspp_prop[SSPP_DMA_BLOCKS].prop_name);\n"
                "\tif (snp) {\n"
                "\t\tdgm_count = of_get_child_count(snp);\n"
                "\t\tif (dgm_count > 0) {\n"
                "\t\t\tstruct device_node *dgm_snp;\n"
                "\n"
                "\t\t\tif (dgm_count > SSPP_SUBBLK_COUNT_MAX)\n"
                "\t\t\t\tdgm_count = SSPP_SUBBLK_COUNT_MAX;\n"
                "\n"
                "\t\t\tfor_each_child_of_node(snp, dgm_snp) {\n"
                "\t\t\t\tif (i >= SSPP_SUBBLK_COUNT_MAX)\n"
                "\t\t\t\t\tbreak;\n"
                "\n"
                "\t\t\t\tprops[i] = sde_get_dt_props(dgm_snp,\n"
                "\t\t\t\t\t\tDMA_PROP_MAX, dma_prop,\n"
                "\t\t\t\t\t\tARRAY_SIZE(dma_prop), NULL);\n"
                "\t\t\t\tif (IS_ERR(props[i])) {\n"
                "\t\t\t\t\trc = PTR_ERR(props[i]);\n"
                "\t\t\t\t\tprops[i] = NULL;\n"
                "\t\t\t\t\tgoto end;\n"
                "\t\t\t\t}\n"
                "\n"
                "\t\t\t\ti++;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < sde_cfg->sspp_count; ++i) {\n"
                "\t\tstruct sde_sspp_cfg *sspp = sde_cfg->sspp + i;\n"
                "\t\tstruct sde_sspp_sub_blks *sblk = sspp->sblk;\n"
                "\n"
                "\t\tof_property_read_string_index(np,\n"
                "\t\t\t\tsspp_prop[SSPP_TYPE].prop_name, i, &type);\n"
                "\t\tif (strcmp(type, \"dma\"))\n"
                "\t\t\tcontinue;\n",
                "\tstruct device_node *snp = NULL;\n"
                "\tconst char *type = NULL;\n"
                "\n"
                "\tsnp = of_get_child_by_name(np, sspp_prop[SSPP_DMA_BLOCKS].prop_name);\n"
                "\tif (snp) {\n"
                "\t\tdgm_count = of_get_child_count(snp);\n"
                "\t\tif (dgm_count > 0) {\n"
                "\t\t\tstruct device_node *dgm_snp;\n"
                "\n"
                "\t\t\tif (dgm_count > SSPP_SUBBLK_COUNT_MAX)\n"
                "\t\t\t\tdgm_count = SSPP_SUBBLK_COUNT_MAX;\n"
                "\n"
                "\t\t\tfor_each_child_of_node(snp, dgm_snp) {\n"
                "\t\t\t\tif (i >= SSPP_SUBBLK_COUNT_MAX) {\n"
                "\t\t\t\t\tof_node_put(dgm_snp);\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\n"
                "\t\t\t\tprops[i] = sde_get_dt_props(dgm_snp,\n"
                "\t\t\t\t\t\tDMA_PROP_MAX, dma_prop,\n"
                "\t\t\t\t\t\tARRAY_SIZE(dma_prop), NULL);\n"
                "\t\t\t\tif (IS_ERR(props[i])) {\n"
                "\t\t\t\t\trc = PTR_ERR(props[i]);\n"
                "\t\t\t\t\tprops[i] = NULL;\n"
                "\t\t\t\t\tof_node_put(dgm_snp);\n"
                "\t\t\t\t\tgoto end;\n"
                "\t\t\t\t}\n"
                "\n"
                "\t\t\t\ti++;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < sde_cfg->sspp_count; ++i) {\n"
                "\t\tstruct sde_sspp_cfg *sspp = sde_cfg->sspp + i;\n"
                "\t\tstruct sde_sspp_sub_blks *sblk = sspp->sblk;\n"
                "\n"
                "\t\ttype = NULL;\n"
                "\t\tif (of_property_read_string_index(np,\n"
                "\t\t\t\tsspp_prop[SSPP_TYPE].prop_name, i, &type) ||\n"
                "\t\t\t\t!type || strcmp(type, \"dma\"))\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "end:\n"
                "\tfor (i = 0; i < dgm_count; i++)\n"
                "\t\tsde_put_dt_props(props[i]);\n"
                "\n"
                "\treturn rc;\n",
                "end:\n"
                "\tof_node_put(snp);\n"
                "\tfor (i = 0; i < dgm_count; i++)\n"
                "\t\tsde_put_dt_props(props[i]);\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\t\tof_property_read_string_index(np,\n"
                "\t\t\t\tsspp_prop[SSPP_TYPE].prop_name, i, &type);\n"
                "\t\tif (!strcmp(type, \"cursor\")) {\n",
                "\t\ttype = NULL;\n"
                "\t\tif (!of_property_read_string_index(np,\n"
                "\t\t\t\tsspp_prop[SSPP_TYPE].prop_name, i, &type) &&\n"
                "\t\t\t\ttype && !strcmp(type, \"cursor\")) {\n",
            ),
            (
                "void sde_hw_ctl_set_preference(struct sde_mdss_cfg *sde_cfg,\n"
                "\t\t\tuint32_t disp_type)\n"
                "{\n"
                "\tu32 i;\n"
                "\n"
                "\tif (!IS_SDE_CTL_REV_100(sde_cfg->ctl_rev))\n",
                "void sde_hw_ctl_set_preference(struct sde_mdss_cfg *sde_cfg,\n"
                "\t\t\tuint32_t disp_type)\n"
                "{\n"
                "\tu32 i;\n"
                "\n"
                "\tif (!sde_cfg || !IS_SDE_CTL_REV_100(sde_cfg->ctl_rev))\n",
            ),
            (
                "u32 sde_hw_mixer_set_preference(struct sde_mdss_cfg *sde_cfg, u32 num_lm,\n"
                "\t\tuint32_t disp_type)\n"
                "{\n"
                "\tu32 i, cnt = 0, sec_cnt = 0, lm_mask = 0;\n"
                "\n"
                "\tif (disp_type == SDE_CONNECTOR_PRIMARY) {\n",
                "u32 sde_hw_mixer_set_preference(struct sde_mdss_cfg *sde_cfg, u32 num_lm,\n"
                "\t\tuint32_t disp_type)\n"
                "{\n"
                "\tu32 i, cnt = 0, sec_cnt = 0, lm_mask = 0;\n"
                "\n"
                "\tif (!sde_cfg)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (disp_type == SDE_CONNECTOR_PRIMARY) {\n",
            ),
            (
                "\t\t\tif (cnt == num_lm && sec_cnt > 1 &&\n"
                "\t\t\t\t\t!test_bit(sde_cfg->mixer[i+1].id,\n"
                "\t\t\t\t\t&sde_cfg->mixer[i].lm_pair_mask))\n"
                "\t\t\t\tcontinue;\n",
                "\t\t\tif (cnt == num_lm && sec_cnt > 1 &&\n"
                "\t\t\t\t\t(i + 1 >= sde_cfg->mixer_count ||\n"
                "\t\t\t\t\t!test_bit(sde_cfg->mixer[i+1].id,\n"
                "\t\t\t\t\t&sde_cfg->mixer[i].lm_pair_mask)))\n"
                "\t\t\t\tcontinue;\n",
            ),
            (
                "\t\t\tif (cnt == 0 && num_lm > 1 &&\n"
                "\t\t\t\t\t!test_bit(sde_cfg->mixer[i+1].id,\n"
                "\t\t\t\t\t&sde_cfg->mixer[i].lm_pair_mask))\n"
                "\t\t\t\tcontinue;\n",
                "\t\t\tif (cnt == 0 && num_lm > 1 &&\n"
                "\t\t\t\t\t(i + 1 >= sde_cfg->mixer_count ||\n"
                "\t\t\t\t\t!test_bit(sde_cfg->mixer[i+1].id,\n"
                "\t\t\t\t\t&sde_cfg->mixer[i].lm_pair_mask)))\n"
                "\t\t\t\tcontinue;\n",
            ),
            (
                "\tsnp = of_get_child_by_name(np, mixer_prop[MIXER_BLOCKS].prop_name);\n"
                "\tif (snp) {\n"
                "\t\tblocks_props = sde_get_dt_props(snp, MIXER_PROP_MAX,\n"
                "\t\t\t\tmixer_blocks_prop,\n"
                "\t\t\t\tARRAY_SIZE(mixer_blocks_prop), NULL);\n"
                "\t\tif (IS_ERR(blocks_props)) {\n",
                "\tsnp = of_get_child_by_name(np, mixer_prop[MIXER_BLOCKS].prop_name);\n"
                "\tif (snp) {\n"
                "\t\tblocks_props = sde_get_dt_props(snp, MIXER_PROP_MAX,\n"
                "\t\t\t\tmixer_blocks_prop,\n"
                "\t\t\t\tARRAY_SIZE(mixer_blocks_prop), NULL);\n"
                "\t\tof_node_put(snp);\n"
                "\t\tif (IS_ERR(blocks_props)) {\n",
            ),
            (
                "\t\tsblk = kzalloc(sizeof(*sblk), GFP_KERNEL);\n"
                "\t\tif (!sblk) {\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\t/* catalog deinit will release the allocated blocks */\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tmixer->sblk = sblk;\n",
                "\t\tsblk = kzalloc(sizeof(*sblk), GFP_KERNEL);\n"
                "\t\tif (!sblk) {\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tsde_cfg->mixer_count = mixer_count;\n"
                "\t\t\t/* catalog deinit will release the allocated blocks */\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tmixer->sblk = sblk;\n",
            ),
            (
                "\t\tof_property_read_string_index(np,\n"
                "\t\t\t\tintf_prop[INTF_TYPE].prop_name, i, &type);\n"
                "\t\tif (!strcmp(type, \"dsi\")) {\n",
                "\t\ttype = NULL;\n"
                "\t\tif (of_property_read_string_index(np,\n"
                "\t\t\t\tintf_prop[INTF_TYPE].prop_name, i, &type) || !type) {\n"
                "\t\t\tintf->type = INTF_NONE;\n"
                "\t\t\tnone_count++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tif (!strcmp(type, \"dsi\")) {\n",
            ),
            (
                "\tsnp = of_get_child_by_name(np, dspp_prop[DSPP_BLOCKS].prop_name);\n"
                "\tif (!snp)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tprops = sde_get_dt_props(snp, DSPP_BLOCKS_PROP_MAX,\n"
                "\t\t\tdspp_blocks_prop, ARRAY_SIZE(dspp_blocks_prop),\n"
                "\t\t\tNULL);\n"
                "\tif (IS_ERR(props))\n",
                "\tsnp = of_get_child_by_name(np, dspp_prop[DSPP_BLOCKS].prop_name);\n"
                "\tif (!snp)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tprops = sde_get_dt_props(snp, DSPP_BLOCKS_PROP_MAX,\n"
                "\t\t\tdspp_blocks_prop, ARRAY_SIZE(dspp_blocks_prop),\n"
                "\t\t\tNULL);\n"
                "\tof_node_put(snp);\n"
                "\tif (IS_ERR(props))\n",
            ),
            (
                "\t\tdsc_pair_mask = PROP_VALUE_ACCESS(prop_value,\n"
                "\t\t\t\tDSC_PAIR_MASK, i);\n"
                "\t\tif (dsc_pair_mask)\n"
                "\t\t\tset_bit(dsc_pair_mask, dsc->dsc_pair_mask);\n",
                "\t\tdsc_pair_mask = PROP_VALUE_ACCESS(prop_value,\n"
                "\t\t\t\tDSC_PAIR_MASK, i);\n"
                "\t\tif (dsc_pair_mask && dsc_pair_mask < DSC_MAX)\n"
                "\t\t\tset_bit(dsc_pair_mask, dsc->dsc_pair_mask);\n",
            ),
            (
                "\tllcc_node = of_find_node_by_name(NULL, \"cache-controller\");\n"
                "\tif (!llcc_node ||\n"
                "\t\t(!of_device_is_compatible(llcc_node, \"qcom,llcc-v2\"))) {\n"
                "\t\tSDE_DEBUG(\"cache controller missing, will disable img cache\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tllcc_node = of_find_node_by_name(NULL, \"cache-controller\");\n"
                "\tif (!llcc_node ||\n"
                "\t\t(!of_device_is_compatible(llcc_node, \"qcom,llcc-v2\"))) {\n"
                "\t\tof_node_put(llcc_node);\n"
                "\t\tSDE_DEBUG(\"cache controller missing, will disable img cache\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tof_node_put(llcc_node);\n",
            ),
            (
                "\tif (!phargs.np || !phargs.args_count) {\n"
                "\t\tSDE_ERROR(\"wrong phandle args %d %d\\n\",\n"
                "\t\t\t!phargs.np, !phargs.args_count);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tpdev = of_find_device_by_node(phargs.np);\n"
                "\tif (!pdev) {\n"
                "\t\tSDE_ERROR(\"invalid sde rotator node\\n\");\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tif (!phargs.np || !phargs.args_count) {\n"
                "\t\tSDE_ERROR(\"wrong phandle args %d %d\\n\",\n"
                "\t\t\t!phargs.np, !phargs.args_count);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto cleanup;\n"
                "\t}\n"
                "\n"
                "\tpdev = of_find_device_by_node(phargs.np);\n"
                "\tif (!pdev) {\n"
                "\t\tSDE_ERROR(\"invalid sde rotator node\\n\");\n"
                "\t\tgoto cleanup;\n"
                "\t}\n"
                "\tput_device(&pdev->dev);\n",
            ),
            (
                "\tif (vbif->memtype_count > MAX_XIN_COUNT) {\n"
                "\t\tvbif->memtype_count = 0;\n"
                "\t\tSDE_ERROR(\"too many memtype defs, ignoring entries\\n\");\n"
                "\t}\n"
                "\tfor (j = 0, k = 0; j < prop_count[VBIF_MEMTYPE_0]; j++)\n"
                "\t\tvbif->memtype[k++] = PROP_VALUE_ACCESS(\n"
                "\t\t\t\tprop_value, VBIF_MEMTYPE_0, j);\n"
                "\tfor (j = 0; j < prop_count[VBIF_MEMTYPE_1]; j++)\n"
                "\t\tvbif->memtype[k++] = PROP_VALUE_ACCESS(\n"
                "\t\t\t\tprop_value, VBIF_MEMTYPE_1, j);\n",
                "\tif (vbif->memtype_count > MAX_XIN_COUNT) {\n"
                "\t\tvbif->memtype_count = 0;\n"
                "\t\tSDE_ERROR(\"too many memtype defs, ignoring entries\\n\");\n"
                "\t} else {\n"
                "\t\tfor (j = 0, k = 0; j < prop_count[VBIF_MEMTYPE_0]; j++)\n"
                "\t\t\tvbif->memtype[k++] = PROP_VALUE_ACCESS(\n"
                "\t\t\t\t\tprop_value, VBIF_MEMTYPE_0, j);\n"
                "\t\tfor (j = 0; j < prop_count[VBIF_MEMTYPE_1]; j++)\n"
                "\t\t\tvbif->memtype[k++] = PROP_VALUE_ACCESS(\n"
                "\t\t\t\t\tprop_value, VBIF_MEMTYPE_1, j);\n"
                "\t}\n",
            ),
            (
                "\tif (props->exists[SEC_SID_MASK]) {\n"
                "\t\tcfg->sec_sid_mask_count = props->counts[SEC_SID_MASK];\n"
                "\t\tfor (i = 0; i < cfg->sec_sid_mask_count; i++)\n",
                "\tif (props->exists[SEC_SID_MASK] && props->counts[SEC_SID_MASK] > 0) {\n"
                "\t\tcfg->sec_sid_mask_count = min_t(u32, props->counts[SEC_SID_MASK],\n"
                "\t\t\t\tARRAY_SIZE(cfg->sec_sid_mask));\n"
                "\t\tfor (i = 0; i < cfg->sec_sid_mask_count; i++)\n",
            ),
            (
                "\tif (prop_exists[QOS_REFRESH_RATES]) {\n"
                "\t\tqos_count = prop_count[QOS_REFRESH_RATES];\n",
                "\tif (prop_exists[QOS_REFRESH_RATES] && prop_count[QOS_REFRESH_RATES] > 0) {\n"
                "\t\tqos_count = min_t(u32, prop_count[QOS_REFRESH_RATES],\n"
                "\t\t\t\tMAX_SDE_HW_BLK);\n",
            ),
            (
                "\tif (prop_exists[QOS_DANGER_LUT] &&\n"
                "\t    prop_count[QOS_DANGER_LUT] >= (SDE_QOS_LUT_USAGE_MAX * qos_count)) {\n"
                "\t\tfor (i = 0; i < prop_count[QOS_DANGER_LUT]; i++) {\n"
                "\t\t\tcfg->perf.danger_lut[i] =\n"
                "\t\t\t\tPROP_VALUE_ACCESS(prop_value,\n"
                "\t\t\t\t\t\tQOS_DANGER_LUT, i);\n"
                "\t\t\tSDE_DEBUG(\"danger usage:%i lut:0x%x\\n\",\n"
                "\t\t\t\t\ti, cfg->perf.danger_lut[i]);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (prop_exists[QOS_SAFE_LUT] &&\n"
                "\t    prop_count[QOS_SAFE_LUT] >= (SDE_QOS_LUT_USAGE_MAX * qos_count)) {\n"
                "\t\tfor (i = 0; i < prop_count[QOS_SAFE_LUT]; i++) {\n"
                "\t\t\tcfg->perf.safe_lut[i] =\n"
                "\t\t\t\tPROP_VALUE_ACCESS(prop_value,\n"
                "\t\t\t\t\tQOS_SAFE_LUT, i);\n"
                "\t\t\tSDE_DEBUG(\"safe usage:%d lut:0x%x\\n\",\n"
                "\t\t\t\ti, cfg->perf.safe_lut[i]);\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (prop_exists[QOS_DANGER_LUT] &&\n"
                "\t    prop_count[QOS_DANGER_LUT] >= (SDE_QOS_LUT_USAGE_MAX * qos_count)) {\n"
                "\t\tfor (i = 0; i < (SDE_QOS_LUT_USAGE_MAX * qos_count) &&\n"
                "\t\t\t\ti < MAX_SDE_HW_BLK; i++) {\n"
                "\t\t\tcfg->perf.danger_lut[i] =\n"
                "\t\t\t\tPROP_VALUE_ACCESS(prop_value,\n"
                "\t\t\t\t\t\tQOS_DANGER_LUT, i);\n"
                "\t\t\tSDE_DEBUG(\"danger usage:%i lut:0x%x\\n\",\n"
                "\t\t\t\t\ti, cfg->perf.danger_lut[i]);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (prop_exists[QOS_SAFE_LUT] &&\n"
                "\t    prop_count[QOS_SAFE_LUT] >= (SDE_QOS_LUT_USAGE_MAX * qos_count)) {\n"
                "\t\tfor (i = 0; i < (SDE_QOS_LUT_USAGE_MAX * qos_count) &&\n"
                "\t\t\t\ti < MAX_SDE_HW_BLK; i++) {\n"
                "\t\t\tcfg->perf.safe_lut[i] =\n"
                "\t\t\t\tPROP_VALUE_ACCESS(prop_value,\n"
                "\t\t\t\t\tQOS_SAFE_LUT, i);\n"
                "\t\t\tSDE_DEBUG(\"safe usage:%d lut:0x%x\\n\",\n"
                "\t\t\t\ti, cfg->perf.safe_lut[i]);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\tfor (j = 0; j < qos_count; j++) {\n"
                "\t\t\tlut_hi = PROP_VALUE_ACCESS(prop_value, key,\n"
                "\t\t\t\t(j * 2) + 0);\n",
                "\t\tfor (j = 0; j < qos_count; j++) {\n"
                "\t\t\tif ((j * 2 + 1) >= prop_count[key] ||\n"
                "\t\t\t\t\t(j * 2 + 1) >= MAX_SDE_HW_BLK)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tlut_hi = PROP_VALUE_ACCESS(prop_value, key,\n"
                "\t\t\t\t(j * 2) + 0);\n",
            ),
            (
                "end:\n"
                "\tkfree(cfg->perf.qos_refresh_rate);\n"
                "\tkfree(cfg->perf.creq_lut);\n"
                "\tkfree(cfg->perf.danger_lut);\n"
                "\tkfree(cfg->perf.safe_lut);\n"
                "\n"
                "\treturn -ENOMEM;\n",
                "end:\n"
                "\tkfree(cfg->perf.qos_refresh_rate);\n"
                "\tcfg->perf.qos_refresh_rate = NULL;\n"
                "\tkfree(cfg->perf.creq_lut);\n"
                "\tcfg->perf.creq_lut = NULL;\n"
                "\tkfree(cfg->perf.danger_lut);\n"
                "\tcfg->perf.danger_lut = NULL;\n"
                "\tkfree(cfg->perf.safe_lut);\n"
                "\tcfg->perf.safe_lut = NULL;\n"
                "\n"
                "\treturn -ENOMEM;\n",
            ),
            (
                "free_wb:\n"
                "\tkfree(sde_cfg->wb_formats);\n"
                "free_virt:\n"
                "\tkfree(sde_cfg->virt_vig_formats);\n"
                "free_vig:\n"
                "\tkfree(sde_cfg->vig_formats);\n"
                "free_dma:\n"
                "\tkfree(sde_cfg->dma_formats);\n"
                "free_cursor:\n"
                "\tif (sde_cfg->has_cursor)\n"
                "\t\tkfree(sde_cfg->cursor_formats);\n",
                "free_wb:\n"
                "\tkfree(sde_cfg->wb_formats);\n"
                "\tsde_cfg->wb_formats = NULL;\n"
                "free_virt:\n"
                "\tkfree(sde_cfg->virt_vig_formats);\n"
                "\tsde_cfg->virt_vig_formats = NULL;\n"
                "free_vig:\n"
                "\tkfree(sde_cfg->vig_formats);\n"
                "\tsde_cfg->vig_formats = NULL;\n"
                "free_dma:\n"
                "\tkfree(sde_cfg->dma_formats);\n"
                "\tsde_cfg->dma_formats = NULL;\n"
                "free_cursor:\n"
                "\tif (sde_cfg->has_cursor) {\n"
                "\t\tkfree(sde_cfg->cursor_formats);\n"
                "\t\tsde_cfg->cursor_formats = NULL;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 0; i < sde_cfg->vdc_count; i++)\n"
                "\t\tkfree(sde_cfg->vdc[i].sblk);\n",
                "\tfor (i = 0; i < sde_cfg->dsc_count; i++)\n"
                "\t\tkfree(sde_cfg->dsc[i].sblk);\n"
                "\n"
                "\tfor (i = 0; i < sde_cfg->vdc_count; i++)\n"
                "\t\tkfree(sde_cfg->vdc[i].sblk);\n",
            ),
            (
                "struct sde_mdss_cfg *sde_hw_catalog_init(struct drm_device *dev)\n"
                "{\n"
                "\tint rc;\n"
                "\tstruct sde_mdss_cfg *sde_cfg;\n"
                "\tstruct device_node *np = dev->dev->of_node;\n"
                "\n"
                "\tif (!np)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n",
                "struct sde_mdss_cfg *sde_hw_catalog_init(struct drm_device *dev)\n"
                "{\n"
                "\tint rc;\n"
                "\tstruct sde_mdss_cfg *sde_cfg;\n"
                "\tstruct device_node *np;\n"
                "\n"
                "\tif (!dev || !dev->dev || !dev->dev->of_node)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\tnp = dev->dev->of_node;\n",
            ),
        ],
    )

    # =========================================================================
    # 15. techpack/display/msm/sde/sde_hw_cdm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_cdm.c",
        "/* COS17_R8_W2A_SDE_HW_CDM_FIX */",
        "sde_hw_cdm.c defer &ctx->hw deref until after NULL check and guard output_fmt",
        [
            (
                "\tstruct sde_hw_blk_reg_map *c = &ctx->hw;\n"
                "\tconst struct sde_format *fmt;\n"
                "\tstruct cdm_output_cfg cdm_cfg = { 0 };\n"
                "\tu32 opmode = 0;\n"
                "\tu32 csc = 0;\n"
                "\n"
                "\tif (!ctx || !cdm)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfmt = cdm->output_fmt;\n"
                "\n"
                "\tif (!SDE_FORMAT_IS_YUV(fmt))\n"
                "\t\treturn -EINVAL;\n",
                "\tstruct sde_hw_blk_reg_map *c; /* COS17_R8_W2A_SDE_HW_CDM_FIX */\n"
                "\tconst struct sde_format *fmt;\n"
                "\tstruct cdm_output_cfg cdm_cfg = { 0 };\n"
                "\tu32 opmode = 0;\n"
                "\tu32 csc = 0;\n"
                "\n"
                "\tif (!ctx || !cdm)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tc = &ctx->hw;\n"
                "\tfmt = cdm->output_fmt;\n"
                "\n"
                "\tif (!fmt || !SDE_FORMAT_IS_YUV(fmt))\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 16. techpack/display/msm/sde/sde_hw_color_proc_v4.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_color_proc_v4.c",
        "/* COS17_R8_W2A_SDE_HW_COLOR_PROC_V4_FIX */",
        "sde_hw_color_proc_v4.c payload len validation, LTM phase.init_h OOB fix, and dim guard",
        [
            (
                "\tpayload = hw_cfg->payload;\n"
                "\tsde_write_3d_gamut(&ctx->hw, payload, ctx->cap->sblk->gamut.base,\n"
                "\t\t&op_mode, DSPP, GAMUT_3D_SCALE_OFF_SZ, GAMUT_3D_SCALEB_OFF_SZ);\n",
                "\tif (hw_cfg->len != sizeof(*payload)) { /* COS17_R8_W2A_SDE_HW_COLOR_PROC_V4_FIX */\n"
                "\t\tDRM_ERROR(\"invalid gamut len %u exp %zu\\n\",\n"
                "\t\t\t\thw_cfg->len, sizeof(*payload));\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tpayload = hw_cfg->payload;\n"
                "\tsde_write_3d_gamut(&ctx->hw, payload, ctx->cap->sblk->gamut.base,\n"
                "\t\t&op_mode, DSPP, GAMUT_3D_SCALE_OFF_SZ, GAMUT_3D_SCALEB_OFF_SZ);\n",
            ),
            (
                "\tpayload = hw_cfg->payload;\n"
                "\tsde_write_3d_gamut(&ctx->hw, payload, ctx->cap->sblk->gamut.base,\n"
                "\t\t&op_mode, DSPP, GAMUT_3D_SCALE_OFF_SZ, GAMUT_3D_SCALE_OFF_SZ);\n",
                "\tif (hw_cfg->len != sizeof(*payload)) {\n"
                "\t\tDRM_ERROR(\"invalid gamut len %u exp %zu\\n\",\n"
                "\t\t\t\thw_cfg->len, sizeof(*payload));\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tpayload = hw_cfg->payload;\n"
                "\tsde_write_3d_gamut(&ctx->hw, payload, ctx->cap->sblk->gamut.base,\n"
                "\t\t&op_mode, DSPP, GAMUT_3D_SCALE_OFF_SZ, GAMUT_3D_SCALE_OFF_SZ);\n",
            ),
            (
                "\tthresh = *((u64 *)hw_cfg->payload);\n"
                "\n"
                "\tSDE_REG_WRITE(&ctx->hw, ctx->cap->sblk->ltm.base + 0x60,\n",
                "\tif (hw_cfg->len != sizeof(u64)) {\n"
                "\t\tDRM_ERROR(\"invalid ltm thresh len %u exp %zu\\n\",\n"
                "\t\t\t\thw_cfg->len, sizeof(u64));\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tthresh = *((u64 *)hw_cfg->payload);\n"
                "\n"
                "\tSDE_REG_WRITE(&ctx->hw, ctx->cap->sblk->ltm.base + 0x60,\n",
            ),
            (
                "\tif (ctx->idx >= DSPP_MAX) {\n"
                "\t\tDRM_ERROR(\"Invalid idx %d\\n\", ctx->idx);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmemset(&phase, 0, sizeof(phase));\n"
                "\tsde_ltm_get_phase_info(hw_cfg, &phase);\n",
                "\tif (ctx->idx < DSPP_0 || ctx->idx >= ARRAY_SIZE(phase.init_h)) {\n"
                "\t\tDRM_ERROR(\"Invalid idx %d\\n\", ctx->idx);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (hw_cfg->displayh <= 1 || hw_cfg->displayv <= 1) {\n"
                "\t\tDRM_ERROR(\"Invalid display dim %ux%u\\n\",\n"
                "\t\t\t\thw_cfg->displayh, hw_cfg->displayv);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmemset(&phase, 0, sizeof(phase));\n"
                "\tsde_ltm_get_phase_info(hw_cfg, &phase);\n",
            ),
        ],
    )

    # =========================================================================
    # 17. techpack/display/msm/sde/sde_hw_color_processing_v1_7.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_color_processing_v1_7.c",
        "/* COS17_R8_W2A_SDE_HW_COLOR_PROC_V1_7_FIX */",
        "sde_hw_color_processing_v1_7.c NULL ctx/cap/sblk/cfg deref guards preserving disable semantics",
        [
            (
                "void sde_setup_pipe_pa_hue_v1_7(struct sde_hw_pipe *ctx, void *cfg)\n"
                "{\n"
                "\tuint32_t hue = *((uint32_t *)cfg);\n"
                "\n"
                "\t__setup_pa_hue(&ctx->hw, &ctx->cap->sblk->hsic_blk, hue, SSPP);\n"
                "}\n",
                "void sde_setup_pipe_pa_hue_v1_7(struct sde_hw_pipe *ctx, void *cfg)\n"
                "{\n"
                "\tuint32_t hue; /* COS17_R8_W2A_SDE_HW_COLOR_PROC_V1_7_FIX */\n"
                "\n"
                "\tif (!ctx || !ctx->cap || !ctx->cap->sblk || !cfg)\n"
                "\t\treturn;\n"
                "\thue = *((uint32_t *)cfg);\n"
                "\t__setup_pa_hue(&ctx->hw, &ctx->cap->sblk->hsic_blk, hue, SSPP);\n"
                "}\n",
            ),
            (
                "void sde_setup_pipe_pa_sat_v1_7(struct sde_hw_pipe *ctx, void *cfg)\n"
                "{\n"
                "\tuint32_t sat = *((uint32_t *)cfg);\n"
                "\n"
                "\t__setup_pa_sat(&ctx->hw, &ctx->cap->sblk->hsic_blk, sat, SSPP);\n"
                "}\n",
                "void sde_setup_pipe_pa_sat_v1_7(struct sde_hw_pipe *ctx, void *cfg)\n"
                "{\n"
                "\tuint32_t sat;\n"
                "\n"
                "\tif (!ctx || !ctx->cap || !ctx->cap->sblk || !cfg)\n"
                "\t\treturn;\n"
                "\tsat = *((uint32_t *)cfg);\n"
                "\t__setup_pa_sat(&ctx->hw, &ctx->cap->sblk->hsic_blk, sat, SSPP);\n"
                "}\n",
            ),
            (
                "void sde_setup_pipe_pa_val_v1_7(struct sde_hw_pipe *ctx, void *cfg)\n"
                "{\n"
                "\tuint32_t value = *((uint32_t *)cfg);\n"
                "\n"
                "\t__setup_pa_val(&ctx->hw, &ctx->cap->sblk->hsic_blk, value, SSPP);\n"
                "}\n",
                "void sde_setup_pipe_pa_val_v1_7(struct sde_hw_pipe *ctx, void *cfg)\n"
                "{\n"
                "\tuint32_t value;\n"
                "\n"
                "\tif (!ctx || !ctx->cap || !ctx->cap->sblk || !cfg)\n"
                "\t\treturn;\n"
                "\tvalue = *((uint32_t *)cfg);\n"
                "\t__setup_pa_val(&ctx->hw, &ctx->cap->sblk->hsic_blk, value, SSPP);\n"
                "}\n",
            ),
            (
                "void sde_setup_pipe_pa_cont_v1_7(struct sde_hw_pipe *ctx, void *cfg)\n"
                "{\n"
                "\tuint32_t contrast = *((uint32_t *)cfg);\n"
                "\n"
                "\t__setup_pa_cont(&ctx->hw, &ctx->cap->sblk->hsic_blk, contrast, SSPP);\n"
                "}\n",
                "void sde_setup_pipe_pa_cont_v1_7(struct sde_hw_pipe *ctx, void *cfg)\n"
                "{\n"
                "\tuint32_t contrast;\n"
                "\n"
                "\tif (!ctx || !ctx->cap || !ctx->cap->sblk || !cfg)\n"
                "\t\treturn;\n"
                "\tcontrast = *((uint32_t *)cfg);\n"
                "\t__setup_pa_cont(&ctx->hw, &ctx->cap->sblk->hsic_blk, contrast, SSPP);\n"
                "}\n",
            ),
            (
                "void sde_setup_pipe_pa_memcol_v1_7(struct sde_hw_pipe *ctx,\n"
                "\t\t\t\t   enum sde_memcolor_type type,\n"
                "\t\t\t\t   void *cfg)\n"
                "{\n"
                "\tstruct drm_msm_memcol *mc = cfg;\n"
                "\tu32 base = ctx->cap->sblk->memcolor_blk.base;\n"
                "\tu32 off, op, mc_en, hold = 0;\n"
                "\tu32 mc_i = 0;\n",
                "void sde_setup_pipe_pa_memcol_v1_7(struct sde_hw_pipe *ctx,\n"
                "\t\t\t\t   enum sde_memcolor_type type,\n"
                "\t\t\t\t   void *cfg)\n"
                "{\n"
                "\tstruct drm_msm_memcol *mc = cfg;\n"
                "\tu32 base;\n"
                "\tu32 off, op, mc_en, hold = 0;\n"
                "\tu32 mc_i = 0;\n"
                "\n"
                "\tif (!ctx || !ctx->cap || !ctx->cap->sblk)\n"
                "\t\treturn;\n"
                "\tbase = ctx->cap->sblk->memcolor_blk.base;\n",
            ),
            (
                "\tif (!hw_cfg  || (hw_cfg->len != sizeof(*pcc)  && hw_cfg->payload)) {\n",
                "\tif (!ctx || !ctx->cap || !ctx->cap->sblk || !hw_cfg ||\n"
                "\t\t\t(hw_cfg->len != sizeof(*pcc) && hw_cfg->payload)) {\n",
            ),
            (
                "void sde_setup_dspp_pa_vlut_v1_7(struct sde_hw_dspp *ctx, void *cfg)\n"
                "{\n"
                "\tstruct drm_msm_pa_vlut *payload = NULL;\n"
                "\tstruct sde_hw_cp_cfg *hw_cfg = cfg;\n"
                "\tu32 base = ctx->cap->sblk->vlut.base;\n"
                "\tu32 offset = base + PA_LUTV_DSPP_OFF;\n"
                "\tu32 op_mode, tmp;\n"
                "\tint i = 0, j = 0;\n"
                "\n"
                "\tif (!hw_cfg || (hw_cfg->payload && hw_cfg->len !=\n"
                "\t\t\tsizeof(struct drm_msm_pa_vlut))) {\n"
                "\t\tDRM_ERROR(\"hw %pK payload %pK payloadsize %d exp size %zd\\n\",\n"
                "\t\t\t  hw_cfg, ((hw_cfg) ? hw_cfg->payload : NULL),\n"
                "\t\t\t  ((hw_cfg) ? hw_cfg->len : 0),\n"
                "\t\t\t  sizeof(struct drm_msm_pa_vlut));\n"
                "\t\treturn;\n"
                "\t}\n",
                "void sde_setup_dspp_pa_vlut_v1_7(struct sde_hw_dspp *ctx, void *cfg)\n"
                "{\n"
                "\tstruct drm_msm_pa_vlut *payload = NULL;\n"
                "\tstruct sde_hw_cp_cfg *hw_cfg = cfg;\n"
                "\tu32 base, offset;\n"
                "\tu32 op_mode, tmp;\n"
                "\tint i = 0, j = 0;\n"
                "\n"
                "\tif (!ctx || !ctx->cap || !ctx->cap->sblk || !hw_cfg ||\n"
                "\t\t\t(hw_cfg->payload && hw_cfg->len !=\n"
                "\t\t\tsizeof(struct drm_msm_pa_vlut))) {\n"
                "\t\tDRM_ERROR(\"hw %pK payload %pK payloadsize %d exp size %zd\\n\",\n"
                "\t\t\t  hw_cfg, ((hw_cfg) ? hw_cfg->payload : NULL),\n"
                "\t\t\t  ((hw_cfg) ? hw_cfg->len : 0),\n"
                "\t\t\t  sizeof(struct drm_msm_pa_vlut));\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tbase = ctx->cap->sblk->vlut.base;\n"
                "\toffset = base + PA_LUTV_DSPP_OFF;\n",
            ),
            (
                "\tif (!hw_cfg || (hw_cfg->payload && hw_cfg->len !=\n"
                "\t\t\tsizeof(struct drm_msm_pgc_lut))) {\n",
                "\tif (!ctx || !ctx->cap || !ctx->cap->sblk || !hw_cfg ||\n"
                "\t\t\t(hw_cfg->payload && hw_cfg->len !=\n"
                "\t\t\tsizeof(struct drm_msm_pgc_lut))) {\n",
            ),
            (
                "\tif (!hw_cfg || (hw_cfg->len != sizeof(struct drm_msm_pa_dither) &&\n"
                "\t\t\thw_cfg->payload)) {\n",
                "\tif (!ctx || !ctx->cap || !ctx->cap->sblk || !hw_cfg ||\n"
                "\t\t\t(hw_cfg->len != sizeof(struct drm_msm_pa_dither) &&\n"
                "\t\t\thw_cfg->payload)) {\n",
            ),
        ],
    )

    # =========================================================================
    # 18. techpack/display/msm/sde/sde_hw_ctl.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_ctl.c",
        "/* COS17_R8_W2A_SDE_HW_CTL_FIX */",
        "sde_hw_ctl.c NULL guards, enum/array bounds, and BIT shift range validation",
        [
            (
                "\tint stages = -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < count; i++) {\n"
                "\t\tif (lm == mixer[i].id) {\n"
                "\t\t\tstages = mixer[i].sblk->maxblendstages;\n",
                "\tint stages = -EINVAL; /* COS17_R8_W2A_SDE_HW_CTL_FIX */\n"
                "\n"
                "\tif (!mixer)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < count; i++) {\n"
                "\t\tif (lm == mixer[i].id && mixer[i].sblk) {\n"
                "\t\t\tstages = mixer[i].sblk->maxblendstages;\n",
            ),
            (
                "\tif (!(intf > SDE_NONE) || !(intf < INTF_MAX) || (intf > INTF_4)) {\n",
                "\tif (!(intf > SDE_NONE) || !(intf < INTF_MAX) || (intf > INTF_3)) {\n",
            ),
            (
                "\tint i;\n"
                "\tu32 val = 0;\n"
                "\n"
                "\tif (fetch_active) {\n",
                "\tint i;\n"
                "\tu32 val = 0;\n"
                "\n"
                "\tif (!ctx)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (fetch_active) {\n",
            ),
            (
                "\tint i, j, pipes_per_stage;\n"
                "\tu32 mix, ext;\n"
                "\n"
                "\tif (test_bit(SDE_MIXER_SOURCESPLIT, &ctx->mixer_hw_caps->features))\n"
                "\t\tpipes_per_stage = PIPES_PER_STAGE;\n"
                "\telse\n"
                "\t\tpipes_per_stage = 1;\n"
                "\n"
                "\tfor (i = 0; i <= stages; i++) {\n",
                "\tint i, j, pipes_per_stage;\n"
                "\tu32 mix, ext;\n"
                "\n"
                "\tif (!ctx || !ctx->mixer_hw_caps || !stage_cfg || !cfg)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (test_bit(SDE_MIXER_SOURCESPLIT, &ctx->mixer_hw_caps->features))\n"
                "\t\tpipes_per_stage = PIPES_PER_STAGE;\n"
                "\telse\n"
                "\t\tpipes_per_stage = 1;\n"
                "\n"
                "\tfor (i = 0; i <= stages && i < SDE_STAGE_MAX; i++) {\n",
            ),
            (
                "\tif (!ctx || (lm >= LM_MAX) || !info)\n"
                "\t\treturn count;\n",
                "\tif (!ctx || lm < LM_0 || lm >= LM_MAX || !info)\n"
                "\t\treturn count;\n",
            ),
            (
                "\tif (!ctx)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tc = &ctx->hw;\n"
                "\tfor (i = 0; i < cfg->intf_count; i++) {\n"
                "\t\tif (cfg->intf[i])\n"
                "\t\t\tintf_active |= BIT(cfg->intf[i] - INTF_0);\n"
                "\t}\n"
                "\n"
                "\tif (cfg->intf_count > 1)\n"
                "\t\tintf_master = BIT(cfg->intf_master - INTF_0);\n"
                "\n"
                "\tfor (i = 0; i < cfg->wb_count; i++) {\n"
                "\t\tif (cfg->wb[i])\n"
                "\t\t\twb_active |= BIT(cfg->wb[i] - WB_0);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < cfg->merge_3d_count; i++) {\n"
                "\t\tif (cfg->merge_3d[i])\n"
                "\t\t\tmerge_3d_active |= BIT(cfg->merge_3d[i] - MERGE_3D_0);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < cfg->cwb_count; i++) {\n"
                "\t\tif (cfg->cwb[i])\n"
                "\t\t\tcwb_active |= BIT(cfg->cwb[i] - CWB_0);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < cfg->cdm_count; i++) {\n"
                "\t\tif (cfg->cdm[i])\n"
                "\t\t\tcdm_active |= BIT(cfg->cdm[i] - CDM_0);\n"
                "\t}\n",
                "\tif (!ctx || !cfg)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tc = &ctx->hw;\n"
                "\tfor (i = 0; i < cfg->intf_count && i < ARRAY_SIZE(cfg->intf); i++) {\n"
                "\t\tif (cfg->intf[i] >= INTF_0 && cfg->intf[i] < INTF_MAX)\n"
                "\t\t\tintf_active |= BIT(cfg->intf[i] - INTF_0);\n"
                "\t}\n"
                "\n"
                "\tif (cfg->intf_count > 1 && cfg->intf_master >= INTF_0 &&\n"
                "\t\t\tcfg->intf_master < INTF_MAX)\n"
                "\t\tintf_master = BIT(cfg->intf_master - INTF_0);\n"
                "\n"
                "\tfor (i = 0; i < cfg->wb_count && i < ARRAY_SIZE(cfg->wb); i++) {\n"
                "\t\tif (cfg->wb[i] >= WB_0 && cfg->wb[i] < WB_MAX)\n"
                "\t\t\twb_active |= BIT(cfg->wb[i] - WB_0);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < cfg->merge_3d_count && i < ARRAY_SIZE(cfg->merge_3d); i++) {\n"
                "\t\tif (cfg->merge_3d[i] >= MERGE_3D_0 && cfg->merge_3d[i] < MERGE_3D_MAX)\n"
                "\t\t\tmerge_3d_active |= BIT(cfg->merge_3d[i] - MERGE_3D_0);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < cfg->cwb_count && i < ARRAY_SIZE(cfg->cwb); i++) {\n"
                "\t\tif (cfg->cwb[i] >= CWB_0 && cfg->cwb[i] < CWB_MAX)\n"
                "\t\t\tcwb_active |= BIT(cfg->cwb[i] - CWB_0);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < cfg->cdm_count && i < ARRAY_SIZE(cfg->cdm); i++) {\n"
                "\t\tif (cfg->cdm[i] >= CDM_0 && cfg->cdm[i] < CDM_MAX)\n"
                "\t\t\tcdm_active |= BIT(cfg->cdm[i] - CDM_0);\n"
                "\t}\n",
            ),
            (
                "\tif (!ctx)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tc = &ctx->hw;\n"
                "\n"
                "\tif (cfg->cwb_count) {\n"
                "\t\tcwb_active = SDE_REG_READ(c, CTL_CWB_ACTIVE);\n"
                "\t\tfor (i = 0; i < cfg->cwb_count; i++) {\n"
                "\t\t\tif (cfg->cwb[i])\n"
                "\t\t\t\tUPDATE_ACTIVE(cwb_active,\n"
                "\t\t\t\t\t(cfg->cwb[i] - CWB_0),\n"
                "\t\t\t\t\tenable);\n"
                "\t\t}\n"
                "\n"
                "\t\twb_active = enable ? BIT(2) : 0;\n"
                "\t\tSDE_REG_WRITE(c, CTL_CWB_ACTIVE, cwb_active);\n"
                "\t\tSDE_REG_WRITE(c, CTL_WB_ACTIVE, wb_active);\n"
                "\t}\n"
                "\n"
                "\tif (cfg->merge_3d_count) {\n"
                "\t\tmerge_3d_active = SDE_REG_READ(c, CTL_MERGE_3D_ACTIVE);\n"
                "\t\tfor (i = 0; i < cfg->merge_3d_count; i++) {\n"
                "\t\t\tif (cfg->merge_3d[i])\n"
                "\t\t\t\tUPDATE_ACTIVE(merge_3d_active,\n"
                "\t\t\t\t\t(cfg->merge_3d[i] - MERGE_3D_0),\n"
                "\t\t\t\t\tenable);\n"
                "\t\t}\n"
                "\n"
                "\t\tSDE_REG_WRITE(c, CTL_MERGE_3D_ACTIVE, merge_3d_active);\n"
                "\t}\n"
                "\n"
                "\tif (cfg->dsc_count) {\n"
                "\t\tdsc_active = SDE_REG_READ(c, CTL_DSC_ACTIVE);\n"
                "\t\tfor (i = 0; i < cfg->dsc_count; i++) {\n"
                "\t\t\tif (cfg->dsc[i])\n"
                "\t\t\t\tUPDATE_ACTIVE(dsc_active,\n"
                "\t\t\t\t\t(cfg->dsc[i] - DSC_0), enable);\n"
                "\t\t}\n"
                "\n"
                "\t\tSDE_REG_WRITE(c, CTL_DSC_ACTIVE, dsc_active);\n"
                "\t}\n"
                "\n"
                "\tif (cfg->vdc_count) {\n"
                "\t\tvdc_active = SDE_REG_READ(c, CTL_DSC_ACTIVE);\n"
                "\t\tfor (i = 0; i < cfg->vdc_count; i++) {\n"
                "\t\t\tif (cfg->vdc[i])\n"
                "\t\t\t\tUPDATE_ACTIVE(vdc_active,\n"
                "\t\t\t\t\tVDC_IDX(cfg->vdc[i] - VDC_0), enable);\n"
                "\t\t}\n",
                "\tif (!ctx || !cfg)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tc = &ctx->hw;\n"
                "\n"
                "\tif (cfg->cwb_count) {\n"
                "\t\tcwb_active = SDE_REG_READ(c, CTL_CWB_ACTIVE);\n"
                "\t\tfor (i = 0; i < cfg->cwb_count && i < ARRAY_SIZE(cfg->cwb); i++) {\n"
                "\t\t\tif (cfg->cwb[i] >= CWB_0 && cfg->cwb[i] < CWB_MAX)\n"
                "\t\t\t\tUPDATE_ACTIVE(cwb_active,\n"
                "\t\t\t\t\t(cfg->cwb[i] - CWB_0),\n"
                "\t\t\t\t\tenable);\n"
                "\t\t}\n"
                "\n"
                "\t\twb_active = enable ? BIT(2) : 0;\n"
                "\t\tSDE_REG_WRITE(c, CTL_CWB_ACTIVE, cwb_active);\n"
                "\t\tSDE_REG_WRITE(c, CTL_WB_ACTIVE, wb_active);\n"
                "\t}\n"
                "\n"
                "\tif (cfg->merge_3d_count) {\n"
                "\t\tmerge_3d_active = SDE_REG_READ(c, CTL_MERGE_3D_ACTIVE);\n"
                "\t\tfor (i = 0; i < cfg->merge_3d_count && i < ARRAY_SIZE(cfg->merge_3d); i++) {\n"
                "\t\t\tif (cfg->merge_3d[i] >= MERGE_3D_0 && cfg->merge_3d[i] < MERGE_3D_MAX)\n"
                "\t\t\t\tUPDATE_ACTIVE(merge_3d_active,\n"
                "\t\t\t\t\t(cfg->merge_3d[i] - MERGE_3D_0),\n"
                "\t\t\t\t\tenable);\n"
                "\t\t}\n"
                "\n"
                "\t\tSDE_REG_WRITE(c, CTL_MERGE_3D_ACTIVE, merge_3d_active);\n"
                "\t}\n"
                "\n"
                "\tif (cfg->dsc_count) {\n"
                "\t\tdsc_active = SDE_REG_READ(c, CTL_DSC_ACTIVE);\n"
                "\t\tfor (i = 0; i < cfg->dsc_count && i < ARRAY_SIZE(cfg->dsc); i++) {\n"
                "\t\t\tif (cfg->dsc[i] >= DSC_0 && cfg->dsc[i] < DSC_MAX)\n"
                "\t\t\t\tUPDATE_ACTIVE(dsc_active,\n"
                "\t\t\t\t\t(cfg->dsc[i] - DSC_0), enable);\n"
                "\t\t}\n"
                "\n"
                "\t\tSDE_REG_WRITE(c, CTL_DSC_ACTIVE, dsc_active);\n"
                "\t}\n"
                "\n"
                "\tif (cfg->vdc_count) {\n"
                "\t\tvdc_active = SDE_REG_READ(c, CTL_DSC_ACTIVE);\n"
                "\t\tfor (i = 0; i < cfg->vdc_count && i < ARRAY_SIZE(cfg->vdc); i++) {\n"
                "\t\t\tif (cfg->vdc[i] >= VDC_0 && cfg->vdc[i] < VDC_MAX)\n"
                "\t\t\t\tUPDATE_ACTIVE(vdc_active,\n"
                "\t\t\t\t\tVDC_IDX(cfg->vdc[i] - VDC_0), enable);\n"
                "\t\t}\n",
            ),
            (
                "static int sde_hw_ctl_intf_cfg(struct sde_hw_ctl *ctx,\n"
                "\t\tstruct sde_hw_intf_cfg *cfg)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 intf_cfg = 0;\n"
                "\n"
                "\tif (!ctx)\n"
                "\t\treturn -EINVAL;\n",
                "static int sde_hw_ctl_intf_cfg(struct sde_hw_ctl *ctx,\n"
                "\t\tstruct sde_hw_intf_cfg *cfg)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 intf_cfg = 0;\n"
                "\n"
                "\tif (!ctx || !cfg)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "static void sde_hw_ctl_update_wb_cfg(struct sde_hw_ctl *ctx,\n"
                "\t\tstruct sde_hw_intf_cfg *cfg, bool enable)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &ctx->hw;\n"
                "\tu32 intf_cfg = 0;\n"
                "\n"
                "\tif (!cfg->wb)\n"
                "\t\treturn;\n",
                "static void sde_hw_ctl_update_wb_cfg(struct sde_hw_ctl *ctx,\n"
                "\t\tstruct sde_hw_intf_cfg *cfg, bool enable)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 intf_cfg = 0;\n"
                "\n"
                "\tif (!ctx || !cfg || !cfg->wb)\n"
                "\t\treturn;\n"
                "\tc = &ctx->hw;\n",
            ),
            (
                "static inline u32 sde_hw_ctl_read_ctl_layers(struct sde_hw_ctl *ctx, int index)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 ctl_top;\n"
                "\n"
                "\tif (!ctx) {\n",
                "static inline u32 sde_hw_ctl_read_ctl_layers(struct sde_hw_ctl *ctx, int index)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 ctl_top;\n"
                "\n"
                "\tif (!ctx || index < LM_0 || index >= LM_MAX) {\n",
            ),
            (
                "\tswitch (blk) {\n"
                "\tcase SDE_HW_BLK_MERGE_3D:\n"
                "\t\treturn (SDE_REG_READ(c, CTL_MERGE_3D_ACTIVE) &\n"
                "\t\t\tBIT(index - MERGE_3D_0)) ? true : false;\n"
                "\tcase SDE_HW_BLK_DSC:\n"
                "\t\treturn (SDE_REG_READ(c, CTL_DSC_ACTIVE) &\n"
                "\t\t\tBIT(index - DSC_0)) ? true : false;\n"
                "\tcase SDE_HW_BLK_WB:\n"
                "\t\treturn (SDE_REG_READ(c, CTL_WB_ACTIVE) &\n"
                "\t\t\tBIT(index - WB_0)) ? true : false;\n"
                "\tcase SDE_HW_BLK_CDM:\n"
                "\t\treturn (SDE_REG_READ(c, CTL_CDM_ACTIVE) &\n"
                "\t\t\tBIT(index - CDM_0)) ? true : false;\n"
                "\tcase SDE_HW_BLK_INTF:\n"
                "\t\treturn (SDE_REG_READ(c, CTL_INTF_ACTIVE) &\n"
                "\t\t\tBIT(index - INTF_0)) ? true : false;\n",
                "\tswitch (blk) {\n"
                "\tcase SDE_HW_BLK_MERGE_3D:\n"
                "\t\tif (index < MERGE_3D_0 || index >= MERGE_3D_MAX)\n"
                "\t\t\treturn false;\n"
                "\t\treturn (SDE_REG_READ(c, CTL_MERGE_3D_ACTIVE) &\n"
                "\t\t\tBIT(index - MERGE_3D_0)) ? true : false;\n"
                "\tcase SDE_HW_BLK_DSC:\n"
                "\t\tif (index < DSC_0 || index >= DSC_MAX)\n"
                "\t\t\treturn false;\n"
                "\t\treturn (SDE_REG_READ(c, CTL_DSC_ACTIVE) &\n"
                "\t\t\tBIT(index - DSC_0)) ? true : false;\n"
                "\tcase SDE_HW_BLK_WB:\n"
                "\t\tif (index < WB_0 || index >= WB_MAX)\n"
                "\t\t\treturn false;\n"
                "\t\treturn (SDE_REG_READ(c, CTL_WB_ACTIVE) &\n"
                "\t\t\tBIT(index - WB_0)) ? true : false;\n"
                "\tcase SDE_HW_BLK_CDM:\n"
                "\t\tif (index < CDM_0 || index >= CDM_MAX)\n"
                "\t\t\treturn false;\n"
                "\t\treturn (SDE_REG_READ(c, CTL_CDM_ACTIVE) &\n"
                "\t\t\tBIT(index - CDM_0)) ? true : false;\n"
                "\tcase SDE_HW_BLK_INTF:\n"
                "\t\tif (index < INTF_0 || index >= INTF_MAX)\n"
                "\t\t\treturn false;\n"
                "\t\treturn (SDE_REG_READ(c, CTL_INTF_ACTIVE) &\n"
                "\t\t\tBIT(index - INTF_0)) ? true : false;\n",
            ),
        ],
    )

    # =========================================================================
    # 19. techpack/display/msm/sde/sde_hw_dspp.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_dspp.c",
        "/* COS17_R8_W2A_SDE_HW_DSPP_FIX */",
        "sde_hw_dspp.c guard cfg->sblk NULL before registering subblock dump ranges",
        [
            (
                "\tif ((cfg->sblk->ltm.id == SDE_DSPP_LTM) && cfg->sblk->ltm.base) {\n"
                "\t\tsde_dbg_reg_register_dump_range(SDE_DBG_NAME, \"LTM\",\n"
                "\t\t\t\tc->hw.blk_off + cfg->sblk->ltm.base,\n"
                "\t\t\t\tc->hw.blk_off + cfg->sblk->ltm.base + 0xC4,\n"
                "\t\t\t\tc->hw.xin_id);\n"
                "\t}\n"
                "\n"
                "\tif ((cfg->sblk->rc.id == SDE_DSPP_RC) && cfg->sblk->rc.base) {\n"
                "\t\tsnprintf(buf, ARRAY_SIZE(buf), \"%s_%d\", \"rc\", c->idx - DSPP_0);\n"
                "\t\tsde_dbg_reg_register_dump_range(SDE_DBG_NAME, buf,\n"
                "\t\t\t\tc->hw.blk_off + cfg->sblk->rc.base,\n"
                "\t\t\t\tc->hw.blk_off + cfg->sblk->rc.base +\n"
                "\t\t\t\tcfg->sblk->rc.len, c->hw.xin_id);\n"
                "\t}\n"
                "\n"
                "\tif ((cfg->sblk->spr.id == SDE_DSPP_SPR) && cfg->sblk->spr.base) {\n"
                "\t\tsnprintf(buf, ARRAY_SIZE(buf), \"%s_%d\", \"spr\", c->idx - DSPP_0);\n"
                "\t\tsde_dbg_reg_register_dump_range(SDE_DBG_NAME, buf,\n"
                "\t\t\t\tc->hw.blk_off + cfg->sblk->spr.base,\n"
                "\t\t\t\tc->hw.blk_off + cfg->sblk->spr.base +\n"
                "\t\t\t\tcfg->sblk->spr.len, c->hw.xin_id);\n"
                "\t}\n"
                "\n"
                "\tif ((cfg->sblk->demura.id == SDE_DSPP_DEMURA) &&\n"
                "\t\t\tcfg->sblk->demura.base) {\n"
                "\t\tsnprintf(buf, ARRAY_SIZE(buf), \"%s_%d\", \"demura\",\n"
                "\t\t\t\tc->idx - DSPP_0);\n"
                "\t\tsde_dbg_reg_register_dump_range(SDE_DBG_NAME, buf,\n"
                "\t\t\t\tc->hw.blk_off + cfg->sblk->demura.base,\n"
                "\t\t\t\tc->hw.blk_off + cfg->sblk->demura.base +\n"
                "\t\t\t\tcfg->sblk->demura.len, c->hw.xin_id);\n"
                "\t}\n",
                "\tif (cfg->sblk) { /* COS17_R8_W2A_SDE_HW_DSPP_FIX */\n"
                "\t\tif ((cfg->sblk->ltm.id == SDE_DSPP_LTM) && cfg->sblk->ltm.base) {\n"
                "\t\t\tsde_dbg_reg_register_dump_range(SDE_DBG_NAME, \"LTM\",\n"
                "\t\t\t\t\tc->hw.blk_off + cfg->sblk->ltm.base,\n"
                "\t\t\t\t\tc->hw.blk_off + cfg->sblk->ltm.base + 0xC4,\n"
                "\t\t\t\t\tc->hw.xin_id);\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((cfg->sblk->rc.id == SDE_DSPP_RC) && cfg->sblk->rc.base) {\n"
                "\t\t\tsnprintf(buf, ARRAY_SIZE(buf), \"%s_%d\", \"rc\", c->idx - DSPP_0);\n"
                "\t\t\tsde_dbg_reg_register_dump_range(SDE_DBG_NAME, buf,\n"
                "\t\t\t\t\tc->hw.blk_off + cfg->sblk->rc.base,\n"
                "\t\t\t\t\tc->hw.blk_off + cfg->sblk->rc.base +\n"
                "\t\t\t\t\tcfg->sblk->rc.len, c->hw.xin_id);\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((cfg->sblk->spr.id == SDE_DSPP_SPR) && cfg->sblk->spr.base) {\n"
                "\t\t\tsnprintf(buf, ARRAY_SIZE(buf), \"%s_%d\", \"spr\", c->idx - DSPP_0);\n"
                "\t\t\tsde_dbg_reg_register_dump_range(SDE_DBG_NAME, buf,\n"
                "\t\t\t\t\tc->hw.blk_off + cfg->sblk->spr.base,\n"
                "\t\t\t\t\tc->hw.blk_off + cfg->sblk->spr.base +\n"
                "\t\t\t\t\tcfg->sblk->spr.len, c->hw.xin_id);\n"
                "\t\t}\n"
                "\n"
                "\t\tif ((cfg->sblk->demura.id == SDE_DSPP_DEMURA) &&\n"
                "\t\t\t\tcfg->sblk->demura.base) {\n"
                "\t\t\tsnprintf(buf, ARRAY_SIZE(buf), \"%s_%d\", \"demura\",\n"
                "\t\t\t\t\tc->idx - DSPP_0);\n"
                "\t\t\tsde_dbg_reg_register_dump_range(SDE_DBG_NAME, buf,\n"
                "\t\t\t\t\tc->hw.blk_off + cfg->sblk->demura.base,\n"
                "\t\t\t\t\tc->hw.blk_off + cfg->sblk->demura.base +\n"
                "\t\t\t\t\tcfg->sblk->demura.len, c->hw.xin_id);\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 20. techpack/display/msm/sde/sde_hw_interrupts.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_interrupts.c",
        "/* COS17_R8_W2A_SDE_HW_INTERRUPTS_FIX */",
        "sde_hw_interrupts.c NULL intr guard, 7x reg_idx off-by-one OOB fixes, and mdss_count check",
        [
            (
                "static int sde_hw_intr_irqidx_lookup(struct sde_hw_intr *intr,\n"
                "\tenum sde_intr_type intr_type, u32 instance_idx)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tfor (i = 0; i < intr->sde_irq_map_size; i++) {\n",
                "static int sde_hw_intr_irqidx_lookup(struct sde_hw_intr *intr,\n"
                "\tenum sde_intr_type intr_type, u32 instance_idx)\n"
                "{\n"
                "\tint i; /* COS17_R8_W2A_SDE_HW_INTERRUPTS_FIX */\n"
                "\n"
                "\tif (!intr)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < intr->sde_irq_map_size; i++) {\n",
            ),
            (
                "\tirq = &intr->sde_irq_map[irq_idx];\n"
                "\treg_idx = irq->reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx > intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treg = &intr->sde_irq_tbl[reg_idx];\n"
                "\n"
                "\tcache_irq_mask = intr->cache_irq_mask[reg_idx];\n"
                "\tif (cache_irq_mask & irq->irq_mask) {\n",
                "\tirq = &intr->sde_irq_map[irq_idx];\n"
                "\treg_idx = irq->reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx >= intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treg = &intr->sde_irq_tbl[reg_idx];\n"
                "\n"
                "\tcache_irq_mask = intr->cache_irq_mask[reg_idx];\n"
                "\tif (cache_irq_mask & irq->irq_mask) {\n",
            ),
            (
                "\tirq = &intr->sde_irq_map[irq_idx];\n"
                "\treg_idx = irq->reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx > intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treg = &intr->sde_irq_tbl[reg_idx];\n"
                "\n"
                "\tcache_irq_mask = intr->cache_irq_mask[reg_idx];\n"
                "\tif ((cache_irq_mask & irq->irq_mask) == 0) {\n",
                "\tirq = &intr->sde_irq_map[irq_idx];\n"
                "\treg_idx = irq->reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx >= intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treg = &intr->sde_irq_tbl[reg_idx];\n"
                "\n"
                "\tcache_irq_mask = intr->cache_irq_mask[reg_idx];\n"
                "\tif ((cache_irq_mask & irq->irq_mask) == 0) {\n",
            ),
            (
                "\treg_idx = intr->sde_irq_map[irq_idx].reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx > intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tSDE_REG_WRITE(&intr->hw, intr->sde_irq_tbl[reg_idx].clr_off,\n"
                "\t\t\tirq_mask);\n",
                "\treg_idx = intr->sde_irq_map[irq_idx].reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx >= intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tSDE_REG_WRITE(&intr->hw, intr->sde_irq_tbl[reg_idx].clr_off,\n"
                "\t\t\tirq_mask);\n",
            ),
            (
                "\treg_idx = intr->sde_irq_map[irq_idx].reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx > intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tSDE_REG_WRITE(&intr->hw, intr->sde_irq_tbl[reg_idx].clr_off,\n"
                "\t\t\tintr->sde_irq_map[irq_idx].irq_mask);\n",
                "\treg_idx = intr->sde_irq_map[irq_idx].reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx >= intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tSDE_REG_WRITE(&intr->hw, intr->sde_irq_tbl[reg_idx].clr_off,\n"
                "\t\t\tintr->sde_irq_map[irq_idx].irq_mask);\n",
            ),
            (
                "\treg_idx = intr->sde_irq_map[irq_idx].reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx > intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tintr_status = SDE_REG_READ(&intr->hw,\n"
                "\t\t\tintr->sde_irq_tbl[reg_idx].status_off) &\n"
                "\t\t\t\t\tintr->sde_irq_map[irq_idx].irq_mask;\n",
                "\treg_idx = intr->sde_irq_map[irq_idx].reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx >= intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tintr_status = SDE_REG_READ(&intr->hw,\n"
                "\t\t\tintr->sde_irq_tbl[reg_idx].status_off) &\n"
                "\t\t\t\t\tintr->sde_irq_map[irq_idx].irq_mask;\n",
            ),
            (
                "\treg_idx = intr->sde_irq_map[irq_idx].reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx > intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&intr->irq_lock, irq_flags);\n"
                "\n"
                "\tintr_status = SDE_REG_READ(&intr->hw,\n",
                "\treg_idx = intr->sde_irq_map[irq_idx].reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx >= intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&intr->irq_lock, irq_flags);\n"
                "\n"
                "\tintr_status = SDE_REG_READ(&intr->hw,\n",
            ),
            (
                "\treg_idx = intr->sde_irq_map[irq_idx].reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx > intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&intr->irq_lock, irq_flags);\n"
                "\tintr_status = SDE_REG_READ(&intr->hw,\n",
                "\treg_idx = intr->sde_irq_map[irq_idx].reg_idx;\n"
                "\tif (reg_idx < 0 || reg_idx >= intr->sde_irq_size) {\n"
                "\t\tpr_err(\"invalid irq reg:%d irq:%d\\n\", reg_idx, irq_idx);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&intr->irq_lock, irq_flags);\n"
                "\tintr_status = SDE_REG_READ(&intr->hw,\n",
            ),
            (
                "\tif (!m || !addr || !hw || m->mdp_count == 0)\n"
                "\t\treturn NULL;\n",
                "\tif (!m || !addr || !hw || m->mdp_count == 0 || m->mdss_count == 0)\n"
                "\t\treturn NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 21. techpack/display/msm/sde/sde_hw_intf.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_intf.c",
        "/* COS17_R8_W2A_SDE_HW_INTF_FIX */",
        "sde_hw_intf.c AVR div-by-zero/underflow and MISR/TE NULL-order fixes",
        [
            (
                "\tmin_fps = avr_params->min_fps;\n"
                "\tdefault_fps = avr_params->default_fps;\n"
                "\tdiff_fps = default_fps - min_fps;\n",
                "\tmin_fps = avr_params->min_fps; /* COS17_R8_W2A_SDE_HW_INTF_FIX */\n"
                "\tdefault_fps = avr_params->default_fps;\n"
                "\tif (!min_fps || default_fps < min_fps)\n"
                "\t\treturn -EINVAL;\n"
                "\tdiff_fps = default_fps - min_fps;\n",
            ),
            (
                "static int sde_hw_intf_collect_misr(struct sde_hw_intf *intf, bool nonblock,\n"
                "\t\t u32 *misr_value)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &intf->hw;\n"
                "\tu32 ctrl = 0;\n"
                "\n"
                "\tif (!misr_value)\n"
                "\t\treturn -EINVAL;\n",
                "static int sde_hw_intf_collect_misr(struct sde_hw_intf *intf, bool nonblock,\n"
                "\t\t u32 *misr_value)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 ctrl = 0;\n"
                "\n"
                "\tif (!intf || !misr_value)\n"
                "\t\treturn -EINVAL;\n"
                "\tc = &intf->hw;\n",
            ),
            (
                "\tspinlock_t tearcheck_spinlock;\n"
                "\n"
                "\tif (!intf)\n"
                "\t\treturn -EINVAL;\n",
                "\tspinlock_t tearcheck_spinlock;\n"
                "\n"
                "\tif (!intf || !te)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "static int sde_hw_intf_v1_check_and_reset_tearcheck(struct sde_hw_intf *intf,\n"
                "\t\tstruct intf_tear_status *status)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &intf->hw;\n"
                "\tu32 start_pos;\n"
                "\n"
                "\tif (!intf || !status)\n"
                "\t\treturn -EINVAL;\n",
                "static int sde_hw_intf_v1_check_and_reset_tearcheck(struct sde_hw_intf *intf,\n"
                "\t\tstruct intf_tear_status *status)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 start_pos;\n"
                "\n"
                "\tif (!intf || !status)\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )
