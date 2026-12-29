"""Modular per-folder kernel audit patches (post-199352c)."""

from typing import Callable

from . import (
    block,
    drivers_block,
    drivers_bus,
    drivers_char,
    drivers_clk_qcom,
    drivers_cpufreq,
    drivers_cpuidle,
    drivers_crypto_msm,
    drivers_devfreq,
    drivers_gpu_drm,
    drivers_gpu_msm,
    drivers_input_misc,
    drivers_interconnect_qcom,
    drivers_iommu,
    drivers_irqchip,
    drivers_md,
    drivers_media_platform,
    drivers_mfd,
    drivers_misc,
    drivers_mmc,
    drivers_net,
    drivers_nvmem,
    drivers_opp,
    drivers_pci_controller,
    drivers_platform,
    drivers_rpmsg,
    drivers_scsi_ufs,
    drivers_soc_qcom,
    drivers_staging_android,
    drivers_staging_qca_wifi_host_cmn,
    drivers_staging_qcacld_3_0,
    drivers_thermal,
    drivers_usb_core,
    drivers_usb_gadget,
    drivers_usb_phy,
    drivers_video,
    drivers_virt,
    fs,
    kernel,
    net,
    r2_wave2_xiaomi,
    r2_wave3_multimedia_gpu,
    r2_wave4_connectivity_ipc,
    r2_wave5_core,
    r3_wave1_storage_fs,
    r3_wave2_cnss_rmnet_selinux,
    r3_wave3_qcawifi_core,
    r3_wave4_qcawifi_umac,
    r4_wave1_binder_ion,
    r4_wave2_dataipa_part1,
    r4_wave2_dataipa_part2,
    r4_wave3_soc_qcom_part1,
    r4_wave4_soc_qcom_part2,
    r5_wave1_usb_dwc3_host,
    r5_wave2a_usb_gadget,
    r5_wave2b_usb_core,
    r5_wave3_power_bt_nfc,
    r5_wave4_iommu_dmabuf_qseecom,
    r6_wave1a_adreno_core,
    r6_wave1b_kgsl_core,
    r6_wave2_video_iris2,
    r6_wave3_sched_walt,
    r6_wave4_cpufreq_cpuidle,
    r7_wave0_vidc_hygiene,
    r7_wave1_hdd_part1,
    r7_wave2_hdd_part2,
    r7_wave3_mac_core,
    r7_wave4_wma_sme_sap,
    r7_wave5_pmo_targetif_tdls,
    r7_wave6_components_osif,
    r8_wave1a_mi_disp,
    r8_wave1b_dsi,
    r8_wave2a_sde_part1,
    r8_wave2b_sde_part2,
    r8_wave3_msm_core,
    r8_wave4_dp,
    r9_wave1a_codecs_part1,
    r9_wave1b_codecs_part2,
    r9_wave2a_asoc_part1,
    r9_wave2b_asoc_part2,
    r9_wave3a_dsp_part1,
    r9_wave3b_dsp_part2,
    r9_wave4_dsp_codecs_soc_ipc,
    r10_wave1a_core_req_sync_smmu,
    r10_wave1b_cdm_cpas_cust,
    r10_wave2_sensor_module,
    r10_wave3a_isp_core_csid_sfe,
    r10_wave3b_isp_vfe,
    r10_wave4_icp_jpeg_lrme,
    r11_wave1a_fastrpc_crypto,
    r11_wave1b_cvp_synx,
    r11_wave2_haven_mhi_platform,
    r11_wave3_firmware_qrtr_uio,
    r11_wave4a_xiaomi_touch_goodix_ft,
    r11_wave4b_xiaomi_fod_haptic_pon_ir_leds,
    r12_wave1_storage_ufs_mmc,
    r12_wave2_thermal,
    r12_wave3_clk_qcom,
    r12_wave4_devfreq_interconnect,
    r12_wave5_regulator_pinctrl,
    r12_wave6_bus_pmic_rpmsg_rproc,
    r13_wave1_pcie_qcom,
    r13_wave2_neuron_qcom_misc_uaudio,
    r13_wave3_incfs,
    r14_peer_review_fixes,
    sound,
    techpack_audio,
    techpack_camera,
    techpack_dataipa,
    techpack_datarmnet,
    techpack_display,
    techpack_video,
)


def apply_all_audit_patches(kroot: str, patch_file: Callable) -> None:
    """Apply all systematic per-folder kernel audit fixes in order."""
    techpack_datarmnet.apply(kroot, patch_file)
    techpack_video.apply(kroot, patch_file)
    techpack_dataipa.apply(kroot, patch_file)
    techpack_audio.apply(kroot, patch_file)
    techpack_display.apply(kroot, patch_file)
    techpack_camera.apply(kroot, patch_file)
    drivers_crypto_msm.apply(kroot, patch_file)
    drivers_char.apply(kroot, patch_file)
    drivers_interconnect_qcom.apply(kroot, patch_file)
    drivers_scsi_ufs.apply(kroot, patch_file)
    drivers_misc.apply(kroot, patch_file)
    drivers_input_misc.apply(kroot, patch_file)
    drivers_thermal.apply(kroot, patch_file)
    drivers_media_platform.apply(kroot, patch_file)
    drivers_pci_controller.apply(kroot, patch_file)
    drivers_usb_core.apply(kroot, patch_file)
    drivers_usb_gadget.apply(kroot, patch_file)
    drivers_usb_phy.apply(kroot, patch_file)
    drivers_gpu_msm.apply(kroot, patch_file)
    drivers_gpu_drm.apply(kroot, patch_file)
    drivers_iommu.apply(kroot, patch_file)
    drivers_clk_qcom.apply(kroot, patch_file)
    drivers_rpmsg.apply(kroot, patch_file)
    drivers_devfreq.apply(kroot, patch_file)
    drivers_soc_qcom.apply(kroot, patch_file)
    drivers_mmc.apply(kroot, patch_file)
    drivers_platform.apply(kroot, patch_file)
    drivers_staging_android.apply(kroot, patch_file)
    drivers_staging_qca_wifi_host_cmn.apply(kroot, patch_file)
    drivers_staging_qcacld_3_0.apply(kroot, patch_file)
    drivers_block.apply(kroot, patch_file)
    drivers_bus.apply(kroot, patch_file)
    drivers_cpufreq.apply(kroot, patch_file)
    drivers_cpuidle.apply(kroot, patch_file)
    drivers_irqchip.apply(kroot, patch_file)
    drivers_md.apply(kroot, patch_file)
    drivers_mfd.apply(kroot, patch_file)
    drivers_net.apply(kroot, patch_file)
    drivers_nvmem.apply(kroot, patch_file)
    drivers_opp.apply(kroot, patch_file)
    drivers_video.apply(kroot, patch_file)
    drivers_virt.apply(kroot, patch_file)
    block.apply(kroot, patch_file)
    fs.apply(kroot, patch_file)
    kernel.apply(kroot, patch_file)
    net.apply(kroot, patch_file)
    sound.apply(kroot, patch_file)
    # Round 2 deep semantic kernel audit patches (Waves 2-5)
    r2_wave2_xiaomi.apply(kroot, patch_file)
    r2_wave3_multimedia_gpu.apply(kroot, patch_file)
    r2_wave4_connectivity_ipc.apply(kroot, patch_file)
    r2_wave5_core.apply(kroot, patch_file)
    # Round 3 deep semantic kernel audit patches (Waves 1-4)
    r3_wave1_storage_fs.apply(kroot, patch_file)
    r3_wave2_cnss_rmnet_selinux.apply(kroot, patch_file)
    r3_wave3_qcawifi_core.apply(kroot, patch_file)
    r3_wave4_qcawifi_umac.apply(kroot, patch_file)
    # Round 4 deep semantic kernel audit patches (Waves 1-4)
    r4_wave1_binder_ion.apply(kroot, patch_file)
    r4_wave2_dataipa_part1.apply(kroot, patch_file)
    r4_wave2_dataipa_part2.apply(kroot, patch_file)
    r4_wave3_soc_qcom_part1.apply(kroot, patch_file)
    r4_wave4_soc_qcom_part2.apply(kroot, patch_file)
    # Round 5 deep semantic kernel audit patches (Waves 1-4: USB/Power/BT/NFC/IOMMU/DMABUF/DMA/Misc)
    r5_wave1_usb_dwc3_host.apply(kroot, patch_file)
    r5_wave2a_usb_gadget.apply(kroot, patch_file)
    r5_wave2b_usb_core.apply(kroot, patch_file)
    r5_wave3_power_bt_nfc.apply(kroot, patch_file)
    r5_wave4_iommu_dmabuf_qseecom.apply(kroot, patch_file)
    # Round 6 deep semantic kernel audit patches (Waves 1-4: Adreno/KGSL, Video/Iris2, Sched/WALT, CPUFreq/CPUIdle)
    r6_wave1a_adreno_core.apply(kroot, patch_file)
    r6_wave1b_kgsl_core.apply(kroot, patch_file)
    r6_wave2_video_iris2.apply(kroot, patch_file)
    r6_wave3_sched_walt.apply(kroot, patch_file)
    r6_wave4_cpufreq_cpuidle.apply(kroot, patch_file)
    # Round 7 deep semantic kernel audit patches (Wave 0 VIDC hygiene + Waves 1-6 full qcacld-3.0 313 .o)
    r7_wave0_vidc_hygiene.apply(kroot, patch_file)
    r7_wave1_hdd_part1.apply(kroot, patch_file)
    r7_wave2_hdd_part2.apply(kroot, patch_file)
    r7_wave3_mac_core.apply(kroot, patch_file)
    r7_wave4_wma_sme_sap.apply(kroot, patch_file)
    r7_wave5_pmo_targetif_tdls.apply(kroot, patch_file)
    r7_wave6_components_osif.apply(kroot, patch_file)
    # Round 8 deep semantic kernel audit patches (Waves 1A-4: full techpack/display 137/137 .o)
    r8_wave1a_mi_disp.apply(kroot, patch_file)
    r8_wave1b_dsi.apply(kroot, patch_file)
    r8_wave2a_sde_part1.apply(kroot, patch_file)
    r8_wave2b_sde_part2.apply(kroot, patch_file)
    r8_wave3_msm_core.apply(kroot, patch_file)
    r8_wave4_dp.apply(kroot, patch_file)
    # Round 9 deep semantic kernel audit patches (Waves 1A-4: full techpack/audio 128/128 .o)
    r9_wave1a_codecs_part1.apply(kroot, patch_file)
    r9_wave1b_codecs_part2.apply(kroot, patch_file)
    r9_wave2a_asoc_part1.apply(kroot, patch_file)
    r9_wave2b_asoc_part2.apply(kroot, patch_file)
    r9_wave3a_dsp_part1.apply(kroot, patch_file)
    r9_wave3b_dsp_part2.apply(kroot, patch_file)
    r9_wave4_dsp_codecs_soc_ipc.apply(kroot, patch_file)
    # Round 10 deep semantic kernel audit patches (Waves 1A-4: full techpack/camera 140/140 .o)
    r10_wave1a_core_req_sync_smmu.apply(kroot, patch_file)
    r10_wave1b_cdm_cpas_cust.apply(kroot, patch_file)
    r10_wave2_sensor_module.apply(kroot, patch_file)
    r10_wave3a_isp_core_csid_sfe.apply(kroot, patch_file)
    r10_wave3b_isp_vfe.apply(kroot, patch_file)
    r10_wave4_icp_jpeg_lrme.apply(kroot, patch_file)
    # Round 11 deep semantic kernel audit patches (Waves 1A-4B: FastRPC/Crypto/CVP/Synx/Haven/MHI/Platform/SCM/QRTR/Xiaomi HW 108/108 .o)
    r11_wave1a_fastrpc_crypto.apply(kroot, patch_file)
    r11_wave1b_cvp_synx.apply(kroot, patch_file)
    r11_wave2_haven_mhi_platform.apply(kroot, patch_file)
    r11_wave3_firmware_qrtr_uio.apply(kroot, patch_file)
    r11_wave4a_xiaomi_touch_goodix_ft.apply(kroot, patch_file)
    r11_wave4b_xiaomi_fod_haptic_pon_ir_leds.apply(kroot, patch_file)
    # Round 12 deep semantic kernel audit patches (Waves 1-6: Storage UFS/MMC, Thermal, Clk, Devfreq/ICC, Reg/Pinctrl, Bus/PMIC/RPMSG/Rproc 170/170 .o)
    r12_wave1_storage_ufs_mmc.apply(kroot, patch_file)
    r12_wave2_thermal.apply(kroot, patch_file)
    r12_wave3_clk_qcom.apply(kroot, patch_file)
    r12_wave4_devfreq_interconnect.apply(kroot, patch_file)
    r12_wave5_regulator_pinctrl.apply(kroot, patch_file)
    r12_wave6_bus_pmic_rpmsg_rproc.apply(kroot, patch_file)
    # Round 13 deep semantic kernel audit patches (Waves 1-3: final 23 non-mainline vendor & IncFS .o)
    r13_wave1_pcie_qcom.apply(kroot, patch_file)
    r13_wave2_neuron_qcom_misc_uaudio.apply(kroot, patch_file)
    r13_wave3_incfs.apply(kroot, patch_file)
    # Round 14 Group B: R13 peer-review regressions & missed bugs (9 bugs, strict assert)
    r14_peer_review_fixes.apply(kroot, patch_file)

