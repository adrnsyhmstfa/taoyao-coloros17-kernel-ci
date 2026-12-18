"""Per-folder kernel audit patches for drivers/rpmsg."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/rpmsg."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/rpmsg/rpmsg_core.c",
        "/* COS17_RPMSG_OVERRIDE_STRSCPY_FIX */",
        "rpmsg_core.c bound driver_override copy to RPMSG_NAME_SIZE with strscpy",
        [
            (
                "\tif (driver_override)\n"
                "\t\tstrcpy(rpdev->id.name, driver_override);\n",
                "\tif (driver_override)\n"
                "\t\tstrscpy(rpdev->id.name, driver_override, RPMSG_NAME_SIZE); /* COS17_RPMSG_OVERRIDE_STRSCPY_FIX */\n",
            ),
        ],
    )
