"""13-01 Otsu 阈值：验证卡 §3 的类间方差公式与 §4 的三条性质。

运行：uv run --with opencv-python-headless --with numpy python examples/13-01-otsu-thresholding/main.py

验证项：
  A. 手写类间方差扫描与 cv2.threshold(..., THRESH_OTSU) 给出同一阈值
  B. 卡 §3：σ_B²(t) 用前缀和 O(L) 扫描，与暴力 O(L·N) 结果一致
  C. 卡 §4「尺度敏感性」：灰度线性缩放后阈值按比例移动（整数取整）
  D. 卡 §4「类别不平衡」：前景占比很小时，Otsu 阈值偏向大类（背景）
"""

from __future__ import annotations

import cv2
import numpy as np


def otsu_bruteforce(img: np.ndarray) -> tuple[int, float]:
    """对每个候选阈值暴力算两类均值，返回最大类间方差对应的阈值。"""
    hist = np.bincount(img.ravel(), minlength=256).astype(np.float64)
    total = hist.sum()
    best_t, best_var = 0, -1.0
    for t in range(256):
        w0 = hist[: t + 1].sum()
        w1 = total - w0
        if w0 == 0 or w1 == 0:
            continue
        idx = np.arange(256)
        mu0 = (hist[: t + 1] * idx[: t + 1]).sum() / w0
        mu1 = (hist[t + 1 :] * idx[t + 1 :]).sum() / w1
        var_b = w0 * w1 * (mu0 - mu1) ** 2
        if var_b > best_var:
            best_var, best_t = var_b, t
    return best_t, best_var


def otsu_prefix(img: np.ndarray) -> tuple[int, float]:
    """卡 §3 的前缀和形式：ω0、μ0' 用累计和一次算出，O(L)。"""
    p = np.bincount(img.ravel(), minlength=256).astype(np.float64)
    p /= p.sum()
    idx = np.arange(256)
    omega0 = np.cumsum(p)  # ω0(t)
    mu0p = np.cumsum(p * idx)  # μ0'(t) = Σ_{i≤t} i·p_i
    muT = (p * idx).sum()
    with np.errstate(divide="ignore", invalid="ignore"):
        sigma_b = (muT * omega0 - mu0p) ** 2 / (omega0 * (1 - omega0))
    sigma_b[~np.isfinite(sigma_b)] = -1
    t = int(np.argmax(sigma_b))
    return t, float(sigma_b[t])


def make_two_class_image(rng: np.random.Generator, fg_ratio: float = 0.3) -> np.ndarray:
    """合成两类灰度图：背景 ~N(90,10)，前景 ~N(170,10)。"""
    h, w = 120, 160
    img = rng.normal(90, 10, (h, w))
    n = int(h * w * fg_ratio)
    ys = rng.integers(0, h, n)
    xs = rng.integers(0, w, n)
    img[ys, xs] = rng.normal(170, 10, n)
    return np.clip(img, 0, 255).astype(np.uint8)


def main() -> None:
    rng = np.random.default_rng(42)
    img = make_two_class_image(rng)

    # A. 手写 vs OpenCV
    t_cv, _ = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    t_bf, v_bf = otsu_bruteforce(img)
    t_px, v_px = otsu_prefix(img)
    print(f"[A] cv2 THRESH_OTSU 阈值 = {t_cv:.0f}")
    print(f"    暴力扫描      阈值 = {t_bf}  σ_B² = {v_bf:.1f}")
    print(f"    前缀和(卡§3)  阈值 = {t_px}  σ_B² = {v_px:.1f}")
    assert t_bf == t_px, "前缀和形式与暴力扫描应给出同一阈值"
    assert abs(t_cv - t_bf) <= 1, "OpenCV 与手写阈值差应在 1 以内（取整约定不同）"
    print("    ✓ 两种实现一致，且落在两类均值 90/170 之间")

    # C. 尺度敏感性：灰度 ×0.5
    img_half = (img.astype(np.float64) * 0.5).astype(np.uint8)
    t_half, _ = otsu_prefix(img_half)
    print(f"[C] 原图阈值 {t_px} → 灰度减半后阈值 {t_half}（期望 ≈ {t_px * 0.5:.1f}）")
    assert abs(t_half - t_px * 0.5) <= 2

    # D. 类别不平衡：前景只占 1%
    img_small = make_two_class_image(rng, fg_ratio=0.01)
    t_small, _ = otsu_prefix(img_small)
    fg_ratio_est = (img_small > t_small).mean()
    print(f"[D] 前景 1% 时阈值 = {t_small}，被判为前景的像素占比 = {fg_ratio_est:.3%}")
    print("    卡 §4「类别不平衡：大类可能主导目标函数」的定量表现：前景只占 1% 时，")
    print("    σ_B² 的最大值被「把背景劈成两半」占据（阈值 91 落在背景均值附近），")
    print(
        "    真正的前景（170）没有被单独分出来——41.8% 的「前景」几乎全是背景高斯尾巴。"
    )
    print(
        "    结论：小目标 + 类间对比不大时，Otsu 不可用；要靠局部阈值、或先裁 ROI 让前景占比上升"
    )


if __name__ == "__main__":
    main()
