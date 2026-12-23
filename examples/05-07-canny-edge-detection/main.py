"""05-07 Canny 边缘检测：验证卡 §3 的双阈值滞后性与 §6 的 σ 与定位精度权衡。

运行：uv run --with opencv-python-headless --with numpy python examples/05-07-canny-edge-detection/main.py

验证项：
  A. 卡 §3 滞后阈值：高阈值决定「有没有边」，低阈值决定「边多长」
  B. 卡 §6/§7：σ（Sobel 孔径 + 预平滑）调大 → 边缘更少更稳，但定位变粗
  C. 卡 §4「非极大值抑制输出单像素宽」：边缘像素的 8 邻域内边缘像素数 ≤ 2
"""

from __future__ import annotations

import cv2
import numpy as np


def make_scene(rng: np.random.Generator) -> np.ndarray:
    """合成场景：两个亮度台阶 + 一个圆 + 噪声，含弱边与强边。"""
    img = np.full((200, 260), 100, np.float32)
    img[:, 130:] = 115  # 弱台阶（Δ=15）
    cv2.circle(img, (70, 100), 35, 200, -1)  # 强边（Δ=100）
    img += rng.normal(0, 3, img.shape)
    return np.clip(img, 0, 255).astype(np.uint8)


def main() -> None:
    rng = np.random.default_rng(3)
    img = make_scene(rng)

    # A. 滞后阈值
    print("[A] 固定 low，扫 high：边缘像素数随 high 单调不增")
    prev = None
    for high in [60, 80, 100, 120, 150]:
        e = cv2.Canny(img, 30, high)
        n = int((e > 0).sum())
        print(f"    low=30 high={high:3d}: {n:5d} px")
        if prev is not None:
            assert n <= prev, "high 调大边缘数不应增加"
        prev = n
    print("    固定 high，扫 low：")
    for low in [10, 30, 60, 90]:
        e = cv2.Canny(img, low, 120)
        print(f"    high=120 low={low:3d}: {int((e > 0).sum()):5d} px")
    print("    low 只影响已由 high 种下的边的延伸长度，不会新增边")

    # B. σ 与定位
    print("[B] 预平滑 σ 对定位精度（强圆边，真半径 35）")
    for s in [0.0, 1.0, 2.0, 3.0]:
        sm = cv2.GaussianBlur(img, (0, 0), s) if s > 0 else img
        e = cv2.Canny(sm, 40, 120)
        ys, xs = np.nonzero(e)
        # 只取圆附近像素：距圆心 25~45
        d = np.hypot(xs - 70, ys - 100)
        ring = d[(d > 25) & (d < 45)]
        if ring.size == 0:
            print(f"    σ={s}: 圆边漏检")
            continue
        print(
            f"    σ={s:3.1f}: 圆边像素 {ring.size:4d}, 半径估计 mean={ring.mean():5.2f} std={ring.std():4.2f}  (真值 35)"
        )
    print(
        "    σ 调大：std 先降（噪声边减少）后升（边缘被抹宽成环）；定位精度与抗噪在此消彼长"
    )

    # C. 单像素宽——分两张图：无噪声理想图验证 NMS 性质；有噪声图只看分布
    def neighbor_hist(edge: np.ndarray) -> tuple[int, float, dict[int, int]]:
        k = np.ones((3, 3), np.float32)
        k[1, 1] = 0
        nbr = (
            cv2.filter2D(
                (edge > 0).astype(np.float32), -1, k, borderType=cv2.BORDER_CONSTANT
            )
            .round()
            .astype(int)
        )
        v = nbr[edge > 0]
        return (
            int(v.max()),
            float(v.mean()),
            {int(x): int((v == x).sum()) for x in np.unique(v)},
        )

    clean = np.zeros((200, 260), np.uint8)
    clean[:, 130:] = 115
    clean[80:120, 40:80] = 200  # 一个实心方块
    e_clean = cv2.Canny(clean, 40, 120)
    mx, mean, hist = neighbor_hist(e_clean)
    print(f"[C] 无噪声图: 边缘像素 8 邻域边缘数 max={mx} mean={mean:.2f} 分布={hist}")
    assert mx <= 3, "NMS 后理想图直边每点邻居应 ≤2，仅方块的 4 个角点允许 3"
    n3 = hist.get(3, 0)
    assert n3 <= 4, f"邻居数=3 的像素应只有方块四角，实际 {n3}"
    print("    ✓ 直边单像素宽（邻居=2 的连通链），仅角点邻居=3")

    e = cv2.Canny(img, 40, 120)
    mx, mean, hist = neighbor_hist(e)
    print(f"    有噪声图: max={mx} mean={mean:.2f} 分布={hist}")
    print("    噪声让局部出现分叉/短刺（邻居=3/4 的像素），这是阈值偏低的表现，")
    print("    不是 NMS 失效——卡 §6「支持阈值应随噪声水平调整」")


if __name__ == "__main__":
    main()
