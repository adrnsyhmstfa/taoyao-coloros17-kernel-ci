"""Round 3 deep semantic kernel audit patches — Wave 1 (ZRAM, EROFS, Device-Mapper, F2FS)."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 3 Wave 1 storage & filesystem fixes (58 compiled .o audited)."""
    # =========================================================================
    # 1. ZRAM (drivers/block/zram/)
    #    NOTE: Preserve COS17 default_compressor="lz4" + 90s boot-guard intact.
    # =========================================================================

    # [R3-W1-1] drivers/block/zram/zram_drv.c:
    # - idle_store(): read nr_pages under init_lock after init_done() check and widen index to unsigned long.
    # - writeback_store(): read nr_pages under init_lock after init_done() check.
    # - __zram_bvec_read(): snapshot zram_get_element() before releasing zram_slot_unlock().
    # - zram_reset_device(): reset backing_dev even on !init_done(), and hold init_lock write lock
    #   across zram_meta_free()/zcomp_destroy()/reset_bdev() so concurrent disksize_store/readers cannot race.
    # - reset_store(): call bdput(bdev) AFTER mutex_unlock(&bdev->bd_mutex) (fixes bdev UAF).
    # - zram_add(): initialize zram->compressor BEFORE device_add_disk() publishes sysfs attributes.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/block/zram/zram_drv.c",
        "/* COS17_R3_ZRAM_DRV_FIX */",
        "zram_drv.c fix reset_store bdput UAF, init_lock races, slot read race, and sysfs init order",
        [
            (
                "\tstruct zram *zram = dev_to_zram(dev);\n"
                "\tunsigned long nr_pages = zram->disksize >> PAGE_SHIFT;\n"
                "\tint index;\n"
                "\n"
                "\tif (!sysfs_streq(buf, \"all\"))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdown_read(&zram->init_lock);\n"
                "\tif (!init_done(zram)) {\n"
                "\t\tup_read(&zram->init_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tstruct zram *zram = dev_to_zram(dev); /* COS17_R3_ZRAM_DRV_FIX */\n"
                "\tunsigned long nr_pages, index;\n"
                "\n"
                "\tif (!sysfs_streq(buf, \"all\"))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdown_read(&zram->init_lock);\n"
                "\tif (!init_done(zram)) {\n"
                "\t\tup_read(&zram->init_lock);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tnr_pages = zram->disksize >> PAGE_SHIFT;\n",
            ),
            (
                "\tstruct zram *zram = dev_to_zram(dev);\n"
                "\tunsigned long nr_pages = zram->disksize >> PAGE_SHIFT;\n"
                "\tunsigned long index;\n"
                "\tstruct bio bio;\n"
                "\tstruct bio_vec bio_vec;\n"
                "\tstruct page *page;\n"
                "\tssize_t ret = len;\n"
                "\tint mode, err;\n"
                "\tunsigned long blk_idx = 0;\n"
                "\n"
                "\tif (sysfs_streq(buf, \"idle\"))\n"
                "\t\tmode = IDLE_WRITEBACK;\n"
                "\telse if (sysfs_streq(buf, \"huge\"))\n"
                "\t\tmode = HUGE_WRITEBACK;\n"
                "\telse\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdown_read(&zram->init_lock);\n"
                "\tif (!init_done(zram)) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto release_init_lock;\n"
                "\t}\n",
                "\tstruct zram *zram = dev_to_zram(dev);\n"
                "\tunsigned long nr_pages, index;\n"
                "\tstruct bio bio;\n"
                "\tstruct bio_vec bio_vec;\n"
                "\tstruct page *page;\n"
                "\tssize_t ret = len;\n"
                "\tint mode, err;\n"
                "\tunsigned long blk_idx = 0;\n"
                "\n"
                "\tif (sysfs_streq(buf, \"idle\"))\n"
                "\t\tmode = IDLE_WRITEBACK;\n"
                "\telse if (sysfs_streq(buf, \"huge\"))\n"
                "\t\tmode = HUGE_WRITEBACK;\n"
                "\telse\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdown_read(&zram->init_lock);\n"
                "\tif (!init_done(zram)) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto release_init_lock;\n"
                "\t}\n"
                "\tnr_pages = zram->disksize >> PAGE_SHIFT;\n",
            ),
            (
                "\tzram_slot_lock(zram, index);\n"
                "\tif (zram_test_flag(zram, index, ZRAM_WB)) {\n"
                "\t\tstruct bio_vec bvec;\n"
                "\n"
                "\t\tzram_slot_unlock(zram, index);\n"
                "\n"
                "\t\tbvec.bv_page = page;\n"
                "\t\tbvec.bv_len = PAGE_SIZE;\n"
                "\t\tbvec.bv_offset = 0;\n"
                "\t\treturn read_from_bdev(zram, &bvec,\n"
                "\t\t\t\tzram_get_element(zram, index),\n"
                "\t\t\t\tbio, partial_io);\n"
                "\t}\n",
                "\tzram_slot_lock(zram, index);\n"
                "\tif (zram_test_flag(zram, index, ZRAM_WB)) {\n"
                "\t\tstruct bio_vec bvec;\n"
                "\t\tunsigned long blk_idx = zram_get_element(zram, index);\n"
                "\n"
                "\t\tzram_slot_unlock(zram, index);\n"
                "\n"
                "\t\tbvec.bv_page = page;\n"
                "\t\tbvec.bv_len = PAGE_SIZE;\n"
                "\t\tbvec.bv_offset = 0;\n"
                "\t\treturn read_from_bdev(zram, &bvec, blk_idx,\n"
                "\t\t\t\tbio, partial_io);\n"
                "\t}\n",
            ),
            (
                "\tif (!init_done(zram)) {\n"
                "\t\tup_write(&zram->init_lock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcomp = zram->comp;\n"
                "\tdisksize = zram->disksize;\n"
                "\tzram->disksize = 0;\n"
                "\n"
                "\tset_capacity(zram->disk, 0);\n"
                "\tpart_stat_set_all(&zram->disk->part0, 0);\n"
                "\n"
                "\tup_write(&zram->init_lock);\n"
                "\t/* I/O operation under all of CPU are done so let's free */\n"
                "\tzram_meta_free(zram, disksize);\n"
                "\tmemset(&zram->stats, 0, sizeof(zram->stats));\n"
                "\tzcomp_destroy(comp);\n"
                "\treset_bdev(zram);\n",
                "\tif (!init_done(zram)) {\n"
                "\t\treset_bdev(zram);\n"
                "\t\tup_write(&zram->init_lock);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tcomp = zram->comp;\n"
                "\tdisksize = zram->disksize;\n"
                "\tzram->disksize = 0;\n"
                "\n"
                "\tset_capacity(zram->disk, 0);\n"
                "\tpart_stat_set_all(&zram->disk->part0, 0);\n"
                "\n"
                "\t/* I/O operation under all of CPU are done so let's free */\n"
                "\tzram_meta_free(zram, disksize);\n"
                "\tmemset(&zram->stats, 0, sizeof(zram->stats));\n"
                "\tzcomp_destroy(comp);\n"
                "\treset_bdev(zram);\n"
                "\tup_write(&zram->init_lock);\n",
            ),
            (
                "\trevalidate_disk(zram->disk);\n"
                "\tbdput(bdev);\n"
                "\n"
                "\tmutex_lock(&bdev->bd_mutex);\n"
                "\tzram->claim = false;\n"
                "\tmutex_unlock(&bdev->bd_mutex);\n",
                "\trevalidate_disk(zram->disk);\n"
                "\n"
                "\tmutex_lock(&bdev->bd_mutex);\n"
                "\tzram->claim = false;\n"
                "\tmutex_unlock(&bdev->bd_mutex);\n"
                "\tbdput(bdev);\n",
            ),
            (
                "\tdevice_add_disk(NULL, zram->disk, zram_disk_attr_groups);\n"
                "\n"
                "\tstrlcpy(zram->compressor, default_compressor, sizeof(zram->compressor));\n",
                "\tstrlcpy(zram->compressor, default_compressor, sizeof(zram->compressor));\n"
                "\tdevice_add_disk(NULL, zram->disk, zram_disk_attr_groups);\n",
            ),
        ],
    )

    # =========================================================================
    # 2. EROFS (fs/erofs/)
    # =========================================================================

    # [R3-W1-2] fs/erofs/zdata.c: unlock_page(page) before continue on mapping mismatch
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/erofs/zdata.c",
        "/* COS17_R3_EROFS_ZDATA_UNLOCK_FIX */",
        "erofs/zdata.c unlock page before continue when page->mapping != mapping",
        [
            (
                "\t\tif (page->mapping != mapping)\n"
                "\t\t\tcontinue;\n",
                "\t\tif (page->mapping != mapping) { /* COS17_R3_EROFS_ZDATA_UNLOCK_FIX */\n"
                "\t\t\tunlock_page(page);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
        ],
    )

    # [R3-W1-3] fs/erofs/zmap.c: kunmap_atomic(m.kaddr) via unmap_out on compressedlen error
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/erofs/zmap.c",
        "/* COS17_R3_EROFS_ZMAP_UNMAP_FIX */",
        "erofs/zmap.c goto unmap_out on z_erofs_get_extent_compressedlen failure",
        [
            (
                "\terr = z_erofs_get_extent_compressedlen(&m, initial_lcn);\n"
                "\tif (err)\n"
                "\t\tgoto out;\n",
                "\terr = z_erofs_get_extent_compressedlen(&m, initial_lcn);\n"
                "\tif (err) /* COS17_R3_EROFS_ZMAP_UNMAP_FIX */\n"
                "\t\tgoto unmap_out;\n",
            ),
        ],
    )

    # [R3-W1-4] fs/erofs/decompressor.c:
    # - Prevent unsigned underflow in rq->out[nrpages_out - nrpages_in + i] when nrpages_out < nrpages_in.
    # - Reject all-zero headpage (inputmargin >= PAGE_SIZE) in z_erofs_lz4_decompress().
    # - Guard NULL return from erofs_get_pcpubuf(1) in z_erofs_decompress_generic().
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/erofs/decompressor.c",
        "/* COS17_R3_EROFS_DECOMP_FIX */",
        "erofs/decompressor.c guard inplace nrpages underflow, zero-padding margin, and pcpubuf NULL",
        [
            (
                "\tif (rq->inplace_io) {\n"
                "\t\tif (rq->partial_decoding || !support_0padding ||\n"
                "\t\t    ofull - oend < LZ4_DECOMPRESS_INPLACE_MARGIN(inputsize))\n"
                "\t\t\tgoto docopy;\n",
                "\tif (rq->inplace_io) { /* COS17_R3_EROFS_DECOMP_FIX */\n"
                "\t\tif (nrpages_out < nrpages_in ||\n"
                "\t\t    rq->partial_decoding || !support_0padding ||\n"
                "\t\t    ofull - oend < LZ4_DECOMPRESS_INPLACE_MARGIN(inputsize))\n"
                "\t\t\tgoto docopy;\n",
            ),
            (
                "\t\tif (inputmargin >= rq->inputsize) {\n"
                "\t\t\tkunmap_atomic(headpage);\n"
                "\t\t\treturn -EIO;\n"
                "\t\t}\n",
                "\t\tif (inputmargin >= PAGE_SIZE || inputmargin >= rq->inputsize) {\n"
                "\t\t\tkunmap_atomic(headpage);\n"
                "\t\t\treturn -EIO;\n"
                "\t\t}\n",
            ),
            (
                "\t\tif (rq->outputsize <= PAGE_SIZE * 7 / 8) {\n"
                "\t\t\tdst = erofs_get_pcpubuf(1);\n"
                "\t\t\tif (IS_ERR(dst))\n"
                "\t\t\t\treturn PTR_ERR(dst);\n",
                "\t\tif (rq->outputsize <= PAGE_SIZE * 7 / 8) {\n"
                "\t\t\tdst = erofs_get_pcpubuf(1);\n"
                "\t\t\tif (IS_ERR_OR_NULL(dst))\n"
                "\t\t\t\treturn dst ? PTR_ERR(dst) : -EFAULT;\n",
            ),
        ],
    )

    # [R3-W1-5] fs/erofs/pcpubuf.c: only update pcb_nrpages when all CPUs grew successfully
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/erofs/pcpubuf.c",
        "/* COS17_R3_EROFS_PCPUBUF_FIX */",
        "erofs/pcpubuf.c guard pcb_nrpages update on error in erofs_pcpubuf_growsize",
        [
            (
                "\t\tif (ret)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\tpcb_nrpages = nrpages;\n",
                "\t\tif (ret)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\tif (!ret) /* COS17_R3_EROFS_PCPUBUF_FIX */\n"
                "\t\tpcb_nrpages = nrpages;\n",
            ),
        ],
    )

    # [R3-W1-6] fs/erofs/dir.c: guard nameoff >= maxsize before strnlen(de_name, maxsize - nameoff)
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/erofs/dir.c",
        "/* COS17_R3_EROFS_DIR_NAMEOFF_FIX */",
        "erofs/dir.c prevent unsigned underflow when nameoff >= maxsize",
        [
            (
                "\t\tnameoff = le16_to_cpu(de->nameoff);\n"
                "\t\tde_name = (char *)dentry_blk + nameoff;\n"
                "\n"
                "\t\t/* the last dirent in the block? */\n",
                "\t\tnameoff = le16_to_cpu(de->nameoff);\n"
                "\t\tif (nameoff >= maxsize) { /* COS17_R3_EROFS_DIR_NAMEOFF_FIX */\n"
                "\t\t\terofs_err(dir->i_sb, \"bogus dirent nameoff %u @ nid %llu\",\n"
                "\t\t\t\t  nameoff, EROFS_I(dir)->nid);\n"
                "\t\t\tDBG_BUGON(1);\n"
                "\t\t\treturn -EFSCORRUPTED;\n"
                "\t\t}\n"
                "\t\tde_name = (char *)dentry_blk + nameoff;\n"
                "\n"
                "\t\t/* the last dirent in the block? */\n",
            ),
        ],
    )

    # =========================================================================
    # 3. DEVICE-MAPPER (drivers/md/)
    # =========================================================================

    # [R3-W1-7] drivers/md/dm.c: release live table SRCU read lock when !t in keyslot/secret callbacks
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/md/dm.c",
        "/* COS17_R3_DM_SRCU_PUT_FIX */",
        "dm.c release dm_put_live_table on NULL table in dm_keyslot_evict and dm_derive_raw_secret",
        [
            (
                "\tt = dm_get_live_table(md, &srcu_idx);\n"
                "\tif (!t)\n"
                "\t\treturn 0;\n",
                "\tt = dm_get_live_table(md, &srcu_idx);\n"
                "\tif (!t) { /* COS17_R3_DM_SRCU_PUT_FIX */\n"
                "\t\tdm_put_live_table(md, srcu_idx);\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\tt = dm_get_live_table(md, &srcu_idx);\n"
                "\tif (!t)\n"
                "\t\treturn -EOPNOTSUPP;\n",
                "\tt = dm_get_live_table(md, &srcu_idx);\n"
                "\tif (!t) {\n"
                "\t\tdm_put_live_table(md, srcu_idx);\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W1-8] drivers/md/dm-ioctl.c:
    # - list_version_get_info(): check sizeof(struct dm_target_versions) instead of sizeof(tt->version).
    # - table_load(): rollback dm_set_md_type(md, DM_TYPE_NONE) if dm_setup_md_queue() fails.
    # - dm_early_create(): avoid double-freeing live table t if dm_resume() fails after dm_swap_table().
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/md/dm-ioctl.c",
        "/* COS17_R3_DM_IOCTL_FIX */",
        "dm-ioctl.c fix list_version bounds, md_type rollback on queue setup fail, and dm_early_create double-free",
        [
            (
                "    /* Check space - it might have changed since the first iteration */\n"
                "    if ((char *)info->vers + sizeof(tt->version) + strlen(tt->name) + 1 >\n"
                "\tinfo->end) {\n",
                "    /* Check space - it might have changed since the first iteration */\n"
                "    if ((char *)info->vers + sizeof(struct dm_target_versions) + strlen(tt->name) + 1 > /* COS17_R3_DM_IOCTL_FIX */\n"
                "\tinfo->end) {\n",
            ),
            (
                "\t\tr = dm_setup_md_queue(md, t);\n"
                "\t\tif (r) {\n"
                "\t\t\tDMWARN(\"unable to set up device queue for new table.\");\n"
                "\t\t\tgoto err_unlock_md_type;\n"
                "\t\t}\n",
                "\t\tr = dm_setup_md_queue(md, t);\n"
                "\t\tif (r) {\n"
                "\t\t\tDMWARN(\"unable to set up device queue for new table.\");\n"
                "\t\t\tdm_set_md_type(md, DM_TYPE_NONE);\n"
                "\t\t\tgoto err_unlock_md_type;\n"
                "\t\t}\n",
            ),
            (
                "\t/* resume device */\n"
                "\tr = dm_resume(md);\n"
                "\tif (r)\n"
                "\t\tgoto err_destroy_table;\n",
                "\t/* resume device */\n"
                "\tr = dm_resume(md);\n"
                "\tif (r)\n"
                "\t\tgoto err_hash_remove;\n",
            ),
        ],
    )

    # [R3-W1-9] drivers/md/dm-bow.c:
    # - add_log_entry(): do not call dm_bufio_release(uninit sector_buffer) when dm_bufio_new() fails.
    # - dm_bow_ctr()/dm_bow_dtr(): init ranges_lock/ranges/trimmed_list right after kzalloc;
    #   in dtr tear down sysfs kobj first, then workqueue/bufio/ranges, and call dm_put_device(bc->dev).
    # - queue_write(): complete bio with BLK_STS_RESOURCE and return DM_MAPIO_SUBMITTED on OOM.
    # - dm_bow_map(): bypass zero-sector (flush) bios before TRIM/CHECKPOINT range lookups.
    # - dm_bow_tablestatus(): acquire ranges_lock before inspecting trimmed_list and ranges.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/md/dm-bow.c",
        "/* COS17_R3_DM_BOW_FIX */",
        "dm-bow.c fix bufio uninit release, dtr teardown/dev leak, queue_write OOM, flush map, and tablestatus lock",
        [
            (
                "\tsector = dm_bufio_new(bc->bufio, 0, &sector_buffer);\n"
                "\tif (IS_ERR(sector)) {\n"
                "\t\tDMERR(\"Cannot write boot sector\");\n"
                "\t\tdm_bufio_release(sector_buffer);\n"
                "\t\treturn BLK_STS_NOSPC;\n"
                "\t}\n",
                "\tsector = dm_bufio_new(bc->bufio, 0, &sector_buffer);\n"
                "\tif (IS_ERR(sector)) { /* COS17_R3_DM_BOW_FIX */\n"
                "\t\tDMERR(\"Cannot write boot sector\");\n"
                "\t\treturn BLK_STS_NOSPC;\n"
                "\t}\n",
            ),
            (
                "static void dm_bow_dtr(struct dm_target *ti)\n"
                "{\n"
                "\tstruct bow_context *bc = (struct bow_context *) ti->private;\n"
                "\tstruct kobject *kobj;\n"
                "\n"
                "\tmutex_lock(&bc->ranges_lock);\n"
                "\twhile (rb_first(&bc->ranges)) {\n"
                "\t\tstruct bow_range *br = container_of(rb_first(&bc->ranges),\n"
                "\t\t\t\t\t\t    struct bow_range, node);\n"
                "\n"
                "\t\trb_erase(&br->node, &bc->ranges);\n"
                "\t\tkfree(br);\n"
                "\t}\n"
                "\tmutex_unlock(&bc->ranges_lock);\n"
                "\n"
                "\tif (bc->workqueue)\n"
                "\t\tdestroy_workqueue(bc->workqueue);\n"
                "\tif (bc->bufio)\n"
                "\t\tdm_bufio_client_destroy(bc->bufio);\n"
                "\n"
                "\tkobj = &bc->kobj_holder.kobj;\n"
                "\tif (kobj->state_initialized) {\n"
                "\t\tkobject_put(kobj);\n"
                "\t\twait_for_completion(dm_get_completion_from_kobject(kobj));\n"
                "\t}\n"
                "\n"
                "\tkfree(bc->log_sector);\n"
                "\tkfree(bc);\n"
                "}\n",
                "static void dm_bow_dtr(struct dm_target *ti)\n"
                "{\n"
                "\tstruct bow_context *bc = (struct bow_context *) ti->private;\n"
                "\tstruct kobject *kobj;\n"
                "\n"
                "\tkobj = &bc->kobj_holder.kobj;\n"
                "\tif (kobj->state_initialized) {\n"
                "\t\tkobject_put(kobj);\n"
                "\t\twait_for_completion(dm_get_completion_from_kobject(kobj));\n"
                "\t}\n"
                "\n"
                "\tif (bc->workqueue)\n"
                "\t\tdestroy_workqueue(bc->workqueue);\n"
                "\tif (bc->bufio)\n"
                "\t\tdm_bufio_client_destroy(bc->bufio);\n"
                "\n"
                "\tmutex_lock(&bc->ranges_lock);\n"
                "\twhile (rb_first(&bc->ranges)) {\n"
                "\t\tstruct bow_range *br = container_of(rb_first(&bc->ranges),\n"
                "\t\t\t\t\t\t    struct bow_range, node);\n"
                "\n"
                "\t\trb_erase(&br->node, &bc->ranges);\n"
                "\t\tkfree(br);\n"
                "\t}\n"
                "\tmutex_unlock(&bc->ranges_lock);\n"
                "\n"
                "\tif (bc->dev)\n"
                "\t\tdm_put_device(ti, bc->dev);\n"
                "\n"
                "\tkfree(bc->log_sector);\n"
                "\tkfree(bc);\n"
                "}\n",
            ),
            (
                "\tbc = kzalloc(sizeof(*bc), GFP_KERNEL);\n"
                "\tif (!bc) {\n"
                "\t\tti->error = \"Cannot allocate bow context\";\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\n"
                "\tti->num_flush_bios = 1;\n",
                "\tbc = kzalloc(sizeof(*bc), GFP_KERNEL);\n"
                "\tif (!bc) {\n"
                "\t\tti->error = \"Cannot allocate bow context\";\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\tmutex_init(&bc->ranges_lock);\n"
                "\tbc->ranges = RB_ROOT;\n"
                "\tINIT_LIST_HEAD(&bc->trimmed_list);\n"
                "\n"
                "\tti->num_flush_bios = 1;\n",
            ),
            (
                "\tmutex_init(&bc->ranges_lock);\n"
                "\tbc->ranges = RB_ROOT;\n"
                "\tbc->bufio = dm_bufio_client_create(bc->dev->bdev, bc->block_size, 1, 0,\n",
                "\tbc->bufio = dm_bufio_client_create(bc->dev->bdev, bc->block_size, 1, 0,\n",
            ),
            (
                "\tINIT_LIST_HEAD(&bc->trimmed_list);\n"
                "\n"
                "\tbr = kzalloc(sizeof(*br), GFP_KERNEL);\n",
                "\tbr = kzalloc(sizeof(*br), GFP_KERNEL);\n",
            ),
            (
                "\tif (!ww) {\n"
                "\t\tDMERR(\"Failed to allocate write_work\");\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n",
                "\tif (!ww) {\n"
                "\t\tDMERR(\"Failed to allocate write_work\");\n"
                "\t\tbio->bi_status = BLK_STS_RESOURCE;\n"
                "\t\tbio_endio(bio);\n"
                "\t\treturn DM_MAPIO_SUBMITTED;\n"
                "\t}\n",
            ),
            (
                "\tif (likely(bc->state.counter == COMMITTED))\n"
                "\t\treturn remap_unless_illegal_trim(bc, bio);\n"
                "\n"
                "\tif (bio_data_dir(bio) == READ && bio->bi_iter.bi_sector != 0)\n",
                "\tif (likely(bc->state.counter == COMMITTED) || !bio_sectors(bio))\n"
                "\t\treturn remap_unless_illegal_trim(bc, bio);\n"
                "\n"
                "\tif (bio_data_dir(bio) == READ && bio->bi_iter.bi_sector != 0)\n",
            ),
            (
                "\tif (maxlen == 0)\n"
                "\t\treturn;\n"
                "\tresult[0] = 0;\n"
                "\n"
                "\tlist_for_each_entry(br, &bc->trimmed_list, trimmed_list)\n"
                "\t\tif (br->type == TRIMMED) {\n"
                "\t\t\t++trimmed_list_length;\n"
                "\t\t} else {\n"
                "\t\t\tscnprintf(result, end - result,\n"
                "\t\t\t\t  \"ERROR: non-trimmed entry in trimmed_list\");\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\n"
                "\tif (!rb_first(&bc->ranges)) {\n"
                "\t\tscnprintf(result, end - result, \"ERROR: Empty ranges\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (container_of(rb_first(&bc->ranges), struct bow_range, node)\n"
                "\t    ->sector) {\n"
                "\t\tscnprintf(result, end - result,\n"
                "\t\t\t \"ERROR: First range does not start at sector 0\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&bc->ranges_lock);\n",
                "\tif (maxlen == 0)\n"
                "\t\treturn;\n"
                "\tresult[0] = 0;\n"
                "\n"
                "\tmutex_lock(&bc->ranges_lock);\n"
                "\tlist_for_each_entry(br, &bc->trimmed_list, trimmed_list)\n"
                "\t\tif (br->type == TRIMMED) {\n"
                "\t\t\t++trimmed_list_length;\n"
                "\t\t} else {\n"
                "\t\t\tscnprintf(result, end - result,\n"
                "\t\t\t\t  \"ERROR: non-trimmed entry in trimmed_list\");\n"
                "\t\t\tgoto unlock;\n"
                "\t\t}\n"
                "\n"
                "\tif (!rb_first(&bc->ranges)) {\n"
                "\t\tscnprintf(result, end - result, \"ERROR: Empty ranges\");\n"
                "\t\tgoto unlock;\n"
                "\t}\n"
                "\n"
                "\tif (container_of(rb_first(&bc->ranges), struct bow_range, node)\n"
                "\t    ->sector) {\n"
                "\t\tscnprintf(result, end - result,\n"
                "\t\t\t \"ERROR: First range does not start at sector 0\");\n"
                "\t\tgoto unlock;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W1-10] drivers/md/dm-user.c:
    # - process_delayed_work(): clear msg->delayed before unlocking on active daemon.
    # - target_release(): drain t->to_user via list_first_entry + list_del_init safely across
    #   mutex_unlock()/cancel_delayed_work_sync() and kfree(t->miscdev.name).
    # - user_ctr(): check mempool_init_kmalloc_pool() return value.
    # - bio_copy_from_iter()/bio_copy_to_iter(): break instead of returning only last segment bytes.
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/md/dm-user.c",
        "/* COS17_R3_DM_USER_FIX */",
        "dm-user.c fix target_release list UAF & name leak, delayed flag, mempool check, and short iter return",
        [
            (
                "\tif (is_user_space_thread_present(t)) {\n"
                "\t\tmutex_unlock(&t->lock);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (is_user_space_thread_present(t)) { /* COS17_R3_DM_USER_FIX */\n"
                "\t\tmsg->delayed = false;\n"
                "\t\tmutex_unlock(&t->lock);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\t\tif (!iov_iter_count(iter))\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (ret < bvec.bv_len)\n"
                "\t\t\treturn ret;\n"
                "\t}\n"
                "\n"
                "\treturn out;\n"
                "}\n"
                "\n"
                "static ssize_t bio_copy_to_iter(struct bio *bio, struct iov_iter *iter)\n"
                "{\n"
                "\tstruct bio_vec bvec;\n"
                "\tstruct bvec_iter biter;\n"
                "\tssize_t out = 0;\n"
                "\n"
                "\tbio_for_each_segment (bvec, bio, biter) {\n"
                "\t\tssize_t ret;\n"
                "\n"
                "\t\tret = copy_page_to_iter(bvec.bv_page, bvec.bv_offset,\n"
                "\t\t\t\t\tbvec.bv_len, iter);\n"
                "\n"
                "\t\t/* as above */\n"
                "\t\tWARN_ON(ret < 0);\n"
                "\t\tout += ret;\n"
                "\n"
                "\t\tif (!iov_iter_count(iter))\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (ret < bvec.bv_len)\n"
                "\t\t\treturn ret;\n",
                "\t\tif (!iov_iter_count(iter))\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (ret < bvec.bv_len)\n"
                "\t\t\tbreak;\n"
                "\t}\n"
                "\n"
                "\treturn out;\n"
                "}\n"
                "\n"
                "static ssize_t bio_copy_to_iter(struct bio *bio, struct iov_iter *iter)\n"
                "{\n"
                "\tstruct bio_vec bvec;\n"
                "\tstruct bvec_iter biter;\n"
                "\tssize_t out = 0;\n"
                "\n"
                "\tbio_for_each_segment (bvec, bio, biter) {\n"
                "\t\tssize_t ret;\n"
                "\n"
                "\t\tret = copy_page_to_iter(bvec.bv_page, bvec.bv_offset,\n"
                "\t\t\t\t\tbvec.bv_len, iter);\n"
                "\n"
                "\t\t/* as above */\n"
                "\t\tWARN_ON(ret < 0);\n"
                "\t\tout += ret;\n"
                "\n"
                "\t\tif (!iov_iter_count(iter))\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tif (ret < bvec.bv_len)\n"
                "\t\t\tbreak;\n",
            ),
            (
                "static void target_release(struct kref *ref)\n"
                "{\n"
                "\tstruct target *t = container_of(ref, struct target, references);\n"
                "\tstruct list_head *cur, *tmp;\n"
                "\n"
                "\t/*\n"
                "\t * There may be outstanding BIOs that have not yet been given to\n"
                "\t * userspace.  At this point there's nothing we can do about them, as\n"
                "\t * there are and will never be any channels.\n"
                "\t */\n"
                "\tlist_for_each_safe (cur, tmp, &t->to_user) {\n"
                "\t\tstruct message *m = list_entry(cur, struct message, to_user);\n"
                "\n"
                "\t\tif (unlikely(m->delayed)) {\n"
                "\t\t\tbool ret;\n"
                "\n"
                "\t\t\tmutex_unlock(&t->lock);\n"
                "\t\t\tret = cancel_delayed_work_sync(&m->work);\n"
                "\t\t\tmutex_lock(&t->lock);\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tmessage_kill(m, &t->message_pool);\n"
                "\t}\n"
                "\n"
                "\tmempool_exit(&t->message_pool);\n"
                "\tmutex_unlock(&t->lock);\n"
                "\tmutex_destroy(&t->lock);\n"
                "\tkfree(t);\n"
                "}\n",
                "static void target_release(struct kref *ref)\n"
                "{\n"
                "\tstruct target *t = container_of(ref, struct target, references);\n"
                "\n"
                "\t/*\n"
                "\t * There may be outstanding BIOs that have not yet been given to\n"
                "\t * userspace.  At this point there's nothing we can do about them, as\n"
                "\t * there are and will never be any channels.\n"
                "\t */\n"
                "\twhile (!list_empty(&t->to_user)) {\n"
                "\t\tstruct message *m = list_first_entry(&t->to_user, struct message, to_user);\n"
                "\n"
                "\t\tlist_del_init(&m->to_user);\n"
                "\t\tif (unlikely(m->delayed)) {\n"
                "\t\t\tbool ret;\n"
                "\n"
                "\t\t\tmutex_unlock(&t->lock);\n"
                "\t\t\tret = cancel_delayed_work_sync(&m->work);\n"
                "\t\t\tmutex_lock(&t->lock);\n"
                "\t\t\tif (!ret)\n"
                "\t\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tmessage_kill(m, &t->message_pool);\n"
                "\t}\n"
                "\n"
                "\tmempool_exit(&t->message_pool);\n"
                "\tmutex_unlock(&t->lock);\n"
                "\tmutex_destroy(&t->lock);\n"
                "\tkfree(t->miscdev.name);\n"
                "\tkfree(t);\n"
                "}\n",
            ),
            (
                "\tmempool_init_kmalloc_pool(&t->message_pool, MAX_OUTSTANDING_MESSAGES,\n"
                "\t\t\t\t  sizeof(struct message));\n",
                "\tr = mempool_init_kmalloc_pool(&t->message_pool, MAX_OUTSTANDING_MESSAGES,\n"
                "\t\t\t\t      sizeof(struct message));\n"
                "\tif (r)\n"
                "\t\tgoto cleanup_message_pool;\n",
            ),
        ],
    )

    # [R3-W1-11] drivers/md/dm-verity-fec.c: NULL out ERR_PTR bufio pointers before returning error
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/md/dm-verity-fec.c",
        "/* COS17_R3_DM_VERITY_FEC_ERRPTR_FIX */",
        "dm-verity-fec.c clear ERR_PTR f->bufio and f->data_bufio before error return",
        [
            (
                "\tif (IS_ERR(f->bufio)) {\n"
                "\t\tti->error = \"Cannot initialize FEC bufio client\";\n"
                "\t\treturn PTR_ERR(f->bufio);\n"
                "\t}\n",
                "\tif (IS_ERR(f->bufio)) { /* COS17_R3_DM_VERITY_FEC_ERRPTR_FIX */\n"
                "\t\tret = PTR_ERR(f->bufio);\n"
                "\t\tf->bufio = NULL;\n"
                "\t\tti->error = \"Cannot initialize FEC bufio client\";\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
            (
                "\tif (IS_ERR(f->data_bufio)) {\n"
                "\t\tti->error = \"Cannot initialize FEC data bufio client\";\n"
                "\t\treturn PTR_ERR(f->data_bufio);\n"
                "\t}\n",
                "\tif (IS_ERR(f->data_bufio)) {\n"
                "\t\tret = PTR_ERR(f->data_bufio);\n"
                "\t\tf->data_bufio = NULL;\n"
                "\t\tti->error = \"Cannot initialize FEC data bufio client\";\n"
                "\t\treturn ret;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W1-12] drivers/md/dm-snap-persistent.c: NULL out ERR_PTR ps->io_client before error return
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/md/dm-snap-persistent.c",
        "/* COS17_R3_DM_SNAP_ERRPTR_FIX */",
        "dm-snap-persistent.c clear ERR_PTR ps->io_client before returning error",
        [
            (
                "\tps->io_client = dm_io_client_create();\n"
                "\tif (IS_ERR(ps->io_client))\n"
                "\t\treturn PTR_ERR(ps->io_client);\n",
                "\tps->io_client = dm_io_client_create();\n"
                "\tif (IS_ERR(ps->io_client)) { /* COS17_R3_DM_SNAP_ERRPTR_FIX */\n"
                "\t\tr = PTR_ERR(ps->io_client);\n"
                "\t\tps->io_client = NULL;\n"
                "\t\treturn r;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W1-13] drivers/md/dm-stats.c:
    # - Guard NULL s->stat_percpu[cpu] in dm_stat_free() on partial-alloc unwind.
    # - Check is_vmalloc_addr(s->stat_percpu[cpu]) instead of s->stat_percpu in dm_stats_delete().
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/md/dm-stats.c",
        "/* COS17_R3_DM_STATS_FIX */",
        "dm-stats.c guard NULL stat_percpu[cpu] in dm_stat_free and fix vmalloc check in dm_stats_delete",
        [
            (
                "\tfor_each_possible_cpu(cpu) {\n"
                "\t\tdm_kvfree(s->stat_percpu[cpu][0].histogram, s->histogram_alloc_size);\n"
                "\t\tdm_kvfree(s->stat_percpu[cpu], s->percpu_alloc_size);\n"
                "\t}\n",
                "\tfor_each_possible_cpu(cpu) { /* COS17_R3_DM_STATS_FIX */\n"
                "\t\tif (s->stat_percpu[cpu]) {\n"
                "\t\t\tdm_kvfree(s->stat_percpu[cpu][0].histogram, s->histogram_alloc_size);\n"
                "\t\t\tdm_kvfree(s->stat_percpu[cpu], s->percpu_alloc_size);\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tfor_each_possible_cpu(cpu)\n"
                "\t\tif (is_vmalloc_addr(s->stat_percpu) ||\n"
                "\t\t    is_vmalloc_addr(s->stat_percpu[cpu][0].histogram))\n",
                "\tfor_each_possible_cpu(cpu)\n"
                "\t\tif (is_vmalloc_addr(s->stat_percpu[cpu]) ||\n"
                "\t\t    is_vmalloc_addr(s->stat_percpu[cpu][0].histogram))\n",
            ),
        ],
    )

    # [R3-W1-14] drivers/md/dm-crypt.c:
    # - Guard percpu_counter_sum/destroy in crypt_dtr() when counters were never initialized.
    # - Reject incompatible "lmk" IV mode with AEAD integrity.
    # - Guard NULL strchr() result and free previous cc->cipher_auth in crypt_ctr_optional().
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/md/dm-crypt.c",
        "/* COS17_R3_DM_CRYPT_FIX */",
        "dm-crypt.c guard uninit n_allocated_pages in dtr, reject lmk+AEAD, and harden integrity option parsing",
        [
            (
                "\tWARN_ON(percpu_counter_sum(&cc->n_allocated_pages) != 0);\n"
                "\tpercpu_counter_destroy(&cc->n_allocated_pages);\n",
                "\tif (cc->n_allocated_pages.counters) { /* COS17_R3_DM_CRYPT_FIX */\n"
                "\t\tWARN_ON(percpu_counter_sum(&cc->n_allocated_pages) != 0);\n"
                "\t\tpercpu_counter_destroy(&cc->n_allocated_pages);\n"
                "\t}\n",
            ),
            (
                "\tif (*ivmode && !strcmp(*ivmode, \"lmk\"))\n"
                "\t\tcc->tfms_count = 64;\n",
                "\tif (*ivmode && !strcmp(*ivmode, \"lmk\")) {\n"
                "\t\tif (crypt_integrity_aead(cc)) {\n"
                "\t\t\tti->error = \"LMK mode is not compatible with AEAD\";\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tcc->tfms_count = 64;\n"
                "\t}\n",
            ),
            (
                "\t\t\tsval = strchr(opt_string + strlen(\"integrity:\"), ':') + 1;\n"
                "\t\t\tif (!strcasecmp(sval, \"aead\")) {\n"
                "\t\t\t\tset_bit(CRYPT_MODE_INTEGRITY_AEAD, &cc->cipher_flags);\n"
                "\t\t\t} else  if (strcasecmp(sval, \"none\")) {\n"
                "\t\t\t\tti->error = \"Unknown integrity profile\";\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tcc->cipher_auth = kstrdup(sval, GFP_KERNEL);\n",
                "\t\t\tsval = strchr(opt_string + strlen(\"integrity:\"), ':');\n"
                "\t\t\tif (!sval) {\n"
                "\t\t\t\tti->error = \"Invalid integrity arguments\";\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\t\t\tsval++;\n"
                "\t\t\tif (!strcasecmp(sval, \"aead\")) {\n"
                "\t\t\t\tset_bit(CRYPT_MODE_INTEGRITY_AEAD, &cc->cipher_flags);\n"
                "\t\t\t} else  if (strcasecmp(sval, \"none\")) {\n"
                "\t\t\t\tti->error = \"Unknown integrity profile\";\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tkzfree(cc->cipher_auth);\n"
                "\t\t\tcc->cipher_auth = kstrdup(sval, GFP_KERNEL);\n",
            ),
        ],
    )

    # =========================================================================
    # 4. F2FS (fs/f2fs/)
    # =========================================================================

    # [R3-W1-15] fs/f2fs/f2fs.h + fs/f2fs/compress.c + fs/f2fs/data.c:
    # - Separate dic->pending_pages from dic->ref and add dic->verity_work so multi-BIO
    #   compressed + fsverity reads never verify/free dic before decompression finishes, and
    #   decompression failures never pass err=false to verity.
    # - Fix f2fs_write_compressed_pages() cpages leak on success & all error paths, and use
    #   f2fs_compress_free_page() instead of f2fs_put_page(page, 1).
    # - Fix f2fs_read_multi_pages() dnode leak on non-COMPRESS_ADDR (goto out_put_dnode).
    # - Fix f2fs_submit_page_read() bio_post_read_ctx mempool leak (f2fs_release_read_bio).
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/f2fs.h",
        "/* COS17_R3_F2FS_DIC_VERITY_FIX */",
        "f2fs.h add pending_pages and verity_work to struct decompress_io_ctx",
        [
            (
                "\trefcount_t ref;\t\t\t/* referrence count of compressed page */\n"
                "\tbool failed;\t\t\t/* indicate IO error during decompression */\n",
                "\trefcount_t ref;\t\t\t/* lifetime refcount of decompress_io_ctx */\n"
                "\tatomic_t pending_pages;\t\t/* COS17_R3_F2FS_DIC_VERITY_FIX */\n"
                "\tstruct work_struct verity_work;\t/* work to verify decompressed cluster */\n"
                "\tbool failed;\t\t\t/* indicate IO error during decompression */\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/compress.c",
        "/* COS17_R3_F2FS_COMPRESS_FIX */",
        "f2fs/compress.c fix verity/decompress dic UAF race and cpages leak/wrong-free on write paths",
        [
            (
                "void f2fs_decompress_pages(struct bio *bio, struct page *page, bool verity)\n"
                "{\n"
                "\tstruct decompress_io_ctx *dic =\n"
                "\t\t\t(struct decompress_io_ctx *)page_private(page);\n"
                "\tstruct f2fs_sb_info *sbi = dic->sbi;\n"
                "\tstruct f2fs_inode_info *fi= F2FS_I(dic->inode);\n"
                "\tconst struct f2fs_compress_ops *cops =\n"
                "\t\t\tf2fs_cops[fi->i_compress_algorithm];\n"
                "\tint ret;\n"
                "\n"
                "\tdec_page_count(sbi, F2FS_RD_DATA);\n"
                "\n"
                "\tif (bio->bi_status || PageError(page))\n"
                "\t\tdic->failed = true;\n"
                "\n"
                "\tif (refcount_dec_not_one(&dic->ref))\n"
                "\t\treturn;\n",
                "static void f2fs_verity_work_dic(struct work_struct *work) /* COS17_R3_F2FS_COMPRESS_FIX */\n"
                "{\n"
                "\tstruct decompress_io_ctx *dic =\n"
                "\t\tcontainer_of(work, struct decompress_io_ctx, verity_work);\n"
                "\n"
                "\tf2fs_decompress_end_io(dic->rpages, dic->cluster_size, false, true);\n"
                "\tif (refcount_dec_and_test(&dic->ref))\n"
                "\t\tf2fs_free_dic(dic);\n"
                "}\n"
                "\n"
                "void f2fs_decompress_pages(struct bio *bio, struct page *page, bool verity)\n"
                "{\n"
                "\tstruct decompress_io_ctx *dic =\n"
                "\t\t\t(struct decompress_io_ctx *)page_private(page);\n"
                "\tstruct f2fs_sb_info *sbi = dic->sbi;\n"
                "\tstruct f2fs_inode_info *fi= F2FS_I(dic->inode);\n"
                "\tconst struct f2fs_compress_ops *cops =\n"
                "\t\t\tf2fs_cops[fi->i_compress_algorithm];\n"
                "\tint ret;\n"
                "\n"
                "\tdec_page_count(sbi, F2FS_RD_DATA);\n"
                "\n"
                "\tif (bio->bi_status || PageError(page))\n"
                "\t\tdic->failed = true;\n"
                "\n"
                "\tif (verity)\n"
                "\t\trefcount_inc(&dic->ref);\n"
                "\n"
                "\tif (!atomic_dec_and_test(&dic->pending_pages)) {\n"
                "\t\tif (refcount_dec_and_test(&dic->ref))\n"
                "\t\t\tf2fs_free_dic(dic);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "out_free_dic:\n"
                "\tif (verity)\n"
                "\t\trefcount_set(&dic->ref, dic->nr_cpages);\n"
                "\tif (!verity)\n"
                "\t\tf2fs_decompress_end_io(dic->rpages, dic->cluster_size,\n"
                "\t\t\t\t\t\t\t\tret, false);\n"
                "\n"
                "\ttrace_f2fs_decompress_pages_end(dic->inode, dic->cluster_idx,\n"
                "\t\t\t\t\t\t\tdic->clen, ret);\n"
                "\tif (!verity)\n"
                "\t\tf2fs_free_dic(dic);\n"
                "}\n",
                "out_free_dic:\n"
                "\ttrace_f2fs_decompress_pages_end(dic->inode, dic->cluster_idx,\n"
                "\t\t\t\t\t\t\tdic->clen, ret);\n"
                "\tif (!verity || ret) {\n"
                "\t\tf2fs_decompress_end_io(dic->rpages, dic->cluster_size,\n"
                "\t\t\t\t\t\t\t\tret, false);\n"
                "\t\tif (refcount_dec_and_test(&dic->ref))\n"
                "\t\t\tf2fs_free_dic(dic);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\tINIT_WORK(&dic->verity_work, f2fs_verity_work_dic);\n"
                "\tfsverity_enqueue_verify_work(&dic->verity_work);\n"
                "}\n",
            ),
            (
                "\tif (!IS_NOQUOTA(inode) && !f2fs_trylock_op(sbi))\n"
                "\t\treturn -EAGAIN;\n",
                "\tif (!IS_NOQUOTA(inode) && !f2fs_trylock_op(sbi))\n"
                "\t\tgoto out_free;\n",
            ),
            (
                "\tf2fs_put_rpages(cc);\n"
                "\tf2fs_destroy_compress_ctx(cc);\n"
                "\treturn 0;\n"
                "\n"
                "out_destroy_crypt:\n"
                "\tkfree(cic->rpages);\n"
                "\n"
                "\tfor (--i; i >= 0; i--)\n"
                "\t\tfscrypt_finalize_bounce_page(&cc->cpages[i]);\n"
                "\tfor (i = 0; i < cc->nr_cpages; i++) {\n"
                "\t\tif (!cc->cpages[i])\n"
                "\t\t\tcontinue;\n"
                "\t\tf2fs_put_page(cc->cpages[i], 1);\n"
                "\t}\n"
                "out_put_cic:\n"
                "\tkfree(cic);\n"
                "out_put_dnode:\n"
                "\tf2fs_put_dnode(&dn);\n"
                "out_unlock_op:\n"
                "\tif (!IS_NOQUOTA(inode))\n"
                "\t\tf2fs_unlock_op(sbi);\n"
                "\treturn -EAGAIN;\n",
                "\tkfree(cc->cpages);\n"
                "\tcc->cpages = NULL;\n"
                "\tf2fs_put_rpages(cc);\n"
                "\tf2fs_destroy_compress_ctx(cc);\n"
                "\treturn 0;\n"
                "\n"
                "out_destroy_crypt:\n"
                "\tkfree(cic->rpages);\n"
                "\n"
                "\tfor (--i; i >= 0; i--)\n"
                "\t\tfscrypt_finalize_bounce_page(&cc->cpages[i]);\n"
                "out_put_cic:\n"
                "\tkfree(cic);\n"
                "out_put_dnode:\n"
                "\tf2fs_put_dnode(&dn);\n"
                "out_unlock_op:\n"
                "\tif (!IS_NOQUOTA(inode))\n"
                "\t\tf2fs_unlock_op(sbi);\n"
                "out_free:\n"
                "\tfor (i = 0; i < cc->nr_cpages; i++) {\n"
                "\t\tif (!cc->cpages[i])\n"
                "\t\t\tcontinue;\n"
                "\t\tf2fs_compress_free_page(cc->cpages[i]);\n"
                "\t}\n"
                "\tkfree(cc->cpages);\n"
                "\tcc->cpages = NULL;\n"
                "\treturn -EAGAIN;\n",
            ),
            (
                "\trefcount_set(&dic->ref, cc->nr_cpages);\n",
                "\trefcount_set(&dic->ref, cc->nr_cpages);\n"
                "\tatomic_set(&dic->pending_pages, cc->nr_cpages);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/data.c",
        "/* COS17_R3_F2FS_DATA_FIX */",
        "f2fs/data.c fix compressed verity dic refcount, bio_post_read_ctx leak, and dnode leak",
        [
            (
                "#ifdef CONFIG_F2FS_FS_COMPRESSION\n"
                "static void f2fs_verify_pages(struct page **rpages, unsigned int cluster_size)\n"
                "{\n"
                "\tf2fs_decompress_end_io(rpages, cluster_size, false, true);\n"
                "}\n"
                "\n"
                "static void f2fs_verify_bio(struct bio *bio)\n"
                "{\n"
                "\tstruct bio_vec *bv;\n"
                "\tstruct bvec_iter_all iter_all;\n"
                "\n"
                "\tbio_for_each_segment_all(bv, bio, iter_all) {\n"
                "\t\tstruct page *page = bv->bv_page;\n"
                "\t\tstruct decompress_io_ctx *dic;\n"
                "\n"
                "\t\tdic = (struct decompress_io_ctx *)page_private(page);\n"
                "\n"
                "\t\tif (dic) {\n"
                "\t\t\tif (refcount_dec_not_one(&dic->ref))\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tf2fs_verify_pages(dic->rpages,\n"
                "\t\t\t\t\t\tdic->cluster_size);\n"
                "\t\t\tf2fs_free_dic(dic);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
                "#ifdef CONFIG_F2FS_FS_COMPRESSION\n"
                "static void f2fs_verify_bio(struct bio *bio) /* COS17_R3_F2FS_DATA_FIX */\n"
                "{\n"
                "\tstruct bio_vec *bv;\n"
                "\tstruct bvec_iter_all iter_all;\n"
                "\n"
                "\tbio_for_each_segment_all(bv, bio, iter_all) {\n"
                "\t\tstruct page *page = bv->bv_page;\n"
                "\t\tstruct decompress_io_ctx *dic;\n"
                "\n"
                "\t\tdic = (struct decompress_io_ctx *)page_private(page);\n"
                "\n"
                "\t\tif (dic) {\n"
                "\t\t\tif (refcount_dec_and_test(&dic->ref))\n"
                "\t\t\t\tf2fs_free_dic(dic);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
            (
                "\tf2fs_wait_on_block_writeback(inode, blkaddr);\n"
                "\n"
                "\tif (bio_add_page(bio, page, PAGE_SIZE, 0) < PAGE_SIZE) {\n"
                "\t\tbio_put(bio);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
                "\tf2fs_wait_on_block_writeback(inode, blkaddr);\n"
                "\n"
                "\tif (bio_add_page(bio, page, PAGE_SIZE, 0) < PAGE_SIZE) {\n"
                "\t\tf2fs_release_read_bio(bio);\n"
                "\t\treturn -EFAULT;\n"
                "\t}\n",
            ),
            (
                "\t/* cluster was overwritten as normal cluster */\n"
                "\tif (dn.data_blkaddr != COMPRESS_ADDR)\n"
                "\t\tgoto out;\n",
                "\t/* cluster was overwritten as normal cluster */\n"
                "\tif (dn.data_blkaddr != COMPRESS_ADDR)\n"
                "\t\tgoto out_put_dnode;\n",
            ),
            (
                "\t\t\tif (IS_ERR(bio)) {\n"
                "\t\t\t\tret = PTR_ERR(bio);\n"
                "\t\t\t\tdic->failed = true;\n"
                "\t\t\t\tif (refcount_sub_and_test(dic->nr_cpages - i,\n"
                "\t\t\t\t\t\t\t&dic->ref)) {\n"
                "\t\t\t\t\tf2fs_decompress_end_io(dic->rpages,\n"
                "\t\t\t\t\t\t\tcc->cluster_size, true,\n"
                "\t\t\t\t\t\t\tfalse);\n"
                "\t\t\t\t\tf2fs_free_dic(dic);\n"
                "\t\t\t\t}\n",
                "\t\t\tif (IS_ERR(bio)) {\n"
                "\t\t\t\tret = PTR_ERR(bio);\n"
                "\t\t\t\tdic->failed = true;\n"
                "\t\t\t\tif (atomic_sub_and_test(dic->nr_cpages - i,\n"
                "\t\t\t\t\t\t\t&dic->pending_pages))\n"
                "\t\t\t\t\tf2fs_decompress_end_io(dic->rpages,\n"
                "\t\t\t\t\t\t\tcc->cluster_size, true,\n"
                "\t\t\t\t\t\t\tfalse);\n"
                "\t\t\t\tif (refcount_sub_and_test(dic->nr_cpages - i,\n"
                "\t\t\t\t\t\t\t&dic->ref))\n"
                "\t\t\t\t\tf2fs_free_dic(dic);\n",
            ),
        ],
    )

    # [R3-W1-16] fs/f2fs/gc.c:
    # - f2fs_start_gc_thread(): goto out on kthread_run() failure instead of dereferencing NULL gc_thread.
    # - gc_data_segment(): iput(inode) before continue when is_bad_inode/special_file.
    # - f2fs_resize_fs(): validate block_count >= MAIN_BLKADDR(sbi) & secs < MAIN_SECS(sbi) and check freeze_super().
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/gc.c",
        "/* COS17_R3_F2FS_GC_FIX */",
        "f2fs/gc.c fix NULL deref on gc kthread error, inode leak in gc_data_segment, and resize_fs checks",
        [
            (
                "\tif (IS_ERR(gc_th->f2fs_gc_task)) {\n"
                "\t\terr = PTR_ERR(gc_th->f2fs_gc_task);\n"
                "\t\tkvfree(gc_th);\n"
                "\t\tsbi->gc_thread = NULL;\n"
                "\t}\n",
                "\tif (IS_ERR(gc_th->f2fs_gc_task)) { /* COS17_R3_F2FS_GC_FIX */\n"
                "\t\terr = PTR_ERR(gc_th->f2fs_gc_task);\n"
                "\t\tkvfree(gc_th);\n"
                "\t\tsbi->gc_thread = NULL;\n"
                "\t\tgoto out;\n"
                "\t}\n",
            ),
            (
                "\t\t\tif (IS_ERR(inode) || is_bad_inode(inode) ||\n"
                "\t\t\t\t\tspecial_file(inode->i_mode)) {\n"
                "\t\t\t\tset_sbi_flag(sbi, SBI_NEED_FSCK);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n",
                "\t\t\tif (IS_ERR(inode) || is_bad_inode(inode) ||\n"
                "\t\t\t\t\tspecial_file(inode->i_mode)) {\n"
                "\t\t\t\tif (!IS_ERR(inode))\n"
                "\t\t\t\t\tiput(inode);\n"
                "\t\t\t\tset_sbi_flag(sbi, SBI_NEED_FSCK);\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n",
            ),
            (
                "\tshrunk_blocks = old_block_count - block_count;\n"
                "\tsecs = div_u64(shrunk_blocks, BLKS_PER_SEC(sbi));\n",
                "\tshrunk_blocks = old_block_count - block_count;\n"
                "\tsecs = div_u64(shrunk_blocks, BLKS_PER_SEC(sbi));\n"
                "\tif (block_count < MAIN_BLKADDR(sbi) || secs >= MAIN_SECS(sbi))\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tset_sbi_flag(sbi, SBI_IS_RESIZEFS);\n"
                "\n"
                "\tfreeze_super(sbi->sb);\n",
                "\tset_sbi_flag(sbi, SBI_IS_RESIZEFS);\n"
                "\n"
                "\terr = freeze_super(sbi->sb);\n"
                "\tif (err) {\n"
                "\t\tclear_sbi_flag(sbi, SBI_IS_RESIZEFS);\n"
                "\t\treturn err;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W1-17] fs/f2fs/segment.c:
    # - __revoke_inmem_pages(): keep unlocking page/releasing inmem_lock via goto next on f2fs_get_node_info() error.
    # - f2fs_issue_flush(): fall back to submit_flush_wait() if !fcc.
    # - f2fs_create_flush_cmd_control(): avoid freeing pre-existing fcc on kthread_run() failure during remount.
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/segment.c",
        "/* COS17_R3_F2FS_SEGMENT_FIX */",
        "f2fs/segment.c fix inmem_pages lock leak, NULL fcc deref, and flush_cmd_control remount UAF",
        [
            (
                "\t\t\terr = f2fs_get_node_info(sbi, dn.nid, &ni);\n"
                "\t\t\tif (err) {\n"
                "\t\t\t\tf2fs_put_dnode(&dn);\n"
                "\t\t\t\treturn err;\n"
                "\t\t\t}\n",
                "\t\t\terr = f2fs_get_node_info(sbi, dn.nid, &ni);\n"
                "\t\t\tif (err) { /* COS17_R3_F2FS_SEGMENT_FIX */\n"
                "\t\t\t\tf2fs_put_dnode(&dn);\n"
                "\t\t\t\terr = -EAGAIN;\n"
                "\t\t\t\tgoto next;\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (test_opt(sbi, NOBARRIER))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!test_opt(sbi, FLUSH_MERGE)) {\n",
                "\tif (test_opt(sbi, NOBARRIER))\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (!fcc)\n"
                "\t\treturn submit_flush_wait(sbi, ino);\n"
                "\n"
                "\tif (!test_opt(sbi, FLUSH_MERGE)) {\n",
            ),
            (
                "\tdev_t dev = sbi->sb->s_bdev->bd_dev;\n"
                "\tstruct flush_cmd_control *fcc;\n"
                "\tint err = 0;\n"
                "\n"
                "\tif (SM_I(sbi)->fcc_info) {\n"
                "\t\tfcc = SM_I(sbi)->fcc_info;\n"
                "\t\tif (fcc->f2fs_issue_flush)\n"
                "\t\t\treturn err;\n"
                "\t\tgoto init_thread;\n"
                "\t}\n"
                "\n"
                "\tfcc = f2fs_kzalloc(sbi, sizeof(struct flush_cmd_control), GFP_KERNEL);\n"
                "\tif (!fcc)\n"
                "\t\treturn -ENOMEM;\n"
                "\tatomic_set(&fcc->issued_flush, 0);\n"
                "\tatomic_set(&fcc->queued_flush, 0);\n"
                "\tinit_waitqueue_head(&fcc->flush_wait_queue);\n"
                "\tinit_llist_head(&fcc->issue_list);\n"
                "\tSM_I(sbi)->fcc_info = fcc;\n"
                "\tif (!test_opt(sbi, FLUSH_MERGE))\n"
                "\t\treturn err;\n"
                "\n"
                "init_thread:\n"
                "\tfcc->f2fs_issue_flush = kthread_run(issue_flush_thread, sbi,\n"
                "\t\t\t\t\"f2fs_flush-%u:%u\", MAJOR(dev), MINOR(dev));\n"
                "\tif (IS_ERR(fcc->f2fs_issue_flush)) {\n"
                "\t\terr = PTR_ERR(fcc->f2fs_issue_flush);\n"
                "\t\tkvfree(fcc);\n"
                "\t\tSM_I(sbi)->fcc_info = NULL;\n"
                "\t\treturn err;\n"
                "\t}\n",
                "\tdev_t dev = sbi->sb->s_bdev->bd_dev;\n"
                "\tstruct flush_cmd_control *fcc;\n"
                "\tbool newly_alloc = false;\n"
                "\tint err = 0;\n"
                "\n"
                "\tif (SM_I(sbi)->fcc_info) {\n"
                "\t\tfcc = SM_I(sbi)->fcc_info;\n"
                "\t\tif (fcc->f2fs_issue_flush)\n"
                "\t\t\treturn err;\n"
                "\t\tgoto init_thread;\n"
                "\t}\n"
                "\n"
                "\tfcc = f2fs_kzalloc(sbi, sizeof(struct flush_cmd_control), GFP_KERNEL);\n"
                "\tif (!fcc)\n"
                "\t\treturn -ENOMEM;\n"
                "\tnewly_alloc = true;\n"
                "\tatomic_set(&fcc->issued_flush, 0);\n"
                "\tatomic_set(&fcc->queued_flush, 0);\n"
                "\tinit_waitqueue_head(&fcc->flush_wait_queue);\n"
                "\tinit_llist_head(&fcc->issue_list);\n"
                "\tSM_I(sbi)->fcc_info = fcc;\n"
                "\tif (!test_opt(sbi, FLUSH_MERGE))\n"
                "\t\treturn err;\n"
                "\n"
                "init_thread:\n"
                "\tfcc->f2fs_issue_flush = kthread_run(issue_flush_thread, sbi,\n"
                "\t\t\t\t\"f2fs_flush-%u:%u\", MAJOR(dev), MINOR(dev));\n"
                "\tif (IS_ERR(fcc->f2fs_issue_flush)) {\n"
                "\t\terr = PTR_ERR(fcc->f2fs_issue_flush);\n"
                "\t\tfcc->f2fs_issue_flush = NULL;\n"
                "\t\tif (newly_alloc) {\n"
                "\t\t\tkvfree(fcc);\n"
                "\t\t\tSM_I(sbi)->fcc_info = NULL;\n"
                "\t\t}\n"
                "\t\treturn err;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W1-18] fs/f2fs/super.c:
    # - adjust_reserved_segment(): prevent unsigned underflow when wanted_reserved_segments <= reserved_segments(sbi).
    # - sanity_check_raw_super(): validate (segment_count_main / segs_per_sec) >= total_sections.
    # - f2fs_sanity_check_ckpt(): reject sit_segs < 2 || nat_segs < 2.
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/super.c",
        "/* COS17_R3_F2FS_SUPER_FIX */",
        "f2fs/super.c fix adjust_reserved_segment underflow and raw_super/ckpt bounds checks",
        [
            (
                "\twanted_reserved_segments = (F2FS_IO_SIZE(sbi) / avg_vblocks) *\n"
                "\t\t\t\t\t\treserved_segments(sbi);\n"
                "\twanted_reserved_segments -= reserved_segments(sbi);\n",
                "\twanted_reserved_segments = (F2FS_IO_SIZE(sbi) / avg_vblocks) *\n"
                "\t\t\t\t\t\treserved_segments(sbi);\n"
                "\tif (wanted_reserved_segments <= reserved_segments(sbi)) /* COS17_R3_F2FS_SUPER_FIX */\n"
                "\t\treturn 0;\n"
                "\twanted_reserved_segments -= reserved_segments(sbi);\n",
            ),
            (
                "\tif ((segment_count / segs_per_sec) < total_sections) {\n"
                "\t\tf2fs_info(sbi, \"Small segment_count (%u < %u * %u)\",\n"
                "\t\t\t  segment_count, segs_per_sec, total_sections);\n"
                "\t\treturn -EFSCORRUPTED;\n"
                "\t}\n",
                "\tif ((segment_count_main / segs_per_sec) < total_sections) {\n"
                "\t\tf2fs_info(sbi, \"Small segment_count_main (%u < %u * %u)\",\n"
                "\t\t\t  segment_count_main, segs_per_sec, total_sections);\n"
                "\t\treturn -EFSCORRUPTED;\n"
                "\t}\n",
            ),
            (
                "\tif (unlikely(fsmeta >= total))\n"
                "\t\treturn 1;\n",
                "\tif (unlikely(fsmeta >= total || sit_segs < 2 || nat_segs < 2))\n"
                "\t\treturn 1;\n",
            ),
        ],
    )

    # [R3-W1-19] fs/f2fs/checkpoint.c: cap orphan_blk->entry_count to F2FS_ORPHANS_PER_BLOCK
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/checkpoint.c",
        "/* COS17_R3_F2FS_ORPHAN_BOUNDS_FIX */",
        "f2fs/checkpoint.c validate orphan_blk->entry_count <= F2FS_ORPHANS_PER_BLOCK",
        [
            (
                "\t\torphan_blk = (struct f2fs_orphan_block *)page_address(page);\n"
                "\t\tfor (j = 0; j < le32_to_cpu(orphan_blk->entry_count); j++) {\n",
                "\t\torphan_blk = (struct f2fs_orphan_block *)page_address(page);\n"
                "\t\tif (le32_to_cpu(orphan_blk->entry_count) > F2FS_ORPHANS_PER_BLOCK) { /* COS17_R3_F2FS_ORPHAN_BOUNDS_FIX */\n"
                "\t\t\tf2fs_err(sbi, \"Corrupted orphan block entry_count: %u\",\n"
                "\t\t\t\t le32_to_cpu(orphan_blk->entry_count));\n"
                "\t\t\tf2fs_put_page(page, 1);\n"
                "\t\t\terr = -EFSCORRUPTED;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tfor (j = 0; j < le32_to_cpu(orphan_blk->entry_count); j++) {\n",
            ),
        ],
    )

    # [R3-W1-20] fs/f2fs/acl.c: validate remaining ACL bytes before reading short/full entries
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/acl.c",
        "/* COS17_R3_F2FS_ACL_BOUNDS_FIX */",
        "f2fs/acl.c validate entry size against end before reading ACL fields",
        [
            (
                "\tfor (i = 0; i < count; i++) {\n"
                "\n"
                "\t\tif ((char *)entry > end)\n"
                "\t\t\tgoto fail;\n"
                "\n"
                "\t\tacl->a_entries[i].e_tag  = le16_to_cpu(entry->e_tag);\n"
                "\t\tacl->a_entries[i].e_perm = le16_to_cpu(entry->e_perm);\n"
                "\n"
                "\t\tswitch (acl->a_entries[i].e_tag) {\n"
                "\t\tcase ACL_USER_OBJ:\n"
                "\t\tcase ACL_GROUP_OBJ:\n"
                "\t\tcase ACL_MASK:\n"
                "\t\tcase ACL_OTHER:\n"
                "\t\t\tentry = (struct f2fs_acl_entry *)((char *)entry +\n"
                "\t\t\t\t\tsizeof(struct f2fs_acl_entry_short));\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tcase ACL_USER:\n"
                "\t\t\tacl->a_entries[i].e_uid =\n"
                "\t\t\t\tmake_kuid(&init_user_ns,\n"
                "\t\t\t\t\t\tle32_to_cpu(entry->e_id));\n"
                "\t\t\tentry = (struct f2fs_acl_entry *)((char *)entry +\n"
                "\t\t\t\t\tsizeof(struct f2fs_acl_entry));\n"
                "\t\t\tbreak;\n"
                "\t\tcase ACL_GROUP:\n"
                "\t\t\tacl->a_entries[i].e_gid =\n"
                "\t\t\t\tmake_kgid(&init_user_ns,\n"
                "\t\t\t\t\t\tle32_to_cpu(entry->e_id));\n"
                "\t\t\tentry = (struct f2fs_acl_entry *)((char *)entry +\n"
                "\t\t\t\t\tsizeof(struct f2fs_acl_entry));\n"
                "\t\t\tbreak;\n",
                "\tfor (i = 0; i < count; i++) { /* COS17_R3_F2FS_ACL_BOUNDS_FIX */\n"
                "\n"
                "\t\tif ((char *)entry + sizeof(struct f2fs_acl_entry_short) > end)\n"
                "\t\t\tgoto fail;\n"
                "\n"
                "\t\tacl->a_entries[i].e_tag  = le16_to_cpu(entry->e_tag);\n"
                "\t\tacl->a_entries[i].e_perm = le16_to_cpu(entry->e_perm);\n"
                "\n"
                "\t\tswitch (acl->a_entries[i].e_tag) {\n"
                "\t\tcase ACL_USER_OBJ:\n"
                "\t\tcase ACL_GROUP_OBJ:\n"
                "\t\tcase ACL_MASK:\n"
                "\t\tcase ACL_OTHER:\n"
                "\t\t\tentry = (struct f2fs_acl_entry *)((char *)entry +\n"
                "\t\t\t\t\tsizeof(struct f2fs_acl_entry_short));\n"
                "\t\t\tbreak;\n"
                "\n"
                "\t\tcase ACL_USER:\n"
                "\t\t\tif ((char *)entry + sizeof(struct f2fs_acl_entry) > end)\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\tacl->a_entries[i].e_uid =\n"
                "\t\t\t\tmake_kuid(&init_user_ns,\n"
                "\t\t\t\t\t\tle32_to_cpu(entry->e_id));\n"
                "\t\t\tentry = (struct f2fs_acl_entry *)((char *)entry +\n"
                "\t\t\t\t\tsizeof(struct f2fs_acl_entry));\n"
                "\t\t\tbreak;\n"
                "\t\tcase ACL_GROUP:\n"
                "\t\t\tif ((char *)entry + sizeof(struct f2fs_acl_entry) > end)\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\tacl->a_entries[i].e_gid =\n"
                "\t\t\t\tmake_kgid(&init_user_ns,\n"
                "\t\t\t\t\t\tle32_to_cpu(entry->e_id));\n"
                "\t\t\tentry = (struct f2fs_acl_entry *)((char *)entry +\n"
                "\t\t\t\t\tsizeof(struct f2fs_acl_entry));\n"
                "\t\t\tbreak;\n",
            ),
        ],
    )

    # [R3-W1-21] fs/f2fs/inode.c: tighten i_inline_xattr_size min/max sanity checks
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/inode.c",
        "/* COS17_R3_F2FS_INODE_XATTR_SIZE_FIX */",
        "f2fs/inode.c validate i_inline_xattr_size min header size and flexible max bound",
        [
            (
                "\tif (f2fs_has_extra_attr(inode) &&\n"
                "\t\tf2fs_sb_has_flexible_inline_xattr(sbi) &&\n"
                "\t\tf2fs_has_inline_xattr(inode) &&\n"
                "\t\t(!fi->i_inline_xattr_size ||\n"
                "\t\tfi->i_inline_xattr_size > MAX_INLINE_XATTR_SIZE)) {\n",
                "\tif (f2fs_has_extra_attr(inode) && /* COS17_R3_F2FS_INODE_XATTR_SIZE_FIX */\n"
                "\t\tf2fs_sb_has_flexible_inline_xattr(sbi) &&\n"
                "\t\t((f2fs_has_inline_xattr(inode) &&\n"
                "\t\t  fi->i_inline_xattr_size <\n"
                "\t\t\t(sizeof(struct f2fs_xattr_header) / sizeof(__le32))) ||\n"
                "\t\t fi->i_inline_xattr_size > MAX_INLINE_XATTR_SIZE)) {\n",
            ),
        ],
    )

    # [R3-W1-22] fs/f2fs/dir.c: guard corrupt de->name_len before f2fs_match_name()
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/dir.c",
        "/* COS17_R3_F2FS_DIR_NAMELEN_FIX */",
        "f2fs/dir.c validate de->name_len against F2FS_NAME_LEN and d->max slots",
        [
            (
                "\t\tif (unlikely(!de->name_len)) {\n"
                "\t\t\tbit_pos++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (de->hash_code == fname->hash &&\n"
                "\t\t    f2fs_match_name(d->inode, fname, d->filename[bit_pos],\n"
                "\t\t\t\t    le16_to_cpu(de->name_len)))\n",
                "\t\tif (unlikely(!de->name_len || /* COS17_R3_F2FS_DIR_NAMELEN_FIX */\n"
                "\t\t\t     le16_to_cpu(de->name_len) > F2FS_NAME_LEN ||\n"
                "\t\t\t     bit_pos + GET_DENTRY_SLOTS(le16_to_cpu(de->name_len)) > d->max)) {\n"
                "\t\t\tbit_pos++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (de->hash_code == fname->hash &&\n"
                "\t\t    f2fs_match_name(d->inode, fname, d->filename[bit_pos],\n"
                "\t\t\t\t    le16_to_cpu(de->name_len)))\n",
            ),
        ],
    )

    # [R3-W1-23] fs/f2fs/inline.c: guard corrupt de->name_len in f2fs_add_inline_entries()
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/inline.c",
        "/* COS17_R3_F2FS_INLINE_NAMELEN_FIX */",
        "f2fs/inline.c validate inline dentry name_len against F2FS_NAME_LEN and d.max",
        [
            (
                "\t\tif (unlikely(!de->name_len)) {\n"
                "\t\t\tbit_pos++;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\n"
                "\t\t/*\n"
                "\t\t * We only need the disk_name and hash to move the dentry.\n",
                "\t\tif (unlikely(!de->name_len || /* COS17_R3_F2FS_INLINE_NAMELEN_FIX */\n"
                "\t\t\t     le16_to_cpu(de->name_len) > F2FS_NAME_LEN ||\n"
                "\t\t\t     bit_pos + GET_DENTRY_SLOTS(le16_to_cpu(de->name_len)) > d.max)) {\n"
                "\t\t\terr = -EFSCORRUPTED;\n"
                "\t\t\tgoto punch_dentry_pages;\n"
                "\t\t}\n"
                "\n"
                "\t\t/*\n"
                "\t\t * We only need the disk_name and hash to move the dentry.\n",
            ),
        ],
    )

    # [R3-W1-24] fs/f2fs/recovery.c: validate ofs_in_node < ADDRS_PER_INODE when nid == ino
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/recovery.c",
        "/* COS17_R3_F2FS_RECOVERY_OFS_FIX */",
        "f2fs/recovery.c validate ofs_in_node against ADDRS_PER_INODE when truncating inode page",
        [
            (
                "\tif (dn->inode->i_ino == nid) {\n"
                "\t\ttdn.nid = nid;\n",
                "\tif (dn->inode->i_ino == nid) { /* COS17_R3_F2FS_RECOVERY_OFS_FIX */\n"
                "\t\tif (ofs_in_node >= ADDRS_PER_INODE(dn->inode)) {\n"
                "\t\t\tf2fs_err(sbi, \"Inconsistent ofs_in_node:%u in summary for inode, ino:%lu, max:%u\",\n"
                "\t\t\t\tofs_in_node, dn->inode->i_ino,\n"
                "\t\t\t\t(unsigned int)ADDRS_PER_INODE(dn->inode));\n"
                "\t\t\treturn -EFSCORRUPTED;\n"
                "\t\t}\n"
                "\t\ttdn.nid = nid;\n",
            ),
        ],
    )

    # [R3-W1-25] fs/f2fs/file.c:
    # - f2fs_ioc_start_atomic_write() & f2fs_ioc_start_volatile_write(): check f2fs_disable_compressed_file().
    # - f2fs_move_file_range(): reject compressed files and check src==dst overlap after len==0 expansion.
    # - f2fs_release_compress_blocks(): fix writecount logic (!(filp->f_mode & FMODE_WRITE) && writecount).
    # - reserve_compress_blocks(): reserve valid block count BEFORE mutating dn->node_page and rollback on partial reserve.
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/file.c",
        "/* COS17_R3_F2FS_FILE_FIX */",
        "f2fs/file.c fix compressed atomic/volatile/move_range/release/reserve edge cases",
        [
            (
                "\tinode_lock(inode);\n"
                "\n"
                "\tf2fs_disable_compressed_file(inode);\n"
                "\n"
                "\tif (f2fs_is_atomic_file(inode)) {\n",
                "\tinode_lock(inode);\n"
                "\n"
                "\tif (f2fs_disable_compressed_file(inode)) { /* COS17_R3_F2FS_FILE_FIX */\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tif (f2fs_is_atomic_file(inode)) {\n",
            ),
            (
                "\tif (f2fs_is_volatile_file(inode))\n"
                "\t\tgoto out;\n"
                "\n"
                "\tret = f2fs_convert_inline_inode(inode);\n",
                "\tif (f2fs_is_volatile_file(inode))\n"
                "\t\tgoto out;\n"
                "\n"
                "\tif (f2fs_disable_compressed_file(inode)) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\n"
                "\tret = f2fs_convert_inline_inode(inode);\n",
            ),
            (
                "\tif (IS_ENCRYPTED(src) || IS_ENCRYPTED(dst))\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\n"
                "\tif (src == dst) {\n"
                "\t\tif (pos_in == pos_out)\n"
                "\t\t\treturn 0;\n"
                "\t\tif (pos_out > pos_in && pos_out < pos_in + len)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (IS_ENCRYPTED(src) || IS_ENCRYPTED(dst) ||\n"
                "\t    f2fs_compressed_file(src) || f2fs_compressed_file(dst))\n"
                "\t\treturn -EOPNOTSUPP;\n"
                "\n"
                "\tif (src == dst && pos_in == pos_out)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tif (len == 0) {\n"
                "\t\tret = 0;\n"
                "\t\tgoto out_unlock;\n"
                "\t}\n"
                "\n"
                "\tdst_osize = dst->i_size;\n",
                "\tif (len == 0) {\n"
                "\t\tret = 0;\n"
                "\t\tgoto out_unlock;\n"
                "\t}\n"
                "\tif (src == dst && pos_out > pos_in && pos_out < pos_in + len) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto out_unlock;\n"
                "\t}\n"
                "\n"
                "\tdst_osize = dst->i_size;\n",
            ),
            (
                "\twritecount = atomic_read(&inode->i_writecount);\n"
                "\tif ((filp->f_mode & FMODE_WRITE && writecount != 1) || writecount) {\n",
                "\twritecount = atomic_read(&inode->i_writecount);\n"
                "\tif ((filp->f_mode & FMODE_WRITE && writecount != 1) ||\n"
                "\t    (!(filp->f_mode & FMODE_WRITE) && writecount)) {\n",
            ),
            (
                "\twhile (count) {\n"
                "\t\tint compr_blocks = 0;\n"
                "\t\tblkcnt_t reserved;\n"
                "\t\tint ret;\n"
                "\n"
                "\t\tfor (i = 0; i < cluster_size; i++, dn->ofs_in_node++) {\n"
                "\t\t\tblkaddr = f2fs_data_blkaddr(dn);\n"
                "\n"
                "\t\t\tif (i == 0) {\n"
                "\t\t\t\tif (blkaddr == COMPRESS_ADDR)\n"
                "\t\t\t\t\tcontinue;\n"
                "\t\t\t\tdn->ofs_in_node += cluster_size;\n"
                "\t\t\t\tgoto next;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tif (__is_valid_data_blkaddr(blkaddr)) {\n"
                "\t\t\t\tcompr_blocks++;\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tdn->data_blkaddr = NEW_ADDR;\n"
                "\t\t\tf2fs_set_data_blkaddr(dn);\n"
                "\t\t}\n"
                "\n"
                "\t\treserved = cluster_size - compr_blocks;\n"
                "\t\tret = inc_valid_block_count(sbi, dn->inode, &reserved);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\n"
                "\t\tif (reserved != cluster_size - compr_blocks)\n"
                "\t\t\treturn -ENOSPC;\n"
                "\n"
                "\t\tf2fs_i_compr_blocks_update(dn->inode, compr_blocks, true);\n"
                "\n"
                "\t\treserved_blocks += reserved;\n"
                "next:\n"
                "\t\tcount -= cluster_size;\n"
                "\t}\n",
                "\twhile (count) {\n"
                "\t\tint compr_blocks = 0;\n"
                "\t\tunsigned int base_ofs = dn->ofs_in_node;\n"
                "\t\tblkcnt_t reserved;\n"
                "\t\tint ret;\n"
                "\n"
                "\t\tif (data_blkaddr(dn->inode, dn->node_page, base_ofs) != COMPRESS_ADDR) {\n"
                "\t\t\tdn->ofs_in_node += cluster_size;\n"
                "\t\t\tgoto next;\n"
                "\t\t}\n"
                "\n"
                "\t\tfor (i = 1; i < cluster_size; i++) {\n"
                "\t\t\tblkaddr = data_blkaddr(dn->inode, dn->node_page, base_ofs + i);\n"
                "\t\t\tif (__is_valid_data_blkaddr(blkaddr))\n"
                "\t\t\t\tcompr_blocks++;\n"
                "\t\t}\n"
                "\n"
                "\t\treserved = cluster_size - compr_blocks;\n"
                "\t\tret = inc_valid_block_count(sbi, dn->inode, &reserved);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\n"
                "\t\tif (reserved != cluster_size - compr_blocks) {\n"
                "\t\t\tdec_valid_block_count(sbi, dn->inode, reserved);\n"
                "\t\t\treturn -ENOSPC;\n"
                "\t\t}\n"
                "\n"
                "\t\tdn->ofs_in_node = base_ofs + 1;\n"
                "\t\tfor (i = 1; i < cluster_size; i++, dn->ofs_in_node++) {\n"
                "\t\t\tblkaddr = f2fs_data_blkaddr(dn);\n"
                "\t\t\tif (__is_valid_data_blkaddr(blkaddr))\n"
                "\t\t\t\tcontinue;\n"
                "\t\t\tdn->data_blkaddr = NEW_ADDR;\n"
                "\t\t\tf2fs_set_data_blkaddr(dn);\n"
                "\t\t}\n"
                "\n"
                "\t\tf2fs_i_compr_blocks_update(dn->inode, compr_blocks, true);\n"
                "\n"
                "\t\treserved_blocks += reserved;\n"
                "next:\n"
                "\t\tcount -= cluster_size;\n"
                "\t}\n",
            ),
        ],
    )

    # [R3-W1-26] fs/f2fs/sysfs.c: make main_blkaddr read-only (F2FS_STAT_ATTR, store=NULL)
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/sysfs.c",
        "/* COS17_R3_F2FS_SYSFS_RO_FIX */",
        "f2fs/sysfs.c change main_blkaddr from F2FS_RW_ATTR to read-only F2FS_STAT_ATTR",
        [
            (
                "F2FS_RW_ATTR(SM_INFO, f2fs_sm_info, main_blkaddr, main_blkaddr);\n",
                "F2FS_STAT_ATTR(SM_INFO, f2fs_sm_info, main_blkaddr, main_blkaddr); /* COS17_R3_F2FS_SYSFS_RO_FIX */\n",
            ),
        ],
    )

    # [R3-W1-27] fs/f2fs/debug.c: guard div_u64(total_vblocks, ndirty) by if (ndirty) instead of si->dirty_count
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/f2fs/debug.c",
        "/* COS17_R3_F2FS_DEBUG_DIV0_FIX */",
        "f2fs/debug.c prevent division by zero on ndirty in update_sit_info",
        [
            (
                "\tif (si->dirty_count)\n"
                "\t\tsi->avg_vblocks = div_u64(total_vblocks, ndirty);\n",
                "\tif (ndirty) /* COS17_R3_F2FS_DEBUG_DIV0_FIX */\n"
                "\t\tsi->avg_vblocks = div_u64(total_vblocks, ndirty);\n",
            ),
        ],
    )
