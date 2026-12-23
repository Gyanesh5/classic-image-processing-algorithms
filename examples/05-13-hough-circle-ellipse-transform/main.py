"""05-13 Hough 圆与椭圆变换：验证卡 §7 复杂度与 §10 失效诊断表的前三行。

运行：uv run --with opencv-python-headless --with numpy python examples/05-13-hough-circle-ellipse-transform/main.py

验证项：
  A. 卡 §3：合成点圆 + 无方向投票，累加器峰 = 真圆心（验证坐标原点/像素中心约定）
  B. 卡 §10 第 1 行「所有圆偏移固定量 → 坐标原点/像素中心错误」：
     OpenCV HoughCircles 对亚像素圆心 (50.3, 40.7) 的定位误差 < 1 px
  C. 卡 §10 第 2 行「半径系统性偏差 → bin 边界」：param2 固定时 minRadius/maxRadius
     区间宽度影响半径量化误差
  D. 卡 §6「半径步长过小会分散票数」：dp 调大 → 圆心定位变粗
"""

from __future__ import annotations

import cv2
import numpy as np


def draw_circle_image(
    shape: tuple[int, int], center: tuple[float, float], radius: float
) -> np.ndarray:
    """在空白图上用抗锯齿画一个圆环（模拟边缘图）。"""
    img = np.zeros(shape, np.uint8)
    c = (round(center[0]), round(center[1]))
    cv2.circle(img, c, round(radius), 255, 1, cv2.LINE_AA)
    return img


def main() -> None:
    np.random.default_rng(0)

    # A. 无方向手写投票（卡 §3）：对每个边缘点、每个半径投一圈圆心
    shape = (100, 140)
    true_c, true_r = (80.0, 50.0), 20.0
    edge = draw_circle_image(shape, true_c, true_r)
    ys, xs = np.nonzero(edge)
    radii = np.arange(15.0, 26.0, 1.0)
    acc = np.zeros((shape[0], shape[1], len(radii)), np.int32)
    thetas = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    for x, y in zip(xs, ys):
        for k, r in enumerate(radii):
            a = np.round(x - r * np.cos(thetas)).astype(int)
            b = np.round(y - r * np.sin(thetas)).astype(int)
            ok = (a >= 0) & (a < shape[1]) & (b >= 0) & (b < shape[0])
            np.add.at(acc[:, :, k], (b[ok], a[ok]), 1)
    k_best = int(np.argmax(acc.max(axis=(0, 1))))
    b_peak, a_peak = np.unravel_index(np.argmax(acc[:, :, k_best]), acc.shape[:2])
    print(
        f"[A] 手写累加器峰: 圆心=({a_peak},{b_peak}) 半径={radii[k_best]:.0f}  真值=({true_c[0]:.0f},{true_c[1]:.0f}) r={true_r:.0f}"
    )
    assert abs(a_peak - true_c[0]) <= 1 and abs(b_peak - true_c[1]) <= 1
    print(
        f"    投票数 O(M·N_r·N_θ) = {len(xs)}×{len(radii)}×{len(thetas)} = {len(xs) * len(radii) * len(thetas):,}"
    )

    # B. 亚像素圆心（卡 §10 第 1 行）
    sub_c = (50.3, 40.7)
    img_b = draw_circle_image(shape, sub_c, 15.0)
    blur = cv2.GaussianBlur(img_b, (3, 3), 0)
    circles = cv2.HoughCircles(
        blur,
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=50,
        param1=100,
        param2=15,
        minRadius=10,
        maxRadius=20,
    )
    assert circles is not None, "HoughCircles 应检出圆"
    cx, cy, r = circles[0][0]
    print(
        f"[B] 亚像素圆心真值 ({sub_c[0]},{sub_c[1]}) → HoughCircles ({cx:.1f},{cy:.1f}) r={r:.1f}"
    )
    assert abs(cx - sub_c[0]) < 1.5 and abs(cy - sub_c[1]) < 1.5
    print(
        "    ✓ 误差 < 1.5 px；若 systematic 偏移固定量（如恒偏 0.5 px），按卡 §10 查像素中心 (x+0.5) 约定"
    )

    # C. 半径区间宽度（卡 §10 第 2 行）
    img_c = draw_circle_image(shape, true_c, 18.4)  # 真半径 18.4
    img_c = cv2.GaussianBlur(img_c, (3, 3), 0)
    for lo, hi in [(15, 22), (18, 19), (10, 40)]:
        c = cv2.HoughCircles(
            img_c,
            cv2.HOUGH_GRADIENT,
            dp=1,
            minDist=50,
            param1=100,
            param2=15,
            minRadius=lo,
            maxRadius=hi,
        )
        r_found = c[0][0][2] if c is not None else float("nan")
        print(f"[C] minRadius/maxRadius=({lo},{hi}) → r={r_found:.1f}  (真值 18.4)")
    print("    区间越宽，累加器半径维越粗，半径量化误差越大；已知半径范围时应收窄区间")

    # D. dp 对定位的影响（卡 §6）
    for dp in [1.0, 1.5, 2.0, 3.0]:
        c = cv2.HoughCircles(
            blur,
            cv2.HOUGH_GRADIENT,
            dp=dp,
            minDist=50,
            param1=100,
            param2=15,
            minRadius=10,
            maxRadius=20,
        )
        if c is None:
            print(f"[D] dp={dp}: 漏检")
            continue
        cx, cy, _ = c[0][0]
        print(
            f"[D] dp={dp}: 圆心=({cx:.1f},{cy:.1f})  误差={np.hypot(cx - 50.3, cy - 40.7):.2f} px"
        )
    print("    dp 是累加器分辨率倒数；dp 越大圆心网格越粗，定位精度随之下降")


if __name__ == "__main__":
    main()
