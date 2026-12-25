"""Round 4 Wave 2A: Qualcomm DataIPA core, GSI, HAL, QMI, RMNet, and clients audit fixes."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 4 Wave 2A DataIPA (24 files) deep semantic audit fixes."""
    # =========================================================================
    # 1. GSI Driver (techpack/dataipa/drivers/platform/msm/gsi/gsi.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/gsi/gsi.c",
        "/* COS17_R4_GSI_FIX */",
        "gsi.c fix IRQ-before-init race, OOB chid/rp_idx/coal_info, jiffies double-conv, NULL/bounds & unwind",
        [
            (
                "\tWARN_ON(!ch_ctx->user_data[rp_idx].valid);\n"
                "\tnotify->xfer_user_data = ch_ctx->user_data[rp_idx].p;\n",
                "\tif (!ch_ctx->user_data || /* COS17_R4_GSI_FIX */\n"
                "\t    rp_idx >= (ch_ctx->ring.max_num_elem + 1 +\n"
                "\t\t(ch_ctx->props.prot == GSI_CHAN_PROT_GCI ? GSI_VEID_MAX : 0))) {\n"
                "\t\tGSIERR(\"bad user_data/rp_idx=%u ch=%u\\n\", rp_idx, ch_id);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tWARN_ON(!ch_ctx->user_data[rp_idx].valid);\n"
                "\tnotify->xfer_user_data = ch_ctx->user_data[rp_idx].p;\n",
            ),
            (
                "\tch_ctx = &gsi_ctx->chan[evt->chid];\n"
                "\tif (callback && ch_ctx->props.dir == GSI_CHAN_DIR_FROM_GSI)\n"
                "\t\treturn;\n",
                "\tif (evt->chid >= gsi_ctx->max_ch || evt->chid >= GSI_CHAN_MAX) {\n"
                "\t\tGSIERR(\"Unexpected evt chid %u\\n\", evt->chid);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tch_ctx = &gsi_ctx->chan[evt->chid];\n"
                "\tif (callback && ch_ctx->props.dir == GSI_CHAN_DIR_FROM_GSI)\n"
                "\t\treturn;\n",
            ),
            (
                "\t\t\t\tif (ctx->props.exclusive &&\n"
                "\t\t\t\t\tatomic_read(&ctx->chan->poll_mode)) {\n",
                "\t\t\t\tif (ctx->props.exclusive && ctx->chan &&\n"
                "\t\t\t\t\tatomic_read(&ctx->chan->poll_mode)) {\n",
            ),
            (
                "\tuint32_t val;\n"
                "\tstruct gsi_per_notify notify;\n"
                "\n"
                "\tval = gsi_readl(gsi_ctx->base +\n"
                "\t\t\tGSI_EE_n_CNTXT_GSI_IRQ_STTS_OFFS(ee));\n",
                "\tuint32_t val;\n"
                "\tstruct gsi_per_notify notify = { 0 };\n"
                "\n"
                "\tval = gsi_readl(gsi_ctx->base +\n"
                "\t\t\tGSI_EE_n_CNTXT_GSI_IRQ_STTS_OFFS(ee));\n",
            ),
            (
                "\tspin_lock_init(&gsi_ctx->slock);\n"
                "\tif (props->intr == GSI_INTR_IRQ) {\n"
                "\t\tif (!props->irq) {\n"
                "\t\t\tGSIERR(\"bad irq specified %u\\n\", props->irq);\n"
                "\t\t\treturn -GSI_STATUS_INVALID_PARAMS;\n"
                "\t\t}\n"
                "\t\t/*\n"
                "\t\t * On a real UE, there are two separate interrupt\n"
                "\t\t * vectors that get directed toward the GSI/IPA\n"
                "\t\t * drivers.  They are handled by gsi_isr() and\n"
                "\t\t * (ipa_isr() or ipa3_isr()) respectively.  In the\n"
                "\t\t * emulation environment, this is not the case;\n"
                "\t\t * instead, interrupt vectors are routed to the\n"
                "\t\t * emualation hardware's interrupt controller, which\n"
                "\t\t * in turn, forwards a single interrupt to the GSI/IPA\n"
                "\t\t * driver.  When the new interrupt vector is received,\n"
                "\t\t * the driver needs to probe the interrupt\n"
                "\t\t * controller's registers so see if one, the other, or\n"
                "\t\t * both interrupts have occurred.  Given the above, we\n"
                "\t\t * now need to handle both situations, namely: the\n"
                "\t\t * emulator's and the real UE.\n"
                "\t\t */\n"
                "\t\tif (running_emulation) {\n"
                "\t\t\t/*\n"
                "\t\t\t * New scheme involving the emulator's\n"
                "\t\t\t * interrupt controller.\n"
                "\t\t\t */\n"
                "\t\t\tres = devm_request_threaded_irq(\n"
                "\t\t\t\tgsi_ctx->dev,\n"
                "\t\t\t\tprops->irq,\n"
                "\t\t\t\t/* top half handler to follow */\n"
                "\t\t\t\temulator_hard_irq_isr,\n"
                "\t\t\t\t/* threaded bottom half handler to follow */\n"
                "\t\t\t\temulator_soft_irq_isr,\n"
                "\t\t\t\tIRQF_SHARED,\n"
                "\t\t\t\t\"emulator_intcntrlr\",\n"
                "\t\t\t\tgsi_ctx);\n"
                "\t\t} else {\n"
                "\t\t\t/*\n"
                "\t\t\t * Traditional scheme used on the real UE.\n"
                "\t\t\t */\n"
                "\t\t\tres = devm_request_irq(gsi_ctx->dev, props->irq,\n"
                "\t\t\t\tgsi_isr,\n"
                "\t\t\t\tprops->req_clk_cb ? IRQF_TRIGGER_RISING :\n"
                "\t\t\t\t\tIRQF_TRIGGER_HIGH,\n"
                "\t\t\t\t\"gsi\",\n"
                "\t\t\t\tgsi_ctx);\n"
                "\t\t}\n"
                "\t\tif (res) {\n"
                "\t\t\tGSIERR(\n"
                "\t\t\t \"failed to register isr for %u\\n\",\n"
                "\t\t\t props->irq);\n"
                "\t\t\treturn -GSI_STATUS_ERROR;\n"
                "\t\t}\n"
                "\t\tGSIDBG(\n"
                "\t\t\t\"succeeded to register isr for %u\\n\",\n"
                "\t\t\tprops->irq);\n"
                "\n"
                "\t\tres = enable_irq_wake(props->irq);\n"
                "\t\tif (res)\n"
                "\t\t\tGSIERR(\"failed to enable wake irq %u\\n\", props->irq);\n"
                "\t\telse\n"
                "\t\t\tGSIERR(\"GSI irq is wake enabled %u\\n\", props->irq);\n"
                "\n"
                "\t} else {\n"
                "\t\tGSIERR(\"do not support interrupt type %u\\n\", props->intr);\n"
                "\t\treturn -GSI_STATUS_UNSUPPORTED_OP;\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * If base not previously mapped via gsi_map_base(), map it\n"
                "\t * now...\n"
                "\t */\n"
                "\tif (!gsi_ctx->base) {\n"
                "\t\tres = gsi_map_base(props->phys_addr, props->size);\n"
                "\t\tif (res)\n"
                "\t\t\treturn res;\n"
                "\t}\n"
                "\n"
                "\tif (running_emulation) {\n"
                "\t\tGSIDBG(\"GSI SW ver register value 0x%x\\n\",\n"
                "\t\t       gsi_readl(gsi_ctx->base +\n"
                "\t\t       GSI_EE_n_GSI_SW_VERSION_OFFS(0)));\n"
                "\t\tgsi_ctx->intcntrlr_mem_size =\n"
                "\t\t    props->emulator_intcntrlr_size;\n"
                "\t\tgsi_ctx->intcntrlr_base =\n"
                "\t\t    devm_ioremap_nocache(\n"
                "\t\t\tgsi_ctx->dev,\n"
                "\t\t\tprops->emulator_intcntrlr_addr,\n"
                "\t\t\tprops->emulator_intcntrlr_size);\n"
                "\t\tif (!gsi_ctx->intcntrlr_base) {\n"
                "\t\t\tGSIERR(\n"
                "\t\t\t  \"failed to remap emulator's interrupt controller HW\\n\");\n"
                "\t\t\tgsi_unmap_base();\n"
                "\t\t\tdevm_free_irq(gsi_ctx->dev, props->irq, gsi_ctx);\n"
                "\t\t\treturn -GSI_STATUS_RES_ALLOC_FAILURE;\n"
                "\t\t}\n"
                "\n"
                "\t\tGSIDBG(\n"
                "\t\t    \"Emulator's interrupt controller base(%pa) mapped to (%pK) with len (0x%lx)\\n\",\n"
                "\t\t    &(props->emulator_intcntrlr_addr),\n"
                "\t\t    gsi_ctx->intcntrlr_base,\n"
                "\t\t    props->emulator_intcntrlr_size);\n"
                "\n"
                "\t\tgsi_ctx->intcntrlr_gsi_isr = gsi_isr;\n"
                "\t\tgsi_ctx->intcntrlr_client_isr =\n"
                "\t\t    props->emulator_intcntrlr_client_isr;\n"
                "\t}\n"
                "\n"
                "\tgsi_ctx->per = *props;\n"
                "\tgsi_ctx->per_registered = true;\n"
                "\tmutex_init(&gsi_ctx->mlock);\n"
                "\tatomic_set(&gsi_ctx->num_chan, 0);\n"
                "\tatomic_set(&gsi_ctx->num_evt_ring, 0);\n"
                "\tgsi_ctx->max_ch = gsi_get_max_channels(gsi_ctx->per.ver);\n"
                "\tif (gsi_ctx->max_ch == 0) {\n"
                "\t\tgsi_unmap_base();\n"
                "\t\tif (running_emulation)\n"
                "\t\t\tdevm_iounmap(gsi_ctx->dev, gsi_ctx->intcntrlr_base);\n"
                "\t\tgsi_ctx->base = gsi_ctx->intcntrlr_base = NULL;\n"
                "\t\tdevm_free_irq(gsi_ctx->dev, props->irq, gsi_ctx);\n"
                "\t\tGSIERR(\"failed to get max channels\\n\");\n"
                "\t\treturn -GSI_STATUS_ERROR;\n"
                "\t}\n"
                "\tgsi_ctx->max_ev = gsi_get_max_event_rings(gsi_ctx->per.ver);\n"
                "\tif (gsi_ctx->max_ev == 0) {\n"
                "\t\tgsi_unmap_base();\n"
                "\t\tif (running_emulation)\n"
                "\t\t\tdevm_iounmap(gsi_ctx->dev, gsi_ctx->intcntrlr_base);\n"
                "\t\tgsi_ctx->base = gsi_ctx->intcntrlr_base = NULL;\n"
                "\t\tdevm_free_irq(gsi_ctx->dev, props->irq, gsi_ctx);\n"
                "\t\tGSIERR(\"failed to get max event rings\\n\");\n"
                "\t\treturn -GSI_STATUS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tif (gsi_ctx->max_ev > GSI_EVT_RING_MAX) {\n"
                "\t\tGSIERR(\"max event rings are beyond absolute maximum\\n\");\n"
                "\t\treturn -GSI_STATUS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tif (props->mhi_er_id_limits_valid &&\n"
                "\t    props->mhi_er_id_limits[0] > (gsi_ctx->max_ev - 1)) {\n"
                "\t\tgsi_unmap_base();\n"
                "\t\tif (running_emulation)\n"
                "\t\t\tdevm_iounmap(gsi_ctx->dev, gsi_ctx->intcntrlr_base);\n"
                "\t\tgsi_ctx->base = gsi_ctx->intcntrlr_base = NULL;\n"
                "\t\tdevm_free_irq(gsi_ctx->dev, props->irq, gsi_ctx);\n"
                "\t\tGSIERR(\"MHI event ring start id %u is beyond max %u\\n\",\n"
                "\t\t\tprops->mhi_er_id_limits[0], gsi_ctx->max_ev);\n"
                "\t\treturn -GSI_STATUS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tgsi_ctx->evt_bmap = ~((1 << gsi_ctx->max_ev) - 1);\n"
                "\n"
                "\t/* exclude reserved mhi events */\n"
                "\tif (props->mhi_er_id_limits_valid)\n"
                "\t\tgsi_ctx->evt_bmap |=\n"
                "\t\t\t((1 << (props->mhi_er_id_limits[1] + 1)) - 1) ^\n"
                "\t\t\t((1 << (props->mhi_er_id_limits[0])) - 1);\n",
                "\tif (props->intr != GSI_INTR_IRQ) {\n"
                "\t\tGSIERR(\"do not support interrupt type %u\\n\", props->intr);\n"
                "\t\treturn -GSI_STATUS_UNSUPPORTED_OP;\n"
                "\t}\n"
                "\tif (!props->irq) {\n"
                "\t\tGSIERR(\"bad irq specified %u\\n\", props->irq);\n"
                "\t\treturn -GSI_STATUS_INVALID_PARAMS;\n"
                "\t}\n"
                "\n"
                "\tspin_lock_init(&gsi_ctx->slock);\n"
                "\tmutex_init(&gsi_ctx->mlock);\n"
                "\tatomic_set(&gsi_ctx->num_chan, 0);\n"
                "\tatomic_set(&gsi_ctx->num_evt_ring, 0);\n"
                "\tgsi_ctx->per = *props;\n"
                "\n"
                "\t/* Map base and validate limits before requesting IRQ */\n"
                "\tif (!gsi_ctx->base) {\n"
                "\t\tres = gsi_map_base(props->phys_addr, props->size);\n"
                "\t\tif (res)\n"
                "\t\t\treturn res;\n"
                "\t}\n"
                "\n"
                "\tif (running_emulation) {\n"
                "\t\tGSIDBG(\"GSI SW ver register value 0x%x\\n\",\n"
                "\t\t       gsi_readl(gsi_ctx->base +\n"
                "\t\t       GSI_EE_n_GSI_SW_VERSION_OFFS(0)));\n"
                "\t\tgsi_ctx->intcntrlr_mem_size =\n"
                "\t\t    props->emulator_intcntrlr_size;\n"
                "\t\tgsi_ctx->intcntrlr_base =\n"
                "\t\t    devm_ioremap_nocache(\n"
                "\t\t\tgsi_ctx->dev,\n"
                "\t\t\tprops->emulator_intcntrlr_addr,\n"
                "\t\t\tprops->emulator_intcntrlr_size);\n"
                "\t\tif (!gsi_ctx->intcntrlr_base) {\n"
                "\t\t\tGSIERR(\n"
                "\t\t\t  \"failed to remap emulator's interrupt controller HW\\n\");\n"
                "\t\t\tgsi_unmap_base();\n"
                "\t\t\treturn -GSI_STATUS_RES_ALLOC_FAILURE;\n"
                "\t\t}\n"
                "\n"
                "\t\tGSIDBG(\n"
                "\t\t    \"Emulator's interrupt controller base(%pa) mapped to (%pK) with len (0x%lx)\\n\",\n"
                "\t\t    &(props->emulator_intcntrlr_addr),\n"
                "\t\t    gsi_ctx->intcntrlr_base,\n"
                "\t\t    props->emulator_intcntrlr_size);\n"
                "\n"
                "\t\tgsi_ctx->intcntrlr_gsi_isr = gsi_isr;\n"
                "\t\tgsi_ctx->intcntrlr_client_isr =\n"
                "\t\t    props->emulator_intcntrlr_client_isr;\n"
                "\t}\n"
                "\n"
                "\tgsi_ctx->max_ch = gsi_get_max_channels(gsi_ctx->per.ver);\n"
                "\tif (gsi_ctx->max_ch == 0 || gsi_ctx->max_ch > GSI_CHAN_MAX) {\n"
                "\t\tgsi_unmap_base();\n"
                "\t\tif (running_emulation)\n"
                "\t\t\tdevm_iounmap(gsi_ctx->dev, gsi_ctx->intcntrlr_base);\n"
                "\t\tgsi_ctx->base = gsi_ctx->intcntrlr_base = NULL;\n"
                "\t\tGSIERR(\"invalid max channels %u\\n\", gsi_ctx->max_ch);\n"
                "\t\treturn -GSI_STATUS_ERROR;\n"
                "\t}\n"
                "\tgsi_ctx->max_ev = gsi_get_max_event_rings(gsi_ctx->per.ver);\n"
                "\tif (gsi_ctx->max_ev == 0 || gsi_ctx->max_ev > GSI_EVT_RING_MAX) {\n"
                "\t\tgsi_unmap_base();\n"
                "\t\tif (running_emulation)\n"
                "\t\t\tdevm_iounmap(gsi_ctx->dev, gsi_ctx->intcntrlr_base);\n"
                "\t\tgsi_ctx->base = gsi_ctx->intcntrlr_base = NULL;\n"
                "\t\tGSIERR(\"invalid max event rings %u\\n\", gsi_ctx->max_ev);\n"
                "\t\treturn -GSI_STATUS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tif (props->mhi_er_id_limits_valid &&\n"
                "\t    (props->mhi_er_id_limits[0] > (gsi_ctx->max_ev - 1) ||\n"
                "\t     props->mhi_er_id_limits[1] > (gsi_ctx->max_ev - 1) ||\n"
                "\t     props->mhi_er_id_limits[0] > props->mhi_er_id_limits[1])) {\n"
                "\t\tgsi_unmap_base();\n"
                "\t\tif (running_emulation)\n"
                "\t\t\tdevm_iounmap(gsi_ctx->dev, gsi_ctx->intcntrlr_base);\n"
                "\t\tgsi_ctx->base = gsi_ctx->intcntrlr_base = NULL;\n"
                "\t\tGSIERR(\"MHI event ring limits [%u,%u] invalid for max %u\\n\",\n"
                "\t\t\tprops->mhi_er_id_limits[0], props->mhi_er_id_limits[1],\n"
                "\t\t\tgsi_ctx->max_ev);\n"
                "\t\treturn -GSI_STATUS_ERROR;\n"
                "\t}\n"
                "\n"
                "\tgsi_ctx->evt_bmap = ~((1UL << gsi_ctx->max_ev) - 1);\n"
                "\n"
                "\t/* exclude reserved mhi events */\n"
                "\tif (props->mhi_er_id_limits_valid)\n"
                "\t\tgsi_ctx->evt_bmap |=\n"
                "\t\t\t((1UL << (props->mhi_er_id_limits[1] + 1)) - 1) ^\n"
                "\t\t\t((1UL << (props->mhi_er_id_limits[0])) - 1);\n"
                "\n"
                "\tgsi_ctx->per_registered = true;\n"
                "\tif (running_emulation) {\n"
                "\t\tres = devm_request_threaded_irq(\n"
                "\t\t\tgsi_ctx->dev,\n"
                "\t\t\tprops->irq,\n"
                "\t\t\temulator_hard_irq_isr,\n"
                "\t\t\temulator_soft_irq_isr,\n"
                "\t\t\tIRQF_SHARED,\n"
                "\t\t\t\"emulator_intcntrlr\",\n"
                "\t\t\tgsi_ctx);\n"
                "\t} else {\n"
                "\t\tres = devm_request_irq(gsi_ctx->dev, props->irq,\n"
                "\t\t\tgsi_isr,\n"
                "\t\t\tprops->req_clk_cb ? IRQF_TRIGGER_RISING :\n"
                "\t\t\t\tIRQF_TRIGGER_HIGH,\n"
                "\t\t\t\"gsi\",\n"
                "\t\t\tgsi_ctx);\n"
                "\t}\n"
                "\tif (res) {\n"
                "\t\tGSIERR(\"failed to register isr for %u\\n\", props->irq);\n"
                "\t\tgsi_ctx->per_registered = false;\n"
                "\t\tgsi_unmap_base();\n"
                "\t\tif (running_emulation)\n"
                "\t\t\tdevm_iounmap(gsi_ctx->dev, gsi_ctx->intcntrlr_base);\n"
                "\t\tgsi_ctx->base = gsi_ctx->intcntrlr_base = NULL;\n"
                "\t\treturn -GSI_STATUS_ERROR;\n"
                "\t}\n"
                "\tGSIDBG(\"succeeded to register isr for %u\\n\", props->irq);\n"
                "\n"
                "\tres = enable_irq_wake(props->irq);\n"
                "\tif (res)\n"
                "\t\tGSIERR(\"failed to enable wake irq %u\\n\", props->irq);\n"
                "\telse\n"
                "\t\tGSIERR(\"GSI irq is wake enabled %u\\n\", props->irq);\n",
            ),
            (
                "\tif (running_emulation) {\n"
                "\t\t/*\n"
                "\t\t * Set up the emulator's interrupt controller...\n"
                "\t\t */\n"
                "\t\tres = setup_emulator_cntrlr(\n"
                "\t\t    gsi_ctx->intcntrlr_base, gsi_ctx->intcntrlr_mem_size);\n"
                "\t\tif (res != 0) {\n"
                "\t\t\tgsi_unmap_base();\n"
                "\t\t\tdevm_iounmap(gsi_ctx->dev, gsi_ctx->intcntrlr_base);\n"
                "\t\t\tgsi_ctx->base = gsi_ctx->intcntrlr_base = NULL;\n"
                "\t\t\tdevm_free_irq(gsi_ctx->dev, props->irq, gsi_ctx);\n"
                "\t\t\tGSIERR(\"setup_emulator_cntrlr() failed\\n\");\n"
                "\t\t\treturn res;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (running_emulation) {\n"
                "\t\t/*\n"
                "\t\t * Set up the emulator's interrupt controller...\n"
                "\t\t */\n"
                "\t\tres = setup_emulator_cntrlr(\n"
                "\t\t    gsi_ctx->intcntrlr_base, gsi_ctx->intcntrlr_mem_size);\n"
                "\t\tif (res != 0) {\n"
                "\t\t\tdisable_irq_wake(props->irq);\n"
                "\t\t\tdevm_free_irq(gsi_ctx->dev, props->irq, gsi_ctx);\n"
                "\t\t\tgsi_ctx->per_registered = false;\n"
                "\t\t\tgsi_unmap_base();\n"
                "\t\t\tdevm_iounmap(gsi_ctx->dev, gsi_ctx->intcntrlr_base);\n"
                "\t\t\tgsi_ctx->base = gsi_ctx->intcntrlr_base = NULL;\n"
                "\t\t\tGSIERR(\"setup_emulator_cntrlr() failed\\n\");\n"
                "\t\t\treturn res;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (dev_hdl != (uintptr_t)gsi_ctx) {\n"
                "\t\tGSIERR(\"bad params dev_hdl=0x%lx gsi_ctx=0x%pK\\n\", dev_hdl,\n"
                "\t\t\t\tgsi_ctx);\n"
                "\t\treturn -GSI_STATUS_INVALID_PARAMS;\n"
                "\t}\n"
                "\n"
                "\tif (val->max_usb_pkt_size_valid &&\n",
                "\tif (!val || dev_hdl != (uintptr_t)gsi_ctx) {\n"
                "\t\tGSIERR(\"bad params dev_hdl=0x%lx gsi_ctx=0x%pK\\n\", dev_hdl,\n"
                "\t\t\t\tgsi_ctx);\n"
                "\t\treturn -GSI_STATUS_INVALID_PARAMS;\n"
                "\t}\n"
                "\n"
                "\tif (val->max_usb_pkt_size_valid &&\n",
            ),
            (
                "\tdevm_free_irq(gsi_ctx->dev, gsi_ctx->per.irq, gsi_ctx);\n"
                "\tgsi_ctx->per_registered = false;\n"
                "\treturn GSI_STATUS_SUCCESS;\n",
                "\tdisable_irq_wake(gsi_ctx->per.irq);\n"
                "\tdevm_free_irq(gsi_ctx->dev, gsi_ctx->per.irq, gsi_ctx);\n"
                "\tgsi_ctx->per_registered = false;\n"
                "\treturn GSI_STATUS_SUCCESS;\n",
            ),
            (
                "static int gsi_validate_evt_ring_props(struct gsi_evt_ring_props *props)\n"
                "{\n"
                "\tuint64_t ra;\n"
                "\n"
                "\tif ((props->re_size == GSI_EVT_RING_RE_SIZE_4B &&\n"
                "\t\t\t\tprops->ring_len % 4) ||\n"
                "\t\t\t(props->re_size == GSI_EVT_RING_RE_SIZE_8B &&\n"
                "\t\t\t\t props->ring_len % 8) ||\n"
                "\t\t\t(props->re_size == GSI_EVT_RING_RE_SIZE_16B &&\n"
                "\t\t\t\t props->ring_len % 16)) {\n",
                "static int gsi_validate_evt_ring_props(struct gsi_evt_ring_props *props)\n"
                "{\n"
                "\tuint64_t ra;\n"
                "\n"
                "\tif (props->ring_len == 0 ||\n"
                "\t    (props->re_size != GSI_EVT_RING_RE_SIZE_4B &&\n"
                "\t     props->re_size != GSI_EVT_RING_RE_SIZE_8B &&\n"
                "\t     props->re_size != GSI_EVT_RING_RE_SIZE_16B) ||\n"
                "\t    (props->ring_len % props->re_size)) {\n",
            ),
            (
                "\tif (props->intf == GSI_EVT_CHTYPE_MHI_EV &&\n"
                "\t\t\t(!props->evchid_valid ||\n"
                "\t\t\tprops->evchid > gsi_ctx->per.mhi_er_id_limits[1] ||\n"
                "\t\t\tprops->evchid < gsi_ctx->per.mhi_er_id_limits[0])) {\n",
                "\tif (props->intf == GSI_EVT_CHTYPE_MHI_EV &&\n"
                "\t\t\t(!props->evchid_valid ||\n"
                "\t\t\t!gsi_ctx->per.mhi_er_id_limits_valid ||\n"
                "\t\t\tprops->evchid >= gsi_ctx->max_ev ||\n"
                "\t\t\tprops->evchid > gsi_ctx->per.mhi_er_id_limits[1] ||\n"
                "\t\t\tprops->evchid < gsi_ctx->per.mhi_er_id_limits[0])) {\n",
            ),
            (
                "\tmutex_lock(&ctx->mlock);\n"
                "\tctx->props = *props;\n"
                "\tif (scr)\n"
                "\t\tctx->scratch = *scr;\n"
                "\tmutex_unlock(&ctx->mlock);\n",
                "\tmutex_lock(&ctx->mlock);\n"
                "\t{\n"
                "\t\tuint64_t (*saved_read_rp)(struct gsi_evt_ring_props *,\n"
                "\t\t\t\t\t  uint8_t, int) =\n"
                "\t\t\tctx->props.gsi_read_event_ring_rp;\n"
                "\t\tctx->props = *props;\n"
                "\t\tif (!ctx->props.gsi_read_event_ring_rp)\n"
                "\t\t\tctx->props.gsi_read_event_ring_rp = saved_read_rp;\n"
                "\t}\n"
                "\tif (scr)\n"
                "\t\tctx->scratch = *scr;\n"
                "\tmutex_unlock(&ctx->mlock);\n",
            ),
            (
                "\tif ((props->re_size == GSI_CHAN_RE_SIZE_4B &&\n"
                "\t\t\t\tprops->ring_len % 4) ||\n"
                "\t\t\t(props->re_size == GSI_CHAN_RE_SIZE_8B &&\n"
                "\t\t\t\t props->ring_len % 8) ||\n"
                "\t\t\t(props->re_size == GSI_CHAN_RE_SIZE_16B &&\n"
                "\t\t\t\t props->ring_len % 16) ||\n"
                "\t\t\t(props->re_size == GSI_CHAN_RE_SIZE_32B &&\n"
                "\t\t\t\t props->ring_len % 32)) {\n",
                "\tif (props->ring_len == 0 ||\n"
                "\t    (props->re_size != GSI_CHAN_RE_SIZE_4B &&\n"
                "\t     props->re_size != GSI_CHAN_RE_SIZE_8B &&\n"
                "\t     props->re_size != GSI_CHAN_RE_SIZE_16B &&\n"
                "\t     props->re_size != GSI_CHAN_RE_SIZE_32B) ||\n"
                "\t    (props->ring_len % props->re_size)) {\n",
            ),
            (
                "\t\tif (atomic_read(\n"
                "\t\t\t&gsi_ctx->evtr[props->evt_ring_hdl].chan_ref_cnt) &&\n"
                "\t\t\tgsi_ctx->evtr[props->evt_ring_hdl].props.exclusive &&\n"
                "\t\t\tgsi_ctx->evtr[props->evt_ring_hdl].chan->props.prot !=\n"
                "\t\t\tGSI_CHAN_PROT_GCI) {\n",
                "\t\tif (atomic_read(\n"
                "\t\t\t&gsi_ctx->evtr[props->evt_ring_hdl].chan_ref_cnt) &&\n"
                "\t\t\tgsi_ctx->evtr[props->evt_ring_hdl].props.exclusive &&\n"
                "\t\t\t(!gsi_ctx->evtr[props->evt_ring_hdl].chan ||\n"
                "\t\t\t gsi_ctx->evtr[props->evt_ring_hdl].chan->props.prot !=\n"
                "\t\t\t GSI_CHAN_PROT_GCI)) {\n",
            ),
            (
                "bool gsi_status_enabled(void)\n"
                "{\n"
                "\tuint32_t val;\n"
                "\tbool ret = false;\n"
                "\n"
                "\tif (!gsi_ctx->base)\n"
                "\t\treturn ret;\n",
                "bool gsi_status_enabled(void)\n"
                "{\n"
                "\tuint32_t val;\n"
                "\tbool ret = false;\n"
                "\n"
                "\tif (!gsi_ctx || !gsi_ctx->base)\n"
                "\t\treturn ret;\n",
            ),
            (
                "int gsi_read_channel_scratch(unsigned long chan_hdl,\n"
                "\t\tunion __packed gsi_channel_scratch *val)\n"
                "{\n"
                "\tstruct gsi_chan_ctx *ctx;\n"
                "\n"
                "\tif (!gsi_ctx) {\n"
                "\t\tpr_err(\"%s:%d gsi context not allocated\\n\", __func__, __LINE__);\n"
                "\t\treturn -GSI_STATUS_NODEV;\n"
                "\t}\n"
                "\n"
                "\tif (chan_hdl >= gsi_ctx->max_ch) {\n",
                "int gsi_read_channel_scratch(unsigned long chan_hdl,\n"
                "\t\tunion __packed gsi_channel_scratch *val)\n"
                "{\n"
                "\tstruct gsi_chan_ctx *ctx;\n"
                "\n"
                "\tif (!gsi_ctx) {\n"
                "\t\tpr_err(\"%s:%d gsi context not allocated\\n\", __func__, __LINE__);\n"
                "\t\treturn -GSI_STATUS_NODEV;\n"
                "\t}\n"
                "\n"
                "\tif (!val || chan_hdl >= gsi_ctx->max_ch) {\n",
            ),
            (
                "int gsi_read_wdi3_channel_scratch2_reg(unsigned long chan_hdl,\n"
                "\t\tunion __packed gsi_wdi3_channel_scratch2_reg * val)\n"
                "{\n"
                "\tstruct gsi_chan_ctx *ctx;\n"
                "\n"
                "\tif (!gsi_ctx) {\n"
                "\t\tpr_err(\"%s:%d gsi context not allocated\\n\", __func__, __LINE__);\n"
                "\t\treturn -GSI_STATUS_NODEV;\n"
                "\t}\n"
                "\n"
                "\tif (chan_hdl >= gsi_ctx->max_ch) {\n",
                "int gsi_read_wdi3_channel_scratch2_reg(unsigned long chan_hdl,\n"
                "\t\tunion __packed gsi_wdi3_channel_scratch2_reg * val)\n"
                "{\n"
                "\tstruct gsi_chan_ctx *ctx;\n"
                "\n"
                "\tif (!gsi_ctx) {\n"
                "\t\tpr_err(\"%s:%d gsi context not allocated\\n\", __func__, __LINE__);\n"
                "\t\treturn -GSI_STATUS_NODEV;\n"
                "\t}\n"
                "\n"
                "\tif (!val || chan_hdl >= gsi_ctx->max_ch) {\n",
            ),
            (
                "int gsi_pending_irq_type(void)\n"
                "{\n"
                "\tint ee;\n"
                "\n"
                "\tif (!gsi_ctx->per_registered) {\n",
                "int gsi_pending_irq_type(void)\n"
                "{\n"
                "\tint ee;\n"
                "\n"
                "\tif (!gsi_ctx || !gsi_ctx->per_registered || !gsi_ctx->base) {\n",
            ),
            (
                "\tdevm_kfree(gsi_ctx->dev, ctx->user_data);\n"
                "\tctx->allocated = false;\n"
                "\tif (ctx->evtr && (ctx->props.prot != GSI_CHAN_PROT_GCI))\n"
                "\t\tatomic_dec(&ctx->evtr->chan_ref_cnt);\n",
                "\tdevm_kfree(gsi_ctx->dev, ctx->user_data);\n"
                "\tctx->user_data = NULL;\n"
                "\tctx->allocated = false;\n"
                "\tif (ctx->evtr) {\n"
                "\t\tif (ctx->evtr->chan == ctx)\n"
                "\t\t\tctx->evtr->chan = NULL;\n"
                "\t\tif (ctx->props.prot != GSI_CHAN_PROT_GCI)\n"
                "\t\t\tatomic_dec(&ctx->evtr->chan_ref_cnt);\n"
                "\t}\n",
            ),
            (
                "\tif (i != num_xfers) {\n"
                "\t\t/* reject all the xfers */\n"
                "\t\tctx->ring.wp_local = wp_rollback;\n"
                "\t\tspin_unlock_irqrestore(slock, flags);\n"
                "\t\treturn -GSI_STATUS_INVALID_PARAMS;\n"
                "\t}\n",
                "\tif (i != num_xfers) {\n"
                "\t\t/* reject all the xfers and clear staged valid flags */\n"
                "\t\tif (ctx->user_data) {\n"
                "\t\t\tuint64_t rb = wp_rollback;\n"
                "\t\t\tuint16_t k;\n"
                "\t\t\tfor (k = 0; k < i; k++) {\n"
                "\t\t\t\tuint16_t idx = gsi_find_idx_from_addr(&ctx->ring, rb);\n"
                "\t\t\t\tctx->user_data[idx].valid = false;\n"
                "\t\t\t\trb += ctx->ring.elem_sz;\n"
                "\t\t\t\tif (rb == ctx->ring.end)\n"
                "\t\t\t\t\trb = ctx->ring.base;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tctx->ring.wp_local = wp_rollback;\n"
                "\t\tspin_unlock_irqrestore(slock, flags);\n"
                "\t\treturn -GSI_STATUS_INVALID_PARAMS;\n"
                "\t}\n",
            ),
            (
                "\t\t} else if (gsi_ctx->coal_info.evchid == ctx->evtr->id) {\n"
                "\t\t\tcoal_ctx = &gsi_ctx->chan[gsi_ctx->coal_info.ch_id];\n"
                "\t\t\tif (coal_ctx != NULL)\n"
                "\t\t\t\tatomic_set(&coal_ctx->poll_mode, mode);\n"
                "\t\t}\n"
                "\n"
                "\t\tGSIDBG(\"set gsi_ctx evtr_id %d to %d mode\\n\",\n",
                "\t\t} else if (gsi_ctx->coal_info.evchid == ctx->evtr->id &&\n"
                "\t\t\t   gsi_ctx->coal_info.ch_id < gsi_ctx->max_ch &&\n"
                "\t\t\t   gsi_ctx->coal_info.ch_id < GSI_CHAN_MAX) {\n"
                "\t\t\tcoal_ctx = &gsi_ctx->chan[gsi_ctx->coal_info.ch_id];\n"
                "\t\t\tatomic_set(&coal_ctx->poll_mode, mode);\n"
                "\t\t}\n"
                "\n"
                "\t\tGSIDBG(\"set gsi_ctx evtr_id %d to %d mode\\n\",\n",
            ),
            (
                "\t\t} else if (gsi_ctx->coal_info.evchid == ctx->evtr->id) {\n"
                "\t\t\tcoal_ctx = &gsi_ctx->chan[gsi_ctx->coal_info.ch_id];\n"
                "\t\t\tif (coal_ctx != NULL)\n"
                "\t\t\t\tatomic_set(&coal_ctx->poll_mode, mode);\n"
                "\t\t}\n"
                "\t\t__gsi_config_ieob_irq(gsi_ctx->per.ee, 1 << ctx->evtr->id, ~0);\n",
                "\t\t} else if (gsi_ctx->coal_info.evchid == ctx->evtr->id &&\n"
                "\t\t\t   gsi_ctx->coal_info.ch_id < gsi_ctx->max_ch &&\n"
                "\t\t\t   gsi_ctx->coal_info.ch_id < GSI_CHAN_MAX) {\n"
                "\t\t\tcoal_ctx = &gsi_ctx->chan[gsi_ctx->coal_info.ch_id];\n"
                "\t\t\tatomic_set(&coal_ctx->poll_mode, mode);\n"
                "\t\t}\n"
                "\t\t__gsi_config_ieob_irq(gsi_ctx->per.ee, 1 << ctx->evtr->id, ~0);\n",
            ),
            (
                "\tif (ctx->props.ch_id != props->ch_id ||\n"
                "\t\tctx->props.evt_ring_hdl != props->evt_ring_hdl) {\n"
                "\t\tGSIERR(\"changing immutable fields not supported\\n\");\n"
                "\t\treturn -GSI_STATUS_UNSUPPORTED_OP;\n"
                "\t}\n",
                "\tif (ctx->props.ch_id != props->ch_id ||\n"
                "\t\tctx->props.evt_ring_hdl != props->evt_ring_hdl ||\n"
                "\t\tctx->props.ring_len != props->ring_len ||\n"
                "\t\tctx->props.re_size != props->re_size ||\n"
                "\t\tctx->props.prot != props->prot) {\n"
                "\t\tGSIERR(\"changing immutable fields not supported\\n\");\n"
                "\t\treturn -GSI_STATUS_UNSUPPORTED_OP;\n"
                "\t}\n",
            ),
            (
                "int gsi_alloc_channel_ee(unsigned int chan_idx, unsigned int ee, int *code)\n"
                "{\n"
                "\tenum gsi_generic_ee_cmd_opcode op = GSI_GEN_EE_CMD_ALLOC_CHANNEL;\n"
                "\tstruct gsi_chan_ctx *ctx;\n"
                "\tuint32_t val;\n"
                "\tint res;\n"
                "\n"
                "\tif (chan_idx >= gsi_ctx->max_ch || !code) {\n",
                "int gsi_alloc_channel_ee(unsigned int chan_idx, unsigned int ee, int *code)\n"
                "{\n"
                "\tenum gsi_generic_ee_cmd_opcode op = GSI_GEN_EE_CMD_ALLOC_CHANNEL;\n"
                "\tstruct gsi_chan_ctx *ctx;\n"
                "\tuint32_t val;\n"
                "\tint res;\n"
                "\n"
                "\tif (!gsi_ctx || !gsi_ctx->base || chan_idx >= gsi_ctx->max_ch || !code) {\n",
            ),
            (
                "\tres = wait_for_completion_timeout(&gsi_ctx->gen_ee_cmd_compl,\n"
                "\t\tmsecs_to_jiffies(GSI_CMD_TIMEOUT));\n"
                "\tif (res == 0) {\n"
                "\t\tGSIERR(\"chan_idx=%u ee=%u timed out\\n\", chan_idx, ee);\n"
                "\t\tres = -GSI_STATUS_TIMED_OUT;\n"
                "\t\tgoto free_lock;\n"
                "\t}\n"
                "\n"
                "\tgsi_ctx->scratch.word0.val = gsi_readl(gsi_ctx->base +\n"
                "\t\tGSI_EE_n_CNTXT_SCRATCH_0_OFFS(gsi_ctx->per.ee));\n"
                "\tif (gsi_ctx->scratch.word0.s.generic_ee_cmd_return_code ==\n"
                "\t\tGSI_GEN_EE_CMD_RETURN_CODE_OUT_OF_RESOURCES) {\n",
                "\tres = wait_for_completion_timeout(&gsi_ctx->gen_ee_cmd_compl,\n"
                "\t\tGSI_CMD_TIMEOUT);\n"
                "\tif (res == 0) {\n"
                "\t\tGSIERR(\"chan_idx=%u ee=%u timed out\\n\", chan_idx, ee);\n"
                "\t\tres = -GSI_STATUS_TIMED_OUT;\n"
                "\t\tgoto free_lock;\n"
                "\t}\n"
                "\n"
                "\tgsi_ctx->scratch.word0.val = gsi_readl(gsi_ctx->base +\n"
                "\t\tGSI_EE_n_CNTXT_SCRATCH_0_OFFS(gsi_ctx->per.ee));\n"
                "\tif (gsi_ctx->scratch.word0.s.generic_ee_cmd_return_code ==\n"
                "\t\tGSI_GEN_EE_CMD_RETURN_CODE_OUT_OF_RESOURCES) {\n",
            ),
            (
                "\tres = wait_for_completion_timeout(&gsi_ctx->gen_ee_cmd_compl,\n"
                "\t\tmsecs_to_jiffies(GSI_CMD_TIMEOUT));\n"
                "\tif (res == 0) {\n"
                "\t\tGSIERR(\"chan_idx=%u ee=%u timed out\\n\", chan_idx, ee);\n"
                "\t\tres = -GSI_STATUS_TIMED_OUT;\n"
                "\t\tgoto free_lock;\n"
                "\t}\n"
                "\n"
                "\tgsi_ctx->scratch.word0.val = gsi_readl(gsi_ctx->base +\n"
                "\t\tGSI_EE_n_CNTXT_SCRATCH_0_OFFS(gsi_ctx->per.ee));\n"
                "\tif (gsi_ctx->scratch.word0.s.generic_ee_cmd_return_code ==\n"
                "\t\tGSI_GEN_EE_CMD_RETURN_CODE_CHANNEL_NOT_RUNNING) {\n",
                "\tres = wait_for_completion_timeout(&gsi_ctx->gen_ee_cmd_compl,\n"
                "\t\tGSI_CMD_TIMEOUT);\n"
                "\tif (res == 0) {\n"
                "\t\tGSIERR(\"chan_idx=%u ee=%u timed out\\n\", chan_idx, ee);\n"
                "\t\tres = -GSI_STATUS_TIMED_OUT;\n"
                "\t\tgoto free_lock;\n"
                "\t}\n"
                "\n"
                "\tgsi_ctx->scratch.word0.val = gsi_readl(gsi_ctx->base +\n"
                "\t\tGSI_EE_n_CNTXT_SCRATCH_0_OFFS(gsi_ctx->per.ee));\n"
                "\tif (gsi_ctx->scratch.word0.s.generic_ee_cmd_return_code ==\n"
                "\t\tGSI_GEN_EE_CMD_RETURN_CODE_CHANNEL_NOT_RUNNING) {\n",
            ),
            (
                "\tres = wait_for_completion_timeout(&gsi_ctx->gen_ee_cmd_compl,\n"
                "\t\tmsecs_to_jiffies(GSI_CMD_TIMEOUT));\n"
                "\tif (res == 0) {\n"
                "\t\tGSIERR(\"chan_idx=%u ee=%u timed out\\n\", chan_idx, ee);\n"
                "\t\tGSIERR(\"GSI_EE_n_CNTXT_GLOB_IRQ_EN_OFFS = 0x%x\\n\",\n",
                "\tres = wait_for_completion_timeout(&gsi_ctx->gen_ee_cmd_compl,\n"
                "\t\tGSI_CMD_TIMEOUT);\n"
                "\tif (res == 0) {\n"
                "\t\tGSIERR(\"chan_idx=%u ee=%u timed out\\n\", chan_idx, ee);\n"
                "\t\tGSIERR(\"GSI_EE_n_CNTXT_GLOB_IRQ_EN_OFFS = 0x%x\\n\",\n",
            ),
            (
                "\tres = wait_for_completion_timeout(&gsi_ctx->gen_ee_cmd_compl,\n"
                "\t\tmsecs_to_jiffies(GSI_CMD_TIMEOUT));\n"
                "\tif (res == 0) {\n"
                "\t\tGSIERR(\"chan_idx=%u ee=%u timed out\\n\", chan_idx, ee);\n"
                "\t\tres = -GSI_STATUS_TIMED_OUT;\n"
                "\t\tgoto free_lock;\n"
                "\t}\n"
                "\n"
                "\tgsi_ctx->scratch.word0.val = gsi_readl(gsi_ctx->base +\n"
                "\t\tGSI_EE_n_CNTXT_SCRATCH_0_OFFS(gsi_ctx->per.ee));\n"
                "\n"
                "\t*code = gsi_ctx->scratch.word0.s.generic_ee_cmd_return_val;\n",
                "\tres = wait_for_completion_timeout(&gsi_ctx->gen_ee_cmd_compl,\n"
                "\t\tGSI_CMD_TIMEOUT);\n"
                "\tif (res == 0) {\n"
                "\t\tGSIERR(\"chan_idx=%u ee=%u timed out\\n\", chan_idx, ee);\n"
                "\t\tres = -GSI_STATUS_TIMED_OUT;\n"
                "\t\tgoto free_lock;\n"
                "\t}\n"
                "\n"
                "\tgsi_ctx->scratch.word0.val = gsi_readl(gsi_ctx->base +\n"
                "\t\tGSI_EE_n_CNTXT_SCRATCH_0_OFFS(gsi_ctx->per.ee));\n"
                "\n"
                "\t*code = gsi_ctx->scratch.word0.s.generic_ee_cmd_return_val;\n",
            ),
            (
                "void gsi_wdi3_write_evt_ring_db(unsigned long evt_ring_hdl,\n"
                "\tuint32_t db_addr_low, uint32_t db_addr_high)\n"
                "{\n"
                "\tif (!gsi_ctx) {\n"
                "\t\tpr_err(\"%s:%d gsi context not allocated\\n\", __func__, __LINE__);\n"
                "\t\treturn;\n"
                "\t}\n",
                "void gsi_wdi3_write_evt_ring_db(unsigned long evt_ring_hdl,\n"
                "\tuint32_t db_addr_low, uint32_t db_addr_high)\n"
                "{\n"
                "\tif (!gsi_ctx || !gsi_ctx->base || evt_ring_hdl >= gsi_ctx->max_ev) {\n"
                "\t\tpr_err(\"%s:%d invalid gsi context or evt_ring_hdl %lu\\n\",\n"
                "\t\t       __func__, __LINE__, evt_ring_hdl);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "void gsi_wdi3_dump_register(unsigned long chan_hdl)\n"
                "{\n"
                "\tuint32_t val;\n"
                "\n"
                "\tif (!gsi_ctx) {\n"
                "\t\tpr_err(\"%s:%d gsi context not allocated\\n\", __func__, __LINE__);\n"
                "\t\treturn;\n"
                "\t}\n",
                "void gsi_wdi3_dump_register(unsigned long chan_hdl)\n"
                "{\n"
                "\tuint32_t val;\n"
                "\n"
                "\tif (!gsi_ctx || !gsi_ctx->base || chan_hdl >= gsi_ctx->max_ch) {\n"
                "\t\tpr_err(\"%s:%d invalid gsi context or chan_hdl %lu\\n\",\n"
                "\t\t       __func__, __LINE__, chan_hdl);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "int gsi_get_hw_profiling_stats(struct gsi_hw_profiling_data *stats)\n"
                "{\n"
                "\tif (stats == NULL) {\n"
                "\t\tGSIERR(\"bad parms NULL stats == NULL\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "int gsi_get_hw_profiling_stats(struct gsi_hw_profiling_data *stats)\n"
                "{\n"
                "\tif (!gsi_ctx || !gsi_ctx->base || stats == NULL) {\n"
                "\t\tGSIERR(\"bad parms NULL stats or gsi_ctx\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "int gsi_get_fw_version(struct gsi_fw_version *ver)\n"
                "{\n"
                "\tu32 raw = 0;\n"
                "\n"
                "\tif (ver == NULL) {\n"
                "\t\tGSIERR(\"bad parms: ver == NULL\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "int gsi_get_fw_version(struct gsi_fw_version *ver)\n"
                "{\n"
                "\tu32 raw = 0;\n"
                "\n"
                "\tif (!gsi_ctx || !gsi_ctx->base || ver == NULL) {\n"
                "\t\tGSIERR(\"bad parms: ver or gsi_ctx == NULL\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tgsi_ctx->dev = dev;\n"
                "\tinit_completion(&gsi_ctx->gen_ee_cmd_compl);\n"
                "\tgsi_debugfs_init();\n",
                "\tgsi_ctx->dev = dev;\n"
                "\tgsi_ctx->coal_info.ch_id = GSI_CHAN_MAX;\n"
                "\tgsi_ctx->coal_info.evchid = GSI_EVT_RING_MAX;\n"
                "\tinit_completion(&gsi_ctx->gen_ee_cmd_compl);\n"
                "\tgsi_debugfs_init();\n",
            ),
        ],
    )

    # =========================================================================
    # 2. IPA MHI Client (techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_mhi_client.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_mhi_client.c",
        "/* COS17_R4_IPA_MHI_CLIENT_FIX */",
        "ipa_mhi_client.c fix lock-before-NULL, mutex deadlock, static channel race, uninit funcs, NULL guards",
        [
            (
                "static void ipa_mhi_gsi_ev_err_cb(struct gsi_evt_err_notify *notify)\n"
                "{\n"
                "\tstruct ipa_mhi_channel_ctx *channel = notify->user_data;\n",
                "static void ipa_mhi_gsi_ev_err_cb(struct gsi_evt_err_notify *notify)\n"
                "{\n"
                "\tstruct ipa_mhi_channel_ctx *channel;\n"
                "\n"
                "\tif (!notify || !notify->user_data) /* COS17_R4_IPA_MHI_CLIENT_FIX */\n"
                "\t\treturn;\n"
                "\tchannel = notify->user_data;\n",
            ),
            (
                "static void ipa_mhi_gsi_ch_err_cb(struct gsi_chan_err_notify *notify)\n"
                "{\n"
                "\tstruct ipa_mhi_channel_ctx *channel = notify->chan_user_data;\n",
                "static void ipa_mhi_gsi_ch_err_cb(struct gsi_chan_err_notify *notify)\n"
                "{\n"
                "\tstruct ipa_mhi_channel_ctx *channel;\n"
                "\n"
                "\tif (!notify || !notify->chan_user_data)\n"
                "\t\treturn;\n"
                "\tchannel = notify->chan_user_data;\n",
            ),
            (
                "\tspin_lock_irqsave(&ipa_mhi_client_ctx->state_lock, flags);\n"
                "\tif (!ipa_mhi_client_ctx ||\n"
                "\t\t\tipa_mhi_client_ctx->state != IPA_MHI_STATE_STARTED) {\n"
                "\t\tIPA_MHI_ERR(\"IPA MHI was not started\\n\");\n"
                "\t\tspin_unlock_irqrestore(&ipa_mhi_client_ctx->state_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&ipa_mhi_client_ctx->state_lock, flags);\n",
                "\tif (!ipa_mhi_client_ctx) {\n"
                "\t\tIPA_MHI_ERR(\"IPA MHI was not initialized\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tspin_lock_irqsave(&ipa_mhi_client_ctx->state_lock, flags);\n"
                "\tif (ipa_mhi_client_ctx->state != IPA_MHI_STATE_STARTED) {\n"
                "\t\tIPA_MHI_ERR(\"IPA MHI was not started\\n\");\n"
                "\t\tspin_unlock_irqrestore(&ipa_mhi_client_ctx->state_lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&ipa_mhi_client_ctx->state_lock, flags);\n",
            ),
            (
                "\tres = ipa_mhi_read_ch_ctx(channel);\n"
                "\tif (res) {\n"
                "\t\tIPA_MHI_ERR(\"ipa_mhi_read_ch_ctx failed %d\\n\", res);\n"
                "\t\tgoto fail_start_channel;\n"
                "\t}\n",
                "\tres = ipa_mhi_read_ch_ctx(channel);\n"
                "\tif (res) {\n"
                "\t\tIPA_MHI_ERR(\"ipa_mhi_read_ch_ctx failed %d\\n\", res);\n"
                "\t\tmutex_unlock(&mhi_client_general_mutex);\n"
                "\t\tgoto fail_start_channel;\n"
                "\t}\n",
            ),
            (
                "\tres = ipa_mhi_read_write_host(IPA_MHI_DMA_TO_HOST,\n"
                "\t\t&channel->state, channel->channel_context_addr +\n"
                "\t\t\toffsetof(struct ipa_mhi_ch_ctx, chstate),\n"
                "\t\t\tsizeof(((struct ipa_mhi_ch_ctx *)0)->chstate));\n"
                "\tif (res) {\n"
                "\t\tIPA_MHI_ERR(\"ipa_mhi_read_write_host failed\\n\");\n"
                "\t\tmutex_unlock(&mhi_client_general_mutex);\n"
                "\t\tIPA_ACTIVE_CLIENTS_DEC_EP(in->sys.client);\n"
                "\t\treturn res;\n"
                "\n"
                "\t}\n",
                "\tres = ipa_mhi_read_write_host(IPA_MHI_DMA_TO_HOST,\n"
                "\t\t&channel->state, channel->channel_context_addr +\n"
                "\t\t\toffsetof(struct ipa_mhi_ch_ctx, chstate),\n"
                "\t\t\tsizeof(((struct ipa_mhi_ch_ctx *)0)->chstate));\n"
                "\tif (res) {\n"
                "\t\tIPA_MHI_ERR(\"ipa_mhi_read_write_host failed\\n\");\n"
                "\t\tipa3_disconnect_mhi_pipe(*clnt_hdl);\n"
                "\t\tchannel->state = IPA_HW_MHI_CHANNEL_STATE_DISABLE;\n"
                "\t\tmutex_unlock(&mhi_client_general_mutex);\n"
                "\t\tIPA_ACTIVE_CLIENTS_DEC_EP(in->sys.client);\n"
                "\t\treturn res;\n"
                "\t}\n",
            ),
            (
                "static int ipa_mhi_disconnect_pipe_internal(u32 clnt_hdl)\n"
                "{\n"
                "\tint res;\n"
                "\tenum ipa_client_type client;\n"
                "\tstatic struct ipa_mhi_channel_ctx *channel;\n",
                "static int ipa_mhi_disconnect_pipe_internal(u32 clnt_hdl)\n"
                "{\n"
                "\tint res;\n"
                "\tenum ipa_client_type client;\n"
                "\tstruct ipa_mhi_channel_ctx *channel;\n",
            ),
            (
                "\t\t\treturn res;\n"
                "\t\t}\n"
                "\t\tIPA_MHI_DBG(\"force clear datapath disabled\\n\");\n"
                "\t\tipa_mhi_client_ctx->qmi_req_id++;\n"
                "\t}\n",
                "\t\t\treturn res;\n"
                "\t\t}\n"
                "\t\tIPA_MHI_DBG(\"force clear datapath disabled\\n\");\n"
                "\t\tipa_mhi_client_ctx->qmi_req_id++;\n"
                "\t\t*force_clear = false;\n"
                "\t}\n",
            ),
            (
                "\tif (!ipa_mhi_client_ctx) {\n"
                "\t\tIPA_MHI_ERR(\"not initialized\\n\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\t*flag = ipa_mhi_client_ctx->use_ipadma ? true : false;\n",
                "\tif (!ipa_mhi_client_ctx || !flag) {\n"
                "\t\tIPA_MHI_ERR(\"not initialized or invalid flag\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t*flag = ipa_mhi_client_ctx->use_ipadma ? true : false;\n",
            ),
            (
                "void ipa_mhi_register(void)\n"
                "{\n"
                "\tstruct ipa_mhi_data funcs;\n",
                "void ipa_mhi_register(void)\n"
                "{\n"
                "\tstruct ipa_mhi_data funcs = { 0 };\n",
            ),
        ],
    )

    # =========================================================================
    # 3. IPA uC Offload (techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_uc_offload.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_uc_offload.c",
        "/* COS17_R4_IPA_UC_OFFLOAD_FIX */",
        "ipa_uc_offload.c fix hdr_len OOB, NUL-term, PM deregister-after-memset, conn_pipes unwind, NULL profile",
        [
            (
                "\tfor (i = IPA_IP_v4; i < IPA_IP_MAX; i++) {\n"
                "\t\thdr->hdr[i].hdr_len = hdr_info[i].hdr_len;\n"
                "\t\tmemcpy(hdr->hdr[i].hdr, hdr_info[i].hdr, hdr->hdr[i].hdr_len);\n",
                "\tfor (i = IPA_IP_v4; i < IPA_IP_MAX; i++) { /* COS17_R4_IPA_UC_OFFLOAD_FIX */\n"
                "\t\tif (!hdr_info[i].hdr || hdr_info[i].hdr_len > IPA_HDR_MAX_SIZE) {\n"
                "\t\t\tIPA_UC_OFFLOAD_ERR(\"invalid hdr[%d] len=%u\\n\",\n"
                "\t\t\t\t\t   i, hdr_info[i].hdr_len);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\thdr->hdr[i].hdr_len = hdr_info[i].hdr_len;\n"
                "\t\tmemcpy(hdr->hdr[i].hdr, hdr_info[i].hdr, hdr->hdr[i].hdr_len);\n",
            ),
            (
                "\tmemcpy(ntn_ctx->netdev_name, inp->netdev_name, IPA_RESOURCE_NAME_MAX);\n",
                "\tstrlcpy(ntn_ctx->netdev_name, inp->netdev_name, IPA_RESOURCE_NAME_MAX);\n",
            ),
            (
                "\tif (ipa3_register_intf(inp->netdev_name, &tx, &rx)) {\n"
                "\t\tIPA_UC_OFFLOAD_ERR(\"fail to add interface prop\\n\");\n"
                "\t\tmemset(ntn_ctx, 0, sizeof(*ntn_ctx));\n"
                "\t\tret = -EFAULT;\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\tif (ipa3_register_intf(inp->netdev_name, &tx, &rx)) {\n"
                "\t\tstruct ipa_ioc_del_hdr *del_hdr;\n"
                "\n"
                "\t\tIPA_UC_OFFLOAD_ERR(\"fail to add interface prop\\n\");\n"
                "\t\tdel_hdr = kzalloc(sizeof(*del_hdr) +\n"
                "\t\t\t\t  2 * sizeof(struct ipa_hdr_del), GFP_KERNEL);\n"
                "\t\tif (del_hdr) {\n"
                "\t\t\tdel_hdr->commit = 1;\n"
                "\t\t\tdel_hdr->num_hdls = 2;\n"
                "\t\t\tdel_hdr->hdl[0].hdl = hdr->hdr[IPA_IP_v4].hdr_hdl;\n"
                "\t\t\tdel_hdr->hdl[1].hdl = hdr->hdr[IPA_IP_v6].hdr_hdl;\n"
                "\t\t\tipa3_del_hdr(del_hdr);\n"
                "\t\t\tkfree(del_hdr);\n"
                "\t\t}\n"
                "\t\tipa_uc_offload_ntn_deregister_pm_client(ntn_ctx);\n"
                "\t\tmemset(ntn_ctx, 0, sizeof(*ntn_ctx));\n"
                "\t\tkfree(hdr);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\tresult = ipa3_setup_uc_ntn_pipes(inp, ntn_ctx->notify,\n"
                "\t\tntn_ctx->priv, ntn_ctx->hdr_len, outp);\n"
                "\tif (result) {\n"
                "\t\tIPA_UC_OFFLOAD_ERR(\"fail to setup uc offload pipes: %d\\n\",\n"
                "\t\t\t\tresult);\n"
                "\t\tntn_ctx->state = prev_state;\n"
                "\t\tresult = -EFAULT;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\tif (ntn_ctx->conn.dl.smmu_enabled) {\n"
                "\t\tresult = ipa_uc_ntn_alloc_conn_smmu_info(&ntn_ctx->conn.dl,\n"
                "\t\t\t&inp->dl);\n"
                "\t\tif (result) {\n"
                "\t\t\tIPA_UC_OFFLOAD_ERR(\"alloc failure on TX\\n\");\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t\tresult = ipa_uc_ntn_alloc_conn_smmu_info(&ntn_ctx->conn.ul,\n"
                "\t\t\t&inp->ul);\n"
                "\t\tif (result) {\n"
                "\t\t\tipa_uc_ntn_free_conn_smmu_info(&ntn_ctx->conn.dl);\n"
                "\t\t\tIPA_UC_OFFLOAD_ERR(\"alloc failure on RX\\n\");\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "fail:\n"
                "\treturn result;\n",
                "\tresult = ipa3_setup_uc_ntn_pipes(inp, ntn_ctx->notify,\n"
                "\t\tntn_ctx->priv, ntn_ctx->hdr_len, outp);\n"
                "\tif (result) {\n"
                "\t\tIPA_UC_OFFLOAD_ERR(\"fail to setup uc offload pipes: %d\\n\",\n"
                "\t\t\t\tresult);\n"
                "\t\tresult = -EFAULT;\n"
                "\t\tgoto fail_pm;\n"
                "\t}\n"
                "\n"
                "\tif (ntn_ctx->conn.dl.smmu_enabled) {\n"
                "\t\tresult = ipa_uc_ntn_alloc_conn_smmu_info(&ntn_ctx->conn.dl,\n"
                "\t\t\t&inp->dl);\n"
                "\t\tif (result) {\n"
                "\t\t\tIPA_UC_OFFLOAD_ERR(\"alloc failure on TX\\n\");\n"
                "\t\t\tgoto fail_pipes;\n"
                "\t\t}\n"
                "\t\tresult = ipa_uc_ntn_alloc_conn_smmu_info(&ntn_ctx->conn.ul,\n"
                "\t\t\t&inp->ul);\n"
                "\t\tif (result) {\n"
                "\t\t\tipa_uc_ntn_free_conn_smmu_info(&ntn_ctx->conn.dl);\n"
                "\t\t\tIPA_UC_OFFLOAD_ERR(\"alloc failure on RX\\n\");\n"
                "\t\t\tgoto fail_pipes;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "fail_pipes:\n"
                "\tipa3_tear_down_uc_offload_pipes(ipa_get_ep_mapping(inp->ul.client),\n"
                "\t\tipa_get_ep_mapping(inp->dl.client), inp);\n"
                "fail_pm:\n"
                "\tntn_ctx->state = prev_state;\n"
                "\tipa_pm_deactivate_sync(ntn_ctx->pm_hdl);\n"
                "\treturn result;\n",
            ),
            (
                "\tif (profile->client != IPA_CLIENT_ETHERNET_PROD &&\n"
                "\t\tprofile->client != IPA_CLIENT_ETHERNET_CONS) {\n"
                "\t\tIPA_UC_OFFLOAD_ERR(\"not supported\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tIPA_UC_OFFLOAD_DBG(\"setting throughput to %d\\n\",\n"
                "\t\tprofile->max_supported_bw_mbps);\n"
                "\n"
                "\treturn ipa_pm_set_throughput(\n"
                "\t\tipa_uc_offload_ctx[IPA_UC_NTN]->pm_hdl,\n"
                "\t\tprofile->max_supported_bw_mbps);\n",
                "\tif (!profile || !ipa_uc_offload_ctx[IPA_UC_NTN]) {\n"
                "\t\tIPA_UC_OFFLOAD_ERR(\"invalid profile or ntn ctx\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (profile->client != IPA_CLIENT_ETHERNET_PROD &&\n"
                "\t\tprofile->client != IPA_CLIENT_ETHERNET_CONS) {\n"
                "\t\tIPA_UC_OFFLOAD_ERR(\"not supported\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tIPA_UC_OFFLOAD_DBG(\"setting throughput to %d\\n\",\n"
                "\t\tprofile->max_supported_bw_mbps);\n"
                "\n"
                "\treturn ipa_pm_set_throughput(\n"
                "\t\tipa_uc_offload_ctx[IPA_UC_NTN]->pm_hdl,\n"
                "\t\tprofile->max_supported_bw_mbps);\n",
            ),
            (
                "void ipa_uc_offload_register(void)\n"
                "{\n"
                "\tstruct ipa_uc_offload_data funcs;\n",
                "void ipa_uc_offload_register(void)\n"
                "{\n"
                "\tstruct ipa_uc_offload_data funcs = { 0 };\n",
            ),
        ],
    )

    # =========================================================================
    # 4. IPA USB (techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_usb.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_usb.c",
        "/* COS17_R4_IPA_USB_FIX */",
        "ipa_usb.c fix 7x lock-before-NULL, PM/SMMU unwinds, underflow, connect/resume rc, exit leaks",
        [
            (
                "static int ipa_usb_set_lock_unlock(bool is_lock)\n"
                "{\n"
                "\tIPA_USB_DBG(\"entry\\n\");\n"
                "\tif (is_lock)\n"
                "\t\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n"
                "\telse\n"
                "\t\tmutex_unlock(&ipa3_usb_ctx->general_mutex);\n",
                "static int ipa_usb_set_lock_unlock(bool is_lock)\n"
                "{\n"
                "\tIPA_USB_DBG(\"entry\\n\");\n"
                "\tif (!ipa3_usb_ctx) /* COS17_R4_IPA_USB_FIX */\n"
                "\t\treturn -ENODEV;\n"
                "\tif (is_lock)\n"
                "\t\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n"
                "\telse\n"
                "\t\tmutex_unlock(&ipa3_usb_ctx->general_mutex);\n",
            ),
            (
                "\tstruct ipa3_usb_teth_prot_context *teth_prot_ptr;\n"
                "\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n"
                "\tIPA_USB_DBG_LOW(\"entry\\n\");\n"
                "\tif (teth_prot < 0 || teth_prot >= IPA_USB_MAX_TETH_PROT_SIZE ||\n"
                "\t\t((teth_prot == IPA_USB_RNDIS || teth_prot == IPA_USB_ECM) &&\n",
                "\tstruct ipa3_usb_teth_prot_context *teth_prot_ptr;\n"
                "\n"
                "\tif (!ipa3_usb_ctx)\n"
                "\t\treturn -ENODEV;\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n"
                "\tIPA_USB_DBG_LOW(\"entry\\n\");\n"
                "\tif ((unsigned int)teth_prot >= IPA_USB_MAX_TETH_PROT_SIZE ||\n"
                "\t\t((teth_prot == IPA_USB_RNDIS || teth_prot == IPA_USB_ECM) &&\n",
            ),
            (
                "\t} else if (!IPA3_USB_IS_TTYPE_DPL(ttype)) {\n"
                "\t\tif (ipa3_usb_ctx->ttype_ctx[ttype].ipa_usb_notify_cb !=\n"
                "\t\t\tipa_usb_notify_cb) {\n"
                "\t\t\tIPA_USB_ERR(\"Got different notify_cb\\n\");\n"
                "\t\t\tresult = -EINVAL;\n"
                "\t\t\tgoto bad_params;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tIPA_USB_ERR(\"Already has dpl_notify_cb\\n\");\n"
                "\t\tresult = -EINVAL;\n"
                "\t\tgoto bad_params;\n"
                "\t}\n",
                "\t} else if (!IPA3_USB_IS_TTYPE_DPL(ttype)) {\n"
                "\t\tif (ipa3_usb_ctx->ttype_ctx[ttype].ipa_usb_notify_cb !=\n"
                "\t\t\tipa_usb_notify_cb) {\n"
                "\t\t\tIPA_USB_ERR(\"Got different notify_cb\\n\");\n"
                "\t\t\tresult = -EINVAL;\n"
                "\t\t\tgoto teth_prot_init_fail;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tIPA_USB_ERR(\"Already has dpl_notify_cb\\n\");\n"
                "\t\tresult = -EINVAL;\n"
                "\t\tgoto teth_prot_init_fail;\n"
                "\t}\n",
            ),
            (
                "\t\tif (ipa3_usb_ctx->teth_prot_ctx[teth_prot].state !=\n"
                "\t\t\tIPA_USB_TETH_PROT_INVALID) {\n"
                "\t\t\tIPA_USB_DBG(\"%s already initialized\\n\",\n"
                "\t\t\t\tipa3_usb_teth_prot_to_string(teth_prot));\n"
                "\t\t\tresult = -EPERM;\n"
                "\t\t\tgoto bad_params;\n"
                "\t\t}\n"
                "\t\tipa3_usb_ctx->teth_prot_ctx[teth_prot].user_data = user_data;\n"
                "\t\tif (teth_prot == IPA_USB_RNDIS) {\n",
                "\t\tif (ipa3_usb_ctx->teth_prot_ctx[teth_prot].state !=\n"
                "\t\t\tIPA_USB_TETH_PROT_INVALID) {\n"
                "\t\t\tIPA_USB_DBG(\"%s already initialized\\n\",\n"
                "\t\t\t\tipa3_usb_teth_prot_to_string(teth_prot));\n"
                "\t\t\tresult = -EPERM;\n"
                "\t\t\tgoto teth_prot_init_fail;\n"
                "\t\t}\n"
                "\t\tipa3_usb_ctx->teth_prot_ctx[teth_prot].user_data = user_data;\n"
                "\t\tif (teth_prot == IPA_USB_RNDIS) {\n",
            ),
            (
                "\t\tif (ipa3_usb_ctx->teth_prot_ctx[teth_prot].state !=\n"
                "\t\t\tIPA_USB_TETH_PROT_INVALID) {\n"
                "\t\t\tIPA_USB_DBG(\"%s already initialized\\n\",\n"
                "\t\t\t\tipa3_usb_teth_prot_to_string(teth_prot));\n"
                "\t\t\tresult = -EPERM;\n"
                "\t\t\tgoto bad_params;\n"
                "\t\t}\n"
                "\t\tipa3_usb_ctx->teth_prot_ctx[teth_prot].user_data = user_data;\n"
                "\t\tresult = ipa3_usb_init_teth_bridge();\n",
                "\t\tif (ipa3_usb_ctx->teth_prot_ctx[teth_prot].state !=\n"
                "\t\t\tIPA_USB_TETH_PROT_INVALID) {\n"
                "\t\t\tIPA_USB_DBG(\"%s already initialized\\n\",\n"
                "\t\t\t\tipa3_usb_teth_prot_to_string(teth_prot));\n"
                "\t\t\tresult = -EPERM;\n"
                "\t\t\tgoto teth_prot_init_fail;\n"
                "\t\t}\n"
                "\t\tipa3_usb_ctx->teth_prot_ctx[teth_prot].user_data = user_data;\n"
                "\t\tresult = ipa3_usb_init_teth_bridge();\n",
            ),
            (
                "\t\tif (ipa3_usb_ctx->teth_prot_ctx[teth_prot].state !=\n"
                "\t\t\tIPA_USB_TETH_PROT_INVALID) {\n"
                "\t\t\tIPA_USB_DBG(\"DPL already initialized\\n\");\n"
                "\t\t\tresult = -EPERM;\n"
                "\t\t\tgoto bad_params;\n"
                "\t\t}\n",
                "\t\tif (ipa3_usb_ctx->teth_prot_ctx[teth_prot].state !=\n"
                "\t\t\tIPA_USB_TETH_PROT_INVALID) {\n"
                "\t\t\tIPA_USB_DBG(\"DPL already initialized\\n\");\n"
                "\t\t\tresult = -EPERM;\n"
                "\t\t\tgoto teth_prot_init_fail;\n"
                "\t\t}\n",
            ),
            (
                "\t\tIPA_USB_DBG(\"initialized DPL\\n\");\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tIPA_USB_ERR(\"unexpected tethering protocol\\n\");\n"
                "\t\tresult = -EINVAL;\n"
                "\t\tgoto bad_params;\n",
                "\t\tIPA_USB_DBG(\"initialized DPL\\n\");\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tIPA_USB_ERR(\"unexpected tethering protocol\\n\");\n"
                "\t\tresult = -EINVAL;\n"
                "\t\tgoto teth_prot_init_fail;\n",
            ),
            (
                "\tresult = ipa3_smmu_map_peer_buff(params->xfer_ring_base_addr_iova,\n"
                "\t\tparams->xfer_ring_len, map, params->sgt_xfer_rings,\n"
                "\t\tIPA_SMMU_CB_AP);\n"
                "\tif (result) {\n"
                "\t\tIPA_USB_ERR(\"failed to map Xfer ring %d\\n\", result);\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\tresult = ipa3_smmu_map_peer_buff(params->data_buff_base_addr_iova,\n"
                "\t\tparams->data_buff_base_len, map, params->sgt_data_buff,\n"
                "\t\tIPA_SMMU_CB_AP);\n"
                "\tif (result) {\n"
                "\t\tIPA_USB_ERR(\"failed to map TRBs buff %d\\n\", result);\n"
                "\t\treturn result;\n"
                "\t}\n",
                "\tresult = ipa3_smmu_map_peer_buff(params->xfer_ring_base_addr_iova,\n"
                "\t\tparams->xfer_ring_len, map, params->sgt_xfer_rings,\n"
                "\t\tIPA_SMMU_CB_AP);\n"
                "\tif (result) {\n"
                "\t\tIPA_USB_ERR(\"failed to map Xfer ring %d\\n\", result);\n"
                "\t\tif (map) {\n"
                "\t\t\tif (ipa3_usb_ctx->smmu_reg_map.cnt == 1)\n"
                "\t\t\t\tipa3_smmu_map_peer_reg(\n"
                "\t\t\t\t\tipa3_usb_ctx->smmu_reg_map.addr,\n"
                "\t\t\t\t\tfalse, IPA_SMMU_CB_AP);\n"
                "\t\t\tif (ipa3_usb_ctx->smmu_reg_map.cnt > 0)\n"
                "\t\t\t\tipa3_usb_ctx->smmu_reg_map.cnt--;\n"
                "\t\t}\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\tresult = ipa3_smmu_map_peer_buff(params->data_buff_base_addr_iova,\n"
                "\t\tparams->data_buff_base_len, map, params->sgt_data_buff,\n"
                "\t\tIPA_SMMU_CB_AP);\n"
                "\tif (result) {\n"
                "\t\tIPA_USB_ERR(\"failed to map TRBs buff %d\\n\", result);\n"
                "\t\tif (map) {\n"
                "\t\t\tipa3_smmu_map_peer_buff(params->xfer_ring_base_addr_iova,\n"
                "\t\t\t\tparams->xfer_ring_len, false,\n"
                "\t\t\t\tparams->sgt_xfer_rings, IPA_SMMU_CB_AP);\n"
                "\t\t\tif (ipa3_usb_ctx->smmu_reg_map.cnt == 1)\n"
                "\t\t\t\tipa3_smmu_map_peer_reg(\n"
                "\t\t\t\t\tipa3_usb_ctx->smmu_reg_map.addr,\n"
                "\t\t\t\t\tfalse, IPA_SMMU_CB_AP);\n"
                "\t\t\tif (ipa3_usb_ctx->smmu_reg_map.cnt > 0)\n"
                "\t\t\t\tipa3_usb_ctx->smmu_reg_map.cnt--;\n"
                "\t\t}\n"
                "\t\treturn result;\n"
                "\t}\n",
            ),
            (
                "\tchan_params.evt_ring_params.re_size = GSI_EVT_RING_RE_SIZE_16B;\n"
                "\tchan_params.evt_ring_params.ring_len = params->xfer_ring_len -\n"
                "\t\tchan_params.evt_ring_params.re_size;\n",
                "\tchan_params.evt_ring_params.re_size = GSI_EVT_RING_RE_SIZE_16B;\n"
                "\tif (params->xfer_ring_len < chan_params.evt_ring_params.re_size) {\n"
                "\t\tIPA_USB_ERR(\"xfer_ring_len %u too small\\n\", params->xfer_ring_len);\n"
                "\t\tipa_smmu_free_sgt(&xdci_ch_params->sgt_data_buff);\n"
                "\t\tipa_smmu_free_sgt(&xdci_ch_params->sgt_xfer_rings);\n"
                "\t\tipa3_usb_smmu_map_xdci_channel(params, false);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tchan_params.evt_ring_params.ring_len = params->xfer_ring_len -\n"
                "\t\tchan_params.evt_ring_params.re_size;\n",
            ),
            (
                "\tresult = ipa3_request_gsi_channel(&chan_params, out_params);\n"
                "\tif (result) {\n"
                "\t\tIPA_USB_ERR(\"failed to allocate GSI channel\\n\");\n"
                "\t\tipa3_usb_smmu_map_xdci_channel(params, false);\n"
                "\t\treturn result;\n"
                "\t}\n",
                "\tresult = ipa3_request_gsi_channel(&chan_params, out_params);\n"
                "\tif (result) {\n"
                "\t\tIPA_USB_ERR(\"failed to allocate GSI channel\\n\");\n"
                "\t\tipa_smmu_free_sgt(&xdci_ch_params->sgt_data_buff);\n"
                "\t\tipa_smmu_free_sgt(&xdci_ch_params->sgt_xfer_rings);\n"
                "\t\tipa3_usb_smmu_map_xdci_channel(params, false);\n"
                "\t\treturn result;\n"
                "\t}\n",
            ),
            (
                "\tif (!ipa3_usb_set_state(IPA_USB_CONNECTED, false, ttype)) {\n"
                "\t\tIPA_USB_ERR(\n"
                "\t\t\t\"failed to change state to connected\\n\");\n"
                "\t\tgoto state_change_connected_fail;\n"
                "\t}\n",
                "\tif (!ipa3_usb_set_state(IPA_USB_CONNECTED, false, ttype)) {\n"
                "\t\tIPA_USB_ERR(\n"
                "\t\t\t\"failed to change state to connected\\n\");\n"
                "\t\tresult = -EFAULT;\n"
                "\t\tgoto state_change_connected_fail;\n"
                "\t}\n",
            ),
            (
                "\tstruct ipa_usb_xdci_connect_params_internal conn_params;\n"
                "\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n",
                "\tstruct ipa_usb_xdci_connect_params_internal conn_params;\n"
                "\n"
                "\tif (!ipa3_usb_ctx)\n"
                "\t\treturn -ENODEV;\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n",
            ),
            (
                "\tenum ipa3_usb_state orig_state;\n"
                "\tenum ipa3_usb_transport_type ttype;\n"
                "\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n",
                "\tenum ipa3_usb_state orig_state;\n"
                "\tenum ipa3_usb_transport_type ttype;\n"
                "\n"
                "\tif (!ipa3_usb_ctx)\n"
                "\t\treturn -ENODEV;\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n",
            ),
            (
                "static int ipa_usb_deinit_teth_prot_internal(enum ipa_usb_teth_prot teth_prot)\n"
                "{\n"
                "\tint result = -EFAULT;\n"
                "\tenum ipa3_usb_transport_type ttype;\n"
                "\tstruct ipa3_usb_teth_prot_context *teth_prot_ptr;\n"
                "\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n",
                "static int ipa_usb_deinit_teth_prot_internal(enum ipa_usb_teth_prot teth_prot)\n"
                "{\n"
                "\tint result = -EFAULT;\n"
                "\tenum ipa3_usb_transport_type ttype;\n"
                "\tstruct ipa3_usb_teth_prot_context *teth_prot_ptr;\n"
                "\n"
                "\tif (!ipa3_usb_ctx)\n"
                "\t\treturn -ENODEV;\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n",
            ),
            (
                "static int ipa_usb_xdci_suspend_internal(u32 ul_clnt_hdl, u32 dl_clnt_hdl,\n"
                "\tenum ipa_usb_teth_prot teth_prot, bool with_remote_wakeup)\n"
                "{\n"
                "\tint result = 0;\n"
                "\tenum ipa3_usb_transport_type ttype;\n"
                "\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n",
                "static int ipa_usb_xdci_suspend_internal(u32 ul_clnt_hdl, u32 dl_clnt_hdl,\n"
                "\tenum ipa_usb_teth_prot teth_prot, bool with_remote_wakeup)\n"
                "{\n"
                "\tint result = 0;\n"
                "\tenum ipa3_usb_transport_type ttype;\n"
                "\n"
                "\tif (!ipa3_usb_ctx)\n"
                "\t\treturn -ENODEV;\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n",
            ),
            (
                "static int ipa_usb_xdci_resume_internal(u32 ul_clnt_hdl, u32 dl_clnt_hdl,\n"
                "\tenum ipa_usb_teth_prot teth_prot)\n"
                "{\n"
                "\tint result = -EFAULT;\n"
                "\tenum ipa3_usb_state prev_state;\n"
                "\tunsigned long flags;\n"
                "\tenum ipa3_usb_transport_type ttype;\n"
                "\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n",
                "static int ipa_usb_xdci_resume_internal(u32 ul_clnt_hdl, u32 dl_clnt_hdl,\n"
                "\tenum ipa_usb_teth_prot teth_prot)\n"
                "{\n"
                "\tint result = -EFAULT;\n"
                "\tenum ipa3_usb_state prev_state;\n"
                "\tunsigned long flags;\n"
                "\tenum ipa3_usb_transport_type ttype;\n"
                "\n"
                "\tif (!ipa3_usb_ctx)\n"
                "\t\treturn -ENODEV;\n"
                "\tmutex_lock(&ipa3_usb_ctx->general_mutex);\n",
            ),
            (
                "state_change_connected_fail:\n"
                "\tresult = ipa3_stop_gsi_channel(dl_clnt_hdl);\n"
                "\tif (result)\n"
                "\t\tIPA_USB_ERR(\"Error stopping DL/DPL channel: %d\\n\",\n"
                "\t\t\tresult);\n"
                "start_dl_fail:\n"
                "\tif (!IPA3_USB_IS_TTYPE_DPL(ttype)) {\n"
                "\t\tresult = ipa3_stop_gsi_channel(ul_clnt_hdl);\n"
                "\t\tif (result)\n"
                "\t\t\tIPA_USB_ERR(\"Error stopping UL channel: %d\\n\", result);\n"
                "\t}\n",
                "state_change_connected_fail:\n"
                "\t{\n"
                "\t\tint stop_res = ipa3_stop_gsi_channel(dl_clnt_hdl);\n"
                "\t\tif (stop_res)\n"
                "\t\t\tIPA_USB_ERR(\"Error stopping DL/DPL channel: %d\\n\",\n"
                "\t\t\t\tstop_res);\n"
                "\t}\n"
                "start_dl_fail:\n"
                "\tif (!IPA3_USB_IS_TTYPE_DPL(ttype)) {\n"
                "\t\tint stop_res = ipa3_stop_gsi_channel(ul_clnt_hdl);\n"
                "\t\tif (stop_res)\n"
                "\t\t\tIPA_USB_ERR(\"Error stopping UL channel: %d\\n\", stop_res);\n"
                "\t}\n",
            ),
            (
                "ipa_usb_workqueue_fail:\n"
                "\tpr_err(\"init failed (%d)\\n\", -res);\n"
                "\tkfree(ipa3_usb_ctx);\n"
                "\treturn res;\n"
                "}\n"
                "\n"
                "void ipa3_usb_exit(void)\n"
                "{\n"
                "\tIPA_USB_DBG_LOW(\"IPA_USB exit\\n\");\n"
                "\n"
                "\t/*\n"
                "\t * Deregister for xdci lock/unlock callback from ipa core driver.\n"
                "\t * As per use case, only deregister for IPA_CONS end point for now.\n"
                "\t * If needed we can include the same for IPA_PROD ep.\n"
                "\t * For IPA_USB_DIAG/DPL config there will not be any UL config.\n"
                "\t */\n"
                "\tipa3_deregister_client_callback(IPA_CLIENT_USB_PROD);\n"
                "\n"
                "\tipa_usb_debugfs_remove();\n"
                "\tkfree(ipa3_usb_ctx);\n"
                "}\n",
                "ipa_usb_workqueue_fail:\n"
                "\tpr_err(\"init failed (%d)\\n\", -res);\n"
                "\tkfree(ipa3_usb_ctx);\n"
                "\tipa3_usb_ctx = NULL;\n"
                "\treturn res;\n"
                "}\n"
                "\n"
                "void ipa3_usb_exit(void)\n"
                "{\n"
                "\tIPA_USB_DBG_LOW(\"IPA_USB exit\\n\");\n"
                "\tif (!ipa3_usb_ctx)\n"
                "\t\treturn;\n"
                "\n"
                "\t/*\n"
                "\t * Deregister for xdci lock/unlock callback from ipa core driver.\n"
                "\t * As per use case, only deregister for IPA_CONS end point for now.\n"
                "\t * If needed we can include the same for IPA_PROD ep.\n"
                "\t * For IPA_USB_DIAG/DPL config there will not be any UL config.\n"
                "\t */\n"
                "\tipa3_deregister_client_callback(IPA_CLIENT_USB_PROD);\n"
                "\n"
                "\tipa_usb_debugfs_remove();\n"
                "\tif (ipa3_usb_ctx->wq)\n"
                "\t\tdestroy_workqueue(ipa3_usb_ctx->wq);\n"
                "\tkfree(ipa3_usb_ctx);\n"
                "\tipa3_usb_ctx = NULL;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 5. IPA WDI3 Client (techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_wdi3.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_wdi3.c",
        "/* COS17_R4_IPA_WDI3_CLIENT_FIX */",
        "ipa_wdi3.c fix NULL checks, hdr_len OOB, partial hdr/PM leaks, EP bounds, uninit funcs",
        [
            (
                "\tif (ipa_wdi_ctx) {\n"
                "\t\tIPA_WDI_ERR(\"ipa_wdi_ctx was initialized before\\n\");\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\n"
                "\tif (in->wdi_version > IPA_WDI_3 || in->wdi_version < IPA_WDI_1) {\n",
                "\tif (!in || !out) { /* COS17_R4_IPA_WDI3_CLIENT_FIX */\n"
                "\t\tIPA_WDI_ERR(\"Invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ipa_wdi_ctx) {\n"
                "\t\tIPA_WDI_ERR(\"ipa_wdi_ctx was initialized before\\n\");\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\n"
                "\tif (in->wdi_version > IPA_WDI_3 || in->wdi_version < IPA_WDI_1) {\n",
            ),
            (
                "static int ipa_wdi_cleanup_internal(void)\n"
                "{\n"
                "\tstruct ipa_wdi_intf_info *entry;\n"
                "\tstruct ipa_wdi_intf_info *next;\n"
                "\n"
                "\tipa3_uc_dereg_rdyCB();\n",
                "static int ipa_wdi_cleanup_internal(void)\n"
                "{\n"
                "\tstruct ipa_wdi_intf_info *entry;\n"
                "\tstruct ipa_wdi_intf_info *next;\n"
                "\n"
                "\tif (!ipa_wdi_ctx)\n"
                "\t\treturn 0;\n"
                "\tipa3_uc_dereg_rdyCB();\n",
            ),
            (
                "\tfor (i = IPA_IP_v4; i < IPA_IP_MAX; i++) {\n"
                "\t\thdr->hdr[i].hdr_len = hdr_info[i].hdr_len;\n"
                "\t\tmemcpy(hdr->hdr[i].hdr, hdr_info[i].hdr, hdr->hdr[i].hdr_len);\n",
                "\tfor (i = IPA_IP_v4; i < IPA_IP_MAX; i++) {\n"
                "\t\tif (!hdr_info[i].hdr || hdr_info[i].hdr_len > IPA_HDR_MAX_SIZE) {\n"
                "\t\t\tIPA_WDI_ERR(\"invalid hdr[%d] len=%u\\n\",\n"
                "\t\t\t\t    i, hdr_info[i].hdr_len);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\thdr->hdr[i].hdr_len = hdr_info[i].hdr_len;\n"
                "\t\tmemcpy(hdr->hdr[i].hdr, hdr_info[i].hdr, hdr->hdr[i].hdr_len);\n",
            ),
            (
                "\tif (ipa3_register_intf(in->netdev_name, &tx, &rx)) {\n"
                "\t\tIPA_WDI_ERR(\"fail to add interface prop\\n\");\n"
                "\t\tret = -EFAULT;\n"
                "\t\tgoto fail_commit_hdr;\n"
                "\t}\n",
                "\tif (ipa3_register_intf(in->netdev_name, &tx, &rx)) {\n"
                "\t\tstruct ipa_ioc_del_hdr *del_hdr;\n"
                "\n"
                "\t\tIPA_WDI_ERR(\"fail to add interface prop\\n\");\n"
                "\t\tdel_hdr = kzalloc(sizeof(*del_hdr) +\n"
                "\t\t\t\t  2 * sizeof(struct ipa_hdr_del), GFP_KERNEL);\n"
                "\t\tif (del_hdr) {\n"
                "\t\t\tdel_hdr->commit = 1;\n"
                "\t\t\tdel_hdr->num_hdls = 2;\n"
                "\t\t\tdel_hdr->hdl[0].hdl = hdr->hdr[IPA_IP_v4].hdr_hdl;\n"
                "\t\t\tdel_hdr->hdl[1].hdl = hdr->hdr[IPA_IP_v6].hdr_hdl;\n"
                "\t\t\tipa3_del_hdr(del_hdr);\n"
                "\t\t\tkfree(del_hdr);\n"
                "\t\t}\n"
                "\t\tret = -EFAULT;\n"
                "\t\tgoto fail_commit_hdr;\n"
                "\t}\n",
            ),
            (
                "\tif (ipa_wdi_ctx->wdi_version == IPA_WDI_3) {\n"
                "\t\tif (ipa3_enable_wdi3_pipes(ipa_ep_idx_tx, ipa_ep_idx_rx)) {\n"
                "\t\t\tIPA_WDI_ERR(\"fail to enable wdi pipes\\n\");\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tif ((ipa_wdi_ctx->tx_pipe_hdl >= IPA3_MAX_NUM_PIPES) ||\n"
                "\t\t\t(ipa_wdi_ctx->tx_pipe_hdl < 0) ||\n"
                "\t\t\t(ipa_wdi_ctx->rx_pipe_hdl >= IPA3_MAX_NUM_PIPES) ||\n"
                "\t\t\t(ipa_wdi_ctx->rx_pipe_hdl < 0)) {\n"
                "\t\t\tIPA_WDI_ERR(\"pipe handle not valid\\n\");\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tif (ipa3_enable_wdi_pipe(ipa_wdi_ctx->tx_pipe_hdl)) {\n"
                "\t\t\tIPA_WDI_ERR(\"fail to enable wdi tx pipe\\n\");\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tif (ipa3_resume_wdi_pipe(ipa_wdi_ctx->tx_pipe_hdl)) {\n"
                "\t\t\tIPA_WDI_ERR(\"fail to resume wdi tx pipe\\n\");\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tif (ipa3_enable_wdi_pipe(ipa_wdi_ctx->rx_pipe_hdl)) {\n"
                "\t\t\tIPA_WDI_ERR(\"fail to enable wdi rx pipe\\n\");\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tif (ipa3_resume_wdi_pipe(ipa_wdi_ctx->rx_pipe_hdl)) {\n"
                "\t\t\tIPA_WDI_ERR(\"fail to resume wdi rx pipe\\n\");\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n",
                "\tif (ipa_wdi_ctx->wdi_version == IPA_WDI_3) {\n"
                "\t\tif (ipa3_enable_wdi3_pipes(ipa_ep_idx_tx, ipa_ep_idx_rx)) {\n"
                "\t\t\tIPA_WDI_ERR(\"fail to enable wdi pipes\\n\");\n"
                "\t\t\tgoto fail_pm;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tif ((ipa_wdi_ctx->tx_pipe_hdl >= IPA3_MAX_NUM_PIPES) ||\n"
                "\t\t\t(ipa_wdi_ctx->tx_pipe_hdl < 0) ||\n"
                "\t\t\t(ipa_wdi_ctx->rx_pipe_hdl >= IPA3_MAX_NUM_PIPES) ||\n"
                "\t\t\t(ipa_wdi_ctx->rx_pipe_hdl < 0)) {\n"
                "\t\t\tIPA_WDI_ERR(\"pipe handle not valid\\n\");\n"
                "\t\t\tgoto fail_pm;\n"
                "\t\t}\n"
                "\t\tif (ipa3_enable_wdi_pipe(ipa_wdi_ctx->tx_pipe_hdl)) {\n"
                "\t\t\tIPA_WDI_ERR(\"fail to enable wdi tx pipe\\n\");\n"
                "\t\t\tgoto fail_pm;\n"
                "\t\t}\n"
                "\t\tif (ipa3_resume_wdi_pipe(ipa_wdi_ctx->tx_pipe_hdl)) {\n"
                "\t\t\tIPA_WDI_ERR(\"fail to resume wdi tx pipe\\n\");\n"
                "\t\t\tgoto fail_pm;\n"
                "\t\t}\n"
                "\t\tif (ipa3_enable_wdi_pipe(ipa_wdi_ctx->rx_pipe_hdl)) {\n"
                "\t\t\tIPA_WDI_ERR(\"fail to enable wdi rx pipe\\n\");\n"
                "\t\t\tgoto fail_pm;\n"
                "\t\t}\n"
                "\t\tif (ipa3_resume_wdi_pipe(ipa_wdi_ctx->rx_pipe_hdl)) {\n"
                "\t\t\tIPA_WDI_ERR(\"fail to resume wdi rx pipe\\n\");\n"
                "\t\t\tgoto fail_pm;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "fail_pm:\n"
                "\tipa_pm_deactivate_sync(ipa_wdi_ctx->ipa_pm_hdl);\n"
                "\treturn -EFAULT;\n",
            ),
            (
                "\tif (ipa_wdi_ctx->wdi_version == IPA_WDI_3) {\n"
                "\t\tif (ipa3_disable_wdi3_pipes(ipa_ep_idx_tx, ipa_ep_idx_rx)) {\n",
                "\tif (ipa_ep_idx_tx < 0 || ipa_ep_idx_tx >= IPA3_MAX_NUM_PIPES ||\n"
                "\t    ipa_ep_idx_rx < 0 || ipa_ep_idx_rx >= IPA3_MAX_NUM_PIPES)\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tif (ipa_wdi_ctx->wdi_version == IPA_WDI_3) {\n"
                "\t\tif (ipa3_disable_wdi3_pipes(ipa_ep_idx_tx, ipa_ep_idx_rx)) {\n",
            ),
            (
                "static int ipa_wdi_set_perf_profile_internal(struct ipa_wdi_perf_profile *profile)\n"
                "{\n"
                "\tif (profile == NULL) {\n"
                "\t\tIPA_WDI_ERR(\"Invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "static int ipa_wdi_set_perf_profile_internal(struct ipa_wdi_perf_profile *profile)\n"
                "{\n"
                "\tif (profile == NULL || !ipa_wdi_ctx) {\n"
                "\t\tIPA_WDI_ERR(\"Invalid input or uninitialized wdi ctx\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "void ipa_wdi3_register(void)\n"
                "{\n"
                "\tstruct ipa_wdi3_data funcs;\n",
                "void ipa_wdi3_register(void)\n"
                "{\n"
                "\tstruct ipa_wdi3_data funcs = { 0 };\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_wdi3.c",
        "/* COS17_IPA_WDI3_PM_THROUGHPUT_FIX */",
        "ipa_wdi3.c track ipa_pm_registered, reset stale ipa_pm_hdl, and avoid throughput error spam during Wi-Fi PM",
        [
            (
                "\tu32 ipa_pm_hdl;\n",
                "\tu32 ipa_pm_hdl;\n"
                "\tbool ipa_pm_registered; /* COS17_IPA_WDI3_PM_THROUGHPUT_FIX */\n",
            ),
            (
                "\tif (ipa_pm_register(&pm_params, &ipa_wdi_ctx->ipa_pm_hdl)) {\n"
                "\t\tIPA_WDI_ERR(\"fail to register ipa pm\\n\");\n"
                "\t\tret = -EFAULT;\n"
                "\t\tgoto fail_setup_sys_pipe;\n"
                "\t}\n",
                "\tif (ipa_pm_register(&pm_params, &ipa_wdi_ctx->ipa_pm_hdl)) {\n"
                "\t\tIPA_WDI_ERR(\"fail to register ipa pm\\n\");\n"
                "\t\tipa_wdi_ctx->ipa_pm_hdl = IPA_PM_MAX_CLIENTS;\n"
                "\t\tWRITE_ONCE(ipa_wdi_ctx->ipa_pm_registered, false);\n"
                "\t\tret = -EFAULT;\n"
                "\t\tgoto fail_setup_sys_pipe;\n"
                "\t}\n"
                "\tWRITE_ONCE(ipa_wdi_ctx->ipa_pm_registered, true);\n",
            ),
            (
                "fail_connect_pipe:\n"
                "\tipa_pm_deregister(ipa_wdi_ctx->ipa_pm_hdl);\n",
                "fail_connect_pipe:\n"
                "\tif (READ_ONCE(ipa_wdi_ctx->ipa_pm_registered)) {\n"
                "\t\tWRITE_ONCE(ipa_wdi_ctx->ipa_pm_registered, false);\n"
                "\t\tipa_pm_deregister(ipa_wdi_ctx->ipa_pm_hdl);\n"
                "\t\tipa_wdi_ctx->ipa_pm_hdl = IPA_PM_MAX_CLIENTS;\n"
                "\t}\n",
            ),
            (
                "\tif (ipa_pm_deregister(ipa_wdi_ctx->ipa_pm_hdl)) {\n"
                "\t\tIPA_WDI_ERR(\"fail to deregister ipa pm\\n\");\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\tif (READ_ONCE(ipa_wdi_ctx->ipa_pm_registered)) {\n"
                "\t\tu32 pm_hdl = ipa_wdi_ctx->ipa_pm_hdl;\n"
                "\n"
                "\t\tWRITE_ONCE(ipa_wdi_ctx->ipa_pm_registered, false);\n"
                "\t\tipa_wdi_ctx->ipa_pm_hdl = IPA_PM_MAX_CLIENTS;\n"
                "\t\tif (ipa_pm_deregister(pm_hdl)) {\n"
                "\t\t\tIPA_WDI_ERR(\"fail to deregister ipa pm\\n\");\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (ipa_pm_set_throughput(ipa_wdi_ctx->ipa_pm_hdl,\n"
                "\t\tprofile->max_supported_bw_mbps)) {\n"
                "\t\tIPA_WDI_ERR(\"fail to set pm throughput\\n\");\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\tif (!READ_ONCE(ipa_wdi_ctx->ipa_pm_registered))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (ipa_pm_set_throughput(ipa_wdi_ctx->ipa_pm_hdl,\n"
                "\t\tprofile->max_supported_bw_mbps)) {\n"
                "\t\tif (!READ_ONCE(ipa_wdi_ctx->ipa_pm_registered))\n"
                "\t\t\treturn 0;\n"
                "\t\tIPA_WDI_DBG(\"skip pm throughput update during transition\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 6. IPA RM Dependency Graph (techpack/dataipa/drivers/platform/msm/ipa/ipa_rm_dependency_graph.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_rm_dependency_graph.c",
        "/* COS17_R4_IPA_RM_DEP_GRAPH_FIX */",
        "ipa_rm_dependency_graph.c validate resource_name index before table write",
        [
            (
                "int ipa_rm_dep_graph_remove(struct ipa_rm_dep_graph *graph,\n"
                "\t\tenum ipa_rm_resource_name resource_name)\n"
                "{\n"
                "\tif (!graph)\n"
                "\t\treturn -EINVAL;\n"
                "\tgraph->resource_table[resource_name] = NULL;\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "int ipa_rm_dep_graph_remove(struct ipa_rm_dep_graph *graph,\n"
                "\t\tenum ipa_rm_resource_name resource_name)\n"
                "{\n"
                "\tint resource_index; /* COS17_R4_IPA_RM_DEP_GRAPH_FIX */\n"
                "\n"
                "\tif (!graph)\n"
                "\t\treturn -EINVAL;\n"
                "\tresource_index = ipa_rm_dep_get_index(resource_name);\n"
                "\tif (resource_index == IPA_RM_INDEX_INVALID)\n"
                "\t\treturn -EINVAL;\n"
                "\tgraph->resource_table[resource_index] = NULL;\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 7. IPA RM Peers List (techpack/dataipa/drivers/platform/msm/ipa/ipa_rm_peers_list.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_rm_peers_list.c",
        "/* COS17_R4_IPA_RM_PEERS_LIST_FIX */",
        "ipa_rm_peers_list.c fix off-by-one check_index and validate index in add/remove/check_dependency",
        [
            (
                "static bool ipa_rm_peers_list_check_index(int index,\n"
                "\t\tstruct ipa_rm_peers_list *peers_list)\n"
                "{\n"
                "\treturn !(index > peers_list->max_peers || index < 0);\n"
                "}\n",
                "static bool ipa_rm_peers_list_check_index(int index,\n"
                "\t\tstruct ipa_rm_peers_list *peers_list)\n"
                "{\n"
                "\tif (!peers_list) /* COS17_R4_IPA_RM_PEERS_LIST_FIX */\n"
                "\t\treturn false;\n"
                "\treturn !(index >= peers_list->max_peers || index < 0);\n"
                "}\n",
            ),
            (
                "void ipa_rm_peers_list_remove_peer(\n"
                "\t\tstruct ipa_rm_peers_list *peers_list,\n"
                "\t\tenum ipa_rm_resource_name resource_name)\n"
                "{\n"
                "\tif (!peers_list)\n"
                "\t\treturn;\n"
                "\n"
                "\tpeers_list->peers[ipa_rm_peers_list_get_resource_index(\n"
                "\t\t\tresource_name)].resource = NULL;\n"
                "\tpeers_list->peers[ipa_rm_peers_list_get_resource_index(\n"
                "\t\t\tresource_name)].userspace_dep = false;\n"
                "\tpeers_list->peers_count--;\n"
                "}\n",
                "void ipa_rm_peers_list_remove_peer(\n"
                "\t\tstruct ipa_rm_peers_list *peers_list,\n"
                "\t\tenum ipa_rm_resource_name resource_name)\n"
                "{\n"
                "\tint idx;\n"
                "\n"
                "\tif (!peers_list)\n"
                "\t\treturn;\n"
                "\tidx = ipa_rm_peers_list_get_resource_index(resource_name);\n"
                "\tif (!ipa_rm_peers_list_check_index(idx, peers_list))\n"
                "\t\treturn;\n"
                "\n"
                "\tif (peers_list->peers[idx].resource) {\n"
                "\t\tpeers_list->peers[idx].resource = NULL;\n"
                "\t\tpeers_list->peers[idx].userspace_dep = false;\n"
                "\t\tif (peers_list->peers_count > 0)\n"
                "\t\t\tpeers_list->peers_count--;\n"
                "\t}\n"
                "}\n",
            ),
            (
                "void ipa_rm_peers_list_add_peer(\n"
                "\t\tstruct ipa_rm_peers_list *peers_list,\n"
                "\t\tstruct ipa_rm_resource *resource,\n"
                "\t\tbool userspace_dep)\n"
                "{\n"
                "\tif (!peers_list || !resource)\n"
                "\t\treturn;\n"
                "\n"
                "\tpeers_list->peers[ipa_rm_peers_list_get_resource_index(\n"
                "\t\t\tresource->name)].resource = resource;\n"
                "\tpeers_list->peers[ipa_rm_peers_list_get_resource_index(\n"
                "\t\tresource->name)].userspace_dep = userspace_dep;\n"
                "\tpeers_list->peers_count++;\n"
                "}\n",
                "void ipa_rm_peers_list_add_peer(\n"
                "\t\tstruct ipa_rm_peers_list *peers_list,\n"
                "\t\tstruct ipa_rm_resource *resource,\n"
                "\t\tbool userspace_dep)\n"
                "{\n"
                "\tint idx;\n"
                "\n"
                "\tif (!peers_list || !resource)\n"
                "\t\treturn;\n"
                "\tidx = ipa_rm_peers_list_get_resource_index(resource->name);\n"
                "\tif (!ipa_rm_peers_list_check_index(idx, peers_list))\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!peers_list->peers[idx].resource)\n"
                "\t\tpeers_list->peers_count++;\n"
                "\tpeers_list->peers[idx].resource = resource;\n"
                "\tpeers_list->peers[idx].userspace_dep = userspace_dep;\n"
                "}\n",
            ),
            (
                "\tresource_index = ipa_rm_peers_list_get_resource_index(depends_on_name);\n"
                "\tpeer_ptr = &resource_peers->peers[resource_index];\n"
                "\tif (peer_ptr->resource != NULL) {\n"
                "\t\tresult = true;\n"
                "\t\t*userspace_dep = peer_ptr->userspace_dep;\n"
                "\t}\n"
                "\n"
                "\tresource_index = ipa_rm_peers_list_get_resource_index(resource_name);\n"
                "\tpeer_ptr = &depends_on_peers->peers[resource_index];\n"
                "\tif (peer_ptr->resource != NULL) {\n"
                "\t\tresult = true;\n"
                "\t\t*userspace_dep = peer_ptr->userspace_dep;\n"
                "\t}\n",
                "\tresource_index = ipa_rm_peers_list_get_resource_index(depends_on_name);\n"
                "\tif (ipa_rm_peers_list_check_index(resource_index, resource_peers)) {\n"
                "\t\tpeer_ptr = &resource_peers->peers[resource_index];\n"
                "\t\tif (peer_ptr->resource != NULL) {\n"
                "\t\t\tresult = true;\n"
                "\t\t\t*userspace_dep = peer_ptr->userspace_dep;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tresource_index = ipa_rm_peers_list_get_resource_index(resource_name);\n"
                "\tif (ipa_rm_peers_list_check_index(resource_index, depends_on_peers)) {\n"
                "\t\tpeer_ptr = &depends_on_peers->peers[resource_index];\n"
                "\t\tif (peer_ptr->resource != NULL) {\n"
                "\t\t\tresult = true;\n"
                "\t\t\t*userspace_dep = peer_ptr->userspace_dep;\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 8. IPA RM Resource (techpack/dataipa/drivers/platform/msm/ipa/ipa_rm_resource.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_rm_resource.c",
        "/* COS17_R4_IPA_RM_RESOURCE_FIX */",
        "ipa_rm_resource.c fix NULL resource out-ptr, dangling error ptr, NULL deref & format strings",
        [
            (
                "\tif (!create_params) {\n"
                "\t\tresult = -EINVAL;\n"
                "\t\tgoto bail;\n"
                "\t}\n",
                "\tif (!create_params || !resource) { /* COS17_R4_IPA_RM_RESOURCE_FIX */\n"
                "\t\tresult = -EINVAL;\n"
                "\t\tgoto bail;\n"
                "\t}\n",
            ),
            (
                "peers_alloc_fail:\n"
                "\tipa_rm_resource_delete(*resource);\n"
                "bail:\n",
                "peers_alloc_fail:\n"
                "\tipa_rm_resource_delete(*resource);\n"
                "\t*resource = NULL;\n"
                "bail:\n",
            ),
            (
                "\tif (!buf || size < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tnbytes = scnprintf(buf + cnt, size - cnt,\n"
                "\t\tipa_rm_resource_str(resource->name));\n",
                "\tif (!resource || !resource->peers_list || !buf || size < 0)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tnbytes = scnprintf(buf + cnt, size - cnt, \"%s\",\n"
                "\t\tipa_rm_resource_str(resource->name));\n",
            ),
            (
                "\t\tif (consumer) {\n"
                "\t\t\tnbytes = scnprintf(buf + cnt, size - cnt,\n"
                "\t\t\t\tipa_rm_resource_str(consumer->name));\n",
                "\t\tif (consumer) {\n"
                "\t\t\tnbytes = scnprintf(buf + cnt, size - cnt, \"%s\",\n"
                "\t\t\t\tipa_rm_resource_str(consumer->name));\n",
            ),
        ],
    )

    # =========================================================================
    # 9. IPA Core (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa.c",
        "/* COS17_R4_IPA_CORE_FIX */",
        "ipa.c fix pad_to_32, active_clients panic/destroy, smmu/dma guards, compat ioctl, pre/post init unwinds",
        [
            (
                "\ti = (long)dest & 0x7;\n"
                "\n"
                "\tif (i)\n"
                "\t\tfor (j = 0; j < (4 - i); j++)\n"
                "\t\t\t*dest++ = 0;\n",
                "\ti = (long)dest & 0x3; /* COS17_R4_IPA_CORE_FIX */\n"
                "\n"
                "\tif (i)\n"
                "\t\tfor (j = 0; j < (4 - i); j++)\n"
                "\t\t\t*dest++ = 0;\n",
            ),
            (
                "\tspin_lock_irqsave(&ipa3_ctx->ipa3_active_clients_logging.lock, flags);\n"
                "\tstart_idx = (ipa3_ctx->ipa3_active_clients_logging.log_tail + 1) %\n"
                "\t\t\tIPA3_ACTIVE_CLIENTS_LOG_BUFFER_SIZE_LINES;\n",
                "\tif (!buf || size <= 0 || !ipa3_ctx)\n"
                "\t\treturn 0;\n"
                "\tspin_lock_irqsave(&ipa3_ctx->ipa3_active_clients_logging.lock, flags);\n"
                "\tif (!ipa3_ctx->ipa3_active_clients_logging.log_rdy ||\n"
                "\t    !ipa3_ctx->ipa3_active_clients_logging.log_buffer[0]) {\n"
                "\t\tspin_unlock_irqrestore(&ipa3_ctx->ipa3_active_clients_logging.lock,\n"
                "\t\t\tflags);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tstart_idx = (ipa3_ctx->ipa3_active_clients_logging.log_tail + 1) %\n"
                "\t\t\tIPA3_ACTIVE_CLIENTS_LOG_BUFFER_SIZE_LINES;\n",
            ),
            (
                "static void ipa3_active_clients_log_destroy(void)\n"
                "{\n"
                "\tunsigned long flags;\n"
                "\n"
                "\tspin_lock_irqsave(&ipa3_ctx->ipa3_active_clients_logging.lock, flags);\n"
                "\tipa3_ctx->ipa3_active_clients_logging.log_rdy = false;\n"
                "\tkfree(active_clients_table_buf);\n"
                "\tactive_clients_table_buf = NULL;\n"
                "\tkfree(ipa3_ctx->ipa3_active_clients_logging.log_buffer[0]);\n"
                "\tipa3_ctx->ipa3_active_clients_logging.log_buffer[0] = NULL;\n"
                "\tipa3_ctx->ipa3_active_clients_logging.log_head = 0;\n"
                "\tipa3_ctx->ipa3_active_clients_logging.log_tail =\n"
                "\t\t\tIPA3_ACTIVE_CLIENTS_LOG_BUFFER_SIZE_LINES - 1;\n"
                "\tspin_unlock_irqrestore(&ipa3_ctx->ipa3_active_clients_logging.lock,\n"
                "\t\tflags);\n"
                "}\n",
                "static void ipa3_active_clients_log_destroy(void)\n"
                "{\n"
                "\tunsigned long flags;\n"
                "\tint i;\n"
                "\n"
                "\tatomic_notifier_chain_unregister(&panic_notifier_list,\n"
                "\t\t\t&ipa3_active_clients_panic_blk);\n"
                "\tspin_lock_irqsave(&ipa3_ctx->ipa3_active_clients_logging.lock, flags);\n"
                "\tipa3_ctx->ipa3_active_clients_logging.log_rdy = false;\n"
                "\tkfree(active_clients_table_buf);\n"
                "\tactive_clients_table_buf = NULL;\n"
                "\tkfree(ipa3_ctx->ipa3_active_clients_logging.log_buffer[0]);\n"
                "\tfor (i = 0; i < IPA3_ACTIVE_CLIENTS_LOG_BUFFER_SIZE_LINES; i++)\n"
                "\t\tipa3_ctx->ipa3_active_clients_logging.log_buffer[i] = NULL;\n"
                "\tipa3_ctx->ipa3_active_clients_logging.log_head = 0;\n"
                "\tipa3_ctx->ipa3_active_clients_logging.log_tail =\n"
                "\t\t\tIPA3_ACTIVE_CLIENTS_LOG_BUFFER_SIZE_LINES - 1;\n"
                "\tspin_unlock_irqrestore(&ipa3_ctx->ipa3_active_clients_logging.lock,\n"
                "\t\tflags);\n"
                "}\n",
            ),
            (
                "struct device *ipa3_get_dma_dev(void)\n"
                "{\n"
                "\treturn ipa3_ctx->pdev;\n"
                "}\n",
                "struct device *ipa3_get_dma_dev(void)\n"
                "{\n"
                "\treturn ipa3_ctx ? ipa3_ctx->pdev : NULL;\n"
                "}\n",
            ),
            (
                "struct ipa_smmu_cb_ctx *ipa3_get_smmu_ctx(enum ipa_smmu_cb_type cb_type)\n"
                "{\n"
                "\treturn &smmu_cb[cb_type];\n"
                "}\n",
                "struct ipa_smmu_cb_ctx *ipa3_get_smmu_ctx(enum ipa_smmu_cb_type cb_type)\n"
                "{\n"
                "\tif ((unsigned int)cb_type >= IPA_SMMU_CB_MAX)\n"
                "\t\treturn NULL;\n"
                "\treturn &smmu_cb[cb_type];\n"
                "}\n",
            ),
            (
                "\tcmd_pyld = ipahal_construct_imm_cmd(\n"
                "\t\tIPA_IMM_CMD_DMA_SHARED_MEM, &cmd, false);\n"
                "\tif (!cmd_pyld) {\n"
                "\t\tIPAERR(\"failed to construct dma_shared_mem imm cmd\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\tcmd_pyld = ipahal_construct_imm_cmd(\n"
                "\t\tIPA_IMM_CMD_DMA_SHARED_MEM, &cmd, false);\n"
                "\tif (!cmd_pyld) {\n"
                "\t\tIPAERR(\"failed to construct dma_shared_mem imm cmd\\n\");\n"
                "\t\tdma_free_coherent(ipa3_ctx->pdev, mem.size, mem.base,\n"
                "\t\t\tmem.phys_base);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\tif (!ipa3_ctx->uc_ctx.uc_loaded) {\n"
                "\t\tIPAERR(\"uC is not loaded. Skipping\\n\");\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (!ipa3_ctx->uc_ctx.uc_loaded) {\n"
                "\t\tIPAERR(\"uC is not loaded. Skipping\\n\");\n"
                "\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tmem.base = dma_alloc_coherent(ipa3_ctx->pdev, mem.size, &mem.phys_base,\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!mem.base) {\n"
                "\t\tIPAERR(\"fail to alloc DMA buff of size %d\\n\", mem.size);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tdma_cmd.is_read = false;\n"
                "\tdma_cmd.skip_pipeline_clear = false;\n"
                "\tdma_cmd.pipeline_clear_options = IPAHAL_HPS_CLEAR;\n"
                "\tdma_cmd.system_addr = mem.phys_base;\n"
                "\tdma_cmd.local_addr = ipa3_ctx->smem_restricted_bytes +\n"
                "\t\tIPA_MEM_PART(modem_hdr_proc_ctx_ofst);\n"
                "\tdma_cmd.size = mem.size;\n"
                "\tcmd_pyld[num_cmds] = ipahal_construct_imm_cmd(\n"
                "\t\tIPA_IMM_CMD_DMA_SHARED_MEM, &dma_cmd, false);\n"
                "\tif (!cmd_pyld[num_cmds]) {\n"
                "\t\tIPAERR(\"fail to construct dma_shared_mem imm\\n\");\n"
                "\t\tdma_free_coherent(ipa3_ctx->pdev,\n"
                "\t\t\tmem.size, mem.base,\n"
                "\t\t\tmem.phys_base);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\tmem.base = dma_alloc_coherent(ipa3_ctx->pdev, mem.size, &mem.phys_base,\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!mem.base) {\n"
                "\t\tIPAERR(\"fail to alloc DMA buff of size %d\\n\", mem.size);\n"
                "\t\twhile (num_cmds > 0)\n"
                "\t\t\tipahal_destroy_imm_cmd(cmd_pyld[--num_cmds]);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tdma_cmd.is_read = false;\n"
                "\tdma_cmd.skip_pipeline_clear = false;\n"
                "\tdma_cmd.pipeline_clear_options = IPAHAL_HPS_CLEAR;\n"
                "\tdma_cmd.system_addr = mem.phys_base;\n"
                "\tdma_cmd.local_addr = ipa3_ctx->smem_restricted_bytes +\n"
                "\t\tIPA_MEM_PART(modem_hdr_proc_ctx_ofst);\n"
                "\tdma_cmd.size = mem.size;\n"
                "\tcmd_pyld[num_cmds] = ipahal_construct_imm_cmd(\n"
                "\t\tIPA_IMM_CMD_DMA_SHARED_MEM, &dma_cmd, false);\n"
                "\tif (!cmd_pyld[num_cmds]) {\n"
                "\t\tIPAERR(\"fail to construct dma_shared_mem imm\\n\");\n"
                "\t\tdma_free_coherent(ipa3_ctx->pdev,\n"
                "\t\t\tmem.size, mem.base,\n"
                "\t\t\tmem.phys_base);\n"
                "\t\twhile (num_cmds > 0)\n"
                "\t\t\tipahal_destroy_imm_cmd(cmd_pyld[--num_cmds]);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\tcase IPA_IOC_ALLOC_NAT_MEM32:\n"
                "\t\tmemset(&nat_mem32, 0, sizeof(nat_mem32));\n"
                "\t\tmemset(&nat_mem, 0, sizeof(nat_mem));\n"
                "\t\tif (copy_from_user(&nat_mem32, (const void __user *)arg,\n"
                "\t\t\tsizeof(struct ipa3_ioc_nat_alloc_mem32)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\tmemcpy(nat_mem.dev_name, nat_mem32.dev_name,\n"
                "\t\t\t\tIPA_RESOURCE_NAME_MAX);\n"
                "\t\tnat_mem.size = (size_t)nat_mem32.size;\n"
                "\t\tnat_mem.offset = (off_t)nat_mem32.offset;\n"
                "\n"
                "\t\t/* null terminate the string */\n"
                "\t\tnat_mem.dev_name[IPA_RESOURCE_NAME_MAX - 1] = '\\0';\n"
                "\n"
                "\t\tretval = ipa3_allocate_nat_device(&nat_mem);\n"
                "\t\tif (retval)\n"
                "\t\t\treturn retval;\n"
                "\t\tnat_mem32.offset = (compat_off_t)nat_mem.offset;\n"
                "\t\tif (copy_to_user((void __user *)arg, &nat_mem32,\n"
                "\t\t\tsizeof(struct ipa3_ioc_nat_alloc_mem32)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\treturn 0;\n",
                "\tcase IPA_IOC_ALLOC_NAT_MEM32:\n"
                "\t\tif (!ipa3_is_ready())\n"
                "\t\t\treturn -EAGAIN;\n"
                "\t\tmemset(&nat_mem32, 0, sizeof(nat_mem32));\n"
                "\t\tmemset(&nat_mem, 0, sizeof(nat_mem));\n"
                "\t\tif (copy_from_user(&nat_mem32, (const void __user *)arg,\n"
                "\t\t\tsizeof(struct ipa3_ioc_nat_alloc_mem32)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\tmemcpy(nat_mem.dev_name, nat_mem32.dev_name,\n"
                "\t\t\t\tIPA_RESOURCE_NAME_MAX);\n"
                "\t\tnat_mem.size = (size_t)nat_mem32.size;\n"
                "\t\tnat_mem.offset = (off_t)nat_mem32.offset;\n"
                "\n"
                "\t\t/* null terminate the string */\n"
                "\t\tnat_mem.dev_name[IPA_RESOURCE_NAME_MAX - 1] = '\\0';\n"
                "\n"
                "\t\tIPA_ACTIVE_CLIENTS_INC_SIMPLE();\n"
                "\t\tretval = ipa3_allocate_nat_device(&nat_mem);\n"
                "\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\tif (retval)\n"
                "\t\t\treturn retval;\n"
                "\t\tnat_mem32.offset = (compat_off_t)nat_mem.offset;\n"
                "\t\tif (copy_to_user((void __user *)arg, &nat_mem32,\n"
                "\t\t\tsizeof(struct ipa3_ioc_nat_alloc_mem32)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\treturn 0;\n",
            ),
            (
                "void ipa3_suspend_handler(enum ipa_irq_type interrupt,\n"
                "\t\t\t\tvoid *private_data,\n"
                "\t\t\t\tvoid *interrupt_data)\n"
                "{\n"
                "\tu32 suspend_data =\n"
                "\t\t((struct ipa_tx_suspend_irq_data *)interrupt_data)->endpoints;\n"
                "\tu32 bmsk = 1;\n"
                "\tu32 i = 0;\n"
                "\tint res;\n"
                "\tstruct ipa_ep_cfg_holb holb_cfg;\n"
                "\tu32 pipe_bitmask = 0;\n",
                "void ipa3_suspend_handler(enum ipa_irq_type interrupt,\n"
                "\t\t\t\tvoid *private_data,\n"
                "\t\t\t\tvoid *interrupt_data)\n"
                "{\n"
                "\tu32 suspend_data;\n"
                "\tu32 bmsk = 1;\n"
                "\tu32 i = 0;\n"
                "\tint res;\n"
                "\tstruct ipa_ep_cfg_holb holb_cfg;\n"
                "\tu32 pipe_bitmask = 0;\n"
                "\n"
                "\tif (!interrupt_data)\n"
                "\t\treturn;\n"
                "\tsuspend_data =\n"
                "\t\t((struct ipa_tx_suspend_irq_data *)interrupt_data)->endpoints;\n",
            ),
            (
                "\tif (IS_ERR(ipa3_ctx->smp2p_info.smem_state)) {\n"
                "\t\tIPAERR(\"fail to get smp2p clk resp bit %ld\\n\",\n"
                "\t\t\tPTR_ERR(ipa3_ctx->smp2p_info.smem_state));\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (IS_ERR_OR_NULL(ipa3_ctx->smp2p_info.smem_state)) {\n"
                "\t\tIPAERR(\"fail to get smp2p clk resp bit %ld\\n\",\n"
                "\t\t\tPTR_ERR(ipa3_ctx->smp2p_info.smem_state));\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tif (ipa3_ctx != NULL)\n"
                "\t{\n"
                "\t\tif (ipa3_ctx->is_device_crashed)\n"
                "\t\t\treturn NOTIFY_DONE;\n"
                "\t\tipa3_ctx->is_device_crashed = true;\n"
                "\t}\n",
                "\tif (!ipa3_ctx)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tif (ipa3_ctx->is_device_crashed)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tipa3_ctx->is_device_crashed = true;\n",
            ),
            (
                "static inline void ipa3_register_to_fmwk(void)\n"
                "{\n"
                "\tstruct ipa_core_data data;\n",
                "static inline void ipa3_register_to_fmwk(void)\n"
                "{\n"
                "\tstruct ipa_core_data data = { 0 };\n",
            ),
            (
                "fail_register_device:\n"
                "\tipa3_destroy_flt_tbl_idrs();\n"
                "fail_init_interrupts:\n"
                "\t ipa3_remove_interrupt_handler(IPA_TX_SUSPEND_IRQ);\n"
                "\t ipa3_interrupts_destroy(ipa3_res.ipa_irq, &ipa3_ctx->master_pdev->dev);\n"
                "fail_allok_pkt_init:\n"
                "\tipa3_nat_ipv6ct_destroy_devices();\n"
                "fail_nat_ipv6ct_init_dev:\n"
                "\tipa3_free_coal_close_frame();\n"
                "fail_coal_frame:\n"
                "\tipa3_free_dma_task_for_gsi();\n"
                "fail_dma_task:\n"
                "fail_init_hw:\n"
                "\tipahal_destroy();\n"
                "fail_ipahal:\n"
                "\tipa3_proxy_clk_unvote();\n",
                "fail_register_device:\n"
                "\tipa3_remove_interrupt_handler(IPA_TX_SUSPEND_IRQ);\n"
                "\tipa3_interrupts_destroy(ipa3_res.ipa_irq, &ipa3_ctx->master_pdev->dev);\n"
                "fail_init_interrupts:\n"
                "\tipa3_destroy_flt_tbl_idrs();\n"
                "fail_allok_pkt_init:\n"
                "\tipa3_nat_ipv6ct_destroy_devices();\n"
                "fail_nat_ipv6ct_init_dev:\n"
                "\tipa3_free_coal_close_frame();\n"
                "fail_coal_frame:\n"
                "\tipa3_free_dma_task_for_gsi();\n"
                "fail_dma_task:\n"
                "fail_init_hw:\n"
                "\tipahal_destroy();\n"
                "fail_ipahal:\n"
                "\tif (ipa3_ctx->ipa_hw_type != IPA_HW_v4_0)\n"
                "\t\tipa3_proxy_clk_unvote();\n",
            ),
            (
                "\t\tif (result) {\n"
                "\t\t\tIPAERR(\"IPA uC loading process has failed result=%d\\n\",\n"
                "\t\t\t\tresult);\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
                "\t\tif (result) {\n"
                "\t\t\tIPAERR(\"IPA uC loading process has failed result=%d\\n\",\n"
                "\t\t\t\tresult);\n"
                "\t\t\tipa3_proxy_clk_unvote();\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
            ),
            (
                "\tipa3_ctx->cdev.class = class_create(THIS_MODULE, DRV_NAME);\n"
                "\n"
                "\tresult = alloc_chrdev_region(&ipa3_ctx->cdev.dev_num, 0, 1, DRV_NAME);\n",
                "\tipa3_ctx->cdev.class = class_create(THIS_MODULE, DRV_NAME);\n"
                "\tif (IS_ERR(ipa3_ctx->cdev.class)) {\n"
                "\t\tIPAERR(\"class_create err\\n\");\n"
                "\t\tresult = PTR_ERR(ipa3_ctx->cdev.class);\n"
                "\t\tipa3_ctx->cdev.class = NULL;\n"
                "\t\tgoto fail_alloc_chrdev_region;\n"
                "\t}\n"
                "\n"
                "\tresult = alloc_chrdev_region(&ipa3_ctx->cdev.dev_num, 0, 1, DRV_NAME);\n",
            ),
            (
                "fail_w_source_register:\n"
                "\tdevice_destroy(ipa3_ctx->cdev.class, ipa3_ctx->cdev.dev_num);\n"
                "fail_ipa_pm_init:\n"
                "\twakeup_source_unregister(ipa3_ctx->w_lock);\n"
                "\tipa3_ctx->w_lock = NULL;\n"
                "fail_device_create:\n"
                "\tunregister_chrdev_region(ipa3_ctx->cdev.dev_num, 1);\n"
                "fail_alloc_chrdev_region:\n",
                "fail_ipa_pm_init:\n"
                "\twakeup_source_unregister(ipa3_ctx->w_lock);\n"
                "\tipa3_ctx->w_lock = NULL;\n"
                "fail_w_source_register:\n"
                "\tdevice_destroy(ipa3_ctx->cdev.class, ipa3_ctx->cdev.dev_num);\n"
                "fail_device_create:\n"
                "\tunregister_chrdev_region(ipa3_ctx->cdev.dev_num, 1);\n"
                "fail_alloc_chrdev_region:\n"
                "\tif (!IS_ERR_OR_NULL(ipa3_ctx->cdev.class)) {\n"
                "\t\tclass_destroy(ipa3_ctx->cdev.class);\n"
                "\t\tipa3_ctx->cdev.class = NULL;\n"
                "\t}\n",
            ),
            (
                "fail_bus_reg:\n"
                "\tfor (i = 0; i < ipa3_ctx->icc_num_paths; i++)\n"
                "\t\tif (ipa3_ctx->ctrl->icc_path[i]) {\n"
                "\t\t\ticc_put(ipa3_ctx->ctrl->icc_path[i]);\n"
                "\t\t\tipa3_ctx->ctrl->icc_path[i] = NULL;\n"
                "\t\t}\n",
                "fail_bus_reg:\n"
                "\tfor (i = 0; i < ipa3_ctx->icc_num_paths; i++)\n"
                "\t\tif (!IS_ERR_OR_NULL(ipa3_ctx->ctrl->icc_path[i])) {\n"
                "\t\t\ticc_put(ipa3_ctx->ctrl->icc_path[i]);\n"
                "\t\t\tipa3_ctx->ctrl->icc_path[i] = NULL;\n"
                "\t\t}\n",
            ),
            (
                "\tif (ipa3_ctx->logbuf) {\n"
                "\t\tipc_log_context_destroy(ipa3_ctx->logbuf);\n"
                "\t\tipa3_ctx->logbuf = NULL;\n"
                "\t}\n"
                "fail_uc_file_alloc:\n",
                "\tif (ipa3_ctx->logbuf_clk) {\n"
                "\t\tipc_log_context_destroy(ipa3_ctx->logbuf_clk);\n"
                "\t\tipa3_ctx->logbuf_clk = NULL;\n"
                "\t}\n"
                "\tif (ipa3_ctx->logbuf) {\n"
                "\t\tipc_log_context_destroy(ipa3_ctx->logbuf);\n"
                "\t\tipa3_ctx->logbuf = NULL;\n"
                "\t}\n"
                "\tkfree(ipa3_ctx->uc_fw_file_name);\n"
                "\tipa3_ctx->uc_fw_file_name = NULL;\n"
                "fail_uc_file_alloc:\n",
            ),
            (
                "\t/* No vote is ignored */\n"
                "\tipa_drv_res->pm_init.threshold_size =\n"
                "\t\tipa_drv_res->icc_num_cases - 2;\n"
                "\tif (result || ipa_drv_res->pm_init.threshold_size >\n"
                "\t\tIPA_PM_THRESHOLD_MAX) {\n",
                "\tif (result || ipa_drv_res->icc_num_cases < 2) {\n"
                "\t\tIPAERR(\"invalid qcom,interconnect,num-cases %u\\n\",\n"
                "\t\t\tipa_drv_res->icc_num_cases);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\t/* No vote is ignored */\n"
                "\tipa_drv_res->pm_init.threshold_size =\n"
                "\t\tipa_drv_res->icc_num_cases - 2;\n"
                "\tif (ipa_drv_res->pm_init.threshold_size < 0 ||\n"
                "\t    ipa_drv_res->pm_init.threshold_size > IPA_PM_THRESHOLD_MAX) {\n",
            ),
            (
                "\tIPADBG(\"Enter...\\n\");\n"
                "\tif (!of_device_is_compatible(dev->of_node,\"qcom,ipa\"))\n"
                "\t\treturn 0;\n"
                "\t/* In case there is a tx/rx handler in polling mode fail to suspend */\n"
                "\tfor (i = 0; i < ipa3_ctx->ipa_num_pipes; i++) {\n",
                "\tIPADBG(\"Enter...\\n\");\n"
                "\tif (!ipa3_ctx || !of_device_is_compatible(dev->of_node,\"qcom,ipa\"))\n"
                "\t\treturn 0;\n"
                "\t/* In case there is a tx/rx handler in polling mode fail to suspend */\n"
                "\tfor (i = 0; i < ipa3_ctx->ipa_num_pipes; i++) {\n",
            ),
            (
                "\tIPADBG(\"Enter\\n\");\n"
                "\n"
                "\tif (!of_device_is_compatible(dev->of_node,\"qcom,ipa\"))\n"
                "\t\treturn 0;\n"
                "\t/* In case there is a tx/rx handler in polling mode fail to suspend */\n"
                "\tfor (i = 0; i < ipa3_ctx->ipa_num_pipes; i++) {\n",
                "\tIPADBG(\"Enter\\n\");\n"
                "\n"
                "\tif (!ipa3_ctx || !of_device_is_compatible(dev->of_node,\"qcom,ipa\"))\n"
                "\t\treturn 0;\n"
                "\t/* In case there is a tx/rx handler in polling mode fail to suspend */\n"
                "\tfor (i = 0; i < ipa3_ctx->ipa_num_pipes; i++) {\n",
            ),
            (
                "\t/* make sure no overlapping */\n"
                "\tif (domain == ipa3_get_smmu_domain()) {\n",
                "\tif (!domain)\n"
                "\t\treturn -EINVAL;\n"
                "\t/* make sure no overlapping */\n"
                "\tif (domain == ipa3_get_smmu_domain()) {\n",
            ),
        ],
    )

    # =========================================================================
    # 10. IPA Client (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_client.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_client.c",
        "/* COS17_R4_IPA_CLIENT_FIX */",
        "ipa_client.c fix OOB clnt_hdl, SMMU unwind, active-client leak, stop_in_proc uninit, NULL stats",
        [
            (
                "int ipa3_enable_data_path(u32 clnt_hdl)\n"
                "{\n"
                "\tstruct ipa3_ep_context *ep = &ipa3_ctx->ep[clnt_hdl];\n"
                "\tstruct ipa_ep_cfg_holb holb_cfg;\n"
                "\tstruct ipa_ep_cfg_ctrl ep_cfg_ctrl;\n"
                "\tint res = 0;\n"
                "\tstruct ipahal_reg_endp_init_rsrc_grp rsrc_grp;\n",
                "int ipa3_enable_data_path(u32 clnt_hdl)\n"
                "{\n"
                "\tstruct ipa3_ep_context *ep;\n"
                "\tstruct ipa_ep_cfg_holb holb_cfg;\n"
                "\tstruct ipa_ep_cfg_ctrl ep_cfg_ctrl;\n"
                "\tint res = 0;\n"
                "\tstruct ipahal_reg_endp_init_rsrc_grp rsrc_grp;\n"
                "\n"
                "\tif (clnt_hdl >= IPA3_MAX_NUM_PIPES) /* COS17_R4_IPA_CLIENT_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\tep = &ipa3_ctx->ep[clnt_hdl];\n",
            ),
            (
                "int ipa3_disable_data_path(u32 clnt_hdl)\n"
                "{\n"
                "\tstruct ipa3_ep_context *ep = &ipa3_ctx->ep[clnt_hdl];\n"
                "\tstruct ipa_ep_cfg_holb holb_cfg;\n"
                "\tstruct ipa_ep_cfg_ctrl ep_cfg_ctrl;\n"
                "\tstruct ipa_ep_cfg_aggr ep_aggr;\n"
                "\tint res = 0;\n",
                "int ipa3_disable_data_path(u32 clnt_hdl)\n"
                "{\n"
                "\tstruct ipa3_ep_context *ep;\n"
                "\tstruct ipa_ep_cfg_holb holb_cfg;\n"
                "\tstruct ipa_ep_cfg_ctrl ep_cfg_ctrl;\n"
                "\tstruct ipa_ep_cfg_aggr ep_aggr;\n"
                "\tint res = 0;\n"
                "\n"
                "\tif (clnt_hdl >= IPA3_MAX_NUM_PIPES)\n"
                "\t\treturn -EINVAL;\n"
                "\tep = &ipa3_ctx->ep[clnt_hdl];\n",
            ),
            (
                "\t\t\t\tif (res) {\n"
                "\t\t\t\t\tIPAERR(\"Fail to map pa=%pa\\n\", &phys);\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\t}\n",
                "\t\t\t\tif (res) {\n"
                "\t\t\t\t\tunsigned long unmap_va = rounddown(iova, PAGE_SIZE);\n"
                "\t\t\t\t\tstruct scatterlist *usg;\n"
                "\t\t\t\t\tint j;\n"
                "\t\t\t\t\tIPAERR(\"Fail to map pa=%pa\\n\", &phys);\n"
                "\t\t\t\t\tfor_each_sg(sgt->sgl, usg, count, j) {\n"
                "\t\t\t\t\t\tsize_t ulen = PAGE_ALIGN(usg->offset + usg->length);\n"
                "\t\t\t\t\t\tiommu_unmap(smmu_domain, unmap_va, ulen);\n"
                "\t\t\t\t\t\tunmap_va += ulen;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\t}\n",
            ),
            (
                "\t\tif (ipa_ep_idx >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t\t\tipa3_ctx->ep[ipa_ep_idx].valid == 0) {\n"
                "\t\t\tIPAERR(\"bad parm.\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tresult = ipa3_cfg_ep_cfg(ipa_ep_idx, &params->ipa_ep_cfg.cfg);\n"
                "\t\tif (result) {\n"
                "\t\t\tIPAERR(\"fail to configure QMB.\\n\");\n"
                "\t\t\treturn result;\n"
                "\t\t}\n",
                "\t\tif (ipa_ep_idx >= ipa3_ctx->ipa_num_pipes ||\n"
                "\t\t\tipa3_ctx->ep[ipa_ep_idx].valid == 0) {\n"
                "\t\t\tIPAERR(\"bad parm.\\n\");\n"
                "\t\t\tresult = -EINVAL;\n"
                "\t\t\tgoto ipa_cfg_ep_fail;\n"
                "\t\t}\n"
                "\t\tresult = ipa3_cfg_ep_cfg(ipa_ep_idx, &params->ipa_ep_cfg.cfg);\n"
                "\t\tif (result) {\n"
                "\t\t\tIPAERR(\"fail to configure QMB.\\n\");\n"
                "\t\t\tgoto ipa_cfg_ep_fail;\n"
                "\t\t}\n",
            ),
            (
                "\tif (gsi_res != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"Error writing device scratch: %d\\n\", gsi_res);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\tif (gsi_res != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"Error writing device scratch: %d\\n\", gsi_res);\n"
                "\t\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "int ipa3_get_usb_gsi_stats(struct ipa_uc_dbg_ring_stats *stats)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tif (!ipa3_ctx->usb_ctx.dbg_stats.uc_dbg_stats_mmio) {\n",
                "int ipa3_get_usb_gsi_stats(struct ipa_uc_dbg_ring_stats *stats)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tif (!stats || !ipa3_ctx->usb_ctx.dbg_stats.uc_dbg_stats_mmio) {\n",
            ),
            (
                "\tgsi_res = gsi_start_channel(ep->gsi_chan_hdl);\n"
                "\tif (gsi_res != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"Error starting channel: %d\\n\", gsi_res);\n"
                "\t\tgoto write_chan_scratch_fail;\n"
                "\t}\n",
                "\tgsi_res = gsi_start_channel(ep->gsi_chan_hdl);\n"
                "\tif (gsi_res != GSI_STATUS_SUCCESS) {\n"
                "\t\tIPAERR(\"Error starting channel: %d\\n\", gsi_res);\n"
                "\t\tresult = -EFAULT;\n"
                "\t\tgoto write_chan_scratch_fail;\n"
                "\t}\n",
            ),
            (
                "\tbool stop_in_proc;\n"
                "\tstruct ipa3_ep_context *ep;\n",
                "\tbool stop_in_proc = true;\n"
                "\tstruct ipa3_ep_context *ep;\n",
            ),
            (
                "\t/* Remove delay only if stop channel success*/\n"
                "\tif (remove_delay && ep->ep_delay_set == true && !stop_in_proc) {\n"
                "\t\tmemset(&ep_cfg_ctrl, 0, sizeof(struct ipa_ep_cfg_ctrl));\n"
                "\t\tep_cfg_ctrl.ipa_ep_delay = false;\n"
                "\t\tresult = ipa3_cfg_ep_ctrl(clnt_hdl,\n"
                "\t\t\t&ep_cfg_ctrl);\n"
                "\t\tif (result) {\n"
                "\t\t\tIPAERR\n"
                "\t\t\t(\"client (ep: %d) failed to remove delay result=%d\\n\",\n"
                "\t\t\t\tclnt_hdl, result);\n"
                "\t\t} else {\n",
                "\t/* Remove delay only if stop channel success*/\n"
                "\tif (remove_delay && ep->ep_delay_set == true && !stop_in_proc) {\n"
                "\t\tint delay_res;\n"
                "\t\tmemset(&ep_cfg_ctrl, 0, sizeof(struct ipa_ep_cfg_ctrl));\n"
                "\t\tep_cfg_ctrl.ipa_ep_delay = false;\n"
                "\t\tdelay_res = ipa3_cfg_ep_ctrl(clnt_hdl,\n"
                "\t\t\t&ep_cfg_ctrl);\n"
                "\t\tif (delay_res) {\n"
                "\t\t\tIPAERR\n"
                "\t\t\t(\"client (ep: %d) failed to remove delay result=%d\\n\",\n"
                "\t\t\t\tclnt_hdl, delay_res);\n"
                "\t\t} else {\n",
            ),
            (
                "exit:\n"
                "\tif (remove_delay && ep->ep_delay_set == true && !stop_in_proc) {\n"
                "\t\tmemset(&ep_cfg_ctrl, 0, sizeof(struct ipa_ep_cfg_ctrl));\n"
                "\t\tep_cfg_ctrl.ipa_ep_delay = false;\n"
                "\t\tresult = ipa3_cfg_ep_ctrl(clnt_hdl,\n"
                "\t\t\t&ep_cfg_ctrl);\n"
                "\t\tif (result) {\n"
                "\t\t\tIPAERR\n"
                "\t\t\t(\"client (ep: %d) failed to remove delay result=%d\\n\",\n"
                "\t\t\t\tclnt_hdl, result);\n"
                "\t\t} else {\n",
                "exit:\n"
                "\tif (remove_delay && ep->ep_delay_set == true && !stop_in_proc) {\n"
                "\t\tint delay_res;\n"
                "\t\tmemset(&ep_cfg_ctrl, 0, sizeof(struct ipa_ep_cfg_ctrl));\n"
                "\t\tep_cfg_ctrl.ipa_ep_delay = false;\n"
                "\t\tdelay_res = ipa3_cfg_ep_ctrl(clnt_hdl,\n"
                "\t\t\t&ep_cfg_ctrl);\n"
                "\t\tif (delay_res) {\n"
                "\t\t\tIPAERR\n"
                "\t\t\t(\"client (ep: %d) failed to remove delay result=%d\\n\",\n"
                "\t\t\t\tclnt_hdl, delay_res);\n"
                "\t\t} else {\n",
            ),
            (
                "\t/* Stop DL channel */\n"
                "\tresult = ipa3_stop_gsi_channel(dl_clnt_hdl);\n"
                "\tif (result) {\n"
                "\t\tIPAERR(\"Error stopping DL/DPL channel: %d\\n\", result);\n"
                "\t\tresult = -EFAULT;\n"
                "\t\tgoto unsuspend_dl_and_exit;\n"
                "\t}\n",
                "\t/* Stop DL channel */\n"
                "\tresult = ipa3_stop_gsi_channel(dl_clnt_hdl);\n"
                "\tif (result) {\n"
                "\t\tIPAERR(\"Error stopping DL/DPL channel: %d\\n\", result);\n"
                "\t\tif (IPA_CLIENT_IS_CONS(dl_ep->client) && !is_dpl) {\n"
                "\t\t\tmemset(&holb_cfg, 0, sizeof(holb_cfg));\n"
                "\t\t\tholb_cfg.en = IPA_HOLB_TMR_DIS;\n"
                "\t\t\tipa3_cfg_ep_holb(dl_clnt_hdl, &holb_cfg);\n"
                "\t\t}\n"
                "\t\tresult = -EFAULT;\n"
                "\t\tgoto unsuspend_dl_and_exit;\n"
                "\t}\n",
            ),
            (
                "int ipa3_get_aqc_gsi_stats(struct ipa_uc_dbg_ring_stats *stats)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tif (!ipa3_ctx->aqc_ctx.dbg_stats.uc_dbg_stats_mmio) {\n",
                "int ipa3_get_aqc_gsi_stats(struct ipa_uc_dbg_ring_stats *stats)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tif (!stats || !ipa3_ctx->aqc_ctx.dbg_stats.uc_dbg_stats_mmio) {\n",
            ),
        ],
    )

    # =========================================================================
    # 11. IPA DebugFS (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_debugfs.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_debugfs.c",
        "/* COS17_R4_IPA_DEBUGFS_FIX */",
        "ipa_debugfs.c fix format stray comma, dbg_buff OOB, ubuf advance, NULL offset_entry, IS_ERR_OR_NULL",
        [
            (
                "\t\tsize += ret;\n"
                "\t\tubuf += nbytes;\n"
                "\t\tcount -= nbytes;\n",
                "\t\tsize += ret; /* COS17_R4_IPA_DEBUGFS_FIX */\n"
                "\t\tubuf += ret;\n"
                "\t\tcount -= ret;\n"
                "\t\tif (!count)\n"
                "\t\t\tbreak;\n",
            ),
            (
                "\t\t\tentry->is_partial,\n"
                "\t\t\tipa3_hdr_l2_type_name[entry->type]);\n"
                "\n"
                "\t\tif (entry->is_hdr_proc_ctx) {\n"
                "\t\t\tnbytes += scnprintf(\n"
                "\t\t\t\tdbg_buff + nbytes,\n"
                "\t\t\t\tIPA_MAX_MSG_LEN - nbytes,\n"
                "\t\t\t\t\"phys_base=0x%pa \",\n"
                "\t\t\t\t&entry->phys_base);\n"
                "\t\t} else {\n"
                "\t\t\tnbytes += scnprintf(\n"
                "\t\t\t\tdbg_buff + nbytes,\n"
                "\t\t\t\tIPA_MAX_MSG_LEN - nbytes,\n"
                "\t\t\t\t\"ofst=%u \",\n"
                "\t\t\t\tentry->offset_entry->offset >> 2);\n"
                "\t\t}\n"
                "\t\tfor (i = 0; i < entry->hdr_len; i++) {\n"
                "\t\t\tscnprintf(dbg_buff + nbytes + i * 2,\n"
                "\t\t\t\t  IPA_MAX_MSG_LEN - nbytes - i * 2,\n"
                "\t\t\t\t  \"%02x\", entry->hdr[i]);\n"
                "\t\t}\n"
                "\t\tscnprintf(dbg_buff + nbytes + entry->hdr_len * 2,\n"
                "\t\t\t  IPA_MAX_MSG_LEN - nbytes - entry->hdr_len * 2,\n"
                "\t\t\t  \"\\n\");\n",
                "\t\t\tentry->is_partial,\n"
                "\t\t\t((unsigned int)entry->type < IPA_HDR_L2_MAX) ?\n"
                "\t\t\tipa3_hdr_l2_type_name[entry->type] : \"INVALID\");\n"
                "\n"
                "\t\tif (entry->is_hdr_proc_ctx) {\n"
                "\t\t\tnbytes += scnprintf(\n"
                "\t\t\t\tdbg_buff + nbytes,\n"
                "\t\t\t\tIPA_MAX_MSG_LEN - nbytes,\n"
                "\t\t\t\t\"phys_base=0x%pa \",\n"
                "\t\t\t\t&entry->phys_base);\n"
                "\t\t} else if (entry->offset_entry) {\n"
                "\t\t\tnbytes += scnprintf(\n"
                "\t\t\t\tdbg_buff + nbytes,\n"
                "\t\t\t\tIPA_MAX_MSG_LEN - nbytes,\n"
                "\t\t\t\t\"ofst=%u \",\n"
                "\t\t\t\tentry->offset_entry->offset >> 2);\n"
                "\t\t}\n"
                "\t\tfor (i = 0; i < entry->hdr_len && nbytes < IPA_MAX_MSG_LEN; i++) {\n"
                "\t\t\tnbytes += scnprintf(dbg_buff + nbytes,\n"
                "\t\t\t\t  IPA_MAX_MSG_LEN - nbytes,\n"
                "\t\t\t\t  \"%02x\", entry->hdr[i]);\n"
                "\t\t}\n"
                "\t\tif (nbytes < IPA_MAX_MSG_LEN)\n"
                "\t\t\tnbytes += scnprintf(dbg_buff + nbytes,\n"
                "\t\t\t\t  IPA_MAX_MSG_LEN - nbytes, \"\\n\");\n",
            ),
            (
                "\t\t\t} else {\n"
                "\t\t\t\tif (entry->hdr)\n"
                "\t\t\t\t\tofst = entry->hdr->offset_entry->offset;\n",
                "\t\t\t} else {\n"
                "\t\t\t\tif (entry->hdr && entry->hdr->offset_entry)\n"
                "\t\t\t\t\tofst = entry->hdr->offset_entry->offset;\n",
            ),
            (
                "\tlist_for_each_entry(entry, &tbl->head_proc_ctx_entry_list, link) {\n"
                "\t\tofst_words = (entry->offset_entry->offset +\n"
                "\t\t\tipa3_ctx->hdr_proc_ctx_tbl.start_offset)\n"
                "\t\t\t>> 5;\n"
                "\t\tif (entry->hdr->is_hdr_proc_ctx) {\n",
                "\tlist_for_each_entry(entry, &tbl->head_proc_ctx_entry_list, link) {\n"
                "\t\tif (!entry->offset_entry || !entry->hdr)\n"
                "\t\t\tcontinue;\n"
                "\t\tofst_words = (entry->offset_entry->offset +\n"
                "\t\t\tipa3_ctx->hdr_proc_ctx_tbl.start_offset)\n"
                "\t\t\t>> 5;\n"
                "\t\tif (entry->hdr->is_hdr_proc_ctx) {\n",
            ),
            (
                "\t\t\tnbytes += scnprintf(dbg_buff + nbytes,\n"
                "\t\t\t\tIPA_MAX_MSG_LEN - nbytes,\n"
                "\t\t\t\t\"hdr[words]:%u\\n\",\n"
                "\t\t\t\tentry->hdr->offset_entry->offset >> 2);\n",
                "\t\t\tnbytes += scnprintf(dbg_buff + nbytes,\n"
                "\t\t\t\tIPA_MAX_MSG_LEN - nbytes,\n"
                "\t\t\t\t\"hdr[words]:%u\\n\",\n"
                "\t\t\t\tentry->hdr->offset_entry ?\n"
                "\t\t\t\t(entry->hdr->offset_entry->offset >> 2) : 0);\n",
            ),
            (
                "\t\t\"rx_page_drop_cnt=%u\\n\"\n"
                "\t\t\"lower_order=%u\\n\",\n"
                "\t\t\"pipe_setup_fail_cnt=%u\\n\",\n",
                "\t\t\"rx_page_drop_cnt=%u\\n\"\n"
                "\t\t\"lower_order=%u\\n\"\n"
                "\t\t\"pipe_setup_fail_cnt=%u\\n\",\n",
            ),
            (
                "\t\tfor (i = 0; i < ipa3_ctx->page_poll_threshold; i++) {\n"
                "\t\t\tnbytes = scnprintf(dbg_buff + cnt, IPA_MAX_MSG_LEN,\n",
                "\t\tfor (i = 0; i < ipa3_ctx->page_poll_threshold && cnt < IPA_MAX_MSG_LEN; i++) {\n"
                "\t\t\tnbytes = scnprintf(dbg_buff + cnt, IPA_MAX_MSG_LEN - cnt,\n",
            ),
            (
                "void ipa3_debugfs_remove(void)\n"
                "{\n"
                "\tif (IS_ERR(dent)) {\n",
                "void ipa3_debugfs_remove(void)\n"
                "{\n"
                "\tif (IS_ERR_OR_NULL(dent)) {\n",
            ),
        ],
    )

    # =========================================================================
    # 12. IPA DMA (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_dma.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_dma.c",
        "/* COS17_R4_IPA_DMA_FIX */",
        "ipa_dma.c fix NULL dma_free_coherent, pending_cnt deadlock, cons_sys->len leak, NULL notify/debugfs",
        [
            (
                "fail_sync_prod:\n"
                "\tdma_free_coherent(ipa3_ctx->pdev, IPA_DMA_DUMMY_BUFF_SZ * 4,\n"
                "\t\tipa_dma_ctx_t->ipa_dma_dummy_src_sync.base,\n"
                "\t\tipa_dma_ctx_t->ipa_dma_dummy_src_sync.phys_base);\n",
                "fail_sync_prod:\n"
                "\tif (ipa_dma_ctx_t->ipa_dma_dummy_src_sync.base) /* COS17_R4_IPA_DMA_FIX */\n"
                "\t\tdma_free_coherent(ipa3_ctx->pdev, IPA_DMA_DUMMY_BUFF_SZ * 4,\n"
                "\t\t\tipa_dma_ctx_t->ipa_dma_dummy_src_sync.base,\n"
                "\t\t\tipa_dma_ctx_t->ipa_dma_dummy_src_sync.phys_base);\n",
            ),
            (
                "\tep_idx = ipa3_get_ep_mapping(IPA_CLIENT_MEMCPY_DMA_SYNC_CONS);\n"
                "\tif (-1 == ep_idx) {\n"
                "\t\tIPADMA_ERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\tIPA_CLIENT_MEMCPY_DMA_SYNC_CONS);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\tcons_sys = ipa3_ctx->ep[ep_idx].sys;\n"
                "\n"
                "\tep_idx = ipa3_get_ep_mapping(IPA_CLIENT_MEMCPY_DMA_SYNC_PROD);\n"
                "\tif (-1 == ep_idx) {\n"
                "\t\tIPADMA_ERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\tIPA_CLIENT_MEMCPY_DMA_SYNC_PROD);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\tep_idx = ipa3_get_ep_mapping(IPA_CLIENT_MEMCPY_DMA_SYNC_CONS);\n"
                "\tif (-1 == ep_idx) {\n"
                "\t\tIPADMA_ERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\tIPA_CLIENT_MEMCPY_DMA_SYNC_CONS);\n"
                "\t\tres = -EFAULT;\n"
                "\t\tgoto fail_mem_alloc;\n"
                "\t}\n"
                "\tcons_sys = ipa3_ctx->ep[ep_idx].sys;\n"
                "\n"
                "\tep_idx = ipa3_get_ep_mapping(IPA_CLIENT_MEMCPY_DMA_SYNC_PROD);\n"
                "\tif (-1 == ep_idx) {\n"
                "\t\tIPADMA_ERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\tIPA_CLIENT_MEMCPY_DMA_SYNC_PROD);\n"
                "\t\tres = -EFAULT;\n"
                "\t\tgoto fail_mem_alloc;\n"
                "\t}\n",
            ),
            (
                "\tep_idx = ipa3_get_ep_mapping(IPA_CLIENT_MEMCPY_DMA_ASYNC_CONS);\n"
                "\tif (-1 == ep_idx) {\n"
                "\t\tIPADMA_ERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\tIPA_CLIENT_MEMCPY_DMA_ASYNC_CONS);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\tcons_sys = ipa3_ctx->ep[ep_idx].sys;\n"
                "\n"
                "\tep_idx = ipa3_get_ep_mapping(IPA_CLIENT_MEMCPY_DMA_ASYNC_PROD);\n"
                "\tif (-1 == ep_idx) {\n"
                "\t\tIPADMA_ERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\tIPA_CLIENT_MEMCPY_DMA_ASYNC_PROD);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\tep_idx = ipa3_get_ep_mapping(IPA_CLIENT_MEMCPY_DMA_ASYNC_CONS);\n"
                "\tif (-1 == ep_idx) {\n"
                "\t\tIPADMA_ERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\tIPA_CLIENT_MEMCPY_DMA_ASYNC_CONS);\n"
                "\t\tres = -EFAULT;\n"
                "\t\tgoto fail_mem_alloc;\n"
                "\t}\n"
                "\tcons_sys = ipa3_ctx->ep[ep_idx].sys;\n"
                "\n"
                "\tep_idx = ipa3_get_ep_mapping(IPA_CLIENT_MEMCPY_DMA_ASYNC_PROD);\n"
                "\tif (-1 == ep_idx) {\n"
                "\t\tIPADMA_ERR(\"Client %u is not mapped\\n\",\n"
                "\t\t\tIPA_CLIENT_MEMCPY_DMA_ASYNC_PROD);\n"
                "\t\tres = -EFAULT;\n"
                "\t\tgoto fail_mem_alloc;\n"
                "\t}\n",
            ),
            (
                "fail_send:\n"
                "\tlist_del(&xfer_descr->link);\n"
                "\tspin_unlock_irqrestore(&ipa3_dma_ctx->async_lock, flags);\n",
                "fail_send:\n"
                "\tlist_del(&xfer_descr->link);\n"
                "\tif (cons_sys->len > 0)\n"
                "\t\tcons_sys->len--;\n"
                "\tspin_unlock_irqrestore(&ipa3_dma_ctx->async_lock, flags);\n",
            ),
            (
                "\tdma_free_coherent(ipa3_ctx->pdev, IPA_DMA_DUMMY_BUFF_SZ * 4,\n"
                "\t\tipa3_dma_ctx->ipa_dma_dummy_src_sync.base,\n"
                "\t\tipa3_dma_ctx->ipa_dma_dummy_src_sync.phys_base);\n",
                "\tif (ipa3_dma_ctx->ipa_dma_dummy_src_sync.base)\n"
                "\t\tdma_free_coherent(ipa3_ctx->pdev, IPA_DMA_DUMMY_BUFF_SZ * 4,\n"
                "\t\t\tipa3_dma_ctx->ipa_dma_dummy_src_sync.base,\n"
                "\t\t\tipa3_dma_ctx->ipa_dma_dummy_src_sync.phys_base);\n",
            ),
            (
                "\tsys = ipa3_ctx->ep[ep_idx].sys;\n"
                "\n"
                "\tspin_lock_irqsave(&ipa3_dma_ctx->async_lock, flags);\n"
                "\txfer_descr_expected = list_first_entry(&sys->head_desc_list,\n"
                "\t\t\t\t struct ipa3_dma_xfer_wrapper, link);\n",
                "\tsys = ipa3_ctx->ep[ep_idx].sys;\n"
                "\tif (!ipa3_dma_ctx || !sys)\n"
                "\t\treturn;\n"
                "\n"
                "\tspin_lock_irqsave(&ipa3_dma_ctx->async_lock, flags);\n"
                "\tif (list_empty(&sys->head_desc_list)) {\n"
                "\t\tspin_unlock_irqrestore(&ipa3_dma_ctx->async_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\txfer_descr_expected = list_first_entry(&sys->head_desc_list,\n"
                "\t\t\t\t struct ipa3_dma_xfer_wrapper, link);\n",
            ),
            (
                "\tswitch (in_num) {\n"
                "\tcase 0:\n"
                "\t\tif (ipa3_dma_work_pending())\n",
                "\tif (!ipa3_dma_ctx)\n"
                "\t\treturn -ENODEV;\n"
                "\tswitch (in_num) {\n"
                "\tcase 0:\n"
                "\t\tif (ipa3_dma_work_pending())\n",
            ),
        ],
    )

    # =========================================================================
    # 13. IPA Header (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_hdr.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_hdr.c",
        "/* COS17_R4_IPA_HDR_FIX */",
        "ipa_hdr.c fix del_hdr/reset_hdr NULL offset_entry/proc_ctx, uninit proc_ctx, non-NUL name log",
        [
            (
                "\t\tIPADBG_LOW(\"processing type %d ofst=%d\\n\",\n"
                "\t\t\tentry->type, entry->offset_entry->offset);\n",
                "\t\tif (!entry->offset_entry) /* COS17_R4_IPA_HDR_FIX */\n"
                "\t\t\tcontinue;\n"
                "\t\tIPADBG_LOW(\"processing type %d ofst=%d\\n\",\n"
                "\t\t\tentry->type, entry->offset_entry->offset);\n",
            ),
            (
                "\tif (entry->is_hdr_proc_ctx) {\n"
                "\t\tstruct ipa_hdr_proc_ctx_add proc_ctx;\n",
                "\tif (entry->is_hdr_proc_ctx) {\n"
                "\t\tstruct ipa_hdr_proc_ctx_add proc_ctx = { 0 };\n",
            ),
            (
                "\tif (by_user) {\n"
                "\t\tif (!strcmp(entry->name, IPA_LAN_RX_HDR_NAME)) {\n"
                "\t\t\tIPADBG(\"Trying to delete hdr %s offset=%u\\n\",\n"
                "\t\t\t\tentry->name, entry->offset_entry->offset);\n"
                "\t\t\tif (!entry->offset_entry->offset) {\n",
                "\tif (by_user) {\n"
                "\t\tif (!strcmp(entry->name, IPA_LAN_RX_HDR_NAME) &&\n"
                "\t\t    entry->offset_entry) {\n"
                "\t\t\tIPADBG(\"Trying to delete hdr %s offset=%u\\n\",\n"
                "\t\t\t\tentry->name, entry->offset_entry->offset);\n"
                "\t\t\tif (!entry->offset_entry->offset) {\n",
            ),
            (
                "\tif (entry->is_hdr_proc_ctx || entry->proc_ctx) {\n"
                "\t\tdma_unmap_single(ipa3_ctx->pdev,\n"
                "\t\t\tentry->phys_base,\n"
                "\t\t\tentry->hdr_len,\n"
                "\t\t\tDMA_TO_DEVICE);\n"
                "\t\t__ipa3_del_hdr_proc_ctx(entry->proc_ctx->id, false, false);\n"
                "\t}\n"
                "\t/* move the offset entry to appropriate free list */\n"
                "\tlist_move(&entry->offset_entry->link,\n"
                "\t\t&htbl->head_free_offset_list[entry->offset_entry->bin]);\n",
                "\tif (entry->is_hdr_proc_ctx) {\n"
                "\t\tdma_unmap_single(ipa3_ctx->pdev,\n"
                "\t\t\tentry->phys_base,\n"
                "\t\t\tentry->hdr_len,\n"
                "\t\t\tDMA_TO_DEVICE);\n"
                "\t\tif (entry->proc_ctx)\n"
                "\t\t\t__ipa3_del_hdr_proc_ctx(entry->proc_ctx->id, false, false);\n"
                "\t} else if (entry->offset_entry) {\n"
                "\t\t/* move the offset entry to appropriate free list */\n"
                "\t\tlist_move(&entry->offset_entry->link,\n"
                "\t\t\t&htbl->head_free_offset_list[entry->offset_entry->bin]);\n"
                "\t}\n",
            ),
            (
                "\t\tif (!strcmp(entry->name, IPA_LAN_RX_HDR_NAME)) {\n"
                "\t\t\tIPADBG(\"Trying to remove hdr %s offset=%u\\n\",\n"
                "\t\t\t\tentry->name, entry->offset_entry->offset);\n"
                "\t\t\tif (!entry->offset_entry->offset) {\n",
                "\t\tif (!strcmp(entry->name, IPA_LAN_RX_HDR_NAME) &&\n"
                "\t\t    entry->offset_entry) {\n"
                "\t\t\tIPADBG(\"Trying to remove hdr %s offset=%u\\n\",\n"
                "\t\t\t\tentry->name, entry->offset_entry->offset);\n"
                "\t\t\tif (!entry->offset_entry->offset) {\n",
            ),
            (
                "\t\t\tif (entry->is_hdr_proc_ctx) {\n"
                "\t\t\t\tdma_unmap_single(ipa3_ctx->pdev,\n"
                "\t\t\t\t\tentry->phys_base,\n"
                "\t\t\t\t\tentry->hdr_len,\n"
                "\t\t\t\t\tDMA_TO_DEVICE);\n"
                "\t\t\t\tentry->proc_ctx->hdr = NULL;\n"
                "\t\t\t\tentry->proc_ctx = NULL;\n"
                "\t\t\t} else {\n"
                "\t\t\t\t/* move the offset entry to free list */\n"
                "\t\t\t\tentry->offset_entry->ipacm_installed = false;\n"
                "\t\t\t\tlist_move(&entry->offset_entry->link,\n"
                "\t\t\t\t&htbl->head_free_offset_list[\n"
                "\t\t\t\t\tentry->offset_entry->bin]);\n"
                "\t\t\t}\n",
                "\t\t\tif (entry->is_hdr_proc_ctx) {\n"
                "\t\t\t\tdma_unmap_single(ipa3_ctx->pdev,\n"
                "\t\t\t\t\tentry->phys_base,\n"
                "\t\t\t\t\tentry->hdr_len,\n"
                "\t\t\t\t\tDMA_TO_DEVICE);\n"
                "\t\t\t\tif (entry->proc_ctx)\n"
                "\t\t\t\t\tentry->proc_ctx->hdr = NULL;\n"
                "\t\t\t\tentry->proc_ctx = NULL;\n"
                "\t\t\t} else if (entry->offset_entry) {\n"
                "\t\t\t\t/* move the offset entry to free list */\n"
                "\t\t\t\tentry->offset_entry->ipacm_installed = false;\n"
                "\t\t\t\tlist_move(&entry->offset_entry->link,\n"
                "\t\t\t\t&htbl->head_free_offset_list[\n"
                "\t\t\t\t\tentry->offset_entry->bin]);\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (strnlen(name, IPA_RESOURCE_NAME_MAX) == IPA_RESOURCE_NAME_MAX) {\n"
                "\t\tIPAERR_RL(\"Header name too long: %s\\n\", name);\n"
                "\t\treturn NULL;\n"
                "\t}\n",
                "\tif (!name || strnlen(name, IPA_RESOURCE_NAME_MAX) == IPA_RESOURCE_NAME_MAX) {\n"
                "\t\tIPAERR_RL(\"Header name invalid or too long\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 14. IPA Interrupts (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_interrupts.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_interrupts.c",
        "/* COS17_R4_IPA_INTERRUPTS_FIX */",
        "ipa_interrupts.c fix spinlock-after-request_irq, IRQ-disable-before-kfree, shift UB, wq destroy",
        [
            (
                "\t\t\tif (ep_idx == -1)\n"
                "\t\t\t\tIPADBG(\"Invalid IPA client\\n\");\n"
                "\t\t\telse\n"
                "\t\t\t\tval &= ~(1 << ep_idx);\n",
                "\t\t\tif (ep_idx < 0 || ep_idx >= 32) /* COS17_R4_IPA_INTERRUPTS_FIX */\n"
                "\t\t\t\tIPADBG(\"Invalid IPA client\\n\");\n"
                "\t\t\telse\n"
                "\t\t\t\tval &= ~(1U << ep_idx);\n",
            ),
            (
                "\t/*If free ipa3_ctx pointer causing device crash during remove interrupt*/\n"
                "\tif(ipa_interrupt_to_cb[irq_num].private_data != ipa3_ctx)\n"
                "\t\tkfree(ipa_interrupt_to_cb[irq_num].private_data);\n"
                "\tipa_interrupt_to_cb[irq_num].deferred_flag = false;\n"
                "\tipa_interrupt_to_cb[irq_num].handler = NULL;\n"
                "\tipa_interrupt_to_cb[irq_num].private_data = NULL;\n"
                "\tipa_interrupt_to_cb[irq_num].interrupt = -1;\n"
                "\n"
                "\t/* clean SUSPEND_IRQ_EN_EE_n_ADDR for L2 interrupt */\n"
                "\tif ((interrupt == IPA_TX_SUSPEND_IRQ) &&\n"
                "\t\t(ipa3_ctx->ipa_hw_type >= IPA_HW_v3_1)) {\n"
                "\t\tipahal_write_reg_n(IPA_SUSPEND_IRQ_EN_EE_n, ipa_ee, 0);\n"
                "\t\tIPADBG(\"wrote IPA_SUSPEND_IRQ_EN_EE_n reg = %d\\n\", 0);\n"
                "\t}\n"
                "\n"
                "\tval = ipahal_read_reg_n(IPA_IRQ_EN_EE_n, ipa_ee);\n"
                "\tbmsk = 1 << irq_num;\n"
                "\tval &= ~bmsk;\n"
                "\tipahal_write_reg_n(IPA_IRQ_EN_EE_n, ipa_ee, val);\n",
                "\t/* Disable HW IRQ bits before clearing handler and freeing private_data */\n"
                "\tif ((interrupt == IPA_TX_SUSPEND_IRQ) &&\n"
                "\t\t(ipa3_ctx->ipa_hw_type >= IPA_HW_v3_1)) {\n"
                "\t\tipahal_write_reg_n(IPA_SUSPEND_IRQ_EN_EE_n, ipa_ee, 0);\n"
                "\t\tIPADBG(\"wrote IPA_SUSPEND_IRQ_EN_EE_n reg = %d\\n\", 0);\n"
                "\t}\n"
                "\n"
                "\tval = ipahal_read_reg_n(IPA_IRQ_EN_EE_n, ipa_ee);\n"
                "\tbmsk = 1U << irq_num;\n"
                "\tval &= ~bmsk;\n"
                "\tipahal_write_reg_n(IPA_IRQ_EN_EE_n, ipa_ee, val);\n"
                "\n"
                "\t/*If free ipa3_ctx pointer causing device crash during remove interrupt*/\n"
                "\tif (ipa_interrupt_to_cb[irq_num].private_data != ipa3_ctx)\n"
                "\t\tkfree(ipa_interrupt_to_cb[irq_num].private_data);\n"
                "\tipa_interrupt_to_cb[irq_num].deferred_flag = false;\n"
                "\tipa_interrupt_to_cb[irq_num].handler = NULL;\n"
                "\tipa_interrupt_to_cb[irq_num].private_data = NULL;\n"
                "\tipa_interrupt_to_cb[irq_num].interrupt = -1;\n",
            ),
            (
                "\tif (ipa3_ctx->ipa3_hw_mode != IPA_HW_MODE_EMULATION) {\n"
                "\t\tres = request_irq(ipa_irq, (irq_handler_t) ipa3_isr,\n"
                "\t\t\t\t\tIRQF_TRIGGER_RISING, \"ipa\", ipa_dev);\n"
                "\t\tif (res) {\n"
                "\t\t\tIPAERR(\n"
                "\t\t\t    \"fail to register IPA IRQ handler irq=%d\\n\",\n"
                "\t\t\t    ipa_irq);\n"
                "\t\t\tdestroy_workqueue(ipa_interrupt_wq);\n"
                "\t\t\tipa_interrupt_wq = NULL;\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\t}\n"
                "\t\tIPADBG(\"IPA IRQ handler irq=%d registered\\n\", ipa_irq);\n"
                "\n"
                "\t\tres = enable_irq_wake(ipa_irq);\n"
                "\t\tif (res)\n"
                "\t\t\tIPAERR(\"fail to enable IPA IRQ wakeup irq=%d res=%d\\n\",\n"
                "\t\t\t\t   ipa_irq, res);\n"
                "\t\telse\n"
                "\t\t\tIPADBG(\"IPA IRQ wakeup enabled irq=%d\\n\", ipa_irq);\n"
                "\t}\n"
                "\tspin_lock_init(&suspend_wa_lock);\n",
                "\tspin_lock_init(&suspend_wa_lock);\n"
                "\tif (ipa3_ctx->ipa3_hw_mode != IPA_HW_MODE_EMULATION) {\n"
                "\t\tres = request_irq(ipa_irq, (irq_handler_t) ipa3_isr,\n"
                "\t\t\t\t\tIRQF_TRIGGER_RISING, \"ipa\", ipa_dev);\n"
                "\t\tif (res) {\n"
                "\t\t\tIPAERR(\n"
                "\t\t\t    \"fail to register IPA IRQ handler irq=%d\\n\",\n"
                "\t\t\t    ipa_irq);\n"
                "\t\t\tdestroy_workqueue(ipa_interrupt_wq);\n"
                "\t\t\tipa_interrupt_wq = NULL;\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\t}\n"
                "\t\tIPADBG(\"IPA IRQ handler irq=%d registered\\n\", ipa_irq);\n"
                "\n"
                "\t\tres = enable_irq_wake(ipa_irq);\n"
                "\t\tif (res)\n"
                "\t\t\tIPAERR(\"fail to enable IPA IRQ wakeup irq=%d res=%d\\n\",\n"
                "\t\t\t\t   ipa_irq, res);\n"
                "\t\telse\n"
                "\t\t\tIPADBG(\"IPA IRQ wakeup enabled irq=%d\\n\", ipa_irq);\n"
                "\t}\n",
            ),
            (
                "\tif (ipa3_ctx->ipa3_hw_mode != IPA_HW_MODE_EMULATION) {\n"
                "\t\tdisable_irq_wake(ipa_irq);\n"
                "\t\tfree_irq(ipa_irq, ipa_dev);\n"
                "\t}\n"
                "\tdestroy_workqueue(ipa_interrupt_wq);\n"
                "\tipa_interrupt_wq = NULL;\n",
                "\tif (ipa3_ctx->ipa3_hw_mode != IPA_HW_MODE_EMULATION) {\n"
                "\t\tdisable_irq_wake(ipa_irq);\n"
                "\t\tfree_irq(ipa_irq, ipa_dev);\n"
                "\t}\n"
                "\tif (ipa_interrupt_wq) {\n"
                "\t\tflush_workqueue(ipa_interrupt_wq);\n"
                "\t\tdestroy_workqueue(ipa_interrupt_wq);\n"
                "\t\tipa_interrupt_wq = NULL;\n"
                "\t}\n",
            ),
            (
                "\tint aggr_active_bitmap = ipahal_read_reg(IPA_STATE_AGGR_ACTIVE);\n"
                "\n"
                "\tif (aggr_active_bitmap & (1 << clnt_hdl)) {\n"
                "\t\t/* force close aggregation */\n"
                "\t\tipahal_write_reg(IPA_AGGR_FORCE_CLOSE, (1 << clnt_hdl));\n",
                "\tu32 aggr_active_bitmap;\n"
                "\n"
                "\tif (clnt_hdl >= 32)\n"
                "\t\treturn;\n"
                "\taggr_active_bitmap = ipahal_read_reg(IPA_STATE_AGGR_ACTIVE);\n"
                "\tif (aggr_active_bitmap & (1U << clnt_hdl)) {\n"
                "\t\t/* force close aggregation */\n"
                "\t\tipahal_write_reg(IPA_AGGR_FORCE_CLOSE, (1U << clnt_hdl));\n",
            ),
        ],
    )

    # =========================================================================
    # 15. IPA Interface (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_intf.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_intf.c",
        "/* COS17_R4_IPA_INTF_FIX */",
        "ipa_intf.c fix NULL tx/rx prop, redundant memcpy, non-NUL name log, and wlan_msg_process len bounds",
        [
            (
                "\tif (tx) {\n"
                "\t\tintf->num_tx_props = tx->num_props;\n"
                "\t\tlen = tx->num_props * sizeof(struct ipa_ioc_tx_intf_prop);\n"
                "\t\tintf->tx = kmemdup(tx->prop, len, GFP_KERNEL);\n"
                "\t\tif (intf->tx == NULL) {\n"
                "\t\t\tkfree(intf);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (rx) {\n"
                "\t\tintf->num_rx_props = rx->num_props;\n"
                "\t\tlen = rx->num_props * sizeof(struct ipa_ioc_rx_intf_prop);\n"
                "\t\tintf->rx = kmemdup(rx->prop, len, GFP_KERNEL);\n"
                "\t\tif (intf->rx == NULL) {\n"
                "\t\t\tkfree(intf->tx);\n"
                "\t\t\tkfree(intf);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t\tmemcpy(intf->rx, rx->prop, len);\n"
                "\t}\n",
                "\tif (tx && tx->num_props) { /* COS17_R4_IPA_INTF_FIX */\n"
                "\t\tif (!tx->prop) {\n"
                "\t\t\tkfree(intf);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tintf->num_tx_props = tx->num_props;\n"
                "\t\tlen = tx->num_props * sizeof(struct ipa_ioc_tx_intf_prop);\n"
                "\t\tintf->tx = kmemdup(tx->prop, len, GFP_KERNEL);\n"
                "\t\tif (intf->tx == NULL) {\n"
                "\t\t\tkfree(intf);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (rx && rx->num_props) {\n"
                "\t\tif (!rx->prop) {\n"
                "\t\t\tkfree(intf->tx);\n"
                "\t\t\tkfree(intf);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tintf->num_rx_props = rx->num_props;\n"
                "\t\tlen = rx->num_props * sizeof(struct ipa_ioc_rx_intf_prop);\n"
                "\t\tintf->rx = kmemdup(rx->prop, len, GFP_KERNEL);\n"
                "\t\tif (intf->rx == NULL) {\n"
                "\t\t\tkfree(intf->tx);\n"
                "\t\t\tkfree(intf);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif ((name == NULL) ||\n"
                "\t    (strnlen(name, IPA_RESOURCE_NAME_MAX) == IPA_RESOURCE_NAME_MAX)) {\n"
                "\t\tIPAERR_RL(\"invalid param name=%s\\n\", name);\n"
                "\t\treturn result;\n"
                "\t}\n",
                "\tif ((name == NULL) ||\n"
                "\t    (strnlen(name, IPA_RESOURCE_NAME_MAX) == IPA_RESOURCE_NAME_MAX)) {\n"
                "\t\tIPAERR_RL(\"invalid or unterminated intf name\\n\");\n"
                "\t\treturn result;\n"
                "\t}\n",
            ),
            (
                "\tif (!buff)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (meta->msg_type == WLAN_CLIENT_CONNECT_EX) {\n"
                "\t\t/* debug print */\n"
                "\t\tevent_ex_cur_con = buff;\n",
                "\tif (!meta || !buff)\n"
                "\t\treturn -EINVAL;\n"
                "\tif (meta->msg_type == WLAN_CLIENT_CONNECT_EX) {\n"
                "\t\t/* debug print */\n"
                "\t\tif (meta->msg_len < sizeof(*event_ex_cur_con))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tevent_ex_cur_con = buff;\n"
                "\t\tif (event_ex_cur_con->num_of_attribs >\n"
                "\t\t    (meta->msg_len - sizeof(*event_ex_cur_con)) /\n"
                "\t\t    sizeof(struct ipa_wlan_hdr_attrib_val))\n"
                "\t\t\treturn -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 16. IPA NAT / IPv6CT (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_nat.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_nat.c",
        "/* COS17_R4_IPA_NAT_FIX */",
        "ipa_nat.c fix ipv6ct mmap type-confusion OOB, U16_MAX wrap, del_cmd uninit mem_type, locking & cleanup",
        [
            (
                "\tstruct ipa3_nat_mem          *nm_ptr = (struct ipa3_nat_mem *) dev;\n"
                "\tstruct ipa3_nat_mem_loc_data *mld_ptr;\n"
                "\tenum ipa3_nat_mem_in          nmi;\n"
                "\n"
                "\tint result = 0;\n"
                "\n"
                "\tnmi = nm_ptr->last_alloc_loc;\n"
                "\n"
                "\tIPADBG(\"In\\n\");\n"
                "\n"
                "\tif (!IPA_VALID_NAT_MEM_IN(nmi)) {\n"
                "\t\tIPAERR_RL(\"Bad ipa3_nat_mem_in type\\n\");\n"
                "\t\tresult = -EPERM;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\tmld_ptr = &nm_ptr->mem_loc[nmi];\n"
                "\n"
                "\tif (!dev->is_dev_init) {\n"
                "\t\tIPAERR(\"Attempt to mmap %s before dev init\\n\",\n"
                "\t\t\t   dev->name);\n"
                "\t\tresult = -EPERM;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&dev->lock);\n"
                "\n"
                "\tif (!mld_ptr->vaddr) {\n"
                "\t\tIPAERR_RL(\"Attempt to mmap %s before the memory allocation\\n\",\n"
                "\t\t\t\t  dev->name);\n"
                "\t\tresult = -EPERM;\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\n"
                "\tif (mld_ptr->is_mapped) {\n"
                "\t\tIPAERR(\"%s already mapped, only 1 mapping supported\\n\",\n"
                "\t\t\t   dev->name);\n"
                "\t\tresult = -EINVAL;\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\n"
                "\tif (nmi == IPA_NAT_MEM_IN_SRAM) {\n"
                "\t\tif (dev->phys_mem_size == 0 || dev->phys_mem_size > vsize) {\n"
                "\t\t\tIPAERR_RL(\"%s err vsize(0x%X) phys_mem_size(0x%X)\\n\",\n"
                "\t\t\t  dev->name, vsize, dev->phys_mem_size);\n"
                "\t\t\tresult = -EINVAL;\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/*\n"
                "\t * Check if no smmu or non dma coherent\n"
                "\t */\n"
                "\tif (cb && cb->dev && (!cb->valid || !dev_is_dma_coherent(cb->dev))) {\n"
                "\n"
                "\t\tIPADBG(\"Either smmu valid=%u and/or DMA coherent=%u false\\n\",\n"
                "\t\t\t   cb->valid, !dev_is_dma_coherent(cb->dev));\n"
                "\n"
                "\t\tvma->vm_page_prot =\n"
                "\t\t\tpgprot_noncached(vma->vm_page_prot);\n"
                "\t}\n"
                "\n"
                "\tmld_ptr->base_address = NULL;\n"
                "\n"
                "\tIPADBG(\"Mapping %s\\n\", ipa3_nat_mem_in_as_str(nmi));\n"
                "\n"
                "\tif (nmi == IPA_NAT_MEM_IN_DDR) {\n"
                "\n"
                "\t\tIPADBG(\"map sz=0x%zx into vma size=0x%08x\\n\",\n"
                "\t\t\t\t  mld_ptr->table_alloc_size,\n"
                "\t\t\t\t  vsize);\n"
                "\n"
                "\t\tresult =\n"
                "\t\t\tdma_mmap_coherent(\n"
                "\t\t\t\tipa3_ctx->pdev,\n"
                "\t\t\t\tvma,\n"
                "\t\t\t\tmld_ptr->vaddr,\n"
                "\t\t\t\tmld_ptr->dma_handle,\n"
                "\t\t\t\tmld_ptr->table_alloc_size);\n"
                "\n"
                "\t\tif (result) {\n"
                "\t\t\tIPAERR(\"dma_mmap_coherent failed. Err:%d\\n\", result);\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\n"
                "\t\tmld_ptr->base_address = mld_ptr->vaddr;\n"
                "\t} else {\n"
                "\t\tif (nmi == IPA_NAT_MEM_IN_SRAM) {\n"
                "\n"
                "\t\t\tIPADBG(\"map phys_mem_size(0x%08X) -> vma sz(0x%08X)\\n\",\n"
                "\t\t\t\t   dev->phys_mem_size, vsize);\n"
                "\n"
                "\t\t\tvma->vm_page_prot = pgprot_noncached(vma->vm_page_prot);\n"
                "\n"
                "\t\t\tresult = vm_iomap_memory(\n"
                "\t\t\t\tvma, mld_ptr->phys_addr, dev->phys_mem_size);\n"
                "\n"
                "\t\t\tif (result) {\n"
                "\t\t\t\tIPAERR(\"vm_iomap_memory failed. Err:%d\\n\",\n"
                "\t\t\t\t\t   result);\n"
                "\t\t\t\tgoto unlock;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tmld_ptr->base_address = mld_ptr->vaddr;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmld_ptr->is_mapped = true;\n",
                "\tstruct ipa3_nat_mem          *nm_ptr = NULL; /* COS17_R4_IPA_NAT_FIX */\n"
                "\tstruct ipa3_nat_mem_loc_data *mld_ptr = NULL;\n"
                "\tenum ipa3_nat_mem_in          nmi = IPA_NAT_MEM_IN_DDR;\n"
                "\n"
                "\tint result = 0;\n"
                "\n"
                "\tIPADBG(\"In\\n\");\n"
                "\n"
                "\tif (!dev || !dev->is_dev_init) {\n"
                "\t\tIPAERR(\"Attempt to mmap before dev init\\n\");\n"
                "\t\tresult = -EPERM;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&dev->lock);\n"
                "\n"
                "\tif (dev->is_ipv6ct_mem) {\n"
                "\t\tif (!dev->vaddr) {\n"
                "\t\t\tIPAERR_RL(\"Attempt to mmap %s before memory alloc\\n\",\n"
                "\t\t\t\t  dev->name);\n"
                "\t\t\tresult = -EPERM;\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\t\tif (dev->is_mapped) {\n"
                "\t\t\tIPAERR(\"%s already mapped, only 1 mapping supported\\n\",\n"
                "\t\t\t\t   dev->name);\n"
                "\t\t\tresult = -EINVAL;\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\t\tif (cb && cb->dev && (!cb->valid || !dev_is_dma_coherent(cb->dev)))\n"
                "\t\t\tvma->vm_page_prot = pgprot_noncached(vma->vm_page_prot);\n"
                "\t\tdev->base_address = NULL;\n"
                "\t\tresult = dma_mmap_coherent(\n"
                "\t\t\t\tipa3_ctx->pdev,\n"
                "\t\t\t\tvma,\n"
                "\t\t\t\tdev->vaddr,\n"
                "\t\t\t\tdev->dma_handle,\n"
                "\t\t\t\tdev->table_alloc_size);\n"
                "\t\tif (result) {\n"
                "\t\t\tIPAERR(\"dma_mmap_coherent failed. Err:%d\\n\", result);\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\t\tdev->base_address = dev->vaddr;\n"
                "\t\tdev->is_mapped = true;\n"
                "\t} else {\n"
                "\t\tnm_ptr = (struct ipa3_nat_mem *)dev;\n"
                "\t\tnmi = nm_ptr->last_alloc_loc;\n"
                "\t\tif (!IPA_VALID_NAT_MEM_IN(nmi)) {\n"
                "\t\t\tIPAERR_RL(\"Bad ipa3_nat_mem_in type\\n\");\n"
                "\t\t\tresult = -EPERM;\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\t\tmld_ptr = &nm_ptr->mem_loc[nmi];\n"
                "\n"
                "\t\tif (!mld_ptr->vaddr) {\n"
                "\t\t\tIPAERR_RL(\"Attempt to mmap %s before the memory allocation\\n\",\n"
                "\t\t\t\t\t  dev->name);\n"
                "\t\t\tresult = -EPERM;\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (mld_ptr->is_mapped) {\n"
                "\t\t\tIPAERR(\"%s already mapped, only 1 mapping supported\\n\",\n"
                "\t\t\t\t   dev->name);\n"
                "\t\t\tresult = -EINVAL;\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (nmi == IPA_NAT_MEM_IN_SRAM) {\n"
                "\t\t\tif (dev->phys_mem_size == 0 || dev->phys_mem_size > vsize) {\n"
                "\t\t\t\tIPAERR_RL(\"%s err vsize(0x%lX) phys_mem_size(0x%X)\\n\",\n"
                "\t\t\t\t  dev->name, vsize, dev->phys_mem_size);\n"
                "\t\t\t\tresult = -EINVAL;\n"
                "\t\t\t\tgoto unlock;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\t/*\n"
                "\t\t * Check if no smmu or non dma coherent\n"
                "\t\t */\n"
                "\t\tif (cb && cb->dev && (!cb->valid || !dev_is_dma_coherent(cb->dev))) {\n"
                "\t\t\tIPADBG(\"Either smmu valid=%u and/or DMA coherent=%u false\\n\",\n"
                "\t\t\t\t   cb->valid, !dev_is_dma_coherent(cb->dev));\n"
                "\t\t\tvma->vm_page_prot =\n"
                "\t\t\t\tpgprot_noncached(vma->vm_page_prot);\n"
                "\t\t}\n"
                "\n"
                "\t\tmld_ptr->base_address = NULL;\n"
                "\t\tIPADBG(\"Mapping %s\\n\", ipa3_nat_mem_in_as_str(nmi));\n"
                "\n"
                "\t\tif (nmi == IPA_NAT_MEM_IN_DDR) {\n"
                "\t\t\tIPADBG(\"map sz=0x%zx into vma size=0x%08lx\\n\",\n"
                "\t\t\t\t\t  mld_ptr->table_alloc_size,\n"
                "\t\t\t\t\t  vsize);\n"
                "\t\t\tresult = dma_mmap_coherent(\n"
                "\t\t\t\t\tipa3_ctx->pdev,\n"
                "\t\t\t\t\tvma,\n"
                "\t\t\t\t\tmld_ptr->vaddr,\n"
                "\t\t\t\t\tmld_ptr->dma_handle,\n"
                "\t\t\t\t\tmld_ptr->table_alloc_size);\n"
                "\t\t\tif (result) {\n"
                "\t\t\t\tIPAERR(\"dma_mmap_coherent failed. Err:%d\\n\", result);\n"
                "\t\t\t\tgoto unlock;\n"
                "\t\t\t}\n"
                "\t\t\tmld_ptr->base_address = mld_ptr->vaddr;\n"
                "\t\t} else if (nmi == IPA_NAT_MEM_IN_SRAM) {\n"
                "\t\t\tIPADBG(\"map phys_mem_size(0x%08X) -> vma sz(0x%08lX)\\n\",\n"
                "\t\t\t\t   dev->phys_mem_size, vsize);\n"
                "\t\t\tvma->vm_page_prot = pgprot_noncached(vma->vm_page_prot);\n"
                "\t\t\tresult = vm_iomap_memory(\n"
                "\t\t\t\tvma, mld_ptr->phys_addr, dev->phys_mem_size);\n"
                "\t\t\tif (result) {\n"
                "\t\t\t\tIPAERR(\"vm_iomap_memory failed. Err:%d\\n\",\n"
                "\t\t\t\t\t   result);\n"
                "\t\t\t\tgoto unlock;\n"
                "\t\t\t}\n"
                "\t\t\tmld_ptr->base_address = mld_ptr->vaddr;\n"
                "\t\t}\n"
                "\n"
                "\t\tmld_ptr->is_mapped = true;\n"
                "\t}\n",
            ),
            (
                "\tdevice_destroy(dev->class, dev->dev_num);\n"
                "\n"
                "\tunregister_chrdev_region(dev->dev_num, 1);\n",
                "\tcdev_del(&dev->cdev);\n"
                "\tdevice_destroy(dev->class, dev->dev_num);\n"
                "\n"
                "\tunregister_chrdev_region(dev->dev_num, 1);\n",
            ),
            (
                "\t} else {\n"
                "\t\tif (nat_type == IPAHAL_NAT_IPV6CT) {\n"
                "\n"
                "\t\t\tdev->table_alloc_size = table_alloc->size;\n",
                "\t} else {\n"
                "\t\tif (nat_type == IPAHAL_NAT_IPV6CT) {\n"
                "\t\t\tif (dev->vaddr) {\n"
                "\t\t\t\tIPAERR(\"IPv6CT memory already allocated\\n\");\n"
                "\t\t\t\tresult = -EPERM;\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\t}\n"
                "\t\t\tdev->table_alloc_size = table_alloc->size;\n",
            ),
            (
                "\tif (nm_ptr->last_alloc_loc == IPA_NAT_MEM_IN_DDR) {\n"
                "\t\tif (mld_ptr->vaddr) {\n"
                "\t\t\tdma_free_coherent(\n"
                "\t\t\t\tipa3_ctx->pdev,\n"
                "\t\t\t\tmld_ptr->table_alloc_size,\n"
                "\t\t\t\tmld_ptr->vaddr,\n"
                "\t\t\t\tmld_ptr->dma_handle);\n"
                "\t\t\tmld_ptr->vaddr = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (nm_ptr->last_alloc_loc == IPA_NAT_MEM_IN_SRAM) {\n"
                "\t\tif (mld_ptr->io_vaddr) {\n"
                "\t\t\tiounmap(mld_ptr->io_vaddr);\n"
                "\t\t\tmld_ptr->io_vaddr = NULL;\n"
                "\t\t\tmld_ptr->vaddr    = NULL;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (nm_ptr->last_alloc_loc == IPA_NAT_MEM_IN_DDR) {\n"
                "\t\tif (mld_ptr->vaddr) {\n"
                "\t\t\tdma_free_coherent(\n"
                "\t\t\t\tipa3_ctx->pdev,\n"
                "\t\t\t\tmld_ptr->table_alloc_size,\n"
                "\t\t\t\tmld_ptr->vaddr,\n"
                "\t\t\t\tmld_ptr->dma_handle);\n"
                "\t\t\tmld_ptr->vaddr = NULL;\n"
                "\t\t}\n"
                "\t\tnm_ptr->ddr_in_use = false;\n"
                "\t}\n"
                "\n"
                "\tif (nm_ptr->last_alloc_loc == IPA_NAT_MEM_IN_SRAM) {\n"
                "\t\tif (mld_ptr->io_vaddr) {\n"
                "\t\t\tiounmap(mld_ptr->io_vaddr);\n"
                "\t\t\tmld_ptr->io_vaddr = NULL;\n"
                "\t\t\tmld_ptr->vaddr    = NULL;\n"
                "\t\t}\n"
                "\t\tnm_ptr->sram_in_use = false;\n"
                "\t}\n",
            ),
            (
                "\tif (init->table_entries == 0) {\n"
                "\t\tIPAERR_RL(\"Table entries is zero\\n\");\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tif (!dev->is_mapped) {\n",
                "\tif (init->table_entries == 0 || init->table_entries == U16_MAX) {\n"
                "\t\tIPAERR_RL(\"Table entries invalid: %u\\n\", init->table_entries);\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&dev->lock);\n"
                "\tif (!dev->is_mapped) {\n"
                "\t\tmutex_unlock(&dev->lock);\n",
            ),
            (
                "\tif (result) {\n"
                "\t\tIPAERR_RL(\"Bad params for IPv6CT base table\\n\");\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\tresult = ipa3_nat_ipv6ct_check_table_params(\n"
                "\t\tdev, IPA_NAT_MEM_IN_DDR,\n"
                "\t\tinit->expn_table_offset,\n"
                "\t\tinit->expn_table_entries,\n"
                "\t\tIPAHAL_NAT_IPV6CT);\n"
                "\n"
                "\tif (result) {\n"
                "\t\tIPAERR_RL(\"Bad params for IPv6CT expansion table\\n\");\n"
                "\t\treturn result;\n"
                "\t}\n",
                "\tif (result) {\n"
                "\t\tIPAERR_RL(\"Bad params for IPv6CT base table\\n\");\n"
                "\t\tmutex_unlock(&dev->lock);\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\tresult = ipa3_nat_ipv6ct_check_table_params(\n"
                "\t\tdev, IPA_NAT_MEM_IN_DDR,\n"
                "\t\tinit->expn_table_offset,\n"
                "\t\tinit->expn_table_entries,\n"
                "\t\tIPAHAL_NAT_IPV6CT);\n"
                "\n"
                "\tif (result) {\n"
                "\t\tIPAERR_RL(\"Bad params for IPv6CT expansion table\\n\");\n"
                "\t\tmutex_unlock(&dev->lock);\n"
                "\t\treturn result;\n"
                "\t}\n",
            ),
            (
                "\tif (result) {\n"
                "\t\tIPAERR(\"fail to send IPv6CT init immediate command\\n\");\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\tipa3_nat_ipv6ct_init_device_structure(\n"
                "\t\tdev,\n"
                "\t\tIPA_NAT_MEM_IN_DDR,\n"
                "\t\tinit->base_table_offset,\n"
                "\t\tinit->expn_table_offset,\n"
                "\t\tinit->table_entries,\n"
                "\t\tinit->expn_table_entries,\n"
                "\t\t0, 0, 0);\n"
                "\n"
                "\tdev->is_hw_init = true;\n"
                "\n"
                "\tIPADBG(\"Out\\n\");\n"
                "\n"
                "\treturn 0;\n",
                "\tif (result) {\n"
                "\t\tIPAERR(\"fail to send IPv6CT init immediate command\\n\");\n"
                "\t\tmutex_unlock(&dev->lock);\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\tipa3_nat_ipv6ct_init_device_structure(\n"
                "\t\tdev,\n"
                "\t\tIPA_NAT_MEM_IN_DDR,\n"
                "\t\tinit->base_table_offset,\n"
                "\t\tinit->expn_table_offset,\n"
                "\t\tinit->table_entries,\n"
                "\t\tinit->expn_table_entries,\n"
                "\t\t0, 0, 0);\n"
                "\n"
                "\tdev->is_hw_init = true;\n"
                "\tmutex_unlock(&dev->lock);\n"
                "\n"
                "\tIPADBG(\"Out\\n\");\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tif (mdfy_pdn->pdn_index > (ipa3_get_max_pdn() - 1)) {\n",
                "\tif (mdfy_pdn->pdn_index >= ipa3_get_max_pdn()) {\n",
            ),
            (
                "int ipa3_nat_del_cmd(struct ipa_ioc_v4_nat_del *del)\n"
                "{\n"
                "\tstruct ipa_ioc_nat_ipv6ct_table_del tmp;\n"
                "\n"
                "\ttmp.table_index = del->table_index;\n"
                "\n"
                "\treturn ipa3_del_nat_table(&tmp);\n"
                "}\n",
                "int ipa3_nat_del_cmd(struct ipa_ioc_v4_nat_del *del)\n"
                "{\n"
                "\tstruct ipa_ioc_nat_ipv6ct_table_del tmp = { 0 };\n"
                "\n"
                "\ttmp.table_index = del->table_index;\n"
                "\ttmp.mem_type = IPA_NAT_MEM_IN_DDR;\n"
                "\n"
                "\treturn ipa3_del_nat_table(&tmp);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 17. IPA ODL (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_odl.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_odl.c",
        "/* COS17_R4_IPA_ODL_FIX */",
        "ipa_odl.c fix 100% skb leak, redundant memcpy, count check, EFAULT overwrite, open/cleanup unwind",
        [
            (
                "\tstart = buf;\n"
                "\tipa3_odl_ctx->odl_ctl_msg_wq_flag = false;\n",
                "\tif (!ipa3_odl_ctx || count < sizeof(data)) /* COS17_R4_IPA_ODL_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\tstart = buf;\n"
                "\tipa3_odl_ctx->odl_ctl_msg_wq_flag = false;\n",
            ),
            (
                "\tdata = kmemdup(skb->data, skb->len, GFP_KERNEL);\n"
                "\tif (data == NULL) {\n"
                "\t\tkfree(msg);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\tmemcpy(data, skb->data, skb->len);\n",
                "\tdata = kmemdup(skb->data, skb->len, GFP_KERNEL);\n"
                "\tif (data == NULL) {\n"
                "\t\tkfree(msg);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
            (
                "\tif (evt == IPA_RECEIVE)\n"
                "\t\tipa3_send_adpl_msg(data);\n"
                "\telse\n"
                "\t\tIPAERR(\"Invalid evt %d received in wan_ipa_receive\\n\", evt);\n",
                "\tif (evt == IPA_RECEIVE) {\n"
                "\t\tipa3_send_adpl_msg(data);\n"
                "\t\tdev_kfree_skb_any((struct sk_buff *)data);\n"
                "\t} else {\n"
                "\t\tIPAERR(\"Invalid evt %d received in wan_ipa_receive\\n\", evt);\n"
                "\t}\n",
            ),
            (
                "\t\t/* Activate ipa_pm*/\n"
                "\t\tret = ipa_pm_activate_sync(ipa3_odl_ctx->odl_pm_hdl);\n"
                "\t\tif (ret)\n"
                "\t\t\tIPAERR(\"failed to activate pm\\n\");\n"
                "\t\tipa3_odl_ctx->odl_state.adpl_open = true;\n"
                "\t\tret = ipa3_odl_pipe_open();\n",
                "\t\t/* Activate ipa_pm*/\n"
                "\t\tret = ipa_pm_activate_sync(ipa3_odl_ctx->odl_pm_hdl);\n"
                "\t\tif (ret) {\n"
                "\t\t\tIPAERR(\"failed to activate pm\\n\");\n"
                "\t\t} else {\n"
                "\t\t\tipa3_odl_ctx->odl_state.adpl_open = true;\n"
                "\t\t\tret = ipa3_odl_pipe_open();\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tipa3_odl_ctx->odl_state.adpl_open = false;\n"
                "\t\t\t\tipa_pm_deactivate_sync(ipa3_odl_ctx->odl_pm_hdl);\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "\t\t\t\tif (copy_to_user(buf, msg->buff,\n"
                "\t\t\t\t\t\t\tmsg->len)) {\n"
                "\t\t\t\t\tret = -EFAULT;\n"
                "\t\t\t\t\tkfree(msg->buff);\n"
                "\t\t\t\t\tkfree(msg);\n"
                "\t\t\t\t\tmsg = NULL;\n"
                "\t\t\t\t\tret = -EAGAIN;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n",
                "\t\t\t\tif (copy_to_user(buf, msg->buff,\n"
                "\t\t\t\t\t\t\tmsg->len)) {\n"
                "\t\t\t\t\tret = -EFAULT;\n"
                "\t\t\t\t\tkfree(msg->buff);\n"
                "\t\t\t\t\tkfree(msg);\n"
                "\t\t\t\t\tmsg = NULL;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n",
            ),
            (
                "create_char_dev1_fail:\n"
                "cdev0_add_fail:\n"
                "\tdevice_destroy(odl_cdev[0].class, odl_cdev[0].dev_num);\n",
                "create_char_dev1_fail:\n"
                "\tcdev_del(&odl_cdev[0].cdev);\n"
                "cdev0_add_fail:\n"
                "\tdevice_destroy(odl_cdev[0].class, odl_cdev[0].dev_num);\n",
            ),
            (
                "\tipa_pm_deregister(ipa3_odl_ctx->odl_pm_hdl);\n"
                "\tdevice_destroy(odl_cdev[1].class, odl_cdev[1].dev_num);\n"
                "\tunregister_chrdev_region(odl_cdev[1].dev_num, 1);\n"
                "\tclass_destroy(odl_cdev[1].class);\n"
                "\tdevice_destroy(odl_cdev[0].class, odl_cdev[0].dev_num);\n"
                "\tunregister_chrdev_region(odl_cdev[0].dev_num, 1);\n"
                "\tclass_destroy(odl_cdev[0].class);\n"
                "\tkfree(ipa3_odl_ctx);\n"
                "\tipa3_odl_ctx = NULL;\n"
                "}\n"
                "\n"
                "bool ipa3_is_odl_connected(void)\n"
                "{\n"
                "\treturn ipa3_odl_ctx->odl_state.odl_connected;\n"
                "}\n",
                "\tipa_pm_deregister(ipa3_odl_ctx->odl_pm_hdl);\n"
                "\tcdev_del(&odl_cdev[1].cdev);\n"
                "\tdevice_destroy(odl_cdev[1].class, odl_cdev[1].dev_num);\n"
                "\tunregister_chrdev_region(odl_cdev[1].dev_num, 1);\n"
                "\tclass_destroy(odl_cdev[1].class);\n"
                "\tcdev_del(&odl_cdev[0].cdev);\n"
                "\tdevice_destroy(odl_cdev[0].class, odl_cdev[0].dev_num);\n"
                "\tunregister_chrdev_region(odl_cdev[0].dev_num, 1);\n"
                "\tclass_destroy(odl_cdev[0].class);\n"
                "\tmutex_lock(&ipa3_odl_ctx->adpl_msg_lock);\n"
                "\twhile (!list_empty(&ipa3_odl_ctx->adpl_msg_list))\n"
                "\t\tdelete_first_node();\n"
                "\tmutex_unlock(&ipa3_odl_ctx->adpl_msg_lock);\n"
                "\tkfree(ipa3_odl_ctx);\n"
                "\tipa3_odl_ctx = NULL;\n"
                "}\n"
                "\n"
                "bool ipa3_is_odl_connected(void)\n"
                "{\n"
                "\tif (!ipa3_odl_ctx)\n"
                "\t\treturn false;\n"
                "\treturn ipa3_odl_ctx->odl_state.odl_connected;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 18. IPA QMI Service (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_qmi_service.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_qmi_service.c",
        "/* COS17_R4_IPA_QMI_SERVICE_FIX */",
        "ipa_qmi_service.c fix firewall IND QMI .ei type-confusion, exit wq deadlock, offload & NULL guards",
        [
            (
                "\tif (client_handle != ipa_q6_clnt) {\n"
                "\t\tIPADBG(\"Q6 QMI clinet pointer already freed\\n\");\n"
                "\t\tmutex_unlock(&ipa3_qmi_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!client_handle || client_handle != ipa_q6_clnt || !ipa3_qmi_ctx) { /* COS17_R4_IPA_QMI_SERVICE_FIX */\n"
                "\t\tIPADBG(\"Q6 QMI clinet pointer already freed\\n\");\n"
                "\t\tmutex_unlock(&ipa3_qmi_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (!ipa3_qmi_modem_init_fin ||\n"
                "\t\t!ipa_q6_clnt) {\n"
                "\t\tIPAWANDBG(\"modem QMI haven't up yet\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (req->filter_spec_ex2_list_len == 0) {\n",
                "\tif (!req || !ipa3_qmi_ctx || !ipa3_qmi_modem_init_fin ||\n"
                "\t\t!ipa_q6_clnt) {\n"
                "\t\tIPAWANDBG(\"modem QMI haven't up yet\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (req->filter_spec_ex2_list_len == 0) {\n",
            ),
            (
                "\tif ((ipa3_qmi_ctx->num_ipa_offload_connection < 0) ||\n"
                "\t\t(req->filter_spec_ex2_list_len >=\n"
                "\t\t(QMI_IPA_MAX_FILTERS_V01 -\n"
                "\t\t\tipa3_qmi_ctx->num_ipa_offload_connection))) {\n",
                "\tif ((ipa3_qmi_ctx->num_ipa_offload_connection < 0) ||\n"
                "\t\t(ipa3_qmi_ctx->num_ipa_offload_connection > QMI_IPA_MAX_FILTERS_V01) ||\n"
                "\t\t(req->filter_spec_ex2_list_len >\n"
                "\t\t(unsigned int)(QMI_IPA_MAX_FILTERS_V01 -\n"
                "\t\t\tipa3_qmi_ctx->num_ipa_offload_connection))) {\n",
            ),
            (
                "\t/* check if modem up */\n"
                "\tif (!ipa3_qmi_modem_init_fin ||\n"
                "\t\t!ipa_q6_clnt) {\n"
                "\t\tIPAWANDBG(\"modem QMI haven't up yet\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* check if the # of handles from IPACM is valid */\n",
                "\t/* check if modem up */\n"
                "\tif (!req || !ipa3_qmi_ctx || !ipa3_qmi_modem_init_fin ||\n"
                "\t\t!ipa_q6_clnt) {\n"
                "\t\tIPAWANDBG(\"modem QMI haven't up yet\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* check if the # of handles from IPACM is valid */\n",
            ),
            (
                "\tif (req->filter_handle_list_len >\n"
                "\t\tipa3_qmi_ctx->num_ipa_offload_connection) {\n",
                "\tif (req->filter_handle_list_len > QMI_IPA_MAX_FILTERS_V01 ||\n"
                "\t    ipa3_qmi_ctx->num_ipa_offload_connection < 0 ||\n"
                "\t    req->filter_handle_list_len >\n"
                "\t\t(unsigned int)ipa3_qmi_ctx->num_ipa_offload_connection) {\n",
            ),
            (
                "\t/* clean the Dl rules  in the cache if flag is set */\n"
                "\tif (req->clean_all_rules) {\n"
                "\t\tfor (i = 0; i < QMI_IPA_MAX_FILTERS_V01; i++)\n"
                "\t\t\tif (ipa3_qmi_ctx->ipa_offload_cache[i].valid)\n"
                "\t\t\t\tipa3_qmi_ctx->ipa_offload_cache[i].valid =\n"
                "\t\t\t\tfalse;\n"
                "\t}\n",
                "\t/* clean the Dl rules in the cache if flag is set */\n"
                "\tif (req->clean_all_rules) {\n"
                "\t\tmutex_lock(&ipa3_qmi_lock);\n"
                "\t\tif (ipa3_qmi_ctx) {\n"
                "\t\t\tfor (i = 0; i < QMI_IPA_MAX_FILTERS_V01; i++)\n"
                "\t\t\t\tipa3_qmi_ctx->ipa_offload_cache[i].valid = false;\n"
                "\t\t\tipa3_qmi_ctx->num_ipa_offload_connection = 0;\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&ipa3_qmi_lock);\n"
                "\t}\n",
            ),
            (
                "\t{\n"
                "\t\t.type = QMI_INDICATION,\n"
                "\t\t.msg_id = QMI_IPA_INSTALL_UL_FIREWALL_RULES_IND_V01,\n"
                "\t\t.ei = ipa3_install_fltr_rule_req_msg_data_v01_ei,\n"
                "\t\t.decoded_size = sizeof(\n"
                "\t\t\tstruct ipa_configure_ul_firewall_rules_ind_msg_v01),\n"
                "\t\t.fn = ipa3_q6_clnt_install_firewall_rules_ind_cb,\n"
                "\t},\n",
                "\t{\n"
                "\t\t.type = QMI_INDICATION,\n"
                "\t\t.msg_id = QMI_IPA_INSTALL_UL_FIREWALL_RULES_IND_V01,\n"
                "\t\t.ei = ipa3_configure_ul_firewall_rules_ind_msg_data_v01_ei,\n"
                "\t\t.decoded_size = sizeof(\n"
                "\t\t\tstruct ipa_configure_ul_firewall_rules_ind_msg_v01),\n"
                "\t\t.fn = ipa3_q6_clnt_install_firewall_rules_ind_cb,\n"
                "\t},\n",
            ),
            (
                "\t/* Release client handle */\n"
                "\tmutex_lock(&ipa3_qmi_lock);\n"
                "\tif (ipa_q6_clnt != NULL) {\n"
                "\t\tqmi_handle_release(ipa_q6_clnt);\n"
                "\t\tvfree(ipa_q6_clnt);\n"
                "\t\tipa_q6_clnt = NULL;\n"
                "\t\tif (ipa_clnt_req_workqueue) {\n"
                "\t\t\tdestroy_workqueue(ipa_clnt_req_workqueue);\n"
                "\t\t\tipa_clnt_req_workqueue = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/* clean the QMI msg cache */\n"
                "\tif (ipa3_qmi_ctx != NULL) {\n"
                "\t\tvfree(ipa3_qmi_ctx);\n"
                "\t\tipa3_qmi_ctx = NULL;\n"
                "\t}\n"
                "\tmutex_unlock(&ipa3_qmi_lock);\n",
                "\t/* Release client handle without holding lock across destroy_workqueue */\n"
                "\t{\n"
                "\t\tstruct workqueue_struct *clnt_wq = NULL;\n"
                "\t\tstruct qmi_handle *clnt_hdl = NULL;\n"
                "\t\tvoid *old_ctx = NULL;\n"
                "\n"
                "\t\tmutex_lock(&ipa3_qmi_lock);\n"
                "\t\tif (ipa_q6_clnt != NULL) {\n"
                "\t\t\tclnt_hdl = ipa_q6_clnt;\n"
                "\t\t\tipa_q6_clnt = NULL;\n"
                "\t\t\tclnt_wq = ipa_clnt_req_workqueue;\n"
                "\t\t\tipa_clnt_req_workqueue = NULL;\n"
                "\t\t}\n"
                "\t\told_ctx = ipa3_qmi_ctx;\n"
                "\t\tipa3_qmi_ctx = NULL;\n"
                "\t\tmutex_unlock(&ipa3_qmi_lock);\n"
                "\n"
                "\t\tif (clnt_hdl) {\n"
                "\t\t\tqmi_handle_release(clnt_hdl);\n"
                "\t\t\tvfree(clnt_hdl);\n"
                "\t\t}\n"
                "\t\tif (clnt_wq)\n"
                "\t\t\tdestroy_workqueue(clnt_wq);\n"
                "\t\tvfree(old_ctx);\n"
                "\t}\n",
            ),
            (
                "int ipa3_vote_for_bus_bw(uint32_t *bw_mbps)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tIPAWANDBG(\"Bus BW is %d\\n\", *bw_mbps);\n"
                "\n"
                "\tif (bw_mbps == NULL) {\n"
                "\t\tIPAWANERR(\"Bus BW is invalid\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "int ipa3_vote_for_bus_bw(uint32_t *bw_mbps)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (bw_mbps == NULL) {\n"
                "\t\tIPAWANERR(\"Bus BW is invalid\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tIPAWANDBG(\"Bus BW is %d\\n\", *bw_mbps);\n",
            ),
        ],
    )

    # =========================================================================
    # 19. IPA uC (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_uc.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_uc.c",
        "/* COS17_R4_IPA_UC_FIX */",
        "ipa_uc.c fix uc_memcpy sizeof(*cmd) OOB, event_ring bounds, uninit cmd, iounmap MHIP/USB, NULL checks",
        [
            (
                "\tering_rp = ipahal_read_reg_mn(IPA_UC_MAILBOX_m_n,\n"
                "\t\tIPA_UC_ERING_m, IPA_UC_ERING_n_r);\n"
                "\toffset = sizeof(struct eventElement_t);\n"
                "\tipa3_ctx->uc_ctx.ering_rp = ering_rp;\n"
                "\n"
                "\twhile (ipa3_ctx->uc_ctx.ering_rp_local != ering_rp) {\n",
                "\tif (!ipa3_ctx->uc_ctx.uc_event_ring_valid || /* COS17_R4_IPA_UC_FIX */\n"
                "\t    !ipa3_ctx->uc_ctx.event_ring.base ||\n"
                "\t    ipa3_ctx->uc_ctx.event_ring.size < sizeof(struct eventElement_t))\n"
                "\t\treturn;\n"
                "\tering_rp = ipahal_read_reg_mn(IPA_UC_MAILBOX_m_n,\n"
                "\t\tIPA_UC_ERING_m, IPA_UC_ERING_n_r);\n"
                "\toffset = sizeof(struct eventElement_t);\n"
                "\tif (ering_rp >= ipa3_ctx->uc_ctx.event_ring.size ||\n"
                "\t    (ering_rp % offset) != 0) {\n"
                "\t\tIPAERR_RL(\"invalid ering_rp=%u size=%u\\n\",\n"
                "\t\t\t  ering_rp, ipa3_ctx->uc_ctx.event_ring.size);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tipa3_ctx->uc_ctx.ering_rp = ering_rp;\n"
                "\n"
                "\twhile (ipa3_ctx->uc_ctx.ering_rp_local != ering_rp) {\n",
            ),
            (
                "\tif (0 > feature || IPA_HW_FEATURE_MAX <= feature) {\n"
                "\t\tIPAERR(\"Feature %u is invalid, not registering hdlrs\\n\",\n"
                "\t\t       feature);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (!hdlrs || (unsigned int)feature >= IPA_HW_FEATURE_MAX) {\n"
                "\t\tIPAERR(\"Feature %u or hdlrs invalid, not registering\\n\",\n"
                "\t\t       feature);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tconst struct ipa_gsi_ep_config *gsi_ep_info;\n"
                "\tunion IpaHwChkChEmptyCmdData_t cmd;\n",
                "\tconst struct ipa_gsi_ep_config *gsi_ep_info;\n"
                "\tunion IpaHwChkChEmptyCmdData_t cmd = { 0 };\n",
            ),
            (
                "int ipa3_uc_del_holb_monitor(uint16_t gsi_ch, uint8_t ee)\n"
                "{\n"
                "\tunion IpaDelHolbMonitorCmdData_t cmd;\n",
                "int ipa3_uc_del_holb_monitor(uint16_t gsi_ch, uint8_t ee)\n"
                "{\n"
                "\tunion IpaDelHolbMonitorCmdData_t cmd = { 0 };\n",
            ),
            (
                "\tIPADBG(\"dest 0x%pa src 0x%pa len %d\\n\", &dest, &src, len);\n"
                "\tmem.size = sizeof(cmd);\n",
                "\tIPADBG(\"dest 0x%pa src 0x%pa len %d\\n\", &dest, &src, len);\n"
                "\tmem.size = sizeof(*cmd);\n",
            ),
            (
                "\tcase IPA_HW_PROTOCOL_WDI3:\n"
                "\t\tiounmap(ipa3_ctx->wdi3_ctx.dbg_stats.uc_dbg_stats_mmio);\n"
                "\t\tipa3_ctx->wdi3_ctx.dbg_stats.uc_dbg_stats_mmio = NULL;\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tIPAERR(\"unknown protocols %d\\n\", prot_id);\n"
                "\t}\n",
                "\tcase IPA_HW_PROTOCOL_WDI3:\n"
                "\t\tif (ipa3_ctx->wdi3_ctx.dbg_stats.uc_dbg_stats_mmio) {\n"
                "\t\t\tiounmap(ipa3_ctx->wdi3_ctx.dbg_stats.uc_dbg_stats_mmio);\n"
                "\t\t\tipa3_ctx->wdi3_ctx.dbg_stats.uc_dbg_stats_mmio = NULL;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\tcase IPA_HW_PROTOCOL_MHIP:\n"
                "\t\tif (ipa3_ctx->mhip_ctx.dbg_stats.uc_dbg_stats_mmio) {\n"
                "\t\t\tiounmap(ipa3_ctx->mhip_ctx.dbg_stats.uc_dbg_stats_mmio);\n"
                "\t\t\tipa3_ctx->mhip_ctx.dbg_stats.uc_dbg_stats_mmio = NULL;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\tcase IPA_HW_PROTOCOL_USB:\n"
                "\t\tif (ipa3_ctx->usb_ctx.dbg_stats.uc_dbg_stats_mmio) {\n"
                "\t\t\tiounmap(ipa3_ctx->usb_ctx.dbg_stats.uc_dbg_stats_mmio);\n"
                "\t\t\tipa3_ctx->usb_ctx.dbg_stats.uc_dbg_stats_mmio = NULL;\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\tdefault:\n"
                "\t\tIPAERR(\"unknown protocols %d\\n\", prot_id);\n"
                "\t}\n",
            ),
            (
                "\tif (res) {\n"
                "\t\tIPAERR(\" faile to setup event ring 0x%x 0x%x, size %d\\n\",\n"
                "\t\t\tring_info->event.ring_base_pa,\n"
                "\t\t\tring_info->event.ring_base_pa_hi,\n"
                "\t\t\tring_info->event.ring_size);\n"
                "\t\tgoto free_cmd;\n"
                "\t}\n",
                "\tif (res) {\n"
                "\t\tIPAERR(\" faile to setup event ring 0x%x 0x%x, size %d\\n\",\n"
                "\t\t\tring_info->event.ring_base_pa,\n"
                "\t\t\tring_info->event.ring_base_pa_hi,\n"
                "\t\t\tring_info->event.ring_size);\n"
                "\t\tdma_free_coherent(ipa3_ctx->uc_pdev, ring->size,\n"
                "\t\t\tring->base, ring->phys_base);\n"
                "\t\tring->base = NULL;\n"
                "\t\tgoto free_cmd;\n"
                "\t}\n",
            ),
            (
                "int ipa3_set_wlan_tx_info(struct ipa_wdi_tx_info *info)\n"
                "{\n"
                "\tstruct ipa_flt_rt_stats stats;\n"
                "\tstruct ipacm_fnr_info fnr_info;\n"
                "\n"
                "\tmemset(&fnr_info, 0, sizeof(struct ipacm_fnr_info));\n",
                "int ipa3_set_wlan_tx_info(struct ipa_wdi_tx_info *info)\n"
                "{\n"
                "\tstruct ipa_flt_rt_stats stats;\n"
                "\tstruct ipacm_fnr_info fnr_info;\n"
                "\n"
                "\tif (!info)\n"
                "\t\treturn -EINVAL;\n"
                "\tmemset(&fnr_info, 0, sizeof(struct ipacm_fnr_info));\n",
            ),
        ],
    )

    # =========================================================================
    # 20. IPA uC NTN (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_uc_ntn.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_uc_ntn.c",
        "/* COS17_R4_IPA_UC_NTN_FIX */",
        "ipa_uc_ntn.c fix NULL ctx/outp/params, EP bounds OOB, SMMU unwind & ep->valid cleanup",
        [
            (
                "void ipa3_ntn_uc_dereg_rdyCB(void)\n"
                "{\n"
                "\tipa3_ctx->uc_ntn_ctx.uc_ready_cb = NULL;\n"
                "\tipa3_ctx->uc_ntn_ctx.priv = NULL;\n"
                "}\n",
                "void ipa3_ntn_uc_dereg_rdyCB(void)\n"
                "{\n"
                "\tif (!ipa3_ctx) /* COS17_R4_IPA_UC_NTN_FIX */\n"
                "\t\treturn;\n"
                "\tipa3_ctx->uc_ntn_ctx.uc_ready_cb = NULL;\n"
                "\tipa3_ctx->uc_ntn_ctx.priv = NULL;\n"
                "}\n",
            ),
            (
                "\tsmmu_domain = ipa3_get_smmu_domain();\n"
                "\tif (!smmu_domain) {\n"
                "\t\tIPAERR(\"invalid smmu domain\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tsmmu_domain = ipa3_get_smmu_domain();\n"
                "\tif (!smmu_domain) {\n"
                "\t\tIPAERR(\"invalid smmu domain\\n\");\n"
                "\t\tresult = -EINVAL;\n"
                "\t\tif (params->smmu_enabled)\n"
                "\t\t\tgoto fail_map_data_buff_smmu_enabled;\n"
                "\t\telse\n"
                "\t\t\tgoto fail_map_data_buff_smmu_disabled;\n"
                "\t}\n",
            ),
            (
                "\tif (in == NULL) {\n"
                "\t\tIPAERR(\"invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (in == NULL || outp == NULL) {\n"
                "\t\tIPAERR(\"invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "fail_disable_dp_dl:\n"
                "\tipa3_disable_data_path(ipa_ep_idx_dl);\n"
                "fail_smmu_unmap_dl:\n"
                "\tipa3_smmu_map_uc_ntn_pipes(&in->dl, false, true);\n"
                "\tunmapped = true;\n"
                "fail_disable_dp_ul:\n"
                "\tipa3_disable_data_path(ipa_ep_idx_ul);\n"
                "fail_smmu_unmap_ul:\n"
                "\tipa3_smmu_map_uc_ntn_pipes(&in->ul, false, !unmapped);\n"
                "fail:\n"
                "\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n",
                "fail_disable_dp_dl:\n"
                "\tipa3_disable_data_path(ipa_ep_idx_dl);\n"
                "fail_smmu_unmap_dl:\n"
                "\tipa3_smmu_map_uc_ntn_pipes(&in->dl, false, true);\n"
                "\tunmapped = true;\n"
                "fail_disable_dp_ul:\n"
                "\tep_dl->valid = 0;\n"
                "\tipa3_disable_data_path(ipa_ep_idx_ul);\n"
                "fail_smmu_unmap_ul:\n"
                "\tipa3_smmu_map_uc_ntn_pipes(&in->ul, false, !unmapped);\n"
                "fail:\n"
                "\tep_ul->valid = 0;\n"
                "\tIPA_ACTIVE_CLIENTS_DEC_SIMPLE();\n",
            ),
            (
                "\tIPADBG(\"ep_ul = %d\\n\", ipa_ep_idx_ul);\n"
                "\tIPADBG(\"ep_dl = %d\\n\", ipa_ep_idx_dl);\n"
                "\n"
                "\tep_ul = &ipa3_ctx->ep[ipa_ep_idx_ul];\n"
                "\tep_dl = &ipa3_ctx->ep[ipa_ep_idx_dl];\n",
                "\tIPADBG(\"ep_ul = %d\\n\", ipa_ep_idx_ul);\n"
                "\tIPADBG(\"ep_dl = %d\\n\", ipa_ep_idx_dl);\n"
                "\n"
                "\tif (!params || ipa_ep_idx_ul < 0 || ipa_ep_idx_ul >= IPA3_MAX_NUM_PIPES ||\n"
                "\t    ipa_ep_idx_dl < 0 || ipa_ep_idx_dl >= IPA3_MAX_NUM_PIPES) {\n"
                "\t\tIPAERR(\"invalid params or ep idx ul=%d dl=%d\\n\",\n"
                "\t\t       ipa_ep_idx_ul, ipa_ep_idx_dl);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tep_ul = &ipa3_ctx->ep[ipa_ep_idx_ul];\n"
                "\tep_dl = &ipa3_ctx->ep[ipa_ep_idx_dl];\n",
            ),
        ],
    )

    # =========================================================================
    # 21. IPA HAL Core (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipahal/ipahal.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipahal/ipahal.c",
        "/* COS17_R4_IPAHAL_FIX */",
        "ipahal.c fix NULL deref before check, u16 opcode -1 compare, CSUM exception name, regdumpbuf leak",
        [
            (
                "\t__stringify(IPAHAL_PKT_STATUS_EXCEPTION_NAT),\n"
                "\t__stringify(IPAHAL_PKT_STATUS_EXCEPTION_IPV6CT),\n"
                "};\n",
                "\t__stringify(IPAHAL_PKT_STATUS_EXCEPTION_NAT), /* COS17_R4_IPAHAL_FIX */\n"
                "\t__stringify(IPAHAL_PKT_STATUS_EXCEPTION_IPV6CT),\n"
                "\t__stringify(IPAHAL_PKT_STATUS_EXCEPTION_CSUM),\n"
                "};\n",
            ),
            (
                "\topcode = ipahal_imm_cmd_objs[ipahal_ctx->hw_type][cmd].opcode;\n"
                "\tif (opcode == -1) {\n",
                "\topcode = ipahal_imm_cmd_objs[ipahal_ctx->hw_type][cmd].opcode;\n"
                "\tif (opcode == (u16)-1) {\n",
            ),
            (
                "\tunion ipa_pkt_status_hw *hw_status =\n"
                "\t\t(union ipa_pkt_status_hw *)unparsed_status;\n"
                "\tbool is_ipv6;\n"
                "\n"
                "\tis_ipv6 = (hw_status->ipa_pkt.status_mask & 0x80) ? false : true;\n"
                "\tif (!unparsed_status || !status) {\n"
                "\t\tIPAHAL_ERR(\"Input Error: unparsed_status=%pK status=%pK\\n\",\n"
                "\t\t\tunparsed_status, status);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tunion ipa_pkt_status_hw *hw_status =\n"
                "\t\t(union ipa_pkt_status_hw *)unparsed_status;\n"
                "\tbool is_ipv6;\n"
                "\n"
                "\tif (!unparsed_status || !status) {\n"
                "\t\tIPAHAL_ERR(\"Input Error: unparsed_status=%pK status=%pK\\n\",\n"
                "\t\t\tunparsed_status, status);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tis_ipv6 = (hw_status->ipa_pkt.status_mask & 0x80) ? false : true;\n",
            ),
            (
                "u32 ipahal_pkt_status_get_size(void)\n"
                "{\n"
                "\treturn ipahal_pkt_status_objs[ipahal_ctx->hw_type].size;\n"
                "}\n",
                "u32 ipahal_pkt_status_get_size(void)\n"
                "{\n"
                "\tif (!ipahal_ctx)\n"
                "\t\treturn 0;\n"
                "\treturn ipahal_pkt_status_objs[ipahal_ctx->hw_type].size;\n"
                "}\n",
            ),
            (
                "void ipahal_destroy(void)\n"
                "{\n"
                "\tIPAHAL_DBG(\"Entry\\n\");\n"
                "\tipahal_fltrt_destroy();\n"
                "\tipahal_debugfs_remove();\n"
                "\tkfree(ipahal_ctx);\n"
                "\tipahal_ctx = NULL;\n"
                "}\n"
                "\n"
                "void ipahal_free_dma_mem(struct ipa_mem_buffer *mem)\n"
                "{\n"
                "\tif (likely(mem)) {\n"
                "\t\tdma_free_coherent(ipahal_ctx->ipa_pdev, mem->size, mem->base,\n"
                "\t\t\tmem->phys_base);\n",
                "void ipahal_destroy(void)\n"
                "{\n"
                "\tIPAHAL_DBG(\"Entry\\n\");\n"
                "\tif (!ipahal_ctx)\n"
                "\t\treturn;\n"
                "\tipahal_fltrt_destroy();\n"
                "\tipahal_debugfs_remove();\n"
                "\tif (ipahal_ctx->regdumpbuf)\n"
                "\t\tipc_log_context_destroy(ipahal_ctx->regdumpbuf);\n"
                "\tkfree(ipahal_ctx);\n"
                "\tipahal_ctx = NULL;\n"
                "}\n"
                "\n"
                "void ipahal_free_dma_mem(struct ipa_mem_buffer *mem)\n"
                "{\n"
                "\tif (likely(mem && mem->base && ipahal_ctx)) {\n"
                "\t\tdma_free_coherent(ipahal_ctx->ipa_pdev, mem->size, mem->base,\n"
                "\t\t\tmem->phys_base);\n",
            ),
        ],
    )

    # =========================================================================
    # 22. IPA HAL Reg (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipahal/ipahal_reg.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipahal/ipahal_reg.c",
        "/* COS17_R4_IPAHAL_REG_FIX */",
        "ipahal_reg.c fix v4.5+ aggr pkt_limit clamp ignored, BRESP_TOGGLE_IDLE shift/mask, QCNCM undefined mask",
        [
            (
                "\ttx->ipa_prod_prod_bresp_toggle_idle = IPA_GETFIELD_FROM_REG(val,\n"
                "\t\tIPA_STATE_TX_WRAPPER_IPA_PROD_BRESP_EMPTY_SHFT,\n"
                "\t\tIPA_STATE_TX_WRAPPER_IPA_PROD_BRESP_EMPTY_BMSK);\n",
                "\ttx->ipa_prod_prod_bresp_toggle_idle = IPA_GETFIELD_FROM_REG(val, /* COS17_R4_IPAHAL_REG_FIX */\n"
                "\t\tIPA_STATE_TX_WRAPPER_IPA_PROD_BRESP_TOGGLE_IDLE_SHFT,\n"
                "\t\tIPA_STATE_TX_WRAPPER_IPA_PROD_BRESP_TOGGLE_IDLE_BMSK);\n",
            ),
            (
                "\tIPA_SETFIELD_IN_REG(*val, qcncm->undefined,\n"
                "\t\t0, IPA_QCNCM_MODE_VAL_BMSK);\n",
                "\tIPA_SETFIELD_IN_REG(*val, qcncm->undefined,\n"
                "\t\t0, IPA_QCNCM_UNDEFINED1_BMSK);\n",
            ),
            (
                "\tpkt_limit = (ep_aggr->aggr_pkt_limit > max_pkt_limit) ?\n"
                "\t\tmax_pkt_limit : ep_aggr->aggr_pkt_limit;\n"
                "\tIPA_SETFIELD_IN_REG(*val, ep_aggr->aggr_pkt_limit,\n"
                "\t\tIPA_ENDP_INIT_AGGR_n_AGGR_PKT_LIMIT_SHFT_V4_5,\n"
                "\t\tIPA_ENDP_INIT_AGGR_n_AGGR_PKT_LIMIT_BMSK_V4_5);\n",
                "\tpkt_limit = (ep_aggr->aggr_pkt_limit > max_pkt_limit) ?\n"
                "\t\tmax_pkt_limit : ep_aggr->aggr_pkt_limit;\n"
                "\tIPA_SETFIELD_IN_REG(*val, pkt_limit,\n"
                "\t\tIPA_ENDP_INIT_AGGR_n_AGGR_PKT_LIMIT_SHFT_V4_5,\n"
                "\t\tIPA_ENDP_INIT_AGGR_n_AGGR_PKT_LIMIT_BMSK_V4_5);\n",
            ),
        ],
    )

    # =========================================================================
    # 23. RMNet IPA (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/rmnet_ipa.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/rmnet_ipa.c",
        "/* COS17_R4_RMNET_IPA_FIX */",
        "rmnet_ipa.c fix QMI filter rule OOB, GET_MTU copy_to_user, delete_lan_client OOB, xmit skb/PM, leaks",
        [
            (
                "\tif (ret || hdl_entry->status)\n"
                "\t\tIPAWANERR(\"ipa3_del_hdr failed\\n\");\n"
                "\telse\n"
                "\t\tIPAWANDBG(\"header deletion done\\n\");\n"
                "\n"
                "\trmnet_ipa3_ctx->qmap_hdr_hdl = 0;\n"
                "\tkfree(del_hdr);\n",
                "\tif (ret || hdl_entry->status) /* COS17_R4_RMNET_IPA_FIX */\n"
                "\t\tIPAWANERR(\"ipa3_del_hdr failed\\n\");\n"
                "\telse\n"
                "\t\tIPAWANDBG(\"header deletion done\\n\");\n"
                "\n"
                "\tkfree(del_hdr);\n",
            ),
            (
                "\tq6_ul_flt_rule_ptr->eq_attrib.num_ihl_offset_range_16 =\n"
                "\t\tflt_spec_ptr->filter_rule.num_ihl_offset_range_16;\n",
                "\tq6_ul_flt_rule_ptr->eq_attrib.num_ihl_offset_range_16 =\n"
                "\t\tmin_t(u8, flt_spec_ptr->filter_rule.num_ihl_offset_range_16,\n"
                "\t\t      IPA_IPFLTR_NUM_IHL_RANGE_16_EQNS);\n",
            ),
            (
                "\tq6_ul_flt_rule_ptr->eq_attrib.num_offset_meq_32 =\n"
                "\t\tflt_spec_ptr->filter_rule.num_offset_meq_32;\n",
                "\tq6_ul_flt_rule_ptr->eq_attrib.num_offset_meq_32 =\n"
                "\t\tmin_t(u8, flt_spec_ptr->filter_rule.num_offset_meq_32,\n"
                "\t\t      IPA_IPFLTR_NUM_MEQ_32_EQNS);\n",
            ),
            (
                "\tq6_ul_flt_rule_ptr->eq_attrib.num_ihl_offset_meq_32 =\n"
                "\t\tflt_spec_ptr->filter_rule.num_ihl_offset_meq_32;\n",
                "\tq6_ul_flt_rule_ptr->eq_attrib.num_ihl_offset_meq_32 =\n"
                "\t\tmin_t(u8, flt_spec_ptr->filter_rule.num_ihl_offset_meq_32,\n"
                "\t\t      IPA_IPFLTR_NUM_IHL_MEQ_32_EQNS);\n",
            ),
            (
                "\tq6_ul_flt_rule_ptr->eq_attrib.num_offset_meq_128 =\n"
                "\t\tflt_spec_ptr->filter_rule.num_offset_meq_128;\n",
                "\tq6_ul_flt_rule_ptr->eq_attrib.num_offset_meq_128 =\n"
                "\t\tmin_t(u8, flt_spec_ptr->filter_rule.num_offset_meq_128,\n"
                "\t\t      IPA_IPFLTR_NUM_MEQ_128_EQNS);\n",
            ),
            (
                "\t/* prevent multi-threads accessing rmnet_ipa3_ctx->num_q6_rules */\n"
                "\tmutex_lock(&rmnet_ipa3_ctx->add_mux_channel_lock);\n"
                "\tif (rule_req->filter_spec_ex_list_valid == true &&\n"
                "\t\trule_req->filter_spec_ex2_list_valid == false) {\n"
                "\t\trmnet_ipa3_ctx->num_q6_rules =\n"
                "\t\t\trule_req->filter_spec_ex_list_len;\n"
                "\t\tIPAWANDBG(\"Received (%d) install_flt_req_ex_list\\n\",\n"
                "\t\t\trmnet_ipa3_ctx->num_q6_rules);\n"
                "\t} else if (rule_req->filter_spec_ex2_list_valid == true &&\n"
                "\t\trule_req->filter_spec_ex_list_valid == false) {\n"
                "\t\trmnet_ipa3_ctx->num_q6_rules =\n"
                "\t\t\trule_req->filter_spec_ex2_list_len;\n",
                "\tif (!rmnet_ipa3_ctx || !ipa3_qmi_ctx || !rule_req)\n"
                "\t\treturn -EINVAL;\n"
                "\t/* prevent multi-threads accessing rmnet_ipa3_ctx->num_q6_rules */\n"
                "\tmutex_lock(&rmnet_ipa3_ctx->add_mux_channel_lock);\n"
                "\tif (rule_req->filter_spec_ex_list_valid == true &&\n"
                "\t\trule_req->filter_spec_ex2_list_valid == false) {\n"
                "\t\tif (rule_req->filter_spec_ex_list_len > MAX_NUM_Q6_RULE) {\n"
                "\t\t\tIPAWANERR(\"ex_list_len (%u) exceeds max (%d)\\n\",\n"
                "\t\t\t\trule_req->filter_spec_ex_list_len, MAX_NUM_Q6_RULE);\n"
                "\t\t\tgoto failure;\n"
                "\t\t}\n"
                "\t\trmnet_ipa3_ctx->num_q6_rules =\n"
                "\t\t\trule_req->filter_spec_ex_list_len;\n"
                "\t\tIPAWANDBG(\"Received (%d) install_flt_req_ex_list\\n\",\n"
                "\t\t\trmnet_ipa3_ctx->num_q6_rules);\n"
                "\t} else if (rule_req->filter_spec_ex2_list_valid == true &&\n"
                "\t\trule_req->filter_spec_ex_list_valid == false) {\n"
                "\t\tif (rule_req->filter_spec_ex2_list_len > MAX_NUM_Q6_RULE) {\n"
                "\t\t\tIPAWANERR(\"ex2_list_len (%u) exceeds max (%d)\\n\",\n"
                "\t\t\t\trule_req->filter_spec_ex2_list_len, MAX_NUM_Q6_RULE);\n"
                "\t\t\tgoto failure;\n"
                "\t\t}\n"
                "\t\trmnet_ipa3_ctx->num_q6_rules =\n"
                "\t\t\trule_req->filter_spec_ex2_list_len;\n",
            ),
            (
                "\tif ((strcmp(IPA_UPSTEAM_WLAN_IFACE_NAME, upstreamIface) == 0) ||\n"
                "\t\t(strcmp(IPA_UPSTEAM_WLAN1_IFACE_NAME, upstreamIface) == 0))\n"
                "\t\treturn IPA_UPSTEAM_WLAN;\n"
                "\telse\n"
                "\t\treturn MAX_NUM_OF_MUX_CHANNEL;\n",
                "\tif ((strcmp(IPA_UPSTEAM_WLAN_IFACE_NAME, upstreamIface) == 0) ||\n"
                "\t\t(strcmp(IPA_UPSTEAM_WLAN1_IFACE_NAME, upstreamIface) == 0))\n"
                "\t\treturn IPA_UPSTEAM_WLAN;\n"
                "\telse\n"
                "\t\treturn IPA_UPSTEAM_MAX;\n",
            ),
            (
                "\t\tpyld_sz = sizeof(struct ipa_ioc_ext_intf_prop);\n"
                "\t\text_ioc_properties = kmalloc(pyld_sz, GFP_KERNEL);\n",
                "\t\tpyld_sz = sizeof(struct ipa_ioc_ext_intf_prop);\n"
                "\t\text_ioc_properties = kzalloc(pyld_sz, GFP_KERNEL);\n",
            ),
            (
                "\tqmap_check = RMNET_MAP_GET_CD_BIT(skb);\n",
                "\tif (!pskb_may_pull(skb, IPA_QMAP_HEADER_LENGTH)) {\n"
                "\t\tdev_kfree_skb_any(skb);\n"
                "\t\tdev->stats.tx_dropped++;\n"
                "\t\treturn NETDEV_TX_OK;\n"
                "\t}\n"
                "\tqmap_check = RMNET_MAP_GET_CD_BIT(skb);\n",
            ),
            (
                "\tif (ret) {\n"
                "\t\tIPAWANERR(\"[%s] fatal: ipa pm activate failed %d\\n\",\n"
                "\t\t       dev->name, ret);\n"
                "\t\tdev_kfree_skb_any(skb);\n"
                "\t\tdev->stats.tx_dropped++;\n"
                "\t\tspin_unlock_irqrestore(&wwan_ptr->lock, flags);\n"
                "\t\treturn NETDEV_TX_OK;\n"
                "\t}\n",
                "\tif (ret) {\n"
                "\t\tIPAWANERR(\"[%s] fatal: ipa pm activate failed %d\\n\",\n"
                "\t\t       dev->name, ret);\n"
                "\t\tipa_pm_deferred_deactivate(rmnet_ipa3_ctx->q6_pm_hdl);\n"
                "\t\tdev_kfree_skb_any(skb);\n"
                "\t\tdev->stats.tx_dropped++;\n"
                "\t\tspin_unlock_irqrestore(&wwan_ptr->lock, flags);\n"
                "\t\treturn NETDEV_TX_OK;\n"
                "\t}\n",
            ),
            (
                "\t\tif (ret == -EPIPE) {\n"
                "\t\t\tIPAWANERR_RL(\"[%s] fatal: pipe is not valid\\n\",\n"
                "\t\t\t\tdev->name);\n"
                "\t\t\tdev_kfree_skb_any(skb);\n"
                "\t\t\tdev->stats.tx_dropped++;\n"
                "\t\t\treturn NETDEV_TX_OK;\n"
                "\t\t}\n",
                "\t\tif (ret == -EPIPE) {\n"
                "\t\t\tIPAWANERR_RL(\"[%s] fatal: pipe is not valid\\n\",\n"
                "\t\t\t\tdev->name);\n"
                "\t\t\tipa_pm_deferred_deactivate(rmnet_ipa3_ctx->pm_hdl);\n"
                "\t\t\tipa_pm_deferred_deactivate(rmnet_ipa3_ctx->q6_pm_hdl);\n"
                "\t\t\tdev_kfree_skb_any(skb);\n"
                "\t\t\tdev->stats.tx_dropped++;\n"
                "\t\t\treturn NETDEV_TX_OK;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\tIPAWANDBG(\"getting v6 MTU = %d\\n\", mux_channel[rmnet_index].mtu_v6);\n"
                "\t\t\text_ioctl_data.u.mtu_params.mtu_v6 =\n"
                "\t\t\t\tmux_channel[rmnet_index].mtu_v6;\n"
                "\t\t\tbreak;\n",
                "\t\t\tIPAWANDBG(\"getting v6 MTU = %d\\n\", mux_channel[rmnet_index].mtu_v6);\n"
                "\t\t\text_ioctl_data.u.mtu_params.mtu_v6 =\n"
                "\t\t\t\tmux_channel[rmnet_index].mtu_v6;\n"
                "\t\t\tif (copy_to_user(ifr->ifr_ifru.ifru_data,\n"
                "\t\t\t\t&ext_ioctl_data, sizeof(ext_ioctl_data)))\n"
                "\t\t\t\treturn -EFAULT;\n"
                "\t\t\tbreak;\n",
            ),
            (
                "\trc = ipa_send_msg(&msg_meta, coalesce_info, ipa3_wwan_msg_free_cb);\n"
                "\tif (rc) {\n"
                "\t\tIPAWANERR(\"ipa_send_msg failed: %d\\n\", rc);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\trc = ipa_send_msg(&msg_meta, coalesce_info, ipa3_wwan_msg_free_cb);\n"
                "\tif (rc) {\n"
                "\t\tIPAWANERR(\"ipa_send_msg failed: %d\\n\", rc);\n"
                "\t\tkfree(coalesce_info);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\trc = ipa_send_msg(&msg_meta, mtu_info, ipa3_wwan_msg_free_cb);\n"
                "\tif (rc) {\n"
                "\t\tIPAWANERR(\"ipa_send_msg failed: %d\\n\", rc);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\trc = ipa_send_msg(&msg_meta, mtu_info, ipa3_wwan_msg_free_cb);\n"
                "\tif (rc) {\n"
                "\t\tIPAWANERR(\"ipa_send_msg failed: %d\\n\", rc);\n"
                "\t\tkfree(mtu_info);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\tresult = ipa_pm_register(&pm_reg, &rmnet_ipa3_ctx->q6_teth_pm_hdl);\n"
                "\tif (result) {\n"
                "\t\tIPAERR(\"failed to create IPA PM client %d\\n\", result);\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void ipa3_q6_deregister_pm(void)\n"
                "{\n"
                "\tipa_pm_deactivate_sync(rmnet_ipa3_ctx->q6_pm_hdl);\n"
                "\tipa_pm_deregister(rmnet_ipa3_ctx->q6_pm_hdl);\n"
                "}\n",
                "\tresult = ipa_pm_register(&pm_reg, &rmnet_ipa3_ctx->q6_teth_pm_hdl);\n"
                "\tif (result) {\n"
                "\t\tIPAERR(\"failed to create IPA PM client %d\\n\", result);\n"
                "\t\tipa_pm_deregister(rmnet_ipa3_ctx->q6_pm_hdl);\n"
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static void ipa3_q6_deregister_pm(void)\n"
                "{\n"
                "\tipa_pm_deactivate_sync(rmnet_ipa3_ctx->q6_teth_pm_hdl);\n"
                "\tipa_pm_deregister(rmnet_ipa3_ctx->q6_teth_pm_hdl);\n"
                "\tipa_pm_deactivate_sync(rmnet_ipa3_ctx->q6_pm_hdl);\n"
                "\tipa_pm_deregister(rmnet_ipa3_ctx->q6_pm_hdl);\n"
                "}\n",
            ),
            (
                "\tIPAWANDBG(\"rmnet_ipa unregister_netdev started\\n\");\n"
                "\tunregister_netdev(IPA_NETDEV());\n"
                "\tIPAWANDBG(\"rmnet_ipa unregister_netdev completed\\n\");\n"
                "\tipa3_wwan_deregister_netdev_pm_client();\n"
                "\tcancel_work_sync(&ipa3_tx_wakequeue_work);\n"
                "\tcancel_delayed_work(&ipa_tether_stats_poll_wakequeue_work);\n"
                "\tif (IPA_NETDEV())\n"
                "\t\tfree_netdev(IPA_NETDEV());\n",
                "\tIPAWANDBG(\"rmnet_ipa unregister_netdev started\\n\");\n"
                "\tif (IPA_NETDEV())\n"
                "\t\tunregister_netdev(IPA_NETDEV());\n"
                "\tIPAWANDBG(\"rmnet_ipa unregister_netdev completed\\n\");\n"
                "\tipa3_wwan_deregister_netdev_pm_client();\n"
                "\tcancel_work_sync(&ipa3_tx_wakequeue_work);\n"
                "\tcancel_delayed_work_sync(&ipa_tether_stats_poll_wakequeue_work);\n"
                "\tif (IPA_NETDEV())\n"
                "\t\tfree_netdev(IPA_NETDEV());\n",
            ),
            (
                "\tif (num_counters != 2) {\n"
                "\t\tIPAWANERR(\"Only query 2 counters\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfnr_stats_sw.stats = (uint64_t)kcalloc(\n"
                "\t\tnum_counters,\n"
                "\t\tsizeof(struct ipa_flt_rt_stats),\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!fnr_stats_sw.stats) {\n"
                "\t\tIPAERR(\"Failed to allocate memory for query sw-stats\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\tif (num_counters != 2) {\n"
                "\t\tIPAWANERR(\"Only query 2 counters\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto free_stats;\n"
                "\t}\n"
                "\n"
                "\tfnr_stats_sw.stats = (uint64_t)kcalloc(\n"
                "\t\tnum_counters,\n"
                "\t\tsizeof(struct ipa_flt_rt_stats),\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!fnr_stats_sw.stats) {\n"
                "\t\tIPAERR(\"Failed to allocate memory for query sw-stats\\n\");\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto free_stats;\n"
                "\t}\n",
            ),
            (
                "\tkobject_uevent_env(&(IPA_NETDEV()->dev.kobj),\n"
                "\t\tKOBJ_CHANGE, envp);\n",
                "\tif (IPA_NETDEV())\n"
                "\t\tkobject_uevent_env(&(IPA_NETDEV()->dev.kobj),\n"
                "\t\t\tKOBJ_CHANGE, envp);\n",
            ),
            (
                "\tIPAWANDBG(\"Delete lan client info: %d, %d, %d\\n\",\n"
                "\t\trmnet_ipa3_ctx->tether_device[device_type].num_clients,\n"
                "\t\tlan_clnt_idx, device_type);\n"
                "\t/* Check if Device type is valid. */\n"
                "\n"
                "\tif (device_type >= IPACM_MAX_CLIENT_DEVICE_TYPES ||\n"
                "\t\tdevice_type < 0) {\n"
                "\t\tIPAWANERR(\"Invalid Device type: %d\\n\", device_type);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* Check if the request is to clean up all clients. */\n"
                "\tteth_ptr = &rmnet_ipa3_ctx->tether_device[device_type];\n"
                "\n"
                "\tif (lan_clnt_idx == 0xffffffff) {\n"
                "\t\t/* Reset the complete device info. */\n"
                "\t\tmemset(teth_ptr, 0,\n"
                "\t\t\t\tsizeof(struct ipa_tether_device_info));\n"
                "\t\tteth_ptr->ul_src_pipe = -1;\n"
                "\t\tfor (i = 0; i < IPA_MAX_NUM_HW_PATH_CLIENTS; i++)\n"
                "\t\t\tteth_ptr->lan_client[i].client_idx = -1;\n"
                "\t} else {\n"
                "\t\tlan_client = &teth_ptr->lan_client[lan_clnt_idx];\n",
                "\t/* Check if Device type is valid. */\n"
                "\tif ((unsigned int)device_type >= IPACM_MAX_CLIENT_DEVICE_TYPES) {\n"
                "\t\tIPAWANERR(\"Invalid Device type: %d\\n\", device_type);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tIPAWANDBG(\"Delete lan client info: %d, %d, %d\\n\",\n"
                "\t\trmnet_ipa3_ctx->tether_device[device_type].num_clients,\n"
                "\t\tlan_clnt_idx, device_type);\n"
                "\n"
                "\t/* Check if the request is to clean up all clients. */\n"
                "\tteth_ptr = &rmnet_ipa3_ctx->tether_device[device_type];\n"
                "\n"
                "\tif (lan_clnt_idx == -1) {\n"
                "\t\t/* Reset the complete device info. */\n"
                "\t\tmemset(teth_ptr, 0,\n"
                "\t\t\t\tsizeof(struct ipa_tether_device_info));\n"
                "\t\tteth_ptr->ul_src_pipe = -1;\n"
                "\t\tfor (i = 0; i < IPA_MAX_NUM_HW_PATH_CLIENTS; i++)\n"
                "\t\t\tteth_ptr->lan_client[i].client_idx = -1;\n"
                "\t} else {\n"
                "\t\tif (lan_clnt_idx < 0 ||\n"
                "\t\t    lan_clnt_idx >= IPA_MAX_NUM_HW_PATH_CLIENTS) {\n"
                "\t\t\tIPAWANERR(\"Invalid lan_clnt_idx: %d\\n\", lan_clnt_idx);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tlan_client = &teth_ptr->lan_client[lan_clnt_idx];\n",
            ),
            (
                "void ipa3_wwan_cleanup(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tplatform_driver_unregister(&rmnet_ipa_driver);\n",
                "void ipa3_wwan_cleanup(void)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tif (!rmnet_ipa3_ctx)\n"
                "\t\treturn;\n"
                "\tplatform_driver_unregister(&rmnet_ipa_driver);\n",
            ),
        ],
    )

    # =========================================================================
    # 24. Teth Bridge (techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/teth_bridge.c)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/teth_bridge.c",
        "/* COS17_R4_TETH_BRIDGE_FIX */",
        "teth_bridge.c fix NULL ctx, PM activate unwind, class_create IS_ERR & class_destroy leak",
        [
            (
                "\treg_params.name = \"MODEM (USB RMNET)\";\n"
                "\treg_params.group = IPA_PM_GROUP_MODEM;\n"
                "\treg_params.skip_clk_vote = true;\n"
                "\tres = ipa_pm_register(&reg_params,\n"
                "\t\t&ipa3_teth_ctx->modem_pm_hdl);\n"
                "\tif (res) {\n"
                "\t\tTETH_ERR(\"fail to register with PM %d\\n\", res);\n"
                "\t\treturn res;\n"
                "\t}\n"
                "\t/* vote for turbo in case of MHIP channels*/\n"
                "\tif (ipa3_is_apq())\n"
                "\t\tres = ipa_pm_set_throughput(ipa3_teth_ctx->modem_pm_hdl,\n"
                "\t\t\t5200);\n"
                "\tres = ipa_pm_activate_sync(ipa3_teth_ctx->modem_pm_hdl);\n",
                "\tif (!ipa3_teth_ctx) /* COS17_R4_TETH_BRIDGE_FIX */\n"
                "\t\treturn -ENODEV;\n"
                "\treg_params.name = \"MODEM (USB RMNET)\";\n"
                "\treg_params.group = IPA_PM_GROUP_MODEM;\n"
                "\treg_params.skip_clk_vote = true;\n"
                "\tres = ipa_pm_register(&reg_params,\n"
                "\t\t&ipa3_teth_ctx->modem_pm_hdl);\n"
                "\tif (res) {\n"
                "\t\tTETH_ERR(\"fail to register with PM %d\\n\", res);\n"
                "\t\treturn res;\n"
                "\t}\n"
                "\t/* vote for turbo in case of MHIP channels*/\n"
                "\tif (ipa3_is_apq())\n"
                "\t\tres = ipa_pm_set_throughput(ipa3_teth_ctx->modem_pm_hdl,\n"
                "\t\t\t5200);\n"
                "\tres = ipa_pm_activate_sync(ipa3_teth_ctx->modem_pm_hdl);\n"
                "\tif (res) {\n"
                "\t\tipa_pm_deregister(ipa3_teth_ctx->modem_pm_hdl);\n"
                "\t\tipa3_teth_ctx->modem_pm_hdl = ~0;\n"
                "\t}\n",
            ),
            (
                "\tipa3_teth_ctx->class = class_create(THIS_MODULE, TETH_BRIDGE_DRV_NAME);\n"
                "\n"
                "\tres = alloc_chrdev_region(&ipa3_teth_ctx->dev_num, 0, 1,\n",
                "\tipa3_teth_ctx->class = class_create(THIS_MODULE, TETH_BRIDGE_DRV_NAME);\n"
                "\tif (IS_ERR(ipa3_teth_ctx->class)) {\n"
                "\t\tTETH_ERR(\"class_create err.\\n\");\n"
                "\t\tres = PTR_ERR(ipa3_teth_ctx->class);\n"
                "\t\tipa3_teth_ctx->class = NULL;\n"
                "\t\tgoto fail_alloc_chrdev_region;\n"
                "\t}\n"
                "\n"
                "\tres = alloc_chrdev_region(&ipa3_teth_ctx->dev_num, 0, 1,\n",
            ),
            (
                "fail_alloc_chrdev_region:\n"
                "\tkfree(ipa3_teth_ctx);\n",
                "fail_alloc_chrdev_region:\n"
                "\tif (!IS_ERR_OR_NULL(ipa3_teth_ctx->class))\n"
                "\t\tclass_destroy(ipa3_teth_ctx->class);\n"
                "\tkfree(ipa3_teth_ctx);\n",
            ),
        ],
    )
