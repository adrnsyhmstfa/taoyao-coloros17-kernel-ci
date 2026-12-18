"""Per-folder kernel audit patches for drivers/cpuidle."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/cpuidle."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/cpuidle/lpm-levels-of.c",
        "/* COS17_LPM_OF_REFCOUNT_FIX */",
        "lpm-levels-of.c release of_get_cpu_node refcounts and widen index to signed int",
        [
            (
                "\twhile (cpu_node) {\n"
                "\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\tif (of_get_cpu_node(cpu, NULL) == cpu_node) {\n"
                "\t\t\t\tcpumask_set_cpu(cpu, mask);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tof_node_put(cpu_node);\n"
                "\t\tcpu_node = of_parse_phandle(node, \"qcom,cpu\", idx++);\n"
                "\t}\n",
                "\twhile (cpu_node) {\n"
                "\t\tfor_each_possible_cpu(cpu) {\n"
                "\t\t\tstruct device_node *cpun = of_get_cpu_node(cpu, NULL); /* COS17_LPM_OF_REFCOUNT_FIX */\n"
                "\n"
                "\t\t\tif (cpun == cpu_node) {\n"
                "\t\t\t\tof_node_put(cpun);\n"
                "\t\t\t\tcpumask_set_cpu(cpu, mask);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tof_node_put(cpun);\n"
                "\t\t}\n"
                "\t\tof_node_put(cpu_node);\n"
                "\t\tcpu_node = of_parse_phandle(node, \"qcom,cpu\", idx++);\n"
                "\t}\n",
            ),
            (
                "\tuint32_t rimps_threshold = 0;\n"
                "\tuint32_t index;\n",
                "\tuint32_t rimps_threshold = 0;\n"
                "\tint index;\n",
            ),
        ],
    )
