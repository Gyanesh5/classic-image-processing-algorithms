---
id: "06-04"
title: 张正友相机标定
chapter: "06"
family:
  - 平面标定
  - 相机内参
  - 重投影优化
status: 复核
formulation: 平面单应约束 / 闭式初值与非线性精化
first_published: 2000（正式题录待核验）
source: Zhang 平面棋盘格标定工作；题名、卷期和 DOI 待核验
implementations:
  - OpenCV calibrateCamera
  - 自定义单应约束、Zhang 初值与 LM 精化
---

# 张正友相机标定

> 张正友方法让同一平面标定板在多个姿态下成像。每个姿态提供一个单应，利用旋转列的正交性约束解相机内参，再由单应恢复外参，最后以重投影误差非线性精化。

相关页面：[第 06 章](../README.md)、[06-02 单应性变换](06-02-homography.md)、[06-03 镜头畸变模型](06-03-lens-distortion-model.md)。

## 1. 问题与假设

令标定板平面满足 $Z=0$，板上点齐次坐标 $\tilde{\mathbf M}=(X,Y,1)^{\mathsf T}$，图像点 $\tilde{\mathbf m}=(u,v,1)^{\mathsf T}$。针孔投影为

$$
\lambda\tilde{\mathbf m}=K\begin{bmatrix}\mathbf r_1&\mathbf r_2&\mathbf t\end{bmatrix}\tilde{\mathbf M}=H\tilde{\mathbf M},\qquad H=K\begin{bmatrix}\mathbf r_1&\mathbf r_2&\mathbf t\end{bmatrix},
$$

其中 $K$ 是内参矩阵，$\mathbf r_1,\mathbf r_2$ 是旋转矩阵前两列，$\mathbf t$ 是平移，$\lambda\neq0$。标定板特征点必须共面、位置已知且对应精确；至少 3 个不退化姿态才能给 5 个内参提供足够约束。

假设：相机为针孔模型且内参在采集期间固定；标定板是刚体平面；图像无滚动快门、运动模糊和显著镜头污渍；畸变若存在，需单独估计或在联合精化中建模。所有姿态不能只由旋转或纯平移组成。

## 2. 数学定义

采用

$$
K=\begin{bmatrix}\alpha&\gamma&u_0\\0&\beta&v_0\\0&0&1\end{bmatrix},\qquad
B=K^{-\mathsf T}K^{-1}=\begin{bmatrix}B_{11}&B_{12}&B_{13}\\B_{12}&B_{22}&B_{23}\\B_{13}&B_{23}&B_{33}\end{bmatrix}.
$$

$B$ 对称正定。由 $H$ 的列 $h_i$ 和 $K[\mathbf r_1\ \mathbf r_2\ \mathbf t]$ 的关系可得

$$\mathbf h_1^{\mathsf T}B\mathbf h_2=0,\qquad \mathbf h_1^{\mathsf T}B\mathbf h_1=\mathbf h_2^{\mathsf T}B\mathbf h_2.$$

这就是旋转列正交且等长所给的两条内参约束。定义六个未知量

$$\mathbf b=(B_{11},B_{12},B_{22},B_{13},B_{23},B_{33})^{\mathsf T},$$

每条约束写成一个线性方程 $\mathbf v_{ij}^{\mathsf T}\mathbf b=0$。把所有姿态的约束堆成 $V\mathbf b=\mathbf 0$，取最小奇异向量即可求初值。

## 3. 核心推导

对向量 $\mathbf h_i=(h_{i1},h_{i2},h_{i3})^{\mathsf T}$，$\mathbf h_i^{\mathsf T}B\mathbf h_j$ 可展成

$$
\mathbf v_{ij}=\begin{bmatrix}
h_{i1}h_{j1}\\h_{i1}h_{j2}+h_{i2}h_{j1}\\h_{i2}h_{j2}\\
h_{i3}h_{j1}+h_{i1}h_{j3}\\h_{i3}h_{j2}+h_{i2}h_{j3}\\h_{i3}h_{j3}
\end{bmatrix},\qquad \mathbf h_i^{\mathsf T}B\mathbf h_j=\mathbf v_{ij}^{\mathsf T}\mathbf b.
$$

所以 $\mathbf v_{12}^{\mathsf T}\mathbf b=0$ 且 $(\mathbf v_{11}-\mathbf v_{22})^{\mathsf T}\mathbf b=0$。给定 $B$ 后可由 Cholesky 分解求 $K$。由单应恢复姿态：

$$
\lambda=\frac{1}{\|K^{-1}\mathbf h_1\|_2},\qquad
\mathbf r_1=\lambda K^{-1}\mathbf h_1,\qquad
\mathbf r_2=\lambda K^{-1}\mathbf h_2,\qquad
\mathbf r_3=\mathbf r_1\times\mathbf r_2,\qquad
\mathbf t=\lambda K^{-1}\mathbf h_3.
$$

数值上应对 $R=[\mathbf r_1\ \mathbf r_2\ \mathbf r_3]$ 做 SVD 并投影到 $SO(3)$。最后最小化重投影误差：

$$
\min_{K,\{R_j,\mathbf t_j\}}\sum_{j,i}\left\|\pi\left(K[R_j\ \mathbf t_j]\tilde{\mathbf M}_{ji}\right)-\mathbf m_{ji}\right\|_2^2.
$$

## 4. 解的性质
标定板姿态充分覆盖图像且不共面退化时，多个单应共同确定内参。$B$ 与 $K$ 的对应依赖正对角、零轴倾斜等约定；若允许任意 skew 或主点先验不足，约束的自由度会改变。尺度不可辨识与平面几何有关：只有单个平面时，绝对世界尺度需由板上已知尺寸固定。

纯旋转或纯平移、所有姿态接近平行、标定点只占图像中心小区域、特征点定位噪声相关时，内参与外参会强耦合。闭式解最小化代数误差，不一定最小化像素重投影误差；LM 精化只改善局部解。

## 5. 离散算法
```text
1. 定义标定板坐标、点序、像素中心、畸变模型和边界。
2. 每个姿态检测特征点，估计归一化单应 H_j。
3. 构造 V，由最小奇异向量求 b，再 Cholesky 得 K。
4. 由 H_j 提取 R_j,t_j，并投影旋转到 SO(3)。
5. 以 K、姿态和可选畸变参数为初值，最小化重投影误差。
6. 报告每姿态、每点的残差，并剔除可解释的误检点。
7. 用留出姿态/图像验证内参是否稳定，而非只在训练集看总误差。
```

## 6. 参数与尺度

$\alpha,\beta$ 是像素焦距，$u_0,v_0$ 是像素主点，$\gamma$ 是轴倾斜项。板上 $X,Y$ 的米制单位决定 $\mathbf t$ 的单位；若板尺寸缩放 $s$，平移会按同一尺度缩放，而内参和旋转不变。棋盘格方格边长、特征点坐标和图像分辨率必须一起记录。

## 7. 复杂度与数值问题

每个姿态单应和重投影为 $O(N_j)$，全局稀疏最小二乘的每轮成本随视图数与点数近似线性增长；经典问题规模很小，但实现复杂。大像素坐标、未归一化单应、近似共线板和只覆盖中央区域会恶化条件数。旋转投影、主点耦合和畸变高阶项会造成局部极小。

## 8. 历史来源与关系

候选清单将张正友平面标定记为 2000 年工作。它把至少三个平面姿态的单应约束转成内参方程，并用最大似然重投影精化；与直接三维标定相比，设备简单且适合桌面相机。后续工作常将切向/径向畸变、标定不确定性和多相机联合标定纳入同一优化。原始题录、精确符号和版本差异待核验。

## 9. 工程选型

相机固定、需要批量标定时，应采集覆盖视场边缘和不同倾角的视图，并保留独立验证集。实时应用可只估计一次内参；变焦或跌落风险高的场景需定期复核。镜头畸变明显时，建议先求内参/姿态，再联合优化畸变，避免所有误差被少数高阶项吸收。

## 10. 失效场景与诊断

- 内参每次重标差异大：姿态覆盖不足或点序错误；检查视图角度。
- 边缘点残差大：畸变模型不足；加入径向/切向参数。
- 平移尺度不合理：标定板尺寸单位或特征间距错误。
- 旋转行列式接近 $-1$：单应估计或点序错误；检查镜像。
- 重投影很好但新图不准：过拟合或验证集不独立；留出视图复核。

## 11. 与其他算法的关系

张正友标定以 [06-02 单应性变换](06-02-homography.md) 为每视图初值，并常联合 [06-03 镜头畸变模型](06-03-lens-distortion-model.md)。重投影精化使用 [06-06 Levenberg-Marquardt](06-06-levenberg-marquardt.md)；特征检测和异常匹配可用 [06-05 RANSAC](06-05-ransac.md)。
