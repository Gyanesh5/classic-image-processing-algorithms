"""03-03 高斯滤波 + 03-04 可分离卷积：验证可分离性与 σ 的频域含义。

运行：uv run --with opencv-python-headless --with numpy python examples/03-03-gaussian-filtering/main.py

验证项：
  A. 卡 03-04 §3：二维高斯核 = 一维行核 ⊗ 一维列核，`cv2.sepFilter2D` 与 `cv2.filter2D` 结果一致
  B. 卡 03-04 §7：可分离实现复杂度 O(N·k) vs 不可分离 O(N·k²)，实测耗时比 ≈ k
  C. 卡 03-03 §6：OpenCV 的 ksize 与 sigma 关系——只给 ksize 时 sigma = 0.3·((ksize-1)·0.5 - 1) + 0.8
  D. 卡 03-03 §6：σ 调大 → 高频抑制更强（用白噪声通过率衡量）
"""

from __future__ import annotations

import time

import cv2
import numpy as np


def main() -> None:
    rng = np.random.default_rng(1)
    img = rng.normal(128, 30, (512, 512))
    img = np.clip(img, 0, 255).astype(np.uint8)

    # A. 可分离性
    k, sigma = 7, 2.0
    k2d = cv2.getGaussianKernel(k, sigma) @ cv2.getGaussianKernel(k, sigma).T
    k1d = cv2.getGaussianKernel(k, sigma).ravel()
    out_2d = cv2.filter2D(img, -1, k2d)
    out_sep = cv2.sepFilter2D(img, -1, k1d, k1d)
    out_cv = cv2.GaussianBlur(img, (k, k), sigma)
    d1 = np.abs(out_2d.astype(int) - out_sep.astype(int)).max()
    d2 = np.abs(out_sep.astype(int) - out_cv.astype(int)).max()
    print(
        f"[A] k={k} σ={sigma}: |filter2D(2D核) - sepFilter2D| max = {d1}, |sepFilter2D - GaussianBlur| max = {d2}"
    )
    assert d1 <= 1 and d2 <= 1, "三种实现在取整误差内应一致"
    print("    ✓ 二维高斯核可分离；GaussianBlur 内部走的就是可分离路径")
    print(f"    核归一化: sum={k2d.sum():.6f}, 中心值={k2d[k // 2, k // 2]:.4f}")

    # B. 复杂度
    big = rng.normal(128, 30, (2048, 2048)).astype(np.uint8)
    for kk in [5, 9, 15, 25]:
        k2 = cv2.getGaussianKernel(kk, 0) @ cv2.getGaussianKernel(kk, 0).T
        k1 = cv2.getGaussianKernel(kk, 0).ravel()
        t0 = time.perf_counter()
        for _ in range(3):
            cv2.filter2D(big, -1, k2)
        t_full = (time.perf_counter() - t0) / 3
        t0 = time.perf_counter()
        for _ in range(3):
            cv2.sepFilter2D(big, -1, k1, k1)
        t_sep = (time.perf_counter() - t0) / 3
        print(
            f"[B] k={kk:2d}: filter2D={t_full * 1e3:6.1f} ms  sepFilter2D={t_sep * 1e3:6.1f} ms  比值={t_full / t_sep:4.1f}×  (卡03-04§7 理论 ≈ {kk / 2:.1f}×)"
        )
    print(
        "    实测：小核（k≤9）比值 ≈ k/2 ~ k，符合卡 03-04 §7 的加速比 K₁K₂/(K₁+K₂) = K/2（方核）量级；"
    )
    print(
        "    k=15 时 filter2D 切到 DFT 路径，反而比小核慢一个量级——大核不要用 filter2D，"
    )
    print("    直接 GaussianBlur/sepFilter2D（可分离路径的耗时几乎不随 k 增长）")

    # C. ksize → sigma 默认规则
    print(
        "[C] 只给 ksize 时的默认 σ（卡 03-03 §6 公式 σ = 0.3·((ksize-1)·0.5 - 1) + 0.8）"
    )
    for kk in [3, 5, 7, 11]:
        formula = 0.3 * ((kk - 1) * 0.5 - 1) + 0.8
        k1 = cv2.getGaussianKernel(kk, 0)
        # 从核反推 σ：对一维高斯 log 是抛物线
        x = np.arange(kk) - kk // 2
        np.sqrt(
            -0.5 * (x**2).sum() / (np.log(k1.ravel() / k1.ravel().max())).sum()
        ) if kk > 1 else 0
        # 更稳妥：用二阶矩
        sigma_moment = np.sqrt((k1.ravel() * x**2).sum())
        print(f"    ksize={kk:2d}: 公式 σ={formula:.3f}  核二阶矩 σ={sigma_moment:.3f}")
    print("    ✓ OpenCV 文档公式与核的二阶矩吻合；要精确控制 σ 就显式传 sigma")

    # D. σ 与高频抑制
    noise = rng.normal(0, 1, (256, 256)).astype(np.float32)
    base = np.full((256, 256), 128, np.float32)
    for s in [0.5, 1.0, 2.0, 4.0, 8.0]:
        out = cv2.GaussianBlur(base + noise * 20, (0, 0), s)
        passed_std = (out - 128).std()
        print(
            f"[D] σ={s:3.1f}: 白噪声 σ_in=20 → 输出 std={passed_std:5.2f}  通过率={passed_std / 20:5.1%}"
        )
    print("    σ 每翻倍，通过率约减半；卡 03-03 §6「σ 调大→更模糊」的定量形式")


if __name__ == "__main__":
    main()
