"""Per-folder kernel audit patches for drivers/bus."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/bus."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bus/mhi/core/mhi_boot.c",
        "/* COS17_MHI_BHI_BUF_LEAK_FIX */",
        "mhi_boot.c free img_info->mhi_buf in error_alloc_segment cleanup path",
        [
            (
                "error_alloc_segment:\n"
                "\tfor (--i, --mhi_buf; i >= 0; i--, mhi_buf--)\n"
                "\t\tmhi_free_contig_coherent(mhi_cntrl, mhi_buf->len, mhi_buf->buf,\n"
                "\t\t\t\t  mhi_buf->dma_addr);\n"
                "\n"
                "error_alloc_mhi_buf:\n"
                "\tkfree(img_info);\n",
                "error_alloc_segment:\n"
                "\tfor (--i, --mhi_buf; i >= 0; i--, mhi_buf--)\n"
                "\t\tmhi_free_contig_coherent(mhi_cntrl, mhi_buf->len, mhi_buf->buf,\n"
                "\t\t\t\t  mhi_buf->dma_addr);\n"
                "\tkfree(img_info->mhi_buf); /* COS17_MHI_BHI_BUF_LEAK_FIX */\n"
                "\n"
                "error_alloc_mhi_buf:\n"
                "\tkfree(img_info);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bus/mhi/core/mhi_init.c",
        "/* COS17_MHI_INIT_DT_REFCOUNT_FIX */",
        "mhi_init.c balance borrowed DT node and child refcounts in of_parse_ev_cfg and of_parse_ch_cfg",
        [
            (
                "\tof_node = of_find_node_by_name(of_node, \"mhi_events\");\n"
                "\tif (!of_node) {\n",
                "\tof_node = of_find_node_by_name(of_node_get(of_node), \"mhi_events\"); /* COS17_MHI_INIT_DT_REFCOUNT_FIX */\n"
                "\tif (!of_node) {\n",
            ),
            (
                "error_ev_cfg:\n"
                "\tkfree(mhi_cntrl->mhi_event);\n",
                "error_ev_cfg:\n"
                "\tof_node_put(child);\n"
                "\tkfree(mhi_cntrl->mhi_event);\n",
            ),
            (
                "\tret = of_property_read_u32(of_node, \"mhi,max-channels\",\n"
                "\t\t\t\t   &mhi_cntrl->max_chan);\n"
                "\tif (ret)\n"
                "\t\tgoto err_put;\n"
                "\n"
                "\tof_node = of_find_node_by_name(of_node, \"mhi_channels\");\n",
                "\tret = of_property_read_u32(of_node, \"mhi,max-channels\",\n"
                "\t\t\t\t   &mhi_cntrl->max_chan);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tof_node = of_find_node_by_name(of_node_get(of_node), \"mhi_channels\");\n",
            ),
            (
                "error_chan_cfg:\n"
                "\tvfree(mhi_cntrl->mhi_chan);\n",
                "error_chan_cfg:\n"
                "\tof_node_put(child);\n"
                "\tvfree(mhi_cntrl->mhi_chan);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/bus/mhi/core/mhi_main.c",
        "/* COS17_MHI_MAIN_DT_REFCOUNT_FIX */",
        "mhi_main.c balance mhi_cntrl->of_node and controller DT refcounts in mhi_assign_of_node",
        [
            (
                "\tcontroller = of_find_node_by_name(mhi_cntrl->of_node, \"mhi_devices\");\n"
                "\tif (!controller)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor_each_available_child_of_node(controller, node) {\n"
                "\t\tret = of_property_read_string(node, \"mhi,chan\", &dt_name);\n"
                "\t\tif (ret)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (!strcmp(mhi_dev->chan_name, dt_name)) {\n"
                "\t\t\tmhi_dev->dev.of_node = node;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "}\n",
                "\tcontroller = of_find_node_by_name(of_node_get(mhi_cntrl->of_node),\n"
                "\t\t\t\t\t   \"mhi_devices\"); /* COS17_MHI_MAIN_DT_REFCOUNT_FIX */\n"
                "\tif (!controller)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor_each_available_child_of_node(controller, node) {\n"
                "\t\tret = of_property_read_string(node, \"mhi,chan\", &dt_name);\n"
                "\t\tif (ret)\n"
                "\t\t\tcontinue;\n"
                "\t\tif (!strcmp(mhi_dev->chan_name, dt_name)) {\n"
                "\t\t\tmhi_dev->dev.of_node = node;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tof_node_put(controller);\n"
                "}\n",
            ),
        ],
    )
