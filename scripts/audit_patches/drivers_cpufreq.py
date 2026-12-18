"""Per-folder kernel audit patches for drivers/cpufreq."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/cpufreq."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/cpufreq/qcom-cpufreq-hw.c",
        "/* COS17_QCOM_CPUFREQ_IOREMAP_NULL_FIX */",
        "qcom-cpufreq-hw.c check !base instead of IS_ERR(base) on devm_ioremap failure",
        [
            (
                "\t\t\tbase = devm_ioremap(dev, reg, size);\n"
                "\t\t\tif (IS_ERR(base)) {\n"
                "\t\t\t\tdev_err(dev, \"Failed to map base %d domain-%d\\n\",\n"
                "\t\t\t\t\t\ti, index);\n"
                "\t\t\t\treturn PTR_ERR(base);\n"
                "\t\t\t}\n",
                "\t\t\tbase = devm_ioremap(dev, reg, size);\n"
                "\t\t\tif (!base) { /* COS17_QCOM_CPUFREQ_IOREMAP_NULL_FIX */\n"
                "\t\t\t\tdev_err(dev, \"Failed to map base %d domain-%d\\n\",\n"
                "\t\t\t\t\t\ti, index);\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/cpufreq/cpufreq.c",
        "/* COS17_CPUFREQ_ONLINE_ERR_RET_FIX */",
        "cpufreq.c set negative error codes before out_destroy_policy in cpufreq_online",
        [
            (
                "\t\tpolicy->min_freq_req = kzalloc(2 * sizeof(*policy->min_freq_req),\n"
                "\t\t\t\t\t       GFP_KERNEL);\n"
                "\t\tif (!policy->min_freq_req)\n"
                "\t\t\tgoto out_destroy_policy;\n",
                "\t\tpolicy->min_freq_req = kzalloc(2 * sizeof(*policy->min_freq_req),\n"
                "\t\t\t\t\t       GFP_KERNEL);\n"
                "\t\tif (!policy->min_freq_req) { /* COS17_CPUFREQ_ONLINE_ERR_RET_FIX */\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto out_destroy_policy;\n"
                "\t\t}\n",
            ),
            (
                "\tif (cpufreq_driver->get && has_target()) {\n"
                "\t\tpolicy->cur = cpufreq_driver->get(policy->cpu);\n"
                "\t\tif (!policy->cur) {\n"
                "\t\t\tpr_err(\"%s: ->get() failed\\n\", __func__);\n"
                "\t\t\tgoto out_destroy_policy;\n"
                "\t\t}\n"
                "\t}\n",
                "\tif (cpufreq_driver->get && has_target()) {\n"
                "\t\tpolicy->cur = cpufreq_driver->get(policy->cpu);\n"
                "\t\tif (!policy->cur) {\n"
                "\t\t\tpr_err(\"%s: ->get() failed\\n\", __func__);\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\t\tgoto out_destroy_policy;\n"
                "\t\t}\n"
                "\t}\n",
            ),
        ],
    )
