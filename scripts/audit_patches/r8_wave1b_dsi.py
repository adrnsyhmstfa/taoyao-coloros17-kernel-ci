"""Round 8 Wave 1B deep semantic kernel audit: techpack/display/msm/dsi/ (23/23 compiled files audited).

Audited files (23 total):
- Modified (19 files):
  1.  techpack/display/msm/dsi/dsi_clk_manager.c
  2.  techpack/display/msm/dsi/dsi_ctrl.c
  3.  techpack/display/msm/dsi/dsi_ctrl_hw_1_4.c
  4.  techpack/display/msm/dsi/dsi_ctrl_hw_2_0.c
  5.  techpack/display/msm/dsi/dsi_ctrl_hw_2_2.c
  6.  techpack/display/msm/dsi/dsi_ctrl_hw_cmn.c
  7.  techpack/display/msm/dsi/dsi_display.c
  8.  techpack/display/msm/dsi/dsi_display_test.c
  9.  techpack/display/msm/dsi/dsi_drm.c
  10. techpack/display/msm/dsi/dsi_panel.c
  11. techpack/display/msm/dsi/dsi_phy.c
  12. techpack/display/msm/dsi/dsi_phy_hw_v2_0.c
  13. techpack/display/msm/dsi/dsi_phy_hw_v3_0.c
  14. techpack/display/msm/dsi/dsi_phy_hw_v4_0.c
  15. techpack/display/msm/dsi/dsi_phy_timing_calc.c
  16. techpack/display/msm/dsi/dsi_pll.c
  17. techpack/display/msm/dsi/dsi_pll_10nm.c
  18. techpack/display/msm/dsi/dsi_pll_5nm.c
  19. techpack/display/msm/dsi/dsi_pwr.c
- Audited-clean (4 files):
  1.  techpack/display/msm/dsi/dsi_catalog.c
  2.  techpack/display/msm/dsi/dsi_phy_timing_v2_0.c
  3.  techpack/display/msm/dsi/dsi_phy_timing_v3_0.c
  4.  techpack/display/msm/dsi/dsi_phy_timing_v4_0.c
"""

import os
from typing import Callable

from .common import apply_anchor_patch


def _apply_reg_dump_scnprintf(
    kroot: str,
    patch_file: Callable,
    rel_path: str,
    marker: str,
    desc: str,
    fn_anchor: str,
    fn_repl: str,
    expected_cnt: int,
) -> None:
    """Convert chained snprintf() register dumps to bounds-safe scnprintf()."""
    full_path = os.path.join(kroot, rel_path)
    if not os.path.exists(full_path):
        return

    old_call = "len += snprintf((buf + len), (size - len),"
    new_call = "len += scnprintf((buf + len), (size - len),"

    def _xform(txt: str) -> str:
        if marker in txt:
            return txt
        assert txt.count(fn_anchor) == 1, f"{rel_path} ({desc}) fn_anchor count={txt.count(fn_anchor)}"
        assert txt.count(old_call) == expected_cnt, (
            f"{rel_path} ({desc}) snprintf count={txt.count(old_call)} != {expected_cnt}"
        )
        txt = txt.replace(fn_anchor, fn_repl, 1)
        txt = txt.replace(old_call, new_call)
        return txt

    patch_file(full_path, desc, _xform)


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 8 Wave 1B DSI subsystem audit fixes."""
    # =========================================================================
    # 1. techpack/display/msm/dsi/dsi_ctrl_hw_1_4.c
    # =========================================================================
    _apply_reg_dump_scnprintf(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_ctrl_hw_1_4.c",
        "/* COS17_R8_W1B_DSI_CTRL_HW_1_4_FIX */",
        "dsi_ctrl_hw_1_4.c guard reg_dump_to_buffer params and convert 72 chained snprintf calls to scnprintf",
        (
            "ssize_t dsi_ctrl_hw_14_reg_dump_to_buffer(struct dsi_ctrl_hw *ctrl,\n"
            "\t\t\t\t\t  char *buf,\n"
            "\t\t\t\t\t  u32 size)\n"
            "{\n"
            "\tu32 len = 0;\n"
        ),
        (
            "ssize_t dsi_ctrl_hw_14_reg_dump_to_buffer(struct dsi_ctrl_hw *ctrl,\n"
            "\t\t\t\t\t  char *buf,\n"
            "\t\t\t\t\t  u32 size)\n"
            "{\n"
            "\tu32 len = 0; /* COS17_R8_W1B_DSI_CTRL_HW_1_4_FIX */\n"
            "\n"
            "\tif (!ctrl || !buf || !size)\n"
            "\t\treturn 0;\n"
        ),
        72,
    )

    # =========================================================================
    # 2. techpack/display/msm/dsi/dsi_ctrl_hw_2_0.c
    # =========================================================================
    _apply_reg_dump_scnprintf(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_ctrl_hw_2_0.c",
        "/* COS17_R8_W1B_DSI_CTRL_HW_2_0_FIX */",
        "dsi_ctrl_hw_2_0.c guard reg_dump_to_buffer params and convert 77 chained snprintf calls to scnprintf",
        (
            "ssize_t dsi_ctrl_hw_20_reg_dump_to_buffer(struct dsi_ctrl_hw *ctrl,\n"
            "\t\t\t\t\t  char *buf,\n"
            "\t\t\t\t\t  u32 size)\n"
            "{\n"
            "\tu32 len = 0;\n"
        ),
        (
            "ssize_t dsi_ctrl_hw_20_reg_dump_to_buffer(struct dsi_ctrl_hw *ctrl,\n"
            "\t\t\t\t\t  char *buf,\n"
            "\t\t\t\t\t  u32 size)\n"
            "{\n"
            "\tu32 len = 0; /* COS17_R8_W1B_DSI_CTRL_HW_2_0_FIX */\n"
            "\n"
            "\tif (!ctrl || !buf || !size)\n"
            "\t\treturn 0;\n"
        ),
        77,
    )

    # =========================================================================
    # 3. techpack/display/msm/dsi/dsi_ctrl_hw_2_2.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_ctrl_hw_2_2.c",
        "/* COS17_R8_W1B_DSI_CTRL_HW_2_2_FIX */",
        "dsi_ctrl_hw_2_2.c bounds-check dma_cmd_trigger before indexing trigger_map",
        [
            (
                "\treg = DSI_R32(ctrl, DSI_TRIG_CTRL);\n"
                "\treg &= ~BIT(16); /* Reset DMA_TRG_MUX */\n"
                "\treg &= ~(0xF); /* Reset DMA_TRIGGER_SEL */\n"
                "\treg |= (trigger_map[cfg->dma_cmd_trigger] & 0xF);\n"
                "\tDSI_W32(ctrl, DSI_TRIG_CTRL, reg);\n",
                "\tif (!ctrl || !cfg || cfg->dma_cmd_trigger >= DSI_TRIGGER_MAX) /* COS17_R8_W1B_DSI_CTRL_HW_2_2_FIX */\n"
                "\t\treturn;\n"
                "\n"
                "\treg = DSI_R32(ctrl, DSI_TRIG_CTRL);\n"
                "\treg &= ~BIT(16); /* Reset DMA_TRG_MUX */\n"
                "\treg &= ~(0xF); /* Reset DMA_TRIGGER_SEL */\n"
                "\treg |= (trigger_map[cfg->dma_cmd_trigger] & 0xF);\n"
                "\tDSI_W32(ctrl, DSI_TRIG_CTRL, reg);\n",
            ),
        ],
    )

    # =========================================================================
    # 4. techpack/display/msm/dsi/dsi_ctrl_hw_cmn.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_ctrl_hw_cmn.c",
        "/* COS17_R8_W1B_DSI_CTRL_HW_CMN_FIX */",
        "dsi_ctrl_hw_cmn.c fix trigger/format OOB reads, compression div-by-zero, repeated_bytes underflow, and DBG format mismatch",
        [
            (
                "\treg &= ~(0x7 << 4);\n"
                "\treg |= (trigger_map[cfg->mdp_cmd_trigger] & 0x7) << 4;\n"
                "\n"
                "\tDSI_W32(ctrl, DSI_TRIG_CTRL, reg);\n",
                "\tif (cfg->mdp_cmd_trigger >= DSI_TRIGGER_MAX) /* COS17_R8_W1B_DSI_CTRL_HW_CMN_FIX */\n"
                "\t\treturn;\n"
                "\n"
                "\treg &= ~(0x7 << 4);\n"
                "\treg |= (trigger_map[cfg->mdp_cmd_trigger] & 0x7) << 4;\n"
                "\n"
                "\tDSI_W32(ctrl, DSI_TRIG_CTRL, reg);\n",
            ),
            (
                "\t\tmode->h_active = DIV_ROUND_UP(mode->h_active *\n"
                "\t\t\t\tmode->pclk_scale.numer,\n"
                "\t\t\t\tmode->pclk_scale.denom);\n",
                "\t\tif (mode->pclk_scale.denom)\n"
                "\t\t\tmode->h_active = DIV_ROUND_UP(mode->h_active *\n"
                "\t\t\t\t\tmode->pclk_scale.numer,\n"
                "\t\t\t\t\tmode->pclk_scale.denom);\n",
            ),
            (
                "\t\tpic_width = roi ? roi->w : mode->h_active;\n"
                "\t\tmemcpy(&dsc, mode->dsc, sizeof(dsc));\n"
                "\n"
                "\t\tthis_frame_slices = pic_width / dsc.config.slice_width;\n",
                "\t\tpic_width = roi ? roi->w : mode->h_active;\n"
                "\t\tmemcpy(&dsc, mode->dsc, sizeof(dsc));\n"
                "\t\tif (!dsc.config.slice_width) {\n"
                "\t\t\tDSI_CTRL_HW_ERR(ctrl, \"invalid dsc slice_width\\n\");\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tthis_frame_slices = pic_width / dsc.config.slice_width;\n",
            ),
            (
                "\t\tpic_width = roi ? roi->w : mode->h_active;\n"
                "\t\tmemcpy(&vdc, mode->vdc, sizeof(vdc));\n"
                "\t\tthis_frame_slices = pic_width / vdc.slice_width;\n",
                "\t\tpic_width = roi ? roi->w : mode->h_active;\n"
                "\t\tmemcpy(&vdc, mode->vdc, sizeof(vdc));\n"
                "\t\tif (!vdc.slice_width) {\n"
                "\t\t\tDSI_CTRL_HW_ERR(ctrl, \"invalid vdc slice_width\\n\");\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tthis_frame_slices = pic_width / vdc.slice_width;\n",
            ),
            (
                "\treg |= (cfg->vc_id & 0x3);\n"
                "\treg |= (video_mode_format_map[common_cfg->dst_format] & 0x7) << 4;\n"
                "\tDSI_W32(ctrl, DSI_VIDEO_MODE_CTRL, reg);\n",
                "\tif (common_cfg->dst_format >= DSI_PIXEL_FORMAT_MAX) {\n"
                "\t\tDSI_CTRL_HW_ERR(ctrl, \"invalid dst_format %u\\n\", common_cfg->dst_format);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\treg |= (cfg->vc_id & 0x3);\n"
                "\treg |= (video_mode_format_map[common_cfg->dst_format] & 0x7) << 4;\n"
                "\tDSI_W32(ctrl, DSI_VIDEO_MODE_CTRL, reg);\n",
            ),
            (
                "\treg |= (common_cfg->bit_swap_blue ? BIT(12) : 0);\n"
                "\treg |= cmd_mode_format_map[common_cfg->dst_format];\n"
                "\tDSI_W32(ctrl, DSI_COMMAND_MODE_MDP_CTRL, reg);\n",
                "\tif (common_cfg->dst_format >= DSI_PIXEL_FORMAT_MAX) {\n"
                "\t\tDSI_CTRL_HW_ERR(ctrl, \"invalid dst_format %u\\n\", common_cfg->dst_format);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\treg |= (common_cfg->bit_swap_blue ? BIT(12) : 0);\n"
                "\treg |= cmd_mode_format_map[common_cfg->dst_format];\n"
                "\tDSI_W32(ctrl, DSI_COMMAND_MODE_MDP_CTRL, reg);\n",
            ),
            (
                "\tlp = (u32 *)rd_buf;\n"
                "\ttemp = (u32 *)reg;\n"
                "\tcnt = (rx_byte + 3) >> 2;\n"
                "\n"
                "\tif (cnt > 4)\n"
                "\t\tcnt = 4;\n"
                "\n"
                "\tread_cnt = (DSI_R32(ctrl, DSI_RDBK_DATA_CTRL) >> 16);\n"
                "\tack_err = (rx_byte == 4) ? (read_cnt == 8) :\n"
                "\t\t\t((read_cnt - 4) == (pkt_size + 6));\n"
                "\n"
                "\tif (ack_err)\n"
                "\t\tread_cnt -= 4;\n"
                "\tif (!read_cnt) {\n"
                "\t\tDSI_CTRL_HW_ERR(ctrl, \"Panel detected error, no data read\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (read_cnt > 16) {\n"
                "\t\tint bytes_shifted, data_lost = 0, rem_header = 0;\n"
                "\n"
                "\t\tbytes_shifted = read_cnt - rx_byte;\n"
                "\t\tif (bytes_shifted >= 4)\n"
                "\t\t\tdata_lost = bytes_shifted - 4; /* remove DCS header */\n"
                "\t\telse\n"
                "\t\t\trem_header = 4 - bytes_shifted; /* remaining header */\n"
                "\n"
                "\t\trepeated_bytes = (read_offset - 4) - data_lost + rem_header;\n"
                "\t}\n",
                "\tif (!ctrl || !rd_buf || !hw_read_cnt)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tlp = (u32 *)rd_buf;\n"
                "\ttemp = (u32 *)reg;\n"
                "\tcnt = (rx_byte + 3) >> 2;\n"
                "\n"
                "\tif (cnt > 4)\n"
                "\t\tcnt = 4;\n"
                "\n"
                "\tread_cnt = (DSI_R32(ctrl, DSI_RDBK_DATA_CTRL) >> 16);\n"
                "\tack_err = (rx_byte == 4) ? (read_cnt == 8) :\n"
                "\t\t\t(read_cnt >= 4 && ((read_cnt - 4) == (pkt_size + 6)));\n"
                "\n"
                "\tif (ack_err)\n"
                "\t\tread_cnt -= 4;\n"
                "\tif (!read_cnt) {\n"
                "\t\tDSI_CTRL_HW_ERR(ctrl, \"Panel detected error, no data read\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (read_cnt > 16) {\n"
                "\t\tint bytes_shifted, data_lost = 0, rem_header = 0, rep;\n"
                "\n"
                "\t\tbytes_shifted = read_cnt - rx_byte;\n"
                "\t\tif (bytes_shifted >= 4)\n"
                "\t\t\tdata_lost = bytes_shifted - 4; /* remove DCS header */\n"
                "\t\telse\n"
                "\t\t\trem_header = 4 - bytes_shifted; /* remaining header */\n"
                "\n"
                "\t\trep = (int)read_offset - 4 - data_lost + rem_header;\n"
                "\t\tif (rep < 0)\n"
                "\t\t\trep = 0;\n"
                "\t\telse if (rep > 16)\n"
                "\t\t\trep = 16;\n"
                "\t\trepeated_bytes = (u32)rep;\n"
                "\t}\n",
            ),
            (
                "\tDSI_CTRL_HW_DBG(ctrl, \"[DSI_%d] enable errors = 0x%llx, int_mask0=0x%x\\n\",\n"
                "\t\t errors, int_mask0);\n",
                "\tDSI_CTRL_HW_DBG(ctrl, \"enable errors = 0x%llx, int_mask0=0x%x\\n\",\n"
                "\t\t errors, int_mask0);\n",
            ),
            (
                "\t/* Initialize the default trigger used for Command Mode DMA path. */\n"
                "\treg = DSI_R32(ctrl, DSI_TRIG_CTRL);\n"
                "\treg &= ~BIT(16); /* Reset DMA_TRG_MUX */\n"
                "\treg &= ~(0xF); /* Reset DMA_TRIGGER_SEL */\n"
                "\treg |= (trigger_map[cfg->dma_cmd_trigger] & 0xF);\n",
                "\tif (!ctrl || !cfg || cfg->dma_cmd_trigger >= DSI_TRIGGER_MAX)\n"
                "\t\treturn;\n"
                "\n"
                "\t/* Initialize the default trigger used for Command Mode DMA path. */\n"
                "\treg = DSI_R32(ctrl, DSI_TRIG_CTRL);\n"
                "\treg &= ~BIT(16); /* Reset DMA_TRG_MUX */\n"
                "\treg &= ~(0xF); /* Reset DMA_TRIGGER_SEL */\n"
                "\treg |= (trigger_map[cfg->dma_cmd_trigger] & 0xF);\n",
            ),
        ],
    )

    # =========================================================================
    # 5. techpack/display/msm/dsi/dsi_pwr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_pwr.c",
        "/* COS17_R8_W1B_DSI_PWR_FIX */",
        "dsi_pwr.c fix supply node OOB, opt-mode/enable/mode_set NULL checks, reverse unwind labels, and available-child count mismatch",
        [
            (
                "\tdsi_for_each_child_node(root, node) {\n"
                "\t\tconst char *st = NULL;\n"
                "\n"
                "\t\trc = utils->read_string(node, \"qcom,supply-name\", &st); /* COS17_R2_DSI_PWR_FIX */\n",
                "\tdsi_for_each_child_node(root, node) {\n"
                "\t\tconst char *st = NULL;\n"
                "\n"
                "\t\tif ((u32)i >= regs->count) { /* COS17_R8_W1B_DSI_PWR_FIX */\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto error_put;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = utils->read_string(node, \"qcom,supply-name\", &st); /* COS17_R2_DSI_PWR_FIX */\n",
            ),
            (
                "int dsi_pwr_config_vreg_opt_mode(struct dsi_regulator_info *regs,\n"
                "\t\t\t\tbool enable)\n"
                "{\n"
                "\tint i = 0, rc = 0;\n"
                "\tstruct dsi_vreg *vreg;\n"
                "\tu32 mode;\n"
                "\n"
                "\tfor (i = 0; i < regs->count; i++) {\n",
                "int dsi_pwr_config_vreg_opt_mode(struct dsi_regulator_info *regs,\n"
                "\t\t\t\tbool enable)\n"
                "{\n"
                "\tint i = 0, rc = 0;\n"
                "\tstruct dsi_vreg *vreg;\n"
                "\tu32 mode;\n"
                "\n"
                "\tif (!regs)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!regs->count)\n"
                "\t\treturn 0;\n"
                "\tif (!regs->vregs)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < regs->count; i++) {\n",
            ),
            (
                "error_disable_opt_mode:\n"
                "\t(void)regulator_set_load(regs->vregs[i].vreg,\n"
                "\t\t\t\t regs->vregs[i].disable_load);\n"
                "\n"
                "error_disable_voltage:\n"
                "\tif (num_of_v > 0)\n"
                "\t\t(void)regulator_set_voltage(regs->vregs[i].vreg,\n"
                "\t\t\t\t\t    0, regs->vregs[i].max_voltage);\n",
                "error_disable_voltage:\n"
                "\tif (num_of_v > 0)\n"
                "\t\t(void)regulator_set_voltage(regs->vregs[i].vreg,\n"
                "\t\t\t\t\t    0, regs->vregs[i].max_voltage);\n"
                "\n"
                "error_disable_opt_mode:\n"
                "\t(void)regulator_set_load(regs->vregs[i].vreg,\n"
                "\t\t\t\t regs->vregs[i].disable_load);\n",
            ),
            (
                "\tfor_each_child_of_node(supply_root_node, supply_node)\n"
                "\t\tregs->count++;\n",
                "\tfor_each_available_child_of_node(supply_root_node, supply_node)\n"
                "\t\tregs->count++;\n",
            ),
            (
                "int dsi_pwr_enable_regulator(struct dsi_regulator_info *regs, bool enable)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (regs->count == 0) {\n",
                "int dsi_pwr_enable_regulator(struct dsi_regulator_info *regs, bool enable)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!regs)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (regs->count == 0) {\n",
            ),
            (
                "\tint i = 0, rc = 0;\n"
                "\tstruct dsi_vreg *vreg;\n"
                "\n"
                "\tif (regs->count == 0)\n"
                "\t\treturn -EINVAL;\n",
                "\tint i = 0, rc = 0;\n"
                "\tstruct dsi_vreg *vreg;\n"
                "\n"
                "\tif (!regs || !reg_name)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (regs->count == 0)\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 6. techpack/display/msm/dsi/dsi_phy_timing_calc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_phy_timing_calc.c",
        "/* COS17_R8_W1B_DSI_PHY_TIMING_CALC_FIX */",
        "dsi_phy_timing_calc.c fix div-by-zero, NULL/bounds checks, and dangling timing_ops pointer on unsupported PHY version",
        [
            (
                "\trec_cal2 = cal_clk_pulse_time(input1, 0, clk_params->bitclk_mbps);\n"
                "\trec_cal2 += t->mipi_min;\n"
                "\n"
                "\tt->rec_min = div_s64(rec_cal2, rec_cal1) - 1;\n",
                "\trec_cal2 = cal_clk_pulse_time(input1, 0, clk_params->bitclk_mbps);\n"
                "\trec_cal2 += t->mipi_min;\n"
                "\n"
                "\tif (!rec_cal1) /* COS17_R8_W1B_DSI_PHY_TIMING_CALC_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\tt->rec_min = div_s64(rec_cal2, rec_cal1) - 1;\n",
            ),
            (
                "\tclk_16 = cal_clk_pulse_time(16, 0, clk_params->bitclk_mbps);\n"
                "\n"
                "\trec_temp1 = 52 + clk_prepare + clk_zero + 54;\n"
                "\tt->rec_min = div_s64(rec_temp1, clk_16) - 1;\n",
                "\tclk_16 = cal_clk_pulse_time(16, 0, clk_params->bitclk_mbps);\n"
                "\tif (!clk_16)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trec_temp1 = 52 + clk_prepare + clk_zero + 54;\n"
                "\tt->rec_min = div_s64(rec_temp1, clk_16) - 1;\n",
            ),
            (
                "\tstruct phy_timing_desc desc;\n"
                "\tstruct phy_clk_params clk_params = {0};\n"
                "\tstruct phy_timing_ops *ops = phy->ops.timing_ops;\n"
                "\n"
                "\tu32 phy_type = host->phy_type;\n"
                "\n"
                "\tmemset(&desc, 0x0, sizeof(desc));\n"
                "\th_total = dsi_h_total_dce(mode);\n"
                "\tv_total = DSI_V_TOTAL(mode);\n"
                "\n"
                "\tbpp = bits_per_pixel[host->dst_format];\n",
                "\tstruct phy_timing_desc desc;\n"
                "\tstruct phy_clk_params clk_params = {0};\n"
                "\tstruct phy_timing_ops *ops;\n"
                "\tu32 phy_type;\n"
                "\n"
                "\tif (!phy || !mode || !host || !timing || !phy->ops.timing_ops)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (host->dst_format >= DSI_PIXEL_FORMAT_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tops = phy->ops.timing_ops;\n"
                "\tphy_type = host->phy_type;\n"
                "\n"
                "\tmemset(&desc, 0x0, sizeof(desc));\n"
                "\th_total = dsi_h_total_dce(mode);\n"
                "\tv_total = DSI_V_TOTAL(mode);\n"
                "\n"
                "\tbpp = bits_per_pixel[host->dst_format];\n",
            ),
            (
                "\tif (use_mode_bit_clk)\n"
                "\t\tx = mode->clk_rate_hz;\n"
                "\telse {\n"
                "\t\tx = mult_frac(v_total * h_total, inter_num, num_of_lanes);\n"
                "\t\tif (phy_type == DSI_PHY_TYPE_CPHY)\n"
                "\t\t\tx = mult_frac(x, 7, 16);\n"
                "\t}\n"
                "\ty = rounddown(x, 1);\n"
                "\n"
                "\tclk_params.bitclk_mbps = rounddown(DIV_ROUND_UP_ULL(y, 1000000), 1);\n",
                "\tif (use_mode_bit_clk) {\n"
                "\t\tx = mode->clk_rate_hz;\n"
                "\t} else {\n"
                "\t\tif (!num_of_lanes)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tx = mult_frac(v_total * h_total, inter_num, num_of_lanes);\n"
                "\t\tif (phy_type == DSI_PHY_TYPE_CPHY)\n"
                "\t\t\tx = mult_frac(x, 7, 16);\n"
                "\t}\n"
                "\ty = rounddown(x, 1);\n"
                "\n"
                "\tclk_params.bitclk_mbps = rounddown(DIV_ROUND_UP_ULL(y, 1000000), 1);\n"
                "\tif (!clk_params.bitclk_mbps)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (version == DSI_PHY_VERSION_UNKNOWN ||\n"
                "\t    version >= DSI_PHY_VERSION_MAX || !phy) {\n"
                "\t\tDSI_PHY_ERR(phy, \"Unsupported version: %d\\n\", version);\n"
                "\t\treturn -ENOTSUPP;\n"
                "\t}\n",
                "\tif (!phy)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (version == DSI_PHY_VERSION_UNKNOWN ||\n"
                "\t    version >= DSI_PHY_VERSION_MAX) {\n"
                "\t\tDSI_PHY_ERR(phy, \"Unsupported version: %d\\n\", version);\n"
                "\t\treturn -ENOTSUPP;\n"
                "\t}\n",
            ),
            (
                "\tdefault:\n"
                "\t\tkfree(ops);\n"
                "\t\treturn -ENOTSUPP;\n",
                "\tdefault:\n"
                "\t\tphy->ops.timing_ops = NULL;\n"
                "\t\tkfree(ops);\n"
                "\t\treturn -ENOTSUPP;\n",
            ),
        ],
    )

    # =========================================================================
    # 7. techpack/display/msm/dsi/dsi_pll.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_pll.c",
        "/* COS17_R8_W1B_DSI_PLL_FIX */",
        "dsi_pll.c fix bootmem u32 wrap, dfps memcpy_fromio OOB read, and trusted VM stale error return",
        [
            (
                "\tpfn_start = mem_addr >> PAGE_SHIFT;\n"
                "\tpfn_end = (mem_addr + size) >> PAGE_SHIFT;\n",
                "\tpfn_start = mem_addr >> PAGE_SHIFT; /* COS17_R8_W1B_DSI_PLL_FIX */\n"
                "\tpfn_end = ((u64)mem_addr + size) >> PAGE_SHIFT;\n",
            ),
            (
                "\t/* maintain compatibility for 32/64 bit */\n"
                "\toffsets[0] = (u32) of_read_ulong(addr, 2);\n"
                "\toffsets[1] = (u32) size;\n"
                "\n"
                "\ttrim_codes = memremap(offsets[0], offsets[1], MEMREMAP_WB);\n",
                "\t/* maintain compatibility for 32/64 bit */\n"
                "\toffsets[0] = (u32) of_read_ulong(addr, 2);\n"
                "\toffsets[1] = (u32) size;\n"
                "\tif (offsets[1] < sizeof(struct dfps_info)) {\n"
                "\t\tDSI_PLL_ERR(pll_res, \"dfps region too small: %u\\n\", offsets[1]);\n"
                "\t\tgoto mem_err;\n"
                "\t}\n"
                "\n"
                "\ttrim_codes = memremap(offsets[0], offsets[1], MEMREMAP_WB);\n",
            ),
            (
                "\tif (!pdev->dev.of_node) {\n"
                "\t\tpr_err(\"Invalid DSI PHY node\\n\");\n"
                "\t\treturn -ENOTSUPP;\n"
                "\t}\n",
                "\tif (!pdev || !pll || !pdev->dev.of_node) {\n"
                "\t\tpr_err(\"Invalid DSI PHY node\\n\");\n"
                "\t\treturn -ENOTSUPP;\n"
                "\t}\n",
            ),
            (
                "\tif (in_trusted_vm) {\n"
                "\t\tDSI_PLL_INFO(pll_res,\n"
                "\t\t\t\"Bypassing PLL clock register for Trusted VM\\n\");\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tif (in_trusted_vm) {\n"
                "\t\tDSI_PLL_INFO(pll_res,\n"
                "\t\t\t\"Bypassing PLL clock register for Trusted VM\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 8. techpack/display/msm/dsi/dsi_pll_10nm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_pll_10nm.c",
        "/* COS17_R8_W1B_DSI_PLL_10NM_FIX */",
        "dsi_pll_10nm.c fix gdsc_base NULL deref, dec_frac/ssc div-by-zero, trim codes OOB + inverted is_valid check, and unchecked devm_regmap_init calls",
        [
            (
                "static int dsi_pll_10nm_get_gdsc_status(struct dsi_pll_resource *rsc)\n"
                "{\n"
                "\tu32 reg = 0;\n"
                "\tbool status;\n"
                "\n"
                "\treg = DSI_PLL_REG_R(rsc->gdsc_base, 0x0);\n",
                "static int dsi_pll_10nm_get_gdsc_status(struct dsi_pll_resource *rsc)\n"
                "{\n"
                "\tu32 reg = 0; /* COS17_R8_W1B_DSI_PLL_10NM_FIX */\n"
                "\tbool status;\n"
                "\n"
                "\tif (!rsc || !rsc->gdsc_base)\n"
                "\t\treturn 0;\n"
                "\n"
                "\treg = DSI_PLL_REG_R(rsc->gdsc_base, 0x0);\n",
            ),
            (
                "\tmultiplier = 1 << config->frac_bits;\n"
                "\tdec_multiple = div_u64(pll_freq * multiplier, divider);\n",
                "\tif (!divider)\n"
                "\t\treturn;\n"
                "\n"
                "\tmultiplier = 1 << config->frac_bits;\n"
                "\tif (!multiplier)\n"
                "\t\treturn;\n"
                "\tdec_multiple = div_u64(pll_freq * multiplier, divider);\n",
            ),
            (
                "\tssc_per = DIV_ROUND_CLOSEST(config->ref_freq, config->ssc_freq) / 2 - 1;\n"
                "\tssc_mod = (ssc_per + 1) % (config->ssc_adj_per + 1);\n"
                "\tssc_per -= ssc_mod;\n",
                "\tif (!config->ssc_freq || config->ssc_adj_per == U32_MAX)\n"
                "\t\treturn;\n"
                "\n"
                "\tssc_per = DIV_ROUND_CLOSEST(config->ref_freq, config->ssc_freq) / 2;\n"
                "\tif (!ssc_per)\n"
                "\t\treturn;\n"
                "\tssc_per -= 1;\n"
                "\tssc_mod = (ssc_per + 1) % (config->ssc_adj_per + 1);\n"
                "\tif (ssc_mod <= ssc_per)\n"
                "\t\tssc_per -= ssc_mod;\n",
            ),
            (
                "\tfor (i = 0; i < pll_res->dfps->vco_rate_cnt; i++) {\n"
                "\t\tstruct dfps_codes_info *codes_info =\n"
                "\t\t\t&pll_res->dfps->codes_dfps[i];\n"
                "\n"
                "\t\tpr_debug(\"valid=%d vco_rate=%d, code %d %d %d\\n\",\n"
                "\t\t\tcodes_info->is_valid, codes_info->clk_rate,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_1,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_2,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_3);\n"
                "\n"
                "\t\tif (vco_clk_rate != codes_info->clk_rate &&\n"
                "\t\t\t\tcodes_info->is_valid)\n"
                "\t\t\tcontinue;\n",
                "\tfor (i = 0; i < pll_res->dfps->vco_rate_cnt &&\n"
                "\t     i < DFPS_MAX_NUM_OF_FRAME_RATES; i++) {\n"
                "\t\tstruct dfps_codes_info *codes_info =\n"
                "\t\t\t&pll_res->dfps->codes_dfps[i];\n"
                "\n"
                "\t\tpr_debug(\"valid=%d vco_rate=%d, code %d %d %d\\n\",\n"
                "\t\t\tcodes_info->is_valid, codes_info->clk_rate,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_1,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_2,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_3);\n"
                "\n"
                "\t\tif (!codes_info->is_valid ||\n"
                "\t\t    vco_clk_rate != codes_info->clk_rate)\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "\tndx = pll_res->index;\n"
                "\n"
                "\tif (ndx >= DSI_PLL_MAX) {\n"
                "\t\tpr_err(\"pll index(%d) NOT supported\\n\", ndx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!pdev || !pll_res || pll_res->index >= DSI_PLL_MAX) {\n"
                "\t\tpr_err(\"pll index NOT supported\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tndx = pll_res->index;\n",
            ),
            (
                "\tif (ndx == 0) {\n"
                "\t\trmap_config->name = \"pll_out\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pll_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_pll_out_div.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pll_out_div.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"bitclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &bitclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_bitclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_bitclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_pclk_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"byteclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_byteclk_mux.clkr.regmap = rmap;\n",
                "\tif (ndx == 0) {\n"
                "\t\trmap_config->name = \"pll_out\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pll_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_pll_out_div.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pll_out_div.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"bitclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &bitclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_bitclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_bitclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_pclk_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"byteclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_byteclk_mux.clkr.regmap = rmap;\n",
            ),
            (
                "\t} else {\n"
                "\t\trmap_config->name = \"pll_out\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pll_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_pll_out_div.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pll_out_div.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"bitclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &bitclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_bitclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_bitclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_pclk_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"byteclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_byteclk_mux.clkr.regmap = rmap;\n",
                "\t} else {\n"
                "\t\trmap_config->name = \"pll_out\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pll_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_pll_out_div.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pll_out_div.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"bitclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &bitclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_bitclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_bitclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_pclk_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"byteclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_byteclk_mux.clkr.regmap = rmap;\n",
            ),
        ],
    )

    # =========================================================================
    # 9. techpack/display/msm/dsi/dsi_pll_5nm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_pll_5nm.c",
        "/* COS17_R8_W1B_DSI_PLL_5NM_FIX */",
        "dsi_pll_5nm.c fix gdsc_base/rsc NULL deref, dec_frac/ssc div-by-zero, trim codes OOB + inverted is_valid, wrong dsi1 shadow_cphy regmap, and unchecked devm_regmap_init",
        [
            (
                "static int dsi_pll_5nm_get_gdsc_status(struct dsi_pll_resource *rsc)\n"
                "{\n"
                "\tu32 reg = 0;\n"
                "\tbool status;\n"
                "\n"
                "\treg = DSI_PLL_REG_R(rsc->gdsc_base, 0x0);\n",
                "static int dsi_pll_5nm_get_gdsc_status(struct dsi_pll_resource *rsc)\n"
                "{\n"
                "\tu32 reg = 0; /* COS17_R8_W1B_DSI_PLL_5NM_FIX */\n"
                "\tbool status;\n"
                "\n"
                "\tif (!rsc || !rsc->gdsc_base)\n"
                "\t\treturn 0;\n"
                "\n"
                "\treg = DSI_PLL_REG_R(rsc->gdsc_base, 0x0);\n",
            ),
            (
                "\tmultiplier = 1 << config->frac_bits;\n"
                "\tdec_multiple = div_u64(pll_freq * multiplier, divider);\n",
                "\tif (!divider)\n"
                "\t\treturn;\n"
                "\n"
                "\tmultiplier = 1 << config->frac_bits;\n"
                "\tif (!multiplier)\n"
                "\t\treturn;\n"
                "\tdec_multiple = div_u64(pll_freq * multiplier, divider);\n",
            ),
            (
                "\tssc_per = DIV_ROUND_CLOSEST(config->ref_freq, config->ssc_freq) / 2 - 1;\n"
                "\tssc_mod = (ssc_per + 1) % (config->ssc_adj_per + 1);\n"
                "\tssc_per -= ssc_mod;\n",
                "\tif (!config->ssc_freq || config->ssc_adj_per == U32_MAX)\n"
                "\t\treturn;\n"
                "\n"
                "\tssc_per = DIV_ROUND_CLOSEST(config->ref_freq, config->ssc_freq) / 2;\n"
                "\tif (!ssc_per)\n"
                "\t\treturn;\n"
                "\tssc_per -= 1;\n"
                "\tssc_mod = (ssc_per + 1) % (config->ssc_adj_per + 1);\n"
                "\tif (ssc_mod <= ssc_per)\n"
                "\t\tssc_per -= ssc_mod;\n",
            ),
            (
                "\tfor (i = 0; i < pll_res->dfps->vco_rate_cnt; i++) {\n"
                "\t\tstruct dfps_codes_info *codes_info =\n"
                "\t\t\t&pll_res->dfps->codes_dfps[i];\n"
                "\n"
                "\t\tpr_debug(\"valid=%d vco_rate=%d, code %d %d %d\\n\",\n"
                "\t\t\tcodes_info->is_valid, codes_info->clk_rate,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_1,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_2,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_3);\n"
                "\n"
                "\t\tif (vco_clk_rate != codes_info->clk_rate &&\n"
                "\t\t\t\tcodes_info->is_valid)\n"
                "\t\t\tcontinue;\n",
                "\tfor (i = 0; i < pll_res->dfps->vco_rate_cnt &&\n"
                "\t     i < DFPS_MAX_NUM_OF_FRAME_RATES; i++) {\n"
                "\t\tstruct dfps_codes_info *codes_info =\n"
                "\t\t\t&pll_res->dfps->codes_dfps[i];\n"
                "\n"
                "\t\tpr_debug(\"valid=%d vco_rate=%d, code %d %d %d\\n\",\n"
                "\t\t\tcodes_info->is_valid, codes_info->clk_rate,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_1,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_2,\n"
                "\t\t\tcodes_info->pll_codes.pll_codes_3);\n"
                "\n"
                "\t\tif (!codes_info->is_valid ||\n"
                "\t\t    vco_clk_rate != codes_info->clk_rate)\n"
                "\t\t\tcontinue;\n",
            ),
            (
                "static int dsi_pll_enable(struct dsi_pll_vco_clk *vco)\n"
                "{\n"
                "\tint rc;\n"
                "\tstruct dsi_pll_resource *rsc = vco->priv;\n"
                "\tstruct dsi_pll_5nm *pll = rsc->priv;\n",
                "static int dsi_pll_enable(struct dsi_pll_vco_clk *vco)\n"
                "{\n"
                "\tint rc;\n"
                "\tstruct dsi_pll_resource *rsc;\n"
                "\tstruct dsi_pll_5nm *pll;\n"
                "\n"
                "\tif (!vco || !vco->priv)\n"
                "\t\treturn -EINVAL;\n"
                "\trsc = vco->priv;\n"
                "\tpll = rsc->priv;\n"
                "\tif (!pll)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tndx = pll_res->index;\n"
                "\n"
                "\tif (ndx >= DSI_PLL_MAX) {\n"
                "\t\tpr_err(\"pll index(%d) NOT supported\\n\", ndx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (pll_res->index >= DSI_PLL_MAX) {\n"
                "\t\tpr_err(\"pll index(%u) NOT supported\\n\", pll_res->index);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tndx = pll_res->index;\n",
            ),
            (
                "\tif (ndx == 0) {\n"
                "\t\trmap_config->name = \"pll_out\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pll_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_pll_out_div.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pll_out_div.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"bitclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &bitclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_bitclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_bitclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_cphy_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_cphy_pclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_pclk_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"cphy_pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev,\n"
                "\t\t\t\t&cphy_pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_cphy_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_cphy_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"byteclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi0pll_byteclk_mux.clkr.regmap = rmap;\n",
                "\tif (ndx == 0) {\n"
                "\t\trmap_config->name = \"pll_out\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pll_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_pll_out_div.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pll_out_div.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"bitclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &bitclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_bitclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_bitclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_cphy_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_cphy_pclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_pclk_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"cphy_pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev,\n"
                "\t\t\t\t&cphy_pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_cphy_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi0pll_shadow_cphy_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"byteclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi0pll_byteclk_mux.clkr.regmap = rmap;\n",
            ),
            (
                "\t} else {\n"
                "\t\trmap_config->name = \"pll_out\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pll_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_pll_out_div.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pll_out_div.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"bitclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &bitclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_bitclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_bitclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_cphy_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_cphy_pclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_pclk_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_cphy_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"cphy_pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev,\n"
                "\t\t\t\t&cphy_pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_cphy_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"byteclk_mut\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tdsi1pll_byteclk_mux.clkr.regmap = rmap;\n",
                "\t} else {\n"
                "\t\trmap_config->name = \"pll_out\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pll_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_pll_out_div.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pll_out_div.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"bitclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &bitclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_bitclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_bitclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_cphy_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pclk_src.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_cphy_pclk_src.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_pclk_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"cphy_pclk_src_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev,\n"
                "\t\t\t\t&cphy_pclk_src_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_cphy_pclk_src_mux.clkr.regmap = rmap;\n"
                "\t\tdsi1pll_shadow_cphy_pclk_src_mux.clkr.regmap = rmap;\n"
                "\n"
                "\t\trmap_config->name = \"byteclk_mux\";\n"
                "\t\trmap = devm_regmap_init(&pdev->dev, &dsi_mux_regmap_bus,\n"
                "\t\t\t\tpll_res, rmap_config);\n"
                "\t\tif (IS_ERR(rmap)) {\n"
                "\t\t\trc = PTR_ERR(rmap);\n"
                "\t\t\tgoto clk_register_fail;\n"
                "\t\t}\n"
                "\t\tdsi1pll_byteclk_mux.clkr.regmap = rmap;\n",
            ),
        ],
    )

    # =========================================================================
    # 10. techpack/display/msm/dsi/dsi_phy.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_phy.c",
        "/* COS17_R8_W1B_DSI_PHY_FIX */",
        "dsi_phy.c fix dyn_pll_base ERR_PTR, probe pdev/mutex init order + timing_ops leak, remove deref-before-NULL, dsi_phy_get ERR_PTR unlock panic, ULPS config NULL, timing commit on error, and logical_to_phy_lane off-by-one OOB",
        [
            (
                "\tptr = msm_ioremap(pdev, \"dyn_refresh_base\", phy->name);\n"
                "\tphy->hw.dyn_pll_base = ptr;\n",
                "\tptr = msm_ioremap(pdev, \"dyn_refresh_base\", phy->name); /* COS17_R8_W1B_DSI_PHY_FIX */\n"
                "\tphy->hw.dyn_pll_base = IS_ERR(ptr) ? NULL : ptr;\n",
            ),
            (
                "\tdsi_phy->ver_info = ver_info;\n"
                "\n"
                "\trc = dsi_phy_regmap_init(pdev, dsi_phy);\n",
                "\tdsi_phy->ver_info = ver_info;\n"
                "\tdsi_phy->pdev = pdev;\n"
                "\tmutex_init(&dsi_phy->phy_lock);\n"
                "\n"
                "\trc = dsi_phy_regmap_init(pdev, dsi_phy);\n",
            ),
            (
                "\tmutex_init(&dsi_phy->phy_lock);\n"
                "\t/** TODO: initialize debugfs */\n"
                "\tdsi_phy->pdev = pdev;\n"
                "\tplatform_set_drvdata(pdev, dsi_phy);\n"
                "\tDSI_PHY_INFO(dsi_phy, \"Probe successful\\n\");\n"
                "\treturn 0;\n"
                "\n"
                "fail_settings:\n"
                "\t(void)dsi_phy_settings_deinit(dsi_phy);\n"
                "fail_supplies:\n"
                "\t(void)dsi_phy_supplies_deinit(dsi_phy);\n",
                "\t/** TODO: initialize debugfs */\n"
                "\tplatform_set_drvdata(pdev, dsi_phy);\n"
                "\tDSI_PHY_INFO(dsi_phy, \"Probe successful\\n\");\n"
                "\treturn 0;\n"
                "\n"
                "fail_settings:\n"
                "\t(void)dsi_phy_settings_deinit(dsi_phy);\n"
                "fail_supplies:\n"
                "\tkfree(dsi_phy->hw.ops.timing_ops);\n"
                "\tdsi_phy->hw.ops.timing_ops = NULL;\n"
                "\t(void)dsi_phy_supplies_deinit(dsi_phy);\n",
            ),
            (
                "static int dsi_phy_driver_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct msm_dsi_phy *phy = platform_get_drvdata(pdev);\n"
                "\tstruct list_head *pos, *tmp;\n"
                "\n"
                "\tif (!pdev || !phy) {\n"
                "\t\tDSI_PHY_ERR(phy, \"Invalid device\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "static int dsi_phy_driver_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct msm_dsi_phy *phy;\n"
                "\tstruct list_head *pos, *tmp;\n"
                "\n"
                "\tif (!pdev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tphy = platform_get_drvdata(pdev);\n"
                "\tif (!phy) {\n"
                "\t\tDSI_PHY_ERR(phy, \"Invalid device\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\trc = dsi_phy_regmap_deinit(phy);\n"
                "\tif (rc)\n"
                "\t\tDSI_PHY_ERR(phy, \"failed to deinitialize regmap, rc=%d\\n\", rc);\n"
                "\tmutex_unlock(&phy->phy_lock);\n",
                "\trc = dsi_phy_regmap_deinit(phy);\n"
                "\tif (rc)\n"
                "\t\tDSI_PHY_ERR(phy, \"failed to deinitialize regmap, rc=%d\\n\", rc);\n"
                "\tkfree(phy->hw.ops.timing_ops);\n"
                "\tphy->hw.ops.timing_ops = NULL;\n"
                "\tmutex_unlock(&phy->phy_lock);\n",
            ),
            (
                "\tmutex_lock(&phy->phy_lock);\n"
                "\tif (phy->refcount > 0) {\n"
                "\t\tDSI_PHY_ERR(phy, \"Device under use\\n\");\n"
                "\t\tphy = ERR_PTR(-EINVAL);\n"
                "\t} else {\n"
                "\t\tphy->refcount++;\n"
                "\t}\n"
                "\tmutex_unlock(&phy->phy_lock);\n"
                "\treturn phy;\n",
                "\tmutex_lock(&phy->phy_lock);\n"
                "\tif (phy->refcount > 0) {\n"
                "\t\tDSI_PHY_ERR(phy, \"Device under use\\n\");\n"
                "\t\tmutex_unlock(&phy->phy_lock);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n"
                "\tphy->refcount++;\n"
                "\tmutex_unlock(&phy->phy_lock);\n"
                "\treturn phy;\n",
            ),
            (
                "void dsi_phy_put(struct msm_dsi_phy *dsi_phy)\n"
                "{\n"
                "\tmutex_lock(&dsi_phy->phy_lock);\n",
                "void dsi_phy_put(struct msm_dsi_phy *dsi_phy)\n"
                "{\n"
                "\tif (!dsi_phy)\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&dsi_phy->phy_lock);\n",
            ),
            (
                "int dsi_phy_set_ulps(struct msm_dsi_phy *phy, struct dsi_host_config *config,\n"
                "\t\tbool enable, bool clamp_enabled)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!phy) {\n"
                "\t\tDSI_PHY_ERR(phy, \"Invalid params\\n\");\n"
                "\t\treturn DSI_PHY_ULPS_ERROR;\n"
                "\t}\n",
                "int dsi_phy_set_ulps(struct msm_dsi_phy *phy, struct dsi_host_config *config,\n"
                "\t\tbool enable, bool clamp_enabled)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!phy || !config) {\n"
                "\t\tDSI_PHY_ERR(phy, \"Invalid params\\n\");\n"
                "\t\treturn DSI_PHY_ULPS_ERROR;\n"
                "\t}\n",
            ),
            (
                "\tif (phy->hw.ops.commit_phy_timing && commit)\n"
                "\t\tphy->hw.ops.commit_phy_timing(&phy->hw, &phy->cfg.timing);\n",
                "\tif (!rc && phy->hw.ops.commit_phy_timing && commit)\n"
                "\t\tphy->hw.ops.commit_phy_timing(&phy->hw, &phy->cfg.timing);\n",
            ),
            (
                "int dsi_phy_conv_phy_to_logical_lane(\n"
                "\tstruct dsi_lane_map *lane_map, enum dsi_phy_data_lanes phy_lane)\n"
                "{\n"
                "\tint i = 0;\n"
                "\n"
                "\tif (phy_lane > DSI_PHYSICAL_LANE_3)\n"
                "\t\treturn -EINVAL;\n",
                "int dsi_phy_conv_phy_to_logical_lane(\n"
                "\tstruct dsi_lane_map *lane_map, enum dsi_phy_data_lanes phy_lane)\n"
                "{\n"
                "\tint i = 0;\n"
                "\n"
                "\tif (!lane_map || phy_lane > DSI_PHYSICAL_LANE_3)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "int dsi_phy_conv_logical_to_phy_lane(\n"
                "\tstruct dsi_lane_map *lane_map, enum dsi_logical_lane lane)\n"
                "{\n"
                "\tint i = 0;\n"
                "\n"
                "\tif (lane > (DSI_LANE_MAX - 1))\n"
                "\t\treturn -EINVAL;\n",
                "int dsi_phy_conv_logical_to_phy_lane(\n"
                "\tstruct dsi_lane_map *lane_map, enum dsi_logical_lane lane)\n"
                "{\n"
                "\tint i = 0;\n"
                "\n"
                "\tif (!lane_map || lane >= (DSI_LANE_MAX - 1))\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 11. techpack/display/msm/dsi/dsi_phy_hw_v2_0.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_phy_hw_v2_0.c",
        "/* COS17_R8_W1B_DSI_PHY_HW_V2_0_FIX */",
        "dsi_phy_hw_v2_0.c guard dyn_pll_base NULL in dynamic refresh helpers",
        [
            (
                "void dsi_phy_hw_v2_0_dyn_refresh_config(struct dsi_phy_hw *phy,\n"
                "\t\tstruct dsi_phy_cfg *cfg, bool is_master)\n"
                "{\n"
                "\tu32 glbl_tst_cntrl;\n"
                "\n"
                "\tif (is_master) {\n",
                "void dsi_phy_hw_v2_0_dyn_refresh_config(struct dsi_phy_hw *phy,\n"
                "\t\tstruct dsi_phy_cfg *cfg, bool is_master)\n"
                "{\n"
                "\tu32 glbl_tst_cntrl; /* COS17_R8_W1B_DSI_PHY_HW_V2_0_FIX */\n"
                "\n"
                "\tif (!phy || !cfg || !phy->dyn_pll_base)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (is_master) {\n",
            ),
            (
                "void dsi_phy_hw_v2_0_dyn_refresh_pipe_delay(struct dsi_phy_hw *phy,\n"
                "\t\t\tstruct dsi_dyn_clk_delay *delay)\n"
                "{\n"
                "\tif (!delay)\n"
                "\t\treturn;\n",
                "void dsi_phy_hw_v2_0_dyn_refresh_pipe_delay(struct dsi_phy_hw *phy,\n"
                "\t\t\tstruct dsi_dyn_clk_delay *delay)\n"
                "{\n"
                "\tif (!phy || !phy->dyn_pll_base || !delay)\n"
                "\t\treturn;\n",
            ),
            (
                "void dsi_phy_hw_v2_0_dyn_refresh_helper(struct dsi_phy_hw *phy, u32 offset)\n"
                "{\n"
                "\tu32 reg;\n"
                "\n"
                "\t/*\n"
                "\t * if no offset is mentioned then this means we want to clear\n",
                "void dsi_phy_hw_v2_0_dyn_refresh_helper(struct dsi_phy_hw *phy, u32 offset)\n"
                "{\n"
                "\tu32 reg;\n"
                "\n"
                "\tif (!phy || !phy->dyn_pll_base)\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n"
                "\t * if no offset is mentioned then this means we want to clear\n",
            ),
        ],
    )

    # =========================================================================
    # 12. techpack/display/msm/dsi/dsi_phy_hw_v3_0.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_phy_hw_v3_0.c",
        "/* COS17_R8_W1B_DSI_PHY_HW_V3_0_FIX */",
        "dsi_phy_hw_v3_0.c bounds-check phy_lane_0 in config_lpcdrx and guard dyn_pll_base NULL",
        [
            (
                "\tint phy_lane_0 = dsi_phy_conv_logical_to_phy_lane(&cfg->lane_map,\n"
                "\t\t\tDSI_LOGICAL_LANE_0);\n"
                "\t/*\n"
                "\t * LPRX and CDRX need to enabled only for physical data lane\n"
                "\t * corresponding to the logical data lane 0\n"
                "\t */\n"
                "\n"
                "\tif (enable)\n",
                "\tint phy_lane_0 = dsi_phy_conv_logical_to_phy_lane(&cfg->lane_map,\n"
                "\t\t\tDSI_LOGICAL_LANE_0); /* COS17_R8_W1B_DSI_PHY_HW_V3_0_FIX */\n"
                "\t/*\n"
                "\t * LPRX and CDRX need to enabled only for physical data lane\n"
                "\t * corresponding to the logical data lane 0\n"
                "\t */\n"
                "\tif (phy_lane_0 < 0 || phy_lane_0 >= DSI_LANE_MAX)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (enable)\n",
            ),
            (
                "void dsi_phy_hw_v3_0_dyn_refresh_config(struct dsi_phy_hw *phy,\n"
                "\t\t\t\t\tstruct dsi_phy_cfg *cfg, bool is_master)\n"
                "{\n"
                "\tu32 reg;\n"
                "\n"
                "\tif (is_master) {\n",
                "void dsi_phy_hw_v3_0_dyn_refresh_config(struct dsi_phy_hw *phy,\n"
                "\t\t\t\t\tstruct dsi_phy_cfg *cfg, bool is_master)\n"
                "{\n"
                "\tu32 reg;\n"
                "\n"
                "\tif (!phy || !cfg || !phy->dyn_pll_base)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (is_master) {\n",
            ),
            (
                "void dsi_phy_hw_v3_0_dyn_refresh_pipe_delay(struct dsi_phy_hw *phy,\n"
                "\t\t\t\t\t    struct dsi_dyn_clk_delay *delay)\n"
                "{\n"
                "\tif (!delay)\n"
                "\t\treturn;\n",
                "void dsi_phy_hw_v3_0_dyn_refresh_pipe_delay(struct dsi_phy_hw *phy,\n"
                "\t\t\t\t\t    struct dsi_dyn_clk_delay *delay)\n"
                "{\n"
                "\tif (!phy || !phy->dyn_pll_base || !delay)\n"
                "\t\treturn;\n",
            ),
            (
                "void dsi_phy_hw_v3_0_dyn_refresh_helper(struct dsi_phy_hw *phy, u32 offset)\n"
                "{\n"
                "\tu32 reg;\n"
                "\n"
                "\t/*\n"
                "\t * if no offset is mentioned then this means we want to clear\n",
                "void dsi_phy_hw_v3_0_dyn_refresh_helper(struct dsi_phy_hw *phy, u32 offset)\n"
                "{\n"
                "\tu32 reg;\n"
                "\n"
                "\tif (!phy || !phy->dyn_pll_base)\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n"
                "\t * if no offset is mentioned then this means we want to clear\n",
            ),
        ],
    )

    # =========================================================================
    # 13. techpack/display/msm/dsi/dsi_phy_hw_v4_0.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_phy_hw_v4_0.c",
        "/* COS17_R8_W1B_DSI_PHY_HW_V4_0_FIX */",
        "dsi_phy_hw_v4_0.c bounds-check phy_lane_0 in config_lpcdrx and guard dyn_pll_base NULL",
        [
            (
                "\tint phy_lane_0 = dsi_phy_conv_logical_to_phy_lane(&cfg->lane_map,\n"
                "\t\t\tDSI_LOGICAL_LANE_0);\n"
                "\t/*\n"
                "\t * LPRX and CDRX need to enabled only for physical data lane\n"
                "\t * corresponding to the logical data lane 0\n"
                "\t */\n"
                "\n"
                "\tif (enable)\n",
                "\tint phy_lane_0 = dsi_phy_conv_logical_to_phy_lane(&cfg->lane_map,\n"
                "\t\t\tDSI_LOGICAL_LANE_0); /* COS17_R8_W1B_DSI_PHY_HW_V4_0_FIX */\n"
                "\t/*\n"
                "\t * LPRX and CDRX need to enabled only for physical data lane\n"
                "\t * corresponding to the logical data lane 0\n"
                "\t */\n"
                "\tif (phy_lane_0 < 0 || phy_lane_0 >= DSI_LANE_MAX)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (enable)\n",
            ),
            (
                "void dsi_phy_hw_v4_0_dyn_refresh_config(struct dsi_phy_hw *phy,\n"
                "\t\t\t\t\tstruct dsi_phy_cfg *cfg, bool is_master)\n"
                "{\n"
                "\tu32 reg;\n"
                "\tbool is_cphy = (cfg->phy_type == DSI_PHY_TYPE_CPHY) ?\n"
                "\t\t\ttrue : false;\n",
                "void dsi_phy_hw_v4_0_dyn_refresh_config(struct dsi_phy_hw *phy,\n"
                "\t\t\t\t\tstruct dsi_phy_cfg *cfg, bool is_master)\n"
                "{\n"
                "\tu32 reg;\n"
                "\tbool is_cphy;\n"
                "\n"
                "\tif (!phy || !cfg || !phy->dyn_pll_base)\n"
                "\t\treturn;\n"
                "\tis_cphy = (cfg->phy_type == DSI_PHY_TYPE_CPHY);\n",
            ),
            (
                "void dsi_phy_hw_v4_0_dyn_refresh_pipe_delay(struct dsi_phy_hw *phy,\n"
                "\t\t\t\t\t    struct dsi_dyn_clk_delay *delay)\n"
                "{\n"
                "\tif (!delay)\n"
                "\t\treturn;\n",
                "void dsi_phy_hw_v4_0_dyn_refresh_pipe_delay(struct dsi_phy_hw *phy,\n"
                "\t\t\t\t\t    struct dsi_dyn_clk_delay *delay)\n"
                "{\n"
                "\tif (!phy || !phy->dyn_pll_base || !delay)\n"
                "\t\treturn;\n",
            ),
            (
                "void dsi_phy_hw_v4_0_dyn_refresh_trigger_sel(struct dsi_phy_hw *phy,\n"
                "\t\tbool is_master)\n"
                "{\n"
                "\tu32 reg;\n"
                "\n"
                "\t/*\n",
                "void dsi_phy_hw_v4_0_dyn_refresh_trigger_sel(struct dsi_phy_hw *phy,\n"
                "\t\tbool is_master)\n"
                "{\n"
                "\tu32 reg;\n"
                "\n"
                "\tif (!phy || !phy->dyn_pll_base)\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n",
            ),
            (
                "void dsi_phy_hw_v4_0_dyn_refresh_helper(struct dsi_phy_hw *phy, u32 offset)\n"
                "{\n"
                "\tu32 reg;\n"
                "\n"
                "\t/*\n"
                "\t * if no offset is mentioned then this means we want to clear\n",
                "void dsi_phy_hw_v4_0_dyn_refresh_helper(struct dsi_phy_hw *phy, u32 offset)\n"
                "{\n"
                "\tu32 reg;\n"
                "\n"
                "\tif (!phy || !phy->dyn_pll_base)\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n"
                "\t * if no offset is mentioned then this means we want to clear\n",
            ),
        ],
    )

    # =========================================================================
    # 14. techpack/display/msm/dsi/dsi_clk_manager.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_clk_manager.c",
        "/* COS17_R8_W1B_DSI_CLK_MANAGER_FIX */",
        "dsi_clk_manager.c fix client/index OOB/NULL checks, clk_prepare_enable leak, double clk_unprepare, HS unprepare mismatch, link_clk_enable rollback, pre_clkon_cb NULL check, and EARLY_GATE bitwise AND typo",
        [
            (
                "int dsi_clk_set_pixel_clk_rate(void *client, u64 pixel_clk, u32 index)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_clk_client_info *c = client;\n"
                "\tstruct dsi_clk_mngr *mngr;\n"
                "\n"
                "\tmngr = c->mngr;\n",
                "int dsi_clk_set_pixel_clk_rate(void *client, u64 pixel_clk, u32 index)\n"
                "{\n"
                "\tint rc = 0; /* COS17_R8_W1B_DSI_CLK_MANAGER_FIX */\n"
                "\tstruct dsi_clk_client_info *c = client;\n"
                "\tstruct dsi_clk_mngr *mngr;\n"
                "\n"
                "\tif (!c || !c->mngr || index >= MAX_DSI_CTRL)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmngr = c->mngr;\n",
            ),
            (
                "int dsi_clk_set_byte_clk_rate(void *client, u64 byte_clk,\n"
                "\t\t\t\t\tu64 byte_intf_clk, u32 index)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_clk_client_info *c = client;\n"
                "\tstruct dsi_clk_mngr *mngr;\n"
                "\n"
                "\tmngr = c->mngr;\n"
                "\trc = clk_set_rate(mngr->link_clks[index].hs_clks.byte_clk, byte_clk);\n"
                "\tif (rc)\n"
                "\t\tDSI_ERR(\"failed to set clk rate for byte clk, rc=%d\\n\", rc);\n"
                "\telse\n"
                "\t\tmngr->link_clks[index].freq.byte_clk_rate = byte_clk;\n"
                "\n"
                "\tif (mngr->link_clks[index].hs_clks.byte_intf_clk) {\n",
                "int dsi_clk_set_byte_clk_rate(void *client, u64 byte_clk,\n"
                "\t\t\t\t\tu64 byte_intf_clk, u32 index)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_clk_client_info *c = client;\n"
                "\tstruct dsi_clk_mngr *mngr;\n"
                "\n"
                "\tif (!c || !c->mngr || index >= MAX_DSI_CTRL)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmngr = c->mngr;\n"
                "\trc = clk_set_rate(mngr->link_clks[index].hs_clks.byte_clk, byte_clk);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to set clk rate for byte clk, rc=%d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tmngr->link_clks[index].freq.byte_clk_rate = byte_clk;\n"
                "\n"
                "\tif (mngr->link_clks[index].hs_clks.byte_intf_clk) {\n",
            ),
            (
                "int dsi_clk_update_parent(struct dsi_clk_link_set *parent,\n"
                "\t\t\t  struct dsi_clk_link_set *child)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!parent->byte_clk || !parent->pixel_clk) {\n"
                "\t\tDSI_ERR(\"Invalid parent\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!child->byte_clk || !child->pixel_clk) {\n",
                "int dsi_clk_update_parent(struct dsi_clk_link_set *parent,\n"
                "\t\t\t  struct dsi_clk_link_set *child)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!parent || !parent->byte_clk || !parent->pixel_clk) {\n"
                "\t\tDSI_ERR(\"Invalid parent\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!child || !child->byte_clk || !child->pixel_clk) {\n",
            ),
            (
                "int dsi_clk_prepare_enable(struct dsi_clk_link_set *clk)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\trc = clk_prepare_enable(clk->byte_clk);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to enable byte src clk %d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = clk_prepare_enable(clk->pixel_clk);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to enable pixel src clk %d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "int dsi_clk_prepare_enable(struct dsi_clk_link_set *clk)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (!clk)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = clk_prepare_enable(clk->byte_clk);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to enable byte src clk %d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = clk_prepare_enable(clk->pixel_clk);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to enable pixel src clk %d\\n\", rc);\n"
                "\t\tclk_disable_unprepare(clk->byte_clk);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\tif (index >= MAX_DSI_CTRL) {\n"
                "\t\tDSI_ERR(\"Invalid DSI ctrl index\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tl_clks = container_of(link_hs_clks, struct dsi_link_clks, hs_clks);\n",
                "\tif (index < 0 || index >= MAX_DSI_CTRL) {\n"
                "\t\tDSI_ERR(\"Invalid DSI ctrl index\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tl_clks = container_of(link_hs_clks, struct dsi_link_clks, hs_clks);\n",
            ),
            (
                "static int dsi_link_hs_clk_start(struct dsi_link_hs_clk_info *link_hs_clks,\n"
                "\tenum dsi_link_clk_op_type op_type, int index)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (index >= MAX_DSI_CTRL) {\n",
                "static int dsi_link_hs_clk_start(struct dsi_link_hs_clk_info *link_hs_clks,\n"
                "\tenum dsi_link_clk_op_type op_type, int index)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (index < 0 || index >= MAX_DSI_CTRL) {\n",
            ),
            (
                "error_unprepare:\n"
                "\tdsi_link_hs_clk_unprepare(link_hs_clks);\n"
                "error:\n",
                "error_unprepare:\n"
                "\tif (op_type & DSI_LINK_CLK_PREPARE)\n"
                "\t\tdsi_link_hs_clk_unprepare(link_hs_clks);\n"
                "error:\n",
            ),
            (
                "\tif (index >= MAX_DSI_CTRL) {\n"
                "\t\tDSI_ERR(\"Invalid DSI ctrl index\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tl_clks = container_of(link_lp_clks, struct dsi_link_clks, lp_clks);\n",
                "\tif (index < 0 || index >= MAX_DSI_CTRL) {\n"
                "\t\tDSI_ERR(\"Invalid DSI ctrl index\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tl_clks = container_of(link_lp_clks, struct dsi_link_clks, lp_clks);\n",
            ),
            (
                "\trc = clk_prepare_enable(link_lp_clks->esc_clk);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"Failed to enable dsi esc clk\\n\");\n"
                "\t\tclk_unprepare(l_clks->lp_clks.esc_clk);\n"
                "\t}\n",
                "\trc = clk_prepare_enable(link_lp_clks->esc_clk);\n"
                "\tif (rc)\n"
                "\t\tDSI_ERR(\"Failed to enable dsi esc clk\\n\");\n",
            ),
            (
                "\tif (l_type & DSI_LINK_HS_CLK) {\n"
                "\t\trc = dsi_link_hs_clk_start(&m_clks->hs_clks,\n"
                "\t\t\tDSI_LINK_CLK_START, master_ndx);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"failed to turn on master hs link clocks, rc=%d\\n\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (l_type & DSI_LINK_HS_CLK) {\n"
                "\t\trc = dsi_link_hs_clk_start(&m_clks->hs_clks,\n"
                "\t\t\tDSI_LINK_CLK_START, master_ndx);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"failed to turn on master hs link clocks, rc=%d\\n\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\tif (l_type & DSI_LINK_LP_CLK)\n"
                "\t\t\t\t(void)dsi_link_lp_clk_stop(&m_clks->lp_clks);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "error_disable_master:\n"
                "\tif (l_type == DSI_LINK_LP_CLK)\n"
                "\t\t(void)dsi_link_lp_clk_stop(&m_clks->lp_clks);\n"
                "\telse if (l_type == DSI_LINK_HS_CLK)\n"
                "\t\t(void)dsi_link_hs_clk_stop(&m_clks->hs_clks);\n",
                "error_disable_master:\n"
                "\tif (l_type & DSI_LINK_LP_CLK)\n"
                "\t\t(void)dsi_link_lp_clk_stop(&m_clks->lp_clks);\n"
                "\tif (l_type & DSI_LINK_HS_CLK)\n"
                "\t\t(void)dsi_link_hs_clk_stop(&m_clks->hs_clks);\n",
            ),
            (
                "\tif (mngr->core_clk_state == DSI_CLK_OFF) {\n"
                "\t\trc = mngr->pre_clkon_cb(mngr->priv_data,\n"
                "\t\t\t\t\tDSI_CORE_CLK,\n"
                "\t\t\t\t\tDSI_LINK_NONE,\n"
                "\t\t\t\t\tDSI_CLK_ON);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"failed to turn on MDP FS rc= %d\\n\", rc);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (mngr->core_clk_state == DSI_CLK_OFF && mngr->pre_clkon_cb) {\n"
                "\t\trc = mngr->pre_clkon_cb(mngr->priv_data,\n"
                "\t\t\t\t\tDSI_CORE_CLK,\n"
                "\t\t\t\t\tDSI_LINK_NONE,\n"
                "\t\t\t\t\tDSI_CLK_ON);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"failed to turn on MDP FS rc= %d\\n\", rc);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\t\t\trc = dsi_display_link_clk_enable(l_clks,\n"
                "\t\t\t\t\t(DSI_LINK_LP_CLK & DSI_LINK_HS_CLK),\n"
                "\t\t\t\t\tmngr->dsi_ctrl_count, mngr->master_ndx);\n"
                "\t\t\t\tif (rc) {\n"
                "\t\t\t\t\tDSI_ERR(\"LP Link clks did not start\\n\");\n"
                "\t\t\t\t\tgoto error;\n"
                "\t\t\t\t}\n",
                "\t\t\t\trc = dsi_display_link_clk_enable(l_clks,\n"
                "\t\t\t\t\t(DSI_LINK_LP_CLK | DSI_LINK_HS_CLK),\n"
                "\t\t\t\t\tmngr->dsi_ctrl_count, mngr->master_ndx);\n"
                "\t\t\t\tif (rc) {\n"
                "\t\t\t\t\tDSI_ERR(\"LP Link clks did not start\\n\");\n"
                "\t\t\t\t\tdsi_display_core_clk_disable(\n"
                "\t\t\t\t\t\tmngr->core_clks,\n"
                "\t\t\t\t\t\tmngr->dsi_ctrl_count,\n"
                "\t\t\t\t\t\tmngr->master_ndx);\n"
                "\t\t\t\t\tgoto error;\n"
                "\t\t\t\t}\n",
            ),
            (
                "\tif (!mngr) {\n"
                "\t\tDSI_ERR(\"bad params\\n\");\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
                "\tif (!mngr || !client) {\n"
                "\t\tDSI_ERR(\"bad params\\n\");\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
            ),
            (
                "\tif (!client) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmngr = c->mngr;\n",
                "\tif (!client || !c->mngr) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmngr = c->mngr;\n",
            ),
            (
                "\tif (mngr->dsi_ctrl_count > MAX_DSI_CTRL) {\n"
                "\t\tkfree(mngr);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
                "\tif (!mngr->dsi_ctrl_count || mngr->dsi_ctrl_count > MAX_DSI_CTRL ||\n"
                "\t    mngr->master_ndx >= mngr->dsi_ctrl_count) {\n"
                "\t\tkfree(mngr);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
            ),
            (
                "\tmemcpy(mngr->name, info->name, MAX_STRING_LEN);\n",
                "\tstrscpy(mngr->name, info->name, MAX_STRING_LEN);\n",
            ),
        ],
    )

    # =========================================================================
    # 15. techpack/display/msm/dsi/dsi_display_test.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_display_test.c",
        "/* COS17_R8_W1B_DSI_DISPLAY_TEST_FIX */",
        "dsi_display_test.c fix uninitialized modes / display-owned modes UAF kfree, count==0 OOB, missing unprepare, and test struct leak",
        [
            (
                "\tstruct dsi_display_mode *modes;\n"
                "\tu32 count = 0;\n"
                "\tint rc = 0;\n"
                "\n"
                "\ttest = container_of(work, struct dsi_display_test, test_work);\n"
                "\n"
                "\tdisplay = test->display;\n"
                "\trc = dsi_display_get_mode_count(display, &count);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to get modes count, rc=%d\\n\", rc);\n"
                "\t\tgoto test_fail;\n"
                "\t}\n"
                "\n"
                "\trc = dsi_display_get_modes(display, &modes);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to get modes, rc=%d\\n\", rc);\n"
                "\t\tgoto test_fail_free_modes;\n"
                "\t}\n"
                "\n"
                "\tdsi_display_test_dump_modes(modes, count);\n"
                "\n"
                "\trc = dsi_display_set_mode(display, &modes[0], 0x0);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to set mode, rc=%d\\n\", rc);\n"
                "\t\tgoto test_fail_free_modes;\n"
                "\t}\n"
                "\n"
                "\trc = dsi_display_prepare(display);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to prepare display, rc=%d\\n\", rc);\n"
                "\t\tgoto test_fail_free_modes;\n"
                "\t}\n"
                "\n"
                "\trc = dsi_display_enable(display);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to enable display, rc=%d\\n\", rc);\n"
                "\t\tgoto test_fail_unprep_disp;\n"
                "\t}\n"
                "\treturn;\n"
                "\n"
                "test_fail_unprep_disp:\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to unprep display, rc=%d\\n\", rc);\n"
                "\t\tgoto test_fail_free_modes;\n"
                "\t}\n"
                "\n"
                "test_fail_free_modes:\n"
                "\tkfree(modes);\n"
                "test_fail:\n"
                "\treturn;\n",
                "\tstruct dsi_display_mode *modes = NULL; /* COS17_R8_W1B_DSI_DISPLAY_TEST_FIX */\n"
                "\tu32 count = 0;\n"
                "\tint rc = 0;\n"
                "\n"
                "\ttest = container_of(work, struct dsi_display_test, test_work);\n"
                "\n"
                "\tdisplay = test->display;\n"
                "\trc = dsi_display_get_mode_count(display, &count);\n"
                "\tif (rc || !count) {\n"
                "\t\tDSI_ERR(\"failed to get modes count, rc=%d count=%u\\n\", rc, count);\n"
                "\t\tgoto test_fail;\n"
                "\t}\n"
                "\n"
                "\trc = dsi_display_get_modes(display, &modes);\n"
                "\tif (rc || !modes) {\n"
                "\t\tDSI_ERR(\"failed to get modes, rc=%d\\n\", rc);\n"
                "\t\tgoto test_fail;\n"
                "\t}\n"
                "\n"
                "\tdsi_display_test_dump_modes(modes, count);\n"
                "\n"
                "\trc = dsi_display_set_mode(display, &modes[0], 0x0);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to set mode, rc=%d\\n\", rc);\n"
                "\t\tgoto test_fail;\n"
                "\t}\n"
                "\n"
                "\trc = dsi_display_prepare(display);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to prepare display, rc=%d\\n\", rc);\n"
                "\t\tgoto test_fail;\n"
                "\t}\n"
                "\n"
                "\trc = dsi_display_enable(display);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to enable display, rc=%d\\n\", rc);\n"
                "\t\tgoto test_fail_unprep_disp;\n"
                "\t}\n"
                "\treturn;\n"
                "\n"
                "test_fail_unprep_disp:\n"
                "\trc = dsi_display_unprepare(display);\n"
                "\tif (rc)\n"
                "\t\tDSI_ERR(\"failed to unprep display, rc=%d\\n\", rc);\n"
                "test_fail:\n"
                "\treturn;\n",
            ),
            (
                "\tdone = 1;\n"
                "\tif (!display) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\ttest = kzalloc(sizeof(*test), GFP_KERNEL);\n"
                "\tif (!test)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\ttest->display = display;\n"
                "\tINIT_WORK(&test->test_work, dsi_display_test_work);\n"
                "\n"
                "\tdsi_display_test_work(&test->test_work);\n"
                "\treturn rc;\n",
                "\tif (!display) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\ttest = kzalloc(sizeof(*test), GFP_KERNEL);\n"
                "\tif (!test)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tdone = 1;\n"
                "\ttest->display = display;\n"
                "\tINIT_WORK(&test->test_work, dsi_display_test_work);\n"
                "\n"
                "\tdsi_display_test_work(&test->test_work);\n"
                "\tkfree(test);\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # =========================================================================
    # 16. techpack/display/msm/dsi/dsi_drm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_drm.c",
        "/* COS17_R8_W1B_DSI_DRM_FIX */",
        "dsi_drm.c fix bridge/crtc/gbridge/wakelock NULL derefs, bool mode_fixup -EINVAL->true, SPR OOB read, tar_bpp div-by-zero, mode_info/modes/priv_info checks, and BIT shift overflow",
        [
            (
                "\tif (bridge->encoder->crtc->state->active_changed)\n"
                "\t\tatomic_set(&c_bridge->display->panel->esd_recovery_pending, 0);\n",
                "\tif (bridge->encoder && bridge->encoder->crtc && /* COS17_R8_W1B_DSI_DRM_FIX */\n"
                "\t    bridge->encoder->crtc->state &&\n"
                "\t    bridge->encoder->crtc->state->active_changed)\n"
                "\t\tatomic_set(&c_bridge->display->panel->esd_recovery_pending, 0);\n",
            ),
            (
                "\tif (!fold_status) {\n"
                "\t\t/* primary dispaly early wakeup */\n"
                "\t\tmutex_lock(&gbridge->lock);\n"
                "\t\tif (atomic_read(&prim_panel_is_on) || atomic_read(&sec_panel_is_on)) {\n"
                "\t\t\tmutex_unlock(&gbridge->lock);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\t__pm_stay_awake(prim_panel_wakelock);\n"
                "\t\tgbridge->dsi_mode.dsi_mode_flags = 0;\n"
                "\t\tdsi_bridge_pre_enable(&gbridge->base);\n"
                "\n"
                "\t\tif (timeout > 0)\n"
                "\t\t\tschedule_delayed_work(&prim_panel_work, msecs_to_jiffies(timeout));\n"
                "\t\telse\n"
                "\t\t\t__pm_relax(prim_panel_wakelock);\n"
                "\n"
                "\t\tmutex_unlock(&gbridge->lock);\n"
                "\t} else {\n"
                "\t\t/* secondary dispaly early wakeup */\n"
                "\t\tmutex_lock(&gsec_bridge->lock);\n"
                "\t\tif (atomic_read(&prim_panel_is_on) || atomic_read(&sec_panel_is_on)) {\n"
                "\t\t\tmutex_unlock(&gsec_bridge->lock);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\n"
                "\t\t__pm_stay_awake(sec_panel_wakelock);\n"
                "\t\tgsec_bridge->dsi_mode.dsi_mode_flags = 0;\n"
                "\t\tdsi_bridge_pre_enable(&gsec_bridge->base);\n"
                "\n"
                "\t\tif (timeout > 0)\n"
                "\t\t\tschedule_delayed_work(&sec_panel_work, msecs_to_jiffies(timeout));\n"
                "\t\telse\n"
                "\t\t\t__pm_relax(sec_panel_wakelock);\n"
                "\n"
                "\t\tmutex_unlock(&gsec_bridge->lock);\n"
                "\t}\n",
                "\tif (!fold_status) {\n"
                "\t\t/* primary dispaly early wakeup */\n"
                "\t\tif (!gbridge)\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\tmutex_lock(&gbridge->lock);\n"
                "\t\tif (atomic_read(&prim_panel_is_on) || atomic_read(&sec_panel_is_on)) {\n"
                "\t\t\tmutex_unlock(&gbridge->lock);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tif (prim_panel_wakelock)\n"
                "\t\t\t__pm_stay_awake(prim_panel_wakelock);\n"
                "\t\tgbridge->dsi_mode.dsi_mode_flags = 0;\n"
                "\t\tdsi_bridge_pre_enable(&gbridge->base);\n"
                "\n"
                "\t\tif (timeout > 0)\n"
                "\t\t\tschedule_delayed_work(&prim_panel_work, msecs_to_jiffies(timeout));\n"
                "\t\telse if (prim_panel_wakelock)\n"
                "\t\t\t__pm_relax(prim_panel_wakelock);\n"
                "\n"
                "\t\tmutex_unlock(&gbridge->lock);\n"
                "\t} else {\n"
                "\t\t/* secondary dispaly early wakeup */\n"
                "\t\tif (!gsec_bridge)\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\tmutex_lock(&gsec_bridge->lock);\n"
                "\t\tif (atomic_read(&prim_panel_is_on) || atomic_read(&sec_panel_is_on)) {\n"
                "\t\t\tmutex_unlock(&gsec_bridge->lock);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (sec_panel_wakelock)\n"
                "\t\t\t__pm_stay_awake(sec_panel_wakelock);\n"
                "\t\tgsec_bridge->dsi_mode.dsi_mode_flags = 0;\n"
                "\t\tdsi_bridge_pre_enable(&gsec_bridge->base);\n"
                "\n"
                "\t\tif (timeout > 0)\n"
                "\t\t\tschedule_delayed_work(&sec_panel_work, msecs_to_jiffies(timeout));\n"
                "\t\telse if (sec_panel_wakelock)\n"
                "\t\t\t__pm_relax(sec_panel_wakelock);\n"
                "\n"
                "\t\tmutex_unlock(&gsec_bridge->lock);\n"
                "\t}\n",
            ),
            (
                "\tdisplay = c_bridge->display;\n"
                "\tprivate_flags =\n"
                "\t\tbridge->encoder->crtc->state->adjusted_mode.private_flags;\n",
                "\tdisplay = c_bridge->display;\n"
                "\tprivate_flags = (bridge->encoder && bridge->encoder->crtc &&\n"
                "\t\t\t bridge->encoder->crtc->state) ?\n"
                "\t\tbridge->encoder->crtc->state->adjusted_mode.private_flags : 0;\n",
            ),
            (
                "\tif (!bridge) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmi_cfg = &c_bridge->display->panel->mi_cfg;\n",
                "\tif (!bridge || !c_bridge->display || !c_bridge->display->panel) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmi_cfg = &c_bridge->display->panel->mi_cfg;\n",
            ),
            (
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%d] DSI display disable failed, rc=%d\\n\",\n"
                "\t\t       c_bridge->id, rc);\n"
                "\t\tSDE_ATRACE_END(\"dsi_display_disable\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%d] DSI display disable failed, rc=%d\\n\",\n"
                "\t\t       c_bridge->id, rc);\n"
                "\t\tSDE_ATRACE_END(\"dsi_display_disable\");\n"
                "\t\tSDE_ATRACE_END(\"dsi_bridge_post_disable\");\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\trc = dsi_display_find_mode(display, &dsi_mode, &panel_dsi_mode);\n"
                "\tif (rc)\n"
                "\t\treturn rc;\n"
                "\n"
                "\t/* propagate the private info to the adjusted_mode derived dsi mode */\n"
                "\tdsi_mode.priv_info = panel_dsi_mode->priv_info;\n",
                "\trc = dsi_display_find_mode(display, &dsi_mode, &panel_dsi_mode);\n"
                "\tif (rc || !panel_dsi_mode || !panel_dsi_mode->priv_info)\n"
                "\t\treturn false;\n"
                "\n"
                "\t/* propagate the private info to the adjusted_mode derived dsi mode */\n"
                "\tdsi_mode.priv_info = panel_dsi_mode->priv_info;\n",
            ),
            (
                "\tdsi_display_get_mode_count(dsi_display, &count);\n"
                "\n"
                "\tfor (i = 0; i < count; i++) {\n",
                "\tif (dsi_display_get_mode_count(dsi_display, &count) ||\n"
                "\t    !dsi_display->modes)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (i = 0; i < count; i++) {\n",
            ),
            (
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"mode not found %d\\n\", rc);\n"
                "\t\tdrm_mode_debug_printmodeline(drm_mode);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\treturn panel_dsi_mode->priv_info->topology.num_lm;\n",
                "\tif (rc || !panel_dsi_mode || !panel_dsi_mode->priv_info) {\n"
                "\t\tDSI_ERR(\"mode not found %d\\n\", rc);\n"
                "\t\tdrm_mode_debug_printmodeline(drm_mode);\n"
                "\t\treturn rc ? rc : -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn panel_dsi_mode->priv_info->topology.num_lm;\n",
            ),
            (
                "\tif (mode_info->comp_info.comp_type) {\n"
                "\t\ttar_bpp = dsi_mode.priv_info->pclk_scale.numer;\n"
                "\t\tsrc_bpp = dsi_mode.priv_info->pclk_scale.denom;\n"
                "\t\tmode_info->comp_info.comp_ratio = mult_frac(1, src_bpp,\n"
                "\t\t\t\ttar_bpp);\n",
                "\tif (mode_info->comp_info.comp_type) {\n"
                "\t\ttar_bpp = dsi_mode.priv_info->pclk_scale.numer;\n"
                "\t\tsrc_bpp = dsi_mode.priv_info->pclk_scale.denom;\n"
                "\t\tmode_info->comp_info.comp_ratio = tar_bpp ?\n"
                "\t\t\tmult_frac(1, src_bpp, tar_bpp) : 0;\n",
            ),
            (
                "\tcase DSI_OP_CMD_MODE:\n"
                "\t\tsde_kms_info_add_keystr(info, \"panel mode\", \"command\");\n"
                "\t\tsde_kms_info_add_keyint(info, \"mdp_transfer_time_us\",\n"
                "\t\t\t\tmode_info->mdp_transfer_time_us);\n",
                "\tcase DSI_OP_CMD_MODE:\n"
                "\t\tsde_kms_info_add_keystr(info, \"panel mode\", \"command\");\n"
                "\t\tif (mode_info)\n"
                "\t\t\tsde_kms_info_add_keyint(info, \"mdp_transfer_time_us\",\n"
                "\t\t\t\t\tmode_info->mdp_transfer_time_us);\n",
            ),
            (
                "\tif (panel->spr_info.enable)\n"
                "\t\tsde_kms_info_add_keystr(info, \"spr_pack_type\",\n"
                "\t\t\tmsm_spr_pack_type_str[panel->spr_info.pack_type]);\n",
                "\tif (panel->spr_info.enable &&\n"
                "\t    panel->spr_info.pack_type < MSM_DISPLAY_SPR_TYPE_MAX)\n"
                "\t\tsde_kms_info_add_keystr(info, \"spr_pack_type\",\n"
                "\t\t\tmsm_spr_pack_type_str[panel->spr_info.pack_type]);\n",
            ),
            (
                "\tunsigned int width_mm = connector->display_info.width_mm;\n"
                "\tunsigned int height_mm = connector->display_info.height_mm;\n"
                "\tconst u8 edid_buf[EDID_LENGTH] = {\n"
                "\t\t0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x00, 0x44, 0x6D,\n"
                "\t\t0x01, 0x00, 0x01, 0x00, 0x00, 0x00, 0x1B, 0x10, 0x01, 0x03,\n"
                "\t\t0x80, 0x00, 0x00, 0x78, 0x0A, 0x0D, 0xC9, 0xA0, 0x57, 0x47,\n"
                "\t\t0x98, 0x27, 0x12, 0x48, 0x4C, 0x00, 0x00, 0x00, 0x01, 0x01,\n"
                "\t\t0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01,\n"
                "\t\t0x01, 0x01, 0x01, 0x01,\n"
                "\t};\n"
                "\n"
                "\tedid_size = min_t(u32, sizeof(edid), EDID_LENGTH);\n",
                "\tunsigned int width_mm;\n"
                "\tunsigned int height_mm;\n"
                "\tconst u8 edid_buf[EDID_LENGTH] = {\n"
                "\t\t0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x00, 0x44, 0x6D,\n"
                "\t\t0x01, 0x00, 0x01, 0x00, 0x00, 0x00, 0x1B, 0x10, 0x01, 0x03,\n"
                "\t\t0x80, 0x00, 0x00, 0x78, 0x0A, 0x0D, 0xC9, 0xA0, 0x57, 0x47,\n"
                "\t\t0x98, 0x27, 0x12, 0x48, 0x4C, 0x00, 0x00, 0x00, 0x01, 0x01,\n"
                "\t\t0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01,\n"
                "\t\t0x01, 0x01, 0x01, 0x01,\n"
                "\t};\n"
                "\n"
                "\tif (!connector || !display || !display->panel)\n"
                "\t\treturn 0;\n"
                "\n"
                "\twidth_mm = connector->display_info.width_mm;\n"
                "\theight_mm = connector->display_info.height_mm;\n"
                "\tedid_size = min_t(u32, sizeof(edid), EDID_LENGTH);\n",
            ),
            (
                "\tc_bridge = to_dsi_bridge(encoder->bridge);\n"
                "\tadj_mode = c_bridge->dsi_mode;\n"
                "\tdisplay = c_bridge->display;\n"
                "\tdyn_clk_caps = &(display->panel->dyn_clk_caps);\n"
                "\n"
                "\tif (adj_mode.dsi_mode_flags & DSI_MODE_FLAG_VRR) {\n"
                "\t\tm_ctrl = &display->ctrl[display->clk_master_idx];\n"
                "\t\tctrl_version = m_ctrl->ctrl->version;\n",
                "\tif (!encoder->bridge || !params)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tc_bridge = to_dsi_bridge(encoder->bridge);\n"
                "\tadj_mode = c_bridge->dsi_mode;\n"
                "\tdisplay = c_bridge->display;\n"
                "\tif (!display || !display->panel)\n"
                "\t\treturn -EINVAL;\n"
                "\tdyn_clk_caps = &(display->panel->dyn_clk_caps);\n"
                "\n"
                "\tif (adj_mode.dsi_mode_flags & DSI_MODE_FLAG_VRR) {\n"
                "\t\tif (display->clk_master_idx >= MAX_DSI_CTRLS_PER_DISPLAY)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tm_ctrl = &display->ctrl[display->clk_master_idx];\n"
                "\t\tif (!m_ctrl->ctrl)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tctrl_version = m_ctrl->ctrl->version;\n",
            ),
            (
                "struct dsi_bridge *dsi_drm_bridge_init(struct dsi_display *display,\n"
                "\t\t\t\t       struct drm_device *dev,\n"
                "\t\t\t\t       struct drm_encoder *encoder)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_bridge *bridge;\n"
                "\n"
                "\tbridge = kzalloc(sizeof(*bridge), GFP_KERNEL);\n",
                "struct dsi_bridge *dsi_drm_bridge_init(struct dsi_display *display,\n"
                "\t\t\t\t       struct drm_device *dev,\n"
                "\t\t\t\t       struct drm_encoder *encoder)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_bridge *bridge;\n"
                "\n"
                "\tif (!display || !encoder)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tbridge = kzalloc(sizeof(*bridge), GFP_KERNEL);\n",
            ),
            (
                "\tif (!strcmp(display->display_type, \"primary\")) {\n"
                "\t\tgbridge = bridge;\n"
                "\t\tatomic_set(&resume_pending, 0);\n"
                "\t\tprim_panel_wakelock = wakeup_source_create(\"prim_panel_wakelock\");\n"
                "\t\twakeup_source_add(prim_panel_wakelock);\n"
                "\t\tatomic_set(&prim_panel_is_on, false);\n"
                "\t\tinit_waitqueue_head(&resume_wait_q);\n"
                "\t\tINIT_DELAYED_WORK(&prim_panel_work, prim_panel_off_delayed_work);\n"
                "\t} else if (!strcmp(display->display_type, \"secondary\")) {\n"
                "\t\tgsec_bridge = bridge;\n"
                "\t\tatomic_set(&resume_pending, 0);\n"
                "\t\tsec_panel_wakelock = wakeup_source_create(\"sec_panel_wakelock\");\n"
                "\t\twakeup_source_add(sec_panel_wakelock);\n",
                "\tif (display->display_type && !strcmp(display->display_type, \"primary\")) {\n"
                "\t\tgbridge = bridge;\n"
                "\t\tatomic_set(&resume_pending, 0);\n"
                "\t\tprim_panel_wakelock = wakeup_source_create(\"prim_panel_wakelock\");\n"
                "\t\tif (prim_panel_wakelock)\n"
                "\t\t\twakeup_source_add(prim_panel_wakelock);\n"
                "\t\tatomic_set(&prim_panel_is_on, false);\n"
                "\t\tinit_waitqueue_head(&resume_wait_q);\n"
                "\t\tINIT_DELAYED_WORK(&prim_panel_work, prim_panel_off_delayed_work);\n"
                "\t} else if (display->display_type && !strcmp(display->display_type, \"secondary\")) {\n"
                "\t\tgsec_bridge = bridge;\n"
                "\t\tatomic_set(&resume_pending, 0);\n"
                "\t\tsec_panel_wakelock = wakeup_source_create(\"sec_panel_wakelock\");\n"
                "\t\tif (sec_panel_wakelock)\n"
                "\t\t\twakeup_source_add(sec_panel_wakelock);\n",
            ),
            (
                "void dsi_drm_bridge_cleanup(struct dsi_bridge *bridge)\n"
                "{\n"
                "\tif (bridge && bridge->base.encoder)\n"
                "\t\tbridge->base.encoder->bridge = NULL;\n"
                "\n"
                "\tif (bridge == gbridge) {\n"
                "\t\tatomic_set(&prim_panel_is_on, false);\n"
                "\t\tcancel_delayed_work_sync(&prim_panel_work);\n"
                "\t\twakeup_source_remove(prim_panel_wakelock);\n"
                "\t\twakeup_source_destroy(prim_panel_wakelock);\n"
                "\t} else if (bridge == gsec_bridge) {\n"
                "\t\tatomic_set(&sec_panel_is_on, false);\n"
                "\t\tcancel_delayed_work_sync(&sec_panel_work);\n"
                "\t\twakeup_source_remove(sec_panel_wakelock);\n"
                "\t\twakeup_source_destroy(sec_panel_wakelock);\n"
                "\t}\n"
                "\n"
                "\tkfree(bridge);\n"
                "}\n",
                "void dsi_drm_bridge_cleanup(struct dsi_bridge *bridge)\n"
                "{\n"
                "\tif (!bridge)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (bridge->base.encoder)\n"
                "\t\tbridge->base.encoder->bridge = NULL;\n"
                "\n"
                "\tif (bridge == gbridge) {\n"
                "\t\tatomic_set(&prim_panel_is_on, false);\n"
                "\t\tcancel_delayed_work_sync(&prim_panel_work);\n"
                "\t\tif (prim_panel_wakelock) {\n"
                "\t\t\twakeup_source_remove(prim_panel_wakelock);\n"
                "\t\t\twakeup_source_destroy(prim_panel_wakelock);\n"
                "\t\t\tprim_panel_wakelock = NULL;\n"
                "\t\t}\n"
                "\t\tgbridge = NULL;\n"
                "\t} else if (bridge == gsec_bridge) {\n"
                "\t\tatomic_set(&sec_panel_is_on, false);\n"
                "\t\tcancel_delayed_work_sync(&sec_panel_work);\n"
                "\t\tif (sec_panel_wakelock) {\n"
                "\t\t\twakeup_source_remove(sec_panel_wakelock);\n"
                "\t\t\twakeup_source_destroy(sec_panel_wakelock);\n"
                "\t\t\tsec_panel_wakelock = NULL;\n"
                "\t\t}\n"
                "\t\tgsec_bridge = NULL;\n"
                "\t}\n"
                "\n"
                "\tkfree(bridge);\n"
                "}\n",
            ),
            (
                "\tstruct list_head *mode_list = &connector->modes;\n"
                "\tstruct dsi_display *disp = display;\n"
                "\tstruct dsi_panel *panel;\n"
                "\tint mode_count = 0, rc = 0;\n"
                "\tstruct dsi_display_mode_priv_info *dsi_mode_info, *cmp_dsi_mode_info;\n"
                "\tbool allow_switch = false;\n"
                "\n"
                "\tif (!disp || !disp->panel) {\n"
                "\t\tDSI_ERR(\"invalid parameters\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tpanel = disp->panel;\n",
                "\tstruct list_head *mode_list;\n"
                "\tstruct dsi_display *disp = display;\n"
                "\tstruct dsi_panel *panel;\n"
                "\tint mode_count = 0, rc = 0;\n"
                "\tstruct dsi_display_mode_priv_info *dsi_mode_info, *cmp_dsi_mode_info;\n"
                "\tbool allow_switch = false;\n"
                "\n"
                "\tif (!connector || !disp || !disp->panel) {\n"
                "\t\tDSI_ERR(\"invalid parameters\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmode_list = &connector->modes;\n"
                "\tpanel = disp->panel;\n",
            ),
            (
                "\t\trc = dsi_display_find_mode(display, &dsi_mode, &panel_dsi_mode);\n"
                "\t\tif (rc)\n"
                "\t\t\treturn;\n"
                "\n"
                "\t\tdsi_mode_info =  panel_dsi_mode->priv_info;\n"
                "\t\tdsi_mode_info->allowed_mode_switch |= BIT(mode_idx);\n",
                "\t\tif (mode_idx >= 32)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\trc = dsi_display_find_mode(display, &dsi_mode, &panel_dsi_mode);\n"
                "\t\tif (rc || !panel_dsi_mode || !panel_dsi_mode->priv_info)\n"
                "\t\t\treturn;\n"
                "\n"
                "\t\tdsi_mode_info =  panel_dsi_mode->priv_info;\n"
                "\t\tdsi_mode_info->allowed_mode_switch |= BIT(mode_idx);\n",
            ),
            (
                "\t\t\trc = dsi_display_find_mode(display, &dsi_mode,\n"
                "\t\t\t\t\t&cmp_panel_dsi_mode);\n"
                "\t\t\tif (rc)\n"
                "\t\t\t\treturn;\n"
                "\n"
                "\t\t\tcmp_dsi_mode_info = cmp_panel_dsi_mode->priv_info;\n",
                "\t\t\tif ((mode_idx + cmp_mode_idx) >= 32)\n"
                "\t\t\t\tbreak;\n"
                "\n"
                "\t\t\trc = dsi_display_find_mode(display, &dsi_mode,\n"
                "\t\t\t\t\t&cmp_panel_dsi_mode);\n"
                "\t\t\tif (rc || !cmp_panel_dsi_mode || !cmp_panel_dsi_mode->priv_info)\n"
                "\t\t\t\treturn;\n"
                "\n"
                "\t\t\tcmp_dsi_mode_info = cmp_panel_dsi_mode->priv_info;\n",
            ),
        ],
    )

    # =========================================================================
    # 17. techpack/display/msm/dsi/dsi_ctrl.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_ctrl.c",
        "/* COS17_R8_W1B_DSI_CTRL_FIX */",
        "dsi_ctrl.c fix validate_host_state bool/-EINVAL, supplies_deinit inverted kfree + init put leak, link_freqs/wait/trigger div-by-zero, enable_supplies mismatch, cmd DMA SZ_4K overflow, rx underflow, optional ops NULL checks, and probe/remove/put ordering",
        [
            (
                "bool dsi_ctrl_validate_host_state(struct dsi_ctrl *dsi_ctrl)\n"
                "{\n"
                "\tstruct dsi_ctrl_state_info *state = &dsi_ctrl->current_state;\n"
                "\n"
                "\tif (!state) {\n"
                "\t\tDSI_CTRL_ERR(dsi_ctrl, \"Invalid host state for DSI controller\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "bool dsi_ctrl_validate_host_state(struct dsi_ctrl *dsi_ctrl)\n"
                "{\n"
                "\tstruct dsi_ctrl_state_info *state; /* COS17_R8_W1B_DSI_CTRL_FIX */\n"
                "\n"
                "\tif (!dsi_ctrl) {\n"
                "\t\tDSI_CTRL_ERR(dsi_ctrl, \"Invalid host state for DSI controller\\n\");\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\tstate = &dsi_ctrl->current_state;\n",
            ),
            (
                "\tregs = &ctrl->pwr_info.digital;\n"
                "\tfor (i = 0; i < regs->count; i++) {\n"
                "\t\tif (!regs->vregs[i].vreg)\n"
                "\t\t\tDSI_CTRL_ERR(ctrl,\n"
                "\t\t\t\t\"vreg is NULL, should not reach here\\n\");\n"
                "\t\telse\n"
                "\t\t\tdevm_regulator_put(regs->vregs[i].vreg);\n"
                "\t}\n"
                "\n"
                "\tregs = &ctrl->pwr_info.host_pwr;\n"
                "\tfor (i = 0; i < regs->count; i++) {\n"
                "\t\tif (!regs->vregs[i].vreg)\n"
                "\t\t\tDSI_CTRL_ERR(ctrl,\n"
                "\t\t\t\t\"vreg is NULL, should not reach here\\n\");\n"
                "\t\telse\n"
                "\t\t\tdevm_regulator_put(regs->vregs[i].vreg);\n"
                "\t}\n"
                "\n"
                "\tif (!ctrl->pwr_info.host_pwr.vregs) {\n"
                "\t\tdevm_kfree(&ctrl->pdev->dev, ctrl->pwr_info.host_pwr.vregs);\n"
                "\t\tctrl->pwr_info.host_pwr.vregs = NULL;\n"
                "\t\tctrl->pwr_info.host_pwr.count = 0;\n"
                "\t}\n"
                "\n"
                "\tif (!ctrl->pwr_info.digital.vregs) {\n"
                "\t\tdevm_kfree(&ctrl->pdev->dev, ctrl->pwr_info.digital.vregs);\n"
                "\t\tctrl->pwr_info.digital.vregs = NULL;\n"
                "\t\tctrl->pwr_info.digital.count = 0;\n"
                "\t}\n",
                "\tregs = &ctrl->pwr_info.digital;\n"
                "\tfor (i = 0; regs->vregs && i < regs->count; i++) {\n"
                "\t\tif (!regs->vregs[i].vreg)\n"
                "\t\t\tDSI_CTRL_ERR(ctrl,\n"
                "\t\t\t\t\"vreg is NULL, should not reach here\\n\");\n"
                "\t\telse\n"
                "\t\t\tdevm_regulator_put(regs->vregs[i].vreg);\n"
                "\t}\n"
                "\n"
                "\tregs = &ctrl->pwr_info.host_pwr;\n"
                "\tfor (i = 0; regs->vregs && i < regs->count; i++) {\n"
                "\t\tif (!regs->vregs[i].vreg)\n"
                "\t\t\tDSI_CTRL_ERR(ctrl,\n"
                "\t\t\t\t\"vreg is NULL, should not reach here\\n\");\n"
                "\t\telse\n"
                "\t\t\tdevm_regulator_put(regs->vregs[i].vreg);\n"
                "\t}\n"
                "\n"
                "\tif (ctrl->pwr_info.host_pwr.vregs) {\n"
                "\t\tdevm_kfree(&ctrl->pdev->dev, ctrl->pwr_info.host_pwr.vregs);\n"
                "\t\tctrl->pwr_info.host_pwr.vregs = NULL;\n"
                "\t\tctrl->pwr_info.host_pwr.count = 0;\n"
                "\t}\n"
                "\n"
                "\tif (ctrl->pwr_info.digital.vregs) {\n"
                "\t\tdevm_kfree(&ctrl->pdev->dev, ctrl->pwr_info.digital.vregs);\n"
                "\t\tctrl->pwr_info.digital.vregs = NULL;\n"
                "\t\tctrl->pwr_info.digital.count = 0;\n"
                "\t}\n",
            ),
            (
                "\tregs = &ctrl->pwr_info.digital;\n"
                "\tfor (i = 0; i < regs->count; i++) {\n"
                "\t\tvreg = devm_regulator_get(&pdev->dev, regs->vregs[i].vreg_name);\n"
                "\t\tif (IS_ERR(vreg)) {\n"
                "\t\t\tDSI_CTRL_ERR(ctrl, \"failed to get %s regulator\\n\",\n"
                "\t\t\t       regs->vregs[i].vreg_name);\n"
                "\t\t\trc = PTR_ERR(vreg);\n"
                "\t\t\tgoto error_host_pwr;\n"
                "\t\t}\n"
                "\t\tregs->vregs[i].vreg = vreg;\n"
                "\t}\n",
                "\tregs = &ctrl->pwr_info.digital;\n"
                "\tfor (i = 0; i < regs->count; i++) {\n"
                "\t\tvreg = devm_regulator_get(&pdev->dev, regs->vregs[i].vreg_name);\n"
                "\t\tif (IS_ERR(vreg)) {\n"
                "\t\t\tDSI_CTRL_ERR(ctrl, \"failed to get %s regulator\\n\",\n"
                "\t\t\t       regs->vregs[i].vreg_name);\n"
                "\t\t\tfor (--i; i >= 0; i--)\n"
                "\t\t\t\tdevm_regulator_put(regs->vregs[i].vreg);\n"
                "\t\t\trc = PTR_ERR(vreg);\n"
                "\t\t\tgoto error_host_pwr;\n"
                "\t\t}\n"
                "\t\tregs->vregs[i].vreg = vreg;\n"
                "\t}\n",
            ),
            (
                "\tstruct dsi_mode_info *timing = &config->video_timing;\n"
                "\tu64 dsi_transfer_time_us = mode->priv_info->dsi_transfer_time_us;\n"
                "\tu64 min_dsi_clk_hz = mode->priv_info->min_dsi_clk_hz;\n"
                "\n"
                "\t/* Get bits per pxl in destination format */\n"
                "\tbpp = dsi_ctrl_pixel_format_to_bpp(host_cfg->dst_format);\n"
                "\tframe_time_us = mult_frac(1000, 1000, (timing->refresh_rate));\n",
                "\tstruct dsi_mode_info *timing = &config->video_timing;\n"
                "\tu64 dsi_transfer_time_us;\n"
                "\tu64 min_dsi_clk_hz;\n"
                "\n"
                "\tif (!mode || !mode->priv_info || !timing->refresh_rate)\n"
                "\t\treturn -EINVAL;\n"
                "\tdsi_transfer_time_us = mode->priv_info->dsi_transfer_time_us;\n"
                "\tmin_dsi_clk_hz = mode->priv_info->min_dsi_clk_hz;\n"
                "\n"
                "\t/* Get bits per pxl in destination format */\n"
                "\tbpp = dsi_ctrl_pixel_format_to_bpp(host_cfg->dst_format);\n"
                "\tif (!bpp)\n"
                "\t\treturn -EINVAL;\n"
                "\tframe_time_us = mult_frac(1000, 1000, (timing->refresh_rate));\n",
            ),
            (
                "\tif (split_link->split_link_enabled)\n"
                "\t\tnum_of_lanes = split_link->lanes_per_sublink;\n"
                "\n"
                "\tconfig->common_config.num_data_lanes = num_of_lanes;\n"
                "\tconfig->common_config.bpp = bpp;\n"
                "\n"
                "\tif (config->bit_clk_rate_hz_override != 0) {\n"
                "\t\tbit_rate = config->bit_clk_rate_hz_override * num_of_lanes;\n"
                "\t\tif (host_cfg->phy_type == DSI_PHY_TYPE_CPHY) {\n"
                "\t\t\tbit_rate *= bits_per_symbol;\n"
                "\t\t\tdo_div(bit_rate, num_of_symbols);\n"
                "\t\t}\n"
                "\t} else if (config->panel_mode == DSI_OP_CMD_MODE) {\n"
                "\t\t/* Calculate the bit rate needed to match dsi transfer time */\n"
                "\t\tbit_rate = min_dsi_clk_hz * frame_time_us;\n"
                "\t\tdo_div(bit_rate, dsi_transfer_time_us);\n",
                "\tif (split_link->split_link_enabled)\n"
                "\t\tnum_of_lanes = split_link->lanes_per_sublink;\n"
                "\tif (!num_of_lanes)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tconfig->common_config.num_data_lanes = num_of_lanes;\n"
                "\tconfig->common_config.bpp = bpp;\n"
                "\n"
                "\tif (config->bit_clk_rate_hz_override != 0) {\n"
                "\t\tbit_rate = config->bit_clk_rate_hz_override * num_of_lanes;\n"
                "\t\tif (host_cfg->phy_type == DSI_PHY_TYPE_CPHY) {\n"
                "\t\t\tbit_rate *= bits_per_symbol;\n"
                "\t\t\tdo_div(bit_rate, num_of_symbols);\n"
                "\t\t}\n"
                "\t} else if (config->panel_mode == DSI_OP_CMD_MODE) {\n"
                "\t\tif (!dsi_transfer_time_us)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t/* Calculate the bit rate needed to match dsi transfer time */\n"
                "\t\tbit_rate = min_dsi_clk_hz * frame_time_us;\n"
                "\t\tdo_div(bit_rate, dsi_transfer_time_us);\n",
            ),
            (
                "\t\tbyte_intf_clk_rate = byte_clk_rate;\n"
                "\t\tbyte_intf_clk_div = host_cfg->byte_intf_clk_div;\n"
                "\t\tdo_div(byte_intf_clk_rate, byte_intf_clk_div);\n",
                "\t\tbyte_intf_clk_rate = byte_clk_rate;\n"
                "\t\tbyte_intf_clk_div = host_cfg->byte_intf_clk_div;\n"
                "\t\tif (!byte_intf_clk_div)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tdo_div(byte_intf_clk_rate, byte_intf_clk_div);\n",
            ),
            (
                "\t\tif (rc) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \"failed to enable gdsc, rc=%d\\n\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\t(void)dsi_pwr_enable_regulator(\n"
                "\t\t\t\t\t\t&dsi_ctrl->pwr_info.host_pwr,\n"
                "\t\t\t\t\t\tfalse\n"
                "\t\t\t\t\t\t);\n"
                "\t\t\tgoto error_get_sync;\n"
                "\t\t}\n",
                "\t\tif (rc) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \"failed to enable gdsc, rc=%d\\n\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\tif (!dsi_ctrl->current_state.host_initialized)\n"
                "\t\t\t\t(void)dsi_pwr_enable_regulator(\n"
                "\t\t\t\t\t\t&dsi_ctrl->pwr_info.host_pwr,\n"
                "\t\t\t\t\t\tfalse);\n"
                "\t\t\tgoto error_get_sync;\n"
                "\t\t}\n",
            ),
            (
                "\tlen = packet->size;\n"
                "\tlen += 0x3; len &= ~0x03; /* Align to 32 bits */\n"
                "\n"
                "\tbuf = devm_kzalloc(&dsi_ctrl->pdev->dev, len * sizeof(u8), GFP_KERNEL);\n",
                "\tif (!packet || !buffer || !size || packet->size < 4)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlen = packet->size;\n"
                "\tlen += 0x3; len &= ~0x03; /* Align to 32 bits */\n"
                "\n"
                "\tbuf = devm_kzalloc(&dsi_ctrl->pdev->dev, len * sizeof(u8), GFP_KERNEL);\n",
            ),
            (
                "\tsleep_ms = CEIL((v_blank * 1000), (v_total * fps)) + 1;\n"
                "\tudelay(sleep_ms * 1000);\n",
                "\tif (!v_total || !fps)\n"
                "\t\treturn;\n"
                "\tsleep_ms = CEIL((v_blank * 1000), (v_total * fps)) + 1;\n"
                "\tudelay(sleep_ms * 1000);\n",
            ),
            (
                "\tif (*flags & DSI_CTRL_CMD_FIFO_STORE) {\n"
                "\t\t/* if command size plus header is greater than fifo size */\n"
                "\t\tif ((cmd_len + 4) > DSI_CTRL_MAX_CMD_FIFO_STORE_SIZE) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \"Cannot transfer Cmd in FIFO config\\n\");\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n"
                "\t\tif (!dsi_ctrl->hw.ops.kickoff_fifo_command) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \"Cannot transfer command,ops not defined\\n\");\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (*flags & DSI_CTRL_CMD_NON_EMBEDDED_MODE) {\n"
                "\t\tif (*flags & DSI_CTRL_CMD_BROADCAST) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \"Non embedded not supported with broadcast\\n\");\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n"
                "\t\tif (!dsi_ctrl->hw.ops.kickoff_command_non_embedded_mode) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \" Cannot transfer command,ops not defined\\n\");\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n"
                "\t\tif ((cmd_len + 4) > SZ_4K) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \"Cannot transfer,size is greater than 4096\\n\");\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (*flags & DSI_CTRL_CMD_FETCH_MEMORY) {\n"
                "\t\tif ((dsi_ctrl->cmd_len + cmd_len + 4) > SZ_4K) {\n",
                "\tif (*flags & DSI_CTRL_CMD_FIFO_STORE) {\n"
                "\t\t/* if command size plus header is greater than fifo size */\n"
                "\t\tif (cmd_len > (DSI_CTRL_MAX_CMD_FIFO_STORE_SIZE - 4)) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \"Cannot transfer Cmd in FIFO config\\n\");\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n"
                "\t\tif (!dsi_ctrl->hw.ops.kickoff_fifo_command) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \"Cannot transfer command,ops not defined\\n\");\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (*flags & DSI_CTRL_CMD_NON_EMBEDDED_MODE) {\n"
                "\t\tif (*flags & DSI_CTRL_CMD_BROADCAST) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \"Non embedded not supported with broadcast\\n\");\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n"
                "\t\tif (!dsi_ctrl->hw.ops.kickoff_command_non_embedded_mode) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \" Cannot transfer command,ops not defined\\n\");\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n"
                "\t\tif (cmd_len > (SZ_4K - 4)) {\n"
                "\t\t\tDSI_CTRL_ERR(dsi_ctrl, \"Cannot transfer,size is greater than 4096\\n\");\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (*flags & DSI_CTRL_CMD_FETCH_MEMORY) {\n"
                "\t\tif (dsi_ctrl->cmd_len > (SZ_4K - 4) ||\n"
                "\t\t    cmd_len > (SZ_4K - 4 - dsi_ctrl->cmd_len)) {\n",
            ),
            (
                "\tif (dsi_ctrl->hw.reset_trig_ctrl)\n"
                "\t\tdsi_hw_ops.reset_trig_ctrl(&dsi_ctrl->hw,\n"
                "\t\t\t\t&dsi_ctrl->host_config.common_config);\n",
                "\tif (dsi_ctrl->hw.reset_trig_ctrl && dsi_hw_ops.reset_trig_ctrl)\n"
                "\t\tdsi_hw_ops.reset_trig_ctrl(&dsi_ctrl->hw,\n"
                "\t\t\t\t&dsi_ctrl->host_config.common_config);\n",
            ),
            (
                "\t\t} else if (flags & DSI_CTRL_CMD_FIFO_STORE) {\n"
                "\t\t\tdsi_hw_ops.kickoff_fifo_command(&dsi_ctrl->hw,\n"
                "\t\t\t\t\t\t\t      cmd,\n"
                "\t\t\t\t\t\t\t      hw_flags);\n"
                "\t\t}\n"
                "\n"
                "\t\tif (dsi_ctrl->enable_cmd_dma_stats) {\n"
                "\t\t\tu32 reg = dsi_hw_ops.log_line_count(&dsi_ctrl->hw,\n"
                "\t\t\t\t\tdsi_ctrl->cmd_mode);\n"
                "\t\t\tdsi_ctrl->cmd_trigger_line = (reg & 0xFFFF);\n"
                "\t\t\tdsi_ctrl->cmd_trigger_frame = ((reg >> 16) & 0xFFFF);\n"
                "\t\t\tSDE_EVT32(dsi_ctrl->cell_index, SDE_EVTLOG_FUNC_CASE1,\n"
                "\t\t\t\t\tdsi_ctrl->cmd_trigger_line,\n"
                "\t\t\t\t\tdsi_ctrl->cmd_trigger_frame);\n"
                "\t\t}\n"
                "\n"
                "\t\tif (flags & DSI_CTRL_CMD_ASYNC_WAIT) {\n"
                "\t\t\tdsi_ctrl->dma_wait_queued = true;\n"
                "\t\t\tqueue_work(dsi_ctrl->dma_cmd_workq,\n"
                "\t\t\t\t\t&dsi_ctrl->dma_cmd_wait);\n",
                "\t\t} else if (flags & DSI_CTRL_CMD_FIFO_STORE) {\n"
                "\t\t\tdsi_hw_ops.kickoff_fifo_command(&dsi_ctrl->hw,\n"
                "\t\t\t\t\t\t\t      cmd,\n"
                "\t\t\t\t\t\t\t      hw_flags);\n"
                "\t\t}\n"
                "\n"
                "\t\tif (dsi_ctrl->enable_cmd_dma_stats && dsi_hw_ops.log_line_count) {\n"
                "\t\t\tu32 reg = dsi_hw_ops.log_line_count(&dsi_ctrl->hw,\n"
                "\t\t\t\t\tdsi_ctrl->cmd_mode);\n"
                "\t\t\tdsi_ctrl->cmd_trigger_line = (reg & 0xFFFF);\n"
                "\t\t\tdsi_ctrl->cmd_trigger_frame = ((reg >> 16) & 0xFFFF);\n"
                "\t\t\tSDE_EVT32(dsi_ctrl->cell_index, SDE_EVTLOG_FUNC_CASE1,\n"
                "\t\t\t\t\tdsi_ctrl->cmd_trigger_line,\n"
                "\t\t\t\t\tdsi_ctrl->cmd_trigger_frame);\n"
                "\t\t}\n"
                "\n"
                "\t\tif (flags & DSI_CTRL_CMD_ASYNC_WAIT) {\n"
                "\t\t\tdsi_ctrl->dma_wait_queued = true;\n"
                "\t\t\tqueue_work(dsi_ctrl->dma_cmd_workq,\n"
                "\t\t\t\t\t&dsi_ctrl->dma_cmd_wait);\n",
            ),
            (
                "\t\tdsi_ctrl->cmd_len = msg->tx_len;\n"
                "\t\tmemcpy(dsi_ctrl->vaddr, msg->tx_buf, msg->tx_len);\n",
                "\t\tif (!dsi_ctrl->vaddr || (!msg->tx_buf && msg->tx_len)) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tdsi_ctrl->cmd_len = msg->tx_len;\n"
                "\t\tmemcpy(dsi_ctrl->vaddr, msg->tx_buf, msg->tx_len);\n",
            ),
            (
                "\t\tcmdbuf = (u8 *)(dsi_ctrl->vaddr);\n"
                "\n"
                "\t\tmsm_gem_sync(dsi_ctrl->tx_cmd_buf);\n"
                "\t\tfor (cnt = 0; cnt < length; cnt++)\n"
                "\t\t\tcmdbuf[dsi_ctrl->cmd_len + cnt] = buffer[cnt];\n",
                "\t\tcmdbuf = (u8 *)(dsi_ctrl->vaddr);\n"
                "\t\tif (!cmdbuf || dsi_ctrl->cmd_len > SZ_4K ||\n"
                "\t\t    length > (SZ_4K - dsi_ctrl->cmd_len)) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\n"
                "\t\tmsm_gem_sync(dsi_ctrl->tx_cmd_buf);\n"
                "\t\tfor (cnt = 0; cnt < length; cnt++)\n"
                "\t\t\tcmdbuf[dsi_ctrl->cmd_len + cnt] = buffer[cnt];\n",
            ),
            (
                "\tu32 rd_pkt_size, total_read_len, hw_read_cnt;\n"
                "\tu32 current_read_len = 0, total_bytes_read = 0;\n"
                "\tbool short_resp = false;\n"
                "\tbool read_done = false;\n"
                "\tu32 dlen, diff, rlen;\n"
                "\tunsigned char *buff;\n"
                "\tchar cmd;\n"
                "\n"
                "\tif (!msg) {\n"
                "\t\tDSI_CTRL_ERR(dsi_ctrl, \"Invalid msg\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tu32 rd_pkt_size, total_read_len, hw_read_cnt = 0;\n"
                "\tu32 current_read_len = 0, total_bytes_read = 0;\n"
                "\tbool short_resp = false;\n"
                "\tbool read_done = false;\n"
                "\tu32 dlen, diff, rlen;\n"
                "\tunsigned char *buff;\n"
                "\tchar cmd;\n"
                "\n"
                "\tif (!msg || !msg->rx_buf || !msg->rx_len) {\n"
                "\t\tDSI_CTRL_ERR(dsi_ctrl, \"Invalid msg\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\t\tdlen -= 2; /* 2 bytes of CRC */\n"
                "\t\tdlen -= diff;\n"
                "\t\tbuff += dlen;\n",
                "\t\tif (dlen < (2 + diff)) {\n"
                "\t\t\trc = -EIO;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tdlen -= 2; /* 2 bytes of CRC */\n"
                "\t\tdlen -= diff;\n"
                "\t\tbuff += dlen;\n",
            ),
            (
                "\tdsi_ctrl->version = version;\n"
                "\tdsi_ctrl->irq_info.irq_num = -1;\n"
                "\tdsi_ctrl->irq_info.irq_stat_mask = 0x0;\n",
                "\tdsi_ctrl->version = version;\n"
                "\tdsi_ctrl->pdev = pdev;\n"
                "\tmutex_init(&dsi_ctrl->ctrl_lock);\n"
                "\tdsi_ctrl->irq_info.irq_num = -1;\n"
                "\tdsi_ctrl->irq_info.irq_stat_mask = 0x0;\n",
            ),
            (
                "\tmutex_init(&dsi_ctrl->ctrl_lock);\n"
                "\tdsi_ctrl->secure_mode = false;\n"
                "\n"
                "\tdsi_ctrl->pdev = pdev;\n"
                "\tplatform_set_drvdata(pdev, dsi_ctrl);\n",
                "\tdsi_ctrl->secure_mode = false;\n"
                "\n"
                "\tplatform_set_drvdata(pdev, dsi_ctrl);\n",
            ),
            (
                "static int dsi_ctrl_dev_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_ctrl *dsi_ctrl;\n"
                "\tstruct list_head *pos, *tmp;\n"
                "\n"
                "\tdsi_ctrl = platform_get_drvdata(pdev);\n"
                "\n"
                "\tmutex_lock(&dsi_ctrl_list_lock);\n"
                "\tlist_for_each_safe(pos, tmp, &dsi_ctrl_list) {\n"
                "\t\tstruct dsi_ctrl_list_item *n = list_entry(pos,\n"
                "\t\t\t\t\t\t  struct dsi_ctrl_list_item,\n"
                "\t\t\t\t\t\t  list);\n"
                "\t\tif (n->ctrl == dsi_ctrl) {\n"
                "\t\t\tlist_del(&n->list);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
                "static int dsi_ctrl_dev_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_ctrl *dsi_ctrl;\n"
                "\tstruct list_head *pos, *tmp;\n"
                "\n"
                "\tif (!pdev)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdsi_ctrl = platform_get_drvdata(pdev);\n"
                "\tif (!dsi_ctrl)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&dsi_ctrl_list_lock);\n"
                "\tlist_for_each_safe(pos, tmp, &dsi_ctrl_list) {\n"
                "\t\tstruct dsi_ctrl_list_item *n = list_entry(pos,\n"
                "\t\t\t\t\t\t  struct dsi_ctrl_list_item,\n"
                "\t\t\t\t\t\t  list);\n"
                "\t\tif (n->ctrl == dsi_ctrl) {\n"
                "\t\t\tlist_del(&n->list);\n"
                "\t\t\tdevm_kfree(&pdev->dev, n);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "void dsi_ctrl_put(struct dsi_ctrl *dsi_ctrl)\n"
                "{\n"
                "\tmutex_lock(&dsi_ctrl->ctrl_lock);\n",
                "void dsi_ctrl_put(struct dsi_ctrl *dsi_ctrl)\n"
                "{\n"
                "\tif (!dsi_ctrl)\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&dsi_ctrl->ctrl_lock);\n",
            ),
            (
                "\tif (status & DSI_CMD_MODE_DMA_DONE) {\n"
                "\t\tif (dsi_ctrl->enable_cmd_dma_stats) {\n"
                "\t\t\tu32 reg = dsi_ctrl->hw.ops.log_line_count(&dsi_ctrl->hw,\n",
                "\tif (status & DSI_CMD_MODE_DMA_DONE) {\n"
                "\t\tif (dsi_ctrl->enable_cmd_dma_stats && dsi_ctrl->hw.ops.log_line_count) {\n"
                "\t\t\tu32 reg = dsi_ctrl->hw.ops.log_line_count(&dsi_ctrl->hw,\n",
            ),
            (
                "\tif (!dsi_ctrl || !msg) {\n"
                "\t\tDSI_CTRL_ERR(dsi_ctrl, \"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&dsi_ctrl->ctrl_lock);\n"
                "\n"
                "\trc = dsi_ctrl_check_state(dsi_ctrl, DSI_CTRL_OP_CMD_TX, 0x0);\n",
                "\tif (!dsi_ctrl || !msg || !flags) {\n"
                "\t\tDSI_CTRL_ERR(dsi_ctrl, \"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&dsi_ctrl->ctrl_lock);\n"
                "\n"
                "\trc = dsi_ctrl_check_state(dsi_ctrl, DSI_CTRL_OP_CMD_TX, 0x0);\n",
            ),
            (
                "\t\tschedule_line = calculate_schedule_line(dsi_ctrl, flags);\n"
                "\t\tline_time = (1000000 / fps) / v_total;\n"
                "\t\tlatency_by_line = CEIL(mem_latency_us, line_time);\n",
                "\t\tschedule_line = calculate_schedule_line(dsi_ctrl, flags);\n"
                "\t\tline_time = (fps && v_total) ? ((1000000 / fps) / v_total) : 0;\n"
                "\t\tlatency_by_line = line_time ? CEIL(mem_latency_us, line_time) : 0;\n",
            ),
            (
                "\tif (!(flags & DSI_CTRL_CMD_BROADCAST_MASTER)) {\n"
                "\t\tdsi_hw_ops.trigger_command_dma(&dsi_ctrl->hw);\n"
                "\t\tif (dsi_ctrl->enable_cmd_dma_stats) {\n"
                "\t\t\tu32 reg = dsi_hw_ops.log_line_count(&dsi_ctrl->hw,\n",
                "\tif (!(flags & DSI_CTRL_CMD_BROADCAST_MASTER)) {\n"
                "\t\tdsi_hw_ops.trigger_command_dma(&dsi_ctrl->hw);\n"
                "\t\tif (dsi_ctrl->enable_cmd_dma_stats && dsi_hw_ops.log_line_count) {\n"
                "\t\t\tu32 reg = dsi_hw_ops.log_line_count(&dsi_ctrl->hw,\n",
            ),
            (
                "\t\tif ((dsi_ctrl->host_config.panel_mode == DSI_OP_VIDEO_MODE) &&\n"
                "\t\t\tdsi_hw_ops.schedule_dma_cmd &&\n"
                "\t\t\t(dsi_ctrl->current_state.vid_engine_state ==\n"
                "\t\t\tDSI_CTRL_ENGINE_ON)) {\n",
                "\t\tif ((dsi_ctrl->host_config.panel_mode == DSI_OP_VIDEO_MODE) &&\n"
                "\t\t\tdsi_hw_ops.schedule_dma_cmd && dsi_hw_ops.log_line_count &&\n"
                "\t\t\t(dsi_ctrl->current_state.vid_engine_state ==\n"
                "\t\t\tDSI_CTRL_ENGINE_ON)) {\n",
            ),
            (
                "\t\t} else\n"
                "\t\t\tdsi_hw_ops.trigger_command_dma(&dsi_ctrl->hw);\n"
                "\n"
                "\t\tif (dsi_ctrl->enable_cmd_dma_stats) {\n"
                "\t\t\tu32 reg = dsi_hw_ops.log_line_count(&dsi_ctrl->hw,\n",
                "\t\t} else\n"
                "\t\t\tdsi_hw_ops.trigger_command_dma(&dsi_ctrl->hw);\n"
                "\n"
                "\t\tif (dsi_ctrl->enable_cmd_dma_stats && dsi_hw_ops.log_line_count) {\n"
                "\t\t\tu32 reg = dsi_hw_ops.log_line_count(&dsi_ctrl->hw,\n",
            ),
            (
                "\t} else {\n"
                "\t\tdsi_ctrl->hw.ops.mask_error_intr(&dsi_ctrl->hw, idx,\n"
                "\t\t\t\t\t\t\t\tmask_enable);\n"
                "\t\tdsi_ctrl->hw.ops.clear_error_status(&dsi_ctrl->hw,\n"
                "\t\t\t\t\tDSI_ERROR_INTERRUPT_COUNT);\n"
                "\t}\n",
                "\t} else if (dsi_ctrl->hw.ops.mask_error_intr) {\n"
                "\t\tdsi_ctrl->hw.ops.mask_error_intr(&dsi_ctrl->hw, idx,\n"
                "\t\t\t\t\t\t\t\tmask_enable);\n"
                "\t\tdsi_ctrl->hw.ops.clear_error_status(&dsi_ctrl->hw,\n"
                "\t\t\t\t\tDSI_ERROR_INTERRUPT_COUNT);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 18. techpack/display/msm/dsi/dsi_panel.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_panel.c",
        "/* COS17_R8_W1B_DSI_PANEL_FIX */",
        "dsi_panel.c fix ESD ioremap/NULL, tx_cmd_set bounds, pinctrl/pwm ERR_PTR, PWM/jitter/DSC/transfer_time div-by-zero, caps leaks, create_cmd_packets heap corruption, reset_seq OOB, VDC version check, ESD double-free/tx_buf leaks, mode_count NULL/of_node_put, get_mode utils->data clobber + demura OOB, and ROI lock race",
        [
            (
                "\t\tfor (i = 0; i < panel->tlmm_gpio_count; i++)\n"
                "\t\t\tif (!strcmp(panel->tlmm_gpio[i].name, \"reset-gpio\"))\n"
                "\t\t\t\tgpio = &panel->tlmm_gpio[i];\n"
                "\n"
                "\t\tif (!gpio) {\n"
                "\t\t\tDSI_ERR(\"reset gpio not found\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tio = ioremap(gpio->addr, gpio->size);\n"
                "\t\twritel_relaxed(0, io + offset);\n"
                "\t\tiounmap(io);\n",
                "\t\tfor (i = 0; panel->tlmm_gpio && i < panel->tlmm_gpio_count; i++) /* COS17_R8_W1B_DSI_PANEL_FIX */\n"
                "\t\t\tif (panel->tlmm_gpio[i].name &&\n"
                "\t\t\t    !strcmp(panel->tlmm_gpio[i].name, \"reset-gpio\"))\n"
                "\t\t\t\tgpio = &panel->tlmm_gpio[i];\n"
                "\n"
                "\t\tif (!gpio || gpio->size < (offset + sizeof(u32))) {\n"
                "\t\t\tDSI_ERR(\"reset gpio not found\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tio = ioremap(gpio->addr, gpio->size);\n"
                "\t\tif (!io)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\twritel_relaxed(0, io + offset);\n"
                "\t\tiounmap(io);\n",
            ),
            (
                "\tif (!panel || !panel->host || !panel->cur_mode)\n"
                "\t\treturn -EINVAL;\n"
                "\tops = panel->host->ops;\n"
                "\n"
                "\tmode = panel->cur_mode;\n"
                "\n"
                "\tcmds = mode->priv_info->cmd_sets[type].cmds;\n"
                "\tcount = mode->priv_info->cmd_sets[type].count;\n"
                "\tstate = mode->priv_info->cmd_sets[type].state;\n"
                "\tSDE_EVT32(type, state, count);\n"
                "\n"
                "\tif (count == 0) {\n",
                "\tif (!panel || !panel->host || !panel->cur_mode ||\n"
                "\t    !panel->cur_mode->priv_info || type >= DSI_CMD_SET_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\tops = panel->host->ops;\n"
                "\tif (!ops || !ops->transfer)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmode = panel->cur_mode;\n"
                "\n"
                "\tcmds = mode->priv_info->cmd_sets[type].cmds;\n"
                "\tcount = mode->priv_info->cmd_sets[type].count;\n"
                "\tstate = mode->priv_info->cmd_sets[type].state;\n"
                "\tSDE_EVT32(type, state, count);\n"
                "\n"
                "\tif (count == 0 || !cmds) {\n",
            ),
            (
                "\tif (panel->host_config.ext_bridge_mode)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tdevm_pinctrl_put(panel->pinctrl.pinctrl);\n"
                "\n"
                "\treturn rc;\n",
                "\tif (panel->host_config.ext_bridge_mode)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(panel->pinctrl.pinctrl)) {\n"
                "\t\tdevm_pinctrl_put(panel->pinctrl.pinctrl);\n"
                "\t\tpanel->pinctrl.pinctrl = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n",
            ),
            (
                "\tpanel->pinctrl.pinctrl = devm_pinctrl_get(panel->parent);\n"
                "\tif (IS_ERR_OR_NULL(panel->pinctrl.pinctrl)) {\n"
                "\t\trc = PTR_ERR(panel->pinctrl.pinctrl);\n"
                "\t\tDSI_ERR(\"failed to get pinctrl, rc=%d\\n\", rc);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tpanel->pinctrl.active = pinctrl_lookup_state(panel->pinctrl.pinctrl,\n"
                "\t\t\t\t\t\t       \"panel_active\");\n"
                "\tif (IS_ERR_OR_NULL(panel->pinctrl.active)) {\n"
                "\t\trc = PTR_ERR(panel->pinctrl.active);\n"
                "\t\tDSI_ERR(\"failed to get pinctrl active state, rc=%d\\n\", rc);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tpanel->pinctrl.suspend =\n"
                "\t\tpinctrl_lookup_state(panel->pinctrl.pinctrl, \"panel_suspend\");\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(panel->pinctrl.suspend)) {\n"
                "\t\trc = PTR_ERR(panel->pinctrl.suspend);\n"
                "\t\tDSI_ERR(\"failed to get pinctrl suspend state, rc=%d\\n\", rc);\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tpanel->pinctrl.pinctrl = devm_pinctrl_get(panel->parent);\n"
                "\tif (IS_ERR_OR_NULL(panel->pinctrl.pinctrl)) {\n"
                "\t\trc = panel->pinctrl.pinctrl ? PTR_ERR(panel->pinctrl.pinctrl) : -ENODEV;\n"
                "\t\tpanel->pinctrl.pinctrl = NULL;\n"
                "\t\tDSI_ERR(\"failed to get pinctrl, rc=%d\\n\", rc);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tpanel->pinctrl.active = pinctrl_lookup_state(panel->pinctrl.pinctrl,\n"
                "\t\t\t\t\t\t       \"panel_active\");\n"
                "\tif (IS_ERR_OR_NULL(panel->pinctrl.active)) {\n"
                "\t\trc = panel->pinctrl.active ? PTR_ERR(panel->pinctrl.active) : -EINVAL;\n"
                "\t\tpanel->pinctrl.active = NULL;\n"
                "\t\tDSI_ERR(\"failed to get pinctrl active state, rc=%d\\n\", rc);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tpanel->pinctrl.suspend =\n"
                "\t\tpinctrl_lookup_state(panel->pinctrl.pinctrl, \"panel_suspend\");\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(panel->pinctrl.suspend)) {\n"
                "\t\trc = panel->pinctrl.suspend ? PTR_ERR(panel->pinctrl.suspend) : -EINVAL;\n"
                "\t\tpanel->pinctrl.suspend = NULL;\n"
                "\t\tDSI_ERR(\"failed to get pinctrl suspend state, rc=%d\\n\", rc);\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\tperiod_ns = bl->pwm_period_usecs * NSEC_PER_USEC;\n"
                "\tduty = bl_lvl * period_ns;\n"
                "\tduty /= bl->bl_max_level;\n"
                "\n"
                "\trc = pwm_config(bl->pwm_bl, duty, period_ns);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] failed to change pwm config, rc=\\n\", panel->name,\n"
                "\t\t\trc);\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tif (!bl->bl_max_level)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tperiod_ns = bl->pwm_period_usecs * NSEC_PER_USEC;\n"
                "\tduty = div_u64((u64)bl_lvl * period_ns, bl->bl_max_level);\n"
                "\n"
                "\trc = pwm_config(bl->pwm_bl, duty, period_ns);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] failed to change pwm config, rc=%d\\n\", panel->name,\n"
                "\t\t\trc);\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "int dsi_panel_set_backlight(struct dsi_panel *panel, u32 bl_lvl)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_backlight_config *bl = &panel->bl_config;\n"
                "\n"
                "\tif (panel->host_config.ext_bridge_mode)\n",
                "int dsi_panel_set_backlight(struct dsi_panel *panel, u32 bl_lvl)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_backlight_config *bl;\n"
                "\n"
                "\tif (!panel)\n"
                "\t\treturn -EINVAL;\n"
                "\tbl = &panel->bl_config;\n"
                "\n"
                "\tif (panel->host_config.ext_bridge_mode)\n",
            ),
            (
                "\tcase DSI_BACKLIGHT_WLED:\n"
                "\t\trc = backlight_device_set_brightness(bl->raw_bd, bl_lvl);\n"
                "\t\tbreak;\n",
                "\tcase DSI_BACKLIGHT_WLED:\n"
                "\t\tif (!bl->raw_bd)\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\trc = backlight_device_set_brightness(bl->raw_bd, bl_lvl);\n"
                "\t\tbreak;\n",
            ),
            (
                "\tcase DSI_BACKLIGHT_WLED:\n"
                "\t\t/* Try to query the backlight level from the backlight device */\n"
                "\t\tif (bd->ops && bd->ops->get_brightness)\n"
                "\t\t\tcur_bl_level = bd->ops->get_brightness(bd);\n",
                "\tcase DSI_BACKLIGHT_WLED:\n"
                "\t\t/* Try to query the backlight level from the backlight device */\n"
                "\t\tif (bd && bd->ops && bd->ops->get_brightness)\n"
                "\t\t\tcur_bl_level = bd->ops->get_brightness(bd);\n",
            ),
            (
                "\tbl->pwm_bl = devm_of_pwm_get(panel->parent, panel->panel_of_node, NULL);\n"
                "\tif (IS_ERR_OR_NULL(bl->pwm_bl)) {\n"
                "\t\trc = PTR_ERR(bl->pwm_bl);\n"
                "\t\tDSI_ERR(\"[%s] failed to request pwm, rc=%d\\n\", panel->name,\n"
                "\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tbl->pwm_bl = devm_of_pwm_get(panel->parent, panel->panel_of_node, NULL);\n"
                "\tif (IS_ERR_OR_NULL(bl->pwm_bl)) {\n"
                "\t\trc = bl->pwm_bl ? PTR_ERR(bl->pwm_bl) : -ENODEV;\n"
                "\t\tbl->pwm_bl = NULL;\n"
                "\t\tDSI_ERR(\"[%s] failed to request pwm, rc=%d\\n\", panel->name,\n"
                "\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "static void dsi_panel_pwm_unregister(struct dsi_panel *panel)\n"
                "{\n"
                "\tstruct dsi_backlight_config *bl = &panel->bl_config;\n"
                "\n"
                "\tdevm_pwm_put(panel->parent, bl->pwm_bl);\n"
                "}\n",
                "static void dsi_panel_pwm_unregister(struct dsi_panel *panel)\n"
                "{\n"
                "\tstruct dsi_backlight_config *bl = &panel->bl_config;\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(bl->pwm_bl)) {\n"
                "\t\tdevm_pwm_put(panel->parent, bl->pwm_bl);\n"
                "\t\tbl->pwm_bl = NULL;\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\trc = utils->read_u32_array(utils->data,\n"
                "\t\t\t\"qcom,dsi-supported-qsync-min-fps-list\",\n"
                "\t\t\tqsync_caps->qsync_min_fps_list,\n"
                "\t\t\tqsync_caps->qsync_min_fps_list_len);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] Qsync min fps list parse failed\\n\", name);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\trc = utils->read_u32_array(utils->data,\n"
                "\t\t\t\"qcom,dsi-supported-qsync-min-fps-list\",\n"
                "\t\t\tqsync_caps->qsync_min_fps_list,\n"
                "\t\t\tqsync_caps->qsync_min_fps_list_len);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] Qsync min fps list parse failed\\n\", name);\n"
                "\t\tkfree(qsync_caps->qsync_min_fps_list);\n"
                "\t\tqsync_caps->qsync_min_fps_list = NULL;\n"
                "\t\tqsync_caps->qsync_min_fps_list_len = 0;\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\trc = utils->read_u32_array(utils->data, \"qcom,dsi-dyn-clk-list\",\n"
                "\t\t\tdyn_clk_caps->bit_clk_list,\n"
                "\t\t\tdyn_clk_caps->bit_clk_list_len);\n"
                "\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] failed to parse supported bit clk list\\n\", name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\trc = utils->read_u32_array(utils->data, \"qcom,dsi-dyn-clk-list\",\n"
                "\t\t\tdyn_clk_caps->bit_clk_list,\n"
                "\t\t\tdyn_clk_caps->bit_clk_list_len);\n"
                "\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] failed to parse supported bit clk list\\n\", name);\n"
                "\t\tkfree(dyn_clk_caps->bit_clk_list);\n"
                "\t\tdyn_clk_caps->bit_clk_list = NULL;\n"
                "\t\tdyn_clk_caps->bit_clk_list_len = 0;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\trc = utils->read_u32_array(utils->data,\n"
                "\t\t\t\"qcom,dsi-supported-dfps-list\",\n"
                "\t\t\tdfps_caps->dfps_list,\n"
                "\t\t\tdfps_caps->dfps_list_len);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] dfps refresh rate list parse failed\\n\", name);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\trc = utils->read_u32_array(utils->data,\n"
                "\t\t\t\"qcom,dsi-supported-dfps-list\",\n"
                "\t\t\tdfps_caps->dfps_list,\n"
                "\t\t\tdfps_caps->dfps_list_len);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] dfps refresh rate list parse failed\\n\", name);\n"
                "\t\tkfree(dfps_caps->dfps_list);\n"
                "\t\tdfps_caps->dfps_list = NULL;\n"
                "\t\tdfps_caps->dfps_list_len = 0;\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 0; i < count; i++) {\n"
                "\t\tu32 size;\n"
                "\n"
                "\t\tcmd[i].msg.type = data[0];\n"
                "\t\tcmd[i].last_command = (data[1] == 1);\n"
                "\t\tcmd[i].msg.channel = data[2];\n"
                "\t\tcmd[i].msg.flags |= data[3];\n"
                "\t\tcmd[i].msg.ctrl = 0;\n"
                "\t\tcmd[i].post_wait_ms = cmd[i].msg.wait_ms = data[4];\n"
                "\t\tcmd[i].msg.tx_len = ((data[5] << 8) | (data[6]));\n"
                "\n"
                "\t\tsize = cmd[i].msg.tx_len * sizeof(u8);\n"
                "\n"
                "\t\tpayload = kzalloc(size, GFP_KERNEL);\n"
                "\t\tif (!payload) {\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto error_free_payloads;\n"
                "\t\t}\n"
                "\n"
                "\t\tfor (j = 0; j < cmd[i].msg.tx_len; j++)\n"
                "\t\t\tpayload[j] = data[7 + j];\n"
                "\n"
                "\t\tcmd[i].msg.tx_buf = payload;\n"
                "\t\tdata += (7 + cmd[i].msg.tx_len);\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "error_free_payloads:\n"
                "\tfor (i = i - 1; i >= 0; i--) {\n"
                "\t\tcmd--;\n"
                "\t\tkfree(cmd->msg.tx_buf);\n"
                "\t}\n",
                "\tif (!data || (count && !cmd))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < count; i++) {\n"
                "\t\tu32 size;\n"
                "\n"
                "\t\tif (length < 7) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto error_free_payloads;\n"
                "\t\t}\n"
                "\n"
                "\t\tcmd[i].msg.type = data[0];\n"
                "\t\tcmd[i].last_command = (data[1] == 1);\n"
                "\t\tcmd[i].msg.channel = data[2];\n"
                "\t\tcmd[i].msg.flags |= data[3];\n"
                "\t\tcmd[i].msg.ctrl = 0;\n"
                "\t\tcmd[i].post_wait_ms = cmd[i].msg.wait_ms = data[4];\n"
                "\t\tcmd[i].msg.tx_len = (((u8)data[5] << 8) | ((u8)data[6]));\n"
                "\t\tif (cmd[i].msg.tx_len > (length - 7)) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto error_free_payloads;\n"
                "\t\t}\n"
                "\n"
                "\t\tsize = cmd[i].msg.tx_len * sizeof(u8);\n"
                "\n"
                "\t\tpayload = kzalloc(size, GFP_KERNEL);\n"
                "\t\tif (!payload) {\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto error_free_payloads;\n"
                "\t\t}\n"
                "\n"
                "\t\tfor (j = 0; j < cmd[i].msg.tx_len; j++)\n"
                "\t\t\tpayload[j] = data[7 + j];\n"
                "\n"
                "\t\tcmd[i].msg.tx_buf = payload;\n"
                "\t\tdata += (7 + cmd[i].msg.tx_len);\n"
                "\t\tlength -= (7 + cmd[i].msg.tx_len);\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "error_free_payloads:\n"
                "\tfor (i = i - 1; i >= 0; i--) {\n"
                "\t\tkfree(cmd[i].msg.tx_buf);\n"
                "\t\tcmd[i].msg.tx_buf = NULL;\n"
                "\t}\n",
            ),
            (
                "void dsi_panel_destroy_cmd_packets(struct dsi_panel_cmd_set *set)\n"
                "{\n"
                "\tu32 i = 0;\n"
                "\tstruct dsi_cmd_desc *cmd;\n"
                "\n"
                "\tfor (i = 0; i < set->count; i++) {\n"
                "\t\tcmd = &set->cmds[i];\n"
                "\t\tkfree(cmd->msg.tx_buf);\n"
                "\t}\n"
                "}\n"
                "\n"
                "void dsi_panel_dealloc_cmd_packets(struct dsi_panel_cmd_set *set)\n"
                "{\n"
                "\tkfree(set->cmds);\n"
                "}\n"
                "\n"
                "int dsi_panel_alloc_cmd_packets(struct dsi_panel_cmd_set *cmd,\n"
                "\t\t\t\t\tu32 packet_count)\n"
                "{\n"
                "\tu32 size;\n"
                "\n"
                "\tsize = packet_count * sizeof(*cmd->cmds);\n"
                "\tcmd->cmds = kzalloc(size, GFP_KERNEL);\n"
                "\tif (!cmd->cmds)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tcmd->count = packet_count;\n"
                "\treturn 0;\n"
                "}\n",
                "void dsi_panel_destroy_cmd_packets(struct dsi_panel_cmd_set *set)\n"
                "{\n"
                "\tu32 i = 0;\n"
                "\tstruct dsi_cmd_desc *cmd;\n"
                "\n"
                "\tif (!set || !set->cmds)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (i = 0; i < set->count; i++) {\n"
                "\t\tcmd = &set->cmds[i];\n"
                "\t\tkfree(cmd->msg.tx_buf);\n"
                "\t\tcmd->msg.tx_buf = NULL;\n"
                "\t}\n"
                "}\n"
                "\n"
                "void dsi_panel_dealloc_cmd_packets(struct dsi_panel_cmd_set *set)\n"
                "{\n"
                "\tif (!set)\n"
                "\t\treturn;\n"
                "\tkfree(set->cmds);\n"
                "\tset->cmds = NULL;\n"
                "\tset->count = 0;\n"
                "}\n"
                "\n"
                "int dsi_panel_alloc_cmd_packets(struct dsi_panel_cmd_set *cmd,\n"
                "\t\t\t\t\tu32 packet_count)\n"
                "{\n"
                "\tif (!cmd)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!packet_count) {\n"
                "\t\tcmd->cmds = NULL;\n"
                "\t\tcmd->count = 0;\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tcmd->cmds = kcalloc(packet_count, sizeof(*cmd->cmds), GFP_KERNEL);\n"
                "\tif (!cmd->cmds)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tcmd->count = packet_count;\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\t} else {\n"
                "\t\tDSI_ERR(\"[%s] command state unrecognized-%s\\n\",\n"
                "\t\t       cmd_set_state_map[type], state);\n"
                "\t\tgoto error_free_mem;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "error_free_mem:\n"
                "\tkfree(cmd->cmds);\n"
                "\tcmd->cmds = NULL;\n",
                "\t} else {\n"
                "\t\tDSI_ERR(\"[%s] command state unrecognized-%s\\n\",\n"
                "\t\t       cmd_set_state_map[type], state);\n"
                "\t\tdsi_panel_destroy_cmd_packets(cmd);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error_free_mem;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "error_free_mem:\n"
                "\tdsi_panel_dealloc_cmd_packets(cmd);\n",
            ),
            (
                "\tif (length & 0x1) {\n"
                "\t\tDSI_ERR(\"[%s] syntax error for dsi-reset-sequence\\n\",\n"
                "\t\t       panel->name);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tDSI_DEBUG(\"RESET SEQ LENGTH = %d\\n\", length);\n"
                "\tlength = length / sizeof(u32);\n",
                "\tDSI_DEBUG(\"RESET SEQ LENGTH = %d\\n\", length);\n"
                "\tlength = length / sizeof(u32);\n"
                "\tif (!length || (length & 0x1)) {\n"
                "\t\tDSI_ERR(\"[%s] syntax error for dsi-reset-sequence\\n\",\n"
                "\t\t       panel->name);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\tif (rc) {\n"
                "\t\tDSI_DEBUG(\"panel jitter not defined rc=%d\\n\", rc);\n"
                "\t} else {\n"
                "\t\tjitter_val = jitter[0];\n"
                "\t\tjitter_val = div_u64(jitter_val, jitter[1]);\n"
                "\t}\n",
                "\tif (rc || !jitter[1]) {\n"
                "\t\tDSI_DEBUG(\"panel jitter not defined rc=%d\\n\", rc);\n"
                "\t} else {\n"
                "\t\tjitter_val = jitter[0];\n"
                "\t\tjitter_val = div_u64(jitter_val, jitter[1]);\n"
                "\t}\n",
            ),
            (
                "\tdata = utils->get_property(utils->data,\n"
                "\t\t\t\"qcom,mdss-dsi-panel-phy-timings\", &len);\n"
                "\tif (!data) {\n",
                "\tlen = 0;\n"
                "\tdata = utils->get_property(utils->data,\n"
                "\t\t\t\"qcom,mdss-dsi-panel-phy-timings\", &len);\n"
                "\tif (!data || !len) {\n",
            ),
            (
                "\tintf_width = mode->timing.h_active;\n"
                "\tif (intf_width % priv_info->dsc.config.slice_width) {\n",
                "\tintf_width = mode->timing.h_active;\n"
                "\tif (!priv_info->dsc.config.slice_width ||\n"
                "\t    (intf_width % priv_info->dsc.config.slice_width)) {\n",
            ),
            (
                "\t} else if (!data || (data > 2)) {\n"
                "\t\tDSI_ERR(\"invalid dsc slice-per-pkt:%d\\n\", data);\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\t} else if (!data || (data > 2)) {\n"
                "\t\tDSI_ERR(\"invalid dsc slice-per-pkt:%d\\n\", data);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\t\tif ((priv_info->vdc.version_major != 0x1) &&\n"
                "\t\t\t\t((priv_info->vdc.version_minor\n"
                "\t\t\t\t  != 0x2))) {\n",
                "\t\tif ((priv_info->vdc.version_major != 0x1) ||\n"
                "\t\t\t\t(priv_info->vdc.version_minor != 0x2)) {\n",
            ),
            (
                "static void dsi_panel_esd_config_deinit(struct drm_panel_esd_config *esd_config)\n"
                "{\n"
                "\tkfree(esd_config->status_buf);\n"
                "\tkfree(esd_config->return_buf);\n"
                "\tkfree(esd_config->status_value);\n"
                "\tkfree(esd_config->status_valid_params);\n"
                "\tkfree(esd_config->status_cmds_rlen);\n"
                "\tkfree(esd_config->status_cmd.cmds);\n"
                "}\n",
                "static void dsi_panel_esd_config_deinit(struct drm_panel_esd_config *esd_config)\n"
                "{\n"
                "\tkfree(esd_config->status_buf);\n"
                "\tesd_config->status_buf = NULL;\n"
                "\tkfree(esd_config->return_buf);\n"
                "\tesd_config->return_buf = NULL;\n"
                "\tkfree(esd_config->status_value);\n"
                "\tesd_config->status_value = NULL;\n"
                "\tkfree(esd_config->status_valid_params);\n"
                "\tesd_config->status_valid_params = NULL;\n"
                "\tkfree(esd_config->status_cmds_rlen);\n"
                "\tesd_config->status_cmds_rlen = NULL;\n"
                "\tdsi_panel_destroy_cmd_packets(&esd_config->status_cmd);\n"
                "\tdsi_panel_dealloc_cmd_packets(&esd_config->status_cmd);\n"
                "\tdsi_panel_destroy_cmd_packets(&esd_config->offset_cmd);\n"
                "\tdsi_panel_dealloc_cmd_packets(&esd_config->offset_cmd);\n"
                "}\n",
            ),
            (
                "\tu32 tmp;\n"
                "\tu32 i, status_len, *lenp;\n",
                "\tu32 tmp = 0;\n"
                "\tu32 i, status_len, *lenp;\n",
            ),
            (
                "\tif (rc) {\n"
                "\t\tDSI_DEBUG(\"error reading panel status values\\n\");\n"
                "\t\tmemset(esd_config->status_value, 0,\n"
                "\t\t\t\tesd_config->groups * status_len);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "error4:\n"
                "\tkfree(esd_config->return_buf);\n"
                "error3:\n"
                "\tkfree(esd_config->status_value);\n"
                "error2:\n"
                "\tkfree(esd_config->status_valid_params);\n"
                "\tkfree(esd_config->status_cmds_rlen);\n"
                "error1:\n"
                "\tkfree(esd_config->status_cmd.cmds);\n"
                "error:\n"
                "\treturn rc;\n",
                "\tif (rc) {\n"
                "\t\tDSI_DEBUG(\"error reading panel status values\\n\");\n"
                "\t\tmemset(esd_config->status_value, 0,\n"
                "\t\t\t\tsizeof(u32) * esd_config->groups * status_len);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "error4:\n"
                "\tkfree(esd_config->return_buf);\n"
                "\tesd_config->return_buf = NULL;\n"
                "error3:\n"
                "\tkfree(esd_config->status_value);\n"
                "\tesd_config->status_value = NULL;\n"
                "error2:\n"
                "\tkfree(esd_config->status_valid_params);\n"
                "\tesd_config->status_valid_params = NULL;\n"
                "\tkfree(esd_config->status_cmds_rlen);\n"
                "\tesd_config->status_cmds_rlen = NULL;\n"
                "error1:\n"
                "\tdsi_panel_destroy_cmd_packets(&esd_config->status_cmd);\n"
                "\tdsi_panel_dealloc_cmd_packets(&esd_config->status_cmd);\n"
                "error:\n"
                "\tdsi_panel_destroy_cmd_packets(&esd_config->offset_cmd);\n"
                "\tdsi_panel_dealloc_cmd_packets(&esd_config->offset_cmd);\n"
                "\treturn rc;\n",
            ),
            (
                "error_vreg_put:\n"
                "\t(void)dsi_panel_vreg_put(panel);\n"
                "error:\n"
                "\tkfree(panel);\n"
                "\treturn ERR_PTR(rc);\n"
                "}\n"
                "\n"
                "void dsi_panel_put(struct dsi_panel *panel)\n"
                "{\n"
                "\tdrm_panel_remove(&panel->drm_panel);\n",
                "error_vreg_put:\n"
                "\t(void)dsi_panel_vreg_put(panel);\n"
                "error:\n"
                "\tdsi_panel_esd_config_deinit(&panel->esd_config);\n"
                "\tkfree(panel->tlmm_gpio);\n"
                "\tkfree(panel->dfps_caps.dfps_list);\n"
                "\tkfree(panel->dyn_clk_caps.bit_clk_list);\n"
                "\tkfree(panel->qsync_caps.qsync_min_fps_list);\n"
                "\tkfree(panel->reset_config.sequence);\n"
                "\tkfree(panel);\n"
                "\treturn ERR_PTR(rc);\n"
                "}\n"
                "\n"
                "void dsi_panel_put(struct dsi_panel *panel)\n"
                "{\n"
                "\tif (!panel)\n"
                "\t\treturn;\n"
                "\n"
                "\tdrm_panel_remove(&panel->drm_panel);\n",
            ),
            (
                "error_gpio_release:\n"
                "\t(void)dsi_panel_gpio_release(panel);\n"
                "error_pinctrl_deinit:\n"
                "\t(void)dsi_panel_pinctrl_deinit(panel);\n",
                "error_gpio_release:\n"
                "\t(void)panel->panel_ops.gpio_release(panel);\n"
                "error_pinctrl_deinit:\n"
                "\t(void)panel->panel_ops.pinctrl_deinit(panel);\n",
            ),
            (
                "\tkfree(panel->tlmm_gpio);\n"
                "\tpanel->host = NULL;\n",
                "\tkfree(panel->tlmm_gpio);\n"
                "\tpanel->tlmm_gpio = NULL;\n"
                "\tpanel->host = NULL;\n",
            ),
            (
                "\tconst char *compression;\n"
                "\tu32 *array = NULL, top_count, len, i;\n"
                "\tint rc = -EINVAL;\n",
                "\tconst char *compression;\n"
                "\tu32 *array = NULL, top_count, i;\n"
                "\tint len, rc = -EINVAL;\n",
            ),
            (
                "\ttimings_np = utils->get_child_by_name(utils->data,\n"
                "\t\t\t\"qcom,mdss-dsi-display-timings\");\n"
                "\tif (!timings_np && !panel->host_config.ext_bridge_mode) {\n"
                "\t\tDSI_ERR(\"no display timing nodes defined\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tcount = utils->get_child_count(timings_np);\n",
                "\ttimings_np = utils->get_child_by_name(utils->data,\n"
                "\t\t\t\"qcom,mdss-dsi-display-timings\");\n"
                "\tif (!timings_np && !panel->host_config.ext_bridge_mode) {\n"
                "\t\tDSI_ERR(\"no display timing nodes defined\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\tif (!timings_np)\n"
                "\t\tgoto error;\n"
                "\n"
                "\tcount = utils->get_child_count(timings_np);\n",
            ),
            (
                "\tpanel->num_display_modes = num_video_modes + num_cmd_modes;\n"
                "\n"
                "error:\n"
                "\treturn rc;\n",
                "\tpanel->num_display_modes = num_video_modes + num_cmd_modes;\n"
                "\n"
                "error:\n"
                "\tif (timings_np && utils->get_child_by_name == of_get_child_by_name)\n"
                "\t\tof_node_put(timings_np);\n"
                "\treturn rc;\n",
            ),
            (
                "void dsi_panel_put_mode(struct dsi_display_mode *mode)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tif (!mode->priv_info)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (i = 0; i < DSI_CMD_SET_MAX; i++) {\n"
                "\t\tdsi_panel_destroy_cmd_packets(&mode->priv_info->cmd_sets[i]);\n"
                "\t\tdsi_panel_dealloc_cmd_packets(&mode->priv_info->cmd_sets[i]);\n"
                "\t}\n"
                "\n"
                "\tkfree(mode->priv_info);\n"
                "}\n",
                "void dsi_panel_put_mode(struct dsi_display_mode *mode)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tif (!mode || !mode->priv_info)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (i = 0; i < DSI_CMD_SET_MAX; i++) {\n"
                "\t\tdsi_panel_destroy_cmd_packets(&mode->priv_info->cmd_sets[i]);\n"
                "\t\tdsi_panel_dealloc_cmd_packets(&mode->priv_info->cmd_sets[i]);\n"
                "\t}\n"
                "\n"
                "\tkfree(mode->priv_info->phy_timing_val);\n"
                "\tkfree(mode->priv_info);\n"
                "\tmode->priv_info = NULL;\n"
                "}\n",
            ),
            (
                "\tstruct msm_display_dsc_info *dsc = mode->timing.dsc;\n"
                "\tstruct dsi_mode_info *timing = &mode->timing;\n"
                "\tstruct dsi_display_mode *display_mode;\n"
                "\tu32 jitter_numer, jitter_denom, prefill_lines;\n"
                "\tu32 min_threshold_us, prefill_time_us, max_transfer_us, packet_overhead;\n"
                "\tu16 bpp;\n"
                "\n"
                "\t/* Packet overhead in bits,\n"
                "\t * DPHY: 4 bytes header + 2 bytes checksum + 1 byte dcs data command.\n"
                "\t * CPHY: 8 bytes header + 4 bytes checksum + 2 bytes SYNC +\n"
                "\t * 1 byte dcs data command.\n"
                "\t*/\n"
                "\tif (config->phy_type & DSI_PHY_TYPE_CPHY)\n"
                "\t\tpacket_overhead = 120;\n"
                "\telse\n"
                "\t\tpacket_overhead = 56;\n"
                "\n"
                "\tdisplay_mode = container_of(timing, struct dsi_display_mode, timing);\n"
                "\n"
                "\tjitter_numer = display_mode->priv_info->panel_jitter_numer;\n"
                "\tjitter_denom = display_mode->priv_info->panel_jitter_denom;\n"
                "\n"
                "\tframe_time_us = mult_frac(1000, 1000, (timing->refresh_rate));\n"
                "\n"
                "\tif (timing->refresh_rate >= 120)\n"
                "\t\tframe_threshold_us = HIGH_REFRESH_RATE_THRESHOLD_TIME_US;\n"
                "\n"
                "\tif (timing->dsc_enabled) {\n"
                "\t\tnslices = (timing->h_active)/(dsc->config.slice_width);\n",
                "\tstruct msm_display_dsc_info *dsc;\n"
                "\tstruct dsi_mode_info *timing;\n"
                "\tstruct dsi_display_mode *display_mode;\n"
                "\tu32 jitter_numer, jitter_denom, prefill_lines;\n"
                "\tu32 min_threshold_us, prefill_time_us, max_transfer_us, packet_overhead;\n"
                "\tu16 bpp;\n"
                "\n"
                "\tif (!config || !mode || !mode->priv_info)\n"
                "\t\treturn;\n"
                "\n"
                "\tdsc = mode->timing.dsc;\n"
                "\ttiming = &mode->timing;\n"
                "\tif (!timing->refresh_rate || !timing->v_active ||\n"
                "\t    !config->num_data_lanes || !config->bpp)\n"
                "\t\treturn;\n"
                "\n"
                "\t/* Packet overhead in bits,\n"
                "\t * DPHY: 4 bytes header + 2 bytes checksum + 1 byte dcs data command.\n"
                "\t * CPHY: 8 bytes header + 4 bytes checksum + 2 bytes SYNC +\n"
                "\t * 1 byte dcs data command.\n"
                "\t*/\n"
                "\tif (config->phy_type & DSI_PHY_TYPE_CPHY)\n"
                "\t\tpacket_overhead = 120;\n"
                "\telse\n"
                "\t\tpacket_overhead = 56;\n"
                "\n"
                "\tdisplay_mode = container_of(timing, struct dsi_display_mode, timing);\n"
                "\n"
                "\tjitter_numer = display_mode->priv_info->panel_jitter_numer;\n"
                "\tjitter_denom = display_mode->priv_info->panel_jitter_denom;\n"
                "\tif (!jitter_denom)\n"
                "\t\tjitter_denom = DEFAULT_PANEL_JITTER_DENOMINATOR;\n"
                "\n"
                "\tframe_time_us = mult_frac(1000, 1000, (timing->refresh_rate));\n"
                "\n"
                "\tif (timing->refresh_rate >= 120)\n"
                "\t\tframe_threshold_us = HIGH_REFRESH_RATE_THRESHOLD_TIME_US;\n"
                "\n"
                "\tif (timing->dsc_enabled) {\n"
                "\t\tif (!dsc || !dsc->config.slice_width)\n"
                "\t\t\treturn;\n"
                "\t\tnslices = (timing->h_active)/(dsc->config.slice_width);\n",
            ),
            (
                "\t} else if (mode->priv_info->mdp_transfer_time_us) {\n"
                "\t\tmax_transfer_us = frame_time_us - min_threshold_us;\n"
                "\t\tmode->priv_info->mdp_transfer_time_us = min(\n"
                "\t\t\t\tmode->priv_info->mdp_transfer_time_us,\n"
                "\t\t\t\tmax_transfer_us);\n"
                "\t\ttiming->dsi_transfer_time_us =\n"
                "\t\t\tmode->priv_info->mdp_transfer_time_us;\n"
                "\t} else {\n"
                "\t\tif (min_threshold_us > frame_threshold_us)\n"
                "\t\t\tframe_threshold_us = min_threshold_us;\n"
                "\n"
                "\t\ttiming->dsi_transfer_time_us = frame_time_us -\n"
                "\t\t\tframe_threshold_us;\n"
                "\t}\n"
                "\n"
                "\ttiming->mdp_transfer_time_us = timing->dsi_transfer_time_us;\n"
                "\n"
                "\t/* Force update mdp xfer time to hal,if clk and mdp xfer time is set */\n"
                "\tif (mode->priv_info->mdp_transfer_time_us && timing->clk_rate_hz) {\n"
                "\t\ttiming->mdp_transfer_time_us =\n"
                "\t\t\tmode->priv_info->mdp_transfer_time_us;\n"
                "\t}\n"
                "\n"
                "\t/* Calculate pclk_khz to update modeinfo */\n"
                "\tpclk_rate_hz =  min_bitclk_hz * frame_time_us;\n"
                "\tdo_div(pclk_rate_hz, timing->dsi_transfer_time_us);\n",
                "\t} else if (mode->priv_info->mdp_transfer_time_us) {\n"
                "\t\tmax_transfer_us = (frame_time_us > min_threshold_us) ?\n"
                "\t\t\t(frame_time_us - min_threshold_us) : 1;\n"
                "\t\tmode->priv_info->mdp_transfer_time_us = min(\n"
                "\t\t\t\tmode->priv_info->mdp_transfer_time_us,\n"
                "\t\t\t\tmax_transfer_us);\n"
                "\t\ttiming->dsi_transfer_time_us =\n"
                "\t\t\tmode->priv_info->mdp_transfer_time_us;\n"
                "\t} else {\n"
                "\t\tif (min_threshold_us > frame_threshold_us)\n"
                "\t\t\tframe_threshold_us = min_threshold_us;\n"
                "\n"
                "\t\ttiming->dsi_transfer_time_us = (frame_time_us > frame_threshold_us) ?\n"
                "\t\t\t(frame_time_us - frame_threshold_us) : 1;\n"
                "\t}\n"
                "\n"
                "\tif (!timing->dsi_transfer_time_us)\n"
                "\t\ttiming->dsi_transfer_time_us = 1;\n"
                "\n"
                "\ttiming->mdp_transfer_time_us = timing->dsi_transfer_time_us;\n"
                "\n"
                "\t/* Force update mdp xfer time to hal,if clk and mdp xfer time is set */\n"
                "\tif (mode->priv_info->mdp_transfer_time_us && timing->clk_rate_hz) {\n"
                "\t\ttiming->mdp_transfer_time_us =\n"
                "\t\t\tmode->priv_info->mdp_transfer_time_us;\n"
                "\t}\n"
                "\n"
                "\t/* Calculate pclk_khz to update modeinfo */\n"
                "\tpclk_rate_hz =  min_bitclk_hz * frame_time_us;\n"
                "\tdo_div(pclk_rate_hz, timing->dsi_transfer_time_us);\n",
            ),
            (
                "\tstruct device_node *timings_np, *child_np;\n"
                "\tstruct dsi_parser_utils *utils;\n",
                "\tstruct device_node *timings_np = NULL, *child_np;\n"
                "\tstruct dsi_parser_utils *utils;\n",
            ),
            (
                "\tmutex_lock(&panel->panel_lock);\n"
                "\tutils = &panel->utils;\n"
                "\n"
                "\tmode->priv_info = kzalloc(sizeof(*mode->priv_info), GFP_KERNEL);\n",
                "\tmutex_lock(&panel->panel_lock);\n"
                "\tutils = &panel->utils;\n"
                "\tutils_data = utils->data;\n"
                "\n"
                "\tmode->priv_info = kzalloc(sizeof(*mode->priv_info), GFP_KERNEL);\n",
            ),
            (
                "\tnum_timings = utils->get_child_count(timings_np);\n"
                "\tif (!num_timings || num_timings > DSI_MODE_MAX) {\n"
                "\t\tDSI_ERR(\"invalid count of timing nodes: %d\\n\", num_timings);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto parse_fail;\n"
                "\t}\n"
                "\n"
                "\tutils_data = utils->data;\n",
                "\tnum_timings = utils->get_child_count(timings_np);\n"
                "\tif (!num_timings || num_timings > DSI_MODE_MAX ||\n"
                "\t    index >= (u32)num_timings) {\n"
                "\t\tDSI_ERR(\"invalid count of timing nodes: %d\\n\", num_timings);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto parse_fail;\n"
                "\t}\n",
            ),
            (
                "\t\t\tcmds = prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_OFF].cmds;\n"
                "\t\t\tif (cmds) {\n"
                "\t\t\t\ttx_buf = (u8 *)cmds[2].msg.tx_buf;\n"
                "\t\t\t\tfor (i = 0 ; i < cmds[2].msg.tx_len-1; i ++){\n"
                "\t\t\t\t\ttx_buf[i+1] = panel->mi_cfg.demura_data[j*75 +i];\n"
                "\t\t\t\t\t//DSI_INFO(\"LUT%d: %d= %02x\\n\", j+1, i, tx_buf[i+1]);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tcmds = prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_OFF].cmds;\n"
                "\t\t\tif (cmds) {\n"
                "\t\t\t\ttx_buf = (u8 *)cmds[4].msg.tx_buf;\n"
                "\t\t\t\tfor (i = 0 ; i < cmds[4].msg.tx_len-1; i ++){\n"
                "\t\t\t\t\ttx_buf[i+1] = panel->mi_cfg.demura_data[(j+1)*75 +i];\n"
                "\t\t\t\t\t//DSI_INFO(\"LUT%d: %d= %02x\\n\", j+2, i, tx_buf[i+1]);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tcmds = prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_ON].cmds;\n"
                "\t\t\tif (cmds) {\n"
                "\t\t\t\ttx_buf = (u8 *)cmds[2].msg.tx_buf;\n"
                "\t\t\t\tfor (i = 0; i < cmds[2].msg.tx_len-1; i ++){\n"
                "\t\t\t\t\ttx_buf[i+1] = panel->mi_cfg.demura_data[(j+2)*75 +i];\n"
                "\t\t\t\t\t//DSI_INFO(\"LUT%d: %d= %02x\\n\", j+3, i, tx_buf[i+1]);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tcmds = prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_ON].cmds;\n"
                "\t\t\tif (cmds) {\n"
                "\t\t\t\ttx_buf = (u8 *)cmds[4].msg.tx_buf;\n"
                "\t\t\t\tfor (i = 0; i < cmds[4].msg.tx_len-1; i ++){\n"
                "\t\t\t\t\ttx_buf[i+1] = panel->mi_cfg.demura_data[(j+3)*75 +i];\n"
                "\t\t\t\t\t//DSI_INFO(\"LUT%d: %d= %02x\\n\", j+4, i, tx_buf[i+1]);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
                "\t\t\tcmds = prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_OFF].cmds;\n"
                "\t\t\tif (cmds && prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_OFF].count > 2 &&\n"
                "\t\t\t    cmds[2].msg.tx_buf && cmds[2].msg.tx_len > 1) {\n"
                "\t\t\t\ttx_buf = (u8 *)cmds[2].msg.tx_buf;\n"
                "\t\t\t\tfor (i = 0; i < cmds[2].msg.tx_len - 1 &&\n"
                "\t\t\t\t     (size_t)(j * 75 + i) < sizeof(panel->mi_cfg.demura_data); i++) {\n"
                "\t\t\t\t\ttx_buf[i + 1] = panel->mi_cfg.demura_data[j * 75 + i];\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tcmds = prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_OFF].cmds;\n"
                "\t\t\tif (cmds && prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_OFF].count > 4 &&\n"
                "\t\t\t    cmds[4].msg.tx_buf && cmds[4].msg.tx_len > 1) {\n"
                "\t\t\t\ttx_buf = (u8 *)cmds[4].msg.tx_buf;\n"
                "\t\t\t\tfor (i = 0; i < cmds[4].msg.tx_len - 1 &&\n"
                "\t\t\t\t     (size_t)((j + 1) * 75 + i) < sizeof(panel->mi_cfg.demura_data); i++) {\n"
                "\t\t\t\t\ttx_buf[i + 1] = panel->mi_cfg.demura_data[(j + 1) * 75 + i];\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tcmds = prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_ON].cmds;\n"
                "\t\t\tif (cmds && prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_ON].count > 2 &&\n"
                "\t\t\t    cmds[2].msg.tx_buf && cmds[2].msg.tx_len > 1) {\n"
                "\t\t\t\ttx_buf = (u8 *)cmds[2].msg.tx_buf;\n"
                "\t\t\t\tfor (i = 0; i < cmds[2].msg.tx_len - 1 &&\n"
                "\t\t\t\t     (size_t)((j + 2) * 75 + i) < sizeof(panel->mi_cfg.demura_data); i++) {\n"
                "\t\t\t\t\ttx_buf[i + 1] = panel->mi_cfg.demura_data[(j + 2) * 75 + i];\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tcmds = prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_ON].cmds;\n"
                "\t\t\tif (cmds && prv_info->cmd_sets[DSI_CMD_SET_MI_DEMURA_WHEN_DC_ON].count > 4 &&\n"
                "\t\t\t    cmds[4].msg.tx_buf && cmds[4].msg.tx_len > 1) {\n"
                "\t\t\t\ttx_buf = (u8 *)cmds[4].msg.tx_buf;\n"
                "\t\t\t\tfor (i = 0; i < cmds[4].msg.tx_len - 1 &&\n"
                "\t\t\t\t     (size_t)((j + 3) * 75 + i) < sizeof(panel->mi_cfg.demura_data); i++) {\n"
                "\t\t\t\t\ttx_buf[i + 1] = panel->mi_cfg.demura_data[(j + 3) * 75 + i];\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
            ),
            (
                "parse_fail:\n"
                "\tkfree(mode->priv_info);\n"
                "\tmode->priv_info = NULL;\n"
                "done:\n"
                "\tutils->data = utils_data;\n"
                "\tmutex_unlock(&panel->panel_lock);\n"
                "\treturn rc;\n",
                "parse_fail:\n"
                "\tdsi_panel_put_mode(mode);\n"
                "done:\n"
                "\tif (timings_np && utils->get_child_by_name == of_get_child_by_name)\n"
                "\t\tof_node_put(timings_np);\n"
                "\tutils->data = utils_data;\n"
                "\tmutex_unlock(&panel->panel_lock);\n"
                "\treturn rc;\n",
            ),
            (
                "int dsi_panel_get_host_cfg_for_mode(struct dsi_panel *panel,\n"
                "\t\t\t\t    struct dsi_display_mode *mode,\n"
                "\t\t\t\t    struct dsi_host_config *config)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_dyn_clk_caps *dyn_clk_caps = &panel->dyn_clk_caps;\n"
                "\n"
                "\tif (!panel || !mode || !config) {\n"
                "\t\tDSI_ERR(\"invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "int dsi_panel_get_host_cfg_for_mode(struct dsi_panel *panel,\n"
                "\t\t\t\t    struct dsi_display_mode *mode,\n"
                "\t\t\t\t    struct dsi_host_config *config)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_dyn_clk_caps *dyn_clk_caps;\n"
                "\n"
                "\tif (!panel || !mode || !mode->priv_info || !config) {\n"
                "\t\tDSI_ERR(\"invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tdyn_clk_caps = &panel->dyn_clk_caps;\n",
            ),
            (
                "\tif (!panel || !panel->cur_mode) {\n"
                "\t\tDSI_ERR(\"invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&panel->panel_lock);\n"
                "\n"
                "\tpriv_info = panel->cur_mode->priv_info;\n"
                "\n"
                "\tset = &priv_info->cmd_sets[DSI_CMD_SET_PPS];\n"
                "\n"
                "\tif (priv_info->dsc_enabled)\n"
                "\t\tdsi_dsc_create_pps_buf_cmd(&priv_info->dsc,\n"
                "\t\t\t\tpanel->dce_pps_cmd, 0,\n"
                "\t\t\t\tDSI_CMD_PPS_SIZE - DSI_CMD_PPS_HDR_SIZE);\n"
                "\telse if (priv_info->vdc_enabled)\n"
                "\t\tdsi_vdc_create_pps_buf_cmd(&priv_info->vdc,\n"
                "\t\t\t\tpanel->dce_pps_cmd, 0,\n"
                "\t\t\t\tDSI_CMD_PPS_SIZE - DSI_CMD_PPS_HDR_SIZE);\n"
                "\n"
                "\tif (priv_info->dsc_enabled || priv_info->vdc_enabled) {\n"
                "\t\trc = dsi_panel_create_cmd_packets(panel->dce_pps_cmd,\n"
                "\t\t\t\tDSI_CMD_PPS_SIZE, 1, set->cmds);\n",
                "\tif (!panel || !panel->cur_mode || !panel->cur_mode->priv_info) {\n"
                "\t\tDSI_ERR(\"invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&panel->panel_lock);\n"
                "\n"
                "\tpriv_info = panel->cur_mode->priv_info;\n"
                "\n"
                "\tset = &priv_info->cmd_sets[DSI_CMD_SET_PPS];\n"
                "\n"
                "\tif (priv_info->dsc_enabled)\n"
                "\t\tdsi_dsc_create_pps_buf_cmd(&priv_info->dsc,\n"
                "\t\t\t\tpanel->dce_pps_cmd, 0,\n"
                "\t\t\t\tDSI_CMD_PPS_SIZE - DSI_CMD_PPS_HDR_SIZE);\n"
                "\telse if (priv_info->vdc_enabled)\n"
                "\t\tdsi_vdc_create_pps_buf_cmd(&priv_info->vdc,\n"
                "\t\t\t\tpanel->dce_pps_cmd, 0,\n"
                "\t\t\t\tDSI_CMD_PPS_SIZE - DSI_CMD_PPS_HDR_SIZE);\n"
                "\n"
                "\tif (priv_info->dsc_enabled || priv_info->vdc_enabled) {\n"
                "\t\tif (!set->cmds) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\trc = dsi_panel_create_cmd_packets(panel->dce_pps_cmd,\n"
                "\t\t\t\tDSI_CMD_PPS_SIZE, 1, set->cmds);\n",
            ),
            (
                "error_free_mem:\n"
                "\tkfree(caset);\n"
                "\tkfree(paset);\n"
                "\tkfree(set->cmds);\n"
                "\n"
                "exit:\n",
                "error_free_mem:\n"
                "\tkfree(caset);\n"
                "\tkfree(paset);\n"
                "\tkfree(set->cmds);\n"
                "\tset->cmds = NULL;\n"
                "\tset->count = 0;\n"
                "\n"
                "exit:\n",
            ),
            (
                "\tif (!panel || !panel->cur_mode) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpriv_info = panel->cur_mode->priv_info;\n"
                "\tset = &priv_info->cmd_sets[DSI_CMD_SET_ROI];\n"
                "\n"
                "\trc = dsi_panel_roi_prepare_dcs_cmds(set, roi, ctrl_idx, true);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] failed to prepare DSI_CMD_SET_ROI cmds, rc=%d\\n\",\n"
                "\t\t\t\tpanel->name, rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tDSI_DEBUG(\"[%s] send roi x %d y %d w %d h %d\\n\", panel->name,\n"
                "\t\t\troi->x, roi->y, roi->w, roi->h);\n"
                "\tSDE_EVT32(roi->x, roi->y, roi->w, roi->h);\n"
                "\n"
                "\tmutex_lock(&panel->panel_lock);\n"
                "\n"
                "\trc = dsi_panel_tx_cmd_set(panel, DSI_CMD_SET_ROI);\n"
                "\tif (rc)\n"
                "\t\tDSI_ERR(\"[%s] failed to send DSI_CMD_SET_ROI cmds, rc=%d\\n\",\n"
                "\t\t\t\tpanel->name, rc);\n"
                "\n"
                "\tmutex_unlock(&panel->panel_lock);\n"
                "\n"
                "\tdsi_panel_destroy_cmd_packets(set);\n"
                "\tdsi_panel_dealloc_cmd_packets(set);\n",
                "\tif (!panel || !roi) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&panel->panel_lock);\n"
                "\tif (!panel->cur_mode || !panel->cur_mode->priv_info) {\n"
                "\t\tmutex_unlock(&panel->panel_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpriv_info = panel->cur_mode->priv_info;\n"
                "\tset = &priv_info->cmd_sets[DSI_CMD_SET_ROI];\n"
                "\n"
                "\trc = dsi_panel_roi_prepare_dcs_cmds(set, roi, ctrl_idx, true);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] failed to prepare DSI_CMD_SET_ROI cmds, rc=%d\\n\",\n"
                "\t\t\t\tpanel->name, rc);\n"
                "\t\tmutex_unlock(&panel->panel_lock);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tDSI_DEBUG(\"[%s] send roi x %d y %d w %d h %d\\n\", panel->name,\n"
                "\t\t\troi->x, roi->y, roi->w, roi->h);\n"
                "\tSDE_EVT32(roi->x, roi->y, roi->w, roi->h);\n"
                "\n"
                "\trc = dsi_panel_tx_cmd_set(panel, DSI_CMD_SET_ROI);\n"
                "\tif (rc)\n"
                "\t\tDSI_ERR(\"[%s] failed to send DSI_CMD_SET_ROI cmds, rc=%d\\n\",\n"
                "\t\t\t\tpanel->name, rc);\n"
                "\n"
                "\tdsi_panel_destroy_cmd_packets(set);\n"
                "\tdsi_panel_dealloc_cmd_packets(set);\n"
                "\tmutex_unlock(&panel->panel_lock);\n",
            ),
        ],
    )

    # =========================================================================
    # 19. techpack/display/msm/dsi/dsi_display.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/dsi/dsi_display.c",
        "/* COS17_R8_W1B_DSI_DISPLAY_FIX */",
        "dsi_display.c fix NULL/bounds/OOB/div-by-zero across cmd_prepare/cmd_transfer/alloc_tx/clocks_init/parse_dt/res_init/bind/unbind/probe/modes/qsync/dyn_clk/seamless/prepare/enable/unprepare",
        [
            (
                "\tif (!display) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tif (!strcmp(display->display_type, \"primary\")) {\n",
                "\tif (!display || !display->display_type) { /* COS17_R8_W1B_DSI_DISPLAY_FIX */\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tif (!strcmp(display->display_type, \"primary\")) {\n",
            ),
            (
                "\tif (!display) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (display->panel->host_config.force_hs_clk_lane) {\n"
                "\t\tDSI_DEBUG(\"no dsi clock gating for continuous clock mode\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tmctrl = &display->ctrl[display->clk_master_idx];\n"
                "\tif (!mctrl) {\n",
                "\tif (!display || !display->panel ||\n"
                "\t    display->clk_master_idx >= MAX_DSI_CTRLS_PER_DISPLAY) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (display->panel->host_config.force_hs_clk_lane) {\n"
                "\t\tDSI_DEBUG(\"no dsi clock gating for continuous clock mode\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tmctrl = &display->ctrl[display->clk_master_idx];\n"
                "\tif (!mctrl->ctrl) {\n",
            ),
            (
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tctrl = &display->ctrl[i];\n"
                "\t\tif (!ctrl)\n"
                "\t\t\tcontinue;\n"
                "\t\tctrl->ctrl->esd_check_underway = enable;\n"
                "\t}\n",
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tctrl = &display->ctrl[i];\n"
                "\t\tif (!ctrl->ctrl)\n"
                "\t\t\tcontinue;\n"
                "\t\tctrl->ctrl->esd_check_underway = enable;\n"
                "\t}\n",
            ),
            (
                "int dsi_display_cmd_engine_enable(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tint i;\n"
                "\tstruct dsi_display_ctrl *m_ctrl, *ctrl;\n"
                "\tbool skip_op = is_skip_op_required(display);\n"
                "\n"
                "\tm_ctrl = &display->ctrl[display->cmd_master_idx];\n"
                "\tmutex_lock(&m_ctrl->ctrl->ctrl_lock);\n",
                "int dsi_display_cmd_engine_enable(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tint i;\n"
                "\tstruct dsi_display_ctrl *m_ctrl, *ctrl;\n"
                "\tbool skip_op = is_skip_op_required(display);\n"
                "\n"
                "\tif (!display || display->cmd_master_idx >= MAX_DSI_CTRLS_PER_DISPLAY)\n"
                "\t\treturn -EINVAL;\n"
                "\tm_ctrl = &display->ctrl[display->cmd_master_idx];\n"
                "\tif (!m_ctrl->ctrl)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&m_ctrl->ctrl->ctrl_lock);\n",
            ),
            (
                "int dsi_display_cmd_engine_disable(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tint i;\n"
                "\tstruct dsi_display_ctrl *m_ctrl, *ctrl;\n"
                "\tbool skip_op = is_skip_op_required(display);\n"
                "\n"
                "\tm_ctrl = &display->ctrl[display->cmd_master_idx];\n"
                "\tmutex_lock(&m_ctrl->ctrl->ctrl_lock);\n",
                "int dsi_display_cmd_engine_disable(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tint i;\n"
                "\tstruct dsi_display_ctrl *m_ctrl, *ctrl;\n"
                "\tbool skip_op = is_skip_op_required(display);\n"
                "\n"
                "\tif (!display || display->cmd_master_idx >= MAX_DSI_CTRLS_PER_DISPLAY)\n"
                "\t\treturn -EINVAL;\n"
                "\tm_ctrl = &display->ctrl[display->cmd_master_idx];\n"
                "\tif (!m_ctrl->ctrl)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&m_ctrl->ctrl->ctrl_lock);\n",
            ),
            (
                "\tdisplay = (struct dsi_display *)cb_data;\n"
                "\n"
                "\t/*\n"
                "\t * acquire panel_lock to make sure no commands are in-progress\n"
                "\t * while detaching the non-secure context banks\n"
                "\t */\n"
                "\tdsi_panel_acquire_panel_lock(display->panel);\n",
                "\tdisplay = (struct dsi_display *)cb_data;\n"
                "\tif (!display->panel || !display->tx_cmd_buf)\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n"
                "\t * acquire panel_lock to make sure no commands are in-progress\n"
                "\t * while detaching the non-secure context banks\n"
                "\t */\n"
                "\tdsi_panel_acquire_panel_lock(display->panel);\n",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(display->vaddr)) {\n"
                "\t\t\tDSI_ERR(\"failed to get va rc %d\\n\", rc);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tdisplay_for_each_ctrl(cnt, display) {\n"
                "\t\tdisplay_ctrl = &display->ctrl[cnt];\n"
                "\t\tdisplay_ctrl->ctrl->cmd_buffer_size = display->cmd_buffer_size;\n",
                "\t\tif (IS_ERR_OR_NULL(display->vaddr)) {\n"
                "\t\t\tDSI_ERR(\"failed to get va rc %d\\n\", rc);\n"
                "\t\t\tdisplay->vaddr = NULL;\n"
                "\t\t\tmsm_gem_put_iova(display->tx_cmd_buf, display->aspace);\n"
                "\t\t\tdisplay->cmd_buffer_iova = 0;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tdisplay_for_each_ctrl(cnt, display) {\n"
                "\t\tdisplay_ctrl = &display->ctrl[cnt];\n"
                "\t\tif (!display_ctrl->ctrl)\n"
                "\t\t\tcontinue;\n"
                "\t\tdisplay_ctrl->ctrl->cmd_buffer_size = display->cmd_buffer_size;\n",
            ),
            (
                "static void dsi_display_change_te_irq_status(struct dsi_display *display,\n"
                "\t\t\t\t\tbool enable)\n"
                "{\n"
                "\tif (!display) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* Handle unbalanced irq enable/disable calls */\n"
                "\tif (enable && !display->is_te_irq_enabled) {\n"
                "\t\tenable_irq(gpio_to_irq(display->disp_te_gpio));\n"
                "\t\tdisplay->is_te_irq_enabled = true;\n"
                "\t} else if (!enable && display->is_te_irq_enabled) {\n"
                "\t\tdisable_irq(gpio_to_irq(display->disp_te_gpio));\n"
                "\t\tdisplay->is_te_irq_enabled = false;\n"
                "\t}\n"
                "}\n"
                "\n"
                "static void dsi_display_register_te_irq(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct platform_device *pdev;\n"
                "\tstruct device *dev;\n"
                "\tunsigned int te_irq;\n"
                "\n"
                "\tpdev = display->pdev;\n"
                "\tif (!pdev) {\n"
                "\t\tDSI_ERR(\"invalid platform device\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tdev = &pdev->dev;\n"
                "\tif (!dev) {\n"
                "\t\tDSI_ERR(\"invalid device\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (display->trusted_vm_env) {\n"
                "\t\tDSI_INFO(\"GPIO's are not enabled in trusted VM\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!gpio_is_valid(display->disp_te_gpio)) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tinit_completion(&display->esd_te_gate);\n"
                "\tte_irq = gpio_to_irq(display->disp_te_gpio);\n",
                "static void dsi_display_change_te_irq_status(struct dsi_display *display,\n"
                "\t\t\t\t\tbool enable)\n"
                "{\n"
                "\tint te_irq;\n"
                "\n"
                "\tif (!display || !gpio_is_valid(display->disp_te_gpio)) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tte_irq = gpio_to_irq(display->disp_te_gpio);\n"
                "\tif (te_irq < 0)\n"
                "\t\treturn;\n"
                "\n"
                "\t/* Handle unbalanced irq enable/disable calls */\n"
                "\tif (enable && !display->is_te_irq_enabled) {\n"
                "\t\tenable_irq(te_irq);\n"
                "\t\tdisplay->is_te_irq_enabled = true;\n"
                "\t} else if (!enable && display->is_te_irq_enabled) {\n"
                "\t\tdisable_irq(te_irq);\n"
                "\t\tdisplay->is_te_irq_enabled = false;\n"
                "\t}\n"
                "}\n"
                "\n"
                "static void dsi_display_register_te_irq(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct platform_device *pdev;\n"
                "\tstruct device *dev;\n"
                "\tint te_irq;\n"
                "\n"
                "\tif (!display)\n"
                "\t\treturn;\n"
                "\n"
                "\tpdev = display->pdev;\n"
                "\tif (!pdev) {\n"
                "\t\tDSI_ERR(\"invalid platform device\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tdev = &pdev->dev;\n"
                "\n"
                "\tif (display->trusted_vm_env) {\n"
                "\t\tDSI_INFO(\"GPIO's are not enabled in trusted VM\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!gpio_is_valid(display->disp_te_gpio)) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tinit_completion(&display->esd_te_gate);\n"
                "\tte_irq = gpio_to_irq(display->disp_te_gpio);\n"
                "\tif (te_irq < 0) {\n"
                "\t\trc = te_irq;\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\tif (display->panel->esd_config.status_mode == ESD_MODE_PANEL_TE)\n"
                "\t\tdisplay->panel->esd_config.esd_enabled = false;\n",
                "\tif (display->panel &&\n"
                "\t    display->panel->esd_config.status_mode == ESD_MODE_PANEL_TE)\n"
                "\t\tdisplay->panel->esd_config.esd_enabled = false;\n",
            ),
            (
                "\tif ((display->tx_cmd_buf) == NULL) {\n"
                "\t\tDSI_ERR(\"Failed to allocate cmd tx buf memory\\n\");\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdisplay->cmd_buffer_size = SZ_4K;\n"
                "\n"
                "\tdisplay->aspace = msm_gem_smmu_address_space_get(\n"
                "\t\t\tdisplay->drm_dev, MSM_SMMU_DOMAIN_UNSECURE);\n"
                "\n"
                "\tif (PTR_ERR(display->aspace) == -ENODEV) {\n"
                "\t\tdisplay->aspace = NULL;\n"
                "\t\tDSI_DEBUG(\"IOMMU not present, relying on VRAM\\n\");\n"
                "\t} else if (IS_ERR_OR_NULL(display->aspace)) {\n"
                "\t\trc = PTR_ERR(display->aspace);\n"
                "\t\tdisplay->aspace = NULL;\n"
                "\t\tDSI_ERR(\"failed to get aspace %d\\n\", rc);\n"
                "\t\tgoto free_gem;\n"
                "\t} else if (display->aspace) {\n"
                "\t\t/* register to aspace */\n"
                "\t\trc = msm_gem_address_space_register_cb(display->aspace,\n"
                "\t\t\t\tdsi_display_aspace_cb_locked, (void *)display);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"failed to register callback %d\\n\", rc);\n"
                "\t\t\tgoto free_gem;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\trc = msm_gem_get_iova(display->tx_cmd_buf, display->aspace,\n"
                "\t\t\t\t&(display->cmd_buffer_iova));\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to get the iova rc %d\\n\", rc);\n"
                "\t\tgoto free_aspace_cb;\n"
                "\t}\n"
                "\n"
                "\tdisplay->vaddr =\n"
                "\t\t(void *) msm_gem_get_vaddr(display->tx_cmd_buf);\n"
                "\tif (IS_ERR_OR_NULL(display->vaddr)) {\n"
                "\t\tDSI_ERR(\"failed to get va rc %d\\n\", rc);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto put_iova;\n"
                "\t}\n"
                "\n"
                "\tdisplay_for_each_ctrl(cnt, display) {\n"
                "\t\tdisplay_ctrl = &display->ctrl[cnt];\n"
                "\t\tdisplay_ctrl->ctrl->cmd_buffer_size = SZ_4K;\n"
                "\t\tdisplay_ctrl->ctrl->cmd_buffer_iova =\n"
                "\t\t\t\t\tdisplay->cmd_buffer_iova;\n"
                "\t\tdisplay_ctrl->ctrl->vaddr = display->vaddr;\n"
                "\t\tdisplay_ctrl->ctrl->tx_cmd_buf = display->tx_cmd_buf;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "\n"
                "put_iova:\n"
                "\tmsm_gem_put_iova(display->tx_cmd_buf, display->aspace);\n"
                "free_aspace_cb:\n"
                "\tmsm_gem_address_space_unregister_cb(display->aspace,\n"
                "\t\t\tdsi_display_aspace_cb_locked, display);\n"
                "free_gem:\n"
                "\tmutex_lock(&display->drm_dev->struct_mutex);\n"
                "\tmsm_gem_free_object(display->tx_cmd_buf);\n"
                "\tmutex_unlock(&display->drm_dev->struct_mutex);\n",
                "\tif (IS_ERR_OR_NULL(display->tx_cmd_buf)) {\n"
                "\t\tDSI_ERR(\"Failed to allocate cmd tx buf memory\\n\");\n"
                "\t\trc = display->tx_cmd_buf ? PTR_ERR(display->tx_cmd_buf) : -ENOMEM;\n"
                "\t\tdisplay->tx_cmd_buf = NULL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdisplay->cmd_buffer_size = SZ_4K;\n"
                "\n"
                "\tdisplay->aspace = msm_gem_smmu_address_space_get(\n"
                "\t\t\tdisplay->drm_dev, MSM_SMMU_DOMAIN_UNSECURE);\n"
                "\n"
                "\tif (PTR_ERR(display->aspace) == -ENODEV) {\n"
                "\t\tdisplay->aspace = NULL;\n"
                "\t\tDSI_DEBUG(\"IOMMU not present, relying on VRAM\\n\");\n"
                "\t} else if (IS_ERR_OR_NULL(display->aspace)) {\n"
                "\t\trc = display->aspace ? PTR_ERR(display->aspace) : -ENOMEM;\n"
                "\t\tdisplay->aspace = NULL;\n"
                "\t\tDSI_ERR(\"failed to get aspace %d\\n\", rc);\n"
                "\t\tgoto free_gem;\n"
                "\t} else if (display->aspace) {\n"
                "\t\t/* register to aspace */\n"
                "\t\trc = msm_gem_address_space_register_cb(display->aspace,\n"
                "\t\t\t\tdsi_display_aspace_cb_locked, (void *)display);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"failed to register callback %d\\n\", rc);\n"
                "\t\t\tgoto free_gem;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\trc = msm_gem_get_iova(display->tx_cmd_buf, display->aspace,\n"
                "\t\t\t\t&(display->cmd_buffer_iova));\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to get the iova rc %d\\n\", rc);\n"
                "\t\tgoto free_aspace_cb;\n"
                "\t}\n"
                "\n"
                "\tdisplay->vaddr =\n"
                "\t\t(void *) msm_gem_get_vaddr(display->tx_cmd_buf);\n"
                "\tif (IS_ERR_OR_NULL(display->vaddr)) {\n"
                "\t\tDSI_ERR(\"failed to get va rc %d\\n\", rc);\n"
                "\t\tdisplay->vaddr = NULL;\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto put_iova;\n"
                "\t}\n"
                "\n"
                "\tdisplay_for_each_ctrl(cnt, display) {\n"
                "\t\tdisplay_ctrl = &display->ctrl[cnt];\n"
                "\t\tif (!display_ctrl->ctrl)\n"
                "\t\t\tcontinue;\n"
                "\t\tdisplay_ctrl->ctrl->cmd_buffer_size = SZ_4K;\n"
                "\t\tdisplay_ctrl->ctrl->cmd_buffer_iova =\n"
                "\t\t\t\t\tdisplay->cmd_buffer_iova;\n"
                "\t\tdisplay_ctrl->ctrl->vaddr = display->vaddr;\n"
                "\t\tdisplay_ctrl->ctrl->tx_cmd_buf = display->tx_cmd_buf;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "\n"
                "put_iova:\n"
                "\tmsm_gem_put_iova(display->tx_cmd_buf, display->aspace);\n"
                "\tdisplay->cmd_buffer_iova = 0;\n"
                "free_aspace_cb:\n"
                "\tif (display->aspace)\n"
                "\t\tmsm_gem_address_space_unregister_cb(display->aspace,\n"
                "\t\t\t\tdsi_display_aspace_cb_locked, display);\n"
                "free_gem:\n"
                "\tmutex_lock(&display->drm_dev->struct_mutex);\n"
                "\tmsm_gem_free_object(display->tx_cmd_buf);\n"
                "\tmutex_unlock(&display->drm_dev->struct_mutex);\n"
                "\tdisplay->tx_cmd_buf = NULL;\n",
            ),
            (
                "\tlenp = config->status_valid_params ?: config->status_cmds_rlen;\n"
                "\tcount = config->status_cmd.count;\n"
                "\n"
                "\tfor (i = 0; i < count; i++)\n",
                "\tlenp = config->status_valid_params ?: config->status_cmds_rlen;\n"
                "\tcount = config->status_cmd.count;\n"
                "\tif (!lenp || !config->return_buf || !config->status_value)\n"
                "\t\treturn false;\n"
                "\n"
                "\tfor (i = 0; i < count; i++)\n",
            ),
            (
                "\tlenp = config->status_valid_params ?: config->status_cmds_rlen;\n"
                "\tcount = config->status_cmd.count;\n"
                "\tcmds = config->status_cmd.cmds;\n"
                "\tflags |= (DSI_CTRL_CMD_FETCH_MEMORY | DSI_CTRL_CMD_READ);\n",
                "\tlenp = config->status_valid_params ?: config->status_cmds_rlen;\n"
                "\tcount = config->status_cmd.count;\n"
                "\tcmds = config->status_cmd.cmds;\n"
                "\tif (!lenp || !cmds || !config->status_buf ||\n"
                "\t    !config->return_buf || !config->status_cmds_rlen)\n"
                "\t\treturn -EINVAL;\n"
                "\tflags |= (DSI_CTRL_CMD_FETCH_MEMORY | DSI_CTRL_CMD_READ);\n",
            ),
            (
                "\t\tmemcpy(config->return_buf + start,\n"
                "\t\t\tconfig->status_buf, lenp[i]);\n"
                "\t\tstart += lenp[i];\n",
                "\t\tif (lenp[i] < 0 || lenp[i] > SZ_4K)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tmemcpy(config->return_buf + start,\n"
                "\t\t\tconfig->status_buf, lenp[i]);\n"
                "\t\tstart += lenp[i];\n",
            ),
            (
                "static int dsi_display_cmd_prepare(const char *cmd_buf, u32 cmd_buf_len,\n"
                "\t\tstruct dsi_cmd_desc *cmd, u8 *payload, u32 payload_len)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tmemset(cmd, 0x00, sizeof(*cmd));\n"
                "\tcmd->msg.type = cmd_buf[0];\n"
                "\tcmd->last_command = (cmd_buf[1] == 1);\n"
                "\tcmd->msg.channel = cmd_buf[2];\n"
                "\tcmd->msg.flags = cmd_buf[3];\n"
                "\tcmd->msg.ctrl = 0;\n"
                "\tcmd->post_wait_ms = cmd->msg.wait_ms = cmd_buf[4];\n"
                "\tcmd->msg.tx_len = ((cmd_buf[5] << 8) | (cmd_buf[6]));\n"
                "\n"
                "\tif (cmd->msg.tx_len > payload_len) {\n",
                "static int dsi_display_cmd_prepare(const char *cmd_buf, u32 cmd_buf_len,\n"
                "\t\tstruct dsi_cmd_desc *cmd, u8 *payload, u32 payload_len)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tif (!cmd_buf || !cmd || !payload || cmd_buf_len < 7)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmemset(cmd, 0x00, sizeof(*cmd));\n"
                "\tcmd->msg.type = cmd_buf[0];\n"
                "\tcmd->last_command = (cmd_buf[1] == 1);\n"
                "\tcmd->msg.channel = cmd_buf[2];\n"
                "\tcmd->msg.flags = cmd_buf[3];\n"
                "\tcmd->msg.ctrl = 0;\n"
                "\tcmd->post_wait_ms = cmd->msg.wait_ms = cmd_buf[4];\n"
                "\tcmd->msg.tx_len = (((u8)cmd_buf[5] << 8) | ((u8)cmd_buf[6]));\n"
                "\n"
                "\tif (cmd->msg.tx_len > payload_len ||\n"
                "\t    cmd->msg.tx_len > (cmd_buf_len - 7)) {\n",
            ),
            (
                "\tif (!dsi_display || !cmd_buf) {\n"
                "\t\tDSI_ERR(\"[DSI] invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tSDE_EVT32(dsi_display->tx_cmd_buf_ndx, cmd_buf_len);\n"
                "\tDSI_DEBUG(\"[DSI] Display command transfer\\n\");\n",
                "\tif (!dsi_display || !dsi_display->panel || !cmd_buf ||\n"
                "\t    cmd_buf_len < 4 || cmd_buf_len > SZ_4K) {\n"
                "\t\tDSI_ERR(\"[DSI] invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tSDE_EVT32(dsi_display->tx_cmd_buf_ndx, cmd_buf_len);\n"
                "\tDSI_DEBUG(\"[DSI] Display command transfer\\n\");\n",
            ),
            (
                "\tif (dsi_display->panel->panel_mode == DSI_OP_CMD_MODE) {\n"
                "\t\tif ((dsi_display->tx_cmd_buf_ndx + cmd_buf_len) > SZ_4K) {\n"
                "\t\t\tmemset(dbgfs_tx_cmd_buf, 0, SZ_4K);\n"
                "\t\t\tdsi_display->tx_cmd_buf_ndx = 0;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tif ((dsi_display->tx_cmd_buf_ndx + cmd_buf_len) > SZ_2K) {\n"
                "\t\t\tmemset(dbgfs_tx_cmd_buf, 0, SZ_4K);\n"
                "\t\t\tdsi_display->tx_cmd_buf_ndx = 0;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmemcpy(&dbgfs_tx_cmd_buf[dsi_display->tx_cmd_buf_ndx], cmd_buf,\n"
                "\t\t\tcmd_buf_len);\n"
                "\tdsi_display->tx_cmd_buf_ndx += cmd_buf_len;\n"
                "\tif (transfer) {\n"
                "\t\tstruct dsi_cmd_desc *cmds;\n"
                "\n"
                "\t\tset = &dsi_display->cmd_set;\n"
                "\t\tset->count = 0;\n"
                "\t\tdsi_panel_get_cmd_pkt_count(dbgfs_tx_cmd_buf,\n"
                "\t\t\t\tdsi_display->tx_cmd_buf_ndx, &cnt);\n"
                "\t\tdsi_panel_alloc_cmd_packets(set, cnt);\n"
                "\t\tdsi_panel_create_cmd_packets(dbgfs_tx_cmd_buf,\n"
                "\t\t\t\tdsi_display->tx_cmd_buf_ndx, cnt, set->cmds);\n"
                "\t\tcmds = set->cmds;\n"
                "\t\tdsi_display->tx_cmd_buf_ndx = 0;\n"
                "\n"
                "\t\tfor (i = 0; i < cnt; i++) {\n",
                "\tif (dsi_display->tx_cmd_buf_ndx < 0 ||\n"
                "\t    dsi_display->tx_cmd_buf_ndx > SZ_4K)\n"
                "\t\tdsi_display->tx_cmd_buf_ndx = 0;\n"
                "\n"
                "\tif (dsi_display->panel->panel_mode == DSI_OP_CMD_MODE) {\n"
                "\t\tif (cmd_buf_len > (SZ_4K - dsi_display->tx_cmd_buf_ndx)) {\n"
                "\t\t\tmemset(dbgfs_tx_cmd_buf, 0, SZ_4K);\n"
                "\t\t\tdsi_display->tx_cmd_buf_ndx = 0;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tif (cmd_buf_len > SZ_2K) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tif (dsi_display->tx_cmd_buf_ndx > SZ_2K ||\n"
                "\t\t    cmd_buf_len > (SZ_2K - dsi_display->tx_cmd_buf_ndx)) {\n"
                "\t\t\tmemset(dbgfs_tx_cmd_buf, 0, SZ_4K);\n"
                "\t\t\tdsi_display->tx_cmd_buf_ndx = 0;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmemcpy(&dbgfs_tx_cmd_buf[dsi_display->tx_cmd_buf_ndx], cmd_buf,\n"
                "\t\t\tcmd_buf_len);\n"
                "\tdsi_display->tx_cmd_buf_ndx += cmd_buf_len;\n"
                "\tif (transfer) {\n"
                "\t\tstruct dsi_cmd_desc *cmds;\n"
                "\n"
                "\t\tset = &dsi_display->cmd_set;\n"
                "\t\tset->count = 0;\n"
                "\t\trc = dsi_panel_get_cmd_pkt_count(dbgfs_tx_cmd_buf,\n"
                "\t\t\t\tdsi_display->tx_cmd_buf_ndx, &cnt);\n"
                "\t\tif (rc || cnt <= 0) {\n"
                "\t\t\tdsi_display->tx_cmd_buf_ndx = 0;\n"
                "\t\t\tmemset(dbgfs_tx_cmd_buf, 0, SZ_4K);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\trc = dsi_panel_alloc_cmd_packets(set, cnt);\n"
                "\t\tif (rc) {\n"
                "\t\t\tdsi_display->tx_cmd_buf_ndx = 0;\n"
                "\t\t\tmemset(dbgfs_tx_cmd_buf, 0, SZ_4K);\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\trc = dsi_panel_create_cmd_packets(dbgfs_tx_cmd_buf,\n"
                "\t\t\t\tdsi_display->tx_cmd_buf_ndx, cnt, set->cmds);\n"
                "\t\tdsi_display->tx_cmd_buf_ndx = 0;\n"
                "\t\tif (rc || !set->cmds || !dsi_display->host.ops ||\n"
                "\t\t    !dsi_display->host.ops->transfer) {\n"
                "\t\t\tmemset(dbgfs_tx_cmd_buf, 0, SZ_4K);\n"
                "\t\t\tdsi_panel_destroy_cmd_packets(set);\n"
                "\t\t\tdsi_panel_dealloc_cmd_packets(set);\n"
                "\t\t\trc = rc ? rc : -EINVAL;\n"
                "\t\t\tgoto end;\n"
                "\t\t}\n"
                "\t\tcmds = set->cmds;\n"
                "\n"
                "\t\tfor (i = 0; i < cnt; i++) {\n",
            ),
            (
                "\tif (!display || !display->panel->host_config.force_hs_clk_lane)\n"
                "\t\treturn;\n"
                "\n"
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tctrl = &display->ctrl[i];\n"
                "\n"
                "\t\t/*\n",
                "\tif (!display || !display->panel ||\n"
                "\t    !display->panel->host_config.force_hs_clk_lane)\n"
                "\t\treturn;\n"
                "\n"
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tctrl = &display->ctrl[i];\n"
                "\t\tif (!ctrl->phy || !ctrl->ctrl)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/*\n",
            ),
            (
                "static int dsi_display_phy_power_on(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tint i;\n"
                "\tstruct dsi_display_ctrl *ctrl;\n"
                "\n"
                "\t/* Sequence does not matter for split dsi usecases */\n"
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tctrl = &display->ctrl[i];\n"
                "\t\tif (!ctrl->ctrl)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\trc = dsi_phy_set_power_state(ctrl->phy, true);\n",
                "static int dsi_display_phy_power_on(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tint i;\n"
                "\tstruct dsi_display_ctrl *ctrl;\n"
                "\n"
                "\t/* Sequence does not matter for split dsi usecases */\n"
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tctrl = &display->ctrl[i];\n"
                "\t\tif (!ctrl->phy)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\trc = dsi_phy_set_power_state(ctrl->phy, true);\n",
            ),
            (
                "\t\trc = dsi_phy_set_power_state(ctrl->phy, false);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"[%s] Failed to power off, rc=%d\\n\",\n"
                "\t\t\t       ctrl->ctrl->name, rc);\n",
                "\t\trc = dsi_phy_set_power_state(ctrl->phy, false);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"[%s] Failed to power off, rc=%d\\n\",\n"
                "\t\t\t       ctrl->phy->name, rc);\n",
            ),
            (
                "\tdisplay = to_dsi_display(host);\n"
                "\n"
                "\t/* Avoid sending DCS commands when ESD recovery is pending */\n"
                "\tif (atomic_read(&display->panel->esd_recovery_pending)) {\n",
                "\tdisplay = to_dsi_display(host);\n"
                "\tif (!display->panel)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Avoid sending DCS commands when ESD recovery is pending */\n"
                "\tif (atomic_read(&display->panel->esd_recovery_pending)) {\n",
            ),
            (
                "\t\tint ctrl_idx = (msg->flags & MIPI_DSI_MSG_UNICAST) ?\n"
                "\t\t\t\tmsg->ctrl : 0;\n"
                "\t\tu32 cmd_flags = DSI_CTRL_CMD_FETCH_MEMORY;\n"
                "\n"
                "\t\tif (display->queue_cmd_waits ||\n",
                "\t\tint ctrl_idx = (msg->flags & MIPI_DSI_MSG_UNICAST) ?\n"
                "\t\t\t\tmsg->ctrl : 0;\n"
                "\t\tu32 cmd_flags = DSI_CTRL_CMD_FETCH_MEMORY;\n"
                "\n"
                "\t\tif (ctrl_idx < 0 || ctrl_idx >= MAX_DSI_CTRLS_PER_DISPLAY ||\n"
                "\t\t    (u32)ctrl_idx >= display->ctrl_count ||\n"
                "\t\t    !display->ctrl[ctrl_idx].ctrl) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto error_disable_cmd_engine;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (display->queue_cmd_waits ||\n",
            ),
            (
                "\tfor (i = 0; i < num_clk; i++) {\n"
                "\t\tdsi_display_get_clock_name(display, dsi_clock_name, i,\n"
                "\t\t\t\t\t\t&clk_name);\n"
                "\n"
                "\t\tDSI_DEBUG(\"clock name:%s\\n\", clk_name);\n"
                "\n"
                "\t\tdsi_clk = devm_clk_get(&display->pdev->dev, clk_name);\n"
                "\t\tif (IS_ERR_OR_NULL(dsi_clk)) {\n"
                "\t\t\trc = PTR_ERR(dsi_clk);\n"
                "\n"
                "\t\t\tDSI_ERR(\"failed to get %s, rc=%d\\n\", clk_name, rc);\n"
                "\n"
                "\t\t\tif (dsi_display_check_prefix(xo_byte, clk_name)) {\n"
                "\t\t\t\txo->byte_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\t\t\tif (dsi_display_check_prefix(xo_pixel, clk_name)) {\n"
                "\t\t\t\txo->pixel_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (dsi_display_check_prefix(mux_byte, clk_name)) {\n"
                "\t\t\t\tmux->byte_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\t\t\tif (dsi_display_check_prefix(mux_pixel, clk_name)) {\n"
                "\t\t\t\tmux->pixel_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (dsi_display_check_prefix(cphy_byte, clk_name)) {\n"
                "\t\t\t\tcphy->byte_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\t\t\tif (dsi_display_check_prefix(cphy_pixel, clk_name)) {\n"
                "\t\t\t\tcphy->pixel_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (dyn_clk_caps->dyn_clk_support &&\n"
                "\t\t\t\t(display->panel->panel_mode ==\n"
                "\t\t\t\t\t DSI_OP_VIDEO_MODE)) {\n"
                "\n"
                "\t\t\t\tif (dsi_display_check_prefix(src_byte,\n"
                "\t\t\t\t\t\t\tclk_name))\n"
                "\t\t\t\t\tsrc->byte_clk = NULL;\n"
                "\t\t\t\tif (dsi_display_check_prefix(src_pixel,\n"
                "\t\t\t\t\t\t\tclk_name))\n"
                "\t\t\t\t\tsrc->pixel_clk = NULL;\n"
                "\t\t\t\tif (dsi_display_check_prefix(shadow_byte,\n"
                "\t\t\t\t\t\t\tclk_name))\n"
                "\t\t\t\t\tshadow->byte_clk = NULL;\n"
                "\t\t\t\tif (dsi_display_check_prefix(shadow_pixel,\n"
                "\t\t\t\t\t\t\tclk_name))\n"
                "\t\t\t\t\tshadow->pixel_clk = NULL;\n"
                "\t\t\t\tif (dsi_display_check_prefix(shadow_cphybyte,\n"
                "\t\t\t\t\t\t\tclk_name))\n"
                "\t\t\t\t\tshadow_cphy->byte_clk = NULL;\n"
                "\t\t\t\tif (dsi_display_check_prefix(shadow_cphypixel,\n"
                "\t\t\t\t\t\t\tclk_name))\n"
                "\t\t\t\t\tshadow_cphy->pixel_clk = NULL;\n"
                "\n"
                "\t\t\t\tdyn_clk_caps->dyn_clk_support = false;\n"
                "\t\t\t}\n"
                "\t\t}\n",
                "\tfor (i = 0; i < num_clk; i++) {\n"
                "\t\tclk_name = NULL;\n"
                "\t\tdsi_display_get_clock_name(display, dsi_clock_name, i,\n"
                "\t\t\t\t\t\t&clk_name);\n"
                "\t\tif (!clk_name)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tDSI_DEBUG(\"clock name:%s\\n\", clk_name);\n"
                "\n"
                "\t\tdsi_clk = devm_clk_get(&display->pdev->dev, clk_name);\n"
                "\t\tif (IS_ERR_OR_NULL(dsi_clk)) {\n"
                "\t\t\trc = dsi_clk ? PTR_ERR(dsi_clk) : -ENOENT;\n"
                "\n"
                "\t\t\tDSI_ERR(\"failed to get %s, rc=%d\\n\", clk_name, rc);\n"
                "\n"
                "\t\t\tif (dsi_display_check_prefix(xo_byte, clk_name)) {\n"
                "\t\t\t\txo->byte_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\t\t\tif (dsi_display_check_prefix(xo_pixel, clk_name)) {\n"
                "\t\t\t\txo->pixel_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (dsi_display_check_prefix(mux_byte, clk_name)) {\n"
                "\t\t\t\tmux->byte_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\t\t\tif (dsi_display_check_prefix(mux_pixel, clk_name)) {\n"
                "\t\t\t\tmux->pixel_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (dsi_display_check_prefix(cphy_byte, clk_name)) {\n"
                "\t\t\t\tcphy->byte_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\t\t\tif (dsi_display_check_prefix(cphy_pixel, clk_name)) {\n"
                "\t\t\t\tcphy->pixel_clk = NULL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (dsi_display_check_prefix(src_byte, clk_name))\n"
                "\t\t\t\tsrc->byte_clk = NULL;\n"
                "\t\t\tif (dsi_display_check_prefix(src_pixel, clk_name))\n"
                "\t\t\t\tsrc->pixel_clk = NULL;\n"
                "\t\t\tif (dsi_display_check_prefix(shadow_byte, clk_name))\n"
                "\t\t\t\tshadow->byte_clk = NULL;\n"
                "\t\t\tif (dsi_display_check_prefix(shadow_pixel, clk_name))\n"
                "\t\t\t\tshadow->pixel_clk = NULL;\n"
                "\t\t\tif (dsi_display_check_prefix(shadow_cphybyte, clk_name))\n"
                "\t\t\t\tshadow_cphy->byte_clk = NULL;\n"
                "\t\t\tif (dsi_display_check_prefix(shadow_cphypixel, clk_name))\n"
                "\t\t\t\tshadow_cphy->pixel_clk = NULL;\n"
                "\n"
                "\t\t\tif (dyn_clk_caps->dyn_clk_support &&\n"
                "\t\t\t\t(display->panel->panel_mode ==\n"
                "\t\t\t\t\t DSI_OP_VIDEO_MODE))\n"
                "\t\t\t\tdyn_clk_caps->dyn_clk_support = false;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
            (
                "\t} else if (rc != EINVAL) {\n"
                "\t\tDSI_DEBUG(\"Incorrect mapping, configure default\\n\");\n"
                "\t\tgoto set_default;\n"
                "\t}\n",
                "\t} else if (rc != -EINVAL) {\n"
                "\t\tDSI_DEBUG(\"Incorrect mapping, configure default\\n\");\n"
                "\t\tgoto set_default;\n"
                "\t}\n",
            ),
            (
                "\tval = kcalloc(count, sizeof(*val), GFP_KERNEL);\n"
                "\tif (ZERO_OR_NULL_PTR(val)) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tif (index >= count)\n"
                "\t\tgoto end;\n",
                "\tif (count <= 0 || index < 0 || index >= count)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tval = kcalloc(count, sizeof(*val), GFP_KERNEL);\n"
                "\tif (ZERO_OR_NULL_PTR(val)) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto end;\n"
                "\t}\n",
            ),
            (
                "\tint i, rc = 0;\n"
                "\tu32 phy_count = 0;\n"
                "\tstruct device_node *of_node = display->pdev->dev.of_node;\n"
                "\tchar *dsi_ctrl_name, *dsi_phy_name;\n"
                "\n"
                "\tif (!strcmp(display->display_type, \"primary\")) {\n"
                "\t\tdsi_ctrl_name = \"qcom,dsi-ctrl-num\";\n"
                "\t\tdsi_phy_name = \"qcom,dsi-phy-num\";\n"
                "\t} else {\n"
                "\t\tdsi_ctrl_name = \"qcom,dsi-sec-ctrl-num\";\n"
                "\t\tdsi_phy_name = \"qcom,dsi-sec-phy-num\";\n"
                "\t}\n"
                "\n"
                "\tdisplay->ctrl_count = dsi_display_get_phandle_count(display,\n"
                "\t\t\t\t\tdsi_ctrl_name);\n"
                "\tphy_count = dsi_display_get_phandle_count(display, dsi_phy_name);\n"
                "\n"
                "\tDSI_DEBUG(\"ctrl count=%d, phy count=%d\\n\",\n"
                "\t\t\tdisplay->ctrl_count, phy_count);\n"
                "\n"
                "\tif (!phy_count || !display->ctrl_count) {\n"
                "\t\tDSI_ERR(\"no ctrl/phys found\\n\");\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tif (phy_count != display->ctrl_count) {\n"
                "\t\tDSI_ERR(\"different ctrl and phy counts\\n\");\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tstruct dsi_display_ctrl *ctrl = &display->ctrl[i];\n"
                "\t\tint index;\n"
                "\t\tindex = dsi_display_get_phandle_index(display, dsi_ctrl_name,\n"
                "\t\t\tdisplay->ctrl_count, i);\n"
                "\t\tctrl->ctrl_of_node = of_parse_phandle(of_node,\n"
                "\t\t\t\t\"qcom,dsi-ctrl\", index);\n"
                "\t\tof_node_put(ctrl->ctrl_of_node);\n"
                "\n"
                "\t\tindex = dsi_display_get_phandle_index(display, dsi_phy_name,\n"
                "\t\t\tdisplay->ctrl_count, i);\n"
                "\t\tctrl->phy_of_node = of_parse_phandle(of_node,\n"
                "\t\t\t\t\"qcom,dsi-phy\", index);\n"
                "\t\tof_node_put(ctrl->phy_of_node);\n"
                "\t}\n",
                "\tint i, rc = 0, ctrl_cnt = 0, phy_cnt = 0;\n"
                "\tstruct device_node *of_node = display->pdev->dev.of_node;\n"
                "\tchar *dsi_ctrl_name, *dsi_phy_name;\n"
                "\n"
                "\tif (!strcmp(display->display_type, \"primary\")) {\n"
                "\t\tdsi_ctrl_name = \"qcom,dsi-ctrl-num\";\n"
                "\t\tdsi_phy_name = \"qcom,dsi-phy-num\";\n"
                "\t} else {\n"
                "\t\tdsi_ctrl_name = \"qcom,dsi-sec-ctrl-num\";\n"
                "\t\tdsi_phy_name = \"qcom,dsi-sec-phy-num\";\n"
                "\t}\n"
                "\n"
                "\tctrl_cnt = dsi_display_get_phandle_count(display, dsi_ctrl_name);\n"
                "\tphy_cnt = dsi_display_get_phandle_count(display, dsi_phy_name);\n"
                "\n"
                "\tDSI_DEBUG(\"ctrl count=%d, phy count=%d\\n\", ctrl_cnt, phy_cnt);\n"
                "\n"
                "\tif (phy_cnt <= 0 || ctrl_cnt <= 0 ||\n"
                "\t    ctrl_cnt > MAX_DSI_CTRLS_PER_DISPLAY) {\n"
                "\t\tDSI_ERR(\"no valid ctrl/phys found\\n\");\n"
                "\t\tdisplay->ctrl_count = 0;\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tif (phy_cnt != ctrl_cnt) {\n"
                "\t\tDSI_ERR(\"different ctrl and phy counts\\n\");\n"
                "\t\tdisplay->ctrl_count = 0;\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdisplay->ctrl_count = (u32)ctrl_cnt;\n"
                "\n"
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tstruct dsi_display_ctrl *ctrl = &display->ctrl[i];\n"
                "\t\tint index;\n"
                "\n"
                "\t\tindex = dsi_display_get_phandle_index(display, dsi_ctrl_name,\n"
                "\t\t\tdisplay->ctrl_count, i);\n"
                "\t\tif (index < 0) {\n"
                "\t\t\trc = index;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tctrl->ctrl_of_node = of_parse_phandle(of_node,\n"
                "\t\t\t\t\"qcom,dsi-ctrl\", index);\n"
                "\t\tof_node_put(ctrl->ctrl_of_node);\n"
                "\n"
                "\t\tindex = dsi_display_get_phandle_index(display, dsi_phy_name,\n"
                "\t\t\tdisplay->ctrl_count, i);\n"
                "\t\tif (index < 0) {\n"
                "\t\t\trc = index;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tctrl->phy_of_node = of_parse_phandle(of_node,\n"
                "\t\t\t\t\"qcom,dsi-phy\", index);\n"
                "\t\tof_node_put(ctrl->phy_of_node);\n"
                "\t}\n",
            ),
            (
                "\t\tctrl->ctrl = dsi_ctrl_get(ctrl->ctrl_of_node);\n"
                "\t\tif (IS_ERR_OR_NULL(ctrl->ctrl)) {\n"
                "\t\t\trc = PTR_ERR(ctrl->ctrl);\n"
                "\t\t\tDSI_ERR(\"failed to get dsi controller, rc=%d\\n\", rc);\n"
                "\t\t\tctrl->ctrl = NULL;\n"
                "\t\t\tgoto error_ctrl_put;\n"
                "\t\t}\n"
                "\n"
                "\t\tctrl->phy = dsi_phy_get(ctrl->phy_of_node);\n"
                "\t\tif (IS_ERR_OR_NULL(ctrl->phy)) {\n"
                "\t\t\trc = PTR_ERR(ctrl->phy);\n"
                "\t\t\tDSI_ERR(\"failed to get phy controller, rc=%d\\n\", rc);\n"
                "\t\t\tdsi_ctrl_put(ctrl->ctrl);\n"
                "\t\t\tctrl->phy = NULL;\n"
                "\t\t\tgoto error_ctrl_put;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tdisplay->panel = dsi_panel_get(&display->pdev->dev,\n"
                "\t\t\t\tdisplay->panel_node,\n"
                "\t\t\t\tdisplay->parser_node,\n"
                "\t\t\t\tdisplay->display_type,\n"
                "\t\t\t\tdisplay->cmdline_topology,\n"
                "\t\t\t\tdisplay->trusted_vm_env);\n"
                "\tif (IS_ERR_OR_NULL(display->panel)) {\n"
                "\t\trc = PTR_ERR(display->panel);\n"
                "\t\tDSI_ERR(\"failed to get panel, rc=%d\\n\", rc);\n"
                "\t\tdisplay->panel = NULL;\n"
                "\t\tgoto error_ctrl_put;\n"
                "\t}\n"
                "\n"
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tstruct msm_dsi_phy *phy = display->ctrl[i].phy;\n"
                "\n"
                "\t\tphy->cfg.force_clk_lane_hs =\n"
                "\t\t\tdisplay->panel->host_config.force_hs_clk_lane;\n"
                "\t\tphy->cfg.phy_type =\n"
                "\t\t\tdisplay->panel->host_config.phy_type;\n"
                "\t}\n"
                "\n"
                "\trc = dsi_display_parse_lane_map(display);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"Lane map not found, rc=%d\\n\", rc);\n"
                "\t\tgoto error_ctrl_put;\n"
                "\t}\n"
                "\n"
                "\trc = dsi_display_clocks_init(display);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"Failed to parse clock data, rc=%d\\n\", rc);\n"
                "\t\tgoto error_ctrl_put;\n"
                "\t}\n",
                "\t\tctrl->ctrl = dsi_ctrl_get(ctrl->ctrl_of_node);\n"
                "\t\tif (IS_ERR_OR_NULL(ctrl->ctrl)) {\n"
                "\t\t\trc = ctrl->ctrl ? PTR_ERR(ctrl->ctrl) : -ENODEV;\n"
                "\t\t\tDSI_ERR(\"failed to get dsi controller, rc=%d\\n\", rc);\n"
                "\t\t\tctrl->ctrl = NULL;\n"
                "\t\t\tgoto error_ctrl_put;\n"
                "\t\t}\n"
                "\n"
                "\t\tctrl->phy = dsi_phy_get(ctrl->phy_of_node);\n"
                "\t\tif (IS_ERR_OR_NULL(ctrl->phy)) {\n"
                "\t\t\trc = ctrl->phy ? PTR_ERR(ctrl->phy) : -ENODEV;\n"
                "\t\t\tDSI_ERR(\"failed to get phy controller, rc=%d\\n\", rc);\n"
                "\t\t\tdsi_ctrl_put(ctrl->ctrl);\n"
                "\t\t\tctrl->ctrl = NULL;\n"
                "\t\t\tctrl->phy = NULL;\n"
                "\t\t\tgoto error_ctrl_put;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tdisplay->panel = dsi_panel_get(&display->pdev->dev,\n"
                "\t\t\t\tdisplay->panel_node,\n"
                "\t\t\t\tdisplay->parser_node,\n"
                "\t\t\t\tdisplay->display_type,\n"
                "\t\t\t\tdisplay->cmdline_topology,\n"
                "\t\t\t\tdisplay->trusted_vm_env);\n"
                "\tif (IS_ERR_OR_NULL(display->panel)) {\n"
                "\t\trc = display->panel ? PTR_ERR(display->panel) : -ENODEV;\n"
                "\t\tDSI_ERR(\"failed to get panel, rc=%d\\n\", rc);\n"
                "\t\tdisplay->panel = NULL;\n"
                "\t\tgoto error_ctrl_put;\n"
                "\t}\n"
                "\n"
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tstruct msm_dsi_phy *phy = display->ctrl[i].phy;\n"
                "\n"
                "\t\tphy->cfg.force_clk_lane_hs =\n"
                "\t\t\tdisplay->panel->host_config.force_hs_clk_lane;\n"
                "\t\tphy->cfg.phy_type =\n"
                "\t\t\tdisplay->panel->host_config.phy_type;\n"
                "\t}\n"
                "\n"
                "\trc = dsi_display_parse_lane_map(display);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"Lane map not found, rc=%d\\n\", rc);\n"
                "\t\tgoto error_panel_put;\n"
                "\t}\n"
                "\n"
                "\trc = dsi_display_clocks_init(display);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"Failed to parse clock data, rc=%d\\n\", rc);\n"
                "\t\tgoto error_panel_put;\n"
                "\t}\n",
            ),
            (
                "error_ctrl_put:\n"
                "\tfor (i = i - 1; i >= 0; i--) {\n"
                "\t\tctrl = &display->ctrl[i];\n"
                "\t\tdsi_ctrl_put(ctrl->ctrl);\n"
                "\t\tdsi_phy_put(ctrl->phy);\n"
                "\t}\n",
                "error_panel_put:\n"
                "\tdsi_panel_put(display->panel);\n"
                "\tdisplay->panel = NULL;\n"
                "error_ctrl_put:\n"
                "\tfor (i = i - 1; i >= 0; i--) {\n"
                "\t\tctrl = &display->ctrl[i];\n"
                "\t\tdsi_ctrl_put(ctrl->ctrl);\n"
                "\t\tdsi_phy_put(ctrl->phy);\n"
                "\t\tctrl->ctrl = NULL;\n"
                "\t\tctrl->phy = NULL;\n"
                "\t}\n",
            ),
            (
                "\tcur = display->panel->cur_mode;\n"
                "\n"
                "\tif (cur->timing.h_active != tgt->timing.h_active) {\n",
                "\tcur = display->panel->cur_mode;\n"
                "\tif (!cur)\n"
                "\t\treturn false;\n"
                "\n"
                "\tif (cur->timing.h_active != tgt->timing.h_active) {\n",
            ),
            (
                "\tDSI_DEBUG(\"%s:bit rate:%d\\n\", __func__, bit_clk_rate);\n"
                "\tif (!display->panel) {\n",
                "\tDSI_DEBUG(\"%s:bit rate:%d\\n\", __func__, bit_clk_rate);\n"
                "\tif (!display || !display->panel) {\n",
            ),
            (
                "\t\tbpp = dsi_pixel_format_to_bpp(host_cfg->dst_format);\n"
                "\n"
                "\t\tbit_rate = display->config.bit_clk_rate_hz * num_of_lanes;\n"
                "\t\tbit_rate_per_lane = bit_rate;\n"
                "\t\tdo_div(bit_rate_per_lane, num_of_lanes);\n"
                "\t\tpclk_rate = bit_rate;\n"
                "\t\tdo_div(pclk_rate, bpp);\n"
                "\t\tif (host_cfg->phy_type == DSI_PHY_TYPE_DPHY) {\n"
                "\t\t\tbit_rate_per_lane = bit_rate;\n"
                "\t\t\tdo_div(bit_rate_per_lane, num_of_lanes);\n"
                "\t\t\tbyte_clk_rate = bit_rate_per_lane;\n"
                "\t\t\tdo_div(byte_clk_rate, 8);\n"
                "\t\t\tbyte_intf_clk_rate = byte_clk_rate;\n"
                "\t\t\tbyte_intf_clk_div = host_cfg->byte_intf_clk_div;\n"
                "\t\t\tdo_div(byte_intf_clk_rate, byte_intf_clk_div);\n",
                "\t\tbpp = dsi_pixel_format_to_bpp(host_cfg->dst_format);\n"
                "\t\tif (!bpp) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\n"
                "\t\tbit_rate = display->config.bit_clk_rate_hz * num_of_lanes;\n"
                "\t\tbit_rate_per_lane = bit_rate;\n"
                "\t\tdo_div(bit_rate_per_lane, num_of_lanes);\n"
                "\t\tpclk_rate = bit_rate;\n"
                "\t\tdo_div(pclk_rate, bpp);\n"
                "\t\tif (host_cfg->phy_type == DSI_PHY_TYPE_DPHY) {\n"
                "\t\t\tbit_rate_per_lane = bit_rate;\n"
                "\t\t\tdo_div(bit_rate_per_lane, num_of_lanes);\n"
                "\t\t\tbyte_clk_rate = bit_rate_per_lane;\n"
                "\t\t\tdo_div(byte_clk_rate, 8);\n"
                "\t\t\tbyte_intf_clk_rate = byte_clk_rate;\n"
                "\t\t\tbyte_intf_clk_div = host_cfg->byte_intf_clk_div;\n"
                "\t\t\tif (!byte_intf_clk_div) {\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\t\t\tdo_div(byte_intf_clk_rate, byte_intf_clk_div);\n",
            ),
            (
                "\tesc_clk_rate_hz = dsi_ctrl->clk_freq.esc_clk_rate;\n"
                "\tpclk_to_esc_ratio = (dsi_ctrl->clk_freq.pix_clk_rate /\n"
                "\t\t\t     esc_clk_rate_hz);\n"
                "\tbyte_to_esc_ratio = (dsi_ctrl->clk_freq.byte_clk_rate /\n"
                "\t\t\t     esc_clk_rate_hz);\n"
                "\thr_bit_to_esc_ratio = ((dsi_ctrl->clk_freq.byte_clk_rate * 4) /\n"
                "\t\t\t\t\tesc_clk_rate_hz);\n",
                "\tesc_clk_rate_hz = dsi_ctrl->clk_freq.esc_clk_rate;\n"
                "\tif (!esc_clk_rate_hz) {\n"
                "\t\tmemset(delay, 0, sizeof(*delay));\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tpclk_to_esc_ratio = (dsi_ctrl->clk_freq.pix_clk_rate /\n"
                "\t\t\t     esc_clk_rate_hz);\n"
                "\tbyte_to_esc_ratio = (dsi_ctrl->clk_freq.byte_clk_rate /\n"
                "\t\t\t     esc_clk_rate_hz);\n"
                "\thr_bit_to_esc_ratio = ((dsi_ctrl->clk_freq.byte_clk_rate * 4) /\n"
                "\t\t\t\t\tesc_clk_rate_hz);\n"
                "\tif (!pclk_to_esc_ratio || !byte_to_esc_ratio || !hr_bit_to_esc_ratio) {\n"
                "\t\tmemset(delay, 0, sizeof(*delay));\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tdsi_clk_prepare_enable(enable_clk);\n"
                "\n"
                "\trc = dsi_clk_update_parent(parent_clk,\n",
                "\trc = dsi_clk_prepare_enable(enable_clk);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to enable src clks %d\\n\", rc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = dsi_clk_update_parent(parent_clk,\n",
            ),
            (
                "exit:\n"
                "\tdsi_clk_disable_unprepare(&display->clock_info.src_clks);\n",
                "exit:\n"
                "\tdsi_clk_disable_unprepare(enable_clk);\n",
            ),
            (
                "\tdsi_display_clk_ctrl(display->dsi_clk_handle, DSI_ALL_CLKS, DSI_CLK_ON);\n"
                "\n"
                "\t/* mask PLL unlock, FIFO overflow and underflow errors */\n",
                "\trc = dsi_display_clk_ctrl(display->dsi_clk_handle, DSI_ALL_CLKS, DSI_CLK_ON);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"failed to enable all clks %d\\n\", rc);\n"
                "\t\tdsi_panel_release_panel_lock(display->panel);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\t/* mask PLL unlock, FIFO overflow and underflow errors */\n",
            ),
            (
                "\t/* store newly calculated phy timings in mode private info */\n"
                "\tdsi_phy_dyn_refresh_cache_phy_timings(m_ctrl->phy,\n"
                "\t\t\t\t\t      mode->priv_info->phy_timing_val,\n"
                "\t\t\t\t\t      mode->priv_info->phy_timing_len);\n",
                "\t/* store newly calculated phy timings in mode private info */\n"
                "\tif (mode->priv_info && mode->priv_info->phy_timing_val)\n"
                "\t\tdsi_phy_dyn_refresh_cache_phy_timings(m_ctrl->phy,\n"
                "\t\t\t\t\t      mode->priv_info->phy_timing_val,\n"
                "\t\t\t\t\t      mode->priv_info->phy_timing_len);\n",
            ),
            (
                "\tpanel_mode = display->panel->cur_mode;\n"
                "\tmemcpy(panel_mode, dsi_mode, sizeof(*panel_mode));\n",
                "\tpanel_mode = display->panel->cur_mode;\n"
                "\tif (!panel_mode) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\tmemcpy(panel_mode, dsi_mode, sizeof(*panel_mode));\n",
            ),
            (
                "static bool dsi_display_validate_mode_seamless(struct dsi_display *display,\n"
                "\t\tstruct dsi_display_mode *adj_mode)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display || !adj_mode) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn false;\n"
                "\t}\n",
                "static int dsi_display_validate_mode_seamless(struct dsi_display *display,\n"
                "\t\tstruct dsi_display_mode *adj_mode)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display || !adj_mode) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\t\t\tctrl->ctrl->hw.ops.set_timing_db(&ctrl->ctrl->hw,\n"
                "\t\t\t\t\ttrue);\n",
                "\t\t\tif (ctrl->ctrl->hw.ops.set_timing_db)\n"
                "\t\t\t\tctrl->ctrl->hw.ops.set_timing_db(&ctrl->ctrl->hw,\n"
                "\t\t\t\t\t\ttrue);\n",
            ),
            (
                "int dsi_display_cont_splash_res_disable(void *dsi_display)\n"
                "{\n"
                "\tstruct dsi_display *display = dsi_display;\n"
                "\tint rc = 0;\n"
                "\n"
                "\t/* Remove the panel vote that was added during dsi display probe */\n",
                "int dsi_display_cont_splash_res_disable(void *dsi_display)\n"
                "{\n"
                "\tstruct dsi_display *display = dsi_display;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display || !display->panel)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Remove the panel vote that was added during dsi display probe */\n",
            ),
            (
                "\tdisplay->clk_mngr = dsi_display_clk_mngr_register(&info);\n"
                "\tif (IS_ERR_OR_NULL(display->clk_mngr)) {\n"
                "\t\trc = PTR_ERR(display->clk_mngr);\n"
                "\t\tdisplay->clk_mngr = NULL;\n"
                "\t\tDSI_ERR(\"dsi clock registration failed, rc = %d\\n\", rc);\n"
                "\t\tgoto error_ctrl_deinit;\n"
                "\t}\n"
                "\n"
                "\thandle = dsi_register_clk_handle(display->clk_mngr, client1);\n"
                "\tif (IS_ERR_OR_NULL(handle)) {\n"
                "\t\trc = PTR_ERR(handle);\n"
                "\t\tDSI_ERR(\"failed to register %s client, rc = %d\\n\",\n"
                "\t\t       client1, rc);\n"
                "\t\tgoto error_clk_deinit;\n"
                "\t} else {\n"
                "\t\tdisplay->dsi_clk_handle = handle;\n"
                "\t}\n"
                "\n"
                "\thandle = dsi_register_clk_handle(display->clk_mngr, client2);\n"
                "\tif (IS_ERR_OR_NULL(handle)) {\n"
                "\t\trc = PTR_ERR(handle);\n"
                "\t\tDSI_ERR(\"failed to register %s client, rc = %d\\n\",\n"
                "\t\t       client2, rc);\n"
                "\t\tgoto error_clk_client_deinit;\n"
                "\t} else {\n"
                "\t\tdisplay->mdp_clk_handle = handle;\n"
                "\t}\n"
                "\n"
                "\tclk_cb.priv = display;\n"
                "\tclk_cb.dsi_clk_cb = dsi_display_clk_ctrl_cb;\n"
                "\n"
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tdisplay_ctrl = &display->ctrl[i];\n"
                "\n"
                "\t\trc = dsi_ctrl_clk_cb_register(display_ctrl->ctrl, &clk_cb);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"[%s] failed to register ctrl clk_cb[%d], rc=%d\\n\",\n"
                "\t\t\t       display->name, i, rc);\n"
                "\t\t\tgoto error_ctrl_deinit;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = dsi_phy_clk_cb_register(display_ctrl->phy, &clk_cb);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"[%s] failed to register phy clk_cb[%d], rc=%d\\n\",\n"
                "\t\t\t       display->name, i, rc);\n"
                "\t\t\tgoto error_ctrl_deinit;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tdsi_display_update_byte_intf_div(display);\n"
                "\trc = dsi_display_mipi_host_init(display);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] failed to initialize mipi host, rc=%d\\n\",\n"
                "\t\t       display->name, rc);\n"
                "\t\tgoto error_ctrl_deinit;\n"
                "\t}\n",
                "\tdisplay->clk_mngr = dsi_display_clk_mngr_register(&info);\n"
                "\tif (IS_ERR_OR_NULL(display->clk_mngr)) {\n"
                "\t\trc = display->clk_mngr ? PTR_ERR(display->clk_mngr) : -ENOMEM;\n"
                "\t\tdisplay->clk_mngr = NULL;\n"
                "\t\tDSI_ERR(\"dsi clock registration failed, rc = %d\\n\", rc);\n"
                "\t\tgoto error_ctrl_deinit;\n"
                "\t}\n"
                "\n"
                "\thandle = dsi_register_clk_handle(display->clk_mngr, client1);\n"
                "\tif (IS_ERR_OR_NULL(handle)) {\n"
                "\t\trc = handle ? PTR_ERR(handle) : -ENOMEM;\n"
                "\t\tDSI_ERR(\"failed to register %s client, rc = %d\\n\",\n"
                "\t\t       client1, rc);\n"
                "\t\tgoto error_clk_deinit;\n"
                "\t} else {\n"
                "\t\tdisplay->dsi_clk_handle = handle;\n"
                "\t}\n"
                "\n"
                "\thandle = dsi_register_clk_handle(display->clk_mngr, client2);\n"
                "\tif (IS_ERR_OR_NULL(handle)) {\n"
                "\t\trc = handle ? PTR_ERR(handle) : -ENOMEM;\n"
                "\t\tDSI_ERR(\"failed to register %s client, rc = %d\\n\",\n"
                "\t\t       client2, rc);\n"
                "\t\tgoto error_clk_client_deinit;\n"
                "\t} else {\n"
                "\t\tdisplay->mdp_clk_handle = handle;\n"
                "\t}\n"
                "\n"
                "\tclk_cb.priv = display;\n"
                "\tclk_cb.dsi_clk_cb = dsi_display_clk_ctrl_cb;\n"
                "\n"
                "\tdisplay_for_each_ctrl(i, display) {\n"
                "\t\tdisplay_ctrl = &display->ctrl[i];\n"
                "\n"
                "\t\trc = dsi_ctrl_clk_cb_register(display_ctrl->ctrl, &clk_cb);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"[%s] failed to register ctrl clk_cb[%d], rc=%d\\n\",\n"
                "\t\t\t       display->name, i, rc);\n"
                "\t\t\ti = display->ctrl_count;\n"
                "\t\t\tgoto error_mdp_clk_client_deinit;\n"
                "\t\t}\n"
                "\n"
                "\t\trc = dsi_phy_clk_cb_register(display_ctrl->phy, &clk_cb);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDSI_ERR(\"[%s] failed to register phy clk_cb[%d], rc=%d\\n\",\n"
                "\t\t\t       display->name, i, rc);\n"
                "\t\t\ti = display->ctrl_count;\n"
                "\t\t\tgoto error_mdp_clk_client_deinit;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tdsi_display_update_byte_intf_div(display);\n"
                "\trc = dsi_display_mipi_host_init(display);\n"
                "\tif (rc) {\n"
                "\t\tDSI_ERR(\"[%s] failed to initialize mipi host, rc=%d\\n\",\n"
                "\t\t       display->name, rc);\n"
                "\t\tgoto error_mdp_clk_client_deinit;\n"
                "\t}\n",
            ),
            (
                "error_host_deinit:\n"
                "\t(void)dsi_display_mipi_host_deinit(display);\n"
                "error_clk_client_deinit:\n"
                "\t(void)dsi_deregister_clk_handle(display->dsi_clk_handle);\n"
                "error_clk_deinit:\n"
                "\t(void)dsi_display_clk_mngr_deregister(display->clk_mngr);\n"
                "error_ctrl_deinit:\n"
                "\tfor (i = i - 1; i >= 0; i--) {\n"
                "\t\tdisplay_ctrl = &display->ctrl[i];\n"
                "\t\t(void)dsi_phy_drv_deinit(display_ctrl->phy);\n"
                "\t\t(void)dsi_ctrl_drv_deinit(display_ctrl->ctrl);\n"
                "\t\tdsi_ctrl_put(display_ctrl->ctrl);\n"
                "\t\tdsi_phy_put(display_ctrl->phy);\n"
                "\t}\n",
                "error_host_deinit:\n"
                "\t(void)dsi_display_mipi_host_deinit(display);\n"
                "error_mdp_clk_client_deinit:\n"
                "\t(void)dsi_deregister_clk_handle(display->mdp_clk_handle);\n"
                "\tdisplay->mdp_clk_handle = NULL;\n"
                "error_clk_client_deinit:\n"
                "\t(void)dsi_deregister_clk_handle(display->dsi_clk_handle);\n"
                "\tdisplay->dsi_clk_handle = NULL;\n"
                "error_clk_deinit:\n"
                "\t(void)dsi_display_clk_mngr_deregister(display->clk_mngr);\n"
                "\tdisplay->clk_mngr = NULL;\n"
                "error_ctrl_deinit:\n"
                "\tfor (i = i - 1; i >= 0; i--) {\n"
                "\t\tdisplay_ctrl = &display->ctrl[i];\n"
                "\t\t(void)dsi_phy_drv_deinit(display_ctrl->phy);\n"
                "\t\t(void)dsi_ctrl_drv_deinit(display_ctrl->ctrl);\n"
                "\t}\n",
            ),
            (
                "\t\tdisplay->ctrl->ctrl->dma_cmd_workq = NULL;\n"
                "\t\trc = dsi_ctrl_drv_deinit(display_ctrl->ctrl);\n",
                "\t\tif (display_ctrl->ctrl)\n"
                "\t\t\tdisplay_ctrl->ctrl->dma_cmd_workq = NULL;\n"
                "\t\trc = dsi_ctrl_drv_deinit(display_ctrl->ctrl);\n",
            ),
            (
                "end:\n"
                "\tif (display)\n"
                "\t\tdevm_kfree(&pdev->dev, display);\n"
                "\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "int dsi_display_dev_remove(struct platform_device *pdev)\n",
                "end:\n"
                "\tif (display) {\n"
                "\t\tif (display->boot_disp && display->boot_disp->disp == display) {\n"
                "\t\t\tdisplay->boot_disp->disp = NULL;\n"
                "\t\t\tdisplay->boot_disp->node = NULL;\n"
                "\t\t}\n"
                "\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t\tof_node_put(display->panel_node);\n"
                "\t\tif (display->dma_cmd_workq)\n"
                "\t\t\tdestroy_workqueue(display->dma_cmd_workq);\n"
                "\t\tdevm_kfree(&pdev->dev, display);\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "int dsi_display_dev_remove(struct platform_device *pdev)\n",
            ),
            (
                "\tfor (index = 0; index < MAX_DSI_ACTIVE_DISPLAY; index++) {\n"
                "\t\tstruct dsi_display *display = boot_displays[index].disp;\n"
                "\n"
                "\t\tif ((display && display->panel_node) ||\n"
                "\t\t\t\t\t(display && display->fw))\n"
                "\t\t\tdisplay_array[count++] = display;\n"
                "\t}\n",
                "\tfor (index = 0; index < MAX_DSI_ACTIVE_DISPLAY &&\n"
                "\t     (u32)count < max_display_count; index++) {\n"
                "\t\tstruct dsi_display *display = boot_displays[index].disp;\n"
                "\n"
                "\t\tif ((display && display->panel_node) ||\n"
                "\t\t\t\t\t(display && display->fw))\n"
                "\t\t\tdisplay_array[count++] = display;\n"
                "\t}\n",
            ),
            (
                "\tbridge = dsi_drm_bridge_init(display, display->drm_dev, enc);\n"
                "\tif (IS_ERR_OR_NULL(bridge)) {\n"
                "\t\trc = PTR_ERR(bridge);\n"
                "\t\tDSI_ERR(\"[%s] brige init failed, %d\\n\", display->name, rc);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdisplay->bridge = bridge;\n"
                "\tpriv->bridges[priv->num_bridges++] = &bridge->base;\n",
                "\tif (priv->num_bridges >= ARRAY_SIZE(priv->bridges)) {\n"
                "\t\tDSI_ERR(\"[%s] max bridges reached\\n\", display->name);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tbridge = dsi_drm_bridge_init(display, display->drm_dev, enc);\n"
                "\tif (IS_ERR_OR_NULL(bridge)) {\n"
                "\t\trc = bridge ? PTR_ERR(bridge) : -ENOMEM;\n"
                "\t\tDSI_ERR(\"[%s] brige init failed, %d\\n\", display->name, rc);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdisplay->bridge = bridge;\n"
                "\tpriv->bridges[priv->num_bridges++] = &bridge->base;\n",
            ),
            (
                "\tif (!drm_mode || !mode_info ||\n"
                "\t\t\t!avail_res || !avail_res->max_mixer_width)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!ext_display || !ext_display->panel || !drm_mode ||\n"
                "\t    !mode_info || !avail_res || !avail_res->max_mixer_width)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (!bridge || !bridge->encoder) {\n"
                "\t\tSDE_ERROR(\"invalid argument\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tpriv = bridge->dev->dev_private;\n",
                "\tif (!bridge || !bridge->encoder || !bridge->dev ||\n"
                "\t    !bridge->dev->dev_private) {\n"
                "\t\tSDE_ERROR(\"invalid argument\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\tpriv = bridge->dev->dev_private;\n",
            ),
            (
                "\t\text_bridge = of_drm_find_bridge(ext_bridge_info->node_of);\n"
                "\t\tif (IS_ERR_OR_NULL(ext_bridge)) {\n"
                "\t\t\trc = PTR_ERR(ext_bridge);\n"
                "\t\t\tDSI_ERR(\"failed to find ext bridge\\n\");\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n",
                "\t\text_bridge = of_drm_find_bridge(ext_bridge_info->node_of);\n"
                "\t\tif (IS_ERR_OR_NULL(ext_bridge)) {\n"
                "\t\t\trc = ext_bridge ? PTR_ERR(ext_bridge) : -ENODEV;\n"
                "\t\t\tDSI_ERR(\"failed to find ext bridge\\n\");\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (ext_conn && ext_conn != connector &&\n"
                "\t\t\text_conn->encoder_ids[0] == bridge->encoder->base.id) {\n",
                "\t\tif (ext_conn && ext_conn != connector && bridge &&\n"
                "\t\t    bridge->encoder &&\n"
                "\t\t    ext_conn->encoder_ids[0] == bridge->encoder->base.id) {\n",
            ),
            (
                "\tinfo->intf_type = DRM_MODE_CONNECTOR_DSI;\n"
                "\tinfo->num_of_h_tiles = display->ctrl_count;\n"
                "\tfor (i = 0; i < info->num_of_h_tiles; i++)\n"
                "\t\tinfo->h_tile_instance[i] = display->ctrl[i].ctrl->cell_index;\n"
                "\n"
                "\tinfo->is_connected = display->is_active;\n",
                "\tinfo->intf_type = DRM_MODE_CONNECTOR_DSI;\n"
                "\tinfo->num_of_h_tiles = min_t(u32, display->ctrl_count,\n"
                "\t\t\t\t     min_t(u32, MAX_DSI_CTRLS_PER_DISPLAY,\n"
                "\t\t\t\t\t   ARRAY_SIZE(info->h_tile_instance)));\n"
                "\tfor (i = 0; i < info->num_of_h_tiles; i++)\n"
                "\t\tif (display->ctrl[i].ctrl)\n"
                "\t\t\tinfo->h_tile_instance[i] = display->ctrl[i].ctrl->cell_index;\n"
                "\n"
                "\tinfo->is_connected = display->is_active;\n",
            ),
            (
                "int dsi_display_get_mode_count(struct dsi_display *display,\n"
                "\t\t\tu32 *count)\n"
                "{\n"
                "\tif (!display || !display->panel) {\n",
                "int dsi_display_get_mode_count(struct dsi_display *display,\n"
                "\t\t\tu32 *count)\n"
                "{\n"
                "\tif (!display || !display->panel || !count) {\n",
            ),
            (
                "\tdyn_clk_caps = &(display->panel->dyn_clk_caps);\n"
                "\n"
                "\t/* Constant FPS is not supported on command mode */\n"
                "\tif (dsi_mode->panel_mode == DSI_OP_CMD_MODE)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!dyn_clk_caps->maintain_const_fps)\n"
                "\t\treturn;\n",
                "\tif (!display || !display->panel || !dsi_mode ||\n"
                "\t    !display->ctrl_count || lanes <= 0 || bpp <= 0 ||\n"
                "\t    !dsi_mode->timing.refresh_rate)\n"
                "\t\treturn;\n"
                "\n"
                "\tdyn_clk_caps = &(display->panel->dyn_clk_caps);\n"
                "\n"
                "\t/* Constant FPS is not supported on command mode */\n"
                "\tif (dsi_mode->panel_mode == DSI_OP_CMD_MODE)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!dyn_clk_caps->maintain_const_fps)\n"
                "\t\treturn;\n",
            ),
            (
                "\t\tif (dsi_display_is_type_cphy(display)) {\n"
                "\t\t\tnew_htotal = new_htotal * bits_per_symbol;\n"
                "\t\t\tdiv = div * num_of_symbols;\n"
                "\t\t}\n"
                "\t\tdo_div(new_htotal, div);\n",
                "\t\tif (dsi_display_is_type_cphy(display)) {\n"
                "\t\t\tnew_htotal = new_htotal * bits_per_symbol;\n"
                "\t\t\tdiv = div * num_of_symbols;\n"
                "\t\t}\n"
                "\t\tif (!div)\n"
                "\t\t\treturn;\n"
                "\t\tdo_div(new_htotal, div);\n",
            ),
            (
                "\t\tif (dsi_display_is_type_cphy(display)) {\n"
                "\t\t\tnew_vtotal = new_vtotal * bits_per_symbol;\n"
                "\t\t\tdiv = div * num_of_symbols;\n"
                "\t\t}\n"
                "\t\tdo_div(new_vtotal, div);\n",
                "\t\tif (dsi_display_is_type_cphy(display)) {\n"
                "\t\t\tnew_vtotal = new_vtotal * bits_per_symbol;\n"
                "\t\t\tdiv = div * num_of_symbols;\n"
                "\t\t}\n"
                "\t\tif (!div)\n"
                "\t\t\treturn;\n"
                "\t\tdo_div(new_vtotal, div);\n",
            ),
            (
                "\tif (!display || !mode_idx)\n"
                "\t\treturn;\n"
                "\n"
                "\tdyn_clk_caps = &(display->panel->dyn_clk_caps);\n"
                "\tif (!dyn_clk_caps->dyn_clk_support)\n"
                "\t\treturn;\n"
                "\n"
                "\tcfg = &(display->panel->host_config);\n"
                "\tbpp = dsi_pixel_format_to_bpp(cfg->dst_format);\n",
                "\tif (!display || !display->panel || !display->modes || !mode_idx)\n"
                "\t\treturn;\n"
                "\n"
                "\tdyn_clk_caps = &(display->panel->dyn_clk_caps);\n"
                "\tif (!dyn_clk_caps->dyn_clk_support ||\n"
                "\t    !dyn_clk_caps->bit_clk_list || !dyn_clk_caps->bit_clk_list_len)\n"
                "\t\treturn;\n"
                "\n"
                "\tcfg = &(display->panel->host_config);\n"
                "\tbpp = dsi_pixel_format_to_bpp(cfg->dst_format);\n"
                "\tif (!bpp)\n"
                "\t\treturn;\n",
            ),
            (
                "\tfor (i = 1; i < dyn_clk_caps->bit_clk_list_len; i++) {\n"
                "\t\tif (*mode_idx >= total_modes)\n"
                "\t\t\treturn;\n"
                "\t\tfor (j = start; j < end; j++) {\n"
                "\t\t\tsrc = &display->modes[j];\n"
                "\t\t\tdst = &display->modes[*mode_idx];\n"
                "\n"
                "\t\t\tif (!src || !dst) {\n"
                "\t\t\t\tDSI_ERR(\"invalid mode index\\n\");\n"
                "\t\t\t\treturn;\n"
                "\t\t\t}\n"
                "\t\t\tmemcpy(dst, src, sizeof(struct dsi_display_mode));\n"
                "\n"
                "\t\t\tsize = sizeof(struct dsi_display_mode_priv_info);\n"
                "\t\t\tpriv_info = kzalloc(size, GFP_KERNEL);\n"
                "\t\t\tdst->priv_info = priv_info;\n"
                "\t\t\tif (dst->priv_info)\n"
                "\t\t\t\tmemcpy(dst->priv_info, src->priv_info, size);\n",
                "\tfor (i = 1; i < dyn_clk_caps->bit_clk_list_len; i++) {\n"
                "\t\tfor (j = start; j < end; j++) {\n"
                "\t\t\tif (*mode_idx >= total_modes)\n"
                "\t\t\t\treturn;\n"
                "\t\t\tsrc = &display->modes[j];\n"
                "\t\t\tdst = &display->modes[*mode_idx];\n"
                "\t\t\tmemcpy(dst, src, sizeof(struct dsi_display_mode));\n"
                "\n"
                "\t\t\tsize = sizeof(struct dsi_display_mode_priv_info);\n"
                "\t\t\tpriv_info = kzalloc(size, GFP_KERNEL);\n"
                "\t\t\tif (!priv_info)\n"
                "\t\t\t\treturn;\n"
                "\t\t\tdst->priv_info = priv_info;\n"
                "\t\t\tif (src->priv_info) {\n"
                "\t\t\t\tmemcpy(dst->priv_info, src->priv_info, size);\n"
                "\t\t\t\tdst->priv_info->phy_timing_val = NULL;\n"
                "\t\t\t\tif (src->priv_info->phy_timing_val &&\n"
                "\t\t\t\t    src->priv_info->phy_timing_len) {\n"
                "\t\t\t\t\tdst->priv_info->phy_timing_val = kmemdup(\n"
                "\t\t\t\t\t\tsrc->priv_info->phy_timing_val,\n"
                "\t\t\t\t\t\tsizeof(u32) * src->priv_info->phy_timing_len,\n"
                "\t\t\t\t\t\tGFP_KERNEL);\n"
                "\t\t\t\t\tif (!dst->priv_info->phy_timing_val)\n"
                "\t\t\t\t\t\tdst->priv_info->phy_timing_len = 0;\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\tdst->priv_info->phy_timing_len = 0;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
            ),
            (
                "\tdisplay_mode_count = display->panel->num_display_modes;\n"
                "\n"
                "\tdisplay->modes = kcalloc(display_mode_count, sizeof(*display->modes),\n",
                "\tdisplay_mode_count = display->panel->num_display_modes;\n"
                "\tif (!display_mode_count || !ctrl->ctrl) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tdisplay->modes = kcalloc(display_mode_count, sizeof(*display->modes),\n",
            ),
            (
                "\t\tfor (i = 0; i < num_dfps_rates; i++) {\n"
                "\t\t\tstruct dsi_display_mode *sub_mode =\n"
                "\t\t\t\t\t&display->modes[array_idx];\n"
                "\t\t\tu32 curr_refresh_rate;\n"
                "\n"
                "\t\t\tif (!sub_mode) {\n"
                "\t\t\t\tDSI_ERR(\"invalid mode data\\n\");\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n",
                "\t\tfor (i = 0; i < num_dfps_rates; i++) {\n"
                "\t\t\tstruct dsi_display_mode *sub_mode;\n"
                "\t\t\tu32 curr_refresh_rate;\n"
                "\n"
                "\t\t\tif (array_idx >= display_mode_count) {\n"
                "\t\t\t\tDSI_ERR(\"invalid mode index %u\\n\", array_idx);\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tgoto error;\n"
                "\t\t\t}\n"
                "\t\t\tsub_mode = &display->modes[array_idx];\n",
            ),
            (
                "\tfor (i = 0; i < count; i++) {\n"
                "\t\tstruct dsi_display_mode *m = &display->modes[i];\n"
                "\n"
                "\t\tif (m && v_active == m->timing.v_active &&\n",
                "\tfor (i = 0; display->modes && i < count; i++) {\n"
                "\t\tstruct dsi_display_mode *m = &display->modes[i];\n"
                "\n"
                "\t\tif (v_active == m->timing.v_active &&\n",
            ),
            (
                "int dsi_display_get_default_lms(void *dsi_display, u32 *num_lm)\n"
                "{\n"
                "\tstruct dsi_display *display = (struct dsi_display *)dsi_display;\n"
                "\tu32 count, i;\n"
                "\tint rc = 0;\n"
                "\n"
                "\t*num_lm = 0;\n"
                "\n"
                "\tmutex_lock(&display->display_lock);\n"
                "\tcount = display->panel->num_display_modes;\n"
                "\tmutex_unlock(&display->display_lock);\n"
                "\n"
                "\tif (!display->modes) {\n"
                "\t\tstruct dsi_display_mode *m;\n"
                "\n"
                "\t\trc = dsi_display_get_modes(display, &m);\n"
                "\t\tif (rc)\n"
                "\t\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&display->display_lock);\n"
                "\tfor (i = 0; i < count; i++) {\n"
                "\t\tstruct dsi_display_mode *m = &display->modes[i];\n"
                "\n"
                "\t\t*num_lm = max(m->priv_info->topology.num_lm, *num_lm);\n"
                "\t}\n",
                "int dsi_display_get_default_lms(void *dsi_display, u32 *num_lm)\n"
                "{\n"
                "\tstruct dsi_display *display = (struct dsi_display *)dsi_display;\n"
                "\tu32 count, i;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display || !display->panel || !num_lm)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t*num_lm = 0;\n"
                "\n"
                "\tmutex_lock(&display->display_lock);\n"
                "\tcount = display->panel->num_display_modes;\n"
                "\tmutex_unlock(&display->display_lock);\n"
                "\n"
                "\tif (!display->modes) {\n"
                "\t\tstruct dsi_display_mode *m;\n"
                "\n"
                "\t\trc = dsi_display_get_modes(display, &m);\n"
                "\t\tif (rc)\n"
                "\t\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&display->display_lock);\n"
                "\tfor (i = 0; display->modes && i < count; i++) {\n"
                "\t\tstruct dsi_display_mode *m = &display->modes[i];\n"
                "\n"
                "\t\tif (m->priv_info)\n"
                "\t\t\t*num_lm = max(m->priv_info->topology.num_lm, *num_lm);\n"
                "\t}\n",
            ),
            (
                "\tpanel = display->panel;\n"
                "\tfor (i = 0; i < panel->dfps_caps.dfps_list_len; i++) {\n"
                "\t\tif (panel->dfps_caps.dfps_list[i] == mode_fps)\n"
                "\t\t\treturn panel->qsync_caps.qsync_min_fps_list[i];\n"
                "\t}\n",
                "\tpanel = display->panel;\n"
                "\tif (!panel->dfps_caps.dfps_list ||\n"
                "\t    !panel->qsync_caps.qsync_min_fps_list ||\n"
                "\t    panel->qsync_caps.qsync_min_fps_list_len <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tfor (i = 0; i < panel->dfps_caps.dfps_list_len &&\n"
                "\t     i < (u32)panel->qsync_caps.qsync_min_fps_list_len; i++) {\n"
                "\t\tif (panel->dfps_caps.dfps_list[i] == mode_fps)\n"
                "\t\t\treturn panel->qsync_caps.qsync_min_fps_list[i];\n"
                "\t}\n",
            ),
            (
                "\tif (!display || !out_mode)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!display || !display->panel || !cmp || !out_mode)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tmutex_lock(&display->display_lock);\n"
                "\tfor (i = 0; i < count; i++) {\n"
                "\t\tstruct dsi_display_mode *m = &display->modes[i];\n"
                "\n"
                "\t\tif (cmp->timing.v_active == m->timing.v_active &&\n",
                "\tmutex_lock(&display->display_lock);\n"
                "\tfor (i = 0; display->modes && i < count; i++) {\n"
                "\t\tstruct dsi_display_mode *m = &display->modes[i];\n"
                "\n"
                "\t\tif (cmp->timing.v_active == m->timing.v_active &&\n",
            ),
            (
                "\tif (!display || !adj_mode) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!display->panel || !display->panel->cur_mode) {\n",
                "\tif (!display || !cur_mode || !adj_mode) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!display->panel || !display->panel->cur_mode) {\n",
            ),
            (
                "\tif (!display || !mode || !display->panel) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&display->display_lock);\n"
                "\n"
                "\tadj_mode = *mode;\n"
                "\ttiming = adj_mode.timing;\n"
                "\n"
                "\tadjust_timing_by_ctrl_count(display, &adj_mode, true);\n"
                "\n"
                "\tif (!display->panel->cur_mode) {\n"
                "\t\tdisplay->panel->cur_mode =\n"
                "\t\t\tkzalloc(sizeof(struct dsi_display_mode), GFP_KERNEL);\n"
                "\t\tif (!display->panel->cur_mode) {\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/*For dynamic DSI setting, use specified clock rate */\n"
                "\tif (display->cached_clk_rate > 0)\n"
                "\t\tadj_mode.priv_info->clk_rate_hz = display->cached_clk_rate;\n",
                "\tif (!display || !mode || !mode->priv_info || !display->panel) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&display->display_lock);\n"
                "\n"
                "\tadj_mode = *mode;\n"
                "\ttiming = adj_mode.timing;\n"
                "\n"
                "\tadjust_timing_by_ctrl_count(display, &adj_mode, true);\n"
                "\n"
                "\tif (!display->panel->cur_mode) {\n"
                "\t\tdisplay->panel->cur_mode =\n"
                "\t\t\tkzalloc(sizeof(struct dsi_display_mode), GFP_KERNEL);\n"
                "\t\tif (!display->panel->cur_mode) {\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/*For dynamic DSI setting, use specified clock rate */\n"
                "\tif (display->cached_clk_rate > 0)\n"
                "\t\tadj_mode.priv_info->clk_rate_hz = display->cached_clk_rate;\n",
            ),
            (
                "\tif (!display)\n"
                "\t\treturn;\n"
                "\n"
                "\tdisplay->err_workq = create_singlethread_workqueue(\"dsi_err_workq\");\n",
                "\tif (!display || display->err_workq)\n"
                "\t\treturn;\n"
                "\n"
                "\tdisplay->err_workq = create_singlethread_workqueue(\"dsi_err_workq\");\n",
            ),
            (
                "int dsi_display_prepare(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_display_mode *mode;\n"
                "\n"
                "\tif (!display) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!display->panel->cur_mode) {\n",
                "int dsi_display_prepare(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct dsi_display_mode *mode;\n"
                "\n"
                "\tif (!display || !display->panel) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!display->panel->cur_mode) {\n",
            ),
            (
                "error_ctrl_deinit:\n"
                "\t(void)dsi_display_ctrl_deinit(display);\n"
                "error_phy_disable:\n"
                "\t(void)dsi_display_phy_disable(display);\n"
                "error_ctrl_clk_off:\n"
                "\t(void)dsi_display_clk_ctrl(display->dsi_clk_handle,\n"
                "\t\t\tDSI_CORE_CLK, DSI_CLK_OFF);\n"
                "error_panel_post_unprep:\n"
                "\t(void)dsi_panel_post_unprepare(display->panel);\n",
                "error_ctrl_deinit:\n"
                "\tdsi_display_unregister_error_handler(display);\n"
                "\t(void)dsi_display_ctrl_deinit(display);\n"
                "error_phy_disable:\n"
                "\t(void)dsi_display_phy_disable(display);\n"
                "error_ctrl_clk_off:\n"
                "\t(void)dsi_display_clk_ctrl(display->dsi_clk_handle,\n"
                "\t\t\tDSI_CORE_CLK, DSI_CLK_OFF);\n"
                "error_panel_post_unprep:\n"
                "\tif (!(mode->dsi_mode_flags & DSI_MODE_FLAG_POMS) &&\n"
                "\t    !is_skip_op_required(display))\n"
                "\t\t(void)dsi_panel_post_unprepare(display->panel);\n",
            ),
            (
                "\tcur_mode = display->panel->cur_mode;\n"
                "\tif (!cur_mode)\n"
                "\t\treturn 0;\n"
                "\n"
                "\troi_caps = &cur_mode->priv_info->roi_caps;\n"
                "\tif (req_rois->num_rects > roi_caps->num_roi) {\n",
                "\tcur_mode = display->panel->cur_mode;\n"
                "\tif (!cur_mode || !cur_mode->priv_info)\n"
                "\t\treturn 0;\n"
                "\n"
                "\troi_caps = &cur_mode->priv_info->roi_caps;\n"
                "\tif (req_rois->num_rects > roi_caps->num_roi) {\n",
            ),
            (
                "static int dsi_display_qsync(struct dsi_display *display, bool enable)\n"
                "{\n"
                "\tint i;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display->panel->qsync_caps.qsync_min_fps) {\n",
                "static int dsi_display_qsync(struct dsi_display *display, bool enable)\n"
                "{\n"
                "\tint i;\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display || !display->panel)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!display->panel->qsync_caps.qsync_min_fps) {\n",
            ),
            (
                "\tcur_mode = display->panel->cur_mode;\n"
                "\tif (!cur_mode)\n"
                "\t\treturn 0;\n"
                "\n"
                "\troi_caps = &cur_mode->priv_info->roi_caps;\n"
                "\tif (!roi_caps->enabled)\n",
                "\tcur_mode = display->panel->cur_mode;\n"
                "\tif (!cur_mode || !cur_mode->priv_info)\n"
                "\t\treturn 0;\n"
                "\n"
                "\troi_caps = &cur_mode->priv_info->roi_caps;\n"
                "\tif (!roi_caps->enabled)\n",
            ),
            (
                "int dsi_display_pre_kickoff(struct drm_connector *connector,\n"
                "\t\tstruct dsi_display *display,\n"
                "\t\tstruct msm_display_kickoff_params *params)\n"
                "{\n"
                "\tint rc = 0, ret = 0;\n"
                "\tint i;\n"
                "\n"
                "\t/* check and setup MISR */\n",
                "int dsi_display_pre_kickoff(struct drm_connector *connector,\n"
                "\t\tstruct dsi_display *display,\n"
                "\t\tstruct msm_display_kickoff_params *params)\n"
                "{\n"
                "\tint rc = 0, ret = 0;\n"
                "\tint i;\n"
                "\n"
                "\tif (!display || !display->panel || !params)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* check and setup MISR */\n",
            ),
            (
                "static void dsi_display_panel_id_notification(struct dsi_display *display)\n"
                "{\n"
                "\tif (display->panel_id != ~0x0 &&\n"
                "\t\tdisplay->ctrl[0].ctrl->panel_id_cb.event_cb) {\n",
                "static void dsi_display_panel_id_notification(struct dsi_display *display)\n"
                "{\n"
                "\tif (!display || !display->ctrl[0].ctrl)\n"
                "\t\treturn;\n"
                "\tif (display->panel_id != ~0x0 &&\n"
                "\t\tdisplay->ctrl[0].ctrl->panel_id_cb.event_cb) {\n",
            ),
            (
                "\t/* Block sending pps command if modeset is due to fps difference */\n"
                "\tif ((mode->priv_info->dsc_enabled ||\n"
                "\t\t\tmode->priv_info->vdc_enabled) &&\n",
                "\t/* Block sending pps command if modeset is due to fps difference */\n"
                "\tif (mode->priv_info &&\n"
                "\t    (mode->priv_info->dsc_enabled ||\n"
                "\t\t\tmode->priv_info->vdc_enabled) &&\n",
            ),
            (
                "int dsi_display_post_enable(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&display->display_lock);\n"
                "\n"
                "\tif (display->panel->cur_mode->dsi_mode_flags & DSI_MODE_FLAG_POMS) {\n",
                "int dsi_display_post_enable(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display || !display->panel) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&display->display_lock);\n"
                "\n"
                "\tif (display->panel->cur_mode &&\n"
                "\t    (display->panel->cur_mode->dsi_mode_flags & DSI_MODE_FLAG_POMS)) {\n",
            ),
            (
                "int dsi_display_pre_disable(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "int dsi_display_pre_disable(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display || !display->panel) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "int dsi_display_disable(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "int dsi_display_disable(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!display || !display->panel) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tdisplay = disp;\n"
                "\tmutex_lock(&display->display_lock);\n"
                "\tmemcpy(display->panel->dce_pps_cmd, pps_cmd, DSI_CMD_PPS_SIZE);\n",
                "\tdisplay = disp;\n"
                "\tif (!display->panel)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&display->display_lock);\n"
                "\tmemcpy(display->panel->dce_pps_cmd, pps_cmd, DSI_CMD_PPS_SIZE);\n",
            ),
            (
                "int dsi_display_unprepare(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0, i;\n"
                "\tstruct dsi_display_ctrl *ctrl;\n"
                "\n"
                "\tif (!display) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "int dsi_display_unprepare(struct dsi_display *display)\n"
                "{\n"
                "\tint rc = 0, i;\n"
                "\tstruct dsi_display_ctrl *ctrl;\n"
                "\n"
                "\tif (!display || !display->panel) {\n"
                "\t\tDSI_ERR(\"Invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
        ],
    )
