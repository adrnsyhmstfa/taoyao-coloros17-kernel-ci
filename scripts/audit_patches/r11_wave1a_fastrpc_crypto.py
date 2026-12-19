"""Round 11 Wave 1A deep semantic audit fixes: FastRPC, rdbg, MSM RNG, QCE/qcedev/qcrypto.

Covers all 9 compiled `.o` sources (25,056 LOC across drivers/char/ and drivers/crypto/msm/):
  1. drivers/char/adsprpc.c
  2. drivers/char/adsprpc_compat.c
  3. drivers/char/rdbg.c
  4. drivers/char/hw_random/msm_rng.c
  5. drivers/crypto/msm/compat_qcedev.c
  6. drivers/crypto/msm/qce50.c
  7. drivers/crypto/msm/qcedev.c
  8. drivers/crypto/msm/qcedev_smmu.c
  9. drivers/crypto/msm/qcrypto.c
"""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply Round 11 Wave 1A FastRPC, rdbg, RNG, and MSM crypto audit fixes."""
    # =========================================================================
    # 1. drivers/char/adsprpc.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/char/adsprpc.c",
        "/* COS17_R11_W1A_ADSPRPC_FIX */",
        "adsprpc.c CID bounds, fmt-string crash, union aliasing, VMA UAF, refcount & error-path fixes",
        [
            # fastrpc_mmap_find: prevent map->va + map->len wrap and signed refs overflow
            (
                "\t\tif (va >= map->va &&\n"
                "\t\t\tva + len <= map->va + map->len &&\n"
                "\t\t\tmap->fd == fd) {\n"
                "\t\t\tif (refs) {\n"
                "\t\t\t\tif (map->refs + 1 == INT_MAX)\n"
                "\t\t\t\t\treturn -ETOOMANYREFS;\n"
                "\t\t\t\tmap->refs++;\n"
                "\t\t\t}",
                "\t\tif (va >= map->va && /* COS17_R11_W1A_ADSPRPC_FIX */\n"
                "\t\t\tmap->len <= ULONG_MAX - map->va &&\n"
                "\t\t\tva + len <= map->va + map->len &&\n"
                "\t\t\tmap->fd == fd) {\n"
                "\t\t\tif (refs) {\n"
                "\t\t\t\tif (map->refs >= INT_MAX - 1)\n"
                "\t\t\t\t\treturn -ETOOMANYREFS;\n"
                "\t\t\t\tmap->refs++;\n"
                "\t\t\t}",
            ),
            # fastrpc_mmap_free: do not unmap/free while ctx_refs/dma_handle_refs remain (dangling hn UAF)
            (
                "\t\tif (!map->refs && !map->ctx_refs && !map->dma_handle_refs)\n"
                "\t\t\thlist_del_init(&map->hn);\n"
                "\t\tif (map->refs > 0 && !flags)\n"
                "\t\t\treturn;",
                "\t\tif (!map->refs && !map->ctx_refs && !map->dma_handle_refs)\n"
                "\t\t\thlist_del_init(&map->hn);\n"
                "\t\tif ((map->refs > 0 || map->ctx_refs > 0 ||\n"
                "\t\t\t\tmap->dma_handle_refs > 0) && !flags)\n"
                "\t\t\treturn;",
            ),
            # fastrpc_mmap_create: defer map->refs = 2 until success to prevent leak on error
            (
                "\t\tif (map->attr && (map->attr & FASTRPC_ATTR_KEEP_MAP)) {\n"
                "\t\t\tADSPRPC_INFO(\"buffer mapped with persist attr 0x%x\\n\",\n"
                "\t\t\t\t(unsigned int)map->attr);\n"
                "\t\t\tmap->refs = 2;\n"
                "\t\t}\n"
                "\t\tVERIFY(err, !IS_ERR_OR_NULL(map->buf = dma_buf_get(fd)));",
                "\t\tif (map->attr && (map->attr & FASTRPC_ATTR_KEEP_MAP)) {\n"
                "\t\t\tADSPRPC_INFO(\"buffer mapped with persist attr 0x%x\\n\",\n"
                "\t\t\t\t(unsigned int)map->attr);\n"
                "\t\t}\n"
                "\t\tVERIFY(err, !IS_ERR_OR_NULL(map->buf = dma_buf_get(fd)));",
            ),
            # fastrpc_mmap_create: check sgl != NULL, guard map->size overflow, set refs = 2 on success
            (
                "\t\tmap->phys = sg_dma_address(map->table->sgl);\n"
                "\n"
                "\t\tif (sess->smmu.cb) {\n"
                "\t\t\tmap->phys += ((uint64_t)sess->smmu.cb << 32);\n"
                "\t\t\tfor_each_sg(map->table->sgl, sgl, map->table->nents,\n"
                "\t\t\t\tsgl_index)\n"
                "\t\t\t\tmap->size += sg_dma_len(sgl);\n"
                "\t\t} else {\n"
                "\t\t\tmap->size = buf_page_size(len);\n"
                "\t\t}",
                "\t\tif (!map->table->sgl) {\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tgoto bail;\n"
                "\t\t}\n"
                "\t\tmap->phys = sg_dma_address(map->table->sgl);\n"
                "\n"
                "\t\tif (sess->smmu.cb) {\n"
                "\t\t\tmap->phys += ((uint64_t)sess->smmu.cb << 32);\n"
                "\t\t\tfor_each_sg(map->table->sgl, sgl, map->table->nents,\n"
                "\t\t\t\tsgl_index) {\n"
                "\t\t\t\tif (sg_dma_len(sgl) > SIZE_MAX - map->size) {\n"
                "\t\t\t\t\terr = -EFAULT;\n"
                "\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tmap->size += sg_dma_len(sgl);\n"
                "\t\t\t}\n"
                "\t\t} else {\n"
                "\t\t\tmap->size = buf_page_size(len);\n"
                "\t\t}",
            ),
            (
                "\tmap->len = len;\n"
                "\n"
                "\tif ((mflags != ADSP_MMAP_HEAP_ADDR) &&\n"
                "\t\t\t(mflags != ADSP_MMAP_REMOTE_HEAP_ADDR))\n"
                "\t\tfastrpc_mmap_add(map);",
                "\tmap->len = len;\n"
                "\tif (!(mflags & FASTRPC_DMAHANDLE_NOMAP) &&\n"
                "\t\t(mflags != ADSP_MMAP_HEAP_ADDR) &&\n"
                "\t\t(mflags != ADSP_MMAP_REMOTE_HEAP_ADDR) &&\n"
                "\t\t(map->attr & FASTRPC_ATTR_KEEP_MAP))\n"
                "\t\tmap->refs = 2;\n"
                "\n"
                "\tif ((mflags != ADSP_MMAP_HEAP_ADDR) &&\n"
                "\t\t\t(mflags != ADSP_MMAP_REMOTE_HEAP_ADDR))\n"
                "\t\tfastrpc_mmap_add(map);",
            ),
            # context_alloc: return -EFAULT instead of positive uncopied byte count
            (
                "\tif (invokefd->job) {\n"
                "\t\tK_COPY_FROM_USER(err, kernel, &ctx->asyncjob, invokefd->job,\n"
                "\t\t\t\t\t\tsizeof(ctx->asyncjob));\n"
                "\t\tif (err)\n"
                "\t\t\tgoto bail;\n"
                "\t}",
                "\tif (invokefd->job) {\n"
                "\t\tK_COPY_FROM_USER(err, kernel, &ctx->asyncjob, invokefd->job,\n"
                "\t\t\t\t\t\tsizeof(ctx->asyncjob));\n"
                "\t\tif (err) {\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tgoto bail;\n"
                "\t\t}\n"
                "\t}",
            ),
            # get_args: check current->mm, VMA vm_start containment, and offset+len wrap
            (
                "\t\t\t} else {\n"
                "\t\t\t\tdown_read(&current->mm->mmap_sem);\n"
                "\t\t\t\tVERIFY(err, NULL != (vma = find_vma(current->mm,\n"
                "\t\t\t\t\t\t\t\tmap->va)));\n"
                "\t\t\t\tif (err) {\n"
                "\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t}\n"
                "\t\t\t\toffset = buf_page_start(buf) - vma->vm_start;\n"
                "\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\tVERIFY(err, offset + len <= (uintptr_t)map->size);",
                "\t\t\t} else {\n"
                "\t\t\t\tif (!current->mm) {\n"
                "\t\t\t\t\terr = -EFAULT;\n"
                "\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tdown_read(&current->mm->mmap_sem);\n"
                "\t\t\t\tVERIFY(err, NULL != (vma = find_vma(current->mm,\n"
                "\t\t\t\t\t\t\t\tmap->va)) &&\n"
                "\t\t\t\t\tvma->vm_start <= map->va &&\n"
                "\t\t\t\t\tbuf_page_start(buf) >= vma->vm_start);\n"
                "\t\t\t\tif (err) {\n"
                "\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\terr = -EFAULT;\n"
                "\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t}\n"
                "\t\t\t\toffset = buf_page_start(buf) - vma->vm_start;\n"
                "\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\tVERIFY(err, offset <= (uintptr_t)map->size &&\n"
                "\t\t\t\t\tlen <= (uintptr_t)map->size - offset);",
            ),
            # get_args: set -ENOENT when dma handle mmap disappears
            (
                "\t\t\t} else {\n"
                "\t\t\t\t/* map already freed by some other call */\n"
                "\t\t\t\tmutex_unlock(&ctx->fl->map_mutex);\n"
                "\t\t\t\tADSPRPC_ERR(\"could not find map associated with dma handle fd %d\\n\",\n"
                "\t\t\t\t\tctx->fds[i]);\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\t}",
                "\t\t\t} else {\n"
                "\t\t\t\t/* map already freed by some other call */\n"
                "\t\t\t\tmutex_unlock(&ctx->fl->map_mutex);\n"
                "\t\t\t\tADSPRPC_ERR(\"could not find map associated with dma handle fd %d\\n\",\n"
                "\t\t\t\t\tctx->fds[i]);\n"
                "\t\t\t\terr = -ENOENT;\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\t}",
            ),
            # get_args: save vm_start before up_read (fixes VMA UAF in ADSPRPC_DEBUG) & validate VMA
            (
                "\t\t\t\t\tuintptr_t offset;\n"
                "\t\t\t\t\tuint64_t flush_len;\n"
                "\t\t\t\t\tstruct vm_area_struct *vma;\n"
                "\n"
                "\t\t\t\t\tdown_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\tVERIFY(err, NULL != (vma = find_vma(\n"
                "\t\t\t\t\t\tcurrent->mm, rpra[i].buf.pv)));\n"
                "\t\t\t\t\tif (err) {\n"
                "\t\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tif (ctx->overps[oix]->do_cmo) {\n"
                "\t\t\t\t\t\toffset = rpra[i].buf.pv -\n"
                "\t\t\t\t\t\t\t\tvma->vm_start;\n"
                "\t\t\t\t\t\tflush_len = rpra[i].buf.len;\n"
                "\t\t\t\t\t} else {\n"
                "\t\t\t\t\t\toffset =\n"
                "\t\t\t\t\t\tctx->overps[oix]->mstart\n"
                "\t\t\t\t\t\t- vma->vm_start;\n"
                "\t\t\t\t\t\tflush_len =\n"
                "\t\t\t\t\t\tctx->overps[oix]->mend -\n"
                "\t\t\t\t\t\tctx->overps[oix]->mstart;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\tdma_buf_begin_cpu_access_partial(\n"
                "\t\t\t\t\t\tmap->buf, DMA_TO_DEVICE, offset,\n"
                "\t\t\t\t\t\tflush_len);\n"
                "\t\t\t\t\tdma_buf_end_cpu_access_partial(\n"
                "\t\t\t\t\t\tmap->buf, DMA_TO_DEVICE, offset,\n"
                "\t\t\t\t\t\tflush_len);\n"
                "\t\t\t\t\tADSPRPC_DEBUG(\n"
                "\t\t\t\t\t\t\"sc 0x%x vm_start 0x%llx pv 0x%llx, offset 0x%llx, mend 0x%llx mstart 0x%llx, len %zu size %zu\\n\",\n"
                "\t\t\t\t\t\tsc, vma->vm_start,",
                "\t\t\t\t\tuintptr_t offset;\n"
                "\t\t\t\t\tuint64_t flush_len;\n"
                "\t\t\t\t\tunsigned long vm_start;\n"
                "\t\t\t\t\tstruct vm_area_struct *vma;\n"
                "\n"
                "\t\t\t\t\tif (!current->mm) {\n"
                "\t\t\t\t\t\terr = -EFAULT;\n"
                "\t\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tdown_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\tVERIFY(err, NULL != (vma = find_vma(\n"
                "\t\t\t\t\t\tcurrent->mm, rpra[i].buf.pv)) &&\n"
                "\t\t\t\t\t\tvma->vm_start <= rpra[i].buf.pv);\n"
                "\t\t\t\t\tif (err) {\n"
                "\t\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\t\terr = -EFAULT;\n"
                "\t\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tvm_start = vma->vm_start;\n"
                "\t\t\t\t\tif (ctx->overps[oix]->do_cmo) {\n"
                "\t\t\t\t\t\toffset = rpra[i].buf.pv -\n"
                "\t\t\t\t\t\t\t\tvm_start;\n"
                "\t\t\t\t\t\tflush_len = rpra[i].buf.len;\n"
                "\t\t\t\t\t} else {\n"
                "\t\t\t\t\t\tif (ctx->overps[oix]->mstart < vm_start ||\n"
                "\t\t\t\t\t\t\tctx->overps[oix]->mend < ctx->overps[oix]->mstart) {\n"
                "\t\t\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\t\t\terr = -EFAULT;\n"
                "\t\t\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t\t\t}\n"
                "\t\t\t\t\t\toffset =\n"
                "\t\t\t\t\t\tctx->overps[oix]->mstart\n"
                "\t\t\t\t\t\t- vm_start;\n"
                "\t\t\t\t\t\tflush_len =\n"
                "\t\t\t\t\t\tctx->overps[oix]->mend -\n"
                "\t\t\t\t\t\tctx->overps[oix]->mstart;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\tdma_buf_begin_cpu_access_partial(\n"
                "\t\t\t\t\t\tmap->buf, DMA_TO_DEVICE, offset,\n"
                "\t\t\t\t\t\tflush_len);\n"
                "\t\t\t\t\tdma_buf_end_cpu_access_partial(\n"
                "\t\t\t\t\t\tmap->buf, DMA_TO_DEVICE, offset,\n"
                "\t\t\t\t\t\tflush_len);\n"
                "\t\t\t\t\tADSPRPC_DEBUG(\n"
                "\t\t\t\t\t\t\"sc 0x%x vm_start 0x%llx pv 0x%llx, offset 0x%llx, mend 0x%llx mstart 0x%llx, len %zu size %zu\\n\",\n"
                "\t\t\t\t\t\tsc, (unsigned long long)vm_start,",
            ),
            # put_args: return -EFAULT instead of positive uncopied byte count
            (
                "\tif (ctx->crc && crclist && rpra)\n"
                "\t\tK_COPY_TO_USER(err, kernel, ctx->crc,\n"
                "\t\t\tcrclist, M_CRCLIST*sizeof(uint32_t));",
                "\tif (ctx->crc && crclist && rpra) {\n"
                "\t\tK_COPY_TO_USER(err, kernel, ctx->crc,\n"
                "\t\t\tcrclist, M_CRCLIST*sizeof(uint32_t));\n"
                "\t\tif (err)\n"
                "\t\t\terr = -EFAULT;\n"
                "\t}",
            ),
            # inv_args: save vm_start before up_read (fixes VMA UAF in ADSPRPC_DEBUG) & validate VMA
            (
                "\t\t\t\t\tuintptr_t offset;\n"
                "\t\t\t\t\tuint64_t inv_len;\n"
                "\t\t\t\t\tstruct vm_area_struct *vma;\n"
                "\n"
                "\t\t\t\t\tdown_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\tVERIFY(err, NULL != (vma = find_vma(\n"
                "\t\t\t\t\t\tcurrent->mm,\n"
                "\t\t\t\t\t\trpra[over].buf.pv)));\n"
                "\t\t\t\t\tif (err) {\n"
                "\t\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tif (ctx->overps[i]->do_cmo) {\n"
                "\t\t\t\t\t\toffset = rpra[over].buf.pv -\n"
                "\t\t\t\t\t\t\t\tvma->vm_start;\n"
                "\t\t\t\t\t\tinv_len = rpra[over].buf.len;\n"
                "\t\t\t\t\t} else {\n"
                "\t\t\t\t\t\toffset =\n"
                "\t\t\t\t\t\t\tctx->overps[i]->mstart -\n"
                "\t\t\t\t\t\t\tvma->vm_start;\n"
                "\t\t\t\t\t\tinv_len =\n"
                "\t\t\t\t\t\t\tctx->overps[i]->mend -\n"
                "\t\t\t\t\t\t\tctx->overps[i]->mstart;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\tdma_buf_begin_cpu_access_partial(\n"
                "\t\t\t\t\t\tmap->buf, DMA_TO_DEVICE, offset,\n"
                "\t\t\t\t\t\tinv_len);\n"
                "\t\t\t\t\tdma_buf_end_cpu_access_partial(map->buf,\n"
                "\t\t\t\t\t\tDMA_FROM_DEVICE, offset,\n"
                "\t\t\t\t\t\tinv_len);\n"
                "\t\t\t\t\tADSPRPC_DEBUG(\n"
                "\t\t\t\t\t\t\"sc 0x%x vm_start 0x%llx pv 0x%llx, offset 0x%llx, mend 0x%llx mstart 0x%llx, len %zu size %zu\\n\",\n"
                "\t\t\t\t\t\tsc, vma->vm_start,",
                "\t\t\t\t\tuintptr_t offset;\n"
                "\t\t\t\t\tuint64_t inv_len;\n"
                "\t\t\t\t\tunsigned long vm_start;\n"
                "\t\t\t\t\tstruct vm_area_struct *vma;\n"
                "\n"
                "\t\t\t\t\tif (!current->mm) {\n"
                "\t\t\t\t\t\terr = -EFAULT;\n"
                "\t\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tdown_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\tVERIFY(err, NULL != (vma = find_vma(\n"
                "\t\t\t\t\t\tcurrent->mm,\n"
                "\t\t\t\t\t\trpra[over].buf.pv)) &&\n"
                "\t\t\t\t\t\tvma->vm_start <= rpra[over].buf.pv);\n"
                "\t\t\t\t\tif (err) {\n"
                "\t\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\t\terr = -EFAULT;\n"
                "\t\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tvm_start = vma->vm_start;\n"
                "\t\t\t\t\tif (ctx->overps[i]->do_cmo) {\n"
                "\t\t\t\t\t\toffset = rpra[over].buf.pv -\n"
                "\t\t\t\t\t\t\t\tvm_start;\n"
                "\t\t\t\t\t\tinv_len = rpra[over].buf.len;\n"
                "\t\t\t\t\t} else {\n"
                "\t\t\t\t\t\tif (ctx->overps[i]->mstart < vm_start ||\n"
                "\t\t\t\t\t\t\tctx->overps[i]->mend < ctx->overps[i]->mstart) {\n"
                "\t\t\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\t\t\terr = -EFAULT;\n"
                "\t\t\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t\t\t}\n"
                "\t\t\t\t\t\toffset =\n"
                "\t\t\t\t\t\t\tctx->overps[i]->mstart -\n"
                "\t\t\t\t\t\t\tvm_start;\n"
                "\t\t\t\t\t\tinv_len =\n"
                "\t\t\t\t\t\t\tctx->overps[i]->mend -\n"
                "\t\t\t\t\t\t\tctx->overps[i]->mstart;\n"
                "\t\t\t\t\t}\n"
                "\t\t\t\t\tup_read(&current->mm->mmap_sem);\n"
                "\t\t\t\t\tdma_buf_begin_cpu_access_partial(\n"
                "\t\t\t\t\t\tmap->buf, DMA_TO_DEVICE, offset,\n"
                "\t\t\t\t\t\tinv_len);\n"
                "\t\t\t\t\tdma_buf_end_cpu_access_partial(map->buf,\n"
                "\t\t\t\t\t\tDMA_FROM_DEVICE, offset,\n"
                "\t\t\t\t\t\tinv_len);\n"
                "\t\t\t\t\tADSPRPC_DEBUG(\n"
                "\t\t\t\t\t\t\"sc 0x%x vm_start 0x%llx pv 0x%llx, offset 0x%llx, mend 0x%llx mstart 0x%llx, len %zu size %zu\\n\",\n"
                "\t\t\t\t\t\tsc, (unsigned long long)vm_start,",
            ),
            # fastrpc_get_dsp_status: guard NULL name and release DT node ref
            (
                "\t\t\tret = of_property_read_string(node, \"qcom,firmware-name\", &name);\n"
                "\t\t\tif (!strcmp(name, \"cdsp\")) {\n"
                "\t\t\t\tret =  of_device_is_available(node);\n"
                "\t\t\t\tme->remote_cdsp_status = ret;\n"
                "\t\t\t\tADSPRPC_INFO(\"adsprpc: %s: cdsp node found with ret:%x\\n\",\n"
                "\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}",
                "\t\t\tret = of_property_read_string(node, \"qcom,firmware-name\", &name);\n"
                "\t\t\tif (!ret && name && !strcmp(name, \"cdsp\")) {\n"
                "\t\t\t\tret =  of_device_is_available(node);\n"
                "\t\t\t\tme->remote_cdsp_status = ret;\n"
                "\t\t\t\tADSPRPC_INFO(\"adsprpc: %s: cdsp node found with ret:%x\\n\",\n"
                "\t\t\t\t\t\t__func__, ret);\n"
                "\t\t\t\tof_node_put(node);\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}",
            ),
            # fastrpc_internal_invoke: P0 missing current->comm arg for %s
            (
                "\t\t\tADSPRPC_ERR(\n"
                "\t\t\t\t\"user application %s trying to send a kernel RPC message to channel %d, handle 0x%x\\n\",\n"
                "\t\t\t\tcid, invoke->handle);",
                "\t\t\tADSPRPC_ERR(\n"
                "\t\t\t\t\"user application %s trying to send a kernel RPC message to channel %d, handle 0x%x\\n\",\n"
                "\t\t\t\tcurrent->comm, cid, invoke->handle);",
            ),
            # fastrpc_wait_on_async_queue: check fl before deref and ctx->perf before offset
            (
                "read_async_job:\n"
                "\tinterrupted = wait_event_interruptible(fl->async_wait_queue,\n"
                "\t\t\t\tatomic_read(&fl->async_queue_job_count));\n"
                "\tif (!fl || fl->file_close >= FASTRPC_PROCESS_EXIT_START) {\n"
                "\t\terr = -EBADF;\n"
                "\t\tgoto bail;\n"
                "\t}",
                "read_async_job:\n"
                "\tif (!fl || fl->file_close >= FASTRPC_PROCESS_EXIT_START) {\n"
                "\t\terr = -EBADF;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tinterrupted = wait_event_interruptible(fl->async_wait_queue,\n"
                "\t\t\t\tatomic_read(&fl->async_queue_job_count));\n"
                "\tif (fl->file_close >= FASTRPC_PROCESS_EXIT_START) {\n"
                "\t\terr = -EBADF;\n"
                "\t\tgoto bail;\n"
                "\t}",
            ),
            (
                "\tif (fl->profile && ctx)\n"
                "\t\tperf_counter = (uint64_t *)ctx->perf + PERF_COUNT;",
                "\tif (fl->profile && ctx && ctx->perf)\n"
                "\t\tperf_counter = (uint64_t *)ctx->perf + PERF_COUNT;",
            ),
            # fastrpc_internal_invoke2: zero union p, validate no_perf size, fix union alias corruption & -EFAULT
            (
                "\tint err = 0, domain = fl->cid;\n"
                "\n"
                "\tif (inv2->req == FASTRPC_INVOKE2_ASYNC ||",
                "\tint err = 0, domain = fl->cid;\n"
                "\n"
                "\tmemset(&p, 0, sizeof(p));\n"
                "\tif (inv2->req == FASTRPC_INVOKE2_ASYNC ||",
            ),
            (
                "\t\tif (size > inv2->size) {\n"
                "\t\t\tK_COPY_FROM_USER(err, 0, &p.inv3, (void *)inv2->invparam,\n"
                "\t\t\t\tsizeof(struct fastrpc_ioctl_invoke_async_no_perf));\n"
                "\t\t\tif (err)\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\tmemcpy(&p.inv, &p.inv3, sizeof(struct fastrpc_ioctl_invoke_crc));\n"
                "\t\t\tmemcpy(&p.inv.job, &p.inv3.job, sizeof(p.inv.job));\n"
                "\t\t} else {\n"
                "\t\t\tK_COPY_FROM_USER(err, 0, &p.inv, (void *)inv2->invparam, size);\n"
                "\t\t\tif (err)\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t}",
                "\t\tif (size > inv2->size) {\n"
                "\t\t\tstruct fastrpc_async_job *job;\n"
                "\n"
                "\t\t\tif (inv2->size < sizeof(struct fastrpc_ioctl_invoke_async_no_perf)) {\n"
                "\t\t\t\terr = -EBADE;\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\t}\n"
                "\t\t\tK_COPY_FROM_USER(err, 0, &p.inv3, (void *)inv2->invparam,\n"
                "\t\t\t\tsizeof(struct fastrpc_ioctl_invoke_async_no_perf));\n"
                "\t\t\tif (err) {\n"
                "\t\t\t\terr = -EFAULT;\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\t}\n"
                "\t\t\tjob = p.inv3.job;\n"
                "\t\t\tp.inv.perf_kernel = NULL;\n"
                "\t\t\tp.inv.perf_dsp = NULL;\n"
                "\t\t\tp.inv.job = job;\n"
                "\t\t} else {\n"
                "\t\t\tK_COPY_FROM_USER(err, 0, &p.inv, (void *)inv2->invparam, size);\n"
                "\t\t\tif (err) {\n"
                "\t\t\t\terr = -EFAULT;\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\t}\n"
                "\t\t}",
            ),
            (
                "\t\tK_COPY_FROM_USER(err, 0, &p.user_concurrency,\n"
                "\t\t\t\t(void *)inv2->invparam, size);\n"
                "\t\tif (err)\n"
                "\t\t\tgoto bail;",
                "\t\tK_COPY_FROM_USER(err, 0, &p.user_concurrency,\n"
                "\t\t\t\t(void *)inv2->invparam, size);\n"
                "\t\tif (err) {\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tgoto bail;\n"
                "\t\t}",
            ),
            # fastrpc_init_create_static_process: validate fl->cid and return -EINVAL on invalid proc_name
            (
                "\tstruct secure_vm *rhvm = &me->channel[fl->cid].rhvm;\n"
                "\tstruct {\n"
                "\t\tint pgid;\n"
                "\t\tunsigned int namelen;\n"
                "\t\tunsigned int pageslen;\n"
                "\t} inbuf;\n"
                "\n"
                "\tif (fl->dev_minor == MINOR_NUM_DEV) {",
                "\tstruct secure_vm *rhvm;\n"
                "\tstruct {\n"
                "\t\tint pgid;\n"
                "\t\tunsigned int namelen;\n"
                "\t\tunsigned int pageslen;\n"
                "\t} inbuf;\n"
                "\n"
                "\tif (!VALID_FASTRPC_CID(fl->cid))\n"
                "\t\treturn -ECHRNG;\n"
                "\trhvm = &me->channel[fl->cid].rhvm;\n"
                "\n"
                "\tif (fl->dev_minor == MINOR_NUM_DEV) {",
            ),
            (
                "\t} else {\n"
                "\t\tADSPRPC_ERR(\n"
                "\t\t\t\"Create static process is failed for proc_name %s\",\n"
                "\t\t\tproc_name);\n"
                "\t\tgoto bail;\n"
                "\t}",
                "\t} else {\n"
                "\t\tADSPRPC_ERR(\n"
                "\t\t\t\"Create static process is failed for proc_name %s\",\n"
                "\t\t\tproc_name);\n"
                "\t\terr = -EINVAL;\n"
                "\t\tgoto bail;\n"
                "\t}",
            ),
            # fastrpc_init_process: validate cid before indexing & remove dead duplicate if (err)
            (
                "\tstruct fastrpc_apps *me = &gfa;\n"
                "\tstruct fastrpc_channel_ctx *chan = &me->channel[cid];\n"
                "\n"
                "\tVERIFY(err, init->filelen < INIT_FILELEN_MAX\n"
                "\t\t\t&& init->memlen < INIT_MEMLEN_MAX);\n"
                "\tif (err)\n"
                "\t\tgoto bail;\n"
                "\tif (err) {",
                "\tstruct fastrpc_apps *me = &gfa;\n"
                "\tstruct fastrpc_channel_ctx *chan;\n"
                "\n"
                "\tif (!VALID_FASTRPC_CID(cid)) {\n"
                "\t\terr = -ECHRNG;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tchan = &me->channel[cid];\n"
                "\n"
                "\tVERIFY(err, init->filelen < INIT_FILELEN_MAX\n"
                "\t\t\t&& init->memlen < INIT_MEMLEN_MAX);\n"
                "\tif (err) {",
            ),
            # fastrpc_munmap_on_dsp_rh: validate fl and fl->cid before indexing me->channel
            (
                "\t} else if (flags == ADSP_MMAP_REMOTE_HEAP_ADDR) {\n"
                "\t\tif (me->channel[fl->cid].rhvm.vmid) {",
                "\t} else if (flags == ADSP_MMAP_REMOTE_HEAP_ADDR) {\n"
                "\t\tif (!fl || !VALID_FASTRPC_CID(fl->cid)) {\n"
                "\t\t\terr = -ECHRNG;\n"
                "\t\t\tgoto bail;\n"
                "\t\t}\n"
                "\t\tif (me->channel[fl->cid].rhvm.vmid) {",
            ),
            # fastrpc_mmap_remove_ssr: zero-initialize stack ramdump_segment
            (
                "\tstruct ramdump_segment ramdump_segments_rh;",
                "\tstruct ramdump_segment ramdump_segments_rh = { 0 };",
            ),
            # fastrpc_internal_mem_map / unmap: return negative -EBADR
            (
                "\t\tpr_err(\"adsprpc: ERROR: %s: user application %s trying to map without initialization\\n\",\n"
                "\t\t\t__func__, current->comm);\n"
                "\t\terr = EBADR;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\t/* create SMMU mapping */",
                "\t\tpr_err(\"adsprpc: ERROR: %s: user application %s trying to map without initialization\\n\",\n"
                "\t\t\t__func__, current->comm);\n"
                "\t\terr = -EBADR;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\t/* create SMMU mapping */",
            ),
            (
                "\t\tpr_err(\"adsprpc: ERROR: %s: user application %s trying to map without initialization\\n\",\n"
                "\t\t\t__func__, current->comm);\n"
                "\t\terr = EBADR;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&fl->map_mutex);\n"
                "\tVERIFY(err, !fastrpc_mmap_remove(fl, ud->um.fd,",
                "\t\tpr_err(\"adsprpc: ERROR: %s: user application %s trying to map without initialization\\n\",\n"
                "\t\t\t__func__, current->comm);\n"
                "\t\terr = -EBADR;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\tmutex_lock(&fl->map_mutex);\n"
                "\tVERIFY(err, !fastrpc_mmap_remove(fl, ud->um.fd,",
            ),
            # get_cid_from_rpdev / rpmsg_probe / rpmsg_remove: NULL-check dev.parent/of_node/name
            (
                "\tif (!strcmp(rpdev->dev.parent->of_node->name, \"cdsp\"))",
                "\tif (!rpdev->dev.parent || !rpdev->dev.parent->of_node ||\n"
                "\t\t!rpdev->dev.parent->of_node->name)\n"
                "\t\treturn -ENODEV;\n"
                "\n"
                "\tif (!strcmp(rpdev->dev.parent->of_node->name, \"cdsp\"))",
            ),
            (
                "\t\tADSPRPC_ERR(\"rpmsg probe of %s cid %d failed\\n\",\n"
                "\t\t\trpdev->dev.parent->of_node->name, cid);",
                "\t\tADSPRPC_ERR(\"rpmsg probe of %s cid %d failed\\n\",\n"
                "\t\t\t(rpdev->dev.parent && rpdev->dev.parent->of_node &&\n"
                "\t\t\t rpdev->dev.parent->of_node->name) ?\n"
                "\t\t\trpdev->dev.parent->of_node->name : \"unknown\", cid);",
            ),
            (
                "\t\tADSPRPC_ERR(\"rpmsg remove of %s cid %d failed\\n\",\n"
                "\t\t\trpdev->dev.parent->of_node->name, cid);",
                "\t\tADSPRPC_ERR(\"rpmsg remove of %s cid %d failed\\n\",\n"
                "\t\t\t(rpdev->dev.parent && rpdev->dev.parent->of_node &&\n"
                "\t\t\t rpdev->dev.parent->of_node->name) ?\n"
                "\t\t\trpdev->dev.parent->of_node->name : \"unknown\", cid);",
            ),
            # fastrpc_rpmsg_callback: fix off-by-one cid <= NUM_CHANNELS
            (
                "\tVERIFY(err, (cid >= ADSP_DOMAIN_ID && cid <= NUM_CHANNELS));",
                "\tVERIFY(err, (cid >= ADSP_DOMAIN_ID && cid < NUM_CHANNELS));",
            ),
            # fastrpc_file_free: only index channel[cid] if cid is valid
            (
                "\tVERIFY(err, VALID_FASTRPC_CID(cid));\n"
                "\tif (fl->sctx)\n"
                "\t\tfastrpc_session_free(&fl->apps->channel[cid], fl->sctx);\n"
                "\tif (fl->secsctx)\n"
                "\t\tfastrpc_session_free(&fl->apps->channel[cid], fl->secsctx);",
                "\tVERIFY(err, VALID_FASTRPC_CID(cid));\n"
                "\tif (!err) {\n"
                "\t\tif (fl->sctx)\n"
                "\t\t\tfastrpc_session_free(&fl->apps->channel[cid], fl->sctx);\n"
                "\t\tif (fl->secsctx)\n"
                "\t\t\tfastrpc_session_free(&fl->apps->channel[cid], fl->secsctx);\n"
                "\t}",
            ),
            # fastrpc_device_release: clean up partially added dev_pm_qos_req entries
            (
                "\tif (fl->qos_request && fl->dev_pm_qos_req) {",
                "\tif (fl->dev_pm_qos_req) {",
            ),
            # fastrpc_debugfs_read: guard fl->sctx before deref
            (
                "\t\tlen += scnprintf(fileinfo + len, DEBUGFS_SIZE - len,\n"
                "\t\t\t\"%s %3s %d\\n\", \"smmu.coherent\", \":\",\n"
                "\t\t\tfl->sctx->smmu.coherent);\n"
                "\t\tlen += scnprintf(fileinfo + len, DEBUGFS_SIZE - len,\n"
                "\t\t\t\"%s %4s %d\\n\", \"smmu.enabled\", \":\",\n"
                "\t\t\tfl->sctx->smmu.enabled);\n"
                "\t\tlen += scnprintf(fileinfo + len, DEBUGFS_SIZE - len,\n"
                "\t\t\t\"%s %9s %d\\n\", \"smmu.cb\", \":\", fl->sctx->smmu.cb);\n"
                "\t\tlen += scnprintf(fileinfo + len, DEBUGFS_SIZE - len,\n"
                "\t\t\t\"%s %5s %d\\n\", \"smmu.secure\", \":\",\n"
                "\t\t\tfl->sctx->smmu.secure);\n"
                "\t\tlen += scnprintf(fileinfo + len, DEBUGFS_SIZE - len,\n"
                "\t\t\t\"%s %5s %d\\n\", \"smmu.faults\", \":\",\n"
                "\t\t\tfl->sctx->smmu.faults);",
                "\t\tif (fl->sctx) {\n"
                "\t\t\tlen += scnprintf(fileinfo + len, DEBUGFS_SIZE - len,\n"
                "\t\t\t\t\"%s %3s %d\\n\", \"smmu.coherent\", \":\",\n"
                "\t\t\t\tfl->sctx->smmu.coherent);\n"
                "\t\t\tlen += scnprintf(fileinfo + len, DEBUGFS_SIZE - len,\n"
                "\t\t\t\t\"%s %4s %d\\n\", \"smmu.enabled\", \":\",\n"
                "\t\t\t\tfl->sctx->smmu.enabled);\n"
                "\t\t\tlen += scnprintf(fileinfo + len, DEBUGFS_SIZE - len,\n"
                "\t\t\t\t\"%s %9s %d\\n\", \"smmu.cb\", \":\",\n"
                "\t\t\t\tfl->sctx->smmu.cb);\n"
                "\t\t\tlen += scnprintf(fileinfo + len, DEBUGFS_SIZE - len,\n"
                "\t\t\t\t\"%s %5s %d\\n\", \"smmu.secure\", \":\",\n"
                "\t\t\t\tfl->sctx->smmu.secure);\n"
                "\t\t\tlen += scnprintf(fileinfo + len, DEBUGFS_SIZE - len,\n"
                "\t\t\t\t\"%s %5s %d\\n\", \"smmu.faults\", \":\",\n"
                "\t\t\t\tfl->sctx->smmu.faults);\n"
                "\t\t}",
            ),
            # fastrpc_get_info: validate cid < NUM_CHANNELS before taking &me->channel[cid]
            (
                "\tif (fl->cid == -1) {\n"
                "\t\tstruct fastrpc_channel_ctx *chan = &me->channel[cid];\n"
                "\t\tVERIFY(err, cid < NUM_CHANNELS);\n"
                "\t\tif (err) {\n"
                "\t\t\terr = -ECHRNG;\n"
                "\t\t\tgoto bail;\n"
                "\t\t}",
                "\tif (fl->cid == -1) {\n"
                "\t\tstruct fastrpc_channel_ctx *chan;\n"
                "\n"
                "\t\tVERIFY(err, cid < NUM_CHANNELS);\n"
                "\t\tif (err) {\n"
                "\t\t\terr = -ECHRNG;\n"
                "\t\t\tgoto bail;\n"
                "\t\t}\n"
                "\t\tchan = &me->channel[cid];",
            ),
            # fastrpc_internal_control: validate cpu_dev and fl->cid
            (
                "\t\tfor (ii = 0; ii < silver_core_count; ii++) {\n"
                "\t\t\tcpu = me->silvercores.coreno[ii];\n"
                "\t\t\tif (!fl->qos_request) {\n"
                "\t\t\t\terr = dev_pm_qos_add_request(\n"
                "\t\t\t\t\t\tget_cpu_device(cpu),\n"
                "\t\t\t\t\t\t&fl->dev_pm_qos_req[ii],\n"
                "\t\t\t\t\t\tDEV_PM_QOS_RESUME_LATENCY,\n"
                "\t\t\t\t\t\tlatency);",
                "\t\tfor (ii = 0; ii < silver_core_count; ii++) {\n"
                "\t\t\tstruct device *cpu_dev;\n"
                "\n"
                "\t\t\tcpu = me->silvercores.coreno[ii];\n"
                "\t\t\tif (cpu >= nr_cpu_ids || !(cpu_dev = get_cpu_device(cpu))) {\n"
                "\t\t\t\terr = -ENODEV;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t\tif (!fl->qos_request) {\n"
                "\t\t\t\terr = dev_pm_qos_add_request(\n"
                "\t\t\t\t\t\tcpu_dev,\n"
                "\t\t\t\t\t\t&fl->dev_pm_qos_req[ii],\n"
                "\t\t\t\t\t\tDEV_PM_QOS_RESUME_LATENCY,\n"
                "\t\t\t\t\t\tlatency);",
            ),
            (
                "\t\tif (cp->pm.timeout > MAX_PM_TIMEOUT_MS)\n"
                "\t\t\tfl->ws_timeout = MAX_PM_TIMEOUT_MS;\n"
                "\t\telse\n"
                "\t\t\tfl->ws_timeout = cp->pm.timeout;\n"
                "\t\tfastrpc_pm_awake(fl, gcinfo[fl->cid].secure);",
                "\t\tif (!VALID_FASTRPC_CID(fl->cid)) {\n"
                "\t\t\terr = -ECHRNG;\n"
                "\t\t\tgoto bail;\n"
                "\t\t}\n"
                "\t\tif (cp->pm.timeout > MAX_PM_TIMEOUT_MS)\n"
                "\t\t\tfl->ws_timeout = MAX_PM_TIMEOUT_MS;\n"
                "\t\telse\n"
                "\t\t\tfl->ws_timeout = cp->pm.timeout;\n"
                "\t\tfastrpc_pm_awake(fl, gcinfo[fl->cid].secure);",
            ),
            # fastrpc_get_dsp_info: return -EFAULT instead of positive uncopied count
            (
                "\tK_COPY_TO_USER(err, 0, &((struct fastrpc_ioctl_capability *)\n"
                "\t\tparam)->capability, &cap->capability, sizeof(cap->capability));\n"
                "bail:\n"
                "\treturn err;",
                "\tK_COPY_TO_USER(err, 0, &((struct fastrpc_ioctl_capability *)\n"
                "\t\tparam)->capability, &cap->capability, sizeof(cap->capability));\n"
                "\tif (err)\n"
                "\t\terr = -EFAULT;\n"
                "bail:\n"
                "\treturn err;",
            ),
            # fastrpc_device_ioctl: check fl != NULL and annotate intentional fall through
            (
                "\tstatic bool isquerydone;\n"
                "\n"
                "\tp.inv.fds = NULL;",
                "\tstatic bool isquerydone;\n"
                "\n"
                "\tif (!fl)\n"
                "\t\treturn -EBADF;\n"
                "\tp.inv.fds = NULL;",
            ),
            (
                "\tcase FASTRPC_IOCTL_INVOKE_CRC:\n"
                "\t\tif (!size)\n"
                "\t\t\tsize = sizeof(struct fastrpc_ioctl_invoke_crc);\n"
                "\tcase FASTRPC_IOCTL_INVOKE_PERF:",
                "\tcase FASTRPC_IOCTL_INVOKE_CRC:\n"
                "\t\tif (!size)\n"
                "\t\t\tsize = sizeof(struct fastrpc_ioctl_invoke_crc);\n"
                "\t\t/* fall through */\n"
                "\tcase FASTRPC_IOCTL_INVOKE_PERF:",
            ),
            # fastrpc_restart_notifier_cb / pdr_notifier_cb: guard cid and notifdata NULL
            (
                "\tctx = container_of(nb, struct fastrpc_channel_ctx, nb);\n"
                "\tcid = ctx - &me->channel[0];\n"
                "\tif (code == SUBSYS_BEFORE_SHUTDOWN) {",
                "\tctx = container_of(nb, struct fastrpc_channel_ctx, nb);\n"
                "\tcid = ctx - &me->channel[0];\n"
                "\tif (!VALID_FASTRPC_CID(cid))\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tif (code == SUBSYS_BEFORE_SHUTDOWN) {",
            ),
            (
                "\t} else if (code == SUBSYS_BEFORE_POWERUP) {\n"
                "\t\tif (cid == RH_CID && notifdata->enable_ramdump) {",
                "\t} else if (code == SUBSYS_BEFORE_POWERUP) {\n"
                "\t\tif (cid == RH_CID && notifdata && notifdata->enable_ramdump) {",
            ),
            (
                "\t} else if (code == SUBSYS_BEFORE_POWERUP) {\n"
                "\t\tif (spd->cid == RH_CID && notifdata->enable_ramdump) {",
                "\t} else if (code == SUBSYS_BEFORE_POWERUP) {\n"
                "\t\tif (spd->cid == RH_CID && notifdata && notifdata->enable_ramdump) {",
            ),
            # fastrpc_get_service_location_notify: NULL check pdr & clear ERR_PTR handle
            (
                "\tfor (i = 0; i < pdr->total_domains; i++) {",
                "\tif (!pdr)\n"
                "\t\treturn NOTIFY_DONE;\n"
                "\tfor (i = 0; i < pdr->total_domains; i++) {",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(spd->pdrhandle))\n"
                "\t\t\tpr_warn(\"adsprpc: %s: PDR notifier for %s register failed for %s (%s) with err %ld\\n\",\n"
                "\t\t\t\t__func__, subsys, cb_pdname, spd->servloc_name,\n"
                "\t\t\t\tPTR_ERR(spd->pdrhandle));",
                "\t\tif (IS_ERR_OR_NULL(spd->pdrhandle)) {\n"
                "\t\t\tpr_warn(\"adsprpc: %s: PDR notifier for %s register failed for %s (%s) with err %ld\\n\",\n"
                "\t\t\t\t__func__, subsys, cb_pdname, spd->servloc_name,\n"
                "\t\t\t\tPTR_ERR(spd->pdrhandle));\n"
                "\t\t\tspd->pdrhandle = NULL;\n"
                "\t\t}",
            ),
            # fastrpc_cb_probe: init/put iommuspec.np, check args_count & dma_parms alloc, fix sesscount OOB
            (
                "\tstruct of_phandle_args iommuspec;",
                "\tstruct of_phandle_args iommuspec = { 0 };",
            ),
            (
                "\tif (err) {\n"
                "\t\tpr_err(\"Error: adsprpc: %s: parsing iommu arguments failed for %s with err %d\\n\",\n"
                "\t\t\t\t\t__func__, dev_name(dev), err);\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tsess = &chan->session[chan->sesscount];",
                "\tif (err || iommuspec.args_count < 1) {\n"
                "\t\tpr_err(\"Error: adsprpc: %s: parsing iommu arguments failed for %s with err %d\\n\",\n"
                "\t\t\t\t\t__func__, dev_name(dev), err);\n"
                "\t\terr = err ? err : -EINVAL;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tsess = &chan->session[chan->sesscount];",
            ),
            (
                "\tif (!sess->smmu.dev->dma_parms)\n"
                "\t\tsess->smmu.dev->dma_parms = devm_kzalloc(sess->smmu.dev,\n"
                "\t\t\tsizeof(*sess->smmu.dev->dma_parms), GFP_KERNEL);\n"
                "\n"
                "\tdma_set_max_seg_size(sess->smmu.dev, DMA_BIT_MASK(32));",
                "\tif (!sess->smmu.dev->dma_parms) {\n"
                "\t\tsess->smmu.dev->dma_parms = devm_kzalloc(sess->smmu.dev,\n"
                "\t\t\tsizeof(*sess->smmu.dev->dma_parms), GFP_KERNEL);\n"
                "\t\tif (!sess->smmu.dev->dma_parms) {\n"
                "\t\t\terr = -ENOMEM;\n"
                "\t\t\tgoto bail;\n"
                "\t\t}\n"
                "\t}\n"
                "\n"
                "\tdma_set_max_seg_size(sess->smmu.dev, DMA_BIT_MASK(32));",
            ),
            (
                "\t\t\tfor (j = 1; j < sharedcb_count &&\n"
                "\t\t\t\t\tchan->sesscount < NUM_SESSIONS; j++) {\n"
                "\t\t\t\tchan->sesscount++;\n"
                "\t\t\t\tdup_sess = &chan->session[chan->sesscount];",
                "\t\t\tfor (j = 1; j < sharedcb_count &&\n"
                "\t\t\t\t\tchan->sesscount + 1 < NUM_SESSIONS; j++) {\n"
                "\t\t\t\tchan->sesscount++;\n"
                "\t\t\t\tdup_sess = &chan->session[chan->sesscount];",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(debugfs_global_file)) {\n"
                "\t\t\tpr_warn(\"Error: %s: %s: failed to create debugfs global file\\n\",\n"
                "\t\t\t\tcurrent->comm, __func__);\n"
                "\t\t\tdebugfs_global_file = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "bail:\n"
                "\treturn err;",
                "\t\tif (IS_ERR_OR_NULL(debugfs_global_file)) {\n"
                "\t\t\tpr_warn(\"Error: %s: %s: failed to create debugfs global file\\n\",\n"
                "\t\t\t\tcurrent->comm, __func__);\n"
                "\t\t\tdebugfs_global_file = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "bail:\n"
                "\tof_node_put(iommuspec.np);\n"
                "\treturn err;",
            ),
            # fastrpc_init_privileged_gids: negative errno
            (
                "\tgids = kcalloc(len, sizeof(u32), GFP_KERNEL);\n"
                "\tif (!gids) {\n"
                "\t\terr = ENOMEM;\n"
                "\t\tgoto bail;\n"
                "\t}",
                "\tgids = kcalloc(len, sizeof(u32), GFP_KERNEL);\n"
                "\tif (!gids) {\n"
                "\t\terr = -ENOMEM;\n"
                "\t\tgoto bail;\n"
                "\t}",
            ),
            # fastrpc_probe: do not propagate -1 on optional qcom,secure-domains failure
            (
                "\t\t\tif (!err)\n"
                "\t\t\t\tconfigure_secure_channels(secure_domains);\n"
                "\t\t\telse\n"
                "\t\t\t\tpr_info(\"adsprpc: unable to read the domain configuration from dts\\n\");",
                "\t\t\tif (!err) {\n"
                "\t\t\t\tconfigure_secure_channels(secure_domains);\n"
                "\t\t\t} else {\n"
                "\t\t\t\tpr_info(\"adsprpc: unable to read the domain configuration from dts\\n\");\n"
                "\t\t\t\terr = 0;\n"
                "\t\t\t}",
            ),
            # fastrpc_device_init / exit: preserve PTR_ERR, guard ERR_PTR unregister & NULL me->dev
            (
                "\tVERIFY(err, !IS_ERR_OR_NULL(me->secure_dev));\n"
                "\tif (err)\n"
                "\t\tgoto device_create_bail;",
                "\tVERIFY(err, !IS_ERR_OR_NULL(me->secure_dev));\n"
                "\tif (err) {\n"
                "\t\terr = IS_ERR(me->secure_dev) ?\n"
                "\t\t\tPTR_ERR(me->secure_dev) : -ENODEV;\n"
                "\t\tgoto device_create_bail;\n"
                "\t}",
            ),
            (
                "\t\tif (IS_ERR_OR_NULL(me->channel[i].handle))\n"
                "\t\t\tpr_warn(\"adsprpc: %s: SSR notifier register failed for %s with err %d\\n\",\n"
                "\t\t\t\t__func__, gcinfo[i].subsys,\n"
                "\t\t\t\tPTR_ERR(me->channel[i].handle));",
                "\t\tif (IS_ERR_OR_NULL(me->channel[i].handle)) {\n"
                "\t\t\tpr_warn(\"adsprpc: %s: SSR notifier register failed for %s with err %ld\\n\",\n"
                "\t\t\t\t__func__, gcinfo[i].subsys,\n"
                "\t\t\t\tPTR_ERR(me->channel[i].handle));\n"
                "\t\t\tme->channel[i].handle = NULL;\n"
                "\t\t}",
            ),
            (
                "\tfor (i = 0; i < NUM_CHANNELS; i++) {\n"
                "\t\tif (me->channel[i].handle)\n"
                "\t\t\tsubsys_notif_unregister_notifier(me->channel[i].handle,\n"
                "\t\t\t\t\t\t\t&me->channel[i].nb);\n"
                "\t}",
                "\tfor (i = 0; i < NUM_CHANNELS; i++) {\n"
                "\t\tif (!IS_ERR_OR_NULL(me->channel[i].handle))\n"
                "\t\t\tsubsys_notif_unregister_notifier(me->channel[i].handle,\n"
                "\t\t\t\t\t\t\t&me->channel[i].nb);\n"
                "\t}",
            ),
            (
                "\tfor (i = 0; i < NUM_CHANNELS; i++) {\n"
                "\t\tif (!gcinfo[i].name)\n"
                "\t\t\tcontinue;\n"
                "\t\tsubsys_notif_unregister_notifier(me->channel[i].handle,\n"
                "\t\t\t\t\t\t&me->channel[i].nb);\n"
                "\t}",
                "\tfor (i = 0; i < NUM_CHANNELS; i++) {\n"
                "\t\tif (!gcinfo[i].name || IS_ERR_OR_NULL(me->channel[i].handle))\n"
                "\t\t\tcontinue;\n"
                "\t\tsubsys_notif_unregister_notifier(me->channel[i].handle,\n"
                "\t\t\t\t\t\t&me->channel[i].nb);\n"
                "\t}",
            ),
            (
                "\tof_reserved_mem_device_release(me->dev);",
                "\tif (me->dev)\n"
                "\t\tof_reserved_mem_device_release(me->dev);",
            ),
        ],
    )

    # =========================================================================
    # 2. drivers/char/adsprpc_compat.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/char/adsprpc_compat.c",
        "/* COS17_R11_W1A_ADSPRPC_COMPAT_FIX */",
        "adsprpc_compat.c full 64-bit user-pointer writes, no_perf min-size check & domain err preservation",
        [
            (
                "\tif (cmd != COMPAT_FASTRPC_IOCTL_INVOKE) {\n"
                "\t\terr |= get_user(p, &inv32->fds);\n"
                "\t\terr |= put_user(p, (compat_uptr_t *)&inv->fds);\n"
                "\t}\n"
                "\terr |= put_user(NULL, &inv->attrs);\n"
                "\tif ((cmd == COMPAT_FASTRPC_IOCTL_INVOKE_ATTRS) ||\n"
                "\t\t(cmd == COMPAT_FASTRPC_IOCTL_INVOKE_CRC) ||\n"
                "\t\t(cmd == COMPAT_FASTRPC_IOCTL_INVOKE_PERF) ||\n"
                "\t\t(cmd == FASTRPC_INVOKE2_ASYNC)) {\n"
                "\t\terr |= get_user(p, &inv32->attrs);\n"
                "\t\terr |= put_user(p, (compat_uptr_t *)&inv->attrs);\n"
                "\t}\n"
                "\terr |= put_user(NULL, (compat_uptr_t __user **)&inv->crc);\n"
                "\tif ((cmd == COMPAT_FASTRPC_IOCTL_INVOKE_CRC) ||\n"
                "\t\t(cmd == COMPAT_FASTRPC_IOCTL_INVOKE_PERF)) {\n"
                "\t\terr |= get_user(p, &inv32->crc);\n"
                "\t\terr |= put_user(p, (compat_uptr_t __user *)&inv->crc);\n"
                "\t}\n"
                "\terr |= put_user(NULL, &inv->job);\n"
                "\tif (cmd == FASTRPC_INVOKE2_ASYNC) {\n"
                "\t\terr |= get_user(p, &inv32->job);\n"
                "\t\terr |= put_user(p, (compat_uptr_t __user *)&inv->job);\n"
                "\t}\n"
                "\terr |= put_user((compat_uptr_t)0, (compat_uptr_t __user *)&inv->perf_kernel);\n"
                "\terr |= put_user((compat_uptr_t)0, (compat_uptr_t __user *)&inv->perf_dsp);\n"
                "\tif ((cmd == COMPAT_FASTRPC_IOCTL_INVOKE_PERF) || (cmd == FASTRPC_INVOKE2_ASYNC)) {\n"
                "\t\terr |= get_user(k, &inv32->perf_kernel);\n"
                "\t\terr |= get_user(p, &inv32->perf_dsp);\n"
                "\t\terr |= put_user(k, (compat_uptr_t __user *)&inv->perf_kernel);\n"
                "\t\terr |= put_user(p, (compat_uptr_t __user *)&inv->perf_dsp);\n"
                "\t}",
                "\tif (cmd != COMPAT_FASTRPC_IOCTL_INVOKE) { /* COS17_R11_W1A_ADSPRPC_COMPAT_FIX */\n"
                "\t\terr |= get_user(p, &inv32->fds);\n"
                "\t\terr |= put_user((uintptr_t)p, (uintptr_t __user *)&inv->fds);\n"
                "\t}\n"
                "\terr |= put_user(NULL, &inv->attrs);\n"
                "\tif ((cmd == COMPAT_FASTRPC_IOCTL_INVOKE_ATTRS) ||\n"
                "\t\t(cmd == COMPAT_FASTRPC_IOCTL_INVOKE_CRC) ||\n"
                "\t\t(cmd == COMPAT_FASTRPC_IOCTL_INVOKE_PERF) ||\n"
                "\t\t(cmd == FASTRPC_INVOKE2_ASYNC)) {\n"
                "\t\terr |= get_user(p, &inv32->attrs);\n"
                "\t\terr |= put_user((uintptr_t)p, (uintptr_t __user *)&inv->attrs);\n"
                "\t}\n"
                "\terr |= put_user(NULL, &inv->crc);\n"
                "\tif ((cmd == COMPAT_FASTRPC_IOCTL_INVOKE_CRC) ||\n"
                "\t\t(cmd == COMPAT_FASTRPC_IOCTL_INVOKE_PERF)) {\n"
                "\t\terr |= get_user(p, &inv32->crc);\n"
                "\t\terr |= put_user((uintptr_t)p, (uintptr_t __user *)&inv->crc);\n"
                "\t}\n"
                "\terr |= put_user(NULL, &inv->job);\n"
                "\tif (cmd == FASTRPC_INVOKE2_ASYNC) {\n"
                "\t\terr |= get_user(p, &inv32->job);\n"
                "\t\terr |= put_user((uintptr_t)p, (uintptr_t __user *)&inv->job);\n"
                "\t}\n"
                "\terr |= put_user((uintptr_t)0, (uintptr_t __user *)&inv->perf_kernel);\n"
                "\terr |= put_user((uintptr_t)0, (uintptr_t __user *)&inv->perf_dsp);\n"
                "\tif ((cmd == COMPAT_FASTRPC_IOCTL_INVOKE_PERF) || (cmd == FASTRPC_INVOKE2_ASYNC)) {\n"
                "\t\terr |= get_user(k, &inv32->perf_kernel);\n"
                "\t\terr |= get_user(p, &inv32->perf_dsp);\n"
                "\t\terr |= put_user((uintptr_t)k, (uintptr_t __user *)&inv->perf_kernel);\n"
                "\t\terr |= put_user((uintptr_t)p, (uintptr_t __user *)&inv->perf_dsp);\n"
                "\t}",
            ),
            (
                "\t\tif (size < sizeof(struct compat_fastrpc_ioctl_invoke_async)) {\n"
                "\t\t\tlasync32_old = compat_ptr(pparam);\n"
                "\t\t\tVERIFY(err, 0 == compat_get_fastrpc_ioctl_invoke(lasync32,\n"
                "\t\t\t\t\tasyncinv_user, COMPAT_FASTRPC_IOCTL_INVOKE_CRC, sc));\n"
                "\t\t\tif (err)\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\terr |= put_user(NULL, &asyncinv_user->job);\n"
                "\t\t\terr |= get_user(p, &lasync32_old->job);\n"
                "\t\t\terr |= put_user(p, (compat_uptr_t __user *)&asyncinv_user->job);\n"
                "\t\t\terr |= put_user((compat_uptr_t)0,\n"
                "\t\t\t\t(compat_uptr_t __user *)&asyncinv_user->perf_kernel);\n"
                "\t\t\terr |= put_user((compat_uptr_t)0,\n"
                "\t\t\t\t(compat_uptr_t __user *)&asyncinv_user->perf_dsp);\n"
                "\t\t} else {",
                "\t\tif (size < sizeof(struct compat_fastrpc_ioctl_invoke_async)) {\n"
                "\t\t\tif (size < sizeof(struct compat_fastrpc_ioctl_invoke_async_no_perf)) {\n"
                "\t\t\t\terr = -EBADE;\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\t}\n"
                "\t\t\tlasync32_old = compat_ptr(pparam);\n"
                "\t\t\tVERIFY(err, 0 == compat_get_fastrpc_ioctl_invoke(lasync32,\n"
                "\t\t\t\t\tasyncinv_user, COMPAT_FASTRPC_IOCTL_INVOKE_CRC, sc));\n"
                "\t\t\tif (err)\n"
                "\t\t\t\tgoto bail;\n"
                "\t\t\terr |= get_user(p, &lasync32_old->job);\n"
                "\t\t\terr |= put_user((uintptr_t)p, (uintptr_t __user *)&asyncinv_user->job);\n"
                "\t\t\terr |= put_user((uintptr_t)0,\n"
                "\t\t\t\t(uintptr_t __user *)&asyncinv_user->perf_kernel);\n"
                "\t\t\terr |= put_user((uintptr_t)0,\n"
                "\t\t\t\t(uintptr_t __user *)&asyncinv_user->perf_dsp);\n"
                "\t\t} else {",
            ),
            (
                "\terr = get_user(u, &info32->domain);\n"
                "\terr |= put_user(u, &info->domain);\n"
                "\n"
                "\terr = get_user(u, &info32->attribute_ID);\n"
                "\terr |= put_user(u, &info->attribute_ID);",
                "\terr = get_user(u, &info32->domain);\n"
                "\terr |= put_user(u, &info->domain);\n"
                "\n"
                "\terr |= get_user(u, &info32->attribute_ID);\n"
                "\terr |= put_user(u, &info->attribute_ID);",
            ),
        ],
    )

    # =========================================================================
    # 3. drivers/char/rdbg.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/char/rdbg.c",
        "/* COS17_R11_W1A_RDBG_FIX */",
        "rdbg.c SMQ bounds/underflow, IRQ leaks, minor bounds, smem_state/node_name/exit teardown fixes",
        [
            # smq_blockmap_get: reject n == 0 / n > num_blocks and guard step/mark bounds
            (
                "\tstart = block_map->index_read;\n"
                "\n"
                "\tif (n == 1) {",
                "\tif (!n || n > block_map->num_blocks) /* COS17_R11_W1A_RDBG_FIX */\n"
                "\t\treturn SMQ_EBADPARM;\n"
                "\tstart = block_map->index_read;\n"
                "\n"
                "\tif (n == 1) {",
            ),
            (
                "\t\t\t\tif (found == n) {\n"
                "\t\t\t\t\t*block_index = mark;\n"
                "\t\t\t\t\tfor (i = 0; i < n; i++)\n"
                "\t\t\t\t\t\tblock_map->map[mark + i] =\n"
                "\t\t\t\t\t\t\t(uint8_t)(n - i);\n"
                "\t\t\t\t\tblock_map->index_read += block_map->map\n"
                "\t\t\t\t\t\t[block_map->index_read] - 1;\n"
                "\t\t\t\t\treturn SMQ_SUCCESS;\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tfound = 0;\n"
                "\t\t\t\tblock_map->index_read += block_map->map\n"
                "\t\t\t\t\t[block_map->index_read] - 1;\n"
                "\t\t\t\tmark = block_map->num_blocks;\n"
                "\t\t\t}",
                "\t\t\t\tif (found == n && mark + n <= block_map->num_blocks) {\n"
                "\t\t\t\t\t*block_index = mark;\n"
                "\t\t\t\t\tfor (i = 0; i < n; i++)\n"
                "\t\t\t\t\t\tblock_map->map[mark + i] =\n"
                "\t\t\t\t\t\t\t(uint8_t)(n - i);\n"
                "\t\t\t\t\tif (block_map->map[block_map->index_read])\n"
                "\t\t\t\t\t\tblock_map->index_read +=\n"
                "\t\t\t\t\t\t\tblock_map->map[block_map->index_read] - 1;\n"
                "\t\t\t\t\tblock_map->index_read %= block_map->num_blocks;\n"
                "\t\t\t\t\treturn SMQ_SUCCESS;\n"
                "\t\t\t\t}\n"
                "\t\t\t} else {\n"
                "\t\t\t\tuint8_t step = block_map->map[block_map->index_read];\n"
                "\n"
                "\t\t\t\tfound = 0;\n"
                "\t\t\t\tif (step)\n"
                "\t\t\t\t\tblock_map->index_read += step - 1;\n"
                "\t\t\t\tmark = block_map->num_blocks;\n"
                "\t\t\t}",
            ),
            # smq_blockmap_put: bounds-check i
            (
                "static void smq_blockmap_put(struct smq_block_map *block_map, uint32_t i)\n"
                "{\n"
                "\tuint32_t num_blocks = block_map->map[i];\n"
                "\n"
                "\twhile (num_blocks--) {\n"
                "\t\tblock_map->map[i] = 0;\n"
                "\t\ti++;\n"
                "\t}\n"
                "}",
                "static void smq_blockmap_put(struct smq_block_map *block_map, uint32_t i)\n"
                "{\n"
                "\tuint32_t num_blocks;\n"
                "\n"
                "\tif (i >= block_map->num_blocks)\n"
                "\t\treturn;\n"
                "\tnum_blocks = block_map->map[i];\n"
                "\twhile (num_blocks-- && i < block_map->num_blocks) {\n"
                "\t\tblock_map->map[i] = 0;\n"
                "\t\ti++;\n"
                "\t}\n"
                "}",
            ),
            # smq_receive: validate shared-memory index_sent_read and node->num_blocks
            (
                "\tnode = (struct smq_node *)(smq->out->sent + smq->in->s.index_sent_read);\n"
                "\tif (node->index_block >= smq->num_blocks) {\n"
                "\t\terr = SMQ_EBADPARM;\n"
                "\t\tgoto bail;\n"
                "\t}",
                "\tif (smq->in->s.index_sent_read >= smq->num_blocks) {\n"
                "\t\terr = SMQ_EBADPARM;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tnode = (struct smq_node *)(smq->out->sent + smq->in->s.index_sent_read);\n"
                "\tif (node->index_block >= smq->num_blocks ||\n"
                "\t\tnode->num_blocks == 0 ||\n"
                "\t\tnode->num_blocks > smq->num_blocks - node->index_block) {\n"
                "\t\terr = SMQ_EBADPARM;\n"
                "\t\tgoto bail;\n"
                "\t}",
            ),
            # smq_alloc_send: validate nsize, lock, shared-memory ring indices, and -EFAULT
            (
                "\tmutex_lock(smq->lock);\n"
                "\n"
                "\tif ((smq->in->s.init == SMQ_MAGIC_CONSUMER) &&",
                "\tif (nsize <= 0 || !smq->lock)\n"
                "\t\treturn SMQ_EBADPARM;\n"
                "\tmutex_lock(smq->lock);\n"
                "\n"
                "\tif ((smq->in->s.init == SMQ_MAGIC_CONSUMER) &&",
            ),
            (
                "\t\t\twhile (smq->out->s.index_free_read !=\n"
                "\t\t\t\tsmq->in->s.index_free_write) {\n"
                "\t\t\t\tnode = (struct smq_node *)(\n"
                "\t\t\t\t\tsmq->in->free +\n"
                "\t\t\t\t\tsmq->out->s.index_free_read);",
                "\t\t\twhile (smq->out->s.index_free_read !=\n"
                "\t\t\t\tsmq->in->s.index_free_write) {\n"
                "\t\t\t\tif (smq->out->s.index_free_read >= smq->num_blocks) {\n"
                "\t\t\t\t\terr = SMQ_EBADPARM;\n"
                "\t\t\t\t\tgoto bail;\n"
                "\t\t\t\t}\n"
                "\t\t\t\tnode = (struct smq_node *)(\n"
                "\t\t\t\t\tsmq->in->free +\n"
                "\t\t\t\t\tsmq->out->s.index_free_read);",
            ),
            (
                "\terr = copy_from_user((void *)pv, (void *)pcb, nsize);\n"
                "\tif (err != 0)\n"
                "\t\tgoto bail;\n"
                "\n"
                "\t((struct smq_node *)(smq->out->sent +",
                "\tif (copy_from_user((void *)pv, (void *)pcb, nsize) != 0) {\n"
                "\t\terr = -EFAULT;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tif (smq->out->s.index_sent_write >= smq->num_blocks) {\n"
                "\t\terr = SMQ_EBADPARM;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\t((struct smq_node *)(smq->out->sent +",
            ),
            # check_subsystem_debug_enabled: prevent signed/unsigned size underflow
            (
                "\tsize -= pb - (uint8_t *)pb_orig;\n"
                "\tnum_blocks = (int)((size - sizeof(struct smq_out_state) -\n"
                "\t\tsizeof(struct smq_in_state))/(SM_BLOCKSIZE +\n"
                "\t\tsizeof(struct smq_node) * 2));\n"
                "\tif (num_blocks <= 0) {\n"
                "\t\terr = SMQ_EBADPARM;",
                "\tif (size <= 0 || (size_t)(pb - (uint8_t *)pb_orig) >= (size_t)size) {\n"
                "\t\terr = SMQ_EBADPARM;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tsize -= pb - (uint8_t *)pb_orig;\n"
                "\tif ((size_t)size < sizeof(struct smq_out_state) +\n"
                "\t\t\tsizeof(struct smq_in_state)) {\n"
                "\t\terr = SMQ_EBADPARM;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tnum_blocks = (int)(((size_t)size - sizeof(struct smq_out_state) -\n"
                "\t\tsizeof(struct smq_in_state))/(SM_BLOCKSIZE +\n"
                "\t\tsizeof(struct smq_node) * 2));\n"
                "\tif (num_blocks <= 0) {\n"
                "\t\terr = SMQ_EBADPARM;",
            ),
            # smq_ctor: prevent signed/unsigned size underflow
            (
                "\tsize -= pb - (uint8_t *)pb_orig;\n"
                "\tnum_blocks = (int)((size - sizeof(struct smq_out_state) -\n"
                "\t\tsizeof(struct smq_in_state))/(SM_BLOCKSIZE +\n"
                "\t\tsizeof(struct smq_node) * 2));\n"
                "\tif (num_blocks <= 0) {\n"
                "\t\terr = SMQ_ENOMEMORY;",
                "\tif (size <= 0 || (size_t)(pb - (uint8_t *)pb_orig) >= (size_t)size) {\n"
                "\t\terr = SMQ_ENOMEMORY;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tsize -= pb - (uint8_t *)pb_orig;\n"
                "\tif ((size_t)size < sizeof(struct smq_out_state) +\n"
                "\t\t\tsizeof(struct smq_in_state)) {\n"
                "\t\terr = SMQ_ENOMEMORY;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tnum_blocks = (int)(((size_t)size - sizeof(struct smq_out_state) -\n"
                "\t\tsizeof(struct smq_in_state))/(SM_BLOCKSIZE +\n"
                "\t\tsizeof(struct smq_node) * 2));\n"
                "\tif (num_blocks <= 0) {\n"
                "\t\terr = SMQ_ENOMEMORY;",
            ),
            # send_interrupt_to_subsystem: guard smem_state and shift width
            (
                "\tval = (registers[offset]) ^ (BIT(rdbgdata->out.smem_bit+offset));\n"
                "\tqcom_smem_state_update_bits(rdbgdata->out.smem_state,\n"
                "\t\t\t\tBIT(rdbgdata->out.smem_bit+offset), val);\n"
                "\tregisters[offset] = val;\n"
                "\trdbgdata->gpio_out_offset = (offset + 1) % 32;",
                "\tif (IS_ERR_OR_NULL(rdbgdata->out.smem_state) ||\n"
                "\t    rdbgdata->out.smem_bit >= 32)\n"
                "\t\treturn;\n"
                "\tif (offset >= 32 - rdbgdata->out.smem_bit)\n"
                "\t\toffset = 0;\n"
                "\tval = (registers[offset]) ^ (BIT(rdbgdata->out.smem_bit+offset));\n"
                "\tqcom_smem_state_update_bits(rdbgdata->out.smem_state,\n"
                "\t\t\t\tBIT(rdbgdata->out.smem_bit+offset), val);\n"
                "\tregisters[offset] = val;\n"
                "\trdbgdata->gpio_out_offset = (offset + 1) % (32 - rdbgdata->out.smem_bit);",
            ),
            # rdbg_open: minor bounds, irq validity, free_irq in smq_bail
            (
                "\tdevice_id = MINOR(inode->i_rdev);\n"
                "\trdbgdata = &device->rdbg_data[device_id];",
                "\tdevice_id = MINOR(inode->i_rdev);\n"
                "\tif (device_id < 0 || device_id >= device->num_devices) {\n"
                "\t\terr = -ENODEV;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\trdbgdata = &device->rdbg_data[device_id];",
            ),
            (
                "\terr = request_threaded_irq(rdbgdata->in.irq_base_id, NULL,",
                "\tif (rdbgdata->in.irq_base_id <= 0) {\n"
                "\t\terr = -ENODEV;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\terr = request_threaded_irq(rdbgdata->in.irq_base_id, NULL,",
            ),
            (
                "smq_bail:\n"
                "\tsmq_dtor(&(rdbgdata->producer_smrb));\n"
                "\tsmq_dtor(&(rdbgdata->consumer_smrb));\n"
                "\tmutex_destroy(&rdbgdata->write_mutex);",
                "smq_bail:\n"
                "\tfree_irq(rdbgdata->in.irq_base_id, rdbgdata);\n"
                "\tsmq_dtor(&(rdbgdata->producer_smrb));\n"
                "\tsmq_dtor(&(rdbgdata->consumer_smrb));\n"
                "\tmutex_destroy(&rdbgdata->write_mutex);",
            ),
            # rdbg_release: minor bounds and free_irq
            (
                "\tdevice_id = MINOR(inode->i_rdev);\n"
                "\trdbgdata = &rdbgdevice->rdbg_data[device_id];\n"
                "\n"
                "\tif (rdbgdata->device_opened) {\n"
                "\t\tdev_dbg(rdbgdata->device, \"%s: Destroying %s.\\n\", __func__,\n"
                "\t\t\tproc_info[device_id].name);\n"
                "\t\trdbgdata->device_opened = false;\n"
                "\t\tcomplete(&(rdbgdata->work));",
                "\tdevice_id = MINOR(inode->i_rdev);\n"
                "\tif (device_id < 0 || device_id >= rdbgdevice->num_devices) {\n"
                "\t\terr = -ENODEV;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\trdbgdata = &rdbgdevice->rdbg_data[device_id];\n"
                "\n"
                "\tif (rdbgdata->device_opened) {\n"
                "\t\tdev_dbg(rdbgdata->device, \"%s: Destroying %s.\\n\", __func__,\n"
                "\t\t\tproc_info[device_id].name);\n"
                "\t\trdbgdata->device_opened = false;\n"
                "\t\tfree_irq(rdbgdata->in.irq_base_id, rdbgdata);\n"
                "\t\tcomplete(&(rdbgdata->work));",
            ),
            # rdbg_read: device_opened check, print actual smq_receive rc, nsize > 0, smq_free on EFAULT
            (
                "\tif (err) {\n"
                "\t\tdev_err(rdbgdata->device, \"%s: Error in wait\\n\", __func__);\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\tsmq_check_queue_reset(&(rdbgdata->consumer_smrb),\n"
                "\t\t&(rdbgdata->producer_smrb));\n"
                "\tif (smq_receive(&(rdbgdata->consumer_smrb), &p_sent_buffer,\n"
                "\t\t\t&nsize, &more) != SMQ_SUCCESS) {\n"
                "\t\tdev_err(rdbgdata->device, \"%s: Error in smq_recv(). Err code = %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\terr = -ENODATA;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tsize = ((size < nsize) ? size : nsize);\n"
                "\terr = copy_to_user(buf, p_sent_buffer, size);\n"
                "\tif (err != 0) {\n"
                "\t\tdev_err(rdbgdata->device, \"%s: Error in copy_to_user(). Err code = %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\terr = -ENODATA;\n"
                "\t\tgoto bail;\n"
                "\t}",
                "\tif (err) {\n"
                "\t\tdev_err(rdbgdata->device, \"%s: Error in wait\\n\", __func__);\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tif (!rdbgdata->device_opened) {\n"
                "\t\terr = -ENODEV;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\tsmq_check_queue_reset(&(rdbgdata->consumer_smrb),\n"
                "\t\t&(rdbgdata->producer_smrb));\n"
                "\terr = smq_receive(&(rdbgdata->consumer_smrb), &p_sent_buffer,\n"
                "\t\t\t&nsize, &more);\n"
                "\tif (err != SMQ_SUCCESS || nsize <= 0) {\n"
                "\t\tif (err == SMQ_SUCCESS && p_sent_buffer)\n"
                "\t\t\tsmq_free(&(rdbgdata->consumer_smrb), p_sent_buffer);\n"
                "\t\tdev_err(rdbgdata->device, \"%s: Error in smq_recv(). Err code = %d\\n\",\n"
                "\t\t\t__func__, err);\n"
                "\t\terr = -ENODATA;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\tsize = ((size < (size_t)nsize) ? size : (size_t)nsize);\n"
                "\tif (copy_to_user(buf, p_sent_buffer, size) != 0) {\n"
                "\t\tsmq_free(&(rdbgdata->consumer_smrb), p_sent_buffer);\n"
                "\t\tdev_err(rdbgdata->device, \"%s: Error in copy_to_user()\\n\",\n"
                "\t\t\t__func__);\n"
                "\t\terr = -EFAULT;\n"
                "\t\tgoto bail;\n"
                "\t}",
            ),
            # rdbg_write: check device_opened and size bounds
            (
                "\tif (!rdbgdata) {\n"
                "\t\tpr_err(\"Invalid argument\\n\");\n"
                "\t\terr = -EINVAL;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\tdo {",
                "\tif (!rdbgdata || !rdbgdata->device_opened || !size || size > INT_MAX) {\n"
                "\t\tpr_err(\"Invalid argument\\n\");\n"
                "\t\terr = -EINVAL;\n"
                "\t\tgoto bail;\n"
                "\t}\n"
                "\n"
                "\tdo {",
            ),
            # register_smp2p_out: clear ERR_PTR on failure
            (
                "\t\t\tif (IS_ERR_OR_NULL(gpio_info_ptr->smem_state))\n"
                "\t\t\t\tpr_err(\"rdbg: failed get smem state\\n\");",
                "\t\t\tif (IS_ERR_OR_NULL(gpio_info_ptr->smem_state)) {\n"
                "\t\t\t\tpr_err(\"rdbg: failed get smem state\\n\");\n"
                "\t\t\t\tgpio_info_ptr->smem_state = NULL;\n"
                "\t\t\t}",
            ),
            # rdbg_probe: add +1 for NUL terminator
            (
                "\tint max_len = strlen(rdbg_compatible_string) + strlen(\"xx-out\");",
                "\tint max_len = strlen(rdbg_compatible_string) + strlen(\"xx-out\") + 1;",
            ),
            # rdbg_init / rdbg_exit: fix unwind leaks, unregister all minors & platform_driver
            (
                "\terr = platform_driver_register(&rdbg_driver);\n"
                "\tif (err)\n"
                "\t\tgoto bail;\n"
                "\terr = alloc_chrdev_region(&rdbgdevice->dev_no, 0,\n"
                "\t\trdbgdevice->num_devices, \"rdbgctl\");\n"
                "\tif (err) {\n"
                "\t\tpr_err(\"Error in alloc_chrdev_region.\\n\");\n"
                "\t\tgoto data_bail;\n"
                "\t}",
                "\terr = platform_driver_register(&rdbg_driver);\n"
                "\tif (err)\n"
                "\t\tgoto data_bail;\n"
                "\terr = alloc_chrdev_region(&rdbgdevice->dev_no, 0,\n"
                "\t\trdbgdevice->num_devices, \"rdbgctl\");\n"
                "\tif (err) {\n"
                "\t\tpr_err(\"Error in alloc_chrdev_region.\\n\");\n"
                "\t\tgoto drv_bail;\n"
                "\t}",
            ),
            (
                "data_bail:\n"
                "\tkfree(rdbgdevice->rdbg_data);\n"
                "bail:\n"
                "\treturn err;",
                "drv_bail:\n"
                "\tplatform_driver_unregister(&rdbg_driver);\n"
                "data_bail:\n"
                "\tkfree(rdbgdevice->rdbg_data);\n"
                "\trdbgdevice->rdbg_data = NULL;\n"
                "bail:\n"
                "\treturn err;",
            ),
            (
                "\tfor (minor = 0; minor < rdbgdevice->num_devices; minor++) {\n"
                "\t\tif (rdbgdevice->rdbg_data[minor].device_initialized) {\n"
                "\t\t\tdevice_destroy(rdbgdevice->class,\n"
                "\t\t\t\tMKDEV(MAJOR(rdbgdevice->dev_no), minor));\n"
                "\t\t}\n"
                "\t}\n"
                "\tclass_destroy(rdbgdevice->class);\n"
                "\tcdev_del(&rdbgdevice->cdev);\n"
                "\tunregister_chrdev_region(rdbgdevice->dev_no, 1);\n"
                "\tkfree(rdbgdevice->rdbg_data);",
                "\tif (rdbgdevice->rdbg_data) {\n"
                "\t\tfor (minor = 0; minor < rdbgdevice->num_devices; minor++) {\n"
                "\t\t\tif (rdbgdevice->rdbg_data[minor].device_initialized) {\n"
                "\t\t\t\tdevice_destroy(rdbgdevice->class,\n"
                "\t\t\t\t\tMKDEV(MAJOR(rdbgdevice->dev_no), minor));\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t}\n"
                "\tclass_destroy(rdbgdevice->class);\n"
                "\tcdev_del(&rdbgdevice->cdev);\n"
                "\tunregister_chrdev_region(rdbgdevice->dev_no, rdbgdevice->num_devices);\n"
                "\tplatform_driver_unregister(&rdbg_driver);\n"
                "\tkfree(rdbgdevice->rdbg_data);\n"
                "\trdbgdevice->rdbg_data = NULL;",
            ),
        ],
    )

    # =========================================================================
    # 4. drivers/char/hw_random/msm_rng.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/char/hw_random/msm_rng.c",
        "/* COS17_R11_W1A_MSM_RNG_FIX */",
        "msm_rng.c static mutex, icc ERR_PTR/leak, remove/qrng TOCTOU UAF, device/class & init unwind fixes",
        [
            (
                "static struct mutex cached_rng_lock;",
                "static DEFINE_MUTEX(cached_rng_lock); /* COS17_R11_W1A_MSM_RNG_FIX */",
            ),
            (
                "\tcase QRNG_IOCTL_RESET_BUS_BANDWIDTH:\n"
                "\t\tpr_debug(\"calling msm_rng_bus_scale(LOW)\\n\");\n"
                "\t\tret = icc_set_bw(msm_rng_device_info.icc_path, 0, 0);",
                "\tcase QRNG_IOCTL_RESET_BUS_BANDWIDTH:\n"
                "\t\tif (!msm_rng_device_info.icc_path)\n"
                "\t\t\treturn -ENODEV;\n"
                "\t\tpr_debug(\"calling msm_rng_bus_scale(LOW)\\n\");\n"
                "\t\tret = icc_set_bw(msm_rng_device_info.icc_path, 0, 0);",
            ),
            (
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(&(msm_rng_dev->pdev)->dev,\n"
                "\t\t\t\t\"failed to enable clock in probe\\n\");\n"
                "\t\t\treturn -EPERM;\n"
                "\t\t}",
                "\t\tif (ret) {\n"
                "\t\t\tdev_err(&(msm_rng_dev->pdev)->dev,\n"
                "\t\t\t\t\"failed to enable clock in probe\\n\");\n"
                "\t\t\tif (msm_rng_dev->icc_path)\n"
                "\t\t\t\ticc_set_bw(msm_rng_dev->icc_path, 0, 0);\n"
                "\t\t\treturn -EPERM;\n"
                "\t\t}",
            ),
            (
                "\t\tmsm_rng_dev->icc_path = of_icc_get(&pdev->dev, \"data_path\");\n"
                "\t\tmsm_rng_device_info.icc_path = msm_rng_dev->icc_path;\n"
                "\t\tif (IS_ERR(msm_rng_dev->icc_path)) {\n"
                "\t\t\terror = PTR_ERR(msm_rng_dev->icc_path);\n"
                "\t\t\tdev_err(&pdev->dev, \"get icc path err %d\\n\", error);\n"
                "\t\t\tgoto err_icc_get;\n"
                "\t\t}",
                "\t\tmsm_rng_dev->icc_path = of_icc_get(&pdev->dev, \"data_path\");\n"
                "\t\tif (IS_ERR(msm_rng_dev->icc_path)) {\n"
                "\t\t\terror = PTR_ERR(msm_rng_dev->icc_path);\n"
                "\t\t\tmsm_rng_dev->icc_path = NULL;\n"
                "\t\t\tdev_err(&pdev->dev, \"get icc path err %d\\n\", error);\n"
                "\t\t\tgoto err_icc_get;\n"
                "\t\t}\n"
                "\t\tmsm_rng_device_info.icc_path = msm_rng_dev->icc_path;",
            ),
            (
                "\tif (configure_qrng) {\n"
                "\t\terror = msm_rng_enable_hw(msm_rng_dev);\n"
                "\t\tif (error)\n"
                "\t\t\tgoto err_icc_get;\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&msm_rng_dev->rng_lock);\n"
                "\tmutex_init(&cached_rng_lock);",
                "\tif (configure_qrng) {\n"
                "\t\terror = msm_rng_enable_hw(msm_rng_dev);\n"
                "\t\tif (error)\n"
                "\t\t\tgoto err_reg_hwrng;\n"
                "\t}\n"
                "\n"
                "\tmutex_init(&msm_rng_dev->rng_lock);",
            ),
            (
                "err_reg_hwrng:\n"
                "\tif (msm_rng_dev->icc_path)\n"
                "\t\ticc_put(msm_rng_dev->icc_path);",
                "err_reg_hwrng:\n"
                "\tmsm_rng_device_info.icc_path = NULL;\n"
                "\tif (msm_rng_dev->icc_path)\n"
                "\t\ticc_put(msm_rng_dev->icc_path);",
            ),
            (
                "\tunregister_chrdev(QRNG_IOC_MAGIC, DRIVER_NAME);\n"
                "\thwrng_unregister(&msm_rng);\n"
                "\tif (msm_rng_dev->prng_clk)\n"
                "\t\tclk_put(msm_rng_dev->prng_clk);\n"
                "\tiounmap(msm_rng_dev->base);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tif (msm_rng_dev->icc_path)\n"
                "\t\ticc_put(msm_rng_dev->icc_path);\n"
                "\n"
                "\tkzfree(msm_rng_dev);\n"
                "\tmsm_rng_dev_cached = NULL;",
                "\tmutex_lock(&cached_rng_lock);\n"
                "\tmsm_rng_dev_cached = NULL;\n"
                "\tmutex_unlock(&cached_rng_lock);\n"
                "\tmsm_rng_device_info.icc_path = NULL;\n"
                "\tif (msm_rng_class) {\n"
                "\t\tdevice_destroy(msm_rng_class, MKDEV(QRNG_IOC_MAGIC, 0));\n"
                "\t\tclass_destroy(msm_rng_class);\n"
                "\t\tmsm_rng_class = NULL;\n"
                "\t}\n"
                "\tunregister_chrdev(QRNG_IOC_MAGIC, DRIVER_NAME);\n"
                "\thwrng_unregister(&msm_rng);\n"
                "\tif (msm_rng_dev->prng_clk)\n"
                "\t\tclk_put(msm_rng_dev->prng_clk);\n"
                "\tiounmap(msm_rng_dev->base);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "\tif (msm_rng_dev->icc_path)\n"
                "\t\ticc_put(msm_rng_dev->icc_path);\n"
                "\n"
                "\tkzfree(msm_rng_dev);",
            ),
            (
                "\tsizeread = msm_rng_direct_read(msm_rng_dev_cached, rdata, dlen);\n"
                "\n"
                "\tif (sizeread == dlen)\n"
                "\t\trv = 0;",
                "\tif (!msm_rng_dev_cached) {\n"
                "\t\trv = -ENODEV;\n"
                "\t\tmutex_unlock(&cached_rng_lock);\n"
                "\t\tgoto err_exit;\n"
                "\t}\n"
                "\tsizeread = msm_rng_direct_read(msm_rng_dev_cached, rdata, dlen);\n"
                "\n"
                "\tif (sizeread >= 0 && (unsigned int)sizeread == dlen)\n"
                "\t\trv = 0;",
            ),
            (
                "\tret = crypto_register_rngs(rng_algs, ARRAY_SIZE(rng_algs));\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: crypto_register_algs error:%d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\tgoto err_exit;\n"
                "\t}",
                "\tret = crypto_register_rngs(rng_algs, ARRAY_SIZE(rng_algs));\n"
                "\tif (ret) {\n"
                "\t\tpr_err(\"%s: crypto_register_algs error:%d\\n\",\n"
                "\t\t\t__func__, ret);\n"
                "\t\tplatform_driver_unregister(&rng_driver);\n"
                "\t\tgoto err_exit;\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 5. drivers/crypto/msm/compat_qcedev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/crypto/msm/compat_qcedev.c",
        "/* COS17_R11_W1A_COMPAT_QCEDEV_FIX */",
        "compat_qcedev.c full 64-bit user-pointer writes, uninit use_pmem guard & error-path hygiene",
        [
            (
                "\tfor (i = 0; i < QCEDEV_MAX_BUFFERS; i++) {\n"
                "\t\terr |= get_user(vaddr, &vbuf32->src[i].vaddr);\n"
                "\t\terr |= put_user(vaddr,\n"
                "\t\t\t(compat_uptr_t __user *)&vbuf->src[i].vaddr);\n"
                "\t\terr |= get_user(len, &vbuf32->src[i].len);\n"
                "\t\terr |= put_user(len, &vbuf->src[i].len);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < QCEDEV_MAX_BUFFERS; i++) {\n"
                "\t\terr |= get_user(vaddr, &vbuf32->dst[i].vaddr);\n"
                "\t\terr |= put_user(vaddr,\n"
                "\t\t\t(compat_uptr_t __user *)&vbuf->dst[i].vaddr);",
                "\tfor (i = 0; i < QCEDEV_MAX_BUFFERS; i++) { /* COS17_R11_W1A_COMPAT_QCEDEV_FIX */\n"
                "\t\terr |= get_user(vaddr, &vbuf32->src[i].vaddr);\n"
                "\t\terr |= put_user((uintptr_t)vaddr,\n"
                "\t\t\t(uintptr_t __user *)&vbuf->src[i].vaddr);\n"
                "\t\terr |= get_user(len, &vbuf32->src[i].len);\n"
                "\t\terr |= put_user(len, &vbuf->src[i].len);\n"
                "\t}\n"
                "\n"
                "\tfor (i = 0; i < QCEDEV_MAX_BUFFERS; i++) {\n"
                "\t\terr |= get_user(vaddr, &vbuf32->dst[i].vaddr);\n"
                "\t\terr |= put_user((uintptr_t)vaddr,\n"
                "\t\t\t(uintptr_t __user *)&vbuf->dst[i].vaddr);",
            ),
            (
                "\terr = get_user(use_pmem, &data32->use_pmem);\n"
                "\terr |= put_user(use_pmem, &data->use_pmem);\n"
                "\n"
                "\tif (use_pmem)\n"
                "\t\terr |= compat_get_qcedev_pmem_info(&data32->pmem, &data->pmem);",
                "\terr = get_user(use_pmem, &data32->use_pmem);\n"
                "\tif (err)\n"
                "\t\treturn err;\n"
                "\terr |= put_user(use_pmem, &data->use_pmem);\n"
                "\n"
                "\tif (use_pmem)\n"
                "\t\terr |= compat_get_qcedev_pmem_info(&data32->pmem, &data->pmem);",
            ),
            (
                "\terr = get_user(use_pmem, &data->use_pmem);\n"
                "\terr |= put_user(use_pmem, &data32->use_pmem);\n"
                "\n"
                "\tif (use_pmem)\n"
                "\t\terr |= compat_put_qcedev_pmem_info(&data32->pmem, &data->pmem);",
                "\terr = get_user(use_pmem, &data->use_pmem);\n"
                "\tif (err)\n"
                "\t\treturn err;\n"
                "\terr |= put_user(use_pmem, &data32->use_pmem);\n"
                "\n"
                "\tif (use_pmem)\n"
                "\t\terr |= compat_put_qcedev_pmem_info(&data32->pmem, &data->pmem);",
            ),
            (
                "\tfor (i = 0; i < QCEDEV_MAX_BUFFERS; i++) {\n"
                "\t\terr |= get_user(vaddr, &data32->data[i].vaddr);\n"
                "\t\terr |= put_user(vaddr,\n"
                "\t\t\t(compat_uptr_t __user *)&data->data[i].vaddr);",
                "\tfor (i = 0; i < QCEDEV_MAX_BUFFERS; i++) {\n"
                "\t\terr |= get_user(vaddr, &data32->data[i].vaddr);\n"
                "\t\terr |= put_user((uintptr_t)vaddr,\n"
                "\t\t\t(uintptr_t __user *)&data->data[i].vaddr);",
            ),
            (
                "\terr |= get_user(authkey, &data32->authkey);\n"
                "\terr |= put_user(authkey, (compat_uptr_t __user *)&data->authkey);",
                "\terr |= get_user(authkey, &data32->authkey);\n"
                "\terr |= put_user((uintptr_t)authkey, (uintptr_t __user *)&data->authkey);",
            ),
            (
                "\t\tret = qcedev_ioctl(file, convert_cmd(cmd), (unsigned long)data);\n"
                "\t\terr = compat_put_qcedev_cipher_op_req(data32, data);\n"
                "\t\treturn ret ? ret : err;",
                "\t\tret = qcedev_ioctl(file, convert_cmd(cmd), (unsigned long)data);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\treturn compat_put_qcedev_cipher_op_req(data32, data);",
            ),
            (
                "\t\tret = qcedev_ioctl(file, convert_cmd(cmd), (unsigned long)data);\n"
                "\t\terr = compat_put_qcedev_sha_op_req(data32, data);\n"
                "\t\treturn ret ? ret : err;",
                "\t\tret = qcedev_ioctl(file, convert_cmd(cmd), (unsigned long)data);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\treturn compat_put_qcedev_sha_op_req(data32, data);",
            ),
            (
                "\t\tdata = compat_alloc_user_space(sizeof(*data));\n"
                "\t\tif (!data)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\terr = compat_xfer_qcedev_map_buf_req(data32, data, true);\n"
                "\t\tif (err)\n"
                "\t\t\treturn err;\n"
                "\n"
                "\t\tret = qcedev_ioctl(file, convert_cmd(cmd), (unsigned long)data);\n"
                "\t\terr = compat_xfer_qcedev_map_buf_req(data32, data, false);\n"
                "\t\treturn ret ? ret : err;",
                "\t\tdata = compat_alloc_user_space(sizeof(*data));\n"
                "\t\tif (!data)\n"
                "\t\t\treturn -EFAULT;\n"
                "\n"
                "\t\terr = compat_xfer_qcedev_map_buf_req(data32, data, true);\n"
                "\t\tif (err)\n"
                "\t\t\treturn err;\n"
                "\n"
                "\t\tret = qcedev_ioctl(file, convert_cmd(cmd), (unsigned long)data);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\treturn compat_xfer_qcedev_map_buf_req(data32, data, false);",
            ),
            (
                "\t\tdata = compat_alloc_user_space(sizeof(*data));\n"
                "\t\tif (!data)\n"
                "\t\t\treturn -EINVAL;\n"
                "\n"
                "\t\terr = compat_xfer_qcedev_unmap_buf_req(data32, data, true);\n"
                "\t\tif (err)\n"
                "\t\t\treturn err;\n"
                "\n"
                "\t\tret = qcedev_ioctl(file, convert_cmd(cmd), (unsigned long)data);\n"
                "\t\terr = compat_xfer_qcedev_unmap_buf_req(data32, data, false);\n"
                "\t\treturn ret ? ret : err;",
                "\t\tdata = compat_alloc_user_space(sizeof(*data));\n"
                "\t\tif (!data)\n"
                "\t\t\treturn -EFAULT;\n"
                "\n"
                "\t\terr = compat_xfer_qcedev_unmap_buf_req(data32, data, true);\n"
                "\t\tif (err)\n"
                "\t\t\treturn err;\n"
                "\n"
                "\t\tret = qcedev_ioctl(file, convert_cmd(cmd), (unsigned long)data);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\t\treturn compat_xfer_qcedev_unmap_buf_req(data32, data, false);",
            ),
        ],
    )

    # =========================================================================
    # 6. drivers/crypto/msm/qce50.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/crypto/msm/qce50.c",
        "/* COS17_R11_W1A_QCE50_FIX */",
        "qce50.c key/iv/iovec/SG bounds, 3DES direct key bug, req/DMA/iobase/timer leaks & IRQ rc fixes",
        [
            # count_sg / qce_dma_map_sg / qce_dma_unmap_sg: guard sg != NULL
            (
                "\tfor (i = 0; nbytes > 0; i++, sg = sg_next(sg))\n"
                "\t\tnbytes -= sg->length;",
                "\tfor (i = 0; nbytes > 0 && sg; i++, sg = sg_next(sg)) /* COS17_R11_W1A_QCE50_FIX */\n"
                "\t\tnbytes -= sg->length;",
            ),
            (
                "\tfor (i = 0; i < nents; ++i) {\n"
                "\t\tdma_map_sg(dev, sg, 1, direction);\n"
                "\t\tsg = sg_next(sg);\n"
                "\t}",
                "\tfor (i = 0; i < nents && sg; ++i) {\n"
                "\t\tdma_map_sg(dev, sg, 1, direction);\n"
                "\t\tsg = sg_next(sg);\n"
                "\t}",
            ),
            (
                "\tfor (i = 0; i < nents; ++i) {\n"
                "\t\tdma_unmap_sg(dev, sg, 1, direction);\n"
                "\t\tsg = sg_next(sg);\n"
                "\t}",
                "\tfor (i = 0; i < nents && sg; ++i) {\n"
                "\t\tdma_unmap_sg(dev, sg, 1, direction);\n"
                "\t\tsg = sg_next(sg);\n"
                "\t}",
            ),
            # _ce_setup_hash: validate authkey and authklen
            (
                "\t\t\tif (!use_pipe_key) {\n"
                "\t\t\t\t_byte_stream_to_net_words(mackey32,\n"
                "\t\t\t\t\t\tsreq->authkey,\n"
                "\t\t\t\t\t\tsreq->authklen);\n"
                "\t\t\t\tfor (i = 0; i < authk_size_in_word; i++, pce++)\n"
                "\t\t\t\t\tpce->data = mackey32[i];\n"
                "\t\t\t}",
                "\t\t\tif (!use_pipe_key) {\n"
                "\t\t\t\tif (!sreq->authkey || sreq->authklen > SHA_HMAC_KEY_SIZE)\n"
                "\t\t\t\t\treturn -EINVAL;\n"
                "\t\t\t\t_byte_stream_to_net_words(mackey32,\n"
                "\t\t\t\t\t\tsreq->authkey,\n"
                "\t\t\t\t\t\tsreq->authklen);\n"
                "\t\t\t\tfor (i = 0; i < authk_size_in_word; i++, pce++)\n"
                "\t\t\t\t\tpce->data = mackey32[i];\n"
                "\t\t\t}",
            ),
            # _ce_setup_aead: validate ivsize, key_size, authklen & non-NULL pointers
            (
                "\t_byte_stream_to_net_words(enciv32, q_req->iv, ivsize);\n"
                "\tpce = cmdlistinfo->encr_cntr_iv;\n"
                "\tfor (i = 0; i < enciv_in_word; i++, pce++)\n"
                "\t\tpce->data = enciv32[i];\n"
                "\n"
                "\t/*\n"
                "\t * write encr key\n"
                "\t * do not use  hw key or pipe key\n"
                "\t */\n"
                "\t_byte_stream_to_net_words(enckey32, q_req->enckey, key_size);",
                "\tif (!q_req->iv || ivsize > MAX_IV_LENGTH ||\n"
                "\t\t!q_req->enckey || key_size > MAX_CIPHER_KEY_SIZE * 2 ||\n"
                "\t\t!q_req->authkey || q_req->authklen > SHA_HMAC_KEY_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\t_byte_stream_to_net_words(enciv32, q_req->iv, ivsize);\n"
                "\tpce = cmdlistinfo->encr_cntr_iv;\n"
                "\tfor (i = 0; i < enciv_in_word; i++, pce++)\n"
                "\t\tpce->data = enciv32[i];\n"
                "\n"
                "\t/*\n"
                "\t * write encr key\n"
                "\t * do not use  hw key or pipe key\n"
                "\t */\n"
                "\t_byte_stream_to_net_words(enckey32, q_req->enckey, key_size);",
            ),
            # _ce_setup_cipher: validate key_size & enckey
            (
                "\tif (!use_pipe_key && !use_hw_key) {\n"
                "\t\t_byte_stream_to_net_words(enckey32, creq->enckey, key_size);\n"
                "\t\tenck_size_in_word = key_size/sizeof(uint32_t);\n"
                "\t}\n"
                "\n"
                "\tif ((creq->op == QCE_REQ_AEAD) && (creq->mode == QCE_MODE_CCM)) {",
                "\tif (!use_pipe_key && !use_hw_key) {\n"
                "\t\tif (!creq->enckey || key_size > MAX_CIPHER_KEY_SIZE * 2 ||\n"
                "\t\t\t(creq->mode == QCE_MODE_XTS &&\n"
                "\t\t\t ((creq->encklen & 1) || key_size > MAX_CIPHER_KEY_SIZE)))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t_byte_stream_to_net_words(enckey32, creq->enckey, key_size);\n"
                "\t\tenck_size_in_word = key_size/sizeof(uint32_t);\n"
                "\t}\n"
                "\n"
                "\tif ((creq->op == QCE_REQ_AEAD) && (creq->mode == QCE_MODE_CCM)) {",
            ),
            # _ce_setup_hash_direct: check hw/pipe key flags before reading authkey
            (
                "\t\t_byte_stream_to_net_words(mackey32, sreq->authkey,\n"
                "\t\t\t\t\t\tsreq->authklen);\n"
                "\n"
                "\t\t/* no more check for null key. use flag to check*/\n"
                "\n"
                "\t\tif ((sreq->flags & QCRYPTO_CTX_USE_HW_KEY) ==\n"
                "\t\t\t\t\tQCRYPTO_CTX_USE_HW_KEY) {\n"
                "\t\t\tuse_hw_key = true;\n"
                "\t\t} else if ((sreq->flags & QCRYPTO_CTX_USE_PIPE_KEY) ==\n"
                "\t\t\t\t\t\tQCRYPTO_CTX_USE_PIPE_KEY) {\n"
                "\t\t\tuse_pipe_key = true;\n"
                "\t\t} else {\n"
                "\t\t\t/* setup key */",
                "\t\t/* no more check for null key. use flag to check*/\n"
                "\n"
                "\t\tif ((sreq->flags & QCRYPTO_CTX_USE_HW_KEY) ==\n"
                "\t\t\t\t\tQCRYPTO_CTX_USE_HW_KEY) {\n"
                "\t\t\tuse_hw_key = true;\n"
                "\t\t} else if ((sreq->flags & QCRYPTO_CTX_USE_PIPE_KEY) ==\n"
                "\t\t\t\t\t\tQCRYPTO_CTX_USE_PIPE_KEY) {\n"
                "\t\t\tuse_pipe_key = true;\n"
                "\t\t} else {\n"
                "\t\t\tif (!sreq->authkey || sreq->authklen > SHA_HMAC_KEY_SIZE)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t_byte_stream_to_net_words(mackey32, sreq->authkey,\n"
                "\t\t\t\t\t\tsreq->authklen);\n"
                "\t\t\t/* setup key */",
            ),
            # _ce_setup_aead_direct: validate ivsize, key_size, authklen & non-NULL pointers
            (
                "\t/* write CNTR0_IV0_REG */\n"
                "\tif (q_req->mode !=  QCE_MODE_ECB) {\n"
                "\t\t_byte_stream_to_net_words(enciv32, q_req->iv, ivsize);",
                "\tif ((q_req->mode != QCE_MODE_ECB && (!q_req->iv || ivsize > MAX_IV_LENGTH)) ||\n"
                "\t\t!q_req->enckey || key_size > MAX_CIPHER_KEY_SIZE * 2 ||\n"
                "\t\t!q_req->authkey || q_req->authklen > SHA_HMAC_KEY_SIZE)\n"
                "\t\treturn -EINVAL;\n"
                "\t/* write CNTR0_IV0_REG */\n"
                "\tif (q_req->mode !=  QCE_MODE_ECB) {\n"
                "\t\t_byte_stream_to_net_words(enciv32, q_req->iv, ivsize);",
            ),
            # _ce_setup_cipher_direct: validate key_size/enckey & ivsize, fix 3DES key loop bug
            (
                "\tif (!use_pipe_key && !use_hw_key) {\n"
                "\t\t_byte_stream_to_net_words(enckey32, creq->enckey, key_size);\n"
                "\t\tenck_size_in_word = key_size/sizeof(uint32_t);\n"
                "\t}\n"
                "\tif ((creq->op == QCE_REQ_AEAD) && (creq->mode == QCE_MODE_CCM)) {",
                "\tif (!use_pipe_key && !use_hw_key) {\n"
                "\t\tif (!creq->enckey || key_size > MAX_CIPHER_KEY_SIZE * 2 ||\n"
                "\t\t\t(creq->mode == QCE_MODE_XTS &&\n"
                "\t\t\t ((creq->encklen & 1) || key_size > MAX_CIPHER_KEY_SIZE)))\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t_byte_stream_to_net_words(enckey32, creq->enckey, key_size);\n"
                "\t\tenck_size_in_word = key_size/sizeof(uint32_t);\n"
                "\t}\n"
                "\tif ((creq->op == QCE_REQ_AEAD) && (creq->mode == QCE_MODE_CCM)) {",
            ),
            (
                "\t\tif (creq->mode !=  QCE_MODE_ECB) {\n"
                "\t\t\tencr_cfg = pce_dev->reg.encr_cfg_des_cbc;\n"
                "\t\t\t_byte_stream_to_net_words(enciv32, creq->iv, ivsize);",
                "\t\tif (creq->mode !=  QCE_MODE_ECB) {\n"
                "\t\t\tif (!creq->iv || ivsize > MAX_IV_LENGTH)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tencr_cfg = pce_dev->reg.encr_cfg_des_cbc;\n"
                "\t\t\t_byte_stream_to_net_words(enciv32, creq->iv, ivsize);",
            ),
            (
                "\t\tif (creq->mode !=  QCE_MODE_ECB) {\n"
                "\t\t\t_byte_stream_to_net_words(enciv32, creq->iv, ivsize);\n"
                "\t\t\tQCE_WRITE_REG(enciv32[0], pce_dev->iobase +\n"
                "\t\t\t\t\t\tCRYPTO_CNTR0_IV0_REG);\n"
                "\t\t\tQCE_WRITE_REG(enciv32[1], pce_dev->iobase +\n"
                "\t\t\t\t\t\tCRYPTO_CNTR1_IV1_REG);\n"
                "\t\t\tencr_cfg = pce_dev->reg.encr_cfg_3des_cbc;\n"
                "\t\t} else {\n"
                "\t\t\tencr_cfg = pce_dev->reg.encr_cfg_3des_ecb;\n"
                "\t\t}\n"
                "\t\tif (!use_hw_key) {\n"
                "\t\t\t/* write encr key */\n"
                "\t\t\tfor (i = 0; i < 6; i++)\n"
                "\t\t\t\tQCE_WRITE_REG(enckey32[0], (pce_dev->iobase +",
                "\t\tif (creq->mode !=  QCE_MODE_ECB) {\n"
                "\t\t\tif (!creq->iv || ivsize > MAX_IV_LENGTH)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\t_byte_stream_to_net_words(enciv32, creq->iv, ivsize);\n"
                "\t\t\tQCE_WRITE_REG(enciv32[0], pce_dev->iobase +\n"
                "\t\t\t\t\t\tCRYPTO_CNTR0_IV0_REG);\n"
                "\t\t\tQCE_WRITE_REG(enciv32[1], pce_dev->iobase +\n"
                "\t\t\t\t\t\tCRYPTO_CNTR1_IV1_REG);\n"
                "\t\t\tencr_cfg = pce_dev->reg.encr_cfg_3des_cbc;\n"
                "\t\t} else {\n"
                "\t\t\tencr_cfg = pce_dev->reg.encr_cfg_3des_ecb;\n"
                "\t\t}\n"
                "\t\tif (!use_hw_key) {\n"
                "\t\t\t/* write encr key */\n"
                "\t\t\tfor (i = 0; i < 6; i++)\n"
                "\t\t\t\tQCE_WRITE_REG(enckey32[i], (pce_dev->iobase +",
            ),
            # _qce_sps_add_cmd: check iovec_count >= QCE_MAX_NUM_DSCR BEFORE writing
            (
                "\tdma_addr_t  paddr = GET_PHYS_ADDR(cmdptr->cmdlist);\n"
                "\tstruct sps_iovec *iovec = sps_bam_pipe->iovec +\n"
                "\t\t\t\t\tsps_bam_pipe->iovec_count;\n"
                "\tiovec->size = cmdptr->size;\n"
                "\tiovec->addr = SPS_GET_LOWER_ADDR(paddr);\n"
                "\tiovec->flags = SPS_GET_UPPER_ADDR(paddr) | SPS_IOVEC_FLAG_CMD | flag;\n"
                "\tsps_bam_pipe->iovec_count++;\n"
                "\tif (sps_bam_pipe->iovec_count >= QCE_MAX_NUM_DSCR) {\n"
                "\t\tpr_err(\"Num of descrptor %d exceed max (%d)\\n\",\n"
                "\t\t\tsps_bam_pipe->iovec_count, (uint32_t)QCE_MAX_NUM_DSCR);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}",
                "\tdma_addr_t  paddr = GET_PHYS_ADDR(cmdptr->cmdlist);\n"
                "\tstruct sps_iovec *iovec;\n"
                "\n"
                "\tif (sps_bam_pipe->iovec_count >= QCE_MAX_NUM_DSCR) {\n"
                "\t\tpr_err(\"Num of descrptor %d exceed max (%d)\\n\",\n"
                "\t\t\tsps_bam_pipe->iovec_count, (uint32_t)QCE_MAX_NUM_DSCR);\n"
                "\t\treturn -ENOMEM;\n"
                "\t}\n"
                "\tiovec = sps_bam_pipe->iovec + sps_bam_pipe->iovec_count;\n"
                "\tiovec->size = cmdptr->size;\n"
                "\tiovec->addr = SPS_GET_LOWER_ADDR(paddr);\n"
                "\tiovec->flags = SPS_GET_UPPER_ADDR(paddr) | SPS_IOVEC_FLAG_CMD | flag;\n"
                "\tsps_bam_pipe->iovec_count++;",
            ),
            # qce_sps_init_ep_conn: disconnect pipe if sps_register_event fails
            (
                "\t\trc = sps_register_event(ep->pipe, sps_event);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"Producer callback registration failed rc=%d\\n\",\n"
                "\t\t\t\t\t\t\t\t\trc);\n"
                "\t\t\tgoto sps_connect_err;\n"
                "\t\t}",
                "\t\trc = sps_register_event(ep->pipe, sps_event);\n"
                "\t\tif (rc) {\n"
                "\t\t\tpr_err(\"Producer callback registration failed rc=%d\\n\",\n"
                "\t\t\t\t\t\t\t\t\trc);\n"
                "\t\t\tgoto sps_reg_err;\n"
                "\t\t}",
            ),
            (
                "sps_connect_err:\n"
                "\tdma_free_coherent(pce_dev->pdev,",
                "sps_reg_err:\n"
                "\tsps_disconnect(sps_pipe_info);\n"
                "sps_connect_err:\n"
                "\tdma_free_coherent(pce_dev->pdev,",
            ),
            # _sps_producer_callback: remove tautological unsigned < 0
            (
                "\tif (req_info < 0 || req_info >= MAX_QCE_ALLOC_BAM_REQ) {",
                "\tif (req_info >= MAX_QCE_ALLOC_BAM_REQ) {",
            ),
            # _setup_cipher_aes_cmdlistptrs: don't overwrite auth_seg_size with auth_seg_start
            (
                "\t\tqce_add_cmd_element(pdev, &ce_vaddr, CRYPTO_AUTH_SEG_START_REG,\n"
                "\t\t\t\t\t\t0, &pcl_info->auth_seg_size);",
                "\t\tqce_add_cmd_element(pdev, &ce_vaddr, CRYPTO_AUTH_SEG_START_REG,\n"
                "\t\t\t\t\t\t0, NULL);",
            ),
            # _qce_aead_ccm_req: underflow/overflow guards & unmap DMA on cmdlistinfo == NULL
            (
                "\ttotallen_in = areq->cryptlen + q_req->assoclen;\n"
                "\tif (q_req->dir == QCE_ENCRYPT) {\n"
                "\t\tq_req->cryptlen = areq->cryptlen;\n"
                "\t\tout_len = areq->cryptlen + authsize;\n"
                "\t\thw_pad_out = ALIGN(authsize, ce_burst_size) - authsize;\n"
                "\t} else {\n"
                "\t\tq_req->cryptlen = areq->cryptlen - authsize;\n"
                "\t\tout_len = q_req->cryptlen;\n"
                "\t\thw_pad_out = authsize;\n"
                "\t}",
                "\tif (areq->cryptlen > UINT_MAX - q_req->assoclen ||\n"
                "\t\tareq->cryptlen > UINT_MAX - areq->assoclen ||\n"
                "\t\t(q_req->dir == QCE_ENCRYPT && areq->cryptlen > UINT_MAX - authsize) ||\n"
                "\t\t(q_req->dir != QCE_ENCRYPT && areq->cryptlen < authsize)) {\n"
                "\t\tqce_free_req_info(pce_dev, req_info, false);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\ttotallen_in = areq->cryptlen + q_req->assoclen;\n"
                "\tif (q_req->dir == QCE_ENCRYPT) {\n"
                "\t\tq_req->cryptlen = areq->cryptlen;\n"
                "\t\tout_len = areq->cryptlen + authsize;\n"
                "\t\thw_pad_out = ALIGN(authsize, ce_burst_size) - authsize;\n"
                "\t} else {\n"
                "\t\tq_req->cryptlen = areq->cryptlen - authsize;\n"
                "\t\tout_len = q_req->cryptlen;\n"
                "\t\thw_pad_out = authsize;\n"
                "\t}\n"
                "\tif (out_len > UINT_MAX - areq->assoclen) {\n"
                "\t\tqce_free_req_info(pce_dev, req_info, false);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            (
                "\t\tif (cmdlistinfo == NULL) {\n"
                "\t\t\tpr_err(\"Unsupported cipher algorithm %d, mode %d\\n\",\n"
                "\t\t\t\t\t\tq_req->alg, q_req->mode);\n"
                "\t\t\tqce_free_req_info(pce_dev, req_info, false);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
                "\t\tif (cmdlistinfo == NULL) {\n"
                "\t\t\tpr_err(\"Unsupported cipher algorithm %d, mode %d\\n\",\n"
                "\t\t\t\t\t\tq_req->alg, q_req->mode);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto bad;\n"
                "\t\t}",
            ),
            # _qce_resume: return rc if sps_connect fails
            (
                "\trc = sps_connect(sps_pipe_info, sps_connect_info);\n"
                "\tif (rc)\n"
                "\t\tpr_err(\"sps_connect() fail pipe_handle=0x%lx, rc = %d\\n\",\n"
                "\t\t\t(uintptr_t)sps_pipe_info, rc);",
                "\trc = sps_connect(sps_pipe_info, sps_connect_info);\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"sps_connect() fail pipe_handle=0x%lx, rc = %d\\n\",\n"
                "\t\t\t(uintptr_t)sps_pipe_info, rc);\n"
                "\t\tsps_disconnect(pce_dev->ce_bam_info.consumer.pipe);\n"
                "\t\treturn rc;\n"
                "\t}",
            ),
            (
                "\trc = sps_register_event(sps_pipe_info,\n"
                "\t\t\t\t\t&pce_dev->ce_bam_info.producer.event);\n"
                "\tif (rc)\n"
                "\t\tpr_err(\"Producer callback registration failed rc = %d\\n\", rc);",
                "\trc = sps_register_event(sps_pipe_info,\n"
                "\t\t\t\t\t&pce_dev->ce_bam_info.producer.event);\n"
                "\tif (rc) {\n"
                "\t\tpr_err(\"Producer callback registration failed rc = %d\\n\", rc);\n"
                "\t\tsps_disconnect(sps_pipe_info);\n"
                "\t\tsps_disconnect(pce_dev->ce_bam_info.consumer.pipe);\n"
                "\t}",
            ),
            # qce_aead_req: underflow check & free req_info on integer overflow
            (
                "\tif (q_req->dir == QCE_ENCRYPT)\n"
                "\t\tq_req->cryptlen = areq->cryptlen;\n"
                "\telse\n"
                "\t\tq_req->cryptlen = areq->cryptlen - authsize;\n"
                "\n"
                "\tif (q_req->cryptlen > UINT_MAX - areq->assoclen) {\n"
                "\t\tpr_err(\"Integer overflow on total aead req length.\\n\");\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
                "\tif (q_req->dir == QCE_ENCRYPT) {\n"
                "\t\tq_req->cryptlen = areq->cryptlen;\n"
                "\t} else {\n"
                "\t\tif (areq->cryptlen < authsize) {\n"
                "\t\t\tqce_free_req_info(pce_dev, req_info, false);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}\n"
                "\t\tq_req->cryptlen = areq->cryptlen - authsize;\n"
                "\t}\n"
                "\n"
                "\tif (q_req->cryptlen > UINT_MAX - areq->assoclen) {\n"
                "\t\tpr_err(\"Integer overflow on total aead req length.\\n\");\n"
                "\t\tqce_free_req_info(pce_dev, req_info, false);\n"
                "\t\treturn -EINVAL;\n"
                "\t}",
            ),
            # qce_ablk_cipher_req & qce_process_sha_req: unmap DMA on cmdlistinfo == NULL
            (
                "\t\tif (cmdlistinfo == NULL) {\n"
                "\t\t\tpr_err(\"Unsupported cipher algorithm %d, mode %d\\n\",\n"
                "\t\t\t\t\t\tc_req->alg, c_req->mode);\n"
                "\t\t\tqce_free_req_info(pce_dev, req_info, false);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
                "\t\tif (cmdlistinfo == NULL) {\n"
                "\t\t\tpr_err(\"Unsupported cipher algorithm %d, mode %d\\n\",\n"
                "\t\t\t\t\t\tc_req->alg, c_req->mode);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto bad;\n"
                "\t\t}",
            ),
            (
                "\t\tif (cmdlistinfo == NULL) {\n"
                "\t\t\tpr_err(\"Unsupported hash algorithm %d\\n\", sreq->alg);\n"
                "\t\t\tqce_free_req_info(pce_dev, req_info, false);\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\t}",
                "\t\tif (cmdlistinfo == NULL) {\n"
                "\t\t\tpr_err(\"Unsupported hash algorithm %d\\n\", sreq->alg);\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto bad;\n"
                "\t\t}",
            ),
            # qce_f8_req: dma_mapping_error & _qce_sps_add_* rc checks
            (
                "\tpreq_info->phy_ota_src = dma_map_single(pce_dev->pdev,\n"
                "\t\t\t\t\treq->data_in, req->data_len,\n"
                "\t\t\t\t\t(req->data_in == req->data_out) ?\n"
                "\t\t\t\t\tDMA_BIDIRECTIONAL : DMA_TO_DEVICE);\n"
                "\n"
                "\t/* F8 cipher output     */\n"
                "\tif (req->data_in != req->data_out) {\n"
                "\t\tdst = dma_map_single(pce_dev->pdev, req->data_out,\n"
                "\t\t\t\treq->data_len, DMA_FROM_DEVICE);\n"
                "\t\tpreq_info->phy_ota_dst = dst;\n"
                "\t} else {",
                "\tpreq_info->phy_ota_src = dma_map_single(pce_dev->pdev,\n"
                "\t\t\t\t\treq->data_in, req->data_len,\n"
                "\t\t\t\t\t(req->data_in == req->data_out) ?\n"
                "\t\t\t\t\tDMA_BIDIRECTIONAL : DMA_TO_DEVICE);\n"
                "\tif (dma_mapping_error(pce_dev->pdev, preq_info->phy_ota_src)) {\n"
                "\t\tpreq_info->phy_ota_src = 0;\n"
                "\t\tpreq_info->phy_ota_dst = 0;\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto bad;\n"
                "\t}\n"
                "\n"
                "\t/* F8 cipher output     */\n"
                "\tif (req->data_in != req->data_out) {\n"
                "\t\tdst = dma_map_single(pce_dev->pdev, req->data_out,\n"
                "\t\t\t\treq->data_len, DMA_FROM_DEVICE);\n"
                "\t\tif (dma_mapping_error(pce_dev->pdev, dst)) {\n"
                "\t\t\tpreq_info->phy_ota_dst = 0;\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto bad;\n"
                "\t\t}\n"
                "\t\tpreq_info->phy_ota_dst = dst;\n"
                "\t} else {",
            ),
            (
                "\tif (pce_dev->support_cmd_dscr)\n"
                "\t\t_qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_LOCK, cmdlistinfo,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\n"
                "\t_qce_sps_add_data((uint32_t)preq_info->phy_ota_src, req->data_len,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\n"
                "\t_qce_set_flag(&pce_sps_data->in_transfer,\n"
                "\t\t\tSPS_IOVEC_FLAG_EOT|SPS_IOVEC_FLAG_NWD);\n"
                "\n"
                "\t_qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_UNLOCK,\n"
                "\t\t\t&pce_sps_data->cmdlistptr.unlock_all_pipes,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\n"
                "\t_qce_sps_add_data((uint32_t)dst, req->data_len,\n"
                "\t\t\t\t\t&pce_sps_data->out_transfer);\n"
                "\n"
                "\t_qce_sps_add_data(GET_PHYS_ADDR(pce_sps_data->result_dump),\n"
                "\t\t\t\t\tCRYPTO_RESULT_DUMP_SIZE,\n"
                "\t\t\t\t\t  &pce_sps_data->out_transfer);",
                "\tif (pce_dev->support_cmd_dscr) {\n"
                "\t\trc = _qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_LOCK, cmdlistinfo,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\t\tif (rc)\n"
                "\t\t\tgoto bad;\n"
                "\t}\n"
                "\trc = _qce_sps_add_data((uint32_t)preq_info->phy_ota_src, req->data_len,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\tif (rc)\n"
                "\t\tgoto bad;\n"
                "\t_qce_set_flag(&pce_sps_data->in_transfer,\n"
                "\t\t\tSPS_IOVEC_FLAG_EOT|SPS_IOVEC_FLAG_NWD);\n"
                "\trc = _qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_UNLOCK,\n"
                "\t\t\t&pce_sps_data->cmdlistptr.unlock_all_pipes,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\tif (rc)\n"
                "\t\tgoto bad;\n"
                "\trc = _qce_sps_add_data((uint32_t)dst, req->data_len,\n"
                "\t\t\t\t\t&pce_sps_data->out_transfer);\n"
                "\tif (rc)\n"
                "\t\tgoto bad;\n"
                "\trc = _qce_sps_add_data(GET_PHYS_ADDR(pce_sps_data->result_dump),\n"
                "\t\t\t\t\tCRYPTO_RESULT_DUMP_SIZE,\n"
                "\t\t\t\t\t  &pce_sps_data->out_transfer);\n"
                "\tif (rc)\n"
                "\t\tgoto bad;",
            ),
            # qce_f8_multi_pkt_req: mul overflow, dma_mapping_error, _qce_sps_add_* rc, safe bad:
            (
                "\ttotal = num_pkt *  req->data_len;\n"
                "\n"
                "\t/* F8 cipher input       */\n"
                "\tpreq_info->phy_ota_src = dma_map_single(pce_dev->pdev,\n"
                "\t\t\t\treq->data_in, total,\n"
                "\t\t\t\t(req->data_in == req->data_out) ?\n"
                "\t\t\t\tDMA_BIDIRECTIONAL : DMA_TO_DEVICE);\n"
                "\n"
                "\t/* F8 cipher output      */\n"
                "\tif (req->data_in != req->data_out) {\n"
                "\t\tdst = dma_map_single(pce_dev->pdev, req->data_out, total,\n"
                "\t\t\t\t\t\tDMA_FROM_DEVICE);\n"
                "\t\tpreq_info->phy_ota_dst = dst;\n"
                "\t} else {",
                "\ttotal = (uint32_t)num_pkt * (uint32_t)req->data_len;\n"
                "\tif (!total) {\n"
                "\t\tqce_free_req_info(pce_dev, req_info, false);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\n"
                "\t/* F8 cipher input       */\n"
                "\tpreq_info->phy_ota_src = dma_map_single(pce_dev->pdev,\n"
                "\t\t\t\treq->data_in, total,\n"
                "\t\t\t\t(req->data_in == req->data_out) ?\n"
                "\t\t\t\tDMA_BIDIRECTIONAL : DMA_TO_DEVICE);\n"
                "\tif (dma_mapping_error(pce_dev->pdev, preq_info->phy_ota_src)) {\n"
                "\t\tpreq_info->phy_ota_src = 0;\n"
                "\t\tpreq_info->phy_ota_dst = 0;\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto bad;\n"
                "\t}\n"
                "\n"
                "\t/* F8 cipher output      */\n"
                "\tif (req->data_in != req->data_out) {\n"
                "\t\tdst = dma_map_single(pce_dev->pdev, req->data_out, total,\n"
                "\t\t\t\t\t\tDMA_FROM_DEVICE);\n"
                "\t\tif (dma_mapping_error(pce_dev->pdev, dst)) {\n"
                "\t\t\tpreq_info->phy_ota_dst = 0;\n"
                "\t\t\trc = -ENOMEM;\n"
                "\t\t\tgoto bad;\n"
                "\t\t}\n"
                "\t\tpreq_info->phy_ota_dst = dst;\n"
                "\t} else {",
            ),
            (
                "\tif (pce_dev->support_cmd_dscr)\n"
                "\t\t_qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_LOCK, cmdlistinfo,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\n"
                "\t_qce_sps_add_data((uint32_t)preq_info->phy_ota_src, total,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\t_qce_set_flag(&pce_sps_data->in_transfer,\n"
                "\t\t\t\tSPS_IOVEC_FLAG_EOT|SPS_IOVEC_FLAG_NWD);\n"
                "\n"
                "\t_qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_UNLOCK,\n"
                "\t\t\t&pce_sps_data->cmdlistptr.unlock_all_pipes,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\n"
                "\t_qce_sps_add_data((uint32_t)dst, total,\n"
                "\t\t\t\t\t&pce_sps_data->out_transfer);\n"
                "\n"
                "\t_qce_sps_add_data(GET_PHYS_ADDR(pce_sps_data->result_dump),\n"
                "\t\t\t\t\tCRYPTO_RESULT_DUMP_SIZE,\n"
                "\t\t\t\t\t  &pce_sps_data->out_transfer);",
                "\tif (pce_dev->support_cmd_dscr) {\n"
                "\t\trc = _qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_LOCK, cmdlistinfo,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\t\tif (rc)\n"
                "\t\t\tgoto bad;\n"
                "\t}\n"
                "\trc = _qce_sps_add_data((uint32_t)preq_info->phy_ota_src, total,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\tif (rc)\n"
                "\t\tgoto bad;\n"
                "\t_qce_set_flag(&pce_sps_data->in_transfer,\n"
                "\t\t\t\tSPS_IOVEC_FLAG_EOT|SPS_IOVEC_FLAG_NWD);\n"
                "\trc = _qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_UNLOCK,\n"
                "\t\t\t&pce_sps_data->cmdlistptr.unlock_all_pipes,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\tif (rc)\n"
                "\t\tgoto bad;\n"
                "\trc = _qce_sps_add_data((uint32_t)dst, total,\n"
                "\t\t\t\t\t&pce_sps_data->out_transfer);\n"
                "\tif (rc)\n"
                "\t\tgoto bad;\n"
                "\trc = _qce_sps_add_data(GET_PHYS_ADDR(pce_sps_data->result_dump),\n"
                "\t\t\t\t\tCRYPTO_RESULT_DUMP_SIZE,\n"
                "\t\t\t\t\t  &pce_sps_data->out_transfer);\n"
                "\tif (rc)\n"
                "\t\tgoto bad;",
            ),
            (
                "\tdma_unmap_single(pce_dev->pdev, preq_info->phy_ota_src, total,\n"
                "\t\t\t\t(req->data_in == req->data_out) ?\n"
                "\t\t\t\tDMA_BIDIRECTIONAL : DMA_TO_DEVICE);",
                "\tif (preq_info->phy_ota_src)\n"
                "\t\tdma_unmap_single(pce_dev->pdev, preq_info->phy_ota_src, total,\n"
                "\t\t\t\t(req->data_in == req->data_out) ?\n"
                "\t\t\t\tDMA_BIDIRECTIONAL : DMA_TO_DEVICE);",
            ),
            # qce_f9_req: dma_mapping_error & _qce_sps_add_* rc checks
            (
                "\tpreq_info->phy_ota_src = dma_map_single(pce_dev->pdev, req->message,\n"
                "\t\t\treq->msize, DMA_TO_DEVICE);\n"
                "\n"
                "\tpreq_info->ota_size = req->msize;",
                "\tpreq_info->phy_ota_src = dma_map_single(pce_dev->pdev, req->message,\n"
                "\t\t\treq->msize, DMA_TO_DEVICE);\n"
                "\tif (dma_mapping_error(pce_dev->pdev, preq_info->phy_ota_src)) {\n"
                "\t\tpreq_info->phy_ota_src = 0;\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto bad;\n"
                "\t}\n"
                "\n"
                "\tpreq_info->ota_size = req->msize;",
            ),
            (
                "\tif (pce_dev->support_cmd_dscr)\n"
                "\t\t_qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_LOCK, cmdlistinfo,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\t_qce_sps_add_data((uint32_t)preq_info->phy_ota_src, req->msize,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\t_qce_set_flag(&pce_sps_data->in_transfer,\n"
                "\t\t\t\tSPS_IOVEC_FLAG_EOT|SPS_IOVEC_FLAG_NWD);\n"
                "\n"
                "\t_qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_UNLOCK,\n"
                "\t\t\t&pce_sps_data->cmdlistptr.unlock_all_pipes,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\n"
                "\t_qce_sps_add_data(GET_PHYS_ADDR(pce_sps_data->result_dump),\n"
                "\t\t\t\t\tCRYPTO_RESULT_DUMP_SIZE,\n"
                "\t\t\t\t\t  &pce_sps_data->out_transfer);",
                "\tif (pce_dev->support_cmd_dscr) {\n"
                "\t\trc = _qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_LOCK, cmdlistinfo,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\t\tif (rc)\n"
                "\t\t\tgoto bad;\n"
                "\t}\n"
                "\trc = _qce_sps_add_data((uint32_t)preq_info->phy_ota_src, req->msize,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\tif (rc)\n"
                "\t\tgoto bad;\n"
                "\t_qce_set_flag(&pce_sps_data->in_transfer,\n"
                "\t\t\t\tSPS_IOVEC_FLAG_EOT|SPS_IOVEC_FLAG_NWD);\n"
                "\trc = _qce_sps_add_cmd(pce_dev, SPS_IOVEC_FLAG_UNLOCK,\n"
                "\t\t\t&pce_sps_data->cmdlistptr.unlock_all_pipes,\n"
                "\t\t\t\t\t&pce_sps_data->in_transfer);\n"
                "\tif (rc)\n"
                "\t\tgoto bad;\n"
                "\trc = _qce_sps_add_data(GET_PHYS_ADDR(pce_sps_data->result_dump),\n"
                "\t\t\t\t\tCRYPTO_RESULT_DUMP_SIZE,\n"
                "\t\t\t\t\t  &pce_sps_data->out_transfer);\n"
                "\tif (rc)\n"
                "\t\tgoto bad;",
            ),
            (
                "\tdma_unmap_single(pce_dev->pdev, preq_info->phy_ota_src,\n"
                "\t\t\t\treq->msize, DMA_TO_DEVICE);",
                "\tif (preq_info->phy_ota_src)\n"
                "\t\tdma_unmap_single(pce_dev->pdev, preq_info->phy_ota_src,\n"
                "\t\t\t\treq->msize, DMA_TO_DEVICE);",
            ),
            # __qce_get_device_tree_data: return -ENODEV if BAM IRQ missing
            (
                "\t} else {\n"
                "\t\tpr_err(\"CRYPTO BAM IRQ unavailable.\\n\");\n"
                "\t\tgoto err_dev;\n"
                "\t}",
                "\t} else {\n"
                "\t\tpr_err(\"CRYPTO BAM IRQ unavailable.\\n\");\n"
                "\t\trc = -ENODEV;\n"
                "\t\tgoto err_dev;\n"
                "\t}",
            ),
            # qce_open: unmap iobase if qce_smmu_init fails
            (
                "\tif (pce_dev->enable_s1_smmu) {\n"
                "\t\tif (qce_smmu_init(pce_dev)) {\n"
                "\t\t\t*rc = -EIO;\n"
                "\t\t\tgoto err_pce_dev;\n"
                "\t\t}\n"
                "\t}",
                "\tif (pce_dev->enable_s1_smmu) {\n"
                "\t\tif (qce_smmu_init(pce_dev)) {\n"
                "\t\t\t*rc = -EIO;\n"
                "\t\t\tgoto err_iobase;\n"
                "\t\t}\n"
                "\t}",
            ),
            # qce_close: stop timer before teardown/kfree
            (
                "\tmutex_lock(&qce_iomap_mutex);\n"
                "\tqce_enable_clk(pce_dev);\n"
                "\tqce_sps_exit(pce_dev);",
                "\tdel_timer_sync(&pce_dev->timer);\n"
                "\tmutex_lock(&qce_iomap_mutex);\n"
                "\tqce_enable_clk(pce_dev);\n"
                "\tqce_sps_exit(pce_dev);",
            ),
            # qce_hw_support & qce_dump_req: guard handle == NULL
            (
                "\tif (ce_support == NULL)\n"
                "\t\treturn -EINVAL;",
                "\tif (handle == NULL || ce_support == NULL)\n"
                "\t\treturn -EINVAL;",
            ),
            (
                "\tstruct qce_device *pce_dev = (struct qce_device *)handle;\n"
                "\n"
                "\tfor (i = 0; i < MAX_QCE_BAM_REQ; i++) {",
                "\tstruct qce_device *pce_dev = (struct qce_device *)handle;\n"
                "\n"
                "\tif (!pce_dev)\n"
                "\t\treturn;\n"
                "\tfor (i = 0; i < MAX_QCE_BAM_REQ; i++) {",
            ),
        ],
    )

    # =========================================================================
    # 7. drivers/crypto/msm/qcedev.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/crypto/msm/qcedev.c",
        "/* COS17_R11_W1A_QCEDEV_FIX */",
        "qcedev.c BW ref underflow, sha/cipher OOB & overflow, HMAC alg guard, probe/remove & debugfs fixes",
        [
            # qcedev_ce_high_bw_req: return int & guard refcount underflow
            (
                "static void qcedev_ce_high_bw_req(struct qcedev_control *podev,\n"
                "\t\t\t\t\t\t\tbool high_bw_req)",
                "static int qcedev_ce_high_bw_req(struct qcedev_control *podev,\n"
                "\t\t\t\t\t\t\tbool high_bw_req)",
            ),
            (
                "\t} else {\n"
                "\t\tif (podev->high_bw_req_count == 1) {\n"
                "\t\t\tret = qcedev_control_clocks(podev, false);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto exit_unlock_mutex;\n"
                "\t\t}\n"
                "\t\tpodev->high_bw_req_count--;\n"
                "\t}\n"
                "\n"
                "exit_unlock_mutex:\n"
                "\tmutex_unlock(&qcedev_sent_bw_req);",
                "\t} else { /* COS17_R11_W1A_QCEDEV_FIX */\n"
                "\t\tif (podev->high_bw_req_count == 0)\n"
                "\t\t\tgoto exit_unlock_mutex;\n"
                "\t\tif (podev->high_bw_req_count == 1) {\n"
                "\t\t\tret = qcedev_control_clocks(podev, false);\n"
                "\t\t\tif (ret)\n"
                "\t\t\t\tgoto exit_unlock_mutex;\n"
                "\t\t}\n"
                "\t\tpodev->high_bw_req_count--;\n"
                "\t}\n"
                "\n"
                "exit_unlock_mutex:\n"
                "\tmutex_unlock(&qcedev_sent_bw_req);\n"
                "\treturn ret;",
            ),
            # qcedev_minor_to_control: return &qce_dev[i] instead of [n]
            (
                "\t\tif (qce_dev[i].minor == n)\n"
                "\t\t\treturn &qce_dev[n];",
                "\t\tif (qce_dev[i].minor == n)\n"
                "\t\t\treturn &qce_dev[i];",
            ),
            # qcedev_release: guard NULL handle & destroy mutex
            (
                "\thandle =  file->private_data;\n"
                "\tpodev =  handle->cntl;\n"
                "\tif (podev != NULL && podev->magic != QCEDEV_MAGIC) {",
                "\thandle =  file->private_data;\n"
                "\tif (!handle)\n"
                "\t\treturn 0;\n"
                "\tpodev =  handle->cntl;\n"
                "\tif (podev != NULL && podev->magic != QCEDEV_MAGIC) {",
            ),
            (
                "\tkzfree(handle);\n"
                "\tfile->private_data = NULL;\n"
                "\treturn 0;\n"
                "}",
                "\tmutex_destroy(&handle->registeredbufs.lock);\n"
                "\tkzfree(handle);\n"
                "\tfile->private_data = NULL;\n"
                "\treturn 0;\n"
                "}",
            ),
            # qcedev_cipher_req_cb: guard active_command & ivlen
            (
                "\tif (iv)\n"
                "\t\tmemcpy(&qcedev_areq->cipher_op_req.iv[0], iv,\n"
                "\t\t\t\t\tqcedev_areq->cipher_op_req.ivlen);",
                "\tif (iv && qcedev_areq &&\n"
                "\t\tqcedev_areq->cipher_op_req.ivlen <= QCEDEV_MAX_IV_SIZE)\n"
                "\t\tmemcpy(&qcedev_areq->cipher_op_req.iv[0], iv,\n"
                "\t\t\t\t\tqcedev_areq->cipher_op_req.ivlen);",
            ),
            # qcedev_sha_update_max_xfer: integer overflow, trailing_buf/entries bounds, NULL vaddr leak
            (
                "\ttotal = qcedev_areq->sha_op_req.data_len + t_buf;\n"
                "\n"
                "\tif (qcedev_areq->sha_op_req.alg == QCEDEV_ALG_SHA1)",
                "\tif (t_buf > sizeof(handle->sha_ctxt.trailing_buf) ||\n"
                "\t\tqcedev_areq->sha_op_req.data_len > U32_MAX - t_buf)\n"
                "\t\treturn -EINVAL;\n"
                "\ttotal = qcedev_areq->sha_op_req.data_len + t_buf;\n"
                "\n"
                "\tif (qcedev_areq->sha_op_req.alg == QCEDEV_ALG_SHA1)",
            ),
            (
                "\t\twhile (len > 0) {\n"
                "\t\t\tuser_src = qcedev_areq->sha_op_req.data[i].vaddr;\n"
                "\t\t\tif (user_src && copy_from_user(k_src,\n"
                "\t\t\t\t(void __user *)user_src,\n"
                "\t\t\t\tqcedev_areq->sha_op_req.data[i].len))\n"
                "\t\t\t\treturn -EFAULT;\n"
                "\n"
                "\t\t\tlen -= qcedev_areq->sha_op_req.data[i].len;\n"
                "\t\t\tk_src += qcedev_areq->sha_op_req.data[i].len;\n"
                "\t\t\ti++;\n"
                "\t\t}",
                "\t\twhile (len > 0) {\n"
                "\t\t\tif (i >= qcedev_areq->sha_op_req.entries ||\n"
                "\t\t\t\ti >= QCEDEV_MAX_BUFFERS ||\n"
                "\t\t\t\tqcedev_areq->sha_op_req.data[i].len > len)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tuser_src = qcedev_areq->sha_op_req.data[i].vaddr;\n"
                "\t\t\tif (qcedev_areq->sha_op_req.data[i].len > 0 &&\n"
                "\t\t\t\t(!user_src || copy_from_user(k_src,\n"
                "\t\t\t\t(void __user *)user_src,\n"
                "\t\t\t\tqcedev_areq->sha_op_req.data[i].len)))\n"
                "\t\t\t\treturn -EFAULT;\n"
                "\n"
                "\t\t\tlen -= qcedev_areq->sha_op_req.data[i].len;\n"
                "\t\t\tk_src += qcedev_areq->sha_op_req.data[i].len;\n"
                "\t\t\ti++;\n"
                "\t\t}",
            ),
            (
                "\t\thandle->sha_ctxt.trailing_buf_len = total;\n"
                "\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\n"
                "\tk_buf_src = kmalloc(total + CACHE_LINE_SIZE * 2,\n"
                "\t\t\t\tGFP_KERNEL);",
                "\t\thandle->sha_ctxt.trailing_buf_len = total;\n"
                "\n"
                "\t\treturn 0;\n"
                "\t}\n"
                "\n"
                "\n"
                "\tif (total > U32_MAX - CACHE_LINE_SIZE * 2)\n"
                "\t\treturn -EINVAL;\n"
                "\tk_buf_src = kmalloc(total + CACHE_LINE_SIZE * 2,\n"
                "\t\t\t\tGFP_KERNEL);",
            ),
            # qcedev_sha_update: overflow check & prevent OOB access when i == req.entries
            (
                "\t\t\t\t\tif ((total + sreq->data[j].len) >=\n"
                "\t\t\t\t\t\t\tQCE_MAX_OPER_DATA) {",
                "\t\t\t\t\tif (sreq->data[j].len >=\n"
                "\t\t\t\t\t\t\tQCE_MAX_OPER_DATA - total) {",
            ),
            (
                "\t\t\t\ti = j;\n"
                "\t\t\t\terr = qcedev_sha_update_max_xfer(qcedev_areq,\n"
                "\t\t\t\t\t\t\t\thandle, sg_src);\n"
                "\t\t\t\tnum_entries = 0;\n"
                "\n"
                "\t\t\t\tsreq->data[i].vaddr = req.data[i].vaddr +",
                "\t\t\t\ti = j;\n"
                "\t\t\t\terr = qcedev_sha_update_max_xfer(qcedev_areq,\n"
                "\t\t\t\t\t\t\t\thandle, sg_src);\n"
                "\t\t\t\tnum_entries = 0;\n"
                "\t\t\t\tif (i >= req.entries)\n"
                "\t\t\t\t\tbreak;\n"
                "\n"
                "\t\t\t\tsreq->data[i].vaddr = req.data[i].vaddr +",
            ),
            # qcedev_set_hmac_auth_key: zero stack struct & validate alg
            (
                "\t\tinit_completion(&authkey_areq.complete);\n"
                "\n"
                "\t\tauthkey_areq.sha_op_req.entries = 1;",
                "\t\tmemset(&authkey_areq, 0, sizeof(authkey_areq));\n"
                "\t\tinit_completion(&authkey_areq.complete);\n"
                "\n"
                "\t\tauthkey_areq.sha_op_req.entries = 1;",
            ),
            (
                "\t\tif (areq->sha_op_req.alg == QCEDEV_ALG_SHA1_HMAC)\n"
                "\t\t\tauthkey_areq.sha_op_req.alg = QCEDEV_ALG_SHA1;\n"
                "\t\tif (areq->sha_op_req.alg == QCEDEV_ALG_SHA256_HMAC)\n"
                "\t\t\tauthkey_areq.sha_op_req.alg = QCEDEV_ALG_SHA256;",
                "\t\tif (areq->sha_op_req.alg == QCEDEV_ALG_SHA1_HMAC)\n"
                "\t\t\tauthkey_areq.sha_op_req.alg = QCEDEV_ALG_SHA1;\n"
                "\t\telse if (areq->sha_op_req.alg == QCEDEV_ALG_SHA256_HMAC)\n"
                "\t\t\tauthkey_areq.sha_op_req.alg = QCEDEV_ALG_SHA256;\n"
                "\t\telse\n"
                "\t\t\treturn -EINVAL;",
            ),
            # qcedev_hmac_get_ohash: reject invalid alg (avoids kmalloc(0) ZERO_SIZE_PTR crash)
            (
                "\tk_src = kmalloc(sha_block_size, GFP_KERNEL);\n"
                "\tif (k_src == NULL)\n"
                "\t\treturn -ENOMEM;",
                "\tif (!sha_block_size ||\n"
                "\t\thandle->sha_ctxt.trailing_buf_len > sha_block_size)\n"
                "\t\treturn -EINVAL;\n"
                "\tk_src = kmalloc(sha_block_size, GFP_KERNEL);\n"
                "\tif (k_src == NULL)\n"
                "\t\treturn -ENOMEM;",
            ),
            # qcedev_hash_init / final: only dispatch valid SHA / HMAC algs
            (
                "\tif ((areq->sha_op_req.alg == QCEDEV_ALG_SHA1) ||\n"
                "\t\t\t(areq->sha_op_req.alg == QCEDEV_ALG_SHA256))\n"
                "\t\treturn qcedev_sha_init(areq, handle);\n"
                "\telse\n"
                "\t\treturn qcedev_hmac_init(areq, handle, sg_src);",
                "\tif ((areq->sha_op_req.alg == QCEDEV_ALG_SHA1) ||\n"
                "\t\t\t(areq->sha_op_req.alg == QCEDEV_ALG_SHA256))\n"
                "\t\treturn qcedev_sha_init(areq, handle);\n"
                "\telse if ((areq->sha_op_req.alg == QCEDEV_ALG_SHA1_HMAC) ||\n"
                "\t\t\t(areq->sha_op_req.alg == QCEDEV_ALG_SHA256_HMAC))\n"
                "\t\treturn qcedev_hmac_init(areq, handle, sg_src);\n"
                "\treturn -EINVAL;",
            ),
            (
                "\tif ((areq->sha_op_req.alg == QCEDEV_ALG_SHA1) ||\n"
                "\t\t\t(areq->sha_op_req.alg == QCEDEV_ALG_SHA256))\n"
                "\t\treturn qcedev_sha_final(areq, handle);\n"
                "\telse\n"
                "\t\treturn qcedev_hmac_final(areq, handle);",
                "\tif ((areq->sha_op_req.alg == QCEDEV_ALG_SHA1) ||\n"
                "\t\t\t(areq->sha_op_req.alg == QCEDEV_ALG_SHA256))\n"
                "\t\treturn qcedev_sha_final(areq, handle);\n"
                "\telse if ((areq->sha_op_req.alg == QCEDEV_ALG_SHA1_HMAC) ||\n"
                "\t\t\t(areq->sha_op_req.alg == QCEDEV_ALG_SHA256_HMAC))\n"
                "\t\treturn qcedev_hmac_final(areq, handle);\n"
                "\treturn -EINVAL;",
            ),
            # qcedev_vbuf_ablk_cipher_max_xfer: guard dst_i < QCEDEV_MAX_BUFFERS
            (
                "\twhile (creq->data_len > 0) {\n"
                "\t\tif (creq->vbuf.dst[dst_i].len <= creq->data_len) {",
                "\twhile (creq->data_len > 0) {\n"
                "\t\tif (dst_i >= QCEDEV_MAX_BUFFERS) {\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t\tgoto exit;\n"
                "\t\t}\n"
                "\t\tif (creq->vbuf.dst[dst_i].len <= creq->data_len) {",
            ),
            # qcedev_vbuf_ablk_cipher: overflow check, OOB i >= req.entries, restore dst bound
            (
                "\t\t\t\t\tif ((total + creq->vbuf.src[j].len)\n"
                "\t\t\t\t\t\t\t>= max_data_xfer) {",
                "\t\t\t\t\tif (creq->vbuf.src[j].len\n"
                "\t\t\t\t\t\t\t>= max_data_xfer - total) {",
            ),
            (
                "\t\t\t\tnum_entries = 0;\n"
                "\t\t\t\tareq->cipher_op_req.byteoffset = 0;\n"
                "\n"
                "\t\t\t\tcreq->vbuf.src[i].vaddr = req.vbuf.src[i].vaddr",
                "\t\t\t\tnum_entries = 0;\n"
                "\t\t\t\tareq->cipher_op_req.byteoffset = 0;\n"
                "\t\t\t\tif (i >= req.entries)\n"
                "\t\t\t\t\tbreak;\n"
                "\n"
                "\t\t\t\tcreq->vbuf.src[i].vaddr = req.vbuf.src[i].vaddr",
            ),
            (
                "\tfor (len = 0, i = 0; len < saved_req->data_len; i++) {",
                "\tfor (len = 0, i = 0; len < saved_req->data_len && i < QCEDEV_MAX_BUFFERS; i++) {",
            ),
            # qcedev_ioctl: handle NULL check, bw_req_held tracking, init_done lock, hash_init rc, kzfree
            (
                "\tstruct qcedev_stat *pstat;\n"
                "\n"
                "\tqcedev_areq = kzalloc(sizeof(struct qcedev_async_req), GFP_KERNEL);\n"
                "\tif (!qcedev_areq)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\thandle =  file->private_data;\n"
                "\tpodev =  handle->cntl;",
                "\tstruct qcedev_stat *pstat;\n"
                "\tbool bw_req_held = false;\n"
                "\n"
                "\thandle =  file->private_data;\n"
                "\tif (!handle)\n"
                "\t\treturn -EBADF;\n"
                "\tqcedev_areq = kzalloc(sizeof(struct qcedev_async_req), GFP_KERNEL);\n"
                "\tif (!qcedev_areq)\n"
                "\t\treturn -ENOMEM;\n"
                "\n"
                "\tpodev =  handle->cntl;",
            ),
            (
                "\tif (cmd != QCEDEV_IOCTL_MAP_BUF_REQ &&\n"
                "\t\tcmd != QCEDEV_IOCTL_UNMAP_BUF_REQ)\n"
                "\t\tqcedev_ce_high_bw_req(podev, true);",
                "\tif (cmd != QCEDEV_IOCTL_MAP_BUF_REQ &&\n"
                "\t\tcmd != QCEDEV_IOCTL_UNMAP_BUF_REQ) {\n"
                "\t\tif (!qcedev_ce_high_bw_req(podev, true))\n"
                "\t\t\tbw_req_held = true;\n"
                "\t}",
            ),
            (
                "\t\tmutex_unlock(&hash_access_lock);\n"
                "\t\tif (copy_to_user((void __user *)arg, &qcedev_areq->sha_op_req,\n"
                "\t\t\t\t\tsizeof(struct qcedev_sha_op_req))) {\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tgoto exit_free_qcedev_areq;\n"
                "\t\t}\n"
                "\t\thandle->sha_ctxt.init_done = true;",
                "\t\thandle->sha_ctxt.init_done = true;\n"
                "\t\tmutex_unlock(&hash_access_lock);\n"
                "\t\tif (copy_to_user((void __user *)arg, &qcedev_areq->sha_op_req,\n"
                "\t\t\t\t\tsizeof(struct qcedev_sha_op_req))) {\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tgoto exit_free_qcedev_areq;\n"
                "\t\t}",
            ),
            (
                "\tcase QCEDEV_IOCTL_SHA_FINAL_REQ:\n"
                "\n"
                "\t\tif (!handle->sha_ctxt.init_done) {\n"
                "\t\t\tpr_err(\"%s Init was not called\\n\", __func__);\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t\tgoto exit_free_qcedev_areq;\n"
                "\t\t}\n"
                "\t\tif (copy_from_user(&qcedev_areq->sha_op_req,\n"
                "\t\t\t\t\t(void __user *)arg,\n"
                "\t\t\t\t\tsizeof(struct qcedev_sha_op_req))) {\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tgoto exit_free_qcedev_areq;\n"
                "\t\t}\n"
                "\t\tmutex_lock(&hash_access_lock);\n"
                "\t\tif (qcedev_check_sha_params(&qcedev_areq->sha_op_req, podev)) {",
                "\tcase QCEDEV_IOCTL_SHA_FINAL_REQ:\n"
                "\n"
                "\t\tif (copy_from_user(&qcedev_areq->sha_op_req,\n"
                "\t\t\t\t\t(void __user *)arg,\n"
                "\t\t\t\t\tsizeof(struct qcedev_sha_op_req))) {\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tgoto exit_free_qcedev_areq;\n"
                "\t\t}\n"
                "\t\tmutex_lock(&hash_access_lock);\n"
                "\t\tif (!handle->sha_ctxt.init_done) {\n"
                "\t\t\tpr_err(\"%s Init was not called\\n\", __func__);\n"
                "\t\t\tmutex_unlock(&hash_access_lock);\n"
                "\t\t\terr = -EINVAL;\n"
                "\t\t\tgoto exit_free_qcedev_areq;\n"
                "\t\t}\n"
                "\t\tif (qcedev_check_sha_params(&qcedev_areq->sha_op_req, podev)) {",
            ),
            (
                "\t\tmutex_unlock(&hash_access_lock);\n"
                "\t\tif (copy_to_user((void __user *)arg, &qcedev_areq->sha_op_req,\n"
                "\t\t\t\t\tsizeof(struct qcedev_sha_op_req))) {\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tgoto exit_free_qcedev_areq;\n"
                "\t\t}\n"
                "\t\thandle->sha_ctxt.init_done = false;",
                "\t\thandle->sha_ctxt.init_done = false;\n"
                "\t\tmutex_unlock(&hash_access_lock);\n"
                "\t\tif (copy_to_user((void __user *)arg, &qcedev_areq->sha_op_req,\n"
                "\t\t\t\t\tsizeof(struct qcedev_sha_op_req))) {\n"
                "\t\t\terr = -EFAULT;\n"
                "\t\t\tgoto exit_free_qcedev_areq;\n"
                "\t\t}",
            ),
            (
                "\t\tqcedev_hash_init(qcedev_areq, handle, &sg_src);\n"
                "\t\terr = qcedev_hash_update(qcedev_areq, handle, &sg_src);",
                "\t\terr = qcedev_hash_init(qcedev_areq, handle, &sg_src);\n"
                "\t\tif (err) {\n"
                "\t\t\tmutex_unlock(&hash_access_lock);\n"
                "\t\t\tgoto exit_free_qcedev_areq;\n"
                "\t\t}\n"
                "\t\terr = qcedev_hash_update(qcedev_areq, handle, &sg_src);",
            ),
            (
                "exit_free_qcedev_areq:\n"
                "\tif (cmd != QCEDEV_IOCTL_MAP_BUF_REQ &&\n"
                "\t\tcmd != QCEDEV_IOCTL_UNMAP_BUF_REQ && podev != NULL)\n"
                "\t\tqcedev_ce_high_bw_req(podev, false);\n"
                "\tkfree(qcedev_areq);\n"
                "\treturn err;",
                "exit_free_qcedev_areq:\n"
                "\tif (bw_req_held && podev != NULL)\n"
                "\t\tqcedev_ce_high_bw_req(podev, false);\n"
                "\tkzfree(qcedev_areq);\n"
                "\treturn err;",
            ),
            # qcedev_probe_device: PTR_ERR log, platform_support NULL, mem_client rc, icc ERR_PTR
            (
                "\tif (IS_ERR(class_dev)) {\n"
                "\t\tpr_err(\"class_device_create failed %d\\n\", rc);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto exit_destroy_class;\n"
                "\t}",
                "\tif (IS_ERR(class_dev)) {\n"
                "\t\trc = PTR_ERR(class_dev);\n"
                "\t\tpr_err(\"class_device_create failed %d\\n\", rc);\n"
                "\t\tgoto exit_destroy_class;\n"
                "\t}",
            ),
            (
                "\t\tplatform_support =\n"
                "\t\t\t(struct msm_ce_hw_support *)pdev->dev.platform_data;\n"
                "\t\tpodev->platform_support.ce_shared = platform_support->ce_shared;",
                "\t\tplatform_support =\n"
                "\t\t\t(struct msm_ce_hw_support *)pdev->dev.platform_data;\n"
                "\t\tif (!platform_support) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto exit_qce_close;\n"
                "\t\t}\n"
                "\t\tpodev->platform_support.ce_shared = platform_support->ce_shared;",
            ),
            (
                "\tif (!podev->mem_client) {\n"
                "\t\tpr_err(\"%s: err: qcedev_mem_new_client failed\\n\", __func__);\n"
                "\t\tgoto exit_qce_close;\n"
                "\t}",
                "\tif (!podev->mem_client) {\n"
                "\t\tpr_err(\"%s: err: qcedev_mem_new_client failed\\n\", __func__);\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto exit_qce_close;\n"
                "\t}",
            ),
            (
                "exit_unregister_bus_scale:\n"
                "\tif (podev->icc_path)\n"
                "\t\ticc_put(podev->icc_path);",
                "exit_unregister_bus_scale:\n"
                "\tif (!IS_ERR_OR_NULL(podev->icc_path))\n"
                "\t\ticc_put(podev->icc_path);",
            ),
            # qcedev_remove: unregister char/dev before tearing down qce/icc, free mem_client
            (
                "\tqcedev_ce_high_bw_req(podev, true);\n"
                "\tif (podev->qce)\n"
                "\t\tqce_close(podev->qce);\n"
                "\tqcedev_ce_high_bw_req(podev, false);\n"
                "\n"
                "\tif (podev->icc_path)\n"
                "\t\ticc_put(podev->icc_path);\n"
                "\ttasklet_kill(&podev->done_tasklet);\n"
                "\n"
                "\tcdev_del(&podev->cdev);\n"
                "\n"
                "\tdevice_destroy(driver_class, qcedev_device_no);\n"
                "\n"
                "\tclass_destroy(driver_class);\n"
                "\n"
                "\tunregister_chrdev_region(qcedev_device_no, 1);",
                "\tcdev_del(&podev->cdev);\n"
                "\tdevice_destroy(driver_class, qcedev_device_no);\n"
                "\tclass_destroy(driver_class);\n"
                "\tunregister_chrdev_region(qcedev_device_no, 1);\n"
                "\n"
                "\tif (podev->mem_client) {\n"
                "\t\tqcedev_mem_delete_client(podev->mem_client);\n"
                "\t\tpodev->mem_client = NULL;\n"
                "\t}\n"
                "\t{\n"
                "\t\tint bw_ret = qcedev_ce_high_bw_req(podev, true);\n"
                "\t\tif (podev->qce)\n"
                "\t\t\tqce_close(podev->qce);\n"
                "\t\tif (!bw_ret)\n"
                "\t\t\tqcedev_ce_high_bw_req(podev, false);\n"
                "\t}\n"
                "\n"
                "\tif (!IS_ERR_OR_NULL(podev->icc_path))\n"
                "\t\ticc_put(podev->icc_path);\n"
                "\ttasklet_kill(&podev->done_tasklet);",
            ),
            # _qcedev_debug_init: !CONFIG_DEBUG_FS IS_ERR_OR_NULL safety
            (
                "\t_debug_dent = debugfs_create_dir(\"qcedev\", NULL);\n"
                "\tif (IS_ERR(_debug_dent)) {\n"
                "\t\tpr_debug(\"qcedev debugfs_create_dir fail, error %ld\\n\",\n"
                "\t\t\t\tPTR_ERR(_debug_dent));\n"
                "\t\treturn PTR_ERR(_debug_dent);\n"
                "\t}\n"
                "\n"
                "\tsnprintf(name, DEBUG_MAX_FNAME-1, \"stats-%d\", 1);\n"
                "\t_debug_qcedev = 0;\n"
                "\tdent = debugfs_create_file(name, 0644, _debug_dent,\n"
                "\t\t\t&_debug_qcedev, &_debug_stats_ops);\n"
                "\tif (dent == NULL) {\n"
                "\t\tpr_debug(\"qcedev debugfs_create_file fail, error %ld\\n\",\n"
                "\t\t\t\tPTR_ERR(dent));\n"
                "\t\trc = PTR_ERR(dent);\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\treturn 0;\n"
                "err:\n"
                "\tdebugfs_remove_recursive(_debug_dent);\n"
                "\treturn rc;",
                "\t_debug_dent = debugfs_create_dir(\"qcedev\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(_debug_dent)) {\n"
                "\t\trc = IS_ERR(_debug_dent) ? PTR_ERR(_debug_dent) : (IS_ENABLED(CONFIG_DEBUG_FS) ? -ENOMEM : 0);\n"
                "\t\tpr_debug(\"qcedev debugfs_create_dir fail, error %d\\n\", rc);\n"
                "\t\t_debug_dent = NULL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tsnprintf(name, DEBUG_MAX_FNAME-1, \"stats-%d\", 1);\n"
                "\t_debug_qcedev = 0;\n"
                "\tdent = debugfs_create_file(name, 0644, _debug_dent,\n"
                "\t\t\t&_debug_qcedev, &_debug_stats_ops);\n"
                "\tif (IS_ERR_OR_NULL(dent)) {\n"
                "\t\trc = IS_ERR(dent) ? PTR_ERR(dent) : (IS_ENABLED(CONFIG_DEBUG_FS) ? -ENOMEM : 0);\n"
                "\t\tpr_debug(\"qcedev debugfs_create_file fail, error %d\\n\", rc);\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\treturn 0;\n"
                "err:\n"
                "\tdebugfs_remove_recursive(_debug_dent);\n"
                "\t_debug_dent = NULL;\n"
                "\treturn rc;",
            ),
        ],
    )

    # =========================================================================
    # 8. drivers/crypto/msm/qcedev_smmu.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/crypto/msm/qcedev_smmu.c",
        "/* COS17_R11_W1A_QCEDEV_SMMU_FIX */",
        "qcedev_smmu.c parse_context_bank NULL guard, ref_count leak & duplicate-fd race fix",
        [
            (
                "\tpodev = dev_get_drvdata(pdev->dev.parent);\n"
                "\tnp = pdev->dev.of_node;\n"
                "\tcb = devm_kzalloc(&pdev->dev, sizeof(*cb), GFP_KERNEL);",
                "\tpodev = dev_get_drvdata(pdev->dev.parent); /* COS17_R11_W1A_QCEDEV_SMMU_FIX */\n"
                "\tnp = pdev->dev.of_node;\n"
                "\tif (!podev || !np)\n"
                "\t\treturn -EINVAL;\n"
                "\tcb = devm_kzalloc(&pdev->dev, sizeof(*cb), GFP_KERNEL);",
            ),
            (
                "\tlist_for_each_entry(temp, &qce_hndl->registeredbufs.list, list) {\n"
                "\t\tif (temp->ion_buf.ion_fd == fd) {\n"
                "\t\t\tfound = true;\n"
                "\t\t\t*vaddr = temp->ion_buf.iova;\n"
                "\t\t\tmapped_size = temp->ion_buf.mapped_buf_size;\n"
                "\t\t\tatomic_inc(&temp->ref_count);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&qce_hndl->registeredbufs.lock);",
                "\tlist_for_each_entry(temp, &qce_hndl->registeredbufs.list, list) {\n"
                "\t\tif (temp->ion_buf.ion_fd == fd) {\n"
                "\t\t\tfound = true;\n"
                "\t\t\t*vaddr = temp->ion_buf.iova;\n"
                "\t\t\tmapped_size = temp->ion_buf.mapped_buf_size;\n"
                "\t\t\tif (offset >= mapped_size) {\n"
                "\t\t\t\tmutex_unlock(&qce_hndl->registeredbufs.lock);\n"
                "\t\t\t\tpr_err(\n"
                "\t\t\t\t\t\"%s: err: Offset (%u) exceeds mapped size(%lu) for fd: %d\\n\",\n"
                "\t\t\t\t\t__func__, offset, mapped_size, fd);\n"
                "\t\t\t\treturn -ERANGE;\n"
                "\t\t\t}\n"
                "\t\t\tatomic_inc(&temp->ref_count);\n"
                "\t\t\tbreak;\n"
                "\t\t}\n"
                "\t}\n"
                "\tmutex_unlock(&qce_hndl->registeredbufs.lock);",
            ),
            (
                "\tif (!found) {\n"
                "\t\t/* Add buffer mapping information to regd buffer list */\n"
                "\t\tmutex_lock(&qce_hndl->registeredbufs.lock);\n"
                "\t\tlist_add_tail(&binfo->list, &qce_hndl->registeredbufs.list);\n"
                "\t\tmutex_unlock(&qce_hndl->registeredbufs.lock);\n"
                "\t\t}",
                "\tif (!found) {\n"
                "\t\tbool dup = false;\n"
                "\n"
                "\t\t/* Re-check under lock to avoid duplicate mappings on race */\n"
                "\t\tmutex_lock(&qce_hndl->registeredbufs.lock);\n"
                "\t\tlist_for_each_entry(temp, &qce_hndl->registeredbufs.list, list) {\n"
                "\t\t\tif (temp->ion_buf.ion_fd == fd) {\n"
                "\t\t\t\tif (offset >= temp->ion_buf.mapped_buf_size) {\n"
                "\t\t\t\t\tmutex_unlock(&qce_hndl->registeredbufs.lock);\n"
                "\t\t\t\t\trc = -ERANGE;\n"
                "\t\t\t\t\tgoto unmap;\n"
                "\t\t\t\t}\n"
                "\t\t\t\t*vaddr = temp->ion_buf.iova;\n"
                "\t\t\t\tatomic_inc(&temp->ref_count);\n"
                "\t\t\t\tdup = true;\n"
                "\t\t\t\tbreak;\n"
                "\t\t\t}\n"
                "\t\t}\n"
                "\t\tif (!dup)\n"
                "\t\t\tlist_add_tail(&binfo->list, &qce_hndl->registeredbufs.list);\n"
                "\t\tmutex_unlock(&qce_hndl->registeredbufs.lock);\n"
                "\t\tif (dup) {\n"
                "\t\t\tqcedev_unmap_buffer(handle, mem_client, binfo);\n"
                "\t\t\tkfree(binfo);\n"
                "\t\t}\n"
                "\t}",
            ),
        ],
    )

    # =========================================================================
    # 9. drivers/crypto/msm/qcrypto.c
    # =========================================================================
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/crypto/msm/qcrypto.c",
        "/* COS17_R11_W1A_QCRYPTO_FIX */",
        "qcrypto.c empty engine list, probe UAF/double-free, HMAC wait UAF, GFP_ATOMIC, underflow & debugfs fixes",
        [
            # qcrypto_get_engine_list: guard NULL arr / 0 num_engines
            (
                "\tlist_for_each_entry(entry, &cp->engine_list, elist) {\n"
                "\t\tarr[arr_index].ce_device = entry->ce_device;\n"
                "\t\tarr[arr_index].hw_instance = entry->ce_hw_instance;\n"
                "\t\tarr_index++;\n"
                "\t\tif (arr_index >= num_engines)\n"
                "\t\t\tbreak;\n"
                "\t}",
                "\tif (!num_engines || !arr) /* COS17_R11_W1A_QCRYPTO_FIX */\n"
                "\t\treturn;\n"
                "\tlist_for_each_entry(entry, &cp->engine_list, elist) {\n"
                "\t\tarr[arr_index].ce_device = entry->ce_device;\n"
                "\t\tarr[arr_index].hw_instance = entry->ce_hw_instance;\n"
                "\t\tarr_index++;\n"
                "\t\tif (arr_index >= num_engines)\n"
                "\t\t\tbreak;\n"
                "\t}",
            ),
            # qcrypto_sg_copy_from_buffer / to_buffer: guard sgl != NULL
            (
                "\tfor (i = 0, offset = 0; i < nents; ++i) {\n"
                "\t\tlen = sg_copy_from_buffer(sgl, 1, buf, buflen);",
                "\tfor (i = 0, offset = 0; i < nents && sgl; ++i) {\n"
                "\t\tlen = sg_copy_from_buffer(sgl, 1, buf, buflen);",
            ),
            (
                "\tfor (i = 0, offset = 0; i < nents; ++i) {\n"
                "\t\tlen = sg_copy_to_buffer(sgl, 1, buf, buflen);",
                "\tfor (i = 0, offset = 0; i < nents && sgl; ++i) {\n"
                "\t\tlen = sg_copy_to_buffer(sgl, 1, buf, buflen);",
            ),
            # _qcrypto_remove_engine: guard empty list before list_first_entry
            (
                "\tif (pengine->first_engine) {\n"
                "\t\tcp->first_engine = NULL;\n"
                "\t\tpe = list_first_entry(&cp->engine_list, struct crypto_engine,\n"
                "\t\t\t\t\t\t\t\telist);\n"
                "\t\tif (pe) {\n"
                "\t\t\tpe->first_engine = true;\n"
                "\t\t\tcp->first_engine = pe;\n"
                "\t\t}\n"
                "\t}",
                "\tif (pengine->first_engine) {\n"
                "\t\tcp->first_engine = NULL;\n"
                "\t\tif (!list_empty(&cp->engine_list)) {\n"
                "\t\t\tpe = list_first_entry(&cp->engine_list,\n"
                "\t\t\t\t\tstruct crypto_engine, elist);\n"
                "\t\t\tpe->first_engine = true;\n"
                "\t\t\tcp->first_engine = pe;\n"
                "\t\t}\n"
                "\t}",
            ),
            # _qcrypto_setkey_aes: guard key != NULL before fallback
            (
                "\tif ((len == AES_KEYSIZE_192) && (!cp->ce_support.aes_key_192)\n"
                "\t\t\t\t\t&& ctx->cipher_aes192_fb)\n"
                "\t\treturn _qcrypto_setkey_aes_192_fallback(cipher, key);",
                "\tif ((len == AES_KEYSIZE_192) && (!cp->ce_support.aes_key_192)\n"
                "\t\t\t\t\t&& ctx->cipher_aes192_fb) {\n"
                "\t\tif (!key)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\treturn _qcrypto_setkey_aes_192_fallback(cipher, key);\n"
                "\t}",
            ),
            # _qcrypto_setkey_aes_xts: reject odd XTS key length
            (
                "\tif (_qcrypto_check_aes_keylen(cipher, cp, len/2))\n"
                "\t\treturn -EINVAL;",
                "\tif ((len & 1) || _qcrypto_check_aes_keylen(cipher, cp, len/2))\n"
                "\t\treturn -EINVAL;",
            ),
            # _qcrypto_process_ablkcipher: restore req sg and free rctx->data on error
            (
                "\tif ((cipher_ctx->enc_key_len == 0) &&\n"
                "\t\t\t(pengine->pcp->platform_support.hw_key_support == 0))\n"
                "\t\tret = -EINVAL;\n"
                "\telse\n"
                "\t\tret =  qce_ablk_cipher_req(pengine->qce, &qreq);\n"
                "\n"
                "\treturn ret;",
                "\tif ((cipher_ctx->enc_key_len == 0) &&\n"
                "\t\t\t(pengine->pcp->platform_support.hw_key_support == 0))\n"
                "\t\tret = -EINVAL;\n"
                "\telse\n"
                "\t\tret =  qce_ablk_cipher_req(pengine->qce, &qreq);\n"
                "\n"
                "\tif (ret && pengine->pcp->ce_support.aligned_only && rctx->data) {\n"
                "\t\treq->src = rctx->orig_src;\n"
                "\t\treq->dst = rctx->orig_dst;\n"
                "\t\tkzfree(rctx->data);\n"
                "\t\trctx->data = NULL;\n"
                "\t}\n"
                "\treturn ret;",
            ),
            # _qcrypto_process_ahash: return -EINVAL on unsupported alg instead of submitting uninit sreq
            (
                "\tdefault:\n"
                "\t\tpr_err(\"Algorithm %d not supported, exiting\\n\", sha_ctx->alg);\n"
                "\t\tret = -1;\n"
                "\t\tbreak;\n"
                "\t}\n"
                "\tret =  qce_process_sha_req(pengine->qce, &sreq);",
                "\tdefault:\n"
                "\t\tpr_err(\"Algorithm %d not supported, exiting\\n\", sha_ctx->alg);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tret =  qce_process_sha_req(pengine->qce, &sreq);",
            ),
            # _qcrypto_process_aead: underflow/overflow guards, safe asg init, free rctx->adata on fail
            (
                "\tqreq.flags = cipher_ctx->flags;\n"
                "\n"
                "\tif (qreq.mode == QCE_MODE_CCM) {",
                "\tqreq.flags = cipher_ctx->flags;\n"
                "\trctx->adata = NULL;\n"
                "\n"
                "\tif (qreq.mode == QCE_MODE_CCM) {",
            ),
            (
                "\t\tif (qreq.dir == QCE_ENCRYPT)\n"
                "\t\t\tqreq.cryptlen = req->cryptlen;\n"
                "\t\telse\n"
                "\t\t\tqreq.cryptlen = req->cryptlen -\n"
                "\t\t\t\t\t\tqreq.authsize;\n"
                "\n"
                "\t\t/* if rfc4309 ccm, adjust assoclen */\n"
                "\t\tassoclen = req->assoclen;\n"
                "\t\tif (rctx->ccmtype)\n"
                "\t\t\tassoclen -= 8;\n"
                "\t\t/* Get NONCE */\n"
                "\t\tret = qccrypto_set_aead_ccm_nonce(&qreq, assoclen);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\n"
                "\t\tif (assoclen) {\n"
                "\t\t\trctx->adata = kzalloc((assoclen + 0x64),\n"
                "\t\t\t\t\t\t\t\tGFP_ATOMIC);\n"
                "\t\t\tif (!rctx->adata)\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\t/* Format Associated data    */\n"
                "\t\t\tret = qcrypto_aead_ccm_format_adata(&qreq,\n"
                "\t\t\t\t\t\tassoclen,\n"
                "\t\t\t\t\t\treq->src,\n"
                "\t\t\t\t\t\trctx->adata);\n"
                "\t\t} else {\n"
                "\t\t\tqreq.assoclen = 0;\n"
                "\t\t\trctx->adata = NULL;\n"
                "\t\t}\n"
                "\t\tif (ret) {\n"
                "\t\t\tkzfree(rctx->adata);\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\t/*\n"
                "\t\t * update req with new formatted associated\n"
                "\t\t * data info\n"
                "\t\t */\n"
                "\t\tqreq.asg = &rctx->asg;\n"
                "\t\tif (rctx->adata)\n"
                "\t\t\tsg_set_buf(qreq.asg, rctx->adata,\n"
                "\t\t\t\t\tqreq.assoclen);\n"
                "\t\tsg_mark_end(qreq.asg);\n"
                "\t}\n"
                "\tret =  qce_aead_req(pengine->qce, &qreq);\n"
                "\n"
                "\treturn ret;",
                "\t\tif (qreq.dir == QCE_ENCRYPT) {\n"
                "\t\t\tqreq.cryptlen = req->cryptlen;\n"
                "\t\t} else {\n"
                "\t\t\tif (req->cryptlen < qreq.authsize)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tqreq.cryptlen = req->cryptlen -\n"
                "\t\t\t\t\t\tqreq.authsize;\n"
                "\t\t}\n"
                "\n"
                "\t\t/* if rfc4309 ccm, adjust assoclen */\n"
                "\t\tassoclen = req->assoclen;\n"
                "\t\tif (rctx->ccmtype) {\n"
                "\t\t\tif (assoclen < 8)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tassoclen -= 8;\n"
                "\t\t}\n"
                "\t\t/* Get NONCE */\n"
                "\t\tret = qccrypto_set_aead_ccm_nonce(&qreq, assoclen);\n"
                "\t\tif (ret)\n"
                "\t\t\treturn ret;\n"
                "\n"
                "\t\tif (assoclen) {\n"
                "\t\t\tif (assoclen > U32_MAX - 0x64)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\trctx->adata = kzalloc((assoclen + 0x64),\n"
                "\t\t\t\t\t\t\t\tGFP_ATOMIC);\n"
                "\t\t\tif (!rctx->adata)\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\t/* Format Associated data    */\n"
                "\t\t\tret = qcrypto_aead_ccm_format_adata(&qreq,\n"
                "\t\t\t\t\t\tassoclen,\n"
                "\t\t\t\t\t\treq->src,\n"
                "\t\t\t\t\t\trctx->adata);\n"
                "\t\t} else {\n"
                "\t\t\tqreq.assoclen = 0;\n"
                "\t\t\trctx->adata = NULL;\n"
                "\t\t}\n"
                "\t\tif (ret) {\n"
                "\t\t\tkzfree(rctx->adata);\n"
                "\t\t\trctx->adata = NULL;\n"
                "\t\t\treturn ret;\n"
                "\t\t}\n"
                "\n"
                "\t\t/*\n"
                "\t\t * update req with new formatted associated\n"
                "\t\t * data info\n"
                "\t\t */\n"
                "\t\tif (rctx->adata) {\n"
                "\t\t\tqreq.asg = &rctx->asg;\n"
                "\t\t\tsg_set_buf(qreq.asg, rctx->adata,\n"
                "\t\t\t\t\tqreq.assoclen);\n"
                "\t\t\tsg_mark_end(qreq.asg);\n"
                "\t\t} else {\n"
                "\t\t\tqreq.asg = NULL;\n"
                "\t\t}\n"
                "\t}\n"
                "\tret =  qce_aead_req(pengine->qce, &qreq);\n"
                "\tif (ret && qreq.mode == QCE_MODE_CCM && rctx->adata) {\n"
                "\t\tkzfree(rctx->adata);\n"
                "\t\trctx->adata = NULL;\n"
                "\t}\n"
                "\n"
                "\treturn ret;",
            ),
            # _qcrypto_static_assign_engine: guard empty list
            (
                "\tspin_lock_irqsave(&cp->lock, flags);\n"
                "\tif (cp->next_engine)\n"
                "\t\tpengine = cp->next_engine;\n"
                "\telse\n"
                "\t\tpengine = list_first_entry(&cp->engine_list,\n"
                "\t\t\t\tstruct crypto_engine, elist);",
                "\tspin_lock_irqsave(&cp->lock, flags);\n"
                "\tif (list_empty(&cp->engine_list)) {\n"
                "\t\tspin_unlock_irqrestore(&cp->lock, flags);\n"
                "\t\treturn NULL;\n"
                "\t}\n"
                "\tif (cp->next_engine)\n"
                "\t\tpengine = cp->next_engine;\n"
                "\telse\n"
                "\t\tpengine = list_first_entry(&cp->engine_list,\n"
                "\t\t\t\tstruct crypto_engine, elist);",
            ),
            # _qcrypto_aead_setkey: prevent keylen underflow when rta_len unaligned
            (
                "\tkey += RTA_ALIGN(rta->rta_len);\n"
                "\tkeylen -= RTA_ALIGN(rta->rta_len);",
                "\tif (keylen < RTA_ALIGN(rta->rta_len))\n"
                "\t\tgoto badkey;\n"
                "\tkey += RTA_ALIGN(rta->rta_len);\n"
                "\tkeylen -= RTA_ALIGN(rta->rta_len);",
            ),
            # _aead_aes_fb_stage1_ahash_complete: GFP_ATOMIC & underflow check
            (
                "\t\ttmp = kmalloc(ctx->authsize, GFP_KERNEL);\n"
                "\t\tif (!tmp) {\n"
                "\t\t\terr = -ENOMEM;\n"
                "\t\t\tgoto ret;\n"
                "\t\t}\n"
                "\t\tscatterwalk_map_and_copy(tmp, rctx->fb_aes_src,",
                "\t\tif (req->cryptlen < ctx->authsize) {\n"
                "\t\t\terr = -EBADMSG;\n"
                "\t\t\tgoto ret;\n"
                "\t\t}\n"
                "\t\ttmp = kmalloc(ctx->authsize, GFP_ATOMIC);\n"
                "\t\tif (!tmp) {\n"
                "\t\t\terr = -ENOMEM;\n"
                "\t\t\tgoto ret;\n"
                "\t\t}\n"
                "\t\tscatterwalk_map_and_copy(tmp, rctx->fb_aes_src,",
            ),
            # _qcrypto_aead_aes_192_fallback: GFP_ATOMIC & underflow check
            (
                "\taes_req = skcipher_request_alloc(&ctx->cipher_aes192_fb->base,\n"
                "\t\t\t\t\t\tGFP_KERNEL);\n"
                "\tif (!aes_req)\n"
                "\t\treturn -ENOMEM;\n"
                "\tahash_req = ahash_request_alloc(ctx->ahash_aead_aes192_fb, GFP_KERNEL);",
                "\taes_req = skcipher_request_alloc(&ctx->cipher_aes192_fb->base,\n"
                "\t\t\t\t\t\tGFP_ATOMIC);\n"
                "\tif (!aes_req)\n"
                "\t\treturn -ENOMEM;\n"
                "\tahash_req = ahash_request_alloc(ctx->ahash_aead_aes192_fb, GFP_ATOMIC);",
            ),
            (
                "\tnbytes = req->cryptlen;\n"
                "\tif (!is_encrypt)\n"
                "\t\tnbytes -=  ctx->authsize;",
                "\tnbytes = req->cryptlen;\n"
                "\tif (!is_encrypt) {\n"
                "\t\tif (req->cryptlen < ctx->authsize)\n"
                "\t\t\tgoto ret;\n"
                "\t\tnbytes -= ctx->authsize;\n"
                "\t}",
            ),
            (
                "\t\t\ttmp = kmalloc(ctx->authsize, GFP_KERNEL);\n"
                "\t\t\tif (!tmp) {\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tgoto ret;\n"
                "\t\t\t}\n"
                "\t\t\t/* compare icv */",
                "\t\t\ttmp = kmalloc(ctx->authsize, GFP_ATOMIC);\n"
                "\t\t\tif (!tmp) {\n"
                "\t\t\t\trc = -ENOMEM;\n"
                "\t\t\t\tgoto ret;\n"
                "\t\t\t}\n"
                "\t\t\t/* compare icv */",
            ),
            # _copy_source: overflow check before nbytes + 64
            (
                "\tsrctx->orig_src = req->src;\n"
                "\tsrctx->data = kzalloc((req->nbytes + 64), GFP_ATOMIC);",
                "\tif (req->nbytes > U32_MAX - 64)\n"
                "\t\treturn -EINVAL;\n"
                "\tsrctx->orig_src = req->src;\n"
                "\tsrctx->data = kzalloc((req->nbytes + 64), GFP_ATOMIC);",
            ),
            # _sha_update: overflow checks & sg_last != NULL guard
            (
                "\t/* check for trailing buffer from previous updates and append it */\n"
                "\ttotal = req->nbytes + rctx->trailing_buf_len;",
                "\t/* check for trailing buffer from previous updates and append it */\n"
                "\tif (req->nbytes > U32_MAX - rctx->trailing_buf_len)\n"
                "\t\treturn -EINVAL;\n"
                "\ttotal = req->nbytes + rctx->trailing_buf_len;",
            ),
            (
                "\twhile (len < nbytes) {\n"
                "\t\tif ((len + sg_last->length) > nbytes)\n"
                "\t\t\tbreak;\n"
                "\t\tlen += sg_last->length;\n"
                "\t\tsg_last = sg_next(sg_last);\n"
                "\t}\n"
                "\tif (rctx->trailing_buf_len) {\n"
                "\t\tif (cp->ce_support.aligned_only)  {\n"
                "\t\t\trctx->data2 = kzalloc((req->nbytes + 64), GFP_ATOMIC);\n"
                "\t\t\tif (rctx->data2 == NULL)\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\tmemcpy(rctx->data2, staging,\n"
                "\t\t\t\t\t\trctx->trailing_buf_len);\n"
                "\t\t\tmemcpy((rctx->data2 + rctx->trailing_buf_len),\n"
                "\t\t\t\t\trctx->data, req->src->length);\n"
                "\t\t\tkzfree(rctx->data);\n"
                "\t\t\trctx->data = rctx->data2;\n"
                "\t\t\tsg_set_buf(&rctx->sg[0], rctx->data,\n"
                "\t\t\t\t\t(rctx->trailing_buf_len +\n"
                "\t\t\t\t\t\t\treq->src->length));\n"
                "\t\t\treq->src = rctx->sg;\n"
                "\t\t\tsg_mark_end(&rctx->sg[0]);\n"
                "\t\t} else {\n"
                "\t\t\tsg_mark_end(sg_last);\n"
                "\t\t\tmemset(rctx->sg, 0, sizeof(rctx->sg));\n"
                "\t\t\tsg_set_buf(&rctx->sg[0], staging,\n"
                "\t\t\t\t\t\trctx->trailing_buf_len);\n"
                "\t\t\tsg_mark_end(&rctx->sg[1]);\n"
                "\t\t\tsg_chain(rctx->sg, 2, req->src);\n"
                "\t\t\treq->src = rctx->sg;\n"
                "\t\t}\n"
                "\t} else\n"
                "\t\tsg_mark_end(sg_last);",
                "\twhile (len < nbytes && sg_last) {\n"
                "\t\tif ((len + sg_last->length) > nbytes)\n"
                "\t\t\tbreak;\n"
                "\t\tlen += sg_last->length;\n"
                "\t\tsg_last = sg_next(sg_last);\n"
                "\t}\n"
                "\tif (rctx->trailing_buf_len) {\n"
                "\t\tif (cp->ce_support.aligned_only)  {\n"
                "\t\t\tif (req->nbytes > U32_MAX - 64)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\trctx->data2 = kzalloc((req->nbytes + 64), GFP_ATOMIC);\n"
                "\t\t\tif (rctx->data2 == NULL)\n"
                "\t\t\t\treturn -ENOMEM;\n"
                "\t\t\tmemcpy(rctx->data2, staging,\n"
                "\t\t\t\t\t\trctx->trailing_buf_len);\n"
                "\t\t\tmemcpy((rctx->data2 + rctx->trailing_buf_len),\n"
                "\t\t\t\t\trctx->data, req->src->length);\n"
                "\t\t\tkzfree(rctx->data);\n"
                "\t\t\trctx->data = rctx->data2;\n"
                "\t\t\tsg_set_buf(&rctx->sg[0], rctx->data,\n"
                "\t\t\t\t\t(rctx->trailing_buf_len +\n"
                "\t\t\t\t\t\t\treq->src->length));\n"
                "\t\t\treq->src = rctx->sg;\n"
                "\t\t\tsg_mark_end(&rctx->sg[0]);\n"
                "\t\t} else {\n"
                "\t\t\tif (!sg_last)\n"
                "\t\t\t\treturn -EINVAL;\n"
                "\t\t\tsg_mark_end(sg_last);\n"
                "\t\t\tmemset(rctx->sg, 0, sizeof(rctx->sg));\n"
                "\t\t\tsg_set_buf(&rctx->sg[0], staging,\n"
                "\t\t\t\t\t\trctx->trailing_buf_len);\n"
                "\t\t\tsg_mark_end(&rctx->sg[1]);\n"
                "\t\t\tsg_chain(rctx->sg, 2, req->src);\n"
                "\t\t\treq->src = rctx->sg;\n"
                "\t\t}\n"
                "\t} else {\n"
                "\t\tif (!sg_last)\n"
                "\t\t\treturn -EINVAL;\n"
                "\t\tsg_mark_end(sg_last);\n"
                "\t}",
            ),
            # _sha_hmac_setkey: overflow guard & non-interruptible wait (prevents DMA UAF)
            (
                "\tin_buf = kzalloc(len + 64, GFP_KERNEL);",
                "\tif (len > UINT_MAX - 64) {\n"
                "\t\tahash_request_free(ahash_req);\n"
                "\t\treturn -EINVAL;\n"
                "\t}\n"
                "\tin_buf = kzalloc(len + 64, GFP_KERNEL);",
            ),
            (
                "\tif (ret == -EINPROGRESS || ret == -EBUSY) {\n"
                "\t\tret =\n"
                "\t\t\twait_for_completion_interruptible(\n"
                "\t\t\t\t\t\t&ahash_req_complete);\n"
                "\t\treinit_completion(&sha_ctx->ahash_req_complete);\n"
                "\t}",
                "\tif (ret == -EINPROGRESS || ret == -EBUSY) {\n"
                "\t\twait_for_completion(&ahash_req_complete);\n"
                "\t\tret = 0;\n"
                "\t}",
            ),
            # _sha_hmac_inner_hash: non-interruptible wait (prevents DMA UAF)
            (
                "\tif (ret == -EINPROGRESS || ret == -EBUSY) {\n"
                "\t\tret =\n"
                "\t\twait_for_completion_interruptible(&sha_ctx->ahash_req_complete);\n"
                "\t\treinit_completion(&sha_ctx->ahash_req_complete);\n"
                "\t}",
                "\tif (ret == -EINPROGRESS || ret == -EBUSY) {\n"
                "\t\twait_for_completion(&sha_ctx->ahash_req_complete);\n"
                "\t\tret = 0;\n"
                "\t}",
            ),
            # _qcrypto_probe: fix icc leaks, req_control alloc UAF, platform_support NULL & double-free
            (
                "\trc = icc_set_bw(pengine->icc_path, CRYPTO_AVG_BW, CRYPTO_PEAK_BW);\n"
                "\tif (rc) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to set high bandwidth\\n\");\n"
                "\t\tgoto exit_kzfree;\n"
                "\t}",
                "\trc = icc_set_bw(pengine->icc_path, CRYPTO_AVG_BW, CRYPTO_PEAK_BW);\n"
                "\tif (rc) {\n"
                "\t\tdev_err(&pdev->dev, \"failed to set high bandwidth\\n\");\n"
                "\t\tgoto exit_put_icc;\n"
                "\t}",
            ),
            (
                "\tif (pqcrypto_req_control == NULL) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto exit_unlock_mutex;\n"
                "\t}",
                "\tif (pqcrypto_req_control == NULL) {\n"
                "\t\trc = -ENOMEM;\n"
                "\t\tgoto err;\n"
                "\t}",
            ),
            (
                "\t\tplatform_support =\n"
                "\t\t\t(struct msm_ce_hw_support *)pdev->dev.platform_data;\n"
                "\t\tcp->platform_support.ce_shared = platform_support->ce_shared;",
                "\t\tplatform_support =\n"
                "\t\t\t(struct msm_ce_hw_support *)pdev->dev.platform_data;\n"
                "\t\tif (!platform_support) {\n"
                "\t\t\trc = -EINVAL;\n"
                "\t\t\tgoto err;\n"
                "\t\t}\n"
                "\t\tcp->platform_support.ce_shared = platform_support->ce_shared;",
            ),
            (
                "err:\n"
                "\t_qcrypto_remove_engine(pengine);\n"
                "\tkzfree(pqcrypto_req_control);\n"
                "exit_unlock_mutex:\n"
                "\tmutex_unlock(&cp->engine_lock);\n"
                "exit_qce_close:\n"
                "\tif (pengine->qce)\n"
                "\t\tqce_close(pengine->qce);\n"
                "exit_free_pdata:\n"
                "\ticc_set_bw(pengine->icc_path, 0, 0);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "exit_kzfree:",
                "err:\n"
                "\t_qcrypto_remove_engine(pengine);\n"
                "exit_unlock_mutex:\n"
                "\tmutex_unlock(&cp->engine_lock);\n"
                "exit_qce_close:\n"
                "\tif (pengine->qce)\n"
                "\t\tqce_close(pengine->qce);\n"
                "exit_free_pdata:\n"
                "\tif (pengine->icc_path)\n"
                "\t\ticc_set_bw(pengine->icc_path, 0, 0);\n"
                "\tplatform_set_drvdata(pdev, NULL);\n"
                "exit_put_icc:\n"
                "\tif (!IS_ERR_OR_NULL(pengine->icc_path))\n"
                "\t\ticc_put(pengine->icc_path);\n"
                "exit_kzfree:",
            ),
            # _qcrypto_debug_init: !CONFIG_DEBUG_FS IS_ERR_OR_NULL safety
            (
                "\t_debug_dent = debugfs_create_dir(\"qcrypto\", NULL);\n"
                "\tif (IS_ERR(_debug_dent)) {\n"
                "\t\tpr_debug(\"qcrypto debugfs_create_dir fail, error %ld\\n\",\n"
                "\t\t\t\tPTR_ERR(_debug_dent));\n"
                "\t\treturn PTR_ERR(_debug_dent);\n"
                "\t}\n"
                "\n"
                "\tsnprintf(name, DEBUG_MAX_FNAME-1, \"stats-%d\", 1);\n"
                "\t_debug_qcrypto = 0;\n"
                "\tdent = debugfs_create_file(name, 0644, _debug_dent,\n"
                "\t\t\t\t&_debug_qcrypto, &_debug_stats_ops);\n"
                "\tif (dent == NULL) {\n"
                "\t\tpr_debug(\"qcrypto debugfs_create_file fail, error %ld\\n\",\n"
                "\t\t\t\tPTR_ERR(dent));\n"
                "\t\trc = PTR_ERR(dent);\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\treturn 0;\n"
                "err:\n"
                "\tdebugfs_remove_recursive(_debug_dent);\n"
                "\treturn rc;",
                "\t_debug_dent = debugfs_create_dir(\"qcrypto\", NULL);\n"
                "\tif (IS_ERR_OR_NULL(_debug_dent)) {\n"
                "\t\trc = IS_ERR(_debug_dent) ? PTR_ERR(_debug_dent) : (IS_ENABLED(CONFIG_DEBUG_FS) ? -ENOMEM : 0);\n"
                "\t\tpr_debug(\"qcrypto debugfs_create_dir fail, error %d\\n\", rc);\n"
                "\t\t_debug_dent = NULL;\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "\n"
                "\tsnprintf(name, DEBUG_MAX_FNAME-1, \"stats-%d\", 1);\n"
                "\t_debug_qcrypto = 0;\n"
                "\tdent = debugfs_create_file(name, 0644, _debug_dent,\n"
                "\t\t\t\t&_debug_qcrypto, &_debug_stats_ops);\n"
                "\tif (IS_ERR_OR_NULL(dent)) {\n"
                "\t\trc = IS_ERR(dent) ? PTR_ERR(dent) : (IS_ENABLED(CONFIG_DEBUG_FS) ? -ENOMEM : 0);\n"
                "\t\tpr_debug(\"qcrypto debugfs_create_file fail, error %d\\n\", rc);\n"
                "\t\tgoto err;\n"
                "\t}\n"
                "\treturn 0;\n"
                "err:\n"
                "\tdebugfs_remove_recursive(_debug_dent);\n"
                "\t_debug_dent = NULL;\n"
                "\treturn rc;",
            ),
            # _qcrypto_init / _qcrypto_exit: destroy workqueue on error and exit
            (
                "\treturn platform_driver_register(&__qcrypto);\n"
                "}\n"
                "\n"
                "static void __exit _qcrypto_exit(void)\n"
                "{\n"
                "\tpr_debug(\"%s Unregister QCRYPTO\\n\", __func__);\n"
                "\tdebugfs_remove_recursive(_debug_dent);\n"
                "\tplatform_driver_unregister(&__qcrypto);\n"
                "}",
                "\t{\n"
                "\t\tint rc = platform_driver_register(&__qcrypto);\n"
                "\n"
                "\t\tif (rc)\n"
                "\t\t\tdestroy_workqueue(pcp->resp_wq);\n"
                "\t\treturn rc;\n"
                "\t}\n"
                "}\n"
                "\n"
                "static void __exit _qcrypto_exit(void)\n"
                "{\n"
                "\tpr_debug(\"%s Unregister QCRYPTO\\n\", __func__);\n"
                "\tdebugfs_remove_recursive(_debug_dent);\n"
                "\tplatform_driver_unregister(&__qcrypto);\n"
                "\tdestroy_workqueue(qcrypto_dev.resp_wq);\n"
                "}",
            ),
        ],
    )
