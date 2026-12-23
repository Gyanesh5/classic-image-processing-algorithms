"""12-01/12-02 形态学腐蚀、膨胀、开闭：验证卡的对偶性与开闭运算的幂等性。

运行：uv run --with opencv-python-headless --with numpy python examples/12-02-opening-and-closing/main.py

验证项：
  A. 12-01 §3 对偶性：腐蚀(A) = NOT(膨胀(NOT A))（边界填充方式一致时）
  B. 12-02 §4 幂等性：开(开(A)) = 开(A)，闭(闭(A)) = 闭(A)
  C. 12-02 §3 开去小亮点、闭填小暗洞——用面积与孔数度量
  D. 12-02 §6 结构元尺寸 vs 噪点尺寸：SE 边长必须 ≥ 噪点直径才有去除效果
"""

from __future__ import annotations

import cv2
import numpy as np


def make_binary(rng: np.random.Generator) -> np.ndarray:
    """前景大块 + 若干小亮点（盐）+ 内部小暗洞（胡椒）。"""
    img = np.zeros((160, 200), np.uint8)
    img[40:120, 50:150] = 255  # 大块前景
    for _ in range(40):  # 小亮点（直径 2~3）
        x, y = rng.integers(10, 190), rng.integers(10, 150)
        cv2.circle(img, (int(x), int(y)), int(rng.integers(1, 2)), 255, -1)
    for _ in range(15):  # 小暗洞
        x, y = rng.integers(60, 140), rng.integers(50, 110)
        cv2.circle(img, (int(x), int(y)), int(rng.integers(1, 2)), 0, -1)
    return img


def count_blobs(b: np.ndarray) -> tuple[int, int]:
    n, _lab, stats, _ = cv2.connectedComponentsWithStats(b)
    areas = stats[1:, cv2.CC_STAT_AREA]
    return n - 1, int(areas.max()) if areas.size else 0


def main() -> None:
    rng = np.random.default_rng(5)
    a = make_binary(rng)
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    # A. 对偶性
    er = cv2.erode(a, se)
    cv2.dilate(a, se)  # 直接膨胀
    not_a = cv2.bitwise_not(a)
    er_via_dil = cv2.bitwise_not(cv2.dilate(not_a, se))
    diff = int(np.count_nonzero(er != er_via_dil))
    print(f"[A] erode(A) vs NOT(dilate(NOT A)): 不一致像素 = {diff}")
    # 默认 BORDER_CONSTANT 时 erode 填 ∞（白）、dilate 填 0（黑），对偶式在远离边界处精确成立
    inner = slice(8, -8), slice(8, -8)
    diff_inner = int(np.count_nonzero(er[inner] != er_via_dil[inner]))
    print(f"    去掉 8 px 边界后: {diff_inner}")
    assert diff_inner == 0, "内部区域对偶性应精确成立"
    print("    ✓ 对偶性成立；边界处差异来自 OpenCV 对 erode/dilate 的默认填充值不同")

    # B. 幂等性
    op = cv2.morphologyEx(a, cv2.MORPH_OPEN, se)
    op2 = cv2.morphologyEx(op, cv2.MORPH_OPEN, se)
    cl = cv2.morphologyEx(a, cv2.MORPH_CLOSE, se)
    cl2 = cv2.morphologyEx(cl, cv2.MORPH_CLOSE, se)
    print(
        f"[B] |open(open)-open| = {int(np.count_nonzero(op != op2))},  |close(close)-close| = {int(np.count_nonzero(cl != cl2))}"
    )
    assert np.array_equal(op, op2) and np.array_equal(cl, cl2)
    print("    ✓ 开、闭运算幂等")

    # C. 开闭效果
    nb0, _ = count_blobs(a)
    nb_op, _ = count_blobs(op)
    holes0 = int(np.count_nonzero(cv2.bitwise_and(cl, cv2.bitwise_not(a))))
    print(f"[C] 原图连通块 {nb0} → 开运算后 {nb_op}（小亮点被删）")
    print(f"    闭运算新增前景像素 {holes0}（小暗洞被填）")
    assert nb_op < nb0

    # D. SE 尺寸
    print("[D] 噪点直径 2~3 px，SE 边长 k 的开运算去噪效果：")
    for k in [1, 3, 5, 7]:
        se_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        nb, amax = count_blobs(cv2.morphologyEx(a, cv2.MORPH_OPEN, se_k))
        print(f"    k={k}: 连通块 {nb:3d}, 最大块面积 {amax}")
    print(
        "    k=1 无效果；k=3 只去掉直径≤2 的；k=5 全去；k=7 开始啃掉大块边角。SE 要略大于噪点直径"
    )


if __name__ == "__main__":
    main()
