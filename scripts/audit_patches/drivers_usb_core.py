"""Per-folder kernel audit patches for drivers/usb/core."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/usb/core."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/port.c",
        "/* COS17_USB_PORT_PEER_PM_PUT_FIX */",
        "port.c release peer pm_runtime refcount if usb_autopm_get_interface fails",
        [
            (
                "\tif (!port_dev->is_superspeed && peer)\n"
                "\t\tpm_runtime_get_sync(&peer->dev);\n\n"
                "\tretval = usb_autopm_get_interface(intf);\n"
                "\tif (retval < 0)\n"
                "\t\treturn retval;",
                "\tif (!port_dev->is_superspeed && peer)\n"
                "\t\tpm_runtime_get_sync(&peer->dev);\n\n"
                "\tretval = usb_autopm_get_interface(intf);\n"
                "\tif (retval < 0) { /* COS17_USB_PORT_PEER_PM_PUT_FIX */\n"
                "\t\tif (!port_dev->is_superspeed && peer)\n"
                "\t\t\tpm_runtime_put(&peer->dev);\n"
                "\t\treturn retval;\n"
                "\t}",
            ),
        ],
    )
