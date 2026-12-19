"""Round 6 Wave 2 deep semantic audit patches: Qualcomm Video / Iris2 / Venus VIDC (19/19 .o audited, 16 fixed, 3 clean)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 6 Wave 2 techpack/video/msm/vidc/ audit fixes."""
    # =========================================================================
    # 1. techpack/video/msm/vidc/hfi_common.c (21 hunks; preserves COS17_VIDC_HFI_IOREMAP_RESET_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/hfi_common.c",
        "/* COS17_R6_VIDC_HFI_COMMON_FIX */",
        "hfi_common.c fix compression fallback div0, queue idx/pkt/subcache OOB, reverse unwinds, smem ERR_PTR, teardown UAF",
        [
            (
                "\tWARN(true, \"Shouldn't be here, LUT possibly corrupted?\\n\");\n"
                "\treturn FP_ZERO; /* impossible */\n",
                "\tWARN(true, \"Shouldn't be here, LUT possibly corrupted?\\n\"); /* COS17_R6_VIDC_HFI_COMMON_FIX */\n"
                "\treturn FP_ONE; /* fallback avoids div-by-zero */\n",
            ),
            (
                "\tchar row[3 * 32];\n"
                "\n"
                "\tfor (c = 0; c * row_size < packet_size; ++c) {\n",
                "\tchar row[3 * 32];\n"
                "\n"
                "\tif (packet_size > VIDC_IFACEQ_VAR_HUGE_PKT_SIZE)\n"
                "\t\tpacket_size = VIDC_IFACEQ_VAR_HUGE_PKT_SIZE;\n"
                "\n"
                "\tfor (c = 0; c * row_size < packet_size; ++c) {\n",
            ),
            (
                "err_reg_handoff_failed:\n"
                "\tvenus_hfi_for_each_regulator_reverse_continue(device, rinfo, c)\n"
                "\t\t__acquire_regulator(rinfo, device, sid);\n",
                "err_reg_handoff_failed:\n"
                "\tif (c > 0)\n"
                "\t\tvenus_hfi_for_each_regulator_reverse_continue(device, rinfo, c - 1)\n"
                "\t\t\t__acquire_regulator(rinfo, device, sid);\n",
            ),
            (
                "\tpacket_size_in_words = (*(u32 *)packet) >> 2;\n"
                "\tif (!packet_size_in_words || packet_size_in_words >\n"
                "\t\tqinfo->q_array.mem_size>>2) {\n"
                "\t\ts_vpr_e(sid, \"Invalid packet size\\n\");\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n"
                "\n"
                "\tread_idx = queue->qhdr_read_idx;\n"
                "\twrite_idx = queue->qhdr_write_idx;\n"
                "\n"
                "\tempty_space = (write_idx >=  read_idx) ?\n",
                "\tpacket_size_in_words = (*(u32 *)packet) >> 2;\n"
                "\tif (!packet_size_in_words || ((*(u32 *)packet) & 0x3) ||\n"
                "\t\tpacket_size_in_words >= (qinfo->q_array.mem_size >> 2)) {\n"
                "\t\ts_vpr_e(sid, \"Invalid packet size\\n\");\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n"
                "\n"
                "\tread_idx = queue->qhdr_read_idx;\n"
                "\twrite_idx = queue->qhdr_write_idx;\n"
                "\tif (read_idx >= (qinfo->q_array.mem_size >> 2) ||\n"
                "\t\twrite_idx >= (qinfo->q_array.mem_size >> 2)) {\n"
                "\t\ts_vpr_e(sid, \"Invalid queue index: r=%u w=%u\\n\",\n"
                "\t\t\tread_idx, write_idx);\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n"
                "\n"
                "\tempty_space = (write_idx >=  read_idx) ?\n",
            ),
            (
                "\tread_ptr = (u32 *)((qinfo->q_array.align_virtual_addr) +\n"
                "\t\t\t\t(read_idx << 2));\n"
                "\tif (read_ptr < (u32 *)qinfo->q_array.align_virtual_addr ||\n"
                "\t    read_ptr > (u32 *)(qinfo->q_array.align_virtual_addr +\n"
                "\t    qinfo->q_array.mem_size - sizeof(*read_ptr))) {\n"
                "\t\td_vpr_e(\"Invalid read index\\n\");\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n"
                "\n"
                "\tpacket_size_in_words = (*read_ptr) >> 2;\n"
                "\tif (!packet_size_in_words) {\n"
                "\t\td_vpr_e(\"Zero packet size\\n\");\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n"
                "\n"
                "\tnew_read_idx = read_idx + packet_size_in_words;\n"
                "\tif (((packet_size_in_words << 2) <= VIDC_IFACEQ_VAR_HUGE_PKT_SIZE) &&\n"
                "\t\tread_idx <= (qinfo->q_array.mem_size >> 2)) {\n",
                "\tif (read_idx >= (qinfo->q_array.mem_size >> 2) ||\n"
                "\t\twrite_idx >= (qinfo->q_array.mem_size >> 2)) {\n"
                "\t\td_vpr_e(\"Invalid queue index: r=%u w=%u\\n\",\n"
                "\t\t\tread_idx, write_idx);\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n"
                "\n"
                "\tread_ptr = (u32 *)((qinfo->q_array.align_virtual_addr) +\n"
                "\t\t\t\t(read_idx << 2));\n"
                "\tif (read_ptr < (u32 *)qinfo->q_array.align_virtual_addr ||\n"
                "\t    read_ptr > (u32 *)(qinfo->q_array.align_virtual_addr +\n"
                "\t    qinfo->q_array.mem_size - sizeof(*read_ptr))) {\n"
                "\t\td_vpr_e(\"Invalid read index\\n\");\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n"
                "\n"
                "\tpacket_size_in_words = (*read_ptr) >> 2;\n"
                "\tif (!packet_size_in_words || ((*read_ptr) & 0x3)) {\n"
                "\t\td_vpr_e(\"Invalid packet size: %u\\n\", *read_ptr);\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n"
                "\n"
                "\tnew_read_idx = read_idx + packet_size_in_words;\n"
                "\tif (packet_size_in_words <= (VIDC_IFACEQ_VAR_HUGE_PKT_SIZE >> 2) &&\n"
                "\t\tpacket_size_in_words < (qinfo->q_array.mem_size >> 2) &&\n"
                "\t\tread_idx < (qinfo->q_array.mem_size >> 2)) {\n",
            ),
            (
                "\tif ((msm_vidc_debug & VIDC_PKT) &&\n"
                "\t\t!(queue->qhdr_type & HFI_Q_ID_CTRL_TO_HOST_DEBUG_Q)) {\n"
                "\t\tsid = *((u32 *)packet + 2);\n"
                "\t\ts_vpr_t(sid, \"%s: %pK\\n\", __func__, qinfo);\n"
                "\t\t__dump_packet(packet, sid);\n"
                "\t}\n",
                "\tif (!rc && (msm_vidc_debug & VIDC_PKT) &&\n"
                "\t\t!(queue->qhdr_type & HFI_Q_ID_CTRL_TO_HOST_DEBUG_Q)) {\n"
                "\t\tsid = (packet_size_in_words >= 3) ?\n"
                "\t\t\t*((u32 *)packet + 2) : DEFAULT_SID;\n"
                "\t\ts_vpr_t(sid, \"%s: %pK\\n\", __func__, qinfo);\n"
                "\t\t__dump_packet(packet, sid);\n"
                "\t}\n",
            ),
            (
                "\tstruct cx_ipeak_client *ipeak = device->res->cx_ipeak_context;\n"
                "\tstruct clk *clk = cl->clk;\n"
                "\n"
                "\tif (ipeak && device->clk_freq < threshold_freq && rate >= threshold_freq) {\n"
                "\t\trc = cx_ipeak_update(ipeak, true);\n"
                "\t\tif (rc) {\n"
                "\t\t\ts_vpr_e(sid, \"%s: cx_ipeak_update failed!\\n\", __func__);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\ts_vpr_p(sid,\n"
                "\t\t\t\"cx_ipeak_update: up, clk freq = %lu rate = %lu threshold_freq = %lu\\n\",\n"
                "\t\t\tdevice->clk_freq, rate, threshold_freq);\n"
                "\t}\n"
                "\n"
                "\trc = clk_set_rate(clk, rate);\n"
                "\tif (rc) {\n"
                "\t\ts_vpr_e(sid,\n"
                "\t\t\t\"%s: Failed to set clock rate %llu %s: %d\\n\",\n"
                "\t\t\t__func__, rate, cl->name, rc);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tstruct cx_ipeak_client *ipeak = device->res->cx_ipeak_context;\n"
                "\tstruct clk *clk = cl->clk;\n"
                "\tbool ipeak_up = false;\n"
                "\n"
                "\tif (ipeak && device->clk_freq < threshold_freq && rate >= threshold_freq) {\n"
                "\t\trc = cx_ipeak_update(ipeak, true);\n"
                "\t\tif (rc) {\n"
                "\t\t\ts_vpr_e(sid, \"%s: cx_ipeak_update failed!\\n\", __func__);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tipeak_up = true;\n"
                "\t\ts_vpr_p(sid,\n"
                "\t\t\t\"cx_ipeak_update: up, clk freq = %lu rate = %lu threshold_freq = %lu\\n\",\n"
                "\t\t\tdevice->clk_freq, rate, threshold_freq);\n"
                "\t}\n"
                "\n"
                "\trc = clk_set_rate(clk, rate);\n"
                "\tif (rc) {\n"
                "\t\ts_vpr_e(sid,\n"
                "\t\t\t\"%s: Failed to set clock rate %llu %s: %d\\n\",\n"
                "\t\t\t__func__, rate, cl->name, rc);\n"
                "\t\tif (ipeak_up)\n"
                "\t\t\tcx_ipeak_update(ipeak, false);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\tallowed_clks_tbl = device->res->allowed_clks_tbl;\n"
                "\trate = device->clk_freq ? device->clk_freq :\n"
                "\t\tallowed_clks_tbl[0].clock_rate;\n",
                "\tallowed_clks_tbl = device->res->allowed_clks_tbl;\n"
                "\tif (!device->clk_freq && (!allowed_clks_tbl ||\n"
                "\t\t!device->res->allowed_clks_tbl_size)) {\n"
                "\t\ts_vpr_e(sid, \"%s: empty allowed_clks_tbl\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\trate = device->clk_freq ? device->clk_freq :\n"
                "\t\tallowed_clks_tbl[0].clock_rate;\n",
            ),
            (
                "static void venus_hfi_pm_handler(struct work_struct *work)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct venus_hfi_device *device = list_first_entry(\n"
                "\t\t\t&hal_ctxt.dev_head, struct venus_hfi_device, list);\n",
                "static void venus_hfi_pm_handler(struct work_struct *work)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct venus_hfi_device *device = list_first_entry_or_null(\n"
                "\t\t\t&hal_ctxt.dev_head, struct venus_hfi_device, list);\n",
            ),
            (
                "\t\tif (vsfr->bufSize != device->sfr.mem_size) {\n"
                "\t\t\td_vpr_e(\"Invalid SFR buf size %d actual %d\\n\",\n"
                "\t\t\t\tvsfr->bufSize, device->sfr.mem_size);\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
                "\t\tif (vsfr->bufSize != device->sfr.mem_size ||\n"
                "\t\t\tvsfr->bufSize <= sizeof(u32)) {\n"
                "\t\t\td_vpr_e(\"Invalid SFR buf size %d actual %d\\n\",\n"
                "\t\t\t\tvsfr->bufSize, device->sfr.mem_size);\n"
                "\t\t\treturn;\n"
                "\t\t}\n",
            ),
            (
                "static void venus_hfi_core_work_handler(struct work_struct *work)\n"
                "{\n"
                "\tstruct venus_hfi_device *device = list_first_entry(\n"
                "\t\t&hal_ctxt.dev_head, struct venus_hfi_device, list);\n"
                "\tint num_responses = 0, i = 0;\n"
                "\tu32 intr_status;\n"
                "\n"
                "\tmutex_lock(&device->lock);\n",
                "static void venus_hfi_core_work_handler(struct work_struct *work)\n"
                "{\n"
                "\tstruct venus_hfi_device *device = list_first_entry_or_null(\n"
                "\t\t&hal_ctxt.dev_head, struct venus_hfi_device, list);\n"
                "\tint num_responses = 0, i = 0;\n"
                "\tu32 intr_status;\n"
                "\n"
                "\tif (!device) {\n"
                "\t\td_vpr_e(\"%s: NULL device\\n\", __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&device->lock);\n",
            ),
            (
                "error_irq_fail:\n"
                "\tkfree(hal);\n"
                "err_core_init:\n",
                "error_irq_fail:\n"
                "\tdevice->hal_data = NULL;\n"
                "\tif (hal->register_base)\n"
                "\t\tdevm_iounmap(&res->pdev->dev, hal->register_base);\n"
                "\tkfree(hal);\n"
                "err_core_init:\n",
            ),
            (
                "fail_clk_enable:\n"
                "\tvenus_hfi_for_each_clock_reverse_continue(device, cl, c) {\n"
                "\t\ts_vpr_e(sid, \"Clock: %s disable and unprepare\\n\",\n"
                "\t\t\tcl->name);\n"
                "\t\tclk_disable_unprepare(cl->clk);\n"
                "\t}\n",
                "fail_clk_enable:\n"
                "\tif (c > 0) {\n"
                "\t\tvenus_hfi_for_each_clock_reverse_continue(device, cl, c - 1) {\n"
                "\t\t\ts_vpr_e(sid, \"Clock: %s disable and unprepare\\n\",\n"
                "\t\t\t\tcl->name);\n"
                "\t\t\tclk_disable_unprepare(cl->clk);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\trc = __init_subcaches(device);\n"
                "\tif (rc)\n"
                "\t\td_vpr_e(\"Failed to init subcaches: %d\\n\", rc);\n"
                "\n"
                "\treturn rc;\n"
                "\n"
                "err_init_reset_clk:\n"
                "err_init_bus:\n"
                "\t__deinit_clocks(device);\n",
                "\trc = __init_subcaches(device);\n"
                "\tif (rc) {\n"
                "\t\td_vpr_e(\"Failed to init subcaches: %d\\n\", rc);\n"
                "\t\tgoto err_init_subcaches;\n"
                "\t}\n"
                "\n"
                "\treturn rc;\n"
                "\n"
                "err_init_subcaches:\n"
                "\t__deinit_bus(device);\n"
                "err_init_reset_clk:\n"
                "err_init_bus:\n"
                "\t__deinit_clocks(device);\n",
            ),
            (
                "\tlist_for_each_entry(cb, &device->res->context_banks, list) {\n"
                "\t\tif (!strcmp(cb->name, \"venus_ns\")) {\n",
                "\tlist_for_each_entry(cb, &device->res->context_banks, list) {\n"
                "\t\tif (!cb->name)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (!strcmp(cb->name, \"venus_ns\")) {\n",
            ),
            (
                "err_reg_enable_failed:\n"
                "\tvenus_hfi_for_each_regulator_reverse_continue(device, rinfo, c)\n"
                "\t\t__disable_regulator(rinfo, device);\n",
                "err_reg_enable_failed:\n"
                "\tif (c > 0)\n"
                "\t\tvenus_hfi_for_each_regulator_reverse_continue(device, rinfo, c - 1)\n"
                "\t\t\t__disable_regulator(rinfo, device);\n",
            ),
            (
                "\tvenus_hfi_for_each_subcache(device, sinfo) {\n"
                "\t\tif (sinfo->isactive) {\n"
                "\t\t\tsc_res[c].size = sinfo->subcache->slice_size;\n"
                "\t\t\tsc_res[c].sc_id = sinfo->subcache->slice_id;\n"
                "\t\t\tc++;\n"
                "\t\t}\n"
                "\t}\n",
                "\tvenus_hfi_for_each_subcache(device, sinfo) {\n"
                "\t\tif (sinfo->isactive && sinfo->subcache) {\n"
                "\t\t\tif (c >= (sizeof(resource) -\n"
                "\t\t\t\toffsetof(struct hfi_resource_syscache_info_type,\n"
                "\t\t\t\t\trg_subcache_entries)) / sizeof(*sc_res)) {\n"
                "\t\t\t\ts_vpr_e(sid, \"%s: too many subcaches\\n\", __func__);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tsc_res[c].size = sinfo->subcache->slice_size;\n"
                "\t\t\tsc_res[c].sc_id = sinfo->subcache->slice_id;\n"
                "\t\t\tc++;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tvenus_hfi_for_each_subcache_reverse(device, sinfo) {\n"
                "\t\tif (sinfo->isset) {\n"
                "\t\t\t/* Update the entry */\n"
                "\t\t\tsc_res[c].size = sinfo->subcache->slice_size;\n"
                "\t\t\tsc_res[c].sc_id = sinfo->subcache->slice_id;\n"
                "\t\t\tc++;\n"
                "\t\t\tsinfo->isset = false;\n"
                "\t\t}\n"
                "\t}\n",
                "\tvenus_hfi_for_each_subcache_reverse(device, sinfo) {\n"
                "\t\tif (sinfo->isset && sinfo->subcache) {\n"
                "\t\t\tif (c >= (sizeof(resource) -\n"
                "\t\t\t\toffsetof(struct hfi_resource_syscache_info_type,\n"
                "\t\t\t\t\trg_subcache_entries)) / sizeof(*sc_res)) {\n"
                "\t\t\t\ts_vpr_e(sid, \"%s: too many subcaches\\n\", __func__);\n"
                "\t\t\t\tsinfo->isset = false;\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\t\t\t/* Update the entry */\n"
                "\t\t\tsc_res[c].size = sinfo->subcache->slice_size;\n"
                "\t\t\tsc_res[c].sc_id = sinfo->subcache->slice_id;\n"
                "\t\t\tc++;\n"
                "\t\t\tsinfo->isset = false;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tsmem_table_ptr = qcom_smem_get(QCOM_SMEM_HOST_ANY,\n"
                "\t\t\tSMEM_IMAGE_VERSION_TABLE, &smem_block_size);\n"
                "\tif (smem_table_ptr &&\n"
                "\t\t\t((smem_image_index_venus +\n"
                "\t\t\t  VENUS_VERSION_LENGTH) <= smem_block_size))\n",
                "\tsmem_table_ptr = qcom_smem_get(QCOM_SMEM_HOST_ANY,\n"
                "\t\t\tSMEM_IMAGE_VERSION_TABLE, &smem_block_size);\n"
                "\tif (!IS_ERR_OR_NULL(smem_table_ptr) &&\n"
                "\t\t\t((smem_image_index_venus +\n"
                "\t\t\t  VENUS_VERSION_LENGTH) <= smem_block_size))\n",
            ),
            (
                "err_cleanup:\n"
                "\tif (hdevice->vidc_workq)\n"
                "\t\tdestroy_workqueue(hdevice->vidc_workq);\n"
                "\tkfree(hdevice->response_pkt);\n"
                "\tkfree(hdevice->raw_packet);\n"
                "\treturn NULL;\n",
                "err_cleanup:\n"
                "\tif (hdevice->vidc_workq) {\n"
                "\t\tdestroy_workqueue(hdevice->vidc_workq);\n"
                "\t\thdevice->vidc_workq = NULL;\n"
                "\t}\n"
                "\tif (hdevice->hal_data) {\n"
                "\t\tfree_irq(hdevice->hal_data->irq, hdevice);\n"
                "\t\tif (hdevice->hal_data->register_base)\n"
                "\t\t\tdevm_iounmap(&res->pdev->dev,\n"
                "\t\t\t\thdevice->hal_data->register_base);\n"
                "\t\tkfree(hdevice->hal_data);\n"
                "\t\thdevice->hal_data = NULL;\n"
                "\t}\n"
                "\tkfree(hdevice->response_pkt);\n"
                "\thdevice->response_pkt = NULL;\n"
                "\tkfree(hdevice->raw_packet);\n"
                "\thdevice->raw_packet = NULL;\n"
                "\treturn NULL;\n",
            ),
            (
                "\tdev = (struct venus_hfi_device *) device;\n"
                "\n"
                "\tlist_for_each_entry_safe(close, tmp, &hal_ctxt.dev_head, list) {\n"
                "\t\tif (close->hal_data->irq == dev->hal_data->irq) {\n"
                "\t\t\thal_ctxt.dev_count--;\n"
                "\t\t\tlist_del(&close->list);\n"
                "\t\t\tmutex_destroy(&close->lock);\n"
                "\t\t\tdestroy_workqueue(close->vidc_workq);\n"
                "\t\t\tdestroy_workqueue(close->venus_pm_workq);\n"
                "\t\t\tfree_irq(dev->hal_data->irq, close);\n"
                "\t\t\tiounmap(dev->hal_data->register_base);\n"
                "\t\t\tkfree(close->hal_data);\n"
                "\t\t\tkfree(close->response_pkt);\n"
                "\t\t\tkfree(close->raw_packet);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
                "\tdev = (struct venus_hfi_device *) device;\n"
                "\tif (!dev->hal_data)\n"
                "\t\treturn;\n"
                "\n"
                "\tlist_for_each_entry_safe(close, tmp, &hal_ctxt.dev_head, list) {\n"
                "\t\tif (close->hal_data &&\n"
                "\t\t\tclose->hal_data->irq == dev->hal_data->irq) {\n"
                "\t\t\tfree_irq(close->hal_data->irq, close);\n"
                "\t\t\thal_ctxt.dev_count--;\n"
                "\t\t\tlist_del(&close->list);\n"
                "\t\t\tcancel_work_sync(&venus_hfi_work);\n"
                "\t\t\tcancel_delayed_work_sync(&venus_hfi_pm_work);\n"
                "\t\t\tif (close->vidc_workq) {\n"
                "\t\t\t\tdestroy_workqueue(close->vidc_workq);\n"
                "\t\t\t\tclose->vidc_workq = NULL;\n"
                "\t\t\t}\n"
                "\t\t\tif (close->venus_pm_workq) {\n"
                "\t\t\t\tdestroy_workqueue(close->venus_pm_workq);\n"
                "\t\t\t\tclose->venus_pm_workq = NULL;\n"
                "\t\t\t}\n"
                "\t\t\tmutex_destroy(&close->lock);\n"
                "\t\t\tif (close->res && close->res->pdev &&\n"
                "\t\t\t\tclose->hal_data->register_base)\n"
                "\t\t\t\tdevm_iounmap(&close->res->pdev->dev,\n"
                "\t\t\t\t\tclose->hal_data->register_base);\n"
                "\t\t\tkfree(close->hal_data);\n"
                "\t\t\tclose->hal_data = NULL;\n"
                "\t\t\tkfree(close->response_pkt);\n"
                "\t\t\tclose->response_pkt = NULL;\n"
                "\t\t\tkfree(close->raw_packet);\n"
                "\t\t\tclose->raw_packet = NULL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. techpack/video/msm/vidc/hfi_packetization.c (7 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/hfi_packetization.c",
        "/* COS17_R6_VIDC_HFI_PKT_FIX */",
        "hfi_packetization.c fix packet stack OOB bounds, buff[i] indexing, NULL pointer guards",
        [
            (
                "\t\tpkt->resource_type = HFI_RESOURCE_SYSCACHE;\n"
                "\t\thfi_sc_info->num_entries = res_sc_info->num_entries;\n"
                "\n"
                "\t\tpkt->size += (sizeof(struct hfi_resource_subcache_type))\n"
                "\t\t\t\t * hfi_sc_info->num_entries;\n",
                "\t\tif (res_sc_info->num_entries > /* COS17_R6_VIDC_HFI_PKT_FIX */\n"
                "\t\t\t(VIDC_IFACEQ_VAR_SMALL_PKT_SIZE - pkt->size) /\n"
                "\t\t\tsizeof(struct hfi_resource_subcache_type)) {\n"
                "\t\t\td_vpr_e(\"Too many subcache entries: %u\\n\",\n"
                "\t\t\t\tres_sc_info->num_entries);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tpkt->resource_type = HFI_RESOURCE_SYSCACHE;\n"
                "\t\thfi_sc_info->num_entries = res_sc_info->num_entries;\n"
                "\n"
                "\t\tpkt->size += (sizeof(struct hfi_resource_subcache_type))\n"
                "\t\t\t\t * hfi_sc_info->num_entries;\n",
            ),
            (
                "int create_pkt_cmd_sys_ubwc_config(\n"
                "\t\tstruct hfi_cmd_sys_set_property_packet *pkt,\n"
                "\t\tstruct msm_vidc_ubwc_config_data *ubwc_config)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct hfi_cmd_sys_set_ubwc_config_packet_type *hfi;\n"
                "\n"
                "\tif (!pkt)\n"
                "\t\treturn -EINVAL;\n",
                "int create_pkt_cmd_sys_ubwc_config(\n"
                "\t\tstruct hfi_cmd_sys_set_property_packet *pkt,\n"
                "\t\tstruct msm_vidc_ubwc_config_data *ubwc_config)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct hfi_cmd_sys_set_ubwc_config_packet_type *hfi;\n"
                "\n"
                "\tif (!pkt || !ubwc_config)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "int create_pkt_cmd_session_set_buffers(\n"
                "\t\tstruct hfi_cmd_session_set_buffers_packet *pkt,\n"
                "\t\tu32 sid, struct vidc_buffer_addr_info *buffer_info)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tu32 i = 0;\n"
                "\n"
                "\tif (!pkt)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpkt->packet_type = HFI_CMD_SESSION_SET_BUFFERS;\n"
                "\tpkt->sid = sid;\n"
                "\tpkt->buffer_size = buffer_info->buffer_size;\n"
                "\tpkt->min_buffer_size = buffer_info->buffer_size;\n"
                "\tpkt->num_buffers = buffer_info->num_buffers;\n"
                "\n"
                "\tif (buffer_info->buffer_type == HAL_BUFFER_OUTPUT ||\n"
                "\t\tbuffer_info->buffer_type == HAL_BUFFER_OUTPUT2) {\n"
                "\t\tstruct hfi_buffer_info *buff;\n"
                "\n"
                "\t\tpkt->extra_data_size = buffer_info->extradata_size;\n"
                "\n"
                "\t\tpkt->size = sizeof(struct hfi_cmd_session_set_buffers_packet) -\n"
                "\t\t\t\tsizeof(u32) + (buffer_info->num_buffers *\n"
                "\t\t\t\tsizeof(struct hfi_buffer_info));\n"
                "\t\tbuff = (struct hfi_buffer_info *) pkt->rg_buffer_info;\n"
                "\t\tfor (i = 0; i < pkt->num_buffers; i++) {\n"
                "\t\t\tbuff->buffer_addr =\n"
                "\t\t\t\t(u32)buffer_info->align_device_addr;\n"
                "\t\t\tbuff->extra_data_addr =\n"
                "\t\t\t\t(u32)buffer_info->extradata_addr;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tpkt->extra_data_size = 0;\n"
                "\t\tpkt->size = sizeof(struct hfi_cmd_session_set_buffers_packet) +\n"
                "\t\t\t((buffer_info->num_buffers - 1) * sizeof(u32));\n"
                "\t\tfor (i = 0; i < pkt->num_buffers; i++) {\n"
                "\t\t\tpkt->rg_buffer_info[i] =\n"
                "\t\t\t\t(u32)buffer_info->align_device_addr;\n"
                "\t\t}\n"
                "\t}\n",
                "int create_pkt_cmd_session_set_buffers(\n"
                "\t\tstruct hfi_cmd_session_set_buffers_packet *pkt,\n"
                "\t\tu32 sid, struct vidc_buffer_addr_info *buffer_info)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tu32 i = 0;\n"
                "\n"
                "\tif (!pkt || !buffer_info || !buffer_info->num_buffers)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpkt->packet_type = HFI_CMD_SESSION_SET_BUFFERS;\n"
                "\tpkt->sid = sid;\n"
                "\tpkt->buffer_size = buffer_info->buffer_size;\n"
                "\tpkt->min_buffer_size = buffer_info->buffer_size;\n"
                "\tpkt->num_buffers = buffer_info->num_buffers;\n"
                "\n"
                "\tif (buffer_info->buffer_type == HAL_BUFFER_OUTPUT ||\n"
                "\t\tbuffer_info->buffer_type == HAL_BUFFER_OUTPUT2) {\n"
                "\t\tstruct hfi_buffer_info *buff;\n"
                "\n"
                "\t\tif (buffer_info->num_buffers >\n"
                "\t\t\t(VIDC_IFACEQ_VAR_LARGE_PKT_SIZE -\n"
                "\t\t\t(sizeof(struct hfi_cmd_session_set_buffers_packet) -\n"
                "\t\t\tsizeof(u32))) / sizeof(struct hfi_buffer_info))\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\tpkt->extra_data_size = buffer_info->extradata_size;\n"
                "\n"
                "\t\tpkt->size = sizeof(struct hfi_cmd_session_set_buffers_packet) -\n"
                "\t\t\t\tsizeof(u32) + (buffer_info->num_buffers *\n"
                "\t\t\t\tsizeof(struct hfi_buffer_info));\n"
                "\t\tbuff = (struct hfi_buffer_info *) pkt->rg_buffer_info;\n"
                "\t\tfor (i = 0; i < pkt->num_buffers; i++) {\n"
                "\t\t\tbuff[i].buffer_addr =\n"
                "\t\t\t\t(u32)buffer_info->align_device_addr;\n"
                "\t\t\tbuff[i].extra_data_addr =\n"
                "\t\t\t\t(u32)buffer_info->extradata_addr;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tif (buffer_info->num_buffers - 1 >\n"
                "\t\t\t(VIDC_IFACEQ_VAR_LARGE_PKT_SIZE -\n"
                "\t\t\tsizeof(struct hfi_cmd_session_set_buffers_packet)) /\n"
                "\t\t\tsizeof(u32))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tpkt->extra_data_size = 0;\n"
                "\t\tpkt->size = sizeof(struct hfi_cmd_session_set_buffers_packet) +\n"
                "\t\t\t((buffer_info->num_buffers - 1) * sizeof(u32));\n"
                "\t\tfor (i = 0; i < pkt->num_buffers; i++) {\n"
                "\t\t\tpkt->rg_buffer_info[i] =\n"
                "\t\t\t\t(u32)buffer_info->align_device_addr;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "int create_pkt_cmd_session_release_buffers(\n"
                "\t\tstruct hfi_cmd_session_release_buffer_packet *pkt,\n"
                "\t\tu32 sid, struct vidc_buffer_addr_info *buffer_info)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tu32 i = 0;\n"
                "\n"
                "\tif (!pkt)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpkt->packet_type = HFI_CMD_SESSION_RELEASE_BUFFERS;\n"
                "\tpkt->sid = sid;\n"
                "\tpkt->buffer_size = buffer_info->buffer_size;\n"
                "\tpkt->num_buffers = buffer_info->num_buffers;\n"
                "\n"
                "\tif (buffer_info->buffer_type == HAL_BUFFER_OUTPUT ||\n"
                "\t\tbuffer_info->buffer_type == HAL_BUFFER_OUTPUT2) {\n"
                "\t\tstruct hfi_buffer_info *buff;\n"
                "\n"
                "\t\tbuff = (struct hfi_buffer_info *) pkt->rg_buffer_info;\n"
                "\t\tfor (i = 0; i < pkt->num_buffers; i++) {\n"
                "\t\t\tbuff->buffer_addr =\n"
                "\t\t\t\t(u32)buffer_info->align_device_addr;\n"
                "\t\t\tbuff->extra_data_addr =\n"
                "\t\t\t\t(u32)buffer_info->extradata_addr;\n"
                "\t\t}\n"
                "\t\tpkt->size = sizeof(struct hfi_cmd_session_set_buffers_packet) -\n"
                "\t\t\t\tsizeof(u32) + (buffer_info->num_buffers *\n"
                "\t\t\t\tsizeof(struct hfi_buffer_info));\n"
                "\t} else {\n"
                "\t\tfor (i = 0; i < pkt->num_buffers; i++) {\n"
                "\t\t\tpkt->rg_buffer_info[i] =\n"
                "\t\t\t\t(u32)buffer_info->align_device_addr;\n"
                "\t\t}\n"
                "\t\tpkt->extra_data_size = 0;\n"
                "\t\tpkt->size = sizeof(struct hfi_cmd_session_set_buffers_packet) +\n"
                "\t\t\t((buffer_info->num_buffers - 1) * sizeof(u32));\n"
                "\t}\n",
                "int create_pkt_cmd_session_release_buffers(\n"
                "\t\tstruct hfi_cmd_session_release_buffer_packet *pkt,\n"
                "\t\tu32 sid, struct vidc_buffer_addr_info *buffer_info)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tu32 i = 0;\n"
                "\n"
                "\tif (!pkt || !buffer_info || !buffer_info->num_buffers)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpkt->packet_type = HFI_CMD_SESSION_RELEASE_BUFFERS;\n"
                "\tpkt->sid = sid;\n"
                "\tpkt->buffer_size = buffer_info->buffer_size;\n"
                "\tpkt->num_buffers = buffer_info->num_buffers;\n"
                "\n"
                "\tif (buffer_info->buffer_type == HAL_BUFFER_OUTPUT ||\n"
                "\t\tbuffer_info->buffer_type == HAL_BUFFER_OUTPUT2) {\n"
                "\t\tstruct hfi_buffer_info *buff;\n"
                "\n"
                "\t\tif (buffer_info->num_buffers >\n"
                "\t\t\t(VIDC_IFACEQ_VAR_LARGE_PKT_SIZE -\n"
                "\t\t\t(sizeof(struct hfi_cmd_session_release_buffer_packet) -\n"
                "\t\t\tsizeof(u32))) / sizeof(struct hfi_buffer_info))\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\tbuff = (struct hfi_buffer_info *) pkt->rg_buffer_info;\n"
                "\t\tfor (i = 0; i < pkt->num_buffers; i++) {\n"
                "\t\t\tbuff[i].buffer_addr =\n"
                "\t\t\t\t(u32)buffer_info->align_device_addr;\n"
                "\t\t\tbuff[i].extra_data_addr =\n"
                "\t\t\t\t(u32)buffer_info->extradata_addr;\n"
                "\t\t}\n"
                "\t\tpkt->size = sizeof(struct hfi_cmd_session_set_buffers_packet) -\n"
                "\t\t\t\tsizeof(u32) + (buffer_info->num_buffers *\n"
                "\t\t\t\tsizeof(struct hfi_buffer_info));\n"
                "\t} else {\n"
                "\t\tif (buffer_info->num_buffers - 1 >\n"
                "\t\t\t(VIDC_IFACEQ_VAR_LARGE_PKT_SIZE -\n"
                "\t\t\tsizeof(struct hfi_cmd_session_release_buffer_packet)) /\n"
                "\t\t\tsizeof(u32))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tfor (i = 0; i < pkt->num_buffers; i++) {\n"
                "\t\t\tpkt->rg_buffer_info[i] =\n"
                "\t\t\t\t(u32)buffer_info->align_device_addr;\n"
                "\t\t}\n"
                "\t\tpkt->extra_data_size = 0;\n"
                "\t\tpkt->size = sizeof(struct hfi_cmd_session_set_buffers_packet) +\n"
                "\t\t\t((buffer_info->num_buffers - 1) * sizeof(u32));\n"
                "\t}\n",
            ),
            (
                "int create_pkt_cmd_session_etb_decoder(\n"
                "\tstruct hfi_cmd_session_empty_buffer_compressed_packet *pkt,\n"
                "\tu32 sid, struct vidc_frame_data *input_frame)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!pkt)\n"
                "\t\treturn -EINVAL;\n",
                "int create_pkt_cmd_session_etb_decoder(\n"
                "\tstruct hfi_cmd_session_empty_buffer_compressed_packet *pkt,\n"
                "\tu32 sid, struct vidc_frame_data *input_frame)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!pkt || !input_frame)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "int create_pkt_cmd_session_etb_encoder(\n"
                "\tstruct hfi_cmd_session_empty_buffer_uncompressed_plane0_packet *pkt,\n"
                "\tu32 sid, struct vidc_frame_data *input_frame)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!pkt)\n"
                "\t\treturn -EINVAL;\n",
                "int create_pkt_cmd_session_etb_encoder(\n"
                "\tstruct hfi_cmd_session_empty_buffer_uncompressed_plane0_packet *pkt,\n"
                "\tu32 sid, struct vidc_frame_data *input_frame)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!pkt || !input_frame)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "int create_pkt_cmd_session_set_property(\n"
                "\t\tstruct hfi_cmd_session_set_property_packet *pkt,\n"
                "\t\tu32 sid,\n"
                "\t\tu32 ptype, void *pdata, u32 size)\n"
                "{\n"
                "\tif (!pkt)\n"
                "\t\treturn -EINVAL;\n",
                "int create_pkt_cmd_session_set_property(\n"
                "\t\tstruct hfi_cmd_session_set_property_packet *pkt,\n"
                "\t\tu32 sid,\n"
                "\t\tu32 ptype, void *pdata, u32 size)\n"
                "{\n"
                "\tif (!pkt || (size && !pdata) ||\n"
                "\t\tsize > VIDC_IFACEQ_VAR_LARGE_PKT_SIZE -\n"
                "\t\tsizeof(struct hfi_cmd_session_set_property_packet))\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 3. techpack/video/msm/vidc/hfi_response_handler.c (4 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/hfi_response_handler.c",
        "/* COS17_R6_VIDC_HFI_RESP_FIX */",
        "hfi_response_handler.c fix ftb_done rgData OOB reads, smem ERR_PTR deref, msg_hdr upper size bound",
        [
            (
                "\t\t/* FBD packet is extended only when stats=1. */\n"
                "\t\tif (pkt->stats == 1) {\n",
                "\t\t/* FBD packet is extended only when stats=1. */\n"
                "\t\tif (pkt->stats == 1 && /* COS17_R6_VIDC_HFI_RESP_FIX */\n"
                "\t\t\tpkt->size >= sizeof(*pkt) +\n"
                "\t\t\tsizeof(struct hfi_ubwc_cr_stats)) {\n",
            ),
            (
                "\t\t/* FBD packet is extended only when view_id=1. */\n"
                "\t\tif (pkt->view_id == 1) {\n",
                "\t\t/* FBD packet is extended only when view_id=1. */\n"
                "\t\tif (pkt->view_id == 1 &&\n"
                "\t\t\tpkt->size >= sizeof(*pkt) +\n"
                "\t\t\tsizeof(struct hfi_ubwc_cr_stats)) {\n",
            ),
            (
                "\tsmem_table_ptr = qcom_smem_get(QCOM_SMEM_HOST_ANY,\n"
                "\t\t\tSMEM_IMAGE_VERSION_TABLE, &smem_block_size);\n"
                "\tif ((smem_image_index_venus + version_string_size) <= smem_block_size &&\n"
                "\t\t\tsmem_table_ptr)\n",
                "\tsmem_table_ptr = qcom_smem_get(QCOM_SMEM_HOST_ANY,\n"
                "\t\t\tSMEM_IMAGE_VERSION_TABLE, &smem_block_size);\n"
                "\tif (!IS_ERR_OR_NULL(smem_table_ptr) &&\n"
                "\t\t\t(smem_image_index_venus + version_string_size) <=\n"
                "\t\t\tsmem_block_size)\n",
            ),
            (
                "\tif (!info || !msg_hdr || msg_hdr->size < VIDC_IFACEQ_MIN_PKT_SIZE) {\n",
                "\tif (!info || !msg_hdr || msg_hdr->size < VIDC_IFACEQ_MIN_PKT_SIZE ||\n"
                "\t\tmsg_hdr->size > VIDC_IFACEQ_VAR_HUGE_PKT_SIZE) {\n",
            ),
        ],
    )

    # =========================================================================
    # 4. techpack/video/msm/vidc/msm_smem.c (3 hunks; preserves COS17_R2_VIDC_SMEM_UNWIND_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_smem.c",
        "/* COS17_R6_VIDC_SMEM_FIX */",
        "msm_smem.c clear dangling smem->dma_buf on map fail, put dma_buf on unmap error, guard NULL dbuf in free_dma_mem",
        [
            (
                "fail_map_dma_buf:\n"
                "\tmsm_smem_put_dma_buf(dbuf, inst->sid);\n"
                "exit:\n",
                "fail_map_dma_buf: /* COS17_R6_VIDC_SMEM_FIX */\n"
                "\tmsm_smem_put_dma_buf(dbuf, inst->sid);\n"
                "\tsmem->dma_buf = NULL;\n"
                "exit:\n",
            ),
            (
                "\trc = msm_dma_put_device_address(smem->flags, &smem->mapping_info,\n"
                "\t\tsmem->buffer_type, inst->sid);\n"
                "\tif (rc) {\n"
                "\t\ts_vpr_e(inst->sid, \"Failed to put device address: %d\\n\", rc);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tmsm_smem_put_dma_buf(smem->dma_buf, inst->sid);\n"
                "\n"
                "\tsmem->device_addr = 0x0;\n"
                "\tsmem->dma_buf = NULL;\n",
                "\trc = msm_dma_put_device_address(smem->flags, &smem->mapping_info,\n"
                "\t\tsmem->buffer_type, inst->sid);\n"
                "\tif (rc)\n"
                "\t\ts_vpr_e(inst->sid, \"Failed to put device address: %d\\n\", rc);\n"
                "\n"
                "\tif (smem->dma_buf)\n"
                "\t\tmsm_smem_put_dma_buf(smem->dma_buf, inst->sid);\n"
                "\n"
                "\tsmem->device_addr = 0x0;\n"
                "\tsmem->dma_buf = NULL;\n",
            ),
            (
                "\tif (mem->kvaddr) {\n"
                "\t\tdma_buf_vunmap(dbuf, mem->kvaddr);\n"
                "\t\tmem->kvaddr = NULL;\n"
                "\t\tdma_buf_end_cpu_access(dbuf, DMA_BIDIRECTIONAL);\n"
                "\t}\n",
                "\tif (dbuf && mem->kvaddr) {\n"
                "\t\tdma_buf_vunmap(dbuf, mem->kvaddr);\n"
                "\t\tmem->kvaddr = NULL;\n"
                "\t\tdma_buf_end_cpu_access(dbuf, DMA_BIDIRECTIONAL);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 5. techpack/video/msm/vidc/msm_v4l2_vidc.c (3 hunks; preserves COS17_VIDC_PROBE_OOM_RC_FIX & COS17_R2_VIDC_CORE_LIST_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_v4l2_vidc.c",
        "/* COS17_R6_V4L2_VIDC_FIX */",
        "msm_v4l2_vidc.c fix probe error unwind leaks/num_cores and remove sub-device guard + work sync",
        [
            (
                "\trc = sysfs_create_group(&pdev->dev.kobj, &msm_vidc_core_attr_group);\n"
                "\tif (rc) {\n"
                "\t\td_vpr_e(\"Failed to create attributes\\n\");\n"
                "\t\tgoto err_core_init;\n"
                "\t}\n",
                "\trc = sysfs_create_group(&pdev->dev.kobj, &msm_vidc_core_attr_group); /* COS17_R6_V4L2_VIDC_FIX */\n"
                "\tif (rc) {\n"
                "\t\td_vpr_e(\"Failed to create attributes\\n\");\n"
                "\t\tgoto err_sysfs_group;\n"
                "\t}\n",
            ),
            (
                "err_fail_sub_device_probe: /* COS17_R2_VIDC_CORE_LIST_FIX */\n"
                "\tmutex_lock(&vidc_driver->lock);\n"
                "\tlist_del(&core->list);\n"
                "\tmutex_unlock(&vidc_driver->lock);\n"
                "\tif (core->vidc_core_workq)\n"
                "\t\tdestroy_workqueue(core->vidc_core_workq);\n"
                "err_core_workq:\n"
                "\tvidc_hfi_deinitialize(core->hfi_type, core->device);\n"
                "err_cores_exceeded:\n"
                "\tdevice_remove_file(&core->vdev[MSM_VIDC_ENCODER].vdev.dev,\n"
                "\t\t\t&dev_attr_link_name);\n"
                "\tvideo_unregister_device(&core->vdev[MSM_VIDC_ENCODER].vdev);\n"
                "err_enc:\n"
                "\tdevice_remove_file(&core->vdev[MSM_VIDC_DECODER].vdev.dev,\n"
                "\t\t\t&dev_attr_link_name);\n"
                "\tvideo_unregister_device(&core->vdev[MSM_VIDC_DECODER].vdev);\n"
                "err_dec:\n"
                "\tv4l2_device_unregister(&core->v4l2_dev);\n"
                "err_v4l2_register:\n"
                "\tkfree(vidc_driver->ctxt);\n"
                "\tvidc_driver->ctxt = NULL;\n"
                "\tvidc_driver->num_ctxt = 0;\n"
                "err_vidc_context:\n"
                "\tsysfs_remove_group(&pdev->dev.kobj, &msm_vidc_core_attr_group);\n"
                "err_core_init:\n"
                "\tdev_set_drvdata(&pdev->dev, NULL);\n"
                "\tkfree(core);\n",
                "err_fail_sub_device_probe: /* COS17_R2_VIDC_CORE_LIST_FIX */\n"
                "\tdebugfs_remove_recursive(core->debugfs_root);\n"
                "\tmutex_lock(&vidc_driver->lock);\n"
                "\tlist_del(&core->list);\n"
                "\tmutex_unlock(&vidc_driver->lock);\n"
                "\tif (core->vidc_core_workq)\n"
                "\t\tdestroy_workqueue(core->vidc_core_workq);\n"
                "err_core_workq:\n"
                "\tmutex_lock(&vidc_driver->lock);\n"
                "\tif (vidc_driver->num_cores > 0)\n"
                "\t\tvidc_driver->num_cores--;\n"
                "\tmutex_unlock(&vidc_driver->lock);\n"
                "\tvidc_hfi_deinitialize(core->hfi_type, core->device);\n"
                "err_cores_exceeded:\n"
                "\tdevice_remove_file(&core->vdev[MSM_VIDC_ENCODER].vdev.dev,\n"
                "\t\t\t&dev_attr_link_name);\n"
                "\tvideo_unregister_device(&core->vdev[MSM_VIDC_ENCODER].vdev);\n"
                "err_enc:\n"
                "\tdevice_remove_file(&core->vdev[MSM_VIDC_DECODER].vdev.dev,\n"
                "\t\t\t&dev_attr_link_name);\n"
                "\tvideo_unregister_device(&core->vdev[MSM_VIDC_DECODER].vdev);\n"
                "err_dec:\n"
                "\tv4l2_device_unregister(&core->v4l2_dev);\n"
                "err_v4l2_register:\n"
                "\tkfree(vidc_driver->ctxt);\n"
                "\tvidc_driver->ctxt = NULL;\n"
                "\tvidc_driver->num_ctxt = 0;\n"
                "err_vidc_context:\n"
                "\tsysfs_remove_group(&pdev->dev.kobj, &msm_vidc_core_attr_group);\n"
                "err_sysfs_group:\n"
                "\tmsm_vidc_free_platform_resources(&core->resources);\n"
                "\tmutex_destroy(&core->resources.cb_lock);\n"
                "\tmutex_destroy(&core->lock);\n"
                "err_core_init:\n"
                "\tdev_set_drvdata(&pdev->dev, NULL);\n"
                "\tkfree(core);\n",
            ),
            (
                "\tif (!pdev) {\n"
                "\t\td_vpr_e(\"%s: invalid input %pK\", __func__, pdev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tcore = dev_get_drvdata(&pdev->dev);\n"
                "\tif (!core) {\n"
                "\t\td_vpr_e(\"%s: invalid core\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&vidc_driver->lock);\n"
                "\tlist_del(&core->list);\n"
                "\tmutex_unlock(&vidc_driver->lock);\n"
                "\tif (core->vidc_core_workq)\n"
                "\t\tdestroy_workqueue(core->vidc_core_workq);\n",
                "\tif (!pdev) {\n"
                "\t\td_vpr_e(\"%s: invalid input %pK\", __func__, pdev);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!of_device_is_compatible(pdev->dev.of_node, \"qcom,msm-vidc\"))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tcore = dev_get_drvdata(&pdev->dev);\n"
                "\tif (!core) {\n"
                "\t\td_vpr_e(\"%s: invalid core\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tof_platform_depopulate(&pdev->dev);\n"
                "\tdebugfs_remove_recursive(core->debugfs_root);\n"
                "\tmutex_lock(&vidc_driver->lock);\n"
                "\tlist_del(&core->list);\n"
                "\tif (vidc_driver->num_cores > 0)\n"
                "\t\tvidc_driver->num_cores--;\n"
                "\tmutex_unlock(&vidc_driver->lock);\n"
                "\tcancel_delayed_work_sync(&core->fw_unload_work);\n"
                "\tcancel_work_sync(&core->ssr_work);\n"
                "\tif (core->vidc_core_workq)\n"
                "\t\tdestroy_workqueue(core->vidc_core_workq);\n",
            ),
        ],
    )

    # =========================================================================
    # 6. techpack/video/msm/vidc/msm_vdec.c (5 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vdec.c",
        "/* COS17_R6_VIDC_VDEC_FIX */",
        "msm_vdec.c fix s_fmt invalid type, g_fmt/s_ctrl NULL guards, HEVC_TIER mask, VIDC_SECURE overload cleanup",
        [
            (
                "\t\tupdate_log_ctxt(inst->sid, inst->session_type,\n"
                "\t\t\tmplane->pixelformat);\n"
                "\t\tmemcpy(f, &fmt->v4l2_fmt, sizeof(struct v4l2_format));\n"
                "\t}\n"
                "\n"
                "\tinst->batch.enable = is_batching_allowed(inst);\n",
                "\t\tupdate_log_ctxt(inst->sid, inst->session_type, /* COS17_R6_VIDC_VDEC_FIX */\n"
                "\t\t\tmplane->pixelformat);\n"
                "\t\tmemcpy(f, &fmt->v4l2_fmt, sizeof(struct v4l2_format));\n"
                "\t} else {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: Unsupported buf type: %d\\n\",\n"
                "\t\t\t__func__, f->type);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err_invalid_fmt;\n"
                "\t}\n"
                "\n"
                "\tinst->batch.enable = is_batching_allowed(inst);\n",
            ),
            (
                "int msm_vdec_g_fmt(struct msm_vidc_inst *inst, struct v4l2_format *f)\n"
                "{\n"
                "\tstruct v4l2_format *fmt;\n"
                "\n"
                "\tif (f->type == OUTPUT_MPLANE) {\n",
                "int msm_vdec_g_fmt(struct msm_vidc_inst *inst, struct v4l2_format *f)\n"
                "{\n"
                "\tstruct v4l2_format *fmt;\n"
                "\n"
                "\tif (!inst || !f) {\n"
                "\t\td_vpr_e(\"%s: invalid params %pK %pK\\n\", __func__, inst, f);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (f->type == OUTPUT_MPLANE) {\n",
            ),
            (
                "int msm_vdec_s_ctrl(struct msm_vidc_inst *inst, struct v4l2_ctrl *ctrl)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!inst || !inst->core || !inst->core->device) {\n",
                "int msm_vdec_s_ctrl(struct msm_vidc_inst *inst, struct v4l2_ctrl *ctrl)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\n"
                "\tif (!inst || !inst->core || !inst->core->device || !ctrl) {\n",
            ),
            (
                "\tcase V4L2_CID_MPEG_VIDEO_HEVC_TIER:\n"
                "\t\tinst->level |=\n"
                "\t\t\t(msm_comm_v4l2_to_hfi(ctrl->id, ctrl->val,\n"
                "\t\t\t\tinst->sid) << 28);\n"
                "\t\tbreak;\n",
                "\tcase V4L2_CID_MPEG_VIDEO_HEVC_TIER:\n"
                "\t\tinst->level &= ~(0xfU << 28);\n"
                "\t\tinst->level |=\n"
                "\t\t\t((u32)msm_comm_v4l2_to_hfi(ctrl->id, ctrl->val,\n"
                "\t\t\t\tinst->sid) << 28);\n"
                "\t\tbreak;\n",
            ),
            (
                "\t\tif (msm_comm_check_for_inst_overload(inst->core)) {\n"
                "\t\t\ts_vpr_e(inst->sid,\n"
                "\t\t\t\t\"%s: Instance count reached Max limit, rejecting session\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n",
                "\t\tif (msm_comm_check_for_inst_overload(inst->core)) {\n"
                "\t\t\tinst->flags &= ~VIDC_SECURE;\n"
                "\t\t\ts_vpr_e(inst->sid,\n"
                "\t\t\t\t\"%s: Instance count reached Max limit, rejecting session\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\treturn -ENOTSUPP;\n"
                "\t\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 7. techpack/video/msm/vidc/msm_venc.c (6 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_venc.c",
        "/* COS17_R6_VIDC_VENC_FIX */",
        "msm_venc.c fix set_csc uninit/NULL, g_fmt NULL, HEVC_TIER mask, layer bitrate OOB/div_u64, slice fps div0",
        [
            (
                "\tstruct hfi_vpe_color_space_conversion vpe_csc;\n"
                "\tstruct msm_vidc_platform_resources *resources;\n"
                "\tu32 *bias_coeff = NULL;\n"
                "\tu32 *csc_limit = NULL;\n"
                "\tu32 *csc_matrix = NULL;\n"
                "\tstruct hfi_device *hdev;\n"
                "\n"
                "\thdev = inst->core->device;\n"
                "\tresources = &(inst->core->resources);\n"
                "\tbias_coeff =\n"
                "\t\tresources->csc_coeff_data->vpe_csc_custom_bias_coeff;\n"
                "\tcsc_limit =\n"
                "\t\tresources->csc_coeff_data->vpe_csc_custom_limit_coeff;\n"
                "\tcsc_matrix =\n"
                "\t\tresources->csc_coeff_data->vpe_csc_custom_matrix_coeff;\n",
                "\tstruct hfi_vpe_color_space_conversion vpe_csc = {0}; /* COS17_R6_VIDC_VENC_FIX */\n"
                "\tstruct msm_vidc_platform_resources *resources;\n"
                "\tu32 *bias_coeff = NULL;\n"
                "\tu32 *csc_limit = NULL;\n"
                "\tu32 *csc_matrix = NULL;\n"
                "\tstruct hfi_device *hdev;\n"
                "\n"
                "\thdev = inst->core->device;\n"
                "\tresources = &(inst->core->resources);\n"
                "\tif (resources->csc_coeff_data) {\n"
                "\t\tbias_coeff =\n"
                "\t\t\tresources->csc_coeff_data->vpe_csc_custom_bias_coeff;\n"
                "\t\tcsc_limit =\n"
                "\t\t\tresources->csc_coeff_data->vpe_csc_custom_limit_coeff;\n"
                "\t\tcsc_matrix =\n"
                "\t\t\tresources->csc_coeff_data->vpe_csc_custom_matrix_coeff;\n"
                "\t}\n",
            ),
            (
                "int msm_venc_g_fmt(struct msm_vidc_inst *inst, struct v4l2_format *f)\n"
                "{\n"
                "\tstruct v4l2_format *fmt;\n"
                "\n"
                "\tif (f->type == OUTPUT_MPLANE) {\n",
                "int msm_venc_g_fmt(struct msm_vidc_inst *inst, struct v4l2_format *f)\n"
                "{\n"
                "\tstruct v4l2_format *fmt;\n"
                "\n"
                "\tif (!inst || !f) {\n"
                "\t\td_vpr_e(\"%s: invalid params %pK %pK\\n\", __func__, inst, f);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (f->type == OUTPUT_MPLANE) {\n",
            ),
            (
                "\tcase V4L2_CID_MPEG_VIDEO_HEVC_TIER:\n"
                "\t\tinst->level |=\n"
                "\t\t\t(msm_comm_v4l2_to_hfi(ctrl->id, ctrl->val, sid) << 28);\n"
                "\t\tbreak;\n",
                "\tcase V4L2_CID_MPEG_VIDEO_HEVC_TIER:\n"
                "\t\tinst->level &= ~(0xfU << 28);\n"
                "\t\tinst->level |=\n"
                "\t\t\t((u32)msm_comm_v4l2_to_hfi(ctrl->id, ctrl->val, sid) << 28);\n"
                "\t\tbreak;\n",
            ),
            (
                "\tstruct hfi_bitrate layer_br;\n"
                "\tstruct hfi_enable enable;\n"
                "\tu32 bitrate;\n",
                "\tstruct hfi_bitrate layer_br;\n"
                "\tstruct hfi_enable enable;\n"
                "\tu32 ratios[MAX_HIER_CODING_LAYER] = {0};\n"
                "\tu32 bitrate;\n",
            ),
            (
                "\tif (!max_layer->val || !layer->val) {\n"
                "\t\ts_vpr_h(inst->sid,\n"
                "\t\t\t\"%s: Hier-P layer not set. Ignore layer bitrate\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tif (max_layer->val < layer->val) {\n"
                "\t\ts_vpr_h(inst->sid,\n"
                "\t\t\t\"%s: Hier-P layer greater than max isn't allowed\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tlayer_br_ratios[0] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L0_BR);\n"
                "\tlayer_br_ratios[1] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L1_BR);\n"
                "\tlayer_br_ratios[2] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L2_BR);\n"
                "\tlayer_br_ratios[3] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L3_BR);\n"
                "\tlayer_br_ratios[4] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L4_BR);\n"
                "\tlayer_br_ratios[5] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L5_BR);\n"
                "\n"
                "\t/* Set layer bitrates only when highest layer br ratio is 100. */\n"
                "\tif (layer_br_ratios[layer->val-1]->val != MAX_BIT_RATE_RATIO ||\n"
                "\t\tlayer_br_ratios[0]->val == 0) {\n"
                "\t\ts_vpr_h(inst->sid, \"%s: Improper layer bitrate ratio\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tfor (i = layer->val - 1; i > 0; --i) {\n"
                "\t\tif (layer_br_ratios[i]->val == 0) {\n"
                "\t\t\ts_vpr_h(inst->sid, \"%s: Layer ratio must be non-zero\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tlayer_br_ratios[i]->val -= layer_br_ratios[i-1]->val;\n"
                "\t}\n"
                "\n"
                "\tenable.enable = 1;\n"
                "\ts_vpr_h(inst->sid, \"%s: %d\\n\", __func__, enable.enable);\n"
                "\trc = call_hfi_op(hdev, session_set_property, inst->session,\n"
                "\t\tHFI_PROPERTY_PARAM_VENC_BITRATE_TYPE, &enable,\n"
                "\t\tsizeof(enable));\n"
                "\tif (rc) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: set property failed\\n\", __func__);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tbitrate = inst->clk_data.bitrate;\n"
                "\tfor (i = 0; i < layer->val; ++i) {\n"
                "\t\tlayer_br.bit_rate =\n"
                "\t\t\tbitrate * layer_br_ratios[i]->val / 100;\n",
                "\tif (max_layer->val <= 0 || layer->val <= 0 ||\n"
                "\t\tlayer->val > MAX_HIER_CODING_LAYER) {\n"
                "\t\ts_vpr_h(inst->sid,\n"
                "\t\t\t\"%s: Hier-P layer not set. Ignore layer bitrate\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tif (max_layer->val < layer->val) {\n"
                "\t\ts_vpr_h(inst->sid,\n"
                "\t\t\t\"%s: Hier-P layer greater than max isn't allowed\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tlayer_br_ratios[0] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L0_BR);\n"
                "\tlayer_br_ratios[1] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L1_BR);\n"
                "\tlayer_br_ratios[2] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L2_BR);\n"
                "\tlayer_br_ratios[3] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L3_BR);\n"
                "\tlayer_br_ratios[4] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L4_BR);\n"
                "\tlayer_br_ratios[5] = get_ctrl(inst,\n"
                "\t\tV4L2_CID_MPEG_VIDEO_HEVC_HIER_CODING_L5_BR);\n"
                "\n"
                "\t/* Set layer bitrates only when highest layer br ratio is 100. */\n"
                "\tif (layer_br_ratios[layer->val-1]->val != MAX_BIT_RATE_RATIO ||\n"
                "\t\tlayer_br_ratios[0]->val <= 0) {\n"
                "\t\ts_vpr_h(inst->sid, \"%s: Improper layer bitrate ratio\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tratios[0] = layer_br_ratios[0]->val;\n"
                "\tfor (i = layer->val - 1; i > 0; --i) {\n"
                "\t\tif (layer_br_ratios[i]->val <= layer_br_ratios[i-1]->val) {\n"
                "\t\t\ts_vpr_h(inst->sid, \"%s: Layer ratio must be strictly increasing\\n\",\n"
                "\t\t\t\t__func__);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t\tratios[i] = layer_br_ratios[i]->val - layer_br_ratios[i-1]->val;\n"
                "\t}\n"
                "\n"
                "\tenable.enable = 1;\n"
                "\ts_vpr_h(inst->sid, \"%s: %d\\n\", __func__, enable.enable);\n"
                "\trc = call_hfi_op(hdev, session_set_property, inst->session,\n"
                "\t\tHFI_PROPERTY_PARAM_VENC_BITRATE_TYPE, &enable,\n"
                "\t\tsizeof(enable));\n"
                "\tif (rc) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: set property failed\\n\", __func__);\n"
                "\t\tgoto error;\n"
                "\t}\n"
                "\n"
                "\tbitrate = inst->clk_data.bitrate;\n"
                "\tfor (i = 0; i < layer->val; ++i) {\n"
                "\t\tlayer_br.bit_rate =\n"
                "\t\t\t(u32)div_u64((u64)bitrate * ratios[i], 100);\n",
            ),
            (
                "\tfps = inst->clk_data.frame_rate >> 16;\n"
                "\trc_mode = inst->rc_type;\n"
                "\tif (fps > 60 || (!(rc_mode == RATE_CONTROL_OFF ||\n",
                "\tfps = inst->clk_data.frame_rate >> 16;\n"
                "\trc_mode = inst->rc_type;\n"
                "\tif (!fps || fps > 60 || (!(rc_mode == RATE_CONTROL_OFF ||\n",
            ),
        ],
    )

    # =========================================================================
    # 8. techpack/video/msm/vidc/msm_vidc.c (9 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc.c",
        "/* COS17_R6_VIDC_CORE_FIX */",
        "msm_vidc.c fix query_menu shift UB, valid_v4l2_buffer OOB, open/destroy/close races and batch_work sync",
        [
            (
                "\tif (qmenu->index < ctrl->minimum || qmenu->index > ctrl->maximum)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (ctrl->menu_skip_mask & (1 << qmenu->index))\n",
                "\tif (qmenu->index < ctrl->minimum || qmenu->index > ctrl->maximum || /* COS17_R6_VIDC_CORE_FIX */\n"
                "\t\tqmenu->index >= 64)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (ctrl->menu_skip_mask & BIT_ULL(qmenu->index))\n",
            ),
            (
                "\tf = &inst->fmts[port].v4l2_fmt;\n"
                "\treturn port != MAX_PORT_NUM &&\n"
                "\t\tf->fmt.pix_mp.num_planes == b->length;\n",
                "\tif (port == MAX_PORT_NUM || !b->m.planes)\n"
                "\t\treturn false;\n"
                "\n"
                "\tf = &inst->fmts[port].v4l2_fmt;\n"
                "\treturn f->fmt.pix_mp.num_planes == b->length;\n",
            ),
            (
                "\tif (is_encode_session(inst)) {\n"
                "\t\tif (!(msm_vidc_set_cvp_metadata(inst)))\n"
                "\t\t\tgoto fail_start;\n"
                "\t}\n",
                "\tif (is_encode_session(inst)) {\n"
                "\t\tif (!(msm_vidc_set_cvp_metadata(inst))) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto fail_start;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (core_id >= MSM_VIDC_CORES_MAX ||\n"
                "\t\t\tsession_type >= MSM_VIDC_MAX_DEVICES) {\n",
                "\tif (core_id < 0 || core_id >= MSM_VIDC_CORES_MAX ||\n"
                "\t\t\tsession_type < 0 ||\n"
                "\t\t\tsession_type >= MSM_VIDC_MAX_DEVICES) {\n",
            ),
            (
                "\tif (session_type == MSM_VIDC_DECODER) {\n"
                "\t\tmsm_vdec_inst_init(inst);\n"
                "\t\trc = msm_vdec_ctrl_init(inst, &msm_vidc_ctrl_ops);\n"
                "\t} else if (session_type == MSM_VIDC_ENCODER) {\n"
                "\t\tmsm_venc_inst_init(inst);\n"
                "\t\trc = msm_venc_ctrl_init(inst, &msm_vidc_ctrl_ops);\n"
                "\t}\n",
                "\tif (session_type == MSM_VIDC_DECODER) {\n"
                "\t\trc = msm_vdec_inst_init(inst);\n"
                "\t\tif (!rc)\n"
                "\t\t\trc = msm_vdec_ctrl_init(inst, &msm_vidc_ctrl_ops);\n"
                "\t} else if (session_type == MSM_VIDC_ENCODER) {\n"
                "\t\trc = msm_venc_inst_init(inst);\n"
                "\t\tif (!rc)\n"
                "\t\t\trc = msm_venc_ctrl_init(inst, &msm_vidc_ctrl_ops);\n"
                "\t}\n",
            ),
            (
                "\tDEINIT_MSM_VIDC_LIST(&inst->timestamps);\n"
                "\n"
                "err_invalid_sid:\n"
                "\tput_sid(inst->sid);\n"
                "\tkfree(inst);\n",
                "\tDEINIT_MSM_VIDC_LIST(&inst->timestamps);\n"
                "\tput_sid(inst->sid);\n"
                "\n"
                "err_invalid_sid:\n"
                "\tkfree(inst);\n",
            ),
            (
                "\tcore = inst->core;\n"
                "\n"
                "\tfor (i = 0; i < MAX_PORT_NUM; i++)\n"
                "\t\tvb2_queue_release(&inst->bufq[i].vb2_bufq);\n",
                "\tcore = inst->core;\n"
                "\n"
                "\tmsm_vidc_debugfs_deinit_inst(inst);\n"
                "\n"
                "\tfor (i = 0; i < MAX_PORT_NUM; i++)\n"
                "\t\tvb2_queue_release(&inst->bufq[i].vb2_bufq);\n",
            ),
            (
                "\tmutex_destroy(&inst->lock);\n"
                "\n"
                "\tmsm_vidc_debugfs_deinit_inst(inst);\n"
                "\n"
                "\tpr_info(VIDC_DBG_TAG \"Closed video instance: %pK\\n\",\n",
                "\tmutex_destroy(&inst->lock);\n"
                "\n"
                "\tpr_info(VIDC_DBG_TAG \"Closed video instance: %pK\\n\",\n",
            ),
            (
                "\tmsm_comm_session_clean(inst);\n"
                "\tmsm_comm_memory_drain(inst);\n"
                "\n"
                "\tkref_put(&inst->kref, close_helper);\n",
                "\tmsm_comm_session_clean(inst);\n"
                "\tmsm_comm_memory_drain(inst);\n"
                "\tcancel_delayed_work_sync(&inst->batch_work);\n"
                "\n"
                "\tkref_put(&inst->kref, close_helper);\n",
            ),
        ],
    )

    # =========================================================================
    # 9. techpack/video/msm/vidc/msm_vidc_buffer_calculations.c (4 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_buffer_calculations.c",
        "/* COS17_R6_VIDC_BUFCALC_FIX */",
        "msm_vidc_buffer_calculations.c fix num_vpp_pipes div0, platform_data NULL, ROI_EXTRADATA_SIZE ceil bug",
        [
            (
                "\tnum_vpp_pipes = inst->core->platform_data->num_vpp_pipes;\n"
                "\tf = &inst->fmts[INPUT_PORT].v4l2_fmt;\n",
                "\tnum_vpp_pipes = inst->core->platform_data->num_vpp_pipes; /* COS17_R6_VIDC_BUFCALC_FIX */\n"
                "\tif (!num_vpp_pipes) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: invalid num_vpp_pipes\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tf = &inst->fmts[INPUT_PORT].v4l2_fmt;\n",
            ),
            (
                "\tnum_vpp_pipes = inst->core->platform_data->num_vpp_pipes;\n"
                "\tf = &inst->fmts[OUTPUT_PORT].v4l2_fmt;\n",
                "\tnum_vpp_pipes = inst->core->platform_data->num_vpp_pipes;\n"
                "\tif (!num_vpp_pipes) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: invalid num_vpp_pipes\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tf = &inst->fmts[OUTPUT_PORT].v4l2_fmt;\n",
            ),
            (
                "\tif (!inst)\n"
                "\t\treturn;\n"
                "\n"
                "\tinst->buffer_size_calculators = NULL;\n"
                "\tcore = inst->core;\n"
                "\tvpu = core->platform_data->vpu_ver;\n",
                "\tif (!inst || !inst->core || !inst->core->platform_data)\n"
                "\t\treturn;\n"
                "\n"
                "\tinst->buffer_size_calculators = NULL;\n"
                "\tcore = inst->core;\n"
                "\tvpu = core->platform_data->vpu_ver;\n",
            ),
            (
                "static inline u32 ROI_EXTRADATA_SIZE(\n"
                "\tu32 width, u32 height, u32 lcu_size) {\n"
                "\tu32 lcu_width = 0;\n"
                "\tu32 lcu_height = 0;\n"
                "\tu32 n_shift = 0;\n"
                "\n"
                "\twhile (lcu_size && !(lcu_size & 0x1)) {\n"
                "\t\tn_shift++;\n"
                "\t\tlcu_size = lcu_size >> 1;\n"
                "\t}\n"
                "\tlcu_width = (width + (lcu_size - 1)) >> n_shift;\n"
                "\tlcu_height = (height + (lcu_size - 1)) >> n_shift;\n",
                "static inline u32 ROI_EXTRADATA_SIZE(\n"
                "\tu32 width, u32 height, u32 lcu_size) {\n"
                "\tu32 lcu_width = 0;\n"
                "\tu32 lcu_height = 0;\n"
                "\tu32 n_shift = 0;\n"
                "\tu32 orig_lcu = lcu_size;\n"
                "\n"
                "\tif (!orig_lcu)\n"
                "\t\treturn 0;\n"
                "\n"
                "\twhile (lcu_size && !(lcu_size & 0x1)) {\n"
                "\t\tn_shift++;\n"
                "\t\tlcu_size = lcu_size >> 1;\n"
                "\t}\n"
                "\tlcu_width = (width + (orig_lcu - 1)) >> n_shift;\n"
                "\tlcu_height = (height + (orig_lcu - 1)) >> n_shift;\n",
            ),
        ],
    )

    # =========================================================================
    # 10. techpack/video/msm/vidc/msm_vidc_bus_ar50lite.c (2 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_bus_ar50lite.c",
        "/* COS17_R6_VIDC_BUS_AR50_FIX */",
        "msm_vidc_bus_ar50lite.c guard lcu_size <= 0 div-by-zero in encoder and decoder bus calculators",
        [
            (
                "\tref_c_read_factor = FP(0, 75, 100); /* 1.5/2  ( 1.5 Cache efficiency )*/\n"
                "\n"
                "\tfps = d->fps;\n"
                "\twidth = max(d->output_width, BASELINE_DIMENSIONS.width);\n"
                "\theight = max(d->output_height, BASELINE_DIMENSIONS.height);\n"
                "\tbitrate = d->bitrate > 0 ? (d->bitrate + 1000000 - 1) / 1000000 :\n"
                "\t\t__lut(width, height, fps)->bitrate;\n"
                "\tlcu_size = d->lcu_size;\n",
                "\tref_c_read_factor = FP(0, 75, 100); /* 1.5/2  ( 1.5 Cache efficiency )*/ /* COS17_R6_VIDC_BUS_AR50_FIX */\n"
                "\n"
                "\tfps = d->fps;\n"
                "\twidth = max(d->output_width, BASELINE_DIMENSIONS.width);\n"
                "\theight = max(d->output_height, BASELINE_DIMENSIONS.height);\n"
                "\tbitrate = d->bitrate > 0 ? (d->bitrate + 1000000 - 1) / 1000000 :\n"
                "\t\t__lut(width, height, fps)->bitrate;\n"
                "\tlcu_size = d->lcu_size;\n"
                "\tif (lcu_size <= 0)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tvsp_read_factor = 6;\n"
                "\n"
                "\tfps = d->fps;\n"
                "\twidth = max(d->output_width, BASELINE_DIMENSIONS.width);\n"
                "\theight = max(d->output_height, BASELINE_DIMENSIONS.height);\n"
                "\tbitrate = d->bitrate > 0 ? (d->bitrate + 1000000 - 1) / 1000000 :\n"
                "\t\t__lut(width, height, fps)->bitrate;\n"
                "\tlcu_size = d->lcu_size;\n",
                "\tvsp_read_factor = 6;\n"
                "\n"
                "\tfps = d->fps;\n"
                "\twidth = max(d->output_width, BASELINE_DIMENSIONS.width);\n"
                "\theight = max(d->output_height, BASELINE_DIMENSIONS.height);\n"
                "\tbitrate = d->bitrate > 0 ? (d->bitrate + 1000000 - 1) / 1000000 :\n"
                "\t\t__lut(width, height, fps)->bitrate;\n"
                "\tlcu_size = d->lcu_size;\n"
                "\tif (lcu_size <= 0)\n"
                "\t\treturn 0;\n",
            ),
        ],
    )

    # =========================================================================
    # 11. techpack/video/msm/vidc/msm_vidc_bus_iris2.c (6 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_bus_iris2.c",
        "/* COS17_R6_VIDC_BUS_IRIS2_FIX */",
        "msm_vidc_bus_iris2.c guard lcu_size/output dims/compression factor zero divisors",
        [
            (
                "\tlcu_size = d->lcu_size;\n"
                "\n"
                "\tdpb_bpp = __bpp(d->color_formats[0], d->sid);\n"
                "\n"
                "\tunified_dpb_opb = d->num_formats == 1;\n"
                "\n"
                "\tdpb_opb_scaling_ratio = fp_div(FP_INT(d->input_width * d->input_height),\n"
                "\t\tFP_INT(d->output_width * d->output_height));\n",
                "\tlcu_size = d->lcu_size; /* COS17_R6_VIDC_BUS_IRIS2_FIX */\n"
                "\tif (lcu_size <= 0)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tdpb_bpp = __bpp(d->color_formats[0], d->sid);\n"
                "\n"
                "\tunified_dpb_opb = d->num_formats == 1;\n"
                "\n"
                "\tdpb_opb_scaling_ratio = (d->output_width && d->output_height) ?\n"
                "\t\tfp_div(FP_INT(d->input_width * d->input_height),\n"
                "\t\t\tFP_INT(d->output_width * d->output_height)) : FP_ONE;\n"
                "\tif (!dpb_opb_scaling_ratio)\n"
                "\t\tdpb_opb_scaling_ratio = FP_ONE;\n",
            ),
            (
                "\tinteger_part = Q16_INT(d->compression_ratio);\n"
                "\tfrac_part = Q16_FRAC(d->compression_ratio);\n"
                "\tdpb_read_compression_factor = FP(integer_part, frac_part, 100);\n",
                "\tinteger_part = Q16_INT(d->compression_ratio);\n"
                "\tfrac_part = Q16_FRAC(d->compression_ratio);\n"
                "\tdpb_read_compression_factor = FP(integer_part, frac_part, 100);\n"
                "\tif (!dpb_read_compression_factor)\n"
                "\t\tdpb_read_compression_factor = FP_ONE;\n",
            ),
            (
                "\tddr.opb_write = fp_div(fp_mult(dpb_factor, ddr.opb_write),\n"
                "\t\tfp_mult(dpb_opb_scaling_ratio, opb_write_compression_factor));\n",
                "\tddr.opb_write = fp_div(fp_mult(dpb_factor, ddr.opb_write),\n"
                "\t\tfp_mult(dpb_opb_scaling_ratio,\n"
                "\t\t\topb_write_compression_factor) ?: FP_ONE);\n",
            ),
            (
                "\tdownscaling_ratio = fp_div(FP_INT(d->input_width * d->input_height),\n"
                "\t\tFP_INT(d->output_width * d->output_height));\n"
                "\tdownscaling_ratio = max(downscaling_ratio, FP_ONE);\n"
                "\tbitrate = d->bitrate > 0 ? DIV_ROUND_UP(d->bitrate, 1000000) :\n"
                "\t\t__lut(width, height, fps)->bitrate;\n"
                "\tlcu_size = d->lcu_size;\n",
                "\tdownscaling_ratio = (d->output_width && d->output_height) ?\n"
                "\t\tfp_div(FP_INT(d->input_width * d->input_height),\n"
                "\t\t\tFP_INT(d->output_width * d->output_height)) : FP_ONE;\n"
                "\tdownscaling_ratio = max(downscaling_ratio, FP_ONE);\n"
                "\tbitrate = d->bitrate > 0 ? DIV_ROUND_UP(d->bitrate, 1000000) :\n"
                "\t\t__lut(width, height, fps)->bitrate;\n"
                "\tlcu_size = d->lcu_size;\n"
                "\tif (lcu_size <= 0)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tinteger_part = Q16_INT(d->compression_ratio);\n"
                "\tfrac_part = Q16_FRAC(d->compression_ratio);\n"
                "\tdpb_compression_factor = FP(integer_part, frac_part, 100);\n",
                "\tinteger_part = Q16_INT(d->compression_ratio);\n"
                "\tfrac_part = Q16_FRAC(d->compression_ratio);\n"
                "\tdpb_compression_factor = FP(integer_part, frac_part, 100);\n"
                "\tif (!dpb_compression_factor)\n"
                "\t\tdpb_compression_factor = FP_ONE;\n",
            ),
            (
                "\tif (original_compression_enabled &&\n"
                "\t\tinput_compression_factor != FP_ONE) {\n"
                "\t\toriginal_compression_factor = input_compression_factor;\n"
                "\t\t/* Luma usually has lower compression factor than Chroma,\n"
                "\t\t * input cf is overall cf, add 1.08 factor for Luma cf\n"
                "\t\t */\n"
                "\t\toriginal_compression_factor_y =\n"
                "\t\t\tinput_compression_factor > FP(1, 8, 100) ?\n"
                "\t\t\tfp_div(input_compression_factor, FP(1, 8, 100)) :\n"
                "\t\t\tinput_compression_factor;\n"
                "\t}\n",
                "\tif (original_compression_enabled &&\n"
                "\t\tinput_compression_factor &&\n"
                "\t\tinput_compression_factor != FP_ONE) {\n"
                "\t\toriginal_compression_factor = input_compression_factor;\n"
                "\t\t/* Luma usually has lower compression factor than Chroma,\n"
                "\t\t * input cf is overall cf, add 1.08 factor for Luma cf\n"
                "\t\t */\n"
                "\t\toriginal_compression_factor_y =\n"
                "\t\t\tinput_compression_factor > FP(1, 8, 100) ?\n"
                "\t\t\tfp_div(input_compression_factor, FP(1, 8, 100)) :\n"
                "\t\t\tinput_compression_factor;\n"
                "\t}\n"
                "\tif (!original_compression_factor)\n"
                "\t\toriginal_compression_factor = FP_ONE;\n",
            ),
        ],
    )

    # =========================================================================
    # 12. techpack/video/msm/vidc/msm_vidc_clocks.c (8 hunks)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_clocks.c",
        "/* COS17_R6_VIDC_CLOCKS_FIX */",
        "msm_vidc_clocks.c fix clk table/core/entry NULL guards, work_route div0, 64-bit cycle/bitrate math",
        [
            (
                "\tallowed_clks_tbl = core->resources.allowed_clks_tbl;\n"
                "\tfreq = allowed_clks_tbl[0].clock_rate;\n",
                "\tallowed_clks_tbl = core->resources.allowed_clks_tbl; /* COS17_R6_VIDC_CLOCKS_FIX */\n"
                "\tif (!allowed_clks_tbl || !core->resources.allowed_clks_tbl_size)\n"
                "\t\treturn 0;\n"
                "\tfreq = allowed_clks_tbl[0].clock_rate;\n",
            ),
            (
                "\tcore = inst->core;\n"
                "\tdcvs = &inst->clk_data;\n"
                "\n"
                "\tmbs_per_second = msm_comm_get_inst_load_per_core(inst,\n"
                "\t\t\t\t\t\t\t LOAD_POWER);\n"
                "\n"
                "\tfps = msm_vidc_get_fps(inst);\n"
                "\n"
                "\t/*\n"
                "\t * Calculate vpp, vsp cycles separately for encoder and decoder.\n"
                "\t * Even though, most part is common now, in future it may change\n"
                "\t * between them.\n"
                "\t */\n"
                "\n"
                "\tfw_cycles = fps * inst->core->resources.fw_cycles;\n"
                "\tfw_vpp_cycles = fps * inst->core->resources.fw_vpp_cycles;\n"
                "\n"
                "\tif (inst->session_type == MSM_VIDC_ENCODER) {\n"
                "\t\tvpp_cycles_per_mb = inst->flags & VIDC_LOW_POWER ?\n"
                "\t\t\tinst->clk_data.entry->low_power_cycles :\n"
                "\t\t\tinst->clk_data.entry->vpp_cycles;\n"
                "\n"
                "\t\tvpp_cycles = mbs_per_second * vpp_cycles_per_mb;\n"
                "\t\t/* 21 / 20 is minimum overhead factor */\n"
                "\t\tvpp_cycles += max(vpp_cycles / 20, fw_vpp_cycles);\n"
                "\n"
                "\t\tvsp_cycles = mbs_per_second * inst->clk_data.entry->vsp_cycles;\n"
                "\n"
                "\t\t/* 10 / 7 is overhead factor */\n"
                "\t\tvsp_cycles += (inst->clk_data.bitrate * 10) / 7;\n"
                "\t} else if (inst->session_type == MSM_VIDC_DECODER) {\n"
                "\t\tvpp_cycles = mbs_per_second * inst->clk_data.entry->vpp_cycles;\n"
                "\t\t/* 21 / 20 is minimum overhead factor */\n"
                "\t\tvpp_cycles += max(vpp_cycles / 20, fw_vpp_cycles);\n"
                "\n"
                "\t\tvsp_cycles = mbs_per_second * inst->clk_data.entry->vsp_cycles;\n"
                "\t\t/* 10 / 7 is overhead factor */\n"
                "\t\tvsp_cycles += div_u64((fps * filled_len * 8 * 10), 7);\n",
                "\tif (!inst || !inst->core || !inst->clk_data.entry)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tcore = inst->core;\n"
                "\tdcvs = &inst->clk_data;\n"
                "\n"
                "\tmbs_per_second = msm_comm_get_inst_load_per_core(inst,\n"
                "\t\t\t\t\t\t\t LOAD_POWER);\n"
                "\n"
                "\tfps = msm_vidc_get_fps(inst);\n"
                "\n"
                "\t/*\n"
                "\t * Calculate vpp, vsp cycles separately for encoder and decoder.\n"
                "\t * Even though, most part is common now, in future it may change\n"
                "\t * between them.\n"
                "\t */\n"
                "\n"
                "\tfw_cycles = fps * inst->core->resources.fw_cycles;\n"
                "\tfw_vpp_cycles = fps * inst->core->resources.fw_vpp_cycles;\n"
                "\n"
                "\tif (inst->session_type == MSM_VIDC_ENCODER) {\n"
                "\t\tvpp_cycles_per_mb = inst->flags & VIDC_LOW_POWER ?\n"
                "\t\t\tinst->clk_data.entry->low_power_cycles :\n"
                "\t\t\tinst->clk_data.entry->vpp_cycles;\n"
                "\n"
                "\t\tvpp_cycles = (u64)mbs_per_second * vpp_cycles_per_mb;\n"
                "\t\t/* 21 / 20 is minimum overhead factor */\n"
                "\t\tvpp_cycles += max(vpp_cycles / 20, fw_vpp_cycles);\n"
                "\n"
                "\t\tvsp_cycles = (u64)mbs_per_second *\n"
                "\t\t\tinst->clk_data.entry->vsp_cycles;\n"
                "\n"
                "\t\t/* 10 / 7 is overhead factor */\n"
                "\t\tvsp_cycles += div_u64((u64)inst->clk_data.bitrate * 10, 7);\n"
                "\t} else if (inst->session_type == MSM_VIDC_DECODER) {\n"
                "\t\tvpp_cycles = (u64)mbs_per_second *\n"
                "\t\t\tinst->clk_data.entry->vpp_cycles;\n"
                "\t\t/* 21 / 20 is minimum overhead factor */\n"
                "\t\tvpp_cycles += max(vpp_cycles / 20, fw_vpp_cycles);\n"
                "\n"
                "\t\tvsp_cycles = (u64)mbs_per_second *\n"
                "\t\t\tinst->clk_data.entry->vsp_cycles;\n"
                "\t\t/* 10 / 7 is overhead factor */\n"
                "\t\tvsp_cycles += div_u64((fps * filled_len * 8 * 10), 7);\n",
            ),
            (
                "\ts_vpr_l(inst->sid, \"Update DCVS Load\\n\");\n"
                "\tallowed_clks_tbl = core->resources.allowed_clks_tbl;\n"
                "\tfor (i = core->resources.allowed_clks_tbl_size - 1; i >= 0; i--) {\n",
                "\ts_vpr_l(inst->sid, \"Update DCVS Load\\n\");\n"
                "\tallowed_clks_tbl = core->resources.allowed_clks_tbl;\n"
                "\tif (!allowed_clks_tbl || !core->resources.allowed_clks_tbl_size)\n"
                "\t\treturn (unsigned long)freq;\n"
                "\tfor (i = core->resources.allowed_clks_tbl_size - 1; i >= 0; i--) {\n",
            ),
            (
                "\tu64 bitrate = 0;\n"
                "\n"
                "\tcore = inst->core;\n"
                "\tdcvs = &inst->clk_data;\n"
                "\n"
                "\tmbs_per_second = msm_comm_get_inst_load_per_core(inst,\n"
                "\t\t\t\t\t\t\t LOAD_POWER);\n"
                "\n"
                "\tfps = msm_vidc_get_fps(inst);\n"
                "\n"
                "\t/*\n"
                "\t * Calculate vpp, vsp, fw cycles separately for encoder and decoder.\n"
                "\t * Even though, most part is common now, in future it may change\n"
                "\t * between them.\n"
                "\t */\n"
                "\n"
                "\tfw_cycles = fps * inst->core->resources.fw_cycles;\n"
                "\tfw_vpp_cycles = fps * inst->core->resources.fw_vpp_cycles;\n"
                "\n"
                "\tif (inst->session_type == MSM_VIDC_ENCODER) {\n"
                "\t\tvpp_cycles_per_mb = inst->flags & VIDC_LOW_POWER ?\n"
                "\t\t\tinst->clk_data.entry->low_power_cycles :\n"
                "\t\t\tinst->clk_data.entry->vpp_cycles;\n"
                "\n"
                "\t\tvpp_cycles = mbs_per_second * vpp_cycles_per_mb /\n"
                "\t\t\t\tinst->clk_data.work_route;\n",
                "\tu64 bitrate = 0;\n"
                "\n"
                "\tif (!inst || !inst->core || !inst->clk_data.entry)\n"
                "\t\treturn 0;\n"
                "\tif (!inst->clk_data.work_route)\n"
                "\t\treturn msm_vidc_max_freq(inst->core, inst->sid);\n"
                "\n"
                "\tcore = inst->core;\n"
                "\tdcvs = &inst->clk_data;\n"
                "\n"
                "\tmbs_per_second = msm_comm_get_inst_load_per_core(inst,\n"
                "\t\t\t\t\t\t\t LOAD_POWER);\n"
                "\n"
                "\tfps = msm_vidc_get_fps(inst);\n"
                "\n"
                "\t/*\n"
                "\t * Calculate vpp, vsp, fw cycles separately for encoder and decoder.\n"
                "\t * Even though, most part is common now, in future it may change\n"
                "\t * between them.\n"
                "\t */\n"
                "\n"
                "\tfw_cycles = (u64)fps * inst->core->resources.fw_cycles;\n"
                "\tfw_vpp_cycles = (u64)fps * inst->core->resources.fw_vpp_cycles;\n"
                "\n"
                "\tif (inst->session_type == MSM_VIDC_ENCODER) {\n"
                "\t\tvpp_cycles_per_mb = inst->flags & VIDC_LOW_POWER ?\n"
                "\t\t\tinst->clk_data.entry->low_power_cycles :\n"
                "\t\t\tinst->clk_data.entry->vpp_cycles;\n"
                "\n"
                "\t\tvpp_cycles = div_u64((u64)mbs_per_second * vpp_cycles_per_mb,\n"
                "\t\t\t\tinst->clk_data.work_route);\n",
            ),
            (
                "\t\tvsp_cycles += mbs_per_second * base_cycles;\n"
                "\n"
                "\t} else if (inst->session_type == MSM_VIDC_DECODER) {\n"
                "\t\t/* VPP */\n"
                "\t\tvpp_cycles = mbs_per_second * inst->clk_data.entry->vpp_cycles /\n"
                "\t\t\t\tinst->clk_data.work_route;\n"
                "\t\t/* 21 / 20 is minimum overhead factor */\n"
                "\t\tvpp_cycles += max(vpp_cycles / 20, fw_vpp_cycles);\n"
                "\t\t/* 1.059 is multi-pipe overhead */\n"
                "\t\tif (inst->clk_data.work_route > 1)\n"
                "\t\t\tvpp_cycles += div_u64(vpp_cycles * 59, 1000);\n"
                "\n"
                "\t\t/* VSP */\n"
                "\t\tcodec = get_v4l2_codec(inst);\n"
                "\t\tbase_cycles = inst->has_bframe ?\n"
                "\t\t\t\t80 : inst->clk_data.entry->vsp_cycles;\n"
                "\t\tbitrate = fps * filled_len * 8;\n"
                "\t\tvsp_cycles = bitrate;\n"
                "\n"
                "\t\tif (codec == V4L2_PIX_FMT_VP9) {\n"
                "\t\t\tvsp_cycles = div_u64(vsp_cycles * 170, 100);\n"
                "\t\t} else if (inst->entropy_mode == HFI_H264_ENTROPY_CABAC) {\n"
                "\t\t\tvsp_cycles = div_u64(vsp_cycles * 135, 100);\n"
                "\t\t} else {\n"
                "\t\t\tbase_cycles = 0;\n"
                "\t\t\tvsp_cycles = div_u64(vsp_cycles, 2);\n"
                "\t\t}\n"
                "\t\t/* VSP FW Overhead 1.05 */\n"
                "\t\tvsp_cycles = div_u64(vsp_cycles * 21, 20);\n"
                "\n"
                "\t\tif (inst->clk_data.work_mode == HFI_WORKMODE_1)\n"
                "\t\t\tvsp_cycles = vsp_cycles * 3;\n"
                "\n"
                "\t\tvsp_cycles += mbs_per_second * base_cycles;\n",
                "\t\tvsp_cycles += (u64)mbs_per_second * base_cycles;\n"
                "\n"
                "\t} else if (inst->session_type == MSM_VIDC_DECODER) {\n"
                "\t\t/* VPP */\n"
                "\t\tvpp_cycles = div_u64((u64)mbs_per_second *\n"
                "\t\t\t\tinst->clk_data.entry->vpp_cycles,\n"
                "\t\t\t\tinst->clk_data.work_route);\n"
                "\t\t/* 21 / 20 is minimum overhead factor */\n"
                "\t\tvpp_cycles += max(vpp_cycles / 20, fw_vpp_cycles);\n"
                "\t\t/* 1.059 is multi-pipe overhead */\n"
                "\t\tif (inst->clk_data.work_route > 1)\n"
                "\t\t\tvpp_cycles += div_u64(vpp_cycles * 59, 1000);\n"
                "\n"
                "\t\t/* VSP */\n"
                "\t\tcodec = get_v4l2_codec(inst);\n"
                "\t\tbase_cycles = inst->has_bframe ?\n"
                "\t\t\t\t80 : inst->clk_data.entry->vsp_cycles;\n"
                "\t\tbitrate = (u64)fps * filled_len * 8;\n"
                "\t\tvsp_cycles = bitrate;\n"
                "\n"
                "\t\tif (codec == V4L2_PIX_FMT_VP9) {\n"
                "\t\t\tvsp_cycles = div_u64(vsp_cycles * 170, 100);\n"
                "\t\t} else if (inst->entropy_mode == HFI_H264_ENTROPY_CABAC) {\n"
                "\t\t\tvsp_cycles = div_u64(vsp_cycles * 135, 100);\n"
                "\t\t} else {\n"
                "\t\t\tbase_cycles = 0;\n"
                "\t\t\tvsp_cycles = div_u64(vsp_cycles, 2);\n"
                "\t\t}\n"
                "\t\t/* VSP FW Overhead 1.05 */\n"
                "\t\tvsp_cycles = div_u64(vsp_cycles * 21, 20);\n"
                "\n"
                "\t\tif (inst->clk_data.work_mode == HFI_WORKMODE_1)\n"
                "\t\t\tvsp_cycles = vsp_cycles * 3;\n"
                "\n"
                "\t\tvsp_cycles += (u64)mbs_per_second * base_cycles;\n",
            ),
            (
                "\thdev = core->device;\n"
                "\tcurr_time_ns = ktime_get_ns();\n"
                "\tallowed_clks_tbl = core->resources.allowed_clks_tbl;\n"
                "\tif (!allowed_clks_tbl) {\n"
                "\t\ts_vpr_e(sid, \"%s: Invalid parameters\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!core || !core->device) {\n"
                "\t\ts_vpr_e(sid, \"%s: Invalid core\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\thdev = core->device;\n"
                "\tcurr_time_ns = ktime_get_ns();\n"
                "\tallowed_clks_tbl = core->resources.allowed_clks_tbl;\n"
                "\tif (!allowed_clks_tbl || !core->resources.allowed_clks_tbl_size) {\n"
                "\t\ts_vpr_e(sid, \"%s: Invalid parameters\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tallowed_clks_tbl = core->resources.allowed_clks_tbl;\n"
                "\tif (inst->session_type == MSM_VIDC_ENCODER &&\n",
                "\tallowed_clks_tbl = core->resources.allowed_clks_tbl;\n"
                "\tif (!allowed_clks_tbl || !core->resources.allowed_clks_tbl_size)\n"
                "\t\treturn;\n"
                "\tif (inst->session_type == MSM_VIDC_ENCODER &&\n",
            ),
            (
                "\tif (!core)\n"
                "\t\treturn;\n"
                "\n"
                "\tvpu = core->platform_data->vpu_ver;\n",
                "\tif (!core || !core->platform_data)\n"
                "\t\treturn;\n"
                "\n"
                "\tvpu = core->platform_data->vpu_ver;\n",
            ),
        ],
    )

    # =========================================================================
    # 13. techpack/video/msm/vidc/msm_vidc_common.c (23 hunks; preserves COS17_VIDC_COMMON_DPB_RECON_FIX & COS17_R2_VIDC_RBR_KREF_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_common.c",
        "/* COS17_R6_VIDC_COMMON_FIX */",
        "msm_vidc_common.c fix ctrl unwind, session_clean lock, fbd leak, thermal UAF, EOS list/SMEM, get_vidc_buffer unwind, div0s",
        [
            (
                "\tif (ret_val) {\n"
                "\t\ts_vpr_e(inst->sid, \"Control handler init failed, %d\\n\",\n"
                "\t\t\t\tinst->ctrl_handler.error);\n"
                "\t\treturn ret_val;\n"
                "\t}\n",
                "\tif (ret_val) { /* COS17_R6_VIDC_COMMON_FIX */\n"
                "\t\ts_vpr_e(inst->sid, \"Control handler init failed, %d\\n\",\n"
                "\t\t\t\tinst->ctrl_handler.error);\n"
                "\t\tkfree(inst->ctrls);\n"
                "\t\tinst->ctrls = NULL;\n"
                "\t\treturn ret_val;\n"
                "\t}\n",
            ),
            (
                "\t\tif (!ctrl) {\n"
                "\t\t\ts_vpr_e(inst->sid, \"%s: invalid ctrl %s\\n\", __func__,\n"
                "\t\t\t\t drv_ctrls[idx].name);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tret_val = inst->ctrl_handler.error;\n"
                "\t\tif (ret_val) {\n"
                "\t\t\ts_vpr_e(inst->sid,\n"
                "\t\t\t\t\"Error adding ctrl (%s) to ctrl handle, %d\\n\",\n"
                "\t\t\t\tdrv_ctrls[idx].name, inst->ctrl_handler.error);\n"
                "\t\t\treturn ret_val;\n"
                "\t\t}\n",
                "\t\tif (!ctrl) {\n"
                "\t\t\ts_vpr_e(inst->sid, \"%s: invalid ctrl %s\\n\", __func__,\n"
                "\t\t\t\t drv_ctrls[idx].name);\n"
                "\t\t\tv4l2_ctrl_handler_free(&inst->ctrl_handler);\n"
                "\t\t\tkfree(inst->ctrls);\n"
                "\t\t\tinst->ctrls = NULL;\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tret_val = inst->ctrl_handler.error;\n"
                "\t\tif (ret_val) {\n"
                "\t\t\ts_vpr_e(inst->sid,\n"
                "\t\t\t\t\"Error adding ctrl (%s) to ctrl handle, %d\\n\",\n"
                "\t\t\t\tdrv_ctrls[idx].name, inst->ctrl_handler.error);\n"
                "\t\t\tv4l2_ctrl_handler_free(&inst->ctrl_handler);\n"
                "\t\t\tkfree(inst->ctrls);\n"
                "\t\t\tinst->ctrls = NULL;\n"
                "\t\t\treturn ret_val;\n"
                "\t\t}\n",
            ),
            (
                "\tkfree(inst->ctrls);\n"
                "\tv4l2_ctrl_handler_free(&inst->ctrl_handler);\n",
                "\tkfree(inst->ctrls);\n"
                "\tinst->ctrls = NULL;\n"
                "\tinst->num_ctrls = 0;\n"
                "\tv4l2_ctrl_handler_free(&inst->ctrl_handler);\n",
            ),
            (
                "\tif (!inst->session) {\n"
                "\t\ts_vpr_h(inst->sid, \"%s: inst %pK session already cleaned\\n\",\n"
                "\t\t\t__func__, inst);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\thdev = inst->core->device;\n"
                "\tmutex_lock(&inst->lock);\n",
                "\thdev = inst->core->device;\n"
                "\tmutex_lock(&inst->lock);\n"
                "\tif (!inst->session) {\n"
                "\t\ts_vpr_h(inst->sid, \"%s: inst %pK session already cleaned\\n\",\n"
                "\t\t\t__func__, inst);\n"
                "\t\tmutex_unlock(&inst->lock);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tif (fill_buf_done->buffer_type == HAL_BUFFER_OUTPUT2 &&\n"
                "\t\tfill_buf_done->flags1 & HAL_BUFFERFLAG_READONLY) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: Read only buffer not allowed for OPB\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tgoto exit;\n"
                "\t}\n",
                "\tif (fill_buf_done->buffer_type == HAL_BUFFER_OUTPUT2 &&\n"
                "\t\tfill_buf_done->flags1 & HAL_BUFFERFLAG_READONLY) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: Read only buffer not allowed for OPB\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tkref_put_mbuf(mbuf);\n"
                "\t\tgoto exit;\n"
                "\t}\n",
            ),
            (
                "\tallowed_clks_tbl = core->resources.allowed_clks_tbl;\n"
                "\tfor (i = 0; i < core->resources.allowed_clks_tbl_size; i++) {\n",
                "\tallowed_clks_tbl = core->resources.allowed_clks_tbl;\n"
                "\tif (!allowed_clks_tbl || !core->resources.allowed_clks_tbl_size)\n"
                "\t\treturn false;\n"
                "\tfor (i = 0; i < core->resources.allowed_clks_tbl_size; i++) {\n",
            ),
            (
                "\tmutex_lock(&core->lock);\n"
                "\tlist_for_each_entry(inst, &core->instances, list) {\n"
                "\t\tif (!inst->session)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tmutex_unlock(&core->lock);\n"
                "\t\tif (inst->state >= MSM_VIDC_OPEN_DONE &&\n"
                "\t\t\tinst->state < MSM_VIDC_CLOSE_DONE) {\n"
                "\t\t\ts_vpr_e(inst->sid, \"%s: abort inst %pK\\n\",\n"
                "\t\t\t\t__func__, inst);\n"
                "\t\t\trc = msm_comm_session_abort(inst);\n"
                "\t\t\tif (rc) {\n"
                "\t\t\t\ts_vpr_e(inst->sid,\n"
                "\t\t\t\t\t\"%s: session_abort failed rc: %d\\n\",\n"
                "\t\t\t\t\t__func__, rc);\n"
                "\t\t\t\tgoto err_sess_abort;\n"
                "\t\t\t}\n"
                "\t\t\tchange_inst_state(inst, MSM_VIDC_CORE_INVALID);\n"
                "\t\t\ts_vpr_e(inst->sid, \"%s: Send sys error for inst %pK\\n\",\n"
                "\t\t\t\t__func__, inst);\n"
                "\t\t\tmsm_vidc_queue_v4l2_event(inst,\n"
                "\t\t\t\t\tV4L2_EVENT_MSM_VIDC_SYS_ERROR);\n"
                "\t\t} else {\n"
                "\t\t\tmsm_comm_generate_session_error(inst);\n"
                "\t\t}\n"
                "\t\tmutex_lock(&core->lock);\n"
                "\t}\n"
                "\tmutex_unlock(&core->lock);\n",
                "\twhile (true) {\n"
                "\t\tstruct msm_vidc_inst *target = NULL;\n"
                "\n"
                "\t\tmutex_lock(&core->lock);\n"
                "\t\tlist_for_each_entry(inst, &core->instances, list) {\n"
                "\t\t\tif (!inst->session ||\n"
                "\t\t\t\tinst->state == MSM_VIDC_CORE_INVALID)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tif (kref_get_unless_zero(&inst->kref)) {\n"
                "\t\t\t\ttarget = inst;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&core->lock);\n"
                "\t\tif (!target)\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (target->state >= MSM_VIDC_OPEN_DONE &&\n"
                "\t\t\ttarget->state < MSM_VIDC_CLOSE_DONE) {\n"
                "\t\t\ts_vpr_e(target->sid, \"%s: abort inst %pK\\n\",\n"
                "\t\t\t\t__func__, target);\n"
                "\t\t\trc = msm_comm_session_abort(target);\n"
                "\t\t\tif (rc) {\n"
                "\t\t\t\ts_vpr_e(target->sid,\n"
                "\t\t\t\t\t\"%s: session_abort failed rc: %d\\n\",\n"
                "\t\t\t\t\t__func__, rc);\n"
                "\t\t\t\tput_inst(target);\n"
                "\t\t\t\tgoto err_sess_abort;\n"
                "\t\t\t}\n"
                "\t\t\tchange_inst_state(target, MSM_VIDC_CORE_INVALID);\n"
                "\t\t\ts_vpr_e(target->sid, \"%s: Send sys error for inst %pK\\n\",\n"
                "\t\t\t\t__func__, target);\n"
                "\t\t\tmsm_vidc_queue_v4l2_event(target,\n"
                "\t\t\t\t\tV4L2_EVENT_MSM_VIDC_SYS_ERROR);\n"
                "\t\t} else {\n"
                "\t\t\tmsm_comm_generate_session_error(target);\n"
                "\t\t\tchange_inst_state(target, MSM_VIDC_CORE_INVALID);\n"
                "\t\t}\n"
                "\t\tput_inst(target);\n"
                "\t}\n",
            ),
            (
                "\t\t\t\tbuffer_info.extradata_addr =\n"
                "\t\t\t\tinst->dpb_extra_binfo->smem.device_addr;\n"
                "\t\t\t\tbuffer_info.extradata_size =\n"
                "\t\t\t\t\tinst->dpb_extra_binfo->smem.size;\n",
                "\t\t\t\tif (inst->dpb_extra_binfo) {\n"
                "\t\t\t\t\tbuffer_info.extradata_addr =\n"
                "\t\t\t\t\t\tinst->dpb_extra_binfo->smem.device_addr;\n"
                "\t\t\t\t\tbuffer_info.extradata_size =\n"
                "\t\t\t\t\t\tinst->dpb_extra_binfo->smem.size;\n"
                "\t\t\t\t}\n",
            ),
            (
                "\t\trc = call_hfi_op(hdev, session_etb, inst->session,\n"
                "\t\t\t\t&data);\n"
                "\t\tbinfo->is_queued = 1;\n",
                "\t\trc = call_hfi_op(hdev, session_etb, inst->session,\n"
                "\t\t\t\t&data);\n"
                "\t\tif (rc) {\n"
                "\t\t\ts_vpr_e(inst->sid, \"Failed queueing EOS buffer: %d\\n\",\n"
                "\t\t\t\trc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tbinfo->is_queued = 1;\n",
            ),
            (
                "\t\trc = msm_vidc_send_pending_eos_buffers(inst);\n"
                "\t\tif (rc) {\n"
                "\t\t\ts_vpr_e(inst->sid,\n"
                "\t\t\t\t\"Failed pending_eos_buffers sending\\n\");\n"
                "\t\t\tlist_del(&binfo->list);\n"
                "\t\t\tkfree(binfo);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\trc = msm_vidc_send_pending_eos_buffers(inst);\n"
                "\t\tif (rc) {\n"
                "\t\t\tstruct eos_buf *cur, *tmp;\n"
                "\t\t\tbool removed = false;\n"
                "\n"
                "\t\t\ts_vpr_e(inst->sid,\n"
                "\t\t\t\t\"Failed pending_eos_buffers sending\\n\");\n"
                "\t\t\tmutex_lock(&inst->eosbufs.lock);\n"
                "\t\t\tlist_for_each_entry_safe(cur, tmp,\n"
                "\t\t\t\t\t&inst->eosbufs.list, list) {\n"
                "\t\t\t\tif (cur == binfo && !cur->is_queued) {\n"
                "\t\t\t\t\tlist_del(&cur->list);\n"
                "\t\t\t\t\tremoved = true;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tmutex_unlock(&inst->eosbufs.lock);\n"
                "\t\t\tif (removed) {\n"
                "\t\t\t\tmsm_comm_smem_free(inst, &binfo->smem);\n"
                "\t\t\t\tkfree(binfo);\n"
                "\t\t\t}\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\tctrl = get_ctrl(inst, V4L2_CID_MPEG_VIDC_SUPERFRAME);\n"
                "\tsuperframe_count = ctrl->val;\n"
                "\tif (superframe_count > VIDC_SUPERFRAME_MAX) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: wrong superframe count %d, max %d\\n\",\n"
                "\t\t\t__func__, superframe_count, VIDC_SUPERFRAME_MAX);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tts_delta_us = 1000000 / (inst->clk_data.frame_rate >> 16);\n"
                "\tf = &inst->fmts[INPUT_PORT].v4l2_fmt;\n"
                "\thfi_fmt = msm_comm_convert_color_fmt(f->fmt.pix_mp.pixelformat,\n"
                "\t\t\t\t\tinst->sid);\n"
                "\tframe_size = VENUS_BUFFER_SIZE(hfi_fmt, f->fmt.pix_mp.width,\n"
                "\t\t\tf->fmt.pix_mp.height);\n"
                "\tif (frame_size * superframe_count !=\n"
                "\t\tmbuf->vvb.vb2_buf.planes[0].length) {\n",
                "\tctrl = get_ctrl(inst, V4L2_CID_MPEG_VIDC_SUPERFRAME);\n"
                "\tsuperframe_count = ctrl->val;\n"
                "\tif (!superframe_count || superframe_count > VIDC_SUPERFRAME_MAX) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: wrong superframe count %d, max %d\\n\",\n"
                "\t\t\t__func__, superframe_count, VIDC_SUPERFRAME_MAX);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!(inst->clk_data.frame_rate >> 16)) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: invalid frame rate\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tts_delta_us = 1000000 / (inst->clk_data.frame_rate >> 16);\n"
                "\tf = &inst->fmts[INPUT_PORT].v4l2_fmt;\n"
                "\thfi_fmt = msm_comm_convert_color_fmt(f->fmt.pix_mp.pixelformat,\n"
                "\t\t\t\t\tinst->sid);\n"
                "\tframe_size = VENUS_BUFFER_SIZE(hfi_fmt, f->fmt.pix_mp.width,\n"
                "\t\t\tf->fmt.pix_mp.height);\n"
                "\tif ((u64)frame_size * superframe_count !=\n"
                "\t\tmbuf->vvb.vb2_buf.planes[0].length) {\n",
            ),
            (
                "\tmutex_lock(&inst->outputbufs.lock);\n"
                "\tif (list_empty(&inst->outputbufs.list)) {\n"
                "\t\ts_vpr_h(inst->sid, \"%s: No OUTPUT buffers allocated\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tmutex_unlock(&inst->outputbufs.lock);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tmutex_unlock(&inst->outputbufs.lock);\n",
                "\tmutex_lock(&inst->outputbufs.lock);\n"
                "\tif (list_empty(&inst->outputbufs.list)) {\n"
                "\t\tif (inst->dpb_extra_binfo) {\n"
                "\t\t\tmsm_comm_smem_free(inst, &inst->dpb_extra_binfo->smem);\n"
                "\t\t\tkfree(inst->dpb_extra_binfo);\n"
                "\t\t\tinst->dpb_extra_binfo = NULL;\n"
                "\t\t}\n"
                "\t\ts_vpr_h(inst->sid, \"%s: No OUTPUT buffers allocated\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\tmutex_unlock(&inst->outputbufs.lock);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tmutex_unlock(&inst->outputbufs.lock);\n",
            ),
            (
                "\tip_flush = !!(flags & V4L2_CMD_FLUSH_OUTPUT);\n"
                "\top_flush = !!(flags & V4L2_CMD_FLUSH_CAPTURE);\n"
                "\tif (ip_flush && !op_flush) {\n",
                "\tip_flush = !!(flags & V4L2_CMD_FLUSH_OUTPUT);\n"
                "\top_flush = !!(flags & V4L2_CMD_FLUSH_CAPTURE);\n"
                "\tif (!ip_flush && !op_flush) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: invalid flush flags %#x\\n\",\n"
                "\t\t\t__func__, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (ip_flush && !op_flush) {\n",
            ),
            (
                "\tmemory_limits_tbl = core->resources.mem_limit_tbl;\n"
                "\tmemory_limits_tbl_size = core->resources.memory_limit_table_size;\n"
                "\tmemory_limit_mbytes = ((u64)totalram_pages * PAGE_SIZE) >> 20;\n",
                "\tmemory_limits_tbl = core->resources.mem_limit_tbl;\n"
                "\tmemory_limits_tbl_size = core->resources.memory_limit_table_size;\n"
                "\tif (!memory_limits_tbl || !memory_limits_tbl_size)\n"
                "\t\treturn 0;\n"
                "\tmemory_limit_mbytes = ((u64)totalram_pages * PAGE_SIZE) >> 20;\n",
            ),
            (
                "\tx_min = (1<<16)/inst->capability.cap[CAP_SCALE_X].min;\n"
                "\ty_min = (1<<16)/inst->capability.cap[CAP_SCALE_Y].min;\n"
                "\tx_max = inst->capability.cap[CAP_SCALE_X].max >> 16;\n"
                "\ty_max = inst->capability.cap[CAP_SCALE_Y].max >> 16;\n",
                "\tx_min = (1<<16)/inst->capability.cap[CAP_SCALE_X].min;\n"
                "\ty_min = (1<<16)/inst->capability.cap[CAP_SCALE_Y].min;\n"
                "\tx_max = inst->capability.cap[CAP_SCALE_X].max >> 16;\n"
                "\ty_max = inst->capability.cap[CAP_SCALE_Y].max >> 16;\n"
                "\tif (!x_min || !y_min)\n"
                "\t\treturn -ENOTSUPP;\n",
            ),
            (
                "\tunsigned long dma_planes[VB2_MAX_PLANES] = {0};\n"
                "\tstruct msm_vidc_buffer *mbuf;\n"
                "\tbool found = false;\n"
                "\tunsigned int i;\n",
                "\tunsigned long dma_planes[VB2_MAX_PLANES] = {0};\n"
                "\tunsigned int mapped[VB2_MAX_PLANES] = {0};\n"
                "\tstruct msm_vidc_buffer *mbuf = NULL;\n"
                "\tbool found = false;\n"
                "\tunsigned int i;\n",
            ),
            (
                "\t\trc = inst->smem_ops->smem_map_dma_buf(inst, &mbuf->smem[i]);\n"
                "\t\tif (rc) {\n"
                "\t\t\ts_vpr_e(inst->sid, \"%s: map failed.\\n\", __func__);\n"
                "\t\t\tgoto exit;\n"
                "\t\t}\n"
                "\t\t/* increase refcount as we get both fbd and rbr */\n"
                "\t\trc = inst->smem_ops->smem_map_dma_buf(inst, &mbuf->smem[i]);\n"
                "\t\tif (rc) {\n"
                "\t\t\ts_vpr_e(inst->sid, \"%s: map failed..\\n\", __func__);\n"
                "\t\t\tgoto exit;\n"
                "\t\t}\n",
                "\t\trc = inst->smem_ops->smem_map_dma_buf(inst, &mbuf->smem[i]);\n"
                "\t\tif (rc) {\n"
                "\t\t\ts_vpr_e(inst->sid, \"%s: map failed.\\n\", __func__);\n"
                "\t\t\tgoto exit;\n"
                "\t\t}\n"
                "\t\tmapped[i]++;\n"
                "\t\t/* increase refcount as we get both fbd and rbr */\n"
                "\t\trc = inst->smem_ops->smem_map_dma_buf(inst, &mbuf->smem[i]);\n"
                "\t\tif (rc) {\n"
                "\t\t\ts_vpr_e(inst->sid, \"%s: map failed..\\n\", __func__);\n"
                "\t\t\tgoto exit;\n"
                "\t\t}\n"
                "\t\tmapped[i]++;\n",
            ),
            (
                "exit:\n"
                "\ts_vpr_e(inst->sid, \"%s: %d\\n\", __func__, rc);\n"
                "\tmsm_comm_unmap_vidc_buffer(inst, mbuf);\n"
                "\tif (!found)\n"
                "\t\tkref_put_mbuf(mbuf);\n"
                "\tmutex_unlock(&inst->registeredbufs.lock);\n",
                "exit:\n"
                "\ts_vpr_e(inst->sid, \"%s: %d\\n\", __func__, rc);\n"
                "\tif (mbuf) {\n"
                "\t\tif (found) {\n"
                "\t\t\tfor (i = 0; i < VB2_MAX_PLANES; i++) {\n"
                "\t\t\t\twhile (mapped[i]--)\n"
                "\t\t\t\t\tinst->smem_ops->smem_unmap_dma_buf(\n"
                "\t\t\t\t\t\tinst, &mbuf->smem[i]);\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tmsm_comm_unmap_vidc_buffer(inst, mbuf);\n"
                "\t\t\tkref_put_mbuf(mbuf);\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&inst->registeredbufs.lock);\n",
            ),
            (
                "\tif (!inst || !inst->core || !inst->core->device) {\n"
                "\t\td_vpr_e(\"%s: invalid params %pK\\n\", __func__, inst);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\thdev = inst->core->device;\n"
                "\n"
                "\tsize = 2 * sizeof(u32)\n",
                "\tif (!inst || !inst->core || !inst->core->device || !pix_constraint) {\n"
                "\t\td_vpr_e(\"%s: invalid params %pK\\n\", __func__, inst);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\thdev = inst->core->device;\n"
                "\n"
                "\tsize = 2 * sizeof(u32)\n",
            ),
            (
                "\thdev = inst->core->device;\n"
                "\n"
                "\tskip_ratio = 0;\n"
                "\tintegral_part = ((capture_rate / cvp_rate) << 16);\n",
                "\tif (!inst || !inst->core || !inst->core->device || !cvp_rate)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\thdev = inst->core->device;\n"
                "\n"
                "\tskip_ratio = 0;\n"
                "\tintegral_part = ((capture_rate / cvp_rate) << 16);\n",
            ),
            (
                "\tfps = inst->clk_data.frame_rate >> 16;\n"
                "\twindow_size = inst->core->resources.avsync_window_size * fps;\n"
                "\twindow_size = DIV_ROUND_CLOSEST(window_size, 1000);\n"
                "\twindow_buffer = inst->clk_data.work_mode == HFI_WORKMODE_2 ? 2 : 0;\n"
                "\n"
                "\tmax_frame_size =\n"
                "\t\tinst->core->resources.allowed_clks_tbl[0].clock_rate / fps -\n",
                "\tfps = inst->clk_data.frame_rate >> 16;\n"
                "\tif (fps <= 0 || !inst->clk_data.entry ||\n"
                "\t\t!inst->core->resources.allowed_clks_tbl ||\n"
                "\t\t!inst->core->resources.allowed_clks_tbl_size)\n"
                "\t\treturn 0;\n"
                "\twindow_size = inst->core->resources.avsync_window_size * fps;\n"
                "\twindow_size = DIV_ROUND_CLOSEST(window_size, 1000);\n"
                "\tif (!window_size)\n"
                "\t\treturn 0;\n"
                "\twindow_buffer = inst->clk_data.work_mode == HFI_WORKMODE_2 ? 2 : 0;\n"
                "\n"
                "\tmax_frame_size =\n"
                "\t\tinst->core->resources.allowed_clks_tbl[0].clock_rate / fps -\n",
            ),
            (
                "\tu32 framerate = inst->clk_data.frame_rate;\n"
                "\tu32 interval;\n"
                "\tstruct msm_vidc_capability *capability;\n"
                "\tcapability = &inst->capability;\n"
                "\n"
                "\tif (timestamp_us <= prev_ts) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: invalid ts %llu, prev ts %llu\\n\",\n"
                "\t\t\t__func__, timestamp_us, prev_ts);\n"
                "\t\treturn framerate;\n"
                "\t}\n"
                "\tinterval = (u32)(timestamp_us - prev_ts);\n"
                "\tframerate = (1000000 + interval / 2) / interval;\n",
                "\tu32 framerate = inst->clk_data.frame_rate;\n"
                "\tu64 interval;\n"
                "\tstruct msm_vidc_capability *capability;\n"
                "\tcapability = &inst->capability;\n"
                "\n"
                "\tif (timestamp_us <= prev_ts) {\n"
                "\t\ts_vpr_e(inst->sid, \"%s: invalid ts %llu, prev ts %llu\\n\",\n"
                "\t\t\t__func__, timestamp_us, prev_ts);\n"
                "\t\treturn framerate;\n"
                "\t}\n"
                "\tinterval = timestamp_us - prev_ts;\n"
                "\tframerate = (u32)div64_u64(1000000ULL + (interval >> 1), interval);\n",
            ),
            (
                "\tif (!inst || !b) {\n"
                "\t\td_vpr_e(\"%s: invalid parameters\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tinput_tag = b->m.planes[0].reserved[MSM_VIDC_INPUT_TAG_1];\n",
                "\tif (!inst || !b || !b->m.planes || !b->length) {\n"
                "\t\td_vpr_e(\"%s: invalid parameters\\n\", __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tinput_tag = b->m.planes[0].reserved[MSM_VIDC_INPUT_TAG_1];\n",
            ),
        ],
    )

    # =========================================================================
    # 14. techpack/video/msm/vidc/msm_vidc_debug.c (8 hunks; preserves COS17_VIDC_DEBUG_LEVEL_EINVAL_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_debug.c",
        "/* COS17_R6_VIDC_DEBUG_FIX */",
        "msm_vidc_debug.c fix NULL core/sid guards, debugfs unwind/UAF ordering, num_planes OOB, update_log_ctxt missing return",
        [
            (
                "\tif (!buf)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!buf || !core) /* COS17_R6_VIDC_DEBUG_FIX */\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tstruct msm_vidc_core *core = filp->private_data;\n"
                "\tchar kbuf[MAX_DEBUG_LEVEL_STRING_LEN] = {0};\n"
                "\n"
                "\t/* filter partial writes and invalid commands */\n",
                "\tstruct msm_vidc_core *core = filp->private_data;\n"
                "\tchar kbuf[MAX_DEBUG_LEVEL_STRING_LEN] = {0};\n"
                "\n"
                "\tif (!core)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* filter partial writes and invalid commands */\n",
            ),
            (
                "failed_create_dir:\n"
                "\tif (dir)\n"
                "\t\tdebugfs_remove_recursive(vidc_driver->debugfs_root);\n",
                "failed_create_dir:\n"
                "\tif (dir)\n"
                "\t\tdebugfs_remove_recursive(dir);\n",
            ),
            (
                "\tif (!debugfs_create_file(\"info\", 0444, dir, core, &core_info_fops)) {\n"
                "\t\td_vpr_e(\"debugfs_create_file: fail\\n\");\n"
                "\t\tgoto failed_create_dir;\n"
                "\t}\n"
                "\tif (!debugfs_create_file(\"trigger_ssr\", 0200,\n"
                "\t\t\tdir, core, &ssr_fops)) {\n"
                "\t\td_vpr_e(\"debugfs_create_file: fail\\n\");\n"
                "\t\tgoto failed_create_dir;\n"
                "\t}\n"
                "\tif (!debugfs_create_file(\"debug_level\", 0644,\n"
                "\t\t\tparent, core, &debug_level_fops)) {\n"
                "\t\td_vpr_e(\"debugfs_create_file: fail\\n\");\n"
                "\t\tgoto failed_create_dir;\n"
                "\t}\n"
                "failed_create_dir:\n"
                "\treturn dir;\n",
                "\tif (IS_ERR_OR_NULL(debugfs_create_file(\"info\", 0444, dir, core,\n"
                "\t\t\t&core_info_fops))) {\n"
                "\t\td_vpr_e(\"debugfs_create_file: fail\\n\");\n"
                "\t\tgoto failed_create_file;\n"
                "\t}\n"
                "\tif (IS_ERR_OR_NULL(debugfs_create_file(\"trigger_ssr\", 0200,\n"
                "\t\t\tdir, core, &ssr_fops))) {\n"
                "\t\td_vpr_e(\"debugfs_create_file: fail\\n\");\n"
                "\t\tgoto failed_create_file;\n"
                "\t}\n"
                "\tif (IS_ERR_OR_NULL(debugfs_create_file(\"debug_level\", 0644,\n"
                "\t\t\tparent, core, &debug_level_fops))) {\n"
                "\t\td_vpr_e(\"debugfs_create_file: fail\\n\");\n"
                "\t\tgoto failed_create_file;\n"
                "\t}\n"
                "\treturn dir;\n"
                "failed_create_file:\n"
                "\tdebugfs_remove_recursive(dir);\n"
                "\tdir = NULL;\n"
                "failed_create_dir:\n"
                "\treturn dir;\n",
            ),
            (
                "\t\tfor (j = 0; j < f->fmt.pix_mp.num_planes; j++)\n",
                "\t\tfor (j = 0; j < min_t(int, f->fmt.pix_mp.num_planes,\n"
                "\t\t\t\tVIDEO_MAX_PLANES); j++)\n",
            ),
            (
                "void msm_vidc_debugfs_deinit_inst(struct msm_vidc_inst *inst)\n"
                "{\n"
                "\tstruct dentry *dentry = NULL;\n"
                "\n"
                "\tif (!inst || !inst->debugfs_root)\n"
                "\t\treturn;\n"
                "\n"
                "\tdentry = inst->debugfs_root;\n"
                "\tif (dentry->d_inode) {\n"
                "\t\ts_vpr_l(inst->sid, \"Destroy %pK\\n\", dentry->d_inode->i_private);\n"
                "\t\tkfree(dentry->d_inode->i_private);\n"
                "\t\tdentry->d_inode->i_private = NULL;\n"
                "\t}\n"
                "\tdebugfs_remove_recursive(dentry);\n"
                "\tinst->debugfs_root = NULL;\n"
                "}\n",
                "void msm_vidc_debugfs_deinit_inst(struct msm_vidc_inst *inst)\n"
                "{\n"
                "\tstruct dentry *dentry = NULL;\n"
                "\tvoid *idata = NULL;\n"
                "\n"
                "\tif (!inst || !inst->debugfs_root)\n"
                "\t\treturn;\n"
                "\n"
                "\tdentry = inst->debugfs_root;\n"
                "\tinst->debugfs_root = NULL;\n"
                "\tif (dentry->d_inode) {\n"
                "\t\tidata = dentry->d_inode->i_private;\n"
                "\t\tdentry->d_inode->i_private = NULL;\n"
                "\t}\n"
                "\tdebugfs_remove_recursive(dentry);\n"
                "\tif (idata) {\n"
                "\t\ts_vpr_l(inst->sid, \"Destroy %pK\\n\", idata);\n"
                "\t\tkfree(idata);\n"
                "\t}\n"
                "}\n",
            ),
            (
                "int get_sid(u32 *sid, u32 session_type)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tfor (i = 0; i < vidc_driver->num_ctxt; i++) {\n",
                "int get_sid(u32 *sid, u32 session_type)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tif (!sid || !vidc_driver || !vidc_driver->ctxt)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (i = 0; i < vidc_driver->num_ctxt; i++) {\n",
            ),
            (
                "\tif (!sid || sid > vidc_driver->num_ctxt) {\n"
                "\t\td_vpr_e(\"%s: invalid sid %#x\\n\",\n"
                "\t\t\t__func__, sid);\n"
                "\t}\n",
                "\tif (!vidc_driver || !vidc_driver->ctxt ||\n"
                "\t\t!sid || sid > vidc_driver->num_ctxt) {\n"
                "\t\td_vpr_e(\"%s: invalid sid %#x\\n\",\n"
                "\t\t\t__func__, sid);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 15. techpack/video/msm/vidc/msm_vidc_res_parse.c (6 hunks; preserves COS17_VIDC_RES_OF_NODE_LOCK_FIX)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_res_parse.c",
        "/* COS17_R6_VIDC_RES_PARSE_FIX */",
        "msm_vidc_res_parse.c fix negative len, free_*_table zero counts, u32_table div0/ZERO_SIZE_PTR, bus/reg/domain guards",
        [
            (
                "\tnum_elements = len / sizeof(u32);\n"
                "\tif (num_elements <= 0) {\n"
                "\t\td_vpr_e(\"%s not specified in device tree\\n\", name);\n"
                "\t\tgoto fail_read;\n"
                "\t}\n",
                "\tif (len <= 0) { /* COS17_R6_VIDC_RES_PARSE_FIX */\n"
                "\t\td_vpr_e(\"%s not specified in device tree\\n\", name);\n"
                "\t\tgoto fail_read;\n"
                "\t}\n"
                "\tnum_elements = (size_t)len / sizeof(u32);\n"
                "\tif (!num_elements) {\n"
                "\t\td_vpr_e(\"%s not specified in device tree\\n\", name);\n"
                "\t\tgoto fail_read;\n"
                "\t}\n",
            ),
            (
                "static inline void msm_vidc_free_allowed_clocks_table(\n"
                "\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->allowed_clks_tbl = NULL;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_cycles_per_mb_table(\n"
                "\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->clock_freq_tbl.clk_prof_entries = NULL;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_reg_table(\n"
                "\t\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->reg_set.reg_tbl = NULL;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_qdss_addr_table(\n"
                "\t\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->qdss_addr_set.addr_tbl = NULL;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_bus_table(\n"
                "\t\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->bus_set.bus_tbl = NULL;\n"
                "\tres->bus_set.count = 0;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_buffer_usage_table(\n"
                "\t\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->buffer_usage_set.buffer_usage_tbl = NULL;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_regulator_table(\n"
                "\t\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tint c = 0;\n"
                "\n"
                "\tfor (c = 0; c < res->regulator_set.count; ++c) {\n"
                "\t\tstruct regulator_info *rinfo =\n"
                "\t\t\t&res->regulator_set.regulator_tbl[c];\n"
                "\n"
                "\t\trinfo->name = NULL;\n"
                "\t}\n"
                "\n"
                "\tres->regulator_set.regulator_tbl = NULL;\n"
                "\tres->regulator_set.count = 0;\n"
                "}\n",
                "static inline void msm_vidc_free_allowed_clocks_table(\n"
                "\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->allowed_clks_tbl = NULL;\n"
                "\tres->allowed_clks_tbl_size = 0;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_cycles_per_mb_table(\n"
                "\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->clock_freq_tbl.clk_prof_entries = NULL;\n"
                "\tres->clock_freq_tbl.count = 0;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_reg_table(\n"
                "\t\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->reg_set.reg_tbl = NULL;\n"
                "\tres->reg_set.count = 0;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_qdss_addr_table(\n"
                "\t\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->qdss_addr_set.addr_tbl = NULL;\n"
                "\tres->qdss_addr_set.count = 0;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_bus_table(\n"
                "\t\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->bus_set.bus_tbl = NULL;\n"
                "\tres->bus_set.count = 0;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_buffer_usage_table(\n"
                "\t\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tres->buffer_usage_set.buffer_usage_tbl = NULL;\n"
                "\tres->buffer_usage_set.count = 0;\n"
                "}\n"
                "\n"
                "static inline void msm_vidc_free_regulator_table(\n"
                "\t\t\tstruct msm_vidc_platform_resources *res)\n"
                "{\n"
                "\tint c = 0;\n"
                "\n"
                "\tif (res->regulator_set.regulator_tbl) {\n"
                "\t\tfor (c = 0; c < res->regulator_set.count; ++c) {\n"
                "\t\t\tstruct regulator_info *rinfo =\n"
                "\t\t\t\t&res->regulator_set.regulator_tbl[c];\n"
                "\n"
                "\t\t\trinfo->name = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tres->regulator_set.regulator_tbl = NULL;\n"
                "\tres->regulator_set.count = 0;\n"
                "}\n",
            ),
            (
                "\tnum_elemts = get_u32_array_num_elements(of_node, table_name);\n"
                "\tif (!num_elemts) {\n"
                "\t\td_vpr_e(\"no elements in %s\\n\", table_name);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tnum_elemts /= struct_size / sizeof(u32);\n",
                "\tif (struct_size < (int)sizeof(u32)) {\n"
                "\t\td_vpr_e(\"Invalid struct size %d for %s\\n\",\n"
                "\t\t\tstruct_size, table_name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tnum_elemts = get_u32_array_num_elements(of_node, table_name);\n"
                "\tif (!num_elemts) {\n"
                "\t\td_vpr_e(\"no elements in %s\\n\", table_name);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tnum_elemts /= struct_size / sizeof(u32);\n"
                "\tif (!num_elemts) {\n"
                "\t\td_vpr_e(\"not enough elements in %s\\n\", table_name);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tbuses->count = num_buses;\n"
                "\td_vpr_h(\"Found %d bus interconnects\\n\", num_buses);\n"
                "\n"
                "\tbus_ranges = kzalloc(2 * num_buses * sizeof(*bus_ranges), GFP_KERNEL);\n"
                "\tif (!bus_ranges) {\n"
                "\t\td_vpr_e(\"No memory to read bus ranges\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\trc = of_property_read_u32_array(pdev->dev.of_node,\n"
                "\t\t\t\t\"qcom,bus-range-kbps\", bus_ranges,\n"
                "\t\t\t\tnum_buses * 2);\n"
                "\tif (rc) {\n"
                "\t\td_vpr_e(\n"
                "\t\t\t\"Failed to read bus ranges: defaulting to <0 INT_MAX>\\n\");\n"
                "\t\tfor (c = 0; c < num_buses; c++) {\n"
                "\t\t\tbus_ranges[c * 2] = 0;\n"
                "\t\t\tbus_ranges[c * 2 + 1] = INT_MAX;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tbuses->bus_tbl = devm_kzalloc(&pdev->dev, num_buses *\n"
                "\t\t\t\tsizeof(*buses->bus_tbl), GFP_KERNEL);\n"
                "\tif (!buses->bus_tbl) {\n"
                "\t\td_vpr_e(\"No memory for bus table\\n\");\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tfor (c = 0; c < num_buses; c++) {\n"
                "\t\tstruct bus_info *bus = &res->bus_set.bus_tbl[c];\n"
                "\n"
                "\t\tof_property_read_string_index(pdev->dev.of_node,\n"
                "\t\t\t\"interconnect-names\", c, &bus->name);\n"
                "\n"
                "\t\tbus->dev = &pdev->dev;\n"
                "\t\tbus->range[0] = bus_ranges[c * 2];\n"
                "\t\tbus->range[1] = bus_ranges[c * 2 + 1];\n"
                "\n"
                "\t\td_vpr_h(\"Found bus %s\\n\", bus->name);\n"
                "\t}\n",
                "\td_vpr_h(\"Found %d bus interconnects\\n\", num_buses);\n"
                "\n"
                "\tbus_ranges = kzalloc(2 * num_buses * sizeof(*bus_ranges), GFP_KERNEL);\n"
                "\tif (!bus_ranges) {\n"
                "\t\td_vpr_e(\"No memory to read bus ranges\\n\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\trc = of_property_read_u32_array(pdev->dev.of_node,\n"
                "\t\t\t\t\"qcom,bus-range-kbps\", bus_ranges,\n"
                "\t\t\t\tnum_buses * 2);\n"
                "\tif (rc) {\n"
                "\t\td_vpr_e(\n"
                "\t\t\t\"Failed to read bus ranges: defaulting to <0 INT_MAX>\\n\");\n"
                "\t\tfor (c = 0; c < num_buses; c++) {\n"
                "\t\t\tbus_ranges[c * 2] = 0;\n"
                "\t\t\tbus_ranges[c * 2 + 1] = INT_MAX;\n"
                "\t\t}\n"
                "\t\trc = 0;\n"
                "\t}\n"
                "\n"
                "\tbuses->bus_tbl = devm_kzalloc(&pdev->dev, num_buses *\n"
                "\t\t\t\tsizeof(*buses->bus_tbl), GFP_KERNEL);\n"
                "\tif (!buses->bus_tbl) {\n"
                "\t\td_vpr_e(\"No memory for bus table\\n\");\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tfor (c = 0; c < num_buses; c++) {\n"
                "\t\tstruct bus_info *bus = &res->bus_set.bus_tbl[c];\n"
                "\n"
                "\t\trc = of_property_read_string_index(pdev->dev.of_node,\n"
                "\t\t\t\"interconnect-names\", c, &bus->name);\n"
                "\t\tif (rc) {\n"
                "\t\t\td_vpr_e(\"Failed to read bus name at %d: %d\\n\", c, rc);\n"
                "\t\t\tgoto exit;\n"
                "\t\t}\n"
                "\n"
                "\t\tbus->dev = &pdev->dev;\n"
                "\t\tbus->range[0] = bus_ranges[c * 2];\n"
                "\t\tbus->range[1] = bus_ranges[c * 2 + 1];\n"
                "\n"
                "\t\td_vpr_h(\"Found bus %s\\n\", bus->name);\n"
                "\t}\n"
                "\tbuses->count = num_buses;\n",
            ),
            (
                "\tregulators->regulator_tbl = devm_kzalloc(&pdev->dev,\n"
                "\t\t\tsizeof(*regulators->regulator_tbl) *\n"
                "\t\t\treg_count, GFP_KERNEL);\n",
                "\tif (!reg_count)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tregulators->regulator_tbl = devm_kzalloc(&pdev->dev,\n"
                "\t\t\tsizeof(*regulators->regulator_tbl) *\n"
                "\t\t\treg_count, GFP_KERNEL);\n",
            ),
            (
                "\tiommu_set_fault_handler(cb->domain,\n"
                "\t\tmsm_vidc_smmu_fault_handler, (void *)core);\n",
                "\tif (cb->domain)\n"
                "\t\tiommu_set_fault_handler(cb->domain,\n"
                "\t\t\tmsm_vidc_smmu_fault_handler, (void *)core);\n",
            ),
        ],
    )

    # =========================================================================
    # 16. techpack/video/msm/vidc/vidc_hfi.c (1 hunk)
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/vidc_hfi.c",
        "/* COS17_R6_VIDC_HFI_INIT_FIX */",
        "vidc_hfi.c set rc = -EINVAL on unsupported HFI type instead of returning ERR_PTR(0)",
        [
            (
                "\tdefault:\n"
                "\t\td_vpr_e(\"Unsupported host-firmware interface\\n\");\n"
                "\t\tgoto err_hfi_init;\n",
                "\tdefault: /* COS17_R6_VIDC_HFI_INIT_FIX */\n"
                "\t\td_vpr_e(\"Unsupported host-firmware interface\\n\");\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto err_hfi_init;\n",
            ),
        ],
    )
