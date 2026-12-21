"""Round 13 Wave 1: deep semantic audit fixes for Qualcomm PCIe controllers.

Scope (3 compiled .o, 10,785 LOC):
  FIXED (3 .c, 39 findings):
    - drivers/pci/controller/dwc/pcie-qcom.c (Q1-Q5; preserves COS17_PCIE_QCOM_PM_LEAK_FIX)
    - drivers/pci/controller/pci-msm-msi.c (M1-M9)
    - drivers/pci/controller/pci-msm.c (F1-F25; preserves COS17_PCI_MSM_I2C_OF_PUT_FIX,
      COS17_PCI_MSM_PROBE_MUTEX_FIX, COS17_PCI_MSM_LIST_SAFE_FIX)

Verified compatible with yupik-pcie.dtsi (pcie0 PHY 0x1000, dm_core 0xf1d,
elbi 0xa8, boot-option = 0x1, 32 QGIC MSIs).
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 13 Wave 1 audit patches to Qualcomm PCIe drivers."""

    # 1. drivers/pci/controller/dwc/pcie-qcom.c (Q1-Q5)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/pci/controller/dwc/pcie-qcom.c",
        "/* COS17_R13_W1_PCIE_QCOM_FIX */",
        "pcie-qcom.c fix reset unwind, pipe_clk double-enable, ops NULL check, pm_runtime_put_sync",
        [
            # Q1: qcom_pcie_init_2_1_0 unwind clocks/regulators on reset deassert failure
            (
                "\tret = reset_control_deassert(res->phy_reset);\n"
                "\tif (ret) {\n"
                '\t\tdev_err(dev, "cannot deassert phy reset\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n\n"
                "\tret = reset_control_deassert(res->pci_reset);\n"
                "\tif (ret) {\n"
                '\t\tdev_err(dev, "cannot deassert pci reset\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n\n"
                "\tret = reset_control_deassert(res->por_reset);\n"
                "\tif (ret) {\n"
                '\t\tdev_err(dev, "cannot deassert por reset\\n");\n'
                "\t\treturn ret;\n"
                "\t}\n\n"
                "\tret = reset_control_deassert(res->axi_reset);\n"
                "\tif (ret) {\n"
                '\t\tdev_err(dev, "cannot deassert axi reset\\n");\n'
                "\t\treturn ret;\n"
                "\t}",
                "\t/* COS17_R13_W1_PCIE_QCOM_FIX */\n"
                "\tret = reset_control_deassert(res->phy_reset);\n"
                "\tif (ret) {\n"
                '\t\tdev_err(dev, "cannot deassert phy reset\\n");\n'
                "\t\tgoto err_deassert_ahb;\n"
                "\t}\n\n"
                "\tret = reset_control_deassert(res->pci_reset);\n"
                "\tif (ret) {\n"
                '\t\tdev_err(dev, "cannot deassert pci reset\\n");\n'
                "\t\tgoto err_deassert_ahb;\n"
                "\t}\n\n"
                "\tret = reset_control_deassert(res->por_reset);\n"
                "\tif (ret) {\n"
                '\t\tdev_err(dev, "cannot deassert por reset\\n");\n'
                "\t\tgoto err_deassert_ahb;\n"
                "\t}\n\n"
                "\tret = reset_control_deassert(res->axi_reset);\n"
                "\tif (ret) {\n"
                '\t\tdev_err(dev, "cannot deassert axi reset\\n");\n'
                "\t\tgoto err_deassert_ahb;\n"
                "\t}",
            ),
            # Q4: qcom_pcie_init_2_3_3 re-assert deasserted resets on failure
            (
                "\tfor (i = 0; i < ARRAY_SIZE(res->rst); i++) {\n"
                "\t\tret = reset_control_deassert(res->rst[i]);\n"
                "\t\tif (ret) {\n"
                '\t\t\tdev_err(dev, "reset #%d deassert failed (%d)\\n", i,\n'
                "\t\t\t\tret);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}",
                "\tfor (i = 0; i < ARRAY_SIZE(res->rst); i++) {\n"
                "\t\tret = reset_control_deassert(res->rst[i]);\n"
                "\t\tif (ret) {\n"
                '\t\t\tdev_err(dev, "reset #%d deassert failed (%d)\\n", i,\n'
                "\t\t\t\tret);\n"
                "\t\t\twhile (i--)\n"
                "\t\t\t\treset_control_assert(res->rst[i]);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}",
            ),
            # Q2: qcom_pcie_init_2_7_0 fix assert log typo and drop premature pipe_clk enable
            (
                "\tret = reset_control_assert(res->pci_reset);\n"
                "\tif (ret < 0) {\n"
                '\t\tdev_err(dev, "cannot deassert pci reset\\n");\n'
                "\t\tgoto err_disable_clocks;\n"
                "\t}\n\n"
                "\tmsleep(10);\n\n"
                "\tret = reset_control_deassert(res->pci_reset);\n"
                "\tif (ret < 0) {\n"
                '\t\tdev_err(dev, "cannot deassert pci reset\\n");\n'
                "\t\tgoto err_assert_resets;\n"
                "\t}\n\n"
                "\tret = clk_prepare_enable(res->pipe_clk);\n"
                "\tif (ret) {\n"
                '\t\tdev_err(dev, "cannot prepare/enable pipe clock\\n");\n'
                "\t\tgoto err_assert_resets;\n"
                "\t}",
                "\tret = reset_control_assert(res->pci_reset);\n"
                "\tif (ret < 0) {\n"
                '\t\tdev_err(dev, "cannot assert pci reset\\n");\n'
                "\t\tgoto err_disable_clocks;\n"
                "\t}\n\n"
                "\tmsleep(10);\n\n"
                "\tret = reset_control_deassert(res->pci_reset);\n"
                "\tif (ret < 0) {\n"
                '\t\tdev_err(dev, "cannot deassert pci reset\\n");\n'
                "\t\tgoto err_assert_resets;\n"
                "\t}",
            ),
            # Q3: qcom_pcie_probe guard NULL match data ops
            (
                "\tpcie->ops = of_device_get_match_data(dev);\n\n"
                '\tpcie->reset = devm_gpiod_get_optional(dev, "perst", GPIOD_OUT_HIGH);',
                "\tpcie->ops = of_device_get_match_data(dev);\n"
                "\tif (!pcie->ops) {\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err_pm_runtime_put;\n"
                "\t}\n\n"
                '\tpcie->reset = devm_gpiod_get_optional(dev, "perst", GPIOD_OUT_HIGH);',
            ),
            # Q5: qcom_pcie_probe synchronous pm_runtime_put_sync before disable
            (
                "err_pm_runtime_put:\n"
                "\tpm_runtime_put(dev);\n"
                "\tpm_runtime_disable(dev);",
                "err_pm_runtime_put:\n"
                "\tpm_runtime_put_sync(dev);\n"
                "\tpm_runtime_disable(dev);",
            ),
        ],
    )

    # 2. drivers/pci/controller/pci-msm-msi.c (M1-M9)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/pci/controller/pci-msm-msi.c",
        "/* COS17_R13_W1_PCI_MSM_MSI_FIX */",
        "pci-msm-msi.c fix domain finish/free, QGIC nr_grps, locks, OF refcount, shift bounds, NULL guards",
        [
            # M6: add back-pointer msi to struct msm_msi_grp
            (
                "struct msm_msi_grp {\n"
                "\t/* registers for SNPS only */\n"
                "\tvoid __iomem *int_en_reg;",
                "/* COS17_R13_W1_PCI_MSM_MSI_FIX */\n"
                "struct msm_msi_grp {\n"
                "\tstruct msm_msi *msi;\n"
                "\t/* registers for SNPS only */\n"
                "\tvoid __iomem *int_en_reg;",
            ),
            # M6: lock msi->cfg_lock around mask read/write and guard virq in msm_msi_snps_handler
            (
                "\tstruct msm_msi_grp *msi_grp;\n"
                "\tint i;\n"
                "\tu32 status, mask;\n\n"
                "\tchained_irq_enter(chip, desc);\n\n"
                "\tmsi_grp = irq_desc_get_handler_data(desc);\n\n"
                "\tstatus = readl_relaxed(msi_grp->int_status_reg);\n\n"
                "\t/* always update the mask set in msm_msi_snps_mask_irq */\n"
                "\tmask = msi_grp->mask;\n"
                "\twritel_relaxed(mask, msi_grp->int_mask_reg);\n\n"
                "\t/* process only interrupts which are not masked */\n"
                "\tstatus ^= (status & mask);\n"
                "\twritel_relaxed(status, msi_grp->int_status_reg);\n\n"
                "\tfor (i = 0; status; i++, status >>= 1)\n"
                "\t\tif (status & 0x1)\n"
                "\t\t\tgeneric_handle_irq(msi_grp->irqs[i].virq);",
                "\tstruct msm_msi_grp *msi_grp;\n"
                "\tstruct msm_msi *msi;\n"
                "\tunsigned long flags;\n"
                "\tint i;\n"
                "\tu32 status, mask;\n\n"
                "\tchained_irq_enter(chip, desc);\n\n"
                "\tmsi_grp = irq_desc_get_handler_data(desc);\n"
                "\tmsi = msi_grp->msi;\n\n"
                "\tstatus = readl_relaxed(msi_grp->int_status_reg);\n\n"
                "\t/* always update the mask set in msm_msi_snps_mask_irq */\n"
                "\tspin_lock_irqsave(&msi->cfg_lock, flags);\n"
                "\tmask = msi_grp->mask;\n"
                "\twritel_relaxed(mask, msi_grp->int_mask_reg);\n"
                "\tspin_unlock_irqrestore(&msi->cfg_lock, flags);\n\n"
                "\t/* process only interrupts which are not masked */\n"
                "\tstatus ^= (status & mask);\n"
                "\twritel_relaxed(status, msi_grp->int_status_reg);\n\n"
                "\tfor (i = 0; status; i++, status >>= 1)\n"
                "\t\tif ((status & 0x1) && msi_grp->irqs[i].virq)\n"
                "\t\t\tgeneric_handle_irq(msi_grp->irqs[i].virq);",
            ),
            # M4+M5: NULL guards on snps/qgic/top-level mask & unmask callbacks
            (
                "static void msm_msi_snps_mask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct msm_msi_irq *msi_irq = irq_data_get_irq_chip_data(data);\n"
                "\tstruct msm_msi_grp *msi_grp = msi_irq->grp;\n"
                "\tstruct msm_msi *msi = msi_irq->client->msi;\n"
                "\tunsigned long flags;\n\n"
                "\tspin_lock_irqsave(&msi->cfg_lock, flags);\n"
                "\tmsi_grp->mask |= BIT(msi_irq->grp_index);\n"
                "\tspin_unlock_irqrestore(&msi->cfg_lock, flags);\n"
                "}\n\n"
                "static void msm_msi_qgic_mask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct irq_data *parent_data;\n\n"
                "\tparent_data = irq_get_irq_data(irqd_to_hwirq(data));\n"
                "\tif (!parent_data || !parent_data->chip)\n"
                "\t\treturn;\n\n"
                "\tparent_data->chip->irq_mask(parent_data);\n"
                "}\n\n"
                "static void msm_msi_mask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct irq_data *parent_data;\n"
                "\tstruct msm_msi_irq *msi_irq;\n"
                "\tstruct msm_msi *msi;\n"
                "\tunsigned long flags;\n\n"
                "\tparent_data = data->parent_data;\n"
                "\tif (!parent_data)\n"
                "\t\treturn;\n\n"
                "\tmsi_irq = irq_data_get_irq_chip_data(parent_data);\n"
                "\tmsi = msi_irq->client->msi;\n\n"
                "\tspin_lock_irqsave(&msi->cfg_lock, flags);\n"
                "\tif (!msi->msi_mask_disable && msi->cfg_access)\n"
                "\t\tpci_msi_mask_irq(data);\n"
                "\tspin_unlock_irqrestore(&msi->cfg_lock, flags);\n\n"
                "\tmsi->mask_irq(parent_data);\n"
                "}\n\n"
                "static void msm_msi_snps_unmask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct msm_msi_irq *msi_irq = irq_data_get_irq_chip_data(data);\n"
                "\tstruct msm_msi_grp *msi_grp = msi_irq->grp;\n"
                "\tstruct msm_msi *msi = msi_irq->client->msi;\n"
                "\tunsigned long flags;\n\n"
                "\tspin_lock_irqsave(&msi->cfg_lock, flags);\n\n"
                "\tmsi_grp->mask &= ~BIT(msi_irq->grp_index);\n"
                "\tif (msi->cfg_access)\n"
                "\t\twritel_relaxed(msi_grp->mask, msi_grp->int_mask_reg);\n\n"
                "\tspin_unlock_irqrestore(&msi->cfg_lock, flags);\n"
                "}\n\n"
                "static void msm_msi_qgic_unmask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct irq_data *parent_data;\n\n"
                "\tparent_data = irq_get_irq_data(irqd_to_hwirq(data));\n"
                "\tif (!parent_data || !parent_data->chip)\n"
                "\t\treturn;\n\n"
                "\tparent_data->chip->irq_unmask(parent_data);\n"
                "}\n\n"
                "static void msm_msi_unmask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct irq_data *parent_data;\n"
                "\tstruct msm_msi_irq *msi_irq;\n"
                "\tstruct msm_msi *msi;\n"
                "\tunsigned long flags;\n\n"
                "\tparent_data = data->parent_data;\n"
                "\tif (!parent_data)\n"
                "\t\treturn;\n\n"
                "\tmsi_irq = irq_data_get_irq_chip_data(parent_data);\n"
                "\tmsi = msi_irq->client->msi;",
                "static void msm_msi_snps_mask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct msm_msi_irq *msi_irq = irq_data_get_irq_chip_data(data);\n"
                "\tstruct msm_msi_grp *msi_grp;\n"
                "\tstruct msm_msi *msi;\n"
                "\tunsigned long flags;\n\n"
                "\tif (!msi_irq || !msi_irq->client)\n"
                "\t\treturn;\n\n"
                "\tmsi_grp = msi_irq->grp;\n"
                "\tmsi = msi_irq->client->msi;\n\n"
                "\tspin_lock_irqsave(&msi->cfg_lock, flags);\n"
                "\tmsi_grp->mask |= BIT(msi_irq->grp_index);\n"
                "\tspin_unlock_irqrestore(&msi->cfg_lock, flags);\n"
                "}\n\n"
                "static void msm_msi_qgic_mask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct irq_data *parent_data;\n\n"
                "\tparent_data = irq_get_irq_data(irqd_to_hwirq(data));\n"
                "\tif (!parent_data || !parent_data->chip ||\n"
                "\t    !parent_data->chip->irq_mask)\n"
                "\t\treturn;\n\n"
                "\tparent_data->chip->irq_mask(parent_data);\n"
                "}\n\n"
                "static void msm_msi_mask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct irq_data *parent_data;\n"
                "\tstruct msm_msi_irq *msi_irq;\n"
                "\tstruct msm_msi *msi;\n"
                "\tunsigned long flags;\n\n"
                "\tparent_data = data->parent_data;\n"
                "\tif (!parent_data)\n"
                "\t\treturn;\n\n"
                "\tmsi_irq = irq_data_get_irq_chip_data(parent_data);\n"
                "\tif (!msi_irq || !msi_irq->client)\n"
                "\t\treturn;\n\n"
                "\tmsi = msi_irq->client->msi;\n\n"
                "\tspin_lock_irqsave(&msi->cfg_lock, flags);\n"
                "\tif (!msi->msi_mask_disable && msi->cfg_access)\n"
                "\t\tpci_msi_mask_irq(data);\n"
                "\tspin_unlock_irqrestore(&msi->cfg_lock, flags);\n\n"
                "\tmsi->mask_irq(parent_data);\n"
                "}\n\n"
                "static void msm_msi_snps_unmask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct msm_msi_irq *msi_irq = irq_data_get_irq_chip_data(data);\n"
                "\tstruct msm_msi_grp *msi_grp;\n"
                "\tstruct msm_msi *msi;\n"
                "\tunsigned long flags;\n\n"
                "\tif (!msi_irq || !msi_irq->client)\n"
                "\t\treturn;\n\n"
                "\tmsi_grp = msi_irq->grp;\n"
                "\tmsi = msi_irq->client->msi;\n\n"
                "\tspin_lock_irqsave(&msi->cfg_lock, flags);\n\n"
                "\tmsi_grp->mask &= ~BIT(msi_irq->grp_index);\n"
                "\tif (msi->cfg_access)\n"
                "\t\twritel_relaxed(msi_grp->mask, msi_grp->int_mask_reg);\n\n"
                "\tspin_unlock_irqrestore(&msi->cfg_lock, flags);\n"
                "}\n\n"
                "static void msm_msi_qgic_unmask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct irq_data *parent_data;\n\n"
                "\tparent_data = irq_get_irq_data(irqd_to_hwirq(data));\n"
                "\tif (!parent_data || !parent_data->chip ||\n"
                "\t    !parent_data->chip->irq_unmask)\n"
                "\t\treturn;\n\n"
                "\tparent_data->chip->irq_unmask(parent_data);\n"
                "}\n\n"
                "static void msm_msi_unmask_irq(struct irq_data *data)\n"
                "{\n"
                "\tstruct irq_data *parent_data;\n"
                "\tstruct msm_msi_irq *msi_irq;\n"
                "\tstruct msm_msi *msi;\n"
                "\tunsigned long flags;\n\n"
                "\tparent_data = data->parent_data;\n"
                "\tif (!parent_data)\n"
                "\t\treturn;\n\n"
                "\tmsi_irq = irq_data_get_irq_chip_data(parent_data);\n"
                "\tif (!msi_irq || !msi_irq->client)\n"
                "\t\treturn;\n\n"
                "\tmsi = msi_irq->client->msi;",
            ),
            # M3: free client on dma_mapping_error in msm_msi_domain_prepare
            (
                "\t\tif (dma_mapping_error(client->dev, client->msi_addr)) {\n"
                '\t\t\tdev_err(msi->dev, "MSI: failed to map msi address\\n");\n'
                "\t\t\tclient->msi_addr = 0;\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}",
                "\t\tif (dma_mapping_error(client->dev, client->msi_addr)) {\n"
                '\t\t\tdev_err(msi->dev, "MSI: failed to map msi address\\n");\n'
                "\t\t\tclient->msi_addr = 0;\n"
                "\t\t\tdevm_kfree(msi->dev, client);\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t\t}",
            ),
            # M1: NULL guards, nr_irqs check, and msi_addr_size unmap in msm_msi_domain_finish
            (
                "static void msm_msi_domain_finish(msi_alloc_info_t *arg, int retval)\n"
                "{\n"
                "\tstruct device *dev = arg->desc->dev;\n"
                "\tstruct irq_domain *domain = dev_get_msi_domain(dev);\n"
                "\tstruct msm_msi *msi = domain->parent->host_data;\n\n"
                "\t/* if prepare or alloc fails, then clean up */\n"
                "\tif (retval) {\n"
                "\t\tstruct msm_msi_client *tmp, *client = NULL;\n\n"
                "\t\tmutex_lock(&msi->mutex);\n"
                "\t\tlist_for_each_entry(tmp, &msi->clients, node) {\n"
                "\t\t\tif (tmp->dev == dev) {\n"
                "\t\t\t\tclient = tmp;\n"
                "\t\t\t\tlist_del(&client->node);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&msi->mutex);\n\n"
                "\t\tif (!client)\n"
                "\t\t\treturn;\n\n"
                "\t\tif ((msi->type == MSM_MSI_TYPE_QCOM) && client->msi_addr)\n"
                "\t\t\tdma_unmap_resource(client->dev, client->msi_addr,\n"
                "\t\t\t\t\tPAGE_SIZE, DMA_FROM_DEVICE, 0);",
                "static void msm_msi_domain_finish(msi_alloc_info_t *arg, int retval)\n"
                "{\n"
                "\tstruct device *dev;\n"
                "\tstruct irq_domain *domain;\n"
                "\tstruct msm_msi *msi;\n\n"
                "\tif (!arg || !arg->desc)\n"
                "\t\treturn;\n\n"
                "\tdev = arg->desc->dev;\n"
                "\tdomain = dev_get_msi_domain(dev);\n"
                "\tif (!domain || !domain->parent)\n"
                "\t\treturn;\n\n"
                "\tmsi = domain->parent->host_data;\n\n"
                "\t/* if prepare or alloc fails, then clean up */\n"
                "\tif (retval) {\n"
                "\t\tstruct msm_msi_client *tmp, *client = NULL;\n\n"
                "\t\tmutex_lock(&msi->mutex);\n"
                "\t\tlist_for_each_entry(tmp, &msi->clients, node) {\n"
                "\t\t\tif (tmp->dev == dev && !tmp->nr_irqs) {\n"
                "\t\t\t\tclient = tmp;\n"
                "\t\t\t\tlist_del(&client->node);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tmutex_unlock(&msi->mutex);\n\n"
                "\t\tif (!client)\n"
                "\t\t\treturn;\n\n"
                "\t\tif ((msi->type == MSM_MSI_TYPE_QCOM) && client->msi_addr)\n"
                "\t\t\tdma_unmap_resource(client->dev, client->msi_addr,\n"
                "\t\t\t\t\tmsi->msi_addr_size, DMA_FROM_DEVICE, 0);",
            ),
            # M9: NULL guards in set_affinity and compose_msi_msg
            (
                "\tif (!parent_data)\n"
                "\t\treturn -ENODEV;\n\n"
                "\t/* set affinity for MSM MSI HW IRQ */\n"
                "\tif (parent_data->chip->irq_set_affinity)",
                "\tif (!parent_data || !parent_data->chip)\n"
                "\t\treturn -ENODEV;\n\n"
                "\t/* set affinity for MSM MSI HW IRQ */\n"
                "\tif (parent_data->chip->irq_set_affinity)",
            ),
            (
                "\tstruct msm_msi_irq *msi_irq = irq_data_get_irq_chip_data(data);\n"
                "\tstruct irq_data *parent_data = irq_get_irq_data(irqd_to_hwirq(data));\n"
                "\tstruct msm_msi_client *client = msi_irq->client;\n"
                "\tstruct msm_msi *msi = client->msi;\n\n"
                "\tif (!parent_data)\n"
                "\t\treturn;",
                "\tstruct msm_msi_irq *msi_irq = irq_data_get_irq_chip_data(data);\n"
                "\tstruct irq_data *parent_data = irq_get_irq_data(irqd_to_hwirq(data));\n"
                "\tstruct msm_msi_client *client;\n"
                "\tstruct msm_msi *msi;\n\n"
                "\tif (!parent_data || !msi_irq || !msi_irq->client)\n"
                "\t\treturn;\n\n"
                "\tclient = msi_irq->client;\n"
                "\tmsi = client->msi;",
            ),
            # M4+M5: guard msi_irq/client, clear virq & client pointers, unmap msi_addr_size
            (
                "\tstruct msm_msi_irq *msi_irq;\n"
                "\tstruct msm_msi_client *client;\n"
                "\tstruct msm_msi *msi;\n\n"
                "\tif (!data)\n"
                "\t\treturn;\n\n"
                "\tmsi_irq = irq_data_get_irq_chip_data(data);\n"
                "\tclient  = msi_irq->client;\n"
                "\tmsi = client->msi;\n\n"
                "\tmutex_lock(&msi->mutex);\n\n"
                "\tbitmap_clear(msi->bitmap, msi_irq->pos, nr_irqs);\n"
                "\tclient->nr_irqs -= nr_irqs;\n\n"
                "\tif (!client->nr_irqs) {\n"
                "\t\tif (msi->type == MSM_MSI_TYPE_QCOM)\n"
                "\t\t\tdma_unmap_resource(client->dev, client->msi_addr,\n"
                "\t\t\t\t\tPAGE_SIZE, DMA_FROM_DEVICE, 0);",
                "\tstruct msm_msi_irq *msi_irq;\n"
                "\tstruct msm_msi_client *client;\n"
                "\tstruct msm_msi *msi;\n"
                "\tunsigned int i, pos;\n\n"
                "\tif (!data)\n"
                "\t\treturn;\n\n"
                "\tmsi_irq = irq_data_get_irq_chip_data(data);\n"
                "\tif (!msi_irq || !msi_irq->client)\n"
                "\t\treturn;\n\n"
                "\tclient = msi_irq->client;\n"
                "\tmsi = client->msi;\n"
                "\tpos = msi_irq->pos;\n\n"
                "\tmutex_lock(&msi->mutex);\n\n"
                "\tbitmap_clear(msi->bitmap, pos, nr_irqs);\n"
                "\tfor (i = 0; i < nr_irqs && (pos + i) < (unsigned int)msi->nr_virqs; i++) {\n"
                "\t\tu32 grp = (pos + i) / MSI_IRQ_PER_GRP;\n"
                "\t\tu32 index = (pos + i) % MSI_IRQ_PER_GRP;\n\n"
                "\t\tmsi->grps[grp].irqs[index].virq = 0;\n"
                "\t\tmsi->grps[grp].irqs[index].client = NULL;\n"
                "\t}\n"
                "\tclient->nr_irqs -= nr_irqs;\n\n"
                "\tif (!client->nr_irqs) {\n"
                "\t\tif (msi->type == MSM_MSI_TYPE_QCOM && client->msi_addr)\n"
                "\t\t\tdma_unmap_resource(client->dev, client->msi_addr,\n"
                "\t\t\t\t\tmsi->msi_addr_size, DMA_FROM_DEVICE, 0);",
            ),
            # M6: initialize msi_grp->msi in SNPS and QGIC setup loops
            (
                "\t\tmsi_grp = &msi->grps[i];\n"
                "\t\tmsi_grp->int_en_reg = msi->pcie_cfg +",
                "\t\tmsi_grp = &msi->grps[i];\n"
                "\t\tmsi_grp->msi = msi;\n"
                "\t\tmsi_grp->int_en_reg = msi->pcie_cfg +",
            ),
            (
                "\t\tmsi_grp = &msi->grps[grp];\n"
                "\t\tmsi_irq = &msi_grp->irqs[index];",
                "\t\tmsi_grp = &msi->grps[grp];\n"
                "\t\tmsi_grp->msi = msi;\n"
                "\t\tmsi_irq = &msi_grp->irqs[index];",
            ),
            # M9: NULL guards in msm_msi_config_access and msm_msi_config
            (
                "void msm_msi_config_access(struct irq_domain *domain, bool allow)\n"
                "{\n"
                "\tstruct msm_msi *msi = domain->parent->host_data;\n"
                "\tunsigned long flags;\n\n"
                "\tspin_lock_irqsave(&msi->cfg_lock, flags);",
                "void msm_msi_config_access(struct irq_domain *domain, bool allow)\n"
                "{\n"
                "\tstruct msm_msi *msi;\n"
                "\tunsigned long flags;\n\n"
                "\tif (!domain || !domain->parent)\n"
                "\t\treturn;\n\n"
                "\tmsi = domain->parent->host_data;\n\n"
                "\tspin_lock_irqsave(&msi->cfg_lock, flags);",
            ),
            (
                "void msm_msi_config(struct irq_domain *domain)\n"
                "{\n"
                "\tstruct msm_msi *msi;\n"
                "\tint i;\n\n"
                "\tmsi = domain->parent->host_data;",
                "void msm_msi_config(struct irq_domain *domain)\n"
                "{\n"
                "\tstruct msm_msi *msi;\n"
                "\tint i;\n\n"
                "\tif (!domain || !domain->parent)\n"
                "\t\treturn;\n\n"
                "\tmsi = domain->parent->host_data;",
            ),
            # M7+M8: reject size_exp >= 32, use 1U << size_exp, put irq.np inside loop
            (
                "\tsize_exp = (size_exp > PAGE_SHIFT) ? size_exp : PAGE_SHIFT;\n\n"
                "\tmsi->msi_addr_size = 1 << size_exp;\n\n"
                '\tmsi->type = of_property_read_bool(msi->of_node, "qcom,snps") ?\n'
                "\t\t\tMSM_MSI_TYPE_SNPS : MSM_MSI_TYPE_QCOM;\n"
                '\tdev_info(msi->dev, "MSI: %s controller is present\\n",\n'
                '\t\tmsi->type == MSM_MSI_TYPE_SNPS ? "synopsys" : "qgic");\n\n'
                "\twhile (of_irq_parse_one(msi->of_node, msi->nr_hwirqs, &irq) == 0)\n"
                "\t\tmsi->nr_hwirqs++;",
                "\tif (size_exp >= 32) {\n"
                '\t\tdev_err(msi->dev, "MSI: invalid msi-addr-size-exp %u\\n",\n'
                "\t\t\tsize_exp);\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto err;\n"
                "\t}\n\n"
                "\tsize_exp = (size_exp > PAGE_SHIFT) ? size_exp : PAGE_SHIFT;\n\n"
                "\tmsi->msi_addr_size = 1U << size_exp;\n\n"
                '\tmsi->type = of_property_read_bool(msi->of_node, "qcom,snps") ?\n'
                "\t\t\tMSM_MSI_TYPE_SNPS : MSM_MSI_TYPE_QCOM;\n"
                '\tdev_info(msi->dev, "MSI: %s controller is present\\n",\n'
                '\t\tmsi->type == MSM_MSI_TYPE_SNPS ? "synopsys" : "qgic");\n\n'
                "\twhile (of_irq_parse_one(msi->of_node, msi->nr_hwirqs, &irq) == 0) {\n"
                "\t\tof_node_put(irq.np);\n"
                "\t\tmsi->nr_hwirqs++;\n"
                "\t}",
            ),
            # M2: compute QGIC nr_grps with DIV_ROUND_UP instead of hardcoded 1
            (
                "\t\tmsi->nr_virqs = msi->nr_hwirqs;\n"
                "\t\tmsi->nr_grps = 1;",
                "\t\tmsi->nr_virqs = msi->nr_hwirqs;\n"
                "\t\tmsi->nr_grps = DIV_ROUND_UP(msi->nr_hwirqs, MSI_IRQ_PER_GRP);",
            ),
        ],
    )

    # 3. drivers/pci/controller/pci-msm.c (F1-F25)
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/pci/controller/pci-msm.c",
        "/* COS17_R13_W1_PCI_MSM_FIX */",
        "pci-msm.c harden register dumps, bounds, PM/fixups, clocks/PHY, SID, IRQ, DRV/rpmsg, init/exit",
        [
            # F1: msm_pcie_reg_copy & msm_pcie_reg_dump bounds, NULL checks, %pK
            (
                "static u32 msm_pcie_reg_copy(struct msm_pcie_dev_t *pcie_dev,\n"
                "\t\tu8 *buf, u32 size, void __iomem *base,\n"
                "\t\tstruct msm_pcie_reg_dump_t *reg_list,\n"
                "\t\tu8 reg_len)\n"
                "{\n"
                "\tu32 ret = 0, val, i;\n\n"
                '\tPCIE_DUMP(pcie_dev, "RC%d buf=0x%x size=%u, reg_len=%u\\n",\n'
                "\t\tpcie_dev->rc_idx, buf, size, reg_len);\n\n"
                "\tfor (i = 0; (reg_list->name) && (i + reg_len <= size);\n"
                "\t     i += reg_len) {\n"
                "\t\tval = readl_relaxed(base + reg_list->offset);\n"
                "\t\tmemcpy(buf, &val, reg_len);\n"
                "\t\treg_list++;\n"
                "\t\tbuf += reg_len;\n"
                "\t\tret += reg_len;\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n\n"
                "int msm_pcie_reg_dump(struct pci_dev *pci_dev, u8 *buff, u32 len)\n"
                "{\n"
                "\tstruct pci_dev *root_pci_dev;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;\n"
                "\tu32 offset = 0;\n\n"
                "\tif (!pci_dev)\n"
                "\t\treturn -EINVAL;\n\n"
                "\troot_pci_dev = pci_find_pcie_root_port(pci_dev);\n"
                "\tif (!root_pci_dev)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(root_pci_dev->bus);\n\n"
                "\tif (!pcie_dev) {\n"
                '\t\tpr_err("PCIe: did not find RC for pci endpoint device.\\n");\n'
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                '\tPCIE_DUMP(pcie_dev, "RC%d hang event dump buff=0x%x len=%u\\n",\n'
                "\t\tpcie_dev->rc_idx, buff, len);\n\n"
                "\toffset = msm_pcie_reg_copy(pcie_dev, buff, len,\n"
                "\t\t\tpcie_dev->parf, parf_reg_dump, 4);\n\n"
                "\tbuff += offset;\n"
                "\tlen -= offset;\n\n"
                "\t/* check PHY status before dumping DBI registers */\n"
                "\tif (!(readl_relaxed(pcie_dev->phy + pcie_dev->phy_status_offset) &\n"
                "\t    BIT(pcie_dev->phy_status_bit))) {\n\n"
                '\t\tPCIE_DUMP(pcie_dev, "RC%d Dump DBI registers\\n",\n'
                "\t\t\tpcie_dev->rc_idx);\n"
                "\t\toffset = msm_pcie_reg_copy(pcie_dev, buff, len,\n"
                "\t\t\t\tpcie_dev->dm_core, dbi_reg_dump, 4);\n"
                "\t} else {\n"
                "\t\t/* PHY status bit is set to 1 so dump 0's in dbi buffer space */\n"
                '\t\tPCIE_DUMP(pcie_dev, "RC%d PHY is off, skip DBI\\n",\n'
                "\t\t\tpcie_dev->rc_idx);\n"
                "\t\tmemset(buff, 0, MSM_PCIE_DBI_REG_DUMP * 4);\n"
                "\t\toffset = MSM_PCIE_DBI_REG_DUMP * 4;\n"
                "\t}\n\n"
                "\tbuff += offset;\n"
                "\tlen -= offset;\n"
                "\toffset = msm_pcie_reg_copy(pcie_dev, buff, len,\n"
                "\t\t\tpcie_dev->phy, phy_reg_dump, 1);",
                "/* COS17_R13_W1_PCI_MSM_FIX */\n"
                "static u32 msm_pcie_reg_copy(struct msm_pcie_dev_t *pcie_dev,\n"
                "\t\tu8 *buf, u32 size, struct msm_pcie_res_info_t *res_info,\n"
                "\t\tstruct msm_pcie_reg_dump_t *reg_list,\n"
                "\t\tu8 reg_len)\n"
                "{\n"
                "\tu32 ret = 0, val, i;\n"
                "\tresource_size_t res_size;\n\n"
                "\tif (!res_info || !res_info->base || !res_info->resource)\n"
                "\t\treturn 0;\n\n"
                "\tres_size = resource_size(res_info->resource);\n\n"
                '\tPCIE_DUMP(pcie_dev, "RC%d buf=%pK size=%u, reg_len=%u\\n",\n'
                "\t\tpcie_dev->rc_idx, buf, size, reg_len);\n\n"
                "\tfor (i = 0; (reg_list->name) && (i + reg_len <= size);\n"
                "\t     i += reg_len) {\n"
                "\t\tif (reg_list->offset <= res_size &&\n"
                "\t\t    res_size - reg_list->offset >= sizeof(u32))\n"
                "\t\t\tval = readl_relaxed(res_info->base + reg_list->offset);\n"
                "\t\telse\n"
                "\t\t\tval = 0;\n"
                "\t\tmemcpy(buf, &val, reg_len);\n"
                "\t\treg_list++;\n"
                "\t\tbuf += reg_len;\n"
                "\t\tret += reg_len;\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n\n"
                "int msm_pcie_reg_dump(struct pci_dev *pci_dev, u8 *buff, u32 len)\n"
                "{\n"
                "\tstruct pci_dev *root_pci_dev;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;\n"
                "\tu32 offset = 0;\n\n"
                "\tif (!pci_dev || !buff)\n"
                "\t\treturn -EINVAL;\n\n"
                "\troot_pci_dev = pci_find_pcie_root_port(pci_dev);\n"
                "\tif (!root_pci_dev || !root_pci_dev->bus)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(root_pci_dev->bus);\n\n"
                "\tif (!pcie_dev) {\n"
                '\t\tpr_err("PCIe: did not find RC for pci endpoint device.\\n");\n'
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                '\tPCIE_DUMP(pcie_dev, "RC%d hang event dump buff=%pK len=%u\\n",\n'
                "\t\tpcie_dev->rc_idx, buff, len);\n\n"
                "\toffset = msm_pcie_reg_copy(pcie_dev, buff, len,\n"
                "\t\t\t&pcie_dev->res[MSM_PCIE_RES_PARF],\n"
                "\t\t\tparf_reg_dump, 4);\n\n"
                "\tbuff += offset;\n"
                "\tlen -= offset;\n\n"
                "\t/* check PHY status before dumping DBI registers */\n"
                "\tif (pcie_dev->phy && pcie_dev->res[MSM_PCIE_RES_PHY].resource &&\n"
                "\t    pcie_dev->phy_status_bit < 32 &&\n"
                "\t    resource_size(pcie_dev->res[MSM_PCIE_RES_PHY].resource) >= sizeof(u32) &&\n"
                "\t    pcie_dev->phy_status_offset <=\n"
                "\t    resource_size(pcie_dev->res[MSM_PCIE_RES_PHY].resource) - sizeof(u32) &&\n"
                "\t    !(readl_relaxed(pcie_dev->phy + pcie_dev->phy_status_offset) &\n"
                "\t      BIT(pcie_dev->phy_status_bit))) {\n\n"
                '\t\tPCIE_DUMP(pcie_dev, "RC%d Dump DBI registers\\n",\n'
                "\t\t\tpcie_dev->rc_idx);\n"
                "\t\toffset = msm_pcie_reg_copy(pcie_dev, buff, len,\n"
                "\t\t\t\t&pcie_dev->res[MSM_PCIE_RES_DM_CORE],\n"
                "\t\t\t\tdbi_reg_dump, 4);\n"
                "\t} else {\n"
                "\t\t/* PHY status bit is set to 1 so dump 0's in dbi buffer space */\n"
                '\t\tPCIE_DUMP(pcie_dev, "RC%d PHY is off, skip DBI\\n",\n'
                "\t\t\tpcie_dev->rc_idx);\n"
                "\t\toffset = min_t(u32, len, MSM_PCIE_DBI_REG_DUMP * 4);\n"
                "\t\tmemset(buff, 0, offset);\n"
                "\t}\n\n"
                "\tbuff += offset;\n"
                "\tlen -= offset;\n"
                "\toffset = msm_pcie_reg_copy(pcie_dev, buff, len,\n"
                "\t\t\t&pcie_dev->res[MSM_PCIE_RES_PHY],\n"
                "\t\t\tphy_reg_dump, 1);",
            ),
            # F2: guard zero mask before __ffs in msm_pcie_write_reg_field
            (
                "static void msm_pcie_write_reg_field(void __iomem *base, u32 offset,\n"
                "\tconst u32 mask, u32 val)\n"
                "{\n"
                "\tu32 shift = __ffs(mask);\n"
                "\tu32 tmp = readl_relaxed(base + offset);",
                "static void msm_pcie_write_reg_field(void __iomem *base, u32 offset,\n"
                "\tconst u32 mask, u32 val)\n"
                "{\n"
                "\tu32 shift;\n"
                "\tu32 tmp;\n\n"
                "\tif (!mask)\n"
                "\t\treturn;\n\n"
                "\tshift = __ffs(mask);\n"
                "\ttmp = readl_relaxed(base + offset);",
            ),
            # F3: pcie_phy_dump, pcie_parf_dump, pcie_dm_core_dump NULL/size guards
            (
                "static void pcie_phy_dump(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tint i, size;\n\n"
                "\tsize = resource_size(dev->res[MSM_PCIE_RES_PHY].resource);\n"
                "\tfor (i = 0; i < size; i += 32) {",
                "static void pcie_phy_dump(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tint i, size;\n\n"
                "\tif (!dev->phy || !dev->res[MSM_PCIE_RES_PHY].resource)\n"
                "\t\treturn;\n\n"
                "\tsize = resource_size(dev->res[MSM_PCIE_RES_PHY].resource);\n"
                "\tfor (i = 0; i + 32 <= size; i += 32) {",
            ),
            (
                "static void pcie_parf_dump(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tint i;\n"
                "\tu32 original;\n\n"
                '\tPCIE_DUMP(dev, "PCIe: RC%d PARF testbus\\n", dev->rc_idx);\n\n'
                "\toriginal = readl_relaxed(dev->parf + PCIE20_PARF_SYS_CTRL);\n"
                "\tfor (i = 0; i <= dev->num_parf_testbus_sel; i++) {\n"
                "\t\tmsm_pcie_write_mask(dev->parf + PCIE20_PARF_SYS_CTRL,\n"
                "\t\t\t\t0xFF0000, i << 16);\n"
                "\t\tPCIE_DUMP(dev,\n"
                '\t\t\t"RC%d: PARF_SYS_CTRL: 0%08x PARF_TEST_BUS: 0%08x\\n",\n'
                "\t\t\tdev->rc_idx,\n"
                "\t\t\treadl_relaxed(dev->parf + PCIE20_PARF_SYS_CTRL),\n"
                "\t\t\treadl_relaxed(dev->parf + PCIE20_PARF_TEST_BUS));\n"
                "\t}\n"
                "\tmsm_pcie_write_reg(dev->parf, PCIE20_PARF_SYS_CTRL, original);\n\n"
                '\tPCIE_DUMP(dev, "PCIe: RC%d PARF register dump\\n", dev->rc_idx);\n\n'
                "\tfor (i = 0; i < PCIE20_PARF_BDF_TO_SID_TABLE_N; i += 32) {",
                "static void pcie_parf_dump(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tint i, size;\n"
                "\tu32 original;\n\n"
                "\tif (!dev->parf || !dev->res[MSM_PCIE_RES_PARF].resource)\n"
                "\t\treturn;\n\n"
                '\tPCIE_DUMP(dev, "PCIe: RC%d PARF testbus\\n", dev->rc_idx);\n\n'
                "\toriginal = readl_relaxed(dev->parf + PCIE20_PARF_SYS_CTRL);\n"
                "\tfor (i = 0; i <= dev->num_parf_testbus_sel; i++) {\n"
                "\t\tmsm_pcie_write_mask(dev->parf + PCIE20_PARF_SYS_CTRL,\n"
                "\t\t\t\t0xFF0000, i << 16);\n"
                "\t\tPCIE_DUMP(dev,\n"
                '\t\t\t"RC%d: PARF_SYS_CTRL: 0%08x PARF_TEST_BUS: 0%08x\\n",\n'
                "\t\t\tdev->rc_idx,\n"
                "\t\t\treadl_relaxed(dev->parf + PCIE20_PARF_SYS_CTRL),\n"
                "\t\t\treadl_relaxed(dev->parf + PCIE20_PARF_TEST_BUS));\n"
                "\t}\n"
                "\tmsm_pcie_write_reg(dev->parf, PCIE20_PARF_SYS_CTRL, original);\n\n"
                '\tPCIE_DUMP(dev, "PCIe: RC%d PARF register dump\\n", dev->rc_idx);\n\n'
                "\tsize = min_t(int, PCIE20_PARF_BDF_TO_SID_TABLE_N,\n"
                "\t\t     resource_size(dev->res[MSM_PCIE_RES_PARF].resource));\n"
                "\tfor (i = 0; i + 32 <= size; i += 32) {",
            ),
            (
                "static void pcie_dm_core_dump(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tint i, size;\n\n"
                '\tPCIE_DUMP(dev, "PCIe: RC%d DBI/dm_core register dump\\n", dev->rc_idx);\n\n'
                "\tsize = resource_size(dev->res[MSM_PCIE_RES_DM_CORE].resource);\n\n"
                "\tfor (i = 0; i < size; i += 32) {",
                "static void pcie_dm_core_dump(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tint i, size;\n\n"
                "\tif (!dev->dm_core || !dev->res[MSM_PCIE_RES_DM_CORE].resource)\n"
                "\t\treturn;\n\n"
                '\tPCIE_DUMP(dev, "PCIe: RC%d DBI/dm_core register dump\\n", dev->rc_idx);\n\n'
                "\tsize = resource_size(dev->res[MSM_PCIE_RES_DM_CORE].resource);\n\n"
                "\tfor (i = 0; i + 32 <= size; i += 32) {",
            ),
            # F4: msm_pcie_sel_debug_testcase L0s/L1/L1SS & READ/WRITE/DUMP guards
            (
                "\tcase MSM_PCIE_DISABLE_L0S:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: disable L0s\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED)\n"
                "\t\t\tmsm_pcie_config_l0s_disable_all(dev, dev->dev->bus);\n"
                "\t\tdev->l0s_supported = false;\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_ENABLE_L0S:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: enable L0s\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tdev->l0s_supported = true;\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED)\n"
                "\t\t\tmsm_pcie_config_l0s_enable_all(dev);\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_DISABLE_L1:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: disable L1\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED)\n"
                "\t\t\tmsm_pcie_config_l1_disable_all(dev, dev->dev->bus);\n"
                "\t\tdev->l1_supported = false;\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_ENABLE_L1:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: enable L1\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tdev->l1_supported = true;\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED) {\n"
                "\t\t\t/* enable l1 mode, clear bit 5 (REQ_NOT_ENTR_L1) */\n"
                "\t\t\tmsm_pcie_write_mask(dev->parf +\n"
                "\t\t\t\tPCIE20_PARF_PM_CTRL, BIT(5), 0);\n\n"
                "\t\t\tmsm_pcie_config_l1_enable_all(dev);\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_DISABLE_L1SS:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: disable L1ss\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED)\n"
                "\t\t\tmsm_pcie_config_l1ss_disable_all(dev, dev->dev->bus);\n"
                "\t\tdev->l1ss_supported = false;\n"
                "\t\tdev->l1_1_pcipm_supported = false;\n"
                "\t\tdev->l1_2_pcipm_supported = false;\n"
                "\t\tdev->l1_1_aspm_supported = false;\n"
                "\t\tdev->l1_2_aspm_supported = false;\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_ENABLE_L1SS:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: enable L1ss\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tdev->l1ss_supported = true;\n"
                "\t\tdev->l1_1_pcipm_supported = true;\n"
                "\t\tdev->l1_2_pcipm_supported = true;\n"
                "\t\tdev->l1_1_aspm_supported = true;\n"
                "\t\tdev->l1_2_aspm_supported = true;\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED) {",
                "\tcase MSM_PCIE_DISABLE_L0S:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: disable L0s\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED &&\n"
                "\t\t    dev->dev && dev->dev->bus)\n"
                "\t\t\tmsm_pcie_config_l0s_disable_all(dev, dev->dev->bus);\n"
                "\t\tdev->l0s_supported = false;\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_ENABLE_L0S:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: enable L0s\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tdev->l0s_supported = true;\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED &&\n"
                "\t\t    dev->dev && dev->dev->bus)\n"
                "\t\t\tmsm_pcie_config_l0s_enable_all(dev);\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_DISABLE_L1:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: disable L1\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED &&\n"
                "\t\t    dev->dev && dev->dev->bus)\n"
                "\t\t\tmsm_pcie_config_l1_disable_all(dev, dev->dev->bus);\n"
                "\t\tdev->l1_supported = false;\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_ENABLE_L1:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: enable L1\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tdev->l1_supported = true;\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED &&\n"
                "\t\t    dev->dev && dev->dev->bus) {\n"
                "\t\t\t/* enable l1 mode, clear bit 5 (REQ_NOT_ENTR_L1) */\n"
                "\t\t\tmsm_pcie_write_mask(dev->parf +\n"
                "\t\t\t\tPCIE20_PARF_PM_CTRL, BIT(5), 0);\n\n"
                "\t\t\tmsm_pcie_config_l1_enable_all(dev);\n"
                "\t\t}\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_DISABLE_L1SS:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: disable L1ss\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED &&\n"
                "\t\t    dev->dev && dev->dev->bus)\n"
                "\t\t\tmsm_pcie_config_l1ss_disable_all(dev, dev->dev->bus);\n"
                "\t\tdev->l1ss_supported = false;\n"
                "\t\tdev->l1_1_pcipm_supported = false;\n"
                "\t\tdev->l1_2_pcipm_supported = false;\n"
                "\t\tdev->l1_1_aspm_supported = false;\n"
                "\t\tdev->l1_2_aspm_supported = false;\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_ENABLE_L1SS:\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: RC%d: enable L1ss\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tdev->l1ss_supported = true;\n"
                "\t\tdev->l1_1_pcipm_supported = true;\n"
                "\t\tdev->l1_2_pcipm_supported = true;\n"
                "\t\tdev->l1_1_aspm_supported = true;\n"
                "\t\tdev->l1_2_aspm_supported = true;\n"
                "\t\tif (dev->link_status == MSM_PCIE_LINK_ENABLED &&\n"
                "\t\t    dev->dev && dev->dev->bus) {",
            ),
            (
                "\tcase MSM_PCIE_READ_PCIE_REGISTER:\n"
                "\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t"\\n\\nPCIe: RC%d: read a PCIe register\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tif (!base_sel) {\n"
                '\t\t\tPCIE_DBG_FS(dev, "Invalid base_sel: 0x%x\\n", base_sel);\n'
                "\t\t\tbreak;\n"
                "\t\t}\n\n"
                '\t\tPCIE_DBG_FS(dev, "base: %s: 0x%pK\\nwr_offset: 0x%x\\n",\n'
                "\t\t\tdev->res[base_sel - 1].name,\n"
                "\t\t\tdev->res[base_sel - 1].base,\n"
                "\t\t\twr_offset);\n\n"
                "\t\tbase_sel_size = resource_size(dev->res[base_sel - 1].resource);\n\n"
                "\t\tif (wr_offset >  base_sel_size - 4 ||\n"
                "\t\t\tmsm_pcie_check_align(dev, wr_offset)) {\n"
                "\t\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t\t"PCIe: RC%d: Invalid wr_offset: 0x%x. wr_offset should be no more than 0x%x\\n",\n'
                "\t\t\t\tdev->rc_idx, wr_offset, base_sel_size - 4);\n"
                "\t\t} else {\n"
                "\t\t\tphys_addr_t wr_register =\n"
                "\t\t\t\tdev->res[MSM_PCIE_RES_DM_CORE].resource->start;\n\n"
                "\t\t\twr_register += wr_offset;\n"
                "\t\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t\t"PCIe: RC%d: register: 0x%pa value: 0x%x\\n",\n'
                "\t\t\t\tdev->rc_idx, &wr_register,\n"
                "\t\t\t\treadl_relaxed(dev->res[base_sel - 1].base +\n"
                "\t\t\t\t\twr_offset));\n"
                "\t\t}\n\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_WRITE_PCIE_REGISTER:\n"
                "\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t"\\n\\nPCIe: RC%d: writing a value to a register\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n\n"
                "\t\tif (!base_sel) {\n"
                '\t\t\tPCIE_DBG_FS(dev, "Invalid base_sel: 0x%x\\n", base_sel);\n'
                "\t\t\tbreak;\n"
                "\t\t}\n\n"
                "\t\tif (((base_sel - 1) >= MSM_PCIE_MAX_RES) ||\n"
                "\t\t\t\t\t(!dev->res[base_sel - 1].resource)) {\n"
                '\t\t\tPCIE_DBG_FS(dev, "PCIe: RC%d Resource does not exist\\n",\n'
                "\t\t\t\t\t\t\t\tdev->rc_idx);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n\n"
                "\t\twr_ofst = wr_offset;\n\n"
                "\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t"base: %s: 0x%pK\\nwr_offset: 0x%x\\nwr_mask: 0x%x\\nwr_value: 0x%x\\n",\n'
                "\t\t\tdev->res[base_sel - 1].name,\n"
                "\t\t\tdev->res[base_sel - 1].base,\n"
                "\t\t\twr_ofst, wr_mask, wr_value);\n\n"
                "\t\tbase_sel_size = resource_size(dev->res[base_sel - 1].resource);\n\n"
                "\t\tif (wr_ofst >  base_sel_size - 4 ||\n"
                "\t\t\tmsm_pcie_check_align(dev, wr_ofst))\n"
                "\t\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t\t"PCIe: RC%d: Invalid wr_offset: 0x%x. wr_offset should be no more than 0x%x\\n",\n'
                "\t\t\t\tdev->rc_idx, wr_ofst, base_sel_size - 4);\n"
                "\t\telse\n"
                "\t\t\tmsm_pcie_write_reg_field(dev->res[base_sel - 1].base,\n"
                "\t\t\t\twr_ofst, wr_mask, wr_value);\n\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_DUMP_PCIE_REGISTER_SPACE:\n"
                "\t\tif (((base_sel - 1) >= MSM_PCIE_MAX_RES) ||\n"
                "\t\t\t\t\t(!dev->res[base_sel - 1].resource)) {\n"
                '\t\t\tPCIE_DBG_FS(dev, "PCIe: RC%d Resource does not exist\\n",\n'
                "\t\t\t\t\t\t\t\tdev->rc_idx);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n\n"
                "\t\tif (!base_sel) {\n"
                '\t\t\tPCIE_DBG_FS(dev, "Invalid base_sel: 0x%x\\n", base_sel);\n'
                "\t\t\tbreak;\n"
                "\t\t} else if (base_sel - 1 == MSM_PCIE_RES_PARF) {\n"
                "\t\t\tpcie_parf_dump(dev);\n"
                "\t\t\tbreak;\n"
                "\t\t} else if (base_sel - 1 == MSM_PCIE_RES_PHY) {\n"
                "\t\t\tpcie_phy_dump(dev);\n"
                "\t\t\tbreak;\n"
                "\t\t} else if (base_sel - 1 == MSM_PCIE_RES_CONF) {\n"
                "\t\t\tbase_sel_size = 0x1000;\n"
                "\t\t} else {\n"
                "\t\t\tbase_sel_size = resource_size(\n"
                "\t\t\t\tdev->res[base_sel - 1].resource);\n"
                "\t\t}\n\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: Dumping %s Registers for RC%d\\n\\n",\n'
                "\t\t\tdev->res[base_sel - 1].name, dev->rc_idx);\n\n"
                "\t\tfor (i = 0; i < base_sel_size; i += 32) {",
                "\tcase MSM_PCIE_READ_PCIE_REGISTER:\n"
                "\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t"\\n\\nPCIe: RC%d: read a PCIe register\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tif (!base_sel || (base_sel - 1) >= MSM_PCIE_MAX_RES ||\n"
                "\t\t    !dev->res[base_sel - 1].resource ||\n"
                "\t\t    !dev->res[base_sel - 1].base) {\n"
                '\t\t\tPCIE_DBG_FS(dev, "Invalid base_sel: 0x%x\\n", base_sel);\n'
                "\t\t\tbreak;\n"
                "\t\t}\n\n"
                '\t\tPCIE_DBG_FS(dev, "base: %s: 0x%pK\\nwr_offset: 0x%x\\n",\n'
                "\t\t\tdev->res[base_sel - 1].name,\n"
                "\t\t\tdev->res[base_sel - 1].base,\n"
                "\t\t\twr_offset);\n\n"
                "\t\tbase_sel_size = resource_size(dev->res[base_sel - 1].resource);\n\n"
                "\t\tif (base_sel_size < 4 || wr_offset > base_sel_size - 4 ||\n"
                "\t\t\tmsm_pcie_check_align(dev, wr_offset)) {\n"
                "\t\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t\t"PCIe: RC%d: Invalid wr_offset: 0x%x. wr_offset should be no more than 0x%x\\n",\n'
                "\t\t\t\tdev->rc_idx, wr_offset,\n"
                "\t\t\t\tbase_sel_size >= 4 ? base_sel_size - 4 : 0);\n"
                "\t\t} else {\n"
                "\t\t\tphys_addr_t wr_register =\n"
                "\t\t\t\tdev->res[base_sel - 1].resource->start;\n\n"
                "\t\t\twr_register += wr_offset;\n"
                "\t\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t\t"PCIe: RC%d: register: 0x%pa value: 0x%x\\n",\n'
                "\t\t\t\tdev->rc_idx, &wr_register,\n"
                "\t\t\t\treadl_relaxed(dev->res[base_sel - 1].base +\n"
                "\t\t\t\t\twr_offset));\n"
                "\t\t}\n\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_WRITE_PCIE_REGISTER:\n"
                "\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t"\\n\\nPCIe: RC%d: writing a value to a register\\n\\n",\n'
                "\t\t\tdev->rc_idx);\n\n"
                "\t\tif (!base_sel || (base_sel - 1) >= MSM_PCIE_MAX_RES ||\n"
                "\t\t    !dev->res[base_sel - 1].resource ||\n"
                "\t\t    !dev->res[base_sel - 1].base) {\n"
                '\t\t\tPCIE_DBG_FS(dev, "Invalid base_sel: 0x%x\\n", base_sel);\n'
                "\t\t\tbreak;\n"
                "\t\t}\n\n"
                "\t\twr_ofst = wr_offset;\n\n"
                "\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t"base: %s: 0x%pK\\nwr_offset: 0x%x\\nwr_mask: 0x%x\\nwr_value: 0x%x\\n",\n'
                "\t\t\tdev->res[base_sel - 1].name,\n"
                "\t\t\tdev->res[base_sel - 1].base,\n"
                "\t\t\twr_ofst, wr_mask, wr_value);\n\n"
                "\t\tbase_sel_size = resource_size(dev->res[base_sel - 1].resource);\n\n"
                "\t\tif (base_sel_size < 4 || wr_ofst > base_sel_size - 4 ||\n"
                "\t\t\tmsm_pcie_check_align(dev, wr_ofst))\n"
                "\t\t\tPCIE_DBG_FS(dev,\n"
                '\t\t\t\t"PCIe: RC%d: Invalid wr_offset: 0x%x. wr_offset should be no more than 0x%x\\n",\n'
                "\t\t\t\tdev->rc_idx, wr_ofst,\n"
                "\t\t\t\tbase_sel_size >= 4 ? base_sel_size - 4 : 0);\n"
                "\t\telse\n"
                "\t\t\tmsm_pcie_write_reg_field(dev->res[base_sel - 1].base,\n"
                "\t\t\t\twr_ofst, wr_mask, wr_value);\n\n"
                "\t\tbreak;\n"
                "\tcase MSM_PCIE_DUMP_PCIE_REGISTER_SPACE:\n"
                "\t\tif (!base_sel || (base_sel - 1) >= MSM_PCIE_MAX_RES ||\n"
                "\t\t    !dev->res[base_sel - 1].resource ||\n"
                "\t\t    !dev->res[base_sel - 1].base) {\n"
                '\t\t\tPCIE_DBG_FS(dev, "Invalid base_sel: 0x%x\\n", base_sel);\n'
                "\t\t\tbreak;\n"
                "\t\t} else if (base_sel - 1 == MSM_PCIE_RES_PARF) {\n"
                "\t\t\tpcie_parf_dump(dev);\n"
                "\t\t\tbreak;\n"
                "\t\t} else if (base_sel - 1 == MSM_PCIE_RES_PHY) {\n"
                "\t\t\tpcie_phy_dump(dev);\n"
                "\t\t\tbreak;\n"
                "\t\t} else if (base_sel - 1 == MSM_PCIE_RES_CONF) {\n"
                "\t\t\tbase_sel_size = min_t(u32, 0x1000,\n"
                "\t\t\t\tresource_size(dev->res[base_sel - 1].resource));\n"
                "\t\t} else {\n"
                "\t\t\tbase_sel_size = resource_size(\n"
                "\t\t\t\tdev->res[base_sel - 1].resource);\n"
                "\t\t}\n\n"
                '\t\tPCIE_DBG_FS(dev, "\\n\\nPCIe: Dumping %s Registers for RC%d\\n\\n",\n'
                "\t\t\tdev->res[base_sel - 1].name, dev->rc_idx);\n\n"
                "\t\tfor (i = 0; base_sel_size >= 32 &&\n"
                "\t\t     (u32)i <= base_sel_size - 32; i += 32) {",
            ),
            # F4: msm_pcie_debug_info guard !dev->bus and !pdev before touching globals
            (
                "\tif (!dev) {\n"
                '\t\tpr_err("PCIe: the input pci dev is NULL.\\n");\n'
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\tif (option == MSM_PCIE_READ_PCIE_REGISTER ||",
                "\tif (!dev || !dev->bus) {\n"
                '\t\tpr_err("PCIe: the input pci dev is NULL.\\n");\n'
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\tpdev = PCIE_BUS_PRIV_DATA(dev->bus);\n"
                "\tif (!pdev) {\n"
                '\t\tpr_err("PCIe: did not find RC for pci device.\\n");\n'
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\tif (option == MSM_PCIE_READ_PCIE_REGISTER ||",
            ),
            (
                "\tpdev = PCIE_BUS_PRIV_DATA(dev->bus);\n"
                "\trc_sel = BIT(pdev->rc_idx);",
                "\trc_sel = BIT(pdev->rc_idx);",
            ),
            # F5: config_dword_read_store & config_dword_write_store
            (
                "static ssize_t config_dword_read_store(struct device *dev,\n"
                "\t\t\t\t\tstruct device_attribute *attr,\n"
                "\t\t\t\t\tconst char *buf, size_t count)\n"
                "{\n"
                "\tint input[2] = {0}, val, argc;\n"
                "\tstruct pci_dev *pci_ep_dev;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = dev_get_drvdata(dev);\n\n"
                "\t/* input [0]: bdf input[1]: offset to ep config space */\n"
                '\targc = sscanf(buf, "%x %x", &input[0], &input[1]);\n'
                "\tif (argc != 2 || !input[0] || input[0] >= U16_MAX ||\n"
                "\t    input[1] > SZ_4K) {\n"
                '\t\tpr_err("for usage: cat config_dword_read\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tpci_ep_dev = find_pci_dev_from_bdf(input[0],\n"
                "\t\t\t\t\t   pci_domain_nr(pcie_dev->dev->bus));\n"
                "\tif (!pci_ep_dev) {\n"
                '\t\tpr_err("PCIe: RC%d: pci dev for bdf 0x%04x not found\\n",\n'
                "\t\t       pcie_dev->rc_idx, input[0]);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\tpci_read_config_dword(pci_ep_dev, input[1], &val);\n\n"
                '\tpr_info("PCIe: RC%d: bdf 0x%04x: offset: 0x%04x val: 0x%08x\\n",\n'
                "\t\tpcie_dev->rc_idx, input[0], input[1], val);\n\n"
                "\treturn count;\n"
                "}\n"
                "static DEVICE_ATTR_RW(config_dword_read);\n\n"
                "static ssize_t config_dword_write_show(struct device *dev,\n"
                "\t\t\t\t\tstruct device_attribute *attr,\n"
                "\t\t\t\t\tchar *buf)\n"
                "{\n"
                "\treturn scnprintf(buf, PAGE_SIZE,\n"
                '\t\t\t "usage: echo bdf(hex) offset(hex) val(hex) > config_dword_write\\n");\n'
                "}\n\n"
                "static ssize_t config_dword_write_store(struct device *dev,\n"
                "\t\t\t\t\tstruct device_attribute *attr,\n"
                "\t\t\t\t\tconst char *buf, size_t count)\n"
                "{\n"
                "\tint input[3] = {0}, argc;\n"
                "\tstruct pci_dev *pci_ep_dev;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = dev_get_drvdata(dev);\n\n"
                "\t/* input[0]: bdf input[1]: offset to ep config space input[2]: val */\n"
                '\targc = sscanf(buf, "%x %x %x", &input[0], &input[1], &input[2]);\n'
                "\tif (argc != 3 || !input[0] || input[0] >= U16_MAX ||\n"
                "\t    input[1] > SZ_4K) {\n"
                '\t\tpr_err("for usage: cat config_dword_write\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tpci_ep_dev = find_pci_dev_from_bdf(input[0],\n"
                "\t\t\t\t\t   pci_domain_nr(pcie_dev->dev->bus));\n"
                "\tif (!pci_ep_dev) {\n"
                '\t\tpr_err("PCIe: RC%d: pci dev for bdf 0x%04x not found\\n",\n'
                "\t\t       pcie_dev->rc_idx, input[0]);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                '\tpr_info("PCIe: RC%d: bdf 0x%04x: offset: 0x%04x val: 0x%08x\\n",\n'
                "\t\tpcie_dev->rc_idx, input[0], input[1], input[2]);\n\n"
                "\tpci_write_config_dword(pci_ep_dev, input[1], input[2]);\n\n"
                "\treturn count;",
                "static ssize_t config_dword_read_store(struct device *dev,\n"
                "\t\t\t\t\tstruct device_attribute *attr,\n"
                "\t\t\t\t\tconst char *buf, size_t count)\n"
                "{\n"
                "\tu32 input[2] = {0}, val = 0;\n"
                "\tint argc;\n"
                "\tstruct pci_dev *pci_ep_dev;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = dev_get_drvdata(dev);\n\n"
                "\tif (!pcie_dev || !pcie_dev->dev || !pcie_dev->dev->bus)\n"
                "\t\treturn -ENODEV;\n\n"
                "\t/* input [0]: bdf input[1]: offset to ep config space */\n"
                '\targc = sscanf(buf, "%x %x", &input[0], &input[1]);\n'
                "\tif (argc != 2 || !input[0] || input[0] >= U16_MAX ||\n"
                "\t    input[1] > SZ_4K - 4 || (input[1] & 3)) {\n"
                '\t\tpr_err("for usage: cat config_dword_read\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tpci_ep_dev = find_pci_dev_from_bdf(input[0],\n"
                "\t\t\t\t\t   pci_domain_nr(pcie_dev->dev->bus));\n"
                "\tif (!pci_ep_dev) {\n"
                '\t\tpr_err("PCIe: RC%d: pci dev for bdf 0x%04x not found\\n",\n'
                "\t\t       pcie_dev->rc_idx, input[0]);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\tpci_read_config_dword(pci_ep_dev, input[1], &val);\n\n"
                '\tpr_info("PCIe: RC%d: bdf 0x%04x: offset: 0x%04x val: 0x%08x\\n",\n'
                "\t\tpcie_dev->rc_idx, input[0], input[1], val);\n"
                "\tpci_dev_put(pci_ep_dev);\n\n"
                "\treturn count;\n"
                "}\n"
                "static DEVICE_ATTR_RW(config_dword_read);\n\n"
                "static ssize_t config_dword_write_show(struct device *dev,\n"
                "\t\t\t\t\tstruct device_attribute *attr,\n"
                "\t\t\t\t\tchar *buf)\n"
                "{\n"
                "\treturn scnprintf(buf, PAGE_SIZE,\n"
                '\t\t\t "usage: echo bdf(hex) offset(hex) val(hex) > config_dword_write\\n");\n'
                "}\n\n"
                "static ssize_t config_dword_write_store(struct device *dev,\n"
                "\t\t\t\t\tstruct device_attribute *attr,\n"
                "\t\t\t\t\tconst char *buf, size_t count)\n"
                "{\n"
                "\tu32 input[3] = {0};\n"
                "\tint argc;\n"
                "\tstruct pci_dev *pci_ep_dev;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = dev_get_drvdata(dev);\n\n"
                "\tif (!pcie_dev || !pcie_dev->dev || !pcie_dev->dev->bus)\n"
                "\t\treturn -ENODEV;\n\n"
                "\t/* input[0]: bdf input[1]: offset to ep config space input[2]: val */\n"
                '\targc = sscanf(buf, "%x %x %x", &input[0], &input[1], &input[2]);\n'
                "\tif (argc != 3 || !input[0] || input[0] >= U16_MAX ||\n"
                "\t    input[1] > SZ_4K - 4 || (input[1] & 3)) {\n"
                '\t\tpr_err("for usage: cat config_dword_write\\n");\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tpci_ep_dev = find_pci_dev_from_bdf(input[0],\n"
                "\t\t\t\t\t   pci_domain_nr(pcie_dev->dev->bus));\n"
                "\tif (!pci_ep_dev) {\n"
                '\t\tpr_err("PCIe: RC%d: pci dev for bdf 0x%04x not found\\n",\n'
                "\t\t       pcie_dev->rc_idx, input[0]);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                '\tpr_info("PCIe: RC%d: bdf 0x%04x: offset: 0x%04x val: 0x%08x\\n",\n'
                "\t\tpcie_dev->rc_idx, input[0], input[1], input[2]);\n\n"
                "\tpci_write_config_dword(pci_ep_dev, input[1], input[2]);\n"
                "\tpci_dev_put(pci_ep_dev);\n\n"
                "\treturn count;",
            ),
            # F24: CONFIG_DEBUG_FS parse_input, aer_enable, debugfs_init guards
            (
                "static int msm_pcie_debugfs_parse_input(const char __user *buf,\n"
                "\t\t\t\t\tsize_t count, unsigned int *data)\n"
                "{\n"
                "\tunsigned long ret;\n"
                "\tchar *str, *str_temp;\n\n"
                "\tstr = kmalloc(count + 1, GFP_KERNEL);",
                "static int msm_pcie_debugfs_parse_input(const char __user *buf,\n"
                "\t\t\t\t\tsize_t count, unsigned int *data)\n"
                "{\n"
                "\tunsigned long ret;\n"
                "\tchar *str, *str_temp;\n\n"
                "\tif (!count || count >= PAGE_SIZE)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tstr = kmalloc(count + 1, GFP_KERNEL);",
            ),
            (
                "\tfor (i = 0; i < MAX_RC_NUM; i++) {\n"
                "\t\tif (rc_sel & BIT(i)) {\n"
                "\t\t\tmsm_pcie_dev[i].aer_enable = new_aer_enable;",
                "\tfor (i = 0; i < MAX_RC_NUM; i++) {\n"
                "\t\tif ((rc_sel & BIT(i)) && msm_pcie_dev[i].drv_ready &&\n"
                "\t\t    msm_pcie_dev[i].dm_core) {\n"
                "\t\t\tmsm_pcie_dev[i].aer_enable = new_aer_enable;",
            ),
            (
                '\tdent_msm_pcie = debugfs_create_dir("pci-msm", NULL);\n'
                "\tif (IS_ERR(dent_msm_pcie)) {",
                '\tdent_msm_pcie = debugfs_create_dir("pci-msm", NULL);\n'
                "\tif (IS_ERR_OR_NULL(dent_msm_pcie)) {",
            ),
            # F6: bounds-check where and size in msm_pcie_oper_conf
            (
                "\tspin_lock_irqsave(&dev->cfg_lock, dev->irqsave_flags);\n\n"
                "\tif (!dev->cfg_access) {",
                "\tspin_lock_irqsave(&dev->cfg_lock, dev->irqsave_flags);\n\n"
                "\tif (where < 0 || size <= 0 || size > 4 ||\n"
                "\t    where > PCI_CFG_SPACE_EXP_SIZE - size) {\n"
                "\t\t*val = ~0;\n"
                "\t\trv = PCIBIOS_BAD_REGISTER_NUMBER;\n"
                "\t\tgoto unlock;\n"
                "\t}\n\n"
                "\tif (!dev->cfg_access) {",
            ),
            # F16: msm_pcie_gpio_init & msm_pcie_gpio_deinit iterate MSM_PCIE_MAX_GPIO
            (
                "\tfor (i = 0; i < dev->gpio_n; i++) {\n"
                "\t\tinfo = &dev->gpio[i];\n\n"
                "\t\tif (!info->num)\n"
                "\t\t\tcontinue;",
                "\tfor (i = 0; i < MSM_PCIE_MAX_GPIO; i++) {\n"
                "\t\tinfo = &dev->gpio[i];\n\n"
                "\t\tif (!info->num)\n"
                "\t\t\tcontinue;",
            ),
            (
                "\tif (rc)\n"
                "\t\twhile (i--)\n"
                "\t\t\tgpio_free(dev->gpio[i].num);\n\n"
                "\treturn rc;\n"
                "}\n\n"
                "static void msm_pcie_gpio_deinit(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tint i;\n\n"
                '\tPCIE_DBG(dev, "RC%d\\n", dev->rc_idx);\n\n'
                "\tfor (i = 0; i < dev->gpio_n; i++)\n"
                "\t\tgpio_free(dev->gpio[i].num);\n"
                "}",
                "\tif (rc)\n"
                "\t\twhile (i--)\n"
                "\t\t\tif (dev->gpio[i].num)\n"
                "\t\t\t\tgpio_free(dev->gpio[i].num);\n\n"
                "\treturn rc;\n"
                "}\n\n"
                "static void msm_pcie_gpio_deinit(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tint i;\n\n"
                '\tPCIE_DBG(dev, "RC%d\\n", dev->rc_idx);\n\n'
                "\tfor (i = 0; i < MSM_PCIE_MAX_GPIO; i++)\n"
                "\t\tif (dev->gpio[i].num)\n"
                "\t\t\tgpio_free(dev->gpio[i].num);\n"
                "}",
            ),
            # F7: don't clobber rc during msm_pcie_vreg_init rollback
            (
                "\t\t\t\tif (dev->vreg[i].opt_mode) {\n"
                "\t\t\t\t\trc = regulator_set_load(hdl, 0);\n"
                "\t\t\t\t\tif (rc < 0)\n"
                "\t\t\t\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t\t\t\t"PCIe: RC%d can\'t set mode for %s: %d\\n",\n'
                "\t\t\t\t\t\t\tdev->rc_idx,\n"
                "\t\t\t\t\t\t\tdev->vreg[i].name, rc);\n"
                "\t\t\t\t}",
                "\t\t\t\tif (dev->vreg[i].opt_mode) {\n"
                "\t\t\t\t\tint ret = regulator_set_load(hdl, 0);\n\n"
                "\t\t\t\t\tif (ret < 0)\n"
                "\t\t\t\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t\t\t\t"PCIe: RC%d can\'t set mode for %s: %d\\n",\n'
                "\t\t\t\t\t\t\tdev->rc_idx,\n"
                "\t\t\t\t\t\t\tdev->vreg[i].name, ret);\n"
                "\t\t\t\t}",
            ),
            # F8: msm_pcie_clk_init unwind on icc_set_bw & clk_prepare_enable errors
            (
                "\t\trc = icc_set_bw(dev->icc_path, ICC_AVG_BW, ICC_PEAK_BW);\n"
                "\t\tif (rc) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d: failed to set ICC path vote. ret %d\\n",\n'
                "\t\t\t\tdev->rc_idx, rc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
                "\t\trc = icc_set_bw(dev->icc_path, ICC_AVG_BW, ICC_PEAK_BW);\n"
                "\t\tif (rc) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d: failed to set ICC path vote. ret %d\\n",\n'
                "\t\t\t\tdev->rc_idx, rc);\n"
                "\t\t\tif (dev->pipe_clk_mux && dev->ref_clk_src)\n"
                "\t\t\t\tclk_set_parent(dev->pipe_clk_mux,\n"
                "\t\t\t\t\t       dev->ref_clk_src);\n"
                "\t\t\tregulator_disable(dev->gdsc);\n"
                "\t\t\treturn rc;\n"
                "\t\t}",
            ),
            (
                "\t\trc = clk_prepare_enable(info->hdl);\n\n"
                "\t\tif (rc)\n"
                '\t\t\tPCIE_ERR(dev, "PCIe: RC%d failed to enable clk %s\\n",\n'
                "\t\t\t\tdev->rc_idx, info->name);\n"
                "\t\telse\n"
                '\t\t\tPCIE_DBG2(dev, "enable clk %s for RC%d.\\n",\n'
                "\t\t\t\tinfo->name, dev->rc_idx);\n"
                "\t}\n\n"
                "\tif (rc) {\n"
                '\t\tPCIE_DBG(dev, "RC%d disable clocks for error handling.\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\twhile (i--) {\n"
                "\t\t\tstruct clk *hdl = dev->clk[i].hdl;\n\n"
                "\t\t\tif (hdl)\n"
                "\t\t\t\tclk_disable_unprepare(hdl);\n"
                "\t\t}\n\n"
                "\t\t/* switch pipe clock mux to xo before turning off gdsc */\n"
                "\t\tif (dev->pipe_clk_mux && dev->ref_clk_src)\n"
                "\t\t\tclk_set_parent(dev->pipe_clk_mux, dev->ref_clk_src);\n\n"
                "\t\tregulator_disable(dev->gdsc);\n"
                "\t}",
                "\t\trc = clk_prepare_enable(info->hdl);\n\n"
                "\t\tif (rc) {\n"
                '\t\t\tPCIE_ERR(dev, "PCIe: RC%d failed to enable clk %s\\n",\n'
                "\t\t\t\tdev->rc_idx, info->name);\n"
                "\t\t\tbreak;\n"
                "\t\t} else {\n"
                '\t\t\tPCIE_DBG2(dev, "enable clk %s for RC%d.\\n",\n'
                "\t\t\t\tinfo->name, dev->rc_idx);\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tif (rc) {\n"
                '\t\tPCIE_DBG(dev, "RC%d disable clocks for error handling.\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\twhile (i--) {\n"
                "\t\t\tstruct clk *hdl = dev->clk[i].hdl;\n\n"
                "\t\t\tif (hdl)\n"
                "\t\t\t\tclk_disable_unprepare(hdl);\n"
                "\t\t}\n\n"
                "\t\tif (dev->icc_path)\n"
                "\t\t\ticc_set_bw(dev->icc_path, 0, 0);\n\n"
                "\t\t/* switch pipe clock mux to xo before turning off gdsc */\n"
                "\t\tif (dev->pipe_clk_mux && dev->ref_clk_src)\n"
                "\t\t\tclk_set_parent(dev->pipe_clk_mux, dev->ref_clk_src);\n\n"
                "\t\tregulator_disable(dev->gdsc);\n"
                "\t\treturn rc;\n"
                "\t}",
            ),
            # F8: msm_pcie_pipe_clk_init break & return rc on clock enable error
            (
                "\t\trc = clk_prepare_enable(info->hdl);\n\n"
                "\t\tif (rc)\n"
                '\t\t\tPCIE_ERR(dev, "PCIe: RC%d failed to enable clk %s.\\n",\n'
                "\t\t\t\tdev->rc_idx, info->name);\n"
                "\t\telse\n"
                '\t\t\tPCIE_DBG2(dev, "RC%d enabled pipe clk %s.\\n",\n'
                "\t\t\t\tdev->rc_idx, info->name);\n"
                "\t}\n\n"
                "\tif (rc) {\n"
                '\t\tPCIE_DBG(dev, "RC%d disable pipe clocks for error handling.\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\twhile (i--)\n"
                "\t\t\tif (dev->pipeclk[i].hdl)\n"
                "\t\t\t\tclk_disable_unprepare(dev->pipeclk[i].hdl);\n"
                "\t}",
                "\t\trc = clk_prepare_enable(info->hdl);\n\n"
                "\t\tif (rc) {\n"
                '\t\t\tPCIE_ERR(dev, "PCIe: RC%d failed to enable clk %s.\\n",\n'
                "\t\t\t\tdev->rc_idx, info->name);\n"
                "\t\t\tbreak;\n"
                "\t\t} else {\n"
                '\t\t\tPCIE_DBG2(dev, "RC%d enabled pipe clk %s.\\n",\n'
                "\t\t\t\tdev->rc_idx, info->name);\n"
                "\t\t}\n"
                "\t}\n\n"
                "\tif (rc) {\n"
                '\t\tPCIE_DBG(dev, "RC%d disable pipe clocks for error handling.\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\twhile (i--)\n"
                "\t\t\tif (dev->pipeclk[i].hdl)\n"
                "\t\t\t\tclk_disable_unprepare(dev->pipeclk[i].hdl);\n"
                "\t\treturn rc;\n"
                "\t}",
            ),
            # F8: pcie_phy_init check pipe_clk_init and unwind on timeout
            (
                "\t/* Enable the pipe clock */\n"
                "\tret = msm_pcie_pipe_clk_init(dev);\n\n"
                "\t/* ensure that changes propagated to the hardware */",
                "\t/* Enable the pipe clock */\n"
                "\tret = msm_pcie_pipe_clk_init(dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                "\t/* ensure that changes propagated to the hardware */",
            ),
            (
                "\tif (!pcie_phy_is_ready(dev)) {\n"
                '\t\tPCIE_ERR(dev, "PCIe PHY RC%d failed to come up!\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tpcie_phy_dump(dev);\n"
                "\t\treturn -ENODEV;\n"
                "\t}",
                "\tif (!pcie_phy_is_ready(dev)) {\n"
                '\t\tPCIE_ERR(dev, "PCIe PHY RC%d failed to come up!\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tpcie_phy_dump(dev);\n"
                "\t\tif (dev->phy_power_down_offset)\n"
                "\t\t\tmsm_pcie_write_reg(dev->phy,\n"
                "\t\t\t\t\t   dev->phy_power_down_offset, 0);\n"
                "\t\tmsm_pcie_pipe_clk_deinit(dev);\n"
                "\t\treturn -ENODEV;\n"
                "\t}",
            ),
            # F9: msm_pcie_get_clk bounds check and devm_clk_get conversion
            (
                "\tcnt = of_property_count_elems_of_size((&pdev->dev)->of_node,\n"
                '\t\t\t"max-clock-frequency-hz", sizeof(u32));\n'
                "\tif (cnt <= 0)\n"
                "\t\treturn -EINVAL;",
                "\tcnt = of_property_count_elems_of_size((&pdev->dev)->of_node,\n"
                '\t\t\t"max-clock-frequency-hz", sizeof(u32));\n'
                "\tif (cnt <= 0 || cnt > (MSM_PCIE_MAX_CLK + MSM_PCIE_MAX_PIPE_CLK))\n"
                "\t\treturn -EINVAL;",
            ),
            (
                '\tpcie_dev->pipe_clk_mux = clk_get(&pdev->dev, "pcie_pipe_clk_mux");\n'
                "\tif (IS_ERR(pcie_dev->pipe_clk_mux))\n"
                "\t\tpcie_dev->pipe_clk_mux = NULL;\n\n"
                "\tpcie_dev->pipe_clk_ext_src = clk_get(&pdev->dev,\n"
                '\t\t\t\t\t"pcie_pipe_clk_ext_src");\n'
                "\tif (IS_ERR(pcie_dev->pipe_clk_ext_src))\n"
                "\t\tpcie_dev->pipe_clk_ext_src = NULL;\n\n"
                '\tscnprintf(ref_clk_src, MAX_PROP_SIZE, "pcie_%d_ref_clk_src",\n'
                "\t\tpcie_dev->rc_idx);\n"
                "\tpcie_dev->ref_clk_src = clk_get(&pdev->dev, ref_clk_src);",
                '\tpcie_dev->pipe_clk_mux = devm_clk_get(&pdev->dev, "pcie_pipe_clk_mux");\n'
                "\tif (IS_ERR(pcie_dev->pipe_clk_mux))\n"
                "\t\tpcie_dev->pipe_clk_mux = NULL;\n\n"
                "\tpcie_dev->pipe_clk_ext_src = devm_clk_get(&pdev->dev,\n"
                '\t\t\t\t\t"pcie_pipe_clk_ext_src");\n'
                "\tif (IS_ERR(pcie_dev->pipe_clk_ext_src))\n"
                "\t\tpcie_dev->pipe_clk_ext_src = NULL;\n\n"
                '\tscnprintf(ref_clk_src, MAX_PROP_SIZE, "pcie_%d_ref_clk_src",\n'
                "\t\tpcie_dev->rc_idx);\n"
                "\tpcie_dev->ref_clk_src = devm_clk_get(&pdev->dev, ref_clk_src);",
            ),
            # F17: msm_pcie_get_phy null pointers on failure
            (
                '\tof_get_property(pdev->dev.of_node, "qcom,phy-sequence", &size);\n'
                "\tif (!size) {\n"
                "\t\tPCIE_DBG(pcie_dev,\n"
                '\t\t\t"PCIe: RC%d: phy sequence is not present in DT\\n",\n'
                "\t\t\tpcie_dev->rc_idx);\n"
                "\t\treturn 0;\n"
                "\t}\n\n"
                "\tpcie_dev->phy_sequence = devm_kzalloc(&pdev->dev, size, GFP_KERNEL);\n"
                "\tif (!pcie_dev->phy_sequence)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tpcie_dev->phy_len = size / sizeof(*pcie_dev->phy_sequence);\n\n"
                "\tret = of_property_read_u32_array(pdev->dev.of_node,\n"
                '\t\t\t\t"qcom,phy-sequence",\n'
                "\t\t\t\t(unsigned int *)pcie_dev->phy_sequence,\n"
                "\t\t\t\tsize / sizeof(pcie_dev->phy_sequence->offset));\n"
                "\tif (ret) {\n"
                "\t\tdevm_kfree(&pdev->dev, pcie_dev->phy_sequence);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                '\tif (!of_get_property(pdev->dev.of_node, "qcom,phy-sequence", &size) ||\n'
                "\t    size <= 0) {\n"
                "\t\tPCIE_DBG(pcie_dev,\n"
                '\t\t\t"PCIe: RC%d: phy sequence is not present in DT\\n",\n'
                "\t\t\tpcie_dev->rc_idx);\n"
                "\t\treturn 0;\n"
                "\t}\n\n"
                "\tpcie_dev->phy_sequence = devm_kzalloc(&pdev->dev, size, GFP_KERNEL);\n"
                "\tif (!pcie_dev->phy_sequence)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tpcie_dev->phy_len = size / sizeof(*pcie_dev->phy_sequence);\n\n"
                "\tret = of_property_read_u32_array(pdev->dev.of_node,\n"
                '\t\t\t\t"qcom,phy-sequence",\n'
                "\t\t\t\t(unsigned int *)pcie_dev->phy_sequence,\n"
                "\t\t\t\tsize / sizeof(pcie_dev->phy_sequence->offset));\n"
                "\tif (ret) {\n"
                "\t\tdevm_kfree(&pdev->dev, pcie_dev->phy_sequence);\n"
                "\t\tpcie_dev->phy_sequence = NULL;\n"
                "\t\tpcie_dev->phy_len = 0;\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            # F17: msm_pcie_get_reg require parf/phy/elbi/dm_core/conf
            (
                "\tpcie_dev->rumi = pcie_dev->res[MSM_PCIE_RES_RUMI].base;\n\n"
                "\treturn 0;\n"
                "}",
                "\tpcie_dev->rumi = pcie_dev->res[MSM_PCIE_RES_RUMI].base;\n\n"
                "\tif (!pcie_dev->parf || !pcie_dev->phy || !pcie_dev->elbi ||\n"
                "\t    !pcie_dev->dm_core || !pcie_dev->conf) {\n"
                "\t\tPCIE_ERR(pcie_dev,\n"
                '\t\t\t"PCIe: RC%d: missing required register resources\\n",\n'
                "\t\t\tpcie_dev->rc_idx);\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n\n"
                "\treturn 0;\n"
                "}",
            ),
            # F17: msm_pcie_get_resources err_icc_put & msm_pcie_release_resources icc_put/phy NULL
            (
                '\tdev->icc_path = of_icc_get(&pdev->dev, "icc_path");\n'
                "\tif (IS_ERR(dev->icc_path)) {\n"
                "\t\tret = dev->icc_path ? PTR_ERR(dev->icc_path) : -EINVAL;\n\n"
                '\t\tPCIE_ERR(dev, "PCIe: RC%d: failed to get ICC path: %d\\n",\n'
                "\t\t\tdev->rc_idx, ret);\n\n"
                "\t\treturn ret;\n"
                "\t}",
                '\tdev->icc_path = of_icc_get(&pdev->dev, "icc_path");\n'
                "\tif (IS_ERR(dev->icc_path)) {\n"
                "\t\tret = PTR_ERR(dev->icc_path);\n"
                "\t\tdev->icc_path = NULL;\n\n"
                '\t\tPCIE_ERR(dev, "PCIe: RC%d: failed to get ICC path: %d\\n",\n'
                "\t\t\tdev->rc_idx, ret);\n\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
            (
                "\tret = msm_pcie_get_tcsr_values(dev, pdev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                "\tret = msm_pcie_get_clk(dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                "\tret = msm_pcie_get_vreg(dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                "\tret = msm_pcie_get_reset(dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                "\tret = msm_pcie_get_bw_scale(dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                "\tret = msm_pcie_get_phy(dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                "\tret = msm_pcie_get_iommu_map(dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                "\tret = msm_pcie_get_gpio(dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                "\tret = msm_pcie_get_reg(dev);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                '\tPCIE_DBG(dev, "RC%d: exit\\n", dev->rc_idx);\n\n'
                "\treturn 0;\n"
                "}\n\n"
                "static void msm_pcie_release_resources(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tdev->parf = NULL;\n"
                "\tdev->elbi = NULL;\n"
                "\tdev->iatu = NULL;\n"
                "\tdev->dm_core = NULL;\n"
                "\tdev->conf = NULL;\n"
                "\tdev->mhi = NULL;\n"
                "\tdev->tcsr = NULL;\n"
                "\tdev->rumi = NULL;\n"
                "}",
                "\tret = msm_pcie_get_tcsr_values(dev, pdev);\n"
                "\tif (ret)\n"
                "\t\tgoto err_icc_put;\n\n"
                "\tret = msm_pcie_get_clk(dev);\n"
                "\tif (ret)\n"
                "\t\tgoto err_icc_put;\n\n"
                "\tret = msm_pcie_get_vreg(dev);\n"
                "\tif (ret)\n"
                "\t\tgoto err_icc_put;\n\n"
                "\tret = msm_pcie_get_reset(dev);\n"
                "\tif (ret)\n"
                "\t\tgoto err_icc_put;\n\n"
                "\tret = msm_pcie_get_bw_scale(dev);\n"
                "\tif (ret)\n"
                "\t\tgoto err_icc_put;\n\n"
                "\tret = msm_pcie_get_phy(dev);\n"
                "\tif (ret)\n"
                "\t\tgoto err_icc_put;\n\n"
                "\tret = msm_pcie_get_iommu_map(dev);\n"
                "\tif (ret)\n"
                "\t\tgoto err_icc_put;\n\n"
                "\tret = msm_pcie_get_gpio(dev);\n"
                "\tif (ret)\n"
                "\t\tgoto err_icc_put;\n\n"
                "\tret = msm_pcie_get_reg(dev);\n"
                "\tif (ret)\n"
                "\t\tgoto err_icc_put;\n\n"
                '\tPCIE_DBG(dev, "RC%d: exit\\n", dev->rc_idx);\n\n'
                "\treturn 0;\n\n"
                "err_icc_put:\n"
                "\tif (dev->icc_path) {\n"
                "\t\ticc_put(dev->icc_path);\n"
                "\t\tdev->icc_path = NULL;\n"
                "\t}\n"
                "\treturn ret;\n"
                "}\n\n"
                "static void msm_pcie_release_resources(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tif (dev->icc_path) {\n"
                "\t\ticc_put(dev->icc_path);\n"
                "\t\tdev->icc_path = NULL;\n"
                "\t}\n"
                "\tdev->parf = NULL;\n"
                "\tdev->phy = NULL;\n"
                "\tdev->elbi = NULL;\n"
                "\tdev->iatu = NULL;\n"
                "\tdev->dm_core = NULL;\n"
                "\tdev->conf = NULL;\n"
                "\tdev->mhi = NULL;\n"
                "\tdev->tcsr = NULL;\n"
                "\tdev->rumi = NULL;\n"
                "}",
            ),
            # F18: ntn3_i2c_write/read short transfer mapping, dump_regs & de_emphasis_wa
            (
                "\tret = i2c_transfer(client->adapter, &msg, 1);\n\n"
                "\treturn ret == 1 ? 0 : ret;",
                "\tret = i2c_transfer(client->adapter, &msg, 1);\n\n"
                "\treturn ret == 1 ? 0 : (ret < 0 ? ret : -EIO);",
            ),
            (
                "\tret = i2c_transfer(client->adapter, &msg[0], 2);\n"
                "\tif (ret != 2)\n"
                "\t\treturn ret;",
                "\tret = i2c_transfer(client->adapter, &msg[0], 2);\n"
                "\tif (ret != 2)\n"
                "\t\treturn ret < 0 ? ret : -EIO;",
            ),
            (
                "static void ntn3_dump_regs(struct pcie_i2c_ctrl *i2c_ctrl)\n"
                "{\n"
                "\tint i, val;",
                "static void ntn3_dump_regs(struct pcie_i2c_ctrl *i2c_ctrl)\n"
                "{\n"
                "\tint i;\n"
                "\tu32 val = 0;",
            ),
            (
                "static void ntn3_de_emphasis_wa(struct pcie_i2c_ctrl *i2c_ctrl)\n"
                "{\n"
                "\tint i, val, ret, rd_val;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = container_of(i2c_ctrl,\n"
                "\t\t\t\t\t\t       struct msm_pcie_dev_t,\n"
                "\t\t\t\t\t\t       i2c_ctrl);\n"
                "\tret = i2c_ctrl->client_i2c_read(i2c_ctrl->client,\n"
                "\t\t\t i2c_ctrl->version_reg, &rd_val);\n"
                "\tif (ret) {\n"
                '\t\tPCIE_DBG(pcie_dev, "PCIe: RC%d: gpio version reg read failed : %d\\n",\n'
                "\t\t\t\t pcie_dev->rc_idx, ret);\n"
                "\t}",
                "static void ntn3_de_emphasis_wa(struct pcie_i2c_ctrl *i2c_ctrl)\n"
                "{\n"
                "\tint i, ret;\n"
                "\tu32 val = 0, rd_val = ~0U;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = container_of(i2c_ctrl,\n"
                "\t\t\t\t\t\t       struct msm_pcie_dev_t,\n"
                "\t\t\t\t\t\t       i2c_ctrl);\n\n"
                "\tif (!i2c_ctrl->client || !i2c_ctrl->client_i2c_read ||\n"
                "\t    !i2c_ctrl->client_i2c_write)\n"
                "\t\treturn;\n\n"
                "\tret = i2c_ctrl->client_i2c_read(i2c_ctrl->client,\n"
                "\t\t\t i2c_ctrl->version_reg, &rd_val);\n"
                "\tif (ret) {\n"
                "\t\trd_val = ~0U;\n"
                '\t\tPCIE_DBG(pcie_dev, "PCIe: RC%d: gpio version reg read failed : %d\\n",\n'
                "\t\t\t\t pcie_dev->rc_idx, ret);\n"
                "\t}",
            ),
            # F8: msm_pcie_enable split phy_fail vs link_fail and guard dev->dev
            (
                "\t/* init PCIe PHY */\n"
                "\tret = pcie_phy_init(dev);\n"
                "\tif (ret)\n"
                "\t\tgoto link_fail;",
                "\t/* init PCIe PHY */\n"
                "\tret = pcie_phy_init(dev);\n"
                "\tif (ret)\n"
                "\t\tgoto phy_fail;",
            ),
            (
                "\tif (dev->enumerated)\n"
                "\t\tmsm_msi_config(dev_get_msi_domain(&dev->dev->dev));",
                "\tif (dev->enumerated && dev->dev)\n"
                "\t\tmsm_msi_config(dev_get_msi_domain(&dev->dev->dev));",
            ),
            (
                "\tmsm_pcie_pipe_clk_deinit(dev);\n"
                "\tmsm_pcie_clk_deinit(dev);\n"
                "clk_fail:\n"
                "\tmsm_pcie_vreg_deinit(dev);",
                "\tmsm_pcie_pipe_clk_deinit(dev);\n"
                "phy_fail:\n"
                "\tif (msm_pcie_keep_resources_on & BIT(dev->rc_idx))\n"
                "\t\tgoto out;\n\n"
                "\tmsm_pcie_clk_deinit(dev);\n"
                "clk_fail:\n"
                "\tmsm_pcie_vreg_deinit(dev);",
            ),
            # F11: guard dev->dev in msm_pcie_disable
            (
                "\t/* suspend access to MSI register. resume access in msm_msi_config */\n"
                "\tmsm_msi_config_access(dev_get_msi_domain(&dev->dev->dev), false);",
                "\t/* suspend access to MSI register. resume access in msm_msi_config */\n"
                "\tif (dev->dev)\n"
                "\t\tmsm_msi_config_access(dev_get_msi_domain(&dev->dev->dev),\n"
                "\t\t\t\t      false);",
            ),
            # F10: bound collision loop & inner update loop in msm_pcie_config_sid
            (
                "\t\t__be16 bdf_be = cpu_to_be16(sid_info->bdf);\n\n"
                "\t\thash = crc8(msm_pcie_crc8_table, (u8 *)&bdf_be, sizeof(bdf_be),\n"
                "\t\t\t0);\n\n"
                "\t\tval = readl_relaxed(bdf_to_sid_base + hash * sizeof(u32));\n\n"
                "\t\t/* if there is a collision, look for next available entry */\n"
                "\t\twhile (val) {\n"
                "\t\t\tu8 current_hash = hash++;\n"
                "\t\t\tu8 next_mask = 0xff;\n\n"
                "\t\t\t/* if NEXT is NULL then update current entry */\n"
                "\t\t\tif (!(val & next_mask)) {\n"
                "\t\t\t\tint j;\n\n"
                "\t\t\t\tval |= (u32)hash;\n"
                "\t\t\t\tmsm_pcie_write_reg(bdf_to_sid_base,\n"
                "\t\t\t\t\tcurrent_hash * sizeof(u32), val);\n\n"
                "\t\t\t\t/* sid_info of current hash and update it */\n"
                "\t\t\t\tfor (j = 0; j < dev->sid_info_len; j++) {\n"
                "\t\t\t\t\tif (dev->sid_info[j].hash !=\n"
                "\t\t\t\t\t\tcurrent_hash)\n"
                "\t\t\t\t\t\tcontinue;\n\n"
                "\t\t\t\t\tdev->sid_info[j].next_hash = hash;\n"
                "\t\t\t\t\tdev->sid_info[j].value = val;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n\n"
                "\t\t\tval = readl_relaxed(bdf_to_sid_base +\n"
                "\t\t\t\thash * sizeof(u32));\n"
                "\t\t}",
                "\t\t__be16 bdf_be = cpu_to_be16(sid_info->bdf);\n"
                "\t\tint retries = CRC8_TABLE_SIZE;\n\n"
                "\t\thash = crc8(msm_pcie_crc8_table, (u8 *)&bdf_be, sizeof(bdf_be),\n"
                "\t\t\t0);\n\n"
                "\t\tval = readl_relaxed(bdf_to_sid_base + hash * sizeof(u32));\n\n"
                "\t\t/* if there is a collision, look for next available entry */\n"
                "\t\twhile (val && retries--) {\n"
                "\t\t\tu8 current_hash = hash++;\n"
                "\t\t\tu8 next_mask = 0xff;\n\n"
                "\t\t\t/* if NEXT is NULL then update current entry */\n"
                "\t\t\tif (!(val & next_mask)) {\n"
                "\t\t\t\tint j;\n\n"
                "\t\t\t\tval |= (u32)hash;\n"
                "\t\t\t\tmsm_pcie_write_reg(bdf_to_sid_base,\n"
                "\t\t\t\t\tcurrent_hash * sizeof(u32), val);\n\n"
                "\t\t\t\t/* sid_info of current hash and update it */\n"
                "\t\t\t\tfor (j = 0; j < i; j++) {\n"
                "\t\t\t\t\tif (dev->sid_info[j].hash !=\n"
                "\t\t\t\t\t\tcurrent_hash)\n"
                "\t\t\t\t\t\tcontinue;\n\n"
                "\t\t\t\t\tdev->sid_info[j].next_hash = hash;\n"
                "\t\t\t\t\tdev->sid_info[j].value = val;\n"
                "\t\t\t\t\tbreak;\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n\n"
                "\t\t\tval = readl_relaxed(bdf_to_sid_base +\n"
                "\t\t\t\thash * sizeof(u32));\n"
                "\t\t}\n\n"
                "\t\tif (val) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d: BDF-to-SID table full for BDF 0x%x\\n",\n'
                "\t\t\t\tdev->rc_idx, sid_info->bdf);\n"
                "\t\t\tcontinue;\n"
                "\t\t}",
            ),
            # F11: msm_pcie_enumerate bounds check, error unwind, move enumerated/drv_connect
            (
                "int msm_pcie_enumerate(u32 rc_idx)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct msm_pcie_dev_t *dev = &msm_pcie_dev[rc_idx];\n"
                "\tstruct pci_dev *pcidev = NULL;\n"
                "\tstruct pci_host_bridge *bridge;\n"
                "\tbool found = false;\n"
                "\tstruct pci_bus *bus, *child;\n"
                "\tresource_size_t iobase = 0;\n"
                "\tu32 ids, vendor_id, device_id;\n"
                "\tLIST_HEAD(res);\n\n"
                "\tmutex_lock(&dev->enumerate_lock);",
                "int msm_pcie_enumerate(u32 rc_idx)\n"
                "{\n"
                "\tint ret = 0;\n"
                "\tstruct msm_pcie_dev_t *dev;\n"
                "\tstruct pci_dev *pcidev = NULL;\n"
                "\tstruct pci_host_bridge *bridge;\n"
                "\tbool found = false;\n"
                "\tstruct pci_bus *bus, *child;\n"
                "\tresource_size_t iobase = 0;\n"
                "\tu32 ids, vendor_id, device_id;\n"
                "\tLIST_HEAD(res);\n\n"
                "\tif (rc_idx >= MAX_RC_NUM) {\n"
                '\t\tpr_err("PCIe: invalid rc index %u\\n", rc_idx);\n'
                "\t\treturn -EINVAL;\n"
                "\t}\n\n"
                "\tdev = &msm_pcie_dev[rc_idx];\n"
                "\tmutex_lock(&dev->enumerate_lock);",
            ),
            (
                "\tbridge = devm_pci_alloc_host_bridge(&dev->pdev->dev, sizeof(*dev));\n"
                "\tif (!bridge) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tret = devm_of_pci_get_host_bridge_resources(&dev->pdev->dev, 0, 0xff,\n"
                "\t\t\t\t\t\t&res, &iobase);\n"
                "\tif (ret) {\n"
                "\t\tPCIE_ERR(dev,\n"
                '\t\t\t"PCIe: RC%d: failed to get host bridge resources. ret: %d\\n",\n'
                "\t\t\tdev->rc_idx, ret);\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tret = devm_request_pci_bus_resources(&dev->pdev->dev, &res);\n"
                "\tif (ret) {\n"
                "\t\tPCIE_ERR(dev,\n"
                '\t\t\t"PCIe: RC%d: failed to request pci bus resources %d\\n",\n'
                "\t\t\tdev->rc_idx, ret);\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tret = msm_msi_init(&dev->pdev->dev);\n"
                "\tif (ret)\n"
                "\t\tgoto out;\n\n"
                "\tlist_splice_init(&res, &bridge->windows);\n"
                "\tbridge->dev.parent = &dev->pdev->dev;\n"
                "\tbridge->sysdata = dev;\n"
                "\tbridge->busnr = 0;\n"
                "\tbridge->ops = &msm_pcie_ops;\n"
                "\tbridge->map_irq = of_irq_parse_and_map_pci;\n"
                "\tbridge->swizzle_irq = pci_common_swizzle;\n\n"
                "\tret = pci_scan_root_bus_bridge(bridge);\n"
                "\tif (ret) {\n"
                '\t\tPCIE_ERR(dev, "PCIe: RC%d: failed to scan root bus %d\\n",\n'
                "\t\t\tdev->rc_idx, ret);\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tbus = bridge->bus;\n\n"
                "\tpci_assign_unassigned_bus_resources(bus);\n"
                "\tlist_for_each_entry(child, &bus->children, node)\n"
                "\t\tpcie_bus_configure_settings(child);\n\n"
                "\tpci_bus_add_devices(bus);\n\n"
                "\tdev->enumerated = true;\n"
                "\tschedule_work(&pcie_drv.drv_connect);\n\n"
                "\tmsm_pcie_write_mask(dev->dm_core +\n"
                "\t\tPCIE20_COMMAND_STATUS, 0, BIT(2)|BIT(1));\n\n"
                "\tif (dev->cpl_timeout && dev->bridge_found)\n"
                "\t\tmsm_pcie_write_reg_field(dev->dm_core,\n"
                "\t\t\tPCIE20_DEVICE_CONTROL2_STATUS2, 0xf, dev->cpl_timeout);\n\n"
                "\tdo {\n"
                "\t\tpcidev = pci_get_device(vendor_id, device_id, pcidev);\n"
                "\t\tif (pcidev && (dev == (struct msm_pcie_dev_t *)\n"
                "\t\t\tPCIE_BUS_PRIV_DATA(pcidev->bus))) {\n"
                "\t\t\tdev->dev = pcidev;\n"
                "\t\t\tfound = true;\n"
                "\t\t}\n"
                "\t} while (!found && pcidev);\n\n"
                "\tif (!pcidev) {\n"
                '\t\tPCIE_ERR(dev, "PCIe: RC%d: Did not find PCI device.\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tpci_walk_bus(dev->dev->bus, msm_pcie_config_device_info, dev);\n\n"
                "\tpci_save_state(pcidev);\n"
                "\tdev->default_state = pci_store_saved_state(pcidev);\n"
                "out:",
                "\tbridge = devm_pci_alloc_host_bridge(&dev->pdev->dev, sizeof(*dev));\n"
                "\tif (!bridge) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_disable;\n"
                "\t}\n\n"
                "\tret = devm_of_pci_get_host_bridge_resources(&dev->pdev->dev, 0, 0xff,\n"
                "\t\t\t\t\t\t&res, &iobase);\n"
                "\tif (ret) {\n"
                "\t\tPCIE_ERR(dev,\n"
                '\t\t\t"PCIe: RC%d: failed to get host bridge resources. ret: %d\\n",\n'
                "\t\t\tdev->rc_idx, ret);\n"
                "\t\tgoto err_disable;\n"
                "\t}\n\n"
                "\tret = devm_request_pci_bus_resources(&dev->pdev->dev, &res);\n"
                "\tif (ret) {\n"
                "\t\tPCIE_ERR(dev,\n"
                '\t\t\t"PCIe: RC%d: failed to request pci bus resources %d\\n",\n'
                "\t\t\tdev->rc_idx, ret);\n"
                "\t\tgoto err_disable;\n"
                "\t}\n\n"
                "\tret = msm_msi_init(&dev->pdev->dev);\n"
                "\tif (ret)\n"
                "\t\tgoto err_disable;\n\n"
                "\tlist_splice_init(&res, &bridge->windows);\n"
                "\tbridge->dev.parent = &dev->pdev->dev;\n"
                "\tbridge->sysdata = dev;\n"
                "\tbridge->busnr = 0;\n"
                "\tbridge->ops = &msm_pcie_ops;\n"
                "\tbridge->map_irq = of_irq_parse_and_map_pci;\n"
                "\tbridge->swizzle_irq = pci_common_swizzle;\n\n"
                "\tret = pci_scan_root_bus_bridge(bridge);\n"
                "\tif (ret) {\n"
                '\t\tPCIE_ERR(dev, "PCIe: RC%d: failed to scan root bus %d\\n",\n'
                "\t\t\tdev->rc_idx, ret);\n"
                "\t\tgoto err_disable;\n"
                "\t}\n\n"
                "\tbus = bridge->bus;\n\n"
                "\tpci_assign_unassigned_bus_resources(bus);\n"
                "\tlist_for_each_entry(child, &bus->children, node)\n"
                "\t\tpcie_bus_configure_settings(child);\n\n"
                "\tpci_bus_add_devices(bus);\n\n"
                "\tmsm_pcie_write_mask(dev->dm_core +\n"
                "\t\tPCIE20_COMMAND_STATUS, 0, BIT(2)|BIT(1));\n\n"
                "\tif (dev->cpl_timeout && dev->bridge_found)\n"
                "\t\tmsm_pcie_write_reg_field(dev->dm_core,\n"
                "\t\t\tPCIE20_DEVICE_CONTROL2_STATUS2, 0xf, dev->cpl_timeout);\n\n"
                "\tdo {\n"
                "\t\tpcidev = pci_get_device(vendor_id, device_id, pcidev);\n"
                "\t\tif (pcidev && (dev == (struct msm_pcie_dev_t *)\n"
                "\t\t\tPCIE_BUS_PRIV_DATA(pcidev->bus))) {\n"
                "\t\t\tdev->dev = pcidev;\n"
                "\t\t\tfound = true;\n"
                "\t\t}\n"
                "\t} while (!found && pcidev);\n\n"
                "\tif (!pcidev) {\n"
                '\t\tPCIE_ERR(dev, "PCIe: RC%d: Did not find PCI device.\\n",\n'
                "\t\t\tdev->rc_idx);\n"
                "\t\tret = -ENODEV;\n"
                "\t\tgoto err_disable;\n"
                "\t}\n\n"
                "\tpci_walk_bus(dev->dev->bus, msm_pcie_config_device_info, dev);\n\n"
                "\tpci_save_state(pcidev);\n"
                "\tdev->default_state = pci_store_saved_state(pcidev);\n\n"
                "\tdev->enumerated = true;\n"
                "\tschedule_work(&pcie_drv.drv_connect);\n"
                "\tgoto out;\n\n"
                "err_disable:\n"
                "\tpci_free_resource_list(&res);\n"
                "\tmsm_pcie_disable(dev);\n"
                "out:",
            ),
            # F12: cache callback and options before unlocking in msm_pcie_notify_client
            (
                "\tstruct msm_pcie_notify client_notify;\n"
                "\tunsigned long flags;\n\n"
                "\tspin_lock_irqsave(&dev->evt_reg_list_lock, flags);\n"
                "\tlist_for_each_entry_safe(reg_itr, temp, &dev->event_reg_list, node) {\n"
                "\t\tif ((reg_itr->events & event) && reg_itr->callback) {\n"
                "\t\t\tnotify = &reg_itr->notify;\n"
                "\t\t\tclient_notify.event = event;\n"
                "\t\t\tclient_notify.user = reg_itr->user;\n"
                "\t\t\tclient_notify.data = notify->data;\n"
                "\t\t\tclient_notify.options = notify->options;\n"
                '\t\t\tPCIE_DUMP(dev, "PCIe: callback RC%d for event %d\\n",\n'
                "\t\t\t\t  dev->rc_idx, event);\n\n"
                "\t\t\t/* Release spinlock before notifying client driver\n"
                "\t\t\t * and acquire it once done because once host notifies\n"
                "\t\t\t * client driver with an event, client can schedule an\n"
                "\t\t\t * recovery in same context before returning and\n"
                "\t\t\t * expects an new event which could cause an race\n"
                "\t\t\t * condition if spinlock is acquired.\n"
                "\t\t\t */\n"
                "\t\t\tspin_unlock_irqrestore(&dev->evt_reg_list_lock, flags);\n\n"
                "\t\t\treg_itr->callback(&client_notify);\n\n"
                "\t\t\tspin_lock_irqsave(&dev->evt_reg_list_lock, flags);\n"
                "\t\t\tif ((reg_itr->options & MSM_PCIE_CONFIG_NO_RECOVERY) &&",
                "\tstruct msm_pcie_notify client_notify;\n"
                "\tvoid (*cb)(struct msm_pcie_notify *notify);\n"
                "\tu32 reg_options;\n"
                "\tunsigned long flags;\n\n"
                "\tspin_lock_irqsave(&dev->evt_reg_list_lock, flags);\n"
                "\tlist_for_each_entry_safe(reg_itr, temp, &dev->event_reg_list, node) {\n"
                "\t\tif ((reg_itr->events & event) && reg_itr->callback) {\n"
                "\t\t\tnotify = &reg_itr->notify;\n"
                "\t\t\tcb = reg_itr->callback;\n"
                "\t\t\treg_options = reg_itr->options;\n"
                "\t\t\tclient_notify.event = event;\n"
                "\t\t\tclient_notify.user = reg_itr->user;\n"
                "\t\t\tclient_notify.data = notify->data;\n"
                "\t\t\tclient_notify.options = notify->options;\n"
                '\t\t\tPCIE_DUMP(dev, "PCIe: callback RC%d for event %d\\n",\n'
                "\t\t\t\t  dev->rc_idx, event);\n\n"
                "\t\t\t/* Release spinlock before notifying client driver\n"
                "\t\t\t * and acquire it once done because once host notifies\n"
                "\t\t\t * client driver with an event, client can schedule an\n"
                "\t\t\t * recovery in same context before returning and\n"
                "\t\t\t * expects an new event which could cause an race\n"
                "\t\t\t * condition if spinlock is acquired.\n"
                "\t\t\t */\n"
                "\t\t\tspin_unlock_irqrestore(&dev->evt_reg_list_lock, flags);\n\n"
                "\t\t\tcb(&client_notify);\n\n"
                "\t\t\tspin_lock_irqsave(&dev->evt_reg_list_lock, flags);\n"
                "\t\t\tif ((reg_options & MSM_PCIE_CONFIG_NO_RECOVERY) &&",
            ),
            # F19: handle_aer_irq dev->dev/bus guard, BDF shift fix, pci_dev_put
            (
                "\tif (dev->link_status != MSM_PCIE_LINK_ENABLED) {\n"
                '\t\tPCIE_DBG2(dev, "RC%d link is down\\n", dev->rc_idx);\n'
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tfor (i = 0; i < 2; i++) {\n"
                "\t\tif (i)\n"
                "\t\t\tep_src_bdf = (readl_relaxed(dev->dm_core +\n"
                "\t\t\t\tPCIE20_AER_ERR_SRC_ID_REG) & ~0xffff) >> 16;\n"
                "\t\telse\n"
                "\t\t\tep_src_bdf = readl_relaxed(dev->dm_core +\n"
                "\t\t\t\tPCIE20_AER_ERR_SRC_ID_REG) & 0xffff;\n\n"
                "\t\tif (!ep_src_bdf)\n"
                "\t\t\tcontinue;\n\n"
                "\t\tpcidev = find_pci_dev_from_bdf(ep_src_bdf,\n"
                "\t\t\t\t\t       pci_domain_nr(dev->dev->bus));\n"
                "\t\tif (!pcidev) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d no endpoint found for reported error\\n",\n'
                "\t\t\t\tdev->rc_idx);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n\n"
                "\t\tPCIE_DBG2(dev,\n"
                '\t\t\t  "PCIe: %s Error from Endpoint: %02x:%02x.%01x\\n",\n'
                '\t\t\t  i ? "Uncorrectable" : "Correctable",\n'
                "\t\t\t  ep_src_bdf >> 24, ep_src_bdf >> 19 & 0x1f,\n"
                "\t\t\t  ep_src_bdf >> 16 & 0x07);\n\n"
                "\t\taer_cap = pci_find_ext_capability(pcidev, PCI_EXT_CAP_ID_ERR);\n"
                "\t\tif (!aer_cap) {\n"
                '\t\t\tPCIE_ERR(dev, "PCIe: BDF 0x%04x does not support AER\\n",\n'
                "\t\t\t\t PCI_DEVID(pcidev->bus->number, pcidev->devfn));\n"
                "\t\t\tgoto out;\n"
                "\t\t}",
                "\tif (dev->link_status != MSM_PCIE_LINK_ENABLED ||\n"
                "\t    !dev->dev || !dev->dev->bus) {\n"
                '\t\tPCIE_DBG2(dev, "RC%d link is down\\n", dev->rc_idx);\n'
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tfor (i = 0; i < 2; i++) {\n"
                "\t\tif (i)\n"
                "\t\t\tep_src_bdf = (readl_relaxed(dev->dm_core +\n"
                "\t\t\t\tPCIE20_AER_ERR_SRC_ID_REG) & ~0xffff) >> 16;\n"
                "\t\telse\n"
                "\t\t\tep_src_bdf = readl_relaxed(dev->dm_core +\n"
                "\t\t\t\tPCIE20_AER_ERR_SRC_ID_REG) & 0xffff;\n\n"
                "\t\tif (!ep_src_bdf)\n"
                "\t\t\tcontinue;\n\n"
                "\t\tpcidev = find_pci_dev_from_bdf(ep_src_bdf,\n"
                "\t\t\t\t\t       pci_domain_nr(dev->dev->bus));\n"
                "\t\tif (!pcidev) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d no endpoint found for reported error\\n",\n'
                "\t\t\t\tdev->rc_idx);\n"
                "\t\t\tgoto out;\n"
                "\t\t}\n\n"
                "\t\tPCIE_DBG2(dev,\n"
                '\t\t\t  "PCIe: %s Error from Endpoint: %02x:%02x.%01x\\n",\n'
                '\t\t\t  i ? "Uncorrectable" : "Correctable",\n'
                "\t\t\t  ep_src_bdf >> 8, (ep_src_bdf >> 3) & 0x1f,\n"
                "\t\t\t  ep_src_bdf & 0x07);\n\n"
                "\t\taer_cap = pci_find_ext_capability(pcidev, PCI_EXT_CAP_ID_ERR);\n"
                "\t\tif (!aer_cap) {\n"
                '\t\t\tPCIE_ERR(dev, "PCIe: BDF 0x%04x does not support AER\\n",\n'
                "\t\t\t\t PCI_DEVID(pcidev->bus->number, pcidev->devfn));\n"
                "\t\t\tpci_dev_put(pcidev);\n"
                "\t\t\tgoto out;\n"
                "\t\t}",
            ),
            (
                "#ifdef CONFIG_PCI_QTI\n"
                "\t\t/* Clear status bits for ERR_NONFATAL errors only */\n"
                "\t\tpci_cleanup_aer_uncorrect_error_status(pcidev);\n"
                "#endif\n"
                "\t}\n"
                "out:",
                "#ifdef CONFIG_PCI_QTI\n"
                "\t\t/* Clear status bits for ERR_NONFATAL errors only */\n"
                "\t\tpci_cleanup_aer_uncorrect_error_status(pcidev);\n"
                "#endif\n"
                "\t\tpci_dev_put(pcidev);\n"
                "\t}\n"
                "out:",
            ),
            # F13: msm_pcie_irq_init INIT_WORK ordering & err_ws, irq_deinit teardown ordering
            (
                "\t\tif (rc) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d: Unable to request global_int interrupt: %d\\n",\n'
                "\t\t\t\tdev->rc_idx,\n"
                "\t\t\t\tdev->irq[MSM_PCIE_INT_GLOBAL_INT].num);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\t/* register handler for PCIE_WAKE_N interrupt line */\n"
                "\tif (dev->wake_n) {\n"
                "\t\trc = devm_request_irq(pdev,\n"
                "\t\t\t\tdev->wake_n, handle_wake_irq,\n"
                '\t\t\t\tIRQF_TRIGGER_FALLING, "msm_pcie_wake", dev);\n'
                "\t\tif (rc) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d: Unable to request wake interrupt\\n",\n'
                "\t\t\t\tdev->rc_idx);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n\n"
                "\t\tINIT_WORK(&dev->handle_wake_work, handle_wake_func);\n\n"
                "\t\trc = enable_irq_wake(dev->wake_n);\n"
                "\t\tif (rc) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d: Unable to enable wake interrupt\\n",\n'
                "\t\t\t\tdev->rc_idx);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\treturn 0;\n"
                "}\n\n"
                "static void msm_pcie_irq_deinit(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                '\tPCIE_DBG(dev, "RC%d\\n", dev->rc_idx);\n\n'
                "\twakeup_source_unregister(dev->ws);\n\n"
                "\tif (dev->wake_n)\n"
                "\t\tdisable_irq(dev->wake_n);\n"
                "}",
                "\t\tif (rc) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d: Unable to request global_int interrupt: %d\\n",\n'
                "\t\t\t\tdev->rc_idx,\n"
                "\t\t\t\tdev->irq[MSM_PCIE_INT_GLOBAL_INT].num);\n"
                "\t\t\tgoto err_ws;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\t/* register handler for PCIE_WAKE_N interrupt line */\n"
                "\tif (dev->wake_n) {\n"
                "\t\tINIT_WORK(&dev->handle_wake_work, handle_wake_func);\n\n"
                "\t\trc = devm_request_irq(pdev,\n"
                "\t\t\t\tdev->wake_n, handle_wake_irq,\n"
                '\t\t\t\tIRQF_TRIGGER_FALLING, "msm_pcie_wake", dev);\n'
                "\t\tif (rc) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d: Unable to request wake interrupt\\n",\n'
                "\t\t\t\tdev->rc_idx);\n"
                "\t\t\tgoto err_ws;\n"
                "\t\t}\n\n"
                "\t\trc = enable_irq_wake(dev->wake_n);\n"
                "\t\tif (rc) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d: Unable to enable wake interrupt\\n",\n'
                "\t\t\t\tdev->rc_idx);\n"
                "\t\t\tdevm_free_irq(pdev, dev->wake_n, dev);\n"
                "\t\t\tcancel_work_sync(&dev->handle_wake_work);\n"
                "\t\t\tgoto err_ws;\n"
                "\t\t}\n"
                "\t}\n\n"
                "\treturn 0;\n\n"
                "err_ws:\n"
                "\twakeup_source_unregister(dev->ws);\n"
                "\tdev->ws = NULL;\n"
                "\treturn rc;\n"
                "}\n\n"
                "static void msm_pcie_irq_deinit(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                '\tPCIE_DBG(dev, "RC%d\\n", dev->rc_idx);\n\n'
                "\tif (dev->wake_n) {\n"
                "\t\tdisable_irq_wake(dev->wake_n);\n"
                "\t\tdisable_irq(dev->wake_n);\n"
                "\t\tcancel_work_sync(&dev->handle_wake_work);\n"
                "\t}\n\n"
                "\twakeup_source_unregister(dev->ws);\n"
                "\tdev->ws = NULL;\n"
                "}",
            ),
            # F14: msm_pcie_i2c_ctrl_init size init/reset & checks (preserve COS17_PCI_MSM_I2C_OF_PUT_FIX)
            (
                "static int msm_pcie_i2c_ctrl_init(struct msm_pcie_dev_t *pcie_dev)\n"
                "{\n"
                "\tint ret, size;",
                "static int msm_pcie_i2c_ctrl_init(struct msm_pcie_dev_t *pcie_dev)\n"
                "{\n"
                "\tint ret, size = 0;",
            ),
            (
                '\tof_get_property(i2c_client_node, "dump-regs", &size);\n\n'
                "\tif (size) {",
                "\tsize = 0;\n"
                '\tif (of_get_property(i2c_client_node, "dump-regs", &size) && size > 0) {',
            ),
            (
                '\tof_get_property(i2c_client_node, "reg_update", &size);\n\n'
                "\tif (size) {",
                "\tsize = 0;\n"
                '\tif (of_get_property(i2c_client_node, "reg_update", &size) && size > 0) {',
            ),
            (
                '\t of_get_property(i2c_client_node, "switch_reg_update", &size);\n\n'
                "\tif (size) {",
                "\tsize = 0;\n"
                '\tif (of_get_property(i2c_client_node, "switch_reg_update", &size) && size > 0) {',
            ),
            # F14: msm_pcie_probe size init, drv_supported reset, filtered_bdfs unwind (preserve COS17_PCI_MSM_PROBE_MUTEX_FIX)
            (
                "\tint rc_idx = -1;\n"
                "\tint size;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;",
                "\tint rc_idx = -1;\n"
                "\tint size = 0;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;",
            ),
            (
                "\t\tret = msm_pcie_setup_drv(pcie_dev, of_node);\n"
                "\t\tif (ret)\n"
                "\t\t\tPCIE_ERR(pcie_dev,\n"
                '\t\t\t\t "PCIe: RC%d: DRV: failed to setup DRV: ret: %d\\n",\n'
                "\t\t\t\tpcie_dev->rc_idx, ret);\n"
                "\t}",
                "\t\tret = msm_pcie_setup_drv(pcie_dev, of_node);\n"
                "\t\tif (ret) {\n"
                "\t\t\tPCIE_ERR(pcie_dev,\n"
                '\t\t\t\t "PCIe: RC%d: DRV: failed to setup DRV: ret: %d\\n",\n'
                "\t\t\t\tpcie_dev->rc_idx, ret);\n"
                "\t\t\tpcie_dev->drv_supported = false;\n"
                "\t\t}\n"
                "\t}",
            ),
            (
                '\tof_get_property(pdev->dev.of_node, "qcom,filtered-bdfs", &size);\n'
                "\tif (size) {\n"
                "\t\tpcie_dev->filtered_bdfs = devm_kzalloc(&pdev->dev, size,\n"
                "\t\t\t\t\t\t       GFP_KERNEL);\n"
                "\t\tif (!pcie_dev->filtered_bdfs) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto decrease_rc_num; /* COS17_PCI_MSM_PROBE_MUTEX_FIX */\n"
                "\t\t}",
                "\tsize = 0;\n"
                '\tif (of_get_property(pdev->dev.of_node, "qcom,filtered-bdfs", &size) &&\n'
                "\t    size > 0) {\n"
                "\t\tpcie_dev->filtered_bdfs = devm_kzalloc(&pdev->dev, size,\n"
                "\t\t\t\t\t\t       GFP_KERNEL);\n"
                "\t\tif (!pcie_dev->filtered_bdfs) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tpcie_dev->drv_ready = false;\n"
                "\t\t\tmsm_pcie_sysfs_exit(pcie_dev);\n"
                "\t\t\tmsm_pcie_irq_deinit(pcie_dev);\n"
                "\t\t\tmsm_pcie_gpio_deinit(pcie_dev);\n"
                "\t\t\tmsm_pcie_release_resources(pcie_dev);\n"
                "\t\t\tgoto decrease_rc_num; /* COS17_PCI_MSM_PROBE_MUTEX_FIX */\n"
                "\t\t}",
            ),
            # F20: msm_pcie_remove rc_idx bounds, work/sysfs cleanup, safe power_on disable (preserve COS17_PCI_MSM_LIST_SAFE_FIX)
            (
                "\tret = of_property_read_u32((&pdev->dev)->of_node,\n"
                '\t\t\t\t"cell-index", &rc_idx);\n'
                "\tif (ret) {\n"
                '\t\tpr_err("%s: Did not find RC index.\\n", __func__);\n'
                "\t\tgoto out;\n"
                "\t} else {\n"
                "\t\tpcie_drv.rc_num--;\n"
                '\t\tdev_info(&pdev->dev, "PCIe: RC%d: being removed\\n", rc_idx);\n'
                "\t}\n\n"
                "\tif (msm_pcie_dev[rc_idx].saved_state)\n"
                "\t\tpci_load_and_free_saved_state(msm_pcie_dev[rc_idx].dev,\n"
                "\t\t\t\t      &msm_pcie_dev[rc_idx].saved_state);\n\n"
                "\tif (msm_pcie_dev[rc_idx].default_state)\n"
                "\t\tpci_load_and_free_saved_state(msm_pcie_dev[rc_idx].dev,\n"
                "\t\t\t\t      &msm_pcie_dev[rc_idx].default_state);\n\n"
                "\tmsm_pcie_irq_deinit(&msm_pcie_dev[rc_idx]);\n"
                "\tmsm_pcie_vreg_deinit(&msm_pcie_dev[rc_idx]);\n"
                "\tmsm_pcie_clk_deinit(&msm_pcie_dev[rc_idx]);\n"
                "\tmsm_pcie_gpio_deinit(&msm_pcie_dev[rc_idx]);\n"
                "\tmsm_pcie_release_resources(&msm_pcie_dev[rc_idx]);",
                "\tret = of_property_read_u32((&pdev->dev)->of_node,\n"
                '\t\t\t\t"cell-index", &rc_idx);\n'
                "\tif (ret || rc_idx < 0 || rc_idx >= MAX_RC_NUM) {\n"
                '\t\tpr_err("%s: Did not find valid RC index.\\n", __func__);\n'
                "\t\tif (!ret)\n"
                "\t\t\tret = -EINVAL;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\tpcie_drv.rc_num--;\n"
                '\tdev_info(&pdev->dev, "PCIe: RC%d: being removed\\n", rc_idx);\n\n'
                "\tmsm_pcie_dev[rc_idx].drv_ready = false;\n"
                "\tmsm_pcie_sysfs_exit(&msm_pcie_dev[rc_idx]);\n"
                "\tif (msm_pcie_dev[rc_idx].config_recovery)\n"
                "\t\tcancel_work_sync(&msm_pcie_dev[rc_idx].link_recover_wq);\n"
                "\tcancel_work_sync(&msm_pcie_dev[rc_idx].drv_disable_pc_work);\n"
                "\tcancel_work_sync(&msm_pcie_dev[rc_idx].drv_enable_pc_work);\n\n"
                "\tif (msm_pcie_dev[rc_idx].dev && msm_pcie_dev[rc_idx].saved_state)\n"
                "\t\tpci_load_and_free_saved_state(msm_pcie_dev[rc_idx].dev,\n"
                "\t\t\t\t      &msm_pcie_dev[rc_idx].saved_state);\n\n"
                "\tif (msm_pcie_dev[rc_idx].dev && msm_pcie_dev[rc_idx].default_state)\n"
                "\t\tpci_load_and_free_saved_state(msm_pcie_dev[rc_idx].dev,\n"
                "\t\t\t\t      &msm_pcie_dev[rc_idx].default_state);\n\n"
                "\tmsm_pcie_irq_deinit(&msm_pcie_dev[rc_idx]);\n"
                "\tif (msm_pcie_dev[rc_idx].power_on)\n"
                "\t\tmsm_pcie_disable(&msm_pcie_dev[rc_idx]);\n"
                "\tmsm_pcie_gpio_deinit(&msm_pcie_dev[rc_idx]);\n"
                "\tmsm_pcie_release_resources(&msm_pcie_dev[rc_idx]);\n"
                "\tpci_dev_put(msm_pcie_dev[rc_idx].dev);\n"
                "\tmsm_pcie_dev[rc_idx].dev = NULL;\n"
                "\tmsm_pcie_dev[rc_idx].pdev = NULL;",
            ),
            # F21: dsp_link_control, allow_l1, prevent_l1, poll_for_l0_from_l0s, set_link_bandwidth
            (
                "\tbool link_trained = false;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = PCIE_BUS_PRIV_DATA(pci_dev->bus);\n\n"
                "\tif (!pcie_dev->power_on)\n"
                "\t\treturn 0;\n\n"
                "\tdsp_dev = pci_dev->bus->self;\n"
                "\tif (pci_pcie_type(dsp_dev) != PCI_EXP_TYPE_DOWNSTREAM) {",
                "\tbool link_trained = false;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;\n\n"
                "\tif (!pci_dev || !pci_dev->bus)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(pci_dev->bus);\n"
                "\tif (!pcie_dev)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tif (!pcie_dev->power_on)\n"
                "\t\treturn 0;\n\n"
                "\tdsp_dev = pci_dev->bus->self;\n"
                "\tif (!dsp_dev || pci_pcie_type(dsp_dev) != PCI_EXP_TYPE_DOWNSTREAM) {",
            ),
            (
                "\troot_pci_dev = pci_find_pcie_root_port(pci_dev);\n"
                "\tif (!root_pci_dev)\n"
                "\t\treturn;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(root_pci_dev->bus);\n\n"
                "\tmutex_lock(&pcie_dev->setup_lock);\n\n"
                "\tif (pcie_dev->link_status != MSM_PCIE_LINK_ENABLED) {\n"
                "\t\tPCIE_DBG(pcie_dev,\n"
                '\t\t\t "RC%d: PCIE Link is already disabled\\n",\n'
                "\t\t\t pcie_dev->rc_idx);\n"
                "\t\tmutex_unlock(&pcie_dev->setup_lock);\n"
                "\t\treturn;\n"
                "\t}\n\n"
                "\tif (unlikely(--pcie_dev->prevent_l1 < 0))\n"
                "\t\tPCIE_ERR(pcie_dev,\n"
                '\t\t\t"PCIe: RC%d: %02x:%02x.%01x: unbalanced prevent_l1: %d < 0\\n",\n'
                "\t\t\tpcie_dev->rc_idx, pci_dev->bus->number,\n"
                "\t\t\tPCI_SLOT(pci_dev->devfn), PCI_FUNC(pci_dev->devfn),\n"
                "\t\t\tpcie_dev->prevent_l1);\n\n"
                "\tif (pcie_dev->prevent_l1) {\n"
                "\t\tmutex_unlock(&pcie_dev->setup_lock);\n"
                "\t\treturn;\n"
                "\t}",
                "\tif (!pci_dev)\n"
                "\t\treturn;\n\n"
                "\troot_pci_dev = pci_find_pcie_root_port(pci_dev);\n"
                "\tif (!root_pci_dev || !root_pci_dev->bus)\n"
                "\t\treturn;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(root_pci_dev->bus);\n"
                "\tif (!pcie_dev)\n"
                "\t\treturn;\n\n"
                "\tmutex_lock(&pcie_dev->setup_lock);\n\n"
                "\tif (pcie_dev->link_status != MSM_PCIE_LINK_ENABLED) {\n"
                "\t\tPCIE_DBG(pcie_dev,\n"
                '\t\t\t "RC%d: PCIE Link is already disabled\\n",\n'
                "\t\t\t pcie_dev->rc_idx);\n"
                "\t\tmutex_unlock(&pcie_dev->setup_lock);\n"
                "\t\treturn;\n"
                "\t}\n\n"
                "\tif (unlikely(pcie_dev->prevent_l1 <= 0)) {\n"
                "\t\tPCIE_ERR(pcie_dev,\n"
                '\t\t\t"PCIe: RC%d: %02x:%02x.%01x: unbalanced prevent_l1: %d <= 0\\n",\n'
                "\t\t\tpcie_dev->rc_idx, pci_dev->bus->number,\n"
                "\t\t\tPCI_SLOT(pci_dev->devfn), PCI_FUNC(pci_dev->devfn),\n"
                "\t\t\tpcie_dev->prevent_l1);\n"
                "\t\tmutex_unlock(&pcie_dev->setup_lock);\n"
                "\t\treturn;\n"
                "\t}\n\n"
                "\tif (--pcie_dev->prevent_l1) {\n"
                "\t\tmutex_unlock(&pcie_dev->setup_lock);\n"
                "\t\treturn;\n"
                "\t}",
            ),
            (
                "\troot_pci_dev = pci_find_pcie_root_port(pci_dev);\n"
                "\tif (!root_pci_dev)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(root_pci_dev->bus);\n\n"
                "\t/* disable L1 */",
                "\tif (!pci_dev)\n"
                "\t\treturn -EINVAL;\n\n"
                "\troot_pci_dev = pci_find_pcie_root_port(pci_dev);\n"
                "\tif (!root_pci_dev || !root_pci_dev->bus)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(root_pci_dev->bus);\n"
                "\tif (!pcie_dev)\n"
                "\t\treturn -ENODEV;\n\n"
                "\t/* disable L1 */",
            ),
            (
                "static void msm_pcie_poll_for_l0_from_l0s(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tif (!dev->l0s_supported)\n"
                "\t\treturn;\n\n"
                "\twhile (!msm_pcie_check_ltssm_state(dev, MSM_PCIE_LTSSM_L0))\n"
                "\t\tpci_walk_bus(dev->dev->bus, msm_pcie_read_devid_all, dev);\n"
                "}",
                "static void msm_pcie_poll_for_l0_from_l0s(struct msm_pcie_dev_t *dev)\n"
                "{\n"
                "\tu32 cnt = 0;\n"
                "\tu32 cnt_max = 1000; /* 100ms timeout */\n\n"
                "\tif (!dev->l0s_supported || !dev->dev || !dev->dev->bus)\n"
                "\t\treturn;\n\n"
                "\twhile (!msm_pcie_check_ltssm_state(dev, MSM_PCIE_LTSSM_L0)) {\n"
                "\t\tif (unlikely(cnt++ >= cnt_max)) {\n"
                "\t\t\tPCIE_ERR(dev,\n"
                '\t\t\t\t"PCIe: RC%d: timeout waiting for L0 from L0s\\n",\n'
                "\t\t\t\tdev->rc_idx);\n"
                "\t\t\treturn;\n"
                "\t\t}\n"
                "\t\tpci_walk_bus(dev->dev->bus, msm_pcie_read_devid_all, dev);\n"
                "\t\tusleep_range(100, 105);\n"
                "\t}\n"
                "}",
            ),
            (
                "\troot_pci_dev = pci_find_pcie_root_port(pci_dev);\n"
                "\tif (!root_pci_dev)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(root_pci_dev->bus);\n\n"
                "\tif (target_link_speed > pcie_dev->bw_gen_max ||",
                "\troot_pci_dev = pci_find_pcie_root_port(pci_dev);\n"
                "\tif (!root_pci_dev || !root_pci_dev->bus)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(root_pci_dev->bus);\n"
                "\tif (!pcie_dev)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tif (target_link_speed > pcie_dev->bw_gen_max ||",
            ),
            # F22: msm_pcie_drv_rpmsg_cb & msm_pcie_early_notifier
            (
                "\tstruct msm_pcie_drv_info *drv_info;\n\n"
                "\twhile (len) {\n"
                "\t\tif (len < sizeof(*drv_header)) {",
                "\tstruct msm_pcie_drv_info *drv_info;\n\n"
                "\tif (!pcie_drv || !data || len < 0)\n"
                "\t\treturn -EINVAL;\n\n"
                "\twhile (len > 0) {\n"
                "\t\tif (len < (int)sizeof(*drv_header)) {",
            ),
            (
                "\t\t\tif (len < status_size) {\n"
                "\t\t\t\tPCIE_ERR(pcie_dev,\n"
                '\t\t\t\t\t"PCIe: RC%d: DRV: invalid status length: %d\\n",',
                "\t\t\tif (len < (int)status_size) {\n"
                "\t\t\t\tPCIE_ERR(pcie_dev,\n"
                '\t\t\t\t\t"PCIe: RC%d: DRV: invalid status length: %d\\n",',
            ),
            (
                "\tpcie_drv->rc_drv_enabled = 0;\n"
                "\tpcie_drv->rpdev = NULL;\n\n"
                "\tmsm_pcie_drv_notify_client(pcie_drv, MSM_PCIE_EVENT_WAKEUP);",
                "\tpcie_drv->rc_drv_enabled = 0;\n"
                "\tWRITE_ONCE(pcie_drv->rpdev, NULL);\n\n"
                "\tmsm_pcie_drv_notify_client(pcie_drv, MSM_PCIE_EVENT_WAKEUP);",
            ),
            # F25: pcie_init & pcie_exit proper tracking & teardown ordering
            (
                "static int __init pcie_init(void)\n"
                "{\n"
                "\tint ret = 0, i;\n"
                "\tchar rc_name[MAX_RC_NAME_LEN];",
                "static int __init pcie_init(void)\n"
                "{\n"
                "\tint ret = 0, i;\n"
                "\tbool i2c_registered = false;\n"
                "\tbool rpmsg_registered = false;\n"
                "\tchar rc_name[MAX_RC_NAME_LEN];",
            ),
            (
                "\tif (i2c_add_driver(&pcie_i2c_ctrl_driver))\n"
                '\t\tpr_info("Failed to add i2c ctrl driver: %d\\n", ret);\n\n'
                "\tcrc8_populate_msb(msm_pcie_crc8_table, MSM_PCIE_CRC8_POLYNOMIAL);\n\n"
                "\tmsm_pcie_debugfs_init();\n\n"
                "\tret = pci_register_driver(&msm_pci_driver);\n"
                "\tif (ret)\n"
                "\t\treturn ret;\n\n"
                '\tmpcie_wq = alloc_ordered_workqueue("mpcie_wq",\n'
                "\t\t\t\t\t\tWQ_MEM_RECLAIM | WQ_HIGHPRI);\n"
                "\tif (!mpcie_wq)\n"
                "\t\treturn -ENOMEM;\n\n"
                "\tINIT_WORK(&pcie_drv.drv_connect, msm_pcie_drv_connect_worker);\n"
                "\tpcie_drv.msm_pcie_dev = msm_pcie_dev;\n\n"
                "\tret = register_rpmsg_driver(&msm_pcie_drv_rpmsg_driver);\n"
                "\tif (ret)\n"
                '\t\tpr_warn("PCIe: DRV: failed to register with rpmsg: ret: %d\\n",\n'
                "\t\t\tret);\n\n"
                "\tret = platform_driver_register(&msm_pcie_driver);\n"
                "\tif (ret)\n"
                "\t\tdestroy_workqueue(mpcie_wq);\n\n"
                "\treturn ret;\n"
                "}\n\n"
                "static void __exit pcie_exit(void)\n"
                "{\n"
                "\tint i;\n\n"
                '\tpr_info("PCIe: %s\\n", __func__);\n\n'
                "\ti2c_del_driver(&pcie_i2c_ctrl_driver);\n\n"
                "\tif (mpcie_wq)\n"
                "\t\tdestroy_workqueue(mpcie_wq);\n\n"
                "\tplatform_driver_unregister(&msm_pcie_driver);\n\n"
                "\tmsm_pcie_debugfs_exit();\n\n"
                "\tfor (i = 0; i < MAX_RC_NUM; i++)\n"
                "\t\tmsm_pcie_sysfs_exit(&msm_pcie_dev[i]);\n"
                "}",
                "\tret = i2c_add_driver(&pcie_i2c_ctrl_driver);\n"
                "\tif (ret)\n"
                '\t\tpr_info("Failed to add i2c ctrl driver: %d\\n", ret);\n'
                "\telse\n"
                "\t\ti2c_registered = true;\n\n"
                "\tcrc8_populate_msb(msm_pcie_crc8_table, MSM_PCIE_CRC8_POLYNOMIAL);\n\n"
                "\tmsm_pcie_debugfs_init();\n\n"
                "\tret = pci_register_driver(&msm_pci_driver);\n"
                "\tif (ret)\n"
                "\t\tgoto err_pci;\n\n"
                '\tmpcie_wq = alloc_ordered_workqueue("mpcie_wq",\n'
                "\t\t\t\t\t\tWQ_MEM_RECLAIM | WQ_HIGHPRI);\n"
                "\tif (!mpcie_wq) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto err_wq;\n"
                "\t}\n\n"
                "\tINIT_WORK(&pcie_drv.drv_connect, msm_pcie_drv_connect_worker);\n"
                "\tpcie_drv.msm_pcie_dev = msm_pcie_dev;\n\n"
                "\tret = register_rpmsg_driver(&msm_pcie_drv_rpmsg_driver);\n"
                "\tif (ret)\n"
                '\t\tpr_warn("PCIe: DRV: failed to register with rpmsg: ret: %d\\n",\n'
                "\t\t\tret);\n"
                "\telse\n"
                "\t\trpmsg_registered = true;\n\n"
                "\tret = platform_driver_register(&msm_pcie_driver);\n"
                "\tif (ret)\n"
                "\t\tgoto err_plat;\n\n"
                "\treturn 0;\n\n"
                "err_plat:\n"
                "\tif (rpmsg_registered)\n"
                "\t\tunregister_rpmsg_driver(&msm_pcie_drv_rpmsg_driver);\n"
                "\tcancel_work_sync(&pcie_drv.drv_connect);\n"
                "\tdestroy_workqueue(mpcie_wq);\n"
                "\tmpcie_wq = NULL;\n"
                "err_wq:\n"
                "\tpci_unregister_driver(&msm_pci_driver);\n"
                "err_pci:\n"
                "\tmsm_pcie_debugfs_exit();\n"
                "\tif (i2c_registered)\n"
                "\t\ti2c_del_driver(&pcie_i2c_ctrl_driver);\n"
                "\treturn ret;\n"
                "}\n\n"
                "static void __exit pcie_exit(void)\n"
                "{\n"
                "\tint i;\n\n"
                '\tpr_info("PCIe: %s\\n", __func__);\n\n'
                '\tsubsys_unregister_early_notifier("adsp", PCIE_DRV_LAYER_NOTIF);\n'
                "\tunregister_rpmsg_driver(&msm_pcie_drv_rpmsg_driver);\n"
                "\tcancel_work_sync(&pcie_drv.drv_connect);\n"
                "\tplatform_driver_unregister(&msm_pcie_driver);\n"
                "\tpci_unregister_driver(&msm_pci_driver);\n"
                "\ti2c_del_driver(&pcie_i2c_ctrl_driver);\n\n"
                "\tif (mpcie_wq) {\n"
                "\t\tdestroy_workqueue(mpcie_wq);\n"
                "\t\tmpcie_wq = NULL;\n"
                "\t}\n\n"
                "\tmsm_pcie_debugfs_exit();\n\n"
                "\tfor (i = 0; i < MAX_RC_NUM; i++)\n"
                "\t\tmsm_pcie_sysfs_exit(&msm_pcie_dev[i]);\n"
                "}",
            ),
            # F15: msm_pcie_fixup_early guard bus ops and pcie_dev
            (
                "static void msm_pcie_fixup_early(struct pci_dev *dev)\n"
                "{\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n\n"
                '\tPCIE_DBG(pcie_dev, "hdr_type %d\\n", dev->hdr_type);',
                "static void msm_pcie_fixup_early(struct pci_dev *dev)\n"
                "{\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;\n\n"
                "\tif (!dev || !dev->bus || dev->bus->ops != &msm_pcie_ops)\n"
                "\t\treturn;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n"
                "\tif (!pcie_dev)\n"
                "\t\treturn;\n\n"
                '\tPCIE_DBG(pcie_dev, "hdr_type %d\\n", dev->hdr_type);',
            ),
            # F23: msm_pcie_pm_suspend guards & saved_state leak fix
            (
                "\tunsigned long irqsave_flags;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d: entry\\n", pcie_dev->rc_idx);',
                "\tunsigned long irqsave_flags;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;\n\n"
                "\tif (!dev || !dev->bus)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n"
                "\tif (!pcie_dev)\n"
                "\t\treturn -ENODEV;\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d: entry\\n", pcie_dev->rc_idx);',
            ),
            (
                '\t\tPCIE_DBG(pcie_dev, "PCIe: RC%d: store saved state\\n",\n'
                "\t\t\t\t\t\t\t pcie_dev->rc_idx);\n"
                "\t\tpcie_dev->saved_state = pci_store_saved_state(dev);\n"
                "\t}\n\n"
                "\tspin_lock_irqsave(&pcie_dev->cfg_lock,\n"
                "\t\t\t\tpcie_dev->irqsave_flags);\n"
                "\tpcie_dev->cfg_access = false;\n"
                "\tspin_unlock_irqrestore(&pcie_dev->cfg_lock,\n"
                "\t\t\t\tpcie_dev->irqsave_flags);\n\n"
                "\tmsm_msi_config_access(dev_get_msi_domain(&pcie_dev->dev->dev), false);",
                '\t\tPCIE_DBG(pcie_dev, "PCIe: RC%d: store saved state\\n",\n'
                "\t\t\t\t\t\t\t pcie_dev->rc_idx);\n"
                "\t\tkfree(pcie_dev->saved_state);\n"
                "\t\tpcie_dev->saved_state = pci_store_saved_state(dev);\n"
                "\t}\n\n"
                "\tspin_lock_irqsave(&pcie_dev->cfg_lock,\n"
                "\t\t\t\tpcie_dev->irqsave_flags);\n"
                "\tpcie_dev->cfg_access = false;\n"
                "\tspin_unlock_irqrestore(&pcie_dev->cfg_lock,\n"
                "\t\t\t\tpcie_dev->irqsave_flags);\n\n"
                "\tif (pcie_dev->dev)\n"
                "\t\tmsm_msi_config_access(dev_get_msi_domain(&pcie_dev->dev->dev),\n"
                "\t\t\t\t      false);",
            ),
            # F15: msm_pcie_fixup_suspend guard bus ops and pcie_dev
            (
                "static void msm_pcie_fixup_suspend(struct pci_dev *dev)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d\\n", pcie_dev->rc_idx);',
                "static void msm_pcie_fixup_suspend(struct pci_dev *dev)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;\n\n"
                "\tif (!dev || !dev->bus || dev->bus->ops != &msm_pcie_ops)\n"
                "\t\treturn;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n"
                "\tif (!pcie_dev)\n"
                "\t\treturn;\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d\\n", pcie_dev->rc_idx);',
            ),
            # F23: msm_pcie_pm_resume guards & cfg_access rollback
            (
                "static int msm_pcie_pm_resume(struct pci_dev *dev,\n"
                "\t\t\tvoid *user, void *data, u32 options)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d: entry\\n", pcie_dev->rc_idx);',
                "static int msm_pcie_pm_resume(struct pci_dev *dev,\n"
                "\t\t\tvoid *user, void *data, u32 options)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;\n\n"
                "\tif (!dev || !dev->bus)\n"
                "\t\treturn -EINVAL;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n"
                "\tif (!pcie_dev)\n"
                "\t\treturn -ENODEV;\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d: entry\\n", pcie_dev->rc_idx);',
            ),
            (
                "\tret = msm_pcie_enable(pcie_dev);\n"
                "\tif (ret) {\n"
                "\t\tPCIE_ERR(pcie_dev,\n"
                '\t\t\t"PCIe: RC%d fail to enable PCIe link in resume.\\n",\n'
                "\t\t\tpcie_dev->rc_idx);\n"
                "\t\treturn ret;\n"
                "\t}",
                "\tret = msm_pcie_enable(pcie_dev);\n"
                "\tif (ret) {\n"
                "\t\tPCIE_ERR(pcie_dev,\n"
                '\t\t\t"PCIe: RC%d fail to enable PCIe link in resume.\\n",\n'
                "\t\t\tpcie_dev->rc_idx);\n"
                "\t\tspin_lock_irqsave(&pcie_dev->cfg_lock,\n"
                "\t\t\t\t\tpcie_dev->irqsave_flags);\n"
                "\t\tpcie_dev->cfg_access = false;\n"
                "\t\tspin_unlock_irqrestore(&pcie_dev->cfg_lock,\n"
                "\t\t\t\t\tpcie_dev->irqsave_flags);\n"
                "\t\treturn ret;\n"
                "\t}",
            ),
            (
                "\tmsm_msi_config_access(dev_get_msi_domain(&pcie_dev->dev->dev), true);\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d: exit\\n", pcie_dev->rc_idx);',
                "\tif (pcie_dev->dev)\n"
                "\t\tmsm_msi_config_access(dev_get_msi_domain(&pcie_dev->dev->dev),\n"
                "\t\t\t\t      true);\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d: exit\\n", pcie_dev->rc_idx);',
            ),
            # F15: msm_pcie_fixup_resume & msm_pcie_fixup_resume_early
            (
                "static void msm_pcie_fixup_resume(struct pci_dev *dev)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d\\n", pcie_dev->rc_idx);',
                "static void msm_pcie_fixup_resume(struct pci_dev *dev)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;\n\n"
                "\tif (!dev || !dev->bus || dev->bus->ops != &msm_pcie_ops)\n"
                "\t\treturn;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n"
                "\tif (!pcie_dev)\n"
                "\t\treturn;\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d\\n", pcie_dev->rc_idx);',
            ),
            (
                "static void msm_pcie_fixup_resume_early(struct pci_dev *dev)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d\\n", pcie_dev->rc_idx);',
                "static void msm_pcie_fixup_resume_early(struct pci_dev *dev)\n"
                "{\n"
                "\tint ret;\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;\n\n"
                "\tif (!dev || !dev->bus || dev->bus->ops != &msm_pcie_ops)\n"
                "\t\treturn;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(dev->bus);\n"
                "\tif (!pcie_dev)\n"
                "\t\treturn;\n\n"
                '\tPCIE_DBG(pcie_dev, "RC%d\\n", pcie_dev->rc_idx);',
            ),
            # F22: msm_pcie_drv_send_rpmsg, drv_resume, drv_suspend guards
            (
                "\tmutex_lock(&pcie_drv.rpmsg_lock);\n"
                "\trpdev = pcie_drv.rpdev;\n"
                "\tif (!pcie_drv.rpdev) {\n"
                "\t\tret = -EIO;\n"
                "\t\tgoto out;\n"
                "\t}",
                "\tif (!drv_info)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tmutex_lock(&pcie_drv.rpmsg_lock);\n"
                "\trpdev = READ_ONCE(pcie_drv.rpdev);\n"
                "\tif (!rpdev) {\n"
                "\t\tret = -EIO;\n"
                "\t\tgoto out;\n"
                "\t}",
            ),
            (
                "\tint ret, i, rpmsg_ret = 0;\n"
                "\tu32 val;\n\n"
                "\tmutex_lock(&pcie_dev->recovery_lock);",
                "\tint ret, i, rpmsg_ret = 0;\n"
                "\tu32 val;\n\n"
                "\tif (!drv_info)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tmutex_lock(&pcie_dev->recovery_lock);",
            ),
            (
                "\t/* resume access to MSI register as link is resumed */\n"
                "\tmsm_msi_config_access(dev_get_msi_domain(&pcie_dev->dev->dev), true);\n\n"
                "\tenable_irq(pcie_dev->irq[MSM_PCIE_INT_GLOBAL_INT].num);",
                "\t/* resume access to MSI register as link is resumed */\n"
                "\tif (pcie_dev->dev)\n"
                "\t\tmsm_msi_config_access(dev_get_msi_domain(&pcie_dev->dev->dev),\n"
                "\t\t\t\t      true);\n\n"
                "\tif (pcie_dev->irq[MSM_PCIE_INT_GLOBAL_INT].num)\n"
                "\t\tenable_irq(pcie_dev->irq[MSM_PCIE_INT_GLOBAL_INT].num);",
            ),
            (
                "\tint ret, i;\n"
                "\tu32 val;\n\n"
                "\tif (!drv_info->ep_connected) {",
                "\tint ret, i;\n"
                "\tu32 val;\n\n"
                "\tif (!drv_info)\n"
                "\t\treturn -ENODEV;\n\n"
                "\tif (!drv_info->ep_connected) {",
            ),
            (
                "\t/* disable global irq - no more linkdown/aer detection */\n"
                "\tdisable_irq(pcie_dev->irq[MSM_PCIE_INT_GLOBAL_INT].num);\n\n"
                "\tval = readl_relaxed(pcie_dev->parf + PCIE20_PARF_LTSSM);\n"
                '\tPCIE_DBG(pcie_dev, "PCIe RC%d: LTSSM_STATE: %s\\n",\n'
                "\t\tpcie_dev->rc_idx, TO_LTSSM_STR(val & 0x3f));\n\n"
                "\tret = msm_pcie_drv_send_rpmsg(pcie_dev, &drv_info->drv_enable);\n"
                "\tif (ret) {\n"
                "\t\tret = -EBUSY;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\t/* suspend access to MSI register. resume access in drv_resume */\n"
                "\tmsm_msi_config_access(dev_get_msi_domain(&pcie_dev->dev->dev), false);",
                "\t/* disable global irq - no more linkdown/aer detection */\n"
                "\tif (pcie_dev->irq[MSM_PCIE_INT_GLOBAL_INT].num)\n"
                "\t\tdisable_irq(pcie_dev->irq[MSM_PCIE_INT_GLOBAL_INT].num);\n\n"
                "\tval = readl_relaxed(pcie_dev->parf + PCIE20_PARF_LTSSM);\n"
                '\tPCIE_DBG(pcie_dev, "PCIe RC%d: LTSSM_STATE: %s\\n",\n'
                "\t\tpcie_dev->rc_idx, TO_LTSSM_STR(val & 0x3f));\n\n"
                "\tret = msm_pcie_drv_send_rpmsg(pcie_dev, &drv_info->drv_enable);\n"
                "\tif (ret) {\n"
                "\t\tret = -EBUSY;\n"
                "\t\tgoto out;\n"
                "\t}\n\n"
                "\t/* suspend access to MSI register. resume access in drv_resume */\n"
                "\tif (pcie_dev->dev)\n"
                "\t\tmsm_msi_config_access(dev_get_msi_domain(&pcie_dev->dev->dev),\n"
                "\t\t\t\t      false);",
            ),
            (
                "out:\n"
                "\tenable_irq(pcie_dev->irq[MSM_PCIE_INT_GLOBAL_INT].num);\n"
                "\tmutex_unlock(&pcie_dev->recovery_lock);\n"
                "\treturn ret;",
                "out:\n"
                "\tif (pcie_dev->irq[MSM_PCIE_INT_GLOBAL_INT].num)\n"
                "\t\tenable_irq(pcie_dev->irq[MSM_PCIE_INT_GLOBAL_INT].num);\n"
                "\tmsm_gpio_mpm_wake_set(pcie_dev->clkreq_gpio, false);\n"
                "\tmutex_unlock(&pcie_dev->recovery_lock);\n"
                "\treturn ret;",
            ),
            # F23: msm_pcie_pm_control, l1ss_timeout_{disable,enable}, register/deregister_event
            (
                "\tif (!user) {\n"
                '\t\tpr_err("PCIe: endpoint device is NULL\\n");\n'
                "\t\tret = -ENODEV;\n"
                "\t\tgoto out;\n"
                "\t}",
                "\tif (!user || !((struct pci_dev *)user)->bus) {\n"
                '\t\tpr_err("PCIe: endpoint device is NULL\\n");\n'
                "\t\tret = -ENODEV;\n"
                "\t\tgoto out;\n"
                "\t}",
            ),
            (
                "void msm_pcie_l1ss_timeout_disable(struct pci_dev *pci_dev)\n"
                "{\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = PCIE_BUS_PRIV_DATA(pci_dev->bus);\n\n"
                "\t__msm_pcie_l1ss_timeout_disable(pcie_dev);\n"
                "}\n"
                "EXPORT_SYMBOL(msm_pcie_l1ss_timeout_disable);\n\n"
                "void msm_pcie_l1ss_timeout_enable(struct pci_dev *pci_dev)\n"
                "{\n"
                "\tstruct msm_pcie_dev_t *pcie_dev = PCIE_BUS_PRIV_DATA(pci_dev->bus);\n\n"
                "\t__msm_pcie_l1ss_timeout_enable(pcie_dev);\n"
                "}",
                "void msm_pcie_l1ss_timeout_disable(struct pci_dev *pci_dev)\n"
                "{\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;\n\n"
                "\tif (!pci_dev || !pci_dev->bus)\n"
                "\t\treturn;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(pci_dev->bus);\n"
                "\tif (!pcie_dev || !pcie_dev->parf)\n"
                "\t\treturn;\n\n"
                "\t__msm_pcie_l1ss_timeout_disable(pcie_dev);\n"
                "}\n"
                "EXPORT_SYMBOL(msm_pcie_l1ss_timeout_disable);\n\n"
                "void msm_pcie_l1ss_timeout_enable(struct pci_dev *pci_dev)\n"
                "{\n"
                "\tstruct msm_pcie_dev_t *pcie_dev;\n\n"
                "\tif (!pci_dev || !pci_dev->bus)\n"
                "\t\treturn;\n\n"
                "\tpcie_dev = PCIE_BUS_PRIV_DATA(pci_dev->bus);\n"
                "\tif (!pcie_dev || !pcie_dev->parf)\n"
                "\t\treturn;\n\n"
                "\t__msm_pcie_l1ss_timeout_enable(pcie_dev);\n"
                "}",
            ),
            (
                "\tif (!reg->user) {\n"
                '\t\tpr_err("PCIe: User of event registration is NULL\\n");\n'
                "\t\treturn -ENODEV;\n"
                "\t}",
                "\tif (!reg->user || !((struct pci_dev *)reg->user)->bus) {\n"
                '\t\tpr_err("PCIe: User of event registration is NULL\\n");\n'
                "\t\treturn -ENODEV;\n"
                "\t}",
            ),
            (
                "\tif (!reg->user) {\n"
                '\t\tpr_err("PCIe: User of event deregistration is NULL\\n");\n'
                "\t\treturn -ENODEV;\n"
                "\t}",
                "\tif (!reg->user || !((struct pci_dev *)reg->user)->bus) {\n"
                '\t\tpr_err("PCIe: User of event deregistration is NULL\\n");\n'
                "\t\treturn -ENODEV;\n"
                "\t}",
            ),
            (
                "\t\tif (reg_itr->user == reg->user) {\n"
                "\t\t\tlist_del(&reg->node);",
                "\t\tif (reg_itr->user == reg->user) {\n"
                "\t\t\tlist_del(&reg_itr->node);",
            ),
        ],
    )
