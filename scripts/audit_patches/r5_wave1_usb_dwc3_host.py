"""Round 5 Wave 1: Deep semantic audit fixes for drivers/usb/{dwc3,phy,typec,roles,misc,common,host,storage}/ (50/50 compiled .o audited)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 5 Wave 1 USB DWC3/PHY/Type-C/Host/Storage fixes (33 files modified, 17 .o clean)."""
    # =========================================================================
    # 1. drivers/usb/dwc3/core.c — inverted WARN_ON, IRQ before init, probe/remove cleanup
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/dwc3/core.c",
        "/* COS17_R5_DWC3_CORE_FIX */",
        "dwc3/core.c fix inverted scratchbuf WARN_ON, defer IRQ until event buffers ready, fix probe/remove leaks",
        [
            (
                "\t /* should never fall here */\n"
                "\tif (!WARN_ON(dwc->scratchbuf))\n"
                "\t\treturn 0;\n",
                "\t /* should never fall here */\n"
                "\tif (WARN_ON(!dwc->scratchbuf)) /* COS17_R5_DWC3_CORE_FIX */\n"
                "\t\treturn 0;\n",
            ),
            (
                "\t /* should never fall here */\n"
                "\tif (!WARN_ON(dwc->scratchbuf))\n"
                "\t\treturn;\n",
                "\t /* should never fall here */\n"
                "\tif (WARN_ON(!dwc->scratchbuf))\n"
                "\t\treturn;\n",
            ),
            (
                "\tirq = platform_get_irq(to_platform_device(dwc->dev), 0);\n"
                "\n"
                "\tret = devm_request_irq(dev, irq, dwc3_interrupt, IRQF_SHARED, \"dwc3\",\n"
                "\t\t\tdwc);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dwc->dev, \"failed to request irq #%d --> %d\\n\",\n"
                "\t\t\t\tirq, ret);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tif (notify_event)\n"
                "\t\t/* will be enabled in dwc3_msm_resume() */\n"
                "\t\tdisable_irq(irq);\n"
                "\n"
                "\tdwc->irq = irq;\n"
                "\t/*\n"
                "\t * Request memory region but exclude xHCI regs,\n"
                "\t * since it will be requested by the xhci-plat driver.\n"
                "\t */\n"
                "\tdwc_res = *res;\n"
                "\tdwc_res.start += DWC3_GLOBALS_REGS_START;\n"
                "\n"
                "\tregs = devm_ioremap_resource(dev, &dwc_res);\n"
                "\tif (IS_ERR(regs))\n"
                "\t\treturn PTR_ERR(regs);\n"
                "\n"
                "\tdwc->dwc_wq = alloc_ordered_workqueue(\"dwc_wq\", WQ_HIGHPRI);\n"
                "\tif (!dwc->dwc_wq) {\n"
                "\t\tdev_err(dev,\n"
                "\t\t\t\"%s: Unable to create workqueue dwc_wq\\n\", __func__);\n"
                "\t\tgoto err0;\n"
                "\t}\n"
                "\n"
                "\tINIT_WORK(&dwc->bh_work, dwc3_bh_work);\n"
                "\tdwc->regs\t= regs;\n"
                "\tdwc->regs_size\t= resource_size(&dwc_res);\n"
                "\n"
                "\tdwc3_get_properties(dwc);\n"
                "\n"
                "\tdwc->reset = devm_reset_control_array_get(dev, true, true);\n"
                "\tif (IS_ERR(dwc->reset))\n"
                "\t\treturn PTR_ERR(dwc->reset);\n"
                "\n"
                "\tif (dev->of_node) {\n"
                "\t\tret = devm_clk_bulk_get_all(dev, &dwc->clks);\n"
                "\t\tif (ret == -EPROBE_DEFER)\n"
                "\t\t\tgoto err0;\n"
                "\t\t/*\n"
                "\t\t * Clocks are optional, but new DT platforms should support all\n"
                "\t\t * clocks as required by the DT-binding.\n"
                "\t\t */\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tdwc->num_clks = 0;\n"
                "\t\telse\n"
                "\t\t\tdwc->num_clks = ret;\n"
                "\n"
                "\t}\n"
                "\n"
                "\tret = reset_control_deassert(dwc->reset);\n"
                "\tif (ret)\n"
                "\t\tgoto err0;\n"
                "\n"
                "\tret = clk_bulk_prepare_enable(dwc->num_clks, dwc->clks);\n"
                "\tif (ret)\n"
                "\t\tgoto assert_reset;\n",
                "\tirq = platform_get_irq(to_platform_device(dwc->dev), 0);\n"
                "\tif (irq < 0)\n"
                "\t\treturn irq;\n"
                "\n"
                "\t/*\n"
                "\t * Request memory region but exclude xHCI regs,\n"
                "\t * since it will be requested by the xhci-plat driver.\n"
                "\t */\n"
                "\tdwc_res = *res;\n"
                "\tdwc_res.start += DWC3_GLOBALS_REGS_START;\n"
                "\n"
                "\tregs = devm_ioremap_resource(dev, &dwc_res);\n"
                "\tif (IS_ERR(regs))\n"
                "\t\treturn PTR_ERR(regs);\n"
                "\n"
                "\tdwc->dwc_wq = alloc_ordered_workqueue(\"dwc_wq\", WQ_HIGHPRI);\n"
                "\tif (!dwc->dwc_wq) {\n"
                "\t\tdev_err(dev,\n"
                "\t\t\t\"%s: Unable to create workqueue dwc_wq\\n\", __func__);\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err0;\n"
                "\t}\n"
                "\n"
                "\tINIT_WORK(&dwc->bh_work, dwc3_bh_work);\n"
                "\tdwc->regs\t= regs;\n"
                "\tdwc->regs_size\t= resource_size(&dwc_res);\n"
                "\n"
                "\tdwc3_get_properties(dwc);\n"
                "\n"
                "\tdwc->reset = devm_reset_control_array_get(dev, true, true);\n"
                "\tif (IS_ERR(dwc->reset)) {\n"
                "\t\tret = PTR_ERR(dwc->reset);\n"
                "\t\tgoto destroy_wq;\n"
                "\t}\n"
                "\n"
                "\tif (dev->of_node) {\n"
                "\t\tret = devm_clk_bulk_get_all(dev, &dwc->clks);\n"
                "\t\tif (ret == -EPROBE_DEFER)\n"
                "\t\t\tgoto destroy_wq;\n"
                "\t\t/*\n"
                "\t\t * Clocks are optional, but new DT platforms should support all\n"
                "\t\t * clocks as required by the DT-binding.\n"
                "\t\t */\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tdwc->num_clks = 0;\n"
                "\t\telse\n"
                "\t\t\tdwc->num_clks = ret;\n"
                "\n"
                "\t}\n"
                "\n"
                "\tret = reset_control_deassert(dwc->reset);\n"
                "\tif (ret)\n"
                "\t\tgoto destroy_wq;\n"
                "\n"
                "\tret = clk_bulk_prepare_enable(dwc->num_clks, dwc->clks);\n"
                "\tif (ret)\n"
                "\t\tgoto assert_reset;\n",
            ),
            (
                "\tret = dwc3_alloc_event_buffers(dwc, DWC3_EVENT_BUFFERS_SIZE);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dwc->dev, \"failed to allocate event buffers\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err1;\n"
                "\t}\n"
                "\n"
                "\tret = dwc3_alloc_scratch_buffers(dwc);\n",
                "\tret = dwc3_alloc_event_buffers(dwc, DWC3_EVENT_BUFFERS_SIZE);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dwc->dev, \"failed to allocate event buffers\\n\");\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err1;\n"
                "\t}\n"
                "\n"
                "\tret = devm_request_irq(dev, irq, dwc3_interrupt, IRQF_SHARED, \"dwc3\",\n"
                "\t\t\tdwc);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(dwc->dev, \"failed to request irq #%d --> %d\\n\",\n"
                "\t\t\t\tirq, ret);\n"
                "\t\tgoto err2;\n"
                "\t}\n"
                "\n"
                "\tif (notify_event)\n"
                "\t\t/* will be enabled in dwc3_msm_resume() */\n"
                "\t\tdisable_irq(irq);\n"
                "\n"
                "\tdwc->irq = irq;\n"
                "\n"
                "\tret = dwc3_alloc_scratch_buffers(dwc);\n",
            ),
            (
                "err2:\n"
                "\tdwc3_free_event_buffers(dwc);\n"
                "err1:\n"
                "\tpm_runtime_allow(&pdev->dev);\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\n"
                "\tclk_bulk_disable_unprepare(dwc->num_clks, dwc->clks);\n"
                "assert_reset:\n"
                "\treset_control_assert(dwc->reset);\n"
                "\tdestroy_workqueue(dwc->dwc_wq);\n"
                "err0:\n"
                "\treturn ret;\n"
                "}\n",
                "err2:\n"
                "\tif (dwc->irq > 0) {\n"
                "\t\tdevm_free_irq(dwc->dev, dwc->irq, dwc);\n"
                "\t\tdwc->irq = 0;\n"
                "\t}\n"
                "\tcancel_work_sync(&dwc->bh_work);\n"
                "\tdwc3_free_event_buffers(dwc);\n"
                "err1:\n"
                "\tpm_runtime_allow(&pdev->dev);\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\n"
                "\tclk_bulk_disable_unprepare(dwc->num_clks, dwc->clks);\n"
                "assert_reset:\n"
                "\treset_control_assert(dwc->reset);\n"
                "destroy_wq:\n"
                "\tdestroy_workqueue(dwc->dwc_wq);\n"
                "err0:\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "\tdwc3_debugfs_exit(dwc);\n"
                "\tdwc3_gadget_exit(dwc);\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\tpm_runtime_put_noidle(&pdev->dev);\n"
                "\tpm_runtime_set_suspended(&pdev->dev);\n"
                "\n"
                "\tdwc3_free_event_buffers(dwc);\n"
                "\tdwc3_free_scratch_buffers(dwc);\n"
                "\n"
                "\tipc_log_context_destroy(dwc->dwc_ipc_log_ctxt);\n",
                "\tdwc3_debugfs_exit(dwc);\n"
                "\tdwc3_gadget_exit(dwc);\n"
                "\tif (dwc->irq > 0) {\n"
                "\t\tdevm_free_irq(dwc->dev, dwc->irq, dwc);\n"
                "\t\tdwc->irq = 0;\n"
                "\t}\n"
                "\tcancel_work_sync(&dwc->bh_work);\n"
                "\tdestroy_workqueue(dwc->dwc_wq);\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\tpm_runtime_put_noidle(&pdev->dev);\n"
                "\tpm_runtime_set_suspended(&pdev->dev);\n"
                "\n"
                "\tdwc3_free_event_buffers(dwc);\n"
                "\tdwc3_free_scratch_buffers(dwc);\n"
                "\tclk_bulk_disable_unprepare(dwc->num_clks, dwc->clks);\n"
                "\treset_control_assert(dwc->reset);\n"
                "\n"
                "\tipc_log_context_destroy(dwc->dwc_ipc_log_ctxt);\n",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/usb/dwc3/debug_ipc.c — signed shift UB & NULL req->start_sg/trb
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/dwc3/debug_ipc.c",
        "/* COS17_R5_DWC3_DEBUG_IPC_FIX */",
        "dwc3/debug_ipc.c fix allow_dbg_print shift UB and NULL req->start_sg/req->trb derefs",
        [
            (
                "static int allow_dbg_print(u8 ep_num)\n"
                "{\n"
                "\tint dir, num;\n"
                "\n"
                "\t/* allow bus wide events */\n"
                "\tif (ep_num == 0xff)\n"
                "\t\treturn 1;\n"
                "\n"
                "\tdir = ep_num & 0x1;\n"
                "\tnum = ep_num >> 1;\n"
                "\tnum = 1 << num;\n",
                "static int allow_dbg_print(u8 ep_num)\n"
                "{\n"
                "\tunsigned int dir, num; /* COS17_R5_DWC3_DEBUG_IPC_FIX */\n"
                "\n"
                "\t/* allow bus wide events */\n"
                "\tif (ep_num == 0xff)\n"
                "\t\treturn 1;\n"
                "\n"
                "\tdir = ep_num & 0x1;\n"
                "\tnum = ep_num >> 1;\n"
                "\tif (num >= 32)\n"
                "\t\treturn 0;\n"
                "\tnum = 1U << num;\n",
            ),
            (
                "void dwc3_dbg_dma_unmap(struct dwc3 *dwc, u8 ep_num, struct dwc3_request *req)\n"
                "{\n"
                "\tif (req->request.num_sgs > 0) {\n"
                "\t\tipc_log_string(dwc->dwc_dma_ipc_log_ctxt,\n"
                "\t\t\t\"%02X-%-3.3s %-25.25s 0x%pK 0x%lx %u 0x%lx mapped_sgs:%d queued_sgs:%d %d\",\n"
                "\t\t\tep_num >> 1, ep_num & 1 ? \"IN\":\"OUT\", \"UNMAP\",\n"
                "\t\t\t&req->request, sg_dma_address(req->start_sg),\n"
                "\t\t\tsg_dma_len(req->start_sg), req->trb_dma,\n"
                "\t\t\treq->request.num_mapped_sgs, req->num_queued_sgs,\n"
                "\t\t\treq->trb->ctrl & DWC3_TRB_CTRL_HWO);\n"
                "\t} else {\n"
                "\t\tipc_log_string(dwc->dwc_dma_ipc_log_ctxt,\n"
                "\t\t\t\"%02X-%-3.3s %-25.25s 0x%pK 0x%lx %u 0x%lx %d %u\",\n"
                "\t\t\tep_num >> 1, ep_num & 1 ? \"IN\":\"OUT\", \"UNMAP\",\n"
                "\t\t\t&req->request, req->request.dma, req->request.length,\n"
                "\t\t\treq->trb_dma, req->trb->ctrl & DWC3_TRB_CTRL_HWO,\n"
                "\t\t\treq->request.actual);\n"
                "\t}\n"
                "}\n"
                "\n"
                "void dwc3_dbg_dma_map(struct dwc3 *dwc, u8 ep_num, struct dwc3_request *req)\n"
                "{\n"
                "\tif (req->request.num_sgs > 0) {\n",
                "void dwc3_dbg_dma_unmap(struct dwc3 *dwc, u8 ep_num, struct dwc3_request *req)\n"
                "{\n"
                "\tu32 hwo = req->trb ? (req->trb->ctrl & DWC3_TRB_CTRL_HWO) : 0;\n"
                "\n"
                "\tif (req->request.num_sgs > 0 && req->start_sg) {\n"
                "\t\tipc_log_string(dwc->dwc_dma_ipc_log_ctxt,\n"
                "\t\t\t\"%02X-%-3.3s %-25.25s 0x%pK 0x%lx %u 0x%lx mapped_sgs:%d queued_sgs:%d %d\",\n"
                "\t\t\tep_num >> 1, ep_num & 1 ? \"IN\":\"OUT\", \"UNMAP\",\n"
                "\t\t\t&req->request, sg_dma_address(req->start_sg),\n"
                "\t\t\tsg_dma_len(req->start_sg), req->trb_dma,\n"
                "\t\t\treq->request.num_mapped_sgs, req->num_queued_sgs,\n"
                "\t\t\thwo);\n"
                "\t} else {\n"
                "\t\tipc_log_string(dwc->dwc_dma_ipc_log_ctxt,\n"
                "\t\t\t\"%02X-%-3.3s %-25.25s 0x%pK 0x%lx %u 0x%lx %d %u\",\n"
                "\t\t\tep_num >> 1, ep_num & 1 ? \"IN\":\"OUT\", \"UNMAP\",\n"
                "\t\t\t&req->request, req->request.dma, req->request.length,\n"
                "\t\t\treq->trb_dma, hwo,\n"
                "\t\t\treq->request.actual);\n"
                "\t}\n"
                "}\n"
                "\n"
                "void dwc3_dbg_dma_map(struct dwc3 *dwc, u8 ep_num, struct dwc3_request *req)\n"
                "{\n"
                "\tif (req->request.num_sgs > 0 && req->start_sg) {\n",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/usb/dwc3/drd.c — OEVT W1C typo, IRQ-safe lock, drd_exit free_irq(0)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/dwc3/drd.c",
        "/* COS17_R5_DWC3_DRD_FIX */",
        "dwc3/drd.c fix OEVT clear register, irqsave dwc->lock, and drd_exit free_irq/extcon",
        [
            (
                "static void dwc3_otg_clear_events(struct dwc3 *dwc)\n"
                "{\n"
                "\tu32 reg = dwc3_readl(dwc->regs, DWC3_OEVT);\n"
                "\n"
                "\tdwc3_writel(dwc->regs, DWC3_OEVTEN, reg);\n"
                "}\n",
                "static void dwc3_otg_clear_events(struct dwc3 *dwc)\n"
                "{\n"
                "\tu32 reg = dwc3_readl(dwc->regs, DWC3_OEVT);\n"
                "\n"
                "\tdwc3_writel(dwc->regs, DWC3_OEVT, reg); /* COS17_R5_DWC3_DRD_FIX */\n"
                "}\n",
            ),
            (
                "static irqreturn_t dwc3_otg_thread_irq(int irq, void *_dwc)\n"
                "{\n"
                "\tstruct dwc3 *dwc = _dwc;\n"
                "\n"
                "\tspin_lock(&dwc->lock);\n"
                "\tif (dwc->otg_restart_host) {\n"
                "\t\tdwc3_otg_host_init(dwc);\n"
                "\t\tdwc->otg_restart_host = 0;\n"
                "\t}\n"
                "\n"
                "\tspin_unlock(&dwc->lock);\n",
                "static irqreturn_t dwc3_otg_thread_irq(int irq, void *_dwc)\n"
                "{\n"
                "\tstruct dwc3 *dwc = _dwc;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&dwc->lock, flags);\n"
                "\tif (dwc->otg_restart_host) {\n"
                "\t\tdwc3_otg_host_init(dwc);\n"
                "\t\tdwc->otg_restart_host = 0;\n"
                "\t}\n"
                "\n"
                "\tspin_unlock_irqrestore(&dwc->lock, flags);\n",
            ),
            (
                "\tif (dwc->role_sw)\n"
                "\t\tusb_role_switch_unregister(dwc->role_sw);\n"
                "\n"
                "\tif (dwc->edev)\n"
                "\t\textcon_unregister_notifier(dwc->edev, EXTCON_USB_HOST,\n"
                "\t\t\t\t\t   &dwc->edev_nb);\n",
                "\tif (dwc->role_sw)\n"
                "\t\tusb_role_switch_unregister(dwc->role_sw);\n"
                "\telse if (dwc->edev)\n"
                "\t\textcon_unregister_notifier(dwc->edev, EXTCON_USB_HOST,\n"
                "\t\t\t\t\t   &dwc->edev_nb);\n",
            ),
            (
                "\tif (!dwc->edev)\n"
                "\t\tfree_irq(dwc->otg_irq, dwc);\n"
                "}\n",
                "\tif (!dwc->role_sw && !dwc->edev && dwc->otg_irq > 0)\n"
                "\t\tfree_irq(dwc->otg_irq, dwc);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/usb/dwc3/dwc3-msm.c — preserves COS17_DWC3_MSM_LIST_CURSOR_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/dwc3/dwc3-msm.c",
        "/* COS17_R5_DWC3_MSM_FIX */",
        "dwc3-msm.c fix sleep-in-atomic/UAF, div0/NULL derefs, GSI ev_buf, ops leak, extcon/probe/remove cleanup",
        [
            (
                "\tstruct extcon_nb\t*extcon;\n"
                "\tint\t\t\text_idx;\n"
                "\tstruct notifier_block\thost_nb;\n",
                "\tstruct extcon_nb\t*extcon; /* COS17_R5_DWC3_MSM_FIX */\n"
                "\tint\t\t\textcon_cnt;\n"
                "\tint\t\t\text_idx;\n"
                "\tstruct notifier_block\thost_nb;\n",
            ),
            (
                "\tfor (i = 0; i < num_ports; i++) {\n"
                "\t\treg = dwc3_msm_read_reg(mdwc->base, USB3_PORTSC + i*0x10);\n"
                "\t\tif ((reg & PORT_PE) && DEV_SUPERSPEED_ANY(reg)) {\n"
                "\t\t\tis_host_ss = true;\n"
                "\t\t\tif (i % (num_ports / 2))\n"
                "\t\t\t\tmdwc->ss_phy1->flags |= DEVICE_IN_SS_MODE;\n"
                "\t\t\telse\n"
                "\t\t\t\tmdwc->ss_phy->flags |= DEVICE_IN_SS_MODE;\n"
                "\t\t}\n"
                "\t}\n",
                "\tfor (i = 0; i < num_ports; i++) {\n"
                "\t\treg = dwc3_msm_read_reg(mdwc->base, USB3_PORTSC + i*0x10);\n"
                "\t\tif ((reg & PORT_PE) && DEV_SUPERSPEED_ANY(reg)) {\n"
                "\t\t\tis_host_ss = true;\n"
                "\t\t\tif (num_ports >= 2 && (i % (num_ports / 2)) &&\n"
                "\t\t\t    mdwc->ss_phy1)\n"
                "\t\t\t\tmdwc->ss_phy1->flags |= DEVICE_IN_SS_MODE;\n"
                "\t\t\telse if (mdwc->ss_phy)\n"
                "\t\t\t\tmdwc->ss_phy->flags |= DEVICE_IN_SS_MODE;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\treq_complete = kzalloc(sizeof(*req_complete), gfp_flags);\n"
                "\n"
                "\tif (!req_complete) {\n"
                "\t\tspin_unlock_irqrestore(&dwc->lock, flags);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\treq_complete = kzalloc(sizeof(*req_complete), GFP_ATOMIC);\n"
                "\n"
                "\tif (!req_complete) {\n"
                "\t\tspin_unlock_irqrestore(&dwc->lock, flags);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "err:\n"
                "\tspin_unlock_irqrestore(&dwc->lock, flags);\n"
                "\tkfree(req_complete);\n"
                "\treturn ret;\n"
                "}\n",
                "err:\n"
                "\tlist_del(&req_complete->list_item);\n"
                "\trequest->complete = req_complete->orig_complete;\n"
                "\tspin_unlock_irqrestore(&dwc->lock, flags);\n"
                "\tkfree(req_complete);\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "\t\trequest->dev = dwc->sysdev;\n"
                "\t\tif (dma_mapping_error(dwc->sysdev,\n"
                "\t\t\t\trequest->mapped_db_reg_phs_addr_lsb))\n"
                "\t\t\tdev_err(mdwc->dev, \"mapping error for db_reg_phs_addr_lsb\\n\");\n"
                "\t}\n",
                "\t\trequest->dev = dwc->sysdev;\n"
                "\t\tif (dma_mapping_error(dwc->sysdev,\n"
                "\t\t\t\trequest->mapped_db_reg_phs_addr_lsb)) {\n"
                "\t\t\tdev_err(mdwc->dev, \"mapping error for db_reg_phs_addr_lsb\\n\");\n"
                "\t\t\trequest->mapped_db_reg_phs_addr_lsb = 0;\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "int usb_gsi_ep_op(struct usb_ep *ep, void *op_data, enum gsi_ep_op op)\n"
                "{\n"
                "\tu32 ret = 0;\n"
                "\tstruct dwc3_ep *dep = to_dwc3_ep(ep);\n",
                "int usb_gsi_ep_op(struct usb_ep *ep, void *op_data, enum gsi_ep_op op)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct dwc3_ep *dep = to_dwc3_ep(ep);\n",
            ),
            (
                "\tdefault:\n"
                "\t\tdev_err(mdwc->dev, \"%s: Invalid opcode GSI EP\\n\", __func__);\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n",
                "\tdefault:\n"
                "\t\tdev_err(mdwc->dev, \"%s: Invalid opcode GSI EP\\n\", __func__);\n"
                "\t\tret = -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n",
            ),
            (
                "\tmdwc->original_ep_ops[dep->number] = ep->ops;\n"
                "\n"
                "\t/* Set new usb ops as we like */\n"
                "\tnew_ep_ops = kzalloc(sizeof(struct usb_ep_ops), GFP_ATOMIC);\n"
                "\tif (!new_ep_ops) {\n"
                "\t\tspin_unlock_irqrestore(&dwc->lock, flags);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\t(*new_ep_ops) = (*ep->ops);\n"
                "\tnew_ep_ops->queue = dwc3_msm_ep_queue;\n"
                "\tep->ops = new_ep_ops;\n"
                "\n"
                "\tif (!request || dep->gsi) {\n"
                "\t\tspin_unlock_irqrestore(&dwc->lock, flags);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * Configure the DBM endpoint if required.\n"
                "\t */\n"
                "\tret = dbm_ep_config(mdwc, dep->number,\n"
                "\t\t\t    bam_opts & MSM_PIPE_ID_MASK,\n"
                "\t\t\t    bam_opts & MSM_PRODUCER,\n"
                "\t\t\t    bam_opts & MSM_DISABLE_WB,\n"
                "\t\t\t    bam_opts & MSM_INTERNAL_MEM,\n"
                "\t\t\t    bam_opts & MSM_ETD_IOC);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(mdwc->dev,\n"
                "\t\t\t\"error %d after calling dbm_ep_config\\n\", ret);\n"
                "\t\tspin_unlock_irqrestore(&dwc->lock, flags);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\t/* Set new usb ops as we like */\n"
                "\tnew_ep_ops = kzalloc(sizeof(struct usb_ep_ops), GFP_ATOMIC);\n"
                "\tif (!new_ep_ops) {\n"
                "\t\tspin_unlock_irqrestore(&dwc->lock, flags);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tmdwc->original_ep_ops[dep->number] = ep->ops;\n"
                "\t(*new_ep_ops) = (*ep->ops);\n"
                "\tnew_ep_ops->queue = dwc3_msm_ep_queue;\n"
                "\tep->ops = new_ep_ops;\n"
                "\n"
                "\tif (!request || dep->gsi) {\n"
                "\t\tspin_unlock_irqrestore(&dwc->lock, flags);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * Configure the DBM endpoint if required.\n"
                "\t */\n"
                "\tret = dbm_ep_config(mdwc, dep->number,\n"
                "\t\t\t    bam_opts & MSM_PIPE_ID_MASK,\n"
                "\t\t\t    bam_opts & MSM_PRODUCER,\n"
                "\t\t\t    bam_opts & MSM_DISABLE_WB,\n"
                "\t\t\t    bam_opts & MSM_INTERNAL_MEM,\n"
                "\t\t\t    bam_opts & MSM_ETD_IOC);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(mdwc->dev,\n"
                "\t\t\t\"error %d after calling dbm_ep_config\\n\", ret);\n"
                "\t\tep->ops = mdwc->original_ep_ops[dep->number];\n"
                "\t\tmdwc->original_ep_ops[dep->number] = NULL;\n"
                "\t\tkfree(new_ep_ops);\n"
                "\t\tspin_unlock_irqrestore(&dwc->lock, flags);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tmdwc->gsi_ev_buff = devm_kzalloc(dwc->dev,\n"
                "\t\tsizeof(*dwc->ev_buf) * mdwc->num_gsi_event_buffers,\n"
                "\t\tGFP_KERNEL);\n",
                "\tmdwc->gsi_ev_buff = devm_kzalloc(dwc->dev,\n"
                "\t\tsizeof(*mdwc->gsi_ev_buff) * mdwc->num_gsi_event_buffers,\n"
                "\t\tGFP_KERNEL);\n",
            ),
            (
                "\tcase DWC3_GSI_EVT_BUF_SETUP:\n"
                "\t\tdev_dbg(mdwc->dev, \"DWC3_GSI_EVT_BUF_SETUP\\n\");\n"
                "\t\tfor (i = 0; i < mdwc->num_gsi_event_buffers; i++) {\n"
                "\t\t\tevt = mdwc->gsi_ev_buff[i];\n"
                "\t\t\tif (!evt)\n"
                "\t\t\t\tbreak;\n",
                "\tcase DWC3_GSI_EVT_BUF_SETUP:\n"
                "\t\tdev_dbg(mdwc->dev, \"DWC3_GSI_EVT_BUF_SETUP\\n\");\n"
                "\t\tif (!mdwc->gsi_ev_buff)\n"
                "\t\t\tbreak;\n"
                "\t\tfor (i = 0; i < mdwc->num_gsi_event_buffers; i++) {\n"
                "\t\t\tevt = mdwc->gsi_ev_buff[i];\n"
                "\t\t\tif (!evt || !evt->buf)\n"
                "\t\t\t\tbreak;\n",
            ),
            (
                "\t\tfor (i = 0; i < mdwc->num_gsi_event_buffers; i++) {\n"
                "\t\t\tevt = mdwc->gsi_ev_buff[i];\n"
                "\t\t\tevt->lpos = 0;\n",
                "\t\tfor (i = 0; i < mdwc->num_gsi_event_buffers; i++) {\n"
                "\t\t\tevt = mdwc->gsi_ev_buff[i];\n"
                "\t\t\tif (!evt)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tevt->lpos = 0;\n",
            ),
            (
                "\t\tfor (i = 0; i < mdwc->num_gsi_event_buffers; i++) {\n"
                "\t\t\tevt = mdwc->gsi_ev_buff[i];\n"
                "\t\t\tif (evt)\n"
                "\t\t\t\tdma_free_coherent(dwc->sysdev, evt->length,\n"
                "\t\t\t\t\t\t\tevt->buf, evt->dma);\n"
                "\t\t}\n",
                "\t\tfor (i = 0; i < mdwc->num_gsi_event_buffers; i++) {\n"
                "\t\t\tevt = mdwc->gsi_ev_buff[i];\n"
                "\t\t\tif (evt && evt->buf) {\n"
                "\t\t\t\tdma_free_coherent(dwc->sysdev, evt->length,\n"
                "\t\t\t\t\t\t\tevt->buf, evt->dma);\n"
                "\t\t\t\tevt->buf = NULL;\n"
                "\t\t\t}\n"
                "\t\t\tmdwc->gsi_ev_buff[i] = NULL;\n"
                "\t\t}\n",
            ),
            (
                "\t\tfor (i = 0; i < num_ports; i++) {\n"
                "\t\t\treg = dwc3_msm_read_reg(mdwc->base,\n"
                "\t\t\t\t\tUSB3_PORTSC + i*0x10);\n"
                "\t\t\tif (reg & PORT_CONNECT) {\n"
                "\t\t\t\tif (DEV_HIGHSPEED(reg) || DEV_FULLSPEED(reg)) {\n"
                "\t\t\t\t\tif (i % (num_ports / 2))\n"
                "\t\t\t\t\t\tmdwc->hs_phy1->flags |=\n"
                "\t\t\t\t\t\t\t\tPHY_HSFS_MODE;\n"
                "\t\t\t\t\telse\n"
                "\t\t\t\t\t\tmdwc->hs_phy->flags |=\n"
                "\t\t\t\t\t\t\t\tPHY_HSFS_MODE;\n"
                "\t\t\t\t} else if (DEV_LOWSPEED(reg)) {\n"
                "\t\t\t\t\tif (i % (num_ports / 2))\n"
                "\t\t\t\t\t\tmdwc->hs_phy1->flags |=\n"
                "\t\t\t\t\t\t\t\tPHY_LS_MODE;\n"
                "\t\t\t\t\telse\n"
                "\t\t\t\t\t\tmdwc->hs_phy->flags |=\n"
                "\t\t\t\t\t\t\t\tPHY_LS_MODE;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n",
                "\t\tfor (i = 0; i < num_ports; i++) {\n"
                "\t\t\treg = dwc3_msm_read_reg(mdwc->base,\n"
                "\t\t\t\t\tUSB3_PORTSC + i*0x10);\n"
                "\t\t\tif (reg & PORT_CONNECT) {\n"
                "\t\t\t\tif (DEV_HIGHSPEED(reg) || DEV_FULLSPEED(reg)) {\n"
                "\t\t\t\t\tif (num_ports >= 2 &&\n"
                "\t\t\t\t\t    (i % (num_ports / 2)) &&\n"
                "\t\t\t\t\t    mdwc->hs_phy1)\n"
                "\t\t\t\t\t\tmdwc->hs_phy1->flags |=\n"
                "\t\t\t\t\t\t\t\tPHY_HSFS_MODE;\n"
                "\t\t\t\t\telse if (mdwc->hs_phy)\n"
                "\t\t\t\t\t\tmdwc->hs_phy->flags |=\n"
                "\t\t\t\t\t\t\t\tPHY_HSFS_MODE;\n"
                "\t\t\t\t} else if (DEV_LOWSPEED(reg)) {\n"
                "\t\t\t\t\tif (num_ports >= 2 &&\n"
                "\t\t\t\t\t    (i % (num_ports / 2)) &&\n"
                "\t\t\t\t\t    mdwc->hs_phy1)\n"
                "\t\t\t\t\t\tmdwc->hs_phy1->flags |=\n"
                "\t\t\t\t\t\t\t\tPHY_LS_MODE;\n"
                "\t\t\t\t\telse if (mdwc->hs_phy)\n"
                "\t\t\t\t\t\tmdwc->hs_phy->flags |=\n"
                "\t\t\t\t\t\t\t\tPHY_LS_MODE;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "\tif (!mdwc->in_host_mode) {\n"
                "\t\tevt = dwc->ev_buf;\n"
                "\t\tif ((evt->flags & DWC3_EVENT_PENDING)) {\n",
                "\tif (!mdwc->in_host_mode) {\n"
                "\t\tevt = dwc->ev_buf;\n"
                "\t\tif (evt && (evt->flags & DWC3_EVENT_PENDING)) {\n",
            ),
            (
                "\tif (is_cdp && mdwc->vbus_active && !mdwc->check_eud_state) {\n"
                "\t\tdev_dbg(mdwc->dev, \"Connected to CDP, pull DP up\\n\");\n"
                "\t\tmdwc->hs_phy->charger_detect(mdwc->hs_phy);\n"
                "\t}\n",
                "\tif (is_cdp && mdwc->vbus_active && !mdwc->check_eud_state &&\n"
                "\t    mdwc->hs_phy && mdwc->hs_phy->charger_detect) {\n"
                "\t\tdev_dbg(mdwc->dev, \"Connected to CDP, pull DP up\\n\");\n"
                "\t\tmdwc->hs_phy->charger_detect(mdwc->hs_phy);\n"
                "\t}\n",
            ),
            (
                "\tint idx, extcon_cnt, ret = 0;\n"
                "\tbool check_vbus_state, check_id_state, phandle_found = false;\n"
                "\n"
                "\textcon_cnt = of_count_phandle_with_args(node, \"extcon\", NULL);\n"
                "\tif (extcon_cnt < 0) {\n"
                "\t\tdev_err(mdwc->dev, \"of_count_phandle_with_args failed\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tmdwc->extcon = devm_kcalloc(mdwc->dev, extcon_cnt,\n"
                "\t\t\t\t\tsizeof(*mdwc->extcon), GFP_KERNEL);\n"
                "\tif (!mdwc->extcon)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tfor (idx = 0; idx < extcon_cnt; idx++) {\n"
                "\t\tedev = extcon_get_edev_by_phandle(mdwc->dev, idx);\n"
                "\t\tif (IS_ERR(edev) && PTR_ERR(edev) != -ENODEV)\n"
                "\t\t\treturn PTR_ERR(edev);\n"
                "\n"
                "\t\tif (IS_ERR_OR_NULL(edev))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tcheck_vbus_state = check_id_state = true;\n"
                "\t\tphandle_found = true;\n"
                "\n"
                "\t\tmdwc->extcon[idx].mdwc = mdwc;\n"
                "\t\tmdwc->extcon[idx].edev = edev;\n"
                "\t\tmdwc->extcon[idx].idx = idx;\n"
                "\n"
                "\t\tmdwc->extcon[idx].vbus_nb.notifier_call =\n"
                "\t\t\t\t\t\tdwc3_msm_vbus_notifier;\n"
                "\t\tret = extcon_register_notifier(edev, EXTCON_USB,\n"
                "\t\t\t\t\t\t&mdwc->extcon[idx].vbus_nb);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tcheck_vbus_state = false;\n"
                "\n"
                "\t\tmdwc->extcon[idx].id_nb.notifier_call = dwc3_msm_id_notifier;\n"
                "\t\tret = extcon_register_notifier(edev, EXTCON_USB_HOST,\n"
                "\t\t\t\t\t\t&mdwc->extcon[idx].id_nb);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tcheck_id_state = false;\n",
                "\tint idx, j, extcon_cnt, ret = 0;\n"
                "\tbool check_vbus_state, check_id_state, phandle_found = false;\n"
                "\n"
                "\textcon_cnt = of_count_phandle_with_args(node, \"extcon\", NULL);\n"
                "\tif (extcon_cnt < 0) {\n"
                "\t\tdev_err(mdwc->dev, \"of_count_phandle_with_args failed\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tmdwc->extcon = devm_kcalloc(mdwc->dev, extcon_cnt,\n"
                "\t\t\t\t\tsizeof(*mdwc->extcon), GFP_KERNEL);\n"
                "\tif (!mdwc->extcon)\n"
                "\t\treturn -ENOMEM;\n"
                "\tmdwc->extcon_cnt = extcon_cnt;\n"
                "\n"
                "\tfor (idx = 0; idx < extcon_cnt; idx++) {\n"
                "\t\tedev = extcon_get_edev_by_phandle(mdwc->dev, idx);\n"
                "\t\tif (IS_ERR(edev) && PTR_ERR(edev) != -ENODEV) {\n"
                "\t\t\tret = PTR_ERR(edev);\n"
                "\t\t\tfor (j = 0; j < idx; j++) {\n"
                "\t\t\t\tif (!mdwc->extcon[j].edev)\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\tif (mdwc->extcon[j].vbus_nb.notifier_call)\n"
                "\t\t\t\t\textcon_unregister_notifier(\n"
                "\t\t\t\t\t\tmdwc->extcon[j].edev,\n"
                "\t\t\t\t\t\tEXTCON_USB,\n"
                "\t\t\t\t\t\t&mdwc->extcon[j].vbus_nb);\n"
                "\t\t\t\tif (mdwc->extcon[j].id_nb.notifier_call)\n"
                "\t\t\t\t\textcon_unregister_notifier(\n"
                "\t\t\t\t\t\tmdwc->extcon[j].edev,\n"
                "\t\t\t\t\t\tEXTCON_USB_HOST,\n"
                "\t\t\t\t\t\t&mdwc->extcon[j].id_nb);\n"
                "\t\t\t\tmdwc->extcon[j].edev = NULL;\n"
                "\t\t\t}\n"
                "\t\t\tmdwc->extcon_cnt = 0;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (IS_ERR_OR_NULL(edev))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tcheck_vbus_state = check_id_state = true;\n"
                "\t\tphandle_found = true;\n"
                "\n"
                "\t\tmdwc->extcon[idx].mdwc = mdwc;\n"
                "\t\tmdwc->extcon[idx].edev = edev;\n"
                "\t\tmdwc->extcon[idx].idx = idx;\n"
                "\n"
                "\t\tmdwc->extcon[idx].vbus_nb.notifier_call =\n"
                "\t\t\t\t\t\tdwc3_msm_vbus_notifier;\n"
                "\t\tret = extcon_register_notifier(edev, EXTCON_USB,\n"
                "\t\t\t\t\t\t&mdwc->extcon[idx].vbus_nb);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tmdwc->extcon[idx].vbus_nb.notifier_call = NULL;\n"
                "\t\t\tcheck_vbus_state = false;\n"
                "\t\t}\n"
                "\n"
                "\t\tmdwc->extcon[idx].id_nb.notifier_call = dwc3_msm_id_notifier;\n"
                "\t\tret = extcon_register_notifier(edev, EXTCON_USB_HOST,\n"
                "\t\t\t\t\t\t&mdwc->extcon[idx].id_nb);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tmdwc->extcon[idx].id_nb.notifier_call = NULL;\n"
                "\t\t\tcheck_id_state = false;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!phandle_found) {\n"
                "\t\tdev_err(mdwc->dev, \"no extcon device found\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n",
                "\tif (!phandle_found) {\n"
                "\t\tdev_err(mdwc->dev, \"no extcon device found\\n\");\n"
                "\t\tmdwc->extcon_cnt = 0;\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n",
            ),
            (
                "\tvv_svs = kzalloc(count * 2 * sizeof(*vv_svs), GFP_KERNEL);\n"
                "\tif (!vv_svs)\n"
                "\t\treturn -ENOMEM;\n",
                "\tvv_svs = kzalloc(count * 2 * sizeof(*vv_svs), GFP_KERNEL);\n"
                "\tif (!vv_svs) {\n"
                "\t\tkfree(vv_nom);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\tif (mdwc->num_gsi_event_buffers) {\n"
                "\t\tof_get_property(node, \"qcom,gsi-reg-offset\", &size);\n"
                "\t\tif (size) {\n"
                "\t\t\tmdwc->gsi_reg = devm_kzalloc(dev, size, GFP_KERNEL);\n"
                "\t\t\tif (!mdwc->gsi_reg)\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\n"
                "\t\t\tmdwc->gsi_reg_offset_cnt =\n"
                "\t\t\t\t\t(size / sizeof(*mdwc->gsi_reg));\n"
                "\t\t\tif (mdwc->gsi_reg_offset_cnt != GSI_REG_MAX) {\n"
                "\t\t\t\tdev_err(dev, \"invalid reg offset count\\n\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tof_property_read_u32_array(dev->of_node,\n"
                "\t\t\t\t\"qcom,gsi-reg-offset\", mdwc->gsi_reg,\n"
                "\t\t\t\tmdwc->gsi_reg_offset_cnt);\n"
                "\t\t} else {\n"
                "\t\t\tdev_err(dev, \"err provide qcom,gsi-reg-offset\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (mdwc->num_gsi_event_buffers) {\n"
                "\t\tsize = 0;\n"
                "\t\tof_get_property(node, \"qcom,gsi-reg-offset\", &size);\n"
                "\t\tif (size) {\n"
                "\t\t\tmdwc->gsi_reg = devm_kzalloc(dev, size, GFP_KERNEL);\n"
                "\t\t\tif (!mdwc->gsi_reg) {\n"
                "\t\t\t\tret = -ENOMEM;\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tmdwc->gsi_reg_offset_cnt =\n"
                "\t\t\t\t\t(size / sizeof(*mdwc->gsi_reg));\n"
                "\t\t\tif (mdwc->gsi_reg_offset_cnt != GSI_REG_MAX) {\n"
                "\t\t\t\tdev_err(dev, \"invalid reg offset count\\n\");\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto err;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tof_property_read_u32_array(dev->of_node,\n"
                "\t\t\t\t\"qcom,gsi-reg-offset\", mdwc->gsi_reg,\n"
                "\t\t\t\tmdwc->gsi_reg_offset_cnt);\n"
                "\t\t} else {\n"
                "\t\t\tdev_err(dev, \"err provide qcom,gsi-reg-offset\\n\");\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (!mdwc->dwc3) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to get dwc3 platform device\\n\");\n"
                "\t\tgoto put_dwc3;\n"
                "\t}\n",
                "\tif (!mdwc->dwc3) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to get dwc3 platform device\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto put_dwc3;\n"
                "\t}\n",
            ),
            (
                "\tdwc = platform_get_drvdata(mdwc->dwc3);\n"
                "\tif (!dwc) {\n"
                "\t\tdev_err(&pdev->dev, \"Failed to get dwc3 device\\n\");\n"
                "\t\tgoto put_dwc3;\n"
                "\t}\n",
                "\tdwc = platform_get_drvdata(mdwc->dwc3);\n"
                "\tif (!dwc) {\n"
                "\t\tdev_err(&pdev->dev, \"Failed to get dwc3 device\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto put_dwc3;\n"
                "\t}\n",
            ),
            (
                "\tif (mdwc->dual_port && dwc->dr_mode != USB_DR_MODE_HOST) {\n"
                "\t\tdev_err(&pdev->dev, \"Dual port not allowed for DRD core\\n\");\n"
                "\t\tgoto put_dwc3;\n"
                "\t}\n",
                "\tif (mdwc->dual_port && dwc->dr_mode != USB_DR_MODE_HOST) {\n"
                "\t\tdev_err(&pdev->dev, \"Dual port not allowed for DRD core\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto put_dwc3;\n"
                "\t}\n",
            ),
            (
                "\tusb_role_switch_unregister(mdwc->role_switch);\n"
                "\tof_node_put(mdwc->ss_redriver_node);\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_mode);\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_speed);\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_bus_vote);\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_usb_data_enabled);\n",
                "\tusb_role_switch_unregister(mdwc->role_switch);\n"
                "\tif (mdwc->extcon) {\n"
                "\t\tfor (i = 0; i < mdwc->extcon_cnt; i++) {\n"
                "\t\t\tif (!mdwc->extcon[i].edev)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tif (mdwc->extcon[i].vbus_nb.notifier_call)\n"
                "\t\t\t\textcon_unregister_notifier(\n"
                "\t\t\t\t\tmdwc->extcon[i].edev, EXTCON_USB,\n"
                "\t\t\t\t\t&mdwc->extcon[i].vbus_nb);\n"
                "\t\t\tif (mdwc->extcon[i].id_nb.notifier_call)\n"
                "\t\t\t\textcon_unregister_notifier(\n"
                "\t\t\t\t\tmdwc->extcon[i].edev, EXTCON_USB_HOST,\n"
                "\t\t\t\t\t&mdwc->extcon[i].id_nb);\n"
                "\t\t}\n"
                "\t}\n"
                "\tof_node_put(mdwc->ss_redriver_node);\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_orientation);\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_mode);\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_speed);\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_bus_vote);\n"
                "\tdevice_remove_file(&pdev->dev, &dev_attr_usb_data_enabled);\n",
            ),
            (
                "\tcancel_delayed_work_sync(&mdwc->perf_vote_work);\n"
                "\tcancel_delayed_work_sync(&mdwc->sm_work);\n",
                "\tcancel_work_sync(&mdwc->resume_work);\n"
                "\tcancel_work_sync(&mdwc->restart_usb_work);\n"
                "\tcancel_work_sync(&mdwc->vbus_draw_work);\n"
                "\tcancel_delayed_work_sync(&mdwc->sdp_check);\n"
                "\tcancel_delayed_work_sync(&mdwc->perf_vote_work);\n"
                "\tcancel_delayed_work_sync(&mdwc->sm_work);\n",
            ),
            (
                "\tif (mdwc->wakeup_irq[SS_PHY_IRQ_1].irq)\n"
                "\t\tdisable_irq(mdwc->wakeup_irq[SS_PHY_IRQ_1].irq);\n"
                "\tdisable_irq(mdwc->wakeup_irq[PWR_EVNT_IRQ].irq);\n"
                "\n"
                "\tclk_disable_unprepare(mdwc->utmi_clk);\n"
                "\tclk_set_rate(mdwc->core_clk, 19200000);\n"
                "\tclk_disable_unprepare(mdwc->core_clk);\n"
                "\tclk_disable_unprepare(mdwc->iface_clk);\n"
                "\tclk_disable_unprepare(mdwc->sleep_clk);\n"
                "\tclk_disable_unprepare(mdwc->xo_clk);\n",
                "\tif (mdwc->wakeup_irq[SS_PHY_IRQ_1].irq)\n"
                "\t\tdisable_irq(mdwc->wakeup_irq[SS_PHY_IRQ_1].irq);\n"
                "\tif (mdwc->wakeup_irq[PWR_EVNT_IRQ].irq)\n"
                "\t\tdisable_irq(mdwc->wakeup_irq[PWR_EVNT_IRQ].irq);\n"
                "\n"
                "\tclk_disable_unprepare(mdwc->utmi_clk);\n"
                "\tclk_set_rate(mdwc->core_clk, 19200000);\n"
                "\tclk_disable_unprepare(mdwc->core_clk);\n"
                "\tclk_disable_unprepare(mdwc->iface_clk);\n"
                "\tclk_disable_unprepare(mdwc->sleep_clk);\n"
                "\tclk_disable_unprepare(mdwc->bus_aggr_clk);\n"
                "\tclk_disable_unprepare(mdwc->noc_aggr_clk);\n"
                "\tclk_disable_unprepare(mdwc->noc_sys_clk);\n"
                "\tclk_disable_unprepare(mdwc->noc_aggr_south_clk);\n"
                "\tclk_disable_unprepare(mdwc->noc_aggr_north_clk);\n"
                "\tclk_disable_unprepare(mdwc->xo_clk);\n",
            ),
            (
                "\t\t\tdbg_event(0xFF, \"XHCIResume\", 0);\n"
                "\t\t\tif (dwc)\n"
                "\t\t\t\tpm_runtime_resume(&dwc->xhci->dev);\n",
                "\t\t\tdbg_event(0xFF, \"XHCIResume\", 0);\n"
                "\t\t\tif (dwc && dwc->xhci)\n"
                "\t\t\t\tpm_runtime_resume(&dwc->xhci->dev);\n",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/usb/dwc3/dwc3-qcom.c — clk/GDSC leaks, ACPI core leak, NULL res
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/dwc3/dwc3-qcom.c",
        "/* COS17_R5_DWC3_QCOM_FIX */",
        "dwc3-qcom.c fix clk/gdsc unwind & error clobber, ACPI device leak, NULL res, and remove gdsc/clk",
        [
            (
                "\tfor (i = 0; i < qcom->num_clocks; i++) {\n"
                "\t\tstruct clk\t*clk;\n"
                "\n"
                "\t\tclk = of_clk_get(np, i);\n"
                "\t\tif (IS_ERR(clk)) {\n"
                "\t\t\twhile (--i >= 0)\n"
                "\t\t\t\tclk_put(qcom->clks[i]);\n"
                "\t\t\treturn PTR_ERR(clk);\n"
                "\t\t}\n"
                "\n"
                "\t\tret = clk_prepare_enable(clk);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\twhile (--i >= 0) {\n"
                "\t\t\t\tclk_disable_unprepare(qcom->clks[i]);\n"
                "\t\t\t\tclk_put(qcom->clks[i]);\n"
                "\t\t\t}\n"
                "\t\t\tclk_put(clk);\n"
                "\n"
                "\t\t\tif (qcom->gdsc) {\n"
                "\t\t\t\tret = regulator_disable(qcom->gdsc);\n"
                "\t\t\t\tif (ret) {\n"
                "\t\t\t\t\tdev_err(qcom->dev, \"unable to disable usb3 gdsc\\n\");\n"
                "\t\t\t\t\treturn ret;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
                "\tfor (i = 0; i < qcom->num_clocks; i++) { /* COS17_R5_DWC3_QCOM_FIX */\n"
                "\t\tstruct clk\t*clk;\n"
                "\n"
                "\t\tclk = of_clk_get(np, i);\n"
                "\t\tif (IS_ERR(clk)) {\n"
                "\t\t\tret = PTR_ERR(clk);\n"
                "\t\t\twhile (--i >= 0) {\n"
                "\t\t\t\tclk_disable_unprepare(qcom->clks[i]);\n"
                "\t\t\t\tclk_put(qcom->clks[i]);\n"
                "\t\t\t}\n"
                "\t\t\tif (qcom->gdsc && regulator_disable(qcom->gdsc))\n"
                "\t\t\t\tdev_err(qcom->dev, \"unable to disable usb3 gdsc\\n\");\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\tret = clk_prepare_enable(clk);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\twhile (--i >= 0) {\n"
                "\t\t\t\tclk_disable_unprepare(qcom->clks[i]);\n"
                "\t\t\t\tclk_put(qcom->clks[i]);\n"
                "\t\t\t}\n"
                "\t\t\tclk_put(clk);\n"
                "\n"
                "\t\t\tif (qcom->gdsc && regulator_disable(qcom->gdsc))\n"
                "\t\t\t\tdev_err(qcom->dev, \"unable to disable usb3 gdsc\\n\");\n"
                "\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
            (
                "\tchild_res = kcalloc(2, sizeof(*child_res), GFP_KERNEL);\n"
                "\tif (!child_res)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tres = platform_get_resource(pdev, IORESOURCE_MEM, 0);\n"
                "\tif (!res) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to get memory resource\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tchild_res[0].flags = res->flags;\n"
                "\tchild_res[0].start = res->start;\n"
                "\tchild_res[0].end = child_res[0].start +\n"
                "\t\tqcom->acpi_pdata->dwc3_core_base_size;\n"
                "\n"
                "\tirq = platform_get_irq(pdev, 0);\n"
                "\tchild_res[1].flags = IORESOURCE_IRQ;\n"
                "\tchild_res[1].start = child_res[1].end = irq;\n"
                "\n"
                "\tret = platform_device_add_resources(qcom->dwc3, child_res, 2);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to add resources\\n\");\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tret = platform_device_add_properties(qcom->dwc3,\n"
                "\t\t\t\t\t     dwc3_qcom_acpi_properties);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to add properties\\n\");\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tret = platform_device_add(qcom->dwc3);\n"
                "\tif (ret)\n"
                "\t\tdev_err(&pdev->dev, \"failed to add device\\n\");\n"
                "\n"
                "out:\n"
                "\tkfree(child_res);\n"
                "\treturn ret;\n"
                "}\n",
                "\tchild_res = kcalloc(2, sizeof(*child_res), GFP_KERNEL);\n"
                "\tif (!child_res) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto out_put;\n"
                "\t}\n"
                "\n"
                "\tres = platform_get_resource(pdev, IORESOURCE_MEM, 0);\n"
                "\tif (!res) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to get memory resource\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tchild_res[0].flags = res->flags;\n"
                "\tchild_res[0].start = res->start;\n"
                "\tchild_res[0].end = child_res[0].start +\n"
                "\t\tqcom->acpi_pdata->dwc3_core_base_size;\n"
                "\n"
                "\tirq = platform_get_irq(pdev, 0);\n"
                "\tif (irq < 0) {\n"
                "\t\tret = irq;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tchild_res[1].flags = IORESOURCE_IRQ;\n"
                "\tchild_res[1].start = child_res[1].end = irq;\n"
                "\n"
                "\tret = platform_device_add_resources(qcom->dwc3, child_res, 2);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to add resources\\n\");\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tret = platform_device_add_properties(qcom->dwc3,\n"
                "\t\t\t\t\t     dwc3_qcom_acpi_properties);\n"
                "\tif (ret < 0) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to add properties\\n\");\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tret = platform_device_add(qcom->dwc3);\n"
                "\tif (ret) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to add device\\n\");\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tkfree(child_res);\n"
                "\treturn 0;\n"
                "\n"
                "out:\n"
                "\tkfree(child_res);\n"
                "out_put:\n"
                "\tplatform_device_put(qcom->dwc3);\n"
                "\tqcom->dwc3 = NULL;\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "\tres = platform_get_resource(pdev, IORESOURCE_MEM, 0);\n"
                "\n"
                "\tif (np) {\n"
                "\t\tparent_res = res;\n"
                "\t} else {\n"
                "\t\tmemcpy(&local_res, res, sizeof(struct resource));\n"
                "\t\tparent_res = &local_res;\n"
                "\n"
                "\t\tparent_res->start = res->start +\n"
                "\t\t\tqcom->acpi_pdata->qscratch_base_offset;\n"
                "\t\tparent_res->end = parent_res->start +\n"
                "\t\t\tqcom->acpi_pdata->qscratch_base_size;\n"
                "\t}\n"
                "\n"
                "\tqcom->qscratch_base = devm_ioremap_resource(dev, parent_res);\n"
                "\tif (IS_ERR(qcom->qscratch_base)) {\n"
                "\t\tdev_err(dev, \"failed to map qscratch, err=%d\\n\", ret);\n"
                "\t\tret = PTR_ERR(qcom->qscratch_base);\n"
                "\t\tgoto clk_disable;\n"
                "\t}\n",
                "\tres = platform_get_resource(pdev, IORESOURCE_MEM, 0);\n"
                "\tif (!res) {\n"
                "\t\tdev_err(dev, \"failed to get memory resource\\n\");\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto clk_disable;\n"
                "\t}\n"
                "\n"
                "\tif (np) {\n"
                "\t\tparent_res = res;\n"
                "\t} else {\n"
                "\t\tmemcpy(&local_res, res, sizeof(struct resource));\n"
                "\t\tparent_res = &local_res;\n"
                "\n"
                "\t\tparent_res->start = res->start +\n"
                "\t\t\tqcom->acpi_pdata->qscratch_base_offset;\n"
                "\t\tparent_res->end = parent_res->start +\n"
                "\t\t\tqcom->acpi_pdata->qscratch_base_size;\n"
                "\t}\n"
                "\n"
                "\tqcom->qscratch_base = devm_ioremap_resource(dev, parent_res);\n"
                "\tif (IS_ERR(qcom->qscratch_base)) {\n"
                "\t\tret = PTR_ERR(qcom->qscratch_base);\n"
                "\t\tdev_err(dev, \"failed to map qscratch, err=%d\\n\", ret);\n"
                "\t\tgoto clk_disable;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = qcom->num_clocks - 1; i >= 0; i--) {\n"
                "\t\tclk_disable_unprepare(qcom->clks[i]);\n"
                "\t\tclk_put(qcom->clks[i]);\n"
                "\t}\n"
                "\tqcom->num_clocks = 0;\n"
                "\n"
                "\tpm_runtime_allow(dev);\n"
                "\tpm_runtime_disable(dev);\n",
                "\tfor (i = qcom->num_clocks - 1; i >= 0; i--) {\n"
                "\t\tif (!qcom->is_suspended)\n"
                "\t\t\tclk_disable_unprepare(qcom->clks[i]);\n"
                "\t\tclk_put(qcom->clks[i]);\n"
                "\t}\n"
                "\tqcom->num_clocks = 0;\n"
                "\tif (qcom->gdsc && regulator_disable(qcom->gdsc))\n"
                "\t\tdev_err(qcom->dev, \"unable to disable usb3 gdsc\\n\");\n"
                "\n"
                "\tpm_runtime_allow(dev);\n"
                "\tpm_runtime_disable(dev);\n",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/usb/dwc3/ep0.c — reset trb_enqueue & ep0_bounced on stall/restart
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/dwc3/ep0.c",
        "/* COS17_R5_DWC3_EP0_FIX */",
        "dwc3/ep0.c reset trb_enqueue and ep0_bounced in dwc3_ep0_stall_and_restart",
        [
            (
                "\t/* reinitialize physical ep1 */\n"
                "\tdep = dwc->eps[1];\n"
                "\tdep->flags = DWC3_EP_ENABLED;\n"
                "\n"
                "\t/* stall is always issued on EP0 */\n"
                "\tdep = dwc->eps[0];\n"
                "\t__dwc3_gadget_ep_set_halt(dep, 1, false);\n"
                "\tdep->flags = DWC3_EP_ENABLED;\n"
                "\tdwc->delayed_status = false;\n",
                "\t/* reinitialize physical ep1 */\n"
                "\tdep = dwc->eps[1];\n"
                "\tdep->flags = DWC3_EP_ENABLED;\n"
                "\tdep->trb_enqueue = 0; /* COS17_R5_DWC3_EP0_FIX */\n"
                "\n"
                "\t/* stall is always issued on EP0 */\n"
                "\tdep = dwc->eps[0];\n"
                "\t__dwc3_gadget_ep_set_halt(dep, 1, false);\n"
                "\tdep->flags = DWC3_EP_ENABLED;\n"
                "\tdep->trb_enqueue = 0;\n"
                "\tdwc->ep0_bounced = false;\n"
                "\tdwc->delayed_status = false;\n",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/usb/dwc3/gadget.c — NULL dep/evt checks & cancel remote_wakeup_work
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/dwc3/gadget.c",
        "/* COS17_R5_DWC3_GADGET_FIX */",
        "dwc3/gadget.c guard NULL dwc->eps[]/evt and cancel remote_wakeup_work in exit",
        [
            (
                "\t\tfor (i = 0; i < DWC3_ENDPOINTS_NUM; i++) {\n"
                "\t\t\tdep = dwc->eps[i];\n"
                "\n"
                "\t\t\tif (!(dep->flags & DWC3_EP_ENABLED))\n"
                "\t\t\t\tcontinue;\n",
                "\t\tfor (i = 0; i < DWC3_ENDPOINTS_NUM; i++) {\n"
                "\t\t\tdep = dwc->eps[i];\n"
                "\t\t\tif (!dep) /* COS17_R5_DWC3_GADGET_FIX */\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\tif (!(dep->flags & DWC3_EP_ENABLED))\n"
                "\t\t\t\tcontinue;\n",
            ),
            (
                "\tdep = dwc->eps[epnum];\n"
                "\n"
                "\tif (!(dep->flags & DWC3_EP_ENABLED)) {\n",
                "\tdep = dwc->eps[epnum];\n"
                "\tif (!dep)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!(dep->flags & DWC3_EP_ENABLED)) {\n",
            ),
            (
                "static irqreturn_t dwc3_thread_interrupt(int irq, void *_evt)\n"
                "{\n"
                "\tstruct dwc3_event_buffer *evt = _evt;\n"
                "\tstruct dwc3 *dwc = evt->dwc;\n"
                "\tunsigned long flags;\n"
                "\tirqreturn_t ret = IRQ_NONE;\n"
                "\tktime_t start_time;\n"
                "\n"
                "\tstart_time = ktime_get();\n",
                "static irqreturn_t dwc3_thread_interrupt(int irq, void *_evt)\n"
                "{\n"
                "\tstruct dwc3_event_buffer *evt = _evt;\n"
                "\tstruct dwc3 *dwc;\n"
                "\tunsigned long flags;\n"
                "\tirqreturn_t ret = IRQ_NONE;\n"
                "\tktime_t start_time;\n"
                "\n"
                "\tif (!evt)\n"
                "\t\treturn IRQ_NONE;\n"
                "\n"
                "\tdwc = evt->dwc;\n"
                "\tstart_time = ktime_get();\n",
            ),
            (
                "void dwc3_gadget_exit(struct dwc3 *dwc)\n"
                "{\n"
                "\tusb_del_gadget_udc(&dwc->gadget);\n"
                "\tdwc3_gadget_free_endpoints(dwc);\n",
                "void dwc3_gadget_exit(struct dwc3 *dwc)\n"
                "{\n"
                "\tcancel_work_sync(&dwc->remote_wakeup_work);\n"
                "\tusb_del_gadget_udc(&dwc->gadget);\n"
                "\tdwc3_gadget_free_endpoints(dwc);\n",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/usb/dwc3/host.c — clear dangling dwc->xhci on error
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/dwc3/host.c",
        "/* COS17_R5_DWC3_HOST_FIX */",
        "dwc3/host.c clear dangling dwc->xhci pointer on dwc3_host_init failure",
        [
            (
                "\treturn 0;\n"
                "err:\n"
                "\tplatform_device_put(xhci);\n"
                "\treturn ret;\n"
                "}\n",
                "\treturn 0;\n"
                "err:\n"
                "\tplatform_device_put(xhci);\n"
                "\tdwc->xhci = NULL; /* COS17_R5_DWC3_HOST_FIX */\n"
                "\treturn ret;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/usb/phy/phy-generic.c — vcc disable on clk err & drvdata before register
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/phy/phy-generic.c",
        "/* COS17_R5_USB_PHY_GENERIC_FIX */",
        "phy-generic.c fix vcc regulator leak on clk error and drvdata/otg->state init order",
        [
            (
                "\tif (!IS_ERR(nop->clk)) {\n"
                "\t\tret = clk_prepare_enable(nop->clk);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t}\n",
                "\tif (!IS_ERR(nop->clk)) {\n"
                "\t\tret = clk_prepare_enable(nop->clk);\n"
                "\t\tif (ret) { /* COS17_R5_USB_PHY_GENERIC_FIX */\n"
                "\t\t\tif (!IS_ERR(nop->vcc))\n"
                "\t\t\t\tregulator_disable(nop->vcc);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (nop->gpiod_vbus) {\n"
                "\t\terr = devm_request_threaded_irq(&pdev->dev,\n"
                "\t\t\t\t\t\tgpiod_to_irq(nop->gpiod_vbus),\n"
                "\t\t\t\t\t\tNULL, nop_gpio_vbus_thread,\n"
                "\t\t\t\t\t\tVBUS_IRQ_FLAGS, \"vbus_detect\",\n"
                "\t\t\t\t\t\tnop);\n"
                "\t\tif (err) {\n"
                "\t\t\tdev_err(&pdev->dev, \"can't request irq %i, err: %d\\n\",\n"
                "\t\t\t\tgpiod_to_irq(nop->gpiod_vbus), err);\n"
                "\t\t\treturn err;\n"
                "\t\t}\n"
                "\t\tnop->phy.otg->state = gpiod_get_value(nop->gpiod_vbus) ?\n"
                "\t\t\tOTG_STATE_B_PERIPHERAL : OTG_STATE_B_IDLE;\n"
                "\t}\n"
                "\n"
                "\tnop->phy.init\t\t= usb_gen_phy_init;\n"
                "\tnop->phy.shutdown\t= usb_gen_phy_shutdown;\n"
                "\n"
                "\terr = usb_add_phy_dev(&nop->phy);\n"
                "\tif (err) {\n"
                "\t\tdev_err(&pdev->dev, \"can't register transceiver, err: %d\\n\",\n"
                "\t\t\terr);\n"
                "\t\treturn err;\n"
                "\t}\n"
                "\n"
                "\tplatform_set_drvdata(pdev, nop);\n",
                "\tnop->phy.init\t\t= usb_gen_phy_init;\n"
                "\tnop->phy.shutdown\t= usb_gen_phy_shutdown;\n"
                "\tplatform_set_drvdata(pdev, nop);\n"
                "\n"
                "\tif (nop->gpiod_vbus) {\n"
                "\t\tnop->phy.otg->state = gpiod_get_value(nop->gpiod_vbus) ?\n"
                "\t\t\tOTG_STATE_B_PERIPHERAL : OTG_STATE_B_IDLE;\n"
                "\t\terr = devm_request_threaded_irq(&pdev->dev,\n"
                "\t\t\t\t\t\tgpiod_to_irq(nop->gpiod_vbus),\n"
                "\t\t\t\t\t\tNULL, nop_gpio_vbus_thread,\n"
                "\t\t\t\t\t\tVBUS_IRQ_FLAGS, \"vbus_detect\",\n"
                "\t\t\t\t\t\tnop);\n"
                "\t\tif (err) {\n"
                "\t\t\tdev_err(&pdev->dev, \"can't request irq %i, err: %d\\n\",\n"
                "\t\t\t\tgpiod_to_irq(nop->gpiod_vbus), err);\n"
                "\t\t\treturn err;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\terr = usb_add_phy_dev(&nop->phy);\n"
                "\tif (err) {\n"
                "\t\tdev_err(&pdev->dev, \"can't register transceiver, err: %d\\n\",\n"
                "\t\t\terr);\n"
                "\t\treturn err;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 10. drivers/usb/phy/phy-msm-snps-hs.c — preserves COS17_SNPS_HS_IOREMAP_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/phy/phy-msm-snps-hs.c",
        "/* COS17_R5_PHY_SNPS_HS_FIX */",
        "phy-msm-snps-hs.c remove unbalanced duplicate ref_clk_src disable in msm_hsphy_remove",
        [
            (
                "\tusb_remove_phy(&phy->phy);\n"
                "\tclk_disable_unprepare(phy->ref_clk_src);\n"
                "\n"
                "\tmsm_hsphy_enable_clocks(phy, false);\n"
                "\tmsm_hsphy_enable_power(phy, false);\n",
                "\tusb_remove_phy(&phy->phy); /* COS17_R5_PHY_SNPS_HS_FIX */\n"
                "\n"
                "\tmsm_hsphy_enable_clocks(phy, false);\n"
                "\tmsm_hsphy_enable_power(phy, false);\n",
            ),
        ],
    )

    # =========================================================================
    # 11. drivers/usb/phy/phy-msm-ssusb-qmp.c — ldo_enable, reset ret, ioremap, stale size
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/phy/phy-msm-ssusb-qmp.c",
        "/* COS17_R5_PHY_SSUSB_QMP_FIX */",
        "phy-msm-ssusb-qmp.c fix ldo_enable unwind/state/ret, reset ret clobber, ioremap NULL ret, stale DT size",
        [
            (
                "static int msm_ssusb_qmp_ldo_enable(struct msm_ssphy_qmp *phy, int on)\n"
                "{\n"
                "\tint min, rc = 0;\n"
                "\n"
                "\tdev_dbg(phy->phy.dev, \"reg (%s)\\n\", on ? \"HPM\" : \"LPM\");\n"
                "\n"
                "\tif (phy->power_enabled == on) {\n"
                "\t\tdev_dbg(phy->phy.dev, \"PHYs' regulators status %d\\n\",\n"
                "\t\t\tphy->power_enabled);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tphy->power_enabled = on;\n"
                "\n"
                "\tmin = on ? 1 : 0; /* low or none? */\n"
                "\n"
                "\tif (!on)\n"
                "\t\tgoto disable_regulators;\n"
                "\n"
                "\trc = regulator_set_load(phy->vdd, phy->vdd_max_uA);\n"
                "\tif (rc < 0) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set HPM of %s\\n\", \"vdd\");\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = regulator_set_voltage(phy->vdd, phy->vdd_levels[min],\n"
                "\t\t\t\t    phy->vdd_levels[2]);\n"
                "\tif (rc) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set voltage for %s\\n\", \"vdd\");\n"
                "\t\tgoto put_vdd_lpm;\n"
                "\t}\n"
                "\n"
                "\tdev_dbg(phy->phy.dev, \"min_vol:%d max_vol:%d\\n\",\n"
                "\t\tphy->vdd_levels[min], phy->vdd_levels[2]);\n"
                "\n"
                "\trc = regulator_enable(phy->vdd);\n"
                "\tif (rc) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to enable %s\\n\", \"vdd\");\n"
                "\t\tgoto unconfig_vdd;\n"
                "\t}\n"
                "\n"
                "\trc = regulator_set_load(phy->core_ldo, phy->core_max_uA);\n"
                "\tif (rc < 0) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set HPM of %s\\n\", \"core_ldo\");\n"
                "\t\tgoto disable_vdd;\n"
                "\t}\n"
                "\n"
                "\trc = regulator_set_voltage(phy->core_ldo,\n"
                "\t\t\tphy->core_voltage_levels[CORE_LEVEL_MIN],\n"
                "\t\t\tphy->core_voltage_levels[CORE_LEVEL_MAX]);\n"
                "\tif (rc) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set voltage for %s\\n\",\n"
                "\t\t\t\t\"core_ldo\");\n"
                "\t\tgoto put_core_ldo_lpm;\n"
                "\t}\n"
                "\n"
                "\trc = regulator_enable(phy->core_ldo);\n"
                "\tif (rc) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to enable %s\\n\", \"core_ldo\");\n"
                "\t\tgoto unset_core_ldo;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "disable_regulators:\n"
                "\trc = regulator_disable(phy->core_ldo);\n"
                "\tif (rc)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to disable %s\\n\", \"core_ldo\");\n"
                "\n"
                "unset_core_ldo:\n"
                "\trc = regulator_set_voltage(phy->core_ldo,\n"
                "\t\t\tphy->core_voltage_levels[CORE_LEVEL_NONE],\n"
                "\t\t\tphy->core_voltage_levels[CORE_LEVEL_MAX]);\n"
                "\tif (rc)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set voltage for %s\\n\",\n"
                "\t\t\t\t\"core_ldo\");\n"
                "\n"
                "put_core_ldo_lpm:\n"
                "\trc = regulator_set_load(phy->core_ldo, 0);\n"
                "\tif (rc < 0)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set LPM of %s\\n\", \"core_ldo\");\n"
                "\n"
                "disable_vdd:\n"
                "\trc = regulator_disable(phy->vdd);\n"
                "\tif (rc)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to disable %s\\n\", \"vdd\");\n"
                "\n"
                "unconfig_vdd:\n"
                "\trc = regulator_set_voltage(phy->vdd, phy->vdd_levels[min],\n"
                "\t\t\t\t    phy->vdd_levels[2]);\n"
                "\tif (rc)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set voltage for %s\\n\", \"vdd\");\n"
                "\n"
                "put_vdd_lpm:\n"
                "\trc = regulator_set_load(phy->vdd, 0);\n"
                "\tif (rc < 0)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set LPM of %s\\n\", \"vdd\");\n"
                "\n"
                "\treturn rc < 0 ? rc : 0;\n"
                "}\n",
                "static int msm_ssusb_qmp_ldo_enable(struct msm_ssphy_qmp *phy, int on)\n"
                "{\n"
                "\tint min, rc = 0, ret = 0; /* COS17_R5_PHY_SSUSB_QMP_FIX */\n"
                "\n"
                "\tdev_dbg(phy->phy.dev, \"reg (%s)\\n\", on ? \"HPM\" : \"LPM\");\n"
                "\n"
                "\tif (phy->power_enabled == on) {\n"
                "\t\tdev_dbg(phy->phy.dev, \"PHYs' regulators status %d\\n\",\n"
                "\t\t\tphy->power_enabled);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tmin = on ? 1 : 0; /* low or none? */\n"
                "\n"
                "\tif (!on) {\n"
                "\t\tphy->power_enabled = 0;\n"
                "\t\tgoto disable_regulators;\n"
                "\t}\n"
                "\n"
                "\trc = regulator_set_load(phy->vdd, phy->vdd_max_uA);\n"
                "\tif (rc < 0) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set HPM of %s\\n\", \"vdd\");\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = regulator_set_voltage(phy->vdd, phy->vdd_levels[min],\n"
                "\t\t\t\t    phy->vdd_levels[2]);\n"
                "\tif (rc) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set voltage for %s\\n\", \"vdd\");\n"
                "\t\tret = rc;\n"
                "\t\tgoto put_vdd_lpm;\n"
                "\t}\n"
                "\n"
                "\tdev_dbg(phy->phy.dev, \"min_vol:%d max_vol:%d\\n\",\n"
                "\t\tphy->vdd_levels[min], phy->vdd_levels[2]);\n"
                "\n"
                "\trc = regulator_enable(phy->vdd);\n"
                "\tif (rc) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to enable %s\\n\", \"vdd\");\n"
                "\t\tret = rc;\n"
                "\t\tgoto unconfig_vdd;\n"
                "\t}\n"
                "\n"
                "\trc = regulator_set_load(phy->core_ldo, phy->core_max_uA);\n"
                "\tif (rc < 0) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set HPM of %s\\n\", \"core_ldo\");\n"
                "\t\tret = rc;\n"
                "\t\tgoto disable_vdd;\n"
                "\t}\n"
                "\n"
                "\trc = regulator_set_voltage(phy->core_ldo,\n"
                "\t\t\tphy->core_voltage_levels[CORE_LEVEL_MIN],\n"
                "\t\t\tphy->core_voltage_levels[CORE_LEVEL_MAX]);\n"
                "\tif (rc) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set voltage for %s\\n\",\n"
                "\t\t\t\t\"core_ldo\");\n"
                "\t\tret = rc;\n"
                "\t\tgoto put_core_ldo_lpm;\n"
                "\t}\n"
                "\n"
                "\trc = regulator_enable(phy->core_ldo);\n"
                "\tif (rc) {\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to enable %s\\n\", \"core_ldo\");\n"
                "\t\tret = rc;\n"
                "\t\tgoto unset_core_ldo;\n"
                "\t}\n"
                "\n"
                "\tphy->power_enabled = 1;\n"
                "\treturn 0;\n"
                "\n"
                "disable_regulators:\n"
                "\trc = regulator_disable(phy->core_ldo);\n"
                "\tif (rc)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to disable %s\\n\", \"core_ldo\");\n"
                "\n"
                "unset_core_ldo:\n"
                "\trc = regulator_set_voltage(phy->core_ldo,\n"
                "\t\t\tphy->core_voltage_levels[CORE_LEVEL_NONE],\n"
                "\t\t\tphy->core_voltage_levels[CORE_LEVEL_MAX]);\n"
                "\tif (rc)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set voltage for %s\\n\",\n"
                "\t\t\t\t\"core_ldo\");\n"
                "\n"
                "put_core_ldo_lpm:\n"
                "\trc = regulator_set_load(phy->core_ldo, 0);\n"
                "\tif (rc < 0)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set LPM of %s\\n\", \"core_ldo\");\n"
                "\n"
                "disable_vdd:\n"
                "\trc = regulator_disable(phy->vdd);\n"
                "\tif (rc)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to disable %s\\n\", \"vdd\");\n"
                "\n"
                "unconfig_vdd:\n"
                "\trc = regulator_set_voltage(phy->vdd, phy->vdd_levels[0],\n"
                "\t\t\t\t    phy->vdd_levels[2]);\n"
                "\tif (rc)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set voltage for %s\\n\", \"vdd\");\n"
                "\n"
                "put_vdd_lpm:\n"
                "\trc = regulator_set_load(phy->vdd, 0);\n"
                "\tif (rc < 0)\n"
                "\t\tdev_err(phy->phy.dev, \"Unable to set LPM of %s\\n\", \"vdd\");\n"
                "\n"
                "\treturn ret ? ret : (rc < 0 ? rc : 0);\n"
                "}\n",
            ),
            (
                "deassert_phy_phy_reset:\n"
                "\tret = reset_control_deassert(phy->phy_phy_reset);\n"
                "\tif (ret)\n"
                "\t\tdev_err(uphy->dev, \"phy_phy_reset deassert failed\\n\");\n"
                "exit:\n",
                "deassert_phy_phy_reset:\n"
                "\tif (reset_control_deassert(phy->phy_phy_reset))\n"
                "\t\tdev_err(uphy->dev, \"phy_phy_reset deassert failed\\n\");\n"
                "exit:\n",
            ),
            (
                "\tof_get_property(dev->of_node, \"qcom,qmp-phy-reg-offset\", &size);\n"
                "\tif (size) {\n"
                "\t\tphy->phy_reg = devm_kzalloc(dev, PHY_REG_SIZE, GFP_KERNEL);\n"
                "\t\tif (phy->phy_reg) {\n"
                "\t\t\tphy->reg_offset_cnt = (size / sizeof(*phy->phy_reg));\n"
                "\t\t\tif (phy->reg_offset_cnt > USB3_PHY_REG_MAX) {\n"
                "\t\t\t\tdev_err(dev, \"invalid reg offset count\\n\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tof_property_read_u32_array(dev->of_node,\n"
                "\t\t\t\t\"qcom,qmp-phy-reg-offset\",\n"
                "\t\t\t\tphy->phy_reg, phy->reg_offset_cnt);\n"
                "\t\t} else {\n"
                "\t\t\tdev_err(dev, \"err mem alloc for qmp_phy_reg_offset\\n\");\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tdev_err(dev, \"err provide qcom,qmp-phy-reg-offset\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tsize = 0;\n"
                "\tif (of_get_property(dev->of_node, \"qcom,qmp-phy-reg-offset\", &size) &&\n"
                "\t    size > 0) {\n"
                "\t\tphy->phy_reg = devm_kzalloc(dev, PHY_REG_SIZE, GFP_KERNEL);\n"
                "\t\tif (phy->phy_reg) {\n"
                "\t\t\tphy->reg_offset_cnt = (size / sizeof(*phy->phy_reg));\n"
                "\t\t\tif (phy->reg_offset_cnt > USB3_PHY_REG_MAX) {\n"
                "\t\t\t\tdev_err(dev, \"invalid reg offset count\\n\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tret = of_property_read_u32_array(dev->of_node,\n"
                "\t\t\t\t\"qcom,qmp-phy-reg-offset\",\n"
                "\t\t\t\tphy->phy_reg, phy->reg_offset_cnt);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\treturn ret;\n"
                "\t\t} else {\n"
                "\t\t\tdev_err(dev, \"err mem alloc for qmp_phy_reg_offset\\n\");\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tdev_err(dev, \"err provide qcom,qmp-phy-reg-offset\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tphy->base = devm_ioremap_nocache(dev, res->start, resource_size(res));\n"
                "\tif (IS_ERR_OR_NULL(phy->base)) {\n"
                "\t\tret = PTR_ERR(phy->base);\n"
                "\t\tgoto err;\n"
                "\t}\n",
                "\tphy->base = devm_ioremap_nocache(dev, res->start, resource_size(res));\n"
                "\tif (IS_ERR_OR_NULL(phy->base)) {\n"
                "\t\tret = phy->base ? PTR_ERR(phy->base) : -ENOMEM;\n"
                "\t\tgoto err;\n"
                "\t}\n",
            ),
            (
                "\tof_get_property(dev->of_node, \"qcom,qmp-phy-init-seq\", &size);\n"
                "\tif (size) {\n"
                "\t\tif (size % sizeof(*phy->qmp_phy_init_seq)) {\n"
                "\t\t\tdev_err(dev, \"invalid init_seq_len\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tphy->qmp_phy_init_seq = devm_kzalloc(dev, size, GFP_KERNEL);\n"
                "\t\tif (!phy->qmp_phy_init_seq)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\n"
                "\t\tphy->init_seq_len = (size / sizeof(*phy->qmp_phy_init_seq));\n"
                "\t\tof_property_read_u32_array(dev->of_node,\n"
                "\t\t\t\t\"qcom,qmp-phy-init-seq\",\n"
                "\t\t\t\tphy->qmp_phy_init_seq,\n"
                "\t\t\t\tphy->init_seq_len);\n"
                "\t} else {\n"
                "\t\tdev_err(dev, \"error need qmp-phy-init-seq\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tsize = 0;\n"
                "\tif (of_get_property(dev->of_node, \"qcom,qmp-phy-init-seq\", &size) &&\n"
                "\t    size > 0) {\n"
                "\t\tif (size % sizeof(*phy->qmp_phy_init_seq)) {\n"
                "\t\t\tdev_err(dev, \"invalid init_seq_len\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tphy->qmp_phy_init_seq = devm_kzalloc(dev, size, GFP_KERNEL);\n"
                "\t\tif (!phy->qmp_phy_init_seq)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\n"
                "\t\tphy->init_seq_len = (size / sizeof(*phy->qmp_phy_init_seq));\n"
                "\t\tret = of_property_read_u32_array(dev->of_node,\n"
                "\t\t\t\t\"qcom,qmp-phy-init-seq\",\n"
                "\t\t\t\tphy->qmp_phy_init_seq,\n"
                "\t\t\t\tphy->init_seq_len);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t} else {\n"
                "\t\tdev_err(dev, \"error need qmp-phy-init-seq\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 12. drivers/usb/phy/phy-qcom-emu.c — preserves COS17_PHY_QCOM_EMU_IOREMAP_NULL_FIX
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/phy/phy-qcom-emu.c",
        "/* COS17_R5_PHY_QCOM_EMU_FIX */",
        "phy-qcom-emu.c init stack size and map qscratch_base before usb_add_phy_dev",
        [
            (
                "\tint ret, size;\n",
                "\tint ret, size = 0; /* COS17_R5_PHY_QCOM_EMU_FIX */\n",
            ),
            (
                "\tof_get_property(dev->of_node, \"qcom,emu-init-seq\", &size);\n"
                "\tif (!size) {\n"
                "\t\tdev_err(dev, \"emu-init-seq not specified\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!of_get_property(dev->of_node, \"qcom,emu-init-seq\", &size) ||\n"
                "\t    size <= 0) {\n"
                "\t\tdev_err(dev, \"emu-init-seq not specified\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tret = usb_add_phy_dev(&qphy->phy);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tres = platform_get_resource_byname(pdev, IORESOURCE_MEM,\n"
                "\t\t\t\t\t\t\t\"qscratch_base\");\n"
                "\tif (res) {\n"
                "\t\tqphy->qscratch_base = devm_ioremap_nocache(dev, res->start,\n"
                "\t\t\t\t\t\tresource_size(res));\n"
                "\t\tif (!qphy->qscratch_base) /* COS17_PHY_QCOM_EMU_IOREMAP_NULL_FIX */\n"
                "\t\t\tdev_dbg(dev, \"error mapping qscratch\\n\");\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
                "\tres = platform_get_resource_byname(pdev, IORESOURCE_MEM,\n"
                "\t\t\t\t\t\t\t\"qscratch_base\");\n"
                "\tif (res) {\n"
                "\t\tqphy->qscratch_base = devm_ioremap_nocache(dev, res->start,\n"
                "\t\t\t\t\t\tresource_size(res));\n"
                "\t\tif (!qphy->qscratch_base) /* COS17_PHY_QCOM_EMU_IOREMAP_NULL_FIX */\n"
                "\t\t\tdev_dbg(dev, \"error mapping qscratch\\n\");\n"
                "\t}\n"
                "\n"
                "\tret = usb_add_phy_dev(&qphy->phy);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 13. drivers/usb/phy/phy.c — NULL dev->driver & cancel chg_work on remove
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/phy/phy.c",
        "/* COS17_R5_USB_PHY_CORE_FIX */",
        "phy.c guard NULL x->dev->driver in usb_put_phy and cancel x->chg_work in usb_remove_phy",
        [
            (
                "void usb_put_phy(struct usb_phy *x)\n"
                "{\n"
                "\tif (x) {\n"
                "\t\tstruct module *owner = x->dev->driver->owner;\n"
                "\n"
                "\t\tput_device(x->dev);\n"
                "\t\tmodule_put(owner);\n"
                "\t}\n"
                "}\n",
                "void usb_put_phy(struct usb_phy *x)\n"
                "{\n"
                "\tif (x) { /* COS17_R5_USB_PHY_CORE_FIX */\n"
                "\t\tstruct module *owner = (x->dev && x->dev->driver) ?\n"
                "\t\t\t\t\tx->dev->driver->owner : NULL;\n"
                "\n"
                "\t\tput_device(x->dev);\n"
                "\t\tmodule_put(owner);\n"
                "\t}\n"
                "}\n",
            ),
            (
                "void usb_remove_phy(struct usb_phy *x)\n"
                "{\n"
                "\tunsigned long\tflags;\n"
                "\n"
                "\tspin_lock_irqsave(&phy_lock, flags);\n"
                "\tif (x)\n"
                "\t\tlist_del(&x->head);\n"
                "\tspin_unlock_irqrestore(&phy_lock, flags);\n"
                "}\n",
                "void usb_remove_phy(struct usb_phy *x)\n"
                "{\n"
                "\tunsigned long\tflags;\n"
                "\n"
                "\tif (!x)\n"
                "\t\treturn;\n"
                "\n"
                "\tspin_lock_irqsave(&phy_lock, flags);\n"
                "\tlist_del(&x->head);\n"
                "\tspin_unlock_irqrestore(&phy_lock, flags);\n"
                "\n"
                "\tcancel_work_sync(&x->chg_work);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 14. drivers/usb/typec/bus.c — NULL adev/partner deref & plug index bounds
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/typec/bus.c",
        "/* COS17_R5_TYPEC_BUS_FIX */",
        "typec/bus.c guard NULL adev/partner and plug index bounds in altmode APIs",
        [
            (
                "int typec_altmode_enter(struct typec_altmode *adev)\n"
                "{\n"
                "\tstruct altmode *partner = to_altmode(adev)->partner;\n"
                "\tstruct typec_altmode *pdev = &partner->adev;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!adev || adev->active)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!pdev->ops || !pdev->ops->enter)\n"
                "\t\treturn -EOPNOTSUPP;\n",
                "int typec_altmode_enter(struct typec_altmode *adev)\n"
                "{\n"
                "\tstruct altmode *partner; /* COS17_R5_TYPEC_BUS_FIX */\n"
                "\tstruct typec_altmode *pdev;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!adev || adev->active)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tpartner = to_altmode(adev)->partner;\n"
                "\tif (!partner)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tpdev = &partner->adev;\n"
                "\tif (!pdev->ops || !pdev->ops->enter)\n"
                "\t\treturn -EOPNOTSUPP;\n",
            ),
            (
                "int typec_altmode_exit(struct typec_altmode *adev)\n"
                "{\n"
                "\tstruct altmode *partner = to_altmode(adev)->partner;\n"
                "\tstruct typec_altmode *pdev = &partner->adev;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!adev || !adev->active)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!pdev->ops || !pdev->ops->exit)\n"
                "\t\treturn -EOPNOTSUPP;\n",
                "int typec_altmode_exit(struct typec_altmode *adev)\n"
                "{\n"
                "\tstruct altmode *partner;\n"
                "\tstruct typec_altmode *pdev;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!adev || !adev->active)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tpartner = to_altmode(adev)->partner;\n"
                "\tif (!partner)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tpdev = &partner->adev;\n"
                "\tif (!pdev->ops || !pdev->ops->exit)\n"
                "\t\treturn -EOPNOTSUPP;\n",
            ),
            (
                "void typec_altmode_attention(struct typec_altmode *adev, u32 vdo)\n"
                "{\n"
                "\tstruct typec_altmode *pdev = &to_altmode(adev)->partner->adev;\n"
                "\n"
                "\tif (pdev->ops && pdev->ops->attention)\n"
                "\t\tpdev->ops->attention(pdev, vdo);\n"
                "}\n",
                "void typec_altmode_attention(struct typec_altmode *adev, u32 vdo)\n"
                "{\n"
                "\tstruct altmode *partner;\n"
                "\tstruct typec_altmode *pdev;\n"
                "\n"
                "\tif (!adev)\n"
                "\t\treturn;\n"
                "\n"
                "\tpartner = to_altmode(adev)->partner;\n"
                "\tif (!partner)\n"
                "\t\treturn;\n"
                "\n"
                "\tpdev = &partner->adev;\n"
                "\tif (pdev->ops && pdev->ops->attention)\n"
                "\t\tpdev->ops->attention(pdev, vdo);\n"
                "}\n",
            ),
            (
                "struct typec_altmode *typec_altmode_get_plug(struct typec_altmode *adev,\n"
                "\t\t\t\t\t     enum typec_plug_index index)\n"
                "{\n"
                "\tstruct altmode *port = to_altmode(adev)->partner;\n"
                "\n"
                "\tif (port->plug[index]) {\n",
                "struct typec_altmode *typec_altmode_get_plug(struct typec_altmode *adev,\n"
                "\t\t\t\t\t     enum typec_plug_index index)\n"
                "{\n"
                "\tstruct altmode *port;\n"
                "\n"
                "\tif (!adev || (unsigned int)index >= ARRAY_SIZE(port->plug))\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tport = to_altmode(adev)->partner;\n"
                "\tif (!port)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tif (port->plug[index]) {\n",
            ),
        ],
    )

    # =========================================================================
    # 15. drivers/usb/typec/class.c — check negative altmode_id_get()
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/typec/class.c",
        "/* COS17_R5_TYPEC_CLASS_FIX */",
        "typec/class.c check negative return from altmode_id_get",
        [
            (
                "typec_register_altmode(struct device *parent,\n"
                "\t\t       const struct typec_altmode_desc *desc)\n"
                "{\n"
                "\tunsigned int id = altmode_id_get(parent);\n"
                "\tbool is_port = is_typec_port(parent);\n"
                "\tstruct altmode *alt;\n"
                "\tint ret;\n"
                "\n"
                "\talt = kzalloc(sizeof(*alt), GFP_KERNEL);\n",
                "typec_register_altmode(struct device *parent,\n"
                "\t\t       const struct typec_altmode_desc *desc)\n"
                "{\n"
                "\tbool is_port = is_typec_port(parent); /* COS17_R5_TYPEC_CLASS_FIX */\n"
                "\tstruct altmode *alt;\n"
                "\tint id, ret;\n"
                "\n"
                "\tid = altmode_id_get(parent);\n"
                "\tif (id < 0)\n"
                "\t\treturn ERR_PTR(id);\n"
                "\n"
                "\talt = kzalloc(sizeof(*alt), GFP_KERNEL);\n",
            ),
        ],
    )

    # =========================================================================
    # 16. drivers/usb/typec/mux.c — type confusion in typec_mux_match & parent/driver NULL
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/typec/mux.c",
        "/* COS17_R5_TYPEC_MUX_FIX */",
        "typec/mux.c fix to_typec_mux type confusion and guard NULL parent/driver in get/put",
        [
            (
                "\tif (!IS_ERR_OR_NULL(sw))\n"
                "\t\tWARN_ON(!try_module_get(sw->dev.parent->driver->owner));\n",
                "\tif (!IS_ERR_OR_NULL(sw) && sw->dev.parent && sw->dev.parent->driver) /* COS17_R5_TYPEC_MUX_FIX */\n"
                "\t\tWARN_ON(!try_module_get(sw->dev.parent->driver->owner));\n",
            ),
            (
                "\tif (!IS_ERR_OR_NULL(sw)) {\n"
                "\t\tmodule_put(sw->dev.parent->driver->owner);\n"
                "\t\tput_device(&sw->dev);\n"
                "\t}\n",
                "\tif (!IS_ERR_OR_NULL(sw)) {\n"
                "\t\tif (sw->dev.parent && sw->dev.parent->driver)\n"
                "\t\t\tmodule_put(sw->dev.parent->driver->owner);\n"
                "\t\tput_device(&sw->dev);\n"
                "\t}\n",
            ),
            (
                "\tif (!con->fwnode) {\n"
                "\t\tdev = class_find_device(&typec_mux_class, NULL,\n"
                "\t\t\t\t\tcon->endpoint[ep], name_match);\n"
                "\n"
                "\t\treturn dev ? to_typec_switch(dev) : ERR_PTR(-EPROBE_DEFER);\n"
                "\t}\n",
                "\tif (!con->fwnode) {\n"
                "\t\tdev = class_find_device(&typec_mux_class, NULL,\n"
                "\t\t\t\t\tcon->endpoint[ep], name_match);\n"
                "\n"
                "\t\treturn dev ? to_typec_mux(dev) : ERR_PTR(-EPROBE_DEFER);\n"
                "\t}\n",
            ),
            (
                "\tif (!IS_ERR_OR_NULL(mux))\n"
                "\t\tWARN_ON(!try_module_get(mux->dev.parent->driver->owner));\n",
                "\tif (!IS_ERR_OR_NULL(mux) && mux->dev.parent && mux->dev.parent->driver)\n"
                "\t\tWARN_ON(!try_module_get(mux->dev.parent->driver->owner));\n",
            ),
            (
                "\tif (!IS_ERR_OR_NULL(mux)) {\n"
                "\t\tmodule_put(mux->dev.parent->driver->owner);\n"
                "\t\tput_device(&mux->dev);\n"
                "\t}\n",
                "\tif (!IS_ERR_OR_NULL(mux)) {\n"
                "\t\tif (mux->dev.parent && mux->dev.parent->driver)\n"
                "\t\t\tmodule_put(mux->dev.parent->driver->owner);\n"
                "\t\tput_device(&mux->dev);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 17. drivers/usb/typec/tcpm/tcpm.c — 8 P0 fixes (UAF, OOB, div0, ERR_PTR)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/typec/tcpm/tcpm.c",
        "/* COS17_R5_TCPM_FIX */",
        "tcpm.c fix debugfs/wq UAF, VDM/altmode OOB, uninit stack, div0, and ERR_PTR partner/altmode",
        [
            (
                "static void tcpm_debugfs_exit(struct tcpm_port *port)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tmutex_lock(&port->logbuffer_lock);\n"
                "\tfor (i = 0; i < LOG_BUFFER_ENTRIES; i++) {\n"
                "\t\tkfree(port->logbuffer[i]);\n"
                "\t\tport->logbuffer[i] = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&port->logbuffer_lock);\n"
                "\n"
                "\tdebugfs_remove(port->dentry);\n"
                "}\n",
                "static void tcpm_debugfs_exit(struct tcpm_port *port)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tdebugfs_remove(port->dentry); /* COS17_R5_TCPM_FIX */\n"
                "\n"
                "\tmutex_lock(&port->logbuffer_lock);\n"
                "\tfor (i = 0; i < LOG_BUFFER_ENTRIES; i++) {\n"
                "\t\tkfree(port->logbuffer[i]);\n"
                "\t\tport->logbuffer[i] = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&port->logbuffer_lock);\n"
                "}\n",
            ),
            (
                "static void tcpm_queue_vdm(struct tcpm_port *port, const u32 header,\n"
                "\t\t\t   const u32 *data, int cnt)\n"
                "{\n"
                "\tport->vdo_count = cnt + 1;\n"
                "\tport->vdo_data[0] = header;\n"
                "\tmemcpy(&port->vdo_data[1], data, sizeof(u32) * cnt);\n"
                "\t/* Set ready, vdm state machine will actually send */\n"
                "\tport->vdm_retries = 0;\n"
                "\tport->vdm_state = VDM_STATE_READY;\n"
                "}\n",
                "static void tcpm_queue_vdm(struct tcpm_port *port, const u32 header,\n"
                "\t\t\t   const u32 *data, int cnt)\n"
                "{\n"
                "\tif (WARN_ON(cnt < 0 || cnt > VDO_MAX_SIZE - 1))\n"
                "\t\treturn;\n"
                "\n"
                "\tport->vdo_count = cnt + 1;\n"
                "\tport->vdo_data[0] = header;\n"
                "\tif (cnt > 0 && data)\n"
                "\t\tmemcpy(&port->vdo_data[1], data, sizeof(u32) * cnt);\n"
                "\t/* Set ready, vdm state machine will actually send */\n"
                "\tport->vdm_retries = 0;\n"
                "\tport->vdm_state = VDM_STATE_READY;\n"
                "}\n",
            ),
            (
                "\tif (pmdata->altmodes >= ARRAY_SIZE(port->partner_altmode)) {\n"
                "\t\t/* Already logged in svdm_consume_svids() */\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 1; i < cnt; i++) {\n"
                "\t\tpaltmode = &pmdata->altmode_desc[pmdata->altmodes];\n",
                "\tif (pmdata->svid_index >= pmdata->nsvids)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (i = 1; i < cnt; i++) {\n"
                "\t\tif (pmdata->altmodes >= ARRAY_SIZE(port->partner_altmode)) {\n"
                "\t\t\t/* Already logged in svdm_consume_svids() */\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tpaltmode = &pmdata->altmode_desc[pmdata->altmodes];\n",
            ),
            (
                "\tfor (i = 0; i < modep->altmodes; i++) {\n"
                "\t\taltmode = typec_partner_register_altmode(port->partner,\n"
                "\t\t\t\t\t\t&modep->altmode_desc[i]);\n"
                "\t\tif (!altmode)\n"
                "\t\t\ttcpm_log(port, \"Failed to register partner SVID 0x%04x\",\n"
                "\t\t\t\t modep->altmode_desc[i].svid);\n"
                "\t\tport->partner_altmode[i] = altmode;\n"
                "\t}\n",
                "\tfor (i = 0; i < modep->altmodes; i++) {\n"
                "\t\taltmode = typec_partner_register_altmode(port->partner,\n"
                "\t\t\t\t\t\t&modep->altmode_desc[i]);\n"
                "\t\tif (IS_ERR_OR_NULL(altmode)) {\n"
                "\t\t\ttcpm_log(port, \"Failed to register partner SVID 0x%04x\",\n"
                "\t\t\t\t modep->altmode_desc[i].svid);\n"
                "\t\t\tport->partner_altmode[i] = NULL;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tport->partner_altmode[i] = altmode;\n"
                "\t}\n",
            ),
            (
                "\tu32 p[PD_MAX_PAYLOAD];\n"
                "\tu32 response[8] = { };\n"
                "\tint i, rlen = 0;\n"
                "\n"
                "\tfor (i = 0; i < cnt; i++)\n"
                "\t\tp[i] = le32_to_cpu(payload[i]);\n",
                "\tu32 p[PD_MAX_PAYLOAD] = { };\n"
                "\tu32 response[8] = { };\n"
                "\tint i, rlen = 0;\n"
                "\n"
                "\tif (cnt <= 0 || cnt > PD_MAX_PAYLOAD)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (i = 0; i < cnt; i++)\n"
                "\t\tp[i] = le32_to_cpu(payload[i]);\n",
            ),
            (
                "static int tcpm_altmode_vdm(struct typec_altmode *altmode,\n"
                "\t\t\t    u32 header, const u32 *data, int count)\n"
                "{\n"
                "\tstruct tcpm_port *port = typec_altmode_get_drvdata(altmode);\n"
                "\n"
                "\tmutex_lock(&port->lock);\n",
                "static int tcpm_altmode_vdm(struct typec_altmode *altmode,\n"
                "\t\t\t    u32 header, const u32 *data, int count)\n"
                "{\n"
                "\tstruct tcpm_port *port = typec_altmode_get_drvdata(altmode);\n"
                "\n"
                "\tif (count < 1 || count > VDO_MAX_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmutex_lock(&port->lock);\n",
            ),
            (
                "\t/* Select maximum available current within the sink pdo's limit */\n"
                "\tif (type == PDO_TYPE_BATT) {\n"
                "\t\tmw = min_power(pdo, matching_snk_pdo);\n"
                "\t\tma = 1000 * mw / mv;\n",
                "\tif (!mv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* Select maximum available current within the sink pdo's limit */\n"
                "\tif (type == PDO_TYPE_BATT) {\n"
                "\t\tmw = min_power(pdo, matching_snk_pdo);\n"
                "\t\tma = 1000 * mw / mv;\n",
            ),
            (
                "\tflags = RDO_USB_COMM | RDO_NO_SUSPEND;\n"
                "\n"
                "\top_mw = (op_ma * out_mv) / 1000;\n",
                "\tif (!out_mv || !max_ma) {\n"
                "\t\ttcpm_log(port, \"Invalid PPS APDO parameters!\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tflags = RDO_USB_COMM | RDO_NO_SUSPEND;\n"
                "\n"
                "\top_mw = (op_ma * out_mv) / 1000;\n",
            ),
            (
                "\t\tport->partner = typec_register_partner(port->typec_port,\n"
                "\t\t\t\t\t\t       &port->partner_desc);\n"
                "\t\tport->connected = true;\n"
                "\t}\n",
                "\t\tport->partner = typec_register_partner(port->typec_port,\n"
                "\t\t\t\t\t\t       &port->partner_desc);\n"
                "\t\tif (IS_ERR(port->partner)) {\n"
                "\t\t\ttcpm_log(port, \"Failed to register partner (%ld)\",\n"
                "\t\t\t\t PTR_ERR(port->partner));\n"
                "\t\t\tport->partner = NULL;\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tport->connected = true;\n"
                "\t}\n",
            ),
            (
                "void tcpm_unregister_port(struct tcpm_port *port)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\ttcpm_reset_port(port);\n"
                "\tfor (i = 0; i < ARRAY_SIZE(port->port_altmode); i++)\n"
                "\t\ttypec_unregister_altmode(port->port_altmode[i]);\n"
                "\ttypec_unregister_port(port->typec_port);\n"
                "\tusb_role_switch_put(port->role_sw);\n"
                "\ttcpm_debugfs_exit(port);\n"
                "\tdestroy_workqueue(port->wq);\n"
                "}\n",
                "void tcpm_unregister_port(struct tcpm_port *port)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tcancel_delayed_work_sync(&port->state_machine);\n"
                "\tcancel_delayed_work_sync(&port->vdm_state_machine);\n"
                "\tcancel_work_sync(&port->event_work);\n"
                "\tdestroy_workqueue(port->wq);\n"
                "\n"
                "\ttcpm_reset_port(port);\n"
                "\tfor (i = 0; i < ARRAY_SIZE(port->port_altmode); i++)\n"
                "\t\ttypec_unregister_altmode(port->port_altmode[i]);\n"
                "\ttypec_unregister_port(port->typec_port);\n"
                "\tusb_role_switch_put(port->role_sw);\n"
                "\ttcpm_debugfs_exit(port);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 18. drivers/usb/typec/ucsi/ucsi.c — OOB altmodes/connector, ppm_lock, refcount leaks
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/typec/ucsi/ucsi.c",
        "/* COS17_R5_UCSI_CORE_FIX */",
        "ucsi.c fix altmode/connector OOB, ppm_lock serialization, and usb_role_sw/fwnode leaks",
        [
            (
                "\tfor (i = 0; con->partner_altmode[i]; i++)\n"
                "\t\ttypec_altmode_update_active(con->partner_altmode[i],\n"
                "\t\t\t\t\t    con->partner_altmode[i] == altmode);\n",
                "\tfor (i = 0; i < UCSI_MAX_ALTMODES && con->partner_altmode[i]; i++) /* COS17_R5_UCSI_CORE_FIX */\n"
                "\t\ttypec_altmode_update_active(con->partner_altmode[i],\n"
                "\t\t\t\t\t    con->partner_altmode[i] == altmode);\n",
            ),
            (
                "\t\tlen = ucsi_run_command(con->ucsi, command, alt, sizeof(alt));\n"
                "\t\tif (len <= 0)\n"
                "\t\t\treturn len;\n"
                "\n"
                "\t\t/*\n"
                "\t\t * This code is requesting one alt mode at a time, but some PPMs\n"
                "\t\t * may still return two. If that happens both alt modes need be\n"
                "\t\t * registered and the offset for the next alt mode has to be\n"
                "\t\t * incremented.\n"
                "\t\t */\n"
                "\t\tnum = len / sizeof(alt[0]);\n"
                "\t\ti += num;\n",
                "\t\tlen = ucsi_run_command(con->ucsi, command, alt, sizeof(alt));\n"
                "\t\tif (len < 0)\n"
                "\t\t\treturn len;\n"
                "\t\tif (len < sizeof(alt[0]))\n"
                "\t\t\treturn 0;\n"
                "\n"
                "\t\t/*\n"
                "\t\t * This code is requesting one alt mode at a time, but some PPMs\n"
                "\t\t * may still return two. If that happens both alt modes need be\n"
                "\t\t * registered and the offset for the next alt mode has to be\n"
                "\t\t * incremented.\n"
                "\t\t */\n"
                "\t\tnum = min_t(int, len / sizeof(alt[0]), ARRAY_SIZE(alt));\n"
                "\t\ti += num;\n",
            ),
            (
                "\twhile (adev[i]) {\n"
                "\t\tif (recipient == UCSI_RECIPIENT_SOP &&\n",
                "\twhile (i < UCSI_MAX_ALTMODES && adev[i]) {\n"
                "\t\tif (recipient == UCSI_RECIPIENT_SOP &&\n",
            ),
            (
                "\t/* Can't rely on Partner Flags field. Always checking the alt modes. */\n"
                "\tret = ucsi_register_altmodes(con, UCSI_RECIPIENT_SOP);\n"
                "\tif (ret)\n"
                "\t\tdev_err(con->ucsi->dev,\n"
                "\t\t\t\"con%d: failed to register partner alternate modes\\n\",\n"
                "\t\t\tcon->num);\n"
                "\telse\n"
                "\t\tucsi_altmode_update_active(con);\n"
                "}\n",
                "\t/* Can't rely on Partner Flags field. Always checking the alt modes. */\n"
                "\tmutex_lock(&ucsi->ppm_lock);\n"
                "\tret = ucsi_register_altmodes(con, UCSI_RECIPIENT_SOP);\n"
                "\tif (ret)\n"
                "\t\tdev_err(con->ucsi->dev,\n"
                "\t\t\t\"con%d: failed to register partner alternate modes\\n\",\n"
                "\t\t\tcon->num);\n"
                "\telse\n"
                "\t\tucsi_altmode_update_active(con);\n"
                "\tmutex_unlock(&ucsi->ppm_lock);\n"
                "}\n",
            ),
            (
                "\t\tcommand = UCSI_GET_CAM_SUPPORTED;\n"
                "\t\tcommand |= UCSI_CONNECTOR_NUMBER(con->num);\n"
                "\t\tucsi_run_command(con->ucsi, command, NULL, 0);\n",
                "\t\tcommand = UCSI_GET_CAM_SUPPORTED;\n"
                "\t\tcommand |= UCSI_CONNECTOR_NUMBER(con->num);\n"
                "\t\tucsi_send_command(con->ucsi, command, NULL, 0);\n",
            ),
            (
                "void ucsi_connector_change(struct ucsi *ucsi, u8 num)\n"
                "{\n"
                "\tstruct ucsi_connector *con = &ucsi->connector[num - 1];\n"
                "\n"
                "\tif (!(ucsi->ntfy & UCSI_ENABLE_NTFY_CONNECTOR_CHANGE)) {\n",
                "void ucsi_connector_change(struct ucsi *ucsi, u8 num)\n"
                "{\n"
                "\tstruct ucsi_connector *con;\n"
                "\n"
                "\tif (!ucsi || !ucsi->connector || !num ||\n"
                "\t    num > ucsi->cap.num_connectors)\n"
                "\t\treturn;\n"
                "\n"
                "\tcon = &ucsi->connector[num - 1];\n"
                "\n"
                "\tif (!(ucsi->ntfy & UCSI_ENABLE_NTFY_CONNECTOR_CHANGE)) {\n",
            ),
            (
                "\t/* Register the connector */\n"
                "\tcon->port = typec_register_port(ucsi->dev, cap);\n"
                "\tif (IS_ERR(con->port))\n"
                "\t\treturn PTR_ERR(con->port);\n",
                "\t/* Register the connector */\n"
                "\tcon->port = typec_register_port(ucsi->dev, cap);\n"
                "\tif (IS_ERR(con->port)) {\n"
                "\t\tfwnode_handle_put(cap->fwnode);\n"
                "\t\tcap->fwnode = NULL;\n"
                "\t\treturn PTR_ERR(con->port);\n"
                "\t}\n",
            ),
            (
                "err_unregister:\n"
                "\tfor (con = ucsi->connector; con->port; con++) {\n"
                "\t\tucsi_unregister_partner(con);\n"
                "\t\tucsi_unregister_altmodes(con, UCSI_RECIPIENT_CON);\n"
                "\t\ttypec_unregister_port(con->port);\n"
                "\t\tcon->port = NULL;\n"
                "\t}\n"
                "\n"
                "err_reset:\n",
                "err_unregister:\n"
                "\tfor (con = ucsi->connector; con->port; con++) {\n"
                "\t\tucsi_unregister_partner(con);\n"
                "\t\tucsi_unregister_altmodes(con, UCSI_RECIPIENT_CON);\n"
                "\t\ttypec_unregister_port(con->port);\n"
                "\t\tcon->port = NULL;\n"
                "\t\tfwnode_handle_put(con->typec_cap.fwnode);\n"
                "\t\tcon->typec_cap.fwnode = NULL;\n"
                "\t}\n"
                "\tusb_role_switch_put(ucsi->usb_role_sw);\n"
                "\tucsi->usb_role_sw = NULL;\n"
                "\tkfree(ucsi->connector);\n"
                "\tucsi->connector = NULL;\n"
                "\n"
                "err_reset:\n",
            ),
            (
                "\tfor (i = 0; i < ucsi->cap.num_connectors; i++) {\n"
                "\t\tcancel_work_sync(&ucsi->connector[i].work);\n"
                "\t\tucsi_unregister_partner(&ucsi->connector[i]);\n"
                "\t\tucsi_unregister_altmodes(&ucsi->connector[i],\n"
                "\t\t\t\t\t UCSI_RECIPIENT_CON);\n"
                "\t\ttypec_unregister_port(ucsi->connector[i].port);\n"
                "\t}\n"
                "\n"
                "\tkfree(ucsi->connector);\n"
                "}\n",
                "\tif (ucsi->connector) {\n"
                "\t\tfor (i = 0; i < ucsi->cap.num_connectors; i++) {\n"
                "\t\t\tcancel_work_sync(&ucsi->connector[i].work);\n"
                "\t\t\tucsi_unregister_partner(&ucsi->connector[i]);\n"
                "\t\t\tucsi_unregister_altmodes(&ucsi->connector[i],\n"
                "\t\t\t\t\t\t UCSI_RECIPIENT_CON);\n"
                "\t\t\ttypec_unregister_port(ucsi->connector[i].port);\n"
                "\t\t\tfwnode_handle_put(ucsi->connector[i].typec_cap.fwnode);\n"
                "\t\t\tucsi->connector[i].typec_cap.fwnode = NULL;\n"
                "\t\t}\n"
                "\t\tkfree(ucsi->connector);\n"
                "\t\tucsi->connector = NULL;\n"
                "\t}\n"
                "\n"
                "\tusb_role_switch_put(ucsi->usb_role_sw);\n"
                "\tucsi->usb_role_sw = NULL;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 19. drivers/usb/typec/ucsi/ucsi_glink.c — probe/remove order, callback/write bounds, lock
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/typec/ucsi/ucsi_glink.c",
        "/* COS17_R5_UCSI_GLINK_FIX */",
        "ucsi_glink.c fix callback/write bounds, state_lock check, and probe/remove teardown order",
        [
            (
                "static int ucsi_callback(void *priv, void *data, size_t len)\n"
                "{\n"
                "\tstruct pmic_glink_hdr *hdr = data;\n"
                "\tstruct ucsi_dev *udev = priv;\n"
                "\n"
                "\tpr_debug(\"owner: %u type: %u opcode: %u len:%zu\\n\", hdr->owner,\n",
                "static int ucsi_callback(void *priv, void *data, size_t len)\n"
                "{\n"
                "\tstruct pmic_glink_hdr *hdr = data; /* COS17_R5_UCSI_GLINK_FIX */\n"
                "\tstruct ucsi_dev *udev = priv;\n"
                "\n"
                "\tif (!data || len < sizeof(*hdr))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_debug(\"owner: %u type: %u opcode: %u len:%zu\\n\", hdr->owner,\n",
            ),
            (
                "\tif (((u8 *)val)[0] == UCSI_GET_CONNECTOR_STATUS) {\n",
                "\tif (val_len > 0 && ((u8 *)val)[0] == UCSI_GET_CONNECTOR_STATUS) {\n",
            ),
            (
                "static int ucsi_setup(struct ucsi_dev *udev)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tif (udev->ucsi) {\n"
                "\t\tdev_err(udev->dev, \"ucsi is not NULL\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&udev->state_lock);\n"
                "\tudev->ucsi = ucsi_create(udev->dev, &ucsi_qti_ops);\n",
                "static int ucsi_setup(struct ucsi_dev *udev)\n"
                "{\n"
                "\tint rc;\n"
                "\n"
                "\tmutex_lock(&udev->state_lock);\n"
                "\tif (udev->ucsi) {\n"
                "\t\tdev_err(udev->dev, \"ucsi is not NULL\\n\");\n"
                "\t\tmutex_unlock(&udev->state_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tudev->ucsi = ucsi_create(udev->dev, &ucsi_qti_ops);\n",
            ),
            (
                "\tclient_data.id = MSG_OWNER_UC;\n"
                "\tclient_data.name = \"ucsi\";\n"
                "\tclient_data.msg_cb = ucsi_callback;\n"
                "\tclient_data.priv = udev;\n"
                "\tclient_data.state_cb = ucsi_qti_state_cb;\n"
                "\n"
                "\tudev->client = pmic_glink_register_client(dev, &client_data);\n"
                "\tif (IS_ERR(udev->client)) {\n"
                "\t\trc = PTR_ERR(udev->client);\n"
                "\t\tif (rc != -EPROBE_DEFER)\n"
                "\t\t\tdev_err(dev, \"Error in registering with pmic_glink rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tplatform_set_drvdata(pdev, udev);\n"
                "\tudev->dev = dev;\n"
                "\n"
                "\tucsi_ipc_log = ipc_log_context_create(NUM_LOG_PAGES, \"ucsi\", 0);\n"
                "\tif (!ucsi_ipc_log)\n"
                "\t\tdev_warn(dev, \"Error in creating ipc_log_context\\n\");\n"
                "\n"
                "\trc = ucsi_setup(udev);\n"
                "\tif (rc) {\n"
                "\t\tipc_log_context_destroy(ucsi_ipc_log);\n"
                "\t\tucsi_ipc_log = NULL;\n"
                "\t\tpmic_glink_unregister_client(udev->client);\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static int ucsi_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct device *dev = &pdev->dev;\n"
                "\tstruct ucsi_dev *udev = dev_get_drvdata(dev);\n"
                "\tint rc;\n"
                "\n"
                "\tcancel_work_sync(&udev->notify_work);\n"
                "\tucsi_unregister(udev->ucsi);\n"
                "\tucsi_destroy(udev->ucsi);\n"
                "\n"
                "\trc = pmic_glink_unregister_client(udev->client);\n"
                "\tif (rc < 0)\n"
                "\t\tdev_err(dev, \"pmic_glink_unregister_client failed rc=%d\\n\",\n"
                "\t\t\trc);\n"
                "\n"
                "\tipc_log_context_destroy(ucsi_ipc_log);\n"
                "\tucsi_ipc_log = NULL;\n"
                "\n"
                "\treturn rc;\n"
                "}\n",
                "\tplatform_set_drvdata(pdev, udev);\n"
                "\tudev->dev = dev;\n"
                "\n"
                "\tucsi_ipc_log = ipc_log_context_create(NUM_LOG_PAGES, \"ucsi\", 0);\n"
                "\tif (!ucsi_ipc_log)\n"
                "\t\tdev_warn(dev, \"Error in creating ipc_log_context\\n\");\n"
                "\n"
                "\tclient_data.id = MSG_OWNER_UC;\n"
                "\tclient_data.name = \"ucsi\";\n"
                "\tclient_data.msg_cb = ucsi_callback;\n"
                "\tclient_data.priv = udev;\n"
                "\tclient_data.state_cb = ucsi_qti_state_cb;\n"
                "\n"
                "\tudev->client = pmic_glink_register_client(dev, &client_data);\n"
                "\tif (IS_ERR(udev->client)) {\n"
                "\t\trc = PTR_ERR(udev->client);\n"
                "\t\tif (rc != -EPROBE_DEFER)\n"
                "\t\t\tdev_err(dev, \"Error in registering with pmic_glink rc=%d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\tipc_log_context_destroy(ucsi_ipc_log);\n"
                "\t\tucsi_ipc_log = NULL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trc = ucsi_setup(udev);\n"
                "\tif (rc) {\n"
                "\t\tpmic_glink_unregister_client(udev->client);\n"
                "\t\tatomic_set(&udev->state, PMIC_GLINK_STATE_DOWN);\n"
                "\t\tcancel_work_sync(&udev->setup_work);\n"
                "\t\tcancel_work_sync(&udev->notify_work);\n"
                "\t\tmutex_lock(&udev->state_lock);\n"
                "\t\tif (udev->ucsi) {\n"
                "\t\t\tucsi_unregister(udev->ucsi);\n"
                "\t\t\tucsi_destroy(udev->ucsi);\n"
                "\t\t\tudev->ucsi = NULL;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&udev->state_lock);\n"
                "\t\tipc_log_context_destroy(ucsi_ipc_log);\n"
                "\t\tucsi_ipc_log = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static int ucsi_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct device *dev = &pdev->dev;\n"
                "\tstruct ucsi_dev *udev = dev_get_drvdata(dev);\n"
                "\tint rc;\n"
                "\n"
                "\trc = pmic_glink_unregister_client(udev->client);\n"
                "\tif (rc < 0)\n"
                "\t\tdev_err(dev, \"pmic_glink_unregister_client failed rc=%d\\n\",\n"
                "\t\t\trc);\n"
                "\n"
                "\tatomic_set(&udev->state, PMIC_GLINK_STATE_DOWN);\n"
                "\tcancel_work_sync(&udev->setup_work);\n"
                "\tcancel_work_sync(&udev->notify_work);\n"
                "\tmutex_lock(&udev->state_lock);\n"
                "\tif (udev->ucsi) {\n"
                "\t\tucsi_unregister(udev->ucsi);\n"
                "\t\tucsi_destroy(udev->ucsi);\n"
                "\t\tudev->ucsi = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&udev->state_lock);\n"
                "\n"
                "\tipc_log_context_destroy(ucsi_ipc_log);\n"
                "\tucsi_ipc_log = NULL;\n"
                "\n"
                "\treturn rc;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 20. drivers/usb/roles/class.c — sw->registered race & parent/driver NULL
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/roles/class.c",
        "/* COS17_R5_USB_ROLES_FIX */",
        "usb/roles/class.c protect sw->registered under sw->lock and guard NULL parent/driver",
        [
            (
                "int usb_role_switch_set_role(struct usb_role_switch *sw, enum usb_role role)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(sw))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!sw->registered)\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\n"
                "\tmutex_lock(&sw->lock);\n",
                "int usb_role_switch_set_role(struct usb_role_switch *sw, enum usb_role role)\n"
                "{\n"
                "\tint ret; /* COS17_R5_USB_ROLES_FIX */\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(sw))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tmutex_lock(&sw->lock);\n"
                "\tif (!sw->registered) {\n"
                "\t\tmutex_unlock(&sw->lock);\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\t}\n",
            ),
            (
                "enum usb_role usb_role_switch_get_role(struct usb_role_switch *sw)\n"
                "{\n"
                "\tenum usb_role role;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(sw) || !sw->registered)\n"
                "\t\treturn USB_ROLE_NONE;\n"
                "\n"
                "\tmutex_lock(&sw->lock);\n",
                "enum usb_role usb_role_switch_get_role(struct usb_role_switch *sw)\n"
                "{\n"
                "\tenum usb_role role;\n"
                "\n"
                "\tif (IS_ERR_OR_NULL(sw))\n"
                "\t\treturn USB_ROLE_NONE;\n"
                "\n"
                "\tmutex_lock(&sw->lock);\n"
                "\tif (!sw->registered) {\n"
                "\t\tmutex_unlock(&sw->lock);\n"
                "\t\treturn USB_ROLE_NONE;\n"
                "\t}\n",
            ),
            (
                "\tsw = usb_role_switch_is_parent(dev_fwnode(dev));\n"
                "\tif (!sw)\n"
                "\t\tsw = device_connection_find_match(dev, \"usb-role-switch\", NULL,\n"
                "\t\t\t\t\t\t  usb_role_switch_match);\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(sw))\n"
                "\t\tWARN_ON(!try_module_get(sw->dev.parent->driver->owner));\n",
                "\tsw = usb_role_switch_is_parent(dev_fwnode(dev));\n"
                "\tif (!sw)\n"
                "\t\tsw = device_connection_find_match(dev, \"usb-role-switch\", NULL,\n"
                "\t\t\t\t\t\t  usb_role_switch_match);\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(sw) && sw->dev.parent && sw->dev.parent->driver)\n"
                "\t\tWARN_ON(!try_module_get(sw->dev.parent->driver->owner));\n",
            ),
            (
                "\tsw = usb_role_switch_is_parent(fwnode);\n"
                "\tif (!sw)\n"
                "\t\tsw = fwnode_connection_find_match(fwnode, \"usb-role-switch\",\n"
                "\t\t\t\t\t\t  NULL, usb_role_switch_match);\n"
                "\tif (!IS_ERR_OR_NULL(sw))\n"
                "\t\tWARN_ON(!try_module_get(sw->dev.parent->driver->owner));\n",
                "\tsw = usb_role_switch_is_parent(fwnode);\n"
                "\tif (!sw)\n"
                "\t\tsw = fwnode_connection_find_match(fwnode, \"usb-role-switch\",\n"
                "\t\t\t\t\t\t  NULL, usb_role_switch_match);\n"
                "\tif (!IS_ERR_OR_NULL(sw) && sw->dev.parent && sw->dev.parent->driver)\n"
                "\t\tWARN_ON(!try_module_get(sw->dev.parent->driver->owner));\n",
            ),
            (
                "\tif (!IS_ERR_OR_NULL(sw)) {\n"
                "\t\tmodule_put(sw->dev.parent->driver->owner);\n"
                "\t\tput_device(&sw->dev);\n"
                "\t}\n",
                "\tif (!IS_ERR_OR_NULL(sw)) {\n"
                "\t\tif (sw->dev.parent && sw->dev.parent->driver)\n"
                "\t\t\tmodule_put(sw->dev.parent->driver->owner);\n"
                "\t\tput_device(&sw->dev);\n"
                "\t}\n",
            ),
            (
                "void usb_role_switch_unregister(struct usb_role_switch *sw)\n"
                "{\n"
                "\tif (!IS_ERR_OR_NULL(sw)) {\n"
                "\t\tsw->registered = false;\n"
                "\t\tdevice_unregister(&sw->dev);\n"
                "\t}\n"
                "}\n",
                "void usb_role_switch_unregister(struct usb_role_switch *sw)\n"
                "{\n"
                "\tif (!IS_ERR_OR_NULL(sw)) {\n"
                "\t\tmutex_lock(&sw->lock);\n"
                "\t\tsw->registered = false;\n"
                "\t\tmutex_unlock(&sw->lock);\n"
                "\t\tdevice_unregister(&sw->dev);\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 21. drivers/usb/misc/ssusb-redriver-nb7vpq904m.c — refcount leaks, NULL token, debugfs
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/misc/ssusb-redriver-nb7vpq904m.c",
        "/* COS17_R5_SSUSB_REDRIVER_FIX */",
        "ssusb-redriver fix i2c_client refcount leaks, orientation_gpio default, token_val NULL, and debugfs release",
        [
            (
                "int redriver_orientation_get(struct device_node *node)\n"
                "{\n"
                "\tstruct ssusb_redriver *redriver;\n"
                "\tstruct i2c_client *client;\n"
                "\n"
                "\tif (!node)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tclient = of_find_i2c_device_by_node(node);\n"
                "\tif (!client)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tredriver = i2c_get_clientdata(client);\n"
                "\tif (!redriver)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!gpio_is_valid(redriver->orientation_gpio))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treturn gpio_get_value(redriver->orientation_gpio);\n"
                "}\n",
                "int redriver_orientation_get(struct device_node *node)\n"
                "{\n"
                "\tstruct ssusb_redriver *redriver; /* COS17_R5_SSUSB_REDRIVER_FIX */\n"
                "\tstruct i2c_client *client;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!node)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tclient = of_find_i2c_device_by_node(node);\n"
                "\tif (!client)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tredriver = i2c_get_clientdata(client);\n"
                "\tif (!redriver || !gpio_is_valid(redriver->orientation_gpio))\n"
                "\t\tret = -EINVAL;\n"
                "\telse\n"
                "\t\tret = gpio_get_value(redriver->orientation_gpio);\n"
                "\n"
                "\tput_device(&client->dev);\n"
                "\treturn ret;\n"
                "}\n",
            ),
            (
                "int redriver_notify_connect(struct device_node *node)\n"
                "{\n"
                "\tstruct ssusb_redriver *redriver;\n"
                "\tstruct i2c_client *client;\n"
                "\n"
                "\tif (!node)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tclient = of_find_i2c_device_by_node(node);\n"
                "\tif (!client)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tredriver = i2c_get_clientdata(client);\n"
                "\tif (!redriver)\n"
                "\t\treturn -EINVAL;\n",
                "int redriver_notify_connect(struct device_node *node)\n"
                "{\n"
                "\tstruct ssusb_redriver *redriver;\n"
                "\tstruct i2c_client *client;\n"
                "\n"
                "\tif (!node)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tclient = of_find_i2c_device_by_node(node);\n"
                "\tif (!client)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tredriver = i2c_get_clientdata(client);\n"
                "\tif (!redriver) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif ((redriver->op_mode == OP_MODE_DEFAULT) ||\n"
                "\t    ((redriver->op_mode != OP_MODE_USB) &&\n"
                "\t     (redriver->op_mode != OP_MODE_USB_AND_DP)) ||\n"
                "\t    (!redriver->ucsi_i2c_write_err))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tdev_dbg(redriver->dev, \"op mode %s\\n\",\n"
                "\t\tOPMODESTR(redriver->op_mode));\n"
                "\n"
                "\t/* !!! assume i2c resume complete here !!! */\n"
                "\tssusb_redriver_channel_update(redriver);\n"
                "\tssusb_redriver_gen_dev_set(redriver);\n"
                "\n"
                "\tredriver->ucsi_i2c_write_err = 0;\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\tif ((redriver->op_mode == OP_MODE_DEFAULT) ||\n"
                "\t    ((redriver->op_mode != OP_MODE_USB) &&\n"
                "\t     (redriver->op_mode != OP_MODE_USB_AND_DP)) ||\n"
                "\t    (!redriver->ucsi_i2c_write_err)) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tdev_dbg(redriver->dev, \"op mode %s\\n\",\n"
                "\t\tOPMODESTR(redriver->op_mode));\n"
                "\n"
                "\t/* !!! assume i2c resume complete here !!! */\n"
                "\tssusb_redriver_channel_update(redriver);\n"
                "\tssusb_redriver_gen_dev_set(redriver);\n"
                "\n"
                "\tredriver->ucsi_i2c_write_err = 0;\n"
                "\tput_device(&client->dev);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "int redriver_notify_disconnect(struct device_node *node)\n"
                "{\n"
                "\tstruct ssusb_redriver *redriver;\n"
                "\tstruct i2c_client *client;\n"
                "\n"
                "\tif (!node)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tclient = of_find_i2c_device_by_node(node);\n"
                "\tif (!client)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tredriver = i2c_get_clientdata(client);\n"
                "\tif (!redriver)\n"
                "\t\treturn -EINVAL;\n",
                "int redriver_notify_disconnect(struct device_node *node)\n"
                "{\n"
                "\tstruct ssusb_redriver *redriver;\n"
                "\tstruct i2c_client *client;\n"
                "\n"
                "\tif (!node)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tclient = of_find_i2c_device_by_node(node);\n"
                "\tif (!client)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tredriver = i2c_get_clientdata(client);\n"
                "\tif (!redriver) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif ((redriver->op_mode == OP_MODE_DEFAULT) ||\n"
                "\t    (redriver->op_mode == OP_MODE_DP) ||\n"
                "\t    (redriver->op_mode == OP_MODE_NONE))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tdev_dbg(redriver->dev, \"disconnect op mode %s\\n\",\n"
                "\t\tOPMODESTR(redriver->op_mode));\n"
                "\n"
                "\tredriver_i2c_reg_set(redriver, GEN_DEV_SET_REG, 0);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\tif ((redriver->op_mode == OP_MODE_DEFAULT) ||\n"
                "\t    (redriver->op_mode == OP_MODE_DP) ||\n"
                "\t    (redriver->op_mode == OP_MODE_NONE)) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tdev_dbg(redriver->dev, \"disconnect op mode %s\\n\",\n"
                "\t\tOPMODESTR(redriver->op_mode));\n"
                "\n"
                "\tredriver_i2c_reg_set(redriver, GEN_DEV_SET_REG, 0);\n"
                "\tput_device(&client->dev);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "int redriver_release_usb_lanes(struct device_node *node)\n"
                "{\n"
                "\tstruct ssusb_redriver *redriver;\n"
                "\tstruct i2c_client *client;\n"
                "\n"
                "\tif (!node)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tclient = of_find_i2c_device_by_node(node);\n"
                "\tif (!client)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tredriver = i2c_get_clientdata(client);\n"
                "\tif (!redriver)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (redriver->op_mode == OP_MODE_DP)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tdev_dbg(redriver->dev, \"display notify 4 lane mode\\n\");\n"
                "\tredriver->op_mode = OP_MODE_DP;\n"
                "\n"
                "\tssusb_redriver_channel_update(redriver);\n"
                "\tssusb_redriver_gen_dev_set(redriver);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "int redriver_release_usb_lanes(struct device_node *node)\n"
                "{\n"
                "\tstruct ssusb_redriver *redriver;\n"
                "\tstruct i2c_client *client;\n"
                "\n"
                "\tif (!node)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tclient = of_find_i2c_device_by_node(node);\n"
                "\tif (!client)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tredriver = i2c_get_clientdata(client);\n"
                "\tif (!redriver) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (redriver->op_mode == OP_MODE_DP) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tdev_dbg(redriver->dev, \"display notify 4 lane mode\\n\");\n"
                "\tredriver->op_mode = OP_MODE_DP;\n"
                "\n"
                "\tssusb_redriver_channel_update(redriver);\n"
                "\tssusb_redriver_gen_dev_set(redriver);\n"
                "\tput_device(&client->dev);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "int redriver_gadget_pullup(struct device_node *node, int is_on)\n"
                "{\n"
                "\tstruct ssusb_redriver *redriver;\n"
                "\tstruct i2c_client *client;\n"
                "\tu8 val;\n"
                "\n"
                "\tif (!node)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tclient = of_find_i2c_device_by_node(node);\n"
                "\tif (!client)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tredriver = i2c_get_clientdata(client);\n"
                "\tif (!redriver)\n"
                "\t\treturn -EINVAL;\n",
                "int redriver_gadget_pullup(struct device_node *node, int is_on)\n"
                "{\n"
                "\tstruct ssusb_redriver *redriver;\n"
                "\tstruct i2c_client *client;\n"
                "\tu8 val;\n"
                "\n"
                "\tif (!node)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tclient = of_find_i2c_device_by_node(node);\n"
                "\tif (!client)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tredriver = i2c_get_clientdata(client);\n"
                "\tif (!redriver) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (redriver->op_mode != OP_MODE_USB)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tval = redriver->gen_dev_val;\n"
                "\tif (!is_on)\n"
                "\t\tval &= ~CHIP_EN;\n"
                "\n"
                "\tredriver_i2c_reg_set(redriver, GEN_DEV_SET_REG, val);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\tif (redriver->op_mode != OP_MODE_USB) {\n"
                "\t\tput_device(&client->dev);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tval = redriver->gen_dev_val;\n"
                "\tif (!is_on)\n"
                "\t\tval &= ~CHIP_EN;\n"
                "\n"
                "\tredriver_i2c_reg_set(redriver, GEN_DEV_SET_REG, val);\n"
                "\tput_device(&client->dev);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\tredriver->dev = &client->dev;\n"
                "\ti2c_set_clientdata(client, redriver);\n",
                "\tredriver->dev = &client->dev;\n"
                "\tredriver->orientation_gpio = -EINVAL;\n"
                "\ti2c_set_clientdata(client, redriver);\n",
            ),
            (
                "\t\t\t\ttoken_val = strsep(&this_buf, \" \");\n"
                "\t\t\t\tif (!isdigit(*token_val))\n"
                "\t\t\t\t\tgoto err;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tcase 'a':\n"
                "\t\t\tcase 'b':\n"
                "\t\t\tcase 'c':\n"
                "\t\t\tcase 'd':\n"
                "\t\t\t\tchannel = *token_chan - 'a';\n"
                "\t\t\t\tchan_mode = CHAN_MODE_DP;\n"
                "\t\t\t\ttoken_val = strsep(&this_buf, \" \");\n"
                "\t\t\t\tif (!isdigit(*token_val))\n"
                "\t\t\t\t\tgoto err;\n",
                "\t\t\t\ttoken_val = strsep(&this_buf, \" \");\n"
                "\t\t\t\tif (!token_val || !isdigit(*token_val))\n"
                "\t\t\t\t\tgoto err;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\tcase 'a':\n"
                "\t\t\tcase 'b':\n"
                "\t\t\tcase 'c':\n"
                "\t\t\tcase 'd':\n"
                "\t\t\t\tchannel = *token_chan - 'a';\n"
                "\t\t\t\tchan_mode = CHAN_MODE_DP;\n"
                "\t\t\t\ttoken_val = strsep(&this_buf, \" \");\n"
                "\t\t\t\tif (!token_val || !isdigit(*token_val))\n"
                "\t\t\t\t\tgoto err;\n",
            ),
            (
                "static const struct file_operations eq_ops = {\n"
                "\t.open\t= eq_status_open,\n"
                "\t.read\t= seq_read,\n"
                "\t.write\t= eq_write,\n"
                "};\n",
                "static const struct file_operations eq_ops = {\n"
                "\t.open\t\t= eq_status_open,\n"
                "\t.read\t\t= seq_read,\n"
                "\t.write\t\t= eq_write,\n"
                "\t.llseek\t\t= seq_lseek,\n"
                "\t.release\t= single_release,\n"
                "};\n",
            ),
            (
                "static const struct file_operations flat_gain_ops = {\n"
                "\t.open\t= flat_gain_status_open,\n"
                "\t.read\t= seq_read,\n"
                "\t.write\t= flat_gain_write,\n"
                "};\n",
                "static const struct file_operations flat_gain_ops = {\n"
                "\t.open\t\t= flat_gain_status_open,\n"
                "\t.read\t\t= seq_read,\n"
                "\t.write\t\t= flat_gain_write,\n"
                "\t.llseek\t\t= seq_lseek,\n"
                "\t.release\t= single_release,\n"
                "};\n",
            ),
            (
                "static const struct file_operations output_comp_ops = {\n"
                "\t.open\t= output_comp_status_open,\n"
                "\t.read\t= seq_read,\n"
                "\t.write\t= output_comp_write,\n"
                "};\n",
                "static const struct file_operations output_comp_ops = {\n"
                "\t.open\t\t= output_comp_status_open,\n"
                "\t.read\t\t= seq_read,\n"
                "\t.write\t\t= output_comp_write,\n"
                "\t.llseek\t\t= seq_lseek,\n"
                "\t.release\t= single_release,\n"
                "};\n",
            ),
            (
                "static const struct file_operations loss_match_ops = {\n"
                "\t.open\t= loss_match_status_open,\n"
                "\t.read\t= seq_read,\n"
                "\t.write\t= loss_match_write,\n"
                "};\n",
                "static const struct file_operations loss_match_ops = {\n"
                "\t.open\t\t= loss_match_status_open,\n"
                "\t.read\t\t= seq_read,\n"
                "\t.write\t\t= loss_match_write,\n"
                "\t.llseek\t\t= seq_lseek,\n"
                "\t.release\t= single_release,\n"
                "};\n",
            ),
            (
                "\tredriver->debug_root = debugfs_create_dir(\"ssusb_redriver\", NULL);\n"
                "\tif (!redriver->debug_root) {\n"
                "\t\tdev_warn(redriver->dev, \"Couldn't create debug dir\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tredriver->debug_root = debugfs_create_dir(\"ssusb_redriver\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(redriver->debug_root)) {\n"
                "\t\tdev_warn(redriver->dev, \"Couldn't create debug dir\\n\");\n"
                "\t\tredriver->debug_root = NULL;\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 22. drivers/usb/common/debug.c — uninitialized str on unknown recipient
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/common/debug.c",
        "/* COS17_R5_USB_COMMON_DEBUG_FIX */",
        "usb/common/debug.c add default cases so output buffer is always initialized",
        [
            (
                "\tcase USB_RECIP_ENDPOINT:\n"
                "\t\tsnprintf(str, size, \"Get Endpoint Status(ep%d%s)\",\n"
                "\t\t\t wIndex & ~USB_DIR_IN,\n"
                "\t\t\t wIndex & USB_DIR_IN ? \"in\" : \"out\");\n"
                "\t\tbreak;\n"
                "\t}\n"
                "}\n",
                "\tcase USB_RECIP_ENDPOINT:\n"
                "\t\tsnprintf(str, size, \"Get Endpoint Status(ep%d%s)\",\n"
                "\t\t\t wIndex & ~USB_DIR_IN,\n"
                "\t\t\t wIndex & USB_DIR_IN ? \"in\" : \"out\");\n"
                "\t\tbreak;\n"
                "\tdefault: /* COS17_R5_USB_COMMON_DEBUG_FIX */\n"
                "\t\tsnprintf(str, size, \"Get Unknown Status(Recip = %02x)\",\n"
                "\t\t\t bRequestType & USB_RECIP_MASK);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\tcase USB_RECIP_ENDPOINT:\n"
                "\t\tsnprintf(str, size, \"%s Endpoint Feature(%s ep%d%s)\",\n"
                "\t\t\t bRequest == USB_REQ_CLEAR_FEATURE ? \"Clear\" : \"Set\",\n"
                "\t\t\t wValue == USB_ENDPOINT_HALT ? \"Halt\" : \"UNKNOWN\",\n"
                "\t\t\t wIndex & ~USB_DIR_IN,\n"
                "\t\t\t wIndex & USB_DIR_IN ? \"in\" : \"out\");\n"
                "\t\tbreak;\n"
                "\t}\n"
                "}\n",
                "\tcase USB_RECIP_ENDPOINT:\n"
                "\t\tsnprintf(str, size, \"%s Endpoint Feature(%s ep%d%s)\",\n"
                "\t\t\t bRequest == USB_REQ_CLEAR_FEATURE ? \"Clear\" : \"Set\",\n"
                "\t\t\t wValue == USB_ENDPOINT_HALT ? \"Halt\" : \"UNKNOWN\",\n"
                "\t\t\t wIndex & ~USB_DIR_IN,\n"
                "\t\t\t wIndex & USB_DIR_IN ? \"in\" : \"out\");\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tsnprintf(str, size, \"%s Unknown Feature(Recip = %02x)\",\n"
                "\t\t\t bRequest == USB_REQ_CLEAR_FEATURE ? \"Clear\" : \"Set\",\n"
                "\t\t\t bRequestType & USB_RECIP_MASK);\n"
                "\t\tbreak;\n"
                "\t}\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 23. drivers/usb/host/ehci-platform.c — sync cancel_delayed_work_sync
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/host/ehci-platform.c",
        "/* COS17_R5_EHCI_PLATFORM_FIX */",
        "ehci-platform.c use cancel_delayed_work_sync in quirk_poll_end",
        [
            (
                "static void quirk_poll_end(struct ehci_platform_priv *priv)\n"
                "{\n"
                "\tdel_timer_sync(&priv->poll_timer);\n"
                "\tcancel_delayed_work(&priv->poll_work);\n"
                "}\n",
                "static void quirk_poll_end(struct ehci_platform_priv *priv)\n"
                "{\n"
                "\tdel_timer_sync(&priv->poll_timer);\n"
                "\tcancel_delayed_work_sync(&priv->poll_work); /* COS17_R5_EHCI_PLATFORM_FIX */\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 24. drivers/usb/host/pci-quirks.c — pci_dev_put on early break
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/host/pci-quirks.c",
        "/* COS17_R5_USB_PCI_QUIRKS_FIX */",
        "pci-quirks.c release companion pci_dev refcount on early break",
        [
            (
                "\tfor_each_pci_dev(companion) {\n"
                "\t\tif (companion->class == PCI_CLASS_SERIAL_USB_EHCI &&\n"
                "\t\t    companion->vendor == PCI_VENDOR_ID_INTEL) {\n"
                "\t\t\tehci_found = true;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
                "\tfor_each_pci_dev(companion) {\n"
                "\t\tif (companion->class == PCI_CLASS_SERIAL_USB_EHCI &&\n"
                "\t\t    companion->vendor == PCI_VENDOR_ID_INTEL) {\n"
                "\t\t\tehci_found = true;\n"
                "\t\t\tpci_dev_put(companion); /* COS17_R5_USB_PCI_QUIRKS_FIX */\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 25. drivers/usb/host/xhci-hub.c — 1-based port index & URB DMA/refcount cleanup
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/host/xhci-hub.c",
        "/* COS17_R5_XHCI_HUB_FIX */",
        "xhci-hub.c fix 1-based wIndex+1 in ehset test mode and URB DMA/refcount unwind",
        [
            (
                "\tusb_get_urb(urb);\n"
                "\tatomic_inc(&urb->use_count);\n"
                "\tatomic_inc(&urb->dev->urbnum);\n"
                "\tusb_hcd_map_urb_for_dma(hcd, urb, GFP_KERNEL);\n"
                "\turb->context = done;\n"
                "\treturn urb;\n"
                "}\n",
                "\tif (usb_hcd_map_urb_for_dma(hcd, urb, GFP_KERNEL)) { /* COS17_R5_XHCI_HUB_FIX */\n"
                "\t\tusb_free_urb(urb);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\tusb_get_urb(urb);\n"
                "\tatomic_inc(&urb->use_count);\n"
                "\tatomic_inc(&urb->dev->urbnum);\n"
                "\turb->context = done;\n"
                "\treturn urb;\n"
                "}\n",
            ),
            (
                "\t/* Now complete just the SETUP stage */\n"
                "\tspin_lock_irqsave(&xhci->lock, flags);\n"
                "\tretval = xhci_submit_single_step_set_feature(hcd, urb, 1);\n"
                "\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\tif (retval)\n"
                "\t\tgoto out1;\n",
                "\t/* Now complete just the SETUP stage */\n"
                "\tspin_lock_irqsave(&xhci->lock, flags);\n"
                "\tretval = xhci_submit_single_step_set_feature(hcd, urb, 1);\n"
                "\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\tif (retval) {\n"
                "\t\tusb_hcd_unmap_urb_for_dma(hcd, urb);\n"
                "\t\tatomic_dec(&urb->dev->urbnum);\n"
                "\t\tatomic_dec(&urb->use_count);\n"
                "\t\tusb_put_urb(urb);\n"
                "\t\tgoto out1;\n"
                "\t}\n",
            ),
            (
                "\tspin_lock_irqsave(&xhci->lock, flags);\n"
                "\tretval = xhci_submit_single_step_set_feature(hcd, urb, 0);\n"
                "\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\tif (!retval && !wait_for_completion_timeout(&done,\n"
                "\t\t\t\t\t\tmsecs_to_jiffies(2000))) {\n"
                "\t\tusb_kill_urb(urb);\n"
                "\t\tretval = -ETIMEDOUT;\n"
                "\t\txhci_err(xhci, \"%s IN stage timed out on ep0\\n\", __func__);\n"
                "\t}\n",
                "\tspin_lock_irqsave(&xhci->lock, flags);\n"
                "\tretval = xhci_submit_single_step_set_feature(hcd, urb, 0);\n"
                "\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\tif (retval) {\n"
                "\t\tusb_hcd_unmap_urb_for_dma(hcd, urb);\n"
                "\t\tatomic_dec(&urb->dev->urbnum);\n"
                "\t\tatomic_dec(&urb->use_count);\n"
                "\t\tusb_put_urb(urb);\n"
                "\t} else if (!wait_for_completion_timeout(&done,\n"
                "\t\t\t\t\t\tmsecs_to_jiffies(2000))) {\n"
                "\t\tusb_kill_urb(urb);\n"
                "\t\tretval = -ETIMEDOUT;\n"
                "\t\txhci_err(xhci, \"%s IN stage timed out on ep0\\n\", __func__);\n"
                "\t}\n",
            ),
            (
                "\t\t\tif (test_mode == 6) { /* TEST_SINGLE_STEP_SET_FEATURE */\n"
                "\t\t\t\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\t\t\t\tretval = xhci_ehset_single_step_set_feature(hcd,\n"
                "\t\t\t\t\t\t\t\t\twIndex);\n"
                "\t\t\t\tspin_lock_irqsave(&xhci->lock, flags);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n",
                "\t\t\tif (test_mode == 6) { /* TEST_SINGLE_STEP_SET_FEATURE */\n"
                "\t\t\t\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\t\t\t\tretval = xhci_ehset_single_step_set_feature(hcd,\n"
                "\t\t\t\t\t\t\t\twIndex + 1);\n"
                "\t\t\t\tspin_lock_irqsave(&xhci->lock, flags);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 26. drivers/usb/host/xhci-mem.c — vdev overwrite, sec intr OOB/loop, port_caps OOB, rhub NULL, er leak
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/host/xhci-mem.c",
        "/* COS17_R5_XHCI_MEM_FIX */",
        "xhci-mem.c fix vdev clobber/off-by-one, sec intr bounds/loop, port_caps OOB, rhub alloc check, and er leak",
        [
            (
                "\t\t\t/* are any devices using this tt_info? */\n"
                "\t\t\tfor (i = 1; i < HCS_MAX_SLOTS(xhci->hcs_params1); i++) {\n"
                "\t\t\t\tvdev = xhci->devs[i];\n"
                "\t\t\t\tif (vdev && (vdev->tt_info == tt_info))\n"
                "\t\t\t\t\txhci_free_virt_devices_depth_first(\n"
                "\t\t\t\t\t\txhci, i);\n"
                "\t\t\t}\n",
                "\t\t\t/* are any devices using this tt_info? */\n"
                "\t\t\tfor (i = 1; i <= HCS_MAX_SLOTS(xhci->hcs_params1); i++) { /* COS17_R5_XHCI_MEM_FIX */\n"
                "\t\t\t\tstruct xhci_virt_device *child = xhci->devs[i];\n"
                "\n"
                "\t\t\t\tif (child && (child->tt_info == tt_info))\n"
                "\t\t\t\t\txhci_free_virt_devices_depth_first(\n"
                "\t\t\t\t\t\txhci, i);\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (!deq) {\n"
                "\t\tpr_debug(\"%s: event ring handling not required\\n\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tseg = xhci->sec_event_ring[intr_num]->first_seg;\n"
                "\tsegment_offset = deq - seg->dma;\n"
                "\n"
                "\t/* find out virtual address of the last acked event trb */\n"
                "\terdp_trb = current_trb = &seg->trbs[0] +\n"
                "\t\t\t\t(segment_offset/sizeof(*current_trb));\n"
                "\n"
                "\t/* read cycle state of the last acked trb to find out CCS */\n"
                "\txhci->sec_event_ring[intr_num]->cycle_state =\n"
                "\t\tle32_to_cpu(current_trb->event_cmd.flags) & TRB_CYCLE;\n"
                "\n"
                "\twhile (1) {\n"
                "\t\t/* last trb of the event ring: toggle cycle state */\n"
                "\t\tif (current_trb == &seg->trbs[TRBS_PER_SEGMENT - 1]) {\n"
                "\t\t\txhci->sec_event_ring[intr_num]->cycle_state ^= 1;\n"
                "\t\t\tcurrent_trb = &seg->trbs[0];\n"
                "\t\t} else {\n"
                "\t\t\tcurrent_trb++;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* cycle state transition */\n"
                "\t\tif ((le32_to_cpu(current_trb->event_cmd.flags) & TRB_CYCLE) !=\n"
                "\t\t    xhci->sec_event_ring[intr_num]->cycle_state)\n"
                "\t\t\tbreak;\n"
                "\t}\n",
                "\tif (!deq || !xhci->sec_event_ring || !xhci->sec_event_ring[intr_num] ||\n"
                "\t    !xhci->sec_event_ring[intr_num]->first_seg) {\n"
                "\t\tpr_debug(\"%s: event ring handling not required\\n\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tseg = xhci->sec_event_ring[intr_num]->first_seg;\n"
                "\tif (deq < seg->dma || deq >= seg->dma + TRB_SEGMENT_SIZE) {\n"
                "\t\txhci_warn(xhci, \"invalid sec intr#%u erdp %pad\\n\",\n"
                "\t\t\t  intr_num, &deq);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tsegment_offset = deq - seg->dma;\n"
                "\n"
                "\t/* find out virtual address of the last acked event trb */\n"
                "\terdp_trb = current_trb = &seg->trbs[0] +\n"
                "\t\t\t\t(segment_offset/sizeof(*current_trb));\n"
                "\n"
                "\t/* read cycle state of the last acked trb to find out CCS */\n"
                "\txhci->sec_event_ring[intr_num]->cycle_state =\n"
                "\t\tle32_to_cpu(current_trb->event_cmd.flags) & TRB_CYCLE;\n"
                "\n"
                "\twhile (1) {\n"
                "\t\t/* last trb of the event ring: toggle cycle state */\n"
                "\t\tif (current_trb == &seg->trbs[TRBS_PER_SEGMENT - 1]) {\n"
                "\t\t\txhci->sec_event_ring[intr_num]->cycle_state ^= 1;\n"
                "\t\t\tcurrent_trb = &seg->trbs[0];\n"
                "\t\t} else {\n"
                "\t\t\tcurrent_trb++;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* cycle state transition */\n"
                "\t\tif ((le32_to_cpu(current_trb->event_cmd.flags) & TRB_CYCLE) !=\n"
                "\t\t    xhci->sec_event_ring[intr_num]->cycle_state)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\t/* prevent infinite loop if HW never toggled cycle bit */\n"
                "\t\tif (current_trb == erdp_trb)\n"
                "\t\t\tbreak;\n"
                "\t}\n",
            ),
            (
                "\tif (intr_num >= xhci->max_interrupters) {\n"
                "\t\txhci_err(xhci, \"invalid secondary interrupter num %d\\n\",\n"
                "\t\t\tintr_num);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!xhci->sec_erst) {\n",
                "\tif (!intr_num || intr_num >= xhci->max_interrupters) {\n"
                "\t\txhci_err(xhci, \"invalid secondary interrupter num %d\\n\",\n"
                "\t\t\tintr_num);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!xhci->sec_erst || !xhci->sec_event_ring) {\n",
            ),
            (
                "\tport_cap = &xhci->port_caps[xhci->num_port_caps++];\n"
                "\tif (xhci->num_port_caps > max_caps)\n"
                "\t\treturn;\n",
                "\tif (xhci->num_port_caps >= max_caps)\n"
                "\t\treturn;\n"
                "\tport_cap = &xhci->port_caps[xhci->num_port_caps++];\n",
            ),
            (
                "static void xhci_create_rhub_port_array(struct xhci_hcd *xhci,\n"
                "\t\t\t\t\tstruct xhci_hub *rhub, gfp_t flags)\n"
                "{\n"
                "\tint port_index = 0;\n"
                "\tint i;\n"
                "\tstruct device *dev = xhci_to_hcd(xhci)->self.sysdev;\n"
                "\n"
                "\tif (!rhub->num_ports)\n"
                "\t\treturn;\n"
                "\trhub->ports = kcalloc_node(rhub->num_ports, sizeof(rhub->ports), flags,\n"
                "\t\t\tdev_to_node(dev));\n"
                "\tfor (i = 0; i < HCS_MAX_PORTS(xhci->hcs_params1); i++) {\n"
                "\t\tif (xhci->hw_ports[i].rhub != rhub ||\n"
                "\t\t    xhci->hw_ports[i].hcd_portnum == DUPLICATE_ENTRY)\n"
                "\t\t\tcontinue;\n"
                "\t\txhci->hw_ports[i].hcd_portnum = port_index;\n"
                "\t\trhub->ports[port_index] = &xhci->hw_ports[i];\n"
                "\t\tport_index++;\n"
                "\t\tif (port_index == rhub->num_ports)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "}\n",
                "static int xhci_create_rhub_port_array(struct xhci_hcd *xhci,\n"
                "\t\t\t\t       struct xhci_hub *rhub, gfp_t flags)\n"
                "{\n"
                "\tint port_index = 0;\n"
                "\tint i;\n"
                "\tstruct device *dev = xhci_to_hcd(xhci)->self.sysdev;\n"
                "\n"
                "\tif (!rhub->num_ports)\n"
                "\t\treturn 0;\n"
                "\trhub->ports = kcalloc_node(rhub->num_ports, sizeof(*rhub->ports), flags,\n"
                "\t\t\tdev_to_node(dev));\n"
                "\tif (!rhub->ports)\n"
                "\t\treturn -ENOMEM;\n"
                "\tfor (i = 0; i < HCS_MAX_PORTS(xhci->hcs_params1); i++) {\n"
                "\t\tif (xhci->hw_ports[i].rhub != rhub ||\n"
                "\t\t    xhci->hw_ports[i].hcd_portnum == DUPLICATE_ENTRY)\n"
                "\t\t\tcontinue;\n"
                "\t\txhci->hw_ports[i].hcd_portnum = port_index;\n"
                "\t\trhub->ports[port_index] = &xhci->hw_ports[i];\n"
                "\t\tport_index++;\n"
                "\t\tif (port_index == rhub->num_ports)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\txhci_create_rhub_port_array(xhci, &xhci->usb2_rhub, flags);\n"
                "\txhci_create_rhub_port_array(xhci, &xhci->usb3_rhub, flags);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\tif (xhci_create_rhub_port_array(xhci, &xhci->usb2_rhub, flags))\n"
                "\t\treturn -ENOMEM;\n"
                "\tif (xhci_create_rhub_port_array(xhci, &xhci->usb3_rhub, flags))\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\t*er = xhci_ring_alloc(xhci, ERST_NUM_SEGS, 1, TYPE_EVENT, 0, flags);\n"
                "\tif (!*er)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tret = xhci_alloc_erst(xhci, *er, erst, flags);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n",
                "\t*er = xhci_ring_alloc(xhci, ERST_NUM_SEGS, 1, TYPE_EVENT, 0, flags);\n"
                "\tif (!*er)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tret = xhci_alloc_erst(xhci, *er, erst, flags);\n"
                "\tif (ret) {\n"
                "\t\txhci_ring_free(xhci, *er);\n"
                "\t\t*er = NULL;\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tif ((xhci->xhc_state & XHCI_STATE_HALTED) || !xhci->sec_ir_set\n"
                "\t\t|| !xhci->sec_event_ring || !xhci->sec_erst ||\n"
                "\t\tintr_num >= xhci->max_interrupters) {\n",
                "\tif ((xhci->xhc_state & XHCI_STATE_HALTED) || !xhci->sec_ir_set\n"
                "\t\t|| !xhci->sec_event_ring || !xhci->sec_erst ||\n"
                "\t\t!intr_num || intr_num >= xhci->max_interrupters) {\n",
            ),
        ],
    )

    # =========================================================================
    # 27. drivers/usb/host/xhci-pci.c — clear dangling shared_hcd on probe fail
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/host/xhci-pci.c",
        "/* COS17_R5_XHCI_PCI_FIX */",
        "xhci-pci.c clear dangling xhci->shared_hcd on probe error path",
        [
            (
                "put_usb3_hcd:\n"
                "\tusb_put_hcd(xhci->shared_hcd);\n"
                "dealloc_usb2_hcd:\n",
                "put_usb3_hcd:\n"
                "\tusb_put_hcd(xhci->shared_hcd);\n"
                "\txhci->shared_hcd = NULL; /* COS17_R5_XHCI_PCI_FIX */\n"
                "dealloc_usb2_hcd:\n",
            ),
        ],
    )

    # =========================================================================
    # 28. drivers/usb/host/xhci-plat.c — dangling shared_hcd & NULL hcd in 5 PM callbacks
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/host/xhci-plat.c",
        "/* COS17_R5_XHCI_PLAT_FIX */",
        "xhci-plat.c clear dangling xhci->shared_hcd and check hcd before hcd_to_xhci in 5 PM callbacks",
        [
            (
                "put_usb3_hcd:\n"
                "\tusb_put_hcd(xhci->shared_hcd);\n"
                "\n"
                "dealloc_usb2_hcd:\n",
                "put_usb3_hcd:\n"
                "\tusb_put_hcd(xhci->shared_hcd);\n"
                "\txhci->shared_hcd = NULL; /* COS17_R5_XHCI_PLAT_FIX */\n"
                "\n"
                "dealloc_usb2_hcd:\n",
            ),
            (
                "static int xhci_plat_suspend(struct device *dev)\n"
                "{\n"
                "\tstruct usb_hcd  *hcd = dev_get_drvdata(dev);\n"
                "\tstruct xhci_hcd *xhci = hcd_to_xhci(hcd);\n"
                "\n"
                "\tif (!xhci)\n"
                "\t\treturn 0;\n",
                "static int xhci_plat_suspend(struct device *dev)\n"
                "{\n"
                "\tstruct usb_hcd  *hcd = dev_get_drvdata(dev);\n"
                "\tstruct xhci_hcd *xhci;\n"
                "\n"
                "\tif (!hcd)\n"
                "\t\treturn 0;\n"
                "\txhci = hcd_to_xhci(hcd);\n"
                "\tif (!xhci)\n"
                "\t\treturn 0;\n",
            ),
            (
                "static int xhci_plat_resume(struct device *dev)\n"
                "{\n"
                "\tstruct usb_hcd  *hcd = dev_get_drvdata(dev);\n"
                "\tstruct xhci_hcd *xhci = hcd_to_xhci(hcd);\n"
                "\tint ret;\n"
                "\n"
                "\tif (!xhci)\n"
                "\t\treturn 0;\n",
                "static int xhci_plat_resume(struct device *dev)\n"
                "{\n"
                "\tstruct usb_hcd  *hcd = dev_get_drvdata(dev);\n"
                "\tstruct xhci_hcd *xhci;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!hcd)\n"
                "\t\treturn 0;\n"
                "\txhci = hcd_to_xhci(hcd);\n"
                "\tif (!xhci)\n"
                "\t\treturn 0;\n",
            ),
            (
                "static int xhci_plat_restore(struct device *dev)\n"
                "{\n"
                "\tstruct usb_hcd  *hcd = dev_get_drvdata(dev);\n"
                "\tstruct xhci_hcd *xhci = hcd_to_xhci(hcd);\n"
                "\tint ret;\n"
                "\n"
                "\tif (!xhci)\n"
                "\t\treturn 0;\n",
                "static int xhci_plat_restore(struct device *dev)\n"
                "{\n"
                "\tstruct usb_hcd  *hcd = dev_get_drvdata(dev);\n"
                "\tstruct xhci_hcd *xhci;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!hcd)\n"
                "\t\treturn 0;\n"
                "\txhci = hcd_to_xhci(hcd);\n"
                "\tif (!xhci)\n"
                "\t\treturn 0;\n",
            ),
            (
                "static int __maybe_unused xhci_plat_runtime_suspend(struct device *dev)\n"
                "{\n"
                "\tstruct usb_hcd  *hcd = dev_get_drvdata(dev);\n"
                "\tstruct xhci_hcd *xhci = hcd_to_xhci(hcd);\n"
                "\n"
                "\tif (!xhci)\n"
                "\t\treturn 0;\n",
                "static int __maybe_unused xhci_plat_runtime_suspend(struct device *dev)\n"
                "{\n"
                "\tstruct usb_hcd  *hcd = dev_get_drvdata(dev);\n"
                "\tstruct xhci_hcd *xhci;\n"
                "\n"
                "\tif (!hcd)\n"
                "\t\treturn 0;\n"
                "\txhci = hcd_to_xhci(hcd);\n"
                "\tif (!xhci)\n"
                "\t\treturn 0;\n",
            ),
            (
                "static int __maybe_unused xhci_plat_runtime_resume(struct device *dev)\n"
                "{\n"
                "\tstruct usb_hcd  *hcd = dev_get_drvdata(dev);\n"
                "\tstruct xhci_hcd *xhci = hcd_to_xhci(hcd);\n"
                "\tint ret;\n"
                "\n"
                "\tif (!xhci)\n"
                "\t\treturn 0;\n",
                "static int __maybe_unused xhci_plat_runtime_resume(struct device *dev)\n"
                "{\n"
                "\tstruct usb_hcd  *hcd = dev_get_drvdata(dev);\n"
                "\tstruct xhci_hcd *xhci;\n"
                "\tint ret;\n"
                "\n"
                "\tif (!hcd)\n"
                "\t\treturn 0;\n"
                "\txhci = hcd_to_xhci(hcd);\n"
                "\tif (!xhci)\n"
                "\t\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 29. drivers/usb/host/xhci-ring.c — 8 bugs (stream loop, NULLs, ZLP TRB, slab OOB, isoc UAF)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/host/xhci-ring.c",
        "/* COS17_R5_XHCI_RING_FIX */",
        "xhci-ring.c fix stream deq wrap, cmd leaks, NULL vdev/cmd_list/event_ring/ep_ring, ZLP TRB, slab OOB, and isoc UAF",
        [
            (
                "\tstruct xhci_virt_device *dev = xhci->devs[slot_id];\n"
                "\tstruct xhci_virt_ep *ep = &dev->eps[ep_index];\n"
                "\tstruct xhci_ring *ep_ring;\n",
                "\tstruct xhci_virt_device *dev = xhci->devs[slot_id];\n"
                "\tstruct xhci_ring *ep_ring;\n",
            ),
            (
                "\t\t/* Search wrapped around, bail out */\n"
                "\t\tif (new_deq == ep->ring->dequeue) {\n",
                "\t\t/* Search wrapped around, bail out */\n"
                "\t\tif (new_deq == ep_ring->dequeue) { /* COS17_R5_XHCI_RING_FIX */\n",
            ),
            (
                "\t\txhci_dbg_trace(xhci, trace_xhci_dbg_quirks,\n"
                "\t\t\t\t\"Queueing configure endpoint command\");\n"
                "\t\txhci_queue_configure_endpoint(xhci, command,\n"
                "\t\t\t\txhci->devs[slot_id]->in_ctx->dma, slot_id,\n"
                "\t\t\t\tfalse);\n"
                "\t\txhci_ring_cmd_db(xhci);\n",
                "\t\txhci_dbg_trace(xhci, trace_xhci_dbg_quirks,\n"
                "\t\t\t\t\"Queueing configure endpoint command\");\n"
                "\t\tif (xhci_queue_configure_endpoint(xhci, command,\n"
                "\t\t\t\txhci->devs[slot_id]->in_ctx->dma, slot_id,\n"
                "\t\t\t\tfalse)) {\n"
                "\t\t\txhci_free_command(xhci, command);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\txhci_ring_cmd_db(xhci);\n",
            ),
            (
                "\tvirt_dev = xhci->devs[slot_id];\n"
                "\tctrl_ctx = xhci_get_input_control_ctx(virt_dev->in_ctx);\n",
                "\tvirt_dev = xhci->devs[slot_id];\n"
                "\tif (!virt_dev)\n"
                "\t\treturn;\n"
                "\tctrl_ctx = xhci_get_input_control_ctx(virt_dev->in_ctx);\n",
            ),
            (
                "\tvdev = xhci->devs[slot_id];\n"
                "\tslot_ctx = xhci_get_slot_ctx(xhci, vdev->out_ctx);\n"
                "\ttrace_xhci_handle_cmd_addr_dev(slot_ctx);\n"
                "}\n",
                "\tvdev = xhci->devs[slot_id];\n"
                "\tif (!vdev)\n"
                "\t\treturn;\n"
                "\tslot_ctx = xhci_get_slot_ctx(xhci, vdev->out_ctx);\n"
                "\ttrace_xhci_handle_cmd_addr_dev(slot_ctx);\n"
                "}\n",
            ),
            (
                "\tvdev = xhci->devs[slot_id];\n"
                "\tslot_ctx = xhci_get_slot_ctx(xhci, vdev->out_ctx);\n"
                "\ttrace_xhci_handle_cmd_reset_dev(slot_ctx);\n"
                "\n"
                "\txhci_dbg(xhci, \"Completed reset device command.\\n\");\n"
                "\tif (!xhci->devs[slot_id])\n"
                "\t\txhci_warn(xhci, \"Reset device command completion \"\n"
                "\t\t\t\t\"for disabled slot %u\\n\", slot_id);\n"
                "}\n",
                "\tvdev = xhci->devs[slot_id];\n"
                "\tif (!vdev) {\n"
                "\t\txhci_warn(xhci, \"Reset device command completion \"\n"
                "\t\t\t\t\"for disabled slot %u\\n\", slot_id);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tslot_ctx = xhci_get_slot_ctx(xhci, vdev->out_ctx);\n"
                "\ttrace_xhci_handle_cmd_reset_dev(slot_ctx);\n"
                "\n"
                "\txhci_dbg(xhci, \"Completed reset device command.\\n\");\n"
                "}\n",
            ),
            (
                "\tcmd = list_first_entry(&xhci->cmd_list, struct xhci_command, cmd_list);\n"
                "\n"
                "\tcancel_delayed_work(&xhci->cmd_timer);\n",
                "\tcmd = list_first_entry_or_null(&xhci->cmd_list, struct xhci_command,\n"
                "\t\t\t\t       cmd_list);\n"
                "\tif (!cmd) {\n"
                "\t\txhci_err(xhci, \"Command completion with empty command list\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcancel_delayed_work(&xhci->cmd_timer);\n",
            ),
            (
                "\tep->ep_state |= EP_HALTED;\n"
                "\n"
                "\txhci_queue_reset_ep(xhci, command, slot_id, ep_index, reset_type);\n",
                "\tif (xhci_queue_reset_ep(xhci, command, slot_id, ep_index,\n"
                "\t\t\t\treset_type)) {\n"
                "\t\txhci_free_command(xhci, command);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tep->ep_state |= EP_HALTED;\n",
            ),
            (
                "\tevent_ring_deq = xhci->event_ring->dequeue;\n"
                "\t/* FIXME this should be a delayed service routine\n"
                "\t * that clears the EHB.\n"
                "\t */\n"
                "\twhile (xhci_handle_event(xhci) > 0) {\n",
                "\tif (!xhci->event_ring) {\n"
                "\t\tret = IRQ_HANDLED;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tevent_ring_deq = xhci->event_ring->dequeue;\n"
                "\t/* FIXME this should be a delayed service routine\n"
                "\t * that clears the EHB.\n"
                "\t */\n"
                "\twhile (xhci_handle_event(xhci) > 0) {\n",
            ),
            (
                "\tret = prepare_transfer(xhci, xhci->devs[slot_id],\n"
                "\t\t\tep_index, urb->stream_id,\n"
                "\t\t\tnum_trbs, urb, 0, mem_flags);\n"
                "\tif (unlikely(ret < 0))\n"
                "\t\treturn ret;\n"
                "\n"
                "\turb_priv = urb->hcpriv;\n"
                "\n"
                "\t/* Deal with URB_ZERO_PACKET - need one more td/trb */\n"
                "\tif (urb->transfer_flags & URB_ZERO_PACKET && urb_priv->num_tds > 1)\n"
                "\t\tneed_zero_pkt = true;\n",
                "\turb_priv = urb->hcpriv;\n"
                "\n"
                "\t/* Deal with URB_ZERO_PACKET - need one more td/trb */\n"
                "\tif (urb->transfer_flags & URB_ZERO_PACKET && urb_priv->num_tds > 1)\n"
                "\t\tneed_zero_pkt = true;\n"
                "\n"
                "\tret = prepare_transfer(xhci, xhci->devs[slot_id],\n"
                "\t\t\tep_index, urb->stream_id,\n"
                "\t\t\tneed_zero_pkt ? num_trbs + 1 : num_trbs,\n"
                "\t\t\turb, 0, mem_flags);\n"
                "\tif (unlikely(ret < 0))\n"
                "\t\treturn ret;\n",
            ),
            (
                "\turb_priv = kzalloc(sizeof(struct urb_priv) +\n"
                "\t\t\t\t  sizeof(struct xhci_td *), GFP_ATOMIC);\n"
                "\tif (!urb_priv)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\ttd = &urb_priv->td[0];\n"
                "\turb_priv->num_tds = 1;\n"
                "\turb_priv->num_tds_done = 0;\n"
                "\turb->hcpriv = urb_priv;\n"
                "\n"
                "\tnum_trbs = is_setup ? 1 : 2;\n"
                "\n"
                "\tret = prepare_transfer(xhci, xhci->devs[slot_id],\n"
                "\t\t\tep_index, urb->stream_id,\n"
                "\t\t\tnum_trbs, urb, 0, GFP_ATOMIC);\n"
                "\tif (ret < 0) {\n"
                "\t\tkfree(urb_priv);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\turb_priv = kzalloc(struct_size(urb_priv, td, 1), GFP_ATOMIC);\n"
                "\tif (!urb_priv)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\ttd = &urb_priv->td[0];\n"
                "\turb_priv->num_tds = 1;\n"
                "\turb_priv->num_tds_done = 0;\n"
                "\turb->hcpriv = urb_priv;\n"
                "\n"
                "\tnum_trbs = is_setup ? 1 : 2;\n"
                "\n"
                "\tret = prepare_transfer(xhci, xhci->devs[slot_id],\n"
                "\t\t\tep_index, urb->stream_id,\n"
                "\t\t\tnum_trbs, urb, 0, GFP_ATOMIC);\n"
                "\tif (ret < 0) {\n"
                "\t\turb->hcpriv = NULL;\n"
                "\t\tkfree(urb_priv);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\t\t/* Check TD length */\n"
                "\t\tif (running_total != td_len) {\n"
                "\t\t\txhci_err(xhci, \"ISOC TD length unmatch\\n\");\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto cleanup;\n"
                "\t\t}\n",
                "\t\t/* Check TD length */\n"
                "\t\tif (running_total != td_len) {\n"
                "\t\t\txhci_err(xhci, \"ISOC TD length unmatch\\n\");\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\ti++;\n"
                "\t\t\tgoto cleanup;\n"
                "\t\t}\n",
            ),
            (
                "\txdev = xhci->devs[slot_id];\n"
                "\txep = &xhci->devs[slot_id]->eps[ep_index];\n"
                "\tep_ring = xdev->eps[ep_index].ring;\n"
                "\tep_ctx = xhci_get_ep_ctx(xhci, xdev->out_ctx, ep_index);\n",
                "\txdev = xhci->devs[slot_id];\n"
                "\txep = &xhci->devs[slot_id]->eps[ep_index];\n"
                "\tep_ring = xdev->eps[ep_index].ring;\n"
                "\tif (!ep_ring)\n"
                "\t\treturn -EINVAL;\n"
                "\tep_ctx = xhci_get_ep_ctx(xhci, xdev->out_ctx, ep_index);\n",
            ),
        ],
    )

    # =========================================================================
    # 30. drivers/usb/host/xhci.c — 12 bugs (timer, primary_hcd, temp_buf, stop_ep, SSP OOB, deq_state, streams, slot_id, raw_port, TT, sgtable)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/host/xhci.c",
        "/* COS17_R5_XHCI_CORE_FIX */",
        "xhci.c fix timer/resume/temp_buf/stop_ep/SSP OOB/deq_state/streams/slot/port/TT/sgtable bugs",
        [
            (
                "\tretval = xhci_mem_init(xhci, GFP_KERNEL);\n"
                "\txhci_dbg_trace(xhci, trace_xhci_dbg_init, \"Finished xhci_init\");\n"
                "\n"
                "\t/* Initializing Compliance Mode Recovery Data If Needed */\n",
                "\tretval = xhci_mem_init(xhci, GFP_KERNEL);\n"
                "\txhci_dbg_trace(xhci, trace_xhci_dbg_init, \"Finished xhci_init\");\n"
                "\tif (retval) /* COS17_R5_XHCI_CORE_FIX */\n"
                "\t\treturn retval;\n"
                "\n"
                "\t/* Initializing Compliance Mode Recovery Data If Needed */\n",
            ),
            (
                "\t\txhci_dbg(xhci, \"Initialize the xhci_hcd\\n\");\n"
                "\t\tretval = xhci_init(hcd->primary_hcd);\n"
                "\t\tif (retval)\n"
                "\t\t\treturn retval;\n"
                "\t\tcomp_timer_running = true;\n"
                "\n"
                "\t\txhci_dbg(xhci, \"Start the primary HCD\\n\");\n"
                "\t\tretval = xhci_run(hcd->primary_hcd);\n",
                "\t\txhci_dbg(xhci, \"Initialize the xhci_hcd\\n\");\n"
                "\t\tretval = xhci_init(xhci_to_hcd(xhci));\n"
                "\t\tif (retval)\n"
                "\t\t\treturn retval;\n"
                "\t\tcomp_timer_running = true;\n"
                "\n"
                "\t\txhci_dbg(xhci, \"Start the primary HCD\\n\");\n"
                "\t\tretval = xhci_run(xhci_to_hcd(xhci));\n",
            ),
            (
                "\tif (dma_mapping_error(hcd->self.sysdev,\n"
                "\t\t\t      urb->transfer_dma)) {\n"
                "\t\tret = -EAGAIN;\n"
                "\t\tkfree(temp);\n"
                "\t} else {\n",
                "\tif (dma_mapping_error(hcd->self.sysdev,\n"
                "\t\t\t      urb->transfer_dma)) {\n"
                "\t\tret = -EAGAIN;\n"
                "\t\turb->transfer_buffer = NULL;\n"
                "\t\tkfree(temp);\n"
                "\t} else {\n",
            ),
            (
                "\tif (!(ep->ep_state & EP_STOP_CMD_PENDING)) {\n"
                "\t\tcommand = xhci_alloc_command(xhci, false, GFP_ATOMIC);\n"
                "\t\tif (!command) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t\tep->ep_state |= EP_STOP_CMD_PENDING;\n"
                "\t\tep->stop_cmd_timer.expires = jiffies +\n"
                "\t\t\tXHCI_STOP_EP_CMD_TIMEOUT * HZ;\n"
                "\t\tadd_timer(&ep->stop_cmd_timer);\n"
                "\t\txhci_queue_stop_endpoint(xhci, command, urb->dev->slot_id,\n"
                "\t\t\t\t\t ep_index, 0);\n"
                "\t\txhci_ring_cmd_db(xhci);\n"
                "\t}\n",
                "\tif (!(ep->ep_state & EP_STOP_CMD_PENDING)) {\n"
                "\t\tcommand = xhci_alloc_command(xhci, false, GFP_ATOMIC);\n"
                "\t\tif (!command) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t\tret = xhci_queue_stop_endpoint(xhci, command, urb->dev->slot_id,\n"
                "\t\t\t\t\t       ep_index, 0);\n"
                "\t\tif (ret) {\n"
                "\t\t\txhci_free_command(xhci, command);\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t\tep->ep_state |= EP_STOP_CMD_PENDING;\n"
                "\t\tep->stop_cmd_timer.expires = jiffies +\n"
                "\t\t\tXHCI_STOP_EP_CMD_TIMEOUT * HZ;\n"
                "\t\tadd_timer(&ep->stop_cmd_timer);\n"
                "\t\txhci_ring_cmd_db(xhci);\n"
                "\t}\n",
            ),
            (
                "\tif (udev->speed == USB_SPEED_SUPER) {\n"
                "\t\tif (xhci_is_sync_in_ep(ep_bw->type))\n",
                "\tif (udev->speed >= USB_SPEED_SUPER) {\n"
                "\t\tif (xhci_is_sync_in_ep(ep_bw->type))\n",
            ),
            (
                "{\n"
                "\tstruct xhci_dequeue_state deq_state;\n"
                "\n"
                "\txhci_dbg_trace(xhci, trace_xhci_dbg_reset_ep,\n",
                "{\n"
                "\tstruct xhci_dequeue_state deq_state;\n"
                "\n"
                "\tmemset(&deq_state, 0, sizeof(deq_state));\n"
                "\txhci_dbg_trace(xhci, trace_xhci_dbg_reset_ep,\n",
            ),
            (
                "\tif (!list_empty(&ep->ring->td_list)) {\n"
                "\t\tdev_err(&udev->dev, \"EP not empty, refuse reset\\n\");\n",
                "\tif (!ep->ring || !list_empty(&ep->ring->td_list)) {\n"
                "\t\tdev_err(&udev->dev, \"EP not empty, refuse reset\\n\");\n",
            ),
            (
                "\tep_index = xhci_get_endpoint_index(&eps[0]->desc);\n"
                "\tcommand = vdev->eps[ep_index].stream_info->free_streams_command;\n"
                "\tctrl_ctx = xhci_get_input_control_ctx(command->in_ctx);\n",
                "\tep_index = xhci_get_endpoint_index(&eps[0]->desc);\n"
                "\tif (!vdev->eps[ep_index].stream_info ||\n"
                "\t    !vdev->eps[ep_index].stream_info->free_streams_command) {\n"
                "\t\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tcommand = vdev->eps[ep_index].stream_info->free_streams_command;\n"
                "\tctrl_ctx = xhci_get_input_control_ctx(command->in_ctx);\n",
            ),
            (
                "\t/* Issue and wait for the configure endpoint command,\n"
                "\t * which must succeed.\n"
                "\t */\n"
                "\tret = xhci_configure_endpoint(xhci, udev, command,\n"
                "\t\t\tfalse, true);\n"
                "\n"
                "\t/* xHC rejected the configure endpoint command for some reason, so we\n"
                "\t * leave the streams rings intact.\n"
                "\t */\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n",
                "\t/* Issue and wait for the configure endpoint command,\n"
                "\t * which must succeed.\n"
                "\t */\n"
                "\tret = xhci_configure_endpoint(xhci, udev, command,\n"
                "\t\t\tfalse, true);\n"
                "\n"
                "\t/* xHC rejected the configure endpoint command for some reason, so we\n"
                "\t * leave the streams rings intact.\n"
                "\t */\n"
                "\tif (ret < 0) {\n"
                "\t\tspin_lock_irqsave(&xhci->lock, flags);\n"
                "\t\tfor (i = 0; i < num_eps; i++) {\n"
                "\t\t\tep_index = xhci_get_endpoint_index(&eps[i]->desc);\n"
                "\t\t\tvdev->eps[ep_index].ep_state &= ~EP_GETTING_NO_STREAMS;\n"
                "\t\t}\n"
                "\t\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\t\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\t\tkfree(command);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tret = xhci_queue_slot_control(xhci, command, TRB_DISABLE_SLOT,\n"
                "\t\t\t\tslot_id);\n"
                "\tif (ret) {\n"
                "\t\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\t\tkfree(command);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\t\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\t\txhci_free_command(xhci, command);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tret = xhci_queue_slot_control(xhci, command, TRB_DISABLE_SLOT,\n"
                "\t\t\t\tslot_id);\n"
                "\tif (ret) {\n"
                "\t\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\t\txhci_free_command(xhci, command);\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "disable_slot:\n"
                "\txhci_disable_and_free_slot(xhci, udev->slot_id);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "disable_slot:\n"
                "\txhci_disable_and_free_slot(xhci, slot_id);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "int xhci_find_raw_port_number(struct usb_hcd *hcd, int port1)\n"
                "{\n"
                "\tstruct xhci_hub *rhub;\n"
                "\n"
                "\trhub = xhci_get_rhub(hcd);\n"
                "\treturn rhub->ports[port1 - 1]->hw_portnum + 1;\n"
                "}\n",
                "int xhci_find_raw_port_number(struct usb_hcd *hcd, int port1)\n"
                "{\n"
                "\tstruct xhci_hub *rhub;\n"
                "\n"
                "\trhub = xhci_get_rhub(hcd);\n"
                "\tif (port1 < 1 || port1 > rhub->num_ports || !rhub->ports ||\n"
                "\t    !rhub->ports[port1 - 1])\n"
                "\t\treturn 0;\n"
                "\treturn rhub->ports[port1 - 1]->hw_portnum + 1;\n"
                "}\n",
            ),
            (
                "\tspin_lock_irqsave(&xhci->lock, flags);\n"
                "\tudev = (struct usb_device *)ep->hcpriv;\n"
                "\tslot_id = udev->slot_id;\n"
                "\tep_index = xhci_get_endpoint_index(&ep->desc);\n"
                "\n"
                "\txhci->devs[slot_id]->eps[ep_index].ep_state &= ~EP_CLEARING_TT;\n",
                "\tspin_lock_irqsave(&xhci->lock, flags);\n"
                "\tudev = (struct usb_device *)ep->hcpriv;\n"
                "\tif (!udev || !udev->slot_id || !xhci->devs[udev->slot_id]) {\n"
                "\t\tspin_unlock_irqrestore(&xhci->lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tslot_id = udev->slot_id;\n"
                "\tep_index = xhci_get_endpoint_index(&ep->desc);\n"
                "\n"
                "\txhci->devs[slot_id]->eps[ep_index].ep_state &= ~EP_CLEARING_TT;\n",
            ),
            (
                "\t\tdma_get_sgtable(dev, &sgt,\n"
                "\t\t\txhci->sec_event_ring[intr_num]->first_seg->trbs,\n"
                "\t\t\txhci->sec_event_ring[intr_num]->first_seg->dma,\n"
                "\t\t\tTRB_SEGMENT_SIZE);\n"
                "\n"
                "\t\t*dma = xhci->sec_event_ring[intr_num]->first_seg->dma;\n",
                "\t\tif (dma_get_sgtable(dev, &sgt,\n"
                "\t\t\txhci->sec_event_ring[intr_num]->first_seg->trbs,\n"
                "\t\t\txhci->sec_event_ring[intr_num]->first_seg->dma,\n"
                "\t\t\tTRB_SEGMENT_SIZE) < 0)\n"
                "\t\t\treturn 0;\n"
                "\n"
                "\t\tif (dma)\n"
                "\t\t\t*dma = xhci->sec_event_ring[intr_num]->first_seg->dma;\n",
            ),
            (
                "\t\tdma_get_sgtable(dev, &sgt,\n"
                "\t\t\tvirt_dev->eps[ep_index].ring->first_seg->trbs,\n"
                "\t\t\tvirt_dev->eps[ep_index].ring->first_seg->dma,\n"
                "\t\t\tTRB_SEGMENT_SIZE);\n"
                "\n"
                "\t\t*dma = virt_dev->eps[ep_index].ring->first_seg->dma;\n",
                "\t\tif (dma_get_sgtable(dev, &sgt,\n"
                "\t\t\tvirt_dev->eps[ep_index].ring->first_seg->trbs,\n"
                "\t\t\tvirt_dev->eps[ep_index].ring->first_seg->dma,\n"
                "\t\t\tTRB_SEGMENT_SIZE) < 0)\n"
                "\t\t\treturn 0;\n"
                "\n"
                "\t\tif (dma)\n"
                "\t\t\t*dma = virt_dev->eps[ep_index].ring->first_seg->dma;\n",
            ),
        ],
    )

    # =========================================================================
    # 31. drivers/usb/storage/sierra_ms.c — kzalloc swocInfo & remove leaked scsi_get_host_dev
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/storage/sierra_ms.c",
        "/* COS17_R5_SIERRA_MS_FIX */",
        "sierra_ms.c zero-init swocInfo and remove leaked unused scsi_get_host_dev call",
        [
            (
                "\t\tswocInfo = kmalloc(sizeof(struct swoc_info), GFP_KERNEL);\n"
                "\t\tif (!swocInfo) {\n",
                "\t\tswocInfo = kzalloc(sizeof(struct swoc_info), GFP_KERNEL); /* COS17_R5_SIERRA_MS_FIX */\n"
                "\t\tif (!swocInfo) {\n",
            ),
            (
                "\tstruct swoc_info *swocInfo;\n"
                "\tstruct usb_device *udev;\n"
                "\tstruct Scsi_Host *sh;\n"
                "\n"
                "\tretries = 3;\n"
                "\tresult = 0;\n"
                "\tudev = us->pusb_dev;\n"
                "\n"
                "\tsh = us_to_host(us);\n"
                "\tscsi_get_host_dev(sh);\n",
                "\tstruct swoc_info *swocInfo;\n"
                "\tstruct usb_device *udev;\n"
                "\n"
                "\tretries = 3;\n"
                "\tresult = 0;\n"
                "\tudev = us->pusb_dev;\n",
            ),
            (
                "\t\tswocInfo = kmalloc(sizeof(struct swoc_info),\n"
                "\t\t\t\tGFP_KERNEL);\n"
                "\t\tif (!swocInfo)\n",
                "\t\tswocInfo = kzalloc(sizeof(struct swoc_info),\n"
                "\t\t\t\tGFP_KERNEL);\n"
                "\t\tif (!swocInfo)\n",
            ),
        ],
    )

    # =========================================================================
    # 32. drivers/usb/storage/transport.c — zero *act_len on early abort return
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/storage/transport.c",
        "/* COS17_R5_USB_STOR_TRANSPORT_FIX */",
        "usb/storage/transport.c initialize *act_len before early abort return",
        [
            (
                "\tint result;\n"
                "\n"
                "\t/* don't submit s-g requests during abort processing */\n"
                "\tif (test_bit(US_FLIDX_ABORTING, &us->dflags))\n"
                "\t\treturn USB_STOR_XFER_ERROR;\n",
                "\tint result; /* COS17_R5_USB_STOR_TRANSPORT_FIX */\n"
                "\n"
                "\tif (act_len)\n"
                "\t\t*act_len = 0;\n"
                "\n"
                "\t/* don't submit s-g requests during abort processing */\n"
                "\tif (test_bit(US_FLIDX_ABORTING, &us->dflags))\n"
                "\t\treturn USB_STOR_XFER_ERROR;\n",
            ),
        ],
    )

    # =========================================================================
    # 33. drivers/usb/storage/uas.c — qdepth < 3 guard & propagate usb_register error
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/storage/uas.c",
        "/* COS17_R5_USB_UAS_FIX */",
        "uas.c require stream qdepth >= 3 and propagate usb_register error code",
        [
            (
                "\t\tdevinfo->qdepth = usb_alloc_streams(devinfo->intf, eps + 1,\n"
                "\t\t\t\t\t\t    3, MAX_CMNDS, GFP_NOIO);\n"
                "\t\tif (devinfo->qdepth < 0)\n"
                "\t\t\treturn devinfo->qdepth;\n"
                "\t\tdevinfo->use_streams = 1;\n",
                "\t\tdevinfo->qdepth = usb_alloc_streams(devinfo->intf, eps + 1,\n"
                "\t\t\t\t\t\t    3, MAX_CMNDS, GFP_NOIO);\n"
                "\t\tif (devinfo->qdepth < 0)\n"
                "\t\t\treturn devinfo->qdepth;\n"
                "\t\tif (devinfo->qdepth < 3) { /* COS17_R5_USB_UAS_FIX */\n"
                "\t\t\tif (devinfo->qdepth > 0)\n"
                "\t\t\t\tusb_free_streams(devinfo->intf, eps + 1, 3,\n"
                "\t\t\t\t\t\t GFP_NOIO);\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\t}\n"
                "\t\tdevinfo->use_streams = 1;\n",
            ),
            (
                "\trv = usb_register(&uas_driver);\n"
                "\tif (rv) {\n"
                "\t\tdestroy_workqueue(workqueue);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\trv = usb_register(&uas_driver);\n"
                "\tif (rv) {\n"
                "\t\tdestroy_workqueue(workqueue);\n"
                "\t\treturn rv;\n"
                "\t}\n",
            ),
        ],
    )
