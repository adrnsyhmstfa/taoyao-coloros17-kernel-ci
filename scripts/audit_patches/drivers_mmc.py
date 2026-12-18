"""Per-folder kernel audit patches for drivers/mmc."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/mmc."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/mmc/host/sdhci-msm.c",
        "/* COS17_SDHCI_MSM_QOS_DT_PUT_FIX */",
        "sdhci-msm.c release group_node DT refcounts on sdhci_msm_qos_init error paths",
        [
            (
                "\t\tqcg->mask.bits[0] = mask;\n"
                "\t\tif (!cpumask_subset(&qcg->mask, cpu_possible_mask)) {\n"
                '\t\t\tdev_err(&pdev->dev, "Invalid group mask\\n");\n'
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\n"
                '\t\terr = of_property_count_u32_elems(group_node, "vote");\n'
                "\t\tif (err <= 0) {\n"
                '\t\t\tdev_err(&pdev->dev, "1 vote is needed, bailing out\\n");\n'
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\t\tqcg->votes = kmalloc(sizeof(*qcg->votes) * err, GFP_KERNEL);\n"
                "\t\tif (!qcg->votes)\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\tfor (i = 0; i < err; i++) {\n"
                '\t\t\tif (of_property_read_u32_index(group_node, "vote", i,\n'
                "\t\t\t\t\t\t&qcg->votes[i]))\n"
                "\t\t\t\tgoto out_vote_err;\n"
                "\t\t}\n",
                "\t\tqcg->mask.bits[0] = mask;\n"
                "\t\tif (!cpumask_subset(&qcg->mask, cpu_possible_mask)) { /* COS17_SDHCI_MSM_QOS_DT_PUT_FIX */\n"
                '\t\t\tdev_err(&pdev->dev, "Invalid group mask\\n");\n'
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\n"
                '\t\terr = of_property_count_u32_elems(group_node, "vote");\n'
                "\t\tif (err <= 0) {\n"
                '\t\t\tdev_err(&pdev->dev, "1 vote is needed, bailing out\\n");\n'
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\t\tqcg->votes = kmalloc(sizeof(*qcg->votes) * err, GFP_KERNEL);\n"
                "\t\tif (!qcg->votes) {\n"
                "\t\t\tof_node_put(group_node);\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                "\t\tfor (i = 0; i < err; i++) {\n"
                '\t\t\tif (of_property_read_u32_index(group_node, "vote", i,\n'
                "\t\t\t\t\t\t&qcg->votes[i])) {\n"
                "\t\t\t\tof_node_put(group_node);\n"
                "\t\t\t\tgoto out_vote_err;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
        ],
    )
