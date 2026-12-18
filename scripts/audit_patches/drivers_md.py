"""Per-folder kernel audit patches for drivers/md."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/md."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/md/dm-bow.c",
        "/* COS17_DM_BOW_OOM_RC_FIX */",
        "dm-bow.c return -ENOMEM on log_sector OOM in dm_bow_ctr",
        [
            (
                "\tbc->log_sector = kzalloc(bc->block_size, GFP_KERNEL);\n"
                "\tif (!bc->log_sector) {\n"
                "\t\tti->error = \"Cannot allocate log sector\";\n"
                "\t\tgoto bad;\n"
                "\t}\n",
                "\tbc->log_sector = kzalloc(bc->block_size, GFP_KERNEL);\n"
                "\tif (!bc->log_sector) {\n"
                "\t\tti->error = \"Cannot allocate log sector\";\n"
                "\t\tret = -ENOMEM; /* COS17_DM_BOW_OOM_RC_FIX */\n"
                "\t\tgoto bad;\n"
                "\t}\n",
            ),
        ],
    )
