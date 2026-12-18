"""Per-folder kernel audit patches for drivers/gpu/drm."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/gpu/drm."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/drm/drm_sysfs.c",
        "/* COS17_DRM_SYSFS_SCNPRINTF_FIX */",
        "drm_sysfs.c use scnprintf in modes_show to prevent sysfs PAGE_SIZE overflow",
        [
            (
                "\tlist_for_each_entry(mode, &connector->modes, head) {\n"
                '\t\twritten += snprintf(buf + written, PAGE_SIZE - written, "%s\\n",\n'
                "\t\t\t\t    mode->name);\n"
                "\t}\n",
                "\tlist_for_each_entry(mode, &connector->modes, head) {\n"
                '\t\twritten += scnprintf(buf + written, PAGE_SIZE - written, "%s\\n", /* COS17_DRM_SYSFS_SCNPRINTF_FIX */\n'
                "\t\t\t\t     mode->name);\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/drm/ttm/ttm_page_alloc_dma.c",
        "/* COS17_TTM_POOL_NAME_SCNPRINTF_FIX */",
        "ttm_page_alloc_dma.c use scnprintf in ttm_dma_pool_init to prevent pool->name OOB NUL write",
        [
            (
                "\t\tif (type & t[i]) {\n"
                "\t\t\tp += snprintf(p, sizeof(pool->name) - (p - pool->name),\n"
                '\t\t\t\t      "%s", n[i]);\n'
                "\t\t}\n",
                "\t\tif (type & t[i]) {\n"
                "\t\t\tp += scnprintf(p, sizeof(pool->name) - (p - pool->name), /* COS17_TTM_POOL_NAME_SCNPRINTF_FIX */\n"
                '\t\t\t\t       "%s", n[i]);\n'
                "\t\t}\n",
            ),
        ],
    )
