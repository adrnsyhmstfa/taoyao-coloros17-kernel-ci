"""Round 12 Wave 5: deep semantic audit fixes for regulator & qcom pinctrl.

Scope (21 compiled .o, 26,224 LOC):
  FIXED (15 .c patched directly; qti-fixed-regulator.c inherits fixed.c -> 16 .o):
    - drivers/regulator/fixed.c (also compiled by qti-fixed-regulator.c)
    - drivers/regulator/fixed-helper.c
    - drivers/regulator/stub-regulator.c
    - drivers/regulator/proxy-consumer.c
    - drivers/regulator/of_regulator.c
    - drivers/regulator/helpers.c
    - drivers/regulator/core.c
    - drivers/regulator/qcom_pm8008-regulator.c
    - drivers/regulator/qpnp-amoled-regulator.c
    - drivers/regulator/qpnp-lcdb-regulator.c
    - drivers/regulator/rpmh-regulator.c
    - drivers/pinctrl/qcom/pinctrl-msm.c (hardirq/raw_spinlock safe; zero sleeps)
    - drivers/pinctrl/qcom/pinctrl-spmi-gpio.c
    - drivers/pinctrl/qcom/pinctrl-spmi-mpp.c
    - drivers/pinctrl/qcom/pinctrl-lahaina.c
  CLEAN (5 .o):
    - drivers/regulator/dummy.c
    - drivers/regulator/refgen.c
    - drivers/regulator/devres.c
    - drivers/pinctrl/qcom/pinctrl-shima.c
    - drivers/pinctrl/qcom/pinctrl-yupik.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 12 Wave 5 audit patches to regulator and qcom pinctrl."""

    # 1. drivers/regulator/fixed.c (also included by qti-fixed-regulator.c)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/fixed.c",
        "/* COS17_R12_W5_FIXED_FIX */",
        "fixed.c remove double gpiod_put on devm_regulator_register failure",
        [
            (
                "\tif (IS_ERR(drvdata->dev)) {\n"
                "\t\tret = dev_err_probe(&pdev->dev, PTR_ERR(drvdata->dev),\n"
                '\t\t\t\t    "Failed to register regulator: %ld\\n",\n'
                "\t\t\t\t    PTR_ERR(drvdata->dev));\n"
                "\t\tgpiod_put(cfg.ena_gpiod);\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tif (IS_ERR(drvdata->dev)) {\n"
                "\t\t/* COS17_R12_W5_FIXED_FIX */\n"
                "\t\tret = dev_err_probe(&pdev->dev, PTR_ERR(drvdata->dev),\n"
                '\t\t\t\t    "Failed to register regulator: %ld\\n",\n'
                "\t\t\t\t    PTR_ERR(drvdata->dev));\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
        ],
    )

    # 2. drivers/regulator/fixed-helper.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/fixed-helper.c",
        "/* COS17_R12_W5_FIXED_HELPER_FIX */",
        "fixed-helper.c check platform_device_register return and release on error",
        [
            (
                "\tplatform_device_register(&data->pdev);\n\n"
                "\treturn &data->pdev;",
                "\t/* COS17_R12_W5_FIXED_HELPER_FIX */\n"
                "\tif (platform_device_register(&data->pdev)) {\n"
                "\t\tplatform_device_put(&data->pdev);\n"
                "\t\treturn NULL;\n"
                "\t}\n\n"
                "\treturn &data->pdev;",
            ),
        ],
    )

    # 3. drivers/regulator/stub-regulator.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/stub-regulator.c",
        "/* COS17_R12_W5_STUB_FIX */",
        "stub-regulator.c prevent signed int overflow in get_optimum_mode",
        [
            (
                "\tif (load_uA + vreg->system_load_uA >= vreg->hpm_min_load_uA)",
                "\t/* COS17_R12_W5_STUB_FIX */\n"
                "\tif ((s64)load_uA + vreg->system_load_uA >= vreg->hpm_min_load_uA)",
            ),
        ],
    )

    # 4. drivers/regulator/proxy-consumer.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/proxy-consumer.c",
        "/* COS17_R12_W5_PROXY_CONSUMER_FIX */",
        "proxy-consumer.c fix devres_remove mismatch, NULL PTR_ERR, and voltage guards",
        [
            (
                "\tif (IS_ERR_OR_NULL(consumer->reg)) {\n"
                "\t\tret = PTR_ERR(consumer->reg);\n"
                '\t\tpr_err("regulator_get(%s) failed for %s, ret=%d\\n", supply_name,\n'
                "\t\t\treg_name, ret);\n"
                "\t\tgoto free_consumer;\n"
                "\t}\n\n"
                "\tif (consumer->max_uV > 0 && consumer->min_uV <= consumer->max_uV) {",
                "\t/* COS17_R12_W5_PROXY_CONSUMER_FIX */\n"
                "\tif (IS_ERR_OR_NULL(consumer->reg)) {\n"
                "\t\tret = consumer->reg ? PTR_ERR(consumer->reg) : -ENODEV;\n"
                '\t\tpr_err("regulator_get(%s) failed for %s, ret=%d\\n", supply_name,\n'
                "\t\t\treg_name, ret);\n"
                "\t\tgoto free_consumer;\n"
                "\t}\n\n"
                "\tif (consumer->max_uV > 0 && consumer->min_uV >= 0 &&\n"
                "\t    consumer->min_uV <= consumer->max_uV) {",
            ),
            (
                "remove_current:\n"
                "\tregulator_set_load(consumer->reg, 0);\n"
                "remove_voltage:\n"
                "\tregulator_set_voltage(consumer->reg, 0, INT_MAX);",
                "remove_current:\n"
                "\tif (consumer->current_uA > 0)\n"
                "\t\tregulator_set_load(consumer->reg, 0);\n"
                "remove_voltage:\n"
                "\tif (consumer->max_uV > 0 && consumer->min_uV >= 0 &&\n"
                "\t    consumer->min_uV <= consumer->max_uV)\n"
                "\t\tregulator_set_voltage(consumer->reg, 0, INT_MAX);",
            ),
            (
                "\tif (consumer->max_uV > 0 && consumer->min_uV <= consumer->max_uV) {\n"
                "\t\tret = regulator_set_voltage(consumer->reg, 0, INT_MAX);",
                "\tif (consumer->max_uV > 0 && consumer->min_uV >= 0 &&\n"
                "\t    consumer->min_uV <= consumer->max_uV) {\n"
                "\t\tret = regulator_set_voltage(consumer->reg, 0, INT_MAX);",
            ),
            (
                "void regulator_proxy_consumer_unregister(struct device *dev)\n"
                "{\n"
                "\tstruct proxy_consumer *consumer, *temp;\n\n"
                "\tif (IS_ERR_OR_NULL(dev)) {\n"
                '\t\tpr_err("invalid device pointer\\n");\n'
                "\t\treturn;\n"
                "\t}\n\n"
                "\tmutex_lock(&proxy_consumer_list_lock);\n"
                "\tlist_for_each_entry_safe(consumer, temp, &proxy_consumer_list, list) {\n"
                "\t\tif (consumer->dev == dev)\n"
                "\t\t\tregulator_proxy_consumer_remove(consumer);\n"
                "\t}\n"
                "\tmutex_unlock(&proxy_consumer_list_lock);\n"
                "}",
                "static void devm_regulator_proxy_consumer_release(struct device *dev,\n"
                "\t\t\t\t\t\t  void *res);\n"
                "static int devm_regulator_proxy_consumer_match(struct device *dev, void *res,\n"
                "\t\t\t\t\t       void *data);\n\n"
                "void regulator_proxy_consumer_unregister(struct device *dev)\n"
                "{\n"
                "\tstruct proxy_consumer *consumer, *temp;\n"
                "\tvoid *res;\n\n"
                "\tif (IS_ERR_OR_NULL(dev)) {\n"
                '\t\tpr_err("invalid device pointer\\n");\n'
                "\t\treturn;\n"
                "\t}\n\n"
                "\tmutex_lock(&proxy_consumer_list_lock);\n"
                "\tlist_for_each_entry_safe(consumer, temp, &proxy_consumer_list, list) {\n"
                "\t\tif (consumer->dev == dev) {\n"
                "\t\t\tres = devres_remove(dev,\n"
                "\t\t\t\tdevm_regulator_proxy_consumer_release,\n"
                "\t\t\t\tdevm_regulator_proxy_consumer_match,\n"
                "\t\t\t\tconsumer);\n"
                "\t\t\tregulator_proxy_consumer_remove(consumer);\n"
                "\t\t\tif (res)\n"
                "\t\t\t\tdevres_free(res);\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&proxy_consumer_list_lock);\n"
                "}",
            ),
            (
                "void devm_regulator_proxy_consumer_unregister(struct device *dev)\n"
                "{\n"
                "\tstruct proxy_consumer *consumer, *temp;\n\n"
                "\tif (IS_ERR_OR_NULL(dev))\n"
                "\t\treturn;\n\n"
                "\tmutex_lock(&proxy_consumer_list_lock);\n"
                "\tlist_for_each_entry_safe(consumer, temp, &proxy_consumer_list, list) {\n"
                "\t\tif (consumer->dev == dev)\n"
                "\t\t\tdevres_release(dev,\n"
                "\t\t\t\t\t_devm_regulator_proxy_consumer_release,\n"
                "\t\t\t\t\tdevm_regulator_proxy_consumer_match,\n"
                "\t\t\t\t\tconsumer);\n"
                "\t}\n"
                "\tmutex_unlock(&proxy_consumer_list_lock);\n"
                "}",
                "void devm_regulator_proxy_consumer_unregister(struct device *dev)\n"
                "{\n"
                "\tstruct proxy_consumer *consumer, *temp;\n"
                "\tvoid *res;\n\n"
                "\tif (IS_ERR_OR_NULL(dev))\n"
                "\t\treturn;\n\n"
                "\tmutex_lock(&proxy_consumer_list_lock);\n"
                "\tlist_for_each_entry_safe(consumer, temp, &proxy_consumer_list, list) {\n"
                "\t\tif (consumer->dev == dev) {\n"
                "\t\t\tres = devres_remove(dev,\n"
                "\t\t\t\tdevm_regulator_proxy_consumer_release,\n"
                "\t\t\t\tdevm_regulator_proxy_consumer_match,\n"
                "\t\t\t\tconsumer);\n"
                "\t\t\tif (res) {\n"
                "\t\t\t\tregulator_proxy_consumer_remove(consumer);\n"
                "\t\t\t\tdevres_free(res);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&proxy_consumer_list_lock);\n"
                "}",
            ),
        ],
    )

    # 5. drivers/regulator/of_regulator.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/of_regulator.c",
        "/* COS17_R12_W5_OF_REGULATOR_FIX */",
        "of_regulator.c fix coupling NULL fallthrough, DT refcount leak, kcalloc, init_data free",
        [
            (
                "\tif (n_phandles) {\n"
                "\t\tconstraints->max_spread = devm_kzalloc(dev,\n"
                "\t\t\t\tsizeof(*constraints->max_spread) * n_phandles,\n"
                "\t\t\t\tGFP_KERNEL);",
                "\tif (n_phandles) {\n"
                "\t\t/* COS17_R12_W5_OF_REGULATOR_FIX */\n"
                "\t\tconstraints->max_spread = devm_kcalloc(dev, n_phandles,\n"
                "\t\t\t\tsizeof(*constraints->max_spread),\n"
                "\t\t\t\tGFP_KERNEL);",
            ),
            (
                "\tif (of_get_regulation_constraints(dev, node, &init_data, desc))\n"
                "\t\treturn NULL;",
                "\tif (of_get_regulation_constraints(dev, node, &init_data, desc)) {\n"
                "\t\tdevm_kfree(dev, init_data);\n"
                "\t\treturn NULL;\n"
                "\t}",
            ),
            (
                "\t\tif (!strcmp(desc->of_match, name)) {\n"
                "\t\t\tof_node_put(search);\n"
                "\t\t\treturn of_node_get(child);\n"
                "\t\t}",
                "\t\tif (!strcmp(desc->of_match, name)) {\n"
                "\t\t\tof_node_put(search);\n"
                "\t\t\treturn child;\n"
                "\t\t}",
            ),
            (
                "\t/* iterate over rdev's phandles */\n"
                "\tfor (i = 0; i < n_phandles; i++) {",
                "\tif (!rdev->constraints || !rdev->constraints->max_spread)\n"
                "\t\treturn false;\n\n"
                "\t/* iterate over rdev's phandles */\n"
                "\tfor (i = 0; i < n_phandles; i++) {",
            ),
            (
                "\t\tif (!c_node)\n"
                "\t\t\tret = false;\n\n"
                "\t\tc_n_phandles = of_count_phandle_with_args(c_node,",
                "\t\tif (!c_node) {\n"
                "\t\t\tret = false;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n\n"
                "\t\tc_n_phandles = of_count_phandle_with_args(c_node,",
            ),
        ],
    )

    # 6. drivers/regulator/helpers.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/helpers.c",
        "/* COS17_R12_W5_HELPERS_FIX */",
        "helpers.c add linear_ranges/mask NULL guards, overflow and signedness fixes",
        [
            (
                "\tif (!rdev->desc->linear_ranges)\n"
                "\t\treturn -EINVAL;",
                "\t/* COS17_R12_W5_HELPERS_FIX */\n"
                "\tif (!rdev->desc->linear_ranges || !rdev->desc->vsel_mask)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tfor (i = 0; i < rdev->desc->n_linear_ranges; i++) {\n"
                "\t\tvoltages_in_range = (rdev->desc->linear_ranges[i].max_sel -\n"
                "\t\t\t\t     rdev->desc->linear_ranges[i].min_sel) + 1;",
                "\tif (!rdev->desc->linear_ranges || !rdev->desc->linear_range_selectors ||\n"
                "\t    !rdev->desc->vsel_mask)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tfor (i = 0; i < rdev->desc->n_linear_ranges; i++) {\n"
                "\t\tif (rdev->desc->linear_ranges[i].max_sel <\n"
                "\t\t    rdev->desc->linear_ranges[i].min_sel)\n"
                "\t\t\tcontinue;\n"
                "\t\tvoltages_in_range = (rdev->desc->linear_ranges[i].max_sel -\n"
                "\t\t\t\t     rdev->desc->linear_ranges[i].min_sel) + 1;",
            ),
            (
                "int regulator_get_voltage_sel_regmap(struct regulator_dev *rdev)\n"
                "{\n"
                "\tunsigned int val;\n"
                "\tint ret;\n\n"
                "\tret = regmap_read(rdev->regmap, rdev->desc->vsel_reg, &val);",
                "int regulator_get_voltage_sel_regmap(struct regulator_dev *rdev)\n"
                "{\n"
                "\tunsigned int val;\n"
                "\tint ret;\n\n"
                "\tif (!rdev->desc->vsel_mask)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tret = regmap_read(rdev->regmap, rdev->desc->vsel_reg, &val);",
            ),
            (
                "int regulator_set_voltage_sel_regmap(struct regulator_dev *rdev, unsigned sel)\n"
                "{\n"
                "\tint ret;\n\n"
                "\tsel <<= ffs(rdev->desc->vsel_mask) - 1;",
                "int regulator_set_voltage_sel_regmap(struct regulator_dev *rdev, unsigned sel)\n"
                "{\n"
                "\tint ret;\n\n"
                "\tif (!rdev->desc->vsel_mask)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tsel <<= ffs(rdev->desc->vsel_mask) - 1;",
            ),
            (
                "\tif (!rdev->desc->n_linear_ranges) {\n"
                "\t\tBUG_ON(!rdev->desc->n_linear_ranges);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tfor (i = 0; i < rdev->desc->n_linear_ranges; i++) {\n"
                "\t\tunsigned int sels_in_range;\n\n"
                "\t\trange = &rdev->desc->linear_ranges[i];\n\n"
                "\t\tsels_in_range = range->max_sel - range->min_sel;\n\n"
                "\t\tif (all_sels + sels_in_range >= selector) {\n"
                "\t\t\tselector -= all_sels;\n"
                "\t\t\treturn range->min_uV + (range->uV_step * selector);\n"
                "\t\t}",
                "\tif (!rdev->desc->n_linear_ranges || !rdev->desc->linear_ranges) {\n"
                "\t\tWARN_ON_ONCE(!rdev->desc->n_linear_ranges);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tfor (i = 0; i < rdev->desc->n_linear_ranges; i++) {\n"
                "\t\tunsigned int sels_in_range;\n\n"
                "\t\trange = &rdev->desc->linear_ranges[i];\n"
                "\t\tif (range->max_sel < range->min_sel)\n"
                "\t\t\tcontinue;\n\n"
                "\t\tsels_in_range = range->max_sel - range->min_sel;\n\n"
                "\t\tif (selector >= all_sels &&\n"
                "\t\t    selector - all_sels <= sels_in_range) {\n"
                "\t\t\tselector -= all_sels;\n"
                "\t\t\treturn range->min_uV + (range->uV_step * selector);\n"
                "\t\t}",
            ),
            (
                "\tif (!desc->n_linear_ranges) {\n"
                "\t\tBUG_ON(!desc->n_linear_ranges);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (!desc->n_linear_ranges || !desc->linear_ranges) {\n"
                "\t\tWARN_ON_ONCE(!desc->n_linear_ranges);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\tif (n_currents == 0)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (rdev->desc->curr_table) {\n"
                "\t\tconst unsigned int *curr_table = rdev->desc->curr_table;\n"
                "\t\tbool ascend = curr_table[n_currents - 1] > curr_table[0];\n\n"
                "\t\t/* search for closest to maximum */\n"
                "\t\tif (ascend) {\n"
                "\t\t\tfor (i = n_currents - 1; i >= 0; i--) {\n"
                "\t\t\t\tif (min_uA <= curr_table[i] &&\n"
                "\t\t\t\t    curr_table[i] <= max_uA) {\n"
                "\t\t\t\t\tsel = i;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tfor (i = 0; i < n_currents; i++) {\n"
                "\t\t\t\tif (min_uA <= curr_table[i] &&\n"
                "\t\t\t\t    curr_table[i] <= max_uA) {",
                "\tif (n_currents == 0 || min_uA > max_uA || !rdev->desc->csel_mask)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (rdev->desc->curr_table) {\n"
                "\t\tconst unsigned int *curr_table = rdev->desc->curr_table;\n"
                "\t\tbool ascend = curr_table[n_currents - 1] > curr_table[0];\n\n"
                "\t\t/* search for closest to maximum */\n"
                "\t\tif (ascend) {\n"
                "\t\t\tfor (i = n_currents - 1; i >= 0; i--) {\n"
                "\t\t\t\tif ((s64)min_uA <= (s64)curr_table[i] &&\n"
                "\t\t\t\t    (s64)curr_table[i] <= (s64)max_uA) {\n"
                "\t\t\t\t\tsel = i;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tfor (i = 0; i < n_currents; i++) {\n"
                "\t\t\t\tif ((s64)min_uA <= (s64)curr_table[i] &&\n"
                "\t\t\t\t    (s64)curr_table[i] <= (s64)max_uA) {",
            ),
            (
                "int regulator_get_current_limit_regmap(struct regulator_dev *rdev)\n"
                "{\n"
                "\tunsigned int val;\n"
                "\tint ret;\n\n"
                "\tret = regmap_read(rdev->regmap, rdev->desc->csel_reg, &val);",
                "int regulator_get_current_limit_regmap(struct regulator_dev *rdev)\n"
                "{\n"
                "\tunsigned int val;\n"
                "\tint ret;\n\n"
                "\tif (!rdev->desc->csel_mask)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tret = regmap_read(rdev->regmap, rdev->desc->csel_reg, &val);",
            ),
        ],
    )

    # 6b. drivers/regulator/devres.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/devres.c",
        "/* COS17_R12_W5_DEVRES_FIX */",
        "devres.c release config->ena_gpiod if devres_alloc fails in devm_regulator_register",
        [
            (
                "#include <linux/err.h>\n",
                "#include <linux/err.h> /* COS17_R12_W5_DEVRES_FIX */\n"
                "#include <linux/gpio/consumer.h>\n",
            ),
            (
                "\tptr = devres_alloc(devm_rdev_release, sizeof(*ptr),\n"
                "\t\t\t   GFP_KERNEL);\n"
                "\tif (!ptr)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n",
                "\tptr = devres_alloc(devm_rdev_release, sizeof(*ptr),\n"
                "\t\t\t   GFP_KERNEL);\n"
                "\tif (!ptr) {\n"
                "\t\tif (config && config->ena_gpiod)\n"
                "\t\t\tgpiod_put(config->ena_gpiod);\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\t}\n",
            ),
        ],
    )

    # 7. drivers/regulator/core.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/core.c",
        "/* COS17_R12_W5_CORE_FIX */",
        "core.c fix unregister UAF/underflow, locking, coupling alloc/refcount, debugfs",
        [
            (
                "\t\tww_mutex_lock_slow(&rdev2->mutex, ww_ctx);\n"
                "\t\trdev2->ref_cnt++;\n"
                "\t\trdev2->mutex_owner = current;",
                "\t\t/* COS17_R12_W5_CORE_FIX */\n"
                "\t\tww_mutex_lock_slow(&rdev2->mutex, ww_ctx);\n"
                "\t\tmutex_lock(&regulator_nesting_mutex);\n"
                "\t\trdev2->ref_cnt++;\n"
                "\t\trdev2->mutex_owner = current;\n"
                "\t\tmutex_unlock(&regulator_nesting_mutex);",
            ),
            (
                "\t\t\tww_mutex_lock_slow(&new_contended_rdev->mutex, ww_ctx);\n"
                "\t\t\told_contended_rdev = new_contended_rdev;\n"
                "\t\t\told_contended_rdev->ref_cnt++;\n"
                "\t\t\told_contended_rdev->mutex_owner = current;\n"
                "\t\t}\n\n"
                "\t\terr = regulator_lock_recursive(",
                "\t\t\tww_mutex_lock_slow(&new_contended_rdev->mutex, ww_ctx);\n"
                "\t\t\told_contended_rdev = new_contended_rdev;\n"
                "\t\t\tmutex_lock(&regulator_nesting_mutex);\n"
                "\t\t\told_contended_rdev->ref_cnt++;\n"
                "\t\t\told_contended_rdev->mutex_owner = current;\n"
                "\t\t\tmutex_unlock(&regulator_nesting_mutex);\n"
                "\t\t}\n\n"
                "\t\terr = regulator_lock_recursive(",
            ),
            (
                "\t\t\tww_mutex_lock_slow(&new_contended_rdev->mutex, ww_ctx);\n"
                "\t\t\told_contended_rdev = new_contended_rdev;\n"
                "\t\t\told_contended_rdev->ref_cnt++;\n"
                "\t\t\told_contended_rdev->mutex_owner = current;\n"
                "\t\t}\n\n"
                "\t\terr = regulator_summary_lock_all(",
                "\t\t\tww_mutex_lock_slow(&new_contended_rdev->mutex, ww_ctx);\n"
                "\t\t\told_contended_rdev = new_contended_rdev;\n"
                "\t\t\tmutex_lock(&regulator_nesting_mutex);\n"
                "\t\t\told_contended_rdev->ref_cnt++;\n"
                "\t\t\told_contended_rdev->mutex_owner = current;\n"
                "\t\t\tmutex_unlock(&regulator_nesting_mutex);\n"
                "\t\t}\n\n"
                "\t\terr = regulator_summary_lock_all(",
            ),
            (
                "\t\t\tret = regulator_enable(rdev->supply);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\t_regulator_put(rdev->supply);\n"
                "\t\t\t\trdev->supply = NULL;\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}",
                "\t\t\tret = regulator_enable(rdev->supply);\n"
                "\t\t\tif (ret < 0) {\n"
                "\t\t\t\tregulator_put(rdev->supply);\n"
                "\t\t\t\trdev->supply = NULL;\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}",
            ),
            (
                "\t\tif (have_full_constraints()) {\n"
                "\t\t\tr = dummy_regulator_rdev;\n"
                "\t\t\tget_device(&r->dev);\n"
                "\t\t} else {\n"
                '\t\t\tdev_err(dev, "Failed to resolve %s-supply for %s\\n",\n'
                "\t\t\t\trdev->supply_name, rdev->desc->name);\n"
                "\t\t\tret = -EPROBE_DEFER;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tif (r == rdev) {\n"
                '\t\tdev_err(dev, "Supply for %s (%s) resolved to itself\\n",\n'
                "\t\t\trdev->desc->name, rdev->supply_name);\n"
                "\t\tif (!have_full_constraints()) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tr = dummy_regulator_rdev;\n"
                "\t\tget_device(&r->dev);\n"
                "\t}",
                "\t\tif (have_full_constraints()) {\n"
                "\t\t\tif (IS_ERR_OR_NULL(dummy_regulator_rdev)) {\n"
                "\t\t\t\tret = -ENODEV;\n"
                "\t\t\t\tgoto out;\n"
                "\t\t\t}\n"
                "\t\t\tr = dummy_regulator_rdev;\n"
                "\t\t\tget_device(&r->dev);\n"
                "\t\t} else {\n"
                '\t\t\tdev_err(dev, "Failed to resolve %s-supply for %s\\n",\n'
                "\t\t\t\trdev->supply_name, rdev->desc->name);\n"
                "\t\t\tret = -EPROBE_DEFER;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tif (r == rdev) {\n"
                '\t\tdev_err(dev, "Supply for %s (%s) resolved to itself\\n",\n'
                "\t\t\trdev->desc->name, rdev->supply_name);\n"
                "\t\tput_device(&r->dev);\n"
                "\t\tif (!have_full_constraints()) {\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tif (IS_ERR_OR_NULL(dummy_regulator_rdev)) {\n"
                "\t\t\tret = -ENODEV;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t\tr = dummy_regulator_rdev;\n"
                "\t\tget_device(&r->dev);\n"
                "\t}",
            ),
            (
                "\tif (rdev->use_count) {\n"
                "\t\tret = regulator_enable(rdev->supply);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\t_regulator_put(rdev->supply);\n"
                "\t\t\trdev->supply = NULL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t}",
                "\tif (rdev->use_count) {\n"
                "\t\tret = regulator_enable(rdev->supply);\n"
                "\t\tif (ret < 0) {\n"
                "\t\t\tregulator_put(rdev->supply);\n"
                "\t\t\trdev->supply = NULL;\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\t\t\trdev = dummy_regulator_rdev;\n"
                "\t\t\tget_device(&rdev->dev);",
                "\t\t\tif (IS_ERR_OR_NULL(dummy_regulator_rdev))\n"
                "\t\t\t\treturn ERR_PTR(-ENODEV);\n"
                "\t\t\trdev = dummy_regulator_rdev;\n"
                "\t\t\tget_device(&rdev->dev);",
            ),
            (
                "\tregulator_lock(rdev);\n"
                "\tregulator = create_regulator(rdev, dev, id);\n"
                "\tregulator_unlock(rdev);\n"
                "\tif (regulator == NULL) {\n"
                "\t\tregulator = ERR_PTR(-ENOMEM);\n"
                "\t\tmodule_put(rdev->owner);\n"
                "\t\tput_device(&rdev->dev);\n"
                "\t\treturn regulator;\n"
                "\t}\n\n"
                "\trdev->open_count++;\n"
                "\tif (get_type == EXCLUSIVE_GET) {\n"
                "\t\trdev->exclusive = 1;\n\n"
                "\t\tret = _regulator_is_enabled(rdev);\n"
                "\t\tif (ret > 0) {\n"
                "\t\t\trdev->use_count = 1;\n"
                "\t\t\tregulator->enable_count = 1;\n"
                "\t\t} else {\n"
                "\t\t\trdev->use_count = 0;\n"
                "\t\t\tregulator->enable_count = 0;\n"
                "\t\t}\n"
                "\t}",
                "\tregulator_lock(rdev);\n"
                "\tregulator = create_regulator(rdev, dev, id);\n"
                "\tif (regulator == NULL) {\n"
                "\t\tregulator_unlock(rdev);\n"
                "\t\tregulator = ERR_PTR(-ENOMEM);\n"
                "\t\tmodule_put(rdev->owner);\n"
                "\t\tput_device(&rdev->dev);\n"
                "\t\treturn regulator;\n"
                "\t}\n\n"
                "\trdev->open_count++;\n"
                "\tif (get_type == EXCLUSIVE_GET) {\n"
                "\t\trdev->exclusive = 1;\n\n"
                "\t\tret = _regulator_is_enabled(rdev);\n"
                "\t\tif (ret > 0) {\n"
                "\t\t\trdev->use_count = 1;\n"
                "\t\t\tregulator->enable_count = 1;\n"
                "\t\t} else {\n"
                "\t\t\trdev->use_count = 0;\n"
                "\t\t\tregulator->enable_count = 0;\n"
                "\t\t}\n"
                "\t}\n"
                "\tregulator_unlock(rdev);",
            ),
            (
                "\t\t\t} else {\n"
                "\t\t\t\tpin->request_count--;\n"
                "\t\t\t}",
                "\t\t\t} else {\n"
                "\t\t\t\tpin->request_count--;\n"
                "\t\t\t\trdev->ena_pin = NULL;\n"
                "\t\t\t\treturn;\n"
                "\t\t\t}",
            ),
            (
                "\tif (regulator->uA_load) {\n"
                "\t\tregulator->uA_load = 0;\n"
                "\t\tret = drms_uA_update(rdev);\n"
                "\t}",
                "\tif (regulator->uA_load) {\n"
                "\t\tint drms_ret;\n\n"
                "\t\tregulator->uA_load = 0;\n"
                "\t\tdrms_ret = drms_uA_update(rdev);\n"
                "\t\tif (!ret)\n"
                "\t\t\tret = drms_ret;\n"
                "\t}",
            ),
            (
                "\tunsigned int selector;\n"
                "\tint old_selector = -1;",
                "\tunsigned int selector = 0;\n"
                "\tint old_selector = -1;",
            ),
            (
                "\trdev->debugfs = debugfs_create_dir(rname, debugfs_root);\n"
                "\tif (IS_ERR(rdev->debugfs))\n"
                '\t\trdev_dbg(rdev, "Failed to create debugfs directory\\n");',
                "\trdev->debugfs = debugfs_create_dir(rname, debugfs_root);\n"
                "\tif (IS_ERR_OR_NULL(rdev->debugfs)) {\n"
                '\t\trdev_dbg(rdev, "Failed to create debugfs directory\\n");\n'
                "\t\trdev->debugfs = NULL;\n"
                "\t\treturn;\n"
                "\t}",
            ),
            (
                "\t\tif (c_rdev->coupling_desc.coupler != coupler) {\n"
                '\t\t\trdev_err(rdev, "coupler mismatch with %s\\n",\n'
                "\t\t\t\t rdev_get_name(c_rdev));\n"
                "\t\t\treturn;\n"
                "\t\t}",
                "\t\tif (c_rdev == rdev) {\n"
                '\t\t\trdev_err(rdev, "cannot couple regulator to itself\\n");\n'
                "\t\t\tput_device(&c_rdev->dev);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n\n"
                "\t\tif (c_rdev->coupling_desc.coupler != coupler) {\n"
                '\t\t\trdev_err(rdev, "coupler mismatch with %s\\n",\n'
                "\t\t\t\t rdev_get_name(c_rdev));\n"
                "\t\t\tput_device(&c_rdev->dev);\n"
                "\t\t\treturn;\n"
                "\t\t}",
            ),
            (
                "\tfor (i = 1; i < n_coupled; i++) {\n"
                "\t\tc_rdev = c_desc->coupled_rdevs[i];\n\n"
                "\t\tif (!c_rdev)\n"
                "\t\t\tcontinue;\n\n"
                "\t\tregulator_lock(c_rdev);\n\n"
                "\t\t__c_desc = &c_rdev->coupling_desc;\n"
                "\t\t__n_coupled = __c_desc->n_coupled;\n\n"
                "\t\tfor (k = 1; k < __n_coupled; k++) {\n"
                "\t\t\t__c_rdev = __c_desc->coupled_rdevs[k];\n\n"
                "\t\t\tif (__c_rdev == rdev) {\n"
                "\t\t\t\t__c_desc->coupled_rdevs[k] = NULL;\n"
                "\t\t\t\t__c_desc->n_resolved--;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n\n"
                "\t\tregulator_unlock(c_rdev);\n\n"
                "\t\tc_desc->coupled_rdevs[i] = NULL;\n"
                "\t\tc_desc->n_resolved--;\n"
                "\t}",
                "\tfor (i = 1; i < n_coupled; i++) {\n"
                "\t\tbool dropped_self = false;\n\n"
                "\t\tc_rdev = c_desc->coupled_rdevs[i];\n\n"
                "\t\tif (!c_rdev)\n"
                "\t\t\tcontinue;\n\n"
                "\t\tif (c_rdev == rdev) {\n"
                "\t\t\tc_desc->coupled_rdevs[i] = NULL;\n"
                "\t\t\tc_desc->n_resolved--;\n"
                "\t\t\tput_device(&c_rdev->dev);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n\n"
                "\t\tregulator_lock(c_rdev);\n\n"
                "\t\t__c_desc = &c_rdev->coupling_desc;\n"
                "\t\t__n_coupled = __c_desc->n_coupled;\n\n"
                "\t\tfor (k = 1; k < __n_coupled; k++) {\n"
                "\t\t\t__c_rdev = __c_desc->coupled_rdevs[k];\n\n"
                "\t\t\tif (__c_rdev == rdev) {\n"
                "\t\t\t\t__c_desc->coupled_rdevs[k] = NULL;\n"
                "\t\t\t\t__c_desc->n_resolved--;\n"
                "\t\t\t\tdropped_self = true;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n\n"
                "\t\tregulator_unlock(c_rdev);\n\n"
                "\t\tif (dropped_self)\n"
                "\t\t\tput_device(&rdev->dev);\n"
                "\t\tc_desc->coupled_rdevs[i] = NULL;\n"
                "\t\tc_desc->n_resolved--;\n"
                "\t\tput_device(&c_rdev->dev);\n"
                "\t}",
            ),
            (
                "static int regulator_init_coupling(struct regulator_dev *rdev)\n"
                "{\n"
                "\tint err, n_phandles;\n"
                "\tsize_t alloc_size;\n\n"
                "\tif (!IS_ENABLED(CONFIG_OF))\n"
                "\t\tn_phandles = 0;\n"
                "\telse\n"
                "\t\tn_phandles = of_get_n_coupled(rdev);\n\n"
                "\talloc_size = sizeof(*rdev) * (n_phandles + 1);\n\n"
                "\trdev->coupling_desc.coupled_rdevs = kzalloc(alloc_size, GFP_KERNEL);",
                "static int regulator_init_coupling(struct regulator_dev *rdev)\n"
                "{\n"
                "\tint err, n_phandles;\n\n"
                "\tif (!IS_ENABLED(CONFIG_OF))\n"
                "\t\tn_phandles = 0;\n"
                "\telse\n"
                "\t\tn_phandles = of_get_n_coupled(rdev);\n\n"
                "\trdev->coupling_desc.coupled_rdevs = kcalloc(n_phandles + 1,\n"
                "\t\t\tsizeof(*rdev->coupling_desc.coupled_rdevs), GFP_KERNEL);",
            ),
            (
                "\tif (rdev->supply) {\n"
                "\t\twhile (rdev->use_count--)\n"
                "\t\t\tregulator_disable(rdev->supply);\n"
                "\t\tregulator_put(rdev->supply);\n"
                "\t}\n\n"
                "\tflush_work(&rdev->disable_work.work);",
                "\tcancel_delayed_work_sync(&rdev->disable_work);\n\n"
                "\tif (rdev->supply) {\n"
                "\t\tif (rdev->use_count > 0) {\n"
                "\t\t\tregulator_disable(rdev->supply);\n"
                "\t\t\trdev->use_count = 0;\n"
                "\t\t}\n"
                "\t\tregulator_put(rdev->supply);\n"
                "\t\trdev->supply = NULL;\n"
                "\t}",
            ),
            (
                "\tdebugfs_root = debugfs_create_dir(\"regulator\", NULL);\n"
                "\tif (IS_ERR(debugfs_root))\n"
                '\t\tpr_debug("regulator: Failed to create debugfs directory\\n");',
                "\tdebugfs_root = debugfs_create_dir(\"regulator\", NULL);\n"
                "\tif (IS_ERR(debugfs_root)) {\n"
                '\t\tpr_debug("regulator: Failed to create debugfs directory\\n");\n'
                "\t\tdebugfs_root = NULL;\n"
                "\t}",
            ),
        ],
    )

    # 8. drivers/regulator/qcom_pm8008-regulator.c (camera PMIC)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/qcom_pm8008-regulator.c",
        "/* COS17_R12_W5_PM8008_FIX */",
        "qcom_pm8008-regulator.c fix vote leak, DT refcount leaks, %*ph log, IRQ check, init unwind",
        [
            (
                '\tpr_debug("Writing 0x%02x to 0x%04x\\n", val, reg);',
                "\t/* COS17_R12_W5_PM8008_FIX */\n"
                '\tpr_debug("Writing %*ph to 0x%04x\\n", count, val, reg);',
            ),
            (
                "\tif (IS_ERR(pm8008_reg->rdev)) {\n"
                "\t\trc = PTR_ERR(pm8008_reg->rdev);\n"
                '\t\tpr_err("%s: failed to register regulator rc=%d\\n",\n'
                "\t\t\t\tpm8008_reg->rdesc.name, rc);\n"
                "\t\treturn rc;\n"
                "\t}",
                "\tif (IS_ERR(pm8008_reg->rdev)) {\n"
                "\t\trc = PTR_ERR(pm8008_reg->rdev);\n"
                "\t\tif (is_enabled)\n"
                "\t\t\tpm8008_chip_internal_disable(pm8008_reg);\n"
                '\t\tpr_err("%s: failed to register regulator rc=%d\\n",\n'
                "\t\t\t\tpm8008_reg->rdesc.name, rc);\n"
                "\t\treturn rc;\n"
                "\t}",
            ),
            (
                "\t\tif (rc < 0) {\n"
                '\t\t\tpr_err("Failed to register a regulator notifier rc=%d\\n",\n'
                "\t\t\t\trc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
                "\t\tif (rc < 0) {\n"
                "\t\t\tif (is_enabled)\n"
                "\t\t\t\tpm8008_chip_internal_disable(pm8008_reg);\n"
                '\t\t\tpr_err("Failed to register a regulator notifier rc=%d\\n",\n'
                "\t\t\t\trc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
            ),
            (
                "\t\tif (!pm8008_reg)\n"
                "\t\t\treturn -ENOMEM;",
                "\t\tif (!pm8008_reg) {\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}",
            ),
            (
                "\t\tif (rc < 0) {\n"
                '\t\t\tpr_err("failed to register regulator %s rc=%d\\n",\n'
                "\t\t\t\t\tname, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
                "\t\tif (rc < 0) {\n"
                '\t\t\tpr_err("failed to register regulator %s rc=%d\\n",\n'
                "\t\t\t\t\tname, rc);\n"
                "\t\t\tof_node_put(child);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
            ),
            (
                '\tchip->ocp_irq = of_irq_get_byname(chip->dev->of_node, "ocp");\n'
                "\tif (chip->ocp_irq < 0) {",
                '\tchip->ocp_irq = of_irq_get_byname(chip->dev->of_node, "ocp");\n'
                "\tif (chip->ocp_irq <= 0) {",
            ),
            (
                "\treturn platform_driver_register(&pm8008_regulator_driver);",
                "\trc = platform_driver_register(&pm8008_regulator_driver);\n"
                "\tif (rc)\n"
                "\t\tplatform_driver_unregister(&pm8008_chip_driver);\n"
                "\treturn rc;",
            ),
        ],
    )

    # 9. drivers/regulator/qpnp-amoled-regulator.c (NT37701 AMOLED)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/qpnp-amoled-regulator.c",
        "/* COS17_R12_W5_QPNP_AMOLED_FIX */",
        "qpnp-amoled-regulator.c init work before IBB reg, balance wakelock, fix DT refs & probe error",
        [
            (
                "\tif (chip->ibb.force_ccm_mode) {\n"
                "\t\tcancel_work_sync(&chip->ibb_ccm_wa_work);\n"
                "\t\tpm_stay_awake(chip->dev);\n"
                "\t\tschedule_work(&chip->ibb_ccm_wa_work);\n"
                "\t}\n\n"
                "\treturn 0;\n"
                "}\n\n"
                "static int qpnp_ibb_regulator_disable",
                "\t/* COS17_R12_W5_QPNP_AMOLED_FIX */\n"
                "\tif (chip->ibb.force_ccm_mode) {\n"
                "\t\tif (cancel_work_sync(&chip->ibb_ccm_wa_work))\n"
                "\t\t\tpm_relax(chip->dev);\n"
                "\t\tpm_stay_awake(chip->dev);\n"
                "\t\tif (!schedule_work(&chip->ibb_ccm_wa_work))\n"
                "\t\t\tpm_relax(chip->dev);\n"
                "\t}\n\n"
                "\treturn 0;\n"
                "}\n\n"
                "static int qpnp_ibb_regulator_disable",
            ),
            (
                "\tif (chip->ibb.force_ccm_mode) {\n"
                "\t\tcancel_work_sync(&chip->ibb_ccm_wa_work);\n"
                "\t\tpm_stay_awake(chip->dev);\n"
                "\t\tschedule_work(&chip->ibb_ccm_wa_work);\n"
                "\t}\n\n"
                "\treturn 0;\n"
                "}\n\n"
                "/* common to AB and IBB */",
                "\tif (chip->ibb.force_ccm_mode) {\n"
                "\t\tif (cancel_work_sync(&chip->ibb_ccm_wa_work))\n"
                "\t\t\tpm_relax(chip->dev);\n"
                "\t\tpm_stay_awake(chip->dev);\n"
                "\t\tif (!schedule_work(&chip->ibb_ccm_wa_work))\n"
                "\t\t\tpm_relax(chip->dev);\n"
                "\t}\n\n"
                "\treturn 0;\n"
                "}\n\n"
                "/* common to AB and IBB */",
            ),
            (
                "\trc = qpnp_amoled_regulator_register(chip, IBB);\n"
                "\tif (rc < 0) {\n"
                '\t\tdev_err(chip->dev, "Failed to register IBB regulator rc=%d\\n",\n'
                "\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}\n\n"
                "\tif (is_phase_ctrl_supported(&chip->ibb) && chip->ibb.single_phase) {\n"
                "\t\tval = FORCE_SINGLE_PHASE_BIT;\n\n"
                "\t\trc = qpnp_amoled_masked_write(chip, IBB_DUAL_PHASE_CTL(chip),\n"
                "\t\t\tIBB_DUAL_PHASE_CTL_MASK, val);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\treturn rc;\n"
                "\t}\n\n"
                "\tif (chip->ibb.force_ccm_mode) {\n"
                "\t\tval = STARTUP_PS_BIT | STEADY_STATE_PS_BIT;\n"
                "\t\trc = qpnp_amoled_write(chip, IBB_SMART_PS_CTL(chip), &val, 1);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\treturn rc;\n\n"
                "\t\tINIT_WORK(&chip->ibb_ccm_wa_work, qpnp_amoled_toggle_ps_ctl);\n"
                "\t}",
                "\tif (is_phase_ctrl_supported(&chip->ibb) && chip->ibb.single_phase) {\n"
                "\t\tval = FORCE_SINGLE_PHASE_BIT;\n\n"
                "\t\trc = qpnp_amoled_masked_write(chip, IBB_DUAL_PHASE_CTL(chip),\n"
                "\t\t\tIBB_DUAL_PHASE_CTL_MASK, val);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\treturn rc;\n"
                "\t}\n\n"
                "\tif (chip->ibb.force_ccm_mode) {\n"
                "\t\tval = STARTUP_PS_BIT | STEADY_STATE_PS_BIT;\n"
                "\t\trc = qpnp_amoled_write(chip, IBB_SMART_PS_CTL(chip), &val, 1);\n"
                "\t\tif (rc < 0)\n"
                "\t\t\treturn rc;\n\n"
                "\t\tINIT_WORK(&chip->ibb_ccm_wa_work, qpnp_amoled_toggle_ps_ctl);\n"
                "\t}\n\n"
                "\trc = qpnp_amoled_regulator_register(chip, IBB);\n"
                "\tif (rc < 0) {\n"
                '\t\tdev_err(chip->dev, "Failed to register IBB regulator rc=%d\\n",\n'
                "\t\t\trc);\n"
                "\t\treturn rc;\n"
                "\t}",
            ),
            (
                "\t\tif (!prop_addr) {\n"
                '\t\t\tpr_err("Couldn\'t get reg address\\n");\n'
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n\n"
                "\t\tbase = be32_to_cpu(*prop_addr);\n"
                "\t\trc = qpnp_amoled_read(chip, base + PERIPH_TYPE, val, 2);\n"
                "\t\tif (rc < 0) {\n"
                '\t\t\tpr_err("Couldn\'t read PERIPH_TYPE for base %x\\n", base);\n'
                "\t\t\treturn rc;\n"
                "\t\t}\n\n"
                "\t\tswitch (val[0]) {\n"
                "\t\tcase OLEDB_PERIPH_TYPE:\n"
                "\t\t\tchip->oledb_base = base;\n"
                "\t\t\tchip->oledb.vreg.node = temp;\n",
                "\t\tif (!prop_addr) {\n"
                '\t\t\tpr_err("Couldn\'t get reg address\\n");\n'
                "\t\t\tof_node_put(temp);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n\n"
                "\t\tbase = be32_to_cpu(*prop_addr);\n"
                "\t\trc = qpnp_amoled_read(chip, base + PERIPH_TYPE, val, 2);\n"
                "\t\tif (rc < 0) {\n"
                '\t\t\tpr_err("Couldn\'t read PERIPH_TYPE for base %x\\n", base);\n'
                "\t\t\tof_node_put(temp);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n\n"
                "\t\tswitch (val[0]) {\n"
                "\t\tcase OLEDB_PERIPH_TYPE:\n"
                "\t\t\tchip->oledb_base = base;\n"
                "\t\t\tof_node_put(chip->oledb.vreg.node);\n"
                "\t\t\tchip->oledb.vreg.node = of_node_get(temp);\n",
            ),
            (
                "\t\tcase AB_PERIPH_TYPE:\n"
                "\t\t\tchip->ab_base = base;\n"
                "\t\t\tchip->ab.vreg.node = temp;",
                "\t\tcase AB_PERIPH_TYPE:\n"
                "\t\t\tchip->ab_base = base;\n"
                "\t\t\tof_node_put(chip->ab.vreg.node);\n"
                "\t\t\tchip->ab.vreg.node = of_node_get(temp);",
            ),
            (
                "\t\tcase IBB_PERIPH_TYPE:\n"
                "\t\t\tchip->ibb_base = base;\n"
                "\t\t\tchip->ibb.subtype = val[1];\n"
                "\t\t\tchip->ibb.vreg.node = temp;",
                "\t\tcase IBB_PERIPH_TYPE:\n"
                "\t\t\tchip->ibb_base = base;\n"
                "\t\t\tchip->ibb.subtype = val[1];\n"
                "\t\t\tof_node_put(chip->ibb.vreg.node);\n"
                "\t\t\tchip->ibb.vreg.node = of_node_get(temp);",
            ),
            (
                "\t\tdefault:\n"
                '\t\t\tpr_err("Unknown peripheral type 0x%x\\n", val[0]);\n'
                "\t\t\treturn -EINVAL;",
                "\t\tdefault:\n"
                '\t\t\tpr_err("Unknown peripheral type 0x%x\\n", val[0]);\n'
                "\t\t\tof_node_put(temp);\n"
                "\t\t\treturn -EINVAL;",
            ),
            (
                "\trc = qpnp_amoled_hw_init(chip);\n"
                "\tif (rc < 0)\n"
                '\t\tdev_err(chip->dev, "Failed to initialize HW rc=%d\\n", rc);\n\n'
                "\tdevice_init_wakeup(chip->dev, true);\n\n"
                "error:\n"
                "\treturn rc;",
                "\trc = qpnp_amoled_hw_init(chip);\n"
                "\tif (rc < 0) {\n"
                '\t\tdev_err(chip->dev, "Failed to initialize HW rc=%d\\n", rc);\n'
                "\t\tgoto error;\n"
                "\t}\n\n"
                "\tdevice_init_wakeup(chip->dev, true);\n\n"
                "error:\n"
                "\tof_node_put(chip->oledb.vreg.node);\n"
                "\tchip->oledb.vreg.node = NULL;\n"
                "\tof_node_put(chip->ab.vreg.node);\n"
                "\tchip->ab.vreg.node = NULL;\n"
                "\tof_node_put(chip->ibb.vreg.node);\n"
                "\tchip->ibb.vreg.node = NULL;\n"
                "\treturn rc;",
            ),
            (
                "\tif (chip->ibb.force_ccm_mode)\n"
                "\t\tcancel_work_sync(&chip->ibb_ccm_wa_work);",
                "\tif (chip->ibb.force_ccm_mode &&\n"
                "\t    cancel_work_sync(&chip->ibb_ccm_wa_work))\n"
                "\t\tpm_relax(chip->dev);",
            ),
        ],
    )

    # 10. drivers/regulator/qpnp-lcdb-regulator.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/qpnp-lcdb-regulator.c",
        "/* COS17_R12_W5_QPNP_LCDB_FIX */",
        "qpnp-lcdb-regulator.c fix remove NULL deref, array OOBs, timeout, DT refs, logs",
        [
            (
                "\tif (rc < 0) {\n"
                '\t\tpr_err("Failed to disable lcdb rc= %d\\n", rc);\n'
                "\t\tgoto fail_enable;\n"
                "\t}",
                "\tif (rc < 0) {\n"
                "\t\t/* COS17_R12_W5_QPNP_LCDB_FIX */\n"
                '\t\tpr_err("Failed to enable lcdb rc=%d\\n", rc);\n'
                "\t\tgoto fail_enable;\n"
                "\t}",
            ),
            (
                "\tif (rc || !timeout) {\n"
                "\t\tif (!timeout) {\n"
                '\t\t\tpr_err("lcdb-vreg-ok status failed to change\\n");\n'
                "\t\t\trc = -ETIMEDOUT;\n"
                "\t\t}\n"
                "\t\tgoto fail_enable;\n"
                "\t}",
                "\tif (rc || timeout < 0) {\n"
                "\t\tif (timeout < 0) {\n"
                '\t\t\tpr_err("lcdb-vreg-ok status failed to change\\n");\n'
                "\t\t\trc = -ETIMEDOUT;\n"
                "\t\t}\n"
                "\t\tgoto fail_enable;\n"
                "\t}",
            ),
            (
                "\ti = 0;\n"
                "\twhile (ss_us >= soft_start_us[i])\n"
                "\t\ti++;\n"
                "\tval = ((i == 0) ? 0 : i - 1) & SOFT_START_MASK;\n\n"
                "\trc = qpnp_lcdb_masked_write(lcdb,\n"
                "\t\t\tlcdb->base + offset, SOFT_START_MASK, val);\n"
                "\tif (rc < 0)\n"
                '\t\tpr_err("Failed to write %s soft-start time %d rc=%d\\n",\n'
                '\t\t\t(type == LDO) ? "LDO" : "NCP", soft_start_us[i], rc);',
                "\ti = 0;\n"
                "\twhile (i < ARRAY_SIZE(soft_start_us) && ss_us >= soft_start_us[i])\n"
                "\t\ti++;\n"
                "\tval = ((i == 0) ? 0 : i - 1) & SOFT_START_MASK;\n\n"
                "\trc = qpnp_lcdb_masked_write(lcdb,\n"
                "\t\t\tlcdb->base + offset, SOFT_START_MASK, val);\n"
                "\tif (rc < 0)\n"
                '\t\tpr_err("Failed to write %s soft-start time %d rc=%d\\n",\n'
                '\t\t\t(type == LDO) ? "LDO" : "NCP", ss_us, rc);',
            ),
            (
                "\tstruct qpnp_lcdb *lcdb  = rdev_get_drvdata(rdev);\n\n"
                "\tlcdb->ldo.voltage_mv = min_uV / 1000;\n"
                "\tif (lcdb->voltage_step_ramp)\n"
                "\t\trc = qpnp_lcdb_set_voltage_step(lcdb,\n"
                "\t\t\tlcdb->ldo.prev_voltage_mv + VOLTAGE_STEP_MV, LDO);\n"
                "\telse\n"
                "\t\trc = qpnp_lcdb_set_voltage(lcdb, lcdb->ldo.voltage_mv, LDO);\n\n"
                "\tif (rc < 0)\n"
                '\t\tpr_err("Failed to set LDO voltage rc=%c\\n", rc);\n'
                "\telse\n"
                "\t\tlcdb->ldo.prev_voltage_mv = lcdb->ldo.voltage_mv;",
                "\tstruct qpnp_lcdb *lcdb  = rdev_get_drvdata(rdev);\n"
                "\tint prev_mv = lcdb->ldo.voltage_mv;\n\n"
                "\tlcdb->ldo.voltage_mv = min_uV / 1000;\n"
                "\tif (lcdb->voltage_step_ramp)\n"
                "\t\trc = qpnp_lcdb_set_voltage_step(lcdb,\n"
                "\t\t\tlcdb->ldo.prev_voltage_mv + VOLTAGE_STEP_MV, LDO);\n"
                "\telse\n"
                "\t\trc = qpnp_lcdb_set_voltage(lcdb, lcdb->ldo.voltage_mv, LDO);\n\n"
                "\tif (rc < 0) {\n"
                '\t\tpr_err("Failed to set LDO voltage rc=%d\\n", rc);\n'
                "\t\tlcdb->ldo.voltage_mv = prev_mv;\n"
                "\t} else {\n"
                "\t\tlcdb->ldo.prev_voltage_mv = lcdb->ldo.voltage_mv;\n"
                "\t}",
            ),
            (
                "\tstruct qpnp_lcdb *lcdb  = rdev_get_drvdata(rdev);\n\n"
                "\tlcdb->ncp.voltage_mv = min_uV / 1000;\n"
                "\tif (lcdb->voltage_step_ramp)\n"
                "\t\trc = qpnp_lcdb_set_voltage_step(lcdb,\n"
                "\t\t\tlcdb->ncp.prev_voltage_mv + VOLTAGE_STEP_MV, NCP);\n"
                "\telse\n"
                "\t\trc = qpnp_lcdb_set_voltage(lcdb, lcdb->ncp.voltage_mv, NCP);\n\n"
                "\tif (rc < 0)\n"
                '\t\tpr_err("Failed to set NCP voltage rc=%c\\n", rc);\n'
                "\telse\n"
                "\t\tlcdb->ncp.prev_voltage_mv = lcdb->ncp.voltage_mv;",
                "\tstruct qpnp_lcdb *lcdb  = rdev_get_drvdata(rdev);\n"
                "\tint prev_mv = lcdb->ncp.voltage_mv;\n\n"
                "\tlcdb->ncp.voltage_mv = min_uV / 1000;\n"
                "\tif (lcdb->voltage_step_ramp)\n"
                "\t\trc = qpnp_lcdb_set_voltage_step(lcdb,\n"
                "\t\t\tlcdb->ncp.prev_voltage_mv + VOLTAGE_STEP_MV, NCP);\n"
                "\telse\n"
                "\t\trc = qpnp_lcdb_set_voltage(lcdb, lcdb->ncp.voltage_mv, NCP);\n\n"
                "\tif (rc < 0) {\n"
                '\t\tpr_err("Failed to set NCP voltage rc=%d\\n", rc);\n'
                "\t\tlcdb->ncp.voltage_mv = prev_mv;\n"
                "\t} else {\n"
                "\t\tlcdb->ncp.prev_voltage_mv = lcdb->ncp.voltage_mv;\n"
                "\t}",
            ),
            (
                '\t\tpr_err("Invalid NCP voltage %dmv (min=%d max=%d)\\n",\n'
                "\t\t\tlcdb->ldo.voltage_mv, lcdb->min_voltage_mv, lcdb->max_voltage_mv);",
                '\t\tpr_err("Invalid NCP voltage %dmv (min=%d max=%d)\\n",\n'
                "\t\t\tlcdb->ncp.voltage_mv, lcdb->min_voltage_mv, lcdb->max_voltage_mv);",
            ),
            (
                "\tint rc = 0, i = 0;\n"
                "\tconst u32 *ncp_ilim, *dbc_ncp;\n"
                "\tu8 val = 0, pd_enable, ilim_ctl_reg, ilim_mask, ilim_sd_shift;\n\n"
                "\tif (lcdb->subtype == PM7325B) {\n"
                "\t\tpd_enable = (u8)PM7325B_EN_NCP_PULLDOWN_BIT;\n"
                "\t\tilim_ctl_reg = (u8)LCDB_NCP_ILIM_CTL1_REG;\n"
                "\t\tilim_mask = (u8)PM7325B_SET_NCP_ILIM_SD_MASK;\n"
                "\t\tilim_sd_shift = (u8)SET_LDO_ILIM_MASK_SD_SHIFT;\n"
                "\t\tncp_ilim = pm7325b_ncp_ilim_ma;\n"
                "\t\tdbc_ncp = ncp_dbc_us;\n"
                "\t} else {\n"
                "\t\tpd_enable = (u8)~NCP_DIS_PULLDOWN_BIT;\n"
                "\t\tilim_ctl_reg = (u8)LCDB_NCP_ILIM_CTL2_REG;\n"
                "\t\tilim_mask = (u8)SET_NCP_ILIM_MASK;\n"
                "\t\tilim_sd_shift = 0;\n"
                "\t\tncp_ilim = ncp_ilim_ma;\n"
                "\t\tdbc_ncp = dbc_us;\n"
                "\t}",
                "\tint rc = 0, i = 0, ncp_ilim_size;\n"
                "\tconst u32 *ncp_ilim, *dbc_ncp;\n"
                "\tu8 val = 0, pd_enable, ilim_ctl_reg, ilim_mask, ilim_sd_shift;\n\n"
                "\tif (lcdb->subtype == PM7325B) {\n"
                "\t\tpd_enable = (u8)PM7325B_EN_NCP_PULLDOWN_BIT;\n"
                "\t\tilim_ctl_reg = (u8)LCDB_NCP_ILIM_CTL1_REG;\n"
                "\t\tilim_mask = (u8)PM7325B_SET_NCP_ILIM_SD_MASK;\n"
                "\t\tilim_sd_shift = (u8)SET_LDO_ILIM_MASK_SD_SHIFT;\n"
                "\t\tncp_ilim = pm7325b_ncp_ilim_ma;\n"
                "\t\tncp_ilim_size = ARRAY_SIZE(pm7325b_ncp_ilim_ma);\n"
                "\t\tdbc_ncp = ncp_dbc_us;\n"
                "\t} else {\n"
                "\t\tpd_enable = (u8)~NCP_DIS_PULLDOWN_BIT;\n"
                "\t\tilim_ctl_reg = (u8)LCDB_NCP_ILIM_CTL2_REG;\n"
                "\t\tilim_mask = (u8)SET_NCP_ILIM_MASK;\n"
                "\t\tilim_sd_shift = 0;\n"
                "\t\tncp_ilim = ncp_ilim_ma;\n"
                "\t\tncp_ilim_size = ARRAY_SIZE(ncp_ilim_ma);\n"
                "\t\tdbc_ncp = dbc_us;\n"
                "\t}",
            ),
            (
                "\t\tif (lcdb->ncp.ilim_ma != -EINVAL) {\n"
                "\t\t\twhile (lcdb->ncp.ilim_ma >= ncp_ilim[i])\n"
                "\t\t\t\ti++;",
                "\t\tif (lcdb->ncp.ilim_ma != -EINVAL) {\n"
                "\t\t\twhile (i < ncp_ilim_size && lcdb->ncp.ilim_ma >= ncp_ilim[i])\n"
                "\t\t\t\ti++;",
            ),
            (
                '\t\t\t\tpr_err("Failed to configure NCP PD strength %s rc=%d\\n",\n'
                "\t\t\t\t\tlcdb->bst.pd_strength ?",
                '\t\t\t\tpr_err("Failed to configure BST PD strength %s rc=%d\\n",\n'
                "\t\t\t\t\tlcdb->bst.pd_strength ?",
            ),
            (
                "\tif (lcdb->sc_irq >= 0 && lcdb->subtype != PM660L) {",
                "\tif (lcdb->sc_irq > 0 && lcdb->subtype != PM660L) {",
            ),
            (
                "\tfor (i = 0; i < ARRAY_SIZE(pwrup_pwrdn_ms); i++) {\n"
                "\t\tif (val == pwrup_pwrdn_ms[i]) {\n"
                "\t\t\t*delay = i;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\treturn 0;",
                "\tfor (i = 0; i < ARRAY_SIZE(pwrup_pwrdn_ms); i++) {\n"
                "\t\tif (val == pwrup_pwrdn_ms[i]) {\n"
                "\t\t\t*delay = i;\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t}\n\n"
                '\tpr_err("Unsupported PWR_UP_DN_DLY val %d\\n", val);\n'
                "\treturn -EINVAL;",
            ),
            (
                "\tfor (i = 0; i < ARRAY_SIZE(pm7325b_p2_blk_ns); i++) {\n"
                "\t\tif (val == pm7325b_p2_blk_ns[i]) {\n"
                "\t\t\t*time = i;\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\treturn 0;",
                "\tfor (i = 0; i < ARRAY_SIZE(pm7325b_p2_blk_ns); i++) {\n"
                "\t\tif (val == pm7325b_p2_blk_ns[i]) {\n"
                "\t\t\t*time = i;\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t}\n\n"
                '\tpr_err("Unsupported P2_BLK_TIME val %d\\n", val);\n'
                "\treturn -EINVAL;",
            ),
            (
                "\t\tif (rc < 0) {\n"
                '\t\t\tpr_err("Failed to read label rc=%d\\n", rc);\n'
                "\t\t\treturn rc;\n"
                "\t\t}\n\n"
                '\t\tif (!strcmp(label, "ldo")) {\n'
                "\t\t\tlcdb->ldo.node = temp;\n"
                "\t\t\trc = qpnp_lcdb_ldo_dt_init(lcdb);\n"
                '\t\t} else if (!strcmp(label, "ncp")) {\n'
                "\t\t\tlcdb->ncp.node = temp;\n"
                "\t\t\trc = qpnp_lcdb_ncp_dt_init(lcdb);\n"
                '\t\t} else if (!strcmp(label, "bst")) {\n'
                "\t\t\tlcdb->bst.node = temp;\n"
                "\t\t\trc = qpnp_lcdb_bst_dt_init(lcdb);\n"
                "\t\t} else {\n"
                '\t\t\tpr_err("Failed to identify label %s\\n", label);\n'
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tif (rc < 0) {\n"
                '\t\t\tpr_err("Failed to register %s module\\n", label);\n'
                "\t\t\treturn rc;\n"
                "\t\t}",
                "\t\tif (rc < 0) {\n"
                '\t\t\tpr_err("Failed to read label rc=%d\\n", rc);\n'
                "\t\t\tof_node_put(temp);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n\n"
                '\t\tif (!strcmp(label, "ldo")) {\n'
                "\t\t\tof_node_put(lcdb->ldo.node);\n"
                "\t\t\tlcdb->ldo.node = of_node_get(temp);\n"
                "\t\t\trc = qpnp_lcdb_ldo_dt_init(lcdb);\n"
                '\t\t} else if (!strcmp(label, "ncp")) {\n'
                "\t\t\tof_node_put(lcdb->ncp.node);\n"
                "\t\t\tlcdb->ncp.node = of_node_get(temp);\n"
                "\t\t\trc = qpnp_lcdb_ncp_dt_init(lcdb);\n"
                '\t\t} else if (!strcmp(label, "bst")) {\n'
                "\t\t\tof_node_put(lcdb->bst.node);\n"
                "\t\t\tlcdb->bst.node = of_node_get(temp);\n"
                "\t\t\trc = qpnp_lcdb_bst_dt_init(lcdb);\n"
                "\t\t} else {\n"
                '\t\t\tpr_err("Failed to identify label %s\\n", label);\n'
                "\t\t\tof_node_put(temp);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tif (rc < 0) {\n"
                '\t\t\tpr_err("Failed to register %s module\\n", label);\n'
                "\t\t\tof_node_put(temp);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
            ),
            (
                '\trc = of_property_read_u32(node, "qcom,pwrup-config", &lcdb->pwrup_config);\n'
                "\tif (!rc && lcdb->pwrup_config > PWRUP_CONFIG_MAX) {\n"
                '\t\tpr_err("Invalid pwrup config %d, max=%d\\n",\n'
                "\t\t\tlcdb->pwrup_config, PWRUP_CONFIG_MAX);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                '\trc = of_property_read_u32(node, "qcom,pwrup-config", &tmp);\n'
                "\tif (!rc) {\n"
                "\t\tif (tmp > PWRUP_CONFIG_MAX) {\n"
                '\t\t\tpr_err("Invalid pwrup config %u, max=%d\\n",\n'
                "\t\t\t\ttmp, PWRUP_CONFIG_MAX);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tlcdb->pwrup_config = tmp;\n"
                "\t}",
            ),
            (
                "\tlcdb->regmap = dev_get_regmap(pdev->dev.parent, NULL);\n"
                "\tif (!lcdb->regmap) {\n"
                '\t\tpr_err("Failed to get the regmap handle rc=%d\\n", rc);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tlcdb->subtype = (u8)(long)of_device_get_match_data(&pdev->dev);\n"
                "\tlcdb->dev = &pdev->dev;\n"
                "\tlcdb->pdev = pdev;\n"
                "\tdev_id = of_match_device(lcdb->dev->driver->of_match_table, lcdb->dev);",
                "\tlcdb->regmap = dev_get_regmap(pdev->dev.parent, NULL);\n"
                "\tif (!lcdb->regmap) {\n"
                '\t\tpr_err("Failed to get the regmap handle rc=%d\\n", -EINVAL);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tlcdb->subtype = (u8)(long)of_device_get_match_data(&pdev->dev);\n"
                "\tlcdb->dev = &pdev->dev;\n"
                "\tlcdb->pdev = pdev;\n"
                "\tplatform_set_drvdata(pdev, lcdb);\n"
                "\tdev_id = of_match_device(lcdb->dev->driver->of_match_table, lcdb->dev);",
            ),
            (
                "\trc = qpnp_lcdb_parse_dt(lcdb);\n"
                "\tif (rc < 0) {\n"
                '\t\tpr_err("Failed to parse dt rc=%d\\n", rc);\n'
                "\t\treturn rc;\n"
                "\t}\n\n"
                "\trc = qpnp_lcdb_hw_init(lcdb);\n"
                "\tif (rc < 0)\n"
                '\t\tpr_err("Failed to initialize LCDB module rc=%d\\n", rc);\n'
                "\telse\n"
                '\t\tpr_info("LCDB module: %s successfully registered! lcdb_en=%d ldo_voltage=%dmV ncp_voltage=%dmV bst_voltage=%dmV\\n",\n'
                "\t\t\tdev_id->compatible, lcdb->lcdb_enabled, lcdb->ldo.voltage_mv,\n"
                "\t\t\tlcdb->ncp.voltage_mv, lcdb->bst.voltage_mv);\n\n"
                "\treturn rc;\n"
                "}\n\n"
                "static int qpnp_lcdb_regulator_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qpnp_lcdb *lcdb = dev_get_drvdata(&pdev->dev);\n\n"
                "\tmutex_destroy(&lcdb->lcdb_mutex);",
                "\trc = qpnp_lcdb_parse_dt(lcdb);\n"
                "\tif (rc < 0) {\n"
                '\t\tpr_err("Failed to parse dt rc=%d\\n", rc);\n'
                "\t\tgoto out_put_nodes;\n"
                "\t}\n\n"
                "\trc = qpnp_lcdb_hw_init(lcdb);\n"
                "\tif (rc < 0)\n"
                '\t\tpr_err("Failed to initialize LCDB module rc=%d\\n", rc);\n'
                "\telse\n"
                '\t\tpr_info("LCDB module: %s successfully registered! lcdb_en=%d ldo_voltage=%dmV ncp_voltage=%dmV bst_voltage=%dmV\\n",\n'
                '\t\t\tdev_id ? dev_id->compatible : "unknown", lcdb->lcdb_enabled,\n'
                "\t\t\tlcdb->ldo.voltage_mv, lcdb->ncp.voltage_mv, lcdb->bst.voltage_mv);\n\n"
                "out_put_nodes:\n"
                "\tof_node_put(lcdb->ldo.node);\n"
                "\tlcdb->ldo.node = NULL;\n"
                "\tof_node_put(lcdb->ncp.node);\n"
                "\tlcdb->ncp.node = NULL;\n"
                "\tof_node_put(lcdb->bst.node);\n"
                "\tlcdb->bst.node = NULL;\n"
                "\treturn rc;\n"
                "}\n\n"
                "static int qpnp_lcdb_regulator_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct qpnp_lcdb *lcdb = dev_get_drvdata(&pdev->dev);\n\n"
                "\tif (!lcdb)\n"
                "\t\treturn 0;\n\n"
                "\tmutex_destroy(&lcdb->lcdb_mutex);",
            ),
        ],
    )

    # 11. drivers/regulator/rpmh-regulator.c (critical power rails)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/regulator/rpmh-regulator.c",
        "/* COS17_R12_W5_RPMH_FIX */",
        "rpmh-regulator.c fix cmd[i].wait OOB, mV vs uV unit, qcom,set errno, DT refcount, bounds",
        [
            (
                "#include <linux/kernel.h>",
                "#include <linux/kernel.h>\n"
                "#include <linux/limits.h> /* COS17_R12_W5_RPMH_FIX */",
            ),
            (
                "\tvalid = sent_mask;\n"
                "\tfirst = true;\n"
                "\tfor (i = 0; i < max_reg_index; i++) {\n"
                "\t\tif (valid & BIT(i)) {\n"
                '\t\t\tpos += scnprintf(buf + pos, buflen - pos, "%s%s=%u",\n'
                '\t\t\t\t\t(first ? "" : ", "), param_name[i],\n'
                "\t\t\t\t\tcurrent_req->reg[i]);\n"
                "\t\t\tfirst = false;\n"
                "\t\t\tif (aggr_vreg->regulator_type\n"
                "\t\t\t\t== RPMH_REGULATOR_TYPE_ARC\n"
                "\t\t\t    && i == RPMH_REGULATOR_REG_ARC_LEVEL)\n"
                "\t\t\t\tpos += scnprintf(buf + pos, buflen - pos,\n"
                '\t\t\t\t\t" (vlvl=%u)",\n'
                "\t\t\t\t\taggr_vreg->level[current_req->reg[i]]);\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tvalid = prev_req->valid & ~sent_mask;\n\n"
                "\tif (valid)\n"
                '\t\tpos += scnprintf(buf + pos, buflen - pos, "; prev: ");\n'
                "\tfirst = true;\n"
                "\tfor (i = 0; i < max_reg_index; i++) {\n"
                "\t\tif (valid & BIT(i)) {\n"
                '\t\t\tpos += scnprintf(buf + pos, buflen - pos, "%s%s=%u",\n'
                '\t\t\t\t\t(first ? "" : ", "), param_name[i],\n'
                "\t\t\t\t\tcurrent_req->reg[i]);\n"
                "\t\t\tfirst = false;\n"
                "\t\t\tif (aggr_vreg->regulator_type\n"
                "\t\t\t\t== RPMH_REGULATOR_TYPE_ARC\n"
                "\t\t\t    && i == RPMH_REGULATOR_REG_ARC_LEVEL)\n"
                "\t\t\t\tpos += scnprintf(buf + pos, buflen - pos,\n"
                '\t\t\t\t\t" (vlvl=%u)",\n'
                "\t\t\t\t\taggr_vreg->level[current_req->reg[i]]);\n"
                "\t\t}\n"
                "\t}",
                "\tvalid = sent_mask;\n"
                "\tfirst = true;\n"
                "\tfor (i = 0; i < max_reg_index; i++) {\n"
                "\t\tif (valid & BIT(i)) {\n"
                '\t\t\tpos += scnprintf(buf + pos, buflen - pos, "%s%s=%u",\n'
                '\t\t\t\t\t(first ? "" : ", "), param_name[i],\n'
                "\t\t\t\t\tcurrent_req->reg[i]);\n"
                "\t\t\tfirst = false;\n"
                "\t\t\tif (aggr_vreg->regulator_type\n"
                "\t\t\t\t== RPMH_REGULATOR_TYPE_ARC\n"
                "\t\t\t    && i == RPMH_REGULATOR_REG_ARC_LEVEL\n"
                "\t\t\t    && current_req->reg[i] < ARRAY_SIZE(aggr_vreg->level))\n"
                "\t\t\t\tpos += scnprintf(buf + pos, buflen - pos,\n"
                '\t\t\t\t\t" (vlvl=%u)",\n'
                "\t\t\t\t\taggr_vreg->level[current_req->reg[i]]);\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tvalid = prev_req->valid & ~sent_mask;\n\n"
                "\tif (valid)\n"
                '\t\tpos += scnprintf(buf + pos, buflen - pos, "; prev: ");\n'
                "\tfirst = true;\n"
                "\tfor (i = 0; i < max_reg_index; i++) {\n"
                "\t\tif (valid & BIT(i)) {\n"
                '\t\t\tpos += scnprintf(buf + pos, buflen - pos, "%s%s=%u",\n'
                '\t\t\t\t\t(first ? "" : ", "), param_name[i],\n'
                "\t\t\t\t\tprev_req->reg[i]);\n"
                "\t\t\tfirst = false;\n"
                "\t\t\tif (aggr_vreg->regulator_type\n"
                "\t\t\t\t== RPMH_REGULATOR_TYPE_ARC\n"
                "\t\t\t    && i == RPMH_REGULATOR_REG_ARC_LEVEL\n"
                "\t\t\t    && prev_req->reg[i] < ARRAY_SIZE(aggr_vreg->level))\n"
                "\t\t\t\tpos += scnprintf(buf + pos, buflen - pos,\n"
                '\t\t\t\t\t" (vlvl=%u)",\n'
                "\t\t\t\t\taggr_vreg->level[prev_req->reg[i]]);\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                "\tmax_reg_index = rpmh_regulator_get_max_reg_index(aggr_vreg);\n"
                "\t/*\n"
                "\t * Perform max aggregration of each register value across all regulators",
                "\tmax_reg_index = rpmh_regulator_get_max_reg_index(aggr_vreg);\n"
                "\tif (max_reg_index < 0)\n"
                "\t\treturn;\n"
                "\t/*\n"
                "\t * Perform max aggregration of each register value across all regulators",
            ),
            (
                "\tmax_reg_index = rpmh_regulator_get_max_reg_index(aggr_vreg);\n\n"
                "\trpmh_regulator_aggregate_requests(aggr_vreg, &req_active, &req_sleep);",
                "\tmax_reg_index = rpmh_regulator_get_max_reg_index(aggr_vreg);\n"
                "\tif (max_reg_index < 0)\n"
                "\t\treturn max_reg_index;\n\n"
                "\trpmh_regulator_aggregate_requests(aggr_vreg, &req_active, &req_sleep);",
            ),
            (
                "\t\t\tfor (i = 0; i < j; i++)\n"
                "\t\t\t\tcmd[j].wait = false;",
                "\t\t\tfor (i = 0; i < j; i++)\n"
                "\t\t\t\tcmd[i].wait = false;",
            ),
            (
                "\tmv = DIV_ROUND_UP(min_uv, 1000);\n"
                "\tif (mv * 1000 > max_uv) {\n"
                '\t\tvreg_err(vreg, "no set points available in range %d-%d uV\\n",\n'
                "\t\t\tmin_uv, max_uv);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tmutex_lock(&vreg->aggr_vreg->lock);\n\n"
                "\tprev_voltage\n"
                "\t     = rpmh_regulator_set_reg(vreg, RPMH_REGULATOR_REG_VRM_VOLTAGE, mv);\n"
                "\trpmh_regulator_check_param_max(vreg->aggr_vreg,\n"
                "\t\t\t\tRPMH_REGULATOR_REG_VRM_VOLTAGE, max_uv);",
                "\tif (min_uv < 0 || min_uv > max_uv) {\n"
                '\t\tvreg_err(vreg, "invalid voltage range %d-%d uV\\n",\n'
                "\t\t\tmin_uv, max_uv);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tmv = DIV_ROUND_UP((u32)min_uv, 1000U);\n"
                "\tif (mv > INT_MAX / 1000 || mv * 1000 > max_uv) {\n"
                '\t\tvreg_err(vreg, "no set points available in range %d-%d uV\\n",\n'
                "\t\t\tmin_uv, max_uv);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tmutex_lock(&vreg->aggr_vreg->lock);\n\n"
                "\tprev_voltage\n"
                "\t     = rpmh_regulator_set_reg(vreg, RPMH_REGULATOR_REG_VRM_VOLTAGE, mv);\n"
                "\trpmh_regulator_check_param_max(vreg->aggr_vreg,\n"
                "\t\t\t\tRPMH_REGULATOR_REG_VRM_VOLTAGE, max_uv / 1000);",
            ),
            (
                "\tif (!of_find_property(node, prop, &len))\n"
                "\t\treturn 0;\n\n"
                "\tlen /= sizeof(u32);",
                "\tif (!of_find_property(node, prop, &len))\n"
                "\t\treturn 0;\n\n"
                "\tif (len < (int)sizeof(u32))\n"
                "\t\treturn 0;\n\n"
                "\tlen /= sizeof(u32);",
            ),
            (
                "\t\tif (rc) {\n"
                '\t\t\taggr_vreg_err(aggr_vreg, "could not read regulator-name property, rc=%d\\n",\n'
                "\t\t\t\trc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
                "\t\tif (rc) {\n"
                '\t\t\taggr_vreg_err(aggr_vreg, "could not read regulator-name property, rc=%d\\n",\n'
                "\t\t\t\trc);\n"
                "\t\t\tof_node_put(node);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
            ),
            (
                "\t} else if (!(set & RPMH_REGULATOR_SET_ALL)) {\n"
                '\t\tvreg_err(vreg, "qcom,set=%u property is invalid\\n", set);\n'
                "\t\treturn rc;\n"
                "\t}",
                "\t} else if (!(set & RPMH_REGULATOR_SET_ALL)) {\n"
                '\t\tvreg_err(vreg, "qcom,set=%u property is invalid\\n", set);\n'
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
        ],
    )

    # 12. drivers/pinctrl/qcom/pinctrl-msm.c (hardirq / raw_spinlock safe)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/pinctrl/qcom/pinctrl-msm.c",
        "/* COS17_R12_W5_PINCTRL_MSM_FIX */",
        "pinctrl-msm.c atomic-safe bounds, NULL guards, dir_conn lock, probe/remove unwind",
        [
            (
                "\tg = &pctrl->soc->groups[group];\n"
                "\tmask = GENMASK(g->mux_bit + order_base_2(g->nfuncs) - 1, g->mux_bit);",
                "\t/* COS17_R12_W5_PINCTRL_MSM_FIX */\n"
                "\tg = &pctrl->soc->groups[group];\n"
                "\tif (!g->nfuncs || !g->funcs)\n"
                "\t\treturn -EINVAL;\n"
                "\tmask = GENMASK(g->mux_bit + order_base_2(g->nfuncs) - 1, g->mux_bit);",
            ),
            (
                "\tfor (i = 0; i < len; i++)\n"
                "\t\tset_bit(tmp[i], valid_mask);",
                "\tfor (i = 0; i < len; i++) {\n"
                "\t\tif (tmp[i] < ngpios)\n"
                "\t\t\tset_bit(tmp[i], valid_mask);\n"
                "\t}",
            ),
            (
                "\tint i, n_dir_conns = pctrl->n_dir_conns;\n\n"
                "\tfor (i = n_dir_conns; i > 0; i--) {\n"
                "\t\tdc = &pctrl->soc->dir_conn[i];\n"
                "\t\tif (dc->gpio == d->hwirq && !add) {\n"
                "\t\t\t*irq = dc->irq;\n"
                "\t\t\tdc->gpio = -1;\n"
                "\t\t\treturn n_dir_conns - i;\n"
                "\t\t}\n\n"
                "\t\tif (dc->gpio == -1 && add) {\n"
                "\t\t\tdc->gpio = (int)d->hwirq;\n"
                "\t\t\t*irq = dc->irq;\n"
                "\t\t\treturn n_dir_conns - i;\n"
                "\t\t}\n"
                "\t}",
                "\tint i, n_dir_conns = pctrl->n_dir_conns;\n"
                "\tunsigned long flags;\n\n"
                "\tif (!pctrl->soc->dir_conn)\n"
                "\t\treturn -EBUSY;\n\n"
                "\traw_spin_lock_irqsave(&pctrl->lock, flags);\n"
                "\tfor (i = n_dir_conns; i > 0; i--) {\n"
                "\t\tdc = &pctrl->soc->dir_conn[i];\n"
                "\t\tif (dc->gpio == d->hwirq && !add) {\n"
                "\t\t\t*irq = dc->irq;\n"
                "\t\t\tdc->gpio = -1;\n"
                "\t\t\traw_spin_unlock_irqrestore(&pctrl->lock, flags);\n"
                "\t\t\treturn n_dir_conns - i;\n"
                "\t\t}\n\n"
                "\t\tif (dc->gpio == -1 && add) {\n"
                "\t\t\tdc->gpio = (int)d->hwirq;\n"
                "\t\t\t*irq = dc->irq;\n"
                "\t\t\traw_spin_unlock_irqrestore(&pctrl->lock, flags);\n"
                "\t\t\treturn n_dir_conns - i;\n"
                "\t\t}\n"
                "\t}\n"
                "\traw_spin_unlock_irqrestore(&pctrl->lock, flags);",
            ),
            (
                "\t} else {\n"
                "\t\tBUG();\n"
                "\t}",
                "\t} else {\n"
                "\t\traw_spin_unlock_irqrestore(&pctrl->lock, flags);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\t\t\tirq_pin = irq_find_mapping(gc->irq.domain, i);\n"
                "\t\t\tgeneric_handle_irq(irq_pin);\n"
                "\t\t\thandled++;",
                "\t\t\tirq_pin = irq_find_mapping(gc->irq.domain, i);\n"
                "\t\t\tif (irq_pin) {\n"
                "\t\t\t\tgeneric_handle_irq(irq_pin);\n"
                "\t\t\t\thandled++;\n"
                "\t\t\t}",
            ),
            (
                "\t\tfor (i = 0; skip && i < pctrl->soc->nwakeirq_map; i++) {\n"
                "\t\t\tgpio = pctrl->soc->wakeirq_map[i].gpio;\n"
                "\t\t\tset_bit(gpio, pctrl->skip_wake_irqs);\n"
                "\t\t}\n\n"
                "\t\tif (pctrl->soc->no_wake_gpios) {\n"
                "\t\t\tfor (i = 0; i < pctrl->soc->n_no_wake_gpios; i++) {\n"
                "\t\t\t\tgpio = pctrl->soc->no_wake_gpios[i];\n"
                "\t\t\t\tif (test_bit(gpio, pctrl->skip_wake_irqs)) {\n"
                "\t\t\t\t\tclear_bit(gpio, pctrl->skip_wake_irqs);\n"
                "\t\t\t\t\tmsm_gpio_mpm_wake_set(gpio, false);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}",
                "\t\tfor (i = 0; skip && i < pctrl->soc->nwakeirq_map; i++) {\n"
                "\t\t\tgpio = pctrl->soc->wakeirq_map[i].gpio;\n"
                "\t\t\tif (gpio < MAX_NR_GPIO)\n"
                "\t\t\t\tset_bit(gpio, pctrl->skip_wake_irqs);\n"
                "\t\t}\n\n"
                "\t\tif (pctrl->soc->no_wake_gpios) {\n"
                "\t\t\tfor (i = 0; i < pctrl->soc->n_no_wake_gpios; i++) {\n"
                "\t\t\t\tgpio = pctrl->soc->no_wake_gpios[i];\n"
                "\t\t\t\tif (gpio < MAX_NR_GPIO &&\n"
                "\t\t\t\t    test_bit(gpio, pctrl->skip_wake_irqs)) {\n"
                "\t\t\t\t\tclear_bit(gpio, pctrl->skip_wake_irqs);\n"
                "\t\t\t\t\tmsm_gpio_mpm_wake_set(gpio, false);\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "static void msm_ps_hold_poweroff(void)\n"
                "{\n"
                "\tmsm_ps_hold_restart(&poweroff_pctrl->restart_nb, 0, NULL);\n"
                "}",
                "static void msm_ps_hold_poweroff(void)\n"
                "{\n"
                "\tif (!poweroff_pctrl)\n"
                "\t\treturn;\n"
                "\tmsm_ps_hold_restart(&poweroff_pctrl->restart_nb, 0, NULL);\n"
                "}",
            ),
            (
                "\t\t\tif (register_restart_handler(&pctrl->restart_nb))\n"
                "\t\t\t\tdev_err(pctrl->dev,\n"
                '\t\t\t\t\t"failed to setup restart handler.\\n");',
                "\t\t\tif (register_restart_handler(&pctrl->restart_nb)) {\n"
                "\t\t\t\tdev_err(pctrl->dev,\n"
                '\t\t\t\t\t"failed to setup restart handler.\\n");\n'
                "\t\t\t\tpctrl->restart_nb.notifier_call = NULL;\n"
                "\t\t\t}",
            ),
            (
                "int msm_qup_write(u32 mode, u32 val)\n"
                "{\n"
                "\tint i;\n"
                "\tstruct pinctrl_qup *regs = msm_pinctrl_data->soc->qup_regs;\n"
                "\tint num_regs =  msm_pinctrl_data->soc->nqup_regs;",
                "int msm_qup_write(u32 mode, u32 val)\n"
                "{\n"
                "\tint i, num_regs;\n"
                "\tstruct pinctrl_qup *regs;\n\n"
                "\tif (!msm_pinctrl_data || !msm_pinctrl_data->soc ||\n"
                "\t    !msm_pinctrl_data->regs[0])\n"
                "\t\treturn -ENOENT;\n\n"
                "\tregs = msm_pinctrl_data->soc->qup_regs;\n"
                "\tnum_regs = msm_pinctrl_data->soc->nqup_regs;\n"
                "\tif (!regs)\n"
                "\t\treturn -ENOENT;",
            ),
            (
                "int msm_qup_read(unsigned int mode)\n"
                "{\n"
                "\tint i, val;\n"
                "\tstruct pinctrl_qup *regs = msm_pinctrl_data->soc->qup_regs;\n"
                "\tint num_regs =  msm_pinctrl_data->soc->nqup_regs;",
                "int msm_qup_read(unsigned int mode)\n"
                "{\n"
                "\tint i, val, num_regs;\n"
                "\tstruct pinctrl_qup *regs;\n\n"
                "\tif (!msm_pinctrl_data || !msm_pinctrl_data->soc ||\n"
                "\t    !msm_pinctrl_data->regs[0])\n"
                "\t\treturn -ENOENT;\n\n"
                "\tregs = msm_pinctrl_data->soc->qup_regs;\n"
                "\tnum_regs = msm_pinctrl_data->soc->nqup_regs;\n"
                "\tif (!regs)\n"
                "\t\treturn -ENOENT;",
            ),
            (
                "int msm_spare_write(int spare_reg, u32 val)\n"
                "{\n"
                "\tu32 offset;\n"
                "\tconst struct msm_spare_tlmm *regs = msm_pinctrl_data->soc->spare_regs;\n"
                "\tint num_regs =  msm_pinctrl_data->soc->nspare_regs;\n\n"
                "\tif (!regs || spare_reg >= num_regs)\n"
                "\t\treturn -ENOENT;",
                "int msm_spare_write(int spare_reg, u32 val)\n"
                "{\n"
                "\tu32 offset;\n"
                "\tconst struct msm_spare_tlmm *regs;\n"
                "\tint num_regs;\n\n"
                "\tif (!msm_pinctrl_data || !msm_pinctrl_data->soc ||\n"
                "\t    !msm_pinctrl_data->regs[0])\n"
                "\t\treturn -ENOENT;\n\n"
                "\tregs = msm_pinctrl_data->soc->spare_regs;\n"
                "\tnum_regs = msm_pinctrl_data->soc->nspare_regs;\n\n"
                "\tif (!regs || spare_reg < 0 || spare_reg >= num_regs)\n"
                "\t\treturn -ENOENT;",
            ),
            (
                "int msm_spare_read(int spare_reg)\n"
                "{\n"
                "\tu32 offset, val;\n"
                "\tconst struct msm_spare_tlmm *regs = msm_pinctrl_data->soc->spare_regs;\n"
                "\tint num_regs =  msm_pinctrl_data->soc->nspare_regs;\n\n"
                "\tif (!regs || spare_reg >= num_regs)\n"
                "\t\treturn -ENOENT;",
                "int msm_spare_read(int spare_reg)\n"
                "{\n"
                "\tu32 offset, val;\n"
                "\tconst struct msm_spare_tlmm *regs;\n"
                "\tint num_regs;\n\n"
                "\tif (!msm_pinctrl_data || !msm_pinctrl_data->soc ||\n"
                "\t    !msm_pinctrl_data->regs[0])\n"
                "\t\treturn -ENOENT;\n\n"
                "\tregs = msm_pinctrl_data->soc->spare_regs;\n"
                "\tnum_regs = msm_pinctrl_data->soc->nspare_regs;\n\n"
                "\tif (!regs || spare_reg < 0 || spare_reg >= num_regs)\n"
                "\t\treturn -ENOENT;",
            ),
            (
                "\tg = &msm_pinctrl_data->soc->groups[gpio];\n"
                "\tif (g->wake_bit == -1)\n"
                "\t\treturn -ENOENT;",
                "\tif (!msm_pinctrl_data || !msm_pinctrl_data->soc ||\n"
                "\t    !msm_pinctrl_data->soc->groups ||\n"
                "\t    gpio >= msm_pinctrl_data->soc->ngroups)\n"
                "\t\treturn -ENOENT;\n\n"
                "\tg = &msm_pinctrl_data->soc->groups[gpio];\n"
                "\tif (g->wake_bit == -1 || !msm_pinctrl_data->regs[g->tile])\n"
                "\t\treturn -ENOENT;",
            ),
            (
                "\tmsm_pinctrl_data = pctrl = devm_kzalloc(&pdev->dev, sizeof(*pctrl),\n"
                "\t\t\t\t\t\tGFP_KERNEL);\n"
                "\tif (!pctrl)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tpctrl->dev = &pdev->dev;\n"
                "\tpctrl->soc = soc_data;\n"
                "\tpctrl->chip = msm_gpio_template;\n\n"
                "\traw_spin_lock_init(&pctrl->lock);\n\n"
                "\tif (soc_data->tiles) {\n"
                "\t\tfor (i = 0; i < soc_data->ntiles; i++) {\n"
                "\t\t\tres = platform_get_resource_byname(pdev, IORESOURCE_MEM,\n"
                "\t\t\t\t\t\t\t   soc_data->tiles[i]);\n"
                "\t\t\tpctrl->regs[i] = devm_ioremap_resource(&pdev->dev, res);\n"
                "\t\t\tif (IS_ERR(pctrl->regs[i]))\n"
                "\t\t\t\treturn PTR_ERR(pctrl->regs[i]);\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tres = platform_get_resource(pdev, IORESOURCE_MEM, 0);\n"
                "\t\tpctrl->regs[0] = devm_ioremap_resource(&pdev->dev, res);\n"
                "\t\tif (IS_ERR(pctrl->regs[0]))\n"
                "\t\t\treturn PTR_ERR(pctrl->regs[0]);\n"
                "\t}\n\n"
                "\tpctrl->mpm_wake_ctl = of_property_read_bool(pdev->dev.of_node,\n"
                '\t\t\t\t\t"qcom,tlmm-mpm-wake-control");\n\n'
                "\tmsm_pinctrl_setup_pm_reset(pctrl);\n\n"
                "\tpctrl->irq = platform_get_irq(pdev, 0);\n"
                "\tif (pctrl->irq < 0)\n"
                "\t\treturn pctrl->irq;\n\n"
                "\tpctrl->desc.owner = THIS_MODULE;\n"
                "\tpctrl->desc.pctlops = &msm_pinctrl_ops;\n"
                "\tpctrl->desc.pmxops = &msm_pinmux_ops;\n"
                "\tpctrl->desc.confops = &msm_pinconf_ops;\n"
                "\tpctrl->desc.name = dev_name(&pdev->dev);\n"
                "\tpctrl->desc.pins = pctrl->soc->pins;\n"
                "\tpctrl->desc.npins = pctrl->soc->npins;\n\n"
                "\tpctrl->pctrl = devm_pinctrl_register(&pdev->dev, &pctrl->desc, pctrl);\n"
                "\tif (IS_ERR(pctrl->pctrl)) {\n"
                '\t\tdev_err(&pdev->dev, "Couldn\'t register pinctrl driver\\n");\n'
                "\t\treturn PTR_ERR(pctrl->pctrl);\n"
                "\t}\n\n"
                "\tret = msm_gpio_init(pctrl);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                "\tnum_irq = platform_irq_count(pdev);\n\n"
                "\tfor (i = 1; i < num_irq; i++) {\n"
                "\t\tstruct msm_dir_conn *dc = &soc_data->dir_conn[i];\n\n"
                "\t\tirq = platform_get_irq(pdev, i);\n"
                "\t\tdc->irq = irq;\n"
                "\t\t__irq_set_handler(irq, msm_gpio_dirconn_handler, false, NULL);\n"
                "\t\tirq_set_irq_type(irq, IRQ_TYPE_EDGE_RISING);\n"
                "\t\tpctrl->n_dir_conns++;\n"
                "\t}\n\n"
                "\tplatform_set_drvdata(pdev, pctrl);\n\n"
                '\tdev_dbg(&pdev->dev, "Probed Qualcomm pinctrl driver\\n");\n\n'
                "\treturn 0;",
                "\tif (soc_data->tiles && soc_data->ntiles > MAX_NR_TILES)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tpctrl = devm_kzalloc(&pdev->dev, sizeof(*pctrl), GFP_KERNEL);\n"
                "\tif (!pctrl)\n"
                "\t\treturn -ENOMEM;\n"
                "\tmsm_pinctrl_data = pctrl;\n\n"
                "\tpctrl->dev = &pdev->dev;\n"
                "\tpctrl->soc = soc_data;\n"
                "\tpctrl->chip = msm_gpio_template;\n\n"
                "\traw_spin_lock_init(&pctrl->lock);\n\n"
                "\tif (soc_data->tiles) {\n"
                "\t\tfor (i = 0; i < soc_data->ntiles; i++) {\n"
                "\t\t\tres = platform_get_resource_byname(pdev, IORESOURCE_MEM,\n"
                "\t\t\t\t\t\t\t   soc_data->tiles[i]);\n"
                "\t\t\tpctrl->regs[i] = devm_ioremap_resource(&pdev->dev, res);\n"
                "\t\t\tif (IS_ERR(pctrl->regs[i])) {\n"
                "\t\t\t\tret = PTR_ERR(pctrl->regs[i]);\n"
                "\t\t\t\tgoto err_cleanup;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tres = platform_get_resource(pdev, IORESOURCE_MEM, 0);\n"
                "\t\tpctrl->regs[0] = devm_ioremap_resource(&pdev->dev, res);\n"
                "\t\tif (IS_ERR(pctrl->regs[0])) {\n"
                "\t\t\tret = PTR_ERR(pctrl->regs[0]);\n"
                "\t\t\tgoto err_cleanup;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tpctrl->mpm_wake_ctl = of_property_read_bool(pdev->dev.of_node,\n"
                '\t\t\t\t\t"qcom,tlmm-mpm-wake-control");\n\n'
                "\tmsm_pinctrl_setup_pm_reset(pctrl);\n\n"
                "\tpctrl->irq = platform_get_irq(pdev, 0);\n"
                "\tif (pctrl->irq < 0) {\n"
                "\t\tret = pctrl->irq;\n"
                "\t\tgoto err_cleanup;\n"
                "\t}\n\n"
                "\tpctrl->desc.owner = THIS_MODULE;\n"
                "\tpctrl->desc.pctlops = &msm_pinctrl_ops;\n"
                "\tpctrl->desc.pmxops = &msm_pinmux_ops;\n"
                "\tpctrl->desc.confops = &msm_pinconf_ops;\n"
                "\tpctrl->desc.name = dev_name(&pdev->dev);\n"
                "\tpctrl->desc.pins = pctrl->soc->pins;\n"
                "\tpctrl->desc.npins = pctrl->soc->npins;\n\n"
                "\tpctrl->pctrl = devm_pinctrl_register(&pdev->dev, &pctrl->desc, pctrl);\n"
                "\tif (IS_ERR(pctrl->pctrl)) {\n"
                '\t\tdev_err(&pdev->dev, "Couldn\'t register pinctrl driver\\n");\n'
                "\t\tret = PTR_ERR(pctrl->pctrl);\n"
                "\t\tgoto err_cleanup;\n"
                "\t}\n\n"
                "\tret = msm_gpio_init(pctrl);\n"
                "\tif (ret)\n"
                "\t\tgoto err_cleanup;\n\n"
                "\tnum_irq = platform_irq_count(pdev);\n\n"
                "\tfor (i = 1; soc_data->dir_conn && i < num_irq; i++) {\n"
                "\t\tstruct msm_dir_conn *dc = &soc_data->dir_conn[i];\n\n"
                "\t\tirq = platform_get_irq(pdev, i);\n"
                "\t\tif (irq < 0) {\n"
                '\t\t\tdev_warn(&pdev->dev,\n'
                '\t\t\t\t "failed to get dir_conn irq %d: %d\\n", i, irq);\n'
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t\tdc->irq = irq;\n"
                "\t\t__irq_set_handler(irq, msm_gpio_dirconn_handler, false, NULL);\n"
                "\t\tirq_set_irq_type(irq, IRQ_TYPE_EDGE_RISING);\n"
                "\t\tpctrl->n_dir_conns++;\n"
                "\t}\n\n"
                "\tplatform_set_drvdata(pdev, pctrl);\n\n"
                '\tdev_dbg(&pdev->dev, "Probed Qualcomm pinctrl driver\\n");\n\n'
                "\treturn 0;\n\n"
                "err_cleanup:\n"
                "\tif (pctrl->restart_nb.notifier_call)\n"
                "\t\tunregister_restart_handler(&pctrl->restart_nb);\n"
                "\tif (poweroff_pctrl == pctrl) {\n"
                "\t\tif (pm_power_off == msm_ps_hold_poweroff)\n"
                "\t\t\tpm_power_off = NULL;\n"
                "\t\tpoweroff_pctrl = NULL;\n"
                "\t}\n"
                "\tif (msm_pinctrl_data == pctrl)\n"
                "\t\tmsm_pinctrl_data = NULL;\n"
                "\treturn ret;",
            ),
            (
                "int msm_pinctrl_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct msm_pinctrl *pctrl = platform_get_drvdata(pdev);\n\n"
                "\tgpiochip_remove(&pctrl->chip);\n\n"
                "\tunregister_restart_handler(&pctrl->restart_nb);\n\n"
                "\treturn 0;\n"
                "}",
                "int msm_pinctrl_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct msm_pinctrl *pctrl = platform_get_drvdata(pdev);\n\n"
                "\tif (!pctrl)\n"
                "\t\treturn 0;\n\n"
                "\tgpiochip_remove(&pctrl->chip);\n\n"
                "\tif (pctrl->restart_nb.notifier_call)\n"
                "\t\tunregister_restart_handler(&pctrl->restart_nb);\n"
                "\tif (poweroff_pctrl == pctrl) {\n"
                "\t\tif (pm_power_off == msm_ps_hold_poweroff)\n"
                "\t\t\tpm_power_off = NULL;\n"
                "\t\tpoweroff_pctrl = NULL;\n"
                "\t}\n"
                "\tif (msm_pinctrl_data == pctrl)\n"
                "\t\tmsm_pinctrl_data = NULL;\n\n"
                "\treturn 0;\n"
                "}",
            ),
        ],
    )

    # 13. drivers/pinctrl/qcom/pinctrl-spmi-gpio.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/pinctrl/qcom/pinctrl-spmi-gpio.c",
        "/* COS17_R12_W5_SPMI_GPIO_FIX */",
        "pinctrl-spmi-gpio.c fix atest underflow, of_xlate/probe/dbg_show bounds",
        [
            (
                "\tpad->function = function;\n\n"
                "\tif (pad->analog_pass)\n"
                "\t\tval = PMIC_GPIO_MODE_ANALOG_PASS_THRU;\n"
                "\telse if (pad->output_enabled && pad->input_enabled)\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_INPUT_OUTPUT;\n"
                "\telse if (pad->output_enabled)\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_OUTPUT;\n"
                "\telse\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_INPUT;\n\n"
                "\tif (pad->lv_mv_type) {\n"
                "\t\tret = pmic_gpio_write(state, pad,\n"
                "\t\t\t\tPMIC_GPIO_REG_MODE_CTL, val);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n\n"
                "\t\tval = pad->atest - 1;",
                "\t/* COS17_R12_W5_SPMI_GPIO_FIX */\n"
                "\tpad->function = function;\n\n"
                "\tif (pad->analog_pass)\n"
                "\t\tval = PMIC_GPIO_MODE_ANALOG_PASS_THRU;\n"
                "\telse if (pad->output_enabled && pad->input_enabled)\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_INPUT_OUTPUT;\n"
                "\telse if (pad->output_enabled)\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_OUTPUT;\n"
                "\telse\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_INPUT;\n\n"
                "\tif (pad->lv_mv_type) {\n"
                "\t\tret = pmic_gpio_write(state, pad,\n"
                "\t\t\t\tPMIC_GPIO_REG_MODE_CTL, val);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n\n"
                "\t\tval = pad->atest ? pad->atest - 1 : 0;",
            ),
            (
                "\tret = pmic_gpio_write(state, pad, PMIC_GPIO_REG_DIG_IN_CTL, val);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n\n"
                "\tif (pad->analog_pass)\n"
                "\t\tval = PMIC_GPIO_MODE_ANALOG_PASS_THRU;\n"
                "\telse if (pad->output_enabled && pad->input_enabled)\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_INPUT_OUTPUT;\n"
                "\telse if (pad->output_enabled)\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_OUTPUT;\n"
                "\telse\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_INPUT;\n\n"
                "\tif (pad->lv_mv_type) {\n"
                "\t\tret = pmic_gpio_write(state, pad,\n"
                "\t\t\t\tPMIC_GPIO_REG_MODE_CTL, val);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n\n"
                "\t\tval = pad->atest - 1;",
                "\tret = pmic_gpio_write(state, pad, PMIC_GPIO_REG_DIG_IN_CTL, val);\n"
                "\tif (ret < 0)\n"
                "\t\treturn ret;\n\n"
                "\tif (pad->analog_pass)\n"
                "\t\tval = PMIC_GPIO_MODE_ANALOG_PASS_THRU;\n"
                "\telse if (pad->output_enabled && pad->input_enabled)\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_INPUT_OUTPUT;\n"
                "\telse if (pad->output_enabled)\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_OUTPUT;\n"
                "\telse\n"
                "\t\tval = PMIC_GPIO_MODE_DIGITAL_INPUT;\n\n"
                "\tif (pad->lv_mv_type) {\n"
                "\t\tret = pmic_gpio_write(state, pad,\n"
                "\t\t\t\tPMIC_GPIO_REG_MODE_CTL, val);\n"
                "\t\tif (ret < 0)\n"
                "\t\t\treturn ret;\n\n"
                "\t\tval = pad->atest ? pad->atest - 1 : 0;",
            ),
            (
                '\t\tseq_printf(s, " %-7s", pmic_gpio_functions[function]);\n'
                '\t\tseq_printf(s, " vin-%d", pad->power_source);\n'
                '\t\tseq_printf(s, " %-27s", biases[pad->pullup]);\n'
                '\t\tseq_printf(s, " %-10s", buffer_types[pad->buffer_type]);',
                '\t\tseq_printf(s, " %-7s",\n'
                "\t\t\t(function >= 0 &&\n"
                "\t\t\t function < (int)ARRAY_SIZE(pmic_gpio_functions))\n"
                '\t\t\t\t? pmic_gpio_functions[function] : "unknown");\n'
                '\t\tseq_printf(s, " vin-%d", pad->power_source);\n'
                '\t\tseq_printf(s, " %-27s",\n'
                "\t\t\tpad->pullup < ARRAY_SIZE(biases)\n"
                '\t\t\t\t? biases[pad->pullup] : "unknown");\n'
                '\t\tseq_printf(s, " %-10s",\n'
                "\t\t\tpad->buffer_type < ARRAY_SIZE(buffer_types)\n"
                '\t\t\t\t? buffer_types[pad->buffer_type] : "unknown");',
            ),
            (
                "\tif (flags)\n"
                "\t\t*flags = gpio_desc->args[1];\n\n"
                "\treturn gpio_desc->args[0] - PMIC_GPIO_PHYSICAL_OFFSET;",
                "\tif (gpio_desc->args[0] < PMIC_GPIO_PHYSICAL_OFFSET ||\n"
                "\t    gpio_desc->args[0] >= PMIC_GPIO_PHYSICAL_OFFSET + chip->ngpio)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (flags)\n"
                "\t\t*flags = gpio_desc->args[1];\n\n"
                "\treturn gpio_desc->args[0] - PMIC_GPIO_PHYSICAL_OFFSET;",
            ),
            (
                "\tnpins = (uintptr_t) device_get_match_data(&pdev->dev);\n\n"
                "\tstate = devm_kzalloc(dev, sizeof(*state), GFP_KERNEL);\n"
                "\tif (!state)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tplatform_set_drvdata(pdev, state);\n\n"
                "\tstate->dev = &pdev->dev;\n"
                "\tstate->map = dev_get_regmap(dev->parent, NULL);\n"
                "\tparent_spmi_dev = to_spmi_device(dev->parent);",
                "\tnpins = (uintptr_t) device_get_match_data(&pdev->dev);\n"
                "\tif (npins <= 0 || npins > (int)ARRAY_SIZE(pmic_gpio_groups))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!dev->parent)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tstate = devm_kzalloc(dev, sizeof(*state), GFP_KERNEL);\n"
                "\tif (!state)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tplatform_set_drvdata(pdev, state);\n\n"
                "\tstate->dev = &pdev->dev;\n"
                "\tstate->map = dev_get_regmap(dev->parent, NULL);\n"
                "\tif (!state->map)\n"
                "\t\treturn -ENODEV;\n"
                "\tparent_spmi_dev = to_spmi_device(dev->parent);",
            ),
        ],
    )

    # 14. drivers/pinctrl/qcom/pinctrl-spmi-mpp.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/pinctrl/qcom/pinctrl-spmi-mpp.c",
        "/* COS17_R12_W5_SPMI_MPP_FIX */",
        "pinctrl-spmi-mpp.c fix dtest decode/range, probe/of_xlate/dbg_show bounds",
        [
            (
                "\t\tcase PMIC_MPP_CONF_DTEST_SELECTOR:\n"
                "\t\t\tpad->dtest = arg;\n"
                "\t\t\tbreak;",
                "\t\t/* COS17_R12_W5_SPMI_MPP_FIX */\n"
                "\t\tcase PMIC_MPP_CONF_DTEST_SELECTOR:\n"
                "\t\t\tif (arg > 4)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tpad->dtest = arg;\n"
                "\t\t\tbreak;",
            ),
            (
                '\t\tseq_printf(s, " %-7s", pmic_mpp_functions[pad->function]);\n'
                '\t\tseq_printf(s, " vin-%d", pad->power_source);\n'
                '\t\tseq_printf(s, " %d", pad->aout_level);\n'
                "\t\tif (pad->has_pullup)\n"
                '\t\t\tseq_printf(s, " %-8s", biases[pad->pullup]);',
                '\t\tseq_printf(s, " %-7s",\n'
                "\t\t\tpad->function < ARRAY_SIZE(pmic_mpp_functions)\n"
                '\t\t\t\t? pmic_mpp_functions[pad->function] : "unknown");\n'
                '\t\tseq_printf(s, " vin-%d", pad->power_source);\n'
                '\t\tseq_printf(s, " %d", pad->aout_level);\n'
                "\t\tif (pad->has_pullup)\n"
                '\t\t\tseq_printf(s, " %-8s",\n'
                "\t\t\t\tpad->pullup < ARRAY_SIZE(biases)\n"
                '\t\t\t\t\t? biases[pad->pullup] : "unknown");',
            ),
            (
                "\tif (flags)\n"
                "\t\t*flags = gpio_desc->args[1];\n\n"
                "\treturn gpio_desc->args[0] - PMIC_MPP_PHYSICAL_OFFSET;",
                "\tif (gpio_desc->args[0] < PMIC_MPP_PHYSICAL_OFFSET ||\n"
                "\t    gpio_desc->args[0] >= PMIC_MPP_PHYSICAL_OFFSET + chip->ngpio)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tif (flags)\n"
                "\t\t*flags = gpio_desc->args[1];\n\n"
                "\treturn gpio_desc->args[0] - PMIC_MPP_PHYSICAL_OFFSET;",
            ),
            (
                "\tif (sel >= PMIC_MPP_SELECTOR_DTEST_FIRST)\n"
                "\t\tpad->dtest = sel + 1;",
                "\tif (sel >= PMIC_MPP_SELECTOR_DTEST_FIRST)\n"
                "\t\tpad->dtest = sel - PMIC_MPP_SELECTOR_DTEST_FIRST + 1;",
            ),
            (
                "\tBUG_ON(npins > ARRAY_SIZE(pmic_mpp_groups));\n\n"
                "\tstate = devm_kzalloc(dev, sizeof(*state), GFP_KERNEL);\n"
                "\tif (!state)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tplatform_set_drvdata(pdev, state);\n\n"
                "\tstate->dev = &pdev->dev;\n"
                "\tstate->map = dev_get_regmap(dev->parent, NULL);",
                "\tif (npins > (int)ARRAY_SIZE(pmic_mpp_groups))\n"
                "\t\treturn -EINVAL;\n"
                "\tif (!dev->parent)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tstate = devm_kzalloc(dev, sizeof(*state), GFP_KERNEL);\n"
                "\tif (!state)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tplatform_set_drvdata(pdev, state);\n\n"
                "\tstate->dev = &pdev->dev;\n"
                "\tstate->map = dev_get_regmap(dev->parent, NULL);\n"
                "\tif (!state->map)\n"
                "\t\treturn -ENODEV;",
            ),
        ],
    )

    # 15. drivers/pinctrl/qcom/pinctrl-lahaina.c
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/pinctrl/qcom/pinctrl-lahaina.c",
        "/* COS17_R12_W5_LAHAINA_FIX */",
        "pinctrl-lahaina.c validate no-wake-gpios property length and use devm_kcalloc",
        [
            (
                "\tlength = length / sizeof(u32);\n\n"
                "\tno_wake_gpios = devm_kzalloc(&pdev->dev, length * sizeof(uint32_t), GFP_KERNEL);",
                "\t/* COS17_R12_W5_LAHAINA_FIX */\n"
                "\tif (length <= 0 || length % sizeof(u32))\n"
                "\t\treturn -EINVAL;\n\n"
                "\tlength /= sizeof(u32);\n\n"
                "\tno_wake_gpios = devm_kcalloc(&pdev->dev, length,\n"
                "\t\t\t\t     sizeof(*no_wake_gpios), GFP_KERNEL);",
            ),
        ],
    )
