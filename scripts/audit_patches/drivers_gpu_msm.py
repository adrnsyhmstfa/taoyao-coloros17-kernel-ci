"""Per-folder kernel audit patches for drivers/gpu/msm."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/gpu/msm."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/adreno.c",
        "/* COS17_ADRENO_DT_REFCOUNT_FIX */",
        "adreno.c fix DT node refcount leaks and of_node_get/put balance across pwrlevel and GMU helpers",
        [
            (
                '\tnode = of_find_node_by_name(parent, "qcom,gpu-pwrlevel-bins");\n'
                "\tif (node == NULL)\n"
                "\t\treturn adreno_of_get_legacy_pwrlevels(adreno_dev, parent);\n"
                "\n"
                "\tfor_each_child_of_node(node, child) {\n"
                "\n"
                '\t\tif (of_property_read_u32(child, "qcom,speed-bin", &bin))\n'
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (bin == device->speed_bin) {\n"
                "\t\t\tint ret;\n"
                "\n"
                "\t\t\tret = adreno_of_parse_pwrlevels(adreno_dev, child);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tof_node_put(child);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tadreno_of_get_initial_pwrlevel(&device->pwrctrl, child);\n"
                "\n"
                "\t\t\t/*\n"
                "\t\t\t * Check for global throttle-pwrlevel first and override\n"
                "\t\t\t * with speedbin specific one if found.\n"
                "\t\t\t */\n"
                "\t\t\tadreno_of_get_limits(adreno_dev, parent);\n"
                "\t\t\tadreno_of_get_limits(adreno_dev, child);\n"
                "\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tdev_err(&device->pdev->dev,\n"
                '\t\t"GPU speed_bin:%d mismatch for efused bin:%d\\n",\n'
                "\t\tdevice->speed_bin, bin);\n"
                "\treturn -ENODEV;\n",
                '\tnode = of_find_node_by_name(of_node_get(parent), /* COS17_ADRENO_DT_REFCOUNT_FIX */\n'
                '\t\t\t\t    "qcom,gpu-pwrlevel-bins");\n'
                "\tif (node == NULL)\n"
                "\t\treturn adreno_of_get_legacy_pwrlevels(adreno_dev, parent);\n"
                "\n"
                "\tfor_each_child_of_node(node, child) {\n"
                "\n"
                '\t\tif (of_property_read_u32(child, "qcom,speed-bin", &bin))\n'
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (bin == device->speed_bin) {\n"
                "\t\t\tint ret;\n"
                "\n"
                "\t\t\tret = adreno_of_parse_pwrlevels(adreno_dev, child);\n"
                "\t\t\tif (ret) {\n"
                "\t\t\t\tof_node_put(child);\n"
                "\t\t\t\tof_node_put(node);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tadreno_of_get_initial_pwrlevel(&device->pwrctrl, child);\n"
                "\n"
                "\t\t\t/*\n"
                "\t\t\t * Check for global throttle-pwrlevel first and override\n"
                "\t\t\t * with speedbin specific one if found.\n"
                "\t\t\t */\n"
                "\t\t\tadreno_of_get_limits(adreno_dev, parent);\n"
                "\t\t\tadreno_of_get_limits(adreno_dev, child);\n"
                "\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tof_node_put(node);\n"
                "\tdev_err(&device->pdev->dev,\n"
                '\t\t"GPU speed_bin:%d mismatch for efused bin:%d\\n",\n'
                "\t\tdevice->speed_bin, bin);\n"
                "\treturn -ENODEV;\n",
            ),
            (
                '\tpwrlevel_node = of_find_node_by_name(node, "qcom,l3-pwrlevels");\n'
                "\n"
                "\tif (pwrlevel_node == NULL)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor_each_available_child_of_node(pwrlevel_node, child) {\n"
                "\t\tunsigned int index;\n"
                "\n"
                '\t\tif (of_property_read_u32(child, "reg", &index))\n'
                "\t\t\treturn;\n"
                "\t\tif (index >= MAX_L3_LEVELS)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (index >= device->num_l3_pwrlevels)\n"
                "\t\t\tdevice->num_l3_pwrlevels = index + 1;\n"
                "\n"
                '\t\tof_property_read_u32(child, "qcom,l3-freq",\n'
                "\t\t\t\t&device->l3_freq[index]);\n"
                "\t}\n"
                "\n"
                '\tdevice->l3_icc = of_icc_get(&device->pdev->dev, "l3_path");\n',
                "\tpwrlevel_node = of_find_node_by_name(of_node_get(node),\n"
                '\t\t\t\t\t     "qcom,l3-pwrlevels");\n'
                "\n"
                "\tif (pwrlevel_node == NULL)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor_each_available_child_of_node(pwrlevel_node, child) {\n"
                "\t\tunsigned int index;\n"
                "\n"
                '\t\tif (of_property_read_u32(child, "reg", &index)) {\n'
                "\t\t\tof_node_put(child);\n"
                "\t\t\tof_node_put(pwrlevel_node);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tif (index >= MAX_L3_LEVELS)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tif (index >= device->num_l3_pwrlevels)\n"
                "\t\t\tdevice->num_l3_pwrlevels = index + 1;\n"
                "\n"
                '\t\tof_property_read_u32(child, "qcom,l3-freq",\n'
                "\t\t\t\t&device->l3_freq[index]);\n"
                "\t}\n"
                "\tof_node_put(pwrlevel_node);\n"
                "\n"
                '\tdevice->l3_icc = of_icc_get(&device->pdev->dev, "l3_path");\n',
            ),
            (
                "static const struct of_device_id adreno_gmu_match[] = {\n"
                '\t{ .compatible = "qcom,gpu-gmu" },\n'
                '\t{ .compatible = "qcom,gpu-rgmu" },\n'
                "\t{},\n"
                "};\n",
                "static const struct of_device_id adreno_gmu_match[] = {\n"
                '\t{ .compatible = "qcom,gpu-gmu" },\n'
                '\t{ .compatible = "qcom,gpu-rgmu" },\n'
                "\t{},\n"
                "};\n"
                "\n"
                "static bool adreno_has_gmu_node(struct device_node *from)\n"
                "{\n"
                "\tstruct device_node *node;\n"
                "\n"
                "\tnode = of_find_matching_node(of_node_get(from), adreno_gmu_match);\n"
                "\tif (!node)\n"
                "\t\treturn false;\n"
                "\tof_node_put(node);\n"
                "\treturn true;\n"
                "}\n",
            ),
            (
                "\tif (of_find_matching_node(dev->of_node, adreno_gmu_match)) {\n"
                "\t\tstatus = component_bind_all(dev, NULL);",
                "\tif (adreno_has_gmu_node(dev->of_node)) {\n"
                "\t\tstatus = component_bind_all(dev, NULL);",
            ),
            (
                "err:\n"
                "\tdevice->pdev = NULL;\n"
                "\n"
                "\tif (of_find_matching_node(dev->of_node, adreno_gmu_match))\n"
                "\t\tcomponent_unbind_all(dev, NULL);",
                "err:\n"
                "\tdevice->pdev = NULL;\n"
                "\n"
                "\tif (adreno_has_gmu_node(dev->of_node))\n"
                "\t\tcomponent_unbind_all(dev, NULL);",
            ),
            (
                "\tkgsl_device_platform_remove(device);\n"
                "\n"
                "\tif (of_find_matching_node(dev->of_node, adreno_gmu_match))\n"
                "\t\tcomponent_unbind_all(dev, NULL);",
                "\tkgsl_device_platform_remove(device);\n"
                "\n"
                "\tif (adreno_has_gmu_node(dev->of_node))\n"
                "\t\tcomponent_unbind_all(dev, NULL);",
            ),
            (
                "static int adreno_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tif (of_find_matching_node(NULL, adreno_gmu_match))\n"
                "\t\tcomponent_master_del(&pdev->dev, &adreno_ops);",
                "static int adreno_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tif (adreno_has_gmu_node(NULL))\n"
                "\t\tcomponent_master_del(&pdev->dev, &adreno_ops);",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/kgsl_iommu.c",
        "/* COS17_KGSL_IOMMU_PDEV_NULL_FIX */",
        "kgsl_iommu.c guard NULL pdev from of_find_device_by_node in kgsl_iommu_probe_child",
        [
            (
                "\tpdev = of_find_device_by_node(node);\n"
                "\n"
                "\tcontext->cb_num = -1;\n",
                "\tpdev = of_find_device_by_node(node);\n"
                "\tif (!pdev) { /* COS17_KGSL_IOMMU_PDEV_NULL_FIX */\n"
                "\t\tof_node_put(node);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tcontext->cb_num = -1;\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/gpu/msm/kgsl_snapshot.c",
        "/* COS17_KGSL_SNAPSHOT_OOM_RC_FIX */",
        "kgsl_snapshot.c return -ENOMEM on kzalloc failure in kgsl_snapshot_get_object",
        [
            (
                "\tobj = kzalloc(sizeof(*obj), GFP_KERNEL);\n"
                "\n"
                "\tif (obj == NULL)\n"
                "\t\tgoto err_put;\n",
                "\tobj = kzalloc(sizeof(*obj), GFP_KERNEL);\n"
                "\n"
                "\tif (obj == NULL) { /* COS17_KGSL_SNAPSHOT_OOM_RC_FIX */\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_put;\n"
                "\t}\n",
            ),
        ],
    )
