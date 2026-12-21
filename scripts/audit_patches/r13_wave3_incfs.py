"""Round 13 Wave 3: deep semantic audit fixes for Android Incremental FS (fs/incfs/).

Scope (5 .c + 1 .h, 31 confirmed findings across 6 files):
  FIXED:
    - fs/incfs/main.c (1.1-1.2: sysfs error-path kobject_put, unregister ordering)
    - fs/incfs/integrity.c (2.1-2.2: NULL/subtraction bounds in sig parser, u64 mtree overflow)
    - fs/incfs/format.c (3.1-3.5: blockmap/hash write bounds, unlock-without-lock,
      bm read/header/kread/kwrite ssize_t & offset checks, md record size validation)
    - fs/incfs/data_mgmt.h (4.0: mi_xattr_lock spinlock supporting 5.12)
    - fs/incfs/data_mgmt.c (4.0-4.9: realloc cap, size/block_count overflow, log_block_read
      & collect_logged_reads guards, validate_hash_tree 64-bit offsets & smp barriers,
      get_filled_blocks error clobber, read_data_file_block !tmp.data & 0-byte LZ4 verify,
      new data/hash block bounds, duplicate/unbounded signature md validation)
    - fs/incfs/vfs.c (5.1-5.13: RCU free_inode/evict/revalidate, rename flags & .index guard,
      log_file_state spinlock, size/block_count/fill_count overflow, index dir type check,
      read_single_page unlock/!tmp, relative path escape & put_unused_fd, permit_fill NULL,
      final_file_delete ERR_PTR dput, dir_link NULL, setattr/xattr locking & size query,
      mount_fs -ENOENT/err_put_path & kill_sb parent inode_lock_nested)
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 13 Wave 3 audit patches to fs/incfs/."""

    # 1. fs/incfs/main.c (findings 1.1-1.2)
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/incfs/main.c",
        "/* COS17_R13_W3_MAIN_SYSFS_FIX */",
        "incfs main.c fix init_sysfs kobject leaks and teardown order",
        [
            # 1.1 [P1] init_sysfs() error-path kobject_put leaks
            (
                "\tfeaturefs_root = kobject_create_and_add(INCFS_NODE_FEATURES,\n"
                "\t\t\t\t\t\tsysfs_root);\n"
                "\tif (!featurefs_root)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tres = sysfs_create_group(featurefs_root, &attr_group);\n"
                "\tif (res) {\n"
                "\t\tkobject_put(sysfs_root);\n"
                "\t\tsysfs_root = NULL;\n"
                "\t}",
                "\tfeaturefs_root = kobject_create_and_add(INCFS_NODE_FEATURES,\n"
                "\t\t\t\t\t\tsysfs_root);\n"
                "\tif (!featurefs_root) {\n"
                "\t\t/* COS17_R13_W3_MAIN_SYSFS_FIX */\n"
                "\t\tkobject_put(sysfs_root);\n"
                "\t\tsysfs_root = NULL;\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n\n"
                "\tres = sysfs_create_group(featurefs_root, &attr_group);\n"
                "\tif (res) {\n"
                "\t\tkobject_put(featurefs_root);\n"
                "\t\tfeaturefs_root = NULL;\n"
                "\t\tkobject_put(sysfs_root);\n"
                "\t\tsysfs_root = NULL;\n"
                "\t}",
            ),
            # 1.2 [P2] cleanup_incfs_module() unregister before cleanup_sysfs
            (
                "static void __exit cleanup_incfs_module(void)\n"
                "{\n"
                "\tcleanup_sysfs();\n"
                "\tunregister_filesystem(&incfs_fs_type);\n"
                "}",
                "static void __exit cleanup_incfs_module(void)\n"
                "{\n"
                "\t/* COS17_R13_W3_MAIN_UNREG_ORDER_FIX */\n"
                "\tunregister_filesystem(&incfs_fs_type);\n"
                "\tcleanup_sysfs();\n"
                "}",
            ),
        ],
    )

    # 2. fs/incfs/integrity.c (findings 2.1-2.2)
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/incfs/integrity.c",
        "/* COS17_R13_W3_INTEGRITY_BOUNDS_FIX */",
        "incfs integrity.c fix signature parser pointer bounds and mtree u64 overflow",
        [
            # 2.1 [P1] read_u32 / read_u8 / read_mem_range / incfs_parse_signature
            (
                "static bool read_u32(u8 **p, u8 *top, u32 *result)\n"
                "{\n"
                "\tif (*p + sizeof(u32) > top)\n"
                "\t\treturn false;\n\n"
                "\t*result = le32_to_cpu(*(__le32 *)*p);\n"
                "\t*p += sizeof(u32);\n"
                "\treturn true;\n"
                "}",
                "static bool read_u32(u8 **p, u8 *top, u32 *result)\n"
                "{\n"
                "\t/* COS17_R13_W3_INTEGRITY_BOUNDS_FIX */\n"
                "\tif ((size_t)(top - *p) < sizeof(u32))\n"
                "\t\treturn false;\n\n"
                "\t*result = le32_to_cpu(*(__le32 *)*p);\n"
                "\t*p += sizeof(u32);\n"
                "\treturn true;\n"
                "}",
            ),
            (
                "static bool read_u8(u8 **p, u8 *top, u8 *result)\n"
                "{\n"
                "\tif (*p + sizeof(u8) > top)\n"
                "\t\treturn false;\n\n"
                "\t*result = *(u8 *)*p;\n"
                "\t*p += sizeof(u8);\n"
                "\treturn true;\n"
                "}",
                "static bool read_u8(u8 **p, u8 *top, u8 *result)\n"
                "{\n"
                "\tif ((size_t)(top - *p) < sizeof(u8))\n"
                "\t\treturn false;\n\n"
                "\t*result = *(u8 *)*p;\n"
                "\t*p += sizeof(u8);\n"
                "\treturn true;\n"
                "}",
            ),
            (
                "static bool read_mem_range(u8 **p, u8 *top, struct mem_range *range)\n"
                "{\n"
                "\tu32 len;\n\n"
                "\tif (!read_u32(p, top, &len) || *p + len > top)\n"
                "\t\treturn false;",
                "static bool read_mem_range(u8 **p, u8 *top, struct mem_range *range)\n"
                "{\n"
                "\tu32 len;\n\n"
                "\tif (!read_u32(p, top, &len) || len > (size_t)(top - *p))\n"
                "\t\treturn false;",
            ),
            (
                "static int incfs_parse_signature(struct mem_range signature,\n"
                "\t\t\t\t struct signature_info *si)\n"
                "{\n"
                "\tu8 *p = signature.data;\n"
                "\tu8 *top = signature.data + signature.len;\n"
                "\tu32 hash_section_size;\n\n"
                "\tif (signature.len > INCFS_MAX_SIGNATURE_SIZE)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (!read_u32(&p, top, &si->version) ||\n"
                "\t    si->version != INCFS_SIGNATURE_VERSION)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (!read_u32(&p, top, &hash_section_size) ||\n"
                "\t    p + hash_section_size > top)\n"
                "\t\treturn -EINVAL;\n"
                "\ttop = p + hash_section_size;",
                "static int incfs_parse_signature(struct mem_range signature,\n"
                "\t\t\t\t struct signature_info *si)\n"
                "{\n"
                "\tu8 *p;\n"
                "\tu8 *top;\n"
                "\tu32 hash_section_size;\n\n"
                "\t/* COS17_R13_W3_INTEGRITY_PARSE_SIG_FIX */\n"
                "\tif (!signature.data || signature.len > INCFS_MAX_SIGNATURE_SIZE)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tp = signature.data;\n"
                "\ttop = signature.data + signature.len;\n\n"
                "\tif (!read_u32(&p, top, &si->version) ||\n"
                "\t    si->version != INCFS_SIGNATURE_VERSION)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (!read_u32(&p, top, &hash_section_size) ||\n"
                "\t    hash_section_size > (size_t)(top - p))\n"
                "\t\treturn -EINVAL;\n"
                "\ttop = p + hash_section_size;",
            ),
            # 2.2 [P0] incfs_alloc_mtree() 64-bit block counts and loop cap
            (
                "\tint total_blocks = 0;\n"
                "\tint blocks_in_level[INCFS_MAX_MTREE_LEVELS];\n"
                "\tint blocks = data_block_count;",
                "\t/* COS17_R13_W3_INTEGRITY_MTREE_OVF_FIX */\n"
                "\tu64 total_blocks = 0;\n"
                "\tu64 blocks_in_level[INCFS_MAX_MTREE_LEVELS];\n"
                "\tu64 blocks = data_block_count;",
            ),
            (
                "\t\tblocks = (blocks + hash_per_block - 1) / hash_per_block;\n"
                "\t\tblocks_in_level[lvl] = blocks;\n"
                "\t\ttotal_blocks += blocks;\n"
                "\t}\n"
                "\tresult->depth = lvl;\n"
                "\tresult->hash_tree_area_size = total_blocks * INCFS_DATA_FILE_BLOCK_SIZE;\n"
                "\tif (result->hash_tree_area_size > INCFS_MAX_HASH_AREA_SIZE)\n"
                "\t\tgoto err;\n\n"
                "\tblocks = 0;\n"
                "\t/* Second pass: calculate offset of each level. 0th level goes last. */\n"
                "\tfor (lvl = 0; lvl < result->depth; lvl++) {\n"
                "\t\tu32 suboffset;\n\n"
                "\t\tblocks += blocks_in_level[lvl];\n"
                "\t\tsuboffset = (total_blocks - blocks)\n"
                "\t\t\t\t\t* INCFS_DATA_FILE_BLOCK_SIZE;\n\n"
                "\t\tresult->hash_level_suboffset[lvl] = suboffset;\n"
                "\t}",
                "\t\tblocks = (blocks + hash_per_block - 1) / hash_per_block;\n"
                "\t\tblocks_in_level[lvl] = blocks;\n"
                "\t\ttotal_blocks += blocks;\n"
                "\t\tif (total_blocks >\n"
                "\t\t    (u64)(INCFS_MAX_HASH_AREA_SIZE / INCFS_DATA_FILE_BLOCK_SIZE))\n"
                "\t\t\tgoto err;\n"
                "\t}\n"
                "\tresult->depth = lvl;\n"
                "\tresult->hash_tree_area_size = (u32)(total_blocks * INCFS_DATA_FILE_BLOCK_SIZE);\n"
                "\tif (result->hash_tree_area_size > INCFS_MAX_HASH_AREA_SIZE)\n"
                "\t\tgoto err;\n\n"
                "\tblocks = 0;\n"
                "\t/* Second pass: calculate offset of each level. 0th level goes last. */\n"
                "\tfor (lvl = 0; lvl < result->depth; lvl++) {\n"
                "\t\tu32 suboffset;\n\n"
                "\t\tblocks += blocks_in_level[lvl];\n"
                "\t\tsuboffset = (u32)((total_blocks - blocks)\n"
                "\t\t\t\t\t* INCFS_DATA_FILE_BLOCK_SIZE);\n\n"
                "\t\tresult->hash_level_suboffset[lvl] = suboffset;\n"
                "\t}",
            ),
        ],
    )

    # 3. fs/incfs/format.c (findings 3.1-3.5)
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/incfs/format.c",
        "/* COS17_R13_W3_FORMAT_WRITE_DATA_FIX */",
        "incfs format.c fix write/read bounds, mutex unlock, and md record validation",
        [
            # 3.1 [P1] incfs_write_data_block_to_backing_file()
            (
                "\tloff_t data_offset = 0;\n"
                "\tloff_t bm_entry_off =\n"
                "\t\tbm_base_off + sizeof(struct incfs_blockmap_entry) * block_index;\n\n"
                "\tif (!bfc)\n"
                "\t\treturn -EFAULT;\n\n"
                "\tif (block.len >= (1 << 16) || block_index < 0)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tLOCK_REQUIRED(bfc->bc_mutex);\n\n"
                "\tdata_offset = incfs_get_end_offset(bfc->bc_file);\n"
                "\tif (data_offset <= bm_entry_off) {\n"
                "\t\t/* Blockmap entry is beyond the file's end. It is not normal. */\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tloff_t data_offset = 0;\n"
                "\tloff_t bm_entry_off;\n\n"
                "\tif (!bfc)\n"
                "\t\treturn -EFAULT;\n\n"
                "\t/* COS17_R13_W3_FORMAT_WRITE_DATA_FIX */\n"
                "\tif (block.len >= (1 << 16) || block_index < 0 || bm_base_off <= 0)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tLOCK_REQUIRED(bfc->bc_mutex);\n\n"
                "\tdata_offset = incfs_get_end_offset(bfc->bc_file);\n"
                "\tif (data_offset < (loff_t)sizeof(bm_entry) ||\n"
                "\t    bm_base_off > data_offset - (loff_t)sizeof(bm_entry) ||\n"
                "\t    (u64)block_index > (u64)(data_offset - (loff_t)sizeof(bm_entry) -\n"
                "\t\t\t\t     bm_base_off) / sizeof(bm_entry)) {\n"
                "\t\t/* Blockmap entry is beyond the file's end. It is not normal. */\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tbm_entry_off = bm_base_off +\n"
                "\t\t       (loff_t)sizeof(struct incfs_blockmap_entry) * block_index;",
            ),
            # 3.2 [P0] incfs_write_hash_block_to_backing_file()
            (
                "\tint result;\n"
                "\tloff_t data_offset = 0;\n"
                "\tloff_t file_end = 0;\n"
                "\tloff_t bm_entry_off =\n"
                "\t\tbm_base_off +\n"
                "\t\tsizeof(struct incfs_blockmap_entry) *\n"
                "\t\t\t(block_index + get_blocks_count_for_size(file_size));\n\n"
                "\tif (!bfc)\n"
                "\t\treturn -EFAULT;\n\n"
                "\tLOCK_REQUIRED(bfc->bc_mutex);\n\n"
                "\tdata_offset = hash_area_off + block_index * INCFS_DATA_FILE_BLOCK_SIZE;\n"
                "\tfile_end = incfs_get_end_offset(bfc->bc_file);\n"
                "\tif (data_offset + block.len > file_end) {\n"
                "\t\t/* Block is located beyond the file's end. It is not normal. */\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tint result;\n"
                "\tint data_blocks;\n"
                "\tloff_t data_offset = 0;\n"
                "\tloff_t file_end = 0;\n"
                "\tloff_t bm_entry_off;\n"
                "\tu64 bm_idx;\n\n"
                "\tif (!bfc)\n"
                "\t\treturn -EFAULT;\n\n"
                "\t/* COS17_R13_W3_FORMAT_WRITE_HASH_FIX */\n"
                "\tif (block_index < 0 || block.len > INCFS_DATA_FILE_BLOCK_SIZE ||\n"
                "\t    hash_area_off < 0 || bm_base_off <= 0 || file_size < 0)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (file_size > 0 &&\n"
                "\t    (u64)(file_size - 1) / INCFS_DATA_FILE_BLOCK_SIZE >= INT_MAX)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tdata_blocks = get_blocks_count_for_size(file_size);\n\n"
                "\tLOCK_REQUIRED(bfc->bc_mutex);\n\n"
                "\tfile_end = incfs_get_end_offset(bfc->bc_file);\n"
                "\tif (file_end < (loff_t)block.len ||\n"
                "\t    hash_area_off > file_end - (loff_t)block.len ||\n"
                "\t    (u64)block_index > (u64)(file_end - (loff_t)block.len -\n"
                "\t\t\t\t     hash_area_off) / INCFS_DATA_FILE_BLOCK_SIZE) {\n"
                "\t\t/* Block is located beyond the file's end. It is not normal. */\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tdata_offset = hash_area_off +\n"
                "\t\t      (loff_t)block_index * INCFS_DATA_FILE_BLOCK_SIZE;\n\n"
                "\tbm_idx = (u64)block_index + (u64)data_blocks;\n"
                "\tif (file_end < (loff_t)sizeof(bm_entry) ||\n"
                "\t    bm_base_off > file_end - (loff_t)sizeof(bm_entry) ||\n"
                "\t    bm_idx > (u64)(file_end - (loff_t)sizeof(bm_entry) - bm_base_off) /\n"
                "\t\t     sizeof(bm_entry)) {\n"
                "\t\t/* Blockmap entry is beyond the file's end. It is not normal. */\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tbm_entry_off = bm_base_off +\n"
                "\t\t       (loff_t)(bm_idx * sizeof(struct incfs_blockmap_entry));",
            ),
            # 3.3 [P0] incfs_make_empty_backing_file() unlock-without-lock
            (
                "\tresult = mutex_lock_interruptible(&bfc->bc_mutex);\n"
                "\tif (result)\n"
                "\t\tgoto out;\n\n"
                "\tresult = truncate_backing_file(bfc, 0);",
                "\tresult = mutex_lock_interruptible(&bfc->bc_mutex);\n"
                "\tif (result)\n"
                "\t\t/* COS17_R13_W3_FORMAT_UNLOCK_FIX */\n"
                "\t\treturn result;\n\n"
                "\tresult = truncate_backing_file(bfc, 0);",
            ),
            # 3.4 [P1] incfs_read_blockmap_entries()
            (
                "\tloff_t bm_entry_off =\n"
                "\t\tbm_base_off + sizeof(struct incfs_blockmap_entry) * start_index;\n"
                "\tconst size_t bytes_to_read = sizeof(struct incfs_blockmap_entry)\n"
                "\t\t\t\t\t* blocks_number;\n"
                "\tint result = 0;\n\n"
                "\tif (!bfc || !entries)\n"
                "\t\treturn -EFAULT;\n\n"
                "\tif (start_index < 0 || bm_base_off <= 0)\n"
                "\t\treturn -ENODATA;\n\n"
                "\tresult = incfs_kread(bfc, entries, bytes_to_read, bm_entry_off);",
                "\tloff_t bm_entry_off;\n"
                "\tsize_t bytes_to_read;\n"
                "\tssize_t result = 0;\n\n"
                "\tif (!bfc || !entries)\n"
                "\t\treturn -EFAULT;\n\n"
                "\t/* COS17_R13_W3_FORMAT_BM_READ_FIX */\n"
                "\tif (blocks_number <= 0)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (start_index < 0 || bm_base_off <= 0)\n"
                "\t\treturn -ENODATA;\n\n"
                "\tif ((u64)start_index >\n"
                "\t    (u64)(LLONG_MAX - bm_base_off) / sizeof(*entries))\n"
                "\t\treturn -EINVAL;\n\n"
                "\tbm_entry_off = bm_base_off + (loff_t)sizeof(*entries) * start_index;\n"
                "\tbytes_to_read = sizeof(*entries) * (size_t)blocks_number;\n\n"
                "\tresult = incfs_kread(bfc, entries, bytes_to_read, bm_entry_off);",
            ),
            # 3.4 [P1] incfs_read_file_header()
            (
                "\tssize_t bytes_read = 0;\n"
                "\tstruct incfs_file_header fh = {};\n\n"
                "\tif (!bfc || !first_md_off)\n"
                "\t\treturn -EFAULT;",
                "\tssize_t bytes_read = 0;\n"
                "\tstruct incfs_file_header fh = {};\n"
                "\tloff_t md_off;\n\n"
                "\tif (!bfc || !first_md_off)\n"
                "\t\treturn -EFAULT;",
            ),
            (
                "\tif (le16_to_cpu(fh.fh_header_size) != sizeof(fh))\n"
                "\t\treturn -EILSEQ;\n\n"
                "\tif (first_md_off)\n"
                "\t\t*first_md_off = le64_to_cpu(fh.fh_first_md_offset);",
                "\tif (le16_to_cpu(fh.fh_header_size) != sizeof(fh))\n"
                "\t\treturn -EILSEQ;\n\n"
                "\t/* COS17_R13_W3_FORMAT_FH_MD_OFF_FIX */\n"
                "\tmd_off = le64_to_cpu(fh.fh_first_md_offset);\n"
                "\tif (md_off < 0 || (md_off > 0 && md_off < (loff_t)sizeof(fh)))\n"
                "\t\treturn -EBADMSG;\n\n"
                "\tif (first_md_off)\n"
                "\t\t*first_md_off = md_off;",
            ),
            # 3.5 [P0] incfs_read_next_metadata_record()
            (
                "\tif (handler->md_record_offset == 0)\n"
                "\t\treturn -EPERM;\n\n"
                "\tmemset(&handler->md_buffer, 0, max_md_size);\n"
                "\tbytes_read = incfs_kread(bfc, &handler->md_buffer, max_md_size,\n"
                "\t\t\t\t handler->md_record_offset);\n"
                "\tif (bytes_read < 0)\n"
                "\t\treturn bytes_read;\n"
                "\tif (bytes_read < sizeof(*md_hdr))\n"
                "\t\treturn -EBADMSG;\n\n"
                "\tmd_hdr = &handler->md_buffer.md_header;\n"
                "\tnext_record = le64_to_cpu(md_hdr->h_next_md_offset);\n"
                "\tprev_record = le64_to_cpu(md_hdr->h_prev_md_offset);\n"
                "\tmd_record_size = le16_to_cpu(md_hdr->h_record_size);\n\n"
                "\tif (md_record_size > max_md_size) {\n"
                '\t\tpr_warn("incfs: The record is too large. Size: %ld",\n'
                "\t\t\t\tmd_record_size);\n"
                "\t\treturn -EBADMSG;\n"
                "\t}\n\n"
                "\tif (bytes_read < md_record_size) {\n"
                '\t\tpr_warn("incfs: The record hasn\'t been fully read.");\n'
                "\t\treturn -EBADMSG;\n"
                "\t}",
                "\t/* COS17_R13_W3_FORMAT_MD_REC_FIX */\n"
                "\tif (handler->md_record_offset <= 0)\n"
                "\t\treturn -EPERM;\n\n"
                "\tmemset(&handler->md_buffer, 0, max_md_size);\n"
                "\tbytes_read = incfs_kread(bfc, &handler->md_buffer, max_md_size,\n"
                "\t\t\t\t handler->md_record_offset);\n"
                "\tif (bytes_read < 0)\n"
                "\t\treturn bytes_read;\n"
                "\tif ((size_t)bytes_read < sizeof(*md_hdr))\n"
                "\t\treturn -EBADMSG;\n\n"
                "\tmd_hdr = &handler->md_buffer.md_header;\n"
                "\tnext_record = le64_to_cpu(md_hdr->h_next_md_offset);\n"
                "\tprev_record = le64_to_cpu(md_hdr->h_prev_md_offset);\n"
                "\tmd_record_size = le16_to_cpu(md_hdr->h_record_size);\n\n"
                "\tif (md_record_size < sizeof(*md_hdr) ||\n"
                "\t    md_record_size > (size_t)max_md_size) {\n"
                '\t\tpr_warn("incfs: Invalid record size: %zu",\n'
                "\t\t\t\tmd_record_size);\n"
                "\t\treturn -EBADMSG;\n"
                "\t}\n\n"
                "\tif ((size_t)bytes_read < md_record_size) {\n"
                '\t\tpr_warn("incfs: The record hasn\'t been fully read.");\n'
                "\t\treturn -EBADMSG;\n"
                "\t}",
            ),
            (
                "\tcase INCFS_MD_BLOCK_MAP:\n"
                "\t\tif (handler->handle_blockmap)\n"
                "\t\t\tres = handler->handle_blockmap(\n"
                "\t\t\t\t&handler->md_buffer.blockmap, handler);\n"
                "\t\tbreak;\n"
                "\tcase INCFS_MD_FILE_ATTR:\n"
                "\t\tif (handler->handle_file_attr)\n"
                "\t\t\tres = handler->handle_file_attr(\n"
                "\t\t\t\t&handler->md_buffer.file_attr, handler);\n"
                "\t\tbreak;\n"
                "\tcase INCFS_MD_SIGNATURE:\n"
                "\t\tif (handler->handle_signature)\n"
                "\t\t\tres = handler->handle_signature(\n"
                "\t\t\t\t&handler->md_buffer.signature, handler);\n"
                "\t\tbreak;",
                "\tcase INCFS_MD_BLOCK_MAP:\n"
                "\t\tif (md_record_size < sizeof(handler->md_buffer.blockmap)) {\n"
                "\t\t\tres = -EBADMSG;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (handler->handle_blockmap)\n"
                "\t\t\tres = handler->handle_blockmap(\n"
                "\t\t\t\t&handler->md_buffer.blockmap, handler);\n"
                "\t\tbreak;\n"
                "\tcase INCFS_MD_FILE_ATTR:\n"
                "\t\tif (md_record_size < sizeof(handler->md_buffer.file_attr)) {\n"
                "\t\t\tres = -EBADMSG;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (handler->handle_file_attr)\n"
                "\t\t\tres = handler->handle_file_attr(\n"
                "\t\t\t\t&handler->md_buffer.file_attr, handler);\n"
                "\t\tbreak;\n"
                "\tcase INCFS_MD_SIGNATURE:\n"
                "\t\tif (md_record_size < sizeof(handler->md_buffer.signature)) {\n"
                "\t\t\tres = -EBADMSG;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tif (handler->handle_signature)\n"
                "\t\t\tres = handler->handle_signature(\n"
                "\t\t\t\t&handler->md_buffer.signature, handler);\n"
                "\t\tbreak;",
            ),
            # 3.4 [P1] incfs_kread() / incfs_kwrite() ssize_t ret
            (
                "ssize_t incfs_kread(struct backing_file_context *bfc, void *buf, size_t size,\n"
                "\t\t    loff_t pos)\n"
                "{\n"
                "\tconst struct cred *old_cred = override_creds(bfc->bc_cred);\n"
                "\tint ret = kernel_read(bfc->bc_file, buf, size, &pos);\n\n"
                "\trevert_creds(old_cred);\n"
                "\treturn ret;\n"
                "}\n\n"
                "ssize_t incfs_kwrite(struct backing_file_context *bfc, const void *buf,\n"
                "\t\t     size_t size, loff_t pos)\n"
                "{\n"
                "\tconst struct cred *old_cred = override_creds(bfc->bc_cred);\n"
                "\tint ret = kernel_write(bfc->bc_file, buf, size, &pos);",
                "ssize_t incfs_kread(struct backing_file_context *bfc, void *buf, size_t size,\n"
                "\t\t    loff_t pos)\n"
                "{\n"
                "\t/* COS17_R13_W3_FORMAT_KRW_SSIZE_FIX */\n"
                "\tconst struct cred *old_cred = override_creds(bfc->bc_cred);\n"
                "\tssize_t ret = kernel_read(bfc->bc_file, buf, size, &pos);\n\n"
                "\trevert_creds(old_cred);\n"
                "\treturn ret;\n"
                "}\n\n"
                "ssize_t incfs_kwrite(struct backing_file_context *bfc, const void *buf,\n"
                "\t\t     size_t size, loff_t pos)\n"
                "{\n"
                "\tconst struct cred *old_cred = override_creds(bfc->bc_cred);\n"
                "\tssize_t ret = kernel_write(bfc->bc_file, buf, size, &pos);",
            ),
        ],
    )

    # 4. fs/incfs/data_mgmt.h (4.0 supporting 5.12)
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/incfs/data_mgmt.h",
        "/* COS17_R13_W3_DMGMT_H_XATTR_LOCK_FIX */",
        "incfs data_mgmt.h add mi_xattr_lock to mount_info",
        [
            (
                "\tvoid *log_xattr;\n"
                "\tsize_t log_xattr_size;\n\n"
                "\tvoid *pending_read_xattr;\n"
                "\tsize_t pending_read_xattr_size;",
                "\t/* COS17_R13_W3_DMGMT_H_XATTR_LOCK_FIX */\n"
                "\tspinlock_t mi_xattr_lock;\n\n"
                "\tvoid *log_xattr;\n"
                "\tsize_t log_xattr_size;\n\n"
                "\tvoid *pending_read_xattr;\n"
                "\tsize_t pending_read_xattr_size;",
            ),
        ],
    )

    # 5. fs/incfs/data_mgmt.c (findings 4.0-4.9)
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/incfs/data_mgmt.c",
        "/* COS17_R13_W3_DMGMT_XATTR_LOCK_FIX */",
        "incfs data_mgmt.c fix realloc, overflows, logging, hash tree, blocks, and signature md",
        [
            # 4.0 spin_lock_init(&mi->mi_xattr_lock)
            (
                "\tspin_lock_init(&mi->mi_log.rl_lock);\n"
                "\tINIT_LIST_HEAD(&mi->mi_reads_list_head);",
                "\tspin_lock_init(&mi->mi_log.rl_lock);\n"
                "\t/* COS17_R13_W3_DMGMT_XATTR_LOCK_FIX */\n"
                "\tspin_lock_init(&mi->mi_xattr_lock);\n"
                "\tINIT_LIST_HEAD(&mi->mi_reads_list_head);",
            ),
            # 4.1 [P1] incfs_realloc_mount_info()
            (
                "\t\tif (options->read_log_pages > 0) {\n"
                "\t\t\tnew_buffer_size = PAGE_SIZE * options->read_log_pages;\n"
                "\t\t\tnew_buffer = kzalloc(new_buffer_size, GFP_NOFS);\n"
                "\t\t\tif (!new_buffer)\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t}",
                "\t\tif (options->read_log_pages > 0) {\n"
                "\t\t\t/* COS17_R13_W3_DMGMT_REALLOC_FIX */\n"
                "\t\t\tif (options->read_log_pages >\n"
                "\t\t\t    KMALLOC_MAX_SIZE / PAGE_SIZE)\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\tnew_buffer_size = PAGE_SIZE * options->read_log_pages;\n"
                "\t\t\tnew_buffer = kzalloc(new_buffer_size, GFP_NOFS);\n"
                "\t\t\tif (!new_buffer)\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t}",
            ),
            # 4.2 [P0] incfs_open_data_file()
            (
                "\tdf->df_size = size;\n"
                "\tif (size > 0)\n"
                "\t\tdf->df_data_block_count = get_blocks_count_for_size(size);",
                "\t/* COS17_R13_W3_DMGMT_SIZE_OVF_FIX */\n"
                "\tif (size > (u64)mi->mi_sb->s_maxbytes ||\n"
                "\t    (size > 0 && (size - 1) / INCFS_DATA_FILE_BLOCK_SIZE >= INT_MAX)) {\n"
                "\t\terror = -EFBIG;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tdf->df_size = size;\n"
                "\tif (size > 0)\n"
                "\t\tdf->df_data_block_count = get_blocks_count_for_size(size);",
            ),
            # 4.2 [P0] make_inode_ready_for_data_ops()
            (
                "\tstruct inode_info *node = get_incfs_node(inode);\n"
                "\tstruct data_file *df = NULL;\n"
                "\tint err = 0;\n\n"
                "\tinode_lock(inode);",
                "\tstruct inode_info *node = get_incfs_node(inode);\n"
                "\tstruct data_file *df = NULL;\n"
                "\tint err = 0;\n\n"
                "\t/* COS17_R13_W3_DMGMT_READY_NODE_FIX */\n"
                "\tif (!node)\n"
                "\t\treturn -EBADF;\n\n"
                "\tinode_lock(inode);",
            ),
            # 4.3 [P1] log_block_read()
            (
                "\tspin_lock(&log->rl_lock);\n"
                "\tif (log->rl_size == 0) {\n"
                "\t\tspin_unlock(&log->rl_lock);\n"
                "\t\treturn;\n"
                "\t}\n\n"
                "\thead = &log->rl_head;\n"
                "\ttail = &log->rl_tail;\n"
                "\trelative_us = now_us - head->base_record.absolute_ts_us;\n\n"
                "\tif (memcmp(id, &head->base_record.file_id, sizeof(incfs_uuid_t)) ||\n"
                "\t    relative_us >= 1ll << 32) {",
                "\tspin_lock(&log->rl_lock);\n"
                "\t/* COS17_R13_W3_DMGMT_LOG_FIX */\n"
                "\tif (!log->rl_ring_buf || log->rl_size < (int)sizeof(union log_record)) {\n"
                "\t\tspin_unlock(&log->rl_lock);\n"
                "\t\treturn;\n"
                "\t}\n\n"
                "\thead = &log->rl_head;\n"
                "\ttail = &log->rl_tail;\n"
                "\trelative_us = now_us - head->base_record.absolute_ts_us;\n\n"
                "\tif (head->current_record_no == 0 ||\n"
                "\t    memcmp(id, &head->base_record.file_id, sizeof(incfs_uuid_t)) ||\n"
                "\t    relative_us < 0 || relative_us >= 1ll << 32) {",
            ),
            # 4.4 [P0] validate_hash_tree() 64-bit offsets + smp_rmb/smp_wmb
            (
                "\tfor (lvl = 0; lvl < tree->depth; lvl++) {\n"
                "\t\tloff_t lvl_off = tree->hash_level_suboffset[lvl];\n\n"
                "\t\thash_block_offset[lvl] =\n"
                "\t\t\tlvl_off + round_down(hash_block_index * digest_size,\n"
                "\t\t\t\t\t     INCFS_DATA_FILE_BLOCK_SIZE);\n"
                "\t\thash_offset_in_block[lvl] = hash_block_index * digest_size %\n"
                "\t\t\t\t\t    INCFS_DATA_FILE_BLOCK_SIZE;\n"
                "\t\thash_block_index /= hash_per_block;\n"
                "\t}",
                "\tfor (lvl = 0; lvl < tree->depth; lvl++) {\n"
                "\t\tloff_t lvl_off = tree->hash_level_suboffset[lvl];\n"
                "\t\t/* COS17_R13_W3_DMGMT_HASH_TREE_FIX */\n"
                "\t\tloff_t byte_off = (loff_t)hash_block_index * digest_size;\n\n"
                "\t\thash_block_offset[lvl] =\n"
                "\t\t\tlvl_off + round_down(byte_off,\n"
                "\t\t\t\t\t     INCFS_DATA_FILE_BLOCK_SIZE);\n"
                "\t\thash_offset_in_block[lvl] =\n"
                "\t\t\t(size_t)byte_off % INCFS_DATA_FILE_BLOCK_SIZE;\n"
                "\t\thash_block_index /= hash_per_block;\n"
                "\t}",
            ),
            (
                "\t\tif (page && PageChecked(page)) {\n"
                "\t\t\tu8 *addr = kmap_atomic(page);\n\n"
                "\t\t\tmemcpy(stored_digest, addr + hash_offset_in_block[lvl],\n"
                "\t\t\t       digest_size);\n"
                "\t\t\tkunmap_atomic(addr);\n"
                "\t\t\tput_page(page);\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
                "\t\tif (page && PageChecked(page)) {\n"
                "\t\t\tu8 *addr;\n\n"
                "\t\t\tsmp_rmb();\n"
                "\t\t\taddr = kmap_atomic(page);\n"
                "\t\t\tmemcpy(stored_digest, addr + hash_offset_in_block[lvl],\n"
                "\t\t\t       digest_size);\n"
                "\t\t\tkunmap_atomic(addr);\n"
                "\t\t\tput_page(page);\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
            ),
            (
                "\t\t\tmemcpy(addr, buf, INCFS_DATA_FILE_BLOCK_SIZE);\n"
                "\t\t\tkunmap_atomic(addr);\n"
                "\t\t\tSetPageChecked(page);",
                "\t\t\tmemcpy(addr, buf, INCFS_DATA_FILE_BLOCK_SIZE);\n"
                "\t\t\tkunmap_atomic(addr);\n"
                "\t\t\tsmp_wmb();\n"
                "\t\t\tSetPageChecked(page);",
            ),
            # 4.5 [P1] incfs_get_filled_blocks()
            (
                "\tif (in_range) {\n"
                "\t\trange.end = arg->index_out;\n"
                "\t\terror = copy_one_range(&range, buffer, size, size_out);\n"
                "\t\tif (error)\n"
                "\t\t\targ->index_out = range.begin;\n"
                "\t}\n\n"
                "\tif (!error && in_range && arg->start_index == 0 &&\n"
                "\t    end_index == df->df_total_block_count &&\n"
                "\t    *size_out == sizeof(struct incfs_filled_range)) {",
                "\tif (in_range) {\n"
                "\t\tint copy_err;\n\n"
                "\t\t/* COS17_R13_W3_DMGMT_FILLED_FIX */\n"
                "\t\trange.end = arg->index_out;\n"
                "\t\tcopy_err = copy_one_range(&range, buffer, size, size_out);\n"
                "\t\tif (copy_err) {\n"
                "\t\t\targ->index_out = range.begin;\n"
                "\t\t\tif (!error)\n"
                "\t\t\t\terror = copy_err;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tif (!error && in_range && arg->start_index == 0 &&\n"
                "\t    arg->index_out == end_index &&\n"
                "\t    end_index == df->df_total_block_count &&\n"
                "\t    *size_out == sizeof(struct incfs_filled_range)) {",
            ),
            # 4.6 [P0] incfs_read_data_file_block()
            (
                "\tif (!dst.data || !df)\n"
                "\t\treturn -EFAULT;\n\n"
                "\tif (tmp.len < 2 * INCFS_DATA_FILE_BLOCK_SIZE)",
                "\t/* COS17_R13_W3_DMGMT_READ_BLK_FIX */\n"
                "\tif (!dst.data || !tmp.data || !df)\n"
                "\t\treturn -EFAULT;\n\n"
                "\tif (tmp.len < 2 * INCFS_DATA_FILE_BLOCK_SIZE)",
            ),
            (
                "\tif (result > 0) {\n"
                "\t\tint err = validate_hash_tree(bfc, f, index, dst, tmp.data);\n\n"
                "\t\tif (err < 0)\n"
                "\t\t\tresult = err;\n"
                "\t}",
                "\tif (result >= 0) {\n"
                "\t\tint err = validate_hash_tree(bfc, f, index,\n"
                "\t\t\t\t\t     range(dst.data, result), tmp.data);\n\n"
                "\t\tif (err < 0)\n"
                "\t\t\tresult = err;\n"
                "\t}",
            ),
            # 4.7 [P1] incfs_process_new_data_block()
            (
                "\tif (block->block_index >= df->df_data_block_count)\n"
                "\t\treturn -ERANGE;\n\n"
                "\tsegment = get_file_segment(df, block->block_index);\n"
                "\tif (!segment)\n"
                "\t\treturn -EFAULT;\n"
                "\tif (block->compression == COMPRESSION_LZ4)\n"
                "\t\tflags |= INCFS_BLOCK_COMPRESSED_LZ4;",
                "\tif (block->block_index >= df->df_data_block_count)\n"
                "\t\treturn -ERANGE;\n\n"
                "\t/* COS17_R13_W3_DMGMT_NEW_DATA_FIX */\n"
                "\tif (block->data_len == 0)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tsegment = get_file_segment(df, block->block_index);\n"
                "\tif (!segment)\n"
                "\t\treturn -EFAULT;\n"
                "\tif (block->compression == COMPRESSION_LZ4)\n"
                "\t\tflags |= INCFS_BLOCK_COMPRESSED_LZ4;\n"
                "\telse if (block->compression != COMPRESSION_NONE)\n"
                "\t\treturn -EINVAL;\n"
                "\telse if (block->data_len > INCFS_DATA_FILE_BLOCK_SIZE)\n"
                "\t\treturn -EINVAL;",
            ),
            # 4.8 [P0] incfs_process_new_hash_block()
            (
                "\thash_area_base = sig->hash_offset;\n"
                "\thash_area_size = sig->hash_size;\n"
                "\tif (hash_area_size < block->block_index * INCFS_DATA_FILE_BLOCK_SIZE\n"
                "\t\t\t\t+ block->data_len) {\n"
                "\t\t/* Hash block goes beyond dedicated hash area of this file. */\n"
                "\t\treturn -ERANGE;\n"
                "\t}",
                "\t/* COS17_R13_W3_DMGMT_NEW_HASH_FIX */\n"
                "\tif (block->data_len > INCFS_DATA_FILE_BLOCK_SIZE)\n"
                "\t\treturn -EINVAL;\n\n"
                "\thash_area_base = sig->hash_offset;\n"
                "\thash_area_size = sig->hash_size;\n"
                "\tif ((u64)block->block_index * INCFS_DATA_FILE_BLOCK_SIZE +\n"
                "\t    block->data_len > (u64)hash_area_size) {\n"
                "\t\t/* Hash block goes beyond dedicated hash area of this file. */\n"
                "\t\treturn -ERANGE;\n"
                "\t}",
            ),
            # 4.2 [P0] process_blockmap_md()
            (
                "\tif (df->df_data_block_count > block_count)\n"
                "\t\treturn -EBADMSG;",
                "\t/* COS17_R13_W3_DMGMT_BM_MD_FIX */\n"
                "\tif (block_count > INT_MAX ||\n"
                "\t    (u32)df->df_data_block_count > block_count ||\n"
                "\t    base_off < 0 ||\n"
                "\t    (block_count > 0 &&\n"
                "\t     base_off < (loff_t)sizeof(struct incfs_file_header)))\n"
                "\t\treturn -EBADMSG;",
            ),
            # 4.9 [P0] process_file_signature_md()
            (
                "\tsignature->hash_offset = le64_to_cpu(sg->sg_hash_tree_offset);\n"
                "\tsignature->hash_size = le32_to_cpu(sg->sg_hash_tree_size);\n"
                "\tsignature->sig_offset = le64_to_cpu(sg->sg_sig_offset);\n"
                "\tsignature->sig_size = le32_to_cpu(sg->sg_sig_size);\n\n"
                "\tbuf = kzalloc(signature->sig_size, GFP_NOFS);",
                "\t/* COS17_R13_W3_DMGMT_SIG_MD_FIX */\n"
                "\tif (df->df_hash_tree || df->df_signature) {\n"
                "\t\terror = -EBADMSG;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tsignature->hash_offset = le64_to_cpu(sg->sg_hash_tree_offset);\n"
                "\tsignature->hash_size = le32_to_cpu(sg->sg_hash_tree_size);\n"
                "\tsignature->sig_offset = le64_to_cpu(sg->sg_sig_offset);\n"
                "\tsignature->sig_size = le32_to_cpu(sg->sg_sig_size);\n\n"
                "\tif (signature->sig_size == 0 ||\n"
                "\t    signature->sig_size > INCFS_MAX_SIGNATURE_SIZE ||\n"
                "\t    signature->sig_offset < sizeof(struct incfs_file_header) ||\n"
                "\t    signature->sig_offset > (u64)handler->md_record_offset ||\n"
                "\t    signature->sig_size >\n"
                "\t\t(u64)handler->md_record_offset - signature->sig_offset) {\n"
                "\t\terror = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tif (signature->hash_size > 0 &&\n"
                "\t    (signature->hash_offset < sizeof(struct incfs_file_header) ||\n"
                "\t     signature->hash_offset > (u64)handler->md_record_offset ||\n"
                "\t     signature->hash_size >\n"
                "\t\t(u64)handler->md_record_offset - signature->hash_offset)) {\n"
                "\t\terror = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tbuf = kzalloc(signature->sig_size, GFP_NOFS);",
            ),
            # 4.2 [P0] incfs_scan_metadata_chain()
            (
                "\tif (df->df_hash_tree) {\n"
                "\t\tint hash_block_count = get_blocks_count_for_size(\n"
                "\t\t\tdf->df_hash_tree->hash_tree_area_size);\n\n"
                "\t\tif (df->df_data_block_count + hash_block_count !=\n"
                "\t\t    df->df_total_block_count)\n"
                "\t\t\tresult = -EINVAL;\n"
                "\t} else if (df->df_data_block_count != df->df_total_block_count)\n"
                "\t\tresult = -EINVAL;",
                "\t/* COS17_R13_W3_DMGMT_SCAN_MD_FIX */\n"
                "\tif (result >= 0) {\n"
                "\t\tif (df->df_hash_tree) {\n"
                "\t\t\tint hash_block_count = get_blocks_count_for_size(\n"
                "\t\t\t\tdf->df_hash_tree->hash_tree_area_size);\n\n"
                "\t\t\tif ((u64)df->df_data_block_count +\n"
                "\t\t\t    (u64)hash_block_count !=\n"
                "\t\t\t    (u64)df->df_total_block_count)\n"
                "\t\t\t\tresult = -EINVAL;\n"
                "\t\t} else if (df->df_data_block_count !=\n"
                "\t\t\t   df->df_total_block_count) {\n"
                "\t\t\tresult = -EINVAL;\n"
                "\t\t}\n"
                "\t}",
            ),
            # 4.3 [P1] incfs_collect_logged_reads()
            (
                "\tspin_lock(&log->rl_lock);\n"
                "\thead = &log->rl_head;\n"
                "\ttail = &log->rl_tail;\n\n"
                "\tif (reader_state->generation_id != head->generation_id) {",
                "\tspin_lock(&log->rl_lock);\n"
                "\t/* COS17_R13_W3_DMGMT_COLLECT_LOG_FIX */\n"
                "\tif (!log->rl_ring_buf || log->rl_size < (int)sizeof(union log_record)) {\n"
                "\t\tspin_unlock(&log->rl_lock);\n"
                "\t\treturn 0;\n"
                "\t}\n\n"
                "\thead = &log->rl_head;\n"
                "\ttail = &log->rl_tail;\n\n"
                "\tif (reader_state->generation_id != head->generation_id ||\n"
                "\t    reader_state->next_offset >\n"
                "\t    (size_t)log->rl_size - sizeof(union log_record)) {",
            ),
        ],
    )

    # 6. fs/incfs/vfs.c (findings 5.1-5.13)
    apply_anchor_patch(
        kroot,
        patch_file,
        "fs/incfs/vfs.c",
        "/* COS17_R13_W3_VFS_INODE_FIX */",
        "incfs vfs.c fix RCU inode lifecycle, rename/path/index safety, locks, and overflows",
        [
            # 5.1 [P0] .free_inode = free_inode
            (
                "\t.alloc_inode\t= alloc_inode,\n"
                "\t.destroy_inode\t= free_inode,",
                "\t.alloc_inode\t= alloc_inode,\n"
                "\t/* COS17_R13_W3_VFS_INODE_FIX */\n"
                "\t.free_inode\t= free_inode,",
            ),
            # 5.2 [P0] dir_rename_wrap() rejects non-zero flags
            (
                "static int dir_rename_wrap(struct inode *old_dir, struct dentry *old_dentry,\n"
                "\t\tstruct inode *new_dir, struct dentry *new_dentry,\n"
                "\t\tunsigned int flags)\n"
                "{\n"
                "\treturn dir_rename(old_dir, old_dentry, new_dir, new_dentry);\n"
                "}",
                "static int dir_rename_wrap(struct inode *old_dir, struct dentry *old_dentry,\n"
                "\t\tstruct inode *new_dir, struct dentry *new_dentry,\n"
                "\t\tunsigned int flags)\n"
                "{\n"
                "\t/* COS17_R13_W3_VFS_RENAME_FLAGS_FIX */\n"
                "\tif (flags)\n"
                "\t\treturn -EINVAL;\n"
                "\treturn dir_rename(old_dir, old_dentry, new_dir, new_dentry);\n"
                "}",
            ),
            # 5.3 [P0] struct log_file_state spinlock
            (
                "struct log_file_state {\n"
                "\tstruct read_log_state state;\n"
                "};",
                "struct log_file_state {\n"
                "\t/* COS17_R13_W3_VFS_LOG_LOCK_FIX */\n"
                "\tspinlock_t lock;\n"
                "\tstruct read_log_state state;\n"
                "};",
            ),
            # 5.4 [P0] read_size_attr()
            (
                "static u64 read_size_attr(struct dentry *backing_dentry)\n"
                "{\n"
                "\t__le64 attr_value;\n"
                "\tssize_t bytes_read;\n\n"
                "\tbytes_read = vfs_getxattr(backing_dentry, INCFS_XATTR_SIZE_NAME,\n"
                "\t\t\t(char *)&attr_value, sizeof(attr_value));\n\n"
                "\tif (bytes_read != sizeof(attr_value))\n"
                "\t\treturn 0;\n\n"
                "\treturn le64_to_cpu(attr_value);\n"
                "}",
                "static u64 read_size_attr(struct dentry *backing_dentry)\n"
                "{\n"
                "\t__le64 attr_value;\n"
                "\tssize_t bytes_read;\n"
                "\tu64 size;\n\n"
                "\tbytes_read = vfs_getxattr(backing_dentry, INCFS_XATTR_SIZE_NAME,\n"
                "\t\t\t(char *)&attr_value, sizeof(attr_value));\n\n"
                "\tif (bytes_read != sizeof(attr_value))\n"
                "\t\treturn 0;\n\n"
                "\t/* COS17_R13_W3_VFS_SIZE_OVF_FIX */\n"
                "\tsize = le64_to_cpu(attr_value);\n"
                "\tif (size > 0 && (size - 1) / INCFS_DATA_FILE_BLOCK_SIZE >= INT_MAX)\n"
                "\t\treturn 0;\n\n"
                "\treturn size;\n"
                "}",
            ),
            # 5.3 [P0] log_open()
            (
                "\tlog_state->state = incfs_get_log_state(mi);\n"
                "\tfile->private_data = log_state;",
                "\tspin_lock_init(&log_state->lock);\n"
                "\tlog_state->state = incfs_get_log_state(mi);\n"
                "\tfile->private_data = log_state;",
            ),
            # 5.3 [P0] log_read()
            (
                "\twhile (reads_to_collect > 0) {\n"
                "\t\tstruct read_log_state next_state = READ_ONCE(log_state->state);\n"
                "\t\tint reads_collected = incfs_collect_logged_reads(\n"
                "\t\t\tmi, &next_state, reads_buf,\n"
                "\t\t\tmin_t(ssize_t, reads_to_collect, reads_per_page));\n"
                "\t\tif (reads_collected <= 0) {\n"
                "\t\t\tresult = total_reads_collected ?\n"
                "\t\t\t\t\t total_reads_collected *\n"
                "\t\t\t\t\t\t sizeof(*reads_buf) :\n"
                "\t\t\t\t\t reads_collected;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tif (copy_to_user(buf, reads_buf,\n"
                "\t\t\t\t reads_collected * sizeof(*reads_buf))) {\n"
                "\t\t\tresult = total_reads_collected ?\n"
                "\t\t\t\t\t total_reads_collected *\n"
                "\t\t\t\t\t\t sizeof(*reads_buf) :\n"
                "\t\t\t\t\t -EFAULT;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n\n"
                "\t\tWRITE_ONCE(log_state->state, next_state);",
                "\twhile (reads_to_collect > 0) {\n"
                "\t\tstruct read_log_state next_state;\n"
                "\t\tint reads_collected;\n\n"
                "\t\tspin_lock(&log_state->lock);\n"
                "\t\tnext_state = log_state->state;\n"
                "\t\tspin_unlock(&log_state->lock);\n\n"
                "\t\treads_collected = incfs_collect_logged_reads(\n"
                "\t\t\tmi, &next_state, reads_buf,\n"
                "\t\t\tmin_t(ssize_t, reads_to_collect, reads_per_page));\n"
                "\t\tif (reads_collected <= 0) {\n"
                "\t\t\tresult = total_reads_collected ?\n"
                "\t\t\t\t\t total_reads_collected *\n"
                "\t\t\t\t\t\t sizeof(*reads_buf) :\n"
                "\t\t\t\t\t reads_collected;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tif (copy_to_user(buf, reads_buf,\n"
                "\t\t\t\t reads_collected * sizeof(*reads_buf))) {\n"
                "\t\t\tresult = total_reads_collected ?\n"
                "\t\t\t\t\t total_reads_collected *\n"
                "\t\t\t\t\t\t sizeof(*reads_buf) :\n"
                "\t\t\t\t\t -EFAULT;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n\n"
                "\t\tspin_lock(&log_state->lock);\n"
                "\t\tlog_state->state = next_state;\n"
                "\t\tspin_unlock(&log_state->lock);",
            ),
            # 5.3 [P0] log_poll()
            (
                "\tstruct mount_info *mi = get_mount_info(file_superblock(file));\n"
                "\tint count;\n"
                "\t__poll_t ret = 0;\n\n"
                "\tpoll_wait(file, &mi->mi_log.ml_notif_wq, wait);\n"
                "\tcount = incfs_get_uncollected_logs_count(mi, &log_state->state);",
                "\tstruct mount_info *mi = get_mount_info(file_superblock(file));\n"
                "\tstruct read_log_state state;\n"
                "\tint count;\n"
                "\t__poll_t ret = 0;\n\n"
                "\tpoll_wait(file, &mi->mi_log.ml_notif_wq, wait);\n"
                "\tspin_lock(&log_state->lock);\n"
                "\tstate = log_state->state;\n"
                "\tspin_unlock(&log_state->lock);\n"
                "\tcount = incfs_get_uncollected_logs_count(mi, &state);",
            ),
            # 5.5 [P1] open_or_create_index_dir()
            (
                "\t} else if (d_really_is_positive(index_dentry)) {\n"
                "\t\t/* Index already exists. */\n"
                "\t\t*created = false;\n"
                "\t\treturn index_dentry;\n"
                "\t}",
                "\t} else if (d_really_is_positive(index_dentry)) {\n"
                "\t\t/* COS17_R13_W3_VFS_INDEX_DIR_FIX */\n"
                "\t\tif (!d_is_dir(index_dentry)) {\n"
                "\t\t\tdput(index_dentry);\n"
                "\t\t\treturn ERR_PTR(-ENOTDIR);\n"
                "\t\t}\n"
                "\t\t/* Index already exists. */\n"
                "\t\t*created = false;\n"
                "\t\treturn index_dentry;\n"
                "\t}",
            ),
            # 5.6 [P0] read_single_page()
            (
                "\tint result = 0;\n"
                "\tvoid *page_start = kmap(page);\n"
                "\tint block_index;\n"
                "\tint timeout_ms;\n\n"
                "\tif (!df)\n"
                "\t\treturn -EBADF;",
                "\tint result = 0;\n"
                "\tvoid *page_start;\n"
                "\tint block_index;\n"
                "\tint timeout_ms;\n\n"
                "\t/* COS17_R13_W3_VFS_READPAGE_FIX */\n"
                "\tif (!df) {\n"
                "\t\tunlock_page(page);\n"
                "\t\treturn -EBADF;\n"
                "\t}\n\n"
                "\tpage_start = kmap(page);",
            ),
            (
                "\t\ttmp.data = (u8 *)__get_free_pages(GFP_NOFS, get_order(tmp.len));\n"
                "\t\tbytes_to_read = min_t(loff_t, size - offset, PAGE_SIZE);\n"
                "\t\tread_result = incfs_read_data_file_block(\n"
                "\t\t\trange(page_start, bytes_to_read), f, block_index,\n"
                "\t\t\ttimeout_ms, tmp);\n\n"
                "\t\tfree_pages((unsigned long)tmp.data, get_order(tmp.len));",
                "\t\ttmp.data = (u8 *)__get_free_pages(GFP_NOFS, get_order(tmp.len));\n"
                "\t\tif (!tmp.data) {\n"
                "\t\t\tread_result = -ENOMEM;\n"
                "\t\t} else {\n"
                "\t\t\tbytes_to_read = min_t(loff_t, size - offset, PAGE_SIZE);\n"
                "\t\t\tread_result = incfs_read_data_file_block(\n"
                "\t\t\t\trange(page_start, bytes_to_read), f,\n"
                "\t\t\t\tblock_index, timeout_ms, tmp);\n\n"
                "\t\t\tfree_pages((unsigned long)tmp.data, get_order(tmp.len));\n"
                "\t\t}",
            ),
            # 5.4 [P0] init_new_file() block_count overflow check
            (
                "\tstruct backing_file_context *bfc = NULL;\n"
                "\tu32 block_count;\n"
                "\tstruct mem_range raw_signature = { NULL };",
                "\tstruct backing_file_context *bfc = NULL;\n"
                "\tu32 block_count;\n"
                "\tu32 hash_blocks;\n"
                "\tstruct mem_range raw_signature = { NULL };",
            ),
            (
                "\tblock_count = (u32)get_blocks_count_for_size(size);\n\n"
                "\tif (user_signature_info) {\n"
                "\t\traw_signature = incfs_copy_signature_info_from_user(\n"
                "\t\t\tuser_signature_info, signature_size);\n\n"
                "\t\tif (IS_ERR(raw_signature.data)) {\n"
                "\t\t\terror = PTR_ERR(raw_signature.data);\n"
                "\t\t\traw_signature.data = NULL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n\n"
                "\t\thash_tree = incfs_alloc_mtree(raw_signature, block_count);\n"
                "\t\tif (IS_ERR(hash_tree)) {\n"
                "\t\t\terror = PTR_ERR(hash_tree);\n"
                "\t\t\thash_tree = NULL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n\n"
                "\t\terror = incfs_write_signature_to_backing_file(\n"
                "\t\t\tbfc, raw_signature, hash_tree->hash_tree_area_size);\n"
                "\t\tif (error)\n"
                "\t\t\tgoto out;\n\n"
                "\t\tblock_count += get_blocks_count_for_size(\n"
                "\t\t\thash_tree->hash_tree_area_size);\n"
                "\t}",
                "\tif (size > 0 && (size - 1) / INCFS_DATA_FILE_BLOCK_SIZE >= INT_MAX) {\n"
                "\t\terror = -EFBIG;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tblock_count = (u32)get_blocks_count_for_size(size);\n\n"
                "\tif (user_signature_info) {\n"
                "\t\traw_signature = incfs_copy_signature_info_from_user(\n"
                "\t\t\tuser_signature_info, signature_size);\n\n"
                "\t\tif (IS_ERR(raw_signature.data)) {\n"
                "\t\t\terror = PTR_ERR(raw_signature.data);\n"
                "\t\t\traw_signature.data = NULL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n\n"
                "\t\thash_tree = incfs_alloc_mtree(raw_signature, block_count);\n"
                "\t\tif (IS_ERR(hash_tree)) {\n"
                "\t\t\terror = PTR_ERR(hash_tree);\n"
                "\t\t\thash_tree = NULL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n\n"
                "\t\thash_blocks = get_blocks_count_for_size(\n"
                "\t\t\thash_tree->hash_tree_area_size);\n"
                "\t\tif (hash_blocks > (u32)INT_MAX - block_count) {\n"
                "\t\t\terror = -EFBIG;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n\n"
                "\t\terror = incfs_write_signature_to_backing_file(\n"
                "\t\t\tbfc, raw_signature, hash_tree->hash_tree_area_size);\n"
                "\t\tif (error)\n"
                "\t\t\tgoto out;\n\n"
                "\t\tblock_count += hash_blocks;\n"
                "\t}",
            ),
            # 5.7 [P0] dir_relative_path_resolve()
            (
                "\tstruct path *base_path = &mi->mi_backing_dir_path;\n"
                "\tint dir_fd = get_unused_fd_flags(0);\n"
                "\tstruct file *dir_f = NULL;\n"
                "\tint error = 0;\n\n"
                "\tif (dir_fd < 0)\n"
                "\t\treturn dir_fd;\n\n"
                "\tdir_f = dentry_open(base_path, O_RDONLY | O_NOATIME, current_cred());\n\n"
                "\tif (IS_ERR(dir_f)) {\n"
                "\t\terror = PTR_ERR(dir_f);\n"
                "\t\tgoto out;\n"
                "\t}\n"
                "\tfd_install(dir_fd, dir_f);\n\n"
                "\tif (!relative_path) {\n"
                "\t\t/* No relative path given, just return the base dir. */\n"
                "\t\t*result_path = *base_path;\n"
                "\t\tpath_get(result_path);\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\terror = user_path_at_empty(dir_fd, relative_path,\n"
                "\t\tLOOKUP_FOLLOW | LOOKUP_DIRECTORY, result_path, NULL);\n\n"
                "out:\n"
                "\tksys_close(dir_fd);\n"
                "\tif (error)\n"
                '\t\tpr_debug("incfs: %s %d\\n", __func__, error);\n'
                "\treturn error;",
                "\tstruct path *base_path = &mi->mi_backing_dir_path;\n"
                "\tint dir_fd;\n"
                "\tstruct file *dir_f = NULL;\n"
                "\tint error = 0;\n\n"
                "\t/* COS17_R13_W3_VFS_PATH_ESCAPE_FIX */\n"
                "\tif (!relative_path) {\n"
                "\t\t/* No relative path given, just return the base dir. */\n"
                "\t\t*result_path = *base_path;\n"
                "\t\tpath_get(result_path);\n"
                "\t\treturn 0;\n"
                "\t}\n\n"
                "\tdir_fd = get_unused_fd_flags(0);\n"
                "\tif (dir_fd < 0)\n"
                "\t\treturn dir_fd;\n\n"
                "\tdir_f = dentry_open(base_path, O_RDONLY | O_NOATIME, current_cred());\n"
                "\tif (IS_ERR(dir_f)) {\n"
                "\t\terror = PTR_ERR(dir_f);\n"
                "\t\tput_unused_fd(dir_fd);\n"
                '\t\tpr_debug("incfs: %s %d\\n", __func__, error);\n'
                "\t\treturn error;\n"
                "\t}\n"
                "\tfd_install(dir_fd, dir_f);\n\n"
                "\terror = user_path_at_empty(dir_fd, relative_path,\n"
                "\t\tLOOKUP_FOLLOW | LOOKUP_DIRECTORY, result_path, NULL);\n"
                "\tif (!error && (result_path->mnt != base_path->mnt ||\n"
                "\t\t       !is_subdir(result_path->dentry, base_path->dentry))) {\n"
                "\t\tpath_put(result_path);\n"
                "\t\tresult_path->mnt = NULL;\n"
                "\t\tresult_path->dentry = NULL;\n"
                "\t\terror = -EINVAL;\n"
                "\t}\n\n"
                "\tksys_close(dir_fd);\n"
                "\tif (error)\n"
                '\t\tpr_debug("incfs: %s %d\\n", __func__, error);\n'
                "\treturn error;",
            ),
            # 5.4 [P0] ioctl_create_file() args.size overflow check
            (
                "\tif (copy_from_user(&args, usr_args, sizeof(args)) > 0) {\n"
                "\t\terror = -EFAULT;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tfile_name = strndup_user(u64_to_user_ptr(args.file_name), PATH_MAX);",
                "\tif (copy_from_user(&args, usr_args, sizeof(args)) > 0) {\n"
                "\t\terror = -EFAULT;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tif (args.size > (u64)mi->mi_sb->s_maxbytes ||\n"
                "\t    (args.size > 0 &&\n"
                "\t     (args.size - 1) / INCFS_DATA_FILE_BLOCK_SIZE >= INT_MAX)) {\n"
                "\t\terror = -EFBIG;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tfile_name = strndup_user(u64_to_user_ptr(args.file_name), PATH_MAX);",
            ),
            # 5.7 [P0] ioctl_create_file() reject subdirs of .index
            (
                "\tif (parent_dir_path.dentry == mi->mi_index_dir) {\n"
                "\t\t/* Can't create a file directly inside .index */\n"
                "\t\terror = -EBUSY;\n"
                "\t\tgoto out;\n"
                "\t}",
                "\tif (is_subdir(parent_dir_path.dentry, mi->mi_index_dir)) {\n"
                "\t\t/* Can't create a file inside .index */\n"
                "\t\terror = -EBUSY;\n"
                "\t\tgoto out;\n"
                "\t}",
            ),
            # 5.8 [P1] ioctl_fill_blocks() count > INT_MAX
            (
                "\tif (copy_from_user(&fill_blocks, usr_fill_blocks, sizeof(fill_blocks)))\n"
                "\t\treturn -EFAULT;\n\n"
                "\tusr_fill_block_array = u64_to_user_ptr(fill_blocks.fill_blocks);",
                "\tif (copy_from_user(&fill_blocks, usr_fill_blocks, sizeof(fill_blocks)))\n"
                "\t\treturn -EFAULT;\n\n"
                "\t/* COS17_R13_W3_VFS_FILL_COUNT_FIX */\n"
                "\tif (fill_blocks.count > (u64)INT_MAX)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tusr_fill_block_array = u64_to_user_ptr(fill_blocks.fill_blocks);",
            ),
            # 5.9 [P0] ioctl_permit_fill() fget returns NULL on error
            (
                "\tfile = fget(permit_fill.file_descriptor);\n"
                "\tif (IS_ERR(file))\n"
                "\t\treturn PTR_ERR(file);",
                "\tfile = fget(permit_fill.file_descriptor);\n"
                "\t/* COS17_R13_W3_VFS_PERMIT_FILL_FIX */\n"
                "\tif (!file)\n"
                "\t\treturn -EBADF;",
            ),
            # 5.10 [P0] final_file_delete() avoid dput(ERR_PTR)
            (
                "\tindex_file_dentry = incfs_lookup_dentry(mi->mi_index_dir, file_id_str);\n"
                "\tif (IS_ERR(index_file_dentry)) {\n"
                "\t\terror = PTR_ERR(index_file_dentry);\n"
                "\t\tgoto out;\n"
                "\t}",
                "\tindex_file_dentry = incfs_lookup_dentry(mi->mi_index_dir, file_id_str);\n"
                "\tif (IS_ERR(index_file_dentry)) {\n"
                "\t\t/* COS17_R13_W3_VFS_FINAL_DEL_FIX */\n"
                "\t\terror = PTR_ERR(index_file_dentry);\n"
                "\t\tindex_file_dentry = NULL;\n"
                "\t\tgoto out;\n"
                "\t}",
            ),
            # 5.11 [P0] dir_link() NULL backing dentry checks
            (
                "\tget_incfs_backing_path(old_dentry, &backing_old_path);\n"
                "\tget_incfs_backing_path(new_dentry, &backing_new_path);\n\n"
                "\tif (backing_new_path.dentry->d_parent == mi->mi_index_dir) {",
                "\tget_incfs_backing_path(old_dentry, &backing_old_path);\n"
                "\tget_incfs_backing_path(new_dentry, &backing_new_path);\n"
                "\t/* COS17_R13_W3_VFS_LINK_NULL_FIX */\n"
                "\tif (!backing_old_path.dentry || !backing_new_path.dentry) {\n"
                "\t\terror = -EBADF;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tif (backing_new_path.dentry->d_parent == mi->mi_index_dir) {",
            ),
            # 5.2 [P0] dir_rename() NULL checks & block all moves involving .index
            (
                "\tstruct mount_info *mi = get_mount_info(old_dir->i_sb);\n"
                "\tstruct dentry *backing_old_dentry;\n"
                "\tstruct dentry *backing_new_dentry;\n"
                "\tstruct dentry *backing_old_dir_dentry;\n"
                "\tstruct dentry *backing_new_dir_dentry;\n"
                "\tstruct inode *target_inode;\n"
                "\tstruct dentry *trap;\n"
                "\tint error = 0;\n\n"
                "\terror = mutex_lock_interruptible(&mi->mi_dir_struct_mutex);\n"
                "\tif (error)\n"
                "\t\treturn error;\n\n"
                "\tbacking_old_dentry = get_incfs_dentry(old_dentry)->backing_path.dentry;\n"
                "\tbacking_new_dentry = get_incfs_dentry(new_dentry)->backing_path.dentry;\n"
                "\tdget(backing_old_dentry);\n"
                "\tdget(backing_new_dentry);\n\n"
                "\tbacking_old_dir_dentry = dget_parent(backing_old_dentry);\n"
                "\tbacking_new_dir_dentry = dget_parent(backing_new_dentry);\n"
                "\ttarget_inode = d_inode(new_dentry);\n\n"
                "\tif (backing_old_dir_dentry == mi->mi_index_dir) {\n"
                "\t\t/* Direct moves from .index are not allowed. */\n"
                "\t\terror = -EBUSY;\n"
                "\t\tgoto out;\n"
                "\t}",
                "\tstruct mount_info *mi = get_mount_info(old_dir->i_sb);\n"
                "\tstruct dentry_info *di_old;\n"
                "\tstruct dentry_info *di_new;\n"
                "\tstruct dentry *backing_old_dentry;\n"
                "\tstruct dentry *backing_new_dentry;\n"
                "\tstruct dentry *backing_old_dir_dentry;\n"
                "\tstruct dentry *backing_new_dir_dentry;\n"
                "\tstruct inode *target_inode;\n"
                "\tstruct dentry *trap;\n"
                "\tint error = 0;\n\n"
                "\terror = mutex_lock_interruptible(&mi->mi_dir_struct_mutex);\n"
                "\tif (error)\n"
                "\t\treturn error;\n\n"
                "\t/* COS17_R13_W3_VFS_RENAME_FIX */\n"
                "\tdi_old = get_incfs_dentry(old_dentry);\n"
                "\tdi_new = get_incfs_dentry(new_dentry);\n"
                "\tif (!di_old || !di_new || !di_old->backing_path.dentry ||\n"
                "\t    !di_new->backing_path.dentry) {\n"
                "\t\terror = -EBADF;\n"
                "\t\tgoto unlock_dir_mutex;\n"
                "\t}\n\n"
                "\tbacking_old_dentry = di_old->backing_path.dentry;\n"
                "\tbacking_new_dentry = di_new->backing_path.dentry;\n"
                "\tdget(backing_old_dentry);\n"
                "\tdget(backing_new_dentry);\n\n"
                "\tbacking_old_dir_dentry = dget_parent(backing_old_dentry);\n"
                "\tbacking_new_dir_dentry = dget_parent(backing_new_dentry);\n"
                "\ttarget_inode = d_inode(new_dentry);\n\n"
                "\tif (backing_old_dir_dentry == mi->mi_index_dir ||\n"
                "\t    backing_new_dir_dentry == mi->mi_index_dir ||\n"
                "\t    backing_old_dentry == mi->mi_index_dir ||\n"
                "\t    backing_new_dentry == mi->mi_index_dir) {\n"
                "\t\t/* Moves involving .index are not allowed. */\n"
                "\t\terror = -EBUSY;\n"
                "\t\tgoto out;\n"
                "\t}",
            ),
            (
                "\tdput(backing_new_dentry);\n"
                "\tdput(backing_old_dentry);\n\n"
                "\tmutex_unlock(&mi->mi_dir_struct_mutex);",
                "\tdput(backing_new_dentry);\n"
                "\tdput(backing_old_dentry);\n\n"
                "unlock_dir_mutex:\n"
                "\tmutex_unlock(&mi->mi_dir_struct_mutex);",
            ),
            # 5.1 [P0] dentry_revalidate() LOOKUP_RCU check first
            (
                "static int dentry_revalidate(struct dentry *d, unsigned int flags)\n"
                "{\n"
                "\tstruct path backing_path = {};\n"
                "\tstruct inode_info *info = get_incfs_node(d_inode(d));\n"
                "\tstruct inode *binode = (info == NULL) ? NULL : info->n_backing_inode;\n"
                "\tstruct dentry *backing_dentry = NULL;\n"
                "\tint result = 0;\n\n"
                "\tif (flags & LOOKUP_RCU)\n"
                "\t\treturn -ECHILD;",
                "static int dentry_revalidate(struct dentry *d, unsigned int flags)\n"
                "{\n"
                "\tstruct path backing_path = {};\n"
                "\tstruct inode_info *info;\n"
                "\tstruct inode *binode;\n"
                "\tstruct dentry *backing_dentry = NULL;\n"
                "\tint result = 0;\n\n"
                "\tif (flags & LOOKUP_RCU)\n"
                "\t\treturn -ECHILD;\n\n"
                "\tinfo = get_incfs_node(d_inode(d));\n"
                "\tbinode = (info == NULL) ? NULL : info->n_backing_inode;",
            ),
            # 5.1 [P0] free_inode() container_of & evict_inode() truncate_inode_pages_final
            (
                "static void free_inode(struct inode *inode)\n"
                "{\n"
                "\tstruct inode_info *node = get_incfs_node(inode);\n\n"
                "\tkfree(node);\n"
                "}",
                "static void free_inode(struct inode *inode)\n"
                "{\n"
                "\tstruct inode_info *node = container_of(inode, struct inode_info,\n"
                "\t\t\t\t\t       n_vfs_inode);\n\n"
                "\tkfree(node);\n"
                "}",
            ),
            (
                "\ttruncate_inode_pages(&inode->i_data, 0);\n"
                "\tclear_inode(inode);",
                "\ttruncate_inode_pages_final(&inode->i_data);\n"
                "\tclear_inode(inode);",
            ),
            # 5.12 [P0] incfs_setattr() NULL backing_inode check
            (
                "\tbacking_inode = d_inode(backing_dentry);\n\n"
                "\t/* incfs files are readonly, but the backing files must be writeable */",
                "\tbacking_inode = d_inode(backing_dentry);\n"
                "\t/* COS17_R13_W3_VFS_XATTR_SETATTR_FIX */\n"
                "\tif (!backing_inode)\n"
                "\t\treturn -ENOENT;\n\n"
                "\t/* incfs files are readonly, but the backing files must be writeable */",
            ),
            # 5.12 [P0] incfs_getxattr() serialized + size==0 query + !value check
            (
                "static ssize_t incfs_getxattr(struct dentry *d, const char *name,\n"
                "\t\t\tvoid *value, size_t size)\n"
                "{\n"
                "\tstruct dentry_info *di = get_incfs_dentry(d);\n"
                "\tstruct mount_info *mi = get_mount_info(d->d_sb);\n"
                "\tchar *stored_value;\n"
                "\tsize_t stored_size;\n\n"
                "\tif (di && di->backing_path.dentry)\n"
                "\t\treturn vfs_getxattr(di->backing_path.dentry, name, value, size);\n\n"
                "\tif (strcmp(name, \"security.selinux\"))\n"
                "\t\treturn -ENODATA;\n\n"
                "\tif (!strcmp(d->d_iname, INCFS_PENDING_READS_FILENAME)) {\n"
                "\t\tstored_value = mi->pending_read_xattr;\n"
                "\t\tstored_size = mi->pending_read_xattr_size;\n"
                "\t} else if (!strcmp(d->d_iname, INCFS_LOG_FILENAME)) {\n"
                "\t\tstored_value = mi->log_xattr;\n"
                "\t\tstored_size = mi->log_xattr_size;\n"
                "\t} else {\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n\n"
                "\tif (!stored_value)\n"
                "\t\treturn -ENODATA;\n\n"
                "\tif (stored_size > size)\n"
                "\t\treturn -E2BIG;\n\n"
                "\tmemcpy(value, stored_value, stored_size);\n"
                "\treturn stored_size;\n\n"
                "}",
                "static ssize_t incfs_getxattr(struct dentry *d, const char *name,\n"
                "\t\t\tvoid *value, size_t size)\n"
                "{\n"
                "\tstruct dentry_info *di = get_incfs_dentry(d);\n"
                "\tstruct mount_info *mi = get_mount_info(d->d_sb);\n"
                "\tvoid **stored_value_p;\n"
                "\tsize_t *stored_size_p;\n"
                "\tssize_t ret;\n\n"
                "\tif (di && di->backing_path.dentry)\n"
                "\t\treturn vfs_getxattr(di->backing_path.dentry, name, value, size);\n\n"
                "\tif (strcmp(name, \"security.selinux\"))\n"
                "\t\treturn -ENODATA;\n\n"
                "\tif (!strcmp(d->d_iname, INCFS_PENDING_READS_FILENAME)) {\n"
                "\t\tstored_value_p = &mi->pending_read_xattr;\n"
                "\t\tstored_size_p = &mi->pending_read_xattr_size;\n"
                "\t} else if (!strcmp(d->d_iname, INCFS_LOG_FILENAME)) {\n"
                "\t\tstored_value_p = &mi->log_xattr;\n"
                "\t\tstored_size_p = &mi->log_xattr_size;\n"
                "\t} else {\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n\n"
                "\tspin_lock(&mi->mi_xattr_lock);\n"
                "\tif (!*stored_value_p) {\n"
                "\t\tret = -ENODATA;\n"
                "\t} else if (size == 0) {\n"
                "\t\tret = *stored_size_p;\n"
                "\t} else if (*stored_size_p > size) {\n"
                "\t\tret = -E2BIG;\n"
                "\t} else if (!value) {\n"
                "\t\tret = -EFAULT;\n"
                "\t} else {\n"
                "\t\tmemcpy(value, *stored_value_p, *stored_size_p);\n"
                "\t\tret = *stored_size_p;\n"
                "\t}\n"
                "\tspin_unlock(&mi->mi_xattr_lock);\n"
                "\treturn ret;\n"
                "}",
            ),
            # 5.12 [P0] incfs_setxattr() kmemdup outside lock, swap under lock, kfree outside
            (
                "static ssize_t incfs_setxattr(struct dentry *d, const char *name,\n"
                "\t\t\tconst void *value, size_t size, int flags)\n"
                "{\n"
                "\tstruct dentry_info *di = get_incfs_dentry(d);\n"
                "\tstruct mount_info *mi = get_mount_info(d->d_sb);\n"
                "\tvoid **stored_value;\n"
                "\tsize_t *stored_size;\n\n"
                "\tif (di && di->backing_path.dentry)\n"
                "\t\treturn vfs_setxattr(di->backing_path.dentry, name, value, size,\n"
                "\t\t\t\t    flags);\n\n"
                "\tif (strcmp(name, \"security.selinux\"))\n"
                "\t\treturn -ENODATA;\n\n"
                "\tif (size > INCFS_MAX_FILE_ATTR_SIZE)\n"
                "\t\treturn -E2BIG;\n\n"
                "\tif (!strcmp(d->d_iname, INCFS_PENDING_READS_FILENAME)) {\n"
                "\t\tstored_value = &mi->pending_read_xattr;\n"
                "\t\tstored_size = &mi->pending_read_xattr_size;\n"
                "\t} else if (!strcmp(d->d_iname, INCFS_LOG_FILENAME)) {\n"
                "\t\tstored_value = &mi->log_xattr;\n"
                "\t\tstored_size = &mi->log_xattr_size;\n"
                "\t} else {\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n\n"
                "\tkfree (*stored_value);\n"
                "\t*stored_value = kzalloc(size, GFP_NOFS);\n"
                "\tif (!*stored_value)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tmemcpy(*stored_value, value, size);\n"
                "\t*stored_size = size;\n"
                "\treturn 0;\n"
                "}",
                "static ssize_t incfs_setxattr(struct dentry *d, const char *name,\n"
                "\t\t\tconst void *value, size_t size, int flags)\n"
                "{\n"
                "\tstruct dentry_info *di = get_incfs_dentry(d);\n"
                "\tstruct mount_info *mi = get_mount_info(d->d_sb);\n"
                "\tvoid **stored_value;\n"
                "\tsize_t *stored_size;\n"
                "\tvoid *new_value;\n"
                "\tvoid *old_value;\n\n"
                "\tif (di && di->backing_path.dentry)\n"
                "\t\treturn vfs_setxattr(di->backing_path.dentry, name, value, size,\n"
                "\t\t\t\t    flags);\n\n"
                "\tif (strcmp(name, \"security.selinux\"))\n"
                "\t\treturn -ENODATA;\n\n"
                "\tif (size > INCFS_MAX_FILE_ATTR_SIZE)\n"
                "\t\treturn -E2BIG;\n\n"
                "\tif (size && !value)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (!strcmp(d->d_iname, INCFS_PENDING_READS_FILENAME)) {\n"
                "\t\tstored_value = &mi->pending_read_xattr;\n"
                "\t\tstored_size = &mi->pending_read_xattr_size;\n"
                "\t} else if (!strcmp(d->d_iname, INCFS_LOG_FILENAME)) {\n"
                "\t\tstored_value = &mi->log_xattr;\n"
                "\t\tstored_size = &mi->log_xattr_size;\n"
                "\t} else {\n"
                "\t\treturn -ENODATA;\n"
                "\t}\n\n"
                "\tif (size) {\n"
                "\t\tnew_value = kmemdup(value, size, GFP_NOFS);\n"
                "\t\tif (!new_value)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t} else {\n"
                "\t\tnew_value = NULL;\n"
                "\t}\n\n"
                "\tspin_lock(&mi->mi_xattr_lock);\n"
                "\told_value = *stored_value;\n"
                "\t*stored_value = new_value;\n"
                "\t*stored_size = size;\n"
                "\tspin_unlock(&mi->mi_xattr_lock);\n\n"
                "\tkfree(old_value);\n"
                "\treturn 0;\n"
                "}",
            ),
            # 5.13 [P0] incfs_mount_fs() return -ENOENT and put path on NULL/negative dentry
            (
                "\terror = kern_path(dev_name, LOOKUP_FOLLOW | LOOKUP_DIRECTORY,\n"
                "\t\t\t&backing_dir_path);\n"
                "\tif (error || backing_dir_path.dentry == NULL ||\n"
                "\t\t!d_really_is_positive(backing_dir_path.dentry)) {\n"
                '\t\tpr_err("incfs: Error accessing: %s.\\n",\n'
                "\t\t\tdev_name);\n"
                "\t\tgoto err_deactivate;\n"
                "\t}",
                "\terror = kern_path(dev_name, LOOKUP_FOLLOW | LOOKUP_DIRECTORY,\n"
                "\t\t\t&backing_dir_path);\n"
                "\t/* COS17_R13_W3_VFS_MOUNT_KILL_FIX */\n"
                "\tif (error) {\n"
                '\t\tpr_err("incfs: Error accessing: %s.\\n", dev_name);\n'
                "\t\tgoto err_deactivate;\n"
                "\t}\n"
                "\tif (backing_dir_path.dentry == NULL ||\n"
                "\t\t!d_really_is_positive(backing_dir_path.dentry)) {\n"
                '\t\tpr_err("incfs: Error accessing: %s.\\n", dev_name);\n'
                "\t\terror = -ENOENT;\n"
                "\t\tgoto err_put_path;\n"
                "\t}",
            ),
            # 5.13 [P0] incfs_kill_sb() lock parent inode and verify parent around vfs_rmdir
            (
                "void incfs_kill_sb(struct super_block *sb)\n"
                "{\n"
                "\tstruct mount_info *mi = sb->s_fs_info;\n"
                "\tstruct inode *dinode = NULL;\n\n"
                '\tpr_debug("incfs: unmount\\n");\n\n'
                "\t/*\n"
                "\t * We must kill the super before freeing mi, since killing the super\n"
                "\t * triggers inode eviction, which triggers the final update of the\n"
                "\t * backing file, which uses certain information for mi\n"
                "\t */\n"
                "\tkill_anon_super(sb);\n\n"
                "\tif (mi) {\n"
                "\t\tif (mi->mi_backing_dir_path.dentry)\n"
                "\t\t\tdinode = d_inode(mi->mi_backing_dir_path.dentry);\n\n"
                "\t\tif (dinode) {\n"
                "\t\t\tif (mi->mi_index_dir && mi->mi_index_free)\n"
                "\t\t\t\tvfs_rmdir(dinode, mi->mi_index_dir);\n"
                "\t\t}\n"
                "\t\tincfs_free_mount_info(mi);\n"
                "\t\tsb->s_fs_info = NULL;\n"
                "\t}\n"
                "}",
                "void incfs_kill_sb(struct super_block *sb)\n"
                "{\n"
                "\tstruct mount_info *mi = sb->s_fs_info;\n\n"
                '\tpr_debug("incfs: unmount\\n");\n\n'
                "\t/*\n"
                "\t * We must kill the super before freeing mi, since killing the super\n"
                "\t * triggers inode eviction, which triggers the final update of the\n"
                "\t * backing file, which uses certain information for mi\n"
                "\t */\n"
                "\tkill_anon_super(sb);\n\n"
                "\tif (mi) {\n"
                "\t\tif (mi->mi_index_dir && mi->mi_index_free &&\n"
                "\t\t    mi->mi_backing_dir_path.dentry) {\n"
                "\t\t\tstruct dentry *parent = dget_parent(mi->mi_index_dir);\n"
                "\t\t\tstruct inode *pinode = d_inode(parent);\n\n"
                "\t\t\tif (parent == mi->mi_backing_dir_path.dentry &&\n"
                "\t\t\t    pinode) {\n"
                "\t\t\t\tinode_lock_nested(pinode, I_MUTEX_PARENT);\n"
                "\t\t\t\tif (mi->mi_index_dir->d_parent == parent)\n"
                "\t\t\t\t\tvfs_rmdir(pinode, mi->mi_index_dir);\n"
                "\t\t\t\tinode_unlock(pinode);\n"
                "\t\t\t}\n"
                "\t\t\tdput(parent);\n"
                "\t\t}\n"
                "\t\tincfs_free_mount_info(mi);\n"
                "\t\tsb->s_fs_info = NULL;\n"
                "\t}\n"
                "}",
            ),
        ],
    )
