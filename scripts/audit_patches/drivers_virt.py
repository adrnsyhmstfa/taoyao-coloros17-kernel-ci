"""Per-folder kernel audit patches for drivers/virt."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/virt."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/virt/haven/hh_ctrl.c",
        "/* COS17_HH_CTRL_DT_PUT_FIX */",
        "haven/hh_ctrl.c release /hypervisor DT node refcount in hh_ctrl_init",
        [
            (
                "\thyp = of_find_node_by_path(\"/hypervisor\");\n"
                "\n"
                "\tif (!hyp || !of_device_is_compatible(hyp, \"qcom,haven-hypervisor\"))\n"
                "\t\treturn -ENODEV;\n",
                "\thyp = of_find_node_by_path(\"/hypervisor\");\n"
                "\tif (!hyp)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (!of_device_is_compatible(hyp, \"qcom,haven-hypervisor\")) {\n"
                "\t\tof_node_put(hyp); /* COS17_HH_CTRL_DT_PUT_FIX */\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\tof_node_put(hyp);\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/virt/haven/hh_irq_lend.c",
        "/* COS17_HH_IRQ_ACCEPT_SIGN_FIX */",
        "haven/hh_irq_lend.c use signed int ret for hh_rm_vm_irq_accept return check",
        [
            (
                "\tstruct hh_irq_entry *entry;\n"
                "\tu32 virq;\n"
                "\n"
                "\tif (label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tif (entry->state != HH_IRQ_STATE_LENT)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (irq != -1) {\n"
                "\t\tif (hh_rm_irq_to_virq(irq, &virq))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t} else\n"
                "\t\tvirq = -1;\n"
                "\n"
                "\tvirq = hh_rm_vm_irq_accept(entry->virq_handle, virq);\n"
                "\tif (virq < 0)\n"
                "\t\treturn virq;\n"
                "\n"
                "\tif (irq == -1)\n"
                "\t\tirq = hh_rm_virq_to_irq(virq, type);\n",
                "\tstruct hh_irq_entry *entry;\n"
                "\tu32 virq;\n"
                "\tint ret; /* COS17_HH_IRQ_ACCEPT_SIGN_FIX */\n"
                "\n"
                "\tif (label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tif (entry->state != HH_IRQ_STATE_LENT)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (irq != -1) {\n"
                "\t\tif (hh_rm_irq_to_virq(irq, &virq))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tret = virq;\n"
                "\t} else\n"
                "\t\tret = -1;\n"
                "\n"
                "\tret = hh_rm_vm_irq_accept(entry->virq_handle, ret);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tif (irq == -1)\n"
                "\t\tirq = hh_rm_virq_to_irq(ret, type);\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/virt/haven/hh_rm_core.c",
        "/* COS17_HH_RM_CORE_SAFETY_FIX */",
        "haven/hh_rm_core.c fix ERR_PTR check, fragmented notif leak, curr_connection, and IDR error cleanup",
        [
            (
                "\tconnection = hh_rm_alloc_connection(hdr->msg_id);\n"
                "\tif (!connection)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (hh_rm_init_connection_buff(connection, msg, sizeof(*hdr), msg_size - sizeof(*hdr))) {\n"
                "\t\tkfree(connection);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hdr->fragments)\n"
                "\t\treturn PTR_ERR(connection);\n",
                "\tconnection = hh_rm_alloc_connection(hdr->msg_id);\n"
                "\tif (IS_ERR(connection)) /* COS17_HH_RM_CORE_SAFETY_FIX */\n"
                "\t\treturn PTR_ERR(connection);\n"
                "\n"
                "\tif (hh_rm_init_connection_buff(connection, msg, sizeof(*hdr), msg_size - sizeof(*hdr))) {\n"
                "\t\tkfree(connection);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hdr->fragments) {\n"
                "\t\tkfree(connection->payload);\n"
                "\t\tkfree(connection);\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\t}\n",
            ),
            (
                "\tpayload_size = recv_buff_size - sizeof(*reply_hdr);\n"
                "\tcurr_connection = connection;\n"
                "\n"
                "\tret = hh_rm_init_connection_buff(connection, recv_buff,\n"
                "\t\t\t\t\tsizeof(*reply_hdr), payload_size);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n",
                "\tpayload_size = recv_buff_size - sizeof(*reply_hdr);\n"
                "\n"
                "\tret = hh_rm_init_connection_buff(connection, recv_buff,\n"
                "\t\t\t\t\tsizeof(*reply_hdr), payload_size);\n"
                "\tif (ret < 0) {\n"
                "\t\tconnection->ret = ret;\n"
                "\t\tcomplete(&connection->seq_done);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tcurr_connection = connection;\n",
            ),
            (
                "\tcase HH_RM_RPC_TYPE_NOTIF:\n"
                "\t\tif (curr_connection) {\n"
                "\t\t\t/* Not possible per protocol. Do something better than BUG_ON */\n"
                "\t\t\tpr_warn(\"Received start of new notification without finishing existing message series.\\n\");\n"
                "\t\t\thh_rm_abort_connection(curr_connection);\n"
                "\t\t}\n"
                "\t\thh_rm_process_notif(recv_buff, msgq_data->recv_buff_size);\n"
                "\t\tbreak;\n"
                "\tcase HH_RM_RPC_TYPE_RPLY:\n"
                "\t\tif (curr_connection) {\n"
                "\t\t\t/* Not possible per protocol. Do something better than BUG_ON */\n"
                "\t\t\tpr_warn(\"Received start of new reply without finishing existing message series.\\n\");\n"
                "\t\t\thh_rm_abort_connection(curr_connection);\n"
                "\t\t}\n"
                "\t\thh_rm_process_rply(recv_buff, msgq_data->recv_buff_size);\n"
                "\t\tbreak;\n",
                "\tcase HH_RM_RPC_TYPE_NOTIF:\n"
                "\t\tif (curr_connection) {\n"
                "\t\t\t/* Not possible per protocol. Do something better than BUG_ON */\n"
                "\t\t\tpr_warn(\"Received start of new notification without finishing existing message series.\\n\");\n"
                "\t\t\thh_rm_abort_connection(curr_connection);\n"
                "\t\t\tcurr_connection = NULL;\n"
                "\t\t}\n"
                "\t\thh_rm_process_notif(recv_buff, msgq_data->recv_buff_size);\n"
                "\t\tbreak;\n"
                "\tcase HH_RM_RPC_TYPE_RPLY:\n"
                "\t\tif (curr_connection) {\n"
                "\t\t\t/* Not possible per protocol. Do something better than BUG_ON */\n"
                "\t\t\tpr_warn(\"Received start of new reply without finishing existing message series.\\n\");\n"
                "\t\t\thh_rm_abort_connection(curr_connection);\n"
                "\t\t\tcurr_connection = NULL;\n"
                "\t\t}\n"
                "\t\thh_rm_process_rply(recv_buff, msgq_data->recv_buff_size);\n"
                "\t\tbreak;\n",
            ),
            (
                "\tconnection->seq = idr_alloc_cyclic(&hh_rm_call_idr, connection,\n"
                "\t\t\t\t\t0, U16_MAX, GFP_KERNEL);\n"
                "\tmutex_unlock(&hh_rm_call_idr_lock);\n"
                "\n"
                "\tpr_debug(\"%s TX msg_id: %x\\n\", __func__, message_id);\n"
                "\tprint_hex_dump_debug(\"hh_rm_call TX: \", DUMP_PREFIX_OFFSET, 4, 1,\n"
                "\t\t\t     req_buff, req_buff_size, false);\n"
                "\t/* Send the request to the Resource Manager VM */\n"
                "\treq_ret = hh_rm_send_request(message_id,\n"
                "\t\t\t\t\treq_buff, req_buff_size,\n"
                "\t\t\t\t\tconnection);\n"
                "\tif (req_ret < 0) {\n"
                "\t\tret = ERR_PTR(req_ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\t/* Wait for response */\n"
                "\tif (wait_for_completion_interruptible(&connection->seq_done)) {\n"
                "\t\tret = ERR_PTR(-ERESTARTSYS);\n"
                "\t\tgoto out;\n"
                "\t}\n",
                "\treq_ret = idr_alloc_cyclic(&hh_rm_call_idr, connection,\n"
                "\t\t\t\t   0, U16_MAX, GFP_KERNEL);\n"
                "\tmutex_unlock(&hh_rm_call_idr_lock);\n"
                "\tif (req_ret < 0) {\n"
                "\t\tret = ERR_PTR(req_ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tconnection->seq = req_ret;\n"
                "\n"
                "\tpr_debug(\"%s TX msg_id: %x\\n\", __func__, message_id);\n"
                "\tprint_hex_dump_debug(\"hh_rm_call TX: \", DUMP_PREFIX_OFFSET, 4, 1,\n"
                "\t\t\t     req_buff, req_buff_size, false);\n"
                "\t/* Send the request to the Resource Manager VM */\n"
                "\treq_ret = hh_rm_send_request(message_id,\n"
                "\t\t\t\t\treq_buff, req_buff_size,\n"
                "\t\t\t\t\tconnection);\n"
                "\tif (req_ret < 0) {\n"
                "\t\tmutex_lock(&hh_rm_call_idr_lock);\n"
                "\t\tidr_remove(&hh_rm_call_idr, connection->seq);\n"
                "\t\tmutex_unlock(&hh_rm_call_idr_lock);\n"
                "\t\tret = ERR_PTR(req_ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\t/* Wait for response */\n"
                "\tif (wait_for_completion_interruptible(&connection->seq_done)) {\n"
                "\t\tmutex_lock(&hh_rm_call_idr_lock);\n"
                "\t\tidr_remove(&hh_rm_call_idr, connection->seq);\n"
                "\t\tmutex_unlock(&hh_rm_call_idr_lock);\n"
                "\t\tret = ERR_PTR(-ERESTARTSYS);\n"
                "\t\tgoto out;\n"
                "\t}\n",
            ),
        ],
    )
