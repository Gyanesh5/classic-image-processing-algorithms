---
id: "06-03"
title: 镜头径向与切向畸变模型
chapter: "06"
family:
  - 相机模型
  - 镜头畸变
  - 几何校正
status: 复核
formulation: 多项式相机模型 / 非线性反解
first_published: 1960年代-1970年代（Brown-Conrady 模型；年份待核验）
source: Brown-Conrady 镜头畸变模型；正式题录待核验
implementations:
  - OpenCV undistortPoints / projectPoints
  - 自定义 Brown-Conrady 模型
---

# 镜头径向与切向畸变模型

> 针孔投影只描述理想中心投影。实际镜头会让像素沿半径方向偏移（径向畸变），也会因镜片与传感器不平行产生切向偏移。模型在相机归一化坐标中定义，再乘内参矩阵得到像素坐标。

相关页面：[第 06 章](../README.md)、[06-04 张正友相机标定](06-04-zhang-camera-calibration.md)、[06-02 单应性变换](06-02-homography.md)。

## 1. 问题与假设

设世界点 $X=(X,Y,Z)^{\mathsf T}$ 在相机坐标中的归一化针孔投影为

$$x=\frac{X}{Z},\qquad y=\frac{Y}{Z},\qquad r^2=x^2+y^2,\qquad Z>0.$$

Brown-Conrady 径向/切向模型把理想坐标 $(x,y)$ 映为畸变坐标 $(x_d,y_d)$：

$$
x_d=x\left(1+k_1r^2+k_2r^4+k_3r^6\right)+2p_1xy+p_2\left(r^2+2x^2\right),
\qquad
y_d=y\left(1+k_1r^2+k_2r^4+k_3r^6\right)+p_1\left(r^2+2y^2\right)+2p_2xy.
$$

像素坐标再写成 $\mathbf m=K(x_d,y_d,1)^{\mathsf T}$。假设相机近似单视点、只有薄透镜畸变、内外参和畸变参数在拍摄期间不变，且图像没有未建模的滚动快门、色差或多视点问题。

## 2. 数学定义

内参矩阵取

$$
K=\begin{bmatrix}f_x&s&c_x\\0&f_y&c_y\\0&0&1\end{bmatrix},
$$

其中 $f_x,f_y$ 是像素焦距，$(c_x,c_y)$ 是主点，$s$ 是像素轴倾斜项。径向参数 $k_1,k_2,k_3$ 控制桶形/枕形弯曲，切向参数 $p_1,p_2$ 控制非对称偏移。把理想点到畸变点的函数记作

$$\mathbf d(\mathbf x;\mathbf k,\mathbf p)=\begin{bmatrix}d_x(x,y)\\d_y(x,y)\end{bmatrix},\qquad \mathbf x=(x,y).$$

校正图像需要解逆问题：

$$\mathbf x=\mathbf d^{-1}(\mathbf x_d;\mathbf k,\mathbf p),$$

即给定观测畸变坐标，恢复到针孔坐标后重采样。

## 3. 核心推导

令 $R_k=1+k_1r^2+k_2r^4+k_3r^6$，则

$$d_x=xR_k+2p_1xy+p_2(3x^2+y^2),\qquad d_y=yR_k+p_1(x^2+3y^2)+2p_2xy.$$

逆解通常用二维 Newton 迭代。记 $\mathbf r(\mathbf x)=\mathbf d(\mathbf x)-\mathbf x_d$，则

$$\mathbf x^{(j+1)}=\mathbf x^{(j)}-\left[J_{\mathbf d}(\mathbf x^{(j)})\right]^{-1}\mathbf r(\mathbf x^{(j)}),$$

初始值可取 $\mathbf x^{(0)}=\mathbf x_d$。令 $R_{k,x}=2x(k_1+2k_2r^2+3k_3r^4)$、$R_{k,y}=2y(k_1+2k_2r^2+3k_3r^4)$，Jacobian 为

$$
J_{\mathbf d}=\begin{bmatrix}
R_k+xR_{k,x}+2p_1y+6p_2x & xR_{k,y}+2p_1x+2p_2y\\
yR_{k,x}+2p_1x+2p_2y & R_k+yR_{k,y}+6p_1y+2p_2x
\end{bmatrix}.
$$

## 4. 解的性质

径向系数相同时，模型关于主点近似对称，但切向项会打破对称。$k_1<0$ 通常表示桶形，$k_1>0$ 通常表示枕形；高阶项可产生非单调半径映射。参数和主点、焦距存在耦合，尤其是仅用中央小区域数据时。

正向畸变总有定义；逆映射并非总在全平面单调或单值。若 $d\mathbf d/dr$ 变号，多个理想半径可能映到同一畸变半径，Newton 会收敛到错误分支。超广角、鱼眼和大视场通常需要专用模型或分段模型。

## 5. 离散算法

```text
1. 固定 K、k1,k2,k3,p1,p2、坐标方向和边界。
2. 对每个输出校正像素，先转成归一化针孔坐标。
3. 用 Newton/不动点迭代求解正向模型对应的畸变坐标。
4. 用 K 转回畸变图像像素，做双线性/双三次采样。
5. 可选：使用 K^-1 从观测像素得到 x_d，再 Newton 反解 x。
6. 检查半径单调性、Jacobian 条件和边界外采样。
7. 记录最大迭代次数、容差和失败像素。
```

## 6. 参数与尺度

$k_i$ 的量纲是归一化坐标的 $2i$ 次幂的倒数；$p_i$ 与归一化坐标同阶。若模型改用像素坐标，参数数值和含义都会变化。$(c_x,c_y)$ 以像素为单位，$f_x,f_y$ 也是像素尺度。改变分辨率或传感器裁剪后，不能原样复用内参。

## 7. 复杂度与数值问题

每个像素逆向 Newton 通常做少量 $2\times2$ 线性求解，时间为 $O(HWJ)$，空间 $O(HW)$；预先求映射网格可换内存换速度。高阶系数过大、主点远离图像、镜头视场超出模型训练范围会使收敛慢或 Jacobian 病态。边界外采样和无解像素必须显式处理。

## 8. 历史来源与关系

候选清单把镜头径向/切向畸变记作 1960 年代至 1970 年代的 Brown-Conrady 路线；Conrady 的早期镜头模型和 Brown 的后续扩展需分别核验。该模型常与针孔内参和张正友标定联合使用，但它只描述镜头映射，不描述曝光、颜色或传感器噪声。

## 9. 工程选型

普通相机且畸变温和时，Brown-Conrady 加 Newton 逆解足够；鱼眼和超大视场应采用更合适的投影模型。视频实时校正可预计算固定内参的映射表；变焦镜头应按焦距分档。标定与使用必须保持同一像素裁剪、方向和缩放约定。

## 10. 失效场景与诊断

- 直线仍弯：模型阶数不足或参数未覆盖视场；检查边缘直线。
- 校正图像边缘撕裂：逆解落在多分支或越界；查看 Jacobian。
- 中心对而边缘偏：主点/焦距估计不准；联合重投影误差排查。
- 缩放后全图错位：内参未随分辨率调整或裁剪切变。
- 鱼眼中心异常：普通多项式模型不适合大视场；换投影模型。

## 11. 与其他算法的关系

畸变模型通常先于 [06-02 单应性变换](06-02-homography.md) 和 [06-01 仿射变换](06-01-affine-transformation.md) 使用；否则直线在投影矩阵中不再保持。它也是 [06-04 张正友相机标定](06-04-zhang-camera-calibration.md) 的联合估计对象，精化可使用 [06-06 Levenberg-Marquardt](06-06-levenberg-marquardt.md)。
