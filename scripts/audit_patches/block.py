"""Per-folder kernel audit patches for block."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in block."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "block/badblocks.c",
        "/* COS17_BADBLOCKS_SCNPRINTF_FIX */",
        "badblocks.c use scnprintf in badblocks_show to prevent sysfs return > PAGE_SIZE",
        [
            (
                "\t\tlen += snprintf(page+len, PAGE_SIZE-len, \"%llu %u\\n\",\n"
                "\t\t\t\t(unsigned long long)s << bb->shift,\n"
                "\t\t\t\tlength << bb->shift);\n",
                "\t\t/* COS17_BADBLOCKS_SCNPRINTF_FIX */\n"
                "\t\tlen += scnprintf(page+len, PAGE_SIZE-len, \"%llu %u\\n\",\n"
                "\t\t\t\t(unsigned long long)s << bb->shift,\n"
                "\t\t\t\tlength << bb->shift);\n",
            ),
        ],
    )
