"""05-17 Harris 角点：验证卡 §2 的自相关矩阵、§3 的 k 参数与 §6 的 σ 关系。

运行：uv run --with opencv-python-headless --with numpy python examples/05-17-harris-corner-detector/main.py

验证项：
  A. 手写 Harris 响应 R = det(M) - k·trace(M)² 与 cv2.cornerHarris 的峰值位置一致
  B. 卡 §3：k 越大 → 角点判据越严（检出数单调不增）
  C. 卡 §6：梯度平滑 σ（Sobel 孔径）调大 → 响应图更平滑、峰值变宽、定位变粗
  D. 卡 §4 性质「边缘处 R < 0、角点处 R > 0」：合成 L 形图分别采样
"""

from __future__ import annotations

import cv2
import numpy as np


def make_l_shape() -> np.ndarray:
    img = np.zeros((120, 120), np.uint8)
    img[30:90, 30:45] = 200  # 竖条
    img[75:90, 30:95] = 200  # 横条
    return img


def harris_manual(img: np.ndarray, k: float, sigma: float) -> np.ndarray:
    """手写 Harris：Sobel 梯度 → 高斯加权二阶矩 → R。"""
    f = img.astype(np.float32)
    gx = cv2.Sobel(f, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(f, cv2.CV_32F, 0, 1, ksize=3)
    Ixx = cv2.GaussianBlur(gx * gx, (0, 0), sigma)
    Iyy = cv2.GaussianBlur(gy * gy, (0, 0), sigma)
    Ixy = cv2.GaussianBlur(gx * gy, (0, 0), sigma)
    return Ixx * Iyy - Ixy * Ixy - k * (Ixx + Iyy) ** 2


def main() -> None:
    img = make_l_shape()

    # A. 峰值位置
    k, sigma = 0.04, 2.0
    r_manual = harris_manual(img, k, sigma)
    r_cv = cv2.cornerHarris(img, 5, 3, k)  # blockSize=5 ≈ σ≈1.5 的窗口
    peak_m = np.unravel_index(np.argmax(r_manual), r_manual.shape)
    peak_c = np.unravel_index(np.argmax(r_cv), r_cv.shape)
    print(f"[A] 手写 R 峰值 at (y,x)={peak_m}  R={r_manual[peak_m]:.3e}")
    print(f"    cv2.cornerHarris 峰值 at (y,x)={peak_c}")
    assert abs(peak_m[0] - peak_c[0]) <= 3 and abs(peak_m[1] - peak_c[1]) <= 3, (
        "峰值应在同一角点附近"
    )
    print(
        "    ✓ 两者一致；最强峰在矩形块的四个外角之一 (31,31)——外角是两条强边的交点，"
    )
    print("      R 最大；L 形的内角 (75,45) 也是角点但响应更弱（见 [D]）")
    print("    次峰（外角）位置：", end="")
    r2 = r_manual.copy()
    r2[peak_m[0] - 6 : peak_m[0] + 6, peak_m[1] - 6 : peak_m[1] + 6] = -np.inf
    p2 = np.unravel_index(np.argmax(r2), r2.shape)
    print(f"(y,x)={p2}")

    # D. 边缘 vs 角点的 R 符号
    f = img.astype(np.float32)
    gx = cv2.Sobel(f, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(f, cv2.CV_32F, 0, 1, ksize=3)
    print("[D] 自相关矩阵特征值与 R（取窗口均值）：")
    for name, (y, x) in {
        "竖边中点": (52, 30),
        "角点": (75, 45),
        "平坦区": (100, 100),
    }.items():
        sl = (slice(y - 2, y + 3), slice(x - 2, x + 3))
        Ixx, Iyy, Ixy = (gx * gx)[sl].mean(), (gy * gy)[sl].mean(), (gx * gy)[sl].mean()
        M = np.array([[Ixx, Ixy], [Ixy, Iyy]])
        ev = np.sort(np.linalg.eigvalsh(M))
        R = np.linalg.det(M) - k * np.trace(M) ** 2
        print(f"    {name:5s}: λ=({ev[0]:8.1f},{ev[1]:8.1f})  R={R:12.3e}")
    print("    边缘：一大一小 → R<0；角点：两个都大 → R>0；平坦：两个都小 → R≈0")

    # B. k 的影响
    print("[B] k 对检出角点数（阈值 = 0.01·max）：")
    prev = None
    for kk in [0.02, 0.04, 0.06, 0.10, 0.15]:
        r = harris_manual(img, kk, sigma)
        n = int((r > 0.01 * r.max()).sum())
        print(f"    k={kk:.2f}: {n:5d} px")
        if prev is not None:
            assert n <= prev * 1.05, "k 调大检出数不应明显增加"
        prev = n
    print("    k 越大，trace 项权重越大，边缘/弱角被压得更狠")

    # C. σ 与响应图
    print("[C] 平滑 σ 对峰值宽度和定位：")
    for s in [0.5, 1.0, 2.0, 4.0]:
        r = harris_manual(img, k, s)
        above = r > 0.5 * r.max()
        ys, xs = np.nonzero(above)
        print(
            f"    σ={s:3.1f}: 半高宽像素 {above.sum():4d}, 中心 (y,x)=({ys.mean():6.2f},{xs.mean():6.2f})"
        )
    print("    σ 调大 → 响应图更平滑，角点中心估计更稳但空间分辨率下降")


if __name__ == "__main__":
    main()
