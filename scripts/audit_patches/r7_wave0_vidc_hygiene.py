"""Round 7 Wave 0 follow-up hygiene fixes: Qualcomm VIDC (2 benign dmesg noise fixes from R6 live audit)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 7 Wave 0 VIDC log-hygiene fixes."""
    # =========================================================================
    # 1. techpack/video/msm/vidc/msm_vidc_common.c: VP9_LEVEL is decoder-only
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_common.c",
        "/* COS17_R7_VIDC_VP9_DECODER_ONLY_FIX */",
        "msm_vidc_common.c only update V4L2_CID_MPEG_VIDC_VIDEO_VP9_LEVEL on decoder sessions",
        [
            (
                "\tmsm_vidc_comm_update_ctrl(inst,\n"
                "\t\t\tV4L2_CID_MPEG_VIDC_VIDEO_VP9_LEVEL,\n"
                "\t\t\t&inst->capability.cap[CAP_VP9_LEVEL]);\n",
                "\tif (inst->session_type == MSM_VIDC_DECODER) /* COS17_R7_VIDC_VP9_DECODER_ONLY_FIX */\n"
                "\t\tmsm_vidc_comm_update_ctrl(inst,\n"
                "\t\t\t\tV4L2_CID_MPEG_VIDC_VIDEO_VP9_LEVEL,\n"
                "\t\t\t\t&inst->capability.cap[CAP_VP9_LEVEL]);\n",
            ),
        ],
    )

    # =========================================================================
    # 2. techpack/video/msm/vidc/msm_vidc_debug.c: fast-return when !CONFIG_DEBUG_FS
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_debug.c",
        "/* COS17_R7_VIDC_DEBUGFS_GUARD_FIX */",
        "msm_vidc_debug.c skip debugfs allocation and false err logs when CONFIG_DEBUG_FS is disabled",
        [
            (
                "\tmsm_vidc_vpp_delay = 0;\n"
                "\n"
                "\tdir = debugfs_create_dir(\"msm_vidc\", NULL);\n",
                "\tmsm_vidc_vpp_delay = 0; /* COS17_R7_VIDC_DEBUGFS_GUARD_FIX */\n"
                "\n"
                "\tif (!IS_ENABLED(CONFIG_DEBUG_FS))\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tdir = debugfs_create_dir(\"msm_vidc\", NULL);\n",
            ),
            (
                "\tif (!core) {\n"
                "\t\td_vpr_e(\"%s: invalid params\\n\", __func__);\n"
                "\t\tgoto failed_create_dir;\n"
                "\t}\n"
                "\n"
                "\tsnprintf(debugfs_name, MAX_DEBUGFS_NAME, \"core%d\", core->id);\n",
                "\tif (!IS_ENABLED(CONFIG_DEBUG_FS))\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tif (!core) {\n"
                "\t\td_vpr_e(\"%s: invalid params\\n\", __func__);\n"
                "\t\tgoto failed_create_dir;\n"
                "\t}\n"
                "\n"
                "\tsnprintf(debugfs_name, MAX_DEBUGFS_NAME, \"core%d\", core->id);\n",
            ),
            (
                "\tif (!inst) {\n"
                "\t\td_vpr_e(\"%s: invalid params\\n\", __func__);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tsnprintf(debugfs_name, MAX_DEBUGFS_NAME, \"inst_%d\", inst->sid);\n",
                "\tif (!IS_ENABLED(CONFIG_DEBUG_FS))\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tif (!inst) {\n"
                "\t\td_vpr_e(\"%s: invalid params\\n\", __func__);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tsnprintf(debugfs_name, MAX_DEBUGFS_NAME, \"inst_%d\", inst->sid);\n",
            ),
        ],
    )

    # =========================================================================
    # 3. techpack/video/msm/vidc/msm_v4l2_vidc.c: silence driver-init debugfs err when !CONFIG_DEBUG_FS
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_v4l2_vidc.c",
        "/* COS17_R7_V4L2_VIDC_DEBUGFS_GUARD_FIX */",
        "msm_v4l2_vidc.c avoid false debugfs error log when CONFIG_DEBUG_FS is disabled",
        [
            (
                "\tvidc_driver->debugfs_root = msm_vidc_debugfs_init_drv();\n"
                "\tif (!vidc_driver->debugfs_root)\n"
                "\t\td_vpr_e(\"Failed to create debugfs for msm_vidc\\n\");\n",
                "\tvidc_driver->debugfs_root = msm_vidc_debugfs_init_drv(); /* COS17_R7_V4L2_VIDC_DEBUGFS_GUARD_FIX */\n"
                "\tif (IS_ENABLED(CONFIG_DEBUG_FS) && !vidc_driver->debugfs_root)\n"
                "\t\td_vpr_e(\"Failed to create debugfs for msm_vidc\\n\");\n",
            ),
        ],
    )
