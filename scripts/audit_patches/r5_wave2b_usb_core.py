"""Round 5 Wave 2B: Deep semantic audit fixes for drivers/usb/core/ (20/20 compiled .o audited)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 5 Wave 2B USB Core fixes (10 .c + 1 .h modified, 10 .o clean)."""
    # =========================================================================
    # 1. drivers/usb/core/usb.c — devpath truncation NULL-deref / double put_hcd / HCD slot leak
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/usb.c",
        "/* COS17_R5_USB_CORE_USB_FIX */",
        "usb.c fix devpath truncation NULL udev->bus deref, double usb_put_hcd, and HCD alloc_dev leak",
        [
            (
                "\t\t\t\tdev->route = parent->route +\n"
                "\t\t\t\t\t(15 << ((parent->level - 1)*4));\n"
                "\t\t}\n"
                "\t\tif (n >= sizeof(dev->devpath)) {\n"
                "\t\t\tusb_put_hcd(bus_to_hcd(bus));\n"
                "\t\t\tusb_put_dev(dev);\n"
                "\t\t\treturn NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tdev->dev.parent = &parent->dev;\n",
                "\t\t\t\tdev->route = parent->route +\n"
                "\t\t\t\t\t(15 << ((parent->level - 1)*4));\n"
                "\t\t}\n"
                "\t\tif (n >= sizeof(dev->devpath)) { /* COS17_R5_USB_CORE_USB_FIX */\n"
                "\t\t\tdev->bus = bus;\n"
                "\t\t\tdev->parent = parent;\n"
                "\t\t\tif (usb_hcd->driver->alloc_dev &&\n"
                "\t\t\t    usb_hcd->driver->free_dev)\n"
                "\t\t\t\tusb_hcd->driver->free_dev(usb_hcd, dev);\n"
                "\t\t\tusb_put_dev(dev);\n"
                "\t\t\treturn NULL;\n"
                "\t\t}\n"
                "\n"
                "\t\tdev->dev.parent = &parent->dev;\n",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/usb/core/config.c — slab-OOB companion read, short config copy, BOS skip advance
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/config.c",
        "/* COS17_R5_USB_CORE_CONFIG_FIX */",
        "config.c fix companion slab-OOB read, short config descriptor copy, and BOS skip/bLength bounds",
        [
            (
                "\tdesc = (struct usb_ssp_isoc_ep_comp_descriptor *) buffer;\n"
                "\tif (desc->bDescriptorType != USB_DT_SSP_ISOC_ENDPOINT_COMP ||\n"
                "\t    size < USB_DT_SSP_ISOC_EP_COMP_SIZE) {\n",
                "\tdesc = (struct usb_ssp_isoc_ep_comp_descriptor *) buffer;\n"
                "\tif (size < USB_DT_SSP_ISOC_EP_COMP_SIZE || /* COS17_R5_USB_CORE_CONFIG_FIX */\n"
                "\t    desc->bDescriptorType != USB_DT_SSP_ISOC_ENDPOINT_COMP) {\n",
            ),
            (
                "\tdesc = (struct usb_ss_ep_comp_descriptor *) buffer;\n"
                "\n"
                "\tif (desc->bDescriptorType != USB_DT_SS_ENDPOINT_COMP ||\n"
                "\t\t\tsize < USB_DT_SS_EP_COMP_SIZE) {\n",
                "\tdesc = (struct usb_ss_ep_comp_descriptor *) buffer;\n"
                "\n"
                "\tif (size < USB_DT_SS_EP_COMP_SIZE ||\n"
                "\t\t\tdesc->bDescriptorType != USB_DT_SS_ENDPOINT_COMP) {\n",
            ),
            (
                "\tu8 inums[USB_MAXINTERFACES], nalts[USB_MAXINTERFACES];\n"
                "\tunsigned iad_num = 0;\n"
                "\n"
                "\tmemcpy(&config->desc, buffer, USB_DT_CONFIG_SIZE);\n",
                "\tu8 inums[USB_MAXINTERFACES], nalts[USB_MAXINTERFACES];\n"
                "\tunsigned iad_num = 0;\n"
                "\n"
                "\tif (size < USB_DT_CONFIG_SIZE) {\n"
                "\t\tdev_err(ddev, \"config index %d descriptor too short (%d bytes)\\n\",\n"
                "\t\t    cfgidx, size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmemcpy(&config->desc, buffer, USB_DT_CONFIG_SIZE);\n",
            ),
            (
                "\tfor (i = 0; i < num; i++) {\n"
                "\t\tcap = (struct usb_dev_cap_header *)buffer;\n"
                "\n"
                "\t\tif (total_len < sizeof(*cap) || total_len < cap->bLength) {\n"
                "\t\t\tdev->bos->desc->bNumDeviceCaps = i;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tcap_type = cap->bDevCapabilityType;\n"
                "\t\tlength = cap->bLength;\n"
                "\t\tif (bos_desc_len[cap_type] && length < bos_desc_len[cap_type]) {\n"
                "\t\t\tdev->bos->desc->bNumDeviceCaps = i;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (cap->bDescriptorType != USB_DT_DEVICE_CAPABILITY) {\n"
                "\t\t\tdev_warn(ddev, \"descriptor type invalid, skip\\n\");\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
                "\tfor (i = 0; i < num; i++) {\n"
                "\t\tcap = (struct usb_dev_cap_header *)buffer;\n"
                "\n"
                "\t\tif (total_len < sizeof(*cap) || total_len < cap->bLength ||\n"
                "\t\t    cap->bLength < sizeof(*cap)) {\n"
                "\t\t\tdev->bos->desc->bNumDeviceCaps = i;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tcap_type = cap->bDevCapabilityType;\n"
                "\t\tlength = cap->bLength;\n"
                "\t\tif (bos_desc_len[cap_type] && length < bos_desc_len[cap_type]) {\n"
                "\t\t\tdev->bos->desc->bNumDeviceCaps = i;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (cap->bDescriptorType != USB_DT_DEVICE_CAPABILITY) {\n"
                "\t\t\tdev_warn(ddev, \"descriptor type invalid, skip\\n\");\n"
                "\t\t\ttotal_len -= length;\n"
                "\t\t\tbuffer += length;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/usb/core/devio.c — uninit len2 snoop_urb & stale unmapped usb_memory match
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/devio.c",
        "/* COS17_R5_USB_CORE_DEVIO_FIX */",
        "devio.c fix uninitialized len2 in proc_bulk snoop_urb and skip unmapped vma_use_count==0 areas",
        [
            (
                "\tstruct usbdevfs_bulktransfer bulk;\n"
                "\tunsigned int tmo, len1, pipe;\n"
                "\tint len2;\n"
                "\tunsigned char *tbuf;\n"
                "\tint i, ret;\n",
                "\tstruct usbdevfs_bulktransfer bulk;\n"
                "\tunsigned int tmo, len1, pipe;\n"
                "\tint len2 = 0; /* COS17_R5_USB_CORE_DEVIO_FIX */\n"
                "\tunsigned char *tbuf;\n"
                "\tint i, ret;\n",
            ),
            (
                "\tspin_lock_irqsave(&ps->lock, flags);\n"
                "\tlist_for_each_entry(iter, &ps->memory_list, memlist) {\n"
                "\t\tif (uurb_start >= iter->vm_start &&\n",
                "\tspin_lock_irqsave(&ps->lock, flags);\n"
                "\tlist_for_each_entry(iter, &ps->memory_list, memlist) {\n"
                "\t\tif (iter->vma_use_count == 0)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (uurb_start >= iter->vm_start &&\n",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/usb/core/driver.c — unlocked dynids UAF & probe autoresume leak
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/driver.c",
        "/* COS17_R5_USB_CORE_DRIVER_FIX */",
        "driver.c fix unlocked dynids list UAF in usb_show_dynids and probe autoresume PM leak",
        [
            (
                "ssize_t usb_show_dynids(struct usb_dynids *dynids, char *buf)\n"
                "{\n"
                "\tstruct usb_dynid *dynid;\n"
                "\tsize_t count = 0;\n"
                "\n"
                "\tlist_for_each_entry(dynid, &dynids->list, node)\n"
                "\t\tif (dynid->id.bInterfaceClass != 0)\n"
                "\t\t\tcount += scnprintf(&buf[count], PAGE_SIZE - count, \"%04x %04x %02x\\n\",\n"
                "\t\t\t\t\t   dynid->id.idVendor, dynid->id.idProduct,\n"
                "\t\t\t\t\t   dynid->id.bInterfaceClass);\n"
                "\t\telse\n"
                "\t\t\tcount += scnprintf(&buf[count], PAGE_SIZE - count, \"%04x %04x\\n\",\n"
                "\t\t\t\t\t   dynid->id.idVendor, dynid->id.idProduct);\n"
                "\treturn count;\n"
                "}\n",
                "ssize_t usb_show_dynids(struct usb_dynids *dynids, char *buf)\n"
                "{\n"
                "\tstruct usb_dynid *dynid;\n"
                "\tsize_t count = 0;\n"
                "\n"
                "\tspin_lock(&dynids->lock); /* COS17_R5_USB_CORE_DRIVER_FIX */\n"
                "\tlist_for_each_entry(dynid, &dynids->list, node)\n"
                "\t\tif (dynid->id.bInterfaceClass != 0)\n"
                "\t\t\tcount += scnprintf(&buf[count], PAGE_SIZE - count, \"%04x %04x %02x\\n\",\n"
                "\t\t\t\t\t   dynid->id.idVendor, dynid->id.idProduct,\n"
                "\t\t\t\t\t   dynid->id.bInterfaceClass);\n"
                "\t\telse\n"
                "\t\t\tcount += scnprintf(&buf[count], PAGE_SIZE - count, \"%04x %04x\\n\",\n"
                "\t\t\t\t\t   dynid->id.idVendor, dynid->id.idProduct);\n"
                "\tspin_unlock(&dynids->lock);\n"
                "\treturn count;\n"
                "}\n",
            ),
            (
                "\tif (!udriver->supports_autosuspend)\n"
                "\t\terror = usb_autoresume_device(udev);\n"
                "\n"
                "\tif (!error)\n"
                "\t\terror = udriver->probe(udev);\n"
                "\treturn error;\n",
                "\tif (!udriver->supports_autosuspend)\n"
                "\t\terror = usb_autoresume_device(udev);\n"
                "\n"
                "\tif (!error) {\n"
                "\t\terror = udriver->probe(udev);\n"
                "\t\tif (error && !udriver->supports_autosuspend)\n"
                "\t\t\tusb_autosuspend_device(udev);\n"
                "\t}\n"
                "\treturn error;\n",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/usb/core/file.c — usb_class kref leak & stale ERR_PTR in intf->usb_dev
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/file.c",
        "/* COS17_R5_USB_CORE_FILE_FIX */",
        "file.c fix usb_class kref leak and stale ERR_PTR in intf->usb_dev on usb_register_dev failure",
        [
            (
                "\tif (intf->minor < 0) {\n"
                "\t\tup_write(&minor_rwsem);\n"
                "\t\treturn -EXFULL;\n"
                "\t}\n"
                "\n"
                "\t/* create a usb class device for this usb interface */\n"
                "\tsnprintf(name, sizeof(name), class_driver->name, minor - minor_base);\n"
                "\tintf->usb_dev = device_create(usb_class->class, &intf->dev,\n"
                "\t\t\t\t      MKDEV(USB_MAJOR, minor), class_driver,\n"
                "\t\t\t\t      \"%s\", kbasename(name));\n"
                "\tif (IS_ERR(intf->usb_dev)) {\n"
                "\t\tusb_minors[minor] = NULL;\n"
                "\t\tintf->minor = -1;\n"
                "\t\tretval = PTR_ERR(intf->usb_dev);\n"
                "\t}\n"
                "\tup_write(&minor_rwsem);\n"
                "\treturn retval;\n",
                "\tif (intf->minor < 0) { /* COS17_R5_USB_CORE_FILE_FIX */\n"
                "\t\tup_write(&minor_rwsem);\n"
                "\t\tdestroy_usb_class();\n"
                "\t\treturn -EXFULL;\n"
                "\t}\n"
                "\n"
                "\t/* create a usb class device for this usb interface */\n"
                "\tsnprintf(name, sizeof(name), class_driver->name, minor - minor_base);\n"
                "\tintf->usb_dev = device_create(usb_class->class, &intf->dev,\n"
                "\t\t\t\t      MKDEV(USB_MAJOR, minor), class_driver,\n"
                "\t\t\t\t      \"%s\", kbasename(name));\n"
                "\tif (IS_ERR(intf->usb_dev)) {\n"
                "\t\tusb_minors[minor] = NULL;\n"
                "\t\tintf->minor = -1;\n"
                "\t\tretval = PTR_ERR(intf->usb_dev);\n"
                "\t\tintf->usb_dev = NULL;\n"
                "\t}\n"
                "\tup_write(&minor_rwsem);\n"
                "\tif (retval)\n"
                "\t\tdestroy_usb_class();\n"
                "\treturn retval;\n",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/usb/core/hcd.c — unregistered rhdev ref leak & roothub PHY suspend/resume balance
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/hcd.c",
        "/* COS17_R5_USB_CORE_HCD_FIX */",
        "hcd.c fix rhdev/hcd leak when !rh_registered and roothub PHY suspend/resume imbalance",
        [
            (
                "\tif (status == 0) {\n"
                "\t\tusb_set_device_state(rhdev, USB_STATE_SUSPENDED);\n"
                "\t\thcd->state = HC_STATE_SUSPENDED;\n"
                "\n"
                "\t\tif (!PMSG_IS_AUTO(msg))\n"
                "\t\t\tusb_phy_roothub_suspend(hcd->self.sysdev,\n"
                "\t\t\t\t\t\thcd->phy_roothub);\n"
                "\n"
                "\t\t/* Did we race with a root-hub wakeup event? */\n"
                "\t\tif (rhdev->do_remote_wakeup) {\n"
                "\t\t\tchar\tbuffer[6];\n"
                "\n"
                "\t\t\tstatus = hcd->driver->hub_status_data(hcd, buffer);\n"
                "\t\t\tif (status != 0) {\n"
                "\t\t\t\tdev_dbg(&rhdev->dev, \"suspend raced with wakeup event\\n\");\n"
                "\t\t\t\thcd_bus_resume(rhdev, PMSG_AUTO_RESUME);\n"
                "\t\t\t\tstatus = -EBUSY;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t} else {\n",
                "\tif (status == 0) { /* COS17_R5_USB_CORE_HCD_FIX */\n"
                "\t\tusb_set_device_state(rhdev, USB_STATE_SUSPENDED);\n"
                "\t\thcd->state = HC_STATE_SUSPENDED;\n"
                "\n"
                "\t\t/* Did we race with a root-hub wakeup event? */\n"
                "\t\tif (rhdev->do_remote_wakeup) {\n"
                "\t\t\tchar\tbuffer[6];\n"
                "\n"
                "\t\t\tstatus = hcd->driver->hub_status_data(hcd, buffer);\n"
                "\t\t\tif (status != 0) {\n"
                "\t\t\t\tdev_dbg(&rhdev->dev, \"suspend raced with wakeup event\\n\");\n"
                "\t\t\t\thcd_bus_resume(rhdev, PMSG_AUTO_RESUME);\n"
                "\t\t\t\tstatus = -EBUSY;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\tif (status == 0 && !PMSG_IS_AUTO(msg))\n"
                "\t\t\tusb_phy_roothub_suspend(hcd->self.sysdev,\n"
                "\t\t\t\t\t\thcd->phy_roothub);\n"
                "\t} else {\n",
            ),
            (
                "\tif (!PMSG_IS_AUTO(msg)) {\n"
                "\t\tstatus = usb_phy_roothub_resume(hcd->self.sysdev,\n"
                "\t\t\t\t\t\thcd->phy_roothub);\n"
                "\t\tif (status)\n"
                "\t\t\treturn status;\n"
                "\t}\n"
                "\n"
                "\tif (!hcd->driver->bus_resume)\n"
                "\t\treturn -ENOENT;\n"
                "\tif (HCD_RH_RUNNING(hcd))\n"
                "\t\treturn 0;\n",
                "\tif (!hcd->driver->bus_resume)\n"
                "\t\treturn -ENOENT;\n"
                "\tif (HCD_RH_RUNNING(hcd))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!PMSG_IS_AUTO(msg)) {\n"
                "\t\tstatus = usb_phy_roothub_resume(hcd->self.sysdev,\n"
                "\t\t\t\t\t\thcd->phy_roothub);\n"
                "\t\tif (status)\n"
                "\t\t\treturn status;\n"
                "\t}\n",
            ),
            (
                "\t} else {\n"
                "\t\thcd->state = old_state;\n"
                "\t\tusb_phy_roothub_suspend(hcd->self.sysdev, hcd->phy_roothub);\n"
                "\t\tdev_dbg(&rhdev->dev, \"bus %s fail, err %d\\n\",\n"
                "\t\t\t\t\"resume\", status);\n"
                "\t\tif (status != -ESHUTDOWN)\n"
                "\t\t\tusb_hc_died(hcd);\n"
                "\t}\n",
                "\t} else {\n"
                "\t\thcd->state = old_state;\n"
                "\t\tif (!PMSG_IS_AUTO(msg))\n"
                "\t\t\tusb_phy_roothub_suspend(hcd->self.sysdev,\n"
                "\t\t\t\t\t\thcd->phy_roothub);\n"
                "\t\tdev_dbg(&rhdev->dev, \"bus %s fail, err %d\\n\",\n"
                "\t\t\t\t\"resume\", status);\n"
                "\t\tif (status != -ESHUTDOWN)\n"
                "\t\t\tusb_hc_died(hcd);\n"
                "\t}\n",
            ),
            (
                "\tmutex_lock(&usb_bus_idr_lock);\n"
                "\tif (rh_registered)\n"
                "\t\tusb_disconnect(&rhdev);\t\t/* Sets rhdev to NULL */\n"
                "\tmutex_unlock(&usb_bus_idr_lock);\n",
                "\tmutex_lock(&usb_bus_idr_lock);\n"
                "\tif (rh_registered)\n"
                "\t\tusb_disconnect(&rhdev);\t\t/* Sets rhdev to NULL */\n"
                "\telse\n"
                "\t\tusb_put_dev(rhdev);\n"
                "\tmutex_unlock(&usb_bus_idr_lock);\n",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/usb/core/hub.h & hub.c — PM ref underflows, !hub NULL guard, post_resume leak, usb_port_get_child
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/hub.h",
        "/* COS17_R5_USB_CORE_HUB_H_FIX */",
        "hub.h declare usb_port_get_child helper for safe port_dev->child access",
        [
            (
                "extern int usb_clear_port_feature(struct usb_device *hdev,\n"
                "\t\tint port1, int feature);\n"
                "\n"
                "static inline bool hub_is_port_power_switchable(struct usb_hub *hub)\n",
                "extern int usb_clear_port_feature(struct usb_device *hdev,\n"
                "\t\tint port1, int feature);\n"
                "extern struct usb_device *usb_port_get_child(struct usb_port *port_dev); /* COS17_R5_USB_CORE_HUB_H_FIX */\n"
                "\n"
                "static inline bool hub_is_port_power_switchable(struct usb_hub *hub)\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/hub.c",
        "/* COS17_R5_USB_CORE_HUB_FIX */",
        "hub.c fix post_resume ref leak, usb_port_resume/usb_reset_device PM underflows, !hub NULL guard, and add usb_port_get_child",
        [
            (
                "\tif (type == HUB_RESUME && hub_is_superspeed(hub->hdev)) {\n"
                "\t\t/* give usb3 downstream links training time after hub resume */\n"
                "\t\tusb_autopm_get_interface_no_resume(\n"
                "\t\t\tto_usb_interface(hub->intfdev));\n"
                "\n"
                "\t\tqueue_delayed_work(system_power_efficient_wq,\n"
                "\t\t\t\t   &hub->post_resume_work,\n"
                "\t\t\t\t   msecs_to_jiffies(USB_SS_PORT_U0_WAKE_TIME));\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (type == HUB_RESUME && hub_is_superspeed(hub->hdev)) { /* COS17_R5_USB_CORE_HUB_FIX */\n"
                "\t\t/* give usb3 downstream links training time after hub resume */\n"
                "\t\tusb_autopm_get_interface_no_resume(\n"
                "\t\t\tto_usb_interface(hub->intfdev));\n"
                "\n"
                "\t\tif (queue_delayed_work(system_power_efficient_wq,\n"
                "\t\t\t\t       &hub->post_resume_work,\n"
                "\t\t\t\t       msecs_to_jiffies(USB_SS_PORT_U0_WAKE_TIME)))\n"
                "\t\t\treturn;\n"
                "\t\tusb_autopm_put_interface_async(to_usb_interface(hub->intfdev));\n"
                "\t}\n",
            ),
            (
                "\tif (!test_and_set_bit(port1, hub->child_usage_bits)) {\n"
                "\t\tstatus = pm_runtime_resume_and_get(&port_dev->dev);\n"
                "\t\tif (status < 0) {\n"
                "\t\t\tdev_dbg(&udev->dev, \"can't resume usb port, status %d\\n\",\n"
                "\t\t\t\t\tstatus);\n"
                "\t\t\treturn status;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (!test_and_set_bit(port1, hub->child_usage_bits)) {\n"
                "\t\tstatus = pm_runtime_resume_and_get(&port_dev->dev);\n"
                "\t\tif (status < 0) {\n"
                "\t\t\tclear_bit(port1, hub->child_usage_bits);\n"
                "\t\t\tdev_dbg(&udev->dev, \"can't resume usb port, status %d\\n\",\n"
                "\t\t\t\t\tstatus);\n"
                "\t\t\treturn status;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "int usb_reset_device(struct usb_device *udev)\n"
                "{\n"
                "\tint ret;\n"
                "\tint i;\n"
                "\tunsigned int noio_flag;\n",
                "int usb_reset_device(struct usb_device *udev)\n"
                "{\n"
                "\tint ret;\n"
                "\tint autoresume_ret;\n"
                "\tint i;\n"
                "\tunsigned int noio_flag;\n",
            ),
            (
                "\tnoio_flag = memalloc_noio_save();\n"
                "\n"
                "\t/* Prevent autosuspend during the reset */\n"
                "\tusb_autoresume_device(udev);\n",
                "\tnoio_flag = memalloc_noio_save();\n"
                "\n"
                "\t/* Prevent autosuspend during the reset */\n"
                "\tautoresume_ret = usb_autoresume_device(udev);\n",
            ),
            (
                "\t\tif (ret == 0)\n"
                "\t\t\tusb_unbind_and_rebind_marked_interfaces(udev);\n"
                "\t}\n"
                "\n"
                "\tusb_autosuspend_device(udev);\n"
                "\tmemalloc_noio_restore(noio_flag);\n"
                "\treturn ret;\n",
                "\t\tif (ret == 0)\n"
                "\t\t\tusb_unbind_and_rebind_marked_interfaces(udev);\n"
                "\t}\n"
                "\n"
                "\tif (!autoresume_ret)\n"
                "\t\tusb_autosuspend_device(udev);\n"
                "\tmemalloc_noio_restore(noio_flag);\n"
                "\treturn ret;\n",
            ),
            (
                "struct usb_device *usb_hub_find_child(struct usb_device *hdev,\n"
                "\t\tint port1)\n"
                "{\n"
                "\tstruct usb_hub *hub = usb_hub_to_struct_hub(hdev);\n"
                "\n"
                "\tif (port1 < 1 || port1 > hdev->maxchild)\n"
                "\t\treturn NULL;\n"
                "\treturn hub->ports[port1 - 1]->child;\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(usb_hub_find_child);\n",
                "struct usb_device *usb_hub_find_child(struct usb_device *hdev,\n"
                "\t\tint port1)\n"
                "{\n"
                "\tstruct usb_hub *hub = usb_hub_to_struct_hub(hdev);\n"
                "\n"
                "\tif (!hub || port1 < 1 || port1 > hdev->maxchild)\n"
                "\t\treturn NULL;\n"
                "\treturn hub->ports[port1 - 1]->child;\n"
                "}\n"
                "EXPORT_SYMBOL_GPL(usb_hub_find_child);\n"
                "\n"
                "struct usb_device *usb_port_get_child(struct usb_port *port_dev)\n"
                "{\n"
                "\tstruct usb_device *udev;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&device_state_lock, flags);\n"
                "\tudev = usb_get_dev(port_dev->child);\n"
                "\tspin_unlock_irqrestore(&device_state_lock, flags);\n"
                "\n"
                "\treturn udev;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/usb/core/message.c — PTM GetStatus wValue & set_configuration autoresume leak
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/message.c",
        "/* COS17_R5_USB_CORE_MESSAGE_FIX */",
        "message.c fix usb_get_status PTM wValue type and usb_set_configuration disable_lpm PM leak",
        [
            (
                "\tret = usb_control_msg(dev, usb_rcvctrlpipe(dev, 0),\n"
                "\t\tUSB_REQ_GET_STATUS, USB_DIR_IN | recip, USB_STATUS_TYPE_STANDARD,\n"
                "\t\ttarget, status, length, USB_CTRL_GET_TIMEOUT);\n",
                "\tret = usb_control_msg(dev, usb_rcvctrlpipe(dev, 0), /* COS17_R5_USB_CORE_MESSAGE_FIX */\n"
                "\t\tUSB_REQ_GET_STATUS, USB_DIR_IN | recip, type,\n"
                "\t\ttarget, status, length, USB_CTRL_GET_TIMEOUT);\n",
            ),
            (
                "\tif (dev->actconfig && usb_disable_lpm(dev)) {\n"
                "\t\tdev_err(&dev->dev, \"%s Failed to disable LPM\\n\", __func__);\n"
                "\t\tmutex_unlock(hcd->bandwidth_mutex);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto free_interfaces;\n"
                "\t}\n",
                "\tif (dev->actconfig && usb_disable_lpm(dev)) {\n"
                "\t\tdev_err(&dev->dev, \"%s Failed to disable LPM\\n\", __func__);\n"
                "\t\tmutex_unlock(hcd->bandwidth_mutex);\n"
                "\t\tusb_autosuspend_device(dev);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto free_interfaces;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/usb/core/phy.c — unbalanced phy_power_off in usb_phy_roothub_set_mode err unwind
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/phy.c",
        "/* COS17_R5_USB_CORE_PHY_FIX */",
        "phy.c fix unbalanced phy_power_off on power_count==0 in usb_phy_roothub_set_mode unwind",
        [
            (
                "\tlist_for_each_entry(roothub_entry, head, list) {\n"
                "\t\terr = phy_set_mode(roothub_entry->phy, mode);\n"
                "\t\tif (err)\n"
                "\t\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_out:\n"
                "\tlist_for_each_entry_continue_reverse(roothub_entry, head, list)\n"
                "\t\tphy_power_off(roothub_entry->phy);\n"
                "\n"
                "\treturn err;\n",
                "\tlist_for_each_entry(roothub_entry, head, list) {\n"
                "\t\terr = phy_set_mode(roothub_entry->phy, mode);\n"
                "\t\tif (err)\n"
                "\t\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_out: /* COS17_R5_USB_CORE_PHY_FIX */\n"
                "\tlist_for_each_entry_continue_reverse(roothub_entry, head, list)\n"
                "\t\tphy_set_mode(roothub_entry->phy, PHY_MODE_INVALID);\n"
                "\n"
                "\treturn err;\n",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/usb/core/port.c — lockless child UAF & peer SS port PM ref imbalance (preserves R1 marker)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/core/port.c",
        "/* COS17_R5_USB_CORE_PORT_FIX */",
        "port.c fix usb3_lpm_permit_store child UAF race and peer SS port PM refcount imbalance",
        [
            (
                "\tstruct usb_port *port_dev = to_usb_port(dev);\n"
                "\tstruct usb_device *udev = port_dev->child;\n"
                "\tstruct usb_hcd *hcd;\n",
                "\tstruct usb_port *port_dev = to_usb_port(dev);\n"
                "\tstruct usb_device *udev;\n"
                "\tstruct usb_hcd *hcd;\n",
            ),
            (
                "\t/* If device is connected to the port, disable or enable lpm\n"
                "\t * to make new u1 u2 setting take effect immediately.\n"
                "\t */\n"
                "\tif (udev) {\n"
                "\t\thcd = bus_to_hcd(udev->bus);\n"
                "\t\tif (!hcd)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tusb_lock_device(udev);\n"
                "\t\tmutex_lock(hcd->bandwidth_mutex);\n"
                "\t\tif (!usb_disable_lpm(udev))\n"
                "\t\t\tusb_enable_lpm(udev);\n"
                "\t\tmutex_unlock(hcd->bandwidth_mutex);\n"
                "\t\tusb_unlock_device(udev);\n"
                "\t}\n",
                "\t/* If device is connected to the port, disable or enable lpm\n"
                "\t * to make new u1 u2 setting take effect immediately.\n"
                "\t */\n"
                "\tudev = usb_port_get_child(port_dev); /* COS17_R5_USB_CORE_PORT_FIX */\n"
                "\tif (udev) {\n"
                "\t\thcd = bus_to_hcd(udev->bus);\n"
                "\t\tif (!hcd) {\n"
                "\t\t\tusb_put_dev(udev);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tusb_lock_device(udev);\n"
                "\t\tmutex_lock(hcd->bandwidth_mutex);\n"
                "\t\tif (!usb_disable_lpm(udev))\n"
                "\t\t\tusb_enable_lpm(udev);\n"
                "\t\tmutex_unlock(hcd->bandwidth_mutex);\n"
                "\t\tusb_unlock_device(udev);\n"
                "\t\tusb_put_dev(udev);\n"
                "\t}\n",
            ),
            (
                "\tusb_autopm_put_interface(intf);\n"
                "\n"
                "\treturn retval;\n",
                "\tusb_autopm_put_interface(intf);\n"
                "\tif (retval < 0 && !port_dev->is_superspeed && peer)\n"
                "\t\tpm_runtime_put(&peer->dev);\n"
                "\n"
                "\treturn retval;\n",
            ),
            (
                "\t/*\n"
                "\t * Our peer usb3 port may now be able to suspend, so\n"
                "\t * asynchronously queue a suspend request to observe that this\n"
                "\t * usb2 port is now off.\n"
                "\t */\n"
                "\tif (!port_dev->is_superspeed && peer)\n"
                "\t\tpm_runtime_put(&peer->dev);\n"
                "\n"
                "\treturn retval;\n",
                "\t/*\n"
                "\t * Our peer usb3 port may now be able to suspend, so\n"
                "\t * asynchronously queue a suspend request to observe that this\n"
                "\t * usb2 port is now off.\n"
                "\t */\n"
                "\tif (retval == 0 && !port_dev->is_superspeed && peer)\n"
                "\t\tpm_runtime_put(&peer->dev);\n"
                "\n"
                "\treturn retval;\n",
            ),
            (
                "\t/* Drop the SuperSpeed ref held on behalf of the active HiSpeed port */\n"
                "\tpm_runtime_put(&ss_port->dev);\n"
                "\n"
                "\t/* Drop the ref taken above */\n"
                "\tpm_runtime_put(&hs_port->dev);\n",
                "\t/* Drop the SuperSpeed ref held on behalf of the active HiSpeed port */\n"
                "\tif (!pm_runtime_status_suspended(&hs_port->dev))\n"
                "\t\tpm_runtime_put(&ss_port->dev);\n"
                "\n"
                "\t/* Drop the ref taken above */\n"
                "\tpm_runtime_put(&hs_port->dev);\n",
            ),
        ],
    )
