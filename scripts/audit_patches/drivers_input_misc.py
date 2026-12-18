"""Per-folder kernel audit patches for drivers/input/misc."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/input/misc."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/misc/aw8622x_haptic/aw8624.c",
        "/* COS17_AW8624_RAM_DATA_TAUTOLOGY_FIX */",
        "aw8624.c replace tautological array==NULL compare with sizeof guard",
        [
            (
                '\tpr_info("%s enter.\\n",__func__);\n'
                "\tif(aw8624_ram_data == NULL){\n"
                '\t\tpr_err("%s: failed to read %s\\n", __func__, aw8624_ram_name);\n'
                "\t\treturn -1;\n"
                "\t}",
                '\tpr_info("%s enter.\\n",__func__);\n'
                "\tif (sizeof(aw8624_ram_data) < 4) { /* COS17_AW8624_RAM_DATA_TAUTOLOGY_FIX */\n"
                '\t\tpr_err("%s: failed to read %s\\n", __func__, aw8624_ram_name);\n'
                "\t\treturn -1;\n"
                "\t}",
            ),
        ],
    )
