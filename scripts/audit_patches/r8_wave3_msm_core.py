"""Round 8 Wave 3 deep semantic kernel audit: Display MSM core + HDCP (24/24 files audited).

Modified files (21):
  1.  techpack/display/hdcp/msm_hdcp.c
  2.  techpack/display/msm/msm_atomic.c
  3.  techpack/display/msm/msm_cooling_device.c
  4.  techpack/display/msm/msm_drv.c
  5.  techpack/display/msm/msm_fb.c
  6.  techpack/display/msm/msm_gem.c
  7.  techpack/display/msm/msm_gem_prime.c
  8.  techpack/display/msm/msm_gem_vma.c
  9.  techpack/display/msm/msm_iommu.c
  10. techpack/display/msm/msm_prop.c
  11. techpack/display/msm/msm_smmu.c
  12. techpack/display/msm/sde_dbg.c
  13. techpack/display/msm/sde_dsc_helper.c
  14. techpack/display/msm/sde_edid_parser.c
  15. techpack/display/msm/sde_hdcp_1x.c
  16. techpack/display/msm/sde_hdcp_2x.c
  17. techpack/display/msm/sde_io_util.c
  18. techpack/display/msm/sde_power_handle.c
  19. techpack/display/msm/sde_rsc.c
  20. techpack/display/msm/sde_vdc_helper.c
  21. techpack/display/msm/sde_vm_event.c

Audited-clean files (3):
  - techpack/display/msm/sde_dbg_evtlog.c (already hardened by COS17_SDE_EVTLOG_SCNPRINTF_FIX; u32 power-of-2 ring)
  - techpack/display/msm/sde_rsc_hw.c (bounded MMIO via dss_reg_w/r; debugfs buffer bounded by caller)
  - techpack/display/msm/sde_rsc_hw_v3.c (bounded MMIO via dss_reg_w/r; valid NULL checks on profiling)
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply verified Round 8 Wave 3 display MSM core & HDCP fixes."""
    # =========================================================================
    # 1. techpack/display/hdcp/msm_hdcp.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/hdcp/msm_hdcp.c",
        "/* COS17_R8_W3_MSM_HDCP_FIX */",
        "msm_hdcp.c guard NULL hdcp->device in notify_topology and empty count in tp_store",
        [
            (
                "\thdcp = dev_get_drvdata(dev);\n"
                "\tif (!hdcp) {\n"
                "\t\tpr_err(\"invalid driver pointer\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tsnprintf(tp, SZ_16, \"%d\", DOWN_CHECK_TOPOLOGY);\n",
                "\thdcp = dev_get_drvdata(dev); /* COS17_R8_W3_MSM_HDCP_FIX */\n"
                "\tif (!hdcp || !hdcp->device) {\n"
                "\t\tpr_err(\"invalid driver pointer\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tsnprintf(tp, SZ_16, \"%d\", DOWN_CHECK_TOPOLOGY);\n",
            ),
            (
                "\thdcp = dev_get_drvdata(dev);\n"
                "\tif (!hdcp) {\n"
                "\t\tpr_err(\"invalid driver pointer\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tmsgid = buf[0];\n",
                "\thdcp = dev_get_drvdata(dev);\n"
                "\tif (!hdcp) {\n"
                "\t\tpr_err(\"invalid driver pointer\\n\");\n"
                "\t\treturn -ENODEV;\n"
                "\t}\n"
                "\n"
                "\tif (!count)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmsgid = buf[0];\n",
            ),
        ],
    )

    # =========================================================================
    # 2. techpack/display/msm/msm_atomic.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_atomic.c",
        "/* COS17_R8_W3_MSM_ATOMIC_FIX */",
        "msm_atomic.c guard IS_ERR_OR_NULL bo, avoid signed shift UB, and bail on non-EDEADLK lock failure",
        [
            (
                "\tobj = msm_framebuffer_bo(new_state->fb, 0);\n"
                "\tmsm_obj = to_msm_bo(obj);\n"
                "\tfence = dma_resv_get_excl_rcu(msm_obj->resv);\n",
                "\tobj = msm_framebuffer_bo(new_state->fb, 0); /* COS17_R8_W3_MSM_ATOMIC_FIX */\n"
                "\tif (IS_ERR_OR_NULL(obj))\n"
                "\t\treturn -EINVAL;\n"
                "\tmsm_obj = to_msm_bo(obj);\n"
                "\tfence = dma_resv_get_excl_rcu(msm_obj->resv);\n",
            ),
            (
                "\t\tif ((new_plane_state->fb != old_plane_state->fb)\n"
                "\t\t\t\t&& new_plane_state->fb) {\n"
                "\t\t\tstruct drm_gem_object *obj =\n"
                "\t\t\t\tmsm_framebuffer_bo(new_plane_state->fb, 0);\n"
                "\t\t\tstruct msm_gem_object *msm_obj = to_msm_bo(obj);\n"
                "\t\t\tstruct dma_fence *fence =\n"
                "\t\t\t\tdma_resv_get_excl_rcu(msm_obj->resv);\n"
                "\n"
                "\t\t\tdrm_atomic_set_fence_for_plane(new_plane_state, fence);\n"
                "\t\t}\n"
                "\t\tc->plane_mask |= (1 << drm_plane_index(plane));\n",
                "\t\tif ((new_plane_state->fb != old_plane_state->fb)\n"
                "\t\t\t\t&& new_plane_state->fb) {\n"
                "\t\t\tstruct drm_gem_object *obj =\n"
                "\t\t\t\tmsm_framebuffer_bo(new_plane_state->fb, 0);\n"
                "\n"
                "\t\t\tif (!IS_ERR_OR_NULL(obj)) {\n"
                "\t\t\t\tstruct msm_gem_object *msm_obj = to_msm_bo(obj);\n"
                "\t\t\t\tstruct dma_fence *fence =\n"
                "\t\t\t\t\tdma_resv_get_excl_rcu(msm_obj->resv);\n"
                "\n"
                "\t\t\t\tdrm_atomic_set_fence_for_plane(new_plane_state,\n"
                "\t\t\t\t\t\tfence);\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tc->plane_mask |= (1U << drm_plane_index(plane));\n",
            ),
            (
                "\tif (ret == -EDEADLK) {\n"
                "\t\tdrm_modeset_backoff(state->acquire_ctx);\n"
                "\t\tgoto retry;\n"
                "\t}\n",
                "\tif (ret == -EDEADLK) {\n"
                "\t\tdrm_modeset_backoff(state->acquire_ctx);\n"
                "\t\tgoto retry;\n"
                "\t}\n"
                "\tif (ret)\n"
                "\t\tgoto err_free;\n",
            ),
        ],
    )

    # =========================================================================
    # 3. techpack/display/msm/msm_cooling_device.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_cooling_device.c",
        "/* COS17_R8_W3_MSM_COOLING_DEVICE_FIX */",
        "msm_cooling_device.c init notifier_head before thermal registration and guard ERR_PTR in unregister",
        [
            (
                "\tdisp_cdev->cdev = thermal_of_cooling_device_register(dev->of_node,\n"
                "\t\t\t\t(char *)dev_name(&bd->dev), disp_cdev,\n"
                "\t\t\t\t&sde_cdev_ops);\n"
                "\tif (IS_ERR_OR_NULL(disp_cdev->cdev)) {\n"
                "\t\tpr_err(\"cooling device register failed\\n\");\n"
                "\t\treturn (void *)disp_cdev->cdev;\n"
                "\t}\n"
                "\tBLOCKING_INIT_NOTIFIER_HEAD(&disp_cdev->notifier_head);\n"
                "\tblocking_notifier_chain_register(&disp_cdev->notifier_head, n);\n",
                "\tBLOCKING_INIT_NOTIFIER_HEAD(&disp_cdev->notifier_head); /* COS17_R8_W3_MSM_COOLING_DEVICE_FIX */\n"
                "\tblocking_notifier_chain_register(&disp_cdev->notifier_head, n);\n"
                "\n"
                "\tdisp_cdev->cdev = thermal_of_cooling_device_register(dev->of_node,\n"
                "\t\t\t\t(char *)dev_name(&bd->dev), disp_cdev,\n"
                "\t\t\t\t&sde_cdev_ops);\n"
                "\tif (IS_ERR_OR_NULL(disp_cdev->cdev)) {\n"
                "\t\tpr_err(\"cooling device register failed\\n\");\n"
                "\t\tblocking_notifier_chain_unregister(&disp_cdev->notifier_head,\n"
                "\t\t\t\tn);\n"
                "\t\treturn (void *)disp_cdev->cdev;\n"
                "\t}\n",
            ),
            (
                "void backlight_cdev_unregister(struct sde_cdev *cdev)\n"
                "{\n"
                "\tif (!cdev)\n"
                "\t\treturn;\n",
                "void backlight_cdev_unregister(struct sde_cdev *cdev)\n"
                "{\n"
                "\tif (IS_ERR_OR_NULL(cdev))\n"
                "\t\treturn;\n",
            ),
        ],
    )

    # =========================================================================
    # 4. techpack/display/msm/msm_drv.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_drv.c",
        "/* COS17_R8_W3_MSM_DRV_FIX */",
        "msm_drv.c guard wq/kms callbacks, return 0 on pm_runtime active, propagate kms init error, fix postclose ctx leak & enable_refcnt wrap",
        [
            (
                "\tflush_workqueue(priv->wq);\n"
                "\tpm_runtime_get_sync(dev);\n",
                "\tif (priv->wq) /* COS17_R8_W3_MSM_DRV_FIX */\n"
                "\t\tflush_workqueue(priv->wq);\n"
                "\tpm_runtime_get_sync(dev);\n",
            ),
            (
                "\tdrm_kms_helper_poll_fini(ddev);\n"
                "\tif (kms && kms->funcs)\n"
                "\t\tkms->funcs->debugfs_destroy(kms);\n",
                "\tdrm_kms_helper_poll_fini(ddev);\n"
                "\tif (kms && kms->funcs && kms->funcs->debugfs_destroy)\n"
                "\t\tkms->funcs->debugfs_destroy(kms);\n",
            ),
            (
                "\tif (kms && kms->funcs)\n"
                "\t\tkms->funcs->destroy(kms);\n",
                "\tif (kms && kms->funcs && kms->funcs->destroy)\n"
                "\t\tkms->funcs->destroy(kms);\n",
            ),
            (
                "\tddev->dev_private = NULL;\n"
                "\tdestroy_workqueue(priv->wq);\n"
                "\tkfree(priv);\n",
                "\tddev->dev_private = NULL;\n"
                "\tif (priv->wq)\n"
                "\t\tdestroy_workqueue(priv->wq);\n"
                "\tkfree(priv);\n",
            ),
            (
                "\tfor (i = 0; i < SDE_POWER_HANDLE_DBUS_ID_MAX; i++)\n"
                "\t\tsde_power_data_bus_set_quota(&priv->phandle, i,\n"
                "\t\t\tSDE_POWER_HANDLE_CONT_SPLASH_BUS_AB_QUOTA,\n"
                "\t\t\tSDE_POWER_HANDLE_CONT_SPLASH_BUS_IB_QUOTA);\n"
                "\n"
                "\treturn ret;\n",
                "\tfor (i = 0; i < SDE_POWER_HANDLE_DBUS_ID_MAX; i++)\n"
                "\t\tsde_power_data_bus_set_quota(&priv->phandle, i,\n"
                "\t\t\tSDE_POWER_HANDLE_CONT_SPLASH_BUS_AB_QUOTA,\n"
                "\t\t\tSDE_POWER_HANDLE_CONT_SPLASH_BUS_IB_QUOTA);\n"
                "\n"
                "\treturn 0;\n",
            ),
            (
                "\tpriv->wq = alloc_ordered_workqueue(\"msm_drm\", 0);\n"
                "\tinit_waitqueue_head(&priv->pending_crtcs_event);\n",
                "\tpriv->wq = alloc_ordered_workqueue(\"msm_drm\", 0);\n"
                "\tif (!priv->wq) {\n"
                "\t\tret = -ENOMEM;\n"
                "\t\tgoto bind_fail;\n"
                "\t}\n"
                "\tinit_waitqueue_head(&priv->pending_crtcs_event);\n",
            ),
            (
                "\tkms = _msm_drm_component_init_helper(priv, ddev, dev, pdev);\n"
                "\tif (IS_ERR_OR_NULL(kms)) {\n"
                "\t\tdev_err(dev, \"msm_drm_component_init_helper failed\\n\");\n"
                "\t\tgoto fail;\n"
                "\t}\n",
                "\tkms = _msm_drm_component_init_helper(priv, ddev, dev, pdev);\n"
                "\tif (IS_ERR_OR_NULL(kms)) {\n"
                "\t\tret = kms ? PTR_ERR(kms) : -ENODEV;\n"
                "\t\tdev_err(dev, \"msm_drm_component_init_helper failed\\n\");\n"
                "\t\tgoto fail;\n"
                "\t}\n",
            ),
            (
                "bind_fail:\n"
                "\tmsm_mdss_destroy(ddev);\n",
                "bind_fail:\n"
                "\tif (priv->wq)\n"
                "\t\tdestroy_workqueue(priv->wq);\n"
                "\tmsm_mdss_destroy(ddev);\n",
            ),
            (
                "static void msm_postclose(struct drm_device *dev, struct drm_file *file)\n"
                "{\n"
                "\tstruct msm_drm_private *priv = dev->dev_private;\n"
                "\tstruct msm_file_private *ctx = file->driver_priv;\n"
                "\tstruct msm_kms *kms = priv->kms;\n"
                "\n"
                "\tif (!kms)\n"
                "\t\treturn;\n",
                "static void msm_postclose(struct drm_device *dev, struct drm_file *file)\n"
                "{\n"
                "\tstruct msm_drm_private *priv = dev->dev_private;\n"
                "\tstruct msm_file_private *ctx = file->driver_priv;\n"
                "\tstruct msm_kms *kms = priv ? priv->kms : NULL;\n"
                "\n"
                "\tif (!ctx)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (!kms) {\n"
                "\t\tcontext_close(ctx);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tif (unlikely(!power_ctrl)) {\n"
                "\t\tDRM_ERROR(\"invalid ioctl data\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpriv = dev->dev_private;\n"
                "\n"
                "\tmutex_lock(&ctx->power_lock);\n"
                "\n"
                "\told_cnt = ctx->enable_refcnt;\n"
                "\tif (power_ctrl->enable) {\n"
                "\t\tif (!ctx->enable_refcnt)\n"
                "\t\t\tvote_req = true;\n"
                "\t\tctx->enable_refcnt++;\n",
                "\tif (unlikely(!power_ctrl || !ctx)) {\n"
                "\t\tDRM_ERROR(\"invalid ioctl data\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tpriv = dev->dev_private;\n"
                "\n"
                "\tmutex_lock(&ctx->power_lock);\n"
                "\n"
                "\told_cnt = ctx->enable_refcnt;\n"
                "\tif (power_ctrl->enable) {\n"
                "\t\tif (ctx->enable_refcnt == U16_MAX) {\n"
                "\t\t\trc = -EOVERFLOW;\n"
                "\t\t\tmutex_unlock(&ctx->power_lock);\n"
                "\t\t\treturn rc;\n"
                "\t\t}\n"
                "\t\tif (!ctx->enable_refcnt)\n"
                "\t\t\tvote_req = true;\n"
                "\t\tctx->enable_refcnt++;\n",
            ),
        ],
    )

    # =========================================================================
    # 5. techpack/display/msm/msm_fb.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_fb.c",
        "/* COS17_R8_W3_MSM_FB_FIX */",
        "msm_fb.c guard NULL format/info/kms/obj, plane bounds, and 64-bit min_size overflow",
        [
            (
                "\tif (!fb) {\n"
                "\t\tDRM_ERROR(\"from:%pS null fb\\n\", __builtin_return_address(0));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmsm_fb = to_msm_framebuffer(fb);\n"
                "\tn = fb->format->num_planes;\n",
                "\tif (!fb || !fb->format) { /* COS17_R8_W3_MSM_FB_FIX */\n"
                "\t\tDRM_ERROR(\"from:%pS null fb\\n\", __builtin_return_address(0));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmsm_fb = to_msm_framebuffer(fb);\n"
                "\tn = fb->format->num_planes;\n",
            ),
            (
                "\tif (fb == NULL) {\n"
                "\t\tDRM_ERROR(\"from:%pS null fb\\n\", __builtin_return_address(0));\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmsm_fb = to_msm_framebuffer(fb);\n"
                "\tn = fb->format->num_planes;\n",
                "\tif (!fb || !fb->format) {\n"
                "\t\tDRM_ERROR(\"from:%pS null fb\\n\", __builtin_return_address(0));\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tmsm_fb = to_msm_framebuffer(fb);\n"
                "\tn = fb->format->num_planes;\n",
            ),
            (
                "\tif (!fb) {\n"
                "\t\tDRM_ERROR(\"from:%pS null fb\\n\", __builtin_return_address(0));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!fb->obj[plane])\n",
                "\tif (!fb || plane < 0 || (unsigned int)plane >= ARRAY_SIZE(fb->obj)) {\n"
                "\t\tDRM_ERROR(\"from:%pS null fb\\n\", __builtin_return_address(0));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!fb->obj[plane])\n",
            ),
            (
                "\tif (!fb) {\n"
                "\t\tDRM_ERROR(\"from:%pS null fb\\n\", __builtin_return_address(0));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmsm_fb = to_msm_framebuffer(fb);\n"
                "\n"
                "\tif (!msm_fb->base.obj[plane])\n",
                "\tif (!fb || plane < 0 || (unsigned int)plane >= ARRAY_SIZE(fb->obj)) {\n"
                "\t\tDRM_ERROR(\"from:%pS null fb\\n\", __builtin_return_address(0));\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmsm_fb = to_msm_framebuffer(fb);\n"
                "\n"
                "\tif (!msm_fb->base.obj[plane])\n",
            ),
            (
                "\tconst struct drm_format_info *info = drm_get_format_info(dev,\n"
                "\t\t\t\t\t\t\t\tmode_cmd);\n"
                "\tstruct drm_gem_object *bos[4] = {0};\n"
                "\tstruct drm_framebuffer *fb;\n"
                "\tint ret, i, n = info->num_planes;\n",
                "\tconst struct drm_format_info *info = drm_get_format_info(dev,\n"
                "\t\t\t\t\t\t\t\tmode_cmd);\n"
                "\tstruct drm_gem_object *bos[4] = {0};\n"
                "\tstruct drm_framebuffer *fb;\n"
                "\tint ret, i, n;\n"
                "\n"
                "\tif (!info || info->num_planes > ARRAY_SIZE(bos))\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tn = info->num_planes;\n",
            ),
            (
                "\tconst struct drm_format_info *info = drm_get_format_info(dev,\n"
                "\t\t\t\t\t\t\t\tmode_cmd);\n"
                "\tstruct msm_drm_private *priv = dev->dev_private;\n"
                "\tstruct msm_kms *kms = priv->kms;\n"
                "\tstruct msm_framebuffer *msm_fb = NULL;\n"
                "\tstruct drm_framebuffer *fb;\n"
                "\tconst struct msm_format *format;\n"
                "\tint ret, i, num_planes;\n"
                "\tbool is_modified = false;\n"
                "\n"
                "\tDBG(\"create framebuffer: dev=%pK, mode_cmd=%pK (%dx%d@%4.4s)\",\n"
                "\t\t\tdev, mode_cmd, mode_cmd->width, mode_cmd->height,\n"
                "\t\t\t(char *)&mode_cmd->pixel_format);\n"
                "\n"
                "\tnum_planes = info->num_planes;\n",
                "\tconst struct drm_format_info *info = drm_get_format_info(dev,\n"
                "\t\t\t\t\t\t\t\tmode_cmd);\n"
                "\tstruct msm_drm_private *priv = dev->dev_private;\n"
                "\tstruct msm_kms *kms;\n"
                "\tstruct msm_framebuffer *msm_fb = NULL;\n"
                "\tstruct drm_framebuffer *fb;\n"
                "\tconst struct msm_format *format;\n"
                "\tint ret, i, num_planes;\n"
                "\tbool is_modified = false;\n"
                "\n"
                "\tif (!info || !priv || !priv->kms || !priv->kms->funcs ||\n"
                "\t\t\t!priv->kms->funcs->get_format)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tkms = priv->kms;\n"
                "\n"
                "\tDBG(\"create framebuffer: dev=%pK, mode_cmd=%pK (%dx%d@%4.4s)\",\n"
                "\t\t\tdev, mode_cmd, mode_cmd->width, mode_cmd->height,\n"
                "\t\t\t(char *)&mode_cmd->pixel_format);\n"
                "\n"
                "\tnum_planes = info->num_planes;\n",
            ),
            (
                "\t\tfor (i = 0; i < num_planes; i++) {\n"
                "\t\t\tunsigned int width = mode_cmd->width / (i ?\n"
                "\t\t\t\t\tinfo->hsub : 1);\n"
                "\t\t\tunsigned int height = mode_cmd->height / (i ?\n"
                "\t\t\t\t\tinfo->vsub : 1);\n"
                "\t\t\tunsigned int min_size;\n"
                "\n"
                "\t\t\tmin_size = (height - 1) * mode_cmd->pitches[i]\n"
                "\t\t\t\t+ width * info->cpp[i]\n"
                "\t\t\t\t+ mode_cmd->offsets[i];\n"
                "\n"
                "\t\t\tif (!bos[i] || bos[i]->size < min_size) {\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n"
                "\t\t}\n",
                "\t\tfor (i = 0; i < num_planes; i++) {\n"
                "\t\t\tunsigned int width;\n"
                "\t\t\tunsigned int height;\n"
                "\t\t\tu64 min_size;\n"
                "\n"
                "\t\t\tif (i && (!info->hsub || !info->vsub)) {\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\twidth = mode_cmd->width / (i ? info->hsub : 1);\n"
                "\t\t\theight = mode_cmd->height / (i ? info->vsub : 1);\n"
                "\t\t\tif (!width || !height) {\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tmin_size = (u64)(height - 1) * mode_cmd->pitches[i]\n"
                "\t\t\t\t+ (u64)width * info->cpp[i]\n"
                "\t\t\t\t+ mode_cmd->offsets[i];\n"
                "\n"
                "\t\t\tif (!bos[i] || bos[i]->size < min_size) {\n"
                "\t\t\t\tret = -EINVAL;\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "int msm_fb_obj_get_attrs(struct drm_gem_object *obj, int *fb_ns,\n"
                "\t int *fb_sec, int *fb_sec_dir, unsigned long *flags)\n"
                "{\n"
                "\n"
                "\tstruct msm_gem_object *msm_obj = to_msm_bo(obj);\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!obj->import_attach) {\n",
                "int msm_fb_obj_get_attrs(struct drm_gem_object *obj, int *fb_ns,\n"
                "\t int *fb_sec, int *fb_sec_dir, unsigned long *flags)\n"
                "{\n"
                "\tstruct msm_gem_object *msm_obj;\n"
                "\tint ret = 0;\n"
                "\n"
                "\tif (!obj || !fb_ns || !fb_sec || !fb_sec_dir || !flags)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tmsm_obj = to_msm_bo(obj);\n"
                "\n"
                "\tif (!obj->import_attach) {\n",
            ),
        ],
    )

    # =========================================================================
    # 6. techpack/display/msm/msm_gem.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_gem.c",
        "/* COS17_R8_W3_MSM_GEM_FIX */",
        "msm_gem.c fix sgt fail rollback, fault OOB/ERR_PTR, dma-buf UAF/reattach, dumb_create overflow, vmap cpu_access leak, and _msm_gem_new init/lock order",
        [
            (
                "static void msm_gem_vunmap_locked(struct drm_gem_object *obj);\n",
                "static void msm_gem_vunmap_locked(struct drm_gem_object *obj);\n"
                "static void put_pages(struct drm_gem_object *obj); /* COS17_R8_W3_MSM_GEM_FIX */\n",
            ),
            (
                "\t\tif (IS_ERR(msm_obj->sgt)) {\n"
                "\t\t\tvoid *ptr = ERR_CAST(msm_obj->sgt);\n"
                "\n"
                "\t\t\tdev_err(dev->dev, \"failed to allocate sgt\\n\");\n"
                "\t\t\tmsm_obj->sgt = NULL;\n"
                "\t\t\treturn ptr;\n"
                "\t\t}\n",
                "\t\tif (IS_ERR(msm_obj->sgt)) {\n"
                "\t\t\tvoid *ptr = ERR_CAST(msm_obj->sgt);\n"
                "\n"
                "\t\t\tdev_err(dev->dev, \"failed to allocate sgt\\n\");\n"
                "\t\t\tmsm_obj->sgt = NULL;\n"
                "\t\t\tput_pages(obj);\n"
                "\t\t\treturn ptr;\n"
                "\t\t}\n",
            ),
            (
                "\taspace_dev = msm_gem_get_aspace_device(msm_obj->aspace);\n"
                "\tif (aspace_dev)\n"
                "\t\tdma_sync_sg_for_device(aspace_dev, msm_obj->sgt->sgl,\n",
                "\taspace_dev = msm_gem_get_aspace_device(msm_obj->aspace);\n"
                "\tif (aspace_dev && msm_obj->sgt)\n"
                "\t\tdma_sync_sg_for_device(aspace_dev, msm_obj->sgt->sgl,\n",
            ),
            (
                "\tstruct vm_area_struct *vma = vmf->vma;\n"
                "\tstruct drm_gem_object *obj = vma->vm_private_data;\n"
                "\tstruct msm_gem_object *msm_obj = to_msm_bo(obj);\n"
                "\tstruct page **pages;\n",
                "\tstruct vm_area_struct *vma = vmf->vma;\n"
                "\tstruct drm_gem_object *obj = vma->vm_private_data;\n"
                "\tstruct msm_gem_object *msm_obj = to_msm_bo(obj);\n"
                "\tstruct msm_gem_address_space *aspace;\n"
                "\tstruct page **pages;\n",
            ),
            (
                "\tmsm_obj->aspace = msm_gem_smmu_address_space_get(obj->dev,\n"
                "\t\tMSM_SMMU_DOMAIN_UNSECURE);\n"
                "\t/* make sure we have pages attached now */\n"
                "\tpages = get_pages(obj);\n"
                "\tif (IS_ERR(pages)) {\n"
                "\t\tret = vmf_error(PTR_ERR(pages));\n"
                "\t\tgoto out_unlock;\n"
                "\t}\n"
                "\n"
                "\t/* We don't use vmf->pgoff since that has the fake offset: */\n"
                "\tpgoff = (vmf->address - vma->vm_start) >> PAGE_SHIFT;\n"
                "\n"
                "\tpfn = page_to_pfn(pages[pgoff]);\n",
                "\taspace = msm_gem_smmu_address_space_get(obj->dev,\n"
                "\t\tMSM_SMMU_DOMAIN_UNSECURE);\n"
                "\tif (!IS_ERR(aspace))\n"
                "\t\tmsm_obj->aspace = aspace;\n"
                "\t/* make sure we have pages attached now */\n"
                "\tpages = get_pages(obj);\n"
                "\tif (IS_ERR_OR_NULL(pages)) {\n"
                "\t\tret = pages ? vmf_error(PTR_ERR(pages)) : VM_FAULT_SIGBUS;\n"
                "\t\tgoto out_unlock;\n"
                "\t}\n"
                "\n"
                "\t/* We don't use vmf->pgoff since that has the fake offset: */\n"
                "\tpgoff = (vmf->address - vma->vm_start) >> PAGE_SHIFT;\n"
                "\tif (pgoff >= (obj->size >> PAGE_SHIFT)) {\n"
                "\t\tret = VM_FAULT_SIGBUS;\n"
                "\t\tgoto out_unlock;\n"
                "\t}\n"
                "\n"
                "\tpfn = page_to_pfn(pages[pgoff]);\n",
            ),
            (
                "\tif (!msm_obj->sgt) {\n"
                "\t\tsgt = dma_buf_map_attachment(obj->import_attach,\n"
                "\t\t\t\t\t\tDMA_BIDIRECTIONAL);\n"
                "\t\tif (IS_ERR_OR_NULL(sgt)) {\n"
                "\t\t\tDRM_ERROR(\"dma_buf_map_attachment failure, err=%ld\\n\",\n"
                "\t\t\t\t\tPTR_ERR(sgt));\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tmsm_obj->sgt = sgt;\n"
                "\t}\n"
                "\n"
                "\treturn sg_phys(msm_obj->sgt->sgl);\n",
                "\tif (!msm_obj->sgt) {\n"
                "\t\tif (!obj->import_attach)\n"
                "\t\t\treturn 0;\n"
                "\t\tsgt = dma_buf_map_attachment(obj->import_attach,\n"
                "\t\t\t\t\t\tDMA_BIDIRECTIONAL);\n"
                "\t\tif (IS_ERR_OR_NULL(sgt)) {\n"
                "\t\t\tDRM_ERROR(\"dma_buf_map_attachment failure, err=%ld\\n\",\n"
                "\t\t\t\t\tPTR_ERR(sgt));\n"
                "\t\t\treturn 0;\n"
                "\t\t}\n"
                "\t\tmsm_obj->sgt = sgt;\n"
                "\t}\n"
                "\n"
                "\tif (!msm_obj->sgt->sgl)\n"
                "\t\treturn 0;\n"
                "\n"
                "\treturn sg_phys(msm_obj->sgt->sgl);\n",
            ),
            (
                "\t\t\tif (msm_obj->sgt)\n"
                "\t\t\t\tdma_buf_unmap_attachment(obj->import_attach,\n"
                "\t\t\t\t\tmsm_obj->sgt, DMA_BIDIRECTIONAL);\n"
                "\t\t\tdma_buf_detach(dmabuf, obj->import_attach);\n"
                "\n"
                "\t\t\tobj->import_attach = dma_buf_attach(dmabuf, dev);\n"
                "\t\t\tif (IS_ERR(obj->import_attach)) {\n"
                "\t\t\t\tDRM_ERROR(\"dma_buf_attach failure, err=%ld\\n\",\n"
                "\t\t\t\t\t\tPTR_ERR(obj->import_attach));\n"
                "\t\t\t\tret = PTR_ERR(obj->import_attach);\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n",
                "\t\t\tif (msm_obj->sgt) {\n"
                "\t\t\t\tdma_buf_unmap_attachment(obj->import_attach,\n"
                "\t\t\t\t\tmsm_obj->sgt, DMA_BIDIRECTIONAL);\n"
                "\t\t\t\tmsm_obj->sgt = NULL;\n"
                "\t\t\t}\n"
                "\t\t\tdma_buf_detach(dmabuf, obj->import_attach);\n"
                "\n"
                "\t\t\tobj->import_attach = dma_buf_attach(dmabuf, dev);\n"
                "\t\t\tif (IS_ERR(obj->import_attach)) {\n"
                "\t\t\t\tDRM_ERROR(\"dma_buf_attach failure, err=%ld\\n\",\n"
                "\t\t\t\t\t\tPTR_ERR(obj->import_attach));\n"
                "\t\t\t\tret = PTR_ERR(obj->import_attach);\n"
                "\t\t\t\tobj->import_attach = NULL;\n"
                "\t\t\t\treturn ret;\n"
                "\t\t\t}\n",
            ),
            (
                "int msm_gem_dumb_create(struct drm_file *file, struct drm_device *dev,\n"
                "\t\tstruct drm_mode_create_dumb *args)\n"
                "{\n"
                "\targs->pitch = align_pitch(args->width, args->bpp);\n"
                "\targs->size  = PAGE_ALIGN(args->pitch * args->height);\n"
                "\treturn msm_gem_new_handle(dev, file, args->size,\n"
                "\t\t\tMSM_BO_SCANOUT | MSM_BO_WC, &args->handle, \"dumb\");\n"
                "}\n",
                "int msm_gem_dumb_create(struct drm_file *file, struct drm_device *dev,\n"
                "\t\tstruct drm_mode_create_dumb *args)\n"
                "{\n"
                "\tu64 pitch, size;\n"
                "\n"
                "\tif (!args->width || !args->height || !args->bpp)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpitch = (((u64)args->bpp + 7) / 8) *\n"
                "\t\t\tALIGN((u64)args->width, 32);\n"
                "\tif (!pitch || pitch > U32_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tsize = pitch * args->height;\n"
                "\tif (!size || size > (U32_MAX - PAGE_SIZE + 1))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\targs->pitch = pitch;\n"
                "\targs->size  = PAGE_ALIGN(size);\n"
                "\treturn msm_gem_new_handle(dev, file, args->size,\n"
                "\t\t\tMSM_BO_SCANOUT | MSM_BO_WC, &args->handle, \"dumb\");\n"
                "}\n",
            ),
            (
                "\t\tif (obj->import_attach) {\n"
                "\t\t\tret = dma_buf_begin_cpu_access(\n"
                "\t\t\t\tobj->import_attach->dmabuf, DMA_BIDIRECTIONAL);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto fail;\n"
                "\n"
                "\t\t\tmsm_obj->vaddr =\n"
                "\t\t\t\tdma_buf_vmap(obj->import_attach->dmabuf);\n"
                "\t\t} else {\n"
                "\t\t\tmsm_obj->vaddr = vmap(pages, obj->size >> PAGE_SHIFT,\n"
                "\t\t\t\tVM_MAP, pgprot_writecombine(PAGE_KERNEL));\n"
                "\t\t}\n"
                "\n"
                "\t\tif (msm_obj->vaddr == NULL) {\n"
                "\t\t\tret = -ENOMEM;\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n",
                "\t\tif (obj->import_attach) {\n"
                "\t\t\tret = dma_buf_begin_cpu_access(\n"
                "\t\t\t\tobj->import_attach->dmabuf, DMA_BIDIRECTIONAL);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto fail;\n"
                "\n"
                "\t\t\tmsm_obj->vaddr =\n"
                "\t\t\t\tdma_buf_vmap(obj->import_attach->dmabuf);\n"
                "\t\t\tif (IS_ERR_OR_NULL(msm_obj->vaddr)) {\n"
                "\t\t\t\tret = msm_obj->vaddr ?\n"
                "\t\t\t\t\tPTR_ERR(msm_obj->vaddr) : -ENOMEM;\n"
                "\t\t\t\tmsm_obj->vaddr = NULL;\n"
                "\t\t\t\tdma_buf_end_cpu_access(\n"
                "\t\t\t\t\tobj->import_attach->dmabuf,\n"
                "\t\t\t\t\tDMA_BIDIRECTIONAL);\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tmsm_obj->vaddr = vmap(pages, obj->size >> PAGE_SHIFT,\n"
                "\t\t\t\tVM_MAP, pgprot_writecombine(PAGE_KERNEL));\n"
                "\t\t\tif (msm_obj->vaddr == NULL) {\n"
                "\t\t\t\tret = -ENOMEM;\n"
                "\t\t\t\tgoto fail;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "\tif (use_vram) {\n"
                "\t\tstruct msm_gem_vma *vma;\n"
                "\t\tstruct page **pages;\n"
                "\t\tstruct msm_gem_object *msm_obj = to_msm_bo(obj);\n"
                "\n"
                "\t\tmutex_lock(&msm_obj->lock);\n"
                "\n"
                "\t\tvma = add_vma(obj, NULL);\n"
                "\t\tmutex_unlock(&msm_obj->lock);\n"
                "\t\tif (IS_ERR(vma)) {\n"
                "\t\t\tret = PTR_ERR(vma);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\n"
                "\t\tto_msm_bo(obj)->vram_node = &vma->node;\n"
                "\n"
                "\t\tdrm_gem_private_object_init(dev, obj, size);\n"
                "\n"
                "\t\tpages = get_pages(obj);\n"
                "\t\tif (IS_ERR(pages)) {\n"
                "\t\t\tret = PTR_ERR(pages);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\n"
                "\t\tvma->iova = physaddr(obj);\n"
                "\t} else {\n"
                "\t\tret = drm_gem_object_init(dev, obj, size);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\treturn obj;\n"
                "\n"
                "fail:\n"
                "\tdrm_gem_object_put_unlocked(obj);\n"
                "\treturn ERR_PTR(ret);\n",
                "\tif (use_vram) {\n"
                "\t\tstruct msm_gem_vma *vma;\n"
                "\t\tstruct page **pages;\n"
                "\t\tstruct msm_gem_object *msm_obj = to_msm_bo(obj);\n"
                "\n"
                "\t\tdrm_gem_private_object_init(dev, obj, size);\n"
                "\n"
                "\t\tmutex_lock(&msm_obj->lock);\n"
                "\n"
                "\t\tvma = add_vma(obj, NULL);\n"
                "\t\tmutex_unlock(&msm_obj->lock);\n"
                "\t\tif (IS_ERR(vma)) {\n"
                "\t\t\tret = PTR_ERR(vma);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\n"
                "\t\tto_msm_bo(obj)->vram_node = &vma->node;\n"
                "\n"
                "\t\tpages = get_pages(obj);\n"
                "\t\tif (IS_ERR(pages)) {\n"
                "\t\t\tret = PTR_ERR(pages);\n"
                "\t\t\tgoto fail;\n"
                "\t\t}\n"
                "\n"
                "\t\tvma->iova = physaddr(obj);\n"
                "\t} else {\n"
                "\t\tret = drm_gem_object_init(dev, obj, size);\n"
                "\t\tif (ret)\n"
                "\t\t\tgoto fail;\n"
                "\t}\n"
                "\n"
                "\treturn obj;\n"
                "\n"
                "fail:\n"
                "\tif (obj) {\n"
                "\t\tif (struct_mutex_locked)\n"
                "\t\t\tdrm_gem_object_put(obj);\n"
                "\t\telse\n"
                "\t\t\tdrm_gem_object_put_unlocked(obj);\n"
                "\t}\n"
                "\treturn ERR_PTR(ret);\n",
            ),
        ],
    )

    # =========================================================================
    # 7. techpack/display/msm/msm_gem_prime.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_gem_prime.c",
        "/* COS17_R8_W3_MSM_GEM_PRIME_FIX */",
        "msm_gem_prime.c propagate get_pages error in pin, set -EINVAL on missing kms ops, and put dma_buf on attach failure",
        [
            (
                "int msm_gem_prime_pin(struct drm_gem_object *obj)\n"
                "{\n"
                "\tif (!obj->import_attach)\n"
                "\t\tmsm_gem_get_pages(obj);\n"
                "\treturn 0;\n"
                "}\n",
                "int msm_gem_prime_pin(struct drm_gem_object *obj)\n"
                "{\n"
                "\tif (!obj->import_attach) { /* COS17_R8_W3_MSM_GEM_PRIME_FIX */\n"
                "\t\tstruct page **pages = msm_gem_get_pages(obj);\n"
                "\n"
                "\t\tif (IS_ERR(pages))\n"
                "\t\t\treturn PTR_ERR(pages);\n"
                "\t}\n"
                "\treturn 0;\n"
                "}\n",
            ),
            (
                "\tif (!kms || !kms->funcs->get_address_space_device) {\n"
                "\t\tDRM_ERROR(\"invalid kms ops\\n\");\n"
                "\t\tgoto fail_put;\n"
                "\t}\n",
                "\tif (!kms || !kms->funcs || !kms->funcs->get_address_space_device) {\n"
                "\t\tDRM_ERROR(\"invalid kms ops\\n\");\n"
                "\t\tret = -EINVAL;\n"
                "\t\tgoto fail_put;\n"
                "\t}\n",
            ),
            (
                "\tattach = dma_buf_attach(dma_buf, attach_dev);\n"
                "\tif (IS_ERR(attach)) {\n"
                "\t\tDRM_ERROR(\"dma_buf_attach failure, err=%ld\\n\", PTR_ERR(attach));\n"
                "\t\treturn ERR_CAST(attach);\n"
                "\t}\n",
                "\tattach = dma_buf_attach(dma_buf, attach_dev);\n"
                "\tif (IS_ERR(attach)) {\n"
                "\t\tDRM_ERROR(\"dma_buf_attach failure, err=%ld\\n\", PTR_ERR(attach));\n"
                "\t\tret = PTR_ERR(attach);\n"
                "\t\tgoto fail_put;\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 8. techpack/display/msm/msm_gem_vma.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_gem_vma.c",
        "/* COS17_R8_W3_MSM_GEM_VMA_FIX */",
        "msm_gem_vma.c fix kref/mm_node leaks on map failure, dispatch ops->destroy, and validate domain/mmu in create",
        [
            (
                "\tif (!aspace || !aspace->domain_attached)\n"
                "\t\treturn ret;\n"
                "\n"
                "\tret = aspace->mmu->funcs->map_dma_buf(aspace->mmu, sgt,\n"
                "\t\t\tDMA_BIDIRECTIONAL, flags);\n"
                "\tif (!ret)\n"
                "\t\tvma->iova = sg_dma_address(sgt->sgl);\n"
                "\n"
                "\t/* Get a reference to the aspace to keep it around */\n"
                "\tkref_get(&aspace->kref);\n",
                "\tif (!aspace || !aspace->domain_attached || !sgt || !sgt->sgl ||\n"
                "\t\t\t!aspace->mmu || !aspace->mmu->funcs ||\n"
                "\t\t\t!aspace->mmu->funcs->map_dma_buf) /* COS17_R8_W3_MSM_GEM_VMA_FIX */\n"
                "\t\treturn ret;\n"
                "\n"
                "\tret = aspace->mmu->funcs->map_dma_buf(aspace->mmu, sgt,\n"
                "\t\t\tDMA_BIDIRECTIONAL, flags);\n"
                "\tif (!ret) {\n"
                "\t\tvma->iova = sg_dma_address(sgt->sgl);\n"
                "\t\t/* Get a reference to the aspace to keep it around */\n"
                "\t\tkref_get(&aspace->kref);\n"
                "\t}\n",
            ),
            (
                "\tdrm_mm_takedown(&aspace->mm);\n"
                "\tif (aspace->mmu)\n"
                "\t\taspace->mmu->funcs->destroy(aspace->mmu);\n"
                "\tkfree(aspace);\n",
                "\tif (aspace->ops && aspace->ops->destroy)\n"
                "\t\taspace->ops->destroy(aspace);\n"
                "\telse if (aspace->mmu && aspace->mmu->funcs &&\n"
                "\t\t\taspace->mmu->funcs->destroy)\n"
                "\t\taspace->mmu->funcs->destroy(aspace->mmu);\n"
                "\tkfree(aspace);\n",
            ),
            (
                "\tif (aspace->mmu) {\n"
                "\t\tunsigned size = npages << PAGE_SHIFT;\n"
                "\t\tret = aspace->mmu->funcs->map(aspace->mmu, vma->iova, sgt,\n"
                "\t\t\t\tsize, IOMMU_READ | IOMMU_WRITE);\n"
                "\t}\n"
                "\n"
                "\t/* Get a reference to the aspace to keep it around */\n"
                "\tkref_get(&aspace->kref);\n",
                "\tif (aspace->mmu) {\n"
                "\t\tunsigned size = npages << PAGE_SHIFT;\n"
                "\t\tret = aspace->mmu->funcs->map(aspace->mmu, vma->iova, sgt,\n"
                "\t\t\t\tsize, IOMMU_READ | IOMMU_WRITE);\n"
                "\t\tif (ret) {\n"
                "\t\t\tspin_lock(&aspace->lock);\n"
                "\t\t\tdrm_mm_remove_node(&vma->node);\n"
                "\t\t\tspin_unlock(&aspace->lock);\n"
                "\t\t\tvma->iova = 0;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\t/* Get a reference to the aspace to keep it around */\n"
                "\tkref_get(&aspace->kref);\n",
            ),
            (
                "\tstruct msm_gem_address_space *aspace;\n"
                "\tu64 size = domain->geometry.aperture_end -\n"
                "\t\tdomain->geometry.aperture_start;\n"
                "\n"
                "\taspace = kzalloc(sizeof(*aspace), GFP_KERNEL);\n"
                "\tif (!aspace)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tspin_lock_init(&aspace->lock);\n"
                "\taspace->name = name;\n"
                "\taspace->mmu = msm_iommu_new(dev, domain);\n",
                "\tstruct msm_gem_address_space *aspace;\n"
                "\tu64 size;\n"
                "\n"
                "\tif (!domain)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tsize = domain->geometry.aperture_end -\n"
                "\t\tdomain->geometry.aperture_start;\n"
                "\n"
                "\taspace = kzalloc(sizeof(*aspace), GFP_KERNEL);\n"
                "\tif (!aspace)\n"
                "\t\treturn ERR_PTR(-ENOMEM);\n"
                "\n"
                "\tspin_lock_init(&aspace->lock);\n"
                "\taspace->name = name;\n"
                "\taspace->mmu = msm_iommu_new(dev, domain);\n"
                "\tif (IS_ERR(aspace->mmu)) {\n"
                "\t\tstruct msm_mmu *mmu = aspace->mmu;\n"
                "\n"
                "\t\tkfree(aspace);\n"
                "\t\treturn ERR_CAST(mmu);\n"
                "\t}\n",
            ),
        ],
    )

    # =========================================================================
    # 9. techpack/display/msm/msm_iommu.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_iommu.c",
        "/* COS17_R8_W3_MSM_IOMMU_FIX */",
        "msm_iommu.c validate sgt and unmap partial iommu_map_sg mapping on size mismatch",
        [
            (
                "//\tpm_runtime_get_sync(mmu->dev);\n"
                "\tret = iommu_map_sg(iommu->domain, iova, sgt->sgl, sgt->nents, prot);\n"
                "//\tpm_runtime_put_sync(mmu->dev);\n"
                "\tWARN_ON(!ret);\n"
                "\n"
                "\treturn (ret == len) ? 0 : -EINVAL;\n",
                "\tif (!sgt || !sgt->sgl) /* COS17_R8_W3_MSM_IOMMU_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "//\tpm_runtime_get_sync(mmu->dev);\n"
                "\tret = iommu_map_sg(iommu->domain, iova, sgt->sgl, sgt->nents, prot);\n"
                "//\tpm_runtime_put_sync(mmu->dev);\n"
                "\tWARN_ON(!ret);\n"
                "\tif (ret && ret != len)\n"
                "\t\tiommu_unmap(iommu->domain, iova, ret);\n"
                "\n"
                "\treturn (ret == len) ? 0 : -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 10. techpack/display/msm/msm_prop.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_prop.c",
        "/* COS17_R8_W3_MSM_PROP_FIX */",
        "msm_prop.c fix negative num_values, stale blob pointer UAF/double-put, NULL state/drm_prop derefs, and PTR_ERR(NULL)",
        [
            (
                "\tif (!name || !values || !num_values ||\n"
                "\t\t\t(property_idx >= info->property_count)) {\n",
                "\tif (!name || !values || num_values <= 0 || /* COS17_R8_W3_MSM_PROP_FIX */\n"
                "\t\t\t(property_idx >= info->property_count)) {\n",
            ),
            (
                "\t\t\t/* need to clear previous ref */\n"
                "\t\t\tif (property_state->values[property_idx].blob)\n"
                "\t\t\t\tdrm_property_blob_put(\n"
                "\t\t\t\t\tproperty_state->values[\n"
                "\t\t\t\t\t\tproperty_idx].blob);\n",
                "\t\t\t/* need to clear previous ref */\n"
                "\t\t\tif (property_state->values[property_idx].blob) {\n"
                "\t\t\t\tdrm_property_blob_put(\n"
                "\t\t\t\t\tproperty_state->values[\n"
                "\t\t\t\t\t\tproperty_idx].blob);\n"
                "\t\t\t\tproperty_state->values[property_idx].blob =\n"
                "\t\t\t\t\tNULL;\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (!info || (property_idx == -EINVAL) ||\n"
                "\t\t\t!property_state->values || !val) {\n",
                "\tif (!info || (property_idx == -EINVAL) ||\n"
                "\t\t\t!property_state || !property_state->values || !val) {\n",
            ),
            (
                "\t\t\tif (IS_ERR_OR_NULL(blob)) {\n"
                "\t\t\t\trc = PTR_ERR(blob);\n"
                "\t\t\t\tDRM_ERROR(\"failed to create blob, %d\\n\", rc);\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n",
                "\t\t\tif (IS_ERR_OR_NULL(blob)) {\n"
                "\t\t\t\trc = blob ? PTR_ERR(blob) : -ENOMEM;\n"
                "\t\t\t\tDRM_ERROR(\"failed to create blob, %d\\n\", rc);\n"
                "\t\t\t\tgoto exit;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\t/* update the new default value for immutables */\n"
                "\t\tdrm_prop = info->property_array[property_idx];\n"
                "\t\tif (drm_prop->flags & DRM_MODE_PROP_IMMUTABLE)\n"
                "\t\t\tinfo->property_data[property_idx].default_value = val;\n",
                "\t\t/* update the new default value for immutables */\n"
                "\t\tdrm_prop = info->property_array[property_idx];\n"
                "\t\tif (!drm_prop) {\n"
                "\t\t\tmutex_unlock(&info->property_lock);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tif (drm_prop->flags & DRM_MODE_PROP_IMMUTABLE)\n"
                "\t\t\tinfo->property_data[property_idx].default_value = val;\n",
            ),
        ],
    )

    # =========================================================================
    # 11. techpack/display/msm/msm_smmu.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/msm_smmu.c",
        "/* COS17_R8_W3_MSM_SMMU_FIX */",
        "msm_smmu.c guard NULL client/domain/client_dev, unmap partial sg, bounds-check domain enum, and clean list/fault_handler on probe fail & remove",
        [
            (
                "\tstruct msm_smmu *smmu = to_msm_smmu(mmu);\n"
                "\tstruct msm_smmu_client *client = msm_smmu_to_client(smmu);\n"
                "\tsize_t ret = 0;\n"
                "\n"
                "\tif (sgt && sgt->sgl) {\n"
                "\t\tret = iommu_map_sg(client->domain, iova, sgt->sgl,\n"
                "\t\t\t\tsgt->nents, prot);\n"
                "\t\tWARN_ON((int)ret < 0);\n"
                "\t\tDRM_DEBUG(\"%pad/0x%x/0x%x/\\n\", &sgt->sgl->dma_address,\n"
                "\t\t\t\tsgt->sgl->dma_length, prot);\n"
                "\t\tSDE_EVT32(sgt->sgl->dma_address, sgt->sgl->dma_length, prot);\n"
                "\t}\n"
                "\treturn (ret == len) ? 0 : -EINVAL;\n",
                "\tstruct msm_smmu *smmu = to_msm_smmu(mmu); /* COS17_R8_W3_MSM_SMMU_FIX */\n"
                "\tstruct msm_smmu_client *client = msm_smmu_to_client(smmu);\n"
                "\tsize_t ret = 0;\n"
                "\n"
                "\tif (!client || !client->domain)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (sgt && sgt->sgl) {\n"
                "\t\tret = iommu_map_sg(client->domain, iova, sgt->sgl,\n"
                "\t\t\t\tsgt->nents, prot);\n"
                "\t\tWARN_ON((int)ret < 0);\n"
                "\t\tif (ret && ret != len)\n"
                "\t\t\tiommu_unmap(client->domain, iova, ret);\n"
                "\t\tDRM_DEBUG(\"%pad/0x%x/0x%x/\\n\", &sgt->sgl->dma_address,\n"
                "\t\t\t\tsgt->sgl->dma_length, prot);\n"
                "\t\tSDE_EVT32(sgt->sgl->dma_address, sgt->sgl->dma_length, prot);\n"
                "\t}\n"
                "\treturn (ret == len) ? 0 : -EINVAL;\n",
            ),
            (
                "\tstruct msm_smmu *smmu = to_msm_smmu(mmu);\n"
                "\tstruct msm_smmu_client *client = msm_smmu_to_client(smmu);\n"
                "\n"
                "\tpm_runtime_get_sync(mmu->dev);\n"
                "\tiommu_unmap(client->domain, iova, len);\n",
                "\tstruct msm_smmu *smmu = to_msm_smmu(mmu);\n"
                "\tstruct msm_smmu_client *client = msm_smmu_to_client(smmu);\n"
                "\n"
                "\tif (!client || !client->domain)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tpm_runtime_get_sync(mmu->dev);\n"
                "\tiommu_unmap(client->domain, iova, len);\n",
            ),
            (
                "static void msm_smmu_destroy(struct msm_mmu *mmu)\n"
                "{\n"
                "\tstruct msm_smmu *smmu = to_msm_smmu(mmu);\n"
                "\tstruct platform_device *pdev = to_platform_device(smmu->client_dev);\n"
                "\tstruct iommu_domain *domain = iommu_get_domain_for_dev(smmu->client_dev);\n"
                "\n"
                "\tif (domain)\n"
                "\t\tiommu_set_fault_handler(domain, NULL, NULL);\n"
                "\n"
                "\tif (smmu->client_dev)\n"
                "\t\tplatform_device_unregister(pdev);\n"
                "\tkfree(smmu);\n"
                "}\n",
                "static void msm_smmu_destroy(struct msm_mmu *mmu)\n"
                "{\n"
                "\tstruct msm_smmu *smmu = to_msm_smmu(mmu);\n"
                "\n"
                "\tif (smmu->client_dev) {\n"
                "\t\tstruct platform_device *pdev =\n"
                "\t\t\tto_platform_device(smmu->client_dev);\n"
                "\t\tstruct iommu_domain *domain =\n"
                "\t\t\tiommu_get_domain_for_dev(smmu->client_dev);\n"
                "\n"
                "\t\tif (domain)\n"
                "\t\t\tiommu_set_fault_handler(domain, NULL, NULL);\n"
                "\t\tplatform_device_unregister(pdev);\n"
                "\t}\n"
                "\tkfree(smmu);\n"
                "}\n",
            ),
            (
                "static bool msm_smmu_is_domain_secure(struct msm_mmu *mmu)\n"
                "{\n"
                "\tstruct msm_smmu *smmu = to_msm_smmu(mmu);\n"
                "\tstruct msm_smmu_client *client = msm_smmu_to_client(smmu);\n"
                "\n"
                "\treturn client->secure;\n"
                "}\n",
                "static bool msm_smmu_is_domain_secure(struct msm_mmu *mmu)\n"
                "{\n"
                "\tstruct msm_smmu *smmu = to_msm_smmu(mmu);\n"
                "\tstruct msm_smmu_client *client = msm_smmu_to_client(smmu);\n"
                "\n"
                "\tif (!client)\n"
                "\t\treturn false;\n"
                "\n"
                "\treturn client->secure;\n"
                "}\n",
            ),
            (
                "\tint i;\n"
                "\tconst char *compat = NULL;\n"
                "\n"
                "\tfor (i = 0; i < ARRAY_SIZE(msm_smmu_dt_match); i++) {\n",
                "\tint i;\n"
                "\tconst char *compat = NULL;\n"
                "\n"
                "\tif (domain >= MSM_SMMU_DOMAIN_MAX)\n"
                "\t\treturn ERR_PTR(-EINVAL);\n"
                "\n"
                "\tfor (i = 0; i < ARRAY_SIZE(msm_smmu_dt_match); i++) {\n",
            ),
            (
                "\tif (!client->dev->dma_parms)\n"
                "\t\tclient->dev->dma_parms = devm_kzalloc(client->dev,\n"
                "\t\t\t\tsizeof(*client->dev->dma_parms), GFP_KERNEL);\n"
                "\tdma_set_max_seg_size(client->dev, DMA_BIT_MASK(32));\n"
                "\tdma_set_seg_boundary(client->dev, (unsigned long)DMA_BIT_MASK(64));\n"
                "\n"
                "\tiommu_set_fault_handler(client->domain,\n"
                "\t\t\tmsm_smmu_fault_handler, (void *)client);\n"
                "\n"
                "\tDRM_INFO(\"Created domain %s, secure=%d\\n\",\n"
                "\t\t\tdomain->label, domain->secure);\n"
                "\n"
                "\tplatform_set_drvdata(pdev, client);\n"
                "\n"
                "\tmutex_lock(&smmu_list_lock);\n"
                "\tlist_add(&client->smmu_list, &sde_smmu_list);\n"
                "\tmutex_unlock(&smmu_list_lock);\n"
                "\n"
                "\tret = component_add(&pdev->dev, &msm_smmu_comp_ops);\n"
                "\tif (ret)\n"
                "\t\tpr_err(\"component add failed\\n\");\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int msm_smmu_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct msm_smmu_client *client;\n"
                "\tstruct msm_smmu_client *curr, *next;\n"
                "\n"
                "\tclient = platform_get_drvdata(pdev);\n"
                "\tclient->domain_attached = false;\n"
                "\n"
                "\tmutex_lock(&smmu_list_lock);\n"
                "\tlist_for_each_entry_safe(curr, next, &sde_smmu_list, smmu_list) {\n"
                "\t\tif (curr == client) {\n"
                "\t\t\tlist_del(&client->smmu_list);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&smmu_list_lock);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
                "\tif (!client->dev->dma_parms) {\n"
                "\t\tclient->dev->dma_parms = devm_kzalloc(client->dev,\n"
                "\t\t\t\tsizeof(*client->dev->dma_parms), GFP_KERNEL);\n"
                "\t\tif (!client->dev->dma_parms)\n"
                "\t\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\tdma_set_max_seg_size(client->dev, DMA_BIT_MASK(32));\n"
                "\tdma_set_seg_boundary(client->dev, (unsigned long)DMA_BIT_MASK(64));\n"
                "\n"
                "\tiommu_set_fault_handler(client->domain,\n"
                "\t\t\tmsm_smmu_fault_handler, (void *)client);\n"
                "\n"
                "\tDRM_INFO(\"Created domain %s, secure=%d\\n\",\n"
                "\t\t\tdomain->label, domain->secure);\n"
                "\n"
                "\tplatform_set_drvdata(pdev, client);\n"
                "\n"
                "\tmutex_lock(&smmu_list_lock);\n"
                "\tlist_add(&client->smmu_list, &sde_smmu_list);\n"
                "\tmutex_unlock(&smmu_list_lock);\n"
                "\n"
                "\tret = component_add(&pdev->dev, &msm_smmu_comp_ops);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"component add failed\\n\");\n"
                "\t\tmutex_lock(&smmu_list_lock);\n"
                "\t\tlist_del(&client->smmu_list);\n"
                "\t\tmutex_unlock(&smmu_list_lock);\n"
                "\t\tiommu_set_fault_handler(client->domain, NULL, NULL);\n"
                "\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t}\n"
                "\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int msm_smmu_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct msm_smmu_client *client;\n"
                "\tstruct msm_smmu_client *curr, *next;\n"
                "\n"
                "\tclient = platform_get_drvdata(pdev);\n"
                "\tif (!client)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tcomponent_del(&pdev->dev, &msm_smmu_comp_ops);\n"
                "\tclient->domain_attached = false;\n"
                "\tif (client->domain)\n"
                "\t\tiommu_set_fault_handler(client->domain, NULL, NULL);\n"
                "\n"
                "\tmutex_lock(&smmu_list_lock);\n"
                "\tlist_for_each_entry_safe(curr, next, &sde_smmu_list, smmu_list) {\n"
                "\t\tif (curr == client) {\n"
                "\t\t\tlist_del(&client->smmu_list);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&smmu_list_lock);\n"
                "\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 12. techpack/display/msm/sde_dbg.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_dbg.c",
        "/* COS17_R8_W3_SDE_DBG_FIX */",
        "sde_dbg.c fix NULL reg_dump_addr advance, format-string scnprintf, DSI bus TOCTOU/NULL, deferred dump_secure, init leak, and destroy UAFs",
        [
            (
                "\t*dump_mem = dbg_base->reg_dump_addr;\n"
                "\tdbg_base->reg_dump_addr += len_padded;\n",
                "\tif (in_mem && dbg_base->reg_dump_addr) { /* COS17_R8_W3_SDE_DBG_FIX */\n"
                "\t\t*dump_mem = dbg_base->reg_dump_addr;\n"
                "\t\tdbg_base->reg_dump_addr += len_padded;\n"
                "\t} else {\n"
                "\t\t*dump_mem = NULL;\n"
                "\t}\n",
            ),
            (
                "\t\t\tif (dbg_base->reg_dump_addr) {\n"
                "\t\t\t\tscnprintf(dbg_base->reg_dump_addr, REG_BASE_NAME_LEN,\n"
                "\t\t\t\t\t\tdbg->name);\n"
                "\t\t\t\tdbg_base->reg_dump_addr += REG_BASE_NAME_LEN;\n"
                "\t\t\t\tscnprintf(dbg_base->reg_dump_addr, RANGE_NAME_LEN,\n"
                "\t\t\t\t\t\trange_node->range_name);\n"
                "\t\t\t\tdbg_base->reg_dump_addr += RANGE_NAME_LEN;\n"
                "\t\t\t}\n",
                "\t\t\tif (dbg_base->reg_dump_addr) {\n"
                "\t\t\t\tscnprintf(dbg_base->reg_dump_addr, REG_BASE_NAME_LEN,\n"
                "\t\t\t\t\t\t\"%s\", dbg->name);\n"
                "\t\t\t\tdbg_base->reg_dump_addr += REG_BASE_NAME_LEN;\n"
                "\t\t\t\tscnprintf(dbg_base->reg_dump_addr, RANGE_NAME_LEN,\n"
                "\t\t\t\t\t\t\"%s\", range_node->range_name);\n"
                "\t\t\t\tdbg_base->reg_dump_addr += RANGE_NAME_LEN;\n"
                "\t\t\t}\n",
            ),
            (
                "\t\tif (dbg_base->reg_dump_addr) {\n"
                "\t\t\tscnprintf(dbg_base->reg_dump_addr, REG_BASE_NAME_LEN,\n"
                "\t\t\t\t\tdbg->name);\n"
                "\t\t\tdbg_base->reg_dump_addr += REG_BASE_NAME_LEN;\n"
                "\t\t\tdbg_base->reg_dump_addr += RANGE_NAME_LEN;\n"
                "\t\t}\n",
                "\t\tif (dbg_base->reg_dump_addr) {\n"
                "\t\t\tscnprintf(dbg_base->reg_dump_addr, REG_BASE_NAME_LEN,\n"
                "\t\t\t\t\t\"%s\", dbg->name);\n"
                "\t\t\tdbg_base->reg_dump_addr += REG_BASE_NAME_LEN;\n"
                "\t\t\tdbg_base->reg_dump_addr += RANGE_NAME_LEN;\n"
                "\t\t}\n",
            ),
            (
                "static struct sde_dbg_reg_base *_sde_dump_get_blk_addr(const char *blk_name)\n"
                "{\n"
                "\tstruct sde_dbg_base *dbg_base = &sde_dbg_base;\n"
                "\tstruct sde_dbg_reg_base *blk_base;\n"
                "\n"
                "\tlist_for_each_entry(blk_base, &dbg_base->reg_base_list, reg_base_head)\n",
                "static struct sde_dbg_reg_base *_sde_dump_get_blk_addr(const char *blk_name)\n"
                "{\n"
                "\tstruct sde_dbg_base *dbg_base = &sde_dbg_base;\n"
                "\tstruct sde_dbg_reg_base *blk_base;\n"
                "\n"
                "\tif (!blk_name)\n"
                "\t\treturn NULL;\n"
                "\n"
                "\tlist_for_each_entry(blk_base, &dbg_base->reg_base_list, reg_base_head)\n",
            ),
            (
                "\tin_mem = (bus->cmn.enable_mask & SDE_DBG_DUMP_IN_MEM);\n"
                "\tif (in_mem && (!(*dump_mem))) {\n"
                "\t\t*dump_mem = vzalloc(list_size);\n"
                "\t\tbus->cmn.content_size = list_size / sizeof(u32);\n"
                "\t}\n"
                "\n"
                "#ifdef CONFIG_QCOM_VA_MINIDUMP\n"
                "\tif (sde_mini_dump_add_region(bus->cmn.name, list_size, *dump_mem) < 0)\n"
                "\t\tpr_err(\"minidump add %s failed\\n\", bus->cmn.name);\n"
                "#endif\n"
                "\n"
                "\tdump_addr = *dump_mem;\n"
                "\tSDE_DBG_LOG_DUMP_ADDR(bus->cmn.name, dump_addr, list_size, 0);\n",
                "\tin_mem = (bus->cmn.enable_mask & SDE_DBG_DUMP_IN_MEM);\n"
                "\tif (in_mem && (!(*dump_mem))) {\n"
                "\t\t*dump_mem = vzalloc(list_size);\n"
                "\t\tif (*dump_mem)\n"
                "\t\t\tbus->cmn.content_size = list_size / sizeof(u32);\n"
                "\t}\n"
                "\n"
                "#ifdef CONFIG_QCOM_VA_MINIDUMP\n"
                "\tif (*dump_mem &&\n"
                "\t    sde_mini_dump_add_region(bus->cmn.name, list_size, *dump_mem) < 0)\n"
                "\t\tpr_err(\"minidump add %s failed\\n\", bus->cmn.name);\n"
                "#endif\n"
                "\n"
                "\tdump_addr = *dump_mem;\n"
                "\tSDE_DBG_LOG_DUMP_ADDR(bus->cmn.name, dump_addr, list_size, 0);\n",
            ),
            (
                "\tentries = bus->entries;\n"
                "\tbus_size = bus->cmn.entries_size;\n"
                "\tdump_mem = &bus->cmn.dumped_content;\n"
                "\n"
                "\tif (!dump_mem || !entries || !bus_size || list_empty(&sde_dbg_dsi_list))\n"
                "\t\treturn;\n"
                "\n"
                "\tlist_for_each(list, &sde_dbg_dsi_list)\n"
                "\t\tdsi_count++;\n"
                "\n"
                "\tfor (i = 0; i < bus_size; i++)\n"
                "\t\tlist_size += (entries[i].block_id_max * entries[i].test_id_max);\n"
                "\tlist_size *= sizeof(u32) * DUMP_CLMN_COUNT * dsi_count;\n"
                "\n"
                "\tsnprintf(name, sizeof(name), \"%s-debugbus\", bus->cmn.name);\n"
                "\tSDE_DBG_LOG_MARKER(name, SDE_DBG_LOG_START);\n"
                "\n"
                "\tmutex_lock(&sde_dbg_dsi_mutex);\n"
                "\tin_mem = (bus->cmn.enable_mask & SDE_DBG_DUMP_IN_MEM);\n"
                "\tif (in_mem && (!(*dump_mem))) {\n"
                "\t\t*dump_mem = vzalloc(list_size);\n"
                "\t\tbus->cmn.content_size = list_size / sizeof(u32);\n"
                "\t}\n"
                "\n"
                "#ifdef CONFIG_QCOM_VA_MINIDUMP\n"
                "\tif (sde_mini_dump_add_region(bus->cmn.name, list_size, *dump_mem) < 0)\n"
                "\t\tpr_err(\"minidump add %s failed\\n\", bus->cmn.name);\n"
                "#endif\n",
                "\tif (!bus)\n"
                "\t\treturn;\n"
                "\n"
                "\tentries = bus->entries;\n"
                "\tbus_size = bus->cmn.entries_size;\n"
                "\tdump_mem = &bus->cmn.dumped_content;\n"
                "\n"
                "\tif (!entries || !bus_size)\n"
                "\t\treturn;\n"
                "\n"
                "\tmutex_lock(&sde_dbg_dsi_mutex);\n"
                "\tif (list_empty(&sde_dbg_dsi_list)) {\n"
                "\t\tmutex_unlock(&sde_dbg_dsi_mutex);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tlist_for_each(list, &sde_dbg_dsi_list)\n"
                "\t\tdsi_count++;\n"
                "\n"
                "\tfor (i = 0; i < bus_size; i++)\n"
                "\t\tlist_size += (entries[i].block_id_max * entries[i].test_id_max);\n"
                "\tlist_size *= sizeof(u32) * DUMP_CLMN_COUNT * dsi_count;\n"
                "\n"
                "\tsnprintf(name, sizeof(name), \"%s-debugbus\", bus->cmn.name);\n"
                "\tSDE_DBG_LOG_MARKER(name, SDE_DBG_LOG_START);\n"
                "\n"
                "\tin_mem = (bus->cmn.enable_mask & SDE_DBG_DUMP_IN_MEM);\n"
                "\tif (in_mem && (!(*dump_mem))) {\n"
                "\t\t*dump_mem = vzalloc(list_size);\n"
                "\t\tif (*dump_mem)\n"
                "\t\t\tbus->cmn.content_size = list_size / sizeof(u32);\n"
                "\t}\n"
                "\n"
                "#ifdef CONFIG_QCOM_VA_MINIDUMP\n"
                "\tif (*dump_mem &&\n"
                "\t    sde_mini_dump_add_region(bus->cmn.name, list_size, *dump_mem) < 0)\n"
                "\t\tpr_err(\"minidump add %s failed\\n\", bus->cmn.name);\n"
                "#endif\n",
            ),
            (
                "\t\tsde_dbg_base.dump_all = dump_all;\n"
                "\t\tschedule_work(&sde_dbg_base.dump_work);\n",
                "\t\tsde_dbg_base.dump_all = dump_all;\n"
                "\t\tsde_dbg_base.dump_secure = dump_secure;\n"
                "\t\tschedule_work(&sde_dbg_base.dump_work);\n",
            ),
            (
                "\tsde_dbg_base.evtlog = sde_evtlog_init();\n"
                "\tif (IS_ERR_OR_NULL(sde_dbg_base.evtlog))\n"
                "\t\treturn PTR_ERR(sde_dbg_base.evtlog);\n"
                "\n"
                "\tsde_dbg_base_evtlog = sde_dbg_base.evtlog;\n"
                "\n"
                "\tsde_dbg_base.reglog = sde_reglog_init();\n"
                "\tif (IS_ERR_OR_NULL(sde_dbg_base.reglog))\n"
                "\t\treturn PTR_ERR(sde_dbg_base.reglog);\n",
                "\tsde_dbg_base.evtlog = sde_evtlog_init();\n"
                "\tif (IS_ERR_OR_NULL(sde_dbg_base.evtlog)) {\n"
                "\t\tint rc = sde_dbg_base.evtlog ?\n"
                "\t\t\tPTR_ERR(sde_dbg_base.evtlog) : -ENOMEM;\n"
                "\n"
                "\t\tsde_dbg_base.evtlog = NULL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tsde_dbg_base_evtlog = sde_dbg_base.evtlog;\n"
                "\n"
                "\tsde_dbg_base.reglog = sde_reglog_init();\n"
                "\tif (IS_ERR_OR_NULL(sde_dbg_base.reglog)) {\n"
                "\t\tint rc = sde_dbg_base.reglog ?\n"
                "\t\t\tPTR_ERR(sde_dbg_base.reglog) : -ENOMEM;\n"
                "\n"
                "\t\tsde_dbg_base.reglog = NULL;\n"
                "\t\tsde_dbg_base_evtlog = NULL;\n"
                "\t\tsde_evtlog_destroy(sde_dbg_base.evtlog);\n"
                "\t\tsde_dbg_base.evtlog = NULL;\n"
                "\t\treturn rc;\n"
                "\t}\n",
            ),
            (
                "\tvfree(dbg_base->reg_dump_base);\n"
                "}\n",
                "\tvfree(dbg_base->reg_dump_base);\n"
                "\tdbg_base->reg_dump_base = NULL;\n"
                "\tdbg_base->reg_dump_addr = NULL;\n"
                "}\n",
            ),
            (
                "\tvfree(dbg_base->dbgbus_sde.cmn.dumped_content);\n"
                "\tvfree(dbg_base->dbgbus_vbif_rt.cmn.dumped_content);\n"
                "\tvfree(dbg_base->dbgbus_dsi.cmn.dumped_content);\n"
                "\tvfree(dbg_base->dbgbus_lutdma.cmn.dumped_content);\n"
                "}\n"
                "\n"
                "/**\n"
                " * sde_dbg_destroy - destroy sde debug facilities\n"
                " */\n"
                "void sde_dbg_destroy(void)\n"
                "{\n"
                "\tvfree(sde_dbg_base.regbuf.buf);\n"
                "\tmemset(&sde_dbg_base.regbuf, 0, sizeof(sde_dbg_base.regbuf));\n"
                "\t_sde_dbg_debugfs_destroy();\n"
                "\tsde_dbg_base_evtlog = NULL;\n"
                "\tsde_evtlog_destroy(sde_dbg_base.evtlog);\n"
                "\tsde_dbg_base.evtlog = NULL;\n"
                "\tsde_reglog_destroy(sde_dbg_base.reglog);\n"
                "\tsde_dbg_base.reglog = NULL;\n",
                "\tvfree(dbg_base->dbgbus_sde.cmn.dumped_content);\n"
                "\tdbg_base->dbgbus_sde.cmn.dumped_content = NULL;\n"
                "\tvfree(dbg_base->dbgbus_vbif_rt.cmn.dumped_content);\n"
                "\tdbg_base->dbgbus_vbif_rt.cmn.dumped_content = NULL;\n"
                "\tvfree(dbg_base->dbgbus_dsi.cmn.dumped_content);\n"
                "\tdbg_base->dbgbus_dsi.cmn.dumped_content = NULL;\n"
                "\tvfree(dbg_base->dbgbus_lutdma.cmn.dumped_content);\n"
                "\tdbg_base->dbgbus_lutdma.cmn.dumped_content = NULL;\n"
                "}\n"
                "\n"
                "/**\n"
                " * sde_dbg_destroy - destroy sde debug facilities\n"
                " */\n"
                "void sde_dbg_destroy(void)\n"
                "{\n"
                "\tcancel_work_sync(&sde_dbg_base.dump_work);\n"
                "\tvfree(sde_dbg_base.regbuf.buf);\n"
                "\tmemset(&sde_dbg_base.regbuf, 0, sizeof(sde_dbg_base.regbuf));\n"
                "\t_sde_dbg_debugfs_destroy();\n"
                "\tsde_dbg_base_evtlog = NULL;\n"
                "\tsde_evtlog_destroy(sde_dbg_base.evtlog);\n"
                "\tsde_dbg_base.evtlog = NULL;\n"
                "\tsde_dbg_base_reglog = NULL;\n"
                "\tsde_reglog_destroy(sde_dbg_base.reglog);\n"
                "\tsde_dbg_base.reglog = NULL;\n",
            ),
            (
                "void sde_dbg_reg_unregister_cb(const char *name, void (*cb)(void *), void *ptr)\n"
                "{\n"
                "\tstruct sde_dbg_base *dbg_base = &sde_dbg_base;\n"
                "\tstruct sde_dbg_reg_base *reg_base;\n"
                "\n"
                "\tif (!dbg_base)\n"
                "\t\treturn;\n",
                "void sde_dbg_reg_unregister_cb(const char *name, void (*cb)(void *), void *ptr)\n"
                "{\n"
                "\tstruct sde_dbg_base *dbg_base = &sde_dbg_base;\n"
                "\tstruct sde_dbg_reg_base *reg_base;\n"
                "\n"
                "\tif (!dbg_base || !name)\n"
                "\t\treturn;\n",
            ),
        ],
    )

    # =========================================================================
    # 13. techpack/display/msm/sde_dsc_helper.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_dsc_helper.c",
        "/* COS17_R8_W3_SDE_DSC_HELPER_FIX */",
        "sde_dsc_helper.c guard div-by-zero, ratio_idx bounds, bpc shift, NULL pps inputs, and uninitialized pps88 byte",
        [
            (
                "\tint i, ratio_idx;\n"
                "\n"
                "\tdsc->rc_model_size = 8192;\n",
                "\tint i, ratio_idx;\n"
                "\n"
                "\tif (!dsc || !dsc->slice_width || dsc->slice_height <= 1) /* COS17_R8_W3_SDE_DSC_HELPER_FIX */\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdsc->rc_model_size = 8192;\n",
            ),
            (
                "\tratio_idx = _get_rc_table_index(dsc, scr_ver);\n"
                "\tif (ratio_idx == -EINVAL)\n"
                "\t\treturn ratio_idx;\n",
                "\tratio_idx = _get_rc_table_index(dsc, scr_ver);\n"
                "\tif (ratio_idx < 0 || ratio_idx >= DSC_RATIO_TYPE_MAX)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\tfinal_scale = 8 * dsc->rc_model_size /\n"
                "\t\t(dsc->rc_model_size - final_value);\n"
                "\n"
                "\tdsc->final_offset = final_value;\n"
                "\n"
                "\tdata = (final_scale - 9) * (dsc->nfl_bpg_offset +\n"
                "\t\tdsc->slice_bpg_offset);\n"
                "\tdsc->scale_increment_interval = (2048 * dsc->final_offset) / data;\n"
                "\n"
                "\tdsc->scale_decrement_interval = groups_per_line /\n"
                "\t\t(dsc->initial_scale_value - 8);\n",
                "\tif (dsc->rc_model_size <= final_value)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tfinal_scale = 8 * dsc->rc_model_size /\n"
                "\t\t(dsc->rc_model_size - final_value);\n"
                "\n"
                "\tdsc->final_offset = final_value;\n"
                "\n"
                "\tdata = (final_scale - 9) * (dsc->nfl_bpg_offset +\n"
                "\t\tdsc->slice_bpg_offset);\n"
                "\tif (data > 0)\n"
                "\t\tdsc->scale_increment_interval =\n"
                "\t\t\t(2048 * dsc->final_offset) / data;\n"
                "\telse\n"
                "\t\tdsc->scale_increment_interval = 0;\n"
                "\n"
                "\tif (dsc->initial_scale_value > 8)\n"
                "\t\tdsc->scale_decrement_interval = groups_per_line /\n"
                "\t\t\t(dsc->initial_scale_value - 8);\n"
                "\telse\n"
                "\t\tdsc->scale_decrement_interval = 4095;\n",
            ),
            (
                "\tdsc_info->det_thresh_flatness =\n"
                "\t\t2 << (dsc_info->config.bits_per_component - 8);\n"
                "\n"
                "\tslice_per_pkt = dsc_info->slice_per_pkt;\n"
                "\tslice_per_intf = DIV_ROUND_UP(intf_width,\n"
                "\t\t\tdsc_info->config.slice_width);\n"
                "\n"
                "\t/*\n"
                "\t * If slice_per_pkt is greater than slice_per_intf then default to 1.\n"
                "\t * This can happen during partial update.\n"
                "\t */\n"
                "\tif (slice_per_pkt > slice_per_intf)\n"
                "\t\tslice_per_pkt = 1;\n",
                "\tif (dsc_info->config.bits_per_component < 8)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdsc_info->det_thresh_flatness =\n"
                "\t\t2 << (dsc_info->config.bits_per_component - 8);\n"
                "\n"
                "\tslice_per_pkt = dsc_info->slice_per_pkt;\n"
                "\tslice_per_intf = DIV_ROUND_UP(intf_width,\n"
                "\t\t\tdsc_info->config.slice_width);\n"
                "\n"
                "\t/*\n"
                "\t * If slice_per_pkt is greater than slice_per_intf then default to 1.\n"
                "\t * This can happen during partial update.\n"
                "\t */\n"
                "\tif (slice_per_pkt <= 0 || slice_per_pkt > slice_per_intf)\n"
                "\t\tslice_per_pkt = 1;\n",
            ),
            (
                "int sde_dsc_create_pps_buf_cmd(struct msm_display_dsc_info *dsc_info,\n"
                "\t\tchar *buf, int pps_id, u32 len)\n"
                "{\n"
                "\tstruct drm_dsc_config *dsc = &dsc_info->config;\n"
                "\tchar *bp = buf;\n"
                "\tchar data;\n"
                "\tu32 i, bpp;\n"
                "\n"
                "\tif (len < SDE_DSC_PPS_SIZE)\n"
                "\t\treturn -EINVAL;\n",
                "int sde_dsc_create_pps_buf_cmd(struct msm_display_dsc_info *dsc_info,\n"
                "\t\tchar *buf, int pps_id, u32 len)\n"
                "{\n"
                "\tstruct drm_dsc_config *dsc;\n"
                "\tchar *bp = buf;\n"
                "\tchar data;\n"
                "\tu32 i, bpp;\n"
                "\n"
                "\tif (!dsc_info || !buf || len < SDE_DSC_PPS_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tdsc = &dsc_info->config;\n",
            ),
            (
                "\tif (dsc->dsc_version_minor == 0x2) {\n"
                "\t\tif (dsc->native_422)\n"
                "\t\t\tdata = BIT(0);\n"
                "\t\telse if (dsc->native_420)\n"
                "\t\t\tdata = BIT(1);\n"
                "\t\t*bp++ = data;\t\t\t\t/* pps88 */\n",
                "\tif (dsc->dsc_version_minor == 0x2) {\n"
                "\t\tdata = 0;\n"
                "\t\tif (dsc->native_422)\n"
                "\t\t\tdata = BIT(0);\n"
                "\t\telse if (dsc->native_420)\n"
                "\t\t\tdata = BIT(1);\n"
                "\t\t*bp++ = data;\t\t\t\t/* pps88 */\n",
            ),
        ],
    )

    # =========================================================================
    # 14. techpack/display/msm/sde_edid_parser.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_edid_parser.c",
        "/* COS17_R8_W3_SDE_EDID_PARSER_FIX */",
        "sde_edid_parser.c fix CEA OOB reads, Y420 DC_48 typo, ADB infinite loop, short HDR/colorimetry/ext-tag OOB, and NULL guards",
        [
            (
                "\tif ((dbc_offset == 0) || (dbc_offset == 4)) {\n"
                "\t\tSDE_EDID_DEBUG(\"EDID: no DTD or non-DTD data present\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\twhile (offset < dbc_offset) {\n"
                "\t\tu8 block_len = in_buf[offset] & 0x1F;\n"
                "\n"
                "\t\tif ((offset + block_len <= dbc_offset) &&\n"
                "\t\t    (in_buf[offset] >> 5) == type) {\n",
                "\tif ((dbc_offset <= DBC_START_OFFSET) ||\n"
                "\t    (dbc_offset >= EDID_LENGTH)) { /* COS17_R8_W3_SDE_EDID_PARSER_FIX */\n"
                "\t\tSDE_EDID_DEBUG(\"EDID: no DTD or non-DTD data present\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\n"
                "\twhile (offset < dbc_offset) {\n"
                "\t\tu8 block_len = in_buf[offset] & 0x1F;\n"
                "\n"
                "\t\tif ((offset + 1 + block_len <= dbc_offset) &&\n"
                "\t\t    (in_buf[offset] >> 5) == type) {\n",
            ),
            (
                "\t\t\tif (hdmi[7] & DRM_EDID_YCBCR420_DC_48) {\n"
                "\t\t\t\thdmi_dc_yuv_modes |= DRM_EDID_YCBCR420_DC_36;\n"
                "\t\t\t\tSDE_EDID_DEBUG(\"Y420 48-bit supported\\n\");\n"
                "\t\t\t}\n",
                "\t\t\tif (hdmi[7] & DRM_EDID_YCBCR420_DC_48) {\n"
                "\t\t\t\thdmi_dc_yuv_modes |= DRM_EDID_YCBCR420_DC_48;\n"
                "\t\t\t\tSDE_EDID_DEBUG(\"Y420 48-bit supported\\n\");\n"
                "\t\t\t}\n",
            ),
            (
                "\t\tif ((adb == NULL) || (len > MAX_AUDIO_DATA_BLOCK_SIZE ||\n"
                "\t\t\tadb_max >= MAX_NUMBER_ADB)) {\n"
                "\t\t\tif (!edid_ctrl->adb_size) {\n"
                "\t\t\t\tSDE_DEBUG(\"No/Invalid Audio Data Block\\n\");\n"
                "\t\t\t\treturn;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
                "\t\tif (!adb || adb_max >= MAX_NUMBER_ADB) {\n"
                "\t\t\tif (!edid_ctrl->adb_size) {\n"
                "\t\t\t\tSDE_DEBUG(\"No/Invalid Audio Data Block\\n\");\n"
                "\t\t\t\treturn;\n"
                "\t\t\t}\n"
                "\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\n"
                "\t\tif (len > MAX_AUDIO_DATA_BLOCK_SIZE ||\n"
                "\t\t    edid_ctrl->adb_size + len >\n"
                "\t\t    sizeof(edid_ctrl->audio_data_block)) {\n"
                "\t\t\toffset = (adb - cea) + 1 + len;\n"
                "\t\t\tcontinue;\n"
                "\t\t}\n",
            ),
            (
                "\tif (!db)\n"
                "\t\treturn;\n"
                "\n"
                "\tlen = db[0] & 0x1f;\n"
                "\t/* Byte 3: Electro-Optical Transfer Functions */\n",
                "\tif (!db)\n"
                "\t\treturn;\n"
                "\n"
                "\tlen = db[0] & 0x1f;\n"
                "\tif (len < NO_LUMINANCE_DATA)\n"
                "\t\treturn;\n"
                "\t/* Byte 3: Electro-Optical Transfer Functions */\n",
            ),
            (
                "\tif (!db) {\n"
                "\t\tDRM_ERROR(\"invalid db\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* Byte 3 Bit 0: xvYCC_601 */\n",
                "\tif (!db || sde_cea_db_payload_len(db) < 3) {\n"
                "\t\tDRM_ERROR(\"invalid db\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\t/* Byte 3 Bit 0: xvYCC_601 */\n",
            ),
            (
                "\t\t\tif (sde_cea_db_tag(db) == USE_EXTENDED_TAG) {\n",
                "\t\t\tif (sde_cea_db_tag(db) == USE_EXTENDED_TAG &&\n"
                "\t\t\t    sde_cea_db_payload_len(db) >= 1) {\n",
            ),
            (
                "void sde_free_edid(void **input)\n"
                "{\n"
                "\tstruct sde_edid_ctrl *edid_ctrl = (struct sde_edid_ctrl *)(*input);\n"
                "\n"
                "\tSDE_EDID_DEBUG(\"%s +\", __func__);\n"
                "\tkfree(edid_ctrl->edid);\n"
                "\tedid_ctrl->edid = NULL;\n"
                "}\n"
                "\n"
                "void sde_edid_deinit(void **input)\n"
                "{\n"
                "\tstruct sde_edid_ctrl *edid_ctrl = (struct sde_edid_ctrl *)(*input);\n"
                "\n"
                "\tSDE_EDID_DEBUG(\"%s +\", __func__);\n"
                "\tsde_free_edid((void *)&edid_ctrl);\n"
                "\tkfree(edid_ctrl);\n"
                "\tSDE_EDID_DEBUG(\"%s -\", __func__);\n"
                "}\n"
                "\n"
                "int _sde_edid_update_modes(struct drm_connector *connector,\n"
                "\tvoid *input)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct sde_edid_ctrl *edid_ctrl = (struct sde_edid_ctrl *)(input);\n"
                "\n"
                "\tSDE_EDID_DEBUG(\"%s +\", __func__);\n"
                "\tif (edid_ctrl->edid) {\n",
                "void sde_free_edid(void **input)\n"
                "{\n"
                "\tstruct sde_edid_ctrl *edid_ctrl;\n"
                "\n"
                "\tif (!input || !(*input))\n"
                "\t\treturn;\n"
                "\n"
                "\tedid_ctrl = (struct sde_edid_ctrl *)(*input);\n"
                "\tSDE_EDID_DEBUG(\"%s +\", __func__);\n"
                "\tkfree(edid_ctrl->edid);\n"
                "\tedid_ctrl->edid = NULL;\n"
                "}\n"
                "\n"
                "void sde_edid_deinit(void **input)\n"
                "{\n"
                "\tstruct sde_edid_ctrl *edid_ctrl;\n"
                "\n"
                "\tif (!input || !(*input))\n"
                "\t\treturn;\n"
                "\n"
                "\tedid_ctrl = (struct sde_edid_ctrl *)(*input);\n"
                "\tSDE_EDID_DEBUG(\"%s +\", __func__);\n"
                "\tsde_free_edid((void *)&edid_ctrl);\n"
                "\tkfree(edid_ctrl);\n"
                "\t*input = NULL;\n"
                "\tSDE_EDID_DEBUG(\"%s -\", __func__);\n"
                "}\n"
                "\n"
                "int _sde_edid_update_modes(struct drm_connector *connector,\n"
                "\tvoid *input)\n"
                "{\n"
                "\tint rc = 0;\n"
                "\tstruct sde_edid_ctrl *edid_ctrl = (struct sde_edid_ctrl *)(input);\n"
                "\n"
                "\tif (!connector || !edid_ctrl)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tSDE_EDID_DEBUG(\"%s +\", __func__);\n"
                "\tif (edid_ctrl->edid) {\n",
            ),
            (
                "bool sde_detect_hdmi_monitor(void *input)\n"
                "{\n"
                "\tstruct sde_edid_ctrl *edid_ctrl = (struct sde_edid_ctrl *)(input);\n"
                "\n"
                "\treturn drm_detect_hdmi_monitor(edid_ctrl->edid);\n"
                "}\n",
                "bool sde_detect_hdmi_monitor(void *input)\n"
                "{\n"
                "\tstruct sde_edid_ctrl *edid_ctrl = (struct sde_edid_ctrl *)(input);\n"
                "\n"
                "\tif (!edid_ctrl || !edid_ctrl->edid)\n"
                "\t\treturn false;\n"
                "\n"
                "\treturn drm_detect_hdmi_monitor(edid_ctrl->edid);\n"
                "}\n",
            ),
            (
                "void sde_get_edid(struct drm_connector *connector,\n"
                "\t\t\t\t  struct i2c_adapter *adapter, void **input)\n"
                "{\n"
                "\tstruct sde_edid_ctrl *edid_ctrl = (struct sde_edid_ctrl *)(*input);\n"
                "\n"
                "\tedid_ctrl->edid = drm_get_edid(connector, adapter);\n",
                "void sde_get_edid(struct drm_connector *connector,\n"
                "\t\t\t\t  struct i2c_adapter *adapter, void **input)\n"
                "{\n"
                "\tstruct sde_edid_ctrl *edid_ctrl;\n"
                "\n"
                "\tif (!connector || !adapter || !input || !(*input))\n"
                "\t\treturn;\n"
                "\n"
                "\tedid_ctrl = (struct sde_edid_ctrl *)(*input);\n"
                "\tedid_ctrl->edid = drm_get_edid(connector, adapter);\n",
            ),
        ],
    )

    # =========================================================================
    # 15. techpack/display/msm/sde_hdcp_1x.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_hdcp_1x.c",
        "/* COS17_R8_W3_SDE_HDCP_1X_FIX */",
        "sde_hdcp_1x.c fix revision NULL deref, KSV FIFO OOB/underflow, jiffies wrap timeout, bool -EINVAL, deinit work UAF, and abort/get NULL guards",
        [
            (
                "\tint rc;\n"
                "\tunsigned char revision = *hdcp->init_data.revision;\n",
                "\tint rc;\n"
                "\tunsigned char revision;\n"
                "\n"
                "\tif (!hdcp->init_data.revision) /* COS17_R8_W3_SDE_HDCP_1X_FIX */\n"
                "\t\treturn;\n"
                "\trevision = *hdcp->init_data.revision;\n",
            ),
            (
                "\t/* each KSV is 5 bytes long */\n"
                "\tksv_bytes = 5 * hdcp->current_tp.dev_count;\n"
                "\thdcp->sink_addr.ksv_fifo.len = ksv_bytes;\n",
                "\t/* each KSV is 5 bytes long */\n"
                "\tksv_bytes = 5 * hdcp->current_tp.dev_count;\n"
                "\tif (ksv_bytes > sizeof(hdcp->current_tp.ksv_list))\n"
                "\t\treturn -EINVAL;\n"
                "\thdcp->sink_addr.ksv_fifo.len = ksv_bytes;\n",
            ),
            (
                "\tif (!sde_hdcp_1x_state(HDCP_STATE_AUTHENTICATING)) {\n"
                "\t\tpr_err(\"invalid state\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* reset SHA Controller */\n",
                "\tif (!sde_hdcp_1x_state(HDCP_STATE_AUTHENTICATING)) {\n"
                "\t\tpr_err(\"invalid state\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tif (!ksv_bytes || ksv_bytes > sizeof(hdcp->current_tp.ksv_list))\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\t/* reset SHA Controller */\n",
            ),
            (
                "\t} else {\n"
                "\t\tu8 cp_buf = 0;\n"
                "\t\tstruct sde_hdcp_sink_addr *sink =\n"
                "\t\t\t&hdcp->sink_addr.cp_irq_status;\n"
                "\n"
                "\t\ttimeout = jiffies_to_msecs(jiffies);\n"
                "\n"
                "\t\twhile (1) {\n"
                "\t\t\trc = sde_hdcp_1x_read(hdcp, sink, &cp_buf, false);\n"
                "\t\t\tif (rc)\n"
                "\t\t\t\tgoto error;\n"
                "\n"
                "\t\t\tif (cp_buf & BIT(0))\n"
                "\t\t\t\tbreak;\n"
                "\n"
                "\t\t\t/* max timeout of 5 sec as per hdcp 1.x spec */\n"
                "\t\t\tif (abs(timeout - jiffies_to_msecs(jiffies)) > 5000) {\n"
                "\t\t\t\ttimeout = 0;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n",
                "\t} else {\n"
                "\t\tu8 cp_buf = 0;\n"
                "\t\tstruct sde_hdcp_sink_addr *sink =\n"
                "\t\t\t&hdcp->sink_addr.cp_irq_status;\n"
                "\t\tunsigned long expire = jiffies + msecs_to_jiffies(5000);\n"
                "\n"
                "\t\ttimeout = 1;\n"
                "\n"
                "\t\twhile (1) {\n"
                "\t\t\trc = sde_hdcp_1x_read(hdcp, sink, &cp_buf, false);\n"
                "\t\t\tif (rc)\n"
                "\t\t\t\tgoto error;\n"
                "\n"
                "\t\t\tif (cp_buf & BIT(0))\n"
                "\t\t\t\tbreak;\n"
                "\n"
                "\t\t\t/* max timeout of 5 sec as per hdcp 1.x spec */\n"
                "\t\t\tif (time_after(jiffies, expire)) {\n"
                "\t\t\t\ttimeout = 0;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n",
            ),
            (
                "\tif (!hdcp) {\n"
                "\t\tpr_err(\"invalid input\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tfeature_supported = hdcp1_feature_supported(hdcp->hdcp1_handle);\n",
                "\tif (!hdcp) {\n"
                "\t\tpr_err(\"invalid input\\n\");\n"
                "\t\treturn false;\n"
                "\t}\n"
                "\n"
                "\tfeature_supported = hdcp1_feature_supported(hdcp->hdcp1_handle);\n",
            ),
            (
                "\tif (hdcp->workq)\n"
                "\t\tdestroy_workqueue(hdcp->workq);\n",
                "\tcancel_delayed_work_sync(&hdcp->hdcp_auth_work);\n"
                "\tif (hdcp->workq)\n"
                "\t\tdestroy_workqueue(hdcp->workq);\n",
            ),
            (
                "static void sde_hdcp_1x_abort(void *data, bool abort)\n"
                "{\n"
                "\tstruct sde_hdcp_1x *hdcp = data;\n"
                "\n"
                "\tatomic_set(&hdcp->abort, abort);\n",
                "static void sde_hdcp_1x_abort(void *data, bool abort)\n"
                "{\n"
                "\tstruct sde_hdcp_1x *hdcp = data;\n"
                "\n"
                "\tif (!hdcp)\n"
                "\t\treturn;\n"
                "\n"
                "\tatomic_set(&hdcp->abort, abort);\n",
            ),
            (
                "struct sde_hdcp_ops *sde_hdcp_1x_get(void *input)\n"
                "{\n"
                "\treturn ((struct sde_hdcp_1x *)input)->ops;\n"
                "}\n",
                "struct sde_hdcp_ops *sde_hdcp_1x_get(void *input)\n"
                "{\n"
                "\tif (!input)\n"
                "\t\treturn NULL;\n"
                "\treturn ((struct sde_hdcp_1x *)input)->ops;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 16. techpack/display/msm/sde_hdcp_2x.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_hdcp_2x.c",
        "/* COS17_R8_W3_SDE_HDCP_2X_FIX */",
        "sde_hdcp_2x.c guard NULL response/request buffers, client/streams pointers, and clean stream_handles/mutex in deregister",
        [
            (
                "\t/* ignore the first byte as it contains the message id */\n"
                "\tcdata.buf = hdcp->app_data.response.data + 1;\n",
                "\tif (!hdcp->app_data.response.data) /* COS17_R8_W3_SDE_HDCP_2X_FIX */\n"
                "\t\treturn;\n"
                "\n"
                "\t/* ignore the first byte as it contains the message id */\n"
                "\tcdata.buf = hdcp->app_data.response.data + 1;\n",
            ),
            (
                "static bool sde_hdcp_2x_client_feature_supported(void *data)\n"
                "{\n"
                "\tstruct sde_hdcp_2x_ctrl *hdcp = data;\n"
                "\n"
                "\twhile (atomic_read(&hdcp->enable_pending))\n",
                "static bool sde_hdcp_2x_client_feature_supported(void *data)\n"
                "{\n"
                "\tstruct sde_hdcp_2x_ctrl *hdcp = data;\n"
                "\n"
                "\tif (!hdcp)\n"
                "\t\treturn false;\n"
                "\n"
                "\twhile (atomic_read(&hdcp->enable_pending))\n",
            ),
            (
                "\tif (hdcp->repeater_flag) {\n"
                "\t\tpr_debug(\"invalid state, not receiver\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\thdcp->app_data.response.data[0] = SKE_SEND_TYPE_ID;\n",
                "\tif (hdcp->repeater_flag) {\n"
                "\t\tpr_debug(\"invalid state, not receiver\\n\");\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tif (!hdcp->app_data.response.data)\n"
                "\t\treturn;\n"
                "\n"
                "\thdcp->app_data.response.data[0] = SKE_SEND_TYPE_ID;\n",
            ),
            (
                "\tif (!hdcp->authenticated &&\n"
                "\t\t\thdcp->app_data.response.data[0] != REP_SEND_ACK) {\n",
                "\tif (!hdcp->authenticated &&\n"
                "\t\t\t(!hdcp->app_data.response.data ||\n"
                "\t\t\thdcp->app_data.response.data[0] != REP_SEND_ACK)) {\n",
            ),
            (
                "\tSDE_EVT32_EXTERNAL(hdcp->app_data.response.data[0]);\n"
                "\tswitch (hdcp->app_data.response.data[0]) {\n",
                "\tif (!hdcp->app_data.response.data || !hdcp->app_data.request.data)\n"
                "\t\tgoto exit;\n"
                "\n"
                "\tSDE_EVT32_EXTERNAL(hdcp->app_data.response.data[0]);\n"
                "\tswitch (hdcp->app_data.response.data[0]) {\n",
            ),
            (
                "\tif (rc) {\n"
                "\t\tsde_hdcp_2x_clean(hdcp);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"message received from TZ: %s\\n\",\n"
                "\t\t sde_hdcp_2x_message_name(hdcp->app_data.response.data[0]));\n",
                "\tif (rc || !hdcp->app_data.response.data) {\n"
                "\t\tsde_hdcp_2x_clean(hdcp);\n"
                "\t\treturn;\n"
                "\t}\n"
                "\n"
                "\tpr_debug(\"message received from TZ: %s\\n\",\n"
                "\t\t sde_hdcp_2x_message_name(hdcp->app_data.response.data[0]));\n",
            ),
            (
                "\tif (rc)\n"
                "\t\tgoto error;\n"
                "\n"
                "\tmessage_id = (int)hdcp->app_data.response.data[0];\n",
                "\tif (rc || !hdcp->app_data.response.data)\n"
                "\t\tgoto error;\n"
                "\n"
                "\tmessage_id = (int)hdcp->app_data.response.data[0];\n",
            ),
            (
                "\tif (request_length == 0) {\n"
                "\t\tpr_err(\"invalid message length\\n\");\n"
                "\t\tgoto exit;\n"
                "\t}\n",
                "\tif (!msg || request_length == 0) {\n"
                "\t\tpr_err(\"invalid message length\\n\");\n"
                "\t\tgoto exit;\n"
                "\t}\n",
            ),
            (
                "\tif (hdcp->app_data.response.length == 0)\n"
                "\t\tout_msg = INVALID_MESSAGE;\n"
                "\telse\n"
                "\t\tout_msg = (u32)hdcp->app_data.response.data[0];\n",
                "\tif (hdcp->app_data.response.length == 0 ||\n"
                "\t    !hdcp->app_data.response.data)\n"
                "\t\tout_msg = INVALID_MESSAGE;\n"
                "\telse\n"
                "\t\tout_msg = (u32)hdcp->app_data.response.data[0];\n",
            ),
            (
                "\tif (!atomic_read(&hdcp->hdcp_off)) {\n"
                "\t\tcdata.cmd = HDCP_TRANSPORT_CMD_SEND_MESSAGE;\n"
                "\t\tcdata.buf = hdcp->app_data.response.data + 1;\n"
                "\t\tcdata.buf_len = hdcp->app_data.response.length;\n"
                "\t\tcdata.transaction_delay = hdcp->app_data.timeout;\n"
                "\t}\n",
                "\tif (!atomic_read(&hdcp->hdcp_off) &&\n"
                "\t    hdcp->app_data.response.data) {\n"
                "\t\tcdata.cmd = HDCP_TRANSPORT_CMD_SEND_MESSAGE;\n"
                "\t\tcdata.buf = hdcp->app_data.response.data + 1;\n"
                "\t\tcdata.buf_len = hdcp->app_data.response.length;\n"
                "\t\tcdata.transaction_delay = hdcp->app_data.timeout;\n"
                "\t}\n",
            ),
            (
                "\tstruct sde_hdcp_stream *stream_entry;\n"
                "\tbool changed = false;\n"
                "\n"
                "\tmutex_lock(&hdcp->stream_lock);\n"
                "\tfor (i = 0 ; i < num_streams; i++) {\n",
                "\tstruct sde_hdcp_stream *stream_entry;\n"
                "\tbool changed = false;\n"
                "\n"
                "\tif (!streams || !num_streams)\n"
                "\t\treturn false;\n"
                "\n"
                "\tmutex_lock(&hdcp->stream_lock);\n"
                "\tfor (i = 0 ; i < num_streams; i++) {\n",
            ),
            (
                "\tstruct sde_hdcp_stream *stream;\n"
                "\tbool changed = false;\n"
                "\n"
                "\tmutex_lock(&hdcp->stream_lock);\n"
                "\tfor (i = 0 ; i < num_streams; i++) {\n",
                "\tstruct sde_hdcp_stream *stream;\n"
                "\tbool changed = false;\n"
                "\n"
                "\tif (!streams || !num_streams)\n"
                "\t\treturn false;\n"
                "\n"
                "\tmutex_lock(&hdcp->stream_lock);\n"
                "\tfor (i = 0 ; i < num_streams; i++) {\n",
            ),
            (
                "void sde_hdcp_2x_deregister(void *data)\n"
                "{\n"
                "\tstruct sde_hdcp_2x_ctrl *hdcp = data;\n"
                "\n"
                "\tif (!hdcp)\n"
                "\t\treturn;\n"
                "\n"
                "\tkthread_stop(hdcp->thread);\n"
                "\tsde_hdcp_2x_disable(data);\n"
                "\tkzfree(hdcp);\n"
                "}\n",
                "void sde_hdcp_2x_deregister(void *data)\n"
                "{\n"
                "\tstruct sde_hdcp_2x_ctrl *hdcp = data;\n"
                "\tstruct sde_hdcp_stream *stream_entry, *tmp;\n"
                "\n"
                "\tif (!hdcp)\n"
                "\t\treturn;\n"
                "\n"
                "\tif (hdcp->thread)\n"
                "\t\tkthread_stop(hdcp->thread);\n"
                "\n"
                "\tmutex_lock(&hdcp->stream_lock);\n"
                "\tlist_for_each_entry_safe(stream_entry, tmp,\n"
                "\t\t\t&hdcp->stream_handles, list) {\n"
                "\t\tlist_del(&stream_entry->list);\n"
                "\t\tif (hdcp->hdcp2_ctx && stream_entry->stream_handle)\n"
                "\t\t\thdcp2_close_stream(hdcp->hdcp2_ctx,\n"
                "\t\t\t\tstream_entry->stream_handle);\n"
                "\t\tkzfree(stream_entry);\n"
                "\t}\n"
                "\thdcp->stream_count = 0;\n"
                "\tmutex_unlock(&hdcp->stream_lock);\n"
                "\n"
                "\tsde_hdcp_2x_disable(data);\n"
                "\tmutex_destroy(&hdcp->stream_lock);\n"
                "\tkzfree(hdcp);\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 17. techpack/display/msm/sde_io_util.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_io_util.c",
        "/* COS17_R8_W3_SDE_IO_UTIL_FIX */",
        "sde_io_util.c fix MMIO 4B OOB, io_mem uninit string/NULL, vreg NULL/HW-GDSC unwind, clk ERR_PTR, and i2c NULL/partial read",
        [
            (
                "\tif (offset > io->len) {\n"
                "\t\tDEV_ERR(\"%pS->%s: offset out of range\\n\",\n"
                "\t\t\t__builtin_return_address(0), __func__);\n"
                "\t\treturn;\n"
                "\t}\n",
                "\tif (io->len < sizeof(u32) ||\n"
                "\t    offset > io->len - sizeof(u32)) { /* COS17_R8_W3_SDE_IO_UTIL_FIX */\n"
                "\t\tDEV_ERR(\"%pS->%s: offset out of range\\n\",\n"
                "\t\t\t__builtin_return_address(0), __func__);\n"
                "\t\treturn;\n"
                "\t}\n",
            ),
            (
                "\tif (offset > io->len) {\n"
                "\t\tDEV_ERR(\"%pS->%s: offset out of range\\n\",\n"
                "\t\t\t__builtin_return_address(0), __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tif (io->len < sizeof(u32) || offset > io->len - sizeof(u32)) {\n"
                "\t\tDEV_ERR(\"%pS->%s: offset out of range\\n\",\n"
                "\t\t\t__builtin_return_address(0), __func__);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tINIT_LIST_HEAD(&temp_head);\n"
                "\n"
                "\tres = kzalloc(sizeof(struct resource), GFP_KERNEL);\n",
                "\tif (!pdev || !mem_list)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tINIT_LIST_HEAD(&temp_head);\n"
                "\n"
                "\tres = kzalloc(sizeof(struct resource), GFP_KERNEL);\n",
            ),
            (
                "\tconst char *reg_name, *exclude_reg_name;\n"
                "\tint i, j, rc = 0;\n"
                "\tint num_entry, num_exclude_entry;\n"
                "\n"
                "\tINIT_LIST_HEAD(&temp_head);\n",
                "\tconst char *reg_name = NULL, *exclude_reg_name = NULL;\n"
                "\tint i, j, rc = 0;\n"
                "\tint num_entry, num_exclude_entry;\n"
                "\n"
                "\tif (!pdev || !mem_list)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tINIT_LIST_HEAD(&temp_head);\n",
            ),
            (
                "\t\tof_property_read_string_index(pdev->dev.of_node,\n"
                "\t\t\t\t\"reg-names\", i,\t&reg_name);\n"
                "\n"
                "\t\tfor (j = 0; j < num_exclude_entry; j++) {\n"
                "\t\t\tof_property_read_string_index(pdev->dev.of_node,\n"
                "\t\t\t\t\"qcom,sde-vm-exclude-reg-names\", j,\n"
                "\t\t\t\t&exclude_reg_name);\n"
                "\n"
                "\t\t\tif (!strcmp(reg_name, exclude_reg_name)) {\n"
                "\t\t\t\texclude = true;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n",
                "\t\tif (of_property_read_string_index(pdev->dev.of_node,\n"
                "\t\t\t\t\"reg-names\", i, &reg_name))\n"
                "\t\t\tcontinue;\n"
                "\n"
                "\t\tfor (j = 0; j < num_exclude_entry; j++) {\n"
                "\t\t\tif (of_property_read_string_index(pdev->dev.of_node,\n"
                "\t\t\t\t\"qcom,sde-vm-exclude-reg-names\", j,\n"
                "\t\t\t\t&exclude_reg_name))\n"
                "\t\t\t\tcontinue;\n"
                "\n"
                "\t\t\tif (!strcmp(reg_name, exclude_reg_name)) {\n"
                "\t\t\t\texclude = true;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n",
            ),
            (
                "\tif (enable) {\n"
                "\t\tfor (i = 0; i < num_vreg; i++) {\n"
                "\t\t\trc = PTR_RET(in_vreg[i].vreg);\n"
                "\t\t\tif (rc) {\n"
                "\t\t\t\tDEV_ERR(\"%pS->%s: %s regulator error. rc=%d\\n\",\n"
                "\t\t\t\t\t__builtin_return_address(0), __func__,\n"
                "\t\t\t\t\tin_vreg[i].vreg_name, rc);\n"
                "\t\t\t\tgoto vreg_set_opt_mode_fail;\n"
                "\t\t\t}\n",
                "\tif (!in_vreg || num_vreg <= 0)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tif (enable) {\n"
                "\t\tfor (i = 0; i < num_vreg; i++) {\n"
                "\t\t\tif (IS_ERR_OR_NULL(in_vreg[i].vreg)) {\n"
                "\t\t\t\trc = in_vreg[i].vreg ?\n"
                "\t\t\t\t\tPTR_ERR(in_vreg[i].vreg) : -EINVAL;\n"
                "\t\t\t\tDEV_ERR(\"%pS->%s: %s regulator error. rc=%d\\n\",\n"
                "\t\t\t\t\t__builtin_return_address(0), __func__,\n"
                "\t\t\t\t\tin_vreg[i].vreg_name, rc);\n"
                "\t\t\t\tgoto vreg_set_opt_mode_fail;\n"
                "\t\t\t}\n",
            ),
            (
                "\t} else {\n"
                "\t\tfor (i = num_vreg-1; i >= 0; i--) {\n"
                "\t\t\tif (msm_dss_is_hw_controlled(in_vreg[i]))\n"
                "\t\t\t\tcontinue;\n",
                "\t} else {\n"
                "\t\tfor (i = num_vreg-1; i >= 0; i--) {\n"
                "\t\t\tif (IS_ERR_OR_NULL(in_vreg[i].vreg) ||\n"
                "\t\t\t    msm_dss_is_hw_controlled(in_vreg[i]))\n"
                "\t\t\t\tcontinue;\n",
            ),
            (
                "vreg_set_opt_mode_fail:\n"
                "\tfor (i--; i >= 0; i--) {\n"
                "\t\tif (in_vreg[i].pre_off_sleep)\n",
                "vreg_set_opt_mode_fail:\n"
                "\tfor (i--; i >= 0; i--) {\n"
                "\t\tif (IS_ERR_OR_NULL(in_vreg[i].vreg) ||\n"
                "\t\t    msm_dss_is_hw_controlled(in_vreg[i]))\n"
                "\t\t\tcontinue;\n"
                "\t\tif (in_vreg[i].pre_off_sleep)\n",
            ),
            (
                "void msm_dss_put_clk(struct dss_clk *clk_arry, int num_clk)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tfor (i = num_clk - 1; i >= 0; i--) {\n"
                "\t\tif (clk_arry[i].clk)\n"
                "\t\t\tclk_put(clk_arry[i].clk);\n"
                "\t\tclk_arry[i].clk = NULL;\n"
                "\t}\n"
                "} /* msm_dss_put_clk */\n"
                "EXPORT_SYMBOL(msm_dss_put_clk);\n"
                "\n"
                "int msm_dss_get_clk(struct device *dev, struct dss_clk *clk_arry, int num_clk)\n"
                "{\n"
                "\tint i, rc = 0;\n"
                "\n"
                "\tfor (i = 0; i < num_clk; i++) {\n"
                "\t\tclk_arry[i].clk = clk_get(dev, clk_arry[i].clk_name);\n"
                "\t\trc = PTR_RET(clk_arry[i].clk);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDEV_ERR(\"%pS->%s: '%s' get failed. rc=%d\\n\",\n"
                "\t\t\t\t__builtin_return_address(0), __func__,\n"
                "\t\t\t\tclk_arry[i].clk_name, rc);\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n",
                "void msm_dss_put_clk(struct dss_clk *clk_arry, int num_clk)\n"
                "{\n"
                "\tint i;\n"
                "\n"
                "\tif (!clk_arry || num_clk <= 0)\n"
                "\t\treturn;\n"
                "\n"
                "\tfor (i = num_clk - 1; i >= 0; i--) {\n"
                "\t\tif (!IS_ERR_OR_NULL(clk_arry[i].clk))\n"
                "\t\t\tclk_put(clk_arry[i].clk);\n"
                "\t\tclk_arry[i].clk = NULL;\n"
                "\t}\n"
                "} /* msm_dss_put_clk */\n"
                "EXPORT_SYMBOL(msm_dss_put_clk);\n"
                "\n"
                "int msm_dss_get_clk(struct device *dev, struct dss_clk *clk_arry, int num_clk)\n"
                "{\n"
                "\tint i, rc = 0;\n"
                "\n"
                "\tif (!clk_arry || num_clk <= 0)\n"
                "\t\treturn 0;\n"
                "\n"
                "\tfor (i = 0; i < num_clk; i++) {\n"
                "\t\tclk_arry[i].clk = clk_get(dev, clk_arry[i].clk_name);\n"
                "\t\trc = PTR_RET(clk_arry[i].clk);\n"
                "\t\tif (rc) {\n"
                "\t\t\tDEV_ERR(\"%pS->%s: '%s' get failed. rc=%d\\n\",\n"
                "\t\t\t\t__builtin_return_address(0), __func__,\n"
                "\t\t\t\tclk_arry[i].clk_name, rc);\n"
                "\t\t\tclk_arry[i].clk = NULL;\n"
                "\t\t\tgoto error;\n"
                "\t\t}\n"
                "\t}\n",
            ),
            (
                "\tpr_debug(\"%s: reading from slave_addr=[%x] and offset=[%x]\\n\",\n"
                "\t\t __func__, slave_addr, reg_offset);\n"
                "\n"
                "\tmsgs[0].addr = slave_addr >> 1;\n"
                "\tmsgs[0].flags = 0;\n"
                "\tmsgs[0].buf = &reg_offset;\n"
                "\tmsgs[0].len = 1;\n"
                "\n"
                "\tmsgs[1].addr = slave_addr >> 1;\n"
                "\tmsgs[1].flags = I2C_M_RD;\n"
                "\tmsgs[1].buf = read_buf;\n"
                "\tmsgs[1].len = 1;\n"
                "\n"
                "\tret = i2c_transfer(client->adapter, msgs, 2);\n"
                "\tif (ret < 1) {\n",
                "\tif (!client || !client->adapter || !read_buf)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_debug(\"%s: reading from slave_addr=[%x] and offset=[%x]\\n\",\n"
                "\t\t __func__, slave_addr, reg_offset);\n"
                "\n"
                "\tmsgs[0].addr = slave_addr >> 1;\n"
                "\tmsgs[0].flags = 0;\n"
                "\tmsgs[0].buf = &reg_offset;\n"
                "\tmsgs[0].len = 1;\n"
                "\n"
                "\tmsgs[1].addr = slave_addr >> 1;\n"
                "\tmsgs[1].flags = I2C_M_RD;\n"
                "\tmsgs[1].buf = read_buf;\n"
                "\tmsgs[1].len = 1;\n"
                "\n"
                "\tret = i2c_transfer(client->adapter, msgs, 2);\n"
                "\tif (ret != 2) {\n",
            ),
            (
                "\tpr_debug(\"%s: writing from slave_addr=[%x] and offset=[%x]\\n\",\n"
                "\t\t __func__, slave_addr, reg_offset);\n"
                "\n"
                "\tdata[0] = reg_offset;\n"
                "\tdata[1] = *value;\n",
                "\tif (!client || !client->adapter || !value)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpr_debug(\"%s: writing from slave_addr=[%x] and offset=[%x]\\n\",\n"
                "\t\t __func__, slave_addr, reg_offset);\n"
                "\n"
                "\tdata[0] = reg_offset;\n"
                "\tdata[1] = *value;\n",
            ),
        ],
    )

    # =========================================================================
    # 18. techpack/display/msm/sde_power_handle.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_power_handle.c",
        "/* COS17_R8_W3_SDE_POWER_HANDLE_FIX */",
        "sde_power_handle.c reset clock_rate per iter, fix pr_err args, reg_bus len/bounds, 64-bit KBPS2BPS, and NULL guards",
        [
            (
                "\t\tof_property_read_u32_index(pdev->dev.of_node, \"clock-rate\",\n"
                "\t\t\t\t\t\t\ti, &clock_rate);\n",
                "\t\tclock_rate = 0; /* COS17_R8_W3_SDE_POWER_HANDLE_FIX */\n"
                "\t\tof_property_read_u32_index(pdev->dev.of_node, \"clock-rate\",\n"
                "\t\t\t\t\t\t\ti, &clock_rate);\n",
            ),
            (
                "\tpr_err(\"failed to set data bus vote ab=%llu ib=%llu rc=%d\\n\",\n"
                "\t       rc, in_ab_quota, in_ib_quota);\n",
                "\tpr_err(\"failed to set data bus vote ab=%llu ib=%llu rc=%d\\n\",\n"
                "\t       in_ab_quota, in_ib_quota, rc);\n",
            ),
            (
                "\tif (len / sizeof(*vec_arr) != VOTE_INDEX_MAX * 2) {\n",
                "\tif (len <= 0 || len != sizeof(*vec_arr) * VOTE_INDEX_MAX * 2) {\n",
            ),
            (
                "\tphandle->ib_quota[SDE_POWER_HANDLE_DBUS_ID_MNOC] = (!rc ? tmp*1000 :\n"
                "\t\t\t\t\t\t\tSDE_POWER_HANDLE_ENABLE_BUS_IB_QUOTA);\n"
                "\n"
                "\trc = of_property_read_u32(pdev->dev.of_node,\n"
                "\t\t\t\"qcom,sde-min-llcc-ib-kbps\", &tmp);\n"
                "\tif (rc)\n"
                "\t\tpr_err(\"error reading min llcc ib vote. rc=%d\\n\", rc);\n"
                "\n"
                "\tphandle->ib_quota[SDE_POWER_HANDLE_DBUS_ID_LLCC] = (!rc ? tmp*1000 :\n"
                "\t\t\t\t\t\t\tSDE_POWER_HANDLE_ENABLE_BUS_IB_QUOTA);\n"
                "\n"
                "\trc = of_property_read_u32(pdev->dev.of_node,\n"
                "\t\t\t\"qcom,sde-min-dram-ib-kbps\", &tmp);\n"
                "\tif (rc)\n"
                "\t\tpr_err(\"error reading min dram ib vote. rc=%d\\n\", rc);\n"
                "\n"
                "\tphandle->ib_quota[SDE_POWER_HANDLE_DBUS_ID_EBI] = (!rc ? tmp*1000 :\n"
                "\t\t\t\t\t\t\tSDE_POWER_HANDLE_ENABLE_BUS_IB_QUOTA);\n",
                "\tphandle->ib_quota[SDE_POWER_HANDLE_DBUS_ID_MNOC] = (!rc ? KBPS2BPS(tmp) :\n"
                "\t\t\t\t\t\t\tSDE_POWER_HANDLE_ENABLE_BUS_IB_QUOTA);\n"
                "\n"
                "\trc = of_property_read_u32(pdev->dev.of_node,\n"
                "\t\t\t\"qcom,sde-min-llcc-ib-kbps\", &tmp);\n"
                "\tif (rc)\n"
                "\t\tpr_err(\"error reading min llcc ib vote. rc=%d\\n\", rc);\n"
                "\n"
                "\tphandle->ib_quota[SDE_POWER_HANDLE_DBUS_ID_LLCC] = (!rc ? KBPS2BPS(tmp) :\n"
                "\t\t\t\t\t\t\tSDE_POWER_HANDLE_ENABLE_BUS_IB_QUOTA);\n"
                "\n"
                "\trc = of_property_read_u32(pdev->dev.of_node,\n"
                "\t\t\t\"qcom,sde-min-dram-ib-kbps\", &tmp);\n"
                "\tif (rc)\n"
                "\t\tpr_err(\"error reading min dram ib vote. rc=%d\\n\", rc);\n"
                "\n"
                "\tphandle->ib_quota[SDE_POWER_HANDLE_DBUS_ID_EBI] = (!rc ? KBPS2BPS(tmp) :\n"
                "\t\t\t\t\t\t\tSDE_POWER_HANDLE_ENABLE_BUS_IB_QUOTA);\n",
            ),
            (
                "\tab_quota = reg_bus->scale_table[usecase_ndx].ab;\n"
                "\tib_quota = reg_bus->scale_table[usecase_ndx].ib;\n",
                "\tif (usecase_ndx >= VOTE_INDEX_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tab_quota = reg_bus->scale_table[usecase_ndx].ab;\n"
                "\tib_quota = reg_bus->scale_table[usecase_ndx].ib;\n",
            ),
            (
                "\tif (!phandle->reg_bus_handle.reg_bus_hdl)\n"
                "\t\treturn 0;\n",
                "\tif (!phandle)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (usecase_ndx >= VOTE_INDEX_MAX)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tif (!phandle->reg_bus_handle.reg_bus_hdl)\n"
                "\t\treturn 0;\n",
            ),
            (
                "\tif (!phandle) {\n"
                "\t\tpr_err(\"invalid input power handle\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&phandle->phandle_lock);\n",
                "\tif (!phandle || !clock_name) {\n"
                "\t\tpr_err(\"invalid input power handle\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&phandle->phandle_lock);\n",
            ),
            (
                "\tu64 rate = -EINVAL;\n"
                "\n"
                "\tif (!phandle) {\n"
                "\t\tpr_err(\"invalid input power handle\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
                "\tu64 rate = -EINVAL;\n"
                "\n"
                "\tif (!phandle || !clock_name) {\n"
                "\t\tpr_err(\"invalid input power handle\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tu64 rate = 0;\n"
                "\n"
                "\tif (!phandle) {\n"
                "\t\tpr_err(\"invalid input power handle\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tu64 rate = 0;\n"
                "\n"
                "\tif (!phandle || !clock_name) {\n"
                "\t\tpr_err(\"invalid input power handle\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
            ),
            (
                "\tstruct clk *clk = NULL;\n"
                "\n"
                "\tif (!phandle) {\n"
                "\t\tpr_err(\"invalid input power handle\\n\");\n"
                "\t\treturn 0;\n"
                "\t}\n",
                "\tstruct clk *clk = NULL;\n"
                "\n"
                "\tif (!phandle || !clock_name) {\n"
                "\t\tpr_err(\"invalid input power handle\\n\");\n"
                "\t\treturn NULL;\n"
                "\t}\n",
            ),
            (
                "\tstrlcpy(event->client_name, client_name, MAX_CLIENT_NAME_LEN);\n",
                "\tstrlcpy(event->client_name, client_name ? client_name : \"\",\n"
                "\t\t\tMAX_CLIENT_NAME_LEN);\n",
            ),
        ],
    )

    # =========================================================================
    # 19. techpack/display/msm/sde_rsc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_rsc.c",
        "/* COS17_R8_W3_SDE_RSC_FIX */",
        "sde_rsc.c fix primary_client UAF, uninit crtc_id, hw_init resource leak, probe error unwind/EPROBE_DEFER, freeze NULL, and remove cleanup",
        [
            (
                "\tif (state != SDE_RSC_IDLE_STATE) {\n"
                "\t\tint wait_vblank_crtc_id;\n"
                "\n"
                "\t\tsde_rsc_client_state_update(client, SDE_RSC_IDLE_STATE, NULL,\n"
                "\t\t\t\tSDE_RSC_INVALID_CRTC_ID, &wait_vblank_crtc_id);\n",
                "\tif (state != SDE_RSC_IDLE_STATE) {\n"
                "\t\tint wait_vblank_crtc_id = SDE_RSC_INVALID_CRTC_ID; /* COS17_R8_W3_SDE_RSC_FIX */\n"
                "\n"
                "\t\tsde_rsc_client_state_update(client, SDE_RSC_IDLE_STATE, NULL,\n"
                "\t\t\t\tSDE_RSC_INVALID_CRTC_ID, &wait_vblank_crtc_id);\n",
            ),
            (
                "\tmutex_lock(&rsc->client_lock);\n"
                "\tlist_del_init(&client->list);\n"
                "\tmutex_unlock(&rsc->client_lock);\n",
                "\tmutex_lock(&rsc->client_lock);\n"
                "\tif (rsc->primary_client == client)\n"
                "\t\trsc->primary_client = NULL;\n"
                "\tlist_del_init(&client->list);\n"
                "\tmutex_unlock(&rsc->client_lock);\n",
            ),
            (
                "\tif (sde_rsc_timer_calculate(rsc, NULL, SDE_RSC_IDLE_STATE))\n"
                "\t\tgoto sde_rsc_fail;\n"
                "\n"
                "\tsde_rsc_resource_disable(rsc);\n",
                "\tret = sde_rsc_timer_calculate(rsc, NULL, SDE_RSC_IDLE_STATE);\n"
                "\tsde_rsc_resource_disable(rsc);\n"
                "\tif (ret)\n"
                "\t\tgoto sde_rsc_fail;\n",
            ),
            (
                "\tret = sde_power_resource_init(pdev, &rsc->phandle);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"sde rsc:power resource init failed ret:%d\\n\", ret);\n"
                "\t\tgoto sde_rsc_fail;\n"
                "\t}\n",
                "\tret = sde_power_resource_init(pdev, &rsc->phandle);\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"sde rsc:power resource init failed ret:%d\\n\", ret);\n"
                "\t\tplatform_set_drvdata(pdev, NULL);\n"
                "\t\tkfree(rsc);\n"
                "\t\tgoto rsc_alloc_fail;\n"
                "\t}\n",
            ),
            (
                "\trsc->fs = devm_regulator_get(&pdev->dev, \"vdd\");\n"
                "\tif (IS_ERR_OR_NULL(rsc->fs)) {\n"
                "\t\trsc->fs = NULL;\n"
                "\t\tpr_err(\"unable to get regulator\\n\");\n"
                "\t\tgoto sde_rsc_fail;\n"
                "\t}\n",
                "\trsc->fs = devm_regulator_get(&pdev->dev, \"vdd\");\n"
                "\tif (IS_ERR_OR_NULL(rsc->fs)) {\n"
                "\t\tret = rsc->fs ? PTR_ERR(rsc->fs) : -ENODEV;\n"
                "\t\trsc->fs = NULL;\n"
                "\t\tpr_err(\"unable to get regulator\\n\");\n"
                "\t\tgoto sde_rsc_fail;\n"
                "\t}\n",
            ),
            (
                "sde_rsc_fail:\n"
                "\tsde_rsc_deinit(pdev, rsc);\n"
                "rsc_alloc_fail:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int sde_rsc_pm_freeze_late(struct device *dev)\n"
                "{\n"
                "\tstruct platform_device *pdev = to_platform_device(dev);\n"
                "\tstruct sde_rsc_priv *rsc = platform_get_drvdata(pdev);\n"
                "\n"
                "\trsc->need_hwinit = true;\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static const struct dev_pm_ops sde_rsc_pm_ops = {\n"
                "\t.freeze_late = sde_rsc_pm_freeze_late,\n"
                "};\n"
                "\n"
                "static int sde_rsc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct sde_rsc_priv *rsc = platform_get_drvdata(pdev);\n"
                "\n"
                "\tsde_rsc_deinit(pdev, rsc);\n"
                "\treturn 0;\n"
                "}\n",
                "sde_rsc_fail:\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tsde_rsc_deinit(pdev, rsc);\n"
                "rsc_alloc_fail:\n"
                "\treturn ret;\n"
                "}\n"
                "\n"
                "static int sde_rsc_pm_freeze_late(struct device *dev)\n"
                "{\n"
                "\tstruct platform_device *pdev = to_platform_device(dev);\n"
                "\tstruct sde_rsc_priv *rsc = platform_get_drvdata(pdev);\n"
                "\n"
                "\tif (!rsc)\n"
                "\t\treturn 0;\n"
                "\n"
                "\trsc->need_hwinit = true;\n"
                "\n"
                "\treturn 0;\n"
                "}\n"
                "\n"
                "static const struct dev_pm_ops sde_rsc_pm_ops = {\n"
                "\t.freeze_late = sde_rsc_pm_freeze_late,\n"
                "};\n"
                "\n"
                "static int sde_rsc_remove(struct platform_device *pdev)\n"
                "{\n"
                "\tstruct sde_rsc_priv *rsc = platform_get_drvdata(pdev);\n"
                "\tint i;\n"
                "\n"
                "\tcomponent_del(&pdev->dev, &sde_rsc_comp_ops);\n"
                "\tfor (i = 0; i < MAX_RSC_COUNT; i++) {\n"
                "\t\tif (rsc_prv_list[i] == rsc)\n"
                "\t\t\trsc_prv_list[i] = NULL;\n"
                "\t}\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tsde_rsc_deinit(pdev, rsc);\n"
                "\treturn 0;\n"
                "}\n",
            ),
        ],
    )

    # =========================================================================
    # 20. techpack/display/msm/sde_vdc_helper.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_vdc_helper.c",
        "/* COS17_R8_W3_SDE_VDC_HELPER_FIX */",
        "sde_vdc_helper.c guard profile_idx bounds, divide-by-zero across core/intf/ext params, and NULL pps inputs",
        [
            (
                "\tprofile_idx = _get_vdc_profile_index(vdc_info);\n"
                "\tif (profile_idx == -EINVAL) {\n"
                "\t\tpr_err(\"no matching profile found\\n\");\n"
                "\t\treturn profile_idx;\n"
                "\t}\n",
                "\tprofile_idx = _get_vdc_profile_index(vdc_info); /* COS17_R8_W3_SDE_VDC_HELPER_FIX */\n"
                "\tif (profile_idx < 0 || profile_idx >= VDC_PROFILE_MAX) {\n"
                "\t\tpr_err(\"no matching profile found\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n",
            ),
            (
                "\tif (!vdc_info->slice_width ||\n"
                "\t\t\t!vdc_info->slice_height ||\n"
                "\t\t\tintf_width < vdc_info->slice_width) {\n"
                "\t\tpr_err(\"invalid input, intf_width=%d slice_width=%d\\n\",\n"
                "\t\t\tintf_width, vdc_info->slice_width);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tbpp = VDC_BPP(vdc_info->bits_per_pixel);\n"
                "\tbpp_codec = 16 * bpp;\n"
                "\tbpc = vdc_info->bits_per_component;\n",
                "\tif (vdc_info->slice_width <= 0 ||\n"
                "\t\t\tvdc_info->slice_height <= 0 ||\n"
                "\t\t\tintf_width < vdc_info->slice_width) {\n"
                "\t\tpr_err(\"invalid input, intf_width=%d slice_width=%d\\n\",\n"
                "\t\t\tintf_width, vdc_info->slice_width);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\tbpp = VDC_BPP(vdc_info->bits_per_pixel);\n"
                "\tbpp_codec = 16 * bpp;\n"
                "\tbpc = vdc_info->bits_per_component;\n"
                "\tif (!bpp || !bpc)\n"
                "\t\treturn -EINVAL;\n",
            ),
            (
                "\ttemp = (1 << 20);\n"
                "\ttemp /= vdc_info->rc_buffer_max_size;\n"
                "\tvdc_info->rc_buffer_fullness_scale = temp;\n"
                "\n"
                "\tvdc_info->rc_fullness_offset_thresh = (vdc_info->slice_height / 6);\n"
                "\n"
                "\ttemp = (vdc_info->slice_width >> 3);\n"
                "\ttemp = temp * vdc_info->rc_fullness_offset_thresh;\n"
                "\tvdc_info->ramp_blocks = temp;\n"
                "\n"
                "\ttemp = (vdc_info->rc_buffer_max_size - vdc_info->rc_buffer_init_size);\n"
                "\ttemp = temp << 16;\n"
                "\tvdc_info->ramp_bits = temp;\n"
                "\n"
                "\ttemp = div_u64(vdc_info->ramp_bits, vdc_info->ramp_blocks);\n",
                "\tif (!vdc_info->rc_buffer_max_size)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttemp = (1 << 20);\n"
                "\ttemp /= vdc_info->rc_buffer_max_size;\n"
                "\tvdc_info->rc_buffer_fullness_scale = temp;\n"
                "\n"
                "\tvdc_info->rc_fullness_offset_thresh = (vdc_info->slice_height / 6);\n"
                "\n"
                "\ttemp = (vdc_info->slice_width >> 3);\n"
                "\ttemp = temp * vdc_info->rc_fullness_offset_thresh;\n"
                "\tvdc_info->ramp_blocks = temp;\n"
                "\tif (!vdc_info->ramp_blocks)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\ttemp = (vdc_info->rc_buffer_max_size - vdc_info->rc_buffer_init_size);\n"
                "\ttemp = temp << 16;\n"
                "\tvdc_info->ramp_bits = temp;\n"
                "\n"
                "\ttemp = div_u64(vdc_info->ramp_bits, vdc_info->ramp_blocks);\n",
            ),
            (
                "\tslice_per_pkt = vdc_info->slice_per_pkt;\n"
                "\t// is mode->timing.h_active always intf_width?\n"
                "\tslice_per_intf = DIV_ROUND_UP(intf_width,\n"
                "\t\t\tvdc_info->slice_width);\n"
                "\n"
                "\t/*\n"
                "\t * If slice_per_pkt is greater than slice_per_intf then default to 1.\n"
                "\t * This can happen during partial update.\n"
                "\t */\n"
                "\tif (slice_per_pkt > slice_per_intf)\n"
                "\t\tslice_per_pkt = 1;\n",
                "\tif (!vdc_info || vdc_info->slice_width <= 0 || intf_width <= 0)\n"
                "\t\treturn;\n"
                "\n"
                "\tslice_per_pkt = vdc_info->slice_per_pkt;\n"
                "\t// is mode->timing.h_active always intf_width?\n"
                "\tslice_per_intf = DIV_ROUND_UP(intf_width,\n"
                "\t\t\tvdc_info->slice_width);\n"
                "\n"
                "\t/*\n"
                "\t * If slice_per_pkt is greater than slice_per_intf then default to 1.\n"
                "\t * This can happen during partial update.\n"
                "\t */\n"
                "\tif (slice_per_pkt <= 0 || slice_per_pkt > slice_per_intf)\n"
                "\t\tslice_per_pkt = 1;\n",
            ),
            (
                "\tbpp = VDC_BPP(vdc_info->bits_per_pixel);\n"
                "\n"
                "\tvdc_info->min_ssm_delay = SSM_MAX_SE_SIZE;\n",
                "\tbpp = VDC_BPP(vdc_info->bits_per_pixel);\n"
                "\tif (!bpp || vdc_info->slice_width <= 0 ||\n"
                "\t    !vdc_info->num_of_active_ss)\n"
                "\t\treturn;\n"
                "\n"
                "\tvdc_info->min_ssm_delay = SSM_MAX_SE_SIZE;\n",
            ),
            (
                "\tif (len < SDE_VDC_PPS_SIZE)\n"
                "\t\treturn -EINVAL;\n",
                "\tif (!vdc_info || !buf || len < SDE_VDC_PPS_SIZE)\n"
                "\t\treturn -EINVAL;\n",
            ),
        ],
    )

    # =========================================================================
    # 21. techpack/display/msm/sde_vm_event.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "techpack/display/msm/sde_vm_event.c",
        "/* COS17_R8_W3_SDE_VM_EVENT_FIX */",
        "sde_vm_event.c check dev/ddev/dev_private before dereference in register and unregister",
        [
            (
                "int msm_register_vm_event(struct device *dev, struct device *client_dev,\n"
                "\t\t\t  struct msm_vm_ops *ops, void *priv_data)\n"
                "{\n"
                "\tstruct platform_device *pdev = to_platform_device(dev);\n"
                "\tstruct drm_device *ddev = platform_get_drvdata(pdev);\n"
                "\tstruct msm_drm_private *priv = ddev->dev_private;\n"
                "\tstruct msm_vm_client_entry *client_entry;\n"
                "\n"
                "\tif (!client_dev || !ops)\n"
                "\t\treturn -EINVAL;\n",
                "int msm_register_vm_event(struct device *dev, struct device *client_dev,\n"
                "\t\t\t  struct msm_vm_ops *ops, void *priv_data)\n"
                "{\n"
                "\tstruct platform_device *pdev; /* COS17_R8_W3_SDE_VM_EVENT_FIX */\n"
                "\tstruct drm_device *ddev;\n"
                "\tstruct msm_drm_private *priv;\n"
                "\tstruct msm_vm_client_entry *client_entry;\n"
                "\n"
                "\tif (!dev || !client_dev || !ops)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpdev = to_platform_device(dev);\n"
                "\tddev = platform_get_drvdata(pdev);\n"
                "\tif (!ddev || !ddev->dev_private)\n"
                "\t\treturn -EINVAL;\n"
                "\n"
                "\tpriv = ddev->dev_private;\n",
            ),
            (
                "void msm_unregister_vm_event(struct device *dev, struct device *client_dev)\n"
                "{\n"
                "\tstruct platform_device *pdev = to_platform_device(dev);\n"
                "\tstruct drm_device *ddev = platform_get_drvdata(pdev);\n"
                "\tstruct msm_drm_private *priv = ddev->dev_private;\n"
                "\tstruct msm_vm_client_entry *client_entry, *tmp;\n"
                "\n"
                "\tmutex_lock(&priv->vm_client_lock);\n",
                "void msm_unregister_vm_event(struct device *dev, struct device *client_dev)\n"
                "{\n"
                "\tstruct platform_device *pdev;\n"
                "\tstruct drm_device *ddev;\n"
                "\tstruct msm_drm_private *priv;\n"
                "\tstruct msm_vm_client_entry *client_entry, *tmp;\n"
                "\n"
                "\tif (!dev || !client_dev)\n"
                "\t\treturn;\n"
                "\n"
                "\tpdev = to_platform_device(dev);\n"
                "\tddev = platform_get_drvdata(pdev);\n"
                "\tif (!ddev || !ddev->dev_private)\n"
                "\t\treturn;\n"
                "\n"
                "\tpriv = ddev->dev_private;\n"
                "\tmutex_lock(&priv->vm_client_lock);\n",
            ),
        ],
    )
