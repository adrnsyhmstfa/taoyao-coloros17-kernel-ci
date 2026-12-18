"""Per-folder kernel audit patches for drivers/video."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/video."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/video/of_display_timing.c",
        "/* COS17_OF_DISPLAY_TIMING_PUT_FIX */",
        "of_display_timing.c release native_mode on entryfail and entry on timingfail",
        [
            (
                "\tstruct device_node *timings_np;\n"
                "\tstruct device_node *entry;\n"
                "\tstruct device_node *native_mode;\n",
                "\tstruct device_node *timings_np;\n"
                "\tstruct device_node *entry;\n"
                "\tstruct device_node *native_mode = NULL; /* COS17_OF_DISPLAY_TIMING_PUT_FIX */\n",
            ),
            (
                "timingfail:\n"
                "\tof_node_put(native_mode);\n"
                "\tdisplay_timings_release(disp);\n"
                "\tdisp = NULL;\n"
                "entryfail:\n"
                "\tkfree(disp);\n"
                "dispfail:\n"
                "\tof_node_put(timings_np);\n"
                "\treturn NULL;\n",
                "timingfail:\n"
                "\tof_node_put(entry);\n"
                "\tdisplay_timings_release(disp);\n"
                "\tdisp = NULL;\n"
                "entryfail:\n"
                "\tof_node_put(native_mode);\n"
                "\tkfree(disp);\n"
                "dispfail:\n"
                "\tof_node_put(timings_np);\n"
                "\treturn NULL;\n",
            ),
        ],
    )
