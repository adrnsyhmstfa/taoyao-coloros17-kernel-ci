"""Per-folder kernel audit patches for fs."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in fs."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/exfat/super.c",
        "/* COS17_EXFAT_ALLOW_UTIME_CAST_FIX */",
        "exfat/super.c fix tautological unsigned short allow_utime == -1 check in parse_options",
        [
            (
                "out:\n"
                "\tif (opts->allow_utime == -1)\n"
                "\t\topts->allow_utime = ~opts->fs_dmask & (0022);\n",
                "out:\n"
                "\t/* COS17_EXFAT_ALLOW_UTIME_CAST_FIX */\n"
                "\tif (opts->allow_utime == (unsigned short)-1)\n"
                "\t\topts->allow_utime = ~opts->fs_dmask & (0022);\n",
            ),
        ],
    )
