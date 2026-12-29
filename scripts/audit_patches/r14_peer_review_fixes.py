"""Round 14 Group B: R13 peer-review regressions & missed bugs (9 bugs, strict assert).

Applies strictly AFTER r13_wave1_pcie_qcom, r13_wave2_neuron_qcom_misc_uaudio,
and r13_wave3_incfs. All 6 fs/incfs/* files were verified CLEAN.

Bugs fixed:
  1. [P0 Regresi R13] drivers/perf/qcom_llcc_pmu.c: check config != LLCC_RD_EV
     before event->cpu bounds so non-LLCC PERF_TYPE_RAW per-task perf_event_open
     calls return -ENOENT instead of -EINVAL.
  2. [P0 Terlewat R13] net/neuron/protocol_bus.c +
     net/neuron/protocol/prot_block_server.c: link channel/app -> protocol
     back-pointers (with get_device ref) before device_add() and guard !prot in
     protocol_block_{channel,app}_wakeup().
  3. [P1 Regresi R13] net/neuron/protocol_bus.c: call device_add() before
     managed device_link_add(..., 0), drop invalid device_link_remove()/del()
     on managed links, and call device_unregister() on link failure.
  4. [P1 Belum Tuntas R13] sound/usb/usb_audio_qmi_svc.c: serialize uadev[] and
     uaudio_qdev with qdev_mutex (always acquired before chip->dev_lock), guard
     !uaudio_qdev || !uaudio_qdev->domain in uaudio_iommu_unmap() and
     uaudio_event_ring_cleanup_free(), clean up active uadev[] before clearing
     uaudio_qdev in uaudio_qmi_plat_remove(), and hold card_dev ref for dev_chip.
  5. [P1 Belum Tuntas R13] drivers/pci/controller/pci-msm.c: free GLOBAL_INT in
     msm_pcie_irq_init() err_ws and msm_pcie_irq_deinit(), flush drv_connect and
     clear drv_info/drv_supported on msm_pcie_remove() and filtered_bdfs error.
  6. [P1 Belum Tuntas R13] drivers/hwmon/qti_amoled_ecm.c: register
     devm_add_action_or_reset() to cancel average_work before IRQ and hwmon
     registration so LIFO teardown cancels work only after IRQ/sysfs removal.
  7. [P2 Regresi R13] drivers/pci/controller/pci-msm.c: make i2c_registered and
     rpmsg_registered static bool, guard unregister calls in pcie_exit(), and
     cancel_work_sync(&pcie_drv.drv_connect) after unregistering drivers.
  8. [P2 Terlewat R13] drivers/pci/controller/pci-msm.c: check gpio_to_irq() > 0
     before assigning pcie_dev->wake_n (avoid negative -errno wrap to u32).
  9. [P2 Terlewat R13] sound/usb/usb_audio_qmi_svc.c: call
     xhci_sec_event_ring_cleanup() on !xhci_pa and !va error paths in
     prepare_qmi_response() when !uaudio_qdev->er_mapped && !card_slot.
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 14 Group B R13 peer-review fixes (strict assert)."""

    # 1. drivers/perf/qcom_llcc_pmu.c (Bug 1 — P0 Regresi R13)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/perf/qcom_llcc_pmu.c",
        "/* COS17_R14_LLCC_PMU_ORDER_FIX */",
        "qcom_llcc_pmu.c check config != LLCC_RD_EV before event->cpu bounds",
        [
            (
                "\tif (event->cpu < 0 || event->cpu >= NUM_COUNTERS ||\n"
                "\t    event->cpu >= CLEAR_POS)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (config == LLCC_RD_EV) {\n"
                "\t\tevent->hw.config_base = event->attr.config;\n"
                "\t\treturn 0;\n"
                "\t} else\n"
                "\t\treturn -ENOENT;",
                "\t/* COS17_R14_LLCC_PMU_ORDER_FIX */\n"
                "\tif (config != LLCC_RD_EV)\n"
                "\t\treturn -ENOENT;\n\n"
                "\tif (event->cpu < 0 || event->cpu >= NUM_COUNTERS ||\n"
                "\t    event->cpu >= CLEAR_POS)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tevent->hw.config_base = event->attr.config;\n"
                "\treturn 0;",
            ),
        ],
    )

    # 2 & 3. net/neuron/protocol_bus.c (Bugs 2 & 3 — P0 Terlewat / P1 Regresi R13)
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/protocol_bus.c",
        "/* COS17_R14_NEURON_PROTO_LINK_FIX */",
        "protocol_bus.c set back-pointers before device_add and add device_links after device_add",
        [
            (
                "\tstruct device_link *app_link = NULL;\n"
                "\tconst char *process;\n"
                "\tstruct property *prop;\n"
                "\tunsigned int linked_chans = 0;\n"
                "\tint err;\n"
                "\tint i;",
                "\t/* COS17_R14_NEURON_PROTO_LINK_FIX */\n"
                "\tconst char *process;\n"
                "\tstruct property *prop;\n"
                "\tint err;\n"
                "\tint i;",
            ),
            (
                "\t/* Save channel pointers */\n"
                "\tprotocol_dev->channel_count = 0;\n"
                "\tfor (i = 0; i < channel_count; i++) {\n"
                "\t\tprotocol_dev->channels[i] = &(*channels[i]);\n"
                "\t\tget_device(&(*channels[i]).dev);\n"
                "\t\tprotocol_dev->channel_count++;\n"
                "\t}\n\n"
                "\t/* Save application pointer in protocol */\n"
                "\tprotocol_dev->application = app_dev;\n"
                "\tget_device(&app_dev->dev);\n\n"
                "\tapp_link = device_link_add(&protocol_dev->dev, &app_dev->dev, 0);\n"
                "\tif (!app_link) {\n"
                "\t\terr = -ENODEV;\n"
                "\t\tgoto fail_link;\n"
                "\t}\n\n"
                "\tfor (linked_chans = 0; linked_chans < channel_count;\n"
                "\t     linked_chans++) {\n"
                "\t\tif (!device_link_add(&protocol_dev->dev,\n"
                "\t\t\t\t     &protocol_dev->channels[linked_chans]->dev,\n"
                "\t\t\t\t     0)) {\n"
                "\t\t\terr = -ENODEV;\n"
                "\t\t\tgoto fail_chan_link;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\terr = device_add(&protocol_dev->dev);\n"
                "\tif (err)\n"
                "\t\tgoto fail_device_add;\n\n"
                "\treturn protocol_dev;\n\n"
                "fail_device_add:\n"
                "fail_chan_link:\n"
                "\twhile (linked_chans > 0) {\n"
                "\t\tlinked_chans--;\n"
                "\t\tdevice_link_remove(&protocol_dev->dev,\n"
                "\t\t\t\t   &protocol_dev->channels[linked_chans]->dev);\n"
                "\t}\n"
                "\tdevice_link_del(app_link);\n"
                "fail_link:\n"
                "fail_properties:\n"
                "\tput_device(&protocol_dev->dev);\n"
                "\treturn ERR_PTR(err);",
                "\t/* Save channel pointers and back-pointers before device_add */\n"
                "\tprotocol_dev->channel_count = 0;\n"
                "\tfor (i = 0; i < channel_count; i++) {\n"
                "\t\tprotocol_dev->channels[i] = &(*channels[i]);\n"
                "\t\tget_device(&(*channels[i]).dev);\n"
                "\t\tprotocol_dev->channels[i]->protocol = protocol_dev;\n"
                "\t\tget_device(&protocol_dev->dev);\n"
                "\t\tprotocol_dev->channel_count++;\n"
                "\t}\n\n"
                "\t/* Save application pointer and back-pointer before device_add */\n"
                "\tprotocol_dev->application = app_dev;\n"
                "\tget_device(&app_dev->dev);\n"
                "\tapp_dev->protocol = protocol_dev;\n"
                "\tget_device(&protocol_dev->dev);\n\n"
                "\terr = device_add(&protocol_dev->dev);\n"
                "\tif (err)\n"
                "\t\tgoto fail_device_add;\n\n"
                "\tif (!device_link_add(&protocol_dev->dev, &app_dev->dev, 0)) {\n"
                "\t\terr = -ENODEV;\n"
                "\t\tgoto fail_link;\n"
                "\t}\n\n"
                "\tfor (i = 0; i < channel_count; i++) {\n"
                "\t\tif (!device_link_add(&protocol_dev->dev,\n"
                "\t\t\t\t     &protocol_dev->channels[i]->dev, 0)) {\n"
                "\t\t\terr = -ENODEV;\n"
                "\t\t\tgoto fail_link;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\treturn protocol_dev;\n\n"
                "fail_link:\n"
                "\tdevice_unregister(&protocol_dev->dev);\n"
                "\tfor (i = 0; i < channel_count; i++) {\n"
                "\t\tprotocol_dev->channels[i]->protocol = NULL;\n"
                "\t\tput_device(&protocol_dev->dev);\n"
                "\t}\n"
                "\tapp_dev->protocol = NULL;\n"
                "\tput_device(&protocol_dev->dev);\n"
                "\treturn ERR_PTR(err);\n"
                "fail_device_add:\n"
                "\tfor (i = 0; i < protocol_dev->channel_count; i++) {\n"
                "\t\tprotocol_dev->channels[i]->protocol = NULL;\n"
                "\t\tput_device(&protocol_dev->dev);\n"
                "\t}\n"
                "\tapp_dev->protocol = NULL;\n"
                "\tput_device(&protocol_dev->dev);\n"
                "fail_properties:\n"
                "\tput_device(&protocol_dev->dev);\n"
                "\treturn ERR_PTR(err);",
            ),
        ],
    )

    # 2b. net/neuron/protocol/prot_block_server.c (Bug 2 — P0 Terlewat R13)
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/protocol/prot_block_server.c",
        "/* COS17_R14_NEURON_BLK_PROT_NULL_FIX */",
        "prot_block_server.c guard NULL prot in channel/app wakeup callbacks",
        [
            (
                "static int protocol_block_channel_wakeup(struct neuron_protocol *prot,\n"
                "\t\t\t\t\t unsigned int id)\n"
                "{\n"
                "\tstruct server_data *kdata;\n\n"
                "\tif (WARN_ON_ONCE(id >= CHANNEL_COUNT))\n"
                "\t\treturn -EINVAL;",
                "/* COS17_R14_NEURON_BLK_PROT_NULL_FIX */\n"
                "static int protocol_block_channel_wakeup(struct neuron_protocol *prot,\n"
                "\t\t\t\t\t unsigned int id)\n"
                "{\n"
                "\tstruct server_data *kdata;\n\n"
                "\tif (!prot)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tif (WARN_ON_ONCE(id >= CHANNEL_COUNT))\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "static int protocol_block_app_wakeup(struct neuron_protocol *prot,\n"
                "\t\t\t\t     unsigned int ev)\n"
                "{\n"
                "\tstruct server_data *kdata;\n\n"
                "\tif (WARN_ON_ONCE(ev >= EVENT_COUNT))\n"
                "\t\treturn -EINVAL;",
                "static int protocol_block_app_wakeup(struct neuron_protocol *prot,\n"
                "\t\t\t\t     unsigned int ev)\n"
                "{\n"
                "\tstruct server_data *kdata;\n\n"
                "\tif (!prot)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tif (WARN_ON_ONCE(ev >= EVENT_COUNT))\n"
                "\t\treturn -EINVAL;",
            ),
        ],
    )

    # 4 & 9. sound/usb/usb_audio_qmi_svc.c (Bugs 4 & 9 — P1 Belum Tuntas / P2 Terlewat R13)
    apply_anchor_patch(
        kroot,
        patch_file,
        "sound/usb/usb_audio_qmi_svc.c",
        "/* COS17_R14_UAUDIO_QDEV_LOCK_FIX */",
        "usb_audio_qmi_svc.c serialize uadev/uaudio_qdev with qdev_mutex, guard domain, fix plat_remove & event ring err cleanup",
        [
            (
                "static struct uaudio_dev uadev[SNDRV_CARDS];",
                "/* COS17_R14_UAUDIO_QDEV_LOCK_FIX */\n"
                "static DEFINE_MUTEX(qdev_mutex);\n"
                "static struct uaudio_dev uadev[SNDRV_CARDS];",
            ),
            (
                "\tif (!va || !iova_size)\n"
                "\t\treturn;\n\n"
                "\tswitch (mtype) {",
                "\tif (!va || !iova_size || !uaudio_qdev || !uaudio_qdev->domain)\n"
                "\t\treturn;\n\n"
                "\tswitch (mtype) {",
            ),
            (
                "\txhci_pa = xhci_get_sec_event_ring_phys_addr(subs->dev,\n"
                "\t\t\tresp->interrupter_num, &dma);\n"
                "\tif (!xhci_pa) {\n"
                "\t\tuaudio_err(\"failed to get sec event ring dma address\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto err;\n"
                "\t}\n\n"
                "\ter_newly_mapped = !uaudio_qdev->er_mapped;\n"
                "\tva = uaudio_iommu_map(MEM_EVENT_RING, dma_coherent, xhci_pa, PAGE_SIZE,\n"
                "\t\t\tNULL);\n"
                "\tif (!va) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err;\n"
                "\t}",
                "\txhci_pa = xhci_get_sec_event_ring_phys_addr(subs->dev,\n"
                "\t\t\tresp->interrupter_num, &dma);\n"
                "\tif (!xhci_pa) {\n"
                "\t\tuaudio_err(\"failed to get sec event ring dma address\\n\");\n"
                "\t\tif (!uaudio_qdev->er_mapped && !uaudio_qdev->card_slot)\n"
                "\t\t\txhci_sec_event_ring_cleanup(subs->dev,\n"
                "\t\t\t\t\tresp->interrupter_num);\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto err;\n"
                "\t}\n\n"
                "\ter_newly_mapped = !uaudio_qdev->er_mapped;\n"
                "\tva = uaudio_iommu_map(MEM_EVENT_RING, dma_coherent, xhci_pa, PAGE_SIZE,\n"
                "\t\t\tNULL);\n"
                "\tif (!va) {\n"
                "\t\tif (er_newly_mapped && !uaudio_qdev->card_slot)\n"
                "\t\t\txhci_sec_event_ring_cleanup(subs->dev,\n"
                "\t\t\t\t\tresp->interrupter_num);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err;\n"
                "\t}",
            ),
            (
                "static void uaudio_event_ring_cleanup_free(struct uaudio_dev *dev)\n"
                "{\n"
                "\tclear_bit(dev->card_num, &uaudio_qdev->card_slot);",
                "static void uaudio_event_ring_cleanup_free(struct uaudio_dev *dev)\n"
                "{\n"
                "\tif (!uaudio_qdev || !uaudio_qdev->domain)\n"
                "\t\treturn;\n\n"
                "\tclear_bit(dev->card_num, &uaudio_qdev->card_slot);",
            ),
            (
                "\tmutex_lock(&chip->dev_lock);\n"
                "\tdev = &uadev[card_num];\n\n"
                "\t/* clean up */\n"
                "\tif (!dev->udev) {\n"
                "\t\tuaudio_dbg(\"no clean up required\\n\");\n"
                "\t\tgoto done;\n"
                "\t}\n\n"
                "\tif (atomic_read(&dev->in_use)) {\n"
                "\t\tslot_id = dev->udev->slot_id;\n"
                "\t\tusb_core_id = dev->usb_core_id;\n"
                "\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\tif (!svc || !svc->client_connected) {\n"
                "\t\t\tuaudio_dbg(\"qmi client disconnected, skip wait\\n\");\n"
                "\t\t\tatomic_set(&dev->in_use, 0);\n"
                "\t\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\t\tgoto cleanup;\n"
                "\t\t}\n"
                "\t\tuaudio_dbg(\"sending qmi indication disconnect\\n\");\n"
                "\t\tuaudio_dbg(\"sq->sq_family:%x sq->sq_node:%x sq->sq_port:%x\\n\",\n"
                "\t\t\t\tsvc->client_sq.sq_family,\n"
                "\t\t\t\tsvc->client_sq.sq_node, svc->client_sq.sq_port);\n"
                "\t\tdisconnect_ind.dev_event = USB_AUDIO_DEV_DISCONNECT_V01;\n"
                "\t\tdisconnect_ind.slot_id = slot_id;\n"
                "\t\tdisconnect_ind.controller_num = usb_core_id;\n"
                "\t\tdisconnect_ind.controller_num_valid = 1;\n"
                "\t\tret = qmi_send_indication(svc->uaudio_svc_hdl, &svc->client_sq,\n"
                "\t\t\t\tQMI_UAUDIO_STREAM_IND_V01,\n"
                "\t\t\t\tQMI_UAUDIO_STREAM_IND_MSG_V01_MAX_MSG_LEN,\n"
                "\t\t\t\tqmi_uaudio_stream_ind_msg_v01_ei,\n"
                "\t\t\t\t&disconnect_ind);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tuaudio_err(\"qmi send failed with err: %d\\n\", ret);\n\n"
                "\t\tret = wait_event_interruptible_timeout(dev->disconnect_wq,\n"
                "\t\t\t\t!atomic_read(&dev->in_use),\n"
                "\t\t\t\tmsecs_to_jiffies(DEV_RELEASE_WAIT_TIMEOUT));\n"
                "\t\tif (!ret) {\n"
                "\t\t\tuaudio_err(\"timeout while waiting for dev_release\\n\");\n"
                "\t\t\tatomic_set(&dev->in_use, 0);\n"
                "\t\t} else if (ret < 0) {\n"
                "\t\t\tuaudio_err(\"failed with ret %d\\n\", ret);\n"
                "\t\t\tatomic_set(&dev->in_use, 0);\n"
                "\t\t}\n\n"
                "\t\tmutex_lock(&chip->dev_lock);\n"
                "\t}\n\n"
                "cleanup:\n"
                "\tuaudio_dev_cleanup(dev);\n"
                "done:\n"
                "\tmutex_unlock(&chip->dev_lock);",
                "\tmutex_lock(&qdev_mutex);\n"
                "\tmutex_lock(&chip->dev_lock);\n"
                "\tdev = &uadev[card_num];\n\n"
                "\t/* clean up */\n"
                "\tif (!dev->udev) {\n"
                "\t\tuaudio_dbg(\"no clean up required\\n\");\n"
                "\t\tgoto done;\n"
                "\t}\n\n"
                "\tif (atomic_read(&dev->in_use)) {\n"
                "\t\tslot_id = dev->udev->slot_id;\n"
                "\t\tusb_core_id = dev->usb_core_id;\n"
                "\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\tmutex_unlock(&qdev_mutex);\n"
                "\t\tif (!svc || !svc->client_connected) {\n"
                "\t\t\tuaudio_dbg(\"qmi client disconnected, skip wait\\n\");\n"
                "\t\t\tatomic_set(&dev->in_use, 0);\n"
                "\t\t\tmutex_lock(&qdev_mutex);\n"
                "\t\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\t\tgoto cleanup;\n"
                "\t\t}\n"
                "\t\tuaudio_dbg(\"sending qmi indication disconnect\\n\");\n"
                "\t\tuaudio_dbg(\"sq->sq_family:%x sq->sq_node:%x sq->sq_port:%x\\n\",\n"
                "\t\t\t\tsvc->client_sq.sq_family,\n"
                "\t\t\t\tsvc->client_sq.sq_node, svc->client_sq.sq_port);\n"
                "\t\tdisconnect_ind.dev_event = USB_AUDIO_DEV_DISCONNECT_V01;\n"
                "\t\tdisconnect_ind.slot_id = slot_id;\n"
                "\t\tdisconnect_ind.controller_num = usb_core_id;\n"
                "\t\tdisconnect_ind.controller_num_valid = 1;\n"
                "\t\tret = qmi_send_indication(svc->uaudio_svc_hdl, &svc->client_sq,\n"
                "\t\t\t\tQMI_UAUDIO_STREAM_IND_V01,\n"
                "\t\t\t\tQMI_UAUDIO_STREAM_IND_MSG_V01_MAX_MSG_LEN,\n"
                "\t\t\t\tqmi_uaudio_stream_ind_msg_v01_ei,\n"
                "\t\t\t\t&disconnect_ind);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tuaudio_err(\"qmi send failed with err: %d\\n\", ret);\n\n"
                "\t\tret = wait_event_interruptible_timeout(dev->disconnect_wq,\n"
                "\t\t\t\t!atomic_read(&dev->in_use),\n"
                "\t\t\t\tmsecs_to_jiffies(DEV_RELEASE_WAIT_TIMEOUT));\n"
                "\t\tif (!ret) {\n"
                "\t\t\tuaudio_err(\"timeout while waiting for dev_release\\n\");\n"
                "\t\t\tatomic_set(&dev->in_use, 0);\n"
                "\t\t} else if (ret < 0) {\n"
                "\t\t\tuaudio_err(\"failed with ret %d\\n\", ret);\n"
                "\t\t\tatomic_set(&dev->in_use, 0);\n"
                "\t\t}\n\n"
                "\t\tmutex_lock(&qdev_mutex);\n"
                "\t\tmutex_lock(&chip->dev_lock);\n"
                "\t}\n\n"
                "cleanup:\n"
                "\tuaudio_dev_cleanup(dev);\n"
                "done:\n"
                "\tmutex_unlock(&chip->dev_lock);\n"
                "\tmutex_unlock(&qdev_mutex);",
            ),
            (
                "\tif (!uaudio_qdev || !uaudio_qdev->domain) {\n"
                "\t\tuaudio_err(\"uaudio qmi device not ready\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto response;\n"
                "\t}\n\n"
                "\tsubs = find_snd_usb_substream(pcm_card_num, pcm_dev_num, direction,\n"
                "\t\t\t\t\t&chip, uaudio_disconnect_cb);\n"
                "\tif (!subs || !chip || atomic_read(&chip->shutdown)) {\n"
                "\t\tuaudio_err(\"can't find substream for card# %u, dev# %u dir%u\\n\",\n"
                "\t\t\t\tpcm_card_num, pcm_dev_num, direction);\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto response;\n"
                "\t}\n\n"
                "\tmutex_lock(&chip->dev_lock);\n"
                "\tinfo_idx = info_idx_from_ifnum(pcm_card_num, subs->interface,\n"
                "\t\treq_msg->enable);\n"
                "\tif (atomic_read(&chip->shutdown) || !subs->stream || !subs->stream->pcm\n"
                "\t\t\t|| !subs->stream->chip) {\n"
                "\t\tret = -ENODEV;\n"
                "\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\tgoto response;\n"
                "\t}\n\n"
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
                "\t}\n\n"
                "\tsubs->pcm_format = map_pcm_format(req_msg->audio_format);\n"
                "\tsubs->channels = req_msg->number_of_ch;\n"
                "\tsubs->cur_rate = req_msg->bit_rate;\n"
                "\tif (req_msg->service_interval_valid) {\n"
                "\t\tret = get_data_interval_from_si(subs,\n"
                "\t\t\t\t\t\treq_msg->service_interval);\n"
                "\t\tif (ret == -EINVAL) {\n"
                "\t\t\tuaudio_err(\"invalid service interval %u\\n\",\n"
                "\t\t\t\t\treq_msg->service_interval);\n"
                "\t\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\t\tgoto response;\n"
                "\t\t}\n\n"
                "\t\tdatainterval = ret;\n"
                "\t\tuaudio_dbg(\"data interval %u\\n\", ret);\n"
                "\t}\n\n"
                "\tuadev[pcm_card_num].ctrl_intf = chip->ctrl_intf;\n\n"
                "\tif (!req_msg->enable) {\n"
                "\t\tinfo = &uadev[pcm_card_num].info[info_idx];\n"
                "\t\tif (info->data_ep_pipe) {\n"
                "\t\t\tep = usb_pipe_endpoint(uadev[pcm_card_num].udev,\n"
                "\t\t\t\t\t\tinfo->data_ep_pipe);\n"
                "\t\t\tif (!ep)\n"
                "\t\t\t\tuaudio_dbg(\"no data ep\\n\");\n"
                "\t\t\telse\n"
                "\t\t\t\txhci_stop_endpoint(uadev[pcm_card_num].udev,\n"
                "\t\t\t\t\t\tep);\n"
                "\t\t\tinfo->data_ep_pipe = 0;\n"
                "\t\t}\n\n"
                "\t\tif (info->sync_ep_pipe) {\n"
                "\t\t\tep = usb_pipe_endpoint(uadev[pcm_card_num].udev,\n"
                "\t\t\t\t\t\tinfo->sync_ep_pipe);\n"
                "\t\t\tif (!ep)\n"
                "\t\t\t\tuaudio_dbg(\"no sync ep\\n\");\n"
                "\t\t\telse\n"
                "\t\t\t\txhci_stop_endpoint(uadev[pcm_card_num].udev,\n"
                "\t\t\t\t\t\tep);\n"
                "\t\t\tinfo->sync_ep_pipe = 0;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tret = snd_usb_enable_audio_stream(subs, datainterval, req_msg->enable);\n\n"
                "\tif (!ret && req_msg->enable) {\n"
                "\t\tret = prepare_qmi_response(subs, req_msg, &resp, info_idx);\n"
                "\t\tif (ret)\n"
                "\t\t\tsnd_usb_enable_audio_stream(subs, -EINVAL, 0);\n"
                "\t}\n\n"
                "\tmutex_unlock(&chip->dev_lock);\n\n"
                "response:\n"
                "\tif (chip && !req_msg->enable && ret != -EINVAL && ret != -ENODEV) {\n"
                "\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\tif (info_idx >= 0 && uadev[pcm_card_num].info &&\n"
                "\t\t    info_idx < uadev[pcm_card_num].num_intf) {\n"
                "\t\t\tinfo = &uadev[pcm_card_num].info[info_idx];\n"
                "\t\t\tif (info->in_use && uadev[pcm_card_num].udev) {\n"
                "\t\t\t\tuaudio_dev_intf_cleanup(\n"
                "\t\t\t\t\t\tuadev[pcm_card_num].udev,\n"
                "\t\t\t\t\t\tinfo);\n"
                "\t\t\t\tuaudio_dbg(\"release resources: intf# %d card# %d\\n\",\n"
                "\t\t\t\t\t\tsubs->interface, pcm_card_num);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (atomic_read(&uadev[pcm_card_num].in_use))\n"
                "\t\t\tkref_put(&uadev[pcm_card_num].kref,\n"
                "\t\t\t\t\tuaudio_dev_release);\n"
                "\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t}",
                "\tmutex_lock(&qdev_mutex);\n"
                "\tif (!uaudio_qdev || !uaudio_qdev->domain) {\n"
                "\t\tmutex_unlock(&qdev_mutex);\n"
                "\t\tuaudio_err(\"uaudio qmi device not ready\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto response;\n"
                "\t}\n\n"
                "\tsubs = find_snd_usb_substream(pcm_card_num, pcm_dev_num, direction,\n"
                "\t\t\t\t\t&chip, uaudio_disconnect_cb);\n"
                "\tif (!subs || !chip || atomic_read(&chip->shutdown)) {\n"
                "\t\tmutex_unlock(&qdev_mutex);\n"
                "\t\tuaudio_err(\"can't find substream for card# %u, dev# %u dir%u\\n\",\n"
                "\t\t\t\tpcm_card_num, pcm_dev_num, direction);\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto response;\n"
                "\t}\n\n"
                "\tmutex_lock(&chip->dev_lock);\n"
                "\tinfo_idx = info_idx_from_ifnum(pcm_card_num, subs->interface,\n"
                "\t\treq_msg->enable);\n"
                "\tif (atomic_read(&chip->shutdown) || !subs->stream || !subs->stream->pcm\n"
                "\t\t\t|| !subs->stream->chip) {\n"
                "\t\tret = -ENODEV;\n"
                "\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\tmutex_unlock(&qdev_mutex);\n"
                "\t\tgoto response;\n"
                "\t}\n\n"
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
                "\t\tmutex_unlock(&qdev_mutex);\n"
                "\t\tgoto response;\n"
                "\t}\n\n"
                "\tsubs->pcm_format = map_pcm_format(req_msg->audio_format);\n"
                "\tsubs->channels = req_msg->number_of_ch;\n"
                "\tsubs->cur_rate = req_msg->bit_rate;\n"
                "\tif (req_msg->service_interval_valid) {\n"
                "\t\tret = get_data_interval_from_si(subs,\n"
                "\t\t\t\t\t\treq_msg->service_interval);\n"
                "\t\tif (ret == -EINVAL) {\n"
                "\t\t\tuaudio_err(\"invalid service interval %u\\n\",\n"
                "\t\t\t\t\treq_msg->service_interval);\n"
                "\t\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\t\tmutex_unlock(&qdev_mutex);\n"
                "\t\t\tgoto response;\n"
                "\t\t}\n\n"
                "\t\tdatainterval = ret;\n"
                "\t\tuaudio_dbg(\"data interval %u\\n\", ret);\n"
                "\t}\n\n"
                "\tuadev[pcm_card_num].ctrl_intf = chip->ctrl_intf;\n\n"
                "\tif (!req_msg->enable) {\n"
                "\t\tinfo = &uadev[pcm_card_num].info[info_idx];\n"
                "\t\tif (info->data_ep_pipe) {\n"
                "\t\t\tep = usb_pipe_endpoint(uadev[pcm_card_num].udev,\n"
                "\t\t\t\t\t\tinfo->data_ep_pipe);\n"
                "\t\t\tif (!ep)\n"
                "\t\t\t\tuaudio_dbg(\"no data ep\\n\");\n"
                "\t\t\telse\n"
                "\t\t\t\txhci_stop_endpoint(uadev[pcm_card_num].udev,\n"
                "\t\t\t\t\t\tep);\n"
                "\t\t\tinfo->data_ep_pipe = 0;\n"
                "\t\t}\n\n"
                "\t\tif (info->sync_ep_pipe) {\n"
                "\t\t\tep = usb_pipe_endpoint(uadev[pcm_card_num].udev,\n"
                "\t\t\t\t\t\tinfo->sync_ep_pipe);\n"
                "\t\t\tif (!ep)\n"
                "\t\t\t\tuaudio_dbg(\"no sync ep\\n\");\n"
                "\t\t\telse\n"
                "\t\t\t\txhci_stop_endpoint(uadev[pcm_card_num].udev,\n"
                "\t\t\t\t\t\tep);\n"
                "\t\t\tinfo->sync_ep_pipe = 0;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tret = snd_usb_enable_audio_stream(subs, datainterval, req_msg->enable);\n\n"
                "\tif (!ret && req_msg->enable) {\n"
                "\t\tret = prepare_qmi_response(subs, req_msg, &resp, info_idx);\n"
                "\t\tif (ret)\n"
                "\t\t\tsnd_usb_enable_audio_stream(subs, -EINVAL, 0);\n"
                "\t}\n\n"
                "\tmutex_unlock(&chip->dev_lock);\n"
                "\tmutex_unlock(&qdev_mutex);\n\n"
                "response:\n"
                "\tif (chip && !req_msg->enable && ret != -EINVAL && ret != -ENODEV) {\n"
                "\t\tmutex_lock(&qdev_mutex);\n"
                "\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\tif (info_idx >= 0 && uadev[pcm_card_num].info &&\n"
                "\t\t    info_idx < uadev[pcm_card_num].num_intf) {\n"
                "\t\t\tinfo = &uadev[pcm_card_num].info[info_idx];\n"
                "\t\t\tif (info->in_use && uadev[pcm_card_num].udev) {\n"
                "\t\t\t\tuaudio_dev_intf_cleanup(\n"
                "\t\t\t\t\t\tuadev[pcm_card_num].udev,\n"
                "\t\t\t\t\t\tinfo);\n"
                "\t\t\t\tuaudio_dbg(\"release resources: intf# %d card# %d\\n\",\n"
                "\t\t\t\t\t\tsubs->interface, pcm_card_num);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (atomic_read(&uadev[pcm_card_num].in_use))\n"
                "\t\t\tkref_put(&uadev[pcm_card_num].kref,\n"
                "\t\t\t\t\tuaudio_dev_release);\n"
                "\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\tmutex_unlock(&qdev_mutex);\n"
                "\t}",
            ),
            (
                "\t/* find all active intf for set alt 0 and cleanup usb audio dev */\n"
                "\tfor (idx = 0; idx < SNDRV_CARDS; idx++) {\n"
                "\t\tif (!atomic_read(&uadev[idx].in_use))\n"
                "\t\t\tcontinue;\n\n"
                "\t\tdev_chip = NULL;\n"
                "\t\tfor (if_idx = 0; if_idx < uadev[idx].num_intf; if_idx++) {\n"
                "\t\t\tif (!uadev[idx].info || !uadev[idx].info[if_idx].in_use)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tinfo = &uadev[idx].info[if_idx];\n"
                "\t\t\tchip = NULL;\n"
                "\t\t\tsubs = find_snd_usb_substream(info->pcm_card_num,\n"
                "\t\t\t\t\t\t\tinfo->pcm_dev_num,\n"
                "\t\t\t\t\t\t\tinfo->direction,\n"
                "\t\t\t\t\t\t\t&chip,\n"
                "\t\t\t\t\t\t\tuaudio_disconnect_cb);\n"
                "\t\t\tif (!subs || !chip || atomic_read(&chip->shutdown)) {\n"
                "\t\t\t\tuaudio_dbg(\"no subs for c#%u, dev#%u dir%u\\n\",\n"
                "\t\t\t\t\t\tinfo->pcm_card_num,\n"
                "\t\t\t\t\t\tinfo->pcm_dev_num,\n"
                "\t\t\t\t\t\tinfo->direction);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\t\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\t\tif (!atomic_read(&chip->shutdown))\n"
                "\t\t\t\tsnd_usb_enable_audio_stream(subs, -EINVAL, 0);\n"
                "\t\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\t\tif (!dev_chip)\n"
                "\t\t\t\tdev_chip = chip;\n"
                "\t\t}\n"
                "\t\tatomic_set(&uadev[idx].in_use, 0);\n"
                "\t\tif (dev_chip) {\n"
                "\t\t\tmutex_lock(&dev_chip->dev_lock);\n"
                "\t\t\tuaudio_dev_cleanup(&uadev[idx]);\n"
                "\t\t\tmutex_unlock(&dev_chip->dev_lock);\n"
                "\t\t} else {\n"
                "\t\t\tuaudio_dev_cleanup(&uadev[idx]);\n"
                "\t\t}\n"
                "\t\twake_up(&uadev[idx].disconnect_wq);\n"
                "\t}",
                "\tmutex_lock(&qdev_mutex);\n"
                "\t/* find all active intf for set alt 0 and cleanup usb audio dev */\n"
                "\tfor (idx = 0; idx < SNDRV_CARDS; idx++) {\n"
                "\t\tif (!atomic_read(&uadev[idx].in_use))\n"
                "\t\t\tcontinue;\n\n"
                "\t\tdev_chip = NULL;\n"
                "\t\tfor (if_idx = 0; if_idx < uadev[idx].num_intf; if_idx++) {\n"
                "\t\t\tif (!uadev[idx].info || !uadev[idx].info[if_idx].in_use)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tinfo = &uadev[idx].info[if_idx];\n"
                "\t\t\tchip = NULL;\n"
                "\t\t\tsubs = find_snd_usb_substream(info->pcm_card_num,\n"
                "\t\t\t\t\t\t\tinfo->pcm_dev_num,\n"
                "\t\t\t\t\t\t\tinfo->direction,\n"
                "\t\t\t\t\t\t\t&chip,\n"
                "\t\t\t\t\t\t\tuaudio_disconnect_cb);\n"
                "\t\t\tif (!subs || !chip || atomic_read(&chip->shutdown)) {\n"
                "\t\t\t\tuaudio_dbg(\"no subs for c#%u, dev#%u dir%u\\n\",\n"
                "\t\t\t\t\t\tinfo->pcm_card_num,\n"
                "\t\t\t\t\t\tinfo->pcm_dev_num,\n"
                "\t\t\t\t\t\tinfo->direction);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\t\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\t\tif (!atomic_read(&chip->shutdown))\n"
                "\t\t\t\tsnd_usb_enable_audio_stream(subs, -EINVAL, 0);\n"
                "\t\t\tif (!dev_chip && chip->card) {\n"
                "\t\t\t\tget_device(&chip->card->card_dev);\n"
                "\t\t\t\tdev_chip = chip;\n"
                "\t\t\t}\n"
                "\t\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\t}\n"
                "\t\tatomic_set(&uadev[idx].in_use, 0);\n"
                "\t\tif (dev_chip) {\n"
                "\t\t\tmutex_lock(&dev_chip->dev_lock);\n"
                "\t\t\tuaudio_dev_cleanup(&uadev[idx]);\n"
                "\t\t\tmutex_unlock(&dev_chip->dev_lock);\n"
                "\t\t\tput_device(&dev_chip->card->card_dev);\n"
                "\t\t} else {\n"
                "\t\t\tuaudio_dev_cleanup(&uadev[idx]);\n"
                "\t\t}\n"
                "\t\twake_up(&uadev[idx].disconnect_wq);\n"
                "\t}\n"
                "\tmutex_unlock(&qdev_mutex);",
            ),
            (
                "static int uaudio_qmi_plat_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct iova_info *info, *tmp;\n\n"
                "\tuaudio_qmi_svc_exit();\n\n"
                "\tif (!uaudio_qdev)\n"
                "\t\treturn 0;\n\n"
                "\tlist_for_each_entry_safe(info, tmp, &uaudio_qdev->xfer_ring_list,\n"
                "\t\t\t\t list) {\n"
                "\t\tlist_del(&info->list);\n"
                "\t\tkfree(info);\n"
                "\t}\n"
                "\tlist_for_each_entry_safe(info, tmp, &uaudio_qdev->xfer_buf_list,\n"
                "\t\t\t\t list) {\n"
                "\t\tlist_del(&info->list);\n"
                "\t\tkfree(info);\n"
                "\t}\n\n"
                "\tif (uaudio_qdev->domain) {\n"
                "\t\tiommu_detach_device(uaudio_qdev->domain, &pdev->dev);\n"
                "\t\tiommu_domain_free(uaudio_qdev->domain);\n"
                "\t\tuaudio_qdev->domain = NULL;\n"
                "\t}\n"
                "\tuaudio_qdev = NULL;\n\n"
                "\treturn 0;\n"
                "}",
                "static int uaudio_qmi_plat_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct iova_info *info, *tmp;\n"
                "\tint idx;\n\n"
                "\tuaudio_qmi_svc_exit();\n\n"
                "\tmutex_lock(&qdev_mutex);\n"
                "\tif (!uaudio_qdev) {\n"
                "\t\tmutex_unlock(&qdev_mutex);\n"
                "\t\treturn 0;\n"
                "\t}\n\n"
                "\tfor (idx = 0; idx < SNDRV_CARDS; idx++) {\n"
                "\t\tif (uadev[idx].udev || atomic_read(&uadev[idx].in_use)) {\n"
                "\t\t\tatomic_set(&uadev[idx].in_use, 0);\n"
                "\t\t\tuaudio_dev_cleanup(&uadev[idx]);\n"
                "\t\t\twake_up(&uadev[idx].disconnect_wq);\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tlist_for_each_entry_safe(info, tmp, &uaudio_qdev->xfer_ring_list,\n"
                "\t\t\t\t list) {\n"
                "\t\tlist_del(&info->list);\n"
                "\t\tkfree(info);\n"
                "\t}\n"
                "\tlist_for_each_entry_safe(info, tmp, &uaudio_qdev->xfer_buf_list,\n"
                "\t\t\t\t list) {\n"
                "\t\tlist_del(&info->list);\n"
                "\t\tkfree(info);\n"
                "\t}\n\n"
                "\tif (uaudio_qdev->domain) {\n"
                "\t\tiommu_detach_device(uaudio_qdev->domain, &pdev->dev);\n"
                "\t\tiommu_domain_free(uaudio_qdev->domain);\n"
                "\t\tuaudio_qdev->domain = NULL;\n"
                "\t}\n"
                "\tuaudio_qdev = NULL;\n"
                "\tmutex_unlock(&qdev_mutex);\n\n"
                "\treturn 0;\n"
                "}",
            ),
        ],
    )

    # 5, 7 & 8. drivers/pci/controller/pci-msm.c (Bugs 5, 7 & 8)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/pci/controller/pci-msm.c",
        "/* COS17_R14_PCI_MSM_FIX */",
        "pci-msm.c fix wake_n negative irq, GLOBAL_INT free, drv_info/drv_connect cleanup, static reg flags",
        [
            (
                "\tpcie_dev->wake_n = 0;\n"
                "\tif (pcie_dev->gpio[MSM_PCIE_GPIO_WAKE].num)\n"
                "\t\tpcie_dev->wake_n =\n"
                "\t\t\tgpio_to_irq(pcie_dev->gpio[MSM_PCIE_GPIO_WAKE].num);",
                "\t/* COS17_R14_PCI_MSM_FIX */\n"
                "\tpcie_dev->wake_n = 0;\n"
                "\tif (pcie_dev->gpio[MSM_PCIE_GPIO_WAKE].num) {\n"
                "\t\tint irq = gpio_to_irq(pcie_dev->gpio[MSM_PCIE_GPIO_WAKE].num);\n\n"
                "\t\tif (irq > 0)\n"
                "\t\t\tpcie_dev->wake_n = irq;\n"
                "\t}",
            ),
            (
                "err_ws:\n"
                "\twakeup_source_unregister(dev->ws);\n"
                "\tdev->ws = NULL;\n"
                "\treturn rc;\n"
                "}\n\n"
                "static void msm_pcie_irq_deinit(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tPCIE_DBG(dev, \"RC%d\\n\", dev->rc_idx);\n\n"
                "\tif (dev->wake_n) {\n"
                "\t\tdisable_irq_wake(dev->wake_n);\n"
                "\t\tdisable_irq(dev->wake_n);\n"
                "\t\tcancel_work_sync(&dev->handle_wake_work);\n"
                "\t}\n\n"
                "\twakeup_source_unregister(dev->ws);\n"
                "\tdev->ws = NULL;\n"
                "}",
                "err_ws:\n"
                "\tif (dev->irq[MSM_PCIE_INT_GLOBAL_INT].num)\n"
                "\t\tdevm_free_irq(pdev, dev->irq[MSM_PCIE_INT_GLOBAL_INT].num,\n"
                "\t\t\t      dev);\n"
                "\twakeup_source_unregister(dev->ws);\n"
                "\tdev->ws = NULL;\n"
                "\treturn rc;\n"
                "}\n\n"
                "static void msm_pcie_irq_deinit(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tPCIE_DBG(dev, \"RC%d\\n\", dev->rc_idx);\n\n"
                "\tif (dev->wake_n) {\n"
                "\t\tdisable_irq_wake(dev->wake_n);\n"
                "\t\tdisable_irq(dev->wake_n);\n"
                "\t\tcancel_work_sync(&dev->handle_wake_work);\n"
                "\t}\n"
                "\tif (dev->pdev && dev->irq[MSM_PCIE_INT_GLOBAL_INT].num)\n"
                "\t\tdevm_free_irq(&dev->pdev->dev,\n"
                "\t\t\t      dev->irq[MSM_PCIE_INT_GLOBAL_INT].num, dev);\n\n"
                "\twakeup_source_unregister(dev->ws);\n"
                "\tdev->ws = NULL;\n"
                "}",
            ),
            (
                "\t\tif (!pcie_dev->filtered_bdfs) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tpcie_dev->drv_ready = false;\n"
                "\t\t\tmsm_pcie_sysfs_exit(pcie_dev);\n"
                "\t\t\tmsm_pcie_irq_deinit(pcie_dev);\n"
                "\t\t\tmsm_pcie_gpio_deinit(pcie_dev);\n"
                "\t\t\tmsm_pcie_release_resources(pcie_dev);\n"
                "\t\t\tgoto decrease_rc_num; /* COS17_PCI_MSM_PROBE_MUTEX_FIX */\n"
                "\t\t}",
                "\t\tif (!pcie_dev->filtered_bdfs) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tpcie_dev->drv_ready = false;\n"
                "\t\t\tflush_work(&pcie_drv.drv_connect);\n"
                "\t\t\tpcie_dev->drv_info = NULL;\n"
                "\t\t\tpcie_dev->drv_supported = false;\n"
                "\t\t\tmsm_pcie_sysfs_exit(pcie_dev);\n"
                "\t\t\tmsm_pcie_irq_deinit(pcie_dev);\n"
                "\t\t\tmsm_pcie_gpio_deinit(pcie_dev);\n"
                "\t\t\tmsm_pcie_release_resources(pcie_dev);\n"
                "\t\t\tgoto decrease_rc_num; /* COS17_PCI_MSM_PROBE_MUTEX_FIX */\n"
                "\t\t}",
            ),
            (
                "\tmsm_pcie_dev[rc_idx].drv_ready = false;\n"
                "\tmsm_pcie_sysfs_exit(&msm_pcie_dev[rc_idx]);",
                "\tmsm_pcie_dev[rc_idx].drv_ready = false;\n"
                "\tflush_work(&pcie_drv.drv_connect);\n"
                "\tmsm_pcie_dev[rc_idx].drv_info = NULL;\n"
                "\tmsm_pcie_dev[rc_idx].drv_supported = false;\n"
                "\tmsm_pcie_sysfs_exit(&msm_pcie_dev[rc_idx]);",
            ),
            (
                "static int __init pcie_init(void)\n"
                "{\n"
                "\tint ret = 0, i;\n"
                "\tbool i2c_registered = false;\n"
                "\tbool rpmsg_registered = false;\n"
                "\tchar rc_name[MAX_RC_NAME_LEN];",
                "static bool i2c_registered;\n"
                "static bool rpmsg_registered;\n\n"
                "static int __init pcie_init(void)\n"
                "{\n"
                "\tint ret = 0, i;\n"
                "\tchar rc_name[MAX_RC_NAME_LEN];",
            ),
            (
                "\tsubsys_unregister_early_notifier(\"adsp\", PCIE_DRV_LAYER_NOTIF);\n"
                "\tunregister_rpmsg_driver(&msm_pcie_drv_rpmsg_driver);\n"
                "\tcancel_work_sync(&pcie_drv.drv_connect);\n"
                "\tplatform_driver_unregister(&msm_pcie_driver);\n"
                "\tpci_unregister_driver(&msm_pci_driver);\n"
                "\ti2c_del_driver(&pcie_i2c_ctrl_driver);",
                "\tsubsys_unregister_early_notifier(\"adsp\", PCIE_DRV_LAYER_NOTIF);\n"
                "\tif (rpmsg_registered) {\n"
                "\t\tunregister_rpmsg_driver(&msm_pcie_drv_rpmsg_driver);\n"
                "\t\trpmsg_registered = false;\n"
                "\t}\n"
                "\tplatform_driver_unregister(&msm_pcie_driver);\n"
                "\tpci_unregister_driver(&msm_pci_driver);\n"
                "\tif (i2c_registered) {\n"
                "\t\ti2c_del_driver(&pcie_i2c_ctrl_driver);\n"
                "\t\ti2c_registered = false;\n"
                "\t}\n"
                "\tcancel_work_sync(&pcie_drv.drv_connect);",
            ),
        ],
    )

    # 6. drivers/hwmon/qti_amoled_ecm.c (Bug 6 — P1 Belum Tuntas R13)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/hwmon/qti_amoled_ecm.c",
        "/* COS17_R14_AMOLED_ECM_LIFO_FIX */",
        "qti_amoled_ecm.c cancel average_work via devm action registered before IRQ and hwmon",
        [
            (
                "static int qti_amoled_ecm_probe(struct platform_device *pdev)",
                "/* COS17_R14_AMOLED_ECM_LIFO_FIX */\n"
                "static void ecm_cancel_average_work(void *data)\n"
                "{\n"
                "\tcancel_delayed_work_sync(data);\n"
                "}\n\n"
                "static int qti_amoled_ecm_probe(struct platform_device *pdev)",
            ),
            (
                "\tINIT_DELAYED_WORK(&ecm->average_work, ecm_average_work);\n\n"
                "\tmutex_init(&ecm->sdam_lock);\n\n"
                "\tdev_set_drvdata(ecm->dev, ecm);",
                "\tINIT_DELAYED_WORK(&ecm->average_work, ecm_average_work);\n\n"
                "\tmutex_init(&ecm->sdam_lock);\n\n"
                "\tdev_set_drvdata(ecm->dev, ecm);\n\n"
                "\trc = devm_add_action_or_reset(&pdev->dev,\n"
                "\t\t\tecm_cancel_average_work, &ecm->average_work);\n"
                "\tif (rc)\n"
                "\t\treturn rc;",
            ),
        ],
    )

    # 10. techpack/audio/asoc/msm-qti-pp-config.c: silence expected missing automotive kctl
    # "ADSP COPP Callback Event" (only registered in msm-pcm-routing-auto.c, not mobile taoyao).
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-qti-pp-config.c",
        "/* COS17_R14_ADM_PP_KCTL_QUIET */",
        "msm-qti-pp-config.c downgrade expected missing automotive kctl log to pr_debug",
        [
            (
                "\tsnprintf(mixer_str, ctl_len, \"%s\", mixer_ctl_name);\n"
                "\tkctl = snd_soc_card_get_kcontrol(rtd->card, mixer_str);\n"
                "\tkfree(mixer_str);\n"
                "\tif (!kctl) {\n"
                "\t\tpr_err(\"%s: failed to get kctl.\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n\n"
                "\tif (kctl->private_data != NULL) {",
                "\tsnprintf(mixer_str, ctl_len, \"%s\", mixer_ctl_name);\n"
                "\tkctl = snd_soc_card_get_kcontrol(rtd->card, mixer_str);\n"
                "\tkfree(mixer_str);\n"
                "\tif (!kctl) { /* COS17_R14_ADM_PP_KCTL_QUIET */\n"
                "\t\tpr_debug(\"%s: failed to get kctl.\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n\n"
                "\tif (kctl->private_data != NULL) {",
            ),
            (
                "\tsnprintf(mixer_str, ctl_len, \"%s\", mixer_ctl_name);\n"
                "\tkctl = snd_soc_card_get_kcontrol(rtd->card, mixer_str);\n"
                "\tkfree(mixer_str);\n"
                "\tif (!kctl) {\n"
                "\t\tpr_err(\"%s: failed to get kctl.\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n\n"
                "\tkctl_prtd = (struct dsp_adm_callback_prtd *)",
                "\tsnprintf(mixer_str, ctl_len, \"%s\", mixer_ctl_name);\n"
                "\tkctl = snd_soc_card_get_kcontrol(rtd->card, mixer_str);\n"
                "\tkfree(mixer_str);\n"
                "\tif (!kctl) {\n"
                "\t\tpr_debug(\"%s: failed to get kctl.\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto done;\n"
                "\t}\n\n"
                "\tkctl_prtd = (struct dsp_adm_callback_prtd *)",
            ),
        ],
    )

    # 11. drivers/input/touchscreen/goodix_9916/: downgrade per-touch/per-event ts_info spam
    # to ts_debug (gated by debug_log_flag) so dmesg keeps early boot logs (0-72s).
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_brl_hw.c",
        "/* COS17_R14_GTP_QUIET_LOG */",
        "goodix_brl_hw.c downgrade brl_event_handler event_status spam to ts_debug",
        [
            (
                "\tevent_status = pre_buf[0];\n"
                "\tts_info(\"event_status = %d\\n\",event_status);",
                "\tevent_status = pre_buf[0];\n"
                "\tts_debug(\"event_status = %d\", event_status); /* COS17_R14_GTP_QUIET_LOG */",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_ts_core.c",
        "/* COS17_R14_GTP_QUIET_LOG */",
        "goodix_ts_core.c downgrade BTN_TOUCH DOWN/UP spam to ts_debug",
        [
            (
                "\t\tinput_report_key(dev, BTN_TOUCH, 1);\n"
                "\t\tts_info(\"BTN_TOUCH DOWN, touch num: %d\", touch_num);",
                "\t\tinput_report_key(dev, BTN_TOUCH, 1);\n"
                "\t\tts_debug(\"BTN_TOUCH DOWN, touch num: %d\", touch_num); /* COS17_R14_GTP_QUIET_LOG */",
            ),
            (
                "\t\tinput_report_key(dev, BTN_TOUCH, 0);\n"
                "\t\tts_info(\"BTN_TOUCH UP, touch num: %d\", touch_num);",
                "\t\tinput_report_key(dev, BTN_TOUCH, 0);\n"
                "\t\tts_debug(\"BTN_TOUCH UP, touch num: %d\", touch_num);",
            ),
        ],
    )

    # 12. techpack/audio/dsp/q6asm.c: downgrade expected missing optional ACDB ASM Cal
    # lookup log (cal_index 2, app_type 69937, buffer_number 8) from pr_err to pr_debug.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/q6asm.c",
        "/* COS17_R14_Q6ASM_CAL_QUIET */",
        "q6asm.c downgrade missing optional ASM Cal lookup log to pr_debug",
        [
            (
                "\tpr_err(\"%s: Can't find ASM Cal for cal_index %d app_type %d buffer_number %d\\n\",\n"
                "\t\t\t__func__, cal_index, app_type, buffer_idx_w_path);",
                "\tpr_debug(\"%s: Can't find ASM Cal for cal_index %d app_type %d buffer_number %d\\n\", /* COS17_R14_Q6ASM_CAL_QUIET */\n"
                "\t\t\t__func__, cal_index, app_type, buffer_idx_w_path);",
            ),
        ],
    )

    # 13. drivers/staging/qcacld-3.0/core/wma/src/wma_utils.c: downgrade verbose
    # per-event pr_info spam in wma_stats_ext_event_handler (after %pK patch).
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/wma/src/wma_utils.c",
        "/* COS17_R14_WMA_STATS_QUIET */",
        "wma_utils.c downgrade wma_stats_ext_event_handler pr_info spam to pr_debug",
        [
            (
                "\tpr_info(\"%s: Posting stats ext event to SME\", __func__);",
                "\tpr_debug(\"%s: Posting stats ext event to SME\", __func__); /* COS17_R14_WMA_STATS_QUIET */",
            ),
            (
                "\talloc_len = sizeof(tSirStatsExtEvent);\n"
                "\tpr_info(\"%s: %d: alloc_len: %u\", __func__, __LINE__, alloc_len);\n"
                "\talloc_len += stats_ext_info->data_len;\n"
                "\tpr_info(\"%s: %d: alloc_len: %u\", __func__, __LINE__, alloc_len);\n"
                "\talloc_len += sizeof(struct cdp_txrx_ext_stats);\n"
                "\tpr_info(\"%s: %d: alloc_len: %u\", __func__, __LINE__, alloc_len);",
                "\talloc_len = sizeof(tSirStatsExtEvent);\n"
                "\tpr_debug(\"%s: %d: alloc_len: %u\", __func__, __LINE__, alloc_len);\n"
                "\talloc_len += stats_ext_info->data_len;\n"
                "\tpr_debug(\"%s: %d: alloc_len: %u\", __func__, __LINE__, alloc_len);\n"
                "\talloc_len += sizeof(struct cdp_txrx_ext_stats);\n"
                "\tpr_debug(\"%s: %d: alloc_len: %u\", __func__, __LINE__, alloc_len);",
            ),
            (
                "\tpr_info(\"%s: %d: memcpy %pK %pK len %d\", __func__, __LINE__, /* COS17_WMA_UTILS_NO_PX_LEAK */\n"
                "\t\tstats_ext_event->event_data, buf_ptr,\n"
                "\t\tstats_ext_event->event_data_len);\n"
                "\tqdf_mem_copy(stats_ext_event->event_data,\n"
                "\t\t     buf_ptr, stats_ext_event->event_data_len);\n\n"
                "\tcdp_txrx_ext_stats_request(soc_hdl, OL_TXRX_PDEV_ID, &ext_stats);\n"
                "\tpr_info(\"%s: %d: memcpy %pK %pK len %zu\", __func__, __LINE__,\n"
                "\t\tstats_ext_event->event_data +\n"
                "\t\tstats_ext_event->event_data_len, &ext_stats,\n"
                "\t\tsizeof(struct cdp_txrx_ext_stats));",
                "\tpr_debug(\"%s: %d: memcpy %pK %pK len %d\", __func__, __LINE__, /* COS17_WMA_UTILS_NO_PX_LEAK */\n"
                "\t\tstats_ext_event->event_data, buf_ptr,\n"
                "\t\tstats_ext_event->event_data_len);\n"
                "\tqdf_mem_copy(stats_ext_event->event_data,\n"
                "\t\t     buf_ptr, stats_ext_event->event_data_len);\n\n"
                "\tcdp_txrx_ext_stats_request(soc_hdl, OL_TXRX_PDEV_ID, &ext_stats);\n"
                "\tpr_debug(\"%s: %d: memcpy %pK %pK len %zu\", __func__, __LINE__,\n"
                "\t\tstats_ext_event->event_data +\n"
                "\t\tstats_ext_event->event_data_len, &ext_stats,\n"
                "\t\tsizeof(struct cdp_txrx_ext_stats));",
            ),
            (
                "\tpr_info(\"%s: stats ext event Posted to SME\", __func__);",
                "\tpr_debug(\"%s: stats ext event Posted to SME\", __func__);",
            ),
        ],
    )

    # 14. drivers/power/supply/qti_battery_charger.c: downgrade routine batt_thermal
    # polling log from pr_err to pr_debug to reduce dmesg ring-buffer churn.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/power/supply/qti_battery_charger.c",
        "/* COS17_R14_BATT_THERM_QUIET */",
        "qti_battery_charger.c downgrade routine batt_thermal polling log to pr_debug",
        [
            (
                "\tpr_err(\"batt_thermal temp:%d ,delta:%ld blank_state=%d chg_type=%s tl:=%d  ffc:=%d, pd_verifed:=%d\\n\",\n"
                "\t\tbatt_temp, delta, bcdev->blank_state,\n"
                "\t\tget_usb_type_name(pst->prop[XM_PROP_REAL_TYPE]),\n"
                "\t\tbcdev->curr_thermal_level, pst->prop[XM_PROP_FASTCHGMODE], pst->prop[XM_PROP_PD_VERIFED]);",
                "\tpr_debug(\"batt_thermal temp:%d ,delta:%ld blank_state=%d chg_type=%s tl:=%d  ffc:=%d, pd_verifed:=%d\\n\", /* COS17_R14_BATT_THERM_QUIET */\n"
                "\t\tbatt_temp, delta, bcdev->blank_state,\n"
                "\t\tget_usb_type_name(pst->prop[XM_PROP_REAL_TYPE]),\n"
                "\t\tbcdev->curr_thermal_level, pst->prop[XM_PROP_FASTCHGMODE], pst->prop[XM_PROP_PD_VERIFED]);",
            ),
        ],
    )

    # 15. drivers/input/touchscreen/goodix_9916/goodix_brl_hw.c: keep real non-zero
    # header checksum errors at ts_err, downgrade cleared event_status (0x00) race to ts_debug.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_brl_hw.c",
        "/* COS17_R14_GTP_CHKSUM_QUIET */",
        "goodix_brl_hw.c downgrade cleared event_status checksum race to ts_debug",
        [
            (
                "\tif (checksum_cmp(pre_buf, IRQ_EVENT_HEAD_LEN, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\tts_err(\"touch head checksum err\");\n"
                "\t\tts_err(\"touch_head %*ph\", IRQ_EVENT_HEAD_LEN, pre_buf);\n"
                "\t\tts_event->retry = 1;\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (checksum_cmp(pre_buf, IRQ_EVENT_HEAD_LEN, CHECKSUM_MODE_U8_LE)) {\n"
                "\t\t/* COS17_R14_GTP_CHKSUM_QUIET */\n"
                "\t\tif (pre_buf[0]) {\n"
                "\t\t\tts_err(\"touch head checksum err\");\n"
                "\t\t\tts_err(\"touch_head %*ph\", IRQ_EVENT_HEAD_LEN, pre_buf);\n"
                "\t\t} else {\n"
                "\t\t\tts_debug(\"touch head checksum err (cleared event_status)\");\n"
                "\t\t\tts_debug(\"touch_head %*ph\", IRQ_EVENT_HEAD_LEN, pre_buf);\n"
                "\t\t}\n"
                "\t\tts_event->retry = 1;\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
        ],
    )

    # 16. techpack/audio/asoc/codecs/tfa9874/src/tfa98xx.c: vendor overrides pr_debug
    # and pr_info to printk(KERN_INFO "[TFA9874] ..."); silence them with no_printk
    # (warning-free, keeps pr_err intact).
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/tfa9874/src/tfa98xx.c",
        "/* COS17_R14_TFA9874_QUIET_LOG */",
        "tfa98xx.c silence vendor pr_debug/pr_info KERN_INFO overrides (keep pr_err)",
        [
            (
                "#define pr_debug(fmt, args...) printk(KERN_INFO \"[TFA9874] \" pr_fmt(fmt), ##args)\n"
                "#define pr_info(fmt, args...) printk(KERN_INFO \"[TFA9874] \" pr_fmt(fmt), ##args)\n"
                "#define pr_err(fmt, args...) printk(KERN_ERR \"[tfa9874] \" pr_fmt(fmt), ##args)",
                "/* COS17_R14_TFA9874_QUIET_LOG */\n"
                "#define pr_debug(fmt, args...) no_printk(KERN_DEBUG \"[TFA9874] \" pr_fmt(fmt), ##args)\n"
                "#define pr_info(fmt, args...) no_printk(KERN_DEBUG \"[TFA9874] \" pr_fmt(fmt), ##args)\n"
                "#define pr_err(fmt, args...) printk(KERN_ERR \"[tfa9874] \" pr_fmt(fmt), ##args)",
            ),
        ],
    )

    # 17. techpack/audio/asoc/codecs/tfa9874/src/tfa_dsp.c: redirect verbose [tfa98xx]
    # pr_info/pr_debug tracing to no_printk (keeps pr_err intact).
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/tfa9874/src/tfa_dsp.c",
        "/* COS17_R14_TFA_DSP_QUIET_LOG */",
        "tfa_dsp.c redirect verbose pr_info/pr_debug tracing to no_printk (keep pr_err)",
        [
            (
                "\t#define pr_fmt(fmt) \"[tfa98xx] %s(): \" fmt, __func__\n"
                "#endif",
                "\t#define pr_fmt(fmt) \"[tfa98xx] %s(): \" fmt, __func__\n"
                "\t/* COS17_R14_TFA_DSP_QUIET_LOG */\n"
                "\t#ifdef pr_info\n"
                "\t#undef pr_info\n"
                "\t#endif\n"
                "\t#define pr_info(fmt, args...) no_printk(KERN_DEBUG pr_fmt(fmt), ##args)\n"
                "\t#ifdef pr_debug\n"
                "\t#undef pr_debug\n"
                "\t#endif\n"
                "\t#define pr_debug(fmt, args...) no_printk(KERN_DEBUG pr_fmt(fmt), ##args)\n"
                "#endif",
            ),
        ],
    )

    # 18. drivers/input/touchscreen/goodix_9916/goodix_ts_core.c: downgrade routine
    # suspend/resume entry logs to ts_debug (keep print_ic_info/gesture/ESD visible).
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/input/touchscreen/goodix_9916/goodix_ts_core.c",
        "/* COS17_R14_GTP_PM_QUIET_LOG */",
        "goodix_ts_core.c downgrade pm_suspend/pm_resume enter logs to ts_debug",
        [
            (
                "static int goodix_ts_pm_suspend(struct device *dev)\n"
                "{\n"
                "\tstruct goodix_ts_core *core_data =\n"
                "\t\tdev_get_drvdata(dev);\n\n"
                "\tts_info(\"%s enter\", __func__);",
                "static int goodix_ts_pm_suspend(struct device *dev)\n"
                "{\n"
                "\tstruct goodix_ts_core *core_data =\n"
                "\t\tdev_get_drvdata(dev);\n\n"
                "\tts_debug(\"%s enter\", __func__); /* COS17_R14_GTP_PM_QUIET_LOG */",
            ),
            (
                "static int goodix_ts_pm_resume(struct device *dev)\n"
                "{\n"
                "\tstruct goodix_ts_core *core_data =\n"
                "\t\tdev_get_drvdata(dev);\n"
                "\tts_info(\"%s enter.\", __func__);",
                "static int goodix_ts_pm_resume(struct device *dev)\n"
                "{\n"
                "\tstruct goodix_ts_core *core_data =\n"
                "\t\tdev_get_drvdata(dev);\n"
                "\tts_debug(\"%s enter.\", __func__);",
            ),
        ],
    )


