"""Round 2 deep semantic kernel audit patches — Wave 3 (Camera, GPU, Audio, Video)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 2 Wave 3 multimedia and GPU fixes."""
    # =========================================================================
    # 1. CAMERA (techpack/camera/drivers/)
    # =========================================================================

    # [CAM-1 & CAM-2] cam_smmu_api.c:
    # - Take an independent dma_buf ref in cam_smmu_reserve_sec_heap so err_put
    #   and cam_smmu_release_sec_heap don't double-put caller cam_mem_mgr's ref.
    # - Unmap partial/mismatched IOMMU mappings on iommu_map_sg failure in
    #   cam_smmu_reserve_sec_heap and cam_smmu_alloc_scratch_buffer_add_to_list.
    # - Fix PTR_ERR(NULL)==0 silent success on IS_ERR_OR_NULL checks, missing
    #   rc=-EINVAL when !domain, and wrong err_unmap_sg label (should be
    #   err_alloc) when !table->sgl in cam_smmu_map_buffer_validate.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_smmu/cam_smmu_api.c",
        "/* COS17_R2_CAM_SMMU_FIX */",
        "cam_smmu_api.c fix sec_heap double dma_buf_put, partial iommu_unmap, PTR_ERR(NULL)==0, and err_alloc unwind",
        [
            (
                "\tif (IS_ERR_OR_NULL(buf)) {\n"
                "\t\trc = PTR_ERR(buf);\n"
                "\t\tCAM_ERR(CAM_SMMU,\n"
                '\t\t\t"Error: dma get buf failed. rc = %d", rc);\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tsecheap_buf = &iommu_cb_set.cb_info[idx].secheap_buf;\n"
                "\tsecheap_buf->buf = buf;\n"
                "\tsecheap_buf->attach = dma_buf_attach(secheap_buf->buf,\n"
                "\t\tiommu_cb_set.cb_info[idx].dev);\n"
                "\tif (IS_ERR_OR_NULL(secheap_buf->attach)) {\n"
                "\t\trc = PTR_ERR(secheap_buf->attach);\n"
                '\t\tCAM_ERR(CAM_SMMU, "Error: dma buf attach failed");\n'
                "\t\tgoto err_put;\n"
                "\t}\n"
                "\n"
                "\tsecheap_buf->table = dma_buf_map_attachment(secheap_buf->attach,\n"
                "\t\tDMA_BIDIRECTIONAL);\n"
                "\tif (IS_ERR_OR_NULL(secheap_buf->table)) {\n"
                "\t\trc = PTR_ERR(secheap_buf->table);\n"
                '\t\tCAM_ERR(CAM_SMMU, "Error: dma buf map attachment failed");\n'
                "\t\tgoto err_detach;\n"
                "\t}\n"
                "\n"
                "\tsec_heap_iova = iommu_cb_set.cb_info[idx].secheap_info.iova_start;\n"
                "\tsec_heap_iova_len = iommu_cb_set.cb_info[idx].secheap_info.iova_len;\n"
                "\n"
                "\tprot = IOMMU_READ | IOMMU_WRITE;\n"
                "\tif (iommu_cb_set.force_cache_allocs)\n"
                "\t\tprot |= IOMMU_CACHE;\n"
                "\n"
                "\tsize = iommu_map_sg(iommu_cb_set.cb_info[idx].domain,\n"
                "\t\tsec_heap_iova,\n"
                "\t\tsecheap_buf->table->sgl,\n"
                "\t\tsecheap_buf->table->nents,\n"
                "\t\tprot);\n"
                "\tif (size != sec_heap_iova_len) { /* COS17_CAM_SMMU_MAP_SG_FIX */\n"
                '\t\tCAM_ERR(CAM_SMMU, "IOMMU mapping failed");\n'
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto err_unmap_sg;\n"
                "\t}\n",
                "\tif (IS_ERR_OR_NULL(buf)) { /* COS17_R2_CAM_SMMU_FIX */\n"
                "\t\trc = buf ? PTR_ERR(buf) : -EINVAL;\n"
                "\t\tCAM_ERR(CAM_SMMU,\n"
                '\t\t\t"Error: dma get buf failed. rc = %d", rc);\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tget_dma_buf(buf);\n"
                "\tsecheap_buf = &iommu_cb_set.cb_info[idx].secheap_buf;\n"
                "\tsecheap_buf->buf = buf;\n"
                "\tsecheap_buf->attach = dma_buf_attach(secheap_buf->buf,\n"
                "\t\tiommu_cb_set.cb_info[idx].dev);\n"
                "\tif (IS_ERR_OR_NULL(secheap_buf->attach)) {\n"
                "\t\trc = secheap_buf->attach ? PTR_ERR(secheap_buf->attach) : -ENOMEM;\n"
                '\t\tCAM_ERR(CAM_SMMU, "Error: dma buf attach failed");\n'
                "\t\tgoto err_put;\n"
                "\t}\n"
                "\n"
                "\tsecheap_buf->table = dma_buf_map_attachment(secheap_buf->attach,\n"
                "\t\tDMA_BIDIRECTIONAL);\n"
                "\tif (IS_ERR_OR_NULL(secheap_buf->table)) {\n"
                "\t\trc = secheap_buf->table ? PTR_ERR(secheap_buf->table) : -ENOMEM;\n"
                '\t\tCAM_ERR(CAM_SMMU, "Error: dma buf map attachment failed");\n'
                "\t\tgoto err_detach;\n"
                "\t}\n"
                "\n"
                "\tsec_heap_iova = iommu_cb_set.cb_info[idx].secheap_info.iova_start;\n"
                "\tsec_heap_iova_len = iommu_cb_set.cb_info[idx].secheap_info.iova_len;\n"
                "\n"
                "\tprot = IOMMU_READ | IOMMU_WRITE;\n"
                "\tif (iommu_cb_set.force_cache_allocs)\n"
                "\t\tprot |= IOMMU_CACHE;\n"
                "\n"
                "\tsize = iommu_map_sg(iommu_cb_set.cb_info[idx].domain,\n"
                "\t\tsec_heap_iova,\n"
                "\t\tsecheap_buf->table->sgl,\n"
                "\t\tsecheap_buf->table->nents,\n"
                "\t\tprot);\n"
                "\tif (size != sec_heap_iova_len) { /* COS17_CAM_SMMU_MAP_SG_FIX */\n"
                '\t\tCAM_ERR(CAM_SMMU, "IOMMU mapping failed");\n'
                "\t\tif (size && !IS_ERR_VALUE(size))\n"
                "\t\t\tiommu_unmap(iommu_cb_set.cb_info[idx].domain,\n"
                "\t\t\t\tsec_heap_iova, size);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto err_unmap_sg;\n"
                "\t}\n",
            ),
            (
                "\tif (IS_ERR_OR_NULL(buf)) {\n"
                "\t\trc = PTR_ERR(buf);\n"
                "\t\tCAM_ERR(CAM_SMMU,\n"
                '\t\t\t"Error: dma get buf failed. rc = %d", rc);\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tif (!mapping_info) {\n"
                "\t\trc = -EINVAL;\n"
                '\t\tCAM_ERR(CAM_SMMU, "Error: mapping_info is invalid");\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tif (iommu_cb_set.map_profile_enable)\n"
                "\t\tCAM_GET_TIMESTAMP(ts1);\n"
                "\n"
                "\tattach = dma_buf_attach(buf, iommu_cb_set.cb_info[idx].dev);\n"
                "\tif (IS_ERR_OR_NULL(attach)) {\n"
                "\t\trc = PTR_ERR(attach);\n"
                '\t\tCAM_ERR(CAM_SMMU, "Error: dma buf attach failed");\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tif (region_id == CAM_SMMU_REGION_SHARED) {\n"
                "\t\ttable = dma_buf_map_attachment(attach, dma_dir);\n"
                "\t\tif (IS_ERR_OR_NULL(table)) {\n"
                "\t\t\trc = PTR_ERR(table);\n"
                '\t\t\tCAM_ERR(CAM_SMMU, "Error: dma map attachment failed");\n'
                "\t\t\tgoto err_detach;\n"
                "\t\t}\n"
                "\n"
                "\t\tdomain = iommu_cb_set.cb_info[idx].domain;\n"
                "\t\tif (!domain) {\n"
                '\t\t\tCAM_ERR(CAM_SMMU, "CB has no domain set");\n'
                "\t\t\tgoto err_unmap_sg;\n"
                "\t\t}\n",
                "\tif (IS_ERR_OR_NULL(buf)) {\n"
                "\t\trc = buf ? PTR_ERR(buf) : -EINVAL;\n"
                "\t\tCAM_ERR(CAM_SMMU,\n"
                '\t\t\t"Error: dma get buf failed. rc = %d", rc);\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tif (!mapping_info) {\n"
                "\t\trc = -EINVAL;\n"
                '\t\tCAM_ERR(CAM_SMMU, "Error: mapping_info is invalid");\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tif (iommu_cb_set.map_profile_enable)\n"
                "\t\tCAM_GET_TIMESTAMP(ts1);\n"
                "\n"
                "\tattach = dma_buf_attach(buf, iommu_cb_set.cb_info[idx].dev);\n"
                "\tif (IS_ERR_OR_NULL(attach)) {\n"
                "\t\trc = attach ? PTR_ERR(attach) : -ENOMEM;\n"
                '\t\tCAM_ERR(CAM_SMMU, "Error: dma buf attach failed");\n'
                "\t\tgoto err_out;\n"
                "\t}\n"
                "\n"
                "\tif (region_id == CAM_SMMU_REGION_SHARED) {\n"
                "\t\ttable = dma_buf_map_attachment(attach, dma_dir);\n"
                "\t\tif (IS_ERR_OR_NULL(table)) {\n"
                "\t\t\trc = table ? PTR_ERR(table) : -ENOMEM;\n"
                '\t\t\tCAM_ERR(CAM_SMMU, "Error: dma map attachment failed");\n'
                "\t\t\tgoto err_detach;\n"
                "\t\t}\n"
                "\n"
                "\t\tdomain = iommu_cb_set.cb_info[idx].domain;\n"
                "\t\tif (!domain) {\n"
                '\t\t\tCAM_ERR(CAM_SMMU, "CB has no domain set");\n'
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto err_unmap_sg;\n"
                "\t\t}\n",
            ),
            (
                "\t\ttable = dma_buf_map_attachment(attach, dma_dir);\n"
                "\t\tif (IS_ERR_OR_NULL(table)) {\n"
                "\t\t\trc = PTR_ERR(table);\n"
                "\t\t\tCAM_ERR(CAM_SMMU,\n"
                '\t\t\t\t"Error: dma map attachment failed, size=%zu",\n'
                "\t\t\t\tbuf->size);\n"
                "\t\t\tgoto err_detach;\n"
                "\t\t}\n",
                "\t\ttable = dma_buf_map_attachment(attach, dma_dir);\n"
                "\t\tif (IS_ERR_OR_NULL(table)) {\n"
                "\t\t\trc = table ? PTR_ERR(table) : -ENOMEM;\n"
                "\t\t\tCAM_ERR(CAM_SMMU,\n"
                '\t\t\t\t"Error: dma map attachment failed, size=%zu",\n'
                "\t\t\t\tbuf->size);\n"
                "\t\t\tgoto err_detach;\n"
                "\t\t}\n",
            ),
            (
                "\t} else {\n"
                "\t\trc = -EINVAL;\n"
                '\t\tCAM_ERR(CAM_SMMU, "Error: table sgl is null");\n'
                "\t\tgoto err_unmap_sg;\n"
                "\t}\n",
                "\t} else {\n"
                "\t\trc = -EINVAL;\n"
                '\t\tCAM_ERR(CAM_SMMU, "Error: table sgl is null");\n'
                "\t\tgoto err_alloc;\n"
                "\t}\n",
            ),
            (
                "\tif (iommu_map_sg(domain,\n"
                "\t\tiova,\n"
                "\t\ttable->sgl,\n"
                "\t\ttable->nents,\n"
                "\t\tiommu_dir) != virt_len) {\n"
                '\t\tCAM_ERR(CAM_SMMU, "iommu_map_sg() failed");\n'
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto err_scratch_va;\n"
                "\t}\n",
                "\t{\n"
                "\t\tsize_t mapped = iommu_map_sg(domain, iova, table->sgl,\n"
                "\t\t\ttable->nents, iommu_dir);\n"
                "\t\tif (mapped != virt_len) {\n"
                '\t\t\tCAM_ERR(CAM_SMMU, "iommu_map_sg() failed");\n'
                "\t\t\tif (mapped && !IS_ERR_VALUE(mapped))\n"
                "\t\t\t\tiommu_unmap(domain, iova, mapped);\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto err_scratch_va;\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # [CAM-3 & CAM-4] cam_mem_mgr.c:
    # - Initialize q_lock and ref_lock once in cam_mem_mgr_init() and destroy
    #   them only in cam_mem_mgr_deinit(), preventing uninitialized-mutex lock
    #   and concurrent slot-reuse mutex_init/mutex_destroy UAF.
    # - Move active & buf_handle checks inside ref_lock/q_lock in get_io_buf,
    #   get_cpu_buf, put_cpu_buf, and release.
    # - Keep consistent lock ordering ref_lock -> m_lock -> q_lock in put_slot.
    # - Fix dma_buf refcount leak on dma_buf_fd failure in get_dma_buf_fd,
    #   wrong CAM_SMMU_REGION_IO rollback in map_hw_va, and leaked SMMU map on
    #   map_kernel_fail in alloc_and_map.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_req_mgr/cam_mem_mgr.c",
        "/* COS17_R2_CAM_MEM_MGR_FIX */",
        "cam_mem_mgr.c fix mutex lifecycle/races, dma_buf_fd ref leak, and SMMU rollback leaks",
        [
            (
                "\tfor (i = 1; i < CAM_MEM_BUFQ_MAX; i++) {\n"
                "\t\ttbl.bufq[i].fd = -1;\n"
                "\t\ttbl.bufq[i].buf_handle = -1;\n"
                "\t}\n"
                "\tmutex_init(&tbl.m_lock);\n",
                "\tfor (i = 1; i < CAM_MEM_BUFQ_MAX; i++) { /* COS17_R2_CAM_MEM_MGR_FIX */\n"
                "\t\ttbl.bufq[i].fd = -1;\n"
                "\t\ttbl.bufq[i].buf_handle = -1;\n"
                "\t\tmutex_init(&tbl.bufq[i].q_lock);\n"
                "\t\tmutex_init(&tbl.bufq[i].ref_lock);\n"
                "\t}\n"
                "\tmutex_init(&tbl.m_lock);\n",
            ),
            (
                "\tCAM_GET_TIMESTAMP((tbl.bufq[idx].timestamp));\n"
                "\tmutex_init(&tbl.bufq[idx].q_lock);\n"
                "\tmutex_init(&tbl.bufq[idx].ref_lock);\n"
                "\tmutex_unlock(&tbl.m_lock);\n",
                "\tCAM_GET_TIMESTAMP((tbl.bufq[idx].timestamp));\n"
                "\tmutex_unlock(&tbl.m_lock);\n",
            ),
            (
                "static void cam_mem_put_slot(int32_t idx)\n"
                "{\n"
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tmutex_lock(&tbl.bufq[idx].q_lock);\n"
                "\ttbl.bufq[idx].active = false;\n"
                "\ttbl.bufq[idx].release_deferred = false;\n"
                "\ttbl.bufq[idx].is_internal = false;\n"
                "\tmemset(&tbl.bufq[idx].timestamp, 0, sizeof(struct timespec64));\n"
                "\tmutex_unlock(&tbl.bufq[idx].q_lock);\n"
                "\tmutex_lock(&tbl.bufq[idx].ref_lock);\n"
                "\tmemset(&tbl.bufq[idx].krefcount, 0, sizeof(struct kref));\n"
                "\tmemset(&tbl.bufq[idx].urefcount, 0, sizeof(struct kref));\n"
                "\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\tmutex_destroy(&tbl.bufq[idx].q_lock);\n"
                "\tmutex_destroy(&tbl.bufq[idx].ref_lock);\n"
                "\tclear_bit(idx, tbl.bitmap);\n"
                "\tmutex_unlock(&tbl.m_lock);\n"
                "}\n",
                "static void cam_mem_put_slot(int32_t idx)\n"
                "{\n"
                "\tmutex_lock(&tbl.bufq[idx].ref_lock);\n"
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tmutex_lock(&tbl.bufq[idx].q_lock);\n"
                "\ttbl.bufq[idx].active = false;\n"
                "\ttbl.bufq[idx].release_deferred = false;\n"
                "\ttbl.bufq[idx].is_internal = false;\n"
                "\ttbl.bufq[idx].fd = -1;\n"
                "\ttbl.bufq[idx].buf_handle = -1;\n"
                "\tmemset(&tbl.bufq[idx].timestamp, 0, sizeof(struct timespec64));\n"
                "\tmemset(&tbl.bufq[idx].krefcount, 0, sizeof(struct kref));\n"
                "\tmemset(&tbl.bufq[idx].urefcount, 0, sizeof(struct kref));\n"
                "\tmutex_unlock(&tbl.bufq[idx].q_lock);\n"
                "\tclear_bit(idx, tbl.bitmap);\n"
                "\tmutex_unlock(&tbl.m_lock);\n"
                "\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "}\n",
            ),
            (
                "\tif (!tbl.bufq[idx].active) {\n"
                '\t\tCAM_ERR(CAM_MEM, "Buffer at idx=%d is already unmapped,",\n'
                "\t\t\tidx);\n"
                "\t\treturn -EAGAIN;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&tbl.bufq[idx].q_lock);\n"
                "\tif (buf_handle != tbl.bufq[idx].buf_handle) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto handle_mismatch;\n"
                "\t}\n",
                "\tmutex_lock(&tbl.bufq[idx].q_lock);\n"
                "\tif (!tbl.bufq[idx].active) {\n"
                '\t\tCAM_ERR(CAM_MEM, "Buffer at idx=%d is already unmapped,",\n'
                "\t\t\tidx);\n"
                "\t\trc = -EAGAIN;\n"
                "\t\tgoto handle_mismatch;\n"
                "\t}\n"
                "\n"
                "\tif (buf_handle != tbl.bufq[idx].buf_handle) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto handle_mismatch;\n"
                "\t}\n",
            ),
            (
                "\tif (!tbl.bufq[idx].active) {\n"
                '\t\tCAM_ERR(CAM_MEM, "Buffer at idx=%d is already unmapped,",\n'
                "\t\t\tidx);\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tif (buf_handle != tbl.bufq[idx].buf_handle) {\n"
                '\t\tCAM_ERR(CAM_MEM, "idx: %d Invalid buf handle %d",\n'
                "\t\t\t\tidx, buf_handle);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!(tbl.bufq[idx].flags & CAM_MEM_FLAG_KMD_ACCESS)) {\n"
                '\t\tCAM_ERR(CAM_MEM, "idx: %d Invalid flag 0x%x",\n'
                "\t\t\t\t\tidx, tbl.bufq[idx].flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&tbl.bufq[idx].ref_lock);\n"
                "\tif (tbl.bufq[idx].kmdvaddr && kref_get_unless_zero(&tbl.bufq[idx].krefcount)) {\n"
                "\t\t*vaddr_ptr = tbl.bufq[idx].kmdvaddr;\n"
                "\t\t*len = tbl.bufq[idx].len;\n"
                "\t} else {\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                '\t\tCAM_ERR(CAM_MEM, "No KMD access requested, kmdvddr= %p, idx= %d, buf_handle= %d",\n'
                "\t\t\ttbl.bufq[idx].kmdvaddr, idx, buf_handle);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n",
                "\tmutex_lock(&tbl.bufq[idx].ref_lock);\n"
                "\tif (!tbl.bufq[idx].active) {\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                '\t\tCAM_ERR(CAM_MEM, "Buffer at idx=%d is already unmapped,",\n'
                "\t\t\tidx);\n"
                "\t\treturn -EPERM;\n"
                "\t}\n"
                "\n"
                "\tif (buf_handle != tbl.bufq[idx].buf_handle) {\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                '\t\tCAM_ERR(CAM_MEM, "idx: %d Invalid buf handle %d",\n'
                "\t\t\t\tidx, buf_handle);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!(tbl.bufq[idx].flags & CAM_MEM_FLAG_KMD_ACCESS)) {\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                '\t\tCAM_ERR(CAM_MEM, "idx: %d Invalid flag 0x%x",\n'
                "\t\t\t\t\tidx, tbl.bufq[idx].flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tbl.bufq[idx].kmdvaddr && kref_get_unless_zero(&tbl.bufq[idx].krefcount)) {\n"
                "\t\t*vaddr_ptr = tbl.bufq[idx].kmdvaddr;\n"
                "\t\t*len = tbl.bufq[idx].len;\n"
                "\t} else {\n"
                "\t\tuintptr_t kmdvaddr = tbl.bufq[idx].kmdvaddr;\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                '\t\tCAM_ERR(CAM_MEM, "No KMD access requested, kmdvddr= %p, idx= %d, buf_handle= %d",\n'
                "\t\t\tkmdvaddr, idx, buf_handle);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n",
            ),
            (
                "get_fd_fail:\n"
                "\tdma_buf_put(*buf);\n"
                "\treturn rc;\n",
                "get_fd_fail:\n"
                "\tdma_buf_put(*buf);\n"
                "\tdma_buf_put(*buf);\n"
                "\t*buf = NULL;\n"
                "\treturn rc;\n",
            ),
            (
                "\telse\n"
                "\t\tfor (--i; i >= 0; i--)\n"
                "\t\t\tcam_smmu_unmap_user_iova(mmu_hdls[i],\n"
                "\t\t\t\tfd,\n"
                "\t\t\t\tCAM_SMMU_REGION_IO);\n",
                "\telse\n"
                "\t\tfor (--i; i >= 0; i--)\n"
                "\t\t\tcam_smmu_unmap_user_iova(mmu_hdls[i],\n"
                "\t\t\t\tfd,\n"
                "\t\t\t\tregion);\n",
            ),
            (
                "\tuintptr_t kvaddr = 0;\n"
                "\tsize_t klen;\n"
                "\n"
                "\tif (!atomic_read(&cam_mem_mgr_state)) {\n",
                "\tuintptr_t kvaddr = 0;\n"
                "\tsize_t klen;\n"
                "\tenum cam_smmu_region_id region = CAM_SMMU_REGION_IO;\n"
                "\tbool mapped_hw = false;\n"
                "\n"
                "\tif (!atomic_read(&cam_mem_mgr_state)) {\n",
            ),
            (
                "\tif ((cmd->flags & CAM_MEM_FLAG_HW_READ_WRITE) ||\n"
                "\t\t(cmd->flags & CAM_MEM_FLAG_HW_SHARED_ACCESS) ||\n"
                "\t\t(cmd->flags & CAM_MEM_FLAG_PROTECTED_MODE)) {\n"
                "\n"
                "\t\tenum cam_smmu_region_id region;\n"
                "\n"
                "\t\tif (cmd->flags & CAM_MEM_FLAG_HW_READ_WRITE)\n"
                "\t\t\tregion = CAM_SMMU_REGION_IO;\n"
                "\n"
                "\n"
                "\t\tif (cmd->flags & CAM_MEM_FLAG_HW_SHARED_ACCESS)\n"
                "\t\t\tregion = CAM_SMMU_REGION_SHARED;\n"
                "\n"
                "\t\tif (cmd->flags & CAM_MEM_FLAG_PROTECTED_MODE)\n"
                "\t\t\tregion = CAM_SMMU_REGION_SECHEAP;\n"
                "\n"
                "\t\trc = cam_mem_util_map_hw_va(cmd->flags,\n"
                "\t\t\tcmd->mmu_hdls,\n"
                "\t\t\tcmd->num_hdl,\n"
                "\t\t\tfd,\n"
                "\t\t\tdmabuf,\n"
                "\t\t\t&hw_vaddr,\n"
                "\t\t\t&len,\n"
                "\t\t\tregion,\n"
                "\t\t\ttrue);\n"
                "\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_MEM,\n"
                '\t\t\t\t"Failed in map_hw_va len=%llu, flags=0x%x, fd=%d, region=%d, num_hdl=%d, rc=%d",\n'
                "\t\t\t\tlen, cmd->flags,\n"
                "\t\t\t\tfd, region, cmd->num_hdl, rc);\n"
                "\t\t\tif (rc == -EALREADY) {\n"
                "\t\t\t\tif ((size_t)dmabuf->size != len)\n"
                "\t\t\t\t\trc = -EBADR;\n"
                "\t\t\t\tcam_mem_mgr_print_tbl();\n"
                "\t\t\t}\n"
                "\t\t\tgoto map_hw_fail;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif ((cmd->flags & CAM_MEM_FLAG_HW_READ_WRITE) ||\n"
                "\t\t(cmd->flags & CAM_MEM_FLAG_HW_SHARED_ACCESS) ||\n"
                "\t\t(cmd->flags & CAM_MEM_FLAG_PROTECTED_MODE)) {\n"
                "\t\tif (cmd->flags & CAM_MEM_FLAG_HW_READ_WRITE)\n"
                "\t\t\tregion = CAM_SMMU_REGION_IO;\n"
                "\n"
                "\t\tif (cmd->flags & CAM_MEM_FLAG_HW_SHARED_ACCESS)\n"
                "\t\t\tregion = CAM_SMMU_REGION_SHARED;\n"
                "\n"
                "\t\tif (cmd->flags & CAM_MEM_FLAG_PROTECTED_MODE)\n"
                "\t\t\tregion = CAM_SMMU_REGION_SECHEAP;\n"
                "\n"
                "\t\trc = cam_mem_util_map_hw_va(cmd->flags,\n"
                "\t\t\tcmd->mmu_hdls,\n"
                "\t\t\tcmd->num_hdl,\n"
                "\t\t\tfd,\n"
                "\t\t\tdmabuf,\n"
                "\t\t\t&hw_vaddr,\n"
                "\t\t\t&len,\n"
                "\t\t\tregion,\n"
                "\t\t\ttrue);\n"
                "\n"
                "\t\tif (rc) {\n"
                "\t\t\tCAM_ERR(CAM_MEM,\n"
                '\t\t\t\t"Failed in map_hw_va len=%llu, flags=0x%x, fd=%d, region=%d, num_hdl=%d, rc=%d",\n'
                "\t\t\t\tlen, cmd->flags,\n"
                "\t\t\t\tfd, region, cmd->num_hdl, rc);\n"
                "\t\t\tif (rc == -EALREADY) {\n"
                "\t\t\t\tif ((size_t)dmabuf->size != len)\n"
                "\t\t\t\t\trc = -EBADR;\n"
                "\t\t\t\tcam_mem_mgr_print_tbl();\n"
                "\t\t\t}\n"
                "\t\t\tgoto map_hw_fail;\n"
                "\t\t}\n"
                "\t\tmapped_hw = true;\n"
                "\t}\n",
            ),
            (
                "map_kernel_fail:\n"
                "\tmutex_unlock(&tbl.bufq[idx].q_lock);\n"
                "map_hw_fail:\n",
                "map_kernel_fail:\n"
                "\tmutex_unlock(&tbl.bufq[idx].q_lock);\n"
                "\tif (mapped_hw) {\n"
                "\t\tint i;\n"
                "\t\tif (cmd->flags & CAM_MEM_FLAG_PROTECTED_MODE) {\n"
                "\t\t\tfor (i = 0; i < cmd->num_hdl; i++)\n"
                "\t\t\t\tcam_smmu_unmap_stage2_iova(cmd->mmu_hdls[i], fd);\n"
                "\t\t} else {\n"
                "\t\t\tfor (i = 0; i < cmd->num_hdl; i++)\n"
                "\t\t\t\tcam_smmu_unmap_user_iova(cmd->mmu_hdls[i],\n"
                "\t\t\t\t\tfd, region);\n"
                "\t\t}\n"
                "\t}\n"
                "map_hw_fail:\n",
            ),
            (
                "\t\tmutex_unlock(&tbl.bufq[i].ref_lock);\n"
                "\t\tmutex_destroy(&tbl.bufq[i].q_lock);\n"
                "\t\tmutex_destroy(&tbl.bufq[i].ref_lock);\n"
                "\t}\n",
                "\t\tmutex_unlock(&tbl.bufq[i].ref_lock);\n"
                "\t}\n",
            ),
            (
                "void cam_mem_mgr_deinit(void)\n"
                "{\n"
                "\tatomic_set(&cam_mem_mgr_state, CAM_MEM_MGR_UNINITIALIZED);\n"
                "\tcam_mem_mgr_cleanup_table();\n"
                "\tdebugfs_remove_recursive(tbl.dentry);\n"
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tbitmap_zero(tbl.bitmap, tbl.bits);\n"
                "\tkfree(tbl.bitmap);\n"
                "\ttbl.bitmap = NULL;\n"
                "\ttbl.dbg_buf_idx = -1;\n"
                "\tmutex_unlock(&tbl.m_lock);\n"
                "\tmutex_destroy(&tbl.m_lock);\n"
                "}\n",
                "void cam_mem_mgr_deinit(void)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tatomic_set(&cam_mem_mgr_state, CAM_MEM_MGR_UNINITIALIZED);\n"
                "\tcam_mem_mgr_cleanup_table();\n"
                "\tdebugfs_remove_recursive(tbl.dentry);\n"
                "\tmutex_lock(&tbl.m_lock);\n"
                "\tbitmap_zero(tbl.bitmap, tbl.bits);\n"
                "\tkfree(tbl.bitmap);\n"
                "\ttbl.bitmap = NULL;\n"
                "\ttbl.dbg_buf_idx = -1;\n"
                "\tmutex_unlock(&tbl.m_lock);\n"
                "\tfor (i = 1; i < CAM_MEM_BUFQ_MAX; i++) {\n"
                "\t\tmutex_destroy(&tbl.bufq[i].q_lock);\n"
                "\t\tmutex_destroy(&tbl.bufq[i].ref_lock);\n"
                "\t}\n"
                "\tmutex_destroy(&tbl.m_lock);\n"
                "}\n",
            ),
            (
                "\tmutex_unlock(&tbl.bufq[idx].q_lock);\n"
                "\tmutex_destroy(&tbl.bufq[idx].q_lock);\n"
                "\tclear_bit(idx, tbl.bitmap);\n"
                "\tmutex_unlock(&tbl.m_lock);\n",
                "\tmutex_unlock(&tbl.bufq[idx].q_lock);\n"
                "\tclear_bit(idx, tbl.bitmap);\n"
                "\tmutex_unlock(&tbl.m_lock);\n",
            ),
            (
                "\tcam_mem_util_unmap(idx);\n"
                "\n"
                "\tmutex_destroy(&tbl.bufq[idx].ref_lock);\n"
                "}\n",
                "\tcam_mem_util_unmap(idx);\n"
                "}\n",
            ),
            (
                "\tif (!tbl.bufq[idx].active) {\n"
                '\t\tCAM_ERR(CAM_MEM, "idx: %d not active", idx);\n'
                "\t\trc = -EPERM;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (buf_handle != tbl.bufq[idx].buf_handle) {\n"
                '\t\tCAM_ERR(CAM_MEM, "idx: %d Invalid buf handle %d",\n'
                "\t\t\t\tidx, buf_handle);\n"
                "\t\trc = -EINVAL;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&tbl.bufq[idx].ref_lock);\n",
                "\tmutex_lock(&tbl.bufq[idx].ref_lock);\n"
                "\tif (!tbl.bufq[idx].active) {\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                '\t\tCAM_ERR(CAM_MEM, "idx: %d not active", idx);\n'
                "\t\trc = -EPERM;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (buf_handle != tbl.bufq[idx].buf_handle) {\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                '\t\tCAM_ERR(CAM_MEM, "idx: %d Invalid buf handle %d",\n'
                "\t\t\t\tidx, buf_handle);\n"
                "\t\trc = -EINVAL;\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\n"
                "\tif (unmap)\n"
                "\t\tmutex_destroy(&tbl.bufq[idx].ref_lock);\n"
                "\n"
                "}\n"
                "EXPORT_SYMBOL(cam_mem_put_cpu_buf);\n",
                "\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "}\n"
                "EXPORT_SYMBOL(cam_mem_put_cpu_buf);\n",
            ),
            (
                "\tif (!tbl.bufq[idx].active) {\n"
                '\t\tCAM_ERR(CAM_MEM, "Released buffer state should be active");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tbl.bufq[idx].buf_handle != cmd->buf_handle) {\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                '\t\t\t"Released buf handle %d not matching within table %d, idx=%d",\n'
                "\t\t\tcmd->buf_handle, tbl.bufq[idx].buf_handle, idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                '\tCAM_DBG(CAM_MEM, "Releasing hdl = %x, idx = %d", cmd->buf_handle, idx);\n'
                "\n"
                "\tmutex_lock(&tbl.bufq[idx].ref_lock);\n",
                "\tmutex_lock(&tbl.bufq[idx].ref_lock);\n"
                "\tif (!tbl.bufq[idx].active) {\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                '\t\tCAM_ERR(CAM_MEM, "Released buffer state should be active");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (tbl.bufq[idx].buf_handle != cmd->buf_handle) {\n"
                "\t\tint32_t tbl_hdl = tbl.bufq[idx].buf_handle;\n"
                "\t\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\t\tCAM_ERR(CAM_MEM,\n"
                '\t\t\t"Released buf handle %d not matching within table %d, idx=%d",\n'
                "\t\t\tcmd->buf_handle, tbl_hdl, idx);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                '\tCAM_DBG(CAM_MEM, "Releasing hdl = %x, idx = %d", cmd->buf_handle, idx);\n',
            ),
            (
                "\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\n"
                "\tif (unmap)\n"
                "\t\tmutex_destroy(&tbl.bufq[idx].ref_lock);\n"
                "\n"
                "\treturn rc;\n"
                "}\n",
                "\tmutex_unlock(&tbl.bufq[idx].ref_lock);\n"
                "\n"
                "\treturn rc;\n"
                "}\n",
            ),
        ],
    )

    # [CAM-5] cam_cdm_virtual_core.c:
    # - Fix always-false `(&&)` length check -> `(||)`.
    # - Track got_cpu_buf so cam_mem_put_cpu_buf() is not called unbalanced on
    #   cam_mem_get_cpu_buf() failure.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_cdm/cam_cdm_virtual_core.c",
        "/* COS17_R2_CAM_CDM_VIRTUAL_FIX */",
        "cam_cdm_virtual_core.c fix always-false length check and unbalanced cam_mem_put_cpu_buf",
        [
            (
                "\tmutex_lock(&client->lock);\n"
                "\tfor (i = 0; i < req->data->cmd_arrary_count ; i++) {\n"
                "\t\tuintptr_t vaddr_ptr = 0;\n"
                "\t\tsize_t len = 0;\n"
                "\n"
                "\t\tif ((!cdm_cmd->cmd[i].len) &&\n"
                "\t\t\t(cdm_cmd->cmd[i].len > 0x100000)) {\n",
                "\tbool got_cpu_buf = false; /* COS17_R2_CAM_CDM_VIRTUAL_FIX */\n"
                "\n"
                "\tmutex_lock(&client->lock);\n"
                "\tfor (i = 0; i < req->data->cmd_arrary_count ; i++) {\n"
                "\t\tuintptr_t vaddr_ptr = 0;\n"
                "\t\tsize_t len = 0;\n"
                "\n"
                "\t\tgot_cpu_buf = false;\n"
                "\t\tif ((!cdm_cmd->cmd[i].len) ||\n"
                "\t\t\t(cdm_cmd->cmd[i].len > 0x100000)) {\n",
            ),
            (
                "\t\tif (req->data->type == CAM_CDM_BL_CMD_TYPE_MEM_HANDLE) {\n"
                "\t\t\trc = cam_mem_get_cpu_buf(\n"
                "\t\t\t\tcdm_cmd->cmd[i].bl_addr.mem_handle, &vaddr_ptr,\n"
                "\t\t\t\t&len);\n"
                "\t\t} else if (req->data->type ==\n",
                "\t\tif (req->data->type == CAM_CDM_BL_CMD_TYPE_MEM_HANDLE) {\n"
                "\t\t\trc = cam_mem_get_cpu_buf(\n"
                "\t\t\t\tcdm_cmd->cmd[i].bl_addr.mem_handle, &vaddr_ptr,\n"
                "\t\t\t\t&len);\n"
                "\t\t\tif (!rc)\n"
                "\t\t\t\tgot_cpu_buf = true;\n"
                "\t\t} else if (req->data->type ==\n",
            ),
            (
                "\t\tif (req->data->type == CAM_CDM_BL_CMD_TYPE_MEM_HANDLE)\n"
                "\t\t\tcam_mem_put_cpu_buf(cdm_cmd->cmd[i].bl_addr.mem_handle);\n"
                "\t}\n"
                "\tmutex_unlock(&client->lock);\n"
                "\treturn rc;\n"
                "\n"
                "end:\n"
                "\tif (req->data->type == CAM_CDM_BL_CMD_TYPE_MEM_HANDLE)\n"
                "\t\tcam_mem_put_cpu_buf(cdm_cmd->cmd[i].bl_addr.mem_handle);\n",
                "\t\tif (got_cpu_buf) {\n"
                "\t\t\tcam_mem_put_cpu_buf(cdm_cmd->cmd[i].bl_addr.mem_handle);\n"
                "\t\t\tgot_cpu_buf = false;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&client->lock);\n"
                "\treturn rc;\n"
                "\n"
                "end:\n"
                "\tif (got_cpu_buf)\n"
                "\t\tcam_mem_put_cpu_buf(cdm_cmd->cmd[i].bl_addr.mem_handle);\n",
            ),
        ],
    )

    # [CAM-6] cam_res_mgr.c:
    # - Keep flash_res_lock held across reading flash_res->trigger and calling
    #   led_trigger_event() to prevent UAF against led_trigger_unregister.
    # - Protect cam_res_mgr_util_shared_gpio_check_hold with gpio_res_lock.
    # - Check !cam_res before locking cam_res->gpio_res_lock in gpio_request,
    #   gpio_free, and gpio_set_value.
    # - Fix suspend pinctrl lookup checking .active instead of .suspend.
    # - Clear global cam_res = NULL after kfree(cam_res) on bind failure.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_res_mgr/cam_res_mgr.c",
        "/* COS17_R2_CAM_RES_MGR_FIX */",
        "cam_res_mgr.c fix flash_res/gpio_res UAFs, NULL derefs, pinctrl suspend check, and dangling cam_res",
        [
            (
                "\tmutex_lock(&cam_res->flash_res_lock);\n"
                "\tlist_for_each_entry(flash_res, &cam_res->flash_res_list, list) {\n"
                "\t\tif (!strcmp(flash_res->name, name)) {\n"
                "\t\t\tfound = true;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&cam_res->flash_res_lock);\n"
                "\n"
                "\tif (found) {\n"
                "\t\t*tp = flash_res->trigger;\n"
                "\t} else {\n",
                "\tmutex_lock(&cam_res->flash_res_lock); /* COS17_R2_CAM_RES_MGR_FIX */\n"
                "\tlist_for_each_entry(flash_res, &cam_res->flash_res_list, list) {\n"
                "\t\tif (!strcmp(flash_res->name, name)) {\n"
                "\t\t\tfound = true;\n"
                "\t\t\t*tp = flash_res->trigger;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&cam_res->flash_res_lock);\n"
                "\n"
                "\tif (!found) {\n",
            ),
            (
                "\tmutex_lock(&cam_res->flash_res_lock);\n"
                "\tlist_for_each_entry(flash_res, &cam_res->flash_res_list, list) {\n"
                "\t\tif (flash_res->trigger == trig) {\n"
                "\t\t\tfound = true;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&cam_res->flash_res_lock);\n"
                "\n"
                "\tif (found)\n"
                "\t\tled_trigger_event(trig, brightness);\n",
                "\tmutex_lock(&cam_res->flash_res_lock);\n"
                "\tlist_for_each_entry(flash_res, &cam_res->flash_res_list, list) {\n"
                "\t\tif (flash_res->trigger == trig) {\n"
                "\t\t\tfound = true;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tif (found)\n"
                "\t\tled_trigger_event(trig, brightness);\n"
                "\tmutex_unlock(&cam_res->flash_res_lock);\n",
            ),
            (
                "\tif (is_shared_gpio) {\n"
                "\t\tindex = cam_res_mgr_util_get_idx_from_shared_gpio(gpio);\n"
                "\t\tif (index < 0) {\n"
                '\t\t\tCAM_ERR(CAM_RES, "Gpio%u not found in shared gpio list",\n'
                "\t\t\t\tgpio);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_gpio[index]) {\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n"
                "\n"
                "\t\t\t\tif (dev_num >= 2) {\n"
                "\t\t\t\t\treturn RES_MGR_GPIO_NEED_HOLD;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (is_shared_pctrl_gpio) {\n"
                "\t\tindex = cam_res_mgr_util_get_idx_from_shared_pctrl_gpio(gpio);\n"
                "\t\tif (index < 0) {\n"
                "\t\t\tCAM_ERR(CAM_RES,\n"
                '\t\t\t\t"gpio%u not found in shared pctrl gpio list",\n'
                "\t\t\t\tgpio);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_pctrl_gpio[index]) {\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n"
                "\n"
                "\t\t\t\tif (dev_num >= 2) {\n"
                "\t\t\t\t\tCAM_DBG(CAM_RES,\n"
                '\t\t\t\t\t\t"gpio: %u needs to hold", gpio);\n'
                "\t\t\t\t\treturn RES_MGR_GPIO_NEED_HOLD;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tfor (index = 0; index < dt->num_shared_gpio; index++) {\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_gpio[index]) {\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n"
                "\n"
                "\t\t\t\tif (dev_num >= 2) {\n"
                "\t\t\t\t\tCAM_DBG(CAM_RES,\n"
                '\t\t\t\t\t\t"gpio: %u needs to hold", gpio);\n'
                "\t\t\t\t\treturn RES_MGR_GPIO_NEED_HOLD;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tfor (index = 0; index < dt->num_shared_pctrl_gpio; index++) {\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_pctrl_gpio[index]) {\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n"
                "\n"
                "\t\t\t\tif (dev_num >= 2) {\n"
                "\t\t\t\t\tCAM_DBG(CAM_RES,\n"
                '\t\t\t\t\t\t"gpio: %u needs to hold", gpio);\n'
                "\t\t\t\t\treturn RES_MGR_GPIO_NEED_HOLD;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                '\tCAM_DBG(CAM_RES, "gpio: %u can free the resource", gpio);\n'
                "\treturn RES_MGR_GPIO_CAN_FREE;\n",
                "\tmutex_lock(&cam_res->gpio_res_lock);\n"
                "\tif (is_shared_gpio) {\n"
                "\t\tindex = cam_res_mgr_util_get_idx_from_shared_gpio(gpio);\n"
                "\t\tif (index < 0) {\n"
                "\t\t\tmutex_unlock(&cam_res->gpio_res_lock);\n"
                '\t\t\tCAM_ERR(CAM_RES, "Gpio%u not found in shared gpio list",\n'
                "\t\t\t\tgpio);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_gpio[index]) {\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n"
                "\n"
                "\t\t\t\tif (dev_num >= 2) {\n"
                "\t\t\t\t\tmutex_unlock(&cam_res->gpio_res_lock);\n"
                "\t\t\t\t\treturn RES_MGR_GPIO_NEED_HOLD;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tif (is_shared_pctrl_gpio) {\n"
                "\t\tindex = cam_res_mgr_util_get_idx_from_shared_pctrl_gpio(gpio);\n"
                "\t\tif (index < 0) {\n"
                "\t\t\tmutex_unlock(&cam_res->gpio_res_lock);\n"
                "\t\t\tCAM_ERR(CAM_RES,\n"
                '\t\t\t\t"gpio%u not found in shared pctrl gpio list",\n'
                "\t\t\t\tgpio);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_pctrl_gpio[index]) {\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n"
                "\n"
                "\t\t\t\tif (dev_num >= 2) {\n"
                "\t\t\t\t\tmutex_unlock(&cam_res->gpio_res_lock);\n"
                "\t\t\t\t\tCAM_DBG(CAM_RES,\n"
                '\t\t\t\t\t\t"gpio: %u needs to hold", gpio);\n'
                "\t\t\t\t\treturn RES_MGR_GPIO_NEED_HOLD;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tfor (index = 0; index < dt->num_shared_gpio; index++) {\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_gpio[index]) {\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n"
                "\n"
                "\t\t\t\tif (dev_num >= 2) {\n"
                "\t\t\t\t\tmutex_unlock(&cam_res->gpio_res_lock);\n"
                "\t\t\t\t\tCAM_DBG(CAM_RES,\n"
                '\t\t\t\t\t\t"gpio: %u needs to hold", gpio);\n'
                "\t\t\t\t\treturn RES_MGR_GPIO_NEED_HOLD;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tfor (index = 0; index < dt->num_shared_pctrl_gpio; index++) {\n"
                "\t\tlist_for_each_entry(gpio_res,\n"
                "\t\t\t&cam_res->gpio_res_list, list) {\n"
                "\n"
                "\t\t\tif (gpio_res->gpio ==\n"
                "\t\t\t\tdt->shared_pctrl_gpio[index]) {\n"
                "\t\t\t\tlist_for_each(list, &gpio_res->dev_list)\n"
                "\t\t\t\t\tdev_num++;\n"
                "\n"
                "\t\t\t\tif (dev_num >= 2) {\n"
                "\t\t\t\t\tmutex_unlock(&cam_res->gpio_res_lock);\n"
                "\t\t\t\t\tCAM_DBG(CAM_RES,\n"
                '\t\t\t\t\t\t"gpio: %u needs to hold", gpio);\n'
                "\t\t\t\t\treturn RES_MGR_GPIO_NEED_HOLD;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&cam_res->gpio_res_lock);\n"
                "\n"
                '\tCAM_DBG(CAM_RES, "gpio: %u can free the resource", gpio);\n'
                "\treturn RES_MGR_GPIO_CAN_FREE;\n",
            ),
            (
                "\tstruct cam_gpio_res         *gpio_res = NULL;\n"
                "\n"
                "\tmutex_lock(&cam_res->gpio_res_lock);\n"
                "\tif (cam_res && cam_res->shared_gpio_enabled) {\n",
                "\tstruct cam_gpio_res         *gpio_res = NULL;\n"
                "\n"
                "\tif (!cam_res)\n"
                "\t\treturn gpio_request_one(gpio, flags, label);\n"
                "\n"
                "\tmutex_lock(&cam_res->gpio_res_lock);\n"
                "\tif (cam_res->shared_gpio_enabled) {\n",
            ),
            (
                "\tis_shared_pctrl_gpio =\n"
                "\t\t\tcam_res_mgr_gpio_is_in_shared_pctrl_gpio(gpio);\n"
                "\n"
                "\tmutex_lock(&cam_res->gpio_res_lock);\n"
                "\tif (cam_res && cam_res->shared_gpio_enabled) {\n",
                "\tif (!cam_res) {\n"
                "\t\tgpio_free(gpio);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tis_shared_pctrl_gpio =\n"
                "\t\t\tcam_res_mgr_gpio_is_in_shared_pctrl_gpio(gpio);\n"
                "\n"
                "\tmutex_lock(&cam_res->gpio_res_lock);\n"
                "\tif (cam_res->shared_gpio_enabled) {\n",
            ),
            (
                "\tstruct cam_gpio_res *gpio_res = NULL;\n"
                "\n"
                "\tmutex_lock(&cam_res->gpio_res_lock);\n"
                "\tif (cam_res && cam_res->shared_gpio_enabled) {\n",
                "\tstruct cam_gpio_res *gpio_res = NULL;\n"
                "\n"
                "\tif (!cam_res) {\n"
                "\t\tgpio_set_value_cansleep(gpio, value);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&cam_res->gpio_res_lock);\n"
                "\tif (cam_res->shared_gpio_enabled) {\n",
            ),
            (
                "\t\tcam_res->pctrl_res[i].suspend =\n"
                "\t\t\tpinctrl_lookup_state(cam_res->pinctrl,\n"
                "\t\t\tpctrl_suspend);\n"
                "\t\tif (IS_ERR_OR_NULL(cam_res->pctrl_res[i].active)) {\n"
                "\t\t\tCAM_ERR(CAM_RES,\n"
                '\t\t\t\t"Failed to get the active state pinctrl handle");\n'
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\t\tcam_res->pctrl_res[i].suspend =\n"
                "\t\t\tpinctrl_lookup_state(cam_res->pinctrl,\n"
                "\t\t\tpctrl_suspend);\n"
                "\t\tif (IS_ERR_OR_NULL(cam_res->pctrl_res[i].suspend)) {\n"
                "\t\t\tCAM_ERR(CAM_RES,\n"
                '\t\t\t\t"Failed to get the suspend state pinctrl handle");\n'
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
            ),
            (
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_RES,\n"
                '\t\t\t"Error in parsing device tree, rc: %d", rc);\n'
                "\t\tkfree(cam_res);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tif (rc) {\n"
                "\t\tCAM_ERR(CAM_RES,\n"
                '\t\t\t"Error in parsing device tree, rc: %d", rc);\n'
                "\t\tkfree(cam_res);\n"
                "\t\tcam_res = NULL;\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
        ],
    )

    # [CAM-7] cam_sync_private.h, cam_sync_util.c, cam_sync.c:
    # - Expose cam_sync_free_user_payload() so cam_sync_util.c frees
    #   sync_user_payload back to kmem_payload_pool via kmem_cache_free()
    #   instead of kfree() (critical under SLUB + CONFIG_KFENCE=y).
    # - Zero-initialize struct v4l2_event in cam_sync_util_send_v4l2_event().
    # - Use spin_lock_bh/spin_unlock_bh in cam_sync_get_obj_ref().
    # - Fix bind/unbind ordering, media_device leak, workqueue leak, and
    #   dangling sync_dev on error.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sync/cam_sync_private.h",
        "/* COS17_R2_CAM_SYNC_POOL_FIX */",
        "cam_sync_private.h declare cam_sync_free_user_payload helper for kmem_cache_free",
        [
            (
                "#endif /* __CAM_SYNC_PRIVATE_H__ */\n",
                "/* COS17_R2_CAM_SYNC_POOL_FIX */\n"
                "void cam_sync_free_user_payload(struct sync_user_payload *payload);\n"
                "\n"
                "#endif /* __CAM_SYNC_PRIVATE_H__ */\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sync/cam_sync_util.c",
        "/* COS17_R2_CAM_SYNC_UTIL_FIX */",
        "cam_sync_util.c free user_payload via kmem_cache_free and zero v4l2_event stack struct",
        [
            (
                "\tlist_for_each_entry_safe(upayload_info, temp_upayload,\n"
                "\t\t\t&row->user_payload_list, list) {\n"
                "\t\tlist_del_init(&upayload_info->list);\n"
                "\t\tkfree(upayload_info);\n"
                "\t}\n",
                "\tlist_for_each_entry_safe(upayload_info, temp_upayload, /* COS17_R2_CAM_SYNC_UTIL_FIX */\n"
                "\t\t\t&row->user_payload_list, list) {\n"
                "\t\tlist_del_init(&upayload_info->list);\n"
                "\t\tcam_sync_free_user_payload(upayload_info);\n"
                "\t}\n",
            ),
            (
                "\t\tlist_del_init(&payload_info->list);\n"
                "\t\t/*\n"
                "\t\t * We can free the list node here because\n"
                "\t\t * sending V4L event will make a deep copy\n"
                "\t\t * anyway\n"
                "\t\t */\n"
                "\t\t kfree(payload_info);\n",
                "\t\tlist_del_init(&payload_info->list);\n"
                "\t\t/*\n"
                "\t\t * We can free the list node here because\n"
                "\t\t * sending V4L event will make a deep copy\n"
                "\t\t * anyway\n"
                "\t\t */\n"
                "\t\tcam_sync_free_user_payload(payload_info);\n",
            ),
            (
                "\tstruct v4l2_event event;\n"
                "\t__u64 *payload_data = NULL;\n"
                "\n"
                "\tif (sync_dev->version == CAM_SYNC_V4L_EVENT_V2) {\n",
                "\tstruct v4l2_event event;\n"
                "\t__u64 *payload_data = NULL;\n"
                "\n"
                "\tmemset(&event, 0, sizeof(event));\n"
                "\tif (sync_dev->version == CAM_SYNC_V4L_EVENT_V2) {\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sync/cam_sync.c",
        "/* COS17_R2_CAM_SYNC_FIX */",
        "cam_sync.c add kmem_cache_free helper, use spin_lock_bh in get_obj_ref, fix bind/unbind cleanup",
        [
            (
                "static struct kmem_cache *kmem_payload_pool;\n",
                "static struct kmem_cache *kmem_payload_pool; /* COS17_R2_CAM_SYNC_FIX */\n"
                "\n"
                "void cam_sync_free_user_payload(struct sync_user_payload *payload)\n"
                "{\n"
                "\tif (payload)\n"
                "\t\tkmem_cache_free(kmem_payload_pool, payload);\n"
                "}\n",
            ),
            (
                "\tspin_lock(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\n"
                "\tif (row->state != CAM_SYNC_STATE_ACTIVE) {\n"
                "\t\tspin_unlock(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\t\tCAM_ERR(CAM_SYNC,\n"
                '\t\t\t"Error: accessing an uninitialized sync obj = %d",\n'
                "\t\t\tsync_obj);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tatomic_inc(&row->ref_cnt);\n"
                "\tspin_unlock(&sync_dev->row_spinlocks[sync_obj]);\n",
                "\tspin_lock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\n"
                "\tif (row->state != CAM_SYNC_STATE_ACTIVE) {\n"
                "\t\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);\n"
                "\t\tCAM_ERR(CAM_SYNC,\n"
                '\t\t\t"Error: accessing an uninitialized sync obj = %d",\n'
                "\t\t\tsync_obj);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tatomic_inc(&row->ref_cnt);\n"
                "\tspin_unlock_bh(&sync_dev->row_spinlocks[sync_obj]);\n",
            ),
            (
                "entity_fail:\n"
                "\tmedia_device_unregister(sync_dev->v4l2_dev.mdev);\n"
                "register_fail:\n"
                "\tmedia_device_cleanup(sync_dev->v4l2_dev.mdev);\n"
                "\treturn rc;\n",
                "entity_fail:\n"
                "\tmedia_device_unregister(sync_dev->v4l2_dev.mdev);\n"
                "register_fail:\n"
                "\tmedia_device_cleanup(sync_dev->v4l2_dev.mdev);\n"
                "\tkfree(sync_dev->v4l2_dev.mdev);\n"
                "\tsync_dev->v4l2_dev.mdev = NULL;\n"
                "\treturn rc;\n",
            ),
            (
                "\tif (!sync_dev->work_queue) {\n"
                "\t\tCAM_ERR(CAM_SYNC,\n"
                '\t\t\t"Error: high priority work queue creation failed");\n'
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto v4l2_fail;\n"
                "\t}\n"
                "\n"
                "\ttrigger_cb_without_switch = false;\n"
                "\tcam_sync_create_debugfs();\n"
                "#if IS_REACHABLE(CONFIG_MSM_GLOBAL_SYNX)\n"
                '\tCAM_DBG(CAM_SYNC, "Registering with synx driver");\n'
                "\tcam_sync_configure_synx_obj(&sync_dev->params);\n"
                "\trc = cam_sync_register_synx_bind_ops(&sync_dev->params);\n"
                "\tif (rc)\n"
                "\t\tgoto v4l2_fail;\n"
                "#endif\n"
                '\tCAM_DBG(CAM_SYNC, "Component bound successfully");\n'
                "\treturn rc;\n"
                "\n"
                "v4l2_fail:\n"
                "\tv4l2_device_unregister(sync_dev->vdev->v4l2_dev);\n"
                "register_fail:\n"
                "\tcam_sync_media_controller_cleanup(sync_dev);\n"
                "mcinit_fail:\n"
                "\tvideo_unregister_device(sync_dev->vdev);\n"
                "\tvideo_device_release(sync_dev->vdev);\n"
                "vdev_fail:\n"
                "\tmutex_destroy(&sync_dev->table_lock);\n"
                "\tkfree(sync_dev);\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static void cam_sync_component_unbind(struct device *dev,\n"
                "\tstruct device *master_dev, void *data)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tv4l2_device_unregister(sync_dev->vdev->v4l2_dev);\n"
                "\tcam_sync_media_controller_cleanup(sync_dev);\n"
                "#if IS_REACHABLE(CONFIG_MSM_GLOBAL_SYNX)\n"
                "\tcam_sync_unregister_synx_bind_ops(&sync_dev->params);\n"
                "#endif\n"
                "\tvideo_unregister_device(sync_dev->vdev);\n"
                "\tvideo_device_release(sync_dev->vdev);\n"
                "\tdebugfs_remove_recursive(sync_dev->dentry);\n"
                "\tsync_dev->dentry = NULL;\n"
                "\n"
                "\tfor (i = 0; i < CAM_SYNC_MAX_OBJS; i++)\n"
                "\t\tspin_lock_init(&sync_dev->row_spinlocks[i]);\n"
                "\n"
                "\tkfree(sync_dev);\n"
                "\tsync_dev = NULL;\n"
                "}\n",
                "\tif (!sync_dev->work_queue) {\n"
                "\t\tCAM_ERR(CAM_SYNC,\n"
                '\t\t\t"Error: high priority work queue creation failed");\n'
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto video_unreg;\n"
                "\t}\n"
                "\n"
                "\ttrigger_cb_without_switch = false;\n"
                "\tcam_sync_create_debugfs();\n"
                "#if IS_REACHABLE(CONFIG_MSM_GLOBAL_SYNX)\n"
                '\tCAM_DBG(CAM_SYNC, "Registering with synx driver");\n'
                "\tcam_sync_configure_synx_obj(&sync_dev->params);\n"
                "\trc = cam_sync_register_synx_bind_ops(&sync_dev->params);\n"
                "\tif (rc)\n"
                "\t\tgoto synx_fail;\n"
                "#endif\n"
                '\tCAM_DBG(CAM_SYNC, "Component bound successfully");\n'
                "\treturn rc;\n"
                "\n"
                "#if IS_REACHABLE(CONFIG_MSM_GLOBAL_SYNX)\n"
                "synx_fail:\n"
                "\tdebugfs_remove_recursive(sync_dev->dentry);\n"
                "\tsync_dev->dentry = NULL;\n"
                "\tdestroy_workqueue(sync_dev->work_queue);\n"
                "\tsync_dev->work_queue = NULL;\n"
                "#endif\n"
                "video_unreg:\n"
                "\tvideo_unregister_device(sync_dev->vdev);\n"
                "v4l2_fail:\n"
                "\tv4l2_device_unregister(sync_dev->vdev->v4l2_dev);\n"
                "register_fail:\n"
                "\tcam_sync_media_controller_cleanup(sync_dev);\n"
                "mcinit_fail:\n"
                "\tvideo_device_release(sync_dev->vdev);\n"
                "vdev_fail:\n"
                "\tmutex_destroy(&sync_dev->table_lock);\n"
                "\tkfree(sync_dev);\n"
                "\tsync_dev = NULL;\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static void cam_sync_component_unbind(struct device *dev,\n"
                "\tstruct device *master_dev, void *data)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "#if IS_REACHABLE(CONFIG_MSM_GLOBAL_SYNX)\n"
                "\tcam_sync_unregister_synx_bind_ops(&sync_dev->params);\n"
                "#endif\n"
                "\tdebugfs_remove_recursive(sync_dev->dentry);\n"
                "\tsync_dev->dentry = NULL;\n"
                "\tvideo_unregister_device(sync_dev->vdev);\n"
                "\tv4l2_device_unregister(sync_dev->vdev->v4l2_dev);\n"
                "\tcam_sync_media_controller_cleanup(sync_dev);\n"
                "\tvideo_device_release(sync_dev->vdev);\n"
                "\tif (sync_dev->work_queue) {\n"
                "\t\tdestroy_workqueue(sync_dev->work_queue);\n"
                "\t\tsync_dev->work_queue = NULL;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < CAM_SYNC_MAX_OBJS; i++)\n"
                "\t\tspin_lock_init(&sync_dev->row_spinlocks[i]);\n"
                "\n"
                "\tkfree(sync_dev);\n"
                "\tsync_dev = NULL;\n"
                "}\n",
            ),
        ],
    )

    # [CAM-8] bps_dev.c & ipe_dev.c: deinit soc resources (free IRQ) on CPAS register failure
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_icp/icp_hw/bps_hw/bps_dev.c",
        "/* COS17_R2_BPS_DEV_UNWIND_FIX */",
        "bps_dev.c release soc resources/IRQ and drvdata on CPAS register failure",
        [
            (
                "\trc = cam_bps_register_cpas(&bps_dev->soc_info,\n"
                "\t\t\tcore_info, bps_dev_intf->hw_idx);\n"
                "\tif (rc < 0) {\n"
                "\t\tkfree(bps_dev->core_info);\n"
                "\t\tkfree(bps_dev);\n"
                "\t\tkfree(bps_dev_intf);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\trc = cam_bps_register_cpas(&bps_dev->soc_info,\n"
                "\t\t\tcore_info, bps_dev_intf->hw_idx);\n"
                "\tif (rc < 0) { /* COS17_R2_BPS_DEV_UNWIND_FIX */\n"
                "\t\tcam_bps_deinit_soc_resources(&bps_dev->soc_info);\n"
                "\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t\tkfree(bps_dev->core_info);\n"
                "\t\tkfree(bps_dev);\n"
                "\t\tkfree(bps_dev_intf);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_icp/icp_hw/ipe_hw/ipe_dev.c",
        "/* COS17_R2_IPE_DEV_UNWIND_FIX */",
        "ipe_dev.c release soc resources/IRQ and drvdata on CPAS register failure",
        [
            (
                "\trc = cam_ipe_register_cpas(&ipe_dev->soc_info,\n"
                "\t\tcore_info, ipe_dev_intf->hw_idx);\n"
                "\tif (rc < 0) {\n"
                "\t\tkfree(ipe_dev->core_info);\n"
                "\t\tkfree(ipe_dev);\n"
                "\t\tkfree(ipe_dev_intf);\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\trc = cam_ipe_register_cpas(&ipe_dev->soc_info,\n"
                "\t\tcore_info, ipe_dev_intf->hw_idx);\n"
                "\tif (rc < 0) { /* COS17_R2_IPE_DEV_UNWIND_FIX */\n"
                "\t\tcam_ipe_deinit_soc_resources(&ipe_dev->soc_info);\n"
                "\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t\tkfree(ipe_dev->core_info);\n"
                "\t\tkfree(ipe_dev);\n"
                "\t\tkfree(ipe_dev_intf);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
        ],
    )

    # [CAM-9] cam_ife_hw_mgr.c, cam_req_mgr_core.c, cam_actuator_dev.c:
    # - Fix ife_ctx pool leaks, in_port leak, and recovery_data leaks.
    # - Fix g_links[].is_used pool leak and dangling link->req.in_q in reserve_link.
    # - Free soc_private in cam_actuator_driver_i2c_remove.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_isp/isp_hw_mgr/cam_ife_hw_mgr.c",
        "/* COS17_R2_CAM_IFE_LEAK_FIX */",
        "cam_ife_hw_mgr.c fix ife_ctx pool leaks, in_port leak, and recovery_data leaks",
        [
            (
                "\tif (!gen_port_info) {\n"
                '\t\tCAM_ERR(CAM_ISP, "No memory available");\n'
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto err;\n"
                "\t}\n",
                "\tif (!gen_port_info) { /* COS17_R2_CAM_IFE_LEAK_FIX */\n"
                '\t\tCAM_ERR(CAM_ISP, "No memory available");\n'
                "\t\tcam_ife_hw_mgr_put_ctx(&ife_hw_mgr->free_ctx_list, &ife_ctx);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto err;\n"
                "\t}\n",
            ),
            (
                "\t\t\tif (gen_port_info[i].data == NULL) {\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tgoto free_res;\n"
                "\t\t\t}\n",
                "\t\t\tif (gen_port_info[i].data == NULL) {\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tkfree(in_port);\n"
                "\t\t\t\tgoto free_res;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t} else {\n"
                "\t\t\tCAM_ERR(CAM_ISP,\n"
                '\t\t\t\t"Copy from user failed with in_port = %pK",\n'
                "\t\t\t\tin_port);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto free_mem;\n"
                "\t\t}\n",
                "\t\t} else {\n"
                "\t\t\tCAM_ERR(CAM_ISP,\n"
                '\t\t\t\t"Copy from user failed with in_port = %pK",\n'
                "\t\t\t\tin_port);\n"
                "\t\t\trc = -EFAULT;\n"
                "\t\t\tgoto free_res;\n"
                "\t\t}\n",
            ),
            (
                "free_res:\n"
                "\tcam_ife_hw_mgr_release_hw_for_ctx(ife_ctx);\n"
                "\tcam_cdm_release(ife_ctx->cdm_handle);\n"
                "\tcam_ife_hw_mgr_put_ctx(&ife_hw_mgr->free_ctx_list, &ife_ctx);\n"
                "free_mem:\n"
                "\tif (gen_port_info) {\n",
                "free_res:\n"
                "\tcam_ife_hw_mgr_release_hw_for_ctx(ife_ctx);\n"
                "\tcam_cdm_release(ife_ctx->cdm_handle);\n"
                "\tcam_ife_hw_mgr_put_ctx(&ife_hw_mgr->free_ctx_list, &ife_ctx);\n"
                "\tif (gen_port_info) {\n",
            ),
            (
                "\t\tfor (i = 0; i < recovery_data->no_of_context; i++) {\n"
                "\t\t\tstop_args.ctxt_to_hw_map =\n"
                "\t\t\t\trecovery_data->affected_ctx[i];\n"
                "\t\t\trc = cam_ife_mgr_stop_hw_in_overflow(&stop_args);\n"
                "\t\t\tif (rc) {\n"
                '\t\t\t\tCAM_ERR(CAM_ISP, "CTX stop failed(%d)", rc);\n'
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!g_ife_hw_mgr.debug_cfg.enable_recovery)\n"
                "\t\t\tbreak;\n"
                "\n"
                '\t\tCAM_DBG(CAM_ISP, "RESET: CSID PATH");\n'
                "\t\tfor (i = 0; i < recovery_data->no_of_context; i++) {\n"
                "\t\t\tctx = recovery_data->affected_ctx[i];\n"
                "\t\t\tlist_for_each_entry(hw_mgr_res, &ctx->res_list_ife_csid,\n"
                "\t\t\t\tlist) {\n"
                "\t\t\t\trc = cam_ife_hw_mgr_reset_csid_res(hw_mgr_res);\n"
                "\t\t\t\tif (rc) {\n"
                '\t\t\t\t\tCAM_ERR(CAM_ISP, "Failed RESET (%d)",\n'
                "\t\t\t\t\t\thw_mgr_res->res_id);\n"
                "\t\t\t\t\treturn rc;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                '\t\tCAM_DBG(CAM_ISP, "RESET: Calling VFE reset");\n'
                "\n"
                "\t\tfor (i = 0; i < CAM_IFE_HW_NUM_MAX; i++) {\n"
                "\t\t\tif (recovery_data->affected_core[i])\n"
                "\t\t\t\tcam_ife_mgr_reset_vfe_hw(ife_hw_mgr, i);\n"
                "\t\t}\n"
                "\n"
                '\t\tCAM_DBG(CAM_ISP, "START: Number of affected context: %d",\n'
                "\t\t\trecovery_data->no_of_context);\n"
                "\n"
                "\t\tfor (i = 0; i < recovery_data->no_of_context; i++) {\n"
                "\t\t\tctx =  recovery_data->affected_ctx[i];\n"
                "\t\t\tstart_args.ctxt_to_hw_map = ctx;\n"
                "\n"
                "\t\t\tatomic_set(&ctx->overflow_pending, 0);\n"
                "\n"
                "\t\t\trc = cam_ife_mgr_restart_hw(&start_args);\n"
                "\t\t\tif (rc) {\n"
                '\t\t\t\tCAM_ERR(CAM_ISP, "CTX start failed(%d)", rc);\n'
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n",
                "\t\tfor (i = 0; i < recovery_data->no_of_context; i++) {\n"
                "\t\t\tstop_args.ctxt_to_hw_map =\n"
                "\t\t\t\trecovery_data->affected_ctx[i];\n"
                "\t\t\trc = cam_ife_mgr_stop_hw_in_overflow(&stop_args);\n"
                "\t\t\tif (rc) {\n"
                '\t\t\t\tCAM_ERR(CAM_ISP, "CTX stop failed(%d)", rc);\n'
                "\t\t\t\tkfree(recovery_data);\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                "\t\tif (!g_ife_hw_mgr.debug_cfg.enable_recovery)\n"
                "\t\t\tbreak;\n"
                "\n"
                '\t\tCAM_DBG(CAM_ISP, "RESET: CSID PATH");\n'
                "\t\tfor (i = 0; i < recovery_data->no_of_context; i++) {\n"
                "\t\t\tctx = recovery_data->affected_ctx[i];\n"
                "\t\t\tlist_for_each_entry(hw_mgr_res, &ctx->res_list_ife_csid,\n"
                "\t\t\t\tlist) {\n"
                "\t\t\t\trc = cam_ife_hw_mgr_reset_csid_res(hw_mgr_res);\n"
                "\t\t\t\tif (rc) {\n"
                '\t\t\t\t\tCAM_ERR(CAM_ISP, "Failed RESET (%d)",\n'
                "\t\t\t\t\t\thw_mgr_res->res_id);\n"
                "\t\t\t\t\tkfree(recovery_data);\n"
                "\t\t\t\t\treturn rc;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\n"
                '\t\tCAM_DBG(CAM_ISP, "RESET: Calling VFE reset");\n'
                "\n"
                "\t\tfor (i = 0; i < CAM_IFE_HW_NUM_MAX; i++) {\n"
                "\t\t\tif (recovery_data->affected_core[i])\n"
                "\t\t\t\tcam_ife_mgr_reset_vfe_hw(ife_hw_mgr, i);\n"
                "\t\t}\n"
                "\n"
                '\t\tCAM_DBG(CAM_ISP, "START: Number of affected context: %d",\n'
                "\t\t\trecovery_data->no_of_context);\n"
                "\n"
                "\t\tfor (i = 0; i < recovery_data->no_of_context; i++) {\n"
                "\t\t\tctx =  recovery_data->affected_ctx[i];\n"
                "\t\t\tstart_args.ctxt_to_hw_map = ctx;\n"
                "\n"
                "\t\t\tatomic_set(&ctx->overflow_pending, 0);\n"
                "\n"
                "\t\t\trc = cam_ife_mgr_restart_hw(&start_args);\n"
                "\t\t\tif (rc) {\n"
                '\t\t\t\tCAM_ERR(CAM_ISP, "CTX start failed(%d)", rc);\n'
                "\t\t\t\tkfree(recovery_data);\n"
                "\t\t\t\treturn rc;\n"
                "\t\t\t}\n",
            ),
            (
                "\trc = cam_req_mgr_workq_enqueue_task(task,\n"
                "\t\trecovery_data->affected_ctx[0]->hw_mgr,\n"
                "\t\tCRM_TASK_PRIORITY_0);\n"
                "\n"
                "\treturn rc;\n",
                "\trc = cam_req_mgr_workq_enqueue_task(task,\n"
                "\t\trecovery_data->affected_ctx[0]->hw_mgr,\n"
                "\t\tCRM_TASK_PRIORITY_0);\n"
                "\tif (rc)\n"
                "\t\tkfree(recovery_data);\n"
                "\n"
                "\treturn rc;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_req_mgr/cam_req_mgr_core.c",
        "/* COS17_R2_CAM_REQ_MGR_LINK_FIX */",
        "cam_req_mgr_core.c release link is_used and clear in_q on reserve_link error",
        [
            (
                "\tin_q = kzalloc(sizeof(struct cam_req_mgr_req_queue),\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!in_q) {\n"
                '\t\tCAM_ERR(CAM_CRM, "failed to create input queue, no mem");\n'
                "\t\treturn NULL;\n"
                "\t}\n",
                "\tin_q = kzalloc(sizeof(struct cam_req_mgr_req_queue),\n"
                "\t\tGFP_KERNEL);\n"
                "\tif (!in_q) { /* COS17_R2_CAM_REQ_MGR_LINK_FIX */\n"
                '\t\tCAM_ERR(CAM_CRM, "failed to create input queue, no mem");\n'
                "\t\tatomic_set(&link->is_used, 0);\n"
                "\t\treturn NULL;\n"
                "\t}\n",
            ),
            (
                "error:\n"
                "\tmutex_unlock(&session->lock);\n"
                "\tkfree(in_q);\n"
                "\treturn NULL;\n",
                "error:\n"
                "\tmutex_unlock(&session->lock);\n"
                "\tmutex_lock(&link->lock);\n"
                "\tlink->req.in_q = NULL;\n"
                "\tlink->parent = NULL;\n"
                "\tmutex_unlock(&link->lock);\n"
                "\tkfree(in_q);\n"
                "\tatomic_set(&link->is_used, 0);\n"
                "\treturn NULL;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/camera/drivers/cam_sensor_module/cam_actuator/cam_actuator_dev.c",
        "/* COS17_R2_CAM_ACTUATOR_SOC_PRIV_FIX */",
        "cam_actuator_dev.c free soc_private in i2c remove",
        [
            (
                "\tkfree(a_ctrl->i2c_data.per_frame);\n"
                "\ta_ctrl->i2c_data.per_frame = NULL;\n"
                "\ta_ctrl->soc_info.soc_private = NULL;\n"
                "\tv4l2_set_subdevdata(&a_ctrl->v4l2_dev_str.sd, NULL);\n"
                "\tkfree(a_ctrl);\n",
                "\tkfree(a_ctrl->i2c_data.per_frame); /* COS17_R2_CAM_ACTUATOR_SOC_PRIV_FIX */\n"
                "\ta_ctrl->i2c_data.per_frame = NULL;\n"
                "\tkfree(soc_private);\n"
                "\ta_ctrl->soc_info.soc_private = NULL;\n"
                "\tv4l2_set_subdevdata(&a_ctrl->v4l2_dev_str.sd, NULL);\n"
                "\tkfree(a_ctrl);\n",
            ),
        ],
    )

    # =========================================================================
    # 2. GPU (drivers/gpu/msm/)
    # =========================================================================

    # [GPU-1] kgsl_sharedmem.c:
    # - Fix inverted PAGE_MASK vs ~PAGE_MASK in kgsl_cache_range_op(), and pass
    #   sgt->nents (number of SG entries, NOT page count) with an explicit
    #   npages counter so high offsets never stop prematurely in __sg_page_iter_next().
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/kgsl_sharedmem.c",
        "/* COS17_R2_KGSL_CACHE_RANGE_FIX */",
        "kgsl_sharedmem.c fix inverted PAGE_MASK and sg_page_iter nents/npages in kgsl_cache_range_op",
        [
            (
                "\tsize += offset & PAGE_MASK;\n"
                "\toffset &= ~PAGE_MASK;\n"
                "\n"
                "\tfor_each_sg_page(sgt->sgl, &sg_iter, PAGE_ALIGN(size) >> PAGE_SHIFT,\n"
                "\t\t\toffset >> PAGE_SHIFT)\n"
                "\t\t_dma_cache_op(memdesc->dev, sg_page_iter_page(&sg_iter), op);\n",
                "\t{ /* COS17_R2_KGSL_CACHE_RANGE_FIX */\n"
                "\t\tunsigned int npages;\n"
                "\n"
                "\t\tsize += offset & ~PAGE_MASK;\n"
                "\t\toffset &= PAGE_MASK;\n"
                "\t\tnpages = PAGE_ALIGN(size) >> PAGE_SHIFT;\n"
                "\n"
                "\t\tfor_each_sg_page(sgt->sgl, &sg_iter, sgt->nents,\n"
                "\t\t\t\toffset >> PAGE_SHIFT) {\n"
                "\t\t\tif (!npages--)\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t_dma_cache_op(memdesc->dev, sg_page_iter_page(&sg_iter), op);\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # [GPU-2, GPU-4, GPU-5] kgsl.c:
    # - Fix PTR_ERR(NULL)==0 in kgsl_setup_dma_buf().
    # - Fix ilog2(SZ_64) -> ilog2(SZ_64K) alignment typo.
    # - Fix stale user pointer advance when entries[i]==NULL in kgsl_ioctl_gpuobj_sync().
    # - Fix NULL deref / UAF and unbalanced map_count in kgsl_gpumem_vm_open().
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/kgsl.c",
        "/* COS17_R2_KGSL_FIX */",
        "kgsl.c fix dma_buf PTR_ERR(NULL)==0, 64K align typo, gpuobj_sync skip ptr advance, and vm_open NULL/UAF",
        [
            (
                "\tif (IS_ERR_OR_NULL(sg_table)) {\n"
                "\t\tret = PTR_ERR(sg_table);\n"
                "\t\tgoto out;\n"
                "\t}\n",
                "\tif (IS_ERR_OR_NULL(sg_table)) { /* COS17_R2_KGSL_FIX */\n"
                "\t\tret = sg_table ? PTR_ERR(sg_table) : -ENOMEM;\n"
                "\t\tgoto out;\n"
                "\t}\n",
            ),
            (
                "\telse if (entry->memdesc.size >= SZ_64K)\n"
                "\t\tkgsl_memdesc_set_align(&entry->memdesc, ilog2(SZ_64));\n",
                "\telse if (entry->memdesc.size >= SZ_64K)\n"
                "\t\tkgsl_memdesc_set_align(&entry->memdesc, ilog2(SZ_64K));\n",
            ),
            (
                "\t\tret = kgsl_copy_from_user(&objs[i], ptr, sizeof(*objs),\n"
                "\t\t\tparam->obj_len);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto out;\n"
                "\n"
                "\t\tentries[i] = kgsl_sharedmem_find_id(private, objs[i].id);\n"
                "\n"
                "\t\t/* Not finding the ID is not a fatal failure - just skip it */\n"
                "\t\tif (entries[i] == NULL)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (!(objs[i].op & KGSL_GPUMEM_CACHE_RANGE))\n"
                "\t\t\tsize += entries[i]->memdesc.size;\n"
                "\t\telse if (objs[i].offset < entries[i]->memdesc.size)\n"
                "\t\t\tsize += (entries[i]->memdesc.size - objs[i].offset);\n"
                "\n"
                "\t\tif (check_full_flush(size, objs[i].op)) {\n"
                "\t\t\ttrace_kgsl_mem_sync_full_cache(i, size);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\n"
                "\t\tptr += sizeof(*objs);\n",
                "\t\tret = kgsl_copy_from_user(&objs[i], ptr, sizeof(*objs),\n"
                "\t\t\tparam->obj_len);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto out;\n"
                "\n"
                "\t\tptr += param->obj_len ? param->obj_len : sizeof(*objs);\n"
                "\n"
                "\t\tentries[i] = kgsl_sharedmem_find_id(private, objs[i].id);\n"
                "\n"
                "\t\t/* Not finding the ID is not a fatal failure - just skip it */\n"
                "\t\tif (entries[i] == NULL)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (!(objs[i].op & KGSL_GPUMEM_CACHE_RANGE))\n"
                "\t\t\tsize += entries[i]->memdesc.size;\n"
                "\t\telse if (objs[i].offset < entries[i]->memdesc.size)\n"
                "\t\t\tsize += (entries[i]->memdesc.size - objs[i].offset);\n"
                "\n"
                "\t\tif (check_full_flush(size, objs[i].op)) {\n"
                "\t\t\ttrace_kgsl_mem_sync_full_cache(i, size);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n",
            ),
            (
                "static void kgsl_gpumem_vm_open(struct vm_area_struct *vma)\n"
                "{\n"
                "\tstruct kgsl_mem_entry *entry = vma->vm_private_data;\n"
                "\n"
                "\tif (kgsl_mem_entry_get(entry) == 0)\n"
                "\t\tvma->vm_private_data = NULL;\n"
                "\n"
                "\tatomic_inc(&entry->map_count);\n"
                "}\n",
                "static void kgsl_gpumem_vm_open(struct vm_area_struct *vma)\n"
                "{\n"
                "\tstruct kgsl_mem_entry *entry = vma->vm_private_data;\n"
                "\n"
                "\tif (!entry || kgsl_mem_entry_get(entry) == 0) {\n"
                "\t\tvma->vm_private_data = NULL;\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tatomic_inc(&entry->map_count);\n"
                "}\n",
            ),
        ],
    )

    # [GPU-3] kgsl_timeline.c: use spin_lock_irqsave on timeline->fence_lock
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/kgsl_timeline.c",
        "/* COS17_R2_KGSL_TIMELINE_LOCK_FIX */",
        "kgsl_timeline.c use IRQ-safe spin_lock_irqsave on fence_lock in timeline destroy",
        [
            (
                "\tINIT_LIST_HEAD(&temp);\n"
                "\n"
                "\tspin_lock(&timeline->fence_lock);\n"
                "\tlist_for_each_entry_safe(fence, tmp, &timeline->fences, node)\n"
                "\t\tif (!kref_get_unless_zero(&fence->base.refcount))\n"
                "\t\t\tlist_del_init(&fence->node);\n"
                "\tlist_replace_init(&timeline->fences, &temp);\n"
                "\tspin_unlock(&timeline->fence_lock);\n",
                "\t{\n"
                "\t\tunsigned long flags; /* COS17_R2_KGSL_TIMELINE_LOCK_FIX */\n"
                "\n"
                "\t\tINIT_LIST_HEAD(&temp);\n"
                "\n"
                "\t\tspin_lock_irqsave(&timeline->fence_lock, flags);\n"
                "\t\tlist_for_each_entry_safe(fence, tmp, &timeline->fences, node)\n"
                "\t\t\tif (!kref_get_unless_zero(&fence->base.refcount))\n"
                "\t\t\t\tlist_del_init(&fence->node);\n"
                "\t\tlist_replace_init(&timeline->fences, &temp);\n"
                "\t\tspin_unlock_irqrestore(&timeline->fence_lock, flags);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 3. AUDIO (techpack/audio/)
    # =========================================================================

    # [AUD-1] q6asm.c:
    # - Allocate each asm_buffer_node individually in q6asm_memory_map_regions
    #   and remove/kfree ALL nodes belonging to the unmapped handle in
    #   q6asm_memory_unmap and q6asm_memory_unmap_regions (eliminating slab UAF
    #   and interior-pointer kfree on multi-period audio buffers).
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/q6asm.c",
        "/* COS17_R2_Q6ASM_MEM_MAP_NODES_FIX */",
        "q6asm.c allocate per-region asm_buffer_node and remove all matching nodes on unmap",
        [
            (
                "fail_cmd:\n"
                "\tlist_for_each_safe(ptr, next, &ac->port[dir].mem_map_handle) {\n"
                "\t\tbuf_node = list_entry(ptr, struct asm_buffer_node,\n"
                "\t\t\t\t\t\tlist);\n"
                "\t\tif (buf_node->buf_phys_addr == buf_add) {\n"
                "\t\t\tlist_del(&buf_node->list);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn rc;\n"
                "}\n"
                "EXPORT_SYMBOL(q6asm_memory_unmap);\n",
                "fail_cmd: /* COS17_R2_Q6ASM_MEM_MAP_NODES_FIX */\n"
                "\tlist_for_each_safe(ptr, next, &ac->port[dir].mem_map_handle) {\n"
                "\t\tbuf_node = list_entry(ptr, struct asm_buffer_node,\n"
                "\t\t\t\t\t\tlist);\n"
                "\t\tif ((mem_unmap.mem_map_handle &&\n"
                "\t\t     buf_node->mmap_hdl == mem_unmap.mem_map_handle) ||\n"
                "\t\t    buf_node->buf_phys_addr == buf_add) {\n"
                "\t\t\tlist_del(&buf_node->list);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t}\n"
                "\t}\n"
                "\treturn rc;\n"
                "}\n"
                "EXPORT_SYMBOL(q6asm_memory_unmap);\n",
            ),
            (
                "\tstruct asm_buffer_node *buffer_node = NULL;\n"
                "\tint\trc = 0;\n"
                "\tint    i = 0;\n",
                "\tstruct asm_buffer_node **buffer_nodes = NULL;\n"
                "\tint\trc = 0;\n"
                "\tint    i = 0;\n",
            ),
            (
                "\tbuffer_node = kzalloc(sizeof(struct asm_buffer_node) * bufcnt,\n"
                "\t\t\t\tGFP_KERNEL);\n"
                "\tif (!buffer_node)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tmmap_region_cmd = kzalloc(cmd_size, GFP_KERNEL);\n"
                "\tif (mmap_region_cmd == NULL) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tkfree(buffer_node);\n"
                "\t\tbuffer_node = NULL;\n"
                "\t\treturn rc;\n"
                "\t}\n",
                "\tbuffer_nodes = kcalloc(bufcnt, sizeof(*buffer_nodes), GFP_KERNEL);\n"
                "\tif (!buffer_nodes)\n"
                "\t\treturn -ENOMEM;\n"
                "\tfor (i = 0; i < bufcnt; i++) {\n"
                "\t\tbuffer_nodes[i] = kzalloc(sizeof(struct asm_buffer_node),\n"
                "\t\t\t\t\t  GFP_KERNEL);\n"
                "\t\tif (!buffer_nodes[i]) {\n"
                "\t\t\twhile (--i >= 0)\n"
                "\t\t\t\tkfree(buffer_nodes[i]);\n"
                "\t\t\tkfree(buffer_nodes);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tmmap_region_cmd = kzalloc(cmd_size, GFP_KERNEL);\n"
                "\tif (mmap_region_cmd == NULL) {\n"
                "\t\trc = -EINVAL;\n"
                "\t\tfor (i = 0; i < bufcnt; i++)\n"
                "\t\t\tkfree(buffer_nodes[i]);\n"
                "\t\tkfree(buffer_nodes);\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\trc = apr_send_pkt(ac->mmap_apr, (uint32_t *) mmap_region_cmd);\n"
                "\tif (rc < 0) {\n"
                '\t\tpr_err("%s: mmap_regions op[0x%x]rc[%d]\\n", __func__,\n'
                "\t\t\t\t\tmmap_regions->hdr.opcode, rc);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tkfree(buffer_node);\n"
                "\t\tbuffer_node = NULL;\n"
                "\t\tgoto fail_cmd;\n"
                "\t}\n"
                "\n"
                "\trc = wait_event_timeout(ac->mem_wait,\n"
                "\t\t\t(atomic_read(&ac->mem_state) >= 0 &&\n"
                "\t\t\t ac->port[dir].tmp_hdl),\n"
                "\t\t\tmsecs_to_jiffies(TIMEOUT_MS));\n"
                "\tif (!rc) {\n"
                '\t\tpr_err("%s: timeout. waited for memory_map\\n", __func__);\n'
                "\t\trc = -ETIMEDOUT;\n"
                "\t\tkfree(buffer_node);\n"
                "\t\tbuffer_node = NULL;\n"
                "\t\tgoto fail_cmd;\n"
                "\t}\n"
                "\tif (atomic_read(&ac->mem_state) > 0) {\n"
                '\t\tpr_err("%s DSP returned error for memory_map [%s]\\n",\n'
                "\t\t\t__func__, adsp_err_get_err_str(\n"
                "\t\t\tatomic_read(&ac->mem_state)));\n"
                "\t\trc = adsp_err_get_lnx_err_code(\n"
                "\t\t\tatomic_read(&ac->mem_state));\n"
                "\t\tkfree(buffer_node);\n"
                "\t\tbuffer_node = NULL;\n"
                "\t\tgoto fail_cmd;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < bufcnt; i++) {\n"
                "\t\tab = &port->buf[i];\n"
                "\t\tbuffer_node[i].buf_phys_addr = ab->phys;\n"
                "\t\tbuffer_node[i].mmap_hdl = ac->port[dir].tmp_hdl;\n"
                "\t\tlist_add_tail(&buffer_node[i].list,\n"
                "\t\t\t&ac->port[dir].mem_map_handle);\n"
                '\t\tpr_debug("%s: i=%d, bufadd[i] = 0x%pK, maphdl[i] = 0x%x\\n",\n'
                "\t\t\t__func__, i, &buffer_node[i].buf_phys_addr,\n"
                "\t\t\tbuffer_node[i].mmap_hdl);\n"
                "\t}\n"
                "\tac->port[dir].tmp_hdl = 0;\n"
                "\trc = 0;\n"
                "fail_cmd:\n"
                "\tmutex_unlock(&ac->cmd_lock);\n"
                "\tkfree(mmap_region_cmd);\n"
                "\tmmap_region_cmd = NULL;\n"
                "\treturn rc;\n",
                "\trc = apr_send_pkt(ac->mmap_apr, (uint32_t *) mmap_region_cmd);\n"
                "\tif (rc < 0) {\n"
                '\t\tpr_err("%s: mmap_regions op[0x%x]rc[%d]\\n", __func__,\n'
                "\t\t\t\t\tmmap_regions->hdr.opcode, rc);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto fail_nodes;\n"
                "\t}\n"
                "\n"
                "\trc = wait_event_timeout(ac->mem_wait,\n"
                "\t\t\t(atomic_read(&ac->mem_state) >= 0 &&\n"
                "\t\t\t ac->port[dir].tmp_hdl),\n"
                "\t\t\tmsecs_to_jiffies(TIMEOUT_MS));\n"
                "\tif (!rc) {\n"
                '\t\tpr_err("%s: timeout. waited for memory_map\\n", __func__);\n'
                "\t\trc = -ETIMEDOUT;\n"
                "\t\tgoto fail_nodes;\n"
                "\t}\n"
                "\tif (atomic_read(&ac->mem_state) > 0) {\n"
                '\t\tpr_err("%s DSP returned error for memory_map [%s]\\n",\n'
                "\t\t\t__func__, adsp_err_get_err_str(\n"
                "\t\t\tatomic_read(&ac->mem_state)));\n"
                "\t\trc = adsp_err_get_lnx_err_code(\n"
                "\t\t\tatomic_read(&ac->mem_state));\n"
                "\t\tgoto fail_nodes;\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < bufcnt; i++) {\n"
                "\t\tab = &port->buf[i];\n"
                "\t\tbuffer_nodes[i]->buf_phys_addr = ab->phys;\n"
                "\t\tbuffer_nodes[i]->mmap_hdl = ac->port[dir].tmp_hdl;\n"
                "\t\tlist_add_tail(&buffer_nodes[i]->list,\n"
                "\t\t\t&ac->port[dir].mem_map_handle);\n"
                '\t\tpr_debug("%s: i=%d, bufadd[i] = 0x%pK, maphdl[i] = 0x%x\\n",\n'
                "\t\t\t__func__, i, &buffer_nodes[i]->buf_phys_addr,\n"
                "\t\t\tbuffer_nodes[i]->mmap_hdl);\n"
                "\t}\n"
                "\tac->port[dir].tmp_hdl = 0;\n"
                "\tkfree(buffer_nodes);\n"
                "\trc = 0;\n"
                "\tgoto fail_cmd;\n"
                "fail_nodes:\n"
                "\tfor (i = 0; i < bufcnt; i++)\n"
                "\t\tkfree(buffer_nodes[i]);\n"
                "\tkfree(buffer_nodes);\n"
                "fail_cmd:\n"
                "\tmutex_unlock(&ac->cmd_lock);\n"
                "\tkfree(mmap_region_cmd);\n"
                "\tmmap_region_cmd = NULL;\n"
                "\treturn rc;\n",
            ),
            (
                "fail_cmd:\n"
                "\tlist_for_each_safe(ptr, next, &ac->port[dir].mem_map_handle) {\n"
                "\t\tbuf_node = list_entry(ptr, struct asm_buffer_node,\n"
                "\t\t\t\t\t\tlist);\n"
                "\t\tif (buf_node->buf_phys_addr == buf_add) {\n"
                "\t\t\tlist_del(&buf_node->list);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\tbuf_node = NULL;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n",
                "fail_cmd:\n"
                "\tlist_for_each_safe(ptr, next, &ac->port[dir].mem_map_handle) {\n"
                "\t\tbuf_node = list_entry(ptr, struct asm_buffer_node,\n"
                "\t\t\t\t\t\tlist);\n"
                "\t\tif ((mem_unmap.mem_map_handle &&\n"
                "\t\t     buf_node->mmap_hdl == mem_unmap.mem_map_handle) ||\n"
                "\t\t    buf_node->buf_phys_addr == buf_add) {\n"
                "\t\t\tlist_del(&buf_node->list);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\tbuf_node = NULL;\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )

    # [AUD-2] msm-lsm-client.c:
    # - Keep prtd->event_lock held across memcpy from event_status/det_event
    #   to prevent concurrent krealloc() UAF/OOB in lsm_event_handler().
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-lsm-client.c",
        "/* COS17_R2_LSM_EVENT_LOCK_FIX */",
        "msm-lsm-client.c keep event_lock held across event_status/det_event payload memcpy",
        [
            (
                "\t\t\tspin_lock_irqsave(&prtd->event_lock, flags);\n"
                "\n"
                "\t\t\tif (prtd->event_status) {\n"
                "\t\t\t\tpayload_size = prtd->event_status->payload_size;\n"
                "\t\t\t\tts_lsw = prtd->event_status->timestamp_lsw;\n"
                "\t\t\t\tts_msw = prtd->event_status->timestamp_msw;\n"
                "\t\t\t\tstatus = prtd->event_status->status;\n"
                "\t\t\t\tspin_unlock_irqrestore(&prtd->event_lock,\n"
                "\t\t\t\t\t\t       flags);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tspin_unlock_irqrestore(&prtd->event_lock,\n"
                "\t\t\t\t\t\t       flags);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tdev_err(rtd->dev,\n"
                '\t\t\t\t\t"%s: prtd->event_status is NULL\\n",\n'
                "\t\t\t\t\t__func__);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (cmd == SNDRV_LSM_EVENT_STATUS) {\n"
                "\t\t\t\tstruct snd_lsm_event_status *user = arg;\n"
                "\n"
                "\t\t\t\tif (user->payload_size < payload_size) {\n"
                "\t\t\t\t\tdev_dbg(rtd->dev,\n"
                '\t\t\t\t\t\t"%s: provided %d bytes isn\'t enough, needs %d bytes\\n",\n'
                "\t\t\t\t\t\t__func__, user->payload_size,\n"
                "\t\t\t\t\t\tpayload_size);\n"
                "\t\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\tuser->status = status;\n"
                "\t\t\t\t\tuser->payload_size = payload_size;\n"
                "\t\t\t\t\tmemcpy(user->payload,\n"
                "\t\t\t\t\t\tprtd->event_status->payload,\n"
                "\t\t\t\t\t\tpayload_size);\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tstruct snd_lsm_event_status_v3 *user_v3 = arg;\n"
                "\n"
                "\t\t\t\tif (user_v3->payload_size < payload_size) {\n"
                "\t\t\t\t\tdev_dbg(rtd->dev,\n"
                '\t\t\t\t\t\t"%s: provided %d bytes isn\'t enough, needs %d bytes\\n",\n'
                "\t\t\t\t\t\t__func__, user_v3->payload_size,\n"
                "\t\t\t\t\t\tpayload_size);\n"
                "\t\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\tuser_v3->timestamp_lsw = ts_lsw;\n"
                "\t\t\t\t\tuser_v3->timestamp_msw = ts_msw;\n"
                "\t\t\t\t\tuser_v3->status = status;\n"
                "\t\t\t\t\tuser_v3->payload_size = payload_size;\n"
                "\t\t\t\t\tmemcpy(user_v3->payload,\n"
                "\t\t\t\t\t\tprtd->event_status->payload,\n"
                "\t\t\t\t\t\tpayload_size);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n",
                "\t\t\tspin_lock_irqsave(&prtd->event_lock, flags); /* COS17_R2_LSM_EVENT_LOCK_FIX */\n"
                "\n"
                "\t\t\tif (!prtd->event_status) {\n"
                "\t\t\t\tspin_unlock_irqrestore(&prtd->event_lock,\n"
                "\t\t\t\t\t\t       flags);\n"
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tdev_err(rtd->dev,\n"
                '\t\t\t\t\t"%s: prtd->event_status is NULL\\n",\n'
                "\t\t\t\t\t__func__);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tpayload_size = prtd->event_status->payload_size;\n"
                "\t\t\tts_lsw = prtd->event_status->timestamp_lsw;\n"
                "\t\t\tts_msw = prtd->event_status->timestamp_msw;\n"
                "\t\t\tstatus = prtd->event_status->status;\n"
                "\n"
                "\t\t\tif (cmd == SNDRV_LSM_EVENT_STATUS) {\n"
                "\t\t\t\tstruct snd_lsm_event_status *user = arg;\n"
                "\n"
                "\t\t\t\tif (user->payload_size < payload_size) {\n"
                "\t\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\tuser->status = status;\n"
                "\t\t\t\t\tuser->payload_size = payload_size;\n"
                "\t\t\t\t\tmemcpy(user->payload,\n"
                "\t\t\t\t\t\tprtd->event_status->payload,\n"
                "\t\t\t\t\t\tpayload_size);\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tstruct snd_lsm_event_status_v3 *user_v3 = arg;\n"
                "\n"
                "\t\t\t\tif (user_v3->payload_size < payload_size) {\n"
                "\t\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\t} else {\n"
                "\t\t\t\t\tuser_v3->timestamp_lsw = ts_lsw;\n"
                "\t\t\t\t\tuser_v3->timestamp_msw = ts_msw;\n"
                "\t\t\t\t\tuser_v3->status = status;\n"
                "\t\t\t\t\tuser_v3->payload_size = payload_size;\n"
                "\t\t\t\t\tmemcpy(user_v3->payload,\n"
                "\t\t\t\t\t\tprtd->event_status->payload,\n"
                "\t\t\t\t\t\tpayload_size);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\tspin_unlock_irqrestore(&prtd->event_lock, flags);\n"
                "\t\t\tif (rc == -ENOMEM)\n"
                "\t\t\t\tdev_dbg(rtd->dev,\n"
                '\t\t\t\t\t"%s: provided buffer isn\'t enough, needs %d bytes\\n",\n'
                "\t\t\t\t\t__func__, payload_size);\n",
            ),
            (
                "\t\t\tspin_lock_irqsave(&prtd->event_lock, flags);\n"
                "\n"
                "\t\t\tif (prtd->det_event) {\n"
                "\t\t\t\tpayload_size = prtd->det_event->payload_size;\n"
                "\t\t\t\tstatus = prtd->det_event->status;\n"
                "\t\t\t\tspin_unlock_irqrestore(&prtd->event_lock,\n"
                "\t\t\t\t\t\t       flags);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tspin_unlock_irqrestore(&prtd->event_lock,\n"
                "\t\t\t\t\t\t       flags);\n"
                "\t\t\t\tdev_err(rtd->dev,\n"
                '\t\t\t\t\t"%s: %s: prtd->event_status is NULL\\n",\n'
                "\t\t\t\t\t__func__,\n"
                '\t\t\t\t\t"SNDRV_LSM_GENERIC_DET_EVENT");\n'
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (user->payload_size < payload_size) {\n"
                "\t\t\t\tdev_err(rtd->dev,\n"
                '\t\t\t\t\t"%s: provided %d bytes isn\'t enough, needs %d bytes\\n",\n'
                "\t\t\t\t\t__func__, user->payload_size,\n"
                "\t\t\t\t\tpayload_size);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tuser->status = status;\n"
                "\t\t\tuser->payload_size = payload_size;\n"
                "\t\t\tmemcpy(user->payload, prtd->det_event->payload,\n"
                "\t\t\t       payload_size);\n",
                "\t\t\tspin_lock_irqsave(&prtd->event_lock, flags);\n"
                "\n"
                "\t\t\tif (!prtd->det_event) {\n"
                "\t\t\t\tspin_unlock_irqrestore(&prtd->event_lock,\n"
                "\t\t\t\t\t\t       flags);\n"
                "\t\t\t\tdev_err(rtd->dev,\n"
                '\t\t\t\t\t"%s: %s: prtd->event_status is NULL\\n",\n'
                "\t\t\t\t\t__func__,\n"
                '\t\t\t\t\t"SNDRV_LSM_GENERIC_DET_EVENT");\n'
                "\t\t\t\trc = -EINVAL;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tpayload_size = prtd->det_event->payload_size;\n"
                "\t\t\tstatus = prtd->det_event->status;\n"
                "\t\t\tif (user->payload_size < payload_size) {\n"
                "\t\t\t\tspin_unlock_irqrestore(&prtd->event_lock,\n"
                "\t\t\t\t\t\t       flags);\n"
                "\t\t\t\tdev_err(rtd->dev,\n"
                '\t\t\t\t\t"%s: provided %d bytes isn\'t enough, needs %d bytes\\n",\n'
                "\t\t\t\t\t__func__, user->payload_size,\n"
                "\t\t\t\t\tpayload_size);\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tuser->status = status;\n"
                "\t\t\tuser->payload_size = payload_size;\n"
                "\t\t\tmemcpy(user->payload, prtd->det_event->payload,\n"
                "\t\t\t       payload_size);\n"
                "\t\t\tspin_unlock_irqrestore(&prtd->event_lock, flags);\n",
            ),
        ],
    )

    # [AUD-3] audio_utils_aio.c & q6audio_v2_aio.c:
    # - Use usr_evt instead of freed/recycled drv_evt after unlocking event_queue_lock.
    # - Splice out_queue/in_queue under dsp_lock before flushing nodes.
    # - Unpin ION region on error paths in audio_aio_buf_add_shared when paddr != 0.
    # - Zero-initialize union msm_audio_event_payload stack buffers before posting.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/audio_utils_aio.c",
        "/* COS17_R2_AUDIO_AIO_FIX */",
        "audio_utils_aio.c fix drv_evt UAF, unlocked queue flush UAF, ION refcnt leak, and stack infoleak",
        [
            (
                "\tunion msm_audio_event_payload event_payload;\n"
                "\tstruct audio_aio_buffer_node *used_buf;\n"
                "\n"
                "\t/* No active flush in progress */\n"
                "\tif (audio->wflush)\n"
                "\t\treturn;\n"
                "\n"
                "\tspin_lock_irqsave(&audio->dsp_lock, flags);\n",
                "\tunion msm_audio_event_payload event_payload = {}; /* COS17_R2_AUDIO_AIO_FIX */\n"
                "\tstruct audio_aio_buffer_node *used_buf;\n"
                "\n"
                "\tspin_lock_irqsave(&audio->dsp_lock, flags);\n"
                "\t/* No active flush in progress */\n"
                "\tif (audio->wflush) {\n"
                "\t\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "void audio_aio_async_out_flush(struct q6audio_aio *audio)\n"
                "{\n"
                "\tstruct audio_aio_buffer_node *buf_node;\n"
                "\tstruct list_head *ptr, *next;\n"
                "\tunion msm_audio_event_payload payload;\n"
                "\tunsigned long flags;\n"
                "\n"
                '\tpr_debug("%s[%pK}\\n", __func__, audio);\n'
                "\t/* EOS followed by flush, EOS response not guranteed, free EOS i/p\n"
                "\t * buffer\n"
                "\t */\n"
                "\tspin_lock_irqsave(&audio->dsp_lock, flags);\n"
                "\n"
                "\tif (audio->eos_flag && (audio->eos_write_payload.aio_buf.buf_addr)) {\n"
                '\t\tpr_debug("%s[%pK]: EOS followed by flush received,acknowledge eos i/p buffer immediately\\n",\n'
                "\t\t\t__func__, audio);\n"
                "\t\taudio_aio_post_event(audio, AUDIO_EVENT_WRITE_DONE,\n"
                "\t\t\t\taudio->eos_write_payload);\n"
                "\t\tmemset(&audio->eos_write_payload, 0,\n"
                "\t\t\tsizeof(union msm_audio_event_payload));\n"
                "\t}\n"
                "\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\tlist_for_each_safe(ptr, next, &audio->out_queue) {\n"
                "\t\tbuf_node = list_entry(ptr, struct audio_aio_buffer_node, list);\n"
                "\t\tlist_del(&buf_node->list);\n"
                "\t\tpayload.aio_buf = buf_node->buf;\n"
                "\t\taudio_aio_post_event(audio, AUDIO_EVENT_WRITE_DONE, payload);\n"
                "\t\tkfree(buf_node);\n"
                '\t\tpr_debug("%s[%pK]: Propagate WRITE_DONE during flush\\n",\n'
                "\t\t\t\t__func__, audio);\n"
                "\t}\n"
                "}\n"
                "\n"
                "void audio_aio_async_in_flush(struct q6audio_aio *audio)\n"
                "{\n"
                "\tstruct audio_aio_buffer_node *buf_node;\n"
                "\tstruct list_head *ptr, *next;\n"
                "\tunion msm_audio_event_payload payload;\n"
                "\n"
                '\tpr_debug("%s[%pK]\\n", __func__, audio);\n'
                "\tlist_for_each_safe(ptr, next, &audio->in_queue) {\n",
                "void audio_aio_async_out_flush(struct q6audio_aio *audio)\n"
                "{\n"
                "\tstruct audio_aio_buffer_node *buf_node;\n"
                "\tstruct list_head *ptr, *next;\n"
                "\tLIST_HEAD(flush_list);\n"
                "\tunion msm_audio_event_payload payload = {};\n"
                "\tunsigned long flags;\n"
                "\n"
                '\tpr_debug("%s[%pK}\\n", __func__, audio);\n'
                "\t/* EOS followed by flush, EOS response not guranteed, free EOS i/p\n"
                "\t * buffer\n"
                "\t */\n"
                "\tspin_lock_irqsave(&audio->dsp_lock, flags);\n"
                "\n"
                "\tif (audio->eos_flag && (audio->eos_write_payload.aio_buf.buf_addr)) {\n"
                '\t\tpr_debug("%s[%pK]: EOS followed by flush received,acknowledge eos i/p buffer immediately\\n",\n'
                "\t\t\t__func__, audio);\n"
                "\t\taudio_aio_post_event(audio, AUDIO_EVENT_WRITE_DONE,\n"
                "\t\t\t\taudio->eos_write_payload);\n"
                "\t\tmemset(&audio->eos_write_payload, 0,\n"
                "\t\t\tsizeof(union msm_audio_event_payload));\n"
                "\t}\n"
                "\tlist_splice_init(&audio->out_queue, &flush_list);\n"
                "\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\tlist_for_each_safe(ptr, next, &flush_list) {\n"
                "\t\tbuf_node = list_entry(ptr, struct audio_aio_buffer_node, list);\n"
                "\t\tlist_del(&buf_node->list);\n"
                "\t\tmemset(&payload, 0, sizeof(payload));\n"
                "\t\tpayload.aio_buf = buf_node->buf;\n"
                "\t\taudio_aio_post_event(audio, AUDIO_EVENT_WRITE_DONE, payload);\n"
                "\t\tkfree(buf_node);\n"
                '\t\tpr_debug("%s[%pK]: Propagate WRITE_DONE during flush\\n",\n'
                "\t\t\t\t__func__, audio);\n"
                "\t}\n"
                "}\n"
                "\n"
                "void audio_aio_async_in_flush(struct q6audio_aio *audio)\n"
                "{\n"
                "\tstruct audio_aio_buffer_node *buf_node;\n"
                "\tstruct list_head *ptr, *next;\n"
                "\tLIST_HEAD(flush_list);\n"
                "\tunion msm_audio_event_payload payload = {};\n"
                "\tunsigned long flags;\n"
                "\n"
                '\tpr_debug("%s[%pK]\\n", __func__, audio);\n'
                "\tspin_lock_irqsave(&audio->dsp_lock, flags);\n"
                "\tlist_splice_init(&audio->in_queue, &flush_list);\n"
                "\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\tlist_for_each_safe(ptr, next, &flush_list) {\n",
            ),
            (
                "\tif (drv_evt->event_type == AUDIO_EVENT_WRITE_DONE) {\n"
                '\t\tpr_debug("%s[%pK]:posted AUDIO_EVENT_WRITE_DONE to user\\n",\n'
                "\t\t\t__func__, audio);\n"
                "\t\tmutex_lock(&audio->write_lock);\n"
                "\t\taudio_aio_ion_fixup(audio, drv_evt->payload.aio_buf.buf_addr,\n"
                "\t\tdrv_evt->payload.aio_buf.buf_len, 0, 0);\n"
                "\t\tmutex_unlock(&audio->write_lock);\n"
                "\t} else if (drv_evt->event_type == AUDIO_EVENT_READ_DONE) {\n"
                '\t\tpr_debug("%s[%pK]:posted AUDIO_EVENT_READ_DONE to user\\n",\n'
                "\t\t\t__func__, audio);\n"
                "\t\tmutex_lock(&audio->read_lock);\n"
                "\t\taudio_aio_ion_fixup(audio, drv_evt->payload.aio_buf.buf_addr,\n"
                "\t\tdrv_evt->payload.aio_buf.buf_len, 0, 0);\n"
                "\t\tmutex_unlock(&audio->read_lock);\n"
                "\t}\n",
                "\tif (usr_evt->event_type == AUDIO_EVENT_WRITE_DONE) {\n"
                '\t\tpr_debug("%s[%pK]:posted AUDIO_EVENT_WRITE_DONE to user\\n",\n'
                "\t\t\t__func__, audio);\n"
                "\t\tmutex_lock(&audio->write_lock);\n"
                "\t\taudio_aio_ion_fixup(audio, usr_evt->event_payload.aio_buf.buf_addr,\n"
                "\t\tusr_evt->event_payload.aio_buf.buf_len, 0, 0);\n"
                "\t\tmutex_unlock(&audio->write_lock);\n"
                "\t} else if (usr_evt->event_type == AUDIO_EVENT_READ_DONE) {\n"
                '\t\tpr_debug("%s[%pK]:posted AUDIO_EVENT_READ_DONE to user\\n",\n'
                "\t\t\t__func__, audio);\n"
                "\t\tmutex_lock(&audio->read_lock);\n"
                "\t\taudio_aio_ion_fixup(audio, usr_evt->event_payload.aio_buf.buf_addr,\n"
                "\t\tusr_evt->event_payload.aio_buf.buf_len, 0, 0);\n"
                "\t\tmutex_unlock(&audio->read_lock);\n"
                "\t}\n",
            ),
            (
                "\t\tif (!buf_node->paddr ||\n"
                "\t\t\t(buf_node->paddr & 0x1) ||\n"
                "\t\t\t(!audio->feedback && !buf_node->buf.data_len)) {\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tret = extract_meta_out_info(audio, buf_node, 1);\n"
                "\t\tif (ret) {\n"
                '\t\t\tpr_debug("%s: extract meta failed with %d\\n",\n'
                "\t\t\t\t  __func__, ret);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
                "\t\tif (!buf_node->paddr ||\n"
                "\t\t\t(buf_node->paddr & 0x1) ||\n"
                "\t\t\t(!audio->feedback && !buf_node->buf.data_len)) {\n"
                "\t\t\tif (buf_node->paddr)\n"
                "\t\t\t\taudio_aio_ion_fixup(audio,\n"
                "\t\t\t\t\tbuf_node->buf.buf_addr,\n"
                "\t\t\t\t\tbuf_node->buf.buf_len, 0, 0);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tret = extract_meta_out_info(audio, buf_node, 1);\n"
                "\t\tif (ret) {\n"
                '\t\t\tpr_debug("%s: extract meta failed with %d\\n",\n'
                "\t\t\t\t  __func__, ret);\n"
                "\t\t\taudio_aio_ion_fixup(audio, buf_node->buf.buf_addr,\n"
                "\t\t\t\tbuf_node->buf.buf_len, 0, 0);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n",
            ),
            (
                "\t\t\t} else { /* Flush in progress, send back i/p\n"
                "\t\t\t\t  * EOS buffer as is\n"
                "\t\t\t\t  */\n"
                "\t\t\t\tunion msm_audio_event_payload event_payload;\n",
                "\t\t\t} else { /* Flush in progress, send back i/p\n"
                "\t\t\t\t  * EOS buffer as is\n"
                "\t\t\t\t  */\n"
                "\t\t\t\tunion msm_audio_event_payload event_payload = {};\n",
            ),
            (
                "\t\tif (!buf_node->paddr ||\n"
                "\t\t\t(buf_node->paddr & 0x1) ||\n"
                "\t\t\t(buf_node->buf.buf_len < PCM_BUFSZ_MIN)) {\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
                "\t\tif (!buf_node->paddr ||\n"
                "\t\t\t(buf_node->paddr & 0x1) ||\n"
                "\t\t\t(buf_node->buf.buf_len < PCM_BUFSZ_MIN)) {\n"
                "\t\t\tif (buf_node->paddr)\n"
                "\t\t\t\taudio_aio_ion_fixup(audio,\n"
                "\t\t\t\t\tbuf_node->buf.buf_addr,\n"
                "\t\t\t\t\tbuf_node->buf.buf_len, 0, 0);\n"
                "\t\t\tkfree(buf_node);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n",
            ),
            (
                "\t\telse {\n"
                "\t\t\tunion msm_audio_event_payload event_payload;\n"
                "\n"
                "\t\t\tevent_payload.aio_buf = buf_node->buf;\n",
                "\t\telse {\n"
                "\t\t\tunion msm_audio_event_payload event_payload = {};\n"
                "\n"
                "\t\t\tevent_payload.aio_buf = buf_node->buf;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/dsp/codecs/q6audio_v2_aio.c",
        "/* COS17_R2_Q6AUDIO_AIO_FIX */",
        "q6audio_v2_aio.c zero-init event_payload stack unions and check rflush under dsp_lock",
        [
            (
                "\tstruct q6audio_aio *audio = (struct q6audio_aio *)priv;\n"
                "\tunion msm_audio_event_payload e_payload;\n",
                "\tstruct q6audio_aio *audio = (struct q6audio_aio *)priv; /* COS17_R2_Q6AUDIO_AIO_FIX */\n"
                "\tunion msm_audio_event_payload e_payload = {};\n",
            ),
            (
                "\tunsigned long flags;\n"
                "\tunion msm_audio_event_payload event_payload;\n"
                "\tstruct audio_aio_buffer_node *filled_buf;\n"
                "\tint ret;\n"
                "\n"
                '\tpr_debug("%s\\n", __func__);\n'
                "\n"
                "\t/* No active flush in progress */\n"
                "\tif (audio->rflush)\n"
                "\t\treturn;\n"
                "\n"
                "\t/* Statistics of read */\n"
                "\tatomic_add(payload[4], &audio->in_bytes);\n"
                "\tatomic_add(payload[9], &audio->in_samples);\n"
                "\n"
                "\tspin_lock_irqsave(&audio->dsp_lock, flags);\n",
                "\tunsigned long flags;\n"
                "\tunion msm_audio_event_payload event_payload = {};\n"
                "\tstruct audio_aio_buffer_node *filled_buf;\n"
                "\tint ret;\n"
                "\n"
                '\tpr_debug("%s\\n", __func__);\n'
                "\n"
                "\tspin_lock_irqsave(&audio->dsp_lock, flags);\n"
                "\t/* No active flush in progress */\n"
                "\tif (audio->rflush) {\n"
                "\t\tspin_unlock_irqrestore(&audio->dsp_lock, flags);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* Statistics of read */\n"
                "\tatomic_add(payload[4], &audio->in_bytes);\n"
                "\tatomic_add(payload[9], &audio->in_samples);\n",
            ),
        ],
    )

    # [AUD-4] msm-pcm-q6-noirq.c: take dma_buf ref BEFORE dma_buf_fd()
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-pcm-q6-noirq.c",
        "/* COS17_R2_PCM_NOIRQ_DMABUF_FIX */",
        "msm-pcm-q6-noirq.c call get_dma_buf before dma_buf_fd to eliminate fd close/dup2 race",
        [
            (
                "\tstruct dma_buf *buf = NULL;\n"
                "\tint rc = 0;\n",
                "\tint rc = 0; /* COS17_R2_PCM_NOIRQ_DMABUF_FIX */\n",
            ),
            (
                "\tmmap_fd->fd = dma_buf_fd(ab->dma_buf, O_CLOEXEC);\n"
                "\tif (mmap_fd->fd < 0) {\n"
                '\t\tpr_err("%s: dma_buf_fd failed, fd:%d\\n",\n'
                "\t\t\t__func__, mmap_fd->fd);\n"
                "\t\trc = -EFAULT;\n"
                "\t\tgoto buf_fd_fail;\n"
                "\t}\n"
                "\tmmap_fd->dir = dir;\n"
                "\tmmap_fd->actual_size = ab->actual_size;\n"
                "\tmmap_fd->size = ab->size;\n"
                "\n"
                "\tbuf = dma_buf_get(mmap_fd->fd);\n"
                "\tif (IS_ERR_OR_NULL(buf)) {\n"
                '\t\tpr_err("%s: dma_buf_get failed, fd:%d\\n",\n'
                "\t\t\t__func__, mmap_fd->fd);\n"
                "\t\trc = -EINVAL;\n"
                "\t}\n",
                "\tget_dma_buf(ab->dma_buf);\n"
                "\tmmap_fd->fd = dma_buf_fd(ab->dma_buf, O_CLOEXEC);\n"
                "\tif (mmap_fd->fd < 0) {\n"
                "\t\tdma_buf_put(ab->dma_buf);\n"
                '\t\tpr_err("%s: dma_buf_fd failed, fd:%d\\n",\n'
                "\t\t\t__func__, mmap_fd->fd);\n"
                "\t\trc = -EFAULT;\n"
                "\t\tgoto buf_fd_fail;\n"
                "\t}\n"
                "\tmmap_fd->dir = dir;\n"
                "\tmmap_fd->actual_size = ab->actual_size;\n"
                "\tmmap_fd->size = ab->size;\n",
            ),
        ],
    )

    # [AUD-5] msm-compress-q6-v2.c: fix probe leak & remove UAF/NULL deref ordering
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-compress-q6-v2.c",
        "/* COS17_R2_MSM_COMPR_TEARDOWN_FIX */",
        "msm-compress-q6-v2.c fix probe error leak and unregister component before freeing pdata",
        [
            (
                "static int msm_compr_dev_probe(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct msm_compr_pdata *pdata = NULL;\n"
                "\n"
                '\tpr_debug("%s: dev name %s\\n", __func__, dev_name(&pdev->dev));\n'
                "\tpdata = (struct msm_compr_pdata *)\n"
                "\t\t\tkzalloc(sizeof(*pdata), GFP_KERNEL);\n"
                "\tif (!pdata)\n"
                "\t\treturn -ENOMEM;\n"
                "\tmutex_init(&pdata->lock);\n"
                "\tdev_set_drvdata(&pdev->dev, pdata);\n"
                "\n"
                "\treturn snd_soc_register_component(&pdev->dev,\n"
                "\t\t\t\t\t&msm_soc_component, NULL, 0);\n"
                "}\n"
                "\n"
                "static int msm_compr_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tstruct msm_compr_pdata *pdata = NULL;\n"
                "\n"
                "\tpdata = dev_get_drvdata(&pdev->dev);\n"
                "\tif (pdata) {\n"
                "\t\tfor (i = 0; i < MSM_FRONTEND_DAI_MM_SIZE; i++)\n"
                "\t\t\tkfree(pdata->chmixer_pspd[i]);\n"
                "\t}\n"
                "\tmutex_destroy(&pdata->lock);\n"
                "\tkfree(pdata);\n"
                "\n"
                "\tsnd_soc_unregister_component(&pdev->dev);\n"
                "\treturn 0;\n"
                "}\n",
                "static int msm_compr_dev_probe(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct msm_compr_pdata *pdata = NULL; /* COS17_R2_MSM_COMPR_TEARDOWN_FIX */\n"
                "\tint rc;\n"
                "\n"
                '\tpr_debug("%s: dev name %s\\n", __func__, dev_name(&pdev->dev));\n'
                "\tpdata = (struct msm_compr_pdata *)\n"
                "\t\t\tkzalloc(sizeof(*pdata), GFP_KERNEL);\n"
                "\tif (!pdata)\n"
                "\t\treturn -ENOMEM;\n"
                "\tmutex_init(&pdata->lock);\n"
                "\tdev_set_drvdata(&pdev->dev, pdata);\n"
                "\n"
                "\trc = snd_soc_register_component(&pdev->dev,\n"
                "\t\t\t\t\t&msm_soc_component, NULL, 0);\n"
                "\tif (rc) {\n"
                "\t\tdev_set_drvdata(&pdev->dev, NULL);\n"
                "\t\tmutex_destroy(&pdata->lock);\n"
                "\t\tkfree(pdata);\n"
                "\t}\n"
                "\treturn rc;\n"
                "}\n"
                "\n"
                "static int msm_compr_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tint i = 0;\n"
                "\tstruct msm_compr_pdata *pdata = NULL;\n"
                "\n"
                "\tsnd_soc_unregister_component(&pdev->dev);\n"
                "\tpdata = dev_get_drvdata(&pdev->dev);\n"
                "\tif (pdata) {\n"
                "\t\tfor (i = 0; i < MSM_FRONTEND_DAI_MM_SIZE; i++)\n"
                "\t\t\tkfree(pdata->chmixer_pspd[i]);\n"
                "\t\tmutex_destroy(&pdata->lock);\n"
                "\t\tkfree(pdata);\n"
                "\t\tdev_set_drvdata(&pdev->dev, NULL);\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # [AUD-6] msm-pcm-routing-v2.c: cancel_delayed_work_sync outside mutex before mutex_destroy
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/msm-pcm-routing-v2.c",
        "/* COS17_R2_ASRC_DRIFT_DEINIT_FIX */",
        "msm-pcm-routing-v2.c call cancel_delayed_work_sync outside lock before mutex_destroy in asrc_drift_deinit",
        [
            (
                "\tfor (; i < DRIFT_SRC_MAX; ++i) {\n"
                "\t\tmutex_lock(&asrc_cfg[i].lock);\n"
                "\n"
                "\t\tcancel_delayed_work(&asrc_cfg[i].drift_work);\n"
                "\n"
                "\t\tlist_for_each_safe(ptr, next, &asrc_cfg[i].modules) {\n"
                "\t\t\tconfig_node = list_entry(ptr,\n"
                "\t\t\t\t\tstruct asrc_module_config_node, list);\n"
                "\t\t\tlist_del_init(&config_node->list);\n"
                "\t\t\tkfree(config_node);\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&asrc_cfg[i].lock);\n"
                "\n"
                "\t\tmutex_destroy(&asrc_cfg[i].lock);\n"
                "\t}\n",
                "\tfor (; i < DRIFT_SRC_MAX; ++i) { /* COS17_R2_ASRC_DRIFT_DEINIT_FIX */\n"
                "\t\tmutex_lock(&asrc_cfg[i].lock);\n"
                "\t\tlist_for_each_safe(ptr, next, &asrc_cfg[i].modules) {\n"
                "\t\t\tconfig_node = list_entry(ptr,\n"
                "\t\t\t\t\tstruct asrc_module_config_node, list);\n"
                "\t\t\tlist_del_init(&config_node->list);\n"
                "\t\t\tkfree(config_node);\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&asrc_cfg[i].lock);\n"
                "\n"
                "\t\tcancel_delayed_work_sync(&asrc_cfg[i].drift_work);\n"
                "\t\tmutex_destroy(&asrc_cfg[i].lock);\n"
                "\t}\n",
            ),
        ],
    )

    # [AUD-7] Bolero codec macros (bolero-cdc, rx-macro, tx-macro, va-macro, wsa-macro):
    # - Cancel add_child_devices_work synchronously before tearing down children/mutexes.
    # - Fix UAF in tx-macro and va-macro freeing swr_ctrl_data before platform_device_unregister
    #   and tx-macro destroying mutexes before bolero_unregister_macro.
    # - Free leaked swr_ctrl_data in wsa-macro.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/bolero/bolero-cdc.c",
        "/* COS17_R2_BOLERO_REMOVE_FIX */",
        "bolero-cdc.c cancel bolero_add_child_devices_work before teardown",
        [
            (
                "\tif (!priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tof_platform_depopulate(&pdev->dev);\n",
                "\tif (!priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcancel_work_sync(&priv->bolero_add_child_devices_work); /* COS17_R2_BOLERO_REMOVE_FIX */\n"
                "\tof_platform_depopulate(&pdev->dev);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/bolero/rx-macro.c",
        "/* COS17_R2_RX_MACRO_REMOVE_FIX */",
        "rx-macro.c cancel rx_macro_add_child_devices_work before teardown",
        [
            (
                "\tif (!rx_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (count = 0; count < rx_priv->child_count &&\n",
                "\tif (!rx_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcancel_work_sync(&rx_priv->rx_macro_add_child_devices_work); /* COS17_R2_RX_MACRO_REMOVE_FIX */\n"
                "\tfor (count = 0; count < rx_priv->child_count &&\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/bolero/tx-macro.c",
        "/* COS17_R2_TX_MACRO_REMOVE_FIX */",
        "tx-macro.c fix cancel_work_sync, swr_ctrl_data UAF, and bolero_unregister_macro ordering",
        [
            (
                "\tif (tx_priv->is_used_tx_swr_gpio) {\n"
                "\t\tif (tx_priv->swr_ctrl_data)\n"
                "\t\t\tkfree(tx_priv->swr_ctrl_data);\n"
                "\t\tfor (count = 0; count < tx_priv->child_count &&\n"
                "\t\t\tcount < TX_MACRO_CHILD_DEVICES_MAX; count++)\n"
                "\t\t\tplatform_device_unregister(\n"
                "\t\t\t\ttx_priv->pdev_child_devices[count]);\n"
                "\t}\n"
                "\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\tpm_runtime_set_suspended(&pdev->dev);\n"
                "\tmutex_destroy(&tx_priv->mclk_lock);\n"
                "\tif (tx_priv->is_used_tx_swr_gpio)\n"
                "\t\tmutex_destroy(&tx_priv->swr_clk_lock);\n"
                "\tbolero_unregister_macro(&pdev->dev, TX_MACRO);\n",
                "\tif (tx_priv->is_used_tx_swr_gpio) { /* COS17_R2_TX_MACRO_REMOVE_FIX */\n"
                "\t\tcancel_work_sync(&tx_priv->tx_macro_add_child_devices_work);\n"
                "\t\tfor (count = 0; count < tx_priv->child_count &&\n"
                "\t\t\tcount < TX_MACRO_CHILD_DEVICES_MAX; count++)\n"
                "\t\t\tplatform_device_unregister(\n"
                "\t\t\t\ttx_priv->pdev_child_devices[count]);\n"
                "\t\tkfree(tx_priv->swr_ctrl_data);\n"
                "\t\ttx_priv->swr_ctrl_data = NULL;\n"
                "\t}\n"
                "\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\tpm_runtime_set_suspended(&pdev->dev);\n"
                "\tbolero_unregister_macro(&pdev->dev, TX_MACRO);\n"
                "\tmutex_destroy(&tx_priv->mclk_lock);\n"
                "\tif (tx_priv->is_used_tx_swr_gpio)\n"
                "\t\tmutex_destroy(&tx_priv->swr_clk_lock);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/bolero/va-macro.c",
        "/* COS17_R2_VA_MACRO_REMOVE_FIX */",
        "va-macro.c fix cancel_work_sync and swr_ctrl_data UAF ordering",
        [
            (
                "\tif (va_priv->is_used_va_swr_gpio) {\n"
                "\t\tif (va_priv->swr_ctrl_data)\n"
                "\t\t\tkfree(va_priv->swr_ctrl_data);\n"
                "\t\tfor (count = 0; count < va_priv->child_count &&\n"
                "\t\t\tcount < VA_MACRO_CHILD_DEVICES_MAX; count++)\n"
                "\t\t\tplatform_device_unregister(\n"
                "\t\t\t\tva_priv->pdev_child_devices[count]);\n"
                "\t}\n",
                "\tif (va_priv->is_used_va_swr_gpio) { /* COS17_R2_VA_MACRO_REMOVE_FIX */\n"
                "\t\tcancel_work_sync(&va_priv->va_macro_add_child_devices_work);\n"
                "\t\tfor (count = 0; count < va_priv->child_count &&\n"
                "\t\t\tcount < VA_MACRO_CHILD_DEVICES_MAX; count++)\n"
                "\t\t\tplatform_device_unregister(\n"
                "\t\t\t\tva_priv->pdev_child_devices[count]);\n"
                "\t\tkfree(va_priv->swr_ctrl_data);\n"
                "\t\tva_priv->swr_ctrl_data = NULL;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/audio/asoc/codecs/bolero/wsa-macro.c",
        "/* COS17_R2_WSA_MACRO_REMOVE_FIX */",
        "wsa-macro.c cancel add_child_devices_work and free swr_ctrl_data on remove",
        [
            (
                "\tif (!wsa_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfor (count = 0; count < wsa_priv->child_count &&\n"
                "\t\tcount < WSA_MACRO_CHILD_DEVICES_MAX; count++)\n"
                "\t\tplatform_device_unregister(wsa_priv->pdev_child_devices[count]);\n"
                "\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\tpm_runtime_set_suspended(&pdev->dev);\n"
                "\tbolero_unregister_macro(&pdev->dev, WSA_MACRO);\n"
                "\tmutex_destroy(&wsa_priv->mclk_lock);\n"
                "\tmutex_destroy(&wsa_priv->swr_clk_lock);\n",
                "\tif (!wsa_priv)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tcancel_work_sync(&wsa_priv->wsa_macro_add_child_devices_work); /* COS17_R2_WSA_MACRO_REMOVE_FIX */\n"
                "\tfor (count = 0; count < wsa_priv->child_count &&\n"
                "\t\tcount < WSA_MACRO_CHILD_DEVICES_MAX; count++)\n"
                "\t\tplatform_device_unregister(wsa_priv->pdev_child_devices[count]);\n"
                "\n"
                "\tpm_runtime_disable(&pdev->dev);\n"
                "\tpm_runtime_set_suspended(&pdev->dev);\n"
                "\tbolero_unregister_macro(&pdev->dev, WSA_MACRO);\n"
                "\tmutex_destroy(&wsa_priv->mclk_lock);\n"
                "\tmutex_destroy(&wsa_priv->swr_clk_lock);\n"
                "\tkfree(wsa_priv->swr_ctrl_data);\n"
                "\twsa_priv->swr_ctrl_data = NULL;\n",
            ),
        ],
    )

    # =========================================================================
    # 4. VIDEO (techpack/video/msm/vidc/)
    # =========================================================================

    # [VID-1] msm_smem.c:
    # - Set rc = -EINVAL when iova truncation occurs.
    # - Release IOMMU mapping via msm_dma_put_device_address() on truncation or
    #   dma_buf_vmap failure, and clear mem->dma_buf/mem->device_addr.
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_smem.c",
        "/* COS17_R2_VIDC_SMEM_UNWIND_FIX */",
        "msm_smem.c fix silent return 0 on iova truncation and leaked IOMMU mapping in alloc_dma_mem",
        [
            (
                "\tmem->device_addr = (u32)iova;\n"
                "\tif ((dma_addr_t)mem->device_addr != iova) {\n"
                '\t\ts_vpr_e(sid, "iova(%pa) truncated to %#x",\n'
                "\t\t\t&iova, mem->device_addr);\n"
                "\t\tgoto fail_device_address;\n"
                "\t}\n"
                "\n"
                "\tif (map_kernel) {\n"
                "\t\tdma_buf_begin_cpu_access(dbuf, DMA_BIDIRECTIONAL);\n"
                "\t\tmem->kvaddr = dma_buf_vmap(dbuf);\n"
                "\t\tif (!mem->kvaddr) {\n"
                '\t\t\ts_vpr_e(sid, "Failed to map shared mem in kernel\\n");\n'
                "\t\t\trc = -EIO;\n"
                "\t\t\tgoto fail_map;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\ts_vpr_h(sid,\n"
                '\t\t"%s: dma_buf = %pK, inode = %lu, ref = %ld, device_addr = %x, size = %d, kvaddr = %pK, buffer_type = %#x, flags = %#lx\\n",\n'
                "\t\t__func__, mem->dma_buf, (dbuf ? file_inode(dbuf->file)->i_ino : -1),\n"
                "\t\t(dbuf ? file_count(dbuf->file) : -1), mem->device_addr, mem->size,\n"
                "\t\tmem->kvaddr, mem->buffer_type, mem->flags);\n"
                "\treturn rc;\n"
                "\n"
                "fail_map:\n"
                "\tif (map_kernel)\n"
                "\t\tdma_buf_end_cpu_access(dbuf, DMA_BIDIRECTIONAL);\n"
                "fail_device_address:\n"
                "\tdma_buf_put(dbuf);\n"
                "fail_shared_mem_alloc:\n"
                "\treturn rc;\n",
                "\tmem->device_addr = (u32)iova; /* COS17_R2_VIDC_SMEM_UNWIND_FIX */\n"
                "\tif ((dma_addr_t)mem->device_addr != iova) {\n"
                '\t\ts_vpr_e(sid, "iova(%pa) truncated to %#x",\n'
                "\t\t\t&iova, mem->device_addr);\n"
                "\t\trc = -EINVAL;\n"
                "\t\tgoto fail_put_device_address;\n"
                "\t}\n"
                "\n"
                "\tif (map_kernel) {\n"
                "\t\tdma_buf_begin_cpu_access(dbuf, DMA_BIDIRECTIONAL);\n"
                "\t\tmem->kvaddr = dma_buf_vmap(dbuf);\n"
                "\t\tif (!mem->kvaddr) {\n"
                '\t\t\ts_vpr_e(sid, "Failed to map shared mem in kernel\\n");\n'
                "\t\t\trc = -EIO;\n"
                "\t\t\tgoto fail_map;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\ts_vpr_h(sid,\n"
                '\t\t"%s: dma_buf = %pK, inode = %lu, ref = %ld, device_addr = %x, size = %d, kvaddr = %pK, buffer_type = %#x, flags = %#lx\\n",\n'
                "\t\t__func__, mem->dma_buf, (dbuf ? file_inode(dbuf->file)->i_ino : -1),\n"
                "\t\t(dbuf ? file_count(dbuf->file) : -1), mem->device_addr, mem->size,\n"
                "\t\tmem->kvaddr, mem->buffer_type, mem->flags);\n"
                "\treturn rc;\n"
                "\n"
                "fail_map:\n"
                "\tif (map_kernel)\n"
                "\t\tdma_buf_end_cpu_access(dbuf, DMA_BIDIRECTIONAL);\n"
                "fail_put_device_address:\n"
                "\tmsm_dma_put_device_address(mem->flags, &mem->mapping_info,\n"
                "\t\tmem->buffer_type, sid);\n"
                "fail_device_address:\n"
                "\tmem->device_addr = 0;\n"
                "\tmem->dma_buf = NULL;\n"
                "\tdma_buf_put(dbuf);\n"
                "fail_shared_mem_alloc:\n"
                "\treturn rc;\n",
            ),
        ],
    )

    # [VID-2] msm_vidc_common.c: hold kref on replaced mbuf across registeredbufs.lock unlock
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_vidc_common.c",
        "/* COS17_R2_VIDC_RBR_KREF_FIX */",
        "msm_vidc_common.c acquire mbuf kref under registeredbufs.lock in handle_release_buffer_reference",
        [
            (
                "\t/* clear required flags as the buffer is going to be queued */\n"
                "\tif (found) {\n"
                "\t\tmbuf->flags &= ~MSM_VIDC_FLAG_DEFERRED;\n"
                "\t\tmbuf->flags &= ~MSM_VIDC_FLAG_RBR_PENDING;\n"
                "\t}\n"
                "\n"
                "unlock:\n"
                "\tmutex_unlock(&inst->registeredbufs.lock);\n"
                "\n"
                "\tif (found) {\n"
                "\t\trc = msm_comm_qbuf_in_rbr(inst, mbuf);\n"
                "\t\tif (rc)\n"
                "\t\t\tprint_vidc_buffer(VIDC_ERR,\n"
                '\t\t\t\t"rbr qbuf failed", inst, mbuf);\n'
                "\t}\n",
                "\t/* clear required flags as the buffer is going to be queued */\n"
                "\tif (found) { /* COS17_R2_VIDC_RBR_KREF_FIX */\n"
                "\t\tif (kref_get_unless_zero(&mbuf->kref)) {\n"
                "\t\t\tmbuf->flags &= ~MSM_VIDC_FLAG_DEFERRED;\n"
                "\t\t\tmbuf->flags &= ~MSM_VIDC_FLAG_RBR_PENDING;\n"
                "\t\t} else {\n"
                "\t\t\tfound = false;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "unlock:\n"
                "\tmutex_unlock(&inst->registeredbufs.lock);\n"
                "\n"
                "\tif (found) {\n"
                "\t\trc = msm_comm_qbuf_in_rbr(inst, mbuf);\n"
                "\t\tif (rc)\n"
                "\t\t\tprint_vidc_buffer(VIDC_ERR,\n"
                '\t\t\t\t"rbr qbuf failed", inst, mbuf);\n'
                "\t\tkref_put_mbuf(mbuf);\n"
                "\t}\n",
            ),
        ],
    )

    # [VID-3] msm_v4l2_vidc.c: unlink core->list from vidc_driver->cores and clear ctxt on error/remove
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/video/msm/vidc/msm_v4l2_vidc.c",
        "/* COS17_R2_VIDC_CORE_LIST_FIX */",
        "msm_v4l2_vidc.c unlink core->list and clear vidc_driver->ctxt on probe error and remove",
        [
            (
                "err_fail_sub_device_probe:\n"
                "\tif (core->vidc_core_workq)\n"
                "\t\tdestroy_workqueue(core->vidc_core_workq);\n",
                "err_fail_sub_device_probe: /* COS17_R2_VIDC_CORE_LIST_FIX */\n"
                "\tmutex_lock(&vidc_driver->lock);\n"
                "\tlist_del(&core->list);\n"
                "\tmutex_unlock(&vidc_driver->lock);\n"
                "\tif (core->vidc_core_workq)\n"
                "\t\tdestroy_workqueue(core->vidc_core_workq);\n",
            ),
            (
                "err_v4l2_register:\n"
                "\tkfree(vidc_driver->ctxt);\n",
                "err_v4l2_register:\n"
                "\tkfree(vidc_driver->ctxt);\n"
                "\tvidc_driver->ctxt = NULL;\n"
                "\tvidc_driver->num_ctxt = 0;\n",
            ),
            (
                "\tif (core->vidc_core_workq)\n"
                "\t\tdestroy_workqueue(core->vidc_core_workq);\n"
                "\tvidc_hfi_deinitialize(core->hfi_type, core->device);\n",
                "\tmutex_lock(&vidc_driver->lock);\n"
                "\tlist_del(&core->list);\n"
                "\tmutex_unlock(&vidc_driver->lock);\n"
                "\tif (core->vidc_core_workq)\n"
                "\t\tdestroy_workqueue(core->vidc_core_workq);\n"
                "\tvidc_hfi_deinitialize(core->hfi_type, core->device);\n",
            ),
            (
                "\tkfree(core);\n"
                "\tkfree(vidc_driver->ctxt);\n"
                "\treturn rc;\n",
                "\tkfree(core);\n"
                "\tkfree(vidc_driver->ctxt);\n"
                "\tvidc_driver->ctxt = NULL;\n"
                "\tvidc_driver->num_ctxt = 0;\n"
                "\treturn rc;\n",
            ),
        ],
    )
