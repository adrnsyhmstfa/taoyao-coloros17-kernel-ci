"""Per-folder kernel audit patches for drivers/iommu."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/iommu."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/arm-smmu.c",
        "/* COS17_ARM_SMMU_DT_FMT_FIX */",
        "arm-smmu.c fix get_range_prop format crash and DT node refcount leaks across iommu helpers",
        [
            (
                '\tnp = of_parse_phandle(dev->of_node, "qcom,iommu-group", 0);\n'
                "\tif (!np)\n"
                "\t\tnp = dev->of_node;\n"
                "\n"
                "\tranges = of_get_property(np, prop, &len);\n"
                "\n"
                "\tif (!ranges)\n"
                "\t\treturn -ENOENT;\n"
                "\n"
                "\tlen /= sizeof(u32);\n"
                "\tnaddr = of_n_addr_cells(np);\n"
                "\tnsize = of_n_size_cells(np);\n"
                "\tif (len < naddr + nsize) {\n"
                '\t\tdev_err(dev, "Invalid length for %s, expected %d cells\\n",\n'
                "\t\t\tprop, naddr + nsize);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (naddr == 0 || nsize == 0) {\n"
                '\t\tdev_err(dev, "Invalid #address-cells %d or #size-cells %d for %s\\n",\n'
                "\t\t\tprop, naddr, nsize);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tbase = of_read_number(ranges, naddr);\n"
                "\tsize = of_read_number(ranges + naddr, nsize);\n"
                "\tend = base + size - 1;\n"
                "\n"
                "\t*ret_base = base;\n"
                "\t*ret_end = end;\n"
                "\treturn 0;\n",
                '\tnp = of_parse_phandle(dev->of_node, "qcom,iommu-group", 0);\n'
                "\tif (!np) /* COS17_ARM_SMMU_DT_FMT_FIX */\n"
                "\t\tnp = of_node_get(dev->of_node);\n"
                "\n"
                "\tranges = of_get_property(np, prop, &len);\n"
                "\n"
                "\tif (!ranges) {\n"
                "\t\tof_node_put(np);\n"
                "\t\treturn -ENOENT;\n"
                "\t}\n"
                "\n"
                "\tlen /= sizeof(u32);\n"
                "\tnaddr = of_n_addr_cells(np);\n"
                "\tnsize = of_n_size_cells(np);\n"
                "\tif (len < naddr + nsize) {\n"
                '\t\tdev_err(dev, "Invalid length for %s, expected %d cells\\n",\n'
                "\t\t\tprop, naddr + nsize);\n"
                "\t\tof_node_put(np);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tif (naddr == 0 || nsize == 0) {\n"
                '\t\tdev_err(dev, "Invalid #address-cells %d or #size-cells %d for %s\\n",\n'
                "\t\t\tnaddr, nsize, prop);\n"
                "\t\tof_node_put(np);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tbase = of_read_number(ranges, naddr);\n"
                "\tsize = of_read_number(ranges + naddr, nsize);\n"
                "\tend = base + size - 1;\n"
                "\n"
                "\t*ret_base = base;\n"
                "\t*ret_end = end;\n"
                "\tof_node_put(np);\n"
                "\treturn 0;\n",
            ),
            (
                '\tnp = of_parse_phandle(dev->of_node, "qcom,iommu-group", 0);\n'
                "\treturn np ? np : dev->of_node;\n",
                '\tnp = of_parse_phandle(dev->of_node, "qcom,iommu-group", 0);\n'
                "\treturn np ? np : of_node_get(dev->of_node);\n",
            ),
            (
                '\tif (of_property_read_bool(np, "qcom,iommu-earlymap"))\n'
                "\t\t__arm_smmu_domain_set_attr(domain,\n"
                "\t\t\tDOMAIN_ATTR_EARLY_MAP, &attr);\n"
                "\treturn 0;\n",
                '\tif (of_property_read_bool(np, "qcom,iommu-earlymap"))\n'
                "\t\t__arm_smmu_domain_set_attr(domain,\n"
                "\t\t\tDOMAIN_ATTR_EARLY_MAP, &attr);\n"
                "\tof_node_put(np);\n"
                "\treturn 0;\n",
            ),
            (
                '\tnp = of_parse_phandle(dev->of_node, "qcom,iommu-group", 0);\n'
                "\tif (np != data->np) {\n"
                "\t\tiommu_group_put(group);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\tdata->group = group;\n",
                '\tnp = of_parse_phandle(dev->of_node, "qcom,iommu-group", 0);\n'
                "\tif (np != data->np) {\n"
                "\t\tof_node_put(np);\n"
                "\t\tiommu_group_put(group);\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\tof_node_put(np);\n"
                "\n"
                "\tdata->group = group;\n",
            ),
            (
                "\tret = bus_for_each_dev(&platform_bus_type, NULL, &data,\n"
                "\t\t\t\t__bus_lookup_iommu_group);\n"
                "\tif (ret > 0)\n"
                "\t\treturn data.group;\n"
                "\n"
                "#ifdef CONFIG_PCI\n"
                "\tret = bus_for_each_dev(&pci_bus_type, NULL, &data,\n"
                "\t\t\t\t__bus_lookup_iommu_group);\n"
                "\tif (ret > 0)\n"
                "\t\treturn data.group;\n"
                "#endif\n"
                "\n"
                "\tgroup = generic_device_group(dev);\n",
                "\tret = bus_for_each_dev(&platform_bus_type, NULL, &data,\n"
                "\t\t\t\t__bus_lookup_iommu_group);\n"
                "\tif (ret > 0) {\n"
                "\t\tof_node_put(data.np);\n"
                "\t\treturn data.group;\n"
                "\t}\n"
                "\n"
                "#ifdef CONFIG_PCI\n"
                "\tret = bus_for_each_dev(&pci_bus_type, NULL, &data,\n"
                "\t\t\t\t__bus_lookup_iommu_group);\n"
                "\tif (ret > 0) {\n"
                "\t\tof_node_put(data.np);\n"
                "\t\treturn data.group;\n"
                "\t}\n"
                "#endif\n"
                "\n"
                "\tof_node_put(data.np);\n"
                "\tgroup = generic_device_group(dev);\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/iommu/iommu.c",
        "/* COS17_IOMMU_RESV_SCNPRINTF_FIX */",
        "iommu.c use scnprintf in iommu_group_show_resv_regions to prevent PAGE_SIZE overflow",
        [
            (
                "\tlist_for_each_entry_safe(region, next, &group_resv_regions, list) {\n"
                '\t\tstr += sprintf(str, "0x%016llx 0x%016llx %s\\n",\n'
                "\t\t\t       (long long int)region->start,\n"
                "\t\t\t       (long long int)(region->start +\n"
                "\t\t\t\t\t\tregion->length - 1),\n"
                "\t\t\t       iommu_group_resv_type_string[region->type]);\n"
                "\t\tkfree(region);\n"
                "\t}\n",
                "\tlist_for_each_entry_safe(region, next, &group_resv_regions, list) {\n"
                "\t\tstr += scnprintf(str, PAGE_SIZE - (str - buf), /* COS17_IOMMU_RESV_SCNPRINTF_FIX */\n"
                '\t\t\t\t "0x%016llx 0x%016llx %s\\n",\n'
                "\t\t\t\t (long long int)region->start,\n"
                "\t\t\t\t (long long int)(region->start +\n"
                "\t\t\t\t\t\t  region->length - 1),\n"
                "\t\t\t\t iommu_group_resv_type_string[region->type]);\n"
                "\t\tkfree(region);\n"
                "\t}\n",
            ),
        ],
    )
