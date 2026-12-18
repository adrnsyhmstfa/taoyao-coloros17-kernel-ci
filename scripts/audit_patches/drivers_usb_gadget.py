"""Per-folder kernel audit patches for drivers/usb/gadget."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/usb/gadget."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_ncm.c",
        "/* COS17_F_NCM_DANGLING_SKB_FIX */",
        "f_ncm.c clear dangling skb_tx_data and skb_tx_ndp pointers on ncm_wrap_ntb error path",
        [
            (
                "\tif (ncm->skb_tx_data)\n"
                "\t\tdev_kfree_skb_any(ncm->skb_tx_data);\n"
                "\tif (ncm->skb_tx_ndp)\n"
                "\t\tdev_kfree_skb_any(ncm->skb_tx_ndp);\n",
                "\tif (ncm->skb_tx_data) { /* COS17_F_NCM_DANGLING_SKB_FIX */\n"
                "\t\tdev_kfree_skb_any(ncm->skb_tx_data);\n"
                "\t\tncm->skb_tx_data = NULL;\n"
                "\t}\n"
                "\tif (ncm->skb_tx_ndp) {\n"
                "\t\tdev_kfree_skb_any(ncm->skb_tx_ndp);\n"
                "\t\tncm->skb_tx_ndp = NULL;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/configfs.c",
        "/* COS17_USB_GADGET_CONFIGFS_ERR_LEAK_FIX */",
        "configfs.c clear android_device on create error and free function name on gadgets_make fail",
        [
            (
                "\t\tif (err) {\n"
                "\t\t\tdevice_destroy(gi->dev->class,\n"
                "\t\t\t\t       gi->dev->devt);\n"
                "\t\t\treturn err;\n"
                "\t\t}",
                "\t\tif (err) { /* COS17_USB_GADGET_CONFIGFS_ERR_LEAK_FIX */\n"
                "\t\t\tif (android_device == gi->dev)\n"
                "\t\t\t\tandroid_device = NULL;\n"
                "\t\t\tdevice_destroy(gi->dev->class,\n"
                "\t\t\t\t       gi->dev->devt);\n"
                "\t\t\treturn err;\n"
                "\t\t}",
            ),
            (
                "err:\n"
                "\tkfree(gi);\n"
                "\treturn ERR_PTR(-ENOMEM);",
                "err:\n"
                "\tkfree(gi->composite.gadget_driver.function);\n"
                "\tkfree(gi);\n"
                "\treturn ERR_PTR(-ENOMEM);",
            ),
        ],
    )
