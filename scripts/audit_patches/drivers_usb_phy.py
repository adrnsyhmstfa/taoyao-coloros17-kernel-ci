"""Per-folder kernel audit patches for drivers/usb/phy."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/usb/phy."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/phy/phy-qcom-emu.c",
        "/* COS17_PHY_QCOM_EMU_IOREMAP_NULL_FIX */",
        "phy-qcom-emu.c check !qphy->qscratch_base instead of IS_ERR after devm_ioremap_nocache",
        [
            (
                "\t\tqphy->qscratch_base = devm_ioremap_nocache(dev, res->start,\n"
                "\t\t\t\t\t\tresource_size(res));\n"
                "\t\tif (IS_ERR(qphy->qscratch_base)) {\n"
                '\t\t\tdev_dbg(dev, "error mapping qscratch\\n");\n'
                "\t\t\tqphy->qscratch_base = NULL;\n"
                "\t\t}",
                "\t\tqphy->qscratch_base = devm_ioremap_nocache(dev, res->start,\n"
                "\t\t\t\t\t\tresource_size(res));\n"
                "\t\tif (!qphy->qscratch_base) /* COS17_PHY_QCOM_EMU_IOREMAP_NULL_FIX */\n"
                '\t\t\tdev_dbg(dev, "error mapping qscratch\\n");',
            ),
        ],
    )
