"""Round 2 deep semantic kernel audit patches — Wave 4 (Connectivity, IPC, Storage, USB)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 2 Wave 4 connectivity, IPC, storage, and USB fixes."""
    # =========================================================================
    # 1. QSEECOM / TEE & SMCINVOKE (drivers/misc/qseecom.c, drivers/soc/qcom/)
    # =========================================================================

    # [W4-1] drivers/misc/qseecom.c:
    # - qseecom_create_bridge_for_secbuf: on -EEXIST, do not overwrite owner's
    #   dma_buf destructor with handle==0 or return -EEXIST; return 0 cleanly.
    # - qseecom_dmabuf_map: avoid PTR_ERR(NULL)==0 silent success on new_sgt.
    # - qseecom_set_client_mem_param: reject duplicate calls when dmabuf is
    #   already mapped so prior dmabuf/vmap/sgt/attach cannot be leaked.
    # - __qseecom_update_cmd_buf_64: initialize sg_ptr=NULL (prevents uninit
    #   stack pointer deref at err:), add __boundary_checks_offset before
    #   __qseecom_allocate_sg_list_buffer, and zero sec_buf_fd[i] after
    #   dma_free_coherent to prevent double dma_free_coherent.
    # - qseecom_start_app: rollback entry ref_cnt / list insertion on err:.
    # - __qseecom_qteec_issue_cmd & qseecom_qteec_invoke_modfd_cmd: jump to
    #   exit: cleanup instead of early return (coherent SG buffer leak) and
    #   preserve primary SCM/cache error code.
    # - Return -EFAULT (not raw positive uncopied byte count) on copy_*_user
    #   failures across IOCTL handlers.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/misc/qseecom.c",
        "/* COS17_R2_QSEECOM_FIX */",
        "qseecom.c fix shmbridge -EEXIST overwrite, sg_ptr uninit/OOB/double-free, app_list rollback, qteec cleanup, and -EFAULT returns",
        [
            (
                "\tret = qtee_shmbridge_register(phys, size, vmid_list, perms_list, nelems,\n"
                "\t\t\t\t      tz_perm, &handle);\n"
                "\n"
                "\tif (ret && ret != -EEXIST) {\n"
                '\t\tpr_err("creation of shm bridge failed with ret: %d\\n",\n'
                "\t\t       ret);\n"
                "\t\tgoto exit_free_perms_list;\n"
                "\t}\n"
                "\n"
                '\tpr_debug("created shm bridge %lld\\n", handle);\n'
                "\tdma_buf_set_destructor(dmabuf, qseecom_destroy_bridge_callback,\n"
                "\t\t\t       (void *)handle);\n",
                "\tret = qtee_shmbridge_register(phys, size, vmid_list, perms_list, nelems,\n"
                "\t\t\t\t      tz_perm, &handle);\n"
                "\n"
                "\tif (ret == -EEXIST) { /* COS17_R2_QSEECOM_FIX */\n"
                "\t\tret = 0;\n"
                "\t\tgoto exit_free_perms_list;\n"
                "\t}\n"
                "\tif (ret) {\n"
                '\t\tpr_err("creation of shm bridge failed with ret: %d\\n",\n'
                "\t\t       ret);\n"
                "\t\tgoto exit_free_perms_list;\n"
                "\t}\n"
                "\n"
                '\tpr_debug("created shm bridge %lld\\n", handle);\n'
                "\tdma_buf_set_destructor(dmabuf, qseecom_destroy_bridge_callback,\n"
                "\t\t\t       (void *)handle);\n",
            ),
            (
                "\tnew_sgt = dma_buf_map_attachment(new_attach, DMA_BIDIRECTIONAL);\n"
                "\tif (IS_ERR_OR_NULL(new_sgt)) {\n"
                "\t\tret = PTR_ERR(new_sgt);\n"
                '\t\tpr_err("dma_buf_map_attachment for ion_fd %d failed ret = %d\\n",\n'
                "\t\t\t\tion_fd, ret);\n"
                "\t\tgoto err_detach;\n"
                "\t}\n",
                "\tnew_sgt = dma_buf_map_attachment(new_attach, DMA_BIDIRECTIONAL);\n"
                "\tif (IS_ERR_OR_NULL(new_sgt)) {\n"
                "\t\tret = new_sgt ? PTR_ERR(new_sgt) : -ENOMEM;\n"
                '\t\tpr_err("dma_buf_map_attachment for ion_fd %d failed ret = %d\\n",\n'
                "\t\t\t\tion_fd, ret);\n"
                "\t\tgoto err_detach;\n"
                "\t}\n",
            ),
            (
                "\tret = copy_from_user(&rcvd_lstnr, argp, sizeof(rcvd_lstnr));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = copy_from_user(&rcvd_lstnr, argp, sizeof(rcvd_lstnr));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\tret = copy_from_user(&req_mode, argp, sizeof(req_mode));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = copy_from_user(&req_mode, argp, sizeof(req_mode));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\tif (!access_ok((void __user *)req.virt_sb_base,\n"
                "\t\t\treq.sb_len))\n"
                "\t\treturn -EFAULT;\n"
                "\n"
                "\tret = qseecom_vaddr_map(req.ifd_data_fd, &data->client.sb_phys,\n",
                "\tif (!access_ok((void __user *)req.virt_sb_base,\n"
                "\t\t\treq.sb_len))\n"
                "\t\treturn -EFAULT;\n"
                "\tif (data->client.dmabuf)\n"
                "\t\treturn -EBUSY;\n"
                "\n"
                "\tret = qseecom_vaddr_map(req.ifd_data_fd, &data->client.sb_phys,\n",
            ),
            (
                "\tret = copy_from_user(&req, argp, sizeof(req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tif (__validate_send_cmd_inputs(data, &req))\n",
                "\tret = copy_from_user(&req, argp, sizeof(req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\n"
                "\tif (__validate_send_cmd_inputs(data, &req))\n",
            ),
            (
                "\tuint32_t offset;\n"
                "\tstruct sg_table *sg_ptr;\n"
                "\tint ion_fd = -1;\n"
                "\tstruct dma_buf *dmabuf = NULL;\n"
                "\tstruct dma_buf_attachment *attach = NULL;\n",
                "\tuint32_t offset;\n"
                "\tstruct sg_table *sg_ptr = NULL;\n"
                "\tint ion_fd = -1;\n"
                "\tstruct dma_buf *dmabuf = NULL;\n"
                "\tstruct dma_buf_attachment *attach = NULL;\n",
            ),
            (
                "\t\t\tif (cleanup) {\n"
                "\t\t\t\tif (data->client.sec_buf_fd[i].is_sec_buf_fd &&\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].vbase)\n"
                "\t\t\t\t\tdma_free_coherent(qseecom.dev,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].size,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].vbase,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].pbase);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tret = __qseecom_allocate_sg_list_buffer(data,\n"
                "\t\t\t\t\t\tfield, i, sg_ptr);\n"
                "\t\t\t\tif (ret) {\n"
                '\t\t\t\t\tpr_err("Failed to allocate sg list buffer\\n");\n'
                "\t\t\t\t\tgoto err;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
                "\t\t\tif (cleanup) {\n"
                "\t\t\t\tif (data->client.sec_buf_fd[i].is_sec_buf_fd &&\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].vbase) {\n"
                "\t\t\t\t\tdma_free_coherent(qseecom.dev,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].size,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].vbase,\n"
                "\t\t\t\t\tdata->client.sec_buf_fd[i].pbase);\n"
                "\t\t\t\t\tmemset(&data->client.sec_buf_fd[i], 0,\n"
                "\t\t\t\t\t\tsizeof(data->client.sec_buf_fd[i]));\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tif (__boundary_checks_offset(req, lstnr_resp,\n"
                "\t\t\t\t\tdata, i,\n"
                "\t\t\t\t\tQSEECOM_SG_LIST_BUF_HDR_SZ_64BIT))\n"
                "\t\t\t\t\tgoto err;\n"
                "\t\t\t\tret = __qseecom_allocate_sg_list_buffer(data,\n"
                "\t\t\t\t\t\tfield, i, sg_ptr);\n"
                "\t\t\t\tif (ret) {\n"
                '\t\t\t\t\tpr_err("Failed to allocate sg list buffer\\n");\n'
                "\t\t\t\t\tgoto err;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
            ),
            (
                "err:\n"
                "\tfor (i = 0; i < MAX_ION_FD; i++)\n"
                "\t\tif (data->client.sec_buf_fd[i].is_sec_buf_fd &&\n"
                "\t\t\tdata->client.sec_buf_fd[i].vbase)\n"
                "\t\t\tdma_free_coherent(qseecom.dev,\n"
                "\t\t\t\tdata->client.sec_buf_fd[i].size,\n"
                "\t\t\t\tdata->client.sec_buf_fd[i].vbase,\n"
                "\t\t\t\tdata->client.sec_buf_fd[i].pbase);\n"
                "\tif (!IS_ERR_OR_NULL(sg_ptr)) {\n",
                "err:\n"
                "\tfor (i = 0; i < MAX_ION_FD; i++) {\n"
                "\t\tif (data->client.sec_buf_fd[i].is_sec_buf_fd &&\n"
                "\t\t\tdata->client.sec_buf_fd[i].vbase) {\n"
                "\t\t\tdma_free_coherent(qseecom.dev,\n"
                "\t\t\t\tdata->client.sec_buf_fd[i].size,\n"
                "\t\t\t\tdata->client.sec_buf_fd[i].vbase,\n"
                "\t\t\t\tdata->client.sec_buf_fd[i].pbase);\n"
                "\t\t\tmemset(&data->client.sec_buf_fd[i], 0,\n"
                "\t\t\t\tsizeof(data->client.sec_buf_fd[i]));\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (!IS_ERR_OR_NULL(sg_ptr)) {\n",
            ),
            (
                "\tret = copy_from_user(&req, argp, sizeof(req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tsend_cmd_req.cmd_req_buf = req.cmd_req_buf;\n",
                "\tret = copy_from_user(&req, argp, sizeof(req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\n"
                "\tsend_cmd_req.cmd_req_buf = req.cmd_req_buf;\n",
            ),
            (
                "\tstruct qseecom_registered_kclient_list *kclient_entry = NULL;\n"
                "\tbool found_app = false;\n"
                "\tphys_addr_t pa = 0;\n",
                "\tstruct qseecom_registered_kclient_list *kclient_entry = NULL;\n"
                "\tbool found_app = false;\n"
                "\tbool entry_ref_inc = false, entry_added = false;\n"
                "\tphys_addr_t pa = 0;\n",
            ),
            (
                "\t\t\t\t\tgoto err;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tentry->ref_cnt++;\n"
                "\t\t\t\tfound_app = true;\n"
                "\t\t\t\tbreak;\n",
                "\t\t\t\t\tgoto err;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tentry->ref_cnt++;\n"
                "\t\t\t\tfound_app = true;\n"
                "\t\t\t\tentry_ref_inc = true;\n"
                "\t\t\t\tbreak;\n",
            ),
            (
                "\t\tspin_lock_irqsave(&qseecom.registered_app_list_lock, flags);\n"
                "\t\tlist_add_tail(&entry->list, &qseecom.registered_app_list_head);\n"
                "\t\tspin_unlock_irqrestore(&qseecom.registered_app_list_lock,\n"
                "\t\t\t\t\t\t\t\t\tflags);\n"
                "\t}\n"
                "\n"
                "\t/* Get the physical address of the req/resp buffer */\n",
                "\t\tspin_lock_irqsave(&qseecom.registered_app_list_lock, flags);\n"
                "\t\tlist_add_tail(&entry->list, &qseecom.registered_app_list_head);\n"
                "\t\tentry_added = true;\n"
                "\t\tspin_unlock_irqrestore(&qseecom.registered_app_list_lock,\n"
                "\t\t\t\t\t\t\t\t\tflags);\n"
                "\t}\n"
                "\n"
                "\t/* Get the physical address of the req/resp buffer */\n",
            ),
            (
                "err:\n"
                "\t__qseecom_free_coherent_buf(size, va, pa);\n"
                "\t__qseecom_free_tzbuf(&data->sglistinfo_shm);\n"
                "\tkfree(data);\n",
                "err:\n"
                "\tif (entry_added || entry_ref_inc) {\n"
                "\t\tspin_lock_irqsave(&qseecom.registered_app_list_lock, flags);\n"
                "\t\tif (entry_added) {\n"
                "\t\t\tlist_del(&entry->list);\n"
                "\t\t\tkfree(entry);\n"
                "\t\t} else if (entry_ref_inc && entry && entry->ref_cnt > 0) {\n"
                "\t\t\tentry->ref_cnt--;\n"
                "\t\t}\n"
                "\t\tspin_unlock_irqrestore(&qseecom.registered_app_list_lock, flags);\n"
                "\t}\n"
                "\t__qseecom_free_coherent_buf(size, va, pa);\n"
                "\t__qseecom_free_tzbuf(&data->sglistinfo_shm);\n"
                "\tkfree(data);\n",
            ),
            (
                "\tret = copy_from_user(&create_key_req, argp, sizeof(create_key_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = copy_from_user(&create_key_req, argp, sizeof(create_key_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\tret = copy_from_user(&wipe_key_req, argp, sizeof(wipe_key_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = copy_from_user(&wipe_key_req, argp, sizeof(wipe_key_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\tret = copy_from_user(&update_key_req, argp, sizeof(update_key_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = copy_from_user(&update_key_req, argp, sizeof(update_key_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\treq.is_activated = resp.result;\n"
                "\tret = copy_to_user(argp, &req, sizeof(req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_to_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n",
                "\treq.is_activated = resp.result;\n"
                "\tret = copy_to_user(argp, &req, sizeof(req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_to_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\tret = copy_from_user(&req, argp, sizeof(req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tret = qseecom_scm_call(SCM_SVC_ES, SCM_SAVE_PARTITION_HASH_ID,\n",
                "\tret = copy_from_user(&req, argp, sizeof(req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\n"
                "\tret = qseecom_scm_call(SCM_SVC_ES, SCM_SAVE_PARTITION_HASH_ID,\n",
            ),
            (
                "\t\tret = copy_from_user(&req, argp, sizeof(req));\n"
                "\t\tif (ret) {\n"
                '\t\t\tpr_err("copy_from_user failed, ret= %d\\n", ret);\n'
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tret = copy_from_user(&req, argp, sizeof(req));\n"
                "\t\tif (ret) {\n"
                '\t\t\tpr_err("copy_from_user failed, ret= %d\\n", ret);\n'
                "\t\t\tret = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\t\tret = copy_from_user(tzbufin, (void __user *)req.in_buf,\n"
                "\t\t\t\t\treq.in_buf_size);\n"
                "\t\tif (ret) {\n"
                '\t\t\tpr_err("copy_from_user failed, ret=%d\\n", ret);\n'
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tret = copy_from_user(tzbufin, (void __user *)req.in_buf,\n"
                "\t\t\t\t\treq.in_buf_size);\n"
                "\t\tif (ret) {\n"
                '\t\t\tpr_err("copy_from_user failed, ret=%d\\n", ret);\n'
                "\t\t\tret = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\t\tret = copy_to_user((void __user *)req.out_buf,\n"
                "\t\t\t\ttzbufout, req.out_buf_size);\n"
                "\t\tif (ret) {\n"
                '\t\t\tpr_err("copy_to_user failed, ret=%d\\n", ret);\n'
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tret = copy_to_user((void __user *)req.out_buf,\n"
                "\t\t\t\ttzbufout, req.out_buf_size);\n"
                "\t\tif (ret) {\n"
                '\t\t\tpr_err("copy_to_user failed, ret=%d\\n", ret);\n'
                "\t\t\tret = -EFAULT;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                '\t\t\tpr_err("req_ptr:%llx,req_len:%x,rsp_ptr:%llx,rsp_len:%x\\n",\n'
                "\t\t\t\tireq_64bit.req_ptr, ireq_64bit.req_len,\n"
                "\t\t\t\tireq_64bit.resp_ptr, ireq_64bit.resp_len);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tireq_64bit.sglistinfo_ptr = (uint64_t)virt_to_phys(table);\n"
                "\t\tireq_64bit.sglistinfo_len = SGLISTINFO_TABLE_SIZE;\n"
                "\t\tqtee_shmbridge_flush_shm_buf(&data->sglistinfo_shm);\n"
                "\t\tcmd_buf = (void *)&ireq_64bit;\n"
                "\t\tcmd_len = sizeof(struct qseecom_qteec_64bit_ireq);\n"
                "\t}\n"
                "\tif (qseecom.whitelist_support\n"
                "\t\t&& cmd_id == QSEOS_TEE_OPEN_SESSION)\n"
                "\t\t*(uint32_t *)cmd_buf = QSEOS_TEE_OPEN_SESSION_WHITELIST;\n"
                "\telse\n"
                "\t\t*(uint32_t *)cmd_buf = cmd_id;\n"
                "\n"
                "\treqd_len_sb_in = req->req_len + req->resp_len;\n"
                "\tret = qseecom_dmabuf_cache_operations(data->client.dmabuf,\n"
                "\t\t\t\tQSEECOM_CACHE_CLEAN);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("cache operation failed %d\\n", ret);\n'
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\t__qseecom_reentrancy_check_if_this_app_blocked(ptr_app);\n"
                "\n"
                "\tret = qseecom_scm_call(SCM_SVC_TZSCHEDULER, 1,\n"
                "\t\t\t\tcmd_buf, cmd_len,\n"
                "\t\t\t\t&resp, sizeof(resp));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("scm_call() failed with err: %d (app_id = %d)\\n",\n'
                "\t\t\t\t\tret, data->client.app_id);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tret = qseecom_dmabuf_cache_operations(data->client.dmabuf,\n"
                "\t\t\t\t\tQSEECOM_CACHE_INVALIDATE);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("cache operation failed %d\\n", ret);\n'
                "\t\treturn ret;\n"
                "\t}\n",
                '\t\t\tpr_err("req_ptr:%llx,req_len:%x,rsp_ptr:%llx,rsp_len:%x\\n",\n'
                "\t\t\t\tireq_64bit.req_ptr, ireq_64bit.req_len,\n"
                "\t\t\t\tireq_64bit.resp_ptr, ireq_64bit.resp_len);\n"
                "\t\t\tret = -EFAULT;\n"
                "\t\t\tgoto exit;\n"
                "\t\t}\n"
                "\t\tireq_64bit.sglistinfo_ptr = (uint64_t)virt_to_phys(table);\n"
                "\t\tireq_64bit.sglistinfo_len = SGLISTINFO_TABLE_SIZE;\n"
                "\t\tqtee_shmbridge_flush_shm_buf(&data->sglistinfo_shm);\n"
                "\t\tcmd_buf = (void *)&ireq_64bit;\n"
                "\t\tcmd_len = sizeof(struct qseecom_qteec_64bit_ireq);\n"
                "\t}\n"
                "\tif (qseecom.whitelist_support\n"
                "\t\t&& cmd_id == QSEOS_TEE_OPEN_SESSION)\n"
                "\t\t*(uint32_t *)cmd_buf = QSEOS_TEE_OPEN_SESSION_WHITELIST;\n"
                "\telse\n"
                "\t\t*(uint32_t *)cmd_buf = cmd_id;\n"
                "\n"
                "\treqd_len_sb_in = req->req_len + req->resp_len;\n"
                "\tret = qseecom_dmabuf_cache_operations(data->client.dmabuf,\n"
                "\t\t\t\tQSEECOM_CACHE_CLEAN);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("cache operation failed %d\\n", ret);\n'
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\t__qseecom_reentrancy_check_if_this_app_blocked(ptr_app);\n"
                "\n"
                "\tret = qseecom_scm_call(SCM_SVC_TZSCHEDULER, 1,\n"
                "\t\t\t\tcmd_buf, cmd_len,\n"
                "\t\t\t\t&resp, sizeof(resp));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("scm_call() failed with err: %d (app_id = %d)\\n",\n'
                "\t\t\t\t\tret, data->client.app_id);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tret = qseecom_dmabuf_cache_operations(data->client.dmabuf,\n"
                "\t\t\t\t\tQSEECOM_CACHE_INVALIDATE);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("cache operation failed %d\\n", ret);\n'
                "\t\tgoto exit;\n"
                "\t}\n",
            ),
            (
                "exit:\n"
                "\tif ((cmd_id == QSEOS_TEE_OPEN_SESSION) ||\n"
                "\t\t\t(cmd_id == QSEOS_TEE_REQUEST_CANCELLATION)) {\n"
                "\t\tret2 = __qseecom_update_qteec_req_buf(\n"
                "\t\t\t(struct qseecom_qteec_modfd_req *)req, data, true);\n"
                "\t\tif (ret2)\n"
                "\t\t\treturn ret2;\n"
                "\t}\n"
                "\treturn ret;\n",
                "exit:\n"
                "\tif ((cmd_id == QSEOS_TEE_OPEN_SESSION) ||\n"
                "\t\t\t(cmd_id == QSEOS_TEE_REQUEST_CANCELLATION)) {\n"
                "\t\tret2 = __qseecom_update_qteec_req_buf(\n"
                "\t\t\t(struct qseecom_qteec_modfd_req *)req, data, true);\n"
                "\t\tif (ret2 && !ret)\n"
                "\t\t\treturn ret2;\n"
                "\t}\n"
                "\treturn ret;\n",
            ),
            (
                "\tret = copy_from_user(&req, argp,\n"
                "\t\t\t\tsizeof(struct qseecom_qteec_modfd_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n"
                "\tret = __qseecom_qteec_issue_cmd(data, (struct qseecom_qteec_req *)&req,\n"
                "\t\t\t\t\t\t\tQSEOS_TEE_OPEN_SESSION);\n",
                "\tret = copy_from_user(&req, argp,\n"
                "\t\t\t\tsizeof(struct qseecom_qteec_modfd_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\tret = __qseecom_qteec_issue_cmd(data, (struct qseecom_qteec_req *)&req,\n"
                "\t\t\t\t\t\t\tQSEOS_TEE_OPEN_SESSION);\n",
            ),
            (
                "\tret = copy_from_user(&req, argp, sizeof(struct qseecom_qteec_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n"
                "\tret = __qseecom_qteec_issue_cmd(data, &req, QSEOS_TEE_CLOSE_SESSION);\n",
                "\tret = copy_from_user(&req, argp, sizeof(struct qseecom_qteec_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\tret = __qseecom_qteec_issue_cmd(data, &req, QSEOS_TEE_CLOSE_SESSION);\n",
            ),
            (
                "\tunsigned long flags;\n"
                "\tint ret = 0;\n"
                "\tint i = 0;\n"
                "\tuint32_t reqd_len_sb_in = 0;\n"
                "\tvoid *cmd_buf = NULL;\n"
                "\tsize_t cmd_len;\n"
                "\tstruct sglist_info *table = data->sglistinfo_ptr;\n"
                "\tvoid *req_ptr = NULL;\n"
                "\tvoid *resp_ptr = NULL;\n"
                "\n"
                "\tret = copy_from_user(&req, argp,\n"
                "\t\t\tsizeof(struct qseecom_qteec_modfd_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n",
                "\tunsigned long flags;\n"
                "\tint ret = 0, ret2 = 0;\n"
                "\tint i = 0;\n"
                "\tuint32_t reqd_len_sb_in = 0;\n"
                "\tvoid *cmd_buf = NULL;\n"
                "\tsize_t cmd_len;\n"
                "\tstruct sglist_info *table = data->sglistinfo_ptr;\n"
                "\tvoid *req_ptr = NULL;\n"
                "\tvoid *resp_ptr = NULL;\n"
                "\n"
                "\tret = copy_from_user(&req, argp,\n"
                "\t\t\tsizeof(struct qseecom_qteec_modfd_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\tret = qseecom_dmabuf_cache_operations(data->client.dmabuf,\n"
                "\t\t\t\t\tQSEECOM_CACHE_CLEAN);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("cache operation failed %d\\n", ret);\n'
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\t__qseecom_reentrancy_check_if_this_app_blocked(ptr_app);\n"
                "\n"
                "\tret = qseecom_scm_call(SCM_SVC_TZSCHEDULER, 1,\n"
                "\t\t\t\tcmd_buf, cmd_len,\n"
                "\t\t\t\t&resp, sizeof(resp));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("scm_call() failed with err: %d (app_id = %d)\\n",\n'
                "\t\t\t\t\tret, data->client.app_id);\n"
                "\t\treturn ret;\n"
                "\t}\n"
                "\tret = qseecom_dmabuf_cache_operations(data->client.dmabuf,\n"
                "\t\t\t\t\tQSEECOM_CACHE_INVALIDATE);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("cache operation failed %d\\n", ret);\n'
                "\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\tif (qseecom.qsee_reentrancy_support) {\n"
                "\t\tret = __qseecom_process_reentrancy(&resp, ptr_app, data);\n"
                "\t} else {\n"
                "\t\tif (resp.result == QSEOS_RESULT_INCOMPLETE) {\n"
                "\t\t\tret = __qseecom_process_incomplete_cmd(data, &resp);\n"
                "\t\t\tif (ret) {\n"
                '\t\t\t\tpr_err("process_incomplete_cmd failed err: %d\\n",\n'
                "\t\t\t\t\t\tret);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tif (resp.result != QSEOS_RESULT_SUCCESS) {\n"
                '\t\t\t\tpr_err("Response result %d not supported\\n",\n'
                "\t\t\t\t\t\t\t\tresp.result);\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\tret = __qseecom_update_qteec_req_buf(&req, data, true);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\treturn 0;\n",
                "\tret = qseecom_dmabuf_cache_operations(data->client.dmabuf,\n"
                "\t\t\t\t\tQSEECOM_CACHE_CLEAN);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("cache operation failed %d\\n", ret);\n'
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\t__qseecom_reentrancy_check_if_this_app_blocked(ptr_app);\n"
                "\n"
                "\tret = qseecom_scm_call(SCM_SVC_TZSCHEDULER, 1,\n"
                "\t\t\t\tcmd_buf, cmd_len,\n"
                "\t\t\t\t&resp, sizeof(resp));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("scm_call() failed with err: %d (app_id = %d)\\n",\n'
                "\t\t\t\t\tret, data->client.app_id);\n"
                "\t\tgoto exit;\n"
                "\t}\n"
                "\tret = qseecom_dmabuf_cache_operations(data->client.dmabuf,\n"
                "\t\t\t\t\tQSEECOM_CACHE_INVALIDATE);\n"
                "\tif (ret) {\n"
                '\t\tpr_err("cache operation failed %d\\n", ret);\n'
                "\t\tgoto exit;\n"
                "\t}\n"
                "\n"
                "\tif (qseecom.qsee_reentrancy_support) {\n"
                "\t\tret = __qseecom_process_reentrancy(&resp, ptr_app, data);\n"
                "\t} else {\n"
                "\t\tif (resp.result == QSEOS_RESULT_INCOMPLETE) {\n"
                "\t\t\tret = __qseecom_process_incomplete_cmd(data, &resp);\n"
                "\t\t\tif (ret) {\n"
                '\t\t\t\tpr_err("process_incomplete_cmd failed err: %d\\n",\n'
                "\t\t\t\t\t\tret);\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tif (resp.result != QSEOS_RESULT_SUCCESS) {\n"
                '\t\t\t\tpr_err("Response result %d not supported\\n",\n'
                "\t\t\t\t\t\t\t\tresp.result);\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "exit:\n"
                "\tret2 = __qseecom_update_qteec_req_buf(&req, data, true);\n"
                "\treturn ret ? ret : ret2;\n",
            ),
            (
                "\tret = copy_from_user(&req, argp,\n"
                "\t\t\t\tsizeof(struct qseecom_qteec_modfd_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n"
                "\tret = __qseecom_qteec_issue_cmd(data, (struct qseecom_qteec_req *)&req,\n"
                "\t\t\t\t\t\tQSEOS_TEE_REQUEST_CANCELLATION);\n",
                "\tret = copy_from_user(&req, argp,\n"
                "\t\t\t\tsizeof(struct qseecom_qteec_modfd_req));\n"
                "\tif (ret) {\n"
                '\t\tpr_err("copy_from_user failed\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n"
                "\tret = __qseecom_qteec_issue_cmd(data, (struct qseecom_qteec_req *)&req,\n"
                "\t\t\t\t\t\tQSEOS_TEE_REQUEST_CANCELLATION);\n",
            ),
        ],
    )

    # [W4-2] drivers/soc/qcom/smcinvoke.c:
    # - marshal_out_tzcb_req: fix kernel stack buffer overflow indexing
    #   arr_filp[i] & tzhandles_to_release[i] (size OBJECT_COUNTS_MAX_OO=15)
    #   with i up to 59; use 0-based j < OBJECT_COUNTS_MAX_OO.
    # - get_server_id: release tmp_filp ref via fput() when !FILE_IS_REMOTE_OBJ.
    # - smcinvoke_create_bridge: jump to exit_free_perms_list on ion_populate_vm_list
    #   error so perms_list is not leaked.
    # - prepare_send_scm_msg & process_accept_req: hold g_smcinvoke_lock around
    #   marshal_out_invoke_req (passes NO_LOCK) and kref_put(delete_cb_txn)
    #   (calls release_tzhandle_locked & hash_del); return -EFAULT on copy_to_user.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/smcinvoke.c",
        "/* COS17_R2_SMCINVOKE_FIX */",
        "smcinvoke.c fix stack OOB in marshal_out_tzcb_req, fput leak, perms_list leak, g_smcinvoke_lock discipline, and -EFAULT",
        [
            (
                "\tif (!tmp_filp || !FILE_IS_REMOTE_OBJ(tmp_filp))\n"
                "\t\treturn server_id;\n",
                "\tif (!tmp_filp)\n"
                "\t\treturn server_id;\n"
                "\tif (!FILE_IS_REMOTE_OBJ(tmp_filp)) { /* COS17_R2_SMCINVOKE_FIX */\n"
                "\t\tfput(tmp_filp);\n"
                "\t\treturn server_id;\n"
                "\t}\n",
            ),
            (
                "\tif (dma_buf_flags & ION_FLAG_SECURE) {\n"
                "\t\tret = ion_populate_vm_list(dma_buf_flags, vmid_list, nelems);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto exit_free_vmid_list;\n",
                "\tif (dma_buf_flags & ION_FLAG_SECURE) {\n"
                "\t\tret = ion_populate_vm_list(dma_buf_flags, vmid_list, nelems);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto exit_free_perms_list;\n",
            ),
            (
                "\t\t\tif (!req->result &&\n"
                "\t\t\tresponse_type != SMCINVOKE_RESULT_INBOUND_REQ_NEEDED) {\n"
                "\t\t\t\tret = marshal_out_invoke_req(in_buf,\n"
                "\t\t\t\t\t\tin_buf_len, req, args_buf);\n"
                "\t\t\t}\n",
                "\t\t\tif (!req->result &&\n"
                "\t\t\tresponse_type != SMCINVOKE_RESULT_INBOUND_REQ_NEEDED) {\n"
                "\t\t\t\tmutex_lock(&g_smcinvoke_lock);\n"
                "\t\t\t\tret = marshal_out_invoke_req(in_buf,\n"
                "\t\t\t\t\t\tin_buf_len, req, args_buf);\n"
                "\t\t\t\tmutex_unlock(&g_smcinvoke_lock);\n"
                "\t\t\t}\n",
            ),
            (
                "static int marshal_out_tzcb_req(const struct smcinvoke_accept *user_req,\n"
                "\t\t\t\tstruct smcinvoke_cb_txn *cb_txn,\n"
                "\t\t\t\tstruct file **arr_filp)\n"
                "{\n"
                "\tint ret = -EINVAL, i = 0;\n",
                "static int marshal_out_tzcb_req(const struct smcinvoke_accept *user_req,\n"
                "\t\t\t\tstruct smcinvoke_cb_txn *cb_txn,\n"
                "\t\t\t\tstruct file **arr_filp)\n"
                "{\n"
                "\tint ret = -EINVAL, i = 0, j = 0;\n",
            ),
            (
                "\tFOR_ARGS(i, tzcb_req->hdr.counts, OO) {\n"
                "\t\tunion smcinvoke_arg tmp_arg;\n"
                "\n"
                "\t\tif (copy_from_user((uint8_t *)&tmp_arg, u64_to_user_ptr(\n"
                "\t\t\tuser_req->buf_addr + i * sizeof(union smcinvoke_arg)),\n"
                "\t\t\tsizeof(union smcinvoke_arg))) {\n"
                "\t\t\tret = -EFAULT;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tret = get_tzhandle_from_uhandle(tmp_arg.o.fd,\n"
                "\t\t\t\ttmp_arg.o.cb_server_fd, &arr_filp[i],\n"
                "\t\t\t\t\t\t&(tz_args[i].handle));\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto out;\n"
                "\t\ttzhandles_to_release[i] = tz_args[i].handle;\n",
                "\tFOR_ARGS(i, tzcb_req->hdr.counts, OO) {\n"
                "\t\tunion smcinvoke_arg tmp_arg;\n"
                "\n"
                "\t\tif (j >= OBJECT_COUNTS_MAX_OO) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tif (copy_from_user((uint8_t *)&tmp_arg, u64_to_user_ptr(\n"
                "\t\t\tuser_req->buf_addr + i * sizeof(union smcinvoke_arg)),\n"
                "\t\t\tsizeof(union smcinvoke_arg))) {\n"
                "\t\t\tret = -EFAULT;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tret = get_tzhandle_from_uhandle(tmp_arg.o.fd,\n"
                "\t\t\t\ttmp_arg.o.cb_server_fd, &arr_filp[j],\n"
                "\t\t\t\t\t\t&(tz_args[i].handle));\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto out;\n"
                "\t\ttzhandles_to_release[j++] = tz_args[i].handle;\n",
            ),
            (
                "\t\tcb_txn->state = SMCINVOKE_REQ_PROCESSED;\n"
                "\t\tkref_put(&cb_txn->ref_cnt, delete_cb_txn);\n"
                "\t\twake_up(&server_info->rsp_wait_q);\n",
                "\t\tmutex_lock(&g_smcinvoke_lock);\n"
                "\t\tcb_txn->state = SMCINVOKE_REQ_PROCESSED;\n"
                "\t\tkref_put(&cb_txn->ref_cnt, delete_cb_txn);\n"
                "\t\tmutex_unlock(&g_smcinvoke_lock);\n"
                "\t\twake_up(&server_info->rsp_wait_q);\n",
            ),
            (
                "\t\t\t\tcb_txn->cb_req->result = OBJECT_ERROR_UNAVAIL;\n"
                "\t\t\t\tcb_txn->state = SMCINVOKE_REQ_PROCESSED;\n"
                "\t\t\t\tkref_put(&cb_txn->ref_cnt, delete_cb_txn);\n"
                "\t\t\t\twake_up_interruptible(&server_info->rsp_wait_q);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\t\t\tmutex_lock(&g_smcinvoke_lock);\n"
                "\t\t\thash_add(server_info->responses_table, &cb_txn->hash,\n"
                "\t\t\t\t\t\t\tcb_txn->txn_id);\n"
                "\t\t\tkref_put(&cb_txn->ref_cnt, delete_cb_txn);\n"
                "\t\t\tmutex_unlock(&g_smcinvoke_lock);\n"
                "\t\t\tret =  copy_to_user((void __user *)arg, &user_args,\n"
                "\t\t\t\t\tsizeof(struct smcinvoke_accept));\n",
                "\t\t\t\tmutex_lock(&g_smcinvoke_lock);\n"
                "\t\t\t\tcb_txn->cb_req->result = OBJECT_ERROR_UNAVAIL;\n"
                "\t\t\t\tcb_txn->state = SMCINVOKE_REQ_PROCESSED;\n"
                "\t\t\t\tkref_put(&cb_txn->ref_cnt, delete_cb_txn);\n"
                "\t\t\t\tmutex_unlock(&g_smcinvoke_lock);\n"
                "\t\t\t\twake_up_interruptible(&server_info->rsp_wait_q);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\t\t\tmutex_lock(&g_smcinvoke_lock);\n"
                "\t\t\thash_add(server_info->responses_table, &cb_txn->hash,\n"
                "\t\t\t\t\t\t\tcb_txn->txn_id);\n"
                "\t\t\tkref_put(&cb_txn->ref_cnt, delete_cb_txn);\n"
                "\t\t\tmutex_unlock(&g_smcinvoke_lock);\n"
                "\t\t\tif (copy_to_user((void __user *)arg, &user_args,\n"
                "\t\t\t\t\tsizeof(struct smcinvoke_accept)))\n"
                "\t\t\t\tret = -EFAULT;\n",
            ),
            (
                "\tif (!req.result) {\n"
                "\t\t/*\n"
                "\t\t * Dont check ret of marshal_out because there might be a\n"
                "\t\t * FD for OO which userspace must release even if an error\n"
                "\t\t * occurs. Releasing FD from user space is much simpler than\n"
                "\t\t * doing here. ORing of ret is reqd not to miss past error\n"
                "\t\t */\n"
                "\t\tret |=  copy_to_user(u64_to_user_ptr(req.args), args_buf,\n"
                "\t\t\t\t\tnr_args * req.argsize);\n"
                "\t}\n"
                "\t/* copy result of invoke op */\n"
                "\tret |=  copy_to_user((void __user *)arg, &req, sizeof(req));\n",
                "\tif (!req.result) {\n"
                "\t\t/*\n"
                "\t\t * Dont check ret of marshal_out because there might be a\n"
                "\t\t * FD for OO which userspace must release even if an error\n"
                "\t\t * occurs. Releasing FD from user space is much simpler than\n"
                "\t\t * doing here. Preserve past error if copy_to_user fails.\n"
                "\t\t */\n"
                "\t\tif (copy_to_user(u64_to_user_ptr(req.args), args_buf,\n"
                "\t\t\t\t\tnr_args * req.argsize))\n"
                "\t\t\tret = ret ? ret : -EFAULT;\n"
                "\t}\n"
                "\t/* copy result of invoke op */\n"
                "\tif (copy_to_user((void __user *)arg, &req, sizeof(req)))\n"
                "\t\tret = ret ? ret : -EFAULT;\n",
            ),
        ],
    )

    # =========================================================================
    # 2. QCOM SOC / IPC / STORAGE DRIVERS (drivers/soc/qcom/)
    # =========================================================================

    # [W4-3] drivers/soc/qcom/mem-buf.c:
    # - mem_buf_map_mem_s1: call memblock_remove(base, size) if arch_add_memory
    #   fails after memblock_add_node.
    # - mem_buf_alloc: propagate ret = PTR_ERR(sgl_desc) before goto err_map_mem_s2
    #   (prevents returning ERR_PTR(0)==NULL on error).
    # - mem_buf_import_dma_buf: propagate ret = PTR_ERR(dmabuf) before goto
    #   err_export_dma_buf (prevents NULL-deref panic in MEM_BUF_IOC_IMPORT).
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/mem-buf.c",
        "/* COS17_R2_MEM_BUF_FIX */",
        "mem-buf.c fix memblock_remove unwind and missing PTR_ERR assignments returning ERR_PTR(0)",
        [
            (
                "\t\tmemblock_add_node(base, size, nid);\n"
                "\t\tret = arch_add_memory(nid, base, size, &restrictions);\n"
                "\t\tif (ret) {\n"
                '\t\t\tpr_err("%s failed to map memory in stage 1 rc: %d\\n",\n'
                "\t\t\t       __func__, ret);\n"
                "\t\t\tgoto err_add_mem;\n"
                "\t\t}\n",
                "\t\tmemblock_add_node(base, size, nid);\n"
                "\t\tret = arch_add_memory(nid, base, size, &restrictions);\n"
                "\t\tif (ret) { /* COS17_R2_MEM_BUF_FIX */\n"
                "\t\t\tmemblock_remove(base, size);\n"
                '\t\t\tpr_err("%s failed to map memory in stage 1 rc: %d\\n",\n'
                "\t\t\t       __func__, ret);\n"
                "\t\t\tgoto err_add_mem;\n"
                "\t\t}\n",
            ),
            (
                "\tsgl_desc = mem_buf_map_mem_s2(membuf->memparcel_hdl, membuf->acl_desc);\n"
                "\tif (IS_ERR(sgl_desc))\n"
                "\t\tgoto err_map_mem_s2;\n",
                "\tsgl_desc = mem_buf_map_mem_s2(membuf->memparcel_hdl, membuf->acl_desc);\n"
                "\tif (IS_ERR(sgl_desc)) {\n"
                "\t\tret = PTR_ERR(sgl_desc);\n"
                "\t\tgoto err_map_mem_s2;\n"
                "\t}\n",
            ),
            (
                "\tdmabuf = dma_buf_export(&exp_info);\n"
                "\tif (IS_ERR(dmabuf))\n"
                "\t\tgoto err_export_dma_buf;\n",
                "\tdmabuf = dma_buf_export(&exp_info);\n"
                "\tif (IS_ERR(dmabuf)) {\n"
                "\t\tret = PTR_ERR(dmabuf);\n"
                "\t\tgoto err_export_dma_buf;\n"
                "\t}\n",
            ),
        ],
    )

    # [W4-4] drivers/soc/qcom/spcom.c:
    # - spcom_handle_restart_sp_command: only call regulator_disable() for
    #   regulators whose regulator_enable() actually succeeded.
    # - modify_ion_addr: fix double dma_buf_put + dma_buf_detach(ERR_PTR) crash
    #   and PTR_ERR(NULL)==0 silent success on attach/sg failure.
    # - spcom_handle_unlock_ion_buf_command: handle SPCOM_ION_FD_UNLOCK_ALL
    #   before calling dma_buf_get(fd).
    # - spcom_device_open: release ch->lock around spcom_register_rpmsg_drv(ch)
    #   to prevent recursive self-deadlock on ch->lock.
    # - spcom_signal_rx_done & spcom_rpdev_cb: validate len >= sizeof(spcom_msg_hdr),
    #   kfree(rx_item) on kmemdup OOM, and continue draining rx_list on rx_aborted.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/spcom.c",
        "/* COS17_R2_SPCOM_FIX */",
        "spcom.c fix regulator imbalance, modify_ion_addr double-put/ERR_PTR detach, ch->lock deadlock, UNLOCK_ALL order, and rx_aborted/OOM",
        [
            (
                "\tregulator_retval = regulator_enable(sp_vreg);\n"
                "\tif (regulator_retval)\n"
                '\t\tspcom_pr_err("enable vreg_sp regulator failed, regulator_retval = %d",\n'
                "\t\t\tregulator_retval);\n"
                "\tregulator_retval = regulator_enable(sp_gpio);\n"
                "\tif (regulator_retval)\n"
                '\t\tspcom_pr_err("enable gpio_sp regulator failed, regulator_retval = %d",\n'
                "\t\t\tregulator_retval);\n"
                "\n"
                "\tregulator_retval = regulator_disable(sp_vreg);\n"
                "\tif (regulator_retval)\n"
                '\t\tspcom_pr_err("disable vreg_sp regulator failed, regulator_retval = %d",\n'
                "\t\t\tregulator_retval);\n"
                "\tregulator_retval = regulator_disable(sp_gpio);\n"
                "\tif (regulator_retval)\n"
                '\t\tspcom_pr_err("disable gpio_sp regulator failed, regulator_retval = %d",\n'
                "\t\t\tregulator_retval);\n",
                "\tregulator_retval = regulator_enable(sp_vreg); /* COS17_R2_SPCOM_FIX */\n"
                "\tif (regulator_retval) {\n"
                '\t\tspcom_pr_err("enable vreg_sp regulator failed, regulator_retval = %d",\n'
                "\t\t\tregulator_retval);\n"
                "\t} else {\n"
                "\t\tint gpio_ret = regulator_enable(sp_gpio);\n"
                "\n"
                "\t\tif (gpio_ret)\n"
                '\t\t\tspcom_pr_err("enable gpio_sp regulator failed, regulator_retval = %d",\n'
                "\t\t\t\tgpio_ret);\n"
                "\t\tregulator_retval = regulator_disable(sp_vreg);\n"
                "\t\tif (regulator_retval)\n"
                '\t\t\tspcom_pr_err("disable vreg_sp regulator failed, regulator_retval = %d",\n'
                "\t\t\t\tregulator_retval);\n"
                "\t\tif (!gpio_ret) {\n"
                "\t\t\tregulator_retval = regulator_disable(sp_gpio);\n"
                "\t\t\tif (regulator_retval)\n"
                '\t\t\t\tspcom_pr_err("disable gpio_sp regulator failed, regulator_retval = %d",\n'
                "\t\t\t\t\tregulator_retval);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tattach = dma_buf_attach(dma_buf, &spcom_dev->pdev->dev);\n"
                "\tif (IS_ERR_OR_NULL(attach)) {\n"
                "\t\tret = PTR_ERR(attach);\n"
                '\t\tspcom_pr_err("fail to attach dma buf %d\\n", ret);\n'
                "\t\tdma_buf_put(dma_buf);\n"
                "\t\tgoto mem_map_table_failed;\n"
                "\t}\n"
                "\n"
                "\tsg = dma_buf_map_attachment(attach, DMA_BIDIRECTIONAL);\n"
                "\tif (IS_ERR_OR_NULL(sg)) {\n"
                "\t\tret = PTR_ERR(sg);\n"
                '\t\tspcom_pr_err("fail to get sg table of dma buf %d\\n", ret);\n'
                "\t\tgoto mem_map_table_failed;\n"
                "\t}\n"
                "\tif (sg->sgl) {\n"
                "\t\tphy_addr = sg->sgl->dma_address;\n"
                "\t} else {\n"
                '\t\tspcom_pr_err("sgl is NULL\\n");\n'
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto mem_map_sg_failed;\n"
                "\t}\n"
                "\n"
                "\t/* Set the physical address at the buffer offset */\n"
                '\tspcom_pr_dbg("ion phys addr = [0x%lx]\\n", (long) phy_addr);\n'
                "\tmemcpy(ptr, &phy_addr, sizeof(phy_addr));\n"
                "\n"
                "mem_map_sg_failed:\n"
                "\tdma_buf_unmap_attachment(attach, sg, DMA_BIDIRECTIONAL);\n"
                "mem_map_table_failed:\n"
                "\tdma_buf_detach(dma_buf, attach);\n"
                "\tdma_buf_put(dma_buf);\n",
                "\tattach = dma_buf_attach(dma_buf, &spcom_dev->pdev->dev);\n"
                "\tif (IS_ERR_OR_NULL(attach)) {\n"
                "\t\tret = attach ? PTR_ERR(attach) : -EINVAL;\n"
                '\t\tspcom_pr_err("fail to attach dma buf %d\\n", ret);\n'
                "\t\tgoto attach_failed;\n"
                "\t}\n"
                "\n"
                "\tsg = dma_buf_map_attachment(attach, DMA_BIDIRECTIONAL);\n"
                "\tif (IS_ERR_OR_NULL(sg)) {\n"
                "\t\tret = sg ? PTR_ERR(sg) : -ENOMEM;\n"
                '\t\tspcom_pr_err("fail to get sg table of dma buf %d\\n", ret);\n'
                "\t\tgoto mem_map_table_failed;\n"
                "\t}\n"
                "\tif (sg->sgl) {\n"
                "\t\tphy_addr = sg->sgl->dma_address;\n"
                "\t} else {\n"
                '\t\tspcom_pr_err("sgl is NULL\\n");\n'
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto mem_map_sg_failed;\n"
                "\t}\n"
                "\n"
                "\t/* Set the physical address at the buffer offset */\n"
                '\tspcom_pr_dbg("ion phys addr = [0x%lx]\\n", (long) phy_addr);\n'
                "\tmemcpy(ptr, &phy_addr, sizeof(phy_addr));\n"
                "\n"
                "mem_map_sg_failed:\n"
                "\tdma_buf_unmap_attachment(attach, sg, DMA_BIDIRECTIONAL);\n"
                "mem_map_table_failed:\n"
                "\tdma_buf_detach(dma_buf, attach);\n"
                "attach_failed:\n"
                "\tdma_buf_put(dma_buf);\n",
            ),
            (
                "\tdma_buf = dma_buf_get(fd);\n"
                "\tif (IS_ERR_OR_NULL(dma_buf)) {\n"
                '\t\tspcom_pr_err("fail to get dma buf handle\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tdma_buf_put(dma_buf);\n"
                "\n"
                "\t/* shared buf unlock doesn't involve any rx/tx data to SP. */\n"
                "\tmutex_lock(&ch->lock);\n"
                "\tif (fd == (int) SPCOM_ION_FD_UNLOCK_ALL) {\n",
                "\tif (fd != (int) SPCOM_ION_FD_UNLOCK_ALL) {\n"
                "\t\tdma_buf = dma_buf_get(fd);\n"
                "\t\tif (IS_ERR_OR_NULL(dma_buf)) {\n"
                '\t\t\tspcom_pr_err("fail to get dma buf handle\\n");\n'
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tdma_buf_put(dma_buf);\n"
                "\t}\n"
                "\n"
                "\t/* shared buf unlock doesn't involve any rx/tx data to SP. */\n"
                "\tmutex_lock(&ch->lock);\n"
                "\tif (fd == (int) SPCOM_ION_FD_UNLOCK_ALL) {\n",
            ),
            (
                "\tmutex_lock(&ch->lock);\n"
                "\tif (!spcom_is_channel_open(ch)) {\n"
                "\t\treinit_completion(&ch->connect);\n"
                "\t\t/* channel was closed need to register drv again */\n"
                "\t\tret = spcom_register_rpmsg_drv(ch);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\tspcom_pr_err("register rpmsg driver failed %d\\n", ret);\n'
                "\t\t\tmutex_unlock(&ch->lock);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n",
                "\tmutex_lock(&ch->lock);\n"
                "\tif (!spcom_is_channel_open(ch)) {\n"
                "\t\treinit_completion(&ch->connect);\n"
                "\t\t/* channel was closed need to register drv again */\n"
                "\t\tmutex_unlock(&ch->lock);\n"
                "\t\tret = spcom_register_rpmsg_drv(ch);\n"
                "\t\tif (ret < 0) {\n"
                '\t\t\tspcom_pr_err("register rpmsg driver failed %d\\n", ret);\n'
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tmutex_lock(&ch->lock);\n"
                "\t}\n",
            ),
            (
                "\t\t/* lock for the next list entry */\n"
                "\t\tspin_lock_irqsave(&spcom_dev->rx_lock, flags);\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&spcom_dev->rx_lock, flags);\n"
                "\treturn;\n"
                "rx_aborted:\n"
                "\tmutex_unlock(&ch->lock);\n"
                "\tkfree(rx_item->rpmsg_rx_buf);\n"
                "\tkfree(rx_item);\n"
                "}\n",
                "\t\t/* lock for the next list entry */\n"
                "\t\tspin_lock_irqsave(&spcom_dev->rx_lock, flags);\n"
                "\t\tcontinue;\n"
                "rx_aborted:\n"
                "\t\tmutex_unlock(&ch->lock);\n"
                "\t\tkfree(rx_item->rpmsg_rx_buf);\n"
                "\t\tkfree(rx_item);\n"
                "\t\tspin_lock_irqsave(&spcom_dev->rx_lock, flags);\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&spcom_dev->rx_lock, flags);\n"
                "}\n",
            ),
            (
                "\tif (len > SPCOM_RX_BUF_SIZE || len <= 0) {\n"
                '\t\tspcom_pr_err("got msg size %d, max allowed %d\\n",\n'
                "\t\t       len, SPCOM_RX_BUF_SIZE);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trx_item = kzalloc(sizeof(*rx_item), GFP_ATOMIC);\n"
                "\tif (!rx_item)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\trx_item->rpmsg_rx_buf = kmemdup(data, len, GFP_ATOMIC);\n"
                "\tif (!rx_item->rpmsg_rx_buf)\n"
                "\t\treturn -ENOMEM;\n",
                "\tif (len > SPCOM_RX_BUF_SIZE || len < (int)sizeof(struct spcom_msg_hdr)) {\n"
                '\t\tspcom_pr_err("got msg size %d, max allowed %d\\n",\n'
                "\t\t       len, SPCOM_RX_BUF_SIZE);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\trx_item = kzalloc(sizeof(*rx_item), GFP_ATOMIC);\n"
                "\tif (!rx_item)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\trx_item->rpmsg_rx_buf = kmemdup(data, len, GFP_ATOMIC);\n"
                "\tif (!rx_item->rpmsg_rx_buf) {\n"
                "\t\tkfree(rx_item);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
        ],
    )

    # [W4-5] drivers/soc/qcom/sensors_ssc.c:
    # - Initialize slpi_ldr_work BEFORE creating sysfs entry that schedules it,
    #   unwind slpi_loader_remove + cancel_work_sync on probe failure and remove.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/sensors_ssc.c",
        "/* COS17_R2_SENSORS_SSC_FIX */",
        "sensors_ssc.c init slpi_ldr_work before sysfs and cancel_work_sync on teardown",
        [
            (
                "static int sensors_ssc_probe(struct platform_device *pdev)\n"
                "{\n"
                "\tint ret = slpi_loader_init_sysfs(pdev);\n",
                "static int sensors_ssc_probe(struct platform_device *pdev)\n"
                "{\n"
                "\tint ret;\n"
                "\n"
                "\tINIT_WORK(&slpi_ldr_work, slpi_load_fw); /* COS17_R2_SENSORS_SSC_FIX */\n"
                "\tret = slpi_loader_init_sysfs(pdev);\n",
            ),
            (
                "\tINIT_WORK(&slpi_ldr_work, slpi_load_fw);\n"
                "\n"
                "\treturn 0;\n"
                "\n"
                "cdev_add_err:\n"
                "\tkfree(sns_ctl.cdev);\n"
                "cdev_alloc_err:\n"
                "\tdevice_destroy(sns_ctl.dev_class, sns_ctl.dev_num);\n"
                "device_create_err:\n"
                "\tunregister_chrdev_region(sns_ctl.dev_num, 1);\n"
                "alloc_chrdev_region_err:\n"
                "\tclass_destroy(sns_ctl.dev_class);\n"
                "res_err:\n"
                "\treturn -ENODEV;\n"
                "}\n"
                "\n"
                "static int sensors_ssc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tslpi_loader_remove(pdev);\n",
                "\treturn 0;\n"
                "\n"
                "cdev_add_err:\n"
                "\tkfree(sns_ctl.cdev);\n"
                "cdev_alloc_err:\n"
                "\tdevice_destroy(sns_ctl.dev_class, sns_ctl.dev_num);\n"
                "device_create_err:\n"
                "\tunregister_chrdev_region(sns_ctl.dev_num, 1);\n"
                "alloc_chrdev_region_err:\n"
                "\tclass_destroy(sns_ctl.dev_class);\n"
                "res_err:\n"
                "\tslpi_loader_remove(pdev);\n"
                "\tcancel_work_sync(&slpi_ldr_work);\n"
                "\treturn -ENODEV;\n"
                "}\n"
                "\n"
                "static int sensors_ssc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tslpi_loader_remove(pdev);\n"
                "\tcancel_work_sync(&slpi_ldr_work);\n",
            ),
        ],
    )

    # [W4-6] drivers/soc/qcom/last_kmsg.c:
    # - pstore_console_show: free record->buf and record on every iteration
    #   (fixes massive slab leak up to ~1 MB on every /proc/last_kmsg read).
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/last_kmsg.c",
        "/* COS17_R2_LAST_KMSG_FIX */",
        "last_kmsg.c free pstore record->buf and record on each read iteration",
        [
            (
                "\t\trecord->size = psi->read(record);\n"
                "\t\tif (record->size <= 0) {\n"
                "\t\t\tkfree(record);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (record->type == type_id)\n"
                "\t\t\tseq_write(m, record->buf, record->size);\n"
                "\t}\n",
                "\t\trecord->size = psi->read(record);\n"
                "\t\tif (record->size <= 0) {\n"
                "\t\t\tkfree(record->buf); /* COS17_R2_LAST_KMSG_FIX */\n"
                "\t\t\tkfree(record);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (record->type == type_id)\n"
                "\t\t\tseq_write(m, record->buf, record->size);\n"
                "\t\tkfree(record->buf);\n"
                "\t\tkfree(record);\n"
                "\t}\n",
            ),
        ],
    )

    # [W4-7] drivers/soc/qcom/msm_glink_ssr.c:
    # - glink_ssr_init_notify: remove double of_node_put(node) before continue
    #   inside of_for_each_phandle() (macro already puts previous node on next step).
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/msm_glink_ssr.c",
        "/* COS17_R2_GLINK_SSR_FIX */",
        "msm_glink_ssr.c remove double of_node_put before continue in of_for_each_phandle",
        [
            (
                "\t\tif (ret < 0) {\n"
                '\t\t\tMSM_SSR_ERR(dev, "no qcom,glink-label for %s\\n",\n'
                "\t\t\t\t  nb->ssr_label);\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\tkfree(nb);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tnb->nb.notifier_call = glink_ssr_ssr_cb;\n"
                "\t\tnb->nb.priority = GLINK_SSR_PRIORITY;\n"
                "\t\tnb->ssr = ssr;\n"
                "\n"
                "\t\thandle = subsys_notif_register_notifier(nb->ssr_label, &nb->nb);\n"
                "\t\tif (IS_ERR_OR_NULL(handle)) {\n"
                '\t\t\tMSM_SSR_ERR(dev, "register fail for %s SSR notifier\\n",\n'
                "\t\t\t\t  nb->ssr_label);\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\tkfree(nb);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
                "\t\tif (ret < 0) { /* COS17_R2_GLINK_SSR_FIX */\n"
                '\t\t\tMSM_SSR_ERR(dev, "no qcom,glink-label for %s\\n",\n'
                "\t\t\t\t  nb->ssr_label);\n"
                "\t\t\tkfree(nb);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tnb->nb.notifier_call = glink_ssr_ssr_cb;\n"
                "\t\tnb->nb.priority = GLINK_SSR_PRIORITY;\n"
                "\t\tnb->ssr = ssr;\n"
                "\n"
                "\t\thandle = subsys_notif_register_notifier(nb->ssr_label, &nb->nb);\n"
                "\t\tif (IS_ERR_OR_NULL(handle)) {\n"
                '\t\t\tMSM_SSR_ERR(dev, "register fail for %s SSR notifier\\n",\n'
                "\t\t\t\t  nb->ssr_label);\n"
                "\t\t\tkfree(nb);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
        ],
    )

    # [W4-8] drivers/soc/qcom/smp2p.c:
    # - qcom_smp2p_probe & qcom_smp2p_restore: add missing of_node_put(node)
    #   and kfree(entry) on early error exits inside for_each_available_child_of_node.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/smp2p.c",
        "/* COS17_R2_SMP2P_FIX */",
        "smp2p.c fix of_node_put and entry slab leaks on error exits in probe/restore",
        [
            (
                "\tfor_each_available_child_of_node(pdev->dev.of_node, node) {\n"
                "\t\tentry = kzalloc(sizeof(*entry), GFP_KERNEL);\n"
                "\t\tif (!entry) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto unwind_interfaces;\n"
                "\t\t}\n"
                "\n"
                "\t\tentry->smp2p = smp2p;\n"
                "\t\tspin_lock_init(&entry->lock);\n"
                "\n"
                '\t\tret = of_property_read_string(node, "qcom,entry-name", &entry->name);\n'
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto unwind_interfaces;\n"
                "\n"
                '\t\tif (of_property_read_bool(node, "interrupt-controller")) {\n'
                "\t\t\tret = qcom_smp2p_inbound_entry(smp2p, entry, node);\n"
                "\t\t\tif (ret < 0)\n"
                "\t\t\t\tgoto unwind_interfaces;\n"
                "\n"
                "\t\t\tlist_add(&entry->node, &smp2p->inbound);\n"
                "\t\t} else  {\n"
                "\t\t\tret = qcom_smp2p_outbound_entry(smp2p, entry, node);\n"
                "\t\t\tif (ret < 0)\n"
                "\t\t\t\tgoto unwind_interfaces;\n"
                "\n"
                "\t\t\tlist_add(&entry->node, &smp2p->outbound);\n"
                "\t\t}\n"
                "\t}\n",
                "\tfor_each_available_child_of_node(pdev->dev.of_node, node) {\n"
                "\t\tentry = kzalloc(sizeof(*entry), GFP_KERNEL);\n"
                "\t\tif (!entry) { /* COS17_R2_SMP2P_FIX */\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto unwind_interfaces;\n"
                "\t\t}\n"
                "\n"
                "\t\tentry->smp2p = smp2p;\n"
                "\t\tspin_lock_init(&entry->lock);\n"
                "\n"
                '\t\tret = of_property_read_string(node, "qcom,entry-name", &entry->name);\n'
                "\t\tif (ret < 0) {\n"
                "\t\t\tkfree(entry);\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\tgoto unwind_interfaces;\n"
                "\t\t}\n"
                "\n"
                '\t\tif (of_property_read_bool(node, "interrupt-controller")) {\n'
                "\t\t\tret = qcom_smp2p_inbound_entry(smp2p, entry, node);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tkfree(entry);\n"
                "\t\t\t\tof_node_put(node);\n"
                "\t\t\t\tgoto unwind_interfaces;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tlist_add(&entry->node, &smp2p->inbound);\n"
                "\t\t} else  {\n"
                "\t\t\tret = qcom_smp2p_outbound_entry(smp2p, entry, node);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tkfree(entry);\n"
                "\t\t\t\tof_node_put(node);\n"
                "\t\t\t\tgoto unwind_interfaces;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tlist_add(&entry->node, &smp2p->outbound);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tfor_each_available_child_of_node(pdev->dev.of_node, node) {\n"
                "\t\tentry = kzalloc(sizeof(*entry), GFP_KERNEL);\n"
                "\t\tif (!entry) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto print_err;\n"
                "\t\t}\n"
                "\n"
                "\t\tentry->smp2p = smp2p;\n"
                "\t\tspin_lock_init(&entry->lock);\n"
                '\t\tret = of_property_read_string(node, "qcom,entry-name",\n'
                "\t\t\t\t\t\t\t\t&entry->name);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\tgoto rel_entry;\n"
                "\n"
                '\t\tif (!of_property_read_bool(node, "interrupt-controller")) {\n'
                "\t\t\tret = qcom_smp2p_outbound_entry(smp2p, entry, node);\n"
                "\t\t\tif (ret < 0)\n"
                "\t\t\t\tgoto rel_entry;\n",
                "\tfor_each_available_child_of_node(pdev->dev.of_node, node) {\n"
                "\t\tentry = kzalloc(sizeof(*entry), GFP_KERNEL);\n"
                "\t\tif (!entry) {\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto print_err;\n"
                "\t\t}\n"
                "\n"
                "\t\tentry->smp2p = smp2p;\n"
                "\t\tspin_lock_init(&entry->lock);\n"
                '\t\tret = of_property_read_string(node, "qcom,entry-name",\n'
                "\t\t\t\t\t\t\t\t&entry->name);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\tgoto rel_entry;\n"
                "\t\t}\n"
                "\n"
                '\t\tif (!of_property_read_bool(node, "interrupt-controller")) {\n'
                "\t\t\tret = qcom_smp2p_outbound_entry(smp2p, entry, node);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tof_node_put(node);\n"
                "\t\t\t\tgoto rel_entry;\n"
                "\t\t\t}\n",
            ),
        ],
    )

    # [W4-9] drivers/soc/qcom/qbt_handler.c:
    # - qbt_touch_report_event: validate ABS_MT_SLOT value within [0, MT_MAX_FINGERS)
    #   to prevent OOB indexing into current_events[].
    # - qbt_probe: only disable_irq(drvdata->fd_gpio.irq) when is_wuhb_connected.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/soc/qcom/qbt_handler.c",
        "/* COS17_R2_QBT_HANDLER_FIX */",
        "qbt_handler.c validate ABS_MT_SLOT bounds and guard disable_irq when WUHB disconnected",
        [
            (
                "\tswitch (code) {\n"
                "\tcase ABS_MT_SLOT:\n"
                "\t\tfd_touch->current_slot = value;\n",
                "\tswitch (code) {\n"
                "\tcase ABS_MT_SLOT:\n"
                "\t\tif (value < 0 || value >= MT_MAX_FINGERS) /* COS17_R2_QBT_HANDLER_FIX */\n"
                "\t\t\treturn;\n"
                "\t\tfd_touch->current_slot = value;\n",
            ),
            (
                "\tdrvdata->fd_gpio.irq_enabled = false;\n"
                "\tdisable_irq(drvdata->fd_gpio.irq);\n",
                "\tdrvdata->fd_gpio.irq_enabled = false;\n"
                "\tif (drvdata->is_wuhb_connected)\n"
                "\t\tdisable_irq(drvdata->fd_gpio.irq);\n",
            ),
        ],
    )

    # =========================================================================
    # 3. IPA & WLAN (techpack/dataipa, drivers/staging/qcacld-3.0)
    # =========================================================================

    # [W4-10] techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_intf.c:
    # - ipa3_query_intf_ext_props: force NUL termination of ext->name before strcmp.
    # - wlan_msg_process: kfree(entry->buff) before kfree(entry) on disconnect.
    # - ipa3_send_msg: invoke wlan_msg_process outside msg_lock to eliminate
    #   AB-BA mutex deadlock with ipa3_resend_wlan_msg (msg_wlan_client_lock -> msg_lock).
    # - ipa3_read: verify count >= needed before list_del/copy_to_user (fixes
    #   userspace buffer overwrite/size_t underflow) and release msg->buff on EFAULT.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_intf.c",
        "/* COS17_R2_IPA_INTF_FIX */",
        "ipa_intf.c fix AB-BA mutex deadlock, entry->buff leak, ipa3_read count underflow/EFAULT leak, and ext->name NUL",
        [
            (
                "\tif (ext == NULL) {\n"
                '\t\tIPAERR_RL("invalid param ext=%pK\\n", ext);\n'
                "\t\treturn result;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&ipa3_ctx->lock);\n",
                "\tif (ext == NULL) {\n"
                '\t\tIPAERR_RL("invalid param ext=%pK\\n", ext);\n'
                "\t\treturn result;\n"
                "\t}\n"
                "\text->name[IPA_RESOURCE_NAME_MAX - 1] = '\\0'; /* COS17_R2_IPA_INTF_FIX */\n"
                "\n"
                "\tmutex_lock(&ipa3_ctx->lock);\n",
            ),
            (
                '\t\t\t\t\t\tIPADBG("clean %d\\n", total);\n'
                "\t\t\t\t\t\tlist_del(&entry->link);\n"
                "\t\t\t\t\t\tkfree(entry);\n"
                "\t\t\t\t\t\tbreak;\n",
                '\t\t\t\t\t\tIPADBG("clean %d\\n", total);\n'
                "\t\t\t\t\t\tlist_del(&entry->link);\n"
                "\t\t\t\t\t\tkfree(entry->buff);\n"
                "\t\t\t\t\t\tkfree(entry);\n"
                "\t\t\t\t\t\tbreak;\n",
            ),
            (
                "\tmutex_lock(&ipa3_ctx->msg_lock);\n"
                "\tlist_add_tail(&msg->link, &ipa3_ctx->msg_list);\n"
                "\t/* support for softap client event cache */\n"
                "\tif (wlan_msg_process(meta, buff))\n"
                '\t\tIPAERR_RL("wlan_msg_process failed\\n");\n'
                "\n"
                "\t/* unlock only after process */\n"
                "\tmutex_unlock(&ipa3_ctx->msg_lock);\n",
                "\t/* support for softap client event cache (lock order: wlan -> msg) */\n"
                "\tif (wlan_msg_process(meta, buff))\n"
                '\t\tIPAERR_RL("wlan_msg_process failed\\n");\n'
                "\n"
                "\tmutex_lock(&ipa3_ctx->msg_lock);\n"
                "\tlist_add_tail(&msg->link, &ipa3_ctx->msg_list);\n"
                "\tmutex_unlock(&ipa3_ctx->msg_lock);\n",
            ),
            (
                "\t\tif (!list_empty(&ipa3_ctx->msg_list)) {\n"
                "\t\t\tmsg = list_first_entry(&ipa3_ctx->msg_list,\n"
                "\t\t\t\t\tstruct ipa3_push_msg, link);\n"
                "\t\t\tlist_del(&msg->link);\n"
                "\t\t}\n"
                "\n"
                '\t\tIPADBG_LOW("msg=%pK\\n", msg);\n'
                "\n"
                "\t\tif (msg) {\n"
                "\t\t\tlocked = 0;\n"
                "\t\t\tmutex_unlock(&ipa3_ctx->msg_lock);\n"
                "\t\t\tif (copy_to_user(buf, &msg->meta,\n"
                "\t\t\t\t\t  sizeof(struct ipa_msg_meta))) {\n"
                "\t\t\t\tret = -EFAULT;\n"
                "\t\t\t\tkfree(msg);\n"
                "\t\t\t\tmsg = NULL;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tbuf += sizeof(struct ipa_msg_meta);\n"
                "\t\t\tcount -= sizeof(struct ipa_msg_meta);\n"
                "\t\t\tif (msg->buff) {\n"
                "\t\t\t\tif (copy_to_user(buf, msg->buff,\n"
                "\t\t\t\t\t\t  msg->meta.msg_len)) {\n"
                "\t\t\t\t\tret = -EFAULT;\n"
                "\t\t\t\t\tkfree(msg);\n"
                "\t\t\t\t\tmsg = NULL;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tbuf += msg->meta.msg_len;\n"
                "\t\t\t\tcount -= msg->meta.msg_len;\n"
                "\t\t\t\tmsg->callback(msg->buff, msg->meta.msg_len,\n"
                "\t\t\t\t\t       msg->meta.msg_type);\n"
                "\t\t\t}\n",
                "\t\tif (!list_empty(&ipa3_ctx->msg_list)) {\n"
                "\t\t\tsize_t needed;\n"
                "\n"
                "\t\t\tmsg = list_first_entry(&ipa3_ctx->msg_list,\n"
                "\t\t\t\t\tstruct ipa3_push_msg, link);\n"
                "\t\t\tneeded = sizeof(struct ipa_msg_meta) +\n"
                "\t\t\t\t(msg->buff ? msg->meta.msg_len : 0);\n"
                "\t\t\tif (count < needed) {\n"
                "\t\t\t\tmsg = NULL;\n"
                "\t\t\t\tret = -EMSGSIZE;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tlist_del(&msg->link);\n"
                "\t\t}\n"
                "\n"
                '\t\tIPADBG_LOW("msg=%pK\\n", msg);\n'
                "\n"
                "\t\tif (msg) {\n"
                "\t\t\tlocked = 0;\n"
                "\t\t\tmutex_unlock(&ipa3_ctx->msg_lock);\n"
                "\t\t\tif (copy_to_user(buf, &msg->meta,\n"
                "\t\t\t\t\t  sizeof(struct ipa_msg_meta))) {\n"
                "\t\t\t\tret = -EFAULT;\n"
                "\t\t\t\tif (msg->buff && msg->callback)\n"
                "\t\t\t\t\tmsg->callback(msg->buff,\n"
                "\t\t\t\t\t\tmsg->meta.msg_len,\n"
                "\t\t\t\t\t\tmsg->meta.msg_type);\n"
                "\t\t\t\tkfree(msg);\n"
                "\t\t\t\tmsg = NULL;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tbuf += sizeof(struct ipa_msg_meta);\n"
                "\t\t\tcount -= sizeof(struct ipa_msg_meta);\n"
                "\t\t\tif (msg->buff) {\n"
                "\t\t\t\tif (copy_to_user(buf, msg->buff,\n"
                "\t\t\t\t\t\t  msg->meta.msg_len)) {\n"
                "\t\t\t\t\tret = -EFAULT;\n"
                "\t\t\t\t\tif (msg->callback)\n"
                "\t\t\t\t\t\tmsg->callback(msg->buff,\n"
                "\t\t\t\t\t\t\tmsg->meta.msg_len,\n"
                "\t\t\t\t\t\t\tmsg->meta.msg_type);\n"
                "\t\t\t\t\tkfree(msg);\n"
                "\t\t\t\t\tmsg = NULL;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tbuf += msg->meta.msg_len;\n"
                "\t\t\t\tcount -= msg->meta.msg_len;\n"
                "\t\t\t\tif (msg->callback)\n"
                "\t\t\t\t\tmsg->callback(msg->buff, msg->meta.msg_len,\n"
                "\t\t\t\t\t\t       msg->meta.msg_type);\n"
                "\t\t\t}\n",
            ),
        ],
    )

    # [W4-11] drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_main.c:
    # - wlan_hdd_state_ctrl_param_write: validate count > 0 and bound copy_from_user
    #   to min(count, sizeof(buf) - 1) into zero-initialized buf[4].
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/qcacld-3.0/core/hdd/src/wlan_hdd_main.c",
        "/* COS17_R2_WLAN_HDD_CTRL_FIX */",
        "wlan_hdd_main.c bound copy_from_user by count into NUL-terminated buffer",
        [
            (
                "\tchar buf[3];\n"
                '\tstatic const char wlan_off_str[] = "OFF";\n'
                '\tstatic const char wlan_on_str[] = "ON";\n'
                "\tint ret;\n"
                "\tunsigned long rc;\n"
                "\tstruct hdd_context *hdd_ctx;\n"
                "\tbool turning_on = false;\n"
                "\n"
                "\tif (copy_from_user(buf, user_buf, 3)) {\n"
                '\t\tpr_err("Failed to read buffer\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tchar buf[4] = {0}; /* COS17_R2_WLAN_HDD_CTRL_FIX */\n"
                '\tstatic const char wlan_off_str[] = "OFF";\n'
                '\tstatic const char wlan_on_str[] = "ON";\n'
                "\tint ret;\n"
                "\tunsigned long rc;\n"
                "\tstruct hdd_context *hdd_ctx;\n"
                "\tbool turning_on = false;\n"
                "\tsize_t len;\n"
                "\n"
                "\tif (!count)\n"
                "\t\treturn -EINVAL;\n"
                "\tlen = min_t(size_t, count, sizeof(buf) - 1);\n"
                "\tif (copy_from_user(buf, user_buf, len)) {\n"
                '\t\tpr_err("Failed to read buffer\\n");\n'
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 4. UFS STORAGE & USB GADGET (drivers/scsi/ufs/, drivers/usb/gadget/function/)
    # =========================================================================

    # [W4-12] drivers/scsi/ufs/ufs-qcom.c:
    # - ufs_qcom_setup_qos: fix OOB qcg->qos_req kfree, qcg[0] leak, and
    #   active dev_pm_qos_request UAF when add_group_qos or workqueue alloc fails.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/scsi/ufs/ufs-qcom.c",
        "/* COS17_R2_UFS_QOS_FIX */",
        "ufs-qcom.c fix OOB kfree, qcg[0] leak, and active PM QoS UAF in ufs_qcom_setup_qos",
        [
            (
                "\t\tif (!qcg->qos_req) {\n"
                "\t\t\terr = -ENOMEM;\n"
                "\t\t\tif (!i)\n"
                "\t\t\t\treturn err;\n"
                "\t\t\tgoto free_mem;\n"
                "\t\t}\n"
                '\t\tdev_dbg(dev, "%s: qcg: 0x%08x | mask: 0x%08x | mask-wt: %d | qos_req: 0x%08x\\n",\n'
                "\t\t\t__func__, qcg, qcg->mask, cpumask_weight(&qcg->mask),\n"
                "\t\t\tqcg->qos_req);\n"
                "\t\terr = add_group_qos(qcg, S32_MAX);\n"
                "\t\tif (err < 0) {\n"
                '\t\t\tdev_err(dev, "Fail (%d) add qos-req: grp-%d\\n",\n'
                "\t\t\t\terr, i);\n"
                "\t\t\tif (!i) {\n"
                "\t\t\t\tkfree(qcg->qos_req);\n"
                "\t\t\t\treturn err;\n"
                "\t\t\t}\n"
                "\t\t\tgoto free_mem;\n"
                "\t\t}\n"
                "\t\tINIT_WORK(&qcg->vwork, ufs_qcom_vote_work);\n"
                "\t}\n"
                '\tqr->workq = create_singlethread_workqueue("qc_ufs_qos_swq");\n'
                "\tif (qr->workq)\n"
                "\t\treturn 0;\n"
                "\terr = -1;\n"
                "free_mem:\n"
                "\twhile (i--) {\n"
                "\t\tkfree(qcg->qos_req);\n"
                "\t\tqcg--;\n"
                "\t}\n"
                "\treturn err;\n",
                "\t\tif (!qcg->qos_req) { /* COS17_R2_UFS_QOS_FIX */\n"
                "\t\t\terr = -ENOMEM;\n"
                "\t\t\tgoto free_mem;\n"
                "\t\t}\n"
                '\t\tdev_dbg(dev, "%s: qcg: 0x%08x | mask: 0x%08x | mask-wt: %d | qos_req: 0x%08x\\n",\n'
                "\t\t\t__func__, qcg, qcg->mask, cpumask_weight(&qcg->mask),\n"
                "\t\t\tqcg->qos_req);\n"
                "\t\terr = add_group_qos(qcg, S32_MAX);\n"
                "\t\tif (err < 0) {\n"
                '\t\t\tdev_err(dev, "Fail (%d) add qos-req: grp-%d\\n",\n'
                "\t\t\t\terr, i);\n"
                "\t\t\tremove_group_qos(qcg);\n"
                "\t\t\tkfree(qcg->qos_req);\n"
                "\t\t\tqcg->qos_req = NULL;\n"
                "\t\t\tgoto free_mem;\n"
                "\t\t}\n"
                "\t\tINIT_WORK(&qcg->vwork, ufs_qcom_vote_work);\n"
                "\t}\n"
                '\tqr->workq = create_singlethread_workqueue("qc_ufs_qos_swq");\n'
                "\tif (qr->workq)\n"
                "\t\treturn 0;\n"
                "\terr = -ENOMEM;\n"
                "free_mem:\n"
                "\twhile (--i >= 0) {\n"
                "\t\tqcg = &qr->qcg[i];\n"
                "\t\tremove_group_qos(qcg);\n"
                "\t\tkfree(qcg->qos_req);\n"
                "\t\tqcg->qos_req = NULL;\n"
                "\t}\n"
                "\treturn err;\n",
            ),
        ],
    )

    # [W4-13] drivers/usb/gadget/function/f_fs.c:
    # - FUNCTIONFS_ENDPOINT_DESC: fall back across lower speeds and check !desc
    #   before memcpy (upstream Linux NULL-deref fix).
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_fs.c",
        "/* COS17_R2_FFS_DESC_FIX */",
        "f_fs.c add descriptor fallback and NULL check before memcpy in FUNCTIONFS_ENDPOINT_DESC",
        [
            (
                "\t\tdesc = epfile->ep->descs[desc_idx];\n"
                "\t\tmemcpy(&desc1, desc, desc->bLength);\n",
                "\t\tdesc = epfile->ep->descs[desc_idx]; /* COS17_R2_FFS_DESC_FIX */\n"
                "\t\twhile (!desc && desc_idx > 0)\n"
                "\t\t\tdesc = epfile->ep->descs[--desc_idx];\n"
                "\t\tif (!desc) {\n"
                "\t\t\tret = -ENODEV;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tmemcpy(&desc1, desc, desc->bLength);\n",
            ),
        ],
    )

    # [W4-14] drivers/usb/gadget/function/f_gsi.c:
    # - Return -EFAULT on copy_from_user failure.
    # - Propagate negative status on rndis_register, rndis_set_param_vendor,
    #   and interrupted wait_event_interruptible_timeout (-ERESTARTSYS), and
    #   clear f->os_desc_table after kfree on dereg_rndis.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_gsi.c",
        "/* COS17_R2_FGSI_FIX */",
        "f_gsi.c fix copy_from_user -EFAULT, missing error status propagation, wait interruption, and dangling os_desc_table",
        [
            (
                "\tret = copy_from_user(cpkt->buf, buf, count);\n"
                "\tif (ret) {\n"
                '\t\tlog_event_err("copy_from_user failed err:%d", ret);\n'
                "\t\tgsi_ctrl_pkt_free(cpkt);\n"
                "\t\treturn ret;\n"
                "\t}\n",
                "\tret = copy_from_user(cpkt->buf, buf, count);\n"
                "\tif (ret) { /* COS17_R2_FGSI_FIX */\n"
                '\t\tlog_event_err("copy_from_user failed err:%d", ret);\n'
                "\t\tgsi_ctrl_pkt_free(cpkt);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\t\tparams = rndis_register(gsi_rndis_response_available, gsi);\n"
                "\t\tif (IS_ERR(params))\n"
                "\t\t\tgoto fail;\n",
                "\t\tparams = rndis_register(gsi_rndis_response_available, gsi);\n"
                "\t\tif (IS_ERR(params)) {\n"
                "\t\t\tstatus = PTR_ERR(params);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (gsi->manufacturer && gsi->vendorID &&\n"
                "\t\t\trndis_set_param_vendor(gsi->params, gsi->vendorID,\n"
                "\t\t\t\tgsi->manufacturer))\n"
                "\t\t\tgoto dereg_rndis;\n",
                "\t\tif (gsi->manufacturer && gsi->vendorID &&\n"
                "\t\t\trndis_set_param_vendor(gsi->params, gsi->vendorID,\n"
                "\t\t\t\tgsi->manufacturer)) {\n"
                "\t\t\tstatus = -EINVAL;\n"
                "\t\t\tgoto dereg_rndis;\n"
                "\t\t}\n",
            ),
            (
                "\t\tstatus = wait_event_interruptible_timeout(\n"
                "\t\t\tgsi->d_port.wait_for_ipa_ready, gsi->d_port.ipa_ready,\n"
                "\t\t\tmsecs_to_jiffies(GSI_IPA_READY_TIMEOUT));\n"
                "\t\tif (!status) {\n"
                '\t\t\tlog_event_err("%s: ipa ready timeout", __func__);\n'
                "\t\t\tstatus = -ETIMEDOUT;\n"
                "\t\t\tgoto dereg_rndis;\n"
                "\t\t}\n",
                "\t\tstatus = wait_event_interruptible_timeout(\n"
                "\t\t\tgsi->d_port.wait_for_ipa_ready, gsi->d_port.ipa_ready,\n"
                "\t\t\tmsecs_to_jiffies(GSI_IPA_READY_TIMEOUT));\n"
                "\t\tif (status <= 0) {\n"
                '\t\t\tlog_event_err("%s: ipa ready wait failed %d", __func__, status);\n'
                "\t\t\tif (!status)\n"
                "\t\t\t\tstatus = -ETIMEDOUT;\n"
                "\t\t\tgoto dereg_rndis;\n"
                "\t\t}\n",
            ),
            (
                "dereg_rndis:\n"
                "\trndis_deregister(gsi->params);\n"
                "\tkfree(f->os_desc_table);\n"
                "fail:\n",
                "dereg_rndis:\n"
                "\trndis_deregister(gsi->params);\n"
                "\tkfree(f->os_desc_table);\n"
                "\tf->os_desc_table = NULL;\n"
                "fail:\n",
            ),
        ],
    )

    # [W4-15] drivers/usb/gadget/function/f_qdss.c:
    # - qdss_cleanup: hold channel_lock across list traversal and destroy_workqueue()
    #   OUTSIDE spinlock (fixes sleeping-in-atomic bug).
    # - enable_debug_inface_store: zero-init stats and fix && -> || logic bug.
    # - usb_qdss_free_inst: unlink usb_qdss from usb_qdss_ch_list, destroy wq,
    #   and free opts->channel_name (fixes dangling list UAF + leaks).
    # - usb_qdss_set_inst_name: free & clear opts->channel_name on alloc failure.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_qdss.c",
        "/* COS17_R2_FQDSS_FIX */",
        "f_qdss.c fix sleeping-in-atomic destroy_workqueue, configfs store logic, and usb_qdss_free_inst list UAF/leaks",
        [
            (
                "static void qdss_cleanup(void)\n"
                "{\n"
                "\tstruct f_qdss *qdss;\n"
                "\tstruct list_head *act, *tmp;\n"
                "\tstruct usb_qdss_ch *_ch;\n"
                "\tunsigned long flags;\n"
                "\n"
                '\tqdss_log("cleaning up channel resources.\\n");\n'
                "\n"
                "\tlist_for_each_safe(act, tmp, &usb_qdss_ch_list) {\n"
                "\t\t_ch = list_entry(act, struct usb_qdss_ch, list);\n"
                "\t\tqdss = container_of(_ch, struct f_qdss, ch);\n"
                "\t\tspin_lock_irqsave(&channel_lock, flags);\n"
                "\t\tdestroy_workqueue(qdss->wq);\n"
                "\t\tif (!_ch->priv) {\n"
                "\t\t\tlist_del(&_ch->list);\n"
                "\t\t\tkfree(qdss);\n"
                "\t\t}\n"
                "\t\tspin_unlock_irqrestore(&channel_lock, flags);\n"
                "\t}\n"
                "}\n",
                "static void qdss_cleanup(void)\n"
                "{\n"
                "\tstruct f_qdss *qdss;\n"
                "\tstruct list_head *act, *tmp;\n"
                "\tstruct usb_qdss_ch *_ch;\n"
                "\tunsigned long flags;\n"
                "\tLIST_HEAD(free_list); /* COS17_R2_FQDSS_FIX */\n"
                "\n"
                '\tqdss_log("cleaning up channel resources.\\n");\n'
                "\n"
                "\tspin_lock_irqsave(&channel_lock, flags);\n"
                "\tlist_for_each_safe(act, tmp, &usb_qdss_ch_list) {\n"
                "\t\tstruct workqueue_struct *wq;\n"
                "\n"
                "\t\t_ch = list_entry(act, struct usb_qdss_ch, list);\n"
                "\t\tqdss = container_of(_ch, struct f_qdss, ch);\n"
                "\t\tif (!_ch->priv) {\n"
                "\t\t\tlist_move_tail(&_ch->list, &free_list);\n"
                "\t\t} else if (qdss->wq) {\n"
                "\t\t\twq = qdss->wq;\n"
                "\t\t\tqdss->wq = NULL;\n"
                "\t\t\tspin_unlock_irqrestore(&channel_lock, flags);\n"
                "\t\t\tdestroy_workqueue(wq);\n"
                "\t\t\tspin_lock_irqsave(&channel_lock, flags);\n"
                "\t\t\tact = &usb_qdss_ch_list;\n"
                "\t\t\ttmp = act->next;\n"
                "\t\t}\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&channel_lock, flags);\n"
                "\n"
                "\tlist_for_each_safe(act, tmp, &free_list) {\n"
                "\t\t_ch = list_entry(act, struct usb_qdss_ch, list);\n"
                "\t\tqdss = container_of(_ch, struct f_qdss, ch);\n"
                "\t\tlist_del_init(&_ch->list);\n"
                "\t\tif (qdss->wq) {\n"
                "\t\t\tdestroy_workqueue(qdss->wq);\n"
                "\t\t\tqdss->wq = NULL;\n"
                "\t\t}\n"
                "\t\tkfree(qdss);\n"
                "\t}\n"
                "}\n",
            ),
            (
                "\tu8 stats;\n"
                "\n"
                "\tif (page == NULL) {\n"
                '\t\tpr_err("Invalid buffer\\n");\n'
                "\t\treturn len;\n"
                "\t}\n"
                "\n"
                "\tif (kstrtou8(page, 0, &stats) != 0 && !(stats == 0 || stats == 1)) {\n",
                "\tu8 stats = 0;\n"
                "\n"
                "\tif (page == NULL) {\n"
                '\t\tpr_err("Invalid buffer\\n");\n'
                "\t\treturn len;\n"
                "\t}\n"
                "\n"
                "\tif (kstrtou8(page, 0, &stats) != 0 || !(stats == 0 || stats == 1)) {\n",
            ),
            (
                "static void usb_qdss_free_inst(struct usb_function_instance *fi)\n"
                "{\n"
                "\tstruct usb_qdss_opts *opts;\n"
                "\n"
                "\topts = container_of(fi, struct usb_qdss_opts, func_inst);\n"
                "\tkfree(opts->usb_qdss);\n"
                "\tkfree(opts);\n"
                "}\n",
                "static void usb_qdss_free_inst(struct usb_function_instance *fi)\n"
                "{\n"
                "\tstruct usb_qdss_opts *opts;\n"
                "\tunsigned long flags;\n"
                "\n"
                "\topts = container_of(fi, struct usb_qdss_opts, func_inst);\n"
                "\tif (opts->usb_qdss) {\n"
                "\t\tspin_lock_irqsave(&channel_lock, flags);\n"
                "\t\tlist_del_init(&opts->usb_qdss->ch.list);\n"
                "\t\tspin_unlock_irqrestore(&channel_lock, flags);\n"
                "\t\tif (opts->usb_qdss->wq) {\n"
                "\t\t\tdestroy_workqueue(opts->usb_qdss->wq);\n"
                "\t\t\topts->usb_qdss->wq = NULL;\n"
                "\t\t}\n"
                "\t\tkfree(opts->usb_qdss);\n"
                "\t\topts->usb_qdss = NULL;\n"
                "\t}\n"
                "\tkfree(opts->channel_name);\n"
                "\topts->channel_name = NULL;\n"
                "\tkfree(opts);\n"
                "}\n",
            ),
            (
                "\tusb_qdss = alloc_usb_qdss(opts->channel_name);\n"
                "\tif (IS_ERR(usb_qdss)) {\n"
                '\t\tpr_err("Failed to create usb_qdss port(%s)\\n",\n'
                "\t\t\t\topts->channel_name);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\tusb_qdss = alloc_usb_qdss(opts->channel_name);\n"
                "\tif (IS_ERR(usb_qdss)) {\n"
                '\t\tpr_err("Failed to create usb_qdss port(%s)\\n",\n'
                "\t\t\t\topts->channel_name);\n"
                "\t\tkfree(opts->channel_name);\n"
                "\t\topts->channel_name = NULL;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
            ),
        ],
    )

    # [W4-16] drivers/usb/gadget/function/f_hid.c:
    # - hidg_alloc: release initialized device via put_device(&hidg->dev) when
    #   dev_set_name() fails so hidg is not leaked.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/usb/gadget/function/f_hid.c",
        "/* COS17_R2_FHID_FIX */",
        "f_hid.c call put_device(&hidg->dev) on dev_set_name failure",
        [
            (
                '\tret = dev_set_name(&hidg->dev, "hidg%d", opts->minor);\n'
                "\tif (ret) {\n"
                "\t\t--opts->refcnt;\n"
                "\t\tmutex_unlock(&opts->lock);\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\t}\n",
                '\tret = dev_set_name(&hidg->dev, "hidg%d", opts->minor);\n'
                "\tif (ret) { /* COS17_R2_FHID_FIX */\n"
                "\t\t--opts->refcnt;\n"
                "\t\tmutex_unlock(&opts->lock);\n"
                "\t\tput_device(&hidg->dev);\n"
                "\t\treturn ERR_PTR(ret);\n"
                "\t}\n",
            ),
        ],
    )
