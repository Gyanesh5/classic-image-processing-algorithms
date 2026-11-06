---
id: "09-03"
title: MAP 超分辨率
chapter: "09"
family:
  - 多帧超分辨率
  - 贝叶斯重建
  - 正则化逆问题
status: 复核
formulation: 变分 / 最大后验估计
first_published: 1990s（待核验）
source: 多帧贝叶斯超分辨率文献群；具体原始题录待核验
implementations:
  - 自定义高斯似然、梯度先验与迭代求解
---

# MAP 超分辨率

## 1. 问题与假设
给定低分辨率观测 $\{\mathbf y_\ell\}$，在统一前向模型
$$
\mathbf y_\ell=\mathbf A_\ell\mathbf x+\mathbf n_\ell
$$
下估计高分辨率图像。假设噪声独立且分布已知，图像先验可写成能量或负对数概率，配准与模糊核固定。若配准或核也未知，需要联合估计并说明可辨识性。
本卡采用 $p(\mathbf x)\propto\exp[-R(\mathbf x)]$、$p(\mathbf y_\ell\mid\mathbf x)\propto\exp[-D_\ell(\mathbf x;\mathbf y_\ell)]$ 的能量记号。边界由 $\mathbf A_\ell$ 的扩展方式和先验的边界差分共同定义。
## 2. 数学定义
独立噪声下，MAP 估计为
$$
\widehat{\mathbf x}
=\arg\min_{\mathbf x\in\mathcal C}
\left[
\sum_{\ell=1}^{L}D_\ell(\mathbf x;\mathbf y_\ell)
+\lambda R(\mathbf x)
\right].
$$
高斯噪声给出
$$
D_\ell=\frac{1}{2\sigma_\ell^2}
\left\|\mathbf y_\ell-\mathbf A_\ell\mathbf x\right\|_2^2,
$$
Tikhonov 先验取 $R(\mathbf x)=\frac12\|\Gamma\mathbf x\|_2^2$，TV 先验取 $R(\mathbf x)=\sum_p\|\nabla x_p\|_2$。$\mathcal C$ 可表示幅度范围或可靠观测掩码。
## 3. 核心推导
由贝叶斯公式，
$$
\widehat{\mathbf x}
=\arg\min_{\mathbf x}\left[-\log p(\mathbf y\mid\mathbf x)-\log p(\mathbf x)\right].
$$
忽略与 $\mathbf x$ 无关的证据项即得目标函数。二次数据项与二次先验下，正规方程为
$$
\left(\sum_\ell\frac{1}{\sigma_\ell^2}\mathbf A_\ell^{\mathsf T}\mathbf A_\ell
+\lambda\Gamma^{\mathsf T}\Gamma\right)\widehat{\mathbf x}
=\sum_\ell\frac{1}{\sigma_\ell^2}\mathbf A_\ell^{\mathsf T}\mathbf y_\ell.
$$
若 $\Gamma$ 是差分矩阵，Neumann 边界 $\partial_n x=0$ 对应只保留有效邻接的差分与其转置；周期边界则使用循环差分。
## 4. 解的性质
若数据项和正则项均凸，目标函数凸；若至少一项严格凸，解唯一。TV 等非光滑项通常只保证凸而不保证严格凸。权重 $\sigma_\ell^{-2}$ 使噪声大的帧贡献降低。
高倍率下前向算子秩不足，先验决定零空间中的内容。错误的高斯噪声假设可能让离群像素产生过大影响；此时应改用鲁棒数据项。
## 5. 离散算法
```text
1. 初始化上采样图像、配准、模糊核和噪声权重。
2. 计算数据项梯度 g_data = sum A_l^T(A_l x-y_l)/sigma_l^2。
3. 计算先验次梯度 g_reg，采用可微或近端步。
4. 可选：用共轭梯度求二次近似，或用 primal-dual 解 TV。
5. 执行幅度约束投影，检查相对能量和残差。
6. 达到停止准则后输出 x 和逐帧残差。
```
求解器必须记录模糊算子归一化和差分步长，否则 $\lambda$ 不可复现。
## 6. 参数与尺度
$\lambda$ 平衡观测与先验；当噪声标准差 $\sigma_\ell$ 已进入数据项时，$\lambda$ 不应再被误称为噪声方差。改变图像强度归一化或通道数后，先验权重需重新标定。
模糊核半径越大，可恢复频带越窄；倍率越高，正问题零空间越大。像素间距变化时，TV 的离散积分应乘网格面积。
## 7. 复杂度与数值问题
设高分辨率像素数 $N$、低分辨率像素数 $M$、迭代数 $K$、模糊核支撑 $q^2$，每次数据项计算约为 $O(L(q^2N+M))$，总时间 $O(KLq^2N)$；TV 近似求解还需梯度与对偶变量存储 $O(N)$。
条件数随模糊核和先验权重恶化。应统一正向算子与转置算子，检查线搜索、近端算子和边界映射。
## 8. 历史来源与关系
MAP 超分辨率在 1990 年代成为多帧逆问题的统一框架，候选清单标注为 1990s。具体代表论文、噪声模型和先验版本需逐篇核验，本卡不把综述式归类当成单一原始文献。
它上承 Wiener 与正则化复原，下接稀疏先验、TV 和现代可学习先验；共同结构都是“前向模型 + 数据项 + 正则项”。
## 9. 工程选型
高斯噪声且配准可靠时，可用二次先验和共轭梯度快速求解。需要边缘保持时选 TV、Huber 或结构自适应先验，但迭代成本更高。若运动复杂，应先用鲁棒配准或逐帧掩码，而不是只增大 $\lambda$。
## 10. 失效场景与诊断
- 结果过平滑：先验权重过大；观察数据残差与 TV 值曲线。
- 高频噪声被放大：噪声权重过小或缺少先验；扫描信噪比。
- 重影：配准错误；比较固定与估计配准的结果。
- 数值发散：算子非伴随或步长过大；用常值图和合成模糊核验证。
## 11. 与其他算法的关系
与 [IBP](09-01-iterative-back-projection.md) 和 [POCS](09-02-projection-onto-convex-sets.md) 共享多帧观测模型，但 MAP 把先验写成可优化的概率或能量。单帧稀疏路线见[稀疏编码超分辨率](09-06-sparse-coding-super-resolution.md)，总变差细节见[TV 滤波](03-21-total-variation-filtering.md)。章节入口为[第 09 章](../README.md)。
