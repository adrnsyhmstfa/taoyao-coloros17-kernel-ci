"""Per-folder kernel audit patches for drivers/block."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/block."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/block/loop.c",
        "/* COS17_LOOP_GET_STATUS_UNLOCK_FIX */",
        "loop.c unlock loop_ctl_mutex on -EOVERFLOW exit in loop_get_status",
        [
            (
                "\t/* loff_t vars have been assigned __u64 */\n"
                "\tif (lo->lo_offset < 0 || lo->lo_sizelimit < 0)\n"
                "\t\treturn -EOVERFLOW;\n",
                "\t/* loff_t vars have been assigned __u64 */\n"
                "\tif (lo->lo_offset < 0 || lo->lo_sizelimit < 0) { /* COS17_LOOP_GET_STATUS_UNLOCK_FIX */\n"
                "\t\tmutex_unlock(&loop_ctl_mutex);\n"
                "\t\treturn -EOVERFLOW;\n"
                "\t}\n",
            ),
        ],
    )
