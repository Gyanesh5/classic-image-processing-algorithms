---
id: "02-29"
title: Fattal 去雾
chapter: "02"
family:
  - 大气散射模型
  - 独立成分分析
  - 传播正则化
status: 复核
formulation: 颜色分解 / 独立成分与空间正则化
first_published: 2008（正式题录待核验）
source: Fattal 单图去雾工作；题名、作者列表和出版信息待核验
implementations:
  - 大气光方向估计与颜色分量分解
  - 正则化透射率/表面反射率联合求解
---

# Fattal 去雾

> Fattal 路线从大气散射模型中分离大气光方向和场景颜色，用颜色独立性估计空气光，再用空间传播先验恢复透射率。它与暗通道先验的差别在于，不要求无雾图存在局部近零暗像素。

相关页面：[第 02 章](../README.md)、[02-28 暗通道先验](02-28-dark-channel-prior-dehazing.md)、[02-30 Berman 非局部去雾](02-30-berman-nonlocal-dehazing.md)。

## 1. 问题与假设

单色大气散射模型写为

$$
\mathbf I(p)=t(p)\mathbf J(p)+(1-t(p))\mathbf A+\mathbf n(p),\qquad t(p)=e^{-\beta d(p)},
$$

其中 $\mathbf I,\mathbf J,\mathbf A\in\mathbb R^3$ 分别是观测、无雾场景和大气光，$t\in(0,1]$ 是透射率，$\beta$ 是散射系数，$d$ 是视深，$\mathbf n$ 是噪声和模型误差。$\mathbf A$ 在整幅图中近似常量且景物表面为近似朗伯反射是本卡的基本假设。

模型可重排为

$$
\mathbf I(p)-\mathbf A=t(p)\left(\mathbf J(p)-\mathbf A\right).
$$

因此观测颜色、无雾颜色和大气光在 RGB 空间中满足同一直线关系。Fattal 方法利用该几何和表面颜色统计，而不是逐通道暗像素最小值。天空、彩色光源、强镜面反射和空间变化的雾会破坏常量大气光假设。

## 2. 数学定义

令 $\widehat{\mathbf a}=\mathbf A/\|\mathbf A\|_2$，并把观测投影到空气光方向及其正交补：

$$
\mathbf I_\parallel(p)=\left(\mathbf I(p)^{\mathsf T}\widehat{\mathbf a}\right)\widehat{\mathbf a},\qquad
\mathbf I_\perp(p)=\mathbf I(p)-\mathbf I_\parallel(p).
$$

忽略噪声时，$\mathbf I_\perp=t\mathbf J_\perp$，所以垂直分量被同一透射率缩放。Fattal 的代表性求解可写成

$$
\min_{t,\mathbf J,\mathbf A}\sum_p\left\|\mathbf I(p)-\left[t(p)\mathbf J(p)+(1-t(p))\mathbf A\right]\right\|_2^2
+\lambda_tR_t(t)+\lambda_J R_J(\mathbf J),
$$

其中 $R_t$ 惩罚透射率的无依据跳变，$R_J$ 约束表面颜色/反射率统计，$\lambda_t,\lambda_J>0$ 控制正则化。一个可执行传播项为

$$
R_t(t)=\sum_{(p,q)\in\mathcal E}\omega_{pq}(t_p-t_q)^2,\qquad
\omega_{pq}=\exp\left(-\frac{\|\mathbf I_p-\mathbf I_q\|_2^2}{2\sigma_I^2}\right),
$$

$\mathcal E$ 是四邻域边集，$\sigma_I$ 是颜色尺度。原始实现的独立成分、颜色线和优化细节必须按论文版本核验，本卡不把它们混称为唯一公式。

## 3. 核心推导

对 $\mathbf I-\mathbf A$ 作主成分或独立成分分析，若 $\mathbf J-\mathbf A$ 在局部具有方向稳定、分量统计独立的颜色变化，则观测色差沿相同方向变化。估计出 $\mathbf A$ 后，透射率候选来自垂直分量的相对幅度：

$$
\widetilde t(p)=\frac{\|\mathbf I_\perp(p)\|_2}
{\|\widehat{\mathbf J}_\perp(p)\|_2+\varepsilon},
\qquad 0<t_0\leq\widetilde t(p)\leq1.
$$

该式需要 $\widehat{\mathbf J}_\perp$ 或局部参考尺度，故通常与表面颜色估计交替。最终反演为

$$
\widehat{\mathbf J}(p)=\mathbf A+\frac{\mathbf I(p)-\mathbf A}{\max(t(p),t_0)}.
$$

联合优化能利用整幅图的颜色统计，但在没有独立颜色变化或无雾参考的区域，透射率只能由正则化外推。

## 4. 解的性质
固定 $\mathbf A$ 时，关于 $(t,\mathbf J)$ 的双线性模型仍有尺度耦合：将 $t$ 与 $\mathbf J-\mathbf A$ 同比例调整可保持观测。正则项、颜色统计和范围约束用于选出一个解。目标通常非凸；交替最小二乘只能保证局部稳定，不能声称全局唯一。

大气光方向错误会同时改变所有像素的颜色分解，形成整体偏色。强正则化减少噪声放大但会留下雾；弱正则化增强细节，也放大压缩块和远处噪声。$\widehat{\mathbf J}_\perp$ 很小时，垂直分量比值的条件数迅速恶化。

## 5. 离散算法
```text
1. 归一化输入，固定颜色空间、边界、sigma_I、lambda_t、lambda_J 和 t0。
2. 用稳健统计/独立成分估计大气光 A 与方向 a_hat。
3. 计算每个像素的平行和垂直分量。
4. 初始化 t 与 J，交替更新颜色统计项、传播正则项和范围投影。
5. 在疑似天空区域检查 A、垂直分量和透射率是否不稳定。
6. 反演 J，截断到显示范围，并保存 t、A 与正则化参数。
7. 用合成常量 A 的雾图检查透射率误差和颜色漂移。
```

## 6. 参数与尺度
$\mathbf A$ 与 $\mathbf I$ 同单位；$\sigma_I$ 与归一化颜色差同尺度。$\lambda_t,\lambda_J$ 依赖像素数和差分离散化，不是固定物理量。$t_0$ 限制最大增益。换图像分辨率、位深或颜色空间后，应重新标定透射率下限和正则权重。

## 7. 复杂度与数值问题
颜色统计、稀疏二次系统或交替迭代通常为 $O(kHW)$，存储 $O(HW)$；若使用全图协方差和稠密连接，成本更高。$\mathbf I_\perp$ 接近零、低对比天空、噪声和压缩块会让透射率病态。常量 $\mathbf A$ 与局部散射不一致时，误差不会因增加迭代而消失。

## 8. 历史来源与关系

候选清单将 Fattal 去雾记为 2008 年单图去雾工作，强调独立颜色成分与传播模型。它比暗通道先验更依赖整幅颜色统计，也不直接使用局部窗口暗像素；Berman 等后续工作把非局部颜色线扩展到更明确的聚类和透射图正则化。原始题录、作者列表、精确目标函数和 DOI 待核验。

## 9. 工程选型

当图像缺少暗通道零像素但仍有稳定的表面颜色变化时，可尝试 Fattal 路线。实时实现应预先估计 $\mathbf A$，缓存稀疏系统结构，并把天空纳入独立掩码。若大气光随视深变化明显，单一 $\mathbf A$ 模型本身不匹配，应改用区域大气光或散射场估计。

## 10. 失效场景与诊断

- 天空偏色：$\mathbf A$ 或方向 $\widehat{\mathbf a}$ 被非天空颜色污染；检查估计样本。
- 局部雾残留：传播正则化过强或 $\widetilde t$ 缺失；查看残差和边权。
- 暗部噪声放大：$t_0$ 过小或 $\widehat{\mathbf J}_\perp$ 过小；提高下限。
- 颜色不均一：常量大气光假设失败；按区域估计 $\mathbf A$。
- 优化振荡：双线性交替和正则权重组合不稳；加入阻尼或改用变量投影。

## 11. 与其他算法的关系

Fattal 与 [02-28 暗通道先验](02-28-dark-channel-prior-dehazing.md) 共享大气散射模型，但前者使用颜色统计和传播正则化，后者使用局部暗通道。它与 [02-30 Berman 非局部去雾](02-30-berman-nonlocal-dehazing.md) 都利用颜色几何，而 Berman 用聚类颜色线显式组织非局部像素。
