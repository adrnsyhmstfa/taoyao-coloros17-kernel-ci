"""Round 12 Wave 3 deep semantic audit fixes: drivers/clk/qcom core & SoC drivers.

Covers all 35 compiled `.o` sources (41,379 LOC across drivers/clk/qcom/):
  FIXED (22):
    - clk-alpha-pll.c
    - clk-aop-qmp.c
    - clk-branch.c
    - clk-debug.c
    - clk-hfpll.c
    - clk-opp.c
    - clk-pll.c
    - clk-rcg.c
    - clk-rcg2.c
    - clk-regmap-divider.c
    - clk-regmap-mux-div.c
    - clk-regmap-mux.c
    - clk-regmap.c
    - clk-rpmh.c
    - common.c
    - gdsc-regulator.c
    - gdsc.c
    - reset.c
    - vdd-class.c
    - camcc-lahaina.c
    - dispcc-lahaina.c
    - videocc-lahaina.c
  CLEAN (13):
    - clk-dummy.c
    - camcc-shima.c, camcc-yupik.c
    - dispcc-shima.c, dispcc-yupik.c
    - gcc-lahaina.c, gcc-shima.c, gcc-yupik.c
    - gpucc-lahaina.c, gpucc-shima.c, gpucc-yupik.c
    - videocc-shima.c, videocc-yupik.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 12 Wave 3 Qualcomm clock core and SoC driver audit fixes."""
    # =========================================================================
    # 1. drivers/clk/qcom/clk-alpha-pll.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-alpha-pll.c",
        "/* COS17_R12_W3_ALPHA_PLL_FIX */",
        "clk-alpha-pll.c wait_for_pll inverse bug, container_of type confusion, div-by-zero, OOB, VDD vote leaks, cal_l shift, zonda_evo disable & regmap_read checks",
        [
            # wait_for_pll: fix inverse==true returning 0 immediately when bit is still set
            (
                "\t\tif (inverse && !(val & mask))\n"
                "\t\t\treturn 0;\n"
                "\t\telse if ((val & mask) == mask)\n"
                "\t\t\treturn 0;",
                "\t\tif (inverse) { /* COS17_R12_W3_ALPHA_PLL_FIX */\n"
                "\t\t\tif (!(val & mask))\n"
                "\t\t\t\treturn 0;\n"
                "\t\t} else if ((val & mask) == mask) {\n"
                "\t\t\treturn 0;\n"
                "\t\t}",
            ),
            # alpha_pll_round_rate: guard prate == 0
            (
                "alpha_pll_round_rate(unsigned long rate, unsigned long prate, u32 *l, u64 *a,\n"
                "\t\t     u32 alpha_width)\n"
                "{\n"
                "\tu64 remainder;\n"
                "\tu64 quotient;\n"
                "\n"
                "\tquotient = rate;\n"
                "\tremainder = do_div(quotient, prate);",
                "alpha_pll_round_rate(unsigned long rate, unsigned long prate, u32 *l, u64 *a,\n"
                "\t\t     u32 alpha_width)\n"
                "{\n"
                "\tu64 remainder;\n"
                "\tu64 quotient;\n"
                "\n"
                "\tif (!prate) {\n"
                "\t\tif (l)\n"
                "\t\t\t*l = 0;\n"
                "\t\tif (a)\n"
                "\t\t\t*a = 0;\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tquotient = rate;\n"
                "\tremainder = do_div(quotient, prate);",
            ),
            # alpha_pll_find_vco: guard NULL vco_table or zero num_vco
            (
                "\tconst struct pll_vco *v = pll->vco_table;\n"
                "\tconst struct pll_vco *end = v + pll->num_vco;\n"
                "\n"
                "\tfor (; v < end; v++)",
                "\tconst struct pll_vco *v = pll->vco_table;\n"
                "\tconst struct pll_vco *end;\n"
                "\n"
                "\tif (!v || !pll->num_vco)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tend = v + pll->num_vco;\n"
                "\tfor (; v < end; v++)",
            ),
            # clk_alpha_pll_recalc_rate: check regmap_read return values
            (
                "\tu32 l, low, high, ctl;\n"
                "\tu64 a = 0, prate = parent_rate;\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 alpha_width = pll_alpha_width(pll);\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l);\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &ctl);\n"
                "\tif (ctl & PLL_ALPHA_EN) {\n"
                "\t\tregmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &low);\n"
                "\t\tif (alpha_width > 32) {\n"
                "\t\t\tregmap_read(pll->clkr.regmap, PLL_ALPHA_VAL_U(pll),\n"
                "\t\t\t\t    &high);\n"
                "\t\t\ta = (u64)high << 32 | low;\n"
                "\t\t} else {\n"
                "\t\t\ta = low & GENMASK(alpha_width - 1, 0);\n"
                "\t\t}\n"
                "\n"
                "\t\tif (alpha_width > ALPHA_BITWIDTH)\n"
                "\t\t\ta >>= alpha_width - ALPHA_BITWIDTH;\n"
                "\t}",
                "\tu32 l = 0, low = 0, high = 0, ctl = 0;\n"
                "\tu64 a = 0, prate = parent_rate;\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 alpha_width = pll_alpha_width(pll);\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &ctl))\n"
                "\t\treturn 0;\n"
                "\tif (ctl & PLL_ALPHA_EN) {\n"
                "\t\tif (regmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &low))\n"
                "\t\t\treturn 0;\n"
                "\t\tif (alpha_width > 32) {\n"
                "\t\t\tif (regmap_read(pll->clkr.regmap, PLL_ALPHA_VAL_U(pll),\n"
                "\t\t\t\t\t&high))\n"
                "\t\t\t\treturn 0;\n"
                "\t\t\ta = (u64)high << 32 | low;\n"
                "\t\t} else {\n"
                "\t\t\ta = low & GENMASK(alpha_width - 1, 0);\n"
                "\t\t}\n"
                "\n"
                "\t\tif (alpha_width > ALPHA_BITWIDTH)\n"
                "\t\t\ta >>= alpha_width - ALPHA_BITWIDTH;\n"
                "\t}",
            ),
            # find_vco_data: prevent &data[-1] OOB read when size == 0
            (
                "\tif (!data)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tfor (i = 0; i < size; i++) {\n"
                "\t\tif (rate == data[i].freq)\n"
                "\t\t\treturn &data[i];\n"
                "\t}\n"
                "\n"
                "\treturn &data[i - 1];",
                "\tif (!data || !size)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tfor (i = 0; i < size; i++) {\n"
                "\t\tif (rate == data[i].freq)\n"
                "\t\t\treturn &data[i];\n"
                "\t}\n"
                "\n"
                "\treturn &data[size - 1];",
            ),
            # __clk_alpha_pll_update_latch: check regmap_read return
            (
                "\tint ret;\n"
                "\tu32 mode;\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_MODE(pll), &mode);",
                "\tint ret;\n"
                "\tu32 mode = 0;\n"
                "\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_MODE(pll), &mode);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
            ),
            # __clk_alpha_pll_set_rate: remove invalid to_clk_alpha_pll_postdiv(hw) cast and propagate errors
            (
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tstruct clk_alpha_pll_postdiv *pll_postdiv =\n"
                "\t\tto_clk_alpha_pll_postdiv(hw);\n"
                "\tconst struct pll_vco *vco;\n"
                "\tconst struct pll_vco_data *data;\n"
                "\tu32 l, alpha_width = pll_alpha_width(pll);\n"
                "\tu64 a;\n"
                "\tunsigned long rrate;",
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tconst struct pll_vco *vco;\n"
                "\tconst struct pll_vco_data *data;\n"
                "\tu32 l, alpha_width = pll_alpha_width(pll);\n"
                "\tu64 a;\n"
                "\tunsigned long rrate;\n"
                "\tint ret;",
            ),
            (
                "\tif (data) {\n"
                "\t\tif (data->freq == rate)\n"
                "\t\t\tregmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t\tPLL_POST_DIV_MASK(pll_postdiv)\n"
                "\t\t\t\t<< PLL_POST_DIV_SHIFT,\n"
                "\t\t\t\tdata->post_div_val << PLL_POST_DIV_SHIFT);\n"
                "\t\telse\n"
                "\t\t\tregmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t\t\tPLL_POST_DIV_MASK(pll_postdiv)\n"
                "\t\t\t\t\t<< PLL_POST_DIV_SHIFT,\n"
                "\t\t\t\t\t0x0 << PLL_VCO_SHIFT);\n"
                "\t}\n"
                "\n"
                "\tregmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t   PLL_ALPHA_EN, PLL_ALPHA_EN);\n"
                "\n"
                "\tif (is_enabled(&pll->clkr.hw) &&\n"
                "\t\t(pll->flags & SUPPORTS_DYNAMIC_UPDATE))\n"
                "\t\tclk_alpha_pll_dynamic_update(pll);\n"
                "\n"
                "\tif (!is_enabled(&pll->clkr.hw) &&\n"
                "\t\t!(pll->flags & SUPPORTS_DYNAMIC_UPDATE))\n"
                "\t\tclk_alpha_pll_enable(hw);",
                "\tif (data) {\n"
                "\t\tif (data->freq == rate)\n"
                "\t\t\tregmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t\tGENMASK(3, 0) << PLL_POST_DIV_SHIFT,\n"
                "\t\t\t\tdata->post_div_val << PLL_POST_DIV_SHIFT);\n"
                "\t\telse\n"
                "\t\t\tregmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t\t\tGENMASK(3, 0) << PLL_POST_DIV_SHIFT,\n"
                "\t\t\t\t\t0x0 << PLL_POST_DIV_SHIFT);\n"
                "\t}\n"
                "\n"
                "\tregmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t   PLL_ALPHA_EN, PLL_ALPHA_EN);\n"
                "\n"
                "\tif (is_enabled(&pll->clkr.hw) &&\n"
                "\t\t(pll->flags & SUPPORTS_DYNAMIC_UPDATE)) {\n"
                "\t\tret = clk_alpha_pll_dynamic_update(pll);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tif (!is_enabled(&pll->clkr.hw) &&\n"
                "\t\t!(pll->flags & SUPPORTS_DYNAMIC_UPDATE)) {\n"
                "\t\tret = clk_alpha_pll_enable(hw);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}",
            ),
            # clk_alpha_pll_round_rate: guard !prate / !*prate and !pll->num_vco
            (
                "\tif (rate < pll->min_supported_freq)\n"
                "\t\treturn pll->min_supported_freq;\n"
                "\n"
                "\trate = alpha_pll_round_rate(rate, *prate, &l, &a, alpha_width);\n"
                "\tif (!pll->vco_table || alpha_pll_find_vco(pll, rate))\n"
                "\t\treturn rate;\n"
                "\n"
                "\tmin_freq = pll->vco_table[0].min_freq;\n"
                "\tmax_freq = pll->vco_table[pll->num_vco - 1].max_freq;",
                "\tif (!prate || !*prate)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (rate < pll->min_supported_freq)\n"
                "\t\treturn pll->min_supported_freq;\n"
                "\n"
                "\trate = alpha_pll_round_rate(rate, *prate, &l, &a, alpha_width);\n"
                "\tif (!pll->vco_table || !pll->num_vco || alpha_pll_find_vco(pll, rate))\n"
                "\t\treturn rate;\n"
                "\n"
                "\tmin_freq = pll->vco_table[0].min_freq;\n"
                "\tmax_freq = pll->vco_table[pll->num_vco - 1].max_freq;",
            ),
            # alpha_huayra_pll_round_rate: guard prate == 0
            (
                "static unsigned long\n"
                "alpha_huayra_pll_round_rate(unsigned long rate, unsigned long prate,\n"
                "\t\t\t    u32 *l, u32 *a)\n"
                "{\n"
                "\tu64 remainder;\n"
                "\tu64 quotient;\n"
                "\n"
                "\tquotient = rate;\n"
                "\tremainder = do_div(quotient, prate);",
                "static unsigned long\n"
                "alpha_huayra_pll_round_rate(unsigned long rate, unsigned long prate,\n"
                "\t\t\t    u32 *l, u32 *a)\n"
                "{\n"
                "\tu64 remainder;\n"
                "\tu64 quotient;\n"
                "\n"
                "\tif (!prate) {\n"
                "\t\tif (l)\n"
                "\t\t\t*l = 0;\n"
                "\t\tif (a)\n"
                "\t\t\t*a = 0;\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tquotient = rate;\n"
                "\tremainder = do_div(quotient, prate);",
            ),
            # alpha_pll_huayra_recalc_rate: check regmap_read and guard alpha_n == 0
            (
                "\tu32 l, alpha = 0, ctl, alpha_m, alpha_n;\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l);\n"
                "\tregmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &ctl);\n"
                "\n"
                "\tif (ctl & PLL_ALPHA_EN) {\n"
                "\t\tregmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &alpha);",
                "\tu32 l = 0, alpha = 0, ctl = 0, alpha_m, alpha_n;\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l))\n"
                "\t\treturn 0;\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &ctl))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (ctl & PLL_ALPHA_EN) {\n"
                "\t\tif (regmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &alpha))\n"
                "\t\t\treturn 0;",
            ),
            (
                "\t\talpha_m = alpha >> PLL_HUAYRA_M_SHIFT & PLL_HUAYRA_M_MASK;\n"
                "\t\talpha_n = alpha >> PLL_HUAYRA_N_SHIFT & PLL_HUAYRA_N_MASK;\n"
                "\n"
                "\t\trate *= l;",
                "\t\talpha_m = alpha >> PLL_HUAYRA_M_SHIFT & PLL_HUAYRA_M_MASK;\n"
                "\t\talpha_n = alpha >> PLL_HUAYRA_N_SHIFT & PLL_HUAYRA_N_MASK;\n"
                "\t\tif (!alpha_n)\n"
                "\t\t\treturn 0;\n"
                "\n"
                "\t\trate *= l;",
            ),
            # alpha_pll_huayra_set_rate: check regmap_read return
            (
                "\tu32 l, a, ctl, cur_alpha = 0;\n"
                "\n"
                "\trate = alpha_huayra_pll_round_rate(rate, prate, &l, &a);\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &ctl);\n"
                "\n"
                "\tif (ctl & PLL_ALPHA_EN)\n"
                "\t\tregmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &cur_alpha);",
                "\tu32 l = 0, a = 0, ctl = 0, cur_alpha = 0;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!prate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trate = alpha_huayra_pll_round_rate(rate, prate, &l, &a);\n"
                "\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &ctl);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tif (ctl & PLL_ALPHA_EN) {\n"
                "\t\tret = regmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll),\n"
                "\t\t\t\t  &cur_alpha);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}",
            ),
            # alpha_pll_huayra_round_rate: guard !prate / !*prate
            (
                "static long alpha_pll_huayra_round_rate(struct clk_hw *hw, unsigned long rate,\n"
                "\t\t\t\t\tunsigned long *prate)\n"
                "{\n"
                "\tu32 l, a;\n"
                "\n"
                "\treturn alpha_huayra_pll_round_rate(rate, *prate, &l, &a);\n"
                "}",
                "static long alpha_pll_huayra_round_rate(struct clk_hw *hw, unsigned long rate,\n"
                "\t\t\t\t\tunsigned long *prate)\n"
                "{\n"
                "\tu32 l, a;\n"
                "\n"
                "\tif (!prate || !*prate)\n"
                "\t\treturn 0;\n"
                "\n"
                "\treturn alpha_huayra_pll_round_rate(rate, *prate, &l, &a);\n"
                "}",
            ),
            # clk_trion_pll_recalc_rate: check regmap_read
            (
                "clk_trion_pll_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l, frac, alpha_width = pll_alpha_width(pll);\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l);\n"
                "\tregmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac);",
                "clk_trion_pll_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l = 0, frac = 0, alpha_width = pll_alpha_width(pll);\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l))\n"
                "\t\treturn 0;\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac))\n"
                "\t\treturn 0;",
            ),
            # clk_trion_pll_set_rate: check regmap_read on ACK_LATCH
            (
                "\tudelay(1);\n"
                "\tregmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (!(regval & ALPHA_PLL_ACK_LATCH)) {",
                "\tudelay(1);\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tif (!(regval & ALPHA_PLL_ACK_LATCH)) {",
            ),
            # clk_trion_pll_prepare: unprepare regmap on error & check regmap_read
            (
                "\t/* Return early if calibration is not needed. */\n"
                "\tregmap_read(pll->clkr.regmap, PLL_STATUS(pll), &regval);\n"
                "\tif (regval & TRION_PCAL_DONE)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tret = clk_trion_pll_enable(hw);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tclk_trion_pll_disable(hw);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void clk_trion_pll_list_registers",
                "\t/* Return early if calibration is not needed. */\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_STATUS(pll), &regval);\n"
                "\tif (ret) {\n"
                "\t\tclk_unprepare_regmap(hw);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tif (regval & TRION_PCAL_DONE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tret = clk_trion_pll_enable(hw);\n"
                "\tif (ret) {\n"
                "\t\tclk_unprepare_regmap(hw);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tclk_trion_pll_disable(hw);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void clk_trion_pll_list_registers",
            ),
            # clk_trion_pll_list_registers: u32 val = 0
            (
                "static void clk_trion_pll_list_registers(struct seq_file *f, struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i, val;",
                "static void clk_trion_pll_list_registers(struct seq_file *f, struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i;\n"
                "\tu32 val = 0;",
            ),
            # clk_zonda_pll_configure: guard !config and return 0 if already enabled
            (
                "int clk_zonda_pll_configure(struct clk_alpha_pll *pll, struct regmap *regmap,\n"
                "\t\t\t\tconst struct alpha_pll_config *config)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tret = __zonda_pll_is_enabled(pll, regmap);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
                "int clk_zonda_pll_configure(struct clk_alpha_pll *pll, struct regmap *regmap,\n"
                "\t\t\t\tconst struct alpha_pll_config *config)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (!config)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = __zonda_pll_is_enabled(pll, regmap);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\tif (ret)\n"
                "\t\treturn 0;",
            ),
            # clk_zonda_pll_recalc_rate: check regmap_read
            (
                "clk_zonda_pll_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l, frac;\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l);\n"
                "\tregmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac);",
                "clk_zonda_pll_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l = 0, frac = 0;\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l))\n"
                "\t\treturn 0;\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac))\n"
                "\t\treturn 0;",
            ),
            # clk_alpha_pll_list_registers: u32 val = 0
            (
                "static void clk_alpha_pll_list_registers(struct seq_file *f, struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i, val;",
                "static void clk_alpha_pll_list_registers(struct seq_file *f, struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i;\n"
                "\tu32 val = 0;",
            ),
            # clk_alpha_pll_huayra_list_registers: u32 val = 0
            (
                "static void clk_alpha_pll_huayra_list_registers(struct seq_file *f,\n"
                "\t\t\t\t\t\t\tstruct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i, val;",
                "static void clk_alpha_pll_huayra_list_registers(struct seq_file *f,\n"
                "\t\t\t\t\t\t\tstruct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i;\n"
                "\tu32 val = 0;",
            ),
            # clk_alpha_pll_zonda_list_registers: u32 val = 0
            (
                "static void clk_alpha_pll_zonda_list_registers(struct seq_file *f,\n"
                "\t\t\t\t\t\t\tstruct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i, val;",
                "static void clk_alpha_pll_zonda_list_registers(struct seq_file *f,\n"
                "\t\t\t\t\t\t\tstruct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i;\n"
                "\tu32 val = 0;",
            ),
            # clk_alpha_pll_postdiv_recalc_rate: check regmap_read
            (
                "clk_alpha_pll_postdiv_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll_postdiv *pll = to_clk_alpha_pll_postdiv(hw);\n"
                "\tu32 ctl;\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &ctl);",
                "clk_alpha_pll_postdiv_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll_postdiv *pll = to_clk_alpha_pll_postdiv(hw);\n"
                "\tu32 ctl = 0;\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &ctl))\n"
                "\t\treturn 0;",
            ),
            # clk_alpha_pll_postdiv_round_ro_rate: check prate, regmap_read, clk_hw_round_rate
            (
                "\tstruct clk_alpha_pll_postdiv *pll = to_clk_alpha_pll_postdiv(hw);\n"
                "\tstruct clk_hw *parent_hw;\n"
                "\tu32 ctl, div;\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &ctl);\n"
                "\n"
                "\tctl >>= PLL_POST_DIV_SHIFT;\n"
                "\tctl &= BIT(pll->width) - 1;\n"
                "\tdiv = 1 << fls(ctl);\n"
                "\n"
                "\tif (clk_hw_get_flags(hw) & CLK_SET_RATE_PARENT) {\n"
                "\t\tparent_hw = clk_hw_get_parent(hw);\n"
                "\t\tif (!parent_hw)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\t*prate = clk_hw_round_rate(parent_hw, div * rate);\n"
                "\t}",
                "\tstruct clk_alpha_pll_postdiv *pll = to_clk_alpha_pll_postdiv(hw);\n"
                "\tstruct clk_hw *parent_hw;\n"
                "\tu32 ctl = 0, div;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!prate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &ctl);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tctl >>= PLL_POST_DIV_SHIFT;\n"
                "\tctl &= BIT(pll->width) - 1;\n"
                "\tdiv = 1 << fls(ctl);\n"
                "\n"
                "\tif (clk_hw_get_flags(hw) & CLK_SET_RATE_PARENT) {\n"
                "\t\tparent_hw = clk_hw_get_parent(hw);\n"
                "\t\tif (!parent_hw)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\t*prate = clk_hw_round_rate(parent_hw, div * rate);\n"
                "\t}",
            ),
            # clk_alpha_pll_postdiv_set_rate: guard !rate div-by-zero and !parent_rate underflow
            (
                "\t/* 16 -> 0xf, 8 -> 0x7, 4 -> 0x3, 2 -> 0x1, 1 -> 0x0 */\n"
                "\tdiv = DIV_ROUND_UP_ULL(parent_rate, rate) - 1;",
                "\tif (!rate || !parent_rate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* 16 -> 0xf, 8 -> 0x7, 4 -> 0x3, 2 -> 0x1, 1 -> 0x0 */\n"
                "\tdiv = DIV_ROUND_UP_ULL(parent_rate, rate) - 1;",
            ),
            # alpha_pll_fabia_recalc_rate: check regmap_read
            (
                "static unsigned long alpha_pll_fabia_recalc_rate(struct clk_hw *hw,\n"
                "\t\t\t\t\t\tunsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l, frac, alpha_width = pll_alpha_width(pll);\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l);\n"
                "\tregmap_read(pll->clkr.regmap, PLL_FRAC(pll), &frac);",
                "static unsigned long alpha_pll_fabia_recalc_rate(struct clk_hw *hw,\n"
                "\t\t\t\t\t\tunsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l = 0, frac = 0, alpha_width = pll_alpha_width(pll);\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l))\n"
                "\t\treturn 0;\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_FRAC(pll), &frac))\n"
                "\t\treturn 0;",
            ),
            # clk_fabia_pll_list_registers: u32 val = 0
            (
                "static void clk_fabia_pll_list_registers(struct seq_file *f, struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i, val;",
                "static void clk_fabia_pll_list_registers(struct seq_file *f, struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i;\n"
                "\tu32 val = 0;",
            ),
            # clk_alpha_pll_postdiv_fabia_recalc_rate: return 0 (not negative) on error, guard table & div
            (
                "\tret = regmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &val);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tval >>= pll->post_div_shift;\n"
                "\tval &= BIT(pll->width) - 1;\n"
                "\n"
                "\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\tif (pll->post_div_table[i].val == val) {\n"
                "\t\t\tdiv = pll->post_div_table[i].div;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn (parent_rate / div);",
                "\tret = regmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &val);\n"
                "\tif (ret)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tval >>= pll->post_div_shift;\n"
                "\tval &= BIT(pll->width) - 1;\n"
                "\n"
                "\tif (pll->post_div_table) {\n"
                "\t\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\t\tif (pll->post_div_table[i].val == val) {\n"
                "\t\t\t\tdiv = pll->post_div_table[i].div;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn div ? (parent_rate / div) : 0;",
            ),
            # clk_trion_pll_postdiv_recalc_rate: return 0 (not -EINVAL), check regmap_read & div
            (
                "\tif (!pll->post_div_table) {\n"
                "\t\tpr_err(\"Missing the post_div_table for the PLL\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tregmap_read(regmap, PLL_USER_CTL(pll), &val);\n"
                "\n"
                "\tval >>= pll->post_div_shift;\n"
                "\tval &= PLL_POST_DIV_MASK(pll);\n"
                "\n"
                "\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\tif (pll->post_div_table[i].val == val) {\n"
                "\t\t\tdiv = pll->post_div_table[i].div;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn (parent_rate / div);",
                "\tif (!pll->post_div_table) {\n"
                "\t\tpr_err(\"Missing the post_div_table for the PLL\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (regmap_read(regmap, PLL_USER_CTL(pll), &val))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tval >>= pll->post_div_shift;\n"
                "\tval &= PLL_POST_DIV_MASK(pll);\n"
                "\n"
                "\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\tif (pll->post_div_table[i].val == val) {\n"
                "\t\t\tdiv = pll->post_div_table[i].div;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn div ? (parent_rate / div) : 0;",
            ),
            # clk_trion_pll_postdiv_set_rate: guard !rate and unmatched div
            (
                "clk_trion_pll_postdiv_set_rate(struct clk_hw *hw, unsigned long rate,\n"
                "\t\t\t       unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll_postdiv *pll = to_clk_alpha_pll_postdiv(hw);\n"
                "\tstruct regmap *regmap = pll->clkr.regmap;\n"
                "\tint i, val = 0, div;\n"
                "\n"
                "\tif (!pll->post_div_table) {\n"
                "\t\tpr_err(\"Missing the post_div_table for the PLL\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdiv = DIV_ROUND_UP_ULL(parent_rate, rate);\n"
                "\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\tif (pll->post_div_table[i].div == div) {\n"
                "\t\t\tval = pll->post_div_table[i].val;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn regmap_update_bits(regmap, PLL_USER_CTL(pll),",
                "clk_trion_pll_postdiv_set_rate(struct clk_hw *hw, unsigned long rate,\n"
                "\t\t\t       unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll_postdiv *pll = to_clk_alpha_pll_postdiv(hw);\n"
                "\tstruct regmap *regmap = pll->clkr.regmap;\n"
                "\tint i, val = 0, div;\n"
                "\n"
                "\tif (!pll->post_div_table) {\n"
                "\t\tpr_err(\"Missing the post_div_table for the PLL\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!rate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdiv = DIV_ROUND_UP_ULL(parent_rate, rate);\n"
                "\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\tif (pll->post_div_table[i].div == div) {\n"
                "\t\t\tval = pll->post_div_table[i].val;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (i == pll->num_post_div)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn regmap_update_bits(regmap, PLL_USER_CTL(pll),",
            ),
            # clk_alpha_pll_postdiv_fabia_set_rate: guard !rate, !table, reset val (no stale PLL_MODE leak!)
            (
                "\tif (val & PLL_VOTE_FSM_ENA)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tdiv = DIV_ROUND_UP_ULL(parent_rate, rate);\n"
                "\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\tif (pll->post_div_table[i].div == div) {\n"
                "\t\t\tval = pll->post_div_table[i].val;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn regmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t\t(BIT(pll->width) - 1) << pll->post_div_shift,\n"
                "\t\t\t\tval << pll->post_div_shift);",
                "\tif (val & PLL_VOTE_FSM_ENA)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!pll->post_div_table || !rate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdiv = DIV_ROUND_UP_ULL(parent_rate, rate);\n"
                "\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\tif (pll->post_div_table[i].div == div) {\n"
                "\t\t\tval = pll->post_div_table[i].val;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (i == pll->num_post_div)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn regmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t\t(BIT(pll->width) - 1) << pll->post_div_shift,\n"
                "\t\t\t\tval << pll->post_div_shift);",
            ),
            # clk_lucid_pll_configure: guard !config and check ret < 0
            (
                "void clk_lucid_pll_configure(struct clk_alpha_pll *pll, struct regmap *regmap,\n"
                "\t\t\t\tconst struct alpha_pll_config *config)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tret = lucid_pll_is_enabled(pll, regmap);\n"
                "\tif (ret)\n"
                "\t\treturn;",
                "void clk_lucid_pll_configure(struct clk_alpha_pll *pll, struct regmap *regmap,\n"
                "\t\t\t\tconst struct alpha_pll_config *config)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (!config)\n"
                "\t\treturn;\n"
                "\n"
                "\tret = lucid_pll_is_enabled(pll, regmap);\n"
                "\tif (ret)\n"
                "\t\treturn;",
            ),
            # alpha_pll_lucid_prepare: unprepare regmap on error & check regmap_read
            (
                "\t/* Return early if calibration is not needed. */\n"
                "\tregmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (regval & LUCID_PCAL_DONE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (pll->config) {\n"
                "\t\t/*\n"
                "\t\t * Reconfigure the PLL if CAL_L_VAL is 0 (which implies that all\n"
                "\t\t * clock controller registers have been reset).\n"
                "\t\t */\n"
                "\t\tregmap_read(pll->clkr.regmap, PLL_CAL_L_VAL(pll), &regval);\n"
                "\t\tif (!regval) {\n"
                "\t\t\tpr_debug(\"reconfiguring %s after it was reset\\n\",\n"
                "\t\t\t\tclk_hw_get_name(hw));\n"
                "\t\t\tclk_lucid_pll_configure(pll, pll->clkr.regmap,\n"
                "\t\t\t\t\t\tpll->config);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tp = clk_hw_get_parent(hw);\n"
                "\tif (!p)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tprate = clk_hw_get_rate(p);\n"
                "\tif (!prate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = alpha_pll_lucid_enable(hw);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\talpha_pll_lucid_disable(hw);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static unsigned long\n"
                "alpha_pll_lucid_recalc_rate",
                "\t/* Return early if calibration is not needed. */\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (ret)\n"
                "\t\tgoto err_unprepare;\n"
                "\tif (regval & LUCID_PCAL_DONE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (pll->config) {\n"
                "\t\t/*\n"
                "\t\t * Reconfigure the PLL if CAL_L_VAL is 0 (which implies that all\n"
                "\t\t * clock controller registers have been reset).\n"
                "\t\t */\n"
                "\t\tret = regmap_read(pll->clkr.regmap, PLL_CAL_L_VAL(pll), &regval);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto err_unprepare;\n"
                "\t\tif (!regval) {\n"
                "\t\t\tpr_debug(\"reconfiguring %s after it was reset\\n\",\n"
                "\t\t\t\tclk_hw_get_name(hw));\n"
                "\t\t\tclk_lucid_pll_configure(pll, pll->clkr.regmap,\n"
                "\t\t\t\t\t\tpll->config);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tp = clk_hw_get_parent(hw);\n"
                "\tif (!p) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_unprepare;\n"
                "\t}\n"
                "\n"
                "\tprate = clk_hw_get_rate(p);\n"
                "\tif (!prate) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_unprepare;\n"
                "\t}\n"
                "\n"
                "\tret = alpha_pll_lucid_enable(hw);\n"
                "\tif (ret)\n"
                "\t\tgoto err_unprepare;\n"
                "\n"
                "\talpha_pll_lucid_disable(hw);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_unprepare:\n"
                "\tclk_unprepare_regmap(hw);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static unsigned long\n"
                "alpha_pll_lucid_recalc_rate",
            ),
            # alpha_pll_lucid_recalc_rate: check regmap_read
            (
                "alpha_pll_lucid_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l, frac;\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l);\n"
                "\tregmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac);",
                "alpha_pll_lucid_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l = 0, frac = 0;\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l))\n"
                "\t\treturn 0;\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac))\n"
                "\t\treturn 0;",
            ),
            # alpha_pll_lucid_set_rate: check regmap_read before checking UPDATE_BYPASS/ACK_LATCH
            (
                "\t/* Wait for 2 reference cycles before checking the ACK bit. */\n"
                "\tudelay(1);\n"
                "\tregmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (!(regval & PLL_UPDATE_BYPASS)) {",
                "\t/* Wait for 2 reference cycles before checking the ACK bit. */\n"
                "\tudelay(1);\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tif (!(regval & PLL_UPDATE_BYPASS)) {",
            ),
            # clk_lucid_5lpe_pll_configure: guard !config and return 0 if already enabled
            (
                "int clk_lucid_5lpe_pll_configure(struct clk_alpha_pll *pll,\n"
                "\t\tstruct regmap *regmap,\tconst struct alpha_pll_config *config)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tret = lucid_pll_is_enabled(pll, regmap);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
                "int clk_lucid_5lpe_pll_configure(struct clk_alpha_pll *pll,\n"
                "\t\tstruct regmap *regmap,\tconst struct alpha_pll_config *config)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (!config)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = lucid_pll_is_enabled(pll, regmap);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\tif (ret)\n"
                "\t\treturn 0;",
            ),
            # alpha_pll_lucid_5lpe_prepare: unprepare regmap on error & check regmap_read
            (
                "\t/* Return early if calibration is not needed. */\n"
                "\tregmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (regval & LUCID_5LPE_PCAL_DONE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (pll->config) {\n"
                "\t\t/*\n"
                "\t\t * Reconfigure the PLL if CAL_L_VAL is 0 (which implies that all\n"
                "\t\t * clock controller registers have been reset).\n"
                "\t\t */\n"
                "\t\tregmap_read(pll->clkr.regmap, PLL_CAL_L_VAL(pll), &regval);\n"
                "\t\tif (!regval) {\n"
                "\t\t\tpr_debug(\"reconfiguring %s after it was reset\\n\",\n"
                "\t\t\t\tclk_hw_get_name(hw));\n"
                "\t\t\tret = clk_lucid_5lpe_pll_configure(pll,\n"
                "\t\t\t\tpll->clkr.regmap, pll->config);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tpr_err(\"pll configuration failed: %u\\n\", ret);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tp = clk_hw_get_parent(hw);\n"
                "\tif (!p)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tprate = clk_hw_get_rate(p);\n"
                "\tif (!prate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = alpha_pll_lucid_5lpe_enable(hw);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\talpha_pll_lucid_5lpe_disable(hw);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int alpha_pll_lucid_5lpe_set_rate",
                "\t/* Return early if calibration is not needed. */\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (ret)\n"
                "\t\tgoto err_unprepare;\n"
                "\tif (regval & LUCID_5LPE_PCAL_DONE)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (pll->config) {\n"
                "\t\t/*\n"
                "\t\t * Reconfigure the PLL if CAL_L_VAL is 0 (which implies that all\n"
                "\t\t * clock controller registers have been reset).\n"
                "\t\t */\n"
                "\t\tret = regmap_read(pll->clkr.regmap, PLL_CAL_L_VAL(pll), &regval);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto err_unprepare;\n"
                "\t\tif (!regval) {\n"
                "\t\t\tpr_debug(\"reconfiguring %s after it was reset\\n\",\n"
                "\t\t\t\tclk_hw_get_name(hw));\n"
                "\t\t\tret = clk_lucid_5lpe_pll_configure(pll,\n"
                "\t\t\t\tpll->clkr.regmap, pll->config);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tpr_err(\"pll configuration failed: %d\\n\", ret);\n"
                "\t\t\t\tgoto err_unprepare;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tp = clk_hw_get_parent(hw);\n"
                "\tif (!p) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_unprepare;\n"
                "\t}\n"
                "\n"
                "\tprate = clk_hw_get_rate(p);\n"
                "\tif (!prate) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_unprepare;\n"
                "\t}\n"
                "\n"
                "\tret = alpha_pll_lucid_5lpe_enable(hw);\n"
                "\tif (ret)\n"
                "\t\tgoto err_unprepare;\n"
                "\n"
                "\talpha_pll_lucid_5lpe_disable(hw);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_unprepare:\n"
                "\tclk_unprepare_regmap(hw);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int alpha_pll_lucid_5lpe_set_rate",
            ),
            # alpha_pll_lucid_5lpe_set_rate: check regmap_read on ACK_LATCH
            (
                "\t\t/* Wait for 2 reference cycles before checking the ACK bit. */\n"
                "\t\tudelay(1);\n"
                "\t\tregmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\t\tif (!(regval & LUCID_5LPE_ALPHA_PLL_ACK_LATCH)) {",
                "\t\t/* Wait for 2 reference cycles before checking the ACK bit. */\n"
                "\t\tudelay(1);\n"
                "\t\tret = regmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\tif (!(regval & LUCID_5LPE_ALPHA_PLL_ACK_LATCH)) {",
            ),
            # clk_lucid_5lpe_pll_postdiv_set_rate: guard !rate and unmatched div (no stale PLL_USER_CTL leak)
            (
                "\tif (val & PLL_5LPE_ENABLE_VOTE_RUN)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!pll->post_div_table) {\n"
                "\t\tpr_err(\"Missing the post_div_table for the PLL\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdiv = DIV_ROUND_UP_ULL((u64)parent_rate, rate);\n"
                "\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\tif (pll->post_div_table[i].div == div) {\n"
                "\t\t\tval = pll->post_div_table[i].val;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn regmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t\t(BIT(pll->width) - 1) << pll->post_div_shift,\n"
                "\t\t\t\tval << pll->post_div_shift);\n"
                "}\n"
                "\n"
                "static int alpha_pll_lucid_is_enabled",
                "\tif (val & PLL_5LPE_ENABLE_VOTE_RUN)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!pll->post_div_table || !rate) {\n"
                "\t\tpr_err(\"Missing the post_div_table or zero rate for the PLL\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdiv = DIV_ROUND_UP_ULL((u64)parent_rate, rate);\n"
                "\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\tif (pll->post_div_table[i].div == div) {\n"
                "\t\t\tval = pll->post_div_table[i].val;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (i == pll->num_post_div)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn regmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t\t(BIT(pll->width) - 1) << pll->post_div_shift,\n"
                "\t\t\t\tval << pll->post_div_shift);\n"
                "}\n"
                "\n"
                "static int alpha_pll_lucid_is_enabled",
            ),
            # lucid_pll_list_registers: u32 val = 0
            (
                "static void lucid_pll_list_registers(struct seq_file *f,\n"
                "\t\tstruct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i, val;",
                "static void lucid_pll_list_registers(struct seq_file *f,\n"
                "\t\tstruct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i;\n"
                "\tu32 val = 0;",
            ),
            # clk_lucid_evo_pll_configure: guard !config, return 0 if enabled, shift cal_l into [31:16]
            (
                "int clk_lucid_evo_pll_configure(struct clk_alpha_pll *pll,\n"
                "\t\tstruct regmap *regmap, const struct alpha_pll_config *config)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tret = lucid_pll_is_enabled(pll, regmap);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tif (config->l)\n"
                "\t\tret |= regmap_update_bits(regmap, PLL_L_VAL(pll),\n"
                "\t\t\t\t\tLUCID_EVO_PLL_L_VAL_MASK, config->l);\n"
                "\n"
                "\tif (config->cal_l)\n"
                "\t\tret |= regmap_update_bits(regmap, PLL_L_VAL(pll),\n"
                "\t\t\t\tLUCID_EVO_PLL_CAL_L_VAL_MASK, config->cal_l);\n"
                "\telse\n"
                "\t\tret |= regmap_update_bits(regmap, PLL_L_VAL(pll),\n"
                "\t\t\tLUCID_EVO_PLL_CAL_L_VAL_MASK, LUCID_PLL_CAL_VAL);",
                "int clk_lucid_evo_pll_configure(struct clk_alpha_pll *pll,\n"
                "\t\tstruct regmap *regmap, const struct alpha_pll_config *config)\n"
                "{\n"
                "\tint ret;\n"
                "\tu32 cal_l;\n"
                "\n"
                "\tif (!config)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = lucid_pll_is_enabled(pll, regmap);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\tif (ret)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (config->l)\n"
                "\t\tret |= regmap_update_bits(regmap, PLL_L_VAL(pll),\n"
                "\t\t\t\t\tLUCID_EVO_PLL_L_VAL_MASK, config->l);\n"
                "\n"
                "\tif (config->cal_l) {\n"
                "\t\tcal_l = (config->cal_l & LUCID_EVO_PLL_CAL_L_VAL_MASK) ?\n"
                "\t\t\tconfig->cal_l : (config->cal_l << 16);\n"
                "\t\tret |= regmap_update_bits(regmap, PLL_L_VAL(pll),\n"
                "\t\t\t\tLUCID_EVO_PLL_CAL_L_VAL_MASK, cal_l);\n"
                "\t} else {\n"
                "\t\tret |= regmap_update_bits(regmap, PLL_L_VAL(pll),\n"
                "\t\t\tLUCID_EVO_PLL_CAL_L_VAL_MASK, LUCID_PLL_CAL_VAL << 16);\n"
                "\t}",
            ),
            # alpha_pll_lucid_evo_prepare: unprepare regmap on error & check regmap_read
            (
                "\t/* Return early if calibration is not needed. */\n"
                "\tregmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (!(regval & LUCID_EVO_PCAL_NOT_DONE))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (pll->config) {\n"
                "\t\t/*\n"
                "\t\t * Reconfigure the PLL if CAL_L_VAL is 0 (which implies that all\n"
                "\t\t * clock controller registers have been reset).\n"
                "\t\t */\n"
                "\t\tregmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &regval);\n"
                "\t\tregval &= LUCID_EVO_PLL_CAL_L_VAL_MASK;\n"
                "\t\tif (!regval) {\n"
                "\t\t\tpr_debug(\"reconfiguring %s after it was reset\\n\",\n"
                "\t\t\t\tclk_hw_get_name(hw));\n"
                "\t\t\tret = clk_lucid_evo_pll_configure(pll,\n"
                "\t\t\t\tpll->clkr.regmap, pll->config);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tpr_err(\"pll configuration failed: %u\\n\", ret);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tp = clk_hw_get_parent(hw);\n"
                "\tif (!p)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tprate = clk_hw_get_rate(p);\n"
                "\tif (!prate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = alpha_pll_lucid_evo_enable(hw);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\talpha_pll_lucid_evo_disable(hw);\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static unsigned long\n"
                "alpha_pll_lucid_evo_recalc_rate",
                "\t/* Return early if calibration is not needed. */\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (ret)\n"
                "\t\tgoto err_unprepare;\n"
                "\tif (!(regval & LUCID_EVO_PCAL_NOT_DONE))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (pll->config) {\n"
                "\t\t/*\n"
                "\t\t * Reconfigure the PLL if CAL_L_VAL is 0 (which implies that all\n"
                "\t\t * clock controller registers have been reset).\n"
                "\t\t */\n"
                "\t\tret = regmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &regval);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto err_unprepare;\n"
                "\t\tregval &= LUCID_EVO_PLL_CAL_L_VAL_MASK;\n"
                "\t\tif (!regval) {\n"
                "\t\t\tpr_debug(\"reconfiguring %s after it was reset\\n\",\n"
                "\t\t\t\tclk_hw_get_name(hw));\n"
                "\t\t\tret = clk_lucid_evo_pll_configure(pll,\n"
                "\t\t\t\tpll->clkr.regmap, pll->config);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tpr_err(\"pll configuration failed: %d\\n\", ret);\n"
                "\t\t\t\tgoto err_unprepare;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tp = clk_hw_get_parent(hw);\n"
                "\tif (!p) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_unprepare;\n"
                "\t}\n"
                "\n"
                "\tprate = clk_hw_get_rate(p);\n"
                "\tif (!prate) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_unprepare;\n"
                "\t}\n"
                "\n"
                "\tret = alpha_pll_lucid_evo_enable(hw);\n"
                "\tif (ret)\n"
                "\t\tgoto err_unprepare;\n"
                "\n"
                "\talpha_pll_lucid_evo_disable(hw);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_unprepare:\n"
                "\tclk_unprepare_regmap(hw);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static unsigned long\n"
                "alpha_pll_lucid_evo_recalc_rate",
            ),
            # alpha_pll_lucid_evo_recalc_rate: check regmap_read
            (
                "alpha_pll_lucid_evo_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l, frac;\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l);\n"
                "\tl &= LUCID_EVO_PLL_L_VAL_MASK;\n"
                "\tregmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac);",
                "alpha_pll_lucid_evo_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l = 0, frac = 0;\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l))\n"
                "\t\treturn 0;\n"
                "\tl &= LUCID_EVO_PLL_L_VAL_MASK;\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac))\n"
                "\t\treturn 0;",
            ),
            # clk_lucid_evo_pll_postdiv_set_rate: guard !rate and unmatched div
            (
                "\tif (val & PLL_EVO_ENABLE_VOTE_RUN)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!pll->post_div_table) {\n"
                "\t\tpr_err(\"Missing the post_div_table for the PLL\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdiv = DIV_ROUND_UP_ULL((u64)parent_rate, rate);\n"
                "\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\tif (pll->post_div_table[i].div == div) {\n"
                "\t\t\tval = pll->post_div_table[i].val;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn regmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t\t(BIT(pll->width) - 1) << pll->post_div_shift,\n"
                "\t\t\t\tval << pll->post_div_shift);\n"
                "}\n"
                "\n"
                "static int alpha_pll_lucid_evo_set_rate",
                "\tif (val & PLL_EVO_ENABLE_VOTE_RUN)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!pll->post_div_table || !rate) {\n"
                "\t\tpr_err(\"Missing the post_div_table or zero rate for the PLL\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdiv = DIV_ROUND_UP_ULL((u64)parent_rate, rate);\n"
                "\tfor (i = 0; i < pll->num_post_div; i++) {\n"
                "\t\tif (pll->post_div_table[i].div == div) {\n"
                "\t\t\tval = pll->post_div_table[i].val;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (i == pll->num_post_div)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn regmap_update_bits(pll->clkr.regmap, PLL_USER_CTL(pll),\n"
                "\t\t\t\t(BIT(pll->width) - 1) << pll->post_div_shift,\n"
                "\t\t\t\tval << pll->post_div_shift);\n"
                "}\n"
                "\n"
                "static int alpha_pll_lucid_evo_set_rate",
            ),
            # alpha_pll_lucid_evo_set_rate: check regmap_read on ACK_LATCH
            (
                "\t/* Wait for 2 reference cycles before checking the ACK bit. */\n"
                "\tudelay(1);\n"
                "\tregmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (!(regval & LUCID_5LPE_ALPHA_PLL_ACK_LATCH)) {",
                "\t/* Wait for 2 reference cycles before checking the ACK bit. */\n"
                "\tudelay(1);\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_MODE(pll), &regval);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tif (!(regval & LUCID_5LPE_ALPHA_PLL_ACK_LATCH)) {",
            ),
            # lucid_evo_pll_list_registers: u32 val = 0
            (
                "static void lucid_evo_pll_list_registers(struct seq_file *f,\n"
                "\t\tstruct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i, val;",
                "static void lucid_evo_pll_list_registers(struct seq_file *f,\n"
                "\t\tstruct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i;\n"
                "\tu32 val = 0;",
            ),
            # clk_zonda_evo_pll_disable: read PLL_USER_CTL (not PLL_MODE) for PLL_EVO_ENABLE_VOTE_RUN
            (
                "static void clk_zonda_evo_pll_disable(struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 val, mask;\n"
                "\tint ret;\n"
                "\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_MODE(pll), &val);\n"
                "\tif (ret)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (val & PLL_EVO_ENABLE_VOTE_RUN) {",
                "static void clk_zonda_evo_pll_disable(struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 val, mask;\n"
                "\tint ret;\n"
                "\n"
                "\tret = regmap_read(pll->clkr.regmap, PLL_USER_CTL(pll), &val);\n"
                "\tif (ret)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (val & PLL_EVO_ENABLE_VOTE_RUN) {",
            ),
            # clk_zonda_evo_pll_recalc_rate: check regmap_read
            (
                "clk_zonda_evo_pll_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l, frac;\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l);\n"
                "\tregmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac);",
                "clk_zonda_evo_pll_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l = 0, frac = 0;\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l))\n"
                "\t\treturn 0;\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac))\n"
                "\t\treturn 0;",
            ),
            # clk_alpha_pll_zonda_evo_list_registers: u32 val = 0
            (
                "static void clk_alpha_pll_zonda_evo_list_registers(struct seq_file *f,\n"
                "\t\t\t\t\t\t\tstruct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i, val;",
                "static void clk_alpha_pll_zonda_evo_list_registers(struct seq_file *f,\n"
                "\t\t\t\t\t\t\tstruct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i;\n"
                "\tu32 val = 0;",
            ),
            # clk_zonda_evo_pll_configure: guard !config and return 0 if already enabled
            (
                "int clk_zonda_evo_pll_configure(struct clk_alpha_pll *pll, struct regmap *regmap,\n"
                "\t\t\t\tconst struct alpha_pll_config *config)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tret = __zonda_pll_is_enabled(pll, regmap);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
                "int clk_zonda_evo_pll_configure(struct clk_alpha_pll *pll, struct regmap *regmap,\n"
                "\t\t\t\tconst struct alpha_pll_config *config)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (!config)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = __zonda_pll_is_enabled(pll, regmap);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\tif (ret)\n"
                "\t\treturn 0;",
            ),
            # clk_regera_pll_recalc_rate: check regmap_read
            (
                "clk_regera_pll_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l, frac, alpha_width = pll_alpha_width(pll);\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l);\n"
                "\tregmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac);",
                "clk_regera_pll_recalc_rate(struct clk_hw *hw, unsigned long parent_rate)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tu32 l = 0, frac = 0, alpha_width = pll_alpha_width(pll);\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_L_VAL(pll), &l))\n"
                "\t\treturn 0;\n"
                "\tif (regmap_read(pll->clkr.regmap, PLL_ALPHA_VAL(pll), &frac))\n"
                "\t\treturn 0;",
            ),
            # clk_regera_pll_list_registers: u32 val = 0
            (
                "static void clk_regera_pll_list_registers(struct seq_file *f, struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i, val;",
                "static void clk_regera_pll_list_registers(struct seq_file *f, struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i;\n"
                "\tu32 val = 0;",
            ),
            # clk_agera_pll_list_registers: u32 val = 0
            (
                "static void clk_agera_pll_list_registers(struct seq_file *f, struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i, val;",
                "static void clk_agera_pll_list_registers(struct seq_file *f, struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_alpha_pll *pll = to_clk_alpha_pll(hw);\n"
                "\tint size, i;\n"
                "\tu32 val = 0;",
            ),
            # clk_alpha_pll_slew_set_rate: propagate update error
            (
                "\tif (clk_hw_is_enabled(hw)) {\n"
                "\t\tif (pll->flags & SUPPORTS_DYNAMIC_UPDATE)\n"
                "\t\t\tclk_alpha_pll_dynamic_update(pll);\n"
                "\t\telse\n"
                "\t\t\tclk_alpha_pll_slew_update(pll);\n"
                "\t}\n"
                "\n"
                "\treturn 0;",
                "\tif (clk_hw_is_enabled(hw)) {\n"
                "\t\tif (pll->flags & SUPPORTS_DYNAMIC_UPDATE)\n"
                "\t\t\treturn clk_alpha_pll_dynamic_update(pll);\n"
                "\t\telse\n"
                "\t\t\treturn clk_alpha_pll_slew_update(pll);\n"
                "\t}\n"
                "\n"
                "\treturn 0;",
            ),
            # clk_alpha_pll_calibrate: guard !vco_table || !num_vco and zero parent rate
            (
                "\tvco = alpha_pll_find_vco(pll, clk_hw_get_rate(hw));\n"
                "\tif (!vco) {\n"
                "\t\tpr_err(\"alpha pll: not in a valid vco range\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * As during slewing plls vco_sel won't be allowed to change, vco table\n"
                "\t * should have only one entry table, i.e. index = 0, find the\n"
                "\t * calibration frequency.\n"
                "\t */\n"
                "\tcalibration_freq = (pll->vco_table[0].min_freq +\n"
                "\t\t\t\t\tpll->vco_table[0].max_freq)/2;",
                "\tif (!pll->vco_table || !pll->num_vco || !clk_hw_get_rate(parent))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tvco = alpha_pll_find_vco(pll, clk_hw_get_rate(hw));\n"
                "\tif (!vco) {\n"
                "\t\tpr_err(\"alpha pll: not in a valid vco range\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * As during slewing plls vco_sel won't be allowed to change, vco table\n"
                "\t * should have only one entry table, i.e. index = 0, find the\n"
                "\t * calibration frequency.\n"
                "\t */\n"
                "\tcalibration_freq = (pll->vco_table[0].min_freq +\n"
                "\t\t\t\t\tpll->vco_table[0].max_freq)/2;",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/clk/qcom/clk-aop-qmp.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-aop-qmp.c",
        "/* COS17_R12_W3_AOP_QMP_FIX */",
        "clk-aop-qmp.c scnprintf, panic NULL guards, unregistered hw->core guard & probe fail unwind",
        [
            (
                "\tsnprintf(mbox_msg, MAX_LEN, \"{class: %s, res: %s, val: %ld}\",\n"
                "\t\t\t\t\tclk->msg.class, clk->msg.res, rate);\n"
                "\tpkt.size = MAX_LEN;\n"
                "\tpkt.data = mbox_msg;\n"
                "\n"
                "\tret = mbox_send_message(clk->mbox, &pkt);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"Failed to send set rate request of %lu for %s, ret %d\\n\",\n"
                "\t\t\t\t\trate, clk_hw_get_name(hw), ret);",
                "\tscnprintf(mbox_msg, MAX_LEN, \"{class: %s, res: %s, val: %lu}\", /* COS17_R12_W3_AOP_QMP_FIX */\n"
                "\t\t\t\t\tclk->msg.class, clk->msg.res, rate);\n"
                "\tpkt.size = MAX_LEN;\n"
                "\tpkt.data = mbox_msg;\n"
                "\n"
                "\tret = mbox_send_message(clk->mbox, &pkt);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"Failed to send set rate request of %lu for %s, ret %d\\n\",\n"
                "\t\t\t\t\trate,\n"
                "\t\t\t\t\thw->core ? clk_hw_get_name(hw) : hw->init->name,\n"
                "\t\t\t\t\tret);",
            ),
            (
                "\tsnprintf(mbox_msg, MAX_LEN, \"{class: %s, res: %s, val: %ld}\",\n"
                "\t\t\t\tclk->msg.class, clk->msg.res, rate);\n"
                "\tpkt.size = MAX_LEN;\n"
                "\tpkt.data = mbox_msg;\n"
                "\n"
                "\tret = mbox_send_message(clk->mbox, &pkt);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"Failed to send clk prepare request for %s, ret %d\\n\",",
                "\tscnprintf(mbox_msg, MAX_LEN, \"{class: %s, res: %s, val: %lu}\",\n"
                "\t\t\t\tclk->msg.class, clk->msg.res, rate);\n"
                "\tpkt.size = MAX_LEN;\n"
                "\tpkt.data = mbox_msg;\n"
                "\n"
                "\tret = mbox_send_message(clk->mbox, &pkt);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"Failed to send clk prepare request for %s, ret %d\\n\",",
            ),
            (
                "\tsnprintf(mbox_msg, MAX_LEN, \"{class: %s, res: %s, val: %ld}\",\n"
                "\t\t\t\tclk->msg.class, clk->msg.res, rate);\n"
                "\tpkt.size = MAX_LEN;\n"
                "\tpkt.data = mbox_msg;\n"
                "\n"
                "\tret = mbox_send_message(clk->mbox, &pkt);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"Failed to send clk unprepare request for %s, ret %d\\n\",\n"
                "\t\t\t\t\tclk_hw_get_name(hw), ret);",
                "\tscnprintf(mbox_msg, MAX_LEN, \"{class: %s, res: %s, val: %lu}\",\n"
                "\t\t\t\tclk->msg.class, clk->msg.res, rate);\n"
                "\tpkt.size = MAX_LEN;\n"
                "\tpkt.data = mbox_msg;\n"
                "\n"
                "\tret = mbox_send_message(clk->mbox, &pkt);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"Failed to send clk unprepare request for %s, ret %d\\n\",\n"
                "\t\t\t\t\thw->core ? clk_hw_get_name(hw) : hw->init->name,\n"
                "\t\t\t\t\tret);",
            ),
            (
                "\tclk->mbox->cl->tx_block = false;\n"
                "\tsnprintf(mbox_msg, MAX_LEN, \"{class: %s, res: %s, val: 0}\",\n"
                "\t\t\t\tclk->msg.class, clk->msg.res);",
                "\tif (!clk->mbox || !clk->mbox->cl)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\n"
                "\tclk->mbox->cl->tx_block = false;\n"
                "\tscnprintf(mbox_msg, MAX_LEN, \"{class: %s, res: %s, val: 0}\",\n"
                "\t\t\t\tclk->msg.class, clk->msg.res);",
            ),
            (
                "\tclk_data = devm_kzalloc(&pdev->dev, sizeof(*clk_data), GFP_KERNEL);\n"
                "\tif (!clk_data)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tclk_data->clks = devm_kcalloc(&pdev->dev, num_clks,\n"
                "\t\t\t\t\tsizeof(*clk_data->clks), GFP_KERNEL);\n"
                "\tif (!clk_data->clks)\n"
                "\t\treturn -ENOMEM;\n",
                "\tclk_data = devm_kzalloc(&pdev->dev, sizeof(*clk_data), GFP_KERNEL);\n"
                "\tif (!clk_data) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tclk_data->clks = devm_kcalloc(&pdev->dev, num_clks,\n"
                "\t\t\t\t\tsizeof(*clk_data->clks), GFP_KERNEL);\n"
                "\tif (!clk_data->clks) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
            ),
            (
                "fail:\n"
                "\tmbox_free_channel(mbox);\n"
                "\n"
                "\treturn ret;",
                "fail:\n"
                "\tif (qdss_qmp_clk.enabled)\n"
                "\t\tclk_aop_qmp_unprepare(&qdss_qmp_clk.hw);\n"
                "\tfor (i = 0; i < num_clks; i++) {\n"
                "\t\tif (aop_qmp_clk_hws[i])\n"
                "\t\t\tcontainer_of(aop_qmp_clk_hws[i], struct clk_aop_qmp, hw)->mbox = NULL;\n"
                "\t}\n"
                "\tmbox_free_channel(mbox);\n"
                "\n"
                "\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/clk/qcom/clk-branch.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-branch.c",
        "/* COS17_R12_W3_BRANCH_FIX */",
        "clk-branch.c regmap_read checks in atomic halt polling, u32 list_registers & hw_ctl error check",
        [
            (
                "\tregmap_read(br->clkr.regmap, br->hwcg_reg, &val);\n"
                "\n"
                "\treturn !!(val & BIT(br->hwcg_bit));",
                "\tif (regmap_read(br->clkr.regmap, br->hwcg_reg, &val)) /* COS17_R12_W3_BRANCH_FIX */\n"
                "\t\treturn false;\n"
                "\n"
                "\treturn !!(val & BIT(br->hwcg_bit));",
            ),
            (
                "\tregmap_read(br->clkr.regmap, br->halt_reg, &val);\n"
                "\n"
                "\tval &= BIT(br->halt_bit);",
                "\tif (regmap_read(br->clkr.regmap, br->halt_reg, &val))\n"
                "\t\treturn false;\n"
                "\n"
                "\tval &= BIT(br->halt_bit);",
            ),
            (
                "\tregmap_read(br->clkr.regmap, br->halt_reg, &val);\n"
                "\n"
                "\tif (enabling) {",
                "\tif (regmap_read(br->clkr.regmap, br->halt_reg, &val))\n"
                "\t\treturn false;\n"
                "\n"
                "\tif (enabling) {",
            ),
            (
                "\tint size, i, val;\n"
                "\n"
                "\tstatic struct clk_register_data data[] = {",
                "\tint size, i;\n"
                "\tu32 val = 0;\n"
                "\n"
                "\tstatic struct clk_register_data data[] = {",
            ),
            (
                "\tstruct clk_hw *clkp;\n"
                "\n"
                "\tclkp = clk_hw_get_parent(hw);\n"
                "\tif (!clkp)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treq->best_parent_hw = clkp;\n"
                "\treq->best_parent_rate = clk_round_rate(clkp->clk, req->rate);",
                "\tstruct clk_hw *clkp;\n"
                "\tunsigned long rrate;\n"
                "\n"
                "\tclkp = clk_hw_get_parent(hw);\n"
                "\tif (!clkp)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trrate = clk_hw_round_rate(clkp, req->rate);\n"
                "\tif (req->rate && !rrate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treq->best_parent_hw = clkp;\n"
                "\treq->best_parent_rate = rrate;",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/clk/qcom/clk-debug.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-debug.c",
        "/* COS17_R12_W3_CLK_DEBUG_FIX */",
        "clk-debug.c atomic WARN_CLK pm_runtime guard, bounded measurement poll, NULL/bounds/debugfs guards & scnprintf",
        [
            (
                "#include <linux/mfd/syscon.h>\n",
                "#include <linux/mfd/syscon.h>\n"
                "#include <linux/irqflags.h> /* COS17_R12_W3_CLK_DEBUG_FIX */\n"
                "#include <linux/pm_runtime.h>\n"
                "#include <linux/preempt.h>\n",
            ),
            (
                "/* Sample clock for 'ticks' reference clock ticks. */\n"
                "static u32 run_measurement(unsigned int ticks, struct regmap *regmap,\n"
                "\t\tu32 ctl_reg, u32 status_reg)\n"
                "{\n"
                "\tu32 regval;\n"
                "\n"
                "\t/*\n"
                "\t * Clear CNT_EN to bring it to good known state and\n"
                "\t * set CLK_CNT to clear previous count.\n"
                "\t */\n"
                "\tregmap_update_bits(regmap, ctl_reg, CNT_EN, 0x0);\n"
                "\tregmap_update_bits(regmap, ctl_reg, CLR_CNT, CLR_CNT);\n"
                "\n"
                "\t/*\n"
                "\t * Wait for timer to become ready\n"
                "\t * Ideally SW should poll for MEASURE_CNT\n"
                "\t * but since CLR_CNT is not available across targets\n"
                "\t * add 1 us delay to let CNT clear /\n"
                "\t * counter will clear within 3 reference cycle of 4.8 MHz.\n"
                "\t */\n"
                "\tudelay(1);\n"
                "\n"
                "\tregmap_update_bits(regmap, ctl_reg, CLR_CNT, 0x0);\n"
                "\n"
                "\t/*\n"
                "\t * Run measurement and wait for completion.\n"
                "\t */\n"
                "\tregmap_update_bits(regmap, ctl_reg, XO_DIV4_TERM_CNT_MASK,\n"
                "\t\t\t   ticks & XO_DIV4_TERM_CNT_MASK);\n"
                "\n"
                "\tregmap_update_bits(regmap, ctl_reg, CNT_EN, CNT_EN);\n"
                "\n"
                "\tregmap_read(regmap, status_reg, &regval);\n"
                "\n"
                "\twhile ((regval & XO_DIV4_CNT_DONE) == 0) {\n"
                "\t\tcpu_relax();\n"
                "\t\tregmap_read(regmap, status_reg, &regval);\n"
                "\t}\n"
                "\n"
                "\tregmap_update_bits(regmap, ctl_reg, CNT_EN, 0x0);\n"
                "\n"
                "\tregmap_read(regmap, status_reg, &regval);\n"
                "\tregval &= MEASURE_CNT;\n"
                "\n"
                "\treturn regval;\n"
                "}",
                "/* Sample clock for 'ticks' reference clock ticks. */\n"
                "static int run_measurement(unsigned int ticks, struct regmap *regmap,\n"
                "\t\tu32 ctl_reg, u32 status_reg, u32 *out)\n"
                "{\n"
                "\tunsigned int count = 200000;\n"
                "\tu32 regval = 0;\n"
                "\tint ret;\n"
                "\n"
                "\t/*\n"
                "\t * Clear CNT_EN to bring it to good known state and\n"
                "\t * set CLK_CNT to clear previous count.\n"
                "\t */\n"
                "\tregmap_update_bits(regmap, ctl_reg, CNT_EN, 0x0);\n"
                "\tregmap_update_bits(regmap, ctl_reg, CLR_CNT, CLR_CNT);\n"
                "\n"
                "\t/*\n"
                "\t * Wait for timer to become ready\n"
                "\t * Ideally SW should poll for MEASURE_CNT\n"
                "\t * but since CLR_CNT is not available across targets\n"
                "\t * add 1 us delay to let CNT clear /\n"
                "\t * counter will clear within 3 reference cycle of 4.8 MHz.\n"
                "\t */\n"
                "\tudelay(1);\n"
                "\n"
                "\tregmap_update_bits(regmap, ctl_reg, CLR_CNT, 0x0);\n"
                "\n"
                "\t/*\n"
                "\t * Run measurement and wait for completion.\n"
                "\t */\n"
                "\tregmap_update_bits(regmap, ctl_reg, XO_DIV4_TERM_CNT_MASK,\n"
                "\t\t\t   ticks & XO_DIV4_TERM_CNT_MASK);\n"
                "\n"
                "\tregmap_update_bits(regmap, ctl_reg, CNT_EN, CNT_EN);\n"
                "\n"
                "\tret = regmap_read(regmap, status_reg, &regval);\n"
                "\tif (ret)\n"
                "\t\tgoto stop_cnt;\n"
                "\n"
                "\twhile ((regval & XO_DIV4_CNT_DONE) == 0) {\n"
                "\t\tif (!count--) {\n"
                "\t\t\tret = -ETIMEDOUT;\n"
                "\t\t\tgoto stop_cnt;\n"
                "\t\t}\n"
                "\t\tudelay(1);\n"
                "\t\tret = regmap_read(regmap, status_reg, &regval);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto stop_cnt;\n"
                "\t}\n"
                "\n"
                "stop_cnt:\n"
                "\tregmap_update_bits(regmap, ctl_reg, CNT_EN, 0x0);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tret = regmap_read(regmap, status_reg, &regval);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\t*out = regval & MEASURE_CNT;\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "\tunsigned long flags, ret = 0;\n"
                "\tu32 gcc_xo4_reg, multiplier = 1;\n"
                "\tu64 raw_count_short, raw_count_full;\n"
                "\tstruct clk_debug_mux *meas = to_clk_measure(hw);\n"
                "\tstruct measure_clk_data *data = meas->priv;\n"
                "\n"
                "\tclk_prepare_enable(data->cxo);\n"
                "\n"
                "\tspin_lock_irqsave(&clk_reg_lock, flags);\n"
                "\n"
                "\t/* Enable CXO/4 and RINGOSC branch. */\n"
                "\tregmap_read(meas->regmap, data->xo_div4_cbcr, &gcc_xo4_reg);\n"
                "\tgcc_xo4_reg |= BIT(0);\n"
                "\tregmap_write(meas->regmap, data->xo_div4_cbcr, gcc_xo4_reg);\n"
                "\n"
                "\t/*\n"
                "\t * The ring oscillator counter will not reset if the measured clock\n"
                "\t * is not running.  To detect this, run a short measurement before\n"
                "\t * the full measurement.  If the raw results of the two are the same\n"
                "\t * then the clock must be off.\n"
                "\t */\n"
                "\n"
                "\t/* Run a short measurement. (~1ms) */\n"
                "\traw_count_short = run_measurement(SAMPLE_TICKS_1_MS, meas->regmap,\n"
                "\t\t\t\tdata->ctl_reg, data->status_reg);\n"
                "\n"
                "\t/* Run a full measurement. (~27ms) */\n"
                "\traw_count_full = run_measurement(SAMPLE_TICKS_27_MS, meas->regmap,\n"
                "\t\t\t\tdata->ctl_reg, data->status_reg);\n"
                "\n"
                "\tgcc_xo4_reg &= ~BIT(0);\n"
                "\tregmap_write(meas->regmap, data->xo_div4_cbcr, gcc_xo4_reg);\n"
                "\n"
                "\t/* Return 0 if the clock is off. */\n"
                "\tif (raw_count_full == raw_count_short)\n"
                "\t\tret = 0;\n"
                "\telse {\n"
                "\t\t/* Compute rate in Hz. */\n"
                "\t\traw_count_full = ((raw_count_full * 10) + 15) * TCXO_DIV_4_HZ;\n"
                "\t\tdo_div(raw_count_full, ((SAMPLE_TICKS_27_MS * 10) + 35));\n"
                "\t\tret = (raw_count_full * multiplier);\n"
                "\t}",
                "\tunsigned long flags, ret = 0;\n"
                "\tu32 gcc_xo4_reg = 0, multiplier = 1;\n"
                "\tu32 count_short = 0, count_full = 0;\n"
                "\tu64 raw_count_short, raw_count_full;\n"
                "\tstruct clk_debug_mux *meas = to_clk_measure(hw);\n"
                "\tstruct measure_clk_data *data = meas->priv;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!data || !data->cxo || !meas->regmap)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (clk_prepare_enable(data->cxo))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tspin_lock_irqsave(&clk_reg_lock, flags);\n"
                "\n"
                "\t/* Enable CXO/4 and RINGOSC branch. */\n"
                "\tif (regmap_read(meas->regmap, data->xo_div4_cbcr, &gcc_xo4_reg))\n"
                "\t\tgoto out_unlock;\n"
                "\tgcc_xo4_reg |= BIT(0);\n"
                "\tregmap_write(meas->regmap, data->xo_div4_cbcr, gcc_xo4_reg);\n"
                "\n"
                "\t/*\n"
                "\t * The ring oscillator counter will not reset if the measured clock\n"
                "\t * is not running.  To detect this, run a short measurement before\n"
                "\t * the full measurement.  If the raw results of the two are the same\n"
                "\t * then the clock must be off.\n"
                "\t */\n"
                "\n"
                "\t/* Run a short measurement. (~1ms) */\n"
                "\trc = run_measurement(SAMPLE_TICKS_1_MS, meas->regmap,\n"
                "\t\t\t     data->ctl_reg, data->status_reg, &count_short);\n"
                "\tif (rc) {\n"
                "\t\tgcc_xo4_reg &= ~BIT(0);\n"
                "\t\tregmap_write(meas->regmap, data->xo_div4_cbcr, gcc_xo4_reg);\n"
                "\t\tgoto out_unlock;\n"
                "\t}\n"
                "\n"
                "\t/* Run a full measurement. (~27ms) */\n"
                "\trc = run_measurement(SAMPLE_TICKS_27_MS, meas->regmap,\n"
                "\t\t\t     data->ctl_reg, data->status_reg, &count_full);\n"
                "\n"
                "\tgcc_xo4_reg &= ~BIT(0);\n"
                "\tregmap_write(meas->regmap, data->xo_div4_cbcr, gcc_xo4_reg);\n"
                "\tif (rc)\n"
                "\t\tgoto out_unlock;\n"
                "\n"
                "\traw_count_short = count_short;\n"
                "\traw_count_full = count_full;\n"
                "\n"
                "\t/* Return 0 if the clock is off. */\n"
                "\tif (raw_count_full == raw_count_short)\n"
                "\t\tret = 0;\n"
                "\telse {\n"
                "\t\t/* Compute rate in Hz. */\n"
                "\t\traw_count_full = ((raw_count_full * 10) + 15) * TCXO_DIV_4_HZ;\n"
                "\t\tdo_div(raw_count_full, ((SAMPLE_TICKS_27_MS * 10) + 35));\n"
                "\t\tret = (raw_count_full * multiplier);\n"
                "\t}\n"
                "\n"
                "out_unlock:",
            ),
            (
                "\tconst char *parent;\n"
                "\n"
                "\tif (!hw_clk)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (i = 0; i < num_parents; i++) {\n"
                "\t\tclk_parent = clk_hw_get_parent_by_index(hw, i);\n"
                "\t\tif (!clk_parent)\n"
                "\t\t\treturn 0;\n"
                "\t\tparent = clk_hw_get_name(clk_parent);\n"
                "\t\tif (!strcmp(parent, clk_hw_get_name(hw_clk))) {",
                "\tconst char *parent, *hw_clk_name;\n"
                "\n"
                "\tif (!hw_clk)\n"
                "\t\treturn 0;\n"
                "\n"
                "\thw_clk_name = clk_hw_get_name(hw_clk);\n"
                "\tif (!hw_clk_name)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (i = 0; i < num_parents; i++) {\n"
                "\t\tclk_parent = clk_hw_get_parent_by_index(hw, i);\n"
                "\t\tif (!clk_parent)\n"
                "\t\t\treturn 0;\n"
                "\t\tparent = clk_hw_get_name(clk_parent);\n"
                "\t\tif (parent && !strcmp(parent, hw_clk_name)) {",
            ),
            (
                "\tif (!mux->mux_sels)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* Update the debug sel for mux */",
                "\tif (!mux->mux_sels)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!mux->regmap)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (index >= clk_hw_get_num_parents(hw) || !mux->post_div_val)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Update the debug sel for mux */",
            ),
            (
                "static void enable_debug_clks(struct clk_hw *mux)\n"
                "{\n"
                "\tstruct clk_debug_mux *meas = to_clk_measure(mux);\n"
                "\tstruct clk_hw *parent;\n"
                "\n"
                "\tif (!mux || !(clk_hw_get_flags(mux) & CLK_IS_MEASURE))\n"
                "\t\treturn;\n"
                "\n"
                "\tparent = clk_hw_get_parent(mux);\n"
                "\tenable_debug_clks(parent);\n"
                "\n"
                "\tmeas->en_mask = meas->en_mask ? meas->en_mask : CBCR_ENA;\n"
                "\n"
                "\t/* Not all muxes have a DEBUG clock. */\n"
                "\tif (meas->cbcr_offset != U32_MAX)\n"
                "\t\tregmap_update_bits(meas->regmap, meas->cbcr_offset,\n"
                "\t\t\t\t   meas->en_mask, meas->en_mask);\n"
                "}\n"
                "\n"
                "static void disable_debug_clks(struct clk_hw *mux)\n"
                "{\n"
                "\tstruct clk_debug_mux *meas = to_clk_measure(mux);\n"
                "\tstruct clk_hw *parent;\n"
                "\n"
                "\tif (!mux || !(clk_hw_get_flags(mux) & CLK_IS_MEASURE))\n"
                "\t\treturn;\n"
                "\n"
                "\tmeas->en_mask = meas->en_mask ? meas->en_mask : CBCR_ENA;\n"
                "\n"
                "\tif (meas->cbcr_offset != U32_MAX)\n"
                "\t\tregmap_update_bits(meas->regmap, meas->cbcr_offset,\n"
                "\t\t\t\t\tmeas->en_mask, 0);\n"
                "\n"
                "\tparent = clk_hw_get_parent(mux);\n"
                "\tdisable_debug_clks(parent);\n"
                "}\n"
                "\n"
                "static u32 get_mux_divs(struct clk_hw *mux)\n"
                "{\n"
                "\tstruct clk_debug_mux *meas = to_clk_measure(mux);\n"
                "\tstruct clk_hw *parent;\n"
                "\tu32 div_val;\n"
                "\n"
                "\tif (!mux || !(clk_hw_get_flags(mux) & CLK_IS_MEASURE))\n"
                "\t\treturn 1;\n"
                "\n"
                "\tWARN_ON(!meas->post_div_val);\n"
                "\tdiv_val = meas->post_div_val;\n"
                "\n"
                "\tif (meas->pre_div_vals) {\n"
                "\t\tint i = clk_debug_mux_get_parent(mux);\n"
                "\n"
                "\t\tdiv_val *= meas->pre_div_vals[i];\n"
                "\t}",
                "static void enable_debug_clks(struct clk_hw *mux)\n"
                "{\n"
                "\tstruct clk_debug_mux *meas;\n"
                "\tstruct clk_hw *parent;\n"
                "\n"
                "\tif (!mux || !(clk_hw_get_flags(mux) & CLK_IS_MEASURE))\n"
                "\t\treturn;\n"
                "\n"
                "\tmeas = to_clk_measure(mux);\n"
                "\tparent = clk_hw_get_parent(mux);\n"
                "\tenable_debug_clks(parent);\n"
                "\n"
                "\tmeas->en_mask = meas->en_mask ? meas->en_mask : CBCR_ENA;\n"
                "\n"
                "\t/* Not all muxes have a DEBUG clock. */\n"
                "\tif (meas->regmap && meas->cbcr_offset != U32_MAX)\n"
                "\t\tregmap_update_bits(meas->regmap, meas->cbcr_offset,\n"
                "\t\t\t\t   meas->en_mask, meas->en_mask);\n"
                "}\n"
                "\n"
                "static void disable_debug_clks(struct clk_hw *mux)\n"
                "{\n"
                "\tstruct clk_debug_mux *meas;\n"
                "\tstruct clk_hw *parent;\n"
                "\n"
                "\tif (!mux || !(clk_hw_get_flags(mux) & CLK_IS_MEASURE))\n"
                "\t\treturn;\n"
                "\n"
                "\tmeas = to_clk_measure(mux);\n"
                "\tmeas->en_mask = meas->en_mask ? meas->en_mask : CBCR_ENA;\n"
                "\n"
                "\tif (meas->regmap && meas->cbcr_offset != U32_MAX)\n"
                "\t\tregmap_update_bits(meas->regmap, meas->cbcr_offset,\n"
                "\t\t\t\t\tmeas->en_mask, 0);\n"
                "\n"
                "\tparent = clk_hw_get_parent(mux);\n"
                "\tdisable_debug_clks(parent);\n"
                "}\n"
                "\n"
                "static u32 get_mux_divs(struct clk_hw *mux)\n"
                "{\n"
                "\tstruct clk_debug_mux *meas;\n"
                "\tstruct clk_hw *parent;\n"
                "\tu32 div_val;\n"
                "\n"
                "\tif (!mux || !(clk_hw_get_flags(mux) & CLK_IS_MEASURE))\n"
                "\t\treturn 1;\n"
                "\n"
                "\tmeas = to_clk_measure(mux);\n"
                "\tWARN_ON(!meas->post_div_val);\n"
                "\tdiv_val = meas->post_div_val ? meas->post_div_val : 1;\n"
                "\n"
                "\tif (meas->pre_div_vals) {\n"
                "\t\tint i = clk_debug_mux_get_parent(mux);\n"
                "\n"
                "\t\tif (i >= 0 && i < clk_hw_get_num_parents(mux))\n"
                "\t\t\tdiv_val *= meas->pre_div_vals[i];\n"
                "\t}",
            ),
            (
                "\tif (clk_is_regmap_clk(hw))\n"
                "\t\trclk = to_clk_regmap(hw);",
                "\tif (!hw || !val)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(measure))\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (clk_is_regmap_clk(hw))\n"
                "\t\trclk = to_clk_regmap(hw);",
            ),
            (
                "\tparent = clk_hw_get_parent(measure);\n"
                "\tif (!parent) {\n"
                "\t\tpr_err(\"Failed to get the debug mux's parent.\\n\");\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tmux = to_clk_measure(parent);\n"
                "\n"
                "\tif ((clk_hw_get_flags(parent) & CLK_IS_MEASURE) && !mux->mux_sels) {\n"
                "\t\tregmap_read(mux->regmap, mux->period_offset, &regval);\n"
                "\t\tif (!regval) {\n"
                "\t\t\tpr_err(\"Error reading mccc period register\\n\");\n"
                "\t\t\tgoto exit;\n"
                "\t\t}",
                "\tparent = clk_hw_get_parent(measure);\n"
                "\tif (!parent) {\n"
                "\t\tpr_err(\"Failed to get the debug mux's parent.\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tmux = to_clk_measure(parent);\n"
                "\n"
                "\tif ((clk_hw_get_flags(parent) & CLK_IS_MEASURE) && !mux->mux_sels) {\n"
                "\t\tif (!mux->regmap) {\n"
                "\t\t\tret = -ENODEV;\n"
                "\t\t\tgoto exit;\n"
                "\t\t}\n"
                "\t\tret = regmap_read(mux->regmap, mux->period_offset, &regval);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto exit;\n"
                "\t\tif (!regval) {\n"
                "\t\t\tpr_err(\"Error reading mccc period register\\n\");\n"
                "\t\t\tret = -EIO;\n"
                "\t\t\tgoto exit;\n"
                "\t\t}",
            ),
            (
                "int clk_debug_measure_register(struct clk_hw *hw)\n"
                "{\n"
                "\tif (IS_ERR_OR_NULL(measure)) {",
                "int clk_debug_measure_register(struct clk_hw *hw)\n"
                "{\n"
                "\tif (IS_ERR_OR_NULL(hw))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(measure)) {",
            ),
            (
                "int map_debug_bases(struct platform_device *pdev, const char *base,\n"
                "\t\t    struct clk_debug_mux *mux)\n"
                "{\n"
                "\tif (!of_get_property(pdev->dev.of_node, base, NULL))\n"
                "\t\treturn -EBADR;\n"
                "\n"
                "\tmux->regmap = syscon_regmap_lookup_by_phandle(pdev->dev.of_node,\n"
                "\t\t\t\t\t\t     base);\n"
                "\tif (IS_ERR(mux->regmap)) {\n"
                "\t\tpr_err(\"Failed to map %s (ret=%ld)\\n\", base,\n"
                "\t\t\t\tPTR_ERR(mux->regmap));\n"
                "\t\treturn PTR_ERR(mux->regmap);\n"
                "\t}",
                "int map_debug_bases(struct platform_device *pdev, const char *base,\n"
                "\t\t    struct clk_debug_mux *mux)\n"
                "{\n"
                "\tif (!pdev || !pdev->dev.of_node || !base || !mux)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!of_get_property(pdev->dev.of_node, base, NULL))\n"
                "\t\treturn -EBADR;\n"
                "\n"
                "\tmux->regmap = syscon_regmap_lookup_by_phandle(pdev->dev.of_node,\n"
                "\t\t\t\t\t\t     base);\n"
                "\tif (IS_ERR_OR_NULL(mux->regmap)) {\n"
                "\t\tlong err = mux->regmap ? PTR_ERR(mux->regmap) : -ENODEV;\n"
                "\n"
                "\t\tmux->regmap = NULL;\n"
                "\t\tpr_err(\"Failed to map %s (ret=%ld)\\n\", base, err);\n"
                "\t\treturn err;\n"
                "\t}",
            ),
            (
                "\tint off, i, vdd_level, nregs = vdd_class->num_regulators;\n"
                "\tunsigned long rate;\n"
                "\n"
                "\trate = clk_get_rate(hw->clk);\n"
                "\tvdd_level = clk_find_vdd_level(hw, vdd_data, rate);\n"
                "\n"
                "\tseq_printf(s, \"%2s%10lu\", vdd_level == level ? \"[\" : \"\",\n"
                "\t\tvdd_data->rate_max[level]);\n"
                "\n"
                "\tfor (i = 0; i < nregs; i++) {\n"
                "\t\toff = nregs*level + i;\n"
                "\t\tif (vdd_class->vdd_uv)\n"
                "\t\t\tseq_printf(s, \"%10u\", vdd_class->vdd_uv[off]);\n"
                "\t}",
                "\tint off, i, vdd_level, nregs;\n"
                "\tunsigned long rate;\n"
                "\n"
                "\tif (!vdd_class || !vdd_data->rate_max || level < 0 ||\n"
                "\t    level >= vdd_data->num_rate_max)\n"
                "\t\treturn;\n"
                "\n"
                "\tnregs = vdd_class->num_regulators;\n"
                "\trate = clk_get_rate(hw->clk);\n"
                "\tvdd_level = clk_find_vdd_level(hw, vdd_data, rate);\n"
                "\n"
                "\tseq_printf(s, \"%2s%10lu\", vdd_level == level ? \"[\" : \"\",\n"
                "\t\tvdd_data->rate_max[level]);\n"
                "\n"
                "\tfor (i = 0; i < nregs; i++) {\n"
                "\t\toff = nregs * level + i;\n"
                "\t\tif (vdd_class->vdd_uv && level < vdd_class->num_levels)\n"
                "\t\t\tseq_printf(s, \"%10u\", vdd_class->vdd_uv[off]);\n"
                "\t}",
            ),
            (
                "\tint level = 0, i, nregs = vdd_class->num_regulators, vdd_level;\n"
                "\tchar reg_name[10];\n"
                "\tunsigned long rate;\n"
                "\n"
                "\trate = clk_get_rate(hw->clk);",
                "\tint level = 0, i, nregs, vdd_level;\n"
                "\tchar reg_name[10];\n"
                "\tunsigned long rate;\n"
                "\n"
                "\tif (!vdd_class)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tnregs = vdd_class->num_regulators;\n"
                "\trate = clk_get_rate(hw->clk);",
            ),
            (
                "\t\tsnprintf(reg_name, ARRAY_SIZE(reg_name), \"reg %d\", i);",
                "\t\tscnprintf(reg_name, ARRAY_SIZE(reg_name), \"reg %d\", i);",
            ),
            (
                "\t/* Find max frequency supported within voltage constraints. */\n"
                "\tif (!vdd_class) {\n"
                "\t\trate_max = ULONG_MAX;\n"
                "\t} else {\n"
                "\t\tfor (level = 0; level < vdd_data->num_rate_max; level++)\n"
                "\t\t\tif (vdd_data->rate_max[level])\n"
                "\t\t\t\trate_max = vdd_data->rate_max[level];\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * List supported frequencies <= rate_max. Higher frequencies may\n"
                "\t * appear in the frequency table, but are not valid and should not\n"
                "\t * be listed.\n"
                "\t */\n"
                "\twhile (!IS_ERR_VALUE(rate = rclk->ops->list_rate(hw, i++, rate_max))) {\n"
                "\t\tif (rate <= 0)\n"
                "\t\t\tbreak;",
                "\tif (!rclk->ops || !rclk->ops->list_rate)\n"
                "\t\treturn 0;\n"
                "\n"
                "\t/* Find max frequency supported within voltage constraints. */\n"
                "\tif (!vdd_class) {\n"
                "\t\trate_max = ULONG_MAX;\n"
                "\t} else if (vdd_data->rate_max) {\n"
                "\t\tfor (level = 0; level < vdd_data->num_rate_max; level++)\n"
                "\t\t\tif (vdd_data->rate_max[level])\n"
                "\t\t\t\trate_max = vdd_data->rate_max[level];\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * List supported frequencies <= rate_max. Higher frequencies may\n"
                "\t * appear in the frequency table, but are not valid and should not\n"
                "\t * be listed.\n"
                "\t */\n"
                "\twhile (!IS_ERR_VALUE(rate = rclk->ops->list_rate(hw, i++, rate_max))) {\n"
                "\t\tif (!rate)\n"
                "\t\t\tbreak;",
            ),
            # clk_debug_print_hw: NEVER call sleeping pm_runtime_get_sync in atomic WARN_CLK context
            (
                "\tif (clk_is_regmap_clk(hw)) {\n"
                "\t\trclk = to_clk_regmap(hw);\n"
                "\n"
                "\t\tif (clk_runtime_get_regmap(rclk))\n"
                "\t\t\treturn;\n"
                "\n"
                "\t\tif (rclk->ops && rclk->ops->list_registers)\n"
                "\t\t\trclk->ops->list_registers(f, hw);\n"
                "\n"
                "\t\tclk_runtime_put_regmap(rclk);\n"
                "\t}",
                "\tif (clk_is_regmap_clk(hw)) {\n"
                "\t\tbool atomic_ctx = in_atomic() || irqs_disabled();\n"
                "\t\tint rpm_ret = 0;\n"
                "\n"
                "\t\trclk = to_clk_regmap(hw);\n"
                "\n"
                "\t\tif (atomic_ctx) {\n"
                "\t\t\tif (rclk->dev) {\n"
                "\t\t\t\trpm_ret = pm_runtime_get_if_in_use(rclk->dev);\n"
                "\t\t\t\tif (rpm_ret == 0)\n"
                "\t\t\t\t\treturn;\n"
                "\t\t\t}\n"
                "\t\t} else if (clk_runtime_get_regmap(rclk)) {\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (rclk->ops && rclk->ops->list_registers)\n"
                "\t\t\trclk->ops->list_registers(f, hw);\n"
                "\n"
                "\t\tif (!atomic_ctx)\n"
                "\t\t\tclk_runtime_put_regmap(rclk);\n"
                "\t\telse if (rpm_ret > 0)\n"
                "\t\t\tpm_runtime_put(rclk->dev);\n"
                "\t}",
            ),
            (
                "void clk_common_debug_init(struct clk_hw *hw, struct dentry *dentry)\n"
                "{\n"
                "\tstruct clk_regmap *rclk = to_clk_regmap(hw);\n"
                "\n"
                "\tif (rclk->vdd_data.vdd_class)",
                "void clk_common_debug_init(struct clk_hw *hw, struct dentry *dentry)\n"
                "{\n"
                "\tstruct clk_regmap *rclk;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(hw))\n"
                "\t\treturn;\n"
                "\n"
                "\trclk = to_clk_regmap(hw);\n"
                "\tif (rclk->vdd_data.vdd_class)",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/clk/qcom/clk-hfpll.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-hfpll.c",
        "/* COS17_R12_W3_HFPLL_FIX */",
        "clk-hfpll.c bounded lock poll under spinlock, div-by-zero guards & regmap_read checks",
        [
            (
                "\t/* Wait for PLL to lock. */\n"
                "\tif (hd->status_reg) {\n"
                "\t\tdo {\n"
                "\t\t\tregmap_read(regmap, hd->status_reg, &val);\n"
                "\t\t} while (!(val & BIT(hd->lock_bit)));\n"
                "\t} else {\n"
                "\t\tudelay(60);\n"
                "\t}",
                "\t/* Wait for PLL to lock. */\n"
                "\tif (hd->status_reg) { /* COS17_R12_W3_HFPLL_FIX */\n"
                "\t\tint count = 1000;\n"
                "\n"
                "\t\tval = 0;\n"
                "\t\twhile (count-- > 0) {\n"
                "\t\t\tif (regmap_read(regmap, hd->status_reg, &val))\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tif (val & BIT(hd->lock_bit))\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tudelay(1);\n"
                "\t\t}\n"
                "\t\tWARN_ON_ONCE(!(val & BIT(hd->lock_bit)));\n"
                "\t} else {\n"
                "\t\tudelay(60);\n"
                "\t}",
            ),
            (
                "\tspin_lock_irqsave(&h->lock, flags);\n"
                "\tregmap_read(regmap, hd->mode_reg, &mode);\n"
                "\tif (!(mode & (PLL_BYPASSNL | PLL_RESET_N | PLL_OUTCTRL)))",
                "\tspin_lock_irqsave(&h->lock, flags);\n"
                "\tif (regmap_read(regmap, hd->mode_reg, &mode)) {\n"
                "\t\tspin_unlock_irqrestore(&h->lock, flags);\n"
                "\t\treturn -EIO;\n"
                "\t}\n"
                "\tif (!(mode & (PLL_BYPASSNL | PLL_RESET_N | PLL_OUTCTRL)))",
            ),
            (
                "\trate = clamp(rate, hd->min_rate, hd->max_rate);\n"
                "\n"
                "\trrate = DIV_ROUND_UP(rate, *parent_rate) * *parent_rate;",
                "\tif (!parent_rate || !*parent_rate)\n"
                "\t\treturn 0;\n"
                "\n"
                "\trate = clamp(rate, hd->min_rate, hd->max_rate);\n"
                "\n"
                "\trrate = DIV_ROUND_UP(rate, *parent_rate) * *parent_rate;",
            ),
            (
                "\tl_val = rate / parent_rate;\n"
                "\n"
                "\tspin_lock_irqsave(&h->lock, flags);",
                "\tif (!parent_rate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tl_val = rate / parent_rate;\n"
                "\n"
                "\tspin_lock_irqsave(&h->lock, flags);",
            ),
            (
                "\tif (hd->user_reg && hd->user_vco_mask) {\n"
                "\t\tregmap_read(regmap, hd->user_reg, &val);",
                "\tif (hd->user_reg && hd->user_vco_mask) {\n"
                "\t\tif (regmap_read(regmap, hd->user_reg, &val)) {\n"
                "\t\t\tif (enabled)\n"
                "\t\t\t\t__clk_hfpll_enable(hw);\n"
                "\t\t\tspin_unlock_irqrestore(&h->lock, flags);\n"
                "\t\t\treturn -EIO;\n"
                "\t\t}",
            ),
            (
                "\tu32 l_val;\n"
                "\n"
                "\tregmap_read(regmap, hd->l_reg, &l_val);\n"
                "\n"
                "\treturn l_val * parent_rate;",
                "\tu32 l_val = 0;\n"
                "\n"
                "\tif (regmap_read(regmap, hd->l_reg, &l_val))\n"
                "\t\treturn 0;\n"
                "\n"
                "\treturn l_val * parent_rate;",
            ),
            (
                "\tregmap_read(regmap, hd->mode_reg, &mode);\n"
                "\tif (mode != (PLL_BYPASSNL | PLL_RESET_N | PLL_OUTCTRL)) {\n"
                "\t\t__clk_hfpll_init_once(hw);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (hd->status_reg) {\n"
                "\t\tregmap_read(regmap, hd->status_reg, &status);",
                "\tif (regmap_read(regmap, hd->mode_reg, &mode))\n"
                "\t\treturn;\n"
                "\tif (mode != (PLL_BYPASSNL | PLL_RESET_N | PLL_OUTCTRL)) {\n"
                "\t\t__clk_hfpll_init_once(hw);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (hd->status_reg) {\n"
                "\t\tif (regmap_read(regmap, hd->status_reg, &status))\n"
                "\t\t\treturn;",
            ),
            (
                "\tu32 mode;\n"
                "\n"
                "\tregmap_read(regmap, hd->mode_reg, &mode);\n"
                "\tmode &= 0x7;",
                "\tu32 mode = 0;\n"
                "\n"
                "\tif (regmap_read(regmap, hd->mode_reg, &mode))\n"
                "\t\treturn 0;\n"
                "\tmode &= 0x7;",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/clk/qcom/clk-opp.c (preserve COS17_CLK_OPP_DT_REFCOUNT_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-opp.c",
        "/* COS17_R12_W3_OPP_FIX */",
        "clk-opp.c put_device refcount leak, vdd_uv bounds/NULL, empty DT prop, negative round_rate & uninit uv",
        [
            (
                "\tvdd = rclk->vdd_data.vdd_class;\n"
                "\tif (vdd->num_regulators > 1) {\n"
                "\t\tcorner = vdd->vdd_uv[vdd->num_regulators * n];\n"
                "\t} else {\n"
                "\t\tlevel = clk_find_vdd_level(hw, vdd_data, rate);\n"
                "\t\tif (level < 0) {\n"
                "\t\t\tpr_err(\"Could not find vdd level\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tcorner = vdd->vdd_uv[level];\n"
                "\t}",
                "\tvdd = rclk->vdd_data.vdd_class; /* COS17_R12_W3_OPP_FIX */\n"
                "\tif (!vdd || !vdd->vdd_uv)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (vdd->num_regulators > 1) {\n"
                "\t\tif (n < 0 || n >= vdd->num_levels)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tcorner = vdd->vdd_uv[vdd->num_regulators * n];\n"
                "\t} else {\n"
                "\t\tlevel = clk_find_vdd_level(hw, vdd_data, rate);\n"
                "\t\tif (level < 0 || level >= vdd->num_levels) {\n"
                "\t\t\tpr_err(\"Could not find vdd level\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tcorner = vdd->vdd_uv[level];\n"
                "\t}",
            ),
            (
                "\tint n, len, count, uv, ret;\n"
                "\tunsigned long rate = 0, rrate;",
                "\tint n, len, count, uv = 0, ret;\n"
                "\tunsigned long rate = 0, rrate;\n"
                "\tlong rrate_l;",
            ),
            (
                "\tif (of_find_property(np, clk_handle_name, &len)) {\n"
                "\t\tcount = len/sizeof(u32);\n"
                "\n"
                "\t\tdevice_list = kmalloc_array(count, sizeof(struct device *),",
                "\tif (of_find_property(np, clk_handle_name, &len)) {\n"
                "\t\tcount = len / sizeof(u32);\n"
                "\t\tif (count <= 0)\n"
                "\t\t\treturn;\n"
                "\n"
                "\t\tdevice_list = kcalloc(count, sizeof(struct device *),",
            ),
            (
                "\tfor (n = 0; n < vdd_data->num_rate_max; n++) {\n"
                "\t\trrate = clk_hw_round_rate(hw, rate + 1);\n"
                "\t\tif (!rrate) {\n"
                "\t\t\t/*\n"
                "\t\t\t * If the parent is not ready before this clock,\n"
                "\t\t\t * most likely the round rate would fail.\n"
                "\t\t\t */\n"
                "\t\t\tpr_err(\"clk_hw_round_rate failed for %s\\n\",\n"
                "\t\t\t\t\tclk_hw_get_name(hw));\n"
                "\t\t\tgoto err_derive_device_list;\n"
                "\t\t}\n"
                "\n"
                "\t\tpr_debug(\"Rate %lu , uv %d, rrate %lu\\n\", rate + 1, uv,\n"
                "\t\t\t\tclk_hw_round_rate(hw, rate + 1));",
                "\tfor (n = 0; n < vdd_data->num_rate_max; n++) {\n"
                "\t\trrate_l = clk_hw_round_rate(hw, rate + 1);\n"
                "\t\tif (rrate_l <= 0) {\n"
                "\t\t\t/*\n"
                "\t\t\t * If the parent is not ready before this clock,\n"
                "\t\t\t * most likely the round rate would fail.\n"
                "\t\t\t */\n"
                "\t\t\tpr_err(\"clk_hw_round_rate failed for %s\\n\",\n"
                "\t\t\t\t\tclk_hw_get_name(hw));\n"
                "\t\t\tgoto err_derive_device_list;\n"
                "\t\t}\n"
                "\t\trrate = (unsigned long)rrate_l;\n"
                "\n"
                "\t\tpr_debug(\"Rate %lu , uv %d, rrate %lu\\n\", rate + 1, uv,\n"
                "\t\t\t\trrate);",
            ),
            (
                "err_derive_device_list:\n"
                "\tkfree(device_list);",
                "err_derive_device_list:\n"
                "\tfor (n = 0; n < count; n++)\n"
                "\t\tput_device(device_list[n]);\n"
                "\tkfree(device_list);",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/clk/qcom/clk-pll.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-pll.c",
        "/* COS17_R12_W3_PLL_FIX */",
        "clk-pll.c regmap_read checks, div-by-zero guards, NULL parent check & enable error propagation",
        [
            (
                "\tu32 l, m, n, config;\n"
                "\tunsigned long rate;\n"
                "\tu64 tmp;\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, pll->l_reg, &l);\n"
                "\tregmap_read(pll->clkr.regmap, pll->m_reg, &m);\n"
                "\tregmap_read(pll->clkr.regmap, pll->n_reg, &n);",
                "\tu32 l = 0, m = 0, n = 0, config = 0; /* COS17_R12_W3_PLL_FIX */\n"
                "\tunsigned long rate;\n"
                "\tu64 tmp;\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, pll->l_reg, &l) ||\n"
                "\t    regmap_read(pll->clkr.regmap, pll->m_reg, &m) ||\n"
                "\t    regmap_read(pll->clkr.regmap, pll->n_reg, &n))\n"
                "\t\treturn 0;",
            ),
            (
                "\tif (pll->post_div_width) {\n"
                "\t\tregmap_read(pll->clkr.regmap, pll->config_reg, &config);",
                "\tif (pll->post_div_width) {\n"
                "\t\tif (regmap_read(pll->clkr.regmap, pll->config_reg, &config))\n"
                "\t\t\treturn 0;",
            ),
            (
                "\tf = find_freq(pll->freq_tbl, req->rate);\n"
                "\tif (!f)\n"
                "\t\treq->rate = DIV_ROUND_UP_ULL(req->rate, req->best_parent_rate)\n"
                "\t\t\t\t\t\t* req->best_parent_rate;",
                "\tf = find_freq(pll->freq_tbl, req->rate);\n"
                "\tif (!f) {\n"
                "\t\tif (!req->best_parent_rate)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\treq->rate = DIV_ROUND_UP_ULL(req->rate, req->best_parent_rate)\n"
                "\t\t\t\t\t\t* req->best_parent_rate;\n"
                "\t}",
            ),
            (
                "\tregmap_read(pll->clkr.regmap, pll->mode_reg, &mode);\n"
                "\tenabled = (mode & enable_mask) == enable_mask;\n"
                "\n"
                "\tif (enabled)\n"
                "\t\tclk_pll_disable(hw);\n"
                "\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->l_reg, 0x3ff, f->l);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->m_reg, 0x7ffff, f->m);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->n_reg, 0x7ffff, f->n);\n"
                "\tregmap_write(pll->clkr.regmap, pll->config_reg, f->ibits);\n"
                "\n"
                "\tif (enabled)\n"
                "\t\tclk_pll_enable(hw);",
                "\tif (regmap_read(pll->clkr.regmap, pll->mode_reg, &mode))\n"
                "\t\treturn -EIO;\n"
                "\tenabled = (mode & enable_mask) == enable_mask;\n"
                "\n"
                "\tif (enabled)\n"
                "\t\tclk_pll_disable(hw);\n"
                "\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->l_reg, 0x3ff, f->l);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->m_reg, 0x7ffff, f->m);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->n_reg, 0x7ffff, f->n);\n"
                "\tregmap_write(pll->clkr.regmap, pll->config_reg, f->ibits);\n"
                "\n"
                "\tif (enabled)\n"
                "\t\treturn clk_pll_enable(hw);",
            ),
            (
                "\tint ret;\n"
                "\tstruct clk_pll *p = to_clk_pll(clk_hw_get_parent(hw));",
                "\tint ret;\n"
                "\tstruct clk_hw *parent = clk_hw_get_parent(hw);\n"
                "\tstruct clk_pll *p;\n"
                "\n"
                "\tif (!parent)\n"
                "\t\treturn -EINVAL;\n"
                "\tp = to_clk_pll(parent);",
            ),
            (
                "\tregmap_read(pll->clkr.regmap, pll->mode_reg, &mode);\n"
                "\tenabled = (mode & enable_mask) == enable_mask;\n"
                "\n"
                "\tif (enabled)\n"
                "\t\tclk_pll_disable(hw);\n"
                "\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->l_reg, 0x3ff, f->l);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->m_reg, 0x7ffff, f->m);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->n_reg, 0x7ffff, f->n);\n"
                "\n"
                "\tif (enabled)\n"
                "\t\tclk_pll_sr2_enable(hw);",
                "\tif (regmap_read(pll->clkr.regmap, pll->mode_reg, &mode))\n"
                "\t\treturn -EIO;\n"
                "\tenabled = (mode & enable_mask) == enable_mask;\n"
                "\n"
                "\tif (enabled)\n"
                "\t\tclk_pll_disable(hw);\n"
                "\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->l_reg, 0x3ff, f->l);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->m_reg, 0x7ffff, f->m);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->n_reg, 0x7ffff, f->n);\n"
                "\n"
                "\tif (enabled)\n"
                "\t\treturn clk_pll_sr2_enable(hw);",
            ),
            (
                "\tl_val = rate / prate;\n"
                "\n"
                "\tregmap_read(pll->clkr.regmap, pll->mode_reg, &mode);\n"
                "\tenabled = (mode & enable_mask) == enable_mask;\n"
                "\n"
                "\tif (enabled)\n"
                "\t\tclk_pll_disable(hw);\n"
                "\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->l_reg, 0x3ff, l_val);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->m_reg, 0x7ffff, 0);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->n_reg, 0x7ffff, 1);\n"
                "\n"
                "\tif (enabled)\n"
                "\t\tclk_pll_sr2_enable(hw);",
                "\tif (!prate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tl_val = rate / prate;\n"
                "\n"
                "\tif (regmap_read(pll->clkr.regmap, pll->mode_reg, &mode))\n"
                "\t\treturn -EIO;\n"
                "\tenabled = (mode & enable_mask) == enable_mask;\n"
                "\n"
                "\tif (enabled)\n"
                "\t\tclk_pll_disable(hw);\n"
                "\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->l_reg, 0x3ff, l_val);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->m_reg, 0x7ffff, 0);\n"
                "\tregmap_update_bits(pll->clkr.regmap, pll->n_reg, 0x7ffff, 1);\n"
                "\n"
                "\tif (enabled)\n"
                "\t\treturn clk_pll_sr2_enable(hw);",
            ),
            (
                "\tint size, i, val;\n"
                "\n"
                "\tstatic struct clk_register_data data[] = {",
                "\tint size, i;\n"
                "\tu32 val = 0;\n"
                "\n"
                "\tstatic struct clk_register_data data[] = {",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/clk/qcom/clk-rcg.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-rcg.c",
        "/* COS17_R12_W3_RCG_FIX */",
        "clk-rcg.c dyn_rcg parent bug, div-by-zero, unsigned underflow, NULL guards & regmap_read checks",
        [
            (
                "\tstruct clk_rcg *rcg = to_clk_rcg(hw);\n"
                "\tu32 ns;\n"
                "\n"
                "\tregmap_read(rcg->clkr.regmap, rcg->ns_reg, &ns);\n"
                "\tns = src_to_ns(&rcg->s, rcg->s.parent_map[index].cfg, ns);\n"
                "\tregmap_write(rcg->clkr.regmap, rcg->ns_reg, ns);\n"
                "\n"
                "\treturn 0;",
                "\tstruct clk_rcg *rcg = to_clk_rcg(hw); /* COS17_R12_W3_RCG_FIX */\n"
                "\tu32 ns = 0;\n"
                "\tint ret;\n"
                "\n"
                "\tif (index >= clk_hw_get_num_parents(hw))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = regmap_read(rcg->clkr.regmap, rcg->ns_reg, &ns);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tns = src_to_ns(&rcg->s, rcg->s.parent_map[index].cfg, ns);\n"
                "\treturn regmap_write(rcg->clkr.regmap, rcg->ns_reg, ns);",
            ),
            (
                "\tif (banked_p) {\n"
                "\t\tp = &rcg->p[new_bank];\n"
                "\t\tns = pre_div_to_ns(p, f->pre_div - 1, ns);\n"
                "\t}",
                "\tif (banked_p) {\n"
                "\t\tp = &rcg->p[new_bank];\n"
                "\t\tns = pre_div_to_ns(p, f->pre_div ? f->pre_div - 1 : 0, ns);\n"
                "\t}",
            ),
            (
                "\tregmap_read(rcg->clkr.regmap, rcg->bank_reg, &reg);\n"
                "\tbank = reg_to_bank(rcg, reg);\n"
                "\n"
                "\tregmap_read(rcg->clkr.regmap, rcg->ns_reg[bank], &ns);\n"
                "\n"
                "\tif (banked_mn) {\n"
                "\t\tregmap_read(rcg->clkr.regmap, rcg->md_reg[bank], &md);\n"
                "\t\tf.m = md_to_m(&rcg->mn[bank], md);\n"
                "\t\tf.n = ns_m_to_n(&rcg->mn[bank], ns, f.m);\n"
                "\t}\n"
                "\n"
                "\tif (banked_p)\n"
                "\t\tf.pre_div = ns_to_pre_div(&rcg->p[bank], ns) + 1;\n"
                "\n"
                "\tf.src = qcom_find_src_index(hw, rcg->s[bank].parent_map, index);\n"
                "\treturn configure_bank(rcg, &f);",
                "\tint ret;\n"
                "\n"
                "\tif (index >= clk_hw_get_num_parents(hw))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = regmap_read(rcg->clkr.regmap, rcg->bank_reg, &reg);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tbank = reg_to_bank(rcg, reg);\n"
                "\n"
                "\tret = regmap_read(rcg->clkr.regmap, rcg->ns_reg[bank], &ns);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tif (banked_mn) {\n"
                "\t\tret = regmap_read(rcg->clkr.regmap, rcg->md_reg[bank], &md);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\tf.m = md_to_m(&rcg->mn[bank], md);\n"
                "\t\tf.n = ns_m_to_n(&rcg->mn[bank], ns, f.m);\n"
                "\t}\n"
                "\n"
                "\tif (banked_p)\n"
                "\t\tf.pre_div = ns_to_pre_div(&rcg->p[bank], ns) + 1;\n"
                "\n"
                "\tf.src = rcg->s[bank].parent_map[index].src;\n"
                "\treturn configure_bank(rcg, &f);",
            ),
            (
                "\tif (mode) {\n"
                "\t\tu64 tmp = rate;\n"
                "\t\ttmp *= m;\n"
                "\t\tdo_div(tmp, n);\n"
                "\t\trate = tmp;\n"
                "\t}",
                "\tif (mode && n) {\n"
                "\t\tu64 tmp = rate;\n"
                "\t\ttmp *= m;\n"
                "\t\tdo_div(tmp, n);\n"
                "\t\trate = tmp;\n"
                "\t}",
            ),
            (
                "\tregmap_read(rcg->clkr.regmap, rcg->ns_reg, &ns);\n"
                "\tpre_div = ns_to_pre_div(&rcg->p, ns);\n"
                "\n"
                "\tif (rcg->mn.width) {\n"
                "\t\tregmap_read(rcg->clkr.regmap, rcg->md_reg, &md);\n"
                "\t\tm = md_to_m(mn, md);\n"
                "\t\tn = ns_m_to_n(mn, ns, m);\n"
                "\t\t/* MN counter mode is in hw.enable_reg sometimes */\n"
                "\t\tif (rcg->clkr.enable_reg != rcg->ns_reg)\n"
                "\t\t\tregmap_read(rcg->clkr.regmap, rcg->clkr.enable_reg, &mode);",
                "\tif (regmap_read(rcg->clkr.regmap, rcg->ns_reg, &ns))\n"
                "\t\treturn 0;\n"
                "\tpre_div = ns_to_pre_div(&rcg->p, ns);\n"
                "\n"
                "\tif (rcg->mn.width) {\n"
                "\t\tif (regmap_read(rcg->clkr.regmap, rcg->md_reg, &md))\n"
                "\t\t\treturn 0;\n"
                "\t\tm = md_to_m(mn, md);\n"
                "\t\tn = ns_m_to_n(mn, ns, m);\n"
                "\t\t/* MN counter mode is in hw.enable_reg sometimes */\n"
                "\t\tif (rcg->clkr.enable_reg != rcg->ns_reg) {\n"
                "\t\t\tif (regmap_read(rcg->clkr.regmap,\n"
                "\t\t\t\t\trcg->clkr.enable_reg, &mode))\n"
                "\t\t\t\treturn 0;\n"
                "\t\t}",
            ),
            (
                "\tregmap_read(rcg->clkr.regmap, rcg->bank_reg, &reg);\n"
                "\tbank = reg_to_bank(rcg, reg);\n"
                "\n"
                "\tregmap_read(rcg->clkr.regmap, rcg->ns_reg[bank], &ns);\n"
                "\tm = n = pre_div = mode = 0;\n"
                "\n"
                "\tif (banked_mn) {\n"
                "\t\tmn = &rcg->mn[bank];\n"
                "\t\tregmap_read(rcg->clkr.regmap, rcg->md_reg[bank], &md);",
                "\tif (regmap_read(rcg->clkr.regmap, rcg->bank_reg, &reg))\n"
                "\t\treturn 0;\n"
                "\tbank = reg_to_bank(rcg, reg);\n"
                "\n"
                "\tif (regmap_read(rcg->clkr.regmap, rcg->ns_reg[bank], &ns))\n"
                "\t\treturn 0;\n"
                "\tm = n = pre_div = mode = 0;\n"
                "\n"
                "\tif (banked_mn) {\n"
                "\t\tmn = &rcg->mn[bank];\n"
                "\t\tif (regmap_read(rcg->clkr.regmap, rcg->md_reg[bank], &md))\n"
                "\t\t\treturn 0;",
            ),
            (
                "\t\tif (f->n) {\n"
                "\t\t\tu64 tmp = rate;\n"
                "\t\t\ttmp = tmp * f->n;\n"
                "\t\t\tdo_div(tmp, f->m);\n"
                "\t\t\trate = tmp;\n"
                "\t\t}",
                "\t\tif (f->n) {\n"
                "\t\t\tu64 tmp = rate;\n"
                "\n"
                "\t\t\tif (!f->m)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\ttmp = tmp * f->n;\n"
                "\t\t\tdo_div(tmp, f->m);\n"
                "\t\t\trate = tmp;\n"
                "\t\t}",
            ),
            (
                "\tregmap_read(rcg->clkr.regmap, rcg->bank_reg, &reg);\n"
                "\tbank = reg_to_bank(rcg, reg);\n"
                "\ts = &rcg->s[bank];",
                "\tint ret;\n"
                "\n"
                "\tret = regmap_read(rcg->clkr.regmap, rcg->bank_reg, &reg);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tbank = reg_to_bank(rcg, reg);\n"
                "\ts = &rcg->s[bank];",
            ),
            (
                "\tconst struct freq_tbl *f = rcg->freq_tbl;\n"
                "\tstruct clk_hw *p;\n"
                "\tint index = qcom_find_src_index(hw, rcg->s.parent_map, f->src);\n"
                "\n"
                "\treq->best_parent_hw = p = clk_hw_get_parent_by_index(hw, index);\n"
                "\tif (!p)\n"
                "\t\treturn -EINVAL;\n"
                "\treq->best_parent_rate = clk_hw_round_rate(p, req->rate);",
                "\tconst struct freq_tbl *f = rcg->freq_tbl;\n"
                "\tstruct clk_hw *p;\n"
                "\tint index;\n"
                "\tunsigned long rrate;\n"
                "\n"
                "\tif (!f)\n"
                "\t\treturn -EINVAL;\n"
                "\tindex = qcom_find_src_index(hw, rcg->s.parent_map, f->src);\n"
                "\tif (index < 0)\n"
                "\t\treturn index;\n"
                "\n"
                "\treq->best_parent_hw = p = clk_hw_get_parent_by_index(hw, index);\n"
                "\tif (!p)\n"
                "\t\treturn -EINVAL;\n"
                "\trrate = clk_hw_round_rate(p, req->rate);\n"
                "\tif (req->rate && !rrate)\n"
                "\t\treturn -EINVAL;\n"
                "\treq->best_parent_rate = rrate;",
            ),
            (
                "\tunsigned int reset_reg;\n"
                "\n"
                "\tif (rcg->mn.reset_in_cc)\n"
                "\t\treset_reg = rcg->clkr.enable_reg;\n"
                "\telse\n"
                "\t\treset_reg = rcg->ns_reg;\n"
                "\n"
                "\tif (rcg->mn.width) {\n"
                "\t\tmask = BIT(mn->mnctr_reset_bit);\n"
                "\t\tregmap_update_bits(rcg->clkr.regmap, reset_reg, mask, mask);\n"
                "\n"
                "\t\tregmap_read(rcg->clkr.regmap, rcg->md_reg, &md);\n"
                "\t\tmd = mn_to_md(mn, f->m, f->n, md);\n"
                "\t\tregmap_write(rcg->clkr.regmap, rcg->md_reg, md);\n"
                "\n"
                "\t\tregmap_read(rcg->clkr.regmap, rcg->ns_reg, &ns);\n"
                "\t\t/* MN counter mode is in hw.enable_reg sometimes */\n"
                "\t\tif (rcg->clkr.enable_reg != rcg->ns_reg) {\n"
                "\t\t\tregmap_read(rcg->clkr.regmap, rcg->clkr.enable_reg, &ctl);\n"
                "\t\t\tctl = mn_to_reg(mn, f->m, f->n, ctl);\n"
                "\t\t\tregmap_write(rcg->clkr.regmap, rcg->clkr.enable_reg, ctl);\n"
                "\t\t} else {\n"
                "\t\t\tns = mn_to_reg(mn, f->m, f->n, ns);\n"
                "\t\t}\n"
                "\t\tns = mn_to_ns(mn, f->m, f->n, ns);\n"
                "\t} else {\n"
                "\t\tregmap_read(rcg->clkr.regmap, rcg->ns_reg, &ns);\n"
                "\t}\n"
                "\n"
                "\tns = pre_div_to_ns(&rcg->p, f->pre_div - 1, ns);",
                "\tunsigned int reset_reg;\n"
                "\tint ret;\n"
                "\n"
                "\tif (rcg->mn.reset_in_cc)\n"
                "\t\treset_reg = rcg->clkr.enable_reg;\n"
                "\telse\n"
                "\t\treset_reg = rcg->ns_reg;\n"
                "\n"
                "\tif (rcg->mn.width) {\n"
                "\t\tmask = BIT(mn->mnctr_reset_bit);\n"
                "\t\tregmap_update_bits(rcg->clkr.regmap, reset_reg, mask, mask);\n"
                "\n"
                "\t\tret = regmap_read(rcg->clkr.regmap, rcg->md_reg, &md);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\tmd = mn_to_md(mn, f->m, f->n, md);\n"
                "\t\tregmap_write(rcg->clkr.regmap, rcg->md_reg, md);\n"
                "\n"
                "\t\tret = regmap_read(rcg->clkr.regmap, rcg->ns_reg, &ns);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\t/* MN counter mode is in hw.enable_reg sometimes */\n"
                "\t\tif (rcg->clkr.enable_reg != rcg->ns_reg) {\n"
                "\t\t\tret = regmap_read(rcg->clkr.regmap,\n"
                "\t\t\t\t\t  rcg->clkr.enable_reg, &ctl);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\tctl = mn_to_reg(mn, f->m, f->n, ctl);\n"
                "\t\t\tregmap_write(rcg->clkr.regmap, rcg->clkr.enable_reg, ctl);\n"
                "\t\t} else {\n"
                "\t\t\tns = mn_to_reg(mn, f->m, f->n, ns);\n"
                "\t\t}\n"
                "\t\tns = mn_to_ns(mn, f->m, f->n, ns);\n"
                "\t} else {\n"
                "\t\tret = regmap_read(rcg->clkr.regmap, rcg->ns_reg, &ns);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tns = pre_div_to_ns(&rcg->p, f->pre_div ? f->pre_div - 1 : 0, ns);",
            ),
            (
                "\tp = req->best_parent_hw;\n"
                "\treq->best_parent_rate = clk_hw_round_rate(p, req->rate);",
                "\tunsigned long rrate;\n"
                "\n"
                "\tp = req->best_parent_hw;\n"
                "\tif (!p)\n"
                "\t\treturn -EINVAL;\n"
                "\trrate = clk_hw_round_rate(p, req->rate);\n"
                "\tif (req->rate && !rrate)\n"
                "\t\treturn -EINVAL;\n"
                "\treq->best_parent_rate = rrate;",
            ),
            (
                "\tfor (; frac->num; frac++) {\n"
                "\t\trequest = (req->rate * frac->den) / frac->num;\n"
                "\n"
                "\t\tsrc_rate = clk_hw_round_rate(req->best_parent_hw, request);\n"
                "\n"
                "\t\tif ((src_rate < (request - delta)) ||\n"
                "\t\t\t(src_rate > (request + delta)))\n"
                "\t\t\tcontinue;",
                "\tif (!req->best_parent_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (; frac->num; frac++) {\n"
                "\t\trequest = (req->rate * frac->den) / frac->num;\n"
                "\t\tif (request < (unsigned long)delta)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tsrc_rate = clk_hw_round_rate(req->best_parent_hw, request);\n"
                "\t\tif (!src_rate)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif ((src_rate < (request - delta)) ||\n"
                "\t\t\t(src_rate > (request + delta)))\n"
                "\t\t\tcontinue;",
            ),
            (
                "\tfor (; frac->num; frac++) {\n"
                "\t\trequest = (rate * frac->den) / frac->num;\n"
                "\n"
                "\t\tif ((parent_rate < (request - delta)) ||\n"
                "\t\t\t(parent_rate > (request + delta)))\n"
                "\t\t\tcontinue;",
                "\tfor (; frac->num; frac++) {\n"
                "\t\trequest = (rate * frac->den) / frac->num;\n"
                "\t\tif (request < (unsigned long)delta)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif ((parent_rate < (request - delta)) ||\n"
                "\t\t\t(parent_rate > (request + delta)))\n"
                "\t\t\tcontinue;",
            ),
            (
                "\tif (req->rate == 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsrc_rate = clk_hw_get_rate(req->best_parent_hw);",
                "\tif (req->rate == 0 || !req->best_parent_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsrc_rate = clk_hw_get_rate(req->best_parent_hw);",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/clk/qcom/clk-rcg2.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-rcg2.c",
        "/* COS17_R12_W3_RCG2_FIX */",
        "clk-rcg2.c force_enable err check, div-by-zero, OOB table/parent_map/DFS level, static data race, leaks & regmap_read checks",
        [
            (
                "\tfor (; count > 0; count--) {\n"
                "\t\tif (clk_rcg2_is_enabled(hw))\n"
                "\t\t\treturn ret;\n"
                "\t\t/* Delay for 1usec and retry polling the status bit */\n"
                "\t\tudelay(1);\n"
                "\t}",
                "\tfor (; count > 0; count--) { /* COS17_R12_W3_RCG2_FIX */\n"
                "\t\tint enabled = clk_rcg2_is_enabled(hw);\n"
                "\n"
                "\t\tif (enabled < 0)\n"
                "\t\t\treturn enabled;\n"
                "\t\tif (enabled > 0)\n"
                "\t\t\treturn 0;\n"
                "\t\t/* Delay for 1usec and retry polling the status bit */\n"
                "\t\tudelay(1);\n"
                "\t}",
            ),
            (
                "\tif (mode)\n"
                "\t\trate = mult_frac(rate, m, n);",
                "\tif (mode && n)\n"
                "\t\trate = mult_frac(rate, m, n);",
            ),
            (
                "\tregmap_read(rcg->clkr.regmap, RCG_CFG_OFFSET(rcg), &cfg);",
                "\tif (regmap_read(rcg->clkr.regmap, RCG_CFG_OFFSET(rcg), &cfg))\n"
                "\t\treturn 0;",
            ),
            (
                "\t\tregmap_read(rcg->clkr.regmap, RCG_M_OFFSET(rcg), &m);\n"
                "\t\tm &= mask;\n"
                "\t\tregmap_read(rcg->clkr.regmap, RCG_N_OFFSET(rcg), &n);",
                "\t\tif (regmap_read(rcg->clkr.regmap, RCG_M_OFFSET(rcg), &m))\n"
                "\t\t\treturn 0;\n"
                "\t\tm &= mask;\n"
                "\t\tif (regmap_read(rcg->clkr.regmap, RCG_N_OFFSET(rcg), &n))\n"
                "\t\t\treturn 0;",
            ),
            (
                "\t\tf_curr = qcom_find_freq(rcg->freq_tbl, rcg->current_freq);\n"
                "\t\tif (!f_curr)\n"
                "\t\t\treturn -EINVAL;",
                "\t\tf_curr = qcom_find_freq(rcg->freq_tbl, rcg->current_freq);\n"
                "\t\tif (!f_curr)\n"
                "\t\t\treturn 0;",
            ),
            (
                "\t\tif (f->n) {\n"
                "\t\t\tu64 tmp = rate;\n"
                "\t\t\ttmp = tmp * f->n;\n"
                "\t\t\tdo_div(tmp, f->m);\n"
                "\t\t\trate = tmp;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\trate =  clk_hw_get_rate(p);\n"
                "\t}\n"
                "\treq->best_parent_hw = p;\n"
                "\treq->best_parent_rate = clk_hw_round_rate(p, rate);",
                "\t\tif (f->n) {\n"
                "\t\t\tu64 tmp = rate;\n"
                "\n"
                "\t\t\tif (!f->m)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\ttmp = tmp * f->n;\n"
                "\t\t\tdo_div(tmp, f->m);\n"
                "\t\t\trate = tmp;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\trate =  clk_hw_get_rate(p);\n"
                "\t}\n"
                "\treq->best_parent_hw = p;\n"
                "\treq->best_parent_rate = clk_hw_round_rate(p, rate);",
            ),
            (
                "\tif (rcg->mnd_width) {\n"
                "\t\tmask = BIT(rcg->mnd_width) - 1;\n"
                "\t\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + M_REG, &cfg);\n"
                "\t\tif ((cfg & mask) != (f->m & mask))\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + N_REG, &cfg);\n"
                "\t\tif ((cfg & mask) != (~(f->n - f->m) & mask))\n"
                "\t\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tmask = (BIT(rcg->hid_width) - 1) | CFG_SRC_SEL_MASK;\n"
                "\n"
                "\tindex = qcom_find_src_index(hw, rcg->parent_map, f->src);\n"
                "\n"
                "\tnew_cfg = ((f->pre_div << CFG_SRC_DIV_SHIFT) |\n"
                "\t\t(rcg->parent_map[index].cfg << CFG_SRC_SEL_SHIFT)) & mask;\n"
                "\n"
                "\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG, &cfg);",
                "\tif (rcg->mnd_width) {\n"
                "\t\tmask = BIT(rcg->mnd_width) - 1;\n"
                "\t\tif (regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + M_REG, &cfg))\n"
                "\t\t\treturn false;\n"
                "\t\tif ((cfg & mask) != (f->m & mask))\n"
                "\t\t\treturn false;\n"
                "\n"
                "\t\tif (regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + N_REG, &cfg))\n"
                "\t\t\treturn false;\n"
                "\t\tif ((cfg & mask) != (~(f->n - f->m) & mask))\n"
                "\t\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tmask = (BIT(rcg->hid_width) - 1) | CFG_SRC_SEL_MASK;\n"
                "\n"
                "\tindex = qcom_find_src_index(hw, rcg->parent_map, f->src);\n"
                "\tif (index < 0)\n"
                "\t\treturn false;\n"
                "\n"
                "\tnew_cfg = ((f->pre_div << CFG_SRC_DIV_SHIFT) |\n"
                "\t\t(rcg->parent_map[index].cfg << CFG_SRC_SEL_SHIFT)) & mask;\n"
                "\n"
                "\tif (regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG, &cfg))\n"
                "\t\treturn false;",
            ),
            (
                "\tstatic struct clk_register_data *data;\n"
                "\tint i, val;",
                "\tconst struct clk_register_data *data;\n"
                "\tint i;\n"
                "\tu32 val = 0;",
            ),
            (
                "\tif (n > freq_tbl_size - 1)\n"
                "\t\treturn -EINVAL;",
                "\tif (n >= freq_tbl_size)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\t\tnew_src_index = qcom_find_src_index(hw, rcg->parent_map,\n"
                "\t\t\t\t\t\t\tf->src);\n"
                "\n"
                "\t\tcurr_src = clk_hw_get_parent_by_index(hw, curr_src_index);",
                "\t\tnew_src_index = qcom_find_src_index(hw, rcg->parent_map,\n"
                "\t\t\t\t\t\t\tf->src);\n"
                "\t\tif (curr_src_index < 0 || new_src_index < 0)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\tcurr_src = clk_hw_get_parent_by_index(hw, curr_src_index);",
            ),
            (
                "\tret = clk_rcg2_configure(rcg, f);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tif (rcg->flags & FORCE_ENABLE_RCG) {\n"
                "\t\tif (!force_enabled)\n"
                "\t\t\tclk_rcg2_clear_force_enable(hw);\n"
                "\t\tdisable_unprepare_rcg_srcs(curr_src->clk, new_src->clk);\n"
                "\t}",
                "\tret = clk_rcg2_configure(rcg, f);\n"
                "\tif (rcg->flags & FORCE_ENABLE_RCG) {\n"
                "\t\tif (!force_enabled)\n"
                "\t\t\tclk_rcg2_clear_force_enable(hw);\n"
                "\t\tdisable_unprepare_rcg_srcs(curr_src->clk, new_src->clk);\n"
                "\t}\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
            ),
            (
                "\tu32 notn_m_val, n_val, m_val, d_val, not2d_val, mask;\n"
                "\tu32 duty_per = (duty->num * 100) / duty->den;\n"
                "\n"
                "\tif (!rcg->mnd_width)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmask = BIT(rcg->mnd_width) - 1;\n"
                "\n"
                "\tregmap_read(rcg->clkr.regmap, RCG_N_OFFSET(rcg), &notn_m_val);\n"
                "\tregmap_read(rcg->clkr.regmap, RCG_M_OFFSET(rcg), &m_val);\n"
                "\n"
                "\tn_val = (~(notn_m_val) + m_val) & mask;",
                "\tu32 notn_m_val = 0, n_val, m_val = 0, d_val, not2d_val, mask;\n"
                "\tu32 duty_per;\n"
                "\n"
                "\tif (!duty || !duty->den)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!rcg->mnd_width)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tduty_per = (duty->num * 100) / duty->den;\n"
                "\tmask = BIT(rcg->mnd_width) - 1;\n"
                "\n"
                "\tret = regmap_read(rcg->clkr.regmap, RCG_N_OFFSET(rcg), &notn_m_val);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tret = regmap_read(rcg->clkr.regmap, RCG_M_OFFSET(rcg), &m_val);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tm_val &= mask;\n"
                "\tn_val = (~(notn_m_val) + m_val) & mask;\n"
                "\tif (n_val < m_val)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\tstruct freq_tbl f = *rcg->freq_tbl;\n"
                "\tconst struct frac_entry *frac;\n"
                "\tint delta = 100000;\n"
                "\ts64 src_rate = parent_rate;\n"
                "\ts64 request;\n"
                "\tu32 mask = BIT(rcg->hid_width) - 1;\n"
                "\tu32 hid_div;\n"
                "\n"
                "\tif (src_rate == 810000000)",
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\tstruct freq_tbl f;\n"
                "\tconst struct frac_entry *frac;\n"
                "\tint delta = 100000;\n"
                "\ts64 src_rate = parent_rate;\n"
                "\ts64 request;\n"
                "\tu32 mask = BIT(rcg->hid_width) - 1;\n"
                "\tu32 hid_div = 0;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!rcg->freq_tbl)\n"
                "\t\treturn -EINVAL;\n"
                "\tf = *rcg->freq_tbl;\n"
                "\n"
                "\tif (src_rate == 810000000)",
            ),
            (
                "\t\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG,\n"
                "\t\t\t\t&hid_div);\n"
                "\t\tf.pre_div = hid_div;\n"
                "\t\tf.pre_div >>= CFG_SRC_DIV_SHIFT;\n"
                "\t\tf.pre_div &= mask;\n"
                "\t\tf.m = frac->num;\n"
                "\t\tf.n = frac->den;\n"
                "\n"
                "\t\treturn clk_rcg2_configure(rcg, &f);",
                "\t\tret = regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG,\n"
                "\t\t\t\t  &hid_div);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\tf.pre_div = hid_div;\n"
                "\t\tf.pre_div >>= CFG_SRC_DIV_SHIFT;\n"
                "\t\tf.pre_div &= mask;\n"
                "\t\tf.m = frac->num;\n"
                "\t\tf.n = frac->den;\n"
                "\n"
                "\t\treturn clk_rcg2_configure(rcg, &f);",
            ),
            (
                "\tu32 hid_div;\n"
                "\tint index = qcom_find_src_index(hw, rcg->parent_map, f->src);\n"
                "\n"
                "\t/* Force the correct parent */\n"
                "\treq->best_parent_hw = clk_hw_get_parent_by_index(hw, index);",
                "\tu32 hid_div = 0;\n"
                "\tint index, ret;\n"
                "\n"
                "\tif (!f)\n"
                "\t\treturn -EINVAL;\n"
                "\tindex = qcom_find_src_index(hw, rcg->parent_map, f->src);\n"
                "\tif (index < 0)\n"
                "\t\treturn index;\n"
                "\n"
                "\t/* Force the correct parent */\n"
                "\treq->best_parent_hw = clk_hw_get_parent_by_index(hw, index);",
            ),
            (
                "\t\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG,\n"
                "\t\t\t\t&hid_div);\n"
                "\t\thid_div >>= CFG_SRC_DIV_SHIFT;",
                "\t\tret = regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG,\n"
                "\t\t\t\t  &hid_div);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\thid_div >>= CFG_SRC_DIV_SHIFT;",
            ),
            (
                "\tconst struct freq_tbl *f = rcg->freq_tbl;\n"
                "\tint index = qcom_find_src_index(hw, rcg->parent_map, f->src);\n"
                "\tunsigned long parent_rate, div;\n"
                "\tu32 mask = BIT(rcg->hid_width) - 1;\n"
                "\tstruct clk_hw *p;\n"
                "\n"
                "\tif (req->rate == 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treq->best_parent_hw = p = clk_hw_get_parent_by_index(hw, index);\n"
                "\tif (!p)\n"
                "\t\treturn -EINVAL;\n"
                "\treq->best_parent_rate = parent_rate = clk_hw_round_rate(p, req->rate);\n"
                "\n"
                "\tdiv = DIV_ROUND_UP((2 * parent_rate), req->rate) - 1;",
                "\tconst struct freq_tbl *f = rcg->freq_tbl;\n"
                "\tint index;\n"
                "\tunsigned long parent_rate, div;\n"
                "\tu32 mask = BIT(rcg->hid_width) - 1;\n"
                "\tstruct clk_hw *p;\n"
                "\n"
                "\tif (req->rate == 0 || !f)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tindex = qcom_find_src_index(hw, rcg->parent_map, f->src);\n"
                "\tif (index < 0)\n"
                "\t\treturn index;\n"
                "\n"
                "\treq->best_parent_hw = p = clk_hw_get_parent_by_index(hw, index);\n"
                "\tif (!p)\n"
                "\t\treturn -EINVAL;\n"
                "\tparent_rate = clk_hw_round_rate(p, req->rate);\n"
                "\tif (!parent_rate)\n"
                "\t\treturn -EINVAL;\n"
                "\treq->best_parent_rate = parent_rate;\n"
                "\n"
                "\tdiv = parent_rate ? DIV_ROUND_UP((2 * parent_rate), req->rate) - 1 : 0;",
            ),
            (
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\tstruct freq_tbl f = *rcg->freq_tbl;\n"
                "\tunsigned long div;\n"
                "\tu32 mask = BIT(rcg->hid_width) - 1;\n"
                "\n"
                "\tdiv = DIV_ROUND_UP((2 * parent_rate), rate) - 1;",
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\tstruct freq_tbl f;\n"
                "\tunsigned long div;\n"
                "\tu32 mask = BIT(rcg->hid_width) - 1;\n"
                "\n"
                "\tif (!rcg->freq_tbl || !rate)\n"
                "\t\treturn -EINVAL;\n"
                "\tf = *rcg->freq_tbl;\n"
                "\n"
                "\tdiv = parent_rate ? DIV_ROUND_UP((2 * parent_rate), rate) - 1 : 0;",
            ),
            (
                "\tstruct clk_hw *p;\n"
                "\tunsigned long rate = req->rate;\n"
                "\n"
                "\tif (rate == 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tp = req->best_parent_hw;\n"
                "\treq->best_parent_rate = parent_rate = clk_hw_round_rate(p, rate);\n"
                "\n"
                "\tdiv = DIV_ROUND_UP((2 * parent_rate), rate) - 1;",
                "\tstruct clk_hw *p;\n"
                "\tunsigned long rate = req->rate;\n"
                "\n"
                "\tif (rate == 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tp = req->best_parent_hw;\n"
                "\tif (!p)\n"
                "\t\treturn -EINVAL;\n"
                "\tparent_rate = clk_hw_round_rate(p, rate);\n"
                "\tif (!parent_rate)\n"
                "\t\treturn -EINVAL;\n"
                "\treq->best_parent_rate = parent_rate;\n"
                "\n"
                "\tdiv = parent_rate ? DIV_ROUND_UP((2 * parent_rate), rate) - 1 : 0;",
            ),
            (
                "\tdiv = DIV_ROUND_UP((2 * parent_rate), rate) - 1;\n"
                "\tdiv = min_t(u32, div, mask);\n"
                "\n"
                "\tf.pre_div = div;\n"
                "\n"
                "\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG, &cfg);",
                "\tint ret;\n"
                "\n"
                "\tif (!rate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdiv = parent_rate ? DIV_ROUND_UP((2 * parent_rate), rate) - 1 : 0;\n"
                "\tdiv = min_t(u32, div, mask);\n"
                "\n"
                "\tf.pre_div = div;\n"
                "\n"
                "\tret = regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG, &cfg);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
            ),
            (
                "\tfor (; frac->num; frac++) {\n"
                "\t\trequest = (req->rate * frac->den) / frac->num;\n"
                "\n"
                "\t\tsrc_rate = clk_hw_round_rate(req->best_parent_hw, request);\n"
                "\t\tif ((src_rate < (request - delta)) ||\n"
                "\t\t\t(src_rate > (request + delta)))\n"
                "\t\t\tcontinue;",
                "\tif (!req->best_parent_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (; frac->num; frac++) {\n"
                "\t\trequest = (req->rate * frac->den) / frac->num;\n"
                "\t\tif (request < (unsigned long)delta)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tsrc_rate = clk_hw_round_rate(req->best_parent_hw, request);\n"
                "\t\tif (!src_rate)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif ((src_rate < (request - delta)) ||\n"
                "\t\t\t(src_rate > (request + delta)))\n"
                "\t\t\tcontinue;",
            ),
            (
                "\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG, &cfg);\n"
                "\tcfg &= CFG_SRC_SEL_MASK;\n"
                "\tcfg >>= CFG_SRC_SEL_SHIFT;\n"
                "\n"
                "\tfor (i = 0; i < num_parents; i++)\n"
                "\t\tif (cfg == rcg->parent_map[i].cfg) {\n"
                "\t\t\tf.src = rcg->parent_map[i].src;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\tfor (; frac->num; frac++) {\n"
                "\t\trequest = (rate * frac->den) / frac->num;\n"
                "\n"
                "\t\tif ((parent_rate < (request - delta)) ||\n"
                "\t\t\t(parent_rate > (request + delta)))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG,\n"
                "\t\t\t\t&hid_div);",
                "\tint ret;\n"
                "\n"
                "\tret = regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG, &cfg);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tcfg &= CFG_SRC_SEL_MASK;\n"
                "\tcfg >>= CFG_SRC_SEL_SHIFT;\n"
                "\n"
                "\tfor (i = 0; i < num_parents; i++)\n"
                "\t\tif (cfg == rcg->parent_map[i].cfg) {\n"
                "\t\t\tf.src = rcg->parent_map[i].src;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\tif (i == num_parents)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (; frac->num; frac++) {\n"
                "\t\trequest = (rate * frac->den) / frac->num;\n"
                "\t\tif (request < (unsigned long)delta)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif ((parent_rate < (request - delta)) ||\n"
                "\t\t\t(parent_rate > (request + delta)))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tret = regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG,\n"
                "\t\t\t\t  &hid_div);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;",
            ),
            (
                "\tif (!parent)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsrc_rate = clk_get_rate(parent->clk);",
                "\tint ret;\n"
                "\n"
                "\tif (!parent || !rate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsrc_rate = clk_get_rate(parent->clk);",
            ),
            (
                "\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG, &cfg);\n"
                "\thid_div = cfg;\n"
                "\tcfg &= CFG_SRC_SEL_MASK;\n"
                "\tcfg >>= CFG_SRC_SEL_SHIFT;\n"
                "\n"
                "\tfor (i = 0; i < num_parents; i++)\n"
                "\t\tif (cfg == rcg->parent_map[i].cfg) {\n"
                "\t\t\tf.src = rcg->parent_map[i].src;\n"
                "\t\t\tbreak;\n"
                "\t}",
                "\tret = regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG, &cfg);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\thid_div = cfg;\n"
                "\tcfg &= CFG_SRC_SEL_MASK;\n"
                "\tcfg >>= CFG_SRC_SEL_SHIFT;\n"
                "\n"
                "\tfor (i = 0; i < num_parents; i++)\n"
                "\t\tif (cfg == rcg->parent_map[i].cfg) {\n"
                "\t\t\tf.src = rcg->parent_map[i].src;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\tif (i == num_parents)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "static int clk_dp_determine_rate(struct clk_hw *hw,\n"
                "\t\tstruct clk_rate_request *req)\n"
                "{\n"
                "\treq->best_parent_rate = clk_hw_round_rate(req->best_parent_hw,\n"
                "\t\t\t\t\t\t\treq->best_parent_rate);\n"
                "\treturn 0;\n"
                "}",
                "static int clk_dp_determine_rate(struct clk_hw *hw,\n"
                "\t\tstruct clk_rate_request *req)\n"
                "{\n"
                "\tunsigned long rrate;\n"
                "\n"
                "\tif (!req->best_parent_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\trrate = clk_hw_round_rate(req->best_parent_hw,\n"
                "\t\t\t\t  req->best_parent_rate);\n"
                "\tif (req->best_parent_rate && !rrate)\n"
                "\t\treturn -EINVAL;\n"
                "\treq->best_parent_rate = rrate;\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "\tret = clk_rcg2_configure(rcg, f);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn clk_rcg2_clear_force_enable(hw);",
                "\tret = clk_rcg2_configure(rcg, f);\n"
                "\tif (ret) {\n"
                "\t\tclk_rcg2_clear_force_enable(hw);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn clk_rcg2_clear_force_enable(hw);",
            ),
            (
                "\tret = update_config(rcg);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn clk_rcg2_clear_force_enable(hw);",
                "\tret = update_config(rcg);\n"
                "\tif (ret) {\n"
                "\t\tclk_rcg2_clear_force_enable(hw);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn clk_rcg2_clear_force_enable(hw);",
            ),
            # clk_rcg2_shared_disable: never write uninitialized cfg back on regmap_read failure
            (
                "\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG, &cfg);\n"
                "\n"
                "\t/*\n"
                "\t * Park the RCG at a safe configuration - sourced off of safe source.",
                "\tif (regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + CFG_REG, &cfg))\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n"
                "\t * Park the RCG at a safe configuration - sourced off of safe source.",
            ),
            # clk_rcg2_dfs_populate_freq: check regmap_read returns
            (
                "\tint i, num_parents;\n"
                "\n"
                "\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + SE_PERF_DFSR(l), &cfg);",
                "\tint i, num_parents, ret;\n"
                "\n"
                "\tret = regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + SE_PERF_DFSR(l), &cfg);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
            ),
            (
                "\t\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + SE_PERF_M_DFSR(l),\n"
                "\t\t\t    &val);\n"
                "\t\tval &= mask;\n"
                "\t\tf->m = val;\n"
                "\n"
                "\t\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + SE_PERF_N_DFSR(l),\n"
                "\t\t\t    &val);",
                "\t\tret = regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + SE_PERF_M_DFSR(l),\n"
                "\t\t\t\t  &val);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\tval &= mask;\n"
                "\t\tf->m = val;\n"
                "\n"
                "\t\tret = regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + SE_PERF_N_DFSR(l),\n"
                "\t\t\t\t  &val);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;",
            ),
            # clk_rcg2_dfs_populate_freq_table: only publish freq_tbl after success; free on error
            (
                "\tint i, ret;\n"
                "\n"
                "\t/* Allocate space for 1 extra since table is NULL terminated */\n"
                "\tfreq_tbl = kcalloc(MAX_PERF_LEVEL + 1, sizeof(*freq_tbl), GFP_KERNEL);\n"
                "\tif (!freq_tbl)\n"
                "\t\treturn -ENOMEM;\n"
                "\trcg->freq_tbl = freq_tbl;\n"
                "\n"
                "\tfor (i = 0; i < MAX_PERF_LEVEL; i++) {\n"
                "\t\tret =\n"
                "\t\tclk_rcg2_dfs_populate_freq(&rcg->clkr.hw, i, freq_tbl + i);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n"
                "\treturn ret;",
                "\tint i, ret = 0;\n"
                "\n"
                "\t/* Allocate space for 1 extra since table is NULL terminated */\n"
                "\tfreq_tbl = kcalloc(MAX_PERF_LEVEL + 1, sizeof(*freq_tbl), GFP_KERNEL);\n"
                "\tif (!freq_tbl)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tfor (i = 0; i < MAX_PERF_LEVEL; i++) {\n"
                "\t\tret =\n"
                "\t\tclk_rcg2_dfs_populate_freq(&rcg->clkr.hw, i, freq_tbl + i);\n"
                "\t\tif (ret) {\n"
                "\t\t\tkfree(freq_tbl);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n"
                "\trcg->freq_tbl = freq_tbl;\n"
                "\treturn 0;",
            ),
            # clk_rcg2_dfs_recalc_rate: check regmap_read and bounds-check level < MAX_PERF_LEVEL
            (
                "\tregmap_read(rcg->clkr.regmap,\n"
                "\t\t    rcg->cmd_rcgr + SE_CMD_DFSR_OFFSET, &level);\n"
                "\tlevel &= GENMASK(4, 1);\n"
                "\tlevel >>= 1;\n"
                "\n"
                "\tif (rcg->freq_tbl)\n"
                "\t\treturn rcg->freq_tbl[level].freq;",
                "\tif (regmap_read(rcg->clkr.regmap,\n"
                "\t\t\trcg->cmd_rcgr + SE_CMD_DFSR_OFFSET, &level))\n"
                "\t\treturn 0;\n"
                "\tlevel &= GENMASK(4, 1);\n"
                "\tlevel >>= 1;\n"
                "\tif (level >= MAX_PERF_LEVEL)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (rcg->freq_tbl)\n"
                "\t\treturn rcg->freq_tbl[level].freq;",
            ),
            (
                "\tregmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + SE_PERF_DFSR(level),\n"
                "\t\t    &cfg);\n"
                "\n"
                "\tmask = BIT(rcg->hid_width) - 1;\n"
                "\tpre_div = 1;\n"
                "\tif (cfg & mask)\n"
                "\t\tpre_div = cfg & mask;\n"
                "\n"
                "\tmode = cfg & CFG_MODE_MASK;\n"
                "\tmode >>= CFG_MODE_SHIFT;\n"
                "\tif (mode) {\n"
                "\t\tmask = BIT(rcg->mnd_width) - 1;\n"
                "\t\tregmap_read(rcg->clkr.regmap,\n"
                "\t\t\t    rcg->cmd_rcgr + SE_PERF_M_DFSR(level), &m);\n"
                "\t\tm &= mask;\n"
                "\n"
                "\t\tregmap_read(rcg->clkr.regmap,\n"
                "\t\t\t    rcg->cmd_rcgr + SE_PERF_N_DFSR(level), &n);",
                "\tif (regmap_read(rcg->clkr.regmap, rcg->cmd_rcgr + SE_PERF_DFSR(level),\n"
                "\t\t\t&cfg))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmask = BIT(rcg->hid_width) - 1;\n"
                "\tpre_div = 1;\n"
                "\tif (cfg & mask)\n"
                "\t\tpre_div = cfg & mask;\n"
                "\n"
                "\tmode = cfg & CFG_MODE_MASK;\n"
                "\tmode >>= CFG_MODE_SHIFT;\n"
                "\tif (mode) {\n"
                "\t\tmask = BIT(rcg->mnd_width) - 1;\n"
                "\t\tif (regmap_read(rcg->clkr.regmap,\n"
                "\t\t\t\trcg->cmd_rcgr + SE_PERF_M_DFSR(level), &m))\n"
                "\t\t\treturn 0;\n"
                "\t\tm &= mask;\n"
                "\n"
                "\t\tif (regmap_read(rcg->clkr.regmap,\n"
                "\t\t\t\trcg->cmd_rcgr + SE_PERF_N_DFSR(level), &n))\n"
                "\t\t\treturn 0;",
            ),
            # clk_rcg2_dependent_*: guard !dependent_hw, rollback enable & propagate determine_rate error
            (
                "static int clk_rcg2_dependent_enable(struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\tint ret;\n"
                "\n"
                "\tret = clk_rcg2_enable(hw);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn clk_enable(rcg->clkr.dependent_hw->clk);\n"
                "}\n"
                "\n"
                "static void clk_rcg2_dependent_disable(struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\n"
                "\tclk_rcg2_disable(hw);\n"
                "\tclk_disable(rcg->clkr.dependent_hw->clk);\n"
                "}\n"
                "\n"
                "static int clk_rcg2_dependent_set_parent(struct clk_hw *hw, u8 index)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\tstruct clk_hw *p_hw;\n"
                "\tint ret;\n"
                "\n"
                "\tret = clk_rcg2_set_parent(hw, index);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tp_hw = clk_hw_get_parent_by_index(rcg->clkr.dependent_hw, index);\n"
                "\tif (!p_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn clk_set_parent(rcg->clkr.dependent_hw->clk, p_hw->clk);\n"
                "}\n"
                "\n"
                "static int clk_rcg2_dependent_determine_rate(struct clk_hw *hw,\n"
                "\t\t\t\t\t\t struct clk_rate_request *req)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\n"
                "\t__clk_determine_rate(rcg->clkr.dependent_hw, req);\n"
                "\n"
                "\treturn clk_rcg2_determine_rate(hw, req);\n"
                "}\n"
                "\n"
                "static int clk_rcg2_dependent_set_rate(struct clk_hw *hw,\n"
                "\t\t\t\tunsigned long rate, unsigned long parent_rate)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\n"
                "\tret = clk_rcg2_set_rate(hw, rate, parent_rate);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn clk_set_rate(rcg->clkr.dependent_hw->clk, rate);\n"
                "}\n"
                "\n"
                "static int clk_rcg2_dependent_set_rate_and_parent(struct clk_hw *hw,\n"
                "\t\tunsigned long rate, unsigned long parent_rate, u8 index)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\tint ret;\n"
                "\n"
                "\tret = clk_rcg2_set_rate_and_parent(hw, rate, parent_rate, index);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn clk_set_rate(rcg->clkr.dependent_hw->clk, rate);\n"
                "}\n"
                "\n"
                "static int clk_rcg2_dependent_prepare(struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\n"
                "\treturn clk_prepare(rcg->clkr.dependent_hw->clk);\n"
                "}\n"
                "\n"
                "static void clk_rcg2_dependent_unprepare(struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\n"
                "\tclk_unprepare(rcg->clkr.dependent_hw->clk);\n"
                "}",
                "static int clk_rcg2_dependent_enable(struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\tint ret;\n"
                "\n"
                "\tif (!rcg->clkr.dependent_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = clk_rcg2_enable(hw);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tret = clk_enable(rcg->clkr.dependent_hw->clk);\n"
                "\tif (ret)\n"
                "\t\tclk_rcg2_disable(hw);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void clk_rcg2_dependent_disable(struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\n"
                "\tclk_rcg2_disable(hw);\n"
                "\tif (rcg->clkr.dependent_hw)\n"
                "\t\tclk_disable(rcg->clkr.dependent_hw->clk);\n"
                "}\n"
                "\n"
                "static int clk_rcg2_dependent_set_parent(struct clk_hw *hw, u8 index)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\tstruct clk_hw *p_hw;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!rcg->clkr.dependent_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = clk_rcg2_set_parent(hw, index);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tp_hw = clk_hw_get_parent_by_index(rcg->clkr.dependent_hw, index);\n"
                "\tif (!p_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn clk_set_parent(rcg->clkr.dependent_hw->clk, p_hw->clk);\n"
                "}\n"
                "\n"
                "static int clk_rcg2_dependent_determine_rate(struct clk_hw *hw,\n"
                "\t\t\t\t\t\t struct clk_rate_request *req)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\tint ret;\n"
                "\n"
                "\tif (!rcg->clkr.dependent_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = __clk_determine_rate(rcg->clkr.dependent_hw, req);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn clk_rcg2_determine_rate(hw, req);\n"
                "}\n"
                "\n"
                "static int clk_rcg2_dependent_set_rate(struct clk_hw *hw,\n"
                "\t\t\t\tunsigned long rate, unsigned long parent_rate)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\n"
                "\tif (!rcg->clkr.dependent_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = clk_rcg2_set_rate(hw, rate, parent_rate);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn clk_set_rate(rcg->clkr.dependent_hw->clk, rate);\n"
                "}\n"
                "\n"
                "static int clk_rcg2_dependent_set_rate_and_parent(struct clk_hw *hw,\n"
                "\t\tunsigned long rate, unsigned long parent_rate, u8 index)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\tint ret;\n"
                "\n"
                "\tif (!rcg->clkr.dependent_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = clk_rcg2_set_rate_and_parent(hw, rate, parent_rate, index);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn clk_set_rate(rcg->clkr.dependent_hw->clk, rate);\n"
                "}\n"
                "\n"
                "static int clk_rcg2_dependent_prepare(struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\n"
                "\tif (!rcg->clkr.dependent_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn clk_prepare(rcg->clkr.dependent_hw->clk);\n"
                "}\n"
                "\n"
                "static void clk_rcg2_dependent_unprepare(struct clk_hw *hw)\n"
                "{\n"
                "\tstruct clk_rcg2 *rcg = to_clk_rcg2(hw);\n"
                "\n"
                "\tif (rcg->clkr.dependent_hw)\n"
                "\t\tclk_unprepare(rcg->clkr.dependent_hw->clk);\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/clk/qcom/clk-regmap-divider.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-regmap-divider.c",
        "/* COS17_R12_W3_REGMAP_DIV_FIX */",
        "clk-regmap-divider.c regmap_read checks, negative divider_get_val, NULL parent & error divide guards",
        [
            (
                "\tu32 val;\n"
                "\n"
                "\tregmap_read(clkr->regmap, divider->reg, &val);",
                "\tu32 val = 0; /* COS17_R12_W3_REGMAP_DIV_FIX */\n"
                "\tint ret;\n"
                "\n"
                "\tret = regmap_read(clkr->regmap, divider->reg, &val);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
            ),
            (
                "\tu32 div;\n"
                "\n"
                "\tdiv = divider_get_val(rate, parent_rate, divider->table,\n"
                "\t\t\t      divider->width, CLK_DIVIDER_ROUND_CLOSEST |\n"
                "\t\t\t      divider->flags);\n"
                "\n"
                "\treturn regmap_update_bits(clkr->regmap, divider->reg,\n"
                "\t\t\t\t  (BIT(divider->width) - 1) << divider->shift,\n"
                "\t\t\t\t  div << divider->shift);",
                "\tint div;\n"
                "\n"
                "\tdiv = divider_get_val(rate, parent_rate, divider->table,\n"
                "\t\t\t      divider->width, CLK_DIVIDER_ROUND_CLOSEST |\n"
                "\t\t\t      divider->flags);\n"
                "\tif (div < 0)\n"
                "\t\treturn div;\n"
                "\n"
                "\treturn regmap_update_bits(clkr->regmap, divider->reg,\n"
                "\t\t\t\t  (BIT(divider->width) - 1) << divider->shift,\n"
                "\t\t\t\t  (u32)div << divider->shift);",
            ),
            (
                "\tstruct clk_regmap *clkr = &divider->clkr;\n"
                "\tu32 div;\n"
                "\n"
                "\tregmap_read(clkr->regmap, divider->reg, &div);",
                "\tstruct clk_regmap *clkr = &divider->clkr;\n"
                "\tu32 div = 0;\n"
                "\n"
                "\tif (regmap_read(clkr->regmap, divider->reg, &div))\n"
                "\t\treturn 0;",
            ),
            (
                "\tstruct clk_regmap *clkr = &divider->clkr;\n"
                "\tstruct clk_regmap *parent_clkr = to_clk_regmap(parent_hw);\n"
                "\tu32 div;\n"
                "\n"
                "\tregmap_read(clkr->regmap, divider->reg, &div);\n"
                "\tdiv >>= divider->shift;\n"
                "\tdiv &= BIT(divider->width) - 1;\n"
                "\tdiv += 1;\n"
                "\n"
                "\tif (parent_clkr && parent_clkr->ops && parent_clkr->ops->list_rate)\n"
                "\t\treturn (parent_clkr->ops->list_rate(parent_hw, n, fmax) / div);",
                "\tstruct clk_regmap *clkr = &divider->clkr;\n"
                "\tstruct clk_regmap *parent_clkr;\n"
                "\tu32 div = 0;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!parent_hw)\n"
                "\t\treturn -EINVAL;\n"
                "\tparent_clkr = to_clk_regmap(parent_hw);\n"
                "\n"
                "\tret = regmap_read(clkr->regmap, divider->reg, &div);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tdiv >>= divider->shift;\n"
                "\tdiv &= BIT(divider->width) - 1;\n"
                "\tdiv += 1;\n"
                "\n"
                "\tif (parent_clkr && parent_clkr->ops && parent_clkr->ops->list_rate) {\n"
                "\t\tlong prate = parent_clkr->ops->list_rate(parent_hw, n, fmax);\n"
                "\n"
                "\t\tif (prate < 0)\n"
                "\t\t\treturn prate;\n"
                "\t\treturn prate / div;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/clk/qcom/clk-regmap-mux-div.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-regmap-mux-div.c",
        "/* COS17_R12_W3_MUX_DIV_FIX */",
        "clk-regmap-mux-div.c NULL parent guards, negative round_rate, unmatched best_rate & get_src_div error checks",
        [
            (
                "\tfor (i = 0; i < clk_hw_get_num_parents(hw); i++) {\n"
                "\t\tstruct clk_hw *parent = clk_hw_get_parent_by_index(hw, i);\n"
                "\t\tunsigned long parent_rate = clk_hw_get_rate(parent);\n"
                "\n"
                "\t\tmax_div = BIT(md->hid_width) - 1;\n"
                "\t\tfor (div = 1; div < max_div; div++) {\n"
                "\t\t\tparent_rate = mult_frac(req_rate, div, 2);\n"
                "\t\t\tparent_rate = clk_hw_round_rate(parent, parent_rate);\n"
                "\t\t\tactual_rate = mult_frac(parent_rate, 2, div);",
                "\tfor (i = 0; i < clk_hw_get_num_parents(hw); i++) { /* COS17_R12_W3_MUX_DIV_FIX */\n"
                "\t\tstruct clk_hw *parent = clk_hw_get_parent_by_index(hw, i);\n"
                "\t\tunsigned long parent_rate;\n"
                "\n"
                "\t\tif (!parent)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tmax_div = BIT(md->hid_width) - 1;\n"
                "\t\tfor (div = 1; div < max_div; div++) {\n"
                "\t\t\tparent_rate = mult_frac(req_rate, div, 2);\n"
                "\t\t\tparent_rate = clk_hw_round_rate(parent, parent_rate);\n"
                "\t\t\tif (req_rate && !parent_rate)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tactual_rate = mult_frac(parent_rate, 2, div);",
            ),
            (
                "\tfor (i = 0; i < clk_hw_get_num_parents(hw); i++) {\n"
                "\t\tstruct clk_hw *parent = clk_hw_get_parent_by_index(hw, i);\n"
                "\t\tunsigned long parent_rate = clk_hw_get_rate(parent);\n"
                "\n"
                "\t\tmax_div = BIT(md->hid_width) - 1;\n"
                "\t\tfor (div = 1; div < max_div; div++) {\n"
                "\t\t\tparent_rate = mult_frac(rate, div, 2);\n"
                "\t\t\tparent_rate = clk_hw_round_rate(parent, parent_rate);\n"
                "\t\t\tactual_rate = mult_frac(parent_rate, 2, div);\n"
                "\n"
                "\t\t\tif (is_better_rate(rate, best_rate, actual_rate)) {\n"
                "\t\t\t\tbest_rate = actual_rate;\n"
                "\t\t\t\tbest_src = md->parent_map[i].cfg;\n"
                "\t\t\t\tbest_div = div - 1;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (actual_rate < rate || best_rate <= rate)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tret = mux_div_set_src_div(md, best_src, best_div);",
                "\tfor (i = 0; i < clk_hw_get_num_parents(hw); i++) {\n"
                "\t\tstruct clk_hw *parent = clk_hw_get_parent_by_index(hw, i);\n"
                "\t\tunsigned long parent_rate;\n"
                "\n"
                "\t\tif (!parent)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tmax_div = BIT(md->hid_width) - 1;\n"
                "\t\tfor (div = 1; div < max_div; div++) {\n"
                "\t\t\tparent_rate = mult_frac(rate, div, 2);\n"
                "\t\t\tparent_rate = clk_hw_round_rate(parent, parent_rate);\n"
                "\t\t\tif (rate && !parent_rate)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tactual_rate = mult_frac(parent_rate, 2, div);\n"
                "\n"
                "\t\t\tif (is_better_rate(rate, best_rate, actual_rate)) {\n"
                "\t\t\t\tbest_rate = actual_rate;\n"
                "\t\t\t\tbest_src = md->parent_map[i].cfg;\n"
                "\t\t\t\tbest_div = div - 1;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (actual_rate < rate || best_rate <= rate)\n"
                "\t\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (!best_rate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = mux_div_set_src_div(md, best_src, best_div);",
            ),
            (
                "\tu32 i, div, src = 0;\n"
                "\n"
                "\tmux_div_get_src_div(md, &src, &div);",
                "\tu32 i, div = 0, src = 0;\n"
                "\n"
                "\tif (mux_div_get_src_div(md, &src, &div))\n"
                "\t\treturn 0;",
            ),
            (
                "\tu32 div, src;\n"
                "\tint i, num_parents = clk_hw_get_num_parents(hw);\n"
                "\tconst char *name = clk_hw_get_name(hw);\n"
                "\n"
                "\tmux_div_get_src_div(md, &src, &div);\n"
                "\tfor (i = 0; i < num_parents; i++)\n"
                "\t\tif (src == md->parent_map[i].cfg) {\n"
                "\t\t\tstruct clk_hw *p = clk_hw_get_parent_by_index(hw, i);\n"
                "\t\t\tunsigned long parent_rate = clk_hw_get_rate(p);",
                "\tu32 div = 0, src = 0;\n"
                "\tint i, num_parents = clk_hw_get_num_parents(hw);\n"
                "\tconst char *name = clk_hw_get_name(hw);\n"
                "\n"
                "\tif (mux_div_get_src_div(md, &src, &div))\n"
                "\t\treturn 0;\n"
                "\tfor (i = 0; i < num_parents; i++)\n"
                "\t\tif (src == md->parent_map[i].cfg) {\n"
                "\t\t\tstruct clk_hw *p = clk_hw_get_parent_by_index(hw, i);\n"
                "\t\t\tunsigned long parent_rate;\n"
                "\n"
                "\t\t\tif (!p)\n"
                "\t\t\t\treturn 0;\n"
                "\t\t\tparent_rate = clk_hw_get_rate(p);",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/clk/qcom/clk-regmap-mux.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-regmap-mux.c",
        "/* COS17_R12_W3_REGMAP_MUX_FIX */",
        "clk-regmap-mux.c regmap_read check, negative cfg index cast & set_parent bounds guard",
        [
            (
                "\tunsigned int val;\n"
                "\n"
                "\tregmap_read(clkr->regmap, mux->reg, &val);\n"
                "\n"
                "\tval >>= mux->shift;\n"
                "\tval &= mask;\n"
                "\n"
                "\tif (mux->parent_map)\n"
                "\t\treturn qcom_find_cfg_index(hw, mux->parent_map, val);\n"
                "\n"
                "\treturn val;",
                "\tunsigned int val = 0; /* COS17_R12_W3_REGMAP_MUX_FIX */\n"
                "\tint ret;\n"
                "\n"
                "\tif (regmap_read(clkr->regmap, mux->reg, &val))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tval >>= mux->shift;\n"
                "\tval &= mask;\n"
                "\n"
                "\tif (mux->parent_map) {\n"
                "\t\tret = qcom_find_cfg_index(hw, mux->parent_map, val);\n"
                "\t\treturn ret < 0 ? 0 : ret;\n"
                "\t}\n"
                "\n"
                "\treturn val;",
            ),
            (
                "\tif (mux->parent_map)\n"
                "\t\tindex = mux->parent_map[index].cfg;",
                "\tif (index >= clk_hw_get_num_parents(hw))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (mux->parent_map)\n"
                "\t\tindex = mux->parent_map[index].cfg;",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/clk/qcom/clk-regmap.c (preserve COS17_CLK_REGMAP_PM_LEAK_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-regmap.c",
        "/* COS17_R12_W3_REGMAP_FIX */",
        "clk-regmap.c spinlock on clk_regmap_list, unsigned long rate truncation fix & NULL rclk->dev guards",
        [
            (
                "#include <linux/pm_runtime.h>\n",
                "#include <linux/pm_runtime.h>\n"
                "#include <linux/spinlock.h> /* COS17_R12_W3_REGMAP_FIX */\n",
            ),
            (
                "static LIST_HEAD(clk_regmap_list);",
                "static LIST_HEAD(clk_regmap_list);\n"
                "static DEFINE_SPINLOCK(clk_regmap_list_lock);\n"
                "\n"
                "static void devm_clk_regmap_list_del(void *data)\n"
                "{\n"
                "\tstruct clk_regmap *rclk = data;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&clk_regmap_list_lock, flags);\n"
                "\tlist_del_init(&rclk->list_node);\n"
                "\tspin_unlock_irqrestore(&clk_regmap_list_lock, flags);\n"
                "}",
            ),
            (
                "\tstruct clk_regmap *rclk = to_clk_regmap(hw);\n"
                "\tint rate = clk_hw_get_rate(hw);\n"
                "\tint vdd_level;",
                "\tstruct clk_regmap *rclk = to_clk_regmap(hw);\n"
                "\tunsigned long rate = clk_hw_get_rate(hw);\n"
                "\tint vdd_level;",
            ),
            (
                "\tstruct clk_regmap *rclk;\n"
                "\n"
                "\tif (hw) {\n"
                "\t\tlist_for_each_entry(rclk, &clk_regmap_list, list_node)\n"
                "\t\t\tif (&rclk->hw  == hw)\n"
                "\t\t\t\treturn true;\n"
                "\t}\n"
                "\n"
                "\treturn false;",
                "\tstruct clk_regmap *rclk;\n"
                "\tunsigned long flags;\n"
                "\tbool found = false;\n"
                "\n"
                "\tif (hw) {\n"
                "\t\tspin_lock_irqsave(&clk_regmap_list_lock, flags);\n"
                "\t\tlist_for_each_entry(rclk, &clk_regmap_list, list_node) {\n"
                "\t\t\tif (&rclk->hw == hw) {\n"
                "\t\t\t\tfound = true;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tspin_unlock_irqrestore(&clk_regmap_list_lock, flags);\n"
                "\t}\n"
                "\n"
                "\treturn found;",
            ),
            (
                "\tret = devm_clk_hw_register(dev, &rclk->hw);\n"
                "\tif (!ret)\n"
                "\t\tlist_add(&rclk->list_node, &clk_regmap_list);",
                "\tret = devm_clk_hw_register(dev, &rclk->hw);\n"
                "\tif (!ret) {\n"
                "\t\tunsigned long flags;\n"
                "\n"
                "\t\tspin_lock_irqsave(&clk_regmap_list_lock, flags);\n"
                "\t\tlist_add(&rclk->list_node, &clk_regmap_list);\n"
                "\t\tspin_unlock_irqrestore(&clk_regmap_list_lock, flags);\n"
                "\t\tif (dev)\n"
                "\t\t\tret = devm_add_action_or_reset(dev,\n"
                "\t\t\t\t\t\t       devm_clk_regmap_list_del,\n"
                "\t\t\t\t\t\t       rclk);\n"
                "\t}",
            ),
            (
                "void devm_clk_regmap_list_node(struct device *dev, struct clk_regmap *rclk)\n"
                "{\n"
                "\tlist_add(&rclk->list_node, &clk_regmap_list);\n"
                "}",
                "void devm_clk_regmap_list_node(struct device *dev, struct clk_regmap *rclk)\n"
                "{\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&clk_regmap_list_lock, flags);\n"
                "\tlist_add(&rclk->list_node, &clk_regmap_list);\n"
                "\tspin_unlock_irqrestore(&clk_regmap_list_lock, flags);\n"
                "\tif (dev)\n"
                "\t\tdevm_add_action_or_reset(dev, devm_clk_regmap_list_del, rclk);\n"
                "}",
            ),
            (
                "\tif (pm_runtime_enabled(rclk->dev)) {\n"
                "\t\tret = pm_runtime_get_sync(rclk->dev);",
                "\tif (rclk && rclk->dev && pm_runtime_enabled(rclk->dev)) {\n"
                "\t\tret = pm_runtime_get_sync(rclk->dev);",
            ),
            (
                "\tif (pm_runtime_enabled(rclk->dev))\n"
                "\t\tpm_runtime_put_sync(rclk->dev);",
                "\tif (rclk && rclk->dev && pm_runtime_enabled(rclk->dev))\n"
                "\t\tpm_runtime_put_sync(rclk->dev);",
            ),
        ],
    )

    # =========================================================================
    # 14. drivers/clk/qcom/clk-rpmh.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-rpmh.c",
        "/* COS17_R12_W3_RPMH_FIX */",
        "clk-rpmh.c stale cmd.data reset, state mask compare, aggr_state rollback, BCM unit div-by-zero & lock, double res_addr add guard",
        [
            (
                "\tstruct device *dev;\n"
                "\tstruct clk_rpmh *peer;\n"
                "};",
                "\tstruct device *dev; /* COS17_R12_W3_RPMH_FIX */\n"
                "\tstruct clk_rpmh *peer;\n"
                "\tbool addr_resolved;\n"
                "};",
            ),
            (
                "\tfor (; state <= RPMH_ACTIVE_ONLY_STATE; state++) {\n"
                "\t\tif (has_state_changed(c, state)) {\n"
                "\t\t\tif (cmd_state & BIT(state))\n"
                "\t\t\t\tcmd.data = on_val;",
                "\tfor (; state <= RPMH_ACTIVE_ONLY_STATE; state++) {\n"
                "\t\tif (has_state_changed(c, state)) {\n"
                "\t\t\tcmd.data = (cmd_state & BIT(state)) ? on_val : 0;",
            ),
            (
                "\t/* Nothing required to be done if already off or on */\n"
                "\tif (enable == c->state)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tc->state = enable ? c->valid_state_mask : 0;\n"
                "\tc->aggr_state = c->state | c->peer->state;\n"
                "\tc->peer->aggr_state = c->aggr_state;\n"
                "\n"
                "\tret = clk_rpmh_send_aggregate_command(c);\n"
                "\tif (!ret)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (ret && enable)\n"
                "\t\tc->state = 0;\n"
                "\telse if (ret)\n"
                "\t\tc->state = c->valid_state_mask;",
                "\t/* Nothing required to be done if already off or on */\n"
                "\tif (enable == (c->state != 0))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tc->state = enable ? c->valid_state_mask : 0;\n"
                "\tc->aggr_state = c->state | c->peer->state;\n"
                "\tc->peer->aggr_state = c->aggr_state;\n"
                "\n"
                "\tret = clk_rpmh_send_aggregate_command(c);\n"
                "\tif (!ret)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tc->state = enable ? 0 : c->valid_state_mask;\n"
                "\tc->aggr_state = c->state | c->peer->state;\n"
                "\tc->peer->aggr_state = c->aggr_state;",
            ),
            (
                "\treturn prate / r->div;",
                "\treturn r->div ? prate / r->div : 0;",
            ),
            (
                "static int clk_rpmh_bcm_send_cmd(struct clk_rpmh *c, bool enable)\n"
                "{\n"
                "\tstruct tcs_cmd cmd = { 0 };\n"
                "\tu32 cmd_state;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tmutex_lock(&rpmh_clk_lock);\n"
                "\tif (enable) {\n"
                "\t\tcmd_state = 1;\n"
                "\t\tif (c->aggr_state)\n"
                "\t\t\tcmd_state = c->aggr_state;\n"
                "\t} else {\n"
                "\t\tcmd_state = 0;\n"
                "\t}\n"
                "\n"
                "\tif (cmd_state > BCM_TCS_CMD_VOTE_MASK)\n"
                "\t\tcmd_state = BCM_TCS_CMD_VOTE_MASK;\n"
                "\n"
                "\tif (c->last_sent_aggr_state != cmd_state) {\n"
                "\t\tcmd.addr = c->res_addr;\n"
                "\t\tcmd.data = BCM_TCS_CMD(1, enable, 0, cmd_state);\n"
                "\n"
                "\t\tret = clk_rpmh_send(c, RPMH_ACTIVE_ONLY_STATE, &cmd, enable);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(c->dev, \"set active state of %s failed: (%d)\\n\",\n"
                "\t\t\t\tc->res_name, ret);\n"
                "\t\t} else {\n"
                "\t\t\tc->last_sent_aggr_state = cmd_state;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmutex_unlock(&rpmh_clk_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}",
                "static int __clk_rpmh_bcm_send_cmd(struct clk_rpmh *c, bool enable)\n"
                "{\n"
                "\tstruct tcs_cmd cmd = { 0 };\n"
                "\tu32 cmd_state;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (enable) {\n"
                "\t\tcmd_state = 1;\n"
                "\t\tif (c->aggr_state)\n"
                "\t\t\tcmd_state = c->aggr_state;\n"
                "\t} else {\n"
                "\t\tcmd_state = 0;\n"
                "\t}\n"
                "\n"
                "\tif (cmd_state > BCM_TCS_CMD_VOTE_MASK)\n"
                "\t\tcmd_state = BCM_TCS_CMD_VOTE_MASK;\n"
                "\n"
                "\tif (c->last_sent_aggr_state != cmd_state) {\n"
                "\t\tcmd.addr = c->res_addr;\n"
                "\t\tcmd.data = BCM_TCS_CMD(1, enable, 0, cmd_state);\n"
                "\n"
                "\t\tret = clk_rpmh_send(c, RPMH_ACTIVE_ONLY_STATE, &cmd, enable);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(c->dev, \"set active state of %s failed: (%d)\\n\",\n"
                "\t\t\t\tc->res_name, ret);\n"
                "\t\t} else {\n"
                "\t\t\tc->last_sent_aggr_state = cmd_state;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int clk_rpmh_bcm_send_cmd(struct clk_rpmh *c, bool enable)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tmutex_lock(&rpmh_clk_lock);\n"
                "\tret = __clk_rpmh_bcm_send_cmd(c, enable);\n"
                "\tmutex_unlock(&rpmh_clk_lock);\n"
                "\n"
                "\treturn ret;\n"
                "}",
            ),
            (
                "\tstruct clk_rpmh *c = to_clk_rpmh(hw);\n"
                "\n"
                "\tc->aggr_state = rate / c->unit;\n"
                "\t/*\n"
                "\t * Since any non-zero value sent to hw would result in enabling the\n"
                "\t * clock, only send the value if the clock has already been prepared.\n"
                "\t */\n"
                "\tif (clk_hw_is_prepared(hw))\n"
                "\t\tclk_rpmh_bcm_send_cmd(c, true);\n"
                "\n"
                "\treturn 0;",
                "\tstruct clk_rpmh *c = to_clk_rpmh(hw);\n"
                "\tu32 old_state;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!c->unit)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&rpmh_clk_lock);\n"
                "\told_state = c->aggr_state;\n"
                "\tc->aggr_state = rate / c->unit;\n"
                "\t/*\n"
                "\t * Since any non-zero value sent to hw would result in enabling the\n"
                "\t * clock, only send the value if the clock has already been prepared.\n"
                "\t */\n"
                "\tif (clk_hw_is_prepared(hw)) {\n"
                "\t\tret = __clk_rpmh_bcm_send_cmd(c, true);\n"
                "\t\tif (ret)\n"
                "\t\t\tc->aggr_state = old_state;\n"
                "\t}\n"
                "\tmutex_unlock(&rpmh_clk_lock);\n"
                "\n"
                "\treturn ret;",
            ),
            (
                "\tunsigned int idx = clkspec->args[0];\n"
                "\tstruct clk_rpmh *c;\n"
                "\n"
                "\tif (idx >= rpmh->num_clks) {",
                "\tunsigned int idx;\n"
                "\tstruct clk_rpmh *c;\n"
                "\n"
                "\tif (clkspec->args_count < 1)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\tidx = clkspec->args[0];\n"
                "\n"
                "\tif (idx >= rpmh->num_clks) {",
            ),
            (
                "\t\trpmh_clk->res_addr += res_addr;\n"
                "\t\trpmh_clk->dev = &pdev->dev;",
                "\t\tif (!rpmh_clk->addr_resolved) {\n"
                "\t\t\trpmh_clk->res_addr += res_addr;\n"
                "\t\t\trpmh_clk->addr_resolved = true;\n"
                "\t\t}\n"
                "\t\trpmh_clk->dev = &pdev->dev;",
            ),
        ],
    )

    # =========================================================================
    # 15. drivers/clk/qcom/common.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/common.c",
        "/* COS17_R12_W3_COMMON_FIX */",
        "common.c NULL freq/map guards, set_critical DT refcount leak & shadow var, critical OPP skip, get_voltage guards & runtime_resume unwind",
        [
            (
                "\tconst struct freq_tbl *best = NULL;\n"
                "\n"
                "\tfor ( ; f->freq; f++) {",
                "\tconst struct freq_tbl *best = NULL; /* COS17_R12_W3_COMMON_FIX */\n"
                "\n"
                "\tif (!f)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tfor ( ; f->freq; f++) {",
            ),
            (
                "\tint i, num_parents = clk_hw_get_num_parents(hw);\n"
                "\n"
                "\tfor (i = 0; i < num_parents; i++)\n"
                "\t\tif (src == map[i].src)",
                "\tint i, num_parents = clk_hw_get_num_parents(hw);\n"
                "\n"
                "\tif (!map)\n"
                "\t\treturn -ENOENT;\n"
                "\n"
                "\tfor (i = 0; i < num_parents; i++)\n"
                "\t\tif (src == map[i].src)",
            ),
            (
                "\tint i, num_parents = clk_hw_get_num_parents(hw);\n"
                "\n"
                "\tfor (i = 0; i < num_parents; i++)\n"
                "\t\tif (cfg == map[i].cfg)",
                "\tint i, num_parents = clk_hw_get_num_parents(hw);\n"
                "\n"
                "\tif (!map)\n"
                "\t\treturn -ENOENT;\n"
                "\n"
                "\tfor (i = 0; i < num_parents; i++)\n"
                "\t\tif (cfg == map[i].cfg)",
            ),
            (
                "\t\tcnt = of_count_phandle_with_args(np, \"clocks\", \"#clock-cells\");\n"
                "\n"
                "\t\tfor (i = 0; i < cnt; i++) {\n"
                "\t\t\tof_parse_phandle_with_args(np, \"clocks\", \"#clock-cells\",\n"
                "\t\t\t\t\t\t   i, &args);\n"
                "\t\t\tclock_idx = args.args[0];\n"
                "\n"
                "\t\t\tif (args.np != dev->of_node || clock_idx >= cc->num_rclks)\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\tif (cc->rclks[clock_idx])\n"
                "\t\t\t\tcc->rclks[clock_idx]->flags |= QCOM_CLK_IS_CRITICAL;\n"
                "\t\t\tof_node_put(args.np);\n"
                "\t\t}",
                "\t\tcnt = of_count_phandle_with_args(np, \"clocks\", \"#clock-cells\");\n"
                "\n"
                "\t\tif (cnt > 0) {\n"
                "\t\t\tint j;\n"
                "\n"
                "\t\t\tfor (j = 0; j < cnt; j++) {\n"
                "\t\t\t\tif (of_parse_phandle_with_args(np, \"clocks\",\n"
                "\t\t\t\t\t\t\t       \"#clock-cells\",\n"
                "\t\t\t\t\t\t\t       j, &args))\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\tif (args.args_count < 1 ||\n"
                "\t\t\t\t    args.np != dev->of_node ||\n"
                "\t\t\t\t    args.args[0] >= cc->num_rclks) {\n"
                "\t\t\t\t\tof_node_put(args.np);\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tclock_idx = args.args[0];\n"
                "\n"
                "\t\t\t\tif (cc->rclks[clock_idx])\n"
                "\t\t\t\t\tcc->rclks[clock_idx]->flags |= QCOM_CLK_IS_CRITICAL;\n"
                "\t\t\t\tof_node_put(args.np);\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "\t\tclk_hw_populate_clock_opp_table(dev->of_node, &rclks[i]->hw);\n"
                "\n"
                "\t\t/*\n"
                "\t\t * Critical clocks are enabled by devm_clk_register_regmap()\n"
                "\t\t * and registration skipped. So remove from rclks so that the\n"
                "\t\t * get() callback returns NULL and client requests are stubbed.\n"
                "\t\t */\n"
                "\t\tif (rclks[i]->flags & QCOM_CLK_IS_CRITICAL)\n"
                "\t\t\trclks[i] = NULL;",
                "\t\t/*\n"
                "\t\t * Critical clocks are enabled by devm_clk_register_regmap()\n"
                "\t\t * and registration skipped. So remove from rclks so that the\n"
                "\t\t * get() callback returns NULL and client requests are stubbed.\n"
                "\t\t */\n"
                "\t\tif (rclks[i]->flags & QCOM_CLK_IS_CRITICAL) {\n"
                "\t\t\trclks[i] = NULL;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tclk_hw_populate_clock_opp_table(dev->of_node, &rclks[i]->hw);",
            ),
            (
                "\tbase = devm_ioremap_resource(&pdev->dev, res);\n"
                "\tif (IS_ERR(base))\n"
                "\t\treturn -ENOMEM;",
                "\tbase = devm_ioremap_resource(&pdev->dev, res);\n"
                "\tif (IS_ERR(base))\n"
                "\t\treturn PTR_ERR(base);",
            ),
            (
                "\tstruct clk_hw *hw = __clk_get_hw(clk);\n"
                "\tint vdd_level;\n"
                "\n"
                "\tif (!clk_is_regmap_clk(hw))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trclk = to_clk_regmap(hw);\n"
                "\tvdd_level = clk_find_vdd_level(hw, &rclk->vdd_data, rate);\n"
                "\tif (vdd_level < 0)\n"
                "\t\treturn vdd_level;\n"
                "\n"
                "\treturn rclk->vdd_data.vdd_class->vdd_uv[vdd_level];",
                "\tstruct clk_hw *hw;\n"
                "\tint vdd_level;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(clk))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\thw = __clk_get_hw(clk);\n"
                "\tif (IS_ERR_OR_NULL(hw) || !clk_is_regmap_clk(hw))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trclk = to_clk_regmap(hw);\n"
                "\tif (!rclk->vdd_data.vdd_class || !rclk->vdd_data.vdd_class->vdd_uv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tvdd_level = clk_find_vdd_level(hw, &rclk->vdd_data, rate);\n"
                "\tif (vdd_level < 0 || vdd_level >= rclk->vdd_data.vdd_class->num_levels)\n"
                "\t\treturn vdd_level < 0 ? vdd_level : -EINVAL;\n"
                "\n"
                "\treturn rclk->vdd_data.vdd_class->vdd_uv[vdd_level];",
            ),
            (
                "\tfor (i = 0; i < desc->num_clk_regulators; i++) {\n"
                "\t\tvdd_data.vdd_class = desc->clk_regulators[i];\n"
                "\t\tif (!vdd_data.vdd_class)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tret = clk_vote_vdd_level(&vdd_data, 1);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_warn(dev, \"%s: failed to vote voltage\\n\", __func__);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (desc->path) {\n"
                "\t\tret = icc_set_bw(desc->path, 0, 1);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_warn(dev, \"%s: failed to vote bw\\n\", __func__);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tret = pm_clk_resume(dev);\n"
                "\tif (ret)\n"
                "\t\tdev_warn(dev, \"%s: failed to enable clocks\\n\", __func__);\n"
                "\n"
                "\treturn ret;",
                "\tfor (i = 0; i < desc->num_clk_regulators; i++) {\n"
                "\t\tvdd_data.vdd_class = desc->clk_regulators[i];\n"
                "\t\tif (!vdd_data.vdd_class)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tret = clk_vote_vdd_level(&vdd_data, 1);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_warn(dev, \"%s: failed to vote voltage\\n\", __func__);\n"
                "\t\t\tgoto err_unvote_vdd;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (desc->path) {\n"
                "\t\tret = icc_set_bw(desc->path, 0, 1);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_warn(dev, \"%s: failed to vote bw\\n\", __func__);\n"
                "\t\t\tgoto err_unvote_vdd;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tret = pm_clk_resume(dev);\n"
                "\tif (ret) {\n"
                "\t\tdev_warn(dev, \"%s: failed to enable clocks\\n\", __func__);\n"
                "\t\tif (desc->path)\n"
                "\t\t\ticc_set_bw(desc->path, 0, 0);\n"
                "\t\tgoto err_unvote_vdd;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_unvote_vdd:\n"
                "\tfor (i--; i >= 0; i--) {\n"
                "\t\tvdd_data.vdd_class = desc->clk_regulators[i];\n"
                "\t\tif (vdd_data.vdd_class)\n"
                "\t\t\tclk_unvote_vdd_level(&vdd_data, 1);\n"
                "\t}\n"
                "\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 16. drivers/clk/qcom/gdsc-regulator.c (preserve COS17_GDSC_REGMAP_IS_ERR_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/gdsc-regulator.c",
        "/* COS17_R12_W3_GDSC_REG_FIX */",
        "gdsc-regulator.c immutable regmap_config, root clk error unwind, vote_bit error return, regmap_read/DT string checks & wait_val mask",
        [
            (
                "\tu32 reg;\n"
                "\n"
                "\tregmap_read(gds->regmap, REG_OFFSET, &reg);",
                "\tu32 reg = 0; /* COS17_R12_W3_GDSC_REG_FIX */\n"
                "\n"
                "\tregmap_read(gds->regmap, REG_OFFSET, &reg);",
            ),
            (
                "\tfor (; count > 0; count--) {\n"
                "\t\tregmap_read(regmap, REG_OFFSET, &val);\n"
                "\t\tval &= PWR_ON_MASK;",
                "\tfor (; count > 0; count--) {\n"
                "\t\tif (regmap_read(regmap, REG_OFFSET, &val)) {\n"
                "\t\t\tudelay(1);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tval &= PWR_ON_MASK;",
            ),
            (
                "\tregmap_read(sc->regmap, REG_OFFSET, &regval);\n"
                "\tif (!(regval & SW_COLLAPSE_MASK)) {\n"
                "\t\t/*\n"
                "\t\t * Do not enable via a QMP request if the GDSC is already\n"
                "\t\t * enabled by software.\n"
                "\t\t */\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tpkt.size = MAX_LEN;\n"
                "\tpkt.data = buf;\n"
                "\n"
                "\tret = mbox_send_message(sc->mbox, &pkt);\n"
                "\tif (ret < 0)\n"
                "\t\tdev_err(&sc->rdev->dev, \"qmp message send failed, ret=%d\\n\",\n"
                "\t\t\tret);\n"
                "\n"
                "\treturn ret;",
                "\tret = regmap_read(sc->regmap, REG_OFFSET, &regval);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tif (!(regval & SW_COLLAPSE_MASK)) {\n"
                "\t\t/*\n"
                "\t\t * Do not enable via a QMP request if the GDSC is already\n"
                "\t\t * enabled by software.\n"
                "\t\t */\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tpkt.size = MAX_LEN;\n"
                "\tpkt.data = buf;\n"
                "\n"
                "\tret = mbox_send_message(sc->mbox, &pkt);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(&sc->rdev->dev, \"qmp message send failed, ret=%d\\n\",\n"
                "\t\t\tret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn 0;",
            ),
            (
                "\tuint32_t regval, hw_ctrl_regval = 0x0;\n"
                "\tint i, ret = 0;\n"
                "\n"
                "\tif (sc->skip_disable_before_enable)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (sc->root_en || sc->force_root_en) {\n"
                "\t\tclk_prepare_enable(sc->clocks[sc->root_clk_idx]);\n"
                "\t\tsc->is_root_clk_voted = true;\n"
                "\t}\n"
                "\n"
                "\tregmap_read(sc->regmap, REG_OFFSET, &regval);\n"
                "\tif (regval & HW_CONTROL_MASK) {\n"
                "\t\tdev_warn(&rdev->dev, \"Invalid enable while %s is under HW control, reg:0x%x\\n\",\n"
                "\t\t\t\tsc->rdesc.name, regval);\n"
                "\t\treturn -EBUSY;\n"
                "\t}",
                "\tuint32_t regval = 0, hw_ctrl_regval = 0x0;\n"
                "\tint i, ret = 0;\n"
                "\tbool root_clk_enabled = false;\n"
                "\n"
                "\tif (sc->skip_disable_before_enable)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (sc->root_en || sc->force_root_en) {\n"
                "\t\tret = clk_prepare_enable(sc->clocks[sc->root_clk_idx]);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\tsc->is_root_clk_voted = true;\n"
                "\t\troot_clk_enabled = true;\n"
                "\t}\n"
                "\n"
                "\tret = regmap_read(sc->regmap, REG_OFFSET, &regval);\n"
                "\tif (ret)\n"
                "\t\tgoto err_disable_root;\n"
                "\tif (regval & HW_CONTROL_MASK) {\n"
                "\t\tdev_warn(&rdev->dev, \"Invalid enable while %s is under HW control, reg:0x%x\\n\",\n"
                "\t\t\t\tsc->rdesc.name, regval);\n"
                "\t\tret = -EBUSY;\n"
                "\t\tgoto err_disable_root;\n"
                "\t}",
            ),
            (
                "\t\t/* Enable gdsc */\n"
                "\t\tif (sc->mbox) {\n"
                "\t\t\tret = gdsc_qmp_enable(sc);\n"
                "\t\t\tif (ret < 0)\n"
                "\t\t\t\treturn ret;",
                "\t\t/* Enable gdsc */\n"
                "\t\tif (sc->mbox) {\n"
                "\t\t\tret = gdsc_qmp_enable(sc);\n"
                "\t\t\tif (ret < 0)\n"
                "\t\t\t\tgoto err_disable_root;",
            ),
            (
                "\t\t\t\t\tdev_err(&rdev->dev, \"%s final state (after additional %d us timeout): 0x%x, GDS_HW_CTRL: 0x%x\\n\",\n"
                "\t\t\t\t\t\tsc->rdesc.name, sc->gds_timeout,\n"
                "\t\t\t\t\t\tregval, hw_ctrl_regval);\n"
                "\t\t\t\t\treturn ret;\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tdev_err(&rdev->dev, \"%s enable timed out: 0x%x\\n\",\n"
                "\t\t\t\t\tsc->rdesc.name,\n"
                "\t\t\t\t\tregval);\n"
                "\t\t\t\tudelay(sc->gds_timeout);\n"
                "\n"
                "\t\t\t\tregmap_read(sc->regmap, REG_OFFSET, &regval);\n"
                "\t\t\t\tdev_err(&rdev->dev, \"%s final state: 0x%x (%d us after timeout)\\n\",\n"
                "\t\t\t\t\tsc->rdesc.name, regval,\n"
                "\t\t\t\t\tsc->gds_timeout);\n"
                "\t\t\t\treturn ret;",
                "\t\t\t\t\tdev_err(&rdev->dev, \"%s final state (after additional %d us timeout): 0x%x, GDS_HW_CTRL: 0x%x\\n\",\n"
                "\t\t\t\t\t\tsc->rdesc.name, sc->gds_timeout,\n"
                "\t\t\t\t\t\tregval, hw_ctrl_regval);\n"
                "\t\t\t\t\tgoto err_disable_root;\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tdev_err(&rdev->dev, \"%s enable timed out: 0x%x\\n\",\n"
                "\t\t\t\t\tsc->rdesc.name,\n"
                "\t\t\t\t\tregval);\n"
                "\t\t\t\tudelay(sc->gds_timeout);\n"
                "\n"
                "\t\t\t\tregmap_read(sc->regmap, REG_OFFSET, &regval);\n"
                "\t\t\t\tdev_err(&rdev->dev, \"%s final state: 0x%x (%d us after timeout)\\n\",\n"
                "\t\t\t\t\tsc->rdesc.name, regval,\n"
                "\t\t\t\t\tsc->gds_timeout);\n"
                "\t\t\t\tgoto err_disable_root;",
            ),
            (
                "\tsc->is_gdsc_enabled = true;\n"
                "\n"
                "\treturn ret;\n"
                "}",
                "\tsc->is_gdsc_enabled = true;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_disable_root:\n"
                "\tif (root_clk_enabled) {\n"
                "\t\tclk_disable_unprepare(sc->clocks[sc->root_clk_idx]);\n"
                "\t\tsc->is_root_clk_voted = false;\n"
                "\t}\n"
                "\treturn ret;\n"
                "}",
            ),
            (
                "static struct regmap_config gdsc_regmap_config = {\n"
                "\t.reg_bits   = 32,\n"
                "\t.reg_stride = 4,\n"
                "\t.val_bits   = 32,\n"
                "\t.max_register = 0x8,\n"
                "\t.fast_io    = true,\n"
                "};\n"
                "\n"
                "void gdsc_debug_print_regs(struct regulator *regulator)\n"
                "{\n"
                "\tstruct regulator_dev *rdev = regulator->rdev;\n"
                "\tstruct gdsc *sc = rdev_get_drvdata(rdev);\n"
                "\tstruct regulator *reg;\n"
                "\tconst char *supply_name;\n"
                "\tuint32_t regvals[3] = {0};\n"
                "\tint ret;\n"
                "\n"
                "\tif (!sc) {",
                "static const struct regmap_config gdsc_regmap_config = {\n"
                "\t.reg_bits   = 32,\n"
                "\t.reg_stride = 4,\n"
                "\t.val_bits   = 32,\n"
                "\t.max_register = 0x8,\n"
                "\t.fast_io    = true,\n"
                "};\n"
                "\n"
                "static const struct regmap_config gdsc_no_cfg_regmap_config = {\n"
                "\t.reg_bits   = 32,\n"
                "\t.reg_stride = 4,\n"
                "\t.val_bits   = 32,\n"
                "\t.max_register = 0,\n"
                "\t.fast_io    = true,\n"
                "};\n"
                "\n"
                "void gdsc_debug_print_regs(struct regulator *regulator)\n"
                "{\n"
                "\tstruct regulator_dev *rdev;\n"
                "\tstruct gdsc *sc;\n"
                "\tstruct regulator *reg;\n"
                "\tconst char *supply_name;\n"
                "\tuint32_t regvals[3] = {0};\n"
                "\tint ret;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(regulator) || !regulator->rdev)\n"
                "\t\treturn;\n"
                "\n"
                "\trdev = regulator->rdev;\n"
                "\tsc = rdev_get_drvdata(rdev);\n"
                "\tif (!sc) {",
            ),
            (
                "\tret = regmap_bulk_read(sc->regmap, REG_OFFSET, regvals,\n"
                "\t\t\tgdsc_regmap_config.max_register ? 3 : 1);",
                "\tret = regmap_bulk_read(sc->regmap, REG_OFFSET, regvals,\n"
                "\t\t\tregmap_get_max_register(sc->regmap) >= 0x8 ? 3 : 1);",
            ),
            (
                "\t\tif (ret || sc->collapse_vote.vote_bit > 31) {\n"
                "\t\t\tdev_err(dev, \"qcom,collapse-vote vote_bit error\\n\");\n"
                "\t\t\treturn ret;\n"
                "\t\t}",
                "\t\tif (ret || sc->collapse_vote.vote_bit > 31) {\n"
                "\t\t\tdev_err(dev, \"qcom,collapse-vote vote_bit error\\n\");\n"
                "\t\t\treturn ret ? ret : -EINVAL;\n"
                "\t\t}",
            ),
            (
                "\tif (of_property_read_bool(dev->of_node, \"qcom,no-config-gdscr\"))\n"
                "\t\tgdsc_regmap_config.max_register = 0;\n"
                "\n"
                "\tsc->regmap = devm_regmap_init_mmio(dev, sc->gdscr, &gdsc_regmap_config);",
                "\tsc->regmap = devm_regmap_init_mmio(dev, sc->gdscr,\n"
                "\t\t\tof_property_read_bool(dev->of_node,\n"
                "\t\t\t\t\t      \"qcom,no-config-gdscr\") ?\n"
                "\t\t\t&gdsc_no_cfg_regmap_config : &gdsc_regmap_config);",
            ),
            (
                "\t\tconst char *clock_name;\n"
                "\n"
                "\t\tof_property_read_string_index(dev->of_node, \"clock-names\", i,\n"
                "\t\t\t\t\t      &clock_name);",
                "\t\tconst char *clock_name = NULL;\n"
                "\n"
                "\t\tret = of_property_read_string_index(dev->of_node,\n"
                "\t\t\t\t\t\t    \"clock-names\", i,\n"
                "\t\t\t\t\t\t    &clock_name);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;",
            ),
            (
                "\t\t\tconst char *reset_name;\n"
                "\n"
                "\t\t\tof_property_read_string_index(pdev->dev.of_node,\n"
                "\t\t\t\t\t\t\"reset-names\", i, &reset_name);",
                "\t\t\tconst char *reset_name = NULL;\n"
                "\n"
                "\t\t\tret = of_property_read_string_index(pdev->dev.of_node,\n"
                "\t\t\t\t\t\t\t    \"reset-names\", i,\n"
                "\t\t\t\t\t\t\t    &reset_name);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\treturn ret;",
            ),
            (
                "\tregmap_read(sc->regmap, REG_OFFSET, &regval);\n"
                "\tregval &= ~(HW_CONTROL_MASK | SW_OVERRIDE_MASK);",
                "\tret = regmap_read(sc->regmap, REG_OFFSET, &regval);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tregval &= ~(HW_CONTROL_MASK | SW_OVERRIDE_MASK);",
            ),
            (
                "\t\tclk_dis_wait_val = clk_dis_wait_val << CLK_DIS_WAIT_SHIFT;\n"
                "\n"
                "\t\t/* Configure wait time between states. */\n"
                "\t\tregval &= ~(CLK_DIS_WAIT_MASK);\n"
                "\t\tregval |= clk_dis_wait_val;",
                "\t\tclk_dis_wait_val = (clk_dis_wait_val << CLK_DIS_WAIT_SHIFT) &\n"
                "\t\t\t\t   CLK_DIS_WAIT_MASK;\n"
                "\n"
                "\t\t/* Configure wait time between states. */\n"
                "\t\tregval &= ~(CLK_DIS_WAIT_MASK);\n"
                "\t\tregval |= clk_dis_wait_val;",
            ),
        ],
    )

    # =========================================================================
    # 17. drivers/clk/qcom/gdsc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/gdsc.c",
        "/* COS17_R12_W3_GDSC_FIX */",
        "gdsc.c gdsc_poll_status negative error handling & rcdev->ops NULL guards",
        [
            (
                "\tktime_t start;\n"
                "\n"
                "\tstart = ktime_get();\n"
                "\tdo {\n"
                "\t\tif (gdsc_check_status(sc, status))\n"
                "\t\t\treturn 0;\n"
                "\t} while (ktime_us_delta(ktime_get(), start) < TIMEOUT_US);\n"
                "\n"
                "\tif (gdsc_check_status(sc, status))\n"
                "\t\treturn 0;",
                "\tktime_t start; /* COS17_R12_W3_GDSC_FIX */\n"
                "\tint ret;\n"
                "\n"
                "\tstart = ktime_get();\n"
                "\tdo {\n"
                "\t\tret = gdsc_check_status(sc, status);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n"
                "\t\tif (ret > 0)\n"
                "\t\t\treturn 0;\n"
                "\t} while (ktime_us_delta(ktime_get(), start) < TIMEOUT_US);\n"
                "\n"
                "\tret = gdsc_check_status(sc, status);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\tif (ret > 0)\n"
                "\t\treturn 0;",
            ),
            (
                "\tfor (i = 0; i < sc->reset_count; i++)\n"
                "\t\tsc->rcdev->ops->deassert(sc->rcdev, sc->resets[i]);",
                "\tif (!sc->reset_count)\n"
                "\t\treturn 0;\n"
                "\tif (!sc->rcdev || !sc->rcdev->ops || !sc->rcdev->ops->deassert ||\n"
                "\t    !sc->resets)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < sc->reset_count; i++)\n"
                "\t\tsc->rcdev->ops->deassert(sc->rcdev, sc->resets[i]);",
            ),
            (
                "\tfor (i = 0; i < sc->reset_count; i++)\n"
                "\t\tsc->rcdev->ops->assert(sc->rcdev, sc->resets[i]);",
                "\tif (!sc->reset_count)\n"
                "\t\treturn 0;\n"
                "\tif (!sc->rcdev || !sc->rcdev->ops || !sc->rcdev->ops->assert ||\n"
                "\t    !sc->resets)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < sc->reset_count; i++)\n"
                "\t\tsc->rcdev->ops->assert(sc->rcdev, sc->resets[i]);",
            ),
        ],
    )

    # =========================================================================
    # 18. drivers/clk/qcom/reset.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/reset.c",
        "/* COS17_R12_W3_RESET_FIX */",
        "reset.c id bounds & reset_map NULL guards and regmap_update_bits error propagation",
        [
            (
                "\tstruct qcom_reset_controller *rst = to_qcom_reset_controller(rcdev);\n"
                "\n"
                "\trcdev->ops->assert(rcdev, id);\n"
                "\tudelay(rst->reset_map[id].udelay ?: 1); /* use 1 us as default */\n"
                "\trcdev->ops->deassert(rcdev, id);\n"
                "\treturn 0;",
                "\tint ret; /* COS17_R12_W3_RESET_FIX */\n"
                "\tstruct qcom_reset_controller *rst = to_qcom_reset_controller(rcdev);\n"
                "\n"
                "\tif (!rst->reset_map || id >= rcdev->nr_resets)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = rcdev->ops->assert(rcdev, id);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tudelay(rst->reset_map[id].udelay ?: 1); /* use 1 us as default */\n"
                "\treturn rcdev->ops->deassert(rcdev, id);",
            ),
            (
                "\tu32 mask;\n"
                "\n"
                "\trst = to_qcom_reset_controller(rcdev);\n"
                "\tmap = &rst->reset_map[id];\n"
                "\tmask = map->bitmask ? map->bitmask : BIT(map->bit);\n"
                "\n"
                "\tregmap_update_bits(rst->regmap, map->reg, mask, assert ? mask : 0);\n"
                "\n"
                "\t/* Read back the register to ensure write completion, ignore the value */\n"
                "\tregmap_read(rst->regmap, map->reg, &mask);\n"
                "\n"
                "\treturn 0;",
                "\tu32 mask;\n"
                "\tint ret;\n"
                "\n"
                "\trst = to_qcom_reset_controller(rcdev);\n"
                "\tif (!rst->reset_map || id >= rcdev->nr_resets)\n"
                "\t\treturn -EINVAL;\n"
                "\tmap = &rst->reset_map[id];\n"
                "\tmask = map->bitmask ? map->bitmask : BIT(map->bit);\n"
                "\n"
                "\tret = regmap_update_bits(rst->regmap, map->reg, mask, assert ? mask : 0);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\t/* Read back the register to ensure write completion, ignore the value */\n"
                "\tregmap_read(rst->regmap, map->reg, &mask);\n"
                "\n"
                "\treturn 0;",
            ),
        ],
    )

    # =========================================================================
    # 19. drivers/clk/qcom/vdd-class.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/vdd-class.c",
        "/* COS17_R12_W3_VDD_CLASS_FIX */",
        "vdd-class.c negative level OOB guards, TOCTOU mutex fix in unvote & NULL/num_levels checks",
        [
            (
                "\tint new_base;\n"
                "\n"
                "\t/* aggregate votes */",
                "\tint new_base; /* COS17_R12_W3_VDD_CLASS_FIX */\n"
                "\n"
                "\tif (vdd_class->num_levels <= 0 || !uv || !r ||\n"
                "\t    !vdd_class->level_votes || cur_lvl < 0 ||\n"
                "\t    cur_lvl > vdd_class->num_levels)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* aggregate votes */",
            ),
            (
                "enable_disable_fail:\n"
                "\tregulator_set_voltage(r[i], uv[cur_base + i], INT_MAX);\n"
                "\n"
                "set_voltage_fail:\n"
                "\tfor (i--; i >= 0; i--) {\n"
                "\t\tregulator_set_voltage(r[i], uv[cur_base + i], INT_MAX);",
                "enable_disable_fail:\n"
                "\tregulator_set_voltage(r[i],\n"
                "\t\t\t      cur_lvl < vdd_class->num_levels ? uv[cur_base + i] : 0,\n"
                "\t\t\t      INT_MAX);\n"
                "\n"
                "set_voltage_fail:\n"
                "\tfor (i--; i >= 0; i--) {\n"
                "\t\tregulator_set_voltage(r[i],\n"
                "\t\t\t\t      cur_lvl < vdd_class->num_levels ? uv[cur_base + i] : 0,\n"
                "\t\t\t\t      INT_MAX);",
            ),
            (
                "\tif (level >= vdd_class->num_levels)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&vdd_lock);\n"
                "\tvdd_class->level_votes[level]++;",
                "\tif (!vdd_class || !vdd_class->level_votes ||\n"
                "\t    level < 0 || level >= vdd_class->num_levels)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&vdd_lock);\n"
                "\tvdd_class->level_votes[level]++;",
            ),
            (
                "\tif (level >= vdd_class->num_levels)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (WARN(!vdd_class->level_votes[level],\n"
                "\t\t\t\"Reference counts are incorrect for %s level %d\\n\",\n"
                "\t\t\tvdd_class->class_name, level)) {\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&vdd_lock);\n"
                "\tvdd_class->level_votes[level]--;",
                "\tif (!vdd_class || !vdd_class->level_votes ||\n"
                "\t    level < 0 || level >= vdd_class->num_levels)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&vdd_lock);\n"
                "\tif (WARN(!vdd_class->level_votes[level],\n"
                "\t\t\t\"Reference counts are incorrect for %s level %d\\n\",\n"
                "\t\t\tvdd_class->class_name, level)) {\n"
                "\t\tmutex_unlock(&vdd_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tvdd_class->level_votes[level]--;",
            ),
            (
                "\tif (!vdd_data->num_rate_max)\n"
                "\t\treturn -ENODATA;",
                "\tif (!vdd_data->num_rate_max || !vdd_data->rate_max)\n"
                "\t\treturn -ENODATA;",
            ),
            (
                "\tfor (i = 0; i < desc->num_clk_regulators; i++) {\n"
                "\t\tvdd_data.vdd_class = vdd_class = desc->clk_regulators[i];\n"
                "\n"
                "\t\tret = clk_vote_vdd_level(&vdd_data,\n"
                "\t\t\t\t\t vdd_class->num_levels - 1);",
                "\tfor (i = 0; i < desc->num_clk_regulators; i++) {\n"
                "\t\tvdd_data.vdd_class = vdd_class = desc->clk_regulators[i];\n"
                "\t\tif (!vdd_class || vdd_class->num_levels <= 0)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tret = clk_vote_vdd_level(&vdd_data,\n"
                "\t\t\t\t\t vdd_class->num_levels - 1);",
            ),
            (
                "\tfor (i = 0; i < desc->num_clk_regulators; i++) {\n"
                "\t\tvdd_data.vdd_class = vdd_class = desc->clk_regulators[i];\n"
                "\n"
                "\t\tret = clk_unvote_vdd_level(&vdd_data,\n"
                "\t\t\t\t\t   vdd_class->num_levels - 1);",
                "\tfor (i = 0; i < desc->num_clk_regulators; i++) {\n"
                "\t\tvdd_data.vdd_class = vdd_class = desc->clk_regulators[i];\n"
                "\t\tif (!vdd_class || vdd_class->num_levels <= 0)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tret = clk_unvote_vdd_level(&vdd_data,\n"
                "\t\t\t\t\t   vdd_class->num_levels - 1);",
            ),
        ],
    )

    # =========================================================================
    # 20. drivers/clk/qcom/camcc-lahaina.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/camcc-lahaina.c",
        "/* COS17_R12_W3_CAMCC_LAHAINA_FIX */",
        "camcc-lahaina.c of_device_is_compatible fixup, pm_runtime_get_sync < 0 check & probe error unwind",
        [
            (
                "#include <linux/pm_runtime.h>\n",
                "#include <linux/pm_runtime.h>\n"
                "#include <linux/pm_clock.h> /* COS17_R12_W3_CAMCC_LAHAINA_FIX */\n"
                "#include <linux/interconnect.h>\n",
            ),
            (
                "static int cam_cc_lahaina_fixup(struct platform_device *pdev,\n"
                "\tstruct regmap *regmap)\n"
                "{\n"
                "\tconst char *compat = NULL;\n"
                "\tint compatlen = 0;\n"
                "\n"
                "\tcompat = of_get_property(pdev->dev.of_node, \"compatible\", &compatlen);\n"
                "\tif (!compat || (compatlen <= 0))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!strcmp(compat, \"qcom,lahaina-camcc-v2\"))\n"
                "\t\tcam_cc_lahaina_fixup_lahainav2(regmap);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "static int cam_cc_lahaina_fixup(struct platform_device *pdev,\n"
                "\tstruct regmap *regmap)\n"
                "{\n"
                "\tif (of_device_is_compatible(pdev->dev.of_node,\n"
                "\t\t\t\t    \"qcom,lahaina-camcc-v2\"))\n"
                "\t\tcam_cc_lahaina_fixup_lahainav2(regmap);\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "\tret = pm_runtime_get_sync(&pdev->dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll0, regmap, &cam_cc_pll0_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll1, regmap, &cam_cc_pll1_config);\n"
                "\tclk_zonda_5lpe_pll_configure(&cam_cc_pll2, regmap, &cam_cc_pll2_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll3, regmap, &cam_cc_pll3_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll4, regmap, &cam_cc_pll4_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll5, regmap, &cam_cc_pll5_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll6, regmap, &cam_cc_pll6_config);\n"
                "\n"
                "\tret = cam_cc_lahaina_fixup(pdev, regmap);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\t/*\n"
                "\t * Keep clocks always enabled:\n"
                "\t *\tcam_cc_gdsc_clk\n"
                "\t */\n"
                "\tregmap_update_bits(regmap, 0xc148, BIT(0), BIT(0));\n"
                "\n"
                "\tret = qcom_cc_really_probe(pdev, &cam_cc_lahaina_desc, regmap);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"Failed to register CAM CC clocks\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tpm_runtime_put_sync(&pdev->dev);\n"
                "\tdev_info(&pdev->dev, \"Registered CAM CC clocks\\n\");\n"
                "\n"
                "\treturn ret;",
                "\tret = pm_runtime_get_sync(&pdev->dev);\n"
                "\tif (ret < 0) {\n"
                "\t\tpm_runtime_put_noidle(&pdev->dev);\n"
                "\t\tgoto err_runtime_cleanup;\n"
                "\t}\n"
                "\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll0, regmap, &cam_cc_pll0_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll1, regmap, &cam_cc_pll1_config);\n"
                "\tclk_zonda_5lpe_pll_configure(&cam_cc_pll2, regmap, &cam_cc_pll2_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll3, regmap, &cam_cc_pll3_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll4, regmap, &cam_cc_pll4_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll5, regmap, &cam_cc_pll5_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&cam_cc_pll6, regmap, &cam_cc_pll6_config);\n"
                "\n"
                "\tret = cam_cc_lahaina_fixup(pdev, regmap);\n"
                "\tif (ret)\n"
                "\t\tgoto err_pm_put;\n"
                "\n"
                "\t/*\n"
                "\t * Keep clocks always enabled:\n"
                "\t *\tcam_cc_gdsc_clk\n"
                "\t */\n"
                "\tregmap_update_bits(regmap, 0xc148, BIT(0), BIT(0));\n"
                "\n"
                "\tret = qcom_cc_really_probe(pdev, &cam_cc_lahaina_desc, regmap);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"Failed to register CAM CC clocks\\n\");\n"
                "\t\tgoto err_pm_put;\n"
                "\t}\n"
                "\n"
                "\tpm_runtime_put_sync(&pdev->dev);\n"
                "\tdev_info(&pdev->dev, \"Registered CAM CC clocks\\n\");\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_pm_put:\n"
                "\tpm_runtime_put_sync(&pdev->dev);\n"
                "err_runtime_cleanup:\n"
                "\tpm_clk_destroy(&pdev->dev);\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\ticc_put(cam_cc_lahaina_desc.path);\n"
                "\tcam_cc_lahaina_desc.path = NULL;\n"
                "\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 21. drivers/clk/qcom/dispcc-lahaina.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/dispcc-lahaina.c",
        "/* COS17_R12_W3_DISPCC_LAHAINA_FIX */",
        "dispcc-lahaina.c pm_runtime_get_sync < 0 check & probe error unwind",
        [
            (
                "#include <linux/pm_runtime.h>\n",
                "#include <linux/pm_runtime.h>\n"
                "#include <linux/pm_clock.h> /* COS17_R12_W3_DISPCC_LAHAINA_FIX */\n"
                "#include <linux/interconnect.h>\n",
            ),
            (
                "\tret = pm_runtime_get_sync(&pdev->dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tclk_lucid_5lpe_pll_configure(&disp_cc_pll0, regmap,\n"
                "\t\t&disp_cc_pll0_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&disp_cc_pll1, regmap,\n"
                "\t\t&disp_cc_pll1_config);\n"
                "\n"
                "\t/* Enable clock gating for MDP clocks */\n"
                "\tregmap_update_bits(regmap, DISP_CC_MISC_CMD, 0x10, 0x10);\n"
                "\n"
                "\t/*\n"
                "\t * Keep clocks always enabled:\n"
                "\t *\tdisp_cc_xo_clk\n"
                "\t */\n"
                "\tregmap_update_bits(regmap, 0x605c, BIT(0), BIT(0));\n"
                "\n"
                "\tret = qcom_cc_really_probe(pdev, &disp_cc_lahaina_desc, regmap);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"Failed to register DISP CC clocks\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tpm_runtime_put_sync(&pdev->dev);\n"
                "\tdev_info(&pdev->dev, \"Registered DISP CC clocks\\n\");\n"
                "\n"
                "\treturn ret;",
                "\tret = pm_runtime_get_sync(&pdev->dev);\n"
                "\tif (ret < 0) {\n"
                "\t\tpm_runtime_put_noidle(&pdev->dev);\n"
                "\t\tgoto err_runtime_cleanup;\n"
                "\t}\n"
                "\n"
                "\tclk_lucid_5lpe_pll_configure(&disp_cc_pll0, regmap,\n"
                "\t\t&disp_cc_pll0_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&disp_cc_pll1, regmap,\n"
                "\t\t&disp_cc_pll1_config);\n"
                "\n"
                "\t/* Enable clock gating for MDP clocks */\n"
                "\tregmap_update_bits(regmap, DISP_CC_MISC_CMD, 0x10, 0x10);\n"
                "\n"
                "\t/*\n"
                "\t * Keep clocks always enabled:\n"
                "\t *\tdisp_cc_xo_clk\n"
                "\t */\n"
                "\tregmap_update_bits(regmap, 0x605c, BIT(0), BIT(0));\n"
                "\n"
                "\tret = qcom_cc_really_probe(pdev, &disp_cc_lahaina_desc, regmap);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"Failed to register DISP CC clocks\\n\");\n"
                "\t\tgoto err_pm_put;\n"
                "\t}\n"
                "\n"
                "\tpm_runtime_put_sync(&pdev->dev);\n"
                "\tdev_info(&pdev->dev, \"Registered DISP CC clocks\\n\");\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_pm_put:\n"
                "\tpm_runtime_put_sync(&pdev->dev);\n"
                "err_runtime_cleanup:\n"
                "\tpm_clk_destroy(&pdev->dev);\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\ticc_put(disp_cc_lahaina_desc.path);\n"
                "\tdisp_cc_lahaina_desc.path = NULL;\n"
                "\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 22. drivers/clk/qcom/videocc-lahaina.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/videocc-lahaina.c",
        "/* COS17_R12_W3_VIDEOCC_LAHAINA_FIX */",
        "videocc-lahaina.c pm_runtime_get_sync < 0 check & probe error unwind",
        [
            (
                "#include <linux/pm_runtime.h>\n",
                "#include <linux/pm_runtime.h>\n"
                "#include <linux/pm_clock.h> /* COS17_R12_W3_VIDEOCC_LAHAINA_FIX */\n"
                "#include <linux/interconnect.h>\n",
            ),
            (
                "\tret = pm_runtime_get_sync(&pdev->dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tclk_lucid_5lpe_pll_configure(&video_pll0, regmap, &video_pll0_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&video_pll1, regmap, &video_pll1_config);\n"
                "\n"
                "\t/*\n"
                "\t * Keep clocks always enabled:\n"
                "\t *\tvideo_cc_ahb_clk\n"
                "\t *\tvideo_cc_xo_clk\n"
                "\t */\n"
                "\tregmap_update_bits(regmap, 0xe58, BIT(0), BIT(0));\n"
                "\tregmap_update_bits(regmap, 0xeec, BIT(0), BIT(0));\n"
                "\n"
                "\tret = qcom_cc_really_probe(pdev, &video_cc_lahaina_desc, regmap);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"Failed to register VIDEO CC clocks\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tpm_runtime_put_sync(&pdev->dev);\n"
                "\tdev_info(&pdev->dev, \"Registered VIDEO CC clocks\\n\");\n"
                "\n"
                "\treturn ret;",
                "\tret = pm_runtime_get_sync(&pdev->dev);\n"
                "\tif (ret < 0) {\n"
                "\t\tpm_runtime_put_noidle(&pdev->dev);\n"
                "\t\tgoto err_runtime_cleanup;\n"
                "\t}\n"
                "\n"
                "\tclk_lucid_5lpe_pll_configure(&video_pll0, regmap, &video_pll0_config);\n"
                "\tclk_lucid_5lpe_pll_configure(&video_pll1, regmap, &video_pll1_config);\n"
                "\n"
                "\t/*\n"
                "\t * Keep clocks always enabled:\n"
                "\t *\tvideo_cc_ahb_clk\n"
                "\t *\tvideo_cc_xo_clk\n"
                "\t */\n"
                "\tregmap_update_bits(regmap, 0xe58, BIT(0), BIT(0));\n"
                "\tregmap_update_bits(regmap, 0xeec, BIT(0), BIT(0));\n"
                "\n"
                "\tret = qcom_cc_really_probe(pdev, &video_cc_lahaina_desc, regmap);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"Failed to register VIDEO CC clocks\\n\");\n"
                "\t\tgoto err_pm_put;\n"
                "\t}\n"
                "\n"
                "\tpm_runtime_put_sync(&pdev->dev);\n"
                "\tdev_info(&pdev->dev, \"Registered VIDEO CC clocks\\n\");\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_pm_put:\n"
                "\tpm_runtime_put_sync(&pdev->dev);\n"
                "err_runtime_cleanup:\n"
                "\tpm_clk_destroy(&pdev->dev);\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\ticc_put(video_cc_lahaina_desc.path);\n"
                "\tvideo_cc_lahaina_desc.path = NULL;\n"
                "\treturn ret;",
            ),
        ],
    )
