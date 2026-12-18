"""Round 4 deep semantic kernel audit patches — Wave 1 (Binder, Ashmem, ION)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 4 Wave 1 Binder/Ashmem/ION fixes (19 compiled .o audited)."""
    # =========================================================================
    # 1. Android Binder (drivers/android/)
    #    NOTE: Preserve BINDER_FREEZE, BINDER_GET_FROZEN_INFO, and COS17_* fixes.
    # =========================================================================

    # [R4-W1-1] drivers/android/binder.c:
    # - binder_proc_transaction(): free outdated TF_UPDATE_TXN fixups and release
    #   entire buffer objects via binder_release_entire_buffer(..., true).
    # - binder_transaction(): keep target_thread non-NULL on bad reply stack so
    #   err_dead_binder drops target_thread->tmp_ref.
    # - binder_thread_read(): guard signed ptr > end underflow before comparing
    #   remaining buffer space; on put_user/copy_to_user failure clear
    #   tbuf->transaction BEFORE binder_cleanup_transaction() and free buffer.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/android/binder.c",
        "/* COS17_R4_BINDER_TXN_CLEANUP_FIX */",
        "binder.c fix TF_UPDATE_TXN leak, reply tmp_ref leak, read bounds, and EFAULT buffer leak",
        [
            (
                "\t\ttrace_binder_transaction_update_buffer_release(buffer);\n"
                "\t\tbinder_transaction_buffer_release(proc, NULL, buffer, 0, 0);\n"
                "\t\tbinder_alloc_free_buf(&proc->alloc, buffer);\n"
                "\t\tkfree(t_outdated);\n",
                "\t\tbinder_free_txn_fixups(t_outdated); /* COS17_R4_BINDER_TXN_CLEANUP_FIX */\n"
                "\t\ttrace_binder_transaction_update_buffer_release(buffer);\n"
                "\t\tbinder_release_entire_buffer(proc, NULL, buffer, true);\n"
                "\t\tbinder_alloc_free_buf(&proc->alloc, buffer);\n"
                "\t\tkfree(t_outdated);\n",
            ),
            (
                "\t\t\treturn_error_line = __LINE__;\n"
                "\t\t\tin_reply_to = NULL;\n"
                "\t\t\ttarget_thread = NULL;\n"
                "\t\t\tgoto err_dead_binder;\n",
                "\t\t\treturn_error_line = __LINE__;\n"
                "\t\t\tin_reply_to = NULL;\n"
                "\t\t\tgoto err_dead_binder;\n",
            ),
            (
                "\t\tif (end - ptr < sizeof(tr) + 4) {\n"
                "\t\t\tbinder_inner_proc_unlock(proc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
                "\t\tif (ptr > end || (size_t)(end - ptr) < sizeof(tr) + 4) {\n"
                "\t\t\tbinder_inner_proc_unlock(proc);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (put_user(cmd, (uint32_t __user *)ptr)) {\n"
                "\t\t\tif (t_from)\n"
                "\t\t\t\tbinder_thread_dec_tmpref(t_from);\n"
                "\n"
                "\t\t\tbinder_cleanup_transaction(t, \"put_user failed\",\n"
                "\t\t\t\t\t\t   BR_FAILED_REPLY);\n"
                "\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tptr += sizeof(uint32_t);\n"
                "\t\tif (copy_to_user(ptr, &tr, trsize)) {\n"
                "\t\t\tif (t_from)\n"
                "\t\t\t\tbinder_thread_dec_tmpref(t_from);\n"
                "\n"
                "\t\t\tbinder_cleanup_transaction(t, \"copy_to_user failed\",\n"
                "\t\t\t\t\t\t   BR_FAILED_REPLY);\n"
                "\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
                "\t\tif (put_user(cmd, (uint32_t __user *)ptr)) {\n"
                "\t\t\tstruct binder_buffer *tbuf = t->buffer;\n"
                "\n"
                "\t\t\tif (t_from)\n"
                "\t\t\t\tbinder_thread_dec_tmpref(t_from);\n"
                "\n"
                "\t\t\ttbuf->transaction = NULL;\n"
                "\t\t\tbinder_cleanup_transaction(t, \"put_user failed\",\n"
                "\t\t\t\t\t\t   BR_FAILED_REPLY);\n"
                "\t\t\tbinder_free_buf(proc, thread, tbuf, false);\n"
                "\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tptr += sizeof(uint32_t);\n"
                "\t\tif (copy_to_user(ptr, &tr, trsize)) {\n"
                "\t\t\tstruct binder_buffer *tbuf = t->buffer;\n"
                "\n"
                "\t\t\tif (t_from)\n"
                "\t\t\t\tbinder_thread_dec_tmpref(t_from);\n"
                "\n"
                "\t\t\ttbuf->transaction = NULL;\n"
                "\t\t\tbinder_cleanup_transaction(t, \"copy_to_user failed\",\n"
                "\t\t\t\t\t\t   BR_FAILED_REPLY);\n"
                "\t\t\tbinder_free_buf(proc, thread, tbuf, false);\n"
                "\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n",
            ),
        ],
    )

    # [R4-W1-2] drivers/android/binderfs.c:
    # - Fix off-by-one BINDERFS_MAX_MINOR inclusive upper bound in ida_alloc_max().
    # - Parse remount options into a temporary struct and update info->mount_opts.max
    #   under binderfs_minors_mutex so failed remount never corrupts live opts.
    # - Free allocated minor ID if d_alloc_name() fails in binderfs_binder_ctl_create().
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/android/binderfs.c",
        "/* COS17_R4_BINDERFS_FIX */",
        "binderfs.c fix IDA max off-by-one, remount race/corruption, and ctl minor leak",
        [
            (
                "\tif (++info->device_count <= info->mount_opts.max)\n"
                "\t\tminor = ida_alloc_max(&binderfs_minors,\n"
                "\t\t\t\t      use_reserve ? BINDERFS_MAX_MINOR :\n"
                "\t\t\t\t\t\t    BINDERFS_MAX_MINOR_CAPPED,\n"
                "\t\t\t\t      GFP_KERNEL);\n",
                "\tif (++info->device_count <= info->mount_opts.max)\n"
                "\t\tminor = ida_alloc_max(&binderfs_minors, /* COS17_R4_BINDERFS_FIX */\n"
                "\t\t\t\t      use_reserve ? BINDERFS_MAX_MINOR - 1 :\n"
                "\t\t\t\t\t\t    BINDERFS_MAX_MINOR_CAPPED,\n"
                "\t\t\t\t      GFP_KERNEL);\n",
            ),
            (
                "static int binderfs_remount(struct super_block *sb, int *flags, char *data)\n"
                "{\n"
                "\tint prev_stats_mode, ret;\n"
                "\tstruct binderfs_info *info = sb->s_fs_info;\n"
                "\n"
                "\tprev_stats_mode = info->mount_opts.stats_mode;\n"
                "\tret = binderfs_parse_mount_opts(data, &info->mount_opts);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tif (prev_stats_mode != info->mount_opts.stats_mode) {\n"
                "\t\tpr_err(\"Binderfs stats mode cannot be changed during a remount\\n\");\n"
                "\t\tinfo->mount_opts.stats_mode = prev_stats_mode;\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "static int binderfs_remount(struct super_block *sb, int *flags, char *data)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct binderfs_mount_opts new_opts;\n"
                "\tstruct binderfs_info *info = sb->s_fs_info;\n"
                "\n"
                "\tret = binderfs_parse_mount_opts(data, &new_opts);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tif (info->mount_opts.stats_mode != new_opts.stats_mode) {\n"
                "\t\tpr_err(\"Binderfs stats mode cannot be changed during a remount\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&binderfs_minors_mutex);\n"
                "\tinfo->mount_opts.max = new_opts.max;\n"
                "\tmutex_unlock(&binderfs_minors_mutex);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "static int binderfs_binder_ctl_create(struct super_block *sb)\n"
                "{\n"
                "\tint minor, ret;\n",
                "static int binderfs_binder_ctl_create(struct super_block *sb)\n"
                "{\n"
                "\tint minor = -1, ret;\n",
            ),
            (
                "\tmutex_lock(&binderfs_minors_mutex);\n"
                "\tminor = ida_alloc_max(&binderfs_minors,\n"
                "\t\t\t      use_reserve ? BINDERFS_MAX_MINOR :\n"
                "\t\t\t\t\t    BINDERFS_MAX_MINOR_CAPPED,\n"
                "\t\t\t      GFP_KERNEL);\n"
                "\tmutex_unlock(&binderfs_minors_mutex);\n",
                "\tmutex_lock(&binderfs_minors_mutex);\n"
                "\tminor = ida_alloc_max(&binderfs_minors,\n"
                "\t\t\t      use_reserve ? BINDERFS_MAX_MINOR - 1 :\n"
                "\t\t\t\t\t    BINDERFS_MAX_MINOR_CAPPED,\n"
                "\t\t\t      GFP_KERNEL);\n"
                "\tmutex_unlock(&binderfs_minors_mutex);\n",
            ),
            (
                "out:\n"
                "\tkfree(device);\n"
                "\tiput(inode);\n"
                "\n"
                "\treturn ret;\n"
                "}\n",
                "out:\n"
                "\tif (minor >= 0) {\n"
                "\t\tmutex_lock(&binderfs_minors_mutex);\n"
                "\t\tida_free(&binderfs_minors, minor);\n"
                "\t\tmutex_unlock(&binderfs_minors_mutex);\n"
                "\t}\n"
                "\tkfree(device);\n"
                "\tiput(inode);\n"
                "\n"
                "\treturn ret;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 2. Ashmem & ION (drivers/staging/android/)
    # =========================================================================

    # [R4-W1-3] drivers/staging/android/ashmem.c:
    # - ashmem_pin_unpin(): perform length/offset arithmetic in 64-bit size_t so
    #   pin.len == 0 with pin.offset >= aligned_size or 4GiB-multiple asma->size
    #   cannot truncate to 0 and underflow pgend (corrupting lru_count).
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ashmem.c",
        "/* COS17_R4_ASHMEM_PIN_BOUNDS_FIX */",
        "ashmem.c fix 32-bit pin.len truncation and pgend underflow in ashmem_pin_unpin",
        [
            (
                "\tstruct ashmem_pin pin;\n"
                "\tsize_t pgstart, pgend;\n",
                "\tstruct ashmem_pin pin; /* COS17_R4_ASHMEM_PIN_BOUNDS_FIX */\n"
                "\tsize_t pgstart, pgend, aligned_size, len;\n",
            ),
            (
                "\t/* per custom, you can pass zero for len to mean \"everything onward\" */\n"
                "\tif (!pin.len)\n"
                "\t\tpin.len = PAGE_ALIGN(asma->size) - pin.offset;\n"
                "\n"
                "\tif ((pin.offset | pin.len) & ~PAGE_MASK)\n"
                "\t\tgoto out_unlock;\n"
                "\n"
                "\tif (((__u32)-1) - pin.offset < pin.len)\n"
                "\t\tgoto out_unlock;\n"
                "\n"
                "\tif (PAGE_ALIGN(asma->size) < pin.offset + pin.len)\n"
                "\t\tgoto out_unlock;\n"
                "\n"
                "\tpgstart = pin.offset / PAGE_SIZE;\n"
                "\tpgend = pgstart + (pin.len / PAGE_SIZE) - 1;\n",
                "\taligned_size = PAGE_ALIGN(asma->size);\n"
                "\tlen = pin.len;\n"
                "\n"
                "\t/* per custom, you can pass zero for len to mean \"everything onward\" */\n"
                "\tif (!len) {\n"
                "\t\tif (pin.offset >= aligned_size)\n"
                "\t\t\tgoto out_unlock;\n"
                "\t\tlen = aligned_size - pin.offset;\n"
                "\t}\n"
                "\n"
                "\tif ((pin.offset | len) & ~PAGE_MASK)\n"
                "\t\tgoto out_unlock;\n"
                "\n"
                "\tif (len > aligned_size || pin.offset > aligned_size - len)\n"
                "\t\tgoto out_unlock;\n"
                "\n"
                "\tpgstart = pin.offset / PAGE_SIZE;\n"
                "\tpgend = pgstart + (len / PAGE_SIZE) - 1;\n",
            ),
        ],
    )

    # [R4-W1-4] drivers/staging/android/ion/ion_private.h:
    # - Declare is_ion_dma_buf() helper so msm_ion_dma_buf_lock/unlock can validate
    #   dma_buf->ops before casting dmabuf->priv to struct ion_buffer *.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/ion_private.h",
        "/* COS17_R4_ION_DMABUF_TYPE_CHECK */",
        "ion_private.h declare is_ion_dma_buf() type guard",
        [
            (
                "/* ion dmabuf allocator */\n"
                "extern struct dma_buf *ion_dmabuf_alloc(struct ion_device *dev, size_t len,\n"
                "\t\t\t\t\tunsigned int heap_id_mask,\n"
                "\t\t\t\t\tunsigned int flags);\n",
                "/* ion dmabuf allocator */\n"
                "extern bool is_ion_dma_buf(struct dma_buf *dmabuf); /* COS17_R4_ION_DMABUF_TYPE_CHECK */\n"
                "extern struct dma_buf *ion_dmabuf_alloc(struct ion_device *dev, size_t len,\n"
                "\t\t\t\t\tunsigned int heap_id_mask,\n"
                "\t\t\t\t\tunsigned int flags);\n",
            ),
        ],
    )

    # [R4-W1-5] drivers/staging/android/ion/ion_dma_buf.c:
    # - Serialize ion_map_dma_buf() and ion_unmap_dma_buf() under buffer->lock
    #   to prevent concurrent dma_sync_sg vs dma_unmap_sg race.
    # - Fix ion_dma_buf_map() unlocked kmap_get, missing IS_ERR check before
    #   + offset * PAGE_SIZE, missing offset bounds, and ion_dma_buf_unmap()
    #   missing ion_buffer_kmap_put().
    # - Define is_ion_dma_buf().
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/ion_dma_buf.c",
        "/* COS17_R4_ION_DMA_BUF_FIX */",
        "ion_dma_buf.c fix map/unmap locking, kmap IS_ERR/bounds/leak, and is_ion_dma_buf",
        [
            (
                "\ta = attachment->priv;\n"
                "\ttable = a->table;\n"
                "\n"
                "\tif (!(buffer->flags & ION_FLAG_CACHED))\n"
                "\t\tattrs |= DMA_ATTR_SKIP_CPU_SYNC;\n"
                "\n"
                "\tif (!dma_map_sg_attrs(attachment->dev, table->sgl, table->nents,\n"
                "\t\t\t      direction, attrs))\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\ta->mapped = true;\n"
                "\n"
                "\treturn table;\n",
                "\ta = attachment->priv; /* COS17_R4_ION_DMA_BUF_FIX */\n"
                "\ttable = a->table;\n"
                "\n"
                "\tmutex_lock(&buffer->lock);\n"
                "\tif (!(buffer->flags & ION_FLAG_CACHED))\n"
                "\t\tattrs |= DMA_ATTR_SKIP_CPU_SYNC;\n"
                "\n"
                "\tif (!dma_map_sg_attrs(attachment->dev, table->sgl, table->nents,\n"
                "\t\t\t      direction, attrs)) {\n"
                "\t\tmutex_unlock(&buffer->lock);\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}\n"
                "\n"
                "\ta->mapped = true;\n"
                "\tmutex_unlock(&buffer->lock);\n"
                "\n"
                "\treturn table;\n",
            ),
            (
                "\ta->mapped = false;\n"
                "\n"
                "\tif (!(buffer->flags & ION_FLAG_CACHED))\n"
                "\t\tattrs |= DMA_ATTR_SKIP_CPU_SYNC;\n"
                "\n"
                "\tdma_unmap_sg_attrs(attachment->dev, table->sgl, table->nents,\n"
                "\t\t\t   direction, attrs);\n",
                "\tmutex_lock(&buffer->lock);\n"
                "\ta->mapped = false;\n"
                "\n"
                "\tif (!(buffer->flags & ION_FLAG_CACHED))\n"
                "\t\tattrs |= DMA_ATTR_SKIP_CPU_SYNC;\n"
                "\n"
                "\tdma_unmap_sg_attrs(attachment->dev, table->sgl, table->nents,\n"
                "\t\t\t   direction, attrs);\n"
                "\tmutex_unlock(&buffer->lock);\n",
            ),
            (
                "static void *ion_dma_buf_map(struct dma_buf *dmabuf, unsigned long offset)\n"
                "{\n"
                "\tstruct ion_buffer *buffer = dmabuf->priv;\n"
                "\tstruct ion_heap *heap = buffer->heap;\n"
                "\n"
                "\tif (heap->buf_ops.map)\n"
                "\t\treturn heap->buf_ops.map(dmabuf, offset);\n"
                "\n"
                "\treturn ion_buffer_kmap_get(buffer) + offset * PAGE_SIZE;\n"
                "}\n",
                "static void *ion_dma_buf_map(struct dma_buf *dmabuf, unsigned long offset)\n"
                "{\n"
                "\tstruct ion_buffer *buffer = dmabuf->priv;\n"
                "\tstruct ion_heap *heap = buffer->heap;\n"
                "\tvoid *vaddr;\n"
                "\n"
                "\tif (heap->buf_ops.map)\n"
                "\t\treturn heap->buf_ops.map(dmabuf, offset);\n"
                "\n"
                "\tif (offset >= PAGE_ALIGN(buffer->size) / PAGE_SIZE)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tmutex_lock(&buffer->lock);\n"
                "\tvaddr = ion_buffer_kmap_get(buffer);\n"
                "\tmutex_unlock(&buffer->lock);\n"
                "\tif (IS_ERR(vaddr))\n"
                "\t\treturn vaddr;\n"
                "\n"
                "\treturn vaddr + offset * PAGE_SIZE;\n"
                "}\n",
            ),
            (
                "static void ion_dma_buf_unmap(struct dma_buf *dmabuf, unsigned long offset,\n"
                "\t\t\t      void *addr)\n"
                "{\n"
                "\tstruct ion_buffer *buffer = dmabuf->priv;\n"
                "\tstruct ion_heap *heap = buffer->heap;\n"
                "\n"
                "\tif (!heap->buf_ops.unmap)\n"
                "\t\treturn;\n"
                "\theap->buf_ops.unmap(dmabuf, offset, addr);\n"
                "}\n",
                "static void ion_dma_buf_unmap(struct dma_buf *dmabuf, unsigned long offset,\n"
                "\t\t\t      void *addr)\n"
                "{\n"
                "\tstruct ion_buffer *buffer = dmabuf->priv;\n"
                "\tstruct ion_heap *heap = buffer->heap;\n"
                "\n"
                "\tif (heap->buf_ops.unmap) {\n"
                "\t\theap->buf_ops.unmap(dmabuf, offset, addr);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&buffer->lock);\n"
                "\tion_buffer_kmap_put(buffer);\n"
                "\tmutex_unlock(&buffer->lock);\n"
                "}\n",
            ),
            (
                "\t.get_flags = ion_dma_buf_get_flags,\n"
                "};\n"
                "\n"
                "struct dma_buf *ion_dmabuf_alloc(",
                "\t.get_flags = ion_dma_buf_get_flags,\n"
                "};\n"
                "\n"
                "bool is_ion_dma_buf(struct dma_buf *dmabuf)\n"
                "{\n"
                "\treturn dmabuf && dmabuf->ops == &dma_buf_ops;\n"
                "}\n"
                "\n"
                "struct dma_buf *ion_dmabuf_alloc(",
            ),
        ],
    )

    # [R4-W1-6] drivers/staging/android/ion/heaps/msm_ion_dma_buf.c:
    # - Guard kmap_cnt == INT_MAX overflow in msm_ion_buffer_kmap_get().
    # - Widen map_attrs from int to unsigned long in msm_ion_{map,unmap}_dma_buf().
    # - Validate is_ion_dma_buf(dmabuf) before casting dmabuf->priv in
    #   msm_ion_dma_buf_lock/unlock() (prevents type-confusion panic from mem-buf).
    # - Fix msm_ion_dma_buf_vunmap() kmap leak when buffer is locked post-vmap.
    # - Bounds-check offset in msm_ion_dma_buf_kmap().
    # - Widen ion_sgl_sync_range() byte accumulator to unsigned long & handle length == 0.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/heaps/msm_ion_dma_buf.c",
        "/* COS17_R4_MSM_ION_DMA_BUF_FIX */",
        "msm_ion_dma_buf.c fix dmabuf type confusion, kmap overflow/bounds/leak, map_attrs, and sync range",
        [
            (
                "\tif (buffer->kmap_cnt) {\n"
                "\t\tbuffer->kmap_cnt++;\n"
                "\t\treturn buffer->vaddr;\n"
                "\t}\n",
                "\tif (buffer->kmap_cnt) { /* COS17_R4_MSM_ION_DMA_BUF_FIX */\n"
                "\t\tif (buffer->kmap_cnt == INT_MAX)\n"
                "\t\t\treturn ERR_PTR(-EOVERFLOW);\n"
                "\t\tbuffer->kmap_cnt++;\n"
                "\t\treturn buffer->vaddr;\n"
                "\t}\n",
            ),
            (
                "\tstruct sg_table *table;\n"
                "\tint count, map_attrs;\n",
                "\tstruct sg_table *table;\n"
                "\tint count;\n"
                "\tunsigned long map_attrs;\n",
            ),
            (
                "static void msm_ion_unmap_dma_buf(struct dma_buf_attachment *attachment,\n"
                "\t\t\t      struct sg_table *table,\n"
                "\t\t\t      enum dma_data_direction direction)\n"
                "{\n"
                "\tint map_attrs;\n",
                "static void msm_ion_unmap_dma_buf(struct dma_buf_attachment *attachment,\n"
                "\t\t\t      struct sg_table *table,\n"
                "\t\t\t      enum dma_data_direction direction)\n"
                "{\n"
                "\tunsigned long map_attrs;\n",
            ),
            (
                "\tif (!dmabuf)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbuffer = dmabuf->priv;\n"
                "\tlock_state = buffer->priv_virt;\n"
                "\n"
                "\tif ((!lock_state) || !is_msm_ion_dma_buf(buffer)) {\n"
                "\t\tpr_err(\"%s: userspace map locking is not supported for this dma-buf\\n\",\n"
                "\t\t       __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (!is_ion_dma_buf(dmabuf))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tbuffer = dmabuf->priv;\n"
                "\tif (!buffer || !is_msm_ion_dma_buf(buffer) || !buffer->priv_virt) {\n"
                "\t\tpr_err(\"%s: userspace map locking is not supported for this dma-buf\\n\",\n"
                "\t\t       __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tlock_state = buffer->priv_virt;\n",
            ),
            (
                "\tif (!dmabuf)\n"
                "\t\treturn;\n"
                "\n"
                "\tbuffer = dmabuf->priv;\n"
                "\tlock_state = buffer->priv_virt;\n"
                "\n"
                "\tif (!lock_state || !is_msm_ion_dma_buf(buffer)) {\n"
                "\t\tpr_err(\"%s: userspace map unlocking is not supported for this dma-buf\\n\",\n"
                "\t\t       __func__);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (!is_ion_dma_buf(dmabuf))\n"
                "\t\treturn;\n"
                "\n"
                "\tbuffer = dmabuf->priv;\n"
                "\tif (!buffer || !is_msm_ion_dma_buf(buffer) || !buffer->priv_virt) {\n"
                "\t\tpr_err(\"%s: userspace map unlocking is not supported for this dma-buf\\n\",\n"
                "\t\t       __func__);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tlock_state = buffer->priv_virt;\n",
            ),
            (
                "static void msm_ion_dma_buf_vunmap(struct dma_buf *dmabuf, void *vaddr)\n"
                "{\n"
                "\tstruct ion_buffer *buffer = dmabuf->priv;\n"
                "\n"
                "\tmutex_lock(&buffer->lock);\n"
                "\tif (hlos_accessible_buffer(buffer))\n"
                "\t\tmsm_ion_buffer_kmap_put(buffer);\n"
                "\tmutex_unlock(&buffer->lock);\n"
                "}\n"
                "\n"
                "static void *msm_ion_dma_buf_kmap(struct dma_buf *dmabuf, unsigned long offset)\n"
                "{\n"
                "\t/*\n"
                "\t * TODO: Once clients remove their hacks where they assume kmap(ed)\n"
                "\t * addresses are virtually contiguous implement this properly\n"
                "\t */\n"
                "\tvoid *vaddr = msm_ion_dma_buf_vmap(dmabuf);\n"
                "\n"
                "\tif (IS_ERR(vaddr))\n"
                "\t\treturn vaddr;\n"
                "\n"
                "\treturn vaddr + offset * PAGE_SIZE;\n"
                "}\n",
                "static void msm_ion_dma_buf_vunmap(struct dma_buf *dmabuf, void *vaddr)\n"
                "{\n"
                "\tstruct ion_buffer *buffer = dmabuf->priv;\n"
                "\n"
                "\tmutex_lock(&buffer->lock);\n"
                "\tif (buffer->kmap_cnt > 0)\n"
                "\t\tmsm_ion_buffer_kmap_put(buffer);\n"
                "\tmutex_unlock(&buffer->lock);\n"
                "}\n"
                "\n"
                "static void *msm_ion_dma_buf_kmap(struct dma_buf *dmabuf, unsigned long offset)\n"
                "{\n"
                "\tstruct ion_buffer *buffer = dmabuf->priv;\n"
                "\tvoid *vaddr;\n"
                "\n"
                "\tif (offset >= PAGE_ALIGN(buffer->size) / PAGE_SIZE)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tvaddr = msm_ion_dma_buf_vmap(dmabuf);\n"
                "\tif (IS_ERR(vaddr))\n"
                "\t\treturn vaddr;\n"
                "\n"
                "\treturn vaddr + offset * PAGE_SIZE;\n"
                "}\n",
            ),
            (
                "\tint i;\n"
                "\tstruct scatterlist *sg;\n"
                "\tunsigned int len = 0;\n"
                "\tdma_addr_t sg_dma_addr;\n"
                "\n"
                "\tfor_each_sg(sgl, sg, nents, i) {\n",
                "\tint i;\n"
                "\tstruct scatterlist *sg;\n"
                "\tunsigned long len = 0;\n"
                "\tdma_addr_t sg_dma_addr;\n"
                "\n"
                "\tif (!length)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor_each_sg(sgl, sg, nents, i) {\n",
            ),
            (
                "\tfor_each_sg(sgl, sg, nents, i) {\n"
                "\t\tunsigned int sg_offset, sg_left, size = 0;\n",
                "\tfor_each_sg(sgl, sg, nents, i) {\n"
                "\t\tunsigned long sg_offset, sg_left, size = 0;\n",
            ),
        ],
    )

    # [R4-W1-7] drivers/staging/android/ion/heaps/ion_msm_system_heap.c:
    # - Bounds-check vmid < VMID_LAST and non-NULL secure_pools[vmid][order_ind]
    #   for HH_TRUSTED_VM allocations in alloc/free_buffer_page and heap_free.
    # - Restore buffer->private_flags on err_free unwind before deferred retry.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/heaps/ion_msm_system_heap.c",
        "/* COS17_R4_ION_MSM_SYS_HEAP_VMID_FIX */",
        "ion_msm_system_heap.c fix vmid >= VMID_LAST OOB/unassign and err_free private_flags restore",
        [
            (
                "\tif (vmid > 0) {\n"
                "\t\tpool = sys_heap->secure_pools[vmid][order_ind];\n",
                "\tif (vmid > 0) { /* COS17_R4_ION_MSM_SYS_HEAP_VMID_FIX */\n"
                "\t\tif (vmid >= VMID_LAST || !sys_heap->secure_pools[vmid][order_ind]) {\n"
                "\t\t\t*from_pool = false;\n"
                "\t\t\tpool = sys_heap->uncached_pools[order_ind];\n"
                "\t\t\tgoto normal_alloc;\n"
                "\t\t}\n"
                "\t\tpool = sys_heap->secure_pools[vmid][order_ind];\n",
            ),
            (
                "\t\tif (vmid > 0 && PagePrivate(page))\n"
                "\t\t\tpool = heap->secure_pools[vmid][order_to_index(order)];\n",
                "\t\tif (vmid > 0 && vmid < VMID_LAST && PagePrivate(page) &&\n"
                "\t\t    heap->secure_pools[vmid][order_to_index(order)])\n"
                "\t\t\tpool = heap->secure_pools[vmid][order_to_index(order)];\n",
            ),
            (
                "\tint vmid = get_secure_vmid(buffer->flags);\n"
                "\n"
                "\tif (size / PAGE_SIZE > totalram_pages() / 2)\n",
                "\tint vmid = get_secure_vmid(buffer->flags);\n"
                "\tunsigned long orig_priv_flags = buffer->private_flags;\n"
                "\n"
                "\tif (size / PAGE_SIZE > totalram_pages() / 2)\n",
            ),
            (
                "\t\tfree_buffer_page(sys_heap, buffer, sg_page(sg),\n"
                "\t\t\t\t get_order(sg->length));\n"
                "\t}\n"
                "err_free_table_sync:\n",
                "\t\tfree_buffer_page(sys_heap, buffer, sg_page(sg),\n"
                "\t\t\t\t get_order(sg->length));\n"
                "\t}\n"
                "\tbuffer->private_flags = orig_priv_flags;\n"
                "err_free_table_sync:\n",
            ),
            (
                "\tif (!(buffer->private_flags & ION_PRIV_FLAG_SHRINKER_FREE) &&\n"
                "\t    !(buffer->flags & ION_FLAG_POOL_FORCE_ALLOC)) {\n",
                "\tif (!(buffer->private_flags & ION_PRIV_FLAG_SHRINKER_FREE) &&\n"
                "\t    !(buffer->flags & ION_FLAG_POOL_FORCE_ALLOC) &&\n"
                "\t    vmid < VMID_LAST) {\n",
            ),
        ],
    )

    # [R4-W1-8] drivers/staging/android/ion/heaps/ion_system_secure_heap.c:
    # - mutex_init(&buffer.lock) on stack-allocated ion_buffer in prefetch/shrink.
    # - Free buffer.sg_table & buffer.priv_virt on -EADDRNOTAVAIL out1 path.
    # - Bounds-check vmid < VMID_LAST in page_pool_total, alloc_prefetch_info,
    #   and alloc_from_secure_pool_order; reject negative nr_regions.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/heaps/ion_system_secure_heap.c",
        "/* COS17_R4_ION_SEC_HEAP_FIX */",
        "ion_system_secure_heap.c fix vmid OOB, stack mutex_init, out1 leak, and negative nr_regions",
        [
            (
                "\tmemset(&buffer, 0, sizeof(struct ion_buffer));\n"
                "\tbuffer.heap = sys_heap;\n",
                "\tmemset(&buffer, 0, sizeof(struct ion_buffer)); /* COS17_R4_ION_SEC_HEAP_FIX */\n"
                "\tmutex_init(&buffer.lock);\n"
                "\tbuffer.heap = sys_heap;\n",
            ),
            (
                "out:\n"
                "\tsys_heap->ops->free(&buffer);\n"
                "out1:\n"
                "\t/*\n"
                "\t * The security state of the pages is unknown after a failure;\n"
                "\t * They can neither be added back to the secure pool nor buddy system.\n"
                "\t */\n"
                "\treturn;\n",
                "out:\n"
                "\tsys_heap->ops->free(&buffer);\n"
                "\treturn;\n"
                "out1:\n"
                "\t/*\n"
                "\t * The security state of the pages is unknown after a failure;\n"
                "\t * They can neither be added back to the secure pool nor buddy system.\n"
                "\t */\n"
                "\tif (buffer.sg_table) {\n"
                "\t\tsg_free_table(buffer.sg_table);\n"
                "\t\tkfree(buffer.sg_table);\n"
                "\t}\n"
                "\tkfree(buffer.priv_virt);\n"
                "\treturn;\n",
            ),
            (
                "\tvmid = get_secure_vmid(vmid_flags);\n"
                "\tif (vmid < 0)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (i = 0; i < NUM_ORDERS; i++) {\n"
                "\t\tpool = sys_heap->secure_pools[vmid][i];\n"
                "\t\ttotal += ion_msm_page_pool_total(pool, true);\n"
                "\t}\n",
                "\tvmid = get_secure_vmid(vmid_flags);\n"
                "\tif (vmid < 0 || vmid >= VMID_LAST || !is_secure_vmid_valid(vmid))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (i = 0; i < NUM_ORDERS; i++) {\n"
                "\t\tpool = sys_heap->secure_pools[vmid][i];\n"
                "\t\tif (pool)\n"
                "\t\t\ttotal += ion_msm_page_pool_total(pool, true);\n"
                "\t}\n",
            ),
            (
                "\tmemset(&buffer, 0, sizeof(struct ion_buffer));\n"
                "\tbuffer.heap = &secure_heap->heap.ion_heap;\n",
                "\tmemset(&buffer, 0, sizeof(struct ion_buffer));\n"
                "\tmutex_init(&buffer.lock);\n"
                "\tbuffer.heap = &secure_heap->heap.ion_heap;\n",
            ),
            (
                "static int alloc_prefetch_info(struct ion_prefetch_region *region,\n"
                "\t\t\t       bool shrink, struct list_head *items)\n"
                "{\n"
                "\tstruct prefetch_info *info;\n"
                "\n"
                "\tif (!is_secure_vmid_valid(get_secure_vmid(region->vmid)))\n"
                "\t\treturn -EINVAL;\n",
                "static int alloc_prefetch_info(struct ion_prefetch_region *region,\n"
                "\t\t\t       bool shrink, struct list_head *items)\n"
                "{\n"
                "\tstruct prefetch_info *info;\n"
                "\tint vmid = get_secure_vmid(region->vmid);\n"
                "\n"
                "\tif (vmid < 0 || vmid >= VMID_LAST || !is_secure_vmid_valid(vmid))\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (nr_regions > MAX_NR_PREFETCH_REGIONS)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (nr_regions < 0 || nr_regions > MAX_NR_PREFETCH_REGIONS)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tif (!is_secure_vmid_valid(vmid))\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tpool = heap->secure_pools[vmid][order_to_index(order)];\n",
                "\tif (vmid < 0 || vmid >= VMID_LAST || !is_secure_vmid_valid(vmid))\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tpool = heap->secure_pools[vmid][order_to_index(order)];\n",
            ),
        ],
    )

    # [R4-W1-9] drivers/staging/android/ion/heaps/ion_carveout_heap.c:
    # - Delay buffer->priv_virt assignment until ion_carveout_allocate() succeeds.
    # - Check gen_pool_add() error return in ion_carveout_init_heap_memory().
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/heaps/ion_carveout_heap.c",
        "/* COS17_R4_ION_CARVEOUT_FIX */",
        "ion_carveout_heap.c fix dangling priv_virt on retry and unchecked gen_pool_add",
        [
            (
                "\tbuffer->priv_virt = lock_state;\n"
                "\n"
                "\tpaddr = ion_carveout_allocate(heap, size);\n"
                "\tif (paddr == ION_CARVEOUT_ALLOCATE_FAIL) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_free_umap;\n"
                "\t}\n"
                "\n"
                "\tsg_set_page(table->sgl, pfn_to_page(PFN_DOWN(paddr)), size, 0);\n"
                "\tbuffer->sg_table = table;\n",
                "\tpaddr = ion_carveout_allocate(heap, size); /* COS17_R4_ION_CARVEOUT_FIX */\n"
                "\tif (paddr == ION_CARVEOUT_ALLOCATE_FAIL) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_free_umap;\n"
                "\t}\n"
                "\n"
                "\tsg_set_page(table->sgl, pfn_to_page(PFN_DOWN(paddr)), size, 0);\n"
                "\tbuffer->sg_table = table;\n"
                "\tbuffer->priv_virt = lock_state;\n",
            ),
            (
                "\tco_heap->base = base;\n"
                "\tgen_pool_add(co_heap->pool, co_heap->base, size, -1);\n"
                "\treturn ret;\n",
                "\tco_heap->base = base;\n"
                "\tret = gen_pool_add(co_heap->pool, co_heap->base, size, -1);\n"
                "\tif (ret) {\n"
                "\t\tgen_pool_destroy(co_heap->pool);\n"
                "\t\tco_heap->pool = NULL;\n"
                "\t}\n"
                "\treturn ret;\n",
            ),
        ],
    )

    # [R4-W1-10] drivers/staging/android/ion/heaps/ion_system_heap.c:
    # - Destroy pools if ion_device_add_heap() fails in ion_system_heap_init().
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/heaps/ion_system_heap.c",
        "/* COS17_R4_ION_SYS_HEAP_INIT_FIX */",
        "ion_system_heap.c destroy pools if ion_device_add_heap fails",
        [
            (
                "\treturn ion_device_add_heap(&system_heap.heap);\n",
                "\tret = ion_device_add_heap(&system_heap.heap); /* COS17_R4_ION_SYS_HEAP_INIT_FIX */\n"
                "\tif (ret)\n"
                "\t\tion_system_heap_destroy_pools(system_heap.pools);\n"
                "\treturn ret;\n",
            ),
        ],
    )

    # [R4-W1-11] drivers/staging/android/ion/heaps/msm_ion.c:
    # - Guard heap_id == 0 before __ffs() in get_ion_heap().
    # - Check ion_device_add_heap() return and release reserved memory on probe fail.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/heaps/msm_ion.c",
        "/* COS17_R4_MSM_ION_FIX */",
        "msm_ion.c guard __ffs(0) in get_ion_heap and fix probe error unwind",
        [
            (
                "\theap_id = __ffs(heap_id);\n",
                "\tif (!heap_id) /* COS17_R4_MSM_ION_FIX */\n"
                "\t\treturn NULL;\n"
                "\theap_id = __ffs((unsigned int)heap_id);\n",
            ),
            (
                "\t\tion_device_add_heap(heaps[i]);\n"
                "\t\tmsm_ion_debugfs_create_file(to_msm_ion_heap(heaps[i]));\n",
                "\t\tif (ion_device_add_heap(heaps[i])) {\n"
                "\t\t\theaps[i] = NULL;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tmsm_ion_debugfs_create_file(to_msm_ion_heap(heaps[i]));\n",
            ),
            (
                "out:\n"
                "\tkfree(heaps);\n"
                "\tfree_pdata(pdata);\n",
                "out:\n"
                "\trelease_reserved_memory_regions(pdata->heaps, pdata->nr);\n"
                "\tkfree(heaps);\n"
                "\tfree_pdata(pdata);\n",
            ),
        ],
    )

    # [R4-W1-12] drivers/staging/android/ion/ion.c:
    # - Avoid signed int truncation of u32 query->cnt in ion_query_heaps().
    # - Defer fd_install() until after copy_to_user() in ION_IOC_ALLOC so EFAULT
    #   cannot leak an installed dma_buf fd in caller's fdtable.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/ion.c",
        "/* COS17_R4_ION_IOCTL_FIX */",
        "ion.c fix query->cnt signedness and defer fd_install until copy_to_user succeeds",
        [
            (
                "static int ion_alloc_fd(size_t len, unsigned int heap_id_mask,\n"
                "\t\t\tunsigned int flags)\n"
                "{\n"
                "\tint fd;\n"
                "\tstruct dma_buf *dmabuf;\n"
                "\n"
                "\tdmabuf = ion_dmabuf_alloc(internal_dev, len, heap_id_mask, flags);\n"
                "\tif (IS_ERR(dmabuf))\n"
                "\t\treturn PTR_ERR(dmabuf);\n"
                "\n"
                "\tfd = dma_buf_fd(dmabuf, O_CLOEXEC);\n"
                "\tif (fd < 0)\n"
                "\t\tdma_buf_put(dmabuf);\n"
                "\n"
                "\treturn fd;\n"
                "}\n"
                "\n"
                "size_t ion_query_heaps_kernel(",
                "/* COS17_R4_ION_IOCTL_FIX */\n"
                "size_t ion_query_heaps_kernel(",
            ),
            (
                "\tint ret = -EINVAL, cnt = 0, max_cnt;\n"
                "\tstruct ion_heap *heap;\n"
                "\tstruct ion_heap_data hdata;\n"
                "\n"
                "\tmemset(&hdata, 0, sizeof(hdata));\n"
                "\n"
                "\tdown_read(&dev->lock);\n"
                "\tif (!buffer) {\n"
                "\t\tquery->cnt = dev->heap_cnt;\n"
                "\t\tret = 0;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (query->cnt <= 0)\n"
                "\t\tgoto out;\n",
                "\tint ret = -EINVAL;\n"
                "\tu32 cnt = 0, max_cnt;\n"
                "\tstruct ion_heap *heap;\n"
                "\tstruct ion_heap_data hdata;\n"
                "\n"
                "\tmemset(&hdata, 0, sizeof(hdata));\n"
                "\n"
                "\tdown_read(&dev->lock);\n"
                "\tif (!buffer) {\n"
                "\t\tquery->cnt = dev->heap_cnt;\n"
                "\t\tret = 0;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (!query->cnt)\n"
                "\t\tgoto out;\n",
            ),
            (
                "\tcase ION_IOC_ALLOC:\n"
                "\t{\n"
                "\t\tint fd;\n"
                "\n"
                "\t\tfd = ion_alloc_fd(data.allocation.len,\n"
                "\t\t\t\t  data.allocation.heap_id_mask,\n"
                "\t\t\t\t  data.allocation.flags);\n"
                "\t\tif (fd < 0)\n"
                "\t\t\treturn fd;\n"
                "\n"
                "\t\tdata.allocation.fd = fd;\n"
                "\n"
                "\t\tbreak;\n"
                "\t}\n",
                "\tcase ION_IOC_ALLOC:\n"
                "\t{\n"
                "\t\tstruct dma_buf *dmabuf;\n"
                "\t\tint fd;\n"
                "\n"
                "\t\tdmabuf = ion_dmabuf_alloc(internal_dev,\n"
                "\t\t\t\t\t  data.allocation.len,\n"
                "\t\t\t\t\t  data.allocation.heap_id_mask,\n"
                "\t\t\t\t\t  data.allocation.flags);\n"
                "\t\tif (IS_ERR(dmabuf))\n"
                "\t\t\treturn PTR_ERR(dmabuf);\n"
                "\n"
                "\t\tfd = get_unused_fd_flags(O_CLOEXEC);\n"
                "\t\tif (fd < 0) {\n"
                "\t\t\tdma_buf_put(dmabuf);\n"
                "\t\t\treturn fd;\n"
                "\t\t}\n"
                "\n"
                "\t\tdata.allocation.fd = fd;\n"
                "\t\tif (copy_to_user((void __user *)arg, &data, _IOC_SIZE(cmd))) {\n"
                "\t\t\tput_unused_fd(fd);\n"
                "\t\t\tdma_buf_put(dmabuf);\n"
                "\t\t\treturn -EFAULT;\n"
                "\t\t}\n"
                "\t\tfd_install(fd, dmabuf->file);\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
        ],
    )

    # [R4-W1-13] drivers/staging/android/ion/ion_buffer.c:
    # - Use unsigned shift 1U << heap->id and guard kmap_cnt underflow.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/ion_buffer.c",
        "/* COS17_R4_ION_BUFFER_FIX */",
        "ion_buffer.c fix signed shift UB and kmap_cnt underflow guard",
        [
            (
                "\t\tif (!((1 << heap->id) & heap_id_mask))\n",
                "\t\tif (!((1U << heap->id) & heap_id_mask)) /* COS17_R4_ION_BUFFER_FIX */\n",
            ),
            (
                "void ion_buffer_kmap_put(struct ion_buffer *buffer)\n"
                "{\n"
                "\tbuffer->kmap_cnt--;\n",
                "void ion_buffer_kmap_put(struct ion_buffer *buffer)\n"
                "{\n"
                "\tif (WARN_ON_ONCE(buffer->kmap_cnt <= 0))\n"
                "\t\treturn;\n"
                "\tbuffer->kmap_cnt--;\n",
            ),
        ],
    )

    # [R4-W1-14] drivers/staging/android/ion/ion_heap.c:
    # - Clamp sc->nr_to_scan to INT_MAX before signed int conversion.
    # - Stop heap->task before draining freelist in ion_heap_cleanup().
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/ion_heap.c",
        "/* COS17_R4_ION_HEAP_FIX */",
        "ion_heap.c clamp shrink to_scan and stop deferred free thread before draining",
        [
            (
                "\tint freed = 0;\n"
                "\tint to_scan = sc->nr_to_scan;\n"
                "\n"
                "\tif (to_scan == 0)\n"
                "\t\treturn 0;\n",
                "\tint freed = 0;\n"
                "\tint to_scan = min_t(unsigned long, sc->nr_to_scan, INT_MAX); /* COS17_R4_ION_HEAP_FIX */\n"
                "\n"
                "\tif (to_scan <= 0)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tif (heap->flags & ION_HEAP_FLAG_DEFER_FREE &&\n"
                "\t    !IS_ERR_OR_NULL(heap->task)) {\n"
                "\t\tsize_t free_list_size = ion_heap_freelist_size(heap);\n"
                "\t\tsize_t total_drained = ion_heap_freelist_drain(heap, 0);\n"
                "\n"
                "\t\tif (total_drained != free_list_size) {\n"
                "\t\t\tpr_err(\"%s: %s heap drained %zu bytes, requested %zu\\n\",\n"
                "\t\t\t       __func__, heap->name, free_list_size,\n"
                "\t\t\t       total_drained);\n"
                "\t\t\treturn -EBUSY;\n"
                "\t\t}\n"
                "\t\tret = kthread_stop(heap->task);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"%s: failed to stop heap free thread\\n\",\n"
                "\t\t\t       __func__);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (heap->flags & ION_HEAP_FLAG_DEFER_FREE &&\n"
                "\t    !IS_ERR_OR_NULL(heap->task)) {\n"
                "\t\tret = kthread_stop(heap->task);\n"
                "\t\theap->task = NULL;\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tpr_err(\"%s: failed to stop heap free thread\\n\",\n"
                "\t\t\t       __func__);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t\tion_heap_freelist_drain(heap, 0);\n"
                "\t}\n",
            ),
        ],
    )
