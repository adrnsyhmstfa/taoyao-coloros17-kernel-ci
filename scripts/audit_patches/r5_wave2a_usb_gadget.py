"""Round 5 Wave 2A: Deep semantic audit fixes for drivers/usb/gadget/ (36/36 compiled .o audited)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 5 Wave 2A USB Gadget fixes (28 files modified, 8 .o clean)."""
    # =========================================================================
    # 1. drivers/usb/gadget/udc/core.c — disconnect NULL, function_show UAF, add/del teardown
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/udc/core.c",
        "/* COS17_R5_UDC_CORE_FIX */",
        "udc/core.c guard NULL udc/driver in disconnect, lock function_show, flush gadget->work & clear gadget->udc",
        [
            (
                "\tret = gadget->ops->pullup(gadget, 0);\n"
                "\tif (!ret) {\n"
                "\t\tgadget->connected = 0;\n"
                "\t\tgadget->udc->driver->disconnect(gadget);\n"
                "\t}\n",
                "\tret = gadget->ops->pullup(gadget, 0);\n"
                "\tif (!ret) { /* COS17_R5_UDC_CORE_FIX */\n"
                "\t\tgadget->connected = 0;\n"
                "\t\tif (gadget->udc && gadget->udc->driver &&\n"
                "\t\t    gadget->udc->driver->disconnect)\n"
                "\t\t\tgadget->udc->driver->disconnect(gadget);\n"
                "\t}\n",
            ),
            (
                "int usb_add_gadget_udc_release(struct device *parent, struct usb_gadget *gadget,\n"
                "\t\tvoid (*release)(struct device *dev))\n"
                "{\n"
                "\tstruct usb_udc\t\t*udc;\n"
                "\tint\t\t\tret = -ENOMEM;\n",
                "int usb_add_gadget_udc_release(struct device *parent, struct usb_gadget *gadget,\n"
                "\t\tvoid (*release)(struct device *dev))\n"
                "{\n"
                "\tstruct usb_udc\t\t*udc;\n"
                "\tunsigned long\t\tflags;\n"
                "\tint\t\t\tret = -ENOMEM;\n",
            ),
            (
                " err_unlist_udc:\n"
                "\tlist_del(&udc->list);\n"
                "\tmutex_unlock(&udc_lock);\n"
                "\n"
                "\tdevice_del(&gadget->dev);\n",
                " err_unlist_udc:\n"
                "\tlist_del(&udc->list);\n"
                "\tmutex_unlock(&udc_lock);\n"
                "\n"
                "\tspin_lock_irqsave(&gadget->state_lock, flags);\n"
                "\tgadget->teardown = true;\n"
                "\tspin_unlock_irqrestore(&gadget->state_lock, flags);\n"
                "\tflush_work(&gadget->work);\n"
                "\tgadget->udc = NULL;\n"
                "\n"
                "\tdevice_del(&gadget->dev);\n",
            ),
            (
                "\tspin_lock_irqsave(&gadget->state_lock, flags);\n"
                "\tgadget->teardown = true;\n"
                "\tspin_unlock_irqrestore(&gadget->state_lock, flags);\n"
                "\tflush_work(&gadget->work);\n"
                "\tdevice_unregister(&udc->dev);\n",
                "\tspin_lock_irqsave(&gadget->state_lock, flags);\n"
                "\tgadget->teardown = true;\n"
                "\tspin_unlock_irqrestore(&gadget->state_lock, flags);\n"
                "\tflush_work(&gadget->work);\n"
                "\tgadget->udc = NULL;\n"
                "\tdevice_unregister(&udc->dev);\n",
            ),
            (
                "static ssize_t function_show(struct device *dev, struct device_attribute *attr,\n"
                "\t\t\t     char *buf)\n"
                "{\n"
                "\tstruct usb_udc\t\t*udc = container_of(dev, struct usb_udc, dev);\n"
                "\tstruct usb_gadget_driver *drv = udc->driver;\n"
                "\n"
                "\tif (!drv || !drv->function)\n"
                "\t\treturn 0;\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", drv->function);\n"
                "}\n",
                "static ssize_t function_show(struct device *dev, struct device_attribute *attr,\n"
                "\t\t\t     char *buf)\n"
                "{\n"
                "\tstruct usb_udc\t\t*udc = container_of(dev, struct usb_udc, dev);\n"
                "\tstruct usb_gadget_driver *drv;\n"
                "\tssize_t\t\t\tret = 0;\n"
                "\n"
                "\tmutex_lock(&udc_lock);\n"
                "\tdrv = udc->driver;\n"
                "\tif (drv && drv->function)\n"
                "\t\tret = scnprintf(buf, PAGE_SIZE, \"%s\\n\", drv->function);\n"
                "\tmutex_unlock(&udc_lock);\n"
                "\treturn ret;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/usb/gadget/composite.c — unbind NULLs, OTG list/NULL, add_function unwind, ext_prop
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/composite.c",
        "/* COS17_R5_COMPOSITE_FIX */",
        "composite.c fix usb_add_function unwind, fill_ext_prop NULL/underflow, OTG list/NULL, and unbind NULLs",
        [
            (
                "\tif (function->bind_deactivated) {\n"
                "\t\tvalue = usb_function_deactivate(function);\n"
                "\t\tif (value)\n"
                "\t\t\tgoto done;\n"
                "\t}\n"
                "\n"
                "\t/* REVISIT *require* function->bind? */\n"
                "\tif (function->bind) {\n"
                "\t\tvalue = function->bind(config, function);\n"
                "\t\tif (value < 0) {\n"
                "\t\t\tlist_del(&function->list);\n"
                "\t\t\tfunction->config = NULL;\n"
                "\t\t}\n"
                "\t} else\n"
                "\t\tvalue = 0;\n",
                "\tif (function->bind_deactivated) { /* COS17_R5_COMPOSITE_FIX */\n"
                "\t\tvalue = usb_function_deactivate(function);\n"
                "\t\tif (value) {\n"
                "\t\t\tlist_del(&function->list);\n"
                "\t\t\tfunction->config = NULL;\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/* REVISIT *require* function->bind? */\n"
                "\tif (function->bind) {\n"
                "\t\tvalue = function->bind(config, function);\n"
                "\t\tif (value < 0) {\n"
                "\t\t\tif (function->bind_deactivated)\n"
                "\t\t\t\tusb_function_activate(function);\n"
                "\t\t\tlist_del(&function->list);\n"
                "\t\t\tfunction->config = NULL;\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t} else\n"
                "\t\tvalue = 0;\n",
            ),
            (
                "\t\tif (d)\n"
                "\t\t\tlist_for_each_entry(ext_prop, &d->ext_prop, entry) {\n"
                "\t\t\t\tn = ext_prop->data_len +\n",
                "\t\tif (d)\n"
                "\t\t\tlist_for_each_entry(ext_prop, &d->ext_prop, entry) {\n"
                "\t\t\t\tif (!ext_prop->data)\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\tif ((ext_prop->type == USB_EXT_PROP_UNICODE ||\n"
                "\t\t\t\t     ext_prop->type == USB_EXT_PROP_UNICODE_ENV ||\n"
                "\t\t\t\t     ext_prop->type == USB_EXT_PROP_UNICODE_LINK) &&\n"
                "\t\t\t\t    ext_prop->data_len < 2)\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\tn = ext_prop->data_len +\n",
            ),
            (
                "\t\t\t\tif (cdev->config)\n"
                "\t\t\t\t\tconfig = cdev->config;\n"
                "\t\t\t\telse\n"
                "\t\t\t\t\tconfig = list_first_entry(\n"
                "\t\t\t\t\t\t\t&cdev->configs,\n"
                "\t\t\t\t\t\tstruct usb_configuration, list);\n"
                "\t\t\t\tif (!config)\n"
                "\t\t\t\t\tgoto done;\n",
                "\t\t\t\tif (cdev->config)\n"
                "\t\t\t\t\tconfig = cdev->config;\n"
                "\t\t\t\telse\n"
                "\t\t\t\t\tconfig = list_first_entry_or_null(\n"
                "\t\t\t\t\t\t\t&cdev->configs,\n"
                "\t\t\t\t\t\tstruct usb_configuration, list);\n"
                "\t\t\t\tif (!config || !config->descriptors ||\n"
                "\t\t\t\t    !config->descriptors[0])\n"
                "\t\t\t\t\tgoto done;\n",
            ),
            (
                "static void __composite_unbind(struct usb_gadget *gadget, bool unbind_driver)\n"
                "{\n"
                "\tstruct usb_composite_dev\t*cdev = get_gadget_data(gadget);\n"
                "\tstruct usb_gadget_strings\t*gstr = cdev->driver->strings[0];\n"
                "\tstruct usb_string\t\t*dev_str = gstr->strings;\n"
                "\n"
                "\t/* composite_disconnect() must already have been called\n"
                "\t * by the underlying peripheral controller driver!\n"
                "\t * so there's no i/o concurrency that could affect the\n"
                "\t * state protected by cdev->lock.\n"
                "\t */\n"
                "\tWARN_ON(cdev->config);\n"
                "\n"
                "\twhile (!list_empty(&cdev->configs)) {\n"
                "\t\tstruct usb_configuration\t*c;\n"
                "\t\tc = list_first_entry(&cdev->configs,\n"
                "\t\t\t\tstruct usb_configuration, list);\n"
                "\t\tremove_config(cdev, c);\n"
                "\t}\n"
                "\tif (cdev->driver->unbind && unbind_driver)\n"
                "\t\tcdev->driver->unbind(cdev);\n"
                "\n"
                "\tcomposite_dev_cleanup(cdev);\n"
                "\n"
                "\tif (dev_str[USB_GADGET_MANUFACTURER_IDX].s == cdev->def_manufacturer)\n"
                "\t\tdev_str[USB_GADGET_MANUFACTURER_IDX].s = \"\";\n",
                "static void __composite_unbind(struct usb_gadget *gadget, bool unbind_driver)\n"
                "{\n"
                "\tstruct usb_composite_dev\t*cdev = get_gadget_data(gadget);\n"
                "\tstruct usb_gadget_strings\t*gstr = NULL;\n"
                "\tstruct usb_string\t\t*dev_str = NULL;\n"
                "\n"
                "\tif (cdev->driver && cdev->driver->strings && cdev->driver->strings[0]) {\n"
                "\t\tgstr = cdev->driver->strings[0];\n"
                "\t\tdev_str = gstr->strings;\n"
                "\t}\n"
                "\n"
                "\t/* composite_disconnect() must already have been called\n"
                "\t * by the underlying peripheral controller driver!\n"
                "\t * so there's no i/o concurrency that could affect the\n"
                "\t * state protected by cdev->lock.\n"
                "\t */\n"
                "\tWARN_ON(cdev->config);\n"
                "\n"
                "\twhile (!list_empty(&cdev->configs)) {\n"
                "\t\tstruct usb_configuration\t*c;\n"
                "\t\tc = list_first_entry(&cdev->configs,\n"
                "\t\t\t\tstruct usb_configuration, list);\n"
                "\t\tremove_config(cdev, c);\n"
                "\t}\n"
                "\tif (cdev->driver && cdev->driver->unbind && unbind_driver)\n"
                "\t\tcdev->driver->unbind(cdev);\n"
                "\n"
                "\tcomposite_dev_cleanup(cdev);\n"
                "\n"
                "\tif (dev_str &&\n"
                "\t    dev_str[USB_GADGET_MANUFACTURER_IDX].s == cdev->def_manufacturer)\n"
                "\t\tdev_str[USB_GADGET_MANUFACTURER_IDX].s = \"\";\n",
            ),
            (
                "\tif (cdev->use_os_string) {\n"
                "\t\tstatus = composite_os_desc_req_prepare(cdev, gadget->ep0);\n"
                "\t\tif (status)\n"
                "\t\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tupdate_unchanged_dev_desc(&cdev->desc, composite->dev);\n"
                "\n"
                "\t/* has userspace failed to provide a serial number? */\n"
                "\tif (composite->needs_serial && !cdev->desc.iSerialNumber)\n"
                "\t\tWARNING(cdev, \"userspace failed to provide iSerialNumber\\n\");\n"
                "\n"
                "\tINFO(cdev, \"%s ready\\n\", composite->name);\n"
                "\treturn 0;\n"
                "\n"
                "fail:\n"
                "\t__composite_unbind(gadget, false);\n"
                "\treturn status;\n"
                "}\n",
                "\tif (cdev->use_os_string) {\n"
                "\t\tstatus = composite_os_desc_req_prepare(cdev, gadget->ep0);\n"
                "\t\tif (status)\n"
                "\t\t\tgoto fail_unbind;\n"
                "\t}\n"
                "\n"
                "\tupdate_unchanged_dev_desc(&cdev->desc, composite->dev);\n"
                "\n"
                "\t/* has userspace failed to provide a serial number? */\n"
                "\tif (composite->needs_serial && !cdev->desc.iSerialNumber)\n"
                "\t\tWARNING(cdev, \"userspace failed to provide iSerialNumber\\n\");\n"
                "\n"
                "\tINFO(cdev, \"%s ready\\n\", composite->name);\n"
                "\treturn 0;\n"
                "\n"
                "fail_unbind:\n"
                "\t__composite_unbind(gadget, true);\n"
                "\treturn status;\n"
                "\n"
                "fail:\n"
                "\t__composite_unbind(gadget, false);\n"
                "\treturn status;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/usb/gadget/configfs.c — preserves COS17_USB_GADGET_CONFIGFS_ERR_LEAK_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/configfs.c",
        "/* COS17_R5_GADGET_CONFIGFS_FIX */",
        "gadget/configfs.c fix gadgets_drop UAF, qw_sign OOB, ext_prop OOB/UAF/leak, android_setup race, and init unwind",
        [
            (
                "\tgi->unbinding = true;\n"
                "\tret = usb_gadget_unregister_driver(&gi->composite.gadget_driver);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tgi->unbinding = false;\n",
                "\tgi->unbinding = true; /* COS17_R5_GADGET_CONFIGFS_FIX */\n"
                "\tret = usb_gadget_unregister_driver(&gi->composite.gadget_driver);\n"
                "\tgi->unbinding = false;\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n",
            ),
            (
                "static ssize_t os_desc_qw_sign_show(struct config_item *item, char *page)\n"
                "{\n"
                "\tstruct gadget_info *gi = os_desc_item_to_gadget_info(item);\n"
                "\tint res;\n"
                "\n"
                "\tres = utf16s_to_utf8s((wchar_t *) gi->qw_sign, OS_STRING_QW_SIGN_LEN,\n"
                "\t\t\t      UTF16_LITTLE_ENDIAN, page, PAGE_SIZE - 1);\n"
                "\tpage[res++] = '\\n';\n"
                "\n"
                "\treturn res;\n"
                "}\n"
                "\n"
                "static ssize_t os_desc_qw_sign_store(struct config_item *item, const char *page,\n"
                "\t\t\t\t     size_t len)\n"
                "{\n"
                "\tstruct gadget_info *gi = os_desc_item_to_gadget_info(item);\n"
                "\tint res, l;\n"
                "\n"
                "\tif (!len)\n"
                "\t\treturn len;\n"
                "\tl = min((int)len, OS_STRING_QW_SIGN_LEN >> 1);\n"
                "\tif (page[l - 1] == '\\n')\n"
                "\t\t--l;\n"
                "\n"
                "\tmutex_lock(&gi->lock);\n"
                "\tres = utf8s_to_utf16s(page, l,\n"
                "\t\t\t      UTF16_LITTLE_ENDIAN, (wchar_t *) gi->qw_sign,\n"
                "\t\t\t      OS_STRING_QW_SIGN_LEN);\n"
                "\tif (res > 0)\n"
                "\t\tres = len;\n"
                "\tmutex_unlock(&gi->lock);\n"
                "\n"
                "\treturn res;\n"
                "}\n",
                "static ssize_t os_desc_qw_sign_show(struct config_item *item, char *page)\n"
                "{\n"
                "\tstruct gadget_info *gi = os_desc_item_to_gadget_info(item);\n"
                "\tint res;\n"
                "\n"
                "\tmutex_lock(&gi->lock);\n"
                "\tres = utf16s_to_utf8s((wchar_t *) gi->qw_sign,\n"
                "\t\t\t      OS_STRING_QW_SIGN_LEN >> 1,\n"
                "\t\t\t      UTF16_LITTLE_ENDIAN, page, PAGE_SIZE - 1);\n"
                "\tmutex_unlock(&gi->lock);\n"
                "\tpage[res++] = '\\n';\n"
                "\n"
                "\treturn res;\n"
                "}\n"
                "\n"
                "static ssize_t os_desc_qw_sign_store(struct config_item *item, const char *page,\n"
                "\t\t\t\t     size_t len)\n"
                "{\n"
                "\tstruct gadget_info *gi = os_desc_item_to_gadget_info(item);\n"
                "\tint res, l;\n"
                "\n"
                "\tif (!len)\n"
                "\t\treturn len;\n"
                "\tl = min_t(size_t, len, OS_STRING_QW_SIGN_LEN >> 1);\n"
                "\tif (page[l - 1] == '\\n')\n"
                "\t\t--l;\n"
                "\n"
                "\tmutex_lock(&gi->lock);\n"
                "\tmemset(gi->qw_sign, 0, sizeof(gi->qw_sign));\n"
                "\tres = utf8s_to_utf16s(page, l,\n"
                "\t\t\t      UTF16_LITTLE_ENDIAN, (wchar_t *) gi->qw_sign,\n"
                "\t\t\t      OS_STRING_QW_SIGN_LEN >> 1);\n"
                "\tif (res >= 0)\n"
                "\t\tres = len;\n"
                "\tmutex_unlock(&gi->lock);\n"
                "\n"
                "\treturn res;\n"
                "}\n",
            ),
            (
                "\tif ((ext_prop->type == USB_EXT_PROP_BINARY ||\n"
                "\t    ext_prop->type == USB_EXT_PROP_LE32 ||\n"
                "\t    ext_prop->type == USB_EXT_PROP_BE32) &&\n"
                "\t    (type == USB_EXT_PROP_UNICODE ||\n"
                "\t    type == USB_EXT_PROP_UNICODE_ENV ||\n"
                "\t    type == USB_EXT_PROP_UNICODE_LINK))\n"
                "\t\text_prop->data_len <<= 1;\n"
                "\telse if ((ext_prop->type == USB_EXT_PROP_UNICODE ||\n"
                "\t\t   ext_prop->type == USB_EXT_PROP_UNICODE_ENV ||\n"
                "\t\t   ext_prop->type == USB_EXT_PROP_UNICODE_LINK) &&\n"
                "\t\t   (type == USB_EXT_PROP_BINARY ||\n"
                "\t\t   type == USB_EXT_PROP_LE32 ||\n"
                "\t\t   type == USB_EXT_PROP_BE32))\n"
                "\t\text_prop->data_len >>= 1;\n"
                "\text_prop->type = type;\n"
                "\tret = len;\n"
                "\n"
                "end:\n"
                "\tif (desc->opts_mutex)\n"
                "\t\tmutex_unlock(desc->opts_mutex);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static ssize_t ext_prop_data_show(struct config_item *item, char *page)\n"
                "{\n"
                "\tstruct usb_os_desc_ext_prop *ext_prop = to_usb_os_desc_ext_prop(item);\n"
                "\tint len = ext_prop->data_len;\n"
                "\n"
                "\tif (ext_prop->type == USB_EXT_PROP_UNICODE ||\n"
                "\t    ext_prop->type == USB_EXT_PROP_UNICODE_ENV ||\n"
                "\t    ext_prop->type == USB_EXT_PROP_UNICODE_LINK)\n"
                "\t\tlen >>= 1;\n"
                "\tmemcpy(page, ext_prop->data, len);\n"
                "\n"
                "\treturn len;\n"
                "}\n"
                "\n"
                "static ssize_t ext_prop_data_store(struct config_item *item,\n"
                "\t\t\t\t   const char *page, size_t len)\n"
                "{\n"
                "\tstruct usb_os_desc_ext_prop *ext_prop = to_usb_os_desc_ext_prop(item);\n"
                "\tstruct usb_os_desc *desc = to_usb_os_desc(ext_prop->item.ci_parent);\n"
                "\tchar *new_data;\n"
                "\tsize_t ret_len = len;\n"
                "\n"
                "\tif (page[len - 1] == '\\n' || page[len - 1] == '\\0')\n"
                "\t\t--len;\n"
                "\tnew_data = kmemdup(page, len, GFP_KERNEL);\n"
                "\tif (!new_data)\n"
                "\t\treturn -ENOMEM;\n",
                "\tif (ext_prop->data) {\n"
                "\t\tif ((ext_prop->type == USB_EXT_PROP_BINARY ||\n"
                "\t\t     ext_prop->type == USB_EXT_PROP_LE32 ||\n"
                "\t\t     ext_prop->type == USB_EXT_PROP_BE32) &&\n"
                "\t\t    (type == USB_EXT_PROP_UNICODE ||\n"
                "\t\t     type == USB_EXT_PROP_UNICODE_ENV ||\n"
                "\t\t     type == USB_EXT_PROP_UNICODE_LINK)) {\n"
                "\t\t\tdesc->ext_prop_len -= ext_prop->data_len;\n"
                "\t\t\text_prop->data_len = (ext_prop->data_len << 1) + 2;\n"
                "\t\t\tdesc->ext_prop_len += ext_prop->data_len;\n"
                "\t\t} else if ((ext_prop->type == USB_EXT_PROP_UNICODE ||\n"
                "\t\t\t    ext_prop->type == USB_EXT_PROP_UNICODE_ENV ||\n"
                "\t\t\t    ext_prop->type == USB_EXT_PROP_UNICODE_LINK) &&\n"
                "\t\t\t   (type == USB_EXT_PROP_BINARY ||\n"
                "\t\t\t    type == USB_EXT_PROP_LE32 ||\n"
                "\t\t\t    type == USB_EXT_PROP_BE32)) {\n"
                "\t\t\tdesc->ext_prop_len -= ext_prop->data_len;\n"
                "\t\t\text_prop->data_len = (ext_prop->data_len >= 2) ?\n"
                "\t\t\t\t((ext_prop->data_len - 2) >> 1) : 0;\n"
                "\t\t\tdesc->ext_prop_len += ext_prop->data_len;\n"
                "\t\t}\n"
                "\t}\n"
                "\text_prop->type = type;\n"
                "\tret = len;\n"
                "\n"
                "end:\n"
                "\tif (desc->opts_mutex)\n"
                "\t\tmutex_unlock(desc->opts_mutex);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static ssize_t ext_prop_data_show(struct config_item *item, char *page)\n"
                "{\n"
                "\tstruct usb_os_desc_ext_prop *ext_prop = to_usb_os_desc_ext_prop(item);\n"
                "\tstruct usb_os_desc *desc = to_usb_os_desc(ext_prop->item.ci_parent);\n"
                "\tint len;\n"
                "\n"
                "\tif (desc->opts_mutex)\n"
                "\t\tmutex_lock(desc->opts_mutex);\n"
                "\tif (!ext_prop->data) {\n"
                "\t\tlen = 0;\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\tlen = ext_prop->data_len;\n"
                "\tif (ext_prop->type == USB_EXT_PROP_UNICODE ||\n"
                "\t    ext_prop->type == USB_EXT_PROP_UNICODE_ENV ||\n"
                "\t    ext_prop->type == USB_EXT_PROP_UNICODE_LINK)\n"
                "\t\tlen = (len >= 2) ? ((len - 2) >> 1) : 0;\n"
                "\tif (len > PAGE_SIZE)\n"
                "\t\tlen = PAGE_SIZE;\n"
                "\tmemcpy(page, ext_prop->data, len);\n"
                "\n"
                "unlock:\n"
                "\tif (desc->opts_mutex)\n"
                "\t\tmutex_unlock(desc->opts_mutex);\n"
                "\treturn len;\n"
                "}\n"
                "\n"
                "static ssize_t ext_prop_data_store(struct config_item *item,\n"
                "\t\t\t\t   const char *page, size_t len)\n"
                "{\n"
                "\tstruct usb_os_desc_ext_prop *ext_prop = to_usb_os_desc_ext_prop(item);\n"
                "\tstruct usb_os_desc *desc = to_usb_os_desc(ext_prop->item.ci_parent);\n"
                "\tchar *new_data;\n"
                "\tsize_t ret_len = len;\n"
                "\n"
                "\tif (len > 0 && (page[len - 1] == '\\n' || page[len - 1] == '\\0'))\n"
                "\t\t--len;\n"
                "\tnew_data = kzalloc(len + 1, GFP_KERNEL);\n"
                "\tif (!new_data)\n"
                "\t\treturn -ENOMEM;\n"
                "\tif (len)\n"
                "\t\tmemcpy(new_data, page, len);\n",
            ),
            (
                "static void usb_os_desc_ext_prop_release(struct config_item *item)\n"
                "{\n"
                "\tstruct usb_os_desc_ext_prop *ext_prop = to_usb_os_desc_ext_prop(item);\n"
                "\n"
                "\tkfree(ext_prop); /* frees a whole chunk */\n"
                "}\n",
                "static void usb_os_desc_ext_prop_release(struct config_item *item)\n"
                "{\n"
                "\tstruct usb_os_desc_ext_prop *ext_prop = to_usb_os_desc_ext_prop(item);\n"
                "\n"
                "\tkfree(ext_prop->data);\n"
                "\tkfree(ext_prop); /* frees a whole chunk */\n"
                "}\n",
            ),
            (
                "static int android_setup(struct usb_gadget *gadget,\n"
                "\t\t\tconst struct usb_ctrlrequest *c)\n"
                "{\n"
                "\tstruct usb_composite_dev *cdev = get_gadget_data(gadget);\n"
                "\tunsigned long flags;\n"
                "\tstruct gadget_info *gi = container_of(cdev, struct gadget_info, cdev);\n"
                "\tint value = -EOPNOTSUPP;\n"
                "\tstruct usb_function_instance *fi;\n"
                "\n"
                "\tspin_lock_irqsave(&cdev->lock, flags);\n",
                "static int android_setup(struct usb_gadget *gadget,\n"
                "\t\t\tconst struct usb_ctrlrequest *c)\n"
                "{\n"
                "\tstruct usb_composite_dev *cdev = get_gadget_data(gadget);\n"
                "\tunsigned long flags;\n"
                "\tstruct gadget_info *gi;\n"
                "\tint value = -EOPNOTSUPP;\n"
                "\tstruct usb_function_instance *fi;\n"
                "\n"
                "\tif (!cdev)\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\n"
                "\tgi = container_of(cdev, struct gadget_info, cdev);\n"
                "\tspin_lock_irqsave(&gi->spinlock, flags);\n"
                "\tcdev = get_gadget_data(gadget);\n"
                "\tif (!cdev || gi->unbind) {\n"
                "\t\tspin_unlock_irqrestore(&gi->spinlock, flags);\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&gi->spinlock, flags);\n"
                "\n"
                "\tspin_lock_irqsave(&cdev->lock, flags);\n",
            ),
            (
                "static void android_device_destroy(struct gadget_info *gi)\n"
                "{\n"
                "\tstruct device_attribute **attrs;\n"
                "\tstruct device_attribute *attr;\n"
                "\n"
                "\tattrs = android_usb_attributes;\n"
                "\twhile ((attr = *attrs++))\n"
                "\t\tdevice_remove_file(gi->dev, attr);\n"
                "\tdevice_destroy(gi->dev->class, gi->dev->devt);\n"
                "}\n",
                "static void android_device_destroy(struct gadget_info *gi)\n"
                "{\n"
                "\tstruct device_attribute **attrs;\n"
                "\tstruct device_attribute *attr;\n"
                "\n"
                "\tcancel_work_sync(&gi->work);\n"
                "\tif (!gi->dev)\n"
                "\t\treturn;\n"
                "\tattrs = android_usb_attributes;\n"
                "\twhile ((attr = *attrs++))\n"
                "\t\tdevice_remove_file(gi->dev, attr);\n"
                "\tif (android_device == gi->dev)\n"
                "\t\tandroid_device = NULL;\n"
                "\tdevice_destroy(gi->dev->class, gi->dev->devt);\n"
                "\tgi->dev = NULL;\n"
                "}\n",
            ),
            (
                "static void gadgets_drop(struct config_group *group, struct config_item *item)\n"
                "{\n"
                "\tstruct gadget_info *gi;\n"
                "\n"
                "\tgi = container_of(to_config_group(item), struct gadget_info, group);\n"
                "\tconfig_item_put(item);\n"
                "\tandroid_device_destroy(gi);\n"
                "}\n",
                "static void gadgets_drop(struct config_group *group, struct config_item *item)\n"
                "{\n"
                "\tstruct gadget_info *gi;\n"
                "\n"
                "\tgi = container_of(to_config_group(item), struct gadget_info, group);\n"
                "\tandroid_device_destroy(gi);\n"
                "\tconfig_item_put(item);\n"
                "}\n",
            ),
            (
                "\tret = configfs_register_subsystem(&gadget_subsys);\n"
                "\n"
                "#ifdef CONFIG_USB_CONFIGFS_UEVENT\n"
                "\tandroid_class = class_create(THIS_MODULE, \"android_usb\");\n"
                "\tif (IS_ERR(android_class))\n"
                "\t\treturn PTR_ERR(android_class);\n"
                "#endif\n"
                "\n"
                "\treturn ret;\n"
                "}\n",
                "\tret = configfs_register_subsystem(&gadget_subsys);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "#ifdef CONFIG_USB_CONFIGFS_UEVENT\n"
                "\tandroid_class = class_create(THIS_MODULE, \"android_usb\");\n"
                "\tif (IS_ERR(android_class)) {\n"
                "\t\tconfigfs_unregister_subsystem(&gadget_subsys);\n"
                "\t\treturn PTR_ERR(android_class);\n"
                "\t}\n"
                "#endif\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/usb/gadget/legacy/webcam.c — clear stale f_uvc/fi_uvc globals
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/legacy/webcam.c",
        "/* COS17_R5_WEBCAM_FIX */",
        "legacy/webcam.c clear dangling f_uvc and fi_uvc pointers in webcam_unbind",
        [
            (
                "static int\n"
                "webcam_unbind(struct usb_composite_dev *cdev)\n"
                "{\n"
                "\tif (!IS_ERR_OR_NULL(f_uvc))\n"
                "\t\tusb_put_function(f_uvc);\n"
                "\tif (!IS_ERR_OR_NULL(fi_uvc))\n"
                "\t\tusb_put_function_instance(fi_uvc);\n"
                "\treturn 0;\n"
                "}\n",
                "static int\n"
                "webcam_unbind(struct usb_composite_dev *cdev)\n"
                "{\n"
                "\tif (!IS_ERR_OR_NULL(f_uvc)) { /* COS17_R5_WEBCAM_FIX */\n"
                "\t\tusb_put_function(f_uvc);\n"
                "\t\tf_uvc = NULL;\n"
                "\t}\n"
                "\tif (!IS_ERR_OR_NULL(fi_uvc)) {\n"
                "\t\tusb_put_function_instance(fi_uvc);\n"
                "\t\tfi_uvc = NULL;\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/usb/gadget/function/f_diag.c — IRQ deadlock, list locks, stack OOB, leaks
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_diag.c",
        "/* COS17_R5_F_DIAG_FIX */",
        "f_diag.c fix irqsave kref_put, ch_lock list locking, serial_show OOB, intf id, store ret, and init leaks",
        [
            (
                "\tif (ctxt->ch && ctxt->ch->notify)\n"
                "\t\tctxt->ch->notify(ctxt->ch->priv, USB_DIAG_WRITE_DONE, d_req);\n"
                "\n"
                "\tkref_put_lock(&ctxt->kref, diag_context_release, &ctxt->lock);\n"
                "}\n",
                "\tif (ctxt->ch && ctxt->ch->notify)\n"
                "\t\tctxt->ch->notify(ctxt->ch->priv, USB_DIAG_WRITE_DONE, d_req);\n"
                "\n"
                "\tspin_lock_irqsave(&ctxt->lock, flags); /* COS17_R5_F_DIAG_FIX */\n"
                "\tif (kref_put(&ctxt->kref, diag_context_release))\n"
                "\t\tlocal_irq_restore(flags);\n"
                "\telse\n"
                "\t\tspin_unlock_irqrestore(&ctxt->lock, flags);\n"
                "}\n",
            ),
            (
                "\tif (ctxt->ch && ctxt->ch->notify)\n"
                "\t\tctxt->ch->notify(ctxt->ch->priv, USB_DIAG_READ_DONE, d_req);\n"
                "\n"
                "\tkref_put_lock(&ctxt->kref, diag_context_release, &ctxt->lock);\n"
                "}\n",
                "\tif (ctxt->ch && ctxt->ch->notify)\n"
                "\t\tctxt->ch->notify(ctxt->ch->priv, USB_DIAG_READ_DONE, d_req);\n"
                "\n"
                "\tspin_lock_irqsave(&ctxt->lock, flags);\n"
                "\tif (kref_put(&ctxt->kref, diag_context_release))\n"
                "\t\tlocal_irq_restore(flags);\n"
                "\telse\n"
                "\t\tspin_unlock_irqrestore(&ctxt->lock, flags);\n"
                "}\n",
            ),
            (
                "\t/* make sure context is still valid after releasing lock */\n"
                "\tif (ctxt != ch->priv_usb) {\n"
                "\t\tusb_ep_free_request(out, req);\n"
                "\t\tkref_put_lock(&ctxt->kref, diag_context_release, &ctxt->lock);\n"
                "\t\treturn -EIO;\n"
                "\t}\n",
                "\t/* make sure context is still valid after releasing lock */\n"
                "\tif (ctxt != ch->priv_usb) {\n"
                "\t\tusb_ep_free_request(out, req);\n"
                "\t\tspin_lock_irqsave(&ctxt->lock, flags);\n"
                "\t\tif (kref_put(&ctxt->kref, diag_context_release))\n"
                "\t\t\tlocal_irq_restore(flags);\n"
                "\t\telse\n"
                "\t\t\tspin_unlock_irqrestore(&ctxt->lock, flags);\n"
                "\t\treturn -EIO;\n"
                "\t}\n",
            ),
            (
                "\t/* make sure context is still valid after releasing lock */\n"
                "\tif (ctxt != ch->priv_usb) {\n"
                "\t\tusb_ep_free_request(in, req);\n"
                "\t\tkref_put_lock(&ctxt->kref, diag_context_release, &ctxt->lock);\n"
                "\t\treturn -EIO;\n"
                "\t}\n",
                "\t/* make sure context is still valid after releasing lock */\n"
                "\tif (ctxt != ch->priv_usb) {\n"
                "\t\tusb_ep_free_request(in, req);\n"
                "\t\tspin_lock_irqsave(&ctxt->lock, flags);\n"
                "\t\tif (kref_put(&ctxt->kref, diag_context_release))\n"
                "\t\t\tlocal_irq_restore(flags);\n"
                "\t\telse\n"
                "\t\t\tspin_unlock_irqrestore(&ctxt->lock, flags);\n"
                "\t\treturn -EIO;\n"
                "\t}\n",
            ),
            (
                "static void diag_free_func(struct usb_function *f)\n"
                "{\n"
                "\tstruct diag_context *ctxt = func_to_diag(f);\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&ctxt->lock, flags);\n"
                "\tlist_del(&ctxt->list_item);\n"
                "\tif (kref_put(&ctxt->kref, diag_context_release))\n",
                "static void diag_free_func(struct usb_function *f)\n"
                "{\n"
                "\tstruct diag_context *ctxt = func_to_diag(f);\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&ch_lock, flags);\n"
                "\tlist_del(&ctxt->list_item);\n"
                "\tspin_unlock_irqrestore(&ch_lock, flags);\n"
                "\n"
                "\tspin_lock_irqsave(&ctxt->lock, flags);\n"
                "\tif (kref_put(&ctxt->kref, diag_context_release))\n",
            ),
            (
                "\tint status = -ENODEV;\n"
                "\n"
                "\tctxt->cdev = c->cdev;\n"
                "\n"
                "\tintf_desc.bInterfaceNumber =  usb_interface_id(c, f);\n",
                "\tint status = -ENODEV;\n"
                "\tint id;\n"
                "\n"
                "\tctxt->cdev = c->cdev;\n"
                "\n"
                "\tid = usb_interface_id(c, f);\n"
                "\tif (id < 0)\n"
                "\t\treturn id;\n"
                "\tintf_desc.bInterfaceNumber = id;\n",
            ),
            (
                "\tlist_for_each_entry(_ch, &usb_diag_ch_list, list) {\n"
                "\t\tif (!strcmp(name, _ch->name)) {\n"
                "\t\t\tfound = 1;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (!found) {\n"
                "\t\tpr_warn(\"%s: unable to get diag usb channel\\n\", __func__);\n"
                "\n"
                "\t\t_ch = kzalloc(sizeof(*_ch), GFP_KERNEL);\n"
                "\t\tif (_ch == NULL)\n"
                "\t\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\t\t_ch->name = name;\n"
                "\n"
                "\t\tspin_lock_irqsave(&ch_lock, flags);\n"
                "\t\tlist_add_tail(&_ch->list, &usb_diag_ch_list);\n"
                "\t\tspin_unlock_irqrestore(&ch_lock, flags);\n"
                "\t}\n"
                "\n"
                "\tdev = kzalloc(sizeof(*dev), GFP_KERNEL);\n"
                "\tif (!dev)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tlist_add_tail(&dev->list_item, &diag_dev_list);\n",
                "\tspin_lock_irqsave(&ch_lock, flags);\n"
                "\tlist_for_each_entry(_ch, &usb_diag_ch_list, list) {\n"
                "\t\tif (!strcmp(name, _ch->name)) {\n"
                "\t\t\tfound = 1;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&ch_lock, flags);\n"
                "\n"
                "\tif (!found) {\n"
                "\t\tpr_warn(\"%s: unable to get diag usb channel\\n\", __func__);\n"
                "\n"
                "\t\t_ch = kzalloc(sizeof(*_ch), GFP_KERNEL);\n"
                "\t\tif (_ch == NULL)\n"
                "\t\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\t\t_ch->name = name;\n"
                "\n"
                "\t\tspin_lock_irqsave(&ch_lock, flags);\n"
                "\t\tlist_add_tail(&_ch->list, &usb_diag_ch_list);\n"
                "\t\tspin_unlock_irqrestore(&ch_lock, flags);\n"
                "\t}\n"
                "\n"
                "\tdev = kzalloc(sizeof(*dev), GFP_KERNEL);\n"
                "\tif (!dev)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tspin_lock_irqsave(&ch_lock, flags);\n"
                "\tlist_add_tail(&dev->list_item, &diag_dev_list);\n"
                "\tspin_unlock_irqrestore(&ch_lock, flags);\n",
            ),
            (
                "static ssize_t debug_read_stats(struct file *file, char __user *ubuf,\n"
                "\t\tsize_t count, loff_t *ppos)\n"
                "{\n"
                "\tchar *buf = debug_buffer;\n"
                "\tint temp = 0;\n"
                "\tstruct usb_diag_ch *ch;\n"
                "\n"
                "\tlist_for_each_entry(ch, &usb_diag_ch_list, list) {\n"
                "\t\tstruct diag_context *ctxt = ch->priv_usb;\n"
                "\t\tunsigned long flags;\n"
                "\n"
                "\t\tif (ctxt) {\n"
                "\t\t\tspin_lock_irqsave(&ctxt->lock, flags);\n"
                "\t\t\ttemp += scnprintf(buf + temp, PAGE_SIZE - temp,\n"
                "\t\t\t\t\t\"---Name: %s---\\n\"\n"
                "\t\t\t\t\t\"endpoints: %s, %s\\n\"\n"
                "\t\t\t\t\t\"dpkts_tolaptop: %lu\\n\"\n"
                "\t\t\t\t\t\"dpkts_tomodem:  %lu\\n\"\n"
                "\t\t\t\t\t\"pkts_tolaptop_pending: %u\\n\",\n"
                "\t\t\t\t\tch->name,\n"
                "\t\t\t\t\tctxt->in->name, ctxt->out->name,\n"
                "\t\t\t\t\tctxt->dpkts_tolaptop,\n"
                "\t\t\t\t\tctxt->dpkts_tomodem,\n"
                "\t\t\t\t\tctxt->dpkts_tolaptop_pending);\n"
                "\t\t\tspin_unlock_irqrestore(&ctxt->lock, flags);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn simple_read_from_buffer(ubuf, count, ppos, buf, temp);\n"
                "}\n"
                "\n"
                "static ssize_t debug_reset_stats(struct file *file, const char __user *buf,\n"
                "\t\t\t\t size_t count, loff_t *ppos)\n"
                "{\n"
                "\tstruct usb_diag_ch *ch;\n"
                "\n"
                "\tlist_for_each_entry(ch, &usb_diag_ch_list, list) {\n"
                "\t\tstruct diag_context *ctxt = ch->priv_usb;\n"
                "\t\tunsigned long flags;\n"
                "\n"
                "\t\tif (ctxt) {\n"
                "\t\t\tspin_lock_irqsave(&ctxt->lock, flags);\n"
                "\t\t\tctxt->dpkts_tolaptop = 0;\n"
                "\t\t\tctxt->dpkts_tomodem = 0;\n"
                "\t\t\tctxt->dpkts_tolaptop_pending = 0;\n"
                "\t\t\tspin_unlock_irqrestore(&ctxt->lock, flags);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn count;\n"
                "}\n",
                "static ssize_t debug_read_stats(struct file *file, char __user *ubuf,\n"
                "\t\tsize_t count, loff_t *ppos)\n"
                "{\n"
                "\tchar *buf = debug_buffer;\n"
                "\tint temp = 0;\n"
                "\tstruct usb_diag_ch *ch;\n"
                "\tunsigned long ch_flags;\n"
                "\n"
                "\tspin_lock_irqsave(&ch_lock, ch_flags);\n"
                "\tlist_for_each_entry(ch, &usb_diag_ch_list, list) {\n"
                "\t\tstruct diag_context *ctxt = ch->priv_usb;\n"
                "\t\tunsigned long flags;\n"
                "\n"
                "\t\tif (ctxt) {\n"
                "\t\t\tspin_lock_irqsave(&ctxt->lock, flags);\n"
                "\t\t\ttemp += scnprintf(buf + temp, PAGE_SIZE - temp,\n"
                "\t\t\t\t\t\"---Name: %s---\\n\"\n"
                "\t\t\t\t\t\"endpoints: %s, %s\\n\"\n"
                "\t\t\t\t\t\"dpkts_tolaptop: %lu\\n\"\n"
                "\t\t\t\t\t\"dpkts_tomodem:  %lu\\n\"\n"
                "\t\t\t\t\t\"pkts_tolaptop_pending: %u\\n\",\n"
                "\t\t\t\t\tch->name,\n"
                "\t\t\t\t\tctxt->in ? ctxt->in->name : \"none\",\n"
                "\t\t\t\t\tctxt->out ? ctxt->out->name : \"none\",\n"
                "\t\t\t\t\tctxt->dpkts_tolaptop,\n"
                "\t\t\t\t\tctxt->dpkts_tomodem,\n"
                "\t\t\t\t\tctxt->dpkts_tolaptop_pending);\n"
                "\t\t\tspin_unlock_irqrestore(&ctxt->lock, flags);\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&ch_lock, ch_flags);\n"
                "\n"
                "\treturn simple_read_from_buffer(ubuf, count, ppos, buf, temp);\n"
                "}\n"
                "\n"
                "static ssize_t debug_reset_stats(struct file *file, const char __user *buf,\n"
                "\t\t\t\t size_t count, loff_t *ppos)\n"
                "{\n"
                "\tstruct usb_diag_ch *ch;\n"
                "\tunsigned long ch_flags;\n"
                "\n"
                "\tspin_lock_irqsave(&ch_lock, ch_flags);\n"
                "\tlist_for_each_entry(ch, &usb_diag_ch_list, list) {\n"
                "\t\tstruct diag_context *ctxt = ch->priv_usb;\n"
                "\t\tunsigned long flags;\n"
                "\n"
                "\t\tif (ctxt) {\n"
                "\t\t\tspin_lock_irqsave(&ctxt->lock, flags);\n"
                "\t\t\tctxt->dpkts_tolaptop = 0;\n"
                "\t\t\tctxt->dpkts_tomodem = 0;\n"
                "\t\t\tctxt->dpkts_tolaptop_pending = 0;\n"
                "\t\t\tspin_unlock_irqrestore(&ctxt->lock, flags);\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&ch_lock, ch_flags);\n"
                "\n"
                "\treturn count;\n"
                "}\n",
            ),
            (
                "\tif (!diag_dload) {\n"
                "\t\tpr_warn(\"%s: diag_dload mem region not defined\\n\", __func__);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tret = kstrtou32(page, 0, &pid);\n",
                "\tif (!diag_dload) {\n"
                "\t\tpr_warn(\"%s: diag_dload mem region not defined\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tret = kstrtou32(page, 0, &pid);\n",
            ),
            (
                "\treturn scnprintf(page, PAGE_SIZE, \"%s\\n\",\n"
                "\t\t\tlocal_dload_struct.serial_number);\n",
                "\treturn scnprintf(page, PAGE_SIZE, \"%.*s\\n\", SERIAL_NUMBER_LENGTH,\n"
                "\t\t\tlocal_dload_struct.serial_number);\n",
            ),
            (
                "\tif (!diag_dload) {\n"
                "\t\tpr_warn(\"%s: diag_dload mem region not defined\\n\", __func__);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tstrlcpy(serial_number, page, SERIAL_NUMBER_LENGTH);\n",
                "\tif (!diag_dload) {\n"
                "\t\tpr_warn(\"%s: diag_dload mem region not defined\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tstrlcpy(serial_number, page, SERIAL_NUMBER_LENGTH);\n",
            ),
            (
                "\tfdiag_debugfs_init();\n"
                "\n"
                "\tret = usb_function_register(&diagusb_func);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: failed to register diag %d\\n\", __func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tnp = of_find_compatible_node(NULL, NULL, \"qcom,msm-imem-diag-dload\");\n"
                "\tif (!np)\n"
                "\t\tnp = of_find_compatible_node(NULL, NULL, \"qcom,android-usb\");\n"
                "\n"
                "\tif (!np)\n"
                "\t\tpr_warn(\"diag: failed to find diag_dload imem node\\n\");\n"
                "\n"
                "\tdiag_dload  = np ? of_iomap(np, 0) : NULL;\n"
                "\n"
                "\treturn ret;\n"
                "}\n",
                "\tfdiag_debugfs_init();\n"
                "\n"
                "\tret = usb_function_register(&diagusb_func);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: failed to register diag %d\\n\", __func__, ret);\n"
                "\t\tfdiag_debugfs_remove();\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tnp = of_find_compatible_node(NULL, NULL, \"qcom,msm-imem-diag-dload\");\n"
                "\tif (!np)\n"
                "\t\tnp = of_find_compatible_node(NULL, NULL, \"qcom,android-usb\");\n"
                "\n"
                "\tif (!np) {\n"
                "\t\tpr_warn(\"diag: failed to find diag_dload imem node\\n\");\n"
                "\t} else {\n"
                "\t\tdiag_dload = of_iomap(np, 0);\n"
                "\t\tof_node_put(np);\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "\tlist_for_each_safe(act, tmp, &usb_diag_ch_list) {\n"
                "\t\t_ch = list_entry(act, struct usb_diag_ch, list);\n"
                "\n"
                "\t\tspin_lock_irqsave(&ch_lock, flags);\n"
                "\t\t/* Free if diagchar is not using the channel anymore */\n"
                "\t\tif (!_ch->priv) {\n"
                "\t\t\tlist_del(&_ch->list);\n"
                "\t\t\tkfree(_ch);\n"
                "\t\t}\n"
                "\t\tspin_unlock_irqrestore(&ch_lock, flags);\n"
                "\t}\n",
                "\tspin_lock_irqsave(&ch_lock, flags);\n"
                "\tlist_for_each_safe(act, tmp, &usb_diag_ch_list) {\n"
                "\t\t_ch = list_entry(act, struct usb_diag_ch, list);\n"
                "\n"
                "\t\t/* Free if diagchar is not using the channel anymore */\n"
                "\t\tif (!_ch->priv) {\n"
                "\t\t\tlist_del(&_ch->list);\n"
                "\t\t\tkfree(_ch);\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&ch_lock, flags);\n",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/usb/gadget/function/u_qdss.c — bam_info value-copy bug & DMA/FIFO leaks
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/u_qdss.c",
        "/* COS17_R5_U_QDSS_FIX */",
        "u_qdss.c use pointer to qdss->bam_info, fix dma_mapping_error dev, and unwind DMA/FIFO on errors",
        [
            (
                "\tstruct usb_qdss_bam_connect_info bam_info;\n"
                "\tstruct usb_gadget *gadget;\n"
                "\tstruct device *dev;\n"
                "\tint ret;\n"
                "\n"
                "\tpr_debug(\"%s\\n\", __func__);\n"
                "\n"
                "\tif (!qdss) {\n"
                "\t\tpr_err(\"%s: qdss ptr is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tgadget = qdss->gadget;\n"
                "\tusb_bam_type = usb_bam_get_bam_type(gadget->name);\n"
                "\tdev = gadget->dev.parent;\n"
                "\n"
                "\tbam_info = qdss->bam_info;\n"
                "\t/* There is only one qdss pipe, so the pipe number can be set to 0 */\n"
                "\tidx = usb_bam_get_connection_idx(usb_bam_type, QDSS_P_BAM,\n"
                "\t\tPEER_PERIPHERAL_TO_USB, 0);\n"
                "\tif (idx < 0) {\n"
                "\t\tpr_err(\"%s: usb_bam_get_connection_idx failed\\n\", __func__);\n"
                "\t\treturn idx;\n"
                "\t}\n"
                "\n"
                "\tif (enable) {\n"
                "\t\tret = get_qdss_bam_info(usb_bam_type, idx,\n"
                "\t\t\t\t&bam_info.qdss_bam_phys,\n"
                "\t\t\t\t&bam_info.qdss_bam_size);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"%s(): failed to get qdss bam info err(%d)\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tbam_info.qdss_bam_iova = dma_map_resource(dev->parent,\n"
                "\t\t\t\tbam_info.qdss_bam_phys, bam_info.qdss_bam_size,\n"
                "\t\t\t\tDMA_BIDIRECTIONAL, 0);\n"
                "\t\tif (dma_mapping_error(dev, bam_info.qdss_bam_iova)) {\n"
                "\t\t\tpr_err(\"dma_map_resource failed\\n\");\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = usb_bam_alloc_fifos(usb_bam_type, idx);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"%s: usb_bam_alloc_fifos failed(%d)\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\tdma_unmap_resource(dev->parent, bam_info.qdss_bam_iova,\n"
                "\t\t\t\t\t\tbam_info.qdss_bam_size,\n"
                "\t\t\t\t\t\tDMA_BIDIRECTIONAL, 0);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tbam_info.data_fifo =\n"
                "\t\t\tkzalloc(sizeof(struct sps_mem_buffer), GFP_KERNEL);\n"
                "\t\tif (!bam_info.data_fifo) {\n"
                "\t\t\tusb_bam_free_fifos(usb_bam_type, idx);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\n"
                "\t\tpr_debug(\"%s(): qdss_bam: iova:%lx p_addr:%lx size:%x\\n\",\n"
                "\t\t\t\t__func__, bam_info.qdss_bam_iova,\n"
                "\t\t\t\t(unsigned long)bam_info.qdss_bam_phys,\n"
                "\t\t\t\tbam_info.qdss_bam_size);\n"
                "\n"
                "\t\tget_bam2bam_connection_info(usb_bam_type, idx,\n"
                "\t\t\t\t&bam_info.usb_bam_pipe_idx,\n"
                "\t\t\t\tNULL, bam_info.data_fifo, NULL);\n"
                "\n"
                "\t\tmsm_data_fifo_config(qdss->port.data,\n"
                "\t\t\tbam_info.data_fifo->iova,\n"
                "\t\t\tbam_info.data_fifo->size,\n"
                "\t\t\tbam_info.usb_bam_pipe_idx);\n"
                "\t\tinit_data(qdss->port.data);\n"
                "\n"
                "\t\tres = usb_bam_connect(usb_bam_type, idx,\n"
                "\t\t\t\t\t&(bam_info.usb_bam_pipe_idx),\n"
                "\t\t\t\t\tbam_info.qdss_bam_iova);\n"
                "\t} else {\n"
                "\t\tres = usb_bam_disconnect_pipe(usb_bam_type, idx);\n"
                "\t\tif (res)\n"
                "\t\t\tpr_err(\"usb_bam_disconnection error\\n\");\n"
                "\t\tdma_unmap_resource(dev->parent, bam_info.qdss_bam_iova,\n"
                "\t\t\t\tbam_info.qdss_bam_size, DMA_BIDIRECTIONAL, 0);\n"
                "\t\tusb_bam_free_fifos(usb_bam_type, idx);\n"
                "\t\tkfree(bam_info.data_fifo);\n"
                "\t}\n",
                "\tstruct usb_qdss_bam_connect_info *bam_info; /* COS17_R5_U_QDSS_FIX */\n"
                "\tstruct usb_gadget *gadget;\n"
                "\tstruct device *dev;\n"
                "\tint ret;\n"
                "\n"
                "\tpr_debug(\"%s\\n\", __func__);\n"
                "\n"
                "\tif (!qdss || !qdss->gadget || !qdss->gadget->dev.parent) {\n"
                "\t\tpr_err(\"%s: qdss ptr or gadget is NULL\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tgadget = qdss->gadget;\n"
                "\tusb_bam_type = usb_bam_get_bam_type(gadget->name);\n"
                "\tdev = gadget->dev.parent;\n"
                "\n"
                "\tbam_info = &qdss->bam_info;\n"
                "\t/* There is only one qdss pipe, so the pipe number can be set to 0 */\n"
                "\tidx = usb_bam_get_connection_idx(usb_bam_type, QDSS_P_BAM,\n"
                "\t\tPEER_PERIPHERAL_TO_USB, 0);\n"
                "\tif (idx < 0) {\n"
                "\t\tpr_err(\"%s: usb_bam_get_connection_idx failed\\n\", __func__);\n"
                "\t\treturn idx;\n"
                "\t}\n"
                "\n"
                "\tif (enable) {\n"
                "\t\tret = get_qdss_bam_info(usb_bam_type, idx,\n"
                "\t\t\t\t&bam_info->qdss_bam_phys,\n"
                "\t\t\t\t&bam_info->qdss_bam_size);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"%s(): failed to get qdss bam info err(%d)\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tbam_info->qdss_bam_iova = dma_map_resource(dev->parent,\n"
                "\t\t\t\tbam_info->qdss_bam_phys,\n"
                "\t\t\t\tbam_info->qdss_bam_size,\n"
                "\t\t\t\tDMA_BIDIRECTIONAL, 0);\n"
                "\t\tif (dma_mapping_error(dev->parent, bam_info->qdss_bam_iova)) {\n"
                "\t\t\tpr_err(\"dma_map_resource failed\\n\");\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = usb_bam_alloc_fifos(usb_bam_type, idx);\n"
                "\t\tif (ret) {\n"
                "\t\t\tpr_err(\"%s: usb_bam_alloc_fifos failed(%d)\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\tdma_unmap_resource(dev->parent,\n"
                "\t\t\t\t\t\tbam_info->qdss_bam_iova,\n"
                "\t\t\t\t\t\tbam_info->qdss_bam_size,\n"
                "\t\t\t\t\t\tDMA_BIDIRECTIONAL, 0);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tbam_info->data_fifo =\n"
                "\t\t\tkzalloc(sizeof(struct sps_mem_buffer), GFP_KERNEL);\n"
                "\t\tif (!bam_info->data_fifo) {\n"
                "\t\t\tusb_bam_free_fifos(usb_bam_type, idx);\n"
                "\t\t\tdma_unmap_resource(dev->parent,\n"
                "\t\t\t\t\t\tbam_info->qdss_bam_iova,\n"
                "\t\t\t\t\t\tbam_info->qdss_bam_size,\n"
                "\t\t\t\t\t\tDMA_BIDIRECTIONAL, 0);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\n"
                "\t\tpr_debug(\"%s(): qdss_bam: iova:%lx p_addr:%lx size:%x\\n\",\n"
                "\t\t\t\t__func__, bam_info->qdss_bam_iova,\n"
                "\t\t\t\t(unsigned long)bam_info->qdss_bam_phys,\n"
                "\t\t\t\tbam_info->qdss_bam_size);\n"
                "\n"
                "\t\tget_bam2bam_connection_info(usb_bam_type, idx,\n"
                "\t\t\t\t&bam_info->usb_bam_pipe_idx,\n"
                "\t\t\t\tNULL, bam_info->data_fifo, NULL);\n"
                "\n"
                "\t\tmsm_data_fifo_config(qdss->port.data,\n"
                "\t\t\tbam_info->data_fifo->iova,\n"
                "\t\t\tbam_info->data_fifo->size,\n"
                "\t\t\tbam_info->usb_bam_pipe_idx);\n"
                "\t\tinit_data(qdss->port.data);\n"
                "\n"
                "\t\tres = usb_bam_connect(usb_bam_type, idx,\n"
                "\t\t\t\t\t&(bam_info->usb_bam_pipe_idx),\n"
                "\t\t\t\t\tbam_info->qdss_bam_iova);\n"
                "\t\tif (res) {\n"
                "\t\t\tpr_err(\"%s: usb_bam_connect failed(%d)\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__, res);\n"
                "\t\t\tkfree(bam_info->data_fifo);\n"
                "\t\t\tbam_info->data_fifo = NULL;\n"
                "\t\t\tusb_bam_free_fifos(usb_bam_type, idx);\n"
                "\t\t\tdma_unmap_resource(dev->parent,\n"
                "\t\t\t\t\t\tbam_info->qdss_bam_iova,\n"
                "\t\t\t\t\t\tbam_info->qdss_bam_size,\n"
                "\t\t\t\t\t\tDMA_BIDIRECTIONAL, 0);\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tres = usb_bam_disconnect_pipe(usb_bam_type, idx);\n"
                "\t\tif (res)\n"
                "\t\t\tpr_err(\"usb_bam_disconnection error\\n\");\n"
                "\t\tdma_unmap_resource(dev->parent, bam_info->qdss_bam_iova,\n"
                "\t\t\t\tbam_info->qdss_bam_size, DMA_BIDIRECTIONAL, 0);\n"
                "\t\tusb_bam_free_fifos(usb_bam_type, idx);\n"
                "\t\tkfree(bam_info->data_fifo);\n"
                "\t\tbam_info->data_fifo = NULL;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/usb/gadget/function/f_qdss.c — preserves COS17_R2_FQDSS_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_qdss.c",
        "/* COS17_R5_F_QDSS_FIX */",
        "f_qdss.c fix alloc_req NULL/bounds, autopm leak, set_alt error ret, and ipc_log teardown UAF",
        [
            (
                "int usb_qdss_alloc_req(struct usb_qdss_ch *ch, int no_write_buf)\n"
                "{\n"
                "\tstruct f_qdss *qdss = ch->priv_usb;\n"
                "\tstruct usb_request *req;\n"
                "\tstruct usb_ep *in;\n"
                "\tstruct list_head *list_pool;\n"
                "\tint i;\n"
                "\tstruct qdss_req *qreq;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tqdss_log(\"channel:%s num_write_buf:%d\\n\", ch->name, no_write_buf);\n"
                "\n"
                "\tif (!qdss) {\n"
                "\t\tpr_err(\"%s: %s closed\\n\", __func__, ch->name);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n",
                "int usb_qdss_alloc_req(struct usb_qdss_ch *ch, int no_write_buf)\n"
                "{\n"
                "\tstruct f_qdss *qdss; /* COS17_R5_F_QDSS_FIX */\n"
                "\tstruct usb_request *req;\n"
                "\tstruct usb_ep *in;\n"
                "\tstruct list_head *list_pool;\n"
                "\tint i;\n"
                "\tstruct qdss_req *qreq;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (!ch || no_write_buf <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tqdss = ch->priv_usb;\n"
                "\tqdss_log(\"channel:%s num_write_buf:%d\\n\", ch->name, no_write_buf);\n"
                "\n"
                "\tif (!qdss || !qdss->port.data) {\n"
                "\t\tpr_err(\"%s: %s closed\\n\", __func__, ch->name);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n",
            ),
            (
                "\t/* If cable is removed, discard connect_work */\n"
                "\tif (qdss->usb_connected == 0) {\n"
                "\t\tcancel_work_sync(&qdss->disconnect_w);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\t/* If cable is removed, discard connect_work */\n"
                "\tif (qdss->usb_connected == 0)\n"
                "\t\treturn;\n",
            ),
            (
                "\tif (alt != 0)\n"
                "\t\tgoto fail1;\n",
                "\tif (alt != 0) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto fail1;\n"
                "\t}\n",
            ),
            (
                "\tINIT_LIST_HEAD(&usb_qdss_ch_list);\n"
                "\tret = usb_function_register(&qdssusb_func);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: failed to register diag %d\\n\", __func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void __exit usb_qdss_exit(void)\n"
                "{\n"
                "\tipc_log_context_destroy(_qdss_ipc_log);\n"
                "\tusb_function_unregister(&qdssusb_func);\n"
                "\tqdss_cleanup();\n"
                "}\n",
                "\tINIT_LIST_HEAD(&usb_qdss_ch_list);\n"
                "\tret = usb_function_register(&qdssusb_func);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: failed to register diag %d\\n\", __func__, ret);\n"
                "\t\tipc_log_context_destroy(_qdss_ipc_log);\n"
                "\t\t_qdss_ipc_log = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void __exit usb_qdss_exit(void)\n"
                "{\n"
                "\tusb_function_unregister(&qdssusb_func);\n"
                "\tqdss_cleanup();\n"
                "\tipc_log_context_destroy(_qdss_ipc_log);\n"
                "\t_qdss_ipc_log = NULL;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/usb/gadget/function/f_ccid.c — double unlock, req UAF/double-free, ioctl NULL, bind/free_inst leaks
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_ccid.c",
        "/* COS17_R5_F_CCID_FIX */",
        "f_ccid.c fix double spin_unlock, req UAF/double-free, ioctl NULL/default, bind ret/leak, and opts leak",
        [
            (
                "\t/* Free endpoint related requests */\n"
                "\tccid_request_free(ccid_dev->notify_req, ccid_dev->notify);\n"
                "\tif (!atomic_read(&bulk_dev->rx_req_busy))\n"
                "\t\tccid_request_free(bulk_dev->rx_req, ccid_dev->out);\n"
                "\twhile ((req = ccid_req_get(ccid_dev, &bulk_dev->tx_idle)))\n"
                "\t\tccid_request_free(req, ccid_dev->in);\n",
                "\t/* Free endpoint related requests */\n"
                "\tccid_request_free(ccid_dev->notify_req, ccid_dev->notify); /* COS17_R5_F_CCID_FIX */\n"
                "\tccid_dev->notify_req = NULL;\n"
                "\tif (!atomic_read(&bulk_dev->rx_req_busy)) {\n"
                "\t\tccid_request_free(bulk_dev->rx_req, ccid_dev->out);\n"
                "\t\tbulk_dev->rx_req = NULL;\n"
                "\t}\n"
                "\twhile ((req = ccid_req_get(ccid_dev, &bulk_dev->tx_idle)))\n"
                "\t\tccid_request_free(req, ccid_dev->in);\n",
            ),
            (
                "\tccid_dev->notify_req = ccid_request_alloc(ccid_dev->notify,\n"
                "\t\t\tsizeof(struct usb_ccid_notification), GFP_KERNEL);\n"
                "\tif (IS_ERR(ccid_dev->notify_req)) {\n"
                "\t\tpr_err(\"%s: unable to allocate memory for notify req\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\tgoto notify_alloc_fail;\n"
                "\t}\n",
                "\tccid_dev->notify_req = ccid_request_alloc(ccid_dev->notify,\n"
                "\t\t\tsizeof(struct usb_ccid_notification), GFP_KERNEL);\n"
                "\tif (IS_ERR(ccid_dev->notify_req)) {\n"
                "\t\tpr_err(\"%s: unable to allocate memory for notify req\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\tret = PTR_ERR(ccid_dev->notify_req);\n"
                "\t\tccid_dev->notify_req = NULL;\n"
                "\t\tgoto notify_alloc_fail;\n"
                "\t}\n",
            ),
            (
                "in_alloc_fail:\n"
                "\tccid_request_free(bulk_dev->rx_req, ccid_dev->out);\n"
                "out_alloc_fail:\n"
                "\tccid_request_free(ccid_dev->notify_req, ccid_dev->notify);\n"
                "notify_alloc_fail:\n",
                "in_alloc_fail:\n"
                "\twhile ((req = ccid_req_get(ccid_dev, &bulk_dev->tx_idle)))\n"
                "\t\tccid_request_free(req, ccid_dev->in);\n"
                "\tccid_request_free(bulk_dev->rx_req, ccid_dev->out);\n"
                "\tbulk_dev->rx_req = NULL;\n"
                "out_alloc_fail:\n"
                "\tccid_request_free(ccid_dev->notify_req, ccid_dev->notify);\n"
                "\tccid_dev->notify_req = NULL;\n"
                "notify_alloc_fail:\n",
            ),
            (
                "\t\tif (copy_to_user(buf, req->buf, xfer))\n"
                "\t\t\tr = -EFAULT;\n"
                "\n"
                "\t\tspin_lock_irqsave(&ccid_dev->lock, flags);\n"
                "\t\tatomic_set(&bulk_dev->rx_req_busy, 0);\n"
                "\t\tif (!atomic_read(&ccid_dev->online)) {\n"
                "\t\t\tccid_request_free(bulk_dev->rx_req, ccid_dev->out);\n"
                "\t\t\tspin_unlock_irqrestore(&ccid_dev->lock, flags);\n"
                "\t\t\tpr_debug(\"%s: USB cable not connected\\n\", __func__);\n"
                "\t\t\tr = -ENODEV;\n"
                "\t\t\tgoto done;\n"
                "\t\t} else {\n"
                "\t\t\tr = xfer;\n"
                "\t\t}\n"
                "\t\tspin_unlock_irqrestore(&ccid_dev->lock, flags);\n",
                "\t\tif (copy_to_user(buf, req->buf, xfer))\n"
                "\t\t\tr = -EFAULT;\n"
                "\t\telse\n"
                "\t\t\tr = xfer;\n"
                "\n"
                "\t\tspin_lock_irqsave(&ccid_dev->lock, flags);\n"
                "\t\tatomic_set(&bulk_dev->rx_req_busy, 0);\n"
                "\t\tif (!atomic_read(&ccid_dev->online)) {\n"
                "\t\t\tspin_unlock_irqrestore(&ccid_dev->lock, flags);\n"
                "\t\t\tpr_debug(\"%s: USB cable not connected\\n\", __func__);\n"
                "\t\t\tr = -ENODEV;\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t\tspin_unlock_irqrestore(&ccid_dev->lock, flags);\n",
            ),
            (
                "\tif (copy_from_user(req->buf, buf, count)) {\n"
                "\t\tif (!atomic_read(&ccid_dev->online)) {\n"
                "\t\t\tpr_debug(\"%s: USB cable not connected\\n\",\n"
                "\t\t\t\t\t\t__func__);\n"
                "\t\t\tccid_request_free(req, ccid_dev->in);\n"
                "\t\t\tr = -ENODEV;\n"
                "\t\t} else {\n"
                "\t\t\tccid_req_put(ccid_dev, &bulk_dev->tx_idle, req);\n"
                "\t\t\tr = -EFAULT;\n"
                "\t\t}\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\treq->length = count;\n"
                "\tret = usb_ep_queue(ccid_dev->in, req, GFP_KERNEL);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_debug(\"%s: xfer error %d\\n\", __func__, ret);\n"
                "\t\tatomic_set(&bulk_dev->error, 1);\n"
                "\t\tccid_req_put(ccid_dev, &bulk_dev->tx_idle, req);\n"
                "\t\tr = -EIO;\n"
                "\t\tspin_lock_irqsave(&ccid_dev->lock, flags);\n"
                "\t\tif (!atomic_read(&ccid_dev->online)) {\n"
                "\t\t\tspin_unlock_irqrestore(&ccid_dev->lock, flags);\n"
                "\t\t\tpr_debug(\"%s: USB cable not connected\\n\",\n"
                "\t\t\t\t\t\t\t__func__);\n"
                "\t\t\twhile ((req = ccid_req_get(ccid_dev,\n"
                "\t\t\t\t\t\t&bulk_dev->tx_idle)))\n"
                "\t\t\t\tccid_request_free(req, ccid_dev->in);\n"
                "\t\t\tr = -ENODEV;\n"
                "\t\t}\n"
                "\t\tspin_unlock_irqrestore(&ccid_dev->lock, flags);\n"
                "\t\tgoto done;\n"
                "\t}\n",
                "\tif (copy_from_user(req->buf, buf, count)) {\n"
                "\t\tccid_req_put(ccid_dev, &bulk_dev->tx_idle, req);\n"
                "\t\tif (!atomic_read(&ccid_dev->online)) {\n"
                "\t\t\tpr_debug(\"%s: USB cable not connected\\n\",\n"
                "\t\t\t\t\t\t__func__);\n"
                "\t\t\tr = -ENODEV;\n"
                "\t\t} else {\n"
                "\t\t\tr = -EFAULT;\n"
                "\t\t}\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\treq->length = count;\n"
                "\tret = usb_ep_queue(ccid_dev->in, req, GFP_KERNEL);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_debug(\"%s: xfer error %d\\n\", __func__, ret);\n"
                "\t\tatomic_set(&bulk_dev->error, 1);\n"
                "\t\tccid_req_put(ccid_dev, &bulk_dev->tx_idle, req);\n"
                "\t\tr = -EIO;\n"
                "\t\tspin_lock_irqsave(&ccid_dev->lock, flags);\n"
                "\t\tif (!atomic_read(&ccid_dev->online)) {\n"
                "\t\t\tpr_debug(\"%s: USB cable not connected\\n\",\n"
                "\t\t\t\t\t\t\t__func__);\n"
                "\t\t\tr = -ENODEV;\n"
                "\t\t}\n"
                "\t\tspin_unlock_irqrestore(&ccid_dev->lock, flags);\n"
                "\t\tgoto done;\n"
                "\t}\n",
            ),
            (
                "static long\n"
                "ccid_ctrl_ioctl(struct file *fp, unsigned int cmd, u_long arg)\n"
                "{\n"
                "\tstruct f_ccid *ccid_dev = fp->private_data;\n"
                "\tstruct usb_request              *req = ccid_dev->notify_req;\n"
                "\tstruct usb_ccid_notification     *ccid_notify = req->buf;\n"
                "\tvoid __user *argp = (void __user *)arg;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tswitch (cmd) {\n"
                "\tcase CCID_NOTIFY_CARD:\n"
                "\t\tif (copy_from_user(ccid_notify, argp,\n"
                "\t\t\t\tsizeof(struct usb_ccid_notification)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\treq->length = 2;\n"
                "\t\tbreak;\n"
                "\tcase CCID_NOTIFY_HWERROR:\n"
                "\t\tif (copy_from_user(ccid_notify, argp,\n"
                "\t\t\t\tsizeof(struct usb_ccid_notification)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\treq->length = 4;\n"
                "\t\tbreak;\n"
                "\tcase CCID_READ_DTR:\n"
                "\t\tif (copy_to_user((int *)arg, &ccid_dev->dtr_state, sizeof(int)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "static long\n"
                "ccid_ctrl_ioctl(struct file *fp, unsigned int cmd, u_long arg)\n"
                "{\n"
                "\tstruct f_ccid *ccid_dev = fp->private_data;\n"
                "\tstruct usb_request              *req;\n"
                "\tstruct usb_ccid_notification     *ccid_notify;\n"
                "\tvoid __user *argp = (void __user *)arg;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!ccid_dev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (cmd == CCID_READ_DTR) {\n"
                "\t\tif (copy_to_user((int __user *)arg, &ccid_dev->dtr_state,\n"
                "\t\t\t\t sizeof(int)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (!atomic_read(&ccid_dev->online) || !ccid_dev->notify ||\n"
                "\t    !ccid_dev->notify_req)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\treq = ccid_dev->notify_req;\n"
                "\tccid_notify = req->buf;\n"
                "\n"
                "\tswitch (cmd) {\n"
                "\tcase CCID_NOTIFY_CARD:\n"
                "\t\tif (copy_from_user(ccid_notify, argp,\n"
                "\t\t\t\tsizeof(struct usb_ccid_notification)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\treq->length = 2;\n"
                "\t\tbreak;\n"
                "\tcase CCID_NOTIFY_HWERROR:\n"
                "\t\tif (copy_from_user(ccid_notify, argp,\n"
                "\t\t\t\tsizeof(struct usb_ccid_notification)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\treq->length = 4;\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "static void ccid_free_inst(struct usb_function_instance *f)\n"
                "{\n"
                "\tstruct ccid_opts *opts = container_of(f, struct ccid_opts, func_inst);\n"
                "\n"
                "\tif (!opts->ccid)\n"
                "\t\treturn;\n"
                "\n"
                "\tccid_cdev_free(&opts->ccid->ctrl_dev.cdev);\n"
                "\tccid_cdev_free(&opts->ccid->bulk_dev.cdev);\n"
                "\tccid_free_chrdev_region();\n"
                "\n"
                "\tkfree(opts->ccid);\n"
                "\tkfree(opts);\n"
                "}\n",
                "static void ccid_free_inst(struct usb_function_instance *f)\n"
                "{\n"
                "\tstruct ccid_opts *opts = container_of(f, struct ccid_opts, func_inst);\n"
                "\n"
                "\tif (opts->ccid) {\n"
                "\t\tccid_cdev_free(&opts->ccid->ctrl_dev.cdev);\n"
                "\t\tccid_cdev_free(&opts->ccid->bulk_dev.cdev);\n"
                "\t\tccid_free_chrdev_region();\n"
                "\t\tkfree(opts->ccid);\n"
                "\t}\n"
                "\tkfree(opts);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/usb/gadget/function/f_cdev.c — 8 bugs (GFP_ATOMIC, rx_req/write_pending UAF, fmtstr, cdev/IDA/wq, const mutation, ioctl, EP leaks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_cdev.c",
        "/* COS17_R5_F_CDEV_FIX */",
        "f_cdev.c fix IRQ GFP_ATOMIC, current_rx_req/write_pending UAF, read loop, fmtstr, chardev/IDA/wq, const name, ioctl, and EP leaks",
        [
            (
                "\tif (!port->port_usb.in->desc || !port->port_usb.out->desc) {\n"
                "\t\tdev_dbg(&cdev->gadget->dev,\n"
                "\t\t\t\"activate port(%s)\\n\", port->name);\n"
                "\t\tif (config_ep_by_speed(cdev->gadget, f, port->port_usb.in) ||\n"
                "\t\t\tconfig_ep_by_speed(cdev->gadget, f,\n"
                "\t\t\t\t\tport->port_usb.out)) {\n"
                "\t\t\tport->port_usb.in->desc = NULL;\n"
                "\t\t\tport->port_usb.out->desc = NULL;\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tport->func_wakeup_pending = false;\n"
                "\tusb_cser_connect(port);\n"
                "\treturn rc;\n",
                "\tif (!port->port_usb.in->desc || !port->port_usb.out->desc) { /* COS17_R5_F_CDEV_FIX */\n"
                "\t\tdev_dbg(&cdev->gadget->dev,\n"
                "\t\t\t\"activate port(%s)\\n\", port->name);\n"
                "\t\tif (config_ep_by_speed(cdev->gadget, f, port->port_usb.in) ||\n"
                "\t\t\tconfig_ep_by_speed(cdev->gadget, f,\n"
                "\t\t\t\t\tport->port_usb.out)) {\n"
                "\t\t\tport->port_usb.in->desc = NULL;\n"
                "\t\t\tport->port_usb.out->desc = NULL;\n"
                "\t\t\tusb_ep_disable(port->port_usb.notify);\n"
                "\t\t\tport->port_usb.notify->driver_data = NULL;\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tport->func_wakeup_pending = false;\n"
                "\trc = usb_cser_connect(port);\n"
                "\tif (rc) {\n"
                "\t\tusb_ep_disable(port->port_usb.notify);\n"
                "\t\tport->port_usb.notify->driver_data = NULL;\n"
                "\t}\n"
                "\treturn rc;\n",
            ),
            (
                "\t\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\t\tret = usb_ep_queue(in, req, GFP_KERNEL);\n"
                "\t\tspin_lock_irqsave(&port->port_lock, flags);\n",
                "\t\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\t\tret = usb_ep_queue(in, req, GFP_ATOMIC);\n"
                "\t\tspin_lock_irqsave(&port->port_lock, flags);\n",
            ),
            (
                "\tif (opts->port) {\n"
                "\t\tcdev_device_del(&opts->port->fcdev_cdev, &opts->port->dev);\n"
                "\t\tmutex_lock(&chardev_ida_lock);\n"
                "\t\tida_simple_remove(&chardev_ida, opts->port->minor);\n"
                "\t\tmutex_unlock(&chardev_ida_lock);\n"
                "\t\tusb_cser_debugfs_exit(opts->port);\n"
                "\t\tput_device(&opts->port->dev);\n"
                "\t}\n"
                "\n"
                "\tusb_cser_chardev_deinit();\n"
                "\tkfree(opts->func_name);\n"
                "\tkfree(opts);\n",
                "\tif (opts->port) {\n"
                "\t\tcdev_device_del(&opts->port->fcdev_cdev, &opts->port->dev);\n"
                "\t\tmutex_lock(&chardev_ida_lock);\n"
                "\t\tida_simple_remove(&chardev_ida, opts->port->minor);\n"
                "\t\tusb_cser_chardev_deinit();\n"
                "\t\tmutex_unlock(&chardev_ida_lock);\n"
                "\t\tusb_cser_debugfs_exit(opts->port);\n"
                "\t\tput_device(&opts->port->dev);\n"
                "\t} else {\n"
                "\t\tmutex_lock(&chardev_ida_lock);\n"
                "\t\tusb_cser_chardev_deinit();\n"
                "\t\tmutex_unlock(&chardev_ida_lock);\n"
                "\t}\n"
                "\n"
                "\tkfree(opts->func_name);\n"
                "\tkfree(opts);\n",
            ),
            (
                "\t\treq->complete = usb_cser_read_complete;\n"
                "\t\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\t\tret = usb_ep_queue(ep, req, GFP_KERNEL);\n"
                "\t\tspin_lock_irqsave(&port->port_lock, flags);\n",
                "\t\treq->complete = usb_cser_read_complete;\n"
                "\t\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\t\tret = usb_ep_queue(ep, req, GFP_ATOMIC);\n"
                "\t\tspin_lock_irqsave(&port->port_lock, flags);\n",
            ),
            (
                "\t\tif (req->status == -ECONNRESET) {\n"
                "\t\t\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\t\t\tret = usb_ep_queue(ep, req, GFP_KERNEL);\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\treturn;\n",
                "\t\tif (req->status == -ECONNRESET) {\n"
                "\t\t\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\t\t\tret = usb_ep_queue(ep, req, GFP_ATOMIC);\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\treturn;\n",
            ),
            (
                "\tspin_lock_irqsave(&port->port_lock, flags);\n"
                "\tif (port->current_rx_req != NULL) {\n"
                "\t\tkfree(port->current_rx_req->buf);\n"
                "\t\tusb_ep_free_request(out, port->current_rx_req);\n"
                "\t}\n"
                "\n"
                "\tport->pending_rx_bytes = 0;\n",
                "\tspin_lock_irqsave(&port->port_lock, flags);\n"
                "\tif (port->current_rx_req != NULL) {\n"
                "\t\tkfree(port->current_rx_req->buf);\n"
                "\t\tusb_ep_free_request(out, port->current_rx_req);\n"
                "\t\tport->current_rx_req = NULL;\n"
                "\t}\n"
                "\n"
                "\tport->pending_rx_bytes = 0;\n",
            ),
            (
                "\tstruct usb_request *current_rx_req;\n"
                "\tsize_t pending_rx_bytes, bytes_copied = 0, size;\n"
                "\tu8 *current_rx_buf;\n",
                "\tstruct usb_request *current_rx_req;\n"
                "\tsize_t pending_rx_bytes, bytes_copied = 0, size, uncopied;\n"
                "\tu8 *current_rx_buf;\n",
            ),
            (
                "\t\tpr_debug(\"pending_rx_bytes:%zu count:%zu size:%zu\\n\",\n"
                "\t\t\t\t\tpending_rx_bytes, count, size);\n"
                "\t\tsize -= copy_to_user(buf, current_rx_buf, size);\n"
                "\t\tport->nbytes_to_port_bridge += size;\n"
                "\t\tbytes_copied += size;\n"
                "\t\tcount -= size;\n"
                "\t\tbuf += size;\n"
                "\n"
                "\t\tspin_lock_irqsave(&port->port_lock, flags);\n"
                "\t\tif (!port->is_connected) {\n"
                "\t\t\tlist_add_tail(&current_rx_req->list, &port->read_pool);\n"
                "\t\t\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\t\t\treturn -EAGAIN;\n"
                "\t\t}\n"
                "\n"
                "\t\t/*\n"
                "\t\t * partial data available, then update pending_rx_bytes,\n"
                "\t\t * otherwise add USB request back to read_pool for next data.\n"
                "\t\t */\n"
                "\t\tif (size < pending_rx_bytes) {\n"
                "\t\t\tpending_rx_bytes -= size;\n"
                "\t\t\tcurrent_rx_buf += size;\n"
                "\t\t} else {\n"
                "\t\t\tlist_add_tail(&current_rx_req->list, &port->read_pool);\n"
                "\t\t\tpending_rx_bytes = 0;\n"
                "\t\t\tcurrent_rx_req = NULL;\n"
                "\t\t\tcurrent_rx_buf = NULL;\n"
                "\t\t}\n"
                "\t}\n",
                "\t\tpr_debug(\"pending_rx_bytes:%zu count:%zu size:%zu\\n\",\n"
                "\t\t\t\t\tpending_rx_bytes, count, size);\n"
                "\t\tuncopied = copy_to_user(buf, current_rx_buf, size);\n"
                "\t\tsize -= uncopied;\n"
                "\t\tbytes_copied += size;\n"
                "\t\tcount -= size;\n"
                "\t\tbuf += size;\n"
                "\n"
                "\t\tspin_lock_irqsave(&port->port_lock, flags);\n"
                "\t\tport->nbytes_to_port_bridge += size;\n"
                "\t\tif (!port->is_connected) {\n"
                "\t\t\tusb_cser_free_req(port->port_usb.out, current_rx_req);\n"
                "\t\t\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\t\t\treturn -EAGAIN;\n"
                "\t\t}\n"
                "\n"
                "\t\t/*\n"
                "\t\t * partial data available, then update pending_rx_bytes,\n"
                "\t\t * otherwise add USB request back to read_pool for next data.\n"
                "\t\t */\n"
                "\t\tif (size < pending_rx_bytes) {\n"
                "\t\t\tpending_rx_bytes -= size;\n"
                "\t\t\tcurrent_rx_buf += size;\n"
                "\t\t} else {\n"
                "\t\t\tlist_add_tail(&current_rx_req->list, &port->read_pool);\n"
                "\t\t\tpending_rx_bytes = 0;\n"
                "\t\t\tcurrent_rx_req = NULL;\n"
                "\t\t\tcurrent_rx_buf = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (uncopied) {\n"
                "\t\t\tport->pending_rx_bytes = pending_rx_bytes;\n"
                "\t\t\tport->current_rx_buf = current_rx_buf;\n"
                "\t\t\tport->current_rx_req = current_rx_req;\n"
                "\t\t\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\t\t\treturn bytes_copied ? bytes_copied : -EFAULT;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\tif (ret < 0 && ret != -EACCES && ret != -EAGAIN) {\n"
                "\t\t\tpr_err(\"Remote wakeup failed:%d\\n\", ret);\n"
                "\t\t\tspin_lock_irqsave(&port->port_lock, flags);\n"
                "\t\t\treq = list_first_entry(&port->write_pending,\n"
                "\t\t\t\t\tstruct usb_request, list);\n"
                "\t\t\tlist_del(&req->list);\n"
                "\t\t\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\t\t\tgoto err_exit;\n"
                "\t\t}\n",
                "\t\tif (ret < 0 && ret != -EACCES && ret != -EAGAIN) {\n"
                "\t\t\tstruct usb_request *pos, *tmp;\n"
                "\t\t\tbool found = false;\n"
                "\n"
                "\t\t\tpr_err(\"Remote wakeup failed:%d\\n\", ret);\n"
                "\t\t\tspin_lock_irqsave(&port->port_lock, flags);\n"
                "\t\t\tlist_for_each_entry_safe(pos, tmp,\n"
                "\t\t\t\t\t\t &port->write_pending, list) {\n"
                "\t\t\t\tif (pos == req) {\n"
                "\t\t\t\t\tlist_del_init(&pos->list);\n"
                "\t\t\t\t\tfound = true;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\t\t\tif (found)\n"
                "\t\t\t\tgoto err_exit;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!port) {\n"
                "\t\tpr_err(\"port is null.\\n\");\n"
                "\t\treturn POLLERR;\n"
                "\t}\n",
                "\tif (!port) {\n"
                "\t\tpr_err(\"port is null.\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n",
            ),
            (
                "\tret = usb_ep_enable(cser->out);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"usb_ep_enable failed eptype:OUT ep:%pK, err: %d\\n\",\n"
                "\t\t\t\t\tcser->out, ret);\n"
                "\t\tcser->in->driver_data = 0;\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = usb_ep_enable(cser->out);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"usb_ep_enable failed eptype:OUT ep:%pK, err: %d\\n\",\n"
                "\t\t\t\t\tcser->out, ret);\n"
                "\t\tusb_ep_disable(cser->in);\n"
                "\t\tcser->in->driver_data = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "void usb_cser_disconnect(struct f_cdev *port)\n"
                "{\n"
                "\tstruct cserial *cser;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tcser = &port->port_usb;\n"
                "\tusb_cser_stop_io(port);\n"
                "\n"
                "\t/* lower DTR to modem */\n"
                "\tusb_cser_notify_modem(port, 0);\n"
                "\n"
                "\tspin_lock_irqsave(&port->port_lock, flags);\n"
                "\tport->is_connected = false;\n"
                "\tcser->notify_modem = NULL;\n"
                "\tport->nbytes_from_host = port->nbytes_to_host = 0;\n"
                "\tport->nbytes_to_port_bridge = 0;\n"
                "\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "}\n",
                "void usb_cser_disconnect(struct f_cdev *port)\n"
                "{\n"
                "\tstruct cserial *cser;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tcser = &port->port_usb;\n"
                "\n"
                "\tspin_lock_irqsave(&port->port_lock, flags);\n"
                "\tport->is_connected = false;\n"
                "\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\n"
                "\tusb_cser_stop_io(port);\n"
                "\n"
                "\t/* lower DTR to modem */\n"
                "\tusb_cser_notify_modem(port, 0);\n"
                "\n"
                "\tspin_lock_irqsave(&port->port_lock, flags);\n"
                "\tcser->notify_modem = NULL;\n"
                "\tport->nbytes_from_host = port->nbytes_to_host = 0;\n"
                "\tport->nbytes_to_port_bridge = 0;\n"
                "\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\n"
                "\twake_up_interruptible(&port->read_wq);\n"
                "\twake_up(&port->open_wq);\n"
                "}\n",
            ),
            (
                "static void cdev_device_release(struct device *dev)\n"
                "{\n"
                "\tstruct f_cdev *port = container_of(dev, struct f_cdev, dev);\n"
                "\n"
                "\tpr_debug(\"Free cdev port(%d)\\n\", port->port_num);\n"
                "\tkfree(port);\n"
                "}\n",
                "static void cdev_device_release(struct device *dev)\n"
                "{\n"
                "\tstruct f_cdev *port = container_of(dev, struct f_cdev, dev);\n"
                "\n"
                "\tpr_debug(\"Free cdev port(%d)\\n\", port->port_num);\n"
                "\tif (port->fcdev_wq) {\n"
                "\t\tdestroy_workqueue(port->fcdev_wq);\n"
                "\t\tport->fcdev_wq = NULL;\n"
                "\t}\n"
                "\tkfree(port);\n"
                "}\n",
            ),
            (
                "\tret = ida_simple_get(&chardev_ida, 0, 0, GFP_KERNEL);\n"
                "\tif (ret >= NUM_INSTANCE) {\n"
                "\t\tida_simple_remove(&chardev_ida, ret);\n"
                "\t\tmutex_unlock(&chardev_ida_lock);\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto err_get_ida;\n"
                "\t}\n"
                "\n"
                "\tport->port_num = portno;\n"
                "\tport->minor = ret;\n"
                "\tmutex_unlock(&chardev_ida_lock);\n"
                "\n"
                "\tsnprintf(port->name, sizeof(port->name), \"%s%d\", DEVICE_NAME, portno);\n"
                "\tspin_lock_init(&port->port_lock);\n"
                "\n"
                "\tinit_waitqueue_head(&port->open_wq);\n"
                "\tinit_waitqueue_head(&port->read_wq);\n"
                "\tINIT_LIST_HEAD(&port->read_pool);\n"
                "\tINIT_LIST_HEAD(&port->read_queued);\n"
                "\tINIT_LIST_HEAD(&port->write_pool);\n"
                "\tINIT_LIST_HEAD(&port->write_pending);\n"
                "\n"
                "\tport->fcdev_wq = create_singlethread_workqueue(port->name);\n"
                "\tif (!port->fcdev_wq) {\n"
                "\t\tpr_err(\"Unable to create workqueue fcdev_wq for port:%s\\n\",\n"
                "\t\t\t\t\t\tport->name);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_get_ida;\n"
                "\t}\n"
                "\n"
                "\t/* create char device */\n"
                "\tcdev_init(&port->fcdev_cdev, &f_cdev_fops);\n"
                "\tdevice_initialize(&port->dev);\n"
                "\tport->dev.class = fcdev_classp;\n"
                "\tport->dev.parent = NULL;\n"
                "\tport->dev.release = cdev_device_release;\n"
                "\tport->dev.devt = MKDEV(major, port->minor);\n"
                "\tdev_set_name(&port->dev, port->name);\n"
                "\tret = cdev_device_add(&port->fcdev_cdev, &port->dev);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"Failed to add cdev for port(%s)\\n\", port->name);\n"
                "\t\tgoto err_cdev_add;\n"
                "\t}\n"
                "\n"
                "\tusb_cser_debugfs_init(port);\n"
                "\n"
                "\tpr_info(\"port_name:%s (%pK) portno:(%d)\\n\",\n"
                "\t\t\tport->name, port, port->port_num);\n"
                "\treturn port;\n"
                "\n"
                "err_cdev_add:\n"
                "\tdestroy_workqueue(port->fcdev_wq);\n"
                "err_get_ida:\n"
                "\tusb_cser_chardev_deinit();\n"
                "err_alloc_chardev:\n"
                "\tkfree(port);\n"
                "\n"
                "\treturn ERR_PTR(ret);\n"
                "}\n"
                "\n"
                "static void usb_cser_chardev_deinit(void)\n"
                "{\n"
                "\n"
                "\tif (ida_is_empty(&chardev_ida)) {\n"
                "\n"
                "\t\tif (major) {\n"
                "\t\t\tunregister_chrdev_region(MKDEV(major, 0), minors);\n"
                "\t\t\tmajor = minors = 0;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!IS_ERR_OR_NULL(fcdev_classp))\n"
                "\t\t\tclass_destroy(fcdev_classp);\n"
                "\t}\n"
                "}\n"
                "\n"
                "static int usb_cser_alloc_chardev_region(void)\n"
                "{\n"
                "\tint ret;\n"
                "\tdev_t dev;\n"
                "\n"
                "\tret = alloc_chrdev_region(&dev,\n"
                "\t\t\t       0,\n"
                "\t\t\t       NUM_INSTANCE,\n"
                "\t\t\t       MODULE_NAME);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"alloc_chrdev_region() failed ret:%i\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tmajor = MAJOR(dev);\n"
                "\tminors = NUM_INSTANCE;\n"
                "\n"
                "\tfcdev_classp = class_create(THIS_MODULE, MODULE_NAME);\n"
                "\tif (IS_ERR(fcdev_classp)) {\n"
                "\t\tpr_err(\"class_create() failed ENOMEM\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\tret = ida_simple_get(&chardev_ida, 0, NUM_INSTANCE, GFP_KERNEL);\n"
                "\tif (ret < 0) {\n"
                "\t\tusb_cser_chardev_deinit();\n"
                "\t\tmutex_unlock(&chardev_ida_lock);\n"
                "\t\tgoto err_alloc_chardev;\n"
                "\t}\n"
                "\n"
                "\tport->port_num = portno;\n"
                "\tport->minor = ret;\n"
                "\tmutex_unlock(&chardev_ida_lock);\n"
                "\n"
                "\tsnprintf(port->name, sizeof(port->name), \"%s%d\", DEVICE_NAME, portno);\n"
                "\tspin_lock_init(&port->port_lock);\n"
                "\n"
                "\tinit_waitqueue_head(&port->open_wq);\n"
                "\tinit_waitqueue_head(&port->read_wq);\n"
                "\tINIT_LIST_HEAD(&port->read_pool);\n"
                "\tINIT_LIST_HEAD(&port->read_queued);\n"
                "\tINIT_LIST_HEAD(&port->write_pool);\n"
                "\tINIT_LIST_HEAD(&port->write_pending);\n"
                "\n"
                "\tport->fcdev_wq = create_singlethread_workqueue(port->name);\n"
                "\tif (!port->fcdev_wq) {\n"
                "\t\tpr_err(\"Unable to create workqueue fcdev_wq for port:%s\\n\",\n"
                "\t\t\t\t\t\tport->name);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_put_ida;\n"
                "\t}\n"
                "\n"
                "\t/* create char device */\n"
                "\tcdev_init(&port->fcdev_cdev, &f_cdev_fops);\n"
                "\tdevice_initialize(&port->dev);\n"
                "\tport->dev.class = fcdev_classp;\n"
                "\tport->dev.parent = NULL;\n"
                "\tport->dev.release = cdev_device_release;\n"
                "\tport->dev.devt = MKDEV(major, port->minor);\n"
                "\tret = dev_set_name(&port->dev, \"%s\", port->name);\n"
                "\tif (ret)\n"
                "\t\tgoto err_cdev_add;\n"
                "\tret = cdev_device_add(&port->fcdev_cdev, &port->dev);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"Failed to add cdev for port(%s)\\n\", port->name);\n"
                "\t\tgoto err_cdev_add;\n"
                "\t}\n"
                "\n"
                "\tusb_cser_debugfs_init(port);\n"
                "\n"
                "\tpr_info(\"port_name:%s (%pK) portno:(%d)\\n\",\n"
                "\t\t\tport->name, port, port->port_num);\n"
                "\treturn port;\n"
                "\n"
                "err_cdev_add:\n"
                "\tmutex_lock(&chardev_ida_lock);\n"
                "\tida_simple_remove(&chardev_ida, port->minor);\n"
                "\tusb_cser_chardev_deinit();\n"
                "\tmutex_unlock(&chardev_ida_lock);\n"
                "\tput_device(&port->dev);\n"
                "\treturn ERR_PTR(ret);\n"
                "\n"
                "err_put_ida:\n"
                "\tmutex_lock(&chardev_ida_lock);\n"
                "\tida_simple_remove(&chardev_ida, port->minor);\n"
                "\tusb_cser_chardev_deinit();\n"
                "\tmutex_unlock(&chardev_ida_lock);\n"
                "err_alloc_chardev:\n"
                "\tkfree(port);\n"
                "\n"
                "\treturn ERR_PTR(ret);\n"
                "}\n"
                "\n"
                "static void usb_cser_chardev_deinit(void)\n"
                "{\n"
                "\n"
                "\tif (ida_is_empty(&chardev_ida)) {\n"
                "\n"
                "\t\tif (major) {\n"
                "\t\t\tunregister_chrdev_region(MKDEV(major, 0), minors);\n"
                "\t\t\tmajor = minors = 0;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!IS_ERR_OR_NULL(fcdev_classp)) {\n"
                "\t\t\tclass_destroy(fcdev_classp);\n"
                "\t\t\tfcdev_classp = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "}\n"
                "\n"
                "static int usb_cser_alloc_chardev_region(void)\n"
                "{\n"
                "\tint ret;\n"
                "\tdev_t dev;\n"
                "\n"
                "\tret = alloc_chrdev_region(&dev,\n"
                "\t\t\t       0,\n"
                "\t\t\t       NUM_INSTANCE,\n"
                "\t\t\t       MODULE_NAME);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"alloc_chrdev_region() failed ret:%i\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tmajor = MAJOR(dev);\n"
                "\tminors = NUM_INSTANCE;\n"
                "\n"
                "\tfcdev_classp = class_create(THIS_MODULE, MODULE_NAME);\n"
                "\tif (IS_ERR(fcdev_classp)) {\n"
                "\t\tpr_err(\"class_create() failed ENOMEM\\n\");\n"
                "\t\tret = PTR_ERR(fcdev_classp);\n"
                "\t\tfcdev_classp = NULL;\n"
                "\t\tunregister_chrdev_region(dev, NUM_INSTANCE);\n"
                "\t\tmajor = minors = 0;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\n"
                "\tret = scnprintf(page, temp, buf);\n"
                "\tkfree(buf);\n",
                "\tspin_unlock_irqrestore(&port->port_lock, flags);\n"
                "\n"
                "\tret = scnprintf(page, PAGE_SIZE, \"%s\", buf);\n"
                "\tkfree(buf);\n",
            ),
            (
                "\t*str = '\\0';\n"
                "\tstr++;\n"
                "\n"
                "\tret = kstrtou8(str, 0, &opts->port_num);\n",
                "\tstr++;\n"
                "\n"
                "\tret = kstrtou8(str, 0, &opts->port_num);\n",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/usb/gadget/function/f_accessory.c — sleep-in-hardirq/self-deadlock, HID OOB, leaks, NULL/clamp
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_accessory.c",
        "/* COS17_R5_F_ACCESSORY_FIX */",
        "f_accessory.c defer release_work, fix HID desc overflow, fi_acc/hid_driver/ep_in leaks, NULL acc_alloc, and read disconnect",
        [
            (
                "\t/* list of dead HID devices to unregister */\n"
                "\tstruct list_head\tdead_hid_list;\n"
                "};\n",
                "\t/* list of dead HID devices to unregister */\n"
                "\tstruct list_head\tdead_hid_list;\n"
                "\n"
                "\t/* deferred release work so put_acc_dev() is atomic-safe */\n"
                "\tstruct work_struct\trelease_work; /* COS17_R5_F_ACCESSORY_FIX */\n"
                "};\n",
            ),
            (
                "static void __put_acc_dev(struct kref *kref)\n"
                "{\n"
                "\tstruct acc_dev_ref *ref = container_of(kref, struct acc_dev_ref, kref);\n"
                "\tstruct acc_dev *dev = ref->acc_dev;\n"
                "\n"
                "\t/* Cancel any async work */\n"
                "\tcancel_delayed_work_sync(&dev->start_work);\n"
                "\tcancel_work_sync(&dev->hid_work);\n"
                "\n"
                "\tref->acc_dev = NULL;\n"
                "\tkfree(dev);\n"
                "}\n",
                "static void acc_release_work(struct work_struct *work)\n"
                "{\n"
                "\tstruct acc_dev *dev = container_of(work, struct acc_dev, release_work);\n"
                "\tstruct acc_dev_ref *ref = dev->ref;\n"
                "\n"
                "\tcancel_delayed_work_sync(&dev->start_work);\n"
                "\tcancel_work_sync(&dev->hid_work);\n"
                "\n"
                "\tref->acc_dev = NULL;\n"
                "\tkfree(dev);\n"
                "}\n"
                "\n"
                "static void __put_acc_dev(struct kref *kref)\n"
                "{\n"
                "\tstruct acc_dev_ref *ref = container_of(kref, struct acc_dev_ref, kref);\n"
                "\tstruct acc_dev *dev = ref->acc_dev;\n"
                "\n"
                "\tschedule_work(&dev->release_work);\n"
                "}\n",
            ),
            (
                "\tif (req->status != 0) {\n"
                "\t\tpr_err(\"acc_complete_set_hid_report_desc, err %d\\n\",\n"
                "\t\t\treq->status);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(hid->report_desc + hid->report_desc_offset, req->buf, length);\n",
                "\tif (req->status != 0) {\n"
                "\t\tpr_err(\"acc_complete_set_hid_report_desc, err %d\\n\",\n"
                "\t\t\treq->status);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (length < 0 || hid->report_desc_offset > hid->report_desc_len ||\n"
                "\t    length > hid->report_desc_len - hid->report_desc_offset) {\n"
                "\t\tpr_err(\"acc_complete_set_hid_report_desc: overflow (%d + %d > %d)\\n\",\n"
                "\t\t\thid->report_desc_offset, length, hid->report_desc_len);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(hid->report_desc + hid->report_desc_offset, req->buf, length);\n",
            ),
            (
                "\tret = wait_event_interruptible(dev->read_wq, dev->online);\n"
                "\tif (ret < 0) {\n"
                "\t\tr = ret;\n"
                "\t\tgoto done;\n"
                "\t}\n",
                "\tret = wait_event_interruptible(dev->read_wq,\n"
                "\t\t\t\t       dev->online || dev->disconnected);\n"
                "\tif (ret < 0) {\n"
                "\t\tr = ret;\n"
                "\t\tgoto done;\n"
                "\t}\n"
                "\tif (!dev->online) {\n"
                "\t\tr = -ENODEV;\n"
                "\t\tgoto done;\n"
                "\t}\n",
            ),
            (
                "\t\tif (b_request == ACCESSORY_GET_PROTOCOL) {\n"
                "\t\t\t*((u16 *)cdev->req->buf) = PROTOCOL_VERSION;\n"
                "\t\t\tvalue = sizeof(u16);\n",
                "\t\tif (b_request == ACCESSORY_GET_PROTOCOL) {\n"
                "\t\t\t*((u16 *)cdev->req->buf) = PROTOCOL_VERSION;\n"
                "\t\t\tvalue = min_t(u16, w_length, sizeof(u16));\n",
            ),
            (
                "\t/* allocate interface ID(s) */\n"
                "\tid = usb_interface_id(c, f);\n"
                "\tif (id < 0)\n"
                "\t\treturn id;\n"
                "\tacc_interface_desc.bInterfaceNumber = id;\n"
                "\n"
                "\t/* allocate endpoints */\n"
                "\tret = create_bulk_endpoints(dev, &acc_fullspeed_in_desc,\n"
                "\t\t\t&acc_fullspeed_out_desc);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n",
                "\t/* allocate interface ID(s) */\n"
                "\tid = usb_interface_id(c, f);\n"
                "\tif (id < 0) {\n"
                "\t\thid_unregister_driver(&acc_hid_driver);\n"
                "\t\treturn id;\n"
                "\t}\n"
                "\tacc_interface_desc.bInterfaceNumber = id;\n"
                "\n"
                "\t/* allocate endpoints */\n"
                "\tret = create_bulk_endpoints(dev, &acc_fullspeed_in_desc,\n"
                "\t\t\t&acc_fullspeed_out_desc);\n"
                "\tif (ret) {\n"
                "\t\thid_unregister_driver(&acc_hid_driver);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "static void acc_start_work(struct work_struct *data)\n"
                "{\n"
                "\tchar *envp[2] = { \"ACCESSORY=START\", NULL };\n"
                "\n"
                "\tkobject_uevent_env(&acc_device.this_device->kobj, KOBJ_CHANGE, envp);\n"
                "}\n",
                "static void acc_start_work(struct work_struct *data)\n"
                "{\n"
                "\tchar *envp[2] = { \"ACCESSORY=START\", NULL };\n"
                "\n"
                "\tif (acc_device.this_device)\n"
                "\t\tkobject_uevent_env(&acc_device.this_device->kobj,\n"
                "\t\t\t\t   KOBJ_CHANGE, envp);\n"
                "}\n",
            ),
            (
                "\tret = config_ep_by_speed(cdev->gadget, f, dev->ep_out);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n",
                "\tret = config_ep_by_speed(cdev->gadget, f, dev->ep_out);\n"
                "\tif (ret) {\n"
                "\t\tusb_ep_disable(dev->ep_in);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tINIT_DELAYED_WORK(&dev->start_work, acc_start_work);\n"
                "\tINIT_WORK(&dev->hid_work, acc_hid_work);\n"
                "\n"
                "\tdev->ref = ref;\n",
                "\tINIT_DELAYED_WORK(&dev->start_work, acc_start_work);\n"
                "\tINIT_WORK(&dev->hid_work, acc_hid_work);\n"
                "\tINIT_WORK(&dev->release_work, acc_release_work);\n"
                "\n"
                "\tdev->ref = ref;\n",
            ),
            (
                "static void acc_cleanup(void)\n"
                "{\n"
                "\tstruct acc_dev *dev = get_acc_dev();\n"
                "\n"
                "\tmisc_deregister(&acc_device);\n"
                "\tput_acc_dev(dev);\n"
                "\tput_acc_dev(dev); /* Pairs with kref_init() in acc_setup() */\n"
                "}\n",
                "static void acc_cleanup(void)\n"
                "{\n"
                "\tstruct acc_dev *dev = get_acc_dev();\n"
                "\n"
                "\tif (!dev)\n"
                "\t\treturn;\n"
                "\n"
                "\tcancel_delayed_work_sync(&dev->start_work);\n"
                "\tmisc_deregister(&acc_device);\n"
                "\tacc_device.this_device = NULL;\n"
                "\tput_acc_dev(dev);\n"
                "\tput_acc_dev(dev); /* Pairs with kref_init() in acc_setup() */\n"
                "}\n",
            ),
            (
                "static void acc_free_inst(struct usb_function_instance *fi)\n"
                "{\n"
                "\tstruct acc_instance *fi_acc;\n"
                "\n"
                "\tfi_acc = to_fi_acc(fi);\n"
                "\tkfree(fi_acc->name);\n"
                "\tacc_cleanup();\n"
                "}\n",
                "static void acc_free_inst(struct usb_function_instance *fi)\n"
                "{\n"
                "\tstruct acc_instance *fi_acc;\n"
                "\n"
                "\tfi_acc = to_fi_acc(fi);\n"
                "\tkfree(fi_acc->name);\n"
                "\tacc_cleanup();\n"
                "\tkfree(fi_acc);\n"
                "}\n",
            ),
            (
                "static struct usb_function *acc_alloc(struct usb_function_instance *fi)\n"
                "{\n"
                "\tstruct acc_dev *dev = get_acc_dev();\n"
                "\n"
                "\tdev->function.name = \"accessory\";\n",
                "static struct usb_function *acc_alloc(struct usb_function_instance *fi)\n"
                "{\n"
                "\tstruct acc_dev *dev = get_acc_dev();\n"
                "\n"
                "\tif (!dev)\n"
                "\t\treturn ERR_PTR(-ENODEV);\n"
                "\n"
                "\tdev->function.name = \"accessory\";\n",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/usb/gadget/function/f_audio_source.c — sleep-in-spinlock, sysfs race, leaks, guards
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_audio_source.c",
        "/* COS17_R5_F_AUDIO_SOURCE_FIX */",
        "f_audio_source.c fix pm_qos sleep-in-spinlock, sysfs NULL race, fi_audio/card/req leaks, and EP/complete guards",
        [
            (
                "\tif (!audio->buffer_start || req->status)\n"
                "\t\treturn;\n"
                "\n"
                "\taudio->period_offset += req->actual;\n"
                "\tif (audio->period_offset >= audio->period) {\n",
                "\tif (!audio->buffer_start || req->status || !audio->substream) /* COS17_R5_F_AUDIO_SOURCE_FIX */\n"
                "\t\treturn;\n"
                "\n"
                "\taudio->period_offset += req->actual;\n"
                "\tif (audio->period > 0 && audio->period_offset >= audio->period) {\n",
            ),
            (
                "\t\t\tbuf[2] = (u8)(SAMPLE_RATE >> 16);\n"
                "\t\t\tvalue = 3;\n",
                "\t\t\tbuf[2] = (u8)(SAMPLE_RATE >> 16);\n"
                "\t\t\tvalue = min_t(int, len, 3);\n",
            ),
            (
                "\tusb_ep_enable(audio->in_ep);\n"
                "\treturn 0;\n"
                "}\n",
                "\treturn usb_ep_enable(audio->in_ep);\n"
                "}\n",
            ),
            (
                "\tfor (i = 0, status = 0; i < IN_EP_REQ_COUNT && status == 0; i++) {\n"
                "\t\treq = audio_request_new(ep, IN_EP_MAX_PACKET_SIZE);\n"
                "\t\tif (req) {\n"
                "\t\t\treq->context = audio;\n"
                "\t\t\treq->complete = audio_data_complete;\n"
                "\t\t\taudio_req_put(audio, req);\n"
                "\t\t} else\n"
                "\t\t\tstatus = -ENOMEM;\n"
                "\t}\n"
                "\n"
                "fail:\n"
                "\treturn status;\n"
                "}\n",
                "\tfor (i = 0, status = 0; i < IN_EP_REQ_COUNT && status == 0; i++) {\n"
                "\t\treq = audio_request_new(ep, IN_EP_MAX_PACKET_SIZE);\n"
                "\t\tif (req) {\n"
                "\t\t\treq->context = audio;\n"
                "\t\t\treq->complete = audio_data_complete;\n"
                "\t\t\taudio_req_put(audio, req);\n"
                "\t\t} else\n"
                "\t\t\tstatus = -ENOMEM;\n"
                "\t}\n"
                "\tif (status)\n"
                "\t\tgoto fail;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "fail:\n"
                "\tif (audio->in_ep) {\n"
                "\t\twhile ((req = audio_req_get(audio)))\n"
                "\t\t\taudio_request_free(req, audio->in_ep);\n"
                "\t\taudio->in_ep = NULL;\n"
                "\t}\n"
                "\tif (audio->card) {\n"
                "\t\tsnd_card_free(audio->card);\n"
                "\t\taudio->card = NULL;\n"
                "\t\taudio->pcm = NULL;\n"
                "\t}\n"
                "\treturn status;\n"
                "}\n",
            ),
            (
                "\tsnd_card_free_when_closed(audio->card);\n"
                "\taudio->card = NULL;\n",
                "\tif (audio->card)\n"
                "\t\tsnd_card_free_when_closed(audio->card);\n"
                "\taudio->card = NULL;\n",
            ),
            (
                "\tspin_lock_irqsave(&audio->lock, flags);\n"
                "\n"
                "\t/* Remove the QoS request */\n"
                "\tpm_qos_remove_request(&audio->pm_qos);\n"
                "\n"
                "\taudio->substream = NULL;\n"
                "\tspin_unlock_irqrestore(&audio->lock, flags);\n",
                "\tspin_lock_irqsave(&audio->lock, flags);\n"
                "\taudio->substream = NULL;\n"
                "\tspin_unlock_irqrestore(&audio->lock, flags);\n"
                "\n"
                "\t/* Remove the QoS request */\n"
                "\tpm_qos_remove_request(&audio->pm_qos);\n",
            ),
            (
                "register_fail:\n"
                "pcm_fail:\n"
                "\tsnd_card_free(audio->card);\n"
                "\treturn err;\n",
                "register_fail:\n"
                "pcm_fail:\n"
                "\taudio->pcm = NULL;\n"
                "\tsnd_card_free(card);\n"
                "\treturn err;\n",
            ),
            (
                "static void audio_source_free_inst(struct usb_function_instance *fi)\n"
                "{\n"
                "\tstruct audio_source_instance *fi_audio;\n"
                "\n"
                "\tfi_audio = to_fi_audio_source(fi);\n"
                "\tdevice_destroy(fi_audio->audio_device->class,\n"
                "\t\t\tfi_audio->audio_device->devt);\n"
                "\tkfree(fi_audio->name);\n"
                "\tkfree(fi_audio->config);\n"
                "}\n",
                "static void audio_source_free_inst(struct usb_function_instance *fi)\n"
                "{\n"
                "\tstruct audio_source_instance *fi_audio;\n"
                "\n"
                "\tfi_audio = to_fi_audio_source(fi);\n"
                "\tif (fi_audio->audio_device) {\n"
                "\t\tdevice_destroy(fi_audio->audio_device->class,\n"
                "\t\t\t       fi_audio->audio_device->devt);\n"
                "\t\tfi_audio->audio_device = NULL;\n"
                "\t}\n"
                "\tif (_audio_dev.config == fi_audio->config)\n"
                "\t\t_audio_dev.config = NULL;\n"
                "\tkfree(fi_audio->name);\n"
                "\tkfree(fi_audio->config);\n"
                "\tkfree(fi_audio);\n"
                "}\n",
            ),
            (
                "\tstruct audio_source_instance *fi_audio = dev_get_drvdata(dev);\n"
                "\tstruct audio_source_config *config = fi_audio->config;\n"
                "\n"
                "\t/* print PCM card and device numbers */\n"
                "\treturn sprintf(buf, \"%d %d\\n\", config->card, config->device);\n",
                "\tstruct audio_source_instance *fi_audio = dev_get_drvdata(dev);\n"
                "\tstruct audio_source_config *config;\n"
                "\n"
                "\tif (!fi_audio || !fi_audio->config)\n"
                "\t\treturn sprintf(buf, \"-1 -1\\n\");\n"
                "\tconfig = fi_audio->config;\n"
                "\n"
                "\t/* print PCM card and device numbers */\n"
                "\treturn sprintf(buf, \"%d %d\\n\", config->card, config->device);\n",
            ),
            (
                "\tfi_audio->audio_device = dev;\n"
                "\n"
                "\tattrs = audio_source_function_attributes;\n"
                "\tif (attrs) {\n"
                "\t\twhile ((attr = *attrs++) && !err)\n"
                "\t\t\terr = device_create_file(dev, attr);\n"
                "\t\tif (err) {\n"
                "\t\t\terr_ptr = ERR_PTR(-EINVAL);\n"
                "\t\t\tgoto fail_device;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tdev_set_drvdata(dev, fi_audio);\n"
                "\t_audio_dev.config = fi_audio->config;\n",
                "\tfi_audio->audio_device = dev;\n"
                "\tdev_set_drvdata(dev, fi_audio);\n"
                "\n"
                "\tattrs = audio_source_function_attributes;\n"
                "\tif (attrs) {\n"
                "\t\twhile ((attr = *attrs++) && !err)\n"
                "\t\t\terr = device_create_file(dev, attr);\n"
                "\t\tif (err) {\n"
                "\t\t\terr_ptr = ERR_PTR(-EINVAL);\n"
                "\t\t\tgoto fail_device;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t_audio_dev.config = fi_audio->config;\n",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/usb/gadget/function/f_gsi.c — preserves COS17_R2_FGSI_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_gsi.c",
        "/* COS17_R5_F_GSI_FIX */",
        "f_gsi.c fix ctrl release UAF, RNDIS bounds/NULL, fmtstr, bind/unbind/inst_clean/fgsi_init leaks, and MAC OOB",
        [
            (
                "\tinst_cur->opts->gsi->c_port.is_open = false;\n"
                "\tgsi = inst_cur->opts->gsi;\n"
                "\tmutex_unlock(&inst_cur->gsi_lock);\n"
                "\n"
                "\tlog_event_dbg(\"close ctrl dev %s\\n\",\n"
                "\t\t\tinst_cur->opts->gsi->c_port.name);\n",
                "\tinst_cur->opts->gsi->c_port.is_open = false; /* COS17_R5_F_GSI_FIX */\n"
                "\tgsi = inst_cur->opts->gsi;\n"
                "\tlog_event_dbg(\"close ctrl dev %s\\n\", gsi->c_port.name);\n"
                "\tmutex_unlock(&inst_cur->gsi_lock);\n",
            ),
            (
                "\tgsi->c_port.uevent_wq = alloc_workqueue(gsi->c_port.name,\n"
                "\t\t\t\t\t\tWQ_UNBOUND | WQ_MEM_RECLAIM |\n"
                "\t\t\t\t\t\tWQ_FREEZABLE, 1);\n"
                "\n"
                "\tminor = ida_simple_get(&gsi_ida, 0, MAX_CDEV_INSTANCES, GFP_KERNEL);\n"
                "\tif (minor < 0) {\n"
                "\t\tpr_err(\"%s: No more minor numbers left! rc:%d\\n\", __func__,\n"
                "\t\t\t\tminor);\n"
                "\t\treturn minor;\n"
                "\t}\n",
                "\tgsi->c_port.uevent_wq = alloc_workqueue(\"%s\",\n"
                "\t\t\t\t\t\tWQ_UNBOUND | WQ_MEM_RECLAIM |\n"
                "\t\t\t\t\t\tWQ_FREEZABLE, 1, gsi->c_port.name);\n"
                "\tif (!gsi->c_port.uevent_wq)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tminor = ida_simple_get(&gsi_ida, 0, MAX_CDEV_INSTANCES, GFP_KERNEL);\n"
                "\tif (minor < 0) {\n"
                "\t\tpr_err(\"%s: No more minor numbers left! rc:%d\\n\", __func__,\n"
                "\t\t\t\tminor);\n"
                "\t\tdestroy_workqueue(gsi->c_port.uevent_wq);\n"
                "\t\tgsi->c_port.uevent_wq = NULL;\n"
                "\t\treturn minor;\n"
                "\t}\n",
            ),
            (
                "\tdev = device_create(gsi_class, NULL, MKDEV(major, minor), &gsi->c_port,\n"
                "\t\t\tgsi->c_port.name);\n",
                "\tdev = device_create(gsi_class, NULL, MKDEV(major, minor), &gsi->c_port,\n"
                "\t\t\t\"%s\", gsi->c_port.name);\n",
            ),
            (
                "err_create_dev:\n"
                "\tcdev_del(&gsi->c_port.cdev);\n"
                "err_cdev_add:\n"
                "\tida_simple_remove(&gsi_ida, minor);\n"
                "\treturn ret;\n",
                "err_create_dev:\n"
                "\tcdev_del(&gsi->c_port.cdev);\n"
                "err_cdev_add:\n"
                "\tida_simple_remove(&gsi_ida, minor);\n"
                "\tdestroy_workqueue(gsi->c_port.uevent_wq);\n"
                "\tgsi->c_port.uevent_wq = NULL;\n"
                "\treturn ret;\n",
            ),
            (
                "\tif (!req->buf || !gsi->params)\n"
                "\t\treturn;\n"
                "\n"
                "\tMsgType = get_unaligned_le32((__le32 *)req->buf);\n"
                "\n"
                "\t/* intercept halt message to perform flow control */\n"
                "\tif (MsgType == RNDIS_MSG_HALT) {\n"
                "\t\tlog_event_dbg(\"RNDIS_MSG_HALT, state:%d\\n\",\n"
                "\t\t\t\tgsi->params->state);\n"
                "\t\tif (gsi->params->state == RNDIS_DATA_INITIALIZED)\n"
                "\t\t\tgsi_rndis_flow_ctrl_enable(true, gsi->params);\n"
                "\t\tgsi->params->state = RNDIS_UNINITIALIZED;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tstatus = rndis_msg_parser(gsi->params, (u8 *) req->buf);\n"
                "\tif (status < 0)\n"
                "\t\tlog_event_err(\"RNDIS command error %d, %d/%d\",\n"
                "\t\t\tstatus, req->actual, req->length);\n"
                "\n"
                "\tif (MsgType == RNDIS_MSG_INIT) {\n"
                "\t\trndis_init_msg_type *buf = (rndis_init_msg_type *)req->buf;\n"
                "\n"
                "\t\tlog_event_dbg(\"RNDIS host major:%d minor:%d version\\n\",\n"
                "\t\t\t\tle32_to_cpu(buf->MajorVersion),\n"
                "\t\t\t\tle32_to_cpu(buf->MinorVersion));\n"
                "\n"
                "\t\t/* honor host dl aggr size */\n"
                "\t\tgsi->d_port.in_aggr_size = le32_to_cpu(buf->MaxTransferSize);\n"
                "\t\tlog_event_dbg(\"RNDIS host DL MaxTransferSize:%d\\n\",\n"
                "\t\t\t\tle32_to_cpu(buf->MaxTransferSize));\n"
                "\t} else if (MsgType == RNDIS_MSG_SET) {\n"
                "\t\trndis_set_msg_type *buf = (rndis_set_msg_type *)req->buf;\n"
                "\n"
                "\t\tif (le32_to_cpu(buf->OID) ==\n"
                "\t\t\t\tRNDIS_OID_GEN_CURRENT_PACKET_FILTER)\n"
                "\t\t\tgsi_rndis_flow_ctrl_enable(!(*gsi->params->filter),\n"
                "\t\t\t\t\tgsi->params);\n"
                "\t}\n",
                "\tif (req->status != 0 || !req->buf || !gsi->params ||\n"
                "\t    req->actual < sizeof(u32)) {\n"
                "\t\tcdev->setup_pending = false;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tMsgType = get_unaligned_le32((__le32 *)req->buf);\n"
                "\n"
                "\t/* intercept halt message to perform flow control */\n"
                "\tif (MsgType == RNDIS_MSG_HALT) {\n"
                "\t\tlog_event_dbg(\"RNDIS_MSG_HALT, state:%d\\n\",\n"
                "\t\t\t\tgsi->params->state);\n"
                "\t\tif (gsi->params->state == RNDIS_DATA_INITIALIZED)\n"
                "\t\t\tgsi_rndis_flow_ctrl_enable(true, gsi->params);\n"
                "\t\tgsi->params->state = RNDIS_UNINITIALIZED;\n"
                "\t\tcdev->setup_pending = false;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tstatus = rndis_msg_parser(gsi->params, (u8 *) req->buf);\n"
                "\tif (status < 0)\n"
                "\t\tlog_event_err(\"RNDIS command error %d, %d/%d\",\n"
                "\t\t\tstatus, req->actual, req->length);\n"
                "\n"
                "\tif (MsgType == RNDIS_MSG_INIT &&\n"
                "\t    req->actual >= sizeof(rndis_init_msg_type)) {\n"
                "\t\trndis_init_msg_type *buf = (rndis_init_msg_type *)req->buf;\n"
                "\n"
                "\t\tlog_event_dbg(\"RNDIS host major:%d minor:%d version\\n\",\n"
                "\t\t\t\tle32_to_cpu(buf->MajorVersion),\n"
                "\t\t\t\tle32_to_cpu(buf->MinorVersion));\n"
                "\n"
                "\t\t/* honor host dl aggr size */\n"
                "\t\tgsi->d_port.in_aggr_size = le32_to_cpu(buf->MaxTransferSize);\n"
                "\t\tlog_event_dbg(\"RNDIS host DL MaxTransferSize:%d\\n\",\n"
                "\t\t\t\tle32_to_cpu(buf->MaxTransferSize));\n"
                "\t} else if (MsgType == RNDIS_MSG_SET &&\n"
                "\t\t   req->actual >= sizeof(rndis_set_msg_type)) {\n"
                "\t\trndis_set_msg_type *buf = (rndis_set_msg_type *)req->buf;\n"
                "\n"
                "\t\tif (le32_to_cpu(buf->OID) ==\n"
                "\t\t\t\tRNDIS_OID_GEN_CURRENT_PACKET_FILTER &&\n"
                "\t\t    gsi->params->filter)\n"
                "\t\t\tgsi_rndis_flow_ctrl_enable(!(*gsi->params->filter),\n"
                "\t\t\t\t\tgsi->params);\n"
                "\t}\n",
            ),
            (
                "\t\t\tmemcpy(req->buf, buf, n);\n"
                "\t\t\trndis_free_response(gsi->params, buf);\n"
                "\t\t\tvalue = n;\n",
                "\t\t\tvalue = min_t(u32, w_length, min_t(u32, n, USB_COMP_EP0_BUFSIZ));\n"
                "\t\t\tmemcpy(req->buf, buf, value);\n"
                "\t\t\trndis_free_response(gsi->params, buf);\n",
            ),
            (
                "notify_ep_disable:\n"
                "\tif (gsi->c_port.notify && gsi->c_port.notify->driver_data)\n"
                "\t\tusb_ep_disable(gsi->c_port.notify);\n",
                "notify_ep_disable:\n"
                "\tif (gsi->c_port.notify && gsi->c_port.notify->driver_data) {\n"
                "\t\tusb_ep_disable(gsi->c_port.notify);\n"
                "\t\tgsi->c_port.notify->driver_data = NULL;\n"
                "\t}\n",
            ),
            (
                "\tif (gsi->c_port.notify_req) {\n"
                "\t\tkfree(gsi->c_port.notify_req->buf);\n"
                "\t\tusb_ep_free_request(gsi->c_port.notify, gsi->c_port.notify_req);\n"
                "\t}\n",
                "\tif (gsi->c_port.notify_req) {\n"
                "\t\tkfree(gsi->c_port.notify_req->buf);\n"
                "\t\tusb_ep_free_request(gsi->c_port.notify, gsi->c_port.notify_req);\n"
                "\t\tgsi->c_port.notify_req = NULL;\n"
                "\t}\n",
            ),
            (
                "\t\tfor (i = 0; i < ETH_ALEN; i++) {\n"
                "\t\t\tunsigned char num;\n"
                "\n"
                "\t\t\tif ((*str == '.') || (*str == ':'))\n"
                "\t\t\t\tstr++;\n"
                "\t\t\tnum = hex_to_bin(*str++) << 4;\n"
                "\t\t\tnum |= hex_to_bin(*str++);\n"
                "\t\t\tdev_addr[i] = num;\n"
                "\t\t}\n"
                "\t\tif (is_valid_ether_addr(dev_addr))\n"
                "\t\t\treturn;\n"
                "\t}\n"
                "\trandom_ether_addr(dev_addr);\n",
                "\t\tfor (i = 0; i < ETH_ALEN; i++) {\n"
                "\t\t\tint hi, lo;\n"
                "\n"
                "\t\t\tif ((*str == '.') || (*str == ':'))\n"
                "\t\t\t\tstr++;\n"
                "\t\t\tif (!str[0] || !str[1])\n"
                "\t\t\t\tgoto rand_addr;\n"
                "\t\t\thi = hex_to_bin(*str++);\n"
                "\t\t\tlo = hex_to_bin(*str++);\n"
                "\t\t\tif (hi < 0 || lo < 0)\n"
                "\t\t\t\tgoto rand_addr;\n"
                "\t\t\tdev_addr[i] = (hi << 4) | lo;\n"
                "\t\t}\n"
                "\t\tif (is_valid_ether_addr(dev_addr))\n"
                "\t\t\treturn;\n"
                "\t}\n"
                "rand_addr:\n"
                "\trandom_ether_addr(dev_addr);\n",
            ),
            (
                "\t\tif (status <= 0) {\n"
                "\t\t\tlog_event_err(\"%s: ipa ready wait failed %d\", __func__, status);\n"
                "\t\t\tif (!status)\n"
                "\t\t\t\tstatus = -ETIMEDOUT;\n"
                "\t\t\tgoto dereg_rndis;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tgsi->d_port.ipa_usb_notify_cb = ipa_usb_notify_cb;\n"
                "\tstatus = ipa_usb_init_teth_prot(gsi->prot_id,\n"
                "\t\t&gsi->d_port.ipa_init_params, gsi->d_port.ipa_usb_notify_cb,\n"
                "\t\tgsi);\n"
                "\tif (status) {\n"
                "\t\tlog_event_err(\"%s: failed to init teth prot(%d) with err:%d\",\n"
                "\t\t\t\t\t__func__, gsi->prot_id, status);\n"
                "\t\tgoto dereg_rndis;\n"
                "\t}\n",
                "\t\tif (status <= 0) {\n"
                "\t\t\tlog_event_err(\"%s: ipa ready wait failed %d\", __func__, status);\n"
                "\t\t\tif (!status)\n"
                "\t\t\t\tstatus = -ETIMEDOUT;\n"
                "\t\t\tgoto free_bind_params;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tgsi->d_port.ipa_usb_notify_cb = ipa_usb_notify_cb;\n"
                "\tstatus = ipa_usb_init_teth_prot(gsi->prot_id,\n"
                "\t\t&gsi->d_port.ipa_init_params, gsi->d_port.ipa_usb_notify_cb,\n"
                "\t\tgsi);\n"
                "\tif (status) {\n"
                "\t\tlog_event_err(\"%s: failed to init teth prot(%d) with err:%d\",\n"
                "\t\t\t\t\t__func__, gsi->prot_id, status);\n"
                "\t\tgoto free_bind_params;\n"
                "\t}\n",
            ),
            (
                "dereg_rndis:\n"
                "\trndis_deregister(gsi->params);\n"
                "\tkfree(f->os_desc_table);\n"
                "\tf->os_desc_table = NULL;\n"
                "fail:\n"
                "\treturn status;\n"
                "}\n",
                "free_bind_params:\n"
                "\tusb_free_all_descriptors(f);\n"
                "\tif (gsi->c_port.notify && gsi->c_port.notify_req) {\n"
                "\t\tkfree(gsi->c_port.notify_req->buf);\n"
                "\t\tusb_ep_free_request(gsi->c_port.notify, gsi->c_port.notify_req);\n"
                "\t\tgsi->c_port.notify_req = NULL;\n"
                "\t}\n"
                "dereg_rndis:\n"
                "\tif (gsi->params) {\n"
                "\t\trndis_deregister(gsi->params);\n"
                "\t\tgsi->params = NULL;\n"
                "\t}\n"
                "\tkfree(f->os_desc_table);\n"
                "\tf->os_desc_table = NULL;\n"
                "\tf->os_desc_n = 0;\n"
                "fail:\n"
                "\treturn status;\n"
                "}\n",
            ),
            (
                "\tif (gsi->prot_id == IPA_USB_RNDIS) {\n"
                "\t\tgsi->d_port.sm_state = STATE_UNINITIALIZED;\n"
                "\t\trndis_deregister(gsi->params);\n"
                "\t}\n"
                "\n"
                "\tif (gsi->prot_id == IPA_USB_MBIM) {\n"
                "\t\tkfree(f->os_desc_table);\n"
                "\t\tf->os_desc_table = NULL;\n"
                "\t\tf->os_desc_n = 0;\n"
                "\t}\n"
                "\n"
                "\tusb_free_all_descriptors(f);\n"
                "\n"
                "\tif (gsi->c_port.notify) {\n"
                "\t\tkfree(gsi->c_port.notify_req->buf);\n"
                "\t\tusb_ep_free_request(gsi->c_port.notify, gsi->c_port.notify_req);\n"
                "\t}\n",
                "\tif (gsi->prot_id == IPA_USB_RNDIS) {\n"
                "\t\tgsi->d_port.sm_state = STATE_UNINITIALIZED;\n"
                "\t\tif (gsi->params) {\n"
                "\t\t\trndis_deregister(gsi->params);\n"
                "\t\t\tgsi->params = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (gsi->prot_id == IPA_USB_MBIM) {\n"
                "\t\tkfree(f->os_desc_table);\n"
                "\t\tf->os_desc_table = NULL;\n"
                "\t\tf->os_desc_n = 0;\n"
                "\t}\n"
                "\n"
                "\tusb_free_all_descriptors(f);\n"
                "\n"
                "\tif (gsi->c_port.notify && gsi->c_port.notify_req) {\n"
                "\t\tkfree(gsi->c_port.notify_req->buf);\n"
                "\t\tusb_ep_free_request(gsi->c_port.notify, gsi->c_port.notify_req);\n"
                "\t\tgsi->c_port.notify_req = NULL;\n"
                "\t}\n",
            ),
            (
                "\tgsi = opts->gsi;\n"
                "\tlog_event_dbg(\"%s: releasing %s instance\\n\",\n"
                "\t\t\t__func__, gsi->function.name);\n"
                "\tusb_put_function_instance(&opts->func_inst);\n",
                "\tgsi = opts->gsi;\n"
                "\tif (gsi)\n"
                "\t\tlog_event_dbg(\"%s: releasing %s instance\\n\",\n"
                "\t\t\t\t__func__, gsi->function.name);\n"
                "\tusb_put_function_instance(&opts->func_inst);\n",
            ),
            (
                "\tret = scnprintf(page, len, buf);\n",
                "\tret = scnprintf(page, PAGE_SIZE, \"%s\", buf);\n",
            ),
            (
                "static void gsi_inst_clean(struct gsi_opts *opts)\n"
                "{\n"
                "\tif (!opts)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (opts->gsi->c_port.cdev.dev) {\n"
                "\t\tstruct cdev *cdev = &opts->gsi->c_port.cdev;\n"
                "\t\tstruct f_gsi *gsi = opts->gsi;\n"
                "\t\tint minor = MINOR(cdev->dev);\n"
                "\n"
                "\t\tif (gsi->c_port.dev)\n"
                "\t\t\tdev_set_drvdata(gsi->c_port.dev, NULL);\n"
                "\n"
                "\t\tif (gsi->c_port.uevent_wq) {\n"
                "\t\t\tcancel_work_sync(&gsi->c_port.uevent_work);\n"
                "\t\t\tdestroy_workqueue(gsi->c_port.uevent_wq);\n"
                "\t\t\tgsi->c_port.uevent_wq = NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tdevice_destroy(gsi_class, cdev->dev);\n"
                "\t\tcdev_del(cdev);\n"
                "\t\tcdev->dev = 0;\n"
                "\t\tgsi->c_port.dev = NULL;\n"
                "\t\tida_simple_remove(&gsi_ida, minor);\n"
                "\t}\n"
                "\n"
                "\tkfree(opts->gsi);\n"
                "\tkfree(opts);\n"
                "}\n",
                "static void gsi_inst_clean(struct gsi_opts *opts)\n"
                "{\n"
                "\tif (!opts)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (opts->gsi) {\n"
                "\t\tdel_timer_sync(&opts->gsi->gsi_rw_timer);\n"
                "\t\tif (opts->gsi->c_port.cdev.dev) {\n"
                "\t\t\tstruct cdev *cdev = &opts->gsi->c_port.cdev;\n"
                "\t\t\tstruct f_gsi *gsi = opts->gsi;\n"
                "\t\t\tint minor = MINOR(cdev->dev);\n"
                "\n"
                "\t\t\tif (gsi->c_port.dev)\n"
                "\t\t\t\tdev_set_drvdata(gsi->c_port.dev, NULL);\n"
                "\n"
                "\t\t\t/* flush and destroy uevent workqueue */\n"
                "\t\t\tif (gsi->c_port.uevent_wq) {\n"
                "\t\t\t\tcancel_work_sync(&gsi->c_port.uevent_work);\n"
                "\t\t\t\tdestroy_workqueue(gsi->c_port.uevent_wq);\n"
                "\t\t\t\tgsi->c_port.uevent_wq = NULL;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tdevice_destroy(gsi_class, cdev->dev);\n"
                "\t\t\tcdev_del(cdev);\n"
                "\t\t\tcdev->dev = 0;\n"
                "\t\t\tgsi->c_port.dev = NULL;\n"
                "\t\t\tida_simple_remove(&gsi_ida, minor);\n"
                "\t\t}\n"
                "\t\tipc_log_context_destroy(opts->gsi->ipc_log_ctxt);\n"
                "\t\topts->gsi->ipc_log_ctxt = NULL;\n"
                "\t\tkfree(opts->gsi);\n"
                "\t\topts->gsi = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(opts->interf_group)) {\n"
                "\t\tkfree(opts->interf_group);\n"
                "\t\topts->interf_group = NULL;\n"
                "\t}\n"
                "\tkfree(opts);\n"
                "}\n",
            ),
            (
                "\t\topts->interf_group = usb_os_desc_prepare_interf_dir(\n"
                "\t\t\t\t\t\t&opts->func_inst.group, 1,\n"
                "\t\t\t\t\t\tdescs, names, THIS_MODULE);\n"
                "\t}\n",
                "\t\topts->interf_group = usb_os_desc_prepare_interf_dir(\n"
                "\t\t\t\t\t\t&opts->func_inst.group, 1,\n"
                "\t\t\t\t\t\tdescs, names, THIS_MODULE);\n"
                "\t\tif (IS_ERR(opts->interf_group)) {\n"
                "\t\t\tint err = PTR_ERR(opts->interf_group);\n"
                "\n"
                "\t\t\topts->interf_group = NULL;\n"
                "\t\t\treturn err;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (!opts || !opts->gsi)\n"
                "\t\treturn;\n",
                "\tif (!opts)\n"
                "\t\treturn;\n"
                "\tif (!opts->gsi) {\n"
                "\t\tgsi_inst_clean(opts);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tipc_log_context_destroy(opts->gsi->ipc_log_ctxt);\n"
                "\tif (opts && opts->interf_group)\n"
                "\t\tkfree(opts->interf_group);\n"
                "\t/* Clear instance status */\n"
                "\tgsi_inst_clean(opts);\n",
                "\t/* Clear instance status */\n"
                "\tgsi_inst_clean(opts);\n",
            ),
            (
                "\tgsi_class = class_create(THIS_MODULE, \"gsi_usb\");\n"
                "\tif (IS_ERR(gsi_class)) {\n"
                "\t\tret = PTR_ERR(gsi_class);\n"
                "\t\tgsi_class = NULL;\n"
                "\t\tpr_err(\"%s: class_create() failed:%d\\n\", __func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tgsi_class->dev_uevent = usb_gsi_uevent;\n"
                "\n"
                "\tret = alloc_chrdev_region(&dev, 0, MAX_CDEV_INSTANCES, \"gsi_usb\");\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: alloc_chrdev_region() failed:%d\\n\", __func__, ret);\n"
                "\t\tclass_destroy(gsi_class);\n"
                "\t\tgsi_class = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tmajor = MAJOR(dev);\n"
                "\n"
                "\tusb_gsi_debugfs_init();\n"
                "\treturn usb_function_register(&gsiusb_func);\n"
                "}\n"
                "module_init(fgsi_init);\n"
                "\n"
                "static void __exit fgsi_exit(void)\n"
                "{\n"
                "\tif (ipa_usb_wq)\n"
                "\t\tdestroy_workqueue(ipa_usb_wq);\n"
                "\tusb_function_unregister(&gsiusb_func);\n",
                "\tgsi_class = class_create(THIS_MODULE, \"gsi_usb\");\n"
                "\tif (IS_ERR(gsi_class)) {\n"
                "\t\tret = PTR_ERR(gsi_class);\n"
                "\t\tgsi_class = NULL;\n"
                "\t\tpr_err(\"%s: class_create() failed:%d\\n\", __func__, ret);\n"
                "\t\tdestroy_workqueue(ipa_usb_wq);\n"
                "\t\tipa_usb_wq = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tgsi_class->dev_uevent = usb_gsi_uevent;\n"
                "\n"
                "\tret = alloc_chrdev_region(&dev, 0, MAX_CDEV_INSTANCES, \"gsi_usb\");\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: alloc_chrdev_region() failed:%d\\n\", __func__, ret);\n"
                "\t\tclass_destroy(gsi_class);\n"
                "\t\tgsi_class = NULL;\n"
                "\t\tdestroy_workqueue(ipa_usb_wq);\n"
                "\t\tipa_usb_wq = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tmajor = MAJOR(dev);\n"
                "\n"
                "\tusb_gsi_debugfs_init();\n"
                "\tret = usb_function_register(&gsiusb_func);\n"
                "\tif (ret) {\n"
                "\t\tusb_gsi_debugfs_exit();\n"
                "\t\tunregister_chrdev_region(MKDEV(major, 0), MAX_CDEV_INSTANCES);\n"
                "\t\tmajor = 0;\n"
                "\t\tclass_destroy(gsi_class);\n"
                "\t\tgsi_class = NULL;\n"
                "\t\tdestroy_workqueue(ipa_usb_wq);\n"
                "\t\tipa_usb_wq = NULL;\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n"
                "module_init(fgsi_init);\n"
                "\n"
                "static void __exit fgsi_exit(void)\n"
                "{\n"
                "\tusb_function_unregister(&gsiusb_func);\n"
                "\tif (ipa_usb_wq) {\n"
                "\t\tdestroy_workqueue(ipa_usb_wq);\n"
                "\t\tipa_usb_wq = NULL;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/usb/gadget/function/rndis.c — resp_lock irqsave, OOB/overflow, NULLs, resp leak
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/rndis.c",
        "/* COS17_R5_RNDIS_FIX */",
        "rndis.c fix resp_lock IRQ deadlock, query/set/rm_hdr OOB & overflows, NULL filter/dev, and resp_queue leak",
        [
            (
                "\t\tif (params->vendorDescr) {\n"
                "\t\t\tlength = strlen(params->vendorDescr);\n"
                "\t\t\tmemcpy(outbuf, params->vendorDescr, length);\n"
                "\t\t} else {\n"
                "\t\t\toutbuf[0] = 0;\n"
                "\t\t}\n"
                "\t\tretval = 0;\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase RNDIS_OID_GEN_VENDOR_DRIVER_VERSION:\n"
                "\t\tpr_debug(\"%s: RNDIS_OID_GEN_VENDOR_DRIVER_VERSION\\n\", __func__);\n"
                "\t\t/* Created as LE */\n"
                "\t\t*outbuf = rndis_driver_version;\n"
                "\t\tretval = 0;\n"
                "\t\tbreak;\n"
                "\n"
                "\t/* mandatory */\n"
                "\tcase RNDIS_OID_GEN_CURRENT_PACKET_FILTER:\n"
                "\t\tpr_debug(\"%s: RNDIS_OID_GEN_CURRENT_PACKET_FILTER\\n\", __func__);\n"
                "\t\t*outbuf = cpu_to_le32(*params->filter);\n",
                "\t\tif (params->vendorDescr) { /* COS17_R5_RNDIS_FIX */\n"
                "\t\t\tlength = min_t(u32, strlen(params->vendorDescr),\n"
                "\t\t\t\t       sizeof(oid_supported_list));\n"
                "\t\t\tmemcpy(outbuf, params->vendorDescr, length);\n"
                "\t\t} else {\n"
                "\t\t\toutbuf[0] = 0;\n"
                "\t\t}\n"
                "\t\tretval = 0;\n"
                "\t\tbreak;\n"
                "\n"
                "\tcase RNDIS_OID_GEN_VENDOR_DRIVER_VERSION:\n"
                "\t\tpr_debug(\"%s: RNDIS_OID_GEN_VENDOR_DRIVER_VERSION\\n\", __func__);\n"
                "\t\t/* Created as LE */\n"
                "\t\t*outbuf = rndis_driver_version;\n"
                "\t\tretval = 0;\n"
                "\t\tbreak;\n"
                "\n"
                "\t/* mandatory */\n"
                "\tcase RNDIS_OID_GEN_CURRENT_PACKET_FILTER:\n"
                "\t\tpr_debug(\"%s: RNDIS_OID_GEN_CURRENT_PACKET_FILTER\\n\", __func__);\n"
                "\t\t*outbuf = params->filter ? cpu_to_le32(*params->filter) : 0;\n",
            ),
            (
                "\t\t*params->filter = (u16)get_unaligned_le32(buf);\n"
                "\t\tpr_debug(\"%s: RNDIS_OID_GEN_CURRENT_PACKET_FILTER %08x\\n\",\n"
                "\t\t\t__func__, *params->filter);\n",
                "\t\tif (buf_len < sizeof(u32) || !params->filter || !params->dev)\n"
                "\t\t\tbreak;\n"
                "\t\t*params->filter = (u16)get_unaligned_le32(buf);\n"
                "\t\tpr_debug(\"%s: RNDIS_OID_GEN_CURRENT_PACKET_FILTER %08x\\n\",\n"
                "\t\t\t__func__, *params->filter);\n",
            ),
            (
                "\tif ((BufLength > RNDIS_MAX_TOTAL_SIZE) ||\n"
                "\t    (BufOffset > RNDIS_MAX_TOTAL_SIZE) ||\n"
                "\t    (BufOffset + 8 >= RNDIS_MAX_TOTAL_SIZE))\n"
                "\t\t    return -EINVAL;\n",
                "\tif ((BufLength > RNDIS_MAX_TOTAL_SIZE) ||\n"
                "\t    (BufOffset > RNDIS_MAX_TOTAL_SIZE - 8) ||\n"
                "\t    (BufLength > RNDIS_MAX_TOTAL_SIZE - 8 - BufOffset))\n"
                "\t\t    return -EINVAL;\n",
            ),
            (
                "\tkfree(params);\n"
                "\trndis_put_nr(i);\n",
                "\trndis_uninit(params);\n"
                "\tkfree(params);\n"
                "\trndis_put_nr(i);\n",
            ),
            (
                "void rndis_free_response(struct rndis_params *params, u8 *buf)\n"
                "{\n"
                "\trndis_resp_t *r, *n;\n"
                "\n"
                "\tspin_lock(&resp_lock);\n"
                "\tlist_for_each_entry_safe(r, n, &params->resp_queue, list) {\n"
                "\t\tif (r->buf == buf) {\n"
                "\t\t\tlist_del(&r->list);\n"
                "\t\t\tkfree(r);\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock(&resp_lock);\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(rndis_free_response);\n"
                "\n"
                "u8 *rndis_get_next_response(struct rndis_params *params, u32 *length)\n"
                "{\n"
                "\trndis_resp_t *r, *n;\n"
                "\n"
                "\tif (!length) return NULL;\n"
                "\n"
                "\tspin_lock(&resp_lock);\n"
                "\tlist_for_each_entry_safe(r, n, &params->resp_queue, list) {\n"
                "\t\tif (!r->send) {\n"
                "\t\t\tr->send = 1;\n"
                "\t\t\t*length = r->length;\n"
                "\t\t\tspin_unlock(&resp_lock);\n"
                "\t\t\treturn r->buf;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tspin_unlock(&resp_lock);\n"
                "\treturn NULL;\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(rndis_get_next_response);\n"
                "\n"
                "static rndis_resp_t *rndis_add_response(struct rndis_params *params, u32 length)\n"
                "{\n"
                "\trndis_resp_t *r;\n"
                "\n"
                "\t/* NOTE: this gets copied into ether.c USB_BUFSIZ bytes ... */\n"
                "\tr = kmalloc(sizeof(rndis_resp_t) + length, GFP_ATOMIC);\n"
                "\tif (!r) return NULL;\n"
                "\n"
                "\tr->buf = (u8 *)(r + 1);\n"
                "\tr->length = length;\n"
                "\tr->send = 0;\n"
                "\n"
                "\tspin_lock(&resp_lock);\n"
                "\tlist_add_tail(&r->list, &params->resp_queue);\n"
                "\tspin_unlock(&resp_lock);\n"
                "\treturn r;\n"
                "}\n",
                "void rndis_free_response(struct rndis_params *params, u8 *buf)\n"
                "{\n"
                "\trndis_resp_t *r, *n;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&resp_lock, flags);\n"
                "\tlist_for_each_entry_safe(r, n, &params->resp_queue, list) {\n"
                "\t\tif (r->buf == buf) {\n"
                "\t\t\tlist_del(&r->list);\n"
                "\t\t\tkfree(r);\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&resp_lock, flags);\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(rndis_free_response);\n"
                "\n"
                "u8 *rndis_get_next_response(struct rndis_params *params, u32 *length)\n"
                "{\n"
                "\trndis_resp_t *r, *n;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tif (!length) return NULL;\n"
                "\n"
                "\tspin_lock_irqsave(&resp_lock, flags);\n"
                "\tlist_for_each_entry_safe(r, n, &params->resp_queue, list) {\n"
                "\t\tif (!r->send) {\n"
                "\t\t\tr->send = 1;\n"
                "\t\t\t*length = r->length;\n"
                "\t\t\tspin_unlock_irqrestore(&resp_lock, flags);\n"
                "\t\t\treturn r->buf;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tspin_unlock_irqrestore(&resp_lock, flags);\n"
                "\treturn NULL;\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(rndis_get_next_response);\n"
                "\n"
                "static rndis_resp_t *rndis_add_response(struct rndis_params *params, u32 length)\n"
                "{\n"
                "\trndis_resp_t *r;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\t/* NOTE: this gets copied into ether.c USB_BUFSIZ bytes ... */\n"
                "\tr = kmalloc(sizeof(rndis_resp_t) + length, GFP_ATOMIC);\n"
                "\tif (!r) return NULL;\n"
                "\n"
                "\tr->buf = (u8 *)(r + 1);\n"
                "\tr->length = length;\n"
                "\tr->send = 0;\n"
                "\n"
                "\tspin_lock_irqsave(&resp_lock, flags);\n"
                "\tlist_add_tail(&r->list, &params->resp_queue);\n"
                "\tspin_unlock_irqrestore(&resp_lock, flags);\n"
                "\treturn r;\n"
                "}\n",
            ),
            (
                "\t/* tmp points to a struct rndis_packet_msg_type */\n"
                "\t__le32 *tmp = (void *)skb->data;\n"
                "\n"
                "\t/* MessageType, MessageLength */\n"
                "\tif (cpu_to_le32(RNDIS_MSG_PACKET)\n"
                "\t\t\t!= get_unaligned(tmp++)) {\n"
                "\t\tdev_kfree_skb_any(skb);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\ttmp++;\n"
                "\n"
                "\t/* DataOffset, DataLength */\n"
                "\tif (!skb_pull(skb, get_unaligned_le32(tmp++) + 8)) {\n"
                "\t\tdev_kfree_skb_any(skb);\n"
                "\t\treturn -EOVERFLOW;\n"
                "\t}\n"
                "\tskb_trim(skb, get_unaligned_le32(tmp++));\n",
                "\t/* tmp points to a struct rndis_packet_msg_type */\n"
                "\t__le32 *tmp;\n"
                "\tu32 offset, len;\n"
                "\n"
                "\tif (skb->len < 4 * sizeof(__le32)) {\n"
                "\t\tdev_kfree_skb_any(skb);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\ttmp = (void *)skb->data;\n"
                "\n"
                "\t/* MessageType, MessageLength */\n"
                "\tif (cpu_to_le32(RNDIS_MSG_PACKET)\n"
                "\t\t\t!= get_unaligned(tmp++)) {\n"
                "\t\tdev_kfree_skb_any(skb);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\ttmp++;\n"
                "\n"
                "\t/* DataOffset, DataLength */\n"
                "\toffset = get_unaligned_le32(tmp++);\n"
                "\tlen = get_unaligned_le32(tmp++);\n"
                "\tif (offset > skb->len - 8 || !skb_pull(skb, offset + 8)) {\n"
                "\t\tdev_kfree_skb_any(skb);\n"
                "\t\treturn -EOVERFLOW;\n"
                "\t}\n"
                "\tskb_trim(skb, len);\n",
            ),
        ],
    )

    # =========================================================================
    # 14. drivers/usb/gadget/function/u_ether.c — port_usb UAF, MAC OOB, ifname, irqsave
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/u_ether.c",
        "/* COS17_R5_U_ETHER_FIX */",
        "u_ether.c fix eth_start_xmit port_usb race, MAC OOB, ifname len/strchr, and irqsave locking",
        [
            (
                "static int alloc_requests(struct eth_dev *dev, struct gether *link, unsigned n)\n"
                "{\n"
                "\tint\tstatus;\n"
                "\n"
                "\tspin_lock(&dev->req_lock);\n"
                "\tstatus = prealloc(&dev->tx_reqs, link->in_ep, n);\n"
                "\tif (status < 0)\n"
                "\t\tgoto fail;\n"
                "\tstatus = prealloc(&dev->rx_reqs, link->out_ep, n);\n"
                "\tif (status < 0)\n"
                "\t\tgoto fail;\n"
                "\tgoto done;\n"
                "fail:\n"
                "\tDBG(dev, \"can't alloc requests\\n\");\n"
                "done:\n"
                "\tspin_unlock(&dev->req_lock);\n"
                "\treturn status;\n"
                "}\n",
                "static int alloc_requests(struct eth_dev *dev, struct gether *link, unsigned n)\n"
                "{\n"
                "\tint\tstatus;\n"
                "\tunsigned long flags; /* COS17_R5_U_ETHER_FIX */\n"
                "\n"
                "\tspin_lock_irqsave(&dev->req_lock, flags);\n"
                "\tstatus = prealloc(&dev->tx_reqs, link->in_ep, n);\n"
                "\tif (status < 0)\n"
                "\t\tgoto fail;\n"
                "\tstatus = prealloc(&dev->rx_reqs, link->out_ep, n);\n"
                "\tif (status < 0)\n"
                "\t\tgoto fail;\n"
                "\tgoto done;\n"
                "fail:\n"
                "\tDBG(dev, \"can't alloc requests\\n\");\n"
                "done:\n"
                "\tspin_unlock_irqrestore(&dev->req_lock, flags);\n"
                "\treturn status;\n"
                "}\n",
            ),
            (
                "\tu16\t\t\tcdc_filter;\n"
                "\n"
                "\tspin_lock_irqsave(&dev->lock, flags);\n"
                "\tif (dev->port_usb) {\n"
                "\t\tin = dev->port_usb->in_ep;\n"
                "\t\tcdc_filter = dev->port_usb->cdc_filter;\n"
                "\t} else {\n"
                "\t\tin = NULL;\n"
                "\t\tcdc_filter = 0;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&dev->lock, flags);\n",
                "\tu16\t\t\tcdc_filter;\n"
                "\tbool\t\t\tmulti_frame = false;\n"
                "\tbool\t\t\tis_fixed = false;\n"
                "\tu32\t\t\tfixed_in_len = 0;\n"
                "\n"
                "\tspin_lock_irqsave(&dev->lock, flags);\n"
                "\tif (dev->port_usb) {\n"
                "\t\tin = dev->port_usb->in_ep;\n"
                "\t\tcdc_filter = dev->port_usb->cdc_filter;\n"
                "\t\tmulti_frame = dev->port_usb->supports_multi_frame;\n"
                "\t\tis_fixed = dev->port_usb->is_fixed;\n"
                "\t\tfixed_in_len = dev->port_usb->fixed_in_len;\n"
                "\t} else {\n"
                "\t\tin = NULL;\n"
                "\t\tcdc_filter = 0;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&dev->lock, flags);\n",
            ),
            (
                "\t\tif (dev->port_usb &&\n"
                "\t\t\t\tdev->port_usb->supports_multi_frame)\n"
                "\t\t\tgoto multiframe;\n"
                "\t\tgoto drop;\n"
                "\t}\n"
                "\n"
                "\tlength = skb->len;\n"
                "\treq->buf = skb->data;\n"
                "\treq->context = skb;\n"
                "\treq->complete = tx_complete;\n"
                "\n"
                "\t/* NCM requires no zlp if transfer is dwNtbInMaxSize */\n"
                "\tif (dev->port_usb &&\n"
                "\t    dev->port_usb->is_fixed &&\n"
                "\t    length == dev->port_usb->fixed_in_len &&\n"
                "\t    (length % in->maxpacket) == 0)\n",
                "\t\tif (multi_frame)\n"
                "\t\t\tgoto multiframe;\n"
                "\t\tgoto drop;\n"
                "\t}\n"
                "\n"
                "\tlength = skb->len;\n"
                "\treq->buf = skb->data;\n"
                "\treq->context = skb;\n"
                "\treq->complete = tx_complete;\n"
                "\n"
                "\t/* NCM requires no zlp if transfer is dwNtbInMaxSize */\n"
                "\tif (is_fixed &&\n"
                "\t    length == fixed_in_len &&\n"
                "\t    (length % in->maxpacket) == 0)\n",
            ),
            (
                "\t\tfor (i = 0; i < 6; i++) {\n"
                "\t\t\tunsigned char num;\n"
                "\n"
                "\t\t\tif ((*str == '.') || (*str == ':'))\n"
                "\t\t\t\tstr++;\n"
                "\t\t\tnum = hex_to_bin(*str++) << 4;\n"
                "\t\t\tnum |= hex_to_bin(*str++);\n"
                "\t\t\tdev_addr [i] = num;\n"
                "\t\t}\n"
                "\t\tif (is_valid_ether_addr(dev_addr))\n"
                "\t\t\treturn 0;\n"
                "\t}\n"
                "\teth_random_addr(dev_addr);\n",
                "\t\tfor (i = 0; i < 6; i++) {\n"
                "\t\t\tint hi, lo;\n"
                "\n"
                "\t\t\tif ((*str == '.') || (*str == ':'))\n"
                "\t\t\t\tstr++;\n"
                "\t\t\tif (!str[0] || !str[1])\n"
                "\t\t\t\tgoto rand_addr;\n"
                "\t\t\thi = hex_to_bin(*str++);\n"
                "\t\t\tlo = hex_to_bin(*str++);\n"
                "\t\t\tif (hi < 0 || lo < 0)\n"
                "\t\t\t\tgoto rand_addr;\n"
                "\t\t\tdev_addr[i] = (hi << 4) | lo;\n"
                "\t\t}\n"
                "\t\tif (is_valid_ether_addr(dev_addr))\n"
                "\t\t\treturn 0;\n"
                "\t}\n"
                "rand_addr:\n"
                "\teth_random_addr(dev_addr);\n",
            ),
            (
                "\tif (name[len - 1] == '\\n')\n"
                "\t\tlen--;\n"
                "\n"
                "\tif (len >= sizeof(tmp))\n"
                "\t\treturn -E2BIG;\n"
                "\n"
                "\tstrscpy(tmp, name, len + 1);\n"
                "\tif (!dev_valid_name(tmp))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Require exactly one %d, so binding will not fail with EEXIST. */\n"
                "\tp = strchr(name, '%');\n",
                "\tif (len <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (name[len - 1] == '\\n')\n"
                "\t\tlen--;\n"
                "\n"
                "\tif (len <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (len >= sizeof(tmp))\n"
                "\t\treturn -E2BIG;\n"
                "\n"
                "\tstrscpy(tmp, name, len + 1);\n"
                "\tif (!dev_valid_name(tmp))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Require exactly one %d, so binding will not fail with EEXIST. */\n"
                "\tp = strchr(tmp, '%');\n",
            ),
            (
                "void gether_disconnect(struct gether *link)\n"
                "{\n"
                "\tstruct eth_dev\t\t*dev = link->ioport;\n"
                "\tstruct usb_request\t*req;\n",
                "void gether_disconnect(struct gether *link)\n"
                "{\n"
                "\tstruct eth_dev\t\t*dev = link->ioport;\n"
                "\tstruct usb_request\t*req;\n"
                "\tunsigned long\t\tflags;\n",
            ),
            (
                "\tusb_ep_disable(link->in_ep);\n"
                "\tspin_lock(&dev->req_lock);\n"
                "\twhile (!list_empty(&dev->tx_reqs)) {\n"
                "\t\treq = list_first_entry(&dev->tx_reqs, struct usb_request, list);\n"
                "\t\tlist_del(&req->list);\n"
                "\n"
                "\t\tspin_unlock(&dev->req_lock);\n"
                "\t\tusb_ep_free_request(link->in_ep, req);\n"
                "\t\tspin_lock(&dev->req_lock);\n"
                "\t}\n"
                "\tspin_unlock(&dev->req_lock);\n"
                "\tlink->in_ep->desc = NULL;\n"
                "\n"
                "\tusb_ep_disable(link->out_ep);\n"
                "\tspin_lock(&dev->req_lock);\n"
                "\twhile (!list_empty(&dev->rx_reqs)) {\n"
                "\t\treq = list_first_entry(&dev->rx_reqs, struct usb_request, list);\n"
                "\t\tlist_del(&req->list);\n"
                "\n"
                "\t\tspin_unlock(&dev->req_lock);\n"
                "\t\tusb_ep_free_request(link->out_ep, req);\n"
                "\t\tspin_lock(&dev->req_lock);\n"
                "\t}\n"
                "\tspin_unlock(&dev->req_lock);\n"
                "\tlink->out_ep->desc = NULL;\n"
                "\n"
                "\t/* finish forgetting about this USB link episode */\n"
                "\tdev->header_len = 0;\n"
                "\tdev->unwrap = NULL;\n"
                "\tdev->wrap = NULL;\n"
                "\n"
                "\tspin_lock(&dev->lock);\n"
                "\tdev->port_usb = NULL;\n"
                "\tspin_unlock(&dev->lock);\n",
                "\tusb_ep_disable(link->in_ep);\n"
                "\tspin_lock_irqsave(&dev->req_lock, flags);\n"
                "\twhile (!list_empty(&dev->tx_reqs)) {\n"
                "\t\treq = list_first_entry(&dev->tx_reqs, struct usb_request, list);\n"
                "\t\tlist_del(&req->list);\n"
                "\n"
                "\t\tspin_unlock_irqrestore(&dev->req_lock, flags);\n"
                "\t\tusb_ep_free_request(link->in_ep, req);\n"
                "\t\tspin_lock_irqsave(&dev->req_lock, flags);\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&dev->req_lock, flags);\n"
                "\tlink->in_ep->desc = NULL;\n"
                "\n"
                "\tusb_ep_disable(link->out_ep);\n"
                "\tspin_lock_irqsave(&dev->req_lock, flags);\n"
                "\twhile (!list_empty(&dev->rx_reqs)) {\n"
                "\t\treq = list_first_entry(&dev->rx_reqs, struct usb_request, list);\n"
                "\t\tlist_del(&req->list);\n"
                "\n"
                "\t\tspin_unlock_irqrestore(&dev->req_lock, flags);\n"
                "\t\tusb_ep_free_request(link->out_ep, req);\n"
                "\t\tspin_lock_irqsave(&dev->req_lock, flags);\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&dev->req_lock, flags);\n"
                "\tlink->out_ep->desc = NULL;\n"
                "\n"
                "\t/* finish forgetting about this USB link episode */\n"
                "\tdev->header_len = 0;\n"
                "\tdev->unwrap = NULL;\n"
                "\tdev->wrap = NULL;\n"
                "\n"
                "\tspin_lock_irqsave(&dev->lock, flags);\n"
                "\tdev->port_usb = NULL;\n"
                "\tspin_unlock_irqrestore(&dev->lock, flags);\n",
            ),
        ],
    )

    # =========================================================================
    # 15. drivers/usb/gadget/function/f_ncm.c — preserves COS17_F_NCM_DANGLING_SKB_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_ncm.c",
        "/* COS17_R5_F_NCM_FIX */",
        "f_ncm.c fix unwrap/wrap OOB & skb_over_panic, tx_timeout netdev NULL, unbind/alloc leaks, and notify enable",
        [
            (
                "\t\tusb_ep_enable(ncm->notify);\n",
                "\t\tif (usb_ep_enable(ncm->notify)) /* COS17_R5_F_NCM_FIX */\n"
                "\t\t\tgoto fail;\n",
            ),
            (
                "\tif (skb) {\n"
                "\t\t/* Add the CRC if required up front */\n"
                "\t\tif (ncm->is_crc) {\n"
                "\t\t\tuint32_t\tcrc;\n"
                "\t\t\t__le16\t\t*crc_pos;\n"
                "\n"
                "\t\t\tcrc = ~crc32_le(~0,\n"
                "\t\t\t\t\tskb->data,\n"
                "\t\t\t\t\tskb->len);\n"
                "\t\t\tcrc_pos = skb_put(skb, sizeof(uint32_t));\n"
                "\t\t\tput_unaligned_le32(crc, crc_pos);\n"
                "\t\t}\n"
                "\n"
                "\t\t/* If the new skb is too big for the current NCM NTB then\n"
                "\t\t * set the current stored skb to be sent now and clear it\n"
                "\t\t * ready for new data.\n"
                "\t\t * NOTE: Assume maximum align for speed of calculation.\n"
                "\t\t */\n"
                "\t\tif (ncm->skb_tx_data\n"
                "\t\t    && (ncm->ndp_dgram_count >= TX_MAX_NUM_DPE\n"
                "\t\t    || (ncm->skb_tx_data->len +\n"
                "\t\t    div + rem + skb->len +\n"
                "\t\t    ncm->skb_tx_ndp->len + ndp_align + (2 * dgram_idx_len))\n"
                "\t\t    > max_size)) {\n"
                "\t\t\tskb2 = package_for_tx(ncm);\n"
                "\t\t\tif (!skb2)\n"
                "\t\t\t\tgoto err;\n"
                "\t\t}\n",
                "\tif (skb) {\n"
                "\t\tunsigned int crc_len = ncm->is_crc ? sizeof(uint32_t) : 0;\n"
                "\t\tunsigned int dgram_len = skb->len + crc_len;\n"
                "\t\tunsigned int min_ntb_overhead = ALIGN(opts->nth_size, div) + rem +\n"
                "\t\t\t\t\t\topts->ndp_size + ndp_align +\n"
                "\t\t\t\t\t\t(2 * dgram_idx_len);\n"
                "\n"
                "\t\tif (dgram_len + min_ntb_overhead > max_size) {\n"
                "\t\t\tdev_kfree_skb_any(skb);\n"
                "\t\t\treturn NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* If the new skb is too big for the current NCM NTB then\n"
                "\t\t * set the current stored skb to be sent now and clear it\n"
                "\t\t * ready for new data.\n"
                "\t\t * NOTE: Assume maximum align for speed of calculation.\n"
                "\t\t */\n"
                "\t\tif (ncm->skb_tx_data\n"
                "\t\t    && (ncm->ndp_dgram_count >= TX_MAX_NUM_DPE\n"
                "\t\t    || (ncm->skb_tx_data->len +\n"
                "\t\t    div + rem + dgram_len +\n"
                "\t\t    ncm->skb_tx_ndp->len + ndp_align + (2 * dgram_idx_len))\n"
                "\t\t    > max_size)) {\n"
                "\t\t\tskb2 = package_for_tx(ncm);\n"
                "\t\t\tif (!skb2)\n"
                "\t\t\t\tgoto err;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\tntb_ndp = skb_put(ncm->skb_tx_ndp, opts->ndp_size);\n"
                "\t\t\tmemset(ntb_ndp, 0, ncb_len);\n",
                "\t\t\tntb_ndp = skb_put_zero(ncm->skb_tx_ndp, opts->ndp_size);\n",
            ),
            (
                "\t\t/* (d)wDatagramLength */\n"
                "\t\tput_ncm(&ntb_ndp, opts->dgram_item_len, skb->len);\n"
                "\t\tncm->ndp_dgram_count++;\n"
                "\n"
                "\t\t/* Add the new data to the skb */\n"
                "\t\tskb_put_zero(ncm->skb_tx_data, dgram_pad);\n"
                "\t\tskb_put_data(ncm->skb_tx_data, skb->data, skb->len);\n"
                "\t\tdev_consume_skb_any(skb);\n"
                "\t\tskb = NULL;\n",
                "\t\t/* (d)wDatagramLength */\n"
                "\t\tput_ncm(&ntb_ndp, opts->dgram_item_len, dgram_len);\n"
                "\t\tncm->ndp_dgram_count++;\n"
                "\n"
                "\t\t/* Add the new data to the skb */\n"
                "\t\tskb_put_zero(ncm->skb_tx_data, dgram_pad);\n"
                "\t\tskb_put_data(ncm->skb_tx_data, skb->data, skb->len);\n"
                "\t\tif (ncm->is_crc) {\n"
                "\t\t\tuint32_t crc = ~crc32_le(~0, skb->data, skb->len);\n"
                "\t\t\t__le16 *crc_pos = skb_put(ncm->skb_tx_data,\n"
                "\t\t\t\t\t\t  sizeof(uint32_t));\n"
                "\t\t\tput_unaligned_le32(crc, crc_pos);\n"
                "\t\t}\n"
                "\t\tdev_consume_skb_any(skb);\n"
                "\t\tskb = NULL;\n",
            ),
            (
                "\tstruct f_ncm *ncm = container_of(data, struct f_ncm, task_timer);\n"
                "\n"
                "\t/* Only send if data is available. */\n"
                "\tif (!ncm->timer_stopping && ncm->skb_tx_data) {\n"
                "\t\tncm->timer_force_tx = true;\n"
                "\n"
                "\t\t/* XXX This allowance of a NULL skb argument to ndo_start_xmit\n"
                "\t\t * XXX is not sane.  The gadget layer should be redesigned so\n"
                "\t\t * XXX that the dev->wrap() invocations to build SKBs is transparent\n"
                "\t\t * XXX and performed in some way outside of the ndo_start_xmit\n"
                "\t\t * XXX interface.\n"
                "\t\t */\n"
                "\t\tncm->netdev->netdev_ops->ndo_start_xmit(NULL, ncm->netdev);\n"
                "\n"
                "\t\tncm->timer_force_tx = false;\n"
                "\t}\n",
                "\tstruct f_ncm *ncm = container_of(data, struct f_ncm, task_timer);\n"
                "\tstruct net_device *netdev = READ_ONCE(ncm->netdev);\n"
                "\n"
                "\t/* Only send if data is available. */\n"
                "\tif (!ncm->timer_stopping && netdev && ncm->skb_tx_data) {\n"
                "\t\tncm->timer_force_tx = true;\n"
                "\t\tnetdev->netdev_ops->ndo_start_xmit(NULL, netdev);\n"
                "\t\tncm->timer_force_tx = false;\n"
                "\t}\n",
            ),
            (
                "\tint\t\tdgram_counter;\n"
                "\tint\t\tto_process = skb->len;\n"
                "\n"
                "parse_ntb:\n"
                "\ttmp = (__le16 *)ntb_ptr;\n"
                "\n"
                "\t/* dwSignature */\n"
                "\tif (get_unaligned_le32(tmp) != opts->nth_sign) {\n"
                "\t\tINFO(port->func.config->cdev, \"Wrong NTH SIGN, skblen %d\\n\",\n"
                "\t\t\tskb->len);\n"
                "\t\tprint_hex_dump(KERN_INFO, \"HEAD:\", DUMP_PREFIX_ADDRESS, 32, 1,\n"
                "\t\t\t       skb->data, 32, false);\n"
                "\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\ttmp += 2;\n"
                "\t/* wHeaderLength */\n"
                "\tif (get_unaligned_le16(tmp++) != opts->nth_size) {\n"
                "\t\tINFO(port->func.config->cdev, \"Wrong NTB headersize\\n\");\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\ttmp++; /* skip wSequence */\n"
                "\n"
                "\tblock_len = get_ncm(&tmp, opts->block_length);\n"
                "\t/* (d)wBlockLength */\n"
                "\tif (block_len > ntb_max) {\n"
                "\t\tINFO(port->func.config->cdev, \"OUT size exceeded\\n\");\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tndp_index = get_ncm(&tmp, opts->ndp_index);\n"
                "\n"
                "\t/* Run through all the NDP's in the NTB */\n"
                "\tdo {\n",
                "\tint\t\tdgram_counter;\n"
                "\tint\t\tndp_counter;\n"
                "\tint\t\tto_process = skb->len;\n"
                "\n"
                "parse_ntb:\n"
                "\tif (to_process < opts->nth_size) {\n"
                "\t\tINFO(port->func.config->cdev, \"Short NTB: %d\\n\", to_process);\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\ttmp = (__le16 *)ntb_ptr;\n"
                "\n"
                "\t/* dwSignature */\n"
                "\tif (get_unaligned_le32(tmp) != opts->nth_sign) {\n"
                "\t\tINFO(port->func.config->cdev, \"Wrong NTH SIGN, skblen %d\\n\",\n"
                "\t\t\tskb->len);\n"
                "\t\tprint_hex_dump(KERN_INFO, \"HEAD:\", DUMP_PREFIX_ADDRESS, 32, 1,\n"
                "\t\t\t       skb->data, min_t(int, skb->len, 32), false);\n"
                "\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\ttmp += 2;\n"
                "\t/* wHeaderLength */\n"
                "\tif (get_unaligned_le16(tmp++) != opts->nth_size) {\n"
                "\t\tINFO(port->func.config->cdev, \"Wrong NTB headersize\\n\");\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\ttmp++; /* skip wSequence */\n"
                "\n"
                "\tblock_len = get_ncm(&tmp, opts->block_length);\n"
                "\t/* (d)wBlockLength */\n"
                "\tif (block_len > ntb_max || block_len > to_process ||\n"
                "\t    block_len < opts->nth_size + opts->ndp_size) {\n"
                "\t\tINFO(port->func.config->cdev, \"OUT size exceeded\\n\");\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tndp_index = get_ncm(&tmp, opts->ndp_index);\n"
                "\tndp_counter = 0;\n"
                "\n"
                "\t/* Run through all the NDP's in the NTB */\n"
                "\tdo {\n"
                "\t\tunsigned int cur_ndp_index = ndp_index;\n"
                "\n"
                "\t\tif (++ndp_counter > block_len / opts->ndp_size) {\n"
                "\t\t\tINFO(port->func.config->cdev, \"Too many NDPs\\n\");\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif ((ndp_len < opts->ndp_size\n"
                "\t\t\t\t+ 2 * 2 * (opts->dgram_item_len * 2)) ||\n"
                "\t\t\t\t(ndp_len % opts->ndplen_align != 0)) {\n",
                "\t\tif ((ndp_len < opts->ndp_size\n"
                "\t\t\t\t+ 2 * 2 * (opts->dgram_item_len * 2)) ||\n"
                "\t\t\t\t(ndp_len % opts->ndplen_align != 0) ||\n"
                "\t\t\t\t(ndp_len > block_len - cur_ndp_index)) {\n",
            ),
            (
                "\t\t\tif ((dg_len < 14 + crc_len) ||\n"
                "\t\t\t\t\t(dg_len > frame_max)) {\n",
                "\t\t\tif ((dg_len < 14 + crc_len) ||\n"
                "\t\t\t\t\t(dg_len > frame_max) ||\n"
                "\t\t\t\t\t(dg_len > block_len - index)) {\n",
            ),
            (
                "\tif (!ncm_opts->bound)\n"
                "\t\tstatus = gether_register_netdev(ncm_opts->net);\n"
                "\tmutex_unlock(&ncm_opts->lock);\n"
                "\n"
                "\tif (status)\n"
                "\t\tgoto fail;\n"
                "\n"
                "\tncm_opts->bound = true;\n",
                "\tif (!ncm_opts->bound) {\n"
                "\t\tstatus = gether_register_netdev(ncm_opts->net);\n"
                "\t\tif (!status)\n"
                "\t\t\tncm_opts->bound = true;\n"
                "\t}\n"
                "\tmutex_unlock(&ncm_opts->lock);\n"
                "\n"
                "\tif (status)\n"
                "\t\tgoto fail;\n",
            ),
            (
                "fail:\n"
                "\tkfree(f->os_desc_table);\n"
                "\tf->os_desc_n = 0;\n"
                "\n"
                "\tif (ncm->notify_req) {\n"
                "\t\tkfree(ncm->notify_req->buf);\n"
                "\t\tusb_ep_free_request(ncm->notify, ncm->notify_req);\n"
                "\t}\n",
                "fail:\n"
                "\tkfree(f->os_desc_table);\n"
                "\tf->os_desc_table = NULL;\n"
                "\tf->os_desc_n = 0;\n"
                "\n"
                "\tif (ncm->notify_req) {\n"
                "\t\tkfree(ncm->notify_req->buf);\n"
                "\t\tusb_ep_free_request(ncm->notify, ncm->notify_req);\n"
                "\t\tncm->notify_req = NULL;\n"
                "\t}\n",
            ),
            (
                "\thrtimer_cancel(&ncm->task_timer);\n"
                "\n"
                "\tkfree(f->os_desc_table);\n"
                "\tf->os_desc_n = 0;\n",
                "\thrtimer_cancel(&ncm->task_timer);\n"
                "\tdev_kfree_skb_any(ncm->skb_tx_data);\n"
                "\tncm->skb_tx_data = NULL;\n"
                "\tdev_kfree_skb_any(ncm->skb_tx_ndp);\n"
                "\tncm->skb_tx_ndp = NULL;\n"
                "\n"
                "\tkfree(f->os_desc_table);\n"
                "\tf->os_desc_table = NULL;\n"
                "\tf->os_desc_n = 0;\n",
            ),
            (
                "\tif (status < 12) { /* strlen(\"01234567890a\") */\n"
                "\t\tkfree(ncm);\n"
                "\t\tmutex_unlock(&opts->lock);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
                "\tif (status < 12) { /* strlen(\"01234567890a\") */\n"
                "\t\topts->refcnt--;\n"
                "\t\tmutex_unlock(&opts->lock);\n"
                "\t\tkfree(ncm);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 16. drivers/usb/gadget/function/f_fs.c — preserves COS17_R2_FFS_DESC_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_fs.c",
        "/* COS17_R5_F_FS_FIX */",
        "f_fs.c fix ep0_read heap leak, epfile_io ep->status UAF, ffs_dev_lock, OS desc u8/u32 overflow, bind/autopm cleanup",
        [
            (
                "\t\tret = __ffs_ep0_queue_wait(ffs, data, len);\n"
                "\t\tif (likely(ret > 0) && unlikely(copy_to_user(buf, data, len)))\n"
                "\t\t\tret = -EFAULT;\n",
                "\t\tret = __ffs_ep0_queue_wait(ffs, data, len); /* COS17_R5_F_FS_FIX */\n"
                "\t\tif (likely(ret > 0) &&\n"
                "\t\t    unlikely(copy_to_user(buf, data, min_t(size_t, ret, len))))\n"
                "\t\t\tret = -EFAULT;\n",
            ),
            (
                "\t\t\tif (epfile->ep == ep) {\n"
                "\t\t\t\tusb_ep_dequeue(ep->ep, req);\n"
                "\t\t\t\tspin_unlock_irq(&epfile->ffs->eps_lock);\n"
                "\t\t\t\twait_for_completion(&done);\n"
                "\t\t\t\tinterrupted = ep->status < 0;\n"
                "\t\t\t} else {\n"
                "\t\t\t\tspin_unlock_irq(&epfile->ffs->eps_lock);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\tffs_log(\"%s:ep status %d for req %pK\", epfile->name, ep->status,\n"
                "\t\t\t\treq);\n"
                "\n"
                "\t\tif (interrupted) {\n"
                "\t\t\tret = -EINTR;\n"
                "\t\t\tgoto error_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = -ENODEV;\n"
                "\t\tspin_lock_irq(&epfile->ffs->eps_lock);\n"
                "\t\t/*\n"
                "\t\t * While we were acquiring lock endpoint got\n"
                "\t\t * disabled (disconnect) or changed\n"
                "\t\t * (composition switch) ?\n"
                "\t\t */\n"
                "\t\tif (epfile->ep == ep)\n"
                "\t\t\tret = ep->status;\n"
                "\t\tspin_unlock_irq(&epfile->ffs->eps_lock);\n"
                "\t\tif (io_data->read && ret > 0)\n"
                "\t\t\tret = __ffs_epfile_read_data(epfile, data, ep->status,\n"
                "\t\t\t\t\t\t     &io_data->data);\n",
                "\t\t\tif (epfile->ep == ep) {\n"
                "\t\t\t\tusb_ep_dequeue(ep->ep, req);\n"
                "\t\t\t\tspin_unlock_irq(&epfile->ffs->eps_lock);\n"
                "\t\t\t\twait_for_completion(&done);\n"
                "\t\t\t\tspin_lock_irq(&epfile->ffs->eps_lock);\n"
                "\t\t\t\tif (epfile->ep == ep)\n"
                "\t\t\t\t\tinterrupted = ep->status < 0;\n"
                "\t\t\t\tspin_unlock_irq(&epfile->ffs->eps_lock);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tspin_unlock_irq(&epfile->ffs->eps_lock);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\tif (interrupted) {\n"
                "\t\t\tret = -EINTR;\n"
                "\t\t\tgoto error_mutex;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = -ENODEV;\n"
                "\t\tspin_lock_irq(&epfile->ffs->eps_lock);\n"
                "\t\t/*\n"
                "\t\t * While we were acquiring lock endpoint got\n"
                "\t\t * disabled (disconnect) or changed\n"
                "\t\t * (composition switch) ?\n"
                "\t\t */\n"
                "\t\tif (epfile->ep == ep)\n"
                "\t\t\tret = ep->status;\n"
                "\t\tspin_unlock_irq(&epfile->ffs->eps_lock);\n"
                "\t\tffs_log(\"%s:ep status %zd for req %pK\", epfile->name, ret, req);\n"
                "\t\tif (io_data->read && ret > 0)\n"
                "\t\t\tret = __ffs_epfile_read_data(epfile, data, ret,\n"
                "\t\t\t\t\t\t     &io_data->data);\n",
            ),
            (
                "\tffs_dev = _ffs_find_dev(dev_name);\n"
                "\tif (ffs_dev && ffs_dev->mounted) {\n"
                "\t\tpr_info(\"%s(): %s Already mounted\\n\", __func__, dev_name);\n"
                "\t\tkfree(ffs);\n"
                "\t\treturn ERR_PTR(-EBUSY);\n"
                "\t}\n",
                "\tffs_dev_lock();\n"
                "\tffs_dev = _ffs_find_dev(dev_name);\n"
                "\tif (ffs_dev && ffs_dev->mounted) {\n"
                "\t\tffs_dev_unlock();\n"
                "\t\tpr_info(\"%s(): %s Already mounted\\n\", __func__, dev_name);\n"
                "\t\tkfree(ffs);\n"
                "\t\treturn ERR_PTR(-EBUSY);\n"
                "\t}\n"
                "\tffs_dev_unlock();\n",
            ),
            (
                "\tstruct ffs_data *ffs = priv;\n"
                "\tu8 length;\n",
                "\tstruct ffs_data *ffs = priv;\n"
                "\tunsigned length;\n",
            ),
            (
                "\t\tif (len < sizeof(*d) || h->interface >= ffs->interfaces_count)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tlength = le32_to_cpu(d->dwSize);\n"
                "\t\tif (len < length)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\ttype = le32_to_cpu(d->dwPropertyDataType);\n"
                "\t\tif (type < USB_EXT_PROP_UNICODE ||\n"
                "\t\t    type > USB_EXT_PROP_UNICODE_MULTI) {\n"
                "\t\t\tpr_vdebug(\"unsupported os descriptor property type: %d\",\n"
                "\t\t\t\t  type);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tpnl = le16_to_cpu(d->wPropertyNameLength);\n"
                "\t\tif (length < 14 + pnl) {\n"
                "\t\t\tpr_vdebug(\"invalid os descriptor length: %d pnl:%d (descriptor %d)\\n\",\n"
                "\t\t\t\t  length, pnl, type);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tpdl = le32_to_cpu(*(__le32 *)((u8 *)data + 10 + pnl));\n"
                "\t\tif (length != 14 + pnl + pdl) {\n"
                "\t\t\tpr_vdebug(\"invalid os descriptor length: %d pnl:%d pdl:%d (descriptor %d)\\n\",\n"
                "\t\t\t\t  length, pnl, pdl, type);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\t\tif (len < sizeof(*d) || h->interface >= ffs->interfaces_count)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tlength = le32_to_cpu(d->dwSize);\n"
                "\t\tif (length > INT_MAX || len < length)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\ttype = le32_to_cpu(d->dwPropertyDataType);\n"
                "\t\tif (type < USB_EXT_PROP_UNICODE ||\n"
                "\t\t    type > USB_EXT_PROP_UNICODE_MULTI) {\n"
                "\t\t\tpr_vdebug(\"unsupported os descriptor property type: %d\",\n"
                "\t\t\t\t  type);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tpnl = le16_to_cpu(d->wPropertyNameLength);\n"
                "\t\tif (length < 14 || pnl > length - 14) {\n"
                "\t\t\tpr_vdebug(\"invalid os descriptor length: %u pnl:%u (descriptor %u)\\n\",\n"
                "\t\t\t\t  length, pnl, type);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tpdl = le32_to_cpu(*(__le32 *)((u8 *)data + 10 + pnl));\n"
                "\t\tif (pdl != length - 14 - pnl) {\n"
                "\t\t\tpr_vdebug(\"invalid os descriptor length: %u pnl:%u pdl:%u (descriptor %u)\\n\",\n"
                "\t\t\t\t  length, pnl, pdl, type);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
            ),
            (
                "\tif (ffs_ep->ep) {\n"
                "\t\tds->bEndpointAddress = ffs_ep->descs[0]->bEndpointAddress;\n"
                "\t\tif (!ds->wMaxPacketSize)\n"
                "\t\t\tds->wMaxPacketSize = ffs_ep->descs[0]->wMaxPacketSize;\n"
                "\t} else {\n",
                "\tif (ffs_ep->ep) {\n"
                "\t\tstruct usb_endpoint_descriptor *prev =\n"
                "\t\t\tffs_ep->descs[0] ?: ffs_ep->descs[1];\n"
                "\t\tif (!prev)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tds->bEndpointAddress = prev->bEndpointAddress;\n"
                "\t\tif (!ds->wMaxPacketSize)\n"
                "\t\t\tds->wMaxPacketSize = prev->wMaxPacketSize;\n"
                "\t} else {\n",
            ),
            (
                "\t\t\tstruct usb_endpoint_descriptor **descs;\n"
                "\t\t\tdescs = func->eps[idx].descs;\n"
                "\t\t\tnewValue = descs[descs[0] ? 0 : 1]->bEndpointAddress;\n",
                "\t\t\tstruct usb_endpoint_descriptor **descs, *ep_desc;\n"
                "\t\t\tdescs = func->eps[idx].descs;\n"
                "\t\t\tep_desc = descs[0] ?: (descs[1] ?: descs[2]);\n"
                "\t\t\tif (!ep_desc)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tnewValue = ep_desc->bEndpointAddress;\n",
            ),
            (
                "\tu8 length = 0;\n",
                "\tunsigned length = 0;\n",
            ),
            (
                "error:\n"
                "\t/* XXX Do we need to release all claimed endpoints here? */\n"
                "\tffs_log(\"exit: ret %d\", ret);\n"
                "\treturn ret;\n"
                "}\n",
                "error:\n"
                "\tif (func->eps) {\n"
                "\t\tfor (i = 0; i < ffs->eps_count; i++) {\n"
                "\t\t\tif (func->eps[i].ep && func->eps[i].req)\n"
                "\t\t\t\tusb_ep_free_request(func->eps[i].ep,\n"
                "\t\t\t\t\t\t    func->eps[i].req);\n"
                "\t\t}\n"
                "\t}\n"
                "\tkfree(vlabuf);\n"
                "\tfunc->eps = NULL;\n"
                "\tfunc->interfaces_nums = NULL;\n"
                "\tfunc->function.fs_descriptors = NULL;\n"
                "\tfunc->function.hs_descriptors = NULL;\n"
                "\tfunc->function.ss_descriptors = NULL;\n"
                "\tfunc->function.ssp_descriptors = NULL;\n"
                "\tfunc->function.os_desc_table = NULL;\n"
                "\tfunc->function.os_desc_n = 0;\n"
                "\tffs_log(\"exit: ret %d\", ret);\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "\tffs->func = func;\n"
                "\tret = ffs_func_eps_enable(func);\n"
                "\tif (likely(ret >= 0)) {\n"
                "\t\tffs_event_add(ffs, FUNCTIONFS_ENABLE);\n"
                "\t\t/* Disable USB LPM later on bus_suspend for adb */\n"
                "\t\tif (!strcmp(opts->dev->name, \"adb\"))\n"
                "\t\t\tusb_gadget_autopm_get_async(ffs->gadget);\n"
                "\t}\n",
                "\tffs->func = func;\n"
                "\tret = ffs_func_eps_enable(func);\n"
                "\tif (likely(ret >= 0)) {\n"
                "\t\tffs_event_add(ffs, FUNCTIONFS_ENABLE);\n"
                "\t\t/* Disable USB LPM later on bus_suspend for adb */\n"
                "\t\tif (!strcmp(opts->dev->name, \"adb\"))\n"
                "\t\t\tusb_gadget_autopm_get_async(ffs->gadget);\n"
                "\t} else {\n"
                "\t\tffs->func = NULL;\n"
                "\t}\n",
            ),
            (
                "\tif (ffs->func == func) {\n"
                "\t\tffs_func_eps_disable(func);\n"
                "\t\tffs->func = NULL;\n"
                "\t}\n",
                "\tif (ffs->func == func) {\n"
                "\t\tffs_func_eps_disable(func);\n"
                "\t\tffs->func = NULL;\n"
                "\t\tif (!strcmp(opts->dev->name, \"adb\") && ffs->gadget)\n"
                "\t\t\tusb_gadget_autopm_put_async(ffs->gadget);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 17. drivers/usb/gadget/function/f_mass_storage.c — num_buffers < 2, reinit_completion, LUN 0 NULL
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_mass_storage.c",
        "/* COS17_R5_F_MASS_STORAGE_FIX */",
        "f_mass_storage.c guard num_buffers < 2, reinit thread_notifier, and guard NULL luns[0]",
        [
            (
                "\tint i;\n"
                "\n"
                "\tbuffhds = kcalloc(n, sizeof(*buffhds), GFP_KERNEL);\n",
                "\tint i; /* COS17_R5_F_MASS_STORAGE_FIX */\n"
                "\n"
                "\tif (n < 2)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbuffhds = kcalloc(n, sizeof(*buffhds), GFP_KERNEL);\n",
            ),
            (
                "\t\t pn ?: ((*common->luns)->cdrom\n"
                "\t\t     ? \"File-CD Gadget\"\n"
                "\t\t     : \"File-Stor Gadget\"),\n",
                "\t\t pn ?: ((*common->luns && (*common->luns)->cdrom)\n"
                "\t\t     ? \"File-CD Gadget\"\n"
                "\t\t     : \"File-Stor Gadget\"),\n",
            ),
            (
                "\tif (!common->thread_task) {\n"
                "\t\tcommon->state = FSG_STATE_NORMAL;\n"
                "\t\tcommon->thread_task =\n"
                "\t\t\tkthread_create(fsg_main_thread, common, \"file-storage\");\n",
                "\tif (!common->thread_task) {\n"
                "\t\treinit_completion(&common->thread_notifier);\n"
                "\t\tcommon->state = FSG_STATE_NORMAL;\n"
                "\t\tcommon->thread_task =\n"
                "\t\t\tkthread_create(fsg_main_thread, common, \"file-storage\");\n",
            ),
        ],
    )

    # =========================================================================
    # 18. drivers/usb/gadget/function/u_serial.c — stale gser UAF & close_wait wakeup
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/u_serial.c",
        "/* COS17_R5_U_SERIAL_FIX */",
        "u_serial.c recheck port->port_usb after gs_start_io and wake close_wait on kfifo_alloc fail",
        [
            (
                "\t\tif (status) {\n"
                "\t\t\tpr_debug(\"gs_open: ttyGS%d (%p,%p) no buffer\\n\",\n"
                "\t\t\t\tport->port_num, tty, file);\n"
                "\t\t\tport->openclose = false;\n"
                "\t\t\tgoto exit_unlock_port;\n"
                "\t\t}\n",
                "\t\tif (status) { /* COS17_R5_U_SERIAL_FIX */\n"
                "\t\t\tpr_debug(\"gs_open: ttyGS%d (%p,%p) no buffer\\n\",\n"
                "\t\t\t\tport->port_num, tty, file);\n"
                "\t\t\tport->openclose = false;\n"
                "\t\t\twake_up(&port->close_wait);\n"
                "\t\t\tgoto exit_unlock_port;\n"
                "\t\t}\n",
            ),
            (
                "\tif (port->port_usb) {\n"
                "\t\tstruct gserial\t*gser = port->port_usb;\n"
                "\n"
                "\t\tpr_debug(\"gs_open: start ttyGS%d\\n\", port->port_num);\n"
                "\t\tgs_start_io(port);\n"
                "\n"
                "\t\tif (gser->connect)\n"
                "\t\t\tgser->connect(gser);\n"
                "\t}\n",
                "\tif (port->port_usb) {\n"
                "\t\tpr_debug(\"gs_open: start ttyGS%d\\n\", port->port_num);\n"
                "\t\tgs_start_io(port);\n"
                "\n"
                "\t\tif (port->port_usb && port->port_usb->connect)\n"
                "\t\t\tport->port_usb->connect(port->port_usb);\n"
                "\t}\n",
            ),
            (
                "\tif (port->port.count) {\n"
                "\t\tpr_debug(\"gserial_connect: start ttyGS%d\\n\", port->port_num);\n"
                "\t\tgs_start_io(port);\n"
                "\t\tif (gser->connect)\n"
                "\t\t\tgser->connect(gser);\n"
                "\t} else {\n",
                "\tif (port->port.count) {\n"
                "\t\tpr_debug(\"gserial_connect: start ttyGS%d\\n\", port->port_num);\n"
                "\t\tgs_start_io(port);\n"
                "\t\tif (port->port_usb && gser->connect)\n"
                "\t\t\tgser->connect(gser);\n"
                "\t} else {\n",
            ),
        ],
    )

    # =========================================================================
    # 19. drivers/usb/gadget/function/f_acm.c — set_alt wrong EP & ret checks, clear notify_req
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_acm.c",
        "/* COS17_R5_F_ACM_FIX */",
        "f_acm.c fix data_id enabled check, propagate usb_ep_enable/gserial_connect errors, and NULL notify_req",
        [
            (
                "\t\tusb_ep_enable(acm->notify);\n"
                "\n"
                "\t} else if (intf == acm->data_id) {\n"
                "\t\tif (acm->notify->enabled) {\n"
                "\t\t\tdev_dbg(&cdev->gadget->dev,\n"
                "\t\t\t\t\"reset acm ttyGS%d\\n\", acm->port_num);\n"
                "\t\t\tgserial_disconnect(&acm->port);\n"
                "\t\t}\n"
                "\t\tif (!acm->port.in->desc || !acm->port.out->desc) {\n"
                "\t\t\tdev_dbg(&cdev->gadget->dev,\n"
                "\t\t\t\t\"activate acm ttyGS%d\\n\", acm->port_num);\n"
                "\t\t\tif (config_ep_by_speed(cdev->gadget, f,\n"
                "\t\t\t\t\t       acm->port.in) ||\n"
                "\t\t\t    config_ep_by_speed(cdev->gadget, f,\n"
                "\t\t\t\t\t       acm->port.out)) {\n"
                "\t\t\t\tacm->port.in->desc = NULL;\n"
                "\t\t\t\tacm->port.out->desc = NULL;\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tgserial_connect(&acm->port, acm->port_num);\n"
                "\n"
                "\t} else\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn 0;\n",
                "\t\treturn usb_ep_enable(acm->notify); /* COS17_R5_F_ACM_FIX */\n"
                "\n"
                "\t} else if (intf == acm->data_id) {\n"
                "\t\tif (acm->port.in->enabled) {\n"
                "\t\t\tdev_dbg(&cdev->gadget->dev,\n"
                "\t\t\t\t\"reset acm ttyGS%d\\n\", acm->port_num);\n"
                "\t\t\tgserial_disconnect(&acm->port);\n"
                "\t\t}\n"
                "\t\tif (!acm->port.in->desc || !acm->port.out->desc) {\n"
                "\t\t\tdev_dbg(&cdev->gadget->dev,\n"
                "\t\t\t\t\"activate acm ttyGS%d\\n\", acm->port_num);\n"
                "\t\t\tif (config_ep_by_speed(cdev->gadget, f,\n"
                "\t\t\t\t\t       acm->port.in) ||\n"
                "\t\t\t    config_ep_by_speed(cdev->gadget, f,\n"
                "\t\t\t\t\t       acm->port.out)) {\n"
                "\t\t\t\tacm->port.in->desc = NULL;\n"
                "\t\t\t\tacm->port.out->desc = NULL;\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\treturn gserial_connect(&acm->port, acm->port_num);\n"
                "\n"
                "\t} else\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "fail:\n"
                "\tif (acm->notify_req)\n"
                "\t\tgs_free_req(acm->notify, acm->notify_req);\n",
                "fail:\n"
                "\tif (acm->notify_req) {\n"
                "\t\tgs_free_req(acm->notify, acm->notify_req);\n"
                "\t\tacm->notify_req = NULL;\n"
                "\t}\n",
            ),
            (
                "\tif (acm->notify_req)\n"
                "\t\tgs_free_req(acm->notify, acm->notify_req);\n"
                "}\n",
                "\tif (acm->notify_req) {\n"
                "\t\tgs_free_req(acm->notify, acm->notify_req);\n"
                "\t\tacm->notify_req = NULL;\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 20. drivers/usb/gadget/function/f_serial.c — self-deadlock, unbind NULL, set_alt leak
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_serial.c",
        "/* COS17_R5_F_SERIAL_FIX */",
        "f_serial.c unlock gser->lock across usb_ep_queue, guard notify_req in unbind, and fix set_alt error unwind",
        [
            (
                "\tif (gser->notify->driver_data) {\n"
                "\t\tdev_dbg(&cdev->gadget->dev,\n"
                "\t\t\t\"reset generic ctl ttyGS%d\\n\", gser->port_num);\n"
                "\t\tusb_ep_disable(gser->notify);\n"
                "\t}\n",
                "\tif (gser->notify->driver_data) { /* COS17_R5_F_SERIAL_FIX */\n"
                "\t\tdev_dbg(&cdev->gadget->dev,\n"
                "\t\t\t\"reset generic ctl ttyGS%d\\n\", gser->port_num);\n"
                "\t\tusb_ep_disable(gser->notify);\n"
                "\t\tgser->notify->driver_data = NULL;\n"
                "\t}\n",
            ),
            (
                "\t\tif (config_ep_by_speed(cdev->gadget, f, gser->port.in) ||\n"
                "\t\t    config_ep_by_speed(cdev->gadget, f, gser->port.out)) {\n"
                "\t\t\tgser->port.in->desc = NULL;\n"
                "\t\t\tgser->port.out->desc = NULL;\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tgserial_connect(&gser->port, gser->port_num);\n"
                "\tgser->online = 1;\n"
                "\n"
                "\treturn rc;\n",
                "\t\tif (config_ep_by_speed(cdev->gadget, f, gser->port.in) ||\n"
                "\t\t    config_ep_by_speed(cdev->gadget, f, gser->port.out)) {\n"
                "\t\t\tgser->port.in->desc = NULL;\n"
                "\t\t\tgser->port.out->desc = NULL;\n"
                "\t\t\tusb_ep_disable(gser->notify);\n"
                "\t\t\tgser->notify->driver_data = NULL;\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\trc = gserial_connect(&gser->port, gser->port_num);\n"
                "\tif (rc) {\n"
                "\t\tusb_ep_disable(gser->notify);\n"
                "\t\tgser->notify->driver_data = NULL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tgser->online = 1;\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tmemcpy(buf, data, length);\n"
                "\n"
                "\tstatus = usb_ep_queue(ep, req, GFP_ATOMIC);\n"
                "\tif (status < 0) {\n",
                "\tmemcpy(buf, data, length);\n"
                "\n"
                "\tspin_unlock(&gser->lock);\n"
                "\tstatus = usb_ep_queue(ep, req, GFP_ATOMIC);\n"
                "\tspin_lock(&gser->lock);\n"
                "\tif (status < 0) {\n",
            ),
            (
                "static void gser_unbind(struct usb_configuration *c, struct usb_function *f)\n"
                "{\n"
                "\tstruct f_gser *gser = func_to_gser(f);\n"
                "\n"
                "\tusb_free_all_descriptors(f);\n"
                "\tgs_free_req(gser->notify, gser->notify_req);\n"
                "}\n",
                "static void gser_unbind(struct usb_configuration *c, struct usb_function *f)\n"
                "{\n"
                "\tstruct f_gser *gser = func_to_gser(f);\n"
                "\n"
                "\tgser_string_defs[0].id = 0;\n"
                "\tusb_free_all_descriptors(f);\n"
                "\tif (gser->notify_req) {\n"
                "\t\tgs_free_req(gser->notify, gser->notify_req);\n"
                "\t\tgser->notify_req = NULL;\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 21. drivers/usb/gadget/function/f_hid.c — preserves COS17_R2_FHID_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_hid.c",
        "/* COS17_R5_F_HID_FIX */",
        "f_hid.c fix write deadlock/req leak/config NULL, EP0 4096B OOB, disable NULL, and set_alt req leak",
        [
            (
                "#define WRITE_COND (!hidg->write_pending)\n"
                "try_again:\n"
                "\t/* write queue */\n",
                "#define WRITE_COND (!hidg->write_pending) /* COS17_R5_F_HID_FIX */\n"
                "\t/* write queue */\n",
            ),
            (
                "\tif (!req) {\n"
                "\t\tERROR(hidg->func.config->cdev, \"hidg->req is NULL\\n\");\n"
                "\t\tstatus = -ESHUTDOWN;\n"
                "\t\tgoto release_write_pending;\n"
                "\t}\n"
                "\n"
                "\tstatus = copy_from_user(req->buf, buffer, count);\n"
                "\tif (status != 0) {\n"
                "\t\tERROR(hidg->func.config->cdev,\n"
                "\t\t\t\"copy_from_user error\\n\");\n"
                "\t\tstatus = -EINVAL;\n"
                "\t\tgoto release_write_pending;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&hidg->write_spinlock, flags);\n"
                "\n"
                "\t/* when our function has been disabled by host */\n"
                "\tif (!hidg->req) {\n"
                "\t\tfree_ep_req(hidg->in_ep, req);\n"
                "\t\t/*\n"
                "\t\t * TODO\n"
                "\t\t * Should we fail with error here?\n"
                "\t\t */\n"
                "\t\tgoto try_again;\n"
                "\t}\n"
                "\n"
                "\treq->status   = 0;\n"
                "\treq->zero     = 1;\n"
                "\treq->length   = count;\n"
                "\treq->complete = f_hidg_req_complete;\n"
                "\treq->context  = hidg;\n"
                "\n"
                "\tspin_unlock_irqrestore(&hidg->write_spinlock, flags);\n"
                "\n"
                "\tif (!hidg->in_ep->enabled) {\n"
                "\t\tERROR(hidg->func.config->cdev, \"in_ep is disabled\\n\");\n"
                "\t\tstatus = -ESHUTDOWN;\n"
                "\t\tgoto release_write_pending;\n"
                "\t}\n"
                "\n"
                "\tstatus = usb_ep_queue(hidg->in_ep, req, GFP_ATOMIC);\n"
                "\tif (status < 0)\n"
                "\t\tgoto release_write_pending;\n"
                "\telse\n"
                "\t\tstatus = count;\n"
                "\n"
                "\treturn status;\n"
                "release_write_pending:\n"
                "\tspin_lock_irqsave(&hidg->write_spinlock, flags);\n"
                "\thidg->write_pending = 0;\n"
                "\tspin_unlock_irqrestore(&hidg->write_spinlock, flags);\n",
                "\tif (!req) {\n"
                "\t\tif (hidg->func.config)\n"
                "\t\t\tERROR(hidg->func.config->cdev, \"hidg->req is NULL\\n\");\n"
                "\t\tstatus = -ESHUTDOWN;\n"
                "\t\tgoto release_write_pending;\n"
                "\t}\n"
                "\n"
                "\tstatus = copy_from_user(req->buf, buffer, count);\n"
                "\tif (status != 0) {\n"
                "\t\tif (hidg->func.config)\n"
                "\t\t\tERROR(hidg->func.config->cdev,\n"
                "\t\t\t\t\"copy_from_user error\\n\");\n"
                "\t\tstatus = -EINVAL;\n"
                "\t\tgoto release_write_pending;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&hidg->write_spinlock, flags);\n"
                "\n"
                "\t/* when our function has been disabled by host */\n"
                "\tif (!hidg->req) {\n"
                "\t\tfree_ep_req(hidg->in_ep, req);\n"
                "\t\treq = NULL;\n"
                "\t\tspin_unlock_irqrestore(&hidg->write_spinlock, flags);\n"
                "\t\tstatus = -ESHUTDOWN;\n"
                "\t\tgoto release_write_pending;\n"
                "\t}\n"
                "\n"
                "\tif (!hidg->in_ep->enabled) {\n"
                "\t\tspin_unlock_irqrestore(&hidg->write_spinlock, flags);\n"
                "\t\tif (hidg->func.config)\n"
                "\t\t\tERROR(hidg->func.config->cdev, \"in_ep is disabled\\n\");\n"
                "\t\tstatus = -ESHUTDOWN;\n"
                "\t\tgoto release_write_pending;\n"
                "\t}\n"
                "\n"
                "\treq->status   = 0;\n"
                "\treq->zero     = 1;\n"
                "\treq->length   = count;\n"
                "\treq->complete = f_hidg_req_complete;\n"
                "\treq->context  = hidg;\n"
                "\n"
                "\tspin_unlock_irqrestore(&hidg->write_spinlock, flags);\n"
                "\n"
                "\tstatus = usb_ep_queue(hidg->in_ep, req, GFP_ATOMIC);\n"
                "\tif (status < 0)\n"
                "\t\tgoto release_write_pending;\n"
                "\telse\n"
                "\t\tstatus = count;\n"
                "\n"
                "\treturn status;\n"
                "release_write_pending:\n"
                "\tspin_lock_irqsave(&hidg->write_spinlock, flags);\n"
                "\tif (req && hidg->req != req)\n"
                "\t\tfree_ep_req(hidg->in_ep, req);\n"
                "\thidg->write_pending = 0;\n"
                "\tspin_unlock_irqrestore(&hidg->write_spinlock, flags);\n",
            ),
            (
                "\t\tlength = min_t(unsigned, length, hidg->report_length);\n"
                "\t\tmemset(req->buf, 0x0, length);\n",
                "\t\tlength = min_t(unsigned, length,\n"
                "\t\t\t       min_t(unsigned, hidg->report_length,\n"
                "\t\t\t\t     USB_COMP_EP0_BUFSIZ));\n"
                "\t\tmemset(req->buf, 0x0, length);\n",
            ),
            (
                "\t\tif (hidg->use_out_ep)\n"
                "\t\t\tgoto stall;\n"
                "\t\treq->complete = hidg_ssreport_complete;\n",
                "\t\tif (hidg->use_out_ep || length > USB_COMP_EP0_BUFSIZ)\n"
                "\t\t\tgoto stall;\n"
                "\t\treq->complete = hidg_ssreport_complete;\n",
            ),
            (
                "\t\t\tlength = min_t(unsigned short, length,\n"
                "\t\t\t\t\t\t   hidg->report_desc_length);\n"
                "\t\t\tmemcpy(req->buf, hidg->report_desc, length);\n",
                "\t\t\tif (!hidg->report_desc)\n"
                "\t\t\t\tgoto stall;\n"
                "\t\t\tlength = min_t(unsigned short, length,\n"
                "\t\t\t\t       min_t(unsigned short,\n"
                "\t\t\t\t\t     hidg->report_desc_length,\n"
                "\t\t\t\t\t     USB_COMP_EP0_BUFSIZ));\n"
                "\t\t\tmemcpy(req->buf, hidg->report_desc, length);\n",
            ),
            (
                "\tif (!hidg->write_pending) {\n"
                "\t\tfree_ep_req(hidg->in_ep, hidg->req);\n"
                "\t\thidg->write_pending = 1;\n"
                "\t}\n",
                "\tif (!hidg->write_pending && hidg->req) {\n"
                "\t\tfree_ep_req(hidg->in_ep, hidg->req);\n"
                "\t\thidg->write_pending = 1;\n"
                "\t}\n",
            ),
            (
                "\t\t\t\tif (status) {\n"
                "\t\t\t\t\tERROR(cdev, \"%s queue req --> %d\\n\",\n"
                "\t\t\t\t\t\thidg->out_ep->name, status);\n"
                "\t\t\t\t\tfree_ep_req(hidg->out_ep, req);\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tstatus = -ENOMEM;\n"
                "\t\t\t\tgoto disable_out_ep;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (hidg->in_ep != NULL) {\n"
                "\t\tspin_lock_irqsave(&hidg->write_spinlock, flags);\n"
                "\t\thidg->req = req_in;\n",
                "\t\t\t\tif (status) {\n"
                "\t\t\t\t\tERROR(cdev, \"%s queue req --> %d\\n\",\n"
                "\t\t\t\t\t\thidg->out_ep->name, status);\n"
                "\t\t\t\t\tfree_ep_req(hidg->out_ep, req);\n"
                "\t\t\t\t\tgoto disable_out_ep;\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tstatus = -ENOMEM;\n"
                "\t\t\t\tgoto disable_out_ep;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (hidg->in_ep != NULL) {\n"
                "\t\tspin_lock_irqsave(&hidg->write_spinlock, flags);\n"
                "\t\tif (!hidg->write_pending && hidg->req)\n"
                "\t\t\tfree_ep_req(hidg->in_ep, hidg->req);\n"
                "\t\thidg->req = req_in;\n",
            ),
        ],
    )

    # =========================================================================
    # 22. drivers/usb/gadget/function/u_audio.c — free_ep race, card_free UAF, spinlock reinit, EP/div0
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/u_audio.c",
        "/* COS17_R5_U_AUDIO_FIX */",
        "u_audio.c fix free_ep ordering, snd_card_free_when_closed UAF, spinlock reinit, and EP/div0 guards",
        [
            (
                "struct snd_uac_chip {\n"
                "\tstruct g_audio *audio_dev;\n"
                "\n"
                "\tstruct uac_rtd_params p_prm;\n",
                "struct snd_uac_chip {\n"
                "\tstruct g_audio *audio_dev; /* COS17_R5_U_AUDIO_FIX */\n"
                "\tstruct uac_params params;\n"
                "\n"
                "\tstruct uac_rtd_params p_prm;\n",
            ),
            (
                "static int uac_pcm_trigger(struct snd_pcm_substream *substream, int cmd)\n"
                "{\n"
                "\tstruct snd_uac_chip *uac = snd_pcm_substream_chip(substream);\n"
                "\tstruct uac_rtd_params *prm;\n"
                "\tstruct g_audio *audio_dev;\n"
                "\tstruct uac_params *params;\n"
                "\tunsigned long flags;\n"
                "\tint err = 0;\n"
                "\n"
                "\taudio_dev = uac->audio_dev;\n"
                "\tparams = &audio_dev->params;\n",
                "static int uac_pcm_trigger(struct snd_pcm_substream *substream, int cmd)\n"
                "{\n"
                "\tstruct snd_uac_chip *uac = snd_pcm_substream_chip(substream);\n"
                "\tstruct uac_rtd_params *prm;\n"
                "\tstruct uac_params *params;\n"
                "\tunsigned long flags;\n"
                "\tint err = 0;\n"
                "\n"
                "\tparams = &uac->params;\n",
            ),
            (
                "\tstruct snd_uac_chip *uac = snd_pcm_substream_chip(substream);\n"
                "\tstruct snd_pcm_runtime *runtime = substream->runtime;\n"
                "\tstruct g_audio *audio_dev;\n"
                "\tstruct uac_params *params;\n"
                "\tint p_ssize, c_ssize;\n"
                "\tint p_srate, c_srate;\n"
                "\tint p_chmask, c_chmask;\n"
                "\n"
                "\taudio_dev = uac->audio_dev;\n"
                "\tparams = &audio_dev->params;\n",
                "\tstruct snd_uac_chip *uac = snd_pcm_substream_chip(substream);\n"
                "\tstruct snd_pcm_runtime *runtime = substream->runtime;\n"
                "\tstruct uac_params *params;\n"
                "\tint p_ssize, c_ssize;\n"
                "\tint p_srate, c_srate;\n"
                "\tint p_chmask, c_chmask;\n"
                "\n"
                "\tparams = &uac->params;\n",
            ),
            (
                "\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK) {\n"
                "\t\tspin_lock_init(&uac->p_prm.lock);\n"
                "\t\truntime->hw.rate_min = p_srate;\n",
                "\tif (substream->stream == SNDRV_PCM_STREAM_PLAYBACK) {\n"
                "\t\truntime->hw.rate_min = p_srate;\n",
            ),
            (
                "\t} else {\n"
                "\t\tspin_lock_init(&uac->c_prm.lock);\n"
                "\t\truntime->hw.rate_min = c_srate;\n",
                "\t} else {\n"
                "\t\truntime->hw.rate_min = c_srate;\n",
            ),
            (
                "\tif (!prm->ep_enabled)\n"
                "\t\treturn;\n"
                "\n"
                "\taudio_dev = uac->audio_dev;\n"
                "\tparams = &audio_dev->params;\n"
                "\n"
                "\tfor (i = 0; i < params->req_number; i++) {\n"
                "\t\tif (prm->ureq[i].req) {\n"
                "\t\t\tif (usb_ep_dequeue(ep, prm->ureq[i].req))\n"
                "\t\t\t\tusb_ep_free_request(ep, prm->ureq[i].req);\n"
                "\t\t\t/*\n"
                "\t\t\t * If usb_ep_dequeue() cannot successfully dequeue the\n"
                "\t\t\t * request, the request will be freed by the completion\n"
                "\t\t\t * callback.\n"
                "\t\t\t */\n"
                "\n"
                "\t\t\tprm->ureq[i].req = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tprm->ep_enabled = false;\n",
                "\tif (!prm->ep_enabled)\n"
                "\t\treturn;\n"
                "\n"
                "\tprm->ep_enabled = false;\n"
                "\n"
                "\taudio_dev = uac->audio_dev;\n"
                "\tparams = &audio_dev->params;\n"
                "\n"
                "\tfor (i = 0; i < params->req_number; i++) {\n"
                "\t\tif (prm->ureq[i].req) {\n"
                "\t\t\tif (usb_ep_dequeue(ep, prm->ureq[i].req))\n"
                "\t\t\t\tusb_ep_free_request(ep, prm->ureq[i].req);\n"
                "\t\t\t/*\n"
                "\t\t\t * If usb_ep_dequeue() cannot successfully dequeue the\n"
                "\t\t\t * request, the request will be freed by the completion\n"
                "\t\t\t * callback.\n"
                "\t\t\t */\n"
                "\n"
                "\t\t\tprm->ureq[i].req = NULL;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tint req_len, i;\n"
                "\n"
                "\tep = audio_dev->out_ep;\n"
                "\tprm = &uac->c_prm;\n"
                "\tconfig_ep_by_speed(gadget, &audio_dev->func, ep);\n"
                "\treq_len = prm->max_psize;\n"
                "\n"
                "\tprm->ep_enabled = true;\n"
                "\tusb_ep_enable(ep);\n",
                "\tint req_len, i, err;\n"
                "\n"
                "\tep = audio_dev->out_ep;\n"
                "\tprm = &uac->c_prm;\n"
                "\terr = config_ep_by_speed(gadget, &audio_dev->func, ep);\n"
                "\tif (err)\n"
                "\t\treturn err;\n"
                "\treq_len = prm->max_psize;\n"
                "\n"
                "\terr = usb_ep_enable(ep);\n"
                "\tif (err)\n"
                "\t\treturn err;\n"
                "\tprm->ep_enabled = true;\n",
            ),
            (
                "\tint req_len, i;\n"
                "\n"
                "\tep = audio_dev->in_ep;\n"
                "\tprm = &uac->p_prm;\n"
                "\tconfig_ep_by_speed(gadget, &audio_dev->func, ep);\n"
                "\n"
                "\tep_desc = ep->desc;\n"
                "\n"
                "\t/* pre-calculate the playback endpoint's interval */\n"
                "\tif (gadget->speed == USB_SPEED_FULL)\n"
                "\t\tfactor = 1000;\n"
                "\telse\n"
                "\t\tfactor = 8000;\n"
                "\n"
                "\t/* pre-compute some values for iso_complete() */\n"
                "\tuac->p_framesize = params->p_ssize *\n"
                "\t\t\t    num_channels(params->p_chmask);\n"
                "\trate = params->p_srate * uac->p_framesize;\n"
                "\tuac->p_interval = factor / (1 << (ep_desc->bInterval - 1));\n"
                "\tuac->p_pktsize = min_t(unsigned int, rate / uac->p_interval,\n"
                "\t\t\t\tprm->max_psize);\n"
                "\n"
                "\tif (uac->p_pktsize < prm->max_psize)\n"
                "\t\tuac->p_pktsize_residue = rate % uac->p_interval;\n"
                "\telse\n"
                "\t\tuac->p_pktsize_residue = 0;\n"
                "\n"
                "\treq_len = uac->p_pktsize;\n"
                "\tuac->p_residue = 0;\n"
                "\n"
                "\tprm->ep_enabled = true;\n"
                "\tusb_ep_enable(ep);\n",
                "\tint req_len, i, err;\n"
                "\n"
                "\tep = audio_dev->in_ep;\n"
                "\tprm = &uac->p_prm;\n"
                "\terr = config_ep_by_speed(gadget, &audio_dev->func, ep);\n"
                "\tif (err)\n"
                "\t\treturn err;\n"
                "\n"
                "\tep_desc = ep->desc;\n"
                "\tif (!ep_desc || !ep_desc->bInterval)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* pre-calculate the playback endpoint's interval */\n"
                "\tif (gadget->speed == USB_SPEED_FULL)\n"
                "\t\tfactor = 1000;\n"
                "\telse\n"
                "\t\tfactor = 8000;\n"
                "\n"
                "\t/* pre-compute some values for iso_complete() */\n"
                "\tuac->p_framesize = params->p_ssize *\n"
                "\t\t\t    num_channels(params->p_chmask);\n"
                "\trate = params->p_srate * uac->p_framesize;\n"
                "\tuac->p_interval = factor / (1 << (ep_desc->bInterval - 1));\n"
                "\tif (!uac->p_interval)\n"
                "\t\treturn -EINVAL;\n"
                "\tuac->p_pktsize = min_t(unsigned int, rate / uac->p_interval,\n"
                "\t\t\t\tprm->max_psize);\n"
                "\n"
                "\tif (uac->p_pktsize < prm->max_psize)\n"
                "\t\tuac->p_pktsize_residue = rate % uac->p_interval;\n"
                "\telse\n"
                "\t\tuac->p_pktsize_residue = 0;\n"
                "\n"
                "\treq_len = uac->p_pktsize;\n"
                "\tuac->p_residue = 0;\n"
                "\n"
                "\terr = usb_ep_enable(ep);\n"
                "\tif (err)\n"
                "\t\treturn err;\n"
                "\tprm->ep_enabled = true;\n",
            ),
            (
                "int g_audio_setup(struct g_audio *g_audio, const char *pcm_name,\n"
                "\t\t\t\t\tconst char *card_name)\n"
                "{\n"
                "\tstruct snd_uac_chip *uac;\n"
                "\tstruct snd_card *card;\n"
                "\tstruct snd_pcm *pcm;\n"
                "\tstruct uac_params *params;\n"
                "\tint p_chmask, c_chmask;\n"
                "\tint err;\n"
                "\n"
                "\tif (!g_audio)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tuac = kzalloc(sizeof(*uac), GFP_KERNEL);\n"
                "\tif (!uac)\n"
                "\t\treturn -ENOMEM;\n"
                "\tg_audio->uac = uac;\n"
                "\tuac->audio_dev = g_audio;\n"
                "\n"
                "\tparams = &g_audio->params;\n",
                "static void u_audio_card_free(struct snd_card *card)\n"
                "{\n"
                "\tstruct snd_uac_chip *uac = card->private_data;\n"
                "\n"
                "\tif (!uac)\n"
                "\t\treturn;\n"
                "\tkfree(uac->p_prm.ureq);\n"
                "\tkfree(uac->c_prm.ureq);\n"
                "\tkfree(uac->p_prm.rbuf);\n"
                "\tkfree(uac->c_prm.rbuf);\n"
                "\tkfree(uac);\n"
                "}\n"
                "\n"
                "int g_audio_setup(struct g_audio *g_audio, const char *pcm_name,\n"
                "\t\t\t\t\tconst char *card_name)\n"
                "{\n"
                "\tstruct snd_uac_chip *uac;\n"
                "\tstruct snd_card *card;\n"
                "\tstruct snd_pcm *pcm;\n"
                "\tstruct uac_params *params;\n"
                "\tint p_chmask, c_chmask;\n"
                "\tint err;\n"
                "\n"
                "\tif (!g_audio)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tuac = kzalloc(sizeof(*uac), GFP_KERNEL);\n"
                "\tif (!uac)\n"
                "\t\treturn -ENOMEM;\n"
                "\tspin_lock_init(&uac->p_prm.lock);\n"
                "\tspin_lock_init(&uac->c_prm.lock);\n"
                "\tg_audio->uac = uac;\n"
                "\tuac->audio_dev = g_audio;\n"
                "\tuac->params = g_audio->params;\n"
                "\n"
                "\tparams = &uac->params;\n",
            ),
            (
                "\tstrlcpy(card->driver, card_name, sizeof(card->driver));\n"
                "\tstrlcpy(card->shortname, card_name, sizeof(card->shortname));\n"
                "\tsprintf(card->longname, \"%s %i\", card_name, card->dev->id);\n"
                "\n"
                "\tsnd_pcm_lib_preallocate_pages_for_all(pcm, SNDRV_DMA_TYPE_CONTINUOUS,\n"
                "\t\tsnd_dma_continuous_data(GFP_KERNEL), 0, BUFF_SIZE_MAX);\n"
                "\n"
                "\terr = snd_card_register(card);\n"
                "\n"
                "\tif (!err)\n"
                "\t\treturn 0;\n"
                "\n"
                "snd_fail:\n"
                "\tsnd_card_free(card);\n"
                "fail:\n"
                "\tkfree(uac->p_prm.ureq);\n"
                "\tkfree(uac->c_prm.ureq);\n"
                "\tkfree(uac->p_prm.rbuf);\n"
                "\tkfree(uac->c_prm.rbuf);\n"
                "\tkfree(uac);\n"
                "\n"
                "\treturn err;\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(g_audio_setup);\n"
                "\n"
                "void g_audio_cleanup(struct g_audio *g_audio)\n"
                "{\n"
                "\tstruct snd_uac_chip *uac;\n"
                "\tstruct snd_card *card;\n"
                "\n"
                "\tif (!g_audio || !g_audio->uac)\n"
                "\t\treturn;\n"
                "\n"
                "\tuac = g_audio->uac;\n"
                "\tg_audio->uac = NULL;\n"
                "\n"
                "\tcard = uac->card;\n"
                "\tif (card)\n"
                "\t\tsnd_card_free_when_closed(card);\n"
                "\n"
                "\tkfree(uac->p_prm.ureq);\n"
                "\tkfree(uac->c_prm.ureq);\n"
                "\tkfree(uac->p_prm.rbuf);\n"
                "\tkfree(uac->c_prm.rbuf);\n"
                "\tkfree(uac);\n"
                "}\n",
                "\tstrlcpy(card->driver, card_name, sizeof(card->driver));\n"
                "\tstrlcpy(card->shortname, card_name, sizeof(card->shortname));\n"
                "\tsnprintf(card->longname, sizeof(card->longname), \"%s %i\",\n"
                "\t\t card_name, card->dev->id);\n"
                "\n"
                "\tsnd_pcm_lib_preallocate_pages_for_all(pcm, SNDRV_DMA_TYPE_CONTINUOUS,\n"
                "\t\tsnd_dma_continuous_data(GFP_KERNEL), 0, BUFF_SIZE_MAX);\n"
                "\n"
                "\terr = snd_card_register(card);\n"
                "\tif (!err) {\n"
                "\t\tcard->private_data = uac;\n"
                "\t\tcard->private_free = u_audio_card_free;\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "snd_fail:\n"
                "\tsnd_card_free(card);\n"
                "fail:\n"
                "\tg_audio->uac = NULL;\n"
                "\tkfree(uac->p_prm.ureq);\n"
                "\tkfree(uac->c_prm.ureq);\n"
                "\tkfree(uac->p_prm.rbuf);\n"
                "\tkfree(uac->c_prm.rbuf);\n"
                "\tkfree(uac);\n"
                "\n"
                "\treturn err;\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(g_audio_setup);\n"
                "\n"
                "void g_audio_cleanup(struct g_audio *g_audio)\n"
                "{\n"
                "\tstruct snd_uac_chip *uac;\n"
                "\tstruct snd_card *card;\n"
                "\n"
                "\tif (!g_audio || !g_audio->uac)\n"
                "\t\treturn;\n"
                "\n"
                "\tuac = g_audio->uac;\n"
                "\tg_audio->uac = NULL;\n"
                "\tuac->audio_dev = NULL;\n"
                "\n"
                "\tcard = uac->card;\n"
                "\tif (card) {\n"
                "\t\tsnd_card_free_when_closed(card);\n"
                "\t} else {\n"
                "\t\tkfree(uac->p_prm.ureq);\n"
                "\t\tkfree(uac->c_prm.ureq);\n"
                "\t\tkfree(uac->p_prm.rbuf);\n"
                "\t\tkfree(uac->c_prm.rbuf);\n"
                "\t\tkfree(uac);\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 23. drivers/usb/gadget/function/f_uac2.c — max_size_bw, req_number, NULL EP, EP0 OOB
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_uac2.c",
        "/* COS17_R5_F_UAC2_FIX */",
        "f_uac2.c fix u16 max_size_bw truncation, req_number==0, single-dir NULL EP, and out_rq_cur EP0 OOB",
        [
            (
                "\tu16 max_size_bw, max_size_ep;\n"
                "\tunsigned int factor;\n",
                "\tunsigned int max_size_bw; /* COS17_R5_F_UAC2_FIX */\n"
                "\tu16 max_size_ep;\n"
                "\tunsigned int factor;\n",
            ),
            (
                "\tep_desc->wMaxPacketSize = cpu_to_le16(min_t(u16, max_size_bw,\n"
                "\t\t\t\t\t\t    max_size_ep));\n",
                "\tep_desc->wMaxPacketSize = cpu_to_le16(min_t(unsigned int, max_size_bw,\n"
                "\t\t\t\t\t\t    max_size_ep));\n",
            ),
            (
                "\t} else if (!opts->c_srate) {\n"
                "\t\tdev_err(dev, \"Error: incorrect capture sampling rate\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\t} else if (!opts->c_srate) {\n"
                "\t\tdev_err(dev, \"Error: incorrect capture sampling rate\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t} else if (!opts->req_number) {\n"
                "\t\tdev_err(dev, \"Error: incorrect req_number\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (intf == uac2->as_out_intf) {\n"
                "\t\tuac2->as_out_alt = alt;\n"
                "\n"
                "\t\tif (alt)\n"
                "\t\t\tret = u_audio_start_capture(&uac2->g_audio);\n"
                "\t\telse\n"
                "\t\t\tu_audio_stop_capture(&uac2->g_audio);\n"
                "\t} else if (intf == uac2->as_in_intf) {\n",
                "\tif (uac2->g_audio.out_ep && intf == uac2->as_out_intf) {\n"
                "\t\tuac2->as_out_alt = alt;\n"
                "\n"
                "\t\tif (alt)\n"
                "\t\t\tret = u_audio_start_capture(&uac2->g_audio);\n"
                "\t\telse\n"
                "\t\t\tu_audio_stop_capture(&uac2->g_audio);\n"
                "\t} else if (uac2->g_audio.in_ep && intf == uac2->as_in_intf) {\n",
            ),
            (
                "\tif (intf == uac2->ac_intf)\n"
                "\t\treturn uac2->ac_alt;\n"
                "\telse if (intf == uac2->as_out_intf)\n"
                "\t\treturn uac2->as_out_alt;\n"
                "\telse if (intf == uac2->as_in_intf)\n"
                "\t\treturn uac2->as_in_alt;\n",
                "\tif (intf == uac2->ac_intf)\n"
                "\t\treturn uac2->ac_alt;\n"
                "\telse if (uac2->g_audio.out_ep && intf == uac2->as_out_intf)\n"
                "\t\treturn uac2->as_out_alt;\n"
                "\telse if (uac2->g_audio.in_ep && intf == uac2->as_in_intf)\n"
                "\t\treturn uac2->as_in_alt;\n",
            ),
            (
                "\tif (control_selector == UAC2_CS_CONTROL_SAM_FREQ)\n"
                "\t\treturn w_length;\n",
                "\tif (control_selector == UAC2_CS_CONTROL_SAM_FREQ &&\n"
                "\t    w_length <= USB_COMP_EP0_BUFSIZ)\n"
                "\t\treturn w_length;\n",
            ),
        ],
    )

    # =========================================================================
    # 24. drivers/usb/gadget/function/f_midi.c — dup ssp_desc, alsa_show NULL/UAF, work UAF, complete, validation
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_midi.c",
        "/* COS17_R5_F_MIDI_FIX */",
        "f_midi.c fix dup ssp_descriptors leak, alsa_show NULL/UAF, midi->work UAF, complete req, and alloc/set_alt",
        [
            (
                "\tcase -EOVERFLOW:\t/* buffer overrun on read means that\n"
                "\t\t\t\t * we didn't provide a big enough buffer.\n"
                "\t\t\t\t */\n"
                "\tdefault:\n"
                "\t\tDBG(cdev, \"%s complete --> %d, %d/%d\\n\", ep->name,\n"
                "\t\t\t\tstatus, req->actual, req->length);\n"
                "\t\tbreak;\n"
                "\tcase -EREMOTEIO:\t/* short read */\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tstatus = usb_ep_queue(ep, req, GFP_ATOMIC);\n"
                "\tif (status) {\n"
                "\t\tERROR(cdev, \"kill %s:  resubmit %d bytes --> %d\\n\",\n"
                "\t\t\t\tep->name, req->length, status);\n"
                "\t\tusb_ep_set_halt(ep);\n"
                "\t\t/* FIXME recover later ... somehow */\n"
                "\t}\n",
                "\tcase -EOVERFLOW:\t/* buffer overrun on read means that\n"
                "\t\t\t\t * we didn't provide a big enough buffer.\n"
                "\t\t\t\t */\n"
                "\tdefault: /* COS17_R5_F_MIDI_FIX */\n"
                "\t\tDBG(cdev, \"%s complete --> %d, %d/%d\\n\", ep->name,\n"
                "\t\t\t\tstatus, req->actual, req->length);\n"
                "\t\tif (ep == midi->in_ep) {\n"
                "\t\t\treq->length = 0;\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\tcase -EREMOTEIO:\t/* short read */\n"
                "\t\tif (ep == midi->in_ep) {\n"
                "\t\t\treq->length = 0;\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tstatus = usb_ep_queue(ep, req, GFP_ATOMIC);\n"
                "\tif (status) {\n"
                "\t\tERROR(cdev, \"kill %s:  resubmit %d bytes --> %d\\n\",\n"
                "\t\t\t\tep->name, req->length, status);\n"
                "\t\tusb_ep_set_halt(ep);\n"
                "\t\tfree_ep_req(ep, req);\n"
                "\t\t/* FIXME recover later ... somehow */\n"
                "\t}\n",
            ),
            (
                "\terr = f_midi_start_ep(midi, f, midi->out_ep);\n"
                "\tif (err)\n"
                "\t\treturn err;\n"
                "\n"
                "\t/* pre-allocate write usb requests to use on f_midi_transmit. */\n"
                "\twhile (kfifo_avail(&midi->in_req_fifo)) {\n"
                "\t\tstruct usb_request *req =\n"
                "\t\t\tmidi_alloc_ep_req(midi->in_ep, midi->buflen);\n"
                "\n"
                "\t\tif (req == NULL)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\n"
                "\t\treq->length = 0;\n"
                "\t\treq->complete = f_midi_complete;\n"
                "\n"
                "\t\tkfifo_put(&midi->in_req_fifo, req);\n"
                "\t}\n"
                "\n"
                "\t/* allocate a bunch of read buffers and queue them all at once. */\n"
                "\tfor (i = 0; i < midi->qlen && err == 0; i++) {\n"
                "\t\tstruct usb_request *req =\n"
                "\t\t\tmidi_alloc_ep_req(midi->out_ep, midi->buflen);\n"
                "\n"
                "\t\tif (req == NULL)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\n"
                "\t\treq->complete = f_midi_complete;\n"
                "\t\terr = usb_ep_queue(midi->out_ep, req, GFP_ATOMIC);\n"
                "\t\tif (err) {\n"
                "\t\t\tERROR(midi, \"%s: couldn't enqueue request: %d\\n\",\n"
                "\t\t\t\t    midi->out_ep->name, err);\n"
                "\t\t\tif (req->buf != NULL)\n"
                "\t\t\t\tfree_ep_req(midi->out_ep, req);\n"
                "\t\t\treturn err;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\terr = f_midi_start_ep(midi, f, midi->out_ep);\n"
                "\tif (err) {\n"
                "\t\tusb_ep_disable(midi->in_ep);\n"
                "\t\treturn err;\n"
                "\t}\n"
                "\n"
                "\t/* pre-allocate write usb requests to use on f_midi_transmit. */\n"
                "\twhile (kfifo_avail(&midi->in_req_fifo)) {\n"
                "\t\tstruct usb_request *req =\n"
                "\t\t\tmidi_alloc_ep_req(midi->in_ep, midi->buflen);\n"
                "\n"
                "\t\tif (req == NULL) {\n"
                "\t\t\terr = -ENOMEM;\n"
                "\t\t\tgoto err_cleanup;\n"
                "\t\t}\n"
                "\n"
                "\t\treq->length = 0;\n"
                "\t\treq->complete = f_midi_complete;\n"
                "\n"
                "\t\tkfifo_put(&midi->in_req_fifo, req);\n"
                "\t}\n"
                "\n"
                "\t/* allocate a bunch of read buffers and queue them all at once. */\n"
                "\tfor (i = 0; i < midi->qlen && err == 0; i++) {\n"
                "\t\tstruct usb_request *req =\n"
                "\t\t\tmidi_alloc_ep_req(midi->out_ep, midi->buflen);\n"
                "\n"
                "\t\tif (req == NULL) {\n"
                "\t\t\terr = -ENOMEM;\n"
                "\t\t\tgoto err_cleanup;\n"
                "\t\t}\n"
                "\n"
                "\t\treq->complete = f_midi_complete;\n"
                "\t\terr = usb_ep_queue(midi->out_ep, req, GFP_ATOMIC);\n"
                "\t\tif (err) {\n"
                "\t\t\tERROR(midi, \"%s: couldn't enqueue request: %d\\n\",\n"
                "\t\t\t\t    midi->out_ep->name, err);\n"
                "\t\t\tif (req->buf != NULL)\n"
                "\t\t\t\tfree_ep_req(midi->out_ep, req);\n"
                "\t\t\tgoto err_cleanup;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_cleanup:\n"
                "\tusb_ep_disable(midi->out_ep);\n"
                "\tusb_ep_disable(midi->in_ep);\n"
                "\t{\n"
                "\t\tstruct usb_request *req;\n"
                "\t\twhile (kfifo_get(&midi->in_req_fifo, &req))\n"
                "\t\t\tfree_ep_req(midi->in_ep, req);\n"
                "\t}\n"
                "\treturn err;\n"
                "}\n",
            ),
            (
                "\t\tif (gadget_is_superspeed_plus(c->cdev->gadget)) {\n"
                "\t\t\tf->ssp_descriptors = usb_copy_descriptors(midi_function);\n"
                "\t\t\tif (!f->ssp_descriptors)\n"
                "\t\t\t\tgoto fail_f_midi;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (gadget_is_superspeed_plus(c->cdev->gadget)) {\n"
                "\t\tf->ssp_descriptors = usb_copy_descriptors(midi_function);\n"
                "\t\tif (!f->ssp_descriptors)\n"
                "\t\t\tgoto fail_f_midi;\n"
                "\t}\n",
                "\t\tif (gadget_is_superspeed_plus(c->cdev->gadget)) {\n"
                "\t\t\tf->ssp_descriptors = usb_copy_descriptors(midi_function);\n"
                "\t\t\tif (!f->ssp_descriptors)\n"
                "\t\t\t\tgoto fail_f_midi;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "static void f_midi_free_inst(struct usb_function_instance *f)\n"
                "{\n"
                "\tstruct f_midi_opts *opts;\n"
                "\tbool free = false;\n"
                "\n"
                "\topts = container_of(f, struct f_midi_opts, func_inst);\n"
                "\n"
                "\tmutex_lock(&opts->lock);\n"
                "\tif (!--opts->refcnt) {\n"
                "\t\tfree = true;\n"
                "\t}\n"
                "\tmutex_unlock(&opts->lock);\n"
                "\n"
                "\tif (free) {\n"
                "\t\tif (opts->id_allocated)\n"
                "\t\t\tkfree(opts->id);\n"
                "\t\tkfree(opts);\n"
                "\t}\n"
                "}\n"
                "\n"
                "#ifdef CONFIG_USB_CONFIGFS_UEVENT\n"
                "extern struct device *create_function_device(char *name);\n"
                "static ssize_t alsa_show(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, char *buf)\n"
                "{\n"
                "\tstruct usb_function_instance *fi_midi = dev_get_drvdata(dev);\n"
                "\tstruct f_midi *midi;\n"
                "\n"
                "\tif (!fi_midi->f)\n"
                "\t\tdev_warn(dev, \"f_midi: function not set\\n\");\n"
                "\n"
                "\tif (fi_midi && fi_midi->f) {\n"
                "\t\tmidi = func_to_midi(fi_midi->f);\n"
                "\t\tif (midi->rmidi && midi->card && midi->rmidi->card)\n"
                "\t\t\treturn sprintf(buf, \"%d %d\\n\",\n"
                "\t\t\tmidi->rmidi->card->number, midi->rmidi->device);\n"
                "\t}\n"
                "\n"
                "\t/* print PCM card and device numbers */\n"
                "\treturn sprintf(buf, \"%d %d\\n\", -1, -1);\n"
                "}\n"
                "\n"
                "static DEVICE_ATTR(alsa, S_IRUGO, alsa_show, NULL);\n"
                "\n"
                "static struct device_attribute *alsa_function_attributes[] = {\n"
                "\t&dev_attr_alsa,\n"
                "\tNULL\n"
                "};\n"
                "\n"
                "static int create_alsa_device(struct usb_function_instance *fi)\n"
                "{\n"
                "\tstruct device *dev;\n"
                "\tstruct device_attribute **attrs;\n"
                "\tstruct device_attribute *attr;\n"
                "\tint err = 0;\n"
                "\n"
                "\tdev = create_function_device(\"f_midi\");\n"
                "\tif (IS_ERR(dev))\n"
                "\t\treturn PTR_ERR(dev);\n"
                "\n"
                "\tattrs = alsa_function_attributes;\n"
                "\tif (attrs) {\n"
                "\t\twhile ((attr = *attrs++) && !err)\n"
                "\t\t\terr = device_create_file(dev, attr);\n"
                "\t\tif (err) {\n"
                "\t\t\tdevice_destroy(dev->class, dev->devt);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tdev_set_drvdata(dev, fi);\n"
                "\treturn 0;\n"
                "}\n"
                "#else\n"
                "static int create_alsa_device(struct usb_function_instance *fi)\n"
                "{\n"
                "\treturn 0;\n"
                "}\n"
                "#endif\n",
                "static void destroy_alsa_device(struct usb_function_instance *fi);\n"
                "\n"
                "static void f_midi_free_inst(struct usb_function_instance *f)\n"
                "{\n"
                "\tstruct f_midi_opts *opts;\n"
                "\tbool free = false;\n"
                "\n"
                "\topts = container_of(f, struct f_midi_opts, func_inst);\n"
                "\n"
                "\tmutex_lock(&opts->lock);\n"
                "\tif (!--opts->refcnt) {\n"
                "\t\tfree = true;\n"
                "\t}\n"
                "\tmutex_unlock(&opts->lock);\n"
                "\n"
                "\tif (free) {\n"
                "\t\tdestroy_alsa_device(&opts->func_inst);\n"
                "\t\tif (opts->id_allocated)\n"
                "\t\t\tkfree(opts->id);\n"
                "\t\tkfree(opts);\n"
                "\t}\n"
                "}\n"
                "\n"
                "#ifdef CONFIG_USB_CONFIGFS_UEVENT\n"
                "extern struct device *create_function_device(char *name);\n"
                "static struct device *midi_alsa_dev;\n"
                "\n"
                "static ssize_t alsa_show(struct device *dev,\n"
                "\t\tstruct device_attribute *attr, char *buf)\n"
                "{\n"
                "\tstruct usb_function_instance *fi_midi = dev_get_drvdata(dev);\n"
                "\tstruct f_midi *midi;\n"
                "\n"
                "\tif (!fi_midi || !fi_midi->f) {\n"
                "\t\tdev_warn(dev, \"f_midi: function not set\\n\");\n"
                "\t\treturn sprintf(buf, \"%d %d\\n\", -1, -1);\n"
                "\t}\n"
                "\n"
                "\tmidi = func_to_midi(fi_midi->f);\n"
                "\tif (midi->rmidi && midi->card && midi->rmidi->card)\n"
                "\t\treturn sprintf(buf, \"%d %d\\n\",\n"
                "\t\t\tmidi->rmidi->card->number, midi->rmidi->device);\n"
                "\n"
                "\t/* print PCM card and device numbers */\n"
                "\treturn sprintf(buf, \"%d %d\\n\", -1, -1);\n"
                "}\n"
                "\n"
                "static DEVICE_ATTR(alsa, S_IRUGO, alsa_show, NULL);\n"
                "\n"
                "static struct device_attribute *alsa_function_attributes[] = {\n"
                "\t&dev_attr_alsa,\n"
                "\tNULL\n"
                "};\n"
                "\n"
                "static int create_alsa_device(struct usb_function_instance *fi)\n"
                "{\n"
                "\tstruct device *dev;\n"
                "\tstruct device_attribute **attrs;\n"
                "\tstruct device_attribute *attr;\n"
                "\tint err = 0;\n"
                "\n"
                "\tdev = create_function_device(\"f_midi\");\n"
                "\tif (IS_ERR(dev))\n"
                "\t\treturn PTR_ERR(dev);\n"
                "\n"
                "\tdev_set_drvdata(dev, fi);\n"
                "\tattrs = alsa_function_attributes;\n"
                "\tif (attrs) {\n"
                "\t\twhile ((attr = *attrs++) && !err)\n"
                "\t\t\terr = device_create_file(dev, attr);\n"
                "\t\tif (err) {\n"
                "\t\t\tdev_set_drvdata(dev, NULL);\n"
                "\t\t\tdevice_destroy(dev->class, dev->devt);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmidi_alsa_dev = dev;\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void destroy_alsa_device(struct usb_function_instance *fi)\n"
                "{\n"
                "\tif (midi_alsa_dev && dev_get_drvdata(midi_alsa_dev) == fi) {\n"
                "\t\tdev_set_drvdata(midi_alsa_dev, NULL);\n"
                "\t\tdevice_destroy(midi_alsa_dev->class, midi_alsa_dev->devt);\n"
                "\t\tmidi_alsa_dev = NULL;\n"
                "\t}\n"
                "}\n"
                "#else\n"
                "static int create_alsa_device(struct usb_function_instance *fi)\n"
                "{\n"
                "\treturn 0;\n"
                "}\n"
                "static void destroy_alsa_device(struct usb_function_instance *fi)\n"
                "{\n"
                "}\n"
                "#endif\n",
            ),
            (
                "\tmutex_lock(&opts->lock);\n"
                "\tif (!--midi->free_ref) {\n"
                "\t\tkfree(midi->id);\n"
                "\t\tkfifo_free(&midi->in_req_fifo);\n"
                "\t\tkfree(midi);\n"
                "\t\tfree = true;\n"
                "\t\topts->func_inst.f = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&opts->lock);\n"
                "\n"
                "\tif (free)\n"
                "\t\tf_midi_free_inst(&opts->func_inst);\n",
                "\tmutex_lock(&opts->lock);\n"
                "\tif (!--midi->free_ref) {\n"
                "\t\tfree = true;\n"
                "\t\topts->func_inst.f = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&opts->lock);\n"
                "\n"
                "\tif (free) {\n"
                "\t\tcancel_work_sync(&midi->work);\n"
                "\t\tkfree(midi->id);\n"
                "\t\tkfifo_free(&midi->in_req_fifo);\n"
                "\t\tkfree(midi);\n"
                "\t\tf_midi_free_inst(&opts->func_inst);\n"
                "\t}\n",
            ),
            (
                "\tif (opts->in_ports > MAX_PORTS || opts->out_ports > MAX_PORTS) {\n"
                "\t\tstatus = -EINVAL;\n"
                "\t\tgoto setup_fail;\n"
                "\t}\n",
                "\tif (opts->in_ports > MAX_PORTS || opts->out_ports > MAX_PORTS ||\n"
                "\t    opts->buflen < 4 || !opts->qlen) {\n"
                "\t\tstatus = -EINVAL;\n"
                "\t\tgoto setup_fail;\n"
                "\t}\n",
            ),
            (
                "\tspin_lock_init(&midi->transmit_lock);\n",
                "\tINIT_WORK(&midi->work, f_midi_in_work);\n"
                "\tspin_lock_init(&midi->transmit_lock);\n",
            ),
        ],
    )

    # =========================================================================
    # 25. drivers/usb/gadget/function/f_uvc.c — double-free opts, copy_desc NULL/OOB, v4l2 ret, EP/config/refcnt
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_uvc.c",
        "/* COS17_R5_F_UVC_FIX */",
        "f_uvc.c fix opts double-free, copy_descriptors NULL/ERR_PTR, v4l2 bind ret, EP/config NULL, and refcnt lock",
        [
            (
                "void uvc_function_setup_continue(struct uvc_device *uvc)\n"
                "{\n"
                "\tstruct usb_composite_dev *cdev = uvc->func.config->cdev;\n"
                "\n"
                "\tusb_composite_setup_continue(cdev);\n"
                "}\n",
                "void uvc_function_setup_continue(struct uvc_device *uvc)\n"
                "{\n"
                "\tstruct usb_composite_dev *cdev; /* COS17_R5_F_UVC_FIX */\n"
                "\n"
                "\tif (!uvc->func.config)\n"
                "\t\treturn;\n"
                "\tcdev = uvc->func.config->cdev;\n"
                "\tusb_composite_setup_continue(cdev);\n"
                "}\n",
            ),
            (
                "\t\tusb_ep_enable(uvc->control_ep);\n",
                "\t\tret = usb_ep_enable(uvc->control_ep);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n",
            ),
            (
                "\t\tret = config_ep_by_speed(f->config->cdev->gadget,\n"
                "\t\t\t\t&(uvc->func), uvc->video.ep);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\tusb_ep_enable(uvc->video.ep);\n",
                "\t\tret = config_ep_by_speed(f->config->cdev->gadget,\n"
                "\t\t\t\t&(uvc->func), uvc->video.ep);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\tret = usb_ep_enable(uvc->video.ep);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n",
            ),
            (
                "\tif (!uvc_control_desc || !uvc_streaming_cls)\n"
                "\t\treturn ERR_PTR(-ENODEV);\n",
                "\tif (!uvc_control_desc || !uvc_control_desc[0] ||\n"
                "\t    !uvc_streaming_cls || !uvc_streaming_cls[0])\n"
                "\t\treturn ERR_PTR(-ENODEV);\n",
            ),
            (
                "\tmem = kmalloc((n_desc + 1) * sizeof(*src) + bytes, GFP_KERNEL);\n"
                "\tif (mem == NULL)\n"
                "\t\treturn NULL;\n",
                "\tmem = kmalloc((n_desc + 1) * sizeof(*src) + bytes, GFP_KERNEL);\n"
                "\tif (mem == NULL)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n",
            ),
            (
                "\tif (v4l2_device_register(&cdev->gadget->dev, &uvc->v4l2_dev)) {\n"
                "\t\tuvcg_err(f, \"failed to register V4L2 device\\n\");\n"
                "\t\tgoto error;\n"
                "\t}\n",
                "\tret = v4l2_device_register(&cdev->gadget->dev, &uvc->v4l2_dev);\n"
                "\tif (ret) {\n"
                "\t\tuvcg_err(f, \"failed to register V4L2 device\\n\");\n"
                "\t\tgoto error;\n"
                "\t}\n",
            ),
            (
                "\tret = uvcg_attach_configfs(opts);\n"
                "\tif (ret < 0) {\n"
                "\t\tkfree(opts);\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\t}\n",
                "\tret = uvcg_attach_configfs(opts);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ERR_PTR(ret);\n",
            ),
            (
                "\tstruct f_uvc_opts *opts = container_of(f->fi, struct f_uvc_opts,\n"
                "\t\t\t\t\t       func_inst);\n"
                "\t--opts->refcnt;\n"
                "\tkfree(uvc);\n",
                "\tstruct f_uvc_opts *opts = container_of(f->fi, struct f_uvc_opts,\n"
                "\t\t\t\t\t       func_inst);\n"
                "\tmutex_lock(&opts->lock);\n"
                "\t--opts->refcnt;\n"
                "\tmutex_unlock(&opts->lock);\n"
                "\tkfree(uvc);\n",
            ),
        ],
    )

    # =========================================================================
    # 26. drivers/usb/gadget/function/uvc_v4l2.c — 4B stack OOB read & NULL config
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/uvc_v4l2.c",
        "/* COS17_R5_UVC_V4L2_FIX */",
        "uvc_v4l2.c clamp uvc_send_response to sizeof(data->data) and guard NULL func.config",
        [
            (
                "static int\n"
                "uvc_send_response(struct uvc_device *uvc, struct uvc_request_data *data)\n"
                "{\n"
                "\tstruct usb_composite_dev *cdev = uvc->func.config->cdev;\n"
                "\tstruct usb_request *req = uvc->control_req;\n"
                "\n"
                "\tif (data->length < 0)\n"
                "\t\treturn usb_ep_set_halt(cdev->gadget->ep0);\n"
                "\n"
                "\treq->length = min_t(unsigned int, uvc->event_length, data->length);\n"
                "\treq->zero = data->length < uvc->event_length;\n",
                "static int\n"
                "uvc_send_response(struct uvc_device *uvc, struct uvc_request_data *data)\n"
                "{\n"
                "\tstruct usb_composite_dev *cdev; /* COS17_R5_UVC_V4L2_FIX */\n"
                "\tstruct usb_request *req = uvc->control_req;\n"
                "\n"
                "\tif (!uvc->func.config || !req)\n"
                "\t\treturn -ENODEV;\n"
                "\tcdev = uvc->func.config->cdev;\n"
                "\n"
                "\tif (data->length < 0)\n"
                "\t\treturn usb_ep_set_halt(cdev->gadget->ep0);\n"
                "\n"
                "\treq->length = min3((unsigned int)uvc->event_length,\n"
                "\t\t\t   (unsigned int)data->length,\n"
                "\t\t\t   (unsigned int)sizeof(data->data));\n"
                "\treq->zero = req->length < uvc->event_length;\n",
            ),
            (
                "static int\n"
                "uvc_v4l2_querycap(struct file *file, void *fh, struct v4l2_capability *cap)\n"
                "{\n"
                "\tstruct video_device *vdev = video_devdata(file);\n"
                "\tstruct uvc_device *uvc = video_get_drvdata(vdev);\n"
                "\tstruct usb_composite_dev *cdev = uvc->func.config->cdev;\n",
                "static int\n"
                "uvc_v4l2_querycap(struct file *file, void *fh, struct v4l2_capability *cap)\n"
                "{\n"
                "\tstruct video_device *vdev = video_devdata(file);\n"
                "\tstruct uvc_device *uvc = video_get_drvdata(vdev);\n"
                "\tstruct usb_composite_dev *cdev;\n"
                "\n"
                "\tif (!uvc->func.config)\n"
                "\t\treturn -ENODEV;\n"
                "\tcdev = uvc->func.config->cdev;\n",
            ),
        ],
    )

    # =========================================================================
    # 27. drivers/usb/gadget/function/uvc_video.c — BUG_ON DoS, req_size <= 2 OOB, NULL ep->desc, init ret
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/uvc_video.c",
        "/* COS17_R5_UVC_VIDEO_FIX */",
        "uvc_video.c replace BUG_ON with -EBUSY, guard req_size<=2 & ep->desc NULL, and propagate queue_init",
        [
            (
                "\t\t/* Isochronous endpoints can't be halted. */\n"
                "\t\tif (usb_endpoint_xfer_bulk(video->ep->desc))\n"
                "\t\t\tusb_ep_set_halt(video->ep);\n",
                "\t\t/* Isochronous endpoints can't be halted. */\n"
                "\t\tif (video->ep->desc && usb_endpoint_xfer_bulk(video->ep->desc)) /* COS17_R5_UVC_VIDEO_FIX */\n"
                "\t\t\tusb_ep_set_halt(video->ep);\n",
            ),
            (
                "\tBUG_ON(video->req_size);\n"
                "\n"
                "\treq_size = video->ep->maxpacket\n"
                "\t\t * max_t(unsigned int, video->ep->maxburst, 1)\n"
                "\t\t * (video->ep->mult);\n",
                "\tif (video->req_size)\n"
                "\t\treturn -EBUSY;\n"
                "\n"
                "\tif (!video->ep->desc)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treq_size = video->ep->maxpacket\n"
                "\t\t * max_t(unsigned int, video->ep->maxburst, 1)\n"
                "\t\t * (video->ep->mult);\n"
                "\tif (req_size <= 2)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif ((ret = uvcg_queue_enable(&video->queue, 1)) < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tif ((ret = uvc_video_alloc_requests(video)) < 0)\n"
                "\t\treturn ret;\n",
                "\tif ((ret = uvcg_queue_enable(&video->queue, 1)) < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tif ((ret = uvc_video_alloc_requests(video)) < 0) {\n"
                "\t\tuvcg_queue_enable(&video->queue, 0);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tuvcg_queue_init(&video->queue, V4L2_BUF_TYPE_VIDEO_OUTPUT,\n"
                "\t\t\t&video->mutex);\n"
                "\treturn 0;\n",
                "\treturn uvcg_queue_init(&video->queue, V4L2_BUF_TYPE_VIDEO_OUTPUT,\n"
                "\t\t\t       &video->mutex);\n",
            ),
        ],
    )

    # =========================================================================
    # 28. drivers/usb/gadget/function/uvc_configfs.c — NULL parent, u8 bLength OOB, frame leak, guid ret, sizeof
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/uvc_configfs.c",
        "/* COS17_R5_UVC_CONFIGFS_FIX */",
        "uvc_configfs.c fix target->ci_parent NULL, frame interval bLength OOB & leak, guid_format ret, and sizeof",
        [
            (
                "\tif (src->ci_parent->ci_parent != target->ci_parent->ci_parent)\n"
                "\t\tgoto out;\n",
                "\tif (!target->ci_parent || /* COS17_R5_UVC_CONFIGFS_FIX */\n"
                "\t    src->ci_parent->ci_parent != target->ci_parent->ci_parent)\n"
                "\t\tgoto out;\n",
            ),
            (
                "\tfor (result = 0, i = 0; i < frm->frame.b_frame_interval_type; ++i) {\n"
                "\t\tresult += sprintf(pg, \"%u\\n\", frm->dw_frame_interval[i]);\n"
                "\t\tpg = page + result;\n"
                "\t}\n",
                "\tfor (result = 0, i = 0; i < frm->frame.b_frame_interval_type; ++i) {\n"
                "\t\tresult += scnprintf(pg, PAGE_SIZE - result, \"%u\\n\",\n"
                "\t\t\t\t    frm->dw_frame_interval[i]);\n"
                "\t\tpg = page + result;\n"
                "\t}\n",
            ),
            (
                "\tret = __uvcg_iter_frm_intrv(page, len, __uvcg_count_frm_intrv, &n);\n"
                "\tif (ret)\n"
                "\t\tgoto end;\n"
                "\n"
                "\ttmp = frm_intrv = kcalloc(n, sizeof(u32), GFP_KERNEL);\n",
                "\tret = __uvcg_iter_frm_intrv(page, len, __uvcg_count_frm_intrv, &n);\n"
                "\tif (ret)\n"
                "\t\tgoto end;\n"
                "\tif (!n || UVC_DT_FRAME_UNCOMPRESSED_SIZE(n) > 255) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\ttmp = frm_intrv = kcalloc(n, sizeof(u32), GFP_KERNEL);\n",
            ),
            (
                "static const struct config_item_type uvcg_frame_type1 = {\n"
                "\t.ct_item_ops\t= &uvcg_config_item_ops,\n"
                "\t.ct_attrs\t= uvcg_frame_attrs1,\n"
                "\t.ct_owner\t= THIS_MODULE,\n"
                "};\n"
                "\n"
                "static const struct config_item_type uvcg_frame_type2 = {\n"
                "\t.ct_item_ops    = &uvcg_config_item_ops,\n"
                "\t.ct_attrs       = uvcg_frame_attrs2,\n"
                "\t.ct_owner       = THIS_MODULE,\n"
                "};\n",
                "static void uvcg_frame_item_release(struct config_item *item)\n"
                "{\n"
                "\tstruct uvcg_frame *f = to_uvcg_frame(item);\n"
                "\n"
                "\tkfree(f->dw_frame_interval);\n"
                "\tkfree(f);\n"
                "}\n"
                "\n"
                "static struct configfs_item_operations uvcg_frame_item_ops = {\n"
                "\t.release\t= uvcg_frame_item_release,\n"
                "};\n"
                "\n"
                "static const struct config_item_type uvcg_frame_type1 = {\n"
                "\t.ct_item_ops\t= &uvcg_frame_item_ops,\n"
                "\t.ct_attrs\t= uvcg_frame_attrs1,\n"
                "\t.ct_owner\t= THIS_MODULE,\n"
                "};\n"
                "\n"
                "static const struct config_item_type uvcg_frame_type2 = {\n"
                "\t.ct_item_ops    = &uvcg_frame_item_ops,\n"
                "\t.ct_attrs       = uvcg_frame_attrs2,\n"
                "\t.ct_owner       = THIS_MODULE,\n"
                "};\n",
            ),
            (
                "\tmemcpy(ch->desc.guidFormat, page,\n"
                "\t       min(sizeof(ch->desc.guidFormat), len));\n"
                "\tret = sizeof(ch->desc.guidFormat);\n"
                "\n"
                "end:\n"
                "\tmutex_unlock(&opts->lock);\n"
                "\tmutex_unlock(su_mutex);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "UVC_ATTR(uvcg_uncompressed_, guid_format, guidFormat);\n",
                "\tmemcpy(ch->desc.guidFormat, page,\n"
                "\t       min(sizeof(ch->desc.guidFormat), len));\n"
                "\tret = len;\n"
                "\n"
                "end:\n"
                "\tmutex_unlock(&opts->lock);\n"
                "\tmutex_unlock(su_mutex);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "UVC_ATTR(uvcg_uncompressed_, guid_format, guidFormat);\n",
            ),
            (
                "\tmemcpy(ch->desc.guidFormat, page,\n"
                "\t\t\tmin(sizeof(ch->desc.guidFormat), len));\n"
                "\tret = sizeof(ch->desc.guidFormat);\n"
                "\n"
                "end:\n"
                "\tmutex_unlock(&opts->lock);\n"
                "\tmutex_unlock(su_mutex);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "UVC_ATTR(uvcg_framebased_, guid_format, guidFormat);\n",
                "\tmemcpy(ch->desc.guidFormat, page,\n"
                "\t\t\tmin(sizeof(ch->desc.guidFormat), len));\n"
                "\tret = len;\n"
                "\n"
                "end:\n"
                "\tmutex_unlock(&opts->lock);\n"
                "\tmutex_unlock(su_mutex);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "UVC_ATTR(uvcg_framebased_, guid_format, guidFormat);\n",
            ),
            (
                "\tint sz = sizeof(frm->dw_frame_interval);\n",
                "\tint sz = sizeof(*frm->dw_frame_interval);\n",
            ),
        ],
    )
