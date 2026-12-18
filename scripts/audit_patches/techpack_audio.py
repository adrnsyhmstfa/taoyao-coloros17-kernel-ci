"""Per-folder kernel audit patches for techpack/audio."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in techpack/audio."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/msm-cdc-supply.c",
        "/* COS17_CDC_SUPPLY_OF_NODE_PUT_FIX */",
        "msm-cdc-supply.c release temporary regulator_node refcount on exit",
        [
            (
                "\t\t cdc_vreg->optimum_uA, cdc_vreg->ondemand,\n"
                "\t\t cdc_vreg->lpm_supported);\n\n"
                "done:\n"
                "\treturn rc;",
                "\t\t cdc_vreg->optimum_uA, cdc_vreg->ondemand,\n"
                "\t\t cdc_vreg->lpm_supported);\n\n"
                "done: /* COS17_CDC_SUPPLY_OF_NODE_PUT_FIX */\n"
                "\tof_node_put(regulator_node);\n"
                "\treturn rc;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/lahaina.c",
        "/* COS17_LAHAINA_DEV_NUM_TYPE_FIX */",
        "lahaina.c use int for get_wsa_dev_num return before < 0 error check",
        [
            (
                "\tint i = 0, j = 0;\n"
                "\tint val = 0;\n"
                "\tu8 dev_num = 0;\n"
                "\tint ch_configured = 0;\n"
                "\tchar wsa_cdc_name[DEV_NAME_STR_LEN];",
                "\tint i = 0, j = 0;\n"
                "\tint val = 0;\n"
                "\tint dev_num = 0; /* COS17_LAHAINA_DEV_NUM_TYPE_FIX */\n"
                "\tint ch_configured = 0;\n"
                "\tchar wsa_cdc_name[DEV_NAME_STR_LEN];",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/q6lsm.c",
        "/* COS17_Q6LSM_DEREF_ORDER_FIX */",
        "q6lsm.c avoid computing &client->out_hw_params before NULL check",
        [
            (
                "\tstruct lsm_hw_params *out_params = &client->out_hw_params;\n\n"
                "\tif (!client) {\n"
                '\t\tpr_err("%s: invalid client\\n", __func__);\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tstruct lsm_hw_params *out_params = NULL; /* COS17_Q6LSM_DEREF_ORDER_FIX */\n\n"
                "\tif (!client) {\n"
                '\t\tpr_err("%s: invalid client\\n", __func__);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tout_params = &client->out_hw_params;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_wmapro.c",
        "/* COS17_WMAPRO_ASFPKTLEN_FIX */",
        "audio_wmapro.c fix logical-OR tautological asfpacketlength bounds check",
        [
            (
                "\t\tif ((wmapro_config->asfpacketlength <= 13376) ||\n"
                "\t\t(wmapro_config->asfpacketlength > 0)) {",
                "\t\tif ((wmapro_config->asfpacketlength <= 13376) && /* COS17_WMAPRO_ASFPKTLEN_FIX */\n"
                "\t\t    (wmapro_config->asfpacketlength > 0)) {",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/q6afe.c",
        "/* COS17_Q6AFE_CLK_SRC_NAME_FIX */",
        "q6afe.c check char array emptiness instead of array == NULL",
        [
            (
                "\tif (clkinfo_per_port[idx].clk_src_name == NULL)\n"
                "\t\treturn -EINVAL;",
                "\tif (clkinfo_per_port[idx].clk_src_name[0] == '\\0') /* COS17_Q6AFE_CLK_SRC_NAME_FIX */\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (clk_src_name != NULL) {\n"
                "\t\tif (cfg->clk_freq_in_hz % AFE_SAMPLING_RATE_8KHZ) {\n"
                "\t\t\tif (clk_src_name[CLK_SRC_FRACT] != NULL)\n"
                "\t\t\t\tret = afe_set_source_clk(port_id,\n"
                "\t\t\t\t\t\tclk_src_name[CLK_SRC_FRACT]);\n"
                "\t\t} else if (clk_src_name[CLK_SRC_INTEGRAL] != NULL) {\n"
                "\t\t\tret = afe_set_source_clk(port_id,\n"
                "\t\t\t\t\tclk_src_name[CLK_SRC_INTEGRAL]);\n"
                "\t\t}\n"
                "\t\tif (ret < 0)\n"
                '\t\t\tpr_err("%s: afe_set_source_clk fail %d\\n",\n'
                "\t\t\t\t__func__, ret);\n"
                "\t}",
                "\tif (cfg->clk_freq_in_hz % AFE_SAMPLING_RATE_8KHZ) { /* COS17_Q6AFE_CLK_SRC_NAME_FIX */\n"
                "\t\tif (clk_src_name[CLK_SRC_FRACT][0] != '\\0')\n"
                "\t\t\tret = afe_set_source_clk(port_id,\n"
                "\t\t\t\t\tclk_src_name[CLK_SRC_FRACT]);\n"
                "\t} else if (clk_src_name[CLK_SRC_INTEGRAL][0] != '\\0') {\n"
                "\t\tret = afe_set_source_clk(port_id,\n"
                "\t\t\t\tclk_src_name[CLK_SRC_INTEGRAL]);\n"
                "\t}\n"
                "\tif (ret < 0)\n"
                '\t\tpr_err("%s: afe_set_source_clk fail %d\\n",\n'
                "\t\t\t__func__, ret);",
            ),
        ],
    )
