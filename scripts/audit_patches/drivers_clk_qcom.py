"""Per-folder kernel audit patches for drivers/clk/qcom."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/clk/qcom."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/clk/qcom/clk-opp.c",
        "/* COS17_CLK_OPP_DT_REFCOUNT_FIX */",
        "clk-opp.c release dev_node DT refcount in derive_device_list",
        [
            (
                "\t\tpdev = of_find_device_by_node(dev_node);\n"
                "\t\tif (!pdev) {\n",
                "\t\tpdev = of_find_device_by_node(dev_node);\n"
                "\t\tof_node_put(dev_node); /* COS17_CLK_OPP_DT_REFCOUNT_FIX */\n"
                "\t\tif (!pdev) {\n",
            ),
        ],
    )
