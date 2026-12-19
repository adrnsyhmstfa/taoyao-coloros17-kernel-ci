"""Round 9 Wave 2A: deep semantic audit for techpack/audio/asoc/ (part 1, 15 files).

Audited files (15/15):
  Modified (12):
    1. techpack/audio/asoc/iio/us_prox.c
    2. techpack/audio/asoc/lahaina.c
    3. techpack/audio/asoc/msm-audio-effects-q6-v2.c
    4. techpack/audio/asoc/msm-compress-q6-v2.c
    5. techpack/audio/asoc/msm-dai-q6-hdmi-v2.c
    6. techpack/audio/asoc/msm-dai-q6-v2.c
    7. techpack/audio/asoc/msm-dai-stub-v2.c
    8. techpack/audio/asoc/msm-lsm-client.c
    9. techpack/audio/asoc/msm-pcm-afe-v2.c
   10. techpack/audio/asoc/msm-pcm-dtmf-v2.c
   11. techpack/audio/asoc/msm-pcm-host-voice-v2.c
   12. techpack/audio/asoc/msm-pcm-loopback-v2.c
  Audited clean (3):
    - techpack/audio/asoc/iio/kefifo_buf.c
    - techpack/audio/asoc/msm-dai-fe.c
    - techpack/audio/asoc/msm-pcm-hostless.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    # ------------------------------------------------------------------
    # 1. techpack/audio/asoc/iio/us_prox.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/iio/us_prox.c",
        "COS17_R9_W2A_US_PROX_FIX",
        "us_prox: fix uninit stack leak, g_us_prox UAF, NULL checks, and probe/init leaks",
        [
            (
                """int us_afe_callback(int data)
{
\tint ret;
\tstruct us_prox_el_data el_data;
\tstruct timespec ts;
\tgetnstimeofday(&ts);
\tel_data.timestamp = timespec_to_ns(&ts);
\tpr_info("%s: data = %d\\n", __func__, data);

\tif (!data)
\t\tel_data.data1 = 0;
\telse
\t\tel_data.data1 = 5;

\tif (g_us_prox) {
\t\tret = iio_push_to_buffers(g_us_prox->prox_idev, (unsigned char *)&el_data);
\t\tif (ret < 0)
\t\t\tpr_err("%s: failed to push us prox data to buffer, err=%d\\n", __func__, ret);
\t}

\treturn 0;
}""",
                """int us_afe_callback(int data)
{
\tint ret;
\tstruct us_prox_el_data el_data = { 0 }; /* COS17_R9_W2A_US_PROX_FIX */
\tstruct us_prox_data *us_prox;
\tstruct timespec ts;

\tgetnstimeofday(&ts);
\tel_data.timestamp = timespec_to_ns(&ts);
\tpr_info("%s: data = %d\\n", __func__, data);

\tif (!data)
\t\tel_data.data1 = 0;
\telse
\t\tel_data.data1 = 5;

\tus_prox = READ_ONCE(g_us_prox);
\tif (us_prox && us_prox->prox_idev) {
\t\tret = iio_push_to_buffers(us_prox->prox_idev, (unsigned char *)&el_data);
\t\tif (ret < 0)
\t\t\tpr_err("%s: failed to push us prox data to buffer, err=%d\\n", __func__, ret);
\t}

\treturn 0;
}""",
            ),
            (
                """static ssize_t us_show_dump_output(struct device *dev,
\t\t\t\tstruct device_attribute *attr, char *buf)
{
\tstruct us_prox_data *data;
\tunsigned long value;

\tdata = *((struct us_prox_data **)iio_priv(dev_get_drvdata(dev)));

\tmutex_lock(&data->mutex);""",
                """static ssize_t us_show_dump_output(struct device *dev,
\t\t\t\tstruct device_attribute *attr, char *buf)
{
\tstruct iio_dev *indio_dev;
\tstruct us_prox_data **priv;
\tstruct us_prox_data *data;
\tunsigned long value;

\tindio_dev = dev_get_drvdata(dev);
\tif (!indio_dev)
\t\treturn -ENODEV;
\tpriv = iio_priv(indio_dev);
\tif (!priv || !*priv)
\t\treturn -ENODEV;
\tdata = *priv;

\tmutex_lock(&data->mutex);""",
            ),
            (
                """error_kfifo_free:
    iio_kefifo_free(indio_dev->buffer);
error_ret:
    return ret;""",
                """error_kfifo_free:
    iio_kefifo_free(indio_dev->buffer);
    indio_dev->buffer = NULL;
error_ret:
    return ret;""",
            ),
            (
                """static int us_proximity_teardown(struct us_prox_data *data)
{
\tiio_device_unregister(data->prox_idev);
\tiio_trigger_unregister(data->prox_idev->trig);
\tiio_trigger_free(data->prox_idev->trig);
\tiio_trigger_buffer_cleanup(data->prox_idev);
\tiio_device_free(data->prox_idev);

\treturn 0;
}""",
                """static int us_proximity_teardown(struct us_prox_data *data)
{
\tif (!data || !data->prox_idev)
\t\treturn 0;
\tiio_device_unregister(data->prox_idev);
\tiio_trigger_unregister(data->prox_idev->trig);
\tiio_trigger_free(data->prox_idev->trig);
\tiio_trigger_buffer_cleanup(data->prox_idev);
\tiio_device_free(data->prox_idev);
\tdata->prox_idev = NULL;

\treturn 0;
}""",
            ),
            (
                """\tus_prox->pdev = pdev;
\tdev_set_drvdata(&pdev->dev, us_prox);

\tg_us_prox = us_prox;

\tmutex_init(&us_prox->mutex);
\tret = us_proximity_iio_setup(us_prox);
\tif (ret < 0) {
\t\tpr_err("%s: iio setup failed ret = %d\\n", __func__, ret);
\t\treturn ret;
\t}

\tpr_info("%s: end\\n", __func__);
\treturn ret;
}

static int us_prox_remove(struct platform_device *pdev)
{
\tstruct us_prox_data *us_prox;

\tus_prox = dev_get_drvdata(&pdev->dev);

\tdev_set_drvdata(&pdev->dev, NULL);

\tif (us_prox) {
\t\tus_proximity_teardown(us_prox);
\t\tkfree(us_prox);
\t}

\treturn 0;
}""",
                """\tus_prox->pdev = pdev;
\tdev_set_drvdata(&pdev->dev, us_prox);

\tmutex_init(&us_prox->mutex);
\tret = us_proximity_iio_setup(us_prox);
\tif (ret < 0) {
\t\tpr_err("%s: iio setup failed ret = %d\\n", __func__, ret);
\t\tdev_set_drvdata(&pdev->dev, NULL);
\t\tmutex_destroy(&us_prox->mutex);
\t\tkfree(us_prox);
\t\treturn ret;
\t}

\tWRITE_ONCE(g_us_prox, us_prox);
\tpr_info("%s: end\\n", __func__);
\treturn ret;
}

static int us_prox_remove(struct platform_device *pdev)
{
\tstruct us_prox_data *us_prox;

\tWRITE_ONCE(g_us_prox, NULL);
\tus_prox = dev_get_drvdata(&pdev->dev);

\tdev_set_drvdata(&pdev->dev, NULL);

\tif (us_prox) {
\t\tus_proximity_teardown(us_prox);
\t\tmutex_destroy(&us_prox->mutex);
\t\tkfree(us_prox);
\t}

\treturn 0;
}""",
            ),
            (
                """static int __init us_prox_init(void)
{
\tplatform_device_register(&us_prox_dev);
\treturn platform_driver_register(&us_prox_driver);
}""",
                """static int __init us_prox_init(void)
{
\tint ret;

\tret = platform_device_register(&us_prox_dev);
\tif (ret)
\t\treturn ret;
\tret = platform_driver_register(&us_prox_driver);
\tif (ret)
\t\tplatform_device_unregister(&us_prox_dev);
\treturn ret;
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 2. techpack/audio/asoc/lahaina.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/lahaina.c",
        "COS17_R9_W2A_LAHAINA_FIX",
        "lahaina: fix format bug, double card unregister, CPS/TDM/MI2S/CDC OOB & refcnt races",
        [
            (
                """static int lahaina_handle_ext_mclk_gpio(struct snd_soc_card *card,
\t\t\t\t\tstruct ext_mclk_gpio_info *gpio_info,
\t\t\t\t\tuint32_t enable)
{
\tint ret = 0;

\tif (!gpio_info)
\t\treturn -EINVAL;

\tmutex_lock(&gpio_info->lock);
\tif (enable) {
\t\tif (++gpio_info->ref_cnt == 1) {
\t\t\tret = msm_cdc_pinctrl_select_active_state(gpio_info->gpio_p);
\t\t\tif (ret) {
\t\t\t\tdev_err(card->dev, "%s: couldn't activate mclk pinctrl\\n",
\t\t\t\t       __func__);
\t\t\t\tgoto unlock;
\t\t\t}

\t\t\tif (gpio_info->ext_mclk_muxsel_str != NULL) {
\t\t\t\tret = lahaina_audio_vote(card, true);
\t\t\t\tif (ret) {
\t\t\t\t\tdev_err(card->dev, "%s: HW voting failed, ret: %d\\n",
\t\t\t\t\t       __func__, ret);
\t\t\t\t\tgoto unlock;
\t\t\t\t}

\t\t\t\tret = afe_set_lpass_ext_mclk_mux_cfg(gpio_info->ext_mclk_muxsel_str,
\t\t\t\t\tgpio_info->ext_mclk_muxsel_val);
\t\t\t\tlahaina_audio_vote(card, false);
\t\t\t}
\t\t}
\t} else {
\t\tif (--gpio_info->ref_cnt == 0) {
\t\t\tret = msm_cdc_pinctrl_select_sleep_state(gpio_info->gpio_p);
\t\t\tif (ret) {
\t\t\t\tdev_err(card->dev, "%s: couldn't deactivate mclk pinctrl\\n",
\t\t\t\t       __func__);
\t\t\t}
\t\t}
\t}

unlock:
\tmutex_unlock(&gpio_info->lock);
\tif (ret)
\t\tenable ? --gpio_info->ref_cnt : ++gpio_info->ref_cnt;

\treturn ret;
}""",
                """static int lahaina_handle_ext_mclk_gpio(struct snd_soc_card *card,
\t\t\t\t\tstruct ext_mclk_gpio_info *gpio_info,
\t\t\t\t\tuint32_t enable)
{
\tint ret = 0;
\tbool updated = false; /* COS17_R9_W2A_LAHAINA_FIX */

\tif (!gpio_info)
\t\treturn -EINVAL;

\tmutex_lock(&gpio_info->lock);
\tif (enable) {
\t\tupdated = true;
\t\tif (++gpio_info->ref_cnt == 1) {
\t\t\tret = msm_cdc_pinctrl_select_active_state(gpio_info->gpio_p);
\t\t\tif (ret) {
\t\t\t\tdev_err(card->dev, "%s: couldn't activate mclk pinctrl\\n",
\t\t\t\t       __func__);
\t\t\t\tgoto unlock;
\t\t\t}

\t\t\tif (gpio_info->ext_mclk_muxsel_str != NULL) {
\t\t\t\tret = lahaina_audio_vote(card, true);
\t\t\t\tif (ret) {
\t\t\t\t\tdev_err(card->dev, "%s: HW voting failed, ret: %d\\n",
\t\t\t\t\t       __func__, ret);
\t\t\t\t\tmsm_cdc_pinctrl_select_sleep_state(gpio_info->gpio_p);
\t\t\t\t\tgoto unlock;
\t\t\t\t}

\t\t\t\tret = afe_set_lpass_ext_mclk_mux_cfg(gpio_info->ext_mclk_muxsel_str,
\t\t\t\t\tgpio_info->ext_mclk_muxsel_val);
\t\t\t\tlahaina_audio_vote(card, false);
\t\t\t\tif (ret)
\t\t\t\t\tmsm_cdc_pinctrl_select_sleep_state(gpio_info->gpio_p);
\t\t\t}
\t\t}
\t} else {
\t\tif (!gpio_info->ref_cnt) {
\t\t\tret = -EINVAL;
\t\t\tgoto unlock;
\t\t}
\t\tupdated = true;
\t\tif (--gpio_info->ref_cnt == 0) {
\t\t\tret = msm_cdc_pinctrl_select_sleep_state(gpio_info->gpio_p);
\t\t\tif (ret) {
\t\t\t\tdev_err(card->dev, "%s: couldn't deactivate mclk pinctrl\\n",
\t\t\t\t       __func__);
\t\t\t}
\t\t}
\t}

unlock:
\tif (ret && updated)
\t\tenable ? --gpio_info->ref_cnt : ++gpio_info->ref_cnt;
\tmutex_unlock(&gpio_info->lock);

\treturn ret;
}""",
            ),
            (
                """\t\tkfree(msm_audio_req);
\t}
}

static void msm_audio_update_qos_request(u32 latency)""",
                """\t\tkfree(msm_audio_req);
\t\tmsm_audio_req = NULL;
\t\tcpumask_clear(&audio_cpu_map);
\t}
}

static void msm_audio_update_qos_request(u32 latency)""",
            ),
            (
                """\tcomponent = snd_soc_kcontrol_component(kcontrol);
\tpdata = snd_soc_card_get_drvdata(component->card);
\tconfig = ((struct tdm_dev_config *) tdm_cfg[interface / MAX_PATH]) +
\t\t\t((interface % MAX_PATH) * TDM_PORT_MAX) + channel;""",
                """\tcomponent = snd_soc_kcontrol_component(kcontrol);
\tif (!component || !component->card)
\t\treturn -EINVAL;
\tpdata = snd_soc_card_get_drvdata(component->card);
\tif (!pdata || pdata->tdm_max_slots == 0 ||
\t    pdata->tdm_max_slots > TDM_MAX_SLOTS)
\t\treturn -EINVAL;
\tconfig = ((struct tdm_dev_config *) tdm_cfg[interface / MAX_PATH]) +
\t\t\t((interface % MAX_PATH) * TDM_PORT_MAX) + channel;""",
            ),
            (
                """\t/* Rx and Tx DAIs should use same clk index */
\tint index = (cpu_dai->id) / 2;

\tport_id = msm_get_port_id(rtd->dai_link->id);
\tif (port_id < 0) {
\t\tdev_err(rtd->card->dev, "%s: Invalid port_id\\n", __func__);
\t\tret = port_id;
\t\tgoto err;
\t}

\tmi2s_clk[index].enable = enable;""",
                """\t/* Rx and Tx DAIs should use same clk index */
\tint index = (cpu_dai->id) / 2;

\tif (index < PRIM_MI2S || index >= MI2S_MAX) {
\t\tdev_err(rtd->card->dev, "%s: invalid MI2S index %d\\n",
\t\t\t__func__, index);
\t\tret = -EINVAL;
\t\tgoto err;
\t}

\tport_id = msm_get_port_id(rtd->dai_link->id);
\tif (port_id < 0) {
\t\tdev_err(rtd->card->dev, "%s: Invalid port_id\\n", __func__);
\t\tret = port_id;
\t\tgoto err;
\t}

\tmi2s_clk[index].enable = enable;""",
            ),
            (
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}

\tpr_debug("%s: cdc_dma_rx_ch  = %d\\n", __func__,""",
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}

\tpr_debug("%s: cdc_dma_rx_ch  = %d\\n", __func__,""",
            ),
            (
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}

\tcdc_dma_rx_cfg[ch_num].channels = ucontrol->value.integer.value[0] + 1;""",
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}

\tcdc_dma_rx_cfg[ch_num].channels = ucontrol->value.integer.value[0] + 1;""",
            ),
            (
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}

\tswitch (cdc_dma_rx_cfg[ch_num].bit_format) {""",
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}

\tswitch (cdc_dma_rx_cfg[ch_num].bit_format) {""",
            ),
            (
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}

\tswitch (ucontrol->value.integer.value[0]) {
\tcase 3:
\t\tcdc_dma_rx_cfg[ch_num].bit_format = SNDRV_PCM_FORMAT_S32_LE;""",
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}

\tswitch (ucontrol->value.integer.value[0]) {
\tcase 3:
\t\tcdc_dma_rx_cfg[ch_num].bit_format = SNDRV_PCM_FORMAT_S32_LE;""",
            ),
            (
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}

\tucontrol->value.enumerated.item[0] =
\t\tcdc_dma_get_sample_rate_val(cdc_dma_rx_cfg[ch_num].sample_rate);""",
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}

\tucontrol->value.enumerated.item[0] =
\t\tcdc_dma_get_sample_rate_val(cdc_dma_rx_cfg[ch_num].sample_rate);""",
            ),
            (
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}

\tcdc_dma_rx_cfg[ch_num].sample_rate =
\t\tcdc_dma_get_sample_rate(ucontrol->value.enumerated.item[0]);""",
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_RX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}

\tcdc_dma_rx_cfg[ch_num].sample_rate =
\t\tcdc_dma_get_sample_rate(ucontrol->value.enumerated.item[0]);""",
            ),
            (
                """\tif (ch_num < 0) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}

\tpr_debug("%s: cdc_dma_tx_ch  = %d\\n", __func__,""",
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_TX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}

\tpr_debug("%s: cdc_dma_tx_ch  = %d\\n", __func__,""",
            ),
            (
                """\tif (ch_num < 0) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}

\tcdc_dma_tx_cfg[ch_num].channels = ucontrol->value.integer.value[0] + 1;""",
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_TX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}

\tcdc_dma_tx_cfg[ch_num].channels = ucontrol->value.integer.value[0] + 1;""",
            ),
            (
                """\tif (ch_num < 0) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}

\tswitch (cdc_dma_tx_cfg[ch_num].sample_rate) {""",
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_TX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}

\tswitch (cdc_dma_tx_cfg[ch_num].sample_rate) {""",
            ),
            (
                """static int cdc_dma_tx_sample_rate_put(struct snd_kcontrol *kcontrol,
\t\t\t\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tint ch_num = cdc_dma_get_port_idx(kcontrol);

\tif (ch_num < 0) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}""",
                """static int cdc_dma_tx_sample_rate_put(struct snd_kcontrol *kcontrol,
\t\t\t\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tint ch_num = cdc_dma_get_port_idx(kcontrol);

\tif (ch_num < 0 || ch_num >= CDC_DMA_TX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tif (ch_num < 0) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}

\tswitch (cdc_dma_tx_cfg[ch_num].bit_format) {""",
                """\tif (ch_num < 0 || ch_num >= CDC_DMA_TX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}

\tswitch (cdc_dma_tx_cfg[ch_num].bit_format) {""",
            ),
            (
                """static int cdc_dma_tx_format_put(struct snd_kcontrol *kcontrol,
\t\t\t\t   struct snd_ctl_elem_value *ucontrol)
{
\tint rc = 0;
\tint ch_num = cdc_dma_get_port_idx(kcontrol);

\tif (ch_num < 0) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn ch_num;
\t}""",
                """static int cdc_dma_tx_format_put(struct snd_kcontrol *kcontrol,
\t\t\t\t   struct snd_ctl_elem_value *ucontrol)
{
\tint rc = 0;
\tint ch_num = cdc_dma_get_port_idx(kcontrol);

\tif (ch_num < 0 || ch_num >= CDC_DMA_TX_MAX) {
\t\tpr_err("%s: ch_num: %d is invalid\\n", __func__, ch_num);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """static bool msm_usbc_swap_gnd_mic(struct snd_soc_component *component, bool active)
{
\tstruct snd_soc_card *card = component->card;
\tstruct msm_asoc_mach_data *pdata =
\t\t\t\tsnd_soc_card_get_drvdata(card);

\tif (!pdata->fsa_handle)
\t\treturn false;""",
                """static bool msm_usbc_swap_gnd_mic(struct snd_soc_component *component, bool active)
{
\tstruct snd_soc_card *card;
\tstruct msm_asoc_mach_data *pdata;

\tif (!component || !component->card)
\t\treturn false;
\tcard = component->card;
\tpdata = snd_soc_card_get_drvdata(card);

\tif (!pdata || !pdata->fsa_handle)
\t\treturn false;""",
            ),
            (
                """\tpdata = snd_soc_card_get_drvdata(rtd->card);
\tslots = pdata->tdm_max_slots;
\tif (cpu_dai->id < AFE_PORT_ID_TDM_PORT_RANGE_START) {
\t\tpr_err("%s: dai id 0x%x not supported\\n",
\t\t\t__func__, cpu_dai->id);
\t\treturn -EINVAL;
\t}

\t/* RX or TX */
\tpath_dir = cpu_dai->id % MAX_PATH;

\t/* PRI, SEC, TERT, QUAT, QUIN, ... */
\tinterface = (cpu_dai->id - AFE_PORT_ID_TDM_PORT_RANGE_START)
\t\t\t/ (MAX_PATH * TDM_PORT_MAX);

\t/* 0, 1, 2, .. 7 */
\tchannel_interface =
\t\t((cpu_dai->id - AFE_PORT_ID_TDM_PORT_RANGE_START) / MAX_PATH)
\t\t% TDM_PORT_MAX;

\tpr_debug("%s: path dir: %u, interface %u, channel interface %u\\n",
\t\t__func__, path_dir, interface, channel_interface);

\tconfig = ((struct tdm_dev_config *) tdm_cfg[interface]) +""",
                """\tpdata = snd_soc_card_get_drvdata(rtd->card);
\tif (!pdata) {
\t\tpr_err("%s: pdata is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}
\tslots = pdata->tdm_max_slots;
\tif (slots <= 0 || slots > TDM_MAX_SLOTS) {
\t\tpr_err("%s: invalid tdm_max_slots %d\\n", __func__, slots);
\t\treturn -EINVAL;
\t}
\tif (cpu_dai->id < AFE_PORT_ID_TDM_PORT_RANGE_START) {
\t\tpr_err("%s: dai id 0x%x not supported\\n",
\t\t\t__func__, cpu_dai->id);
\t\treturn -EINVAL;
\t}

\t/* RX or TX */
\tpath_dir = cpu_dai->id % MAX_PATH;

\t/* PRI, SEC, TERT, QUAT, QUIN, ... */
\tinterface = (cpu_dai->id - AFE_PORT_ID_TDM_PORT_RANGE_START)
\t\t\t/ (MAX_PATH * TDM_PORT_MAX);
\tif (interface >= TDM_INTERFACE_MAX) {
\t\tpr_err("%s: invalid TDM interface %u\\n", __func__, interface);
\t\treturn -EINVAL;
\t}

\t/* 0, 1, 2, .. 7 */
\tchannel_interface =
\t\t((cpu_dai->id - AFE_PORT_ID_TDM_PORT_RANGE_START) / MAX_PATH)
\t\t% TDM_PORT_MAX;

\tpr_debug("%s: path dir: %u, interface %u, channel interface %u\\n",
\t\t__func__, path_dir, interface, channel_interface);

\tconfig = ((struct tdm_dev_config *) tdm_cfg[interface]) +""",
            ),
            (
                """\tif (pdata->mi2s_gpio_p[tdm_mode]) {
\t\tatomic_dec(&(pdata->mi2s_gpio_ref_count[tdm_mode]));
\t\tif (atomic_read(&(pdata->mi2s_gpio_ref_count[tdm_mode]))
\t\t\t\t\t\t\t\t\t== 0) {
\t\t\tret = msm_cdc_pinctrl_select_sleep_state(
\t\t\t\tpdata->mi2s_gpio_p[tdm_mode]);
\t\t\tif (ret)
\t\t\t\tpr_err("%s: TDM GPIO pinctrl set sleep failed with %d\\n",
\t\t\t\t\t__func__, ret);
\t\t}
\t}""",
                """\tif (pdata && pdata->mi2s_gpio_p[tdm_mode]) {
\t\tif (atomic_dec_if_positive(
\t\t\t&(pdata->mi2s_gpio_ref_count[tdm_mode])) == 0) {
\t\t\tret = msm_cdc_pinctrl_select_sleep_state(
\t\t\t\tpdata->mi2s_gpio_p[tdm_mode]);
\t\t\tif (ret)
\t\t\t\tpr_err("%s: TDM GPIO pinctrl set sleep failed with %d\\n",
\t\t\t\t\t__func__, ret);
\t\t}
\t}""",
            ),
            (
                """\tif (pdata->mi2s_gpio_p[aux_mode]) {
\t\tatomic_dec(&(pdata->mi2s_gpio_ref_count[aux_mode]));
\t\tif (atomic_read(&(pdata->mi2s_gpio_ref_count[aux_mode]))
\t\t\t\t\t\t\t\t\t== 0) {
\t\t\tret = msm_cdc_pinctrl_select_sleep_state(
\t\t\t\tpdata->mi2s_gpio_p[aux_mode]);
\t\t\tif (ret)
\t\t\t\tpr_err("%s: AUX GPIO pinctrl set sleep failed with %d\\n",
\t\t\t\t\t__func__, ret);
\t\t}
\t}""",
                """\tif (pdata && pdata->mi2s_gpio_p[aux_mode]) {
\t\tif (atomic_dec_if_positive(
\t\t\t&(pdata->mi2s_gpio_ref_count[aux_mode])) == 0) {
\t\t\tret = msm_cdc_pinctrl_select_sleep_state(
\t\t\t\tpdata->mi2s_gpio_p[aux_mode]);
\t\t\tif (ret)
\t\t\t\tpr_err("%s: AUX GPIO pinctrl set sleep failed with %d\\n",
\t\t\t\t\t__func__, ret);
\t\t}
\t}""",
            ),
            (
                """\twhile (ch_configured < num_ch) {
\t\tif (!(ch_mask & (1 << i))) {
\t\t\ti++;
\t\t\tcontinue;
\t\t}""",
                """\twhile (ch_configured < num_ch && (u32)i < pdata->wsa_max_devs && i < 32) {
\t\tif (!(ch_mask & (1U << i))) {
\t\t\ti++;
\t\t\tcontinue;
\t\t}""",
            ),
            (
                """\t\ti++;
\t\tch_configured++;
\t}

\tafe_set_cps_config(msm_get_port_id(dai_link->id),""",
                """\t\ti++;
\t\tch_configured++;
\t}

\tif (ch_configured < num_ch) {
\t\tpr_err("%s: insufficient WSA devs (%u) for ch_mask 0x%x\\n",
\t\t\t__func__, pdata->wsa_max_devs, ch_mask);
\t\treturn;
\t}

\tafe_set_cps_config(msm_get_port_id(dai_link->id),""",
            ),
            (
                """void mi2s_disable_audio_vote(struct snd_pcm_substream *substream)
{
\tstruct snd_soc_pcm_runtime *rtd = substream->private_data;
\tstruct snd_soc_dai *cpu_dai = rtd->cpu_dai;
\t/* Rx and Tx DAIs should use same clk index */
\tint index = (cpu_dai->id) / 2;
\tstruct snd_soc_card *card = rtd->card;
\tstruct msm_asoc_mach_data *pdata = snd_soc_card_get_drvdata(card);
\tint sample_rate = 0;

\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK) {""",
                """void mi2s_disable_audio_vote(struct snd_pcm_substream *substream)
{
\tstruct snd_soc_pcm_runtime *rtd = substream->private_data;
\tstruct snd_soc_dai *cpu_dai = rtd->cpu_dai;
\t/* Rx and Tx DAIs should use same clk index */
\tint index = (cpu_dai->id) / 2;
\tstruct snd_soc_card *card = rtd->card;
\tstruct msm_asoc_mach_data *pdata = snd_soc_card_get_drvdata(card);
\tint sample_rate = 0;

\tif (index < PRIM_MI2S || index >= MI2S_MAX || !pdata) {
\t\tpr_err("%s: invalid MI2S index %d or pdata\\n", __func__, index);
\t\treturn;
\t}

\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK) {""",
            ),
            (
                """\tint sample_rate = 0;
\tu32 bit_per_sample = 0;

\tdev_dbg(rtd->card->dev,
\t\t"%s: substream = %s  stream = %d, dai name %s, dai ID %d\\n",
\t\t__func__, substream->name, substream->stream,
\t\tcpu_dai->name, cpu_dai->id);

\tif (index < PRIM_MI2S || index >= MI2S_MAX) {
\t\tret = -EINVAL;
\t\tdev_err(rtd->card->dev,
\t\t\t"%s: CPU DAI id (%d) out of range\\n",
\t\t\t__func__, cpu_dai->id);
\t\tgoto err;
\t}""",
                """\tint sample_rate = 0;
\tu32 bit_per_sample = 0;
\tbool first_ref = false;
\tbool vote_enabled = false;
\tbool gpio_enabled = false;

\tdev_dbg(rtd->card->dev,
\t\t"%s: substream = %s  stream = %d, dai name %s, dai ID %d\\n",
\t\t__func__, substream->name, substream->stream,
\t\tcpu_dai->name, cpu_dai->id);

\tif (index < PRIM_MI2S || index >= MI2S_MAX || !pdata) {
\t\tret = -EINVAL;
\t\tdev_err(rtd->card->dev,
\t\t\t"%s: CPU DAI id (%d) out of range or pdata NULL\\n",
\t\t\t__func__, cpu_dai->id);
\t\tgoto err;
\t}""",
            ),
            (
                """\tif (++mi2s_intf_conf[index].ref_cnt == 1) {
\t\tif (IS_MSM_INTERFACE_MI2S(index) && IS_FRACTIONAL(sample_rate)) {
\t\t\tif (pdata->lpass_audio_hw_vote == NULL) {
\t\t\t\tdev_err(rtd->card->dev, "%s: Invalid lpass audio hw node\\n",
\t\t\t\t\t__func__);
\t\t\t\tret = -EINVAL;
\t\t\t\tgoto clean_up;
\t\t\t}
\t\t\tif (pdata->core_audio_vote_count == 0) {
\t\t\t\tret = clk_prepare_enable(pdata->lpass_audio_hw_vote);
\t\t\t\tif (ret < 0) {
\t\t\t\t\tdev_err(rtd->card->dev, "%s: audio vote error\\n",
\t\t\t\t\t\t__func__);
\t\t\t\t\tgoto clean_up;
\t\t\t\t}
\t\t\t}
\t\t\tpdata->core_audio_vote_count++;
\t\t\tmi2s_intf_conf[index].audio_core_vote = true;
\t\t}

\t\tmi2s_clk[index].clk_freq_in_hz = (sample_rate *
\t\t\t\t\tMI2S_NUM_CHANNELS * bit_per_sample);
\t\tdev_dbg(rtd->card->dev, "%s: clock rate %ul\\n", __func__,
\t\t\tmi2s_clk[index].clk_freq_in_hz);

\t\t/* Check if msm needs to provide the clock to the interface */
\t\tif (!mi2s_intf_conf[index].msm_is_mi2s_master)
\t\t\tmi2s_clk[index].clk_id = mi2s_ebit_clk[index];
\t\tret = msm_mi2s_set_sclk(substream, true);
\t\tif (ret < 0) {
\t\t\tdev_err(rtd->card->dev,
\t\t\t\t"%s: afe lpass clock failed to enable MI2S clock, err:%d\\n",
\t\t\t\t__func__, ret);
\t\t\tgoto clean_up;
\t\t}

\t\tif (pdata->mi2s_gpio_p[index]) {
\t\t\tif (atomic_read(&(pdata->mi2s_gpio_ref_count[index]))
\t\t\t\t\t\t\t\t\t== 0) {
\t\t\t\tret = msm_cdc_pinctrl_select_active_state(
\t\t\t\t\t\tpdata->mi2s_gpio_p[index]);
\t\t\t\tif (ret) {
\t\t\t\t\tpr_err("%s: MI2S GPIO pinctrl set active failed with %d\\n",
\t\t\t\t\t\t__func__, ret);
\t\t\t\t\tgoto clk_off;
\t\t\t\t}
\t\t\t}
\t\t\tatomic_inc(&(pdata->mi2s_gpio_ref_count[index]));
\t\t}
\t}
\tif (!mi2s_intf_conf[index].msm_is_mi2s_master)
\t\tfmt = SND_SOC_DAIFMT_CBM_CFM;
\tret = snd_soc_dai_set_fmt(cpu_dai, fmt);
\tif (ret < 0) {
\t\tpr_err("%s: set fmt cpu dai failed for MI2S (%d), err:%d\\n",
\t\t\t__func__, index, ret);
\t\tgoto clk_off;
\t}

clk_off:
\tif (ret < 0)
\t\tmsm_mi2s_set_sclk(substream, false);
clean_up:
\tif (ret < 0) {
\t\tmi2s_intf_conf[index].ref_cnt--;
\t\tmi2s_disable_audio_vote(substream);
\t}""",
                """\tif (++mi2s_intf_conf[index].ref_cnt == 1) {
\t\tfirst_ref = true;
\t\tif (IS_MSM_INTERFACE_MI2S(index) && IS_FRACTIONAL(sample_rate)) {
\t\t\tif (pdata->lpass_audio_hw_vote == NULL) {
\t\t\t\tdev_err(rtd->card->dev, "%s: Invalid lpass audio hw node\\n",
\t\t\t\t\t__func__);
\t\t\t\tret = -EINVAL;
\t\t\t\tgoto clean_up;
\t\t\t}
\t\t\tif (pdata->core_audio_vote_count == 0) {
\t\t\t\tret = clk_prepare_enable(pdata->lpass_audio_hw_vote);
\t\t\t\tif (ret < 0) {
\t\t\t\t\tdev_err(rtd->card->dev, "%s: audio vote error\\n",
\t\t\t\t\t\t__func__);
\t\t\t\t\tgoto clean_up;
\t\t\t\t}
\t\t\t}
\t\t\tpdata->core_audio_vote_count++;
\t\t\tmi2s_intf_conf[index].audio_core_vote = true;
\t\t\tvote_enabled = true;
\t\t}

\t\tmi2s_clk[index].clk_freq_in_hz = (sample_rate *
\t\t\t\t\tMI2S_NUM_CHANNELS * bit_per_sample);
\t\tdev_dbg(rtd->card->dev, "%s: clock rate %ul\\n", __func__,
\t\t\tmi2s_clk[index].clk_freq_in_hz);

\t\t/* Check if msm needs to provide the clock to the interface */
\t\tif (!mi2s_intf_conf[index].msm_is_mi2s_master)
\t\t\tmi2s_clk[index].clk_id = mi2s_ebit_clk[index];
\t\tret = msm_mi2s_set_sclk(substream, true);
\t\tif (ret < 0) {
\t\t\tdev_err(rtd->card->dev,
\t\t\t\t"%s: afe lpass clock failed to enable MI2S clock, err:%d\\n",
\t\t\t\t__func__, ret);
\t\t\tgoto clean_up;
\t\t}

\t\tif (pdata->mi2s_gpio_p[index]) {
\t\t\tif (atomic_read(&(pdata->mi2s_gpio_ref_count[index]))
\t\t\t\t\t\t\t\t\t== 0) {
\t\t\t\tret = msm_cdc_pinctrl_select_active_state(
\t\t\t\t\t\tpdata->mi2s_gpio_p[index]);
\t\t\t\tif (ret) {
\t\t\t\t\tpr_err("%s: MI2S GPIO pinctrl set active failed with %d\\n",
\t\t\t\t\t\t__func__, ret);
\t\t\t\t\tgoto clk_off;
\t\t\t\t}
\t\t\t}
\t\t\tatomic_inc(&(pdata->mi2s_gpio_ref_count[index]));
\t\t\tgpio_enabled = true;
\t\t}
\t}
\tif (!mi2s_intf_conf[index].msm_is_mi2s_master)
\t\tfmt = SND_SOC_DAIFMT_CBM_CFM;
\tret = snd_soc_dai_set_fmt(cpu_dai, fmt);
\tif (ret < 0) {
\t\tpr_err("%s: set fmt cpu dai failed for MI2S (%d), err:%d\\n",
\t\t\t__func__, index, ret);
\t\tgoto clk_off;
\t}

clk_off:
\tif (ret < 0 && first_ref) {
\t\tif (gpio_enabled && pdata->mi2s_gpio_p[index] &&
\t\t    atomic_dec_if_positive(&(pdata->mi2s_gpio_ref_count[index])) == 0)
\t\t\tmsm_cdc_pinctrl_select_sleep_state(pdata->mi2s_gpio_p[index]);
\t\tmsm_mi2s_set_sclk(substream, false);
\t}
clean_up:
\tif (ret < 0) {
\t\tmi2s_intf_conf[index].ref_cnt--;
\t\tif (vote_enabled)
\t\t\tmi2s_disable_audio_vote(substream);
\t}""",
            ),
            (
                """\tif (index < PRIM_MI2S || index >= MI2S_MAX) {
\t\tpr_err("%s:invalid MI2S DAI(%d)\\n", __func__, index);
\t\treturn;
\t}

\tmutex_lock(&mi2s_intf_conf[index].lock);
\tif (--mi2s_intf_conf[index].ref_cnt == 0) {
\t\tif (pdata->mi2s_gpio_p[index]) {
\t\t\tatomic_dec(&(pdata->mi2s_gpio_ref_count[index]));
\t\t\tif (atomic_read(&(pdata->mi2s_gpio_ref_count[index]))
\t\t\t\t\t\t\t\t\t== 0) {
\t\t\t\tret = msm_cdc_pinctrl_select_sleep_state(
\t\t\t\t\t\tpdata->mi2s_gpio_p[index]);
\t\t\t\tif (ret)
\t\t\t\t\tpr_err("%s: MI2S GPIO pinctrl set sleep failed with %d\\n",
\t\t\t\t\t\t__func__, ret);
\t\t\t}
\t\t}""",
                """\tif (index < PRIM_MI2S || index >= MI2S_MAX || !pdata) {
\t\tpr_err("%s:invalid MI2S DAI(%d)\\n", __func__, index);
\t\treturn;
\t}

\tmutex_lock(&mi2s_intf_conf[index].lock);
\tif (!mi2s_intf_conf[index].ref_cnt) {
\t\tmutex_unlock(&mi2s_intf_conf[index].lock);
\t\treturn;
\t}
\tif (--mi2s_intf_conf[index].ref_cnt == 0) {
\t\tif (pdata->mi2s_gpio_p[index]) {
\t\t\tif (atomic_dec_if_positive(
\t\t\t\t&(pdata->mi2s_gpio_ref_count[index])) == 0) {
\t\t\t\tret = msm_cdc_pinctrl_select_sleep_state(
\t\t\t\t\t\tpdata->mi2s_gpio_p[index]);
\t\t\t\tif (ret)
\t\t\t\t\tpr_err("%s: MI2S GPIO pinctrl set sleep failed with %d\\n",
\t\t\t\t\t\t__func__, ret);
\t\t\t}
\t\t}""",
            ),
            (
                """\tpdata = snd_soc_card_get_drvdata(component->card);

\tswitch (dmic_idx) {""",
                """\tpdata = snd_soc_card_get_drvdata(component->card);
\tif (!pdata) {
\t\tdev_err(component->dev, "%s: pdata is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tswitch (dmic_idx) {""",
            ),
            (
                """\tcase SND_SOC_DAPM_PRE_PMU:
\t\t(*dmic_gpio_cnt)++;
\t\tif (*dmic_gpio_cnt == 1) {
\t\t\tret = msm_cdc_pinctrl_select_active_state(
\t\t\t\t\t\tdmic_gpio);
\t\t\tif (ret < 0) {
\t\t\t\tpr_err("%s: gpio set cannot be activated %sd",
\t\t\t\t\t__func__, "dmic_gpio");
\t\t\t\treturn ret;
\t\t\t}
\t\t}

\t\tbreak;
\tcase SND_SOC_DAPM_POST_PMD:
\t\t(*dmic_gpio_cnt)--;
\t\tif (*dmic_gpio_cnt == 0) {""",
                """\tcase SND_SOC_DAPM_PRE_PMU:
\t\t(*dmic_gpio_cnt)++;
\t\tif (*dmic_gpio_cnt == 1) {
\t\t\tret = msm_cdc_pinctrl_select_active_state(
\t\t\t\t\t\tdmic_gpio);
\t\t\tif (ret < 0) {
\t\t\t\t(*dmic_gpio_cnt)--;
\t\t\t\tpr_err("%s: gpio set cannot be activated %sd",
\t\t\t\t\t__func__, "dmic_gpio");
\t\t\t\treturn ret;
\t\t\t}
\t\t}

\t\tbreak;
\tcase SND_SOC_DAPM_POST_PMD:
\t\tif (*dmic_gpio_cnt <= 0)
\t\t\treturn -EINVAL;
\t\t(*dmic_gpio_cnt)--;
\t\tif (*dmic_gpio_cnt == 0) {""",
            ),
            (
                """                                if (!of_device_is_available(np)) {
                                        dev_dbg(cdev, "%s: codec is disabled: %s\\n",
\t\t\t\t\t\t__func__,
\t\t\t\t\t\tnp->full_name);
\t\t\t\t\tdai_link[i].codecs[j].of_node = NULL;
\t\t\t\t\tcontinue;
                                }""",
                """                                if (!of_device_is_available(np)) {
                                        dev_dbg(cdev, "%s: codec is disabled: %s\\n",
\t\t\t\t\t\t__func__,
\t\t\t\t\t\tnp->full_name);
\t\t\t\t\tof_node_put(np);
\t\t\t\t\tdai_link[i].codecs[j].of_node = NULL;
\t\t\t\t\tcontinue;
                                }""",
            ),
            (
                """err_hs_detect:
\tkfree(mbhc_calibration);
\treturn ret;""",
                """err_hs_detect:
\tkfree(mbhc_calibration);
\twcd_mbhc_cfg.calibration = NULL;
\treturn ret;""",
            ),
            (
                """\tstruct msm_asoc_mach_data *pdata =
\t\t\t\tsnd_soc_card_get_drvdata(rtd->card);
\tint wsa_active_devs = 0;

        if (pdata->wsa_max_devs > 0) {""",
                """\tstruct msm_asoc_mach_data *pdata =
\t\t\t\tsnd_soc_card_get_drvdata(rtd->card);
\tint wsa_active_devs = 0;

\tif (!pdata) {
\t\tpr_err("%s: pdata is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

        if (pdata->wsa_max_devs > 0) {""",
            ),
            (
                """\tif (!len) {
\t\tdev_err(card->dev, "%s: invalid ext mclk gpios configuration in DT\\n",
\t\t       __func__);
\t\treturn -EINVAL;
\t}""",
                """\tif (len < sizeof(uint32_t) || (len % sizeof(uint32_t))) {
\t\tdev_err(card->dev, "%s: invalid ext mclk gpios configuration in DT\\n",
\t\t       __func__);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tfor (i = 0; i < pdata->num_ext_mclk_srcs; i++)
\t\tpdata->ext_mclk_srcs[i].gpio_info = NULL;

\tpdata->num_ext_mclk_srcs = 0;

\tif (ext_mclk_gpio_info) {
\t\tfor (i = 0; i < num_ext_mclk_gpios; i++) {
\t\t\tmutex_destroy(&ext_mclk_gpio_info[i].lock);
\t\t\tof_node_put(ext_mclk_gpio_info[i].gpio_p);
\t\t}
\t\tdevm_kfree(card->dev, ext_mclk_gpio_info);
\t\text_mclk_gpio_info = NULL;
\t}""",
                """\tif (pdata->ext_mclk_srcs) {
\t\tfor (i = 0; i < pdata->num_ext_mclk_srcs; i++)
\t\t\tpdata->ext_mclk_srcs[i].gpio_info = NULL;
\t\tdevm_kfree(card->dev, pdata->ext_mclk_srcs);
\t\tpdata->ext_mclk_srcs = NULL;
\t}

\tpdata->num_ext_mclk_srcs = 0;

\tif (ext_mclk_gpio_info) {
\t\tfor (i = 0; i < num_ext_mclk_gpios; i++) {
\t\t\tmutex_destroy(&ext_mclk_gpio_info[i].lock);
\t\t\tof_node_put(ext_mclk_gpio_info[i].gpio_p);
\t\t}
\t\tdevm_kfree(card->dev, ext_mclk_gpio_info);
\t\text_mclk_gpio_info = NULL;
\t}
\tnum_ext_mclk_gpios = 0;""",
            ),
            (
                """\t\tfor (i = 0; i < num_ext_mclk_srcs; i++) {
\t\t\tpdata->ext_mclk_srcs[i].clk_id = ext_mclk_src_info[i].clk_id;
\t\t\tpdata->ext_mclk_srcs[i].clk_root = ext_mclk_src_info[i].clk_root;
\t\t\tpdata->ext_mclk_srcs[i].gpio_info = &ext_mclk_gpio_info[ext_mclk_src_info[i].gpio_idx];""",
                """\t\tfor (i = 0; i < num_ext_mclk_srcs; i++) {
\t\t\tif (!ext_mclk_gpio_info ||
\t\t\t    ext_mclk_src_info[i].gpio_idx >= num_ext_mclk_gpios) {
\t\t\t\tdev_err(card->dev, "%s: invalid gpio idx %u (max %u)\\n",
\t\t\t\t\t__func__, ext_mclk_src_info[i].gpio_idx,
\t\t\t\t\tnum_ext_mclk_gpios);
\t\t\t\tret = -EINVAL;
\t\t\t\tgoto deinit;
\t\t\t}
\t\t\tpdata->ext_mclk_srcs[i].clk_id = ext_mclk_src_info[i].clk_id;
\t\t\tpdata->ext_mclk_srcs[i].clk_root = ext_mclk_src_info[i].clk_root;
\t\t\tpdata->ext_mclk_srcs[i].gpio_info = &ext_mclk_gpio_info[ext_mclk_src_info[i].gpio_idx];""",
            ),
            (
                """\tret = devm_snd_soc_register_card(&pdev->dev, card);
\tif (ret == -EPROBE_DEFER) {
\t\tif (codec_reg_done)
\t\t\tret = -EINVAL;
\t\tgoto err;
\t} else if (ret) {
\t\tdev_err(&pdev->dev, "%s: snd_soc_register_card failed (%d)\\n",
\t\t\t__func__, ret);
\t\tgoto err;
\t}
\tdev_info(&pdev->dev, "%s: Sound card %s registered\\n",
\t\t __func__, card->name);

\t/* Enable ext clk support ONLY after sound card enumeration and
\t * registration has occurred with the internal clock
\t */
\tif (of_property_read_bool(pdev->dev.of_node, "qcom,supports-ext-mclk")) {
\t\tret = lahaina_ext_mclk_cfg_init(card);
\t\tif (ret) {
\t\t\tdev_err(&pdev->dev, "%s: ext mclk cfg init from DT failed: %d\\n",
\t\t\t\t\t__func__, ret);
\t\t\tgoto err;
\t\t}
\t\tpdata->supports_ext_mclk = 1;
\t}""",
                """\tret = snd_soc_register_card(card);
\tif (ret == -EPROBE_DEFER) {
\t\tif (codec_reg_done)
\t\t\tret = -EINVAL;
\t\tgoto err;
\t} else if (ret) {
\t\tdev_err(&pdev->dev, "%s: snd_soc_register_card failed (%d)\\n",
\t\t\t__func__, ret);
\t\tgoto err;
\t}
\tdev_info(&pdev->dev, "%s: Sound card %s registered\\n",
\t\t __func__, card->name);

\t/* Enable ext clk support ONLY after sound card enumeration and
\t * registration has occurred with the internal clock
\t */
\tif (of_property_read_bool(pdev->dev.of_node, "qcom,supports-ext-mclk")) {
\t\tret = lahaina_ext_mclk_cfg_init(card);
\t\tif (ret) {
\t\t\tdev_err(&pdev->dev, "%s: ext mclk cfg init from DT failed: %d\\n",
\t\t\t\t\t__func__, ret);
\t\t\tsnd_soc_unregister_card(card);
\t\t\tgoto err;
\t\t}
\t\tpdata->supports_ext_mclk = 1;
\t}""",
            ),
            (
                """#ifdef CONFIG_TARGET_PRODUCT_TAOYAO
\tif (wcd_mbhc_cfg.enable_usbc_analog)
\t{
\t\tpr_err("%s: Set swap_gnd_mic = msm_usbc_swap_gnd_mic \\n");
\t\twcd_mbhc_cfg.swap_gnd_mic = msm_usbc_swap_gnd_mic;
\t}""",
                """#ifdef CONFIG_TARGET_PRODUCT_TAOYAO
\tif (wcd_mbhc_cfg.enable_usbc_analog)
\t{
\t\tpr_err("%s: Set swap_gnd_mic = msm_usbc_swap_gnd_mic \\n", __func__);
\t\twcd_mbhc_cfg.swap_gnd_mic = msm_usbc_swap_gnd_mic;
\t}""",
            ),
            (
                """static int msm_asoc_machine_remove(struct platform_device *pdev)
{
\tstruct snd_soc_card *card = platform_get_drvdata(pdev);
\tstruct msm_asoc_mach_data *pdata = NULL;

\tpdata = snd_soc_card_get_drvdata(card);""",
                """static int msm_asoc_machine_remove(struct platform_device *pdev)
{
\tstruct snd_soc_card *card = platform_get_drvdata(pdev);
\tstruct msm_asoc_mach_data *pdata = NULL;

\tif (!card)
\t\treturn 0;

\tpdata = snd_soc_card_get_drvdata(card);""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 3. techpack/audio/asoc/msm-audio-effects-q6-v2.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-audio-effects-q6-v2.c",
        "COS17_R9_W2A_AUDIO_EFFECTS_FIX",
        "msm-audio-effects-q6-v2: fix heap overflow on CONFIG_SET break, PBE loop clobber, DoS & NULL checks",
        [
            (
                """int msm_audio_effects_enable_extn(struct audio_client *ac,
\t\t\t\tstruct msm_nt_eff_all_config *effects,
\t\t\t\tbool flag)
{
\tu32 flag_param = flag ? 1 : 0;
\tstruct param_hdr_v3 param_hdr;
\tint rc = 0;

\tpr_debug("%s\\n", __func__);""",
                """int msm_audio_effects_enable_extn(struct audio_client *ac,
\t\t\t\tstruct msm_nt_eff_all_config *effects,
\t\t\t\tbool flag)
{
\tu32 flag_param = flag ? 1 : 0; /* COS17_R9_W2A_AUDIO_EFFECTS_FIX */
\tstruct param_hdr_v3 param_hdr;
\tint rc = 0;

\tpr_debug("%s\\n", __func__);
\tif (!ac || !effects)
\t\treturn -EINVAL;""",
            ),
            # Virtualizer handler entry + header rc check + 3 CONFIG_SET break->continue
            (
                """int msm_audio_effects_virtualizer_handler(struct audio_client *ac,
\t\t\t\tstruct virtualizer_params *virtualizer,
\t\t\t\tlong *values)
{
\tlong *param_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tchar *params = NULL;
\tu8 *updt_params;
\tint rc = 0;
\tint devices = GET_NEXT(values, param_max_offset, rc);
\tint num_commands = GET_NEXT(values, param_max_offset, rc);
\tint i, prev_enable_flag;
\tuint32_t max_params_length = 0;
\tuint32_t params_length = 0;
\tstruct param_hdr_v3 param_hdr;
\tu8 *param_data = NULL;
\tu32 packed_data_size = 0;

\tpr_debug("%s\\n", __func__);
\tif (!ac || (devices == -EINVAL) || (num_commands == -EINVAL)) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
                """int msm_audio_effects_virtualizer_handler(struct audio_client *ac,
\t\t\t\tstruct virtualizer_params *virtualizer,
\t\t\t\tlong *values)
{
\tlong *param_max_offset;
\tchar *params = NULL;
\tu8 *updt_params;
\tint rc = 0;
\tint devices;
\tint num_commands;
\tint i, prev_enable_flag;
\tuint32_t max_params_length = 0;
\tuint32_t params_length = 0;
\tstruct param_hdr_v3 param_hdr;
\tu8 *param_data = NULL;
\tu32 packed_data_size = 0;

\tpr_debug("%s\\n", __func__);
\tif (!ac || !virtualizer || !values) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}
\tparam_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tdevices = GET_NEXT(values, param_max_offset, rc);
\tnum_commands = GET_NEXT(values, param_max_offset, rc);
\tif (rc || (devices == -EINVAL) || num_commands < 0 ||
\t    num_commands > MAX_PP_PARAMS_SZ) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tparam_hdr.module_id = AUDPROC_MODULE_ID_VIRTUALIZER;
\tparam_hdr.instance_id = INSTANCE_ID_0;
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tswitch (command_id) {""",
                """\tparam_hdr.module_id = AUDPROC_MODULE_ID_VIRTUALIZER;
\tparam_hdr.instance_id = INSTANCE_ID_0;
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);

\t\tif (rc)
\t\t\tgoto invalid_config;
\t\tswitch (command_id) {""",
            ),
            (
                """\t\t\tpr_debug("%s: VIRT STRENGTH val: %d\\n",
\t\t\t\t\t__func__, virtualizer->strength);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: VIRT STRENGTH val: %d\\n",
\t\t\t\t\t__func__, virtualizer->strength);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: VIRT OUT_TYPE val:%d\\n",
\t\t\t\t__func__, virtualizer->out_type);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: VIRT OUT_TYPE val:%d\\n",
\t\t\t\t__func__, virtualizer->out_type);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: VIRT GAIN_ADJUST val:%d\\n",
\t\t\t\t__func__, virtualizer->gain_adjust);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: VIRT GAIN_ADJUST val:%d\\n",
\t\t\t\t__func__, virtualizer->gain_adjust);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            # Reverb handler entry + header rc check + 14 CONFIG_SET break->continue
            (
                """int msm_audio_effects_reverb_handler(struct audio_client *ac,
\t\t\t\t     struct reverb_params *reverb,
\t\t\t\t     long *values)
{
\tlong *param_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tchar *params = NULL;
\tu8 *updt_params;
\tint rc = 0;
\tint devices = GET_NEXT(values, param_max_offset, rc);
\tint num_commands = GET_NEXT(values, param_max_offset, rc);
\tint i, prev_enable_flag;
\tuint32_t max_params_length = 0;
\tuint32_t params_length = 0;
\tstruct param_hdr_v3 param_hdr;
\tu8 *param_data = NULL;
\tu32 packed_data_size = 0;

\tpr_debug("%s\\n", __func__);
\tif (!ac || (devices == -EINVAL) || (num_commands == -EINVAL)) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
                """int msm_audio_effects_reverb_handler(struct audio_client *ac,
\t\t\t\t     struct reverb_params *reverb,
\t\t\t\t     long *values)
{
\tlong *param_max_offset;
\tchar *params = NULL;
\tu8 *updt_params;
\tint rc = 0;
\tint devices;
\tint num_commands;
\tint i, prev_enable_flag;
\tuint32_t max_params_length = 0;
\tuint32_t params_length = 0;
\tstruct param_hdr_v3 param_hdr;
\tu8 *param_data = NULL;
\tu32 packed_data_size = 0;

\tpr_debug("%s\\n", __func__);
\tif (!ac || !reverb || !values) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}
\tparam_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tdevices = GET_NEXT(values, param_max_offset, rc);
\tnum_commands = GET_NEXT(values, param_max_offset, rc);
\tif (rc || (devices == -EINVAL) || num_commands < 0 ||
\t    num_commands > MAX_PP_PARAMS_SZ) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tparam_hdr.module_id = AUDPROC_MODULE_ID_REVERB;
\tparam_hdr.instance_id = INSTANCE_ID_0;
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tswitch (command_id) {""",
                """\tparam_hdr.module_id = AUDPROC_MODULE_ID_REVERB;
\tparam_hdr.instance_id = INSTANCE_ID_0;
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);

\t\tif (rc)
\t\t\tgoto invalid_config;
\t\tswitch (command_id) {""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_MODE val:%d\\n",
\t\t\t\t__func__, reverb->mode);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_MODE val:%d\\n",
\t\t\t\t__func__, reverb->mode);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_PRESET val:%d\\n",
\t\t\t\t\t__func__, reverb->preset);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_PRESET val:%d\\n",
\t\t\t\t\t__func__, reverb->preset);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_WET_MIX val:%d\\n",
\t\t\t\t__func__, reverb->wet_mix);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_WET_MIX val:%d\\n",
\t\t\t\t__func__, reverb->wet_mix);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_GAIN_ADJUST val:%d\\n",
\t\t\t\t\t__func__, reverb->gain_adjust);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_GAIN_ADJUST val:%d\\n",
\t\t\t\t\t__func__, reverb->gain_adjust);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_ROOM_LEVEL val:%d\\n",
\t\t\t\t__func__, reverb->room_level);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_ROOM_LEVEL val:%d\\n",
\t\t\t\t__func__, reverb->room_level);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_ROOM_HF_LEVEL val%d\\n",
\t\t\t\t__func__, reverb->room_hf_level);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_ROOM_HF_LEVEL val%d\\n",
\t\t\t\t__func__, reverb->room_hf_level);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_DECAY_TIME val:%d\\n",
\t\t\t\t__func__, reverb->decay_time);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_DECAY_TIME val:%d\\n",
\t\t\t\t__func__, reverb->decay_time);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_DECAY_HF_RATIO val%d\\n",
\t\t\t\t__func__, reverb->decay_hf_ratio);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_DECAY_HF_RATIO val%d\\n",
\t\t\t\t__func__, reverb->decay_hf_ratio);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_REFLECTIONS_LEVEL val:%d\\n",
\t\t\t\t__func__, reverb->reflections_level);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_REFLECTIONS_LEVEL val:%d\\n",
\t\t\t\t__func__, reverb->reflections_level);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_REFLECTIONS_DELAY val:%d\\n",
\t\t\t\t__func__, reverb->reflections_delay);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_REFLECTIONS_DELAY val:%d\\n",
\t\t\t\t__func__, reverb->reflections_delay);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_LEVEL val:%d\\n",
\t\t\t\t__func__, reverb->level);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_LEVEL val:%d\\n",
\t\t\t\t__func__, reverb->level);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s:REVERB_DELAY val:%d\\n",
\t\t\t\t\t__func__, reverb->delay);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s:REVERB_DELAY val:%d\\n",
\t\t\t\t\t__func__, reverb->delay);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_DIFFUSION val:%d\\n",
\t\t\t\t__func__, reverb->diffusion);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_DIFFUSION val:%d\\n",
\t\t\t\t__func__, reverb->diffusion);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: REVERB_DENSITY val:%d\\n",
\t\t\t\t__func__, reverb->density);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: REVERB_DENSITY val:%d\\n",
\t\t\t\t__func__, reverb->density);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            # Bass boost handler entry + header rc check + 2 CONFIG_SET break->continue
            (
                """int msm_audio_effects_bass_boost_handler(struct audio_client *ac,
\t\t\t\t\tstruct bass_boost_params *bass_boost,
\t\t\t\t\tlong *values)
{
\tlong *param_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tchar *params = NULL;
\tu8 *updt_params;
\tint rc = 0;
\tint devices = GET_NEXT(values, param_max_offset, rc);
\tint num_commands = GET_NEXT(values, param_max_offset, rc);
\tint i, prev_enable_flag;
\tuint32_t max_params_length = 0;
\tuint32_t params_length = 0;
\tstruct param_hdr_v3 param_hdr;
\tu8 *param_data = NULL;
\tu32 packed_data_size = 0;

\tpr_debug("%s\\n", __func__);
\tif (!ac || (devices == -EINVAL) || (num_commands == -EINVAL)) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
                """int msm_audio_effects_bass_boost_handler(struct audio_client *ac,
\t\t\t\t\tstruct bass_boost_params *bass_boost,
\t\t\t\t\tlong *values)
{
\tlong *param_max_offset;
\tchar *params = NULL;
\tu8 *updt_params;
\tint rc = 0;
\tint devices;
\tint num_commands;
\tint i, prev_enable_flag;
\tuint32_t max_params_length = 0;
\tuint32_t params_length = 0;
\tstruct param_hdr_v3 param_hdr;
\tu8 *param_data = NULL;
\tu32 packed_data_size = 0;

\tpr_debug("%s\\n", __func__);
\tif (!ac || !bass_boost || !values) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}
\tparam_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tdevices = GET_NEXT(values, param_max_offset, rc);
\tnum_commands = GET_NEXT(values, param_max_offset, rc);
\tif (rc || (devices == -EINVAL) || num_commands < 0 ||
\t    num_commands > MAX_PP_PARAMS_SZ) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tparam_hdr.module_id = AUDPROC_MODULE_ID_BASS_BOOST;
\tparam_hdr.instance_id = INSTANCE_ID_0;
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tswitch (command_id) {""",
                """\tparam_hdr.module_id = AUDPROC_MODULE_ID_BASS_BOOST;
\tparam_hdr.instance_id = INSTANCE_ID_0;
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);

\t\tif (rc)
\t\t\tgoto invalid_config;
\t\tswitch (command_id) {""",
            ),
            (
                """\t\t\tpr_debug("%s: BASS_BOOST_MODE val:%d\\n",
\t\t\t\t__func__, bass_boost->mode);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: BASS_BOOST_MODE val:%d\\n",
\t\t\t\t__func__, bass_boost->mode);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tpr_debug("%s: BASS_BOOST_STRENGTH val:%d\\n",
\t\t\t\t__func__, bass_boost->strength);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: BASS_BOOST_STRENGTH val:%d\\n",
\t\t\t\t__func__, bass_boost->strength);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            # PBE handler entry + header rc check + inner loop j + CONFIG_SET break->continue
            (
                """int msm_audio_effects_pbe_handler(struct audio_client *ac,
\t\t\t\t\tstruct pbe_params *pbe,
\t\t\t\t\tlong *values)
{
\tlong *param_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tchar *params = NULL;
\tu8 *updt_params;
\tint rc = 0;
\tint devices = GET_NEXT(values, param_max_offset, rc);
\tint num_commands = GET_NEXT(values, param_max_offset, rc);
\tint i, prev_enable_flag;
\tuint32_t max_params_length = 0;
\tuint32_t params_length = 0;
\tstruct param_hdr_v3 param_hdr;
\tu8 *param_data = NULL;
\tu32 packed_data_size = 0;
\tint32_t *p_coeffs = NULL;
\tuint32_t lpf_len = 0, hpf_len = 0, bpf_len = 0;
\tuint32_t bsf_len = 0, tsf_len = 0, total_coeffs_len = 0;

\tpr_debug("%s\\n", __func__);
\tif (!ac || (devices == -EINVAL) || (num_commands == -EINVAL)) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
                """int msm_audio_effects_pbe_handler(struct audio_client *ac,
\t\t\t\t\tstruct pbe_params *pbe,
\t\t\t\t\tlong *values)
{
\tlong *param_max_offset;
\tchar *params = NULL;
\tu8 *updt_params;
\tint rc = 0;
\tint devices;
\tint num_commands;
\tint i, prev_enable_flag;
\tuint32_t j;
\tuint32_t max_params_length = 0;
\tuint32_t params_length = 0;
\tstruct param_hdr_v3 param_hdr;
\tu8 *param_data = NULL;
\tu32 packed_data_size = 0;
\tint32_t *p_coeffs = NULL;
\tuint32_t lpf_len = 0, hpf_len = 0, bpf_len = 0;
\tuint32_t bsf_len = 0, tsf_len = 0, total_coeffs_len = 0;

\tpr_debug("%s\\n", __func__);
\tif (!ac || !pbe || !values) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}
\tparam_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tdevices = GET_NEXT(values, param_max_offset, rc);
\tnum_commands = GET_NEXT(values, param_max_offset, rc);
\tif (rc || (devices == -EINVAL) || num_commands < 0 ||
\t    num_commands > MAX_PP_PARAMS_SZ) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tparam_hdr.module_id = AUDPROC_MODULE_ID_PBE;
\tparam_hdr.instance_id = INSTANCE_ID_0;
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tswitch (command_id) {""",
                """\tparam_hdr.module_id = AUDPROC_MODULE_ID_PBE;
\tparam_hdr.instance_id = INSTANCE_ID_0;
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);

\t\tif (rc)
\t\t\tgoto invalid_config;
\t\tswitch (command_id) {""",
            ),
            (
                """\t\t\tfor (i = 0; i < total_coeffs_len; i++) {
\t\t\t\t*p_coeffs++ = GET_NEXT(values, param_max_offset, rc);
\t\t\t}

\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tfor (j = 0; j < total_coeffs_len; j++) {
\t\t\t\t*p_coeffs++ = GET_NEXT(values, param_max_offset, rc);
\t\t\t}

\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            # Popless EQ handler entry + header rc check + 3 CONFIG_SET + EQ_SINGLE_BAND_FREQ
            (
                """int msm_audio_effects_popless_eq_handler(struct audio_client *ac,
\t\t\t\t\t struct eq_params *eq,
\t\t\t\t\t long *values)
{
\tlong *param_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tchar *params = NULL;
\tu8 *updt_params = NULL;
\tint rc = 0;
\tint devices = GET_NEXT(values, param_max_offset, rc);
\tint num_commands = GET_NEXT(values, param_max_offset, rc);
\tint i, prev_enable_flag;
\tuint32_t max_params_length = 0;
\tuint32_t params_length = 0;
\tstruct param_hdr_v3 param_hdr;
\tu8 *param_data = NULL;
\tu32 packed_data_size = 0;
\tu8 *eq_config_data = NULL;
\tu32 *updt_config_data = NULL;
\tint config_param_length, prev_config_param_length = 0;

\tpr_debug("%s\\n", __func__);
\tif (!ac || (devices == -EINVAL) || (num_commands == -EINVAL)) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
                """int msm_audio_effects_popless_eq_handler(struct audio_client *ac,
\t\t\t\t\t struct eq_params *eq,
\t\t\t\t\t long *values)
{
\tlong *param_max_offset;
\tchar *params = NULL;
\tu8 *updt_params = NULL;
\tint rc = 0;
\tint devices;
\tint num_commands;
\tint i, prev_enable_flag;
\tuint32_t max_params_length = 0;
\tuint32_t params_length = 0;
\tstruct param_hdr_v3 param_hdr;
\tu8 *param_data = NULL;
\tu32 packed_data_size = 0;
\tu8 *eq_config_data = NULL;
\tu32 *updt_config_data = NULL;
\tint config_param_length, prev_config_param_length = 0;

\tpr_debug("%s\\n", __func__);
\tif (!ac || !eq || !values) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}
\tparam_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tdevices = GET_NEXT(values, param_max_offset, rc);
\tnum_commands = GET_NEXT(values, param_max_offset, rc);
\tif (rc || (devices == -EINVAL) || num_commands < 0 ||
\t    num_commands > MAX_PP_PARAMS_SZ) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tparam_hdr.module_id = AUDPROC_MODULE_ID_POPLESS_EQUALIZER;
\tparam_hdr.instance_id = INSTANCE_ID_0;
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t idx;
\t\tint j;

\t\tswitch (command_id) {""",
                """\tparam_hdr.module_id = AUDPROC_MODULE_ID_POPLESS_EQUALIZER;
\tparam_hdr.instance_id = INSTANCE_ID_0;
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t idx;
\t\tint j;

\t\tif (rc)
\t\t\tgoto invalid_config;
\t\tswitch (command_id) {""",
            ),
            (
                """\t\t\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\t\t}
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;
\t\t\tconfig_param_length = EQ_CONFIG_PARAM_SZ +""",
                """\t\t\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\t\t}
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;
\t\t\tconfig_param_length = EQ_CONFIG_PARAM_SZ +""",
            ),
            (
                """\t\t\tpr_debug("%s: EQ_BAND_INDEX val:%d\\n",
\t\t\t\t__func__, eq->band_index);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tpr_debug("%s: EQ_BAND_INDEX val:%d\\n",
\t\t\t\t__func__, eq->band_index);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tif (eq->band_index > MAX_EQ_BANDS) {
\t\t\t\tpr_err("EQ_SINGLE_BAND_FREQ:invalid index\\n");
\t\t\t\tbreak;
\t\t\t}
\t\t\teq->freq_millihertz =
\t\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\t\tpr_debug("%s: EQ_SINGLE_BAND_FREQ idx:%d, val:%d\\n",
\t\t\t\t__func__, eq->band_index, eq->freq_millihertz);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tif (eq->band_index > MAX_EQ_BANDS) {
\t\t\t\tpr_err("EQ_SINGLE_BAND_FREQ:invalid index\\n");
\t\t\t\trc = -EINVAL;
\t\t\t\tgoto invalid_config;
\t\t\t}
\t\t\teq->freq_millihertz =
\t\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\t\tpr_debug("%s: EQ_SINGLE_BAND_FREQ idx:%d, val:%d\\n",
\t\t\t\t__func__, eq->band_index, eq->freq_millihertz);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            # Volume handler entry + header rc check + 2 CONFIG_SET + rc continue->goto
            (
                """\tif (!values) {
\t\tpr_err("%s: set audio effects failed, no valid data\\n",
\t\t\t__func__);
\t\treturn -EINVAL;
\t}
\tparam_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tdevices = GET_NEXT(values, param_max_offset, rc);
\tnum_commands = GET_NEXT(values, param_max_offset, rc);
\tif (!ac || (devices == -EINVAL) || (num_commands == -EINVAL)) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
                """\tif (!ac || !vol || !values) {
\t\tpr_err("%s: set audio effects failed, no valid data\\n",
\t\t\t__func__);
\t\treturn -EINVAL;
\t}
\tparam_max_offset = values + MAX_PP_PARAMS_SZ - 1;
\tdevices = GET_NEXT(values, param_max_offset, rc);
\tnum_commands = GET_NEXT(values, param_max_offset, rc);
\tif (rc || (devices == -EINVAL) || num_commands < 0 ||
\t    num_commands > MAX_PP_PARAMS_SZ) {
\t\tpr_err("%s: cannot set audio effects\\n", __func__);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tq6asm_set_soft_volume_module_instance_ids(instance, &param_hdr);
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tswitch (command_id) {""",
                """\tq6asm_set_soft_volume_module_instance_ids(instance, &param_hdr);
\tfor (i = 0; i < num_commands; i++) {
\t\tuint32_t command_id =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t command_config_state =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t index_offset =
\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\tuint32_t length =
\t\t\tGET_NEXT(values, param_max_offset, rc);

\t\tif (rc)
\t\t\tgoto invalid_config;
\t\tswitch (command_id) {""",
            ),
            (
                """\t\t\tvol->master_gain = 0x2000;
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tvol->master_gain = 0x2000;
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\t\tvol->master_gain =
\t\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tbreak;""",
                """\t\t\tvol->master_gain =
\t\t\t\tGET_NEXT(values, param_max_offset, rc);
\t\t\tif (command_config_state != AUDIO_EFFECTS_CONFIG_SET)
\t\t\t\tcontinue;""",
            ),
            (
                """\t\tdefault:
\t\t\tpr_debug_ratelimited("%s: Invalid command id: %d to set config\\n",
\t\t\t\t__func__, command_id);
\t\t\tcontinue;
\t\t}
\t\tif (rc)
\t\t\tcontinue;""",
                """\t\tdefault:
\t\t\tpr_debug_ratelimited("%s: Invalid command id: %d to set config\\n",
\t\t\t\t__func__, command_id);
\t\t\tcontinue;
\t\t}
\t\tif (rc)
\t\t\tgoto invalid_config;""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 4. techpack/audio/asoc/msm-compress-q6-v2.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-compress-q6-v2.c",
        "COS17_R9_W2A_COMPRESS_FIX",
        "msm-compress-q6-v2: fix UAF lock races, OOB copy/chmap/rtic, WMA Pro field, passthrough trigger, div0 & leak",
        [
            (
                """static int msm_compr_send_ddp_cfg(struct audio_client *ac,
\t\t\t\t  struct snd_dec_ddp *ddp,
\t\t\t\t  int stream_id)
{
\tint i, rc;

\tpr_debug("%s\\n", __func__);
\tfor (i = 0; i < ddp->params_length; i++) {""",
                """static int msm_compr_send_ddp_cfg(struct audio_client *ac,
\t\t\t\t  struct snd_dec_ddp *ddp,
\t\t\t\t  int stream_id)
{
\tint i, rc; /* COS17_R9_W2A_COMPRESS_FIX */

\tpr_debug("%s\\n", __func__);
\tif (!ac || !ddp || ddp->params_length > SND_DEC_DDP_MAX_PARAMS)
\t\treturn -EINVAL;
\tfor (i = 0; i < ddp->params_length; i++) {""",
            ),
            (
                """\tac = prtd->audio_client;

\t/*
\t * Token for rest of the compressed commands use to set
\t * session id, stream id, dir etc.
\t */
\tstream_id = q6asm_get_stream_id_from_token(token);

\tpr_debug("%s opcode =%08x\\n", __func__, opcode);
\tswitch (opcode) {
\tcase ASM_DATA_EVENT_WRITE_DONE_V2:
\t\tspin_lock_irqsave(&prtd->lock, flags);

\t\tif (payload[3]) {""",
                """\tac = prtd->audio_client;
\tif (!ac) {
\t\tpr_err("%s: audio_client is NULL\\n", __func__);
\t\treturn;
\t}

\t/*
\t * Token for rest of the compressed commands use to set
\t * session id, stream id, dir etc.
\t */
\tstream_id = q6asm_get_stream_id_from_token(token);

\tpr_debug("%s opcode =%08x\\n", __func__, opcode);
\tswitch (opcode) {
\tcase ASM_DATA_EVENT_WRITE_DONE_V2:
\t\tif (!payload)
\t\t\treturn;
\t\tspin_lock_irqsave(&prtd->lock, flags);

\t\tif (payload[3]) {""",
            ),
            (
                """\tcase ASM_DATA_EVENT_SR_CM_CHANGE_NOTIFY:
\tcase ASM_DATA_EVENT_ENC_SR_CM_CHANGE_NOTIFY: {
\t\tpr_debug("ASM_DATA_EVENT_SR_CM_CHANGE_NOTIFY\\n");
\t\tchan_mode = payload[1] >> 16;""",
                """\tcase ASM_DATA_EVENT_SR_CM_CHANGE_NOTIFY:
\tcase ASM_DATA_EVENT_ENC_SR_CM_CHANGE_NOTIFY: {
\t\tif (!payload)
\t\t\treturn;
\t\tpr_debug("ASM_DATA_EVENT_SR_CM_CHANGE_NOTIFY\\n");
\t\tchan_mode = payload[1] >> 16;""",
            ),
            (
                """\tcase APR_BASIC_RSP_RESULT: {
\t\tswitch (payload[0]) {""",
                """\tcase APR_BASIC_RSP_RESULT: {
\t\tif (!payload)
\t\t\treturn;
\t\tswitch (payload[0]) {""",
            ),
            (
                """static int msm_compr_get_partial_drain_delay(int frame_sz, int sample_rate)
{
\tint delay_time_ms = 0;

\tdelay_time_ms = ((DSP_NUM_OUTPUT_FRAME_BUFFERED * frame_sz * 1000) /
\t\t\tsample_rate) + DSP_PP_BUFFERING_IN_MSEC;""",
                """static int msm_compr_get_partial_drain_delay(int frame_sz, int sample_rate)
{
\tint delay_time_ms = 0;

\tif (sample_rate <= 0 || frame_sz < 0)
\t\treturn 0;

\tdelay_time_ms = (int)div_u64((u64)DSP_NUM_OUTPUT_FRAME_BUFFERED *
\t\t\t(u64)frame_sz * 1000ULL, (u32)sample_rate) +
\t\t\tDSP_PP_BUFFERING_IN_MSEC;""",
            ),
            (
                """\t\twma_pro_cfg.sample_rate = prtd->sample_rate;
\t\tgdec = &(codec_options->generic.reserved[1]);
\t\twma_cfg.avg_bytes_per_sec =
\t\t\t((struct snd_generic_dec_wma *)gdec)->avg_bit_rate/8;""",
                """\t\twma_pro_cfg.sample_rate = prtd->sample_rate;
\t\tgdec = &(codec_options->generic.reserved[1]);
\t\twma_pro_cfg.avg_bytes_per_sec =
\t\t\t((struct snd_generic_dec_wma *)gdec)->avg_bit_rate/8;""",
            ),
            (
                """\tstruct snd_kcontrol *kctl;
\tstruct snd_ctl_elem_value kctl_elem_value;
\tuint16_t target_asm_bit_width = 0;

\tpr_debug("%s: stream_id %d\\n", __func__, ac->stream_id);
\tstream_index = STREAM_ARRAY_INDEX(ac->stream_id);
\tif (stream_index >= MAX_NUMBER_OF_STREAMS) {
\t\tpr_err("%s: Invalid stream index:%d", __func__, stream_index);
\t\treturn -EINVAL;
\t}

\tkctl = snd_soc_card_get_kcontrol(soc_prtd->card,
\t\tDSP_BIT_WIDTH_MIXER_CTL);
\tif (kctl) {
\t\tkctl->get(kctl, &kctl_elem_value);""",
                """\tstruct snd_kcontrol *kctl;
\tstruct snd_ctl_elem_value kctl_elem_value;
\tuint16_t target_asm_bit_width = 0;

\tmemset(&kctl_elem_value, 0, sizeof(kctl_elem_value));
\tpr_debug("%s: stream_id %d\\n", __func__, ac->stream_id);
\tstream_index = STREAM_ARRAY_INDEX(ac->stream_id);
\tif (stream_index >= MAX_NUMBER_OF_STREAMS) {
\t\tpr_err("%s: Invalid stream index:%d", __func__, stream_index);
\t\treturn -EINVAL;
\t}

\tkctl = snd_soc_card_get_kcontrol(soc_prtd->card,
\t\tDSP_BIT_WIDTH_MIXER_CTL);
\tif (kctl && kctl->get) {
\t\tkctl->get(kctl, &kctl_elem_value);""",
            ),
            (
                """\tif (ret < 0) {
\t\tpr_err("Audio Start: Buffer Allocation failed rc = %d\\n", ret);
\t\treturn -ENOMEM;
\t}

\tprtd->byte_offset  = 0;
\tprtd->copied_total = 0;
\tprtd->app_pointer  = 0;
\tprtd->bytes_received = 0;
\tprtd->bytes_sent = 0;
\tprtd->buffer       = ac->port[dir].buf[0].data;""",
                """\tif (ret < 0 || !ac->port[dir].buf || !ac->port[dir].buf[0].data) {
\t\tpr_err("Audio Start: Buffer Allocation failed rc = %d\\n", ret);
\t\treturn -ENOMEM;
\t}

\tprtd->byte_offset  = 0;
\tprtd->copied_total = 0;
\tprtd->app_pointer  = 0;
\tprtd->bytes_received = 0;
\tprtd->bytes_sent = 0;
\tprtd->buffer       = ac->port[dir].buf[0].data;""",
            ),
            (
                """\tif (ret < 0) {
\t\tpr_err("Audio Start: Buffer Allocation failed rc = %d\\n", ret);
\t\treturn -ENOMEM;
\t}

\tprtd->byte_offset    = 0;
\tprtd->received_total = 0;
\tprtd->app_pointer    = 0;
\tprtd->bytes_copied   = 0;
\tprtd->bytes_read     = 0;
\tprtd->bytes_read_offset = 0;
\tprtd->buffer         = ac->port[dir].buf[0].data;""",
                """\tif (ret < 0 || !ac->port[dir].buf || !ac->port[dir].buf[0].data) {
\t\tpr_err("Audio Start: Buffer Allocation failed rc = %d\\n", ret);
\t\treturn -ENOMEM;
\t}

\tprtd->byte_offset    = 0;
\tprtd->received_total = 0;
\tprtd->app_pointer    = 0;
\tprtd->bytes_copied   = 0;
\tprtd->bytes_read     = 0;
\tprtd->bytes_read_offset = 0;
\tprtd->buffer         = ac->port[dir].buf[0].data;""",
            ),
            (
                """\tpdata = snd_soc_component_get_drvdata(component);
\tif (pdata->is_in_use[rtd->dai_link->id] == true) {""",
                """\tpdata = snd_soc_component_get_drvdata(component);
\tif (!pdata || rtd->dai_link->id < 0 ||
\t    rtd->dai_link->id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s: invalid pdata or dai_link id %d\\n",
\t\t\t__func__, rtd->dai_link->id);
\t\treturn -EINVAL;
\t}
\tif (pdata->is_in_use[rtd->dai_link->id] == true) {""",
            ),
            (
                """\tpdata = snd_soc_component_get_drvdata(component);
\tif (!pdata) {
\t\tpr_err("%s: pdata is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tsubsys_state = apr_get_subsys_state();""",
                """\tpdata = snd_soc_component_get_drvdata(component);
\tif (!pdata || rtd->dai_link->id < 0 ||
\t    rtd->dai_link->id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s: pdata is NULL or invalid dai_link id %d\\n",
\t\t\t__func__, rtd->dai_link->id);
\t\treturn -EINVAL;
\t}

\tsubsys_state = apr_get_subsys_state();""",
            ),
            (
                """\t\t\trc = msm_compr_init_pp_params(cstream, ac);
\t\t\tif (rc)
\t\t\t\tpr_err("%s : init PP params failed : %d\\n",
\t\t\t\t\t__func__, rc);
\t\t} else {
\t\t\tmsm_compr_read_buffer(prtd);
\t\t}""",
                """\t\t\trc = msm_compr_init_pp_params(cstream, ac);
\t\t\tif (rc)
\t\t\t\tpr_err("%s : init PP params failed : %d\\n",
\t\t\t\t\t__func__, rc);
\t\t} else if (cstream->direction == SND_COMPRESS_CAPTURE) {
\t\t\tmsm_compr_read_buffer(prtd);
\t\t}""",
            ),
            (
                """\tdstn = prtd->buffer + prtd->app_pointer;
\tif (count < prtd->buffer_size - prtd->app_pointer) {
\t\tif (copy_from_user(dstn, buf, count))""",
                """\tif (count > prtd->buffer_size || prtd->app_pointer >= prtd->buffer_size) {
\t\tpr_err("%s: invalid copy count %zu app_ptr %u buf_sz %u\\n",
\t\t\t__func__, count, prtd->app_pointer, prtd->buffer_size);
\t\treturn -EINVAL;
\t}

\tdstn = prtd->buffer + prtd->app_pointer;
\tif (count < prtd->buffer_size - prtd->app_pointer) {
\t\tif (copy_from_user(dstn, buf, count))""",
            ),
            (
                """\tsource = prtd->buffer + prtd->app_pointer;
\t/* check if we have requested amount of data to copy to user*/
\tif (count <= prtd->received_total - prtd->bytes_copied)\t{
\t\tspin_unlock_irqrestore(&prtd->lock, flags);
\t\tif (copy_to_user(buf, source, count)) {
\t\t\tpr_err("copy_to_user failed");
\t\t\treturn -EFAULT;
\t\t}
\t\tspin_lock_irqsave(&prtd->lock, flags);
\t\tprtd->app_pointer += count;
\t\tif (prtd->app_pointer >= prtd->buffer_size)
\t\t\tprtd->app_pointer -= prtd->buffer_size;
\t\tprtd->bytes_copied += count;
\t}""",
                """\tif (count > prtd->buffer_size || prtd->app_pointer >= prtd->buffer_size) {
\t\tspin_unlock_irqrestore(&prtd->lock, flags);
\t\treturn -EINVAL;
\t}

\tsource = prtd->buffer + prtd->app_pointer;
\t/* check if we have requested amount of data to copy to user*/
\tif (count <= prtd->received_total - prtd->bytes_copied)\t{
\t\tsize_t avail = prtd->buffer_size - prtd->app_pointer;

\t\tspin_unlock_irqrestore(&prtd->lock, flags);
\t\tif (count <= avail) {
\t\t\tif (copy_to_user(buf, source, count)) {
\t\t\t\tpr_err("copy_to_user failed");
\t\t\t\treturn -EFAULT;
\t\t\t}
\t\t} else {
\t\t\tif (copy_to_user(buf, source, avail) ||
\t\t\t    copy_to_user(buf + avail, prtd->buffer,
\t\t\t\t\t count - avail)) {
\t\t\t\tpr_err("copy_to_user failed");
\t\t\t\treturn -EFAULT;
\t\t\t}
\t\t}
\t\tspin_lock_irqsave(&prtd->lock, flags);
\t\tprtd->app_pointer += count;
\t\tif (prtd->app_pointer >= prtd->buffer_size)
\t\t\tprtd->app_pointer -= prtd->buffer_size;
\t\tprtd->bytes_copied += count;
\t}""",
            ),
            (
                """\tif (!metadata || !cstream)
\t\treturn -EINVAL;

\tprtd = cstream->runtime->private_data;""",
                """\tif (!metadata || !cstream || !cstream->runtime)
\t\treturn -EINVAL;

\tprtd = cstream->runtime->private_data;""",
            ),
            (
                """\tif (!codec_options || !cstream)
\t\treturn -EINVAL;

\tprtd = cstream->runtime->private_data;""",
                """\tif (!codec_options || !cstream || !cstream->runtime)
\t\treturn -EINVAL;

\tprtd = cstream->runtime->private_data;""",
            ),
            (
                """\tif (fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received out of bounds fe_id %lu\\n",
\t\t\t__func__, fe_id);
\t\treturn -EINVAL;
\t}

\tcstream = pdata->cstream[fe_id];
\tvolume = pdata->volume[fe_id];

\tvolume[0] = ucontrol->value.integer.value[0];
\tvolume[1] = ucontrol->value.integer.value[1];
\tpr_debug("%s: fe_id %lu left_vol %d right_vol %d\\n",
\t\t __func__, fe_id, volume[0], volume[1]);
\tif (cstream)
\t\tmsm_compr_set_volume(cstream, volume[0], volume[1]);
\treturn 0;""",
                """\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received out of bounds fe_id %lu\\n",
\t\t\t__func__, fe_id);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&pdata->lock);
\tcstream = pdata->cstream[fe_id];
\tvolume = pdata->volume[fe_id];

\tvolume[0] = ucontrol->value.integer.value[0];
\tvolume[1] = ucontrol->value.integer.value[1];
\tpr_debug("%s: fe_id %lu left_vol %d right_vol %d\\n",
\t\t __func__, fe_id, volume[0], volume[1]);
\tif (cstream)
\t\tmsm_compr_set_volume(cstream, volume[0], volume[1]);
\tmutex_unlock(&pdata->lock);
\treturn 0;""",
            ),
            (
                """\tif (fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received out of bound fe_id %lu\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}

\tvolume = pdata->volume[fe_id];""",
                """\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received out of bound fe_id %lu\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}

\tvolume = pdata->volume[fe_id];""",
            ),
            (
                """\tif (!cstream || !dec_params) {
\t\tpr_err("%s: stream or dec_params inactive\\n", __func__);
\t\trc = -EINVAL;
\t\tgoto end;
\t}
\tprtd = cstream->runtime->private_data;""",
                """\tif (!cstream || !cstream->runtime || !dec_params) {
\t\tpr_err("%s: stream or dec_params inactive\\n", __func__);
\t\trc = -EINVAL;
\t\tgoto end;
\t}
\tprtd = cstream->runtime->private_data;""",
            ),
            (
                """\tpr_debug("%s\\n", __func__);
\tif (fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received out of bounds fe_id %lu\\n",
\t\t\t__func__, fe_id);
\t\treturn -EINVAL;
\t}

\tcstream = pdata->cstream[fe_id];
\tdec_params = pdata->dec_params[fe_id];

\tif (!cstream || !dec_params) {
\t\tpr_err("%s: stream or dec_params inactive\\n", __func__);
\t\treturn -EINVAL;
\t}
\tprtd = cstream->runtime->private_data;
\tif (!prtd) {
\t\tpr_err("%s: cannot set dec_params\\n", __func__);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&pdata->lock);""",
                """\tpr_debug("%s\\n", __func__);
\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received out of bounds fe_id %lu\\n",
\t\t\t__func__, fe_id);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&pdata->lock);
\tcstream = pdata->cstream[fe_id];
\tdec_params = pdata->dec_params[fe_id];

\tif (!cstream || !cstream->runtime || !dec_params) {
\t\tpr_err("%s: stream or dec_params inactive\\n", __func__);
\t\trc = -EINVAL;
\t\tgoto end;
\t}
\tprtd = cstream->runtime->private_data;
\tif (!prtd) {
\t\tpr_err("%s: cannot set dec_params\\n", __func__);
\t\trc = -EINVAL;
\t\tgoto end;
\t}""",
            ),
            (
                """\tif (fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received out of bounds fe_id %llu\\n",
\t\t\t__func__, fe_id);
\t\trc = -EINVAL;
\t\tgoto end;
\t}

\tif (pdata->ch_map[fe_id]) {""",
                """\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received out of bounds fe_id %llu\\n",
\t\t\t__func__, fe_id);
\t\trc = -EINVAL;
\t\tgoto end;
\t}

\tif (pdata->ch_map[fe_id]) {""",
            ),
            (
                """\tif (fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s: Received out of bounds fe_id %llu\\n",
\t\t\t__func__, fe_id);
\t\trc = -EINVAL;
\t\tgoto end;
\t}
\tif (pdata->ch_map[fe_id]) {""",
                """\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s: Received out of bounds fe_id %llu\\n",
\t\t\t__func__, fe_id);
\t\trc = -EINVAL;
\t\tgoto end;
\t}
\tif (pdata->ch_map[fe_id]) {""",
            ),
            (
                """\tif (fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received out of bounds invalid fe_id %lu\\n",
\t\t\t__func__, fe_id);
\t\treturn -EINVAL;
\t}

\tcstream = pdata->cstream[fe_id];
\tif (cstream == NULL) {
\t\tpr_err("%s cstream is null\\n", __func__);
\t\treturn -EINVAL;
\t}

\tprtd = cstream->runtime->private_data;
\tif (!prtd) {
\t\tpr_err("%s: prtd is null\\n", __func__);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&pdata->lock);""",
                """\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received out of bounds invalid fe_id %lu\\n",
\t\t\t__func__, fe_id);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&pdata->lock);
\tcstream = pdata->cstream[fe_id];
\tif (cstream == NULL || !cstream->runtime) {
\t\tpr_err("%s cstream is null\\n", __func__);
\t\tret = -EINVAL;
\t\tgoto done;
\t}

\tprtd = cstream->runtime->private_data;
\tif (!prtd) {
\t\tpr_err("%s: prtd is null\\n", __func__);
\t\tret = -EINVAL;
\t\tgoto done;
\t}""",
            ),
            (
                """\tmemcpy(&param_length, ucontrol->value.bytes.data,
\t\tsizeof(param_length));
\tif ((param_length + sizeof(param_length))
\t\t>= sizeof(ucontrol->value.bytes.data)) {""",
                """\tmemcpy(&param_length, ucontrol->value.bytes.data,
\t\tsizeof(param_length));
\tif (param_length <= 0 ||
\t    (size_t)param_length > (sizeof(ucontrol->value.bytes.data) -
\t\t\t\t    sizeof(param_length))) {""",
            ),
            (
                """\tpdata = snd_soc_component_get_drvdata(component);
\tpdata->ch_map[rtd->dai_link->id] =
\t\t kzalloc(sizeof(struct msm_compr_ch_map), GFP_KERNEL);""",
                """\tpdata = snd_soc_component_get_drvdata(component);
\tif (!pdata || rtd->dai_link->id < 0 ||
\t    rtd->dai_link->id >= MSM_FRONTEND_DAI_MAX) {
\t\tkfree(mixer_str);
\t\treturn -EINVAL;
\t}
\tpdata->ch_map[rtd->dai_link->id] =
\t\t kzalloc(sizeof(struct msm_compr_ch_map), GFP_KERNEL);""",
            ),
            (
                """\tchmixer_pspd = msm_compr_get_chmixer(pdata, fe_id);
\tif (!chmixer_pspd) {
\t\tpr_err("%s: invalid chmixer_pspd in pdata", __func__);
\t\treturn -EINVAL;
\t}

\tchmixer_pspd->enable = ucontrol->value.integer.value[0];
\tchmixer_pspd->rule = ucontrol->value.integer.value[1];
\tchmixer_pspd->input_channel = ucontrol->value.integer.value[2];
\tchmixer_pspd->output_channel = ucontrol->value.integer.value[3];
\tchmixer_pspd->port_idx = ucontrol->value.integer.value[4];

\tif (chmixer_pspd->input_channel < 0 ||
\t\tchmixer_pspd->input_channel > PCM_FORMAT_MAX_NUM_CHANNEL_V8 ||
\t\tchmixer_pspd->output_channel < 0 ||
\t\tchmixer_pspd->output_channel > PCM_FORMAT_MAX_NUM_CHANNEL_V8) {
\t\tpr_err("%s: Invalid channels, in %d, out %d\\n",
\t\t\t\t__func__, chmixer_pspd->input_channel,
\t\t\t\tchmixer_pspd->output_channel);
\t\treturn -EINVAL;
\t}

\tif (chmixer_pspd->enable) {
\t\tif (session_type == SESSION_TYPE_RX &&
\t\t\t!chmixer_pspd->override_in_ch_map) {
\t\t\tif (pdata->ch_map[fe_id]->set_ch_map) {
\t\t\t\tfor (i = 0; i < PCM_FORMAT_MAX_NUM_CHANNEL_V8; i++)
\t\t\t\t\tchmixer_pspd->in_ch_map[i] =
\t\t\t\t\t\tpdata->ch_map[fe_id]->channel_map[i];
\t\t\t} else {
\t\t\t\tq6asm_map_channels(asm_ch_map,
\t\t\t\t\tchmixer_pspd->input_channel, false);
\t\t\t\tfor (i = 0; i < PCM_FORMAT_MAX_NUM_CHANNEL_V8; i++)
\t\t\t\t\tchmixer_pspd->in_ch_map[i] = asm_ch_map[i];
\t\t\t}
\t\t\tchmixer_pspd->override_in_ch_map = true;
\t\t\treset_override_in_ch_map = true;
\t\t} else if (session_type == SESSION_TYPE_TX &&
\t\t\t\t!chmixer_pspd->override_out_ch_map) {
\t\t\tif (pdata->ch_map[fe_id]->set_ch_map) {
\t\t\t\tfor (i = 0; i < PCM_FORMAT_MAX_NUM_CHANNEL_V8; i++)
\t\t\t\t\tchmixer_pspd->out_ch_map[i] =
\t\t\t\t\t\tpdata->ch_map[fe_id]->channel_map[i];
\t\t\t} else {
\t\t\t\tq6asm_map_channels(asm_ch_map,
\t\t\t\t\tchmixer_pspd->output_channel, false);
\t\t\t\tfor (i = 0; i < PCM_FORMAT_MAX_NUM_CHANNEL_V8; i++)
\t\t\t\t\tchmixer_pspd->out_ch_map[i] = asm_ch_map[i];
\t\t\t}
\t\t\tchmixer_pspd->override_out_ch_map = true;
\t\t\treset_override_out_ch_map = true;
\t\t}
\t} else {
\t\tchmixer_pspd->override_out_ch_map = false;
\t\tchmixer_pspd->override_in_ch_map = false;
\t}

\t/* cache value and take effect during adm_open stage */
\tmsm_pcm_routing_set_channel_mixer_cfg(fe_id,
\t\t\tsession_type,
\t\t\tchmixer_pspd);

\tcstream = pdata->cstream[fe_id];
\tif (chmixer_pspd->enable && cstream && cstream->runtime) {
\t\tprtd = cstream->runtime->private_data;

\t\tif (prtd && prtd->audio_client) {
\t\t\tstream_id = prtd->audio_client->session;
\t\t\tbe_id = chmixer_pspd->port_idx;
#ifdef CONFIG_PLATFORM_AUTO
\t\t\tmsm_pcm_routing_set_channel_mixer_runtime(fe_id, be_id,
\t\t\t\t\tstream_id, session_type, chmixer_pspd);
#else
\t\t\tmsm_pcm_routing_set_channel_mixer_runtime(be_id,
\t\t\t\t\tstream_id, session_type, chmixer_pspd);
#endif
\t\t}
\t}

\tif (reset_override_out_ch_map)
\t\tchmixer_pspd->override_out_ch_map = false;
\tif (reset_override_in_ch_map)
\t\tchmixer_pspd->override_in_ch_map = false;

\treturn ret;""",
                """\tif (fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s: invalid fe_id %llu\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}

\tchmixer_pspd = msm_compr_get_chmixer(pdata, fe_id);
\tif (!chmixer_pspd) {
\t\tpr_err("%s: invalid chmixer_pspd in pdata", __func__);
\t\treturn -EINVAL;
\t}

\tif (ucontrol->value.integer.value[2] < 0 ||
\t    ucontrol->value.integer.value[2] > PCM_FORMAT_MAX_NUM_CHANNEL_V8 ||
\t    ucontrol->value.integer.value[3] < 0 ||
\t    ucontrol->value.integer.value[3] > PCM_FORMAT_MAX_NUM_CHANNEL_V8) {
\t\tpr_err("%s: Invalid channels, in %ld, out %ld\\n",
\t\t\t\t__func__, ucontrol->value.integer.value[2],
\t\t\t\tucontrol->value.integer.value[3]);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&pdata->lock);
\tchmixer_pspd->enable = ucontrol->value.integer.value[0];
\tchmixer_pspd->rule = ucontrol->value.integer.value[1];
\tchmixer_pspd->input_channel = ucontrol->value.integer.value[2];
\tchmixer_pspd->output_channel = ucontrol->value.integer.value[3];
\tchmixer_pspd->port_idx = ucontrol->value.integer.value[4];

\tif (chmixer_pspd->enable) {
\t\tif (session_type == SESSION_TYPE_RX &&
\t\t\t!chmixer_pspd->override_in_ch_map) {
\t\t\tif (pdata->ch_map[fe_id] && pdata->ch_map[fe_id]->set_ch_map) {
\t\t\t\tfor (i = 0; i < PCM_FORMAT_MAX_NUM_CHANNEL_V8; i++)
\t\t\t\t\tchmixer_pspd->in_ch_map[i] =
\t\t\t\t\t\tpdata->ch_map[fe_id]->channel_map[i];
\t\t\t} else {
\t\t\t\tq6asm_map_channels(asm_ch_map,
\t\t\t\t\tchmixer_pspd->input_channel, false);
\t\t\t\tfor (i = 0; i < PCM_FORMAT_MAX_NUM_CHANNEL_V8; i++)
\t\t\t\t\tchmixer_pspd->in_ch_map[i] = asm_ch_map[i];
\t\t\t}
\t\t\tchmixer_pspd->override_in_ch_map = true;
\t\t\treset_override_in_ch_map = true;
\t\t} else if (session_type == SESSION_TYPE_TX &&
\t\t\t\t!chmixer_pspd->override_out_ch_map) {
\t\t\tif (pdata->ch_map[fe_id] && pdata->ch_map[fe_id]->set_ch_map) {
\t\t\t\tfor (i = 0; i < PCM_FORMAT_MAX_NUM_CHANNEL_V8; i++)
\t\t\t\t\tchmixer_pspd->out_ch_map[i] =
\t\t\t\t\t\tpdata->ch_map[fe_id]->channel_map[i];
\t\t\t} else {
\t\t\t\tq6asm_map_channels(asm_ch_map,
\t\t\t\t\tchmixer_pspd->output_channel, false);
\t\t\t\tfor (i = 0; i < PCM_FORMAT_MAX_NUM_CHANNEL_V8; i++)
\t\t\t\t\tchmixer_pspd->out_ch_map[i] = asm_ch_map[i];
\t\t\t}
\t\t\tchmixer_pspd->override_out_ch_map = true;
\t\t\treset_override_out_ch_map = true;
\t\t}
\t} else {
\t\tchmixer_pspd->override_out_ch_map = false;
\t\tchmixer_pspd->override_in_ch_map = false;
\t}

\t/* cache value and take effect during adm_open stage */
\tmsm_pcm_routing_set_channel_mixer_cfg(fe_id,
\t\t\tsession_type,
\t\t\tchmixer_pspd);

\tcstream = pdata->cstream[fe_id];
\tif (chmixer_pspd->enable && cstream && cstream->runtime) {
\t\tprtd = cstream->runtime->private_data;

\t\tif (prtd && prtd->audio_client) {
\t\t\tstream_id = prtd->audio_client->session;
\t\t\tbe_id = chmixer_pspd->port_idx;
#ifdef CONFIG_PLATFORM_AUTO
\t\t\tmsm_pcm_routing_set_channel_mixer_runtime(fe_id, be_id,
\t\t\t\t\tstream_id, session_type, chmixer_pspd);
#else
\t\t\tmsm_pcm_routing_set_channel_mixer_runtime(be_id,
\t\t\t\t\tstream_id, session_type, chmixer_pspd);
#endif
\t\t}
\t}

\tif (reset_override_out_ch_map)
\t\tchmixer_pspd->override_out_ch_map = false;
\tif (reset_override_in_ch_map)
\t\tchmixer_pspd->override_in_ch_map = false;

\tmutex_unlock(&pdata->lock);
\treturn ret;""",
            ),
            (
                """\tif (!pdata) {
\t\tpr_err("%s: platform data not populated\\n", __func__);
\t\treturn -EINVAL;
\t}

\tif (!pdata->chmixer_pspd[rtd->dai_link->id]) {""",
                """\tif (!pdata || rtd->dai_link->id < 0 ||
\t    rtd->dai_link->id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s: platform data not populated or invalid id %d\\n",
\t\t\t__func__, rtd->dai_link->id);
\t\treturn -EINVAL;
\t}

\tif (!pdata->chmixer_pspd[rtd->dai_link->id]) {""",
            ),
            (
                """\tif (pdata) {
\t\tfor (i = 0; i < MSM_FRONTEND_DAI_MM_SIZE; i++)
\t\t\tkfree(pdata->chmixer_pspd[i]);
\t\tmutex_destroy(&pdata->lock);""",
                """\tif (pdata) {
\t\tfor (i = 0; i < MSM_FRONTEND_DAI_MAX; i++)
\t\t\tkfree(pdata->ch_map[i]);
\t\tfor (i = 0; i < MSM_FRONTEND_DAI_MM_SIZE; i++)
\t\t\tkfree(pdata->chmixer_pspd[i]);
\t\tmutex_destroy(&pdata->lock);""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 5. techpack/audio/asoc/msm-dai-q6-hdmi-v2.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-dai-q6-hdmi-v2.c",
        "COS17_R9_W2A_DAI_HDMI_FIX",
        "msm-dai-q6-hdmi-v2: fix probe OOM fallthrough, NULL derefs, switch default & kctl bounds",
        [
            (
                """\tif (!dai_data) {
\t\tpr_err("%s: dai_data is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tdai_data->port_config.hdmi_multi_ch.datatype = value;""",
                """\tif (!dai_data) { /* COS17_R9_W2A_DAI_HDMI_FIX */
\t\tpr_err("%s: dai_data is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}
\tif (value < 0 || value > 1)
\t\treturn -EINVAL;

\tdai_data->port_config.hdmi_multi_ch.datatype = value;""",
            ),
            (
                """\tif (!dai_data) {
\t\tpr_err("%s: dai_data is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tdai_data->ca.ca = ucontrol->value.integer.value[0];""",
                """\tif (!dai_data) {
\t\tpr_err("%s: dai_data is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}
\tif (ucontrol->value.integer.value[0] < 0 ||
\t    ucontrol->value.integer.value[0] > HDMI_RX_CA_MAX)
\t\treturn -EINVAL;

\tdai_data->ca.ca = ucontrol->value.integer.value[0];""",
            ),
            (
                """\tstruct snd_soc_dai *dai = kcontrol->private_data;
\tstruct msm_dai_q6_hdmi_dai_data *dai_data = dev_get_drvdata(dai->dev);

\tif (!test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {""",
                """\tstruct snd_soc_dai *dai = kcontrol->private_data;
\tstruct msm_dai_q6_hdmi_dai_data *dai_data;

\tif (!dai || !dai->dev)
\t\tgoto done;
\tdai_data = dev_get_drvdata(dai->dev);
\tif (!dai_data)
\t\tgoto done;

\tif (!test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {""",
            ),
            (
                """static int msm_dai_q6_hdmi_hw_params(struct snd_pcm_substream *substream,
\t\t\t\tstruct snd_pcm_hw_params *params,
\t\t\t\tstruct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_hdmi_dai_data *dai_data = dev_get_drvdata(dai->dev);

\tdai_data->channels = params_channels(params);
\tdai_data->rate = params_rate(params);
\tdai_data->port_config.hdmi_multi_ch.reserved = 0;
\tdai_data->port_config.hdmi_multi_ch.hdmi_cfg_minor_version = 1;
\tdai_data->port_config.hdmi_multi_ch.sample_rate = dai_data->rate;
\tswitch (params_format(params)) {
\tcase SNDRV_PCM_FORMAT_S16_LE:
\t\tdai_data->port_config.hdmi_multi_ch.bit_width = 16;
\t\tbreak;
\tcase SNDRV_PCM_FORMAT_S24_LE:
\tcase SNDRV_PCM_FORMAT_S24_3LE:
\t\tdai_data->port_config.hdmi_multi_ch.bit_width = 24;
\t\tbreak;
\t}""",
                """static int msm_dai_q6_hdmi_hw_params(struct snd_pcm_substream *substream,
\t\t\t\tstruct snd_pcm_hw_params *params,
\t\t\t\tstruct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_hdmi_dai_data *dai_data = dev_get_drvdata(dai->dev);

\tif (!dai_data)
\t\treturn -EINVAL;

\tdai_data->channels = params_channels(params);
\tdai_data->rate = params_rate(params);
\tdai_data->port_config.hdmi_multi_ch.reserved = 0;
\tdai_data->port_config.hdmi_multi_ch.hdmi_cfg_minor_version = 1;
\tdai_data->port_config.hdmi_multi_ch.sample_rate = dai_data->rate;
\tswitch (params_format(params)) {
\tcase SNDRV_PCM_FORMAT_S16_LE:
\t\tdai_data->port_config.hdmi_multi_ch.bit_width = 16;
\t\tbreak;
\tcase SNDRV_PCM_FORMAT_S24_LE:
\tcase SNDRV_PCM_FORMAT_S24_3LE:
\t\tdai_data->port_config.hdmi_multi_ch.bit_width = 24;
\t\tbreak;
\tdefault:
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """static void msm_dai_q6_hdmi_shutdown(struct snd_pcm_substream *substream,
\t\t\t\tstruct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_hdmi_dai_data *dai_data = dev_get_drvdata(dai->dev);
\tint rc = 0;

\tif (!test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {""",
                """static void msm_dai_q6_hdmi_shutdown(struct snd_pcm_substream *substream,
\t\t\t\tstruct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_hdmi_dai_data *dai_data = dev_get_drvdata(dai->dev);
\tint rc = 0;

\tif (!dai_data)
\t\treturn;

\tif (!test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {""",
            ),
            (
                """static int msm_dai_q6_hdmi_prepare(struct snd_pcm_substream *substream,
\t\tstruct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_hdmi_dai_data *dai_data = dev_get_drvdata(dai->dev);
\tint rc = 0;""",
                """static int msm_dai_q6_hdmi_prepare(struct snd_pcm_substream *substream,
\t\tstruct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_hdmi_dai_data *dai_data = dev_get_drvdata(dai->dev);
\tint rc = 0;

\tif (!dai_data)
\t\treturn -EINVAL;""",
            ),
            (
                """\tif (!dai || !dai->driver) {
\t\tpr_err("%s: dai or dai->driver is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}
\tdai_data = kzalloc(sizeof(struct msm_dai_q6_hdmi_dai_data),
\t\tGFP_KERNEL);

\tif (!dai_data) {
\t\tdev_err(dai->dev, "DAI-%d: fail to allocate dai data\\n",
\t\tdai->id);
\t\trc = -ENOMEM;
\t} else
\t\tdev_set_drvdata(dai->dev, dai_data);""",
                """\tif (!dai || !dai->driver || !dai->dev || !dai->component ||
\t    !dai->component->card || !dai->component->card->snd_card) {
\t\tpr_err("%s: dai or card context is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}
\tdai_data = kzalloc(sizeof(struct msm_dai_q6_hdmi_dai_data),
\t\tGFP_KERNEL);

\tif (!dai_data) {
\t\tdev_err(dai->dev, "DAI-%d: fail to allocate dai data\\n",
\t\tdai->id);
\t\treturn -ENOMEM;
\t}
\tdev_set_drvdata(dai->dev, dai_data);""",
            ),
            (
                """static int msm_dai_q6_hdmi_dai_remove(struct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_hdmi_dai_data *dai_data;
\tint rc;

\tdai_data = dev_get_drvdata(dai->dev);

\t/* If AFE port is still up, close it */
\tif (test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\trc = afe_close(get_port_id(dai->id)); /* can block */
\t\tif (rc < 0)
\t\t\tdev_err(dai->dev, "fail to close AFE port\\n");

\t\tclear_bit(STATUS_PORT_STARTED, dai_data->status_mask);
\t}
\tkfree(dai_data);

\treturn 0;
}""",
                """static int msm_dai_q6_hdmi_dai_remove(struct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_hdmi_dai_data *dai_data;
\tint rc;

\tdai_data = dev_get_drvdata(dai->dev);
\tif (!dai_data)
\t\treturn 0;

\t/* If AFE port is still up, close it */
\tif (test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\trc = afe_close(get_port_id(dai->id)); /* can block */
\t\tif (rc < 0)
\t\t\tdev_err(dai->dev, "fail to close AFE port\\n");

\t\tclear_bit(STATUS_PORT_STARTED, dai_data->status_mask);
\t}
\tdev_set_drvdata(dai->dev, NULL);
\tkfree(dai_data);

\treturn 0;
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 6. techpack/audio/asoc/msm-dai-q6-v2.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-dai-q6-v2.c",
        "COS17_R9_W2A_DAI_Q6_FIX",
        "msm-dai-q6-v2: fix CDC DMA SetCalMode type confusion, format bugs, AUXPCM_DISABLE unregister, TDM/MI2S/knew leaks & NULL checks",
        [
            (
                """struct msm_dai_q6_cdc_dma_dai_data {
\tDECLARE_BITMAP(status_mask, STATUS_MAX);
\tDECLARE_BITMAP(hwfree_status, STATUS_MAX);
\tu32 rate;
\tu32 channels;
\tu32 bitwidth;
\tu32 is_island_dai;
\tu32 xt_logging_disable;
\tunion afe_port_config port_config;
\tu32 cdc_dma_data_align;
};""",
                """struct msm_dai_q6_cdc_dma_dai_data {
\tDECLARE_BITMAP(status_mask, STATUS_MAX); /* COS17_R9_W2A_DAI_Q6_FIX */
\tDECLARE_BITMAP(hwfree_status, STATUS_MAX);
\tu32 rate;
\tu32 channels;
\tu32 bitwidth;
\tu32 is_island_dai;
\tu32 xt_logging_disable;
\tu32 cal_mode;
\tunion afe_port_config port_config;
\tu32 cdc_dma_data_align;
};""",
            ),
            (
                """\trc = msm_dai_q6_auxpcm_set_clk(aux_dai_data,
\t\t\t\t       aux_dai_data->tx_pid, true);
\tif (rc < 0) {
\t\tdev_err(dai->dev,
\t\t\t"%s:afe_set_lpass_clock on TX pcm_src_clk failed\\n",
\t\t\t__func__);
\t\tgoto fail;
\t}""",
                """\trc = msm_dai_q6_auxpcm_set_clk(aux_dai_data,
\t\t\t\t       aux_dai_data->tx_pid, true);
\tif (rc < 0) {
\t\tdev_err(dai->dev,
\t\t\t"%s:afe_set_lpass_clock on TX pcm_src_clk failed\\n",
\t\t\t__func__);
\t\tmsm_dai_q6_auxpcm_set_clk(aux_dai_data,
\t\t\t\t\t  aux_dai_data->rx_pid, false);
\t\tgoto fail;
\t}""",
            ),
            (
                """static int msm_dai_q6_power_mode_get(struct snd_kcontrol *kcontrol,
\t\t\t\t      struct snd_ctl_elem_value *ucontrol)
{
\tint value;
\tu16 port_id = (u16)kcontrol->private_value;""",
                """static int msm_dai_q6_power_mode_get(struct snd_kcontrol *kcontrol,
\t\t\t\t      struct snd_ctl_elem_value *ucontrol)
{
\tint value = 0;
\tu16 port_id = (u16)kcontrol->private_value;""",
            ),
            (
                """static int msm_dai_q6_island_mode_get(struct snd_kcontrol *kcontrol,
\t\t\t\t      struct snd_ctl_elem_value *ucontrol)
{
\tint value;
\tu16 port_id = (u16)kcontrol->private_value;""",
                """static int msm_dai_q6_island_mode_get(struct snd_kcontrol *kcontrol,
\t\t\t\t      struct snd_ctl_elem_value *ucontrol)
{
\tint value = 0;
\tu16 port_id = (u16)kcontrol->private_value;""",
            ),
            (
                """\tmsm_dai_q6_set_dai_id(dai);
\tdai_data = dev_get_drvdata(dai->dev);

\tif (dai_data->is_island_dai)
\t\trc = msm_dai_q6_add_island_mx_ctls(
\t\t\t\t\t\tdai->component->card->snd_card,
\t\t\t\t\t\tdai->name, dai_data->tx_pid,
\t\t\t\t\t\t(void *)dai_data);""",
                """\tmsm_dai_q6_set_dai_id(dai);
\tdai_data = dev_get_drvdata(dai->dev);
\tif (!dai_data)
\t\treturn -EINVAL;

\tif (dai_data->is_island_dai && dai->component &&
\t    dai->component->card && dai->component->card->snd_card)
\t\trc = msm_dai_q6_add_island_mx_ctls(
\t\t\t\t\t\tdai->component->card->snd_card,
\t\t\t\t\t\tdai->name, dai_data->tx_pid,
\t\t\t\t\t\t(void *)dai_data);""",
            ),
            (
                """\tevt = (struct msm_dai_q6_spdif_event_msg *)payload;
\tdai_data = (struct msm_dai_q6_spdif_dai_data *)private_data;

\tpreemph_old = GET_PREEMPH(dai_data->fmt_event.channel_status[0]);""",
                """\tevt = (struct msm_dai_q6_spdif_event_msg *)payload;
\tdai_data = (struct msm_dai_q6_spdif_dai_data *)private_data;
\tif (!evt || !dai_data)
\t\treturn;

\tpreemph_old = GET_PREEMPH(dai_data->fmt_event.channel_status[0]);""",
            ),
            (
                """\tret = snprintf(buf, MSM_DAI_SYSFS_ENTRY_MAX_LEN, "%d\\n",
\t\tdai_data->fmt_event.status);""",
                """\tret = scnprintf(buf, MSM_DAI_SYSFS_ENTRY_MAX_LEN, "%d\\n",
\t\tdai_data->fmt_event.status);""",
            ),
            (
                """\tret = snprintf(buf, MSM_DAI_SYSFS_ENTRY_MAX_LEN, "%d\\n",
\t\tdai_data->fmt_event.data_format);""",
                """\tret = scnprintf(buf, MSM_DAI_SYSFS_ENTRY_MAX_LEN, "%d\\n",
\t\tdai_data->fmt_event.data_format);""",
            ),
            (
                """\tret = snprintf(buf, MSM_DAI_SYSFS_ENTRY_MAX_LEN, "%d\\n",
\t\tdai_data->fmt_event.sample_rate);""",
                """\tret = scnprintf(buf, MSM_DAI_SYSFS_ENTRY_MAX_LEN, "%d\\n",
\t\tdai_data->fmt_event.sample_rate);""",
            ),
            (
                """\tret = snprintf(buf, MSM_DAI_SYSFS_ENTRY_MAX_LEN, "%d\\n", preemph);""",
                """\tret = scnprintf(buf, MSM_DAI_SYSFS_ENTRY_MAX_LEN, "%d\\n", preemph);""",
            ),
            (
                """\tif (!dai->dev) {
\t\tpr_err("%s: Invalid params dai dev\\n", __func__);
\t\treturn -EINVAL;
\t}

\tdai_data = kzalloc(sizeof(struct msm_dai_q6_spdif_dai_data),""",
                """\tif (!dai->dev || !dai->component || !dai->component->card ||
\t    !dai->component->card->snd_card) {
\t\tpr_err("%s: Invalid params dai dev or card\\n", __func__);
\t\treturn -EINVAL;
\t}

\tdai_data = kzalloc(sizeof(struct msm_dai_q6_spdif_dai_data),""",
            ),
            (
                """static int msm_dai_q6_spdif_dai_remove(struct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_spdif_dai_data *dai_data;
\tint rc;

\tdai_data = dev_get_drvdata(dai->dev);

\t/* If AFE port is still up, close it */""",
                """static int msm_dai_q6_spdif_dai_remove(struct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_spdif_dai_data *dai_data;
\tint rc;

\tdai_data = dev_get_drvdata(dai->dev);
\tif (!dai_data)
\t\treturn 0;

\t/* If AFE port is still up, close it */""",
            ),
            (
                """\tmsm_dai_q6_spdif_sysfs_remove(dai, dai_data);

\tkfree(dai_data);

\treturn 0;
}""",
                """\tmsm_dai_q6_spdif_sysfs_remove(dai, dai_data);

\tdev_set_drvdata(dai->dev, NULL);
\tkfree(dai_data);

\treturn 0;
}""",
            ),
            (
                """\tdefault:
\t\treturn -EINVAL;
\t\tpr_err("%s: err channels %d\\n",
\t\t\t__func__, dai_data->channels);
\t\tbreak;""",
                """\tdefault:
\t\tpr_err("%s: err channels %d\\n",
\t\t\t__func__, dai_data->channels);
\t\treturn -EINVAL;""",
            ),
            (
                """static int msm_dai_q6_i2s_hw_params(struct snd_pcm_hw_params *params,
\t\t\t\t    struct snd_soc_dai *dai, int stream)
{
\tstruct msm_dai_q6_dai_data *dai_data = dev_get_drvdata(dai->dev);
\tstruct msm_i2s_data *i2s_pdata =
\t\t\t(struct msm_i2s_data *) dai->dev->platform_data;

\tdai_data->channels = params_channels(params);""",
                """static int msm_dai_q6_i2s_hw_params(struct snd_pcm_hw_params *params,
\t\t\t\t    struct snd_soc_dai *dai, int stream)
{
\tstruct msm_dai_q6_dai_data *dai_data = dev_get_drvdata(dai->dev);
\tstruct msm_i2s_data *i2s_pdata =
\t\t\t(struct msm_i2s_data *) dai->dev->platform_data;

\tif (!dai_data || !i2s_pdata)
\t\treturn -EINVAL;

\tdai_data->channels = params_channels(params);""",
            ),
            (
                """static int msm_dai_q6_cal_info_get(struct snd_kcontrol *kcontrol,
\t\t\t\t    struct snd_ctl_elem_value *ucontrol)
{
\tstruct msm_dai_q6_dai_data *dai_data = kcontrol->private_data;

\tucontrol->value.integer.value[0] = dai_data->cal_mode;
\treturn 0;
}""",
                """static int msm_dai_q6_cal_info_get(struct snd_kcontrol *kcontrol,
\t\t\t\t    struct snd_ctl_elem_value *ucontrol)
{
\tstruct msm_dai_q6_dai_data *dai_data = kcontrol->private_data;

\tif (!dai_data)
\t\treturn -EINVAL;
\tucontrol->value.integer.value[0] = dai_data->cal_mode;
\treturn 0;
}

static int msm_dai_q6_cdc_dma_cal_info_put(struct snd_kcontrol *kcontrol,
\t\t\t\t\t   struct snd_ctl_elem_value *ucontrol)
{
\tstruct msm_dai_q6_cdc_dma_dai_data *dai_data = kcontrol->private_data;
\tu16 port_id = ((struct soc_enum *)kcontrol->private_value)->reg;

\tif (!dai_data)
\t\treturn -EINVAL;
\tdai_data->cal_mode = ucontrol->value.integer.value[0];
\tpr_debug("%s: setting cdc_dma cal_mode to %d\\n",
\t\t __func__, dai_data->cal_mode);
\tafe_set_cal_mode(port_id, dai_data->cal_mode);

\treturn 0;
}

static int msm_dai_q6_cdc_dma_cal_info_get(struct snd_kcontrol *kcontrol,
\t\t\t\t\t   struct snd_ctl_elem_value *ucontrol)
{
\tstruct msm_dai_q6_cdc_dma_dai_data *dai_data = kcontrol->private_data;

\tif (!dai_data)
\t\treturn -EINVAL;
\tucontrol->value.integer.value[0] = dai_data->cal_mode;
\treturn 0;
}""",
            ),
            (
                """\tif (format == ENC_FMT_APTX || format == ENC_FMT_APTX_ADAPTIVE) {
\t\tif (test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\t\tret = afe_set_tws_channel_mode(format,
\t\t\t\tdai->id, ucontrol->value.integer.value[0]);
\t\t\tif (ret < 0) {
\t\t\t\tpr_err("%s: channel mode setting failed for TWS\\n",
\t\t\t\t__func__);
\t\t\t\tgoto exit;
\t\t\t} else {
\t\t\t\tpr_debug("%s: updating tws channel mode : %d\\n",
\t\t\t\t__func__, dai_data->enc_config.mono_mode);
\t\t\t}
\t\t}
\t\tif (ucontrol->value.integer.value[0] ==
\t\t\tMSM_DAI_TWS_CHANNEL_MODE_ONE ||
\t\t\tucontrol->value.integer.value[0] ==
\t\t\tMSM_DAI_TWS_CHANNEL_MODE_TWO)
\t\t\tdai_data->enc_config.mono_mode =
\t\t\t\tucontrol->value.integer.value[0];
\t\telse
\t\t\treturn -EINVAL;
\t}""",
                """\tif (format == ENC_FMT_APTX || format == ENC_FMT_APTX_ADAPTIVE) {
\t\tif (ucontrol->value.integer.value[0] !=
\t\t    MSM_DAI_TWS_CHANNEL_MODE_ONE &&
\t\t    ucontrol->value.integer.value[0] !=
\t\t    MSM_DAI_TWS_CHANNEL_MODE_TWO)
\t\t\treturn -EINVAL;
\t\tif (test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\t\tret = afe_set_tws_channel_mode(format,
\t\t\t\tdai->id, ucontrol->value.integer.value[0]);
\t\t\tif (ret < 0) {
\t\t\t\tpr_err("%s: channel mode setting failed for TWS\\n",
\t\t\t\t__func__);
\t\t\t\tgoto exit;
\t\t\t} else {
\t\t\t\tpr_debug("%s: updating tws channel mode : %d\\n",
\t\t\t\t__func__, dai_data->enc_config.mono_mode);
\t\t\t}
\t\t}
\t\tdai_data->enc_config.mono_mode =
\t\t\tucontrol->value.integer.value[0];
\t}""",
            ),
            (
                """\tif (format == ENC_FMT_LC3) {
\t\tif (test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\t\tret = afe_set_lc3_channel_mode(format,
\t\t\t\tdai->id, ucontrol->value.integer.value[0]);
\t\t\tif (ret < 0) {
\t\t\t\tpr_err("%s: channel mode setting failed for LC3\\n",
\t\t\t\t__func__);
\t\t\t\tgoto exit;
\t\t\t} else {
\t\t\t\tpr_debug("%s: updating lc3 channel mode : %d\\n",
\t\t\t\t__func__, dai_data->enc_config.lc3_mono_mode);
\t\t\t}
\t\t}
\t\tif (ucontrol->value.integer.value[0] ==
\t\t\tMSM_DAI_LC3_CHANNEL_MODE_ONE ||
\t\t\tucontrol->value.integer.value[0] ==
\t\t\tMSM_DAI_LC3_CHANNEL_MODE_TWO)
\t\t\tdai_data->enc_config.lc3_mono_mode =
\t\t\t\tucontrol->value.integer.value[0];
\t\telse
\t\t\treturn -EINVAL;
\t}""",
                """\tif (format == ENC_FMT_LC3) {
\t\tif (ucontrol->value.integer.value[0] !=
\t\t    MSM_DAI_LC3_CHANNEL_MODE_ONE &&
\t\t    ucontrol->value.integer.value[0] !=
\t\t    MSM_DAI_LC3_CHANNEL_MODE_TWO)
\t\t\treturn -EINVAL;
\t\tif (test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\t\tret = afe_set_lc3_channel_mode(format,
\t\t\t\tdai->id, ucontrol->value.integer.value[0]);
\t\t\tif (ret < 0) {
\t\t\t\tpr_err("%s: channel mode setting failed for LC3\\n",
\t\t\t\t__func__);
\t\t\t\tgoto exit;
\t\t\t} else {
\t\t\t\tpr_debug("%s: updating lc3 channel mode : %d\\n",
\t\t\t\t__func__, dai_data->enc_config.lc3_mono_mode);
\t\t\t}
\t\t}
\t\tdai_data->enc_config.lc3_mono_mode =
\t\t\tucontrol->value.integer.value[0];
\t}""",
            ),
            (
                """\tstruct snd_soc_dai *dai = kcontrol->private_data;
\tstruct msm_dai_q6_dai_data *dai_data = dev_get_drvdata(dai->dev);

\tif (!test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\tpr_debug("%s: afe port not started. dai_data->status_mask = %ld\\n",""",
                """\tstruct snd_soc_dai *dai = kcontrol->private_data;
\tstruct msm_dai_q6_dai_data *dai_data;

\tif (!dai || !dai->dev)
\t\tgoto done;
\tdai_data = dev_get_drvdata(dai->dev);
\tif (!dai_data)
\t\tgoto done;

\tif (!test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\tpr_debug("%s: afe port not started. dai_data->status_mask = %ld\\n",""",
            ),
            (
                """static int msm_dai_q6_dai_remove(struct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_dai_data *dai_data;
\tint rc;

\tdai_data = dev_get_drvdata(dai->dev);

\t/* If AFE port is still up, close it */
\tif (test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\tpr_debug("%s: stop pseudo port:%d\\n", __func__,  dai->id);
\t\trc = afe_close(dai->id); /* can block */
\t\tif (rc < 0)
\t\t\tdev_err(dai->dev, "fail to close AFE port\\n");
\t\tclear_bit(STATUS_PORT_STARTED, dai_data->status_mask);
\t}
\tkfree(dai_data);

\treturn 0;
}""",
                """static int msm_dai_q6_dai_remove(struct snd_soc_dai *dai)
{
\tstruct msm_dai_q6_dai_data *dai_data;
\tint rc;

\tdai_data = dev_get_drvdata(dai->dev);
\tif (!dai_data)
\t\treturn 0;

\t/* If AFE port is still up, close it */
\tif (test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\tpr_debug("%s: stop pseudo port:%d\\n", __func__,  dai->id);
\t\trc = afe_close(dai->id); /* can block */
\t\tif (rc < 0)
\t\t\tdev_err(dai->dev, "fail to close AFE port\\n");
\t\tclear_bit(STATUS_PORT_STARTED, dai_data->status_mask);
\t}
\tdev_set_drvdata(dai->dev, NULL);
\tkfree(dai_data);

\treturn 0;
}""",
            ),
            (
                """\t} else {
\t\tdev_err(&pdev->dev, "%s: invalid DT intf name %s\\n",
\t\t\t__func__, intf_name);
\t\tgoto fail_invalid_intf;
\t}""",
                """\t} else {
\t\tdev_err(&pdev->dev, "%s: invalid DT intf name %s\\n",
\t\t\t__func__, intf_name);
\t\trc = -EINVAL;
\t\tgoto fail_invalid_intf;
\t}""",
            ),
            (
                """fail_reg_dai:
fail_invalid_intf:""",
                """fail_reg_dai:
\tdev_set_drvdata(&pdev->dev, NULL);
\tpdev->dev.platform_data = NULL;
\tmutex_destroy(&dai_data->rlock);
fail_invalid_intf:""",
            ),
            (
                """static int msm_auxpcm_dev_remove(struct platform_device *pdev)
{
\tstruct msm_dai_q6_auxpcm_dai_data *dai_data;

\tdai_data = dev_get_drvdata(&pdev->dev);

\tsnd_soc_unregister_component(&pdev->dev);

\tmutex_destroy(&dai_data->rlock);
\tkfree(dai_data);
\tkfree(pdev->dev.platform_data);

\treturn 0;
}""",
                """static int msm_auxpcm_dev_remove(struct platform_device *pdev)
{
\tstruct msm_dai_q6_auxpcm_dai_data *dai_data;
\tstruct msm_dai_auxpcm_pdata *auxpcm_pdata;

\tdai_data = dev_get_drvdata(&pdev->dev);
\tauxpcm_pdata = pdev->dev.platform_data;

\tsnd_soc_unregister_component(&pdev->dev);

\tdev_set_drvdata(&pdev->dev, NULL);
\tpdev->dev.platform_data = NULL;
\tif (dai_data) {
\t\tmutex_destroy(&dai_data->rlock);
\t\tkfree(dai_data);
\t}
\tif (auxpcm_pdata) {
\t\tkfree(auxpcm_pdata->mode_16k.slot_mapping);
\t\tkfree(auxpcm_pdata->mode_8k.slot_mapping);
\t\tkfree(auxpcm_pdata);
\t}

\treturn 0;
}""",
            ),
            (
                """\tdai->id = mi2s_pdata->intf_id;
\tif (mi2s_dai_data->mi2s_dai.mi2s_dai_data.port_config.i2s.channel_mode) {""",
                """\tif (!mi2s_dai_data || !mi2s_pdata || !dai->component ||
\t    !dai->component->card || !dai->component->card->snd_card)
\t\treturn -EINVAL;
\tdai->id = mi2s_pdata->intf_id;
\tif (mi2s_dai_data->mi2s_dai.mi2s_dai_data.port_config.i2s.channel_mode) {""",
            ),
            (
                """\tstruct msm_dai_q6_mi2s_dai_data *mi2s_dai_data =
\t\tdev_get_drvdata(dai->dev);
\tint rc;
\tbool rx_port_en = false;

\t/* If AFE port is still up, close it */""",
                """\tstruct msm_dai_q6_mi2s_dai_data *mi2s_dai_data =
\t\tdev_get_drvdata(dai->dev);
\tint rc;
\tbool rx_port_en = false;

\tif (!mi2s_dai_data)
\t\treturn 0;

\t/* If AFE port is still up, close it */""",
            ),
            (
                """\tif (msm_mi2s_get_port_id(dai->id, substream->stream,
\t\t\t\t &port_id) != 0) {
\t\tdev_err(dai->dev, "%s: Invalid Port ID 0x%x\\n",
\t\t\t\t__func__, port_id);
\t}""",
                """\tif (!mi2s_dai_data)
\t\treturn;
\tif (msm_mi2s_get_port_id(dai->id, substream->stream,
\t\t\t\t &port_id) != 0) {
\t\tdev_err(dai->dev, "%s: Invalid Port ID 0x%x\\n",
\t\t\t\t__func__, port_id);
\t\treturn;
\t}""",
            ),
            (
                """static int msm_dai_q6_mi2s_dev_remove(struct platform_device *pdev)
{
\tsnd_soc_unregister_component(&pdev->dev);
\treturn 0;
}""",
                """static int msm_dai_q6_mi2s_dev_remove(struct platform_device *pdev)
{
\tstruct msm_dai_q6_mi2s_dai_data *dai_data = dev_get_drvdata(&pdev->dev);
\tvoid *mi2s_pdata = pdev->dev.platform_data;

\tsnd_soc_unregister_component(&pdev->dev);
\tdev_set_drvdata(&pdev->dev, NULL);
\tpdev->dev.platform_data = NULL;
\tkfree(dai_data);
\tkfree(mi2s_pdata);
\treturn 0;
}""",
            ),
            (
                """\t\t\t} else {
\t\t\t\tport_cfg->member_port_id[idx] =
\t\t\t\t\tdai_data->member_port_id[idx];
\t\t\t\tchannels_left -=
\t\t\t\t\tmsm_dai_q6_mi2s_get_num_channels(
\t\t\t\t\tport_cfg->member_port_channel_mode[idx]);
\t\t\t}""",
                """\t\t\t} else {
\t\t\t\tu16 member_ch = msm_dai_q6_mi2s_get_num_channels(
\t\t\t\t\tport_cfg->member_port_channel_mode[idx]);

\t\t\t\tport_cfg->member_port_id[idx] =
\t\t\t\t\tdai_data->member_port_id[idx];
\t\t\t\tif (channels_left > member_ch)
\t\t\t\t\tchannels_left -= member_ch;
\t\t\t\telse
\t\t\t\t\tchannels_left = 0;
\t\t\t}""",
            ),
            (
                """\tif (msm_meta_mi2s_get_port_id(dai->id, substream->stream,
\t\t\t\t &port_id) != 0) {
\t\tdev_err(dai->dev, "%s: Invalid Port ID 0x%x\\n",
\t\t\t__func__, port_id);
\t}""",
                """\tif (!dai_data)
\t\treturn;
\tif (msm_meta_mi2s_get_port_id(dai->id, substream->stream,
\t\t\t\t &port_id) != 0) {
\t\tdev_err(dai->dev, "%s: Invalid Port ID 0x%x\\n",
\t\t\t__func__, port_id);
\t\treturn;
\t}""",
            ),
            (
                """\tif (meta_mi2s_pdata->num_member_ports >
\t\tMAX_NUM_I2S_META_PORT_MEMBER_PORTS) {
\t\tdev_err(&pdev->dev, "%s: num-members %d too large from DT file\\n",
\t\t\t__func__, meta_mi2s_pdata->num_member_ports);
\t\tgoto free_pdata;
\t}""",
                """\tif (meta_mi2s_pdata->num_member_ports >
\t\tMAX_NUM_I2S_META_PORT_MEMBER_PORTS) {
\t\tdev_err(&pdev->dev, "%s: num-members %d too large from DT file\\n",
\t\t\t__func__, meta_mi2s_pdata->num_member_ports);
\t\trc = -EINVAL;
\t\tgoto free_pdata;
\t}""",
            ),
            (
                """static int msm_dai_q6_meta_mi2s_dev_remove(struct platform_device *pdev)
{
\tsnd_soc_unregister_component(&pdev->dev);
\treturn 0;
}""",
                """static int msm_dai_q6_meta_mi2s_dev_remove(struct platform_device *pdev)
{
\tstruct msm_dai_q6_meta_mi2s_dai_data *dai_data = dev_get_drvdata(&pdev->dev);
\tvoid *meta_mi2s_pdata = pdev->dev.platform_data;

\tsnd_soc_unregister_component(&pdev->dev);
\tdev_set_drvdata(&pdev->dev, NULL);
\tpdev->dev.platform_data = NULL;
\tkfree(dai_data);
\tkfree(meta_mi2s_pdata);
\treturn 0;
}""",
            ),
            (
                """static int msm_dai_mi2s_q6_remove(struct platform_device *pdev)
{
\treturn 0;
}""",
                """static int msm_dai_mi2s_q6_remove(struct platform_device *pdev)
{
\tof_platform_depopulate(&pdev->dev);
\treturn 0;
}""",
            ),
            (
                """static int msm_dai_tdm_q6_remove(struct platform_device *pdev)
{
\treturn 0;
}""",
                """static int msm_dai_tdm_q6_remove(struct platform_device *pdev)
{
\tof_platform_depopulate(&pdev->dev);
\treturn 0;
}""",
            ),
            (
                """\tafe_port_logging_port_id = port_id;
\tport_idx = port_id - AFE_PORT_ID_TDM_PORT_RANGE_START;
\tif (port_idx < 0 || port_idx >= IDX_TDM_MAX) {
\t\tpr_err_ratelimited("%s: port_idx = %d\\n", __func__, port_idx);
\t\treturn -EINVAL;
\t}
\tafe_port_logging_item[port_idx] = ucontrol->value.integer.value[1];""",
                """\tport_idx = port_id - AFE_PORT_ID_TDM_PORT_RANGE_START;
\tif (port_idx < 0 || port_idx >= IDX_TDM_MAX) {
\t\tpr_err_ratelimited("%s: port_idx = %d\\n", __func__, port_idx);
\t\treturn -EINVAL;
\t}
\tafe_port_logging_port_id = port_id;
\tafe_port_logging_item[port_idx] = ucontrol->value.integer.value[1];""",
            ),
            (
                """\tkctl = snd_ctl_new1(knew, knew);
\tif (!kctl) {
\t\tkfree(knew);
\t\treturn -ENOMEM;
\t}

\trc = snd_ctl_add(dai->component->card->snd_card, kctl);
\tif (rc < 0)
\t\tpr_err("%s: err add AFE port logging disable control, DAI = %s\\n",""",
                """\tkctl = snd_ctl_new1(knew, NULL);
\tkfree(knew);
\tif (!kctl)
\t\treturn -ENOMEM;

\trc = snd_ctl_add(dai->component->card->snd_card, kctl);
\tif (rc < 0)
\t\tpr_err("%s: err add AFE port logging disable control, DAI = %s\\n",""",
            ),
            (
                """\tpr_debug("%s:%d.... portid:%d, clk_id_index:%d, clk_freq_in_hz:%d, clk_attri_index:%d, clk_root_index:%d, enable:%d, divider_2x:%d, m:%d, n:%d, d:%d, version:%d\\n",
\t\t__func__, __LINE__, ucontrol->value.integer.value[0],
\t\t ucontrol->value.integer.value[1],
\t\tucontrol->value.integer.value[2], ucontrol->value.integer.value[3],
\t\tucontrol->value.integer.value[4], ucontrol->value.integer.value[5],
\t\tucontrol->value.integer.value[6], ucontrol->value.integer.value[7],
\t\tucontrol->value.integer.value[8], ucontrol->value.integer.value[9]);""",
                """\tpr_debug("%s:%d.... portid:%ld, clk_id_index:%ld, clk_freq_in_hz:%ld, clk_attri_index:%ld, clk_root_index:%ld, enable:%ld, divider_2x:%ld, m:%ld, n:%ld, d:%ld, version:%u\\n",
\t\t__func__, __LINE__, ucontrol->value.integer.value[0],
\t\tucontrol->value.integer.value[1],
\t\tucontrol->value.integer.value[2], ucontrol->value.integer.value[3],
\t\tucontrol->value.integer.value[4], ucontrol->value.integer.value[5],
\t\tucontrol->value.integer.value[6], ucontrol->value.integer.value[7],
\t\tucontrol->value.integer.value[8], ucontrol->value.integer.value[9],
\t\tglobal_dyn_mclk_cfg.clk_set_minor_version);""",
            ),
            (
                """\tkctl = snd_ctl_new1(knew, knew);
\tif (!kctl) {
\t\tkfree(knew);
\t\treturn -ENOMEM;
\t}

\trc = snd_ctl_add(dai->component->card->snd_card, kctl);
\tif (rc < 0)
\t\tpr_err("%s: err add AFE dyn mclk control, DAI = %s\\n",""",
                """\tkctl = snd_ctl_new1(knew, NULL);
\tkfree(knew);
\tif (!kctl)
\t\treturn -ENOMEM;

\trc = snd_ctl_add(dai->component->card->snd_card, kctl);
\tif (rc < 0)
\t\tpr_err("%s: err add AFE dyn mclk control, DAI = %s\\n",""",
            ),
            (
                """\tkctl = snd_ctl_new1(knew, knew);
\tif (!kctl) {
\t\tkfree(knew);
\t\treturn -ENOMEM;
\t}

\trc = snd_ctl_add(dai->component->card->snd_card, kctl);
\tif (rc < 0)
\t\tpr_err("%s: err add AFE port limiter disable control, DAI = %s\\n",""",
                """\tkctl = snd_ctl_new1(knew, NULL);
\tkfree(knew);
\tif (!kctl)
\t\treturn -ENOMEM;

\trc = snd_ctl_add(dai->component->card->snd_card, kctl);
\tif (rc < 0)
\t\tpr_err("%s: err add AFE port limiter disable control, DAI = %s\\n",""",
            ),
            (
                """\ttdm_dai_data = dev_get_drvdata(dai->dev);

\tmsm_dai_q6_set_dai_id(dai);""",
                """\ttdm_dai_data = dev_get_drvdata(dai->dev);
\tif (!tdm_dai_data || !dai->component || !dai->component->card ||
\t    !dai->component->card->snd_card) {
\t\trc = -EINVAL;
\t\tgoto rtn;
\t}

\tmsm_dai_q6_set_dai_id(dai);""",
            ),
            (
                """static int msm_dai_q6_dai_tdm_remove(struct snd_soc_dai *dai)
{
\tint rc = 0;
\tstruct msm_dai_q6_tdm_dai_data *tdm_dai_data =
\t\tdev_get_drvdata(dai->dev);
\tu16 group_id = tdm_dai_data->group_cfg.tdm_cfg.group_id;
\tint group_idx = 0;
\tatomic_t *group_ref = NULL;

\tgroup_idx = msm_dai_q6_get_group_idx(dai->id);
\tif (group_idx < 0) {
\t\tdev_err(dai->dev, "%s port id 0x%x not supported\\n",
\t\t\t__func__, dai->id);
\t\treturn -EINVAL;
\t}

\tgroup_ref = &tdm_group_ref[group_idx];

\t/* If AFE port is still up, close it */
\tif (test_bit(STATUS_PORT_STARTED, tdm_dai_data->status_mask)) {
\t\trc = afe_close(dai->id); /* can block */
\t\tif (rc < 0) {
\t\t\tdev_err(dai->dev, "%s: fail to close AFE port 0x%x\\n",
\t\t\t\t__func__, dai->id);
\t\t}
\t\tatomic_dec(group_ref);
\t\tclear_bit(STATUS_PORT_STARTED,
\t\t\t  tdm_dai_data->status_mask);

\t\tif (atomic_read(group_ref) == 0) {
\t\t\trc = afe_port_group_enable(group_id,
\t\t\t\tNULL, false, NULL);
\t\t\tif (rc < 0) {
\t\t\t\tdev_err(dai->dev, "fail to disable AFE group 0x%x\\n",
\t\t\t\t\tgroup_id);
\t\t\t}
\t\t}

\t\tif (msm_dai_q6_get_tdm_clk_ref(group_idx) == 0) {
\t\t\trc = msm_dai_q6_tdm_set_clk(tdm_dai_data,
\t\t\t\tdai->id, false);
\t\t\tif (rc < 0) {
\t\t\t\tdev_err(dai->dev, "%s: fail to disable AFE clk 0x%x\\n",
\t\t\t\t\t__func__, dai->id);
\t\t\t}
\t\t}
\t}

\treturn 0;
}""",
                """static int msm_dai_q6_dai_tdm_remove(struct snd_soc_dai *dai)
{
\tint rc = 0;
\tstruct msm_dai_q6_tdm_dai_data *tdm_dai_data =
\t\tdev_get_drvdata(dai->dev);
\tu16 group_id;
\tint group_idx = 0;
\tatomic_t *group_ref = NULL;

\tif (!tdm_dai_data)
\t\treturn 0;
\tgroup_id = tdm_dai_data->group_cfg.tdm_cfg.group_id;

\tgroup_idx = msm_dai_q6_get_group_idx(dai->id);
\tif (group_idx < 0) {
\t\tdev_err(dai->dev, "%s port id 0x%x not supported\\n",
\t\t\t__func__, dai->id);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&tdm_mutex);
\tgroup_ref = &tdm_group_ref[group_idx];

\t/* If AFE port is still up, close it */
\tif (test_bit(STATUS_PORT_STARTED, tdm_dai_data->status_mask)) {
\t\trc = afe_close(dai->id); /* can block */
\t\tif (rc < 0) {
\t\t\tdev_err(dai->dev, "%s: fail to close AFE port 0x%x\\n",
\t\t\t\t__func__, dai->id);
\t\t}
\t\tclear_bit(STATUS_PORT_STARTED,
\t\t\t  tdm_dai_data->status_mask);

\t\tif (atomic_dec_if_positive(group_ref) == 0) {
\t\t\trc = afe_port_group_enable(group_id,
\t\t\t\tNULL, false, NULL);
\t\t\tif (rc < 0) {
\t\t\t\tdev_err(dai->dev, "fail to disable AFE group 0x%x\\n",
\t\t\t\t\tgroup_id);
\t\t\t}
\t\t}

\t\tif (msm_dai_q6_get_tdm_clk_ref(group_idx) == 0) {
\t\t\trc = msm_dai_q6_tdm_set_clk(tdm_dai_data,
\t\t\t\tdai->id, false);
\t\t\tif (rc < 0) {
\t\t\t\tdev_err(dai->dev, "%s: fail to disable AFE clk 0x%x\\n",
\t\t\t\t\t__func__, dai->id);
\t\t\t}
\t\t}
\t}
\tmutex_unlock(&tdm_mutex);

\treturn 0;
}""",
            ),
            (
                """\t\t\tif (dai_data->num_group_ports > 1) {
\t\t\t\trc = afe_port_group_enable(group_id,
\t\t\t\t\t&dai_data->group_cfg, true,
\t\t\t\t\t&dai_data->lane_cfg);
\t\t\t\tif (rc < 0) {
\t\t\t\t\tdev_err(dai->dev,
\t\t\t\t\t"%s: fail to enable AFE group 0x%x\\n",
\t\t\t\t\t__func__, group_id);
\t\t\t\t\tgoto rtn;
\t\t\t\t}
\t\t\t}
\t\t}

\t\trc = afe_tdm_port_start(dai->id, &dai_data->port_cfg,
\t\t\tdai_data->rate, dai_data->num_group_ports);
\t\tif (rc < 0) {
\t\t\trc = afe_paired_rx_tdm_port_ops(intf_idx, false, tdm_group_ref);
\t\t\tif (rc < 0)
\t\t\t\tpr_err("%s:Unable to close Paired Rx due to tx usecase start failure", __func__);
\t\t\tif (atomic_read(group_ref) == 0) {
\t\t\t\tafe_port_group_enable(group_id,
\t\t\t\t\tNULL, false, NULL);
\t\t\t}
\t\t\tif (msm_dai_q6_get_tdm_clk_ref(group_idx) == 0) {
\t\t\t\tmsm_dai_q6_tdm_set_clk(dai_data,
\t\t\t\t\tdai->id, false);
\t\t\t}
\t\t\tdev_err(dai->dev, "%s: fail to open AFE port 0x%x\\n",
\t\t\t\t__func__, dai->id);""",
                """\t\t\tif (dai_data->num_group_ports > 1) {
\t\t\t\trc = afe_port_group_enable(group_id,
\t\t\t\t\t&dai_data->group_cfg, true,
\t\t\t\t\t&dai_data->lane_cfg);
\t\t\t\tif (rc < 0) {
\t\t\t\t\tdev_err(dai->dev,
\t\t\t\t\t"%s: fail to enable AFE group 0x%x\\n",
\t\t\t\t\t__func__, group_id);
\t\t\t\t\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE)
\t\t\t\t\t\tafe_paired_rx_tdm_port_ops(intf_idx, false, tdm_group_ref);
\t\t\t\t\tif (msm_dai_q6_get_tdm_clk_ref(group_idx) == 0)
\t\t\t\t\t\tmsm_dai_q6_tdm_set_clk(dai_data, dai->id, false);
\t\t\t\t\tgoto rtn;
\t\t\t\t}
\t\t\t}
\t\t}

\t\trc = afe_tdm_port_start(dai->id, &dai_data->port_cfg,
\t\t\tdai_data->rate, dai_data->num_group_ports);
\t\tif (rc < 0) {
\t\t\tint err_rc = rc;

\t\t\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE &&
\t\t\t    afe_paired_rx_tdm_port_ops(intf_idx, false, tdm_group_ref) < 0)
\t\t\t\tpr_err("%s:Unable to close Paired Rx due to tx usecase start failure", __func__);
\t\t\tif (dai_data->num_group_ports > 1 && atomic_read(group_ref) == 0) {
\t\t\t\tafe_port_group_enable(group_id,
\t\t\t\t\tNULL, false, NULL);
\t\t\t}
\t\t\tif (msm_dai_q6_get_tdm_clk_ref(group_idx) == 0) {
\t\t\t\tmsm_dai_q6_tdm_set_clk(dai_data,
\t\t\t\t\tdai->id, false);
\t\t\t}
\t\t\tdev_err(dai->dev, "%s: fail to open AFE port 0x%x\\n",
\t\t\t\t__func__, dai->id);
\t\t\trc = err_rc;""",
            ),
            (
                """static void msm_dai_q6_tdm_shutdown(struct snd_pcm_substream *substream,
\t\t\t\t     struct snd_soc_dai *dai)
{
\tint rc = 0;
\tstruct msm_dai_q6_tdm_dai_data *dai_data =
\t\tdev_get_drvdata(dai->dev);
\tu16 group_id = dai_data->group_cfg.tdm_cfg.group_id;
\tint group_idx = 0;
\tatomic_t *group_ref = NULL;
\tint intf_idx =  PORT_ID_TO_INTF_IDX(dai->id);

\tgroup_idx = msm_dai_q6_get_group_idx(dai->id);
\tif (group_idx < 0) {
\t\tdev_err(dai->dev, "%s port id 0x%x not supported\\n",
\t\t\t__func__, dai->id);
\t\treturn;
\t}

\tmutex_lock(&tdm_mutex);

\tgroup_ref = &tdm_group_ref[group_idx];

\tif (test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\trc = afe_close(dai->id);
\t\tif (rc < 0) {
\t\t\tdev_err(dai->dev, "%s: fail to close AFE port 0x%x\\n",
\t\t\t\t__func__, dai->id);
\t\t}
\t\tatomic_dec(group_ref);
\t\tpr_debug("%s: group_ref : %d \\n",__func__, group_ref->counter);
\t\tclear_bit(STATUS_PORT_STARTED,
\t\t\tdai_data->status_mask);

\t\tif (atomic_read(group_ref) == 0) {
\t\t\trc = afe_port_group_enable(group_id,
\t\t\t\tNULL, false, NULL);
\t\t\tif (rc < 0) {
\t\t\t\tdev_err(dai->dev, "%s: fail to disable AFE group 0x%x\\n",
\t\t\t\t\t__func__, group_id);
\t\t\t}
\t\t}
\t\t/* Paired Rx Stop */
\t\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE) {
\t\t\trc = afe_paired_rx_tdm_port_ops(intf_idx, false, tdm_group_ref);
\t\t\tif (rc < 0){
\t\t\t\tif (msm_dai_q6_get_tdm_clk_ref(group_idx) == 0) {
\t\t\t\t\tmsm_dai_q6_tdm_set_clk(dai_data,
\t\t\t\t\t\tdai->id, false);
\t\t\t\t}
\t\t\t\tpr_err("%s:AFE Paired Rx Port Not disabled");
\t\t\t}
\t\t}""",
                """static void msm_dai_q6_tdm_shutdown(struct snd_pcm_substream *substream,
\t\t\t\t     struct snd_soc_dai *dai)
{
\tint rc = 0;
\tstruct msm_dai_q6_tdm_dai_data *dai_data =
\t\tdev_get_drvdata(dai->dev);
\tu16 group_id;
\tint group_idx = 0;
\tatomic_t *group_ref = NULL;
\tint intf_idx =  PORT_ID_TO_INTF_IDX(dai->id);

\tif (!dai_data)
\t\treturn;
\tgroup_id = dai_data->group_cfg.tdm_cfg.group_id;

\tgroup_idx = msm_dai_q6_get_group_idx(dai->id);
\tif (group_idx < 0) {
\t\tdev_err(dai->dev, "%s port id 0x%x not supported\\n",
\t\t\t__func__, dai->id);
\t\treturn;
\t}

\tmutex_lock(&tdm_mutex);

\tgroup_ref = &tdm_group_ref[group_idx];

\tif (test_bit(STATUS_PORT_STARTED, dai_data->status_mask)) {
\t\trc = afe_close(dai->id);
\t\tif (rc < 0) {
\t\t\tdev_err(dai->dev, "%s: fail to close AFE port 0x%x\\n",
\t\t\t\t__func__, dai->id);
\t\t}
\t\tclear_bit(STATUS_PORT_STARTED,
\t\t\tdai_data->status_mask);

\t\tif (atomic_dec_if_positive(group_ref) == 0) {
\t\t\trc = afe_port_group_enable(group_id,
\t\t\t\tNULL, false, NULL);
\t\t\tif (rc < 0) {
\t\t\t\tdev_err(dai->dev, "%s: fail to disable AFE group 0x%x\\n",
\t\t\t\t\t__func__, group_id);
\t\t\t}
\t\t}
\t\tpr_debug("%s: group_ref : %d \\n", __func__, atomic_read(group_ref));
\t\t/* Paired Rx Stop */
\t\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE) {
\t\t\trc = afe_paired_rx_tdm_port_ops(intf_idx, false, tdm_group_ref);
\t\t\tif (rc < 0)
\t\t\t\tpr_err("%s:AFE Paired Rx Port Not disabled\\n", __func__);
\t\t}""",
            ),
            (
                """\t/* TDM CFG */
\ttdm_parent_node = of_get_parent(pdev->dev.of_node);
\trc = of_property_read_u32(tdm_parent_node,""",
                """\t/* TDM CFG */
\ttdm_parent_node = of_get_parent(pdev->dev.of_node);
\tif (!tdm_parent_node) {
\t\trc = -EINVAL;
\t\tgoto free_dai_data;
\t}
\trc = of_property_read_u32(tdm_parent_node,""",
            ),
            (
                """\tdev_dbg(&pdev->dev, "%s: Data Delay from DT file 0x%x\\n",
\t\t__func__, dai_data->port_cfg.tdm.ctrl_sync_data_delay);

\t/* TDM CFG -- set default */""",
                """\tdev_dbg(&pdev->dev, "%s: Data Delay from DT file 0x%x\\n",
\t\t__func__, dai_data->port_cfg.tdm.ctrl_sync_data_delay);
\tof_node_put(tdm_parent_node);
\ttdm_parent_node = NULL;

\t/* TDM CFG -- set default */""",
            ),
            (
                """err_register:
free_dai_data:
\tkfree(dai_data);
rtn:
\treturn rc;""",
                """err_register:
free_dai_data:
\tof_node_put(tdm_parent_node);
\tkfree(dai_data);
rtn:
\treturn rc;""",
            ),
            (
                """\tSOC_ENUM_EXT("CDC_DMA_RX_6 SetCalMode", cdc_dma_rx_6_enum,
\t\t     msm_dai_q6_cal_info_get,
\t\t     msm_dai_q6_cal_info_put),
\tSOC_ENUM_EXT("CDC_DMA_TX_4 SetCalMode", cdc_dma_tx_4_enum,
\t\t     msm_dai_q6_cal_info_get,
\t\t     msm_dai_q6_cal_info_put),""",
                """\tSOC_ENUM_EXT("CDC_DMA_RX_6 SetCalMode", cdc_dma_rx_6_enum,
\t\t     msm_dai_q6_cdc_dma_cal_info_get,
\t\t     msm_dai_q6_cdc_dma_cal_info_put),
\tSOC_ENUM_EXT("CDC_DMA_TX_4 SetCalMode", cdc_dma_tx_4_enum,
\t\t     msm_dai_q6_cdc_dma_cal_info_get,
\t\t     msm_dai_q6_cdc_dma_cal_info_put),""",
            ),
            (
                """\tmsm_dai_q6_set_dai_id(dai);
\tdai_data = dev_get_drvdata(dai->dev);

\tswitch (dai->id) {""",
                """\tmsm_dai_q6_set_dai_id(dai);
\tdai_data = dev_get_drvdata(dai->dev);
\tif (!dai_data || !dai->component || !dai->component->card ||
\t    !dai->component->card->snd_card)
\t\treturn -EINVAL;

\tswitch (dai->id) {""",
            ),
            (
                """static struct platform_driver msm_auxpcm_dev_driver = {
\t.probe  = msm_auxpcm_dev_probe,""",
                """static struct platform_driver __maybe_unused msm_auxpcm_dev_driver = {
\t.probe  = msm_auxpcm_dev_probe,""",
            ),
            (
                """dai_q6_fail:
\tplatform_driver_unregister(&msm_auxpcm_dev_driver);
\treturn rc;
}

void msm_dai_q6_exit(void)
{
\tplatform_driver_unregister(&msm_dai_cdc_dma_q6);
\tplatform_driver_unregister(&msm_dai_q6_cdc_dma_driver);
\tplatform_driver_unregister(&msm_dai_tdm_q6);
\tplatform_driver_unregister(&msm_dai_q6_tdm_driver);
\tplatform_driver_unregister(&msm_dai_q6_spdif_driver);
\tplatform_driver_unregister(&msm_dai_mi2s_q6);
\tplatform_driver_unregister(&msm_dai_q6_meta_mi2s_driver);
\tplatform_driver_unregister(&msm_dai_q6_mi2s_driver);
\tplatform_driver_unregister(&msm_dai_q6_dev);
\tplatform_driver_unregister(&msm_dai_q6);
\tplatform_driver_unregister(&msm_auxpcm_dev_driver);
}""",
                """dai_q6_fail:
#ifndef CONFIG_AUXPCM_DISABLE
\tplatform_driver_unregister(&msm_auxpcm_dev_driver);
#endif
\treturn rc;
}

void msm_dai_q6_exit(void)
{
\tplatform_driver_unregister(&msm_dai_cdc_dma_q6);
\tplatform_driver_unregister(&msm_dai_q6_cdc_dma_driver);
\tplatform_driver_unregister(&msm_dai_tdm_q6);
\tplatform_driver_unregister(&msm_dai_q6_tdm_driver);
\tplatform_driver_unregister(&msm_dai_q6_spdif_driver);
\tplatform_driver_unregister(&msm_dai_mi2s_q6);
\tplatform_driver_unregister(&msm_dai_q6_meta_mi2s_driver);
\tplatform_driver_unregister(&msm_dai_q6_mi2s_driver);
\tplatform_driver_unregister(&msm_dai_q6_dev);
\tplatform_driver_unregister(&msm_dai_q6);
#ifndef CONFIG_AUXPCM_DISABLE
\tplatform_driver_unregister(&msm_auxpcm_dev_driver);
#endif
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 7. techpack/audio/asoc/msm-dai-stub-v2.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-dai-stub-v2.c",
        "COS17_R9_W2A_DAI_STUB_FIX",
        "msm-dai-stub-v2: add component NULL check, default error rc, and of_platform_depopulate",
        [
            (
                """\tif (!dai || !dai->driver) {
\t\tpr_err("%s Invalid params\\n", __func__);
\t\treturn -EINVAL;
\t}""",
                """\tif (!dai || !dai->driver || !dai->component) { /* COS17_R9_W2A_DAI_STUB_FIX */
\t\tpr_err("%s Invalid params\\n", __func__);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tcase STUB_HOST_TX_PLAYBACK_RX:
\t\trc = snd_soc_register_component(&pdev->dev,
\t\t\t&msm_dai_stub_component,
\t\t\t&msm_dai_stub_host_playback_rx_dai[1], 1);
\t\tbreak;
\t}

\treturn rc;""",
                """\tcase STUB_HOST_TX_PLAYBACK_RX:
\t\trc = snd_soc_register_component(&pdev->dev,
\t\t\t&msm_dai_stub_component,
\t\t\t&msm_dai_stub_host_playback_rx_dai[1], 1);
\t\tbreak;
\tdefault:
\t\tdev_err(&pdev->dev, "%s: invalid stub dev id %d\\n",
\t\t\t__func__, id);
\t\trc = -EINVAL;
\t\tbreak;
\t}

\treturn rc;""",
            ),
            (
                """static int msm_dai_stub_remove(struct platform_device *pdev)
{
\tpr_debug("%s:\\n", __func__);

\treturn 0;
}""",
                """static int msm_dai_stub_remove(struct platform_device *pdev)
{
\tpr_debug("%s:\\n", __func__);
\tof_platform_depopulate(&pdev->dev);

\treturn 0;
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 8. techpack/audio/asoc/msm-lsm-client.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-lsm-client.c",
        "COS17_R9_W2A_LSM_CLIENT_FIX",
        "msm-lsm-client: fix De Morgan bug, user-ptr deref, heap OOB chmix, underflows, leaks, div0 & remove UAF",
        [
            (
                """\tstruct lsm_priv *prtd = priv;
\tstruct snd_pcm_substream *substream = prtd->substream;
\tstruct snd_soc_pcm_runtime *rtd;
\tstruct snd_lsm_event_status_v3 *temp;
\tuint16_t status = 0;
\tuint16_t payload_size = 0;
\tuint16_t index = 0;
\tuint32_t event_ts_lsw = 0;
\tuint32_t event_ts_msw = 0;

\tif (!substream || !substream->private_data) {""",
                """\tstruct lsm_priv *prtd = priv; /* COS17_R9_W2A_LSM_CLIENT_FIX */
\tstruct snd_pcm_substream *substream;
\tstruct snd_soc_pcm_runtime *rtd;
\tstruct snd_lsm_event_status_v3 *temp;
\tuint16_t status = 0;
\tuint16_t payload_size = 0;
\tuint16_t index = 0;
\tuint32_t event_ts_lsw = 0;
\tuint32_t event_ts_msw = 0;

\tif (!prtd)
\t\treturn;
\tsubstream = prtd->substream;
\tif (!substream || !substream->private_data) {""",
            ),
            (
                """\tcase LSM_SESSION_EVENT_DETECTION_STATUS:
                if (client_size < 3 * sizeof(uint8_t)) {""",
                """\tcase LSM_SESSION_EVENT_DETECTION_STATUS:
                if (!payload || client_size < 3 * sizeof(uint8_t)) {""",
            ),
            (
                """\tcase LSM_SESSION_EVENT_DETECTION_STATUS_V2:
\t\tif (client_size < 2 * sizeof(uint8_t)) {""",
                """\tcase LSM_SESSION_EVENT_DETECTION_STATUS_V2:
\t\tif (!payload || client_size < 2 * sizeof(uint8_t)) {""",
            ),
            (
                """\tcase LSM_SESSION_EVENT_DETECTION_STATUS_V3:
\t\tif (client_size < 2 * (sizeof(uint32_t) + sizeof(uint8_t))) {""",
                """\tcase LSM_SESSION_EVENT_DETECTION_STATUS_V3:
\t\tif (!payload || client_size < 2 * (sizeof(uint32_t) + sizeof(uint8_t))) {""",
            ),
            (
                """\tcase LSM_SESSION_DETECTION_ENGINE_GENERIC_EVENT: {
\t\tstruct snd_lsm_event_status *tmp;
\t\tif (client_size < 2 * sizeof(uint16_t)) {""",
                """\tcase LSM_SESSION_DETECTION_ENGINE_GENERIC_EVENT: {
\t\tstruct snd_lsm_event_status *tmp;
\t\tif (!payload || client_size < 2 * sizeof(uint16_t)) {""",
            ),
            (
                """\t\tdev_dbg(rtd->dev,
\t\t\t"%s: Generic det event status = %d payload size = %d\\n",
\t\t\t__func__, prtd->det_event->status,
\t\t\tprtd->det_event->payload_size);""",
                """\t\tdev_dbg(rtd->dev,
\t\t\t"%s: Generic det event status = %d payload size = %d\\n",
\t\t\t__func__, status, payload_size);""",
            ),
            (
                """\t\tif ((sm->size - offset) < p_info->param_size) {
\t\t\tdev_err(rtd->dev, "%s: user buff size is greater than expected\\n",
\t\t\t\t__func__);
\t\t\trc = -EINVAL;
\t\t\tgoto err_copy;
\t\t}

\t\t/*
\t\t * For set_param, advance the sound model data with the
\t\t * number of bytes required by param_data.
\t\t */
\t\tif (copy_from_user((u8 *)sm->data + offset,
\t\t\tp_info->param_data, p_info->param_size)) {""",
                """\t\tif (sm->size < offset || (sm->size - offset) < p_info->param_size) {
\t\t\tdev_err(rtd->dev, "%s: user buff size is greater than expected\\n",
\t\t\t\t__func__);
\t\t\trc = -EINVAL;
\t\t\tgoto err_copy;
\t\t}

\t\t/*
\t\t * For set_param, advance the sound model data with the
\t\t * number of bytes required by param_data.
\t\t */
\t\tif (copy_from_user((u8 *)sm->data + offset,
\t\t\tp_info->param_data, p_info->param_size)) {""",
            ),
            (
                """\t\tif ((sm->size - offset) < p_info->param_size) {
\t\t\tdev_err(rtd->dev, "%s: user buff size is greater than expected\\n",
\t\t\t\t__func__);
\t\t\trc = -EINVAL;
\t\t\tgoto err_copy;
\t\t}

\t\t/*
\t\t * For set_param, advance the sound model data with the
\t\t * number of bytes required by param_data.
\t\t */

\t\tif (copy_from_user((u8 *)sm->data + offset,""",
                """\t\tif (sm->size < offset || (sm->size - offset) < p_info->param_size) {
\t\t\tdev_err(rtd->dev, "%s: user buff size is greater than expected\\n",
\t\t\t\t__func__);
\t\t\trc = -EINVAL;
\t\t\tgoto err_copy;
\t\t}

\t\t/*
\t\t * For set_param, advance the sound model data with the
\t\t * number of bytes required by param_data.
\t\t */

\t\tif (copy_from_user((u8 *)sm->data + offset,""",
            ),
            (
                """\t} else {
\t\tdev_err(rtd->dev,
\t\t\t"%s: snd_model id %d is invalid for param type %d\\n",
\t\t\t__func__, p_info->model_id, p_info->param_type);
\t}""",
                """\t} else {
\t\tdev_err(rtd->dev,
\t\t\t"%s: snd_model id %d is invalid for param type %d\\n",
\t\t\t__func__, p_info->model_id, p_info->param_type);
\t\trc = -EINVAL;
\t}""",
            ),
            (
                """\tout_hw_params = &prtd->lsm_client->out_hw_params;
\tif (!out_hw_params) {
\t\tpr_err("%s: Invalid hw params\\n", __func__);
\t\tmutex_unlock(&lsm_dev->lock);
\t\treturn -EINVAL;
\t}

\tif (prtd->lsm_client->stage_cfg[stage_idx].lab_enable == enable) {""",
                """\tif (stage_idx < 0 || stage_idx >= LSM_MAX_STAGES_PER_SESSION) {
\t\tpr_err("%s: Invalid stage_idx %d\\n", __func__, stage_idx);
\t\tmutex_unlock(&lsm_dev->lock);
\t\treturn -EINVAL;
\t}
\tout_hw_params = &prtd->lsm_client->out_hw_params;
\tif (out_hw_params->num_chs == 0 ||
\t    out_hw_params->num_chs > LSM_INPUT_NUM_CHANNELS_MAX) {
\t\tpr_err("%s: Invalid hw params num_chs %u\\n",
\t\t       __func__, out_hw_params->num_chs);
\t\tmutex_unlock(&lsm_dev->lock);
\t\treturn -EINVAL;
\t}

\tif (prtd->lsm_client->stage_cfg[stage_idx].lab_enable == enable) {""",
            ),
            (
                """\truntime = substream->runtime;
\tprtd = runtime->private_data;
\trtd = substream->private_data;

\tdev_dbg(rtd->dev, "%s: enter, cmd %x\\n", __func__, cmd);""",
                """\truntime = substream->runtime;
\tif (!runtime || !runtime->private_data) {
\t\tpr_err("%s: Invalid runtime or prtd\\n", __func__);
\t\treturn -EINVAL;
\t}
\tprtd = runtime->private_data;
\tif (!prtd->lsm_client) {
\t\tpr_err("%s: Invalid lsm_client\\n", __func__);
\t\treturn -EINVAL;
\t}
\trtd = substream->private_data;

\tdev_dbg(rtd->dev, "%s: enter, cmd %x\\n", __func__, cmd);""",
            ),
            (
                """\t\tdev_dbg(rtd->dev, "SND Model Magic no byte[0] %x,\\n"
\t\t\t "byte[1] %x, byte[2] %x byte[3] %x\\n",
\t\t\t snd_model_v2.data[0], snd_model_v2.data[1],
\t\t\t snd_model_v2.data[2], snd_model_v2.data[3]);
\t\tprtd->lsm_client->num_confidence_levels =
\t\t\tsnd_model_v2.num_confidence_levels;

\t\trc = msm_lsm_get_conf_levels(prtd->lsm_client,
\t\t\t\tsnd_model_v2.confidence_level);
\t\tif (rc) {
\t\t\tdev_err(rtd->dev,
\t\t\t\t"%s: get_conf_levels failed, err = %d\\n",
\t\t\t\t__func__, rc);
\t\t\tbreak;
\t\t}""",
                """\t\tif (snd_model_v2.data_size >= 4)
\t\t\tdev_dbg(rtd->dev, "SND Model Magic no byte[0] %x,\\n"
\t\t\t\t "byte[1] %x, byte[2] %x byte[3] %x\\n",
\t\t\t\t ((u8 *)sm->data)[0], ((u8 *)sm->data)[1],
\t\t\t\t ((u8 *)sm->data)[2], ((u8 *)sm->data)[3]);
\t\tprtd->lsm_client->num_confidence_levels =
\t\t\tsnd_model_v2.num_confidence_levels;

\t\trc = msm_lsm_get_conf_levels(prtd->lsm_client,
\t\t\t\tsnd_model_v2.confidence_level);
\t\tif (rc) {
\t\t\tdev_err(rtd->dev,
\t\t\t\t"%s: get_conf_levels failed, err = %d\\n",
\t\t\t\t__func__, rc);
\t\t\tq6lsm_snd_model_buf_free(prtd->lsm_client, &p_info, sm);
\t\t\tbreak;
\t\t}""",
            ),
            (
                """\truntime = substream->runtime;
\trtd = substream->private_data;
\tprtd = runtime->private_data;

\tmutex_lock(&prtd->lsm_api_lock);""",
                """\truntime = substream->runtime;
\trtd = substream->private_data;
\tif (!runtime || !runtime->private_data) {
\t\tpr_err("%s: Invalid runtime or prtd\\n", __func__);
\t\treturn -EINVAL;
\t}
\tprtd = runtime->private_data;
\tif (!prtd->lsm_client) {
\t\tpr_err("%s: Invalid lsm_client\\n", __func__);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&prtd->lsm_api_lock);""",
            ),
            (
                """\t\tif (prtd->lsm_client->use_topology) {
\t\t\tdev_err(rtd->dev,
\t\t\t\t"%s: %s: not supported if using topology\\n",
\t\t\t\t__func__, "SET_PARAMS_32");
\t\t\terr = -EINVAL;
\t\t}""",
                """\t\tif (prtd->lsm_client->use_topology) {
\t\t\tdev_err(rtd->dev,
\t\t\t\t"%s: %s: not supported if using topology\\n",
\t\t\t\t__func__, "SET_PARAMS_32");
\t\t\terr = -EINVAL;
\t\t\tgoto done;
\t\t}""",
            ),
            (
                """\t\tif (__builtin_uadd_overflow(sizeof(p_info_32), p_info_32.param_size, &size)) {
\t\t\tpr_err("%s: param size exceeds limit of %u bytes.\\n",
\t\t\t\t__func__, UINT_MAX);
\t\t\terr = -EINVAL;
\t\t\tgoto done;
\t\t}""",
                """\t\tif (__builtin_uadd_overflow(sizeof(p_info_32), p_info_32.param_size, &size)) {
\t\t\tpr_err("%s: param size exceeds limit of %u bytes.\\n",
\t\t\t\t__func__, UINT_MAX);
\t\t\terr = -EINVAL;
\t\t\tkfree(p_info);
\t\t\tkfree(prtd->lsm_client->get_param_payload);
\t\t\tprtd->lsm_client->get_param_payload = NULL;
\t\t\tgoto done;
\t\t}""",
            ),
            (
                """\t\t\t\tif (LSM_REG_MULTI_SND_MODEL != temp_ptr_info_v2->param_type ||
\t\t\t\t    LSM_DEREG_MULTI_SND_MODEL !=
\t\t\t\t\t\t\t\ttemp_ptr_info_v2->param_type ||
\t\t\t\t    LSM_MULTI_SND_MODEL_CONFIDENCE_LEVELS !=
\t\t\t\t\t\t\t\ttemp_ptr_info_v2->param_type) {""",
                """\t\t\t\tif (LSM_REG_MULTI_SND_MODEL != temp_ptr_info_v2->param_type &&
\t\t\t\t    LSM_DEREG_MULTI_SND_MODEL !=
\t\t\t\t\t\t\t\ttemp_ptr_info_v2->param_type &&
\t\t\t\t    LSM_MULTI_SND_MODEL_CONFIDENCE_LEVELS !=
\t\t\t\t\t\t\t\ttemp_ptr_info_v2->param_type) {""",
            ),
            (
                """\tif (!pp_ch_cnt ||
\t    (pp_ch_cnt == in_params->num_chs)) {
\t\tdev_dbg(rtd->dev,
\t\t\t"%s: Skip ch mixing, pp_ch_cnt %d in_ch_cnt %d\\n",
\t\t\t__func__, pp_ch_cnt, in_params->num_chs);
\t\treturn 0;
\t}

\tch_wght_coeff = kzalloc(in_params->num_chs * pp_ch_cnt * sizeof(int),
\t\t\t\tGFP_KERNEL);
\tif (!ch_wght_coeff)
\t\treturn -ENOMEM;

\t/*
\t * channel weight co-efficients is a m X n array, where
\t * m = number of input channels to ch mixer (pp_ch_cnt)
\t * n = number of output channels from ch mixer (in_params->num_chs)
\t */
\tfor (i = 0; i < in_params->num_chs; i++) {""",
                """\tif (!pp_ch_cnt || !in_params->num_chs ||
\t    (pp_ch_cnt == in_params->num_chs)) {
\t\tdev_dbg(rtd->dev,
\t\t\t"%s: Skip ch mixing, pp_ch_cnt %d in_ch_cnt %d\\n",
\t\t\t__func__, pp_ch_cnt, in_params->num_chs);
\t\treturn 0;
\t}

\tch_wght_coeff = kzalloc(in_params->num_chs * pp_ch_cnt * sizeof(int),
\t\t\t\tGFP_KERNEL);
\tif (!ch_wght_coeff)
\t\treturn -ENOMEM;

\t/*
\t * channel weight co-efficients is a m X n array, where
\t * m = number of input channels to ch mixer (pp_ch_cnt)
\t * n = number of output channels from ch mixer (in_params->num_chs)
\t */
\tfor (i = 0; i < min_t(int, in_params->num_chs, pp_ch_cnt); i++) {""",
            ),
            (
                """\tif (!prtd || !params) {
\t\tdev_err(rtd->dev,
\t\t\t"%s: invalid params prtd %pK params %pK",
\t\t\t __func__, prtd, params);
\t\tmutex_unlock(&lsm_dev->lock);
\t\treturn -EINVAL;
\t}""",
                """\tif (!prtd || !prtd->lsm_client || !params) {
\t\tdev_err(rtd->dev,
\t\t\t"%s: invalid params prtd %pK params %pK",
\t\t\t __func__, prtd, params);
\t\tmutex_unlock(&lsm_dev->lock);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tif (!substream->private_data) {
\t\tpr_err("%s: Invalid private_data", __func__);
\t\treturn -EINVAL;
\t}
\trtd = substream->private_data;

\tif (!prtd) {
\t\tdev_err(rtd->dev,
\t\t\t"%s: Invalid param %pK\\n", __func__, prtd);
\t\treturn 0;
\t}""",
                """\tif (!substream->private_data) {
\t\tpr_err("%s: Invalid private_data", __func__);
\t\treturn 0;
\t}
\trtd = substream->private_data;

\tif (!prtd) {
\t\tdev_err(rtd->dev,
\t\t\t"%s: Invalid param %pK\\n", __func__, prtd);
\t\treturn 0;
\t}""",
            ),
            (
                """\tprtd->appl_cnt = prtd->appl_cnt %
\t\tprtd->lsm_client->out_hw_params.period_count;
\tpcm_buf = prtd->lsm_client->lab_buffer[prtd->appl_cnt].data;
\tdev_dbg(rtd->dev,
\t\t"%s: copy the pcm data size %lu\\n",
\t\t__func__, fbytes);
\tif (pcm_buf) {
\t\tif (copy_to_user(buf, pcm_buf, fbytes)) {""",
                """\tif (!prtd->lsm_client || !prtd->lsm_client->lab_buffer ||
\t    !prtd->lsm_client->out_hw_params.period_count) {
\t\tdev_err(rtd->dev, "%s: Invalid lsm lab buffer state\\n",
\t\t\t__func__);
\t\treturn -EINVAL;
\t}
\tprtd->appl_cnt = prtd->appl_cnt %
\t\tprtd->lsm_client->out_hw_params.period_count;
\tpcm_buf = prtd->lsm_client->lab_buffer[prtd->appl_cnt].data;
\tdev_dbg(rtd->dev,
\t\t"%s: copy the pcm data size %lu\\n",
\t\t__func__, fbytes);
\tif (pcm_buf && fbytes <= prtd->lsm_client->lab_buffer[prtd->appl_cnt].size) {
\t\tif (copy_to_user(buf, pcm_buf, fbytes)) {""",
            ),
            (
                """static int msm_lsm_remove(struct platform_device *pdev)
{
\tstruct lsm_char_dev *lsm_dev;
\tlsm_dev = dev_get_drvdata(&pdev->dev);
\tmutex_destroy(&lsm_dev->lock);

\tsnd_soc_unregister_component(&pdev->dev);

\treturn 0;
}""",
                """static int msm_lsm_remove(struct platform_device *pdev)
{
\tstruct lsm_char_dev *lsm_dev;

\tsnd_soc_unregister_component(&pdev->dev);
\tlsm_dev = dev_get_drvdata(&pdev->dev);
\tif (lsm_dev)
\t\tmutex_destroy(&lsm_dev->lock);

\treturn 0;
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 9. techpack/audio/asoc/msm-pcm-afe-v2.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-pcm-afe-v2.c",
        "COS17_R9_W2A_PCM_AFE_FIX",
        "msm-pcm-afe-v2: fix capture_copy timeout/EFAULT bug, div0, DMA bounds, NULL checks & lock discipline",
        [
            (
                """\tif (prtd == NULL)
\t\treturn;
\tsubstream =  prtd->substream;
\truntime = substream->runtime;
\tpr_debug("%s\\n", __func__);
\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\tswitch (opcode) {
\tcase AFE_EVENT_RT_PROXY_PORT_STATUS: {
\t\tevent = (uint16_t)((0xFFFF0000 & payload[0]) >> 0x10);""",
                """\tif (prtd == NULL || !prtd->substream || !prtd->substream->runtime) /* COS17_R9_W2A_PCM_AFE_FIX */
\t\treturn;
\tsubstream =  prtd->substream;
\truntime = substream->runtime;
\tpr_debug("%s\\n", __func__);
\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\tswitch (opcode) {
\tcase AFE_EVENT_RT_PROXY_PORT_STATUS: {
\t\tif (!payload)
\t\t\tbreak;
\t\tevent = (uint16_t)((0xFFFF0000 & payload[0]) >> 0x10);""",
            ),
            (
                """\t\t\t\t\tbytes_one_sec =
\t\t\t\t\t\tdiv_u64(bytes_one_sec, 1000);
\t\t\t\t\tprtd->poll_time =
\t\t\t\t\t\tdiv_u64(period_bytes,
\t\t\t\t\t\tbytes_one_sec);""",
                """\t\t\t\t\tbytes_one_sec =
\t\t\t\t\t\tdiv_u64(bytes_one_sec, 1000);
\t\t\t\t\tif (bytes_one_sec)
\t\t\t\t\t\tprtd->poll_time =
\t\t\t\t\t\t\tdiv_u64(period_bytes,
\t\t\t\t\t\t\tbytes_one_sec);""",
            ),
            (
                """\tif (prtd == NULL)
\t\treturn;
\tsubstream =  prtd->substream;
\truntime = substream->runtime;
\trtd = substream->private_data;
\tport_id = rtd->cpu_dai->id;
\tpr_debug("%s\\n", __func__);
\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\tswitch (opcode) {
\tcase AFE_EVENT_RT_PROXY_PORT_STATUS: {
\t\tevent = (uint16_t)((0xFFFF0000 & payload[0]) >> 0x10);""",
                """\tif (prtd == NULL || !prtd->substream || !prtd->substream->runtime)
\t\treturn;
\tsubstream =  prtd->substream;
\truntime = substream->runtime;
\trtd = substream->private_data;
\tif (!rtd || !rtd->cpu_dai)
\t\treturn;
\tport_id = rtd->cpu_dai->id;
\tpr_debug("%s\\n", __func__);
\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\tswitch (opcode) {
\tcase AFE_EVENT_RT_PROXY_PORT_STATUS: {
\t\tif (!payload)
\t\t\tbreak;
\t\tevent = (uint16_t)((0xFFFF0000 & payload[0]) >> 0x10);""",
            ),
            (
                """\t\t\t\tbytes_one_sec = div_u64(bytes_one_sec, 1000);
\t\t\t\tprtd->poll_time =
\t\t\t\t\tdiv_u64(period_bytes, bytes_one_sec);""",
                """\t\t\t\tbytes_one_sec = div_u64(bytes_one_sec, 1000);
\t\t\t\tif (bytes_one_sec)
\t\t\t\t\tprtd->poll_time =
\t\t\t\t\t\tdiv_u64(period_bytes, bytes_one_sec);""",
            ),
            (
                """\tif (!prtd->audio_client) {
\t\tpr_debug("%s: Could not allocate memory\\n", __func__);
\t\tmutex_unlock(&prtd->lock);
\t\tkfree(prtd);
\t\treturn -ENOMEM;
\t}""",
                """\tif (!prtd->audio_client) {
\t\tpr_debug("%s: Could not allocate memory\\n", __func__);
\t\truntime->private_data = NULL;
\t\tmutex_unlock(&prtd->lock);
\t\tmutex_destroy(&prtd->lock);
\t\tkfree(prtd);
\t\treturn -ENOMEM;
\t}""",
            ),
            (
                """\tchar *hwbuf = runtime->dma_area + hwoff;
\tu32 mem_map_handle = 0;

\tpr_debug("%s : appl_ptr 0x%lx hw_ptr 0x%lx dest_to_copy 0x%pK\\n",""",
                """\tchar *hwbuf;
\tu32 mem_map_handle = 0;

\tif (!prtd || !runtime->dma_area || hwoff > runtime->dma_bytes ||
\t    fbytes > runtime->dma_bytes - hwoff)
\t\treturn -EINVAL;
\thwbuf = runtime->dma_area + hwoff;

\tpr_debug("%s : appl_ptr 0x%lx hw_ptr 0x%lx dest_to_copy 0x%pK\\n",""",
            ),
            (
                """\tint port_id = rtd->cpu_dai->id;
\tchar *hwbuf = runtime->dma_area + hwoff;
\tu32 mem_map_handle = 0;

\tif (!prtd->mmap_flag) {""",
                """\tint port_id;
\tchar *hwbuf;
\tu32 mem_map_handle = 0;

\tif (!prtd || !rtd || !rtd->cpu_dai || !runtime->dma_area ||
\t    hwoff > runtime->dma_bytes || fbytes > runtime->dma_bytes - hwoff)
\t\treturn -EINVAL;
\tport_id = rtd->cpu_dai->id;
\thwbuf = runtime->dma_area + hwoff;

\tif (!prtd->mmap_flag) {""",
            ),
            (
                """\t\tret = wait_event_timeout(prtd->read_wait,
\t\t\t\tatomic_read(&prtd->rec_bytes_avail),
\t\t\t\tmsecs_to_jiffies(TIMEOUT_MS));
\t\tif (ret < 0) {
\t\t\tpr_err("%s: wait_event_timeout failed\\n", __func__);

\t\t\tret = -ETIMEDOUT;
\t\t\tgoto fail;
\t\t}
\t\tatomic_set(&prtd->rec_bytes_avail, 0);
\t}
\tpr_debug("%s:appl_ptr 0x%lx hw_ptr 0x%lx src_to_copy 0x%pK\\n",
\t\t\t__func__, runtime->control->appl_ptr,
\t\t\truntime->status->hw_ptr, hwbuf);

\tif (copy_to_user(buf, hwbuf, fbytes)) {
\t\tpr_err("%s: copy to user failed\\n", __func__);

\t\tgoto fail;
\t\tret = -EFAULT;
\t}""",
                """\t\tret = wait_event_timeout(prtd->read_wait,
\t\t\t\tatomic_read(&prtd->rec_bytes_avail),
\t\t\t\tmsecs_to_jiffies(TIMEOUT_MS));
\t\tif (!ret) {
\t\t\tpr_err("%s: wait_event_timeout failed\\n", __func__);

\t\t\tret = -ETIMEDOUT;
\t\t\tgoto fail;
\t\t}
\t\tret = 0;
\t\tatomic_set(&prtd->rec_bytes_avail, 0);
\t}
\tpr_debug("%s:appl_ptr 0x%lx hw_ptr 0x%lx src_to_copy 0x%pK\\n",
\t\t\t__func__, runtime->control->appl_ptr,
\t\t\truntime->status->hw_ptr, hwbuf);

\tif (copy_to_user(buf, hwbuf, fbytes)) {
\t\tpr_err("%s: copy to user failed\\n", __func__);

\t\tret = -EFAULT;
\t\tgoto fail;
\t}""",
            ),
            (
                """\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct pcm_afe_info *prtd = runtime->private_data;

\tint ret = 0;

\tif (prtd->reset_event) {""",
                """\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct pcm_afe_info *prtd = runtime ? runtime->private_data : NULL;

\tint ret = 0;

\tif (!prtd)
\t\treturn -EINVAL;
\tif (prtd->reset_event) {""",
            ),
            (
                """\truntime = substream->runtime;
\tprtd = runtime->private_data;

\tmutex_lock(&prtd->lock);""",
                """\truntime = substream->runtime;
\tif (!runtime || !runtime->private_data)
\t\treturn 0;
\tprtd = runtime->private_data;

\tmutex_lock(&prtd->lock);""",
            ),
            (
                """\tq6afe_audio_client_free(prtd->audio_client);
\tmutex_unlock(&prtd->lock);
\tprtd->prepared--;
\tkfree(prtd);
\truntime->private_data = NULL;""",
                """\tq6afe_audio_client_free(prtd->audio_client);
\tif (prtd->prepared > 0)
\t\tprtd->prepared--;
\truntime->private_data = NULL;
\tmutex_unlock(&prtd->lock);
\tmutex_destroy(&prtd->lock);
\tkfree(prtd);""",
            ),
            (
                """static int msm_afe_prepare(struct snd_pcm_substream *substream)
{
\tint ret = 0;
\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct pcm_afe_info *prtd = runtime->private_data;

\tprtd->pcm_irq_pos = 0;
\tif (prtd->prepared)
\t\treturn 0;
\tmutex_lock(&prtd->lock);
\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK)
\t\tret = msm_afe_playback_prepare(substream);
\telse if (substream->stream == SNDRV_PCM_STREAM_CAPTURE)
\t\tret = msm_afe_capture_prepare(substream);
\tmutex_unlock(&prtd->lock);
\treturn ret;
}
static int msm_afe_mmap(struct snd_pcm_substream *substream,
\t\t\t\tstruct vm_area_struct *vma)
{
\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct pcm_afe_info *prtd = runtime->private_data;
\tstruct afe_audio_client *ac = prtd->audio_client;
\tstruct afe_audio_port_data *apd = ac->port;
\tstruct afe_audio_buffer *ab;
\tint dir = -1;

\tpr_debug("%s\\n", __func__);
\tprtd->mmap_flag = 1;

\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK)
\t\tdir = IN;
\telse
\t\tdir = OUT;
\tab = &(apd[dir].buf[0]);

\treturn msm_audio_ion_mmap((struct audio_buffer *)ab, vma);
}""",
                """static int msm_afe_prepare(struct snd_pcm_substream *substream)
{
\tint ret = 0;
\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct pcm_afe_info *prtd = runtime ? runtime->private_data : NULL;

\tif (!prtd)
\t\treturn -EINVAL;
\tmutex_lock(&prtd->lock);
\tprtd->pcm_irq_pos = 0;
\tif (prtd->prepared) {
\t\tmutex_unlock(&prtd->lock);
\t\treturn 0;
\t}
\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK)
\t\tret = msm_afe_playback_prepare(substream);
\telse if (substream->stream == SNDRV_PCM_STREAM_CAPTURE)
\t\tret = msm_afe_capture_prepare(substream);
\tmutex_unlock(&prtd->lock);
\treturn ret;
}
static int msm_afe_mmap(struct snd_pcm_substream *substream,
\t\t\t\tstruct vm_area_struct *vma)
{
\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct pcm_afe_info *prtd = runtime ? runtime->private_data : NULL;
\tstruct afe_audio_client *ac;
\tstruct afe_audio_port_data *apd;
\tstruct afe_audio_buffer *ab;
\tint dir = -1;

\tpr_debug("%s\\n", __func__);
\tif (!prtd || !prtd->audio_client)
\t\treturn -EINVAL;
\tac = prtd->audio_client;
\tapd = ac->port;

\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK)
\t\tdir = IN;
\telse
\t\tdir = OUT;
\tif (!apd[dir].buf)
\t\treturn -EINVAL;
\tprtd->mmap_flag = 1;
\tab = &(apd[dir].buf[0]);

\treturn msm_audio_ion_mmap((struct audio_buffer *)ab, vma);
}""",
            ),
            (
                """\tpr_debug("%s:\\n", __func__);

\tmutex_lock(&prtd->lock);""",
                """\tpr_debug("%s:\\n", __func__);
\tif (!prtd || !params_periods(params))
\t\treturn -EINVAL;

\tmutex_lock(&prtd->lock);""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 10. techpack/audio/asoc/msm-pcm-dtmf-v2.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-pcm-dtmf-v2.c",
        "COS17_R9_W2A_PCM_DTMF_FIX",
        "msm-pcm-dtmf-v2: fix prtd leak on close, DMA leak on hw_params, queue TOCTOU, pointer race & format mismatch",
        [
            (
                """\tpr_debug("%s: low_freq=%d high_freq=%d duration=%lld gain=%d\\n",
\t\t __func__, low_freq, high_freq, (int)duration, gain);""",
                """\tpr_debug("%s: low_freq=%d high_freq=%d duration=%lld gain=%d\\n", /* COS17_R9_W2A_PCM_DTMF_FIX */
\t\t __func__, low_freq, high_freq, (long long)duration, gain);""",
            ),
            (
                """\tstruct dtmf_drv_info *prtd = private_data;
\tunsigned long dsp_flags;

\tpr_debug("%s\\n", __func__);
\tif (prtd->capture_substream == NULL)
\t\treturn;

\t/* Copy dtmf detected info into out_queue. */
\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\t/* discarding dtmf detection info till start is received */
\tif (!list_empty(&prtd->free_out_queue) && prtd->capture_start) {
\t\tbuf_node = list_first_entry(&prtd->free_out_queue,
\t\t\t\t\t    struct dtmf_buf_node, list);
\t\tlist_del(&buf_node->list);
\t\tbuf_node->dtmf_det_pkt.high_freq = dtmf_det_pkt->high_freq;
\t\tbuf_node->dtmf_det_pkt.low_freq = dtmf_det_pkt->low_freq;
\t\tif (session != NULL)
\t\t\tstrlcpy(buf_node->dtmf_det_pkt.session,
\t\t\t\tsession, MAX_SESSION_NAME_LEN);

\t\tbuf_node->dtmf_det_pkt.dir = DTMF_IN_RX;
\t\tpr_debug("high =%d, low=%d session=%s\\n",
\t\t\t buf_node->dtmf_det_pkt.high_freq,
\t\t\t buf_node->dtmf_det_pkt.low_freq,
\t\t\t buf_node->dtmf_det_pkt.session);
\t\tlist_add_tail(&buf_node->list, &prtd->out_queue);
\t\tprtd->pcm_capture_irq_pos += prtd->pcm_capture_count;
\t\tspin_unlock_irqrestore(&prtd->dsp_lock, dsp_flags);
\t\tsnd_pcm_period_elapsed(prtd->capture_substream);
\t} else {""",
                """\tstruct dtmf_drv_info *prtd = private_data;
\tstruct snd_pcm_substream *substream = NULL;
\tunsigned long dsp_flags;

\tpr_debug("%s\\n", __func__);
\tif (!prtd || !dtmf_det_pkt)
\t\treturn;

\t/* Copy dtmf detected info into out_queue. */
\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\tsubstream = prtd->capture_substream;
\tif (!substream) {
\t\tspin_unlock_irqrestore(&prtd->dsp_lock, dsp_flags);
\t\treturn;
\t}
\t/* discarding dtmf detection info till start is received */
\tif (!list_empty(&prtd->free_out_queue) && prtd->capture_start) {
\t\tbuf_node = list_first_entry(&prtd->free_out_queue,
\t\t\t\t\t    struct dtmf_buf_node, list);
\t\tlist_del(&buf_node->list);
\t\tbuf_node->dtmf_det_pkt.high_freq = dtmf_det_pkt->high_freq;
\t\tbuf_node->dtmf_det_pkt.low_freq = dtmf_det_pkt->low_freq;
\t\tif (session != NULL)
\t\t\tstrlcpy(buf_node->dtmf_det_pkt.session,
\t\t\t\tsession, MAX_SESSION_NAME_LEN);
\t\telse
\t\t\tbuf_node->dtmf_det_pkt.session[0] = '\\0';

\t\tbuf_node->dtmf_det_pkt.dir = DTMF_IN_RX;
\t\tpr_debug("high =%d, low=%d session=%s\\n",
\t\t\t buf_node->dtmf_det_pkt.high_freq,
\t\t\t buf_node->dtmf_det_pkt.low_freq,
\t\t\t buf_node->dtmf_det_pkt.session);
\t\tlist_add_tail(&buf_node->list, &prtd->out_queue);
\t\tprtd->pcm_capture_irq_pos += prtd->pcm_capture_count;
\t\tspin_unlock_irqrestore(&prtd->dsp_lock, dsp_flags);
\t\tsnd_pcm_period_elapsed(substream);
\t} else {""",
            ),
            (
                """\tunsigned long dsp_flags = 0;

\tret = wait_event_interruptible_timeout(prtd->out_wait,
\t\t\t\t(!list_empty(&prtd->out_queue)),
\t\t\t\t1 * HZ);

\tif (ret > 0) {
\t\tif (fbytes <= DTMF_PKT_SIZE) {
\t\t\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\t\t\tbuf_node = list_first_entry(&prtd->out_queue,
\t\t\t\t\tstruct dtmf_buf_node, list);
\t\t\tlist_del(&buf_node->list);
\t\t\tspin_unlock_irqrestore(&prtd->dsp_lock, dsp_flags);""",
                """\tunsigned long dsp_flags = 0;

\tif (!prtd)
\t\treturn -EINVAL;

\tret = wait_event_interruptible_timeout(prtd->out_wait,
\t\t\t\t(!list_empty(&prtd->out_queue)),
\t\t\t\t1 * HZ);

\tif (ret > 0) {
\t\tif (fbytes <= DTMF_PKT_SIZE) {
\t\t\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\t\t\tif (list_empty(&prtd->out_queue)) {
\t\t\t\tspin_unlock_irqrestore(&prtd->dsp_lock, dsp_flags);
\t\t\t\treturn -EAGAIN;
\t\t\t}
\t\t\tbuf_node = list_first_entry(&prtd->out_queue,
\t\t\t\t\tstruct dtmf_buf_node, list);
\t\t\tlist_del(&buf_node->list);
\t\t\tspin_unlock_irqrestore(&prtd->dsp_lock, dsp_flags);""",
            ),
            (
                """\t\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE)
\t\t\tprtd->capture_instance--;""",
                """\t\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE &&
\t\t    prtd->capture_instance > 0)
\t\t\tprtd->capture_instance--;""",
            ),
            (
                """\t\t\tif (c_substream == NULL) {
\t\t\t\tpr_debug("c_substream is NULL\\n");
\t\t\t\tmutex_unlock(&prtd->lock);
\t\t\t\treturn -EINVAL;
\t\t\t}""",
                """\t\t\tif (c_substream == NULL) {
\t\t\t\tpr_debug("c_substream is NULL\\n");
\t\t\t\truntime->private_data = NULL;
\t\t\t\tmutex_unlock(&prtd->lock);
\t\t\t\tmutex_destroy(&prtd->lock);
\t\t\t\tkfree(prtd);
\t\t\t\treturn -EINVAL;
\t\t\t}""",
            ),
            (
                """\t\t\t\tdma_free_coherent(c_substream->pcm->card->dev,
\t\t\t\t\t\t  runtime->hw.buffer_bytes_max,
\t\t\t\t\t\t  c_dma_buf->area,
\t\t\t\t\t\t  c_dma_buf->addr);
\t\t\t\tc_dma_buf->area = NULL;
\t\t\t}
\t\t}
\t\tprtd->capture_substream = NULL;
\t\tmutex_unlock(&prtd->lock);
\t}

\treturn ret;""",
                """\t\t\t\tdma_free_coherent(c_substream->pcm->card->dev,
\t\t\t\t\t\t  runtime->hw.buffer_bytes_max,
\t\t\t\t\t\t  c_dma_buf->area,
\t\t\t\t\t\t  c_dma_buf->addr);
\t\t\t\tc_dma_buf->area = NULL;
\t\t\t}
\t\t}
\t\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\t\tprtd->capture_substream = NULL;
\t\tspin_unlock_irqrestore(&prtd->dsp_lock, dsp_flags);
\t\truntime->private_data = NULL;
\t\tmutex_unlock(&prtd->lock);
\t\tmutex_destroy(&prtd->lock);
\t\tkfree(prtd);
\t}

\treturn ret;""",
            ),
            (
                """\tstruct dtmf_buf_node *buf_node = NULL;
\tint i = 0, offset = 0;
\tint ret = 0;

\tpr_debug("%s: DTMF\\n", __func__);
\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE) {
\t\tmutex_lock(&prtd->lock);
\t\tdma_buf->dev.type = SNDRV_DMA_TYPE_DEV;
\t\tdma_buf->dev.dev = substream->pcm->card->dev;
\t\tdma_buf->private_data = NULL;

\t\tdma_buf->area = dma_alloc_coherent(substream->pcm->card->dev,
\t\t\t\t\t\truntime->hw.buffer_bytes_max,
\t\t\t\t\t\t&dma_buf->addr, GFP_KERNEL);
\t\tif (!dma_buf->area) {
\t\t\tpr_err("%s:MSM DTMF dma_alloc failed\\n", __func__);
\t\t\tmutex_unlock(&prtd->lock);
\t\t\treturn -ENOMEM;
\t\t}

\t\tdma_buf->bytes = runtime->hw.buffer_bytes_max;
\t\tmemset(dma_buf->area, 0, runtime->hw.buffer_bytes_max);

\t\tfor (i = 0; i < DTMF_MAX_Q_LEN; i++) {
\t\t\tpr_debug("node =%d\\n", i);
\t\t\tbuf_node = (void *) dma_buf->area + offset;
\t\t\tlist_add_tail(&buf_node->list,
\t\t\t\t      &prtd->free_out_queue);
\t\t\toffset = offset + sizeof(struct dtmf_buf_node);
\t\t}""",
                """\tstruct dtmf_buf_node *buf_node = NULL;
\tstruct list_head *ptr = NULL;
\tstruct list_head *next = NULL;
\tunsigned long dsp_flags = 0;
\tint i = 0, offset = 0;
\tint ret = 0;

\tpr_debug("%s: DTMF\\n", __func__);
\tif (!prtd)
\t\treturn -EINVAL;
\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE) {
\t\tmutex_lock(&prtd->lock);
\t\tif (dma_buf->area != NULL) {
\t\t\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\t\t\tlist_for_each_safe(ptr, next, &prtd->out_queue) {
\t\t\t\tbuf_node = list_entry(ptr, struct dtmf_buf_node, list);
\t\t\t\tlist_del(&buf_node->list);
\t\t\t}
\t\t\tlist_for_each_safe(ptr, next, &prtd->free_out_queue) {
\t\t\t\tbuf_node = list_entry(ptr, struct dtmf_buf_node, list);
\t\t\t\tlist_del(&buf_node->list);
\t\t\t}
\t\t\tspin_unlock_irqrestore(&prtd->dsp_lock, dsp_flags);
\t\t\tdma_free_coherent(substream->pcm->card->dev,
\t\t\t\t\t  dma_buf->bytes,
\t\t\t\t\t  dma_buf->area,
\t\t\t\t\t  dma_buf->addr);
\t\t\tdma_buf->area = NULL;
\t\t}
\t\tdma_buf->dev.type = SNDRV_DMA_TYPE_DEV;
\t\tdma_buf->dev.dev = substream->pcm->card->dev;
\t\tdma_buf->private_data = NULL;

\t\tdma_buf->area = dma_alloc_coherent(substream->pcm->card->dev,
\t\t\t\t\t\truntime->hw.buffer_bytes_max,
\t\t\t\t\t\t&dma_buf->addr, GFP_KERNEL);
\t\tif (!dma_buf->area) {
\t\t\tpr_err("%s:MSM DTMF dma_alloc failed\\n", __func__);
\t\t\tmutex_unlock(&prtd->lock);
\t\t\treturn -ENOMEM;
\t\t}

\t\tdma_buf->bytes = runtime->hw.buffer_bytes_max;
\t\tmemset(dma_buf->area, 0, runtime->hw.buffer_bytes_max);

\t\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\t\tfor (i = 0; i < DTMF_MAX_Q_LEN; i++) {
\t\t\tpr_debug("node =%d\\n", i);
\t\t\tbuf_node = (void *) dma_buf->area + offset;
\t\t\tlist_add_tail(&buf_node->list,
\t\t\t\t      &prtd->free_out_queue);
\t\t\toffset = offset + sizeof(struct dtmf_buf_node);
\t\t}
\t\tspin_unlock_irqrestore(&prtd->dsp_lock, dsp_flags);""",
            ),
            (
                """\tpr_debug("%s: DTMF\\n", __func__);

\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE) {
\t\tmutex_lock(&prtd->lock);""",
                """\tpr_debug("%s: DTMF\\n", __func__);
\tif (!prtd)
\t\treturn -EINVAL;

\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE) {
\t\tmutex_lock(&prtd->lock);""",
            ),
            (
                """\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct dtmf_drv_info *prtd = runtime->private_data;

\tswitch (cmd) {""",
                """\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct dtmf_drv_info *prtd = runtime ? runtime->private_data : NULL;

\tif (!prtd)
\t\treturn -EINVAL;

\tswitch (cmd) {""",
            ),
            (
                """static snd_pcm_uframes_t msm_pcm_pointer(struct snd_pcm_substream *substream)
{
\tsnd_pcm_uframes_t ret = 0;
\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct dtmf_drv_info *prtd = runtime->private_data;

\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE) {
\t\tif (prtd->pcm_capture_irq_pos >= prtd->pcm_capture_size)
\t\t\tprtd->pcm_capture_irq_pos = 0;
\t\tret = bytes_to_frames(runtime, (prtd->pcm_capture_irq_pos));
\t}

\treturn ret;
}""",
                """static snd_pcm_uframes_t msm_pcm_pointer(struct snd_pcm_substream *substream)
{
\tsnd_pcm_uframes_t ret = 0;
\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct dtmf_drv_info *prtd = runtime ? runtime->private_data : NULL;
\tunsigned long dsp_flags = 0;
\tunsigned int irq_pos = 0;

\tif (!prtd)
\t\treturn 0;

\tif (substream->stream == SNDRV_PCM_STREAM_CAPTURE) {
\t\tspin_lock_irqsave(&prtd->dsp_lock, dsp_flags);
\t\tif (prtd->pcm_capture_irq_pos >= prtd->pcm_capture_size)
\t\t\tprtd->pcm_capture_irq_pos = 0;
\t\tirq_pos = prtd->pcm_capture_irq_pos;
\t\tspin_unlock_irqrestore(&prtd->dsp_lock, dsp_flags);
\t\tret = bytes_to_frames(runtime, irq_pos);
\t}

\treturn ret;
}""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 11. techpack/audio/asoc/msm-pcm-host-voice-v2.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-pcm-host-voice-v2.c",
        "COS17_R9_W2A_PCM_HOST_VOICE_FIX",
        "msm-pcm-host-voice-v2: fix sess_indx/tap_pnt OOB, queue TOCTOU, user copy bounds, kvaddr NULL & DMA leak",
        [
            (
                """\tstruct session *sess = NULL;

\tsess = &prtd->session[prtd->mixer_conf.sess_indx];
\ttxtp = &sess->tx_tap_point;
\trxtp = &sess->rx_tap_point;
\tpaddr = sess->sess_paddr;""",
                """\tstruct session *sess = NULL; /* COS17_R9_W2A_PCM_HOST_VOICE_FIX */

\tif (prtd->mixer_conf.sess_indx < VOICE_INDEX ||
\t    prtd->mixer_conf.sess_indx >= MAX_SESSION)
\t\treturn;
\tsess = &prtd->session[prtd->mixer_conf.sess_indx];
\ttxtp = &sess->tx_tap_point;
\trxtp = &sess->rx_tap_point;
\tpaddr = sess->sess_paddr;""",
            ),
            (
                """\tif (prtd->mixer_conf.sess_indx >= 0)
\t\tpaddr = prtd->session[prtd->mixer_conf.sess_indx].sess_paddr;
\telse
\t\tpaddr = 0;

\tif (paddr) {
\t\tvoc_send_cvp_unmap_vocpcm_memory(voc_get_session_id(sess_name));
\t\thpcm_free_allocated_mem(prtd);""",
                """\tif (prtd->mixer_conf.sess_indx >= VOICE_INDEX &&
\t    prtd->mixer_conf.sess_indx < MAX_SESSION)
\t\tpaddr = prtd->session[prtd->mixer_conf.sess_indx].sess_paddr;
\telse
\t\tpaddr = 0;

\tif (paddr) {
\t\tif (sess_name)
\t\t\tvoc_send_cvp_unmap_vocpcm_memory(voc_get_session_id(sess_name));
\t\thpcm_free_allocated_mem(prtd);""",
            ),
            (
                """\tchar *sess_name = hpcm_get_sess_name(prtd->mixer_conf.sess_indx);
\tstruct session *sess = NULL;

\tsess = &prtd->session[prtd->mixer_conf.sess_indx];

\tret = voc_send_cvp_map_vocpcm_memory(voc_get_session_id(sess_name),""",
                """\tchar *sess_name = hpcm_get_sess_name(prtd->mixer_conf.sess_indx);
\tstruct session *sess = NULL;

\tif (prtd->mixer_conf.sess_indx < VOICE_INDEX ||
\t    prtd->mixer_conf.sess_indx >= MAX_SESSION || !sess_name)
\t\treturn -EINVAL;
\tsess = &prtd->session[prtd->mixer_conf.sess_indx];

\tret = voc_send_cvp_map_vocpcm_memory(voc_get_session_id(sess_name),""",
            ),
            (
                """\tstruct session *sess = NULL;

\tsess = &prtd->session[prtd->mixer_conf.sess_indx];
\ttxtp = &sess->tx_tap_point;
\trxtp = &sess->rx_tap_point;

\tresult = msm_audio_ion_alloc(&sess->dma_buf,""",
                """\tstruct session *sess = NULL;

\tif (prtd->mixer_conf.sess_indx < VOICE_INDEX ||
\t    prtd->mixer_conf.sess_indx >= MAX_SESSION)
\t\treturn -EINVAL;
\tsess = &prtd->session[prtd->mixer_conf.sess_indx];
\ttxtp = &sess->tx_tap_point;
\trxtp = &sess->rx_tap_point;

\tresult = msm_audio_ion_alloc(&sess->dma_buf,""",
            ),
            (
                """\tif (prtd->mixer_conf.rx.enable && (get_tappnt_value(pcm_id) == RX)) {
\t\tif (hpcm_all_dais_are_ready(prtd->mixer_conf.rx.direction,
\t\t\t\t\t    tp, HPCM_PREPARED)) {
\t\t\tpr_debug("%s: RX conditions met\\n", __func__);
\t\t\ttap_pnt[*no_of_tp].tap_point =
\t\t\t\t\tVSS_IVPCM_TAP_POINT_RX_DEFAULT;
\t\t\ttap_pnt[*no_of_tp].direction =
\t\t\t\t\tprtd->mixer_conf.rx.direction;
\t\t\ttap_pnt[*no_of_tp].sampling_rate =
\t\t\t\t\tprtd->mixer_conf.rx.sample_rate;
\t\t\t(*no_of_tp)++;
\t\t}
\t}

\tif (prtd->mixer_conf.tx.enable && (get_tappnt_value(pcm_id) == TX)) {
\t\tif (hpcm_all_dais_are_ready(prtd->mixer_conf.tx.direction,
\t\t\t\t\t    tp, HPCM_PREPARED)) {
\t\t\tpr_debug("%s: TX conditions met\\n", __func__);
\t\t\ttap_pnt[*no_of_tp].tap_point =
\t\t\t\t\t\tVSS_IVPCM_TAP_POINT_TX_DEFAULT;
\t\t\ttap_pnt[*no_of_tp].direction =
\t\t\t\t\t\tprtd->mixer_conf.tx.direction;
\t\t\ttap_pnt[*no_of_tp].sampling_rate =
\t\t\t\t\t\tprtd->mixer_conf.tx.sample_rate;
\t\t\t(*no_of_tp)++;
\t\t}
\t}

\tif (*no_of_tp != no_of_tp_req && *no_of_tp > 2) {
\t\tpr_err("%s:: Invalid hpcm start request\\n", __func__);
\t\tmemset(&prtd->start_cmd, 0, sizeof(struct start_cmd));
\t\treturn -EINVAL;
\t}

\tif ((prtd->mixer_conf.tx.enable || prtd->mixer_conf.rx.enable) &&
\t    *no_of_tp == no_of_tp_req) {
\t\tvoc_send_cvp_start_vocpcm(voc_get_session_id(sess_name),
\t\t\t\t\t  tap_pnt, *no_of_tp);""",
                """\tif (!sess_name) {
\t\tpr_err("%s: invalid session idx %d\\n", __func__, indx);
\t\treturn -EINVAL;
\t}

\tif (prtd->mixer_conf.rx.enable && (get_tappnt_value(pcm_id) == RX)) {
\t\tif (hpcm_all_dais_are_ready(prtd->mixer_conf.rx.direction,
\t\t\t\t\t    tp, HPCM_PREPARED)) {
\t\t\tif (*no_of_tp >= ARRAY_SIZE(prtd->start_cmd.tap_pnt)) {
\t\t\t\tpr_err("%s: tap_pnt overflow (%u)\\n", __func__, *no_of_tp);
\t\t\t\tmemset(&prtd->start_cmd, 0, sizeof(struct start_cmd));
\t\t\t\treturn -EINVAL;
\t\t\t}
\t\t\tpr_debug("%s: RX conditions met\\n", __func__);
\t\t\ttap_pnt[*no_of_tp].tap_point =
\t\t\t\t\tVSS_IVPCM_TAP_POINT_RX_DEFAULT;
\t\t\ttap_pnt[*no_of_tp].direction =
\t\t\t\t\tprtd->mixer_conf.rx.direction;
\t\t\ttap_pnt[*no_of_tp].sampling_rate =
\t\t\t\t\tprtd->mixer_conf.rx.sample_rate;
\t\t\t(*no_of_tp)++;
\t\t}
\t}

\tif (prtd->mixer_conf.tx.enable && (get_tappnt_value(pcm_id) == TX)) {
\t\tif (hpcm_all_dais_are_ready(prtd->mixer_conf.tx.direction,
\t\t\t\t\t    tp, HPCM_PREPARED)) {
\t\t\tif (*no_of_tp >= ARRAY_SIZE(prtd->start_cmd.tap_pnt)) {
\t\t\t\tpr_err("%s: tap_pnt overflow (%u)\\n", __func__, *no_of_tp);
\t\t\t\tmemset(&prtd->start_cmd, 0, sizeof(struct start_cmd));
\t\t\t\treturn -EINVAL;
\t\t\t}
\t\t\tpr_debug("%s: TX conditions met\\n", __func__);
\t\t\ttap_pnt[*no_of_tp].tap_point =
\t\t\t\t\t\tVSS_IVPCM_TAP_POINT_TX_DEFAULT;
\t\t\ttap_pnt[*no_of_tp].direction =
\t\t\t\t\t\tprtd->mixer_conf.tx.direction;
\t\t\ttap_pnt[*no_of_tp].sampling_rate =
\t\t\t\t\t\tprtd->mixer_conf.tx.sample_rate;
\t\t\t(*no_of_tp)++;
\t\t}
\t}

\tif (*no_of_tp != no_of_tp_req && *no_of_tp > 2) {
\t\tpr_err("%s:: Invalid hpcm start request\\n", __func__);
\t\tmemset(&prtd->start_cmd, 0, sizeof(struct start_cmd));
\t\treturn -EINVAL;
\t}

\tif ((prtd->mixer_conf.tx.enable || prtd->mixer_conf.rx.enable) &&
\t    *no_of_tp == no_of_tp_req) {
\t\tvoc_send_cvp_start_vocpcm(voc_get_session_id(sess_name),
\t\t\t\t\t  tap_pnt, *no_of_tp);""",
            ),
            (
                """\t\tif (*len > HPCM_MAX_VOC_PKT_SIZE) {
\t\t\tpr_err("%s: Playback data len %d overflow\\n",
\t\t\t\t__func__, *len);
\t\t\t*len = 0;
\t\t\tlist_add_tail(&buf_node->list, &dai_data->free_queue);
\t\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);
\t\t\twake_up(&dai_data->queue_wait);
\t\t\treturn;
\t\t}

\t\tmemcpy((u8 *)dai_data->vocpcm_ion_buffer.kvaddr,
\t\t       &buf_node->frame.voc_pkt[0],
\t\t       buf_node->frame.len);""",
                """\t\tif (*len > HPCM_MAX_VOC_PKT_SIZE ||
\t\t    !dai_data->vocpcm_ion_buffer.kvaddr) {
\t\t\tpr_err("%s: Playback data len %d overflow or NULL kvaddr\\n",
\t\t\t\t__func__, *len);
\t\t\t*len = 0;
\t\t\tlist_add_tail(&buf_node->list, &dai_data->free_queue);
\t\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);
\t\t\twake_up(&dai_data->queue_wait);
\t\t\treturn;
\t\t}

\t\tmemcpy((u8 *)dai_data->vocpcm_ion_buffer.kvaddr,
\t\t       &buf_node->frame.voc_pkt[0],
\t\t       buf_node->frame.len);""",
            ),
            (
                """\tif (!list_empty(&dai_data->free_queue)) {
\t\tbuf_node = list_first_entry(&dai_data->free_queue,
\t\t\t\t\tstruct hpcm_buf_node, list);
\t\tlist_del(&buf_node->list);
\t\tbuf_node->frame.len = len;
\t\tmemcpy(&buf_node->frame.voc_pkt[0],
\t\t       (uint8_t *)dai_data->vocpcm_ion_buffer.kvaddr,
\t\t       buf_node->frame.len);""",
                """\tif (!list_empty(&dai_data->free_queue) &&
\t    dai_data->vocpcm_ion_buffer.kvaddr) {
\t\tbuf_node = list_first_entry(&dai_data->free_queue,
\t\t\t\t\tstruct hpcm_buf_node, list);
\t\tlist_del(&buf_node->list);
\t\tbuf_node->frame.len = len;
\t\tmemcpy(&buf_node->frame.voc_pkt[0],
\t\t       (uint8_t *)dai_data->vocpcm_ion_buffer.kvaddr,
\t\t       buf_node->frame.len);""",
            ),
            (
                """\tstruct vss_ivpcm_evt_push_buffer_v2_t push_buff_event;
\tstruct tap_point *tp = NULL;
\tint in_buf_len = 0;
\tstruct tappnt_mxr_data *tmd = NULL;
\tchar *sess_name = hpcm_get_sess_name(prtd->mixer_conf.sess_indx);

\t/* If it's not a timetick, it's a error notification, drop the event */
\tif ((notify_evt->notify_mask & VSS_IVPCM_NOTIFY_MASK_TIMETICK) == 0) {""",
                """\tstruct vss_ivpcm_evt_push_buffer_v2_t push_buff_event = { 0 };
\tstruct tap_point *tp = NULL;
\tint in_buf_len = 0;
\tstruct tappnt_mxr_data *tmd = NULL;
\tchar *sess_name;

\tif (!prtd || !notify_evt)
\t\treturn;
\tsess_name = hpcm_get_sess_name(prtd->mixer_conf.sess_indx);
\tif (!sess_name)
\t\treturn;

\t/* If it's not a timetick, it's a error notification, drop the event */
\tif ((notify_evt->notify_mask & VSS_IVPCM_NOTIFY_MASK_TIMETICK) == 0) {""",
            ),
            (
                """\tcase VSS_IVPCM_TAP_POINT_DIR_OUT:
\t\tpush_buff_event.push_buf_mask =
\t\t\t VSS_IVPCM_PUSH_BUFFER_MASK_OUTPUT_BUFFER;
\t\tbreak;
\t}""",
                """\tcase VSS_IVPCM_TAP_POINT_DIR_OUT:
\t\tpush_buff_event.push_buf_mask =
\t\t\t VSS_IVPCM_PUSH_BUFFER_MASK_OUTPUT_BUFFER;
\t\tbreak;
\tdefault:
\t\treturn;
\t}""",
            ),
            (
                """\truntime = substream->runtime;
\tprtd = runtime->private_data;
\tsess_name = hpcm_get_sess_name(prtd->mixer_conf.sess_indx);
\tdai_data = hpcm_get_dai_data(substream->pcm->id, prtd);

\tif (dai_data == NULL) {
\t\tpr_err("%s, dai_data is NULL\\n", __func__);

\t\tret = -EINVAL;
\t\treturn ret;
\t}

\twake_up(&dai_data->queue_wait);
\tmutex_lock(&prtd->lock);

\ttmd = hpcm_get_tappnt_mixer_data(substream->pcm->id, prtd);

\ttp = hpcm_get_tappoint_data(substream->pcm->id, prtd);
\t/* Send stop command */
\tvoc_send_cvp_stop_vocpcm(voc_get_session_id(sess_name));""",
                """\truntime = substream->runtime;
\tif (!runtime || !runtime->private_data)
\t\treturn -EINVAL;
\tprtd = runtime->private_data;
\tdai_data = hpcm_get_dai_data(substream->pcm->id, prtd);

\tif (dai_data == NULL) {
\t\tpr_err("%s, dai_data is NULL\\n", __func__);

\t\tret = -EINVAL;
\t\treturn ret;
\t}

\twake_up(&dai_data->queue_wait);
\tmutex_lock(&prtd->lock);
\tsess_name = hpcm_get_sess_name(prtd->mixer_conf.sess_indx);

\ttmd = hpcm_get_tappnt_mixer_data(substream->pcm->id, prtd);

\ttp = hpcm_get_tappoint_data(substream->pcm->id, prtd);
\t/* Send stop command */
\tif (sess_name)
\t\tvoc_send_cvp_stop_vocpcm(voc_get_session_id(sess_name));""",
            ),
            (
                """\tif (ret > 0) {
\t\tif (fbytes <= HPCM_MAX_VOC_PKT_SIZE) {
\t\t\tspin_lock_irqsave(&dai_data->dsp_lock, dsp_flags);
\t\t\tbuf_node =
\t\t\t\tlist_first_entry(&dai_data->free_queue,
\t\t\t\t\t\tstruct hpcm_buf_node, list);
\t\t\tlist_del(&buf_node->list);
\t\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);
\t\t\tret = copy_from_user(&buf_node->frame.voc_pkt, buf,
\t\t\t\t\t     fbytes);
\t\t\tbuf_node->frame.len = fbytes;
\t\t\tspin_lock_irqsave(&dai_data->dsp_lock, dsp_flags);
\t\t\tlist_add_tail(&buf_node->list, &dai_data->filled_queue);
\t\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);""",
                """\tif (ret > 0) {
\t\tif (fbytes <= HPCM_MAX_VOC_PKT_SIZE) {
\t\t\tspin_lock_irqsave(&dai_data->dsp_lock, dsp_flags);
\t\t\tif (list_empty(&dai_data->free_queue)) {
\t\t\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);
\t\t\t\tret = (dai_data->state == HPCM_STOPPED) ? -EIO : -EAGAIN;
\t\t\t\tgoto done;
\t\t\t}
\t\t\tbuf_node =
\t\t\t\tlist_first_entry(&dai_data->free_queue,
\t\t\t\t\t\tstruct hpcm_buf_node, list);
\t\t\tlist_del(&buf_node->list);
\t\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);
\t\t\tret = copy_from_user(&buf_node->frame.voc_pkt, buf,
\t\t\t\t\t     fbytes);
\t\t\tif (ret) {
\t\t\t\tpr_err("%s: Copy from user returned %d\\n",
\t\t\t\t       __func__, ret);
\t\t\t\tspin_lock_irqsave(&dai_data->dsp_lock, dsp_flags);
\t\t\t\tlist_add_tail(&buf_node->list, &dai_data->free_queue);
\t\t\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);
\t\t\t\tret = -EFAULT;
\t\t\t\tgoto done;
\t\t\t}
\t\t\tbuf_node->frame.len = fbytes;
\t\t\tspin_lock_irqsave(&dai_data->dsp_lock, dsp_flags);
\t\t\tlist_add_tail(&buf_node->list, &dai_data->filled_queue);
\t\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);""",
            ),
            (
                """\tif (ret > 0) {
\t\tif (fbytes <= HPCM_MAX_VOC_PKT_SIZE) {
\t\t\tspin_lock_irqsave(&dai_data->dsp_lock, dsp_flags);
\t\t\tbuf_node = list_first_entry(&dai_data->filled_queue,
\t\t\t\t\tstruct hpcm_buf_node, list);
\t\t\tlist_del(&buf_node->list);
\t\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);
\t\t\tret = copy_to_user(buf, &buf_node->frame.voc_pkt,
\t\t\t\t\t   buf_node->frame.len);""",
                """\tif (ret > 0) {
\t\tif (fbytes <= HPCM_MAX_VOC_PKT_SIZE) {
\t\t\tunsigned long copy_len;

\t\t\tspin_lock_irqsave(&dai_data->dsp_lock, dsp_flags);
\t\t\tif (list_empty(&dai_data->filled_queue)) {
\t\t\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);
\t\t\t\tret = (dai_data->state == HPCM_STOPPED) ? -EIO : -EAGAIN;
\t\t\t\tgoto done;
\t\t\t}
\t\t\tbuf_node = list_first_entry(&dai_data->filled_queue,
\t\t\t\t\tstruct hpcm_buf_node, list);
\t\t\tlist_del(&buf_node->list);
\t\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);
\t\t\tcopy_len = min_t(unsigned long, fbytes,
\t\t\t\t\t min_t(u32, buf_node->frame.len,
\t\t\t\t\t       HPCM_MAX_VOC_PKT_SIZE));
\t\t\tret = copy_to_user(buf, &buf_node->frame.voc_pkt,
\t\t\t\t\t   copy_len);""",
            ),
            (
                """\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct snd_dma_buffer *dma_buf = &substream->dma_buffer;
\tstruct hpcm_drv *prtd = (struct hpcm_drv *)runtime->private_data;
\tint ret = 0;

\tpr_debug("%s: %s\\n", __func__, substream->pcm->id);
\tmutex_lock(&prtd->lock);

\t/* Allocate and map voice host PCM ion buffer */
\tif (prtd->session[prtd->mixer_conf.sess_indx].sess_paddr == 0) {""",
                """\tstruct snd_pcm_runtime *runtime = substream->runtime;
\tstruct snd_dma_buffer *dma_buf = &substream->dma_buffer;
\tstruct hpcm_drv *prtd = (struct hpcm_drv *)runtime->private_data;
\tstruct dai_data *dai_data = NULL;
\tstruct list_head *ptr = NULL;
\tstruct list_head *next = NULL;
\tstruct hpcm_buf_node *buf_node = NULL;
\tunsigned long dsp_flags = 0;
\tint ret = 0;

\tpr_debug("%s: %s\\n", __func__, substream->pcm->id);
\tif (!prtd)
\t\treturn -EINVAL;
\tmutex_lock(&prtd->lock);
\tif (prtd->mixer_conf.sess_indx < VOICE_INDEX ||
\t    prtd->mixer_conf.sess_indx >= MAX_SESSION) {
\t\tret = -EINVAL;
\t\tgoto done;
\t}
\tdai_data = hpcm_get_dai_data(substream->pcm->id, prtd);
\tif (!dai_data) {
\t\tret = -EINVAL;
\t\tgoto done;
\t}

\t/* Allocate and map voice host PCM ion buffer */
\tif (prtd->session[prtd->mixer_conf.sess_indx].sess_paddr == 0) {""",
            ),
            (
                """\tdma_buf->dev.type = SNDRV_DMA_TYPE_DEV;
\tdma_buf->dev.dev = substream->pcm->card->dev;
\tdma_buf->private_data = NULL;

\tdma_buf->area = dma_alloc_coherent(substream->pcm->card->dev,
\t\t\truntime->hw.buffer_bytes_max,
\t\t\t&dma_buf->addr, GFP_KERNEL);

\tif (!dma_buf->area) {
\t\tpr_err("%s:MSM dma_alloc failed\\n", __func__);
\t\tret = -ENOMEM;
\t\tgoto done;
\t}

\tdma_buf->bytes = runtime->hw.buffer_bytes_max;
\tmemset(dma_buf->area, 0, runtime->hw.buffer_bytes_max);

\thpcm_create_free_queue(dma_buf,
\t\thpcm_get_dai_data(substream->pcm->id, prtd));""",
                """\tif (dma_buf->area != NULL) {
\t\tspin_lock_irqsave(&dai_data->dsp_lock, dsp_flags);
\t\tlist_for_each_safe(ptr, next, &dai_data->filled_queue) {
\t\t\tbuf_node = list_entry(ptr, struct hpcm_buf_node, list);
\t\t\tlist_del(&buf_node->list);
\t\t}
\t\tlist_for_each_safe(ptr, next, &dai_data->free_queue) {
\t\t\tbuf_node = list_entry(ptr, struct hpcm_buf_node, list);
\t\t\tlist_del(&buf_node->list);
\t\t}
\t\tspin_unlock_irqrestore(&dai_data->dsp_lock, dsp_flags);
\t\tdma_free_coherent(substream->pcm->card->dev,
\t\t\tdma_buf->bytes, dma_buf->area, dma_buf->addr);
\t\tdma_buf->area = NULL;
\t}

\tdma_buf->dev.type = SNDRV_DMA_TYPE_DEV;
\tdma_buf->dev.dev = substream->pcm->card->dev;
\tdma_buf->private_data = NULL;

\tdma_buf->area = dma_alloc_coherent(substream->pcm->card->dev,
\t\t\truntime->hw.buffer_bytes_max,
\t\t\t&dma_buf->addr, GFP_KERNEL);

\tif (!dma_buf->area) {
\t\tpr_err("%s:MSM dma_alloc failed\\n", __func__);
\t\tret = -ENOMEM;
\t\tgoto done;
\t}

\tdma_buf->bytes = runtime->hw.buffer_bytes_max;
\tmemset(dma_buf->area, 0, runtime->hw.buffer_bytes_max);

\thpcm_create_free_queue(dma_buf, dai_data);""",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 12. techpack/audio/asoc/msm-pcm-loopback-v2.c
    # ------------------------------------------------------------------
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-pcm-loopback-v2.c",
        "COS17_R9_W2A_PCM_LOOPBACK_FIX",
        "msm-pcm-loopback-v2: fix NULL derefs, open instance leak, close dangling substreams, chmixer OOB & remove UAF",
        [
            (
                """\tWARN_ON(!pcm);

\tpr_debug("%s: event 0x%x\\n", __func__, event);""",
                """\tif (WARN_ON(!pcm) || !pcm->audio_client) /* COS17_R9_W2A_PCM_LOOPBACK_FIX */
\t\treturn;

\tpr_debug("%s: event 0x%x\\n", __func__, event);""",
            ),
            (
                """\tpr_debug("%s:\\n", __func__);

\tif (pcm->playback_substream != NULL)""",
                """\tpr_debug("%s:\\n", __func__);
\tif (!pcm)
\t\treturn;

\tif (pcm->playback_substream != NULL)""",
            ),
            (
                """\tcase APR_BASIC_RSP_RESULT: {
\t\tswitch (payload[0]) {""",
                """\tcase APR_BASIC_RSP_RESULT: {
\t\tif (!payload)
\t\t\treturn;
\t\tswitch (payload[0]) {""",
            ),
            (
                """\t\tif (!pdata) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: platform data not populated\\n", __func__);
\t\t\tmutex_unlock(&pcm->lock);
\t\t\treturn -EINVAL;
\t\t}

\t\tpcm->audio_client = q6asm_audio_client_alloc(
\t\t\t\t(app_cb)msm_pcm_loopback_event_handler, pcm);
\t\tif (!pcm->audio_client) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: Could not allocate memory\\n", __func__);
\t\t\tmutex_unlock(&pcm->lock);
\t\t\treturn -ENOMEM;
\t\t}""",
                """\t\tif (!pdata) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: platform data not populated\\n", __func__);
\t\t\tpcm->instance--;
\t\t\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK)
\t\t\t\tpcm->playback_substream = NULL;
\t\t\telse if (substream->stream == SNDRV_PCM_STREAM_CAPTURE)
\t\t\t\tpcm->capture_substream = NULL;
\t\t\tmutex_unlock(&pcm->lock);
\t\t\treturn -EINVAL;
\t\t}

\t\tpcm->audio_client = q6asm_audio_client_alloc(
\t\t\t\t(app_cb)msm_pcm_loopback_event_handler, pcm);
\t\tif (!pcm->audio_client) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: Could not allocate memory\\n", __func__);
\t\t\tpcm->instance--;
\t\t\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK)
\t\t\t\tpcm->playback_substream = NULL;
\t\t\telse if (substream->stream == SNDRV_PCM_STREAM_CAPTURE)
\t\t\t\tpcm->capture_substream = NULL;
\t\t\tmutex_unlock(&pcm->lock);
\t\t\treturn -ENOMEM;
\t\t}""",
            ),
            (
                """\t\tif (ret < 0) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: pcm out open failed\\n", __func__);
\t\t\tq6asm_audio_client_free(pcm->audio_client);
\t\t\tpcm->audio_client = NULL;
\t\t\tmutex_unlock(&pcm->lock);
\t\t\treturn -ENOMEM;
\t\t}""",
                """\t\tif (ret < 0) {
\t\t\tdev_err(component->dev,
\t\t\t\t"%s: pcm out open failed\\n", __func__);
\t\t\tq6asm_audio_client_free(pcm->audio_client);
\t\t\tpcm->audio_client = NULL;
\t\t\tpcm->instance--;
\t\t\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK)
\t\t\t\tpcm->playback_substream = NULL;
\t\t\telse if (substream->stream == SNDRV_PCM_STREAM_CAPTURE)
\t\t\t\tpcm->capture_substream = NULL;
\t\t\tmutex_unlock(&pcm->lock);
\t\t\treturn -ENOMEM;
\t\t}""",
            ),
            (
                """\tif (!component) {
\t\tpr_err("%s: component is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&pcm->lock);

\tdev_dbg(component->dev, "%s: end pcm call:%d\\n",
\t\t__func__, substream->stream);
\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK)
\t\tpcm->playback_start = 0;
\telse if (substream->stream == SNDRV_PCM_STREAM_CAPTURE)
\t\tpcm->capture_start = 0;

\tpcm->instance--;
\tif (!pcm->playback_start || !pcm->capture_start) {
\t\tdev_dbg(component->dev, "%s: end pcm call\\n", __func__);
\t\tstop_pcm(pcm);
\t}

\tif (!pcm->instance) {
\t\tmutex_lock(&loopback_session_lock);
\t\tfor (n = 0; n < LOOPBACK_SESSION_MAX; n++) {
\t\t\tif (!strcmp(rtd->dai_link->stream_name,
\t\t\t\t\tsession_map[n].stream_name)) {
\t\t\t\tfound = true;
\t\t\t\tbreak;
\t\t\t}
\t\t}
\t\tif (found) {
\t\t\tmemset(session_map[n].stream_name, 0,
\t\t\t\tsizeof(session_map[n].stream_name));
\t\t\tmutex_unlock(&pcm->lock);
\t\t\tmutex_destroy(&session_map[n].loopback_priv->lock);
\t\t\tsession_map[n].loopback_priv = NULL;
\t\t\tkfree(pcm);
\t\t\tdev_dbg(component->dev, "%s: stream freed %s\\n",
\t\t\t\t__func__, rtd->dai_link->stream_name);
\t\t\tmutex_unlock(&loopback_session_lock);
\t\t\treturn 0;
\t\t}
\t\tmutex_unlock(&loopback_session_lock);
\t}
\tmsm_adsp_clean_mixer_ctl_pp_event_queue(substream->private_data);
\tmutex_unlock(&pcm->lock);""",
                """\tif (!component || !pcm) {
\t\tpr_err("%s: component or pcm is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&pcm->lock);

\tdev_dbg(component->dev, "%s: end pcm call:%d\\n",
\t\t__func__, substream->stream);
\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK)
\t\tpcm->playback_start = 0;
\telse if (substream->stream == SNDRV_PCM_STREAM_CAPTURE)
\t\tpcm->capture_start = 0;

\tif (pcm->instance > 0)
\t\tpcm->instance--;
\tif (!pcm->playback_start || !pcm->capture_start) {
\t\tdev_dbg(component->dev, "%s: end pcm call\\n", __func__);
\t\tstop_pcm(pcm);
\t}
\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK)
\t\tpcm->playback_substream = NULL;
\telse if (substream->stream == SNDRV_PCM_STREAM_CAPTURE)
\t\tpcm->capture_substream = NULL;

\tmsm_adsp_clean_mixer_ctl_pp_event_queue(substream->private_data);
\truntime->private_data = NULL;
\tif (!pcm->instance) {
\t\tmutex_lock(&loopback_session_lock);
\t\tfor (n = 0; n < LOOPBACK_SESSION_MAX; n++) {
\t\t\tif (!strcmp(rtd->dai_link->stream_name,
\t\t\t\t\tsession_map[n].stream_name)) {
\t\t\t\tfound = true;
\t\t\t\tbreak;
\t\t\t}
\t\t}
\t\tif (found) {
\t\t\tmemset(session_map[n].stream_name, 0,
\t\t\t\tsizeof(session_map[n].stream_name));
\t\t\tmutex_unlock(&pcm->lock);
\t\t\tmutex_destroy(&session_map[n].loopback_priv->lock);
\t\t\tsession_map[n].loopback_priv = NULL;
\t\t\tkfree(pcm);
\t\t\tdev_dbg(component->dev, "%s: stream freed %s\\n",
\t\t\t\t__func__, rtd->dai_link->stream_name);
\t\t\tmutex_unlock(&loopback_session_lock);
\t\t\treturn 0;
\t\t}
\t\tmutex_unlock(&loopback_session_lock);
\t}
\tmutex_unlock(&pcm->lock);""",
            ),
            (
                """\tmemset(&event, 0, sizeof(event));
\tif (!component) {
\t\tpr_err("%s: component is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&pcm->lock);""",
                """\tmemset(&event, 0, sizeof(event));
\tif (!component || !pcm) {
\t\tpr_err("%s: component or pcm is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tmutex_lock(&pcm->lock);""",
            ),
            (
                """\tif (pcm->playback_start && pcm->capture_start) {
\t\tstruct snd_soc_pcm_runtime *soc_pcm_rx =
\t\t\t\tpcm->playback_substream->private_data;
\t\tstruct snd_soc_pcm_runtime *soc_pcm_tx =
\t\t\tpcm->capture_substream->private_data;""",
                """\tif (pcm->playback_start && pcm->capture_start &&
\t    pcm->playback_substream && pcm->capture_substream) {
\t\tstruct snd_soc_pcm_runtime *soc_pcm_rx =
\t\t\t\tpcm->playback_substream->private_data;
\t\tstruct snd_soc_pcm_runtime *soc_pcm_tx =
\t\t\tpcm->capture_substream->private_data;""",
            ),
            (
                """\tif (!component) {
\t\tpr_err("%s: component is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tswitch (cmd) {
\tcase SNDRV_PCM_TRIGGER_START:
\tcase SNDRV_PCM_TRIGGER_RESUME:
\tcase SNDRV_PCM_TRIGGER_PAUSE_RELEASE:
\t\tdev_dbg(component->dev,
\t\t\t"%s: playback_start:%d,capture_start:%d\\n", __func__,
\t\t\tpcm->playback_start, pcm->capture_start);
\t\tif (pcm->playback_start && pcm->capture_start)
\t\t\tq6asm_run_nowait(pcm->audio_client, 0, 0, 0);
\t\tbreak;
\tcase SNDRV_PCM_TRIGGER_SUSPEND:
\tcase SNDRV_PCM_TRIGGER_PAUSE_PUSH:
\tcase SNDRV_PCM_TRIGGER_STOP:
\t\tdev_dbg(component->dev,
\t\t\t"%s:Pause/Stop - playback_start:%d,capture_start:%d\\n",
\t\t\t__func__, pcm->playback_start, pcm->capture_start);
\t\tif (pcm->playback_start && pcm->capture_start)
\t\t\tq6asm_cmd_nowait(pcm->audio_client, CMD_PAUSE);""",
                """\tif (!component || !pcm) {
\t\tpr_err("%s: component or pcm is NULL\\n", __func__);
\t\treturn -EINVAL;
\t}

\tswitch (cmd) {
\tcase SNDRV_PCM_TRIGGER_START:
\tcase SNDRV_PCM_TRIGGER_RESUME:
\tcase SNDRV_PCM_TRIGGER_PAUSE_RELEASE:
\t\tdev_dbg(component->dev,
\t\t\t"%s: playback_start:%d,capture_start:%d\\n", __func__,
\t\t\tpcm->playback_start, pcm->capture_start);
\t\tif (pcm->playback_start && pcm->capture_start && pcm->audio_client)
\t\t\tq6asm_run_nowait(pcm->audio_client, 0, 0, 0);
\t\tbreak;
\tcase SNDRV_PCM_TRIGGER_SUSPEND:
\tcase SNDRV_PCM_TRIGGER_PAUSE_PUSH:
\tcase SNDRV_PCM_TRIGGER_STOP:
\t\tdev_dbg(component->dev,
\t\t\t"%s:Pause/Stop - playback_start:%d,capture_start:%d\\n",
\t\t\t__func__, pcm->playback_start, pcm->capture_start);
\t\tif (pcm->playback_start && pcm->capture_start && pcm->audio_client)
\t\t\tq6asm_cmd_nowait(pcm->audio_client, CMD_PAUSE);""",
            ),
            (
                """\tstruct snd_pcm_volume *vol = kcontrol->private_data;
\tstruct snd_pcm_substream *substream = vol->pcm->streams[0].substream;
\tstruct msm_pcm_loopback *prtd;
\tint volume = ucontrol->value.integer.value[0];

\tpr_debug("%s: volume : 0x%x\\n", __func__, volume);""",
                """\tstruct snd_pcm_volume *vol = kcontrol->private_data;
\tstruct snd_pcm_substream *substream;
\tstruct msm_pcm_loopback *prtd;
\tint volume = ucontrol->value.integer.value[0];

\tif (!vol || !vol->pcm)
\t\treturn -ENODEV;
\tsubstream = vol->pcm->streams[0].substream;
\tpr_debug("%s: volume : 0x%x\\n", __func__, volume);""",
            ),
            (
                """\tif (!vol) {
\t\tpr_err("%s: vol is NULL\\n", __func__);
\t\treturn -ENODEV;
\t}
\tsubstream = vol->pcm->streams[SNDRV_PCM_STREAM_PLAYBACK].substream;""",
                """\tif (!vol || !vol->pcm) {
\t\tpr_err("%s: vol is NULL\\n", __func__);
\t\treturn -ENODEV;
\t}
\tsubstream = vol->pcm->streams[SNDRV_PCM_STREAM_PLAYBACK].substream;""",
            ),
            (
                """\tbool reset_override_out_ch_map = false;
\tbool reset_override_in_ch_map = false;

\tpcm = pdata->pcm_device[fe_id];""",
                """\tbool reset_override_out_ch_map = false;
\tbool reset_override_in_ch_map = false;

\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s: invalid pdata or fe_id %llu\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}

\tpcm = pdata->pcm_device[fe_id];""",
            ),
            (
                """\tif (pdata == NULL) {
\t\tpr_err("%s: platform data not populated\\n", __func__);
\t\treturn -EINVAL;
\t}

\tpdata->pcm_device[rtd->dai_link->id] = rtd->pcm;""",
                """\tif (pdata == NULL || rtd->dai_link->id < 0 ||
\t    rtd->dai_link->id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s: platform data not populated or invalid id %d\\n",
\t\t       __func__, rtd->dai_link->id);
\t\treturn -EINVAL;
\t}

\tpdata->pcm_device[rtd->dai_link->id] = rtd->pcm;""",
            ),
            (
                """static int msm_pcm_chmixer_ec_ref_cfg_ctl_get(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;

\tif (!pdata) {
\t\tpr_err("%s missing pdata\\n", __func__);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];""",
                """static int msm_pcm_chmixer_ec_ref_cfg_ctl_get(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;

\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s missing pdata or invalid fe_id %u\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];""",
            ),
            (
                """static int msm_pcm_chmixer_ec_ref_cfg_ctl_put(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;

\tif (!pdata) {
\t\tpr_err("%s missing pdata\\n", __func__);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];
\tif (!chmixer_ec_ref) {
\t\tpr_err("%s: invalid chmixer_ec_ref in pdata", __func__);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref->input_channel = ucontrol->value.integer.value[0];
\tchmixer_ec_ref->output_channel = ucontrol->value.integer.value[1];

\tif (chmixer_ec_ref->input_channel < 0 ||
\t\tchmixer_ec_ref->input_channel > PCM_FORMAT_MAX_NUM_CHANNEL_V8 ||
\t\tchmixer_ec_ref->output_channel < 0 ||
\t\tchmixer_ec_ref->output_channel > PCM_FORMAT_MAX_NUM_CHANNEL_V8) {
\t\tpr_err("%s: Invalid channels, in %d, out %d\\n",
\t\t\t\t__func__, chmixer_ec_ref->input_channel,
\t\t\t\tchmixer_ec_ref->output_channel);
\t\treturn -EINVAL;
\t}""",
                """static int msm_pcm_chmixer_ec_ref_cfg_ctl_put(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;

\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s missing pdata or invalid fe_id %u\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];
\tif (!chmixer_ec_ref) {
\t\tpr_err("%s: invalid chmixer_ec_ref in pdata", __func__);
\t\treturn -EINVAL;
\t}

\tif (ucontrol->value.integer.value[0] < 0 ||
\t    ucontrol->value.integer.value[0] > PCM_FORMAT_MAX_NUM_CHANNEL_V8 ||
\t    ucontrol->value.integer.value[1] < 0 ||
\t    ucontrol->value.integer.value[1] > PCM_FORMAT_MAX_NUM_CHANNEL_V8) {
\t\tpr_err("%s: Invalid channels, in %ld, out %ld\\n",
\t\t\t\t__func__, ucontrol->value.integer.value[0],
\t\t\t\tucontrol->value.integer.value[1]);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref->input_channel = ucontrol->value.integer.value[0];
\tchmixer_ec_ref->output_channel = ucontrol->value.integer.value[1];""",
            ),
            (
                """\tpdata = (struct msm_pcm_pdata *)
\t\tdev_get_drvdata(component->dev);

\tpdata->pcm_device[rtd->dai_link->id] = rtd->pcm;""",
                """\tpdata = (struct msm_pcm_pdata *)
\t\tdev_get_drvdata(component->dev);
\tif (!pdata || rtd->dai_link->id < 0 ||
\t    rtd->dai_link->id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s: invalid pdata or dai_link id %d\\n",
\t\t       __func__, rtd->dai_link->id);
\t\treturn -EINVAL;
\t}

\tpdata->pcm_device[rtd->dai_link->id] = rtd->pcm;""",
            ),
            (
                """static int msm_pcm_chmixer_ec_ref_weight_ctl_get(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tint channel = (kcontrol->private_value >> 16) & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata) {
\t\tpr_err("%s missing pdata\\n", __func__);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];""",
                """static int msm_pcm_chmixer_ec_ref_weight_ctl_get(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tint channel = (kcontrol->private_value >> 16) & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s missing pdata or invalid fe_id %u\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];""",
            ),
            (
                """static int msm_pcm_chmixer_ec_ref_weight_ctl_put(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tint channel = (kcontrol->private_value >> 16) & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata) {
\t\tpr_err("%s missing pdata\\n", __func__);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];""",
                """static int msm_pcm_chmixer_ec_ref_weight_ctl_put(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tint channel = (kcontrol->private_value >> 16) & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s missing pdata or invalid fe_id %u\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];""",
            ),
            (
                """static int msm_pcm_chmixer_ec_ref_input_map_ctl_get(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata) {
\t\tpr_err("%s missing pdata\\n", __func__);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];""",
                """static int msm_pcm_chmixer_ec_ref_input_map_ctl_get(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s missing pdata or invalid fe_id %u\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];""",
            ),
            (
                """static int msm_pcm_chmixer_ec_ref_input_map_ctl_put(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata) {
\t\tpr_err("%s missing pdata\\n", __func__);
\t\treturn -EINVAL;
\t}""",
                """static int msm_pcm_chmixer_ec_ref_input_map_ctl_put(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s missing pdata or invalid fe_id %u\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}""",
            ),
            (
                """\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata) {
\t\tpr_err("%s missing pdata\\n", __func__);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];
\tif (!chmixer_ec_ref) {
\t\tpr_err("%s: invalid chmixer_ec_ref in pdata", __func__);
\t\treturn -EINVAL;
\t}

\tfor (i = 0; i < PCM_FORMAT_MAX_NUM_CHANNEL_V8; i++)
\t\tucontrol->value.integer.value[i] =
\t\t\tchmixer_ec_ref->out_ch_map[i];""",
                """\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s missing pdata or invalid fe_id %u\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];
\tif (!chmixer_ec_ref) {
\t\tpr_err("%s: invalid chmixer_ec_ref in pdata", __func__);
\t\treturn -EINVAL;
\t}

\tfor (i = 0; i < PCM_FORMAT_MAX_NUM_CHANNEL_V8; i++)
\t\tucontrol->value.integer.value[i] =
\t\t\tchmixer_ec_ref->out_ch_map[i];""",
            ),
            (
                """static int msm_pcm_chmixer_ec_ref_output_map_ctl_put(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata) {
\t\tpr_err("%s missing pdata\\n", __func__);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];""",
                """static int msm_pcm_chmixer_ec_ref_output_map_ctl_put(
\t\tstruct snd_kcontrol *kcontrol,
\t\tstruct snd_ctl_elem_value *ucontrol)
{
\tu16 fe_id = kcontrol->private_value & 0xFF;
\tstruct snd_soc_component *component = snd_kcontrol_chip(kcontrol);
\tstruct msm_pcm_pdata *pdata = dev_get_drvdata(component->dev);
\tstruct msm_pcm_channel_mixer *chmixer_ec_ref = NULL;
\tint i = 0;

\tif (!pdata || fe_id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s missing pdata or invalid fe_id %u\\n", __func__, fe_id);
\t\treturn -EINVAL;
\t}

\tchmixer_ec_ref = pdata->chmixer_ec_ref[fe_id];""",
            ),
            (
                """\tif (!pdata) {
\t\tpr_err("%s: platform data not populated\\n", __func__);
\t\treturn -EINVAL;
\t}

\tif (pcm->streams[SNDRV_PCM_STREAM_PLAYBACK].substream &&
\t\t!pdata->chmixer_pspd[rtd->dai_link->id][SESSION_TYPE_RX]) {""",
                """\tif (!pdata || rtd->dai_link->id < 0 ||
\t    rtd->dai_link->id >= MSM_FRONTEND_DAI_MM_SIZE) {
\t\tpr_err("%s: platform data not populated or invalid id %d\\n",
\t\t       __func__, rtd->dai_link->id);
\t\treturn -EINVAL;
\t}

\tif (pcm->streams[SNDRV_PCM_STREAM_PLAYBACK].substream &&
\t\t!pdata->chmixer_pspd[rtd->dai_link->id][SESSION_TYPE_RX]) {""",
            ),
            (
                """\tstruct audio_client *audio_client = NULL;
\tstruct msm_pcm_routing_fdai_data fe_dai;
\tunsigned long fe_id = kcontrol->private_value;

\tif (fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received invalid fe_id %lu\\n", __func__, fe_id);
\t\t\tret = -EINVAL;
\t\t\tgoto done;
\t}

\tmsm_pcm_routing_get_fedai_info(fe_id, SESSION_TYPE_RX, &fe_dai);
\taudio_client = q6asm_get_audio_client(fe_dai.strm_id);""",
                """\tstruct audio_client *audio_client = NULL;
\tstruct msm_pcm_routing_fdai_data fe_dai = { 0 };
\tunsigned long fe_id = kcontrol->private_value;

\tif (fe_id >= MSM_FRONTEND_DAI_MAX) {
\t\tpr_err("%s Received invalid fe_id %lu\\n", __func__, fe_id);
\t\tret = -EINVAL;
\t\tgoto done;
\t}

\tmsm_pcm_routing_get_fedai_info(fe_id, SESSION_TYPE_RX, &fe_dai);
\taudio_client = q6asm_get_audio_client(fe_dai.strm_id);
\tif (!audio_client) {
\t\tpr_err("%s: audio_client is NULL for fe_id %lu\\n",
\t\t       __func__, fe_id);
\t\tret = -EINVAL;
\t\tgoto done;
\t}""",
            ),
            (
                """static int msm_pcm_probe(struct platform_device *pdev)
{
\tstruct msm_pcm_pdata *pdata;

\tdev_dbg(&pdev->dev, "%s: dev name %s\\n",
\t\t__func__, dev_name(&pdev->dev));

\tpdata = kzalloc(sizeof(struct msm_pcm_pdata), GFP_KERNEL);
\tif (!pdata)
\t\treturn -ENOMEM;

\tif (of_property_read_bool(pdev->dev.of_node,
\t\t\t\t"qcom,msm-pcm-loopback-low-latency"))
\t\tpdata->perf_mode = LOW_LATENCY_PCM_MODE;
\telse
\t\tpdata->perf_mode = LEGACY_PCM_MODE;

\tdev_set_drvdata(&pdev->dev, pdata);

\treturn snd_soc_register_component(&pdev->dev,
\t\t\t\t&msm_soc_component,
\t\t\t\tNULL, 0);
}

static int msm_pcm_remove(struct platform_device *pdev)
{
\tstruct msm_pcm_pdata *pdata;
\tint i = 0;

\tpdata = dev_get_drvdata(&pdev->dev);
\tif (pdata) {
\t\tfor (i = 0; i < MSM_FRONTEND_DAI_MM_SIZE; i++) {
\t\t\tkfree(pdata->chmixer_pspd[i][SESSION_TYPE_RX]);
\t\t\tkfree(pdata->chmixer_pspd[i][SESSION_TYPE_TX]);
\t\t\tkfree(pdata->chmixer_ec_ref[i]);
\t\t}
\t}
\tkfree(pdata);
\tsnd_soc_unregister_component(&pdev->dev);
\treturn 0;
}""",
                """static int msm_pcm_probe(struct platform_device *pdev)
{
\tstruct msm_pcm_pdata *pdata;
\tint rc;

\tdev_dbg(&pdev->dev, "%s: dev name %s\\n",
\t\t__func__, dev_name(&pdev->dev));

\tpdata = kzalloc(sizeof(struct msm_pcm_pdata), GFP_KERNEL);
\tif (!pdata)
\t\treturn -ENOMEM;

\tif (of_property_read_bool(pdev->dev.of_node,
\t\t\t\t"qcom,msm-pcm-loopback-low-latency"))
\t\tpdata->perf_mode = LOW_LATENCY_PCM_MODE;
\telse
\t\tpdata->perf_mode = LEGACY_PCM_MODE;

\tdev_set_drvdata(&pdev->dev, pdata);

\trc = snd_soc_register_component(&pdev->dev,
\t\t\t\t&msm_soc_component,
\t\t\t\tNULL, 0);
\tif (rc) {
\t\tdev_set_drvdata(&pdev->dev, NULL);
\t\tkfree(pdata);
\t}
\treturn rc;
}

static int msm_pcm_remove(struct platform_device *pdev)
{
\tstruct msm_pcm_pdata *pdata;
\tint i = 0;

\tsnd_soc_unregister_component(&pdev->dev);
\tpdata = dev_get_drvdata(&pdev->dev);
\tdev_set_drvdata(&pdev->dev, NULL);
\tif (pdata) {
\t\tfor (i = 0; i < MSM_FRONTEND_DAI_MM_SIZE; i++) {
\t\t\tkfree(pdata->chmixer_pspd[i][SESSION_TYPE_RX]);
\t\t\tkfree(pdata->chmixer_pspd[i][SESSION_TYPE_TX]);
\t\t\tkfree(pdata->chmixer_ec_ref[i]);
\t\t}
\t\tkfree(pdata);
\t}
\treturn 0;
}""",
            ),
        ],
    )
