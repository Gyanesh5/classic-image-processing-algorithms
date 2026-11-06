---
id: "10-04"
title: PDE 耦合修复
chapter: "10"
family:
  - PDE 修复
  - 各向异性扩散
  - 等照度线传播
status: 复核
formulation: 连续 PDE / 结构张量扩散
first_published: 2000s（待核验）
source: 图像修复与各向异性扩散文献群；具体题录待核验
implementations:
  - 自定义结构张量、扩散张量和显式/半隐式 PDE
---

# PDE 耦合修复

## 1. 问题与假设
在缺失区域内同时传播颜色和结构方向，使等照度线沿洞边界自然延伸。与单一调和扩散不同，扩散张量根据局部结构选择沿边缘或跨边缘的扩散强度。
假设边界能提供可靠的方向信息，缺失区可由局部结构张量描述；纹理不要求显式合成。结构估计错误、洞过大或噪声强时，方向场会漂移，PDE 可能把错误线条延伸到洞内。
## 2. 数学定义
令 $u$ 为待修复图像，$\nabla u$ 为主图像梯度，$\mathbf J_\sigma=\nabla u_\sigma\nabla u_\sigma^{\mathsf T}*G_\sigma$ 为结构张量，$\mathbf D(\mathbf J_\sigma)$ 为对称正定扩散张量。耦合演化写为
$$
\frac{\partial u}{\partial t}
=\nabla\cdot\left(\mathbf D(\mathbf J_\sigma)\nabla u\right)
+\mu\,\mathbf v\cdot\nabla u,
$$
其中 $\mathbf v$ 是由等照度线方向估计的传播场，$\mu\geq0$ 控制方向项。扩散张量的特征值可取
$$
\lambda_\parallel=\alpha,\qquad
\lambda_\perp=\alpha+\beta e^{-\kappa/\operatorname{tr}\mathbf J},
$$
使沿边缘扩散强、跨边缘扩散弱。外部边界采用 Neumann，洞边界固定为已知像素；缺失区掩码内的数据项为零。
## 3. 核心推导
对结构张量作特征分解
$$
\mathbf J_\sigma
=\mathbf e_\parallel\mathbf e_\parallel^{\mathsf T}\lambda_1
+\mathbf e_\perp\mathbf e_\perp^{\mathsf T}\lambda_2,
$$
令扩散张量与特征方向对齐：
$$
\mathbf D
=\lambda_\parallel\mathbf e_\parallel\mathbf e_\parallel^{\mathsf T}
+\lambda_\perp\mathbf e_\perp\mathbf e_\perp^{\mathsf T}.
$$
于是扩散通量为 $\mathbf q=-\mathbf D\nabla u$，方程可写成 $\partial_tu=-\nabla\cdot\mathbf q$。在平坦区域，特征值差异小，近似各向同性平滑；在边缘处，跨边缘通量被抑制。
传播项 $\mu\mathbf v\cdot\nabla u$ 可通过对流差分离散，必须满足稳定性条件并保持已知像素不动。
## 4. 解的性质
固定张量时扩散方程是线性的；联合更新 $u$ 和张量则非线性。扩散张量非负且边界条件合适时，解通常保持稳定，但不保证唯一或恢复真实纹理。
方向估计由图像自身驱动，存在自增强风险：错误线条越平滑，结构张量越支持它。最大最小值性质取决于传播项和离散格式，不能直接从纯扩散推广。
## 5. 离散算法
```text
1. 标记缺失区，初始化 u 和应用结构估计的平滑图。
2. 计算结构张量、特征方向和扩散张量。
3. 对内部像素作张量扩散通量差分。
4. 加入等照度线传播项，固定已知像素。
5. 采用小步长或半隐式格式推进，定期重算张量。
6. 检查方向场、残差、CFL 条件和边界连续性。
```
洞边界需要使用单侧差分或 ghost 值；不能让缺失像素污染已知区的结构张量。
## 6. 参数与尺度
$\sigma$ 定义结构估计尺度，$\alpha,\beta,\kappa$ 控制基础扩散、各向异性和边缘阈值，$\mu$ 控制传播强度。它们都随像素尺度、噪声水平和强度归一化变化。
时间步长 $\Delta t$ 必须满足显式扩散稳定条件；图像越大，绝对计算时间越长。洞越大，需要更多迭代或更好的方向初始化。
## 7. 复杂度与数值问题
设像素数为 $N$、迭代数为 $K$、结构张量窗口为常数，时间 $O(KN)$，存储 $O(N)$。每步包含特征分解、局部卷积和差分，常数成本高于简单 Laplacian。
常见问题是 CFL 失稳、结构张量方向符号翻转、洞边界污染和传播项非因果。应检查能量是否下降、已知区是否保持不变以及方向场是否平滑。
## 8. 历史来源与关系
候选清单把 PDE 耦合修复列为 2000 年代的结构传播方法，具体原始论文待核验。它把 Bertalmio 式等照度线传播与 Perona-Malik 式各向异性扩散汇合。
与调和修复相比，它试图沿边缘传播而非只求平滑；与 TV 相比，它显式使用方向场；与样例修复相比，它不复制纹理块。
## 9. 工程选型
适合结构清晰、纹理较弱的裂痕或遮挡，如建筑边缘、文字笔画和简单渐变。对复杂自然纹理应结合样例搜索或生成模型。
实现时可先用低分辨率估计方向和颜色，再逐级上采样；但每一级必须重新固定已知像素。
## 10. 失效场景与诊断
- 线条在洞内弯曲：传播方向错误；叠加结构张量主轴。
- 迭代发散：显式步长过大；缩小 $\Delta t$ 并检查 CFL。
- 纹理被抹平：扩散过度；增加方向项或改用样例方法。
- 已知区被污染：掩码边界写回错误；逐步检查固定像素残差。
## 11. 与其他算法的关系
与[调和插值修复](10-01-harmonic-inpainting.md) 对比，PDE 耦合显式控制方向；与[TV 修补](10-03-total-variation-inpainting.md) 对比，它不直接把梯度稀疏化；与[相干增强扩散](03-20-coherence-enhancing-diffusion.md) 共享结构张量扩散机制。章节入口为[第 10 章](../README.md)。
