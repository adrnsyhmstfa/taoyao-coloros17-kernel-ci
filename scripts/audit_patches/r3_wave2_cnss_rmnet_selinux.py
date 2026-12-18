"""Round 3 deep semantic kernel audit patches — Wave 2 (SELinux, CNSS2, DataRmNet)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 3 Wave 2 SELinux, CNSS2, and DataRmNet fixes (40 compiled .o audited)."""
    # =========================================================================
    # 1. SELINUX (security/selinux/)
    #    NOTE: COS17_ENFORCE_GATE & COS17_ZYGOTE_SECCOMP_GATE live in
    #    apply_cos17_patches.py::patch_coloros17_selinux_gate() (hardened in R3).
    # =========================================================================

    # [R3-W2-1] security/selinux/hooks.c:
    # - selinux_sb_clone_mnt_opts(): propagate return value of sb_finish_set_opts(newsb).
    # - selinux_inode_setxattr(): require (value && size) before indexing str[size - 1]
    #   so empty-xattr calls (size == 0) cannot read str[-1] or underflow audit_size.
    apply_anchor_patch(
        kroot,
        patch_file,
        "security/selinux/hooks.c",
        "/* COS17_R3_SELINUX_HOOKS_FIX */",
        "selinux/hooks.c guard zero-size setxattr audit and propagate sb_finish_set_opts rc",
        [
            (
                "\tsb_finish_set_opts(newsb);\n"
                "out:\n"
                "\tmutex_unlock(&newsbsec->lock);\n"
                "\treturn rc;\n",
                "\trc = sb_finish_set_opts(newsb); /* COS17_R3_SELINUX_HOOKS_FIX */\n"
                "out:\n"
                "\tmutex_unlock(&newsbsec->lock);\n"
                "\treturn rc;\n",
            ),
            (
                "\t\t\tif (value) {\n"
                "\t\t\t\tconst char *str = value;\n"
                "\n"
                "\t\t\t\tif (str[size - 1] == '\\0')\n",
                "\t\t\tif (value && size) {\n"
                "\t\t\t\tconst char *str = value;\n"
                "\n"
                "\t\t\t\tif (str[size - 1] == '\\0')\n",
            ),
        ],
    )

    # [R3-W2-2] security/selinux/selinuxfs.c: unwind cleanly if kern_mount() fails in init_sel_fs()
    apply_anchor_patch(
        kroot,
        patch_file,
        "security/selinux/selinuxfs.c",
        "/* COS17_R3_SELINUXFS_INIT_FIX */",
        "selinuxfs.c bail out before d_hash_and_lookup when kern_mount fails",
        [
            (
                "\tselinux_null.mnt = selinuxfs_mount = kern_mount(&sel_fs_type);\n"
                "\tif (IS_ERR(selinuxfs_mount)) {\n"
                "\t\tpr_err(\"selinuxfs:  could not mount!\\n\");\n"
                "\t\terr = PTR_ERR(selinuxfs_mount);\n"
                "\t\tselinuxfs_mount = NULL;\n"
                "\t}\n"
                "\tselinux_null.dentry = d_hash_and_lookup(selinux_null.mnt->mnt_root,\n",
                "\tselinux_null.mnt = selinuxfs_mount = kern_mount(&sel_fs_type);\n"
                "\tif (IS_ERR(selinuxfs_mount)) { /* COS17_R3_SELINUXFS_INIT_FIX */\n"
                "\t\tpr_err(\"selinuxfs:  could not mount!\\n\");\n"
                "\t\terr = PTR_ERR(selinuxfs_mount);\n"
                "\t\tselinux_null.mnt = selinuxfs_mount = NULL;\n"
                "\t\tunregister_filesystem(&sel_fs_type);\n"
                "\t\tsysfs_remove_mount_point(fs_kobj, \"selinux\");\n"
                "\t\treturn err;\n"
                "\t}\n"
                "\tselinux_null.dentry = d_hash_and_lookup(selinux_null.mnt->mnt_root,\n",
            ),
        ],
    )

    # [R3-W2-3] security/selinux/netif.c: use list_for_each_entry_safe in sel_netif_flush()
    apply_anchor_patch(
        kroot,
        patch_file,
        "security/selinux/netif.c",
        "/* COS17_R3_SELINUX_NETIF_SAFE_FIX */",
        "selinux/netif.c use list_for_each_entry_safe when destroying entries in sel_netif_flush",
        [
            (
                "\tint idx;\n"
                "\tstruct sel_netif *netif;\n"
                "\n"
                "\tspin_lock_bh(&sel_netif_lock);\n"
                "\tfor (idx = 0; idx < SEL_NETIF_HASH_SIZE; idx++)\n"
                "\t\tlist_for_each_entry(netif, &sel_netif_hash[idx], list)\n"
                "\t\t\tsel_netif_destroy(netif);\n",
                "\tint idx;\n"
                "\tstruct sel_netif *netif, *tmp; /* COS17_R3_SELINUX_NETIF_SAFE_FIX */\n"
                "\n"
                "\tspin_lock_bh(&sel_netif_lock);\n"
                "\tfor (idx = 0; idx < SEL_NETIF_HASH_SIZE; idx++)\n"
                "\t\tlist_for_each_entry_safe(netif, tmp, &sel_netif_hash[idx], list)\n"
                "\t\t\tsel_netif_destroy(netif);\n",
            ),
        ],
    )

    # [R3-W2-4] security/selinux/ss/services.c:
    # - security_dump_masked_av(): zero-initialize permission_names[32].
    # - security_context_to_sid_core(): set context.len = strlen(str) + 1 (fixes slab OOB/heap overflow).
    # - convert_context(): use GFP_ATOMIC (called under sidtab spin_lock_irqsave).
    # - security_load_policy(): zero-init newmap and free state->ss->map.mapping on initial load error.
    # - security_sid_mls_copy() & security_net_peersid_resolve(): read sidtab & mls_enabled under policy_rwlock.
    apply_anchor_patch(
        kroot,
        patch_file,
        "security/selinux/ss/services.c",
        "/* COS17_R3_SELINUX_SERVICES_FIX */",
        "selinux/ss/services.c fix convert_context GFP_ATOMIC, context.len, policy_rwlock UAF, and uninit vars",
        [
            (
                "\tchar *scontext_name = NULL;\n"
                "\tchar *tcontext_name = NULL;\n"
                "\tchar *permission_names[32];\n",
                "\tchar *scontext_name = NULL; /* COS17_R3_SELINUX_SERVICES_FIX */\n"
                "\tchar *tcontext_name = NULL;\n"
                "\tchar *permission_names[32] = { NULL };\n",
            ),
            (
                "\tif (rc == -EINVAL && force) {\n"
                "\t\tcontext.str = str;\n"
                "\t\tcontext.len = scontext_len + 1;\n"
                "\t\tstr = NULL;\n",
                "\tif (rc == -EINVAL && force) {\n"
                "\t\tcontext.str = str;\n"
                "\t\tcontext.len = strlen(str) + 1;\n"
                "\t\tstr = NULL;\n",
            ),
            (
                "\tif (oldc->str) {\n"
                "\t\ts = kstrdup(oldc->str, GFP_KERNEL);\n",
                "\tif (oldc->str) {\n"
                "\t\ts = kstrdup(oldc->str, GFP_ATOMIC);\n",
            ),
            (
                "\tstruct selinux_mapping *oldmapping;\n"
                "\tstruct selinux_map newmap;\n",
                "\tstruct selinux_mapping *oldmapping;\n"
                "\tstruct selinux_map newmap = {};\n",
            ),
            (
                "\t\trc = policydb_load_isids(policydb, newsidtab);\n"
                "\t\tif (rc) {\n"
                "\t\t\tkfree(newsidtab);\n"
                "\t\t\tpolicydb_destroy(policydb);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
                "\t\trc = policydb_load_isids(policydb, newsidtab);\n"
                "\t\tif (rc) {\n"
                "\t\t\tkfree(newsidtab);\n"
                "\t\t\tkfree(state->ss->map.mapping);\n"
                "\t\t\tstate->ss->map.mapping = NULL;\n"
                "\t\t\tstate->ss->map.size = 0;\n"
                "\t\t\tpolicydb_destroy(policydb);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
            ),
            (
                "\tstruct policydb *policydb = &state->ss->policydb;\n"
                "\tstruct sidtab *sidtab = state->ss->sidtab;\n"
                "\tstruct context *context1;\n"
                "\tstruct context *context2;\n"
                "\tstruct context newcon;\n"
                "\tchar *s;\n"
                "\tu32 len;\n"
                "\tint rc;\n"
                "\n"
                "\trc = 0;\n"
                "\tif (!selinux_initialized(state) || !policydb->mls_enabled) {\n"
                "\t\t*new_sid = sid;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tcontext_init(&newcon);\n"
                "\n"
                "\tread_lock(&state->ss->policy_rwlock);\n",
                "\tstruct policydb *policydb;\n"
                "\tstruct sidtab *sidtab;\n"
                "\tstruct context *context1;\n"
                "\tstruct context *context2;\n"
                "\tstruct context newcon;\n"
                "\tchar *s;\n"
                "\tu32 len;\n"
                "\tint rc;\n"
                "\n"
                "\trc = 0;\n"
                "\tif (!selinux_initialized(state)) {\n"
                "\t\t*new_sid = sid;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tcontext_init(&newcon);\n"
                "\n"
                "\tread_lock(&state->ss->policy_rwlock);\n"
                "\tpolicydb = &state->ss->policydb;\n"
                "\tsidtab = state->ss->sidtab;\n"
                "\tif (!policydb->mls_enabled) {\n"
                "\t\t*new_sid = sid;\n"
                "\t\tgoto out_unlock;\n"
                "\t}\n",
            ),
            (
                "\tstruct policydb *policydb = &state->ss->policydb;\n"
                "\tstruct sidtab *sidtab = state->ss->sidtab;\n"
                "\tint rc;\n"
                "\tstruct context *nlbl_ctx;\n"
                "\tstruct context *xfrm_ctx;\n",
                "\tstruct policydb *policydb;\n"
                "\tstruct sidtab *sidtab;\n"
                "\tint rc;\n"
                "\tstruct context *nlbl_ctx;\n"
                "\tstruct context *xfrm_ctx;\n",
            ),
            (
                "\tif (!policydb->mls_enabled)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tread_lock(&state->ss->policy_rwlock);\n",
                "\tread_lock(&state->ss->policy_rwlock);\n"
                "\tpolicydb = &state->ss->policydb;\n"
                "\tsidtab = state->ss->sidtab;\n"
                "\tif (!policydb->mls_enabled) {\n"
                "\t\trc = 0;\n"
                "\t\tgoto out;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W2-5] security/selinux/ss/conditional.c:
    # - cond_evaluate_expr(): verify sp == 0 at end (prevent reading uninit s[0] on empty expr).
    # - cond_init_bool_indexes(): use kcalloc() instead of kmalloc_array().
    # - cond_read_av_list(): free partial data.head list on avtab_read_item() error.
    # - expr_isvalid(): require expr->bool != 0 for COND_BOOL.
    apply_anchor_patch(
        kroot,
        patch_file,
        "security/selinux/ss/conditional.c",
        "/* COS17_R3_SELINUX_COND_FIX */",
        "selinux/ss/conditional.c fix expr sp/bool validation, kcalloc, and cond_read_av_list error leak",
        [
            (
                "\t\tdefault:\n"
                "\t\t\treturn -1;\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn s[0];\n",
                "\t\tdefault:\n"
                "\t\t\treturn -1;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (sp != 0) /* COS17_R3_SELINUX_COND_FIX */\n"
                "\t\treturn -1;\n"
                "\treturn s[0];\n",
            ),
            (
                "\tp->bool_val_to_struct = kmalloc_array(p->p_bools.nprim,\n"
                "\t\t\t\t\t      sizeof(*p->bool_val_to_struct),\n"
                "\t\t\t\t\t      GFP_KERNEL);\n",
                "\tp->bool_val_to_struct = kcalloc(p->p_bools.nprim,\n"
                "\t\t\t\t\tsizeof(*p->bool_val_to_struct),\n"
                "\t\t\t\t\tGFP_KERNEL);\n",
            ),
            (
                "\tfor (i = 0; i < len; i++) {\n"
                "\t\trc = avtab_read_item(&p->te_cond_avtab, fp, p, cond_insertf,\n"
                "\t\t\t\t     &data);\n"
                "\t\tif (rc)\n"
                "\t\t\treturn rc;\n"
                "\t}\n",
                "\tfor (i = 0; i < len; i++) {\n"
                "\t\trc = avtab_read_item(&p->te_cond_avtab, fp, p, cond_insertf,\n"
                "\t\t\t\t     &data);\n"
                "\t\tif (rc) {\n"
                "\t\t\tcond_av_list_destroy(data.head);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tif (expr->bool > p->p_bools.nprim) {\n"
                "\t\tpr_err(\"SELinux: conditional expressions uses unknown bool.\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (expr->expr_type == COND_BOOL &&\n"
                "\t    (expr->bool == 0 || expr->bool > p->p_bools.nprim)) {\n"
                "\t\tpr_err(\"SELinux: conditional expressions uses unknown bool.\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W2-6] security/selinux/ss/policydb.c:
    # - ocontext_destroy(): free c->u.ibendport.dev_name for OCON_IBENDPORT.
    # - mls_read_range_helper(): reject items == 0.
    # - user/role/type_bounds_sanity_check(): bounds/NULL check instead of OOB / BUG_ON.
    # - string_to_av_perm(): check perdatum->value in [1..32] before 1U << (value - 1).
    # - range_read(): destroy r->level[0/1].cat ebitmaps before kfree(r) on error.
    apply_anchor_patch(
        kroot,
        patch_file,
        "security/selinux/ss/policydb.c",
        "/* COS17_R3_SELINUX_POLICYDB_FIX */",
        "selinux/ss/policydb.c fix OCON_IBENDPORT leak, mls items==0, bounds checks, av_perm shift, and range_read leak",
        [
            (
                "\tif (i == OCON_ISID || i == OCON_FS ||\n"
                "\t    i == OCON_NETIF || i == OCON_FSUSE)\n"
                "\t\tkfree(c->u.name);\n",
                "\tif (i == OCON_ISID || i == OCON_FS || /* COS17_R3_SELINUX_POLICYDB_FIX */\n"
                "\t    i == OCON_NETIF || i == OCON_FSUSE)\n"
                "\t\tkfree(c->u.name);\n"
                "\telse if (i == OCON_IBENDPORT)\n"
                "\t\tkfree(c->u.ibendport.dev_name);\n",
            ),
            (
                "\titems = le32_to_cpu(buf[0]);\n"
                "\tif (items > ARRAY_SIZE(buf)) {\n",
                "\titems = le32_to_cpu(buf[0]);\n"
                "\tif (items == 0 || items > ARRAY_SIZE(buf)) {\n",
            ),
            (
                "\t\tupper = p->user_val_to_struct[upper->bounds - 1];\n"
                "\t\tebitmap_for_each_positive_bit(&user->roles, node, bit) {\n",
                "\t\tif (upper->bounds > p->p_users.nprim)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tupper = p->user_val_to_struct[upper->bounds - 1];\n"
                "\t\tif (!upper)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tebitmap_for_each_positive_bit(&user->roles, node, bit) {\n",
            ),
            (
                "\t\tupper = p->role_val_to_struct[upper->bounds - 1];\n"
                "\t\tebitmap_for_each_positive_bit(&role->types, node, bit) {\n",
                "\t\tif (upper->bounds > p->p_roles.nprim)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tupper = p->role_val_to_struct[upper->bounds - 1];\n"
                "\t\tif (!upper)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tebitmap_for_each_positive_bit(&role->types, node, bit) {\n",
            ),
            (
                "\t\tupper = p->type_val_to_struct[upper->bounds - 1];\n"
                "\t\tBUG_ON(!upper);\n",
                "\t\tif (upper->bounds > p->p_types.nprim)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tupper = p->type_val_to_struct[upper->bounds - 1];\n"
                "\t\tif (!upper)\n"
                "\t\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (!perdatum)\n"
                "\t\treturn 0;\n"
                "\n"
                "\treturn 1U << (perdatum->value-1);\n",
                "\tif (!perdatum || !perdatum->value || perdatum->value > 32)\n"
                "\t\treturn 0;\n"
                "\n"
                "\treturn 1U << (perdatum->value-1);\n",
            ),
            (
                "out:\n"
                "\tkfree(rt);\n"
                "\tkfree(r);\n"
                "\treturn rc;\n",
                "out:\n"
                "\tkfree(rt);\n"
                "\tif (r) {\n"
                "\t\tebitmap_destroy(&r->level[0].cat);\n"
                "\t\tebitmap_destroy(&r->level[1].cat);\n"
                "\t\tkfree(r);\n"
                "\t}\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # [R3-W2-7] security/selinux/ss/avtab.c: validate legacy items2 >= 4 and items < items2 before reading buf32
    apply_anchor_patch(
        kroot,
        patch_file,
        "security/selinux/ss/avtab.c",
        "/* COS17_R3_SELINUX_AVTAB_FIX */",
        "selinux/ss/avtab.c guard legacy items2 < 4 and items >= items2 stack OOB",
        [
            (
                "\t\titems2 = le32_to_cpu(buf32[0]);\n"
                "\t\tif (items2 > ARRAY_SIZE(buf32)) {\n",
                "\t\titems2 = le32_to_cpu(buf32[0]);\n"
                "\t\tif (items2 < 4 || items2 > ARRAY_SIZE(buf32)) { /* COS17_R3_SELINUX_AVTAB_FIX */\n",
            ),
            (
                "\t\tfor (i = 0; i < ARRAY_SIZE(spec_order); i++) {\n"
                "\t\t\tif (val & spec_order[i]) {\n"
                "\t\t\t\tkey.specified = spec_order[i] | enabled;\n"
                "\t\t\t\tdatum.u.data = le32_to_cpu(buf32[items++]);\n",
                "\t\tfor (i = 0; i < ARRAY_SIZE(spec_order); i++) {\n"
                "\t\t\tif (val & spec_order[i]) {\n"
                "\t\t\t\tif (items >= items2) {\n"
                "\t\t\t\t\tpr_err(\"SELinux: avtab: truncated entry data\\n\");\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tkey.specified = spec_order[i] | enabled;\n"
                "\t\t\t\tdatum.u.data = le32_to_cpu(buf32[items++]);\n",
            ),
        ],
    )

    # [R3-W2-8] security/selinux/ss/sidtab.c:
    # - sidtab_hash_stats(): fix bucket-transition chain_len=1 & slots_used++.
    # - sidtab_convert(): guard count > 0 before count - 1 underflow in sidtab_do_lookup().
    apply_anchor_patch(
        kroot,
        patch_file,
        "security/selinux/ss/sidtab.c",
        "/* COS17_R3_SELINUX_SIDTAB_FIX */",
        "selinux/ss/sidtab.c fix sidtab_hash_stats bucket count and sidtab_convert count==0 underflow",
        [
            (
                "\t\t} else {\n"
                "\t\t\tcur_bucket = i;\n"
                "\t\t\tif (chain_len > max_chain_len)\n"
                "\t\t\t\tmax_chain_len = chain_len;\n"
                "\t\t\tchain_len = 0;\n"
                "\t\t}\n",
                "\t\t} else { /* COS17_R3_SELINUX_SIDTAB_FIX */\n"
                "\t\t\tcur_bucket = i;\n"
                "\t\t\tif (chain_len > max_chain_len)\n"
                "\t\t\t\tmax_chain_len = chain_len;\n"
                "\t\t\tchain_len = 1;\n"
                "\t\t\tslots_used++;\n"
                "\t\t}\n",
            ),
            (
                "\t/* allocate last leaf in the new sidtab (to avoid race with\n"
                "\t * live convert)\n"
                "\t */\n"
                "\trc = sidtab_do_lookup(params->target, count - 1, 1) ? 0 : -ENOMEM;\n"
                "\tif (rc) {\n"
                "\t\tspin_unlock_irqrestore(&s->lock, flags);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\t/* allocate last leaf in the new sidtab (to avoid race with\n"
                "\t * live convert)\n"
                "\t */\n"
                "\tif (count > 0) {\n"
                "\t\trc = sidtab_do_lookup(params->target, count - 1, 1) ? 0 : -ENOMEM;\n"
                "\t\tif (rc) {\n"
                "\t\t\tspin_unlock_irqrestore(&s->lock, flags);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. CNSS2 WLAN PLATFORM DRIVER (drivers/net/wireless/cnss2/)
    # =========================================================================

    # [R3-W2-9] drivers/net/wireless/cnss2/pci.c:
    # - Convert pci_reg_window_lock from spin_lock_bh to spin_lock_irqsave (safe under time_sync_lock irqsave).
    # - cnss_pci_get_device_timestamp(): require device_freq_hz >= 100000 to avoid do_div by 0.
    # - cnss_qca6174_shutdown() & cnss_qca6290_shutdown(): pass &pci_priv->pci_dev->dev to cnss_request_bus_bandwidth().
    # - cnss_pci_is_drv_supported(): check root_of_node before dereferencing root_of_node->parent.
    # - cnss_pci_resume(): clear CNSS_IN_SUSPEND_RESUME even if cnss_pci_resume_bus() fails.
    # - cnss_send_buffer_to_afcmem() & cnss_reset_afcmem(): validate afcdb & fw_mem[i].size bounds.
    # - cnss_smmu_map() & cnss_smmu_unmap(): NULL-check iommu_domain & check iova + len overflow/bounds.
    # - cnss_pci_enable_msi(): propagate negative num_vectors error instead of returning ret=0.
    # - cnss_pci_send_hang_event(): validate fw_mem[i].size >= offset + HANG_DATA_LENGTH.
    # - cnss_pci_collect_dump_info() & clear_dump_info(): NULL-check fw_image/rddm_image & cap dump_seg count.
    # - cnss_pci_get_dev_cfg_node(): of_node_put(child) on early error returns inside loop.
    # - cnss_pci_remove(): use del_timer_sync() and cancel_delayed_work_sync(&pci_priv->time_sync_work).
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/net/wireless/cnss2/pci.c",
        "/* COS17_R3_CNSS2_PCI_FIX */",
        "cnss2/pci.c fix reg_window irqsave, MSI error return, SMMU/AFC/dump bounds, and teardown sync",
        [
            (
                "\t} else {\n"
                "\t\tspin_lock_bh(&pci_reg_window_lock);\n"
                "\t\tcnss_pci_select_window(pci_priv, offset);\n"
                "\t\t*val = readl_relaxed(pci_priv->bar + WINDOW_START +\n"
                "\t\t\t\t     (offset & WINDOW_RANGE_MASK));\n"
                "\t\tspin_unlock_bh(&pci_reg_window_lock);\n"
                "\t}\n",
                "\t} else { /* COS17_R3_CNSS2_PCI_FIX */\n"
                "\t\tunsigned long flags;\n"
                "\n"
                "\t\tspin_lock_irqsave(&pci_reg_window_lock, flags);\n"
                "\t\tcnss_pci_select_window(pci_priv, offset);\n"
                "\t\t*val = readl_relaxed(pci_priv->bar + WINDOW_START +\n"
                "\t\t\t\t     (offset & WINDOW_RANGE_MASK));\n"
                "\t\tspin_unlock_irqrestore(&pci_reg_window_lock, flags);\n"
                "\t}\n",
            ),
            (
                "\t} else {\n"
                "\t\tspin_lock_bh(&pci_reg_window_lock);\n"
                "\t\tcnss_pci_select_window(pci_priv, offset);\n"
                "\t\twritel_relaxed(val, pci_priv->bar + WINDOW_START +\n"
                "\t\t\t  (offset & WINDOW_RANGE_MASK));\n"
                "\t\tspin_unlock_bh(&pci_reg_window_lock);\n"
                "\t}\n",
                "\t} else {\n"
                "\t\tunsigned long flags;\n"
                "\n"
                "\t\tspin_lock_irqsave(&pci_reg_window_lock, flags);\n"
                "\t\tcnss_pci_select_window(pci_priv, offset);\n"
                "\t\twritel_relaxed(val, pci_priv->bar + WINDOW_START +\n"
                "\t\t\t  (offset & WINDOW_RANGE_MASK));\n"
                "\t\tspin_unlock_irqrestore(&pci_reg_window_lock, flags);\n"
                "\t}\n",
            ),
            (
                "void cnss_pci_lock_reg_window(struct device *dev, unsigned long *flags)\n"
                "{\n"
                "\tspin_lock_bh(&pci_reg_window_lock);\n"
                "}\n"
                "EXPORT_SYMBOL(cnss_pci_lock_reg_window);\n"
                "\n"
                "void cnss_pci_unlock_reg_window(struct device *dev, unsigned long *flags)\n"
                "{\n"
                "\tspin_unlock_bh(&pci_reg_window_lock);\n"
                "}\n",
                "void cnss_pci_lock_reg_window(struct device *dev, unsigned long *flags)\n"
                "{\n"
                "\tif (flags)\n"
                "\t\tspin_lock_irqsave(&pci_reg_window_lock, *flags);\n"
                "\telse\n"
                "\t\tspin_lock(&pci_reg_window_lock);\n"
                "}\n"
                "EXPORT_SYMBOL(cnss_pci_lock_reg_window);\n"
                "\n"
                "void cnss_pci_unlock_reg_window(struct device *dev, unsigned long *flags)\n"
                "{\n"
                "\tif (flags)\n"
                "\t\tspin_unlock_irqrestore(&pci_reg_window_lock, *flags);\n"
                "\telse\n"
                "\t\tspin_unlock(&pci_reg_window_lock);\n"
                "}\n",
            ),
            (
                "\tif (!plat_priv->device_freq_hz) {\n"
                "\t\tcnss_pr_err(\"Device time clock frequency is not valid\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (plat_priv->device_freq_hz < 100000) {\n"
                "\t\tcnss_pr_err(\"Device time clock frequency is not valid\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tcnss_request_bus_bandwidth(&plat_priv->plat_dev->dev,\n"
                "\t\t\t\t   CNSS_BUS_WIDTH_NONE);\n"
                "\tcnss_pci_set_monitor_wake_intr(pci_priv, false);\n"
                "\tcnss_pci_set_auto_suspended(pci_priv, 0);\n"
                "\n"
                "\tret = cnss_suspend_pci_link(pci_priv);\n",
                "\tcnss_request_bus_bandwidth(&pci_priv->pci_dev->dev,\n"
                "\t\t\t\t   CNSS_BUS_WIDTH_NONE);\n"
                "\tcnss_pci_set_monitor_wake_intr(pci_priv, false);\n"
                "\tcnss_pci_set_auto_suspended(pci_priv, 0);\n"
                "\n"
                "\tret = cnss_suspend_pci_link(pci_priv);\n",
            ),
            (
                "\tcnss_request_bus_bandwidth(&plat_priv->plat_dev->dev,\n"
                "\t\t\t\t   CNSS_BUS_WIDTH_NONE);\n"
                "\tcnss_pci_set_monitor_wake_intr(pci_priv, false);\n"
                "\tcnss_pci_set_auto_suspended(pci_priv, 0);\n"
                "\n"
                "\tif ((test_bit(CNSS_DRIVER_LOADING, &plat_priv->driver_state) ||\n",
                "\tcnss_request_bus_bandwidth(&pci_priv->pci_dev->dev,\n"
                "\t\t\t\t   CNSS_BUS_WIDTH_NONE);\n"
                "\tcnss_pci_set_monitor_wake_intr(pci_priv, false);\n"
                "\tcnss_pci_set_auto_suspended(pci_priv, 0);\n"
                "\n"
                "\tif ((test_bit(CNSS_DRIVER_LOADING, &plat_priv->driver_state) ||\n",
            ),
            (
                "\troot_of_node = root_port->dev.of_node;\n"
                "\n"
                "\tif (root_of_node->parent)\n",
                "\troot_of_node = root_port->dev.of_node;\n"
                "\n"
                "\tif (root_of_node && root_of_node->parent)\n",
            ),
            (
                "\tif (!pci_priv->disable_pc) {\n"
                "\t\tret = cnss_pci_resume_bus(pci_priv);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tret = cnss_pci_resume_driver(pci_priv);\n"
                "\n"
                "\tpci_priv->drv_connected_last = 0;\n"
                "\tclear_bit(CNSS_IN_SUSPEND_RESUME, &plat_priv->driver_state);\n",
                "\tif (!pci_priv->disable_pc) {\n"
                "\t\tret = cnss_pci_resume_bus(pci_priv);\n"
                "\t\tif (ret) {\n"
                "\t\t\tclear_bit(CNSS_IN_SUSPEND_RESUME, &plat_priv->driver_state);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tret = cnss_pci_resume_driver(pci_priv);\n"
                "\n"
                "\tpci_priv->drv_connected_last = 0;\n"
                "\tclear_bit(CNSS_IN_SUSPEND_RESUME, &plat_priv->driver_state);\n",
            ),
            (
                "\tif (len > AFC_SLOT_SIZE) {\n"
                "\t\tcnss_pr_err(\"len %d greater than slot size\", len);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < plat_priv->fw_mem_seg_len; i++) {\n"
                "\t\tif (fw_mem[i].type == QMI_WLFW_AFC_MEM_V01) {\n"
                "\t\t\tmem = fw_mem[i].va;\n"
                "\t\t\tstatus = mem + (slotid * AFC_SLOT_SIZE);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (len > AFC_SLOT_SIZE || (len && !afcdb)) {\n"
                "\t\tcnss_pr_err(\"Invalid afc len %d\", len);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < plat_priv->fw_mem_seg_len; i++) {\n"
                "\t\tif (fw_mem[i].type == QMI_WLFW_AFC_MEM_V01 &&\n"
                "\t\t    fw_mem[i].va &&\n"
                "\t\t    fw_mem[i].size >= (size_t)(slotid + 1) * AFC_SLOT_SIZE) {\n"
                "\t\t\tmem = fw_mem[i].va;\n"
                "\t\t\tstatus = mem + (slotid * AFC_SLOT_SIZE);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 0; i < plat_priv->fw_mem_seg_len; i++) {\n"
                "\t\tif (fw_mem[i].type == QMI_WLFW_AFC_MEM_V01) {\n"
                "\t\t\tmem = fw_mem[i].va;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
                "\tfor (i = 0; i < plat_priv->fw_mem_seg_len; i++) {\n"
                "\t\tif (fw_mem[i].type == QMI_WLFW_AFC_MEM_V01 &&\n"
                "\t\t    fw_mem[i].va &&\n"
                "\t\t    fw_mem[i].size >= (size_t)(slotid + 1) * AFC_SLOT_SIZE) {\n"
                "\t\t\tmem = fw_mem[i].va;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tplat_priv = pci_priv->plat_priv;\n"
                "\n"
                "\tlen = roundup(size + paddr - rounddown(paddr, PAGE_SIZE), PAGE_SIZE);\n"
                "\tiova = roundup(pci_priv->smmu_iova_ipa_current, PAGE_SIZE);\n"
                "\n"
                "\tif (pci_priv->iommu_geometry &&\n"
                "\t    iova >= pci_priv->smmu_iova_ipa_start +\n"
                "\t\t    pci_priv->smmu_iova_ipa_len) {\n",
                "\tplat_priv = pci_priv->plat_priv;\n"
                "\tif (!plat_priv || !pci_priv->iommu_domain)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tlen = roundup(size + paddr - rounddown(paddr, PAGE_SIZE), PAGE_SIZE);\n"
                "\tiova = roundup(pci_priv->smmu_iova_ipa_current, PAGE_SIZE);\n"
                "\n"
                "\tif (pci_priv->iommu_geometry &&\n"
                "\t    (iova + len < iova ||\n"
                "\t     iova + len > pci_priv->smmu_iova_ipa_start +\n"
                "\t\t\t  pci_priv->smmu_iova_ipa_len)) {\n",
            ),
            (
                "\tif (!pci_priv)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tiova = rounddown(iova_addr, PAGE_SIZE);\n"
                "\tlen = roundup(size + iova_addr - iova, PAGE_SIZE);\n"
                "\n"
                "\tif (iova >= pci_priv->smmu_iova_ipa_start +\n"
                "\t\t    pci_priv->smmu_iova_ipa_len) {\n",
                "\tif (!pci_priv)\n"
                "\t\treturn -ENODEV;\n"
                "\tif (!pci_priv->iommu_domain)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tiova = rounddown(iova_addr, PAGE_SIZE);\n"
                "\tlen = roundup(size + iova_addr - iova, PAGE_SIZE);\n"
                "\n"
                "\tif (iova < pci_priv->smmu_iova_ipa_start ||\n"
                "\t    iova + len < iova ||\n"
                "\t    iova + len > pci_priv->smmu_iova_ipa_start +\n"
                "\t\t\t pci_priv->smmu_iova_ipa_len) {\n",
            ),
            (
                "\tif (num_vectors != msi_config->total_vectors) {\n"
                "\t\tcnss_pr_err(\"Failed to get enough MSI vectors (%d), available vectors = %d\",\n"
                "\t\t\t    msi_config->total_vectors, num_vectors);\n"
                "\t\tif (num_vectors >= 0)\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\tgoto reset_msi_config;\n"
                "\t}\n",
                "\tif (num_vectors != msi_config->total_vectors) {\n"
                "\t\tcnss_pr_err(\"Failed to get enough MSI vectors (%d), available vectors = %d\",\n"
                "\t\t\t    msi_config->total_vectors, num_vectors);\n"
                "\t\tret = (num_vectors >= 0) ? -EINVAL : num_vectors;\n"
                "\t\tgoto reset_msi_config;\n"
                "\t}\n",
            ),
            (
                "\tfor (i = 0; i < plat_priv->fw_mem_seg_len; i++) {\n"
                "\t\tif (fw_mem[i].type == QMI_WLFW_MEM_TYPE_DDR_V01 &&\n"
                "\t\t    fw_mem[i].va) {\n",
                "\tfor (i = 0; i < plat_priv->fw_mem_seg_len; i++) {\n"
                "\t\tif (fw_mem[i].type == QMI_WLFW_MEM_TYPE_DDR_V01 &&\n"
                "\t\t    fw_mem[i].va &&\n"
                "\t\t    fw_mem[i].size >= offset + HANG_DATA_LENGTH) {\n",
            ),
            (
                "\tcnss_pr_dbg(\"Collect FW image dump segment, nentries %d\\n\",\n"
                "\t\t    fw_image->entries);\n"
                "\n"
                "\tfor (i = 0; i < fw_image->entries; i++) {\n"
                "\t\tcnss_pci_add_dump_seg(pci_priv, dump_seg, CNSS_FW_IMAGE, i,\n"
                "\t\t\t\t      fw_image->mhi_buf[i].buf,\n"
                "\t\t\t\t      fw_image->mhi_buf[i].dma_addr,\n"
                "\t\t\t\t      fw_image->mhi_buf[i].len);\n"
                "\t\tdump_seg++;\n"
                "\t}\n"
                "\n"
                "\tdump_data->nentries += fw_image->entries;\n"
                "\n"
                "\tcnss_pr_dbg(\"Collect RDDM image dump segment, nentries %d\\n\",\n"
                "\t\t    rddm_image->entries);\n"
                "\n"
                "\tfor (i = 0; i < rddm_image->entries; i++) {\n"
                "\t\tcnss_pci_add_dump_seg(pci_priv, dump_seg, CNSS_FW_RDDM, i,\n"
                "\t\t\t\t      rddm_image->mhi_buf[i].buf,\n"
                "\t\t\t\t      rddm_image->mhi_buf[i].dma_addr,\n"
                "\t\t\t\t      rddm_image->mhi_buf[i].len);\n"
                "\t\tdump_seg++;\n"
                "\t}\n"
                "\n"
                "\tdump_data->nentries += rddm_image->entries;\n"
                "\n"
                "\tmhi_dump_sfr(pci_priv->mhi_ctrl);\n"
                "\n"
                "\tfor (i = 0, j = 0; i < plat_priv->fw_mem_seg_len; i++) {\n"
                "\t\tif (fw_mem[i].type == CNSS_MEM_TYPE_DDR) {\n"
                "\t\t\tif (fw_mem[i].attrs & DMA_ATTR_FORCE_CONTIGUOUS) {\n"
                "\t\t\t\tcnss_pr_dbg(\"Collect remote heap dump segment\\n\");\n"
                "\t\t\t\tcnss_pci_add_dump_seg(pci_priv, dump_seg,\n"
                "\t\t\t\t\t\t      CNSS_FW_REMOTE_HEAP, j,\n"
                "\t\t\t\t\t\t      fw_mem[i].va,\n"
                "\t\t\t\t\t\t      fw_mem[i].pa,\n"
                "\t\t\t\t\t\t      fw_mem[i].size);\n"
                "\t\t\t\tdump_seg++;\n"
                "\t\t\t\tdump_data->nentries++;\n"
                "\t\t\t\tj++;\n",
                "\tif (fw_image && fw_image->mhi_buf) {\n"
                "\t\tconst u32 max_dump_segs = 0x1000 / sizeof(*dump_seg);\n"
                "\n"
                "\t\tcnss_pr_dbg(\"Collect FW image dump segment, nentries %d\\n\",\n"
                "\t\t\t    fw_image->entries);\n"
                "\t\tfor (i = 0; i < fw_image->entries &&\n"
                "\t\t     dump_data->nentries < max_dump_segs;\n"
                "\t\t     i++) {\n"
                "\t\t\tcnss_pci_add_dump_seg(pci_priv, dump_seg, CNSS_FW_IMAGE, i,\n"
                "\t\t\t\t\t      fw_image->mhi_buf[i].buf,\n"
                "\t\t\t\t\t      fw_image->mhi_buf[i].dma_addr,\n"
                "\t\t\t\t\t      fw_image->mhi_buf[i].len);\n"
                "\t\t\tdump_seg++;\n"
                "\t\t\tdump_data->nentries++;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (rddm_image && rddm_image->mhi_buf) {\n"
                "\t\tconst u32 max_dump_segs = 0x1000 / sizeof(*dump_seg);\n"
                "\n"
                "\t\tcnss_pr_dbg(\"Collect RDDM image dump segment, nentries %d\\n\",\n"
                "\t\t\t    rddm_image->entries);\n"
                "\t\tfor (i = 0; i < rddm_image->entries &&\n"
                "\t\t     dump_data->nentries < max_dump_segs;\n"
                "\t\t     i++) {\n"
                "\t\t\tcnss_pci_add_dump_seg(pci_priv, dump_seg, CNSS_FW_RDDM, i,\n"
                "\t\t\t\t\t      rddm_image->mhi_buf[i].buf,\n"
                "\t\t\t\t\t      rddm_image->mhi_buf[i].dma_addr,\n"
                "\t\t\t\t\t      rddm_image->mhi_buf[i].len);\n"
                "\t\t\tdump_seg++;\n"
                "\t\t\tdump_data->nentries++;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmhi_dump_sfr(pci_priv->mhi_ctrl);\n"
                "\n"
                "\tfor (i = 0, j = 0; i < plat_priv->fw_mem_seg_len; i++) {\n"
                "\t\tif (fw_mem[i].type == CNSS_MEM_TYPE_DDR) {\n"
                "\t\t\tif ((fw_mem[i].attrs & DMA_ATTR_FORCE_CONTIGUOUS) &&\n"
                "\t\t\t    dump_data->nentries < 0x1000 / sizeof(*dump_seg)) {\n"
                "\t\t\t\tcnss_pr_dbg(\"Collect remote heap dump segment\\n\");\n"
                "\t\t\t\tcnss_pci_add_dump_seg(pci_priv, dump_seg,\n"
                "\t\t\t\t\t\t      CNSS_FW_REMOTE_HEAP, j,\n"
                "\t\t\t\t\t\t      fw_mem[i].va,\n"
                "\t\t\t\t\t\t      fw_mem[i].pa,\n"
                "\t\t\t\t\t\t      fw_mem[i].size);\n"
                "\t\t\t\tdump_seg++;\n"
                "\t\t\t\tdump_data->nentries++;\n"
                "\t\t\t\tj++;\n",
            ),
            (
                "\tfor (i = 0; i < fw_image->entries; i++) {\n"
                "\t\tcnss_pci_remove_dump_seg(pci_priv, dump_seg, CNSS_FW_IMAGE, i,\n"
                "\t\t\t\t\t fw_image->mhi_buf[i].buf,\n"
                "\t\t\t\t\t fw_image->mhi_buf[i].dma_addr,\n"
                "\t\t\t\t\t fw_image->mhi_buf[i].len);\n"
                "\t\tdump_seg++;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < rddm_image->entries; i++) {\n"
                "\t\tcnss_pci_remove_dump_seg(pci_priv, dump_seg, CNSS_FW_RDDM, i,\n"
                "\t\t\t\t\t rddm_image->mhi_buf[i].buf,\n"
                "\t\t\t\t\t rddm_image->mhi_buf[i].dma_addr,\n"
                "\t\t\t\t\t rddm_image->mhi_buf[i].len);\n"
                "\t\tdump_seg++;\n"
                "\t}\n",
                "\tif (fw_image && fw_image->mhi_buf) {\n"
                "\t\tfor (i = 0; i < fw_image->entries &&\n"
                "\t\t     (size_t)(dump_seg - (struct cnss_dump_seg *)plat_priv->ramdump_info_v2.dump_data_vaddr) <\n"
                "\t\t     0x1000 / sizeof(*dump_seg); i++) {\n"
                "\t\t\tcnss_pci_remove_dump_seg(pci_priv, dump_seg, CNSS_FW_IMAGE, i,\n"
                "\t\t\t\t\t\t fw_image->mhi_buf[i].buf,\n"
                "\t\t\t\t\t\t fw_image->mhi_buf[i].dma_addr,\n"
                "\t\t\t\t\t\t fw_image->mhi_buf[i].len);\n"
                "\t\t\tdump_seg++;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (rddm_image && rddm_image->mhi_buf) {\n"
                "\t\tfor (i = 0; i < rddm_image->entries &&\n"
                "\t\t     (size_t)(dump_seg - (struct cnss_dump_seg *)plat_priv->ramdump_info_v2.dump_data_vaddr) <\n"
                "\t\t     0x1000 / sizeof(*dump_seg); i++) {\n"
                "\t\t\tcnss_pci_remove_dump_seg(pci_priv, dump_seg, CNSS_FW_RDDM, i,\n"
                "\t\t\t\t\t\t rddm_image->mhi_buf[i].buf,\n"
                "\t\t\t\t\t\t rddm_image->mhi_buf[i].dma_addr,\n"
                "\t\t\t\t\t\t rddm_image->mhi_buf[i].len);\n"
                "\t\t\tdump_seg++;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\t\tid_n = of_property_count_u32_elems(child, \"supported-ids\");\n"
                "\t\tif (id_n <= 0) {\n"
                "\t\t\tcnss_pr_err(\"Device id is NOT set\\n\");\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tfor (i = 0; i < id_n; i++) {\n"
                "\t\t\tret = of_property_read_u32_index(child,\n"
                "\t\t\t\t\t\t\t \"supported-ids\",\n"
                "\t\t\t\t\t\t\t i, &id);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tcnss_pr_err(\"Failed to read supported ids\\n\");\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n",
                "\t\tid_n = of_property_count_u32_elems(child, \"supported-ids\");\n"
                "\t\tif (id_n <= 0) {\n"
                "\t\t\tcnss_pr_err(\"Device id is NOT set\\n\");\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tfor (i = 0; i < id_n; i++) {\n"
                "\t\t\tret = of_property_read_u32_index(child,\n"
                "\t\t\t\t\t\t\t \"supported-ids\",\n"
                "\t\t\t\t\t\t\t i, &id);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tcnss_pr_err(\"Failed to read supported ids\\n\");\n"
                "\t\t\t\tof_node_put(child);\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\tcnss_pci_wake_gpio_deinit(pci_priv);\n"
                "\t\tdel_timer(&pci_priv->boot_debug_timer);\n"
                "\t\tdel_timer(&pci_priv->dev_rddm_timer);\n"
                "\t\tbreak;\n",
                "\t\tcnss_pci_wake_gpio_deinit(pci_priv);\n"
                "\t\tdel_timer_sync(&pci_priv->boot_debug_timer);\n"
                "\t\tdel_timer_sync(&pci_priv->dev_rddm_timer);\n"
                "\t\tcancel_delayed_work_sync(&pci_priv->time_sync_work);\n"
                "\t\tbreak;\n",
            ),
        ],
    )

    # [R3-W2-10] drivers/net/wireless/cnss2/main.c:
    # - cnss_set_feature_list(): use BIT_ULL(feature) and bounds-check [0..63].
    # - cnss_do_elf_ramdump(): advance dump_seg++ even on continue paths (both variants).
    # - cnss_register_bus_scale(): always goto out on IS_ERR(icc_path) incl. -EPROBE_DEFER, and icc_put() on unwind.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/net/wireless/cnss2/main.c",
        "/* COS17_R3_CNSS2_MAIN_FIX */",
        "cnss2/main.c fix BIT_ULL feature_list, elf_ramdump dump_seg++, and icc_path -EPROBE_DEFER unwind",
        [
            (
                "\tplat_priv->feature_list |= 1 << feature;\n",
                "\tif ((unsigned int)feature >= 64) /* COS17_R3_CNSS2_MAIN_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\tplat_priv->feature_list |= BIT_ULL(feature);\n",
            ),
            (
                "\tfor (i = 0; i < dump_data->nentries; i++) {\n"
                "\t\tif (dump_seg->type >= CNSS_FW_DUMP_TYPE_MAX) {\n"
                "\t\t\tcnss_pr_err(\"Unsupported dump type: %d\",\n"
                "\t\t\t\t    dump_seg->type);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tseg = kcalloc(1, sizeof(*seg), GFP_KERNEL);\n"
                "\t\tif (!seg)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (meta_info.entry[dump_seg->type].entry_start == 0) {\n"
                "\t\t\tmeta_info.entry[dump_seg->type].type = dump_seg->type;\n"
                "\t\t\tmeta_info.entry[dump_seg->type].entry_start = i + 1;\n"
                "\t\t}\n"
                "\t\tmeta_info.entry[dump_seg->type].entry_num++;\n"
                "\t\tseg->da = dump_seg->address;\n"
                "\t\tseg->va = dump_seg->v_address;\n"
                "\t\tseg->size = dump_seg->size;\n"
                "\t\tlist_add_tail(&seg->node, &head);\n"
                "\t\tdump_seg++;\n"
                "\t}\n",
                "\tfor (i = 0; i < dump_data->nentries; i++, dump_seg++) {\n"
                "\t\tif (dump_seg->type >= CNSS_FW_DUMP_TYPE_MAX) {\n"
                "\t\t\tcnss_pr_err(\"Unsupported dump type: %d\",\n"
                "\t\t\t\t    dump_seg->type);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tseg = kcalloc(1, sizeof(*seg), GFP_KERNEL);\n"
                "\t\tif (!seg)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (meta_info.entry[dump_seg->type].entry_start == 0) {\n"
                "\t\t\tmeta_info.entry[dump_seg->type].type = dump_seg->type;\n"
                "\t\t\tmeta_info.entry[dump_seg->type].entry_start = i + 1;\n"
                "\t\t}\n"
                "\t\tmeta_info.entry[dump_seg->type].entry_num++;\n"
                "\t\tseg->da = dump_seg->address;\n"
                "\t\tseg->va = dump_seg->v_address;\n"
                "\t\tseg->size = dump_seg->size;\n"
                "\t\tlist_add_tail(&seg->node, &head);\n"
                "\t}\n",
            ),
            (
                "\t\tif (IS_ERR(bus_bw_info->icc_path))  {\n"
                "\t\t\tret = PTR_ERR(bus_bw_info->icc_path);\n"
                "\t\t\tif (ret != -EPROBE_DEFER) {\n"
                "\t\t\t\tcnss_pr_err(\"Failed to get Interconnect path for %s. Err: %d\\n\",\n"
                "\t\t\t\t\t    bus_bw_info->icc_name, ret);\n"
                "\t\t\t\tgoto out;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\tbus_bw_info->cfg_table =\n"
                "\t\t\tdevm_kcalloc(dev, plat_priv->icc.bus_bw_cfg_count,\n"
                "\t\t\t\t     sizeof(*bus_bw_info->cfg_table),\n"
                "\t\t\t\t     GFP_KERNEL);\n"
                "\t\tif (!bus_bw_info->cfg_table) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
                "\t\tif (IS_ERR(bus_bw_info->icc_path)) {\n"
                "\t\t\tret = PTR_ERR(bus_bw_info->icc_path);\n"
                "\t\t\tbus_bw_info->icc_path = NULL;\n"
                "\t\t\tif (ret != -EPROBE_DEFER)\n"
                "\t\t\t\tcnss_pr_err(\"Failed to get Interconnect path for %s. Err: %d\\n\",\n"
                "\t\t\t\t\t    bus_bw_info->icc_name, ret);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\n"
                "\t\tbus_bw_info->cfg_table =\n"
                "\t\t\tdevm_kcalloc(dev, plat_priv->icc.bus_bw_cfg_count,\n"
                "\t\t\t\t     sizeof(*bus_bw_info->cfg_table),\n"
                "\t\t\t\t     GFP_KERNEL);\n"
                "\t\tif (!bus_bw_info->cfg_table) {\n"
                "\t\t\ticc_put(bus_bw_info->icc_path);\n"
                "\t\t\tbus_bw_info->icc_path = NULL;\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
            ),
            (
                "out:\n"
                "\tlist_for_each_entry_safe(bus_bw_info, tmp,\n"
                "\t\t\t\t &plat_priv->icc.list_head, list) {\n"
                "\t\tlist_del(&bus_bw_info->list);\n"
                "\t}\n",
                "out:\n"
                "\tlist_for_each_entry_safe(bus_bw_info, tmp,\n"
                "\t\t\t\t &plat_priv->icc.list_head, list) {\n"
                "\t\tif (!IS_ERR_OR_NULL(bus_bw_info->icc_path))\n"
                "\t\t\ticc_put(bus_bw_info->icc_path);\n"
                "\t\tlist_del(&bus_bw_info->list);\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W2-11] drivers/net/wireless/cnss2/qmi.c:
    # - Fix missing resp.resp.error arg at L851.
    # - Guard negative cmd_len (and NULL cmd) in cnss_wlfw_get_info_send_sync().
    # - Fix self-assignment typo req->twt_sta_dl* = ind_msg->twt_sta_dl*.
    # - Release QMI handle when qmi_add_lookup() fails in wlfw/dms/coex/ims init.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/net/wireless/cnss2/qmi.c",
        "/* COS17_R3_CNSS2_QMI_FIX */",
        "cnss2/qmi.c fix format arg, negative cmd_len, twt_sta_dl typo, and qmi_add_lookup unwind",
        [
            (
                "\tif (resp.resp.result != QMI_RESULT_SUCCESS_V01) {\n"
                "\t\tcnss_pr_err(\"WLAN mac req failed, result: %d, err: %d\\n\",\n"
                "\t\t\t    resp.resp.result);\n",
                "\tif (resp.resp.result != QMI_RESULT_SUCCESS_V01) { /* COS17_R3_CNSS2_QMI_FIX */\n"
                "\t\tcnss_pr_err(\"WLAN mac req failed, result: %d, err: %d\\n\",\n"
                "\t\t\t    resp.resp.result, resp.resp.error);\n",
            ),
            (
                "\tif (cmd_len > QMI_WLFW_MAX_DATA_SIZE_V01)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (cmd_len < 0 || cmd_len > QMI_WLFW_MAX_DATA_SIZE_V01 ||\n"
                "\t    (cmd_len && !cmd))\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\treq->twt_sta_dl_valid = req->twt_sta_dl_valid;\n"
                "\treq->twt_sta_dl = req->twt_sta_dl;\n",
                "\treq->twt_sta_dl_valid = ind_msg->twt_sta_dl_valid;\n"
                "\treq->twt_sta_dl = ind_msg->twt_sta_dl;\n",
            ),
            (
                "\tret = qmi_add_lookup(&plat_priv->qmi_wlfw, WLFW_SERVICE_ID_V01,\n"
                "\t\t\t     WLFW_SERVICE_VERS_V01, WLFW_SERVICE_INS_ID_V01);\n"
                "\tif (ret < 0)\n"
                "\t\tcnss_pr_err(\"Failed to add WLFW QMI lookup, err: %d\\n\", ret);\n",
                "\tret = qmi_add_lookup(&plat_priv->qmi_wlfw, WLFW_SERVICE_ID_V01,\n"
                "\t\t\t     WLFW_SERVICE_VERS_V01, WLFW_SERVICE_INS_ID_V01);\n"
                "\tif (ret < 0) {\n"
                "\t\tcnss_pr_err(\"Failed to add WLFW QMI lookup, err: %d\\n\", ret);\n"
                "\t\tqmi_handle_release(&plat_priv->qmi_wlfw);\n"
                "\t}\n",
            ),
            (
                "\tret = qmi_add_lookup(&plat_priv->qmi_dms, DMS_SERVICE_ID_V01,\n"
                "\t\t\t     DMS_SERVICE_VERS_V01, 0);\n"
                "\tif (ret < 0)\n"
                "\t\tcnss_pr_err(\"Failed to add DMS lookup, err: %d\\n\", ret);\n",
                "\tret = qmi_add_lookup(&plat_priv->qmi_dms, DMS_SERVICE_ID_V01,\n"
                "\t\t\t     DMS_SERVICE_VERS_V01, 0);\n"
                "\tif (ret < 0) {\n"
                "\t\tcnss_pr_err(\"Failed to add DMS lookup, err: %d\\n\", ret);\n"
                "\t\tqmi_handle_release(&plat_priv->qmi_dms);\n"
                "\t}\n",
            ),
            (
                "\tret = qmi_add_lookup(&plat_priv->coex_qmi, COEX_SERVICE_ID_V01,\n"
                "\t\t\t     COEX_SERVICE_VERS_V01, 0);\n"
                "\treturn ret;\n",
                "\tret = qmi_add_lookup(&plat_priv->coex_qmi, COEX_SERVICE_ID_V01,\n"
                "\t\t\t     COEX_SERVICE_VERS_V01, 0);\n"
                "\tif (ret < 0)\n"
                "\t\tqmi_handle_release(&plat_priv->coex_qmi);\n"
                "\treturn ret;\n",
            ),
            (
                "\tret = qmi_add_lookup(&plat_priv->ims_qmi, IMSPRIVATE_SERVICE_ID_V01,\n"
                "\t\t\t     IMSPRIVATE_SERVICE_VERS_V01, 0);\n"
                "\treturn ret;\n",
                "\tret = qmi_add_lookup(&plat_priv->ims_qmi, IMSPRIVATE_SERVICE_ID_V01,\n"
                "\t\t\t     IMSPRIVATE_SERVICE_VERS_V01, 0);\n"
                "\tif (ret < 0)\n"
                "\t\tqmi_handle_release(&plat_priv->ims_qmi);\n"
                "\treturn ret;\n",
            ),
        ],
    )

    # [R3-W2-12] drivers/net/wireless/cnss2/power.c: fix inverted if (!ret) check on pinctrl select
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/net/wireless/cnss2/power.c",
        "/* COS17_R3_CNSS2_POWER_PINCTRL_FIX */",
        "cnss2/power.c fix inverted return check on cnss_select_pinctrl_state",
        [
            (
                "\tif (gpio_get_value(bt_en_gpio)) {\n"
                "\t\tcnss_pr_dbg(\"BT_EN_GPIO State: On\\n\");\n"
                "\t\tret = cnss_select_pinctrl_state(plat_priv, true);\n"
                "\t\tif (!ret)\n"
                "\t\t\treturn ret;\n"
                "\t\twlan_en_state = 1;\n"
                "\t}\n",
                "\tif (gpio_get_value(bt_en_gpio)) { /* COS17_R3_CNSS2_POWER_PINCTRL_FIX */\n"
                "\t\tcnss_pr_dbg(\"BT_EN_GPIO State: On\\n\");\n"
                "\t\tret = cnss_select_pinctrl_state(plat_priv, true);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\twlan_en_state = 1;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W2-13] drivers/net/wireless/cnss2/debug.c: NULL cnss_ipc_log_context after destroy on error
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/net/wireless/cnss2/debug.c",
        "/* COS17_R3_CNSS2_DEBUG_IPCLOG_FIX */",
        "cnss2/debug.c NULL cnss_ipc_log_context after destroying on long-log init failure",
        [
            (
                "\tif (!cnss_ipc_log_long_context) {\n"
                "\t\tcnss_pr_err(\"Unable to create IPC long log context\\n\");\n"
                "\t\tipc_log_context_destroy(cnss_ipc_log_context);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!cnss_ipc_log_long_context) { /* COS17_R3_CNSS2_DEBUG_IPCLOG_FIX */\n"
                "\t\tcnss_pr_err(\"Unable to create IPC long log context\\n\");\n"
                "\t\tipc_log_context_destroy(cnss_ipc_log_context);\n"
                "\t\tcnss_ipc_log_context = NULL;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W2-14] drivers/net/wireless/cnss2/bus.c: add missing break in cnss_bus_deinit()
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/net/wireless/cnss2/bus.c",
        "/* COS17_R3_CNSS2_BUS_BREAK_FIX */",
        "cnss2/bus.c add missing break after cnss_pci_deinit in cnss_bus_deinit",
        [
            (
                "\tswitch (plat_priv->bus_type) {\n"
                "\tcase CNSS_BUS_PCI:\n"
                "\t\tcnss_pci_deinit(plat_priv);\n"
                "\tdefault:\n",
                "\tswitch (plat_priv->bus_type) { /* COS17_R3_CNSS2_BUS_BREAK_FIX */\n"
                "\tcase CNSS_BUS_PCI:\n"
                "\t\tcnss_pci_deinit(plat_priv);\n"
                "\t\tbreak;\n"
                "\tdefault:\n",
            ),
        ],
    )

    # =========================================================================
    # 3. DATARMNET CORE (techpack/datarmnet/core/)
    # =========================================================================

    # [R3-W2-15] techpack/datarmnet/core/rmnet_config.c:
    # - Check tb[IFLA_LINK] in rmnet_newlink() and rmnet_changelink().
    # - Use rmnet_map_update_ul_agg_config() in rmnet_newlink() so agg_size_order stays in sync.
    # - Fix RCU hlnode reuse before synchronize_rcu() in rmnet_force_unassociate_device() and rmnet_changelink().
    # - Fix off-by-one .maxtype = __IFLA_RMNET_EXT_MAX - 1.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_config.c",
        "/* COS17_R3_RMNET_CONFIG_FIX */",
        "rmnet_config.c fix IFLA_LINK NULL deref, UL agg init, RCU hlnode reuse, and maxtype OOB",
        [
            (
                "\treal_dev = __dev_get_by_index(src_net, nla_get_u32(tb[IFLA_LINK]));\n"
                "\tif (!real_dev || !dev)\n"
                "\t\treturn -ENODEV;\n",
                "\tif (!tb[IFLA_LINK]) /* COS17_R3_RMNET_CONFIG_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treal_dev = __dev_get_by_index(src_net, nla_get_u32(tb[IFLA_LINK]));\n"
                "\tif (!real_dev || !dev)\n"
                "\t\treturn -ENODEV;\n",
            ),
            (
                "\tif (data[IFLA_RMNET_UL_AGG_PARAMS]) {\n"
                "\t\tvoid *agg_params;\n"
                "\t\tunsigned long irq_flags;\n"
                "\n"
                "\t\tagg_params = nla_data(data[IFLA_RMNET_UL_AGG_PARAMS]);\n"
                "\t\tspin_lock_irqsave(&port->agg_lock, irq_flags);\n"
                "\t\tmemcpy(&port->egress_agg_params, agg_params,\n"
                "\t\t       sizeof(port->egress_agg_params));\n"
                "\t\tspin_unlock_irqrestore(&port->agg_lock, irq_flags);\n"
                "\t}\n",
                "\tif (data[IFLA_RMNET_UL_AGG_PARAMS]) {\n"
                "\t\tstruct rmnet_egress_agg_params *agg_params;\n"
                "\n"
                "\t\tagg_params = nla_data(data[IFLA_RMNET_UL_AGG_PARAMS]);\n"
                "\t\trmnet_map_update_ul_agg_config(port, agg_params->agg_size,\n"
                "\t\t\t\t\t       agg_params->agg_count,\n"
                "\t\t\t\t\t       agg_params->agg_features,\n"
                "\t\t\t\t\t       agg_params->agg_time);\n"
                "\t}\n",
            ),
            (
                "\tLIST_HEAD(list);\n"
                "\tHLIST_HEAD(cleanup_list);\n"
                "\n"
                "\tif (!rmnet_is_real_dev_registered(real_dev))\n"
                "\t\treturn;\n"
                "\n"
                "\tASSERT_RTNL();\n"
                "\n"
                "\tport = rmnet_get_port_rtnl(dev);\n"
                "\tqmi_rmnet_qmi_exit(port->qmi_info, port);\n"
                "\n"
                "\trmnet_unregister_bridge(dev, port);\n"
                "\n"
                "\thash_for_each_safe(port->muxed_ep, bkt_ep, tmp_ep, ep, hlnode) {\n"
                "\t\tunregister_netdevice_queue(ep->egress_dev, &list);\n"
                "\t\trmnet_vnd_dellink(ep->mux_id, port, ep);\n"
                "\n"
                "\t\thlist_del_init_rcu(&ep->hlnode);\n"
                "\t\thlist_add_head(&ep->hlnode, &cleanup_list);\n"
                "\t}\n"
                "\n"
                "\tsynchronize_rcu();\n"
                "\n"
                "\thlist_for_each_entry_safe(ep, tmp_ep, &cleanup_list, hlnode) {\n"
                "\t\thlist_del(&ep->hlnode);\n"
                "\t\tkfree(ep);\n"
                "\t}\n",
                "\tLIST_HEAD(list);\n"
                "\n"
                "\tif (!rmnet_is_real_dev_registered(real_dev))\n"
                "\t\treturn;\n"
                "\n"
                "\tASSERT_RTNL();\n"
                "\n"
                "\tport = rmnet_get_port_rtnl(dev);\n"
                "\tqmi_rmnet_qmi_exit(port->qmi_info, port);\n"
                "\n"
                "\trmnet_unregister_bridge(dev, port);\n"
                "\n"
                "\thash_for_each_safe(port->muxed_ep, bkt_ep, tmp_ep, ep, hlnode) {\n"
                "\t\tunregister_netdevice_queue(ep->egress_dev, &list);\n"
                "\t\trmnet_vnd_dellink(ep->mux_id, port, ep);\n"
                "\n"
                "\t\thlist_del_init_rcu(&ep->hlnode);\n"
                "\t\tsynchronize_rcu();\n"
                "\t\tkfree(ep);\n"
                "\t}\n",
            ),
            (
                "\treal_dev = __dev_get_by_index(dev_net(dev),\n"
                "\t\t\t\t      nla_get_u32(tb[IFLA_LINK]));\n",
                "\tif (!tb[IFLA_LINK])\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\treal_dev = __dev_get_by_index(dev_net(dev),\n"
                "\t\t\t\t      nla_get_u32(tb[IFLA_LINK]));\n",
            ),
            (
                "\t\thlist_del_init_rcu(&ep->hlnode);\n"
                "\t\thlist_add_head_rcu(&ep->hlnode, &port->muxed_ep[mux_id]);\n",
                "\t\thlist_del_init_rcu(&ep->hlnode);\n"
                "\t\tsynchronize_rcu();\n"
                "\t\thlist_add_head_rcu(&ep->hlnode, &port->muxed_ep[mux_id]);\n",
            ),
            (
                "\t.maxtype\t= __IFLA_RMNET_EXT_MAX,\n",
                "\t.maxtype\t= __IFLA_RMNET_EXT_MAX - 1,\n",
            ),
        ],
    )

    # [R3-W2-16] techpack/datarmnet/core/rmnet_map_command.c:
    # - Fix circular list head deref in rmnet_map_dl_ind_register() using !list_is_last().
    # - Add synchronize_rcu() in rmnet_map_dl_ind_deregister() and validate skb->len in rmnet_map_flow_command().
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_map_command.c",
        "/* COS17_R3_RMNET_MAP_CMD_FIX */",
        "rmnet_map_command.c fix circular list head type-confusion, flow_command bounds, and deregister RCU sync",
        [
            (
                "int rmnet_map_flow_command(struct sk_buff *skb, struct rmnet_port *port,\n"
                "\t\t\t   bool rmnet_perf)\n"
                "{\n"
                "\tstruct rmnet_map_control_command *cmd;\n"
                "\tunsigned char command_name;\n"
                "\n"
                "\tcmd = rmnet_map_get_cmd_start(skb);\n",
                "int rmnet_map_flow_command(struct sk_buff *skb, struct rmnet_port *port,\n"
                "\t\t\t   bool rmnet_perf)\n"
                "{\n"
                "\tstruct rmnet_map_control_command *cmd;\n"
                "\tunsigned char command_name;\n"
                "\n"
                "\tif (skb->len < sizeof(struct rmnet_map_header) + sizeof(*cmd)) /* COS17_R3_RMNET_MAP_CMD_FIX */\n"
                "\t\treturn 1;\n"
                "\n"
                "\tcmd = rmnet_map_get_cmd_start(skb);\n",
            ),
            (
                "\t\tif (dl_ind_iterator->priority < dl_ind->priority) {\n"
                "\t\t\tif (dl_ind_iterator->list.next) {\n",
                "\t\tif (dl_ind_iterator->priority < dl_ind->priority) {\n"
                "\t\t\tif (!list_is_last(&dl_ind_iterator->list, &port->dl_list)) {\n",
            ),
            (
                "\tlist_for_each_entry(tmp, &port->dl_list, list) {\n"
                "\t\tif (tmp == dl_ind) {\n"
                "\t\t\tlist_del_rcu(&dl_ind->list);\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t}\n",
                "\tlist_for_each_entry(tmp, &port->dl_list, list) {\n"
                "\t\tif (tmp == dl_ind) {\n"
                "\t\t\tlist_del_rcu(&dl_ind->list);\n"
                "\t\t\tsynchronize_rcu();\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W2-17] techpack/datarmnet/core/qmi_rmnet.c:
    # - qmi_rmnet_clean_flow_list(): del_timer_sync(&bearer->watchdog) after synchronize_rcu() before kfree(bearer).
    # - __qmi_rmnet_rebind_flow(): acquire new bearer BEFORE releasing old bearer.
    # - qmi_rmnet_add_flow(): unlink and free itm if __qmi_rmnet_bearer_get() fails.
    # - __qmi_rmnet_delete_client() & qmi_rmnet_change_link(): synchronize_rcu() before kfree(qmi).
    # - ps_list notify/deregister: add rcu_read_lock()/rcu_read_unlock() and synchronize_rcu().
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/qmi_rmnet.c",
        "/* COS17_R3_QMI_RMNET_FIX */",
        "qmi_rmnet.c fix bearer watchdog UAF, flow NULL bearer, rebind order, and RCU sync before free",
        [
            (
                "\tlist_for_each_entry_safe(bearer, br_tmp, &qos->bearer_head, list) {\n"
                "\t\tlist_del(&bearer->list);\n"
                "\t\tkfree(bearer);\n"
                "\t}\n",
                "\tlist_for_each_entry_safe(bearer, br_tmp, &qos->bearer_head, list) { /* COS17_R3_QMI_RMNET_FIX */\n"
                "\t\tlist_del(&bearer->list);\n"
                "\t\tdel_timer_sync(&bearer->watchdog);\n"
                "\t\tkfree(bearer);\n"
                "\t}\n",
            ),
            (
                "\t__qmi_rmnet_bearer_put(dev, qos_info, itm->bearer, false);\n"
                "\n"
                "\tbearer = __qmi_rmnet_bearer_get(qos_info, new_map->bearer_id);\n"
                "\tif (!bearer)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tqmi_rmnet_update_flow_map(itm, new_map);\n"
                "\titm->bearer = bearer;\n",
                "\tbearer = __qmi_rmnet_bearer_get(qos_info, new_map->bearer_id);\n"
                "\tif (!bearer)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\t__qmi_rmnet_bearer_put(dev, qos_info, itm->bearer, false);\n"
                "\tqmi_rmnet_update_flow_map(itm, new_map);\n"
                "\titm->bearer = bearer;\n",
            ),
            (
                "\tbearer = __qmi_rmnet_bearer_get(qos_info, new_map.bearer_id);\n"
                "\tif (!bearer) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto done;\n"
                "\t}\n",
                "\tbearer = __qmi_rmnet_bearer_get(qos_info, new_map.bearer_id);\n"
                "\tif (!bearer) {\n"
                "\t\tlist_del(&itm->list);\n"
                "\t\tkfree(itm);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto done;\n"
                "\t}\n",
            ),
            (
                "\tif (!qmi_rmnet_has_client(qmi) && !qmi_rmnet_has_pending(qmi)) {\n"
                "\t\trmnet_reset_qmi_pt(port);\n"
                "\t\tkfree(qmi);\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tif (!qmi_rmnet_has_client(qmi) && !qmi_rmnet_has_pending(qmi)) {\n"
                "\t\trmnet_reset_qmi_pt(port);\n"
                "\t\tsynchronize_rcu();\n"
                "\t\tkfree(qmi);\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\t\t\tif (qmi &&\n"
                "\t\t\t    !qmi_rmnet_has_client(qmi) &&\n"
                "\t\t\t    !qmi_rmnet_has_pending(qmi)) {\n"
                "\t\t\t\trmnet_reset_qmi_pt(port);\n"
                "\t\t\t\tkfree(qmi);\n"
                "\t\t\t}\n",
                "\t\t\tif (qmi &&\n"
                "\t\t\t    !qmi_rmnet_has_client(qmi) &&\n"
                "\t\t\t    !qmi_rmnet_has_pending(qmi)) {\n"
                "\t\t\t\trmnet_reset_qmi_pt(port);\n"
                "\t\t\t\tsynchronize_rcu();\n"
                "\t\t\t\tkfree(qmi);\n"
                "\t\t\t}\n",
            ),
            (
                "void qmi_rmnet_ps_on_notify(void *port)\n"
                "{\n"
                "\tstruct qmi_rmnet_ps_ind *tmp;\n"
                "\n"
                "\tlist_for_each_entry_rcu(tmp, &ps_list, list)\n"
                "\t\ttmp->ps_on_handler(port);\n"
                "}\n"
                "EXPORT_SYMBOL(qmi_rmnet_ps_on_notify);\n"
                "\n"
                "void qmi_rmnet_ps_off_notify(void *port)\n"
                "{\n"
                "\tstruct qmi_rmnet_ps_ind *tmp;\n"
                "\n"
                "\tlist_for_each_entry_rcu(tmp, &ps_list, list)\n"
                "\t\ttmp->ps_off_handler(port);\n"
                "}\n",
                "void qmi_rmnet_ps_on_notify(void *port)\n"
                "{\n"
                "\tstruct qmi_rmnet_ps_ind *tmp;\n"
                "\n"
                "\trcu_read_lock();\n"
                "\tlist_for_each_entry_rcu(tmp, &ps_list, list)\n"
                "\t\ttmp->ps_on_handler(port);\n"
                "\trcu_read_unlock();\n"
                "}\n"
                "EXPORT_SYMBOL(qmi_rmnet_ps_on_notify);\n"
                "\n"
                "void qmi_rmnet_ps_off_notify(void *port)\n"
                "{\n"
                "\tstruct qmi_rmnet_ps_ind *tmp;\n"
                "\n"
                "\trcu_read_lock();\n"
                "\tlist_for_each_entry_rcu(tmp, &ps_list, list)\n"
                "\t\ttmp->ps_off_handler(port);\n"
                "\trcu_read_unlock();\n"
                "}\n",
            ),
            (
                "\tlist_for_each_entry_rcu(tmp, &ps_list, list) {\n"
                "\t\tif (tmp == ps_ind) {\n"
                "\t\t\tlist_del_rcu(&ps_ind->list);\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t}\n",
                "\tlist_for_each_entry(tmp, &ps_list, list) {\n"
                "\t\tif (tmp == ps_ind) {\n"
                "\t\t\tlist_del_rcu(&ps_ind->list);\n"
                "\t\t\tsynchronize_rcu();\n"
                "\t\t\tgoto done;\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W2-18] techpack/datarmnet/core/rmnet_map_data.c:
    # - rmnet_map_segment_coal_skb(): check pskb_pull/may_pull bounds and use signed int ip_len for ipv6_skip_exthdr().
    # - rmnet_map_linearize_copy(): replace spinlock-unsafe loop with skb_copy_bits().
    # - rmnet_get_agg_pages(): wrap around circular port->agg_list instead of dereferencing list head.
    # - rmnet_map_update_ul_agg_config(): compute aligned agg_size in u32 to avoid u16 overflow/underflow.
    # - rmnet_map_tx_aggregate(): check skb_tailroom(port->agg_skb) >= skb->len before first linearize copy.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_map_data.c",
        "/* COS17_R3_RMNET_MAP_DATA_FIX */",
        "rmnet_map_data.c fix linearize infinite loop, agg_list wrap crash, u16 agg_size overflow, and coal IPv6 check",
        [
            (
                "\t/* Pull off the headers we no longer need */\n"
                "\tpskb_pull(coal_skb, sizeof(struct rmnet_map_header));\n"
                "\tcoal_hdr = (struct rmnet_map_v5_coal_header *)\n"
                "\t\t   rmnet_map_data_ptr(coal_skb);\n"
                "\tpskb_pull(coal_skb, sizeof(*coal_hdr));\n"
                "\n"
                "\tiph = (struct iphdr *)rmnet_map_data_ptr(coal_skb);\n",
                "\t/* Pull off the headers we no longer need */\n"
                "\tif (!pskb_may_pull(coal_skb, sizeof(struct rmnet_map_header) +\n"
                "\t\t\t\t     sizeof(*coal_hdr) + sizeof(*iph))) /* COS17_R3_RMNET_MAP_DATA_FIX */\n"
                "\t\treturn;\n"
                "\tpskb_pull(coal_skb, sizeof(struct rmnet_map_header));\n"
                "\tcoal_hdr = (struct rmnet_map_v5_coal_header *)\n"
                "\t\t   rmnet_map_data_ptr(coal_skb);\n"
                "\tpskb_pull(coal_skb, sizeof(*coal_hdr));\n"
                "\n"
                "\tiph = (struct iphdr *)rmnet_map_data_ptr(coal_skb);\n",
            ),
            (
                "\t} else if (iph->version == 6) {\n"
                "\t\tstruct ipv6hdr *ip6h = (struct ipv6hdr *)iph;\n"
                "\t\t__be16 frag_off;\n"
                "\t\tu8 protocol = ip6h->nexthdr;\n"
                "\n"
                "\t\tcoal_meta.ip_proto = 6;\n"
                "\t\tcoal_meta.ip_len = ipv6_skip_exthdr(coal_skb, sizeof(*ip6h),\n"
                "\t\t\t\t\t\t    &protocol, &frag_off);\n"
                "\t\tcoal_meta.trans_proto = protocol;\n"
                "\t\tcoal_meta.ip_header = ip6h;\n"
                "\n"
                "\t\t/* If we run into a problem, or this has a fragment header\n"
                "\t\t * (which should technically not be possible, if the HW\n"
                "\t\t * works as intended...), bail.\n"
                "\t\t */\n"
                "\t\tif (coal_meta.ip_len < 0 || frag_off) {\n"
                "\t\t\tpriv->stats.coal.coal_ip_invalid++;\n"
                "\t\t\treturn;\n"
                "\t\t} else if (coal_meta.ip_len > sizeof(*ip6h)) {\n",
                "\t} else if (iph->version == 6) {\n"
                "\t\tstruct ipv6hdr *ip6h;\n"
                "\t\t__be16 frag_off;\n"
                "\t\tu8 protocol;\n"
                "\t\tint ip_len;\n"
                "\n"
                "\t\tif (!pskb_may_pull(coal_skb, sizeof(*ip6h))) {\n"
                "\t\t\tpriv->stats.coal.coal_ip_invalid++;\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tiph = (struct iphdr *)rmnet_map_data_ptr(coal_skb);\n"
                "\t\tip6h = (struct ipv6hdr *)iph;\n"
                "\t\tprotocol = ip6h->nexthdr;\n"
                "\n"
                "\t\tcoal_meta.ip_proto = 6;\n"
                "\t\tip_len = ipv6_skip_exthdr(coal_skb, sizeof(*ip6h),\n"
                "\t\t\t\t\t  &protocol, &frag_off);\n"
                "\t\tif (ip_len < (int)sizeof(*ip6h) || frag_off) {\n"
                "\t\t\tpriv->stats.coal.coal_ip_invalid++;\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tcoal_meta.ip_len = (u16)ip_len;\n"
                "\t\tcoal_meta.trans_proto = protocol;\n"
                "\t\tcoal_meta.ip_header = ip6h;\n"
                "\n"
                "\t\tif (coal_meta.ip_len > sizeof(*ip6h)) {\n",
            ),
            (
                "static void rmnet_map_linearize_copy(struct sk_buff *dst, struct sk_buff *src)\n"
                "{\n"
                "\tunsigned int linear = src->len - src->data_len, target = src->len;\n"
                "\tunsigned char *src_buf;\n"
                "\tstruct sk_buff *skb;\n"
                "\n"
                "\tsrc_buf = src->data;\n"
                "\tskb_put_data(dst, src_buf, linear);\n"
                "\ttarget -= linear;\n"
                "\n"
                "\tskb = src;\n"
                "\n"
                "\twhile (target) {\n"
                "\t\tunsigned int i = 0, non_linear = 0;\n"
                "\n"
                "\t\tfor (i = 0; i < skb_shinfo(skb)->nr_frags; i++) {\n"
                "\t\t\tnon_linear = skb_frag_size(&skb_shinfo(skb)->frags[i]);\n"
                "\t\t\tsrc_buf = skb_frag_address(&skb_shinfo(skb)->frags[i]);\n"
                "\n"
                "\t\t\tskb_put_data(dst, src_buf, non_linear);\n"
                "\t\t\ttarget -= non_linear;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (skb_shinfo(skb)->frag_list) {\n"
                "\t\t\tskb = skb_shinfo(skb)->frag_list;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (skb->next)\n"
                "\t\t\tskb = skb->next;\n"
                "\t}\n"
                "}\n",
                "static void rmnet_map_linearize_copy(struct sk_buff *dst, struct sk_buff *src)\n"
                "{\n"
                "\tvoid *dst_buf = skb_put(dst, src->len);\n"
                "\n"
                "\tskb_copy_bits(src, 0, dst_buf, src->len);\n"
                "}\n",
            ),
            (
                "\t\tif (page_ref_count(agg_page->page) == 1) {\n"
                "\t\t\tpage = agg_page->page;\n"
                "\t\t\tpage_ref_inc(agg_page->page);\n"
                "\n"
                "\t\t\tport->stats.agg.ul_agg_reuse++;\n"
                "\t\t\tport->agg_head = list_next_entry(agg_page, list);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tport->agg_head = list_next_entry(agg_page, list);\n",
                "\t\tif (page_ref_count(agg_page->page) == 1) {\n"
                "\t\t\tpage = agg_page->page;\n"
                "\t\t\tpage_ref_inc(agg_page->page);\n"
                "\n"
                "\t\t\tport->stats.agg.ul_agg_reuse++;\n"
                "\t\t\tport->agg_head = list_is_last(&agg_page->list, &port->agg_list) ?\n"
                "\t\t\t\tlist_first_entry(&port->agg_list, struct rmnet_agg_page, list) :\n"
                "\t\t\t\tlist_next_entry(agg_page, list);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tport->agg_head = list_is_last(&agg_page->list, &port->agg_list) ?\n"
                "\t\t\tlist_first_entry(&port->agg_list, struct rmnet_agg_page, list) :\n"
                "\t\t\tlist_next_entry(agg_page, list);\n",
            ),
            (
                "\t\tport->agg_skb = rmnet_map_build_skb(port);\n"
                "\t\tif (!port->agg_skb) {\n",
                "\t\tport->agg_skb = rmnet_map_build_skb(port);\n"
                "\t\tif (port->agg_skb && skb_tailroom(port->agg_skb) < skb->len) {\n"
                "\t\t\tkfree_skb(port->agg_skb);\n"
                "\t\t\tport->agg_skb = NULL;\n"
                "\t\t}\n"
                "\t\tif (!port->agg_skb) {\n",
            ),
            (
                "\tport->agg_size_order = get_order(size);\n"
                "\n"
                "\tsize = PAGE_SIZE << port->agg_size_order;\n"
                "\tsize -= SKB_DATA_ALIGN(sizeof(struct skb_shared_info));\n"
                "\tport->egress_agg_params.agg_size = size;\n",
                "\t{\n"
                "\t\tu32 alloc_sz;\n"
                "\n"
                "\t\tport->agg_size_order = get_order(size);\n"
                "\t\talloc_sz = (u32)PAGE_SIZE << port->agg_size_order;\n"
                "\t\talloc_sz -= SKB_DATA_ALIGN(sizeof(struct skb_shared_info));\n"
                "\t\tport->egress_agg_params.agg_size = min_t(u32, alloc_sz, U16_MAX);\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W2-19] techpack/datarmnet/core/rmnet_descriptor.c:
    # - Prevent triple-path double-recycle of frag_desc in rmnet_alloc_skb(),
    #   rmnet_frag_segment_coal_data(), and rmnet_frag_process_next_hdr_packet().
    # - Free head_skb on alloc_skb(0) failure in rmnet_alloc_skb().
    # - Fix empty-list deref in RMNET_MAP_HEADER_TYPE_COALESCING.
    # - Fix IPv4 csum_len underflow and IPv6 double-offset bug in rmnet_frag_checksum_pkt().
    # - Guard ntohs(qmap->pkt_len) < pad underflow in __rmnet_frag_ingress_handler().
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_descriptor.c",
        "/* COS17_R3_RMNET_DESC_FIX */",
        "rmnet_descriptor.c fix frag_desc double-recycle, alloc_skb leak, IPv6 double-offset, and len underflows",
        [
            (
                "\t\t/* Pull the headers off carefully */\n"
                "\t\tif (hdr_len == frag_desc->len)\n"
                "\t\t\t/* Fast forward \"header only\" packets */\n"
                "\t\t\tgoto skip_frags;\n"
                "\n"
                "\t\tif (!rmnet_frag_pull(frag_desc, port, hdr_len)) {\n",
                "\t\t/* Pull the headers off carefully */\n"
                "\t\tif (hdr_len > frag_desc->len) { /* COS17_R3_RMNET_DESC_FIX */\n"
                "\t\t\tkfree_skb(head_skb);\n"
                "\t\t\treturn NULL;\n"
                "\t\t}\n"
                "\t\tif (hdr_len == frag_desc->len)\n"
                "\t\t\t/* Fast forward \"header only\" packets */\n"
                "\t\t\tgoto skip_frags;\n"
                "\n"
                "\t\tif (!rmnet_frag_pull(frag_desc, port, hdr_len)) {\n",
            ),
            (
                "\t\t\tskb = alloc_skb(0, GFP_ATOMIC);\n"
                "\t\t\tif (!skb)\n"
                "\t\t\t\tbreak;\n",
                "\t\t\tskb = alloc_skb(0, GFP_ATOMIC);\n"
                "\t\t\tif (!skb) {\n"
                "\t\t\t\tkfree_skb(head_skb);\n"
                "\t\t\t\treturn NULL;\n"
                "\t\t\t}\n",
            ),
            (
                "\t/* Pull off the headers we no longer need */\n"
                "\tif (!rmnet_frag_pull(coal_desc, port, sizeof(struct rmnet_map_header) +\n"
                "\t\t\t\t\t      sizeof(coal_hdr)))\n"
                "\t\treturn;\n",
                "\t/* Pull off the headers we no longer need */\n"
                "\tif (coal_desc->len <= sizeof(struct rmnet_map_header) + sizeof(coal_hdr))\n"
                "\t\treturn;\n"
                "\tif (!rmnet_frag_pull(coal_desc, port, sizeof(struct rmnet_map_header) +\n"
                "\t\t\t\t\t      sizeof(coal_hdr)))\n"
                "\t\treturn;\n",
            ),
            (
                "\t\tfrag_desc->ip_len = (*version & 0xF) * 4;\n"
                "\t\tiph = rmnet_frag_header_ptr(frag_desc, offset,\n"
                "\t\t\t\t\t    frag_desc->ip_len,\n"
                "\t\t\t\t\t    __iph);\n"
                "\t\tif (!iph || ip_is_fragment(iph))\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\t/* Length needs to be sensible */\n"
                "\t\tcsum_len = ntohs(iph->tot_len);\n"
                "\t\tif (csum_len > frag_desc->len - offset)\n"
                "\t\t\treturn -EINVAL;\n",
                "\t\tfrag_desc->ip_len = (*version & 0xF) * 4;\n"
                "\t\tif (frag_desc->ip_len < sizeof(*iph) ||\n"
                "\t\t    frag_desc->len < offset + frag_desc->ip_len)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tiph = rmnet_frag_header_ptr(frag_desc, offset,\n"
                "\t\t\t\t\t    frag_desc->ip_len,\n"
                "\t\t\t\t\t    __iph);\n"
                "\t\tif (!iph || ip_is_fragment(iph))\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\t/* Length needs to be sensible */\n"
                "\t\tcsum_len = ntohs(iph->tot_len);\n"
                "\t\tif (csum_len < frag_desc->ip_len ||\n"
                "\t\t    csum_len > frag_desc->len - offset)\n"
                "\t\t\treturn -EINVAL;\n",
            ),
            (
                "\t\tif (ip_len < 0 || frag_off)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\t/* Length needs to be sensible */\n"
                "\t\tfrag_desc->ip_len = (u16)ip_len;\n",
                "\t\tif (ip_len < offset + (int)sizeof(*ip6h) || frag_off)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\t/* Length needs to be sensible */\n"
                "\t\tfrag_desc->ip_len = (u16)(ip_len - offset);\n",
            ),
            (
                "\t\trmnet_frag_segment_coal_data(frag_desc, nlo_err_mask, port,\n"
                "\t\t\t\t\t     list);\n"
                "\t\tif (list_first_entry(list, struct rmnet_frag_descriptor,\n"
                "\t\t\t\t     list) != frag_desc)\n"
                "\t\t\trmnet_recycle_frag_descriptor(frag_desc, port);\n",
                "\t\trmnet_frag_segment_coal_data(frag_desc, nlo_err_mask, port,\n"
                "\t\t\t\t\t     list);\n"
                "\t\tif (list_empty(list) ||\n"
                "\t\t    list_first_entry(list, struct rmnet_frag_descriptor,\n"
                "\t\t\t\t     list) != frag_desc)\n"
                "\t\t\trmnet_recycle_frag_descriptor(frag_desc, port);\n",
            ),
            (
                "\t\tif (!rmnet_frag_pull(frag_desc, port,\n"
                "\t\t\t\t     offset + sizeof(*csum_hdr))) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* Remove padding only for csum offload packets.\n"
                "\t\t * Coalesced packets should never have padding.\n"
                "\t\t */\n"
                "\t\tif (!rmnet_frag_trim(frag_desc, port, len)) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tif (frag_desc->len <= offset + sizeof(*csum_hdr) || !len) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (!rmnet_frag_pull(frag_desc, port,\n"
                "\t\t\t\t     offset + sizeof(*csum_hdr))) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* Remove padding only for csum offload packets.\n"
                "\t\t * Coalesced packets should never have padding.\n"
                "\t\t */\n"
                "\t\tif (!rmnet_frag_trim(frag_desc, port, len)) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\tmux_id = qmap->mux_id;\n"
                "\tpad = qmap->pad_len;\n"
                "\tlen = ntohs(qmap->pkt_len) - pad;\n",
                "\tmux_id = qmap->mux_id;\n"
                "\tpad = qmap->pad_len;\n"
                "\tif (ntohs(qmap->pkt_len) < pad)\n"
                "\t\tgoto recycle;\n"
                "\tlen = ntohs(qmap->pkt_len) - pad;\n",
            ),
        ],
    )

    # [R3-W2-20] techpack/datarmnet/core/rmnet_vnd.c: fix u64_stats_fetch_retry double-counting
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_vnd.c",
        "/* COS17_R3_RMNET_VND_STATS_FIX */",
        "rmnet_vnd.c snapshot per-CPU stats before accumulating to prevent seqlock retry double-count",
        [
            (
                "\tfor_each_possible_cpu(cpu) {\n"
                "\t\tpcpu_ptr = per_cpu_ptr(priv->pcpu_stats, cpu);\n"
                "\n"
                "\t\tdo {\n"
                "\t\t\tstart = u64_stats_fetch_begin_irq(&pcpu_ptr->syncp);\n"
                "\t\t\ttotal_stats.rx_pkts += pcpu_ptr->stats.rx_pkts;\n"
                "\t\t\ttotal_stats.rx_bytes += pcpu_ptr->stats.rx_bytes;\n"
                "\t\t\ttotal_stats.tx_pkts += pcpu_ptr->stats.tx_pkts;\n"
                "\t\t\ttotal_stats.tx_bytes += pcpu_ptr->stats.tx_bytes;\n"
                "\t\t} while (u64_stats_fetch_retry_irq(&pcpu_ptr->syncp, start));\n",
                "\tfor_each_possible_cpu(cpu) { /* COS17_R3_RMNET_VND_STATS_FIX */\n"
                "\t\tstruct rmnet_vnd_stats snap;\n"
                "\n"
                "\t\tpcpu_ptr = per_cpu_ptr(priv->pcpu_stats, cpu);\n"
                "\n"
                "\t\tdo {\n"
                "\t\t\tstart = u64_stats_fetch_begin_irq(&pcpu_ptr->syncp);\n"
                "\t\t\tsnap.rx_pkts = pcpu_ptr->stats.rx_pkts;\n"
                "\t\t\tsnap.rx_bytes = pcpu_ptr->stats.rx_bytes;\n"
                "\t\t\tsnap.tx_pkts = pcpu_ptr->stats.tx_pkts;\n"
                "\t\t\tsnap.tx_bytes = pcpu_ptr->stats.tx_bytes;\n"
                "\t\t} while (u64_stats_fetch_retry_irq(&pcpu_ptr->syncp, start));\n"
                "\n"
                "\t\ttotal_stats.rx_pkts += snap.rx_pkts;\n"
                "\t\ttotal_stats.rx_bytes += snap.rx_bytes;\n"
                "\t\ttotal_stats.tx_pkts += snap.tx_pkts;\n"
                "\t\ttotal_stats.tx_bytes += snap.tx_bytes;\n",
            ),
        ],
    )

    # [R3-W2-21] techpack/datarmnet/core/rmnet_handlers.c: free skb when bridge_dev is NULL
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_handlers.c",
        "/* COS17_R3_RMNET_BRIDGE_LEAK_FIX */",
        "rmnet_handlers.c free skb when bridge_dev is NULL in rmnet_bridge_handler",
        [
            (
                "\tif (bridge_dev) {\n"
                "\t\tskb->dev = bridge_dev;\n"
                "\t\tdev_queue_xmit(skb);\n"
                "\t}\n",
                "\tif (bridge_dev) { /* COS17_R3_RMNET_BRIDGE_LEAK_FIX */\n"
                "\t\tskb->dev = bridge_dev;\n"
                "\t\tdev_queue_xmit(skb);\n"
                "\t} else {\n"
                "\t\tkfree_skb(skb);\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W2-22] techpack/datarmnet/core/rmnet_ctl_client.c & rmnet_ctl_ipa.c:
    # - Hold rcu_read_lock() before rcu_dereference(ctl_ep.client) in rmnet_ctl_send_client().
    # - Use rcu_dereference_protected() under client_lock in register/unregister.
    # - Clear ctl_ep.ipc_log before ipc_log_context_destroy() on teardown.
    # - synchronize_rcu() after rmnet_ctl_endpoint_setdev(NULL) in rmnet_ctl_remove().
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_ctl_client.c",
        "/* COS17_R3_RMNET_CTL_RCU_FIX */",
        "rmnet_ctl_client.c fix RCU read lock around ctl_ep.client and ipc_log teardown ordering",
        [
            (
                "\t} else {\n"
                "\t\tdebugfs_remove_recursive(ctl_ep.dbgfs_dir);\n"
                "\t\tipc_log_context_destroy(ctl_ep.ipc_log);\n"
                "\t\tctl_ep.dbgfs_dir = NULL;\n"
                "\t\tctl_ep.dbgfs_loglvl = NULL;\n"
                "\t\tctl_ep.ipc_log = NULL;\n"
                "\t}\n",
                "\t} else { /* COS17_R3_RMNET_CTL_RCU_FIX */\n"
                "\t\tvoid *ipc_log = xchg(&ctl_ep.ipc_log, NULL);\n"
                "\n"
                "\t\tdebugfs_remove_recursive(ctl_ep.dbgfs_dir);\n"
                "\t\tctl_ep.dbgfs_dir = NULL;\n"
                "\t\tctl_ep.dbgfs_loglvl = NULL;\n"
                "\t\tipc_log_context_destroy(ipc_log);\n"
                "\t}\n",
            ),
            (
                "\t/* Only support one client for now */\n"
                "\tif (rcu_dereference(ctl_ep.client)) {\n",
                "\t/* Only support one client for now */\n"
                "\tif (rcu_dereference_protected(ctl_ep.client,\n"
                "\t\t\t\t      lockdep_is_held(&client_lock))) {\n",
            ),
            (
                "\tif (rcu_dereference(ctl_ep.client) != client) {\n",
                "\tif (rcu_dereference_protected(ctl_ep.client,\n"
                "\t\t\t\t      lockdep_is_held(&client_lock)) != client) {\n",
            ),
            (
                "\tif (client != rcu_dereference(ctl_ep.client)) {\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trmnet_ctl_log_info(\"TX\", skb->data, skb->len);\n"
                "\n"
                "\trcu_read_lock();\n",
                "\trcu_read_lock();\n"
                "\tif (client != rcu_dereference(ctl_ep.client)) {\n"
                "\t\trcu_read_unlock();\n"
                "\t\tkfree_skb(skb);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\trmnet_ctl_log_info(\"TX\", skb->data, skb->len);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/datarmnet/core/rmnet_ctl_ipa.c",
        "/* COS17_R3_RMNET_CTL_IPA_RCU_FIX */",
        "rmnet_ctl_ipa.c call synchronize_rcu after clearing ctl_ep.dev on remove",
        [
            (
                "static void rmnet_ctl_remove(void *user_data)\n"
                "{\n"
                "\trmnet_ctl_endpoint_setdev(NULL);\n"
                "\n"
                "\tpr_info(\"rmnet_ctl driver removed\\n\");\n"
                "}\n",
                "static void rmnet_ctl_remove(void *user_data)\n"
                "{\n"
                "\trmnet_ctl_endpoint_setdev(NULL); /* COS17_R3_RMNET_CTL_IPA_RCU_FIX */\n"
                "\tsynchronize_rcu();\n"
                "\n"
                "\tpr_info(\"rmnet_ctl driver removed\\n\");\n"
                "}\n",
            ),
        ],
    )
