"""Per-folder kernel audit patches for sound."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in sound."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "sound/usb/usb_audio_qmi_svc.c",
        "/* COS17_USB_AUDIO_QMI_AUDIT_FIX */",
        "usb_audio_qmi_svc.c fix IOVA/sgt cleanup, card_num < 0, disable info_idx bounds, and disconnect_work NULL chip",
        [
            (
                "\txfer_buf = usb_alloc_coherent(subs->dev, len, GFP_KERNEL, &xfer_buf_pa);\n"
                "\tif (!xfer_buf) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto unmap_sync;\n"
                "\t}\n"
                "\n"
                "\tdma_get_sgtable(subs->dev->bus->sysdev, &sgt, xfer_buf, xfer_buf_pa,\n"
                "\t\t\tlen);\n"
                "\tva = uaudio_iommu_map(MEM_XFER_BUF, dma_coherent, xfer_buf_pa, len,\n"
                "\t\t\t&sgt);\n"
                "\tif (!va) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto unmap_sync;\n"
                "\t}\n"
                "\n"
                "\tresp->xhci_mem_info.xfer_buff.pa = xfer_buf_pa;\n"
                "\tresp->xhci_mem_info.xfer_buff.size = len;\n"
                "\n"
                "\tresp->xhci_mem_info.xfer_buff.va = PREPEND_SID_TO_IOVA(va,\n"
                "\t\t\t\t\t\tuaudio_qdev->sid);\n"
                "\n"
                "\tresp->xhci_mem_info_valid = 1;\n"
                "\n"
                "\tsg_free_table(&sgt);\n"
                "\n"
                "\tif (!atomic_read(&uadev[card_num].in_use)) {\n"
                "\t\tkref_init(&uadev[card_num].kref);\n"
                "\t\tinit_waitqueue_head(&uadev[card_num].disconnect_wq);\n"
                "\t\tuadev[card_num].num_intf =\n"
                "\t\t\tsubs->dev->config->desc.bNumInterfaces;\n"
                "\t\tuadev[card_num].info = kcalloc(uadev[card_num].num_intf,\n"
                "\t\t\tsizeof(struct intf_info), GFP_KERNEL);\n"
                "\t\tif (!uadev[card_num].info) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto unmap_sync;\n"
                "\t\t}\n",
                "\txfer_buf = usb_alloc_coherent(subs->dev, len, GFP_KERNEL, &xfer_buf_pa);\n"
                "\tif (!xfer_buf) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto unmap_sync;\n"
                "\t}\n"
                "\n"
                "\t/* COS17_USB_AUDIO_QMI_AUDIT_FIX */\n"
                "\tret = dma_get_sgtable(subs->dev->bus->sysdev, &sgt, xfer_buf,\n"
                "\t\t\t      xfer_buf_pa, len);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto free_xfer_buf;\n"
                "\n"
                "\tva = uaudio_iommu_map(MEM_XFER_BUF, dma_coherent, xfer_buf_pa, len,\n"
                "\t\t\t&sgt);\n"
                "\tsg_free_table(&sgt);\n"
                "\tif (!va) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto free_xfer_buf;\n"
                "\t}\n"
                "\n"
                "\tresp->xhci_mem_info.xfer_buff.pa = xfer_buf_pa;\n"
                "\tresp->xhci_mem_info.xfer_buff.size = len;\n"
                "\n"
                "\tresp->xhci_mem_info.xfer_buff.va = PREPEND_SID_TO_IOVA(va,\n"
                "\t\t\t\t\t\tuaudio_qdev->sid);\n"
                "\n"
                "\tresp->xhci_mem_info_valid = 1;\n"
                "\n"
                "\tif (!atomic_read(&uadev[card_num].in_use)) {\n"
                "\t\tkref_init(&uadev[card_num].kref);\n"
                "\t\tinit_waitqueue_head(&uadev[card_num].disconnect_wq);\n"
                "\t\tuadev[card_num].num_intf =\n"
                "\t\t\tsubs->dev->config->desc.bNumInterfaces;\n"
                "\t\tuadev[card_num].info = kcalloc(uadev[card_num].num_intf,\n"
                "\t\t\tsizeof(struct intf_info), GFP_KERNEL);\n"
                "\t\tif (!uadev[card_num].info) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto unmap_xfer_buf;\n"
                "\t\t}\n",
            ),
            (
                "unmap_sync:\n"
                "\tusb_free_coherent(subs->dev, len, xfer_buf, xfer_buf_pa);\n"
                "\tuaudio_iommu_unmap(MEM_XFER_RING, tr_sync_va, PAGE_SIZE, PAGE_SIZE);\n",
                "unmap_xfer_buf:\n"
                "\tuaudio_iommu_unmap(MEM_XFER_BUF, va, len, len);\n"
                "free_xfer_buf:\n"
                "\tusb_free_coherent(subs->dev, len, xfer_buf, xfer_buf_pa);\n"
                "unmap_sync:\n"
                "\tuaudio_iommu_unmap(MEM_XFER_RING, tr_sync_va, PAGE_SIZE, PAGE_SIZE);\n",
            ),
            (
                "\tif (card_num >=  SNDRV_CARDS) {\n"
                "\t\tuaudio_err(\"invalid card number\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (card_num < 0 || card_num >= SNDRV_CARDS) {\n"
                "\t\tuaudio_err(\"invalid card number\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\t\telse if (!enable &&\n"
                "\t\t\t\tuadev[card_num].info[i].intf_num == intf_num)\n"
                "\t\t\treturn i;\n",
                "\t\telse if (!enable && uadev[card_num].info[i].in_use &&\n"
                "\t\t\t\tuadev[card_num].info[i].intf_num == intf_num)\n"
                "\t\t\treturn i;\n",
            ),
            (
                "\tif (req_msg->enable) {\n"
                "\t\tif (info_idx < 0) {\n"
                "\t\t\tuaudio_err(\"interface# %d already in use card# %d\\n\",\n"
                "\t\t\t\t\tsubs->interface, pcm_card_num);\n"
                "\t\t\tret = -EBUSY;\n"
                "\t\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\t\tgoto response;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (info_idx < 0) {\n"
                "\t\tif (req_msg->enable) {\n"
                "\t\t\tuaudio_err(\"interface# %d already in use card# %d\\n\",\n"
                "\t\t\t\t\tsubs->interface, pcm_card_num);\n"
                "\t\t\tret = -EBUSY;\n"
                "\t\t} else {\n"
                "\t\t\tuaudio_err(\"interface# %d not in use card# %d\\n\",\n"
                "\t\t\t\t\tsubs->interface, pcm_card_num);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\tgoto response;\n"
                "\t}\n",
            ),
            (
                "response:\n"
                "\tif (!req_msg->enable && ret != -EINVAL && ret != -ENODEV) {\n"
                "\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\tif (info_idx >= 0) {\n"
                "\t\t\tinfo = &uadev[pcm_card_num].info[info_idx];\n",
                "response:\n"
                "\tif (!req_msg->enable && ret != -EINVAL && ret != -ENODEV) {\n"
                "\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\tif (info_idx >= 0 && uadev[pcm_card_num].info &&\n"
                "\t\t    info_idx < uadev[pcm_card_num].num_intf) {\n"
                "\t\t\tinfo = &uadev[pcm_card_num].info[info_idx];\n",
            ),
            (
                "\tfor (idx = 0; idx < SNDRV_CARDS; idx++) {\n"
                "\t\tif (!atomic_read(&uadev[idx].in_use))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tfor (if_idx = 0; if_idx < uadev[idx].num_intf; if_idx++) {",
                "\tfor (idx = 0; idx < SNDRV_CARDS; idx++) {\n"
                "\t\tif (!atomic_read(&uadev[idx].in_use))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tchip = NULL;\n"
                "\t\tfor (if_idx = 0; if_idx < uadev[idx].num_intf; if_idx++) {",
            ),
            (
                "\t\tatomic_set(&uadev[idx].in_use, 0);\n"
                "\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\tuaudio_dev_cleanup(&uadev[idx]);\n"
                "\t\tmutex_unlock(&chip->dev_lock);\n",
                "\t\tatomic_set(&uadev[idx].in_use, 0);\n"
                "\t\tif (chip) {\n"
                "\t\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\t\tuaudio_dev_cleanup(&uadev[idx]);\n"
                "\t\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\t} else {\n"
                "\t\t\tuaudio_dev_cleanup(&uadev[idx]);\n"
                "\t\t}\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "sound/soc/soc-ops.c",
        "/* COS17_SOC_OPS_BOUNDS_FIX */",
        "soc-ops.c validate 64-bit long user values before 32-bit narrowing and drop dead < 0 checks",
        [
            (
                "\tunsigned int val2 = 0;\n"
                "\tunsigned int val, val_mask;\n"
                "\n"
                "\tif (sign_bit)\n"
                "\t\tmask = BIT(sign_bit + 1) - 1;\n"
                "\n"
                "\tval = ucontrol->value.integer.value[0];\n"
                "\tif (mc->platform_max && ((int)val + min) > mc->platform_max)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (val > max - min)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (val < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tval = (val + min) & mask;\n"
                "\tif (invert)\n"
                "\t\tval = max - val;\n"
                "\tval_mask = mask << shift;\n"
                "\tval = val << shift;\n"
                "\tif (snd_soc_volsw_is_stereo(mc)) {\n"
                "\t\tval2 = ucontrol->value.integer.value[1];\n"
                "\t\tif (mc->platform_max && ((int)val2 + min) > mc->platform_max)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tif (val2 > max - min)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tif (val2 < 0)\n"
                "\t\t\treturn -EINVAL;\n",
                "\tunsigned int val2 = 0;\n"
                "\tunsigned int val, val_mask;\n"
                "\tlong val_l; /* COS17_SOC_OPS_BOUNDS_FIX */\n"
                "\n"
                "\tif (sign_bit)\n"
                "\t\tmask = BIT(sign_bit + 1) - 1;\n"
                "\n"
                "\tval_l = ucontrol->value.integer.value[0];\n"
                "\tif (val_l < 0 || val_l > max - min)\n"
                "\t\treturn -EINVAL;\n"
                "\tval = val_l;\n"
                "\tif (mc->platform_max && ((int)val + min) > mc->platform_max)\n"
                "\t\treturn -EINVAL;\n"
                "\tval = (val + min) & mask;\n"
                "\tif (invert)\n"
                "\t\tval = max - val;\n"
                "\tval_mask = mask << shift;\n"
                "\tval = val << shift;\n"
                "\tif (snd_soc_volsw_is_stereo(mc)) {\n"
                "\t\tval_l = ucontrol->value.integer.value[1];\n"
                "\t\tif (val_l < 0 || val_l > max - min)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tval2 = val_l;\n"
                "\t\tif (mc->platform_max && ((int)val2 + min) > mc->platform_max)\n"
                "\t\t\treturn -EINVAL;\n",
            ),
            (
                "\tint err = 0;\n"
                "\tunsigned int val, val_mask, val2 = 0;\n"
                "\n"
                "\tval = ucontrol->value.integer.value[0];\n"
                "\tif (mc->platform_max && ((int)val + min) > mc->platform_max)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (val > max)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (val < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tval_mask = mask << shift;\n"
                "\tval = (val + min) & mask;\n"
                "\tval = val << shift;\n"
                "\n"
                "\terr = snd_soc_component_update_bits(component, reg, val_mask, val);\n"
                "\tif (err < 0)\n"
                "\t\treturn err;\n"
                "\n"
                "\tif (snd_soc_volsw_is_stereo(mc)) {\n"
                "\t\tval2 = ucontrol->value.integer.value[1];\n"
                "\n"
                "\t\tif (mc->platform_max && val2 > mc->platform_max)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tif (val2 > max)\n"
                "\t\t\treturn -EINVAL;\n",
                "\tint err = 0;\n"
                "\tunsigned int val, val_mask, val2 = 0;\n"
                "\tlong val_l;\n"
                "\n"
                "\tval_l = ucontrol->value.integer.value[0];\n"
                "\tif (val_l < 0 || val_l > max)\n"
                "\t\treturn -EINVAL;\n"
                "\tval = val_l;\n"
                "\tif (mc->platform_max && ((int)val + min) > mc->platform_max)\n"
                "\t\treturn -EINVAL;\n"
                "\tval_mask = mask << shift;\n"
                "\tval = (val + min) & mask;\n"
                "\tval = val << shift;\n"
                "\n"
                "\terr = snd_soc_component_update_bits(component, reg, val_mask, val);\n"
                "\tif (err < 0)\n"
                "\t\treturn err;\n"
                "\n"
                "\tif (snd_soc_volsw_is_stereo(mc)) {\n"
                "\t\tval_l = ucontrol->value.integer.value[1];\n"
                "\t\tif (val_l < 0 || val_l > max)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tval2 = val_l;\n"
                "\n"
                "\t\tif (mc->platform_max && val2 > mc->platform_max)\n"
                "\t\t\treturn -EINVAL;\n",
            ),
            (
                "\tunsigned int val, val_mask;\n"
                "\tint err, ret, tmp;\n"
                "\n"
                "\ttmp = ucontrol->value.integer.value[0];\n",
                "\tunsigned int val, val_mask;\n"
                "\tint err, ret;\n"
                "\tlong tmp;\n"
                "\n"
                "\ttmp = ucontrol->value.integer.value[0];\n",
            ),
        ],
    )
