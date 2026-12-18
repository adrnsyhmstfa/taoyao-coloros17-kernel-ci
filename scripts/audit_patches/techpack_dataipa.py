"""Per-folder kernel audit patches for techpack/dataipa."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in techpack/dataipa."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_wdi3_i.c",
        "/* COS17_IPA_WDI3_IOREMAP_LEAK_FIX */",
        "ipa_wdi3_i.c check ioremap NULL and iounmap doorbell registers",
        [
            (
                "\t/* only 32 bit lsb is used */\n"
                "\tdb_addr = ioremap((phys_addr_t)(evt_ring_db_addr_low), 4);\n"
                "\t/*\n"
                "\t * IPA/GSI driver should ring the event DB once after\n"
                "\t * initialization of the event, with a value that is\n"
                "\t * outside of the ring range. Eg: ring base = 0x1000,\n"
                "\t * ring size = 0x100 => AP can write value > 0x1100\n"
                "\t * into the doorbell address. Eg: 0x 1110.\n"
                "\t * Use event ring base addr + event ring size + 1 element size.\n"
                "\t */\n"
                "\tdb_val = (u32)ep_rx->gsi_mem_info.evt_ring_base_addr;\n"
                "\tdb_val += ((in->is_smmu_enabled) ? in->u_rx.rx_smmu.event_ring_size :\n"
                "\t\tin->u_rx.rx.event_ring_size);\n"
                "\tdb_val += GSI_EVT_RING_RE_SIZE_8B;\n"
                "\tiowrite32(db_val, db_addr);\n"
                "\tgsi_query_evt_ring_db_addr(ep_tx->gsi_evt_ring_hdl,\n"
                "\t\t&evt_ring_db_addr_low, &evt_ring_db_addr_high);\n"
                '\tIPADBG("RX base_addr 0x%x evt wp val: 0x%x\\n",\n'
                "\t\tep_rx->gsi_mem_info.evt_ring_base_addr, db_val);\n\n"
                "\t/* only 32 bit lsb is used */\n"
                "\tdb_addr = ioremap((phys_addr_t)(evt_ring_db_addr_low), 4);\n"
                "\t/*\n"
                "\t * IPA/GSI driver should ring the event DB once after\n"
                "\t * initialization of the event, with a value that is\n"
                "\t * outside of the ring range. Eg: ring base = 0x1000,\n"
                "\t * ring size = 0x100 => AP can write value > 0x1100\n"
                "\t * into the doorbell address. Eg: 0x 1110\n"
                "\t * Use event ring base addr + event ring size + 1 element size.\n"
                "\t */\n"
                "\tdb_val = (u32)ep_tx->gsi_mem_info.evt_ring_base_addr;\n"
                "\tdb_val += ((in->is_smmu_enabled) ? in->u_tx.tx_smmu.event_ring_size :\n"
                "\t\tin->u_tx.tx.event_ring_size);\n"
                "\tdb_val += ((ipa3_ctx->ipa_hw_type >= IPA_HW_v4_9) ?\n"
                "\t\tGSI_EVT_RING_RE_SIZE_32B : GSI_EVT_RING_RE_SIZE_16B);\n"
                "\tiowrite32(db_val, db_addr);",
                "\t/* only 32 bit lsb is used */ /* COS17_IPA_WDI3_IOREMAP_LEAK_FIX */\n"
                "\tdb_addr = ioremap((phys_addr_t)(evt_ring_db_addr_low), 4);\n"
                "\tif (!db_addr) {\n"
                '\t\tIPAERR("failed to ioremap rx evt ring db\\n");\n'
                "\t\tresult = -ENOMEM;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\t/*\n"
                "\t * IPA/GSI driver should ring the event DB once after\n"
                "\t * initialization of the event, with a value that is\n"
                "\t * outside of the ring range. Eg: ring base = 0x1000,\n"
                "\t * ring size = 0x100 => AP can write value > 0x1100\n"
                "\t * into the doorbell address. Eg: 0x 1110.\n"
                "\t * Use event ring base addr + event ring size + 1 element size.\n"
                "\t */\n"
                "\tdb_val = (u32)ep_rx->gsi_mem_info.evt_ring_base_addr;\n"
                "\tdb_val += ((in->is_smmu_enabled) ? in->u_rx.rx_smmu.event_ring_size :\n"
                "\t\tin->u_rx.rx.event_ring_size);\n"
                "\tdb_val += GSI_EVT_RING_RE_SIZE_8B;\n"
                "\tiowrite32(db_val, db_addr);\n"
                "\tiounmap(db_addr);\n"
                "\tgsi_query_evt_ring_db_addr(ep_tx->gsi_evt_ring_hdl,\n"
                "\t\t&evt_ring_db_addr_low, &evt_ring_db_addr_high);\n"
                '\tIPADBG("RX base_addr 0x%x evt wp val: 0x%x\\n",\n'
                "\t\tep_rx->gsi_mem_info.evt_ring_base_addr, db_val);\n\n"
                "\t/* only 32 bit lsb is used */\n"
                "\tdb_addr = ioremap((phys_addr_t)(evt_ring_db_addr_low), 4);\n"
                "\tif (!db_addr) {\n"
                '\t\tIPAERR("failed to ioremap tx evt ring db\\n");\n'
                "\t\tresult = -ENOMEM;\n"
                "\t\tgoto fail;\n"
                "\t}\n"
                "\t/*\n"
                "\t * IPA/GSI driver should ring the event DB once after\n"
                "\t * initialization of the event, with a value that is\n"
                "\t * outside of the ring range. Eg: ring base = 0x1000,\n"
                "\t * ring size = 0x100 => AP can write value > 0x1100\n"
                "\t * into the doorbell address. Eg: 0x 1110\n"
                "\t * Use event ring base addr + event ring size + 1 element size.\n"
                "\t */\n"
                "\tdb_val = (u32)ep_tx->gsi_mem_info.evt_ring_base_addr;\n"
                "\tdb_val += ((in->is_smmu_enabled) ? in->u_tx.tx_smmu.event_ring_size :\n"
                "\t\tin->u_tx.tx.event_ring_size);\n"
                "\tdb_val += ((ipa3_ctx->ipa_hw_type >= IPA_HW_v4_9) ?\n"
                "\t\tGSI_EVT_RING_RE_SIZE_32B : GSI_EVT_RING_RE_SIZE_16B);\n"
                "\tiowrite32(db_val, db_addr);\n"
                "\tiounmap(db_addr);",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa.c",
        "/* COS17_IPA_CORE_IOCTL_LOG_FIX */",
        "ipa.c fix log_buffer[0] OOM check, RM ioctl active client refcount leak, and compat_ioctl return",
        [
            (
                "\tif (ipa3_ctx->ipa3_active_clients_logging.log_buffer == NULL) {\n"
                '\t\tpr_err("Active Clients Logging memory allocation failed\\n");\n'
                "\t\tgoto bail;\n"
                "\t}",
                "\tif (ipa3_ctx->ipa3_active_clients_logging.log_buffer[0] == NULL ||\n"
                "\t    !active_clients_table_buf) { /* COS17_IPA_CORE_IOCTL_LOG_FIX */\n"
                "\t\tkfree(ipa3_ctx->ipa3_active_clients_logging.log_buffer[0]);\n"
                "\t\tipa3_ctx->ipa3_active_clients_logging.log_buffer[0] = NULL;\n"
                "\t\tkfree(active_clients_table_buf);\n"
                "\t\tactive_clients_table_buf = NULL;\n"
                '\t\tpr_err("Active Clients Logging memory allocation failed\\n");\n'
                "\t\tgoto bail;\n"
                "\t}",
            ),
            (
                "\tcase IPA_IOC_RM_ADD_DEPENDENCY:\n"
                "\t\t/* IPA RM is deprecate because IPA PM is used */\n"
                '\t\tIPAERR("using obselete command: IPA_IOC_RM_ADD_DEPENDENCY");\n'
                "\t\treturn -EINVAL;\n\n"
                "\tcase IPA_IOC_RM_DEL_DEPENDENCY:\n"
                "\t\t/* IPA RM is deprecate because IPA PM is used */\n"
                '\t\tIPAERR("using obselete command: IPA_IOC_RM_DEL_DEPENDENCY");\n'
                "\t\treturn -EINVAL;",
                "\tcase IPA_IOC_RM_ADD_DEPENDENCY:\n"
                "\t\t/* IPA RM is deprecate because IPA PM is used */\n"
                '\t\tIPAERR("using obselete command: IPA_IOC_RM_ADD_DEPENDENCY");\n'
                "\t\tretval = -EINVAL;\n"
                "\t\tbreak;\n\n"
                "\tcase IPA_IOC_RM_DEL_DEPENDENCY:\n"
                "\t\t/* IPA RM is deprecate because IPA PM is used */\n"
                '\t\tIPAERR("using obselete command: IPA_IOC_RM_DEL_DEPENDENCY");\n'
                "\t\tretval = -EINVAL;\n"
                "\t\tbreak;",
            ),
            (
                "\tstruct ipa_ioc_nat_ipv6ct_table_alloc32 table_alloc32;\n"
                "\tstruct ipa_ioc_nat_ipv6ct_table_alloc table_alloc;\n\n"
                "\tretval = copy_from_user(&table_alloc32, (const void __user *)arg,\n"
                "\t\tsizeof(struct ipa_ioc_nat_ipv6ct_table_alloc32));\n"
                "\tif (retval)\n"
                "\t\treturn retval;\n\n"
                "\ttable_alloc.size = (size_t)table_alloc32.size;\n"
                "\ttable_alloc.offset = (off_t)table_alloc32.offset;\n\n"
                "\tretval = alloc_func(&table_alloc);\n"
                "\tif (retval)\n"
                "\t\treturn retval;\n\n"
                "\tif (table_alloc.offset) {\n"
                "\t\ttable_alloc32.offset = (compat_off_t)table_alloc.offset;\n"
                "\t\tretval = copy_to_user((void __user *)arg, &table_alloc32,\n"
                "\t\t\tsizeof(struct ipa_ioc_nat_ipv6ct_table_alloc32));\n"
                "\t}\n\n"
                "\treturn retval;",
                "\tstruct ipa_ioc_nat_ipv6ct_table_alloc32 table_alloc32 = { 0 };\n"
                "\tstruct ipa_ioc_nat_ipv6ct_table_alloc table_alloc = { 0 };\n\n"
                "\tif (copy_from_user(&table_alloc32, (const void __user *)arg,\n"
                "\t\tsizeof(struct ipa_ioc_nat_ipv6ct_table_alloc32)))\n"
                "\t\treturn -EFAULT;\n\n"
                "\ttable_alloc.size = (size_t)table_alloc32.size;\n"
                "\ttable_alloc.offset = (off_t)table_alloc32.offset;\n\n"
                "\tretval = alloc_func(&table_alloc);\n"
                "\tif (retval)\n"
                "\t\treturn retval;\n\n"
                "\tif (table_alloc.offset) {\n"
                "\t\ttable_alloc32.offset = (compat_off_t)table_alloc.offset;\n"
                "\t\tif (copy_to_user((void __user *)arg, &table_alloc32,\n"
                "\t\t\tsizeof(struct ipa_ioc_nat_ipv6ct_table_alloc32)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t}\n\n"
                "\treturn 0;",
            ),
            (
                "\tcase IPA_IOC_ALLOC_NAT_MEM32:\n"
                "\t\tretval = copy_from_user(&nat_mem32, (const void __user *)arg,\n"
                "\t\t\tsizeof(struct ipa3_ioc_nat_alloc_mem32));\n"
                "\t\tif (retval)\n"
                "\t\t\treturn retval;\n"
                "\t\tmemcpy(nat_mem.dev_name, nat_mem32.dev_name,\n"
                "\t\t\t\tIPA_RESOURCE_NAME_MAX);\n"
                "\t\tnat_mem.size = (size_t)nat_mem32.size;\n"
                "\t\tnat_mem.offset = (off_t)nat_mem32.offset;\n\n"
                "\t\t/* null terminate the string */\n"
                "\t\tnat_mem.dev_name[IPA_RESOURCE_NAME_MAX - 1] = '\\0';\n\n"
                "\t\tretval = ipa3_allocate_nat_device(&nat_mem);\n"
                "\t\tif (retval)\n"
                "\t\t\treturn retval;\n"
                "\t\tnat_mem32.offset = (compat_off_t)nat_mem.offset;\n"
                "\t\tretval = copy_to_user((void __user *)arg, &nat_mem32,\n"
                "\t\t\tsizeof(struct ipa3_ioc_nat_alloc_mem32));\n"
                "\t\treturn retval;",
                "\tcase IPA_IOC_ALLOC_NAT_MEM32:\n"
                "\t\tmemset(&nat_mem32, 0, sizeof(nat_mem32));\n"
                "\t\tmemset(&nat_mem, 0, sizeof(nat_mem));\n"
                "\t\tif (copy_from_user(&nat_mem32, (const void __user *)arg,\n"
                "\t\t\tsizeof(struct ipa3_ioc_nat_alloc_mem32)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\tmemcpy(nat_mem.dev_name, nat_mem32.dev_name,\n"
                "\t\t\t\tIPA_RESOURCE_NAME_MAX);\n"
                "\t\tnat_mem.size = (size_t)nat_mem32.size;\n"
                "\t\tnat_mem.offset = (off_t)nat_mem32.offset;\n\n"
                "\t\t/* null terminate the string */\n"
                "\t\tnat_mem.dev_name[IPA_RESOURCE_NAME_MAX - 1] = '\\0';\n\n"
                "\t\tretval = ipa3_allocate_nat_device(&nat_mem);\n"
                "\t\tif (retval)\n"
                "\t\t\treturn retval;\n"
                "\t\tnat_mem32.offset = (compat_off_t)nat_mem.offset;\n"
                "\t\tif (copy_to_user((void __user *)arg, &nat_mem32,\n"
                "\t\t\tsizeof(struct ipa3_ioc_nat_alloc_mem32)))\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\treturn 0;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_odl.c",
        "/* COS17_IPA_ODL_STACK_INIT_FIX */",
        "ipa_odl.c zero-initialize odl_pipe_info before copy_to_user",
        [
            (
                "\tstruct odl_agg_pipe_info odl_pipe_info;\n"
                "\tint retval = 0;",
                "\tstruct odl_agg_pipe_info odl_pipe_info = { 0 }; /* COS17_IPA_ODL_STACK_INIT_FIX */\n"
                "\tint retval = 0;",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/rmnet_ipa.c",
        "/* COS17_RMNET_IPA_IOCTL_STACK_FIX */",
        "rmnet_ipa.c zero-init ioctl stack structs and bail on copy_to_user error",
        [
            (
                "\tstruct rmnet_ioctl_extended_s ext_ioctl_data;\n"
                "\tstruct rmnet_ioctl_data_s ioctl_data;",
                "\tstruct rmnet_ioctl_extended_s ext_ioctl_data = { 0 }; /* COS17_RMNET_IPA_IOCTL_STACK_FIX */\n"
                "\tstruct rmnet_ioctl_data_s ioctl_data = { 0 };",
            ),
            (
                "\t\t\tif (copy_to_user((u8 *)ifr->ifr_ifru.ifru_data,\n"
                "\t\t\t\t&ext_ioctl_data,\n"
                "\t\t\t\tsizeof(struct rmnet_ioctl_extended_s)))\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\tif (copy_from_user(&ext_ioctl_data,\n"
                "\t\t\t\t(u8 *)ifr->ifr_ifru.ifru_data,\n"
                "\t\t\t\tsizeof(struct rmnet_ioctl_extended_s))) {\n"
                '\t\t\t\tIPAWANERR("copy extended ioctl data failed\\n");\n'
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t\t}\n"
                '\t\t\tIPAWANDBG("RMNET_IOCTL_GET_EPID return %d\\n",',
                "\t\t\tif (copy_to_user((u8 *)ifr->ifr_ifru.ifru_data,\n"
                "\t\t\t\t&ext_ioctl_data,\n"
                "\t\t\t\tsizeof(struct rmnet_ioctl_extended_s))) {\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tif (copy_from_user(&ext_ioctl_data,\n"
                "\t\t\t\t(u8 *)ifr->ifr_ifru.ifru_data,\n"
                "\t\t\t\tsizeof(struct rmnet_ioctl_extended_s))) {\n"
                '\t\t\t\tIPAWANERR("copy extended ioctl data failed\\n");\n'
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                '\t\t\tIPAWANDBG("RMNET_IOCTL_GET_EPID return %d\\n",',
            ),
            (
                "\t\t\tif (copy_to_user((u8 *)ifr->ifr_ifru.ifru_data,\n"
                "\t\t\t\t&ext_ioctl_data,\n"
                "\t\t\t\tsizeof(struct rmnet_ioctl_extended_s)))\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\tif (copy_from_user(&ext_ioctl_data,\n"
                "\t\t\t\t(u8 *)ifr->ifr_ifru.ifru_data,\n"
                "\t\t\t\tsizeof(struct rmnet_ioctl_extended_s))) {\n"
                '\t\t\t\tIPAWANERR("copy extended ioctl data failed\\n");\n'
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                '\t\t\tIPAWANDBG("RMNET_IOCTL_GET_EP_PAIR c: %d p: %d\\n",',
                "\t\t\tif (copy_to_user((u8 *)ifr->ifr_ifru.ifru_data,\n"
                "\t\t\t\t&ext_ioctl_data,\n"
                "\t\t\t\tsizeof(struct rmnet_ioctl_extended_s))) {\n"
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tif (copy_from_user(&ext_ioctl_data,\n"
                "\t\t\t\t(u8 *)ifr->ifr_ifru.ifru_data,\n"
                "\t\t\t\tsizeof(struct rmnet_ioctl_extended_s))) {\n"
                '\t\t\t\tIPAWANERR("copy extended ioctl data failed\\n");\n'
                "\t\t\t\trc = -EFAULT;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                '\t\t\tIPAWANDBG("RMNET_IOCTL_GET_EP_PAIR c: %d p: %d\\n",',
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_gsb.c",
        "/* COS17_IPA_GSB_SKB_BOUNDS_FIX */",
        "ipa_gsb.c validate skb->len before mux_hdr read and drop dead u8 < 0 check",
        [
            (
                "\t/* fetch iface handle from header */\n"
                "\tmux_hdr = (struct ipa_gsb_mux_hdr *)skb->data;\n"
                "\thdl = mux_hdr->iface_hdl;\n"
                "\tif ((hdl < 0) || (hdl >= MAX_SUPPORTED_IFACE) ||\n"
                "\t\t!ipa_gsb_ctx->iface[hdl]) {",
                "\t/* fetch iface handle from header */ /* COS17_IPA_GSB_SKB_BOUNDS_FIX */\n"
                "\tif (skb->len < sizeof(struct ipa_gsb_mux_hdr)) {\n"
                '\t\tIPA_GSB_ERR("short skb len %u\\n", skb->len);\n'
                "\t\tdev_kfree_skb_any(skb);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tmux_hdr = (struct ipa_gsb_mux_hdr *)skb->data;\n"
                "\thdl = mux_hdr->iface_hdl;\n"
                "\tif ((hdl >= MAX_SUPPORTED_IFACE) ||\n"
                "\t\t!ipa_gsb_ctx->iface[hdl]) {",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_flt.c",
        "/* COS17_IPA_FLT_NEG_EP_FIX */",
        "ipa_flt.c guard negative ipa_ep_idx before flt_tbl index",
        [
            (
                "\tif (ipa_ep_idx >= IPA3_MAX_NUM_PIPES) {\n"
                '\t\tIPAERR_RL("invalid ipa_ep_idx=%d\\n", ipa_ep_idx);\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (ipa_ep_idx < 0 || ipa_ep_idx >= IPA3_MAX_NUM_PIPES) { /* COS17_IPA_FLT_NEG_EP_FIX */\n"
                '\t\tIPAERR_RL("invalid ipa_ep_idx=%d\\n", ipa_ep_idx);\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_wigig_i.c",
        "/* COS17_IPA_WIGIG_NEG_EP_FIX */",
        "ipa_wigig_i.c guard any negative ipa_ep_idx before ep[] index",
        [
            (
                "\tipa_ep_idx = ipa_get_ep_mapping(client);\n"
                "\tif (ipa_ep_idx == IPA_EP_NOT_ALLOCATED ||\n"
                "\t\tipa_ep_idx >= IPA3_MAX_NUM_PIPES) {\n"
                '\t\tIPAERR("fail to get ep (%d) %d.\\n",\n'
                "\t\t\tclient, ipa_ep_idx);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\tif (ipa_ep_idx >= IPA3_MAX_NUM_PIPES) {\n"
                '\t\tIPAERR("ep %d out of range.\\n", ipa_ep_idx);\n'
                "\t\treturn -EFAULT;\n"
                "\t}",
                "\tipa_ep_idx = ipa_get_ep_mapping(client); /* COS17_IPA_WIGIG_NEG_EP_FIX */\n"
                "\tif (ipa_ep_idx < 0 || ipa_ep_idx >= IPA3_MAX_NUM_PIPES) {\n"
                '\t\tIPAERR("fail to get ep (%d) %d.\\n",\n'
                "\t\t\tclient, ipa_ep_idx);\n"
                "\t\treturn -EFAULT;\n"
                "\t}",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_qmi_service.c",
        "/* COS17_IPA_QMI_CTX_LEAK_FIX */",
        "ipa_qmi_service.c free ipa3_qmi_ctx if ipa3_svc_handle alloc fails",
        [
            (
                "destroy_qmi_handle:\n"
                "\tvfree(ipa3_qmi_ctx);\n"
                "destroy_ipa_A7_svc_wq:\n"
                "\tif (!ipa3_is_apq()) {\n"
                "\t\tvfree(ipa3_svc_handle);\n"
                "\t\tipa3_svc_handle = NULL;\n"
                "\t}\n"
                "\tipa3_qmi_ctx = NULL;",
                "destroy_qmi_handle:\n"
                "destroy_ipa_A7_svc_wq: /* COS17_IPA_QMI_CTX_LEAK_FIX */\n"
                "\tvfree(ipa3_qmi_ctx);\n"
                "\tif (!ipa3_is_apq()) {\n"
                "\t\tvfree(ipa3_svc_handle);\n"
                "\t\tipa3_svc_handle = NULL;\n"
                "\t}\n"
                "\tipa3_qmi_ctx = NULL;",
            ),
        ],
    )
