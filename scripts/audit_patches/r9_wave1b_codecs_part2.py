#!/usr/bin/env python3
"""Round 9 Wave 1B audit fixes: techpack/audio/asoc/codecs/ (last 20 files).

Scope (20/20 compiled .c files audited):
  Modified (16):
    - techpack/audio/asoc/codecs/wcd-clsh.c
    - techpack/audio/asoc/codecs/wcd-irq.c
    - techpack/audio/asoc/codecs/wcd-mbhc-adc.c
    - techpack/audio/asoc/codecs/wcd-mbhc-v2.c
    - techpack/audio/asoc/codecs/wcd937x/wcd937x-mbhc.c
    - techpack/audio/asoc/codecs/wcd937x/wcd937x-regmap.c
    - techpack/audio/asoc/codecs/wcd937x/wcd937x.c
    - techpack/audio/asoc/codecs/wcd937x/wcd937x_slave.c
    - techpack/audio/asoc/codecs/wcd938x/wcd938x-mbhc.c
    - techpack/audio/asoc/codecs/wcd938x/wcd938x-regmap.c
    - techpack/audio/asoc/codecs/wcd938x/wcd938x-slave.c
    - techpack/audio/asoc/codecs/wcd938x/wcd938x.c
    - techpack/audio/asoc/codecs/wcd9xxx-core-init.c
    - techpack/audio/asoc/codecs/wcdcal-hwdep.c
    - techpack/audio/asoc/codecs/wsa883x/wsa883x-regmap.c
    - techpack/audio/asoc/codecs/wsa883x/wsa883x.c
  Audited clean (4):
    - techpack/audio/asoc/codecs/wcd937x/wcd937x-tables.c
    - techpack/audio/asoc/codecs/wcd938x/wcd938x-tables.c
    - techpack/audio/asoc/codecs/wcd9xxx-soc-init.c
    - techpack/audio/asoc/codecs/wsa883x/wsa883x-tables.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    # ------------------------------------------------------------------
    # 1. techpack/audio/asoc/codecs/wcd-clsh.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd-clsh.c",
        "COS17_R9_W1B_WCD_CLSH_FIX",
        "wcd-clsh: fix state_to_str UB/OOB, refcount underflow, and NULL guards",
        [
            (
                """static const char *state_to_str(u8 state, char *buf, size_t buflen)
{
\tint i;
\tint cnt = 0;
\t/*
\t * This array of strings should match with enum wcd_clsh_state_bit.
\t */
\tstatic const char *const states[] = {
\t\t"STATE_EAR",
\t\t"STATE_HPH_L",
\t\t"STATE_HPH_R",
\t\t"STATE_AUX",
\t};

\tif (state == WCD_CLSH_STATE_IDLE) {
\t\tsnprintf(buf, buflen, "[STATE_IDLE]");
\t\tgoto done;
\t}

\tbuf[0] = '\\0';
\tfor (i = 0; i < ARRAY_SIZE(states); i++) {
\t\tif (!(state & (1 << i)))
\t\t\tcontinue;
\t\tcnt = snprintf(buf, buflen - cnt - 1, "%s%s%s", buf,
\t\t\t       buf[0] == '\\0' ? "[" : "|",
\t\t\t       states[i]);
\t}
\tif (cnt > 0)
\t\tstrlcat(buf + cnt, "]", buflen);

done:
\tif (buf[0] == '\\0')
\t\tsnprintf(buf, buflen, "[STATE_UNKNOWN]");
\treturn buf;
}""",
                """static const char *state_to_str(u8 state, char *buf, size_t buflen)
{
\tint i;
\tsize_t cnt = 0; /* COS17_R9_W1B_WCD_CLSH_FIX */
\t/*
\t * This array of strings should match with enum wcd_clsh_state_bit.
\t */
\tstatic const char *const states[] = {
\t\t"STATE_EAR",
\t\t"STATE_HPH_L",
\t\t"STATE_HPH_R",
\t\t"STATE_AUX",
\t};

\tif (!buf || !buflen)
\t\treturn "";

\tif (state == WCD_CLSH_STATE_IDLE) {
\t\tscnprintf(buf, buflen, "[STATE_IDLE]");
\t\tgoto done;
\t}

\tbuf[0] = '\\0';
\tfor (i = 0; i < ARRAY_SIZE(states); i++) {
\t\tif (!(state & (1 << i)))
\t\t\tcontinue;
\t\tcnt += scnprintf(buf + cnt, buflen - cnt, "%s%s",
\t\t\t\t cnt == 0 ? "[" : "|",
\t\t\t\t states[i]);
\t}
\tif (cnt > 0 && cnt < buflen)
\t\tscnprintf(buf + cnt, buflen - cnt, "]");

done:
\tif (buf[0] == '\\0')
\t\tscnprintf(buf, buflen, "[STATE_UNKNOWN]");
\treturn buf;
}""",
            ),
            (
                """\t/* enable/disable buck */
\tif ((enable && (++clsh_d->buck_users == 1)) ||
\t   (!enable && (--clsh_d->buck_users == 0))) {""",
                """\t/* enable/disable buck */
\tif (!enable && clsh_d->buck_users <= 0) {
\t\tdev_warn(component->dev,
\t\t\t "%s: buck_users underflow prevented (%d)\\n",
\t\t\t __func__, clsh_d->buck_users);
\t\treturn;
\t}
\tif ((enable && (++clsh_d->buck_users == 1)) ||
\t   (!enable && (--clsh_d->buck_users == 0))) {""",
            ),
            (
                """\t/* enable/disable flyback */
\tif ((enable && (++clsh_d->flyback_users == 1)) ||
\t   (!enable && (--clsh_d->flyback_users == 0))) {""",
                """\t/* enable/disable flyback */
\tif (!enable && clsh_d->flyback_users <= 0) {
\t\tdev_warn(component->dev,
\t\t\t "%s: flyback_users underflow prevented (%d)\\n",
\t\t\t __func__, clsh_d->flyback_users);
\t\treturn;
\t}
\tif ((enable && (++clsh_d->flyback_users == 1)) ||
\t   (!enable && (--clsh_d->flyback_users == 0))) {""",
            ),
            (
                """\tu8 old_state, new_state;
\tchar msg0[128], msg1[128];

\tswitch (clsh_event) {""",
                """\tu8 old_state, new_state;
\tchar msg0[128], msg1[128];

\tif (!component || !cdc_clsh_d)
\t\treturn;

\tswitch (clsh_event) {""",
            ),
            (
                """void wcd_cls_h_init(struct wcd_clsh_cdc_info *clsh)
{
\tint i;

\tclsh->state = WCD_CLSH_STATE_IDLE;""",
                """void wcd_cls_h_init(struct wcd_clsh_cdc_info *clsh)
{
\tint i;

\tif (!clsh)
\t\treturn;

\tclsh->state = WCD_CLSH_STATE_IDLE;""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 2. techpack/audio/asoc/codecs/wcd-irq.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd-irq.c",
        "COS17_R9_W1B_WCD_IRQ_FIX",
        "wcd-irq: fix IRQ bounds/NULL/virq checks and irq_domain teardown leaks",
        [
            (
                """static int wcd_map_irq(struct wcd_irq_info *irq_info, int irq)
{
\tif (!irq_info) {
\t\tpr_err("%s: Null IRQ handle\\n", __func__);
\t\treturn -EINVAL;
\t}
\treturn regmap_irq_get_virq(irq_info->irq_chip, irq);
}""",
                """static int wcd_map_irq(struct wcd_irq_info *irq_info, int irq)
{
\t/* COS17_R9_W1B_WCD_IRQ_FIX */
\tif (!irq_info || !irq_info->irq_chip ||
\t    !irq_info->wcd_regmap_irq_chip) {
\t\tpr_err("%s: Null IRQ handle\\n", __func__);
\t\treturn -EINVAL;
\t}
\tif (irq < 0 || irq >= irq_info->wcd_regmap_irq_chip->num_irqs) {
\t\tpr_err("%s: Invalid IRQ index %d\\n", __func__, irq);
\t\treturn -EINVAL;
\t}
\treturn regmap_irq_get_virq(irq_info->irq_chip, irq);
}""",
            ),
            (
                """\tirq = wcd_map_irq(irq_info, irq);
\tif (irq < 0)
\t\treturn irq;

\treturn request_threaded_irq(irq, NULL, handler,""",
                """\tirq = wcd_map_irq(irq_info, irq);
\tif (irq <= 0)
\t\treturn irq < 0 ? irq : -EINVAL;

\treturn request_threaded_irq(irq, NULL, handler,""",
            ),
            (
                """\tirq = wcd_map_irq(irq_info, irq);
\tif (irq < 0)
\t\treturn;

\tfree_irq(irq, data);""",
                """\tirq = wcd_map_irq(irq_info, irq);
\tif (irq <= 0)
\t\treturn;

\tfree_irq(irq, data);""",
            ),
            (
                """void wcd_enable_irq(struct wcd_irq_info *irq_info, int irq)
{
\tif (!irq_info)
\t\tpr_err("%s: Null IRQ handle\\n", __func__);
\telse
\t\tenable_irq(wcd_map_irq(irq_info, irq));
}
EXPORT_SYMBOL(wcd_enable_irq);

/**
 * wcd_disable_irq: Disable the given IRQ
 * @irq_info: pointer to IRQ info structure
 * @irq: irq number
 */
void wcd_disable_irq(struct wcd_irq_info *irq_info, int irq)
{
\tif (!irq_info)
\t\tpr_err("%s: Null IRQ handle\\n", __func__);
\telse
\t\tdisable_irq_nosync(wcd_map_irq(irq_info, irq));
}""",
                """void wcd_enable_irq(struct wcd_irq_info *irq_info, int irq)
{
\tint virq;

\tif (!irq_info) {
\t\tpr_err("%s: Null IRQ handle\\n", __func__);
\t\treturn;
\t}
\tvirq = wcd_map_irq(irq_info, irq);
\tif (virq <= 0)
\t\treturn;
\tenable_irq(virq);
}
EXPORT_SYMBOL(wcd_enable_irq);

/**
 * wcd_disable_irq: Disable the given IRQ
 * @irq_info: pointer to IRQ info structure
 * @irq: irq number
 */
void wcd_disable_irq(struct wcd_irq_info *irq_info, int irq)
{
\tint virq;

\tif (!irq_info) {
\t\tpr_err("%s: Null IRQ handle\\n", __func__);
\t\treturn;
\t}
\tvirq = wcd_map_irq(irq_info, irq);
\tif (virq <= 0)
\t\treturn;
\tdisable_irq_nosync(virq);
}""",
            ),
            (
                """int wcd_irq_init(struct wcd_irq_info *irq_info, struct irq_domain **virq)
{
\tint ret = 0;

\tif (!irq_info) {
\t\tpr_err("%s: Null IRQ handle\\n", __func__);
\t\treturn -EINVAL;
\t}

\twcd_irq_chip.name = irq_info->codec_name;

\t*virq = irq_domain_add_linear(NULL, 1, &wcd_domain_ops, NULL);
\tif (!(*virq)) {
\t\tpr_err("%s: Failed to add IRQ domain\\n", __func__);
\t\treturn -EINVAL;
\t}

\tret = devm_regmap_add_irq_chip(irq_info->dev, irq_info->regmap,
\t\t\t\t irq_create_mapping(*virq, 0),
\t\t\t\t IRQF_ONESHOT, 0, irq_info->wcd_regmap_irq_chip,
\t\t\t\t &irq_info->irq_chip);
\tif (ret)
\t\tpr_err("%s: Failed to add IRQs: %d\\n",
\t\t\t__func__, ret);

\treturn ret;
}
EXPORT_SYMBOL(wcd_irq_init);

/**
 * wcd_irq_exit: Uninitialize regmap IRQ and free IRQ resources
 * @irq_info: pointer to IRQ info structure
 *
 * Returns 0 on success or error on failure
 */
int wcd_irq_exit(struct wcd_irq_info *irq_info, struct irq_domain *virq)
{
\tif (!irq_info) {
\t\tpr_err("%s: Null pointer handle\\n", __func__);
\t\treturn -EINVAL;
\t}

\tdevm_regmap_del_irq_chip(irq_info->dev, irq_find_mapping(virq, 0),
\t\t\t\t irq_info->irq_chip);

\treturn 0;
}""",
                """int wcd_irq_init(struct wcd_irq_info *irq_info, struct irq_domain **virq)
{
\tint ret = 0;
\tunsigned int mapped_irq;

\tif (!irq_info || !virq) {
\t\tpr_err("%s: Null IRQ handle\\n", __func__);
\t\treturn -EINVAL;
\t}

\twcd_irq_chip.name = irq_info->codec_name;

\t*virq = irq_domain_add_linear(NULL, 1, &wcd_domain_ops, NULL);
\tif (!(*virq)) {
\t\tpr_err("%s: Failed to add IRQ domain\\n", __func__);
\t\treturn -EINVAL;
\t}

\tmapped_irq = irq_create_mapping(*virq, 0);
\tif (!mapped_irq) {
\t\tpr_err("%s: Failed to create IRQ mapping\\n", __func__);
\t\tirq_domain_remove(*virq);
\t\t*virq = NULL;
\t\treturn -EINVAL;
\t}

\tret = devm_regmap_add_irq_chip(irq_info->dev, irq_info->regmap,
\t\t\t\t mapped_irq,
\t\t\t\t IRQF_ONESHOT, 0, irq_info->wcd_regmap_irq_chip,
\t\t\t\t &irq_info->irq_chip);
\tif (ret) {
\t\tpr_err("%s: Failed to add IRQs: %d\\n",
\t\t\t__func__, ret);
\t\tirq_dispose_mapping(mapped_irq);
\t\tirq_domain_remove(*virq);
\t\t*virq = NULL;
\t}

\treturn ret;
}
EXPORT_SYMBOL(wcd_irq_init);

/**
 * wcd_irq_exit: Uninitialize regmap IRQ and free IRQ resources
 * @irq_info: pointer to IRQ info structure
 *
 * Returns 0 on success or error on failure
 */
int wcd_irq_exit(struct wcd_irq_info *irq_info, struct irq_domain *virq)
{
\tunsigned int mapped_irq;

\tif (!irq_info || !virq) {
\t\tpr_err("%s: Null pointer handle\\n", __func__);
\t\treturn -EINVAL;
\t}

\tmapped_irq = irq_find_mapping(virq, 0);
\tif (mapped_irq && irq_info->irq_chip) {
\t\tdevm_regmap_del_irq_chip(irq_info->dev, mapped_irq,
\t\t\t\t\t irq_info->irq_chip);
\t\tirq_info->irq_chip = NULL;
\t}
\tif (mapped_irq)
\t\tirq_dispose_mapping(mapped_irq);
\tirq_domain_remove(virq);

\treturn 0;
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 3. techpack/audio/asoc/codecs/wcd-mbhc-adc.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd-mbhc-adc.c",
        "COS17_R9_W1B_WCD_MBHC_ADC_FIX",
        "wcd-mbhc-adc: fix retry off-by-one, vref OOB, div-by-zero, negative ADC handling, and NULL callbacks",
        [
            (
                """\t/* Restore ADC Enable */
\tWCD_MBHC_REG_UPDATE_BITS(WCD_MBHC_ADC_EN, adc_en);

\tif (retry <= 0) {
\t\tpr_err("%s: adc complete: %d, adc timeout: %d\\n",""",
                """\t/* Restore ADC Enable */
\tWCD_MBHC_REG_UPDATE_BITS(WCD_MBHC_ADC_EN, adc_en);

\tif (retry < 0) { /* COS17_R9_W1B_WCD_MBHC_ADC_FIX */
\t\tpr_err("%s: adc complete: %d, adc timeout: %d\\n",""",
            ),
            (
                """\tWCD_MBHC_REG_READ(WCD_MBHC_HS_VREF, vref);

\tdo {
\t\tif (wcd_swch_level_remove(mbhc)) {
\t\t\tpr_debug("%s: Switch level is low\\n", __func__);
\t\t\tgoto done;
\t\t}
\t\tpr_debug("%s: Retry attempt %lu\\n", __func__, retry + 1);
\t\tret = wcd_measure_adc_once(mbhc, MUX_CTL_IN3P);
\t\t/* TODO - check the logic */
\t\tif (ret && (ret < vref_mv[vref]))""",
                """\tWCD_MBHC_REG_READ(WCD_MBHC_HS_VREF, vref);
\tif (vref >= ARRAY_SIZE(vref_mv)) {
\t\tpr_err("%s: invalid vref index %u\\n", __func__, vref);
\t\tgoto done;
\t}

\tdo {
\t\tif (wcd_swch_level_remove(mbhc)) {
\t\t\tpr_debug("%s: Switch level is low\\n", __func__);
\t\t\tgoto done;
\t\t}
\t\tpr_debug("%s: Retry attempt %lu\\n", __func__, retry + 1);
\t\tret = wcd_measure_adc_once(mbhc, MUX_CTL_IN3P);
\t\t/* TODO - check the logic */
\t\tif (ret > 0 && (ret < vref_mv[vref]))""",
            ),
            (
                """\tpr_debug("%s: leave, plug type: %d\\n", __func__,  plug_type);

\treturn (plug_type == MBHC_PLUG_TYPE_GND_MIC_SWAP) ? true : false;
}""",
                """\tpr_debug("%s: leave, plug type: %d\\n", __func__,  plug_type);

\tif (ret < 0)
\t\treturn ret;

\treturn (plug_type == MBHC_PLUG_TYPE_GND_MIC_SWAP) ? true : false;
}""",
            ),
            (
                """static int wcd_mbhc_adc_get_spl_hs_thres(struct wcd_mbhc *mbhc)
{
\tint hs_threshold, micbias_mv;

\tmicbias_mv = wcd_mbhc_get_micbias(mbhc);
\tif (mbhc->hs_thr && mbhc->micb_mv != WCD_MBHC_ADC_MICBIAS_MV) {
\t\tif (mbhc->micb_mv == micbias_mv)
\t\t\ths_threshold = mbhc->hs_thr;
\t\telse
\t\t\ths_threshold = (mbhc->hs_thr *
\t\t\t\tmicbias_mv) / mbhc->micb_mv;
\t} else {
\t\ths_threshold = ((WCD_MBHC_ADC_HS_THRESHOLD_MV *
\t\t\tmicbias_mv) / WCD_MBHC_ADC_MICBIAS_MV);
\t}
\treturn hs_threshold;
}

static int wcd_mbhc_adc_get_hs_thres(struct wcd_mbhc *mbhc)
{
\tint hs_threshold, micbias_mv;

\tmicbias_mv = wcd_mbhc_get_micbias(mbhc);
\tif (mbhc->hs_thr) {
\t\tif (mbhc->micb_mv == micbias_mv)
\t\t\ths_threshold = mbhc->hs_thr;
\t\telse
\t\t\ths_threshold = (mbhc->hs_thr *
\t\t\t\tmicbias_mv) / mbhc->micb_mv;
\t} else {
\t\ths_threshold = ((WCD_MBHC_ADC_HS_THRESHOLD_MV *
\t\t\tmicbias_mv) / WCD_MBHC_ADC_MICBIAS_MV);
\t}
\treturn hs_threshold;
}

static int wcd_mbhc_adc_get_hph_thres(struct wcd_mbhc *mbhc)
{
\tint hph_threshold, micbias_mv;

\tmicbias_mv = wcd_mbhc_get_micbias(mbhc);
\tif (mbhc->hph_thr) {
\t\tif (mbhc->micb_mv == micbias_mv)
\t\t\thph_threshold = mbhc->hph_thr;
\t\telse
\t\t\thph_threshold = (mbhc->hph_thr *
\t\t\t\tmicbias_mv) / mbhc->micb_mv;
\t} else {
\t\thph_threshold = ((WCD_MBHC_ADC_HPH_THRESHOLD_MV *
\t\t\tmicbias_mv) / WCD_MBHC_ADC_MICBIAS_MV);
\t}
\treturn hph_threshold;
}""",
                """static int wcd_mbhc_adc_get_spl_hs_thres(struct wcd_mbhc *mbhc)
{
\tint hs_threshold, micbias_mv;

\tmicbias_mv = wcd_mbhc_get_micbias(mbhc);
\tif (mbhc->hs_thr && mbhc->micb_mv &&
\t    mbhc->micb_mv != WCD_MBHC_ADC_MICBIAS_MV) {
\t\tif (mbhc->micb_mv == micbias_mv)
\t\t\ths_threshold = mbhc->hs_thr;
\t\telse
\t\t\ths_threshold = (mbhc->hs_thr *
\t\t\t\tmicbias_mv) / mbhc->micb_mv;
\t} else {
\t\ths_threshold = ((WCD_MBHC_ADC_HS_THRESHOLD_MV *
\t\t\tmicbias_mv) / WCD_MBHC_ADC_MICBIAS_MV);
\t}
\treturn hs_threshold;
}

static int wcd_mbhc_adc_get_hs_thres(struct wcd_mbhc *mbhc)
{
\tint hs_threshold, micbias_mv;

\tmicbias_mv = wcd_mbhc_get_micbias(mbhc);
\tif (mbhc->hs_thr && mbhc->micb_mv) {
\t\tif (mbhc->micb_mv == micbias_mv)
\t\t\ths_threshold = mbhc->hs_thr;
\t\telse
\t\t\ths_threshold = (mbhc->hs_thr *
\t\t\t\tmicbias_mv) / mbhc->micb_mv;
\t} else {
\t\ths_threshold = ((WCD_MBHC_ADC_HS_THRESHOLD_MV *
\t\t\tmicbias_mv) / WCD_MBHC_ADC_MICBIAS_MV);
\t}
\treturn hs_threshold;
}

static int wcd_mbhc_adc_get_hph_thres(struct wcd_mbhc *mbhc)
{
\tint hph_threshold, micbias_mv;

\tmicbias_mv = wcd_mbhc_get_micbias(mbhc);
\tif (mbhc->hph_thr && mbhc->micb_mv) {
\t\tif (mbhc->micb_mv == micbias_mv)
\t\t\thph_threshold = mbhc->hph_thr;
\t\telse
\t\t\thph_threshold = (mbhc->hph_thr *
\t\t\t\tmicbias_mv) / mbhc->micb_mv;
\t} else {
\t\thph_threshold = ((WCD_MBHC_ADC_HPH_THRESHOLD_MV *
\t\t\tmicbias_mv) / WCD_MBHC_ADC_MICBIAS_MV);
\t}
\treturn hph_threshold;
}""",
            ),
            (
                """\t\toutput_mv = wcd_measure_adc_once(mbhc, MUX_CTL_IN2P);
\t\tif (output_mv <= adc_threshold) {
\t\t\tif (mbhc->force_linein != true) {""",
                """\t\toutput_mv = wcd_measure_adc_once(mbhc, MUX_CTL_IN2P);
\t\tif (output_mv >= 0 && output_mv <= adc_threshold) {
\t\t\tif (mbhc->force_linein != true) {""",
            ),
            (
                """static void wcd_mbhc_adc_update_fsm_source(struct wcd_mbhc *mbhc,
\t\t\t\t       enum wcd_mbhc_plug_type plug_type)
{
\tbool micbias2;

\tmicbias2 = mbhc->mbhc_cb->micbias_enable_status(mbhc,
\t\t\t\t\t\t\tMIC_BIAS_2);""",
                """static void wcd_mbhc_adc_update_fsm_source(struct wcd_mbhc *mbhc,
\t\t\t\t       enum wcd_mbhc_plug_type plug_type)
{
\tbool micbias2 = false;

\tif (mbhc->mbhc_cb->micbias_enable_status)
\t\tmicbias2 = mbhc->mbhc_cb->micbias_enable_status(mbhc,
\t\t\t\t\t\t\t\tMIC_BIAS_2);""",
            ),
            (
                """static void wcd_micbias_disable(struct wcd_mbhc *mbhc)
{
\tif (mbhc->micbias_enable) {
\t\tmbhc->mbhc_cb->mbhc_micb_ctrl_thr_mic(
\t\t\tmbhc->component, MIC_BIAS_2, false);
\t\tif (mbhc->mbhc_cb->set_micbias_value)
\t\t\tmbhc->mbhc_cb->set_micbias_value(
\t\t\t\t\tmbhc->component);
\t\tmbhc->micbias_enable = false;
\t}
}

static int wcd_mbhc_get_plug_from_adc(struct wcd_mbhc *mbhc, int adc_result)

{
\tenum wcd_mbhc_plug_type plug_type = MBHC_PLUG_TYPE_INVALID;
\tu32 hph_thr = 0, hs_thr = 0;

\ths_thr = wcd_mbhc_adc_get_hs_thres(mbhc);
\thph_thr = wcd_mbhc_adc_get_hph_thres(mbhc);

\tif (adc_result < hph_thr)""",
                """static void wcd_micbias_disable(struct wcd_mbhc *mbhc)
{
\tif (mbhc->micbias_enable) {
\t\tif (mbhc->mbhc_cb->mbhc_micb_ctrl_thr_mic)
\t\t\tmbhc->mbhc_cb->mbhc_micb_ctrl_thr_mic(
\t\t\t\tmbhc->component, MIC_BIAS_2, false);
\t\tif (mbhc->mbhc_cb->set_micbias_value)
\t\t\tmbhc->mbhc_cb->set_micbias_value(
\t\t\t\t\tmbhc->component);
\t\tmbhc->micbias_enable = false;
\t}
}

static int wcd_mbhc_get_plug_from_adc(struct wcd_mbhc *mbhc, int adc_result)

{
\tenum wcd_mbhc_plug_type plug_type = MBHC_PLUG_TYPE_INVALID;
\tint hph_thr = 0, hs_thr = 0;

\tif (adc_result < 0)
\t\treturn MBHC_PLUG_TYPE_INVALID;

\ths_thr = wcd_mbhc_adc_get_hs_thres(mbhc);
\thph_thr = wcd_mbhc_adc_get_hph_thres(mbhc);

\tif (adc_result < hph_thr)""",
            ),
            (
                """\t\toutput_mv = wcd_measure_adc_once(mbhc, MUX_CTL_IN2P);

\t\t/*
\t\t * instead of hogging system by contineous polling, wait for
\t\t * sometime and re-check stop request again.
\t\t */
\t\tplug_type = wcd_mbhc_get_plug_from_adc(mbhc, output_mv);

\t\tif ((output_mv > hs_threshold) &&
\t\t    (spl_hs_count < WCD_MBHC_SPL_HS_CNT)) {
\t\t\tspl_hs = wcd_mbhc_adc_check_for_spl_headset(mbhc,
\t\t\t\t\t\t\t\t&spl_hs_count);
\t\t\toutput_mv = wcd_measure_adc_once(mbhc, MUX_CTL_IN2P);

\t\t\tif (spl_hs_count == WCD_MBHC_SPL_HS_CNT) {
\t\t\t\ths_threshold = (hs_threshold *
\t\t\t\t     wcd_mbhc_get_micbias(mbhc)) / micbias_mv;
\t\t\t\tspl_hs = true;
\t\t\t\tmbhc->micbias_enable = true;
\t\t\t}
\t\t}""",
                """\t\toutput_mv = wcd_measure_adc_once(mbhc, MUX_CTL_IN2P);
\t\tif (output_mv < 0)
\t\t\tcontinue;

\t\t/*
\t\t * instead of hogging system by contineous polling, wait for
\t\t * sometime and re-check stop request again.
\t\t */
\t\tplug_type = wcd_mbhc_get_plug_from_adc(mbhc, output_mv);

\t\tif ((output_mv > hs_threshold) &&
\t\t    (spl_hs_count < WCD_MBHC_SPL_HS_CNT)) {
\t\t\tspl_hs = wcd_mbhc_adc_check_for_spl_headset(mbhc,
\t\t\t\t\t\t\t\t&spl_hs_count);
\t\t\toutput_mv = wcd_measure_adc_once(mbhc, MUX_CTL_IN2P);
\t\t\tif (output_mv < 0)
\t\t\t\tcontinue;

\t\t\tif (spl_hs_count == WCD_MBHC_SPL_HS_CNT) {
\t\t\t\tif (micbias_mv > 0)
\t\t\t\t\ths_threshold = (hs_threshold *
\t\t\t\t\t     wcd_mbhc_get_micbias(mbhc)) /
\t\t\t\t\t     micbias_mv;
\t\t\t\tspl_hs = true;
\t\t\t\tmbhc->micbias_enable = true;
\t\t\t}
\t\t}""",
            ),
            (
                """\t\tpr_debug("%s: Check for fake removal: output_mv %d\\n",
\t\t\t __func__, output_mv);
\t\tif ((output_mv <= adc_threshold) &&
\t\t    retry > FAKE_REM_RETRY_ATTEMPTS) {""",
                """\t\tpr_debug("%s: Check for fake removal: output_mv %d\\n",
\t\t\t __func__, output_mv);
\t\tif (output_mv >= 0 && (output_mv <= adc_threshold) &&
\t\t    retry > FAKE_REM_RETRY_ATTEMPTS) {""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 4. techpack/audio/asoc/codecs/wcd-mbhc-v2.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd-mbhc-v2.c",
        "COS17_R9_W1B_WCD_MBHC_V2_FIX",
        "wcd-mbhc-v2: fix OCP reset bug, NULL/underflow/error-code bugs, firmware dwork UAF, and fsa_np refcount leak",
        [
            (
                """\t\tif (mbhc->intr_ids->hph_left_ocp)
\t\t\tmbhc->hphlocp_cnt = 0;
\t\telse
\t\t\tmbhc->hphrocp_cnt = 0;""",
                """\t\tif (irq == mbhc->intr_ids->hph_left_ocp) /* COS17_R9_W1B_WCD_MBHC_V2_FIX */
\t\t\tmbhc->hphlocp_cnt = 0;
\t\telse
\t\t\tmbhc->hphrocp_cnt = 0;""",
            ),
            (
                """static void wcd_program_hs_vref(struct wcd_mbhc *mbhc)
{
\tstruct wcd_mbhc_plug_type_cfg *plug_type_cfg;
\tstruct snd_soc_component *component = mbhc->component;
\tu32 reg_val;

\tplug_type_cfg = WCD_MBHC_CAL_PLUG_TYPE_PTR(
\t\t\t\tmbhc->mbhc_cfg->calibration);
\treg_val = ((plug_type_cfg->v_hs_max - HS_VREF_MIN_VAL) / 100);""",
                """static void wcd_program_hs_vref(struct wcd_mbhc *mbhc)
{
\tstruct wcd_mbhc_plug_type_cfg *plug_type_cfg;
\tstruct snd_soc_component *component = mbhc->component;
\tu32 reg_val;

\tif (!mbhc->mbhc_cfg || !mbhc->mbhc_cfg->calibration) {
\t\tdev_err(component->dev, "%s: calibration data is NULL\\n",
\t\t\t__func__);
\t\treturn;
\t}
\tplug_type_cfg = WCD_MBHC_CAL_PLUG_TYPE_PTR(
\t\t\t\tmbhc->mbhc_cfg->calibration);
\tif (plug_type_cfg->v_hs_max < HS_VREF_MIN_VAL) {
\t\tdev_err(component->dev, "%s: invalid v_hs_max %d\\n",
\t\t\t__func__, plug_type_cfg->v_hs_max);
\t\treturn;
\t}
\treg_val = ((plug_type_cfg->v_hs_max - HS_VREF_MIN_VAL) / 100);""",
            ),
            (
                """static int wcd_event_notify(struct notifier_block *self, unsigned long val,
\t\t\t    void *data)
{
\tstruct wcd_mbhc *mbhc = (struct wcd_mbhc *)data;
\tenum wcd_notify_event event = (enum wcd_notify_event)val;
\tstruct snd_soc_component *component = mbhc->component;
\tbool micbias2 = false;
\tbool micbias1 = false;
\tu8 fsm_en = 0;

\tpr_debug("%s: event %s (%d)\\n", __func__,""",
                """static int wcd_event_notify(struct notifier_block *self, unsigned long val,
\t\t\t    void *data)
{
\tstruct wcd_mbhc *mbhc = (struct wcd_mbhc *)data;
\tenum wcd_notify_event event = (enum wcd_notify_event)val;
\tstruct snd_soc_component *component;
\tbool micbias2 = false;
\tbool micbias1 = false;
\tu8 fsm_en = 0;

\tif (!mbhc || !mbhc->component)
\t\treturn -EINVAL;

\tcomponent = mbhc->component;

\tpr_debug("%s: event %s (%d)\\n", __func__,""",
            ),
            (
                """int wcd_mbhc_get_impedance(struct wcd_mbhc *mbhc, uint32_t *zl,
\t\t\tuint32_t *zr)
{
\tint detection_type = -EINVAL;

\tWCD_MBHC_REG_READ(WCD_MBHC_MECH_DETECTION_TYPE, detection_type);""",
                """int wcd_mbhc_get_impedance(struct wcd_mbhc *mbhc, uint32_t *zl,
\t\t\tuint32_t *zr)
{
\tint detection_type = -EINVAL;

\tif (!mbhc || !zl || !zr)
\t\treturn -EINVAL;

\tWCD_MBHC_REG_READ(WCD_MBHC_MECH_DETECTION_TYPE, detection_type);""",
            ),
            (
                """\t/* cancel correct work function */
\tif (mbhc->mbhc_fn->wcd_cancel_hs_detect_plug)
\t\tmbhc->mbhc_fn->wcd_cancel_hs_detect_plug(mbhc,
\t\t\t\t\t\t&mbhc->correct_plug_swch);""",
                """\t/* cancel correct work function */
\tif (mbhc->mbhc_fn && mbhc->mbhc_fn->wcd_cancel_hs_detect_plug)
\t\tmbhc->mbhc_fn->wcd_cancel_hs_detect_plug(mbhc,
\t\t\t\t\t\t&mbhc->correct_plug_swch);""",
            ),
            (
                """\t} else if (plug_type == MBHC_PLUG_TYPE_HEADSET) {
\t\tif (mbhc->mbhc_cfg->enable_anc_mic_detect &&
\t\t    mbhc->mbhc_fn->wcd_mbhc_detect_anc_plug_type)""",
                """\t} else if (plug_type == MBHC_PLUG_TYPE_HEADSET) {
\t\tif (mbhc->mbhc_cfg->enable_anc_mic_detect &&
\t\t    mbhc->mbhc_fn &&
\t\t    mbhc->mbhc_fn->wcd_mbhc_detect_anc_plug_type)""",
            ),
            (
                """\tpr_debug("%s: mbhc->current_plug: %d detection_type: %d\\n", __func__,
\t\t\tmbhc->current_plug, detection_type);
\tif (mbhc->mbhc_fn->wcd_cancel_hs_detect_plug)
\t\tmbhc->mbhc_fn->wcd_cancel_hs_detect_plug(mbhc,
\t\t\t\t\t\t&mbhc->correct_plug_swch);""",
                """\tpr_debug("%s: mbhc->current_plug: %d detection_type: %d\\n", __func__,
\t\t\tmbhc->current_plug, detection_type);
\tif (mbhc->mbhc_fn && mbhc->mbhc_fn->wcd_cancel_hs_detect_plug)
\t\tmbhc->mbhc_fn->wcd_cancel_hs_detect_plug(mbhc,
\t\t\t\t\t\t&mbhc->correct_plug_swch);""",
            ),
            (
                """\t\tif (mbhc->mbhc_fn)
\t\t\tmbhc->mbhc_fn->wcd_mbhc_detect_plug_type(mbhc);""",
                """\t\tif (mbhc->mbhc_fn &&
\t\t    mbhc->mbhc_fn->wcd_mbhc_detect_plug_type)
\t\t\tmbhc->mbhc_fn->wcd_mbhc_detect_plug_type(mbhc);""",
            ),
            (
                """static bool wcd_mbhc_fw_validate(const void *data, size_t size)
{
\tu32 cfg_offset;
\tstruct wcd_mbhc_btn_detect_cfg *btn_cfg;
\tstruct firmware_cal fw;

\tfw.data = (void *)data;""",
                """static bool wcd_mbhc_fw_validate(const void *data, size_t size)
{
\tu32 cfg_offset;
\tstruct wcd_mbhc_btn_detect_cfg *btn_cfg;
\tstruct firmware_cal fw;

\tif (!data)
\t\treturn false;

\tfw.data = (void *)data;""",
            ),
            (
                """static irqreturn_t wcd_mbhc_btn_press_handler(int irq, void *data)
{
\tstruct wcd_mbhc *mbhc = data;
\tint mask;
\tunsigned long msec_val;

\tpr_debug("%s: enter\\n", __func__);
\tcomplete(&mbhc->btn_press_compl);""",
                """static irqreturn_t wcd_mbhc_btn_press_handler(int irq, void *data)
{
\tstruct wcd_mbhc *mbhc = data;
\tint mask;
\tunsigned long msec_val;

\tif (!mbhc)
\t\treturn IRQ_NONE;

\tpr_debug("%s: enter\\n", __func__);
\tcomplete(&mbhc->btn_press_compl);""",
            ),
            (
                """static irqreturn_t wcd_mbhc_release_handler(int irq, void *data)
{
\tstruct wcd_mbhc *mbhc = data;
\tint ret;

\tpr_debug("%s: enter\\n", __func__);
\tWCD_MBHC_RSC_LOCK(mbhc);""",
                """static irqreturn_t wcd_mbhc_release_handler(int irq, void *data)
{
\tstruct wcd_mbhc *mbhc = data;
\tint ret;

\tif (!mbhc)
\t\treturn IRQ_NONE;

\tpr_debug("%s: enter\\n", __func__);
\tWCD_MBHC_RSC_LOCK(mbhc);""",
            ),
            (
                """\tstruct snd_soc_component *component;
\tconst struct firmware *fw;
\tstruct firmware_cal *fw_data = NULL;""",
                """\tstruct snd_soc_component *component;
\tconst struct firmware *fw = NULL;
\tstruct firmware_cal *fw_data = NULL;""",
            ),
            (
                """\tcomponent = mbhc->component;
\tcard = component->card;

\t/* update the mbhc config */""",
                """\tcomponent = mbhc->component;
\tif (!component || !component->card || !component->card->dev)
\t\treturn -EINVAL;
\tcard = component->card;

\t/* update the mbhc config */""",
            ),
            (
                """\t\tmbhc->swap_thr = GND_MIC_USBC_SWAP_THRESHOLD;
\t\tmbhc->fsa_np = of_parse_phandle(card->dev->of_node,
\t\t\t\t"fsa4480-i2c-handle", 0);""",
                """\t\tmbhc->swap_thr = GND_MIC_USBC_SWAP_THRESHOLD;
\t\tif (mbhc->fsa_np) {
\t\t\tof_node_put(mbhc->fsa_np);
\t\t\tmbhc->fsa_np = NULL;
\t\t}
\t\tmbhc->fsa_np = of_parse_phandle(card->dev->of_node,
\t\t\t\t"fsa4480-i2c-handle", 0);""",
            ),
            (
                """\tif (mbhc_cfg->enable_usbc_analog) {
\t\tmbhc->fsa_nb.notifier_call = wcd_mbhc_usbc_ana_event_handler;
\t\tmbhc->fsa_nb.priority = 0;
\t\trc = fsa4480_reg_notifier(&mbhc->fsa_nb, mbhc->fsa_np);
\t}

\treturn rc;
err:
\tdev_dbg(mbhc->component->dev, "%s: leave %d\\n", __func__, rc);
\treturn rc;
}
EXPORT_SYMBOL(wcd_mbhc_start);

void wcd_mbhc_stop(struct wcd_mbhc *mbhc)
{
\tpr_debug("%s: enter\\n", __func__);

\tif (mbhc->current_plug != MBHC_PLUG_TYPE_NONE) {
\t\tif (mbhc->mbhc_cb && mbhc->mbhc_cb->skip_imped_detect)
\t\t\tmbhc->mbhc_cb->skip_imped_detect(mbhc->component);
\t}
\tmbhc->current_plug = MBHC_PLUG_TYPE_NONE;
\tmbhc->hph_status = 0;
\tif (mbhc->mbhc_cb && mbhc->mbhc_cb->irq_control) {
\t\tmbhc->mbhc_cb->irq_control(mbhc->component,
\t\t\t\tmbhc->intr_ids->hph_left_ocp,
\t\t\t\tfalse);
\t\tmbhc->mbhc_cb->irq_control(mbhc->component,
\t\t\t\tmbhc->intr_ids->hph_right_ocp,
\t\t\t\tfalse);
\t}
\tif (mbhc->mbhc_fw || mbhc->mbhc_cal) {
\t\tcancel_delayed_work_sync(&mbhc->mbhc_firmware_dwork);
\t\tif (!mbhc->mbhc_cal)
\t\t\trelease_firmware(mbhc->mbhc_fw);
\t\tmbhc->mbhc_fw = NULL;
\t\tmbhc->mbhc_cal = NULL;
\t}

\tif (mbhc->mbhc_cfg->enable_usbc_analog)
\t\tfsa4480_unreg_notifier(&mbhc->fsa_nb, mbhc->fsa_np);

\tpr_debug("%s: leave\\n", __func__);
}""",
                """\tif (mbhc_cfg->enable_usbc_analog) {
\t\tmbhc->fsa_nb.notifier_call = wcd_mbhc_usbc_ana_event_handler;
\t\tmbhc->fsa_nb.priority = 0;
\t\trc = fsa4480_reg_notifier(&mbhc->fsa_nb, mbhc->fsa_np);
\t\tif (rc) {
\t\t\tof_node_put(mbhc->fsa_np);
\t\t\tmbhc->fsa_np = NULL;
\t\t}
\t}

\treturn rc;
err:
\tif (mbhc->fsa_np) {
\t\tof_node_put(mbhc->fsa_np);
\t\tmbhc->fsa_np = NULL;
\t}
\tdev_dbg(mbhc->component->dev, "%s: leave %d\\n", __func__, rc);
\treturn rc;
}
EXPORT_SYMBOL(wcd_mbhc_start);

void wcd_mbhc_stop(struct wcd_mbhc *mbhc)
{
\tif (!mbhc)
\t\treturn;

\tpr_debug("%s: enter\\n", __func__);

\tif (mbhc->current_plug != MBHC_PLUG_TYPE_NONE) {
\t\tif (mbhc->mbhc_cb && mbhc->mbhc_cb->skip_imped_detect)
\t\t\tmbhc->mbhc_cb->skip_imped_detect(mbhc->component);
\t}
\tmbhc->current_plug = MBHC_PLUG_TYPE_NONE;
\tmbhc->hph_status = 0;
\tif (mbhc->mbhc_cb && mbhc->mbhc_cb->irq_control && mbhc->intr_ids) {
\t\tmbhc->mbhc_cb->irq_control(mbhc->component,
\t\t\t\tmbhc->intr_ids->hph_left_ocp,
\t\t\t\tfalse);
\t\tmbhc->mbhc_cb->irq_control(mbhc->component,
\t\t\t\tmbhc->intr_ids->hph_right_ocp,
\t\t\t\tfalse);
\t}
\tcancel_delayed_work_sync(&mbhc->mbhc_firmware_dwork);
\tif (mbhc->mbhc_fw || mbhc->mbhc_cal) {
\t\tif (!mbhc->mbhc_cal) {
\t\t\tif (mbhc->mbhc_cfg && mbhc->mbhc_fw &&
\t\t\t    mbhc->mbhc_cfg->calibration ==
\t\t\t    mbhc->mbhc_fw->data)
\t\t\t\tmbhc->mbhc_cfg->calibration = NULL;
\t\t\trelease_firmware(mbhc->mbhc_fw);
\t\t}
\t\tmbhc->mbhc_fw = NULL;
\t\tmbhc->mbhc_cal = NULL;
\t}

\tif (mbhc->mbhc_cfg && mbhc->mbhc_cfg->enable_usbc_analog &&
\t    mbhc->fsa_np) {
\t\tfsa4480_unreg_notifier(&mbhc->fsa_nb, mbhc->fsa_np);
\t\tof_node_put(mbhc->fsa_np);
\t\tmbhc->fsa_np = NULL;
\t}

\tpr_debug("%s: leave\\n", __func__);
}""",
            ),
            (
                """\tu32 hph_moist_config[3];
\tstruct snd_soc_card *card = component->card;
\tconst char *hph_switch = "qcom,msm-mbhc-hphl-swh";
\tconst char *gnd_switch = "qcom,msm-mbhc-gnd-swh";
\tconst char *hs_thre = "qcom,msm-mbhc-hs-mic-max-threshold-mv";
\tconst char *hph_thre = "qcom,msm-mbhc-hs-mic-min-threshold-mv";

\tpr_debug("%s: enter\\n", __func__);""",
                """\tu32 hph_moist_config[3];
\tstruct snd_soc_card *card;
\tconst char *hph_switch = "qcom,msm-mbhc-hphl-swh";
\tconst char *gnd_switch = "qcom,msm-mbhc-gnd-swh";
\tconst char *hs_thre = "qcom,msm-mbhc-hs-mic-max-threshold-mv";
\tconst char *hph_thre = "qcom,msm-mbhc-hs-mic-min-threshold-mv";

\tif (!mbhc || !component || !component->card || !component->card->dev)
\t\treturn -EINVAL;

\tcard = component->card;
\tpr_debug("%s: enter\\n", __func__);""",
            ),
            (
                """\tif (!mbhc->mbhc_fn ||
\t    !mbhc->mbhc_fn->wcd_mbhc_hs_ins_irq ||
\t    !mbhc->mbhc_fn->wcd_mbhc_hs_rem_irq ||
\t    !mbhc->mbhc_fn->wcd_mbhc_detect_plug_type ||
\t    !mbhc->mbhc_fn->wcd_cancel_hs_detect_plug) {
\t\tpr_err("%s: mbhc function pointer is NULL\\n", __func__);
\t\tgoto err_mbhc_sw_irq;
\t}""",
                """\tif (!mbhc->mbhc_fn ||
\t    !mbhc->mbhc_fn->wcd_mbhc_hs_ins_irq ||
\t    !mbhc->mbhc_fn->wcd_mbhc_hs_rem_irq ||
\t    !mbhc->mbhc_fn->wcd_mbhc_detect_plug_type ||
\t    !mbhc->mbhc_fn->wcd_cancel_hs_detect_plug) {
\t\tpr_err("%s: mbhc function pointer is NULL\\n", __func__);
\t\tret = -EINVAL;
\t\tgoto err_mbhc_sw_irq;
\t}""",
            ),
            (
                """void wcd_mbhc_deinit(struct wcd_mbhc *mbhc)
{
\tstruct snd_soc_component *component = mbhc->component;

\tmbhc->mbhc_cb->free_irq(component, mbhc->intr_ids->mbhc_sw_intr, mbhc);
\tmbhc->mbhc_cb->free_irq(component, mbhc->intr_ids->mbhc_btn_press_intr,
\t\t\t\tmbhc);
\tmbhc->mbhc_cb->free_irq(component,
\t\t\t\tmbhc->intr_ids->mbhc_btn_release_intr,
\t\t\t\tmbhc);
\tmbhc->mbhc_cb->free_irq(component, mbhc->intr_ids->mbhc_hs_ins_intr,
\t\t\t\tmbhc);
\tmbhc->mbhc_cb->free_irq(component, mbhc->intr_ids->mbhc_hs_rem_intr,
\t\t\t\tmbhc);
\tmbhc->mbhc_cb->free_irq(component, mbhc->intr_ids->hph_left_ocp, mbhc);
\tmbhc->mbhc_cb->free_irq(component, mbhc->intr_ids->hph_right_ocp, mbhc);
\tif (mbhc->mbhc_cb && mbhc->mbhc_cb->register_notifier)
\t\tmbhc->mbhc_cb->register_notifier(mbhc, &mbhc->nblock, false);
\tif (mbhc->mbhc_fn->wcd_cancel_hs_detect_plug) {
\t\tWCD_MBHC_RSC_LOCK(mbhc);
\t\tmbhc->mbhc_fn->wcd_cancel_hs_detect_plug(mbhc,
\t\t\t\t\t&mbhc->correct_plug_swch);
\t\tWCD_MBHC_RSC_UNLOCK(mbhc);
\t}
\tmutex_destroy(&mbhc->codec_resource_lock);
}""",
                """void wcd_mbhc_deinit(struct wcd_mbhc *mbhc)
{
\tstruct snd_soc_component *component;

\tif (!mbhc)
\t\treturn;

\tcomponent = mbhc->component;
\tmbhc->deinit_in_progress = true;
\tif (mbhc->mbhc_cb && mbhc->mbhc_cb->free_irq && mbhc->intr_ids) {
\t\tmbhc->mbhc_cb->free_irq(component, mbhc->intr_ids->mbhc_sw_intr,
\t\t\t\t\tmbhc);
\t\tmbhc->mbhc_cb->free_irq(component,
\t\t\t\t\tmbhc->intr_ids->mbhc_btn_press_intr,
\t\t\t\t\tmbhc);
\t\tmbhc->mbhc_cb->free_irq(component,
\t\t\t\t\tmbhc->intr_ids->mbhc_btn_release_intr,
\t\t\t\t\tmbhc);
\t\tmbhc->mbhc_cb->free_irq(component,
\t\t\t\t\tmbhc->intr_ids->mbhc_hs_ins_intr,
\t\t\t\t\tmbhc);
\t\tmbhc->mbhc_cb->free_irq(component,
\t\t\t\t\tmbhc->intr_ids->mbhc_hs_rem_intr,
\t\t\t\t\tmbhc);
\t\tmbhc->mbhc_cb->free_irq(component,
\t\t\t\t\tmbhc->intr_ids->hph_left_ocp, mbhc);
\t\tmbhc->mbhc_cb->free_irq(component,
\t\t\t\t\tmbhc->intr_ids->hph_right_ocp, mbhc);
\t}
\tif (mbhc->mbhc_cb && mbhc->mbhc_cb->register_notifier)
\t\tmbhc->mbhc_cb->register_notifier(mbhc, &mbhc->nblock, false);
\tif (mbhc->mbhc_fn && mbhc->mbhc_fn->wcd_cancel_hs_detect_plug) {
\t\tWCD_MBHC_RSC_LOCK(mbhc);
\t\tmbhc->mbhc_fn->wcd_cancel_hs_detect_plug(mbhc,
\t\t\t\t\t&mbhc->correct_plug_swch);
\t\tWCD_MBHC_RSC_UNLOCK(mbhc);
\t}
\tif (mbhc->mbhc_cb && mbhc->mbhc_cb->lock_sleep)
\t\twcd_cancel_btn_work(mbhc);
\tcancel_delayed_work_sync(&mbhc->mbhc_firmware_dwork);
\tmutex_destroy(&mbhc->codec_resource_lock);
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 5. techpack/audio/asoc/codecs/wcd937x/wcd937x-mbhc.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd937x/wcd937x-mbhc.c",
        "COS17_R9_W1B_WCD937X_MBHC_FIX",
        "wcd937x-mbhc: fix NULL/OOB/uninit-stack bugs, surge re-enable path, and dangling mbhc UAF",
        [
            (
                """\tif (num_btn > WCD_MBHC_DEF_BUTTONS) {
\t\tdev_err(component->dev, "%s: invalid number of buttons: %d\\n",
\t\t\t__func__, num_btn);
\t\treturn;
\t}""",
                """\tif (num_btn < 0 || num_btn > WCD_MBHC_DEF_BUTTONS || !btn_high) { /* COS17_R9_W1B_WCD937X_MBHC_FIX */
\t\tdev_err(component->dev, "%s: invalid number of buttons: %d\\n",
\t\t\t__func__, num_btn);
\t\treturn;
\t}""",
            ),
            (
                """static bool wcd937x_mbhc_lock_sleep(struct wcd_mbhc *mbhc, bool lock)
{
\tstruct snd_soc_component *component = mbhc->component;
\tstruct wcd937x_priv *wcd937x = dev_get_drvdata(component->dev);

\twcd937x->wakeup((void*)wcd937x, lock);
\treturn true;
}""",
                """static bool wcd937x_mbhc_lock_sleep(struct wcd_mbhc *mbhc, bool lock)
{
\tstruct snd_soc_component *component = mbhc->component;
\tstruct wcd937x_priv *wcd937x = dev_get_drvdata(component->dev);

\tif (!wcd937x || !wcd937x->wakeup)
\t\treturn false;

\twcd937x->wakeup((void*)wcd937x, lock);
\treturn true;
}""",
            ),
            (
                """\tstruct wcd937x_pdata *pdata = dev_get_platdata(component->dev);
\tint rc, micb_mv;

\tif (micb_num != MIC_BIAS_2)
\t\treturn -EINVAL;""",
                """\tstruct wcd937x_pdata *pdata = dev_get_platdata(component->dev);
\tint rc, micb_mv;

\tif (!pdata || micb_num != MIC_BIAS_2)
\t\treturn -EINVAL;""",
            ),
            (
                """\tint i;
\tint val, val1;
\ts16 c1;""",
                """\tint i;
\tint val = 0, val1 = 0;
\ts16 c1;""",
            ),
            (
                """\td1 = d1_a[c1];
\tdenom = (x1 * d1) - (1 << (14 - noff));
\tif (denom > 0)
\t\t*zdet = (WCD937X_MBHC_ZDET_CONST * 1000) / denom;
\telse if (x1 < minCode_param[noff])""",
                """\tif (noff >= ARRAY_SIZE(minCode_param))
\t\tgoto ramp_down;
\td1 = d1_a[c1];
\tdenom = (x1 * d1) - (1 << (14 - noff));
\tif (denom > 0)
\t\t*zdet = (WCD937X_MBHC_ZDET_CONST * 1000) / denom;
\telse if (x1 < minCode_param[noff])""",
            ),
            (
                """\t/* Enable surge protection again after impedance detection */
\tregmap_update_bits(wcd937x->regmap,
\t\t\t   WCD937X_HPH_SURGE_HPHLR_SURGE_EN, 0xC0, 0xC0);
zdet_complete:
\tsnd_soc_component_write(component, WCD937X_ANA_MBHC_BTN5, reg0);""",
                """zdet_complete:
\t/* Enable surge protection again after impedance detection */
\tregmap_update_bits(wcd937x->regmap,
\t\t\t   WCD937X_HPH_SURGE_HPHLR_SURGE_EN, 0xC0, 0xC0);
\tsnd_soc_component_write(component, WCD937X_ANA_MBHC_BTN5, reg0);""",
            ),
            (
                """static int wcd937x_hph_impedance_get(struct snd_kcontrol *kcontrol,
\t\t\t\t   struct snd_ctl_elem_value *ucontrol)
{
\tuint32_t zl, zr;""",
                """static int wcd937x_hph_impedance_get(struct snd_kcontrol *kcontrol,
\t\t\t\t   struct snd_ctl_elem_value *ucontrol)
{
\tuint32_t zl = 0, zr = 0;""",
            ),
            (
                """\tif (!component) {
\t\tpr_err("%s: component is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\twcd937x_mbhc = devm_kzalloc(component->dev, sizeof(struct wcd937x_mbhc),""",
                """\tif (!mbhc || !component) {
\t\tpr_err("%s: mbhc or component is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\twcd937x_mbhc = devm_kzalloc(component->dev, sizeof(struct wcd937x_mbhc),""",
            ),
            (
                """\twcd937x_mbhc = wcd937x->mbhc;
\tif (wcd937x_mbhc) {
\t\twcd_mbhc_deinit(&wcd937x_mbhc->wcd_mbhc);
\t\tdevm_kfree(component->dev, wcd937x_mbhc);
\t}""",
                """\twcd937x_mbhc = wcd937x->mbhc;
\tif (wcd937x_mbhc) {
\t\twcd_mbhc_deinit(&wcd937x_mbhc->wcd_mbhc);
\t\tdevm_kfree(component->dev, wcd937x_mbhc);
\t\twcd937x->mbhc = NULL;
\t}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 6. techpack/audio/asoc/codecs/wcd937x/wcd937x-regmap.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd937x/wcd937x-regmap.c",
        "COS17_R9_W1B_WCD937X_REGMAP_FIX",
        "wcd937x-regmap: fix extern array size mismatch and reg_access OOB upper bound",
        [
            (
                "extern const u8 wcd937x_reg_access[WCD937X_REGISTERS_MAX_SIZE];",
                "/* COS17_R9_W1B_WCD937X_REGMAP_FIX */\n"
                "extern const u8 wcd937x_reg_access[WCD937X_REG(WCD937X_REGISTERS_MAX_SIZE)];",
            ),
            (
                """static bool wcd937x_readable_register(struct device *dev, unsigned int reg)
{
\tif(reg <= WCD937X_BASE_ADDRESS)
\t\treturn 0;
\treturn wcd937x_reg_access[WCD937X_REG(reg)] & RD_REG;
}

static bool wcd937x_writeable_register(struct device *dev, unsigned int reg)
{
\tif(reg <= WCD937X_BASE_ADDRESS)
\t\treturn 0;
\treturn wcd937x_reg_access[WCD937X_REG(reg)] & WR_REG;
}

static bool wcd937x_volatile_register(struct device *dev, unsigned int reg)
{
\tif(reg <= WCD937X_BASE_ADDRESS)
\t\treturn 0;""",
                """static bool wcd937x_readable_register(struct device *dev, unsigned int reg)
{
\tif (reg <= WCD937X_BASE_ADDRESS || reg >= WCD937X_REGISTERS_MAX_SIZE)
\t\treturn 0;
\treturn wcd937x_reg_access[WCD937X_REG(reg)] & RD_REG;
}

static bool wcd937x_writeable_register(struct device *dev, unsigned int reg)
{
\tif (reg <= WCD937X_BASE_ADDRESS || reg >= WCD937X_REGISTERS_MAX_SIZE)
\t\treturn 0;
\treturn wcd937x_reg_access[WCD937X_REG(reg)] & WR_REG;
}

static bool wcd937x_volatile_register(struct device *dev, unsigned int reg)
{
\tif (reg <= WCD937X_BASE_ADDRESS || reg >= WCD937X_REGISTERS_MAX_SIZE)
\t\treturn 0;""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 7. techpack/audio/asoc/codecs/wcd937x/wcd937x.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd937x/wcd937x.c",
        "COS17_R9_W1B_WCD937X_FIX",
        "wcd937x: fix port OOB, mbhc NULL derefs, lock race, kcontrol bounds, regmap IS_ERR, and teardown UAF/leaks",
        [
            (
                """\tfor (i = 0; i <= num_ports; i++) {
\t\tfor (j = 0; j < MAX_CH_PER_PORT; j++) {""",
                """\tif (num_ports >= MAX_PORT) /* COS17_R9_W1B_WCD937X_FIX */
\t\treturn -EINVAL;

\tfor (i = 0; i <= num_ports; i++) {
\t\tfor (j = 0; j < MAX_CH_PER_PORT; j++) {""",
            ),
            (
                """\tmap_length = map_size / (NUM_SWRS_DT_PARAMS * sizeof(u32));

\tdt_array = kzalloc(map_size, GFP_KERNEL);""",
                """\tmap_length = map_size / (NUM_SWRS_DT_PARAMS * sizeof(u32));
\tif (!map_size || !map_length) {
\t\tdev_err(dev, "%s: invalid port map size %u\\n",
\t\t\t__func__, map_size);
\t\tret = -EINVAL;
\t\tgoto err;
\t}

\tdt_array = kzalloc(map_size, GFP_KERNEL);""",
            ),
            (
                """\tfor (i = 0; i < map_length; i++) {
\t\tport_num = dt_array[NUM_SWRS_DT_PARAMS * i];
\t\tif (port_num >= MAX_PORT || ch_iter >= MAX_CH_PER_PORT) {
\t\t\tdev_err(dev, "%s: Invalid port or channel number\\n", __func__);
\t\t\tgoto err_pdata_fail;
\t\t}
\t\tslave_port_type = dt_array[NUM_SWRS_DT_PARAMS * i + 1];
\t\tch_mask = dt_array[NUM_SWRS_DT_PARAMS * i + 2];
\t\tch_rate = dt_array[NUM_SWRS_DT_PARAMS * i + 3];
\t\tmaster_port_type = dt_array[NUM_SWRS_DT_PARAMS * i + 4];

\t\tif (port_num != old_port_num)
\t\t\tch_iter = 0;""",
                """\tfor (i = 0; i < map_length; i++) {
\t\tport_num = dt_array[NUM_SWRS_DT_PARAMS * i];
\t\tif (port_num != old_port_num)
\t\t\tch_iter = 0;
\t\tif (port_num >= MAX_PORT || ch_iter >= MAX_CH_PER_PORT) {
\t\t\tdev_err(dev, "%s: Invalid port or channel number\\n", __func__);
\t\t\tret = -EINVAL;
\t\t\tgoto err_pdata_fail;
\t\t}
\t\tslave_port_type = dt_array[NUM_SWRS_DT_PARAMS * i + 1];
\t\tch_mask = dt_array[NUM_SWRS_DT_PARAMS * i + 2];
\t\tch_rate = dt_array[NUM_SWRS_DT_PARAMS * i + 3];
\t\tmaster_port_type = dt_array[NUM_SWRS_DT_PARAMS * i + 4];""",
            ),
            (
                """\t\tblocking_notifier_call_chain(&wcd937x->mbhc->notifier,
\t\t\t\t\t     WCD_EVENT_PRE_HPHR_PA_OFF,
\t\t\t\t\t     &wcd937x->mbhc->wcd_mbhc);""",
                """\t\tif (wcd937x->mbhc)
\t\t\tblocking_notifier_call_chain(&wcd937x->mbhc->notifier,
\t\t\t\t\t\t     WCD_EVENT_PRE_HPHR_PA_OFF,
\t\t\t\t\t\t     &wcd937x->mbhc->wcd_mbhc);""",
            ),
            (
                """\t\tblocking_notifier_call_chain(&wcd937x->mbhc->notifier,
\t\t\t\t\t     WCD_EVENT_POST_HPHR_PA_OFF,
\t\t\t\t\t     &wcd937x->mbhc->wcd_mbhc);""",
                """\t\tif (wcd937x->mbhc)
\t\t\tblocking_notifier_call_chain(&wcd937x->mbhc->notifier,
\t\t\t\t\t\t     WCD_EVENT_POST_HPHR_PA_OFF,
\t\t\t\t\t\t     &wcd937x->mbhc->wcd_mbhc);""",
            ),
            (
                """\t\tblocking_notifier_call_chain(&wcd937x->mbhc->notifier,
\t\t\t\t\t     WCD_EVENT_PRE_HPHL_PA_OFF,
\t\t\t\t\t     &wcd937x->mbhc->wcd_mbhc);""",
                """\t\tif (wcd937x->mbhc)
\t\t\tblocking_notifier_call_chain(&wcd937x->mbhc->notifier,
\t\t\t\t\t\t     WCD_EVENT_PRE_HPHL_PA_OFF,
\t\t\t\t\t\t     &wcd937x->mbhc->wcd_mbhc);""",
            ),
            (
                """\t\tblocking_notifier_call_chain(&wcd937x->mbhc->notifier,
\t\t\t\t\t     WCD_EVENT_POST_HPHL_PA_OFF,
\t\t\t\t\t     &wcd937x->mbhc->wcd_mbhc);""",
                """\t\tif (wcd937x->mbhc)
\t\t\tblocking_notifier_call_chain(&wcd937x->mbhc->notifier,
\t\t\t\t\t\t     WCD_EVENT_POST_HPHL_PA_OFF,
\t\t\t\t\t\t     &wcd937x->mbhc->wcd_mbhc);""",
            ),
            (
                """#ifdef CONFIG_SND_SOC_FOR_ULTRASOUND_PATH
\t\tmutex_lock(&wcd937x->ana_tx_clk_lock);
\t\twcd937x->ana_adc_count--;
\t\tmutex_unlock(&wcd937x->ana_tx_clk_lock);
\t\tdev_dbg(component->dev, "%s SND_SOC_DAPM_POST_PMD, ana_adc_count=%d\\n", __func__, wcd937x->ana_adc_count);
\t\twcd937x_tx_connect_port(component, ADC1 + (w->shift), false);
\t\tif (w->shift == 1 &&
\t\t\ttest_bit(AMIC2_BCS_ENABLE, &wcd937x->status_mask)) {
\t\t\twcd937x_tx_connect_port(component, MBHC, false);
\t\t\tclear_bit(AMIC2_BCS_ENABLE, &wcd937x->status_mask);
\t\t}
\t\tif (wcd937x->ana_adc_count <= 0) {
\t\t\twcd937x->ana_adc_count = 0;
            dev_dbg(component->dev, "%s SND_SOC_DAPM_POST_PMD, ana_adc_count=%d, POWER DOWN\\n", __func__, wcd937x->ana_adc_count);
\t\t\tsnd_soc_component_update_bits(component,
\t\t\t\t\tWCD937X_DIGITAL_CDC_ANA_CLK_CTL, 0x08, 0x00);
\t\t}
#else""",
                """#ifdef CONFIG_SND_SOC_FOR_ULTRASOUND_PATH
\t\twcd937x_tx_connect_port(component, ADC1 + (w->shift), false);
\t\tif (w->shift == 1 &&
\t\t\ttest_bit(AMIC2_BCS_ENABLE, &wcd937x->status_mask)) {
\t\t\twcd937x_tx_connect_port(component, MBHC, false);
\t\t\tclear_bit(AMIC2_BCS_ENABLE, &wcd937x->status_mask);
\t\t}
\t\tmutex_lock(&wcd937x->ana_tx_clk_lock);
\t\twcd937x->ana_adc_count--;
\t\tdev_dbg(component->dev, "%s SND_SOC_DAPM_POST_PMD, ana_adc_count=%d\\n",
\t\t\t__func__, wcd937x->ana_adc_count);
\t\tif (wcd937x->ana_adc_count <= 0) {
\t\t\twcd937x->ana_adc_count = 0;
\t\t\tdev_dbg(component->dev, "%s SND_SOC_DAPM_POST_PMD, ana_adc_count=%d, POWER DOWN\\n",
\t\t\t\t__func__, wcd937x->ana_adc_count);
\t\t\tsnd_soc_component_update_bits(component,
\t\t\t\t\tWCD937X_DIGITAL_CDC_ANA_CLK_CTL, 0x08, 0x00);
\t\t}
\t\tmutex_unlock(&wcd937x->ana_tx_clk_lock);
#else""",
            ),
            (
                """#ifdef CONFIG_SND_SOC_FOR_ULTRASOUND_PATH
\t\tmutex_lock(&wcd937x->ana_tx_clk_lock);
\t\twcd937x->ana_tx_req_count--;
\t\tmutex_unlock(&wcd937x->ana_tx_clk_lock);
\t\tdev_dbg(component->dev, "%s SND_SOC_DAPM_POST_PMD, ana_tx_req_count=%d\\n", __func__, wcd937x->ana_tx_req_count);
\t\tif (wcd937x->ana_tx_req_count <= 0) {
\t\t\tdev_dbg(component->dev, "%s SND_SOC_DAPM_POST_PMD, ana_tx_req_count=%d, POWER DOWN\\n", __func__, wcd937x->ana_tx_req_count);
\t\t\twcd937x->ana_tx_req_count = 0;
\t\t\tsnd_soc_component_update_bits(component,
\t\t\t\t\tWCD937X_ANA_TX_CH1, 0x80, 0x00);
\t\t\tsnd_soc_component_update_bits(component,
\t\t\t\t\tWCD937X_ANA_TX_CH2, 0x80, 0x00);
\t\t\tsnd_soc_component_update_bits(component,
\t\t\t\t\tWCD937X_ANA_TX_CH3, 0x80, 0x00);
\t\t\tsnd_soc_component_update_bits(component,
\t\t\t\t\tWCD937X_DIGITAL_CDC_DIG_CLK_CTL, 0x10, 0x00);
\t\t}
#else""",
                """#ifdef CONFIG_SND_SOC_FOR_ULTRASOUND_PATH
\t\tmutex_lock(&wcd937x->ana_tx_clk_lock);
\t\twcd937x->ana_tx_req_count--;
\t\tdev_dbg(component->dev, "%s SND_SOC_DAPM_POST_PMD, ana_tx_req_count=%d\\n",
\t\t\t__func__, wcd937x->ana_tx_req_count);
\t\tif (wcd937x->ana_tx_req_count <= 0) {
\t\t\tdev_dbg(component->dev, "%s SND_SOC_DAPM_POST_PMD, ana_tx_req_count=%d, POWER DOWN\\n",
\t\t\t\t__func__, wcd937x->ana_tx_req_count);
\t\t\twcd937x->ana_tx_req_count = 0;
\t\t\tsnd_soc_component_update_bits(component,
\t\t\t\t\tWCD937X_ANA_TX_CH1, 0x80, 0x00);
\t\t\tsnd_soc_component_update_bits(component,
\t\t\t\t\tWCD937X_ANA_TX_CH2, 0x80, 0x00);
\t\t\tsnd_soc_component_update_bits(component,
\t\t\t\t\tWCD937X_ANA_TX_CH3, 0x80, 0x00);
\t\t\tsnd_soc_component_update_bits(component,
\t\t\t\t\tWCD937X_DIGITAL_CDC_DIG_CLK_CTL, 0x10, 0x00);
\t\t}
\t\tmutex_unlock(&wcd937x->ana_tx_clk_lock);
#else""",
            ),
            (
                """\t\t\tif (post_on_event)
\t\t\t\tblocking_notifier_call_chain(
\t\t\t\t\t&wcd937x->mbhc->notifier, post_on_event,
\t\t\t\t\t&wcd937x->mbhc->wcd_mbhc);""",
                """\t\t\tif (post_on_event && wcd937x->mbhc)
\t\t\t\tblocking_notifier_call_chain(
\t\t\t\t\t&wcd937x->mbhc->notifier, post_on_event,
\t\t\t\t\t&wcd937x->mbhc->wcd_mbhc);""",
            ),
            (
                """\t} while (ret && --num_retry);
\tswr_dev->dev_num = devnum;
\treturn 0;
}""",
                """\t} while (ret && --num_retry);
\tif (!ret)
\t\tswr_dev->dev_num = devnum;
\treturn ret;
}""",
            ),
            (
                """\tstruct wcd937x_priv *wcd937x = dev_get_drvdata((struct device *)data);
\tstruct snd_soc_component *component = wcd937x->component;
\tstruct wcd_mbhc *mbhc;

\tswitch (event) {""",
                """\tstruct wcd937x_priv *wcd937x;
\tstruct snd_soc_component *component;
\tstruct wcd_mbhc *mbhc;

\tif (!data)
\t\treturn -EINVAL;

\twcd937x = dev_get_drvdata((struct device *)data);
\tif (!wcd937x || !wcd937x->component)
\t\treturn -EINVAL;

\tcomponent = wcd937x->component;

\tswitch (event) {""",
            ),
            (
                """\tcase BOLERO_SLV_EVT_SSR_DOWN:
\t\twcd937x->mbhc->wcd_mbhc.deinit_in_progress = true;
\t\tmbhc = &wcd937x->mbhc->wcd_mbhc;
\t\tif(mbhc->mbhc_cfg)
\t\t\twcd937x->usbc_hs_status = get_usbc_hs_status(component,
\t\t\t\t\t\t\tmbhc->mbhc_cfg);
\t\twcd937x_mbhc_ssr_down(wcd937x->mbhc, component);
\t\twcd937x_reset_low(wcd937x->dev);
\t\tbreak;
\tcase BOLERO_SLV_EVT_SSR_UP:
\t\twcd937x_reset(wcd937x->dev);
\t\t/* allow reset to take effect */
\t\tusleep_range(10000, 10010);
\t\twcd937x_get_logical_addr(wcd937x->tx_swr_dev);
\t\twcd937x_get_logical_addr(wcd937x->rx_swr_dev);
\t\twcd937x_init_reg(component);
\t\tregcache_mark_dirty(wcd937x->regmap);
\t\tregcache_sync(wcd937x->regmap);
\t\t/* Initialize MBHC module */
\t\tmbhc = &wcd937x->mbhc->wcd_mbhc;
\t\tret = wcd937x_mbhc_post_ssr_init(wcd937x->mbhc, component);
\t\tif (ret) {
\t\t\tdev_err(component->dev, "%s: mbhc initialization failed\\n",
\t\t\t\t__func__);
\t\t} else {
\t\t\tif(mbhc->mbhc_cfg)
\t\t\t\twcd937x_mbhc_hs_detect(component, mbhc->mbhc_cfg);
\t\t\tif (wcd937x->usbc_hs_status)
\t\t\t\tmdelay(500);
\t\t}
\t\twcd937x->mbhc->wcd_mbhc.deinit_in_progress = false;
\t\tbreak;""",
                """\tcase BOLERO_SLV_EVT_SSR_DOWN:
\t\tif (wcd937x->mbhc) {
\t\t\twcd937x->mbhc->wcd_mbhc.deinit_in_progress = true;
\t\t\tmbhc = &wcd937x->mbhc->wcd_mbhc;
\t\t\tif (mbhc->mbhc_cfg)
\t\t\t\twcd937x->usbc_hs_status = get_usbc_hs_status(
\t\t\t\t\t\tcomponent, mbhc->mbhc_cfg);
\t\t\twcd937x_mbhc_ssr_down(wcd937x->mbhc, component);
\t\t}
\t\twcd937x_reset_low(wcd937x->dev);
\t\tbreak;
\tcase BOLERO_SLV_EVT_SSR_UP:
\t\twcd937x_reset(wcd937x->dev);
\t\t/* allow reset to take effect */
\t\tusleep_range(10000, 10010);
\t\twcd937x_get_logical_addr(wcd937x->tx_swr_dev);
\t\twcd937x_get_logical_addr(wcd937x->rx_swr_dev);
\t\twcd937x_init_reg(component);
\t\tregcache_mark_dirty(wcd937x->regmap);
\t\tregcache_sync(wcd937x->regmap);
\t\t/* Initialize MBHC module */
\t\tif (wcd937x->mbhc) {
\t\t\tmbhc = &wcd937x->mbhc->wcd_mbhc;
\t\t\tret = wcd937x_mbhc_post_ssr_init(wcd937x->mbhc,
\t\t\t\t\t\t\t component);
\t\t\tif (ret) {
\t\t\t\tdev_err(component->dev,
\t\t\t\t\t"%s: mbhc initialization failed\\n",
\t\t\t\t\t__func__);
\t\t\t} else {
\t\t\t\tif (mbhc->mbhc_cfg)
\t\t\t\t\twcd937x_mbhc_hs_detect(component,
\t\t\t\t\t\t\t       mbhc->mbhc_cfg);
\t\t\t\tif (wcd937x->usbc_hs_status)
\t\t\t\t\tmdelay(500);
\t\t\t}
\t\t\twcd937x->mbhc->wcd_mbhc.deinit_in_progress = false;
\t\t}
\t\tbreak;""",
            ),
            (
                """\tmode_val = ucontrol->value.enumerated.item[0];

\tdev_dbg(component->dev, "%s: mode: %d\\n", __func__, mode_val);

\tif (mode_val == 0) {""",
                """\tmode_val = ucontrol->value.enumerated.item[0];
\tif (mode_val > CLS_AB_HIFI)
\t\treturn -EINVAL;

\tdev_dbg(component->dev, "%s: mode: %d\\n", __func__, mode_val);

\tif (mode_val == 0) {""",
            ),
            (
                """\tu32 pwr_level = ucontrol->value.enumerated.item[0];

\tdev_dbg(component->dev, "%s: tx ch pwr_level: %d\\n",
\t\t__func__, pwr_level);""",
                """\tu32 pwr_level = ucontrol->value.enumerated.item[0];

\tif (pwr_level > 3)
\t\treturn -EINVAL;

\tdev_dbg(component->dev, "%s: tx ch pwr_level: %d\\n",
\t\t__func__, pwr_level);""",
            ),
            (
                """\tdev_dbg(component->dev, "%s: ucontrol->value.integer.value[0]  = %ld\\n",
\t\t\t__func__, ucontrol->value.integer.value[0]);

\tear_pa_gain =  ucontrol->value.integer.value[0] << 2;""",
                """\tif (ucontrol->value.integer.value[0] < 0 ||
\t    ucontrol->value.integer.value[0] > 16)
\t\treturn -EINVAL;

\tdev_dbg(component->dev, "%s: ucontrol->value.integer.value[0]  = %ld\\n",
\t\t\t__func__, ucontrol->value.integer.value[0]);

\tear_pa_gain =  ucontrol->value.integer.value[0] << 2;""",
            ),
            (
                """\tswitch (priv->version) {
\tcase WCD937X_VERSION_1_0:
\t\tlen = snprintf(buffer, sizeof(buffer), "WCD937X_1_0\\n");
\t\tbreak;
\tdefault:
\t\tlen = snprintf(buffer, sizeof(buffer), "VER_UNDEFINED\\n");
\t}""",
                """\tswitch (priv->version) {
\tcase WCD937X_VERSION_1_0:
\t\tlen = scnprintf(buffer, sizeof(buffer), "WCD937X_1_0\\n");
\t\tbreak;
\tdefault:
\t\tlen = scnprintf(buffer, sizeof(buffer), "VER_UNDEFINED\\n");
\t}""",
            ),
            (
                """\tswitch (priv->variant) {
\tcase WCD9370_VARIANT:
\t\tlen = snprintf(buffer, sizeof(buffer), "WCD9370\\n");
\t\tbreak;
\tcase WCD9375_VARIANT:
\t\tlen = snprintf(buffer, sizeof(buffer), "WCD9375\\n");
\t\tbreak;
\tdefault:
\t\tlen = snprintf(buffer, sizeof(buffer), "VER_UNDEFINED\\n");
\t}""",
                """\tswitch (priv->variant) {
\tcase WCD9370_VARIANT:
\t\tlen = scnprintf(buffer, sizeof(buffer), "WCD9370\\n");
\t\tbreak;
\tcase WCD9375_VARIANT:
\t\tlen = scnprintf(buffer, sizeof(buffer), "WCD9375\\n");
\t\tbreak;
\tdefault:
\t\tlen = scnprintf(buffer, sizeof(buffer), "VER_UNDEFINED\\n");
\t}""",
            ),
            (
                """\tpriv = snd_soc_component_get_drvdata(component);
\tif (priv->entry) {
\t\tdev_dbg(priv->dev,
\t\t\t"%s:wcd937x module already created\\n", __func__);
\t\treturn 0;
\t}
\tcard = component->card;
\tpriv->entry = snd_info_create_module_entry(codec_root->module,
\t\t\t\t\t     "wcd937x", codec_root);
\tif (!priv->entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wcd937x entry\\n",
\t\t\t__func__);
\t\treturn -ENOMEM;
\t}
\tpriv->entry->mode = S_IFDIR | 0555;
\tif (snd_info_register(priv->entry) < 0) {
\t\tsnd_info_free_entry(priv->entry);
\t\treturn -ENOMEM;
\t}
\tversion_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "version",
\t\t\t\t\t\t   priv->entry);
\tif (!version_entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wcd937x version entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(priv->entry);
\t\treturn -ENOMEM;
\t}

\tversion_entry->private_data = priv;
\tversion_entry->size = WCD937X_VERSION_ENTRY_SIZE;
\tversion_entry->content = SNDRV_INFO_CONTENT_DATA;
\tversion_entry->c.ops = &wcd937x_info_ops;

\tif (snd_info_register(version_entry) < 0) {
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(priv->entry);
\t\treturn -ENOMEM;
\t}
\tpriv->version_entry = version_entry;

\tvariant_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "variant",
\t\t\t\t\t\t   priv->entry);
\tif (!variant_entry) {
\t\tdev_dbg(component->dev,
\t\t\t"%s: failed to create wcd937x variant entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(priv->entry);
\t\treturn -ENOMEM;
\t}

\tvariant_entry->private_data = priv;
\tvariant_entry->size = WCD937X_VARIANT_ENTRY_SIZE;
\tvariant_entry->content = SNDRV_INFO_CONTENT_DATA;
\tvariant_entry->c.ops = &wcd937x_variant_ops;

\tif (snd_info_register(variant_entry) < 0) {
\t\tsnd_info_free_entry(variant_entry);
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(priv->entry);
\t\treturn -ENOMEM;
\t}""",
                """\tpriv = snd_soc_component_get_drvdata(component);
\tif (!priv || !component->card || !component->card->snd_card)
\t\treturn -EINVAL;
\tif (priv->entry) {
\t\tdev_dbg(priv->dev,
\t\t\t"%s:wcd937x module already created\\n", __func__);
\t\treturn 0;
\t}
\tcard = component->card;
\tpriv->entry = snd_info_create_module_entry(codec_root->module,
\t\t\t\t\t     "wcd937x", codec_root);
\tif (!priv->entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wcd937x entry\\n",
\t\t\t__func__);
\t\treturn -ENOMEM;
\t}
\tpriv->entry->mode = S_IFDIR | 0555;
\tif (snd_info_register(priv->entry) < 0) {
\t\tsnd_info_free_entry(priv->entry);
\t\tpriv->entry = NULL;
\t\treturn -ENOMEM;
\t}
\tversion_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "version",
\t\t\t\t\t\t   priv->entry);
\tif (!version_entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wcd937x version entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(priv->entry);
\t\tpriv->entry = NULL;
\t\treturn -ENOMEM;
\t}

\tversion_entry->private_data = priv;
\tversion_entry->size = WCD937X_VERSION_ENTRY_SIZE;
\tversion_entry->content = SNDRV_INFO_CONTENT_DATA;
\tversion_entry->c.ops = &wcd937x_info_ops;

\tif (snd_info_register(version_entry) < 0) {
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(priv->entry);
\t\tpriv->entry = NULL;
\t\treturn -ENOMEM;
\t}
\tpriv->version_entry = version_entry;

\tvariant_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "variant",
\t\t\t\t\t\t   priv->entry);
\tif (!variant_entry) {
\t\tdev_dbg(component->dev,
\t\t\t"%s: failed to create wcd937x variant entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(version_entry);
\t\tpriv->version_entry = NULL;
\t\tsnd_info_free_entry(priv->entry);
\t\tpriv->entry = NULL;
\t\treturn -ENOMEM;
\t}

\tvariant_entry->private_data = priv;
\tvariant_entry->size = WCD937X_VARIANT_ENTRY_SIZE;
\tvariant_entry->content = SNDRV_INFO_CONTENT_DATA;
\tvariant_entry->c.ops = &wcd937x_variant_ops;

\tif (snd_info_register(variant_entry) < 0) {
\t\tsnd_info_free_entry(variant_entry);
\t\tsnd_info_free_entry(version_entry);
\t\tpriv->version_entry = NULL;
\t\tsnd_info_free_entry(priv->entry);
\t\tpriv->entry = NULL;
\t\treturn -ENOMEM;
\t}""",
            ),
            (
                """\t\tif (ret < 0) {
\t\t\tdev_err(component->dev, "%s: Failed to add snd_ctls\\n",
\t\t\t\t__func__);
\t\t\tgoto err_hwdep;
\t\t}
\t\tret = snd_soc_dapm_add_routes(dapm, wcd9375_audio_map,
\t\t\t\t\tARRAY_SIZE(wcd9375_audio_map));
\t\tif (ret < 0) {
\t\t\tdev_err(component->dev, "%s: Failed to add routes\\n",
\t\t\t\t__func__);
\t\t\tgoto err_hwdep;
\t\t}""",
                """\t\tif (ret < 0) {
\t\t\tdev_err(component->dev, "%s: Failed to add snd_ctls\\n",
\t\t\t\t__func__);
\t\t\tgoto err_mbhc;
\t\t}
\t\tret = snd_soc_dapm_add_routes(dapm, wcd9375_audio_map,
\t\t\t\t\tARRAY_SIZE(wcd9375_audio_map));
\t\tif (ret < 0) {
\t\t\tdev_err(component->dev, "%s: Failed to add routes\\n",
\t\t\t\t__func__);
\t\t\tgoto err_mbhc;
\t\t}""",
            ),
            (
                """\t\tif (ret) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: Failed to register notifier %d\\n",
\t\t\t\t__func__, ret);
\t\t\treturn ret;
\t\t}
\t}
\treturn ret;

err_hwdep:
\twcd937x->fw_data = NULL;

err:
\treturn ret;
}

static void wcd937x_soc_codec_remove(struct snd_soc_component *component)
{
\tstruct wcd937x_priv *wcd937x = snd_soc_component_get_drvdata(component);

\tif (!wcd937x)
\t\treturn;

\tif (wcd937x->register_notifier)
\t\twcd937x->register_notifier(wcd937x->handle,
\t\t\t\t\t\t&wcd937x->nblock,
\t\t\t\t\t\tfalse);
\twcd937x_mbhc_deinit(component);

\treturn;
}""",
                """\t\tif (ret) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: Failed to register notifier %d\\n",
\t\t\t\t__func__, ret);
\t\t\tgoto err_mbhc;
\t\t}
\t}
\treturn ret;

err_mbhc:
\twcd937x_mbhc_deinit(component);
err_hwdep:
\twcd937x->fw_data = NULL;
\twcd937x->component = NULL;

err:
\treturn ret;
}

static void wcd937x_soc_codec_remove(struct snd_soc_component *component)
{
\tstruct wcd937x_priv *wcd937x = snd_soc_component_get_drvdata(component);

\tif (!wcd937x)
\t\treturn;

\tif (wcd937x->register_notifier)
\t\twcd937x->register_notifier(wcd937x->handle,
\t\t\t\t\t\t&wcd937x->nblock,
\t\t\t\t\t\tfalse);
\twcd937x_mbhc_deinit(component);
\twcd937x->component = NULL;

\treturn;
}""",
            ),
            (
                """\tif (!pdata->rst_np) {
\t\tdev_err(dev, "%s: Looking up %s property in node %s failed\\n",
\t\t\t\t__func__, "qcom,wcd-rst-gpio-node",
\t\t\t\tdev->of_node->full_name);
\t\treturn NULL;
\t}

\t/* Parse power supplies */
\tmsm_cdc_get_power_supplies(dev, &pdata->regulator,
\t\t\t\t   &pdata->num_supplies);
\tif (!pdata->regulator || (pdata->num_supplies <= 0)) {
\t\tdev_err(dev, "%s: no power supplies defined for codec\\n",
\t\t\t__func__);
\t\treturn NULL;
\t}""",
                """\tif (!pdata->rst_np) {
\t\tdev_err(dev, "%s: Looking up %s property in node %s failed\\n",
\t\t\t\t__func__, "qcom,wcd-rst-gpio-node",
\t\t\t\tdev->of_node->full_name);
\t\tkfree(pdata);
\t\treturn NULL;
\t}

\t/* Parse power supplies */
\tmsm_cdc_get_power_supplies(dev, &pdata->regulator,
\t\t\t\t   &pdata->num_supplies);
\tif (!pdata->regulator || (pdata->num_supplies <= 0)) {
\t\tdev_err(dev, "%s: no power supplies defined for codec\\n",
\t\t\t__func__);
\t\tof_node_put(pdata->rst_np);
\t\tkfree(pdata);
\t\treturn NULL;
\t}""",
            ),
            (
                """\tpdata = wcd937x_populate_dt_data(dev);
\tif (!pdata) {
\t\tdev_err(dev, "%s: Fail to obtain platform data\\n", __func__);
\t\treturn -EINVAL;
\t}
\twcd937x->dev = dev;
\twcd937x->dev->platform_data = pdata;
\twcd937x->rst_np = pdata->rst_np;
\tret = msm_cdc_init_supplies(dev, &wcd937x->supplies,
\t\t\t\t    pdata->regulator, pdata->num_supplies);
\tif (!wcd937x->supplies) {
\t\tdev_err(dev, "%s: Cannot init wcd supplies\\n",
\t\t\t__func__);
\t\tgoto err_bind_all;
\t}""",
                """\tpdata = wcd937x_populate_dt_data(dev);
\tif (!pdata) {
\t\tdev_err(dev, "%s: Fail to obtain platform data\\n", __func__);
\t\tdev_set_drvdata(dev, NULL);
\t\tkfree(wcd937x);
\t\treturn -EINVAL;
\t}
\twcd937x->dev = dev;
\twcd937x->dev->platform_data = pdata;
\twcd937x->rst_np = pdata->rst_np;
\tret = msm_cdc_init_supplies(dev, &wcd937x->supplies,
\t\t\t\t    pdata->regulator, pdata->num_supplies);
\tif (!wcd937x->supplies) {
\t\tdev_err(dev, "%s: Cannot init wcd supplies\\n",
\t\t\t__func__);
\t\tret = ret ? ret : -EINVAL;
\t\tgoto err_bind_all;
\t}""",
            ),
            (
                """\tret = component_bind_all(dev, wcd937x);
\tif (ret) {
\t\tdev_err(dev, "%s: Slave bind failed, ret = %d\\n",
\t\t\t__func__, ret);
\t\tgoto err_bind_all;
\t}""",
                """\tret = component_bind_all(dev, wcd937x);
\tif (ret) {
\t\tdev_err(dev, "%s: Slave bind failed, ret = %d\\n",
\t\t\t__func__, ret);
\t\tgoto err_supply;
\t}""",
            ),
            (
                """\twcd937x->regmap = devm_regmap_init_swr(wcd937x->tx_swr_dev,
\t\t\t\t\t       &wcd937x_regmap_config);
\tif (!wcd937x->regmap) {
\t\tdev_err(dev, "%s: Regmap init failed\\n",
\t\t\t\t__func__);
\t\tgoto err;
\t}""",
                """\twcd937x->regmap = devm_regmap_init_swr(wcd937x->tx_swr_dev,
\t\t\t\t\t       &wcd937x_regmap_config);
\tif (IS_ERR_OR_NULL(wcd937x->regmap)) {
\t\tret = wcd937x->regmap ? PTR_ERR(wcd937x->regmap) : -EINVAL;
\t\twcd937x->regmap = NULL;
\t\tdev_err(dev, "%s: Regmap init failed %d\\n",
\t\t\t\t__func__, ret);
\t\tgoto err;
\t}""",
            ),
            (
                """\tret = snd_soc_register_component(dev, &soc_codec_dev_wcd937x,
\t\t\t\t     wcd937x_dai, ARRAY_SIZE(wcd937x_dai));
\tif (ret) {
\t\tdev_err(dev, "%s: Codec registration failed\\n",
\t\t\t\t__func__);
\t\tgoto err_irq;
\t}

\treturn ret;
err_irq:
\twcd_irq_exit(&wcd937x->irq_info, wcd937x->virq);
err:
\tcomponent_unbind_all(dev, wcd937x);
err_bind_all:
\tdev_set_drvdata(dev, NULL);
\tkfree(pdata);
\tkfree(wcd937x);
\treturn ret;
}

static void wcd937x_unbind(struct device *dev)
{
\tstruct wcd937x_priv *wcd937x = dev_get_drvdata(dev);
\tstruct wcd937x_pdata *pdata = dev_get_platdata(wcd937x->dev);

\twcd_irq_exit(&wcd937x->irq_info, wcd937x->virq);
\tsnd_soc_unregister_component(dev);
\tcomponent_unbind_all(dev, wcd937x);
\tmutex_destroy(&wcd937x->micb_lock);
\tmutex_destroy(&wcd937x->ana_tx_clk_lock);
\tdev_set_drvdata(dev, NULL);
\tkfree(pdata);
\tkfree(wcd937x);
}""",
                """\tret = snd_soc_register_component(dev, &soc_codec_dev_wcd937x,
\t\t\t\t     wcd937x_dai, ARRAY_SIZE(wcd937x_dai));
\tif (ret) {
\t\tdev_err(dev, "%s: Codec registration failed\\n",
\t\t\t\t__func__);
\t\tgoto err_wd_irq;
\t}

\treturn ret;
err_wd_irq:
\twcd_free_irq(&wcd937x->irq_info, WCD937X_IRQ_HPHR_PDM_WD_INT, NULL);
\twcd_free_irq(&wcd937x->irq_info, WCD937X_IRQ_HPHL_PDM_WD_INT, NULL);
\twcd_free_irq(&wcd937x->irq_info, WCD937X_IRQ_AUX_PDM_WD_INT, NULL);
\tmutex_destroy(&wcd937x->micb_lock);
\tmutex_destroy(&wcd937x->ana_tx_clk_lock);
err_irq:
\tif (wcd937x->tx_swr_dev)
\t\twcd937x->tx_swr_dev->slave_irq = NULL;
\twcd_irq_exit(&wcd937x->irq_info, wcd937x->virq);
\twcd937x->virq = NULL;
err:
\tcomponent_unbind_all(dev, wcd937x);
err_supply:
\tmsm_cdc_disable_static_supplies(dev, wcd937x->supplies,
\t\t\t\t\tpdata->regulator, pdata->num_supplies);
err_bind_all:
\tdev->platform_data = NULL;
\tdev_set_drvdata(dev, NULL);
\tof_node_put(pdata->rst_np);
\tof_node_put(pdata->rx_slave);
\tof_node_put(pdata->tx_slave);
\tkfree(pdata);
\tkfree(wcd937x);
\treturn ret;
}

static void wcd937x_unbind(struct device *dev)
{
\tstruct wcd937x_priv *wcd937x = dev_get_drvdata(dev);
\tstruct wcd937x_pdata *pdata;

\tif (!wcd937x)
\t\treturn;

\tpdata = dev_get_platdata(wcd937x->dev);
\tsnd_soc_unregister_component(dev);
\twcd_free_irq(&wcd937x->irq_info, WCD937X_IRQ_HPHR_PDM_WD_INT, NULL);
\twcd_free_irq(&wcd937x->irq_info, WCD937X_IRQ_HPHL_PDM_WD_INT, NULL);
\twcd_free_irq(&wcd937x->irq_info, WCD937X_IRQ_AUX_PDM_WD_INT, NULL);
\tif (wcd937x->tx_swr_dev)
\t\twcd937x->tx_swr_dev->slave_irq = NULL;
\twcd_irq_exit(&wcd937x->irq_info, wcd937x->virq);
\twcd937x->virq = NULL;
\tcomponent_unbind_all(dev, wcd937x);
\tif (pdata) {
\t\tmsm_cdc_disable_static_supplies(dev, wcd937x->supplies,
\t\t\t\t\t\tpdata->regulator,
\t\t\t\t\t\tpdata->num_supplies);
\t\tof_node_put(pdata->rst_np);
\t\tof_node_put(pdata->rx_slave);
\t\tof_node_put(pdata->tx_slave);
\t}
\tmutex_destroy(&wcd937x->micb_lock);
\tmutex_destroy(&wcd937x->ana_tx_clk_lock);
\tdev->platform_data = NULL;
\tdev_set_drvdata(dev, NULL);
\tkfree(pdata);
\tkfree(wcd937x);
}""",
            ),
            (
                """\tif (!rx_node) {
\t\tdev_err(dev, "%s: Rx-slave node not defined\\n", __func__);
\t\treturn -ENODEV;
\t}
\tof_node_get(rx_node);
\tcomponent_match_add_release(dev, matchptr,
\t\t\twcd937x_release_of,
\t\t\twcd937x_compare_of,
\t\t\trx_node);

\ttx_node = of_parse_phandle(np, "qcom,tx-slave", 0);
\tif (!tx_node) {
\t\tdev_err(dev, "%s: Tx-slave node not defined\\n", __func__);
\t\t\treturn -ENODEV;
\t}
\tof_node_get(tx_node);""",
                """\tif (!rx_node) {
\t\tdev_err(dev, "%s: Rx-slave node not defined\\n", __func__);
\t\treturn -ENODEV;
\t}
\tcomponent_match_add_release(dev, matchptr,
\t\t\twcd937x_release_of,
\t\t\twcd937x_compare_of,
\t\t\trx_node);

\ttx_node = of_parse_phandle(np, "qcom,tx-slave", 0);
\tif (!tx_node) {
\t\tdev_err(dev, "%s: Tx-slave node not defined\\n", __func__);
\t\treturn -ENODEV;
\t}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 8. techpack/audio/asoc/codecs/wcd937x/wcd937x_slave.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd937x/wcd937x_slave.c",
        "COS17_R9_W1B_WCD937X_SLAVE_FIX",
        "wcd937x_slave: clear drvdata and release devm priv on bind failure and unbind",
        [
            (
                """\tif (ret) {
\t\tdev_dbg(&pdev->dev,
\t\t\t\t"%s get devnum %d for dev addr %lx failed\\n",
\t\t\t\t__func__, devnum, pdev->addr);
\t\tswr_remove_device(pdev);
\t\treturn ret;
\t}""",
                """\tif (ret) { /* COS17_R9_W1B_WCD937X_SLAVE_FIX */
\t\tdev_dbg(&pdev->dev,
\t\t\t\t"%s get devnum %d for dev addr %lx failed\\n",
\t\t\t\t__func__, devnum, pdev->addr);
\t\tswr_set_dev_data(pdev, NULL);
\t\tdevm_kfree(&pdev->dev, wcd937x_slave);
\t\tswr_remove_device(pdev);
\t\treturn ret;
\t}""",
            ),
            (
                """\tswr_set_dev_data(pdev, NULL);
}""",
                """\tswr_set_dev_data(pdev, NULL);
\tdevm_kfree(&pdev->dev, wcd937x_slave);
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 9. techpack/audio/asoc/codecs/wcd938x/wcd938x-mbhc.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd938x/wcd938x-mbhc.c",
        "COS17_R9_W1B_WCD938X_MBHC_FIX",
        "wcd938x-mbhc: fix NULL/OOB/uninit-stack bugs and dangling mbhc UAF on deinit",
        [
            (
                """\tif (num_btn > WCD_MBHC_DEF_BUTTONS) {
\t\tdev_err(component->dev, "%s: invalid number of buttons: %d\\n",
\t\t\t__func__, num_btn);
\t\treturn;
\t}""",
                """\tif (num_btn < 0 || num_btn > WCD_MBHC_DEF_BUTTONS || !btn_high) { /* COS17_R9_W1B_WCD938X_MBHC_FIX */
\t\tdev_err(component->dev, "%s: invalid number of buttons: %d\\n",
\t\t\t__func__, num_btn);
\t\treturn;
\t}""",
            ),
            (
                """static bool wcd938x_mbhc_lock_sleep(struct wcd_mbhc *mbhc, bool lock)
{
\tstruct snd_soc_component *component = mbhc->component;
\tstruct wcd938x_priv *wcd938x = dev_get_drvdata(component->dev);

\twcd938x->wakeup((void*)wcd938x, lock);

\treturn true;
}""",
                """static bool wcd938x_mbhc_lock_sleep(struct wcd_mbhc *mbhc, bool lock)
{
\tstruct snd_soc_component *component = mbhc->component;
\tstruct wcd938x_priv *wcd938x = dev_get_drvdata(component->dev);

\tif (!wcd938x || !wcd938x->wakeup)
\t\treturn false;

\twcd938x->wakeup((void*)wcd938x, lock);

\treturn true;
}""",
            ),
            (
                """\tstruct wcd938x_pdata *pdata = dev_get_platdata(component->dev);
\tint rc, micb_mv;

\tif (micb_num != MIC_BIAS_2)
\t\treturn -EINVAL;""",
                """\tstruct wcd938x_pdata *pdata = dev_get_platdata(component->dev);
\tint rc, micb_mv;

\tif (!pdata || micb_num != MIC_BIAS_2)
\t\treturn -EINVAL;""",
            ),
            (
                """\tint i;
\tint val, val1;
\ts16 c1;""",
                """\tint i;
\tint val = 0, val1 = 0;
\ts16 c1;""",
            ),
            (
                """\td1 = d1_a[c1];
\tdenom = (x1 * d1) - (1 << (14 - noff));
\tif (denom > 0)
\t\t*zdet = (WCD938X_MBHC_ZDET_CONST * 1000) / denom;
\telse if (x1 < minCode_param[noff])""",
                """\tif (noff >= ARRAY_SIZE(minCode_param))
\t\tgoto ramp_down;
\td1 = d1_a[c1];
\tdenom = (x1 * d1) - (1 << (14 - noff));
\tif (denom > 0)
\t\t*zdet = (WCD938X_MBHC_ZDET_CONST * 1000) / denom;
\telse if (x1 < minCode_param[noff])""",
            ),
            (
                """static int wcd938x_hph_impedance_get(struct snd_kcontrol *kcontrol,
\t\t\t\t   struct snd_ctl_elem_value *ucontrol)
{
\tuint32_t zl, zr;""",
                """static int wcd938x_hph_impedance_get(struct snd_kcontrol *kcontrol,
\t\t\t\t   struct snd_ctl_elem_value *ucontrol)
{
\tuint32_t zl = 0, zr = 0;""",
            ),
            (
                """\tif (!component) {
\t\tpr_err("%s: component is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\twcd938x_mbhc = devm_kzalloc(component->dev, sizeof(struct wcd938x_mbhc),""",
                """\tif (!mbhc || !component) {
\t\tpr_err("%s: mbhc or component is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\twcd938x_mbhc = devm_kzalloc(component->dev, sizeof(struct wcd938x_mbhc),""",
            ),
            (
                """\twcd938x_mbhc = wcd938x->mbhc;
\tif (wcd938x_mbhc) {
\t\twcd_mbhc_deinit(&wcd938x_mbhc->wcd_mbhc);
\t\tdevm_kfree(component->dev, wcd938x_mbhc);
\t}""",
                """\twcd938x_mbhc = wcd938x->mbhc;
\tif (wcd938x_mbhc) {
\t\twcd_mbhc_deinit(&wcd938x_mbhc->wcd_mbhc);
\t\tdevm_kfree(component->dev, wcd938x_mbhc);
\t\twcd938x->mbhc = NULL;
\t}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 10. techpack/audio/asoc/codecs/wcd938x/wcd938x-regmap.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd938x/wcd938x-regmap.c",
        "COS17_R9_W1B_WCD938X_REGMAP_FIX",
        "wcd938x-regmap: fix extern array size mismatch and reg_access OOB upper bound",
        [
            (
                "extern const u8 wcd938x_reg_access[WCD938X_REGISTERS_MAX_SIZE];",
                "/* COS17_R9_W1B_WCD938X_REGMAP_FIX */\n"
                "extern const u8 wcd938x_reg_access[WCD938X_REG(WCD938X_REGISTERS_MAX_SIZE)];",
            ),
            (
                """static bool wcd938x_readable_register(struct device *dev, unsigned int reg)
{
\tif(reg <= WCD938X_BASE_ADDRESS)
\t\treturn 0;
\treturn wcd938x_reg_access[WCD938X_REG(reg)] & RD_REG;
}

static bool wcd938x_writeable_register(struct device *dev, unsigned int reg)
{
\tif(reg <= WCD938X_BASE_ADDRESS)
\t\treturn 0;
\treturn wcd938x_reg_access[WCD938X_REG(reg)] & WR_REG;
}

static bool wcd938x_volatile_register(struct device *dev, unsigned int reg)
{
\tif(reg <= WCD938X_BASE_ADDRESS)
\t\treturn 0;""",
                """static bool wcd938x_readable_register(struct device *dev, unsigned int reg)
{
\tif (reg <= WCD938X_BASE_ADDRESS || reg >= WCD938X_REGISTERS_MAX_SIZE)
\t\treturn 0;
\treturn wcd938x_reg_access[WCD938X_REG(reg)] & RD_REG;
}

static bool wcd938x_writeable_register(struct device *dev, unsigned int reg)
{
\tif (reg <= WCD938X_BASE_ADDRESS || reg >= WCD938X_REGISTERS_MAX_SIZE)
\t\treturn 0;
\treturn wcd938x_reg_access[WCD938X_REG(reg)] & WR_REG;
}

static bool wcd938x_volatile_register(struct device *dev, unsigned int reg)
{
\tif (reg <= WCD938X_BASE_ADDRESS || reg >= WCD938X_REGISTERS_MAX_SIZE)
\t\treturn 0;""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 11. techpack/audio/asoc/codecs/wcd938x/wcd938x-slave.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd938x/wcd938x-slave.c",
        "COS17_R9_W1B_WCD938X_SLAVE_FIX",
        "wcd938x-slave: fix debugfs OOB/uninit/scnprintf/swr rc bugs, unbind NULL guard, and probe cleanup",
        [
            (
                """\t\tif (token) {
\t\t\tif ((token[1] == 'x') || (token[1] == 'X'))
\t\t\t\tbase = 16;""",
                """\t\tif (token) { /* COS17_R9_W1B_WCD938X_SLAVE_FIX */
\t\t\tif (token[0] == '0' &&
\t\t\t    ((token[1] == 'x') || (token[1] == 'X')))
\t\t\t\tbase = 16;""",
            ),
            (
                """\tint i, reg_val, len;
\tssize_t total = 0;
\tchar tmp_buf[SWR_SLV_MAX_BUF_LEN];

\tif (!ubuf || !ppos)
\t\treturn 0;

\tfor (i = (((int) *ppos/BYTES_PER_LINE) + SWR_SLV_START_REG_ADDR);
\t\ti <= SWR_SLV_MAX_REG_ADDR; i++) {
\t\tif (!is_swr_slv_reg_readable(i))
\t\t\tcontinue;
\t\tswr_read(pdev, pdev->dev_num, i, &reg_val, 1);
\t\tlen = snprintf(tmp_buf, sizeof(tmp_buf), "0x%.3x: 0x%.2x\\n", i,
\t\t\t       (reg_val & 0xFF));""",
                """\tint i, reg_val = 0, len;
\tssize_t total = 0;
\tchar tmp_buf[SWR_SLV_MAX_BUF_LEN];

\tif (!ubuf || !ppos || !count)
\t\treturn 0;

\tfor (i = (((int) *ppos/BYTES_PER_LINE) + SWR_SLV_START_REG_ADDR);
\t\ti <= SWR_SLV_MAX_REG_ADDR; i++) {
\t\tif (!is_swr_slv_reg_readable(i))
\t\t\tcontinue;
\t\tswr_read(pdev, pdev->dev_num, i, &reg_val, 1);
\t\tlen = scnprintf(tmp_buf, sizeof(tmp_buf), "0x%.3x: 0x%.2x\\n", i,
\t\t\t\t(reg_val & 0xFF));""",
            ),
            (
                """\tsnprintf(lbuf, sizeof(lbuf), "0x%x\\n",
\t\t\t(wcd938x_slave->read_data & 0xFF));""",
                """\tscnprintf(lbuf, sizeof(lbuf), "0x%x\\n",
\t\t\t(wcd938x_slave->read_data & 0xFF));""",
            ),
            (
                """\tint rc = 0;
\tu32 param[5];
\tstruct swr_device *pdev = NULL;
\tstruct wcd938x_slave_priv *wcd938x_slave = NULL;""",
                """\tint rc = 0;
\tu32 param[5] = {0};
\tstruct swr_device *pdev = NULL;
\tstruct wcd938x_slave_priv *wcd938x_slave = NULL;""",
            ),
            (
                """\trc = get_parameters(lbuf, param, 1);
\tif (!((param[0] <= SWR_SLV_MAX_REG_ADDR) && (rc == 0)))
\t\treturn -EINVAL;
\tswr_read(pdev, pdev->dev_num, param[0], &wcd938x_slave->read_data, 1);""",
                """\trc = get_parameters(lbuf, param, 1);
\tif ((rc != 0) || (param[0] > SWR_SLV_MAX_REG_ADDR))
\t\treturn -EINVAL;
\trc = swr_read(pdev, pdev->dev_num, param[0],
\t\t      &wcd938x_slave->read_data, 1);""",
            ),
            (
                """\tint rc = 0;
\tu32 param[5];
\tstruct swr_device *pdev;

\tif (!file || !ppos || !ubuf)
\t\treturn -EINVAL;""",
                """\tint rc = 0;
\tu32 param[5] = {0};
\tstruct swr_device *pdev;

\tif (!cnt || !file || !ppos || !ubuf)
\t\treturn -EINVAL;""",
            ),
            (
                """\trc = get_parameters(lbuf, param, 2);
\tif (!((param[0] <= SWR_SLV_MAX_REG_ADDR) &&
\t\t(param[1] <= 0xFF) && (rc == 0)))
\t\treturn -EINVAL;
\tswr_write(pdev, pdev->dev_num, param[0], &param[1]);""",
                """\trc = get_parameters(lbuf, param, 2);
\tif ((rc != 0) || (param[0] > SWR_SLV_MAX_REG_ADDR) ||
\t    (param[1] > 0xFF))
\t\treturn -EINVAL;
\trc = swr_write(pdev, pdev->dev_num, param[0], &param[1]);""",
            ),
            (
                """static void wcd938x_slave_unbind(struct device *dev,
\t\t\t\tstruct device *master, void *data)
{
\tstruct wcd938x_slave_priv *wcd938x_slave = NULL;
\tstruct swr_device *pdev = to_swr_device(dev);

\twcd938x_slave = swr_get_dev_data(pdev);""",
                """static void wcd938x_slave_unbind(struct device *dev,
\t\t\t\tstruct device *master, void *data)
{
\tstruct wcd938x_slave_priv *wcd938x_slave = NULL;
\tstruct swr_device *pdev = to_swr_device(dev);

\tif (!pdev)
\t\treturn;

\twcd938x_slave = swr_get_dev_data(pdev);""",
            ),
            (
                """static int wcd938x_swr_probe(struct swr_device *pdev)
{
\tstruct wcd938x_slave_priv *wcd938x_slave = NULL;""",
                """static int wcd938x_swr_probe(struct swr_device *pdev)
{
\tstruct wcd938x_slave_priv *wcd938x_slave = NULL;
\tint ret = 0;""",
            ),
            (
                """\t\tif (!IS_ERR(wcd938x_slave->debugfs_wcd938x_dent)) {""",
                """\t\tif (!IS_ERR_OR_NULL(wcd938x_slave->debugfs_wcd938x_dent)) {""",
            ),
            (
                """\treturn component_add(&pdev->dev, &wcd938x_slave_comp_ops);
}""",
                """\tret = component_add(&pdev->dev, &wcd938x_slave_comp_ops);
\tif (ret) {
#ifdef CONFIG_DEBUG_FS
\t\tdebugfs_remove_recursive(wcd938x_slave->debugfs_wcd938x_dent);
\t\twcd938x_slave->debugfs_wcd938x_dent = NULL;
#endif
\t\tswr_set_dev_data(pdev, NULL);
\t}
\treturn ret;
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 12. techpack/audio/asoc/codecs/wcd938x/wcd938x.c
    #     (NOTE: preserves existing COS17_WCD938X_MODE_SIGNED_FIX at L1801)
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd938x/wcd938x.c",
        "COS17_R9_W1B_WCD938X_FIX",
        "wcd938x: fix OOB port/tx_mode/kcontrol, uninit notifier, HD2 reg typo, refcount/lock/regmap/unbind UAF",
        [
            (
                """\tfor (i = 0; i <= num_ports; i++) {
\t\tfor (j = 0; j < MAX_CH_PER_PORT; j++) {""",
                """\tif (num_ports >= MAX_PORT) /* COS17_R9_W1B_WCD938X_FIX */
\t\treturn -EINVAL;

\tfor (i = 0; i <= num_ports; i++) {
\t\tfor (j = 0; j < MAX_CH_PER_PORT; j++) {""",
            ),
            (
                """\tmap_length = map_size / (NUM_SWRS_DT_PARAMS * sizeof(u32));

\tdt_array = kzalloc(map_size, GFP_KERNEL);""",
                """\tmap_length = map_size / (NUM_SWRS_DT_PARAMS * sizeof(u32));
\tif (!map_size || !map_length) {
\t\tdev_err(dev, "%s: invalid port map size %u\\n",
\t\t\t__func__, map_size);
\t\tret = -EINVAL;
\t\tgoto err_port_map;
\t}

\tdt_array = kzalloc(map_size, GFP_KERNEL);""",
            ),
            (
                """\tfor (i = 0; i < map_length; i++) {
\t\tport_num = dt_array[NUM_SWRS_DT_PARAMS * i];

\t\tif (port_num >= MAX_PORT || ch_iter >= MAX_CH_PER_PORT) {
\t\t\tdev_err(dev, "%s: Invalid port or channel number\\n", __func__);
\t\t\tgoto err_pdata_fail;
\t\t}

\t\tslave_port_type = dt_array[NUM_SWRS_DT_PARAMS * i + 1];
\t\tch_mask = dt_array[NUM_SWRS_DT_PARAMS * i + 2];
\t\tch_rate = dt_array[NUM_SWRS_DT_PARAMS * i + 3];
\t\tmaster_port_type = dt_array[NUM_SWRS_DT_PARAMS * i + 4];

\t\tif (port_num != old_port_num)
\t\t\tch_iter = 0;""",
                """\tfor (i = 0; i < map_length; i++) {
\t\tport_num = dt_array[NUM_SWRS_DT_PARAMS * i];
\t\tif (port_num != old_port_num)
\t\t\tch_iter = 0;

\t\tif (port_num >= MAX_PORT || ch_iter >= MAX_CH_PER_PORT) {
\t\t\tdev_err(dev, "%s: Invalid port or channel number\\n", __func__);
\t\t\tret = -EINVAL;
\t\t\tgoto err_pdata_fail;
\t\t}

\t\tslave_port_type = dt_array[NUM_SWRS_DT_PARAMS * i + 1];
\t\tch_mask = dt_array[NUM_SWRS_DT_PARAMS * i + 2];
\t\tch_rate = dt_array[NUM_SWRS_DT_PARAMS * i + 3];
\t\tmaster_port_type = dt_array[NUM_SWRS_DT_PARAMS * i + 4];""",
            ),
            (
                """static int wcd938x_rx_clk_disable(struct snd_soc_component *component)
{
\tstruct wcd938x_priv *wcd938x = snd_soc_component_get_drvdata(component);

\twcd938x->rx_clk_cnt--;""",
                """static int wcd938x_rx_clk_disable(struct snd_soc_component *component)
{
\tstruct wcd938x_priv *wcd938x = snd_soc_component_get_drvdata(component);

\tif (wcd938x->rx_clk_cnt == 0)
\t\treturn 0;

\twcd938x->rx_clk_cnt--;""",
            ),
            (
                """\tcase SND_SOC_DAPM_POST_PMD:
\t\tsnd_soc_component_update_bits(component,
\t\t\tWCD938X_HPH_NEW_INT_RDAC_HD2_CTL_R,
\t\t\t0x0F, 0x01);
\t\tbreak;
\t}

\treturn 0;
}

static int wcd938x_codec_hphr_dac_event(""",
                """\tcase SND_SOC_DAPM_POST_PMD:
\t\tsnd_soc_component_update_bits(component,
\t\t\tWCD938X_HPH_NEW_INT_RDAC_HD2_CTL_L,
\t\t\t0x0F, 0x01);
\t\tbreak;
\t}

\treturn 0;
}

static int wcd938x_codec_hphr_dac_event(""",
            ),
            (
                """\t\tblocking_notifier_call_chain(&wcd938x->mbhc->notifier,
\t\t\t\t\t     WCD_EVENT_PRE_HPHR_PA_OFF,
\t\t\t\t\t     &wcd938x->mbhc->wcd_mbhc);""",
                """\t\tif (wcd938x->mbhc)
\t\t\tblocking_notifier_call_chain(&wcd938x->mbhc->notifier,
\t\t\t\t\t\t     WCD_EVENT_PRE_HPHR_PA_OFF,
\t\t\t\t\t\t     &wcd938x->mbhc->wcd_mbhc);""",
            ),
            (
                """\t\tblocking_notifier_call_chain(&wcd938x->mbhc->notifier,
\t\t\t\t\t     WCD_EVENT_POST_HPHR_PA_OFF,
\t\t\t\t\t     &wcd938x->mbhc->wcd_mbhc);""",
                """\t\tif (wcd938x->mbhc)
\t\t\tblocking_notifier_call_chain(&wcd938x->mbhc->notifier,
\t\t\t\t\t\t     WCD_EVENT_POST_HPHR_PA_OFF,
\t\t\t\t\t\t     &wcd938x->mbhc->wcd_mbhc);""",
            ),
            (
                """\t\tblocking_notifier_call_chain(&wcd938x->mbhc->notifier,
\t\t\t\t\t     WCD_EVENT_PRE_HPHL_PA_OFF,
\t\t\t\t\t     &wcd938x->mbhc->wcd_mbhc);""",
                """\t\tif (wcd938x->mbhc)
\t\t\tblocking_notifier_call_chain(&wcd938x->mbhc->notifier,
\t\t\t\t\t\t     WCD_EVENT_PRE_HPHL_PA_OFF,
\t\t\t\t\t\t     &wcd938x->mbhc->wcd_mbhc);""",
            ),
            (
                """\t\tblocking_notifier_call_chain(&wcd938x->mbhc->notifier,
\t\t\t\t\t     WCD_EVENT_POST_HPHL_PA_OFF,
\t\t\t\t\t     &wcd938x->mbhc->wcd_mbhc);""",
                """\t\tif (wcd938x->mbhc)
\t\t\tblocking_notifier_call_chain(&wcd938x->mbhc->notifier,
\t\t\t\t\t\t     WCD_EVENT_POST_HPHL_PA_OFF,
\t\t\t\t\t\t     &wcd938x->mbhc->wcd_mbhc);""",
            ),
            (
                """\t\twcd_cls_h_fsm(component, &wcd938x->clsh_info,
\t\t\t     WCD_CLSH_EVENT_POST_PA,
\t\t\t     WCD_CLSH_STATE_AUX,
\t\t\t     hph_mode);

\t\twcd938x->flyback_cur_det_disable--;
\t\tif (wcd938x->flyback_cur_det_disable == 0)""",
                """\t\twcd_cls_h_fsm(component, &wcd938x->clsh_info,
\t\t\t     WCD_CLSH_EVENT_POST_PA,
\t\t\t     WCD_CLSH_STATE_AUX,
\t\t\t     hph_mode);

\t\tif (wcd938x->flyback_cur_det_disable > 0)
\t\t\twcd938x->flyback_cur_det_disable--;
\t\tif (wcd938x->flyback_cur_det_disable == 0)""",
            ),
            (
                """\t\twcd_cls_h_fsm(component, &wcd938x->clsh_info,
\t\t\t     WCD_CLSH_EVENT_POST_PA,
\t\t\t     WCD_CLSH_STATE_EAR,
\t\t\t     hph_mode);

\t\twcd938x->flyback_cur_det_disable--;
\t\tif (wcd938x->flyback_cur_det_disable == 0)""",
                """\t\twcd_cls_h_fsm(component, &wcd938x->clsh_info,
\t\t\t     WCD_CLSH_EVENT_POST_PA,
\t\t\t     WCD_CLSH_STATE_EAR,
\t\t\t     hph_mode);

\t\tif (wcd938x->flyback_cur_det_disable > 0)
\t\t\twcd938x->flyback_cur_det_disable--;
\t\tif (wcd938x->flyback_cur_det_disable == 0)""",
            ),
            (
                """\t/* power mode is applicable only to analog mics */
\tif (strnstr(w->name, "ADC", sizeof("ADC"))) {
\t\t/* Get channel rate */
\t\trate = wcd938x_get_clk_rate(wcd938x->tx_mode[w->shift - ADC1]);
\t}""",
                """\t/* power mode is applicable only to analog mics */
\tif (strnstr(w->name, "ADC", sizeof("ADC"))) {
\t\tif (w->shift < ADC1 || (w->shift - ADC1) >= TX_ADC_MAX)
\t\t\treturn -EINVAL;
\t\t/* Get channel rate */
\t\trate = wcd938x_get_clk_rate(wcd938x->tx_mode[w->shift - ADC1]);
\t}""",
            ),
            (
                """\t\t\tif (post_on_event)
\t\t\t\tblocking_notifier_call_chain(
\t\t\t\t\t\t&wcd938x->mbhc->notifier,
\t\t\t\t\t\tpost_on_event,
\t\t\t\t\t\t&wcd938x->mbhc->wcd_mbhc);""",
                """\t\t\tif (post_on_event && wcd938x->mbhc)
\t\t\t\tblocking_notifier_call_chain(
\t\t\t\t\t\t&wcd938x->mbhc->notifier,
\t\t\t\t\t\tpost_on_event,
\t\t\t\t\t\t&wcd938x->mbhc->wcd_mbhc);""",
            ),
            (
                """\tif (ret)
\t\tdev_err(&swr_dev->dev,
\t\t\t"%s get devnum %d for dev addr %llx failed\\n",
\t\t\t__func__, devnum, swr_dev->addr);

\tswr_dev->dev_num = devnum;
\treturn 0;
}""",
                """\tif (ret)
\t\tdev_err(&swr_dev->dev,
\t\t\t"%s get devnum %d for dev addr %llx failed\\n",
\t\t\t__func__, devnum, swr_dev->addr);
\telse
\t\tswr_dev->dev_num = devnum;

\treturn ret;
}""",
            ),
            (
                """\twcd938x_priv = snd_soc_component_get_drvdata(component);
\twcd938x_priv->notify_swr_dmic = enable;""",
                """\twcd938x_priv = snd_soc_component_get_drvdata(component);
\tif (!wcd938x_priv)
\t\treturn -EINVAL;
\twcd938x_priv->notify_swr_dmic = enable;""",
            ),
            (
                """\tstruct wcd938x_priv *wcd938x = dev_get_drvdata((struct device *)data);
\tstruct snd_soc_component *component = wcd938x->component;
\tstruct wcd_mbhc *mbhc;

\tswitch (event) {""",
                """\tstruct wcd938x_priv *wcd938x;
\tstruct snd_soc_component *component;
\tstruct wcd_mbhc *mbhc;

\tif (!data)
\t\treturn -EINVAL;

\twcd938x = dev_get_drvdata((struct device *)data);
\tif (!wcd938x || !wcd938x->component)
\t\treturn -EINVAL;

\tcomponent = wcd938x->component;

\tswitch (event) {""",
            ),
            (
                """\t\twcd938x->mbhc->wcd_mbhc.deinit_in_progress = true;
\t\tmbhc = &wcd938x->mbhc->wcd_mbhc;
\t\tif(mbhc->mbhc_cfg)
\t\t\twcd938x->usbc_hs_status = get_usbc_hs_status(component,
\t\t\t\t\t\t\tmbhc->mbhc_cfg);
\t\twcd938x_mbhc_ssr_down(wcd938x->mbhc, component);
\t\twcd938x_reset_low(wcd938x->dev);
\t\tbreak;
\tcase BOLERO_SLV_EVT_SSR_UP:
\t\twcd938x_reset(wcd938x->dev);
\t\t/* allow reset to take effect */
\t\tusleep_range(10000, 10010);

\t\twcd938x_get_logical_addr(wcd938x->tx_swr_dev);
\t\twcd938x_get_logical_addr(wcd938x->rx_swr_dev);

\t\twcd938x_init_reg(component);
\t\tregcache_mark_dirty(wcd938x->regmap);
\t\tregcache_sync(wcd938x->regmap);
\t\t/* Initialize MBHC module */
\t\tmbhc = &wcd938x->mbhc->wcd_mbhc;
\t\tret = wcd938x_mbhc_post_ssr_init(wcd938x->mbhc, component);
\t\tif (ret) {
\t\t\tdev_err(component->dev, "%s: mbhc initialization failed\\n",
\t\t\t\t__func__);
\t\t} else {
\t\t\tif(mbhc->mbhc_cfg)
\t\t\t\twcd938x_mbhc_hs_detect(component, mbhc->mbhc_cfg);
\t\t}
\t\twcd938x->mbhc->wcd_mbhc.deinit_in_progress = false;""",
                """\t\tif (wcd938x->mbhc) {
\t\t\twcd938x->mbhc->wcd_mbhc.deinit_in_progress = true;
\t\t\tmbhc = &wcd938x->mbhc->wcd_mbhc;
\t\t\tif (mbhc->mbhc_cfg)
\t\t\t\twcd938x->usbc_hs_status = get_usbc_hs_status(
\t\t\t\t\t\tcomponent, mbhc->mbhc_cfg);
\t\t\twcd938x_mbhc_ssr_down(wcd938x->mbhc, component);
\t\t}
\t\twcd938x_reset_low(wcd938x->dev);
\t\tbreak;
\tcase BOLERO_SLV_EVT_SSR_UP:
\t\twcd938x_reset(wcd938x->dev);
\t\t/* allow reset to take effect */
\t\tusleep_range(10000, 10010);

\t\twcd938x_get_logical_addr(wcd938x->tx_swr_dev);
\t\twcd938x_get_logical_addr(wcd938x->rx_swr_dev);

\t\twcd938x_init_reg(component);
\t\tregcache_mark_dirty(wcd938x->regmap);
\t\tregcache_sync(wcd938x->regmap);
\t\t/* Initialize MBHC module */
\t\tif (wcd938x->mbhc) {
\t\t\tmbhc = &wcd938x->mbhc->wcd_mbhc;
\t\t\tret = wcd938x_mbhc_post_ssr_init(wcd938x->mbhc,
\t\t\t\t\t\t\t component);
\t\t\tif (ret) {
\t\t\t\tdev_err(component->dev,
\t\t\t\t\t"%s: mbhc initialization failed\\n",
\t\t\t\t\t__func__);
\t\t\t} else {
\t\t\t\tif (mbhc->mbhc_cfg)
\t\t\t\t\twcd938x_mbhc_hs_detect(component,
\t\t\t\t\t\t\t       mbhc->mbhc_cfg);
\t\t\t}
\t\t\twcd938x->mbhc->wcd_mbhc.deinit_in_progress = false;
\t\t}""",
            ),
            (
                """\twcd938x_priv = snd_soc_component_get_drvdata(component);

\tif (!wcd938x_priv->dev_up) {
\t\tif ((wcd938x_priv->pullup_ref[micb_index] > 0) &&
\t\t\t(event == SND_SOC_DAPM_POST_PMD)) {
\t\t\twcd938x_priv->pullup_ref[micb_index]--;
\t\t\tret = -ENODEV;
\t\t\tgoto done;
\t\t}
\t}""",
                """\twcd938x_priv = snd_soc_component_get_drvdata(component);
\tif (!wcd938x_priv) {
\t\tpr_err("%s: wcd938x_priv is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tif (!wcd938x_priv->dev_up) {
\t\tmutex_lock(&wcd938x_priv->micb_lock);
\t\tif ((wcd938x_priv->pullup_ref[micb_index] > 0) &&
\t\t\t(event == SND_SOC_DAPM_POST_PMD)) {
\t\t\twcd938x_priv->pullup_ref[micb_index]--;
\t\t\tret = -ENODEV;
\t\t\tmutex_unlock(&wcd938x_priv->micb_lock);
\t\t\tgoto done;
\t\t}
\t\tmutex_unlock(&wcd938x_priv->micb_lock);
\t}""",
            ),
            (
                """\tret = wcd938x_tx_path_get(kcontrol->id.name, &path);
\tif (ret < 0)
\t\treturn ret;

\tucontrol->value.integer.value[0] = wcd938x->tx_mode[path];""",
                """\tret = wcd938x_tx_path_get(kcontrol->id.name, &path);
\tif (ret < 0)
\t\treturn ret;
\tif (path >= TX_ADC_MAX)
\t\treturn -EINVAL;

\tucontrol->value.integer.value[0] = wcd938x->tx_mode[path];""",
            ),
            (
                """\tret = wcd938x_tx_path_get(kcontrol->id.name, &path);
\tif (ret)
\t\treturn ret;

\tmode_val = ucontrol->value.enumerated.item[0];

\tdev_dbg(component->dev, "%s: mode: %d\\n", __func__, mode_val);

\twcd938x->tx_mode[path] = mode_val;""",
                """\tret = wcd938x_tx_path_get(kcontrol->id.name, &path);
\tif (ret)
\t\treturn ret;
\tif (path >= TX_ADC_MAX)
\t\treturn -EINVAL;

\tmode_val = ucontrol->value.enumerated.item[0];
\tif (mode_val >= ARRAY_SIZE(tx_mode_bit))
\t\treturn -EINVAL;

\tdev_dbg(component->dev, "%s: mode: %d\\n", __func__, mode_val);

\twcd938x->tx_mode[path] = mode_val;""",
            ),
            (
                """\tmode_val = ucontrol->value.enumerated.item[0];

\tdev_dbg(component->dev, "%s: mode: %d\\n", __func__, mode_val);

\tif (wcd938x->variant == WCD9380) {""",
                """\tmode_val = ucontrol->value.enumerated.item[0];
\tif (mode_val >= CLS_NONE)
\t\treturn -EINVAL;

\tdev_dbg(component->dev, "%s: mode: %d\\n", __func__, mode_val);

\tif (wcd938x->variant == WCD9380) {""",
            ),
            (
                """static int wcd938x_get_micbias(struct snd_kcontrol *kcontrol,
\t\t\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tstruct snd_soc_component *component = snd_soc_kcontrol_component(kcontrol);
\tstruct wcd938x_priv *wcd938x = snd_soc_component_get_drvdata(component);
\tint micb_num = ((struct soc_multi_mixer_control *)
\t\t    kcontrol->private_value)->shift;

\tucontrol->value.integer.value[0] = wcd938x->micb_enabled[micb_num - 1];
\treturn 0;
}""",
                """static int wcd938x_get_micbias(struct snd_kcontrol *kcontrol,
\t\t\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tstruct snd_soc_component *component = snd_soc_kcontrol_component(kcontrol);
\tstruct wcd938x_priv *wcd938x = snd_soc_component_get_drvdata(component);
\tint micb_num = ((struct soc_multi_mixer_control *)
\t\t    kcontrol->private_value)->shift;

\tif ((micb_num != MIC_BIAS_1) && (micb_num != MIC_BIAS_2) &&
\t    (micb_num != MIC_BIAS_3) && (micb_num != MIC_BIAS_4))
\t\treturn -EINVAL;

\tucontrol->value.integer.value[0] = wcd938x->micb_enabled[micb_num - 1];
\treturn 0;
}""",
            ),
            (
                """\tswitch (priv->version) {
\tcase WCD938X_VERSION_1_0:
\t\tlen = snprintf(buffer, sizeof(buffer), "WCD938X_1_0\\n");
\t\tbreak;
\tdefault:
\t\tlen = snprintf(buffer, sizeof(buffer), "VER_UNDEFINED\\n");
\t}""",
                """\tswitch (priv->version) {
\tcase WCD938X_VERSION_1_0:
\t\tlen = scnprintf(buffer, sizeof(buffer), "WCD938X_1_0\\n");
\t\tbreak;
\tdefault:
\t\tlen = scnprintf(buffer, sizeof(buffer), "VER_UNDEFINED\\n");
\t}""",
            ),
            (
                """\tswitch (priv->variant) {
\tcase WCD9380:
\t\tlen = snprintf(buffer, sizeof(buffer), "WCD9380\\n");
\t\tbreak;
\tcase WCD9385:
\t\tlen = snprintf(buffer, sizeof(buffer), "WCD9385\\n");
\t\tbreak;
\tdefault:
\t\tlen = snprintf(buffer, sizeof(buffer), "VER_UNDEFINED\\n");
\t}""",
                """\tswitch (priv->variant) {
\tcase WCD9380:
\t\tlen = scnprintf(buffer, sizeof(buffer), "WCD9380\\n");
\t\tbreak;
\tcase WCD9385:
\t\tlen = scnprintf(buffer, sizeof(buffer), "WCD9385\\n");
\t\tbreak;
\tdefault:
\t\tlen = scnprintf(buffer, sizeof(buffer), "VER_UNDEFINED\\n");
\t}""",
            ),
            (
                """\tpriv = snd_soc_component_get_drvdata(component);
\tif (priv->entry) {
\t\tdev_dbg(priv->dev,
\t\t\t"%s:wcd938x module already created\\n", __func__);
\t\treturn 0;
\t}
\tcard = component->card;

\tpriv->entry = snd_info_create_module_entry(codec_root->module,
\t\t\t\t\t     "wcd938x", codec_root);
\tif (!priv->entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wcd938x entry\\n",
\t\t\t__func__);
\t\treturn -ENOMEM;
\t}
\tpriv->entry->mode = S_IFDIR | 0555;
\tif (snd_info_register(priv->entry) < 0) {
\t\tsnd_info_free_entry(priv->entry);
\t\treturn -ENOMEM;
\t}
\tversion_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "version",
\t\t\t\t\t\t   priv->entry);
\tif (!version_entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wcd938x version entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(priv->entry);
\t\treturn -ENOMEM;
\t}

\tversion_entry->private_data = priv;
\tversion_entry->size = WCD938X_VERSION_ENTRY_SIZE;
\tversion_entry->content = SNDRV_INFO_CONTENT_DATA;
\tversion_entry->c.ops = &wcd938x_info_ops;

\tif (snd_info_register(version_entry) < 0) {
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(priv->entry);
\t\treturn -ENOMEM;
\t}
\tpriv->version_entry = version_entry;

\tvariant_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "variant",
\t\t\t\t\t\t   priv->entry);
\tif (!variant_entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wcd938x variant entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(priv->entry);
\t\treturn -ENOMEM;
\t}

\tvariant_entry->private_data = priv;
\tvariant_entry->size = WCD938X_VARIANT_ENTRY_SIZE;
\tvariant_entry->content = SNDRV_INFO_CONTENT_DATA;
\tvariant_entry->c.ops = &wcd938x_variant_ops;

\tif (snd_info_register(variant_entry) < 0) {
\t\tsnd_info_free_entry(variant_entry);
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(priv->entry);
\t\treturn -ENOMEM;
\t}""",
                """\tpriv = snd_soc_component_get_drvdata(component);
\tif (!priv || !component->card || !component->card->snd_card)
\t\treturn -EINVAL;
\tif (priv->entry) {
\t\tdev_dbg(priv->dev,
\t\t\t"%s:wcd938x module already created\\n", __func__);
\t\treturn 0;
\t}
\tcard = component->card;

\tpriv->entry = snd_info_create_module_entry(codec_root->module,
\t\t\t\t\t     "wcd938x", codec_root);
\tif (!priv->entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wcd938x entry\\n",
\t\t\t__func__);
\t\treturn -ENOMEM;
\t}
\tpriv->entry->mode = S_IFDIR | 0555;
\tif (snd_info_register(priv->entry) < 0) {
\t\tsnd_info_free_entry(priv->entry);
\t\tpriv->entry = NULL;
\t\treturn -ENOMEM;
\t}
\tversion_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "version",
\t\t\t\t\t\t   priv->entry);
\tif (!version_entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wcd938x version entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(priv->entry);
\t\tpriv->entry = NULL;
\t\treturn -ENOMEM;
\t}

\tversion_entry->private_data = priv;
\tversion_entry->size = WCD938X_VERSION_ENTRY_SIZE;
\tversion_entry->content = SNDRV_INFO_CONTENT_DATA;
\tversion_entry->c.ops = &wcd938x_info_ops;

\tif (snd_info_register(version_entry) < 0) {
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(priv->entry);
\t\tpriv->entry = NULL;
\t\treturn -ENOMEM;
\t}
\tpriv->version_entry = version_entry;

\tvariant_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "variant",
\t\t\t\t\t\t   priv->entry);
\tif (!variant_entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wcd938x variant entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(version_entry);
\t\tpriv->version_entry = NULL;
\t\tsnd_info_free_entry(priv->entry);
\t\tpriv->entry = NULL;
\t\treturn -ENOMEM;
\t}

\tvariant_entry->private_data = priv;
\tvariant_entry->size = WCD938X_VARIANT_ENTRY_SIZE;
\tvariant_entry->content = SNDRV_INFO_CONTENT_DATA;
\tvariant_entry->c.ops = &wcd938x_variant_ops;

\tif (snd_info_register(variant_entry) < 0) {
\t\tsnd_info_free_entry(variant_entry);
\t\tsnd_info_free_entry(version_entry);
\t\tpriv->version_entry = NULL;
\t\tsnd_info_free_entry(priv->entry);
\t\tpriv->entry = NULL;
\t\treturn -ENOMEM;
\t}""",
            ),
            (
                """\t\tif (ret < 0) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: Failed to add snd ctrls for variant: %d\\n",
\t\t\t\t__func__, wcd938x->variant);
\t\t\tgoto err_hwdep;
\t\t}
\t}
\tif (wcd938x->variant == WCD9385) {
\t\tret = snd_soc_add_component_controls(component, wcd9385_snd_controls,
\t\t\t\t\tARRAY_SIZE(wcd9385_snd_controls));
\t\tif (ret < 0) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: Failed to add snd ctrls for variant: %d\\n",
\t\t\t\t__func__, wcd938x->variant);
\t\t\tgoto err_hwdep;
\t\t}
\t}
\twcd938x->version = WCD938X_VERSION_1_0;
       /* Register event notifier */
\twcd938x->nblock.notifier_call = wcd938x_event_notify;
\tif (wcd938x->register_notifier) {
\t\tret = wcd938x->register_notifier(wcd938x->handle,
\t\t\t\t\t\t&wcd938x->nblock,
\t\t\t\t\t\ttrue);
\t\tif (ret) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: Failed to register notifier %d\\n",
\t\t\t\t__func__, ret);
\t\t\treturn ret;
\t\t}
\t}
\treturn ret;

err_hwdep:
\twcd938x->fw_data = NULL;

err:
\treturn ret;
}

static void wcd938x_soc_codec_remove(struct snd_soc_component *component)
{
\tstruct wcd938x_priv *wcd938x = snd_soc_component_get_drvdata(component);

\tif (!wcd938x) {
\t\tdev_err(component->dev, "%s: wcd938x is already NULL\\n",
\t\t\t__func__);
\t\treturn;
\t}
\tif (wcd938x->register_notifier)
\t\twcd938x->register_notifier(wcd938x->handle,
\t\t\t\t\t\t&wcd938x->nblock,
\t\t\t\t\t\tfalse);
\twcd938x_mbhc_deinit(component);
}""",
                """\t\tif (ret < 0) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: Failed to add snd ctrls for variant: %d\\n",
\t\t\t\t__func__, wcd938x->variant);
\t\t\tgoto err_mbhc;
\t\t}
\t}
\tif (wcd938x->variant == WCD9385) {
\t\tret = snd_soc_add_component_controls(component, wcd9385_snd_controls,
\t\t\t\t\tARRAY_SIZE(wcd9385_snd_controls));
\t\tif (ret < 0) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: Failed to add snd ctrls for variant: %d\\n",
\t\t\t\t__func__, wcd938x->variant);
\t\t\tgoto err_mbhc;
\t\t}
\t}
\twcd938x->version = WCD938X_VERSION_1_0;
       /* Register event notifier */
\twcd938x->nblock.notifier_call = wcd938x_event_notify;
\tif (wcd938x->register_notifier) {
\t\tret = wcd938x->register_notifier(wcd938x->handle,
\t\t\t\t\t\t&wcd938x->nblock,
\t\t\t\t\t\ttrue);
\t\tif (ret) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: Failed to register notifier %d\\n",
\t\t\t\t__func__, ret);
\t\t\tgoto err_mbhc;
\t\t}
\t}
\treturn ret;

err_mbhc:
\twcd938x_mbhc_deinit(component);
err_hwdep:
\twcd938x->fw_data = NULL;
\twcd938x->component = NULL;

err:
\treturn ret;
}

static void wcd938x_soc_codec_remove(struct snd_soc_component *component)
{
\tstruct wcd938x_priv *wcd938x = snd_soc_component_get_drvdata(component);

\tif (!wcd938x) {
\t\tdev_err(component->dev, "%s: wcd938x is already NULL\\n",
\t\t\t__func__);
\t\treturn;
\t}
\tif (wcd938x->register_notifier)
\t\twcd938x->register_notifier(wcd938x->handle,
\t\t\t\t\t\t&wcd938x->nblock,
\t\t\t\t\t\tfalse);
\twcd938x_mbhc_deinit(component);
\twcd938x->component = NULL;
}""",
            ),
            (
                """\tif (!pdata->rst_np) {
\t\tdev_err(dev, "%s: Looking up %s property in node %s failed\\n",
\t\t\t\t__func__, "qcom,wcd-rst-gpio-node",
\t\t\t\tdev->of_node->full_name);
\t\treturn NULL;
\t}

\t/* Parse power supplies */
\tmsm_cdc_get_power_supplies(dev, &pdata->regulator,
\t\t\t\t   &pdata->num_supplies);
\tif (!pdata->regulator || (pdata->num_supplies <= 0)) {
\t\tdev_err(dev, "%s: no power supplies defined for codec\\n",
\t\t\t__func__);
\t\treturn NULL;
\t}""",
                """\tif (!pdata->rst_np) {
\t\tdev_err(dev, "%s: Looking up %s property in node %s failed\\n",
\t\t\t\t__func__, "qcom,wcd-rst-gpio-node",
\t\t\t\tdev->of_node->full_name);
\t\tdevm_kfree(dev, pdata);
\t\treturn NULL;
\t}

\t/* Parse power supplies */
\tmsm_cdc_get_power_supplies(dev, &pdata->regulator,
\t\t\t\t   &pdata->num_supplies);
\tif (!pdata->regulator || (pdata->num_supplies <= 0)) {
\t\tdev_err(dev, "%s: no power supplies defined for codec\\n",
\t\t\t__func__);
\t\tof_node_put(pdata->rst_np);
\t\tdevm_kfree(dev, pdata);
\t\treturn NULL;
\t}""",
            ),
            (
                """static int wcd938x_bind(struct device *dev)
{
\tint ret = 0, i = 0;
\tstruct wcd938x_pdata *pdata = dev_get_platdata(dev);
\tstruct wcd938x_priv *wcd938x = dev_get_drvdata(dev);

\t/*""",
                """static int wcd938x_bind(struct device *dev)
{
\tint ret = 0, i = 0;
\tstruct wcd938x_pdata *pdata = dev_get_platdata(dev);
\tstruct wcd938x_priv *wcd938x = dev_get_drvdata(dev);

\tif (!pdata || !wcd938x)
\t\treturn -EINVAL;

\t/*""",
            ),
            (
                """\twcd938x->regmap = devm_regmap_init_swr(wcd938x->tx_swr_dev,
\t\t\t\t\t       &wcd938x_regmap_config);
\tif (!wcd938x->regmap) {
\t\tdev_err(dev, "%s: Regmap init failed\\n",
\t\t\t\t__func__);
\t\tgoto err;
\t}""",
                """\twcd938x->regmap = devm_regmap_init_swr(wcd938x->tx_swr_dev,
\t\t\t\t\t       &wcd938x_regmap_config);
\tif (IS_ERR_OR_NULL(wcd938x->regmap)) {
\t\tret = wcd938x->regmap ? PTR_ERR(wcd938x->regmap) : -EINVAL;
\t\twcd938x->regmap = NULL;
\t\tdev_err(dev, "%s: Regmap init failed %d\\n",
\t\t\t\t__func__, ret);
\t\tgoto err;
\t}""",
            ),
            (
                """\tret = snd_soc_register_component(dev, &soc_codec_dev_wcd938x,
\t\t\t\t\twcd938x_dai, ARRAY_SIZE(wcd938x_dai));
\tif (ret) {
\t\tdev_err(dev, "%s: Codec registration failed\\n",
\t\t\t\t__func__);
\t\tgoto err_irq;
\t}
\twcd938x->dev_up = true;

\treturn ret;
err_irq:
\twcd_irq_exit(&wcd938x->irq_info, wcd938x->virq);
err:
\tcomponent_unbind_all(dev, wcd938x);
\treturn ret;
}

static void wcd938x_unbind(struct device *dev)
{
\tstruct wcd938x_priv *wcd938x = dev_get_drvdata(dev);

\twcd_free_irq(&wcd938x->irq_info, WCD938X_IRQ_HPHR_PDM_WD_INT, NULL);
\twcd_free_irq(&wcd938x->irq_info, WCD938X_IRQ_HPHL_PDM_WD_INT, NULL);
\twcd_free_irq(&wcd938x->irq_info, WCD938X_IRQ_AUX_PDM_WD_INT, NULL);
\twcd_irq_exit(&wcd938x->irq_info, wcd938x->virq);
\tsnd_soc_unregister_component(dev);
\tcomponent_unbind_all(dev, wcd938x);
}""",
                """\tret = snd_soc_register_component(dev, &soc_codec_dev_wcd938x,
\t\t\t\t\twcd938x_dai, ARRAY_SIZE(wcd938x_dai));
\tif (ret) {
\t\tdev_err(dev, "%s: Codec registration failed\\n",
\t\t\t\t__func__);
\t\tgoto err_wd_irq;
\t}
\twcd938x->dev_up = true;

\treturn ret;
err_wd_irq:
\twcd_free_irq(&wcd938x->irq_info, WCD938X_IRQ_HPHR_PDM_WD_INT, NULL);
\twcd_free_irq(&wcd938x->irq_info, WCD938X_IRQ_HPHL_PDM_WD_INT, NULL);
\twcd_free_irq(&wcd938x->irq_info, WCD938X_IRQ_AUX_PDM_WD_INT, NULL);
err_irq:
\tif (wcd938x->tx_swr_dev)
\t\twcd938x->tx_swr_dev->slave_irq = NULL;
\twcd_irq_exit(&wcd938x->irq_info, wcd938x->virq);
\twcd938x->virq = NULL;
err:
\tcomponent_unbind_all(dev, wcd938x);
\treturn ret;
}

static void wcd938x_unbind(struct device *dev)
{
\tstruct wcd938x_priv *wcd938x = dev_get_drvdata(dev);

\tif (!wcd938x)
\t\treturn;

\twcd938x->dev_up = false;
\tsnd_soc_unregister_component(dev);
\twcd_free_irq(&wcd938x->irq_info, WCD938X_IRQ_HPHR_PDM_WD_INT, NULL);
\twcd_free_irq(&wcd938x->irq_info, WCD938X_IRQ_HPHL_PDM_WD_INT, NULL);
\twcd_free_irq(&wcd938x->irq_info, WCD938X_IRQ_AUX_PDM_WD_INT, NULL);
\tif (wcd938x->tx_swr_dev)
\t\twcd938x->tx_swr_dev->slave_irq = NULL;
\twcd_irq_exit(&wcd938x->irq_info, wcd938x->virq);
\twcd938x->virq = NULL;
\tcomponent_unbind_all(dev, wcd938x);
}""",
            ),
            (
                """\tif (!rx_node) {
\t\tdev_err(dev, "%s: Rx-slave node not defined\\n", __func__);
\t\treturn -ENODEV;
\t}
\tof_node_get(rx_node);
\tcomponent_match_add_release(dev, matchptr,
\t\t\twcd938x_release_of,
\t\t\twcd938x_compare_of,
\t\t\trx_node);

\ttx_node = of_parse_phandle(np, "qcom,tx-slave", 0);
\tif (!tx_node) {
\t\tdev_err(dev, "%s: Tx-slave node not defined\\n", __func__);
\t\t\treturn -ENODEV;
\t}
\tof_node_get(tx_node);""",
                """\tif (!rx_node) {
\t\tdev_err(dev, "%s: Rx-slave node not defined\\n", __func__);
\t\treturn -ENODEV;
\t}
\tcomponent_match_add_release(dev, matchptr,
\t\t\twcd938x_release_of,
\t\t\twcd938x_compare_of,
\t\t\trx_node);

\ttx_node = of_parse_phandle(np, "qcom,tx-slave", 0);
\tif (!tx_node) {
\t\tdev_err(dev, "%s: Tx-slave node not defined\\n", __func__);
\t\treturn -ENODEV;
\t}""",
            ),
            (
                """\tret = msm_cdc_init_supplies(dev, &wcd938x->supplies,
\t\t\t\t    pdata->regulator, pdata->num_supplies);
\tif (!wcd938x->supplies) {
\t\tdev_err(dev, "%s: Cannot init wcd supplies\\n",
\t\t\t__func__);
\t\treturn ret;
\t}

\tplat_data = dev_get_platdata(dev->parent);
\tif (!plat_data) {
\t\tdev_err(dev, "%s: platform data from parent is NULL\\n",
\t\t\t__func__);
\t\treturn -EINVAL;
\t}
\twcd938x->handle = (void *)plat_data->handle;
\tif (!wcd938x->handle) {
\t\tdev_err(dev, "%s: handle is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\twcd938x->update_wcd_event = plat_data->update_wcd_event;
\tif (!wcd938x->update_wcd_event) {
\t\tdev_err(dev, "%s: update_wcd_event api is null!\\n",
\t\t\t__func__);
\t\treturn -EINVAL;
\t}
\twcd938x->register_notifier = plat_data->register_notifier;
\tif (!wcd938x->register_notifier) {
\t\tdev_err(dev, "%s: register_notifier api is null!\\n",
\t\t\t__func__);
\t\treturn -EINVAL;
\t}

\tret = msm_cdc_enable_static_supplies(&pdev->dev, wcd938x->supplies,
\t\t\t\t\t     pdata->regulator,
\t\t\t\t\t     pdata->num_supplies);
\tif (ret) {
\t\tdev_err(dev, "%s: wcd static supply enable failed!\\n",
\t\t\t__func__);
\t\treturn ret;
\t}

\tret = wcd938x_parse_port_mapping(dev, "qcom,rx_swr_ch_map",
\t\t\t\t\tCODEC_RX);
\tret |= wcd938x_parse_port_mapping(dev, "qcom,tx_swr_ch_map",
\t\t\t\t\tCODEC_TX);

\tif (ret) {
\t\tdev_err(dev, "Failed to read port mapping\\n");
\t\tgoto err;
\t}

\tmutex_init(&wcd938x->wakeup_lock);
\tmutex_init(&wcd938x->micb_lock);
\tret = wcd938x_add_slave_components(dev, &match);
\tif (ret)
\t\tgoto err_lock_init;

\twcd938x_reset(dev);

\twcd938x->wakeup = wcd938x_wakeup;

\treturn component_master_add_with_match(dev,
\t\t\t\t\t&wcd938x_comp_ops, match);

err_lock_init:
\tmutex_destroy(&wcd938x->micb_lock);
\tmutex_destroy(&wcd938x->wakeup_lock);
err:
\treturn ret;
}

static int wcd938x_remove(struct platform_device *pdev)
{
\tstruct wcd938x_priv *wcd938x = NULL;

\twcd938x = platform_get_drvdata(pdev);
\tcomponent_master_del(&pdev->dev, &wcd938x_comp_ops);
\tmutex_destroy(&wcd938x->micb_lock);
\tmutex_destroy(&wcd938x->wakeup_lock);
\tdev_set_drvdata(&pdev->dev, NULL);

\treturn 0;
}""",
                """\tret = msm_cdc_init_supplies(dev, &wcd938x->supplies,
\t\t\t\t    pdata->regulator, pdata->num_supplies);
\tif (!wcd938x->supplies) {
\t\tdev_err(dev, "%s: Cannot init wcd supplies\\n",
\t\t\t__func__);
\t\tret = ret ? ret : -EINVAL;
\t\tgoto err_pdata;
\t}

\tplat_data = dev_get_platdata(dev->parent);
\tif (!plat_data) {
\t\tdev_err(dev, "%s: platform data from parent is NULL\\n",
\t\t\t__func__);
\t\tret = -EINVAL;
\t\tgoto err_pdata;
\t}
\twcd938x->handle = (void *)plat_data->handle;
\tif (!wcd938x->handle) {
\t\tdev_err(dev, "%s: handle is NULL\\n", __func__);
\t\tret = -EINVAL;
\t\tgoto err_pdata;
\t}

\twcd938x->update_wcd_event = plat_data->update_wcd_event;
\tif (!wcd938x->update_wcd_event) {
\t\tdev_err(dev, "%s: update_wcd_event api is null!\\n",
\t\t\t__func__);
\t\tret = -EINVAL;
\t\tgoto err_pdata;
\t}
\twcd938x->register_notifier = plat_data->register_notifier;
\tif (!wcd938x->register_notifier) {
\t\tdev_err(dev, "%s: register_notifier api is null!\\n",
\t\t\t__func__);
\t\tret = -EINVAL;
\t\tgoto err_pdata;
\t}

\tret = msm_cdc_enable_static_supplies(&pdev->dev, wcd938x->supplies,
\t\t\t\t\t     pdata->regulator,
\t\t\t\t\t     pdata->num_supplies);
\tif (ret) {
\t\tdev_err(dev, "%s: wcd static supply enable failed!\\n",
\t\t\t__func__);
\t\tgoto err_pdata;
\t}

\tret = wcd938x_parse_port_mapping(dev, "qcom,rx_swr_ch_map",
\t\t\t\t\tCODEC_RX);
\tret |= wcd938x_parse_port_mapping(dev, "qcom,tx_swr_ch_map",
\t\t\t\t\tCODEC_TX);

\tif (ret) {
\t\tdev_err(dev, "Failed to read port mapping\\n");
\t\tgoto err;
\t}

\tBLOCKING_INIT_NOTIFIER_HEAD(&wcd938x->notifier);
\tmutex_init(&wcd938x->wakeup_lock);
\tmutex_init(&wcd938x->micb_lock);
\tret = wcd938x_add_slave_components(dev, &match);
\tif (ret)
\t\tgoto err_lock_init;

\twcd938x_reset(dev);

\twcd938x->wakeup = wcd938x_wakeup;

\tret = component_master_add_with_match(dev,
\t\t\t\t\t      &wcd938x_comp_ops, match);
\tif (ret)
\t\tgoto err_lock_init;

\treturn 0;

err_lock_init:
\tmutex_destroy(&wcd938x->micb_lock);
\tmutex_destroy(&wcd938x->wakeup_lock);
err:
\tmsm_cdc_disable_static_supplies(&pdev->dev, wcd938x->supplies,
\t\t\t\t\tpdata->regulator, pdata->num_supplies);
err_pdata:
\tdev->platform_data = NULL;
\tdev_set_drvdata(dev, NULL);
\tof_node_put(pdata->rst_np);
\tof_node_put(pdata->rx_slave);
\tof_node_put(pdata->tx_slave);
\treturn ret;
}

static int wcd938x_remove(struct platform_device *pdev)
{
\tstruct wcd938x_priv *wcd938x = NULL;
\tstruct wcd938x_pdata *pdata = NULL;

\twcd938x = platform_get_drvdata(pdev);
\tif (!wcd938x)
\t\treturn 0;

\tpdata = dev_get_platdata(&pdev->dev);
\tcomponent_master_del(&pdev->dev, &wcd938x_comp_ops);
\tif (pdata) {
\t\tmsm_cdc_disable_static_supplies(&pdev->dev, wcd938x->supplies,
\t\t\t\t\t\tpdata->regulator,
\t\t\t\t\t\tpdata->num_supplies);
\t\tof_node_put(pdata->rst_np);
\t\tof_node_put(pdata->rx_slave);
\t\tof_node_put(pdata->tx_slave);
\t}
\tmutex_destroy(&wcd938x->micb_lock);
\tmutex_destroy(&wcd938x->wakeup_lock);
\tpdev->dev.platform_data = NULL;
\tdev_set_drvdata(&pdev->dev, NULL);

\treturn 0;
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 13. techpack/audio/asoc/codecs/wcd9xxx-core-init.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcd9xxx-core-init.c",
        "COS17_R9_W1B_WCD9XXX_CORE_INIT_FIX",
        "wcd9xxx-core-init: rollback registered sub-drivers on partial init failure",
        [
            (
                """static int __init wcd9xxx_core_init(void)
{
\tint ret[NUM_DRIVERS_REG_RET] = {0};
\tint i = 0;

\tret[0] = msm_cdc_pinctrl_drv_init();
\tif (ret[0])
\t\tpr_err("%s: Failed init pinctrl drv: %d\\n", __func__, ret[0]);

\tret[1] = wcd9xxx_irq_drv_init();
\tif (ret[1])
\t\tpr_err("%s: Failed init irq drv: %d\\n", __func__, ret[1]);

\tret[2] = wcd9xxx_init();
\tif (ret[2])
\t\tpr_err("%s: Failed wcd core drv: %d\\n", __func__, ret[2]);

\tfor (i = 0; i < NUM_DRIVERS_REG_RET; i++) {
\t\tif (ret[i])
\t\t\treturn ret[i];
\t}

\treturn 0;
}""",
                """static int __init wcd9xxx_core_init(void)
{
\tint ret; /* COS17_R9_W1B_WCD9XXX_CORE_INIT_FIX */

\tret = msm_cdc_pinctrl_drv_init();
\tif (ret) {
\t\tpr_err("%s: Failed init pinctrl drv: %d\\n", __func__, ret);
\t\treturn ret;
\t}

\tret = wcd9xxx_irq_drv_init();
\tif (ret) {
\t\tpr_err("%s: Failed init irq drv: %d\\n", __func__, ret);
\t\tgoto err_irq;
\t}

\tret = wcd9xxx_init();
\tif (ret) {
\t\tpr_err("%s: Failed wcd core drv: %d\\n", __func__, ret);
\t\tgoto err_core;
\t}

\treturn 0;

err_core:
\twcd9xxx_irq_drv_exit();
err_irq:
\tmsm_cdc_pinctrl_drv_exit();
\treturn ret;
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 14. techpack/audio/asoc/codecs/wcdcal-hwdep.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wcdcal-hwdep.c",
        "COS17_R9_W1B_WCDCAL_HWDEP_FIX",
        "wcdcal-hwdep: fix NULL derefs, ioctl buffer race/locking, and partial-alloc cleanup",
        [
            (
                """struct firmware_cal *wcdcal_get_fw_cal(struct fw_info *fw_data,
\t\t\t\t\tenum wcd_cal_type type)
{
\tif (!fw_data) {
\t\tpr_err("%s: fw_data is NULL\\n", __func__);
\t\treturn NULL;
\t}
\tif (type >= WCD9XXX_MAX_CAL ||
\t\ttype < WCD9XXX_MIN_CAL) {
\t\tpr_err("%s: wrong cal type sent %d\\n", __func__, type);
\t\treturn NULL;
\t}
\tmutex_lock(&fw_data->lock);
\tif (!test_bit(WCDCAL_RECIEVED,
\t\t&fw_data->wcdcal_state[type])) {
\t\tpr_err("%s: cal not sent by userspace %d\\n",
\t\t\t__func__, type);
\t\tmutex_unlock(&fw_data->lock);
\t\treturn NULL;
\t}
\tmutex_unlock(&fw_data->lock);
\treturn fw_data->fw[type];
}""",
                """struct firmware_cal *wcdcal_get_fw_cal(struct fw_info *fw_data,
\t\t\t\t\tenum wcd_cal_type type)
{
\tstruct firmware_cal *cal; /* COS17_R9_W1B_WCDCAL_HWDEP_FIX */

\tif (!fw_data) {
\t\tpr_err("%s: fw_data is NULL\\n", __func__);
\t\treturn NULL;
\t}
\tif (type >= WCD9XXX_MAX_CAL ||
\t\ttype < WCD9XXX_MIN_CAL) {
\t\tpr_err("%s: wrong cal type sent %d\\n", __func__, type);
\t\treturn NULL;
\t}
\tmutex_lock(&fw_data->lock);
\tif (!test_bit(WCDCAL_RECIEVED,
\t\t&fw_data->wcdcal_state[type])) {
\t\tpr_err("%s: cal not sent by userspace %d\\n",
\t\t\t__func__, type);
\t\tmutex_unlock(&fw_data->lock);
\t\treturn NULL;
\t}
\tcal = fw_data->fw[type];
\tmutex_unlock(&fw_data->lock);
\treturn cal;
}""",
            ),
            (
                """static int wcdcal_hwdep_ioctl_shared(struct snd_hwdep *hw,
\t\t\tstruct wcdcal_ioctl_buffer fw_user)
{
\tstruct fw_info *fw_data = hw->private_data;
\tstruct firmware_cal **fw = fw_data->fw;
\tvoid *data;

\tif (fw_user.cal_type >= WCD9XXX_MAX_CAL ||
\t\tfw_user.cal_type < WCD9XXX_MIN_CAL) {
\t\tpr_err("%s: wrong cal type sent %d\\n",
\t\t\t\t__func__, fw_user.cal_type);
\t\treturn -EFAULT;
\t}
\tif (!test_bit(fw_user.cal_type, fw_data->cal_bit)) {
\t\tpr_err("%s: codec didn't set this %d!!\\n",
\t\t\t\t__func__, fw_user.cal_type);
\t\treturn -EFAULT;
\t}
\tif (fw_user.size > cal_size_info[fw_user.cal_type] ||
\t\tfw_user.size <= 0) {
\t\tpr_err("%s: incorrect firmware size %d for %s\\n",
\t\t\t__func__, fw_user.size,
\t\t\tcal_name_info[fw_user.cal_type]);
\t\treturn -EFAULT;
\t}
\tdata = fw[fw_user.cal_type]->data;
\tif (copy_from_user(data, fw_user.buffer, fw_user.size))
\t\treturn -EFAULT;
\tfw[fw_user.cal_type]->size = fw_user.size;
\tmutex_lock(&fw_data->lock);
\tset_bit(WCDCAL_RECIEVED, &fw_data->wcdcal_state[fw_user.cal_type]);
\tmutex_unlock(&fw_data->lock);
\treturn 0;
}""",
                """static int wcdcal_hwdep_ioctl_shared(struct snd_hwdep *hw,
\t\t\tstruct wcdcal_ioctl_buffer fw_user)
{
\tstruct fw_info *fw_data;
\tstruct firmware_cal **fw;
\tvoid *data;

\tif (!hw || !hw->private_data)
\t\treturn -EINVAL;
\tfw_data = hw->private_data;
\tfw = fw_data->fw;

\tif (fw_user.cal_type >= WCD9XXX_MAX_CAL ||
\t\tfw_user.cal_type < WCD9XXX_MIN_CAL) {
\t\tpr_err("%s: wrong cal type sent %d\\n",
\t\t\t\t__func__, fw_user.cal_type);
\t\treturn -EFAULT;
\t}
\tif (!test_bit(fw_user.cal_type, fw_data->cal_bit)) {
\t\tpr_err("%s: codec didn't set this %d!!\\n",
\t\t\t\t__func__, fw_user.cal_type);
\t\treturn -EFAULT;
\t}
\tif (!fw_user.buffer ||
\t    fw_user.size > (u32)cal_size_info[fw_user.cal_type] ||
\t    fw_user.size == 0) {
\t\tpr_err("%s: incorrect firmware size %u for %s\\n",
\t\t\t__func__, fw_user.size,
\t\t\tcal_name_info[fw_user.cal_type]);
\t\treturn -EFAULT;
\t}
\tmutex_lock(&fw_data->lock);
\tif (!fw[fw_user.cal_type] || !fw[fw_user.cal_type]->data) {
\t\tmutex_unlock(&fw_data->lock);
\t\treturn -EINVAL;
\t}
\tclear_bit(WCDCAL_RECIEVED, &fw_data->wcdcal_state[fw_user.cal_type]);
\tdata = fw[fw_user.cal_type]->data;
\tif (copy_from_user(data, fw_user.buffer, fw_user.size)) {
\t\tmutex_unlock(&fw_data->lock);
\t\treturn -EFAULT;
\t}
\tfw[fw_user.cal_type]->size = fw_user.size;
\tset_bit(WCDCAL_RECIEVED, &fw_data->wcdcal_state[fw_user.cal_type]);
\tmutex_unlock(&fw_data->lock);
\treturn 0;
}""",
            ),
            (
                """static int wcdcal_hwdep_release(struct snd_hwdep *hw, struct file *file)
{
\tstruct fw_info *fw_data = hw->private_data;

\tmutex_lock(&fw_data->lock);""",
                """static int wcdcal_hwdep_release(struct snd_hwdep *hw, struct file *file)
{
\tstruct fw_info *fw_data;

\tif (!hw || !hw->private_data)
\t\treturn -EINVAL;
\tfw_data = hw->private_data;

\tmutex_lock(&fw_data->lock);""",
            ),
            (
                """\tif (!fw_data || !component) {
\t\tpr_err("%s: wrong arguments passed\\n", __func__);
\t\treturn -EINVAL;
\t}""",
                """\tif (!fw_data || !component || !component->card ||
\t    !component->card->snd_card) {
\t\tpr_err("%s: wrong arguments passed\\n", __func__);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """exit:
\tfor_each_set_bit(cal_bit, fw_data->cal_bit, WCD9XXX_MAX_CAL) {
\t\tkfree(fw[cal_bit]->data);
\t\tfw[cal_bit]->data = NULL;
\t}""",
                """exit:
\tfor_each_set_bit(cal_bit, fw_data->cal_bit, WCD9XXX_MAX_CAL) {
\t\tif (fw[cal_bit]) {
\t\t\tkfree(fw[cal_bit]->data);
\t\t\tfw[cal_bit]->data = NULL;
\t\t}
\t}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 15. techpack/audio/asoc/codecs/wsa883x/wsa883x-regmap.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wsa883x/wsa883x-regmap.c",
        "COS17_R9_W1B_WSA883X_REGMAP_FIX",
        "wsa883x-regmap: enforce upper register bound to prevent OOB read on wsa883x_reg_access",
        [
            (
                """static bool wsa883x_readable_register(struct device *dev, unsigned int reg)
{
\tif (reg <= WSA883X_BASE)
\t\treturn 0;

\treturn wsa883x_reg_access[WSA883X_REG(reg)] & RD_REG;
}

static bool wsa883x_writeable_register(struct device *dev, unsigned int reg)
{
\tif (reg <= WSA883X_BASE)
\t\treturn 0;

\treturn wsa883x_reg_access[WSA883X_REG(reg)] & WR_REG;
}

static bool wsa883x_volatile_register(struct device *dev, unsigned int reg)
{
\tif (reg <= WSA883X_BASE)
\t\treturn 0;""",
                """static bool wsa883x_readable_register(struct device *dev, unsigned int reg)
{
\t/* COS17_R9_W1B_WSA883X_REGMAP_FIX */
\tif (reg <= WSA883X_BASE || reg >= WSA883X_NUM_REGISTERS)
\t\treturn 0;

\treturn wsa883x_reg_access[WSA883X_REG(reg)] & RD_REG;
}

static bool wsa883x_writeable_register(struct device *dev, unsigned int reg)
{
\tif (reg <= WSA883X_BASE || reg >= WSA883X_NUM_REGISTERS)
\t\treturn 0;

\treturn wsa883x_reg_access[WSA883X_REG(reg)] & WR_REG;
}

static bool wsa883x_volatile_register(struct device *dev, unsigned int reg)
{
\tif (reg <= WSA883X_BASE || reg >= WSA883X_NUM_REGISTERS)
\t\treturn 0;""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 16. techpack/audio/asoc/codecs/wsa883x/wsa883x.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/wsa883x/wsa883x.c",
        "COS17_R9_W1B_WSA883X_FIX",
        "wsa883x: fix wrong free_irq dev_id (UAF/WARN), missing wcd_irq_exit, early mutex_init, debugfs/kcontrol/probe/remove bugs",
        [
            (
                """static int wsa883x_handle_post_irq(void *data)
{
\tstruct wsa883x_priv *wsa883x = data;
\tu32 sts1 = 0, sts2 = 0;

\tregmap_read(wsa883x->regmap, WSA883X_INTR_STATUS0, &sts1);""",
                """static int wsa883x_handle_post_irq(void *data)
{
\tstruct wsa883x_priv *wsa883x = data;
\tu32 sts1 = 0, sts2 = 0;

\tif (!wsa883x || !wsa883x->swr_slave) /* COS17_R9_W1B_WSA883X_FIX */
\t\treturn IRQ_NONE;

\tregmap_read(wsa883x->regmap, WSA883X_INTR_STATUS0, &sts1);""",
            ),
            (
                """\t\tif (token) {
\t\t\tif ((token[1] == 'x') || (token[1] == 'X'))
\t\t\t\tbase = 16;""",
                """\t\tif (token) {
\t\t\tif (token[0] == '0' &&
\t\t\t    ((token[1] == 'x') || (token[1] == 'X')))
\t\t\t\tbase = 16;""",
            ),
            (
                """\tint i, reg_val, len;
\tssize_t total = 0;
\tchar tmp_buf[SWR_SLV_MAX_BUF_LEN];

\tif (!ubuf || !ppos)
\t\treturn 0;

\tfor (i = (((int) *ppos/BYTES_PER_LINE) + SWR_SLV_START_REG_ADDR);
\t\ti <= SWR_SLV_MAX_REG_ADDR; i++) {
\t\tif (!is_swr_slave_reg_readable(i))
\t\t\tcontinue;
\t\tswr_read(pdev, pdev->dev_num, i, &reg_val, 1);
\t\tlen = snprintf(tmp_buf, sizeof(tmp_buf), "0x%.3x: 0x%.2x\\n", i,
\t\t\t       (reg_val & 0xFF));""",
                """\tint i, reg_val = 0, len;
\tssize_t total = 0;
\tchar tmp_buf[SWR_SLV_MAX_BUF_LEN];

\tif (!ubuf || !ppos || !count)
\t\treturn 0;

\tfor (i = (((int) *ppos/BYTES_PER_LINE) + SWR_SLV_START_REG_ADDR);
\t\ti <= SWR_SLV_MAX_REG_ADDR; i++) {
\t\tif (!is_swr_slave_reg_readable(i))
\t\t\tcontinue;
\t\tswr_read(pdev, pdev->dev_num, i, &reg_val, 1);
\t\tlen = scnprintf(tmp_buf, sizeof(tmp_buf), "0x%.3x: 0x%.2x\\n", i,
\t\t\t\t(reg_val & 0xFF));""",
            ),
            (
                """\tsnprintf(lbuf, sizeof(lbuf), "0x%x\\n",
\t\t\t(wsa883x->read_data & 0xFF));""",
                """\tscnprintf(lbuf, sizeof(lbuf), "0x%x\\n",
\t\t\t(wsa883x->read_data & 0xFF));""",
            ),
            (
                """\tint rc = 0;
\tu32 param[5];
\tstruct swr_device *pdev = NULL;
\tstruct wsa883x_priv *wsa883x = NULL;""",
                """\tint rc = 0;
\tu32 param[5] = {0};
\tstruct swr_device *pdev = NULL;
\tstruct wsa883x_priv *wsa883x = NULL;""",
            ),
            (
                """\trc = get_parameters(lbuf, param, 1);
\tif (!((param[0] <= SWR_SLV_MAX_REG_ADDR) && (rc == 0)))
\t\treturn -EINVAL;
\tswr_read(pdev, pdev->dev_num, param[0], &wsa883x->read_data, 1);""",
                """\trc = get_parameters(lbuf, param, 1);
\tif ((rc != 0) || (param[0] > SWR_SLV_MAX_REG_ADDR))
\t\treturn -EINVAL;
\trc = swr_read(pdev, pdev->dev_num, param[0], &wsa883x->read_data, 1);""",
            ),
            (
                """\tint rc = 0;
\tu32 param[5];
\tstruct swr_device *pdev;

\tif (!file || !ppos || !ubuf)
\t\treturn -EINVAL;""",
                """\tint rc = 0;
\tu32 param[5] = {0};
\tstruct swr_device *pdev;

\tif (!cnt || !file || !ppos || !ubuf)
\t\treturn -EINVAL;""",
            ),
            (
                """\trc = get_parameters(lbuf, param, 2);
\tif (!((param[0] <= SWR_SLV_MAX_REG_ADDR) &&
\t\t(param[1] <= 0xFF) && (rc == 0)))
\t\treturn -EINVAL;
\tswr_write(pdev, pdev->dev_num, param[0], &param[1]);""",
                """\trc = get_parameters(lbuf, param, 2);
\tif ((rc != 0) || (param[0] > SWR_SLV_MAX_REG_ADDR) ||
\t    (param[1] > 0xFF))
\t\treturn -EINVAL;
\trc = swr_write(pdev, pdev->dev_num, param[0], &param[1]);""",
            ),
            (
                """\tdev_dbg(component->dev, "%s: ucontrol->value.integer.value[0]  = %ld\\n",
\t\t__func__, ucontrol->value.integer.value[0]);

\twsa883x->dev_mode =  ucontrol->value.integer.value[0];""",
                """\tif (ucontrol->value.integer.value[0] < 0 ||
\t    ucontrol->value.integer.value[0] >= ARRAY_SIZE(wsa_dev_mode_text))
\t\treturn -EINVAL;

\tdev_dbg(component->dev, "%s: ucontrol->value.integer.value[0]  = %ld\\n",
\t\t__func__, ucontrol->value.integer.value[0]);

\twsa883x->dev_mode =  ucontrol->value.integer.value[0];""",
            ),
            (
                """\tdev_dbg(component->dev, "%s: ucontrol->value.integer.value[0]  = %ld\\n",
\t\t__func__, ucontrol->value.integer.value[0]);

\twsa883x->pa_gain =  ucontrol->value.integer.value[0];""",
                """\tif (ucontrol->value.integer.value[0] < 0 ||
\t    ucontrol->value.integer.value[0] >= ARRAY_SIZE(wsa_pa_gain_text))
\t\treturn -EINVAL;

\tdev_dbg(component->dev, "%s: ucontrol->value.integer.value[0]  = %ld\\n",
\t\t__func__, ucontrol->value.integer.value[0]);

\twsa883x->pa_gain =  ucontrol->value.integer.value[0];""",
            ),
            (
                """\tswitch (wsa883x->version) {
\tcase WSA883X_VERSION_1_0:
\t\tlen = snprintf(buffer, sizeof(buffer), "WSA883X_1_0\\n");
\t\tbreak;
\tcase WSA883X_VERSION_1_1:
\t\tlen = snprintf(buffer, sizeof(buffer), "WSA883X_1_1\\n");
\t\tbreak;
\tdefault:
\t\tlen = snprintf(buffer, sizeof(buffer), "VER_UNDEFINED\\n");
\t\tbreak;
\t}""",
                """\tswitch (wsa883x->version) {
\tcase WSA883X_VERSION_1_0:
\t\tlen = scnprintf(buffer, sizeof(buffer), "WSA883X_1_0\\n");
\t\tbreak;
\tcase WSA883X_VERSION_1_1:
\t\tlen = scnprintf(buffer, sizeof(buffer), "WSA883X_1_1\\n");
\t\tbreak;
\tdefault:
\t\tlen = scnprintf(buffer, sizeof(buffer), "VER_UNDEFINED\\n");
\t\tbreak;
\t}""",
            ),
            (
                """\tswitch (wsa883x->variant) {
\tcase WSA8830:
\t\tlen = snprintf(buffer, sizeof(buffer), "WSA8830\\n");
\t\tbreak;
\tcase WSA8832:
\t\tlen = snprintf(buffer, sizeof(buffer), "WSA8832\\n");
\t\tbreak;
\tcase WSA8835:
\tcase WSA8835_V2:
\t\tlen = snprintf(buffer, sizeof(buffer), "WSA8835\\n");
\t\tbreak;
\tdefault:
\t\tlen = snprintf(buffer, sizeof(buffer), "UNDEFINED\\n");
\t\tbreak;
\t}""",
                """\tswitch (wsa883x->variant) {
\tcase WSA8830:
\t\tlen = scnprintf(buffer, sizeof(buffer), "WSA8830\\n");
\t\tbreak;
\tcase WSA8832:
\t\tlen = scnprintf(buffer, sizeof(buffer), "WSA8832\\n");
\t\tbreak;
\tcase WSA8835:
\tcase WSA8835_V2:
\t\tlen = scnprintf(buffer, sizeof(buffer), "WSA8835\\n");
\t\tbreak;
\tdefault:
\t\tlen = scnprintf(buffer, sizeof(buffer), "UNDEFINED\\n");
\t\tbreak;
\t}""",
            ),
            (
                """\twsa883x = snd_soc_component_get_drvdata(component);
\tif (wsa883x->entry) {
\t\tdev_dbg(wsa883x->dev,
\t\t\t"%s:wsa883x module already created\\n", __func__);
\t\treturn 0;
\t}
\tcard = component->card;

\tsnprintf(name, sizeof(name), "%s.%llx", "wsa883x",
\t\t wsa883x->swr_slave->addr);

\twsa883x->entry = snd_info_create_module_entry(codec_root->module,
\t\t\t\t\t\t(const char *)name,
\t\t\t\t\t\tcodec_root);
\tif (!wsa883x->entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wsa883x entry\\n",
\t\t\t__func__);
\t\treturn -ENOMEM;
\t}
\twsa883x->entry->mode = S_IFDIR | 0555;
\tif (snd_info_register(wsa883x->entry) < 0) {
\t\tsnd_info_free_entry(wsa883x->entry);
\t\treturn -ENOMEM;
\t}

\tversion_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "version",
\t\t\t\t\t\t   wsa883x->entry);
\tif (!version_entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wsa883x version entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(wsa883x->entry);
\t\treturn -ENOMEM;
\t}

\tversion_entry->private_data = wsa883x;
\tversion_entry->size = WSA883X_VERSION_ENTRY_SIZE;
\tversion_entry->content = SNDRV_INFO_CONTENT_DATA;
\tversion_entry->c.ops = &wsa883x_codec_info_ops;

\tif (snd_info_register(version_entry) < 0) {
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(wsa883x->entry);
\t\treturn -ENOMEM;
\t}
\twsa883x->version_entry = version_entry;

\tvariant_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "variant",
\t\t\t\t\t\t   wsa883x->entry);
\tif (!variant_entry) {
\t\tdev_dbg(component->dev,
\t\t\t"%s: failed to create wsa883x variant entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(wsa883x->entry);
\t\treturn -ENOMEM;
\t}

\tvariant_entry->private_data = wsa883x;
\tvariant_entry->size = WSA883X_VARIANT_ENTRY_SIZE;
\tvariant_entry->content = SNDRV_INFO_CONTENT_DATA;
\tvariant_entry->c.ops = &wsa883x_variant_ops;

\tif (snd_info_register(variant_entry) < 0) {
\t\tsnd_info_free_entry(variant_entry);
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(wsa883x->entry);
\t\treturn -ENOMEM;
\t}""",
                """\twsa883x = snd_soc_component_get_drvdata(component);
\tif (!wsa883x || !component->card || !component->card->snd_card ||
\t    !wsa883x->swr_slave)
\t\treturn -EINVAL;
\tif (wsa883x->entry) {
\t\tdev_dbg(wsa883x->dev,
\t\t\t"%s:wsa883x module already created\\n", __func__);
\t\treturn 0;
\t}
\tcard = component->card;

\tscnprintf(name, sizeof(name), "%s.%llx", "wsa883x",
\t\t  wsa883x->swr_slave->addr);

\twsa883x->entry = snd_info_create_module_entry(codec_root->module,
\t\t\t\t\t\t(const char *)name,
\t\t\t\t\t\tcodec_root);
\tif (!wsa883x->entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wsa883x entry\\n",
\t\t\t__func__);
\t\treturn -ENOMEM;
\t}
\twsa883x->entry->mode = S_IFDIR | 0555;
\tif (snd_info_register(wsa883x->entry) < 0) {
\t\tsnd_info_free_entry(wsa883x->entry);
\t\twsa883x->entry = NULL;
\t\treturn -ENOMEM;
\t}

\tversion_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "version",
\t\t\t\t\t\t   wsa883x->entry);
\tif (!version_entry) {
\t\tdev_dbg(component->dev, "%s: failed to create wsa883x version entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(wsa883x->entry);
\t\twsa883x->entry = NULL;
\t\treturn -ENOMEM;
\t}

\tversion_entry->private_data = wsa883x;
\tversion_entry->size = WSA883X_VERSION_ENTRY_SIZE;
\tversion_entry->content = SNDRV_INFO_CONTENT_DATA;
\tversion_entry->c.ops = &wsa883x_codec_info_ops;

\tif (snd_info_register(version_entry) < 0) {
\t\tsnd_info_free_entry(version_entry);
\t\tsnd_info_free_entry(wsa883x->entry);
\t\twsa883x->entry = NULL;
\t\treturn -ENOMEM;
\t}
\twsa883x->version_entry = version_entry;

\tvariant_entry = snd_info_create_card_entry(card->snd_card,
\t\t\t\t\t\t   "variant",
\t\t\t\t\t\t   wsa883x->entry);
\tif (!variant_entry) {
\t\tdev_dbg(component->dev,
\t\t\t"%s: failed to create wsa883x variant entry\\n",
\t\t\t__func__);
\t\tsnd_info_free_entry(version_entry);
\t\twsa883x->version_entry = NULL;
\t\tsnd_info_free_entry(wsa883x->entry);
\t\twsa883x->entry = NULL;
\t\treturn -ENOMEM;
\t}

\tvariant_entry->private_data = wsa883x;
\tvariant_entry->size = WSA883X_VARIANT_ENTRY_SIZE;
\tvariant_entry->content = SNDRV_INFO_CONTENT_DATA;
\tvariant_entry->c.ops = &wsa883x_variant_ops;

\tif (snd_info_register(variant_entry) < 0) {
\t\tsnd_info_free_entry(variant_entry);
\t\tsnd_info_free_entry(version_entry);
\t\twsa883x->version_entry = NULL;
\t\tsnd_info_free_entry(wsa883x->entry);
\t\twsa883x->entry = NULL;
\t\treturn -ENOMEM;
\t}""",
            ),
            (
                """\twsa883x = snd_soc_component_get_drvdata(component);
\tif (!wsa883x) {
\t\tpr_err("%s: wsa883x component is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\treturn wsa883x->swr_slave->dev_num;""",
                """\twsa883x = snd_soc_component_get_drvdata(component);
\tif (!wsa883x || !wsa883x->swr_slave) {
\t\tpr_err("%s: wsa883x component is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\treturn wsa883x->swr_slave->dev_num;""",
            ),
            (
                """static int wsa883x_set_port(struct snd_soc_component *component, int port_idx,
\t\t\tu8 *port_id, u8 *num_ch, u8 *ch_mask, u32 *ch_rate,
\t\t\tu8 *port_type)
{
\tstruct wsa883x_priv *wsa883x = snd_soc_component_get_drvdata(component);

\t*port_id = wsa883x->port[port_idx].port_id;""",
                """static int wsa883x_set_port(struct snd_soc_component *component, int port_idx,
\t\t\tu8 *port_id, u8 *num_ch, u8 *ch_mask, u32 *ch_rate,
\t\t\tu8 *port_type)
{
\tstruct wsa883x_priv *wsa883x = snd_soc_component_get_drvdata(component);

\tif (!wsa883x || port_idx < 0 || port_idx >= WSA883X_MAX_SWR_PORTS)
\t\treturn -EINVAL;

\t*port_id = wsa883x->port[port_idx].port_id;""",
            ),
            (
                """static int wsa883x_spkr_event(struct snd_soc_dapm_widget *w,
\t\t\tstruct snd_kcontrol *kcontrol, int event)
{
\tstruct snd_soc_component *component =
\t\t\tsnd_soc_dapm_to_component(w->dapm);
\tstruct wsa883x_priv *wsa883x = snd_soc_component_get_drvdata(component);

\tdev_dbg(component->dev, "%s: %s %d\\n", __func__, w->name, event);""",
                """static int wsa883x_spkr_event(struct snd_soc_dapm_widget *w,
\t\t\tstruct snd_kcontrol *kcontrol, int event)
{
\tstruct snd_soc_component *component =
\t\t\tsnd_soc_dapm_to_component(w->dapm);
\tstruct wsa883x_priv *wsa883x = snd_soc_component_get_drvdata(component);

\tif (!wsa883x)
\t\treturn -EINVAL;

\tdev_dbg(component->dev, "%s: %s %d\\n", __func__, w->name, event);""",
            ),
            (
                """int wsa883x_set_channel_map(struct snd_soc_component *component, u8 *port,
\t\t\t    u8 num_port, unsigned int *ch_mask,
\t\t\t    unsigned int *ch_rate, u8 *port_type)
{
\tstruct wsa883x_priv *wsa883x = snd_soc_component_get_drvdata(component);
\tint i;

\tif (!port || !ch_mask || !ch_rate ||
\t\t(num_port > WSA883X_MAX_SWR_PORTS)) {""",
                """int wsa883x_set_channel_map(struct snd_soc_component *component, u8 *port,
\t\t\t    u8 num_port, unsigned int *ch_mask,
\t\t\t    unsigned int *ch_rate, u8 *port_type)
{
\tstruct wsa883x_priv *wsa883x;
\tint i;

\tif (!component)
\t\treturn -EINVAL;

\twsa883x = snd_soc_component_get_drvdata(component);
\tif (!wsa883x)
\t\treturn -EINVAL;

\tif (!port || !ch_mask || !ch_rate ||
\t\t(num_port > WSA883X_MAX_SWR_PORTS)) {""",
            ),
            (
                """\tsnd_soc_component_exit_regmap(component);

\treturn;
}""",
                """\tsnd_soc_component_exit_regmap(component);
\twsa883x->component = NULL;

\treturn;
}""",
            ),
            (
                """static int wsa883x_swr_reset(struct wsa883x_priv *wsa883x)
{
\tu8 retry = WSA883X_NUM_RETRY;
\tu8 devnum = 0;
\tstruct swr_device *pdev;

\tpdev = wsa883x->swr_slave;
\twhile (swr_get_logical_dev_num(pdev, pdev->addr, &devnum) && retry--) {
\t\t/* Retry after 1 msec delay */
\t\tusleep_range(1000, 1100);
\t}
\tpdev->dev_num = devnum;
\twsa883x_regcache_sync(wsa883x);

\treturn 0;
}""",
                """static int wsa883x_swr_reset(struct wsa883x_priv *wsa883x)
{
\tu8 retry = WSA883X_NUM_RETRY;
\tu8 devnum = 0;
\tint ret;
\tstruct swr_device *pdev;

\tpdev = wsa883x->swr_slave;
\tret = swr_get_logical_dev_num(pdev, pdev->addr, &devnum);
\twhile (ret && retry--) {
\t\t/* Retry after 1 msec delay */
\t\tusleep_range(1000, 1100);
\t\tret = swr_get_logical_dev_num(pdev, pdev->addr, &devnum);
\t}
\tif (ret) {
\t\tdev_err(wsa883x->dev, "%s: failed to get devnum: %d\\n",
\t\t\t__func__, ret);
\t\treturn ret;
\t}
\tpdev->dev_num = devnum;
\twsa883x_regcache_sync(wsa883x);

\treturn 0;
}""",
            ),
            (
                """\tcase BOLERO_SLV_EVT_PA_OFF_PRE_SSR:
\t\tif (test_bit(SPKR_STATUS, &wsa883x->status_mask))
\t\t\tsnd_soc_component_update_bits(wsa883x->component,
\t\t\t\t\t\tWSA883X_PA_FSM_CTL,
\t\t\t\t\t\t0x01, 0x00);
\t\twsa883x_swr_down(wsa883x);
\t\tbreak;""",
                """\tcase BOLERO_SLV_EVT_PA_OFF_PRE_SSR:
\t\tif (wsa883x->component &&
\t\t    test_bit(SPKR_STATUS, &wsa883x->status_mask))
\t\t\tsnd_soc_component_update_bits(wsa883x->component,
\t\t\t\t\t\tWSA883X_PA_FSM_CTL,
\t\t\t\t\t\t0x01, 0x00);
\t\twsa883x_swr_down(wsa883x);
\t\tbreak;""",
            ),
            (
                """\tcase BOLERO_SLV_EVT_PA_ON_POST_FSCLK:
\t\tif (test_bit(SPKR_STATUS, &wsa883x->status_mask)) {""",
                """\tcase BOLERO_SLV_EVT_PA_ON_POST_FSCLK:
\t\tif (wsa883x->component &&
\t\t    test_bit(SPKR_STATUS, &wsa883x->status_mask)) {""",
            ),
            (
                """\tif (!priv->supplies) {
\t\tdev_err(dev, "%s: Cannot init wsa supplies\\n",
\t\t\t__func__);
\t\treturn ret;
\t}""",
                """\tif (!priv->supplies) {
\t\tdev_err(dev, "%s: Cannot init wsa supplies\\n",
\t\t\t__func__);
\t\treturn ret ? ret : -EINVAL;
\t}""",
            ),
            (
                """\twsa883x = devm_kzalloc(&pdev->dev, sizeof(struct wsa883x_priv),
\t\t\t    GFP_KERNEL);
\tif (!wsa883x)
\t\treturn -ENOMEM;

\twsa883x_sub_regmap_irq_chip = devm_kzalloc(&pdev->dev, sizeof(struct regmap_irq_chip),
\t\t\tGFP_KERNEL);
\tif (!wsa883x_sub_regmap_irq_chip)
\t\treturn -ENOMEM;
\tmemcpy(wsa883x_sub_regmap_irq_chip, &wsa883x_regmap_irq_chip,
\t\tsizeof(struct regmap_irq_chip));

\tret = wsa883x_enable_supplies(&pdev->dev, wsa883x);
\tif (ret) {
\t\tret = -EPROBE_DEFER;
\t\tgoto err;
\t}

\twsa883x->wsa_rst_np = of_parse_phandle(pdev->dev.of_node,
\t\t\t\t\t     "qcom,spkr-sd-n-node", 0);
\tif (!wsa883x->wsa_rst_np) {
\t\tdev_dbg(&pdev->dev, "%s: pinctrl not defined\\n", __func__);
\t\tgoto err;
\t}
\tswr_set_dev_data(pdev, wsa883x);
\twsa883x->swr_slave = pdev;
\twsa883x->dev = &pdev->dev;
\tpin_state_current = msm_cdc_pinctrl_get_state(wsa883x->wsa_rst_np);
\twsa883x_gpio_ctrl(wsa883x, true);
\t/*
\t * Add 5msec delay to provide sufficient time for
\t * soundwire auto enumeration of slave devices as
\t * as per HW requirement.
\t */
\tusleep_range(5000, 5010);
\tret = swr_get_logical_dev_num(pdev, pdev->addr, &devnum);
\tif (ret) {
\t\tdev_dbg(&pdev->dev,
\t\t\t"%s get devnum %d for dev addr %lx failed\\n",
\t\t\t__func__, devnum, pdev->addr);
\t\tret = -EPROBE_DEFER;
\t\tgoto err;
\t}
\tpdev->dev_num = devnum;

\twsa883x->regmap = devm_regmap_init_swr(pdev,
\t\t\t\t\t       &wsa883x_regmap_config);
\tif (IS_ERR(wsa883x->regmap)) {
\t\tret = PTR_ERR(wsa883x->regmap);
\t\tdev_err(&pdev->dev, "%s: regmap_init failed %d\\n",
\t\t\t__func__, ret);
\t\tgoto dev_err;
\t}""",
                """\twsa883x = devm_kzalloc(&pdev->dev, sizeof(struct wsa883x_priv),
\t\t\t    GFP_KERNEL);
\tif (!wsa883x)
\t\treturn -ENOMEM;

\tmutex_init(&wsa883x->res_lock);

\twsa883x_sub_regmap_irq_chip = devm_kzalloc(&pdev->dev, sizeof(struct regmap_irq_chip),
\t\t\tGFP_KERNEL);
\tif (!wsa883x_sub_regmap_irq_chip) {
\t\tmutex_destroy(&wsa883x->res_lock);
\t\treturn -ENOMEM;
\t}
\tmemcpy(wsa883x_sub_regmap_irq_chip, &wsa883x_regmap_irq_chip,
\t\tsizeof(struct regmap_irq_chip));

\tret = wsa883x_enable_supplies(&pdev->dev, wsa883x);
\tif (ret) {
\t\tret = -EPROBE_DEFER;
\t\tgoto err;
\t}

\twsa883x->wsa_rst_np = of_parse_phandle(pdev->dev.of_node,
\t\t\t\t\t     "qcom,spkr-sd-n-node", 0);
\tif (!wsa883x->wsa_rst_np) {
\t\tdev_dbg(&pdev->dev, "%s: pinctrl not defined\\n", __func__);
\t\tret = -EINVAL;
\t\tgoto err_supply;
\t}
\tswr_set_dev_data(pdev, wsa883x);
\twsa883x->swr_slave = pdev;
\twsa883x->dev = &pdev->dev;
\tpin_state_current = msm_cdc_pinctrl_get_state(wsa883x->wsa_rst_np);
\twsa883x_gpio_ctrl(wsa883x, true);
\t/*
\t * Add 5msec delay to provide sufficient time for
\t * soundwire auto enumeration of slave devices as
\t * as per HW requirement.
\t */
\tusleep_range(5000, 5010);
\tret = swr_get_logical_dev_num(pdev, pdev->addr, &devnum);
\tif (ret) {
\t\tdev_dbg(&pdev->dev,
\t\t\t"%s get devnum %d for dev addr %lx failed\\n",
\t\t\t__func__, devnum, pdev->addr);
\t\tret = -EPROBE_DEFER;
\t\tgoto err_supply;
\t}
\tpdev->dev_num = devnum;

\twsa883x->regmap = devm_regmap_init_swr(pdev,
\t\t\t\t\t       &wsa883x_regmap_config);
\tif (IS_ERR_OR_NULL(wsa883x->regmap)) {
\t\tret = wsa883x->regmap ? PTR_ERR(wsa883x->regmap) : -EINVAL;
\t\twsa883x->regmap = NULL;
\t\tdev_err(&pdev->dev, "%s: regmap_init failed %d\\n",
\t\t\t__func__, ret);
\t\tgoto dev_err;
\t}""",
            ),
            (
                """        memcpy(wsa883x->driver, &soc_codec_dev_wsa883x_wsa,
                        sizeof(struct snd_soc_component_driver));

\twsa883x->dai_driver = devm_kzalloc(&pdev->dev,
\t\t\t\tsizeof(struct snd_soc_dai_driver), GFP_KERNEL);
\tif (!wsa883x->dai_driver) {
\t\tret = -ENOMEM;
\t\tgoto err_mem;
\t}

\tmemcpy(wsa883x->dai_driver, wsa_dai, sizeof(struct snd_soc_dai_driver));""",
                """        memcpy(wsa883x->driver, &soc_codec_dev_wsa883x_wsa,
                        sizeof(struct snd_soc_component_driver));
\twsa883x->driver->name = NULL;

\twsa883x->dai_driver = devm_kzalloc(&pdev->dev,
\t\t\t\tsizeof(struct snd_soc_dai_driver), GFP_KERNEL);
\tif (!wsa883x->dai_driver) {
\t\tret = -ENOMEM;
\t\tgoto err_mem;
\t}

\tmemcpy(wsa883x->dai_driver, wsa_dai, sizeof(struct snd_soc_dai_driver));
\twsa883x->dai_driver->name = NULL;
\twsa883x->dai_driver->playback.stream_name = NULL;""",
            ),
            (
                """\tsnprintf(buffer, sizeof(buffer), "wsa-codec.%d", dev_index);
\twsa883x->driver->name = kstrndup(buffer, strlen(buffer), GFP_KERNEL);

\tsnprintf(buffer, sizeof(buffer), "wsa_rx%d", dev_index);
\twsa883x->dai_driver->name =
\t\t\t\tkstrndup(buffer, strlen(buffer), GFP_KERNEL);

\tsnprintf(buffer, sizeof(buffer), "WSA883X_AIF%d Playback", dev_index);
\twsa883x->dai_driver->playback.stream_name =
\t\t\t\tkstrndup(buffer, strlen(buffer), GFP_KERNEL);

\t/* Number of DAI's used is 1 */
\tret = snd_soc_register_component(&pdev->dev,
\t\t\t\twsa883x->driver, wsa883x->dai_driver, 1);

\twsa883x->wsa883x_name_prefix = kstrndup(wsa883x_name_prefix_of,
\t\t\tstrlen(wsa883x_name_prefix_of), GFP_KERNEL);
\tcomponent = snd_soc_lookup_component(&pdev->dev, wsa883x->driver->name);
\tif (!component) {
\t\tdev_err(&pdev->dev, "%s: component is NULL \\n", __func__);
\t\tret = -EINVAL;
\t\tgoto err_mem;
\t}""",
                """\tscnprintf(buffer, sizeof(buffer), "wsa-codec.%d", dev_index);
\twsa883x->driver->name = kstrndup(buffer, strlen(buffer), GFP_KERNEL);
\tif (!wsa883x->driver->name) {
\t\tret = -ENOMEM;
\t\tgoto err_mem;
\t}

\tscnprintf(buffer, sizeof(buffer), "wsa_rx%d", dev_index);
\twsa883x->dai_driver->name =
\t\t\t\tkstrndup(buffer, strlen(buffer), GFP_KERNEL);
\tif (!wsa883x->dai_driver->name) {
\t\tret = -ENOMEM;
\t\tgoto err_mem;
\t}

\tscnprintf(buffer, sizeof(buffer), "WSA883X_AIF%d Playback", dev_index);
\twsa883x->dai_driver->playback.stream_name =
\t\t\t\tkstrndup(buffer, strlen(buffer), GFP_KERNEL);
\tif (!wsa883x->dai_driver->playback.stream_name) {
\t\tret = -ENOMEM;
\t\tgoto err_mem;
\t}

\t/* Number of DAI's used is 1 */
\tret = snd_soc_register_component(&pdev->dev,
\t\t\t\twsa883x->driver, wsa883x->dai_driver, 1);
\tif (ret) {
\t\tdev_err(&pdev->dev, "%s: register component failed %d\\n",
\t\t\t__func__, ret);
\t\tgoto err_mem;
\t}

\twsa883x->wsa883x_name_prefix = kstrndup(wsa883x_name_prefix_of,
\t\t\tstrlen(wsa883x_name_prefix_of), GFP_KERNEL);
\tif (!wsa883x->wsa883x_name_prefix) {
\t\tret = -ENOMEM;
\t\tgoto err_comp;
\t}
\tcomponent = snd_soc_lookup_component(&pdev->dev, wsa883x->driver->name);
\tif (!component) {
\t\tdev_err(&pdev->dev, "%s: component is NULL \\n", __func__);
\t\tret = -EINVAL;
\t\tgoto err_comp;
\t}""",
            ),
            (
                """\tmutex_init(&wsa883x->res_lock);

#ifdef CONFIG_DEBUG_FS
\tif (!wsa883x->debugfs_dent) {
\t\twsa883x->debugfs_dent = debugfs_create_dir(
\t\t\t\t\tdev_name(&pdev->dev), 0);
\t\tif (!IS_ERR(wsa883x->debugfs_dent)) {""",
                """#ifdef CONFIG_DEBUG_FS
\tif (!wsa883x->debugfs_dent) {
\t\twsa883x->debugfs_dent = debugfs_create_dir(
\t\t\t\t\tdev_name(&pdev->dev), 0);
\t\tif (!IS_ERR_OR_NULL(wsa883x->debugfs_dent)) {""",
            ),
            (
                """err_mem:
\tkfree(wsa883x->wsa883x_name_prefix);
\tif (wsa883x->dai_driver) {
\t\tkfree(wsa883x->dai_driver->name);
\t\tkfree(wsa883x->dai_driver->playback.stream_name);
\t}
\tif (wsa883x->driver)
\t\tkfree(wsa883x->driver->name);
err_irq:
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_SAF2WAR, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_WAR2SAF, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_DISABLE, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_OCP, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_CLIP, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_PDM_WD, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_CLK_WD, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_INTR_PIN, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_UVLO, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_PA_ON_ERR, NULL);
\twcd_irq_exit(&wsa883x->irq_info, wsa883x->virq);
dev_err:
\tif (pin_state_current == false)
\t\twsa883x_gpio_ctrl(wsa883x, false);
\tswr_remove_device(pdev);
err:
\tswr_set_dev_data(pdev, NULL);
\treturn ret;
}

static int wsa883x_swr_remove(struct swr_device *pdev)
{
\tstruct wsa883x_priv *wsa883x;

\twsa883x = swr_get_dev_data(pdev);
\tif (!wsa883x) {
\t\tdev_err(&pdev->dev, "%s: wsa883x is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_SAF2WAR, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_WAR2SAF, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_DISABLE, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_OCP, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_CLIP, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_PDM_WD, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_CLK_WD, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_INTR_PIN, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_UVLO, NULL);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_PA_ON_ERR, NULL);

\tif (wsa883x->register_notifier)
\t\twsa883x->register_notifier(wsa883x->handle,
\t\t\t\t&wsa883x->parent_nblock, false);
#ifdef CONFIG_DEBUG_FS
\tdebugfs_remove_recursive(wsa883x->debugfs_dent);
\twsa883x->debugfs_dent = NULL;
#endif
\tmutex_destroy(&wsa883x->res_lock);
\tsnd_soc_unregister_component(&pdev->dev);
\tkfree(wsa883x->wsa883x_name_prefix);
\tif (wsa883x->dai_driver) {
\t\tkfree(wsa883x->dai_driver->name);
\t\tkfree(wsa883x->dai_driver->playback.stream_name);
\t}
\tif (wsa883x->driver)
\t\tkfree(wsa883x->driver->name);
\tswr_set_dev_data(pdev, NULL);
\treturn 0;
}""",
                """err_comp:
\tsnd_soc_unregister_component(&pdev->dev);
err_mem:
\tkfree(wsa883x->wsa883x_name_prefix);
\tif (wsa883x->dai_driver) {
\t\tkfree(wsa883x->dai_driver->name);
\t\tkfree(wsa883x->dai_driver->playback.stream_name);
\t}
\tif (wsa883x->driver)
\t\tkfree(wsa883x->driver->name);
err_irq:
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_SAF2WAR, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_WAR2SAF, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_DISABLE, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_OCP, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_CLIP, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_PDM_WD, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_CLK_WD, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_INTR_PIN, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_UVLO, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_PA_ON_ERR, wsa883x);
\twsa883x->swr_slave->slave_irq = NULL;
\twcd_irq_exit(&wsa883x->irq_info, wsa883x->virq);
\twsa883x->virq = NULL;
dev_err:
\tif (pin_state_current == false)
\t\twsa883x_gpio_ctrl(wsa883x, false);
\tswr_remove_device(pdev);
err_supply:
\tof_node_put(wsa883x->wsa_rst_np);
\twsa883x->wsa_rst_np = NULL;
\tmsm_cdc_disable_static_supplies(&pdev->dev, wsa883x->supplies,
\t\t\t\t\twsa883x->regulator,
\t\t\t\t\twsa883x->num_supplies);
err:
\tmutex_destroy(&wsa883x->res_lock);
\tswr_set_dev_data(pdev, NULL);
\treturn ret;
}

static int wsa883x_swr_remove(struct swr_device *pdev)
{
\tstruct wsa883x_priv *wsa883x;

\twsa883x = swr_get_dev_data(pdev);
\tif (!wsa883x) {
\t\tdev_err(&pdev->dev, "%s: wsa883x is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tif (wsa883x->register_notifier)
\t\twsa883x->register_notifier(wsa883x->handle,
\t\t\t\t&wsa883x->parent_nblock, false);
\tsnd_soc_unregister_component(&pdev->dev);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_SAF2WAR, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_WAR2SAF, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_DISABLE, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_OCP, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_CLIP, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_PDM_WD, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_CLK_WD, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_INTR_PIN, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_UVLO, wsa883x);
\twcd_free_irq(&wsa883x->irq_info, WSA883X_IRQ_INT_PA_ON_ERR, wsa883x);
\tif (wsa883x->swr_slave)
\t\twsa883x->swr_slave->slave_irq = NULL;
\twcd_irq_exit(&wsa883x->irq_info, wsa883x->virq);
\twsa883x->virq = NULL;
#ifdef CONFIG_DEBUG_FS
\tdebugfs_remove_recursive(wsa883x->debugfs_dent);
\twsa883x->debugfs_dent = NULL;
#endif
\tmutex_destroy(&wsa883x->res_lock);
\tkfree(wsa883x->wsa883x_name_prefix);
\tif (wsa883x->dai_driver) {
\t\tkfree(wsa883x->dai_driver->name);
\t\tkfree(wsa883x->dai_driver->playback.stream_name);
\t}
\tif (wsa883x->driver)
\t\tkfree(wsa883x->driver->name);
\tmsm_cdc_disable_static_supplies(&pdev->dev, wsa883x->supplies,
\t\t\t\t\twsa883x->regulator,
\t\t\t\t\twsa883x->num_supplies);
\tof_node_put(wsa883x->wsa_rst_np);
\twsa883x->wsa_rst_np = NULL;
\tof_node_put(wsa883x->parent_np);
\twsa883x->parent_np = NULL;
\tif (wsa883x->parent_dev) {
\t\tplatform_device_put(wsa883x->parent_dev);
\t\twsa883x->parent_dev = NULL;
\t}
\tswr_set_dev_data(pdev, NULL);
\treturn 0;
}""",
            ),
        ],
    )
