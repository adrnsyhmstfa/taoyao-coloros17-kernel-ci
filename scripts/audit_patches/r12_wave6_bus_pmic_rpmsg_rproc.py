"""Round 12 Wave 6 deep semantic audit fixes.

Covers 30 audited compiled sources (30/30 modified):
  1. drivers/rpmsg/qcom_glink_native.c
  2. drivers/rpmsg/qcom_glink_smem.c
  3. drivers/rpmsg/qcom_glink_spss.c
  4. drivers/rpmsg/rpmsg_char.c
  5. drivers/rpmsg/rpmsg_core.c
  6. drivers/remoteproc/remoteproc_core.c
  7. drivers/remoteproc/remoteproc_debugfs.c
  8. drivers/remoteproc/remoteproc_elf_loader.c
  9. drivers/remoteproc/remoteproc_sysfs.c
 10. drivers/remoteproc/remoteproc_virtio.c
 11. drivers/slimbus/slim-msm-ngd.c
 12. drivers/slimbus/slim-msm.c
 13. drivers/slimbus/slimbus.c
 14. drivers/spmi/spmi-pmic-arb.c
 15. drivers/spmi/spmi.c
 16. drivers/i2c/busses/i2c-msm-geni.c
 17. drivers/spi/spi-msm-geni.c
 18. drivers/tty/serial/msm_geni_serial.c
 19. drivers/iio/adc/qcom-spmi-adc5.c
 20. drivers/iio/adc/qcom-vadc-common.c
 21. drivers/nvmem/core.c
 22. drivers/nvmem/qcom-spmi-sdam.c
 23. drivers/nvmem/qfprom.c
 24. drivers/edac/kryo_arm64_edac.c
 25. drivers/edac/qcom_edac.c
 26. drivers/rtc/rtc-pm8xxx.c
 27. drivers/mfd/qcom-i2c-pmic.c
 28. drivers/mfd/qcom-spmi-pmic.c
 29. drivers/mailbox/msm_qmp.c
 30. drivers/hwspinlock/qcom_hwspinlock.c

Preserves existing COS17_* markers in qcom-i2c-pmic.c, nvmem/core.c,
slim-msm.c, rpmsg_core.c, and slimbus.c without duplication.
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 12 Wave 6 audit fixes."""
    # =========================================================================
    # 1. drivers/rpmsg/qcom_glink_native.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/rpmsg/qcom_glink_native.c",
        "/* COS17_R12_W6_GLINK_NATIVE_FIX */",
        "qcom_glink_native.c NUL/overflow/leak/refcount/IRQ/probe/remove fixes",
        [
            (
                "\tkfree(channel->name);\n"
                "\tkfree(channel);",
                "\t/* COS17_R12_W6_GLINK_NATIVE_FIX */\n"
                "\tif (channel->buf) {\n"
                "\t\tkfree(channel->buf->data);\n"
                "\t\tkfree(channel->buf);\n"
                "\t\tchannel->buf = NULL;\n"
                "\t}\n"
                "\tkfree(channel->name);\n"
                "\tkfree(channel);",
            ),
            (
                "\tunsigned int tlen = hlen + dlen;\n"
                "\tunsigned long flags;\n"
                "\tint ret = 0;\n"
                "\n"
                "\t/* Reject packets that are too big */\n"
                "\tif (tlen >= glink->tx_pipe->length)\n"
                "\t\treturn -EINVAL;",
                "\tsize_t tlen;\n"
                "\tunsigned long flags;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (dlen > SIZE_MAX - hlen)\n"
                "\t\treturn -EINVAL;\n"
                "\ttlen = hlen + dlen;\n"
                "\n"
                "\t/* Reject packets that are too big */\n"
                "\tif (tlen >= glink->tx_pipe->length)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tint name_len = strlen(channel->name) + 1;\n"
                "\tint req_len = ALIGN(sizeof(req.msg) + name_len, 8);\n"
                "\tint ret;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tkref_get(&channel->refcount);\n"
                "\n"
                "\tspin_lock_irqsave(&glink->idr_lock, flags);\n"
                "\tret = idr_alloc_cyclic(&glink->lcids, channel,\n"
                "\t\t\t       RPM_GLINK_CID_MIN, RPM_GLINK_CID_MAX,\n"
                "\t\t\t       GFP_ATOMIC);\n"
                "\tspin_unlock_irqrestore(&glink->idr_lock, flags);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;",
                "\tint name_len;\n"
                "\tint req_len;\n"
                "\tint ret;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tmemset(&req, 0, sizeof(req));\n"
                "\tname_len = min_t(size_t, strlen(channel->name) + 1,\n"
                "\t\t\t GLINK_NAME_SIZE);\n"
                "\treq_len = ALIGN(sizeof(req.msg) + name_len, 8);\n"
                "\n"
                "\tkref_get(&channel->refcount);\n"
                "\n"
                "\tspin_lock_irqsave(&glink->idr_lock, flags);\n"
                "\tret = idr_alloc_cyclic(&glink->lcids, channel,\n"
                "\t\t\t       RPM_GLINK_CID_MIN, RPM_GLINK_CID_MAX,\n"
                "\t\t\t       GFP_ATOMIC);\n"
                "\tspin_unlock_irqrestore(&glink->idr_lock, flags);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;",
            ),
            (
                "\tstruct glink_core_rx_intent *intent, *tmp;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&channel->intent_lock, flags);\n"
                "\tlist_for_each_entry_safe(intent, tmp, &channel->done_intents, node) {\n"
                "\t\tlist_del(&intent->node);\n"
                "\t\tspin_unlock_irqrestore(&channel->intent_lock, flags);\n"
                "\n"
                "\t\t__qcom_glink_rx_done(glink, channel, intent, true);\n"
                "\n"
                "\t\tspin_lock_irqsave(&channel->intent_lock, flags);\n"
                "\t}",
                "\tstruct glink_core_rx_intent *intent, *tmp;\n"
                "\tunsigned long flags;\n"
                "\tint ret;\n"
                "\n"
                "\tspin_lock_irqsave(&channel->intent_lock, flags);\n"
                "\tlist_for_each_entry_safe(intent, tmp, &channel->done_intents, node) {\n"
                "\t\tlist_del(&intent->node);\n"
                "\t\tspin_unlock_irqrestore(&channel->intent_lock, flags);\n"
                "\n"
                "\t\tret = __qcom_glink_rx_done(glink, channel, intent, true);\n"
                "\t\tif (ret && !intent->reuse) {\n"
                "\t\t\tkfree(intent->data);\n"
                "\t\t\tkfree(intent);\n"
                "\t\t}\n"
                "\n"
                "\t\tspin_lock_irqsave(&channel->intent_lock, flags);\n"
                "\t}",
            ),
            (
                "\tintent = kzalloc(sizeof(*intent), GFP_KERNEL);\n"
                "\tif (!intent)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tintent->data = kzalloc(size, GFP_KERNEL);",
                "\tif (!size || size > KMALLOC_MAX_SIZE)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tintent = kzalloc(sizeof(*intent), GFP_KERNEL);\n"
                "\tif (!intent)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tintent->data = kzalloc(size, GFP_KERNEL);",
            ),
            (
                "\tdcmd = kzalloc(sizeof(*dcmd) + extra, GFP_ATOMIC);",
                "\tdcmd = kzalloc(sizeof(*dcmd) + extra + 1, GFP_ATOMIC);",
            ),
            (
                "\tif (avail < sizeof(hdr) + chunk_size) {\n"
                "\t\tdev_dbg(glink->dev, \"Payload not yet in fifo\\n\");\n"
                "\t\treturn -EAGAIN;\n"
                "\t}",
                "\tif ((size_t)chunk_size > SIZE_MAX - sizeof(hdr) ||\n"
                "\t    avail < sizeof(hdr) + (size_t)chunk_size) {\n"
                "\t\tdev_dbg(glink->dev, \"Payload not yet in fifo\\n\");\n"
                "\t\treturn -EAGAIN;\n"
                "\t}",
            ),
            (
                "\t\t\tintent->data = kmalloc(chunk_size + left_size,\n"
                "\t\t\t\t\t       GFP_ATOMIC);\n"
                "\t\t\tif (!intent->data) {\n"
                "\t\t\t\tkfree(intent);\n"
                "\t\t\t\tqcom_glink_channel_ref_put(channel);\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tintent->id = 0xbabababa;\n"
                "\t\t\tintent->size = chunk_size + left_size;",
                "\t\t\tif (chunk_size > KMALLOC_MAX_SIZE ||\n"
                "\t\t\t    left_size > KMALLOC_MAX_SIZE - chunk_size) {\n"
                "\t\t\t\tkfree(intent);\n"
                "\t\t\t\tqcom_glink_channel_ref_put(channel);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tintent->data = kmalloc((size_t)chunk_size + left_size,\n"
                "\t\t\t\t\t       GFP_ATOMIC);\n"
                "\t\t\tif (!intent->data) {\n"
                "\t\t\t\tkfree(intent);\n"
                "\t\t\t\tqcom_glink_channel_ref_put(channel);\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tintent->id = 0xbabababa;\n"
                "\t\t\tintent->size = (size_t)chunk_size + left_size;",
            ),
            (
                "\tif (intent->size - intent->offset < chunk_size) {",
                "\tif (intent->offset > intent->size ||\n"
                "\t    intent->size - intent->offset < chunk_size) {",
            ),
            (
                "\t\tintent->id = le32_to_cpu(msg->intents[i].iid);\n"
                "\t\tintent->size = le32_to_cpu(msg->intents[i].size);\n"
                "\n"
                "\t\tCH_INFO(channel, \"riid:%d size:%zd\\n\",\n"
                "\t\t\tintent->id, intent->size);\n"
                "\n"
                "\t\tspin_lock_irqsave(&channel->intent_lock, flags);\n"
                "\t\tret = idr_alloc(&channel->riids, intent,\n"
                "\t\t\t\tintent->id, intent->id + 1, GFP_ATOMIC);\n"
                "\t\tspin_unlock_irqrestore(&channel->intent_lock, flags);\n"
                "\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tdev_err(glink->dev, \"failed to store remote intent\\n\");",
                "\t\tintent->id = le32_to_cpu(msg->intents[i].iid);\n"
                "\t\tintent->size = le32_to_cpu(msg->intents[i].size);\n"
                "\n"
                "\t\tif (intent->id > (u32)INT_MAX) {\n"
                "\t\t\tkfree(intent);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tCH_INFO(channel, \"riid:%d size:%zd\\n\",\n"
                "\t\t\tintent->id, intent->size);\n"
                "\n"
                "\t\tspin_lock_irqsave(&channel->intent_lock, flags);\n"
                "\t\tret = idr_alloc(&channel->riids, intent,\n"
                "\t\t\t\tintent->id, intent->id + 1, GFP_ATOMIC);\n"
                "\t\tspin_unlock_irqrestore(&channel->intent_lock, flags);\n"
                "\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tdev_err(glink->dev, \"failed to store remote intent\\n\");\n"
                "\t\t\tkfree(intent);\n"
                "\t\t}",
            ),
            (
                "\tprop = of_find_property(np, \"qcom,intents\", NULL);\n"
                "\tif (prop) {\n"
                "\t\tval = prop->value;\n"
                "\t\tnum_groups = prop->length / sizeof(u32) / 2;\n"
                "\t}\n"
                "\n"
                "\t/* Channel is now open, advertise base set of intents */\n"
                "\twhile (num_groups--) {\n"
                "\t\tsize = be32_to_cpup(val++);\n"
                "\t\tnum_intents = be32_to_cpup(val++);\n"
                "\t\twhile (num_intents--) {",
                "\tprop = of_find_property(np, \"qcom,intents\", NULL);\n"
                "\tif (prop && prop->value && prop->length >= 2 * sizeof(u32)) {\n"
                "\t\tval = prop->value;\n"
                "\t\tnum_groups = prop->length / (2 * sizeof(u32));\n"
                "\t}\n"
                "\n"
                "\t/* Channel is now open, advertise base set of intents */\n"
                "\twhile (num_groups-- > 0) {\n"
                "\t\tsize = be32_to_cpup(val++);\n"
                "\t\tnum_intents = be32_to_cpup(val++);\n"
                "\t\tif (size <= 0 || num_intents <= 0)\n"
                "\t\t\tcontinue;\n"
                "\t\twhile (num_intents-- > 0) {",
            ),
            (
                "\tint chunk_size = len;\n"
                "\tint left_size = 0;\n"
                "\n"
                "\tif (!glink->intentless) {",
                "\tint chunk_size = len;\n"
                "\tint left_size = 0;\n"
                "\n"
                "\tif (len < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!glink->intentless) {",
            ),
            (
                "static void qcom_glink_rpdev_release(struct device *dev)\n"
                "{\n"
                "\tstruct rpmsg_device *rpdev = to_rpmsg_device(dev);\n"
                "\n"
                "\tkfree(rpdev->driver_override);\n"
                "\tkfree(rpdev);\n"
                "}",
                "static void qcom_glink_rpdev_release(struct device *dev)\n"
                "{\n"
                "\tstruct rpmsg_device *rpdev = to_rpmsg_device(dev);\n"
                "\n"
                "\tof_node_put(rpdev->dev.of_node);\n"
                "\tkfree(rpdev->driver_override);\n"
                "\tkfree(rpdev);\n"
                "}",
            ),
            (
                "\tspin_lock_irqsave(&glink->idr_lock, flags);\n"
                "\tidr_for_each_entry(&glink->lcids, channel, lcid) {\n"
                "\t\tif (!strcmp(channel->name, name))\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&glink->idr_lock, flags);\n"
                "\n"
                "\tif (!channel) {",
                "\tspin_lock_irqsave(&glink->idr_lock, flags);\n"
                "\tidr_for_each_entry(&glink->lcids, channel, lcid) {\n"
                "\t\tif (!strcmp(channel->name, name)) {\n"
                "\t\t\tkref_get(&channel->refcount);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&glink->idr_lock, flags);\n"
                "\n"
                "\tif (!channel) {",
            ),
            (
                "\tCH_INFO(channel, \"\\n\");\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "rcid_remove:\n"
                "\tCH_INFO(channel, \"rcid_remove\\n\");\n"
                "\tspin_lock_irqsave(&glink->idr_lock, flags);\n"
                "\tidr_remove(&glink->rcids, channel->rcid);\n"
                "\tchannel->rcid = 0;\n"
                "\tspin_unlock_irqrestore(&glink->idr_lock, flags);\n"
                "free_channel:\n"
                "\tCH_INFO(channel, \"free_channel\\n\");\n"
                "\t/* Release the reference, iff we took it */\n"
                "\tif (create_device)\n"
                "\t\tkref_put(&channel->refcount, qcom_glink_channel_release);\n"
                "\n"
                "\treturn ret;",
                "\tCH_INFO(channel, \"\\n\");\n"
                "\tif (!create_device)\n"
                "\t\tkref_put(&channel->refcount, qcom_glink_channel_release);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "rcid_remove:\n"
                "\tCH_INFO(channel, \"rcid_remove\\n\");\n"
                "\tspin_lock_irqsave(&glink->idr_lock, flags);\n"
                "\tidr_remove(&glink->rcids, channel->rcid);\n"
                "\tchannel->rcid = 0;\n"
                "\tspin_unlock_irqrestore(&glink->idr_lock, flags);\n"
                "free_channel:\n"
                "\tCH_INFO(channel, \"free_channel\\n\");\n"
                "\t/* Release the reference we took */\n"
                "\tkref_put(&channel->refcount, qcom_glink_channel_release);\n"
                "\n"
                "\treturn ret;",
            ),
            (
                "\treturn snprintf(buf, RPMSG_NAME_SIZE, \"%s\\n\", channel->glink->name);",
                "\treturn scnprintf(buf, RPMSG_NAME_SIZE, \"%s\\n\", channel->glink->name);",
            ),
            (
                "\tif (irq_set_affinity_hint(glink->irq, &glink->cpu_mask))",
                "\tif (cpumask_empty(&glink->cpu_mask))\n"
                "\t\treturn;\n"
                "\tif (irq_set_affinity_hint(glink->irq, &glink->cpu_mask))",
            ),
            (
                "\tsnprintf(glink->irqname, 32, \"glink-native-%s\", glink->name);\n"
                "\n"
                "\tirq = of_irq_get(dev->of_node, 0);\n"
                "\tret = devm_request_irq(dev, irq,",
                "\tscnprintf(glink->irqname, sizeof(glink->irqname),\n"
                "\t\t  \"glink-native-%s\", glink->name);\n"
                "\n"
                "\tirq = of_irq_get(dev->of_node, 0);\n"
                "\tif (irq < 0) {\n"
                "\t\tdev_err(dev, \"failed to get IRQ: %d\\n\", irq);\n"
                "\t\tret = irq;\n"
                "\t\tgoto unregister;\n"
                "\t}\n"
                "\tret = devm_request_irq(dev, irq,",
            ),
            (
                "unregister:\n"
                "\tsubsys_unregister_early_notifier(glink->name, XPORT_LAYER_NOTIF);\n"
                "\treturn ERR_PTR(ret);",
                "unregister:\n"
                "\tsubsys_unregister_early_notifier(glink->name, XPORT_LAYER_NOTIF);\n"
                "\tif (glink->irq > 0) {\n"
                "\t\tirq_set_affinity_hint(glink->irq, NULL);\n"
                "\t\tdevm_free_irq(dev, glink->irq, glink);\n"
                "\t}\n"
                "\tqcom_glink_cancel_rx_work(glink);\n"
                "\tkthread_flush_worker(&glink->kworker);\n"
                "\tkthread_stop(glink->task);\n"
                "\tmbox_free_channel(glink->mbox_chan);\n"
                "\treturn ERR_PTR(ret);",
            ),
            (
                "\tsubsys_unregister_early_notifier(glink->name, XPORT_LAYER_NOTIF);\n"
                "\tqcom_glink_notif_reset(glink);\n"
                "\tdisable_irq(glink->irq);\n"
                "\tqcom_glink_cancel_rx_work(glink);",
                "\tsubsys_unregister_early_notifier(glink->name, XPORT_LAYER_NOTIF);\n"
                "\tqcom_glink_notif_reset(glink);\n"
                "\tif (glink->irq > 0) {\n"
                "\t\tirq_set_affinity_hint(glink->irq, NULL);\n"
                "\t\tdevm_free_irq(glink->dev, glink->irq, glink);\n"
                "\t}\n"
                "\tqcom_glink_cancel_rx_work(glink);",
            ),
            (
                "\t/* Release any defunct local channels, waiting for close-req */\n"
                "\tidr_for_each_entry(&glink->rcids, channel, cid) {\n"
                "\t\tkref_put(&channel->refcount, qcom_glink_channel_release);\n"
                "\t\tidr_remove(&glink->rcids, cid);\n"
                "\t}\n"
                "\n"
                "\t/* Release any defunct local channels, waiting for close-req */\n"
                "\tidr_for_each_entry(&glink->rcids, channel, cid)\n"
                "\t\tkref_put(&channel->refcount, qcom_glink_channel_release);",
                "\t/* Release any defunct remote channels, waiting for close-req */\n"
                "\tidr_for_each_entry(&glink->rcids, channel, cid) {\n"
                "\t\tkref_put(&channel->refcount, qcom_glink_channel_release);\n"
                "\t\tidr_remove(&glink->rcids, cid);\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/rpmsg/qcom_glink_smem.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/rpmsg/qcom_glink_smem.c",
        "/* COS17_R12_W6_GLINK_SMEM_FIX */",
        "qcom_glink_smem.c READ_ONCE and shared FIFO bounds/wrap/div0 fixes",
        [
            (
                "\thead = le32_to_cpu(*pipe->head);\n"
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\n"
                "\tif (head < tail)\n"
                "\t\tlen = pipe->native.length - tail + head;\n"
                "\telse\n"
                "\t\tlen = head - tail;\n"
                "\n"
                "\tif (WARN_ON_ONCE(len > pipe->native.length))\n"
                "\t\tlen = 0;\n"
                "\n"
                "\treturn len;",
                "\t/* COS17_R12_W6_GLINK_SMEM_FIX */\n"
                "\tif (!pipe->fifo || !pipe->native.length)\n"
                "\t\treturn 0;\n"
                "\n"
                "\thead = le32_to_cpu(READ_ONCE(*pipe->head));\n"
                "\ttail = le32_to_cpu(READ_ONCE(*pipe->tail));\n"
                "\tif (WARN_ON_ONCE(head >= pipe->native.length ||\n"
                "\t\t\t tail >= pipe->native.length))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (head < tail)\n"
                "\t\tlen = pipe->native.length - tail + head;\n"
                "\telse\n"
                "\t\tlen = head - tail;\n"
                "\n"
                "\tif (WARN_ON_ONCE(len > pipe->native.length))\n"
                "\t\tlen = 0;\n"
                "\n"
                "\treturn len;",
            ),
            (
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\n"
                "\tif (WARN_ON_ONCE(tail > pipe->native.length))\n"
                "\t\treturn;\n"
                "\n"
                "\ttail += offset;\n"
                "\tif (tail >= pipe->native.length)\n"
                "\t\ttail -= pipe->native.length;\n"
                "\n"
                "\tlen = min_t(size_t, count, pipe->native.length - tail);\n"
                "\tif (len)\n"
                "\t\tmemcpy_fromio(data, pipe->fifo + tail, len);\n"
                "\n"
                "\tif (len != count)\n"
                "\t\tmemcpy_fromio(data + len, pipe->fifo, (count - len));",
                "\tif (!pipe->fifo || !pipe->native.length ||\n"
                "\t    count > pipe->native.length)\n"
                "\t\treturn;\n"
                "\n"
                "\ttail = le32_to_cpu(READ_ONCE(*pipe->tail));\n"
                "\n"
                "\tif (WARN_ON_ONCE(tail >= pipe->native.length))\n"
                "\t\treturn;\n"
                "\n"
                "\ttail = (u32)(((u64)tail + offset) % pipe->native.length);\n"
                "\n"
                "\tlen = min_t(size_t, count, pipe->native.length - tail);\n"
                "\tif (len)\n"
                "\t\tmemcpy_fromio(data, pipe->fifo + tail, len);\n"
                "\n"
                "\tif (len != count)\n"
                "\t\tmemcpy_fromio(data + len, pipe->fifo, (count - len));",
            ),
            (
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\n"
                "\ttail += count;\n"
                "\tif (tail >= pipe->native.length)\n"
                "\t\ttail %= pipe->native.length;\n"
                "\n"
                "\t*pipe->tail = cpu_to_le32(tail);",
                "\tif (!pipe->fifo || !pipe->native.length)\n"
                "\t\treturn;\n"
                "\n"
                "\ttail = le32_to_cpu(READ_ONCE(*pipe->tail));\n"
                "\tif (WARN_ON_ONCE(tail >= pipe->native.length))\n"
                "\t\treturn;\n"
                "\n"
                "\ttail = (u32)(((u64)tail + count) % pipe->native.length);\n"
                "\n"
                "\tWRITE_ONCE(*pipe->tail, cpu_to_le32(tail));",
            ),
            (
                "\thead = le32_to_cpu(*pipe->head);\n"
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\n"
                "\tif (tail <= head)\n"
                "\t\tavail = pipe->native.length - head + tail;\n"
                "\telse\n"
                "\t\tavail = tail - head;\n"
                "\n"
                "\tif (avail < (FIFO_FULL_RESERVE + TX_BLOCKED_CMD_RESERVE))\n"
                "\t\tavail = 0;\n"
                "\telse\n"
                "\t\tavail -= FIFO_FULL_RESERVE + TX_BLOCKED_CMD_RESERVE;\n"
                "\n"
                "\tif (WARN_ON_ONCE(avail > pipe->native.length))\n"
                "\t\tavail = 0;\n"
                "\n"
                "\treturn avail;",
                "\tif (!pipe->fifo || !pipe->native.length)\n"
                "\t\treturn 0;\n"
                "\n"
                "\thead = le32_to_cpu(READ_ONCE(*pipe->head));\n"
                "\ttail = le32_to_cpu(READ_ONCE(*pipe->tail));\n"
                "\tif (WARN_ON_ONCE(head >= pipe->native.length ||\n"
                "\t\t\t tail >= pipe->native.length))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (tail <= head)\n"
                "\t\tavail = pipe->native.length - head + tail;\n"
                "\telse\n"
                "\t\tavail = tail - head;\n"
                "\n"
                "\tif (avail < (FIFO_FULL_RESERVE + TX_BLOCKED_CMD_RESERVE))\n"
                "\t\tavail = 0;\n"
                "\telse\n"
                "\t\tavail -= FIFO_FULL_RESERVE + TX_BLOCKED_CMD_RESERVE;\n"
                "\n"
                "\tif (WARN_ON_ONCE(avail > pipe->native.length))\n"
                "\t\tavail = 0;\n"
                "\n"
                "\treturn avail;",
            ),
            (
                "\tsize_t len;\n"
                "\n"
                "\tif (WARN_ON_ONCE(head > pipe->native.length))\n"
                "\t\treturn head;\n"
                "\n"
                "\tlen = min_t(size_t, count, pipe->native.length - head);\n"
                "\tif (len)\n"
                "\t\tmemcpy(pipe->fifo + head, data, len);\n"
                "\n"
                "\tif (len != count)\n"
                "\t\tmemcpy(pipe->fifo, data + len, count - len);\n"
                "\n"
                "\thead += count;\n"
                "\tif (head >= pipe->native.length)\n"
                "\t\thead -= pipe->native.length;\n"
                "\n"
                "\treturn head;",
                "\tsize_t len;\n"
                "\n"
                "\tif (!pipe->fifo || !pipe->native.length || !data ||\n"
                "\t    WARN_ON_ONCE(head >= pipe->native.length) ||\n"
                "\t    count > pipe->native.length)\n"
                "\t\treturn head;\n"
                "\n"
                "\tlen = min_t(size_t, count, pipe->native.length - head);\n"
                "\tif (len)\n"
                "\t\tmemcpy(pipe->fifo + head, data, len);\n"
                "\n"
                "\tif (len != count)\n"
                "\t\tmemcpy(pipe->fifo, data + len, count - len);\n"
                "\n"
                "\thead = (unsigned int)(((u64)head + count) %\n"
                "\t\t\t      pipe->native.length);\n"
                "\n"
                "\treturn head;",
            ),
            (
                "\thead = le32_to_cpu(*pipe->head);\n"
                "\n"
                "\thead = glink_smem_tx_write_one(pipe, head, hdr, hlen);\n"
                "\thead = glink_smem_tx_write_one(pipe, head, data, dlen);\n"
                "\n"
                "\t/* Ensure head is always aligned to 8 bytes */\n"
                "\thead = ALIGN(head, 8);\n"
                "\tif (head >= pipe->native.length)\n"
                "\t\thead -= pipe->native.length;\n"
                "\n"
                "\t/* Ensure ordering of fifo and head update */\n"
                "\twmb();\n"
                "\n"
                "\t*pipe->head = cpu_to_le32(head);",
                "\tif (!pipe->fifo || !pipe->native.length)\n"
                "\t\treturn;\n"
                "\n"
                "\thead = le32_to_cpu(READ_ONCE(*pipe->head));\n"
                "\tif (WARN_ON_ONCE(head >= pipe->native.length))\n"
                "\t\treturn;\n"
                "\n"
                "\thead = glink_smem_tx_write_one(pipe, head, hdr, hlen);\n"
                "\thead = glink_smem_tx_write_one(pipe, head, data, dlen);\n"
                "\n"
                "\t/* Ensure head is always aligned to 8 bytes */\n"
                "\thead = ALIGN(head, 8);\n"
                "\tif (head >= pipe->native.length)\n"
                "\t\thead %= pipe->native.length;\n"
                "\n"
                "\t/* Ensure ordering of fifo and head update */\n"
                "\twmb();\n"
                "\n"
                "\tWRITE_ONCE(*pipe->head, cpu_to_le32(head));",
            ),
            (
                "\tdev_set_name(dev, \"%s:%pOFn\", dev_name(parent->parent), node);",
                "\tdev_set_name(dev, \"%s:%pOFn\",\n"
                "\t\t     (parent && parent->parent) ? dev_name(parent->parent) : \"glink\",\n"
                "\t\t     node);",
            ),
            (
                "\tif (IS_ERR(tx_pipe->fifo)) {\n"
                "\t\tdev_err(dev, \"failed to acquire TX fifo\\n\");\n"
                "\t\tret = PTR_ERR(tx_pipe->fifo);\n"
                "\t\tgoto err_put_dev;\n"
                "\t}",
                "\tif (IS_ERR(tx_pipe->fifo)) {\n"
                "\t\tdev_err(dev, \"failed to acquire TX fifo\\n\");\n"
                "\t\tret = PTR_ERR(tx_pipe->fifo);\n"
                "\t\tgoto err_put_dev;\n"
                "\t}\n"
                "\tif (tx_pipe->native.length <\n"
                "\t    (FIFO_FULL_RESERVE + TX_BLOCKED_CMD_RESERVE) ||\n"
                "\t    (tx_pipe->native.length & 7)) {\n"
                "\t\tdev_err(dev, \"invalid TX fifo length %zu\\n\",\n"
                "\t\t\ttx_pipe->native.length);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_put_dev;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/rpmsg/qcom_glink_spss.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/rpmsg/qcom_glink_spss.c",
        "/* COS17_R12_W6_GLINK_SPSS_FIX */",
        "qcom_glink_spss.c READ_ONCE, FIFO bounds, resource size, and device cleanup fixes",
        [
            (
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\ttail += offset;\n"
                "\tif (tail >= pipe->native.length)\n"
                "\t\ttail -= pipe->native.length;\n"
                "\n"
                "\tlen = min_t(size_t, count, pipe->native.length - tail);\n"
                "\tif (len)\n"
                "\t\tmemcpy_fromio(data, pipe->fifo + tail, len);\n"
                "\n"
                "\tif (len != count)\n"
                "\t\tmemcpy_fromio(data + len, pipe->fifo, count - len);",
                "\t/* COS17_R12_W6_GLINK_SPSS_FIX */\n"
                "\tif (!pipe->fifo || !pipe->native.length ||\n"
                "\t    count > pipe->native.length)\n"
                "\t\treturn;\n"
                "\n"
                "\ttail = le32_to_cpu(READ_ONCE(*pipe->tail));\n"
                "\tif (WARN_ON_ONCE(tail >= pipe->native.length))\n"
                "\t\treturn;\n"
                "\n"
                "\ttail = (u32)(((u64)tail + offset) % pipe->native.length);\n"
                "\n"
                "\tlen = min_t(size_t, count, pipe->native.length - tail);\n"
                "\tif (len)\n"
                "\t\tmemcpy_fromio(data, pipe->fifo + tail, len);\n"
                "\n"
                "\tif (len != count)\n"
                "\t\tmemcpy_fromio(data + len, pipe->fifo, count - len);",
            ),
            (
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\n"
                "\ttail += count;\n"
                "\tif (tail >= pipe->native.length)\n"
                "\t\ttail -= pipe->native.length;\n"
                "\n"
                "\t*pipe->tail = cpu_to_le32(tail);",
                "\tif (!pipe->fifo || !pipe->native.length)\n"
                "\t\treturn;\n"
                "\n"
                "\ttail = le32_to_cpu(READ_ONCE(*pipe->tail));\n"
                "\tif (WARN_ON_ONCE(tail >= pipe->native.length))\n"
                "\t\treturn;\n"
                "\n"
                "\ttail = (u32)(((u64)tail + count) % pipe->native.length);\n"
                "\n"
                "\tWRITE_ONCE(*pipe->tail, cpu_to_le32(tail));",
            ),
            (
                "\thead = le32_to_cpu(*pipe->head);\n"
                "\ttail = le32_to_cpu(*pipe->tail);\n"
                "\n"
                "\tif (tail <= head)\n"
                "\t\tavail = pipe->native.length - head + tail;\n"
                "\telse\n"
                "\t\tavail = tail - head;",
                "\tif (!pipe->fifo || !pipe->native.length)\n"
                "\t\treturn 0;\n"
                "\n"
                "\thead = le32_to_cpu(READ_ONCE(*pipe->head));\n"
                "\ttail = le32_to_cpu(READ_ONCE(*pipe->tail));\n"
                "\tif (WARN_ON_ONCE(head >= pipe->native.length ||\n"
                "\t\t\t tail >= pipe->native.length))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (tail <= head)\n"
                "\t\tavail = pipe->native.length - head + tail;\n"
                "\telse\n"
                "\t\tavail = tail - head;",
            ),
            (
                "\tsize_t len;\n"
                "\n"
                "\tlen = min_t(size_t, count, pipe->native.length - head);\n"
                "\tif (len)\n"
                "\t\tmemcpy(pipe->fifo + head, data, len);\n"
                "\n"
                "\tif (len != count)\n"
                "\t\tmemcpy(pipe->fifo, data + len, count - len);\n"
                "\n"
                "\thead += count;\n"
                "\tif (head >= pipe->native.length)\n"
                "\t\thead -= pipe->native.length;\n"
                "\n"
                "\treturn head;",
                "\tsize_t len;\n"
                "\n"
                "\tif (!pipe->fifo || !pipe->native.length || !data ||\n"
                "\t    head >= pipe->native.length || count > pipe->native.length)\n"
                "\t\treturn head;\n"
                "\n"
                "\tlen = min_t(size_t, count, pipe->native.length - head);\n"
                "\tif (len)\n"
                "\t\tmemcpy(pipe->fifo + head, data, len);\n"
                "\n"
                "\tif (len != count)\n"
                "\t\tmemcpy(pipe->fifo, data + len, count - len);\n"
                "\n"
                "\thead = (unsigned int)(((u64)head + count) %\n"
                "\t\t\t      pipe->native.length);\n"
                "\n"
                "\treturn head;",
            ),
            (
                "\thead = le32_to_cpu(*pipe->head);\n"
                "\n"
                "\thead = glink_spss_tx_write_one(pipe, head, hdr, hlen);\n"
                "\thead = glink_spss_tx_write_one(pipe, head, data, dlen);\n"
                "\n"
                "\t/* Ensure head is always aligned to 8 bytes */\n"
                "\thead = ALIGN(head, 8);\n"
                "\tif (head >= pipe->native.length)\n"
                "\t\thead -= pipe->native.length;\n"
                "\n"
                "\t/* Ensure ordering of fifo and head update */\n"
                "\twmb();\n"
                "\n"
                "\t*pipe->head = cpu_to_le32(head);",
                "\tif (!pipe->fifo || !pipe->native.length)\n"
                "\t\treturn;\n"
                "\n"
                "\thead = le32_to_cpu(READ_ONCE(*pipe->head));\n"
                "\tif (WARN_ON_ONCE(head >= pipe->native.length))\n"
                "\t\treturn;\n"
                "\n"
                "\thead = glink_spss_tx_write_one(pipe, head, hdr, hlen);\n"
                "\thead = glink_spss_tx_write_one(pipe, head, data, dlen);\n"
                "\n"
                "\t/* Ensure head is always aligned to 8 bytes */\n"
                "\thead = ALIGN(head, 8);\n"
                "\tif (head >= pipe->native.length)\n"
                "\t\thead %= pipe->native.length;\n"
                "\n"
                "\t/* Ensure ordering of fifo and head update */\n"
                "\twmb();\n"
                "\n"
                "\tWRITE_ONCE(*pipe->head, cpu_to_le32(head));",
            ),
            (
                "\tif (of_address_to_resource(np, addr_idx, &addr_r))\n"
                "\t\treturn -ENOMEM;\n"
                "\tspss_addr = ioremap(addr_r.start, resource_size(&addr_r));",
                "\tif (of_address_to_resource(np, addr_idx, &addr_r) ||\n"
                "\t    resource_size(&addr_r) < sizeof(u64))\n"
                "\t\treturn -ENOMEM;\n"
                "\tspss_addr = ioremap(addr_r.start, resource_size(&addr_r));",
            ),
            (
                "\tif (of_address_to_resource(np, size_idx, &size_r)) {\n"
                "\t\tiounmap(spss_addr);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\tspss_size = ioremap(size_r.start, resource_size(&size_r));",
                "\tif (of_address_to_resource(np, size_idx, &size_r) ||\n"
                "\t    resource_size(&size_r) < sizeof(u32)) {\n"
                "\t\tiounmap(spss_addr);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\tspss_size = ioremap(size_r.start, resource_size(&size_r));",
            ),
            (
                "\tdev_set_name(dev, \"%s:%s\", node->parent->name, node->name);\n"
                "\tret = device_register(dev);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"failed to register glink edge %s\\n\", node->name);\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\t}",
                "\tdev_set_name(dev, \"%s:%s\",\n"
                "\t\t     node->parent ? node->parent->name : \"spss\",\n"
                "\t\t     node->name);\n"
                "\tret = device_register(dev);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"failed to register glink edge %s\\n\", node->name);\n"
                "\t\tput_device(dev);\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\t}",
            ),
            (
                "err_put_dev:\n"
                "\tput_device(dev);\n"
                "\n"
                "\treturn ERR_PTR(ret);",
                "err_put_dev:\n"
                "\tdevice_unregister(dev);\n"
                "\n"
                "\treturn ERR_PTR(ret);",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/rpmsg/rpmsg_char.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/rpmsg/rpmsg_char.c",
        "/* COS17_R12_W6_RPMSG_CHAR_FIX */",
        "rpmsg_char.c destroy/open/poll/read/write races, alloc bounds, device init/release fixes",
        [
            (
                "#include <linux/poll.h>\n",
                "#include <linux/poll.h> /* COS17_R12_W6_RPMSG_CHAR_FIX */\n"
                "#include <linux/rwsem.h>\n",
            ),
            (
                "\tstruct mutex ept_lock;\n"
                "\tstruct rpmsg_endpoint *ept;\n"
                "\n"
                "\tspinlock_t queue_lock;\n"
                "\tstruct sk_buff_head queue;\n"
                "\twait_queue_head_t readq;\n"
                "};",
                "\tstruct mutex ept_lock;\n"
                "\tstruct rw_semaphore ept_rwsem;\n"
                "\tstruct rpmsg_endpoint *ept;\n"
                "\tbool destroyed;\n"
                "\n"
                "\tspinlock_t queue_lock;\n"
                "\tstruct sk_buff_head queue;\n"
                "\twait_queue_head_t readq;\n"
                "};",
            ),
            (
                "\tmutex_lock(&eptdev->ept_lock);\n"
                "\tif (eptdev->ept) {\n"
                "\t\trpmsg_destroy_ept(eptdev->ept);\n"
                "\t\teptdev->ept = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&eptdev->ept_lock);\n"
                "\n"
                "\t/* wake up any blocked readers */\n"
                "\twake_up_interruptible(&eptdev->readq);\n"
                "\n"
                "\tcdev_device_del(&eptdev->cdev, &eptdev->dev);\n"
                "\tput_device(&eptdev->dev);\n"
                "\n"
                "\treturn 0;",
                "\tdown_write(&eptdev->ept_rwsem);\n"
                "\tif (READ_ONCE(eptdev->destroyed)) {\n"
                "\t\tup_write(&eptdev->ept_rwsem);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tWRITE_ONCE(eptdev->destroyed, true);\n"
                "\tif (eptdev->ept) {\n"
                "\t\trpmsg_destroy_ept(eptdev->ept);\n"
                "\t\tWRITE_ONCE(eptdev->ept, NULL);\n"
                "\t}\n"
                "\tup_write(&eptdev->ept_rwsem);\n"
                "\n"
                "\t/* wake up any blocked readers */\n"
                "\twake_up_interruptible(&eptdev->readq);\n"
                "\n"
                "\tcdev_device_del(&eptdev->cdev, &eptdev->dev);\n"
                "\tput_device(&eptdev->dev);\n"
                "\n"
                "\treturn 0;",
            ),
            (
                "\tskb = alloc_skb(len, GFP_ATOMIC);\n"
                "\tif (!skb)\n"
                "\t\treturn -ENOMEM;",
                "\tif (len < 0 || len > KMALLOC_MAX_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tskb = alloc_skb(len, GFP_ATOMIC);\n"
                "\tif (!skb)\n"
                "\t\treturn -ENOMEM;",
            ),
            (
                "\tget_device(dev);\n"
                "\n"
                "\tept = rpmsg_create_ept(rpdev, rpmsg_ept_cb, eptdev, eptdev->chinfo);\n"
                "\tif (!ept) {\n"
                "\t\tdev_err(dev, \"failed to open %s\\n\", eptdev->chinfo.name);\n"
                "\t\tput_device(dev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\teptdev->ept = ept;\n"
                "\tfilp->private_data = eptdev;\n"
                "\n"
                "\treturn 0;",
                "\tget_device(dev);\n"
                "\n"
                "\tif (down_write_killable(&eptdev->ept_rwsem)) {\n"
                "\t\tput_device(dev);\n"
                "\t\treturn -ERESTARTSYS;\n"
                "\t}\n"
                "\tif (READ_ONCE(eptdev->destroyed)) {\n"
                "\t\tup_write(&eptdev->ept_rwsem);\n"
                "\t\tput_device(dev);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\tif (eptdev->ept) {\n"
                "\t\tup_write(&eptdev->ept_rwsem);\n"
                "\t\tput_device(dev);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tept = rpmsg_create_ept(rpdev, rpmsg_ept_cb, eptdev, eptdev->chinfo);\n"
                "\tif (!ept) {\n"
                "\t\tup_write(&eptdev->ept_rwsem);\n"
                "\t\tdev_err(dev, \"failed to open %s\\n\", eptdev->chinfo.name);\n"
                "\t\tput_device(dev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tWRITE_ONCE(eptdev->ept, ept);\n"
                "\tup_write(&eptdev->ept_rwsem);\n"
                "\tfilp->private_data = eptdev;\n"
                "\n"
                "\treturn 0;",
            ),
            (
                "\t/* Close the endpoint, if it's not already destroyed by the parent */\n"
                "\tmutex_lock(&eptdev->ept_lock);\n"
                "\tif (eptdev->ept) {\n"
                "\t\trpmsg_destroy_ept(eptdev->ept);\n"
                "\t\teptdev->ept = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&eptdev->ept_lock);\n",
                "\t/* Close the endpoint, if it's not already destroyed by the parent */\n"
                "\tdown_write(&eptdev->ept_rwsem);\n"
                "\tif (eptdev->ept) {\n"
                "\t\trpmsg_destroy_ept(eptdev->ept);\n"
                "\t\tWRITE_ONCE(eptdev->ept, NULL);\n"
                "\t}\n"
                "\tup_write(&eptdev->ept_rwsem);\n",
            ),
            (
                "\tif (!eptdev->ept)\n"
                "\t\treturn -EPIPE;",
                "\tif (!READ_ONCE(eptdev->ept))\n"
                "\t\treturn -EPIPE;",
            ),
            (
                "\t\tif (wait_event_interruptible(eptdev->readq,\n"
                "\t\t\t\t\t     !skb_queue_empty(&eptdev->queue) ||\n"
                "\t\t\t\t\t     !eptdev->ept))\n"
                "\t\t\treturn -ERESTARTSYS;\n"
                "\n"
                "\t\t/* We lost the endpoint while waiting */\n"
                "\t\tif (!eptdev->ept)\n"
                "\t\t\treturn -EPIPE;",
                "\t\tif (wait_event_interruptible(eptdev->readq,\n"
                "\t\t\t\t\t     !skb_queue_empty(&eptdev->queue) ||\n"
                "\t\t\t\t\t     !READ_ONCE(eptdev->ept)))\n"
                "\t\t\treturn -ERESTARTSYS;\n"
                "\n"
                "\t\t/* We lost the endpoint while waiting */\n"
                "\t\tif (!READ_ONCE(eptdev->ept))\n"
                "\t\t\treturn -EPIPE;",
            ),
            (
                "\tkbuf = kzalloc(len, GFP_KERNEL);",
                "\tif (!len)\n"
                "\t\treturn 0;\n"
                "\tif (len > INT_MAX || len > KMALLOC_MAX_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tkbuf = kzalloc(len, GFP_KERNEL);",
            ),
            (
                "\tif (mutex_lock_interruptible(&eptdev->ept_lock)) {\n"
                "\t\tret = -ERESTARTSYS;\n"
                "\t\tgoto free_kbuf;\n"
                "\t}\n"
                "\n"
                "\tif (!eptdev->ept) {\n"
                "\t\tret = -EPIPE;\n"
                "\t\tgoto unlock_eptdev;\n"
                "\t}\n"
                "\n"
                "\tif (filp->f_flags & O_NONBLOCK)\n"
                "\t\tret = rpmsg_trysend(eptdev->ept, kbuf, len);\n"
                "\telse\n"
                "\t\tret = rpmsg_send(eptdev->ept, kbuf, len);\n"
                "\n"
                "unlock_eptdev:\n"
                "\tmutex_unlock(&eptdev->ept_lock);\n",
                "\tif (mutex_lock_interruptible(&eptdev->ept_lock)) {\n"
                "\t\tret = -ERESTARTSYS;\n"
                "\t\tgoto free_kbuf;\n"
                "\t}\n"
                "\tif (down_read_killable(&eptdev->ept_rwsem)) {\n"
                "\t\tmutex_unlock(&eptdev->ept_lock);\n"
                "\t\tret = -ERESTARTSYS;\n"
                "\t\tgoto free_kbuf;\n"
                "\t}\n"
                "\n"
                "\tif (!eptdev->ept) {\n"
                "\t\tret = -EPIPE;\n"
                "\t\tgoto unlock_eptdev;\n"
                "\t}\n"
                "\n"
                "\tif (filp->f_flags & O_NONBLOCK)\n"
                "\t\tret = rpmsg_trysend(eptdev->ept, kbuf, len);\n"
                "\telse\n"
                "\t\tret = rpmsg_send(eptdev->ept, kbuf, len);\n"
                "\n"
                "unlock_eptdev:\n"
                "\tup_read(&eptdev->ept_rwsem);\n"
                "\tmutex_unlock(&eptdev->ept_lock);\n",
            ),
            (
                "\tif (!eptdev->ept)\n"
                "\t\treturn EPOLLERR;\n"
                "\n"
                "\tpoll_wait(filp, &eptdev->readq, wait);\n"
                "\n"
                "\tif (!skb_queue_empty(&eptdev->queue))\n"
                "\t\tmask |= EPOLLIN | EPOLLRDNORM;\n"
                "\n"
                "\tmask |= rpmsg_poll(eptdev->ept, filp, wait);\n"
                "\n"
                "\treturn mask;",
                "\tif (READ_ONCE(eptdev->destroyed) || !READ_ONCE(eptdev->ept))\n"
                "\t\treturn EPOLLERR;\n"
                "\n"
                "\tdown_read(&eptdev->ept_rwsem);\n"
                "\tif (READ_ONCE(eptdev->destroyed) || !eptdev->ept) {\n"
                "\t\tup_read(&eptdev->ept_rwsem);\n"
                "\t\treturn EPOLLERR;\n"
                "\t}\n"
                "\n"
                "\tpoll_wait(filp, &eptdev->readq, wait);\n"
                "\n"
                "\tif (!skb_queue_empty(&eptdev->queue))\n"
                "\t\tmask |= EPOLLIN | EPOLLRDNORM;\n"
                "\n"
                "\tmask |= rpmsg_poll(eptdev->ept, filp, wait);\n"
                "\tup_read(&eptdev->ept_rwsem);\n"
                "\n"
                "\treturn mask;",
            ),
            (
                "\tmutex_init(&eptdev->ept_lock);\n",
                "\tmutex_init(&eptdev->ept_lock);\n"
                "\tinit_rwsem(&eptdev->ept_rwsem);\n",
            ),
            (
                "\treturn sprintf(buf, \"%s\\n\", eptdev->chinfo.name);",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", eptdev->chinfo.name);",
            ),
            (
                "\treturn sprintf(buf, \"%d\\n\", eptdev->chinfo.src);",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", eptdev->chinfo.src);",
            ),
            (
                "\treturn sprintf(buf, \"%d\\n\", eptdev->chinfo.dst);",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", eptdev->chinfo.dst);",
            ),
            (
                "\tida_simple_remove(&rpmsg_ept_ida, dev->id);\n"
                "\tida_simple_remove(&rpmsg_minor_ida, MINOR(eptdev->dev.devt));\n"
                "\tkfree(eptdev);",
                "\tif (dev->id >= 0)\n"
                "\t\tida_simple_remove(&rpmsg_ept_ida, dev->id);\n"
                "\tif (eptdev->dev.devt)\n"
                "\t\tida_simple_remove(&rpmsg_minor_ida, MINOR(eptdev->dev.devt));\n"
                "\tkfree(eptdev);",
            ),
            (
                "\tdevice_initialize(dev);\n"
                "\tdev->class = rpmsg_class;\n"
                "\tdev->parent = &ctrldev->dev;\n"
                "\tdev->groups = rpmsg_eptdev_groups;\n"
                "\tdev_set_drvdata(dev, eptdev);\n"
                "\n"
                "\tcdev_init(&eptdev->cdev, &rpmsg_eptdev_fops);\n"
                "\teptdev->cdev.owner = THIS_MODULE;\n"
                "\n"
                "\tret = ida_simple_get(&rpmsg_minor_ida, 0, RPMSG_DEV_MAX, GFP_KERNEL);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto free_eptdev;\n"
                "\tdev->devt = MKDEV(MAJOR(rpmsg_major), ret);\n"
                "\n"
                "\tret = ida_simple_get(&rpmsg_ept_ida, 0, 0, GFP_KERNEL);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto free_minor_ida;\n"
                "\tdev->id = ret;\n"
                "\tdev_set_name(dev, \"rpmsg%d\", ret);\n"
                "\n"
                "\tret = cdev_device_add(&eptdev->cdev, &eptdev->dev);\n"
                "\tif (ret)\n"
                "\t\tgoto free_ept_ida;\n"
                "\n"
                "\t/* We can now rely on the release function for cleanup */\n"
                "\tdev->release = rpmsg_eptdev_release_device;\n"
                "\n"
                "\treturn ret;\n"
                "\n"
                "free_ept_ida:\n"
                "\tida_simple_remove(&rpmsg_ept_ida, dev->id);\n"
                "free_minor_ida:\n"
                "\tida_simple_remove(&rpmsg_minor_ida, MINOR(dev->devt));\n"
                "free_eptdev:\n"
                "\tput_device(dev);\n"
                "\tkfree(eptdev);\n"
                "\n"
                "\treturn ret;",
                "\tdevice_initialize(dev);\n"
                "\tdev->id = -1;\n"
                "\tdev->devt = 0;\n"
                "\tdev->class = rpmsg_class;\n"
                "\tdev->parent = &ctrldev->dev;\n"
                "\tdev->groups = rpmsg_eptdev_groups;\n"
                "\tdev->release = rpmsg_eptdev_release_device;\n"
                "\tdev_set_drvdata(dev, eptdev);\n"
                "\n"
                "\tcdev_init(&eptdev->cdev, &rpmsg_eptdev_fops);\n"
                "\teptdev->cdev.owner = THIS_MODULE;\n"
                "\n"
                "\tret = ida_simple_get(&rpmsg_minor_ida, 0, RPMSG_DEV_MAX, GFP_KERNEL);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto put_eptdev;\n"
                "\tdev->devt = MKDEV(MAJOR(rpmsg_major), ret);\n"
                "\n"
                "\tret = ida_simple_get(&rpmsg_ept_ida, 0, 0, GFP_KERNEL);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto put_eptdev;\n"
                "\tdev->id = ret;\n"
                "\tdev_set_name(dev, \"rpmsg%d\", ret);\n"
                "\n"
                "\tret = cdev_device_add(&eptdev->cdev, &eptdev->dev);\n"
                "\tif (ret)\n"
                "\t\tgoto put_eptdev;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "put_eptdev:\n"
                "\tput_device(dev);\n"
                "\treturn ret;",
            ),
            (
                "\tida_simple_remove(&rpmsg_ctrl_ida, dev->id);\n"
                "\tida_simple_remove(&rpmsg_minor_ida, MINOR(dev->devt));\n"
                "\tkfree(ctrldev);",
                "\tif (dev->id >= 0)\n"
                "\t\tida_simple_remove(&rpmsg_ctrl_ida, dev->id);\n"
                "\tif (dev->devt)\n"
                "\t\tida_simple_remove(&rpmsg_minor_ida, MINOR(dev->devt));\n"
                "\tkfree(ctrldev);",
            ),
            (
                "\tdevice_initialize(dev);\n"
                "\tdev->parent = &rpdev->dev;\n"
                "\tdev->class = rpmsg_class;\n"
                "\n"
                "\tcdev_init(&ctrldev->cdev, &rpmsg_ctrldev_fops);\n"
                "\tctrldev->cdev.owner = THIS_MODULE;\n"
                "\n"
                "\tret = ida_simple_get(&rpmsg_minor_ida, 0, RPMSG_DEV_MAX, GFP_KERNEL);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto free_ctrldev;\n"
                "\tdev->devt = MKDEV(MAJOR(rpmsg_major), ret);\n"
                "\n"
                "\tret = ida_simple_get(&rpmsg_ctrl_ida, 0, 0, GFP_KERNEL);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto free_minor_ida;\n"
                "\tdev->id = ret;\n"
                "\tdev_set_name(&ctrldev->dev, \"rpmsg_ctrl%d\", ret);\n"
                "\n"
                "\tret = cdev_device_add(&ctrldev->cdev, &ctrldev->dev);\n"
                "\tif (ret)\n"
                "\t\tgoto free_ctrl_ida;\n"
                "\n"
                "\t/* We can now rely on the release function for cleanup */\n"
                "\tdev->release = rpmsg_ctrldev_release_device;\n"
                "\n"
                "\tdev_set_drvdata(&rpdev->dev, ctrldev);\n"
                "\n"
                "\treturn ret;\n"
                "\n"
                "free_ctrl_ida:\n"
                "\tida_simple_remove(&rpmsg_ctrl_ida, dev->id);\n"
                "free_minor_ida:\n"
                "\tida_simple_remove(&rpmsg_minor_ida, MINOR(dev->devt));\n"
                "free_ctrldev:\n"
                "\tput_device(dev);\n"
                "\tkfree(ctrldev);\n"
                "\n"
                "\treturn ret;",
                "\tdevice_initialize(dev);\n"
                "\tdev->id = -1;\n"
                "\tdev->devt = 0;\n"
                "\tdev->parent = &rpdev->dev;\n"
                "\tdev->class = rpmsg_class;\n"
                "\tdev->release = rpmsg_ctrldev_release_device;\n"
                "\n"
                "\tcdev_init(&ctrldev->cdev, &rpmsg_ctrldev_fops);\n"
                "\tctrldev->cdev.owner = THIS_MODULE;\n"
                "\n"
                "\tret = ida_simple_get(&rpmsg_minor_ida, 0, RPMSG_DEV_MAX, GFP_KERNEL);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto put_ctrldev;\n"
                "\tdev->devt = MKDEV(MAJOR(rpmsg_major), ret);\n"
                "\n"
                "\tret = ida_simple_get(&rpmsg_ctrl_ida, 0, 0, GFP_KERNEL);\n"
                "\tif (ret < 0)\n"
                "\t\tgoto put_ctrldev;\n"
                "\tdev->id = ret;\n"
                "\tdev_set_name(&ctrldev->dev, \"rpmsg_ctrl%d\", ret);\n"
                "\n"
                "\tret = cdev_device_add(&ctrldev->cdev, &ctrldev->dev);\n"
                "\tif (ret)\n"
                "\t\tgoto put_ctrldev;\n"
                "\n"
                "\tdev_set_drvdata(&rpdev->dev, ctrldev);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "put_ctrldev:\n"
                "\tput_device(dev);\n"
                "\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/rpmsg/rpmsg_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/rpmsg/rpmsg_core.c",
        "/* COS17_R12_W6_RPMSG_CORE_FIX */",
        "rpmsg_core.c ops NULL checks, driver_override locking, scnprintf, pm_domain detach",
        [
            (
                "\tif (WARN_ON(!rpdev))\n"
                "\t\treturn NULL;\n"
                "\n"
                "\treturn rpdev->ops->create_ept(rpdev, cb, priv, chinfo);",
                "\t/* COS17_R12_W6_RPMSG_CORE_FIX */\n"
                "\tif (WARN_ON(!rpdev || !rpdev->ops || !rpdev->ops->create_ept))\n"
                "\t\treturn NULL;\n"
                "\n"
                "\treturn rpdev->ops->create_ept(rpdev, cb, priv, chinfo);",
            ),
            (
                "\tif (ept && ept->ops)\n"
                "\t\tept->ops->destroy_ept(ept);",
                "\tif (ept && ept->ops && ept->ops->destroy_ept)\n"
                "\t\tept->ops->destroy_ept(ept);",
            ),
            (
                "\tif (WARN_ON(!ept))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->send)",
                "\tif (WARN_ON(!ept || !ept->ops))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->send)",
            ),
            (
                "\tif (WARN_ON(!ept))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->sendto)",
                "\tif (WARN_ON(!ept || !ept->ops))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->sendto)",
            ),
            (
                "\tif (WARN_ON(!ept))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->send_offchannel)",
                "\tif (WARN_ON(!ept || !ept->ops))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->send_offchannel)",
            ),
            (
                "\tif (WARN_ON(!ept))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->trysend)",
                "\tif (WARN_ON(!ept || !ept->ops))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->trysend)",
            ),
            (
                "\tif (WARN_ON(!ept))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->trysendto)",
                "\tif (WARN_ON(!ept || !ept->ops))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->trysendto)",
            ),
            (
                "\tif (WARN_ON(!ept))\n"
                "\t\treturn 0;\n"
                "\tif (!ept->ops->poll)",
                "\tif (WARN_ON(!ept || !ept->ops))\n"
                "\t\treturn 0;\n"
                "\tif (!ept->ops->poll)",
            ),
            (
                "\tif (WARN_ON(!ept))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->trysend_offchannel)",
                "\tif (WARN_ON(!ept || !ept->ops))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->trysend_offchannel)",
            ),
            (
                "\tif (WARN_ON(!ept))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->get_signals)",
                "\tif (WARN_ON(!ept || !ept->ops))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->get_signals)",
            ),
            (
                "\tif (WARN_ON(!ept))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->set_signals)",
                "\tif (WARN_ON(!ept || !ept->ops))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!ept->ops->set_signals)",
            ),
            (
                "\treturn sprintf(buf, format_string, rpdev->path);\t\t\\",
                "\treturn scnprintf(buf, PAGE_SIZE, format_string, rpdev->path);\t\\",
            ),
            (
                "\treturn sprintf(buf, \"%s\\n\", rpdev->member);\t\t\t\\",
                "\tssize_t len;\t\t\t\t\t\t\\\n"
                "\t\t\t\t\t\t\t\t\t\\\n"
                "\tdevice_lock(dev);\t\t\t\t\t\t\\\n"
                "\tlen = scnprintf(buf, PAGE_SIZE, \"%s\\n\",\t\t\t\\\n"
                "\t\t\trpdev->member ? rpdev->member : \"\");\t\t\\\n"
                "\tdevice_unlock(dev);\t\t\t\t\t\t\\\n"
                "\treturn len;\t\t\t\t\t\t\t\\",
            ),
            (
                "\treturn sprintf(buf, RPMSG_DEVICE_MODALIAS_FMT \"\\n\", rpdev->id.name);",
                "\treturn scnprintf(buf, PAGE_SIZE, RPMSG_DEVICE_MODALIAS_FMT \"\\n\",\n"
                "\t\t\t rpdev->id.name);",
            ),
            (
                "\t\tstrncpy(chinfo.name, rpdev->id.name, RPMSG_NAME_SIZE);",
                "\t\tstrscpy(chinfo.name, rpdev->id.name, RPMSG_NAME_SIZE);",
            ),
            (
                "\terr = dev_pm_domain_attach(dev, true);\n"
                "\tif (err)\n"
                "\t\tgoto out;",
                "\terr = dev_pm_domain_attach(dev, true);\n"
                "\tif (err)\n"
                "\t\treturn err;",
            ),
            (
                "out:\n"
                "\treturn err;",
                "out:\n"
                "\tdev_pm_domain_detach(dev, true);\n"
                "\treturn err;",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/remoteproc/remoteproc_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/remoteproc/remoteproc_core.c",
        "/* COS17_R12_W6_RPROC_CORE_FIX */",
        "remoteproc_core.c rsc bounds/fmtstr, da_to_va/carveout/coredump overflow, iommu/vring/add fixes",
        [
            (
                "#include <linux/slab.h>\n"
                "#include <linux/mutex.h>",
                "#include <linux/slab.h>\n"
                "#include <linux/overflow.h> /* COS17_R12_W6_RPROC_CORE_FIX */\n"
                "#include <linux/mutex.h>",
            ),
            (
                "\tiommu_detach_device(domain, dev);\n"
                "\tiommu_domain_free(domain);",
                "\tiommu_detach_device(domain, dev);\n"
                "\tiommu_domain_free(domain);\n"
                "\trproc->domain = NULL;",
            ),
            (
                "\tlist_for_each_entry(carveout, &rproc->carveouts, node) {\n"
                "\t\tint offset = da - carveout->da;\n"
                "\n"
                "\t\t/*  Verify that carveout is allocated */\n"
                "\t\tif (!carveout->va)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/* try next carveout if da is too small */\n"
                "\t\tif (offset < 0)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/* try next carveout if da is too large */\n"
                "\t\tif (offset + len > carveout->len)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tptr = carveout->va + offset;\n"
                "\n"
                "\t\tbreak;",
                "\tif (len < 0)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tlist_for_each_entry(carveout, &rproc->carveouts, node) {\n"
                "\t\tu64 offset;\n"
                "\n"
                "\t\t/*  Verify that carveout is allocated */\n"
                "\t\tif (!carveout->va || carveout->len < 0)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/* try next carveout if da is too small */\n"
                "\t\tif (da < carveout->da)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\toffset = da - carveout->da;\n"
                "\t\t/* try next carveout if da is too large */\n"
                "\t\tif (offset > (u64)carveout->len ||\n"
                "\t\t    (u64)len > (u64)carveout->len - offset)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tptr = carveout->va + offset;\n"
                "\n"
                "\t\tbreak;",
            ),
            (
                "\tint delta;\n"
                "\n"
                "\t/* Check requested resource length */\n"
                "\tif (len > mem->len) {\n"
                "\t\tdev_err(dev, \"Registered carveout doesn't fit len request\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (da != FW_RSC_ADDR_ANY && mem->da == FW_RSC_ADDR_ANY) {\n"
                "\t\t/* Address doesn't match registered carveout configuration */\n"
                "\t\treturn -EINVAL;\n"
                "\t} else if (da != FW_RSC_ADDR_ANY && mem->da != FW_RSC_ADDR_ANY) {\n"
                "\t\tdelta = da - mem->da;\n"
                "\n"
                "\t\t/* Check requested resource belongs to registered carveout */\n"
                "\t\tif (delta < 0) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\t\"Registered carveout doesn't fit da request\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (delta + len > mem->len) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\t\"Registered carveout doesn't fit len request\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}",
                "\tu32 delta;\n"
                "\n"
                "\t/* Check requested resource length */\n"
                "\tif (mem->len < 0 || len > (u32)mem->len) {\n"
                "\t\tdev_err(dev, \"Registered carveout doesn't fit len request\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (da != FW_RSC_ADDR_ANY && mem->da == FW_RSC_ADDR_ANY) {\n"
                "\t\t/* Address doesn't match registered carveout configuration */\n"
                "\t\treturn -EINVAL;\n"
                "\t} else if (da != FW_RSC_ADDR_ANY && mem->da != FW_RSC_ADDR_ANY) {\n"
                "\t\t/* Check requested resource belongs to registered carveout */\n"
                "\t\tif (da < mem->da) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\t\"Registered carveout doesn't fit da request\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tdelta = da - mem->da;\n"
                "\n"
                "\t\tif (delta > (u32)mem->len || len > (u32)mem->len - delta) {\n"
                "\t\t\tdev_err(dev,\n"
                "\t\t\t\t\"Registered carveout doesn't fit len request\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tidr_remove(&rproc->notifyids, rvring->notifyid);\n"
                "\n"
                "\t/* reset resource entry info */\n"
                "\trsc = (void *)rproc->table_ptr + rvring->rvdev->rsc_offset;\n"
                "\trsc->vring[idx].da = 0;\n"
                "\trsc->vring[idx].notifyid = -1;",
                "\tif (rvring->notifyid >= 0) {\n"
                "\t\tidr_remove(&rproc->notifyids, rvring->notifyid);\n"
                "\t\trvring->notifyid = -1;\n"
                "\t}\n"
                "\n"
                "\t/* reset resource entry info */\n"
                "\tif (rproc->table_ptr) {\n"
                "\t\trsc = (void *)rproc->table_ptr + rvring->rvdev->rsc_offset;\n"
                "\t\trsc->vring[idx].da = 0;\n"
                "\t\trsc->vring[idx].notifyid = -1;\n"
                "\t}",
            ),
            (
                "\t/* make sure resource isn't truncated */\n"
                "\tif (sizeof(*rsc) + rsc->num_of_vrings * sizeof(struct fw_rsc_vdev_vring)\n"
                "\t\t\t+ rsc->config_len > avail) {\n"
                "\t\tdev_err(dev, \"vdev rsc is truncated\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* make sure reserved bytes are zeroes */\n"
                "\tif (rsc->reserved[0] || rsc->reserved[1]) {\n"
                "\t\tdev_err(dev, \"vdev rsc has non zero reserved bytes\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdev_dbg(dev, \"vdev rsc: id %d, dfeatures 0x%x, cfg len %d, %d vrings\\n\",\n"
                "\t\trsc->id, rsc->dfeatures, rsc->config_len, rsc->num_of_vrings);\n"
                "\n"
                "\t/* we currently support only two vrings per rvdev */\n"
                "\tif (rsc->num_of_vrings > ARRAY_SIZE(rvdev->vring)) {\n"
                "\t\tdev_err(dev, \"too many vrings: %d\\n\", rsc->num_of_vrings);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\t/* make sure resource header fits */\n"
                "\tif (avail < (int)sizeof(*rsc)) {\n"
                "\t\tdev_err(dev, \"vdev rsc is truncated\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* we currently support only two vrings per rvdev */\n"
                "\tif (rsc->num_of_vrings > ARRAY_SIZE(rvdev->vring)) {\n"
                "\t\tdev_err(dev, \"too many vrings: %d\\n\", rsc->num_of_vrings);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* make sure full resource isn't truncated */\n"
                "\t{\n"
                "\t\tsize_t hdr_sz = sizeof(*rsc) +\n"
                "\t\t\t(size_t)rsc->num_of_vrings * sizeof(struct fw_rsc_vdev_vring);\n"
                "\t\tif (hdr_sz > (size_t)avail ||\n"
                "\t\t    (size_t)rsc->config_len > (size_t)avail - hdr_sz) {\n"
                "\t\t\tdev_err(dev, \"vdev rsc is truncated\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/* make sure reserved bytes are zeroes */\n"
                "\tif (rsc->reserved[0] || rsc->reserved[1]) {\n"
                "\t\tdev_err(dev, \"vdev rsc has non zero reserved bytes\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tdev_dbg(dev, \"vdev rsc: id %d, dfeatures 0x%x, cfg len %d, %d vrings\\n\",\n"
                "\t\trsc->id, rsc->dfeatures, rsc->config_len, rsc->num_of_vrings);",
            ),
            (
                "\tdev_dbg(dev, \"carveout rsc: name: %s, da 0x%x, pa 0x%x, len 0x%x, flags 0x%x\\n\",\n"
                "\t\trsc->name, rsc->da, rsc->pa, rsc->len, rsc->flags);\n"
                "\n"
                "\t/*\n"
                "\t * Check carveout rsc already part of a registered carveout,\n"
                "\t * Search by name, then check the da and length\n"
                "\t */\n"
                "\tcarveout = rproc_find_carveout_by_name(rproc, rsc->name);",
                "\tdev_dbg(dev, \"carveout rsc: name: %.*s, da 0x%x, pa 0x%x, len 0x%x, flags 0x%x\\n\",\n"
                "\t\t(int)sizeof(rsc->name), rsc->name, rsc->da, rsc->pa,\n"
                "\t\trsc->len, rsc->flags);\n"
                "\n"
                "\t/*\n"
                "\t * Check carveout rsc already part of a registered carveout,\n"
                "\t * Search by name, then check the da and length\n"
                "\t */\n"
                "\tcarveout = rproc_find_carveout_by_name(rproc, \"%.*s\",\n"
                "\t\t\t\t\t       (int)sizeof(rsc->name), rsc->name);",
            ),
            (
                "\tcarveout = rproc_mem_entry_init(dev, 0, 0, rsc->len, rsc->da,\n"
                "\t\t\t\t\trproc_alloc_carveout,\n"
                "\t\t\t\t\trproc_release_carveout, rsc->name);",
                "\tcarveout = rproc_mem_entry_init(dev, 0, 0, rsc->len, rsc->da,\n"
                "\t\t\t\t\trproc_alloc_carveout,\n"
                "\t\t\t\t\trproc_release_carveout, \"%.*s\",\n"
                "\t\t\t\t\t(int)sizeof(rsc->name), rsc->name);",
            ),
            (
                "\tif (!rproc->table_ptr)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (i = 0; i < rproc->table_ptr->num; i++) {\n"
                "\t\tint offset = rproc->table_ptr->offset[i];\n"
                "\t\tstruct fw_rsc_hdr *hdr = (void *)rproc->table_ptr + offset;\n"
                "\t\tint avail = rproc->table_sz - offset - sizeof(*hdr);\n"
                "\t\tvoid *rsc = (void *)hdr + sizeof(*hdr);\n"
                "\n"
                "\t\t/* make sure table isn't truncated */\n"
                "\t\tif (avail < 0) {\n"
                "\t\t\tdev_err(dev, \"rsc table is truncated\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
                "\tif (!rproc->table_ptr)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (rproc->table_sz < sizeof(*rproc->table_ptr) ||\n"
                "\t    rproc->table_ptr->num > (rproc->table_sz -\n"
                "\t\t\t\t       sizeof(*rproc->table_ptr)) /\n"
                "\t\t\t\t       sizeof(rproc->table_ptr->offset[0])) {\n"
                "\t\tdev_err(dev, \"rsc table offset array is truncated\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < rproc->table_ptr->num; i++) {\n"
                "\t\tsize_t offset = rproc->table_ptr->offset[i];\n"
                "\t\tstruct fw_rsc_hdr *hdr;\n"
                "\t\tsize_t avail;\n"
                "\t\tvoid *rsc;\n"
                "\n"
                "\t\t/* make sure table isn't truncated */\n"
                "\t\tif (offset > rproc->table_sz ||\n"
                "\t\t    rproc->table_sz - offset < sizeof(*hdr)) {\n"
                "\t\t\tdev_err(dev, \"rsc table is truncated\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\thdr = (void *)rproc->table_ptr + offset;\n"
                "\t\tavail = rproc->table_sz - offset - sizeof(*hdr);\n"
                "\t\tif (avail > INT_MAX)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\trsc = (void *)hdr + sizeof(*hdr);",
            ),
            (
                "stop_rproc:\n"
                "\trproc->ops->stop(rproc);",
                "stop_rproc:\n"
                "\tif (rproc->ops->stop)\n"
                "\t\trproc->ops->stop(rproc);",
            ),
            (
                "\t/* power off the remote processor */\n"
                "\tret = rproc->ops->stop(rproc);",
                "\t/* power off the remote processor */\n"
                "\tret = rproc->ops->stop ? rproc->ops->stop(rproc) : 0;",
            ),
            (
                "\tdata_size = sizeof(*ehdr);\n"
                "\tlist_for_each_entry(segment, &rproc->dump_segments, node) {\n"
                "\t\tdata_size += sizeof(*phdr) + segment->size;\n"
                "\n"
                "\t\tphnum++;\n"
                "\t}",
                "\tdata_size = sizeof(*ehdr);\n"
                "\tlist_for_each_entry(segment, &rproc->dump_segments, node) {\n"
                "\t\tif (phnum >= U16_MAX ||\n"
                "\t\t    check_add_overflow(data_size, sizeof(*phdr), &data_size) ||\n"
                "\t\t    check_add_overflow(data_size, segment->size, &data_size))\n"
                "\t\t\treturn;\n"
                "\n"
                "\t\tphnum++;\n"
                "\t}",
            ),
            (
                "\t\t\tif (!try_module_get(r->dev.parent->driver->owner)) {",
                "\t\t\tif (!r->dev.parent->driver ||\n"
                "\t\t\t    !try_module_get(r->dev.parent->driver->owner)) {",
            ),
            (
                "\tif (rproc->auto_boot) {\n"
                "\t\tret = rproc_trigger_auto_boot(rproc);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n"
                "\t}",
                "\tif (rproc->auto_boot) {\n"
                "\t\tret = rproc_trigger_auto_boot(rproc);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\trproc_delete_debug_dir(rproc);\n"
                "\t\t\tdevice_del(dev);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tmodule_put(rproc->dev.parent->driver->owner);",
                "\tif (rproc->dev.parent && rproc->dev.parent->driver)\n"
                "\t\tmodule_put(rproc->dev.parent->driver->owner);",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/remoteproc/remoteproc_debugfs.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/remoteproc/remoteproc_debugfs.c",
        "/* COS17_R12_W6_RPROC_DEBUGFS_FIX */",
        "remoteproc_debugfs.c !CONFIG_DEBUG_FS IS_ERR_OR_NULL, recovery_write NUL, rsc bounds",
        [
            (
                "\tchar buf[10];\n"
                "\tint ret;\n"
                "\n"
                "\tif (count < 1 || count > sizeof(buf))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = copy_from_user(buf, user_buf, count);\n"
                "\tif (ret)\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\t/* remove end of line */\n"
                "\tif (buf[count - 1] == '\\n')\n"
                "\t\tbuf[count - 1] = '\\0';\n"
                "\n"
                "\tif (!strncmp(buf, \"enabled\", count)) {\n"
                "\t\trproc->recovery_disabled = false;\n"
                "\t\t/* if rproc has crashed, trigger recovery */\n"
                "\t\tif (rproc->state == RPROC_CRASHED)\n"
                "\t\t\trproc_trigger_recovery(rproc);\n"
                "\t} else if (!strncmp(buf, \"disabled\", count)) {\n"
                "\t\trproc->recovery_disabled = true;\n"
                "\t} else if (!strncmp(buf, \"recover\", count)) {\n"
                "\t\t/* if rproc has crashed, trigger recovery */\n"
                "\t\tif (rproc->state == RPROC_CRASHED)\n"
                "\t\t\trproc_trigger_recovery(rproc);\n"
                "\t}",
                "\t/* COS17_R12_W6_RPROC_DEBUGFS_FIX */\n"
                "\tchar buf[10];\n"
                "\tint ret;\n"
                "\n"
                "\tif (count < 1 || count >= sizeof(buf))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmemset(buf, 0, sizeof(buf));\n"
                "\tret = copy_from_user(buf, user_buf, count);\n"
                "\tif (ret)\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\t/* remove end of line */\n"
                "\tif (buf[count - 1] == '\\n')\n"
                "\t\tbuf[count - 1] = '\\0';\n"
                "\n"
                "\tif (!strcmp(buf, \"enabled\")) {\n"
                "\t\trproc->recovery_disabled = false;\n"
                "\t\t/* if rproc has crashed, trigger recovery */\n"
                "\t\tif (rproc->state == RPROC_CRASHED)\n"
                "\t\t\trproc_trigger_recovery(rproc);\n"
                "\t} else if (!strcmp(buf, \"disabled\")) {\n"
                "\t\trproc->recovery_disabled = true;\n"
                "\t} else if (!strcmp(buf, \"recover\")) {\n"
                "\t\t/* if rproc has crashed, trigger recovery */\n"
                "\t\tif (rproc->state == RPROC_CRASHED)\n"
                "\t\t\trproc_trigger_recovery(rproc);\n"
                "\t}",
            ),
            (
                "\tfor (i = 0; i < table->num; i++) {\n"
                "\t\tint offset = table->offset[i];\n"
                "\t\tstruct fw_rsc_hdr *hdr = (void *)table + offset;\n"
                "\t\tvoid *rsc = (void *)hdr + sizeof(*hdr);\n"
                "\n"
                "\t\tswitch (hdr->type) {\n"
                "\t\tcase RSC_CARVEOUT:\n"
                "\t\t\tc = rsc;\n"
                "\t\t\tseq_printf(seq, \"Entry %d is of type %s\\n\", i, types[hdr->type]);\n"
                "\t\t\tseq_printf(seq, \"  Device Address 0x%x\\n\", c->da);\n"
                "\t\t\tseq_printf(seq, \"  Physical Address 0x%x\\n\", c->pa);\n"
                "\t\t\tseq_printf(seq, \"  Length 0x%x Bytes\\n\", c->len);\n"
                "\t\t\tseq_printf(seq, \"  Flags 0x%x\\n\", c->flags);\n"
                "\t\t\tseq_printf(seq, \"  Reserved (should be zero) [%d]\\n\", c->reserved);\n"
                "\t\t\tseq_printf(seq, \"  Name %s\\n\\n\", c->name);\n"
                "\t\t\tbreak;\n"
                "\t\tcase RSC_DEVMEM:\n"
                "\t\t\td = rsc;\n"
                "\t\t\tseq_printf(seq, \"Entry %d is of type %s\\n\", i, types[hdr->type]);\n"
                "\t\t\tseq_printf(seq, \"  Device Address 0x%x\\n\", d->da);\n"
                "\t\t\tseq_printf(seq, \"  Physical Address 0x%x\\n\", d->pa);\n"
                "\t\t\tseq_printf(seq, \"  Length 0x%x Bytes\\n\", d->len);\n"
                "\t\t\tseq_printf(seq, \"  Flags 0x%x\\n\", d->flags);\n"
                "\t\t\tseq_printf(seq, \"  Reserved (should be zero) [%d]\\n\", d->reserved);\n"
                "\t\t\tseq_printf(seq, \"  Name %s\\n\\n\", d->name);\n"
                "\t\t\tbreak;\n"
                "\t\tcase RSC_TRACE:\n"
                "\t\t\tt = rsc;\n"
                "\t\t\tseq_printf(seq, \"Entry %d is of type %s\\n\", i, types[hdr->type]);\n"
                "\t\t\tseq_printf(seq, \"  Device Address 0x%x\\n\", t->da);\n"
                "\t\t\tseq_printf(seq, \"  Length 0x%x Bytes\\n\", t->len);\n"
                "\t\t\tseq_printf(seq, \"  Reserved (should be zero) [%d]\\n\", t->reserved);\n"
                "\t\t\tseq_printf(seq, \"  Name %s\\n\\n\", t->name);\n"
                "\t\t\tbreak;\n"
                "\t\tcase RSC_VDEV:\n"
                "\t\t\tv = rsc;\n"
                "\t\t\tseq_printf(seq, \"Entry %d is of type %s\\n\", i, types[hdr->type]);\n"
                "\n"
                "\t\t\tseq_printf(seq, \"  ID %d\\n\", v->id);\n"
                "\t\t\tseq_printf(seq, \"  Notify ID %d\\n\", v->notifyid);\n"
                "\t\t\tseq_printf(seq, \"  Device features 0x%x\\n\", v->dfeatures);\n"
                "\t\t\tseq_printf(seq, \"  Guest features 0x%x\\n\", v->gfeatures);\n"
                "\t\t\tseq_printf(seq, \"  Config length 0x%x\\n\", v->config_len);\n"
                "\t\t\tseq_printf(seq, \"  Status 0x%x\\n\", v->status);\n"
                "\t\t\tseq_printf(seq, \"  Number of vrings %d\\n\", v->num_of_vrings);\n"
                "\t\t\tseq_printf(seq, \"  Reserved (should be zero) [%d][%d]\\n\\n\",\n"
                "\t\t\t\t   v->reserved[0], v->reserved[1]);\n"
                "\n"
                "\t\t\tfor (j = 0; j < v->num_of_vrings; j++) {",
                "\tif (rproc->table_sz < sizeof(*table) ||\n"
                "\t    table->num > (rproc->table_sz - sizeof(*table)) /\n"
                "\t\t\t sizeof(table->offset[0]))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (i = 0; i < table->num; i++) {\n"
                "\t\tsize_t offset = table->offset[i];\n"
                "\t\tstruct fw_rsc_hdr *hdr;\n"
                "\t\tsize_t avail;\n"
                "\t\tvoid *rsc;\n"
                "\n"
                "\t\tif (offset > rproc->table_sz ||\n"
                "\t\t    rproc->table_sz - offset < sizeof(*hdr))\n"
                "\t\t\tbreak;\n"
                "\t\thdr = (void *)table + offset;\n"
                "\t\tavail = rproc->table_sz - offset - sizeof(*hdr);\n"
                "\t\trsc = (void *)hdr + sizeof(*hdr);\n"
                "\n"
                "\t\tswitch (hdr->type) {\n"
                "\t\tcase RSC_CARVEOUT:\n"
                "\t\t\tif (avail < sizeof(*c))\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tc = rsc;\n"
                "\t\t\tseq_printf(seq, \"Entry %d is of type %s\\n\", i, types[hdr->type]);\n"
                "\t\t\tseq_printf(seq, \"  Device Address 0x%x\\n\", c->da);\n"
                "\t\t\tseq_printf(seq, \"  Physical Address 0x%x\\n\", c->pa);\n"
                "\t\t\tseq_printf(seq, \"  Length 0x%x Bytes\\n\", c->len);\n"
                "\t\t\tseq_printf(seq, \"  Flags 0x%x\\n\", c->flags);\n"
                "\t\t\tseq_printf(seq, \"  Reserved (should be zero) [%d]\\n\", c->reserved);\n"
                "\t\t\tseq_printf(seq, \"  Name %.32s\\n\\n\", c->name);\n"
                "\t\t\tbreak;\n"
                "\t\tcase RSC_DEVMEM:\n"
                "\t\t\tif (avail < sizeof(*d))\n"
                "\t\t\t\tbreak;\n"
                "\t\t\td = rsc;\n"
                "\t\t\tseq_printf(seq, \"Entry %d is of type %s\\n\", i, types[hdr->type]);\n"
                "\t\t\tseq_printf(seq, \"  Device Address 0x%x\\n\", d->da);\n"
                "\t\t\tseq_printf(seq, \"  Physical Address 0x%x\\n\", d->pa);\n"
                "\t\t\tseq_printf(seq, \"  Length 0x%x Bytes\\n\", d->len);\n"
                "\t\t\tseq_printf(seq, \"  Flags 0x%x\\n\", d->flags);\n"
                "\t\t\tseq_printf(seq, \"  Reserved (should be zero) [%d]\\n\", d->reserved);\n"
                "\t\t\tseq_printf(seq, \"  Name %.32s\\n\\n\", d->name);\n"
                "\t\t\tbreak;\n"
                "\t\tcase RSC_TRACE:\n"
                "\t\t\tif (avail < sizeof(*t))\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tt = rsc;\n"
                "\t\t\tseq_printf(seq, \"Entry %d is of type %s\\n\", i, types[hdr->type]);\n"
                "\t\t\tseq_printf(seq, \"  Device Address 0x%x\\n\", t->da);\n"
                "\t\t\tseq_printf(seq, \"  Length 0x%x Bytes\\n\", t->len);\n"
                "\t\t\tseq_printf(seq, \"  Reserved (should be zero) [%d]\\n\", t->reserved);\n"
                "\t\t\tseq_printf(seq, \"  Name %.32s\\n\\n\", t->name);\n"
                "\t\t\tbreak;\n"
                "\t\tcase RSC_VDEV:\n"
                "\t\t\tif (avail < sizeof(*v))\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tv = rsc;\n"
                "\t\t\tseq_printf(seq, \"Entry %d is of type %s\\n\", i, types[hdr->type]);\n"
                "\n"
                "\t\t\tseq_printf(seq, \"  ID %d\\n\", v->id);\n"
                "\t\t\tseq_printf(seq, \"  Notify ID %d\\n\", v->notifyid);\n"
                "\t\t\tseq_printf(seq, \"  Device features 0x%x\\n\", v->dfeatures);\n"
                "\t\t\tseq_printf(seq, \"  Guest features 0x%x\\n\", v->gfeatures);\n"
                "\t\t\tseq_printf(seq, \"  Config length 0x%x\\n\", v->config_len);\n"
                "\t\t\tseq_printf(seq, \"  Status 0x%x\\n\", v->status);\n"
                "\t\t\tseq_printf(seq, \"  Number of vrings %d\\n\", v->num_of_vrings);\n"
                "\t\t\tseq_printf(seq, \"  Reserved (should be zero) [%d][%d]\\n\\n\",\n"
                "\t\t\t\t   v->reserved[0], v->reserved[1]);\n"
                "\n"
                "\t\t\tfor (j = 0; j < v->num_of_vrings &&\n"
                "\t\t\t     (size_t)(j + 1) <= (avail - sizeof(*v)) /\n"
                "\t\t\t\t\t\tsizeof(v->vring[0]); j++) {",
            ),
            (
                "\tif (!tfile) {\n"
                "\t\tdev_err(&rproc->dev, \"failed to create debugfs trace entry\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}",
                "\tif (IS_ERR_OR_NULL(tfile)) {\n"
                "\t\tdev_err(&rproc->dev, \"failed to create debugfs trace entry\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}",
            ),
            (
                "void rproc_delete_debug_dir(struct rproc *rproc)\n"
                "{\n"
                "\tif (!rproc->dbg_dir)\n"
                "\t\treturn;\n"
                "\n"
                "\tdebugfs_remove_recursive(rproc->dbg_dir);\n"
                "}",
                "void rproc_delete_debug_dir(struct rproc *rproc)\n"
                "{\n"
                "\tif (IS_ERR_OR_NULL(rproc->dbg_dir))\n"
                "\t\treturn;\n"
                "\n"
                "\tdebugfs_remove_recursive(rproc->dbg_dir);\n"
                "\trproc->dbg_dir = NULL;\n"
                "}",
            ),
            (
                "\tif (!rproc_dbg)\n"
                "\t\treturn;\n"
                "\n"
                "\trproc->dbg_dir = debugfs_create_dir(dev_name(dev), rproc_dbg);\n"
                "\tif (!rproc->dbg_dir)\n"
                "\t\treturn;",
                "\tif (IS_ERR_OR_NULL(rproc_dbg))\n"
                "\t\treturn;\n"
                "\n"
                "\trproc->dbg_dir = debugfs_create_dir(dev_name(dev), rproc_dbg);\n"
                "\tif (IS_ERR_OR_NULL(rproc->dbg_dir)) {\n"
                "\t\trproc->dbg_dir = NULL;\n"
                "\t\treturn;\n"
                "\t}",
            ),
            (
                "\tif (debugfs_initialized()) {\n"
                "\t\trproc_dbg = debugfs_create_dir(KBUILD_MODNAME, NULL);\n"
                "\t\tif (!rproc_dbg)\n"
                "\t\t\tpr_err(\"can't create debugfs dir\\n\");\n"
                "\t}\n"
                "}\n"
                "\n"
                "void __exit rproc_exit_debugfs(void)\n"
                "{\n"
                "\tdebugfs_remove(rproc_dbg);\n"
                "}",
                "\tif (debugfs_initialized()) {\n"
                "\t\trproc_dbg = debugfs_create_dir(KBUILD_MODNAME, NULL);\n"
                "\t\tif (IS_ERR_OR_NULL(rproc_dbg)) {\n"
                "\t\t\tpr_err(\"can't create debugfs dir\\n\");\n"
                "\t\t\trproc_dbg = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "}\n"
                "\n"
                "void __exit rproc_exit_debugfs(void)\n"
                "{\n"
                "\tif (!IS_ERR_OR_NULL(rproc_dbg))\n"
                "\t\tdebugfs_remove(rproc_dbg);\n"
                "\trproc_dbg = NULL;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/remoteproc/remoteproc_elf_loader.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/remoteproc/remoteproc_elf_loader.c",
        "/* COS17_R12_W6_RPROC_ELF_FIX */",
        "remoteproc_elf_loader.c ELF header/phdr/shdr/strtab/rsc overflow and bounds checks",
        [
            (
                "#include <linux/elf.h>\n"
                "\n"
                "#include \"remoteproc_internal.h\"",
                "#include <linux/elf.h>\n"
                "#include <linux/limits.h> /* COS17_R12_W6_RPROC_ELF_FIX */\n"
                "#include <linux/string.h>\n"
                "\n"
                "#include \"remoteproc_internal.h\"",
            ),
            (
                "\tif (fw->size < ehdr->e_shoff + sizeof(struct elf32_shdr)) {\n"
                "\t\tdev_err(dev, \"Image is too small\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (memcmp(ehdr->e_ident, ELFMAG, SELFMAG)) {\n"
                "\t\tdev_err(dev, \"Image is corrupted (bad magic)\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (ehdr->e_phnum == 0) {\n"
                "\t\tdev_err(dev, \"No loadable segments\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (ehdr->e_phoff > fw->size) {\n"
                "\t\tdev_err(dev, \"Firmware size is too small\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (memcmp(ehdr->e_ident, ELFMAG, SELFMAG)) {\n"
                "\t\tdev_err(dev, \"Image is corrupted (bad magic)\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (ehdr->e_phnum == 0 || ehdr->e_phentsize != sizeof(struct elf32_phdr)) {\n"
                "\t\tdev_err(dev, \"Invalid program headers\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (ehdr->e_phoff > fw->size ||\n"
                "\t    (size_t)ehdr->e_phnum > (fw->size - ehdr->e_phoff) /\n"
                "\t\t\t\t      sizeof(struct elf32_phdr)) {\n"
                "\t\tdev_err(dev, \"Firmware size is too small\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (ehdr->e_shnum) {\n"
                "\t\tif (ehdr->e_shentsize != sizeof(struct elf32_shdr) ||\n"
                "\t\t    ehdr->e_shoff > fw->size ||\n"
                "\t\t    (size_t)ehdr->e_shnum > (fw->size - ehdr->e_shoff) /\n"
                "\t\t\t\t\t      sizeof(struct elf32_shdr) ||\n"
                "\t\t    ehdr->e_shstrndx >= ehdr->e_shnum) {\n"
                "\t\t\tdev_err(dev, \"Invalid section headers\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\t\tif (offset + filesz > fw->size) {\n"
                "\t\t\tdev_err(dev, \"truncated fw: need 0x%x avail 0x%zx\\n\",\n"
                "\t\t\t\toffset + filesz, fw->size);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}",
                "\t\tif (filesz > fw->size || offset > fw->size - filesz) {\n"
                "\t\t\tdev_err(dev, \"truncated fw: off 0x%x sz 0x%x avail 0x%zx\\n\",\n"
                "\t\t\t\toffset, filesz, fw->size);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}",
            ),
            (
                "\t/* look for the resource table and handle it */\n"
                "\tshdr = (struct elf32_shdr *)(elf_data + ehdr->e_shoff);\n"
                "\tname_table = elf_data + shdr[ehdr->e_shstrndx].sh_offset;\n"
                "\n"
                "\tfor (i = 0; i < ehdr->e_shnum; i++, shdr++) {\n"
                "\t\tu32 size = shdr->sh_size;\n"
                "\t\tu32 offset = shdr->sh_offset;\n"
                "\n"
                "\t\tif (strcmp(name_table + shdr->sh_name, \".resource_table\"))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\ttable = (struct resource_table *)(elf_data + offset);\n"
                "\n"
                "\t\t/* make sure we have the entire table */\n"
                "\t\tif (offset + size > fw_size || offset + size < size) {\n"
                "\t\t\tdev_err(dev, \"resource table truncated\\n\");\n"
                "\t\t\treturn NULL;\n"
                "\t\t}",
                "\t/* look for the resource table and handle it */\n"
                "\tif (!ehdr->e_shnum || ehdr->e_shstrndx >= ehdr->e_shnum ||\n"
                "\t    ehdr->e_shentsize != sizeof(*shdr) ||\n"
                "\t    ehdr->e_shoff > fw_size ||\n"
                "\t    (size_t)ehdr->e_shnum > (fw_size - ehdr->e_shoff) / sizeof(*shdr))\n"
                "\t\treturn NULL;\n"
                "\tshdr = (struct elf32_shdr *)(elf_data + ehdr->e_shoff);\n"
                "\tif (shdr[ehdr->e_shstrndx].sh_offset > fw_size ||\n"
                "\t    shdr[ehdr->e_shstrndx].sh_size >\n"
                "\t    fw_size - shdr[ehdr->e_shstrndx].sh_offset)\n"
                "\t\treturn NULL;\n"
                "\tname_table = elf_data + shdr[ehdr->e_shstrndx].sh_offset;\n"
                "\n"
                "\tfor (i = 0; i < ehdr->e_shnum; i++, shdr++) {\n"
                "\t\tu32 size = shdr->sh_size;\n"
                "\t\tu32 offset = shdr->sh_offset;\n"
                "\t\tsize_t str_sz = ((struct elf32_shdr *)(elf_data +\n"
                "\t\t\t\t ehdr->e_shoff))[ehdr->e_shstrndx].sh_size;\n"
                "\n"
                "\t\tif (shdr->sh_name >= str_sz ||\n"
                "\t\t    !memchr(name_table + shdr->sh_name, '\\0',\n"
                "\t\t\t    str_sz - shdr->sh_name))\n"
                "\t\t\tcontinue;\n"
                "\t\tif (strcmp(name_table + shdr->sh_name, \".resource_table\"))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\t/* make sure we have the entire table */\n"
                "\t\tif (offset > fw_size || size > fw_size - offset) {\n"
                "\t\t\tdev_err(dev, \"resource table truncated\\n\");\n"
                "\t\t\treturn NULL;\n"
                "\t\t}\n"
                "\t\ttable = (struct resource_table *)(elf_data + offset);",
            ),
            (
                "\treturn rproc_da_to_va(rproc, shdr->sh_addr, shdr->sh_size);",
                "\tif (shdr->sh_size > INT_MAX)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\treturn rproc_da_to_va(rproc, shdr->sh_addr, shdr->sh_size);",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/remoteproc/remoteproc_sysfs.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/remoteproc/remoteproc_sysfs.c",
        "/* COS17_R12_W6_RPROC_SYSFS_FIX */",
        "remoteproc_sysfs.c firmware_show lock/NULL, scnprintf, size_t len",
        [
            (
                "\tstruct rproc *rproc = to_rproc(dev);\n"
                "\n"
                "\treturn sprintf(buf, \"%s\\n\", rproc->firmware);",
                "\t/* COS17_R12_W6_RPROC_SYSFS_FIX */\n"
                "\tstruct rproc *rproc = to_rproc(dev);\n"
                "\tssize_t ret;\n"
                "\n"
                "\tif (mutex_lock_interruptible(&rproc->lock))\n"
                "\t\treturn -ERESTARTSYS;\n"
                "\tret = scnprintf(buf, PAGE_SIZE, \"%s\\n\",\n"
                "\t\t\trproc->firmware ? rproc->firmware : \"\");\n"
                "\tmutex_unlock(&rproc->lock);\n"
                "\treturn ret;",
            ),
            (
                "\tint err, len = count;",
                "\tsize_t len;\n"
                "\tint err;",
            ),
            (
                "\treturn sprintf(buf, \"%s\\n\", rproc_state_string[state]);",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", rproc_state_string[state]);",
            ),
            (
                "\treturn sprintf(buf, \"%s\\n\", rproc->name);",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%s\\n\", rproc->name);",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/remoteproc/remoteproc_virtio.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/remoteproc/remoteproc_virtio.c",
        "/* COS17_R12_W6_RPROC_VIRTIO_FIX */",
        "remoteproc_virtio.c rcu_read_lock idr_find, vring size check, table_ptr guards",
        [
            (
                "\tdev_dbg(&rproc->dev, \"vq index %d is interrupted\\n\", notifyid);\n"
                "\n"
                "\trvring = idr_find(&rproc->notifyids, notifyid);\n"
                "\tif (!rvring || !rvring->vq)\n"
                "\t\treturn IRQ_NONE;\n"
                "\n"
                "\treturn vring_interrupt(0, rvring->vq);",
                "\t/* COS17_R12_W6_RPROC_VIRTIO_FIX */\n"
                "\tirqreturn_t ret = IRQ_NONE;\n"
                "\n"
                "\tif (!rproc || notifyid < 0)\n"
                "\t\treturn IRQ_NONE;\n"
                "\n"
                "\tdev_dbg(&rproc->dev, \"vq index %d is interrupted\\n\", notifyid);\n"
                "\n"
                "\trcu_read_lock();\n"
                "\trvring = idr_find(&rproc->notifyids, notifyid);\n"
                "\tif (rvring && rvring->vq)\n"
                "\t\tret = vring_interrupt(0, rvring->vq);\n"
                "\trcu_read_unlock();\n"
                "\n"
                "\treturn ret;",
            ),
            (
                "\tint len, size;\n",
                "\tint len;\n"
                "\tsize_t size;\n",
            ),
            (
                "\t/* zero vring */\n"
                "\tsize = vring_size(len, rvring->align);\n"
                "\tmemset(addr, 0, size);",
                "\t/* zero vring */\n"
                "\tsize = vring_size(len, rvring->align);\n"
                "\tif (size > mem->len)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\tmemset(addr, 0, size);",
            ),
            (
                "\tstruct fw_rsc_vdev *rsc;\n"
                "\tvoid *cfg;\n"
                "\n"
                "\trsc = (void *)rvdev->rproc->table_ptr + rvdev->rsc_offset;\n"
                "\tcfg = &rsc->vring[rsc->num_of_vrings];\n"
                "\n"
                "\tif (offset + len > rsc->config_len || offset + len < len) {\n"
                "\t\tdev_err(&vdev->dev, \"rproc_virtio_get: access out of bounds\\n\");\n"
                "\t\treturn;\n"
                "\t}",
                "\tstruct fw_rsc_vdev *rsc;\n"
                "\tvoid *cfg;\n"
                "\n"
                "\tif (!rvdev->rproc->table_ptr || !len)\n"
                "\t\treturn;\n"
                "\trsc = (void *)rvdev->rproc->table_ptr + rvdev->rsc_offset;\n"
                "\tcfg = &rsc->vring[rsc->num_of_vrings];\n"
                "\n"
                "\tif (offset + len > rsc->config_len || offset + len < len) {\n"
                "\t\tdev_err(&vdev->dev, \"rproc_virtio_get: access out of bounds\\n\");\n"
                "\t\treturn;\n"
                "\t}",
            ),
            (
                "\tstruct fw_rsc_vdev *rsc;\n"
                "\tvoid *cfg;\n"
                "\n"
                "\trsc = (void *)rvdev->rproc->table_ptr + rvdev->rsc_offset;\n"
                "\tcfg = &rsc->vring[rsc->num_of_vrings];\n"
                "\n"
                "\tif (offset + len > rsc->config_len || offset + len < len) {\n"
                "\t\tdev_err(&vdev->dev, \"rproc_virtio_set: access out of bounds\\n\");\n"
                "\t\treturn;\n"
                "\t}",
                "\tstruct fw_rsc_vdev *rsc;\n"
                "\tvoid *cfg;\n"
                "\n"
                "\tif (!rvdev->rproc->table_ptr || !len)\n"
                "\t\treturn;\n"
                "\trsc = (void *)rvdev->rproc->table_ptr + rvdev->rsc_offset;\n"
                "\tcfg = &rsc->vring[rsc->num_of_vrings];\n"
                "\n"
                "\tif (offset + len > rsc->config_len || offset + len < len) {\n"
                "\t\tdev_err(&vdev->dev, \"rproc_virtio_set: access out of bounds\\n\");\n"
                "\t\treturn;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 10b. drivers/slimbus/slim-msm.h
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/slimbus/slim-msm.h",
        "/* COS17_R12_W6_SLIM_MSM_H_FIX */",
        "slim-msm.h add stopping flag for clean kthread/work teardown",
        [
            (
                "\tbool\t\t\tchan_active;\n",
                "\tbool\t\t\tchan_active;\n"
                "\tbool\t\t\tstopping; /* COS17_R12_W6_SLIM_MSM_H_FIX */\n",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/slimbus/slim-msm-ngd.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/slimbus/slim-msm-ngd.c",
        "/* COS17_R12_W6_SLIM_NGD_FIX */",
        "slim-msm-ngd.c RX underflow, wbuf/pipe/DMA bounds, kthread/devm remove fixes",
        [
            (
                "\t\tu32 rx_buf[10];\n"
                "\t\tu8 len, i;\n"
                "\n"
                "\t\trx_buf[0] = readl_relaxed(ngd + NGD_RX_MSG);",
                "\t\t/* COS17_R12_W6_SLIM_NGD_FIX */\n"
                "\t\tu32 rx_buf[10];\n"
                "\t\tu8 len, i;\n"
                "\n"
                "\t\tmemset(rx_buf, 0, sizeof(rx_buf));\n"
                "\t\trx_buf[0] = readl_relaxed(ngd + NGD_RX_MSG);",
            ),
            (
                "\t\tif (!reg || reg->total_domains != 1) {",
                "\t\tif (!reg || reg->total_domains != 1 || !reg->domain_list) {",
            ),
            (
                "\t\t\t\tif (ret) {\n"
                "\t\t\t\t\tSLIM_ERR(dev,\n"
                "\t\t\t\t\t\t\"Incorrect SLIM-PGD EAPC:0x%x\\n\",\n"
                "\t\t\t\t\t\t\tdev->pdata.eapc);\n"
                "\t\t\t\t\treturn ret;\n"
                "\t\t\t\t}",
                "\t\t\t\tif (ret) {\n"
                "\t\t\t\t\tSLIM_ERR(dev,\n"
                "\t\t\t\t\t\t\"Incorrect SLIM-PGD EAPC:0x%x\\n\",\n"
                "\t\t\t\t\t\t\tdev->pdata.eapc);\n"
                "\t\t\t\t\tmsm_slim_put_ctrl(dev);\n"
                "\t\t\t\t\treturn ret;\n"
                "\t\t\t\t}",
            ),
            (
                "\ttxn->rl--;\n"
                "\n"
                "\tif (txn->len > SLIM_MSGQ_BUF_LEN || txn->rl > SLIM_MSGQ_BUF_LEN) {",
                "\tif (txn->rl)\n"
                "\t\ttxn->rl--;\n"
                "\n"
                "\tif (txn->len > SLIM_MSGQ_BUF_LEN || txn->rl > SLIM_MSGQ_BUF_LEN) {",
            ),
            (
                "\tif (txn->wbuf) {\n"
                "\t\tif (dev->lpass_mem_usage)\n"
                "\t\t\tmemcpy_toio(puc, txn->wbuf, txn->len);\n"
                "\t\telse\n"
                "\t\t\tmemcpy(puc, txn->wbuf, txn->len);\n"
                "\t}",
                "\tif (txn->wbuf) {\n"
                "\t\tif ((size_t)(puc - (u8 *)pbuf) + txn->len >\n"
                "\t\t    SLIM_MSGQ_BUF_LEN) {\n"
                "\t\t\tret = -EDQUOT;\n"
                "\t\t\tgoto ngd_xfer_err;\n"
                "\t\t}\n"
                "\t\tif (dev->lpass_mem_usage)\n"
                "\t\t\tmemcpy_toio(puc, txn->wbuf, txn->len);\n"
                "\t\telse\n"
                "\t\t\tmemcpy(puc, txn->wbuf, txn->len);\n"
                "\t}",
            ),
            (
                "\tif (txn->mt == SLIM_MSG_MT_DEST_REFERRED_USER &&\n"
                "\t\t(txn->mc == SLIM_USR_MC_CONNECT_SRC ||\n"
                "\t\t txn->mc == SLIM_USR_MC_CONNECT_SINK ||\n"
                "\t\t txn->mc == SLIM_USR_MC_DISCONNECT_PORT) && txn->wbuf &&\n"
                "\t\twbuf[0] == dev->pgdla) {\n"
                "\t\tif (txn->mc != SLIM_USR_MC_DISCONNECT_PORT)",
                "\tif (txn->mt == SLIM_MSG_MT_DEST_REFERRED_USER &&\n"
                "\t\t(txn->mc == SLIM_USR_MC_CONNECT_SRC ||\n"
                "\t\t txn->mc == SLIM_USR_MC_CONNECT_SINK ||\n"
                "\t\t txn->mc == SLIM_USR_MC_DISCONNECT_PORT) && txn->wbuf &&\n"
                "\t\twbuf[0] == dev->pgdla) {\n"
                "\t\tif (wbuf[1] >= dev->port_nums) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto ngd_xfer_err;\n"
                "\t\t}\n"
                "\t\tif (txn->mc != SLIM_USR_MC_DISCONNECT_PORT)",
            ),
            (
                "\t/* every txn has 5 bytes of overhead: la, mc, mt, ec, len */\n"
                "\tdev->bulk.size = n * 5;\n"
                "\tfor (i = 0; i < n; i++) {\n"
                "\t\tdev->bulk.size += msgs[i].num_bytes;\n"
                "\t\tdev->bulk.size += (4 - ((msgs[i].num_bytes + 1) & 0x3));\n"
                "\t}",
                "\tif (n <= 0 || !msgs) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto retpath;\n"
                "\t}\n"
                "\t/* every txn has 5 bytes of overhead: la, mc, mt, ec, len */\n"
                "\tdev->bulk.size = n * 5;\n"
                "\tfor (i = 0; i < n; i++) {\n"
                "\t\tif (!msgs[i].wbuf ||\n"
                "\t\t    msgs[i].num_bytes > SLIM_MAX_VE_SLC_BYTES) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto retpath;\n"
                "\t\t}\n"
                "\t\tdev->bulk.size += msgs[i].num_bytes;\n"
                "\t\tdev->bulk.size += (4 - ((msgs[i].num_bytes + 1) & 0x3));\n"
                "\t}",
            ),
            (
                "\tif (ret) {\n"
                "\t\tSLIM_WARN(dev, \"sps transfer one returned error:%d\", ret);\n"
                "\t\tgoto retpath;\n"
                "\t}",
                "\tif (ret) {\n"
                "\t\tSLIM_WARN(dev, \"sps transfer one returned error:%d\", ret);\n"
                "\t\tdma_unmap_single(dev->dev, dev->bulk.wr_dma,\n"
                "\t\t\t\t dev->bulk.size, DMA_TO_DEVICE);\n"
                "\t\tgoto retpath;\n"
                "\t}",
            ),
            (
                "\tlist_for_each_entry(pch, &sb->mark_define, pending) {\n"
                "\t\tstruct slim_ich *slc;\n"
                "\n"
                "\t\tslc = &ctrl->chans[pch->chan];",
                "\tlist_for_each_entry(pch, &sb->mark_define, pending) {\n"
                "\t\tstruct slim_ich *slc;\n"
                "\n"
                "\t\tif (pch->chan >= ctrl->nchans)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tslc = &ctrl->chans[pch->chan];",
            ),
            (
                "\t\tnum_chan++;\n"
                "\t\twbuf[txn.len++] = slc->chan;",
                "\t\tif (txn.len >= SLIM_MSGQ_BUF_LEN)\n"
                "\t\t\treturn -EDQUOT;\n"
                "\t\tnum_chan++;\n"
                "\t\twbuf[txn.len++] = slc->chan;",
            ),
            (
                "\tlist_for_each_entry(pch, &sb->mark_removal, pending) {\n"
                "\t\tstruct slim_ich *slc;\n"
                "\n"
                "\t\tslc = &ctrl->chans[pch->chan];",
                "\tlist_for_each_entry(pch, &sb->mark_removal, pending) {\n"
                "\t\tstruct slim_ich *slc;\n"
                "\n"
                "\t\tif (pch->chan >= ctrl->nchans)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tslc = &ctrl->chans[pch->chan];",
            ),
            (
                "\t\twbuf[txn.len++] = slc->chan;\n"
                "\t\tSLIM_INFO(dev, \"slim remove chan:%d, laddr: 0x%x\\n\",",
                "\t\tif (txn.len >= SLIM_MSGQ_BUF_LEN)\n"
                "\t\t\treturn -EDQUOT;\n"
                "\t\twbuf[txn.len++] = slc->chan;\n"
                "\t\tSLIM_INFO(dev, \"slim remove chan:%d, laddr: 0x%x\\n\",",
            ),
            (
                "\tret = ngd_get_tid(ctrl, &txn, &wbuf[0], &done);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tmemcpy(&wbuf[1], ea, elen);",
                "\tif (!ea || !laddr || elen > sizeof(wbuf) - 1)\n"
                "\t\treturn -EINVAL;\n"
                "\tret = ngd_get_tid(ctrl, &txn, &wbuf[0], &done);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tmemcpy(&wbuf[1], ea, elen);",
            ),
            (
                "\tif (mc == SLIM_MSG_MC_REPLY_INFORMATION ||\n"
                "\t\t\tmc == SLIM_MSG_MC_REPLY_VALUE) {\n"
                "\t\tu8 tid = buf[3];\n"
                "\n"
                "\t\tdev_dbg(dev->dev, \"tid:%d, len:%d\\n\", tid, len);\n"
                "\t\tslim_msg_response(&dev->ctrl, &buf[4], tid,\n"
                "\t\t\t\t\tlen - 4);\n"
                "\t\tpm_runtime_mark_last_busy(dev->dev);\n"
                "\t}\n"
                "\tif (mc == SLIM_USR_MC_ADDR_REPLY &&\n"
                "\t\tmt == SLIM_MSG_MT_SRC_REFERRED_USER) {\n"
                "\t\tstruct slim_msg_txn *txn;\n"
                "\t\tu8 failed_ea[6] = {0, 0, 0, 0, 0, 0};\n"
                "\n"
                "\t\tspin_lock_irqsave(&dev->ctrl.txn_lock, flags);",
                "\tif (mc == SLIM_MSG_MC_REPLY_INFORMATION ||\n"
                "\t\t\tmc == SLIM_MSG_MC_REPLY_VALUE) {\n"
                "\t\tu8 tid = buf[3];\n"
                "\n"
                "\t\tif (len < 4)\n"
                "\t\t\treturn;\n"
                "\t\tdev_dbg(dev->dev, \"tid:%d, len:%d\\n\", tid, len);\n"
                "\t\tslim_msg_response(&dev->ctrl, &buf[4], tid,\n"
                "\t\t\t\t\tlen - 4);\n"
                "\t\tpm_runtime_mark_last_busy(dev->dev);\n"
                "\t}\n"
                "\tif (mc == SLIM_USR_MC_ADDR_REPLY &&\n"
                "\t\tmt == SLIM_MSG_MT_SRC_REFERRED_USER) {\n"
                "\t\tstruct slim_msg_txn *txn;\n"
                "\t\tu8 failed_ea[6] = {0, 0, 0, 0, 0, 0};\n"
                "\n"
                "\t\tif (len < 11)\n"
                "\t\t\treturn;\n"
                "\t\tspin_lock_irqsave(&dev->ctrl.txn_lock, flags);",
            ),
            (
                "\tif (mc == SLIM_USR_MC_GENERIC_ACK &&\n"
                "\t\tmt == SLIM_MSG_MT_SRC_REFERRED_USER) {\n"
                "\t\tstruct slim_msg_txn *txn;\n"
                "\n"
                "\t\tspin_lock_irqsave(&dev->ctrl.txn_lock, flags);",
                "\tif (mc == SLIM_USR_MC_GENERIC_ACK &&\n"
                "\t\tmt == SLIM_MSG_MT_SRC_REFERRED_USER) {\n"
                "\t\tstruct slim_msg_txn *txn;\n"
                "\n"
                "\t\tif (len < 5)\n"
                "\t\t\treturn;\n"
                "\t\tspin_lock_irqsave(&dev->ctrl.txn_lock, flags);",
            ),
            (
                "\t\twait_for_completion_interruptible(notify);\n"
                "\n"
                "\t\ttxn.dt = SLIM_MSG_DEST_LOGICALADDR;",
                "\t\twait_for_completion_interruptible(notify);\n"
                "\t\tif (kthread_should_stop() || READ_ONCE(dev->stopping))\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\ttxn.dt = SLIM_MSG_DEST_LOGICALADDR;",
            ),
            (
                "\t\twait_for_completion_interruptible(&dev->qmi.slave_notify);\n"
                "\t\t/* Probe devices for first notification */",
                "\t\twait_for_completion_interruptible(&dev->qmi.slave_notify);\n"
                "\t\tif (kthread_should_stop() || READ_ONCE(dev->stopping))\n"
                "\t\t\tbreak;\n"
                "\t\t/* Probe devices for first notification */",
            ),
            (
                "\t/* Make sure qmi service is up before continuing */\n"
                "\twait_for_completion_interruptible(&dev->qmi_up);\n",
                "\t/* Make sure qmi service is up before continuing */\n"
                "\twait_for_completion_interruptible(&dev->qmi_up);\n"
                "\tif (READ_ONCE(dev->stopping))\n"
                "\t\treturn;\n",
            ),
            (
                "\treturn scnprintf(buf, sizeof(int), \"%u\\n\", dev->ipc_log_mask);",
                "\treturn scnprintf(buf, PAGE_SIZE, \"%u\\n\", dev->ipc_log_mask);",
            ),
            (
                "\tdev->ipc_log_mask = buf[0] - '0';",
                "\tif (!count || buf[0] < '0' || buf[0] > '9')\n"
                "\t\treturn -EINVAL;\n"
                "\tdev->ipc_log_mask = buf[0] - '0';",
            ),
            (
                "err_notify_thread_create_failed:\n"
                "\tkthread_stop(dev->rx_msgq_thread);\n",
                "err_notify_thread_create_failed:\n"
                "\tWRITE_ONCE(dev->stopping, true);\n"
                "\tcomplete_all(&dev->qmi_up);\n"
                "\tcomplete_all(&dev->qmi.slave_notify);\n"
                "\tcomplete_all(&dev->rx_msgq_notify);\n"
                "\tcancel_work_sync(&dev->dsp.dom_up);\n"
                "\tif (!IS_ERR_OR_NULL(dev->rx_msgq_thread))\n"
                "\t\tkthread_stop(dev->rx_msgq_thread);\n",
            ),
            (
                "\tkfree(dev->bulk.base);\n"
                "\tslim_del_controller(&dev->ctrl);\n"
                "\tkthread_stop(dev->rx_msgq_thread);\n"
                "\tiounmap(dev->bam.base);\n"
                "\tiounmap(dev->base);\n"
                "\tkfree(dev->wr_comp);\n"
                "\tkfree(dev);",
                "\tWRITE_ONCE(dev->stopping, true);\n"
                "\tcomplete_all(&dev->qmi_up);\n"
                "\tcomplete_all(&dev->qmi.slave_notify);\n"
                "\tcomplete_all(&dev->rx_msgq_notify);\n"
                "\tcancel_work_sync(&dev->dsp.dom_up);\n"
                "\tif (!IS_ERR_OR_NULL(dev->qmi.slave_thread))\n"
                "\t\tkthread_stop(dev->qmi.slave_thread);\n"
                "\tif (!IS_ERR_OR_NULL(dev->rx_msgq_thread))\n"
                "\t\tkthread_stop(dev->rx_msgq_thread);\n"
                "\tslim_del_controller(&dev->ctrl);\n"
                "\tkfree(dev->bulk.base);\n"
                "\tkfree(dev->wr_comp);\n"
                "\tkfree(dev);",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/slimbus/slim-msm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/slimbus/slim-msm.c",
        "/* COS17_R12_W6_SLIM_MSM_FIX */",
        "slim-msm.c port/msgq/QMI/SPS bounds, NULL, leak, and div0 fixes",
        [
            (
                "\tspin_lock(&dev->rx_lock);\n"
                "\tif ((dev->tail + 1) % MSM_CONCUR_MSG == dev->head) {",
                "\t/* COS17_R12_W6_SLIM_MSM_FIX */\n"
                "\tif (!buf || len > SLIM_MSGQ_BUF_LEN)\n"
                "\t\treturn -EINVAL;\n"
                "\tspin_lock(&dev->rx_lock);\n"
                "\tif ((dev->tail + 1) % MSM_CONCUR_MSG == dev->head) {",
            ),
            (
                "\tif (chan->prot == SLIM_PUSH || chan->prot == SLIM_PULL) {",
                "\tif (chan && (chan->prot == SLIM_PUSH || chan->prot == SLIM_PULL)) {",
            ),
            (
                "\tsuper_freq = dev->ctrl.a_framer->superfreq;\n"
                "\n"
                "\tif (prop->baser == SLIM_RATE_4000HZ)\n"
                "\t\tchan_freq = 4000 * prop->ratem;\n"
                "\telse if (prop->baser == SLIM_RATE_11025HZ)\n"
                "\t\tchan_freq = 11025 * prop->ratem;\n"
                "\telse\n"
                "\t\tchan_freq = prop->baser * prop->ratem;\n"
                "\n"
                "\t/*\n"
                "\t * If channel frequency is multiple of super frame frequency\n"
                "\t * ISO protocol is suggested\n"
                "\t */\n"
                "\tif (!(chan_freq % super_freq)) {\n"
                "\t\tprop->prot = SLIM_HARD_ISO;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tround_off = DIV_ROUND_UP(chan_freq, super_freq);\n"
                "\tdivisor = gcd(round_off * super_freq, chan_freq);\n"
                "\tparm->num_samples = chan_freq/divisor;\n"
                "\tparm->rpt_period = (round_off * super_freq)/divisor;",
                "\tif (!dev->ctrl.a_framer || !dev->ctrl.a_framer->superfreq)\n"
                "\t\treturn;\n"
                "\tsuper_freq = dev->ctrl.a_framer->superfreq;\n"
                "\n"
                "\tif (prop->baser == SLIM_RATE_4000HZ)\n"
                "\t\tchan_freq = 4000 * prop->ratem;\n"
                "\telse if (prop->baser == SLIM_RATE_11025HZ)\n"
                "\t\tchan_freq = 11025 * prop->ratem;\n"
                "\telse\n"
                "\t\tchan_freq = prop->baser * prop->ratem;\n"
                "\n"
                "\t/*\n"
                "\t * If channel frequency is multiple of super frame frequency\n"
                "\t * ISO protocol is suggested\n"
                "\t */\n"
                "\tif (!(chan_freq % super_freq)) {\n"
                "\t\tprop->prot = SLIM_HARD_ISO;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tround_off = DIV_ROUND_UP(chan_freq, super_freq);\n"
                "\tdivisor = gcd(round_off * super_freq, chan_freq);\n"
                "\tif (!divisor)\n"
                "\t\treturn;\n"
                "\tparm->num_samples = chan_freq/divisor;\n"
                "\tparm->rpt_period = (round_off * super_freq)/divisor;",
            ),
            (
                "\tif (prop->prot == SLIM_PUSH || prop->prot ==  SLIM_PULL)\n"
                "\t\tmsm_slim_calc_pshpull_parm(dev, pn, prop);",
                "\tif (!prop)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (prop->prot == SLIM_PUSH || prop->prot ==  SLIM_PULL)\n"
                "\t\tmsm_slim_calc_pshpull_parm(dev, pn, prop);",
            ),
            (
                "\telse\n"
                "\t\tret = sps_connect(dev->pipes[pn].sps, cfg);\n"
                "\n"
                "\tif (!ret) {\n"
                "\t\tdev->pipes[pn].connected = true;\n"
                "\t\tmsm_hw_set_port(dev, endpoint->port_b, pn);\n"
                "\t}",
                "\telse {\n"
                "\t\tret = sps_connect(dev->pipes[pn].sps, cfg);\n"
                "\t\tif (ret)\n"
                "\t\t\tmsm_slim_sps_mem_free(dev, &cfg->desc);\n"
                "\t}\n"
                "\n"
                "\tif (!ret) {\n"
                "\t\tdev->pipes[pn].connected = true;\n"
                "\t\tmsm_hw_set_port(dev, endpoint->port_b, pn);\n"
                "\t}",
            ),
            (
                "\tif (ctrl->ports[pn].req == SLIM_REQ_HALF_DUP ||\n"
                "\t\tctrl->ports[pn].req == SLIM_REQ_MULTI_CH)\n"
                "\t\treturn -EPROTONOSUPPORT;\n"
                "\tif (pn >= dev->port_nums)\n"
                "\t\treturn -ENODEV;",
                "\tif (pn >= ctrl->nports || pn >= dev->port_nums)\n"
                "\t\treturn -ENODEV;\n"
                "\tif (ctrl->ports[pn].req == SLIM_REQ_HALF_DUP ||\n"
                "\t\tctrl->ports[pn].req == SLIM_REQ_MULTI_CH)\n"
                "\t\treturn -EPROTONOSUPPORT;",
            ),
            (
                "\tif (!dev->pipes[pn].connected)\n"
                "\t\treturn SLIM_P_DISCONNECT;",
                "\tif (pn >= dev->port_nums || !dev->pipes[pn].connected)\n"
                "\t\treturn SLIM_P_DISCONNECT;",
            ),
            (
                "\tphys_addr_t phys_addr = mem->phys_base + ix;\n"
                "\n"
                "\tfor (ret = 0; ret < ((len + 3) >> 2); ret++)\n"
                "\t\tpr_debug(\"BAM TX buf[%d]:0x%x\\n\", ret, ((u32 *)buf)[ret]);\n"
                "\n"
                "\tret = sps_transfer_one(pipe, phys_addr, ((len + 3) & 0xFC), NULL,\n"
                "\t\t\t\tSPS_IOVEC_FLAG_EOT);",
                "\tphys_addr_t phys_addr;\n"
                "\tsize_t aligned_len;\n"
                "\n"
                "\tif (ix < 0 || len < 0 || len > INT_MAX - 3)\n"
                "\t\treturn -EINVAL;\n"
                "\taligned_len = ALIGN((size_t)len, 4);\n"
                "\tif (aligned_len > mem->size || (size_t)ix > mem->size - aligned_len)\n"
                "\t\treturn -EINVAL;\n"
                "\tphys_addr = mem->phys_base + ix;\n"
                "\n"
                "\tfor (ret = 0; ret < ((len + 3) >> 2); ret++)\n"
                "\t\tpr_debug(\"BAM TX buf[%d]:0x%x\\n\", ret, ((u32 *)buf)[ret]);\n"
                "\n"
                "\tret = sps_transfer_one(pipe, phys_addr, (u32)aligned_len, NULL,\n"
                "\t\t\t\tSPS_IOVEC_FLAG_EOT);",
            ),
            (
                "\t\t} else if (addr < mem->phys_base ||\n"
                "\t\t\t   (addr > (mem->phys_base +\n"
                "\t\t\t\t    (MSM_TX_BUFS * SLIM_MSGQ_BUF_LEN)))) {",
                "\t\t} else if (addr < mem->phys_base ||\n"
                "\t\t\t   (addr >= (mem->phys_base +\n"
                "\t\t\t\t     (MSM_TX_BUFS * SLIM_MSGQ_BUF_LEN)))) {",
            ),
            (
                "\t\tif (dev->wr_comp[idx]) {",
                "\t\tif (dev->wr_comp && idx < MSM_TX_BUFS && dev->wr_comp[idx]) {",
            ),
            (
                "\t\tret = msm_slim_rx_msgq_get(dev, dev->current_rx_buf,\n"
                "\t\t\t\t\t   dev->current_count);",
                "\t\tif (dev->current_count >= ARRAY_SIZE(dev->current_rx_buf))\n"
                "\t\t\tdev->current_count = 0;\n"
                "\t\tret = msm_slim_rx_msgq_get(dev, dev->current_rx_buf,\n"
                "\t\t\t\t\t   dev->current_count);",
            ),
            (
                "\t/* Calculate buffer index */\n"
                "\tindex = (addr - mem->phys_base) / 4;\n"
                "\t*(data + offset) = *((u32 *)mem->base + index);",
                "\t/* Calculate buffer index */\n"
                "\tif (addr < mem->phys_base || addr >= mem->phys_base + mem->size) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_exit;\n"
                "\t}\n"
                "\tindex = (addr - mem->phys_base) / 4;\n"
                "\tif (index < 0 || index >= MSM_SLIM_DESC_NUM) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_exit;\n"
                "\t}\n"
                "\t*(data + offset) = *((u32 *)mem->base + index);",
            ),
            (
                "\tif (dev->pdata.apps_pipes)\n"
                "\t\tsec_props.ees[dev->ee].pipe_mask = dev->pdata.apps_pipes;",
                "\tif (dev->pdata.apps_pipes && dev->ee < ARRAY_SIZE(sec_props.ees))\n"
                "\t\tsec_props.ees[dev->ee].pipe_mask = dev->pdata.apps_pipes;",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(dev->pipes)) {\n"
                "\t\t\tdev_err(dev->dev, \"no memory for data ports\\n\");\n"
                "\t\t\tsps_deregister_bam_device(bam_handle);\n"
                "\t\t\treturn PTR_ERR(dev->pipes);\n"
                "\t\t}",
                "\t\tif (IS_ERR_OR_NULL(dev->pipes)) {\n"
                "\t\t\tint pipe_err = dev->pipes ? PTR_ERR(dev->pipes) : -ENOMEM;\n"
                "\t\t\tdev_err(dev->dev, \"no memory for data ports\\n\");\n"
                "\t\t\tsps_deregister_bam_device(bam_handle);\n"
                "\t\t\tdev->bam.hdl = 0L;\n"
                "\t\t\tdev->port_nums = 0;\n"
                "\t\t\tdev->pipes = NULL;\n"
                "\t\t\treturn pipe_err;\n"
                "\t\t}",
            ),
            (
                "\tfor (i = 0; i < dev->port_nums; i++) {\n"
                "\t\tif (dev->pipes[i].connected)\n"
                "\t\t\tmsm_slim_disconn_pipe_port(dev, i);\n"
                "\t}\n"
                "\n"
                "\tif (dereg) {\n"
                "\t\tfor (i = 0; i < dev->port_nums; i++) {\n"
                "\t\t\tif (dev->pipes[i].connected)\n"
                "\t\t\t\tmsm_dealloc_port(&dev->ctrl, i);\n"
                "\t\t}",
                "\tif (dev->pipes) {\n"
                "\t\tfor (i = 0; i < dev->port_nums; i++) {\n"
                "\t\t\tif (dev->pipes[i].connected)\n"
                "\t\t\t\tmsm_slim_disconn_pipe_port(dev, i);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (dereg) {\n"
                "\t\tif (dev->pipes) {\n"
                "\t\t\tfor (i = 0; i < dev->port_nums; i++) {\n"
                "\t\t\t\tif (dev->pipes[i].connected)\n"
                "\t\t\t\t\tmsm_dealloc_port(&dev->ctrl, i);\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "\trc = qmi_txn_init(dev->qmi.handle, &txn,\n"
                "\t\t\t\tslimbus_select_inst_resp_msg_v01_ei, &resp);",
                "\tif (!dev->qmi.handle)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\trc = qmi_txn_init(dev->qmi.handle, &txn,\n"
                "\t\t\t\tslimbus_select_inst_resp_msg_v01_ei, &resp);",
            ),
            (
                "\tif (!txn) {\n"
                "\t\tpr_err(\"%s: with a NULL txn\\n\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (resp->resp.result != QMI_RESULT_SUCCESS_V01) {",
                "\tif (!txn || !resp) {\n"
                "\t\tpr_err(\"%s: with a NULL txn/resp\\n\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (resp->resp.result != QMI_RESULT_SUCCESS_V01) {",
            ),
            (
                "\tif (dev->qmi.deferred_resp) {\n"
                "\t\trc = qmi_txn_init(dev->qmi.handle, &dev->qmi.deferred_txn,\n"
                "\t\t\t\t\t\t\t\tNULL, NULL);\n"
                "\t\ttemp = &dev->qmi.deferred_txn;\n"
                "\t} else {\n"
                "\t\trc = qmi_txn_init(dev->qmi.handle, &txn,\n"
                "\t\t\t\tslimbus_power_resp_msg_v01_ei, &resp);\n"
                "\t\ttemp = &txn;\n"
                "\t}\n"
                "\n"
                "\trc = qmi_send_request(dev->qmi.handle, NULL, temp,",
                "\tif (!dev->qmi.handle)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (dev->qmi.deferred_resp) {\n"
                "\t\trc = qmi_txn_init(dev->qmi.handle, &dev->qmi.deferred_txn,\n"
                "\t\t\t\t\t\t\t\tNULL, NULL);\n"
                "\t\ttemp = &dev->qmi.deferred_txn;\n"
                "\t} else {\n"
                "\t\trc = qmi_txn_init(dev->qmi.handle, &txn,\n"
                "\t\t\t\tslimbus_power_resp_msg_v01_ei, &resp);\n"
                "\t\ttemp = &txn;\n"
                "\t}\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;\n"
                "\n"
                "\trc = qmi_send_request(dev->qmi.handle, NULL, temp,",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/slimbus/slimbus.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/slimbus/slimbus.c",
        "/* COS17_R12_W6_SLIMBUS_FIX */",
        "slimbus.c bounds, NULL/div0, sched OOB, list/wq error, and OF refcount fixes",
        [
            (
                "\twhile (id->name[0]) {",
                "\t/* COS17_R12_W6_SLIMBUS_FIX */\n"
                "\tif (!id || !slim_dev || !slim_dev->name)\n"
                "\t\treturn NULL;\n"
                "\twhile (id->name[0]) {",
            ),
            (
                "\tconst struct slim_driver *sdrv = to_slim_driver(sdev->dev.driver);\n"
                "\n"
                "\treturn slim_match(sdrv->id_table, sdev);",
                "\tconst struct slim_driver *sdrv;\n"
                "\n"
                "\tif (!sdev || !sdev->dev.driver)\n"
                "\t\treturn NULL;\n"
                "\tsdrv = to_slim_driver(sdev->dev.driver);\n"
                "\treturn slim_match(sdrv->id_table, sdev);",
            ),
            (
                "\t/* probe slave on this controller */\n"
                "\treturn device_register(&sbdev->dev);",
                "\t/* probe slave on this controller */\n"
                "\t{\n"
                "\t\tint ret = device_register(&sbdev->dev);\n"
                "\n"
                "\t\tif (ret) {\n"
                "\t\t\tmutex_lock(&ctrl->m_ctrl);\n"
                "\t\t\tlist_del_init(&sbdev->dev_list);\n"
                "\t\t\tmutex_unlock(&ctrl->m_ctrl);\n"
                "\t\t}\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
            (
                "\tINIT_LIST_HEAD(&ctrl->devs);\n"
                "\tctrl->wq = create_singlethread_workqueue(dev_name(&ctrl->dev));\n"
                "\tif (!ctrl->wq)\n"
                "\t\tgoto err_workq_failed;",
                "\tINIT_LIST_HEAD(&ctrl->list);\n"
                "\tINIT_LIST_HEAD(&ctrl->devs);\n"
                "\tctrl->wq = create_singlethread_workqueue(dev_name(&ctrl->dev));\n"
                "\tif (!ctrl->wq) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_workq_failed;\n"
                "\t}",
            ),
            (
                "\twait_for_completion(&ctrl->dev_released);\n"
                "\tlist_del(&ctrl->list);",
                "\twait_for_completion(&ctrl->dev_released);\n"
                "\tlist_del_init(&ctrl->list);",
            ),
            (
                "\tvoid *new_addrt = NULL;\n"
                "\n"
                "\tmutex_lock(&ctrl->m_ctrl);\n"
                "\t/* already assigned */",
                "\tvoid *new_addrt = NULL;\n"
                "\n"
                "\tif (!ctrl || !e_addr || !laddr || e_len != 6)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&ctrl->m_ctrl);\n"
                "\t/* already assigned */",
            ),
            (
                "\tDEFINE_SLIM_LDEST_TXN(txn_stack, mc, len, 6, rbuf, wbuf, sbdev->laddr);",
                "\tDEFINE_SLIM_LDEST_TXN(txn_stack, mc, len, 6, rbuf, wbuf,\n"
                "\t\t\t      sbdev ? sbdev->laddr : 0);",
            ),
            (
                "\t\t} else if (ret < 0 && !msg->comp) {\n"
                "\t\t\tdev_err(&ctrl->dev, \"slimbus Read error\\n\");\n"
                "\t\t\tspin_lock_irqsave(&ctrl->txn_lock, flags);\n"
                "\t\t\t/* Invalidate the transaction */\n"
                "\t\t\tctrl->txnt[txn->tid] = NULL;\n"
                "\t\t\tspin_unlock_irqrestore(&ctrl->txn_lock, flags);\n"
                "\t\t}",
                "\t\t} else if (ret < 0) {\n"
                "\t\t\tbool own_txn = false;\n"
                "\n"
                "\t\t\tdev_err(&ctrl->dev, \"slimbus Read error\\n\");\n"
                "\t\t\tspin_lock_irqsave(&ctrl->txn_lock, flags);\n"
                "\t\t\tif (ctrl->txnt[txn->tid] == txn) {\n"
                "\t\t\t\tctrl->txnt[txn->tid] = NULL;\n"
                "\t\t\t\town_txn = true;\n"
                "\t\t\t}\n"
                "\t\t\tspin_unlock_irqrestore(&ctrl->txn_lock, flags);\n"
                "\t\t\tif (ret == -ENOMEM)\n"
                "\t\t\t\town_txn = true;\n"
                "\t\t\tif (msg->comp && own_txn)\n"
                "\t\t\t\tkfree(txn);\n"
                "\t\t}",
            ),
            (
                "\tif (!rh || !ctrl)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (req == SLIM_REQ_HALF_DUP)\n"
                "\t\tnphysp *= 2;\n"
                "\tif (hsz/sizeof(u32) < nphysp)\n"
                "\t\treturn -EINVAL;",
                "\tif (!rh || !ctrl || nports <= 0 || hsz < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (req == SLIM_REQ_HALF_DUP) {\n"
                "\t\tif (nphysp > INT_MAX / 2)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tnphysp *= 2;\n"
                "\t}\n"
                "\tif ((size_t)hsz / sizeof(u32) < (size_t)nphysp)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (!ctrl || !hdl)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&ctrl->m_ctrl);\n"
                "\n"
                "\tfor (i = 0; i < nports; i++) {",
                "\tif (!ctrl || !hdl || nports < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&ctrl->m_ctrl);\n"
                "\n"
                "\tfor (i = 0; i < nports; i++) {",
            ),
            (
                "\tif (!sb || !ph || !nports || !sb->ctrl || !cfg)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tctrl = sb->ctrl;\n"
                "\tmutex_lock(&ctrl->sched.m_reconf);\n"
                "\tfor (i = 0; i < nports; i++) {\n"
                "\t\tu8 pn = SLIM_HDL_TO_PORT(ph[i]);\n"
                "\n"
                "\t\tif (ctrl->ports[pn].state == SLIM_P_CFG) {",
                "\tif (!sb || !ph || nports <= 0 || !sb->ctrl || !cfg)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tctrl = sb->ctrl;\n"
                "\tmutex_lock(&ctrl->sched.m_reconf);\n"
                "\tfor (i = 0; i < nports; i++) {\n"
                "\t\tu8 pn = SLIM_HDL_TO_PORT(ph[i]);\n"
                "\n"
                "\t\tif (pn >= ctrl->nports) {\n"
                "\t\t\tmutex_unlock(&ctrl->sched.m_reconf);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tif (ctrl->ports[pn].state == SLIM_P_CFG) {",
            ),
            (
                "\tif (la == SLIM_LA_MANAGER) {\n"
                "\t\tctrl->ports[pn].state = SLIM_P_UNCFG;",
                "\tif (la == SLIM_LA_MANAGER && pn < ctrl->nports) {\n"
                "\t\tctrl->ports[pn].state = SLIM_P_UNCFG;",
            ),
            (
                "\tstruct slim_controller *ctrl = sb->ctrl;\n"
                "\tint ret;\n"
                "\tu8 chan = SLIM_HDL_TO_CHIDX(chanh);\n"
                "\tstruct slim_ich *slc = &ctrl->chans[chan];\n"
                "\tenum slim_port_flow flow = SLIM_HDL_TO_FLOW(srch);\n"
                "\tu8 la = SLIM_HDL_TO_LA(srch);\n"
                "\tu8 pn = SLIM_HDL_TO_PORT(srch);",
                "\tstruct slim_controller *ctrl = sb->ctrl;\n"
                "\tint ret;\n"
                "\tu8 chan = SLIM_HDL_TO_CHIDX(chanh);\n"
                "\tstruct slim_ich *slc;\n"
                "\tenum slim_port_flow flow = SLIM_HDL_TO_FLOW(srch);\n"
                "\tu8 la = SLIM_HDL_TO_LA(srch);\n"
                "\tu8 pn = SLIM_HDL_TO_PORT(srch);\n"
                "\n"
                "\tif (!ctrl || chan >= ctrl->nchans)\n"
                "\t\treturn -EINVAL;\n"
                "\tslc = &ctrl->chans[chan];",
            ),
            (
                "\tstruct slim_controller *ctrl = sb->ctrl;\n"
                "\tint j;\n"
                "\tint ret = 0;\n"
                "\tu8 chan = SLIM_HDL_TO_CHIDX(chanh);\n"
                "\tstruct slim_ich *slc = &ctrl->chans[chan];\n"
                "\tvoid *new_sinkh = NULL;\n"
                "\n"
                "\tif (!sinkh || !nsink)\n"
                "\t\treturn -EINVAL;",
                "\tstruct slim_controller *ctrl = sb->ctrl;\n"
                "\tint j;\n"
                "\tint ret = 0;\n"
                "\tu8 chan = SLIM_HDL_TO_CHIDX(chanh);\n"
                "\tstruct slim_ich *slc;\n"
                "\tvoid *new_sinkh = NULL;\n"
                "\n"
                "\tif (!ctrl || !sinkh || nsink <= 0 || chan >= ctrl->nchans)\n"
                "\t\treturn -EINVAL;\n"
                "\tslc = &ctrl->chans[chan];",
            ),
            (
                "\tstruct slim_controller *ctrl = sb->ctrl;\n"
                "\tint i;\n"
                "\n"
                "\tmutex_lock(&ctrl->sched.m_reconf);",
                "\tstruct slim_controller *ctrl = sb->ctrl;\n"
                "\tint i;\n"
                "\n"
                "\tif (!ctrl || !ph || nph < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&ctrl->sched.m_reconf);",
            ),
            (
                "\tdev_dbg(&ctrl->dev, \"port xfer: num:%d\", pn);\n"
                "\treturn ctrl->port_xfer(ctrl, pn, buf, len, comp);",
                "\tif (!ctrl || !ctrl->port_xfer || pn >= ctrl->nports)\n"
                "\t\treturn -EINVAL;\n"
                "\tdev_dbg(&ctrl->dev, \"port xfer: num:%d\", pn);\n"
                "\treturn ctrl->port_xfer(ctrl, pn, buf, len, comp);",
            ),
            (
                "\tdev_dbg(&ctrl->dev, \"get status port num:%d\", pn);",
                "\tif (!ctrl || !ctrl->port_xfer_status || pn >= ctrl->nports)\n"
                "\t\treturn SLIM_P_DISCONNECT;\n"
                "\tdev_dbg(&ctrl->dev, \"get status port num:%d\", pn);",
            ),
            (
                "\t*len += 1;\n"
                "\n"
                "\t/* Insert the channel based on rootexp and seglen */",
                "\tif (*len >= ctrl->nchans)\n"
                "\t\treturn;\n"
                "\t*len += 1;\n"
                "\n"
                "\t/* Insert the channel based on rootexp and seglen */",
            ),
            (
                "\t\tif (la == SLIM_LA_MANAGER) {\n"
                "\t\t\tctrl->ports[SLIM_HDL_TO_PORT(ph)].state = SLIM_P_UNCFG;\n"
                "\t\t\tctrl->ports[SLIM_HDL_TO_PORT(ph)].ch = NULL;\n"
                "\t\t}",
                "\t\tif (la == SLIM_LA_MANAGER &&\n"
                "\t\t    SLIM_HDL_TO_PORT(ph) < ctrl->nports) {\n"
                "\t\t\tctrl->ports[SLIM_HDL_TO_PORT(ph)].state = SLIM_P_UNCFG;\n"
                "\t\t\tctrl->ports[SLIM_HDL_TO_PORT(ph)].ch = NULL;\n"
                "\t\t}",
            ),
            (
                "\tif (la == SLIM_LA_MANAGER) {\n"
                "\t\tu8 pn = SLIM_HDL_TO_PORT(ph);\n"
                "\n"
                "\t\tctrl->ports[pn].state = SLIM_P_UNCFG;",
                "\tif (la == SLIM_LA_MANAGER && SLIM_HDL_TO_PORT(ph) < ctrl->nports) {\n"
                "\t\tu8 pn = SLIM_HDL_TO_PORT(ph);\n"
                "\n"
                "\t\tctrl->ports[pn].state = SLIM_P_UNCFG;",
            ),
            (
                "\t/* covert rate to coeff-exp */\n"
                "\twhile (!done) {",
                "\t/* covert rate to coeff-exp */\n"
                "\tif (!rate)\n"
                "\t\treturn 0;\n"
                "\twhile (!done) {",
            ),
            (
                "\t/* convert coeff to coeff-exponent */\n"
                "\texp = 0;\n"
                "\twhile (!done) {",
                "\t/* convert coeff to coeff-exponent */\n"
                "\tif (!coeff)\n"
                "\t\treturn -EINVAL;\n"
                "\texp = 0;\n"
                "\twhile (!done) {",
            ),
            (
                "\tif (!ctrl || !chanh)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&ctrl->sched.m_reconf);\n"
                "\t/* start with modulo number */\n"
                "\ti = ch % ctrl->nchans;",
                "\tif (!ctrl || !chanh || !ctrl->nchans)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&ctrl->sched.m_reconf);\n"
                "\t/* start with modulo number */\n"
                "\ti = ch % ctrl->nchans;",
            ),
            (
                "\tstruct slim_controller *ctrl = sb->ctrl;\n"
                "\tu8 chan = SLIM_HDL_TO_CHIDX(chanh);\n"
                "\tstruct slim_ich *slc = &ctrl->chans[chan];\n"
                "\n"
                "\tif (!ctrl)\n"
                "\t\treturn -EINVAL;",
                "\tstruct slim_controller *ctrl = sb->ctrl;\n"
                "\tu8 chan = SLIM_HDL_TO_CHIDX(chanh);\n"
                "\tstruct slim_ich *slc;\n"
                "\n"
                "\tif (!ctrl || chan >= ctrl->nchans)\n"
                "\t\treturn -EINVAL;\n"
                "\tslc = &ctrl->chans[chan];",
            ),
            (
                "\tu8 chan = SLIM_HDL_TO_CHIDX(chanh);\n"
                "\tstruct slim_ich *slc = &sb->ctrl->chans[chan];\n"
                "\n"
                "\treturn slc->state;",
                "\tu8 chan = SLIM_HDL_TO_CHIDX(chanh);\n"
                "\n"
                "\tif (!sb->ctrl || chan >= sb->ctrl->nchans)\n"
                "\t\treturn SLIM_CH_FREE;\n"
                "\treturn sb->ctrl->chans[chan].state;",
            ),
            (
                "\tif (!ctrl || !chanh || !prop || !nchan)\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&ctrl->sched.m_reconf);\n"
                "\tfor (i = 0; i < nchan; i++) {\n"
                "\t\tu8 chan = SLIM_HDL_TO_CHIDX(chanh[i]);\n"
                "\t\tstruct slim_ich *slc = &ctrl->chans[chan];",
                "\tif (!ctrl || !chanh || !prop || !nchan || (grp && !grph))\n"
                "\t\treturn -EINVAL;\n"
                "\tmutex_lock(&ctrl->sched.m_reconf);\n"
                "\tfor (i = 0; i < nchan; i++) {\n"
                "\t\tu8 chan = SLIM_HDL_TO_CHIDX(chanh[i]);\n"
                "\t\tstruct slim_ich *slc;\n"
                "\n"
                "\t\tif (chan >= ctrl->nchans) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err_define_ch;\n"
                "\t\t}\n"
                "\t\tslc = &ctrl->chans[chan];",
            ),
            (
                "\twhile ((coeff1 < ctrl->sched.num_cc1) &&\n"
                "\t       (curexp == (int)(slc1->rootexp + expshft))) {\n"
                "\t\tif (slc1->state == SLIM_CH_PENDING_REMOVAL) {\n"
                "\t\t\tcoeff1++;\n"
                "\t\t\tslc1 = ctrl->sched.chc1[coeff1];\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
                "\twhile ((coeff1 < ctrl->sched.num_cc1) && slc1 &&\n"
                "\t       (curexp == (int)(slc1->rootexp + expshft))) {\n"
                "\t\tif (slc1->state == SLIM_CH_PENDING_REMOVAL) {\n"
                "\t\t\tcoeff1++;\n"
                "\t\t\tslc1 = (coeff1 < ctrl->sched.num_cc1) ?\n"
                "\t\t\t\tctrl->sched.chc1[coeff1] : NULL;\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
            ),
            (
                "\t\tslc1->newintr = curintr;\n"
                "\t\tcoeff1++;\n"
                "\t\tslc1 = ctrl->sched.chc1[coeff1];",
                "\t\tslc1->newintr = curintr;\n"
                "\t\tcoeff1++;\n"
                "\t\tslc1 = (coeff1 < ctrl->sched.num_cc1) ?\n"
                "\t\t\tctrl->sched.chc1[coeff1] : NULL;",
            ),
            (
                "\t\t\twhile (coeff3 < ctrl->sched.num_cc3 &&\n"
                "\t\t\t\tcurexp == (int)slc3->rootexp + expshft) {\n"
                "\t\t\t\tif (slc3->state == SLIM_CH_PENDING_REMOVAL) {\n"
                "\t\t\t\t\tcoeff3++;\n"
                "\t\t\t\t\tslc3 = ctrl->sched.chc3[coeff3];\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\t}",
                "\t\t\twhile (coeff3 < ctrl->sched.num_cc3 && slc3 &&\n"
                "\t\t\t\tcurexp == (int)slc3->rootexp + expshft) {\n"
                "\t\t\t\tif (slc3->state == SLIM_CH_PENDING_REMOVAL) {\n"
                "\t\t\t\t\tcoeff3++;\n"
                "\t\t\t\t\tslc3 = (coeff3 < ctrl->sched.num_cc3) ?\n"
                "\t\t\t\t\t\tctrl->sched.chc3[coeff3] : NULL;\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\t}",
            ),
            (
                "\t\t\t\tslc3->newintr = curintr;\n"
                "\t\t\t\tcoeff3++;\n"
                "\t\t\t\tslc3 = ctrl->sched.chc3[coeff3];",
                "\t\t\t\tslc3->newintr = curintr;\n"
                "\t\t\t\tcoeff3++;\n"
                "\t\t\t\tslc3 = (coeff3 < ctrl->sched.num_cc3) ?\n"
                "\t\t\t\t\tctrl->sched.chc3[coeff3] : NULL;",
            ),
            (
                "\t\t\t\tif (slc1->state == SLIM_CH_PENDING_REMOVAL) {\n"
                "\t\t\t\t\tcoeff1++;\n"
                "\t\t\t\t\tslc1 = ctrl->sched.chc1[coeff1];\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\t}",
                "\t\t\t\tif (slc1->state == SLIM_CH_PENDING_REMOVAL) {\n"
                "\t\t\t\t\tcoeff1++;\n"
                "\t\t\t\t\tslc1 = (coeff1 < ctrl->sched.num_cc1) ?\n"
                "\t\t\t\t\t\tctrl->sched.chc1[coeff1] : NULL;\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\t}",
            ),
            (
                "\t\t\t\tslc1->newintr = curintr * 3;\n"
                "\t\t\t\tcoeff1++;\n"
                "\t\t\t\tslc1 = ctrl->sched.chc1[coeff1];",
                "\t\t\t\tslc1->newintr = curintr * 3;\n"
                "\t\t\t\tcoeff1++;\n"
                "\t\t\t\tslc1 = (coeff1 < ctrl->sched.num_cc1) ?\n"
                "\t\t\t\t\tctrl->sched.chc1[coeff1] : NULL;",
            ),
            (
                "\tstruct slim_ich *slc = &ctrl->chans[chan];\n"
                "\n"
                "\tif (!(slc->nextgrp & SLIM_START_GRP))\n"
                "\t\treturn -EINVAL;",
                "\tstruct slim_ich *slc;\n"
                "\n"
                "\tif (!ctrl || chan >= ctrl->nchans)\n"
                "\t\treturn -EINVAL;\n"
                "\tslc = &ctrl->chans[chan];\n"
                "\n"
                "\tif (!(slc->nextgrp & SLIM_START_GRP))\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tmutex_lock(&sb->sldev_reconf);\n"
                "\tif ((bw_bps >> 3) >= ctrl->a_framer->rootfreq)",
                "\tif (!ctrl || !ctrl->a_framer || !ctrl->a_framer->rootfreq)\n"
                "\t\treturn -ENODEV;\n"
                "\tmutex_lock(&sb->sldev_reconf);\n"
                "\tif ((bw_bps >> 3) >= ctrl->a_framer->rootfreq)",
            ),
            (
                "\twhile (n-- > 0) {\n"
                "\t\tkfree(binfo[n].slim_slave->name);\n"
                "\t\tkfree(binfo[n].slim_slave);\n"
                "\t}",
                "\twhile (n-- > 0) {\n"
                "\t\tof_node_put(binfo[n].slim_slave->dev.of_node);\n"
                "\t\tkfree(binfo[n].slim_slave->name);\n"
                "\t\tkfree(binfo[n].slim_slave);\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 14. drivers/spmi/spmi-pmic-arb.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/spmi/spmi-pmic-arb.c",
        "/* COS17_R12_W6_SPMI_ARB_FIX */",
        "spmi-pmic-arb.c cmd len truncation, ppid/apid bounds, and put_device leak fixes",
        [
            (
                "\tu8 bc = len - 1;\n"
                "\tu32 cmd;\n"
                "\tint rc;\n"
                "\tu32 offset;\n"
                "\n"
                "\trc = pmic_arb->ver_ops->offset(pmic_arb, sid, addr,\n"
                "\t\t\t\t       PMIC_ARB_CHANNEL_OBS);\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;\n"
                "\n"
                "\toffset = rc;\n"
                "\tif (bc >= PMIC_ARB_MAX_TRANS_BYTES) {",
                "\t/* COS17_R12_W6_SPMI_ARB_FIX */\n"
                "\tu8 bc;\n"
                "\tu32 cmd;\n"
                "\tint rc;\n"
                "\tu32 offset;\n"
                "\n"
                "\tif (!buf || !len || len > PMIC_ARB_MAX_TRANS_BYTES) {\n"
                "\t\tdev_err(&ctrl->dev, \"pmic-arb supports 1..%d bytes per trans, but:%zu requested\",\n"
                "\t\t\tPMIC_ARB_MAX_TRANS_BYTES, len);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tbc = len - 1;\n"
                "\n"
                "\trc = pmic_arb->ver_ops->offset(pmic_arb, sid, addr,\n"
                "\t\t\t\t       PMIC_ARB_CHANNEL_OBS);\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;\n"
                "\n"
                "\toffset = rc;\n"
                "\tif (bc >= PMIC_ARB_MAX_TRANS_BYTES) {",
            ),
            (
                "\tu8 bc = len - 1;\n"
                "\tu32 cmd;\n"
                "\tint rc;\n"
                "\tu32 offset;\n"
                "\n"
                "\trc = pmic_arb->ver_ops->offset(pmic_arb, sid, addr,\n"
                "\t\t\t\t\tPMIC_ARB_CHANNEL_RW);\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;\n"
                "\n"
                "\toffset = rc;\n"
                "\tif (bc >= PMIC_ARB_MAX_TRANS_BYTES) {",
                "\tu8 bc;\n"
                "\tu32 cmd;\n"
                "\tint rc;\n"
                "\tu32 offset;\n"
                "\n"
                "\tif (!buf || !len || len > PMIC_ARB_MAX_TRANS_BYTES) {\n"
                "\t\tdev_err(&ctrl->dev, \"pmic-arb supports 1..%d bytes per trans, but:%zu requested\",\n"
                "\t\t\tPMIC_ARB_MAX_TRANS_BYTES, len);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tbc = len - 1;\n"
                "\n"
                "\trc = pmic_arb->ver_ops->offset(pmic_arb, sid, addr,\n"
                "\t\t\t\t\tPMIC_ARB_CHANNEL_RW);\n"
                "\tif (rc < 0)\n"
                "\t\treturn rc;\n"
                "\n"
                "\toffset = rc;\n"
                "\tif (bc >= PMIC_ARB_MAX_TRANS_BYTES) {",
            ),
            (
                "\tapid_valid = pmic_arb->ppid_to_apid[ppid];\n"
                "\tif (apid_valid & PMIC_ARB_APID_VALID) {\n"
                "\t\tapid = apid_valid & ~PMIC_ARB_APID_VALID;\n"
                "\t\treturn apid;\n"
                "\t}",
                "\tif (ppid >= PMIC_ARB_MAX_PPID)\n"
                "\t\treturn -EINVAL;\n"
                "\tapid_valid = pmic_arb->ppid_to_apid[ppid];\n"
                "\tif (apid_valid & PMIC_ARB_APID_VALID) {\n"
                "\t\tapid = apid_valid & ~PMIC_ARB_APID_VALID;\n"
                "\t\treturn apid;\n"
                "\t}",
            ),
            (
                "\tfor (apid = pmic_arb->last_apid; ; apid++, apidd++) {",
                "\tfor (apid = pmic_arb->last_apid; apid < PMIC_ARB_MAX_PERIPHS;\n"
                "\t     apid++, apidd++) {",
            ),
            (
                "\tapid_valid = pmic_arb->ppid_to_apid[ppid];\n"
                "\tif (!(apid_valid & PMIC_ARB_APID_VALID))\n"
                "\t\tapid_valid = pmic_arb_find_apid(pmic_arb, ppid);",
                "\tif (ppid >= PMIC_ARB_MAX_PPID)\n"
                "\t\treturn -EINVAL;\n"
                "\tapid_valid = pmic_arb->ppid_to_apid[ppid];\n"
                "\tif (!(apid_valid & PMIC_ARB_APID_VALID))\n"
                "\t\tapid_valid = pmic_arb_find_apid(pmic_arb, ppid);",
            ),
            (
                "\tfor (i = 0; ; i++, apidd++) {\n"
                "\t\toffset = pmic_arb->ver_ops->apid_map_offset(i);",
                "\tfor (i = 0; i < PMIC_ARB_MAX_PERIPHS; i++, apidd++) {\n"
                "\t\toffset = pmic_arb->ver_ops->apid_map_offset(i);",
            ),
            (
                "static int pmic_arb_ppid_to_apid_v5(struct spmi_pmic_arb *pmic_arb, u16 ppid)\n"
                "{\n"
                "\tif (!(pmic_arb->ppid_to_apid[ppid] & PMIC_ARB_APID_VALID))\n"
                "\t\treturn -ENODEV;",
                "static int pmic_arb_ppid_to_apid_v5(struct spmi_pmic_arb *pmic_arb, u16 ppid)\n"
                "{\n"
                "\tif (ppid >= PMIC_ARB_MAX_PPID)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!(pmic_arb->ppid_to_apid[ppid] & PMIC_ARB_APID_VALID))\n"
                "\t\treturn -ENODEV;",
            ),
            (
                "\tctrl = platform_get_drvdata(ctrl_pdev);\n"
                "\tif (!ctrl)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\n"
                "\tpmic_arb = spmi_controller_get_drvdata(ctrl);\n"
                "\tif (!pmic_arb) {\n"
                "\t\tpr_err(\"Missing PMIC arbiter device\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\treturn _spmi_pmic_arb_map_address(pmic_arb, spmi_address, res_out);",
                "\tctrl = platform_get_drvdata(ctrl_pdev);\n"
                "\tif (!ctrl) {\n"
                "\t\tput_device(&ctrl_pdev->dev);\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\t}\n"
                "\n"
                "\tpmic_arb = spmi_controller_get_drvdata(ctrl);\n"
                "\tif (!pmic_arb) {\n"
                "\t\tpr_err(\"Missing PMIC arbiter device\\n\");\n"
                "\t\tput_device(&ctrl_pdev->dev);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\t{\n"
                "\t\tint rc = _spmi_pmic_arb_map_address(pmic_arb, spmi_address,\n"
                "\t\t\t\t\t\t    res_out);\n"
                "\n"
                "\t\tput_device(&ctrl_pdev->dev);\n"
                "\t\treturn rc;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 15. drivers/spmi/spmi.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/spmi/spmi.c",
        "/* COS17_R12_W6_SPMI_CORE_FIX */",
        "spmi.c ctrl->nr IDA release bug and of_node refcount pairing",
        [
            (
                "\tstruct spmi_device *sdev = to_spmi_device(dev);\n"
                "\tkfree(sdev);",
                "\t/* COS17_R12_W6_SPMI_CORE_FIX */\n"
                "\tstruct spmi_device *sdev = to_spmi_device(dev);\n"
                "\n"
                "\tof_node_put(sdev->dev.of_node);\n"
                "\tkfree(sdev);",
            ),
            (
                "\tstruct spmi_controller *ctrl = to_spmi_controller(dev);\n"
                "\tida_simple_remove(&ctrl_ida, ctrl->nr);\n"
                "\tkfree(ctrl);",
                "\tstruct spmi_controller *ctrl = to_spmi_controller(dev);\n"
                "\n"
                "\tif (ctrl->nr >= 0)\n"
                "\t\tida_simple_remove(&ctrl_ida, ctrl->nr);\n"
                "\tkfree(ctrl);",
            ),
            (
                "\tspmi_controller_set_drvdata(ctrl, &ctrl[1]);\n"
                "\n"
                "\tid = ida_simple_get(&ctrl_ida, 0, 0, GFP_KERNEL);",
                "\tspmi_controller_set_drvdata(ctrl, &ctrl[1]);\n"
                "\tctrl->nr = -1;\n"
                "\n"
                "\tid = ida_simple_get(&ctrl_ida, 0, 0, GFP_KERNEL);",
            ),
            (
                "\t\tsdev->dev.of_node = node;",
                "\t\tsdev->dev.of_node = of_node_get(node);",
            ),
        ],
    )

    # =========================================================================
    # 16. drivers/i2c/busses/i2c-msm-geni.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/i2c/busses/i2c-msm-geni.c",
        "/* COS17_R12_W6_I2C_GENI_FIX */",
        "i2c-msm-geni.c pending_cancel return, DMA leak/UAF, flags, PTR_ERR(NULL), pm_runtime",
        [
            (
                "\tGENI_SE_ERR(gi2c->ipcl, true, gi2c->dev,\n"
                "\t\t\t\"%s: Pending Cancel done\\n\", __func__);\n"
                "\treturn timeout;",
                "\t/* COS17_R12_W6_I2C_GENI_FIX */\n"
                "\tGENI_SE_ERR(gi2c->ipcl, true, gi2c->dev,\n"
                "\t\t\t\"%s: Pending Cancel done\\n\", __func__);\n"
                "\treturn (gi2c->se_mode == GSI_ONLY || timeout) ? 0 : -ETIMEDOUT;",
            ),
            (
                "\t\t\tdma_release_channel(gi2c->tx_c);\n"
                "\t\t\treturn -EIO;",
                "\t\t\tdma_release_channel(gi2c->tx_c);\n"
                "\t\t\tgi2c->tx_c = NULL;\n"
                "\t\t\treturn -EIO;",
            ),
            (
                "\t\t\t\t\tGENI_SE_ERR(gi2c->ipcl, true, gi2c->dev,\n"
                "\t\t\t\t\t\t\"Channel cancel failed\\n\");\n"
                "\t\t\t\t\tgoto geni_i2c_gsi_xfer_out;",
                "\t\t\t\t\tGENI_SE_ERR(gi2c->ipcl, true, gi2c->dev,\n"
                "\t\t\t\t\t\t\"Channel cancel failed\\n\");\n"
                "\t\t\t\t\tgoto geni_i2c_gsi_cancel_pending;",
            ),
            (
                "\tgi2c->err = 0;\n"
                "\tatomic_set(&gi2c->is_xfer_in_progress, 1);",
                "\tif (!msgs || num <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tgi2c->err = 0;\n"
                "\tatomic_set(&gi2c->is_xfer_in_progress, 1);",
            ),
            (
                "\t\t\t\tif (gi2c->is_i2c_rtl_based) {\n"
                "\t\t\t\t\tgi2c->prev_cancel_pending = true;\n"
                "\t\t\t\t\tgoto geni_i2c_txn_ret;\n"
                "\t\t\t\t}",
                "\t\t\t\tif (gi2c->is_i2c_rtl_based) {\n"
                "\t\t\t\t\tgi2c->prev_cancel_pending = true;\n"
                "\t\t\t\t\tif (mode == SE_DMA) {\n"
                "\t\t\t\t\t\tgeni_se_rx_dma_unprep(gi2c->wrapper_dev,\n"
                "\t\t\t\t\t\t\trx_dma, msgs[i].len);\n"
                "\t\t\t\t\t\tgeni_se_tx_dma_unprep(gi2c->wrapper_dev,\n"
                "\t\t\t\t\t\t\ttx_dma, msgs[i].len);\n"
                "\t\t\t\t\t\ti2c_put_dma_safe_msg_buf(dma_buf,\n"
                "\t\t\t\t\t\t\t&msgs[i], false);\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tgoto geni_i2c_txn_ret;\n"
                "\t\t\t\t}",
            ),
            (
                "\t\t\t\tif (msgs[i].flags != I2C_M_RD)",
                "\t\t\t\tif (!(msgs[i].flags & I2C_M_RD))",
            ),
            (
                "\tif (IS_ERR_OR_NULL(wrapper_ph_node)) {\n"
                "\t\tret = PTR_ERR(wrapper_ph_node);\n"
                "\t\tdev_err(&pdev->dev, \"No wrapper core defined\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\twrapper_pdev = of_find_device_by_node(wrapper_ph_node);\n"
                "\tof_node_put(wrapper_ph_node);\n"
                "\tif (IS_ERR_OR_NULL(wrapper_pdev)) {\n"
                "\t\tret = PTR_ERR(wrapper_pdev);\n"
                "\t\tdev_err(&pdev->dev, \"Cannot retrieve wrapper device\\n\");\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tif (IS_ERR_OR_NULL(wrapper_ph_node)) {\n"
                "\t\tret = IS_ERR(wrapper_ph_node) ? PTR_ERR(wrapper_ph_node) : -ENODEV;\n"
                "\t\tdev_err(&pdev->dev, \"No wrapper core defined\\n\");\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\twrapper_pdev = of_find_device_by_node(wrapper_ph_node);\n"
                "\tof_node_put(wrapper_ph_node);\n"
                "\tif (IS_ERR_OR_NULL(wrapper_pdev)) {\n"
                "\t\tret = IS_ERR(wrapper_pdev) ? PTR_ERR(wrapper_pdev) : -ENODEV;\n"
                "\t\tdev_err(&pdev->dev, \"Cannot retrieve wrapper device\\n\");\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(gi2c->i2c_rsc.geni_pinctrl)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No pinctrl config specified\\n\");\n"
                "\t\t\tret = PTR_ERR(gi2c->i2c_rsc.geni_pinctrl);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tgi2c->i2c_rsc.geni_gpio_active =\n"
                "\t\t\tpinctrl_lookup_state(gi2c->i2c_rsc.geni_pinctrl,\n"
                "\t\t\t\t\t\t\tPINCTRL_DEFAULT);\n"
                "\t\tif (IS_ERR_OR_NULL(gi2c->i2c_rsc.geni_gpio_active)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No default config specified\\n\");\n"
                "\t\t\tret = PTR_ERR(gi2c->i2c_rsc.geni_gpio_active);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tgi2c->i2c_rsc.geni_gpio_sleep =\n"
                "\t\t\tpinctrl_lookup_state(gi2c->i2c_rsc.geni_pinctrl,\n"
                "\t\t\t\t\t\t\tPINCTRL_SLEEP);\n"
                "\t\tif (IS_ERR_OR_NULL(gi2c->i2c_rsc.geni_gpio_sleep)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No sleep config specified\\n\");\n"
                "\t\t\tret = PTR_ERR(gi2c->i2c_rsc.geni_gpio_sleep);\n"
                "\t\t\treturn ret;\n"
                "\t\t}",
                "\t\tif (IS_ERR_OR_NULL(gi2c->i2c_rsc.geni_pinctrl)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No pinctrl config specified\\n\");\n"
                "\t\t\tret = IS_ERR(gi2c->i2c_rsc.geni_pinctrl) ?\n"
                "\t\t\t      PTR_ERR(gi2c->i2c_rsc.geni_pinctrl) : -ENODEV;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tgi2c->i2c_rsc.geni_gpio_active =\n"
                "\t\t\tpinctrl_lookup_state(gi2c->i2c_rsc.geni_pinctrl,\n"
                "\t\t\t\t\t\t\tPINCTRL_DEFAULT);\n"
                "\t\tif (IS_ERR_OR_NULL(gi2c->i2c_rsc.geni_gpio_active)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No default config specified\\n\");\n"
                "\t\t\tret = IS_ERR(gi2c->i2c_rsc.geni_gpio_active) ?\n"
                "\t\t\t      PTR_ERR(gi2c->i2c_rsc.geni_gpio_active) : -ENODEV;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tgi2c->i2c_rsc.geni_gpio_sleep =\n"
                "\t\t\tpinctrl_lookup_state(gi2c->i2c_rsc.geni_pinctrl,\n"
                "\t\t\t\t\t\t\tPINCTRL_SLEEP);\n"
                "\t\tif (IS_ERR_OR_NULL(gi2c->i2c_rsc.geni_gpio_sleep)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No sleep config specified\\n\");\n"
                "\t\t\tret = IS_ERR(gi2c->i2c_rsc.geni_gpio_sleep) ?\n"
                "\t\t\t      PTR_ERR(gi2c->i2c_rsc.geni_gpio_sleep) : -ENODEV;\n"
                "\t\t\treturn ret;\n"
                "\t\t}",
            ),
            (
                "\tif (ret) {\n"
                "\t\tdev_err(gi2c->dev, \"Add adapter failed, ret=%d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tif (ret) {\n"
                "\t\tdev_err(gi2c->dev, \"Add adapter failed, ret=%d\\n\", ret);\n"
                "\t\tpm_runtime_disable(gi2c->dev);\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 17. drivers/spi/spi-msm-geni.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/spi/spi-msm-geni.c",
        "/* COS17_R12_W6_SPI_GENI_FIX */",
        "spi-msm-geni.c fifo_depth init order, div0, DMA unmap/cleanup, PTR_ERR(NULL), sysfs fixes",
        [
            (
                "\tif (geni_mas)\n"
                "\t\tret = scnprintf(buf, sizeof(int), \"%d\\n\",\n"
                "\t\t\t\tgeni_mas->slave_state);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static ssize_t spi_slave_state_store(struct device *dev,\n"
                "\t\t\tstruct device_attribute *attr,\n"
                "\t\t\tconst char *buf, size_t count)\n"
                "{\n"
                "\treturn 1;\n"
                "}",
                "\t/* COS17_R12_W6_SPI_GENI_FIX */\n"
                "\tif (geni_mas)\n"
                "\t\tret = scnprintf(buf, PAGE_SIZE, \"%d\\n\",\n"
                "\t\t\t\tgeni_mas->slave_state);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static ssize_t spi_slave_state_store(struct device *dev,\n"
                "\t\t\tstruct device_attribute *attr,\n"
                "\t\t\tconst char *buf, size_t count)\n"
                "{\n"
                "\treturn count;\n"
                "}",
            ),
            (
                "\t*clk_div = DIV_ROUND_UP(sclk_freq,  (mas->oversampling*speed_hz));",
                "\tif (!speed_hz || !mas->oversampling)\n"
                "\t\treturn -EINVAL;\n"
                "\t*clk_div = DIV_ROUND_UP(sclk_freq,  (mas->oversampling*speed_hz));",
            ),
            (
                "\tif (!(mas->cur_word_len % MIN_WORD_LEN)) {\n"
                "\t\trx_len = ((xfer->len << 3) / mas->cur_word_len);",
                "\tif (!mas->cur_word_len)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!(mas->cur_word_len % MIN_WORD_LEN)) {\n"
                "\t\trx_len = ((xfer->len << 3) / mas->cur_word_len);",
            ),
            (
                "\t\t\tif (ret) {\n"
                "\t\t\t\tGENI_SE_ERR(mas->ipc, true, mas->dev,\n"
                "\t\t\t\t\"%s: Mapping Rx buffer %d\\n\", __func__, ret);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\tif (xfer->tx_buf) {\n"
                "\t\t\tret = geni_se_iommu_map_buf(mas->wrapper_dev,\n"
                "\t\t\t\t\t\t&xfer->tx_dma,\n"
                "\t\t\t\t\t\t(void *)xfer->tx_buf,\n"
                "\t\t\t\t\t\txfer->len, DMA_TO_DEVICE);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tGENI_SE_ERR(mas->ipc, true, mas->dev,\n"
                "\t\t\t\t\"%s: Mapping Tx buffer %d\\n\", __func__, ret);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}",
                "\t\t\tif (ret) {\n"
                "\t\t\t\tGENI_SE_ERR(mas->ipc, true, mas->dev,\n"
                "\t\t\t\t\"%s: Mapping Rx buffer %d\\n\", __func__, ret);\n"
                "\t\t\t\txfer->rx_dma = 0;\n"
                "\t\t\t\tgoto err_unmap;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\tif (xfer->tx_buf) {\n"
                "\t\t\tret = geni_se_iommu_map_buf(mas->wrapper_dev,\n"
                "\t\t\t\t\t\t&xfer->tx_dma,\n"
                "\t\t\t\t\t\t(void *)xfer->tx_buf,\n"
                "\t\t\t\t\t\txfer->len, DMA_TO_DEVICE);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tGENI_SE_ERR(mas->ipc, true, mas->dev,\n"
                "\t\t\t\t\"%s: Mapping Tx buffer %d\\n\", __func__, ret);\n"
                "\t\t\t\tif (xfer->rx_buf && xfer->rx_dma)\n"
                "\t\t\t\t\tgeni_se_iommu_unmap_buf(mas->wrapper_dev,\n"
                "\t\t\t\t\t\t&xfer->rx_dma, xfer->len,\n"
                "\t\t\t\t\t\tDMA_FROM_DEVICE);\n"
                "\t\t\t\txfer->rx_dma = 0;\n"
                "\t\t\t\txfer->tx_dma = 0;\n"
                "\t\t\t\tgoto err_unmap;\n"
                "\t\t\t}",
            ),
            (
                "\t\t}\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void spi_geni_unmap_buf(struct spi_geni_master *mas,\n"
                "\t\t\t\tstruct spi_message *msg)\n"
                "{\n"
                "\tstruct spi_transfer *xfer;\n"
                "\n"
                "\tlist_for_each_entry(xfer, &msg->transfers, transfer_list) {\n"
                "\t\tif (xfer->rx_buf)\n"
                "\t\t\tgeni_se_iommu_unmap_buf(mas->wrapper_dev, &xfer->rx_dma,\n"
                "\t\t\t\t\t\txfer->len, DMA_FROM_DEVICE);\n"
                "\t\tif (xfer->tx_buf)\n"
                "\t\t\tgeni_se_iommu_unmap_buf(mas->wrapper_dev, &xfer->tx_dma,\n"
                "\t\t\t\t\t\txfer->len, DMA_TO_DEVICE);\n"
                "\t}\n"
                "}\n",
                "\t\t}\n"
                "\t}\n"
                "\treturn 0;\n"
                "err_unmap:\n"
                "\tlist_for_each_entry_continue_reverse(xfer, &msg->transfers, transfer_list) {\n"
                "\t\tif (xfer->rx_buf && xfer->rx_dma) {\n"
                "\t\t\tgeni_se_iommu_unmap_buf(mas->wrapper_dev,\n"
                "\t\t\t\t&xfer->rx_dma, xfer->len, DMA_FROM_DEVICE);\n"
                "\t\t\txfer->rx_dma = 0;\n"
                "\t\t}\n"
                "\t\tif (xfer->tx_buf && xfer->tx_dma) {\n"
                "\t\t\tgeni_se_iommu_unmap_buf(mas->wrapper_dev,\n"
                "\t\t\t\t&xfer->tx_dma, xfer->len, DMA_TO_DEVICE);\n"
                "\t\t\txfer->tx_dma = 0;\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static void spi_geni_unmap_buf(struct spi_geni_master *mas,\n"
                "\t\t\t\tstruct spi_message *msg)\n"
                "{\n"
                "\tstruct spi_transfer *xfer;\n"
                "\n"
                "\tlist_for_each_entry(xfer, &msg->transfers, transfer_list) {\n"
                "\t\tif (xfer->rx_buf && xfer->rx_dma) {\n"
                "\t\t\tgeni_se_iommu_unmap_buf(mas->wrapper_dev, &xfer->rx_dma,\n"
                "\t\t\t\t\t\txfer->len, DMA_FROM_DEVICE);\n"
                "\t\t\txfer->rx_dma = 0;\n"
                "\t\t}\n"
                "\t\tif (xfer->tx_buf && xfer->tx_dma) {\n"
                "\t\t\tgeni_se_iommu_unmap_buf(mas->wrapper_dev, &xfer->tx_dma,\n"
                "\t\t\t\t\t\txfer->len, DMA_TO_DEVICE);\n"
                "\t\t\txfer->tx_dma = 0;\n"
                "\t\t}\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\tgeni_se_init(mas->base, 0x0, (mas->tx_fifo_depth - 2));\n"
                "\tmas->tx_fifo_depth = get_tx_fifo_depth(mas->base);\n"
                "\tmas->rx_fifo_depth = get_rx_fifo_depth(mas->base);\n"
                "\tmas->tx_fifo_width = get_tx_fifo_width(mas->base);",
                "\tmas->tx_fifo_depth = get_tx_fifo_depth(mas->base);\n"
                "\tmas->rx_fifo_depth = get_rx_fifo_depth(mas->base);\n"
                "\tmas->tx_fifo_width = get_tx_fifo_width(mas->base);\n"
                "\tif (mas->tx_fifo_depth > 2)\n"
                "\t\tgeni_se_init(mas->base, 0x0, (mas->tx_fifo_depth - 2));\n"
                "\telse\n"
                "\t\tgeni_se_init(mas->base, 0x0, 0);",
            ),
            (
                "\t\t\tdma_release_channel(mas->tx);\n"
                "\t\t\tgoto setup_ipc;",
                "\t\t\tdma_release_channel(mas->tx);\n"
                "\t\t\tmas->tx = NULL;\n"
                "\t\t\tmas->rx = NULL;\n"
                "\t\t\tgoto setup_ipc;",
            ),
            (
                "setup_ipc:\n"
                "\tmas->ipc = ipc_log_context_create(4, dev_name(mas->dev), 0);",
                "setup_ipc:\n"
                "\tif (!mas->ipc)\n"
                "\t\tmas->ipc = ipc_log_context_create(4, dev_name(mas->dev), 0);",
            ),
            (
                "\tu32 max_speed = spi->cur_msg->spi->max_speed_hz;",
                "\tu32 max_speed = (spi->cur_msg && spi->cur_msg->spi) ?\n"
                "\t\t\tspi->cur_msg->spi->max_speed_hz : 0;",
            ),
            (
                "\tif (!(mas->cur_word_len % MIN_WORD_LEN)) {\n"
                "\t\ttrans_len =",
                "\tif (!mas->cur_word_len)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!(mas->cur_word_len % MIN_WORD_LEN)) {\n"
                "\t\ttrans_len =",
            ),
            (
                "\t\t\tif (ret) {\n"
                "\t\t\t\tGENI_SE_ERR(mas->ipc, true, mas->dev,\n"
                "\t\t\t\t\t\"Failed to setup tx dma %d\\n\", ret);\n"
                "\t\t\t\txfer->tx_dma = 0;\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}",
                "\t\t\tif (ret) {\n"
                "\t\t\t\tGENI_SE_ERR(mas->ipc, true, mas->dev,\n"
                "\t\t\t\t\t\"Failed to setup tx dma %d\\n\", ret);\n"
                "\t\t\t\txfer->tx_dma = 0;\n"
                "\t\t\t\tif ((m_cmd & SPI_RX_ONLY) && xfer->rx_dma) {\n"
                "\t\t\t\t\tgeni_se_rx_dma_unprep(mas->wrapper_dev,\n"
                "\t\t\t\t\t\txfer->rx_dma, xfer->len);\n"
                "\t\t\t\t\txfer->rx_dma = 0;\n"
                "\t\t\t\t}\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}",
            ),
            (
                "\tif (mas->use_fixed_timeout)\n"
                "\t\txfer_timeout = msecs_to_jiffies(SPI_XFER_TIMEOUT_MS);",
                "\tif (mas->use_fixed_timeout || !xfer->speed_hz)\n"
                "\t\txfer_timeout = msecs_to_jiffies(SPI_XFER_TIMEOUT_MS);",
            ),
            (
                "\tif (!mas->cur_xfer)\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n"
                "\t * For non-byte aligned bits-per-word values:",
                "\tif (!mas->cur_xfer || !mas->cur_xfer->tx_buf || !mas->cur_word_len)\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n"
                "\t * For non-byte aligned bits-per-word values:",
            ),
            (
                "\tif (!mas->cur_xfer)\n"
                "\t\treturn;\n"
                "\n"
                "\trx_buf = mas->cur_xfer->rx_buf;\n"
                "\trx_wc = (rx_fifo_status & RX_FIFO_WC_MSK);\n"
                "\tif (rx_fifo_status & RX_LAST) {\n"
                "\t\tint rx_last_byte_valid =\n"
                "\t\t\t(rx_fifo_status & RX_LAST_BYTE_VALID_MSK)\n"
                "\t\t\t\t\t>> RX_LAST_BYTE_VALID_SHFT;\n"
                "\t\tif (rx_last_byte_valid && (rx_last_byte_valid < 4)) {\n"
                "\t\t\trx_wc -= 1;\n"
                "\t\t\trx_bytes += rx_last_byte_valid;\n"
                "\t\t}\n"
                "\t}",
                "\tif (!mas->cur_xfer || !mas->cur_xfer->rx_buf || !mas->cur_word_len)\n"
                "\t\treturn;\n"
                "\n"
                "\trx_buf = mas->cur_xfer->rx_buf;\n"
                "\trx_wc = (rx_fifo_status & RX_FIFO_WC_MSK);\n"
                "\tif (rx_fifo_status & RX_LAST) {\n"
                "\t\tint rx_last_byte_valid =\n"
                "\t\t\t(rx_fifo_status & RX_LAST_BYTE_VALID_MSK)\n"
                "\t\t\t\t\t>> RX_LAST_BYTE_VALID_SHFT;\n"
                "\t\tif (rx_wc && rx_last_byte_valid && (rx_last_byte_valid < 4)) {\n"
                "\t\t\trx_wc -= 1;\n"
                "\t\t\trx_bytes += rx_last_byte_valid;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tif (IS_ERR_OR_NULL(wrapper_ph_node)) {\n"
                "\t\tret = PTR_ERR(wrapper_ph_node);\n"
                "\t\tdev_err(&pdev->dev, \"No wrapper core defined\\n\");\n"
                "\t\tgoto spi_geni_probe_err;\n"
                "\t}\n"
                "\twrapper_pdev = of_find_device_by_node(wrapper_ph_node);\n"
                "\tof_node_put(wrapper_ph_node);\n"
                "\tif (IS_ERR_OR_NULL(wrapper_pdev)) {\n"
                "\t\tret = PTR_ERR(wrapper_pdev);\n"
                "\t\tdev_err(&pdev->dev, \"Cannot retrieve wrapper device\\n\");\n"
                "\t\tgoto spi_geni_probe_err;\n"
                "\t}",
                "\tif (IS_ERR_OR_NULL(wrapper_ph_node)) {\n"
                "\t\tret = IS_ERR(wrapper_ph_node) ? PTR_ERR(wrapper_ph_node) : -ENODEV;\n"
                "\t\tdev_err(&pdev->dev, \"No wrapper core defined\\n\");\n"
                "\t\tgoto spi_geni_probe_err;\n"
                "\t}\n"
                "\twrapper_pdev = of_find_device_by_node(wrapper_ph_node);\n"
                "\tof_node_put(wrapper_ph_node);\n"
                "\tif (IS_ERR_OR_NULL(wrapper_pdev)) {\n"
                "\t\tret = IS_ERR(wrapper_pdev) ? PTR_ERR(wrapper_pdev) : -ENODEV;\n"
                "\t\tdev_err(&pdev->dev, \"Cannot retrieve wrapper device\\n\");\n"
                "\t\tgoto spi_geni_probe_err;\n"
                "\t}",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(rsc->geni_pinctrl)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No pinctrl config specified!\\n\");\n"
                "\t\t\tret = PTR_ERR(rsc->geni_pinctrl);\n"
                "\t\t\tgoto spi_geni_probe_err;\n"
                "\t\t}\n"
                "\n"
                "\t\trsc->geni_gpio_active = pinctrl_lookup_state(rsc->geni_pinctrl,\n"
                "\t\t\t\t\t\t\tPINCTRL_DEFAULT);\n"
                "\t\tif (IS_ERR_OR_NULL(rsc->geni_gpio_active)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No default config specified!\\n\");\n"
                "\t\t\tret = PTR_ERR(rsc->geni_gpio_active);\n"
                "\t\t\tgoto spi_geni_probe_err;\n"
                "\t\t}\n"
                "\n"
                "\t\trsc->geni_gpio_sleep = pinctrl_lookup_state(rsc->geni_pinctrl,\n"
                "\t\t\t\t\t\t\tPINCTRL_SLEEP);\n"
                "\t\tif (IS_ERR_OR_NULL(rsc->geni_gpio_sleep)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No sleep config specified!\\n\");\n"
                "\t\t\tret = PTR_ERR(rsc->geni_gpio_sleep);\n"
                "\t\t\tgoto spi_geni_probe_err;\n"
                "\t\t}",
                "\t\tif (IS_ERR_OR_NULL(rsc->geni_pinctrl)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No pinctrl config specified!\\n\");\n"
                "\t\t\tret = IS_ERR(rsc->geni_pinctrl) ?\n"
                "\t\t\t      PTR_ERR(rsc->geni_pinctrl) : -ENODEV;\n"
                "\t\t\tgoto spi_geni_probe_err;\n"
                "\t\t}\n"
                "\n"
                "\t\trsc->geni_gpio_active = pinctrl_lookup_state(rsc->geni_pinctrl,\n"
                "\t\t\t\t\t\t\tPINCTRL_DEFAULT);\n"
                "\t\tif (IS_ERR_OR_NULL(rsc->geni_gpio_active)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No default config specified!\\n\");\n"
                "\t\t\tret = IS_ERR(rsc->geni_gpio_active) ?\n"
                "\t\t\t      PTR_ERR(rsc->geni_gpio_active) : -ENODEV;\n"
                "\t\t\tgoto spi_geni_probe_err;\n"
                "\t\t}\n"
                "\n"
                "\t\trsc->geni_gpio_sleep = pinctrl_lookup_state(rsc->geni_pinctrl,\n"
                "\t\t\t\t\t\t\tPINCTRL_SLEEP);\n"
                "\t\tif (IS_ERR_OR_NULL(rsc->geni_gpio_sleep)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No sleep config specified!\\n\");\n"
                "\t\t\tret = IS_ERR(rsc->geni_gpio_sleep) ?\n"
                "\t\t\t      PTR_ERR(rsc->geni_gpio_sleep) : -ENODEV;\n"
                "\t\t\tgoto spi_geni_probe_err;\n"
                "\t\t}",
            ),
            (
                "\t\tif (geni_mas->irq < 0) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Err getting IRQ\\n\");\n"
                "\t\t\tret = geni_mas->irq;\n"
                "\t\t\tgoto spi_geni_probe_unmap;\n"
                "\t\t}\n"
                "\n"
                "\t\tirq_set_status_flags(geni_mas->irq, IRQ_NOAUTOEN);\n"
                "\t\tret = devm_request_irq(&pdev->dev, geni_mas->irq,\n"
                "\t\t\tgeni_spi_irq, IRQF_TRIGGER_HIGH, \"spi_geni\", geni_mas);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Request_irq failed:%d: err:%d\\n\",\n"
                "\t\t\t\t\t   geni_mas->irq, ret);\n"
                "\t\t\tgoto spi_geni_probe_unmap;\n"
                "\t\t}",
                "\t\tif (geni_mas->irq < 0) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Err getting IRQ\\n\");\n"
                "\t\t\tret = geni_mas->irq;\n"
                "\t\t\tgoto spi_geni_probe_err;\n"
                "\t\t}\n"
                "\n"
                "\t\tirq_set_status_flags(geni_mas->irq, IRQ_NOAUTOEN);\n"
                "\t\tret = devm_request_irq(&pdev->dev, geni_mas->irq,\n"
                "\t\t\tgeni_spi_irq, IRQF_TRIGGER_HIGH, \"spi_geni\", geni_mas);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Request_irq failed:%d: err:%d\\n\",\n"
                "\t\t\t\t\t   geni_mas->irq, ret);\n"
                "\t\t\tgoto spi_geni_probe_err;\n"
                "\t\t}",
            ),
            (
                "\tret = spi_register_master(spi);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"Failed to register SPI master\\n\");\n"
                "\t\tgoto spi_geni_probe_unmap;\n"
                "\t}",
                "\tret = spi_register_master(spi);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"Failed to register SPI master\\n\");\n"
                "\t\tpm_runtime_disable(&pdev->dev);\n"
                "\t\tgoto spi_geni_probe_unmap;\n"
                "\t}",
            ),
            (
                "\tsysfs_remove_file(&pdev->dev.kobj, &dev_attr_spi_slave_state.attr);\n"
                "\tse_geni_resources_off(&geni_mas->spi_rsc);\n"
                "\tspi_unregister_master(master);\n"
                "\tpm_runtime_put_noidle(&pdev->dev);\n"
                "\tpm_runtime_disable(&pdev->dev);",
                "\tspi_master_get(master);\n"
                "\tsysfs_remove_file(&pdev->dev.kobj, &dev_attr_spi_slave_state.attr);\n"
                "\tspi_unregister_master(master);\n"
                "\tpm_runtime_put_noidle(&pdev->dev);\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\tif (!IS_ERR_OR_NULL(geni_mas->tx)) {\n"
                "\t\tdma_release_channel(geni_mas->tx);\n"
                "\t\tgeni_mas->tx = NULL;\n"
                "\t}\n"
                "\tif (!IS_ERR_OR_NULL(geni_mas->rx)) {\n"
                "\t\tdma_release_channel(geni_mas->rx);\n"
                "\t\tgeni_mas->rx = NULL;\n"
                "\t}\n"
                "\tif (geni_mas->ipc) {\n"
                "\t\tipc_log_context_destroy(geni_mas->ipc);\n"
                "\t\tgeni_mas->ipc = NULL;\n"
                "\t}\n"
                "\tse_geni_resources_off(&geni_mas->spi_rsc);\n"
                "\tspi_master_put(master);",
            ),
        ],
    )

    # =========================================================================
    # 18. drivers/tty/serial/msm_geni_serial.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/tty/serial/msm_geni_serial.c",
        "/* COS17_R12_W6_SERIAL_GENI_FIX */",
        "msm_geni_serial.c rx_fifo 8B heap overflow, DMA/FIFO clamps, wakeup NULL, PTR_ERR(NULL), sysfs",
        [
            (
                "\tunsigned int rx_fifo_depth;\n",
                "\tunsigned int rx_fifo_depth;\n"
                "\tunsigned int rx_fifo_alloc_depth;\n",
            ),
            (
                "\treturn scnprintf(buf, sizeof(int), \"%d\\n\", port->loopback);",
                "\t/* COS17_R12_W6_SERIAL_GENI_FIX */\n"
                "\treturn scnprintf(buf, PAGE_SIZE, \"%d\\n\", port->loopback);",
            ),
            (
                "\tlen = min(size, DATA_BYTES_PER_LINE);",
                "\tif (!ipc_ctx || !string || size <= 0)\n"
                "\t\treturn;\n"
                "\tlen = min(size, DATA_BYTES_PER_LINE);",
            ),
            (
                "\ttport = &uport->state->port;\n"
                "\tfor (i = 0; i < rx_fifo_wc; i++) {",
                "\tif (!msm_port->rx_fifo || !uport->state)\n"
                "\t\treturn 0;\n"
                "\ttport = &uport->state->port;\n"
                "\tfor (i = 0; i < rx_fifo_wc; i++) {",
            ),
            (
                "\t\t\tif (rx_last && rx_last_byte_valid)\n"
                "\t\t\t\tbytes = rx_last_byte_valid;",
                "\t\t\tif (rx_last && rx_last_byte_valid && rx_last_byte_valid < 4)\n"
                "\t\t\t\tbytes = rx_last_byte_valid;",
            ),
            (
                "\trx_bytes = (msm_port->tx_fifo_width * (rx_fifo_wc - 1)) >> 3;\n"
                "\trx_bytes += ((rx_last && rx_last_byte_valid) ?\n"
                "\t\t\trx_last_byte_valid : msm_port->tx_fifo_width >> 3);\n"
                "\n"
                "\ttport = &uport->state->port;\n"
                "\tioread32_rep((uport->membase + SE_GENI_RX_FIFOn), msm_port->rx_fifo,\n"
                "\t\t\t\t\t\t\t\trx_fifo_wc);",
                "\tif (!rx_fifo_wc || !msm_port->rx_fifo ||\n"
                "\t    !msm_port->rx_fifo_alloc_depth || !uport->state)\n"
                "\t\treturn 0;\n"
                "\trx_fifo_wc = min_t(unsigned int, rx_fifo_wc,\n"
                "\t\t\t   msm_port->rx_fifo_alloc_depth);\n"
                "\trx_bytes = (msm_port->tx_fifo_width * (rx_fifo_wc - 1)) >> 3;\n"
                "\trx_bytes += ((rx_last && rx_last_byte_valid &&\n"
                "\t\t      rx_last_byte_valid <= (msm_port->tx_fifo_width >> 3)) ?\n"
                "\t\t\trx_last_byte_valid : msm_port->tx_fifo_width >> 3);\n"
                "\n"
                "\ttport = &uport->state->port;\n"
                "\tioread32_rep((uport->membase + SE_GENI_RX_FIFOn), msm_port->rx_fifo,\n"
                "\t\t\t\t\t\t\t\trx_fifo_wc);",
            ),
            (
                "\trx_bytes = geni_read_reg_nolog(uport->membase, SE_DMA_RX_LEN_IN);\n"
                "\tif (unlikely(!rx_bytes)) {\n"
                "\t\tIPC_LOG_MSG(msm_port->ipc_log_rx, \"%s: Size %d\\n\",\n"
                "\t\t\t\t\t__func__, rx_bytes);\n"
                "\t\tgoto exit_handle_dma_rx;\n"
                "\t}",
                "\trx_bytes = geni_read_reg_nolog(uport->membase, SE_DMA_RX_LEN_IN);\n"
                "\tif (unlikely(!rx_bytes || rx_bytes > DMA_RX_BUF_SIZE)) {\n"
                "\t\tIPC_LOG_MSG(msm_port->ipc_log_rx, \"%s: Size %d\\n\",\n"
                "\t\t\t\t\t__func__, rx_bytes);\n"
                "\t\tif (rx_bytes > DMA_RX_BUF_SIZE)\n"
                "\t\t\trx_bytes = DMA_RX_BUF_SIZE;\n"
                "\t\telse\n"
                "\t\t\tgoto exit_handle_dma_rx;\n"
                "\t}",
            ),
            (
                "\tif (port->wakeup_byte && (port->edge_count == 2)) {\n"
                "\t\ttty = uport->state->port.tty;\n"
                "\t\ttty_insert_flip_char(tty->port, port->wakeup_byte, TTY_NORMAL);\n"
                "\t\tIPC_LOG_MSG(port->ipc_log_rx, \"%s: Inject 0x%x\\n\",\n"
                "\t\t\t\t\t__func__, port->wakeup_byte);\n"
                "\t\tport->edge_count = 0;\n"
                "\t\ttty_flip_buffer_push(tty->port);\n"
                "\t\t__pm_wakeup_event(port->geni_wake, WAKEBYTE_TIMEOUT_MSEC);\n"
                "\t} else if (port->edge_count < 2) {",
                "\tif (port->wakeup_byte && (port->edge_count == 2)) {\n"
                "\t\ttty = uport->state ? uport->state->port.tty : NULL;\n"
                "\t\tif (tty && tty->port) {\n"
                "\t\t\ttty_insert_flip_char(tty->port, port->wakeup_byte,\n"
                "\t\t\t\t\t     TTY_NORMAL);\n"
                "\t\t\tIPC_LOG_MSG(port->ipc_log_rx, \"%s: Inject 0x%x\\n\",\n"
                "\t\t\t\t\t__func__, port->wakeup_byte);\n"
                "\t\t\tport->edge_count = 0;\n"
                "\t\t\ttty_flip_buffer_push(tty->port);\n"
                "\t\t\t__pm_wakeup_event(port->geni_wake,\n"
                "\t\t\t\t\t  WAKEBYTE_TIMEOUT_MSEC);\n"
                "\t\t}\n"
                "\t} else if (port->edge_count < 2) {",
            ),
            (
                "\t\tgeni_se_iommu_free_buf(msm_port->wrapper_dev,\n"
                "\t\t\t&msm_port->rx_dma, msm_port->rx_buf, DMA_RX_BUF_SIZE);\n"
                "\t\tmsm_port->rx_dma = (dma_addr_t)NULL;",
                "\t\tgeni_se_iommu_free_buf(msm_port->wrapper_dev,\n"
                "\t\t\t&msm_port->rx_dma, msm_port->rx_buf, DMA_RX_BUF_SIZE);\n"
                "\t\tmsm_port->rx_dma = (dma_addr_t)NULL;\n"
                "\t\tmsm_port->rx_buf = NULL;",
            ),
            (
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(uport->dev, \"%s:Failed to power on %d\\n\",\n"
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}",
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(uport->dev, \"%s:Failed to power on %d\\n\",\n"
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\tmsm_port->startup_in_progress = false;\n"
                "\t\t\treturn ret;\n"
                "\t\t}",
            ),
            (
                "\t\tif (unlikely(ret)) {\n"
                "\t\t\tdev_err(uport->dev, \"%s:Failed to set IRQ wake:%d\\n\",\n"
                "\t\t\t\t\t__func__, ret);\n"
                "\t\t\tgoto exit_startup;\n"
                "\t\t}",
                "\t\tif (unlikely(ret)) {\n"
                "\t\t\tdev_err(uport->dev, \"%s:Failed to set IRQ wake:%d\\n\",\n"
                "\t\t\t\t\t__func__, ret);\n"
                "\t\t\tfree_irq(msm_port->wakeup_irq, uport);\n"
                "\t\t\tgoto exit_startup;\n"
                "\t\t}",
            ),
            (
                "\tif (port->xfer_mode == FIFO_MODE)\n"
                "\t\tret = snprintf(buf, sizeof(\"FIFO\\n\"), \"FIFO\\n\");\n"
                "\telse if (port->xfer_mode == SE_DMA)\n"
                "\t\tret = snprintf(buf, sizeof(\"SE_DMA\\n\"), \"SE_DMA\\n\");",
                "\tif (port->xfer_mode == FIFO_MODE)\n"
                "\t\tret = scnprintf(buf, PAGE_SIZE, \"FIFO\\n\");\n"
                "\telse if (port->xfer_mode == SE_DMA)\n"
                "\t\tret = scnprintf(buf, PAGE_SIZE, \"SE_DMA\\n\");",
            ),
            (
                "\tint len = (sizeof(struct msm_geni_serial_ver_info) * 2);\n"
                "\n"
                "\tret = snprintf(buf, len, \"FW ver=0x%x%x, HW ver=%d.%d.%d\\n\",\n"
                "\t\tport->ver_info.m_fw_ver, port->ver_info.m_fw_ver,\n"
                "\t\tport->ver_info.hw_major_ver, port->ver_info.hw_minor_ver,\n"
                "\t\tport->ver_info.hw_step_ver);",
                "\tret = scnprintf(buf, PAGE_SIZE, \"FW ver=0x%x%x, HW ver=%d.%d.%d\\n\",\n"
                "\t\tport->ver_info.m_fw_ver, port->ver_info.s_fw_ver,\n"
                "\t\tport->ver_info.hw_major_ver, port->ver_info.hw_minor_ver,\n"
                "\t\tport->ver_info.hw_step_ver);",
            ),
            (
                "\tif (IS_ERR_OR_NULL(dev_port->serial_rsc.geni_pinctrl)) {\n"
                "\t\tdev_err(&pdev->dev, \"No pinctrl config specified!\\n\");\n"
                "\t\treturn PTR_ERR(dev_port->serial_rsc.geni_pinctrl);\n"
                "\t}",
                "\tif (IS_ERR_OR_NULL(dev_port->serial_rsc.geni_pinctrl)) {\n"
                "\t\tdev_err(&pdev->dev, \"No pinctrl config specified!\\n\");\n"
                "\t\treturn IS_ERR(dev_port->serial_rsc.geni_pinctrl) ?\n"
                "\t\t       PTR_ERR(dev_port->serial_rsc.geni_pinctrl) : -ENODEV;\n"
                "\t}",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(dev_port->serial_rsc.geni_gpio_active)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No default config specified!\\n\");\n"
                "\t\t\treturn PTR_ERR(dev_port->serial_rsc.geni_gpio_active);\n"
                "\t\t}",
                "\t\tif (IS_ERR_OR_NULL(dev_port->serial_rsc.geni_gpio_active)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No default config specified!\\n\");\n"
                "\t\t\treturn IS_ERR(dev_port->serial_rsc.geni_gpio_active) ?\n"
                "\t\t\t       PTR_ERR(dev_port->serial_rsc.geni_gpio_active) : -ENODEV;\n"
                "\t\t}",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(dev_port->serial_rsc.geni_gpio_sleep)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No sleep config specified!\\n\");\n"
                "\t\t\treturn PTR_ERR(dev_port->serial_rsc.geni_gpio_sleep);\n"
                "\t\t}",
                "\t\tif (IS_ERR_OR_NULL(dev_port->serial_rsc.geni_gpio_sleep)) {\n"
                "\t\t\tdev_err(&pdev->dev, \"No sleep config specified!\\n\");\n"
                "\t\t\treturn IS_ERR(dev_port->serial_rsc.geni_gpio_sleep) ?\n"
                "\t\t\t       PTR_ERR(dev_port->serial_rsc.geni_gpio_sleep) : -ENODEV;\n"
                "\t\t}",
            ),
            (
                "\tif (IS_ERR_OR_NULL(wrapper_ph_node))\n"
                "\t\treturn PTR_ERR(wrapper_ph_node);\n"
                "\n"
                "\twrapper_pdev = of_find_device_by_node(wrapper_ph_node);\n"
                "\tof_node_put(wrapper_ph_node);\n"
                "\tif (IS_ERR_OR_NULL(wrapper_pdev))\n"
                "\t\treturn PTR_ERR(wrapper_pdev);",
                "\tif (IS_ERR_OR_NULL(wrapper_ph_node))\n"
                "\t\treturn IS_ERR(wrapper_ph_node) ? PTR_ERR(wrapper_ph_node) : -ENODEV;\n"
                "\n"
                "\twrapper_pdev = of_find_device_by_node(wrapper_ph_node);\n"
                "\tof_node_put(wrapper_ph_node);\n"
                "\tif (IS_ERR_OR_NULL(wrapper_pdev))\n"
                "\t\treturn IS_ERR(wrapper_pdev) ? PTR_ERR(wrapper_pdev) : -ENODEV;",
            ),
            (
                "\tport->rx_fifo_depth = get_rx_fifo_depth(uport->membase);\n"
                "\tif (!port->rx_fifo_depth) {\n"
                "\t\tdev_err(uport->dev, \"%s:Invalid RX FIFO depth read\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__);\n"
                "\t\treturn -ENXIO;\n"
                "\t}\n",
                "\tport->rx_fifo_depth = get_rx_fifo_depth(uport->membase);\n"
                "\tif (!port->rx_fifo_depth) {\n"
                "\t\tdev_err(uport->dev, \"%s:Invalid RX FIFO depth read\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__);\n"
                "\t\treturn -ENXIO;\n"
                "\t}\n"
                "\tif (!uart_console(uport) &&\n"
                "\t    port->rx_fifo_depth > port->rx_fifo_alloc_depth) {\n"
                "\t\tunsigned int *new_fifo;\n"
                "\n"
                "\t\tnew_fifo = devm_kcalloc(uport->dev, port->rx_fifo_depth,\n"
                "\t\t\t\t\tsizeof(u32), GFP_KERNEL);\n"
                "\t\tif (new_fifo) {\n"
                "\t\t\tdevm_kfree(uport->dev, port->rx_fifo);\n"
                "\t\t\tport->rx_fifo = new_fifo;\n"
                "\t\t\tport->rx_fifo_alloc_depth = port->rx_fifo_depth;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\tif (!msm_port->rx_buf) {\n"
                "\t\t\tdevm_kfree(uport->dev, msm_port->rx_fifo);\n"
                "\t\t\tmsm_port->rx_fifo = NULL;\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto exit_portsetup;\n"
                "\t\t}",
                "\t\tif (!msm_port->rx_buf) {\n"
                "\t\t\tdevm_kfree(uport->dev, msm_port->rx_fifo);\n"
                "\t\t\tmsm_port->rx_fifo = NULL;\n"
                "\t\t\tmsm_port->rx_fifo_alloc_depth = 0;\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto exit_portsetup;\n"
                "\t\t}",
            ),
            (
                "\tif (is_console) {\n"
                "\t\tdev_port->handle_rx = handle_rx_console;\n"
                "\t\tdev_port->rx_fifo = devm_kzalloc(uport->dev, sizeof(u32),\n"
                "\t\t\t\t\t\t\t\tGFP_KERNEL);\n"
                "\t} else {\n"
                "\t\tdev_port->handle_rx = handle_rx_hs;\n"
                "\t\tdev_port->rx_fifo = devm_kzalloc(uport->dev,\n"
                "\t\t\t\tsizeof(dev_port->rx_fifo_depth * sizeof(u32)),\n"
                "\t\t\t\t\t\t\t\tGFP_KERNEL);",
                "\tif (is_console) {\n"
                "\t\tdev_port->handle_rx = handle_rx_console;\n"
                "\t\tdev_port->rx_fifo = devm_kzalloc(uport->dev, sizeof(u32),\n"
                "\t\t\t\t\t\t\t\tGFP_KERNEL);\n"
                "\t\tif (!dev_port->rx_fifo) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto exit_geni_serial_probe;\n"
                "\t\t}\n"
                "\t\tdev_port->rx_fifo_alloc_depth = 1;\n"
                "\t} else {\n"
                "\t\tdev_port->handle_rx = handle_rx_hs;\n"
                "\t\tdev_port->rx_fifo = devm_kzalloc(uport->dev,\n"
                "\t\t\t\tdev_port->rx_fifo_depth * sizeof(u32),\n"
                "\t\t\t\t\t\t\t\tGFP_KERNEL);\n"
                "\t\tif (!dev_port->rx_fifo) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto exit_geni_serial_probe;\n"
                "\t\t}\n"
                "\t\tdev_port->rx_fifo_alloc_depth = dev_port->rx_fifo_depth;",
            ),
            (
                "exit_geni_serial_probe:\n"
                "\tIPC_LOG_MSG(dev_port->ipc_log_misc, \"%s: ret:%d\\n\",\n"
                "\t\t    __func__, ret);\n"
                "\treturn ret;",
                "exit_geni_serial_probe:\n"
                "\tif (!IS_ERR_OR_NULL(dev_port))\n"
                "\t\tIPC_LOG_MSG(dev_port->ipc_log_misc, \"%s: ret:%d\\n\",\n"
                "\t\t\t    __func__, ret);\n"
                "\treturn ret;",
            ),
            (
                "\tif (!uart_console(&port->uport))\n"
                "\t\twakeup_source_unregister(port->geni_wake);\n"
                "\tif (port->pm_auto_suspend_disable)\n"
                "\t\tpm_runtime_allow(&pdev->dev);\n"
                "\tuart_remove_one_port(drv, &port->uport);\n"
                "\tif (port->rx_dma) {\n"
                "\t\tgeni_se_iommu_free_buf(port->wrapper_dev, &port->rx_dma,\n"
                "\t\t\t\t\tport->rx_buf, DMA_RX_BUF_SIZE);\n"
                "\t\tport->rx_dma = (dma_addr_t)NULL;\n"
                "\t}",
                "\tdevice_remove_file(&pdev->dev, &dev_attr_loopback);\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_xfer_mode);\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_ver_info);\n"
                "\tif (!uart_console(&port->uport) && port->geni_wake)\n"
                "\t\twakeup_source_unregister(port->geni_wake);\n"
                "\tif (!uart_console(&port->uport)) {\n"
                "\t\tif (port->pm_auto_suspend_disable)\n"
                "\t\t\tpm_runtime_allow(&pdev->dev);\n"
                "\t\telse\n"
                "\t\t\tpm_runtime_disable(&pdev->dev);\n"
                "\t}\n"
                "\tuart_remove_one_port(drv, &port->uport);\n"
                "\tif (port->rx_dma) {\n"
                "\t\tgeni_se_iommu_free_buf(port->wrapper_dev, &port->rx_dma,\n"
                "\t\t\t\t\tport->rx_buf, DMA_RX_BUF_SIZE);\n"
                "\t\tport->rx_dma = (dma_addr_t)NULL;\n"
                "\t\tport->rx_buf = NULL;\n"
                "\t}",
            ),
            (
                "\tif (port->wakeup_byte && port->wakeup_irq)\n"
                "\t\tmsm_geni_serial_set_manual_flow(false, port);",
                "\tif (port->wakeup_byte && port->wakeup_irq > 0)\n"
                "\t\tmsm_geni_serial_set_manual_flow(false, port);",
            ),
            (
                "\t\tif (port->wakeup_byte && port->wakeup_irq)\n"
                "\t\t\tmsm_geni_serial_allow_rx(port);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\t/*\n"
                "\t * Stop Rx.",
                "\t\tif (port->wakeup_byte && port->wakeup_irq > 0)\n"
                "\t\t\tmsm_geni_serial_allow_rx(port);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\t/*\n"
                "\t * Stop Rx.",
            ),
            (
                "\t\tif (port->wakeup_byte && port->wakeup_irq)\n"
                "\t\t\tmsm_geni_serial_allow_rx(port);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tgeni_status = geni_read_reg_nolog(port->uport.membase, SE_GENI_STATUS);",
                "\t\tif (port->wakeup_byte && port->wakeup_irq > 0)\n"
                "\t\t\tmsm_geni_serial_allow_rx(port);\n"
                "\t\treturn -EBUSY;\n"
                "\t}\n"
                "\n"
                "\tgeni_status = geni_read_reg_nolog(port->uport.membase, SE_GENI_STATUS);",
            ),
            (
                "\tif (port->wakeup_byte && port->wakeup_irq)\n"
                "\t\tmsm_geni_serial_allow_rx(port);",
                "\tif (port->wakeup_byte && port->wakeup_irq > 0)\n"
                "\t\tmsm_geni_serial_allow_rx(port);",
            ),
        ],
    )

    # =========================================================================
    # 19. drivers/iio/adc/qcom-spmi-adc5.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iio/adc/qcom-spmi-adc5.c",
        "/* COS17_R12_W6_SPMI_ADC5_FIX */",
        "qcom-spmi-adc5.c channel/prescale/of_xlate bounds, NULL table, dig_version check",
        [
            (
                "\tunsigned int i;\n"
                "\n"
                "\tfor (i = 0; i < VADC_HW_SETTLE_SAMPLES_MAX; i++) {",
                "\t/* COS17_R12_W6_SPMI_ADC5_FIX */\n"
                "\tunsigned int i;\n"
                "\n"
                "\tif (!hw_settle)\n"
                "\t\treturn -EINVAL;\n"
                "\tfor (i = 0; i < VADC_HW_SETTLE_SAMPLES_MAX; i++) {",
            ),
            (
                "\tunsigned int i;\n"
                "\n"
                "\tfor (i = 0; i < ADC5_DECIMATION_SAMPLES_MAX; i++) {",
                "\tunsigned int i;\n"
                "\n"
                "\tif (!decimation)\n"
                "\t\treturn -EINVAL;\n"
                "\tfor (i = 0; i < ADC5_DECIMATION_SAMPLES_MAX; i++) {",
            ),
            (
                "\tstruct adc5_chip *adc = iio_priv(indio_dev);\n"
                "\tint i;\n"
                "\n"
                "\tfor (i = 0; i < adc->nchannels; i++)",
                "\tstruct adc5_chip *adc = iio_priv(indio_dev);\n"
                "\tint i;\n"
                "\n"
                "\tif (!iiospec || iiospec->args_count < 1)\n"
                "\t\treturn -EINVAL;\n"
                "\tfor (i = 0; i < adc->nchannels; i++)",
            ),
            (
                "\tstruct adc5_chip *adc = iio_priv(indio_dev);\n"
                "\tint i, v_channel;\n"
                "\n"
                "\tfor (i = 0; i < adc->nchannels; i++) {",
                "\tstruct adc5_chip *adc = iio_priv(indio_dev);\n"
                "\tint i, v_channel;\n"
                "\n"
                "\tif (!iiospec || iiospec->args_count < 1)\n"
                "\t\treturn -EINVAL;\n"
                "\tfor (i = 0; i < adc->nchannels; i++) {",
            ),
            (
                "\tstruct adc5_channel_prop *prop;\n"
                "\tu16 adc_code_volt, adc_code_cur;\n"
                "\tint ret;\n"
                "\n"
                "\tprop = &adc->chan_props[chan->address];\n"
                "\n"
                "\tswitch (mask) {\n"
                "\tcase IIO_CHAN_INFO_PROCESSED:\n"
                "\t\tret = adc7_do_conversion(adc, prop, chan,",
                "\tstruct adc5_channel_prop *prop;\n"
                "\tu16 adc_code_volt, adc_code_cur;\n"
                "\tint ret;\n"
                "\n"
                "\tif (chan->address >= adc->nchannels)\n"
                "\t\treturn -EINVAL;\n"
                "\tprop = &adc->chan_props[chan->address];\n"
                "\tif (prop->prescale >= ARRAY_SIZE(adc5_prescale_ratios))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tswitch (mask) {\n"
                "\tcase IIO_CHAN_INFO_PROCESSED:\n"
                "\t\tret = adc7_do_conversion(adc, prop, chan,",
            ),
            (
                "\tstruct adc5_channel_prop *prop;\n"
                "\tu16 adc_code_volt, adc_code_cur;\n"
                "\tint ret;\n"
                "\n"
                "\tprop = &adc->chan_props[chan->address];\n"
                "\n"
                "\tswitch (mask) {\n"
                "\tcase IIO_CHAN_INFO_PROCESSED:\n"
                "\t\tret = adc5_do_conversion(adc, prop, chan,",
                "\tstruct adc5_channel_prop *prop;\n"
                "\tu16 adc_code_volt, adc_code_cur;\n"
                "\tint ret;\n"
                "\n"
                "\tif (chan->address >= adc->nchannels)\n"
                "\t\treturn -EINVAL;\n"
                "\tprop = &adc->chan_props[chan->address];\n"
                "\tif (prop->prescale >= ARRAY_SIZE(adc5_prescale_ratios))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tswitch (mask) {\n"
                "\tcase IIO_CHAN_INFO_PROCESSED:\n"
                "\t\tret = adc5_do_conversion(adc, prop, chan,",
            ),
            (
                "\tstruct adc5_channel_prop *prop;\n"
                "\tint ret;\n"
                "\n"
                "\tprop = &adc->chan_props[chan->address];\n"
                "\n"
                "\tswitch (mask) {\n"
                "\tcase IIO_CHAN_INFO_PROCESSED:\n"
                "\t\tret = adc7_sw_calib_conv(adc, prop, val);",
                "\tstruct adc5_channel_prop *prop;\n"
                "\tint ret;\n"
                "\n"
                "\tif (chan->address >= adc->nchannels)\n"
                "\t\treturn -EINVAL;\n"
                "\tprop = &adc->chan_props[chan->address];\n"
                "\tif (prop->prescale >= ARRAY_SIZE(adc5_prescale_ratios))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tswitch (mask) {\n"
                "\tcase IIO_CHAN_INFO_PROCESSED:\n"
                "\t\tret = adc7_sw_calib_conv(adc, prop, val);",
            ),
            (
                "\tif (chan > ADC5_MAX_CHANNEL ||\n"
                "\t    !data->adc_chans[chan].datasheet_name) {",
                "\tif (chan >= ADC5_MAX_CHANNEL ||\n"
                "\t    !data->adc_chans[chan].datasheet_name) {",
            ),
            (
                "\t\tif ((dig_version[0] >= ADC5_HW_SETTLE_DIFF_MINOR &&\n"
                "\t\t\tdig_version[1] >= ADC5_HW_SETTLE_DIFF_MAJOR) ||\n"
                "\t\t\t(adc->is_pmic7))",
                "\t\tif ((dig_version[1] > ADC5_HW_SETTLE_DIFF_MAJOR ||\n"
                "\t\t     (dig_version[1] == ADC5_HW_SETTLE_DIFF_MAJOR &&\n"
                "\t\t      dig_version[0] >= ADC5_HW_SETTLE_DIFF_MINOR)) ||\n"
                "\t\t    (adc->is_pmic7))",
            ),
        ],
    )

    # =========================================================================
    # 20. drivers/iio/adc/qcom-vadc-common.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iio/adc/qcom-vadc-common.c",
        "/* COS17_R12_W6_VADC_COMMON_FIX */",
        "qcom-vadc-common.c div64_s64 interpolation, div0/NULL guards",
        [
            (
                "\tif (!pts)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Check if table is descending or ascending */\n"
                "\tif (tablesize > 1) {\n"
                "\t\tif (pts[0].x < pts[1].x)",
                "\t/* COS17_R12_W6_VADC_COMMON_FIX */\n"
                "\tif (!pts || !tablesize || !output)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Check if table is descending or ascending */\n"
                "\tif (tablesize > 1) {\n"
                "\t\tif (pts[0].x < pts[1].x)",
            ),
            (
                "\t\t*output = (((s32)((pts[i].y - pts[i - 1].y) *\n"
                "\t\t\t(input - pts[i - 1].x)) /\n"
                "\t\t\t(pts[i].x - pts[i - 1].x)) +\n"
                "\t\t\tpts[i - 1].y);",
                "\t\ts32 dx = pts[i].x - pts[i - 1].x;\n"
                "\n"
                "\t\tif (!dx)\n"
                "\t\t\t*output = pts[i - 1].y;\n"
                "\t\telse\n"
                "\t\t\t*output = (int)(div64_s64((s64)(pts[i].y - pts[i - 1].y) *\n"
                "\t\t\t\t\t\t  (s64)(input - pts[i - 1].x),\n"
                "\t\t\t\t\t\t  dx) + pts[i - 1].y);",
            ),
            (
                "\tif (!pts)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Check if table is descending or ascending */\n"
                "\tif (tablesize > 1) {\n"
                "\t\tif (pts[0].y < pts[1].y)",
                "\tif (!pts || !tablesize || !output)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Check if table is descending or ascending */\n"
                "\tif (tablesize > 1) {\n"
                "\t\tif (pts[0].y < pts[1].y)",
            ),
            (
                "\t\t*output = (((int32_t) ((pts[i].x - pts[i-1].x) *\n"
                "\t\t\t(input - pts[i-1].y)) /\n"
                "\t\t\t(pts[i].y - pts[i-1].y)) +\n"
                "\t\t\tpts[i-1].x);",
                "\t\ts32 dy = pts[i].y - pts[i - 1].y;\n"
                "\n"
                "\t\tif (!dy)\n"
                "\t\t\t*output = pts[i - 1].x;\n"
                "\t\telse\n"
                "\t\t\t*output = div64_s64((s64)(pts[i].x - pts[i - 1].x) *\n"
                "\t\t\t\t\t    (s64)(input - pts[i - 1].y),\n"
                "\t\t\t\t\t    dy) + pts[i - 1].x;",
            ),
            (
                "\t*scale_voltage = (adc_code - calib_graph->gnd);\n"
                "\t*scale_voltage *= calib_graph->dx;\n"
                "\t*scale_voltage = div64_s64(*scale_voltage, calib_graph->dy);",
                "\tif (!calib_graph || !calib_graph->dy) {\n"
                "\t\t*scale_voltage = 0;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\t*scale_voltage = (adc_code - calib_graph->gnd);\n"
                "\t*scale_voltage *= calib_graph->dx;\n"
                "\t*scale_voltage = div64_s64(*scale_voltage, calib_graph->dy);",
            ),
            (
                "\ts64 voltage = 0, result = 0;\n"
                "\n"
                "\tqcom_vadc_scale_calib(calib_graph, adc_code, absolute, &voltage);\n"
                "\n"
                "\tvoltage = voltage * prescale->den;\n"
                "\tresult = div64_s64(voltage, prescale->num);",
                "\ts64 voltage = 0, result = 0;\n"
                "\n"
                "\tif (!prescale || !prescale->num)\n"
                "\t\treturn -EINVAL;\n"
                "\tqcom_vadc_scale_calib(calib_graph, adc_code, absolute, &voltage);\n"
                "\n"
                "\tvoltage = voltage * prescale->den;\n"
                "\tresult = div64_s64(voltage, prescale->num);",
            ),
            (
                "\tqcom_vadc_scale_calib(calib_graph, adc_code, absolute, &voltage);\n"
                "\n"
                "\tif (voltage > 0) {\n"
                "\t\ttemp = voltage * prescale->den;\n"
                "\t\tdo_div(temp, prescale->num * 2);",
                "\tif (!prescale || !prescale->num)\n"
                "\t\treturn -EINVAL;\n"
                "\tqcom_vadc_scale_calib(calib_graph, adc_code, absolute, &voltage);\n"
                "\n"
                "\tif (voltage > 0) {\n"
                "\t\ttemp = voltage * prescale->den;\n"
                "\t\tdo_div(temp, prescale->num * 2);",
            ),
            (
                "\ts64 voltage = 0, result = 0;\n"
                "\n"
                "\tqcom_vadc_scale_calib(calib_graph, adc_code, absolute, &voltage);\n"
                "\n"
                "\tvoltage = voltage * prescale->den;\n"
                "\tvoltage = div64_s64(voltage, prescale->num);",
                "\ts64 voltage = 0, result = 0;\n"
                "\n"
                "\tif (!prescale || !prescale->num)\n"
                "\t\treturn -EINVAL;\n"
                "\tqcom_vadc_scale_calib(calib_graph, adc_code, absolute, &voltage);\n"
                "\n"
                "\tvoltage = voltage * prescale->den;\n"
                "\tvoltage = div64_s64(voltage, prescale->num);",
            ),
            (
                "\tif (adc_code > VADC5_MAX_CODE)\n"
                "\t\tadc_code = 0;\n"
                "\n"
                "\t/* (ADC code * vref_vadc (1.875V)) / full_scale_code */\n"
                "\tvoltage = (s64) adc_code * adc_vdd_ref_mv * 1000;\n"
                "\tvoltage = div64_s64(voltage, data->full_scale_code_volt);\n"
                "\tif (voltage > 0) {\n"
                "\t\tvoltage *= prescale->den;\n"
                "\t\ttemp = prescale->num * factor;",
                "\tif (!data || !data->full_scale_code_volt ||\n"
                "\t    !prescale || !prescale->num || !factor)\n"
                "\t\treturn 0;\n"
                "\tif (adc_code > VADC5_MAX_CODE)\n"
                "\t\tadc_code = 0;\n"
                "\n"
                "\t/* (ADC code * vref_vadc (1.875V)) / full_scale_code */\n"
                "\tvoltage = (s64) adc_code * adc_vdd_ref_mv * 1000;\n"
                "\tvoltage = div64_s64(voltage, data->full_scale_code_volt);\n"
                "\tif (voltage > 0) {\n"
                "\t\tvoltage *= prescale->den;\n"
                "\t\ttemp = (s64)prescale->num * factor;",
            ),
            (
                "\tif (!prescale->num)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* (ADC code * vref_vadc (1.875V)) / full_scale_code */",
                "\tif (!data || !data->full_scale_code_volt ||\n"
                "\t    !prescale || !prescale->num)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* (ADC code * vref_vadc (1.875V)) / full_scale_code */",
            ),
            (
                "\tvoltage = (s64)(s16) adc_code * data->full_scale_code_cur * 1000;",
                "\tif (!data || !prescale || !prescale->num)\n"
                "\t\treturn -EINVAL;\n"
                "\tvoltage = (s64)(s16) adc_code * data->full_scale_code_cur * 1000;",
            ),
            (
                "\t\ttemp = div64_s64(voltage * DIE_TEMP_ADC7_SCALE_FACTOR,\n"
                "\t\t\t\tadcmap7_die_temp[i-1].y);",
                "\t\tif (!adcmap7_die_temp[i - 1].y)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\ttemp = div64_s64(voltage * DIE_TEMP_ADC7_SCALE_FACTOR,\n"
                "\t\t\t\tadcmap7_die_temp[i-1].y);",
            ),
            (
                "\tif (adc_code > VADC5_MAX_CODE)\n"
                "\t\tadc_code = 0;\n"
                "\n"
                "\t/* (ADC code * vref_vadc (1.875V)) / full_scale_code */\n"
                "\tvoltage = (s64) adc_code * adc_vdd_ref_mv * 1000;\n"
                "\tvoltage = div64_s64(voltage, data->full_scale_code_volt);\n"
                "\tif (voltage > 0) {\n"
                "\t\ttemp = voltage * prescale->den;",
                "\tif (!data || !data->full_scale_code_volt ||\n"
                "\t    !prescale || !prescale->num)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (adc_code > VADC5_MAX_CODE)\n"
                "\t\tadc_code = 0;\n"
                "\n"
                "\t/* (ADC code * vref_vadc (1.875V)) / full_scale_code */\n"
                "\tvoltage = (s64) adc_code * adc_vdd_ref_mv * 1000;\n"
                "\tvoltage = div64_s64(voltage, data->full_scale_code_volt);\n"
                "\tif (voltage > 0) {\n"
                "\t\ttemp = voltage * prescale->den;",
            ),
            (
                "\tif (adc_code > VADC5_MAX_CODE)\n"
                "\t\tadc_code = 0;\n"
                "\n"
                "\t/* (ADC code * vref_vadc (1.875V)) / full_scale_code */\n"
                "\tvoltage = (s64) adc_code * adc_vdd_ref_mv * 1000;\n"
                "\tvoltage = div64_s64(voltage, data->full_scale_code_volt);\n"
                "\tif (voltage > 0) {\n"
                "\t\tvoltage *= prescale->den;\n"
                "\t\tvoltage = div64_s64(voltage, prescale->num);",
                "\tif (!data || !data->full_scale_code_volt ||\n"
                "\t    !prescale || !prescale->num)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (adc_code > VADC5_MAX_CODE)\n"
                "\t\tadc_code = 0;\n"
                "\n"
                "\t/* (ADC code * vref_vadc (1.875V)) / full_scale_code */\n"
                "\tvoltage = (s64) adc_code * adc_vdd_ref_mv * 1000;\n"
                "\tvoltage = div64_s64(voltage, data->full_scale_code_volt);\n"
                "\tif (voltage > 0) {\n"
                "\t\tvoltage *= prescale->den;\n"
                "\t\tvoltage = div64_s64(voltage, prescale->num);",
            ),
            (
                "\tvoltage = (s64)(s16) adc_code * 1000000;\n"
                "\tvoltage = div64_s64(voltage, PMIC5_GEN3_USB_IN_I_SCALE_FACTOR);",
                "\tif (!prescale || !prescale->num)\n"
                "\t\treturn -EINVAL;\n"
                "\tvoltage = (s64)(s16) adc_code * 1000000;\n"
                "\tvoltage = div64_s64(voltage, PMIC5_GEN3_USB_IN_I_SCALE_FACTOR);",
            ),
            (
                "\tqcom_vadc_map_temp_voltage(\n"
                "\t\tadcmap7_100k,\n"
                "\t\tARRAY_SIZE(adcmap7_100k),\n"
                "\t\tparam->high_thr_temp, &resistance);\n"
                "\n"
                "\tparam->low_thr_voltage = resistance * RATIO_MAX_ADC7;\n"
                "\tparam->low_thr_voltage = div64_s64(param->low_thr_voltage,\n"
                "\t\t\t\t\t\t(resistance + R_PU_100K));",
                "\tif (!param)\n"
                "\t\treturn;\n"
                "\tqcom_vadc_map_temp_voltage(\n"
                "\t\tadcmap7_100k,\n"
                "\t\tARRAY_SIZE(adcmap7_100k),\n"
                "\t\tparam->high_thr_temp, &resistance);\n"
                "\tif (resistance + R_PU_100K <= 0)\n"
                "\t\treturn;\n"
                "\n"
                "\tparam->low_thr_voltage = resistance * RATIO_MAX_ADC7;\n"
                "\tparam->low_thr_voltage = div64_s64(param->low_thr_voltage,\n"
                "\t\t\t\t\t\t(resistance + R_PU_100K));",
            ),
            (
                "\tqcom_vadc_map_temp_voltage(\n"
                "\t\tadcmap7_100k,\n"
                "\t\tARRAY_SIZE(adcmap7_100k),\n"
                "\t\tparam->low_thr_temp, &resistance);\n"
                "\n"
                "\tparam->high_thr_voltage = resistance * RATIO_MAX_ADC7;\n"
                "\tparam->high_thr_voltage = div64_s64(param->high_thr_voltage,\n"
                "\t\t\t\t\t\t(resistance + R_PU_100K));",
                "\tqcom_vadc_map_temp_voltage(\n"
                "\t\tadcmap7_100k,\n"
                "\t\tARRAY_SIZE(adcmap7_100k),\n"
                "\t\tparam->low_thr_temp, &resistance);\n"
                "\tif (resistance + R_PU_100K <= 0)\n"
                "\t\treturn;\n"
                "\n"
                "\tparam->high_thr_voltage = resistance * RATIO_MAX_ADC7;\n"
                "\tparam->high_thr_voltage = div64_s64(param->high_thr_voltage,\n"
                "\t\t\t\t\t\t(resistance + R_PU_100K));",
            ),
            (
                "\treturn scale_adc5_fn[scaletype].scale_fn(prescale, data,\n"
                "\t\t\t\t\tadc_code, result);",
                "\tif (!result || !scale_adc5_fn[scaletype].scale_fn)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn scale_adc5_fn[scaletype].scale_fn(prescale, data,\n"
                "\t\t\t\t\tadc_code, result);",
            ),
        ],
    )

    # =========================================================================
    # 21. drivers/nvmem/core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/nvmem/core.c",
        "/* COS17_R12_W6_NVMEM_CORE_FIX */",
        "nvmem/core.c of_node_put, bit_offset shift/bounds, NULL/size checks, sysfs pos slice",
        [
            (
                "\tlen = min(len, count);\n"
                "\tmemcpy(buf, data, len);\n"
                "\tkfree(data);\n"
                "\treturn len;",
                "\t/* COS17_R12_W6_NVMEM_CORE_FIX */\n"
                "\tif (pos < 0 || (size_t)pos >= len) {\n"
                "\t\tkfree(data);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tlen = min_t(size_t, len - (size_t)pos, count);\n"
                "\tmemcpy(buf, data + pos, len);\n"
                "\tkfree(data);\n"
                "\treturn len;",
            ),
            (
                "\tcells = kcalloc(ncells, sizeof(*cells), GFP_KERNEL);",
                "\tif (ncells <= 0)\n"
                "\t\treturn ncells == 0 ? 0 : -EINVAL;\n"
                "\n"
                "\tcells = kcalloc(ncells, sizeof(*cells), GFP_KERNEL);",
            ),
            (
                "\t\tcell->name = kasprintf(GFP_KERNEL, \"%pOFn\", child);\n"
                "\n"
                "\t\taddr = of_get_property(child, \"bits\", &len);",
                "\t\tcell->name = kasprintf(GFP_KERNEL, \"%pOFn\", child);\n"
                "\t\tif (!cell->name) {\n"
                "\t\t\tkfree(cell);\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\n"
                "\t\taddr = of_get_property(child, \"bits\", &len);",
            ),
            (
                "\tif (!config->dev)\n"
                "\t\treturn ERR_PTR(-EINVAL);",
                "\tif (!config || !config->dev)\n"
                "\t\treturn ERR_PTR(-EINVAL);",
            ),
            (
                "\tnvmem_np = of_get_next_parent(cell_np);\n"
                "\tif (!nvmem_np)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tnvmem = __nvmem_device_get(nvmem_np, NULL);\n"
                "\tof_node_put(nvmem_np);\n"
                "\tif (IS_ERR(nvmem))\n"
                "\t\treturn ERR_CAST(nvmem);\n"
                "\n"
                "\tcell = nvmem_find_cell_by_node(nvmem, cell_np);\n"
                "\tif (!cell) {\n"
                "\t\t__nvmem_device_put(nvmem);\n"
                "\t\treturn ERR_PTR(-ENOENT);\n"
                "\t}\n"
                "\n"
                "\treturn cell;",
                "\tnvmem_np = of_get_next_parent(cell_np);\n"
                "\tif (!nvmem_np) {\n"
                "\t\tof_node_put(cell_np);\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\t}\n"
                "\n"
                "\tnvmem = __nvmem_device_get(nvmem_np, NULL);\n"
                "\tof_node_put(nvmem_np);\n"
                "\tif (IS_ERR(nvmem)) {\n"
                "\t\tof_node_put(cell_np);\n"
                "\t\treturn ERR_CAST(nvmem);\n"
                "\t}\n"
                "\n"
                "\tcell = nvmem_find_cell_by_node(nvmem, cell_np);\n"
                "\tof_node_put(cell_np);\n"
                "\tif (!cell) {\n"
                "\t\t__nvmem_device_put(nvmem);\n"
                "\t\treturn ERR_PTR(-ENOENT);\n"
                "\t}\n"
                "\n"
                "\treturn cell;",
            ),
            (
                "void nvmem_cell_put(struct nvmem_cell *cell)\n"
                "{\n"
                "\tstruct nvmem_device *nvmem = cell->nvmem;\n"
                "\n"
                "\t__nvmem_device_put(nvmem);\n"
                "}",
                "void nvmem_cell_put(struct nvmem_cell *cell)\n"
                "{\n"
                "\tif (!cell)\n"
                "\t\treturn;\n"
                "\t__nvmem_device_put(cell->nvmem);\n"
                "}",
            ),
            (
                "\tp = b = buf;\n"
                "\tif (bit_offset) {",
                "\tif (cell->bytes <= 0 || bit_offset < 0 ||\n"
                "\t    bit_offset >= BITS_PER_BYTE)\n"
                "\t\treturn;\n"
                "\tp = b = buf;\n"
                "\tif (bit_offset) {",
            ),
            (
                "void *nvmem_cell_read(struct nvmem_cell *cell, size_t *len)\n"
                "{\n"
                "\tstruct nvmem_device *nvmem = cell->nvmem;\n"
                "\tu8 *buf;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!nvmem)\n"
                "\t\treturn ERR_PTR(-EINVAL);",
                "void *nvmem_cell_read(struct nvmem_cell *cell, size_t *len)\n"
                "{\n"
                "\tstruct nvmem_device *nvmem;\n"
                "\tu8 *buf;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!cell || !cell->nvmem)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\tnvmem = cell->nvmem;",
            ),
            (
                "\tnbits = cell->nbits;\n"
                "\tbuf = kzalloc(cell->bytes, GFP_KERNEL);\n"
                "\tif (!buf)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tmemcpy(buf, _buf, len);",
                "\tif (bit_offset < 0 || bit_offset >= BITS_PER_BYTE ||\n"
                "\t    cell->bytes <= 0 || len < 0 || len > cell->bytes)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\tnbits = cell->nbits;\n"
                "\tbuf = kzalloc(cell->bytes, GFP_KERNEL);\n"
                "\tif (!buf)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tmemcpy(buf, _buf, len);",
            ),
            (
                "\t\t\tpbits = pbyte >> (BITS_PER_BYTE - 1 - bit_offset);",
                "\t\t\tpbits = pbyte >> (BITS_PER_BYTE - bit_offset);",
            ),
            (
                "int nvmem_cell_write(struct nvmem_cell *cell, void *buf, size_t len)\n"
                "{\n"
                "\tstruct nvmem_device *nvmem = cell->nvmem;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!nvmem || nvmem->read_only ||",
                "int nvmem_cell_write(struct nvmem_cell *cell, void *buf, size_t len)\n"
                "{\n"
                "\tstruct nvmem_device *nvmem;\n"
                "\tint rc;\n"
                "\n"
                "\tif (!cell || !buf)\n"
                "\t\treturn -EINVAL;\n"
                "\tnvmem = cell->nvmem;\n"
                "\tif (!nvmem || nvmem->read_only ||",
            ),
            (
                "\tstruct nvmem_cell cell;\n"
                "\tint rc;\n"
                "\tssize_t len;",
                "\tstruct nvmem_cell cell;\n"
                "\tint rc;\n"
                "\tsize_t len;",
            ),
            (
                "\tif (!nvmem)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = nvmem_reg_read(nvmem, offset, buf, bytes);",
                "\tif (!nvmem || !buf || bytes > INT_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = nvmem_reg_read(nvmem, offset, buf, bytes);",
            ),
            (
                "\tif (!nvmem)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = nvmem_reg_write(nvmem, offset, buf, bytes);",
                "\tif (!nvmem || !buf || bytes > INT_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\trc = nvmem_reg_write(nvmem, offset, buf, bytes);",
            ),
        ],
    )

    # =========================================================================
    # 22. drivers/nvmem/qcom-spmi-sdam.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/nvmem/qcom-spmi-sdam.c",
        "/* COS17_R12_W6_SPMI_SDAM_FIX */",
        "qcom-spmi-sdam.c is_valid/is_ro integer overflow guards",
        [
            (
                "\tint sdam_mem_end = SDAM_MEM_START + sdam->size - 1;\n"
                "\n"
                "\tif (!len)\n"
                "\t\treturn false;\n"
                "\n"
                "\tif (offset >= SDAM_MEM_START && offset <= sdam_mem_end\n"
                "\t\t\t\t&& (offset + len - 1) <= sdam_mem_end)\n"
                "\t\treturn true;",
                "\t/* COS17_R12_W6_SPMI_SDAM_FIX */\n"
                "\tunsigned int sdam_mem_end;\n"
                "\n"
                "\tif (!len || sdam->size <= 0)\n"
                "\t\treturn false;\n"
                "\tsdam_mem_end = (unsigned int)(SDAM_MEM_START + sdam->size - 1);\n"
                "\n"
                "\tif (offset >= SDAM_MEM_START && offset <= sdam_mem_end &&\n"
                "\t    len <= (size_t)(sdam_mem_end - offset) + 1)\n"
                "\t\treturn true;",
            ),
            (
                "\t\tif (offset <= sdam_ro_map[i] && (offset + len) > sdam_ro_map[i])",
                "\t\tif (offset <= sdam_ro_map[i] && len > sdam_ro_map[i] - offset)",
            ),
        ],
    )

    # =========================================================================
    # 23. drivers/nvmem/qfprom.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/nvmem/qfprom.c",
        "/* COS17_R12_W6_QFPROM_FIX */",
        "qfprom.c size_t read loop/NULL guard and local nvmem_config",
        [
            (
                "\tstruct qfprom_priv *priv = context;\n"
                "\tu8 *val = _val;\n"
                "\tint i = 0, words = bytes;\n"
                "\n"
                "\twhile (words--)\n"
                "\t\t*val++ = readb(priv->base + reg + i++);",
                "\t/* COS17_R12_W6_QFPROM_FIX */\n"
                "\tstruct qfprom_priv *priv = context;\n"
                "\tu8 *val = _val;\n"
                "\tsize_t i = 0, words = bytes;\n"
                "\n"
                "\tif (!priv || !priv->base || (!val && bytes))\n"
                "\t\treturn -EINVAL;\n"
                "\twhile (words--)\n"
                "\t\t*val++ = readb(priv->base + reg + i++);",
            ),
            (
                "static struct nvmem_config econfig = {\n"
                "\t.name = \"qfprom\",\n"
                "\t.stride = 1,\n"
                "\t.word_size = 1,\n"
                "\t.reg_read = qfprom_reg_read,\n"
                "};\n"
                "\n"
                "static int qfprom_probe(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct device *dev = &pdev->dev;\n"
                "\tstruct resource *res;\n"
                "\tstruct nvmem_device *nvmem;\n"
                "\tstruct qfprom_priv *priv;",
                "static int qfprom_probe(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct nvmem_config econfig = {\n"
                "\t\t.name = \"qfprom\",\n"
                "\t\t.stride = 1,\n"
                "\t\t.word_size = 1,\n"
                "\t\t.reg_read = qfprom_reg_read,\n"
                "\t};\n"
                "\tstruct device *dev = &pdev->dev;\n"
                "\tstruct resource *res;\n"
                "\tstruct nvmem_device *nvmem;\n"
                "\tstruct qfprom_priv *priv;",
            ),
        ],
    )

    # =========================================================================
    # 24. drivers/edac/kryo_arm64_edac.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/edac/kryo_arm64_edac.c",
        "/* COS17_R12_W6_KRYO_EDAC_FIX */",
        "kryo_arm64_edac.c panic_notifier order/unregister, cpuhp/percpu IRQ teardown and NULL guards",
        [
            (
                "\tedac_printk(KERN_CRIT, EDAC_CPU, \"Way: %d\\n\", way);\n"
                "\terrors[errorcode].func(edev_ctl, smp_processor_id(),\n"
                "\t\t\t\tlevel, errors[errorcode].msg);",
                "\t/* COS17_R12_W6_KRYO_EDAC_FIX */\n"
                "\tedac_printk(KERN_CRIT, EDAC_CPU, \"Way: %d\\n\", way);\n"
                "\tif (errorcode < 0 || errorcode >= ARRAY_SIZE(errors))\n"
                "\t\treturn;\n"
                "\terrors[errorcode].func(edev_ctl, smp_processor_id(),\n"
                "\t\t\t\tlevel, errors[errorcode].msg);",
            ),
            (
                "\tstruct edac_device_ctl_info *edev_ctl =\n"
                "\t\t\t\tpanic_handler_drvdata->edev_ctl;\n"
                "\n"
                "#ifdef CONFIG_EDAC_KRYO_ARM64_PANIC_ON_CE",
                "\tstruct edac_device_ctl_info *edev_ctl;\n"
                "\n"
                "\tif (!panic_handler_drvdata || !panic_handler_drvdata->edev_ctl)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tedev_ctl = panic_handler_drvdata->edev_ctl;\n"
                "\n"
                "#ifdef CONFIG_EDAC_KRYO_ARM64_PANIC_ON_CE",
            ),
            (
                "static irqreturn_t kryo_l1_l2_handler(int irq, void *drvdata)\n"
                "{\n"
                "\tkryo_check_l1_l2_ecc(panic_handler_drvdata->edev_ctl);\n"
                "\treturn IRQ_HANDLED;\n"
                "}\n"
                "\n"
                "static irqreturn_t kryo_l3_scu_handler(int irq, void *drvdata)\n"
                "{\n"
                "\tstruct erp_drvdata *drv = drvdata;\n"
                "\tstruct edac_device_ctl_info *edev_ctl = drv->edev_ctl;\n"
                "\n"
                "\tkryo_check_l3_scu_error(edev_ctl);\n"
                "\treturn IRQ_HANDLED;\n"
                "}",
                "static irqreturn_t kryo_l1_l2_handler(int irq, void *drvdata)\n"
                "{\n"
                "\tif (!panic_handler_drvdata || !panic_handler_drvdata->edev_ctl)\n"
                "\t\treturn IRQ_NONE;\n"
                "\tkryo_check_l1_l2_ecc(panic_handler_drvdata->edev_ctl);\n"
                "\treturn IRQ_HANDLED;\n"
                "}\n"
                "\n"
                "static irqreturn_t kryo_l3_scu_handler(int irq, void *drvdata)\n"
                "{\n"
                "\tstruct erp_drvdata *drv = drvdata;\n"
                "\tstruct edac_device_ctl_info *edev_ctl;\n"
                "\n"
                "\tif (!drv || !drv->edev_ctl)\n"
                "\t\treturn IRQ_NONE;\n"
                "\tedev_ctl = drv->edev_ctl;\n"
                "\tkryo_check_l3_scu_error(edev_ctl);\n"
                "\treturn IRQ_HANDLED;\n"
                "}",
            ),
            (
                "\tcase CPU_PM_EXIT:\n"
                "\t\tinit_regs_on_cpu(false);\n"
                "\t\tkryo_check_l3_scu_error(panic_handler_drvdata->edev_ctl);\n"
                "\t\tkryo_check_l1_l2_ecc(panic_handler_drvdata->edev_ctl);\n"
                "\t\tbreak;",
                "\tcase CPU_PM_EXIT:\n"
                "\t\tif (!panic_handler_drvdata || !panic_handler_drvdata->edev_ctl)\n"
                "\t\t\tbreak;\n"
                "\t\tinit_regs_on_cpu(false);\n"
                "\t\tkryo_check_l3_scu_error(panic_handler_drvdata->edev_ctl);\n"
                "\t\tkryo_check_l1_l2_ecc(panic_handler_drvdata->edev_ctl);\n"
                "\t\tbreak;",
            ),
            (
                "\tl1_l2_irq_enable(&(panic_handler_drvdata->ppi));\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int kryo_cpu_edac_offline(unsigned int cpu)\n"
                "{\n"
                "\tl1_l2_irq_disable(&(panic_handler_drvdata->ppi));",
                "\tif (panic_handler_drvdata && panic_handler_drvdata->ppi > 0)\n"
                "\t\tl1_l2_irq_enable(&(panic_handler_drvdata->ppi));\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static int kryo_cpu_edac_offline(unsigned int cpu)\n"
                "{\n"
                "\tif (panic_handler_drvdata && panic_handler_drvdata->ppi > 0)\n"
                "\t\tl1_l2_irq_disable(&(panic_handler_drvdata->ppi));",
            ),
            (
                "\tdrv->nb_pm.notifier_call = kryo_pmu_cpu_pm_notify;\n"
                "\tdrv->nb_panic.notifier_call = kryo_cpu_panic_notify;\n"
                "\tatomic_notifier_chain_register(&panic_notifier_list,\n"
                "\t\t\t\t       &drv->nb_panic);\n"
                "\tplatform_set_drvdata(pdev, drv);\n"
                "\n"
                "\trc = edac_device_add_device(drv->edev_ctl);\n"
                "\tif (rc)\n"
                "\t\tgoto out_mem;\n"
                "\n"
                "\tpanic_handler_drvdata = drv;",
                "\tdrv->nb_pm.notifier_call = kryo_pmu_cpu_pm_notify;\n"
                "\tdrv->nb_panic.notifier_call = kryo_cpu_panic_notify;\n"
                "\tplatform_set_drvdata(pdev, drv);\n"
                "\n"
                "\trc = edac_device_add_device(drv->edev_ctl);\n"
                "\tif (rc)\n"
                "\t\tgoto out_mem;\n"
                "\n"
                "\tpanic_handler_drvdata = drv;",
            ),
            (
                "\tif (fail == platform_irq_count(pdev)) {\n"
                "\t\tpr_err(\"KRYO ERP: Could not request any IRQs. Giving up.\\n\");\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto out_dev;\n"
                "\t}\n"
                "\n"
                "\trc = cpuhp_setup_state(CPUHP_AP_ONLINE_DYN,\n"
                "\t\t\t\t\"edac/kryo_cpu_cache_erp:online\",\n"
                "\t\t\t\tkryo_cpu_edac_online,\n"
                "\t\t\t\tkryo_cpu_edac_offline);\n"
                "\tif (rc < 0) {\n"
                "\t\tpr_err(\"KRYO ERP: Could not request cpuhp setup\\n\");\n"
                "\t\tgoto out_dev;\n"
                "\t}\n"
                "\n"
                "\tedac_online = rc;\n"
                "\tcpu_pm_register_notifier(&(drv->nb_pm));\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "out_dev:\n"
                "\tedac_device_del_device(dev);\n"
                "out_mem:\n"
                "\tedac_device_free_ctl_info(drv->edev_ctl);\n"
                "\treturn rc;",
                "\tif (fail == num_irqs) {\n"
                "\t\tpr_err(\"KRYO ERP: Could not request any IRQs. Giving up.\\n\");\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto out_dev;\n"
                "\t}\n"
                "\n"
                "\trc = cpuhp_setup_state(CPUHP_AP_ONLINE_DYN,\n"
                "\t\t\t\t\"edac/kryo_cpu_cache_erp:online\",\n"
                "\t\t\t\tkryo_cpu_edac_online,\n"
                "\t\t\t\tkryo_cpu_edac_offline);\n"
                "\tif (rc < 0) {\n"
                "\t\tpr_err(\"KRYO ERP: Could not request cpuhp setup\\n\");\n"
                "\t\tgoto out_dev;\n"
                "\t}\n"
                "\n"
                "\tedac_online = rc;\n"
                "\tatomic_notifier_chain_register(&panic_notifier_list,\n"
                "\t\t\t\t       &drv->nb_panic);\n"
                "\tcpu_pm_register_notifier(&(drv->nb_pm));\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "out_dev:\n"
                "\tif (drv->erp_cpu_drvdata) {\n"
                "\t\tfree_percpu_irq(drv->ppi, drv->erp_cpu_drvdata);\n"
                "\t\tfree_percpu(drv->erp_cpu_drvdata);\n"
                "\t\tdrv->erp_cpu_drvdata = NULL;\n"
                "\t}\n"
                "\tpanic_handler_drvdata = NULL;\n"
                "\tedac_device_del_device(dev);\n"
                "out_mem:\n"
                "\tedac_device_free_ctl_info(drv->edev_ctl);\n"
                "\treturn rc;",
            ),
            (
                "\tif (drv->erp_cpu_drvdata != NULL) {\n"
                "\t\ton_each_cpu(l1_l2_irq_disable, &(drv->ppi), 1);\n"
                "\t\tfree_percpu_irq(drv->ppi, drv->erp_cpu_drvdata);\n"
                "\t\tfree_percpu(drv->erp_cpu_drvdata);\n"
                "\t}\n"
                "\n"
                "\tcpuhp_remove_state(edac_online);\n"
                "\tcpu_pm_unregister_notifier(&(drv->nb_pm));\n"
                "\tedac_device_del_device(edac_ctl->dev);\n"
                "\tedac_device_free_ctl_info(edac_ctl);",
                "\tcpu_pm_unregister_notifier(&(drv->nb_pm));\n"
                "\tatomic_notifier_chain_unregister(&panic_notifier_list,\n"
                "\t\t\t\t\t &drv->nb_panic);\n"
                "\tcpuhp_remove_state(edac_online);\n"
                "\tif (drv->erp_cpu_drvdata != NULL) {\n"
                "\t\ton_each_cpu(l1_l2_irq_disable, &(drv->ppi), 1);\n"
                "\t\tfree_percpu_irq(drv->ppi, drv->erp_cpu_drvdata);\n"
                "\t\tfree_percpu(drv->erp_cpu_drvdata);\n"
                "\t\tdrv->erp_cpu_drvdata = NULL;\n"
                "\t}\n"
                "\tpanic_handler_drvdata = NULL;\n"
                "\tedac_device_del_device(edac_ctl->dev);\n"
                "\tedac_device_free_ctl_info(edac_ctl);",
            ),
        ],
    )

    # =========================================================================
    # 25. drivers/edac/qcom_edac.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/edac/qcom_edac.c",
        "/* COS17_R12_W6_QCOM_EDAC_FIX */",
        "qcom_edac.c edac_reg_data bounds, u32 regmap_read, shared IRQ_NONE, probe/remove NULL guards",
        [
            (
                "\tstruct llcc_edac_reg_data reg_data = edac_reg_data[err_type];\n"
                "\tint err_cnt, err_ways, ret, i;\n"
                "\tu32 synd_reg, synd_val;",
                "\t/* COS17_R12_W6_QCOM_EDAC_FIX */\n"
                "\tstruct llcc_edac_reg_data reg_data;\n"
                "\tint ret, i;\n"
                "\tu32 err_cnt, err_ways, synd_reg, synd_val;\n"
                "\n"
                "\tif (err_type < 0 || err_type >= ARRAY_SIZE(edac_reg_data))\n"
                "\t\treturn -EINVAL;\n"
                "\treg_data = edac_reg_data[err_type];",
            ),
            (
                "\t\tif (!ret && (drp_error & SB_ECC_ERROR)) {\n"
                "\t\t\tedac_printk(KERN_CRIT, EDAC_LLCC,\n"
                "\t\t\t\t    \"Single Bit Error detected in Data RAM\\n\");\n"
                "\t\t\tret = dump_syn_reg(edev_ctl, LLCC_DRAM_CE, i);\n"
                "\t\t} else if (!ret && (drp_error & DB_ECC_ERROR)) {\n"
                "\t\t\tedac_printk(KERN_CRIT, EDAC_LLCC,\n"
                "\t\t\t\t    \"Double Bit Error detected in Data RAM\\n\");\n"
                "\t\t\tret = dump_syn_reg(edev_ctl, LLCC_DRAM_UE, i);\n"
                "\t\t}\n"
                "\t\tif (!ret)\n"
                "\t\t\tirq_handled = true;\n"
                "\n"
                "\t\tret = regmap_read(drv->regmap,\n"
                "\t\t\t\t  drv->offsets[i] + TRP_INTERRUPT_0_STATUS,\n"
                "\t\t\t\t  &trp_error);\n"
                "\n"
                "\t\tif (!ret && (trp_error & SB_ECC_ERROR)) {\n"
                "\t\t\tedac_printk(KERN_CRIT, EDAC_LLCC,\n"
                "\t\t\t\t    \"Single Bit Error detected in Tag RAM\\n\");\n"
                "\t\t\tret = dump_syn_reg(edev_ctl, LLCC_TRAM_CE, i);\n"
                "\t\t} else if (!ret && (trp_error & DB_ECC_ERROR)) {\n"
                "\t\t\tedac_printk(KERN_CRIT, EDAC_LLCC,\n"
                "\t\t\t\t    \"Double Bit Error detected in Tag RAM\\n\");\n"
                "\t\t\tret = dump_syn_reg(edev_ctl, LLCC_TRAM_UE, i);\n"
                "\t\t}\n"
                "\t\tif (!ret)\n"
                "\t\t\tirq_handled = true;",
                "\t\tif (!ret && (drp_error & SB_ECC_ERROR)) {\n"
                "\t\t\tedac_printk(KERN_CRIT, EDAC_LLCC,\n"
                "\t\t\t\t    \"Single Bit Error detected in Data RAM\\n\");\n"
                "\t\t\tret = dump_syn_reg(edev_ctl, LLCC_DRAM_CE, i);\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\tirq_handled = true;\n"
                "\t\t} else if (!ret && (drp_error & DB_ECC_ERROR)) {\n"
                "\t\t\tedac_printk(KERN_CRIT, EDAC_LLCC,\n"
                "\t\t\t\t    \"Double Bit Error detected in Data RAM\\n\");\n"
                "\t\t\tret = dump_syn_reg(edev_ctl, LLCC_DRAM_UE, i);\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\tirq_handled = true;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = regmap_read(drv->regmap,\n"
                "\t\t\t\t  drv->offsets[i] + TRP_INTERRUPT_0_STATUS,\n"
                "\t\t\t\t  &trp_error);\n"
                "\n"
                "\t\tif (!ret && (trp_error & SB_ECC_ERROR)) {\n"
                "\t\t\tedac_printk(KERN_CRIT, EDAC_LLCC,\n"
                "\t\t\t\t    \"Single Bit Error detected in Tag RAM\\n\");\n"
                "\t\t\tret = dump_syn_reg(edev_ctl, LLCC_TRAM_CE, i);\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\tirq_handled = true;\n"
                "\t\t} else if (!ret && (trp_error & DB_ECC_ERROR)) {\n"
                "\t\t\tedac_printk(KERN_CRIT, EDAC_LLCC,\n"
                "\t\t\t\t    \"Double Bit Error detected in Tag RAM\\n\");\n"
                "\t\t\tret = dump_syn_reg(edev_ctl, LLCC_TRAM_UE, i);\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\tirq_handled = true;\n"
                "\t\t}",
            ),
            (
                "\t/* Allocate edac control info */\n"
                "\tedev_ctl = edac_device_alloc_ctl_info(0, \"qcom-llcc\", 1, \"bank\",",
                "\tif (!llcc_driv_data || !llcc_driv_data->num_banks ||\n"
                "\t    !llcc_driv_data->offsets || !llcc_driv_data->regmap ||\n"
                "\t    !llcc_driv_data->bcast_regmap)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Allocate edac control info */\n"
                "\tedev_ctl = edac_device_alloc_ctl_info(0, \"qcom-llcc\", 1, \"bank\",",
            ),
            (
                "\tstruct edac_device_ctl_info *edev_ctl = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tedac_device_del_device(edev_ctl->dev);\n"
                "\tedac_device_free_ctl_info(edev_ctl);",
                "\tstruct edac_device_ctl_info *edev_ctl = dev_get_drvdata(&pdev->dev);\n"
                "\n"
                "\tif (!edev_ctl)\n"
                "\t\treturn 0;\n"
                "\tedac_device_del_device(edev_ctl->dev);\n"
                "\tedac_device_free_ctl_info(edev_ctl);",
            ),
        ],
    )

    # =========================================================================
    # 26. drivers/rtc/rtc-pm8xxx.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/rtc/rtc-pm8xxx.c",
        "/* COS17_R12_W6_RTC_PM8XXX_FIX */",
        "rtc-pm8xxx.c set_alarm lock scope, regs->alarm_en mask, unsigned long shifts",
        [
            (
                "\tsecs = value[0] | (value[1] << 8) | (value[2] << 16) |\n"
                "\t       ((unsigned long)value[3] << 24);\n"
                "\n"
                "\trtc_time_to_tm(secs, tm);",
                "\t/* COS17_R12_W6_RTC_PM8XXX_FIX */\n"
                "\tsecs = (unsigned long)value[0] | ((unsigned long)value[1] << 8) |\n"
                "\t       ((unsigned long)value[2] << 16) | ((unsigned long)value[3] << 24);\n"
                "\n"
                "\trtc_time_to_tm(secs, tm);",
            ),
            (
                "\trc = regmap_update_bits(rtc_dd->regmap, regs->alarm_ctrl,\n"
                "\t\t\t\tregs->alarm_en, 0);\n"
                "\tif (rc)\n"
                "\t\treturn rc;\n"
                "\n"
                "\tspin_lock_irqsave(&rtc_dd->ctrl_reg_lock, irq_flags);",
                "\tspin_lock_irqsave(&rtc_dd->ctrl_reg_lock, irq_flags);\n"
                "\n"
                "\trc = regmap_update_bits(rtc_dd->regmap, regs->alarm_ctrl,\n"
                "\t\t\t\tregs->alarm_en, 0);\n"
                "\tif (rc)\n"
                "\t\tgoto rtc_rw_fail;",
            ),
            (
                "\tsecs = value[0] | (value[1] << 8) | (value[2] << 16) |\n"
                "\t       ((unsigned long)value[3] << 24);\n"
                "\n"
                "\trtc_time_to_tm(secs, &alarm->time);",
                "\tsecs = (unsigned long)value[0] | ((unsigned long)value[1] << 8) |\n"
                "\t       ((unsigned long)value[2] << 16) | ((unsigned long)value[3] << 24);\n"
                "\n"
                "\trtc_time_to_tm(secs, &alarm->time);",
            ),
            (
                "\talarm->enabled = !!(ctrl_reg & PM8xxx_RTC_ALARM_ENABLE);",
                "\talarm->enabled = !!(ctrl_reg & regs->alarm_en);",
            ),
        ],
    )

    # =========================================================================
    # 27. drivers/mfd/qcom-i2c-pmic.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/mfd/qcom-i2c-pmic.c",
        "/* COS17_R12_W6_I2C_PMIC_FIX */",
        "qcom-i2c-pmic.c periph OOB, remove IRQ order, PM uninit mutex, temp bound, !PM_SLEEP typo",
        [
            (
                "\twhile (summary_status) {\n"
                "\t\ti = ffs(summary_status) - 1;\n"
                "\t\tsummary_status &= ~BIT(i);\n"
                "\n"
                "\t\trc = regmap_read(chip->regmap,",
                "\t/* COS17_R12_W6_I2C_PMIC_FIX */\n"
                "\twhile (summary_status) {\n"
                "\t\ti = ffs(summary_status) - 1;\n"
                "\t\tsummary_status &= ~BIT(i);\n"
                "\t\tif ((periph - chip->periph) + i >= chip->num_periphs)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\trc = regmap_read(chip->regmap,",
            ),
            (
                "\t\tchip->periph[i].addr = (u16)(temp << 8);",
                "\t\tif (temp > 0xFF) {\n"
                "\t\t\tpr_err(\"Invalid qcom,periph-map[%d]=0x%x\\n\", i, temp);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tchip->periph[i].addr = (u16)(temp << 8);",
            ),
            (
                "\tchip->toggle_stat = of_property_read_bool(node,\n"
                "\t\t\t\t\"qcom,enable-toggle-stat\");\n"
                "\n"
                "\treturn rc;",
                "\tchip->toggle_stat = of_property_read_bool(node,\n"
                "\t\t\t\t\"qcom,enable-toggle-stat\");\n"
                "\n"
                "\treturn 0;",
            ),
            (
                "\tof_platform_depopulate(chip->dev);\n"
                "\tif (chip->domain)\n"
                "\t\tirq_domain_remove(chip->domain);\n"
                "\ti2c_set_clientdata(client, NULL);",
                "\tif (!chip)\n"
                "\t\treturn 0;\n"
                "\tif (chip->summary_irq > 0) {\n"
                "\t\tdisable_irq_wake(chip->summary_irq);\n"
                "\t\tdevm_free_irq(&client->dev, chip->summary_irq, chip);\n"
                "\t}\n"
                "\tof_platform_depopulate(chip->dev);\n"
                "\tif (chip->domain)\n"
                "\t\tirq_domain_remove(chip->domain);\n"
                "\ti2c_set_clientdata(client, NULL);",
            ),
            (
                "\tif (chip->irq_waiting) {\n"
                "\t\tpr_err_ratelimited(\"Aborting suspend, an interrupt was detected while suspending\\n\");",
                "\tif (!chip || !chip->domain)\n"
                "\t\treturn 0;\n"
                "\tif (chip->irq_waiting) {\n"
                "\t\tpr_err_ratelimited(\"Aborting suspend, an interrupt was detected while suspending\\n\");",
            ),
            (
                "\tfor (i = 0; i < chip->num_periphs; i++) {\n"
                "\t\tperiph = &chip->periph[i];\n"
                "\n"
                "\t\trc = regmap_write(chip->regmap,\n"
                "\t\t\t\t  periph->addr | INT_EN_CLR_OFFSET, 0xFF);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err_ratelimited(\"Couldn't clear 0x%04x irqs rc=%d\\n\",",
                "\tif (!chip || !chip->domain)\n"
                "\t\treturn 0;\n"
                "\tfor (i = 0; i < chip->num_periphs; i++) {\n"
                "\t\tperiph = &chip->periph[i];\n"
                "\n"
                "\t\trc = regmap_write(chip->regmap,\n"
                "\t\t\t\t  periph->addr | INT_EN_CLR_OFFSET, 0xFF);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err_ratelimited(\"Couldn't clear 0x%04x irqs rc=%d\\n\",",
            ),
            (
                "\tfor (i = 0; i < chip->num_periphs; i++) {\n"
                "\t\tperiph = &chip->periph[i];\n"
                "\n"
                "\t\trc = regmap_write(chip->regmap,\n"
                "\t\t\t\t  periph->addr | INT_EN_CLR_OFFSET, 0xFF);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"Couldn't clear 0x%04x irqs rc=%d\\n\",",
                "\tif (!chip || !chip->domain)\n"
                "\t\treturn 0;\n"
                "\tfor (i = 0; i < chip->num_periphs; i++) {\n"
                "\t\tperiph = &chip->periph[i];\n"
                "\n"
                "\t\trc = regmap_write(chip->regmap,\n"
                "\t\t\t\t  periph->addr | INT_EN_CLR_OFFSET, 0xFF);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"Couldn't clear 0x%04x irqs rc=%d\\n\",",
            ),
            (
                "static int i2c_pmic_suspend_noirq(struct device *dev)\n"
                "{\n"
                "\treturn 0\n"
                "}",
                "static int i2c_pmic_suspend_noirq(struct device *dev)\n"
                "{\n"
                "\treturn 0;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 28. drivers/mfd/qcom-spmi-pmic.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/mfd/qcom-spmi-pmic.c",
        "/* COS17_R12_W6_SPMI_PMIC_FIX */",
        "qcom-spmi-pmic.c avoid matching sentinel entry with NULL compatible name",
        [
            (
                "\tfor (i = 0; i < ARRAY_SIZE(pmic_spmi_id_table); i++) {\n"
                "\t\tif (subtype == (unsigned long)pmic_spmi_id_table[i].data)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (i != ARRAY_SIZE(pmic_spmi_id_table))\n"
                "\t\tname = pmic_spmi_id_table[i].compatible;",
                "\t/* COS17_R12_W6_SPMI_PMIC_FIX */\n"
                "\tfor (i = 0; i < ARRAY_SIZE(pmic_spmi_id_table) - 1; i++) {\n"
                "\t\tif (subtype == (unsigned long)pmic_spmi_id_table[i].data)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\tif (i < ARRAY_SIZE(pmic_spmi_id_table) - 1)\n"
                "\t\tname = pmic_spmi_id_table[i].compatible;",
            ),
        ],
    )

    # =========================================================================
    # 29. drivers/mailbox/msm_qmp.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/mailbox/msm_qmp.c",
        "/* COS17_R12_W6_MSM_QMP_FIX */",
        "msm_qmp.c MSGRAM/ucore bounds, init/lock order, kthread/shared IRQ, OF refcount fixes",
        [
            (
                "\tu32 mcore_mbox_offset;\n"
                "\tu32 mcore_mbox_size;\n"
                "\tstruct qmp_pkt rx_pkt;",
                "\t/* COS17_R12_W6_MSM_QMP_FIX */\n"
                "\tu32 mcore_mbox_offset;\n"
                "\tu32 mcore_mbox_size;\n"
                "\tu32 ucore_mbox_size;\n"
                "\tsize_t desc_size;\n"
                "\tstruct qmp_pkt rx_pkt;",
            ),
            (
                "\tvoid __iomem *msgram;\n"
                "\tvoid __iomem *tx_irq_reg;",
                "\tvoid __iomem *msgram;\n"
                "\tresource_size_t msgram_size;\n"
                "\tvoid __iomem *tx_irq_reg;",
            ),
            (
                "\tstruct mbox_chan *chan = &mbox->ctrl.chans[mbox->idx_in_flight];\n"
                "\tint err = -ETIME;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&mbox->tx_lock, flags);\n"
                "\tif (!mbox->tx_sent) {\n"
                "\t\tspin_unlock_irqrestore(&mbox->tx_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tQMP_ERR(mbox->mdev->ilc, \"tx timeout for %d\\n\", mbox->idx_in_flight);\n"
                "\tQMP_BUG(mbox->tx_sent);\n"
                "\tiowrite32(0, mbox->desc + mbox->mcore_mbox_offset);\n"
                "\tmbox->tx_sent = false;\n"
                "\tspin_unlock_irqrestore(&mbox->tx_lock, flags);\n"
                "\tmbox_chan_txdone(chan, err);",
                "\tstruct mbox_chan *chan = NULL;\n"
                "\tint err = -ETIME;\n"
                "\tunsigned long flags;\n"
                "\tu32 idx;\n"
                "\n"
                "\tspin_lock_irqsave(&mbox->tx_lock, flags);\n"
                "\tif (!mbox->tx_sent) {\n"
                "\t\tspin_unlock_irqrestore(&mbox->tx_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tidx = mbox->idx_in_flight;\n"
                "\tif (idx < mbox->ctrl.num_chans)\n"
                "\t\tchan = &mbox->ctrl.chans[idx];\n"
                "\tQMP_ERR(mbox->mdev->ilc, \"tx timeout for %d\\n\", idx);\n"
                "\tQMP_BUG(mbox->tx_sent);\n"
                "\tif (mbox->mcore_mbox_offset <= mbox->desc_size &&\n"
                "\t    mbox->desc_size - mbox->mcore_mbox_offset >= sizeof(u32))\n"
                "\t\tiowrite32(0, mbox->desc + mbox->mcore_mbox_offset);\n"
                "\tmbox->tx_sent = false;\n"
                "\tspin_unlock_irqrestore(&mbox->tx_lock, flags);\n"
                "\tif (chan)\n"
                "\t\tmbox_chan_txdone(chan, err);",
            ),
            (
                "\tif (pkt->size + sizeof(pkt->size) > mbox->mcore_mbox_size) {\n"
                "\t\tspin_unlock_irqrestore(&mbox->tx_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (mbox->mcore_mbox_size < sizeof(pkt->size) ||\n"
                "\t    pkt->size > mbox->mcore_mbox_size - sizeof(pkt->size) ||\n"
                "\t    (pkt->size && !pkt->data) ||\n"
                "\t    mbox->mcore_mbox_offset > mbox->desc_size ||\n"
                "\t    mbox->desc_size - mbox->mcore_mbox_offset <\n"
                "\t    sizeof(pkt->size) + pkt->size) {\n"
                "\t\tspin_unlock_irqrestore(&mbox->tx_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\tif (mbox->local_state <= LINK_CONNECTED) {\n"
                "\t\tmbox->num_assigned--;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (mbox->local_state == LOCAL_CONNECTING) {\n"
                "\t\tmbox->num_assigned--;\n"
                "\t\tmbox->local_state = LINK_CONNECTED;\n"
                "\t\tgoto out;\n"
                "\t}",
                "\tif (mbox->local_state <= LINK_CONNECTED) {\n"
                "\t\tif (mbox->num_assigned)\n"
                "\t\t\tmbox->num_assigned--;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (mbox->local_state == LOCAL_CONNECTING) {\n"
                "\t\tif (mbox->num_assigned)\n"
                "\t\t\tmbox->num_assigned--;\n"
                "\t\tmbox->local_state = LINK_CONNECTED;\n"
                "\t\tgoto out;\n"
                "\t}",
            ),
            (
                "\taddr = mbox->desc + mbox_of;\n"
                "\tpkt = &mbox->rx_pkt;\n"
                "\tpkt->size = ioread32(addr);\n"
                "\n"
                "\tif (pkt->size > mbox->mcore_mbox_size)\n"
                "\t\tQMP_ERR(mbox->mdev->ilc, \"Invalid mailbox packet\\n\");\n"
                "\telse {\n"
                "\t\tmemcpy32_fromio(pkt->data, addr + sizeof(pkt->size), pkt->size);\n"
                "\t\tmbox_chan_received_data(&mbox->ctrl.chans[mbox->idx_in_flight],\n"
                "\t\t\t\tpkt);\n"
                "\t}\n"
                "\tiowrite32(0, addr);",
                "\tif (mbox_of > mbox->desc_size ||\n"
                "\t    mbox->desc_size - mbox_of < sizeof(pkt->size)) {\n"
                "\t\tQMP_ERR(mbox->mdev->ilc, \"Invalid mailbox offset %u\\n\", mbox_of);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\taddr = mbox->desc + mbox_of;\n"
                "\tpkt = &mbox->rx_pkt;\n"
                "\tpkt->size = ioread32(addr);\n"
                "\n"
                "\tif (!pkt->data || mbox->ucore_mbox_size < sizeof(pkt->size) ||\n"
                "\t    pkt->size > mbox->ucore_mbox_size - sizeof(pkt->size) ||\n"
                "\t    pkt->size > mbox->desc_size - mbox_of - sizeof(pkt->size) ||\n"
                "\t    mbox->idx_in_flight >= mbox->ctrl.num_chans)\n"
                "\t\tQMP_ERR(mbox->mdev->ilc, \"Invalid mailbox packet\\n\");\n"
                "\telse {\n"
                "\t\tmemcpy32_fromio(pkt->data, addr + sizeof(pkt->size), pkt->size);\n"
                "\t\tmbox_chan_received_data(&mbox->ctrl.chans[mbox->idx_in_flight],\n"
                "\t\t\t\tpkt);\n"
                "\t}\n"
                "\tiowrite32(0, addr);",
            ),
            (
                "\t\tif (desc.mcore.mailbox_size) {\n"
                "\t\t\tmbox->mcore_mbox_size = desc.mcore.mailbox_size;\n"
                "\t\t\tmbox->mcore_mbox_offset = desc.mcore.mailbox_offset;\n"
                "\t\t}\n"
                "\t\tinit_mcore_state(mbox);\n"
                "\t\tmbox->local_state = LINK_NEGOTIATION;\n"
                "\t\tmbox->rx_pkt.data = kzalloc(desc.ucore.mailbox_size,\n"
                "\t\t\t\t\t    GFP_KERNEL);\n"
                "\t\tif (!mbox->rx_pkt.data) {\n"
                "\t\t\tQMP_ERR(mdev->ilc, \"Failed to allocate rx pkt\\n\");\n"
                "\t\t\tbreak;\n"
                "\t\t}",
                "\t\tif (!mbox->rx_disabled && desc.ucore.mailbox_size) {\n"
                "\t\t\tif (desc.ucore.mailbox_size < sizeof(u32) ||\n"
                "\t\t\t    desc.ucore.mailbox_size > mbox->desc_size ||\n"
                "\t\t\t    desc.ucore.mailbox_offset > mbox->desc_size - sizeof(u32) ||\n"
                "\t\t\t    desc.ucore.mailbox_size >\n"
                "\t\t\t    mbox->desc_size - desc.ucore.mailbox_offset) {\n"
                "\t\t\t\tQMP_ERR(mdev->ilc, \"Invalid ucore mailbox geometry\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (desc.mcore.mailbox_size) {\n"
                "\t\t\tif (desc.mcore.mailbox_size < sizeof(u32) ||\n"
                "\t\t\t    desc.mcore.mailbox_offset > mbox->desc_size - sizeof(u32) ||\n"
                "\t\t\t    desc.mcore.mailbox_size >\n"
                "\t\t\t    mbox->desc_size - desc.mcore.mailbox_offset) {\n"
                "\t\t\t\tQMP_ERR(mdev->ilc, \"Invalid mcore mailbox geometry\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tmbox->mcore_mbox_size = desc.mcore.mailbox_size;\n"
                "\t\t\tmbox->mcore_mbox_offset = desc.mcore.mailbox_offset;\n"
                "\t\t}\n"
                "\t\tkfree(mbox->rx_pkt.data);\n"
                "\t\tmbox->rx_pkt.data = NULL;\n"
                "\t\tmbox->ucore_mbox_size = 0;\n"
                "\t\tif (!mbox->rx_disabled && desc.ucore.mailbox_size) {\n"
                "\t\t\tmbox->rx_pkt.data = kzalloc(desc.ucore.mailbox_size,\n"
                "\t\t\t\t\t\t    GFP_KERNEL);\n"
                "\t\t\tif (!mbox->rx_pkt.data) {\n"
                "\t\t\t\tQMP_ERR(mdev->ilc, \"Failed to allocate rx pkt\\n\");\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tmbox->ucore_mbox_size = desc.ucore.mailbox_size;\n"
                "\t\t}\n"
                "\t\tinit_mcore_state(mbox);\n"
                "\t\tmbox->local_state = LINK_NEGOTIATION;",
            ),
            (
                "\t\tmsg_len = ioread32(mbox->desc + desc.ucore.mailbox_offset);\n"
                "\t\tif (msg_len && !mbox->rx_disabled)\n"
                "\t\t\tqmp_recv_data(mbox, desc.ucore.mailbox_offset);\n"
                "\n"
                "\t\tspin_lock_irqsave(&mbox->tx_lock, flags);\n"
                "\t\tidx = mbox->idx_in_flight;\n"
                "\t\tif (mbox->tx_sent) {\n"
                "\t\t\tmsg_len = ioread32(mbox->desc +\n"
                "\t\t\t\t\t\tmbox->mcore_mbox_offset);\n"
                "\t\t\tif (msg_len == 0) {\n"
                "\t\t\t\tmbox->tx_sent = false;\n"
                "\t\t\t\tcancel_delayed_work(&mbox->dwork);\n"
                "\t\t\t\tQMP_INFO(mdev->ilc, \"TX flag cleared, idx%d\\n\",\n"
                "\t\t\t\t\t idx);\n"
                "\n"
                "\t\t\t\tspin_unlock_irqrestore(&mbox->tx_lock, flags);\n"
                "\t\t\t\tmbox_chan_txdone(&mbox->ctrl.chans[idx], 0);\n"
                "\t\t\t\tspin_lock_irqsave(&mbox->tx_lock, flags);\n"
                "\t\t\t}\n"
                "\t\t}",
                "\t\tif (!mbox->rx_disabled && mbox->ucore_mbox_size &&\n"
                "\t\t    desc.ucore.mailbox_offset <= mbox->desc_size &&\n"
                "\t\t    mbox->desc_size - desc.ucore.mailbox_offset >= sizeof(u32)) {\n"
                "\t\t\tmsg_len = ioread32(mbox->desc + desc.ucore.mailbox_offset);\n"
                "\t\t\tif (msg_len)\n"
                "\t\t\t\tqmp_recv_data(mbox, desc.ucore.mailbox_offset);\n"
                "\t\t}\n"
                "\n"
                "\t\tspin_lock_irqsave(&mbox->tx_lock, flags);\n"
                "\t\tidx = mbox->idx_in_flight;\n"
                "\t\tif (mbox->tx_sent &&\n"
                "\t\t    mbox->mcore_mbox_offset <= mbox->desc_size &&\n"
                "\t\t    mbox->desc_size - mbox->mcore_mbox_offset >= sizeof(u32)) {\n"
                "\t\t\tmsg_len = ioread32(mbox->desc +\n"
                "\t\t\t\t\t\tmbox->mcore_mbox_offset);\n"
                "\t\t\tif (msg_len == 0) {\n"
                "\t\t\t\tmbox->tx_sent = false;\n"
                "\t\t\t\tcancel_delayed_work(&mbox->dwork);\n"
                "\t\t\t\tQMP_INFO(mdev->ilc, \"TX flag cleared, idx%d\\n\",\n"
                "\t\t\t\t\t idx);\n"
                "\n"
                "\t\t\t\tspin_unlock_irqrestore(&mbox->tx_lock, flags);\n"
                "\t\t\t\tif (idx < mbox->ctrl.num_chans)\n"
                "\t\t\t\t\tmbox_chan_txdone(&mbox->ctrl.chans[idx], 0);\n"
                "\t\t\t\tspin_lock_irqsave(&mbox->tx_lock, flags);\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "\tif (dev->num_assigned >= mbox->num_chans || !dev->ctrl.chans) {\n"
                "\t\tpr_err(\"%s: QMP out of channels\\n\", __func__);\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&dev->state_lock);\n"
                "\tchan = &dev->ctrl.chans[dev->num_assigned++];\n"
                "\tmutex_unlock(&dev->state_lock);",
                "\tmutex_lock(&dev->state_lock);\n"
                "\tif (dev->num_assigned >= mbox->num_chans || !dev->ctrl.chans) {\n"
                "\t\tmutex_unlock(&dev->state_lock);\n"
                "\t\tpr_err(\"%s: QMP out of channels\\n\", __func__);\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}\n"
                "\tchan = &dev->ctrl.chans[dev->num_assigned++];\n"
                "\tmutex_unlock(&dev->state_lock);",
            ),
            (
                "\tkthread_flush_worker(&mdev->kworker);\n"
                "\tkthread_stop(mdev->task);\n"
                "\tmdev->task = NULL;",
                "\tif (!IS_ERR_OR_NULL(mdev->task)) {\n"
                "\t\tkthread_flush_worker(&mdev->kworker);\n"
                "\t\tkthread_stop(mdev->task);\n"
                "\t\tmdev->task = NULL;\n"
                "\t}",
            ),
            (
                "\tlist_for_each_entry(mbox, &mdev->mboxes, list) {\n"
                "\t\tmbox_controller_unregister(&mbox->ctrl);\n"
                "\t\tkfree(mbox->rx_pkt.data);\n"
                "\t}",
                "\tlist_for_each_entry(mbox, &mdev->mboxes, list) {\n"
                "\t\tcancel_delayed_work_sync(&mbox->dwork);\n"
                "\t\tmbox_controller_unregister(&mbox->ctrl);\n"
                "\t\tkfree(mbox->rx_pkt.data);\n"
                "\t\tmbox->rx_pkt.data = NULL;\n"
                "\t\tmbox->ucore_mbox_size = 0;\n"
                "\t}",
            ),
            (
                "\t\t\tif (!ret && p.np == node) {\n"
                "\t\t\t\tnum_chans++;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}",
                "\t\t\tif (!ret) {\n"
                "\t\t\t\tbool match = (p.np == node);\n"
                "\n"
                "\t\t\t\tof_node_put(p.np);\n"
                "\t\t\t\tif (match) {\n"
                "\t\t\t\t\tnum_chans++;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}",
            ),
            (
                "\tmbox->mdev = mdev;\n"
                "\tmbox->priority = priority;\n"
                "\tmbox->desc = mdev->msgram + desc_of;\n"
                "\tnum_chans = get_mbox_num_chans(n);\n"
                "\tmbox->rx_disabled = (num_chans > 1) ? true : false;\n"
                "\tchans = devm_kzalloc(mdev->dev, sizeof(*chans) * num_chans, GFP_KERNEL);\n"
                "\tif (!chans)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tfor (i = 0; i < num_chans; i++)\n"
                "\t\tchans[i].con_priv = mbox;\n"
                "\n"
                "\tmbox->ctrl.dev = mdev->dev;\n"
                "\tmbox->ctrl.ops = &qmp_mbox_ops;\n"
                "\tmbox->ctrl.chans = chans;\n"
                "\tmbox->ctrl.num_chans = num_chans;\n"
                "\tmbox->ctrl.txdone_irq = true;\n"
                "\tmbox->ctrl.txdone_poll = false;\n"
                "\tmbox->ctrl.of_xlate = qmp_mbox_of_xlate;\n"
                "\n"
                "\trc = mbox_controller_register(&mbox->ctrl);\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"%s: failed to register mbox controller %d\\n\", __func__,\n"
                "\t\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tspin_lock_init(&mbox->tx_lock);\n"
                "\tmutex_init(&mbox->state_lock);\n"
                "\tmbox->local_state = LINK_DISCONNECTED;\n"
                "\tinit_completion(&mbox->link_complete);\n"
                "\tinit_completion(&mbox->ch_complete);\n"
                "\tmbox->tx_sent = false;\n"
                "\tmbox->num_assigned = 0;\n"
                "\tINIT_DELAYED_WORK(&mbox->dwork, qmp_notify_timeout);\n"
                "\tmbox->suspend_flag = false;\n"
                "\n"
                "\tmdev_add_mbox(mdev, mbox);",
                "\tif (desc_of >= mdev->msgram_size ||\n"
                "\t    mdev->msgram_size - desc_of < sizeof(struct mbox_desc))\n"
                "\t\treturn -EINVAL;\n"
                "\tmbox->desc_size = mdev->msgram_size - desc_of;\n"
                "\tif (mbox->mcore_mbox_size &&\n"
                "\t    (mbox->mcore_mbox_offset > mbox->desc_size ||\n"
                "\t     mbox->mcore_mbox_size > mbox->desc_size - mbox->mcore_mbox_offset))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmbox->mdev = mdev;\n"
                "\tmbox->priority = priority;\n"
                "\tmbox->desc = mdev->msgram + desc_of;\n"
                "\tnum_chans = get_mbox_num_chans(n);\n"
                "\tmbox->rx_disabled = (num_chans > 1) ? true : false;\n"
                "\tchans = devm_kcalloc(mdev->dev, num_chans, sizeof(*chans), GFP_KERNEL);\n"
                "\tif (!chans)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tfor (i = 0; i < num_chans; i++)\n"
                "\t\tchans[i].con_priv = mbox;\n"
                "\n"
                "\tspin_lock_init(&mbox->tx_lock);\n"
                "\tmutex_init(&mbox->state_lock);\n"
                "\tmbox->local_state = LINK_DISCONNECTED;\n"
                "\tinit_completion(&mbox->link_complete);\n"
                "\tinit_completion(&mbox->ch_complete);\n"
                "\tmbox->tx_sent = false;\n"
                "\tmbox->num_assigned = 0;\n"
                "\tINIT_DELAYED_WORK(&mbox->dwork, qmp_notify_timeout);\n"
                "\tmbox->suspend_flag = false;\n"
                "\n"
                "\tmbox->ctrl.dev = mdev->dev;\n"
                "\tmbox->ctrl.ops = &qmp_mbox_ops;\n"
                "\tmbox->ctrl.chans = chans;\n"
                "\tmbox->ctrl.num_chans = num_chans;\n"
                "\tmbox->ctrl.txdone_irq = true;\n"
                "\tmbox->ctrl.txdone_poll = false;\n"
                "\tmbox->ctrl.of_xlate = qmp_mbox_of_xlate;\n"
                "\n"
                "\trc = mbox_controller_register(&mbox->ctrl);\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"%s: failed to register mbox controller %d\\n\", __func__,\n"
                "\t\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tmdev_add_mbox(mdev, mbox);",
            ),
            (
                "\tmdev->dev = &pdev->dev;\n"
                "\tmdev->msgram = devm_ioremap_nocache(&pdev->dev, msgram_r->start,\n"
                "\t\t\t\t\t\tresource_size(msgram_r));\n"
                "\tif (!mdev->msgram)\n"
                "\t\treturn -EIO;",
                "\tif (resource_size(msgram_r) < sizeof(struct mbox_desc))\n"
                "\t\treturn -EINVAL;\n"
                "\tmdev->dev = &pdev->dev;\n"
                "\tmdev->msgram_size = resource_size(msgram_r);\n"
                "\tmdev->msgram = devm_ioremap_nocache(&pdev->dev, msgram_r->start,\n"
                "\t\t\t\t\t\tmdev->msgram_size);\n"
                "\tif (!mdev->msgram)\n"
                "\t\treturn -EIO;",
            ),
            (
                "\tmdev->task = kthread_run(kthread_worker_fn, &mdev->kworker, \"qmp_%s\",\n"
                "\t\t\t\t\t\t\t\tmdev->name);\n"
                "\n"
                "\tret = devm_request_irq(&pdev->dev, mdev->rx_irq_line, qmp_irq_handler,\n"
                "\t\tIRQF_TRIGGER_RISING | IRQF_SHARED,\n"
                "\t\tedge_node->name, mdev);\n"
                "\tif (ret < 0) {\n"
                "\t\tqmp_mbox_remove(pdev);\n"
                "\t\tQMP_ERR(mdev->ilc, \"request irq on %d failed: %d\\n\",\n"
                "\t\t\tmdev->rx_irq_line, ret);\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tmdev->task = kthread_run(kthread_worker_fn, &mdev->kworker, \"qmp_%s\",\n"
                "\t\t\t\t\t\t\t\tmdev->name);\n"
                "\tif (IS_ERR(mdev->task)) {\n"
                "\t\tstruct qmp_mbox *mbox;\n"
                "\n"
                "\t\tret = PTR_ERR(mdev->task);\n"
                "\t\tmdev->task = NULL;\n"
                "\t\tlist_for_each_entry(mbox, &mdev->mboxes, list) {\n"
                "\t\t\tcancel_delayed_work_sync(&mbox->dwork);\n"
                "\t\t\tmbox_controller_unregister(&mbox->ctrl);\n"
                "\t\t}\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tret = devm_request_irq(&pdev->dev, mdev->rx_irq_line, qmp_irq_handler,\n"
                "\t\tIRQF_TRIGGER_RISING | IRQF_SHARED,\n"
                "\t\tedge_node->name, mdev);\n"
                "\tif (ret < 0) {\n"
                "\t\tstruct qmp_mbox *mbox;\n"
                "\n"
                "\t\tcleanup_workqueue(mdev);\n"
                "\t\tlist_for_each_entry(mbox, &mdev->mboxes, list) {\n"
                "\t\t\tcancel_delayed_work_sync(&mbox->dwork);\n"
                "\t\t\tmbox_controller_unregister(&mbox->ctrl);\n"
                "\t\t\tkfree(mbox->rx_pkt.data);\n"
                "\t\t\tmbox->rx_pkt.data = NULL;\n"
                "\t\t}\n"
                "\t\tQMP_ERR(mdev->ilc, \"request irq on %d failed: %d\\n\",\n"
                "\t\t\tmdev->rx_irq_line, ret);\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
            (
                "\tlist_for_each_entry(mbox, &mdev->mboxes, list) {\n"
                "\t\tmbox->local_state = LINK_DISCONNECTED;\n"
                "\t\tinit_completion(&mbox->link_complete);\n"
                "\t\tinit_completion(&mbox->ch_complete);\n"
                "\t\tmbox->tx_sent = false;\n"
                "\t\t/*\n"
                "\t\t * set suspend flag to indicate self channel open is required\n"
                "\t\t * after restore operation\n"
                "\t\t */\n"
                "\t\tmbox->suspend_flag = true;\n"
                "\t\t/* Release rx packet buffer */\n"
                "\t\tkfree(mbox->rx_pkt.data);\n"
                "\t\tmbox->rx_pkt.data = NULL;\n"
                "\t}",
                "\tlist_for_each_entry(mbox, &mdev->mboxes, list) {\n"
                "\t\tcancel_delayed_work_sync(&mbox->dwork);\n"
                "\t\tmutex_lock(&mbox->state_lock);\n"
                "\t\tmbox->local_state = LINK_DISCONNECTED;\n"
                "\t\tinit_completion(&mbox->link_complete);\n"
                "\t\tinit_completion(&mbox->ch_complete);\n"
                "\t\tmbox->tx_sent = false;\n"
                "\t\t/*\n"
                "\t\t * set suspend flag to indicate self channel open is required\n"
                "\t\t * after restore operation\n"
                "\t\t */\n"
                "\t\tmbox->suspend_flag = true;\n"
                "\t\t/* Release rx packet buffer */\n"
                "\t\tkfree(mbox->rx_pkt.data);\n"
                "\t\tmbox->rx_pkt.data = NULL;\n"
                "\t\tmbox->ucore_mbox_size = 0;\n"
                "\t\tmutex_unlock(&mbox->state_lock);\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 30. drivers/hwspinlock/qcom_hwspinlock.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/hwspinlock/qcom_hwspinlock.c",
        "/* COS17_R12_W6_QCOM_HWSPINLOCK_FIX */",
        "qcom_hwspinlock.c stride/overflow validation and devm_regmap_field_alloc IS_ERR check",
        [
            (
                "\tret = of_property_read_u32_index(pdev->dev.of_node, \"syscon\", 2, &stride);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(&pdev->dev, \"no stride syscon\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tarray_size = QCOM_MUTEX_NUM_LOCKS * sizeof(struct hwspinlock);",
                "\t/* COS17_R12_W6_QCOM_HWSPINLOCK_FIX */\n"
                "\tret = of_property_read_u32_index(pdev->dev.of_node, \"syscon\", 2, &stride);\n"
                "\tif (ret < 0 || !stride ||\n"
                "\t    (u64)(QCOM_MUTEX_NUM_LOCKS - 1) * stride > UINT_MAX - base) {\n"
                "\t\tdev_err(&pdev->dev, \"invalid stride/base in syscon\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tarray_size = QCOM_MUTEX_NUM_LOCKS * sizeof(struct hwspinlock);",
            ),
            (
                "\t\tbank->lock[i].priv = devm_regmap_field_alloc(&pdev->dev,\n"
                "\t\t\t\t\t\t\t     regmap, field);",
                "\t\tbank->lock[i].priv = devm_regmap_field_alloc(&pdev->dev,\n"
                "\t\t\t\t\t\t\t     regmap, field);\n"
                "\t\tif (IS_ERR(bank->lock[i].priv))\n"
                "\t\t\treturn PTR_ERR(bank->lock[i].priv);",
            ),
        ],
    )
