"""Per-folder kernel audit patches for drivers/platform."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/platform."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/sps/sps.c",
        "/* COS17_SPS_BAM_ERR_FIX */",
        "sps.c fix double mutex_unlock on -EEXIST and virt_addr ioremap leak on OOM",
        [
            (
                "\tif (bam != NULL) {\n"
                "\t\tmutex_unlock(&sps->lock);\n"
                "\t\tSPS_ERR(sps, \"sps:BAM is already registered: %pa\\n\",\n"
                "\t\t\t\t&bam->props.phys_addr);\n"
                "\t\tresult = -EEXIST;\n"
                "\t\tbam = NULL;   /* Avoid error clean-up kfree(bam) */\n"
                "\t\tgoto exit_err;\n"
                "\t}\n",
                "\tif (bam != NULL) {\n"
                "\t\t/* exit_err already releases sps->lock */\n"
                "\t\tSPS_ERR(sps, \"sps:BAM is already registered: %pa\\n\",\n"
                "\t\t\t\t&bam->props.phys_addr);\n"
                "\t\tresult = -EEXIST;\n"
                "\t\tbam = NULL;   /* Avoid error clean-up kfree(bam) */\n"
                "\t\tgoto exit_err;\n"
                "\t}\n",
            ),
            (
                "\tif (result) {\n"
                "\t\tif (bam != NULL) {\n"
                "\t\t\tif (virt_addr != NULL)\n"
                "\t\t\t\tiounmap(bam->props.virt_addr);\n"
                "\t\t\tkfree(bam);\n"
                "\t\t}\n"
                "\n"
                "\t\treturn result;\n"
                "\t}\n",
                "\tif (result) {\n"
                "\t\t/* COS17_SPS_BAM_ERR_FIX */\n"
                "\t\tif (virt_addr != NULL)\n"
                "\t\t\tiounmap(virt_addr);\n"
                "\t\tkfree(bam);\n"
                "\n"
                "\t\treturn result;\n"
                "\t}\n",
            ),
        ],
    )

    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/platform/msm/msm-geni-se.c",
        "/* COS17_GENI_SE_PUT_DEV_FIX */",
        "msm-geni-se.c guard NULL drvdata and release pdev refcount in geni_se_remove_earlycon_icc_vote",
        [
            (
                "\t\tpdev = of_find_device_by_node(child);\n"
                "\t\tif (!pdev)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tgeni_se_dev = platform_get_drvdata(pdev);\n"
                "\t\tret = geni_se_rmv_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "\n"
                "\t\tif (ret)\n"
                "\t\t\tdev_err(dev, \"%s: Error %d during bus_bw_update\\n\", __func__,\n"
                "\t\t\t\t\tret);\n",
                "\t\tpdev = of_find_device_by_node(child);\n"
                "\t\tif (!pdev)\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tgeni_se_dev = platform_get_drvdata(pdev);\n"
                "\t\tif (!geni_se_dev) { /* COS17_GENI_SE_PUT_DEV_FIX */\n"
                "\t\t\tput_device(&pdev->dev);\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n"
                "\t\tret = geni_se_rmv_ab_ib(geni_se_dev, &geni_se_dev->wrapper_rsc);\n"
                "\t\tput_device(&pdev->dev);\n"
                "\n"
                "\t\tif (ret)\n"
                "\t\t\tdev_err(dev, \"%s: Error %d during bus_bw_update\\n\", __func__,\n"
                "\t\t\t\t\tret);\n",
            ),
        ],
    )
