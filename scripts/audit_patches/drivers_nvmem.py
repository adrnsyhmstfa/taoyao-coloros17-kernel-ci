"""Per-folder kernel audit patches for drivers/nvmem."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/nvmem."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/nvmem/core.c",
        "/* COS17_NVMEM_OF_PUT_FIX */",
        "core.c release nvmem_np DT refcount in of_nvmem_device_get",
        [
            (
                "struct nvmem_device *of_nvmem_device_get(struct device_node *np, const char *id)\n"
                "{\n"
                "\n"
                "\tstruct device_node *nvmem_np;\n"
                "\tint index = 0;\n"
                "\n"
                "\tif (id)\n"
                "\t\tindex = of_property_match_string(np, \"nvmem-names\", id);\n"
                "\n"
                "\tnvmem_np = of_parse_phandle(np, \"nvmem\", index);\n"
                "\tif (!nvmem_np)\n"
                "\t\treturn ERR_PTR(-ENOENT);\n"
                "\n"
                "\treturn __nvmem_device_get(nvmem_np, NULL);\n"
                "}\n",
                "struct nvmem_device *of_nvmem_device_get(struct device_node *np, const char *id)\n"
                "{\n"
                "\n"
                "\tstruct device_node *nvmem_np;\n"
                "\tstruct nvmem_device *nvmem;\n"
                "\tint index = 0;\n"
                "\n"
                "\tif (id)\n"
                "\t\tindex = of_property_match_string(np, \"nvmem-names\", id);\n"
                "\n"
                "\tnvmem_np = of_parse_phandle(np, \"nvmem\", index);\n"
                "\tif (!nvmem_np)\n"
                "\t\treturn ERR_PTR(-ENOENT);\n"
                "\n"
                "\tnvmem = __nvmem_device_get(nvmem_np, NULL);\n"
                "\tof_node_put(nvmem_np); /* COS17_NVMEM_OF_PUT_FIX */\n"
                "\treturn nvmem;\n"
                "}\n",
            ),
        ],
    )
