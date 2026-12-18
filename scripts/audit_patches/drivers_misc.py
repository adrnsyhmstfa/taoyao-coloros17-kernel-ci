"""Per-folder kernel audit patches for drivers/misc."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/misc."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/misc/qseecom.c",
        "/* COS17_QSEECOM_CLK_CNT_OVERFLOW_FIX */",
        "qseecom.c compare uint32_t clk_access_cnt against UINT_MAX instead of ULONG_MAX",
        [
            (
                "\tif (qclk->clk_access_cnt == ULONG_MAX) {\n"
                '\t\tpr_err("clk_access_cnt beyond limitation\\n");\n'
                "\t\tgoto err;\n"
                "\t}",
                "\tif (qclk->clk_access_cnt == UINT_MAX) { /* COS17_QSEECOM_CLK_CNT_OVERFLOW_FIX */\n"
                '\t\tpr_err("clk_access_cnt beyond limitation\\n");\n'
                "\t\tgoto err;\n"
                "\t}",
            ),
        ],
    )
