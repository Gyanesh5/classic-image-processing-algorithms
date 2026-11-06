---
id: 13-15
title: 水平集方法
chapter: "13"
family:
  - 隐式曲线
  - Hamilton-Jacobi
  - 拓扑变化
status: 复核
first_published: 1988
source: Osher 与 Sethian（1988），题录待核验
implementations:
  - 自定义 Hamilton-Jacobi PDE
  - 窄带/稀疏场水平集
formulation: 隐式界面演化
---
# 水平集方法

> 水平集方法把移动曲线表示为一个标量函数的零水平集，在固定网格上求解 Hamilton-Jacobi PDE。它让分裂、合并和尖锐界面演化不再依赖显式参数化，代价是需要稳定差分、时间步控制和周期性的符号距离维护。

## 1. 问题与假设

给定图像域 $\Omega$、初始界面和法向速度场 $F(x,t)$，求曲线族 $C(t)$。用标量函数 $\phi:\Omega\times[0,T]\to\mathbb R$ 表示

$$
C(t)=\{x\in\Omega:\phi(x,t)=0\}.
$$

通常约定 $\phi<0$ 为内部、$\phi>0$ 为外部。假设速度场在界面附近定义，图像外没有计算域，边界采用 Neumann 条件。强不连续速度、逆风方向不明或时间步过大都会破坏数值稳定性。

## 2. 数学定义

水平集演化方程采用

$$
\frac{\partial\phi}{\partial t}
+F(x,t)\|\nabla\phi\|_2=0,
$$

其中 $F$ 为沿外法向的速度。法向和曲率分别由

$$
\mathbf n=\frac{\nabla\phi}{\|\nabla\phi\|_2},
\qquad
\kappa=\nabla\cdot\mathbf n
=
\nabla\cdot
\frac{\nabla\phi}{\|\nabla\phi\|_2}
$$

给出。曲率流可取 $F=-\varepsilon\kappa$，边缘模型可令 $F$ 依赖图像梯度。图像边界条件写成

$$
\partial_n\phi=0\quad\text{on }\partial\Omega,
$$

禁止向域外采样；周期边界只适用于明确声明为周期的数据。

## 3. 核心推导

设界面点 $x(t)$ 满足 $\phi(x(t),t)=0$，对时间求导得

$$
\phi_t+\nabla\phi\cdot x_t=0.
$$

若界面沿法向运动 $x_t=F\mathbf n=F\nabla\phi/\|\nabla\phi\|$，便得到前面的水平集方程。于是二维曲线演化可以在固定笛卡尔网格上求解，界面拓扑变化由 $\phi$ 的零点自动表示。

数值上应使用迎风格式计算 $\|\nabla\phi\|$，曲率项使用中心或调和平均离散。为了抑制梯度畸变，常求解重新初始化方程

$$
\phi_\tau=
\operatorname{sign}(\phi_0)
\left(1-\|\nabla\phi\|_2\right),
$$

使 $\phi$ 接近符号距离，同时尽量保持零水平集位置。

## 4. 解的性质

- 隐式表示允许曲线分裂和合并，不需要显式重建拓扑。
- 零水平集只在网格分辨率允许的尺度内可靠；亚像素细节需插值。
- 速度仅定义在零水平集附近时，远处 $\phi$ 的行为仍需扩展或重初始化。
- 显式欧拉法的稳定时间步受 CFL 条件限制。
- 重初始化本身是辅助 PDE，参数不当会移动界面。

## 5. 离散算法

```text
Algorithm 1: Explicit level-set evolution
1. 初始化 phi0 为到界面的符号距离，内部负、外部正。
2. 在每轮计算 grad(phi)、曲率 kappa 和速度 F。
3. 用 Godunov/迎风格式计算 |grad(phi)|。
4. 检查 dt <= h/max|F|，更新 phi。
5. 在需要时求解若干步重初始化，维持 |grad(phi)|≈1。
6. 用双线性/三线性插值提取 phi=0 轮廓。
7. 输出轮廓、面积和 phi 梯度统计。
```

窄带实现仅维护零水平集附近像素，并周期性重建窄带。

## 6. 参数与尺度

空间步长 $h$、时间步 $\Delta t$ 和速度尺度必须满足 CFL 条件。图像平滑尺度、曲率权重和速度截断都会改变演化。若把图像物理坐标缩放到像素坐标，$F$ 的单位和 $\Delta t$ 必须同步。窄带宽度过小会切断移动前沿，过大则失去加速意义。

## 7. 复杂度与数值问题

设像素数为 $N$、迭代数为 $T$。全图显式方案每轮为 $O(N)$，总时间 $O(NT)$，空间 $O(N)$。窄带宽 $W$ 时约为 $O(WT)$，但每次重建窄带需额外扫描。提取轮廓可通过 marching squares，代价与界面网格数相关。

风险包括 NaN/零梯度、CFL 失败、迎风方向错误、边界外推、重初始化漂移和速度场不连续。诊断包括 $\|\nabla\phi\|$ 分布、零水平集长度、每轮面积变化、最大速度和重初始化前后的 Hausdorff 位移。

## 8. 历史来源与关系

Osher 与 Sethian 在 1988 年提出基于 Hamilton-Jacobi 公式的前沿传播方法，形成水平集方法的经典基础；正式卷期和页码待核验，本卡不填写 DOI。后续窄带、快速行进和稀疏场方法主要改变计算组织，不改变零水平集的核心表示。

[Geodesic Active Contours](13-14-geodesic-active-contours.md) 和 [Chan-Vese 模型](13-16-chan-vese.md)都以本卡为数值骨架；[Snake 主动轮廓](13-13-snake-active-contour.md)用显式参数曲线，因此拓扑变化受限。

## 9. 工程选型

| 需求               | 选择             | 注意点             |
| ------------------ | ---------------- | ------------------ |
| 拓扑可变的边界演化 | 全图或窄带水平集 | 需要稳定 PDE       |
| 快速前沿传播       | 快速行进/扫描    | 只适合特定速度模型 |
| 交互式局部编辑     | 窄带水平集       | 边界重初始化       |
| 简单闭合轮廓       | 显式 Snake       | 更易约束形状       |

## 10. 失效场景与诊断

| 症状           | 可能原因               | 最小诊断                    |
| -------------- | ---------------------- | --------------------------- |
| 界面爆炸或振铃 | 时间步违反 CFL         | 检查最大速度和 $\Delta t$ |
| 零水平集消失   | 速度符号或边界外推错误 | 统计正负区域面积            |
| 梯度变得极陡   | 长时间演化未重初始化   | 查看 $\|\nabla\phi\|$     |
| 边界附近假运动 | Neumann/填充实现错误   | 比较边界层速度              |

## 11. 与其他算法的关系

章节入口见[第 13 章](../README.md)。本卡是 [Geodesic Active Contours](13-14-geodesic-active-contours.md)与 [Chan-Vese 模型](13-16-chan-vese.md)的共同表示与数值基础；与 [Snake 主动轮廓](13-13-snake-active-contour.md)分别采用隐式和显式曲线。
