---
id: "09-06"
title: 稀疏编码超分辨率
chapter: "09"
family:
  - 单帧超分辨率
  - 稀疏表示
  - 字典学习
status: 复核
formulation: 稀疏优化 / 字典学习
first_published: 2008-2010（待核验）
source: Yang 等关于稀疏表示图像超分辨率的工作；正式题录待核验
implementations:
  - 自定义双字典、LARS 或 FISTA 稀疏编码
---

# 稀疏编码超分辨率

## 1. 问题与假设
给定低分辨率图像块 $\mathbf p_i$，学习低分辨率字典 $\mathbf D_l$ 与高分辨率字典 $\mathbf D_h$，用同一稀疏系数表示成对图像块。假设低分辨率与高分辨率块共享稀疏支撑，且训练降质与测试降质一致。
对每个测试块求 $\boldsymbol\alpha_i$ 后，用 $\mathbf D_h\boldsymbol\alpha_i$ 生成高频细节。图像边界采用镜像扩展，块外边界裁剪；颜色通常在亮度通道处理，色度采用独立插值或引导上采样。
## 2. 数学定义
给定训练块对 $(\mathbf p_i,\mathbf q_i)$，联合目标为
$$
\min_{\mathbf D_l,\mathbf D_h,\{\boldsymbol\alpha_i\}}
\sum_i\left[
\|\mathbf p_i-\mathbf D_l\boldsymbol\alpha_i\|_2^2
+\|\mathbf q_i-\mathbf D_h\boldsymbol\alpha_i\|_2^2
+\lambda\|\boldsymbol\alpha_i\|_1
\right].
$$
常把两字典拼接为 $\mathbf D=[\mathbf D_l;\mathbf D_h]/\sqrt2$ 学习，再拆分。测试阶段固定字典：
$$
\widehat{\boldsymbol\alpha}_i
=\arg\min_{\boldsymbol\alpha}
\|\mathbf p_i-\mathbf D_l\boldsymbol\alpha\|_2^2
+\lambda\|\boldsymbol\alpha\|_1,
$$
重建细节为 $\widehat{\mathbf q}_i=\mathbf D_h\widehat{\boldsymbol\alpha}_i$。
## 3. 核心推导
固定字典时，每个系数问题可用软阈值迭代或 LARS。令近端算子
$$
\operatorname{soft}(z,\tau)_k
=\operatorname{sign}(z_k)\max\{|z_k|-\tau,0\},
$$
则梯度下降后接软阈值可求解 $\ell_1$ 子问题。固定系数时字典的二次子问题为
$$
\mathbf D^{(k+1)}
=\arg\min_{\mathbf D}
\left\|
\begin{bmatrix}\mathbf P\\\mathbf Q\end{bmatrix}
-\mathbf D\mathbf A
\right\|_F^2
\quad\text{s.t.}\quad
\|\mathbf D_{:,j}\|_2\leq1,
$$
可用块坐标下降逐原子更新。$\lambda$ 控制稀疏度，不是直接控制超分倍率。
## 4. 解的性质
固定字典的 $\ell_1$ 问题凸；联合字典与系数问题非凸，初始化会影响字典。稀疏性只保证表示简洁，不保证跨分辨率系数完全一致；这一“共享支撑”假设是误差来源。
字典原子范数约束防止系数与原子同时缩放造成尺度不确定。测试块若落在字典覆盖之外，残差大且可能选择偶然相关的原子。
## 5. 离散算法
```text
1. 对训练图作已知降质，提取对齐的低、高分辨率块对。
2. 学习双字典，或在外部字典上固定后只求稀疏系数。
3. 测试时上采样基线，并提取低分辨率块。
4. 用 LARS、OMP 或 FISTA 求每个块的稀疏系数。
5. 用高分辨率字典重建细节，按重叠权重拼回基线。
6. 记录残差、系数基数、拼接权重和边界掩码。
```
块均值应单独编码，避免字典把常数偏移吸收到所有原子上。
## 6. 参数与尺度
$\lambda$ 越大系数越稀疏，细节可能变弱；字典大小 $K$ 越大表达能力越强，但训练与搜索成本上升。块大小应覆盖目标边缘尺度，重叠宽度至少与块边界伪影相关。
输入强度归一化改变 $\lambda$ 的最优值。若低分辨率观测经过不同模糊核，必须重新学习 $\mathbf D_l$，否则系数含义漂移。
## 7. 复杂度与数值问题
设字典原子数为 $K$、块维数为 $d$、块数为 $P$、稀疏迭代数为 $T$，一次矩阵乘法为 $O(dK)$，全部编码约 $O(PTdK)$；联合字典训练反复编码，成本更高。字典存储为 $O(K(d+q))$。
$\ell_1$ 求解需检查残差与稀疏度；原子高度相关时解不稳定。字典更新必须维持单位和避免零原子，拼接边界要用权重累加而非覆盖写入。
## 8. 历史来源与关系
候选清单把稀疏编码超分列为 2008 至 2010 年，代表工作通常归于 Yang 等。不同会议版与期刊版的题名、年份和页码需分别核验，本卡不给出未确认 DOI。
它把超分辨率写成“低分辨率编码、高分辨率解码”的稀疏表示问题，与示例学习、邻域嵌入共享块先验；与 K-SVD 去噪共享字典学习工具。
## 9. 工程选型
训练数据充足且需要显式稀疏解释时，可用双字典和 $\ell_1$ 编码。实时系统可改用 OMP 固定迭代数、PCA 字典或锚点回归；它们牺牲部分表达能力换取速度。
若主要目标是放大倍数而非真实细节恢复，应先评估模糊核和采样模型，否则字典可能学习到错误的降质对应。
## 10. 失效场景与诊断
- 高频出现错误纹理：测试块超出字典覆盖；查看编码残差。
- 重建过度平滑：$\lambda$ 过大或高分辨率字典缺乏细节；扫描稀疏度。
- 块边界跳变：重叠与归一化错误；可视化拼接权重。
- 字典原子爆炸或坍缩：单位约束或更新顺序错误；检查原子范数。
## 11. 与其他算法的关系
与[示例学习超分](09-04-example-based-super-resolution.md) 相比，稀疏编码把单个近邻改为字典原子的组合；与[邻域嵌入](09-05-neighbor-embedding-super-resolution.md) 相比，它不先固定局部近邻。字典学习背景见[K-SVD](08-08-ksvd.md)，章节入口为[第 09 章](../README.md)。
