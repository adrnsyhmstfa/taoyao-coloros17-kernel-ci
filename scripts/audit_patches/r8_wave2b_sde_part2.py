"""Round 8 Wave 2B deep semantic kernel audit: SDE Part 2 (25 compiled .c files under techpack/display/msm/sde/).

Audited 25/25 files:
- 22 files patched below (genuine NULL derefs, OOB reads/writes, DMA buffer overflows,
  memory/refcount/pm_runtime leaks, UAFs, divide-by-zero, unsigned underflows,
  positive ERR_PTR, IS_ERR vs NULL mismatches, race on uninitialized kthread_work,
  swapped/missing format arguments, loop variable clobbering, and typo overwrites).
- 3 files audited clean:
  - techpack/display/msm/sde/sde_hw_lm.c
  - techpack/display/msm/sde/sde_hw_uidle.c
  - techpack/display/msm/sde/sde_reg_dma.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 8 Wave 2B SDE Part 2 audit fixes."""
    # =========================================================================
    # 1. techpack/display/msm/sde/sde_hw_pingpong.c
    #    - Guard NULL pp in sde_hw_pp_{setup,reset}_3d_merge_mode
    #    - Fix c leak on _sde_pp_merge_3d_init failure & merge_3d leak on blk_init_error
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_pingpong.c",
        "/* COS17_R8_W2B_SDE_HW_PINGPONG_FIX */",
        "sde_hw_pingpong.c NULL guards and error-path memory leak fixes",
        [
            (
                "static void sde_hw_pp_setup_3d_merge_mode(struct sde_hw_pingpong *pp,\n"
                "\t\t\t\t\tenum sde_3d_blend_mode cfg)\n"
                "{\n"
                "\tif (pp->merge_3d && pp->merge_3d->ops.setup_blend_mode)\n"
                "\t\tpp->merge_3d->ops.setup_blend_mode(pp->merge_3d, cfg);\n"
                "}\n"
                "\n"
                "static void sde_hw_pp_reset_3d_merge_mode(struct sde_hw_pingpong *pp)\n"
                "{\n"
                "\tif (pp->merge_3d && pp->merge_3d->ops.reset_blend_mode)\n"
                "\t\tpp->merge_3d->ops.reset_blend_mode(pp->merge_3d);\n"
                "}\n",
                "static void sde_hw_pp_setup_3d_merge_mode(struct sde_hw_pingpong *pp,\n"
                "\t\t\t\t\tenum sde_3d_blend_mode cfg)\n"
                "{\n"
                "\t/* COS17_R8_W2B_SDE_HW_PINGPONG_FIX */\n"
                "\tif (pp && pp->merge_3d && pp->merge_3d->ops.setup_blend_mode)\n"
                "\t\tpp->merge_3d->ops.setup_blend_mode(pp->merge_3d, cfg);\n"
                "}\n"
                "\n"
                "static void sde_hw_pp_reset_3d_merge_mode(struct sde_hw_pingpong *pp)\n"
                "{\n"
                "\tif (pp && pp->merge_3d && pp->merge_3d->ops.reset_blend_mode)\n"
                "\t\tpp->merge_3d->ops.reset_blend_mode(pp->merge_3d);\n"
                "}\n",
            ),
            (
                "\tif (test_bit(SDE_PINGPONG_MERGE_3D, &cfg->features)) {\n"
                "\t\tc->merge_3d = _sde_pp_merge_3d_init(cfg->merge_3d_id, addr, m);\n"
                "\t\t\tif (IS_ERR(c->merge_3d)) {\n"
                "\t\t\t\tSDE_ERROR(\"invalid merge_3d block %d\\n\", idx);\n"
                "\t\t\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t\t\t}\n"
                "\t}\n",
                "\tif (test_bit(SDE_PINGPONG_MERGE_3D, &cfg->features)) {\n"
                "\t\tc->merge_3d = _sde_pp_merge_3d_init(cfg->merge_3d_id, addr, m);\n"
                "\t\tif (IS_ERR(c->merge_3d)) {\n"
                "\t\t\tSDE_ERROR(\"invalid merge_3d block %d\\n\", idx);\n"
                "\t\t\trc = PTR_ERR(c->merge_3d);\n"
                "\t\t\tkfree(c);\n"
                "\t\t\treturn ERR_PTR(rc);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "blk_init_error:\n"
                "\tkzfree(c);\n"
                "\n"
                "\treturn ERR_PTR(rc);\n",
                "blk_init_error:\n"
                "\tkfree(c->merge_3d);\n"
                "\tkzfree(c);\n"
                "\n"
                "\treturn ERR_PTR(rc);\n",
            ),
        ],
    )

    # =========================================================================
    # 2. techpack/display/msm/sde/sde_hw_qdss.c
    #    - Fix NULL deref: check !hw_qdss before taking &hw_qdss->hw
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_qdss.c",
        "/* COS17_R8_W2B_SDE_HW_QDSS_FIX */",
        "sde_hw_qdss.c check hw_qdss before taking &hw_qdss->hw",
        [
            (
                "static void sde_hw_qdss_enable_qdss_events(struct sde_hw_qdss *hw_qdss,\n"
                "\t\t\t\t\t\t\tbool enable)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &hw_qdss->hw;\n"
                "\tu32 val;\n"
                "\n"
                "\tval = enable ? 0x100 : 0;\n"
                "\n"
                "\tif (c)\n"
                "\t\tSDE_REG_WRITE(c, QDSS_CONFIG, val);\n"
                "}\n",
                "static void sde_hw_qdss_enable_qdss_events(struct sde_hw_qdss *hw_qdss,\n"
                "\t\t\t\t\t\t\tbool enable)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 val;\n"
                "\n"
                "\t/* COS17_R8_W2B_SDE_HW_QDSS_FIX */\n"
                "\tif (!hw_qdss)\n"
                "\t\treturn;\n"
                "\n"
                "\tc = &hw_qdss->hw;\n"
                "\tval = enable ? 0x100 : 0;\n"
                "\tSDE_REG_WRITE(c, QDSS_CONFIG, val);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 3. techpack/display/msm/sde/sde_hw_rc.c
    #    - Fix u64->u32 truncation check on cfg_param_07 & u32 underflow on displayv - cfg_param_02
    #    - Guard rc.idx < ARRAY_SIZE(rc_state), !hw_cfg->payload, last_roi_list/last_rc_mask_cfg
    #    - Fix missing format arg `rc` in 2 SDE_ERROR calls
    #    - Bound cfg_param_08 <= RC_DATA_SIZE_MAX in sde_hw_rc_setup_data_ahb
    #    - Fix last_roi_list leak on second kzalloc failure in sde_hw_rc_init
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_rc.c",
        "/* COS17_R8_W2B_SDE_HW_RC_FIX */",
        "sde_hw_rc.c bounds, underflow, NULL, format-arg, and leak fixes",
        [
            (
                "\tif (cfg_param_07 > hw_dspp->cap->sblk->rc.mem_total_size) {\n"
                "\t\tSDE_ERROR(\"invalid cfg_param_07:%d\\n\", cfg_param_07);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\t/* COS17_R8_W2B_SDE_HW_RC_FIX */\n"
                "\tif (rc_mask_cfg->cfg_param_07 >\n"
                "\t\t\thw_dspp->cap->sblk->rc.mem_total_size) {\n"
                "\t\tSDE_ERROR(\"invalid cfg_param_07:%llu\\n\",\n"
                "\t\t\t\trc_mask_cfg->cfg_param_07);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (r2_enable) {\n"
                "\t\tif ((hw_cfg->displayv - cfg_param_02) < 1) {\n"
                "\t\t\tSDE_ERROR(\"invalid max cfg_param_02:%d\\n\",\n"
                "\t\t\t\t\tcfg_param_02);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\tif (r2_enable) {\n"
                "\t\tif (cfg_param_02 >= hw_cfg->displayv) {\n"
                "\t\t\tSDE_ERROR(\"invalid max cfg_param_02:%d\\n\",\n"
                "\t\t\t\t\tcfg_param_02);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!hw_dspp || !hw_cfg) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hw_cfg->len != sizeof(struct sde_drm_roi_v1)) {\n"
                "\t\tSDE_ERROR(\"invalid payload size\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc_mask_cfg = RC_STATE(hw_dspp).last_rc_mask_cfg;\n"
                "\tmask_programmed = RC_STATE(hw_dspp).mask_programmed;\n"
                "\n"
                "\t/* early return when there is no mask in memory */\n"
                "\tif (!mask_programmed || !rc_mask_cfg) {\n"
                "\t\tSDE_DEBUG(\"no previous rc mask programmed\\n\");\n"
                "\t\treturn SDE_HW_RC_PU_SKIP_OP;\n"
                "\t}\n"
                "\n"
                "\trc = sde_hw_rc_check_mask_cfg(hw_dspp, hw_cfg, rc_mask_cfg);\n",
                "\tif (!hw_dspp || !hw_dspp->cap || !hw_dspp->cap->sblk ||\n"
                "\t\t\thw_dspp->cap->sblk->rc.idx >= ARRAY_SIZE(rc_state) ||\n"
                "\t\t\t!hw_cfg) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!hw_cfg->payload ||\n"
                "\t\t\thw_cfg->len != sizeof(struct sde_drm_roi_v1)) {\n"
                "\t\tSDE_ERROR(\"invalid payload size\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc_mask_cfg = RC_STATE(hw_dspp).last_rc_mask_cfg;\n"
                "\tmask_programmed = RC_STATE(hw_dspp).mask_programmed;\n"
                "\n"
                "\t/* early return when there is no mask in memory */\n"
                "\tif (!mask_programmed || !rc_mask_cfg) {\n"
                "\t\tSDE_DEBUG(\"no previous rc mask programmed\\n\");\n"
                "\t\treturn SDE_HW_RC_PU_SKIP_OP;\n"
                "\t}\n"
                "\n"
                "\trc = sde_hw_rc_check_mask_cfg(hw_dspp, hw_cfg, rc_mask_cfg);\n",
            ),
            (
                "\tif (!hw_dspp || !hw_cfg) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hw_cfg->len != sizeof(struct sde_drm_roi_v1)) {\n"
                "\t\tSDE_ERROR(\"invalid payload size\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc_mask_cfg = RC_STATE(hw_dspp).last_rc_mask_cfg;\n"
                "\tmask_programmed = RC_STATE(hw_dspp).mask_programmed;\n"
                "\n"
                "\t/* early return when there is no mask in memory */\n"
                "\tif (!mask_programmed || !rc_mask_cfg) {\n"
                "\t\tSDE_DEBUG(\"no previous rc mask programmed\\n\");\n"
                "\t\treturn SDE_HW_RC_PU_SKIP_OP;\n"
                "\t}\n"
                "\n"
                "\troi_list = hw_cfg->payload;\n",
                "\tif (!hw_dspp || !hw_dspp->cap || !hw_dspp->cap->sblk ||\n"
                "\t\t\thw_dspp->cap->sblk->rc.idx >= ARRAY_SIZE(rc_state) ||\n"
                "\t\t\t!hw_cfg) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!hw_cfg->payload ||\n"
                "\t\t\thw_cfg->len != sizeof(struct sde_drm_roi_v1)) {\n"
                "\t\tSDE_ERROR(\"invalid payload size\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc_mask_cfg = RC_STATE(hw_dspp).last_rc_mask_cfg;\n"
                "\tmask_programmed = RC_STATE(hw_dspp).mask_programmed;\n"
                "\n"
                "\t/* early return when there is no mask in memory */\n"
                "\tif (!mask_programmed || !rc_mask_cfg) {\n"
                "\t\tSDE_DEBUG(\"no previous rc mask programmed\\n\");\n"
                "\t\treturn SDE_HW_RC_PU_SKIP_OP;\n"
                "\t}\n"
                "\n"
                "\troi_list = hw_cfg->payload;\n",
            ),
            (
                "\trc = _sde_hw_rc_get_merge_mode(hw_cfg, &merge_mode);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"invalid merge_mode, rc:%d\\n\");\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_hw_rc_get_param_rb(rc_mask_cfg, &rc_roi, &param_r,\n"
                "\t\t\t&param_b);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"invalid roi, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tparam_a = rc_mask_cfg->cfg_param_03;\n"
                "\trc = _sde_hw_rc_program_enable_bits(hw_dspp, rc_mask_cfg,\n"
                "\t\t\tparam_a, param_b, merge_mode, &rc_roi);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"failed to program enable bits, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(RC_STATE(hw_dspp).last_roi_list,\n"
                "\t\t\troi_list, sizeof(struct msm_roi_list));\n"
                "\tRC_STATE(hw_dspp).roi_programmed = true;\n",
                "\trc = _sde_hw_rc_get_merge_mode(hw_cfg, &merge_mode);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"invalid merge_mode, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_hw_rc_get_param_rb(rc_mask_cfg, &rc_roi, &param_r,\n"
                "\t\t\t&param_b);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"invalid roi, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tparam_a = rc_mask_cfg->cfg_param_03;\n"
                "\trc = _sde_hw_rc_program_enable_bits(hw_dspp, rc_mask_cfg,\n"
                "\t\t\tparam_a, param_b, merge_mode, &rc_roi);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"failed to program enable bits, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tif (RC_STATE(hw_dspp).last_roi_list) {\n"
                "\t\tmemcpy(RC_STATE(hw_dspp).last_roi_list,\n"
                "\t\t\t\troi_list, sizeof(struct msm_roi_list));\n"
                "\t\tRC_STATE(hw_dspp).roi_programmed = true;\n"
                "\t}\n",
            ),
            (
                "\tif (!hw_dspp || !hw_cfg) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif ((hw_cfg->len == 0 && hw_cfg->payload == NULL)) {\n"
                "\t\tSDE_DEBUG(\"rc feature disabled\\n\");\n"
                "\n"
                "\t\t_sde_hw_rc_reg_write(hw_dspp, SDE_HW_RC_REG1, 0);\n"
                "\n"
                "\t\tmemset(RC_STATE(hw_dspp).last_rc_mask_cfg, 0,\n"
                "\t\t\t\tsizeof(struct drm_msm_rc_mask_cfg));\n"
                "\t\tRC_STATE(hw_dspp).mask_programmed = false;\n"
                "\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (hw_cfg->len != sizeof(struct drm_msm_rc_mask_cfg) ||\n"
                "\t\t\t!hw_cfg->payload) {\n"
                "\t\tSDE_ERROR(\"invalid payload\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc_mask_cfg = hw_cfg->payload;\n"
                "\tlast_roi_list = RC_STATE(hw_dspp).last_roi_list;\n"
                "\troi_programmed = RC_STATE(hw_dspp).roi_programmed;\n"
                "\n"
                "\tif (!roi_programmed) {\n"
                "\t\tSDE_DEBUG(\"full frame update\\n\");\n"
                "\t\tmemset(&merged_roi, 0, sizeof(struct sde_rect));\n"
                "\t} else {\n"
                "\t\tSDE_DEBUG(\"partial frame update\\n\");\n"
                "\t\tsde_kms_rect_merge_rectangles(last_roi_list, &merged_roi);\n"
                "\t}\n"
                "\n"
                "\trc = _sde_hw_rc_get_ajusted_roi(hw_cfg, &merged_roi, &rc_roi);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"failed to get adjusted roi, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_hw_rc_get_merge_mode(hw_cfg, &merge_mode);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"invalid merge_mode, rc:%d\\n\");\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_hw_rc_program_roi(hw_dspp, rc_mask_cfg,\n"
                "\t\t\tmerge_mode, &rc_roi);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"unable to program rc roi, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_hw_rc_program_data_offset(hw_dspp, rc_mask_cfg);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"unable to program data offsets, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(RC_STATE(hw_dspp).last_rc_mask_cfg, rc_mask_cfg,\n"
                "\t\t\tsizeof(struct drm_msm_rc_mask_cfg));\n"
                "\tRC_STATE(hw_dspp).mask_programmed = true;\n",
                "\tif (!hw_dspp || !hw_dspp->cap || !hw_dspp->cap->sblk ||\n"
                "\t\t\thw_dspp->cap->sblk->rc.idx >= ARRAY_SIZE(rc_state) ||\n"
                "\t\t\t!hw_cfg) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif ((hw_cfg->len == 0 && hw_cfg->payload == NULL)) {\n"
                "\t\tSDE_DEBUG(\"rc feature disabled\\n\");\n"
                "\n"
                "\t\t_sde_hw_rc_reg_write(hw_dspp, SDE_HW_RC_REG1, 0);\n"
                "\n"
                "\t\tif (RC_STATE(hw_dspp).last_rc_mask_cfg)\n"
                "\t\t\tmemset(RC_STATE(hw_dspp).last_rc_mask_cfg, 0,\n"
                "\t\t\t\t\tsizeof(struct drm_msm_rc_mask_cfg));\n"
                "\t\tRC_STATE(hw_dspp).mask_programmed = false;\n"
                "\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (hw_cfg->len != sizeof(struct drm_msm_rc_mask_cfg) ||\n"
                "\t\t\t!hw_cfg->payload) {\n"
                "\t\tSDE_ERROR(\"invalid payload\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc_mask_cfg = hw_cfg->payload;\n"
                "\tlast_roi_list = RC_STATE(hw_dspp).last_roi_list;\n"
                "\troi_programmed = RC_STATE(hw_dspp).roi_programmed;\n"
                "\n"
                "\tif (!roi_programmed || !last_roi_list) {\n"
                "\t\tSDE_DEBUG(\"full frame update\\n\");\n"
                "\t\tmemset(&merged_roi, 0, sizeof(struct sde_rect));\n"
                "\t} else {\n"
                "\t\tSDE_DEBUG(\"partial frame update\\n\");\n"
                "\t\tsde_kms_rect_merge_rectangles(last_roi_list, &merged_roi);\n"
                "\t}\n"
                "\n"
                "\trc = _sde_hw_rc_get_ajusted_roi(hw_cfg, &merged_roi, &rc_roi);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"failed to get adjusted roi, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_hw_rc_get_merge_mode(hw_cfg, &merge_mode);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"invalid merge_mode, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_hw_rc_program_roi(hw_dspp, rc_mask_cfg,\n"
                "\t\t\tmerge_mode, &rc_roi);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"unable to program rc roi, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_hw_rc_program_data_offset(hw_dspp, rc_mask_cfg);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"unable to program data offsets, rc:%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tif (RC_STATE(hw_dspp).last_rc_mask_cfg) {\n"
                "\t\tmemcpy(RC_STATE(hw_dspp).last_rc_mask_cfg, rc_mask_cfg,\n"
                "\t\t\t\tsizeof(struct drm_msm_rc_mask_cfg));\n"
                "\t\tRC_STATE(hw_dspp).mask_programmed = true;\n"
                "\t}\n",
            ),
            (
                "\tcfg_param_07 = rc_mask_cfg->cfg_param_07;\n"
                "\tSDE_DEBUG(\"cfg_param_07:%u\\n\", cfg_param_07);\n"
                "\n"
                "\tfor (i = 0; i < rc_mask_cfg->cfg_param_08; i++) {\n",
                "\tif (rc_mask_cfg->cfg_param_08 > RC_DATA_SIZE_MAX) {\n"
                "\t\tSDE_ERROR(\"invalid cfg_param_08:%u\\n\",\n"
                "\t\t\t\trc_mask_cfg->cfg_param_08);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcfg_param_07 = rc_mask_cfg->cfg_param_07;\n"
                "\tSDE_DEBUG(\"cfg_param_07:%u\\n\", cfg_param_07);\n"
                "\n"
                "\tfor (i = 0; i < rc_mask_cfg->cfg_param_08; i++) {\n",
            ),
            (
                "int sde_hw_rc_init(struct sde_hw_dspp *hw_dspp)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tRC_STATE(hw_dspp).last_roi_list = kzalloc(\n"
                "\t\t\tsizeof(struct msm_roi_list), GFP_KERNEL);\n"
                "\tif (!RC_STATE(hw_dspp).last_roi_list)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tRC_STATE(hw_dspp).last_rc_mask_cfg = kzalloc(\n"
                "\t\t\tsizeof(struct drm_msm_rc_mask_cfg), GFP_KERNEL);\n"
                "\tif (!RC_STATE(hw_dspp).last_rc_mask_cfg)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\treturn rc;\n"
                "}\n",
                "int sde_hw_rc_init(struct sde_hw_dspp *hw_dspp)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!hw_dspp || !hw_dspp->cap || !hw_dspp->cap->sblk ||\n"
                "\t\t\thw_dspp->cap->sblk->rc.idx >= ARRAY_SIZE(rc_state))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tRC_STATE(hw_dspp).last_roi_list = kzalloc(\n"
                "\t\t\tsizeof(struct msm_roi_list), GFP_KERNEL);\n"
                "\tif (!RC_STATE(hw_dspp).last_roi_list)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tRC_STATE(hw_dspp).last_rc_mask_cfg = kzalloc(\n"
                "\t\t\tsizeof(struct drm_msm_rc_mask_cfg), GFP_KERNEL);\n"
                "\tif (!RC_STATE(hw_dspp).last_rc_mask_cfg) {\n"
                "\t\tkfree(RC_STATE(hw_dspp).last_roi_list);\n"
                "\t\tRC_STATE(hw_dspp).last_roi_list = NULL;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 4. techpack/display/msm/sde/sde_hw_reg_dma_v1.c
    #    - Fix 12B DMA buffer overflow in validate_blk_lut_write (3 trailing NO_OPs)
    #    - Fix u32 addition overflow in validate_write_reg (check data_size before add)
    #    - Fix 4B DMA buffer overflow in validate_last_cmd (writes 2 DWORDs, not 1)
    #    - Fix init_v1 leak + ERR_PTR left in last_cmd_buf_{db,sb} (preserve AHB fallback)
    #    - Guard init_v2 last_command_sb behind kick_off_v1 active
    #    - Fix reset_v1 / last_cmd_v1 / last_cmd_sb_v2 CTL_0..CTL_MAX bounds
    #    - Clear vaddr/iova on msm_gem_get_vaddr failure in sde_reg_dma_aspace_cb_locked
    #    - Fix PTR_ERR(NULL)==0 in alloc_reg_dma_buf_v1
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_reg_dma_v1.c",
        "/* COS17_R8_W2B_SDE_HW_REG_DMA_V1_FIX */",
        "sde_hw_reg_dma_v1.c DMA buffer overflow, CTL bounds, ERR_PTR, and cleanup fixes",
        [
            (
                "static int validate_blk_lut_write(struct sde_reg_dma_setup_ops_cfg *cfg)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\trc = validate_write_reg(cfg);\n"
                "\tif (rc)\n"
                "\t\treturn rc;\n",
                "static int validate_blk_lut_write(struct sde_reg_dma_setup_ops_cfg *cfg)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\t/* COS17_R8_W2B_SDE_HW_REG_DMA_V1_FIX */\n"
                "\trc = validate_write_reg(cfg);\n"
                "\tif (rc)\n"
                "\t\treturn rc;\n"
                "\n"
                "\tif (BUFFER_SPACE_LEFT(cfg) <\n"
                "\t\t\tops_mem_size[cfg->ops] + cfg->data_size +\n"
                "\t\t\tsizeof(u32) * 3) {\n"
                "\t\tDRM_ERROR(\"lut buffer is full sz %u needs %zu bytes\\n\",\n"
                "\t\t\t\tBUFFER_SPACE_LEFT(cfg),\n"
                "\t\t\t\tops_mem_size[cfg->ops] + cfg->data_size +\n"
                "\t\t\t\tsizeof(u32) * 3);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "static int validate_write_reg(struct sde_reg_dma_setup_ops_cfg *cfg)\n"
                "{\n"
                "\tu32 remain_len, write_len;\n"
                "\n"
                "\tremain_len = BUFFER_SPACE_LEFT(cfg);\n"
                "\twrite_len = ops_mem_size[cfg->ops] + cfg->data_size;\n"
                "\tif (remain_len < write_len) {\n"
                "\t\tDRM_ERROR(\"buffer is full sz %d needs %d bytes\\n\",\n"
                "\t\t\t\tremain_len, write_len);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!cfg->data) {\n"
                "\t\tDRM_ERROR(\"invalid data %pK size %d exp sz %d\\n\", cfg->data,\n"
                "\t\t\tcfg->data_size, write_len);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif ((SIZE_DWORD(cfg->data_size)) > MAX_DWORDS_SZ ||\n"
                "\t    NOT_WORD_ALIGNED(cfg->data_size)) {\n"
                "\t\tDRM_ERROR(\"Invalid data size %d max %zd align %x\\n\",\n"
                "\t\t\tcfg->data_size, (size_t)MAX_DWORDS_SZ,\n"
                "\t\t\tNOT_WORD_ALIGNED(cfg->data_size));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "static int validate_write_reg(struct sde_reg_dma_setup_ops_cfg *cfg)\n"
                "{\n"
                "\tu32 remain_len, write_len;\n"
                "\n"
                "\tif ((SIZE_DWORD(cfg->data_size)) > MAX_DWORDS_SZ ||\n"
                "\t    NOT_WORD_ALIGNED(cfg->data_size)) {\n"
                "\t\tDRM_ERROR(\"Invalid data size %d max %zd align %x\\n\",\n"
                "\t\t\tcfg->data_size, (size_t)MAX_DWORDS_SZ,\n"
                "\t\t\tNOT_WORD_ALIGNED(cfg->data_size));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tremain_len = BUFFER_SPACE_LEFT(cfg);\n"
                "\twrite_len = ops_mem_size[cfg->ops] + cfg->data_size;\n"
                "\tif (remain_len < write_len) {\n"
                "\t\tDRM_ERROR(\"buffer is full sz %d needs %d bytes\\n\",\n"
                "\t\t\t\tremain_len, write_len);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!cfg->data) {\n"
                "\t\tDRM_ERROR(\"invalid data %pK size %d exp sz %d\\n\", cfg->data,\n"
                "\t\t\tcfg->data_size, write_len);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = CTL_0; i < CTL_MAX; i++) {\n"
                "\t\tif (!last_cmd_buf_db[i]) {\n"
                "\t\t\tlast_cmd_buf_db[i] =\n"
                "\t\t\t    alloc_reg_dma_buf_v1(REG_DMA_HEADERS_BUFFER_SZ);\n"
                "\t\t\tif (IS_ERR_OR_NULL(last_cmd_buf_db[i])) {\n"
                "\t\t\t\t/*\n"
                "\t\t\t\t * This will allow reg dma to fall back to\n"
                "\t\t\t\t * AHB domain\n"
                "\t\t\t\t */\n"
                "\t\t\t\tpr_info(\"Failed to allocate reg dma, ret:%lu\\n\",\n"
                "\t\t\t\t\t\tPTR_ERR(last_cmd_buf_db[i]));\n"
                "\t\t\t\treturn 0;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (!last_cmd_buf_sb[i]) {\n"
                "\t\t\tlast_cmd_buf_sb[i] =\n"
                "\t\t\t    alloc_reg_dma_buf_v1(REG_DMA_HEADERS_BUFFER_SZ);\n"
                "\t\t\tif (IS_ERR_OR_NULL(last_cmd_buf_sb[i])) {\n"
                "\t\t\t\t/*\n"
                "\t\t\t\t * This will allow reg dma to fall back to\n"
                "\t\t\t\t * AHB domain\n"
                "\t\t\t\t */\n"
                "\t\t\t\tpr_info(\"Failed to allocate reg dma, ret:%lu\\n\",\n"
                "\t\t\t\t\t\tPTR_ERR(last_cmd_buf_sb[i]));\n"
                "\t\t\t\treturn 0;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (rc) {\n"
                "\t\tfor (i = 0; i < CTL_MAX; i++) {\n"
                "\t\t\tif (!last_cmd_buf_db[i])\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tdealloc_reg_dma_v1(last_cmd_buf_db[i]);\n"
                "\t\t\tlast_cmd_buf_db[i] = NULL;\n"
                "\t\t}\n"
                "\t\tfor (i = 0; i < CTL_MAX; i++) {\n"
                "\t\t\tif (!last_cmd_buf_sb[i])\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tdealloc_reg_dma_v1(last_cmd_buf_sb[i]);\n"
                "\t\t\tlast_cmd_buf_sb[i] = NULL;\n"
                "\t\t}\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tfor (i = CTL_0; i < CTL_MAX; i++) {\n"
                "\t\tif (!last_cmd_buf_db[i]) {\n"
                "\t\t\tlast_cmd_buf_db[i] =\n"
                "\t\t\t    alloc_reg_dma_buf_v1(REG_DMA_HEADERS_BUFFER_SZ);\n"
                "\t\t\tif (IS_ERR_OR_NULL(last_cmd_buf_db[i])) {\n"
                "\t\t\t\t/*\n"
                "\t\t\t\t * This will allow reg dma to fall back to\n"
                "\t\t\t\t * AHB domain\n"
                "\t\t\t\t */\n"
                "\t\t\t\tpr_info(\"Failed to allocate reg dma, ret:%ld\\n\",\n"
                "\t\t\t\t\t\tPTR_ERR(last_cmd_buf_db[i]));\n"
                "\t\t\t\tlast_cmd_buf_db[i] = NULL;\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (!last_cmd_buf_sb[i]) {\n"
                "\t\t\tlast_cmd_buf_sb[i] =\n"
                "\t\t\t    alloc_reg_dma_buf_v1(REG_DMA_HEADERS_BUFFER_SZ);\n"
                "\t\t\tif (IS_ERR_OR_NULL(last_cmd_buf_sb[i])) {\n"
                "\t\t\t\t/*\n"
                "\t\t\t\t * This will allow reg dma to fall back to\n"
                "\t\t\t\t * AHB domain\n"
                "\t\t\t\t */\n"
                "\t\t\t\tpr_info(\"Failed to allocate reg dma, ret:%ld\\n\",\n"
                "\t\t\t\t\t\tPTR_ERR(last_cmd_buf_sb[i]));\n"
                "\t\t\t\tlast_cmd_buf_sb[i] = NULL;\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (rc) {\n"
                "\t\tfor (i = 0; i < CTL_MAX; i++) {\n"
                "\t\t\tif (!last_cmd_buf_db[i])\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tdealloc_reg_dma_v1(last_cmd_buf_db[i]);\n"
                "\t\t\tlast_cmd_buf_db[i] = NULL;\n"
                "\t\t}\n"
                "\t\tfor (i = 0; i < CTL_MAX; i++) {\n"
                "\t\t\tif (!last_cmd_buf_sb[i])\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tdealloc_reg_dma_v1(last_cmd_buf_sb[i]);\n"
                "\t\t\tlast_cmd_buf_sb[i] = NULL;\n"
                "\t\t}\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\tif (cfg->caps->reg_dma_blks[REG_DMA_TYPE_SB].valid == true)\n"
                "\t\treg_dma->ops.last_command_sb = last_cmd_sb_v2;\n",
                "\tif (cfg->caps->reg_dma_blks[REG_DMA_TYPE_SB].valid == true &&\n"
                "\t\t\treg_dma->ops.kick_off == kick_off_v1)\n"
                "\t\treg_dma->ops.last_command_sb = last_cmd_sb_v2;\n",
            ),
            (
                "\tif (!ctl || ctl->idx > CTL_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid ctl %pK ctl idx %d\\n\",\n"
                "\t\t\tctl, ((ctl) ? ctl->idx : 0));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!ctl || ctl->idx < CTL_0 || ctl->idx >= CTL_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid ctl %pK ctl idx %d\\n\",\n"
                "\t\t\tctl, ((ctl) ? ctl->idx : 0));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\t\tdma_buf->vaddr = msm_gem_get_vaddr(dma_buf->buf);\n"
                "\t\tif (IS_ERR_OR_NULL(dma_buf->vaddr)) {\n"
                "\t\t\tDRM_ERROR(\"failed to get va rc %d\\n\", rc);\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
                "\t\tdma_buf->vaddr = msm_gem_get_vaddr(dma_buf->buf);\n"
                "\t\tif (IS_ERR_OR_NULL(dma_buf->vaddr)) {\n"
                "\t\t\tDRM_ERROR(\"failed to get va rc %ld\\n\",\n"
                "\t\t\t\t\tPTR_ERR(dma_buf->vaddr));\n"
                "\t\t\tdma_buf->vaddr = NULL;\n"
                "\t\t\tdma_buf->iova = 0;\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
            ),
            (
                "\t} else if (IS_ERR_OR_NULL(aspace)) {\n"
                "\t\trc = PTR_ERR(aspace);\n"
                "\t\taspace = NULL;\n"
                "\t\tDRM_ERROR(\"failed to get aspace %d\", rc);\n"
                "\t\tgoto free_gem;\n",
                "\t} else if (IS_ERR_OR_NULL(aspace)) {\n"
                "\t\trc = aspace ? PTR_ERR(aspace) : -EINVAL;\n"
                "\t\taspace = NULL;\n"
                "\t\tDRM_ERROR(\"failed to get aspace %d\", rc);\n"
                "\t\tgoto free_gem;\n",
            ),
            (
                "static int validate_last_cmd(struct sde_reg_dma_setup_ops_cfg *cfg)\n"
                "{\n"
                "\tu32 remain_len, write_len;\n"
                "\n"
                "\tremain_len = BUFFER_SPACE_LEFT(cfg);\n"
                "\twrite_len = sizeof(u32);\n",
                "static int validate_last_cmd(struct sde_reg_dma_setup_ops_cfg *cfg)\n"
                "{\n"
                "\tu32 remain_len, write_len;\n"
                "\n"
                "\tremain_len = BUFFER_SPACE_LEFT(cfg);\n"
                "\twrite_len = sizeof(u32) * 2;\n",
            ),
            (
                "static int last_cmd_v1(struct sde_hw_ctl *ctl, enum sde_reg_dma_queue q,\n"
                "\t\tenum sde_reg_dma_last_cmd_mode mode)\n"
                "{\n"
                "\tstruct sde_reg_dma_setup_ops_cfg cfg;\n"
                "\tstruct sde_reg_dma_kickoff_cfg kick_off;\n"
                "\tstruct sde_hw_blk_reg_map hw;\n"
                "\tu32 val;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctl || ctl->idx >= CTL_MAX || q >= DMA_CTL_QUEUE_MAX) {\n",
                "static int last_cmd_v1(struct sde_hw_ctl *ctl, enum sde_reg_dma_queue q,\n"
                "\t\tenum sde_reg_dma_last_cmd_mode mode)\n"
                "{\n"
                "\tstruct sde_reg_dma_setup_ops_cfg cfg;\n"
                "\tstruct sde_reg_dma_kickoff_cfg kick_off;\n"
                "\tstruct sde_hw_blk_reg_map hw;\n"
                "\tu32 val;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!ctl || ctl->idx < CTL_0 || ctl->idx >= CTL_MAX ||\n"
                "\t\t\tq >= DMA_CTL_QUEUE_MAX) {\n",
            ),
            (
                "static int last_cmd_sb_v2(struct sde_hw_ctl *ctl, enum sde_reg_dma_queue q,\n"
                "\t\tenum sde_reg_dma_last_cmd_mode mode)\n"
                "{\n"
                "\tstruct sde_reg_dma_setup_ops_cfg cfg;\n"
                "\tstruct sde_reg_dma_kickoff_cfg kick_off;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctl || ctl->idx >= CTL_MAX || q >= DMA_CTL_QUEUE_MAX) {\n",
                "static int last_cmd_sb_v2(struct sde_hw_ctl *ctl, enum sde_reg_dma_queue q,\n"
                "\t\tenum sde_reg_dma_last_cmd_mode mode)\n"
                "{\n"
                "\tstruct sde_reg_dma_setup_ops_cfg cfg;\n"
                "\tstruct sde_reg_dma_kickoff_cfg kick_off;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!ctl || ctl->idx < CTL_0 || ctl->idx >= CTL_MAX ||\n"
                "\t\t\tq >= DMA_CTL_QUEUE_MAX) {\n",
            ),
        ],
    )

    # =========================================================================
    # 5. techpack/display/msm/sde/sde_hw_reg_dma_v1_color_proc.c
    #    - Clear *buf = NULL on alloc_reg_dma_buf failure (no ERR_PTR left in global tables)
    #    - Guard signed feature < 0 in init_{dspp,sspp,ltm}_op_*; check rc in reg_dmav2_init_dspp_op_v4
    #    - Fix reg_dmav1_get_dspp_blk (!num_of_mixers, DSPP_0..DSPP_MAX, num_of_mixers<=DSPP_MAX, !*blk)
    #    - Fix vlutv18 disable loop using dspp_list[index]
    #    - Fix reg_dmav1_setup_rc_datav1 missing rc arg, !payload NULL deref, cfg_param_08 OOB/overflow
    #    - Fix deref-before-NULL-check in pccv4, hsicv17, sixzonev17, vig_gamutv5, vig_igcv6, vig_gamutv61
    #    - Fix reg_dmav1_setup_vig_igc_common missing return -EINVAL on bad len & `&&`->`&` bank toggle
    #    - Fix scaler3_lut NULL+offset pointer arithmetic & scaler3lite_lut / vig_qseed3 NULL guards
    #    - Fix reg_dma_ltm_check OOB (`ctx->idx >= DSPP_MAX` vs LTM_MAX), get_ltm_blk NULL/OOB
    #    - Guard displayh/displayv <= 1 before sde_ltm_get_phase_info & memset(&phase) in ltm_vlutv1
    #    - Fix _perform_sbdma_kickoff bounds/format, spr_pu_cfgv1 x2<x1
    #    - Fix demurav1 shift UB (depth>8), divide-by-zero, cfg3 `=`->`|=`, missing return on bad len
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_reg_dma_v1_color_proc.c",
        "/* COS17_R8_W2B_SDE_HW_REG_DMA_V1_COLOR_PROC_FIX */",
        "sde_hw_reg_dma_v1_color_proc.c OOB, NULL, ERR_PTR, div0, shift-UB, and logic fixes",
        [
            (
                "\t*buf = dma_ops->alloc_reg_dma_buf(size);\n"
                "\tif (IS_ERR_OR_NULL(*buf))\n"
                "\t\treturn -EINVAL;\n",
                "\t/* COS17_R8_W2B_SDE_HW_REG_DMA_V1_COLOR_PROC_FIX */\n"
                "\t*buf = dma_ops->alloc_reg_dma_buf(size);\n"
                "\tif (IS_ERR_OR_NULL(*buf)) {\n"
                "\t\t*buf = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (feature >= SDE_DSPP_MAX || idx >= DSPP_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid feature %x max %x dspp idx %x max %xd\\n\",\n"
                "\t\t\tfeature, SDE_DSPP_MAX, idx, DSPP_MAX);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tif (feature < 0 || feature >= SDE_DSPP_MAX || idx >= DSPP_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid feature %x max %x dspp idx %x max %xd\\n\",\n"
                "\t\t\tfeature, SDE_DSPP_MAX, idx, DSPP_MAX);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\t*num_of_mixers = 0;\n"
                "\n"
                "\tif (hw_cfg == NULL) {\n"
                "\t\tDRM_ERROR(\"Invalid sde_hw_cp_cfg structure provided\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hw_cfg->dspp == NULL) {\n"
                "\t\tDRM_ERROR(\"Invalid sde_hw_dspp structure provided in hw_cfg\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (blk == NULL) {\n"
                "\t\tDRM_ERROR(\"Invalid payload provided\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (curr_dspp >= DSPP_MAX) {\n"
                "\t\tDRM_ERROR(\"Invalid current dspp idx %d\", curr_dspp);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* Treat first dspp as master to simplify setup */\n"
                "\tdspp = hw_cfg->dspp[0];\n"
                "\tif(!dspp) {\n"
                "\t\tDRM_ERROR(\"Invalid dspp NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hw_cfg->broadcast_disabled) {\n"
                "\t\t*blk = dspp_mapping[curr_dspp];\n"
                "\t\t(*num_of_mixers)++;\n"
                "\t} else if (curr_dspp != dspp->idx) {\n"
                "\t\tDRM_DEBUG_DRIVER(\"Slave DSPP instance %d\\n\", dspp->idx);\n"
                "\t\trc = -EALREADY;\n"
                "\t} else {\n"
                "\t\tu32 i;\n"
                "\n"
                "\t\tfor (i = 0 ; i < hw_cfg->num_of_mixers; i++) {\n"
                "\t\t\tdspp = hw_cfg->dspp[i];\n"
                "\t\t\tif (!dspp) {\n"
                "\t\t\t\tDRM_ERROR(\"Invalid dspp NULL\");\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tif (dspp->idx >= DSPP_MAX) {\n"
                "\t\t\t\tDRM_ERROR(\"Invalid dspp idx %d\", dspp->idx);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\t*blk |= dspp_mapping[dspp->idx];\n"
                "\t\t\t(*num_of_mixers)++;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (!rc && !blk) {\n",
                "\tif (!num_of_mixers)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t*num_of_mixers = 0;\n"
                "\n"
                "\tif (hw_cfg == NULL) {\n"
                "\t\tDRM_ERROR(\"Invalid sde_hw_cp_cfg structure provided\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hw_cfg->dspp == NULL) {\n"
                "\t\tDRM_ERROR(\"Invalid sde_hw_dspp structure provided in hw_cfg\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (blk == NULL) {\n"
                "\t\tDRM_ERROR(\"Invalid payload provided\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (curr_dspp < DSPP_0 || curr_dspp >= DSPP_MAX) {\n"
                "\t\tDRM_ERROR(\"Invalid current dspp idx %d\", curr_dspp);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* Treat first dspp as master to simplify setup */\n"
                "\tdspp = hw_cfg->dspp[0];\n"
                "\tif (!dspp) {\n"
                "\t\tDRM_ERROR(\"Invalid dspp NULL\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hw_cfg->broadcast_disabled) {\n"
                "\t\t*blk = dspp_mapping[curr_dspp];\n"
                "\t\t(*num_of_mixers)++;\n"
                "\t} else if (curr_dspp != dspp->idx) {\n"
                "\t\tDRM_DEBUG_DRIVER(\"Slave DSPP instance %d\\n\", dspp->idx);\n"
                "\t\trc = -EALREADY;\n"
                "\t} else if (hw_cfg->num_of_mixers > DSPP_MAX) {\n"
                "\t\tDRM_ERROR(\"Invalid num_of_mixers %u\\n\",\n"
                "\t\t\t\thw_cfg->num_of_mixers);\n"
                "\t\trc = -EINVAL;\n"
                "\t} else {\n"
                "\t\tu32 i;\n"
                "\n"
                "\t\tfor (i = 0; i < hw_cfg->num_of_mixers; i++) {\n"
                "\t\t\tdspp = hw_cfg->dspp[i];\n"
                "\t\t\tif (!dspp) {\n"
                "\t\t\t\tDRM_ERROR(\"Invalid dspp NULL\");\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tif (dspp->idx < DSPP_0 || dspp->idx >= DSPP_MAX) {\n"
                "\t\t\t\tDRM_ERROR(\"Invalid dspp idx %d\", dspp->idx);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\t*blk |= dspp_mapping[dspp->idx];\n"
                "\t\t\t(*num_of_mixers)++;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (!rc && !*blk) {\n",
            ),
            (
                "\t\tfor (index = 0; index < num_of_mixers; index++) {\n"
                "\t\t\tdspp = hw_cfg->dspp[index];\n"
                "\t\t\tSDE_REG_WRITE(&dspp->hw, dspp->cap->sblk->hist.base +\n"
                "\t\t\t\t\tPA_LUTV_DSPP_CTRL_OFF, 0);\n"
                "\t\t}\n",
                "\t\tfor (index = 0; index < num_of_mixers; index++) {\n"
                "\t\t\tdspp = dspp_list[index];\n"
                "\t\t\tSDE_REG_WRITE(&dspp->hw, dspp->cap->sblk->hist.base +\n"
                "\t\t\t\t\tPA_LUTV_DSPP_CTRL_OFF, 0);\n"
                "\t\t}\n",
            ),
            (
                "\trc = reg_dma_dspp_check(ctx, cfg, RC_DATA);\n"
                "\tif (rc) {\n"
                "\t\tDRM_ERROR(\"invalid dma dspp check rc = %d\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hw_cfg->len != sizeof(struct drm_msm_rc_mask_cfg)) {\n"
                "\t\tDRM_ERROR(\"invalid size of payload len %d exp %zd\\n\",\n"
                "\t\t\t  hw_cfg->len, sizeof(struct drm_msm_rc_mask_cfg));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc_mask_cfg = hw_cfg->payload;\n"
                "\tbuf_sz = rc_mask_cfg->cfg_param_08 * 2 * sizeof(u32);\n",
                "\trc = reg_dma_dspp_check(ctx, cfg, RC_DATA);\n"
                "\tif (rc) {\n"
                "\t\tDRM_ERROR(\"invalid dma dspp check rc = %d\\n\", rc);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!hw_cfg->payload ||\n"
                "\t\t\thw_cfg->len != sizeof(struct drm_msm_rc_mask_cfg)) {\n"
                "\t\tDRM_ERROR(\"invalid size of payload len %d exp %zd\\n\",\n"
                "\t\t\t  hw_cfg->len, sizeof(struct drm_msm_rc_mask_cfg));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trc_mask_cfg = hw_cfg->payload;\n"
                "\tif (!rc_mask_cfg->cfg_param_08 ||\n"
                "\t\t\trc_mask_cfg->cfg_param_08 > RC_DATA_SIZE_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid rc data count %u\\n\",\n"
                "\t\t\t\trc_mask_cfg->cfg_param_08);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tbuf_sz = rc_mask_cfg->cfg_param_08 * 2 * sizeof(u32);\n",
            ),
            (
                "void reg_dmav1_setup_dspp_pccv4(struct sde_hw_dspp *ctx, void *cfg)\n"
                "{\n"
                "\tstruct drm_msm_pcc *pcc_cfg;\n"
                "\tstruct sde_hw_cp_cfg *hw_cfg = cfg;\n"
                "\n"
                "\tif (hw_cfg->payload) {\n",
                "void reg_dmav1_setup_dspp_pccv4(struct sde_hw_dspp *ctx, void *cfg)\n"
                "{\n"
                "\tstruct drm_msm_pcc *pcc_cfg;\n"
                "\tstruct sde_hw_cp_cfg *hw_cfg = cfg;\n"
                "\n"
                "\tif (!hw_cfg)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (hw_cfg->payload) {\n",
            ),
            (
                "\topcode = SDE_REG_READ(&ctx->hw, ctx->cap->sblk->hsic.base);\n"
                "\n"
                "\trc = reg_dma_dspp_check(ctx, cfg, HSIC);\n"
                "\tif (rc)\n"
                "\t\treturn;\n",
                "\trc = reg_dma_dspp_check(ctx, cfg, HSIC);\n"
                "\tif (rc)\n"
                "\t\treturn;\n"
                "\n"
                "\topcode = SDE_REG_READ(&ctx->hw, ctx->cap->sblk->hsic.base);\n",
            ),
            (
                "\topcode = SDE_REG_READ(&ctx->hw, ctx->cap->sblk->hsic.base);\n"
                "\n"
                "\trc = reg_dma_dspp_check(ctx, cfg, SIX_ZONE);\n"
                "\tif (rc)\n"
                "\t\treturn;\n",
                "\trc = reg_dma_dspp_check(ctx, cfg, SIX_ZONE);\n"
                "\tif (rc)\n"
                "\t\treturn;\n"
                "\n"
                "\topcode = SDE_REG_READ(&ctx->hw, ctx->cap->sblk->hsic.base);\n",
            ),
            (
                "\tif (feature >= SDE_SSPP_MAX || idx >= SSPP_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid feature %x max %x sspp idx %x max %xd\\n\",\n"
                "\t\t\tfeature, SDE_SSPP_MAX, idx, SSPP_MAX);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tif (feature < 0 || feature >= SDE_SSPP_MAX || idx >= SSPP_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid feature %x max %x sspp idx %x max %xd\\n\",\n"
                "\t\t\tfeature, SDE_SSPP_MAX, idx, SSPP_MAX);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\tstruct sde_reg_dma_kickoff_cfg kick_off;\n"
                "\tu32 gamut_base = ctx->cap->sblk->gamut_blk.base - REG_DMA_VIG_SWI_DIFF;\n"
                "\tbool use_2nd_memory = false;\n"
                "\tenum sde_sspp_multirect_index idx = SDE_SSPP_RECT_0;\n"
                "\n"
                "\trc = reg_dma_sspp_check(ctx, cfg, GAMUT, idx);\n"
                "\tif (rc)\n"
                "\t\treturn;\n",
                "\tstruct sde_reg_dma_kickoff_cfg kick_off;\n"
                "\tu32 gamut_base;\n"
                "\tbool use_2nd_memory = false;\n"
                "\tenum sde_sspp_multirect_index idx = SDE_SSPP_RECT_0;\n"
                "\n"
                "\trc = reg_dma_sspp_check(ctx, cfg, GAMUT, idx);\n"
                "\tif (rc)\n"
                "\t\treturn;\n"
                "\n"
                "\tgamut_base = ctx->cap->sblk->gamut_blk.base - REG_DMA_VIG_SWI_DIFF;\n",
            ),
            (
                "\tif (hw_cfg->len != sizeof(struct drm_msm_igc_lut)) {\n"
                "\t\tDRM_ERROR(\"invalid size of payload len %d exp %zd\\n\",\n"
                "\t\t\t\thw_cfg->len, sizeof(struct drm_msm_igc_lut));\n"
                "\t}\n"
                "\n"
                "\tdata = kvzalloc(VIG_1D_LUT_IGC_LEN * sizeof(u32), GFP_KERNEL);\n"
                "\tif (!data)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\treg = SDE_REG_READ(&ctx->hw, ctx->cap->sblk->igc_blk[0].base);\n"
                "\tlut_enable = (reg >> 8) & BIT(0);\n"
                "\tlut_sel = (reg >> 9) & BIT(0);\n"
                "\t/* select LUT table (0 or 1) when 1D LUT is in active mode */\n"
                "\tif (lut_enable)\n"
                "\t\tlut_sel = (~lut_sel) && BIT(0);\n",
                "\tif (hw_cfg->len != sizeof(struct drm_msm_igc_lut)) {\n"
                "\t\tDRM_ERROR(\"invalid size of payload len %d exp %zd\\n\",\n"
                "\t\t\t\thw_cfg->len, sizeof(struct drm_msm_igc_lut));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdata = kvzalloc(VIG_1D_LUT_IGC_LEN * sizeof(u32), GFP_KERNEL);\n"
                "\tif (!data)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\treg = SDE_REG_READ(&ctx->hw, ctx->cap->sblk->igc_blk[0].base);\n"
                "\tlut_enable = (reg >> 8) & BIT(0);\n"
                "\tlut_sel = (reg >> 9) & BIT(0);\n"
                "\t/* select LUT table (0 or 1) when 1D LUT is in active mode */\n"
                "\tif (lut_enable)\n"
                "\t\tlut_sel = (~lut_sel) & BIT(0);\n",
            ),
            (
                "\tstruct sde_hw_cp_cfg *hw_cfg = cfg;\n"
                "\tu32 igc_base = ctx->cap->sblk->igc_blk[0].base - REG_DMA_VIG_SWI_DIFF;\n"
                "\tenum sde_sspp_multirect_index idx = SDE_SSPP_RECT_0;\n"
                "\tstruct drm_msm_igc_lut *igc_lut;\n"
                "\tstruct sde_reg_dma_setup_ops_cfg dma_write_cfg;\n"
                "\n"
                "\trc = reg_dma_sspp_check(ctx, hw_cfg, IGC, idx);\n"
                "\tif (rc)\n"
                "\t\treturn;\n",
                "\tstruct sde_hw_cp_cfg *hw_cfg = cfg;\n"
                "\tu32 igc_base;\n"
                "\tenum sde_sspp_multirect_index idx = SDE_SSPP_RECT_0;\n"
                "\tstruct drm_msm_igc_lut *igc_lut;\n"
                "\tstruct sde_reg_dma_setup_ops_cfg dma_write_cfg;\n"
                "\n"
                "\trc = reg_dma_sspp_check(ctx, hw_cfg, IGC, idx);\n"
                "\tif (rc)\n"
                "\t\treturn;\n"
                "\n"
                "\tigc_base = ctx->cap->sblk->igc_blk[0].base - REG_DMA_VIG_SWI_DIFF;\n",
            ),
            (
                "\tdma_ops = sde_reg_dma_get_ops();\n"
                "\tlut_flags = (unsigned long) scaler3_cfg->lut_flag;\n"
                "\tif (test_bit(QSEED3_COEF_LUT_DIR_BIT, &lut_flags) &&\n"
                "\t\t(scaler3_cfg->dir_len == QSEED3_DIR_LUT_SIZE)) {\n"
                "\t\tlut[0] = scaler3_cfg->dir_lut;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_Y_CIR_BIT, &lut_flags) &&\n"
                "\t\t(scaler3_cfg->y_rgb_cir_lut_idx < QSEED3_CIRCULAR_LUTS) &&\n"
                "\t\t(scaler3_cfg->cir_len == QSEED3_CIR_LUT_SIZE)) {\n"
                "\t\tlut[1] = scaler3_cfg->cir_lut +\n"
                "\t\t\tscaler3_cfg->y_rgb_cir_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_UV_CIR_BIT, &lut_flags) &&\n"
                "\t\t(scaler3_cfg->uv_cir_lut_idx < QSEED3_CIRCULAR_LUTS) &&\n"
                "\t\t(scaler3_cfg->cir_len == QSEED3_CIR_LUT_SIZE)) {\n"
                "\t\tlut[2] = scaler3_cfg->cir_lut +\n"
                "\t\t\tscaler3_cfg->uv_cir_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_Y_SEP_BIT, &lut_flags) &&\n"
                "\t\t(scaler3_cfg->y_rgb_sep_lut_idx < QSEED3_SEPARABLE_LUTS) &&\n"
                "\t\t(scaler3_cfg->sep_len == QSEED3_SEP_LUT_SIZE)) {\n"
                "\t\tlut[3] = scaler3_cfg->sep_lut +\n"
                "\t\t\tscaler3_cfg->y_rgb_sep_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_UV_SEP_BIT, &lut_flags) &&\n"
                "\t\t(scaler3_cfg->uv_sep_lut_idx < QSEED3_SEPARABLE_LUTS) &&\n"
                "\t\t(scaler3_cfg->sep_len == QSEED3_SEP_LUT_SIZE)) {\n"
                "\t\tlut[4] = scaler3_cfg->sep_lut +\n"
                "\t\t\tscaler3_cfg->uv_sep_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n",
                "\tif (!buf || !scaler3_cfg)\n"
                "\t\treturn;\n"
                "\n"
                "\tdma_ops = sde_reg_dma_get_ops();\n"
                "\tif (IS_ERR_OR_NULL(dma_ops))\n"
                "\t\treturn;\n"
                "\tlut_flags = (unsigned long) scaler3_cfg->lut_flag;\n"
                "\tif (test_bit(QSEED3_COEF_LUT_DIR_BIT, &lut_flags) &&\n"
                "\t\tscaler3_cfg->dir_lut &&\n"
                "\t\t(scaler3_cfg->dir_len == QSEED3_DIR_LUT_SIZE)) {\n"
                "\t\tlut[0] = scaler3_cfg->dir_lut;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_Y_CIR_BIT, &lut_flags) &&\n"
                "\t\tscaler3_cfg->cir_lut &&\n"
                "\t\t(scaler3_cfg->y_rgb_cir_lut_idx < QSEED3_CIRCULAR_LUTS) &&\n"
                "\t\t(scaler3_cfg->cir_len == QSEED3_CIR_LUT_SIZE)) {\n"
                "\t\tlut[1] = scaler3_cfg->cir_lut +\n"
                "\t\t\tscaler3_cfg->y_rgb_cir_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_UV_CIR_BIT, &lut_flags) &&\n"
                "\t\tscaler3_cfg->cir_lut &&\n"
                "\t\t(scaler3_cfg->uv_cir_lut_idx < QSEED3_CIRCULAR_LUTS) &&\n"
                "\t\t(scaler3_cfg->cir_len == QSEED3_CIR_LUT_SIZE)) {\n"
                "\t\tlut[2] = scaler3_cfg->cir_lut +\n"
                "\t\t\tscaler3_cfg->uv_cir_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_Y_SEP_BIT, &lut_flags) &&\n"
                "\t\tscaler3_cfg->sep_lut &&\n"
                "\t\t(scaler3_cfg->y_rgb_sep_lut_idx < QSEED3_SEPARABLE_LUTS) &&\n"
                "\t\t(scaler3_cfg->sep_len == QSEED3_SEP_LUT_SIZE)) {\n"
                "\t\tlut[3] = scaler3_cfg->sep_lut +\n"
                "\t\t\tscaler3_cfg->y_rgb_sep_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_UV_SEP_BIT, &lut_flags) &&\n"
                "\t\tscaler3_cfg->sep_lut &&\n"
                "\t\t(scaler3_cfg->uv_sep_lut_idx < QSEED3_SEPARABLE_LUTS) &&\n"
                "\t\t(scaler3_cfg->sep_len == QSEED3_SEP_LUT_SIZE)) {\n"
                "\t\tlut[4] = scaler3_cfg->sep_lut +\n"
                "\t\t\tscaler3_cfg->uv_sep_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n",
            ),
            (
                "\t/* destination scaler case */\n"
                "\tif (!scaler3_cfg->sep_lut)\n"
                "\t\treturn;\n"
                "\n"
                "\tdma_ops = sde_reg_dma_get_ops();\n",
                "\t/* destination scaler case */\n"
                "\tif (!buf || !scaler3_cfg || !scaler3_cfg->sep_lut)\n"
                "\t\treturn;\n"
                "\n"
                "\tdma_ops = sde_reg_dma_get_ops();\n"
                "\tif (IS_ERR_OR_NULL(dma_ops))\n"
                "\t\treturn;\n",
            ),
            (
                "\tctx->ops.setup_scaler_lut(&dma_write_cfg, scaler3_cfg, offset);\n",
                "\tif (ctx->ops.setup_scaler_lut)\n"
                "\t\tctx->ops.setup_scaler_lut(&dma_write_cfg, scaler3_cfg, offset);\n",
            ),
            (
                "\tif (feature >= SDE_LTM_MAX || idx >= LTM_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid feature %x max %x ltm idx %x max %xd\\n\",\n"
                "\t\t\tfeature, SDE_LTM_MAX, idx, LTM_MAX);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tif (feature < 0 || feature >= SDE_LTM_MAX || idx >= LTM_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid feature %x max %x ltm idx %x max %xd\\n\",\n"
                "\t\t\tfeature, SDE_LTM_MAX, idx, LTM_MAX);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\tif (!hw_cfg->ctl || ctx->idx >= DSPP_MAX ||\n"
                "\t\tfeature >= REG_DMA_FEATURES_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid ctl %pK dspp idx %d feature %d\\n\",\n"
                "\t\t\thw_cfg->ctl, ctx->idx, feature);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!ltm_buf[feature][ctx->idx]) {\n",
                "\tif (!hw_cfg->ctl || (enum sde_ltm)ctx->idx >= LTM_MAX ||\n"
                "\t\tfeature >= REG_DMA_FEATURES_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid ctl %pK dspp idx %d feature %d\\n\",\n"
                "\t\t\thw_cfg->ctl, ctx->idx, feature);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!ltm_buf[feature][ctx->idx]) {\n",
            ),
            (
                "\tif (idx >= LTM_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid ltm idx %d\\n\", idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tnum_mixers = hw_cfg->num_of_mixers;\n"
                "\thw_lm = hw_cfg->mixer_info;\n"
                "\tif (num_mixers == 1) {\n"
                "\t\t*blk = ltm_mapping[idx];\n"
                "\t\tdspp_idx[0] = (enum sde_ltm)(hw_cfg->dspp[0]->idx);\n"
                "\t} else if (num_mixers == 2) {\n"
                "\t\tif (hw_lm->cfg.right_mixer) {\n"
                "\t\t\tDRM_DEBUG_DRIVER(\"slave LTM instance\\n\");\n"
                "\t\t\treturn -EALREADY;\n"
                "\t\t}\n"
                "\t\t*blk = 0;\n"
                "\t\tfor (i = 0; i < num_mixers; i++) {\n"
                "\t\t\tif (hw_cfg->dspp[i] && (i < LTM_MAX)) {\n"
                "\t\t\t\tdspp_idx[i] =\n"
                "\t\t\t\t\t(enum sde_ltm)(hw_cfg->dspp[i]->idx);\n"
                "\t\t\t\t*blk |= ltm_mapping[dspp_idx[i]];\n"
                "\t\t\t} else {\n"
                "\t\t\t\tDRM_ERROR(\"invalid dspp = %pK, i = %d\\n\",\n"
                "\t\t\t\t\thw_cfg->dspp[i], i);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t}\n",
                "\tif (!hw_cfg || !dspp_idx || !blk || idx >= LTM_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid ltm idx %d\\n\", idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tnum_mixers = hw_cfg->num_of_mixers;\n"
                "\thw_lm = hw_cfg->mixer_info;\n"
                "\tif (num_mixers == 1) {\n"
                "\t\tif (!hw_cfg->dspp[0] ||\n"
                "\t\t\t\t(enum sde_ltm)hw_cfg->dspp[0]->idx >= LTM_MAX) {\n"
                "\t\t\tDRM_ERROR(\"invalid dspp0 for LTM\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\t*blk = ltm_mapping[idx];\n"
                "\t\tdspp_idx[0] = (enum sde_ltm)(hw_cfg->dspp[0]->idx);\n"
                "\t} else if (num_mixers == 2) {\n"
                "\t\tif (!hw_lm) {\n"
                "\t\t\tDRM_ERROR(\"invalid mixer_info for LTM\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tif (hw_lm->cfg.right_mixer) {\n"
                "\t\t\tDRM_DEBUG_DRIVER(\"slave LTM instance\\n\");\n"
                "\t\t\treturn -EALREADY;\n"
                "\t\t}\n"
                "\t\t*blk = 0;\n"
                "\t\tfor (i = 0; i < num_mixers; i++) {\n"
                "\t\t\tif (hw_cfg->dspp[i] && (i < LTM_MAX) &&\n"
                "\t\t\t\t\t(enum sde_ltm)hw_cfg->dspp[i]->idx < LTM_MAX) {\n"
                "\t\t\t\tdspp_idx[i] =\n"
                "\t\t\t\t\t(enum sde_ltm)(hw_cfg->dspp[i]->idx);\n"
                "\t\t\t\t*blk |= ltm_mapping[dspp_idx[i]];\n"
                "\t\t\t} else {\n"
                "\t\t\t\tDRM_ERROR(\"invalid dspp = %pK, i = %d\\n\",\n"
                "\t\t\t\t\thw_cfg->dspp[i], i);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "\tmemset(&phase, 0, sizeof(phase));\n"
                "\tsde_ltm_get_phase_info(hw_cfg, &phase);\n",
                "\tif (hw_cfg->displayh <= 1 || hw_cfg->displayv <= 1) {\n"
                "\t\tDRM_ERROR(\"invalid display dim %ux%u for LTM\\n\",\n"
                "\t\t\t\thw_cfg->displayh, hw_cfg->displayv);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmemset(&phase, 0, sizeof(phase));\n"
                "\tsde_ltm_get_phase_info(hw_cfg, &phase);\n",
            ),
            (
                "\tsde_ltm_get_phase_info(hw_cfg, &phase);\n"
                "\tfor (i = 0; i < num_mixers; i++) {\n",
                "\tif (hw_cfg->displayh <= 1 || hw_cfg->displayv <= 1) {\n"
                "\t\tDRM_ERROR(\"invalid display dim %ux%u for LTM vlut\\n\",\n"
                "\t\t\t\thw_cfg->displayh, hw_cfg->displayv);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tmemset(&phase, 0, sizeof(phase));\n"
                "\tsde_ltm_get_phase_info(hw_cfg, &phase);\n"
                "\tfor (i = 0; i < num_mixers; i++) {\n",
            ),
            (
                "\tif (feature >= SDE_DSPP_MAX || idx >= DSPP_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid feature %d max %d dspp idx %d max %d\\n\",\n"
                "\t\t\t\tfeature, SDE_DSPP_MAX, idx, DSPP_MAX);\n"
                "\t\treturn -ENOTSUPP;\n"
                "\t}\n"
                "\n"
                "\tif (feature_map[feature] >= REG_DMA_FEATURES_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid feature map %d for feature %d\\n\",\n"
                "\t\t\t\tfeature_map[feature], feature);\n"
                "\t\treturn -ENOTSUPP;\n"
                "\t}\n"
                "\n"
                "\tdma_ops = sde_reg_dma_get_ops();\n"
                "\tif (IS_ERR_OR_NULL(dma_ops))\n"
                "\t\treturn -ENOTSUPP;\n"
                "\n"
                "\tblk = dspp_mapping[idx];\n"
                "\trc = dma_ops->check_support(feature_map[feature], blk, &is_supported);\n"
                "\tif (!rc)\n"
                "\t\trc = (is_supported) ? 0 : -ENOTSUPP;\n"
                "\n"
                "\tif (is_supported)\n"
                "\t\t_reg_dma_init_dspp_feature_buf(feature, idx);\n",
                "\tif (feature < 0 || feature >= SDE_DSPP_MAX || idx >= DSPP_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid feature %d max %d dspp idx %d max %d\\n\",\n"
                "\t\t\t\tfeature, SDE_DSPP_MAX, idx, DSPP_MAX);\n"
                "\t\treturn -ENOTSUPP;\n"
                "\t}\n"
                "\n"
                "\tif (feature_map[feature] >= REG_DMA_FEATURES_MAX) {\n"
                "\t\tDRM_ERROR(\"invalid feature map %d for feature %d\\n\",\n"
                "\t\t\t\tfeature_map[feature], feature);\n"
                "\t\treturn -ENOTSUPP;\n"
                "\t}\n"
                "\n"
                "\tdma_ops = sde_reg_dma_get_ops();\n"
                "\tif (IS_ERR_OR_NULL(dma_ops))\n"
                "\t\treturn -ENOTSUPP;\n"
                "\n"
                "\tblk = dspp_mapping[idx];\n"
                "\trc = dma_ops->check_support(feature_map[feature], blk, &is_supported);\n"
                "\tif (!rc)\n"
                "\t\trc = (is_supported) ? 0 : -ENOTSUPP;\n"
                "\n"
                "\tif (is_supported)\n"
                "\t\trc = _reg_dma_init_dspp_feature_buf(feature, idx);\n",
            ),
            (
                "\tif (!rc) {\n"
                "\t\tfor (i = 0; i < hw_cfg->num_of_mixers; i++) {\n"
                "\t\t\tif (blk & dspp_mapping[hw_cfg->dspp[i]->idx])\n"
                "\t\t\t\thw_cfg->dspp[i]->sb_dma_in_use = true;\n"
                "\t\t}\n"
                "\t} else if (rc == -EOPNOTSUPP) {\n"
                "\t\tDRM_DEBUG(\"Falling back to dbdma\\n\", rc);\n",
                "\tif (!rc) {\n"
                "\t\tfor (i = 0; i < hw_cfg->num_of_mixers && i < DSPP_MAX; i++) {\n"
                "\t\t\tif (hw_cfg->dspp[i] && hw_cfg->dspp[i]->idx < DSPP_MAX &&\n"
                "\t\t\t\t\t(blk & dspp_mapping[hw_cfg->dspp[i]->idx]))\n"
                "\t\t\t\thw_cfg->dspp[i]->sb_dma_in_use = true;\n"
                "\t\t}\n"
                "\t} else if (rc == -EOPNOTSUPP) {\n"
                "\t\tDRM_DEBUG(\"Falling back to dbdma rc %d\\n\", rc);\n",
            ),
            (
                "\tu32 gamut_base = ctx->cap->sblk->gamut_blk.base - REG_DMA_VIG_SWI_DIFF;\n"
                "\tu32 i, j, k = 0, len, table_select = 0;\n"
                "\tu32 op_mode, scale_offset, scale_tbl_offset, transfer_size_bytes;\n"
                "\tu16 *data;\n"
                "\n"
                "\trc = reg_dma_sspp_check(ctx, cfg, GAMUT, idx);\n"
                "\tif (rc)\n"
                "\t\treturn;\n",
                "\tu32 gamut_base;\n"
                "\tu32 i, j, k = 0, len, table_select = 0;\n"
                "\tu32 op_mode, scale_offset, scale_tbl_offset, transfer_size_bytes;\n"
                "\tu16 *data;\n"
                "\n"
                "\trc = reg_dma_sspp_check(ctx, cfg, GAMUT, idx);\n"
                "\tif (rc)\n"
                "\t\treturn;\n"
                "\n"
                "\tgamut_base = ctx->cap->sblk->gamut_blk.base - REG_DMA_VIG_SWI_DIFF;\n",
            ),
            (
                "\tif ((roi_list->roi[0].x2 - roi_list->roi[0].x1) != hw_cfg->displayh) {\n",
                "\tif (roi_list->roi[0].x2 < roi_list->roi[0].x1 ||\n"
                "\t\t\t(roi_list->roi[0].x2 - roi_list->roi[0].x1) != hw_cfg->displayh) {\n",
            ),
            (
                "\tu32 i, len;\n"
                "\tu64 *p;\n"
                "\tint rc;\n"
                "\n"
                "\tif (temp_sz < ARRAY_SIZE(dcfg->cfg0_param2_c0) * 8 || comp_index > 2) {\n"
                "\t\tDRM_ERROR(\"exp sz %zd act sz %d comp index %d\\n\",\n"
                "\t\t\tARRAY_SIZE(dcfg->cfg0_param2_c0) * 8,\n"
                "\t\t\ttemp_sz, comp_index);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmemset(temp, 0x0, ARRAY_SIZE(dcfg->cfg0_param2_c0) * 8);\n"
                "\tif (comp_index == 0) {\n"
                "\t\tlen = 1 << dcfg->c0_depth;\n"
                "\t\tp = dcfg->cfg0_param2_c0;\n"
                "\t} else if (comp_index == 1) {\n"
                "\t\tlen = 1 << dcfg->c1_depth;\n"
                "\t\tp = dcfg->cfg0_param2_c1;\n"
                "\t} else {\n"
                "\t\tlen = 1 << dcfg->c2_depth;\n"
                "\t\tp = dcfg->cfg0_param2_c2;\n"
                "\t}\n",
                "\tu32 i, len, depth;\n"
                "\tu64 *p;\n"
                "\tint rc;\n"
                "\n"
                "\tif (temp_sz < ARRAY_SIZE(dcfg->cfg0_param2_c0) * 8 || comp_index > 2) {\n"
                "\t\tDRM_ERROR(\"exp sz %zd act sz %d comp index %d\\n\",\n"
                "\t\t\tARRAY_SIZE(dcfg->cfg0_param2_c0) * 8,\n"
                "\t\t\ttemp_sz, comp_index);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmemset(temp, 0x0, ARRAY_SIZE(dcfg->cfg0_param2_c0) * 8);\n"
                "\tif (comp_index == 0) {\n"
                "\t\tdepth = dcfg->c0_depth;\n"
                "\t\tp = dcfg->cfg0_param2_c0;\n"
                "\t} else if (comp_index == 1) {\n"
                "\t\tdepth = dcfg->c1_depth;\n"
                "\t\tp = dcfg->cfg0_param2_c1;\n"
                "\t} else {\n"
                "\t\tdepth = dcfg->c2_depth;\n"
                "\t\tp = dcfg->cfg0_param2_c2;\n"
                "\t}\n"
                "\n"
                "\tif (depth > 8) {\n"
                "\t\tDRM_ERROR(\"invalid depth %u Max 8\\n\", depth);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tlen = 1U << depth;\n",
            ),
            (
                "\twidth = hw_cfg->displayh;\n"
                "\tDRM_DEBUG_DRIVER(\"width for LFC calculation is %d\\n\", width);\n"
                "\tif (hw_cfg->displayh < hw_cfg->displayv) {\n",
                "\twidth = hw_cfg->displayh;\n"
                "\tif (!width || !hw_cfg->displayv) {\n"
                "\t\tDRM_ERROR(\"invalid display dim %ux%u\\n\",\n"
                "\t\t\t\twidth, hw_cfg->displayv);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto quit;\n"
                "\t}\n"
                "\tDRM_DEBUG_DRIVER(\"width for LFC calculation is %d\\n\", width);\n"
                "\tif (hw_cfg->displayh < hw_cfg->displayv) {\n",
            ),
            (
                "\ttemp[0] = dcfg->cfg3_param0_a[0] & REG_MASK(10);\n"
                "\ttemp[0] = (dcfg->cfg3_param0_a[1] & REG_MASK(10)) << 16;\n"
                "\ttemp[1] = dcfg->cfg3_param0_a[2] & REG_MASK(10);\n"
                "\ttemp[1] = (dcfg->cfg3_param0_a[3] & REG_MASK(10)) << 16;\n"
                "\ttemp[2] = dcfg->cfg3_param0_b[0] & REG_MASK(11);\n"
                "\ttemp[2] = (dcfg->cfg3_param0_b[1] & REG_MASK(11)) << 16;\n"
                "\ttemp[3] = dcfg->cfg3_param0_b[2] & REG_MASK(11);\n"
                "\ttemp[3] = (dcfg->cfg3_param0_b[3] & REG_MASK(11)) << 16;\n",
                "\ttemp[0] = dcfg->cfg3_param0_a[0] & REG_MASK(10);\n"
                "\ttemp[0] |= (dcfg->cfg3_param0_a[1] & REG_MASK(10)) << 16;\n"
                "\ttemp[1] = dcfg->cfg3_param0_a[2] & REG_MASK(10);\n"
                "\ttemp[1] |= (dcfg->cfg3_param0_a[3] & REG_MASK(10)) << 16;\n"
                "\ttemp[2] = dcfg->cfg3_param0_b[0] & REG_MASK(11);\n"
                "\ttemp[2] |= (dcfg->cfg3_param0_b[1] & REG_MASK(11)) << 16;\n"
                "\ttemp[3] = dcfg->cfg3_param0_b[2] & REG_MASK(11);\n"
                "\ttemp[3] |= (dcfg->cfg3_param0_b[3] & REG_MASK(11)) << 16;\n",
            ),
            (
                "\tif (hw_cfg->len != sizeof(struct drm_msm_dem_cfg)) {\n"
                "\t\tDRM_ERROR(\"invalid sz of payload len %d exp %zd\\n\",\n"
                "\t\t\t\thw_cfg->len, sizeof(struct drm_msm_dem_cfg));\n"
                "\t}\n",
                "\tif (hw_cfg->len != sizeof(struct drm_msm_dem_cfg)) {\n"
                "\t\tDRM_ERROR(\"invalid sz of payload len %d exp %zd\\n\",\n"
                "\t\t\t\thw_cfg->len, sizeof(struct drm_msm_dem_cfg));\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 6. techpack/display/msm/sde/sde_hw_sspp.c
    #    - Check !ctx || !ctx->cap || !ctx->cap->sblk inside _sspp_subblk_offset
    #    - Fix C3_TB register writing lr_pe[3] instead of tb_pe[3]
    #    - Reorder NULL check before _sspp_subblk_offset in _sde_hw_sspp_setup_scaler3
    #    - Guard !cfg in setup_{sourceaddress,qos_lut,qos_ctrl,uidle}
    #    - Fix u64->u32 truncation before clamp in sde_hw_sspp_setup_ts_prefill
    #    - Fix cap & reg_dma ops leak on blk_init_error in sde_hw_sspp_init
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_sspp.c",
        "/* COS17_R8_W2B_SDE_HW_SSPP_FIX */",
        "sde_hw_sspp.c NULL checks, C3_TB typo, ts_prefill overflow, and init error leak fixes",
        [
            (
                "\tif (!ctx)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsblk = ctx->cap->sblk;\n",
                "\t/* COS17_R8_W2B_SDE_HW_SSPP_FIX */\n"
                "\tif (!ctx || !ctx->cap || !ctx->cap->sblk)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsblk = ctx->cap->sblk;\n",
            ),
            (
                "\t/* color 3 */\n"
                "\tSDE_REG_WRITE(c, SSPP_SW_PIX_EXT_C3_LR + idx, lr_pe[3]);\n"
                "\tSDE_REG_WRITE(c, SSPP_SW_PIX_EXT_C3_TB + idx, lr_pe[3]);\n",
                "\t/* color 3 */\n"
                "\tSDE_REG_WRITE(c, SSPP_SW_PIX_EXT_C3_LR + idx, lr_pe[3]);\n"
                "\tSDE_REG_WRITE(c, SSPP_SW_PIX_EXT_C3_TB + idx, tb_pe[3]);\n",
            ),
            (
                "\tif (_sspp_subblk_offset(ctx, SDE_SSPP_SCALER_QSEED3, &idx) || !sspp\n"
                "\t\t|| !scaler3_cfg || !ctx || !ctx->cap || !ctx->cap->sblk)\n"
                "\t\treturn;\n",
                "\tif (!ctx || !ctx->cap || !ctx->cap->sblk || !sspp || !scaler3_cfg ||\n"
                "\t\t\t_sspp_subblk_offset(ctx, SDE_SSPP_SCALER_QSEED3, &idx))\n"
                "\t\treturn;\n",
            ),
            (
                "static void sde_hw_sspp_setup_sourceaddress(struct sde_hw_pipe *ctx,\n"
                "\t\tstruct sde_hw_pipe_cfg *cfg,\n"
                "\t\tenum sde_sspp_multirect_index rect_mode)\n"
                "{\n"
                "\tint i;\n"
                "\tu32 idx;\n"
                "\n"
                "\tif (_sspp_subblk_offset(ctx, SDE_SSPP_SRC, &idx))\n"
                "\t\treturn;\n",
                "static void sde_hw_sspp_setup_sourceaddress(struct sde_hw_pipe *ctx,\n"
                "\t\tstruct sde_hw_pipe_cfg *cfg,\n"
                "\t\tenum sde_sspp_multirect_index rect_mode)\n"
                "{\n"
                "\tint i;\n"
                "\tu32 idx;\n"
                "\n"
                "\tif (!cfg || _sspp_subblk_offset(ctx, SDE_SSPP_SRC, &idx))\n"
                "\t\treturn;\n",
            ),
            (
                "static void sde_hw_sspp_setup_qos_lut(struct sde_hw_pipe *ctx,\n"
                "\t\tstruct sde_hw_pipe_qos_cfg *cfg)\n"
                "{\n"
                "\tu32 idx;\n"
                "\n"
                "\tif (_sspp_subblk_offset(ctx, SDE_SSPP_SRC, &idx))\n"
                "\t\treturn;\n",
                "static void sde_hw_sspp_setup_qos_lut(struct sde_hw_pipe *ctx,\n"
                "\t\tstruct sde_hw_pipe_qos_cfg *cfg)\n"
                "{\n"
                "\tu32 idx;\n"
                "\n"
                "\tif (!cfg || _sspp_subblk_offset(ctx, SDE_SSPP_SRC, &idx))\n"
                "\t\treturn;\n",
            ),
            (
                "static void sde_hw_sspp_setup_qos_ctrl(struct sde_hw_pipe *ctx,\n"
                "\t\tstruct sde_hw_pipe_qos_cfg *cfg)\n"
                "{\n"
                "\tu32 idx;\n"
                "\tu32 qos_ctrl = 0;\n"
                "\n"
                "\tif (_sspp_subblk_offset(ctx, SDE_SSPP_SRC, &idx))\n"
                "\t\treturn;\n",
                "static void sde_hw_sspp_setup_qos_ctrl(struct sde_hw_pipe *ctx,\n"
                "\t\tstruct sde_hw_pipe_qos_cfg *cfg)\n"
                "{\n"
                "\tu32 idx;\n"
                "\tu32 qos_ctrl = 0;\n"
                "\n"
                "\tif (!cfg || _sspp_subblk_offset(ctx, SDE_SSPP_SRC, &idx))\n"
                "\t\treturn;\n",
            ),
            (
                "\tif (cfg->time) {\n"
                "\t\tu64 temp = DIV_ROUND_UP_ULL(TS_CLK * 1000000ULL, cfg->time);\n"
                "\n"
                "\t\tts_bytes = temp * cfg->size;\n"
                "\t\tif (ts_bytes > SSPP_TRAFFIC_SHAPER_BPC_MAX)\n"
                "\t\t\tts_bytes = SSPP_TRAFFIC_SHAPER_BPC_MAX;\n"
                "\t}\n",
                "\tif (cfg->time) {\n"
                "\t\tu64 temp = DIV_ROUND_UP_ULL(TS_CLK * 1000000ULL, cfg->time);\n"
                "\n"
                "\t\tif (cfg->size && temp > SSPP_TRAFFIC_SHAPER_BPC_MAX)\n"
                "\t\t\tts_bytes = SSPP_TRAFFIC_SHAPER_BPC_MAX;\n"
                "\t\telse {\n"
                "\t\t\ttemp *= cfg->size;\n"
                "\t\t\tts_bytes = (temp > SSPP_TRAFFIC_SHAPER_BPC_MAX) ?\n"
                "\t\t\t\t\tSSPP_TRAFFIC_SHAPER_BPC_MAX : (u32)temp;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\tstruct sde_hw_pipe_uidle_cfg *cfg,\n"
                "\t\tenum sde_sspp_multirect_index index)\n"
                "{\n"
                "\tu32 idx, val;\n"
                "\tu32 offset;\n"
                "\n"
                "\tif (_sspp_subblk_offset(ctx, SDE_SSPP_SRC, &idx))\n"
                "\t\treturn;\n",
                "\t\tstruct sde_hw_pipe_uidle_cfg *cfg,\n"
                "\t\tenum sde_sspp_multirect_index index)\n"
                "{\n"
                "\tu32 idx, val;\n"
                "\tu32 offset;\n"
                "\n"
                "\tif (!cfg || _sspp_subblk_offset(ctx, SDE_SSPP_SRC, &idx))\n"
                "\t\treturn;\n",
            ),
            (
                "blk_init_error:\n"
                "\tkzfree(hw_pipe);\n"
                "\n"
                "\treturn ERR_PTR(rc);\n",
                "blk_init_error:\n"
                "\treg_dmav1_deinit_sspp_ops(hw_pipe->idx);\n"
                "\tkfree(hw_pipe->cap);\n"
                "\tkzfree(hw_pipe);\n"
                "\n"
                "\treturn ERR_PTR(rc);\n",
            ),
        ],
    )

    # =========================================================================
    # 7. techpack/display/msm/sde/sde_hw_top.c
    #    - Guard !status in sde_hw_get_clk_ctrl_status
    #    - Guard !cfg->frame_rate divide-by-zero in _update_vsync_source
    #    - Guard !addr || !m in sde_hw_sid_init
    #    - Guard !mdp in sde_hw_program_cwb_ppb_ctrl & !mdp || !mdp->caps in hdr_plus_metadata
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_top.c",
        "/* COS17_R8_W2B_SDE_HW_TOP_FIX */",
        "sde_hw_top.c divide-by-zero and NULL dereference guards",
        [
            (
                "\tif (!mdp)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tc = &mdp->hw;\n"
                "\n"
                "\tif (clk_ctrl <= SDE_CLK_CTRL_NONE || clk_ctrl >= SDE_CLK_CTRL_MAX ||\n",
                "\t/* COS17_R8_W2B_SDE_HW_TOP_FIX */\n"
                "\tif (!mdp || !mdp->caps || !status)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tc = &mdp->hw;\n"
                "\n"
                "\tif (clk_ctrl <= SDE_CLK_CTRL_NONE || clk_ctrl >= SDE_CLK_CTRL_MAX ||\n",
            ),
            (
                "\t\tif (cfg->is_dummy) {\n"
                "\t\t\tSDE_REG_WRITE(c, wd_ctl2, 0x0);\n"
                "\t\t} else {\n"
                "\t\t\tSDE_REG_WRITE(c, wd_load_value,\n"
                "\t\t\t\tCALCULATE_WD_LOAD_VALUE(cfg->frame_rate));\n",
                "\t\tif (cfg->is_dummy) {\n"
                "\t\t\tSDE_REG_WRITE(c, wd_ctl2, 0x0);\n"
                "\t\t} else {\n"
                "\t\t\tif (!cfg->frame_rate)\n"
                "\t\t\t\treturn;\n"
                "\t\t\tSDE_REG_WRITE(c, wd_load_value,\n"
                "\t\t\t\tCALCULATE_WD_LOAD_VALUE(cfg->frame_rate));\n",
            ),
            (
                "struct sde_hw_sid *sde_hw_sid_init(void __iomem *addr,\n"
                "\tu32 sid_len, const struct sde_mdss_cfg *m)\n"
                "{\n"
                "\tstruct sde_hw_sid *c;\n"
                "\n"
                "\tc = kzalloc(sizeof(*c), GFP_KERNEL);\n",
                "struct sde_hw_sid *sde_hw_sid_init(void __iomem *addr,\n"
                "\tu32 sid_len, const struct sde_mdss_cfg *m)\n"
                "{\n"
                "\tstruct sde_hw_sid *c;\n"
                "\n"
                "\tif (!addr || !m)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tc = kzalloc(sizeof(*c), GFP_KERNEL);\n",
            ),
            (
                "static void sde_hw_program_cwb_ppb_ctrl(struct sde_hw_mdp *mdp,\n"
                "\t\tbool dual, bool dspp_out)\n"
                "{\n"
                "\tu32 value = dspp_out ? 0x4 : 0x0;\n"
                "\n"
                "\tSDE_REG_WRITE(&mdp->hw, PPB2_CNTL, value);\n",
                "static void sde_hw_program_cwb_ppb_ctrl(struct sde_hw_mdp *mdp,\n"
                "\t\tbool dual, bool dspp_out)\n"
                "{\n"
                "\tu32 value = dspp_out ? 0x4 : 0x0;\n"
                "\n"
                "\tif (!mdp)\n"
                "\t\treturn;\n"
                "\n"
                "\tSDE_REG_WRITE(&mdp->hw, PPB2_CNTL, value);\n",
            ),
            (
                "\tconst u32 dword_size = sizeof(u32);\n"
                "\tbool is_4k_aligned = mdp->caps->features &\n"
                "\t\t\tBIT(SDE_MDP_DHDR_MEMPOOL_4K);\n"
                "\n"
                "\tif (!payload || !len) {\n"
                "\t\tSDE_ERROR(\"invalid payload with length: %d\\n\", len);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tconst u32 dword_size = sizeof(u32);\n"
                "\tbool is_4k_aligned;\n"
                "\n"
                "\tif (!mdp || !mdp->caps || !payload || !len) {\n"
                "\t\tSDE_ERROR(\"invalid payload with length: %d\\n\", len);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tis_4k_aligned = mdp->caps->features &\n"
                "\t\t\tBIT(SDE_MDP_DHDR_MEMPOOL_4K);\n",
            ),
        ],
    )

    # =========================================================================
    # 8. techpack/display/msm/sde/sde_hw_util.c
    #    - Guard NULL in sde_set_scaler_v2 and sde_hw_setup_scaler3
    #    - Guard dir_lut/cir_lut/sep_lut NULL before pointer arithmetic in _sde_hw_setup_scaler3_lut
    #    - Fix dst_list_size == 0 unsigned underflow in sde_copy_formats
    #    - Fix !mode NULL deref & src_bpp <= 0 divide-by-zero in sde_get_linetime
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_util.c",
        "/* COS17_R8_W2B_SDE_HW_UTIL_FIX */",
        "sde_hw_util.c NULL+offset LUT, unsigned underflow, and divide-by-zero fixes",
        [
            (
                "void sde_set_scaler_v2(struct sde_hw_scaler3_cfg *cfg,\n"
                "\t\tconst struct sde_drm_scaler_v2 *scale_v2)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tcfg->enable = scale_v2->enable;\n",
                "void sde_set_scaler_v2(struct sde_hw_scaler3_cfg *cfg,\n"
                "\t\tconst struct sde_drm_scaler_v2 *scale_v2)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\t/* COS17_R8_W2B_SDE_HW_UTIL_FIX */\n"
                "\tif (!cfg || !scale_v2)\n"
                "\t\treturn;\n"
                "\n"
                "\tcfg->enable = scale_v2->enable;\n",
            ),
            (
                "\tlut_flags = (unsigned long) scaler3_cfg->lut_flag;\n"
                "\tif (test_bit(QSEED3_COEF_LUT_DIR_BIT, &lut_flags) &&\n"
                "\t\t(scaler3_cfg->dir_len == QSEED3_DIR_LUT_SIZE)) {\n"
                "\t\tlut[0] = scaler3_cfg->dir_lut;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_Y_CIR_BIT, &lut_flags) &&\n"
                "\t\t(scaler3_cfg->y_rgb_cir_lut_idx < QSEED3_CIRCULAR_LUTS) &&\n"
                "\t\t(scaler3_cfg->cir_len == QSEED3_CIR_LUT_SIZE)) {\n"
                "\t\tlut[1] = scaler3_cfg->cir_lut +\n"
                "\t\t\tscaler3_cfg->y_rgb_cir_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_UV_CIR_BIT, &lut_flags) &&\n"
                "\t\t(scaler3_cfg->uv_cir_lut_idx < QSEED3_CIRCULAR_LUTS) &&\n"
                "\t\t(scaler3_cfg->cir_len == QSEED3_CIR_LUT_SIZE)) {\n"
                "\t\tlut[2] = scaler3_cfg->cir_lut +\n"
                "\t\t\tscaler3_cfg->uv_cir_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_Y_SEP_BIT, &lut_flags) &&\n"
                "\t\t(scaler3_cfg->y_rgb_sep_lut_idx < QSEED3_SEPARABLE_LUTS) &&\n"
                "\t\t(scaler3_cfg->sep_len == QSEED3_SEP_LUT_SIZE)) {\n"
                "\t\tlut[3] = scaler3_cfg->sep_lut +\n"
                "\t\t\tscaler3_cfg->y_rgb_sep_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_UV_SEP_BIT, &lut_flags) &&\n"
                "\t\t(scaler3_cfg->uv_sep_lut_idx < QSEED3_SEPARABLE_LUTS) &&\n"
                "\t\t(scaler3_cfg->sep_len == QSEED3_SEP_LUT_SIZE)) {\n"
                "\t\tlut[4] = scaler3_cfg->sep_lut +\n"
                "\t\t\tscaler3_cfg->uv_sep_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n",
                "\tlut_flags = (unsigned long) scaler3_cfg->lut_flag;\n"
                "\tif (test_bit(QSEED3_COEF_LUT_DIR_BIT, &lut_flags) &&\n"
                "\t\tscaler3_cfg->dir_lut &&\n"
                "\t\t(scaler3_cfg->dir_len == QSEED3_DIR_LUT_SIZE)) {\n"
                "\t\tlut[0] = scaler3_cfg->dir_lut;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_Y_CIR_BIT, &lut_flags) &&\n"
                "\t\tscaler3_cfg->cir_lut &&\n"
                "\t\t(scaler3_cfg->y_rgb_cir_lut_idx < QSEED3_CIRCULAR_LUTS) &&\n"
                "\t\t(scaler3_cfg->cir_len == QSEED3_CIR_LUT_SIZE)) {\n"
                "\t\tlut[1] = scaler3_cfg->cir_lut +\n"
                "\t\t\tscaler3_cfg->y_rgb_cir_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_UV_CIR_BIT, &lut_flags) &&\n"
                "\t\tscaler3_cfg->cir_lut &&\n"
                "\t\t(scaler3_cfg->uv_cir_lut_idx < QSEED3_CIRCULAR_LUTS) &&\n"
                "\t\t(scaler3_cfg->cir_len == QSEED3_CIR_LUT_SIZE)) {\n"
                "\t\tlut[2] = scaler3_cfg->cir_lut +\n"
                "\t\t\tscaler3_cfg->uv_cir_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_Y_SEP_BIT, &lut_flags) &&\n"
                "\t\tscaler3_cfg->sep_lut &&\n"
                "\t\t(scaler3_cfg->y_rgb_sep_lut_idx < QSEED3_SEPARABLE_LUTS) &&\n"
                "\t\t(scaler3_cfg->sep_len == QSEED3_SEP_LUT_SIZE)) {\n"
                "\t\tlut[3] = scaler3_cfg->sep_lut +\n"
                "\t\t\tscaler3_cfg->y_rgb_sep_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n"
                "\tif (test_bit(QSEED3_COEF_LUT_UV_SEP_BIT, &lut_flags) &&\n"
                "\t\tscaler3_cfg->sep_lut &&\n"
                "\t\t(scaler3_cfg->uv_sep_lut_idx < QSEED3_SEPARABLE_LUTS) &&\n"
                "\t\t(scaler3_cfg->sep_len == QSEED3_SEP_LUT_SIZE)) {\n"
                "\t\tlut[4] = scaler3_cfg->sep_lut +\n"
                "\t\t\tscaler3_cfg->uv_sep_lut_idx * QSEED3_LUT_SIZE;\n"
                "\t\tconfig_lut = 1;\n"
                "\t}\n",
            ),
            (
                "\tscaler_lut_type setup_lut = NULL;\n"
                "\n"
                "\tif (!scaler3_cfg->enable)\n",
                "\tscaler_lut_type setup_lut = NULL;\n"
                "\n"
                "\tif (!c || !scaler3_cfg)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!scaler3_cfg->enable)\n",
            ),
            (
                "\tif (!dst_list || !src_list || (dst_list_pos >= (dst_list_size - 1)))\n"
                "\t\treturn 0;\n",
                "\tif (!dst_list || !src_list || !dst_list_size ||\n"
                "\t\t\t(dst_list_pos >= (dst_list_size - 1)))\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tu32 line_time;\n"
                "\n"
                "\tpclk_rate = mode->clock; /* pixel clock in kHz */\n",
                "\tu32 line_time;\n"
                "\n"
                "\tif (!mode || src_bpp <= 0 || target_bpp <= 0)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tpclk_rate = mode->clock; /* pixel clock in kHz */\n",
            ),
        ],
    )

    # =========================================================================
    # 9. techpack/display/msm/sde/sde_hw_vbif.c
    #    - Guard !vbif || xin_id >= MAX_XIN_COUNT in limit_conf/xin_halt helpers
    #    - Mask limit & 0xFF before shifting into adjacent XIN field
    #    - Guard !addr || !m in sde_hw_vbif_init
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_vbif.c",
        "/* COS17_R8_W2B_SDE_HW_VBIF_FIX */",
        "sde_hw_vbif.c XIN bounds, limit bitfield mask, and init NULL guards",
        [
            (
                "static void sde_hw_set_limit_conf(struct sde_hw_vbif *vbif,\n"
                "\t\tu32 xin_id, bool rd, u32 limit)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &vbif->hw;\n"
                "\tu32 reg_val;\n"
                "\tu32 reg_off;\n"
                "\tu32 bit_off;\n"
                "\n"
                "\tif (rd)\n"
                "\t\treg_off = VBIF_IN_RD_LIM_CONF0;\n"
                "\telse\n"
                "\t\treg_off = VBIF_IN_WR_LIM_CONF0;\n"
                "\n"
                "\treg_off += (xin_id / 4) * 4;\n"
                "\tbit_off = (xin_id % 4) * 8;\n"
                "\treg_val = SDE_REG_READ(c, reg_off);\n"
                "\treg_val &= ~(0xFF << bit_off);\n"
                "\treg_val |= (limit) << bit_off;\n"
                "\tSDE_REG_WRITE(c, reg_off, reg_val);\n"
                "}\n"
                "\n"
                "static u32 sde_hw_get_limit_conf(struct sde_hw_vbif *vbif,\n"
                "\t\tu32 xin_id, bool rd)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &vbif->hw;\n"
                "\tu32 reg_val;\n"
                "\tu32 reg_off;\n"
                "\tu32 bit_off;\n"
                "\tu32 limit;\n"
                "\n"
                "\tif (rd)\n"
                "\t\treg_off = VBIF_IN_RD_LIM_CONF0;\n"
                "\telse\n"
                "\t\treg_off = VBIF_IN_WR_LIM_CONF0;\n"
                "\n"
                "\treg_off += (xin_id / 4) * 4;\n"
                "\tbit_off = (xin_id % 4) * 8;\n"
                "\treg_val = SDE_REG_READ(c, reg_off);\n"
                "\tlimit = (reg_val >> bit_off) & 0xFF;\n"
                "\n"
                "\treturn limit;\n"
                "}\n"
                "\n"
                "static void sde_hw_set_xin_halt(struct sde_hw_vbif *vbif,\n"
                "\t\tu32 xin_id, bool enable)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &vbif->hw;\n"
                "\tu32 reg_val;\n"
                "\n"
                "\treg_val = SDE_REG_READ(c, VBIF_XIN_HALT_CTRL0);\n"
                "\n"
                "\tif (enable)\n"
                "\t\treg_val |= BIT(xin_id);\n"
                "\telse\n"
                "\t\treg_val &= ~BIT(xin_id);\n"
                "\n"
                "\tSDE_REG_WRITE(c, VBIF_XIN_HALT_CTRL0, reg_val);\n"
                "\twmb(); /* make sure that xin client halted */\n"
                "}\n"
                "\n"
                "static bool sde_hw_get_xin_halt_status(struct sde_hw_vbif *vbif,\n"
                "\t\tu32 xin_id)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &vbif->hw;\n"
                "\tu32 reg_val;\n"
                "\n"
                "\treg_val = SDE_REG_READ(c, VBIF_XIN_HALT_CTRL1);\n"
                "\n"
                "\treturn ((reg_val >> 16) & BIT(xin_id)) ? true : false;\n"
                "}\n",
                "static void sde_hw_set_limit_conf(struct sde_hw_vbif *vbif,\n"
                "\t\tu32 xin_id, bool rd, u32 limit)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 reg_val;\n"
                "\tu32 reg_off;\n"
                "\tu32 bit_off;\n"
                "\n"
                "\t/* COS17_R8_W2B_SDE_HW_VBIF_FIX */\n"
                "\tif (!vbif || xin_id >= MAX_XIN_COUNT)\n"
                "\t\treturn;\n"
                "\n"
                "\tc = &vbif->hw;\n"
                "\tif (rd)\n"
                "\t\treg_off = VBIF_IN_RD_LIM_CONF0;\n"
                "\telse\n"
                "\t\treg_off = VBIF_IN_WR_LIM_CONF0;\n"
                "\n"
                "\treg_off += (xin_id / 4) * 4;\n"
                "\tbit_off = (xin_id % 4) * 8;\n"
                "\treg_val = SDE_REG_READ(c, reg_off);\n"
                "\treg_val &= ~(0xFF << bit_off);\n"
                "\treg_val |= (limit & 0xFF) << bit_off;\n"
                "\tSDE_REG_WRITE(c, reg_off, reg_val);\n"
                "}\n"
                "\n"
                "static u32 sde_hw_get_limit_conf(struct sde_hw_vbif *vbif,\n"
                "\t\tu32 xin_id, bool rd)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 reg_val;\n"
                "\tu32 reg_off;\n"
                "\tu32 bit_off;\n"
                "\tu32 limit;\n"
                "\n"
                "\tif (!vbif || xin_id >= MAX_XIN_COUNT)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tc = &vbif->hw;\n"
                "\tif (rd)\n"
                "\t\treg_off = VBIF_IN_RD_LIM_CONF0;\n"
                "\telse\n"
                "\t\treg_off = VBIF_IN_WR_LIM_CONF0;\n"
                "\n"
                "\treg_off += (xin_id / 4) * 4;\n"
                "\tbit_off = (xin_id % 4) * 8;\n"
                "\treg_val = SDE_REG_READ(c, reg_off);\n"
                "\tlimit = (reg_val >> bit_off) & 0xFF;\n"
                "\n"
                "\treturn limit;\n"
                "}\n"
                "\n"
                "static void sde_hw_set_xin_halt(struct sde_hw_vbif *vbif,\n"
                "\t\tu32 xin_id, bool enable)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 reg_val;\n"
                "\n"
                "\tif (!vbif || xin_id >= MAX_XIN_COUNT)\n"
                "\t\treturn;\n"
                "\n"
                "\tc = &vbif->hw;\n"
                "\treg_val = SDE_REG_READ(c, VBIF_XIN_HALT_CTRL0);\n"
                "\n"
                "\tif (enable)\n"
                "\t\treg_val |= BIT(xin_id);\n"
                "\telse\n"
                "\t\treg_val &= ~BIT(xin_id);\n"
                "\n"
                "\tSDE_REG_WRITE(c, VBIF_XIN_HALT_CTRL0, reg_val);\n"
                "\twmb(); /* make sure that xin client halted */\n"
                "}\n"
                "\n"
                "static bool sde_hw_get_xin_halt_status(struct sde_hw_vbif *vbif,\n"
                "\t\tu32 xin_id)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 reg_val;\n"
                "\n"
                "\tif (!vbif || xin_id >= MAX_XIN_COUNT)\n"
                "\t\treturn false;\n"
                "\n"
                "\tc = &vbif->hw;\n"
                "\treg_val = SDE_REG_READ(c, VBIF_XIN_HALT_CTRL1);\n"
                "\n"
                "\treturn ((reg_val >> 16) & BIT(xin_id)) ? true : false;\n"
                "}\n",
            ),
            (
                "struct sde_hw_vbif *sde_hw_vbif_init(enum sde_vbif idx,\n"
                "\t\tvoid __iomem *addr,\n"
                "\t\tconst struct sde_mdss_cfg *m)\n"
                "{\n"
                "\tstruct sde_hw_vbif *c;\n"
                "\tconst struct sde_vbif_cfg *cfg;\n"
                "\n"
                "\tc = kzalloc(sizeof(*c), GFP_KERNEL);\n",
                "struct sde_hw_vbif *sde_hw_vbif_init(enum sde_vbif idx,\n"
                "\t\tvoid __iomem *addr,\n"
                "\t\tconst struct sde_mdss_cfg *m)\n"
                "{\n"
                "\tstruct sde_hw_vbif *c;\n"
                "\tconst struct sde_vbif_cfg *cfg;\n"
                "\n"
                "\tif (!addr || !m)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tc = kzalloc(sizeof(*c), GFP_KERNEL);\n",
            ),
        ],
    )

    # =========================================================================
    # 10. techpack/display/msm/sde/sde_hw_vdc.c
    #     - Guard !addr || !m in sde_hw_vdc_init
    #     - Call sde_hw_blk_destroy(&c->base) before kfree(c) on _vdc_subblk_offset failure (UAF!)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_vdc.c",
        "/* COS17_R8_W2B_SDE_HW_VDC_FIX */",
        "sde_hw_vdc.c init NULL guard and dangling sde_hw_blk_list UAF fix",
        [
            (
                "\tu32 vdc_ctl_reg;\n"
                "\tchar blk_name[32];\n"
                "\n"
                "\tc = kzalloc(sizeof(*c), GFP_KERNEL);\n",
                "\tu32 vdc_ctl_reg;\n"
                "\tchar blk_name[32];\n"
                "\n"
                "\t/* COS17_R8_W2B_SDE_HW_VDC_FIX */\n"
                "\tif (!addr || !m)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tc = kzalloc(sizeof(*c), GFP_KERNEL);\n",
            ),
            (
                "\tif (_vdc_subblk_offset(c, SDE_VDC_CTL, &vdc_ctl_reg)) {\n"
                "\t\tSDE_ERROR(\"vdc ctl not found\\n\");\n"
                "\t\tkfree(c);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
                "\tif (_vdc_subblk_offset(c, SDE_VDC_CTL, &vdc_ctl_reg)) {\n"
                "\t\tSDE_ERROR(\"vdc ctl not found\\n\");\n"
                "\t\tsde_hw_blk_destroy(&c->base);\n"
                "\t\tkfree(c);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 11. techpack/display/msm/sde/sde_hw_wb.c
    #     - Guard NULL in sde_hw_wb_setup_format & reorder &ctx->hw in setup_qos_lut
    #     - Guard CWB_0..CWB_MAX bounds & !ctx->catalog in sde_hw_wb_program_cwb_ctrl
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_hw_wb.c",
        "/* COS17_R8_W2B_SDE_HW_WB_FIX */",
        "sde_hw_wb.c NULL checks and CWB index underflow/bounds guards",
        [
            (
                "static void sde_hw_wb_setup_format(struct sde_hw_wb *ctx,\n"
                "\t\tstruct sde_hw_wb_cfg *data)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &ctx->hw;\n"
                "\tconst struct sde_format *fmt = data->dest.format;\n"
                "\tu32 dst_format, pattern, ystride0, ystride1, outsize, chroma_samp;\n"
                "\tu32 write_config = 0;\n"
                "\tu32 opmode = 0;\n"
                "\tu32 dst_addr_sw = 0;\n"
                "\n"
                "\tchroma_samp = fmt->chroma_sample;\n",
                "static void sde_hw_wb_setup_format(struct sde_hw_wb *ctx,\n"
                "\t\tstruct sde_hw_wb_cfg *data)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tconst struct sde_format *fmt;\n"
                "\tu32 dst_format, pattern, ystride0, ystride1, outsize, chroma_samp;\n"
                "\tu32 write_config = 0;\n"
                "\tu32 opmode = 0;\n"
                "\tu32 dst_addr_sw = 0;\n"
                "\n"
                "\t/* COS17_R8_W2B_SDE_HW_WB_FIX */\n"
                "\tif (!ctx || !data || !data->dest.format)\n"
                "\t\treturn;\n"
                "\n"
                "\tc = &ctx->hw;\n"
                "\tfmt = data->dest.format;\n"
                "\tchroma_samp = fmt->chroma_sample;\n",
            ),
            (
                "static void sde_hw_wb_setup_qos_lut(struct sde_hw_wb *ctx,\n"
                "\t\tstruct sde_hw_wb_qos_cfg *cfg)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c = &ctx->hw;\n"
                "\tu32 qos_ctrl = 0;\n"
                "\n"
                "\tif (!ctx || !cfg)\n"
                "\t\treturn;\n",
                "static void sde_hw_wb_setup_qos_lut(struct sde_hw_wb *ctx,\n"
                "\t\tstruct sde_hw_wb_qos_cfg *cfg)\n"
                "{\n"
                "\tstruct sde_hw_blk_reg_map *c;\n"
                "\tu32 qos_ctrl = 0;\n"
                "\n"
                "\tif (!ctx || !cfg)\n"
                "\t\treturn;\n"
                "\n"
                "\tc = &ctx->hw;\n",
            ),
            (
                "\tif (!ctx)\n"
                "\t\treturn;\n"
                "\n"
                "\tc = &ctx->cwb_hw;\n"
                "\tblk_base  = ctx->catalog->cwb_blk_stride * (cur_idx - CWB_0);\n"
                "\n"
                "\tif (enable) {\n"
                "\t\tSDE_REG_WRITE(c, blk_base + CWB_CTRL_SRC_SEL, data_src - CWB_0);\n",
                "\tif (!ctx || !ctx->catalog || cur_idx < CWB_0 || cur_idx >= CWB_MAX)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (enable && (data_src < CWB_0 || data_src >= CWB_MAX))\n"
                "\t\treturn;\n"
                "\n"
                "\tc = &ctx->cwb_hw;\n"
                "\tblk_base  = ctx->catalog->cwb_blk_stride * (cur_idx - CWB_0);\n"
                "\n"
                "\tif (enable) {\n"
                "\t\tSDE_REG_WRITE(c, blk_base + CWB_CTRL_SRC_SEL, data_src - CWB_0);\n",
            ),
        ],
    )

    # =========================================================================
    # 12. techpack/display/msm/sde/sde_irq.c
    #     - Guard !kms / !hw_intr / !get_interrupt_sources in sde_irq
    #     - Fix signed shift UB `1 << hwirq` -> `1U << hwirq`
    #     - Guard !kms before to_sde_kms(kms) in sde_irq_preinstall
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_irq.c",
        "/* COS17_R8_W2B_SDE_IRQ_FIX */",
        "sde_irq.c NULL guards and unsigned bit shift fix",
        [
            (
                "irqreturn_t sde_irq(struct msm_kms *kms)\n"
                "{\n"
                "\tstruct sde_kms *sde_kms = to_sde_kms(kms);\n"
                "\tu32 interrupts;\n"
                "\n"
                "\tsde_kms->hw_intr->ops.get_interrupt_sources(sde_kms->hw_intr,\n"
                "\t\t\t&interrupts);\n",
                "irqreturn_t sde_irq(struct msm_kms *kms)\n"
                "{\n"
                "\tstruct sde_kms *sde_kms;\n"
                "\tu32 interrupts;\n"
                "\n"
                "\t/* COS17_R8_W2B_SDE_IRQ_FIX */\n"
                "\tif (!kms)\n"
                "\t\treturn IRQ_NONE;\n"
                "\n"
                "\tsde_kms = to_sde_kms(kms);\n"
                "\tif (!sde_kms->hw_intr ||\n"
                "\t\t\t!sde_kms->hw_intr->ops.get_interrupt_sources)\n"
                "\t\treturn IRQ_NONE;\n"
                "\n"
                "\tsde_kms->hw_intr->ops.get_interrupt_sources(sde_kms->hw_intr,\n"
                "\t\t\t&interrupts);\n",
            ),
            (
                "\t\tinterrupts &= ~(1 << hwirq);\n",
                "\t\tinterrupts &= ~(1U << hwirq);\n",
            ),
            (
                "void sde_irq_preinstall(struct msm_kms *kms)\n"
                "{\n"
                "\tstruct sde_kms *sde_kms = to_sde_kms(kms);\n"
                "\n"
                "\tif (!sde_kms->dev || !sde_kms->dev->dev) {\n",
                "void sde_irq_preinstall(struct msm_kms *kms)\n"
                "{\n"
                "\tstruct sde_kms *sde_kms;\n"
                "\n"
                "\tif (!kms) {\n"
                "\t\tpr_err(\"invalid kms\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tsde_kms = to_sde_kms(kms);\n"
                "\tif (!sde_kms->dev || !sde_kms->dev->dev) {\n",
            ),
        ],
    )

    # =========================================================================
    # 13. techpack/display/msm/sde/sde_kms.c
    #     - _sde_kms_scm_call: set ret = -ENOMEM on dma_mapping_error, fix %lld->%d
    #     - _sde_kms_attach_sec_cb & sde_kms_check_secure_transition: move SDE_ERROR before goto/return
    #     - sde_kms_prepare_secure_transition: fix inner loop clobbering `i`, double prepare_fb & NULL deref
    #     - _sde_kms_splash_mem_get: don't increment ref_cnt on map failure
    #     - _sde_kms_drm_check_dpms: guard NULL connector/crtc state
    #     - sde_kms_vm_*_{prepare,post}_commit & res_release: guard !new_cstate & !vm_ops
    #     - _sde_kms_release_displays: free dp_displays (leak fix)
    #     - _sde_kms_setup_displays: remove destroyed enc/conn from priv arrays & continue on ext_bridge fail
    #     - _sde_kms_drm_obj_init: bound priority (1..MAX_PLANES), priv->planes, primary_planes
    #     - _sde_kms_hw_destroy: free hw_uidle & hw_sid
    #     - sde_kms_helper_clear_dim_layers & set_crtc_for_conn: guard NULL state
    #     - _sde_kms_helper_reset_custom_properties: break instead of return (connector iter refcount leak!)
    #     - sde_kms_check_vm_request: init active_cstate=NULL & guard before deref
    #     - _sde_kms_update_planes_for_cont_splash: bound j < ARRAY_SIZE(splash_display->pipes)
    #     - sde_kms_inform_cont_splash_res_disable: fix swapped (rc, __func__) format args (crash on error!)
    #     - sde_kms_cont_splash_config: bound splash_display & list_first_entry_or_null
    #     - sde_kms_get_dsc_count: guard max_dsc_width == 0 divide-by-zero & !num_dsc
    #     - _sde_kms_null_commit & sde_kms_pm_suspend & vm_trusted_resource_init: set error ret & pm_runtime_put_noidle
    #     - _sde_kms_pm_suspend_idle_helper: guard NULL encoder/state/crtc & disp_thread bounds
    #     - sde_kms_handle_power_event: check !sde_kms before &sde_kms->base
    #     - _sde_kms_hw_init_blocks: fix hw_vbif[vbif_idx], PTR_ERR(NULL), %ld->%d, genpd_err label placement
    #     - sde_kms_hw_init: only call irq_set_affinity_notifier when irq_num >= 0
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_kms.c",
        "/* COS17_R8_W2B_SDE_KMS_FIX */",
        "sde_kms.c refcount, loop-clobber, double-prepare, format-swap, OOB, and leak fixes",
        [
            (
                "\tif (dma_mapping_error(&dummy, dma_handle)) {\n"
                "\t\tSDE_ERROR(\"dma_map_single for dummy dev failed vmid 0x%x\\n\",\n"
                "\t\t\t\t\t\t\t\t\tvmid);\n"
                "\t\tgoto map_error;\n"
                "\t}\n"
                "\tSDE_DEBUG(\"calling scm_call for vmid 0x%x, num_sids %d, qtee_en %d\",\n"
                "\t\t\t\tvmid, num_sids, qtee_en);\n"
                "\n"
                "\tret = qcom_scm_mem_protect_sd_ctrl(MDP_DEVICE_ID, mem_addr,\n"
                "\t\t\t\tmem_size, vmid);\n"
                "\tif (ret)\n"
                "\t\tSDE_ERROR(\"Error:scm_call2, vmid %lld, ret%d\\n\",\n"
                "\t\t\t\tvmid, ret);\n",
                "\t/* COS17_R8_W2B_SDE_KMS_FIX */\n"
                "\tif (dma_mapping_error(&dummy, dma_handle)) {\n"
                "\t\tSDE_ERROR(\"dma_map_single for dummy dev failed vmid 0x%x\\n\",\n"
                "\t\t\t\t\t\t\t\t\tvmid);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto map_error;\n"
                "\t}\n"
                "\tSDE_DEBUG(\"calling scm_call for vmid 0x%x, num_sids %d, qtee_en %d\",\n"
                "\t\t\t\tvmid, num_sids, qtee_en);\n"
                "\n"
                "\tret = qcom_scm_mem_protect_sd_ctrl(MDP_DEVICE_ID, mem_addr,\n"
                "\t\t\t\tmem_size, vmid);\n"
                "\tif (ret)\n"
                "\t\tSDE_ERROR(\"Error:scm_call2, vmid %d, ret %d\\n\",\n"
                "\t\t\t\tvmid, ret);\n",
            ),
            (
                "\tret = _sde_kms_scm_call(sde_kms, vmid);\n"
                "\tif (ret) {\n"
                "\t\tgoto scm_error;\n"
                "\t\tSDE_ERROR(\"scm call failed for vmid:%d\\n\", vmid);\n"
                "\t}\n",
                "\tret = _sde_kms_scm_call(sde_kms, vmid);\n"
                "\tif (ret) {\n"
                "\t\tSDE_ERROR(\"scm call failed for vmid:%d\\n\", vmid);\n"
                "\t\tgoto scm_error;\n"
                "\t}\n",
            ),
            (
                "\tint i, ops = 0, ret = 0;\n"
                "\tbool old_valid_fb = false;\n"
                "\tstruct sde_kms_smmu_state_data *smmu_state = &sde_kms->smmu_state;\n"
                "\n"
                "\tfor_each_old_crtc_in_state(state, crtc, old_crtc_state, i) {\n"
                "\t\tif (!crtc->state || !crtc->state->active)\n"
                "\t\t\tcontinue;\n"
                "\t\t/*\n"
                "\t\t * It is safe to assume only one active crtc,\n"
                "\t\t * and compatible translation modes on the\n"
                "\t\t * planes staged on this crtc.\n"
                "\t\t * otherwise validation would have failed.\n"
                "\t\t * For this CRTC,\n"
                "\t\t */\n"
                "\n"
                "\t\t/*\n"
                "\t\t * 1. Check if old state on the CRTC has planes\n"
                "\t\t * staged with valid fbs\n"
                "\t\t */\n"
                "\t\tfor_each_old_plane_in_state(state, plane, plane_state, i) {\n",
                "\tint i, j, ops = 0, ret = 0;\n"
                "\tbool old_valid_fb = false;\n"
                "\tstruct sde_kms_smmu_state_data *smmu_state = &sde_kms->smmu_state;\n"
                "\n"
                "\tfor_each_old_crtc_in_state(state, crtc, old_crtc_state, i) {\n"
                "\t\tif (!crtc->state || !crtc->state->active)\n"
                "\t\t\tcontinue;\n"
                "\t\t/*\n"
                "\t\t * It is safe to assume only one active crtc,\n"
                "\t\t * and compatible translation modes on the\n"
                "\t\t * planes staged on this crtc.\n"
                "\t\t * otherwise validation would have failed.\n"
                "\t\t * For this CRTC,\n"
                "\t\t */\n"
                "\n"
                "\t\t/*\n"
                "\t\t * 1. Check if old state on the CRTC has planes\n"
                "\t\t * staged with valid fbs\n"
                "\t\t */\n"
                "\t\tfor_each_old_plane_in_state(state, plane, plane_state, j) {\n",
            ),
            (
                "\t\t\tfor_each_oldnew_plane_in_state(state, plane,\n"
                "\t\t\t\t\told_plane_state, new_plane_state, i)\n"
                "\t\t\t\tsde_plane_destroy_fb(old_plane_state);\n"
                "\t\t}\n"
                "\t\tif (ops & SDE_KMS_OPS_SECURE_STATE_CHANGE) {\n"
                "\t\t\tSDE_DEBUG(\"secure ctrl\\n\");\n"
                "\t\t\t_sde_kms_secure_ctrl(sde_kms, crtc, false);\n"
                "\t\t}\n"
                "\t\tif (ops & SDE_KMS_OPS_PREPARE_PLANE_FB) {\n"
                "\t\t\tSDE_DEBUG(\"prepare planes %d\",\n"
                "\t\t\t\t\tcrtc->state->plane_mask);\n"
                "\t\t\tdrm_atomic_crtc_for_each_plane(plane,\n"
                "\t\t\t\t\tcrtc) {\n"
                "\t\t\t\tconst struct drm_plane_helper_funcs *funcs;\n"
                "\n"
                "\t\t\t\tplane_state = plane->state;\n"
                "\t\t\t\tfuncs = plane->helper_private;\n"
                "\n"
                "\t\t\t\tSDE_DEBUG(\"psde:%d FB[%u]\\n\",\n"
                "\t\t\t\t\t\tplane->base.id,\n"
                "\t\t\t\t\t\tplane->fb->base.id);\n"
                "\t\t\t\tif (!funcs)\n"
                "\t\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\t\tif (funcs->prepare_fb(plane, plane_state)) {\n"
                "\t\t\t\t\tret = funcs->prepare_fb(plane,\n"
                "\t\t\t\t\t\t\tplane_state);\n"
                "\t\t\t\t\tif (ret)\n"
                "\t\t\t\t\t\treturn ret;\n"
                "\t\t\t\t}\n",
                "\t\t\tfor_each_oldnew_plane_in_state(state, plane,\n"
                "\t\t\t\t\told_plane_state, new_plane_state, j)\n"
                "\t\t\t\tsde_plane_destroy_fb(old_plane_state);\n"
                "\t\t}\n"
                "\t\tif (ops & SDE_KMS_OPS_SECURE_STATE_CHANGE) {\n"
                "\t\t\tSDE_DEBUG(\"secure ctrl\\n\");\n"
                "\t\t\t_sde_kms_secure_ctrl(sde_kms, crtc, false);\n"
                "\t\t}\n"
                "\t\tif (ops & SDE_KMS_OPS_PREPARE_PLANE_FB) {\n"
                "\t\t\tSDE_DEBUG(\"prepare planes %d\",\n"
                "\t\t\t\t\tcrtc->state->plane_mask);\n"
                "\t\t\tdrm_atomic_crtc_for_each_plane(plane,\n"
                "\t\t\t\t\tcrtc) {\n"
                "\t\t\t\tconst struct drm_plane_helper_funcs *funcs;\n"
                "\n"
                "\t\t\t\tplane_state = plane->state;\n"
                "\t\t\t\tfuncs = plane->helper_private;\n"
                "\n"
                "\t\t\t\tSDE_DEBUG(\"psde:%d FB[%u]\\n\",\n"
                "\t\t\t\t\t\tplane->base.id,\n"
                "\t\t\t\t\t\tplane->fb ? plane->fb->base.id : 0);\n"
                "\t\t\t\tif (!funcs || !funcs->prepare_fb)\n"
                "\t\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\t\tret = funcs->prepare_fb(plane, plane_state);\n"
                "\t\t\t\tif (ret)\n"
                "\t\t\t\t\treturn ret;\n",
            ),
            (
                "\tif (!splash->ref_cnt) {\n"
                "\t\tret = mmu->funcs->one_to_one_map(mmu, splash->splash_buf_base,\n"
                "\t\t\t\tsplash->splash_buf_base,\n"
                "\t\t\t\tsplash->splash_buf_size,\n"
                "\t\t\t\tIOMMU_READ | IOMMU_NOEXEC);\n"
                "\t\tif (ret)\n"
                "\t\t\tSDE_ERROR(\"splash memory smmu map failed:%d\\n\", ret);\n"
                "\t}\n"
                "\n"
                "\tsplash->ref_cnt++;\n",
                "\tif (!splash->ref_cnt) {\n"
                "\t\tret = mmu->funcs->one_to_one_map(mmu, splash->splash_buf_base,\n"
                "\t\t\t\tsplash->splash_buf_base,\n"
                "\t\t\t\tsplash->splash_buf_size,\n"
                "\t\t\t\tIOMMU_READ | IOMMU_NOEXEC);\n"
                "\t\tif (ret) {\n"
                "\t\t\tSDE_ERROR(\"splash memory smmu map failed:%d\\n\", ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tsplash->ref_cnt++;\n",
            ),
            (
                "\tfor_each_old_connector_in_state(old_state, connector,\n"
                "\t\t\told_conn_state, i) {\n"
                "\t\tcrtc = connector->state->crtc ? connector->state->crtc :\n"
                "\t\t\told_conn_state->crtc;\n"
                "\t\tif (!crtc)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tnew_fps = crtc->state->mode.vrefresh;\n"
                "\t\tnew_mode = _sde_kms_get_blank(crtc->state, connector->state);\n"
                "\t\tif (old_conn_state->crtc) {\n"
                "\t\t\told_crtc_state = drm_atomic_get_existing_crtc_state(\n"
                "\t\t\t\t\told_state, old_conn_state->crtc);\n"
                "\n"
                "\t\t\told_fps = old_crtc_state->mode.vrefresh;\n"
                "\t\t\told_mode = _sde_kms_get_blank(old_crtc_state,\n"
                "\t\t\t\t\t\t\told_conn_state);\n"
                "\t\t} else {\n",
                "\tfor_each_old_connector_in_state(old_state, connector,\n"
                "\t\t\told_conn_state, i) {\n"
                "\t\tif (!connector->state)\n"
                "\t\t\tcontinue;\n"
                "\t\tcrtc = connector->state->crtc ? connector->state->crtc :\n"
                "\t\t\told_conn_state->crtc;\n"
                "\t\tif (!crtc || !crtc->state)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tnew_fps = crtc->state->mode.vrefresh;\n"
                "\t\tnew_mode = _sde_kms_get_blank(crtc->state, connector->state);\n"
                "\t\tif (old_conn_state->crtc) {\n"
                "\t\t\told_crtc_state = drm_atomic_get_existing_crtc_state(\n"
                "\t\t\t\t\told_state, old_conn_state->crtc);\n"
                "\t\t\tif (!old_crtc_state)\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\told_fps = old_crtc_state->mode.vrefresh;\n"
                "\t\t\told_mode = _sde_kms_get_blank(old_crtc_state,\n"
                "\t\t\t\t\t\t\told_conn_state);\n"
                "\t\t} else {\n",
            ),
            (
                "\tnew_cstate = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tcstate = to_sde_crtc_state(new_cstate);\n"
                "\tvm_req = sde_crtc_get_property(cstate, CRTC_PROP_VM_REQ_STATE);\n"
                "\tif (vm_req != VM_REQ_ACQUIRE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* enable MDSS irq line */\n",
                "\tnew_cstate = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tif (!new_cstate)\n"
                "\t\treturn 0;\n"
                "\tcstate = to_sde_crtc_state(new_cstate);\n"
                "\tvm_req = sde_crtc_get_property(cstate, CRTC_PROP_VM_REQ_STATE);\n"
                "\tif (vm_req != VM_REQ_ACQUIRE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* enable MDSS irq line */\n",
            ),
            (
                "\tnew_cstate = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tcstate = to_sde_crtc_state(new_cstate);\n"
                "\tvm_req = sde_crtc_get_property(cstate, CRTC_PROP_VM_REQ_STATE);\n"
                "\tif (vm_req != VM_REQ_ACQUIRE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* Clear the stale IRQ status bits */\n",
                "\tnew_cstate = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tif (!new_cstate)\n"
                "\t\treturn 0;\n"
                "\tcstate = to_sde_crtc_state(new_cstate);\n"
                "\tvm_req = sde_crtc_get_property(cstate, CRTC_PROP_VM_REQ_STATE);\n"
                "\tif (vm_req != VM_REQ_ACQUIRE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* Clear the stale IRQ status bits */\n",
            ),
            (
                "\tvm_ops = sde_vm_get_ops(sde_kms);\n"
                "\tddev = sde_kms->dev;\n"
                "\n"
                "\tcrtc = sde_kms_vm_get_vm_crtc(state);\n"
                "\tif (!crtc)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tnew_cstate = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tcstate = to_sde_crtc_state(new_cstate);\n"
                "\tvm_req = sde_crtc_get_property(cstate, CRTC_PROP_VM_REQ_STATE);\n"
                "\tif (vm_req != VM_REQ_RELEASE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tsde_kms_vm_pre_release(sde_kms, state, false);\n",
                "\tvm_ops = sde_vm_get_ops(sde_kms);\n"
                "\tif (!vm_ops)\n"
                "\t\treturn -EINVAL;\n"
                "\tddev = sde_kms->dev;\n"
                "\n"
                "\tcrtc = sde_kms_vm_get_vm_crtc(state);\n"
                "\tif (!crtc)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tnew_cstate = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tif (!new_cstate)\n"
                "\t\treturn 0;\n"
                "\tcstate = to_sde_crtc_state(new_cstate);\n"
                "\tvm_req = sde_crtc_get_property(cstate, CRTC_PROP_VM_REQ_STATE);\n"
                "\tif (vm_req != VM_REQ_RELEASE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tsde_kms_vm_pre_release(sde_kms, state, false);\n",
            ),
            (
                "\tvm_ops = sde_vm_get_ops(sde_kms);\n"
                "\n"
                "\tcrtc = sde_kms_vm_get_vm_crtc(state);\n"
                "\tif (!crtc)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tnew_cstate = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tcstate = to_sde_crtc_state(new_cstate);\n"
                "\tvm_req = sde_crtc_get_property(cstate, CRTC_PROP_VM_REQ_STATE);\n"
                "\tif (vm_req != VM_REQ_RELEASE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* handle SDE pre-release */\n",
                "\tvm_ops = sde_vm_get_ops(sde_kms);\n"
                "\tif (!vm_ops)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcrtc = sde_kms_vm_get_vm_crtc(state);\n"
                "\tif (!crtc)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tnew_cstate = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tif (!new_cstate)\n"
                "\t\treturn 0;\n"
                "\tcstate = to_sde_crtc_state(new_cstate);\n"
                "\tvm_req = sde_crtc_get_property(cstate, CRTC_PROP_VM_REQ_STATE);\n"
                "\tif (vm_req != VM_REQ_RELEASE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* handle SDE pre-release */\n",
            ),
            (
                "\tkfree(sde_kms->dsi_displays);\n"
                "\tsde_kms->dsi_displays = NULL;\n"
                "\tsde_kms->dsi_display_count = 0;\n"
                "}\n",
                "\tkfree(sde_kms->dsi_displays);\n"
                "\tsde_kms->dsi_displays = NULL;\n"
                "\tsde_kms->dsi_display_count = 0;\n"
                "\n"
                "\tkfree(sde_kms->dp_displays);\n"
                "\tsde_kms->dp_displays = NULL;\n"
                "\tsde_kms->dp_display_count = 0;\n"
                "}\n",
            ),
            (
                "\t\trc = dsi_display_drm_ext_bridge_init(display,\n"
                "\t\t\t\t\tencoder, connector);\n"
                "\t\tif (rc) {\n"
                "\t\t\tSDE_ERROR(\"dsi %d ext bridge init failed\\n\", rc);\n"
                "\t\t\tdsi_display_drm_bridge_deinit(display);\n"
                "\t\t\tsde_connector_destroy(connector);\n"
                "\t\t\tsde_encoder_destroy(encoder);\n"
                "\t\t}\n",
                "\t\trc = dsi_display_drm_ext_bridge_init(display,\n"
                "\t\t\t\t\tencoder, connector);\n"
                "\t\tif (rc) {\n"
                "\t\t\tSDE_ERROR(\"dsi %d ext bridge init failed\\n\", rc);\n"
                "\t\t\tpriv->connectors[--priv->num_connectors] = NULL;\n"
                "\t\t\tpriv->encoders[--priv->num_encoders] = NULL;\n"
                "\t\t\tdsi_display_drm_bridge_deinit(display);\n"
                "\t\t\tsde_connector_destroy(connector);\n"
                "\t\t\tsde_encoder_destroy(encoder);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
            (
                "\t\tplane = sde_plane_init(dev, catalog->sspp[i].id, primary,\n"
                "\t\t\t\t(1UL << max_crtc_count) - 1, 0);\n"
                "\t\tif (IS_ERR(plane)) {\n"
                "\t\t\tSDE_ERROR(\"sde_plane_init failed\\n\");\n"
                "\t\t\tret = PTR_ERR(plane);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\tpriv->planes[priv->num_planes++] = plane;\n"
                "\n"
                "\t\tif (primary)\n"
                "\t\t\tprimary_planes[primary_planes_idx++] = plane;\n"
                "\n"
                "\t\tif (sde_hw_sspp_multirect_enabled(&catalog->sspp[i]) &&\n"
                "\t\t\tsde_is_custom_client()) {\n"
                "\t\t\tint priority =\n"
                "\t\t\t\tcatalog->sspp[i].sblk->smart_dma_priority;\n"
                "\t\t\tsspp_id[priority - 1] = catalog->sspp[i].id;\n"
                "\t\t\tmaster_plane_id[priority - 1] = plane->base.id;\n"
                "\t\t\tnum_virt_planes++;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/* Initialize smart DMA virtual planes */\n"
                "\tfor (i = 0; i < num_virt_planes; i++) {\n"
                "\t\tplane = sde_plane_init(dev, sspp_id[i], false,\n"
                "\t\t\t(1UL << max_crtc_count) - 1, master_plane_id[i]);\n"
                "\t\tif (IS_ERR(plane)) {\n"
                "\t\t\tSDE_ERROR(\"sde_plane for virtual SSPP init failed\\n\");\n"
                "\t\t\tret = PTR_ERR(plane);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\tpriv->planes[priv->num_planes++] = plane;\n"
                "\t}\n",
                "\t\tif (priv->num_planes >= ARRAY_SIZE(priv->planes)) {\n"
                "\t\t\tSDE_ERROR(\"planes array full\\n\");\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\tplane = sde_plane_init(dev, catalog->sspp[i].id, primary,\n"
                "\t\t\t\t(1UL << max_crtc_count) - 1, 0);\n"
                "\t\tif (IS_ERR(plane)) {\n"
                "\t\t\tSDE_ERROR(\"sde_plane_init failed\\n\");\n"
                "\t\t\tret = PTR_ERR(plane);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\tpriv->planes[priv->num_planes++] = plane;\n"
                "\n"
                "\t\tif (primary && primary_planes_idx < ARRAY_SIZE(primary_planes))\n"
                "\t\t\tprimary_planes[primary_planes_idx++] = plane;\n"
                "\n"
                "\t\tif (sde_hw_sspp_multirect_enabled(&catalog->sspp[i]) &&\n"
                "\t\t\tsde_is_custom_client()) {\n"
                "\t\t\tint priority =\n"
                "\t\t\t\tcatalog->sspp[i].sblk->smart_dma_priority;\n"
                "\t\t\tif (priority <= 0 || priority > MAX_PLANES) {\n"
                "\t\t\t\tSDE_ERROR(\"invalid smart_dma_priority %d\\n\",\n"
                "\t\t\t\t\t\tpriority);\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n"
                "\t\t\tsspp_id[priority - 1] = catalog->sspp[i].id;\n"
                "\t\t\tmaster_plane_id[priority - 1] = plane->base.id;\n"
                "\t\t\tnum_virt_planes++;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/* Initialize smart DMA virtual planes */\n"
                "\tfor (i = 0; i < num_virt_planes && i < MAX_PLANES; i++) {\n"
                "\t\tif (priv->num_planes >= ARRAY_SIZE(priv->planes)) {\n"
                "\t\t\tSDE_ERROR(\"planes array full for virt SSPP\\n\");\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\tplane = sde_plane_init(dev, sspp_id[i], false,\n"
                "\t\t\t(1UL << max_crtc_count) - 1, master_plane_id[i]);\n"
                "\t\tif (IS_ERR(plane)) {\n"
                "\t\t\tSDE_ERROR(\"sde_plane for virtual SSPP init failed\\n\");\n"
                "\t\t\tret = PTR_ERR(plane);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\tpriv->planes[priv->num_planes++] = plane;\n"
                "\t}\n",
            ),
            (
                "\tif (sde_kms->sid)\n"
                "\t\tmsm_iounmap(pdev, sde_kms->sid);\n"
                "\tsde_kms->sid = NULL;\n",
                "\tkfree(sde_kms->hw_uidle);\n"
                "\tsde_kms->hw_uidle = NULL;\n"
                "\n"
                "\tkfree(sde_kms->hw_sid);\n"
                "\tsde_kms->hw_sid = NULL;\n"
                "\n"
                "\tif (sde_kms->sid)\n"
                "\t\tmsm_iounmap(pdev, sde_kms->sid);\n"
                "\tsde_kms->sid = NULL;\n",
            ),
            (
                "\tcrtc_state = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tc_state = to_sde_crtc_state(crtc_state);\n"
                "\n"
                "\t_sde_crtc_clear_dim_layers_v1(crtc_state);\n",
                "\tcrtc_state = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tif (!crtc_state)\n"
                "\t\treturn;\n"
                "\tc_state = to_sde_crtc_state(crtc_state);\n"
                "\n"
                "\t_sde_crtc_clear_dim_layers_v1(crtc_state);\n",
            ),
            (
                "\tdrm_for_each_connector_iter(tmp_conn, &conn_iter) {\n"
                "\t\tif (enc == tmp_conn->state->best_encoder) {\n",
                "\tdrm_for_each_connector_iter(tmp_conn, &conn_iter) {\n"
                "\t\tif (tmp_conn->state && enc == tmp_conn->state->best_encoder) {\n",
            ),
            (
                "\tdrm_connector_list_iter_begin(dev, &conn_iter);\n"
                "\tdrm_for_each_connector_iter(conn, &conn_iter) {\n"
                "\t\tconn_state = drm_atomic_get_connector_state(state, conn);\n"
                "\t\tif (IS_ERR(conn_state)) {\n"
                "\t\t\tret = PTR_ERR(conn_state);\n"
                "\t\t\tSDE_ERROR(\"error %d getting connector %d state\\n\",\n"
                "\t\t\t\t\tret, DRMID(conn));\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = sde_connector_helper_reset_custom_properties(conn,\n"
                "\t\t\t\tconn_state);\n"
                "\t\tif (ret) {\n"
                "\t\t\tSDE_ERROR(\"error %d resetting connector props %d\\n\",\n"
                "\t\t\t\t\tret, DRMID(conn));\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n"
                "\tdrm_connector_list_iter_end(&conn_iter);\n",
                "\tdrm_connector_list_iter_begin(dev, &conn_iter);\n"
                "\tdrm_for_each_connector_iter(conn, &conn_iter) {\n"
                "\t\tconn_state = drm_atomic_get_connector_state(state, conn);\n"
                "\t\tif (IS_ERR(conn_state)) {\n"
                "\t\t\tret = PTR_ERR(conn_state);\n"
                "\t\t\tSDE_ERROR(\"error %d getting connector %d state\\n\",\n"
                "\t\t\t\t\tret, DRMID(conn));\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = sde_connector_helper_reset_custom_properties(conn,\n"
                "\t\t\t\tconn_state);\n"
                "\t\tif (ret) {\n"
                "\t\t\tSDE_ERROR(\"error %d resetting connector props %d\\n\",\n"
                "\t\t\t\t\tret, DRMID(conn));\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tdrm_connector_list_iter_end(&conn_iter);\n",
            ),
            (
                "\tstruct drm_crtc_state *new_cstate, *old_cstate, *active_cstate;\n",
                "\tstruct drm_crtc_state *new_cstate, *old_cstate, *active_cstate = NULL;\n",
            ),
            (
                "\tif (active_crtc) {\n"
                "\t\tdrm_for_each_encoder_mask(encoder, active_crtc->dev,\n"
                "\t\t\t\tactive_cstate->encoder_mask)\n"
                "\t\t\tcrtc_encoder_cnt++;\n"
                "\t}\n"
                "\n"
                "\tSDE_EVT32(old_vm_req, new_vm_req, vm_ops->vm_owns_hw(sde_kms));\n"
                "\tSDE_DEBUG(\"VM  o_state:%d, n_state:%d, hw_owner:%d\\n\", old_vm_req,\n"
                "\t\t\tnew_vm_req, vm_ops->vm_owns_hw(sde_kms));\n"
                "\n"
                "\tfor_each_new_connector_in_state(state, connector, new_connstate, i) {\n"
                "\t\tint conn_mask = active_cstate->connector_mask;\n"
                "\n"
                "\t\tif (drm_connector_mask(connector) & conn_mask) {\n"
                "\t\t\tsde_conn = to_sde_connector(connector);\n"
                "\t\t\tdsi_display = (struct dsi_display *) sde_conn->display;\n",
                "\tif (active_crtc && active_cstate) {\n"
                "\t\tdrm_for_each_encoder_mask(encoder, active_crtc->dev,\n"
                "\t\t\t\tactive_cstate->encoder_mask)\n"
                "\t\t\tcrtc_encoder_cnt++;\n"
                "\t}\n"
                "\n"
                "\tSDE_EVT32(old_vm_req, new_vm_req, vm_ops->vm_owns_hw(sde_kms));\n"
                "\tSDE_DEBUG(\"VM  o_state:%d, n_state:%d, hw_owner:%d\\n\", old_vm_req,\n"
                "\t\t\tnew_vm_req, vm_ops->vm_owns_hw(sde_kms));\n"
                "\n"
                "\tfor_each_new_connector_in_state(state, connector, new_connstate, i) {\n"
                "\t\tint conn_mask = active_cstate ? active_cstate->connector_mask : 0;\n"
                "\n"
                "\t\tif (drm_connector_mask(connector) & conn_mask) {\n"
                "\t\t\tsde_conn = to_sde_connector(connector);\n"
                "\t\t\tdsi_display = (struct dsi_display *) sde_conn->display;\n"
                "\t\t\tif (!dsi_display)\n"
                "\t\t\t\tcontinue;\n",
            ),
            (
                "\tif (!kms || !state) {\n"
                "\t\treturn -EINVAL;\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t}\n",
                "\tif (!kms || !state) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tnew_cstate = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tcstate = to_sde_crtc_state(new_cstate);\n"
                "\tvm_req = sde_crtc_get_property(cstate, CRTC_PROP_VM_REQ_STATE);\n"
                "\tif (vm_req != VM_REQ_ACQUIRE)\n"
                "\t\treturn;\n",
                "\tnew_cstate = drm_atomic_get_new_crtc_state(state, crtc);\n"
                "\tif (!new_cstate)\n"
                "\t\treturn;\n"
                "\tcstate = to_sde_crtc_state(new_cstate);\n"
                "\tvm_req = sde_crtc_get_property(cstate, CRTC_PROP_VM_REQ_STATE);\n"
                "\tif (vm_req != VM_REQ_ACQUIRE)\n"
                "\t\treturn;\n",
            ),
            (
                "\t\tfor (j = 0; j < splash_display->pipe_cnt; j++) {\n",
                "\t\tfor (j = 0; j < splash_display->pipe_cnt &&\n"
                "\t\t\t\tj < ARRAY_SIZE(splash_display->pipes); j++) {\n",
            ),
            (
                "\t\trc = dsi_display_get_info(NULL, &info, display);\n"
                "\t\tif (rc) {\n"
                "\t\t\tSDE_ERROR(\"%s: dsi get_info failed: %d\\n\",\n"
                "\t\t\t\t\trc, __func__);\n"
                "\t\t\tencoder = NULL;\n"
                "\t\t}\n",
                "\t\trc = dsi_display_get_info(NULL, &info, display);\n"
                "\t\tif (rc) {\n"
                "\t\t\tSDE_ERROR(\"%s: dsi get_info failed: %d\\n\",\n"
                "\t\t\t\t\t__func__, rc);\n"
                "\t\t\tencoder = NULL;\n"
                "\t\t}\n",
            ),
            (
                "\t/* dsi */\n"
                "\tfor (i = 0; i < sde_kms->dsi_display_count; ++i) {\n",
                "\t/* dsi */\n"
                "\tfor (i = 0; i < sde_kms->dsi_display_count &&\n"
                "\t\t\ti < ARRAY_SIZE(sde_kms->splash_data.splash_display); ++i) {\n",
            ),
            (
                "\t\t\tdrm_mode = list_first_entry(&connector->modes,\n"
                "\t\t\t\tstruct drm_display_mode, head);\n",
                "\t\t\tdrm_mode = list_first_entry_or_null(&connector->modes,\n"
                "\t\t\t\tstruct drm_display_mode, head);\n",
            ),
            (
                "\t\tsplash_display = &sde_kms->splash_data.splash_display[splash_index];\n"
                "\t\tif (splash_display->cont_splash_enabled) {\n",
                "\t\tif (splash_index >= ARRAY_SIZE(sde_kms->splash_data.splash_display))\n"
                "\t\t\tbreak;\n"
                "\t\tsplash_display = &sde_kms->splash_data.splash_display[splash_index];\n"
                "\t\tif (splash_display->cont_splash_enabled) {\n",
            ),
            (
                "\tif (!kms || !hdisplay) {\n"
                "\t\tSDE_ERROR(\"invalid input args\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsde_kms = to_sde_kms(kms);\n"
                "\tmax_dsc_width = sde_kms->catalog->max_dsc_width;\n"
                "\t*num_dsc = DIV_ROUND_UP(hdisplay, max_dsc_width);\n",
                "\tif (!kms || !hdisplay || !num_dsc) {\n"
                "\t\tSDE_ERROR(\"invalid input args\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tsde_kms = to_sde_kms(kms);\n"
                "\tif (!sde_kms->catalog || !sde_kms->catalog->max_dsc_width) {\n"
                "\t\tSDE_ERROR(\"invalid max_dsc_width\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmax_dsc_width = sde_kms->catalog->max_dsc_width;\n"
                "\t*num_dsc = DIV_ROUND_UP(hdisplay, max_dsc_width);\n",
            ),
            (
                "\tstate = drm_atomic_state_alloc(dev);\n"
                "\tif (!state) {\n"
                "\t\tDRM_ERROR(\"failed to allocate atomic state, %d\\n\", ret);\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tstate = drm_atomic_state_alloc(dev);\n"
                "\tif (!state) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tDRM_ERROR(\"failed to allocate atomic state, %d\\n\", ret);\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "\t\tif (sde_encoder_in_clone_mode(conn->encoder))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tcrtc_id = drm_crtc_index(conn->state->crtc);\n"
                "\t\tif (priv->disp_thread[crtc_id].thread)\n",
                "\t\tif (!conn->encoder || !conn->state || !conn->state->crtc ||\n"
                "\t\t\t\tsde_encoder_in_clone_mode(conn->encoder))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tcrtc_id = drm_crtc_index(conn->state->crtc);\n"
                "\t\tif (crtc_id < ARRAY_SIZE(priv->disp_thread) &&\n"
                "\t\t\t\tpriv->disp_thread[crtc_id].thread)\n",
            ),
            (
                "\tif (IS_ERR_OR_NULL(sde_kms->suspend_state)) {\n"
                "\t\tret = PTR_ERR(sde_kms->suspend_state);\n"
                "\t\tDRM_ERROR(\"failed to back up suspend state, %d\\n\", ret);\n"
                "\t\tsde_kms->suspend_state = NULL;\n"
                "\t\tgoto unlock;\n"
                "\t}\n",
                "\tif (IS_ERR_OR_NULL(sde_kms->suspend_state)) {\n"
                "\t\tret = sde_kms->suspend_state ?\n"
                "\t\t\t\tPTR_ERR(sde_kms->suspend_state) : -ENOMEM;\n"
                "\t\tDRM_ERROR(\"failed to back up suspend state, %d\\n\", ret);\n"
                "\t\tsde_kms->suspend_state = NULL;\n"
                "\t\tgoto unlock;\n"
                "\t}\n",
            ),
            (
                "static void sde_kms_handle_power_event(u32 event_type, void *usr)\n"
                "{\n"
                "\tstruct sde_kms *sde_kms = usr;\n"
                "\tstruct msm_kms *msm_kms;\n"
                "\n"
                "\tmsm_kms = &sde_kms->base;\n"
                "\tif (!sde_kms)\n"
                "\t\treturn;\n",
                "static void sde_kms_handle_power_event(u32 event_type, void *usr)\n"
                "{\n"
                "\tstruct sde_kms *sde_kms = usr;\n"
                "\tstruct msm_kms *msm_kms;\n"
                "\n"
                "\tif (!sde_kms)\n"
                "\t\treturn;\n"
                "\tmsm_kms = &sde_kms->base;\n",
            ),
            (
                "\tsde_kms->hw_intr = sde_hw_intr_init(sde_kms->mmio, sde_kms->catalog);\n"
                "\tif (IS_ERR_OR_NULL(sde_kms->hw_intr)) {\n"
                "\t\trc = PTR_ERR(sde_kms->hw_intr);\n"
                "\t\tSDE_ERROR(\"hw_intr init failed: %d\\n\", rc);\n"
                "\t\tsde_kms->hw_intr = NULL;\n"
                "\t\tgoto hw_intr_init_err;\n"
                "\t}\n",
                "\tsde_kms->hw_intr = sde_hw_intr_init(sde_kms->mmio, sde_kms->catalog);\n"
                "\tif (IS_ERR_OR_NULL(sde_kms->hw_intr)) {\n"
                "\t\trc = sde_kms->hw_intr ? PTR_ERR(sde_kms->hw_intr) : -EINVAL;\n"
                "\t\tSDE_ERROR(\"hw_intr init failed: %d\\n\", rc);\n"
                "\t\tsde_kms->hw_intr = NULL;\n"
                "\t\tgoto hw_intr_init_err;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 0; i < sde_kms->catalog->vbif_count; i++) {\n"
                "\t\tu32 vbif_idx = sde_kms->catalog->vbif[i].id;\n"
                "\n"
                "\t\tsde_kms->hw_vbif[i] = sde_hw_vbif_init(vbif_idx,\n"
                "\t\t\t\tsde_kms->vbif[vbif_idx], sde_kms->catalog);\n"
                "\t\tif (IS_ERR_OR_NULL(sde_kms->hw_vbif[vbif_idx])) {\n"
                "\t\t\trc = PTR_ERR(sde_kms->hw_vbif[vbif_idx]);\n"
                "\t\t\tif (!sde_kms->hw_vbif[vbif_idx])\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\tSDE_ERROR(\"failed to init vbif %d: %d\\n\", vbif_idx, rc);\n"
                "\t\t\tsde_kms->hw_vbif[vbif_idx] = NULL;\n"
                "\t\t\tgoto power_error;\n"
                "\t\t}\n"
                "\t}\n",
                "\tfor (i = 0; i < sde_kms->catalog->vbif_count; i++) {\n"
                "\t\tu32 vbif_idx = sde_kms->catalog->vbif[i].id;\n"
                "\n"
                "\t\tif (vbif_idx >= VBIF_MAX) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tSDE_ERROR(\"invalid vbif_idx %u\\n\", vbif_idx);\n"
                "\t\t\tgoto power_error;\n"
                "\t\t}\n"
                "\t\tsde_kms->hw_vbif[vbif_idx] = sde_hw_vbif_init(vbif_idx,\n"
                "\t\t\t\tsde_kms->vbif[vbif_idx], sde_kms->catalog);\n"
                "\t\tif (IS_ERR_OR_NULL(sde_kms->hw_vbif[vbif_idx])) {\n"
                "\t\t\trc = PTR_ERR(sde_kms->hw_vbif[vbif_idx]);\n"
                "\t\t\tif (!sde_kms->hw_vbif[vbif_idx])\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\tSDE_ERROR(\"failed to init vbif %d: %d\\n\", vbif_idx, rc);\n"
                "\t\t\tsde_kms->hw_vbif[vbif_idx] = NULL;\n"
                "\t\t\tgoto power_error;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(sde_kms->hw_sid)) {\n"
                "\t\t\trc = PTR_ERR(sde_kms->hw_sid);\n"
                "\t\t\tSDE_ERROR(\"failed to init sid %ld\\n\", rc);\n"
                "\t\t\tsde_kms->hw_sid = NULL;\n"
                "\t\t\tgoto power_error;\n"
                "\t\t}\n",
                "\t\tif (IS_ERR_OR_NULL(sde_kms->hw_sid)) {\n"
                "\t\t\trc = sde_kms->hw_sid ? PTR_ERR(sde_kms->hw_sid) : -EINVAL;\n"
                "\t\t\tSDE_ERROR(\"failed to init sid %d\\n\", rc);\n"
                "\t\t\tsde_kms->hw_sid = NULL;\n"
                "\t\t\tgoto power_error;\n"
                "\t\t}\n",
            ),
            (
                "genpd_err:\n"
                "drm_obj_init_err:\n"
                "\tsde_core_perf_destroy(&sde_kms->perf);\n"
                "hw_intr_init_err:\n"
                "perf_err:\n"
                "power_error:\n",
                "drm_obj_init_err:\n"
                "\tsde_core_perf_destroy(&sde_kms->perf);\n"
                "hw_intr_init_err:\n"
                "perf_err:\n"
                "genpd_err:\n"
                "power_error:\n",
            ),
            (
                "\tirq_num = platform_get_irq(to_platform_device(sde_kms->dev->dev), 0);\n"
                "\tSDE_DEBUG(\"Registering for notification of irq_num: %d\\n\", irq_num);\n"
                "\tirq_set_affinity_notifier(irq_num, &sde_kms->affinity_notify);\n",
                "\tirq_num = platform_get_irq(to_platform_device(sde_kms->dev->dev), 0);\n"
                "\tSDE_DEBUG(\"Registering for notification of irq_num: %d\\n\", irq_num);\n"
                "\tif (irq_num >= 0)\n"
                "\t\tirq_set_affinity_notifier(irq_num, &sde_kms->affinity_notify);\n",
            ),
            (
                "\tif (sde_kms->splash_data.num_splash_displays != 1) {\n"
                "\t\tSDE_ERROR(\"no. of displays not supported:%d\\n\",\n"
                "\t\t\t\tsde_kms->splash_data.num_splash_displays);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tret = sde_kms_cont_splash_config(&sde_kms->base, state);\n"
                "\tif (ret) {\n"
                "\t\tSDE_ERROR(\"error in setting handoff configs\\n\");\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\t/**\n"
                "\t * fill-in vote for the continuous splash hanodff path, which will be\n"
                "\t * removed on the successful first commit.\n"
                "\t */\n"
                "\tpm_runtime_get_sync(sde_kms->dev->dev);\n",
                "\tif (sde_kms->splash_data.num_splash_displays != 1) {\n"
                "\t\tSDE_ERROR(\"no. of displays not supported:%d\\n\",\n"
                "\t\t\t\tsde_kms->splash_data.num_splash_displays);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tret = sde_kms_cont_splash_config(&sde_kms->base, state);\n"
                "\tif (ret) {\n"
                "\t\tSDE_ERROR(\"error in setting handoff configs\\n\");\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\t/**\n"
                "\t * fill-in vote for the continuous splash hanodff path, which will be\n"
                "\t * removed on the successful first commit.\n"
                "\t */\n"
                "\tret = pm_runtime_get_sync(sde_kms->dev->dev);\n"
                "\tif (ret < 0) {\n"
                "\t\tpm_runtime_put_noidle(sde_kms->dev->dev);\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 14. techpack/display/msm/sde/sde_kms_utils.c
    #     - Guard str && staged_len < SDE_KMS_INFO_MAX_SIZE in sde_kms_info_append
    #     - Bound rois->num_rects to ARRAY_SIZE(rois->roi) & prevent u16 underflow
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_kms_utils.c",
        "/* COS17_R8_W2B_SDE_KMS_UTILS_FIX */",
        "sde_kms_utils.c NULL, ROI OOB read, and rectangle underflow fixes",
        [
            (
                "void sde_kms_info_append(struct sde_kms_info *info,\n"
                "\t\tconst char *str)\n"
                "{\n"
                "\tuint32_t len;\n"
                "\n"
                "\tif (info) {\n",
                "void sde_kms_info_append(struct sde_kms_info *info,\n"
                "\t\tconst char *str)\n"
                "{\n"
                "\tuint32_t len;\n"
                "\n"
                "\t/* COS17_R8_W2B_SDE_KMS_UTILS_FIX */\n"
                "\tif (info && str && info->staged_len < SDE_KMS_INFO_MAX_SIZE) {\n",
            ),
            (
                "\t/* aggregate all clipping rectangles together for overall roi */\n"
                "\tfor (i = 0; i < rois->num_rects; i++) {\n",
                "\t/* aggregate all clipping rectangles together for overall roi */\n"
                "\tfor (i = 0; i < rois->num_rects && i < ARRAY_SIZE(rois->roi); i++) {\n",
            ),
            (
                "\tif (clip.x2  && clip.y2) {\n"
                "\t\tresult->x = clip.x1;\n"
                "\t\tresult->y = clip.y1;\n"
                "\t\tresult->w = clip.x2 - clip.x1;\n"
                "\t\tresult->h = clip.y2 - clip.y1;\n"
                "\t}\n",
                "\tif (clip.x2 > clip.x1 && clip.y2 > clip.y1) {\n"
                "\t\tresult->x = clip.x1;\n"
                "\t\tresult->y = clip.y1;\n"
                "\t\tresult->w = clip.x2 - clip.x1;\n"
                "\t\tresult->h = clip.y2 - clip.y1;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 15. techpack/display/msm/sde/sde_plane.c
    #     - Guard psde->pipe_hw in src_split_order, get/clear_ubwc_error
    #     - Fix missing format arg in sde_plane_set_sid
    #     - Guard !crtc and LUT pointers in _sde_plane_set_qos_lut
    #     - Fix pm_runtime_put_noidle leak on pm_runtime_get_sync fail in danger_signal_ctrl
    #     - Fix divide-by-zero in scaler3, scaler2, pixel_ext, allow_uidle, capabilities_blob
    #     - Validate blob size in sde_color_process_plane_setup (preserving NULL disables!)
    #     - Guard NULL drm_format_info in _sde_plane_setup_scaler
    #     - Guard NULL msm_framebuffer_format in rot/sspp atomic_check
    #     - Guard NULL plane/pipe_hw/cap in sde_plane_validate_multirect_v2
    #     - Fix msm_framebuffer_cleanup leak in sde_plane_prepare_fb on layout fail
    #     - Bound num_planes to ARRAY_SIZE(fb->obj) in _sde_plane_validate_fb
    #     - Guard !old_state in _sde_plane_sspp_atomic_check_mode_changed
    #     - Guard splash_display->encoder->crtc NULL in _sde_plane_validate_shared_crtc
    #     - Guard crtc_roi NULL in _sde_plane_update_roi_config
    #     - Bound idx < ARRAY_SIZE(plane_prop_array) in sde_plane_sspp_atomic_update
    #     - Guard x2 < x1 || y2 < y1 underflow in _sde_plane_set_excl_rect_v1
    #     - Guard property NULL in sde_plane_atomic_set_property debug print
    #     - Unlink psde->mplane_list in sde_plane_destroy & sde_plane_init clean_plane (UAF!)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_plane.c",
        "/* COS17_R8_W2B_SDE_PLANE_FIX */",
        "sde_plane.c pm_runtime/fb/mplane_list UAF/leaks, div0, OOB, blob size, and NULL fixes",
        [
            (
                "\tpsde = to_sde_plane(plane);\n"
                "\tif (psde->pipe_hw->ops.set_src_split_order)\n",
                "\t/* COS17_R8_W2B_SDE_PLANE_FIX */\n"
                "\tpsde = to_sde_plane(plane);\n"
                "\tif (psde->pipe_hw && psde->pipe_hw->ops.set_src_split_order)\n",
            ),
            (
                "\tif (!plane || !plane->dev) {\n"
                "\t\tSDE_ERROR(\"invalid plane %d\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (!plane || !plane->dev) {\n"
                "\t\tSDE_ERROR(\"invalid plane %d\\n\", !plane);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tif (!plane || !fb) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (!plane || !crtc || !fb) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tindex = (fps_index * SDE_QOS_LUT_USAGE_MAX) + lut_index;\n"
                "\tpsde->pipe_qos_cfg.danger_lut = perf->danger_lut[index];\n"
                "\tpsde->pipe_qos_cfg.safe_lut = perf->safe_lut[index];\n"
                "\tpsde->pipe_qos_cfg.creq_lut = perf->creq_lut[index];\n",
                "\tif (!perf->danger_lut || !perf->safe_lut || !perf->creq_lut)\n"
                "\t\treturn;\n"
                "\n"
                "\tindex = (fps_index * SDE_QOS_LUT_USAGE_MAX) + lut_index;\n"
                "\tpsde->pipe_qos_cfg.danger_lut = perf->danger_lut[index];\n"
                "\tpsde->pipe_qos_cfg.safe_lut = perf->safe_lut[index];\n"
                "\tpsde->pipe_qos_cfg.creq_lut = perf->creq_lut[index];\n",
            ),
            (
                "\trc = pm_runtime_get_sync(plane->dev->dev);\n"
                "\tif (rc < 0) {\n"
                "\t\tSDE_ERROR(\"failed to enable power resource %d\\n\", rc);\n"
                "\t\tSDE_EVT32(rc, SDE_EVTLOG_ERROR);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\trc = pm_runtime_get_sync(plane->dev->dev);\n"
                "\tif (rc < 0) {\n"
                "\t\tpm_runtime_put_noidle(plane->dev->dev);\n"
                "\t\tSDE_ERROR(\"failed to enable power resource %d\\n\", rc);\n"
                "\t\tSDE_EVT32(rc, SDE_EVTLOG_ERROR);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\tif (inline_rotation)\n"
                "\t\tswap(src_w, src_h);\n"
                "\n"
                "\tdecimated = DECIMATED_DIMENSION(src_w,\n"
                "\t\t\tpsde->pipe_cfg.horz_decimation);\n"
                "\tscale_cfg->phase_step_x[SDE_SSPP_COMP_0] =\n"
                "\t\tmult_frac((1 << PHASE_STEP_SHIFT), decimated, dst_w);\n",
                "\tif (inline_rotation)\n"
                "\t\tswap(src_w, src_h);\n"
                "\n"
                "\tif (!dst_w || !dst_h || !chroma_subsmpl_h || !chroma_subsmpl_v) {\n"
                "\t\tSDE_ERROR_PLANE(psde, \"invalid scaler3 dims %ux%u\\n\",\n"
                "\t\t\t\tdst_w, dst_h);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tdecimated = DECIMATED_DIMENSION(src_w,\n"
                "\t\t\tpsde->pipe_cfg.horz_decimation);\n"
                "\tscale_cfg->phase_step_x[SDE_SSPP_COMP_0] =\n"
                "\t\tmult_frac((1 << PHASE_STEP_SHIFT), decimated, dst_w);\n",
            ),
            (
                "\t/* calculate phase steps, leave init phase as zero */\n"
                "\tphase_steps[SDE_SSPP_COMP_0] =\n"
                "\t\tmult_frac(1 << PHASE_STEP_SHIFT, src, dst);\n",
                "\tif (!dst || !chroma_subsampling)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* calculate phase steps, leave init phase as zero */\n"
                "\tphase_steps[SDE_SSPP_COMP_0] =\n"
                "\t\tmult_frac(1 << PHASE_STEP_SHIFT, src, dst);\n",
            ),
            (
                "\t\tfor (i = 0; i < SDE_MAX_PLANES; i++) {\n"
                "\t\t\tsrc_work = decimated_src;\n"
                "\t\t\tif (i == SDE_SSPP_COMP_1_2 || i == SDE_SSPP_COMP_2)\n"
                "\t\t\t\tsrc_work /= chroma_subsampling;\n",
                "\t\tif (!chroma_subsampling)\n"
                "\t\t\treturn;\n"
                "\n"
                "\t\tfor (i = 0; i < SDE_MAX_PLANES; i++) {\n"
                "\t\t\tsrc_work = decimated_src;\n"
                "\t\t\tif (i == SDE_SSPP_COMP_1_2 || i == SDE_SSPP_COMP_2)\n"
                "\t\t\t\tsrc_work /= chroma_subsampling;\n",
            ),
            (
                "\tif (psde->pipe_hw->ops.setup_pa_memcolor) {\n"
                "\t\t/* Skin memory color setup */\n"
                "\t\tmemcol = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t\t&memcol_sz,\n"
                "\t\t\t\t\tPLANE_PROP_SKIN_COLOR);\n"
                "\t\tpsde->pipe_hw->ops.setup_pa_memcolor(psde->pipe_hw,\n"
                "\t\t\t\t\tMEMCOLOR_SKIN, memcol);\n"
                "\n"
                "\t\t/* Sky memory color setup */\n"
                "\t\tmemcol = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t\t&memcol_sz,\n"
                "\t\t\t\t\tPLANE_PROP_SKY_COLOR);\n"
                "\t\tpsde->pipe_hw->ops.setup_pa_memcolor(psde->pipe_hw,\n"
                "\t\t\t\t\tMEMCOLOR_SKY, memcol);\n"
                "\n"
                "\t\t/* Foliage memory color setup */\n"
                "\t\tmemcol = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t\t&memcol_sz,\n"
                "\t\t\t\t\tPLANE_PROP_FOLIAGE_COLOR);\n"
                "\t\tpsde->pipe_hw->ops.setup_pa_memcolor(psde->pipe_hw,\n"
                "\t\t\t\t\tMEMCOLOR_FOLIAGE, memcol);\n"
                "\t}\n"
                "\n"
                "\tif (pstate->dirty & SDE_PLANE_DIRTY_VIG_GAMUT &&\n"
                "\t\t\tpsde->pipe_hw->ops.setup_vig_gamut) {\n"
                "\t\tvig_gamut = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t&size,\n"
                "\t\t\t\tPLANE_PROP_VIG_GAMUT);\n"
                "\t\thw_cfg.last_feature = 0;\n"
                "\t\thw_cfg.ctl = ctl;\n"
                "\t\thw_cfg.len = sizeof(struct drm_msm_3d_gamut);\n"
                "\t\thw_cfg.payload = vig_gamut;\n"
                "\t\tpsde->pipe_hw->ops.setup_vig_gamut(psde->pipe_hw, &hw_cfg);\n"
                "\t}\n"
                "\n"
                "\tif (pstate->dirty & SDE_PLANE_DIRTY_VIG_IGC &&\n"
                "\t\t\tpsde->pipe_hw->ops.setup_vig_igc) {\n"
                "\t\tigc = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t&size,\n"
                "\t\t\t\tPLANE_PROP_VIG_IGC);\n"
                "\t\thw_cfg.last_feature = 0;\n"
                "\t\thw_cfg.ctl = ctl;\n"
                "\t\thw_cfg.len = sizeof(struct drm_msm_igc_lut);\n"
                "\t\thw_cfg.payload = igc;\n"
                "\t\tpsde->pipe_hw->ops.setup_vig_igc(psde->pipe_hw, &hw_cfg);\n"
                "\t}\n"
                "\n"
                "\tif (pstate->dirty & SDE_PLANE_DIRTY_DMA_IGC &&\n"
                "\t\t\tpsde->pipe_hw->ops.setup_dma_igc) {\n"
                "\t\tigc = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t&size,\n"
                "\t\t\t\tPLANE_PROP_DMA_IGC);\n"
                "\t\thw_cfg.last_feature = 0;\n"
                "\t\thw_cfg.ctl = ctl;\n"
                "\t\thw_cfg.len = sizeof(struct drm_msm_igc_lut);\n"
                "\t\thw_cfg.payload = igc;\n"
                "\t\tpsde->pipe_hw->ops.setup_dma_igc(psde->pipe_hw, &hw_cfg,\n"
                "\t\t\t\tpstate->multirect_index);\n"
                "\t}\n"
                "\n"
                "\tif (pstate->dirty & SDE_PLANE_DIRTY_DMA_GC &&\n"
                "\t\t\tpsde->pipe_hw->ops.setup_dma_gc) {\n"
                "\t\tgc = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t&size,\n"
                "\t\t\t\tPLANE_PROP_DMA_GC);\n"
                "\t\thw_cfg.last_feature = 0;\n"
                "\t\thw_cfg.ctl = ctl;\n"
                "\t\thw_cfg.len = sizeof(struct drm_msm_pgc_lut);\n"
                "\t\thw_cfg.payload = gc;\n"
                "\t\tpsde->pipe_hw->ops.setup_dma_gc(psde->pipe_hw, &hw_cfg,\n"
                "\t\t\t\tpstate->multirect_index);\n"
                "\t}\n",
                "\tif (psde->pipe_hw->ops.setup_pa_memcolor) {\n"
                "\t\t/* Skin memory color setup */\n"
                "\t\tmemcol = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t\t&memcol_sz,\n"
                "\t\t\t\t\tPLANE_PROP_SKIN_COLOR);\n"
                "\t\tif (!memcol || memcol_sz == sizeof(struct drm_msm_memcol))\n"
                "\t\t\tpsde->pipe_hw->ops.setup_pa_memcolor(psde->pipe_hw,\n"
                "\t\t\t\t\t\tMEMCOLOR_SKIN, memcol);\n"
                "\n"
                "\t\t/* Sky memory color setup */\n"
                "\t\tmemcol = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t\t&memcol_sz,\n"
                "\t\t\t\t\tPLANE_PROP_SKY_COLOR);\n"
                "\t\tif (!memcol || memcol_sz == sizeof(struct drm_msm_memcol))\n"
                "\t\t\tpsde->pipe_hw->ops.setup_pa_memcolor(psde->pipe_hw,\n"
                "\t\t\t\t\t\tMEMCOLOR_SKY, memcol);\n"
                "\n"
                "\t\t/* Foliage memory color setup */\n"
                "\t\tmemcol = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t\t&memcol_sz,\n"
                "\t\t\t\t\tPLANE_PROP_FOLIAGE_COLOR);\n"
                "\t\tif (!memcol || memcol_sz == sizeof(struct drm_msm_memcol))\n"
                "\t\t\tpsde->pipe_hw->ops.setup_pa_memcolor(psde->pipe_hw,\n"
                "\t\t\t\t\t\tMEMCOLOR_FOLIAGE, memcol);\n"
                "\t}\n"
                "\n"
                "\tif (pstate->dirty & SDE_PLANE_DIRTY_VIG_GAMUT &&\n"
                "\t\t\tpsde->pipe_hw->ops.setup_vig_gamut) {\n"
                "\t\tvig_gamut = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t&size,\n"
                "\t\t\t\tPLANE_PROP_VIG_GAMUT);\n"
                "\t\thw_cfg.last_feature = 0;\n"
                "\t\thw_cfg.ctl = ctl;\n"
                "\t\thw_cfg.len = (size <= U32_MAX) ? (u32)size : 0;\n"
                "\t\thw_cfg.payload = vig_gamut;\n"
                "\t\tpsde->pipe_hw->ops.setup_vig_gamut(psde->pipe_hw, &hw_cfg);\n"
                "\t}\n"
                "\n"
                "\tif (pstate->dirty & SDE_PLANE_DIRTY_VIG_IGC &&\n"
                "\t\t\tpsde->pipe_hw->ops.setup_vig_igc) {\n"
                "\t\tigc = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t&size,\n"
                "\t\t\t\tPLANE_PROP_VIG_IGC);\n"
                "\t\thw_cfg.last_feature = 0;\n"
                "\t\thw_cfg.ctl = ctl;\n"
                "\t\thw_cfg.len = (size <= U32_MAX) ? (u32)size : 0;\n"
                "\t\thw_cfg.payload = igc;\n"
                "\t\tpsde->pipe_hw->ops.setup_vig_igc(psde->pipe_hw, &hw_cfg);\n"
                "\t}\n"
                "\n"
                "\tif (pstate->dirty & SDE_PLANE_DIRTY_DMA_IGC &&\n"
                "\t\t\tpsde->pipe_hw->ops.setup_dma_igc) {\n"
                "\t\tigc = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t&size,\n"
                "\t\t\t\tPLANE_PROP_DMA_IGC);\n"
                "\t\thw_cfg.last_feature = 0;\n"
                "\t\thw_cfg.ctl = ctl;\n"
                "\t\thw_cfg.len = (size <= U32_MAX) ? (u32)size : 0;\n"
                "\t\thw_cfg.payload = igc;\n"
                "\t\tpsde->pipe_hw->ops.setup_dma_igc(psde->pipe_hw, &hw_cfg,\n"
                "\t\t\t\tpstate->multirect_index);\n"
                "\t}\n"
                "\n"
                "\tif (pstate->dirty & SDE_PLANE_DIRTY_DMA_GC &&\n"
                "\t\t\tpsde->pipe_hw->ops.setup_dma_gc) {\n"
                "\t\tgc = msm_property_get_blob(&psde->property_info,\n"
                "\t\t\t\t&pstate->property_state,\n"
                "\t\t\t\t&size,\n"
                "\t\t\t\tPLANE_PROP_DMA_GC);\n"
                "\t\thw_cfg.last_feature = 0;\n"
                "\t\thw_cfg.ctl = ctl;\n"
                "\t\thw_cfg.len = (size <= U32_MAX) ? (u32)size : 0;\n"
                "\t\thw_cfg.payload = gc;\n"
                "\t\tpsde->pipe_hw->ops.setup_dma_gc(psde->pipe_hw, &hw_cfg,\n"
                "\t\t\t\tpstate->multirect_index);\n"
                "\t}\n",
            ),
            (
                "\t/* don't chroma subsample if decimating */\n"
                "\tchroma_subsmpl_h = psde->pipe_cfg.horz_decimation ? 1 : info->hsub;\n"
                "\tchroma_subsmpl_v = psde->pipe_cfg.vert_decimation ? 1 : info->vsub;\n",
                "\t/* don't chroma subsample if decimating */\n"
                "\tchroma_subsmpl_h = (psde->pipe_cfg.horz_decimation || !info) ?\n"
                "\t\t\t1 : info->hsub;\n"
                "\tchroma_subsmpl_v = (psde->pipe_cfg.vert_decimation || !info) ?\n"
                "\t\t\t1 : info->vsub;\n",
            ),
            (
                "\t\tsde_kms = to_sde_kms(priv->kms);\n"
                "\t\tmsm_fmt = msm_framebuffer_format(state->fb);\n"
                "\t\tfmt = to_sde_format(msm_fmt);\n",
                "\t\tsde_kms = to_sde_kms(priv->kms);\n"
                "\t\tmsm_fmt = msm_framebuffer_format(state->fb);\n"
                "\t\tif (!msm_fmt) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto exit;\n"
                "\t\t}\n"
                "\t\tfmt = to_sde_format(msm_fmt);\n",
            ),
            (
                "\tfor (i = 0; i < R_MAX; i++) {\n"
                "\t\tdrm_state[i] = i ? plane->r1 : plane->r0;\n"
                "\t\tif (!drm_state[i]) {\n"
                "\t\t\tSDE_ERROR(\"drm plane state is NULL\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tpstate[i] = to_sde_plane_state(drm_state[i]);\n"
                "\t\tsde_plane[i] = to_sde_plane(drm_state[i]->plane);\n"
                "\t\txin_id[i] = sde_plane[i]->pipe_hw->cap->xin_id;\n",
                "\tif (!plane)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < R_MAX; i++) {\n"
                "\t\tdrm_state[i] = i ? plane->r1 : plane->r0;\n"
                "\t\tif (!drm_state[i] || !drm_state[i]->plane) {\n"
                "\t\t\tSDE_ERROR(\"drm plane state is NULL\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tpstate[i] = to_sde_plane_state(drm_state[i]);\n"
                "\t\tsde_plane[i] = to_sde_plane(drm_state[i]->plane);\n"
                "\t\tif (!sde_plane[i]->pipe_hw || !sde_plane[i]->pipe_hw->cap) {\n"
                "\t\t\tSDE_ERROR(\"invalid plane pipe_hw\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\txin_id[i] = sde_plane[i]->pipe_hw->cap->xin_id;\n",
            ),
            (
                "\t/* validate framebuffer layout before commit */\n"
                "\tret = sde_format_populate_layout(pstate->aspace,\n"
                "\t\t\tfb, &layout);\n"
                "\tif (ret) {\n"
                "\t\tSDE_ERROR_PLANE(psde, \"failed to get format layout, %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\t/* validate framebuffer layout before commit */\n"
                "\tret = sde_format_populate_layout(pstate->aspace,\n"
                "\t\t\tfb, &layout);\n"
                "\tif (ret) {\n"
                "\t\tSDE_ERROR_PLANE(psde, \"failed to get format layout, %d\\n\", ret);\n"
                "\t\tif (pstate->aspace && fb)\n"
                "\t\t\tmsm_framebuffer_cleanup(fb, pstate->aspace);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tfb = state->fb;\n"
                "\tn = fb->format->num_planes;\n",
                "\tfb = state->fb;\n"
                "\tn = min_t(int, fb->format->num_planes, ARRAY_SIZE(fb->obj));\n",
            ),
            (
                "static void _sde_plane_sspp_atomic_check_mode_changed(struct sde_plane *psde,\n"
                "\t\tstruct drm_plane_state *state,\n"
                "\t\tstruct drm_plane_state *old_state)\n"
                "{\n"
                "\tstruct sde_plane_state *pstate = to_sde_plane_state(state);\n"
                "\tstruct sde_plane_state *old_pstate = to_sde_plane_state(old_state);\n"
                "\tstruct drm_framebuffer *fb, *old_fb;\n"
                "\n"
                "\t/* no need to check it again */\n"
                "\tif (pstate->dirty == SDE_PLANE_DIRTY_ALL)\n"
                "\t\treturn;\n",
                "static void _sde_plane_sspp_atomic_check_mode_changed(struct sde_plane *psde,\n"
                "\t\tstruct drm_plane_state *state,\n"
                "\t\tstruct drm_plane_state *old_state)\n"
                "{\n"
                "\tstruct sde_plane_state *pstate;\n"
                "\tstruct sde_plane_state *old_pstate;\n"
                "\tstruct drm_framebuffer *fb, *old_fb;\n"
                "\n"
                "\tif (!psde || !state)\n"
                "\t\treturn;\n"
                "\n"
                "\tpstate = to_sde_plane_state(state);\n"
                "\tif (!old_state) {\n"
                "\t\tpstate->dirty |= SDE_PLANE_DIRTY_ALL;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\told_pstate = to_sde_plane_state(old_state);\n"
                "\n"
                "\t/* no need to check it again */\n"
                "\tif (pstate->dirty == SDE_PLANE_DIRTY_ALL)\n"
                "\t\treturn;\n",
            ),
            (
                "\t\t\t\tif (splash_display->pipes[j].sspp ==\n"
                "\t\t\t\t\t\tpsde->pipe) {\n"
                "\t\t\t\t\tSDE_ERROR_PLANE(psde,\n"
                "\t\t\t\t\t\"pipe:%d used in cont-splash on crtc:%d\\n\",\n"
                "\t\t\t\t\tpsde->pipe,\n"
                "\t\t\t\t\tsplash_display->encoder->crtc->base.id);\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\t}\n",
                "\t\t\t\tif (splash_display->pipes[j].sspp ==\n"
                "\t\t\t\t\t\tpsde->pipe) {\n"
                "\t\t\t\t\tSDE_ERROR_PLANE(psde,\n"
                "\t\t\t\t\t\"pipe:%d used in cont-splash on crtc:%u\\n\",\n"
                "\t\t\t\t\tpsde->pipe,\n"
                "\t\t\t\t\t(splash_display->encoder &&\n"
                "\t\t\t\t\t splash_display->encoder->crtc) ?\n"
                "\t\t\t\t\tsplash_display->encoder->crtc->base.id : 0);\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\t}\n",
            ),
            (
                "\tmsm_fmt = msm_framebuffer_format(fb);\n"
                "\tfmt = to_sde_format(msm_fmt);\n"
                "\n"
                "\tret = _sde_plane_sspp_atomic_check_helper(psde, fmt, src, dst, width,\n",
                "\tmsm_fmt = msm_framebuffer_format(fb);\n"
                "\tif (!msm_fmt)\n"
                "\t\treturn -EINVAL;\n"
                "\tfmt = to_sde_format(msm_fmt);\n"
                "\n"
                "\tret = _sde_plane_sspp_atomic_check_helper(psde, fmt, src, dst, width,\n",
            ),
            (
                "static inline bool _sde_plane_allow_uidle(struct sde_plane *psde,\n"
                "\tstruct sde_rect *src, struct sde_rect *dst)\n"
                "{\n"
                "\tu32 max_downscale = psde->catalog->uidle_cfg.max_dwnscale;\n"
                "\tu32 downscale = (src->h * 1000)/dst->h;\n"
                "\n"
                "\treturn (downscale > max_downscale) ? false : true;\n"
                "}\n",
                "static inline bool _sde_plane_allow_uidle(struct sde_plane *psde,\n"
                "\tstruct sde_rect *src, struct sde_rect *dst)\n"
                "{\n"
                "\tu32 max_downscale;\n"
                "\tu32 downscale;\n"
                "\n"
                "\tif (!dst || !dst->h)\n"
                "\t\treturn false;\n"
                "\n"
                "\tmax_downscale = psde->catalog->uidle_cfg.max_dwnscale;\n"
                "\tdownscale = (src->h * 1000) / dst->h;\n"
                "\n"
                "\treturn (downscale > max_downscale) ? false : true;\n"
                "}\n",
            ),
            (
                "\tsde_crtc_get_crtc_roi(crtc->state, &crtc_roi);\n"
                "\tdst.x -= crtc_roi->x;\n"
                "\tdst.y -= crtc_roi->y;\n",
                "\tsde_crtc_get_crtc_roi(crtc->state, &crtc_roi);\n"
                "\tif (crtc_roi) {\n"
                "\t\tdst.x -= crtc_roi->x;\n"
                "\t\tdst.y -= crtc_roi->y;\n"
                "\t}\n",
            ),
            (
                "\twhile ((idx = msm_property_pop_dirty(&psde->property_info,\n"
                "\t\t\t\t&pstate->property_state)) >= 0) {\n"
                "\t\tdirty_prop_flag = plane_prop_array[idx];\n"
                "\t\tpstate->dirty |= dirty_prop_flag;\n"
                "\t}\n",
                "\twhile ((idx = msm_property_pop_dirty(&psde->property_info,\n"
                "\t\t\t\t&pstate->property_state)) >= 0) {\n"
                "\t\tif (idx >= ARRAY_SIZE(plane_prop_array))\n"
                "\t\t\tcontinue;\n"
                "\t\tdirty_prop_flag = plane_prop_array[idx];\n"
                "\t\tpstate->dirty |= dirty_prop_flag;\n"
                "\t}\n",
            ),
            (
                "\t\tsde_kms_info_add_keyint(info,\n"
                "\t\t\t\"true_inline_dwnscale_rt\",\n"
                "\t\t\t(int) (psde->pipe_sblk->in_rot_maxdwnscale_rt_num /\n"
                "\t\t\t\tpsde->pipe_sblk->in_rot_maxdwnscale_rt_denom));\n",
                "\t\tif (psde->pipe_sblk->in_rot_maxdwnscale_rt_denom)\n"
                "\t\t\tsde_kms_info_add_keyint(info,\n"
                "\t\t\t\t\"true_inline_dwnscale_rt\",\n"
                "\t\t\t\t(int) (psde->pipe_sblk->in_rot_maxdwnscale_rt_num /\n"
                "\t\t\t\t\tpsde->pipe_sblk->in_rot_maxdwnscale_rt_denom));\n",
            ),
            (
                "\t/* populate from user space */\n"
                "\tpstate->excl_rect.x = excl_rect_v1.x1;\n"
                "\tpstate->excl_rect.y = excl_rect_v1.y1;\n"
                "\tpstate->excl_rect.w = excl_rect_v1.x2 - excl_rect_v1.x1;\n"
                "\tpstate->excl_rect.h = excl_rect_v1.y2 - excl_rect_v1.y1;\n",
                "\tif (excl_rect_v1.x2 < excl_rect_v1.x1 ||\n"
                "\t\t\texcl_rect_v1.y2 < excl_rect_v1.y1) {\n"
                "\t\tmemset(&pstate->excl_rect, 0, sizeof(pstate->excl_rect));\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* populate from user space */\n"
                "\tpstate->excl_rect.x = excl_rect_v1.x1;\n"
                "\tpstate->excl_rect.y = excl_rect_v1.y1;\n"
                "\tpstate->excl_rect.w = excl_rect_v1.x2 - excl_rect_v1.x1;\n"
                "\tpstate->excl_rect.h = excl_rect_v1.y2 - excl_rect_v1.y1;\n",
            ),
            (
                "\tSDE_DEBUG_PLANE(psde, \"%s[%d] <= 0x%llx ret=%d\\n\",\n"
                "\t\t\tproperty->name, property->base.id, val, ret);\n",
                "\tSDE_DEBUG_PLANE(psde, \"%s[%d] <= 0x%llx ret=%d\\n\",\n"
                "\t\t\tproperty ? property->name : \"null\",\n"
                "\t\t\tproperty ? property->base.id : 0, val, ret);\n",
            ),
            (
                "\t\tif (psde->pipe_hw)\n"
                "\t\t\tsde_hw_sspp_destroy(psde->pipe_hw);\n"
                "\n"
                "\t\tkfree(psde);\n",
                "\t\tif (psde->pipe_hw)\n"
                "\t\t\tsde_hw_sspp_destroy(psde->pipe_hw);\n"
                "\n"
                "\t\tlist_del_init(&psde->mplane_list);\n"
                "\t\tkfree(psde);\n",
            ),
            (
                "\tif (!psde->is_virtual && psde->pipe_hw->ops.get_ubwc_error)\n"
                "\t\tubwc_error = psde->pipe_hw->ops.get_ubwc_error(psde->pipe_hw);\n"
                "\n"
                "\treturn ubwc_error;\n"
                "}\n"
                "\n"
                "void sde_plane_clear_ubwc_error(struct drm_plane *plane)\n"
                "{\n"
                "\tstruct sde_plane *psde;\n"
                "\n"
                "\tif (!plane) {\n"
                "\t\tSDE_ERROR(\"invalid plane\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tpsde = to_sde_plane(plane);\n"
                "\n"
                "\tif (psde->pipe_hw->ops.clear_ubwc_error)\n",
                "\tif (!psde->is_virtual && psde->pipe_hw &&\n"
                "\t\t\tpsde->pipe_hw->ops.get_ubwc_error)\n"
                "\t\tubwc_error = psde->pipe_hw->ops.get_ubwc_error(psde->pipe_hw);\n"
                "\n"
                "\treturn ubwc_error;\n"
                "}\n"
                "\n"
                "void sde_plane_clear_ubwc_error(struct drm_plane *plane)\n"
                "{\n"
                "\tstruct sde_plane *psde;\n"
                "\n"
                "\tif (!plane) {\n"
                "\t\tSDE_ERROR(\"invalid plane\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tpsde = to_sde_plane(plane);\n"
                "\n"
                "\tif (psde->pipe_hw && psde->pipe_hw->ops.clear_ubwc_error)\n",
            ),
            (
                "clean_plane:\n"
                "\tkfree(psde);\n",
                "clean_plane:\n"
                "\tif (psde)\n"
                "\t\tlist_del_init(&psde->mplane_list);\n"
                "\tkfree(psde);\n",
            ),
        ],
    )

    # =========================================================================
    # 16. techpack/display/msm/sde/sde_rm.c
    #     - sde_rm_init: set rc = -EINVAL on lm->pingpong == PINGPONG_MAX
    #     - Guard conn_lm_mask != 0 before BIT(ffs(conn_lm_mask) - 1) UB
    #     - Bound num_lm/num_ctl/num_dsc_enc/num_vdc_enc <= MAX_BLOCKS
    #     - Zero-init pp[MAX_BLOCKS] & dsc[MAX_BLOCKS] + bound sde_rm_get_rsvp_nxt_hw_blks
    #     - Fix _sde_rm_reserve_vdc wiping vdc[] and alloc_count=0 inside while loop!
    #     - Fix _sde_rm_reserve_qdss OOB deref of iter.blk->id on list-head exit
    #     - Bound cont_splash pipes/dsc_ids/ctl_ids/splash_display arrays
    #     - Guard !rm || !conn_state || !conn_state->connector in sde_rm_update_topology
    #     - Bound cstate->connectors in sde_rm_topology_is_group
    #     - Guard conn_state->best_encoder in _sde_rm_commit_rsvp
    #     - Free newly-added rsvp on blk kzalloc failure in sde_rm_ext_blk_create_reserve
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_rm.c",
        "/* COS17_R8_W2B_SDE_RM_FIX */",
        "sde_rm.c uninit pp/dsc, VDC loop reset, QDSS OOB, BIT(-1) UB, bounds, and leak fixes",
        [
            (
                "\t\tif (lm->pingpong == PINGPONG_MAX) {\n"
                "\t\t\tSDE_ERROR(\"mixer %d without pingpong\\n\", lm->id);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
                "\t\t/* COS17_R8_W2B_SDE_RM_FIX */\n"
                "\t\tif (lm->pingpong == PINGPONG_MAX) {\n"
                "\t\t\tSDE_ERROR(\"mixer %d without pingpong\\n\", lm->id);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (lm_cfg->cwb_mask && RM_RQ_CWB(reqs) &&\n"
                "\t\t\t!(BIT(ffs(conn_lm_mask) - 1) & lm_cfg->cwb_mask)) {\n",
                "\t\tif (lm_cfg->cwb_mask && RM_RQ_CWB(reqs) &&\n"
                "\t\t\t(!conn_lm_mask ||\n"
                "\t\t\t!(BIT(ffs(conn_lm_mask) - 1) & lm_cfg->cwb_mask))) {\n",
            ),
            (
                "\tif (!reqs->topology->num_lm) {\n"
                "\t\tSDE_DEBUG(\"invalid number of lm: %d\\n\", reqs->topology->num_lm);\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (!reqs->topology->num_lm) {\n"
                "\t\tSDE_DEBUG(\"invalid number of lm: %d\\n\", reqs->topology->num_lm);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (reqs->topology->num_lm > MAX_BLOCKS) {\n"
                "\t\tSDE_ERROR(\"too many lms requested: %d\\n\",\n"
                "\t\t\t\treqs->topology->num_lm);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\t\tif (RM_RQ_CWB(reqs))\n"
                "\t\t\tconn_lm_mask = conn_lm_mask & ~BIT(ffs(conn_lm_mask) - 1);\n"
                "\n"
                "\t\t/* Return if peer is not needed */\n",
                "\t\tif (RM_RQ_CWB(reqs) && conn_lm_mask)\n"
                "\t\t\tconn_lm_mask = conn_lm_mask & ~BIT(ffs(conn_lm_mask) - 1);\n"
                "\n"
                "\t\t/* Return if peer is not needed */\n",
            ),
            (
                "\t\t\tif (RM_RQ_CWB(reqs))\n"
                "\t\t\t\tconn_lm_mask = conn_lm_mask & ~BIT(ffs(conn_lm_mask) - 1);\n"
                "\n"
                "\t\t\tbreak;\n",
                "\t\t\tif (RM_RQ_CWB(reqs) && conn_lm_mask)\n"
                "\t\t\t\tconn_lm_mask = conn_lm_mask & ~BIT(ffs(conn_lm_mask) - 1);\n"
                "\n"
                "\t\t\tbreak;\n",
            ),
            (
                "\tif (!top->num_ctl) {\n"
                "\t\tSDE_DEBUG(\"invalid number of ctl: %d\\n\", top->num_ctl);\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (!top->num_ctl) {\n"
                "\t\tSDE_DEBUG(\"invalid number of ctl: %d\\n\", top->num_ctl);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (top->num_ctl > MAX_BLOCKS) {\n"
                "\t\tSDE_ERROR(\"too many ctls requested: %d\\n\", top->num_ctl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tlist_for_each_entry(blk, &rm->hw_blks[type], list) {\n"
                "\t\tif (blk->rsvp_nxt && blk->rsvp_nxt->seq ==\n"
                "\t\t\t\t\trsvp->seq)\n"
                "\t\t\tblk_arr[i++] = blk;\n"
                "\t}\n",
                "\tlist_for_each_entry(blk, &rm->hw_blks[type], list) {\n"
                "\t\tif (i >= MAX_BLOCKS)\n"
                "\t\t\tbreak;\n"
                "\t\tif (blk->rsvp_nxt && blk->rsvp_nxt->seq ==\n"
                "\t\t\t\t\trsvp->seq)\n"
                "\t\t\tblk_arr[i++] = blk;\n"
                "\t}\n",
            ),
            (
                "\tstruct sde_rm_hw_blk *dsc[MAX_BLOCKS];\n"
                "\tu32 reserve_mask = 0;\n"
                "\tstruct sde_rm_hw_blk *pp[MAX_BLOCKS];\n"
                "\tint alloc_count = 0;\n"
                "\tint num_dsc_enc;\n"
                "\tstruct msm_display_dsc_info *dsc_info;\n"
                "\tint i;\n"
                "\n"
                "\tif (reqs->hw_res.comp_info->comp_type != MSM_DISPLAY_COMPRESSION_DSC) {\n"
                "\t\tSDE_DEBUG(\"compression blk dsc not required\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tnum_dsc_enc = reqs->topology->num_comp_enc;\n"
                "\tdsc_info = &reqs->hw_res.comp_info->dsc_info;\n"
                "\n"
                "\tif ((!num_dsc_enc) || !dsc_info) {\n"
                "\t\tSDE_DEBUG(\"invalid topoplogy params: %d, %d\\n\",\n"
                "\t\t\t\tnum_dsc_enc, !(dsc_info == NULL));\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tstruct sde_rm_hw_blk *dsc[MAX_BLOCKS] = { NULL };\n"
                "\tu32 reserve_mask = 0;\n"
                "\tstruct sde_rm_hw_blk *pp[MAX_BLOCKS] = { NULL };\n"
                "\tint alloc_count = 0;\n"
                "\tint num_dsc_enc;\n"
                "\tstruct msm_display_dsc_info *dsc_info;\n"
                "\tint i;\n"
                "\n"
                "\tif (!reqs->hw_res.comp_info ||\n"
                "\t\t\treqs->hw_res.comp_info->comp_type != MSM_DISPLAY_COMPRESSION_DSC) {\n"
                "\t\tSDE_DEBUG(\"compression blk dsc not required\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tnum_dsc_enc = reqs->topology->num_comp_enc;\n"
                "\tdsc_info = &reqs->hw_res.comp_info->dsc_info;\n"
                "\n"
                "\tif (!num_dsc_enc) {\n"
                "\t\tSDE_DEBUG(\"invalid topoplogy params: %d\\n\", num_dsc_enc);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tif (num_dsc_enc > MAX_BLOCKS) {\n"
                "\t\tSDE_ERROR(\"too many dsc blocks requested: %d\\n\", num_dsc_enc);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (!top->num_comp_enc)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (reqs->hw_res.comp_info->comp_type != MSM_DISPLAY_COMPRESSION_VDC)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tsde_rm_init_hw_iter(&iter_i, 0, SDE_HW_BLK_VDC);\n"
                "\n"
                "\t/* Find a VDC */\n"
                "\twhile (alloc_count != num_vdc_enc &&\n"
                "\t\t\t_sde_rm_get_hw_locked(rm, &iter_i)) {\n"
                "\n"
                "\t\tmemset(&vdc, 0, sizeof(vdc));\n"
                "\t\talloc_count = 0;\n",
                "\tif (!top->num_comp_enc)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!reqs->hw_res.comp_info ||\n"
                "\t\t\treqs->hw_res.comp_info->comp_type != MSM_DISPLAY_COMPRESSION_VDC)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (num_vdc_enc > MAX_BLOCKS) {\n"
                "\t\tSDE_ERROR(\"too many vdc blocks requested: %d\\n\", num_vdc_enc);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmemset(&vdc, 0, sizeof(vdc));\n"
                "\tsde_rm_init_hw_iter(&iter_i, 0, SDE_HW_BLK_VDC);\n"
                "\n"
                "\t/* Find a VDC */\n"
                "\twhile (alloc_count != num_vdc_enc &&\n"
                "\t\t\t_sde_rm_get_hw_locked(rm, &iter_i)) {\n",
            ),
            (
                "\tif (!iter.hw && sde_kms->catalog->qdss_count) {\n"
                "\t\tSDE_DEBUG(\"couldn't reserve qdss for type %d id %d\\n\",\n"
                "\t\t\t\t\t\tSDE_HW_BLK_QDSS, iter.blk->id);\n"
                "\t\treturn -ENAVAIL;\n"
                "\t}\n",
                "\tif (!iter.hw && sde_kms->catalog->qdss_count) {\n"
                "\t\tSDE_DEBUG(\"couldn't reserve qdss for type %d\\n\",\n"
                "\t\t\t\t\t\tSDE_HW_BLK_QDSS);\n"
                "\t\treturn -ENAVAIL;\n"
                "\t}\n",
            ),
            (
                "\t\tif (ctl->ops.get_staged_sspp &&\n"
                "\t\t\t\tctl->ops.get_staged_sspp(ctl, iter_lm.blk->id,\n"
                "\t\t\t\t\t&splash_display->pipes[\n"
                "\t\t\t\t\tsplash_display->pipe_cnt], 1)) {\n"
                "\t\t\tsplash_display->pipe_cnt++;\n",
                "\t\tif (ctl->ops.get_staged_sspp &&\n"
                "\t\t\t\tsplash_display->pipe_cnt <\n"
                "\t\t\t\t\tARRAY_SIZE(splash_display->pipes) &&\n"
                "\t\t\t\tctl->ops.get_staged_sspp(ctl, iter_lm.blk->id,\n"
                "\t\t\t\t\t&splash_display->pipes[\n"
                "\t\t\t\t\tsplash_display->pipe_cnt], 1)) {\n"
                "\t\t\tsplash_display->pipe_cnt++;\n",
            ),
            (
                "\twhile (_sde_rm_get_hw_locked(rm, &iter_dsc)) {\n"
                "\t\tif (ctl->ops.read_active_status &&\n"
                "\t\t\t\t!(ctl->ops.read_active_status(ctl,\n"
                "\t\t\t\t\tSDE_HW_BLK_DSC,\n"
                "\t\t\t\t\titer_dsc.blk->id)))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tsplash_display->dsc_ids[splash_display->dsc_cnt++] =\n"
                "\t\t\t\titer_dsc.blk->id;\n",
                "\twhile (_sde_rm_get_hw_locked(rm, &iter_dsc)) {\n"
                "\t\tif (splash_display->dsc_cnt >= ARRAY_SIZE(splash_display->dsc_ids))\n"
                "\t\t\tbreak;\n"
                "\t\tif (ctl->ops.read_active_status &&\n"
                "\t\t\t\t!(ctl->ops.read_active_status(ctl,\n"
                "\t\t\t\t\tSDE_HW_BLK_DSC,\n"
                "\t\t\t\t\titer_dsc.blk->id)))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tsplash_display->dsc_ids[splash_display->dsc_cnt++] =\n"
                "\t\t\t\titer_dsc.blk->id;\n",
            ),
            (
                "\twhile (_sde_rm_get_hw_locked(rm, &iter_c)\n"
                "\t\t\t&& (index < splash_data->num_splash_displays)) {\n"
                "\t\tstruct sde_hw_ctl *ctl = to_sde_hw_ctl(iter_c.blk->hw);\n"
                "\n"
                "\t\tif (!ctl->ops.get_ctl_intf) {\n"
                "\t\t\tSDE_ERROR(\"get_ctl_intf not initialized\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tintf_sel = ctl->ops.get_ctl_intf(ctl);\n"
                "\t\tif (intf_sel) {\n"
                "\t\t\tsplash_display =  &splash_data->splash_display[index];\n"
                "\t\t\tSDE_DEBUG(\"finding resources for display=%d ctl=%d\\n\",\n"
                "\t\t\t\t\tindex, iter_c.blk->id - CTL_0);\n"
                "\n"
                "\t\t\t_sde_rm_get_hw_blk_for_cont_splash(rm,\n"
                "\t\t\t\t\tctl, splash_display);\n"
                "\t\t\tsplash_display->cont_splash_enabled = true;\n"
                "\t\t\tsplash_display->ctl_ids[splash_display->ctl_cnt++] =\n"
                "\t\t\t\titer_c.blk->id;\n"
                "\t\t}\n",
                "\twhile (_sde_rm_get_hw_locked(rm, &iter_c)\n"
                "\t\t\t&& (index < splash_data->num_splash_displays)\n"
                "\t\t\t&& (index < ARRAY_SIZE(splash_data->splash_display))) {\n"
                "\t\tstruct sde_hw_ctl *ctl = to_sde_hw_ctl(iter_c.blk->hw);\n"
                "\n"
                "\t\tif (!ctl->ops.get_ctl_intf) {\n"
                "\t\t\tSDE_ERROR(\"get_ctl_intf not initialized\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tintf_sel = ctl->ops.get_ctl_intf(ctl);\n"
                "\t\tif (intf_sel) {\n"
                "\t\t\tsplash_display =  &splash_data->splash_display[index];\n"
                "\t\t\tSDE_DEBUG(\"finding resources for display=%d ctl=%d\\n\",\n"
                "\t\t\t\t\tindex, iter_c.blk->id - CTL_0);\n"
                "\n"
                "\t\t\t_sde_rm_get_hw_blk_for_cont_splash(rm,\n"
                "\t\t\t\t\tctl, splash_display);\n"
                "\t\t\tsplash_display->cont_splash_enabled = true;\n"
                "\t\t\tif (splash_display->ctl_cnt <\n"
                "\t\t\t\t\tARRAY_SIZE(splash_display->ctl_ids))\n"
                "\t\t\t\tsplash_display->ctl_ids[splash_display->ctl_cnt++] =\n"
                "\t\t\t\t\titer_c.blk->id;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!conn_state)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!rm || !conn_state || !conn_state->connector)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tfor (i = 0; i < cstate->num_connectors; i++) {\n",
                "\tfor (i = 0; i < cstate->num_connectors &&\n"
                "\t\t\ti < ARRAY_SIZE(cstate->connectors); i++) {\n",
            ),
            (
                "\t\tlist_for_each_entry(blk, &rm->hw_blks[type], list) {\n"
                "\t\t\tif (blk->rsvp_nxt && conn_state->best_encoder->base.id\n"
                "\t\t\t\t\t == blk->rsvp_nxt->enc_id) {\n",
                "\t\tlist_for_each_entry(blk, &rm->hw_blks[type], list) {\n"
                "\t\t\tif (blk->rsvp_nxt && conn_state->best_encoder &&\n"
                "\t\t\t\t\tconn_state->best_encoder->base.id\n"
                "\t\t\t\t\t == blk->rsvp_nxt->enc_id) {\n",
            ),
            (
                "\tstruct sde_rm_hw_blk *blk;\n"
                "\tstruct sde_rm_rsvp *rsvp;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!rm || !hw || !enc) {\n"
                "\t\tSDE_ERROR(\"invalid parameters\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hw->type >= SDE_HW_BLK_MAX) {\n"
                "\t\tSDE_ERROR(\"invalid HW type\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&rm->rm_lock);\n"
                "\n"
                "\trsvp = _sde_rm_get_rsvp_cur(rm, enc);\n"
                "\tif (!rsvp) {\n"
                "\t\trsvp = kzalloc(sizeof(*rsvp), GFP_KERNEL);\n"
                "\t\tif (!rsvp) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\trsvp->seq = ++rm->rsvp_next_seq;\n"
                "\t\trsvp->enc_id = enc->base.id;\n"
                "\t\tlist_add_tail(&rsvp->list, &rm->rsvps);\n"
                "\n"
                "\t\tSDE_DEBUG(\"create rsvp %d for enc %d\\n\",\n"
                "\t\t\t\t\trsvp->seq, rsvp->enc_id);\n"
                "\t}\n"
                "\n"
                "\tblk = kzalloc(sizeof(*blk), GFP_KERNEL);\n"
                "\tif (!blk) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n",
                "\tstruct sde_rm_hw_blk *blk;\n"
                "\tstruct sde_rm_rsvp *rsvp;\n"
                "\tbool new_rsvp = false;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!rm || !hw || !enc) {\n"
                "\t\tSDE_ERROR(\"invalid parameters\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hw->type >= SDE_HW_BLK_MAX) {\n"
                "\t\tSDE_ERROR(\"invalid HW type\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&rm->rm_lock);\n"
                "\n"
                "\trsvp = _sde_rm_get_rsvp_cur(rm, enc);\n"
                "\tif (!rsvp) {\n"
                "\t\trsvp = kzalloc(sizeof(*rsvp), GFP_KERNEL);\n"
                "\t\tif (!rsvp) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\n"
                "\t\trsvp->seq = ++rm->rsvp_next_seq;\n"
                "\t\trsvp->enc_id = enc->base.id;\n"
                "\t\tlist_add_tail(&rsvp->list, &rm->rsvps);\n"
                "\t\tnew_rsvp = true;\n"
                "\n"
                "\t\tSDE_DEBUG(\"create rsvp %d for enc %d\\n\",\n"
                "\t\t\t\t\trsvp->seq, rsvp->enc_id);\n"
                "\t}\n"
                "\n"
                "\tblk = kzalloc(sizeof(*blk), GFP_KERNEL);\n"
                "\tif (!blk) {\n"
                "\t\tif (new_rsvp) {\n"
                "\t\t\tlist_del(&rsvp->list);\n"
                "\t\t\tkfree(rsvp);\n"
                "\t\t}\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 17. techpack/display/msm/sde/sde_vbif.c
    #     - _sde_vbif_get_ot_limit: return 0 instead of -EINVAL (0xFFFFFFEA -> 0xEA OT limit!)
    #     - sde_vbif_set_ot_limit: guard !params
    #     - mdp_vbif_lock: guard !parent_pdev
    #     - sde_vbif_set_qos_remap: fix off-by-one OOB (`> VBIF_MAX_CLIENT` -> `>= VBIF_MAX_CLIENT`)
    #     - sde_vbif_init_memtypes: bound j < ARRAY_SIZE(vbif->cap->memtype)
    #     - sde_vbif_halt_xin_mask: guard !vbif before vbif->ops deref
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_vbif.c",
        "/* COS17_R8_W2B_SDE_VBIF_FIX */",
        "sde_vbif.c off-by-one qos_tbl OOB, NULL vbif/params/pdev, and u32 OT limit fixes",
        [
            (
                "\tif (!vbif || !vbif->cap) {\n"
                "\t\tSDE_ERROR(\"invalid arguments vbif %d\\n\", !vbif);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\t/* COS17_R8_W2B_SDE_VBIF_FIX */\n"
                "\tif (!vbif || !vbif->cap || !params) {\n"
                "\t\tSDE_ERROR(\"invalid arguments vbif %d\\n\", !vbif);\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\tif (!sde_kms) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!sde_kms_is_vbif_operation_allowed(sde_kms)) {\n",
                "\tif (!sde_kms || !params) {\n"
                "\t\tSDE_ERROR(\"invalid arguments\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!sde_kms_is_vbif_operation_allowed(sde_kms)) {\n",
            ),
            (
                "\tddev = platform_get_drvdata(parent_pdev);\n",
                "\tif (!parent_pdev)\n"
                "\t\treturn;\n"
                "\n"
                "\tddev = platform_get_drvdata(parent_pdev);\n",
            ),
            (
                "\tif (params->client_type > VBIF_MAX_CLIENT) {\n"
                "\t\tSDE_ERROR(\"invalid client type:%d\\n\", params->client_type);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (params->client_type >= VBIF_MAX_CLIENT) {\n"
                "\t\tSDE_ERROR(\"invalid client type:%d\\n\", params->client_type);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\t\t\tfor (j = 0; j < vbif->cap->memtype_count; j++)\n",
                "\t\t\tfor (j = 0; j < vbif->cap->memtype_count &&\n"
                "\t\t\t\t\tj < ARRAY_SIZE(vbif->cap->memtype); j++)\n",
            ),
            (
                "\tvbif = sde_kms->hw_vbif[VBIF_RT];\n"
                "\n"
                "\tif (!vbif->ops.get_xin_halt_status || !vbif->ops.set_xin_halt)\n",
                "\tvbif = sde_kms->hw_vbif[VBIF_RT];\n"
                "\tif (!vbif)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!vbif->ops.get_xin_halt_status || !vbif->ops.set_xin_halt)\n",
            ),
        ],
    )

    # =========================================================================
    # 18. techpack/display/msm/sde/sde_vm_common.c
    #     - Fix 4x positive ERR_PTR(ENOMEM) -> ERR_PTR(-ENOMEM)
    #     - Check hh_rm_get_vmid return in sde_vm_populate_acl
    #     - Fix 64-bit phys_addr_t truncation in __mem_sort_cmp
    #     - Fix merged entry memory leak in _sde_vm_sort_and_align
    #     - Preserve failure rc across rollback in sde_vm_post_acquire & sde_vm_pre_release
    #     - Guard NULL sde_kms/vm/vm_owns_hw in sde_vm_request_valid
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_vm_common.c",
        "/* COS17_R8_W2B_SDE_VM_COMMON_FIX */",
        "sde_vm_common.c positive ERR_PTR(ENOMEM), rollback rc clobber, mem leak, and cmp fixes",
        [
            (
                "\tif (!vmid_desc)\n"
                "\t\treturn ERR_PTR(ENOMEM);\n",
                "\t/* COS17_R8_W2B_SDE_VM_COMMON_FIX */\n"
                "\tif (!vmid_desc)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n",
            ),
            (
                "struct hh_acl_desc *sde_vm_populate_acl(enum hh_vm_names vm_name)\n"
                "{\n"
                "\tstruct hh_acl_desc *acl_desc;\n"
                "\thh_vmid_t vmid;\n"
                "\n"
                "\thh_rm_get_vmid(vm_name, &vmid);\n"
                "\n"
                "\tacl_desc = kzalloc(offsetof(struct hh_acl_desc, acl_entries[1]),\n"
                "\t\t\t   GFP_KERNEL);\n"
                "\tif (!acl_desc)\n"
                "\t\treturn ERR_PTR(ENOMEM);\n",
                "struct hh_acl_desc *sde_vm_populate_acl(enum hh_vm_names vm_name)\n"
                "{\n"
                "\tstruct hh_acl_desc *acl_desc;\n"
                "\thh_vmid_t vmid;\n"
                "\tint rc;\n"
                "\n"
                "\trc = hh_rm_get_vmid(vm_name, &vmid);\n"
                "\tif (rc)\n"
                "\t\treturn ERR_PTR(rc);\n"
                "\n"
                "\tacl_desc = kzalloc(offsetof(struct hh_acl_desc, acl_entries[1]),\n"
                "\t\t\t   GFP_KERNEL);\n"
                "\tif (!acl_desc)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n",
            ),
            (
                "\treturn (left->base - right->base);\n",
                "\treturn (left->base > right->base) - (left->base < right->base);\n",
            ),
            (
                "\t\t\tlist_del(&entry->list);\n"
                "\t\t\tentry = prev;\n",
                "\t\t\tlist_del(&entry->list);\n"
                "\t\t\tkzfree(entry);\n"
                "\t\t\tentry = prev;\n",
            ),
            (
                "\tirq_desc = kzalloc(sizeof(*irq_desc), GFP_KERNEL);\n"
                "\tif (!irq_desc)\n"
                "\t\treturn ERR_PTR(ENOMEM);\n"
                "\n"
                "\tirq_desc->irq_entries = kcalloc(num_irq,\n"
                "\t\t\t\t\tsizeof(struct sde_vm_irq_entry),\n"
                "\t\t\t\t\tGFP_KERNEL);\n"
                "\tif (!irq_desc->irq_entries) {\n"
                "\t\tsde_vm_free_irq(irq_desc);\n"
                "\t\treturn ERR_PTR(ENOMEM);\n"
                "\t}\n",
                "\tirq_desc = kzalloc(sizeof(*irq_desc), GFP_KERNEL);\n"
                "\tif (!irq_desc)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tirq_desc->irq_entries = kcalloc(num_irq,\n"
                "\t\t\t\t\tsizeof(struct sde_vm_irq_entry),\n"
                "\t\t\t\t\tGFP_KERNEL);\n"
                "\tif (!irq_desc->irq_entries) {\n"
                "\t\tsde_vm_free_irq(irq_desc);\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}\n",
            ),
            (
                "int sde_vm_post_acquire(struct sde_kms *kms)\n"
                "{\n"
                "\tstruct msm_drm_private *priv = kms->dev->dev_private;\n"
                "\tstruct msm_vm_client_entry *entry;\n"
                "\tint rc = 0;\n",
                "int sde_vm_post_acquire(struct sde_kms *kms)\n"
                "{\n"
                "\tstruct msm_drm_private *priv = kms->dev->dev_private;\n"
                "\tstruct msm_vm_client_entry *entry;\n"
                "\tint rc = 0, rollback_rc;\n",
            ),
            (
                "post_acquire_rollback:\n"
                "\tlist_for_each_entry_continue_reverse(entry, &priv->vm_client_list,\n"
                "\t\t\tlist) {\n"
                "\t\tif (!entry->ops.vm_pre_hw_release)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\trc = entry->ops.vm_pre_hw_release(entry->data);\n"
                "\t\tif (rc) {\n"
                "\t\t\tSDE_ERROR(\n"
                "\t\t\t\t\"post_acquire failed during rollback for device: %d\\n\",\n"
                "\t\t\t\tentry->dev->id);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
                "post_acquire_rollback:\n"
                "\tlist_for_each_entry_continue_reverse(entry, &priv->vm_client_list,\n"
                "\t\t\tlist) {\n"
                "\t\tif (!entry->ops.vm_pre_hw_release)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\trollback_rc = entry->ops.vm_pre_hw_release(entry->data);\n"
                "\t\tif (rollback_rc) {\n"
                "\t\t\tSDE_ERROR(\n"
                "\t\t\t\t\"post_acquire failed during rollback for device: %d\\n\",\n"
                "\t\t\t\tentry->dev->id);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "int sde_vm_pre_release(struct sde_kms *kms)\n"
                "{\n"
                "\tstruct msm_drm_private *priv = kms->dev->dev_private;\n"
                "\tstruct msm_vm_client_entry *entry;\n"
                "\tint rc = 0;\n",
                "int sde_vm_pre_release(struct sde_kms *kms)\n"
                "{\n"
                "\tstruct msm_drm_private *priv = kms->dev->dev_private;\n"
                "\tstruct msm_vm_client_entry *entry;\n"
                "\tint rc = 0, rollback_rc;\n",
            ),
            (
                "pre_release_rollback:\n"
                "\tlist_for_each_entry_continue_reverse(entry, &priv->vm_client_list,\n"
                "\t\t\tlist) {\n"
                "\t\tif (!entry->ops.vm_post_hw_acquire)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\trc = entry->ops.vm_post_hw_acquire(entry->data);\n"
                "\t\tif (rc) {\n"
                "\t\t\tSDE_ERROR(\n"
                "\t\t\t\t\"post_acquire failed during rollback for device: %d\\n\",\n"
                "\t\t\t\tentry->dev->id);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
                "pre_release_rollback:\n"
                "\tlist_for_each_entry_continue_reverse(entry, &priv->vm_client_list,\n"
                "\t\t\tlist) {\n"
                "\t\tif (!entry->ops.vm_post_hw_acquire)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\trollback_rc = entry->ops.vm_post_hw_acquire(entry->data);\n"
                "\t\tif (rollback_rc) {\n"
                "\t\t\tSDE_ERROR(\n"
                "\t\t\t\t\"pre_release failed during rollback for device: %d\\n\",\n"
                "\t\t\t\tentry->dev->id);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tvm_ops = &sde_kms->vm->vm_ops;\n",
                "\tif (!sde_kms || !sde_kms->vm || !sde_kms->vm->vm_ops.vm_owns_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tvm_ops = &sde_kms->vm->vm_ops;\n",
            ),
        ],
    )

    # =========================================================================
    # 19. techpack/display/msm/sde/sde_vm_msgq.c
    #     - Use !kthread_should_stop() in _sde_vm_msgq_listener
    #     - Guard !sde_vm || !msg in sde_vm_msgq_send & fix %d->%zu for size_t msg_size
    #     - Move kthread_init_work BEFORE kthread_run in sde_vm_msgq_init (race/crash!)
    #     - Guard !sde_vm and clear thread/handle pointers in sde_vm_msgq_deinit
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_vm_msgq.c",
        "/* COS17_R8_W2B_SDE_VM_MSGQ_FIX */",
        "sde_vm_msgq.c kthread_init_work race, kthread_should_stop, NULL, and format fixes",
        [
            (
                "\twhile (true) {\n",
                "\t/* COS17_R8_W2B_SDE_VM_MSGQ_FIX */\n"
                "\twhile (!kthread_should_stop()) {\n",
            ),
            (
                "int sde_vm_msgq_send(struct sde_vm *sde_vm, void *msg, size_t msg_size)\n"
                "{\n"
                "\tif (!sde_vm->msgq_handle) {\n"
                "\t\tSDE_ERROR(\"Failed to send msg, invalid msgq handle\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (msg_size > HH_MSGQ_MAX_MSG_SIZE_BYTES) {\n"
                "\t\tSDE_ERROR(\"msg size unsupported for msgq: %d > %d\\n\", msg_size,\n"
                "\t\t\t\tHH_MSGQ_MAX_MSG_SIZE_BYTES);\n",
                "int sde_vm_msgq_send(struct sde_vm *sde_vm, void *msg, size_t msg_size)\n"
                "{\n"
                "\tif (!sde_vm || !msg || !sde_vm->msgq_handle) {\n"
                "\t\tSDE_ERROR(\"Failed to send msg, invalid msgq handle\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (msg_size > HH_MSGQ_MAX_MSG_SIZE_BYTES) {\n"
                "\t\tSDE_ERROR(\"msg size unsupported for msgq: %zu > %d\\n\", msg_size,\n"
                "\t\t\t\tHH_MSGQ_MAX_MSG_SIZE_BYTES);\n",
            ),
            (
                "\tmsgq_listener_thread = kthread_run(_sde_vm_msgq_listener,\n"
                "\t\t\t(void *)sde_vm, \"disp_msgq_listener\");\n"
                "\tif (IS_ERR(msgq_listener_thread)) {\n"
                "\t\tSDE_ERROR(\"kthread creation failed for msgq, hdl: %p\\n\",\n"
                "\t\t\t\tmsgq_listener_thread);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto kthread_create_fail;\n"
                "\t}\n"
                "\n"
                "\tkthread_init_work(&sde_vm->vm_work.work, _sde_vm_msgq_process_msg);\n",
                "\tkthread_init_work(&sde_vm->vm_work.work, _sde_vm_msgq_process_msg);\n"
                "\n"
                "\tmsgq_listener_thread = kthread_run(_sde_vm_msgq_listener,\n"
                "\t\t\t(void *)sde_vm, \"disp_msgq_listener\");\n"
                "\tif (IS_ERR(msgq_listener_thread)) {\n"
                "\t\tSDE_ERROR(\"kthread creation failed for msgq, hdl: %p\\n\",\n"
                "\t\t\t\tmsgq_listener_thread);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto kthread_create_fail;\n"
                "\t}\n",
            ),
            (
                "void sde_vm_msgq_deinit(struct sde_vm *sde_vm)\n"
                "{\n"
                "\tif (sde_vm->msgq_listener_thread)\n"
                "\t\tkthread_stop(sde_vm->msgq_listener_thread);\n"
                "\n"
                "\tif (sde_vm->msgq_handle)\n"
                "\t\thh_msgq_unregister(sde_vm->msgq_handle);\n"
                "}\n",
                "void sde_vm_msgq_deinit(struct sde_vm *sde_vm)\n"
                "{\n"
                "\tif (!sde_vm)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (sde_vm->msgq_listener_thread) {\n"
                "\t\tkthread_stop(sde_vm->msgq_listener_thread);\n"
                "\t\tsde_vm->msgq_listener_thread = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (sde_vm->msgq_handle) {\n"
                "\t\thh_msgq_unregister(sde_vm->msgq_handle);\n"
                "\t\tsde_vm->msgq_handle = NULL;\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 20. techpack/display/msm/sde/sde_vm_primary.c
    #     - _sde_vm_lend_mem: check hh_rm_get_vmid & IS_ERR_OR_NULL(vmid_desc)
    #     - _sde_vm_lend_irq: check IS_ERR_OR_NULL(irq_desc) before storing/deref
    #     - _sde_vm_deinit: clear sde_kms->vm = NULL (dangling UAF!)
    #     - sde_vm_primary_init: fix IS_ERR_OR_NULL(cookie) & assign kms->vm before register (no leak)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_vm_primary.c",
        "/* COS17_R8_W2B_SDE_VM_PRIMARY_FIX */",
        "sde_vm_primary.c ERR_PTR checks, hh_mem_notifier IS_ERR fix, leak & UAF fixes",
        [
            (
                "\thh_rm_get_vmid(HH_TRUSTED_VM, &trusted_vmid);\n"
                "\n"
                "\tvmid_desc = sde_vm_populate_vmid(trusted_vmid);\n"
                "\n"
                "\trc = hh_rm_mem_notify(mem_handle, HH_RM_MEM_NOTIFY_RECIPIENT_SHARED,\n",
                "\t/* COS17_R8_W2B_SDE_VM_PRIMARY_FIX */\n"
                "\trc = hh_rm_get_vmid(HH_TRUSTED_VM, &trusted_vmid);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"failed to get trusted vmid, rc = %d\\n\", rc);\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tvmid_desc = sde_vm_populate_vmid(trusted_vmid);\n"
                "\tif (IS_ERR_OR_NULL(vmid_desc)) {\n"
                "\t\trc = vmid_desc ? PTR_ERR(vmid_desc) : -ENOMEM;\n"
                "\t\tSDE_ERROR(\"failed to populate vmid desc, rc = %d\\n\", rc);\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\trc = hh_rm_mem_notify(mem_handle, HH_RM_MEM_NOTIFY_RECIPIENT_SHARED,\n",
            ),
            (
                "\tirq_desc = sde_vm_populate_irq(io_res);\n"
                "\n"
                "\t/* cache the irq list for validation during reclaim */\n"
                "\tsde_vm->irq_desc = irq_desc;\n",
                "\tirq_desc = sde_vm_populate_irq(io_res);\n"
                "\tif (IS_ERR_OR_NULL(irq_desc)) {\n"
                "\t\trc = irq_desc ? PTR_ERR(irq_desc) : -ENOMEM;\n"
                "\t\tSDE_ERROR(\"failed to populate irq desc, rc = %d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\t/* cache the irq list for validation during reclaim */\n"
                "\tsde_vm->irq_desc = irq_desc;\n",
            ),
            (
                "\tkfree(sde_vm);\n"
                "}\n"
                "\n"
                "static void _sde_vm_set_ops(struct sde_vm_ops *ops)\n",
                "\tkfree(sde_vm);\n"
                "\tsde_kms->vm = NULL;\n"
                "}\n"
                "\n"
                "static void _sde_vm_set_ops(struct sde_vm_ops *ops)\n",
            ),
            (
                "\t_sde_vm_set_ops(&sde_vm->base.vm_ops);\n"
                "\n"
                "\tcookie = hh_mem_notifier_register(HH_MEM_NOTIFIER_TAG_DISPLAY,\n"
                "\t\t\t       sde_vm_mem_release_notification_handler, sde_vm);\n"
                "\tif (!cookie) {\n"
                "\t\tSDE_ERROR(\"fails to register RM mem release notifier\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto init_fail;\n"
                "\t}\n"
                "\n"
                "\tsde_vm->base.mem_notification_cookie = cookie;\n"
                "\tsde_vm->base.sde_kms = kms;\n"
                "\tsde_vm->base.io_mem_handle = -1; // 0 is a valid handle\n"
                "\tkms->vm = &sde_vm->base;\n"
                "\n"
                "\tmutex_init(&sde_vm->base.vm_res_lock);\n",
                "\t_sde_vm_set_ops(&sde_vm->base.vm_ops);\n"
                "\tsde_vm->base.sde_kms = kms;\n"
                "\tsde_vm->base.io_mem_handle = -1; /* 0 is a valid handle */\n"
                "\tmutex_init(&sde_vm->base.vm_res_lock);\n"
                "\tkms->vm = &sde_vm->base;\n"
                "\n"
                "\tcookie = hh_mem_notifier_register(HH_MEM_NOTIFIER_TAG_DISPLAY,\n"
                "\t\t\t       sde_vm_mem_release_notification_handler, sde_vm);\n"
                "\tif (IS_ERR_OR_NULL(cookie)) {\n"
                "\t\tSDE_ERROR(\"fails to register RM mem release notifier\\n\");\n"
                "\t\trc = cookie ? PTR_ERR(cookie) : -EINVAL;\n"
                "\t\tgoto init_fail;\n"
                "\t}\n"
                "\n"
                "\tsde_vm->base.mem_notification_cookie = cookie;\n",
            ),
        ],
    )

    # =========================================================================
    # 21. techpack/display/msm/sde/sde_vm_trusted.c
    #     - __sgl_cmp: fix u64 diff truncation to int
    #     - _sde_vm_release_irq & _sde_vm_owns_hw: NULL guards
    #     - _sde_vm_populate_res: free io_res/sgl_desc and clear ERR_PTR on failure
    #     - _sde_vm_deinit: clear kms->vm = NULL (dangling UAF!)
    #     - _sde_vm_accept_mem: free sgl_desc and acl_desc on both error and success
    #     - _sde_vm_accept_irq: fix format arg exp_irq_data (NULL ptr) -> expected_irq
    #     - sde_vm_trusted_init: init io_mem_handle=-1, set kms->vm early, fix IS_ERR_OR_NULL(cookie) & rc
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_vm_trusted.c",
        "/* COS17_R8_W2B_SDE_VM_TRUSTED_FIX */",
        "sde_vm_trusted.c sgl/acl/io_res leaks, IS_ERR cookie, io_mem_handle init, and UAF fixes",
        [
            (
                "\treturn  (l->ipa_base - r->ipa_base);\n",
                "\t/* COS17_R8_W2B_SDE_VM_TRUSTED_FIX */\n"
                "\treturn (l->ipa_base > r->ipa_base) - (l->ipa_base < r->ipa_base);\n",
            ),
            (
                "\tstruct sde_vm_trusted *sde_vm = (struct sde_vm_trusted *)vm;\n"
                "\tstruct sde_vm_irq_desc *irq_desc = sde_vm->irq_desc;\n"
                "\tint i, rc = 0;\n"
                "\n"
                "\tfor (i = atomic_read(&sde_vm->base.n_irq_lent) - 1; i >= 0; i--) {\n",
                "\tstruct sde_vm_trusted *sde_vm;\n"
                "\tstruct sde_vm_irq_desc *irq_desc;\n"
                "\tint i, rc = 0;\n"
                "\n"
                "\tif (!vm)\n"
                "\t\treturn -EINVAL;\n"
                "\tsde_vm = (struct sde_vm_trusted *)vm;\n"
                "\tirq_desc = sde_vm->irq_desc;\n"
                "\tif (!irq_desc)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = atomic_read(&sde_vm->base.n_irq_lent) - 1; i >= 0; i--) {\n",
            ),
            (
                "\tvm->sgl_desc = sde_vm_populate_sgl(&io_res);\n"
                "\tif (IS_ERR_OR_NULL(vm->sgl_desc)) {\n"
                "\t\tSDE_ERROR(\"failed to parse sgl list\\n\");\n"
                "\t\treturn PTR_ERR(vm->sgl_desc);\n"
                "\t}\n"
                "\n"
                "\tvm->irq_desc = sde_vm_populate_irq(&io_res);\n"
                "\tif (IS_ERR_OR_NULL(vm->irq_desc)) {\n"
                "\t\tSDE_ERROR(\"failed to parse irq list\\n\");\n"
                "\t\treturn PTR_ERR(vm->irq_desc);\n"
                "\t}\n",
                "\tvm->sgl_desc = sde_vm_populate_sgl(&io_res);\n"
                "\tif (IS_ERR_OR_NULL(vm->sgl_desc)) {\n"
                "\t\tSDE_ERROR(\"failed to parse sgl list\\n\");\n"
                "\t\trc = vm->sgl_desc ? PTR_ERR(vm->sgl_desc) : -ENOMEM;\n"
                "\t\tvm->sgl_desc = NULL;\n"
                "\t\tsde_vm_free_resources(&io_res);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tvm->irq_desc = sde_vm_populate_irq(&io_res);\n"
                "\tif (IS_ERR_OR_NULL(vm->irq_desc)) {\n"
                "\t\tSDE_ERROR(\"failed to parse irq list\\n\");\n"
                "\t\trc = vm->irq_desc ? PTR_ERR(vm->irq_desc) : -ENOMEM;\n"
                "\t\tvm->irq_desc = NULL;\n"
                "\t\tkfree(vm->sgl_desc);\n"
                "\t\tvm->sgl_desc = NULL;\n"
                "\t\tsde_vm_free_resources(&io_res);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\tsde_vm = to_vm_trusted(sde_kms->vm);\n"
                "\n"
                "\towns_irq = (sde_vm->irq_desc->n_irq ==\n",
                "\tif (!sde_kms || !sde_kms->vm)\n"
                "\t\treturn false;\n"
                "\tsde_vm = to_vm_trusted(sde_kms->vm);\n"
                "\tif (!sde_vm->irq_desc)\n"
                "\t\treturn false;\n"
                "\n"
                "\towns_irq = (sde_vm->irq_desc->n_irq ==\n",
            ),
            (
                "\tkfree(sde_vm);\n"
                "}\n"
                "\n"
                "static int _sde_vm_accept_mem(struct sde_vm *vm)\n",
                "\tkfree(sde_vm);\n"
                "\tkms->vm = NULL;\n"
                "}\n"
                "\n"
                "static int _sde_vm_accept_mem(struct sde_vm *vm)\n",
            ),
            (
                "\tif (IS_ERR_OR_NULL(sgl_desc)) {\n"
                "\t\tSDE_ERROR(\"hh_rm_mem_accept failed with error, rc=%d\\n\",\n"
                "\t\t\t   PTR_ERR(sgl_desc));\n"
                "\t\trc = -EINVAL;\n"
                "\n"
                "\t\t/* ACCEPT didn't go through. So no need to call the RELEASE */\n"
                "\t\tsde_vm->base.io_mem_handle = -1;\n"
                "\t\tgoto accept_fail;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_vm_validate_sgl(sde_vm->sgl_desc, sgl_desc);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\n"
                "\t\t\t\"failed in sgl validation for SDE_VM_MEM_LABEL label, rc = %d\\n\",\n"
                "\t\t\trc);\n"
                "\t\tgoto accept_fail;\n"
                "\t}\n"
                "\n"
                "\tSDE_INFO(\"mem accept succeeded for SDE_VM_MEM_LABEL label\\n\");\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "accept_fail:\n"
                "\tkfree(acl_desc);\n",
                "\tif (IS_ERR_OR_NULL(sgl_desc)) {\n"
                "\t\tSDE_ERROR(\"hh_rm_mem_accept failed with error, rc=%ld\\n\",\n"
                "\t\t\t   PTR_ERR(sgl_desc));\n"
                "\t\trc = -EINVAL;\n"
                "\t\tsgl_desc = NULL;\n"
                "\n"
                "\t\t/* ACCEPT didn't go through. So no need to call the RELEASE */\n"
                "\t\tsde_vm->base.io_mem_handle = -1;\n"
                "\t\tgoto accept_fail;\n"
                "\t}\n"
                "\n"
                "\trc = _sde_vm_validate_sgl(sde_vm->sgl_desc, sgl_desc);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\n"
                "\t\t\t\"failed in sgl validation for SDE_VM_MEM_LABEL label, rc = %d\\n\",\n"
                "\t\t\trc);\n"
                "\t\tgoto accept_fail;\n"
                "\t}\n"
                "\n"
                "\tSDE_INFO(\"mem accept succeeded for SDE_VM_MEM_LABEL label\\n\");\n"
                "\n"
                "accept_fail:\n"
                "\tkfree(sgl_desc);\n"
                "\tkfree(acl_desc);\n",
            ),
            (
                "\t\tif (!exp_irq_data) {\n"
                "\t\t\tSDE_ERROR(\"failed to get irq data for irq: %d\\n\",\n"
                "\t\t\t\t\texp_irq_data);\n",
                "\t\tif (!exp_irq_data) {\n"
                "\t\t\tSDE_ERROR(\"failed to get irq data for irq: %d\\n\",\n"
                "\t\t\t\t\texpected_irq);\n",
            ),
            (
                "\t_sde_vm_set_ops(&sde_vm->base.vm_ops);\n"
                "\n"
                "\tsde_vm->base.sde_kms = kms;\n"
                "\n"
                "\tmutex_init(&sde_vm->base.vm_res_lock);\n"
                "\n"
                "\t/**\n"
                "\t * Optimize resource population by reading the entire HW resource\n"
                "\t * space once during init. Once trusted vm starts supporting\n"
                "\t * per-display space assignment, this read has to be done on each event\n"
                "\t * notification.\n"
                "\t */\n"
                "\trc = _sde_vm_populate_res(kms, sde_vm);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"failed to populate trusted vm res, rc= %d\\n\", rc);\n"
                "\t\tgoto init_fail;\n"
                "\t}\n"
                "\n"
                "\tcookie = hh_mem_notifier_register(HH_MEM_NOTIFIER_TAG_DISPLAY,\n"
                "\t\t\t       sde_vm_mem_lend_notification_handler, sde_vm);\n"
                "\tif (!cookie) {\n"
                "\t\tSDE_ERROR(\"fails to register RM mem lend notifier\\n\");\n"
                "\t\tgoto init_fail;\n"
                "\t}\n"
                "\tsde_vm->base.mem_notification_cookie = cookie;\n"
                "\n"
                "\trc = hh_irq_wait_for_lend_v2(HH_IRQ_LABEL_SDE, HH_PRIMARY_VM,\n"
                "\t\t\t\t  sde_vm_irq_lend_notification_handler,\n"
                "\t\t\t\t  (void *)sde_vm);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"wait for irq lend on label: %d failed, rc=%d\\n\",\n"
                "\t\t\t   HH_IRQ_LABEL_SDE, rc);\n"
                "\t\tgoto init_fail;\n"
                "\t}\n"
                "\n"
                "\tkms->vm = &sde_vm->base;\n",
                "\t_sde_vm_set_ops(&sde_vm->base.vm_ops);\n"
                "\n"
                "\tsde_vm->base.sde_kms = kms;\n"
                "\tsde_vm->base.io_mem_handle = -1;\n"
                "\n"
                "\tmutex_init(&sde_vm->base.vm_res_lock);\n"
                "\tkms->vm = &sde_vm->base;\n"
                "\n"
                "\t/**\n"
                "\t * Optimize resource population by reading the entire HW resource\n"
                "\t * space once during init. Once trusted vm starts supporting\n"
                "\t * per-display space assignment, this read has to be done on each event\n"
                "\t * notification.\n"
                "\t */\n"
                "\trc = _sde_vm_populate_res(kms, sde_vm);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"failed to populate trusted vm res, rc= %d\\n\", rc);\n"
                "\t\tgoto init_fail;\n"
                "\t}\n"
                "\n"
                "\tcookie = hh_mem_notifier_register(HH_MEM_NOTIFIER_TAG_DISPLAY,\n"
                "\t\t\t       sde_vm_mem_lend_notification_handler, sde_vm);\n"
                "\tif (IS_ERR_OR_NULL(cookie)) {\n"
                "\t\tSDE_ERROR(\"fails to register RM mem lend notifier\\n\");\n"
                "\t\trc = cookie ? PTR_ERR(cookie) : -EINVAL;\n"
                "\t\tgoto init_fail;\n"
                "\t}\n"
                "\tsde_vm->base.mem_notification_cookie = cookie;\n"
                "\n"
                "\trc = hh_irq_wait_for_lend_v2(HH_IRQ_LABEL_SDE, HH_PRIMARY_VM,\n"
                "\t\t\t\t  sde_vm_irq_lend_notification_handler,\n"
                "\t\t\t\t  (void *)sde_vm);\n"
                "\tif (rc) {\n"
                "\t\tSDE_ERROR(\"wait for irq lend on label: %d failed, rc=%d\\n\",\n"
                "\t\t\t   HH_IRQ_LABEL_SDE, rc);\n"
                "\t\tgoto init_fail;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 22. techpack/display/msm/sde/sde_wb.c
    #     - sde_wb_is_format_valid: guard !wb_dev || !wb_dev->wb_cfg
    #     - sde_wb_connector_get_modes: destroy mode on drm_mode_convert_umode fail (leak)
    #     - sde_wb_get_mode_info: lock wb_lock & guard wb_dev->modes (race/UAF)
    #     - sde_wb_connector_set_info_blob: guard wb_dev->wb_cfg && wb_dev->wb_cfg->sblk
    #     - sde_wb_config: call drm_connector_put(connector) on both error & success (refcount leak!)
    #     - sde_wb_drm_init: guard priv->kms && sde_kms->catalog
    #     - sde_wb_probe: unlink wb_dev->wb_list from sde_wb_list on component_add fail (UAF!)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde/sde_wb.c",
        "/* COS17_R8_W2B_SDE_WB_FIX */",
        "sde_wb.c connector refcount leak, probe list UAF, mode leak, locking, and NULL fixes",
        [
            (
                "static int sde_wb_is_format_valid(struct sde_wb_device *wb_dev,\n"
                "\t\tu32 pixel_format, u64 format_modifier)\n"
                "{\n"
                "\tconst struct sde_format_extended *fmts = wb_dev->wb_cfg->format_list;\n"
                "\tint i;\n"
                "\n"
                "\tif (!fmts)\n"
                "\t\treturn false;\n",
                "static int sde_wb_is_format_valid(struct sde_wb_device *wb_dev,\n"
                "\t\tu32 pixel_format, u64 format_modifier)\n"
                "{\n"
                "\tconst struct sde_format_extended *fmts;\n"
                "\tint i;\n"
                "\n"
                "\t/* COS17_R8_W2B_SDE_WB_FIX */\n"
                "\tif (!wb_dev || !wb_dev->wb_cfg || !wb_dev->wb_cfg->format_list)\n"
                "\t\treturn false;\n"
                "\n"
                "\tfmts = wb_dev->wb_cfg->format_list;\n",
            ),
            (
                "\t\t\tret = drm_mode_convert_umode(wb_dev->drm_dev, mode,\n"
                "\t\t\t\t\t&wb_dev->modes[i]);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tSDE_ERROR(\"failed to convert mode %d\\n\", ret);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n",
                "\t\t\tret = drm_mode_convert_umode(wb_dev->drm_dev, mode,\n"
                "\t\t\t\t\t&wb_dev->modes[i]);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tSDE_ERROR(\"failed to convert mode %d\\n\", ret);\n"
                "\t\t\t\tdrm_mode_destroy(connector->dev, mode);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n",
            ),
            (
                "\t/* find maximum display width to support */\n"
                "\tfor (i = 0; i < wb_dev->count_modes; i++)\n"
                "\t\thdisplay = max(hdisplay, wb_dev->modes[i].hdisplay);\n",
                "\t/* find maximum display width to support */\n"
                "\tmutex_lock(&wb_dev->wb_lock);\n"
                "\tif (wb_dev->modes) {\n"
                "\t\tfor (i = 0; i < wb_dev->count_modes; i++)\n"
                "\t\t\thdisplay = max(hdisplay, wb_dev->modes[i].hdisplay);\n"
                "\t}\n"
                "\tmutex_unlock(&wb_dev->wb_lock);\n",
            ),
            (
                "\tsde_kms_info_add_keyint(info,\n"
                "\t\t\t\"maxlinewidth\",\n"
                "\t\t\twb_dev->wb_cfg->sblk->maxlinewidth);\n"
                "\n"
                "\tsde_kms_info_add_keyint(info,\n"
                "\t\t\t\"maxlinewidth_linear\",\n"
                "\t\t\twb_dev->wb_cfg->sblk->maxlinewidth_linear);\n",
                "\tif (wb_dev->wb_cfg && wb_dev->wb_cfg->sblk) {\n"
                "\t\tsde_kms_info_add_keyint(info,\n"
                "\t\t\t\t\"maxlinewidth\",\n"
                "\t\t\t\twb_dev->wb_cfg->sblk->maxlinewidth);\n"
                "\n"
                "\t\tsde_kms_info_add_keyint(info,\n"
                "\t\t\t\t\"maxlinewidth_linear\",\n"
                "\t\t\t\twb_dev->wb_cfg->sblk->maxlinewidth_linear);\n"
                "\t}\n",
            ),
            (
                "\tmutex_unlock(&wb_dev->wb_lock);\n"
                "\tdrm_helper_hpd_irq_event(drm_dev);\n"
                "fail:\n"
                "\treturn rc;\n",
                "\tmutex_unlock(&wb_dev->wb_lock);\n"
                "\tdrm_helper_hpd_irq_event(drm_dev);\n"
                "fail:\n"
                "\tif (connector)\n"
                "\t\tdrm_connector_put(connector);\n"
                "\treturn rc;\n",
            ),
            (
                "\tif (wb_dev->drm_dev->dev_private) {\n"
                "\t\tstruct msm_drm_private *priv = wb_dev->drm_dev->dev_private;\n"
                "\t\tstruct sde_kms *sde_kms = to_sde_kms(priv->kms);\n"
                "\n"
                "\t\tif (wb_dev->index < sde_kms->catalog->wb_count) {\n"
                "\t\t\twb_dev->wb_idx = sde_kms->catalog->wb[wb_dev->index].id;\n"
                "\t\t\twb_dev->wb_cfg = &sde_kms->catalog->wb[wb_dev->index];\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (wb_dev->drm_dev->dev_private) {\n"
                "\t\tstruct msm_drm_private *priv = wb_dev->drm_dev->dev_private;\n"
                "\n"
                "\t\tif (priv->kms) {\n"
                "\t\t\tstruct sde_kms *sde_kms = to_sde_kms(priv->kms);\n"
                "\n"
                "\t\t\tif (sde_kms->catalog &&\n"
                "\t\t\t\t\twb_dev->index < sde_kms->catalog->wb_count) {\n"
                "\t\t\t\twb_dev->wb_idx = sde_kms->catalog->wb[wb_dev->index].id;\n"
                "\t\t\t\twb_dev->wb_cfg = &sde_kms->catalog->wb[wb_dev->index];\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (!_sde_wb_dev_init(wb_dev)) {\n"
                "\t\tret = component_add(&pdev->dev, &sde_wb_comp_ops);\n"
                "\t\tif (ret)\n"
                "\t\t\tpr_err(\"component add failed\\n\");\n"
                "\t}\n",
                "\tif (!_sde_wb_dev_init(wb_dev)) {\n"
                "\t\tret = component_add(&pdev->dev, &sde_wb_comp_ops);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"component add failed\\n\");\n"
                "\t\t\tmutex_lock(&sde_wb_list_lock);\n"
                "\t\t\tlist_del(&wb_dev->wb_list);\n"
                "\t\t\tmutex_unlock(&sde_wb_list_lock);\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )
