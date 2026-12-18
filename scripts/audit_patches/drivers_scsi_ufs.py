"""Per-folder kernel audit patches for drivers/scsi/ufs."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/scsi/ufs."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/scsi/ufs/ufs-qcom.c",
        "/* COS17_UFS_QCOM_QOS_LEAK_FIX */",
        "ufs-qcom.c release group_node refcounts and prior qcg->votes on ufs_qcom_qos_init error paths",
        [
            (
                '\t\tif (!cpumask_subset(&qcg->mask, cpu_possible_mask)) {\n'
                '\t\t\tdev_err(dev, "Invalid group mask\\n");\n'
                "\t\t\tgoto out_err;\n"
                "\t\t}\n\n"
                '\t\terr = of_property_count_u32_elems(group_node, "vote");\n'
                "\t\tif (err <= 0) {\n"
                '\t\t\tdev_err(dev, "1 vote is needed, bailing out: %d\\n",\n'
                "\t\t\t\terr);\n"
                "\t\t\tgoto out_err;\n"
                "\t\t}\n"
                "\t\tqcg->votes = kmalloc(sizeof(*qcg->votes) * err, GFP_KERNEL);\n"
                "\t\tif (!qcg->votes)\n"
                "\t\t\tgoto out_err;\n"
                "\t\tfor (i = 0; i < err; i++) {\n"
                '\t\t\tif (of_property_read_u32_index(group_node, "vote", i,\n'
                "\t\t\t\t\t\t       &qcg->votes[i]))\n"
                "\t\t\t\tgoto out_vote_err;\n"
                "\t\t}\n"
                '\t\tdev_dbg(dev, "%s: qcg: 0x%08x\\n", __func__, qcg);\n'
                "\t\tqcg->host = host;\n"
                "\t\t++qcg;\n"
                "\t}\n"
                "\tif (ufs_qcom_setup_qos(hba))\n"
                "\t\tgoto out_vote_err;\n"
                "\treturn;\n"
                "out_vote_err:\n"
                "\tfor (i = 0, qcg = qr->qcg; i < qr->num_groups; i++, qcg++)\n"
                "\t\tkfree(qcg->votes);\n"
                "out_err:\n"
                "\tkfree(qr->qcg);",
                "\t\tif (!cpumask_subset(&qcg->mask, cpu_possible_mask)) {\n"
                '\t\t\tdev_err(dev, "Invalid group mask\\n");\n'
                "\t\t\tof_node_put(group_node); /* COS17_UFS_QCOM_QOS_LEAK_FIX */\n"
                "\t\t\tgoto out_vote_err;\n"
                "\t\t}\n\n"
                '\t\terr = of_property_count_u32_elems(group_node, "vote");\n'
                "\t\tif (err <= 0) {\n"
                '\t\t\tdev_err(dev, "1 vote is needed, bailing out: %d\\n",\n'
                "\t\t\t\terr);\n"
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
                "\t\t\t\t\t\t       &qcg->votes[i])) {\n"
                "\t\t\t\tof_node_put(group_node);\n"
                "\t\t\t\tgoto out_vote_err;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                '\t\tdev_dbg(dev, "%s: qcg: 0x%08x\\n", __func__, qcg);\n'
                "\t\tqcg->host = host;\n"
                "\t\t++qcg;\n"
                "\t}\n"
                "\tif (ufs_qcom_setup_qos(hba))\n"
                "\t\tgoto out_vote_err;\n"
                "\treturn;\n"
                "out_vote_err:\n"
                "\tfor (i = 0, qcg = qr->qcg; i < qr->num_groups; i++, qcg++)\n"
                "\t\tkfree(qcg->votes);\n"
                "\tkfree(qr->qcg);",
            ),
        ],
    )
