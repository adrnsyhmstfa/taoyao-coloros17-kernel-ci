"""Per-folder kernel audit patches for drivers/char."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/char."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/char/rdbg.c",
        "/* COS17_RDBG_SMEM_ERR_PTR_FIX */",
        "rdbg.c handle ERR_PTR return from qcom_smem_get via IS_ERR_OR_NULL",
        [
            (
                "#include <linux/cdev.h>\n"
                "#include <linux/device.h>\n"
                "#include <linux/fs.h>\n",
                "#include <linux/cdev.h>\n"
                "#include <linux/device.h>\n"
                "#include <linux/err.h>\n"
                "#include <linux/fs.h>\n",
            ),
            (
                "\tif (!rdbgdata->smem_addr) {\n"
                '\t\tdev_err(rdbgdata->device, "%s: Could not allocate smem memory\\n",\n'
                "\t\t\t__func__);\n"
                "\t\terr = -ENOMEM;\n"
                '\t\tpr_err("rdbg:Could not allocate smem memory\\n");\n'
                "\t\tgoto bail;\n"
                "\t}",
                "\tif (IS_ERR_OR_NULL(rdbgdata->smem_addr)) { /* COS17_RDBG_SMEM_ERR_PTR_FIX */\n"
                "\t\terr = IS_ERR(rdbgdata->smem_addr) ? (int)PTR_ERR(rdbgdata->smem_addr) : -ENOMEM;\n"
                "\t\trdbgdata->smem_addr = NULL;\n"
                '\t\tdev_err(rdbgdata->device, "%s: Could not allocate smem memory\\n",\n'
                "\t\t\t__func__);\n"
                '\t\tpr_err("rdbg:Could not allocate smem memory\\n");\n'
                "\t\tgoto bail;\n"
                "\t}",
            ),
        ],
    )
