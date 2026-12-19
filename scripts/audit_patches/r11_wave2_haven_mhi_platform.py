"""Round 11 Wave 2 deep semantic audit fixes: Haven, MHI, EBI2, IPA fmwk, GENI, ext_display, SPS, USB BAM.

Covers all 26 audited compiled sources (0 clean, 26 fixed):
   1. drivers/virt/haven/hh_ctrl.c
   2. drivers/virt/haven/hh_dbl.c
   3. drivers/virt/haven/hh_irq_lend.c
   4. drivers/virt/haven/hh_mem_notifier.c
   5. drivers/virt/haven/hh_msgq.c
   6. drivers/virt/haven/hh_rm_core.c
   7. drivers/virt/haven/hh_rm_iface.c
   8. drivers/virt/haven/hh_virt_wdt.c
   9. drivers/bus/mhi/core/mhi_boot.c
  10. drivers/bus/mhi/core/mhi_dtr.c
  11. drivers/bus/mhi/core/mhi_init.c
  12. drivers/bus/mhi/core/mhi_main.c
  13. drivers/bus/mhi/core/mhi_pm.c
  14. drivers/bus/mhi/devices/mhi_uci.c
  15. drivers/bus/qcom-ebi2.c
  16. drivers/platform/msm/ipa_fmwk/ipa_fmwk.c
  17. drivers/platform/msm/msm-geni-se.c
  18. drivers/platform/msm/msm_ext_display.c
  19. drivers/platform/msm/sps/bam.c
  20. drivers/platform/msm/sps/sps.c
  21. drivers/platform/msm/sps/sps_bam.c
  22. drivers/platform/msm/sps/sps_dma.c
  23. drivers/platform/msm/sps/sps_map.c
  24. drivers/platform/msm/sps/sps_mem.c
  25. drivers/platform/msm/sps/sps_rm.c
  26. drivers/platform/msm/usb_bam.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 11 Wave 2 Haven, MHI, EBI2, and MSM platform audit fixes."""
    # =========================================================================
    # 1. drivers/virt/haven/hh_ctrl.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/virt/haven/hh_ctrl.c",
        "/* COS17_R11_W2_HH_CTRL_FIX */",
        "hh_ctrl.c sysfs cleanup leak, NULL debugfs ERR handling, and guarded exit unregister",
        [
            (
                "\treturn sysfs_create_group(hypervisor_kobj, &version_group);\n"
                "}",
                "\tret = sysfs_create_group(hypervisor_kobj, &version_group); /* COS17_R11_W2_HH_CTRL_FIX */\n"
                "\tif (ret)\n"
                "\t\tsysfs_remove_file(hypervisor_kobj, &type_attr.attr);\n"
                "\n"
                "\treturn ret;\n"
                "}",
            ),
            (
                "\thh_dbgfs_dir = debugfs_create_dir(\"haven\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(hh_dbgfs_dir))\n"
                "\t\treturn PTR_ERR(hh_dbgfs_dir);",
                "\thh_dbgfs_dir = debugfs_create_dir(\"haven\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(hh_dbgfs_dir))\n"
                "\t\treturn hh_dbgfs_dir ? PTR_ERR(hh_dbgfs_dir) : -ENODEV;",
            ),
            (
                "static void __exit hh_ctrl_exit(void)\n"
                "{\n"
                "\thh_sysfs_unregister();\n"
                "\thh_dbgfs_unregister();\n"
                "}",
                "static void __exit hh_ctrl_exit(void)\n"
                "{\n"
                "\tif (qc_hyp_calls)\n"
                "\t\thh_sysfs_unregister();\n"
                "\thh_dbgfs_unregister();\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/virt/haven/hh_dbl.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/virt/haven/hh_dbl.c",
        "/* COS17_R11_W2_HH_DBL_FIX */",
        "hh_dbl.c callback TOCTOU snapshot, synchronize_irq, IRQ error reset, and cleanup",
        [
            (
                "\t\tif (wait_event_interruptible(cap_table_entry->cap_wq,\n"
                "\t\t\t\tcap_table_entry->rx_cap_id != HH_CAPID_INVAL))\n"
                "\t\t\treturn -ERESTARTSYS;",
                "\t\tif (wait_event_interruptible(cap_table_entry->cap_wq, /* COS17_R11_W2_HH_DBL_FIX */\n"
                "\t\t\t\tREAD_ONCE(cap_table_entry->rx_cap_id) != HH_CAPID_INVAL))\n"
                "\t\t\treturn -ERESTARTSYS;",
            ),
            (
                "\t\tif (wait_event_interruptible(cap_table_entry->cap_wq,\n"
                "\t\t\t\tcap_table_entry->tx_cap_id != HH_CAPID_INVAL))\n"
                "\t\t\treturn -ERESTARTSYS;",
                "\t\tif (wait_event_interruptible(cap_table_entry->cap_wq,\n"
                "\t\t\t\tREAD_ONCE(cap_table_entry->tx_cap_id) != HH_CAPID_INVAL))\n"
                "\t\t\treturn -ERESTARTSYS;",
            ),
            (
                "static irqreturn_t hh_dbl_rx_callback_thread(int irq, void *data)\n"
                "{\n"
                "\tstruct hh_dbl_cap_table *cap_table_entry = data;\n"
                "\n"
                "\tif (!cap_table_entry->rx_callback)\n"
                "\t\treturn IRQ_HANDLED;\n"
                "\n"
                "\tcap_table_entry->rx_callback(irq, cap_table_entry->rx_priv_data);\n"
                "\treturn IRQ_HANDLED;\n"
                "}",
                "static irqreturn_t hh_dbl_rx_callback_thread(int irq, void *data)\n"
                "{\n"
                "\tstruct hh_dbl_cap_table *cap_table_entry = data;\n"
                "\tdbl_rx_cb_t rx_cb;\n"
                "\tvoid *priv;\n"
                "\n"
                "\tspin_lock(&cap_table_entry->cap_entry_lock);\n"
                "\trx_cb = cap_table_entry->rx_callback;\n"
                "\tpriv = cap_table_entry->rx_priv_data;\n"
                "\tspin_unlock(&cap_table_entry->cap_entry_lock);\n"
                "\n"
                "\tif (!rx_cb)\n"
                "\t\treturn IRQ_HANDLED;\n"
                "\n"
                "\trx_cb(irq, priv);\n"
                "\treturn IRQ_HANDLED;\n"
                "}",
            ),
            (
                "\tstruct hh_dbl_desc *client_desc = dbl_client_desc;\n"
                "\tstruct hh_dbl_cap_table *cap_table_entry;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(client_desc))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Check if the client has manipulated the label */\n"
                "\tif (client_desc->label < 0 || client_desc->label >= HH_DBL_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcap_table_entry = &hh_dbl_cap_table[client_desc->label];\n"
                "\n"
                "\tspin_lock(&cap_table_entry->cap_entry_lock);\n"
                "\n"
                "\t/* Is the client trying to free someone else's doorbell? */\n"
                "\tif (cap_table_entry->client_desc != client_desc) {\n"
                "\t\tpr_err(\"%s: Trying to free invalid client descriptor!\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tspin_unlock(&cap_table_entry->cap_entry_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"%s: Unregistering client for label: %d\\n\", __func__,\n"
                "\t\t\t client_desc->label);\n"
                "\n"
                "\t/* Tx client still holding the \"client_desc\". Do not remove now.*/\n"
                "\tif (!cap_table_entry->tx_reg_done) {\n"
                "\t\tcap_table_entry->client_desc = NULL;\n"
                "\t\tkfree(client_desc);\n"
                "\t} else {\n"
                "\t\tpr_debug(\"%s: Tx client holding the client_desc.\\n\", __func__);\n"
                "\t}\n"
                "\n"
                "\tcap_table_entry->rx_callback = NULL;\n"
                "\tcap_table_entry->rx_priv_data = NULL;\n"
                "\tcap_table_entry->rx_reg_done = 0;\n"
                "\n"
                "\tspin_unlock(&cap_table_entry->cap_entry_lock);\n"
                "\n"
                "\treturn 0;",
                "\tstruct hh_dbl_desc *client_desc = dbl_client_desc;\n"
                "\tstruct hh_dbl_cap_table *cap_table_entry;\n"
                "\tint irq;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(client_desc))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Check if the client has manipulated the label */\n"
                "\tif (client_desc->label < 0 || client_desc->label >= HH_DBL_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcap_table_entry = &hh_dbl_cap_table[client_desc->label];\n"
                "\n"
                "\tspin_lock(&cap_table_entry->cap_entry_lock);\n"
                "\n"
                "\t/* Is the client trying to free someone else's doorbell? */\n"
                "\tif (cap_table_entry->client_desc != client_desc) {\n"
                "\t\tpr_err(\"%s: Trying to free invalid client descriptor!\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tspin_unlock(&cap_table_entry->cap_entry_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"%s: Unregistering client for label: %d\\n\", __func__,\n"
                "\t\t\t client_desc->label);\n"
                "\n"
                "\t/* Tx client still holding the \"client_desc\". Do not remove now.*/\n"
                "\tif (!cap_table_entry->tx_reg_done) {\n"
                "\t\tcap_table_entry->client_desc = NULL;\n"
                "\t\tkfree(client_desc);\n"
                "\t} else {\n"
                "\t\tpr_debug(\"%s: Tx client holding the client_desc.\\n\", __func__);\n"
                "\t}\n"
                "\n"
                "\tirq = cap_table_entry->rx_irq;\n"
                "\tcap_table_entry->rx_callback = NULL;\n"
                "\tcap_table_entry->rx_priv_data = NULL;\n"
                "\tcap_table_entry->rx_reg_done = 0;\n"
                "\n"
                "\tspin_unlock(&cap_table_entry->cap_entry_lock);\n"
                "\n"
                "\tif (irq > 0)\n"
                "\t\tsynchronize_irq(irq);\n"
                "\n"
                "\treturn 0;",
            ),
            (
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"%s: IRQ registration failed\\n\", __func__);\n"
                "\t\t\tgoto err;\n"
                "\t\t}",
                "\t\tif (ret < 0) {\n"
                "\t\t\tcap_table_entry->rx_irq = 0;\n"
                "\t\t\tpr_err(\"%s: IRQ registration failed\\n\", __func__);\n"
                "\t\t\tgoto err;\n"
                "\t\t}",
            ),
            (
                "\tfor (i = begin_idx; i >= 0; i--) {\n"
                "\t\tcap_table_entry = &hh_dbl_cap_table[i];\n"
                "\t\tkfree(cap_table_entry->rx_irq_name);\n"
                "\t}",
                "\thh_dbl_initialized = false;\n"
                "\tfor (i = begin_idx; i >= 0; i--) {\n"
                "\t\tcap_table_entry = &hh_dbl_cap_table[i];\n"
                "\t\tif (cap_table_entry->rx_irq > 0) {\n"
                "\t\t\tfree_irq(cap_table_entry->rx_irq, cap_table_entry);\n"
                "\t\t\tcap_table_entry->rx_irq = 0;\n"
                "\t\t}\n"
                "\t\tkfree(cap_table_entry->rx_irq_name);\n"
                "\t\tcap_table_entry->rx_irq_name = NULL;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/virt/haven/hh_irq_lend.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/virt/haven/hh_irq_lend.c",
        "/* COS17_R11_W2_HH_IRQ_LEND_FIX */",
        "hh_irq_lend.c notifier return/snapshot, lock/state rollback, unsigned enum bounds, and irq<=0 check",
        [
            (
                "\tstruct hh_rm_notif_vm_irq_released_payload *released;\n"
                "\tstruct hh_rm_notif_vm_irq_accepted_payload *accepted;\n"
                "\n"
                "\tif (cmd != HH_RM_NOTIF_VM_IRQ_RELEASED &&\n"
                "\t\t\tcmd != HH_RM_NOTIF_VM_IRQ_ACCEPTED)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tfor (label = 0; label < HH_IRQ_LABEL_MAX; label++) {\n"
                "\t\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\t\tif (entry->state != HH_IRQ_STATE_WAIT_RELEASE_OR_ACCEPT &&\n"
                "\t\t\t\t\tentry->state != HH_IRQ_STATE_ACCEPTED)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tswitch (cmd) {\n"
                "\t\tcase HH_RM_NOTIF_VM_IRQ_RELEASED:\n"
                "\t\t\treleased = data;\n"
                "\t\t\tif (released->virq_handle == entry->virq_handle) {\n"
                "\t\t\t\tentry->state = HH_IRQ_STATE_RELEASED;\n"
                "\t\t\t\tspin_unlock_irqrestore(&hh_irq_lend_lock,\n"
                "\t\t\t\t\t\t\t\t\tflags);\n"
                "\t\t\t\tentry->v2_handle(entry->data, cmd, label);\n"
                "\t\t\t\treturn NOTIFY_OK;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tbreak;\n"
                "\t\tcase HH_RM_NOTIF_VM_IRQ_ACCEPTED:\n"
                "\t\t\taccepted = data;\n"
                "\t\t\tif (accepted->virq_handle == entry->virq_handle) {\n"
                "\t\t\t\tentry->state = HH_IRQ_STATE_ACCEPTED;\n"
                "\t\t\t\tspin_unlock_irqrestore(&hh_irq_lend_lock,\n"
                "\t\t\t\t\t\t\t\t\tflags);\n"
                "\t\t\t\tentry->v2_handle(entry->data, cmd, label);\n"
                "\t\t\t\treturn NOTIFY_OK;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}",
                "\tstruct hh_rm_notif_vm_irq_released_payload *released; /* COS17_R11_W2_HH_IRQ_LEND_FIX */\n"
                "\tstruct hh_rm_notif_vm_irq_accepted_payload *accepted;\n"
                "\thh_irq_handle_fn_v2 cb;\n"
                "\tvoid *cb_data;\n"
                "\n"
                "\tif (!data || (cmd != HH_RM_NOTIF_VM_IRQ_RELEASED &&\n"
                "\t\t\tcmd != HH_RM_NOTIF_VM_IRQ_ACCEPTED))\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tfor (label = 0; label < HH_IRQ_LABEL_MAX; label++) {\n"
                "\t\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\t\tif (entry->state != HH_IRQ_STATE_WAIT_RELEASE_OR_ACCEPT &&\n"
                "\t\t\t\t\tentry->state != HH_IRQ_STATE_ACCEPTED)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tswitch (cmd) {\n"
                "\t\tcase HH_RM_NOTIF_VM_IRQ_RELEASED:\n"
                "\t\t\treleased = data;\n"
                "\t\t\tif (released->virq_handle == entry->virq_handle) {\n"
                "\t\t\t\tentry->state = HH_IRQ_STATE_RELEASED;\n"
                "\t\t\t\tcb = entry->v2_handle;\n"
                "\t\t\t\tcb_data = entry->data;\n"
                "\t\t\t\tspin_unlock_irqrestore(&hh_irq_lend_lock,\n"
                "\t\t\t\t\t\t\t\t\tflags);\n"
                "\t\t\t\tif (cb)\n"
                "\t\t\t\t\tcb(cb_data, cmd, label);\n"
                "\t\t\t\treturn NOTIFY_OK;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tbreak;\n"
                "\t\tcase HH_RM_NOTIF_VM_IRQ_ACCEPTED:\n"
                "\t\t\taccepted = data;\n"
                "\t\t\tif (accepted->virq_handle == entry->virq_handle) {\n"
                "\t\t\t\tentry->state = HH_IRQ_STATE_ACCEPTED;\n"
                "\t\t\t\tcb = entry->v2_handle;\n"
                "\t\t\t\tcb_data = entry->data;\n"
                "\t\t\t\tspin_unlock_irqrestore(&hh_irq_lend_lock,\n"
                "\t\t\t\t\t\t\t\t\tflags);\n"
                "\t\t\t\tif (cb)\n"
                "\t\t\t\t\tcb(cb_data, cmd, label);\n"
                "\t\t\t\treturn NOTIFY_OK;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tstruct hh_rm_notif_vm_irq_lent_payload *lent = data;\n"
                "\tint ret;\n"
                "\n"
                "\tif (cmd != HH_RM_NOTIF_VM_IRQ_LENT)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\n"
                "\tret = hh_rm_get_vm_name(lent->owner_vmid, &owner_name);\n"
                "\tif (ret) {\n"
                "\t\tpr_warn_ratelimited(\"%s: unknown name for vmid: %d\\n\", __func__,\n"
                "\t\t\t\t    lent->owner_vmid);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tfor (label = 0; label < HH_IRQ_LABEL_MAX; label++) {\n"
                "\t\tentry = &hh_irq_entries[label];\n"
                "\t\tif (entry->state != HH_IRQ_STATE_WAIT_LEND &&\n"
                "\t\t\t\tentry->state != HH_IRQ_STATE_LENT)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (label == lent->virq_label &&\n"
                "\t\t    (entry->vm_name == HH_VM_MAX ||\n"
                "\t\t     entry->vm_name == owner_name)) {\n"
                "\t\t\tentry->vmid = lent->owner_vmid;\n"
                "\t\t\tentry->virq_handle = lent->virq_handle;\n"
                "\n"
                "\t\t\tentry->state = HH_IRQ_STATE_LENT;\n"
                "\t\t\tspin_unlock_irqrestore(&hh_irq_lend_lock,\n"
                "\t\t\t\t\t       flags);\n"
                "\n"
                "\t\t\tentry->v2_handle(entry->data, cmd, label);\n"
                "\n"
                "\t\t\treturn NOTIFY_OK;\n"
                "\t\t}\n"
                "\t}",
                "\tstruct hh_rm_notif_vm_irq_lent_payload *lent = data;\n"
                "\thh_irq_handle_fn_v2 cb;\n"
                "\tvoid *cb_data;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!data || cmd != HH_RM_NOTIF_VM_IRQ_LENT)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\n"
                "\tret = hh_rm_get_vm_name(lent->owner_vmid, &owner_name);\n"
                "\tif (ret) {\n"
                "\t\tpr_warn_ratelimited(\"%s: unknown name for vmid: %d\\n\", __func__,\n"
                "\t\t\t\t    lent->owner_vmid);\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tfor (label = 0; label < HH_IRQ_LABEL_MAX; label++) {\n"
                "\t\tentry = &hh_irq_entries[label];\n"
                "\t\tif (entry->state != HH_IRQ_STATE_WAIT_LEND &&\n"
                "\t\t\t\tentry->state != HH_IRQ_STATE_LENT)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (label == lent->virq_label &&\n"
                "\t\t    (entry->vm_name == HH_VM_MAX ||\n"
                "\t\t     entry->vm_name == owner_name)) {\n"
                "\t\t\tentry->vmid = lent->owner_vmid;\n"
                "\t\t\tentry->virq_handle = lent->virq_handle;\n"
                "\n"
                "\t\t\tentry->state = HH_IRQ_STATE_LENT;\n"
                "\t\t\tcb = entry->v2_handle;\n"
                "\t\t\tcb_data = entry->data;\n"
                "\t\t\tspin_unlock_irqrestore(&hh_irq_lend_lock,\n"
                "\t\t\t\t\t       flags);\n"
                "\n"
                "\t\t\tif (cb)\n"
                "\t\t\t\tcb(cb_data, cmd, label);\n"
                "\n"
                "\t\t\treturn NOTIFY_OK;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tint ret, virq;\n"
                "\tunsigned long flags;\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\n"
                "\tif (label >= HH_IRQ_LABEL_MAX || !cb_handle)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tif (hh_rm_irq_to_virq(irq, &virq))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tif (entry->state != HH_IRQ_STATE_NONE) {\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tret = hh_rm_get_vmid(name, &entry->vmid);\n"
                "\tif (ret) {\n"
                "\t\tentry->state = HH_IRQ_STATE_NONE;\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tentry->v2_handle = cb_handle;\n"
                "\tentry->data = data;\n"
                "\tentry->state = HH_IRQ_STATE_WAIT_RELEASE_OR_ACCEPT;\n"
                "\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\n"
                "\treturn hh_rm_vm_irq_lend(entry->vmid, virq, label, &entry->virq_handle);",
                "\tint ret, virq;\n"
                "\thh_vmid_t vmid;\n"
                "\thh_virq_handle_t virq_handle = 0;\n"
                "\tunsigned long flags;\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\n"
                "\tif ((unsigned int)label >= HH_IRQ_LABEL_MAX || !cb_handle)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tif (hh_rm_irq_to_virq(irq, &virq))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tif (entry->state != HH_IRQ_STATE_NONE) {\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tret = hh_rm_get_vmid(name, &vmid);\n"
                "\tif (ret) {\n"
                "\t\tentry->state = HH_IRQ_STATE_NONE;\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tentry->vmid = vmid;\n"
                "\tentry->v2_handle = cb_handle;\n"
                "\tentry->data = data;\n"
                "\tentry->state = HH_IRQ_STATE_WAIT_RELEASE_OR_ACCEPT;\n"
                "\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\n"
                "\tret = hh_rm_vm_irq_lend(vmid, virq, label, &virq_handle);\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tif (ret) {\n"
                "\t\tentry->state = HH_IRQ_STATE_NONE;\n"
                "\t\tentry->v2_handle = NULL;\n"
                "\t\tentry->data = NULL;\n"
                "\t} else {\n"
                "\t\tentry->virq_handle = virq_handle;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\n"
                "\treturn ret;",
            ),
            (
                "int hh_irq_lend(enum hh_irq_label label, enum hh_vm_names name,\n"
                "\t\tint irq, hh_irq_handle_fn cb_handle, void *data)\n"
                "{\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\n"
                "\tif (label >= HH_IRQ_LABEL_MAX || !cb_handle)\n"
                "\t\treturn -EINVAL;",
                "int hh_irq_lend(enum hh_irq_label label, enum hh_vm_names name,\n"
                "\t\tint irq, hh_irq_handle_fn cb_handle, void *data)\n"
                "{\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\n"
                "\tif ((unsigned int)label >= HH_IRQ_LABEL_MAX || !cb_handle)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "int hh_irq_lend_notify(enum hh_irq_label label)\n"
                "{\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\n"
                "\tif (label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\tif (entry->state == HH_IRQ_STATE_NONE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn hh_rm_vm_irq_lend_notify(entry->vmid, entry->virq_handle);\n"
                "}",
                "int hh_irq_lend_notify(enum hh_irq_label label)\n"
                "{\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\tunsigned long flags;\n"
                "\thh_vmid_t vmid;\n"
                "\thh_virq_handle_t virq_handle;\n"
                "\n"
                "\tif ((unsigned int)label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tif (entry->state == HH_IRQ_STATE_NONE) {\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tvmid = entry->vmid;\n"
                "\tvirq_handle = entry->virq_handle;\n"
                "\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\n"
                "\treturn hh_rm_vm_irq_lend_notify(vmid, virq_handle);\n"
                "}",
            ),
            (
                "int hh_irq_reclaim(enum hh_irq_label label)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\n"
                "\tif (label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tif (entry->state != HH_IRQ_STATE_WAIT_RELEASE_OR_ACCEPT &&\n"
                "\t\t\t(entry->state != HH_IRQ_STATE_RELEASED))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = hh_rm_vm_irq_reclaim(entry->virq_handle);\n"
                "\tif (!ret)\n"
                "\t\tentry->state = HH_IRQ_STATE_NONE;\n"
                "\treturn ret;\n"
                "}",
                "int hh_irq_reclaim(enum hh_irq_label label)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\tunsigned long flags;\n"
                "\thh_virq_handle_t virq_handle;\n"
                "\n"
                "\tif ((unsigned int)label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tif (entry->state != HH_IRQ_STATE_WAIT_RELEASE_OR_ACCEPT &&\n"
                "\t\t\t(entry->state != HH_IRQ_STATE_RELEASED)) {\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tvirq_handle = entry->virq_handle;\n"
                "\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\n"
                "\tret = hh_rm_vm_irq_reclaim(virq_handle);\n"
                "\tif (!ret) {\n"
                "\t\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\t\tentry->state = HH_IRQ_STATE_NONE;\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t}\n"
                "\treturn ret;\n"
                "}",
            ),
            (
                "int hh_irq_wait_for_lend_v2(enum hh_irq_label label, enum hh_vm_names name,\n"
                "\t\t\t hh_irq_handle_fn_v2 on_lend, void *data)\n"
                "{\n"
                "\tunsigned long flags;\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\n"
                "\tif (label >= HH_IRQ_LABEL_MAX || !on_lend)\n"
                "\t\treturn -EINVAL;",
                "int hh_irq_wait_for_lend_v2(enum hh_irq_label label, enum hh_vm_names name,\n"
                "\t\t\t hh_irq_handle_fn_v2 on_lend, void *data)\n"
                "{\n"
                "\tunsigned long flags;\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\n"
                "\tif ((unsigned int)label >= HH_IRQ_LABEL_MAX || !on_lend)\n"
                "\t\treturn -EINVAL;",
            ),
            (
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
                "\t\tirq = hh_rm_virq_to_irq(ret, type);\n"
                "\n"
                "\tentry->state = HH_IRQ_STATE_ACCEPTED;\n"
                "\treturn irq;",
                "\tstruct hh_irq_entry *entry;\n"
                "\tunsigned long flags;\n"
                "\thh_virq_handle_t virq_handle;\n"
                "\tu32 virq;\n"
                "\tint ret; /* COS17_HH_IRQ_ACCEPT_SIGN_FIX */\n"
                "\n"
                "\tif ((unsigned int)label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tif (entry->state != HH_IRQ_STATE_LENT) {\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tvirq_handle = entry->virq_handle;\n"
                "\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\n"
                "\tif (irq != -1) {\n"
                "\t\tif (hh_rm_irq_to_virq(irq, &virq))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tret = virq;\n"
                "\t} else\n"
                "\t\tret = -1;\n"
                "\n"
                "\tret = hh_rm_vm_irq_accept(virq_handle, ret);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tif (irq == -1) {\n"
                "\t\tirq = hh_rm_virq_to_irq(ret, type);\n"
                "\t\tif (irq <= 0)\n"
                "\t\t\treturn irq ? irq : -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tentry->state = HH_IRQ_STATE_ACCEPTED;\n"
                "\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\treturn irq;",
            ),
            (
                "int hh_irq_accept_notify(enum hh_irq_label label)\n"
                "{\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\n"
                "\tif (label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tif (entry->state != HH_IRQ_STATE_ACCEPTED)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn hh_rm_vm_irq_accept_notify(entry->vmid,\n"
                "\t\t\t\t\t  entry->virq_handle);\n"
                "}",
                "int hh_irq_accept_notify(enum hh_irq_label label)\n"
                "{\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\tunsigned long flags;\n"
                "\thh_vmid_t vmid;\n"
                "\thh_virq_handle_t virq_handle;\n"
                "\n"
                "\tif ((unsigned int)label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tif (entry->state != HH_IRQ_STATE_ACCEPTED) {\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tvmid = entry->vmid;\n"
                "\tvirq_handle = entry->virq_handle;\n"
                "\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\n"
                "\treturn hh_rm_vm_irq_accept_notify(vmid, virq_handle);\n"
                "}",
            ),
            (
                "int hh_irq_release(enum hh_irq_label label)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\n"
                "\tif (label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tif (entry->state != HH_IRQ_STATE_ACCEPTED)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tret = hh_rm_vm_irq_release(entry->virq_handle);\n"
                "\tif (!ret)\n"
                "\t\tentry->state = HH_IRQ_STATE_WAIT_LEND;\n"
                "\treturn ret;\n"
                "}",
                "int hh_irq_release(enum hh_irq_label label)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\tunsigned long flags;\n"
                "\thh_virq_handle_t virq_handle;\n"
                "\n"
                "\tif ((unsigned int)label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tif (entry->state != HH_IRQ_STATE_ACCEPTED) {\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tvirq_handle = entry->virq_handle;\n"
                "\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\n"
                "\tret = hh_rm_vm_irq_release(virq_handle);\n"
                "\tif (!ret) {\n"
                "\t\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\t\tentry->state = HH_IRQ_STATE_WAIT_LEND;\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t}\n"
                "\treturn ret;\n"
                "}",
            ),
            (
                "int hh_irq_release_notify(enum hh_irq_label label)\n"
                "{\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\n"
                "\tif (label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tif (entry->state != HH_IRQ_STATE_ACCEPTED &&\n"
                "\t\t\tentry->state != HH_IRQ_STATE_WAIT_LEND)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn hh_rm_vm_irq_release_notify(entry->vmid,\n"
                "\t\t\t\t\t  entry->virq_handle);\n"
                "}",
                "int hh_irq_release_notify(enum hh_irq_label label)\n"
                "{\n"
                "\tstruct hh_irq_entry *entry;\n"
                "\tunsigned long flags;\n"
                "\thh_vmid_t vmid;\n"
                "\thh_virq_handle_t virq_handle;\n"
                "\n"
                "\tif ((unsigned int)label >= HH_IRQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tentry = &hh_irq_entries[label];\n"
                "\n"
                "\tspin_lock_irqsave(&hh_irq_lend_lock, flags);\n"
                "\tif (entry->state != HH_IRQ_STATE_ACCEPTED &&\n"
                "\t\t\tentry->state != HH_IRQ_STATE_WAIT_LEND) {\n"
                "\t\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tvmid = entry->vmid;\n"
                "\tvirq_handle = entry->virq_handle;\n"
                "\tspin_unlock_irqrestore(&hh_irq_lend_lock, flags);\n"
                "\n"
                "\treturn hh_rm_vm_irq_release_notify(vmid, virq_handle);\n"
                "}",
            ),
            (
                "\treturn hh_rm_register_notifier(&hh_irq_released_accepted_nb);\n"
                "}",
                "\tret = hh_rm_register_notifier(&hh_irq_released_accepted_nb);\n"
                "\tif (ret)\n"
                "\t\thh_rm_unregister_notifier(&hh_irq_lent_nb);\n"
                "\n"
                "\treturn ret;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/virt/haven/hh_mem_notifier.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/virt/haven/hh_mem_notifier.c",
        "/* COS17_R11_W2_HH_MEM_NOTIF_FIX */",
        "hh_mem_notifier.c cookie ERR_PTR/bounds validation and NULL msg guard",
        [
            (
                "\tif (!cookie)\n"
                "\t\treturn;",
                "\tif (IS_ERR_OR_NULL(cookie) || /* COS17_R11_W2_HH_MEM_NOTIF_FIX */\n"
                "\t    entry < mem_notifier_entries ||\n"
                "\t    entry >= &mem_notifier_entries[HH_MEM_NOTIFIER_TAG_MAX] ||\n"
                "\t    (((const char *)entry - (const char *)mem_notifier_entries) %\n"
                "\t     sizeof(*entry)))\n"
                "\t\treturn;",
            ),
            (
                "\tif ((action != HH_RM_NOTIF_MEM_SHARED) &&\n"
                "\t    (action != HH_RM_NOTIF_MEM_RELEASED) &&\n"
                "\t    (action != HH_RM_NOTIF_MEM_ACCEPTED))\n"
                "\t\treturn NOTIFY_DONE;",
                "\tif (!msg || ((action != HH_RM_NOTIF_MEM_SHARED) &&\n"
                "\t    (action != HH_RM_NOTIF_MEM_RELEASED) &&\n"
                "\t    (action != HH_RM_NOTIF_MEM_ACCEPTED)))\n"
                "\t\treturn NOTIFY_DONE;",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/virt/haven/hh_msgq.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/virt/haven/hh_msgq.c",
        "/* COS17_R11_W2_HH_MSGQ_FIX */",
        "hh_msgq.c ERR_PTR(-ENOMEM) sign fix, recv_size bounds, client_desc validation, GFP_KERNEL, and cleanup",
        [
            (
                "\tcase HH_ERROR_OK:\n"
                "\t\t*recv_size = resp.recv_size;\n"
                "\t\tcap_table_entry->rx_empty = !resp.not_empty;\n"
                "\t\tret = 0;\n"
                "\t\tbreak;",
                "\tcase HH_ERROR_OK: /* COS17_R11_W2_HH_MSGQ_FIX */\n"
                "\t\tif (resp.recv_size > buff_size) {\n"
                "\t\t\tret = -EPROTO;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\t*recv_size = resp.recv_size;\n"
                "\t\tcap_table_entry->rx_empty = !resp.not_empty;\n"
                "\t\tret = 0;\n"
                "\t\tbreak;",
            ),
            (
                "\tif (!client_desc || !buff || !buff_size || !recv_size)\n"
                "\t\treturn -EINVAL;",
                "\tif (IS_ERR_OR_NULL(client_desc) || !buff || !buff_size || !recv_size ||\n"
                "\t    (unsigned int)client_desc->label >= HH_MSGQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tspin_lock(&cap_table_entry->cap_entry_lock);\n"
                "\n"
                "\tif (!cap_table_entry->rx_irq) {",
                "\tspin_lock(&cap_table_entry->cap_entry_lock);\n"
                "\n"
                "\tif (cap_table_entry->client_desc != client_desc) {\n"
                "\t\tpr_err(\"%s: Invalid client descriptor\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tif (!cap_table_entry->rx_irq) {",
            ),
            (
                "\tif (!client_desc || !buff || !size)\n"
                "\t\treturn -EINVAL;",
                "\tif (IS_ERR_OR_NULL(client_desc) || !buff || !size ||\n"
                "\t    (unsigned int)client_desc->label >= HH_MSGQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tspin_lock(&cap_table_entry->cap_entry_lock);\n"
                "\n"
                "\tif (!cap_table_entry->tx_irq) {",
                "\tspin_lock(&cap_table_entry->cap_entry_lock);\n"
                "\n"
                "\tif (cap_table_entry->client_desc != client_desc) {\n"
                "\t\tpr_err(\"%s: Invalid client descriptor\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tif (!cap_table_entry->tx_irq) {",
            ),
            (
                "\tif (label < 0 || label >= HH_MSGQ_LABEL_MAX)\n"
                "\t\treturn ERR_PTR(-EINVAL);",
                "\tif ((unsigned int)label >= HH_MSGQ_LABEL_MAX)\n"
                "\t\treturn ERR_PTR(-EINVAL);",
            ),
            (
                "\tif (!client_desc) {\n"
                "\t\tspin_unlock(&cap_table_entry->cap_entry_lock);\n"
                "\t\treturn ERR_PTR(ENOMEM);\n"
                "\t}",
                "\tif (!client_desc) {\n"
                "\t\tspin_unlock(&cap_table_entry->cap_entry_lock);\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}",
            ),
            (
                "\tif (!client_desc)\n"
                "\t\treturn -EINVAL;",
                "\tif (IS_ERR_OR_NULL(client_desc) ||\n"
                "\t    (unsigned int)client_desc->label >= HH_MSGQ_LABEL_MAX)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tfor (i = begin_idx; i >= 0; i--) {\n"
                "\t\tcap_table_entry = &hh_msgq_cap_table[i];\n"
                "\n"
                "\t\tkfree(cap_table_entry->tx_irq_name);\n"
                "\t\tkfree(cap_table_entry->rx_irq_name);\n"
                "\t}",
                "\thh_msgq_initialized = false;\n"
                "\tfor (i = begin_idx; i >= 0; i--) {\n"
                "\t\tcap_table_entry = &hh_msgq_cap_table[i];\n"
                "\n"
                "\t\tif (cap_table_entry->tx_irq > 0) {\n"
                "\t\t\tfree_irq(cap_table_entry->tx_irq, cap_table_entry);\n"
                "\t\t\tcap_table_entry->tx_irq = 0;\n"
                "\t\t}\n"
                "\t\tif (cap_table_entry->rx_irq > 0) {\n"
                "\t\t\tfree_irq(cap_table_entry->rx_irq, cap_table_entry);\n"
                "\t\t\tcap_table_entry->rx_irq = 0;\n"
                "\t\t}\n"
                "\t\tkfree(cap_table_entry->tx_irq_name);\n"
                "\t\tcap_table_entry->tx_irq_name = NULL;\n"
                "\t\tkfree(cap_table_entry->rx_irq_name);\n"
                "\t\tcap_table_entry->rx_irq_name = NULL;\n"
                "\t}",
            ),
            (
                "\t\tcap_table_entry->tx_irq_name = kasprintf(GFP_ATOMIC,\n"
                "\t\t\t\t\t\t\t\"hh_msgq_tx_%d\", i);",
                "\t\tcap_table_entry->tx_irq_name = kasprintf(GFP_KERNEL,\n"
                "\t\t\t\t\t\t\t\"hh_msgq_tx_%d\", i);",
            ),
            (
                "\t\tcap_table_entry->rx_irq_name = kasprintf(GFP_ATOMIC,\n"
                "\t\t\t\t\t\t\t\"hh_msgq_rx_%d\", i);",
                "\t\tcap_table_entry->rx_irq_name = kasprintf(GFP_KERNEL,\n"
                "\t\t\t\t\t\t\t\"hh_msgq_rx_%d\", i);",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/virt/haven/hh_rm_core.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/virt/haven/hh_rm_core.c",
        "/* COS17_R11_W2_HH_RM_CORE_FIX */",
        "hh_rm_core.c kref UAF fix, curr_connection mutex, reply/cont/req bounds, virq range, probe/remove cleanup",
        [
            (
                "#include <linux/completion.h>",
                "#include <linux/completion.h>\n"
                "#include <linux/kref.h> /* COS17_R11_W2_HH_RM_CORE_FIX */",
            ),
            (
                "struct hh_rm_connection {\n"
                "\tvoid *payload;\n"
                "\tsize_t size;\n"
                "\tu32 msg_id;",
                "struct hh_rm_connection {\n"
                "\tvoid *payload;\n"
                "\tsize_t size;\n"
                "\tsize_t max_size;\n"
                "\tu32 msg_id;",
            ),
            (
                "\tstruct completion seq_done;\n"
                "};",
                "\tstruct completion seq_done;\n"
                "\tstruct kref refcount;\n"
                "};",
            ),
            (
                "static struct hh_rm_connection *curr_connection;",
                "static DEFINE_MUTEX(hh_rm_curr_conn_lock);\n"
                "static struct hh_rm_connection *curr_connection;",
            ),
            (
                "\tinit_completion(&connection->seq_done);\n"
                "\n"
                "\tconnection->msg_id = msg_id;\n"
                "\n"
                "\treturn connection;\n"
                "}",
                "\tinit_completion(&connection->seq_done);\n"
                "\tkref_init(&connection->refcount);\n"
                "\n"
                "\tconnection->msg_id = msg_id;\n"
                "\n"
                "\treturn connection;\n"
                "}\n"
                "\n"
                "static void hh_rm_release_connection(struct kref *kref)\n"
                "{\n"
                "\tstruct hh_rm_connection *connection =\n"
                "\t\tcontainer_of(kref, struct hh_rm_connection, refcount);\n"
                "\n"
                "\tkfree(connection->payload);\n"
                "\tkfree(connection);\n"
                "}",
            ),
            (
                "\tconnection->num_fragments = hdr->fragments;\n"
                "\tconnection->fragments_received = 0;\n"
                "\tconnection->type = hdr->type;\n"
                "\n"
                "\t/* Some of the 'reply' types doesn't contain any payload */\n"
                "\tif (!payload_size)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmax_buf_size = payload_size +\n"
                "\t\t\t(hdr->fragments * HH_RM_MAX_MSG_SIZE_BYTES);\n"
                "\n"
                "\tif (payload_size > max_buf_size) {\n"
                "\t\tpr_err(\"%s: Payload size exceeds max buff size\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* If the data is split into multiple fragments, allocate a large\n"
                "\t * enough buffer to hold the payloads for all the fragments.\n"
                "\t */\n"
                "\tconnection->payload = kzalloc(max_buf_size, GFP_KERNEL);\n"
                "\tif (!connection->payload)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tmemcpy(connection->payload, recv_buff + hdr_size, payload_size);\n"
                "\tconnection->size = payload_size;",
                "\tif (hdr->fragments > HH_RM_MAX_NUM_FRAGMENTS ||\n"
                "\t    payload_size > HH_MSGQ_MAX_MSG_SIZE_BYTES ||\n"
                "\t    (hdr->fragments && !payload_size)) {\n"
                "\t\tpr_err(\"%s: Invalid fragment/payload metadata (%u, %zu)\\n\",\n"
                "\t\t       __func__, hdr->fragments, payload_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tconnection->num_fragments = hdr->fragments;\n"
                "\tconnection->fragments_received = 0;\n"
                "\tconnection->type = hdr->type;\n"
                "\n"
                "\t/* Some of the 'reply' types doesn't contain any payload */\n"
                "\tif (!payload_size)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmax_buf_size = payload_size +\n"
                "\t\t\t((size_t)hdr->fragments * HH_RM_MAX_MSG_SIZE_BYTES);\n"
                "\n"
                "\tif (payload_size > max_buf_size) {\n"
                "\t\tpr_err(\"%s: Payload size exceeds max buff size\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* If the data is split into multiple fragments, allocate a large\n"
                "\t * enough buffer to hold the payloads for all the fragments.\n"
                "\t */\n"
                "\tconnection->payload = kzalloc(max_buf_size, GFP_KERNEL);\n"
                "\tif (!connection->payload)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tmemcpy(connection->payload, recv_buff + hdr_size, payload_size);\n"
                "\tconnection->size = payload_size;\n"
                "\tconnection->max_size = max_buf_size;",
            ),
            (
                "\tif (curr_connection) {\n"
                "\t\tpr_err(\"Received new notification from RM-VM before completing last connection\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tconnection = hh_rm_alloc_connection(hdr->msg_id);",
                "\tconnection = hh_rm_alloc_connection(hdr->msg_id);",
            ),
            (
                "\tif (hh_rm_init_connection_buff(connection, msg, sizeof(*hdr), msg_size - sizeof(*hdr))) {\n"
                "\t\tkfree(connection);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hdr->fragments) {\n"
                "\t\tkfree(connection->payload);\n"
                "\t\tkfree(connection);\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\t}",
                "\tif (hh_rm_init_connection_buff(connection, msg, sizeof(*hdr), msg_size - sizeof(*hdr))) {\n"
                "\t\tkref_put(&connection->refcount, hh_rm_release_connection);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (hdr->fragments) {\n"
                "\t\tkref_put(&connection->refcount, hh_rm_release_connection);\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\t}",
            ),
            (
                "\t\t\tpr_err(\"%s: Invalid size for VM_STATUS notif: %u\\n\",",
                "\t\t\tpr_err(\"%s: Invalid size for VM_STATUS notif: %zu\\n\",",
            ),
            (
                "\t\t\tpr_err(\"%s: Invalid size for VM_IRQ_LENT notif: %u\\n\",",
                "\t\t\tpr_err(\"%s: Invalid size for VM_IRQ_LENT notif: %zu\\n\",",
            ),
            (
                "\t\t\tpr_err(\"%s: Invalid size for VM_IRQ_REL notif: %u\\n\",",
                "\t\t\tpr_err(\"%s: Invalid size for VM_IRQ_REL notif: %zu\\n\",",
            ),
            (
                "\t\t\tpr_err(\"%s: Invalid size for VM_IRQ_ACCEPTED notif: %u\\n\",",
                "\t\t\tpr_err(\"%s: Invalid size for VM_IRQ_ACCEPTED notif: %zu\\n\",",
            ),
            (
                "\t\t\tpr_err(\"%s: Invalid size for MEM_SHARED notif: %u\\n\",",
                "\t\t\tpr_err(\"%s: Invalid size for MEM_SHARED notif: %zu\\n\",",
            ),
            (
                "\t\t\tpr_err(\"%s: Invalid size for MEM_RELEASED notif: %u\\n\",",
                "\t\t\tpr_err(\"%s: Invalid size for MEM_RELEASED notif: %zu\\n\",",
            ),
            (
                "\t\t\tpr_err(\"%s: Invalid size for MEM_ACCEPTED notif: %u\\n\",",
                "\t\t\tpr_err(\"%s: Invalid size for MEM_ACCEPTED notif: %zu\\n\",",
            ),
            (
                "\t\t\t\tpr_err(\"%s: Invalid size for VM_CONSOLE_CHARS notify %u\\n\",\n"
                "\t\t\t\t       __func__, payload_size);\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tpr_err(\"%s: Invalid size for VM_CONSOLE_CHARS notify %u\\n\",\n"
                "\t\t\t\t__func__, payload_size);\n"
                "\t\t\tgoto err;\n"
                "\t\t}",
                "\t\t\t\tpr_err(\"%s: Invalid size for VM_CONSOLE_CHARS notify %zu\\n\",\n"
                "\t\t\t\t       __func__, payload_size);\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tpr_err(\"%s: Invalid size for VM_CONSOLE_CHARS notify %zu\\n\",\n"
                "\t\t\t\t__func__, payload_size);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}",
            ),
            (
                "err:\n"
                "\tif (connection) {\n"
                "\t\tkfree(payload);\n"
                "\t\tkfree(connection);\n"
                "\t}\n"
                "\n"
                "\treturn ret;",
                "err:\n"
                "\tif (connection)\n"
                "\t\tkref_put(&connection->refcount, hh_rm_release_connection);\n"
                "\n"
                "\treturn ret;",
            ),
            (
                "\tif (curr_connection) {\n"
                "\t\tpr_err(\"Received new reply from RM-VM before completing last connection\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (mutex_lock_interruptible(&hh_rm_call_idr_lock)) {\n"
                "\t\tret = -ERESTARTSYS;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tconnection = idr_find(&hh_rm_call_idr, hdr->seq);\n"
                "\tmutex_unlock(&hh_rm_call_idr_lock);\n"
                "\n"
                "\tif (!connection || connection->seq != hdr->seq ||\n"
                "\t    connection->msg_id != hdr->msg_id) {\n"
                "\t\tpr_err(\"%s: Failed to get the connection info for seq: %d\\n\",\n"
                "\t\t\t__func__, hdr->seq);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tpayload_size = recv_buff_size - sizeof(*reply_hdr);\n"
                "\n"
                "\tret = hh_rm_init_connection_buff(connection, recv_buff,\n"
                "\t\t\t\t\tsizeof(*reply_hdr), payload_size);\n"
                "\tif (ret < 0) {\n"
                "\t\tconnection->ret = ret;\n"
                "\t\tcomplete(&connection->seq_done);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tcurr_connection = connection;\n"
                "\n"
                "\tconnection->rm_error = reply_hdr->err_code;\n"
                "\n"
                "\t/*\n"
                "\t * If the data is composed of a single message, wakeup the\n"
                "\t * receiver immediately.\n"
                "\t *\n"
                "\t * Else, if the data is split into multiple fragments, fill\n"
                "\t * this buffer as and when the fragments arrive, and finally\n"
                "\t * wakeup the receiver upon reception of the last fragment.\n"
                "\t */\n"
                "\tif (!hdr->fragments) {\n"
                "\t\tcurr_connection = NULL;\n"
                "\t\tcomplete(&connection->seq_done);\n"
                "\t}",
                "\tif (recv_buff_size < sizeof(*reply_hdr)) {\n"
                "\t\tpr_err(\"%s: Reply message too small: %zu\\n\",\n"
                "\t\t       __func__, recv_buff_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (curr_connection) {\n"
                "\t\tpr_err(\"Received new reply from RM-VM before completing last connection\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&hh_rm_call_idr_lock);\n"
                "\tconnection = idr_find(&hh_rm_call_idr, hdr->seq);\n"
                "\tif (!connection || connection->seq != hdr->seq ||\n"
                "\t    connection->msg_id != hdr->msg_id) {\n"
                "\t\tmutex_unlock(&hh_rm_call_idr_lock);\n"
                "\t\tpr_err(\"%s: Failed to get the connection info for seq: %d\\n\",\n"
                "\t\t\t__func__, hdr->seq);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tkref_get(&connection->refcount);\n"
                "\tmutex_unlock(&hh_rm_call_idr_lock);\n"
                "\n"
                "\tpayload_size = recv_buff_size - sizeof(*reply_hdr);\n"
                "\n"
                "\tret = hh_rm_init_connection_buff(connection, recv_buff,\n"
                "\t\t\t\t\tsizeof(*reply_hdr), payload_size);\n"
                "\tif (ret < 0) {\n"
                "\t\tconnection->ret = ret;\n"
                "\t\tcomplete(&connection->seq_done);\n"
                "\t\tkref_put(&connection->refcount, hh_rm_release_connection);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tconnection->rm_error = reply_hdr->err_code;\n"
                "\n"
                "\t/*\n"
                "\t * If the data is composed of a single message, wakeup the\n"
                "\t * receiver immediately.\n"
                "\t *\n"
                "\t * Else, if the data is split into multiple fragments, fill\n"
                "\t * this buffer as and when the fragments arrive, and finally\n"
                "\t * wakeup the receiver upon reception of the last fragment.\n"
                "\t */\n"
                "\tif (!hdr->fragments) {\n"
                "\t\tcomplete(&connection->seq_done);\n"
                "\t\tkref_put(&connection->refcount, hh_rm_release_connection);\n"
                "\t} else {\n"
                "\t\tcurr_connection = connection;\n"
                "\t}",
            ),
            (
                "static int hh_rm_process_cont(void *recv_buff, size_t recv_buff_size)\n"
                "{\n"
                "\tstruct hh_rm_rpc_hdr *hdr = recv_buff;\n"
                "\tstruct hh_rm_connection *connection = curr_connection;\n"
                "\tsize_t payload_size;\n"
                "\n"
                "\tif (!connection) {\n"
                "\t\tpr_err(\"%s: not processing a fragmented connection\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (connection->msg_id != hdr->msg_id) {\n"
                "\t\tpr_err(\"%s: got message id %x when expecting %x\\n\",\n"
                "\t\t\t__func__, hdr->msg_id, connection->msg_id);\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * hdr->fragments preserves the value from the first 'reply/notif'\n"
                "\t * message. For the sake of sanity, check if it's still intact.\n"
                "\t */\n"
                "\tif (connection->num_fragments != hdr->fragments) {\n"
                "\t\tpr_err(\"%s: Number of fragments mismatch for seq: %d\\n\",\n"
                "\t\t\t__func__, hdr->seq);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpayload_size = recv_buff_size - sizeof(*hdr);\n"
                "\n"
                "\t/* Keep appending the data to the previous fragment's end */\n"
                "\tmemcpy(connection->payload + connection->size,\n"
                "\t\trecv_buff + sizeof(*hdr), payload_size);\n"
                "\tconnection->size += payload_size;\n"
                "\n"
                "\tconnection->fragments_received++;\n"
                "\tif (connection->fragments_received == connection->num_fragments) {\n"
                "\t\tcurr_connection = NULL;\n"
                "\t\tcomplete(&connection->seq_done);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "static void hh_rm_abort_connection(struct hh_rm_connection *connection);\n"
                "\n"
                "static int hh_rm_process_cont(void *recv_buff, size_t recv_buff_size)\n"
                "{\n"
                "\tstruct hh_rm_rpc_hdr *hdr = recv_buff;\n"
                "\tstruct hh_rm_connection *connection = curr_connection;\n"
                "\tsize_t payload_size;\n"
                "\n"
                "\tif (!connection) {\n"
                "\t\tpr_err(\"%s: not processing a fragmented connection\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (recv_buff_size < sizeof(*hdr) || !connection->payload) {\n"
                "\t\tpr_err(\"%s: invalid continuation packet size %zu\\n\",\n"
                "\t\t       __func__, recv_buff_size);\n"
                "\t\thh_rm_abort_connection(connection);\n"
                "\t\tcurr_connection = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (connection->msg_id != hdr->msg_id) {\n"
                "\t\tpr_err(\"%s: got message id %x when expecting %x\\n\",\n"
                "\t\t\t__func__, hdr->msg_id, connection->msg_id);\n"
                "\t\thh_rm_abort_connection(connection);\n"
                "\t\tcurr_connection = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * hdr->fragments preserves the value from the first 'reply/notif'\n"
                "\t * message. For the sake of sanity, check if it's still intact.\n"
                "\t */\n"
                "\tif (connection->num_fragments != hdr->fragments ||\n"
                "\t    connection->fragments_received >= connection->num_fragments) {\n"
                "\t\tpr_err(\"%s: Number of fragments mismatch for seq: %d\\n\",\n"
                "\t\t\t__func__, hdr->seq);\n"
                "\t\thh_rm_abort_connection(connection);\n"
                "\t\tcurr_connection = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpayload_size = recv_buff_size - sizeof(*hdr);\n"
                "\tif (payload_size > HH_RM_MAX_MSG_SIZE_BYTES ||\n"
                "\t    payload_size > connection->max_size - connection->size) {\n"
                "\t\tpr_err(\"%s: continuation payload overflow (%zu)\\n\",\n"
                "\t\t       __func__, payload_size);\n"
                "\t\thh_rm_abort_connection(connection);\n"
                "\t\tcurr_connection = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* Keep appending the data to the previous fragment's end */\n"
                "\tmemcpy(connection->payload + connection->size,\n"
                "\t\trecv_buff + sizeof(*hdr), payload_size);\n"
                "\tconnection->size += payload_size;\n"
                "\n"
                "\tconnection->fragments_received++;\n"
                "\tif (connection->fragments_received == connection->num_fragments) {\n"
                "\t\tcurr_connection = NULL;\n"
                "\t\tcomplete(&connection->seq_done);\n"
                "\t\tkref_put(&connection->refcount, hh_rm_release_connection);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "static void hh_rm_abort_connection(struct hh_rm_connection *connection)\n"
                "{\n"
                "\tswitch (connection->type) {\n"
                "\tcase HH_RM_RPC_TYPE_RPLY:\n"
                "\t\tconnection->ret = -EIO;\n"
                "\t\tcomplete(&connection->seq_done);\n"
                "\t\tbreak;\n"
                "\tcase HH_RM_RPC_TYPE_NOTIF:\n"
                "\t\tfallthrough;\n"
                "\tdefault:\n"
                "\t\tkfree(connection->payload);\n"
                "\t\tkfree(connection);\n"
                "\t}\n"
                "}",
                "static void hh_rm_abort_connection(struct hh_rm_connection *connection)\n"
                "{\n"
                "\tswitch (connection->type) {\n"
                "\tcase HH_RM_RPC_TYPE_RPLY:\n"
                "\t\tconnection->ret = -EIO;\n"
                "\t\tcomplete(&connection->seq_done);\n"
                "\t\tkref_put(&connection->refcount, hh_rm_release_connection);\n"
                "\t\tbreak;\n"
                "\tcase HH_RM_RPC_TYPE_NOTIF:\n"
                "\t\tfallthrough;\n"
                "\tdefault:\n"
                "\t\tkref_put(&connection->refcount, hh_rm_release_connection);\n"
                "\t}\n"
                "}",
            ),
            (
                "\tswitch (hdr->type) {\n"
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
                "\t\tbreak;\n"
                "\tcase HH_RM_RPC_TYPE_CONT:\n"
                "\t\tif (!curr_connection) {\n"
                "\t\t\t/* Not possible per protocol. Do something better than BUG_ON */\n"
                "\t\t\tpr_warn(\"Received a continuation message without receiving initial message\\n\");\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\thh_rm_process_cont(recv_buff, msgq_data->recv_buff_size);\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tpr_err(\"%s: Invalid message type (%d) received\\n\",\n"
                "\t\t\t__func__, hdr->type);\n"
                "\t}",
                "\tswitch (hdr->type) {\n"
                "\tcase HH_RM_RPC_TYPE_NOTIF:\n"
                "\t\tmutex_lock(&hh_rm_curr_conn_lock);\n"
                "\t\tif (curr_connection) {\n"
                "\t\t\t/* Not possible per protocol. Do something better than BUG_ON */\n"
                "\t\t\tpr_warn(\"Received start of new notification without finishing existing message series.\\n\");\n"
                "\t\t\thh_rm_abort_connection(curr_connection);\n"
                "\t\t\tcurr_connection = NULL;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&hh_rm_curr_conn_lock);\n"
                "\t\thh_rm_process_notif(recv_buff, msgq_data->recv_buff_size);\n"
                "\t\tbreak;\n"
                "\tcase HH_RM_RPC_TYPE_RPLY:\n"
                "\t\tmutex_lock(&hh_rm_curr_conn_lock);\n"
                "\t\tif (curr_connection) {\n"
                "\t\t\t/* Not possible per protocol. Do something better than BUG_ON */\n"
                "\t\t\tpr_warn(\"Received start of new reply without finishing existing message series.\\n\");\n"
                "\t\t\thh_rm_abort_connection(curr_connection);\n"
                "\t\t\tcurr_connection = NULL;\n"
                "\t\t}\n"
                "\t\thh_rm_process_rply(recv_buff, msgq_data->recv_buff_size);\n"
                "\t\tmutex_unlock(&hh_rm_curr_conn_lock);\n"
                "\t\tbreak;\n"
                "\tcase HH_RM_RPC_TYPE_CONT:\n"
                "\t\tmutex_lock(&hh_rm_curr_conn_lock);\n"
                "\t\tif (!curr_connection) {\n"
                "\t\t\t/* Not possible per protocol. Do something better than BUG_ON */\n"
                "\t\t\tpr_warn(\"Received a continuation message without receiving initial message\\n\");\n"
                "\t\t\tmutex_unlock(&hh_rm_curr_conn_lock);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\thh_rm_process_cont(recv_buff, msgq_data->recv_buff_size);\n"
                "\t\tmutex_unlock(&hh_rm_curr_conn_lock);\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tpr_err(\"%s: Invalid message type (%d) received\\n\",\n"
                "\t\t\t__func__, hdr->type);\n"
                "\t}",
            ),
            (
                "\t\trecv_buff = kzalloc(HH_MSGQ_MAX_MSG_SIZE_BYTES, GFP_KERNEL);\n"
                "\t\tif (!recv_buff)\n"
                "\t\t\tcontinue;",
                "\t\trecv_buff = kzalloc(HH_MSGQ_MAX_MSG_SIZE_BYTES, GFP_KERNEL);\n"
                "\t\tif (!recv_buff) {\n"
                "\t\t\tmsleep(1);\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
            ),
            (
                "\t\t} else if (recv_buff_size <= sizeof(struct hh_rm_rpc_hdr)) {",
                "\t\t} else if (recv_buff_size <= sizeof(struct hh_rm_rpc_hdr) ||\n"
                "\t\t\t   recv_buff_size > HH_MSGQ_MAX_MSG_SIZE_BYTES) {",
            ),
            (
                "\t\tmsgq_data = kzalloc(sizeof(*msgq_data), GFP_KERNEL);\n"
                "\t\tif (!msgq_data) {\n"
                "\t\t\tkfree(recv_buff);\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
                "\t\tmsgq_data = kzalloc(sizeof(*msgq_data), GFP_KERNEL);\n"
                "\t\tif (!msgq_data) {\n"
                "\t\t\tkfree(recv_buff);\n"
                "\t\t\tmsleep(1);\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
            ),
            (
                "\tnum_fragments = (req_buff_size + HH_RM_MAX_MSG_SIZE_BYTES - 1) /\n"
                "\t\t\tHH_RM_MAX_MSG_SIZE_BYTES;",
                "\tif (!req_buff_size)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (req_buff_size >\n"
                "\t    (size_t)(HH_RM_MAX_NUM_FRAGMENTS + 1) * HH_RM_MAX_MSG_SIZE_BYTES)\n"
                "\t\treturn -E2BIG;\n"
                "\n"
                "\tnum_fragments = (req_buff_size + HH_RM_MAX_MSG_SIZE_BYTES - 1) /\n"
                "\t\t\tHH_RM_MAX_MSG_SIZE_BYTES;",
            ),
            (
                "\tconnection = hh_rm_alloc_connection(message_id);\n"
                "\tif (IS_ERR_OR_NULL(connection))\n"
                "\t\treturn connection;\n"
                "\n"
                "\t/* Allocate a new seq number for this connection */\n"
                "\tif (mutex_lock_interruptible(&hh_rm_call_idr_lock)) {\n"
                "\t\tkfree(connection);\n"
                "\t\treturn ERR_PTR(-ERESTARTSYS);\n"
                "\t}",
                "\tconnection = hh_rm_alloc_connection(message_id);\n"
                "\tif (IS_ERR(connection))\n"
                "\t\treturn connection;\n"
                "\n"
                "\t/* Allocate a new seq number for this connection */\n"
                "\tif (mutex_lock_interruptible(&hh_rm_call_idr_lock)) {\n"
                "\t\tkref_put(&connection->refcount, hh_rm_release_connection);\n"
                "\t\treturn ERR_PTR(-ERESTARTSYS);\n"
                "\t}",
            ),
            (
                "\tif (connection->rm_error) {\n"
                "\t\tpr_err(\"%s: Reply for seq:%d failed with RM err: %d\\n\",\n"
                "\t\t\t__func__, connection->seq, connection->rm_error);\n"
                "\t\tret = ERR_PTR(hh_remap_error(connection->rm_error));\n"
                "\t\tkfree(connection->payload);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (connection->ret) {\n"
                "\t\tret = ERR_PTR(connection->ret);\n"
                "\t\tkfree(connection->payload);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tprint_hex_dump_debug(\"hh_rm_call RX: \", DUMP_PREFIX_OFFSET, 4, 1,\n"
                "\t\t\t     connection->payload, connection->size,\n"
                "\t\t\t     false);\n"
                "\n"
                "\tret = connection->payload;\n"
                "\t*resp_buff_size = connection->size;\n"
                "\n"
                "out:\n"
                "\tkfree(connection);\n"
                "\treturn ret;",
                "\tif (connection->rm_error) {\n"
                "\t\tpr_err(\"%s: Reply for seq:%d failed with RM err: %d\\n\",\n"
                "\t\t\t__func__, connection->seq, connection->rm_error);\n"
                "\t\tret = ERR_PTR(hh_remap_error(connection->rm_error));\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (connection->ret) {\n"
                "\t\tret = ERR_PTR(connection->ret);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tprint_hex_dump_debug(\"hh_rm_call RX: \", DUMP_PREFIX_OFFSET, 4, 1,\n"
                "\t\t\t     connection->payload, connection->size,\n"
                "\t\t\t     false);\n"
                "\n"
                "\tret = connection->payload;\n"
                "\t*resp_buff_size = connection->size;\n"
                "\tconnection->payload = NULL;\n"
                "\n"
                "out:\n"
                "\tkref_put(&connection->refcount, hh_rm_release_connection);\n"
                "\treturn ret;",
            ),
            (
                "\tif (virq == HH_RM_NO_IRQ_ALLOC) {\n"
                "\t\t/* Get the next free vIRQ.\n"
                "\t\t * Subtract 32 from the base virq to get the base SPI.\n"
                "\t\t */\n"
                "\t\tret = virq = ida_alloc_range(&hh_rm_free_virq_ida,\n"
                "\t\t\t\t\thh_rm_base_virq - 32,\n"
                "\t\t\t\t\tGIC_V3_SPI_MAX, GFP_KERNEL);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n"
                "\n"
                "\t\t/* Add 32 offset to make interrupt as hwirq */\n"
                "\t\tvirq += 32;\n"
                "\n"
                "\t\t/* Bind the vIRQ */\n"
                "\t\tret = hh_rm_vm_irq_accept(res_entry->virq_handle, virq);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto err;\n"
                "\t} else if ((virq - 32) < 0) {",
                "\tif (virq == HH_RM_NO_IRQ_ALLOC) {\n"
                "\t\tif (hh_rm_base_virq < 32 ||\n"
                "\t\t    hh_rm_base_virq - 32 > GIC_V3_SPI_MAX - 33)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\t/* Get the next free vIRQ.\n"
                "\t\t * Subtract 32 from the base virq to get the base SPI.\n"
                "\t\t */\n"
                "\t\tret = virq = ida_alloc_range(&hh_rm_free_virq_ida,\n"
                "\t\t\t\t\thh_rm_base_virq - 32,\n"
                "\t\t\t\t\tGIC_V3_SPI_MAX - 33, GFP_KERNEL);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n"
                "\n"
                "\t\t/* Add 32 offset to make interrupt as hwirq */\n"
                "\t\tvirq += 32;\n"
                "\n"
                "\t\t/* Bind the vIRQ */\n"
                "\t\tret = hh_rm_vm_irq_accept(res_entry->virq_handle, virq);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto err;\n"
                "\n"
                "\t\tret = hh_rm_virq_to_irq(virq, IRQ_TYPE_EDGE_RISING);\n"
                "\t\tif (ret <= 0) {\n"
                "\t\t\tret = ret ? ret : -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t\treturn ret;\n"
                "\t} else if ((virq - 32) < 0) {",
            ),
            (
                "\tres_entries = hh_rm_vm_get_hyp_res(vmid, &n_res);\n"
                "\tif (IS_ERR_OR_NULL(res_entries))\n"
                "\t\treturn PTR_ERR(res_entries);",
                "\tres_entries = hh_rm_vm_get_hyp_res(vmid, &n_res);\n"
                "\tif (IS_ERR_OR_NULL(res_entries))\n"
                "\t\treturn res_entries ? PTR_ERR(res_entries) : -EINVAL;",
            ),
            (
                "\tnode = of_find_compatible_node(hyp_root, NULL, \"qcom,haven-vm-id-1.0\");\n"
                "\tif (IS_ERR_OR_NULL(node)) {",
                "\tof_node_get(hyp_root);\n"
                "\tnode = of_find_compatible_node(hyp_root, NULL, \"qcom,haven-vm-id-1.0\");\n"
                "\tif (IS_ERR_OR_NULL(node)) {",
            ),
            (
                "\tret = of_property_read_u32(node, \"qcom,vmid\", &vmid);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"Could not read vmid: %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tret = of_property_read_u32(node, \"qcom,vmid\", &vmid);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"Could not read vmid: %d\\n\", ret);\n"
                "\t\tof_node_put(node);\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
            (
                "\t\t/* Query RM for available resources */\n"
                "\t\tschedule_work(&hh_rm_get_svm_res_work);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "\t\t/* Query RM for available resources */\n"
                "\t\tschedule_work(&hh_rm_get_svm_res_work);\n"
                "\t}\n"
                "\n"
                "\tof_node_put(node);\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "\thh_rm_irq_domain = irq_find_host(hh_rm_intc);\n"
                "\tif (!hh_rm_irq_domain) {\n"
                "\t\tdev_err(dev, \"Failed to get IRQ domain associated with RM\\n\");\n"
                "\t\treturn -ENXIO;\n"
                "\t}\n"
                "\n"
                "\thh_rm_msgq_desc = hh_msgq_register(HH_MSGQ_LABEL_RM);\n"
                "\tif (IS_ERR_OR_NULL(hh_rm_msgq_desc))\n"
                "\t\treturn PTR_ERR(hh_rm_msgq_desc);\n"
                "\n"
                "\t/* As we don't have a callback for message reception yet,\n"
                "\t * spawn a kthread and always listen to incoming messages.\n"
                "\t */\n"
                "\thh_rm_drv_recv_task = kthread_run(hh_rm_recv_task_fn,\n"
                "\t\t\t\t\t\tNULL, \"hh_rm_recv_task\");\n"
                "\tif (IS_ERR_OR_NULL(hh_rm_drv_recv_task)) {\n"
                "\t\tret = PTR_ERR(hh_rm_drv_recv_task);\n"
                "\t\tgoto err_recv_task;\n"
                "\t}\n"
                "\n"
                "\t/* Probe the vmid */\n"
                "\tret = hh_vm_probe(dev, node->parent);\n"
                "\tif (ret < 0 && ret != -ENODEV)\n"
                "\t\tgoto err_recv_task;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_recv_task:\n"
                "\thh_msgq_unregister(hh_rm_msgq_desc);\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int hh_rm_drv_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tkthread_stop(hh_rm_drv_recv_task);\n"
                "\thh_msgq_unregister(hh_rm_msgq_desc);\n"
                "\tidr_destroy(&hh_rm_call_idr);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "\thh_rm_irq_domain = irq_find_host(hh_rm_intc);\n"
                "\tif (!hh_rm_irq_domain) {\n"
                "\t\tdev_err(dev, \"Failed to get IRQ domain associated with RM\\n\");\n"
                "\t\tof_node_put(hh_rm_intc);\n"
                "\t\thh_rm_intc = NULL;\n"
                "\t\treturn -ENXIO;\n"
                "\t}\n"
                "\n"
                "\thh_rm_msgq_desc = hh_msgq_register(HH_MSGQ_LABEL_RM);\n"
                "\tif (IS_ERR_OR_NULL(hh_rm_msgq_desc)) {\n"
                "\t\tret = hh_rm_msgq_desc ? PTR_ERR(hh_rm_msgq_desc) : -ENODEV;\n"
                "\t\tof_node_put(hh_rm_intc);\n"
                "\t\thh_rm_intc = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\t/* As we don't have a callback for message reception yet,\n"
                "\t * spawn a kthread and always listen to incoming messages.\n"
                "\t */\n"
                "\thh_rm_drv_recv_task = kthread_run(hh_rm_recv_task_fn,\n"
                "\t\t\t\t\t\tNULL, \"hh_rm_recv_task\");\n"
                "\tif (IS_ERR_OR_NULL(hh_rm_drv_recv_task)) {\n"
                "\t\tret = hh_rm_drv_recv_task ? PTR_ERR(hh_rm_drv_recv_task) : -ENOMEM;\n"
                "\t\thh_rm_drv_recv_task = NULL;\n"
                "\t\tgoto err_recv_task;\n"
                "\t}\n"
                "\n"
                "\t/* Probe the vmid */\n"
                "\tret = hh_vm_probe(dev, node->parent);\n"
                "\tif (ret < 0 && ret != -ENODEV)\n"
                "\t\tgoto err_stop_task;\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_stop_task:\n"
                "\tkthread_stop(hh_rm_drv_recv_task);\n"
                "\thh_rm_drv_recv_task = NULL;\n"
                "err_recv_task:\n"
                "\thh_msgq_unregister(hh_rm_msgq_desc);\n"
                "\tof_node_put(hh_rm_intc);\n"
                "\thh_rm_intc = NULL;\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int hh_rm_drv_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tcancel_work_sync(&hh_rm_get_svm_res_work);\n"
                "\tif (hh_rm_drv_recv_task) {\n"
                "\t\tkthread_stop(hh_rm_drv_recv_task);\n"
                "\t\thh_rm_drv_recv_task = NULL;\n"
                "\t}\n"
                "\thh_msgq_unregister(hh_rm_msgq_desc);\n"
                "\tidr_destroy(&hh_rm_call_idr);\n"
                "\tof_node_put(hh_rm_intc);\n"
                "\thh_rm_intc = NULL;\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/virt/haven/hh_rm_iface.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/virt/haven/hh_rm_iface.c",
        "/* COS17_R11_W2_HH_RM_IFACE_FIX */",
        "hh_rm_iface.c vm_name bounds, mem_accept ACL/SGL overflow & bounds, IS_ERR/reply_err/leak fixes, format specifiers",
        [
            (
                "#include <linux/haven/hh_common.h>\n",
                "#include <linux/haven/hh_common.h>\n"
                "#include <linux/haven/hh_errno.h>\n",
            ),
            (
                "int hh_update_vm_prop_table(enum hh_vm_names vm_name,\n"
                "\t\t\tstruct hh_vm_property *vm_prop)\n"
                "{\n"
                "\tif (vm_prop->vmid <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\thh_vm_table[vm_name].vmid = vm_prop->vmid;\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "int hh_update_vm_prop_table(enum hh_vm_names vm_name, /* COS17_R11_W2_HH_RM_IFACE_FIX */\n"
                "\t\t\tstruct hh_vm_property *vm_prop)\n"
                "{\n"
                "\tif ((unsigned int)vm_name >= HH_VM_MAX || !vm_prop || vm_prop->vmid <= 0)\n"
                "\t\treturn -EINVAL;\n"
                "\thh_vm_table[vm_name].vmid = vm_prop->vmid;\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "int hh_rm_get_vmid(enum hh_vm_names vm_name, hh_vmid_t *vmid)\n"
                "{\n"
                "\thh_vmid_t _vmid = hh_vm_table[vm_name].vmid;",
                "int hh_rm_get_vmid(enum hh_vm_names vm_name, hh_vmid_t *vmid)\n"
                "{\n"
                "\thh_vmid_t _vmid;\n"
                "\n"
                "\tif ((unsigned int)vm_name >= HH_VM_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t_vmid = hh_vm_table[vm_name].vmid;",
            ),
            (
                "\tif (reply_err_code || IS_ERR_OR_NULL(resp_payload)) {\n"
                "\t\terr = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s: GET_HYP_RESOURCES failed with err: %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\treturn ERR_PTR(err);\n"
                "\t}\n"
                "\n"
                "\t/* The response payload should contain all the resource entries */\n"
                "\tif (resp_payload_size < sizeof(*n_entries) ||\n"
                "\t\t(sizeof(*resp_entries) &&\n"
                "\t\t(resp_payload->n_resource_entries > U32_MAX / sizeof(*resp_entries))) ||\n"
                "\t\t(sizeof(*n_entries) > (U32_MAX -\n"
                "\t\t(resp_payload->n_resource_entries * sizeof(*resp_entries)))) ||\n"
                "\t\tresp_payload_size != sizeof(*n_entries) +\n"
                "\t\t(resp_payload->n_resource_entries * sizeof(*resp_entries))) {\n"
                "\t\tpr_err(\"%s: Invalid size received for GET_HYP_RESOURCES: %u\\n\",",
                "\tif (IS_ERR(resp_payload)) {\n"
                "\t\terr = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s: GET_HYP_RESOURCES failed with err: %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\treturn ERR_PTR(err);\n"
                "\t}\n"
                "\tif (reply_err_code || !resp_payload) {\n"
                "\t\terr = reply_err_code ? hh_remap_error(reply_err_code) : -EINVAL;\n"
                "\t\tkfree(resp_payload);\n"
                "\t\tpr_err(\"%s: GET_HYP_RESOURCES failed with err: %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\treturn ERR_PTR(err);\n"
                "\t}\n"
                "\n"
                "\t/* The response payload should contain all the resource entries */\n"
                "\tif (resp_payload_size < sizeof(*n_entries) ||\n"
                "\t\t(sizeof(*resp_entries) &&\n"
                "\t\t(resp_payload->n_resource_entries > U32_MAX / sizeof(*resp_entries))) ||\n"
                "\t\t(sizeof(*n_entries) > (U32_MAX -\n"
                "\t\t(resp_payload->n_resource_entries * sizeof(*resp_entries)))) ||\n"
                "\t\tresp_payload_size != sizeof(*n_entries) +\n"
                "\t\t(resp_payload->n_resource_entries * sizeof(*resp_entries))) {\n"
                "\t\tpr_err(\"%s: Invalid size received for GET_HYP_RESOURCES: %zu\\n\",",
            ),
            (
                "\tif (num_vmids > U16_MAX)\n"
                "\t\treturn -EINVAL;",
                "\tif (num_vmids > U16_MAX ||\n"
                "\t    ((flags & HH_VM_IRQ_NOTIFY_FLAGS_LENT) && num_vmids && !vmids))\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send IRQ_NOTIFY to RM: %d\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: IRQ_NOTIFY returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\treturn reply_err_code;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for IRQ_NOTIFY: %u\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tret = -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn ret;",
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send IRQ_NOTIFY to RM: %ld\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: IRQ_NOTIFY returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\tkfree(resp);\n"
                "\t\treturn hh_remap_error(reply_err_code);\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for IRQ_NOTIFY: %zu\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tret = -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tkfree(resp);\n"
                "\treturn ret;",
            ),
            (
                "\tif (reply_err_code || IS_ERR_OR_NULL(resp_payload)) {\n"
                "\t\tret = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s: VM_IRQ_LEND failed with err: %d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size != sizeof(*resp_payload)) {\n"
                "\t\tpr_err(\"%s: Invalid size received for VM_IRQ_LEND: %u\\n\",",
                "\tif (IS_ERR(resp_payload)) {\n"
                "\t\tret = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s: VM_IRQ_LEND failed with err: %d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tif (reply_err_code || !resp_payload) {\n"
                "\t\tret = reply_err_code ? hh_remap_error(reply_err_code) : -EINVAL;\n"
                "\t\tkfree(resp_payload);\n"
                "\t\tpr_err(\"%s: VM_IRQ_LEND failed with err: %d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size != sizeof(*resp_payload)) {\n"
                "\t\tpr_err(\"%s: Invalid size received for VM_IRQ_LEND: %zu\\n\",",
            ),
            (
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send IRQ_RELEASE to RM: %d\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: IRQ_RELEASE returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\treturn reply_err_code;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for IRQ_RELEASE: %u\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tret = -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "EXPORT_SYMBOL(hh_rm_vm_irq_release);",
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send IRQ_RELEASE to RM: %ld\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: IRQ_RELEASE returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\tkfree(resp);\n"
                "\t\treturn hh_remap_error(reply_err_code);\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for IRQ_RELEASE: %zu\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tret = -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tkfree(resp);\n"
                "\treturn ret;\n"
                "}\n"
                "EXPORT_SYMBOL(hh_rm_vm_irq_release);",
            ),
            (
                "\tif (reply_err_code || IS_ERR_OR_NULL(resp_payload)) {\n"
                "\t\tret = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s: VM_IRQ_ACCEPT failed with err: %d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tif (virq == -1 && resp_payload_size != sizeof(*resp_payload)) {\n"
                "\t\tpr_err(\"%s: Invalid size received for VM_IRQ_ACCEPT: %u\\n\",",
                "\tif (IS_ERR(resp_payload)) {\n"
                "\t\tret = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s: VM_IRQ_ACCEPT failed with err: %d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tif (reply_err_code) {\n"
                "\t\tret = hh_remap_error(reply_err_code);\n"
                "\t\tkfree(resp_payload);\n"
                "\t\tpr_err(\"%s: VM_IRQ_ACCEPT failed with err: %d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tif (virq == -1 && (!resp_payload || resp_payload_size != sizeof(*resp_payload))) {\n"
                "\t\tpr_err(\"%s: Invalid size received for VM_IRQ_ACCEPT: %zu\\n\",",
            ),
            (
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send IRQ_RELEASE to RM: %d\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: IRQ_RELEASE returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\treturn reply_err_code;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for IRQ_RELEASE: %u\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tret = -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "EXPORT_SYMBOL(hh_rm_vm_irq_reclaim);",
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send IRQ_RECLAIM to RM: %ld\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: IRQ_RECLAIM returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\tkfree(resp);\n"
                "\t\treturn hh_remap_error(reply_err_code);\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for IRQ_RECLAIM: %zu\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tret = -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tkfree(resp);\n"
                "\treturn ret;\n"
                "}\n"
                "EXPORT_SYMBOL(hh_rm_vm_irq_reclaim);",
            ),
            (
                "\tif (hh_vm_table[vm_name].vmid || vm_name == HH_SELF_VM) {\n"
                "\t\tpr_err(\"%s: VM_ALLOCATE already called for this VM\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treq_payload.vmid = 0;\n"
                "\n"
                "\tresp_payload = hh_rm_call(HH_RM_RPC_MSG_ID_CALL_VM_ALLOCATE,\n"
                "\t\t\t\t&req_payload, sizeof(req_payload),\n"
                "\t\t\t\t&resp_payload_size, &reply_err_code);\n"
                "\tif (reply_err_code || IS_ERR_OR_NULL(resp_payload)) {\n"
                "\t\terr = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s: VM_ALLOCATE failed with err: %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\treturn err;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size != sizeof(*resp_payload)) {\n"
                "\t\tpr_err(\"%s: Invalid size received for VM_ALLOCATE: %u\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tkfree(resp_payload);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tvm_prop.vmid = resp_payload->vmid;\n"
                "\terr = hh_update_vm_prop_table(vm_name, &vm_prop);\n"
                "\n"
                "\tif (err) {\n"
                "\t\tpr_err(\"%s: Invalid vmid sent for updating table: %u\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\treturn resp_payload->vmid;",
                "\tif ((unsigned int)vm_name >= HH_VM_MAX ||\n"
                "\t    hh_vm_table[vm_name].vmid || vm_name == HH_SELF_VM) {\n"
                "\t\tpr_err(\"%s: VM_ALLOCATE already called or invalid VM\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treq_payload.vmid = 0;\n"
                "\n"
                "\tresp_payload = hh_rm_call(HH_RM_RPC_MSG_ID_CALL_VM_ALLOCATE,\n"
                "\t\t\t\t&req_payload, sizeof(req_payload),\n"
                "\t\t\t\t&resp_payload_size, &reply_err_code);\n"
                "\tif (IS_ERR(resp_payload)) {\n"
                "\t\terr = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s: VM_ALLOCATE failed with err: %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\treturn err;\n"
                "\t}\n"
                "\tif (reply_err_code || !resp_payload) {\n"
                "\t\terr = reply_err_code ? hh_remap_error(reply_err_code) : -EINVAL;\n"
                "\t\tkfree(resp_payload);\n"
                "\t\tpr_err(\"%s: VM_ALLOCATE failed with err: %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\treturn err;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size != sizeof(*resp_payload)) {\n"
                "\t\tpr_err(\"%s: Invalid size received for VM_ALLOCATE: %zu\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tkfree(resp_payload);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tvm_prop.vmid = resp_payload->vmid;\n"
                "\tkfree(resp_payload);\n"
                "\terr = hh_update_vm_prop_table(vm_name, &vm_prop);\n"
                "\n"
                "\tif (err) {\n"
                "\t\tpr_err(\"%s: Invalid vmid sent for updating table: %zu\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\treturn vm_prop.vmid;",
            ),
            (
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: VM_START failed with err: %d\\n\",\n"
                "\t\t\t__func__, reply_err_code);\n"
                "\t\treturn reply_err_code;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for VM_START: %u\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;",
                "\tif (IS_ERR(resp_payload)) {\n"
                "\t\tpr_err(\"%s: Unable to send VM_START to RM: %ld\\n\",\n"
                "\t\t\t__func__, PTR_ERR(resp_payload));\n"
                "\t\treturn PTR_ERR(resp_payload);\n"
                "\t}\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: VM_START failed with err: %d\\n\",\n"
                "\t\t\t__func__, reply_err_code);\n"
                "\t\tkfree(resp_payload);\n"
                "\t\treturn hh_remap_error(reply_err_code);\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for VM_START: %zu\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tkfree(resp_payload);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tkfree(resp_payload);\n"
                "\treturn 0;",
            ),
            (
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send CONSOLE_OPEN to RM: %d\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: CONSOLE_OPEN returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\treturn reply_err_code;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for CONSOLE_OPEN: %u\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;",
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send CONSOLE_OPEN to RM: %ld\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: CONSOLE_OPEN returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\tkfree(resp);\n"
                "\t\treturn hh_remap_error(reply_err_code);\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for CONSOLE_OPEN: %zu\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tkfree(resp);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tkfree(resp);\n"
                "\treturn 0;",
            ),
            (
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send CONSOLE_CLOSE to RM: %d\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: CONSOLE_CLOSE returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\treturn reply_err_code;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for CONSOLE_CLOSE: %u\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;",
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send CONSOLE_CLOSE to RM: %ld\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: CONSOLE_CLOSE returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\tkfree(resp);\n"
                "\t\treturn hh_remap_error(reply_err_code);\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for CONSOLE_CLOSE: %zu\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tkfree(resp);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tkfree(resp);\n"
                "\treturn 0;",
            ),
            (
                "\tsize_t req_payload_size = sizeof(*req_payload) + size;\n"
                "\n"
                "\tif (size < 1 || size > (U32_MAX - sizeof(*req_payload)))\n"
                "\t\treturn -EINVAL;",
                "\tsize_t req_payload_size;\n"
                "\n"
                "\tif (!buf || size < 1 || size > U16_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treq_payload_size = sizeof(*req_payload) + size;",
            ),
            (
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send CONSOLE_WRITE to RM: %d\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: CONSOLE_WRITE returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\treturn reply_err_code;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for CONSOLE_WRITE: %u\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;",
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send CONSOLE_WRITE to RM: %ld\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: CONSOLE_WRITE returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\tkfree(resp);\n"
                "\t\treturn hh_remap_error(reply_err_code);\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for CONSOLE_WRITE: %zu\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tkfree(resp);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tkfree(resp);\n"
                "\treturn 0;",
            ),
            (
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send CONSOLE_FLUSH to RM: %d\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: CONSOLE_FLUSH returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\treturn reply_err_code;\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for CONSOLE_FLUSH: %u\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;",
                "\tif (IS_ERR(resp)) {\n"
                "\t\tpr_err(\"%s: Unable to send CONSOLE_FLUSH to RM: %ld\\n\", __func__,\n"
                "\t\t\tPTR_ERR(resp));\n"
                "\t\treturn PTR_ERR(resp);\n"
                "\t}\n"
                "\n"
                "\tif (reply_err_code) {\n"
                "\t\tpr_err(\"%s: CONSOLE_FLUSH returned error: %d\\n\", __func__,\n"
                "\t\t\treply_err_code);\n"
                "\t\tkfree(resp);\n"
                "\t\treturn hh_remap_error(reply_err_code);\n"
                "\t}\n"
                "\n"
                "\tif (resp_payload_size) {\n"
                "\t\tpr_err(\"%s: Invalid size received for CONSOLE_FLUSH: %zu\\n\",\n"
                "\t\t\t__func__, resp_payload_size);\n"
                "\t\tkfree(resp);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tkfree(resp);\n"
                "\treturn 0;",
            ),
            (
                "\treq_acl_size = offsetof(struct hh_acl_desc, acl_entries[n_acl_entries]);\n"
                "\treq_sgl_size = offsetof(struct hh_sgl_desc, sgl_entries[n_sgl_entries]);\n"
                "\treq_mem_attr_size = offsetof(struct hh_mem_attr_desc,\n"
                "\t\t\t\t     attr_entries[n_mem_attr_entries]);",
                "\tif (n_acl_entries > U16_MAX || n_sgl_entries > U16_MAX ||\n"
                "\t    n_mem_attr_entries > U16_MAX)\n"
                "\t\treturn ERR_PTR(-E2BIG);\n"
                "\n"
                "\treq_acl_size = offsetof(struct hh_acl_desc, acl_entries[n_acl_entries]);\n"
                "\treq_sgl_size = offsetof(struct hh_sgl_desc, sgl_entries[n_sgl_entries]);\n"
                "\treq_mem_attr_size = offsetof(struct hh_mem_attr_desc,\n"
                "\t\t\t\t     attr_entries[n_mem_attr_entries]);",
            ),
            (
                "\tif (hh_ret || IS_ERR(resp_payload)) {\n"
                "\t\tret = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s failed with err: %d\\n\",  __func__, ret);\n"
                "\t\tgoto err_rm_call;\n"
                "\t}\n"
                "\n"
                "\tif (resp_size != sizeof(*resp_payload)) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tpr_err(\"%s invalid size received %u\\n\", __func__, resp_size);",
                "\tif (IS_ERR(resp_payload)) {\n"
                "\t\tret = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s failed with err: %d\\n\", __func__, ret);\n"
                "\t\tgoto err_rm_call;\n"
                "\t}\n"
                "\tif (hh_ret || !resp_payload) {\n"
                "\t\tret = hh_ret ? hh_remap_error(hh_ret) : -EINVAL;\n"
                "\t\tkfree(resp_payload);\n"
                "\t\tpr_err(\"%s failed with err: %d\\n\", __func__, ret);\n"
                "\t\tgoto err_rm_call;\n"
                "\t}\n"
                "\n"
                "\tif (resp_size != sizeof(*resp_payload)) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tpr_err(\"%s invalid size received %zu\\n\", __func__, resp_size);",
            ),
            (
                "\tint ret, hh_ret;\n"
                "\n"
                "\tif ((fn_id == HH_RM_RPC_MSG_ID_CALL_MEM_RELEASE) &&",
                "\tint ret, hh_ret = 0;\n"
                "\n"
                "\tif ((fn_id == HH_RM_RPC_MSG_ID_CALL_MEM_RELEASE) &&",
            ),
            (
                "\tresp = hh_rm_call(fn_id, &req_payload, sizeof(req_payload), &resp_size,\n"
                "\t\t\t  &hh_ret);\n"
                "\tif (hh_ret) {\n"
                "\t\tret = PTR_ERR(resp);\n"
                "\t\tpr_err(\"%s failed with err: %d\\n\", __func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn 0;",
                "\tresp = hh_rm_call(fn_id, &req_payload, sizeof(req_payload), &resp_size,\n"
                "\t\t\t  &hh_ret);\n"
                "\tif (IS_ERR(resp)) {\n"
                "\t\tret = PTR_ERR(resp);\n"
                "\t\tpr_err(\"%s failed with err: %d\\n\", __func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tif (hh_ret) {\n"
                "\t\tret = hh_remap_error(hh_ret);\n"
                "\t\tkfree(resp);\n"
                "\t\tpr_err(\"%s failed with err: %d\\n\", __func__, ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tkfree(resp);\n"
                "\treturn 0;",
            ),
            (
                "\tif (flags & HH_RM_MEM_ACCEPT_VALIDATE_ACL_ATTRS) {\n"
                "\t\tif (acl_desc)\n"
                "\t\t\treq_acl_entries = acl_desc->n_acl_entries;\n"
                "\t\tif (mem_attr_desc)\n"
                "\t\t\treq_mem_attr_entries =\n"
                "\t\t\t\tmem_attr_desc->n_mem_attr_entries;\n"
                "\t}\n"
                "\n"
                "\tif (sgl_desc)\n"
                "\t\treq_sgl_entries = sgl_desc->n_sgl_entries;\n"
                "\n"
                "\treq_buf = hh_rm_alloc_mem_request_buf(fn_id, req_acl_entries,\n"
                "\t\t\t\t\t      req_sgl_entries,\n"
                "\t\t\t\t\t      req_mem_attr_entries,\n"
                "\t\t\t\t\t      &req_payload_size);\n"
                "\tif (IS_ERR(req_buf))\n"
                "\t\treturn req_buf;\n"
                "\n"
                "\treq_payload_hdr = req_buf;\n"
                "\treq_payload_hdr->memparcel_handle = handle;\n"
                "\treq_payload_hdr->mem_type = mem_type;\n"
                "\treq_payload_hdr->trans_type = trans_type;\n"
                "\treq_payload_hdr->flags = flags;\n"
                "\tif (flags & HH_RM_MEM_ACCEPT_VALIDATE_LABEL)\n"
                "\t\treq_payload_hdr->validate_label = label;\n"
                "\thh_rm_populate_mem_request(req_buf, fn_id, acl_desc, sgl_desc, map_vmid,\n"
                "\t\t\t\t   mem_attr_desc);\n"
                "\n"
                "\tresp_payload = hh_rm_call(fn_id, req_buf, req_payload_size,\n"
                "\t\t\t\t  &resp_payload_size, &hh_ret);\n"
                "\tif (hh_ret || IS_ERR(resp_payload)) {\n"
                "\t\tret_sgl = ERR_CAST(resp_payload);\n"
                "\t\tpr_err(\"%s failed with error: %d\\n\", __func__,\n"
                "\t\t       PTR_ERR(resp_payload));\n"
                "\t\tgoto err_rm_call;\n"
                "\t}\n"
                "\n"
                "\n"
                "\tif (sgl_desc) {\n"
                "\t\tret_sgl = sgl_desc;\n"
                "\t} else {\n"
                "\t\tret_sgl = kmemdup(resp_payload, offsetof(struct hh_sgl_desc,\n"
                "\t\t\t\tsgl_entries[resp_payload->n_sgl_entries]),\n"
                "\t\t\t\t  GFP_KERNEL);\n"
                "\t\tif (!ret_sgl)\n"
                "\t\t\tret_sgl = ERR_PTR(-ENOMEM);\n"
                "\n"
                "\t\tkfree(resp_payload);\n"
                "\t}",
                "\tif (flags & HH_RM_MEM_ACCEPT_VALIDATE_ACL_ATTRS) {\n"
                "\t\tif (acl_desc)\n"
                "\t\t\treq_acl_entries = acl_desc->n_acl_entries;\n"
                "\t\tif (mem_attr_desc)\n"
                "\t\t\treq_mem_attr_entries =\n"
                "\t\t\t\tmem_attr_desc->n_mem_attr_entries;\n"
                "\t} else {\n"
                "\t\tacl_desc = NULL;\n"
                "\t\tmem_attr_desc = NULL;\n"
                "\t}\n"
                "\n"
                "\tif (sgl_desc)\n"
                "\t\treq_sgl_entries = sgl_desc->n_sgl_entries;\n"
                "\n"
                "\treq_buf = hh_rm_alloc_mem_request_buf(fn_id, req_acl_entries,\n"
                "\t\t\t\t\t      req_sgl_entries,\n"
                "\t\t\t\t\t      req_mem_attr_entries,\n"
                "\t\t\t\t\t      &req_payload_size);\n"
                "\tif (IS_ERR(req_buf))\n"
                "\t\treturn req_buf;\n"
                "\n"
                "\treq_payload_hdr = req_buf;\n"
                "\treq_payload_hdr->memparcel_handle = handle;\n"
                "\treq_payload_hdr->mem_type = mem_type;\n"
                "\treq_payload_hdr->trans_type = trans_type;\n"
                "\treq_payload_hdr->flags = flags;\n"
                "\tif (flags & HH_RM_MEM_ACCEPT_VALIDATE_LABEL)\n"
                "\t\treq_payload_hdr->validate_label = label;\n"
                "\thh_rm_populate_mem_request(req_buf, fn_id, acl_desc, sgl_desc, map_vmid,\n"
                "\t\t\t\t   mem_attr_desc);\n"
                "\n"
                "\tresp_payload = hh_rm_call(fn_id, req_buf, req_payload_size,\n"
                "\t\t\t\t  &resp_payload_size, &hh_ret);\n"
                "\tif (IS_ERR(resp_payload)) {\n"
                "\t\tret_sgl = ERR_CAST(resp_payload);\n"
                "\t\tpr_err(\"%s failed with error: %ld\\n\", __func__,\n"
                "\t\t       PTR_ERR(resp_payload));\n"
                "\t\tgoto err_rm_call;\n"
                "\t}\n"
                "\tif (hh_ret) {\n"
                "\t\tret_sgl = ERR_PTR(hh_remap_error(hh_ret));\n"
                "\t\tkfree(resp_payload);\n"
                "\t\tpr_err(\"%s failed with error: %ld\\n\", __func__,\n"
                "\t\t       PTR_ERR(ret_sgl));\n"
                "\t\tgoto err_rm_call;\n"
                "\t}\n"
                "\n"
                "\tif (sgl_desc) {\n"
                "\t\tkfree(resp_payload);\n"
                "\t\tret_sgl = sgl_desc;\n"
                "\t} else {\n"
                "\t\tsize_t sgl_hdr = offsetof(struct hh_sgl_desc, sgl_entries[0]);\n"
                "\t\tsize_t copy_len;\n"
                "\n"
                "\t\tif (!resp_payload || resp_payload_size < sgl_hdr ||\n"
                "\t\t    resp_payload->n_sgl_entries >\n"
                "\t\t    (resp_payload_size - sgl_hdr) / sizeof(ret_sgl->sgl_entries[0])) {\n"
                "\t\t\tkfree(resp_payload);\n"
                "\t\t\tret_sgl = ERR_PTR(-EPROTO);\n"
                "\t\t\tgoto err_rm_call;\n"
                "\t\t}\n"
                "\t\tcopy_len = offsetof(struct hh_sgl_desc,\n"
                "\t\t\t\t    sgl_entries[resp_payload->n_sgl_entries]);\n"
                "\t\tret_sgl = kmemdup(resp_payload, copy_len, GFP_KERNEL);\n"
                "\t\tif (!ret_sgl)\n"
                "\t\t\tret_sgl = ERR_PTR(-ENOMEM);\n"
                "\n"
                "\t\tkfree(resp_payload);\n"
                "\t}",
            ),
            (
                "\tif (hh_ret || IS_ERR(resp_payload)) {\n"
                "\t\tret = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s failed with error: %d\\n\", __func__,\n"
                "\t\t       PTR_ERR(resp_payload));\n"
                "\t\tgoto err_rm_call;\n"
                "\t}",
                "\tif (IS_ERR(resp_payload)) {\n"
                "\t\tret = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s failed with error: %d\\n\", __func__, ret);\n"
                "\t\tgoto err_rm_call;\n"
                "\t}\n"
                "\tif (hh_ret || !resp_payload) {\n"
                "\t\tret = hh_ret ? hh_remap_error(hh_ret) : -EINVAL;\n"
                "\t\tkfree(resp_payload);\n"
                "\t\tpr_err(\"%s failed with error: %d\\n\", __func__, ret);\n"
                "\t\tgoto err_rm_call;\n"
                "\t}",
            ),
            (
                "\tint ret = 0, hh_ret;\n"
                "\n"
                "\tif ((flags & ~HH_RM_MEM_NOTIFY_VALID_FLAGS) ||",
                "\tint ret = 0, hh_ret = 0;\n"
                "\n"
                "\tif ((flags & ~HH_RM_MEM_NOTIFY_VALID_FLAGS) ||",
            ),
            (
                "\tresp_payload = hh_rm_call(HH_RM_RPC_MSG_ID_CALL_MEM_NOTIFY, req_buf,\n"
                "\t\t\t\t  req_payload_size, &resp_size, &hh_ret);\n"
                "\tif (hh_ret) {\n"
                "\t\tret = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s failed with err: %d\\n\", __func__, ret);\n"
                "\t}\n"
                "\n"
                "\tkfree(req_buf);\n"
                "\treturn ret;",
                "\tresp_payload = hh_rm_call(HH_RM_RPC_MSG_ID_CALL_MEM_NOTIFY, req_buf,\n"
                "\t\t\t\t  req_payload_size, &resp_size, &hh_ret);\n"
                "\tif (IS_ERR(resp_payload)) {\n"
                "\t\tret = PTR_ERR(resp_payload);\n"
                "\t\tpr_err(\"%s failed with err: %d\\n\", __func__, ret);\n"
                "\t} else {\n"
                "\t\tif (hh_ret) {\n"
                "\t\t\tret = hh_remap_error(hh_ret);\n"
                "\t\t\tpr_err(\"%s failed with err: %d\\n\", __func__, ret);\n"
                "\t\t}\n"
                "\t\tkfree(resp_payload);\n"
                "\t}\n"
                "\n"
                "\tkfree(req_buf);\n"
                "\treturn ret;",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/virt/haven/hh_virt_wdt.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/virt/haven/hh_virt_wdt.c",
        "/* COS17_R11_W2_HH_VIRT_WDT_FIX */",
        "hh_virt_wdt.c bark/bite u16 truncation and NULL guards plus %lu log specifiers",
        [
            (
                "\tbark_time = (u16) time;\n"
                "\tres = hh_wdt_call(VIRT_WDT_SET_TIME, 0, bark_time, VIRT_WDT_NO_CHANGE);",
                "\tif (!wdog_dd || time >= VIRT_WDT_NO_CHANGE) /* COS17_R11_W2_HH_VIRT_WDT_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbark_time = (u16) time;\n"
                "\tres = hh_wdt_call(VIRT_WDT_SET_TIME, 0, bark_time, VIRT_WDT_NO_CHANGE);",
            ),
            (
                "\tbite_time = (u16) time;\n"
                "\tres = hh_wdt_call(VIRT_WDT_SET_TIME, 0, VIRT_WDT_NO_CHANGE, bite_time);",
                "\tif (!wdog_dd || time >= VIRT_WDT_NO_CHANGE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbite_time = (u16) time;\n"
                "\tres = hh_wdt_call(VIRT_WDT_SET_TIME, 0, VIRT_WDT_NO_CHANGE, bite_time);",
            ),
            (
                "\t\t\t\"vWdog-CTL: %d, vWdog-time since last pet: %d, vWdog-expired status: %d\\n\",",
                "\t\t\t\"vWdog-CTL: %lu, vWdog-time since last pet: %lu, vWdog-expired status: %lu\\n\",",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/bus/mhi/core/mhi_boot.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bus/mhi/core/mhi_boot.c",
        "/* COS17_R11_W2_MHI_BOOT_FIX */",
        "mhi_boot.c SFR base-ptr/OOB/NUL/kfree fix, init status regs, BHIE NULL/div0 guards, and error cleanup",
        [
            (
                "\tu8 *sfr_buf, *file_offset = info->file_offset;\n"
                "\tu32 file_size = info->file_size;\n"
                "\tu32 rem_seg_len = info->rem_seg_len;\n"
                "\tu32 seg_idx = info->seg_idx;\n"
                "\n"
                "\tsfr_buf = kzalloc(file_size + 1, GFP_KERNEL);\n"
                "\tif (!sfr_buf)\n"
                "\t\treturn;\n"
                "\n"
                "\twhile (file_size) {\n"
                "\t\t/* file offset starting from seg base */\n"
                "\t\tif (!rem_seg_len) {\n"
                "\t\t\tfile_offset = mhi_buf[seg_idx].buf;\n"
                "\t\t\tif (file_size > mhi_buf[seg_idx].len)\n"
                "\t\t\t\trem_seg_len = mhi_buf[seg_idx].len;\n"
                "\t\t\telse\n"
                "\t\t\t\trem_seg_len = file_size;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (file_size <= rem_seg_len) {\n"
                "\t\t\tmemcpy(sfr_buf, file_offset, file_size);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tmemcpy(sfr_buf, file_offset, rem_seg_len);\n"
                "\t\tsfr_buf += rem_seg_len;\n"
                "\t\tfile_size -= rem_seg_len;\n"
                "\t\trem_seg_len = 0;\n"
                "\t\tseg_idx++;\n"
                "\t\tif (seg_idx == mhi_cntrl->rddm_image->entries) {\n"
                "\t\t\tMHI_CNTRL_ERR(\"invalid size for SFR file\\n\");\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t}\n"
                "\tsfr_buf[info->file_size] = '\\0';\n"
                "\n"
                "\t/* force sfr string to log in kernel msg */\n"
                "\tMHI_ERR(\"%s\\n\", sfr_buf);\n"
                "err:\n"
                "\tkfree(sfr_buf);",
                "\tu8 *sfr_base, *sfr_buf, *file_offset = info->file_offset; /* COS17_R11_W2_MHI_BOOT_FIX */\n"
                "\tu32 file_size = info->file_size;\n"
                "\tu32 rem_seg_len = info->rem_seg_len;\n"
                "\tu32 seg_idx = info->seg_idx;\n"
                "\n"
                "\tif (!file_size || file_size == U32_MAX ||\n"
                "\t    seg_idx >= mhi_cntrl->rddm_image->entries)\n"
                "\t\treturn;\n"
                "\n"
                "\tsfr_base = kzalloc((size_t)file_size + 1, GFP_KERNEL);\n"
                "\tif (!sfr_base)\n"
                "\t\treturn;\n"
                "\tsfr_buf = sfr_base;\n"
                "\n"
                "\twhile (file_size) {\n"
                "\t\t/* file offset starting from seg base */\n"
                "\t\tif (!rem_seg_len) {\n"
                "\t\t\tif (seg_idx >= mhi_cntrl->rddm_image->entries ||\n"
                "\t\t\t    !mhi_buf[seg_idx].buf || !mhi_buf[seg_idx].len) {\n"
                "\t\t\t\tMHI_CNTRL_ERR(\"invalid segment for SFR file\\n\");\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\t}\n"
                "\t\t\tfile_offset = mhi_buf[seg_idx].buf;\n"
                "\t\t\tif (file_size > mhi_buf[seg_idx].len)\n"
                "\t\t\t\trem_seg_len = mhi_buf[seg_idx].len;\n"
                "\t\t\telse\n"
                "\t\t\t\trem_seg_len = file_size;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (file_size <= rem_seg_len) {\n"
                "\t\t\tmemcpy(sfr_buf, file_offset, file_size);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tmemcpy(sfr_buf, file_offset, rem_seg_len);\n"
                "\t\tsfr_buf += rem_seg_len;\n"
                "\t\tfile_size -= rem_seg_len;\n"
                "\t\trem_seg_len = 0;\n"
                "\t\tseg_idx++;\n"
                "\t\tif (seg_idx >= mhi_cntrl->rddm_image->entries) {\n"
                "\t\t\tMHI_CNTRL_ERR(\"invalid size for SFR file\\n\");\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t}\n"
                "\tsfr_base[info->file_size] = '\\0';\n"
                "\n"
                "\t/* force sfr string to log in kernel msg */\n"
                "\tMHI_ERR(\"%s\\n\", sfr_base);\n"
                "err:\n"
                "\tkfree(sfr_base);",
            ),
            (
                "\t\tif (info->seg_idx == mhi_cntrl->rddm_image->entries) {\n"
                "\t\t\tMHI_CNTRL_ERR(\"invalid size for file %s\\n\",\n"
                "\t\t\t\t\ttable_info->file_name);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
                "\t\tif (info->seg_idx >= mhi_cntrl->rddm_image->entries) {\n"
                "\t\t\tMHI_CNTRL_ERR(\"invalid size for file %.*s\\n\",\n"
                "\t\t\t\t\t(int)sizeof(table_info->file_name),\n"
                "\t\t\t\t\ttable_info->file_name);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
            ),
            (
                "void mhi_dump_sfr(struct mhi_controller *mhi_cntrl)\n"
                "{\n"
                "\tstruct mhi_buf *mhi_buf = mhi_cntrl->rddm_image->mhi_buf;\n"
                "\tstruct rddm_header *rddm_header =\n"
                "\t\t(struct rddm_header *)mhi_buf->buf;\n"
                "\tstruct rddm_table_info *table_info;\n"
                "\tstruct file_info info;\n"
                "\tu32 table_size, n;\n"
                "\n"
                "\tmemset(&info, 0, sizeof(info));\n"
                "\n"
                "\tif (rddm_header->header_size > sizeof(*rddm_header) ||\n"
                "\t\t\trddm_header->header_size < 8) {",
                "void mhi_dump_sfr(struct mhi_controller *mhi_cntrl)\n"
                "{\n"
                "\tstruct mhi_buf *mhi_buf;\n"
                "\tstruct rddm_header *rddm_header;\n"
                "\tstruct rddm_table_info *table_info;\n"
                "\tstruct file_info info;\n"
                "\tu32 table_size, n;\n"
                "\n"
                "\tif (!mhi_cntrl->rddm_image || !mhi_cntrl->rddm_image->entries ||\n"
                "\t    !mhi_cntrl->rddm_image->mhi_buf ||\n"
                "\t    !mhi_cntrl->rddm_image->mhi_buf->buf ||\n"
                "\t    mhi_cntrl->rddm_image->mhi_buf[0].len < 8)\n"
                "\t\treturn;\n"
                "\n"
                "\tmhi_buf = mhi_cntrl->rddm_image->mhi_buf;\n"
                "\trddm_header = (struct rddm_header *)mhi_buf->buf;\n"
                "\tmemset(&info, 0, sizeof(info));\n"
                "\n"
                "\tif (rddm_header->header_size > sizeof(*rddm_header) ||\n"
                "\t    rddm_header->header_size > mhi_buf[0].len ||\n"
                "\t    rddm_header->header_size < 8) {",
            ),
            (
                "\t\tif (!strcmp(table_info->file_name, \"Q6-SFR.bin\")) {",
                "\t\tif (!strncmp(table_info->file_name, \"Q6-SFR.bin\",\n"
                "\t\t\t     sizeof(table_info->file_name))) {",
            ),
            (
                "int mhi_download_rddm_img(struct mhi_controller *mhi_cntrl, bool in_panic)\n"
                "{\n"
                "\tvoid __iomem *base = mhi_cntrl->bhie;\n"
                "\tu32 rx_status;",
                "int mhi_download_rddm_img(struct mhi_controller *mhi_cntrl, bool in_panic)\n"
                "{\n"
                "\tvoid __iomem *base = mhi_cntrl->bhie;\n"
                "\tu32 rx_status = 0;",
            ),
            (
                "static int mhi_fw_load_bhie(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t    const struct mhi_buf *mhi_buf)\n"
                "{\n"
                "\tvoid __iomem *base = mhi_cntrl->bhie;\n"
                "\trwlock_t *pm_lock = &mhi_cntrl->pm_lock;\n"
                "\tu32 tx_status;",
                "static int mhi_fw_load_bhie(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t    const struct mhi_buf *mhi_buf)\n"
                "{\n"
                "\tvoid __iomem *base = mhi_cntrl->bhie;\n"
                "\trwlock_t *pm_lock = &mhi_cntrl->pm_lock;\n"
                "\tu32 tx_status = 0;",
            ),
            (
                "static int mhi_fw_load_bhi(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t   dma_addr_t dma_addr,\n"
                "\t\t\t   size_t size)\n"
                "{\n"
                "\tu32 tx_status, val;",
                "static int mhi_fw_load_bhi(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t   dma_addr_t dma_addr,\n"
                "\t\t\t   size_t size)\n"
                "{\n"
                "\tu32 tx_status = 0, val;",
            ),
            (
                "void mhi_free_bhie_table(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t struct image_info **image_info)\n"
                "{\n"
                "\tint i;\n"
                "\tstruct mhi_buf *mhi_buf = (*image_info)->mhi_buf;\n"
                "\n"
                "\tif (mhi_cntrl->img_pre_alloc)\n"
                "\t\treturn;",
                "void mhi_free_bhie_table(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t struct image_info **image_info)\n"
                "{\n"
                "\tint i;\n"
                "\tstruct mhi_buf *mhi_buf;\n"
                "\n"
                "\tif (mhi_cntrl->img_pre_alloc || !image_info || !*image_info)\n"
                "\t\treturn;\n"
                "\n"
                "\tmhi_buf = (*image_info)->mhi_buf;",
            ),
            (
                "\tsize_t seg_size = mhi_cntrl->seg_len;\n"
                "\t/* requier additional entry for vec table */\n"
                "\tint segments = DIV_ROUND_UP(alloc_size, seg_size) + 1;\n"
                "\tint i;\n"
                "\tstruct image_info *img_info;\n"
                "\tstruct mhi_buf *mhi_buf;\n"
                "\n"
                "\tif (mhi_cntrl->img_pre_alloc)\n"
                "\t\treturn 0;",
                "\tsize_t seg_size = mhi_cntrl->seg_len;\n"
                "\tint segments;\n"
                "\tint i;\n"
                "\tstruct image_info *img_info;\n"
                "\tstruct mhi_buf *mhi_buf;\n"
                "\n"
                "\tif (mhi_cntrl->img_pre_alloc)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!alloc_size || !seg_size)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* requier additional entry for vec table */\n"
                "\tsegments = DIV_ROUND_UP(alloc_size, seg_size) + 1;",
            ),
            (
                "\t\tMHI_ASSERT(i >= img_info->entries, \"malformed vector table\");",
                "\t\tif (i >= img_info->entries - 1) {\n"
                "\t\t\tMHI_CNTRL_ERR(\"malformed vector table\\n\");\n"
                "\t\t\treturn;\n"
                "\t\t}",
            ),
            (
                "\tif (ret)\n"
                "\t\tgoto fw_load_error;\n"
                "\n"
                "\treturn;",
                "\tif (ret)\n"
                "\t\tgoto fw_load_error_ready;\n"
                "\n"
                "\treturn;",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/bus/mhi/core/mhi_dtr.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bus/mhi/core/mhi_dtr.c",
        "/* COS17_R11_W2_MHI_DTR_FIX */",
        "mhi_dtr.c DMA UAF on timeout, dtr_dev/ul_chan NULL guard, and dl_xfer_cb NULL buf guard",
        [
            (
                "\tstruct dtr_ctrl_msg *dtr_msg = NULL;\n"
                "\tstruct mhi_chan *dtr_chan = mhi_cntrl->dtr_dev->ul_chan;\n"
                "\tspinlock_t *res_lock = &mhi_dev->dev.devres_lock;\n"
                "\tu32 cur_tiocm;\n"
                "\tint ret = 0;",
                "\tstruct dtr_ctrl_msg *dtr_msg = NULL; /* COS17_R11_W2_MHI_DTR_FIX */\n"
                "\tstruct mhi_chan *dtr_chan;\n"
                "\tspinlock_t *res_lock = &mhi_dev->dev.devres_lock;\n"
                "\tbool free_msg = true;\n"
                "\tu32 cur_tiocm;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!mhi_cntrl->dtr_dev || !mhi_cntrl->dtr_dev->ul_chan)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tdtr_chan = mhi_cntrl->dtr_dev->ul_chan;",
            ),
            (
                "\tif (!ret) {\n"
                "\t\tMHI_ERR(\"Failed to receive transfer callback\\n\");\n"
                "\t\tret = -EIO;\n"
                "\t\tgoto tiocm_exit;\n"
                "\t}\n"
                "\n"
                "\tret = 0;\n"
                "\tspin_lock_irq(res_lock);\n"
                "\tmhi_dev->tiocm &= ~(TIOCM_DTR | TIOCM_RTS);\n"
                "\tmhi_dev->tiocm |= tiocm;\n"
                "\tspin_unlock_irq(res_lock);\n"
                "\n"
                "tiocm_exit:\n"
                "\tkfree(dtr_msg);",
                "\tif (!ret) {\n"
                "\t\tMHI_ERR(\"Failed to receive transfer callback\\n\");\n"
                "\t\tfree_msg = false;\n"
                "\t\tret = -EIO;\n"
                "\t\tgoto tiocm_exit;\n"
                "\t}\n"
                "\n"
                "\tret = 0;\n"
                "\tspin_lock_irq(res_lock);\n"
                "\tmhi_dev->tiocm &= ~(TIOCM_DTR | TIOCM_RTS);\n"
                "\tmhi_dev->tiocm |= tiocm;\n"
                "\tspin_unlock_irq(res_lock);\n"
                "\n"
                "tiocm_exit:\n"
                "\tif (free_msg)\n"
                "\t\tkfree(dtr_msg);",
            ),
            (
                "\tif (mhi_result->bytes_xferd != sizeof(*dtr_msg)) {",
                "\tif (!dtr_msg || mhi_result->bytes_xferd != sizeof(*dtr_msg)) {",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/bus/mhi/core/mhi_init.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bus/mhi/core/mhi_init.c",
        "/* COS17_R11_W2_MHI_INIT_FIX */",
        "mhi_init.c controller list lock, ring/DT bounds, UAF teardown order, debugfs ERR_PTR, and error leaks",
        [
            (
                "struct mhi_controller *find_mhi_controller_by_name(const char *name)\n"
                "{\n"
                "\tstruct mhi_controller *mhi_cntrl, *tmp_cntrl;\n"
                "\n"
                "\tlist_for_each_entry_safe(mhi_cntrl, tmp_cntrl, &mhi_bus.controller_list,\n"
                "\t\t\t\t node) {\n"
                "\t\tif (mhi_cntrl->name && (!strcmp(name, mhi_cntrl->name)))\n"
                "\t\t\treturn mhi_cntrl;\n"
                "\t}\n"
                "\n"
                "\treturn NULL;\n"
                "}",
                "struct mhi_controller *find_mhi_controller_by_name(const char *name) /* COS17_R11_W2_MHI_INIT_FIX */\n"
                "{\n"
                "\tstruct mhi_controller *mhi_cntrl, *tmp_cntrl;\n"
                "\n"
                "\tif (!name)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tmutex_lock(&mhi_bus.lock);\n"
                "\tlist_for_each_entry_safe(mhi_cntrl, tmp_cntrl, &mhi_bus.controller_list,\n"
                "\t\t\t\t node) {\n"
                "\t\tif (mhi_cntrl->name && (!strcmp(name, mhi_cntrl->name))) {\n"
                "\t\t\tmutex_unlock(&mhi_bus.lock);\n"
                "\t\t\treturn mhi_cntrl;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&mhi_bus.lock);\n"
                "\n"
                "\treturn NULL;\n"
                "}",
            ),
            (
                "\tMHI_LOG(\"Time response: seq:%llx local: %llu remote: %llu (ticks)\\n\",",
                "\tMHI_LOG(\"Time response: seq:%x local: %llu remote: %llu (ticks)\\n\",",
            ),
            (
                "\tMHI_LOG(\"Time response: seq:%llx local: %llu remote: %llu (us)\\n\",",
                "\tMHI_LOG(\"Time response: seq:%x local: %llu remote: %llu (us)\\n\",",
            ),
            (
                "\t\tMHI_ERR(\"Failed to request time, seq:%llx, ret:%d\\n\", seq, ret);\n"
                "\t\treturn scnprintf(buf, PAGE_SIZE,\n"
                "\t\t\t\t \"Request failed or feature unsupported\\n\");\n"
                "\t}\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE,\n"
                "\t\t\t \"Requested time asynchronously with seq:%llx\\n\", seq);\n"
                "}\n"
                "static DEVICE_ATTR_RO(time_async);",
                "\t\tMHI_ERR(\"Failed to request time, seq:%x, ret:%d\\n\", seq, ret);\n"
                "\t\treturn scnprintf(buf, PAGE_SIZE,\n"
                "\t\t\t\t \"Request failed or feature unsupported\\n\");\n"
                "\t}\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE,\n"
                "\t\t\t \"Requested time asynchronously with seq:%x\\n\", seq);\n"
                "}\n"
                "static DEVICE_ATTR_RO(time_async);",
            ),
            (
                "\t\tMHI_ERR(\"Failed to request time, seq:%llx, ret:%d\\n\", seq, ret);\n"
                "\t\treturn scnprintf(buf, PAGE_SIZE,\n"
                "\t\t\t\t \"Request failed or feature unsupported\\n\");\n"
                "\t}\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE,\n"
                "\t\t\t \"Requested time asynchronously with seq:%llx\\n\", seq);\n"
                "}\n"
                "static DEVICE_ATTR_RO(time_us_async);",
                "\t\tMHI_ERR(\"Failed to request time, seq:%x, ret:%d\\n\", seq, ret);\n"
                "\t\treturn scnprintf(buf, PAGE_SIZE,\n"
                "\t\t\t\t \"Request failed or feature unsupported\\n\");\n"
                "\t}\n"
                "\n"
                "\treturn scnprintf(buf, PAGE_SIZE,\n"
                "\t\t\t \"Requested time asynchronously with seq:%x\\n\", seq);\n"
                "}\n"
                "static DEVICE_ATTR_RO(time_us_async);",
            ),
            (
                "static int mhi_alloc_aligned_ring(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t\t  struct mhi_ring *ring,\n"
                "\t\t\t\t  u64 len)\n"
                "{\n"
                "\tring->alloc_size = len + (len - 1);",
                "static int mhi_alloc_aligned_ring(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t\t  struct mhi_ring *ring,\n"
                "\t\t\t\t  u64 len)\n"
                "{\n"
                "\tif (!len)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tring->alloc_size = len + (len - 1);",
            ),
            (
                "static int mhi_alloc_aligned_ring_uncached(\n"
                "\tstruct mhi_controller *mhi_cntrl, struct mhi_ring *ring, u64 len)\n"
                "{\n"
                "\tring->alloc_size = len + (len - 1);",
                "static int mhi_alloc_aligned_ring_uncached(\n"
                "\tstruct mhi_controller *mhi_cntrl, struct mhi_ring *ring, u64 len)\n"
                "{\n"
                "\tif (!len)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tring->alloc_size = len + (len - 1);",
            ),
            (
                "\tif (!mhi_cntrl->parent)\n"
                "\t\treturn;",
                "\tif (IS_ERR_OR_NULL(mhi_cntrl->parent))\n"
                "\t\treturn;",
            ),
            (
                "\tMHI_CNTRL_LOG(\"CHDBOFF:0x%x\\n\", val);",
                "\tMHI_CNTRL_LOG(\"CHDBOFF:0x%x\\n\", val);\n"
                "\tif (mhi_cntrl->len && val >= mhi_cntrl->len)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tMHI_CNTRL_LOG(\"ERDBOFF:0x%x\\n\", val);",
                "\tMHI_CNTRL_LOG(\"ERDBOFF:0x%x\\n\", val);\n"
                "\tif (mhi_cntrl->len && val >= mhi_cntrl->len)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tif (!buf_ring->base) {\n"
                "\t\tmhi_free_coherent(mhi_cntrl, tre_ring->alloc_size,\n"
                "\t\t\t\t  tre_ring->pre_aligned, tre_ring->dma_handle);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}",
                "\tif (!buf_ring->base) {\n"
                "\t\tmhi_free_coherent(mhi_cntrl, tre_ring->alloc_size,\n"
                "\t\t\t\t  tre_ring->pre_aligned, tre_ring->dma_handle);\n"
                "\t\ttre_ring->base = NULL;\n"
                "\t\ttre_ring->pre_aligned = NULL;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}",
            ),
            (
                "\ter_index = mhi_chan->er_index;\n"
                "\tchan = mhi_chan->chan;\n"
                "\n"
                "\tfor (; elements > 0; elements--, cfg_tbl++) {\n"
                "\t\t/* update event context array */\n"
                "\t\tif (!strcmp(cfg_tbl->name, \"ECA\")) {",
                "\tif (!mhi_chan || !mhi_cntrl->mhi_ctxt ||\n"
                "\t    mhi_chan->er_index >= mhi_cntrl->total_ev_rings ||\n"
                "\t    mhi_chan->chan >= mhi_cntrl->max_chan ||\n"
                "\t    (elements > 0 && !cfg_tbl))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ter_index = mhi_chan->er_index;\n"
                "\tchan = mhi_chan->chan;\n"
                "\n"
                "\tfor (; elements > 0; elements--, cfg_tbl++) {\n"
                "\t\tif (!cfg_tbl->name || !cfg_tbl->buf)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\t/* update event context array */\n"
                "\t\tif (!strcmp(cfg_tbl->name, \"ECA\")) {",
            ),
            (
                "\t\tret = of_property_read_u32(child, \"mhi,num-elements\",\n"
                "\t\t\t\t\t   (u32 *)&mhi_event->ring.elements);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto error_ev_cfg;",
                "\t\tret = of_property_read_u32(child, \"mhi,num-elements\",\n"
                "\t\t\t\t\t   (u32 *)&mhi_event->ring.elements);\n"
                "\t\tif (ret || !mhi_event->ring.elements)\n"
                "\t\t\tgoto error_ev_cfg;",
            ),
            (
                "\t\tif (!ret) {\n"
                "\t\t\tif (mhi_event->chan >= mhi_cntrl->max_chan)\n"
                "\t\t\t\tgoto error_ev_cfg;",
                "\t\tif (!ret) {\n"
                "\t\t\tif ((u32)mhi_event->chan >= mhi_cntrl->max_chan)\n"
                "\t\t\t\tgoto error_ev_cfg;",
            ),
            (
                "\tret = of_property_read_u32(of_node, \"mhi,max-channels\",\n"
                "\t\t\t\t   &mhi_cntrl->max_chan);\n"
                "\tif (ret)\n"
                "\t\treturn ret;",
                "\tret = of_property_read_u32(of_node, \"mhi,max-channels\",\n"
                "\t\t\t\t   &mhi_cntrl->max_chan);\n"
                "\tif (ret || !mhi_cntrl->max_chan ||\n"
                "\t    mhi_cntrl->max_chan > SIZE_MAX / sizeof(*mhi_cntrl->mhi_chan))\n"
                "\t\treturn ret ? ret : -EINVAL;",
            ),
            (
                "\t/* parse MHI event configuration */\n"
                "\tret = of_parse_ev_cfg(mhi_cntrl, of_node);\n"
                "\tif (ret)\n"
                "\t\tgoto error_ev_cfg;",
                "\t/* parse MHI event configuration */\n"
                "\tret = of_parse_ev_cfg(mhi_cntrl, of_node);\n"
                "\tif (ret)\n"
                "\t\tgoto error_ev_cfg;\n"
                "\n"
                "\t{\n"
                "\t\tu32 ch;\n"
                "\n"
                "\t\tfor (ch = 0; ch < mhi_cntrl->max_chan; ch++) {\n"
                "\t\t\tif (mhi_cntrl->mhi_chan[ch].er_index >= mhi_cntrl->total_ev_rings) {\n"
                "\t\t\t\tkfree(mhi_cntrl->mhi_event);\n"
                "\t\t\t\tmhi_cntrl->mhi_event = NULL;\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto error_ev_cfg;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tmhi_cntrl->wq = alloc_ordered_workqueue(\"mhi_w\",\n"
                "\t\t\t\t\t\tWQ_MEM_RECLAIM | WQ_HIGHPRI);\n"
                "\tif (!mhi_cntrl->wq)\n"
                "\t\tgoto error_alloc_cmd;",
                "\tmhi_cntrl->wq = alloc_ordered_workqueue(\"mhi_w\",\n"
                "\t\t\t\t\t\tWQ_MEM_RECLAIM | WQ_HIGHPRI);\n"
                "\tif (!mhi_cntrl->wq) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tkfree(mhi_cntrl->mhi_cmd);\n"
                "\t\tgoto error_alloc_cmd;\n"
                "\t}",
            ),
            (
                "\tif (mhi_cntrl->sfr_len) {\n"
                "\t\tsfr_info = kzalloc(sizeof(*sfr_info), GFP_KERNEL);\n"
                "\t\tif (!sfr_info) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto error_add_dev;\n"
                "\t\t}\n"
                "\n"
                "\t\tsfr_info->str = kzalloc(mhi_cntrl->sfr_len, GFP_KERNEL);\n"
                "\t\tif (!sfr_info->str) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto error_alloc_sfr;\n"
                "\t\t}\n"
                "\n"
                "\t\tsfr_info->len = mhi_cntrl->sfr_len;\n"
                "\t\tmhi_cntrl->mhi_sfr = sfr_info;\n"
                "\t}\n"
                "\n"
                "\tmhi_cntrl->parent = debugfs_lookup(mhi_bus_type.name, NULL);\n"
                "\tmhi_cntrl->klog_lvl = MHI_MSG_LVL_ERROR;\n"
                "\n"
                "\t/* adding it to this list only for debug purpose */\n"
                "\tmutex_lock(&mhi_bus.lock);\n"
                "\tlist_add_tail(&mhi_cntrl->node, &mhi_bus.controller_list);\n"
                "\tmutex_unlock(&mhi_bus.lock);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "error_alloc_sfr:\n"
                "\tkfree(sfr_info);\n"
                "\n"
                "error_add_dev:\n"
                "\tmhi_dealloc_device(mhi_cntrl, mhi_dev);\n"
                "\n"
                "error_alloc_dev:\n"
                "\tkfree(mhi_cntrl->mhi_cmd);\n"
                "\tdestroy_workqueue(mhi_cntrl->wq);\n"
                "\n"
                "error_alloc_cmd:\n"
                "\tvfree(mhi_cntrl->mhi_chan);\n"
                "\tkfree(mhi_cntrl->mhi_event);\n"
                "\n"
                "\treturn ret;\n"
                "};\n"
                "EXPORT_SYMBOL(of_register_mhi_controller);\n"
                "\n"
                "void mhi_unregister_mhi_controller(struct mhi_controller *mhi_cntrl)\n"
                "{\n"
                "\tstruct mhi_device *mhi_dev = mhi_cntrl->mhi_dev;\n"
                "\tstruct mhi_sfr_info *sfr_info = mhi_cntrl->mhi_sfr;\n"
                "\n"
                "\tdestroy_workqueue(mhi_cntrl->wq);\n"
                "\n"
                "\tkfree(mhi_cntrl->mhi_cmd);\n"
                "\tkfree(mhi_cntrl->mhi_event);\n"
                "\tvfree(mhi_cntrl->mhi_chan);\n"
                "\tkfree(mhi_cntrl->mhi_tsync);\n"
                "\n"
                "\tif (sfr_info) {\n"
                "\t\tkfree(sfr_info->str);\n"
                "\t\tkfree(sfr_info);\n"
                "\t}\n"
                "\n"
                "\tdevice_del(&mhi_dev->dev);\n"
                "\tput_device(&mhi_dev->dev);\n"
                "\n"
                "\tmutex_lock(&mhi_bus.lock);\n"
                "\tlist_del(&mhi_cntrl->node);\n"
                "\tmutex_unlock(&mhi_bus.lock);\n"
                "}",
                "\tif (mhi_cntrl->sfr_len) {\n"
                "\t\tsfr_info = kzalloc(sizeof(*sfr_info), GFP_KERNEL);\n"
                "\t\tif (!sfr_info) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto error_del_dev;\n"
                "\t\t}\n"
                "\n"
                "\t\tsfr_info->str = kzalloc(mhi_cntrl->sfr_len, GFP_KERNEL);\n"
                "\t\tif (!sfr_info->str) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto error_alloc_sfr;\n"
                "\t\t}\n"
                "\n"
                "\t\tsfr_info->len = mhi_cntrl->sfr_len;\n"
                "\t\tmhi_cntrl->mhi_sfr = sfr_info;\n"
                "\t}\n"
                "\n"
                "\tmhi_cntrl->parent = debugfs_lookup(mhi_bus_type.name, NULL);\n"
                "\tmhi_cntrl->klog_lvl = MHI_MSG_LVL_ERROR;\n"
                "\n"
                "\t/* adding it to this list only for debug purpose */\n"
                "\tmutex_lock(&mhi_bus.lock);\n"
                "\tlist_add_tail(&mhi_cntrl->node, &mhi_bus.controller_list);\n"
                "\tmutex_unlock(&mhi_bus.lock);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "error_alloc_sfr:\n"
                "\tkfree(sfr_info);\n"
                "error_del_dev:\n"
                "\tdevice_del(&mhi_dev->dev);\n"
                "\tput_device(&mhi_dev->dev);\n"
                "\tgoto error_alloc_dev;\n"
                "\n"
                "error_add_dev:\n"
                "\tmhi_dealloc_device(mhi_cntrl, mhi_dev);\n"
                "\n"
                "error_alloc_dev:\n"
                "\tdestroy_workqueue(mhi_cntrl->wq);\n"
                "\tkfree(mhi_cntrl->mhi_cmd);\n"
                "\n"
                "error_alloc_cmd:\n"
                "\tvfree(mhi_cntrl->mhi_chan);\n"
                "\tkfree(mhi_cntrl->mhi_event);\n"
                "\n"
                "\treturn ret;\n"
                "};\n"
                "EXPORT_SYMBOL(of_register_mhi_controller);\n"
                "\n"
                "void mhi_unregister_mhi_controller(struct mhi_controller *mhi_cntrl)\n"
                "{\n"
                "\tstruct mhi_device *mhi_dev = mhi_cntrl->mhi_dev;\n"
                "\tstruct mhi_sfr_info *sfr_info = mhi_cntrl->mhi_sfr;\n"
                "\n"
                "\tmutex_lock(&mhi_bus.lock);\n"
                "\tlist_del(&mhi_cntrl->node);\n"
                "\tmutex_unlock(&mhi_bus.lock);\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(mhi_cntrl->parent)) {\n"
                "\t\tdput(mhi_cntrl->parent);\n"
                "\t\tmhi_cntrl->parent = NULL;\n"
                "\t}\n"
                "\n"
                "\tdevice_del(&mhi_dev->dev);\n"
                "\tput_device(&mhi_dev->dev);\n"
                "\n"
                "\tdestroy_workqueue(mhi_cntrl->wq);\n"
                "\n"
                "\tkfree(mhi_cntrl->mhi_cmd);\n"
                "\tkfree(mhi_cntrl->mhi_event);\n"
                "\tvfree(mhi_cntrl->mhi_chan);\n"
                "\tkfree(mhi_cntrl->mhi_tsync);\n"
                "\n"
                "\tif (sfr_info) {\n"
                "\t\tkfree(sfr_info->str);\n"
                "\t\tkfree(sfr_info);\n"
                "\t}\n"
                "}",
            ),
            (
                "bhie_error:\n"
                "\tif (mhi_cntrl->rddm_image)\n"
                "\t\tmhi_free_bhie_table(mhi_cntrl, &mhi_cntrl->rddm_image);",
                "bhie_error:\n"
                "\tif (mhi_cntrl->rddm_image)\n"
                "\t\tmhi_free_bhie_table(mhi_cntrl, &mhi_cntrl->rddm_image);\n"
                "\tmhi_deinit_dev_ctxt(mhi_cntrl);",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/bus/mhi/core/mhi_main.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bus/mhi/core/mhi_main.c",
        "/* COS17_R11_W2_MHI_MAIN_FIX */",
        "mhi_main.c cap loop bound, ring ptr validation, NULL cb/ctxt guards, refcount leak, and %x specs",
        [
            (
                "\tu32 cur_cap, next_offset;\n"
                "\tint ret;\n"
                "\n"
                "\t/* get the 1st supported capability offset */\n"
                "\tret = mhi_read_reg_field(mhi_cntrl, mhi_cntrl->regs, MISC_OFFSET,\n"
                "\t\t\t\t MISC_CAP_MASK, MISC_CAP_SHIFT, offset);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tdo {",
                "\tu32 cur_cap, next_offset; /* COS17_R11_W2_MHI_MAIN_FIX */\n"
                "\tint ret, max_caps = MHI_REG_SIZE / 4;\n"
                "\n"
                "\t/* get the 1st supported capability offset */\n"
                "\tret = mhi_read_reg_field(mhi_cntrl, mhi_cntrl->regs, MISC_OFFSET,\n"
                "\t\t\t\t MISC_CAP_MASK, MISC_CAP_SHIFT, offset);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\tif (*offset >= MHI_REG_SIZE)\n"
                "\t\treturn -ENXIO;\n"
                "\tdo {\n"
                "\t\tif (!max_caps--)\n"
                "\t\t\treturn -ENXIO;",
            ),
            (
                "\t\t/* Get the TRB this event points to */\n"
                "\t\tev_tre = mhi_to_virtual(tre_ring, ptr);",
                "\t\tif (!is_valid_ring_ptr(tre_ring, ptr))\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\t/* Get the TRB this event points to */\n"
                "\t\tev_tre = mhi_to_virtual(tre_ring, ptr);",
            ),
            (
                "\t\t\t/* notify client */\n"
                "\t\t\tmhi_chan->xfer_cb(mhi_chan->mhi_dev, &result);",
                "\t\t\t/* notify client */\n"
                "\t\t\tif (mhi_chan->xfer_cb && mhi_chan->mhi_dev)\n"
                "\t\t\t\tmhi_chan->xfer_cb(mhi_chan->mhi_dev, &result);",
            ),
            (
                "\t/* received out of bound cookie */\n"
                "\tif (cookie >= buf_ring->len) {\n"
                "\t\tMHI_ERR(\"cookie 0x%08x bufring_len %zu\", cookie, buf_ring->len);\n"
                "\t\tMHI_ERR(\"Processing Event:0x%llx 0x%08x 0x%08x\\n\",\n"
                "\t\t\tevent->ptr, event->dword[0], event->dword[1]);\n"
                "\t\tpanic(\"invalid cookie\");\n"
                "\t}",
                "\t/* received out of bound cookie */\n"
                "\tif (cookie >= buf_ring->len || !buf_ring->el_size ||\n"
                "\t    (cookie % buf_ring->el_size)) {\n"
                "\t\tMHI_ERR(\"cookie 0x%08x bufring_len %zu\", cookie, buf_ring->len);\n"
                "\t\tMHI_ERR(\"Processing Event:0x%llx 0x%08x 0x%08x\\n\",\n"
                "\t\t\tevent->ptr, event->dword[0], event->dword[1]);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\t/* notify the client */\n"
                "\tmhi_chan->xfer_cb(mhi_chan->mhi_dev, &result);",
                "\t/* notify the client */\n"
                "\tif (mhi_chan->xfer_cb && mhi_chan->mhi_dev)\n"
                "\t\tmhi_chan->xfer_cb(mhi_chan->mhi_dev, &result);",
            ),
            (
                "\tcmd_pkt = mhi_to_virtual(mhi_ring, ptr);",
                "\tif (!is_valid_ring_ptr(mhi_ring, ptr)) {\n"
                "\t\tMHI_ERR(\"invalid cmd completion ptr %llx\\n\", (u64)ptr);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcmd_pkt = mhi_to_virtual(mhi_ring, ptr);",
            ),
            (
                "\tcase MHI_CMD_TYPE_SFR_CFG:\n"
                "\t\tsfr_info = mhi_cntrl->mhi_sfr;\n"
                "\t\tsfr_info->ccs = MHI_TRE_GET_EV_CODE(tre);\n"
                "\t\tcomplete(&sfr_info->completion);\n"
                "\t\tbreak;",
                "\tcase MHI_CMD_TYPE_SFR_CFG:\n"
                "\t\tsfr_info = mhi_cntrl->mhi_sfr;\n"
                "\t\tif (!sfr_info)\n"
                "\t\t\tgoto del_ring_el;\n"
                "\t\tsfr_info->ccs = MHI_TRE_GET_EV_CODE(tre);\n"
                "\t\tcomplete(&sfr_info->completion);\n"
                "\t\tbreak;",
            ),
            (
                "int mhi_process_ctrl_ev_ring(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t     struct mhi_event *mhi_event,\n"
                "\t\t\t     u32 event_quota)\n"
                "{\n"
                "\tstruct mhi_tre *dev_rp, *local_rp;\n"
                "\tstruct mhi_ring *ev_ring = &mhi_event->ring;\n"
                "\tstruct mhi_event_ctxt *er_ctxt =\n"
                "\t\t&mhi_cntrl->mhi_ctxt->er_ctxt[mhi_event->er_index];\n"
                "\tint count = 0;\n"
                "\n"
                "\t/*\n"
                "\t * this is a quick check to avoid unnecessary event processing\n"
                "\t * in case we already in error state, but it's still possible\n"
                "\t * to transition to error state while processing events\n"
                "\t */\n"
                "\tif (unlikely(MHI_EVENT_ACCESS_INVALID(mhi_cntrl->pm_state))) {\n"
                "\t\tMHI_ERR(\"No EV access, PM_STATE:%s\\n\",\n"
                "\t\t\tto_mhi_pm_state_str(mhi_cntrl->pm_state));\n"
                "\t\treturn -EIO;\n"
                "\t}\n"
                "\n"
                "\tdev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);",
                "int mhi_process_ctrl_ev_ring(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t     struct mhi_event *mhi_event,\n"
                "\t\t\t     u32 event_quota)\n"
                "{\n"
                "\tstruct mhi_tre *dev_rp, *local_rp;\n"
                "\tstruct mhi_ring *ev_ring = &mhi_event->ring;\n"
                "\tstruct mhi_event_ctxt *er_ctxt;\n"
                "\tint count = 0;\n"
                "\n"
                "\t/*\n"
                "\t * this is a quick check to avoid unnecessary event processing\n"
                "\t * in case we already in error state, but it's still possible\n"
                "\t * to transition to error state while processing events\n"
                "\t */\n"
                "\tif (unlikely(!mhi_cntrl->mhi_ctxt ||\n"
                "\t\t     MHI_EVENT_ACCESS_INVALID(mhi_cntrl->pm_state))) {\n"
                "\t\tMHI_ERR(\"No EV access, PM_STATE:%s\\n\",\n"
                "\t\t\tto_mhi_pm_state_str(mhi_cntrl->pm_state));\n"
                "\t\treturn -EIO;\n"
                "\t}\n"
                "\n"
                "\ter_ctxt = &mhi_cntrl->mhi_ctxt->er_ctxt[mhi_event->er_index];\n"
                "\tif (!is_valid_ring_ptr(ev_ring, er_ctxt->rp))\n"
                "\t\treturn -EIO;\n"
                "\tdev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);",
            ),
            (
                "\t\tmhi_recycle_ev_ring_element(mhi_cntrl, ev_ring);\n"
                "\t\tlocal_rp = ev_ring->rp;\n"
                "\t\tdev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);\n"
                "\t\tcount++;\n"
                "\t}\n"
                "\n"
                "\tread_lock_bh(&mhi_cntrl->pm_lock);\n"
                "\tif (likely(MHI_DB_ACCESS_VALID(mhi_cntrl)))\n"
                "\t\tmhi_ring_er_db(mhi_event);",
                "\t\tmhi_recycle_ev_ring_element(mhi_cntrl, ev_ring);\n"
                "\t\tlocal_rp = ev_ring->rp;\n"
                "\t\tif (!is_valid_ring_ptr(ev_ring, er_ctxt->rp))\n"
                "\t\t\tbreak;\n"
                "\t\tdev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);\n"
                "\t\tcount++;\n"
                "\t}\n"
                "\n"
                "\tread_lock_bh(&mhi_cntrl->pm_lock);\n"
                "\tif (likely(MHI_DB_ACCESS_VALID(mhi_cntrl)))\n"
                "\t\tmhi_ring_er_db(mhi_event);",
            ),
            (
                "int mhi_process_data_event_ring(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t\tstruct mhi_event *mhi_event,\n"
                "\t\t\t\tu32 event_quota)\n"
                "{\n"
                "\tstruct mhi_tre *dev_rp, *local_rp;\n"
                "\tstruct mhi_ring *ev_ring = &mhi_event->ring;\n"
                "\tstruct mhi_event_ctxt *er_ctxt =\n"
                "\t\t&mhi_cntrl->mhi_ctxt->er_ctxt[mhi_event->er_index];\n"
                "\tint count = 0;\n"
                "\tu32 chan;\n"
                "\tstruct mhi_chan *mhi_chan;\n"
                "\n"
                "\tif (unlikely(MHI_EVENT_ACCESS_INVALID(mhi_cntrl->pm_state))) {\n"
                "\t\tMHI_LOG(\"No EV access, PM_STATE:%s\\n\",\n"
                "\t\t\tto_mhi_pm_state_str(mhi_cntrl->pm_state));\n"
                "\t\treturn -EIO;\n"
                "\t}\n"
                "\n"
                "\tdev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);",
                "int mhi_process_data_event_ring(struct mhi_controller *mhi_cntrl,\n"
                "\t\t\t\tstruct mhi_event *mhi_event,\n"
                "\t\t\t\tu32 event_quota)\n"
                "{\n"
                "\tstruct mhi_tre *dev_rp, *local_rp;\n"
                "\tstruct mhi_ring *ev_ring = &mhi_event->ring;\n"
                "\tstruct mhi_event_ctxt *er_ctxt;\n"
                "\tint count = 0;\n"
                "\tu32 chan;\n"
                "\tstruct mhi_chan *mhi_chan;\n"
                "\n"
                "\tif (unlikely(!mhi_cntrl->mhi_ctxt ||\n"
                "\t\t     MHI_EVENT_ACCESS_INVALID(mhi_cntrl->pm_state))) {\n"
                "\t\tMHI_LOG(\"No EV access, PM_STATE:%s\\n\",\n"
                "\t\t\tto_mhi_pm_state_str(mhi_cntrl->pm_state));\n"
                "\t\treturn -EIO;\n"
                "\t}\n"
                "\n"
                "\ter_ctxt = &mhi_cntrl->mhi_ctxt->er_ctxt[mhi_event->er_index];\n"
                "\tif (!is_valid_ring_ptr(ev_ring, er_ctxt->rp))\n"
                "\t\treturn -EIO;\n"
                "\tdev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);",
            ),
            (
                "next_er_element:\n"
                "\t\tmhi_recycle_ev_ring_element(mhi_cntrl, ev_ring);\n"
                "\t\tlocal_rp = ev_ring->rp;\n"
                "\t\tdev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);\n"
                "\t\tcount++;",
                "next_er_element:\n"
                "\t\tmhi_recycle_ev_ring_element(mhi_cntrl, ev_ring);\n"
                "\t\tlocal_rp = ev_ring->rp;\n"
                "\t\tif (!is_valid_ring_ptr(ev_ring, er_ctxt->rp))\n"
                "\t\t\tbreak;\n"
                "\t\tdev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);\n"
                "\t\tcount++;",
            ),
            (
                "\tstruct mhi_timesync *mhi_tsync = mhi_cntrl->mhi_tsync;\n"
                "\tu32 sequence;\n"
                "\tu64 remote_time;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tspin_lock_bh(&mhi_event->lock);",
                "\tstruct mhi_timesync *mhi_tsync = mhi_cntrl->mhi_tsync;\n"
                "\tu32 sequence;\n"
                "\tu64 remote_time;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!mhi_tsync || !mhi_cntrl->mhi_ctxt)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tspin_lock_bh(&mhi_event->lock);",
            ),
            (
                "\tMHI_VERB(\"Received TSYNC event with seq:0x%llx time:0x%llx\\n\",",
                "\tMHI_VERB(\"Received TSYNC event with seq:0x%x time:0x%llx\\n\",",
            ),
            (
                "\t\tMHI_ASSERT(1, \"Unexpected response:0x%llx Expected:0x%llx\\n\",",
                "\t\tMHI_ASSERT(1, \"Unexpected response:0x%x Expected:0x%x\\n\",",
            ),
            (
                "\tstruct mhi_event_ctxt *er_ctxt =\n"
                "\t\t&mhi_cntrl->mhi_ctxt->er_ctxt[mhi_event->er_index];\n"
                "\tstruct mhi_ring *ev_ring = &mhi_event->ring;\n"
                "\tvoid *dev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);\n"
                "\n"
                "\t/* confirm ER has pending events to process before scheduling work */\n"
                "\tif (ev_ring->rp == dev_rp)\n"
                "\t\treturn IRQ_HANDLED;\n"
                "\n"
                "\t/* client managed event ring, notify pending data */\n"
                "\tif (mhi_event->cl_manage) {\n"
                "\t\tstruct mhi_chan *mhi_chan = mhi_event->mhi_chan;\n"
                "\t\tstruct mhi_device *mhi_dev = mhi_chan->mhi_dev;\n"
                "\n"
                "\t\tif (mhi_dev)\n"
                "\t\t\tmhi_dev->status_cb(mhi_dev, MHI_CB_PENDING_DATA);",
                "\tstruct mhi_event_ctxt *er_ctxt;\n"
                "\tstruct mhi_ring *ev_ring = &mhi_event->ring;\n"
                "\tvoid *dev_rp;\n"
                "\n"
                "\tif (!mhi_cntrl->mhi_ctxt)\n"
                "\t\treturn IRQ_HANDLED;\n"
                "\n"
                "\ter_ctxt = &mhi_cntrl->mhi_ctxt->er_ctxt[mhi_event->er_index];\n"
                "\tif (!is_valid_ring_ptr(ev_ring, er_ctxt->rp))\n"
                "\t\treturn IRQ_HANDLED;\n"
                "\tdev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);\n"
                "\n"
                "\t/* confirm ER has pending events to process before scheduling work */\n"
                "\tif (ev_ring->rp == dev_rp)\n"
                "\t\treturn IRQ_HANDLED;\n"
                "\n"
                "\t/* client managed event ring, notify pending data */\n"
                "\tif (mhi_event->cl_manage) {\n"
                "\t\tstruct mhi_chan *mhi_chan = mhi_event->mhi_chan;\n"
                "\t\tstruct mhi_device *mhi_dev = mhi_chan ? mhi_chan->mhi_dev : NULL;\n"
                "\n"
                "\t\tif (mhi_dev && mhi_dev->status_cb)\n"
                "\t\t\tmhi_dev->status_cb(mhi_dev, MHI_CB_PENDING_DATA);",
            ),
            (
                "\tspin_lock_irqsave(&mhi_event->lock, flags);\n"
                "\tdev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);",
                "\tspin_lock_irqsave(&mhi_event->lock, flags);\n"
                "\tif (!is_valid_ring_ptr(ev_ring, er_ctxt->rp)) {\n"
                "\t\tspin_unlock_irqrestore(&mhi_event->lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tdev_rp = mhi_to_virtual(ev_ring, er_ctxt->rp);",
            ),
            (
                "\t\t} else {\n"
                "\t\t\tresult.buf_addr = buf_info->cb_buf;\n"
                "\t\t\tmhi_chan->xfer_cb(mhi_chan->mhi_dev, &result);\n"
                "\t\t}",
                "\t\t} else if (mhi_chan->xfer_cb && mhi_chan->mhi_dev) {\n"
                "\t\t\tresult.buf_addr = buf_info->cb_buf;\n"
                "\t\t\tmhi_chan->xfer_cb(mhi_chan->mhi_dev, &result);\n"
                "\t\t}",
            ),
            (
                "\t\tresult.buf_addr = buf_info->cb_buf;\n"
                "\t\tmhi_chan->xfer_cb(mhi_chan->mhi_dev, &result);\n"
                "\t\tbuf_info->used = false;",
                "\t\tif (mhi_chan->xfer_cb && mhi_chan->mhi_dev) {\n"
                "\t\t\tresult.buf_addr = buf_info->cb_buf;\n"
                "\t\t\tmhi_chan->xfer_cb(mhi_chan->mhi_dev, &result);\n"
                "\t\t}\n"
                "\t\tbuf_info->used = false;",
            ),
            (
                "\tif (mhi_chan->offload_ch)\n"
                "\t\treturn;\n"
                "\n"
                "\tread_lock_bh(&mhi_cntrl->pm_lock);",
                "\tif (mhi_chan->offload_ch || !mhi_cntrl->mhi_ctxt ||\n"
                "\t    mhi_chan->er_index >= mhi_cntrl->total_ev_rings)\n"
                "\t\treturn;\n"
                "\n"
                "\tread_lock_bh(&mhi_cntrl->pm_lock);",
            ),
            (
                "int mhi_debugfs_mhi_regdump_show(struct seq_file *m, void *d)\n"
                "{\n"
                "\tstruct mhi_controller *mhi_cntrl = m->private;\n"
                "\tenum mhi_dev_state state;\n"
                "\tenum mhi_ee ee;\n"
                "\tint i, ret;\n"
                "\tu32 val;",
                "int mhi_debugfs_mhi_regdump_show(struct seq_file *m, void *d)\n"
                "{\n"
                "\tstruct mhi_controller *mhi_cntrl = m->private;\n"
                "\tenum mhi_dev_state state;\n"
                "\tenum mhi_ee ee;\n"
                "\tint i, ret;\n"
                "\tu32 val = 0;",
            ),
            (
                "\tmhi_dev = mhi_cntrl->mhi_dev;\n"
                "\n"
                "\tseq_printf(m, \"At %llu ns:\\n\", sched_clock());",
                "\tmhi_dev = mhi_cntrl->mhi_dev;\n"
                "\tif (!mhi_dev)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tseq_printf(m, \"At %llu ns:\\n\", sched_clock());",
            ),
            (
                "\tstruct mhi_ring *tre_ring = &mhi_chan->tre_ring;\n"
                "\n"
                "\treturn get_nr_avail_ring_elements(mhi_cntrl, tre_ring);",
                "\tstruct mhi_ring *tre_ring;\n"
                "\n"
                "\tif (!mhi_chan)\n"
                "\t\treturn 0;\n"
                "\n"
                "\ttre_ring = &mhi_chan->tre_ring;\n"
                "\tif (!tre_ring->el_size || !tre_ring->base)\n"
                "\t\treturn 0;\n"
                "\n"
                "\treturn get_nr_avail_ring_elements(mhi_cntrl, tre_ring);",
            ),
            (
                "\tstruct mhi_device tmp, *mhi_dev;\n"
                "\tstruct device *dev;\n"
                "\n"
                "\ttmp.domain = domain;\n"
                "\ttmp.bus = bus;\n"
                "\ttmp.slot = slot;\n"
                "\ttmp.dev_id = dev_id;\n"
                "\n"
                "\tdev = bus_find_device(&mhi_bus_type, NULL, &tmp,\n"
                "\t\t\t      __mhi_bdf_to_controller);\n"
                "\tif (!dev)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tmhi_dev = to_mhi_device(dev);\n"
                "\n"
                "\treturn mhi_dev->mhi_cntrl;\n"
                "}\n"
                "EXPORT_SYMBOL(mhi_bdf_to_controller);",
                "\tstruct mhi_controller *mhi_cntrl;\n"
                "\tstruct mhi_device tmp, *mhi_dev;\n"
                "\tstruct device *dev;\n"
                "\n"
                "\ttmp.domain = domain;\n"
                "\ttmp.bus = bus;\n"
                "\ttmp.slot = slot;\n"
                "\ttmp.dev_id = dev_id;\n"
                "\n"
                "\tdev = bus_find_device(&mhi_bus_type, NULL, &tmp,\n"
                "\t\t\t      __mhi_bdf_to_controller);\n"
                "\tif (!dev)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tmhi_dev = to_mhi_device(dev);\n"
                "\tmhi_cntrl = mhi_dev->mhi_cntrl;\n"
                "\tput_device(dev);\n"
                "\n"
                "\treturn mhi_cntrl;\n"
                "}\n"
                "EXPORT_SYMBOL(mhi_bdf_to_controller);",
            ),
            (
                "\tstruct mhi_chan *mhi_chan = mhi_dev->dl_chan;\n"
                "\tstruct mhi_event *mhi_event = &mhi_cntrl->mhi_event[mhi_chan->er_index];\n"
                "\tint ret;",
                "\tstruct mhi_chan *mhi_chan = mhi_dev->dl_chan;\n"
                "\tstruct mhi_event *mhi_event;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!mhi_chan || mhi_chan->er_index >= mhi_cntrl->total_ev_rings)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmhi_event = &mhi_cntrl->mhi_event[mhi_chan->er_index];",
            ),
            (
                "\tif (!mhi_tsync || !mhi_tsync->db_support)\n"
                "\t\treturn -EINVAL;",
                "\tif (!mhi_tsync || !mhi_tsync->db_support || !cb_func)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tMHI_VERB(\"time DB request with seq:0x%llx\\n\", mhi_tsync->int_sequence);",
                "\tMHI_VERB(\"time DB request with seq:0x%x\\n\", mhi_tsync->int_sequence);",
            ),
            (
                "\tenum mhi_ee ee;\n"
                "\tint i, ret;\n"
                "\tu32 val;\n"
                "\tvoid __iomem *mhi_base = mhi_cntrl->regs;",
                "\tenum mhi_ee ee;\n"
                "\tint i, ret;\n"
                "\tu32 val = 0;\n"
                "\tvoid __iomem *mhi_base = mhi_cntrl->regs;",
            ),
            (
                "\tmhi_cntrl = find_mhi_controller_by_name(name);\n"
                "\tif (!mhi_cntrl)\n"
                "\t\treturn ERR_PTR(-ENODEV);",
                "\tif (!name)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tmhi_cntrl = find_mhi_controller_by_name(name);\n"
                "\tif (!mhi_cntrl)\n"
                "\t\treturn ERR_PTR(-ENODEV);",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/bus/mhi/core/mhi_pm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bus/mhi/core/mhi_pm.c",
        "/* COS17_R11_W2_MHI_PM_FIX */",
        "mhi_pm.c SFR NUL-termination, bhi/mhi_ctxt/request_irq NULL guards, pm_lock cleanup, and %d spec",
        [
            (
                "\t\tMHI_ERR(\"index:%u cur_state:%s != actual_state: %s\\n\",",
                "\t\tMHI_ERR(\"index:%d cur_state:%s != actual_state: %s\\n\", /* COS17_R11_W2_MHI_PM_FIX */",
            ),
            (
                "\t\tif (!mhi_cntrl->initiate_mhi_reset)\n"
                "\t\t\tmhi_cntrl->write_reg(mhi_cntrl, mhi_cntrl->bhi,\n"
                "\t\t\t\tBHI_INTVEC, 0);",
                "\t\tif (!mhi_cntrl->initiate_mhi_reset && mhi_cntrl->bhi)\n"
                "\t\t\tmhi_cntrl->write_reg(mhi_cntrl, mhi_cntrl->bhi,\n"
                "\t\t\t\tBHI_INTVEC, 0);",
            ),
            (
                "\t/* reset the ev rings and cmd rings */\n"
                "\tMHI_CNTRL_LOG(\"Resetting EV CTXT and CMD CTXT\\n\");\n"
                "\tmhi_cmd = mhi_cntrl->mhi_cmd;\n"
                "\tcmd_ctxt = mhi_cntrl->mhi_ctxt->cmd_ctxt;",
                "\t/* reset the ev rings and cmd rings */\n"
                "\tMHI_CNTRL_LOG(\"Resetting EV CTXT and CMD CTXT\\n\");\n"
                "\tif (!mhi_cntrl->mhi_ctxt)\n"
                "\t\tgoto skip_ctxt_reset;\n"
                "\tmhi_cmd = mhi_cntrl->mhi_cmd;\n"
                "\tcmd_ctxt = mhi_cntrl->mhi_ctxt->cmd_ctxt;",
            ),
            (
                "\t\tring->rp = ring->base;\n"
                "\t\tring->wp = ring->base;\n"
                "\t\ter_ctxt->rp = er_ctxt->rbase;\n"
                "\t\ter_ctxt->wp = er_ctxt->rbase;\n"
                "\t}\n"
                "\n"
                "\tif (cur_state == MHI_PM_SYS_ERR_PROCESS) {",
                "\t\tring->rp = ring->base;\n"
                "\t\tring->wp = ring->base;\n"
                "\t\ter_ctxt->rp = er_ctxt->rbase;\n"
                "\t\ter_ctxt->wp = er_ctxt->rbase;\n"
                "\t}\n"
                "\n"
                "skip_ctxt_reset:\n"
                "\tif (cur_state == MHI_PM_SYS_ERR_PROCESS) {",
            ),
            (
                "error_bhi_offset:\n"
                "\tmhi_cntrl->power_down = true;\n"
                "\tmhi_deinit_free_irq(mhi_cntrl);",
                "error_bhi_offset:\n"
                "\twrite_lock_irq(&mhi_cntrl->pm_lock);\n"
                "\tmhi_cntrl->pm_state = MHI_PM_DISABLE;\n"
                "\tmhi_cntrl->bhi = NULL;\n"
                "\tmhi_cntrl->bhie = NULL;\n"
                "\twrite_unlock_irq(&mhi_cntrl->pm_lock);\n"
                "\tmhi_cntrl->power_down = true;\n"
                "\tmhi_deinit_free_irq(mhi_cntrl);",
            ),
            (
                "\tif (sfr_info && sfr_info->buf_addr) {\n"
                "\t\tmemcpy(sfr_info->str, sfr_info->buf_addr, sfr_info->len);\n"
                "\t\tMHI_CNTRL_ERR(\"mhi:%s sfr: %s\\n\", mhi_cntrl->name,\n"
                "\t\t\t\tsfr_info->buf_addr);\n"
                "\t}",
                "\tif (sfr_info && sfr_info->buf_addr && sfr_info->str && sfr_info->len) {\n"
                "\t\tmemcpy(sfr_info->str, sfr_info->buf_addr, sfr_info->len);\n"
                "\t\tsfr_info->str[sfr_info->len - 1] = '\\0';\n"
                "\t\tMHI_CNTRL_ERR(\"mhi:%s sfr: %s\\n\", mhi_cntrl->name,\n"
                "\t\t\t\tsfr_info->str);\n"
                "\t}",
            ),
            (
                "\t/* reset set bhi and bhie to prevent reg access */\n"
                "\tmhi_cntrl->bhi = NULL;\n"
                "\tmhi_cntrl->bhie = NULL;",
                "\t/* reset set bhi and bhie to prevent reg access */\n"
                "\twrite_lock_irq(&mhi_cntrl->pm_lock);\n"
                "\tmhi_cntrl->bhi = NULL;\n"
                "\tmhi_cntrl->bhie = NULL;\n"
                "\twrite_unlock_irq(&mhi_cntrl->pm_lock);",
            ),
            (
                "\t/* now safe to check ctrl event ring */\n"
                "\ttasklet_enable(&mhi_cntrl->mhi_event->task);\n"
                "\tmhi_msi_handlr(0, mhi_cntrl->mhi_event);",
                "\t/* now safe to check ctrl event ring */\n"
                "\ttasklet_enable(&mhi_cntrl->mhi_event->task);\n"
                "\tif (mhi_cntrl->mhi_event->request_irq)\n"
                "\t\tmhi_msi_handlr(0, mhi_cntrl->mhi_event);",
            ),
            (
                "\t/* check ctrl event ring for pending work */\n"
                "\ttasklet_enable(&mhi_cntrl->mhi_event->task);\n"
                "\tmhi_msi_handlr(0, mhi_cntrl->mhi_event);",
                "\t/* check ctrl event ring for pending work */\n"
                "\ttasklet_enable(&mhi_cntrl->mhi_event->task);\n"
                "\tif (mhi_cntrl->mhi_event->request_irq)\n"
                "\t\tmhi_msi_handlr(0, mhi_cntrl->mhi_event);",
            ),
            (
                "\tMHI_CNTRL_LOG(\"Triggering SYS_ERR to force rddm state\\n\");\n"
                "\tmhi_set_mhi_state(mhi_cntrl, MHI_STATE_SYS_ERR);",
                "\tMHI_CNTRL_LOG(\"Triggering SYS_ERR to force rddm state\\n\");\n"
                "\tread_lock_bh(&mhi_cntrl->pm_lock);\n"
                "\tif (!MHI_REG_ACCESS_VALID(mhi_cntrl->pm_state)) {\n"
                "\t\tread_unlock_bh(&mhi_cntrl->pm_lock);\n"
                "\t\treturn -EIO;\n"
                "\t}\n"
                "\tmhi_set_mhi_state(mhi_cntrl, MHI_STATE_SYS_ERR);\n"
                "\tread_unlock_bh(&mhi_cntrl->pm_lock);",
            ),
        ],
    )

    # =========================================================================
    # 14. drivers/bus/mhi/devices/mhi_uci.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bus/mhi/devices/mhi_uci.c",
        "/* COS17_R11_W2_MHI_UCI_FIX */",
        "mhi_uci.c copy_from/to_user -EFAULT, open refcount leak, probe mtu/device_create, dl bounds, init/exit order",
        [
            (
                "\t\tret = copy_from_user(kbuf, buf, xfer_size);\n"
                "\t\tif (unlikely(ret)) {\n"
                "\t\t\tkfree(kbuf);\n"
                "\t\t\tgoto err_mtx_unlock;\n"
                "\t\t}",
                "\t\tret = copy_from_user(kbuf, buf, xfer_size); /* COS17_R11_W2_MHI_UCI_FIX */\n"
                "\t\tif (unlikely(ret)) {\n"
                "\t\t\tkfree(kbuf);\n"
                "\t\t\tret = bytes_xfered ? bytes_xfered : -EFAULT;\n"
                "\t\t\tgoto err_mtx_unlock;\n"
                "\t\t}",
            ),
            (
                "\tif (!buf)\n"
                "\t\treturn -EINVAL;",
                "\tif (!buf)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!count)\n"
                "\t\treturn 0;",
            ),
            (
                "\tret = copy_to_user(buf, ptr, to_copy);\n"
                "\tif (ret)\n"
                "\t\tgoto err_mtx_unlock;",
                "\tret = copy_to_user(buf, ptr, to_copy);\n"
                "\tif (ret) {\n"
                "\t\tret = -EFAULT;\n"
                "\t\tgoto err_mtx_unlock;\n"
                "\t}",
            ),
            (
                " error_rx_queue:\n"
                "\tdl_chan = &uci_dev->dl_chan;\n"
                "\tmhi_unprepare_from_transfer(uci_dev->mhi_dev);\n"
                "\tlist_for_each_entry_safe(buf_itr, tmp, &dl_chan->pending, node) {\n"
                "\t\tlist_del(&buf_itr->node);\n"
                "\t\tkfree(buf_itr->data);\n"
                "\t}\n"
                "\n"
                " error_open_chan:",
                " error_rx_queue:\n"
                "\tdl_chan = &uci_dev->dl_chan;\n"
                "\tmhi_unprepare_from_transfer(uci_dev->mhi_dev);\n"
                "\tlist_for_each_entry_safe(buf_itr, tmp, &dl_chan->pending, node) {\n"
                "\t\tlist_del(&buf_itr->node);\n"
                "\t\tkfree(buf_itr->data);\n"
                "\t}\n"
                "\tuci_dev->ref_count--;\n"
                "\n"
                " error_open_chan:",
            ),
            (
                "\tuci_dev->devt = MKDEV(mhi_uci_drv.major, minor);\n"
                "\tuci_dev->dev = device_create(mhi_uci_drv.class, &mhi_dev->dev,\n"
                "\t\t\t\t     uci_dev->devt, uci_dev,\n"
                "\t\t\t\t     DEVICE_NAME \"_%04x_%02u.%02u.%02u%s%d\",\n"
                "\t\t\t\t     mhi_dev->dev_id, mhi_dev->domain,\n"
                "\t\t\t\t     mhi_dev->bus, mhi_dev->slot, \"_pipe_\",\n"
                "\t\t\t\t     mhi_dev->ul_chan_id);\n"
                "\tset_bit(minor, uci_minors);\n"
                "\n"
                "\t/* create debugging buffer */\n"
                "\tsnprintf(node_name, sizeof(node_name), \"mhi_uci_%04x_%02u.%02u.%02u_%d\",\n"
                "\t\t mhi_dev->dev_id, mhi_dev->domain, mhi_dev->bus, mhi_dev->slot,\n"
                "\t\t mhi_dev->ul_chan_id);\n"
                "\tuci_dev->ipc_log = ipc_log_context_create(MHI_UCI_IPC_LOG_PAGES,\n"
                "\t\t\t\t\t\t  node_name, 0);\n"
                "\tuci_dev->ipc_log_lvl = &mhi_cntrl->log_lvl;\n"
                "\n"
                "\tfor (dir = 0; dir < 2; dir++) {\n"
                "\t\tstruct uci_chan *uci_chan = (dir) ?\n"
                "\t\t\t&uci_dev->ul_chan : &uci_dev->dl_chan;\n"
                "\t\tspin_lock_init(&uci_chan->lock);\n"
                "\t\tmutex_init(&uci_chan->chan_lock);\n"
                "\t\tinit_waitqueue_head(&uci_chan->wq);\n"
                "\t\tINIT_LIST_HEAD(&uci_chan->pending);\n"
                "\t}\n"
                "\n"
                "\tuci_dev->mtu = min_t(size_t, id->driver_data, mhi_dev->mtu);\n"
                "\tuci_dev->actual_mtu = uci_dev->mtu -  sizeof(struct uci_buf);",
                "\tuci_dev->mtu = min_t(size_t, id->driver_data, mhi_dev->mtu);\n"
                "\tif (uci_dev->mtu <= sizeof(struct uci_buf)) {\n"
                "\t\tmutex_unlock(&mhi_uci_drv.lock);\n"
                "\t\tmutex_unlock(&uci_dev->mutex);\n"
                "\t\tkfree(uci_dev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tuci_dev->actual_mtu = uci_dev->mtu - sizeof(struct uci_buf);\n"
                "\n"
                "\tuci_dev->devt = MKDEV(mhi_uci_drv.major, minor);\n"
                "\tuci_dev->dev = device_create(mhi_uci_drv.class, &mhi_dev->dev,\n"
                "\t\t\t\t     uci_dev->devt, uci_dev,\n"
                "\t\t\t\t     DEVICE_NAME \"_%04x_%02u.%02u.%02u%s%d\",\n"
                "\t\t\t\t     mhi_dev->dev_id, mhi_dev->domain,\n"
                "\t\t\t\t     mhi_dev->bus, mhi_dev->slot, \"_pipe_\",\n"
                "\t\t\t\t     mhi_dev->ul_chan_id);\n"
                "\tif (IS_ERR(uci_dev->dev)) {\n"
                "\t\tint err = PTR_ERR(uci_dev->dev);\n"
                "\n"
                "\t\tmutex_unlock(&mhi_uci_drv.lock);\n"
                "\t\tmutex_unlock(&uci_dev->mutex);\n"
                "\t\tkfree(uci_dev);\n"
                "\t\treturn err;\n"
                "\t}\n"
                "\tset_bit(minor, uci_minors);\n"
                "\n"
                "\t/* create debugging buffer */\n"
                "\tsnprintf(node_name, sizeof(node_name), \"mhi_uci_%04x_%02u.%02u.%02u_%d\",\n"
                "\t\t mhi_dev->dev_id, mhi_dev->domain, mhi_dev->bus, mhi_dev->slot,\n"
                "\t\t mhi_dev->ul_chan_id);\n"
                "\tuci_dev->ipc_log = ipc_log_context_create(MHI_UCI_IPC_LOG_PAGES,\n"
                "\t\t\t\t\t\t  node_name, 0);\n"
                "\tuci_dev->ipc_log_lvl = &mhi_cntrl->log_lvl;\n"
                "\n"
                "\tfor (dir = 0; dir < 2; dir++) {\n"
                "\t\tstruct uci_chan *uci_chan = (dir) ?\n"
                "\t\t\t&uci_dev->ul_chan : &uci_dev->dl_chan;\n"
                "\t\tspin_lock_init(&uci_chan->lock);\n"
                "\t\tmutex_init(&uci_chan->chan_lock);\n"
                "\t\tinit_waitqueue_head(&uci_chan->wq);\n"
                "\t\tINIT_LIST_HEAD(&uci_chan->pending);\n"
                "\t}",
            ),
            (
                "\tif (mhi_result->transaction_status == -ENOTCONN) {\n"
                "\t\tkfree(mhi_result->buf_addr);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&uci_chan->lock, flags);\n"
                "\tbuf = mhi_result->buf_addr + uci_dev->actual_mtu;\n"
                "\tbuf->data = mhi_result->buf_addr;\n"
                "\tbuf->len = mhi_result->bytes_xferd;",
                "\tif (!mhi_result->buf_addr)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (mhi_result->transaction_status == -ENOTCONN) {\n"
                "\t\tkfree(mhi_result->buf_addr);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&uci_chan->lock, flags);\n"
                "\tbuf = mhi_result->buf_addr + uci_dev->actual_mtu;\n"
                "\tbuf->data = mhi_result->buf_addr;\n"
                "\tbuf->len = min_t(size_t, mhi_result->bytes_xferd, uci_dev->actual_mtu);",
            ),
            (
                "\tmhi_uci_drv.class = class_create(THIS_MODULE, MHI_UCI_DRIVER_NAME);\n"
                "\tif (IS_ERR(mhi_uci_drv.class))\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tmutex_init(&mhi_uci_drv.lock);\n"
                "\tINIT_LIST_HEAD(&mhi_uci_drv.head);\n"
                "\n"
                "\tret = mhi_driver_register(&mhi_uci_driver);\n"
                "\tif (ret)\n"
                "\t\tclass_destroy(mhi_uci_drv.class);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "module_init(mhi_uci_init);\n"
                "\n"
                "static void __exit mhi_uci_exit(void)\n"
                "{\n"
                "\tif (mhi_uci_drv.major) {\n"
                "\t\tunregister_chrdev_region(MKDEV(mhi_uci_drv.major, 0),\n"
                "\t\t\t\tmhi_uci_drv.major);\n"
                "\t\tmhi_uci_drv.major = 0;\n"
                "\t}\n"
                "\n"
                "\tclass_destroy(mhi_uci_drv.class);\n"
                "\n"
                "\tmhi_driver_unregister(&mhi_uci_driver);\n"
                "}",
                "\tmhi_uci_drv.class = class_create(THIS_MODULE, MHI_UCI_DRIVER_NAME);\n"
                "\tif (IS_ERR(mhi_uci_drv.class)) {\n"
                "\t\tunregister_chrdev(mhi_uci_drv.major, MHI_UCI_DRIVER_NAME);\n"
                "\t\tmhi_uci_drv.major = 0;\n"
                "\t\treturn PTR_ERR(mhi_uci_drv.class);\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&mhi_uci_drv.lock);\n"
                "\tINIT_LIST_HEAD(&mhi_uci_drv.head);\n"
                "\n"
                "\tret = mhi_driver_register(&mhi_uci_driver);\n"
                "\tif (ret) {\n"
                "\t\tclass_destroy(mhi_uci_drv.class);\n"
                "\t\tunregister_chrdev(mhi_uci_drv.major, MHI_UCI_DRIVER_NAME);\n"
                "\t\tmhi_uci_drv.major = 0;\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "module_init(mhi_uci_init);\n"
                "\n"
                "static void __exit mhi_uci_exit(void)\n"
                "{\n"
                "\tmhi_driver_unregister(&mhi_uci_driver);\n"
                "\tclass_destroy(mhi_uci_drv.class);\n"
                "\tif (mhi_uci_drv.major) {\n"
                "\t\tunregister_chrdev(mhi_uci_drv.major, MHI_UCI_DRIVER_NAME);\n"
                "\t\tmhi_uci_drv.major = 0;\n"
                "\t}\n"
                "}",
            ),
        ],
    )

    # =========================================================================
    # 15. drivers/bus/qcom-ebi2.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bus/qcom-ebi2.c",
        "/* COS17_R11_W2_QCOM_EBI2_FIX */",
        "qcom-ebi2.c disable clocks on child DT and populate error paths",
        [
            (
                "\t\tret = of_property_read_u32(child, \"reg\", &csindex);\n"
                "\t\tif (ret) {\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn ret;\n"
                "\t\t}",
                "\t\tret = of_property_read_u32(child, \"reg\", &csindex); /* COS17_R11_W2_QCOM_EBI2_FIX */\n"
                "\t\tif (ret) {\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\tgoto err_disable_clk;\n"
                "\t\t}",
            ),
            (
                "\tif (have_children)\n"
                "\t\treturn of_platform_default_populate(np, NULL, dev);",
                "\tif (have_children) {\n"
                "\t\tret = of_platform_default_populate(np, NULL, dev);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto err_disable_clk;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 16. drivers/platform/msm/ipa_fmwk/ipa_fmwk.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/ipa_fmwk/ipa_fmwk.c",
        "/* COS17_R11_W2_IPA_FMWK_FIX */",
        "ipa_fmwk.c notifier copy-paste bug, bool macro dispatch fixes, NULL in/param/fn guards",
        [
            (
                "\tif (ipa_fmwk_ctx->uc_ready_cb) {\n"
                "\t\tstruct ipa_uc_ready_params param;\n"
                "\n"
                "\t\tparam.notify = ipa_fmwk_ctx->uc_ready_cb;\n"
                "\t\tparam.priv = ipa_fmwk_ctx->uc_ready_priv;\n"
                "\t\tparam.proto = ipa_fmwk_ctx->proto;\n"
                "\n"
                "\t\tipa_fmwk_ctx->ipa_uc_offload_reg_rdyCB(&param);\n"
                "\t\t/* if uc is already ready, client expects cb to be called */\n"
                "\t\tif (param.is_uC_ready) {\n"
                "\t\t\tipa_fmwk_ctx->uc_ready_cb(\n"
                "\t\t\t\tipa_fmwk_ctx->uc_ready_priv);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (ipa_fmwk_ctx->eth_ready_info) {\n"
                "\t\t/* just late call to ipa_eth_register_ready_cb */\n"
                "\t\tipa_fmwk_ctx->ipa_eth_register_ready_cb(\n"
                "\t\t\tipa_fmwk_ctx->eth_ready_info);",
                "\tif (ipa_fmwk_ctx->uc_ready_cb &&\n"
                "\t    ipa_fmwk_ctx->ipa_uc_offload_reg_rdyCB) { /* COS17_R11_W2_IPA_FMWK_FIX */\n"
                "\t\tstruct ipa_uc_ready_params param = {};\n"
                "\n"
                "\t\tparam.notify = ipa_fmwk_ctx->uc_ready_cb;\n"
                "\t\tparam.priv = ipa_fmwk_ctx->uc_ready_priv;\n"
                "\t\tparam.proto = ipa_fmwk_ctx->proto;\n"
                "\n"
                "\t\tipa_fmwk_ctx->ipa_uc_offload_reg_rdyCB(&param);\n"
                "\t\t/* if uc is already ready, client expects cb to be called */\n"
                "\t\tif (param.is_uC_ready) {\n"
                "\t\t\tipa_fmwk_ctx->uc_ready_cb(\n"
                "\t\t\t\tipa_fmwk_ctx->uc_ready_priv);\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (ipa_fmwk_ctx->eth_ready_info &&\n"
                "\t    ipa_fmwk_ctx->ipa_eth_register_ready_cb) {\n"
                "\t\t/* just late call to ipa_eth_register_ready_cb */\n"
                "\t\tipa_fmwk_ctx->ipa_eth_register_ready_cb(\n"
                "\t\t\tipa_fmwk_ctx->eth_ready_info);",
            ),
            (
                "int ipa_fmwk_register_ipa(const struct ipa_core_data *in)\n"
                "{\n"
                "\tif (!ipa_fmwk_ctx) {",
                "int ipa_fmwk_register_ipa(const struct ipa_core_data *in)\n"
                "{\n"
                "\tif (!in)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!ipa_fmwk_ctx) {",
            ),
            (
                "\tipa_fmwk_ctx->ipa_register_notifier =\n"
                "\t\tin->ipa_unregister_notifier;",
                "\tipa_fmwk_ctx->ipa_register_notifier =\n"
                "\t\tin->ipa_register_notifier;\n"
                "\tipa_fmwk_ctx->ipa_unregister_notifier =\n"
                "\t\tin->ipa_unregister_notifier;",
            ),
            (
                "int ipa_fmwk_register_ipa_usb(const struct ipa_usb_data *in)\n"
                "{\n"
                "\tif (!ipa_fmwk_ctx) {",
                "int ipa_fmwk_register_ipa_usb(const struct ipa_usb_data *in)\n"
                "{\n"
                "\tif (!in)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!ipa_fmwk_ctx) {",
            ),
            (
                "bool ipa_usb_is_teth_prot_connected(enum ipa_usb_teth_prot usb_teth_prot)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_FMWK_DISPATCH_RETURN(ipa_usb_is_teth_prot_connected,\n"
                "\t\tusb_teth_prot);",
                "bool ipa_usb_is_teth_prot_connected(enum ipa_usb_teth_prot usb_teth_prot)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_FMWK_RETURN_BOOL(ipa_usb_is_teth_prot_connected,\n"
                "\t\tusb_teth_prot);",
            ),
            (
                "int ipa_fmwk_register_ipa_wdi3(const struct ipa_wdi3_data *in)\n"
                "{\n"
                "\tif (!ipa_fmwk_ctx) {",
                "int ipa_fmwk_register_ipa_wdi3(const struct ipa_wdi3_data *in)\n"
                "{\n"
                "\tif (!in)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!ipa_fmwk_ctx) {",
            ),
            (
                "bool ipa_wdi_is_tx1_used(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_FMWK_DISPATCH_RETURN(ipa_wdi_is_tx1_used);",
                "bool ipa_wdi_is_tx1_used(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_FMWK_RETURN_BOOL(ipa_wdi_is_tx1_used);",
            ),
            (
                "int ipa_fmwk_register_ipa_qdss(const struct ipa_qdss_data *in)\n"
                "{\n"
                "\tif (!ipa_fmwk_ctx) {",
                "int ipa_fmwk_register_ipa_qdss(const struct ipa_qdss_data *in)\n"
                "{\n"
                "\tif (!in)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!ipa_fmwk_ctx) {",
            ),
            (
                "int ipa_fmwk_register_gsb(const struct ipa_gsb_data *in)\n"
                "{\n"
                "\tif (!ipa_fmwk_ctx) {",
                "int ipa_fmwk_register_gsb(const struct ipa_gsb_data *in)\n"
                "{\n"
                "\tif (!in)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!ipa_fmwk_ctx) {",
            ),
            (
                "int ipa_fmwk_register_uc_offload(const struct ipa_uc_offload_data *in)\n"
                "{\n"
                "\tif (!ipa_fmwk_ctx) {",
                "int ipa_fmwk_register_uc_offload(const struct ipa_uc_offload_data *in)\n"
                "{\n"
                "\tif (!in)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!ipa_fmwk_ctx) {",
            ),
            (
                "\tif (!ipa_fmwk_ctx) {\n"
                "\t\tpr_err(\"ipa framework hasn't been initialized yet\\n\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ipa_fmwk_ctx->lock);\n"
                "\tif (ipa_fmwk_ctx->ipa_ready) {\n"
                "\t\t/* call real func, unlock and return */\n"
                "\t\tret = ipa_fmwk_ctx->ipa_uc_offload_reg_rdyCB(param);",
                "\tif (!param)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!ipa_fmwk_ctx) {\n"
                "\t\tpr_err(\"ipa framework hasn't been initialized yet\\n\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ipa_fmwk_ctx->lock);\n"
                "\tif (ipa_fmwk_ctx->ipa_ready) {\n"
                "\t\tif (!ipa_fmwk_ctx->ipa_uc_offload_reg_rdyCB) {\n"
                "\t\t\tmutex_unlock(&ipa_fmwk_ctx->lock);\n"
                "\t\t\treturn -EPERM;\n"
                "\t\t}\n"
                "\t\t/* call real func, unlock and return */\n"
                "\t\tret = ipa_fmwk_ctx->ipa_uc_offload_reg_rdyCB(param);",
            ),
            (
                "int ipa_fmwk_register_ipa_mhi(const struct ipa_mhi_data *in)\n"
                "{\n"
                "\tif (!ipa_fmwk_ctx) {",
                "int ipa_fmwk_register_ipa_mhi(const struct ipa_mhi_data *in)\n"
                "{\n"
                "\tif (!in)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!ipa_fmwk_ctx) {",
            ),
            (
                "int ipa_fmwk_register_ipa_wigig(const struct ipa_wigig_data *in)\n"
                "{\n"
                "\tif (!ipa_fmwk_ctx) {",
                "int ipa_fmwk_register_ipa_wigig(const struct ipa_wigig_data *in)\n"
                "{\n"
                "\tif (!in)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!ipa_fmwk_ctx) {",
            ),
            (
                "int ipa_fmwk_register_ipa_eth(const struct ipa_eth_data *in)\n"
                "{\n"
                "\tif (!ipa_fmwk_ctx) {",
                "int ipa_fmwk_register_ipa_eth(const struct ipa_eth_data *in)\n"
                "{\n"
                "\tif (!in)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!ipa_fmwk_ctx) {",
            ),
            (
                "\tif (!ipa_fmwk_ctx) {\n"
                "\t\tpr_err(\"ipa framework hasn't been initialized yet\\n\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ipa_fmwk_ctx->lock);\n"
                "\tif (ipa_fmwk_ctx->ipa_ready) {\n"
                "\t\t/* call real func, unlock and return */\n"
                "\t\tret = ipa_fmwk_ctx->ipa_eth_register_ready_cb(ready_info);",
                "\tif (!ready_info)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!ipa_fmwk_ctx) {\n"
                "\t\tpr_err(\"ipa framework hasn't been initialized yet\\n\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ipa_fmwk_ctx->lock);\n"
                "\tif (ipa_fmwk_ctx->ipa_ready) {\n"
                "\t\tif (!ipa_fmwk_ctx->ipa_eth_register_ready_cb) {\n"
                "\t\t\tmutex_unlock(&ipa_fmwk_ctx->lock);\n"
                "\t\t\treturn -EPERM;\n"
                "\t\t}\n"
                "\t\t/* call real func, unlock and return */\n"
                "\t\tret = ipa_fmwk_ctx->ipa_eth_register_ready_cb(ready_info);",
            ),
            (
                "bool ipa_eth_client_exist(\n"
                "\tenum ipa_eth_client_type eth_client_type, int inst_id)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_FMWK_DISPATCH_RETURN_DP(ipa_eth_client_exist,\n"
                "\t\teth_client_type, inst_id);",
                "bool ipa_eth_client_exist(\n"
                "\tenum ipa_eth_client_type eth_client_type, int inst_id)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tIPA_FMWK_RETURN_BOOL(ipa_eth_client_exist,\n"
                "\t\teth_client_type, inst_id);",
            ),
        ],
    )

    # =========================================================================
    # 17. drivers/platform/msm/msm-geni-se.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/msm-geni-se.c",
        "/* COS17_R11_W2_GENI_SE_FIX */",
        "msm-geni-se.c ib_noc copy-paste fix, clk div0/signed rate, ICC len overflow, NULL guards, and log_ctx leak",
        [
            (
                "\tif (unlikely(list_empty(&rsc->ab_list) || list_empty(&rsc->ib_list)))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&geni_se_dev->geni_dev_lock);",
                "\tmutex_lock(&geni_se_dev->geni_dev_lock); /* COS17_R11_W2_GENI_SE_FIX */\n"
                "\tif (unlikely(list_empty(&rsc->ab_list) || list_empty(&rsc->ib_list))) {\n"
                "\t\tmutex_unlock(&geni_se_dev->geni_dev_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\t\tlist_for_each_entry(tmp, &geni_se_dev->ib_list_head_noc,\n"
                "\t\t\t\t\tib_list_noc) {\n"
                "\t\t\tif (tmp->ib < rsc->ib)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tins_list_head_noc = &tmp->ib_list_noc;\n"
                "\t\t}",
                "\t\tlist_for_each_entry(tmp, &geni_se_dev->ib_list_head_noc,\n"
                "\t\t\t\t\tib_list_noc) {\n"
                "\t\t\tif (tmp->ib_noc < rsc->ib_noc)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tins_list_head_noc = &tmp->ib_list_noc;\n"
                "\t\t}",
            ),
            (
                "\tfor (i = 0; i < MAX_CLK_PERF_LEVEL; i++) {\n"
                "\t\trsc->clk_perf_tbl[i] = clk_round_rate(rsc->se_clk,\n"
                "\t\t\t\t\t\t\t\tprev_freq + 1);\n"
                "\t\tif (rsc->clk_perf_tbl[i] == prev_freq) {\n"
                "\t\t\trsc->clk_perf_tbl[i] = 0;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tprev_freq = rsc->clk_perf_tbl[i];\n"
                "\t}",
                "\tfor (i = 0; i < MAX_CLK_PERF_LEVEL; i++) {\n"
                "\t\tlong freq = clk_round_rate(rsc->se_clk, prev_freq + 1);\n"
                "\n"
                "\t\tif (freq <= 0 || (unsigned long)freq == prev_freq) {\n"
                "\t\t\trsc->clk_perf_tbl[i] = 0;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\trsc->clk_perf_tbl[i] = (unsigned long)freq;\n"
                "\t\tprev_freq = (unsigned long)freq;\n"
                "\t}",
            ),
            (
                "\tnum_clk_levels = geni_se_clk_tbl_get(rsc, &tbl);\n"
                "\tif (num_clk_levels < 0)\n"
                "\t\treturn num_clk_levels;\n"
                "\n"
                "\tif (num_clk_levels == 0)\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\t*res_freq = 0;\n"
                "\n"
                "\tfor (i = 0; i < num_clk_levels; i++) {\n"
                "\t\tdivider = DIV_ROUND_UP(tbl[i], req_freq);",
                "\tif (!rsc || !index || !res_freq || !req_freq)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tnum_clk_levels = geni_se_clk_tbl_get(rsc, &tbl);\n"
                "\tif (num_clk_levels < 0)\n"
                "\t\treturn num_clk_levels;\n"
                "\n"
                "\tif (num_clk_levels == 0)\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\t*res_freq = 0;\n"
                "\n"
                "\tfor (i = 0; i < num_clk_levels; i++) {\n"
                "\t\tif (!tbl[i])\n"
                "\t\t\tcontinue;\n"
                "\t\tdivider = DIV_ROUND_UP(tbl[i], req_freq);",
            ),
            (
                "\tif (!ipc)\n"
                "\t\treturn;\n"
                "\n"
                "\tgeni_se_dev = dev_get_drvdata(rsc->wrapper_dev);",
                "\tif (!rsc || !rsc->wrapper_dev || !base || !ipc)\n"
                "\t\treturn;\n"
                "\n"
                "\tgeni_se_dev = dev_get_drvdata(rsc->wrapper_dev);",
            ),
            (
                "\tif (len != host->num_paths * sizeof(uint32_t) * 2) {",
                "\tif (host->num_paths <= 0 ||\n"
                "\t    host->num_paths > INT_MAX / (sizeof(uint32_t) * 2) ||\n"
                "\t    len <= 0 ||\n"
                "\t    len != host->num_paths * sizeof(uint32_t) * 2) {",
            ),
            (
                "\tparent = of_get_next_parent(dev->of_node);\n"
                "\tfor_each_child_of_node(parent, child) {",
                "\tif (!dev || !dev->of_node)\n"
                "\t\treturn;\n"
                "\n"
                "\tparent = of_get_next_parent(dev->of_node);\n"
                "\tif (!parent)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor_each_child_of_node(parent, child) {",
            ),
            (
                "\tgeni_se_dev = dev_get_drvdata(dev->parent);\n"
                "\tgeni_se_dev->cb_dev = dev;",
                "\tgeni_se_dev = dev_get_drvdata(dev->parent);\n"
                "\tif (!geni_se_dev)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\tgeni_se_dev->cb_dev = dev;",
            ),
            (
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"Resources init failed: %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tret = geni_se_add_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"%s: Error %d during geni_se_add_ab_ib\\n\", __func__,\n"
                "\t\t\t\tret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tret = geni_se_rmv_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"%s: Error %d during geni_se_rmv_ab_ib\\n\", __func__,\n"
                "\t\t\t\tret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "#ifdef CONFIG_FASTBOOT_CMD_CTRL_UART\n"
                "\tif (!is_early_cons_enabled) {\n"
                "\t\tpr_info(\"is_early_cons_enabled not true\\n\");\n"
                "\t}\n"
                "\telse {\n"
                "\t\tret = geni_se_add_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(dev, \"%s: Error %d during geni_se_add_ab_ib\\n\",\n"
                "\t\t\t\t       \t__func__, ret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n"
                "#else\n"
                "\tret = geni_se_add_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"%s: Error %d during geni_se_add_ab_ib\\n\", __func__,\n"
                "\t\t\t\tret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "#endif\n"
                "#endif\n"
                "\n"
                "\tret = of_platform_populate(dev->of_node, geni_se_dt_match, NULL, dev);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"%s: Error populating children\\n\", __func__);\n"
                "\t\tipc_log_context_destroy(geni_se_dev->log_ctx);\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"Resources init failed: %d\\n\", ret);\n"
                "\t\tipc_log_context_destroy(geni_se_dev->log_ctx);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tret = geni_se_add_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"%s: Error %d during geni_se_add_ab_ib\\n\", __func__,\n"
                "\t\t\t\tret);\n"
                "\t\tipc_log_context_destroy(geni_se_dev->log_ctx);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tret = geni_se_rmv_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"%s: Error %d during geni_se_rmv_ab_ib\\n\", __func__,\n"
                "\t\t\t\tret);\n"
                "\t\tipc_log_context_destroy(geni_se_dev->log_ctx);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "#ifdef CONFIG_FASTBOOT_CMD_CTRL_UART\n"
                "\tif (!is_early_cons_enabled) {\n"
                "\t\tpr_info(\"is_early_cons_enabled not true\\n\");\n"
                "\t}\n"
                "\telse {\n"
                "\t\tret = geni_se_add_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(dev, \"%s: Error %d during geni_se_add_ab_ib\\n\",\n"
                "\t\t\t\t       \t__func__, ret);\n"
                "\t\t\tipc_log_context_destroy(geni_se_dev->log_ctx);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n"
                "#else\n"
                "\tret = geni_se_add_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"%s: Error %d during geni_se_add_ab_ib\\n\", __func__,\n"
                "\t\t\t\tret);\n"
                "\t\tipc_log_context_destroy(geni_se_dev->log_ctx);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "#endif\n"
                "#endif\n"
                "\n"
                "\tret = of_platform_populate(dev->of_node, geni_se_dt_match, NULL, dev);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dev, \"%s: Error populating children\\n\", __func__);\n"
                "#if IS_ENABLED(CONFIG_SERIAL_MSM_GENI_CONSOLE)\n"
                "#ifdef CONFIG_FASTBOOT_CMD_CTRL_UART\n"
                "\t\tif (is_early_cons_enabled)\n"
                "\t\t\tgeni_se_rmv_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "#else\n"
                "\t\tgeni_se_rmv_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "#endif\n"
                "#endif\n"
                "\t\tipc_log_context_destroy(geni_se_dev->log_ctx);\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
            (
                "\tstruct geni_se_device *geni_se_dev = dev_get_drvdata(dev);\n"
                "\n"
                "\tipc_log_context_destroy(geni_se_dev->log_ctx);",
                "\tstruct geni_se_device *geni_se_dev = dev_get_drvdata(dev);\n"
                "\n"
                "\tif (!geni_se_dev)\n"
                "\t\treturn 0;\n"
                "\tipc_log_context_destroy(geni_se_dev->log_ctx);",
            ),
        ],
    )

    # =========================================================================
    # 18. drivers/platform/msm/msm_ext_display.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/msm_ext_display.c",
        "/* COS17_R11_W2_MSM_EXT_DISP_FIX */",
        "msm_ext_display.c init lock/list before of_platform_populate, codec id/ERR bounds, ready locking, remove leak",
        [
            (
                "\tif (!ext_disp || !ext_disp->pdev || id >= MSM_EXT_DISP_MAX_CODECS) {\n"
                "\t\tpr_err(\"invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\text_disp->audio_sdev[id] = devm_extcon_dev_allocate(\n"
                "\t\t\t&ext_disp->pdev->dev,\n"
                "\t\t\tmsm_ext_disp_supported_cable);\n"
                "\tif (IS_ERR(ext_disp->audio_sdev[id]))\n"
                "\t\treturn PTR_ERR(ext_disp->audio_sdev[id]);\n"
                "\n"
                "\tret = devm_extcon_dev_register(&ext_disp->pdev->dev,\n"
                "\t\text_disp->audio_sdev[id]);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"audio registration failed\\n\");\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tif (!ext_disp || !ext_disp->pdev || id < 0 || id >= MSM_EXT_DISP_MAX_CODECS) { /* COS17_R11_W2_MSM_EXT_DISP_FIX */\n"
                "\t\tpr_err(\"invalid params\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\text_disp->audio_sdev[id] = devm_extcon_dev_allocate(\n"
                "\t\t\t&ext_disp->pdev->dev,\n"
                "\t\t\tmsm_ext_disp_supported_cable);\n"
                "\tif (IS_ERR(ext_disp->audio_sdev[id])) {\n"
                "\t\tret = PTR_ERR(ext_disp->audio_sdev[id]);\n"
                "\t\text_disp->audio_sdev[id] = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tret = devm_extcon_dev_register(&ext_disp->pdev->dev,\n"
                "\t\text_disp->audio_sdev[id]);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"audio registration failed\\n\");\n"
                "\t\text_disp->audio_sdev[id] = NULL;\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
            (
                "\tif (!ext_disp || !ext_disp->pdev || id >= MSM_EXT_DISP_MAX_CODECS) {\n"
                "\t\tpr_err(\"Invalid params\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tdevm_extcon_dev_unregister(&ext_disp->pdev->dev,\n"
                "\t\t\text_disp->audio_sdev[id]);",
                "\tif (!ext_disp || !ext_disp->pdev || id < 0 || id >= MSM_EXT_DISP_MAX_CODECS) {\n"
                "\t\tpr_err(\"Invalid params\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(ext_disp->audio_sdev[id]))\n"
                "\t\treturn;\n"
                "\n"
                "\tdevm_extcon_dev_unregister(&ext_disp->pdev->dev,\n"
                "\t\t\text_disp->audio_sdev[id]);\n"
                "\text_disp->audio_sdev[id] = NULL;",
            ),
            (
                "\taudio_sdev = ext_disp->audio_sdev[codec->stream_id];\n"
                "\n"
                "\tstate = extcon_get_state(audio_sdev, codec->type);",
                "\taudio_sdev = ext_disp->audio_sdev[codec->stream_id];\n"
                "\tif (IS_ERR_OR_NULL(audio_sdev)) {\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\tstate = extcon_get_state(audio_sdev, codec->type);",
            ),
            (
                "static void msm_ext_disp_ready_for_display(struct msm_ext_disp *ext_disp)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct msm_ext_disp_init_data *data = NULL;\n"
                "\n"
                "\tif (!ext_disp) {\n"
                "\t\tpr_err(\"invalid input\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tret = msm_ext_disp_get_intf_data(ext_disp,\n"
                "\t\t\t&ext_disp->current_codec, &data);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s not found\\n\",\n"
                "\t\t\tmsm_ext_disp_name(ext_disp->current_codec.type));\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t*ext_disp->ops = data->codec_ops;\n"
                "\tdata->codec_ops.ready(ext_disp->pdev);\n"
                "}",
                "static void msm_ext_disp_ready_for_display(struct msm_ext_disp *ext_disp)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct msm_ext_disp_init_data *data = NULL;\n"
                "\tint (*ready_cb)(struct platform_device *pdev) = NULL;\n"
                "\n"
                "\tif (!ext_disp) {\n"
                "\t\tpr_err(\"invalid input\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ext_disp->lock);\n"
                "\tif (!ext_disp->ops) {\n"
                "\t\tmutex_unlock(&ext_disp->lock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tret = msm_ext_disp_get_intf_data(ext_disp,\n"
                "\t\t\t&ext_disp->current_codec, &data);\n"
                "\tif (ret || !data) {\n"
                "\t\tpr_err(\"%s not found\\n\",\n"
                "\t\t\tmsm_ext_disp_name(ext_disp->current_codec.type));\n"
                "\t\tmutex_unlock(&ext_disp->lock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t*ext_disp->ops = data->codec_ops;\n"
                "\tready_cb = data->codec_ops.ready;\n"
                "\tmutex_unlock(&ext_disp->lock);\n"
                "\n"
                "\tif (ready_cb)\n"
                "\t\tready_cb(ext_disp->pdev);\n"
                "}",
            ),
            (
                "end:\n"
                "\tmutex_unlock(&ext_disp->lock);\n"
                "\tif (ext_disp->current_codec.type != EXT_DISPLAY_TYPE_MAX)\n"
                "\t\tmsm_ext_disp_ready_for_display(ext_disp);",
                "end:\n"
                "\tmutex_unlock(&ext_disp->lock);\n"
                "\tif (!ret && ext_disp->current_codec.type != EXT_DISPLAY_TYPE_MAX)\n"
                "\t\tmsm_ext_disp_ready_for_display(ext_disp);",
            ),
            (
                "\tif (!ret) {\n"
                "\t\tpr_err(\"%s already registered. ctrl(%d) stream(%d)\\n\",\n"
                "\t\t\tmsm_ext_disp_name(init_data->codec.type),\n"
                "\t\t\tinit_data->codec.ctrl_id,\n"
                "\t\t\tinit_data->codec.stream_id);\n"
                "\t\tgoto end;\n"
                "\t}",
                "\tif (!ret) {\n"
                "\t\tpr_err(\"%s already registered. ctrl(%d) stream(%d)\\n\",\n"
                "\t\t\tmsm_ext_disp_name(init_data->codec.type),\n"
                "\t\t\tinit_data->codec.ctrl_id,\n"
                "\t\t\tinit_data->codec.stream_id);\n"
                "\t\tret = -EEXIST;\n"
                "\t\tgoto end;\n"
                "\t}",
            ),
            (
                "\tplatform_set_drvdata(pdev, &ext_disp->ext_disp_data);\n"
                "\text_disp->pdev = pdev;\n"
                "\n"
                "\tfor (id = 0; id < MSM_EXT_DISP_MAX_CODECS; id++) {\n"
                "\t\tret = msm_ext_disp_extcon_register(ext_disp, id);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto child_node_failure;\n"
                "\t}\n"
                "\n"
                "\tret = of_platform_populate(of_node, NULL, NULL, &pdev->dev);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"Failed to add child devices. Error = %d\\n\", ret);\n"
                "\t\tgoto child_node_failure;\n"
                "\t} else {\n"
                "\t\tpr_debug(\"%s: Added child devices.\\n\", __func__);\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&ext_disp->lock);\n"
                "\n"
                "\tINIT_LIST_HEAD(&ext_disp->display_list);\n"
                "\text_disp->current_codec.type = EXT_DISPLAY_TYPE_MAX;\n"
                "\text_disp->update_audio = false;",
                "\tplatform_set_drvdata(pdev, &ext_disp->ext_disp_data);\n"
                "\text_disp->pdev = pdev;\n"
                "\tmutex_init(&ext_disp->lock);\n"
                "\tINIT_LIST_HEAD(&ext_disp->display_list);\n"
                "\text_disp->current_codec.type = EXT_DISPLAY_TYPE_MAX;\n"
                "\text_disp->update_audio = false;\n"
                "\n"
                "\tfor (id = 0; id < MSM_EXT_DISP_MAX_CODECS; id++) {\n"
                "\t\tret = msm_ext_disp_extcon_register(ext_disp, id);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto child_node_failure;\n"
                "\t}\n"
                "\n"
                "\tret = of_platform_populate(of_node, NULL, NULL, &pdev->dev);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"Failed to add child devices. Error = %d\\n\", ret);\n"
                "\t\tgoto child_node_failure;\n"
                "\t} else {\n"
                "\t\tpr_debug(\"%s: Added child devices.\\n\", __func__);\n"
                "\t}",
            ),
            (
                "\tint ret = 0, id;\n"
                "\tstruct msm_ext_disp *ext_disp = NULL;\n"
                "\tstruct msm_ext_disp_data *ext_disp_data = NULL;\n"
                "\n"
                "\tif (!pdev) {\n"
                "\t\tpr_err(\"No platform device\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\text_disp_data = platform_get_drvdata(pdev);\n"
                "\tif (!ext_disp_data) {\n"
                "\t\tpr_err(\"No drvdata found\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\text_disp = container_of(ext_disp_data, struct msm_ext_disp,\n"
                "\t\t\t\text_disp_data);\n"
                "\n"
                "\tfor (id = 0; id < MSM_EXT_DISP_MAX_CODECS; id++)\n"
                "\t\tmsm_ext_disp_extcon_unregister(ext_disp, id);\n"
                "\n"
                "\tmutex_destroy(&ext_disp->lock);",
                "\tint ret = 0, id;\n"
                "\tstruct msm_ext_disp *ext_disp = NULL;\n"
                "\tstruct msm_ext_disp_data *ext_disp_data = NULL;\n"
                "\tstruct msm_ext_disp_list *node, *tmp;\n"
                "\n"
                "\tif (!pdev) {\n"
                "\t\tpr_err(\"No platform device\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\text_disp_data = platform_get_drvdata(pdev);\n"
                "\tif (!ext_disp_data) {\n"
                "\t\tpr_err(\"No drvdata found\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto end;\n"
                "\t}\n"
                "\n"
                "\text_disp = container_of(ext_disp_data, struct msm_ext_disp,\n"
                "\t\t\t\text_disp_data);\n"
                "\n"
                "\tfor (id = 0; id < MSM_EXT_DISP_MAX_CODECS; id++)\n"
                "\t\tmsm_ext_disp_extcon_unregister(ext_disp, id);\n"
                "\n"
                "\tmutex_lock(&ext_disp->lock);\n"
                "\tlist_for_each_entry_safe(node, tmp, &ext_disp->display_list, list) {\n"
                "\t\tlist_del(&node->list);\n"
                "\t\tkfree(node);\n"
                "\t}\n"
                "\tmutex_unlock(&ext_disp->lock);\n"
                "\tmutex_destroy(&ext_disp->lock);",
            ),
        ],
    )

    # =========================================================================
    # 19. drivers/platform/msm/sps/bam.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/sps/bam.c",
        "/* COS17_R11_W2_SPS_BAM_HW_FIX */",
        "bam.c regmap/reg enum bounds and print_bam_pipe_desc_fifo pipe/map/size guards",
        [
            (
                "\tu32 *ptr_reg = bam_regmap[bam_type];\n"
                "\tstruct sps_bam *dev = to_sps_bam_dev(base);\n"
                "\n"
                "\tif ((dev == NULL) || (&dev->base != base)) {\n"
                "\t\tSPS_ERR(sps, \"Failed to get dev for base addr 0x%pK\\n\", base);\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}",
                "\tu32 *ptr_reg; /* COS17_R11_W2_SPS_BAM_HW_FIX */\n"
                "\tstruct sps_bam *dev = to_sps_bam_dev(base);\n"
                "\n"
                "\tif ((dev == NULL) || (&dev->base != base) ||\n"
                "\t    (unsigned int)bam_type >= ARRAY_SIZE(bam_regmap) ||\n"
                "\t    (unsigned int)reg >= BAM_MAX_REGS) {\n"
                "\t\tSPS_ERR(sps, \"Failed to get dev/reg for base addr 0x%pK\\n\", base);\n"
                "\t\treturn BAM_INVALID_OFFSET;\n"
                "\t}\n"
                "\tptr_reg = bam_regmap[bam_type];",
            ),
            (
                "\tdev = to_sps_bam_dev(virt_addr);\n"
                "\n"
                "\tdesc_fifo_addr = bam_read_reg(base, P_DESC_FIFO_ADDR, pipe);",
                "\tdev = to_sps_bam_dev(virt_addr);\n"
                "\tif (pipe_index >= dev->props.num_pipes || pipe_index >= BAM_MAX_PIPES)\n"
                "\t\treturn;\n"
                "\n"
                "\tdesc_fifo_addr = bam_read_reg(base, P_DESC_FIFO_ADDR, pipe);",
            ),
            (
                "\tif (dev->props.options & SPS_BAM_SMMU_EN) {\n"
                "\t\tstruct sps_pipe *pipe_indx = dev->pipes[pipe_index];\n"
                "\n"
                "\t\tSPS_DUMP(\"%s\", \"SMMU is enabled\\n\");\n"
                "\t\tdesc_fifo = pipe_indx->map->desc.base;\n"
                "\t} else {",
                "\tif (dev->props.options & SPS_BAM_SMMU_EN) {\n"
                "\t\tstruct sps_pipe *pipe_indx = dev->pipes[pipe_index];\n"
                "\n"
                "\t\tif (!pipe_indx ||\n"
                "\t\t    pipe_indx == (struct sps_pipe *)((~0x0ul) - 0x88888888) ||\n"
                "\t\t    !pipe_indx->map || !pipe_indx->map->desc.base) {\n"
                "\t\t\tSPS_ERR(sps, \"sps: desc FIFO mapping of Pipe %d is invalid\\n\", pipe);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tSPS_DUMP(\"%s\", \"SMMU is enabled\\n\");\n"
                "\t\tdesc_fifo = pipe_indx->map->desc.base;\n"
                "\t\tif (desc_fifo_size > pipe_indx->map->desc.size)\n"
                "\t\t\tdesc_fifo_size = pipe_indx->map->desc.size;\n"
                "\t} else {",
            ),
        ],
    )

    # =========================================================================
    # 20. drivers/platform/msm/sps/sps.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/sps/sps.c",
        "/* COS17_R11_W2_SPS_CORE_FIX */",
        "sps.c overflow/NULL/UAF/ipc_log/class_create/probe/deregister/lock fixes (preserves COS17_SPS_BAM_ERR_FIX)",
        [
            (
                "\tdent = debugfs_create_dir(\"sps\", NULL);\n"
                "\tif (IS_ERR(dent)) {\n"
                "\t\tpr_err(\"sps:fail to create the folder for debug_fs\\n\");\n"
                "\t\treturn;\n"
                "\t}",
                "\tdent = debugfs_create_dir(\"sps\", NULL); /* COS17_R11_W2_SPS_CORE_FIX */\n"
                "\tif (IS_ERR_OR_NULL(dent)) {\n"
                "\t\tpr_err(\"sps:fail to create the folder for debug_fs\\n\");\n"
                "\t\tdent = NULL;\n"
                "\t\treturn;\n"
                "\t}",
            ),
            (
                "cleanup:\n"
                "\tdebugfs_remove_recursive(dent);\n"
                "}",
                "cleanup:\n"
                "\tdebugfs_remove_recursive(dent);\n"
                "\tdent = NULL;\n"
                "}",
            ),
            (
                "exit_err:\n"
                "\tif (!success) {\n"
                "#ifdef CONFIG_SPS_SUPPORT_BAMDMA\n"
                "\t\tsps_device_de_init();\n"
                "#endif\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}",
                "exit_err:\n"
                "\tif (!success) {\n"
                "\t\tsps_device_de_init();\n"
                "#ifdef CONFIG_SPS_SUPPORT_BAMDMA\n"
                "\t\tif (bamdma_props.periph_virt_addr)\n"
                "\t\t\tiounmap(bamdma_props.periph_virt_addr);\n"
                "\t\tif (bamdma_props.virt_addr)\n"
                "\t\t\tiounmap(bamdma_props.virt_addr);\n"
                "#endif\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}",
            ),
            (
                "\tlist_for_each_entry(bam, &sps->bams_q, list) {\n"
                "\t\tif (bam->props.phys_addr == phys_addr) {\n"
                "\t\t\t*handle = (uintptr_t) bam;\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t}",
                "\tmutex_lock(&sps->lock);\n"
                "\tlist_for_each_entry(bam, &sps->bams_q, list) {\n"
                "\t\tif (bam->props.phys_addr == phys_addr) {\n"
                "\t\t\t*handle = (uintptr_t) bam;\n"
                "\t\t\tmutex_unlock(&sps->lock);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&sps->lock);",
            ),
            (
                "\tif (use_offset) {\n"
                "\t\tif ((addr + size) <= sps->pipemem_size)\n"
                "\t\t\tmem_buffer->phys_base = sps->pipemem_phys_base + addr;\n"
                "\t\telse {\n"
                "\t\t\tSPS_ERR(sps,\n"
                "\t\t\t\"sps: requested mem is out of pipe mem range\\n\");\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tif (addr >= sps->pipemem_phys_base &&\n"
                "\t\t\t(addr + size) <= (sps->pipemem_phys_base\n"
                "\t\t\t\t\t\t+ sps->pipemem_size))\n"
                "\t\t\tmem_buffer->phys_base = addr;\n"
                "\t\telse {\n"
                "\t\t\tSPS_ERR(sps,\n"
                "\t\t\t\"sps: requested mem is out of pipe mem range\\n\");\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmem_buffer->base = spsi_get_mem_ptr(mem_buffer->phys_base);\n"
                "\tmem_buffer->size = size;\n"
                "\n"
                "\tmemset(mem_buffer->base, 0, mem_buffer->size);",
                "\tif (use_offset) {\n"
                "\t\tif (addr <= sps->pipemem_size &&\n"
                "\t\t    size <= sps->pipemem_size - addr)\n"
                "\t\t\tmem_buffer->phys_base = sps->pipemem_phys_base + addr;\n"
                "\t\telse {\n"
                "\t\t\tSPS_ERR(sps,\n"
                "\t\t\t\"sps: requested mem is out of pipe mem range\\n\");\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tif (addr >= sps->pipemem_phys_base &&\n"
                "\t\t    (addr - sps->pipemem_phys_base) <= sps->pipemem_size &&\n"
                "\t\t    size <= sps->pipemem_size - (addr - sps->pipemem_phys_base))\n"
                "\t\t\tmem_buffer->phys_base = addr;\n"
                "\t\telse {\n"
                "\t\t\tSPS_ERR(sps,\n"
                "\t\t\t\"sps: requested mem is out of pipe mem range\\n\");\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmem_buffer->base = spsi_get_mem_ptr(mem_buffer->phys_base);\n"
                "\tif (!mem_buffer->base) {\n"
                "\t\tSPS_ERR(sps, \"sps: invalid virtual addr for pipe mem\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\tmem_buffer->size = size;\n"
                "\n"
                "\tmemset(mem_buffer->base, 0, mem_buffer->size);",
            ),
            (
                "\tresult = SPS_ERROR;\n"
                "\t/* Cross-check client with map table */\n"
                "\tif (pipe->connect.mode == SPS_MODE_SRC)",
                "\tresult = SPS_ERROR;\n"
                "\tif (!pipe->map) {\n"
                "\t\tSPS_ERR(sps, \"sps: pipe map is NULL\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\t/* Cross-check client with map table */\n"
                "\tif (pipe->connect.mode == SPS_MODE_SRC)",
            ),
            (
                "\tstruct sps_iovec *iovec;\n"
                "\tint i;",
                "\tstruct sps_iovec *iovec;\n"
                "\tu32 i;",
            ),
            (
                "\t/* Return satellite connect info */\n"
                "\tif (connect == NULL)\n"
                "\t\tgoto exit_err;",
                "\t/* Return satellite connect info */\n"
                "\tif (connect == NULL || pipe->map == NULL) {\n"
                "\t\tresult = SPS_ERROR;\n"
                "\t\tgoto exit_err;\n"
                "\t}",
            ),
            (
                "\tif (result) {\n"
                "\t\t/* COS17_SPS_BAM_ERR_FIX */\n"
                "\t\tif (virt_addr != NULL)\n"
                "\t\t\tiounmap(virt_addr);\n"
                "\t\tkfree(bam);\n"
                "\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\t/* If this BAM is attached to a BAM-DMA, init the BAM-DMA device */\n"
                "#ifdef CONFIG_SPS_SUPPORT_BAMDMA\n"
                "\tif ((bam->props.options & SPS_BAM_OPT_BAMDMA)) {\n"
                "\t\tif (sps_dma_device_init((uintptr_t) bam)) {\n"
                "\t\t\tbam->props.options &= ~SPS_BAM_OPT_BAMDMA;\n"
                "\t\t\tsps_deregister_bam_device((uintptr_t) bam);\n"
                "\t\t\tSPS_ERR(bam, \"sps:Fail to init BAM-DMA BAM: phys %pa\\n\",\n"
                "\t\t\t\t&bam->props.phys_addr);\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}\n"
                "\t}\n"
                "#endif /* CONFIG_SPS_SUPPORT_BAMDMA */",
                "\tif (result) {\n"
                "\t\t/* COS17_SPS_BAM_ERR_FIX */\n"
                "\t\tif (bam != NULL) {\n"
                "\t\t\tipc_log_context_destroy(bam->ipc_log0);\n"
                "\t\t\tipc_log_context_destroy(bam->ipc_log1);\n"
                "\t\t\tipc_log_context_destroy(bam->ipc_log2);\n"
                "\t\t\tipc_log_context_destroy(bam->ipc_log3);\n"
                "\t\t\tipc_log_context_destroy(bam->ipc_log4);\n"
                "\t\t}\n"
                "\t\tif (virt_addr != NULL)\n"
                "\t\t\tiounmap(virt_addr);\n"
                "\t\tkfree(bam);\n"
                "\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\t/* If this BAM is attached to a BAM-DMA, init the BAM-DMA device */\n"
                "#ifdef CONFIG_SPS_SUPPORT_BAMDMA\n"
                "\tif ((bam->props.options & SPS_BAM_OPT_BAMDMA)) {\n"
                "\t\tif (sps_dma_device_init((uintptr_t) bam)) {\n"
                "\t\t\tSPS_ERR(bam, \"sps:Fail to init BAM-DMA BAM: phys %pa\\n\",\n"
                "\t\t\t\t&bam->props.phys_addr);\n"
                "\t\t\tbam->props.options &= ~SPS_BAM_OPT_BAMDMA;\n"
                "\t\t\tsps_deregister_bam_device((uintptr_t) bam);\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}\n"
                "\t}\n"
                "#endif /* CONFIG_SPS_SUPPORT_BAMDMA */",
            ),
            (
                "\tif (dev_handle == 0) {\n"
                "\t\tSPS_ERR(sps, \"sps: device handle should not be 0\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev_handle);\n"
                "\tif (bam == NULL) {\n"
                "\t\tSPS_ERR(sps, \"sps: did not find a BAM for this handle\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tSPS_DBG3(sps, \"sps: SPS deregister BAM: phys %pa\\n\",\n"
                "\t\t\t&bam->props.phys_addr);\n"
                "\n"
                "\tif (bam->props.options & SPS_BAM_HOLD_MEM) {\n"
                "\t\tfor (n = 0; n < BAM_MAX_PIPES; n++)\n"
                "\t\t\tkfree(bam->desc_cache_pointers[n]);\n"
                "\t}\n"
                "\n"
                "\t/* If this BAM is attached to a BAM-DMA, init the BAM-DMA device */\n"
                "#ifdef CONFIG_SPS_SUPPORT_BAMDMA\n"
                "\tif ((bam->props.options & SPS_BAM_OPT_BAMDMA)) {\n"
                "\t\tmutex_lock(&bam->lock);\n"
                "\t\t(void)sps_dma_device_de_init((uintptr_t) bam);\n"
                "\t\tbam->props.options &= ~SPS_BAM_OPT_BAMDMA;\n"
                "\t\tmutex_unlock(&bam->lock);\n"
                "\t}\n"
                "#endif\n"
                "\n"
                "\t/* Remove the BAM from the registration list */\n"
                "\tmutex_lock(&sps->lock);\n"
                "\tlist_del(&bam->list);\n"
                "\tmutex_unlock(&sps->lock);",
                "\tif (dev_handle == 0 || sps == NULL) {\n"
                "\t\tSPS_ERR(sps, \"sps: device handle should not be 0\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\t/* Remove the BAM from the registration list under sps->lock */\n"
                "\tmutex_lock(&sps->lock);\n"
                "\tbam = sps_h2bam(dev_handle);\n"
                "\tif (bam == NULL) {\n"
                "\t\tmutex_unlock(&sps->lock);\n"
                "\t\tSPS_ERR(sps, \"sps: did not find a BAM for this handle\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\tlist_del(&bam->list);\n"
                "\tmutex_unlock(&sps->lock);\n"
                "\n"
                "\tSPS_DBG3(sps, \"sps: SPS deregister BAM: phys %pa\\n\",\n"
                "\t\t\t&bam->props.phys_addr);\n"
                "\n"
                "\t/* If this BAM is attached to a BAM-DMA, init the BAM-DMA device */\n"
                "#ifdef CONFIG_SPS_SUPPORT_BAMDMA\n"
                "\tif ((bam->props.options & SPS_BAM_OPT_BAMDMA)) {\n"
                "\t\tmutex_lock(&bam->lock);\n"
                "\t\t(void)sps_dma_device_de_init((uintptr_t) bam);\n"
                "\t\tbam->props.options &= ~SPS_BAM_OPT_BAMDMA;\n"
                "\t\tmutex_unlock(&bam->lock);\n"
                "\t}\n"
                "#endif\n"
                "\n"
                "\tif (bam->props.options & SPS_BAM_HOLD_MEM) {\n"
                "\t\tfor (n = 0; n < BAM_MAX_PIPES; n++) {\n"
                "\t\t\tkfree(bam->desc_cache_pointers[n]);\n"
                "\t\t\tbam->desc_cache_pointers[n] = NULL;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tif (pipe >= BAM_MAX_PIPES) {\n"
                "\t\tSPS_ERR(sps, \"sps: pipe index is invalid\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM is not found by handle\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tSPS_DBG2(bam, \"sps: BAM: %pa; pipe index:%d\\n\", BAM_ID(bam), pipe);\n"
                "\n"
                "\tbam_pipe_reset(&bam->base, pipe);",
                "\tif (sps == NULL || !sps->is_ready)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\n"
                "\tif (pipe >= BAM_MAX_PIPES) {\n"
                "\t\tSPS_ERR(sps, \"sps: pipe index is invalid\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL || pipe >= bam->props.num_pipes) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM or pipe is invalid\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tSPS_DBG2(bam, \"sps: BAM: %pa; pipe index:%d\\n\", BAM_ID(bam), pipe);\n"
                "\n"
                "\tbam_pipe_reset(&bam->base, pipe);",
            ),
            (
                "\tif (pipe >= BAM_MAX_PIPES) {\n"
                "\t\tSPS_ERR(sps, \"sps: pipe index is invalid\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM is not found by handle\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tSPS_DBG(bam, \"sps: BAM: %pa; pipe index:%d\\n\", BAM_ID(bam), pipe);\n"
                "\n"
                "\tbam_disable_pipe(&bam->base, pipe);",
                "\tif (sps == NULL || !sps->is_ready)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\n"
                "\tif (pipe >= BAM_MAX_PIPES) {\n"
                "\t\tSPS_ERR(sps, \"sps: pipe index is invalid\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL || pipe >= bam->props.num_pipes) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM or pipe is invalid\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tSPS_DBG(bam, \"sps: BAM: %pa; pipe index:%d\\n\", BAM_ID(bam), pipe);\n"
                "\n"
                "\tbam_disable_pipe(&bam->base, pipe);",
            ),
            (
                "\tif (!pending) {\n"
                "\t\tSPS_ERR(sps, \"sps: input flag is NULL\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL) {\n"
                "\t\tSPS_ERR(sps, \"sps: :BAM is not found by handle\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}",
                "\tif (sps == NULL || !sps->is_ready)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\n"
                "\tif (!pending) {\n"
                "\t\tSPS_ERR(sps, \"sps: input flag is NULL\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL || pipe >= bam->props.num_pipes) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM or pipe is invalid\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}",
            ),
            (
                "\tif (!dev) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM handle is NULL\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM is not found by handle\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tSPS_DBG1(bam, \"sps: BAM: %pa\\n\", BAM_ID(bam));",
                "\tif (sps == NULL || !sps->is_ready)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\n"
                "\tif (!dev) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM handle is NULL\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM is not found by handle\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tSPS_DBG1(bam, \"sps: BAM: %pa\\n\", BAM_ID(bam));",
            ),
            (
                "\tif (!dev) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM handle is NULL\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM is not found by handle\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\t*base = bam->props.phys_addr;\n"
                "\t*size = bam->props.virt_size;",
                "\tif (sps == NULL || !sps->is_ready)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\n"
                "\tif (!dev || !base || !size) {\n"
                "\t\tSPS_ERR(sps, \"sps: invalid get_bam_addr arguments\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM is not found by handle\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\t*base = bam->props.phys_addr;\n"
                "\t*size = bam->props.virt_size;",
            ),
            (
                "\tif (pipe_index >= BAM_MAX_PIPES) {\n"
                "\t\tSPS_ERR(sps, \"sps: pipe index is invalid\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM is not found by handle\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}",
                "\tif (sps == NULL || !sps->is_ready)\n"
                "\t\treturn -EPROBE_DEFER;\n"
                "\n"
                "\tif (pipe_index >= BAM_MAX_PIPES) {\n"
                "\t\tSPS_ERR(sps, \"sps: pipe index is invalid\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tbam = sps_h2bam(dev);\n"
                "\tif (bam == NULL || pipe_index >= bam->props.num_pipes) {\n"
                "\t\tSPS_ERR(sps, \"sps: BAM or pipe is invalid\\n\");\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}",
            ),
            (
                "\t/* Create Device */\n"
                "\tsps->dev_class = class_create(THIS_MODULE, SPS_DRV_NAME);\n"
                "\n"
                "\tret = alloc_chrdev_region(&sps->dev_num, 0, 1, SPS_DRV_NAME);\n"
                "\tif (ret) {\n"
                "\t\tSPS_ERR(sps, \"sps: alloc_chrdev_region err\\n\");\n"
                "\t\tgoto alloc_chrdev_region_err;\n"
                "\t}\n"
                "\n"
                "\tsps->dev = device_create(sps->dev_class, NULL, sps->dev_num, sps,\n"
                "\t\t\t\tSPS_DRV_NAME);\n"
                "\tif (IS_ERR(sps->dev)) {\n"
                "\t\tSPS_ERR(sps, \"sps: device_create err\\n\");\n"
                "\t\tgoto device_create_err;\n"
                "\t}",
                "\t/* Create Device */\n"
                "\tsps->dev_class = class_create(THIS_MODULE, SPS_DRV_NAME);\n"
                "\tif (IS_ERR(sps->dev_class)) {\n"
                "\t\tret = PTR_ERR(sps->dev_class);\n"
                "\t\tsps->dev_class = NULL;\n"
                "\t\tSPS_ERR(sps, \"sps: class_create err %d\\n\", ret);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tret = alloc_chrdev_region(&sps->dev_num, 0, 1, SPS_DRV_NAME);\n"
                "\tif (ret) {\n"
                "\t\tSPS_ERR(sps, \"sps: alloc_chrdev_region err\\n\");\n"
                "\t\tgoto alloc_chrdev_region_err;\n"
                "\t}\n"
                "\n"
                "\tsps->dev = device_create(sps->dev_class, NULL, sps->dev_num, sps,\n"
                "\t\t\t\tSPS_DRV_NAME);\n"
                "\tif (IS_ERR(sps->dev)) {\n"
                "\t\tret = PTR_ERR(sps->dev);\n"
                "\t\tsps->dev = NULL;\n"
                "\t\tSPS_ERR(sps, \"sps: device_create err\\n\");\n"
                "\t\tgoto device_create_err;\n"
                "\t}",
            ),
            (
                "\tsps = kzalloc(sizeof(*sps), GFP_KERNEL);\n"
                "\tif (sps == NULL)\n"
                "\t\treturn -ENOMEM;",
                "\tsps = kzalloc(sizeof(*sps), GFP_KERNEL);\n"
                "\tif (sps == NULL) {\n"
                "#ifdef CONFIG_DEBUG_FS\n"
                "\t\tsps_debugfs_exit();\n"
                "#endif\n"
                "\t\treturn -ENOMEM;\n"
                "\t}",
            ),
            (
                "\tret = platform_driver_register(&msm_sps_driver);\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "/**\n"
                " * Module Exit.\n"
                " */\n"
                "static void __exit sps_exit(void)\n"
                "{\n"
                "\tpr_debug(\"sps:%s\\n\", __func__);\n"
                "\n"
                "\tplatform_driver_unregister(&msm_sps_driver);\n"
                "\n"
                "\tkfree(sps);\n"
                "\tsps = NULL;",
                "\tret = platform_driver_register(&msm_sps_driver);\n"
                "\tif (ret) {\n"
                "\t\tipc_log_context_destroy(sps->ipc_log0);\n"
                "\t\tipc_log_context_destroy(sps->ipc_log1);\n"
                "\t\tipc_log_context_destroy(sps->ipc_log2);\n"
                "\t\tipc_log_context_destroy(sps->ipc_log3);\n"
                "\t\tipc_log_context_destroy(sps->ipc_log4);\n"
                "\t\tkfree(sps);\n"
                "\t\tsps = NULL;\n"
                "#ifdef CONFIG_DEBUG_FS\n"
                "\t\tsps_debugfs_exit();\n"
                "#endif\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "/**\n"
                " * Module Exit.\n"
                " */\n"
                "static void __exit sps_exit(void)\n"
                "{\n"
                "\tpr_debug(\"sps:%s\\n\", __func__);\n"
                "\n"
                "\tplatform_driver_unregister(&msm_sps_driver);\n"
                "\n"
                "\tif (sps) {\n"
                "\t\tipc_log_context_destroy(sps->ipc_log0);\n"
                "\t\tipc_log_context_destroy(sps->ipc_log1);\n"
                "\t\tipc_log_context_destroy(sps->ipc_log2);\n"
                "\t\tipc_log_context_destroy(sps->ipc_log3);\n"
                "\t\tipc_log_context_destroy(sps->ipc_log4);\n"
                "\t\tkfree(sps);\n"
                "\t\tsps = NULL;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 21. drivers/platform/msm/sps/sps_bam.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/sps/sps_bam.c",
        "/* COS17_R11_W2_SPS_BAM_FIX */",
        "sps_bam.c enable IRQ unwind, num_pipes/event/desc_cache overflow & ksize, transfer/EOT/ZLT/timer bounds",
        [
            (
                "\tu32 num_pipes;\n"
                "\tu32 irq_mask;\n"
                "\tint result = 0;\n"
                "\tint rc;\n"
                "\tint MTIenabled;",
                "\tu32 num_pipes; /* COS17_R11_W2_SPS_BAM_FIX */\n"
                "\tu32 irq_mask;\n"
                "\tbool irq_req = false;\n"
                "\tbool irq_wake = false;\n"
                "\tint result = 0;\n"
                "\tint rc;\n"
                "\tint MTIenabled;",
            ),
            (
                "\t\tif (result) {\n"
                "\t\t\tSPS_ERR(dev, \"sps:Failed to enable BAM %pa IRQ %d\\n\",\n"
                "\t\t\t\tBAM_ID(dev), dev->props.irq);\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* Enable the BAM interrupt */\n"
                "\t\tirq_mask = BAM_IRQ_ALL;\n"
                "\t\tdev->state |= BAM_STATE_IRQ;\n"
                "\n"
                "\t\t/* Register BAM IRQ for apps wakeup */\n"
                "\t\tif (dev->props.options & SPS_BAM_OPT_IRQ_WAKEUP) {\n"
                "\t\t\tresult = enable_irq_wake(dev->props.irq);\n"
                "\n"
                "\t\t\tif (result) {\n"
                "\t\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\t\"sps:Fail to enable wakeup irq for BAM %pa IRQ %d\\n\",\n"
                "\t\t\t\t\tBAM_ID(dev), dev->props.irq);\n"
                "\t\t\t\treturn SPS_ERROR;\n"
                "\t\t\t}\n"
                "\t\t\tSPS_DBG3(dev,\n"
                "\t\t\t\t\"sps:Enable wakeup irq for BAM %pa IRQ %d\\n\",\n"
                "\t\t\t\tBAM_ID(dev), dev->props.irq);\n"
                "\t\t}",
                "\t\tif (result) {\n"
                "\t\t\tSPS_ERR(dev, \"sps:Failed to enable BAM %pa IRQ %d\\n\",\n"
                "\t\t\t\tBAM_ID(dev), dev->props.irq);\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}\n"
                "\t\tirq_req = (dev->props.irq > 0);\n"
                "\n"
                "\t\t/* Enable the BAM interrupt */\n"
                "\t\tirq_mask = BAM_IRQ_ALL;\n"
                "\t\tdev->state |= BAM_STATE_IRQ;\n"
                "\n"
                "\t\t/* Register BAM IRQ for apps wakeup */\n"
                "\t\tif (dev->props.options & SPS_BAM_OPT_IRQ_WAKEUP) {\n"
                "\t\t\tresult = enable_irq_wake(dev->props.irq);\n"
                "\n"
                "\t\t\tif (result) {\n"
                "\t\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\t\"sps:Fail to enable wakeup irq for BAM %pa IRQ %d\\n\",\n"
                "\t\t\t\t\tBAM_ID(dev), dev->props.irq);\n"
                "\t\t\t\tgoto err_enable;\n"
                "\t\t\t}\n"
                "\t\t\tirq_wake = true;\n"
                "\t\t\tSPS_DBG3(dev,\n"
                "\t\t\t\t\"sps:Enable wakeup irq for BAM %pa IRQ %d\\n\",\n"
                "\t\t\t\tBAM_ID(dev), dev->props.irq);\n"
                "\t\t}",
            ),
            (
                "\tif (rc) {\n"
                "\t\tSPS_ERR(dev, \"sps:Fail to init BAM %pa IRQ %d\\n\",\n"
                "\t\t\tBAM_ID(dev), dev->props.irq);\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}",
                "\tif (rc) {\n"
                "\t\tSPS_ERR(dev, \"sps:Fail to init BAM %pa IRQ %d\\n\",\n"
                "\t\t\tBAM_ID(dev), dev->props.irq);\n"
                "\t\tgoto err_enable;\n"
                "\t}",
            ),
            (
                "\t\tSPS_ERR(dev,\n"
                "\t\t\t\"sps: EE for satellite BAM must be set to non-zero\\n\");\n"
                "\t\treturn SPS_ERROR;",
                "\t\tSPS_ERR(dev,\n"
                "\t\t\t\"sps: EE for satellite BAM must be set to non-zero\\n\");\n"
                "\t\tgoto err_enable;",
            ),
            (
                "\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\"sps:MTI destination address not specified for BAM %pa\\n\",\n"
                "\t\t\t\tBAM_ID(dev));\n"
                "\t\t\treturn SPS_ERROR;",
                "\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\"sps:MTI destination address not specified for BAM %pa\\n\",\n"
                "\t\t\t\tBAM_ID(dev));\n"
                "\t\t\tgoto err_enable;",
            ),
            (
                "\tif (num_pipes) {\n"
                "\t\tdev->props.num_pipes = num_pipes;\n"
                "\t\tSPS_DBG3(dev,\n"
                "\t\t\t\"sps:BAM %pa number of pipes reported by hw: %d\\n\",\n"
                "\t\t\t\t BAM_ID(dev), dev->props.num_pipes);\n"
                "\t}",
                "\tif (num_pipes) {\n"
                "\t\tif (num_pipes > BAM_MAX_PIPES) {\n"
                "\t\t\tSPS_ERR(dev, \"sps:BAM %pa invalid hw pipes: %u\\n\",\n"
                "\t\t\t\tBAM_ID(dev), num_pipes);\n"
                "\t\t\tgoto err_enable;\n"
                "\t\t}\n"
                "\t\tdev->props.num_pipes = num_pipes;\n"
                "\t\tSPS_DBG3(dev,\n"
                "\t\t\t\"sps:BAM %pa number of pipes reported by hw: %d\\n\",\n"
                "\t\t\t\t BAM_ID(dev), dev->props.num_pipes);\n"
                "\t} else if (dev->props.num_pipes > BAM_MAX_PIPES) {\n"
                "\t\tSPS_ERR(dev, \"sps:BAM %pa invalid configured pipes: %u\\n\",\n"
                "\t\t\tBAM_ID(dev), dev->props.num_pipes);\n"
                "\t\tgoto err_enable;\n"
                "\t}",
            ),
            (
                "\t\tSPS_ERR(dev, \"sps:Invalid EE BAM %pa: %d\\n\", BAM_ID(dev),\n"
                "\t\t\t\tdev->props.ee);\n"
                "\t\treturn SPS_ERROR;",
                "\t\tSPS_ERR(dev, \"sps:Invalid EE BAM %pa: %d\\n\", BAM_ID(dev),\n"
                "\t\t\t\tdev->props.ee);\n"
                "\t\tgoto err_enable;",
            ),
            (
                "\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\"sps:EE config table is not specified for BAM %pa\\n\",\n"
                "\t\t\t\tBAM_ID(dev));\n"
                "\t\t\treturn SPS_ERROR;",
                "\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\"sps:EE config table is not specified for BAM %pa\\n\",\n"
                "\t\t\t\tBAM_ID(dev));\n"
                "\t\t\tgoto err_enable;",
            ),
            (
                "\t\t\t\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\t\t\t\"sps:Overlapping pipe assignments for BAM %pa: EEs %d and %d\\n\",\n"
                "\t\t\t\t\t\t\tBAM_ID(dev), n, i);\n"
                "\t\t\t\t\t\treturn SPS_ERROR;",
                "\t\t\t\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\t\t\t\"sps:Overlapping pipe assignments for BAM %pa: EEs %d and %d\\n\",\n"
                "\t\t\t\t\t\t\tBAM_ID(dev), n, i);\n"
                "\t\t\t\t\t\tgoto err_enable;",
            ),
            (
                "\t\tSPS_DBG3(dev,\n"
                "\t\t\t\"sps:BAM %pa (va:0x%pK) enabled: ver:0x%x, number of pipes:%d\\n\",\n"
                "\t\t\tBAM_ID(dev), dev->base, dev->version,\n"
                "\t\t\tdev->props.num_pipes);\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "\t\tSPS_DBG3(dev,\n"
                "\t\t\t\"sps:BAM %pa (va:0x%pK) enabled: ver:0x%x, number of pipes:%d\\n\",\n"
                "\t\t\tBAM_ID(dev), dev->base, dev->version,\n"
                "\t\t\tdev->props.num_pipes);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "err_enable:\n"
                "\tif (irq_wake)\n"
                "\t\tdisable_irq_wake(dev->props.irq);\n"
                "\tif (irq_req)\n"
                "\t\tfree_irq(dev->props.irq, dev);\n"
                "\tdev->state &= ~(BAM_STATE_IRQ | BAM_STATE_MTI);\n"
                "\treturn SPS_ERROR;\n"
                "}",
            ),
            (
                "void sps_bam_pipe_free(struct sps_bam *dev, u32 pipe_index)\n"
                "{\n"
                "\tstruct sps_pipe *pipe;\n"
                "\n"
                "\tif (pipe_index >= dev->props.num_pipes) {",
                "void sps_bam_pipe_free(struct sps_bam *dev, u32 pipe_index)\n"
                "{\n"
                "\tstruct sps_pipe *pipe;\n"
                "\n"
                "\tif (pipe_index >= dev->props.num_pipes || pipe_index >= BAM_MAX_PIPES) {",
            ),
            (
                "\tif (pipe_index >= dev->props.num_pipes) {\n"
                "\t\tSPS_ERR(dev, \"sps:Invalid BAM %pa pipe: %d\\n\", BAM_ID(dev),\n"
                "\t\t\t\tpipe_index);\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\thw_params.event_threshold = (u16) map_pipe->event_threshold;",
                "\tif (pipe_index >= dev->props.num_pipes || pipe_index >= BAM_MAX_PIPES) {\n"
                "\t\tSPS_ERR(dev, \"sps:Invalid BAM %pa pipe: %d\\n\", BAM_ID(dev),\n"
                "\t\t\t\tpipe_index);\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\thw_params.event_threshold = (u16) map_pipe->event_threshold;",
            ),
            (
                "\tif (pipe_index >= dev->props.num_pipes) {\n"
                "\t\tSPS_ERR(dev, \"sps:Invalid BAM %pa pipe: %d\\n\", BAM_ID(dev),\n"
                "\t\t\t\tpipe_index);\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\t/* Deallocate and reset the BAM pipe */",
                "\tif (pipe_index >= dev->props.num_pipes || pipe_index >= BAM_MAX_PIPES) {\n"
                "\t\tSPS_ERR(dev, \"sps:Invalid BAM %pa pipe: %d\\n\", BAM_ID(dev),\n"
                "\t\t\t\tpipe_index);\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\t/* Deallocate and reset the BAM pipe */",
            ),
            (
                "\tif (!no_queue && pipe->sys.desc_cache == NULL && pipe->num_descs > 0\n"
                "\t    && (pipe->state & BAM_STATE_BAM2BAM) == 0) {\n"
                "\t\t/* Allocate both descriptor cache and user pointer array */\n"
                "\t\tsize = pipe->num_descs * sizeof(void *);\n"
                "\n"
                "\t\tif (pipe->desc_size + size <= PAGE_SIZE) {\n"
                "\t\t\tif ((dev->props.options &\n"
                "\t\t\t\t\t\tSPS_BAM_HOLD_MEM)) {\n"
                "\t\t\t\tif (dev->desc_cache_pointers[pipe_index]) {\n"
                "\t\t\t\t\tpipe->sys.desc_cache =\n"
                "\t\t\t\t\t\tdev->desc_cache_pointers\n"
                "\t\t\t\t\t\t\t[pipe_index];\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\tpipe->sys.desc_cache =\n"
                "\t\t\t\t\t\tkzalloc(pipe->desc_size + size,\n"
                "\t\t\t\t\t\t\t\tGFP_KERNEL);\n"
                "\t\t\t\t\tdev->desc_cache_pointers[pipe_index] =\n"
                "\t\t\t\t\t\t\tpipe->sys.desc_cache;\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tpipe->sys.desc_cache =\n"
                "\t\t\t\t\t\tkzalloc(pipe->desc_size + size,\n"
                "\t\t\t\t\t\t\tGFP_KERNEL);\n"
                "\t\t\t}\n"
                "\t\t\tif (pipe->sys.desc_cache == NULL) {\n"
                "\t\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\t\"sps:No memory for pipe%d of BAM %pa\\n\",\n"
                "\t\t\t\t\t\tpipe_index, BAM_ID(dev));\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tpipe->sys.desc_cache =\n"
                "\t\t\t\tvzalloc(pipe->desc_size + size);\n"
                "\n"
                "\t\t\tif (pipe->sys.desc_cache == NULL) {\n"
                "\t\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\t\"sps:No memory for pipe %d of BAM %pa\\n\",\n"
                "\t\t\t\t\tpipe_index, BAM_ID(dev));\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t}",
                "\tif (!no_queue && pipe->sys.desc_cache == NULL && pipe->num_descs > 0\n"
                "\t    && (pipe->state & BAM_STATE_BAM2BAM) == 0) {\n"
                "\t\tu32 desc_cache_size;\n"
                "\n"
                "\t\t/* Allocate both descriptor cache and user pointer array */\n"
                "\t\tif (check_mul_overflow(pipe->num_descs, (u32)sizeof(void *),\n"
                "\t\t\t\t       &size) ||\n"
                "\t\t    check_add_overflow(pipe->desc_size, size,\n"
                "\t\t\t\t       &desc_cache_size))\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\tif (desc_cache_size <= PAGE_SIZE) {\n"
                "\t\t\tif ((dev->props.options &\n"
                "\t\t\t\t\t\tSPS_BAM_HOLD_MEM)) {\n"
                "\t\t\t\tif (dev->desc_cache_pointers[pipe_index] &&\n"
                "\t\t\t\t    ksize(dev->desc_cache_pointers[pipe_index]) >=\n"
                "\t\t\t\t    desc_cache_size) {\n"
                "\t\t\t\t\tpipe->sys.desc_cache =\n"
                "\t\t\t\t\t\tdev->desc_cache_pointers\n"
                "\t\t\t\t\t\t\t[pipe_index];\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\tkfree(dev->desc_cache_pointers[pipe_index]);\n"
                "\t\t\t\t\tpipe->sys.desc_cache =\n"
                "\t\t\t\t\t\tkzalloc(desc_cache_size,\n"
                "\t\t\t\t\t\t\t\tGFP_KERNEL);\n"
                "\t\t\t\t\tdev->desc_cache_pointers[pipe_index] =\n"
                "\t\t\t\t\t\t\tpipe->sys.desc_cache;\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tpipe->sys.desc_cache =\n"
                "\t\t\t\t\t\tkzalloc(desc_cache_size,\n"
                "\t\t\t\t\t\t\tGFP_KERNEL);\n"
                "\t\t\t}\n"
                "\t\t\tif (pipe->sys.desc_cache == NULL) {\n"
                "\t\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\t\"sps:No memory for pipe%d of BAM %pa\\n\",\n"
                "\t\t\t\t\t\tpipe_index, BAM_ID(dev));\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tpipe->sys.desc_cache =\n"
                "\t\t\t\tvzalloc(desc_cache_size);\n"
                "\n"
                "\t\t\tif (pipe->sys.desc_cache == NULL) {\n"
                "\t\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\t\"sps:No memory for pipe %d of BAM %pa\\n\",\n"
                "\t\t\t\t\tpipe_index, BAM_ID(dev));\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t}",
            ),
            (
                "\t\tindex = SPS_EVENT_INDEX(opt_event_table[n].event_id);\n"
                "\t\tif (index < 0)\n"
                "\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\"sps:Negative event index: BAM %pa pipe %d mode %d\\n\",\n"
                "\t\t\t\tBAM_ID(dev), pipe_index, reg->mode);",
                "\t\tindex = SPS_EVENT_INDEX(opt_event_table[n].event_id);\n"
                "\t\tif (index < 0 || index >= SPS_EVENT_INDEX(SPS_EVENT_MAX))\n"
                "\t\t\tSPS_ERR(dev,\n"
                "\t\t\t\t\"sps:Invalid event index: BAM %pa pipe %d mode %d\\n\",\n"
                "\t\t\t\tBAM_ID(dev), pipe_index, reg->mode);",
            ),
            (
                "\t/* Determine if descriptor can be queued */\n"
                "\tnext_write = pipe->sys.desc_offset + sizeof(struct sps_iovec);",
                "\tif (!pipe->sys.desc_buf || pipe->desc_size < sizeof(struct sps_iovec) ||\n"
                "\t    (!pipe->sys.no_queue && (!pipe->sys.desc_cache || !pipe->sys.user_ptrs)))\n"
                "\t\treturn SPS_ERROR;\n"
                "\n"
                "\t/* Determine if descriptor can be queued */\n"
                "\tnext_write = pipe->sys.desc_offset + sizeof(struct sps_iovec);",
            ),
            (
                "\tif (transfer->iovec_count == 0) {\n"
                "\t\tSPS_ERR(dev, \"sps:iovec count zero: BAM %pa pipe %d\\n\",\n"
                "\t\t\tBAM_ID(dev), pipe_index);\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tif (!pipe->sys.ack_xfers && pipe->polled) {\n"
                "\t\tsps_bam_pipe_get_unused_desc_num(dev, pipe_index,\n"
                "\t\t\t\t\t&count);\n"
                "\t\tcount = pipe->desc_size / sizeof(struct sps_iovec) - count - 1;\n"
                "\t} else\n"
                "\t\tsps_bam_get_free_count(dev, pipe_index, &count);",
                "\tif (!transfer || !transfer->iovec || transfer->iovec_count == 0 ||\n"
                "\t    !BAM_PIPE_IS_ASSIGNED(pipe) || pipe->desc_size < sizeof(struct sps_iovec)) {\n"
                "\t\tSPS_ERR(dev, \"sps:iovec count zero: BAM %pa pipe %d\\n\",\n"
                "\t\t\tBAM_ID(dev), pipe_index);\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tif (!pipe->sys.ack_xfers && pipe->polled) {\n"
                "\t\tu32 num_descs = pipe->desc_size / sizeof(struct sps_iovec);\n"
                "\n"
                "\t\tif (sps_bam_pipe_get_unused_desc_num(dev, pipe_index, &count))\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\tif (count + 1 >= num_descs || count == U32_MAX)\n"
                "\t\t\tcount = 0;\n"
                "\t\telse\n"
                "\t\t\tcount = num_descs - count - 1;\n"
                "\t} else\n"
                "\t\tsps_bam_get_free_count(dev, pipe_index, &count);",
            ),
            (
                "int sps_bam_pipe_inject_zlt(struct sps_bam *dev, u32 pipe_index)\n"
                "{\n"
                "\tstruct sps_pipe *pipe = dev->pipes[pipe_index];\n"
                "\tstruct sps_iovec *desc;\n"
                "\tu32 read_p, write_p, next_write;",
                "int sps_bam_pipe_inject_zlt(struct sps_bam *dev, u32 pipe_index)\n"
                "{\n"
                "\tstruct sps_pipe *pipe;\n"
                "\tstruct sps_iovec *desc;\n"
                "\tu32 read_p, write_p, next_write;\n"
                "\n"
                "\tif (pipe_index >= dev->props.num_pipes || pipe_index >= BAM_MAX_PIPES)\n"
                "\t\treturn SPS_ERROR;\n"
                "\tpipe = dev->pipes[pipe_index];\n"
                "\tif (!BAM_PIPE_IS_ASSIGNED(pipe) || !pipe->connect.desc.base ||\n"
                "\t    pipe->desc_size < sizeof(struct sps_iovec))\n"
                "\t\treturn SPS_ERROR;",
            ),
            (
                "\tdesc = (struct sps_iovec *) (pipe->connect.desc.base + write_p);",
                "\tif (write_p >= pipe->desc_size || (write_p % sizeof(struct sps_iovec)))\n"
                "\t\treturn SPS_ERROR;\n"
                "\n"
                "\tdesc = (struct sps_iovec *) (pipe->connect.desc.base + write_p);",
            ),
            (
                "\tpipe->sys.handler_eot = true;\n"
                "\n"
                "\t/* Get offset of last descriptor completed by the pipe */\n"
                "\tend_offset = bam_pipe_get_desc_read_offset(&dev->base, pipe_index);",
                "\tpipe->sys.handler_eot = true;\n"
                "\n"
                "\tif (!pipe->sys.desc_buf || pipe->desc_size < sizeof(struct sps_iovec) ||\n"
                "\t    (!pipe->sys.no_queue && (!pipe->sys.desc_cache || !pipe->sys.user_ptrs))) {\n"
                "\t\tpipe->sys.handler_eot = false;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* Get offset of last descriptor completed by the pipe */\n"
                "\tend_offset = bam_pipe_get_desc_read_offset(&dev->base, pipe_index);\n"
                "\tif (end_offset >= pipe->desc_size ||\n"
                "\t    (end_offset % sizeof(struct sps_iovec))) {\n"
                "\t\tpipe->sys.handler_eot = false;\n"
                "\t\treturn;\n"
                "\t}",
            ),
            (
                "\t/* Fetch next descriptor */\n"
                "\tdesc = (struct sps_iovec *) (pipe->sys.desc_buf +\n"
                "\t\t\t\t     pipe->sys.acked_offset);",
                "\tif (!pipe->sys.desc_buf || pipe->desc_size < sizeof(struct sps_iovec) ||\n"
                "\t    pipe->sys.acked_offset >= pipe->desc_size)\n"
                "\t\treturn SPS_ERROR;\n"
                "\n"
                "\t/* Fetch next descriptor */\n"
                "\tdesc = (struct sps_iovec *) (pipe->sys.desc_buf +\n"
                "\t\t\t\t     pipe->sys.acked_offset);",
            ),
            (
                "\t/* Determine descriptor FIFO state */\n"
                "\tnext_write = pipe->sys.desc_offset + sizeof(struct sps_iovec);",
                "\tif (pipe->desc_size < sizeof(struct sps_iovec)) {\n"
                "\t\t*count = 0;\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\t/* Determine descriptor FIFO state */\n"
                "\tnext_write = pipe->sys.desc_offset + sizeof(struct sps_iovec);",
            ),
            (
                "int sps_bam_set_satellite(struct sps_bam *dev, u32 pipe_index)\n"
                "{\n"
                "\tstruct sps_pipe *pipe = dev->pipes[pipe_index];",
                "int sps_bam_set_satellite(struct sps_bam *dev, u32 pipe_index)\n"
                "{\n"
                "\tstruct sps_pipe *pipe;\n"
                "\n"
                "\tif (pipe_index >= dev->props.num_pipes || pipe_index >= BAM_MAX_PIPES)\n"
                "\t\treturn SPS_ERROR;\n"
                "\tpipe = dev->pipes[pipe_index];\n"
                "\tif (!BAM_PIPE_IS_ASSIGNED(pipe))\n"
                "\t\treturn SPS_ERROR;",
            ),
            (
                "\t/* Is this pipe locally controlled? */\n"
                "\tif ((dev->pipe_active_mask & (1UL << pipe_index)) == 0) {\n"
                "\t\tSPS_ERR(dev, \"sps:BAM %pa pipe %d not local and active\\n\",\n"
                "\t\t\tBAM_ID(dev), pipe_index);\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\t/* Perform the timer operation */",
                "\tif (pipe_index >= dev->props.num_pipes || pipe_index >= BAM_MAX_PIPES ||\n"
                "\t    !timer_ctrl)\n"
                "\t\treturn SPS_ERROR;\n"
                "\n"
                "\t/* Is this pipe locally controlled? */\n"
                "\tif ((dev->pipe_active_mask & (1UL << pipe_index)) == 0) {\n"
                "\t\tSPS_ERR(dev, \"sps:BAM %pa pipe %d not local and active\\n\",\n"
                "\t\t\tBAM_ID(dev), pipe_index);\n"
                "\t\treturn SPS_ERROR;\n"
                "\t}\n"
                "\n"
                "\t/* Perform the timer operation */",
            ),
            (
                "\tstruct sps_pipe *pipe = dev->pipes[pipe_index];\n"
                "\n"
                "\tif (pipe == NULL)\n"
                "\t\treturn SPS_ERROR;\n"
                "\n"
                "\tfifo_size = pipe->desc_size;",
                "\tstruct sps_pipe *pipe;\n"
                "\n"
                "\tif (pipe_index >= dev->props.num_pipes || pipe_index >= BAM_MAX_PIPES)\n"
                "\t\treturn SPS_ERROR;\n"
                "\tpipe = dev->pipes[pipe_index];\n"
                "\tif (!BAM_PIPE_IS_ASSIGNED(pipe) || !pipe->desc_size)\n"
                "\t\treturn SPS_ERROR;\n"
                "\n"
                "\tfifo_size = pipe->desc_size;",
            ),
            (
                "\tif (sw_offset <= peer_offset)\n"
                "\t\t*desc_num = (peer_offset - sw_offset) / desc_size;\n"
                "\telse\n"
                "\t\t*desc_num = (peer_offset + fifo_size - sw_offset) / desc_size;",
                "\tif (sw_offset >= fifo_size || peer_offset >= fifo_size)\n"
                "\t\treturn SPS_ERROR;\n"
                "\n"
                "\tif (sw_offset <= peer_offset)\n"
                "\t\t*desc_num = (peer_offset - sw_offset) / desc_size;\n"
                "\telse\n"
                "\t\t*desc_num = (peer_offset + fifo_size - sw_offset) / desc_size;",
            ),
        ],
    )

    # =========================================================================
    # 22. drivers/platform/msm/sps/sps_dma.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/sps/sps_dma.c",
        "/* COS17_R11_W2_SPS_DMA_FIX */",
        "sps_dma.c num_pipes DMA_MAX_PIPES guard, iounmap state clear, BAM limit leak, and NULL bam guard",
        [
            (
                "\tdev->num_pipes = dev->bam->props.num_pipes;\n"
                "\n"
                "\tresult = 0;\n"
                "exit_err:\n"
                "\tif (result) {\n"
                "\t\tif (dev != NULL) {\n"
                "\t\t\tif (dev->virtual_mapped)\n"
                "\t\t\t\tiounmap(dev->virt_addr);\n"
                "\n"
                "\t\t\tdev->bam = NULL;\n"
                "\t\t}\n"
                "\t}",
                "\tif (dev->bam->props.num_pipes > DMA_MAX_PIPES) { /* COS17_R11_W2_SPS_DMA_FIX */\n"
                "\t\tSPS_ERR(sps, \"sps:BAM-DMA: invalid num_pipes: %u\\n\",\n"
                "\t\t\tdev->bam->props.num_pipes);\n"
                "\t\tgoto exit_err;\n"
                "\t}\n"
                "\tdev->num_pipes = dev->bam->props.num_pipes;\n"
                "\n"
                "\tresult = 0;\n"
                "exit_err:\n"
                "\tif (result) {\n"
                "\t\tif (dev != NULL) {\n"
                "\t\t\tif (dev->virtual_mapped) {\n"
                "\t\t\t\tiounmap(dev->virt_addr);\n"
                "\t\t\t\tdev->virt_addr = NULL;\n"
                "\t\t\t\tdev->virtual_mapped = false;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tdev->bam = NULL;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tif (dev->virtual_mapped)\n"
                "\t\tiounmap(dev->virt_addr);\n"
                "\n"
                "exit_err:",
                "\tif (dev->virtual_mapped) {\n"
                "\t\tiounmap(dev->virt_addr);\n"
                "\t\tdev->virt_addr = NULL;\n"
                "\t\tdev->virtual_mapped = false;\n"
                "\t}\n"
                "\n"
                "exit_err:",
            ),
            (
                "\t\t} else {\n"
                "\t\t\tSPS_ERR(sps, \"sps:BAM-DMA: BAM limit exceeded: %d\\n\",\n"
                "\t\t\t\t\tnum_bams);\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}",
                "\t\t} else {\n"
                "\t\t\tSPS_ERR(sps, \"sps:BAM-DMA: BAM limit exceeded: %d\\n\",\n"
                "\t\t\t\t\tnum_bams);\n"
                "\t\t\tsps_deregister_bam_device(h);\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}",
            ),
            (
                "\tSPS_DBG3(sps, \"sps:%s pipe %d\\n\", __func__, pipe_index);\n"
                "\n"
                "\tmutex_lock(&bam_dma_lock);",
                "\tif (!bam)\n"
                "\t\treturn SPS_ERROR;\n"
                "\n"
                "\tSPS_DBG3(sps, \"sps:%s pipe %d\\n\", __func__, pipe_index);\n"
                "\n"
                "\tmutex_lock(&bam_dma_lock);",
            ),
        ],
    )

    # =========================================================================
    # 23. drivers/platform/msm/sps/sps_map.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/sps/sps_map.c",
        "/* COS17_R11_W2_SPS_MAP_FIX */",
        "sps_map.c NULL connect pointer guard",
        [
            (
                "\t/* Are there any connection mappings? */\n"
                "\tif (sps_maps.num_maps == 0)\n"
                "\t\treturn SPS_ERROR;",
                "\t/* Are there any connection mappings? */\n"
                "\tif (!connect || sps_maps.num_maps == 0) /* COS17_R11_W2_SPS_MAP_FIX */\n"
                "\t\treturn SPS_ERROR;",
            ),
        ],
    )

    # =========================================================================
    # 24. drivers/platform/msm/sps/sps_mem.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/sps/sps_mem.c",
        "/* COS17_R11_W2_SPS_MEM_FIX */",
        "sps_mem.c pool/iomem NULL & range guards plus init/deinit resource leak fixes",
        [
            (
                "\tvirt_addr = gen_pool_alloc(pool, bytes);",
                "\tif (!pool || !iomem_virt) /* COS17_R11_W2_SPS_MEM_FIX */\n"
                "\t\treturn SPS_ADDR_INVALID;\n"
                "\n"
                "\tvirt_addr = gen_pool_alloc(pool, bytes);",
            ),
            (
                "\tiomem_offset = phys_addr - iomem_phys;\n"
                "\tvirt_addr = (uintptr_t) iomem_virt + iomem_offset;\n"
                "\n"
                "\tSPS_DBG3(sps, \"sps:%s.phys=%pa.virt=0x%pK.size=0x%x\\n\",\n"
                "\t\t__func__, &phys_addr, (void *)virt_addr, bytes);\n"
                "\n"
                "\tgen_pool_free(pool, virt_addr, bytes);",
                "\tif (!pool || !iomem_virt || phys_addr < iomem_phys ||\n"
                "\t    phys_addr - iomem_phys >= iomem_size ||\n"
                "\t    bytes > iomem_size - (phys_addr - iomem_phys))\n"
                "\t\treturn;\n"
                "\n"
                "\tiomem_offset = phys_addr - iomem_phys;\n"
                "\tvirt_addr = (uintptr_t) iomem_virt + iomem_offset;\n"
                "\n"
                "\tSPS_DBG3(sps, \"sps:%s.phys=%pa.virt=0x%pK.size=0x%x\\n\",\n"
                "\t\t__func__, &phys_addr, (void *)virt_addr, bytes);\n"
                "\n"
                "\tgen_pool_free(pool, virt_addr, bytes);",
            ),
            (
                "\tif (!pool) {\n"
                "\t\tSPS_ERR(sps, \"sps:%s:Failed to create a new memory pool\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tif ((d_type == 0) || (d_type == 2) || imem) {\n"
                "\t\tres = gen_pool_add(pool, (uintptr_t)iomem_virt,\n"
                "\t\t\t\tiomem_size, nid);\n"
                "\t\tif (res)\n"
                "\t\t\treturn res;\n"
                "\t}",
                "\tif (!pool) {\n"
                "\t\tSPS_ERR(sps, \"sps:%s:Failed to create a new memory pool\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__);\n"
                "\t\tif (iomem_virt) {\n"
                "\t\t\tiounmap(iomem_virt);\n"
                "\t\t\tiomem_virt = NULL;\n"
                "\t\t}\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tif ((d_type == 0) || (d_type == 2) || imem) {\n"
                "\t\tres = gen_pool_add(pool, (uintptr_t)iomem_virt,\n"
                "\t\t\t\tiomem_size, nid);\n"
                "\t\tif (res) {\n"
                "\t\t\tgen_pool_destroy(pool);\n"
                "\t\t\tpool = NULL;\n"
                "\t\t\tiounmap(iomem_virt);\n"
                "\t\t\tiomem_virt = NULL;\n"
                "\t\t\treturn res;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tif (iomem_virt != NULL) {\n"
                "\t\tgen_pool_destroy(pool);\n"
                "\t\tpool = NULL;\n"
                "\t\tiounmap(iomem_virt);\n"
                "\t\tiomem_virt = NULL;\n"
                "\t}",
                "\tif (pool != NULL) {\n"
                "\t\tgen_pool_destroy(pool);\n"
                "\t\tpool = NULL;\n"
                "\t}\n"
                "\tif (iomem_virt != NULL) {\n"
                "\t\tiounmap(iomem_virt);\n"
                "\t\tiomem_virt = NULL;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 25. drivers/platform/msm/sps/sps_rm.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/sps/sps_rm.c",
        "/* COS17_R11_W2_SPS_RM_FIX */",
        "sps_rm.c NULL map/bam guards and disconnecting rollback on disconnect failure",
        [
            (
                "\t\tif (pipe->connect.mode == SPS_MODE_SRC)\n"
                "\t\t\tpipe_index = pipe->map->src.pipe_index;\n"
                "\t\telse\n"
                "\t\t\tpipe_index = pipe->map->dest.pipe_index;\n"
                "\n"
                "\t\tif (bam->props.irq > 0)\n"
                "\t\t\tsynchronize_irq(bam->props.irq);\n"
                "\n"
                "\t\tspin_lock_irqsave(&bam->isr_lock, flags);\n"
                "\t\tpipe->disconnecting = true;\n"
                "\t\tspin_unlock_irqrestore(&bam->isr_lock, flags);\n"
                "\t\tresult = sps_bam_pipe_disconnect(pipe->bam, pipe_index);\n"
                "\t\tif (result) {\n"
                "\t\t\tSPS_ERR(pipe->bam,\n"
                "\t\t\t\t\"sps:Failed to disconnect BAM %pa pipe %d\\n\",\n"
                "\t\t\t\t&pipe->bam->props.phys_addr,\n"
                "\t\t\t\tpipe->pipe_index);\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}",
                "\t\tif (!pipe->map || !bam) /* COS17_R11_W2_SPS_RM_FIX */\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\n"
                "\t\tif (pipe->connect.mode == SPS_MODE_SRC)\n"
                "\t\t\tpipe_index = pipe->map->src.pipe_index;\n"
                "\t\telse\n"
                "\t\t\tpipe_index = pipe->map->dest.pipe_index;\n"
                "\n"
                "\t\tif (bam->props.irq > 0)\n"
                "\t\t\tsynchronize_irq(bam->props.irq);\n"
                "\n"
                "\t\tspin_lock_irqsave(&bam->isr_lock, flags);\n"
                "\t\tpipe->disconnecting = true;\n"
                "\t\tspin_unlock_irqrestore(&bam->isr_lock, flags);\n"
                "\t\tresult = sps_bam_pipe_disconnect(pipe->bam, pipe_index);\n"
                "\t\tif (result) {\n"
                "\t\t\tspin_lock_irqsave(&bam->isr_lock, flags);\n"
                "\t\t\tpipe->disconnecting = false;\n"
                "\t\t\tspin_unlock_irqrestore(&bam->isr_lock, flags);\n"
                "\t\t\tSPS_ERR(pipe->bam,\n"
                "\t\t\t\t\"sps:Failed to disconnect BAM %pa pipe %d\\n\",\n"
                "\t\t\t\t&pipe->bam->props.phys_addr,\n"
                "\t\t\t\tpipe->pipe_index);\n"
                "\t\t\treturn SPS_ERROR;\n"
                "\t\t}",
            ),
        ],
    )

    # =========================================================================
    # 26. drivers/platform/msm/usb_bam.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/usb_bam.c",
        "/* COS17_R11_W2_USB_BAM_FIX */",
        "usb_bam.c bam_type/idx off-by-one/u8-trunc guards, sgtable/double-free, irqsave lock, DT put, spin_lock_init order",
        [
            (
                "\t\t/* BAM would use system memory, allocate FIFOs */\n"
                "\t\tdata_buf->base = dma_alloc_attrs(dev,\n"
                "\t\t\t\t\t\tpipe_connect->data_fifo_size,\n"
                "\t\t\t\t\t\t&data_iova, GFP_KERNEL,\n"
                "\t\t\t\t\t\tDMA_ATTR_FORCE_CONTIGUOUS);\n"
                "\t\tif (!data_buf->base) {\n"
                "\t\t\tlog_event_err(\"%s: data_fifo: dma_alloc_attr failed\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__);\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto err_exit;\n"
                "\t\t}\n"
                "\t\tmemset(data_buf->base, 0, pipe_connect->data_fifo_size);\n"
                "\n"
                "\t\tdata_buf->iova = data_iova;\n"
                "\t\tdma_get_sgtable(dev, &data_sgt, data_buf->base, data_buf->iova,\n"
                "\t\t\t\t\t\tpipe_connect->data_fifo_size);\n"
                "\t\tdata_buf->phys_base = page_to_phys(sg_page(data_sgt.sgl));\n"
                "\t\tsg_free_table(&data_sgt);\n"
                "\t\tlog_event_dbg(\"%s: data_buf:%s virt:%pK, phys:%lx, iova:%lx\\n\",\n"
                "\t\t\t__func__, dev_name(dev), data_buf->base,\n"
                "\t\t\t(unsigned long)data_buf->phys_base, data_buf->iova);\n"
                "\n"
                "\t\tdesc_buf->size = pipe_connect->desc_fifo_size;\n"
                "\t\tdesc_buf->base = dma_alloc_attrs(dev,\n"
                "\t\t\t\tpipe_connect->desc_fifo_size,\n"
                "\t\t\t\t&desc_iova, GFP_KERNEL,\n"
                "\t\t\t\tDMA_ATTR_FORCE_CONTIGUOUS);\n"
                "\t\tif (!desc_buf->base) {\n"
                "\t\t\tlog_event_err(\"%s: desc_fifo: dma_alloc_attr failed\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__);\n"
                "\t\t\tdma_free_attrs(dev, pipe_connect->data_fifo_size,\n"
                "\t\t\t\tdata_buf->base, data_buf->iova,\n"
                "\t\t\t\tDMA_ATTR_FORCE_CONTIGUOUS);\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto err_exit;\n"
                "\t\t}\n"
                "\t\tmemset(desc_buf->base, 0, pipe_connect->desc_fifo_size);\n"
                "\t\tdesc_buf->iova = desc_iova;\n"
                "\t\tdma_get_sgtable(dev, &desc_sgt, desc_buf->base, desc_buf->iova,\n"
                "\t\t\t\t\t\t\t\tdesc_buf->size);\n"
                "\t\tdesc_buf->phys_base = page_to_phys(sg_page(desc_sgt.sgl));\n"
                "\t\tsg_free_table(&desc_sgt);",
                "\t\t/* BAM would use system memory, allocate FIFOs */ /* COS17_R11_W2_USB_BAM_FIX */\n"
                "\t\tdata_buf->size = pipe_connect->data_fifo_size;\n"
                "\t\tdata_buf->base = dma_alloc_attrs(dev,\n"
                "\t\t\t\t\t\tdata_buf->size,\n"
                "\t\t\t\t\t\t&data_iova, GFP_KERNEL,\n"
                "\t\t\t\t\t\tDMA_ATTR_FORCE_CONTIGUOUS);\n"
                "\t\tif (!data_buf->base) {\n"
                "\t\t\tlog_event_err(\"%s: data_fifo: dma_alloc_attr failed\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__);\n"
                "\t\t\tdata_buf->size = 0;\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto err_exit;\n"
                "\t\t}\n"
                "\t\tmemset(data_buf->base, 0, data_buf->size);\n"
                "\n"
                "\t\tdata_buf->iova = data_iova;\n"
                "\t\tret = dma_get_sgtable(dev, &data_sgt, data_buf->base, data_buf->iova,\n"
                "\t\t\t\t      data_buf->size);\n"
                "\t\tif (ret || !data_sgt.sgl) {\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\tsg_free_table(&data_sgt);\n"
                "\t\t\tdma_free_attrs(dev, data_buf->size, data_buf->base,\n"
                "\t\t\t\tdata_buf->iova, DMA_ATTR_FORCE_CONTIGUOUS);\n"
                "\t\t\tdata_buf->base = NULL;\n"
                "\t\t\tdata_buf->iova = 0;\n"
                "\t\t\tdata_buf->phys_base = 0;\n"
                "\t\t\tdata_buf->size = 0;\n"
                "\t\t\tret = ret ? ret : -ENOMEM;\n"
                "\t\t\tgoto err_exit;\n"
                "\t\t}\n"
                "\t\tdata_buf->phys_base = page_to_phys(sg_page(data_sgt.sgl));\n"
                "\t\tsg_free_table(&data_sgt);\n"
                "\t\tlog_event_dbg(\"%s: data_buf:%s virt:%pK, phys:%lx, iova:%lx\\n\",\n"
                "\t\t\t__func__, dev_name(dev), data_buf->base,\n"
                "\t\t\t(unsigned long)data_buf->phys_base, data_buf->iova);\n"
                "\n"
                "\t\tdesc_buf->size = pipe_connect->desc_fifo_size;\n"
                "\t\tdesc_buf->base = dma_alloc_attrs(dev,\n"
                "\t\t\t\tdesc_buf->size,\n"
                "\t\t\t\t&desc_iova, GFP_KERNEL,\n"
                "\t\t\t\tDMA_ATTR_FORCE_CONTIGUOUS);\n"
                "\t\tif (!desc_buf->base) {\n"
                "\t\t\tlog_event_err(\"%s: desc_fifo: dma_alloc_attr failed\\n\",\n"
                "\t\t\t\t\t\t\t\t__func__);\n"
                "\t\t\tdma_free_attrs(dev, data_buf->size,\n"
                "\t\t\t\tdata_buf->base, data_buf->iova,\n"
                "\t\t\t\tDMA_ATTR_FORCE_CONTIGUOUS);\n"
                "\t\t\tdata_buf->base = NULL;\n"
                "\t\t\tdata_buf->iova = 0;\n"
                "\t\t\tdata_buf->phys_base = 0;\n"
                "\t\t\tdata_buf->size = 0;\n"
                "\t\t\tdesc_buf->size = 0;\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto err_exit;\n"
                "\t\t}\n"
                "\t\tmemset(desc_buf->base, 0, desc_buf->size);\n"
                "\t\tdesc_buf->iova = desc_iova;\n"
                "\t\tret = dma_get_sgtable(dev, &desc_sgt, desc_buf->base, desc_buf->iova,\n"
                "\t\t\t\t      desc_buf->size);\n"
                "\t\tif (ret || !desc_sgt.sgl) {\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\tsg_free_table(&desc_sgt);\n"
                "\t\t\tdma_free_attrs(dev, desc_buf->size, desc_buf->base,\n"
                "\t\t\t\tdesc_buf->iova, DMA_ATTR_FORCE_CONTIGUOUS);\n"
                "\t\t\tdesc_buf->base = NULL;\n"
                "\t\t\tdesc_buf->iova = 0;\n"
                "\t\t\tdesc_buf->phys_base = 0;\n"
                "\t\t\tdesc_buf->size = 0;\n"
                "\t\t\tdma_free_attrs(dev, data_buf->size, data_buf->base,\n"
                "\t\t\t\tdata_buf->iova, DMA_ATTR_FORCE_CONTIGUOUS);\n"
                "\t\t\tdata_buf->base = NULL;\n"
                "\t\t\tdata_buf->iova = 0;\n"
                "\t\t\tdata_buf->phys_base = 0;\n"
                "\t\t\tdata_buf->size = 0;\n"
                "\t\t\tret = ret ? ret : -ENOMEM;\n"
                "\t\t\tgoto err_exit;\n"
                "\t\t}\n"
                "\t\tdesc_buf->phys_base = page_to_phys(sg_page(desc_sgt.sgl));\n"
                "\t\tsg_free_table(&desc_sgt);",
            ),
            (
                "int usb_bam_alloc_fifos(enum usb_ctrl cur_bam, u8 idx)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct usb_bam_ctx_type *ctx = &msm_usb_bam[cur_bam];\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect =\n"
                "\t\t\t\t\t&ctx->usb_bam_connections[idx];",
                "int usb_bam_alloc_fifos(enum usb_ctrl cur_bam, u8 idx)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct usb_bam_ctx_type *ctx;\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect;\n"
                "\n"
                "\tif ((unsigned int)cur_bam >= MAX_BAMS)\n"
                "\t\treturn -EINVAL;\n"
                "\tctx = &msm_usb_bam[cur_bam];\n"
                "\tif (!ctx->usb_bam_connections || idx >= ctx->max_connections)\n"
                "\t\treturn -EINVAL;\n"
                "\tpipe_connect = &ctx->usb_bam_connections[idx];",
            ),
            (
                "int usb_bam_free_fifos(enum usb_ctrl cur_bam, u8 idx)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx = &msm_usb_bam[cur_bam];\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect =\n"
                "\t\t\t\t&ctx->usb_bam_connections[idx];\n"
                "\tstruct sps_connect *sps_connection =\n"
                "\t\t\t\t&ctx->usb_bam_sps.sps_connections[idx];\n"
                "\tstruct device *dev = &ctx->usb_bam_pdev->dev;\n"
                "\tu32 data_fifo_size;",
                "int usb_bam_free_fifos(enum usb_ctrl cur_bam, u8 idx)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx;\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect;\n"
                "\tstruct sps_connect *sps_connection;\n"
                "\tstruct device *dev;\n"
                "\tu32 data_fifo_size;\n"
                "\n"
                "\tif ((unsigned int)cur_bam >= MAX_BAMS)\n"
                "\t\treturn -EINVAL;\n"
                "\tctx = &msm_usb_bam[cur_bam];\n"
                "\tif (!ctx->usb_bam_pdev || !ctx->usb_bam_connections ||\n"
                "\t    !ctx->usb_bam_sps.sps_connections || idx >= ctx->max_connections)\n"
                "\t\treturn -EINVAL;\n"
                "\tpipe_connect = &ctx->usb_bam_connections[idx];\n"
                "\tsps_connection = &ctx->usb_bam_sps.sps_connections[idx];\n"
                "\tdev = &ctx->usb_bam_pdev->dev;",
            ),
            (
                "int get_qdss_bam_info(enum usb_ctrl cur_bam, u8 idx,\n"
                "\t\t\tphys_addr_t *p_addr, u32 *bam_size)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct usb_bam_ctx_type *ctx = &msm_usb_bam[cur_bam];\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect =\n"
                "\t\t\t\t&ctx->usb_bam_connections[idx];\n"
                "\tunsigned long peer_bam_handle;",
                "int get_qdss_bam_info(enum usb_ctrl cur_bam, u8 idx,\n"
                "\t\t\tphys_addr_t *p_addr, u32 *bam_size)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct usb_bam_ctx_type *ctx;\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect;\n"
                "\tunsigned long peer_bam_handle;\n"
                "\n"
                "\tif ((unsigned int)cur_bam >= MAX_BAMS)\n"
                "\t\treturn -EINVAL;\n"
                "\tctx = &msm_usb_bam[cur_bam];\n"
                "\tif (!ctx->usb_bam_connections || idx >= ctx->max_connections)\n"
                "\t\treturn -EINVAL;\n"
                "\tpipe_connect = &ctx->usb_bam_connections[idx];",
            ),
            (
                "int usb_bam_connect(enum usb_ctrl cur_bam, int idx, u32 *bam_pipe_idx,\n"
                "\t\t\t\t\t\tunsigned long iova)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct usb_bam_ctx_type *ctx = &msm_usb_bam[cur_bam];\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect =\n"
                "\t\t\t\t&ctx->usb_bam_connections[idx];\n"
                "\tstruct device *bam_dev = &ctx->usb_bam_pdev->dev;\n"
                "\n"
                "\tif (pipe_connect->enabled) {\n"
                "\t\tpr_warn(\"%s: connection %d was already established\\n\",\n"
                "\t\t\t\t__func__, idx);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tif (!bam_pipe_idx) {\n"
                "\t\tlog_event_err(\"%s: invalid bam_pipe_idx\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (idx < 0 || idx > ctx->max_connections) {\n"
                "\t\tlog_event_err(\"idx is wrong %d\\n\", idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tlog_event_dbg(\"%s: PM Runtime GET %d, count: %d\\n\",\n"
                "\t\t\t__func__, idx, get_pm_runtime_counter(bam_dev));\n"
                "\tpm_runtime_get_sync(bam_dev);\n"
                "\n"
                "\tspin_lock(&ctx->usb_bam_lock);\n"
                "\t/* Check if BAM requires RESET before connect and reset of first pipe */\n"
                "\tif ((ctx->usb_bam_data->reset_on_connect) &&\n"
                "\t\t\t    (ctx->pipes_enabled_per_bam == 0)) {\n"
                "\t\tspin_unlock(&ctx->usb_bam_lock);\n"
                "\t\tsps_device_reset(ctx->h_bam);\n"
                "\t\tspin_lock(&ctx->usb_bam_lock);\n"
                "\t}\n"
                "\tspin_unlock(&ctx->usb_bam_lock);\n"
                "\n"
                "\tret = connect_pipe(cur_bam, idx, bam_pipe_idx, iova);\n"
                "\tif (ret) {\n"
                "\t\tlog_event_err(\"%s: pipe connection[%d] failure\\n\",\n"
                "\t\t\t\t__func__, idx);\n"
                "\t\tlog_event_dbg(\"%s: err, PM RT PUT %d, count: %d\\n\",\n"
                "\t\t\t__func__, idx, get_pm_runtime_counter(bam_dev));\n"
                "\t\tpm_runtime_put_sync(bam_dev);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tlog_event_dbg(\"%s: pipe connection[%d] success\\n\", __func__, idx);\n"
                "\tpipe_connect->enabled = true;\n"
                "\tspin_lock(&ctx->usb_bam_lock);\n"
                "\tctx->pipes_enabled_per_bam += 1;\n"
                "\tspin_unlock(&ctx->usb_bam_lock);",
                "int usb_bam_connect(enum usb_ctrl cur_bam, int idx, u32 *bam_pipe_idx,\n"
                "\t\t\t\t\t\tunsigned long iova)\n"
                "{\n"
                "\tint ret;\n"
                "\tunsigned long flags;\n"
                "\tstruct usb_bam_ctx_type *ctx;\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect;\n"
                "\tstruct device *bam_dev;\n"
                "\n"
                "\tif ((unsigned int)cur_bam >= MAX_BAMS) {\n"
                "\t\tlog_event_err(\"cur_bam is wrong %d\\n\", cur_bam);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tctx = &msm_usb_bam[cur_bam];\n"
                "\tif (!ctx->usb_bam_pdev || !ctx->usb_bam_connections ||\n"
                "\t    !ctx->usb_bam_data) {\n"
                "\t\tlog_event_err(\"%s: bam not initialized\\n\", __func__);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\tif (!bam_pipe_idx) {\n"
                "\t\tlog_event_err(\"%s: invalid bam_pipe_idx\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (idx < 0 || idx >= ctx->max_connections) {\n"
                "\t\tlog_event_err(\"idx is wrong %d\\n\", idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpipe_connect = &ctx->usb_bam_connections[idx];\n"
                "\tbam_dev = &ctx->usb_bam_pdev->dev;\n"
                "\n"
                "\tif (pipe_connect->enabled) {\n"
                "\t\tpr_warn(\"%s: connection %d was already established\\n\",\n"
                "\t\t\t\t__func__, idx);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tlog_event_dbg(\"%s: PM Runtime GET %d, count: %d\\n\",\n"
                "\t\t\t__func__, idx, get_pm_runtime_counter(bam_dev));\n"
                "\tpm_runtime_get_sync(bam_dev);\n"
                "\n"
                "\tspin_lock_irqsave(&ctx->usb_bam_lock, flags);\n"
                "\t/* Check if BAM requires RESET before connect and reset of first pipe */\n"
                "\tif ((ctx->usb_bam_data->reset_on_connect) &&\n"
                "\t\t\t    (ctx->pipes_enabled_per_bam == 0)) {\n"
                "\t\tspin_unlock_irqrestore(&ctx->usb_bam_lock, flags);\n"
                "\t\tsps_device_reset(ctx->h_bam);\n"
                "\t\tspin_lock_irqsave(&ctx->usb_bam_lock, flags);\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&ctx->usb_bam_lock, flags);\n"
                "\n"
                "\tret = connect_pipe(cur_bam, idx, bam_pipe_idx, iova);\n"
                "\tif (ret) {\n"
                "\t\tlog_event_err(\"%s: pipe connection[%d] failure\\n\",\n"
                "\t\t\t\t__func__, idx);\n"
                "\t\tlog_event_dbg(\"%s: err, PM RT PUT %d, count: %d\\n\",\n"
                "\t\t\t__func__, idx, get_pm_runtime_counter(bam_dev));\n"
                "\t\tpm_runtime_put_sync(bam_dev);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tlog_event_dbg(\"%s: pipe connection[%d] success\\n\", __func__, idx);\n"
                "\tspin_lock_irqsave(&ctx->usb_bam_lock, flags);\n"
                "\tpipe_connect->enabled = true;\n"
                "\tctx->pipes_enabled_per_bam += 1;\n"
                "\tspin_unlock_irqrestore(&ctx->usb_bam_lock, flags);",
            ),
            (
                "int usb_bam_get_pipe_type(enum usb_ctrl bam_type, u8 idx,\n"
                "\t\t\t  enum usb_bam_pipe_type *type)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx = &msm_usb_bam[bam_type];\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect =\n"
                "\t\t\t &ctx->usb_bam_connections[idx];\n"
                "\n"
                "\tif (idx >= ctx->max_connections) {\n"
                "\t\tlog_event_err(\"%s: Invalid connection index\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!type) {\n"
                "\t\tlog_event_err(\"%s: null pointer provided for type\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "int usb_bam_get_pipe_type(enum usb_ctrl bam_type, u8 idx,\n"
                "\t\t\t  enum usb_bam_pipe_type *type)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx;\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect;\n"
                "\n"
                "\tif ((unsigned int)bam_type >= MAX_BAMS || !type)\n"
                "\t\treturn -EINVAL;\n"
                "\tctx = &msm_usb_bam[bam_type];\n"
                "\tif (!ctx->usb_bam_connections || idx >= ctx->max_connections) {\n"
                "\t\tlog_event_err(\"%s: Invalid connection index\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tpipe_connect = &ctx->usb_bam_connections[idx];",
            ),
            (
                "\tint (*callback)(void *priv);\n"
                "\tvoid *param = NULL;\n"
                "\n"
                "\tswitch (event_info->type) {",
                "\tint (*callback)(void *priv);\n"
                "\tvoid *param = NULL;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tswitch (event_info->type) {",
            ),
            (
                "\t\tspin_lock(&ctx->usb_bam_lock);\n"
                "\t\tif (ctx->inactivity_timer_ms)\n"
                "\t\t\tusb_bam_set_inactivity_timer(pipe_connect->bam_type);\n"
                "\t\tspin_unlock(&ctx->usb_bam_lock);",
                "\t\tspin_lock_irqsave(&ctx->usb_bam_lock, flags);\n"
                "\t\tif (ctx->inactivity_timer_ms)\n"
                "\t\t\tusb_bam_set_inactivity_timer(pipe_connect->bam_type);\n"
                "\t\tspin_unlock_irqrestore(&ctx->usb_bam_lock, flags);",
            ),
            (
                "\t\tspin_lock(&ctx->usb_bam_lock);\n"
                "\t\tfor (i = 0; i < ctx->max_connections; i++) {\n"
                "\t\t\tpipe_iter = &ctx->usb_bam_connections[i];\n"
                "\t\t\tif (pipe_iter->bam_type == pipe_connect->bam_type &&\n"
                "\t\t\t    pipe_iter->dir == PEER_PERIPHERAL_TO_USB &&\n"
                "\t\t\t    pipe_iter->enabled) {\n"
                "\t\t\t\tlog_event_dbg(\"%s: Register wakeup on pipe %pK\\n\",\n"
                "\t\t\t\t\t__func__, pipe_iter);\n"
                "\t\t\t\t__usb_bam_register_wake_cb(\n"
                "\t\t\t\t\tpipe_connect->bam_type, i,\n"
                "\t\t\t\t\tpipe_iter->activity_notify,\n"
                "\t\t\t\t\tpipe_iter->priv,\n"
                "\t\t\t\t\tfalse);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tspin_unlock(&ctx->usb_bam_lock);",
                "\t\tspin_lock_irqsave(&ctx->usb_bam_lock, flags);\n"
                "\t\tfor (i = 0; i < ctx->max_connections; i++) {\n"
                "\t\t\tpipe_iter = &ctx->usb_bam_connections[i];\n"
                "\t\t\tif (pipe_iter->bam_type == pipe_connect->bam_type &&\n"
                "\t\t\t    pipe_iter->dir == PEER_PERIPHERAL_TO_USB &&\n"
                "\t\t\t    pipe_iter->enabled) {\n"
                "\t\t\t\tlog_event_dbg(\"%s: Register wakeup on pipe %pK\\n\",\n"
                "\t\t\t\t\t__func__, pipe_iter);\n"
                "\t\t\t\t__usb_bam_register_wake_cb(\n"
                "\t\t\t\t\tpipe_connect->bam_type, i,\n"
                "\t\t\t\t\tpipe_iter->activity_notify,\n"
                "\t\t\t\t\tpipe_iter->priv,\n"
                "\t\t\t\t\tfalse);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tspin_unlock_irqrestore(&ctx->usb_bam_lock, flags);",
            ),
            (
                "\tstruct usb_bam_ctx_type *ctx = &msm_usb_bam[bam_type];\n"
                "\tint ret;\n"
                "\n"
                "\tif (idx < 0 || idx > ctx->max_connections) {\n"
                "\t\tlog_event_err(\"%s:idx is wrong %d\\n\", __func__, idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tpipe = ctx->usb_bam_sps.sps_pipes[idx];",
                "\tstruct usb_bam_ctx_type *ctx;\n"
                "\tint ret;\n"
                "\n"
                "\tif ((unsigned int)bam_type >= MAX_BAMS)\n"
                "\t\treturn -EINVAL;\n"
                "\tctx = &msm_usb_bam[bam_type];\n"
                "\tif (!ctx->usb_bam_connections || !ctx->usb_bam_sps.sps_pipes ||\n"
                "\t    !ctx->usb_bam_sps.sps_connections ||\n"
                "\t    idx < 0 || idx >= ctx->max_connections) {\n"
                "\t\tlog_event_err(\"%s:idx is wrong %d\\n\", __func__, idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tpipe = ctx->usb_bam_sps.sps_pipes[idx];\n"
                "\tif (!pipe)\n"
                "\t\treturn -ENODEV;",
            ),
            (
                "int usb_bam_register_start_stop_cbs(enum usb_ctrl bam_type, u8 dst_idx,\n"
                "\tvoid (*start)(void *, enum usb_bam_pipe_dir),\n"
                "\tvoid (*stop)(void *, enum usb_bam_pipe_dir), void *param)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx = &msm_usb_bam[bam_type];\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect =\n"
                "\t\t\t\t&ctx->usb_bam_connections[dst_idx];",
                "int usb_bam_register_start_stop_cbs(enum usb_ctrl bam_type, u8 dst_idx,\n"
                "\tvoid (*start)(void *, enum usb_bam_pipe_dir),\n"
                "\tvoid (*stop)(void *, enum usb_bam_pipe_dir), void *param)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx;\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect;\n"
                "\n"
                "\tif ((unsigned int)bam_type >= MAX_BAMS)\n"
                "\t\treturn -EINVAL;\n"
                "\tctx = &msm_usb_bam[bam_type];\n"
                "\tif (!ctx->usb_bam_connections || dst_idx >= ctx->max_connections)\n"
                "\t\treturn -EINVAL;\n"
                "\tpipe_connect = &ctx->usb_bam_connections[dst_idx];",
            ),
            (
                "int usb_bam_disconnect_pipe(enum usb_ctrl bam_type, u8 idx)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx = &msm_usb_bam[bam_type];\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect;\n"
                "\tstruct device *bam_dev = &ctx->usb_bam_pdev->dev;\n"
                "\tint ret;\n"
                "\n"
                "\tpipe_connect = &ctx->usb_bam_connections[idx];\n"
                "\n"
                "\tif (!pipe_connect->enabled) {\n"
                "\t\tlog_event_err(\"%s: connection %d isn't enabled\\n\",\n"
                "\t\t\t__func__, idx);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tret = disconnect_pipe(bam_type, idx);\n"
                "\tif (ret) {\n"
                "\t\tlog_event_err(\"%s: src pipe disconnection failure\\n\", __func__);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tpipe_connect->enabled = false;\n"
                "\tspin_lock(&ctx->usb_bam_lock);\n"
                "\tif (!ctx->pipes_enabled_per_bam) {\n"
                "\t\tlog_event_err(\"%s: wrong pipes enabled counter for bam_type=%d\\n\",\n"
                "\t\t\t__func__, bam_type);\n"
                "\t} else {\n"
                "\t\tctx->pipes_enabled_per_bam -= 1;\n"
                "\t}\n"
                "\tspin_unlock(&ctx->usb_bam_lock);",
                "int usb_bam_disconnect_pipe(enum usb_ctrl bam_type, u8 idx)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx;\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect;\n"
                "\tstruct device *bam_dev;\n"
                "\tunsigned long flags;\n"
                "\tint ret;\n"
                "\n"
                "\tif ((unsigned int)bam_type >= MAX_BAMS)\n"
                "\t\treturn -EINVAL;\n"
                "\tctx = &msm_usb_bam[bam_type];\n"
                "\tif (!ctx->usb_bam_pdev || !ctx->usb_bam_connections ||\n"
                "\t    !ctx->usb_bam_data || idx >= ctx->max_connections)\n"
                "\t\treturn -EINVAL;\n"
                "\tbam_dev = &ctx->usb_bam_pdev->dev;\n"
                "\tpipe_connect = &ctx->usb_bam_connections[idx];\n"
                "\n"
                "\tif (!pipe_connect->enabled) {\n"
                "\t\tlog_event_err(\"%s: connection %d isn't enabled\\n\",\n"
                "\t\t\t__func__, idx);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tret = disconnect_pipe(bam_type, idx);\n"
                "\tif (ret) {\n"
                "\t\tlog_event_err(\"%s: src pipe disconnection failure\\n\", __func__);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_irqsave(&ctx->usb_bam_lock, flags);\n"
                "\tpipe_connect->enabled = false;\n"
                "\tif (!ctx->pipes_enabled_per_bam) {\n"
                "\t\tlog_event_err(\"%s: wrong pipes enabled counter for bam_type=%d\\n\",\n"
                "\t\t\t__func__, bam_type);\n"
                "\t} else {\n"
                "\t\tctx->pipes_enabled_per_bam -= 1;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&ctx->usb_bam_lock, flags);",
            ),
            (
                "\tif (!max_connections) {\n"
                "\t\tlog_event_err(\"%s: error: max_connections is zero\\n\", __func__);\n"
                "\t\tgoto err;\n"
                "\t}",
                "\tif (!max_connections || max_connections > U8_MAX) {\n"
                "\t\tlog_event_err(\"%s: error: invalid max_connections %u\\n\",\n"
                "\t\t\t      __func__, max_connections);\n"
                "\t\tgoto err;\n"
                "\t}",
            ),
            (
                "err:\n"
                "\tlog_event_err(\"%s: failed\\n\", __func__);\n"
                "\treturn NULL;",
                "err:\n"
                "\tof_node_put(node);\n"
                "\tlog_event_err(\"%s: failed\\n\", __func__);\n"
                "\treturn NULL;",
            ),
            (
                "\tif (!ctx->usb_bam_sps.sps_pipes) {\n"
                "\t\tlog_event_err(\"%s: failed to allocate sps_pipes\\n\", __func__);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tctx->usb_bam_sps.sps_connections = devm_kzalloc(&pdev->dev,\n"
                "\t\tctx->max_connections * sizeof(struct sps_connect),\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!ctx->usb_bam_sps.sps_connections) {\n"
                "\t\tlog_event_err(\"%s: failed to allocate sps_connections\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}",
                "\tif (!ctx->usb_bam_sps.sps_pipes) {\n"
                "\t\tlog_event_err(\"%s: failed to allocate sps_pipes\\n\", __func__);\n"
                "\t\tsps_deregister_bam_device(ctx->h_bam);\n"
                "\t\tctx->h_bam = 0;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tctx->usb_bam_sps.sps_connections = devm_kzalloc(&pdev->dev,\n"
                "\t\tctx->max_connections * sizeof(struct sps_connect),\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!ctx->usb_bam_sps.sps_connections) {\n"
                "\t\tlog_event_err(\"%s: failed to allocate sps_connections\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\tsps_deregister_bam_device(ctx->h_bam);\n"
                "\t\tctx->h_bam = 0;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}",
            ),
            (
                "\tret = enable_usb_bam(pdev);\n"
                "\tif (ret) {\n"
                "\t\tdestroy_workqueue(ctx->usb_bam_wq);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tpm_runtime_no_callbacks(&pdev->dev);\n"
                "\tpm_runtime_set_active(&pdev->dev);\n"
                "\tpm_runtime_enable(&pdev->dev);\n"
                "\n"
                "\tspin_lock_init(&ctx->usb_bam_lock);",
                "\tspin_lock_init(&ctx->usb_bam_lock);\n"
                "\n"
                "\tret = enable_usb_bam(pdev);\n"
                "\tif (ret) {\n"
                "\t\tdestroy_workqueue(ctx->usb_bam_wq);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tpm_runtime_no_callbacks(&pdev->dev);\n"
                "\tpm_runtime_set_active(&pdev->dev);\n"
                "\tpm_runtime_enable(&pdev->dev);",
            ),
            (
                "int get_bam2bam_connection_info(enum usb_ctrl bam_type, u8 idx,\n"
                "\tu32 *usb_bam_pipe_idx, struct sps_mem_buffer *desc_fifo,\n"
                "\tstruct sps_mem_buffer *data_fifo, enum usb_pipe_mem_type *mem_type)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx = &msm_usb_bam[bam_type];\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect =\n"
                "\t\t\t&ctx->usb_bam_connections[idx];\n"
                "\tenum usb_bam_pipe_dir dir = pipe_connect->dir;\n"
                "\n"
                "\tif (dir == USB_TO_PEER_PERIPHERAL)",
                "int get_bam2bam_connection_info(enum usb_ctrl bam_type, u8 idx,\n"
                "\tu32 *usb_bam_pipe_idx, struct sps_mem_buffer *desc_fifo,\n"
                "\tstruct sps_mem_buffer *data_fifo, enum usb_pipe_mem_type *mem_type)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx;\n"
                "\tstruct usb_bam_pipe_connect *pipe_connect;\n"
                "\tenum usb_bam_pipe_dir dir;\n"
                "\n"
                "\tif ((unsigned int)bam_type >= MAX_BAMS || !usb_bam_pipe_idx)\n"
                "\t\treturn -EINVAL;\n"
                "\tctx = &msm_usb_bam[bam_type];\n"
                "\tif (!ctx->usb_bam_connections || idx >= ctx->max_connections)\n"
                "\t\treturn -EINVAL;\n"
                "\tpipe_connect = &ctx->usb_bam_connections[idx];\n"
                "\tdir = pipe_connect->dir;\n"
                "\n"
                "\tif (dir == USB_TO_PEER_PERIPHERAL)",
            ),
            (
                "int get_qdss_bam_connection_info(unsigned long *usb_bam_handle,\n"
                "\tu32 *usb_bam_pipe_idx, u32 *peer_pipe_idx,\n"
                "\tstruct sps_mem_buffer *desc_fifo, struct sps_mem_buffer *data_fifo,\n"
                "\tenum usb_pipe_mem_type *mem_type)\n"
                "{\n"
                "\tu8 idx;\n"
                "\tstruct usb_bam_ctx_type *ctx = &msm_usb_bam[qdss_usb_bam_type];\n"
                "\tstruct sps_connect *sps_connection;\n"
                "\n"
                "\t/* QDSS uses only one pipe */\n"
                "\tidx = usb_bam_get_connection_idx(qdss_usb_bam_type, QDSS_P_BAM,\n"
                "\t\tPEER_PERIPHERAL_TO_USB, 0);\n"
                "\n"
                "\tget_bam2bam_connection_info(qdss_usb_bam_type, idx, usb_bam_pipe_idx,\n"
                "\t\t\t\t\t\tdesc_fifo, data_fifo, mem_type);\n"
                "\n"
                "\n"
                "\tsps_connection = &ctx->usb_bam_sps.sps_connections[idx];\n"
                "\t*usb_bam_handle = sps_connection->destination;\n"
                "\t*peer_pipe_idx = sps_connection->src_pipe_index;\n"
                "\n"
                "\treturn 0;\n"
                "}",
                "int get_qdss_bam_connection_info(unsigned long *usb_bam_handle,\n"
                "\tu32 *usb_bam_pipe_idx, u32 *peer_pipe_idx,\n"
                "\tstruct sps_mem_buffer *desc_fifo, struct sps_mem_buffer *data_fifo,\n"
                "\tenum usb_pipe_mem_type *mem_type)\n"
                "{\n"
                "\tint idx, ret;\n"
                "\tstruct usb_bam_ctx_type *ctx;\n"
                "\tstruct sps_connect *sps_connection;\n"
                "\n"
                "\tif ((unsigned int)qdss_usb_bam_type >= MAX_BAMS ||\n"
                "\t    !usb_bam_handle || !usb_bam_pipe_idx || !peer_pipe_idx)\n"
                "\t\treturn -EINVAL;\n"
                "\tctx = &msm_usb_bam[qdss_usb_bam_type];\n"
                "\tif (!ctx->usb_bam_sps.sps_connections)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\t/* QDSS uses only one pipe */\n"
                "\tidx = usb_bam_get_connection_idx(qdss_usb_bam_type, QDSS_P_BAM,\n"
                "\t\tPEER_PERIPHERAL_TO_USB, 0);\n"
                "\tif (idx < 0)\n"
                "\t\treturn idx;\n"
                "\n"
                "\tret = get_bam2bam_connection_info(qdss_usb_bam_type, idx, usb_bam_pipe_idx,\n"
                "\t\t\t\t\t  desc_fifo, data_fifo, mem_type);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tsps_connection = &ctx->usb_bam_sps.sps_connections[idx];\n"
                "\t*usb_bam_handle = sps_connection->destination;\n"
                "\t*peer_pipe_idx = sps_connection->src_pipe_index;\n"
                "\n"
                "\treturn 0;\n"
                "}",
            ),
            (
                "int usb_bam_get_connection_idx(enum usb_ctrl bam_type, enum peer_bam client,\n"
                "\tenum usb_bam_pipe_dir dir, u32 num)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx = &msm_usb_bam[bam_type];\n"
                "\tu8 i;\n"
                "\n"
                "\tfor (i = 0; i < ctx->max_connections; i++) {",
                "int usb_bam_get_connection_idx(enum usb_ctrl bam_type, enum peer_bam client,\n"
                "\tenum usb_bam_pipe_dir dir, u32 num)\n"
                "{\n"
                "\tstruct usb_bam_ctx_type *ctx;\n"
                "\tu8 i;\n"
                "\n"
                "\tif ((unsigned int)bam_type >= MAX_BAMS)\n"
                "\t\treturn -EINVAL;\n"
                "\tctx = &msm_usb_bam[bam_type];\n"
                "\tif (!ctx->usb_bam_connections)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tfor (i = 0; i < ctx->max_connections; i++) {",
            ),
        ],
    )
