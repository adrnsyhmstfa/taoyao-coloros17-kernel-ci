"""Per-folder kernel audit patches for drivers/staging/android."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/staging/android."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/staging/android/ion/heaps/ion_cma_heap.c",
        "/* COS17_ION_CMA_DT_REFCOUNT_FIX */",
        "ion_cma_heap.c release mem_region DT refcount in ion_cma_has_kernel_mapping",
        [
            (
                "static bool ion_cma_has_kernel_mapping(struct ion_cma_heap *cma_heap)\n"
                "{\n"
                "\tstruct device *dev = cma_heap->heap.dev;\n"
                "\tstruct device_node *mem_region;\n"
                "\n"
                "\tmem_region = of_parse_phandle(dev->of_node, \"memory-region\", 0);\n"
                "\tif (!mem_region)\n"
                "\t\treturn false;\n"
                "\n"
                "\treturn !of_property_read_bool(mem_region, \"no-map\");\n"
                "}\n",
                "static bool ion_cma_has_kernel_mapping(struct ion_cma_heap *cma_heap)\n"
                "{\n"
                "\tstruct device *dev = cma_heap->heap.dev;\n"
                "\tstruct device_node *mem_region;\n"
                "\tbool has_no_map;\n"
                "\n"
                "\tmem_region = of_parse_phandle(dev->of_node, \"memory-region\", 0);\n"
                "\tif (!mem_region)\n"
                "\t\treturn false;\n"
                "\n"
                "\thas_no_map = of_property_read_bool(mem_region, \"no-map\");\n"
                "\tof_node_put(mem_region); /* COS17_ION_CMA_DT_REFCOUNT_FIX */\n"
                "\treturn !has_no_map;\n"
                "}\n",
            ),
        ],
    )
