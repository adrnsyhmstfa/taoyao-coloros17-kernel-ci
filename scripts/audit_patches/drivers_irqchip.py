"""Per-folder kernel audit patches for drivers/irqchip."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/irqchip."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/irqchip/irq-gic-v3.c",
        "/* COS17_GIC_V3_DT_REFCOUNT_FIX */",
        "irq-gic-v3.c release of_find_node_by_phandle refcount in partition_domain_translate",
        [
            (
                "\tret = partition_translate_id(gic_data.ppi_descs[fwspec->param[1]],\n"
                "\t\t\t\t     of_node_to_fwnode(np));\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n",
                "\tret = partition_translate_id(gic_data.ppi_descs[fwspec->param[1]],\n"
                "\t\t\t\t     of_node_to_fwnode(np));\n"
                "\tof_node_put(np); /* COS17_GIC_V3_DT_REFCOUNT_FIX */\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n",
            ),
        ],
    )
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/irqchip/irq-gic-v3-its.c",
        "/* COS17_GIC_V3_ITS_LPI_LEAK_FIX */",
        "irq-gic-v3-its.c free LPI range on OOM in its_lpi_alloc and its_create_device",
        [
            (
                "\tbitmap = kcalloc(BITS_TO_LONGS(nr_irqs), sizeof (long), GFP_ATOMIC);\n"
                "\tif (!bitmap)\n"
                "\t\tgoto out;\n",
                "\tbitmap = kcalloc(BITS_TO_LONGS(nr_irqs), sizeof (long), GFP_ATOMIC);\n"
                "\tif (!bitmap) {\n"
                "\t\tfree_lpi_range(*base, nr_irqs); /* COS17_GIC_V3_ITS_LPI_LEAK_FIX */\n"
                "\t\tgoto out;\n"
                "\t}\n",
            ),
            (
                "\tif (!dev || !itt ||  !col_map || (!lpi_map && alloc_lpis)) {\n"
                "\t\tkfree(dev);\n"
                "\t\tkfree(itt);\n"
                "\t\tkfree(lpi_map);\n"
                "\t\tkfree(col_map);\n"
                "\t\treturn NULL;\n"
                "\t}\n",
                "\tif (!dev || !itt ||  !col_map || (!lpi_map && alloc_lpis)) {\n"
                "\t\tkfree(dev);\n"
                "\t\tkfree(itt);\n"
                "\t\tif (lpi_map)\n"
                "\t\t\tits_lpi_free(lpi_map, lpi_base, nr_lpis);\n"
                "\t\tkfree(col_map);\n"
                "\t\treturn NULL;\n"
                "\t}\n",
            ),
        ],
    )
