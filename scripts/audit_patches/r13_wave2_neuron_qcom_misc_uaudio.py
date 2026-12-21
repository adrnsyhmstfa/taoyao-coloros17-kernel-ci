"""Round 13 Wave 2: deep semantic audit fixes for Neuron, Haven HVC, ECM, LPG,
LLCC PMU, QCOM PDC, and USB Audio QMI service.

Scope (16 files, 66 confirmed findings):
  FIXED (14 files, 66 findings):
    - net/neuron/application_bus.c (1 finding; preserves COS17_NEURON_APP_RELEASE_FIX)
    - net/neuron/channel_bus.c (1 finding; preserves COS17_NEURON_CHAN_BUS_FIX)
    - net/neuron/protocol_bus.c (4 findings; preserves COS17_NEURON_PROTO_BUS_FIX)
    - net/neuron/neuron_service.c (3 findings; preserves COS17_NEURON_SVC_UNWIND_FIX)
    - net/neuron/channel/ch_mq_shmem_common.h (1 finding + include guard + log2.h)
    - net/neuron/channel/ch_haven_recv.c (6 findings; preserves COS17_NEURON_HH_RECV_FIX)
    - net/neuron/channel/ch_haven_send.c (7 findings; preserves COS17_NEURON_HH_SEND_FIX)
    - net/neuron/protocol/prot_block_server.c (6 findings; preserves COS17_NEURON_BLK_SRV_FIX)
    - drivers/tty/hvc/hvc_haven.c (4 findings)
    - drivers/hwmon/qti_amoled_ecm.c (7 findings)
    - drivers/pwm/pwm-qti-lpg.c (8 findings)
    - drivers/perf/qcom_llcc_pmu.c (4 findings; preserves PERF_TYPE_RAW for arm-memlat-mon.c)
    - drivers/irqchip/qcom-pdc.c (4 findings; surgical, zero DT rejections)
    - sound/usb/usb_audio_qmi_svc.c (10 findings; preserves COS17_USB_AUDIO_QMI_AUDIT_FIX)
  CLEAN (2 files):
    - drivers/irqchip/msm_show_resume_irq.c
    - sound/usb/usb_audio_qmi_v01.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 13 Wave 2 audit patches."""

    # 1. net/neuron/application_bus.c (1 finding)
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/application_bus.c",
        "/* COS17_R13_W2_NEURON_APP_BUS_FIX */",
        "application_bus.c hold and release of_node refcount in app add/release",
        [
            (
                "\t/* COS17_NEURON_APP_RELEASE_FIX */\n"
                "\tif (app_dev->protocol)\n"
                "\t\tput_device(&app_dev->protocol->dev);\n"
                "\tkfree(app_dev);",
                "\t/* COS17_NEURON_APP_RELEASE_FIX */\n"
                "\t/* COS17_R13_W2_NEURON_APP_BUS_FIX */\n"
                "\tif (app_dev->protocol)\n"
                "\t\tput_device(&app_dev->protocol->dev);\n"
                "\tof_node_put(app_dev->dev.of_node);\n"
                "\tkfree(app_dev);",
            ),
            (
                "\tapp_dev->dev.of_node = node;",
                "\tapp_dev->dev.of_node = of_node_get(node);",
            ),
        ],
    )

    # 2. net/neuron/channel_bus.c (1 finding)
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/channel_bus.c",
        "/* COS17_R13_W2_NEURON_CHAN_BUS_FIX */",
        "channel_bus.c hold and release of_node refcount in channel add/release",
        [
            (
                "\t/* COS17_NEURON_CHAN_BUS_FIX */\n"
                "\tif (channel_dev->protocol)\n"
                "\t\tput_device(&channel_dev->protocol->dev);\n"
                "\tkfree(channel_dev);",
                "\t/* COS17_NEURON_CHAN_BUS_FIX */\n"
                "\t/* COS17_R13_W2_NEURON_CHAN_BUS_FIX */\n"
                "\tif (channel_dev->protocol)\n"
                "\t\tput_device(&channel_dev->protocol->dev);\n"
                "\tof_node_put(channel_dev->dev.of_node);\n"
                "\tkfree(channel_dev);",
            ),
            (
                "\tchannel_dev->dev.of_node = node;",
                "\tchannel_dev->dev.of_node = of_node_get(node);",
            ),
        ],
    )

    # 3. net/neuron/protocol_bus.c (4 findings)
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/protocol_bus.c",
        "/* COS17_R13_W2_NEURON_PROTO_BUS_FIX */",
        "protocol_bus.c defer unbound deps, guard remove, refcount of_node, link channels",
        [
            (
                "\tstruct neuron_app_driver *app_drv =\n"
                "\t\tto_neuron_app_driver(protocol_dev->application->dev.driver);",
                "\tstruct neuron_app_driver *app_drv;\n\n"
                "\t/* COS17_R13_W2_NEURON_PROTO_BUS_FIX */\n"
                "\tif (!protocol_dev->application ||\n"
                "\t    !protocol_dev->application->dev.driver)\n"
                "\t\treturn -EPROBE_DEFER;\n\n"
                "\tfor (i = 0; i < protocol_dev->channel_count; i++) {\n"
                "\t\tif (!protocol_dev->channels[i] ||\n"
                "\t\t    !protocol_dev->channels[i]->dev.driver)\n"
                "\t\t\treturn -EPROBE_DEFER;\n"
                "\t}\n\n"
                "\tapp_drv = to_neuron_app_driver(\n"
                "\t\tprotocol_dev->application->dev.driver);",
            ),
            (
                "\tfor (i = 0; i < protocol_dev->channel_count; i++)\n"
                "\t\trcu_assign_pointer(protocol_dev->channels[i]->protocol_drv,\n"
                "\t\t\t\t   NULL);\n"
                "\trcu_assign_pointer(protocol_dev->application->protocol_drv, NULL);",
                "\tfor (i = 0; i < protocol_dev->channel_count; i++)\n"
                "\t\tif (protocol_dev->channels[i])\n"
                "\t\t\trcu_assign_pointer(\n"
                "\t\t\t\tprotocol_dev->channels[i]->protocol_drv, NULL);\n"
                "\tif (protocol_dev->application)\n"
                "\t\trcu_assign_pointer(protocol_dev->application->protocol_drv,\n"
                "\t\t\t\t   NULL);",
            ),
            (
                "\tif (protocol_dev->application)\n"
                "\t\tput_device(&protocol_dev->application->dev);\n\n"
                "\tkfree(protocol_dev->processes);",
                "\tif (protocol_dev->application)\n"
                "\t\tput_device(&protocol_dev->application->dev);\n"
                "\tof_node_put(protocol_dev->dev.of_node);\n\n"
                "\tkfree(protocol_dev->processes);",
            ),
            (
                "\tstruct neuron_protocol *protocol_dev;\n"
                "\tconst char *process;\n"
                "\tstruct property *prop;\n"
                "\tint err;\n"
                "\tint i;\n\n"
                "\tprotocol_dev = kzalloc(sizeof(*protocol_dev) +\n"
                "\t\t\t(sizeof(struct neuron_channel *) * channel_count),\n"
                "\t\t\tGFP_KERNEL);\n"
                "\tif (!protocol_dev)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\tdevice_initialize(&protocol_dev->dev);\n\n"
                "\tprotocol_dev->dev.of_node = node;",
                "\tstruct neuron_protocol *protocol_dev;\n"
                "\tstruct device_link *app_link = NULL;\n"
                "\tconst char *process;\n"
                "\tstruct property *prop;\n"
                "\tunsigned int linked_chans = 0;\n"
                "\tint err;\n"
                "\tint i;\n\n"
                "\tprotocol_dev = kzalloc(struct_size(protocol_dev, channels,\n"
                "\t\t\t\t\t   channel_count),\n"
                "\t\t\t       GFP_KERNEL);\n"
                "\tif (!protocol_dev)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\tdevice_initialize(&protocol_dev->dev);\n\n"
                "\tprotocol_dev->dev.of_node = of_node_get(node);",
            ),
            (
                "\tif (!device_link_add(&protocol_dev->dev, &app_dev->dev, 0)) {\n"
                "\t\terr = -ENODEV;\n"
                "\t\tgoto fail_link;\n"
                "\t}\n\n"
                "\terr = device_add(&protocol_dev->dev);\n"
                "\tif (err)\n"
                "\t\tgoto fail_device_add;\n\n"
                "\treturn protocol_dev;\n\n"
                "fail_device_add:\n"
                "fail_link:\n"
                "fail_properties:\n"
                "\tput_device(&protocol_dev->dev);\n"
                "\treturn ERR_PTR(err);",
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
            ),
        ],
    )

    # 4. net/neuron/neuron_service.c (3 findings)
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/neuron_service.c",
        "/* COS17_R13_W2_NEURON_SVC_FIX */",
        "neuron_service.c fix static locals, of_node_put timing, and remove order/refcounts",
        [
            (
                "\tstatic struct device_node *node;\n"
                "\tstatic struct device_node *pnode;",
                "\t/* COS17_R13_W2_NEURON_SVC_FIX */\n"
                "\tstruct device_node *node;\n"
                "\tstruct device_node *pnode;",
            ),
            (
                "\tneuron_serv->application =\n"
                "\t\tneuron_app_add(node, &pdev->dev);\n\n"
                "\tif (IS_ERR(neuron_serv->application)) {",
                "\tneuron_serv->application =\n"
                "\t\tneuron_app_add(node, &pdev->dev);\n"
                "\tof_node_put(node);\n\n"
                "\tif (IS_ERR(neuron_serv->application)) {",
            ),
            (
                "\tneuron_serv->protocol =\n"
                "\t\tneuron_protocol_add(node, count, neuron_serv->channels,\n"
                "\t\t\t\t    &pdev->dev, neuron_serv->application);\n"
                "\tif (IS_ERR(neuron_serv->protocol)) {",
                "\tneuron_serv->protocol =\n"
                "\t\tneuron_protocol_add(node, count, neuron_serv->channels,\n"
                "\t\t\t\t    &pdev->dev, neuron_serv->application);\n"
                "\tof_node_put(node);\n"
                "\tif (IS_ERR(neuron_serv->protocol)) {",
            ),
            (
                "/* COS17_NEURON_SVC_UNWIND_FIX */\n"
                "fail_add_protocol:\n"
                "\tof_node_put(node);\n"
                "fail_find_protocol:\n"
                "\tdevice_unregister(&neuron_serv->application->dev);\n"
                "\tgoto fail_unwind_channels;\n"
                "fail_add_application:\n"
                "\tof_node_put(node);\n"
                "fail_find_application:",
                "/* COS17_NEURON_SVC_UNWIND_FIX */\n"
                "fail_add_protocol:\n"
                "fail_find_protocol:\n"
                "\tdevice_unregister(&neuron_serv->application->dev);\n"
                "\tgoto fail_unwind_channels;\n"
                "fail_add_application:\n"
                "fail_find_application:",
            ),
            (
                "\tstruct neuron_service *neuron_serv;\n"
                "\tint i;\n\n"
                "\tneuron_serv = dev_get_drvdata(&pdev->dev);\n\n"
                "\t/* Clearing all pointers to devices */\n"
                "\tneuron_serv->application->protocol = NULL;\n"
                "\tneuron_serv->protocol->application = NULL;\n"
                "\tfor (i = 0; i < (neuron_serv->channel_count); i++) {\n"
                "\t\tneuron_serv->protocol->channels[i] = NULL;\n"
                "\t\tneuron_serv->channels[i]->protocol = NULL;\n"
                "\t}\n\n"
                "\tdevice_unregister(&neuron_serv->application->dev);\n"
                "\tput_device(&neuron_serv->application->dev);\n\n"
                "\tdevice_unregister(&neuron_serv->protocol->dev);\n"
                "\tput_device(&neuron_serv->protocol->dev);\n\n"
                "\tfor (i = 0; i < (neuron_serv->channel_count); i++) {\n"
                "\t\tdevice_unregister(&neuron_serv->channels[i]->dev);\n"
                "\t\tput_device(&neuron_serv->channels[i]->dev);\n"
                "\t}",
                "\tstruct neuron_service *neuron_serv;\n"
                "\tstruct neuron_protocol *prot;\n"
                "\tstruct neuron_application *app;\n"
                "\tbool put_app = false;\n"
                "\tint i, prot_refs = 0;\n\n"
                "\tneuron_serv = dev_get_drvdata(&pdev->dev);\n"
                "\tif (!neuron_serv)\n"
                "\t\treturn 0;\n\n"
                "\tprot = neuron_serv->protocol;\n"
                "\tapp = neuron_serv->application;\n\n"
                "\t/* Unregister devices while cross-pointers remain valid. */\n"
                "\tif (prot)\n"
                "\t\tdevice_unregister(&prot->dev);\n"
                "\tif (app)\n"
                "\t\tdevice_unregister(&app->dev);\n"
                "\tfor (i = 0; i < neuron_serv->channel_count; i++) {\n"
                "\t\tif (neuron_serv->channels[i])\n"
                "\t\t\tdevice_unregister(&neuron_serv->channels[i]->dev);\n"
                "\t}\n\n"
                "\t/* Break reference cycles and drop exact refs for cleared pointers. */\n"
                "\tif (app && app->protocol) {\n"
                "\t\tapp->protocol = NULL;\n"
                "\t\tprot_refs++;\n"
                "\t}\n"
                "\tif (prot && prot->application) {\n"
                "\t\tprot->application = NULL;\n"
                "\t\tput_app = true;\n"
                "\t}\n"
                "\tfor (i = 0; i < neuron_serv->channel_count; i++) {\n"
                "\t\tif (neuron_serv->channels[i] &&\n"
                "\t\t    neuron_serv->channels[i]->protocol) {\n"
                "\t\t\tneuron_serv->channels[i]->protocol = NULL;\n"
                "\t\t\tprot_refs++;\n"
                "\t\t}\n"
                "\t\tif (prot && prot->channels[i]) {\n"
                "\t\t\tstruct neuron_channel *chan = prot->channels[i];\n\n"
                "\t\t\tprot->channels[i] = NULL;\n"
                "\t\t\tput_device(&chan->dev);\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tif (put_app)\n"
                "\t\tput_device(&app->dev);\n"
                "\tif (prot) {\n"
                "\t\twhile (prot_refs-- > 0)\n"
                "\t\t\tput_device(&prot->dev);\n"
                "\t}",
            ),
        ],
    )

    # 5. net/neuron/channel/ch_mq_shmem_common.h (1 finding + include guard + log2.h)
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/channel/ch_mq_shmem_common.h",
        "/* COS17_R13_W2_NEURON_MQ_COMMON_FIX */",
        "ch_mq_shmem_common.h add include guard, log2.h, and harden channel_set_limits",
        [
            (
                "#ifndef __NEURON_MQ_H\n\n"
                "#include <linux/sched.h>",
                "#ifndef __NEURON_MQ_H\n"
                "#define __NEURON_MQ_H\n\n"
                "/* COS17_R13_W2_NEURON_MQ_COMMON_FIX */\n"
                "#include <linux/log2.h>\n"
                "#include <linux/sched.h>",
            ),
            (
                "static inline int channel_set_limits(struct neuron_channel *channel,\n"
                "\t\t\t\t     struct neuron_msg_queue *msgq)\n"
                "{\n"
                "\t/* Default limit is one message filling the whole buffer */\n"
                "\tif (!channel->max_size && !channel->queue_length)\n"
                "\t\tchannel->queue_length = 1;\n\n"
                "\t/* Calculate max size based on given queue length */\n"
                "\tif (!channel->max_size)\n"
                "\t\tchannel->max_size =\n"
                "\t\t\tround_down((msgq->ring_buffer_len - 1) /\n"
                "\t\t\t\t   channel->queue_length,\n"
                "\t\t\t\t   msgq->message_alignment) -\n"
                "\t\t\t\t   round_up(PACKET_HEADER_SIZE,\n"
                "\t\t\t\t\t    msgq->message_alignment);\n\n"
                "\t/* Calculate queue length based on given max size */\n"
                "\tif (!channel->queue_length)\n"
                "\t\tchannel->queue_length = (msgq->ring_buffer_len - 1) /\n"
                "\t\t\t(round_up(PACKET_HEADER_SIZE,\n"
                "\t\t\t\t  msgq->message_alignment) +\n"
                "\t\t\t round_up(channel->max_size,\n"
                "\t\t\t\t  msgq->message_alignment));\n\n"
                "\t/* Assert that max_size and queue_length are sane. */\n"
                "\tif ((size_t)msgq->ring_buffer_len - 1 <\n"
                "\t\tchannel->queue_length *\n"
                "\t\t\t(size_t)(round_up(channel->max_size,\n"
                "\t\t\t\t msgq->message_alignment) +\n"
                "\t\t\t\t round_up(PACKET_HEADER_SIZE,\n"
                "\t\t\t\t\t  msgq->message_alignment))) {",
                "static inline int channel_set_limits(struct neuron_channel *channel,\n"
                "\t\t\t\t     struct neuron_msg_queue *msgq)\n"
                "{\n"
                "\tsize_t hdr_size, max_size_aligned, slot_len;\n\n"
                "\tif (!msgq->message_alignment ||\n"
                "\t    !is_power_of_2(msgq->message_alignment))\n"
                "\t\treturn -EINVAL;\n\n"
                "\thdr_size = round_up(PACKET_HEADER_SIZE, msgq->message_alignment);\n"
                "\tif (msgq->ring_buffer_len <= hdr_size + 1)\n"
                "\t\treturn -EINVAL;\n\n"
                "\t/* Default limit is one message filling the whole buffer */\n"
                "\tif (!channel->max_size && !channel->queue_length)\n"
                "\t\tchannel->queue_length = 1;\n\n"
                "\t/* Calculate max size based on given queue length */\n"
                "\tif (!channel->max_size) {\n"
                "\t\tslot_len = round_down((msgq->ring_buffer_len - 1) /\n"
                "\t\t\t\t      channel->queue_length,\n"
                "\t\t\t\t      msgq->message_alignment);\n"
                "\t\tif (slot_len <= hdr_size)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tchannel->max_size = slot_len - hdr_size;\n"
                "\t}\n\n"
                "\tmax_size_aligned = round_up(channel->max_size, msgq->message_alignment);\n"
                "\tif (max_size_aligned < channel->max_size ||\n"
                "\t    max_size_aligned > SIZE_MAX - hdr_size)\n"
                "\t\treturn -EINVAL;\n"
                "\tslot_len = hdr_size + max_size_aligned;\n\n"
                "\t/* Calculate queue length based on given max size */\n"
                "\tif (!channel->queue_length) {\n"
                "\t\tchannel->queue_length =\n"
                "\t\t\t(msgq->ring_buffer_len - 1) / slot_len;\n"
                "\t\tif (!channel->queue_length)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\t/* Assert that max_size and queue_length are sane without overflow. */\n"
                "\tif (channel->queue_length >\n"
                "\t    (size_t)(msgq->ring_buffer_len - 1) / slot_len) {",
            ),
        ],
    )

    # 6. net/neuron/channel/ch_haven_recv.c (6 findings)
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/channel/ch_haven_recv.c",
        "/* COS17_R13_W2_NEURON_HH_RECV_FIX */",
        "ch_haven_recv.c validate ring bounds, alignment, formats, OF put, RM reg, kthread lifetime",
        [
            (
                "#include <linux/kthread.h>",
                "#include <linux/kthread.h>\n"
                "#include <linux/sched/task.h> /* COS17_R13_W2_NEURON_HH_RECV_FIX */",
            ),
            (
                "\tsize_t left_space, new_left_space, space_for_next, len;\n"
                "\toff_t head, tail;\n"
                "\tstruct neuron_msg_hdr *msg;",
                "\tsize_t left_space, new_left_space, space_for_next, len;\n"
                "\tsize_t data_avail, msg_space, hdr_size;\n"
                "\tu32 msg_size;\n"
                "\toff_t head, tail;\n"
                "\tstruct neuron_msg_hdr *msg;",
            ),
            (
                "\t/* The sender rebooting has been detected. */\n"
                "\tif (unlikely(head >= msgq->ring_buffer_len)) {\n"
                "\t\tdev_warn(&channel_dev->dev,\n"
                "\t\t\t \"The sender rebooted. Start to sync again!\\n\");\n"
                "\t\treturn -ECONNRESET;\n"
                "\t}\n\n"
                "\tif (head == tail) {\n"
                "\t\t/* Set notification flag so that the sender can wake me up. */\n"
                "\t\tdev_dbg(&channel_dev->dev, \"empty buffer!\\n\");\n"
                "\t\treturn -EAGAIN;\n"
                "\t}\n\n"
                "\tmsg = (struct neuron_msg_hdr *)((char *)msgq->ring_buffer_p + tail);\n"
                "\tlen = msg->size + 1;\n\n"
                "\tWARN_ON(len > S32_MAX);",
                "\t/* The sender rebooting has been detected. */\n"
                "\tif (unlikely(head < 0 || head >= msgq->ring_buffer_len ||\n"
                "\t\t     tail < 0 ||\n"
                "\t\t     (size_t)tail > msgq->ring_buffer_len - PACKET_HEADER_SIZE)) {\n"
                "\t\tdev_warn(&channel_dev->dev,\n"
                "\t\t\t \"The sender rebooted. Start to sync again!\\n\");\n"
                "\t\treturn -ECONNRESET;\n"
                "\t}\n\n"
                "\tif (head == tail) {\n"
                "\t\t/* Set notification flag so that the sender can wake me up. */\n"
                "\t\tdev_dbg(&channel_dev->dev, \"empty buffer!\\n\");\n"
                "\t\treturn -EAGAIN;\n"
                "\t}\n\n"
                "\tif (head > tail)\n"
                "\t\tdata_avail = head - tail;\n"
                "\telse\n"
                "\t\tdata_avail = msgq->ring_buffer_len - tail + head;\n\n"
                "\tmsg = (struct neuron_msg_hdr *)((char *)msgq->ring_buffer_p + tail);\n"
                "\tmsg_size = READ_ONCE(msg->size);\n"
                "\tif (msg_size >= msgq->ring_buffer_len) {\n"
                "\t\tdev_warn(&channel_dev->dev, \"invalid message size %u\\n\",\n"
                "\t\t\t msg_size);\n"
                "\t\treturn -EBADMSG;\n"
                "\t}\n"
                "\tlen = (size_t)msg_size + 1;\n"
                "\thdr_size = round_up(PACKET_HEADER_SIZE, msgq->message_alignment);\n"
                "\tmsg_space = hdr_size + round_up(len, msgq->message_alignment);\n"
                "\tif (len >= msgq->ring_buffer_len || msg_space > data_avail) {\n"
                "\t\tdev_warn(&channel_dev->dev,\n"
                "\t\t\t \"corrupt message len=%zu space=%zu avail=%zu\\n\",\n"
                "\t\t\t len, msg_space, data_avail);\n"
                "\t\treturn -EBADMSG;\n"
                "\t}\n\n"
                "\tWARN_ON(len > S32_MAX);",
            ),
            (
                "\thead = READ_ONCE(*msgq->headp);\n\n"
                "\tif (head < tail)",
                "\thead = READ_ONCE(*msgq->headp);\n"
                "\tif (unlikely(head < 0 || head >= msgq->ring_buffer_len)) {\n"
                "\t\tdev_warn(&channel_dev->dev,\n"
                "\t\t\t \"The sender rebooted. Start to sync again!\\n\");\n"
                "\t\treturn -ECONNRESET;\n"
                "\t}\n\n"
                "\tif (head < tail)",
            ),
            (
                "\tstruct neuron_channel *channel = priv->dev;\n\n"
                "\tmsgq->offset = 0;\n"
                "\tmsgq->message_alignment = ALIGNMENT_BYTES;\n"
                "\tmsgq->headp = &hdr->head;\n"
                "\tmsgq->tailp = (u32 *)((u8 *)hdr + CACHE_LINE_SIZE);\n"
                "\tmsgq->space_for_next_p = &hdr->space_for_next;\n"
                "\tmsgq->ring_buffer_p = (void *)round_up((uintptr_t)hdr +\n"
                "\t\t\t2 * CACHE_LINE_SIZE, msgq->message_alignment);\n"
                "\tmsgq->ring_buffer_len = resource_size(&priv->buffer) -\n"
                "\t\t\t\t2 * CACHE_LINE_SIZE;",
                "\tstruct neuron_channel *channel = priv->dev;\n"
                "\tuintptr_t buf_start = (uintptr_t)hdr;\n"
                "\tsize_t buf_size = resource_size(&priv->buffer);\n"
                "\tuintptr_t ring_start;\n"
                "\tsize_t ring_offset;\n\n"
                "\tmsgq->offset = 0;\n"
                "\tmsgq->message_alignment = ALIGNMENT_BYTES;\n"
                "\tmsgq->headp = &hdr->head;\n"
                "\tmsgq->tailp = (u32 *)((u8 *)hdr + CACHE_LINE_SIZE);\n"
                "\tmsgq->space_for_next_p = &hdr->space_for_next;\n"
                "\tif (buf_size <= 2 * CACHE_LINE_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\tring_start = round_up(buf_start + 2 * CACHE_LINE_SIZE,\n"
                "\t\t\t      msgq->message_alignment);\n"
                "\tring_offset = ring_start - buf_start;\n"
                "\tif (buf_size <= ring_offset || buf_size - ring_offset > U32_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\tmsgq->ring_buffer_p = (void *)ring_start;\n"
                "\tmsgq->ring_buffer_len = round_down(buf_size - ring_offset,\n"
                "\t\t\t\t\t   msgq->message_alignment);",
            ),
            (
                "\t\tpr_err(\"hyp_assign_phys failed addr=%x size=%u err=%d\\n\",\n"
                "\t\t       priv->buffer.start, resource_size(&priv->buffer), ret);",
                "\t\tpr_err(\"hyp_assign_phys failed addr=%llx size=%llu err=%d\\n\",\n"
                "\t\t       (unsigned long long)priv->buffer.start,\n"
                "\t\t       (unsigned long long)resource_size(&priv->buffer), ret);",
            ),
            (
                "\twhile ((np = of_find_compatible_node(np, NULL, compat))) {\n"
                "\t\tret = of_property_read_u32(np, \"qcom,label\", &label);\n"
                "\t\tif (ret) {\n"
                "\t\t\tof_node_put(np);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tif (label == priv->haven_label)\n"
                "\t\t\tbreak;\n\n"
                "\t\tof_node_put(np);\n"
                "\t}",
                "\twhile ((np = of_find_compatible_node(np, NULL, compat))) {\n"
                "\t\tret = of_property_read_u32(np, \"qcom,label\", &label);\n"
                "\t\tif (ret)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (label == priv->haven_label)\n"
                "\t\t\tbreak;\n"
                "\t}",
            ),
            (
                "\tif (!priv->buffer.start || size % PAGE_SIZE) {\n"
                "\t\tdev_err(dev, \"invalid memory region: start:%llx, size:%llx\\n\",\n"
                "\t\t\tpriv->buffer.start, size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (!priv->buffer.start || !size || size % PAGE_SIZE) {\n"
                "\t\tdev_err(dev, \"invalid memory region: start:%llx, size:%llx\\n\",\n"
                "\t\t\t(unsigned long long)priv->buffer.start,\n"
                "\t\t\t(unsigned long long)size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\t\tpriv->rm_nb.notifier_call = channel_hh_rm_cb;\n"
                "\t\tpriv->rm_nb.priority = INT_MAX;\n"
                "\t\thh_rm_register_notifier(&priv->rm_nb);",
                "\t\tpriv->rm_nb.notifier_call = channel_hh_rm_cb;\n"
                "\t\tpriv->rm_nb.priority = INT_MAX;\n"
                "\t\tret = hh_rm_register_notifier(&priv->rm_nb);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(dev, \"failed to register rm notifier %d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\t\tpriv->rm_nb.notifier_call = NULL;\n"
                "\t\t\tiounmap(priv->base);\n"
                "\t\t\tpriv->base = NULL;\n"
                "\t\t\treturn ret;\n"
                "\t\t}",
            ),
            (
                "\tif (IS_ERR_OR_NULL(priv->tx_dbl)) {\n"
                "\t\tret = PTR_ERR(priv->tx_dbl);\n"
                "\t\tdev_err(dev, \"failed to get haven tx dbl %d\\n\", ret);\n"
                "\t\tgoto fail_tx_dbl;\n"
                "\t}\n\n"
                "\tpriv->rx_dbl = hh_dbl_rx_register(dbl_label, channel_hh_cb, priv);\n"
                "\tif (IS_ERR_OR_NULL(priv->rx_dbl)) {\n"
                "\t\tret = PTR_ERR(priv->rx_dbl);\n"
                "\t\tdev_err(dev, \"failed to get haven rx dbl %d\\n\", ret);\n"
                "\t\tgoto fail_rx_dbl;\n"
                "\t}\n"
                "\t/* COS17_NEURON_HH_RECV_FIX */\n"
                "\tdev_set_drvdata(&cdev->dev, priv);\n\n"
                "\t/* Start the thread for syncing with the sender. */\n"
                "\tpriv->sync_thread = kthread_run(channel_sync_thread, priv,\n"
                "\t\t\t\t\t\"recv_sync_thread\");\n"
                "\tif (IS_ERR(priv->sync_thread)) {\n"
                "\t\tret = PTR_ERR(priv->sync_thread);\n"
                "\t\tdev_err(dev, \"failed to create sync thread %d\\n\", ret);\n"
                "\t\tgoto fail_sync_thread;\n"
                "\t}",
                "\tif (IS_ERR_OR_NULL(priv->tx_dbl)) {\n"
                "\t\tret = priv->tx_dbl ? PTR_ERR(priv->tx_dbl) : -ENODEV;\n"
                "\t\tdev_err(dev, \"failed to get haven tx dbl %d\\n\", ret);\n"
                "\t\tgoto fail_tx_dbl;\n"
                "\t}\n\n"
                "\tpriv->rx_dbl = hh_dbl_rx_register(dbl_label, channel_hh_cb, priv);\n"
                "\tif (IS_ERR_OR_NULL(priv->rx_dbl)) {\n"
                "\t\tret = priv->rx_dbl ? PTR_ERR(priv->rx_dbl) : -ENODEV;\n"
                "\t\tdev_err(dev, \"failed to get haven rx dbl %d\\n\", ret);\n"
                "\t\tgoto fail_rx_dbl;\n"
                "\t}\n"
                "\t/* COS17_NEURON_HH_RECV_FIX */\n"
                "\tdev_set_drvdata(&cdev->dev, priv);\n\n"
                "\t/* Start the thread for syncing with the sender. */\n"
                "\tpriv->sync_thread = kthread_create(channel_sync_thread, priv,\n"
                "\t\t\t\t\t   \"recv_sync_thread\");\n"
                "\tif (IS_ERR(priv->sync_thread)) {\n"
                "\t\tret = PTR_ERR(priv->sync_thread);\n"
                "\t\tpriv->sync_thread = NULL;\n"
                "\t\tdev_set_drvdata(&cdev->dev, NULL);\n"
                "\t\tdev_err(dev, \"failed to create sync thread %d\\n\", ret);\n"
                "\t\tgoto fail_sync_thread;\n"
                "\t}\n"
                "\tget_task_struct(priv->sync_thread);\n"
                "\twake_up_process(priv->sync_thread);",
            ),
            (
                "\t/* Stop it anyway. */\n"
                "\tif (!IS_ERR_OR_NULL(priv->sync_thread))\n"
                "\t\tkthread_stop(priv->sync_thread);\n"
                "\tif (priv->rm_nb.notifier_call)\n"
                "\t\thh_rm_unregister_notifier(&priv->rm_nb);\n"
                "\tiounmap(priv->base);\n"
                "\tdevm_release_mem_region(&cdev->dev, priv->buffer.start,\n"
                "\t\t\t\tresource_size(&priv->buffer));\n\n"
                "\thh_dbl_tx_unregister(priv->tx_dbl);\n"
                "\thh_dbl_rx_unregister(priv->rx_dbl);",
                "\tif (!priv)\n"
                "\t\treturn;\n\n"
                "\tsmp_store_release(&priv->synced, 0);\n"
                "\t/* Stop sync thread before tearing down doorbells and shmem. */\n"
                "\tif (!IS_ERR_OR_NULL(priv->sync_thread)) {\n"
                "\t\tkthread_stop(priv->sync_thread);\n"
                "\t\tput_task_struct(priv->sync_thread);\n"
                "\t\tpriv->sync_thread = NULL;\n"
                "\t}\n"
                "\tif (priv->rm_nb.notifier_call) {\n"
                "\t\thh_rm_unregister_notifier(&priv->rm_nb);\n"
                "\t\tpriv->rm_nb.notifier_call = NULL;\n"
                "\t}\n"
                "\thh_dbl_rx_unregister(priv->rx_dbl);\n"
                "\thh_dbl_tx_unregister(priv->tx_dbl);\n"
                "\tiounmap(priv->base);\n"
                "\tpriv->base = NULL;\n"
                "\tdevm_release_mem_region(&cdev->dev, priv->buffer.start,\n"
                "\t\t\t\tresource_size(&priv->buffer));",
            ),
        ],
    )

    # 7. net/neuron/channel/ch_haven_send.c (7 findings)
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/channel/ch_haven_send.c",
        "/* COS17_R13_W2_NEURON_HH_SEND_FIX */",
        "ch_haven_send.c check skb_copy_bits, harden read_config, formats, OF put, RM reg, kthread lifetime",
        [
            (
                "#include <linux/kthread.h>",
                "#include <linux/kthread.h>\n"
                "#include <linux/sched/task.h> /* COS17_R13_W2_NEURON_HH_SEND_FIX */",
            ),
            (
                "static inline void ring_write_msg(struct neuron_msg_queue *msgq,\n"
                "\t\t\t\t  struct buffer_list src, size_t n)\n"
                "{\n"
                "\toff_t offset = msgq->offset;\n"
                "\tstruct neuron_msg_hdr *hdr;\n"
                "\tvoid *dest;\n\n"
                "\thdr = (struct neuron_msg_hdr *)(msgq->ring_buffer_p + offset);\n\n"
                "\t/* Size index is from 0. */\n"
                "\thdr->size = n - 1;\n\n"
                "\toffset = round_up(offset + PACKET_HEADER_SIZE,\n"
                "\t\t\t  msgq->message_alignment);\n"
                "\tif (offset >= msgq->ring_buffer_len)\n"
                "\t\toffset -= msgq->ring_buffer_len;\n\n"
                "\tdest = msgq->ring_buffer_p + offset;\n\n"
                "\tif (offset + n <= msgq->ring_buffer_len) {\n"
                "\t\tskb_copy_bits(src.head, src.offset, dest, n);\n"
                "\t} else {\n"
                "\t\tsize_t n_1 = msgq->ring_buffer_len - offset;\n"
                "\t\tsize_t n_2 = n - n_1;\n\n"
                "\t\tskb_copy_bits(src.head, src.offset, dest, n_1);\n"
                "\t\tskb_copy_bits(src.head, src.offset + n_1, msgq->ring_buffer_p,\n"
                "\t\t\t      n_2);\n"
                "\t}\n\n"
                "\toffset = round_up(offset + n, msgq->message_alignment);\n"
                "\tif (offset >= msgq->ring_buffer_len)\n"
                "\t\toffset -= msgq->ring_buffer_len;\n\n"
                "\tmsgq->offset = offset;\n"
                "}",
                "static inline int ring_write_msg(struct neuron_msg_queue *msgq,\n"
                "\t\t\t\t struct buffer_list src, size_t n)\n"
                "{\n"
                "\toff_t offset = msgq->offset;\n"
                "\tstruct neuron_msg_hdr *hdr;\n"
                "\tvoid *dest;\n"
                "\tint ret;\n\n"
                "\thdr = (struct neuron_msg_hdr *)(msgq->ring_buffer_p + offset);\n\n"
                "\t/* Size index is from 0. */\n"
                "\thdr->size = n - 1;\n\n"
                "\toffset = round_up(offset + PACKET_HEADER_SIZE,\n"
                "\t\t\t  msgq->message_alignment);\n"
                "\tif (offset >= msgq->ring_buffer_len)\n"
                "\t\toffset -= msgq->ring_buffer_len;\n\n"
                "\tdest = msgq->ring_buffer_p + offset;\n\n"
                "\tif (offset + n <= msgq->ring_buffer_len) {\n"
                "\t\tret = skb_copy_bits(src.head, src.offset, dest, n);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t} else {\n"
                "\t\tsize_t n_1 = msgq->ring_buffer_len - offset;\n"
                "\t\tsize_t n_2 = n - n_1;\n\n"
                "\t\tret = skb_copy_bits(src.head, src.offset, dest, n_1);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\tret = skb_copy_bits(src.head, src.offset + n_1,\n"
                "\t\t\t\t    msgq->ring_buffer_p, n_2);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n\n"
                "\toffset = round_up(offset + n, msgq->message_alignment);\n"
                "\tif (offset >= msgq->ring_buffer_len)\n"
                "\t\toffset -= msgq->ring_buffer_len;\n\n"
                "\tmsgq->offset = offset;\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "\tint prev_empty = 0;",
                "\tint prev_empty = 0, ret;",
            ),
            (
                "\tring_write_msg(msgq, buf, len);",
                "\tret = ring_write_msg(msgq, buf, len);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
            ),
            (
                "\tint ret;\n"
                "\tu32 offset;\n"
                "\tstruct neuron_shmem_channel_header *hdr = priv->base;\n"
                "\tstruct neuron_msg_queue *msgq = &priv->msgq;\n"
                "\tstruct neuron_channel *channel = priv->dev;\n\n"
                "\t/* Clear local offset. */\n"
                "\tmsgq->offset = 0;\n"
                "\t/* Get message_alignment value. */\n"
                "\tmsgq->message_alignment = hdr->message_alignment;\n"
                "\t/* Get ring_buffer_len value. */\n"
                "\tmsgq->ring_buffer_len = hdr->ring_buffer_len;\n"
                "\tif (msgq->ring_buffer_len > resource_size(&priv->buffer))\n"
                "\t\treturn -ECONNRESET;\n"
                "\t/* Get tail_offset, making sure the value is valid. */\n"
                "\toffset = hdr->tail_offset;\n"
                "\tif (offset > resource_size(&priv->buffer))\n"
                "\t\treturn -ECONNRESET;\n"
                "\toffset = array_index_nospec(offset, resource_size(&priv->buffer));\n"
                "\tmsgq->tailp = (u32 *)((u8 *)hdr + offset);\n\n"
                "\tmsgq->space_for_next_p = &hdr->space_for_next;\n"
                "\t/* Get ring_buffer_offset, making sure the value is valid*/\n"
                "\toffset = hdr->ring_buffer_offset;\n"
                "\tif (offset > resource_size(&priv->buffer))\n"
                "\t\treturn -ECONNRESET;\n"
                "\toffset = array_index_nospec(offset, resource_size(&priv->buffer));\n"
                "\tmsgq->ring_buffer_p = (void *)round_up((uintptr_t)hdr + offset,\n"
                "\t\t\t\t\t       msgq->message_alignment);\n\n"
                "\t/* send channel max message size is:\n"
                "\t * 1. From device tree definition if it is not bigger than the receiver\n"
                "\t *    max message size. Or\n"
                "\t * 2. The receiver max message size if not defined.\n"
                "\t */\n"
                "\tif (channel->max_size && channel->max_size > hdr->max_msg_size) {\n"
                "\t\tdev_err(&channel->dev,\n"
                "\t\t\t\"send max message size is bigger than receiver max message size!\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t} else if (channel->max_size == 0) {\n"
                "\t\tchannel->max_size = hdr->max_msg_size;\n"
                "\t}",
                "\tint ret;\n"
                "\tu32 offset, peer_max_size;\n"
                "\tu16 align;\n"
                "\tsize_t buf_size = resource_size(&priv->buffer);\n"
                "\tuintptr_t ring_start;\n"
                "\tsize_t ring_off;\n"
                "\tstruct neuron_shmem_channel_header *hdr = priv->base;\n"
                "\tstruct neuron_msg_queue *msgq = &priv->msgq;\n"
                "\tstruct neuron_channel *channel = priv->dev;\n\n"
                "\t/* Clear local offset. */\n"
                "\tmsgq->offset = 0;\n"
                "\t/* Validate message_alignment from peer header. */\n"
                "\talign = READ_ONCE(hdr->message_alignment);\n"
                "\tif (!align || !is_power_of_2(align) ||\n"
                "\t    align < PACKET_HEADER_SIZE)\n"
                "\t\treturn -ECONNRESET;\n"
                "\tmsgq->message_alignment = align;\n"
                "\t/* Get and validate ring_buffer_len value. */\n"
                "\tmsgq->ring_buffer_len = READ_ONCE(hdr->ring_buffer_len);\n"
                "\tif (!msgq->ring_buffer_len || msgq->ring_buffer_len > buf_size ||\n"
                "\t    !IS_ALIGNED(msgq->ring_buffer_len, align))\n"
                "\t\treturn -ECONNRESET;\n"
                "\t/* Get tail_offset, making sure the value is valid. */\n"
                "\toffset = READ_ONCE(hdr->tail_offset);\n"
                "\tif (buf_size < sizeof(u32) || offset > buf_size - sizeof(u32))\n"
                "\t\treturn -ECONNRESET;\n"
                "\toffset = array_index_nospec(offset, buf_size - sizeof(u32) + 1);\n"
                "\tmsgq->tailp = (u32 *)((u8 *)hdr + offset);\n\n"
                "\tmsgq->space_for_next_p = &hdr->space_for_next;\n"
                "\t/* Get ring_buffer_offset, making sure ring fits in buffer. */\n"
                "\toffset = READ_ONCE(hdr->ring_buffer_offset);\n"
                "\tif (offset > buf_size || msgq->ring_buffer_len > buf_size - offset)\n"
                "\t\treturn -ECONNRESET;\n"
                "\toffset = array_index_nospec(offset, buf_size);\n"
                "\tring_start = round_up((uintptr_t)hdr + offset, align);\n"
                "\tring_off = ring_start - (uintptr_t)hdr;\n"
                "\tif (ring_off > buf_size ||\n"
                "\t    msgq->ring_buffer_len > buf_size - ring_off)\n"
                "\t\treturn -ECONNRESET;\n"
                "\tmsgq->ring_buffer_p = (void *)ring_start;\n\n"
                "\t/* send channel max message size is:\n"
                "\t * 1. From device tree definition if it is not bigger than the receiver\n"
                "\t *    max message size. Or\n"
                "\t * 2. The receiver max message size if not defined.\n"
                "\t */\n"
                "\tpeer_max_size = READ_ONCE(hdr->max_msg_size);\n"
                "\tif (channel->max_size && channel->max_size > peer_max_size) {\n"
                "\t\tdev_err(&channel->dev,\n"
                "\t\t\t\"send max message size is bigger than receiver max message size!\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t} else if (channel->max_size == 0) {\n"
                "\t\tchannel->max_size = peer_max_size;\n"
                "\t}",
            ),
            (
                "\t\tpr_err(\"hyp_assign_phys failed addr=%x size=%u err=%d\\n\",\n"
                "\t\t       priv->buffer.start, resource_size(&priv->buffer), ret);",
                "\t\tpr_err(\"hyp_assign_phys failed addr=%llx size=%llu err=%d\\n\",\n"
                "\t\t       (unsigned long long)priv->buffer.start,\n"
                "\t\t       (unsigned long long)resource_size(&priv->buffer), ret);",
            ),
            (
                "\twhile ((np = of_find_compatible_node(np, NULL, compat))) {\n"
                "\t\tret = of_property_read_u32(np, \"qcom,label\", &label);\n"
                "\t\tif (ret) {\n"
                "\t\t\tof_node_put(np);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tif (label == priv->haven_label)\n"
                "\t\t\tbreak;\n\n"
                "\t\tof_node_put(np);\n"
                "\t}",
                "\twhile ((np = of_find_compatible_node(np, NULL, compat))) {\n"
                "\t\tret = of_property_read_u32(np, \"qcom,label\", &label);\n"
                "\t\tif (ret)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (label == priv->haven_label)\n"
                "\t\t\tbreak;\n"
                "\t}",
            ),
            (
                "\tif (!priv->buffer.start || size % PAGE_SIZE) {\n"
                "\t\tdev_err(dev, \"invalid memory region: start:%llx, size:%llx\\n\",\n"
                "\t\t\tpriv->buffer.start, size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (!priv->buffer.start || !size || size % PAGE_SIZE) {\n"
                "\t\tdev_err(dev, \"invalid memory region: start:%llx, size:%llx\\n\",\n"
                "\t\t\t(unsigned long long)priv->buffer.start,\n"
                "\t\t\t(unsigned long long)size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\t\tpriv->rm_nb.notifier_call = channel_hh_rm_cb;\n"
                "\t\tpriv->rm_nb.priority = INT_MAX;\n"
                "\t\thh_rm_register_notifier(&priv->rm_nb);",
                "\t\tpriv->rm_nb.notifier_call = channel_hh_rm_cb;\n"
                "\t\tpriv->rm_nb.priority = INT_MAX;\n"
                "\t\tret = hh_rm_register_notifier(&priv->rm_nb);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(dev, \"failed to register rm notifier %d\\n\",\n"
                "\t\t\t\tret);\n"
                "\t\t\tpriv->rm_nb.notifier_call = NULL;\n"
                "\t\t\tiounmap(priv->base);\n"
                "\t\t\tpriv->base = NULL;\n"
                "\t\t\treturn ret;\n"
                "\t\t}",
            ),
            (
                "\tif (IS_ERR_OR_NULL(priv->tx_dbl)) {\n"
                "\t\tret = PTR_ERR(priv->tx_dbl);\n"
                "\t\tdev_err(dev, \"failed to get haven tx dbl %d\\n\", ret);\n"
                "\t\tgoto fail_tx_dbl;\n"
                "\t}\n\n"
                "\tpriv->rx_dbl = hh_dbl_rx_register(dbl_label, channel_hh_cb, priv);\n"
                "\tif (IS_ERR_OR_NULL(priv->rx_dbl)) {\n"
                "\t\tret = PTR_ERR(priv->rx_dbl);\n"
                "\t\tdev_err(dev, \"failed to get haven rx dbl %d\\n\", ret);\n"
                "\t\tgoto fail_rx_dbl;\n"
                "\t}\n"
                "\t/* COS17_NEURON_HH_SEND_FIX */\n"
                "\tdev_set_drvdata(dev, priv);\n\n"
                "\t/* Start the thread for syncing with the receiver. */\n"
                "\tpriv->sync_thread = kthread_run(channel_sync_thread, priv,\n"
                "\t\t\t\t\t\"send_sync_thread\");\n"
                "\tif (IS_ERR(priv->sync_thread)) {\n"
                "\t\tret = PTR_ERR(priv->sync_thread);\n"
                "\t\tdev_err(dev, \"failed to create sync thread %d\\n\", ret);\n"
                "\t\tgoto fail_sync_thread;\n"
                "\t}",
                "\tif (IS_ERR_OR_NULL(priv->tx_dbl)) {\n"
                "\t\tret = priv->tx_dbl ? PTR_ERR(priv->tx_dbl) : -ENODEV;\n"
                "\t\tdev_err(dev, \"failed to get haven tx dbl %d\\n\", ret);\n"
                "\t\tgoto fail_tx_dbl;\n"
                "\t}\n\n"
                "\tpriv->rx_dbl = hh_dbl_rx_register(dbl_label, channel_hh_cb, priv);\n"
                "\tif (IS_ERR_OR_NULL(priv->rx_dbl)) {\n"
                "\t\tret = priv->rx_dbl ? PTR_ERR(priv->rx_dbl) : -ENODEV;\n"
                "\t\tdev_err(dev, \"failed to get haven rx dbl %d\\n\", ret);\n"
                "\t\tgoto fail_rx_dbl;\n"
                "\t}\n"
                "\t/* COS17_NEURON_HH_SEND_FIX */\n"
                "\tdev_set_drvdata(dev, priv);\n\n"
                "\t/* Start the thread for syncing with the receiver. */\n"
                "\tpriv->sync_thread = kthread_create(channel_sync_thread, priv,\n"
                "\t\t\t\t\t   \"send_sync_thread\");\n"
                "\tif (IS_ERR(priv->sync_thread)) {\n"
                "\t\tret = PTR_ERR(priv->sync_thread);\n"
                "\t\tpriv->sync_thread = NULL;\n"
                "\t\tdev_set_drvdata(dev, NULL);\n"
                "\t\tdev_err(dev, \"failed to create sync thread %d\\n\", ret);\n"
                "\t\tgoto fail_sync_thread;\n"
                "\t}\n"
                "\tget_task_struct(priv->sync_thread);\n"
                "\twake_up_process(priv->sync_thread);",
            ),
            (
                "\t/* Stop it anyway. */\n"
                "\tif (!IS_ERR_OR_NULL(priv->sync_thread))\n"
                "\t\tkthread_stop(priv->sync_thread);\n"
                "\tif (priv->rm_nb.notifier_call)\n"
                "\t\thh_rm_unregister_notifier(&priv->rm_nb);\n"
                "\tiounmap(priv->base);\n"
                "\tdevm_release_mem_region(&cdev->dev, priv->buffer.start,\n"
                "\t\t\t\tresource_size(&priv->buffer));\n\n"
                "\thh_dbl_tx_unregister(priv->tx_dbl);\n"
                "\thh_dbl_rx_unregister(priv->rx_dbl);",
                "\tif (!priv)\n"
                "\t\treturn;\n\n"
                "\tsmp_store_release(&priv->synced, 0);\n"
                "\t/* Stop sync thread before tearing down doorbells and shmem. */\n"
                "\tif (!IS_ERR_OR_NULL(priv->sync_thread)) {\n"
                "\t\tkthread_stop(priv->sync_thread);\n"
                "\t\tput_task_struct(priv->sync_thread);\n"
                "\t\tpriv->sync_thread = NULL;\n"
                "\t}\n"
                "\tif (priv->rm_nb.notifier_call) {\n"
                "\t\thh_rm_unregister_notifier(&priv->rm_nb);\n"
                "\t\tpriv->rm_nb.notifier_call = NULL;\n"
                "\t}\n"
                "\thh_dbl_rx_unregister(priv->rx_dbl);\n"
                "\thh_dbl_tx_unregister(priv->tx_dbl);\n"
                "\tiounmap(priv->base);\n"
                "\tpriv->base = NULL;\n"
                "\tdevm_release_mem_region(&cdev->dev, priv->buffer.start,\n"
                "\t\t\t\tresource_size(&priv->buffer));",
            ),
        ],
    )

    # 8. net/neuron/protocol/prot_block_server.c (6 findings)
    apply_anchor_patch(
        kroot,
        patch_file,
        "net/neuron/protocol/prot_block_server.c",
        "/* COS17_R13_W2_NEURON_BLK_SRV_FIX */",
        "prot_block_server.c fix bit indices, param/skb leaks, sector_size, mul overflow, kthread lifetime",
        [
            (
                "#include <linux/kthread.h>",
                "#include <linux/kthread.h>\n"
                "#include <linux/log2.h> /* COS17_R13_W2_NEURON_BLK_SRV_FIX */\n"
                "#include <linux/sched/task.h>",
            ),
            (
                "\tconst struct neuron_block_param *param;",
                "\tconst struct neuron_block_param *param = NULL;",
            ),
            (
                "\t\tclear_bit(EVENT_BIT(EV_BD_PARAMS), &kdata->wakeups);",
                "\t\tclear_bit(CHANNEL_COUNT + EV_BD_PARAMS, &kdata->wakeups);",
            ),
            (
                "\tif (kthread_should_stop())\n"
                "\t\treturn 0;\n\n"
                "\t/* Save the logical sector size; the protocol will need it later */\n"
                "\tsector_size = param->logical_block_size;\n\n"
                "\t/* COS17_NEURON_BLK_SRV_FIX */\n"
                "\tif (param->logical_block_size > c_in->max_size ||\n"
                "\t    param->logical_block_size > c_out->max_size) {\n"
                "\t\tkfree(param);\n"
                "\t\treturn -EPROTO;\n"
                "\t}",
                "\tif (kthread_should_stop()) {\n"
                "\t\tkfree(param);\n"
                "\t\treturn 0;\n"
                "\t}\n\n"
                "\t/* Save the logical sector size; the protocol will need it later */\n"
                "\tsector_size = param->logical_block_size;\n\n"
                "\t/* COS17_NEURON_BLK_SRV_FIX */\n"
                "\tif (!sector_size || !is_power_of_2(sector_size) ||\n"
                "\t    param->logical_block_size > c_in->max_size ||\n"
                "\t    param->logical_block_size > c_out->max_size) {\n"
                "\t\tkfree(param);\n"
                "\t\treturn -EPROTO;\n"
                "\t}",
            ),
            (
                "\t\tclear_bit(CHANNEL_BIT(C_OUT), &kdata->wakeups);",
                "\t\tclear_bit(C_OUT, &kdata->wakeups);",
            ),
            (
                "\t\t\tif (req->req_type == NEURON_BLOCK_REQUEST_WRITE)\n"
                "\t\t\t\tsize = req->sectors * sector_size;\n"
                "\t\t\telse if (req->req_type ==\n"
                "\t\t\t\t\tNEURON_BLOCK_REQUEST_WRITE_SAME)\n"
                "\t\t\t\tsize = sector_size;\n"
                "\t\t\telse\n"
                "\t\t\t\tsize = 0;\n\n"
                "\t\t\tif (size > 0) {\n"
                "\t\t\t\tWARN_ON(skb_req_data);\n"
                "\t\t\t\tskb_req_data = neuron_alloc_pskb(size,\n"
                "\t\t\t\t\t\t\t\t GFP_KERNEL);\n"
                "\t\t\t\tif (IS_ERR(skb_req_data)) {\n"
                "\t\t\t\t\tret = PTR_ERR(skb_req_data);\n"
                "\t\t\t\t\tgoto fail;\n"
                "\t\t\t\t}",
                "\t\t\tif (req->req_type == NEURON_BLOCK_REQUEST_WRITE) {\n"
                "\t\t\t\tif (check_mul_overflow((size_t)req->sectors,\n"
                "\t\t\t\t\t\t       sector_size, &size) ||\n"
                "\t\t\t\t    size > INT_MAX) {\n"
                "\t\t\t\t\tdev_err(&prot->dev,\n"
                "\t\t\t\t\t\t\"Invalid write size: %u * %zu\\n\",\n"
                "\t\t\t\t\t\treq->sectors, sector_size);\n"
                "\t\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\t\tgoto fail;\n"
                "\t\t\t\t}\n"
                "\t\t\t} else if (req->req_type ==\n"
                "\t\t\t\t\tNEURON_BLOCK_REQUEST_WRITE_SAME)\n"
                "\t\t\t\tsize = sector_size;\n"
                "\t\t\telse\n"
                "\t\t\t\tsize = 0;\n\n"
                "\t\t\tif (size > 0) {\n"
                "\t\t\t\tWARN_ON(skb_req_data);\n"
                "\t\t\t\tskb_req_data = neuron_alloc_pskb(size,\n"
                "\t\t\t\t\t\t\t\t GFP_KERNEL);\n"
                "\t\t\t\tif (IS_ERR(skb_req_data)) {\n"
                "\t\t\t\t\tret = PTR_ERR(skb_req_data);\n"
                "\t\t\t\t\tskb_req_data = NULL;\n"
                "\t\t\t\t\tgoto fail;\n"
                "\t\t\t\t}",
            ),
            (
                "\tconsume_skb(skb_req);\n"
                "\tconsume_skb(skb_resp);\n\n"
                "\treturn 0;",
                "\tconsume_skb(skb_req);\n"
                "\tif (skb_req_data)\n"
                "\t\tkfree_skb(skb_req_data);\n"
                "\tconsume_skb(skb_resp);\n"
                "\tif (skb_resp_data)\n"
                "\t\tkfree_skb(skb_resp_data);\n\n"
                "\treturn 0;",
            ),
            (
                "\tkdata->thread = kthread_run(protocol_block_server_thread, protocol_dev,\n"
                "\t\t\t\t    \"%s\", dev_name(&protocol_dev->dev));\n"
                "\tif (IS_ERR(kdata->thread)) {\n"
                "\t\tint ret = PTR_ERR(kdata->thread);\n\n"
                "\t\tdev_set_drvdata(&protocol_dev->dev, NULL);\n"
                "\t\tkfree(kdata);\n"
                "\t\treturn ret;\n"
                "\t}\n\n"
                "\treturn 0;",
                "\tkdata->thread = kthread_create(protocol_block_server_thread,\n"
                "\t\t\t\t       protocol_dev, \"%s\",\n"
                "\t\t\t\t       dev_name(&protocol_dev->dev));\n"
                "\tif (IS_ERR(kdata->thread)) {\n"
                "\t\tint ret = PTR_ERR(kdata->thread);\n\n"
                "\t\tkdata->thread = NULL;\n"
                "\t\tdev_set_drvdata(&protocol_dev->dev, NULL);\n"
                "\t\tkfree(kdata);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tget_task_struct(kdata->thread);\n"
                "\twake_up_process(kdata->thread);\n\n"
                "\treturn 0;",
            ),
            (
                "\tkdata = dev_get_drvdata(&protocol_dev->dev);\n"
                "\tkthread_stop(kdata->thread);\n"
                "\tdev_set_drvdata(&protocol_dev->dev, NULL);\n"
                "\tkfree(kdata);",
                "\tkdata = dev_get_drvdata(&protocol_dev->dev);\n"
                "\tif (!kdata)\n"
                "\t\treturn;\n"
                "\tif (!IS_ERR_OR_NULL(kdata->thread)) {\n"
                "\t\tkthread_stop(kdata->thread);\n"
                "\t\tput_task_struct(kdata->thread);\n"
                "\t\tkdata->thread = NULL;\n"
                "\t}\n"
                "\tdev_set_drvdata(&protocol_dev->dev, NULL);\n"
                "\tkfree(kdata);",
            ),
        ],
    )

    # 9. drivers/tty/hvc/hvc_haven.c (4 findings)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/tty/hvc/hvc_haven.c",
        "/* COS17_R13_W2_HVC_HAVEN_FIX */",
        "hvc_haven.c validate msg/vm_name/count, lock kfifo_reset, add hangup op, cancel work",
        [
            (
                "\tif (cmd != HH_RM_NOTIF_VM_CONSOLE_CHARS)\n"
                "\t\treturn NOTIFY_DONE;\n\n"
                "\tret = hh_rm_get_vm_name(msg->vmid, &vm_name);\n"
                "\tif (ret) {\n"
                "\t\tpr_warn_ratelimited(\"don't know VMID %d ret: %d\\n\", msg->vmid,\n"
                "\t\t\t\t    ret);\n"
                "\t\treturn NOTIFY_OK;\n"
                "\t}",
                "\t/* COS17_R13_W2_HVC_HAVEN_FIX */\n"
                "\tif (cmd != HH_RM_NOTIF_VM_CONSOLE_CHARS || !msg)\n"
                "\t\treturn NOTIFY_DONE;\n\n"
                "\tret = hh_rm_get_vm_name(msg->vmid, &vm_name);\n"
                "\tif (ret || (unsigned int)vm_name >= HH_VM_MAX) {\n"
                "\t\tpr_warn_ratelimited(\"don't know VMID %d ret: %d\\n\", msg->vmid,\n"
                "\t\t\t\t    ret);\n"
                "\t\treturn NOTIFY_OK;\n"
                "\t}",
            ),
            (
                "\tif (hvc_poll(hh_hvc_data[vm_name].hvc))\n"
                "\t\thvc_kick();",
                "\tif (hh_hvc_data[vm_name].hvc && hvc_poll(hh_hvc_data[vm_name].hvc))\n"
                "\t\thvc_kick();",
            ),
            (
                "\t\tif (count <= 0)\n"
                "\t\t\tcontinue;",
                "\t\tif (count <= 0)\n"
                "\t\t\tbreak;",
            ),
            (
                "\tif (vm_name < 0 || vm_name >= HH_VM_MAX)\n"
                "\t\treturn -EINVAL;\n\n"
                "\treturn kfifo_out_spinlocked(&hh_hvc_data[vm_name].get_fifo,",
                "\tif (vm_name < 0 || vm_name >= HH_VM_MAX || count < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!count)\n"
                "\t\treturn 0;\n\n"
                "\treturn kfifo_out_spinlocked(&hh_hvc_data[vm_name].get_fifo,",
            ),
            (
                "\tif (vm_name < 0 || vm_name >= HH_VM_MAX)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tret = kfifo_in_spinlocked(&hh_hvc_data[vm_name].put_fifo,",
                "\tif (vm_name < 0 || vm_name >= HH_VM_MAX || count < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!count)\n"
                "\t\treturn 0;\n\n"
                "\tret = kfifo_in_spinlocked(&hh_hvc_data[vm_name].put_fifo,",
            ),
            (
                "\tint ret;\n"
                "\thh_vmid_t vmid;\n\n"
                "#ifdef CONFIG_HVC_HAVEN_CONSOLE\n"
                "\t/* tty layer is opening, but kernel has already opened for printk */",
                "\tint ret;\n"
                "\thh_vmid_t vmid;\n\n"
                "\tif (vm_name < 0 || vm_name >= HH_VM_MAX)\n"
                "\t\treturn -EINVAL;\n\n"
                "#ifdef CONFIG_HVC_HAVEN_CONSOLE\n"
                "\t/* tty layer is opening, but kernel has already opened for printk */",
            ),
            (
                "\tint ret;\n"
                "\thh_vmid_t vmid;\n\n"
                "\tif (vm_name < 0 || vm_name >= HH_VM_MAX)\n"
                "\t\treturn;",
                "\tint ret;\n"
                "\tunsigned long flags;\n"
                "\thh_vmid_t vmid;\n\n"
                "\tif (vm_name < 0 || vm_name >= HH_VM_MAX)\n"
                "\t\treturn;",
            ),
            (
                "\tkfifo_reset(&hh_hvc_data[vm_name].get_fifo);",
                "\tspin_lock_irqsave(&fifo_lock, flags);\n"
                "\tkfifo_reset(&hh_hvc_data[vm_name].get_fifo);\n"
                "\tspin_unlock_irqrestore(&fifo_lock, flags);",
            ),
            (
                "\t.notifier_del = hh_hvc_notify_del,\n"
                "};",
                "\t.notifier_del = hh_hvc_notify_del,\n"
                "\t.notifier_hangup = hh_hvc_notify_del,\n"
                "};",
            ),
            (
                "\t\tret = PTR_ERR_OR_ZERO(prv->hvc);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto bail;",
                "\t\tret = PTR_ERR_OR_ZERO(prv->hvc);\n"
                "\t\tif (ret) {\n"
                "\t\t\tprv->hvc = NULL;\n"
                "\t\t\tgoto bail;\n"
                "\t\t}",
            ),
            (
                "bail:\n"
                "\tfor (--i; i >= 0; i--) {\n"
                "\t\thvc_remove(hh_hvc_data[i].hvc);\n"
                "\t\thh_hvc_data[i].hvc = NULL;\n"
                "\t}",
                "bail:\n"
                "\tfor (--i; i >= 0; i--) {\n"
                "\t\thvc_remove(hh_hvc_data[i].hvc);\n"
                "\t\thh_hvc_data[i].hvc = NULL;\n"
                "\t\tcancel_work_sync(&hh_hvc_data[i].put_work);\n"
                "\t}",
            ),
            (
                "\tfor (i = 0; i < HH_VM_MAX; i++)\n"
                "\t\tif (hh_hvc_data[i].hvc) {\n"
                "\t\t\thvc_remove(hh_hvc_data[i].hvc);\n"
                "\t\t\thh_hvc_data[i].hvc = NULL;\n"
                "\t\t}",
                "\tfor (i = 0; i < HH_VM_MAX; i++) {\n"
                "\t\tif (hh_hvc_data[i].hvc) {\n"
                "\t\t\thvc_remove(hh_hvc_data[i].hvc);\n"
                "\t\t\thh_hvc_data[i].hvc = NULL;\n"
                "\t\t}\n"
                "\t\tcancel_work_sync(&hh_hvc_data[i].put_work);\n"
                "\t}",
            ),
        ],
    )

    # 10. drivers/hwmon/qti_amoled_ecm.c (7 findings)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/hwmon/qti_amoled_ecm.c",
        "/* COS17_R13_W2_QTI_AMOLED_ECM_FIX */",
        "qti_amoled_ecm.c fix formats, work/lock races, IRQ unlock bug, DT bounds, DRM/remove cleanup",
        [
            (
                "\t\tpr_debug(\"Wrote %#x to %#x\\n\", *ptr++, offset + i);",
                "\t\t/* COS17_R13_W2_QTI_AMOLED_ECM_FIX */\n"
                "\t\tpr_debug(\"Wrote %#x to %#zx\\n\", *ptr++, offset + i);",
            ),
            (
                "\tcancel_delayed_work(&ecm->average_work);\n\n"
                "\tecm->data.avg_current = 0;\n"
                "\tecm->data.m_cumulative = 0;\n"
                "\tecm->data.num_m_samples = 0;\n"
                "\tecm->data.mode = ECM_MODE_IDLE;\n\n"
                "\tecm->abort = false;\n"
                "\tecm->enable = false;",
                "\tWRITE_ONCE(ecm->abort, false);\n"
                "\tWRITE_ONCE(ecm->enable, false);\n"
                "\tcancel_delayed_work_sync(&ecm->average_work);\n\n"
                "\tmutex_lock(&ecm->sdam_lock);\n"
                "\tecm->data.avg_current = 0;\n"
                "\tecm->data.m_cumulative = 0;\n"
                "\tecm->data.num_m_samples = 0;\n"
                "\tecm->data.mode = ECM_MODE_IDLE;\n"
                "\tmutex_unlock(&ecm->sdam_lock);",
            ),
            (
                "\t\tpr_warn_ratelimited(\"Invalid data, num_m_samples=%u m_cumulative:%u\\n\",",
                "\t\tpr_warn_ratelimited(\"Invalid data, num_m_samples=%u m_cumulative:%llu\\n\",",
            ),
            (
                "\tmutex_unlock(&ecm->sdam_lock);\n\n"
                "\t/*\n"
                "\t * If ECM is not aborted and still enabled, run it one more time\n"
                "\t */\n\n"
                "\tif (!ecm->abort && ecm->enable)\n"
                "\t\tschedule_delayed_work(&ecm->average_work,\n"
                "\t\t\tmsecs_to_jiffies(ecm->data.time_period_ms));",
                "\t/*\n"
                "\t * If ECM is not aborted and still enabled, run it one more time\n"
                "\t */\n"
                "\tif (!READ_ONCE(ecm->abort) && READ_ONCE(ecm->enable))\n"
                "\t\tschedule_delayed_work(&ecm->average_work,\n"
                "\t\t\tmsecs_to_jiffies(data->time_period_ms));\n\n"
                "\tmutex_unlock(&ecm->sdam_lock);",
            ),
            (
                "\t\tpr_err(\"Failed to read SDAM index, rc=%d\\n\", rc);\n"
                "\t\tgoto irq_exit;\n"
                "\t}\n\n"
                "\tpr_debug(\"sdam_num:%d sdam_index:%#x\\n\", sdam_num, sdam_index);\n\n"
                "\tsdam_start = ecm->sdam[sdam_num].start_addr;\n"
                "\tmax_samples = (ECM_SDAM_SAMPLE_END_ADDR + 1 - sdam_start) / 2;\n"
                "\tnum_ecm_samples = (sdam_index + 1 - sdam_start) / 2;\n\n"
                "\tif (!num_ecm_samples || (num_ecm_samples > max_samples)) {",
                "\t\tpr_err(\"Failed to read SDAM index, rc=%d\\n\", rc);\n"
                "\t\treturn IRQ_HANDLED;\n"
                "\t}\n\n"
                "\tpr_debug(\"sdam_num:%d sdam_index:%#x\\n\", sdam_num, sdam_index);\n\n"
                "\tsdam_start = ecm->sdam[sdam_num].start_addr;\n"
                "\tif (sdam_index < sdam_start ||\n"
                "\t    sdam_index > ECM_SDAM_SAMPLE_END_ADDR) {\n"
                "\t\tpr_err(\"Invalid SDAM index:%#x (start:%#x end:%#x)\\n\",\n"
                "\t\t       sdam_index, sdam_start, ECM_SDAM_SAMPLE_END_ADDR);\n"
                "\t\treturn IRQ_HANDLED;\n"
                "\t}\n"
                "\tmax_samples = (ECM_SDAM_SAMPLE_END_ADDR + 1 - sdam_start) / 2;\n"
                "\tnum_ecm_samples = (sdam_index + 1 - sdam_start) / 2;\n\n"
                "\tif (num_ecm_samples <= 0 || (num_ecm_samples > max_samples)) {",
            ),
            (
                "\t\tpr_err(\"Error, No ECM samples captured. Cumulative:%lu\\n\",",
                "\t\tpr_err(\"Error, No ECM samples captured. Cumulative:%llu\\n\",",
            ),
            (
                "\tif (rc < 0) {\n"
                "\t\tpr_err(\"Could not find nvmem device\\n\");\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tecm->num_sdams = rc;",
                "\tif (rc < 0) {\n"
                "\t\tpr_err(\"Could not find nvmem device\\n\");\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\tif (rc < 1 || rc > 2) {\n"
                "\t\tpr_err(\"Invalid nvmem-names count %d (expected 1..2)\\n\", rc);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tecm->num_sdams = rc;",
            ),
            (
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"Failed to get irq for ecm sdam, err=%d\\n\", rc);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
                "\t\tif (rc < 0) {\n"
                "\t\t\tif (rc != -EPROBE_DEFER)\n"
                "\t\t\t\tpr_err(\"Failed to get irq for ecm sdam, err=%d\\n\",\n"
                "\t\t\t\t       rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
            ),
            (
                "\tpr_debug(\"DRM event received: %d\\n\", event);\n"
                "\tif (event != DRM_PANEL_EVENT_BLANK)\n"
                "\t\treturn NOTIFY_DONE;\n\n"
                "\tblank = *(int *)evdata->data;\n"
                "\tif (blank == DRM_PANEL_BLANK_POWERDOWN && ecm->enable) {\n"
                "\t\trc = amoled_ecm_disable(ecm);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"Failed to disable ECM for display BLANK, rc=%d\\n\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n\n"
                "\t\tecm->reenable = true;\n"
                "\t\tpr_debug(\"Disabled ECM for display BLANK\\n\");\n"
                "\t} else if (blank == DRM_PANEL_BLANK_UNBLANK && ecm->reenable) {\n"
                "\t\trc = amoled_ecm_enable(ecm);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"Failed to reenable ECM for display UNBLANK, rc=%d\\n\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
                "\tpr_debug(\"DRM event received: %lu\\n\", event);\n"
                "\tif (event != DRM_PANEL_EVENT_BLANK || !evdata || !evdata->data)\n"
                "\t\treturn NOTIFY_DONE;\n\n"
                "\tblank = *(int *)evdata->data;\n"
                "\tif (blank == DRM_PANEL_BLANK_POWERDOWN && ecm->enable) {\n"
                "\t\trc = amoled_ecm_disable(ecm);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"Failed to disable ECM for display BLANK, rc=%d\\n\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\treturn NOTIFY_DONE;\n"
                "\t\t}\n\n"
                "\t\tecm->reenable = true;\n"
                "\t\tpr_debug(\"Disabled ECM for display BLANK\\n\");\n"
                "\t} else if (blank == DRM_PANEL_BLANK_UNBLANK && ecm->reenable) {\n"
                "\t\trc = amoled_ecm_enable(ecm);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tpr_err(\"Failed to reenable ECM for display UNBLANK, rc=%d\\n\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\treturn NOTIFY_DONE;\n"
                "\t\t}",
            ),
            (
                "\tfor (i = 0; i < ecm->num_sdams; i++) {\n"
                "\t\trc = devm_request_threaded_irq(ecm->dev, ecm->sdam[i].irq,\n"
                "\t\t\t\tNULL, sdam_full_irq_handler,\n"
                "\t\t\t\tIRQF_ONESHOT, ecm->sdam[i].irq_name, ecm);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Failed to request IRQ(%s), rc=%d\\n\",\n"
                "\t\t\t\tecm->sdam[i].irq_name, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n\n"
                "\t\tecm->sdam[i].start_addr = i ? ECM_SDAMX_SAMPLE_START_ADDR\n"
                "\t\t\t\t: ECM_SDAM0_SAMPLE_START_ADDR;\n"
                "\t}\n\n"
                "\thwmon_dev = devm_hwmon_device_register_with_groups(&pdev->dev,\n"
                "\t\t\t\t\"amoled_ecm\", ecm, amoled_ecm_groups);\n"
                "\tif (IS_ERR_OR_NULL(hwmon_dev)) {\n"
                "\t\trc = PTR_ERR(hwmon_dev);\n"
                "\t\tpr_err(\"failed to register hwmon device for amoled-ecm, rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}\n\n"
                "\treturn qti_amoled_register_drm_notifier(ecm);\n"
                "}\n\n"
                "static int qti_amoled_ecm_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct amoled_ecm *ecm = dev_get_drvdata(&pdev->dev);\n\n"
                "\treturn qti_amoled_unregister_drm_notifier(ecm);\n"
                "}",
                "\tfor (i = 0; i < ecm->num_sdams; i++) {\n"
                "\t\tecm->sdam[i].start_addr = i ? ECM_SDAMX_SAMPLE_START_ADDR\n"
                "\t\t\t\t: ECM_SDAM0_SAMPLE_START_ADDR;\n\n"
                "\t\trc = devm_request_threaded_irq(ecm->dev, ecm->sdam[i].irq,\n"
                "\t\t\t\tNULL, sdam_full_irq_handler,\n"
                "\t\t\t\tIRQF_ONESHOT, ecm->sdam[i].irq_name, ecm);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(&pdev->dev, \"Failed to request IRQ(%s), rc=%d\\n\",\n"
                "\t\t\t\tecm->sdam[i].irq_name, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\thwmon_dev = devm_hwmon_device_register_with_groups(&pdev->dev,\n"
                "\t\t\t\t\"amoled_ecm\", ecm, amoled_ecm_groups);\n"
                "\tif (IS_ERR_OR_NULL(hwmon_dev)) {\n"
                "\t\trc = hwmon_dev ? PTR_ERR(hwmon_dev) : -ENODEV;\n"
                "\t\tpr_err(\"failed to register hwmon device for amoled-ecm, rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}\n\n"
                "\trc = qti_amoled_register_drm_notifier(ecm);\n"
                "\tif (rc < 0)\n"
                "\t\tcancel_delayed_work_sync(&ecm->average_work);\n\n"
                "\treturn rc;\n"
                "}\n\n"
                "static int qti_amoled_ecm_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct amoled_ecm *ecm = dev_get_drvdata(&pdev->dev);\n"
                "\tint rc;\n\n"
                "\trc = qti_amoled_unregister_drm_notifier(ecm);\n"
                "\tif (ecm->enable)\n"
                "\t\tamoled_ecm_disable(ecm);\n"
                "\telse\n"
                "\t\tcancel_delayed_work_sync(&ecm->average_work);\n\n"
                "\treturn rc;\n"
                "}",
            ),
        ],
    )

    # 11. drivers/pwm/pwm-qti-lpg.c (8 findings)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/pwm/pwm-qti-lpg.c",
        "/* COS17_R13_W2_PWM_QTI_LPG_FIX */",
        "pwm-qti-lpg.c fix SDAM/LUT bounds, period calc, div0, PBS err, DT puts/indices, kzalloc, remove order",
        [
            (
                "\tif (addr >= SDAM_LUT_COUNT_MAX)\n"
                "\t\treturn -EINVAL;",
                "\t/* COS17_R13_W2_PWM_QTI_LPG_FIX */\n"
                "\tif (addr >= SDAM_LUT_COUNT_MAX ||\n"
                "\t    length > SDAM_LUT_COUNT_MAX - addr)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (length > lpg->max_pattern_length) {\n"
                "\t\tdev_err(lpg->chip->dev, \"new pattern length (%d) larger than predefined (%d)\\n\",\n"
                "\t\t\t\tlength, lpg->max_pattern_length);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\t/* Program LUT pattern */\n"
                "\tmutex_lock(&lut->lock);\n"
                "\taddr = lpg->ramp_config.lo_idx;",
                "\tif (length > lpg->max_pattern_length || length > SDAM_LUT_COUNT_MAX) {\n"
                "\t\tdev_err(lpg->chip->dev, \"new pattern length (%d) larger than predefined (%d)\\n\",\n"
                "\t\t\t\tlength, lpg->max_pattern_length);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\t/* Program LUT pattern */\n"
                "\tmutex_lock(&lut->lock);\n"
                "\taddr = lpg->ramp_config.lo_idx;",
            ),
            (
                "\tif (length > lpg->max_pattern_length) {\n"
                "\t\tdev_err(lpg->chip->dev, \"new pattern length (%d) larger than predefined (%d)\\n\",\n"
                "\t\t\t\tlength, lpg->max_pattern_length);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\t/* Program LUT pattern */\n"
                "\tmutex_lock(&lut->lock);\n"
                "\taddr = REG_LPG_LUT_1_LSB + lpg->ramp_config.lo_idx * 2;",
                "\tif (length > lpg->max_pattern_length || length > LPG_LUT_COUNT_MAX) {\n"
                "\t\tdev_err(lpg->chip->dev, \"new pattern length (%d) larger than predefined (%d)\\n\",\n"
                "\t\t\t\tlength, lpg->max_pattern_length);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\t/* Program LUT pattern */\n"
                "\tmutex_lock(&lut->lock);\n"
                "\taddr = REG_LPG_LUT_1_LSB + lpg->ramp_config.lo_idx * 2;",
            ),
            (
                "\tstruct lpg_pwm_config configs[NUM_PWM_SIZE];",
                "\tstruct lpg_pwm_config configs[NUM_PWM_SIZE] = { 0 };",
            ),
            (
                "\tfor (; n < ARRAY_SIZE(pwm_size); n++) {\n"
                "\t\tpwm_clk_period_ns = period_ns >> pwm_size[n];",
                "\tfor (; n < ARRAY_SIZE(pwm_size); n++) {\n"
                "\t\tmin_clk_delta_ns = U64_MAX;\n"
                "\t\tpwm_clk_period_ns = period_ns >> pwm_size[n];",
            ),
            (
                "\t\t\t\t\tclk_delta_ns = abs(pwm_clk_period_ns\n"
                "\t\t\t\t\t\t- clk_period_ns);",
                "\t\t\t\t\tclk_delta_ns = (pwm_clk_period_ns >=\n"
                "\t\t\t\t\t\t\tclk_period_ns) ?\n"
                "\t\t\t\t\t\t(pwm_clk_period_ns -\n"
                "\t\t\t\t\t\t clk_period_ns) :\n"
                "\t\t\t\t\t\t(clk_period_ns -\n"
                "\t\t\t\t\t\t pwm_clk_period_ns);",
            ),
            (
                "\tif (duty_ns > period_ns) {\n"
                "\t\tdev_err(lpg->chip->dev, \"Duty %lluns is larger than period %lluns\\n\",\n"
                "\t\t\t\t\t\tduty_ns, period_ns);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (!period_ns || duty_ns > period_ns) {\n"
                "\t\tdev_err(lpg->chip->dev, \"Invalid period %lluns or duty %lluns\\n\",\n"
                "\t\t\t\t\t\tperiod_ns, duty_ns);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\t\tqpnp_lpg_pbs_trigger_enable(lpg, en);\n\n"
                "\t\treturn rc;",
                "\t\treturn qpnp_lpg_pbs_trigger_enable(lpg, en);",
            ),
            (
                "\tfor_each_available_child_of_node(chip->dev->of_node, child) {\n"
                "\t\trc = of_property_read_u32(child, \"qcom,lpg-chan-id\",\n"
                "\t\t\t\t\t\t&lpg_chan_id);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(chip->dev, \"Get qcom,lpg-chan-id failed for node %s, rc=%d\\n\",\n"
                "\t\t\t\t\tchild->name, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n\n"
                "\t\tif (lpg_chan_id < 1 || lpg_chan_id > chip->num_lpgs) {\n"
                "\t\t\tdev_err(chip->dev, \"lpg-chann-id %d is out of range 1~%d\\n\",\n"
                "\t\t\t\t\tlpg_chan_id, chip->num_lpgs);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n\n"
                "\t\tif (chip->use_sdam) {\n"
                "\t\t\trc = of_property_read_u32(child,\n"
                "\t\t\t\t\t\"qcom,lpg-sdam-base\",\n"
                "\t\t\t\t\t&tmp);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tdev_err(chip->dev, \"get qcom,lpg-sdam-base failed for lpg%d, rc=%d\\n\",\n"
                "\t\t\t\t\t\tlpg_chan_id, rc);\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\t\t\tchip->lpgs[lpg_chan_id - 1].lpg_sdam_base = tmp;\n"
                "\t\t}\n\n"
                "\t\t/* lpg channel id is indexed from 1 in hardware */\n"
                "\t\tlpg = &chip->lpgs[lpg_chan_id - 1];\n"
                "\t\tramp = &lpg->ramp_config;\n\n"
                "\t\trc = of_property_read_u32(child, \"qcom,ramp-step-ms\", &tmp);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(chip->dev, \"get qcom,ramp-step-ms failed for lpg%d, rc=%d\\n\",\n"
                "\t\t\t\t\tlpg_chan_id, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tramp->step_ms = (u16)tmp;\n\n"
                "\t\trc = of_property_read_u32(child, \"qcom,ramp-low-index\", &tmp);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(chip->dev, \"get qcom,ramp-low-index failed for lpg%d, rc=%d\\n\",\n"
                "\t\t\t\t\t\tlpg_chan_id, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tramp->lo_idx = (u8)tmp;\n"
                "\t\tif (ramp->lo_idx >= max_count) {\n"
                "\t\t\tdev_err(chip->dev, \"qcom,ramp-low-index should less than max %d\\n\",\n"
                "\t\t\t\t\t\tmax_count);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n\n"
                "\t\trc = of_property_read_u32(child, \"qcom,ramp-high-index\", &tmp);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(chip->dev, \"get qcom,ramp-high-index failed for lpg%d, rc=%d\\n\",\n"
                "\t\t\t\t\t\tlpg_chan_id, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tramp->hi_idx = (u8)tmp;\n\n"
                "\t\tif (ramp->hi_idx > max_count) {\n"
                "\t\t\tdev_err(chip->dev, \"qcom,ramp-high-index shouldn't exceed max %d\\n\",\n"
                "\t\t\t\t\t\tmax_count);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n\n"
                "\t\tif (chip->use_sdam && ramp->hi_idx <= ramp->lo_idx) {\n"
                "\t\t\tdev_err(chip->dev, \"high-index(%d) should be larger than low-index(%d) when SDAM used\\n\",\n"
                "\t\t\t\t\t\tramp->hi_idx, ramp->lo_idx);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
                "\tfor_each_available_child_of_node(chip->dev->of_node, child) {\n"
                "\t\trc = of_property_read_u32(child, \"qcom,lpg-chan-id\",\n"
                "\t\t\t\t\t\t&lpg_chan_id);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(chip->dev, \"Get qcom,lpg-chan-id failed for node %s, rc=%d\\n\",\n"
                "\t\t\t\t\tchild->name, rc);\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n\n"
                "\t\tif (lpg_chan_id < 1 || lpg_chan_id > chip->num_lpgs) {\n"
                "\t\t\tdev_err(chip->dev, \"lpg-chann-id %d is out of range 1~%d\\n\",\n"
                "\t\t\t\t\tlpg_chan_id, chip->num_lpgs);\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n\n"
                "\t\tif (chip->use_sdam) {\n"
                "\t\t\trc = of_property_read_u32(child,\n"
                "\t\t\t\t\t\"qcom,lpg-sdam-base\",\n"
                "\t\t\t\t\t&tmp);\n"
                "\t\t\tif (rc < 0) {\n"
                "\t\t\t\tdev_err(chip->dev, \"get qcom,lpg-sdam-base failed for lpg%d, rc=%d\\n\",\n"
                "\t\t\t\t\t\tlpg_chan_id, rc);\n"
                "\t\t\t\tof_node_put(child);\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\t\t\tchip->lpgs[lpg_chan_id - 1].lpg_sdam_base = tmp;\n"
                "\t\t}\n\n"
                "\t\t/* lpg channel id is indexed from 1 in hardware */\n"
                "\t\tlpg = &chip->lpgs[lpg_chan_id - 1];\n"
                "\t\tramp = &lpg->ramp_config;\n\n"
                "\t\trc = of_property_read_u32(child, \"qcom,ramp-step-ms\", &tmp);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(chip->dev, \"get qcom,ramp-step-ms failed for lpg%d, rc=%d\\n\",\n"
                "\t\t\t\t\tlpg_chan_id, rc);\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tramp->step_ms = (u16)tmp;\n\n"
                "\t\trc = of_property_read_u32(child, \"qcom,ramp-low-index\", &tmp);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(chip->dev, \"get qcom,ramp-low-index failed for lpg%d, rc=%d\\n\",\n"
                "\t\t\t\t\t\tlpg_chan_id, rc);\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tif (tmp >= max_count) {\n"
                "\t\t\tdev_err(chip->dev, \"qcom,ramp-low-index should less than max %d\\n\",\n"
                "\t\t\t\t\t\tmax_count);\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tramp->lo_idx = (u8)tmp;\n\n"
                "\t\trc = of_property_read_u32(child, \"qcom,ramp-high-index\", &tmp);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(chip->dev, \"get qcom,ramp-high-index failed for lpg%d, rc=%d\\n\",\n"
                "\t\t\t\t\t\tlpg_chan_id, rc);\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tif (tmp >= max_count) {\n"
                "\t\t\tdev_err(chip->dev, \"qcom,ramp-high-index should less than max %d\\n\",\n"
                "\t\t\t\t\t\tmax_count);\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tramp->hi_idx = (u8)tmp;\n\n"
                "\t\tif (ramp->hi_idx < ramp->lo_idx) {\n"
                "\t\t\tdev_err(chip->dev, \"high-index(%d) should not be less than low-index(%d)\\n\",\n"
                "\t\t\t\t\t\tramp->hi_idx, ramp->lo_idx);\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n\n"
                "\t\tif (chip->use_sdam && ramp->hi_idx <= ramp->lo_idx) {\n"
                "\t\t\tdev_err(chip->dev, \"high-index(%d) should be larger than low-index(%d) when SDAM used\\n\",\n"
                "\t\t\t\t\t\tramp->hi_idx, ramp->lo_idx);\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
            ),
            (
                "\trc = of_property_count_elems_of_size(chip->dev->of_node,\n"
                "\t\t\t\"qcom,sync-channel-ids\", sizeof(u32));\n"
                "\tif (rc < 0)\n"
                "\t\treturn 0;",
                "\trc = of_property_count_elems_of_size(chip->dev->of_node,\n"
                "\t\t\t\"qcom,sync-channel-ids\", sizeof(u32));\n"
                "\tif (rc <= 0)\n"
                "\t\treturn 0;",
            ),
            (
                "\tif (of_find_property(chip->dev->of_node, \"nvmem\", NULL)) {\n"
                "\t\tchip->lut = devm_kmalloc(chip->dev, sizeof(*chip->lut),\n"
                "\t\t\t\tGFP_KERNEL);\n"
                "\t\tif (!chip->lut)\n"
                "\t\t\treturn -ENOMEM;\n\n"
                "\t\trc = qpnp_lpg_get_nvmem_dt(chip);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\treturn rc;\n\n"
                "\t\tchip->use_sdam = true;\n"
                "\t\tif (of_find_property(chip->dev->of_node, \"qcom,pbs-client\",\n"
                "\t\t\t\t\tNULL)) {\n"
                "\t\t\tchip->pbs_dev_node = of_parse_phandle(\n"
                "\t\t\t\t\tchip->dev->of_node,\n"
                "\t\t\t\t\t\"qcom,pbs-client\", 0);\n"
                "\t\t\tif (!chip->pbs_dev_node) {\n"
                "\t\t\t\tdev_err(chip->dev, \"Missing qcom,pbs-client property\\n\");\n"
                "\t\t\t\treturn -ENODEV;\n"
                "\t\t\t}\n"
                "\t\t}\n\n"
                "\t\trc = of_property_read_u32(chip->dev->of_node,\n"
                "\t\t\t\t\"qcom,lut-sdam-base\", &chip->lut->reg_base);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(chip->dev, \"Read qcom,lut-sdam-base failed, rc=%d\\n\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\tof_node_put(chip->pbs_dev_node);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n\n"
                "\t\tchip->lut->ramp_step_tick_us = DEFAULT_TICK_DURATION_US;\n"
                "\t\tof_property_read_u32(chip->dev->of_node, \"qcom,tick-period-us\",\n"
                "\t\t\t\t&chip->lut->ramp_step_tick_us);\n\n"
                "\t\trc = qpnp_lpg_parse_pattern_dt(chip, SDAM_LUT_COUNT_MAX);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tof_node_put(chip->pbs_dev_node);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t} else if (lut_is_defined(chip, &addr)) {\n"
                "\t\tchip->lut = devm_kmalloc(chip->dev, sizeof(*chip->lut),\n"
                "\t\t\t\tGFP_KERNEL);",
                "\tif (of_find_property(chip->dev->of_node, \"nvmem\", NULL)) {\n"
                "\t\tchip->lut = devm_kzalloc(chip->dev, sizeof(*chip->lut),\n"
                "\t\t\t\tGFP_KERNEL);\n"
                "\t\tif (!chip->lut)\n"
                "\t\t\treturn -ENOMEM;\n\n"
                "\t\trc = qpnp_lpg_get_nvmem_dt(chip);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\treturn rc;\n\n"
                "\t\tchip->use_sdam = true;\n"
                "\t\tif (of_find_property(chip->dev->of_node, \"qcom,pbs-client\",\n"
                "\t\t\t\t\tNULL)) {\n"
                "\t\t\tchip->pbs_dev_node = of_parse_phandle(\n"
                "\t\t\t\t\tchip->dev->of_node,\n"
                "\t\t\t\t\t\"qcom,pbs-client\", 0);\n"
                "\t\t\tif (!chip->pbs_dev_node) {\n"
                "\t\t\t\tdev_err(chip->dev, \"Missing qcom,pbs-client property\\n\");\n"
                "\t\t\t\treturn -ENODEV;\n"
                "\t\t\t}\n"
                "\t\t}\n\n"
                "\t\trc = of_property_read_u32(chip->dev->of_node,\n"
                "\t\t\t\t\"qcom,lut-sdam-base\", &chip->lut->reg_base);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tdev_err(chip->dev, \"Read qcom,lut-sdam-base failed, rc=%d\\n\",\n"
                "\t\t\t\t\trc);\n"
                "\t\t\tof_node_put(chip->pbs_dev_node);\n"
                "\t\t\tchip->pbs_dev_node = NULL;\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n\n"
                "\t\tchip->lut->ramp_step_tick_us = DEFAULT_TICK_DURATION_US;\n"
                "\t\tof_property_read_u32(chip->dev->of_node, \"qcom,tick-period-us\",\n"
                "\t\t\t\t&chip->lut->ramp_step_tick_us);\n"
                "\t\tif (!chip->lut->ramp_step_tick_us)\n"
                "\t\t\tchip->lut->ramp_step_tick_us = DEFAULT_TICK_DURATION_US;\n\n"
                "\t\trc = qpnp_lpg_parse_pattern_dt(chip, SDAM_LUT_COUNT_MAX);\n"
                "\t\tif (rc < 0) {\n"
                "\t\t\tof_node_put(chip->pbs_dev_node);\n"
                "\t\t\tchip->pbs_dev_node = NULL;\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t} else if (lut_is_defined(chip, &addr)) {\n"
                "\t\tchip->lut = devm_kzalloc(chip->dev, sizeof(*chip->lut),\n"
                "\t\t\t\tGFP_KERNEL);",
            ),
            (
                "err_out:\n"
                "\tmutex_destroy(&chip->bus_lock);\n"
                "\treturn rc;\n"
                "}\n\n"
                "static int qpnp_lpg_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qpnp_lpg_chip *chip = dev_get_drvdata(&pdev->dev);\n"
                "\tint rc = 0;\n\n"
                "\tof_node_put(chip->pbs_dev_node);\n"
                "\trc = pwmchip_remove(&chip->pwm_chip);\n"
                "\tif (rc < 0)\n"
                "\t\tdev_err(chip->dev, \"Remove pwmchip failed, rc=%d\\n\", rc);\n\n"
                "\tmutex_destroy(&chip->bus_lock);\n"
                "\tdev_set_drvdata(chip->dev, NULL);\n\n"
                "\treturn rc;\n"
                "}",
                "err_out:\n"
                "\tof_node_put(chip->pbs_dev_node);\n"
                "\tchip->pbs_dev_node = NULL;\n"
                "\tmutex_destroy(&chip->bus_lock);\n"
                "\treturn rc;\n"
                "}\n\n"
                "static int qpnp_lpg_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qpnp_lpg_chip *chip = dev_get_drvdata(&pdev->dev);\n"
                "\tint rc = 0;\n\n"
                "\trc = pwmchip_remove(&chip->pwm_chip);\n"
                "\tif (rc < 0)\n"
                "\t\tdev_err(chip->dev, \"Remove pwmchip failed, rc=%d\\n\", rc);\n\n"
                "\tof_node_put(chip->pbs_dev_node);\n"
                "\tchip->pbs_dev_node = NULL;\n"
                "\tmutex_destroy(&chip->bus_lock);\n"
                "\tdev_set_drvdata(chip->dev, NULL);\n\n"
                "\treturn rc;\n"
                "}",
            ),
        ],
    )

    # 12. drivers/perf/qcom_llcc_pmu.c (4 findings; preserve PERF_TYPE_RAW!)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/perf/qcom_llcc_pmu.c",
        "/* COS17_R13_W2_QCOM_LLCC_PMU_FIX */",
        "qcom_llcc_pmu.c unify counter_lock, fix read_cnt, validate type/cpu, handle probe error & remove",
        [
            (
                "static raw_spinlock_t counter_lock;\n"
                "static raw_spinlock_t users_lock;",
                "/* COS17_R13_W2_QCOM_LLCC_PMU_FIX */\n"
                "static raw_spinlock_t counter_lock;",
            ),
            (
                "\tunsigned long value;\n\n"
                "\tif (!llccpmu->ver) {\n"
                "\t\tpr_err(\"LLCCPMU version not correct\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tunsigned long value = 0;\n\n"
                "\tif (!llccpmu->ver) {\n"
                "\t\tpr_err(\"LLCCPMU version not correct\\n\");\n"
                "\t\treturn 0;\n"
                "\t}",
            ),
            (
                "static int qcom_llcc_event_init(struct perf_event *event)\n"
                "{\n"
                "\tu64 config = event->attr.config;\n\n"
                "\tif (config == LLCC_RD_EV) {",
                "static int qcom_llcc_event_init(struct perf_event *event)\n"
                "{\n"
                "\tu64 config = event->attr.config;\n\n"
                "\t/* Allow PERF_TYPE_RAW for arm-memlat-mon.c kernel counters. */\n"
                "\tif (event->attr.type != event->pmu->type &&\n"
                "\t    event->attr.type != PERF_TYPE_RAW)\n"
                "\t\treturn -ENOENT;\n\n"
                "\tif (event->cpu < 0 || event->cpu >= NUM_COUNTERS ||\n"
                "\t    event->cpu >= CLEAR_POS)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (config == LLCC_RD_EV) {",
            ),
            (
                "\tunsigned int cpu_users;\n\n"
                "\traw_spin_lock(&users_lock);\n\n"
                "\tif (llccpmu->ver == LLCC_PMU_VER1) {\n"
                "\t\tif (!users)\n"
                "\t\t\tmon_enable(llccpmu, event->cpu);\n"
                "\t\tusers++;\n"
                "\t} else {\n"
                "\t\tcpu_users = per_cpu(users_alive, event->cpu);\n"
                "\t\tif (!cpu_users)\n"
                "\t\t\tmon_enable(llccpmu, event->cpu);\n"
                "\t\tcpu_users++;\n"
                "\t\tper_cpu(users_alive, event->cpu) = cpu_users;\n"
                "\t}\n\n"
                "\traw_spin_unlock(&users_lock);",
                "\tunsigned int cpu_users;\n"
                "\tunsigned long irq_flags;\n\n"
                "\traw_spin_lock_irqsave(&counter_lock, irq_flags);\n\n"
                "\tif (llccpmu->ver == LLCC_PMU_VER1) {\n"
                "\t\tif (!users)\n"
                "\t\t\tmon_enable(llccpmu, event->cpu);\n"
                "\t\tusers++;\n"
                "\t} else {\n"
                "\t\tcpu_users = per_cpu(users_alive, event->cpu);\n"
                "\t\tif (!cpu_users)\n"
                "\t\t\tmon_enable(llccpmu, event->cpu);\n"
                "\t\tcpu_users++;\n"
                "\t\tper_cpu(users_alive, event->cpu) = cpu_users;\n"
                "\t}\n\n"
                "\traw_spin_unlock_irqrestore(&counter_lock, irq_flags);",
            ),
            (
                "\tunsigned int cpu_users;\n\n"
                "\traw_spin_lock(&users_lock);\n\n"
                "\tif (llccpmu->ver == LLCC_PMU_VER1) {\n"
                "\t\tusers--;\n"
                "\t\tif (!users)\n"
                "\t\t\tmon_disable(llccpmu, event->cpu);\n"
                "\t} else {\n"
                "\t\tcpu_users = per_cpu(users_alive, event->cpu);\n"
                "\t\tcpu_users--;\n"
                "\t\tif (!cpu_users)\n"
                "\t\t\tmon_disable(llccpmu, event->cpu);\n"
                "\t\tper_cpu(users_alive, event->cpu) = cpu_users;\n"
                "\t}\n\n"
                "\traw_spin_unlock(&users_lock);",
                "\tunsigned int cpu_users;\n"
                "\tunsigned long irq_flags;\n\n"
                "\traw_spin_lock_irqsave(&counter_lock, irq_flags);\n\n"
                "\tif (llccpmu->ver == LLCC_PMU_VER1) {\n"
                "\t\tif (users) {\n"
                "\t\t\tusers--;\n"
                "\t\t\tif (!users)\n"
                "\t\t\t\tmon_disable(llccpmu, event->cpu);\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tcpu_users = per_cpu(users_alive, event->cpu);\n"
                "\t\tif (cpu_users) {\n"
                "\t\t\tcpu_users--;\n"
                "\t\t\tif (!cpu_users)\n"
                "\t\t\t\tmon_disable(llccpmu, event->cpu);\n"
                "\t\t\tper_cpu(users_alive, event->cpu) = cpu_users;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\traw_spin_unlock_irqrestore(&counter_lock, irq_flags);",
            ),
            (
                "\tif (IS_ERR(llccpmu->lagg_base)) {\n"
                "\t\tdev_err(&pdev->dev, \"Can't map PMU lagg base: @%pa\\n\",\n"
                "\t\t\t&res->start);\n"
                "\t\treturn PTR_ERR(llccpmu->lagg_base);\n"
                "\t}\n\n"
                "\traw_spin_lock_init(&counter_lock);\n"
                "\traw_spin_lock_init(&users_lock);\n\n"
                "\tret = perf_pmu_register(&llccpmu->pmu, \"llcc-pmu\", -1);\n"
                "\tif (ret < 0)\n"
                "\t\tdev_err(&pdev->dev, \"Failed to register LLCC PMU (%d)\\n\", ret);\n\n"
                "\tdev_info(&pdev->dev, \"Registered llcc_pmu, type: %d\\n\",\n"
                "\t\t llccpmu->pmu.type);\n\n"
                "\treturn 0;\n"
                "}\n\n"
                "static const struct of_device_id qcom_llcc_pmu_match_table[] = {",
                "\tif (IS_ERR(llccpmu->lagg_base)) {\n"
                "\t\tif (res)\n"
                "\t\t\tdev_err(&pdev->dev, \"Can't map PMU lagg base: @%pa\\n\",\n"
                "\t\t\t\t&res->start);\n"
                "\t\telse\n"
                "\t\t\tdev_err(&pdev->dev, \"Can't find PMU lagg base resource\\n\");\n"
                "\t\treturn PTR_ERR(llccpmu->lagg_base);\n"
                "\t}\n\n"
                "\traw_spin_lock_init(&counter_lock);\n\n"
                "\tret = perf_pmu_register(&llccpmu->pmu, \"llcc-pmu\", -1);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(&pdev->dev, \"Failed to register LLCC PMU (%d)\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n\n"
                "\tplatform_set_drvdata(pdev, llccpmu);\n\n"
                "\tdev_info(&pdev->dev, \"Registered llcc_pmu, type: %d\\n\",\n"
                "\t\t llccpmu->pmu.type);\n\n"
                "\treturn 0;\n"
                "}\n\n"
                "static int qcom_llcc_pmu_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct llcc_pmu *llccpmu = platform_get_drvdata(pdev);\n\n"
                "\tif (llccpmu)\n"
                "\t\tperf_pmu_unregister(&llccpmu->pmu);\n\n"
                "\treturn 0;\n"
                "}\n\n"
                "static const struct of_device_id qcom_llcc_pmu_match_table[] = {",
            ),
            (
                "\t.probe = qcom_llcc_pmu_probe,\n"
                "};",
                "\t.probe = qcom_llcc_pmu_probe,\n"
                "\t.remove = qcom_llcc_pmu_remove,\n"
                "};",
            ),
        ],
    )

    # 13. drivers/irqchip/qcom-pdc.c (4 findings; surgical, zero DT rejections)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/irqchip/qcom-pdc.c",
        "/* COS17_R13_W2_QCOM_PDC_FIX */",
        "qcom-pdc.c fix shift UB, spi_cfg bounds, set_type null/dup, init unwind, module of_node_put",
        [
            (
                "#define CLEAR_INTR(reg, intr)\t(reg & ~(1 << intr))\n"
                "#define ENABLE_INTR(reg, intr)\t(reg | (1 << intr))",
                "/* COS17_R13_W2_QCOM_PDC_FIX */\n"
                "#define CLEAR_INTR(reg, intr)\t((reg) & ~(1U << (intr)))\n"
                "#define ENABLE_INTR(reg, intr)\t((reg) | (1U << (intr)))",
            ),
            (
                "\tint spi = hwirq - 32;\n"
                "\tu32 pin = spi / 32;\n"
                "\tu32 mask = BIT(spi % 32);\n"
                "\tu32 val;\n"
                "\tunsigned long flags;\n\n"
                "\tif (!spi_cfg)\n"
                "\t\treturn 0;\n\n"
                "\tif (pin * 4 > spi_cfg->size)\n"
                "\t\treturn -EFAULT;",
                "\tunsigned int spi;\n"
                "\tu32 pin;\n"
                "\tu32 mask;\n"
                "\tu32 val;\n"
                "\tunsigned long flags;\n\n"
                "\tif (!spi_cfg)\n"
                "\t\treturn 0;\n\n"
                "\tif (hwirq < 32)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tspi = hwirq - 32;\n"
                "\tpin = spi / 32;\n"
                "\tmask = BIT(spi % 32);\n\n"
                "\tif (spi_cfg->size < sizeof(u32) ||\n"
                "\t    (resource_size_t)pin * sizeof(u32) > spi_cfg->size - sizeof(u32))\n"
                "\t\treturn -EFAULT;",
            ),
            (
                "\tint pin_out = d->hwirq;\n"
                "\tint parent_hwirq = d->parent_data->hwirq;\n"
                "\tenum pdc_irq_config_bits pdc_type;\n"
                "\tint ret;\n\n"
                "\tif (pin_out == GPIO_NO_WAKE_IRQ)\n"
                "\t\treturn 0;",
                "\tunsigned long pin_out = d->hwirq;\n"
                "\tirq_hw_number_t parent_hwirq;\n"
                "\tenum pdc_irq_config_bits pdc_type;\n"
                "\tint ret;\n\n"
                "\tif (pin_out == GPIO_NO_WAKE_IRQ)\n"
                "\t\treturn 0;\n\n"
                "\tif (!d->parent_data)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tparent_hwirq = d->parent_data->hwirq;",
            ),
            (
                "\tipc_log_string(pdc_ipc_log, \"Set type: PIN=%d pdc_type=%d gic_type=%d\",\n"
                "\t\t       pin_out, pdc_type, type);\n\n"
                "\t/* Additionally, configure (only) the GPIO in the f/w */\n"
                "\tif (irq_domain_qcom_handle_wakeup(d->domain)) {\n"
                "\t\tret = spi_configure_type(parent_hwirq, type);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n\n"
                "\t/* Additionally, configure (only) the GPIO in the f/w */\n"
                "\tret = spi_configure_type(parent_hwirq, type);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
                "\tipc_log_string(pdc_ipc_log, \"Set type: PIN=%lu pdc_type=%d gic_type=%d\",\n"
                "\t\t       pin_out, pdc_type, type);\n\n"
                "\t/* Additionally, configure (only) the GPIO in the f/w */\n"
                "\tif (irq_domain_qcom_handle_wakeup(d->domain)) {\n"
                "\t\tret = spi_configure_type(parent_hwirq, type);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}",
            ),
            (
                "remove:\n"
                "\tirq_domain_remove(pdc_domain);\n"
                "\tkfree(spi_cfg);\n"
                "fail:\n"
                "\tkfree(pdc_region);\n"
                "\tiounmap(pdc_base);\n"
                "\treturn ret;",
                "remove:\n"
                "\tirq_domain_remove(pdc_domain);\n"
                "\tif (spi_cfg) {\n"
                "\t\tif (spi_cfg->base)\n"
                "\t\t\tiounmap(spi_cfg->base);\n"
                "\t\tkfree(spi_cfg);\n"
                "\t\tspi_cfg = NULL;\n"
                "\t}\n"
                "fail:\n"
                "\tkfree(pdc_region);\n"
                "\tpdc_region = NULL;\n"
                "\tpdc_region_cnt = 0;\n"
                "\tiounmap(pdc_base);\n"
                "\tpdc_base = NULL;\n"
                "\treturn ret;",
            ),
            (
                "\tstruct device_node *parent = of_irq_find_parent(np);\n"
                "\treturn qcom_pdc_init(np, parent);",
                "\tstruct device_node *parent = of_irq_find_parent(np);\n"
                "\tint ret;\n\n"
                "\tret = qcom_pdc_init(np, parent);\n"
                "\tof_node_put(parent);\n"
                "\treturn ret;",
            ),
        ],
    )

    # 14. sound/usb/usb_audio_qmi_svc.c (10 findings)
    apply_anchor_patch(
        kroot,
        patch_file,
        "sound/usb/usb_audio_qmi_svc.c",
        "/* COS17_R13_W2_USB_AUDIO_QMI_FIX */",
        "usb_audio_qmi_svc.c harden logging, IOVA, descriptors, QMI lifecycle, and teardown ordering",
        [
            (
                "#define uaudio_print(level, fmt, ...) do { \\\n"
                "\tipc_log_string(uaudio_svc->uaudio_ipc_log, \"%s%s: \" fmt, \"\", __func__,\\\n"
                "\t\t\t##__VA_ARGS__); \\\n"
                "\tprintk(\"%s%s: \" fmt, level, __func__, ##__VA_ARGS__); \\\n"
                "\t} while (0)\n\n"
                "#ifdef CONFIG_DYNAMIC_DEBUG\n"
                "#define uaudio_dbg(fmt, ...) do { \\\n"
                "\tipc_log_string(uaudio_svc->uaudio_ipc_log, \"%s: \" fmt, __func__,\\\n"
                "\t\t\t##__VA_ARGS__); \\\n"
                "\tdynamic_pr_debug(\"%s: \" fmt, __func__, ##__VA_ARGS__); \\\n"
                "\t} while (0)",
                "/* COS17_R13_W2_USB_AUDIO_QMI_FIX */\n"
                "#define uaudio_print(level, fmt, ...) do { \\\n"
                "\tstruct uaudio_qmi_svc *_ua_svc = READ_ONCE(uaudio_svc); \\\n"
                "\tif (_ua_svc) \\\n"
                "\t\tipc_log_string(_ua_svc->uaudio_ipc_log, \"%s%s: \" fmt, \"\", __func__,\\\n"
                "\t\t\t\t##__VA_ARGS__); \\\n"
                "\tprintk(\"%s%s: \" fmt, level, __func__, ##__VA_ARGS__); \\\n"
                "\t} while (0)\n\n"
                "#ifdef CONFIG_DYNAMIC_DEBUG\n"
                "#define uaudio_dbg(fmt, ...) do { \\\n"
                "\tstruct uaudio_qmi_svc *_ua_svc = READ_ONCE(uaudio_svc); \\\n"
                "\tif (_ua_svc) \\\n"
                "\t\tipc_log_string(_ua_svc->uaudio_ipc_log, \"%s: \" fmt, __func__,\\\n"
                "\t\t\t\t##__VA_ARGS__); \\\n"
                "\tdynamic_pr_debug(\"%s: \" fmt, __func__, ##__VA_ARGS__); \\\n"
                "\t} while (0)",
            ),
            (
                "static unsigned long uaudio_get_iova(unsigned long *curr_iova,\n"
                "\tsize_t *curr_iova_size, struct list_head *head, size_t size)\n"
                "{\n"
                "\tstruct iova_info *info, *new_info = NULL;\n"
                "\tstruct list_head *curr_head;\n"
                "\tunsigned long va = 0;\n"
                "\tsize_t tmp_size = size;\n"
                "\tbool found = false;\n\n"
                "\tif (size % PAGE_SIZE) {\n"
                "\t\tuaudio_err(\"size %zu is not page size multiple\\n\", size);\n"
                "\t\tgoto done;\n"
                "\t}",
                "static unsigned long uaudio_get_iova(unsigned long *curr_iova,\n"
                "\tsize_t *curr_iova_size, struct list_head *head, size_t size,\n"
                "\tunsigned long max_iova)\n"
                "{\n"
                "\tstruct iova_info *info, *new_info = NULL;\n"
                "\tstruct list_head *curr_head;\n"
                "\tunsigned long va = 0;\n"
                "\tsize_t tmp_size = size;\n"
                "\tbool found = false;\n\n"
                "\tif (!size || size % PAGE_SIZE) {\n"
                "\t\tuaudio_err(\"size %zu is invalid or not page multiple\\n\",\n"
                "\t\t\t   size);\n"
                "\t\tgoto done;\n"
                "\t}",
            ),
            (
                "\tinfo = kzalloc(sizeof(struct iova_info), GFP_KERNEL);\n"
                "\tif (!info) {\n"
                "\t\tva = 0;\n"
                "\t\tgoto done;\n"
                "\t}",
                "\tif (*curr_iova > max_iova || size > max_iova - *curr_iova) {\n"
                "\t\tuaudio_err(\"iova exhausted curr:0x%08lx size:%zu max:0x%08lx\\n\",\n"
                "\t\t\t   *curr_iova, size, max_iova);\n"
                "\t\tgoto done;\n"
                "\t}\n\n"
                "\tinfo = kzalloc(sizeof(struct iova_info), GFP_KERNEL);\n"
                "\tif (!info) {\n"
                "\t\tva = 0;\n"
                "\t\tgoto done;\n"
                "\t}",
            ),
            (
                "\tcase MEM_XFER_RING:\n"
                "\t\tva = uaudio_get_iova(&uaudio_qdev->curr_xfer_ring_iova,\n"
                "\t\t&uaudio_qdev->xfer_ring_iova_size, &uaudio_qdev->xfer_ring_list,\n"
                "\t\tsize);\n"
                "\t\tbreak;\n"
                "\tcase MEM_XFER_BUF:\n"
                "\t\tva = uaudio_get_iova(&uaudio_qdev->curr_xfer_buf_iova,\n"
                "\t\t&uaudio_qdev->xfer_buf_iova_size, &uaudio_qdev->xfer_buf_list,\n"
                "\t\tsize);\n"
                "\t\tbreak;",
                "\tcase MEM_XFER_RING:\n"
                "\t\tva = uaudio_get_iova(&uaudio_qdev->curr_xfer_ring_iova,\n"
                "\t\t&uaudio_qdev->xfer_ring_iova_size, &uaudio_qdev->xfer_ring_list,\n"
                "\t\tsize, IOVA_XFER_RING_MAX);\n"
                "\t\tbreak;\n"
                "\tcase MEM_XFER_BUF:\n"
                "\t\tva = uaudio_get_iova(&uaudio_qdev->curr_xfer_buf_iova,\n"
                "\t\t&uaudio_qdev->xfer_buf_iova_size, &uaudio_qdev->xfer_buf_list,\n"
                "\t\tsize, IOVA_XFER_BUF_MAX);\n"
                "\t\tbreak;",
            ),
            (
                "\t\t\tuaudio_iommu_unmap(MEM_XFER_BUF, va, size, total_len);\n"
                "\t\t\tva = 0;\n"
                "\t\t\tgoto done;",
                "\t\t\tuaudio_iommu_unmap(mtype, va, size, total_len);\n"
                "\t\t\tva = 0;\n"
                "\t\t\tgoto done;",
            ),
            (
                "\t\tuaudio_iommu_unmap(MEM_XFER_BUF, va, size, total_len);\n"
                "\t\tva = 0;\n"
                "\t}\n"
                "\treturn va;\n\n"
                "skip_sgt_map:\n"
                "\tuaudio_dbg(\"type:%d map pa:%pa to iova:0x%08lx size:%zu\\n\", mtype, &pa,\n"
                "\t\t\tva, size);\n\n"
                "\tret = iommu_map(uaudio_qdev->domain, va, pa, size, prot);\n"
                "\tif (ret)\n"
                "\t\tuaudio_err(\"failed to map pa:%pa iova:0x%lx type:%d ret:%d\\n\",\n"
                "\t\t\t\t&pa, va, mtype, ret);",
                "\t\tuaudio_iommu_unmap(mtype, va, size, total_len);\n"
                "\t\tva = 0;\n"
                "\t}\n"
                "\treturn va;\n\n"
                "skip_sgt_map:\n"
                "\tuaudio_dbg(\"type:%d map pa:%pa to iova:0x%08lx size:%zu\\n\", mtype, &pa,\n"
                "\t\t\tva, size);\n\n"
                "\tret = iommu_map(uaudio_qdev->domain, va, pa, size, prot);\n"
                "\tif (ret) {\n"
                "\t\tuaudio_err(\"failed to map pa:%pa iova:0x%lx type:%d ret:%d\\n\",\n"
                "\t\t\t\t&pa, va, mtype, ret);\n"
                "\t\tuaudio_iommu_unmap(mtype, va, size, 0);\n"
                "\t\tva = 0;\n"
                "\t}",
            ),
            (
                "\tu8 *p, *end, *next;\n\n"
                "\tp = descstart;\n"
                "\tend = p + desclen;\n"
                "\twhile (p < end) {\n"
                "\t\tif (p[0] < 2)\n"
                "\t\t\treturn NULL;",
                "\tu8 *p, *end, *next;\n\n"
                "\tif (!descstart || desclen < 3)\n"
                "\t\treturn NULL;\n\n"
                "\tp = descstart;\n"
                "\tend = p + desclen;\n"
                "\twhile (end - p >= 3) {\n"
                "\t\tif (p[0] < 3)\n"
                "\t\t\treturn NULL;",
            ),
            (
                "\tstruct sg_table sgt;\n"
                "\tbool dma_coherent;",
                "\tstruct sg_table sgt;\n"
                "\tbool dma_coherent;\n"
                "\tbool er_newly_mapped = false;",
            ),
            (
                "\tcard_num = (req_msg->usb_token & SND_PCM_CARD_NUM_MASK) >> 16;\n"
                "\txfer_buf_len = req_msg->xfer_buff_size;\n\n"
                "\talts = &iface->altsetting[subs->altset_idx];",
                "\tcard_num = (req_msg->usb_token & SND_PCM_CARD_NUM_MASK) >> 16;\n"
                "\tif (card_num < 0 || card_num >= SNDRV_CARDS) {\n"
                "\t\tuaudio_err(\"invalid card # %d\\n\", card_num);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\txfer_buf_len = req_msg->xfer_buff_size;\n\n"
                "\tif (subs->altset_idx >= iface->num_altsetting) {\n"
                "\t\tuaudio_err(\"invalid altset_idx %u >= %u\\n\",\n"
                "\t\t\t   subs->altset_idx, iface->num_altsetting);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\talts = &iface->altsetting[subs->altset_idx];",
            ),
            (
                "\t\tresp->data_path_delay = as->bDelay;\n"
                "\t\tresp->data_path_delay_valid = 1;\n"
                "\t\tfmt_v1 = (struct uac_format_type_i_discrete_descriptor *)fmt;\n"
                "\t\tresp->usb_audio_subslot_size = fmt_v1->bSubframeSize;\n"
                "\t\tresp->usb_audio_subslot_size_valid = 1;\n\n"
                "\t\tresp->usb_audio_spec_revision = le16_to_cpu(uac1_hdr->bcdADC);\n"
                "\t\tresp->usb_audio_spec_revision_valid = 1;\n"
                "\t} else if (protocol == UAC_VERSION_2) {\n"
                "\t\tstruct uac2_ac_header_descriptor *uac2_hdr = hdr_ptr;\n\n"
                "\t\tfmt_v2 = (struct uac_format_type_i_ext_descriptor *)fmt;\n"
                "\t\tresp->usb_audio_subslot_size = fmt_v2->bSubslotSize;\n"
                "\t\tresp->usb_audio_subslot_size_valid = 1;\n\n"
                "\t\tresp->usb_audio_spec_revision = le16_to_cpu(uac2_hdr->bcdADC);\n"
                "\t\tresp->usb_audio_spec_revision_valid = 1;\n"
                "\t} else if (protocol == UAC_VERSION_3) {\n"
                "\t\tif (assoc->bFunctionSubClass ==\n"
                "\t\t\t\t\tUAC3_FUNCTION_SUBCLASS_FULL_ADC_3_0) {\n"
                "\t\t\tuaudio_err(\"full adc is not supported\\n\");\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t}",
                "\t\tfmt_v1 = (struct uac_format_type_i_discrete_descriptor *)fmt;\n"
                "\t\tif (uac1_hdr->bLength <\n"
                "\t\t\toffsetofend(struct uac1_ac_header_descriptor, bcdADC) ||\n"
                "\t\t    as->bLength <\n"
                "\t\t\toffsetofend(struct uac1_as_header_descriptor, bDelay) ||\n"
                "\t\t    fmt_v1->bLength <\n"
                "\t\t\toffsetofend(struct uac_format_type_i_discrete_descriptor,\n"
                "\t\t\t\t    bSubframeSize)) {\n"
                "\t\t\tuaudio_err(\"truncated UAC1 descriptor\\n\");\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t\tresp->data_path_delay = as->bDelay;\n"
                "\t\tresp->data_path_delay_valid = 1;\n"
                "\t\tresp->usb_audio_subslot_size = fmt_v1->bSubframeSize;\n"
                "\t\tresp->usb_audio_subslot_size_valid = 1;\n\n"
                "\t\tresp->usb_audio_spec_revision = le16_to_cpu(uac1_hdr->bcdADC);\n"
                "\t\tresp->usb_audio_spec_revision_valid = 1;\n"
                "\t} else if (protocol == UAC_VERSION_2) {\n"
                "\t\tstruct uac2_ac_header_descriptor *uac2_hdr = hdr_ptr;\n\n"
                "\t\tfmt_v2 = (struct uac_format_type_i_ext_descriptor *)fmt;\n"
                "\t\tif (uac2_hdr->bLength <\n"
                "\t\t\toffsetofend(struct uac2_ac_header_descriptor, bcdADC) ||\n"
                "\t\t    fmt_v2->bLength <\n"
                "\t\t\toffsetofend(struct uac_format_type_i_ext_descriptor,\n"
                "\t\t\t\t    bSubslotSize)) {\n"
                "\t\t\tuaudio_err(\"truncated UAC2 descriptor\\n\");\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t\tresp->usb_audio_subslot_size = fmt_v2->bSubslotSize;\n"
                "\t\tresp->usb_audio_subslot_size_valid = 1;\n\n"
                "\t\tresp->usb_audio_spec_revision = le16_to_cpu(uac2_hdr->bcdADC);\n"
                "\t\tresp->usb_audio_spec_revision_valid = 1;\n"
                "\t} else if (protocol == UAC_VERSION_3) {\n"
                "\t\tif (!assoc) {\n"
                "\t\t\tuaudio_err(\"%u:%u : missing interface assoc desc\\n\",\n"
                "\t\t\t\t   subs->interface, subs->altset_idx);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t\tif (assoc->bFunctionSubClass ==\n"
                "\t\t\t\t\tUAC3_FUNCTION_SUBCLASS_FULL_ADC_3_0) {\n"
                "\t\t\tuaudio_err(\"full adc is not supported\\n\");\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t\tif (alts->desc.bNumEndpoints < 1 || !alts->endpoint) {\n"
                "\t\t\tuaudio_err(\"%u:%u : no endpoints in altsetting\\n\",\n"
                "\t\t\t\t   subs->interface, subs->altset_idx);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}",
            ),
            (
                "\tep = usb_pipe_endpoint(subs->dev, subs->data_endpoint->pipe);",
                "\tif (!subs->data_endpoint) {\n"
                "\t\tuaudio_err(\"data endpoint is null\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\tep = usb_pipe_endpoint(subs->dev, subs->data_endpoint->pipe);",
            ),
            (
                "\tva = uaudio_iommu_map(MEM_EVENT_RING, dma_coherent, xhci_pa, PAGE_SIZE,\n"
                "\t\t\tNULL);",
                "\ter_newly_mapped = !uaudio_qdev->er_mapped;\n"
                "\tva = uaudio_iommu_map(MEM_EVENT_RING, dma_coherent, xhci_pa, PAGE_SIZE,\n"
                "\t\t\tNULL);",
            ),
            (
                "\t/* xfer buffer, multiple of 4K only */\n"
                "\tif (!xfer_buf_len)\n"
                "\t\txfer_buf_len = PAGE_SIZE;\n\n"
                "\tmult = xfer_buf_len / PAGE_SIZE;\n"
                "\tremainder = xfer_buf_len % PAGE_SIZE;\n"
                "\tlen = mult * PAGE_SIZE;\n"
                "\tlen += remainder ? PAGE_SIZE : 0;\n\n"
                "\tif (len > MAX_XFER_BUFF_LEN) {\n"
                "\t\tuaudio_err(\"req buf len %d > max buf len %lu, setting %lu\\n\",\n"
                "\t\t\t\tlen, MAX_XFER_BUFF_LEN, MAX_XFER_BUFF_LEN);\n"
                "\t\tlen = MAX_XFER_BUFF_LEN;\n"
                "\t}",
                "\t/* xfer buffer, multiple of 4K only */\n"
                "\tif (!xfer_buf_len)\n"
                "\t\txfer_buf_len = PAGE_SIZE;\n\n"
                "\tif (xfer_buf_len > MAX_XFER_BUFF_LEN) {\n"
                "\t\tuaudio_err(\"req buf len %u > max buf len %lu, setting %lu\\n\",\n"
                "\t\t\t\txfer_buf_len, MAX_XFER_BUFF_LEN,\n"
                "\t\t\t\tMAX_XFER_BUFF_LEN);\n"
                "\t\txfer_buf_len = MAX_XFER_BUFF_LEN;\n"
                "\t}\n\n"
                "\tmult = xfer_buf_len / PAGE_SIZE;\n"
                "\tremainder = xfer_buf_len % PAGE_SIZE;\n"
                "\tlen = mult * PAGE_SIZE;\n"
                "\tlen += remainder ? PAGE_SIZE : 0;",
            ),
            (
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
                "\t\t}\n"
                "\t\tuadev[card_num].udev = subs->dev;\n"
                "\t\tatomic_set(&uadev[card_num].in_use, 1);\n"
                "\t} else {\n"
                "\t\tkref_get(&uadev[card_num].kref);\n"
                "\t}",
                "\tif (!uadev[card_num].info) {\n"
                "\t\tif (!subs->dev->config ||\n"
                "\t\t    !subs->dev->config->desc.bNumInterfaces) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto unmap_xfer_buf;\n"
                "\t\t}\n"
                "\t\tuadev[card_num].num_intf =\n"
                "\t\t\tsubs->dev->config->desc.bNumInterfaces;\n"
                "\t\tuadev[card_num].info = kcalloc(uadev[card_num].num_intf,\n"
                "\t\t\tsizeof(struct intf_info), GFP_KERNEL);\n"
                "\t\tif (!uadev[card_num].info) {\n"
                "\t\t\tuadev[card_num].num_intf = 0;\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto unmap_xfer_buf;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tif (info_idx < 0 || info_idx >= uadev[card_num].num_intf) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto unmap_xfer_buf;\n"
                "\t}\n\n"
                "\tif (!atomic_read(&uadev[card_num].in_use)) {\n"
                "\t\tkref_init(&uadev[card_num].kref);\n"
                "\t\tinit_waitqueue_head(&uadev[card_num].disconnect_wq);\n"
                "\t\tuadev[card_num].udev = subs->dev;\n"
                "\t\tatomic_set(&uadev[card_num].in_use, 1);\n"
                "\t} else {\n"
                "\t\tkref_get(&uadev[card_num].kref);\n"
                "\t}",
            ),
            (
                "unmap_er:\n"
                "\tuaudio_iommu_unmap(MEM_EVENT_RING, IOVA_BASE, PAGE_SIZE, PAGE_SIZE);\n"
                "err:",
                "unmap_er:\n"
                "\tif (er_newly_mapped && !uaudio_qdev->card_slot) {\n"
                "\t\tuaudio_iommu_unmap(MEM_EVENT_RING, IOVA_BASE, PAGE_SIZE,\n"
                "\t\t\t\t   PAGE_SIZE);\n"
                "\t\txhci_sec_event_ring_cleanup(subs->dev,\n"
                "\t\t\t\t\t    uaudio_qdev->intr_num);\n"
                "\t}\n"
                "err:",
            ),
            (
                "\tstruct uaudio_qmi_svc *svc = uaudio_svc;\n"
                "\tstruct qmi_uaudio_stream_ind_msg_v01 disconnect_ind = {0};",
                "\tstruct uaudio_qmi_svc *svc = READ_ONCE(uaudio_svc);\n"
                "\tstruct qmi_uaudio_stream_ind_msg_v01 disconnect_ind = {0};\n"
                "\tu8 slot_id;\n"
                "\tunsigned int usb_core_id;",
            ),
            (
                "\tif (atomic_read(&dev->in_use)) {\n"
                "\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\tuaudio_dbg(\"sending qmi indication disconnect\\n\");\n"
                "\t\tuaudio_dbg(\"sq->sq_family:%x sq->sq_node:%x sq->sq_port:%x\\n\",\n"
                "\t\t\t\tsvc->client_sq.sq_family,\n"
                "\t\t\t\tsvc->client_sq.sq_node, svc->client_sq.sq_port);\n"
                "\t\tdisconnect_ind.dev_event = USB_AUDIO_DEV_DISCONNECT_V01;\n"
                "\t\tdisconnect_ind.slot_id = dev->udev->slot_id;\n"
                "\t\tdisconnect_ind.controller_num = dev->usb_core_id;",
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
                "\t\tdisconnect_ind.controller_num = usb_core_id;",
            ),
            (
                "\tuaudio_dev_cleanup(dev);\n"
                "done:",
                "cleanup:\n"
                "\tuaudio_dev_cleanup(dev);\n"
                "done:",
            ),
            (
                "\tu8 pcm_card_num, pcm_dev_num, direction;",
                "\tu16 pcm_card_num;\n"
                "\tu8 pcm_dev_num, direction;",
            ),
            (
                "\tsubs = find_snd_usb_substream(pcm_card_num, pcm_dev_num, direction,\n"
                "\t\t\t\t\t&chip, uaudio_disconnect_cb);",
                "\tif (!uaudio_qdev || !uaudio_qdev->domain) {\n"
                "\t\tuaudio_err(\"uaudio qmi device not ready\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto response;\n"
                "\t}\n\n"
                "\tsubs = find_snd_usb_substream(pcm_card_num, pcm_dev_num, direction,\n"
                "\t\t\t\t\t&chip, uaudio_disconnect_cb);",
            ),
            (
                "\tif (!ret && req_msg->enable)\n"
                "\t\tret = prepare_qmi_response(subs, req_msg, &resp, info_idx);\n\n"
                "\tmutex_unlock(&chip->dev_lock);\n\n"
                "response:\n"
                "\tif (!req_msg->enable && ret != -EINVAL && ret != -ENODEV) {\n"
                "\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\tif (info_idx >= 0 && uadev[pcm_card_num].info &&\n"
                "\t\t    info_idx < uadev[pcm_card_num].num_intf) {\n"
                "\t\t\tinfo = &uadev[pcm_card_num].info[info_idx];\n"
                "\t\t\tuaudio_dev_intf_cleanup(\n"
                "\t\t\t\t\tuadev[pcm_card_num].udev,\n"
                "\t\t\t\t\tinfo);\n"
                "\t\t\tuaudio_dbg(\"release resources: intf# %d card# %d\\n\",\n"
                "\t\t\t\t\tsubs->interface, pcm_card_num);\n"
                "\t\t}",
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
                "\t\t}",
            ),
            (
                "\tstruct snd_usb_audio *chip = NULL;\n\n"
                "\t/* find all active intf for set alt 0 and cleanup usb audio dev */\n"
                "\tfor (idx = 0; idx < SNDRV_CARDS; idx++) {\n"
                "\t\tif (!atomic_read(&uadev[idx].in_use))\n"
                "\t\t\tcontinue;\n\n"
                "\t\tchip = NULL;\n"
                "\t\tfor (if_idx = 0; if_idx < uadev[idx].num_intf; if_idx++) {\n"
                "\t\t\tif (!uadev[idx].info || !uadev[idx].info[if_idx].in_use)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tinfo = &uadev[idx].info[if_idx];\n"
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
                "\t\t\tsnd_usb_enable_audio_stream(subs, -EINVAL, 0);\n"
                "\t\t}\n"
                "\t\tatomic_set(&uadev[idx].in_use, 0);\n"
                "\t\tif (chip) {\n"
                "\t\t\tmutex_lock(&chip->dev_lock);\n"
                "\t\t\tuaudio_dev_cleanup(&uadev[idx]);\n"
                "\t\t\tmutex_unlock(&chip->dev_lock);\n"
                "\t\t} else {\n"
                "\t\t\tuaudio_dev_cleanup(&uadev[idx]);\n"
                "\t\t}\n"
                "\t}",
                "\tstruct snd_usb_audio *chip = NULL;\n"
                "\tstruct snd_usb_audio *dev_chip = NULL;\n\n"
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
            ),
            (
                "static int uaudio_qmi_svc_init(void);\n\n"
                "static int uaudio_qmi_plat_probe(struct platform_device *pdev)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct device_node *node = pdev->dev.of_node;\n\n"
                "\tif (!uaudio_svc) {\n"
                "\t\tret = uaudio_qmi_svc_init();\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n\n"
                "\tuaudio_qdev = devm_kzalloc(&pdev->dev, sizeof(struct uaudio_qmi_dev),\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!uaudio_qdev)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tuaudio_qdev->dev = &pdev->dev;\n\n"
                "\tret = of_property_read_u32(node, \"qcom,usb-audio-stream-id\",\n"
                "\t\t\t\t&uaudio_qdev->sid);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to read sid.\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\tret = of_property_read_u32(node, \"qcom,usb-audio-intr-num\",\n"
                "\t\t\t\t&uaudio_qdev->intr_num);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to read intr num.\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\tuaudio_qdev->domain = iommu_domain_alloc(pdev->dev.bus);\n"
                "\tif (!uaudio_qdev->domain) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to allocate iommu domain\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\t/* attach to external processor iommu */\n"
                "\tret = iommu_attach_device(uaudio_qdev->domain, &pdev->dev);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to attach device ret = %d\\n\", ret);\n"
                "\t\tgoto free_domain;\n"
                "\t}\n\n"
                "\t/* initialize xfer ring and xfer buf iova list */\n"
                "\tINIT_LIST_HEAD(&uaudio_qdev->xfer_ring_list);\n"
                "\tuaudio_qdev->curr_xfer_ring_iova = IOVA_XFER_RING_BASE;\n"
                "\tuaudio_qdev->xfer_ring_iova_size =\n"
                "\t\t\tIOVA_XFER_RING_MAX - IOVA_XFER_RING_BASE;\n\n"
                "\tINIT_LIST_HEAD(&uaudio_qdev->xfer_buf_list);\n"
                "\tuaudio_qdev->curr_xfer_buf_iova = IOVA_XFER_BUF_BASE;\n"
                "\tuaudio_qdev->xfer_buf_iova_size =\n"
                "\t\tIOVA_XFER_BUF_MAX - IOVA_XFER_BUF_BASE;\n\n"
                "\treturn 0;\n\n"
                "free_domain:\n"
                "\tiommu_domain_free(uaudio_qdev->domain);\n"
                "\treturn ret;\n"
                "}\n\n"
                "static int uaudio_qmi_plat_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tiommu_detach_device(uaudio_qdev->domain, &pdev->dev);\n"
                "\tiommu_domain_free(uaudio_qdev->domain);\n"
                "\tuaudio_qdev->domain = NULL;\n\n"
                "\treturn 0;\n"
                "}",
                "static int uaudio_qmi_svc_init(void);\n"
                "static void uaudio_qmi_svc_exit(void);\n\n"
                "static int uaudio_qmi_plat_probe(struct platform_device *pdev)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct device_node *node = pdev->dev.of_node;\n"
                "\tstruct uaudio_qmi_dev *qdev;\n\n"
                "\tqdev = devm_kzalloc(&pdev->dev, sizeof(struct uaudio_qmi_dev),\n"
                "\t\t\t    GFP_KERNEL);\n"
                "\tif (!qdev)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tqdev->dev = &pdev->dev;\n\n"
                "\tret = of_property_read_u32(node, \"qcom,usb-audio-stream-id\",\n"
                "\t\t\t\t   &qdev->sid);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to read sid.\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\tret = of_property_read_u32(node, \"qcom,usb-audio-intr-num\",\n"
                "\t\t\t\t   &qdev->intr_num);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to read intr num.\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\tqdev->domain = iommu_domain_alloc(pdev->dev.bus);\n"
                "\tif (!qdev->domain) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to allocate iommu domain\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\t/* attach to external processor iommu */\n"
                "\tret = iommu_attach_device(qdev->domain, &pdev->dev);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to attach device ret = %d\\n\", ret);\n"
                "\t\tgoto free_domain;\n"
                "\t}\n\n"
                "\t/* initialize xfer ring and xfer buf iova list */\n"
                "\tINIT_LIST_HEAD(&qdev->xfer_ring_list);\n"
                "\tqdev->curr_xfer_ring_iova = IOVA_XFER_RING_BASE;\n"
                "\tqdev->xfer_ring_iova_size =\n"
                "\t\t\tIOVA_XFER_RING_MAX - IOVA_XFER_RING_BASE;\n\n"
                "\tINIT_LIST_HEAD(&qdev->xfer_buf_list);\n"
                "\tqdev->curr_xfer_buf_iova = IOVA_XFER_BUF_BASE;\n"
                "\tqdev->xfer_buf_iova_size =\n"
                "\t\tIOVA_XFER_BUF_MAX - IOVA_XFER_BUF_BASE;\n\n"
                "\tuaudio_qdev = qdev;\n\n"
                "\tif (!uaudio_svc) {\n"
                "\t\tret = uaudio_qmi_svc_init();\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto detach_device;\n"
                "\t}\n\n"
                "\treturn 0;\n\n"
                "detach_device:\n"
                "\tuaudio_qdev = NULL;\n"
                "\tiommu_detach_device(qdev->domain, &pdev->dev);\n"
                "free_domain:\n"
                "\tiommu_domain_free(qdev->domain);\n"
                "\tqdev->domain = NULL;\n"
                "\treturn ret;\n"
                "}\n\n"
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
            ),
            (
                "\tret = qmi_handle_init(svc->uaudio_svc_hdl,\n"
                "\t\t\t\tQMI_UAUDIO_STREAM_REQ_MSG_V01_MAX_MSG_LEN,\n"
                "\t\t\t\t&uaudio_svc_ops_options,\n"
                "\t\t\t\t&uaudio_stream_req_handlers);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"%s:Error registering uaudio svc %d\\n\", __func__, ret);\n"
                "\t\tgoto free_svc_hdl;\n"
                "\t}\n\n"
                "\tret = qmi_add_server(svc->uaudio_svc_hdl, UAUDIO_STREAM_SERVICE_ID_V01,\n"
                "\t\t\t\t\tUAUDIO_STREAM_SERVICE_VERS_V01, 0);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"%s: failed to add uaudio svc server :%d\\n\",\n"
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\tgoto release_uaudio_svs_hdl;\n"
                "\t}\n\n"
                "\tINIT_WORK(&svc->qmi_disconnect_work, uaudio_qmi_disconnect_work);\n\n"
                "\tuaudio_svc = svc;\n\n"
                "\tsvc->uaudio_ipc_log = ipc_log_context_create(NUM_LOG_PAGES, \"usb_audio\",\n"
                "\t\t\t0);\n\n"
                "\treturn 0;\n\n"
                "release_uaudio_svs_hdl:\n"
                "\tqmi_handle_release(svc->uaudio_svc_hdl);\n"
                "free_svc_hdl:\n"
                "\tkfree(svc->uaudio_svc_hdl);\n"
                "destroy_uaudio_wq:\n"
                "\tdestroy_workqueue(svc->uaudio_wq);\n"
                "free_svc:\n"
                "\tkfree(svc);\n"
                "\treturn ret;\n"
                "}\n\n"
                "static void uaudio_qmi_svc_exit(void)\n"
                "{\n"
                "\tstruct uaudio_qmi_svc *svc = uaudio_svc;\n\n"
                "\tqmi_handle_release(svc->uaudio_svc_hdl);\n"
                "\tflush_workqueue(svc->uaudio_wq);\n"
                "\tdestroy_workqueue(svc->uaudio_wq);\n"
                "\tkfree(svc->uaudio_svc_hdl);\n"
                "\tipc_log_context_destroy(svc->uaudio_ipc_log);\n"
                "\tkfree(svc);\n"
                "\tuaudio_svc = NULL;\n"
                "}",
                "\tINIT_WORK(&svc->qmi_disconnect_work, uaudio_qmi_disconnect_work);\n"
                "\tsvc->uaudio_ipc_log = ipc_log_context_create(NUM_LOG_PAGES, \"usb_audio\",\n"
                "\t\t\t0);\n"
                "\tWRITE_ONCE(uaudio_svc, svc);\n\n"
                "\tret = qmi_handle_init(svc->uaudio_svc_hdl,\n"
                "\t\t\t\tQMI_UAUDIO_STREAM_REQ_MSG_V01_MAX_MSG_LEN,\n"
                "\t\t\t\t&uaudio_svc_ops_options,\n"
                "\t\t\t\t&uaudio_stream_req_handlers);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"%s:Error registering uaudio svc %d\\n\", __func__, ret);\n"
                "\t\tgoto free_svc_hdl;\n"
                "\t}\n\n"
                "\tret = qmi_add_server(svc->uaudio_svc_hdl, UAUDIO_STREAM_SERVICE_ID_V01,\n"
                "\t\t\t\t\tUAUDIO_STREAM_SERVICE_VERS_V01, 0);\n"
                "\tif (ret < 0) {\n"
                "\t\tpr_err(\"%s: failed to add uaudio svc server :%d\\n\",\n"
                "\t\t\t\t\t\t\t__func__, ret);\n"
                "\t\tgoto release_uaudio_svs_hdl;\n"
                "\t}\n\n"
                "\treturn 0;\n\n"
                "release_uaudio_svs_hdl:\n"
                "\tqmi_handle_release(svc->uaudio_svc_hdl);\n"
                "free_svc_hdl:\n"
                "\tWRITE_ONCE(uaudio_svc, NULL);\n"
                "\tipc_log_context_destroy(svc->uaudio_ipc_log);\n"
                "\tkfree(svc->uaudio_svc_hdl);\n"
                "destroy_uaudio_wq:\n"
                "\tdestroy_workqueue(svc->uaudio_wq);\n"
                "free_svc:\n"
                "\tkfree(svc);\n"
                "\treturn ret;\n"
                "}\n\n"
                "static void uaudio_qmi_svc_exit(void)\n"
                "{\n"
                "\tstruct uaudio_qmi_svc *svc = uaudio_svc;\n\n"
                "\tif (!svc)\n"
                "\t\treturn;\n\n"
                "\tqmi_handle_release(svc->uaudio_svc_hdl);\n"
                "\tflush_workqueue(svc->uaudio_wq);\n"
                "\tdestroy_workqueue(svc->uaudio_wq);\n"
                "\tkfree(svc->uaudio_svc_hdl);\n"
                "\tWRITE_ONCE(uaudio_svc, NULL);\n"
                "\tipc_log_context_destroy(svc->uaudio_ipc_log);\n"
                "\tkfree(svc);\n"
                "}",
            ),
        ],
    )
